import { Vector3 } from 'three';
import { beforeAll, describe, expect, it } from 'vitest';
import { BODY, FIXED_DT, MOVE } from '../../src/physics/config';
import { R, localToWorld, surfaceDistance, worldToLocal } from '../../src/physics/planet';
import { Runner, addBox, initRapier, makeWorld } from './rig';

beforeAll(initRapier);

const CIRC = 2 * Math.PI * R;

describe('walking on the sphere', () => {
  for (const ground of ['ball', 'mesh'] as const) {
    for (const heading of [0, Math.PI / 2, 0.73]) {
      it(`runs a full great circle on the ${ground} (heading ${heading}) and comes back`, () => {
        const w = makeWorld(ground);
        const r = new Runner(w, 0, 0, heading);
        const start = r.c.pos.clone();
        const axis = r.c.up.clone().cross(r.heading).normalize();
        let minAlt = Infinity;
        let maxAlt = -Infinity;
        let maxSide = 0;
        let air = 0;
        let dist = 0;
        const prev = r.c.pos.clone();
        const prevFacing = r.c.facing.clone();
        let minFacing = 1;
        let steps = 0;
        while (dist < CIRC && steps < 20000) {
          r.step(1, { run: true });
          steps++;
          dist += surfaceDistance(prev, r.c.pos);
          prev.copy(r.c.pos);
          minAlt = Math.min(minAlt, r.altitude);
          maxAlt = Math.max(maxAlt, r.altitude);
          const s = Math.max(-1, Math.min(1, r.c.pos.clone().normalize().dot(axis)));
          maxSide = Math.max(maxSide, Math.abs(Math.asin(s)) * R);
          if (!r.c.grounded) air++;
          minFacing = Math.min(minFacing, r.c.facing.dot(prevFacing));
          prevFacing.copy(r.c.facing);
        }
        expect(steps).toBeLessThan(20000);
        expect(air).toBe(0);
        // Facets of the mesh sphere dip under the ideal sphere by up to 3 cm.
        expect(minAlt).toBeGreaterThan(ground === 'ball' ? -2e-3 : -0.06);
        expect(maxAlt).toBeLessThan(5e-3);
        expect(maxSide).toBeLessThan(0.05);
        expect(minFacing).toBeGreaterThan(0.999);
        expect(surfaceDistance(start, r.c.pos)).toBeLessThan(0.1);
        w.free();
      });
    }
  }

  it('walks and runs at the tuned speeds and stops without creeping', () => {
    const w = makeWorld();
    const r = new Runner(w);
    r.run(1.5, 1);
    expect(r.c.speed).toBeCloseTo(MOVE.walk, 1);
    r.run(1.5, 1, { run: true });
    expect(r.c.speed).toBeGreaterThan(MOVE.run * 0.99);
    expect(r.c.speed).toBeLessThan(MOVE.run * 1.01);
    const stop = r.c.pos.clone();
    r.run(1.0, 0);
    expect(surfaceDistance(stop, r.c.pos)).toBeLessThan(1.3);
    expect(r.c.speed).toBe(0);
    const rest = r.c.pos.clone();
    r.run(10, 0);
    expect(rest.distanceTo(r.c.pos)).toBeLessThan(1e-3);
    w.free();
  });

  it('diagonals are not faster', () => {
    const w = makeWorld();
    const r = new Runner(w);
    r.run(2, 1, { right: 1 });
    expect(r.c.speed).toBeLessThan(MOVE.walk * 1.02);
    expect(r.c.speed).toBeGreaterThan(MOVE.walk * 0.98);
    w.free();
  });

  it('jumps about 0.9 m and lands once', () => {
    const w = makeWorld();
    const r = new Runner(w, 20, -35);
    r.run(0.5, 0);
    let apex = 0;
    let air = 0;
    let landings = 0;
    r.step(0, { jump: true });
    expect(r.c.jumped).toBe(true);
    for (let i = 0; i < 2 / FIXED_DT; i++) {
      r.step(0);
      apex = Math.max(apex, r.altitude);
      if (!r.c.grounded) air += FIXED_DT;
      if (r.c.landed > 0) {
        landings++;
        expect(r.c.landed).toBeGreaterThan(4);
        r.c.landed = 0;
      }
    }
    expect(apex).toBeGreaterThan(0.86);
    expect(apex).toBeLessThan(0.94);
    expect(air).toBeGreaterThan(0.6);
    expect(air).toBeLessThan(0.8);
    expect(landings).toBe(1);
    expect(r.c.grounded).toBe(true);
    expect(Math.abs(r.altitude)).toBeLessThan(2e-3);
    w.free();
  });

  it('never falls through, even from 25 m up at terminal speed, on a mesh', () => {
    const w = makeWorld('mesh');
    const r = new Runner(w, 50, 60);
    r.c.teleport(localToWorld(50, 60, 25), r.heading, true);
    let min = Infinity;
    r.run(6, 0.3, {}, () => (min = Math.min(min, r.altitude)));
    expect(min).toBeGreaterThan(-0.08);
    expect(r.c.grounded).toBe(true);
    w.free();
  });
});

