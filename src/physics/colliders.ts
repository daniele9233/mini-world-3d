/**
 * Static collision of the world.
 *
 * `public/world/colliders.glb` if the lead exported it: meshes named `col_<surface>_*` become triangle meshes and
 * `hull_<surface>_*` convex hulls, positions already in world space. A name containing `_nocam` is ignored by the
 * camera (thin poles, chairs, string lights). Otherwise the blockout: planet ball, building prisms, fountain.
 *
 * Every collider is created in world coordinates without a body, so query results are in world space too.
 */
import type RAPIER from '@dimforge/rapier3d-compat';
import { Mesh, Vector3, type Object3D } from 'three';
import { BUILDING_DEPTH, FOUNTAIN, FRONTS, footprint } from './blockout';
import { R, localToWorld } from './planet';
import { surfaceFromName, type SurfaceTag } from './surfaces';

type Rapier = typeof RAPIER;

export interface ColliderSet {
  source: 'glb' | 'blockout';
  colliders: RAPIER.Collider[];
  surface: Map<number, SurfaceTag>;
  /** Handles the camera looks through. */
  transparent: Set<number>;
  triangles: number;
  /** Names of the exported meshes that became colliders. */
  names: string[];
  /** True when the fountain is the engine's stand-in (no `*fountain*` collider exported). */
  fountainFallback: boolean;
  /** Handle of the safety ball under the ground, if any. */
  safety: number | null;
  dispose(): void;
}

function makeSet(world: RAPIER.World, source: ColliderSet['source']): ColliderSet {
  const set: ColliderSet = {
    source,
    colliders: [],
    surface: new Map(),
    transparent: new Set(),
    triangles: 0,
    names: [],
    fountainFallback: false,
    safety: null,
    dispose() {
      for (const c of set.colliders) world.removeCollider(c, false);
      set.colliders.length = 0;
      set.surface.clear();
      set.transparent.clear();
    },
  };
  return set;
}

function add(set: ColliderSet, world: RAPIER.World, desc: RAPIER.ColliderDesc, tag: SurfaceTag, nocam = false): void {
  const c = world.createCollider(desc.setFriction(0.7));
  set.colliders.push(c);
  set.surface.set(c.handle, tag);
  if (nocam) set.transparent.add(c.handle);
}

/** Vertical prism over a convex polygon given in local metres, bent on the planet. */
function prism(poly: readonly (readonly [number, number])[], z0: number, z1: number): Float32Array {
  const out = new Float32Array(poly.length * 6);
  const v = new Vector3();
  poly.forEach(([x, y], i) => {
    localToWorld(x, y, z0, v).toArray(out, i * 6);
    localToWorld(x, y, z1, v).toArray(out, i * 6 + 3);
  });
  return out;
}

function circle(cx: number, cy: number, r: number, n = 28): [number, number][] {
  return Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  });
}

export function buildBlockout(rapier: Rapier, world: RAPIER.World): ColliderSet {
  const set = makeSet(world, 'blockout');
  add(set, world, rapier.ColliderDesc.ball(R), 'auto');
  for (const f of FRONTS) {
    const hull = rapier.ColliderDesc.convexHull(prism(footprint(f, BUILDING_DEPTH), -1, f.height));
    if (hull) add(set, world, hull, 'stone');
  }
  const { x, y, radius, rim, water } = FOUNTAIN;
  const stone = rapier.ColliderDesc.convexHull(prism(circle(x, y, radius), -0.5, rim));
  if (stone) add(set, world, stone, 'stone');
  // Keeps her out of the water; the camera sees through it.
  const basin = rapier.ColliderDesc.convexHull(prism(circle(x, y, water), -0.5, 3.2));
  if (basin) add(set, world, basin, 'water', true);
  return set;
}

export function buildFromScene(rapier: Rapier, world: RAPIER.World, root: Object3D): ColliderSet {
  const set = makeSet(world, 'glb');
  root.updateMatrixWorld(true);
  const v = new Vector3();
  const names: string[] = [];
  root.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    const name = o.name || o.parent?.name || '';
    const kind = /^(col|hull)_/i.exec(name)?.[1]?.toLowerCase();
    if (!kind) return;
    const pos = o.geometry.getAttribute('position');
    const pts = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld).toArray(pts, i * 3);
    const nocam = /_nocam(_|$|\.)/i.test(name);
    const tag = surfaceFromName(name);
    if (kind === 'hull') {
      const desc = rapier.ColliderDesc.convexHull(pts);
      if (desc) add(set, world, desc, tag, nocam);
      names.push(name);
      return;
    }
    const index = o.geometry.getIndex();
    const flat = index ? Uint32Array.from(index.array) : Uint32Array.from({ length: pos.count }, (_, i) => i);
    // Plain boxes (8 corners) are exported with one side only: walk on their top, laid on the curve. The terrain and
    // the other meshes already follow the ground.
    const [bpts, idx] = pos.count === 8 ? bendToPlanet(...boxTop(pts)) : [pts, flat];
    set.triangles += idx.length / 3;
    add(set, world, rapier.ColliderDesc.trimesh(bpts, idx), tag, nocam);
    names.push(name);
  });
  set.names = names;
  addMissing(rapier, world, set, names);
  return set;
}

