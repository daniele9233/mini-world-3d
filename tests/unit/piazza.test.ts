import { Vector3 } from 'three';
import { beforeAll, describe, expect, it } from 'vitest';
import { FOUNTAIN, SPAWN } from '../../src/physics/blockout';
import { buildBlockout } from '../../src/physics/colliders';
import { BODY, FIXED_DT } from '../../src/physics/config';
import { PlanetController } from '../../src/physics/controller';
import { R, localToWorld, projectOnTangent, worldToLocal } from '../../src/physics/planet';
import { resolveSurface, surfaceFromName } from '../../src/physics/surfaces';
import { RAPIER, initRapier, makeWorld } from './rig';

beforeAll(initRapier);

describe('blockout piazza', () => {
  it('reads surfaces from names', () => {
    expect(surfaceFromName('col_grass_hill.001')).toBe('grass');
    expect(surfaceFromName('hull_wood_bench')).toBe('wood');
    expect(surfaceFromName('col_whatever')).toBe('stone');
    expect(resolveSurface('auto', localToWorld(0, 5, 0))).toBe('stone');
    expect(resolveSurface('auto', localToWorld(0, 80, 0))).toBe('grass');
  });

  it('the spawn is free and looks at the fountain', () => {
    const w = makeWorld('none');
    buildBlockout(RAPIER, w);
    w.step();
    const c = new PlanetController(RAPIER, w);
    c.teleport(localToWorld(SPAWN.x, SPAWN.y, 0), SPAWN.heading);
    const l = worldToLocal(c.pos);
    expect(Math.hypot(l.x - SPAWN.x, l.y - SPAWN.y)).toBeLessThan(0.01);
    expect(c.grounded).toBe(true);
    const to = localToWorld(FOUNTAIN.x, FOUNTAIN.y, 0).sub(c.pos);
    projectOnTangent(to, c.up).normalize();
    expect(c.facing.dot(to)).toBeGreaterThan(0.99);
    w.free();
  });

  it('fuzz: 30 minutes of running, jumping and bumping never enters a building, the fountain or the ground', () => {
    const w = makeWorld('none');
    const set = buildBlockout(RAPIER, w);
    const ground = set.colliders[0]!.handle;
    w.step();
    const c = new PlanetController(RAPIER, w);
    c.teleport(localToWorld(SPAWN.x, SPAWN.y, 0), SPAWN.heading);
    let seed = 1234567;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const wish = new Vector3(0, 0, -1);
    const home = new Vector3();
    const l = new Vector3();
    const intent = { wish: new Vector3(), run: true, jump: false, backpedal: false };
    const mid = new Vector3();
    let worst = Infinity;
    let worstFountain = Infinity;
    let minAlt = Infinity;
    let maxAlt = -Infinity;
    let speed = 0;
    const steps = Math.round((30 * 60) / FIXED_DT);
    for (let i = 0; i < steps; i++) {
      if (i % 90 === 0) {
        // Mostly towards the middle of the piazza so that it keeps bumping into things instead of leaving town.
        wish.set(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5);
        worldToLocal(c.pos, l);
        if (Math.hypot(l.x, l.y) > 11) {
          localToWorld(0, 0, 0, home).sub(c.pos).normalize();
          wish.multiplyScalar(0.4).addScaledVector(home, 0.6);
        }
        projectOnTangent(wish, c.up).normalize();
        intent.run = rnd() < 0.7;
      }
      intent.jump = rnd() < 0.004;
      intent.wish.copy(wish);
      projectOnTangent(intent.wish, c.up).normalize();
      c.step(FIXED_DT, intent);
      worldToLocal(c.pos, l);
      // Real distance between the axis of the body (at chest height) and the nearest solid.
      const near = w.projectPoint(mid.copy(c.pos).addScaledVector(c.up, 1), false)!;
      const d = Math.hypot(near.point.x - mid.x, near.point.y - mid.y, near.point.z - mid.z);
      worst = Math.min(worst, near.isInside && near.collider.handle !== ground ? -d : d);
      if (l.z < FOUNTAIN.rim - BODY.step - 0.02) {
        worstFountain = Math.min(worstFountain, Math.hypot(l.x - FOUNTAIN.x, l.y - FOUNTAIN.y) - FOUNTAIN.radius);
      }
      minAlt = Math.min(minAlt, l.z);
      maxAlt = Math.max(maxAlt, l.z);
      speed = Math.max(speed, c.speed);
    }
    expect(worst).toBeGreaterThan(BODY.radius - 0.012);
    expect(worstFountain).toBeGreaterThan(0.1);
    expect(minAlt).toBeGreaterThan(-0.005);
    expect(maxAlt).toBeLessThan(2.2);
    expect(speed).toBeLessThan(8);
    expect(c.pos.length()).toBeGreaterThan(R - 0.01);
    w.free();
  });
});
