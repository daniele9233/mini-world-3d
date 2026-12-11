// Lobos and Lanzarote on Corralejo's horizon (docs/CORRALEJO_RIFINITURA.md): far silhouettes painted by the sky at the
// sea horizon, never islands on the terrain. Bearings are Corralejo's local compass (0 = north, 90 = east), as from the
// real town: Lanzarote's south coast to the north and north-east (Playa Blanca, Montaña Roja, Los Ajaches), Lobos to the
// east-north-east with its crater cone, La Caldera, at the north end (as in the walking-tour video from the promenade).
// Heights are degrees above the sea horizon, the real ones times a factor (x) so that they read on the tiny planet: Lobos,
// the nearer, a little more, so that its cone still shows over the wide east beach from the promenade.
// The same profile data gives the shader code (sky.ts) and the heights checked by the tests.
import * as THREE from 'three';
import type { AreaSuns, PlanetLayout } from './planetLayout';

export const SEA = -1.6;                   // planet_layout.SEA: the sea surface lies 1.6 m below the land radius

type Op = ['ridge', number, number, number, number, number]          // a0, a1, rise, fall, h: a flat band of land
  | ['hill', number, number, number]                                 // centre, half width, h: a rounded hill
  | ['cone', number, number, number, number, number, number]         // centre, left / right half width, h, power, top rounding
  | ['notch', number, number, number];                               // centre, half width, depth: a ravine between summits
interface Profile { x: number; ops: Op[]; ripple: [number, number, number] }   // x: height factor; ripple: small irregularities

const LANZAROTE: Profile = { x: 1.8, ripple: [0.03, 2.3, 0.71], ops: [
  ['ridge', -9, 52, 4, 9, 0.20],                                     // low coast, Punta Pechiguera .. towards Puerto del Carmen
  ['hill', -2, 3, 0.42], ['hill', 8, 3.5, 0.5],                      // low hills behind Playa Blanca
  ['cone', 4.5, 2.2, 2.4, 0.74, 1.2, 0.12],                          // Montaña Roja
  ['ridge', 15, 33, 5, 7, 1.12],                                     // Los Ajaches
  ['hill', 19.5, 4.5, 1.58], ['hill', 23.5, 4, 1.74], ['hill', 27.8, 4.2, 1.62],
  ['notch', 21.6, 1.1, 0.16], ['notch', 25.8, 1.0, 0.14],
  ['hill', 44, 6, 0.52], ['hill', 49.5, 4, 0.44],                    // far mountains, more haze
] };
const LOBOS: Profile = { x: 2.3, ripple: [0.04, 1.9, 0.83], ops: [
  ['ridge', 58.5, 86, 2.5, 3.5, 0.24],                               // the low lava island
  ['cone', 63.5, 8, 5.5, 1.55, 1.2, 0.3],                            // La Caldera: broad, round-topped, gentler to the north
  ['hill', 72, 2.5, 0.38], ['hill', 79.5, 2, 0.33],                  // small cones on the plain
] };

