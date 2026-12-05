// Area suns of the planet layout (docs/PLANET_LAYOUT.md; built by blender/scripts/olw/planet_layout.py into
// public/world/planet.json). Every area has its own sun and moon, chosen for that place; between areas they blend with
// compact weights, exactly 1 inside the core of an area. Same formulas as planet_layout.weights / sun_at, so that the
// real-time sun agrees with the baked light. Without planet.json the world keeps its single sun (the approved piazza).
import * as THREE from 'three';

export type V3 = [number, number, number];
export interface Anchor { name: string; c: V3; core: number; fall: number; sun: V3; moon: V3 }
export interface StaticFile { name: string; static: string; meta?: string; inst?: string; bin?: string }
export interface PlanetLayout { R: number; anchors: Anchor[]; areas: Record<string, { x: number; y: number; yaw: number }>; files?: { planet?: string; areas?: StaticFile[] } }

export const MIN_ELEV = 6;                 // degrees: the blended sun or moon never sets inside the walkable world
const smooth = (e0: number, e1: number, x: number) => { const t = THREE.MathUtils.clamp((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); };
const _d = new THREE.Vector3(), _t = new THREE.Vector3();

export async function loadPlanetLayout(base = '/world/'): Promise<PlanetLayout | null> {
  try { const r = await fetch(`${base}planet.json`); if (!r.ok) return null; return await r.json() as PlanetLayout; } catch { return null; }
}

export class AreaSuns {
  readonly c: THREE.Vector3[]; readonly sun: THREE.Vector3[]; readonly moon: THREE.Vector3[]; readonly w: number[];
  constructor(readonly L: PlanetLayout) {
    this.c = L.anchors.map(a => new THREE.Vector3().fromArray(a.c).normalize()); this.sun = L.anchors.map(a => new THREE.Vector3().fromArray(a.sun)); this.moon = L.anchors.map(a => new THREE.Vector3().fromArray(a.moon)); this.w = L.anchors.map(() => 0);
  }
  index(name: string) { return this.L.anchors.findIndex(a => a.name === name); }
  /** Blend weights at a world position (any height): this.w, summing to 1. */
  weights(p: THREE.Vector3): number[] {
    const R = this.L.R, d = _d.copy(p).normalize(), A = this.L.anchors, w = this.w; let S = 0;
    for (let i = 0; i < A.length; i++) { const s = Math.acos(THREE.MathUtils.clamp(d.dot(this.c[i]), -1, 1)) * R; w[i] = smooth(A[i].core + A[i].fall, A[i].core, s); S += w[i]; }
    if (S < 1e-9) { S = 0; for (let i = 0; i < A.length; i++) { const s = Math.acos(THREE.MathUtils.clamp(d.dot(this.c[i]), -1, 1)) * R; w[i] = 1 / Math.pow(1e-3 + Math.max(s - A[i].core, 0), 4); S += w[i]; } }
    for (let i = 0; i < A.length; i++) w[i] /= S;
    return w;
  }
  /** Blended sun (key 'sun') or moon at world position p into out. Returns the anchor index when one area alone decides
   *  (weight exactly 1: its direction is copied as it is), otherwise -1. */
  at(p: THREE.Vector3, key: 'sun' | 'moon', out: THREE.Vector3): number {
    const w = this.weights(p), V = key === 'sun' ? this.sun : this.moon;
    for (let i = 0; i < w.length; i++) if (w[i] === 1) { out.copy(V[i]); return i; }
    out.set(0, 0, 0); for (let i = 0; i < w.length; i++) if (w[i] > 0) out.addScaledVector(V[i], w[i]);
    out.normalize(); const up = _d.copy(p).normalize(), e = Math.sin(THREE.MathUtils.degToRad(MIN_ELEV)), dd = out.dot(up);
    if (dd < e) { _t.copy(out).addScaledVector(up, -dd).normalize(); out.copy(_t).multiplyScalar(Math.sqrt(1 - e * e)).addScaledVector(up, e); }
    return -1;
  }
}
