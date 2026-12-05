/**
 * Planet geometry. Planet centre = world origin, three.js Y-up.
 *
 * Nothing in the game may use a fixed world up, latitude/longitude or any other chart with a pole: directions are
 * carried as vectors and moved with parallel transport, orientations are quaternions.
 *
 * The only chart is the azimuthal-equidistant map used to AUTHOR an area (local metres: x east, y north, z up); it is
 * exact at the centre of the area and only singular at its antipode, 283 m of walking away.
 */
import { Matrix4, Quaternion, Vector3 } from 'three';

/** Planet radius in metres. */
export const R = 90;

/** Local up of the north pole, where the piazza lives. Only used as the origin of the authoring chart. */
const POLE = /* @__PURE__ */ new Vector3(0, 1, 0);

const _q = /* @__PURE__ */ new Quaternion();
const _a = /* @__PURE__ */ new Vector3();
const _b = /* @__PURE__ */ new Vector3();
const _m = /* @__PURE__ */ new Matrix4();

export interface TangentFrame {
  east: Vector3;
  north: Vector3;
  up: Vector3;
}

/** Flat local metres of the pole area -> world. */
export function localToWorld(x: number, y: number, z: number, out = new Vector3()): Vector3 {
  const d = Math.hypot(x, y);
  const th = d / R;
  const h = R + z;
  const k = (d > 1e-9 ? Math.sin(th) / d : 1 / R) * h;
  return out.set(x * k, Math.cos(th) * h, -y * k);
}

/** World -> flat local metres of the pole area, returned as (x east, y north, z up). */
export function worldToLocal(p: Vector3, out = new Vector3()): Vector3 {
  const r = p.length();
  const s = Math.hypot(p.x, p.z);
  if (s < 1e-9) return out.set(p.y >= 0 ? 0 : Math.PI * R, 0, r - R);
  const k = (Math.atan2(s, p.y) * R) / s;
  return out.set(p.x * k, -p.z * k, r - R);
}

/** Local "up" (opposite of gravity) at a world position. */
export function upAt(p: Vector3, out = new Vector3()): Vector3 {
  const l = p.length();
  return l > 1e-6 ? out.copy(p).multiplyScalar(1 / l) : out.copy(POLE);
}

/**
 * Orientation of the authoring axes at a world position: rotation that takes the pole frame (east +X, up +Y,
 * north -Z) there along the great circle. Same rule as `bend_frame` in the Blender exporter.
 */
export function tangentQuaternion(p: Vector3, out = new Quaternion()): Quaternion {
  return out.setFromUnitVectors(POLE, upAt(p, _a));
}

/** East / north / up of the authoring chart at a world position. */
export function tangentFrame(
  p: Vector3,
  out: TangentFrame = { east: new Vector3(), north: new Vector3(), up: new Vector3() },
): TangentFrame {
  tangentQuaternion(p, _q);
  out.east.set(1, 0, 0).applyQuaternion(_q);
  out.north.set(0, 0, -1).applyQuaternion(_q);
  upAt(p, out.up);
  return out;
}

/** Remove the component of v along up (in place). */
export function projectOnTangent(v: Vector3, up: Vector3): Vector3 {
  return v.addScaledVector(up, -v.dot(up));
}

/** Parallel transport of a vector between two nearby ups, along the great circle that joins them (in place). */
export function parallelTransport(v: Vector3, fromUp: Vector3, toUp: Vector3): Vector3 {
  return v.applyQuaternion(_q.setFromUnitVectors(fromUp, toUp));
}

/** Rotation that transports anything from one up to another. */
export function transportQuaternion(fromUp: Vector3, toUp: Vector3, out = new Quaternion()): Quaternion {
  return out.setFromUnitVectors(fromUp, toUp);
}