const sm = (e0: number, e1: number, x: number) => { const t = THREE.MathUtils.clamp((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); };
function evalProfile(p: Profile, a: number): number {
  let h = 0;
  for (const o of p.ops) {
    if (o[0] === 'ridge') h = Math.max(h, o[5] * sm(o[1] - o[3], o[1], a) * (1 - sm(o[2], o[2] + o[4], a)));
    else if (o[0] === 'hill') h = Math.max(h, o[3] * (1 - sm(0, 1, Math.abs(a - o[1]) / o[2])));
    else if (o[0] === 'cone') { const x = (a - o[1]) / (a < o[1] ? o[2] : o[3]), r = o[6], s = Math.sqrt(x * x + r * r) - r; h = Math.max(h, o[4] * Math.pow(THREE.MathUtils.clamp(1 - s / (Math.sqrt(1 + r * r) - r), 0, 1), o[5])); }
    else h -= o[3] * (1 - sm(0, 1, Math.abs(a - o[1]) / o[2]));
  }
  if (h > 0.05) h += p.ripple[0] * Math.sin(a * p.ripple[1]) * Math.sin(a * p.ripple[2]);
  return Math.max(h, 0) * p.x;
}
const f = (x: number) => (Number.isInteger(x) ? x.toFixed(1) : String(x));
function glslProfile(name: string, p: Profile): string {
  const lines = p.ops.map(o => {
    if (o[0] === 'ridge') return `h = max(h, ${f(o[5])} * smoothstep(${f(o[1] - o[3])}, ${f(o[1])}, a) * (1. - smoothstep(${f(o[2])}, ${f(o[2] + o[4])}, a)));`;
    if (o[0] === 'hill') return `h = max(h, ${f(o[3])} * (1. - smoothstep(0., 1., abs(a - ${f(o[1])}) / ${f(o[2])})));`;
    if (o[0] === 'cone') return `{ float x = (a - ${f(o[1])}) / (a < ${f(o[1])} ? ${f(o[2])} : ${f(o[3])}); float s = sqrt(x*x + ${f(o[6] * o[6])}) - ${f(o[6])}; h = max(h, ${f(o[4])} * pow(clamp(1. - s / ${f(Math.sqrt(1 + o[6] * o[6]) - o[6])}, 0., 1.), ${f(o[5])})); }`;
    return `h -= ${f(o[3])} * (1. - smoothstep(0., 1., abs(a - ${f(o[1])}) / ${f(o[2])}));`;
  });
  return `float ${name}(float a){ float h = 0.; ${lines.join(' ')} if (h > .05) h += ${f(p.ripple[0])} * sin(a * ${f(p.ripple[1])}) * sin(a * ${f(p.ripple[2])}); return max(h, 0.) * ${f(p.x)}; }`;
}

/** Height (degrees above the sea horizon) of each island at a bearing (degrees from Corralejo's north, towards east). */
export const lanzaroteHeight = (a: number) => evalProfile(LANZAROTE, a);
export const lobosHeight = (a: number) => evalProfile(LOBOS, a);
/** GLSL: float lanzarote(float bearing), float lobos(float bearing), the same numbers. */
export const ISLANDS_GLSL = glslProfile('lanzarote', LANZAROTE) + '\n' + glslProfile('lobos', LOBOS);

export interface IslandFrame { c: THREE.Vector3; n: THREE.Vector3; e: THREE.Vector3 }
const Z = new THREE.Vector3(0, 0, 1), _q = new THREE.Quaternion();

/** Corralejo's frame (planet_layout.CORR) at its origin, in three.js axes: c up, n local north, e local east. */
export function corralejoFrame(L: PlanetLayout): IslandFrame | null {
  const a = L.areas?.corralejo; if (!a) return null;
  const s = Math.hypot(a.x, a.y), th = s / L.R, ph = Math.atan2(a.y, a.x), yaw = THREE.MathUtils.degToRad(a.yaw);
  const c = new THREE.Vector3(Math.sin(th) * Math.cos(ph), Math.sin(th) * Math.sin(ph), Math.cos(th));   // chart_dir (pole +Z)
  const q = new THREE.Quaternion().setFromUnitVectors(Z, c);                                              // transport(c)
  const n = new THREE.Vector3(-Math.sin(yaw), Math.cos(yaw), 0).applyQuaternion(q), e = new THREE.Vector3(Math.cos(yaw), Math.sin(yaw), 0).applyQuaternion(q);
  const t = (v: THREE.Vector3) => new THREE.Vector3(v.x, v.z, -v.y);                                     // Blender -> three.js axes
  return { c: t(c), n: t(n), e: t(e) };
}

/** Corralejo's local north and east at the unit direction u: its frame carried from the origin along the great circle. */
export function localAxes(fr: IslandFrame, u: THREE.Vector3, n: THREE.Vector3, e: THREE.Vector3): void {
  _q.setFromUnitVectors(fr.c, u); n.copy(fr.n).applyQuaternion(_q); n.addScaledVector(u, -n.dot(u)).normalize(); e.crossVectors(n, u).normalize();
}

/** How much of Corralejo is around the point p (sum of its area weights): 1 in town and on the dunes, 0 elsewhere. */
export function islandWeight(s: AreaSuns, p: THREE.Vector3): number {
  const w = s.weights(p); let k = 0; s.L.anchors.forEach((a, i) => { if (a.name.startsWith('corralejo')) k += w[i]; }); return Math.min(k, 1);
}

/** Dip of the sea horizon (degrees below the local horizontal) for an eye at distance r from the planet centre. */
export function horizonDip(r: number, R = 90): number {
  const k = (R + SEA) / r; return k >= 1 ? 0 : THREE.MathUtils.radToDeg(Math.acos(k));
}
