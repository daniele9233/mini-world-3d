import { BoxGeometry, Group, Mesh, Vector3 } from 'three';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { buildFromScene } from '../../src/physics/colliders';
import { localToWorld, upAt } from '../../src/physics/planet';
import { physics } from '../../src/physics/queries';
import { RAPIER, initRapier, makeWorld } from './rig';

beforeAll(initRapier);
afterAll(() => physics.detach());

/** A box placed at local (x, y), standing on the ground, in world coordinates like the exported colliders. */
function box(name: string, x: number, y: number, sx: number, sy: number, h: number): Mesh {
  const m = new Mesh(new BoxGeometry(sx, h, sy));
  m.name = name;
  const p = localToWorld(x, y, h / 2);
  m.position.copy(p);
  m.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), upAt(p));
  return m;
}

describe('exported colliders', () => {
  it('names give surfaces, _nocam is invisible to the camera only, the fountain stand-in switches off', () => {
    const w = makeWorld('ball');
    const root = new Group();
    root.add(box('hull_stone_wall', 0, 5, 6, 0.4, 4));
    root.add(box('hull_iron_lamp0_nocam', 0, 2, 0.3, 0.3, 4));
    root.add(box('hull_stone_fountain_basin', 20, 20, 2, 2, 0.8));
    const set = buildFromScene(RAPIER, w, root);
    w.step();
    expect(set.fountainFallback).toBe(false);
    expect(set.names).toContain('hull_iron_lamp0_nocam');
    expect(set.transparent.size).toBe(1);
    physics.attach(RAPIER, w, set, null);
    const from = localToWorld(0, 0, 1.5);
    const dir = localToWorld(0, 1, 1.5).sub(from).normalize();
    // The camera looks through the lamp and stops at the wall 4.8 m away (minus the ball radius).
    const cam = physics.castBall(from, dir, 10, 0.2, true);
    expect(cam).toBeGreaterThan(4.4);
    expect(cam).toBeLessThan(4.85);
    // Everything else (the player, the feet) is stopped by the lamp.
    expect(physics.castBall(from, dir, 10, 0.2, false)).toBeLessThan(2);
    physics.detach();
    w.free();
  });

  it('adds the fountain stand-in when no fountain is exported', () => {
    const w = makeWorld('ball');
    const root = new Group();
    root.add(box('hull_stone_wall', 0, 5, 6, 0.4, 4));
    const set = buildFromScene(RAPIER, w, root);
    expect(set.fountainFallback).toBe(true);
    w.free();
  });
});
