/**
 * The real exported collision (public/world/colliders.glb), driven by the real controller in Node:
 * fountain steps and basin, and full laps of the planet over the hills and across the sea.
 */
import { existsSync, readFileSync } from 'node:fs';
import { Vector3 } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { beforeAll, describe, expect, it } from 'vitest';
import { buildFromScene, type ColliderSet } from '../../src/physics/colliders';
import { BODY } from '../../src/physics/config';
import { R, localToWorld, worldToLocal } from '../../src/physics/planet';
import { RAPIER, Runner, initRapier, makeWorld } from './rig';

const FILE = 'public/world/colliders.glb';
const has = existsSync(FILE);

let world: ReturnType<typeof makeWorld>;
let set: ColliderSet;
let safety: number | null = null;

beforeAll(async () => {
  if (!has) return;
  await initRapier();
  await MeshoptDecoder.ready;
  const buf = readFileSync(FILE);
  const gltf = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength), '');
  world = makeWorld('none');
  set = buildFromScene(RAPIER, world, gltf.scene);
  world.step();
  safety = set.safety;
});

describe.skipIf(!has)('exported world collision', () => {
  it('uses the exported fountain, terrain and sea; thin props are camera-transparent', () => {
    expect(set.fountainFallback).toBe(false);
    for (const n of ['col_grass_terrain', 'col_water_sea', 'hull_stone_fountain_basin']) expect(set.names).toContain(n);
    expect(set.transparent.size).toBeGreaterThanOrEqual(10);
  });

  it('climbs the two fountain steps and stops at the basin rim', () => {
    for (const heading of [0, 0.8, -2.3]) {
      // Start 6 m from the centre, walk towards it.
      const back = heading + Math.PI;
      const r = new Runner(world, 6 * Math.sin(back), 0.5 + 6 * Math.cos(back), heading, safety);
      let top = 0;
      r.run(6, 1, {}, () => (top = Math.max(top, r.altitude)));
      const l = worldToLocal(r.c.pos);
      const d = Math.hypot(l.x, l.y - 0.5);
      expect(top, `heading ${heading}`).toBeGreaterThan(0.25);
      expect(top).toBeLessThan(0.3);
      expect(d).toBeGreaterThan(1.92 + BODY.radius - 0.05);
      expect(d).toBeLessThan(2.47);
      expect(r.c.grounded).toBe(true);
    }
  });

  for (const [x, y, heading, must] of [
    // From (0, 56): since 10/12/2026 Corralejo's north front lies 22 m further out, along the circle from (0, 70);
    // from 56 the lap crosses its harbour beach and the sea again, as it used to.
    [0, 56, Math.PI / 2, true],
    [4.4, -16, Math.PI, false],
    [-2.6, 6, 0, false],
    [26, 0, Math.PI / 2, false],
  ] as const) {
    it(`${must ? 'full lap' : 'lap survey'} from (${x}, ${y}) heading ${heading.toFixed(2)}: over hills and through the sea`, () => {
      const r = new Runner(world, x, y, heading, safety);
      let dist = 0;
      let minAlt = Infinity;
      let maxAlt = -Infinity;
      let stuck = 0;
      let air = 0;
      const blocked: string[] = [];
      const prev = r.c.pos.clone();
      const steps = Math.round(175 / (1 / 120));
      let i = 0;
      for (; i < steps && dist < 2 * Math.PI * R; i++) {
        r.step(1, { run: true });
        dist += prev.distanceTo(r.c.pos);
        prev.copy(r.c.pos);
        minAlt = Math.min(minAlt, r.altitude);
        maxAlt = Math.max(maxAlt, r.altitude);
        if (!r.c.grounded) air++;
        if (r.c.speed < 1) {
          stuck++;
          if (stuck % 120 === 1) {
            const l = worldToLocal(r.c.pos);
            blocked.push(`(${l.x.toFixed(1)}, ${l.y.toFixed(1)}, alt ${l.z.toFixed(2)})`);
          }
        }
      }
      console.log(
        `lap from (${x},${y}): ${(dist / (2 * Math.PI * R) * 100).toFixed(1)}% in ${(i / 120).toFixed(1)} s, alt ${minAlt.toFixed(2)}..${maxAlt.toFixed(2)} m, ` +
          `airborne ${(air / 120).toFixed(2)} s, slow ${(stuck / 120).toFixed(2)} s ${blocked.slice(0, 6).join(' ')}`,
      );
      expect(Number.isFinite(r.c.pos.x)).toBe(true);
      expect(minAlt).toBeGreaterThan(-2.2);
      if (!must) return; // the other great circles only report where steep shores stop her
      // Steep shores deflect her sideways, so the loop does not close exactly where it started.
      expect(dist).toBeGreaterThan(2 * Math.PI * R - 1);
      expect(air / 120).toBeLessThan(2);
    });
  }

  it('survey: how steep is the terrain she cannot climb', () => {
    // Walk straight lines from the piazza outwards in 36 directions, report where she stops.
    const stops: string[] = [];
    for (let k = 0; k < 36; k++) {
      const h = (k / 36) * Math.PI * 2;
      const r = new Runner(world, 26 * Math.sin(h), 26 * Math.cos(h), h, safety);
      let slow = 0;
      r.run(40, 1, { run: true }, () => {
        if (r.c.speed < 0.5) slow += 1 / 120;
      });
      if (slow > 3) {
        const l = worldToLocal(r.c.pos);
        stops.push(`${((h * 180) / Math.PI).toFixed(0)} deg -> (${l.x.toFixed(0)}, ${l.y.toFixed(0)}) alt ${l.z.toFixed(1)}`);
      }
    }
    console.log(`blocked on ${stops.length}/36 radial walks: ${stops.join('; ')}`);
    expect(stops.length).toBeLessThan(36);
    void localToWorld;
    void Vector3;
  }, 20000); // 36 walks of 40 s, about 5 s with the bigger town
});