/** Parallel transport + re-orthonormalisation of a unit tangent heading (in place). */
export function transportHeading(h: Vector3, fromUp: Vector3, toUp: Vector3): Vector3 {
  parallelTransport(h, fromUp, toUp);
  projectOnTangent(h, toUp);
  const l = h.length();
  if (l > 1e-6) return h.multiplyScalar(1 / l);
  return anyTangent(toUp, h);
}

/** Some unit vector orthogonal to up. Only a fallback for degenerate input. */
export function anyTangent(up: Vector3, out = new Vector3()): Vector3 {
  const x = Math.abs(up.x);
  const y = Math.abs(up.y);
  const z = Math.abs(up.z);
  out.set(0, 0, 0);
  if (x <= y && x <= z) out.x = 1;
  else if (y <= z) out.y = 1;
  else out.z = 1;
  return projectOnTangent(out, up).normalize();
}

/** Orientation whose +Y is up and whose +Z is the (tangent) forward: the convention of the character model. */
export function headingQuaternion(forward: Vector3, up: Vector3, out = new Quaternion()): Quaternion {
  _a.crossVectors(up, forward).normalize();
  _b.crossVectors(_a, up);
  return out.setFromRotationMatrix(_m.makeBasis(_a, up, _b));
}

/** Orientation of a camera (-Z looks along `dir`) with the given up hint. */
export function lookQuaternion(dir: Vector3, up: Vector3, out = new Quaternion()): Quaternion {
  _a.crossVectors(dir, up);
  if (_a.lengthSq() < 1e-10) anyTangent(_b.copy(dir).normalize(), _a);
  _a.normalize();
  _b.crossVectors(_a, dir).normalize();
  _m.makeBasis(_a, _b, _v.copy(dir).normalize().negate());
  return out.setFromRotationMatrix(_m);
}
const _v = /* @__PURE__ */ new Vector3();

/** Compass heading (radians, 0 = local north, +90 deg = east) -> unit tangent vector at a world position. */
export function headingToVector(heading: number, p: Vector3, out = new Vector3()): Vector3 {
  tangentQuaternion(p, _q);
  return out.set(Math.sin(heading), 0, -Math.cos(heading)).applyQuaternion(_q);
}

/** Unit tangent vector -> compass heading of the authoring chart. Debug and UI only. */
export function vectorToHeading(v: Vector3, p: Vector3): number {
  tangentQuaternion(p, _q).invert();
  _a.copy(v).applyQuaternion(_q);
  return Math.atan2(_a.x, -_a.z);
}

/** Signed angle from a to b about up, positive counter-clockwise seen from above (a turn to the left). */
export function signedAngle(a: Vector3, b: Vector3, up: Vector3): number {
  return Math.atan2(_a.crossVectors(a, b).dot(up), a.dot(b));
}

/** Walking distance between two points, along the great circle at ground level. */
export function surfaceDistance(a: Vector3, b: Vector3): number {
  return R * Math.atan2(_a.crossVectors(a, b).length(), a.dot(b));
}

/** Spherical interpolation of unit vectors. Antipodal input goes through an arbitrary but stable side. */
export function slerpUnit(a: Vector3, b: Vector3, t: number, out = new Vector3()): Vector3 {
  const d = Math.min(1, Math.max(-1, a.dot(b)));
  if (d > 0.9999995) return out.copy(a).lerp(b, t).normalize();
  if (d < -0.9999995) {
    const side = anyTangent(a, _b);
    const th = Math.PI * t;
    return out.copy(a).multiplyScalar(Math.cos(th)).addScaledVector(side, Math.sin(th)).normalize();
  }
  const th = Math.acos(d);
  const s = 1 / Math.sin(th);
  const ka = Math.sin((1 - t) * th) * s;
  const kb = Math.sin(t * th) * s;
  const x = a.x * ka + b.x * kb;
  const y = a.y * ka + b.y * kb;
  const z = a.z * ka + b.z * kb;
  return out.set(x, y, z).normalize();
}
