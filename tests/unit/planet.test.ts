import { Quaternion, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import {
  R,
  anyTangent,
  headingQuaternion,
  headingToVector,
  localToWorld,
  lookQuaternion,
  parallelTransport,
  projectOnTangent,
  signedAngle,
  slerpUnit,
  surfaceDistance,
  tangentFrame,
  tangentQuaternion,
  transportHeading,
  upAt,
  vectorToHeading,
  worldToLocal,
} from '../../src/physics/planet';

const near = (a: Vector3, b: Vector3, eps = 1e-6) => expect(a.distanceTo(b)).toBeLessThan(eps);

describe('local chart', () => {
  it('puts the pole at +Y, east at +X and north at -Z', () => {
    near(localToWorld(0, 0, 0), new Vector3(0, R, 0));
    const e = localToWorld(0.01, 0, 0).sub(localToWorld(0, 0, 0)).normalize();
    const n = localToWorld(0, 0.01, 0).sub(localToWorld(0, 0, 0)).normalize();
    expect(e.x).toBeCloseTo(1, 3);
    expect(n.z).toBeCloseTo(-1, 3);
    near(localToWorld(0, 0, 3), new Vector3(0, R + 3, 0));
  });

  it('is azimuthal equidistant (same formula as the Blender bend)', () => {
    for (const [x, y, z] of [[12, -7, 2], [-30, 44, 0], [0.5, 0, -1], [100, 60, 9]] as const) {
      const d = Math.hypot(x, y);
      const th = d / R;
      const k = Math.sin(th) / d;
      const bend = new Vector3(x * k * (R + z), y * k * (R + z), Math.cos(th) * (R + z)); // Blender Z-up
      near(localToWorld(x, y, z), new Vector3(bend.x, bend.z, -bend.y), 1e-9); // (x, y, z) -> (x, z, -y)
      expect(surfaceDistance(localToWorld(0, 0, 0), localToWorld(x, y, 0))).toBeCloseTo(d, 6);
    }
  });

  it('round trips', () => {
    let seed = 7;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) * 2 - 1;
    for (let i = 0; i < 500; i++) {
      const p = new Vector3(rnd(), rnd(), rnd()).normalize().multiplyScalar(R + rnd() * 10);
      const l = worldToLocal(p);
      near(localToWorld(l.x, l.y, l.z), p, 1e-6);
    }
    near(worldToLocal(new Vector3(0, R + 1, 0)), new Vector3(0, 0, 1));
    const s = worldToLocal(new Vector3(0, -R, 0));
    near(localToWorld(s.x, s.y, s.z), new Vector3(0, -R, 0), 1e-6);
  });
});

describe('frames', () => {
  it('tangent frame is orthonormal, right handed and matches the derivative of the chart along the radius', () => {
    for (const [x, y] of [[0, 0], [10, 0], [0, -20], [-60, 35], [150, 80], [0, 282]] as const) {
      const p = localToWorld(x, y, 0);
      const f = tangentFrame(p);
      for (const v of [f.east, f.north, f.up]) expect(v.length()).toBeCloseTo(1, 9);
      expect(f.east.dot(f.north)).toBeCloseTo(0, 9);
      expect(f.east.dot(f.up)).toBeCloseTo(0, 9);
      near(f.east.clone().cross(f.north), f.up, 1e-9);
      if (x || y) {
        const d = Math.hypot(x, y);
        const h = 1e-4;
        const num = localToWorld(x + (x / d) * h, y + (y / d) * h, 0).sub(p).divideScalar(h);
        const ana = f.east.clone().multiplyScalar(x / d).addScaledVector(f.north, y / d);
        near(num.normalize(), ana.normalize(), 1e-3);
      }
    }
  });

  it('has no singularity at either pole', () => {
    for (const p of [new Vector3(0, R, 0), new Vector3(0, -R, 0), new Vector3(1e-7, -R, 0), new Vector3(R, 0, 0)]) {
      const f = tangentFrame(p);
      for (const v of [f.east, f.north, f.up]) {
        expect(Number.isFinite(v.x + v.y + v.z)).toBe(true);
        expect(v.length()).toBeCloseTo(1, 6);
      }
      near(new Vector3(0, 1, 0).applyQuaternion(tangentQuaternion(p)), upAt(p), 1e-6);
    }
  });

  it('heading quaternion: +Y up, +Z forward; look quaternion: -Z forward', () => {
    const p = localToWorld(33, -80, 0);
    const up = upAt(p);
    const fwd = headingToVector(1.1, p);
    const q = headingQuaternion(fwd, up);
    near(new Vector3(0, 1, 0).applyQuaternion(q), up);
    near(new Vector3(0, 0, 1).applyQuaternion(q), fwd);
    const c = lookQuaternion(fwd, up);
    near(new Vector3(0, 0, -1).applyQuaternion(c), fwd);
    near(new Vector3(0, 1, 0).applyQuaternion(c), up);
    expect(Number.isFinite(lookQuaternion(up.clone().negate(), up).x)).toBe(true);
  });

  it('compass heading round trips and is clockwise from north', () => {
    const p = localToWorld(20, 12, 0);
    const f = tangentFrame(p);
    near(headingToVector(0, p), f.north, 1e-9);
    near(headingToVector(Math.PI / 2, p), f.east, 1e-9);
    for (const h of [-3, -1, 0.4, 2.5]) expect(vectorToHeading(headingToVector(h, p), p)).toBeCloseTo(h, 9);
    expect(signedAngle(f.north, f.east, f.up)).toBeCloseTo(-Math.PI / 2, 9);
  });
});