describe('obstacles', () => {
  for (const kind of ['hull', 'mesh'] as const) {
    for (const h of [0.08, 0.15, 0.21]) {
      it(`climbs a ${h} m curb (${kind}) smoothly and steps down again`, () => {
        const w = makeWorld();
        addBox(w, 0, 4, h - 0.5, [6, 3, 1], 0, 0, kind); // top at h
        const r = new Runner(w);
        let top = -1;
        let maxRate = 0;
        let last = 0;
        const pos = new Vector3();
        const up = new Vector3();
        const f = new Vector3();
        r.run(6, 1, {}, () => {
          r.c.sample(1, pos, up, f);
          const z = pos.length() - R;
          maxRate = Math.max(maxRate, Math.abs(z - last) / FIXED_DT);
          last = z;
          top = Math.max(top, z);
        });
        const l = worldToLocal(r.c.pos);
        expect(l.y).toBeGreaterThan(7); // walked over it
        expect(top).toBeGreaterThan(h - 0.04);
        expect(top).toBeLessThan(h + 0.04);
        expect(Math.abs(r.altitude)).toBeLessThan(3e-3);
        // Visible vertical speed at walking pace; a pop would be above 20 m/s.
        expect(maxRate).toBeLessThan(4.6);
        w.free();
      });
    }

    it(`a 0.32 m block stops it (${kind})`, () => {
      const w = makeWorld();
      addBox(w, 0, 4, 0.32 - 0.5, [6, 3, 1], 0, 0, kind);
      const r = new Runner(w);
      r.run(5, 1);
      const l = worldToLocal(r.c.pos);
      expect(l.y).toBeLessThan(2.5);
      expect(r.altitude).toBeLessThan(0.02);
      w.free();
    });

    it(`stops at a wall without jitter or penetration (${kind})`, () => {
      const w = makeWorld();
      addBox(w, 0, 5, 1.5, [8, 1, 4], 0, 0, kind); // face at y = 4.5
      const r = new Runner(w);
      r.run(3, 1, { run: true });
      let lo = Infinity;
      let hi = -Infinity;
      r.run(4, 1, { run: true }, () => {
        const y = worldToLocal(r.c.pos).y;
        lo = Math.min(lo, y);
        hi = Math.max(hi, y);
      });
      expect(hi - lo).toBeLessThan(2e-3);
      const gap = 4.5 - hi - BODY.radius;
      expect(gap).toBeGreaterThan(0.005);
      expect(gap).toBeLessThan(0.05);
      expect(r.c.speed).toBeLessThan(0.02);
      w.free();
    });

    it(`slides along a 45 degree wall (${kind})`, () => {
      const w = makeWorld();
      addBox(w, 0, 5, 1.5, [30, 1, 4], Math.PI / 4, 0, kind);
      const r = new Runner(w);
      r.run(4, 1);
      let min = Infinity;
      let max = 0;
      r.run(2, 1, {}, () => {
        min = Math.min(min, r.c.speed);
        max = Math.max(max, r.c.speed);
      });
      expect(min).toBeGreaterThan(MOVE.walk * 0.66);
      expect(max).toBeLessThan(MOVE.walk * 0.76);
      w.free();
    });

    it(`rests in an inner corner (${kind})`, () => {
      const w = makeWorld();
      addBox(w, 0, 5, 1.5, [12, 1, 4], 0, 0, kind);
      addBox(w, 5, 0, 1.5, [1, 12, 4], 0, 0, kind);
      const r = new Runner(w);
      r.run(6, 1, { right: 1 });
      const at = r.c.pos.clone();
      let move = 0;
      r.run(3, 1, { right: 1 }, () => (move = Math.max(move, at.distanceTo(r.c.pos))));
      expect(move).toBeLessThan(5e-3);
      const l = worldToLocal(r.c.pos);
      expect(l.x).toBeLessThan(4.5 - BODY.radius);
      expect(l.y).toBeLessThan(4.5 - BODY.radius);
      w.free();
    });

    it(`stands still on a 30 degree ramp, climbs it, cannot climb 60 degrees (${kind})`, () => {
      for (const [deg, climbs] of [
        [30, true],
        [60, false],
      ] as const) {
        const w = makeWorld();
        // A slab tilted so that it rises towards north, its foot at about y = 2.
        const t = (deg * Math.PI) / 180;
        addBox(w, 0, 2 + 3 * Math.cos(t), 3 * Math.sin(t) - 0.5, [6, 6, 1], 0, t, kind);
        const r = new Runner(w);
        r.run(3.2, 1);
        if (climbs) {
          expect(r.altitude).toBeGreaterThan(0.8);
          r.run(0.6, 0);
          const at = r.c.pos.clone();
          r.run(6, 0);
          expect(at.distanceTo(r.c.pos)).toBeLessThan(2e-3);
        } else expect(r.altitude).toBeLessThan(0.6);
        w.free();
      }
    });
  }

  it('walks up a flight of 0.17 m stairs', () => {
    const w = makeWorld();
    for (let i = 0; i < 10; i++) addBox(w, 0, 3 + i * 0.3 + 1.5, (i + 1) * 0.17 - 0.5, [4, 3, 1]);
    const r = new Runner(w);
    let stuck = 0;
    r.run(4.6, 1, {}, () => {
      if (r.time > 0.5 && r.c.speed < 0.4) stuck++;
    });
    expect(r.altitude).toBeGreaterThan(1.4);
    expect(stuck).toBe(0);
    w.free();
  });

  it('is pushed out when something is placed on top of it', () => {
    const w = makeWorld();
    const r = new Runner(w);
    r.run(0.2, 0);
    addBox(w, 0.15, 0, 1, [0.5, 2, 2]);
    w.step();
    r.run(0.5, 0);
    const l = worldToLocal(r.c.pos);
    expect(l.x).toBeLessThan(0.15 - 0.25 - BODY.radius + 0.05);
    w.free();
  });

  it('cannot squeeze through a gap narrower than its body but passes a door', () => {
    for (const [gap, pass] of [
      [0.4, false],
      [0.9, true],
    ] as const) {
      const w = makeWorld();
      addBox(w, -3 - gap / 2, 4, 1.5, [6, 0.4, 4]);
      addBox(w, 3 + gap / 2, 4, 1.5, [6, 0.4, 4]);
      const r = new Runner(w);
      r.run(6, 1);
      expect(worldToLocal(r.c.pos).y > 5).toBe(pass);
      w.free();
    }
  });
});
