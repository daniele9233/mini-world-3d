/**
 * Lobos and Lanzarote on Corralejo's horizon (src/world/islands.ts): Corralejo's frame must agree with the Blender side
 * (planet_layout.CORR: the numbers below come from it, in three.js axes), the islands belong to Corralejo only, and the
 * sea horizon dips as seen from the camera height.
 */
import { readFileSync } from 'node:fs';
import { Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { AreaSuns, type PlanetLayout } from '../../src/world/planetLayout';
import { corralejoFrame, horizonDip, islandWeight, localAxes, lanzaroteHeight, lobosHeight } from '../../src/world/islands';

const L = JSON.parse(readFileSync('public/world/planet.json', 'utf8')) as PlanetLayout;
const near = (a: Vector3, b: number[], eps = 1e-5) => expect(a.distanceTo(new Vector3(b[0], b[1], b[2]))).toBeLessThan(eps);

describe('Corralejo frame for the islands', () => {
  const f = corralejoFrame(L)!;
  it('matches planet_layout.CORR (origin, local north and east)', () => {
    near(f.c, [0.258789, 0.01524, 0.965814]); near(f.n, [0.003944, -0.999884, 0.014721]); near(f.e, [-0.965926, 0, 0.258819]);
  });
  it('carries north across the town within two degrees of the chart (P8 lungomare, local 26, 50)', () => {
    const u = new Vector3(-0.049423, -0.507546, 0.860206).normalize(), n = new Vector3(), e = new Vector3();
    localAxes(f, u, n, e);
    expect(n.angleTo(new Vector3(-0.082689, -0.856222, -0.509947)) * 180 / Math.PI).toBeLessThan(2);
    expect(Math.abs(n.dot(u))).toBeLessThan(1e-6); expect(e.dot(n.clone().cross(u))).toBeGreaterThan(0.999999);
  });
});

describe('island weight and horizon', () => {
  const s = new AreaSuns(L), f = corralejoFrame(L)!;
  it('is 1 in Corralejo and 0 in the piazza', () => {
    expect(islandWeight(s, f.c.clone().multiplyScalar(L.R + 1.6))).toBeCloseTo(1, 6);
    expect(islandWeight(s, new Vector3(0, L.R + 1.6, 0))).toBe(0);
  });
  it('dips the sea horizon by about 15 degrees at eye height and not at all at sea level', () => {
    expect(horizonDip(L.R + 1.6)).toBeGreaterThan(12); expect(horizonDip(L.R + 1.6)).toBeLessThan(18);
    expect(horizonDip(L.R - 1.6)).toBe(0);
  });
});

describe('silhouettes (degrees above the sea horizon, bearing from local north)', () => {
  it('puts Lanzarote to the north and north-east, highest on Los Ajaches', () => {
    expect(lanzaroteHeight(0)).toBeGreaterThan(0.2); expect(lanzaroteHeight(23.5)).toBeGreaterThan(2.4);
    expect(lanzaroteHeight(23.5)).toBeGreaterThan(lanzaroteHeight(4.5)); expect(lanzaroteHeight(-40)).toBe(0); expect(lanzaroteHeight(120)).toBe(0);
  });
  it('puts Lobos to the east-north-east, its crater cone at the north end', () => {
    expect(lobosHeight(63.5)).toBeGreaterThan(2.2); expect(lobosHeight(78)).toBeGreaterThan(0.2); expect(lobosHeight(78)).toBeLessThan(0.8);
    expect(lobosHeight(30)).toBe(0); expect(lobosHeight(100)).toBe(0);
  });
});