describe('transport', () => {
  it('keeps a heading on its great circle all the way round, over both poles, without drift or flips', () => {
    for (const start of [localToWorld(3.4, -11.5, 0), localToWorld(0, 0, 0), localToWorld(40, 90, 0)]) {
      const p = start.clone();
      const up = upAt(p);
      const h = headingToVector(0.37, p);
      const h0 = h.clone();
      const axis = up.clone().cross(h).normalize(); // normal of the great circle
      const steps = 40000;
      const ds = (2 * Math.PI * R) / steps;
      const nu = new Vector3();
      const prev = h.clone();
      for (let i = 0; i < steps; i++) {
        p.addScaledVector(h, ds).setLength(R);
        upAt(p, nu);
        transportHeading(h, up, nu);
        up.copy(nu);
        expect(h.dot(prev)).toBeGreaterThan(0.999);
        prev.copy(h);
        if (Math.abs(up.dot(axis)) > 1e-6) throw new Error(`left the great circle at ${i}`);
      }
      near(p, start, 2e-3 * R);
      expect(h.dot(h0)).toBeGreaterThan(0.99999);
    }
  });

  it('transports exactly through the poles', () => {
    const a = new Vector3(0.001, 1, 0).normalize();
    const b = new Vector3(-0.001, 1, 0).normalize();
    const v = new Vector3(0, 0, 1);
    near(parallelTransport(v.clone(), a, b), v, 1e-9);
    const along = projectOnTangent(new Vector3(-1, 0, 0), a).normalize();
    const t = parallelTransport(along.clone(), a, b);
    expect(Math.abs(t.dot(b))).toBeLessThan(1e-9);
    expect(t.dot(along)).toBeGreaterThan(0.9999);
  });

  it('holonomy of a triangle equals its solid angle (sanity of the transport rule)', () => {
    const A = new Vector3(0, 1, 0);
    const B = new Vector3(1, 0, 0);
    const C = new Vector3(0, 0, 1);
    const v = new Vector3(1, 0, 0);
    const w = v.clone();
    for (const [f, t] of [[A, B], [B, C], [C, A]] as const) parallelTransport(w, f, t);
    expect(Math.abs(signedAngle(v, w, A))).toBeCloseTo(Math.PI / 2, 9); // octant = 4*pi/8
  });
});

describe('helpers', () => {
  it('anyTangent is a unit tangent everywhere', () => {
    for (const u of [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0.577, 0.577, 0.577], [-0.2, -0.97, 0.1]] as const) {
      const up = new Vector3(...u).normalize();
      const t = anyTangent(up);
      expect(t.length()).toBeCloseTo(1, 9);
      expect(t.dot(up)).toBeCloseTo(0, 9);
    }
  });

  it('slerpUnit stays on the sphere, also for equal and antipodal input', () => {
    const a = new Vector3(0, 1, 0);
    for (const b of [a.clone(), new Vector3(0, -1, 0), new Vector3(1, 0, 0), new Vector3(1e-5, 1, 0).normalize()]) {
      for (const t of [0, 0.3, 0.5, 1]) {
        const v = slerpUnit(a, b, t);
        expect(v.length()).toBeCloseTo(1, 9);
        if (t === 0) near(v, a, 1e-6);
        if (t === 1) near(v, b, 1e-6);
      }
    }
    near(slerpUnit(a, new Vector3(1, 0, 0), 0.5), new Vector3(1, 1, 0).normalize(), 1e-9);
  });

  it('headings do not depend on quaternion sign', () => {
    const q = new Quaternion(0.1, 0.2, 0.3, 0.9).normalize();
    const n = new Quaternion(-q.x, -q.y, -q.z, -q.w);
    near(new Vector3(1, 2, 3).applyQuaternion(q), new Vector3(1, 2, 3).applyQuaternion(n));
  });
});