/**
 * Large flat walkable boxes (Corralejo's avenida is one box of 25 x 46 m) are chords of the planet: in the middle they
 * fall below the ground and she walks on the terrain, centimetres under the drawn pavement. Split every triangle into
 * pieces of about BEND_EDGE metres laid on the curve (direction and height above the centre interpolated). Dense
 * meshes, like the piazza's, are left as they are.
 */
const BEND_EDGE = 1;
/** The 4 upper corners of an 8-corner box (farther from the planet centre), as two triangles. */
function boxTop(pts: Float32Array): [Float32Array, Uint32Array] {
  const P = Array.from({ length: 8 }, (_, i) => new Vector3(pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2]));
  const top = P.sort((p, q) => q.length() - p.length()).slice(0, 4);
  const c = top.reduce((s, p) => s.add(p), new Vector3()).multiplyScalar(0.25);
  const up = c.clone().normalize();
  const e1 = top[0]!.clone().sub(c).projectOnPlane(up).normalize();
  const e2 = up.clone().cross(e1);
  top.sort((p, q) => {
    const dp = p.clone().sub(c), dq = q.clone().sub(c);
    return Math.atan2(dp.dot(e2), dp.dot(e1)) - Math.atan2(dq.dot(e2), dq.dot(e1));
  });
  return [Float32Array.from(top.flatMap((p) => [p.x, p.y, p.z])), Uint32Array.from([0, 1, 2, 0, 2, 3])];
}
function bendToPlanet(pts: Float32Array, idx: Uint32Array): [Float32Array, Uint32Array] {
  const P = (i: number) => new Vector3(pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2]);
  const outP: number[] = [];
  const outI: number[] = [];
  const _d = new Vector3();
  for (let t = 0; t < idx.length; t += 3) {
    const a = P(idx[t]!), b = P(idx[t + 1]!), c = P(idx[t + 2]!);
    const n = Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) / BEND_EDGE);
    const base = outP.length / 3;
    if (n <= 1) {
      outP.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
      outI.push(base, base + 1, base + 2);
      continue;
    }
    const la = a.length(), lb = b.length(), lc = c.length();
    const row = (i: number) => base + (i * (i + 1)) / 2; // vertex (i, j), 0 <= j <= i, on a triangular grid
    for (let i = 0; i <= n; i++)
      for (let j = 0; j <= i; j++) {
        const u = 1 - i / n, v = (i - j) / n, w = j / n;
        _d.set(0, 0, 0).addScaledVector(a, u).addScaledVector(b, v).addScaledVector(c, w);
        _d.setLength(u * la + v * lb + w * lc);
        outP.push(_d.x, _d.y, _d.z);
      }
    for (let i = 0; i < n; i++)
      for (let j = 0; j <= i; j++) {
        outI.push(row(i) + j, row(i + 1) + j, row(i + 1) + j + 1);
        if (j < i) outI.push(row(i) + j, row(i + 1) + j + 1, row(i) + j + 1);
      }
  }
  return [Float32Array.from(outP), Uint32Array.from(outI)];
}

/**
 * What the exported colliders do not cover yet: the fountain (the brief requires that she cannot walk into it) and the
 * rest of the planet, held by a ball just under the ground so that she never falls through the world.
 */
function addMissing(rapier: Rapier, world: RAPIER.World, set: ColliderSet, names: string[]): void {
  if (!names.some((n) => /fountain|fontana/i.test(n))) {
    set.fountainFallback = true;
    const { x, y, radius, rim, water } = FOUNTAIN;
    const stone = rapier.ColliderDesc.convexHull(prism(circle(x, y, radius), -0.5, rim));
    if (stone) add(set, world, stone, 'stone');
    const basin = rapier.ColliderDesc.convexHull(prism(circle(x, y, water), -0.5, 3.2));
    if (basin) add(set, world, basin, 'water', true);
  }
  // safety net only when the planet terrain is not exported: below the sea floor, so that it never holds her up in the air
  const terrain = names.some((n) => /terrain/i.test(n));
  add(set, world, rapier.ColliderDesc.ball(terrain ? R - 8 : R - 0.035), 'auto');
  if (terrain) set.safety = set.colliders[set.colliders.length - 1]!.handle;
}
