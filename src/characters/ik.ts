/**
 * Procedural layers applied after the animation mixer: two-bone foot IK on the real ground, head look-at, lean.
 * All rotations are done in world space and converted back to the bone's parent space, so nothing depends on how the
 * bones of a rig happen to be oriented.
 */
import { Quaternion, Vector3, type Bone, type Object3D } from 'three';
import { physics, type GroundHit } from '../physics/queries';

const _qa = new Quaternion();
const _qb = new Quaternion();
const _qc = new Quaternion();
const _a = new Vector3();
const _b = new Vector3();
const _c = new Vector3();
const _d = new Vector3();
const _hip = new Vector3();
const _knee = new Vector3();
const _ankle = new Vector3();
const _pole = new Vector3();
const _down = new Vector3();
const _ly = new Quaternion();
const _lp = new Quaternion();
const _lr = new Vector3();

/** Rotate a bone by a world-space rotation, keeping its children attached. */
export function rotateWorld(bone: Object3D, q: Quaternion): void {
  const parent = bone.parent;
  bone.getWorldQuaternion(_qa);
  _qa.premultiply(q);
  if (parent) {
    parent.getWorldQuaternion(_qb).invert();
    _qa.premultiply(_qb);
  }
  bone.quaternion.copy(_qa);
  bone.updateMatrixWorld(true);
}

export interface Leg {
  up: Bone;
  mid: Bone;
  end: Bone;
  toe: Bone | null;
  lengthA: number;
  lengthB: number;
  /** Ankle height above the floor in the rest pose. */
  ankle: number;
  /** Smoothed corrections. */
  lift: number;
  readonly normal: Vector3;
  readonly hit: GroundHit;
}

export function makeLeg(up: Bone, mid: Bone, end: Bone, toe: Bone | null, root: Object3D): Leg {
  root.updateMatrixWorld(true);
  up.getWorldPosition(_a);
  mid.getWorldPosition(_b);
  end.getWorldPosition(_c);
  root.worldToLocal(_d.copy(_c));
  return {
    up,
    mid,
    end,
    toe,
    lengthA: _a.distanceTo(_b),
    lengthB: _b.distanceTo(_c),
    ankle: Math.max(0.04, _d.y),
    lift: 0,
    normal: new Vector3(0, 1, 0),
    hit: { hit: false, distance: 0, point: new Vector3(), normal: new Vector3() },
  };
}

/** Move the ankle of a leg to `target` (world), keeping the knee in its current plane. */
export function solveLeg(leg: Leg, target: Vector3): void {
  leg.up.getWorldPosition(_hip);
  leg.mid.getWorldPosition(_knee);
  leg.end.getWorldPosition(_ankle);
  const a = leg.lengthA;
  const b = leg.lengthB;
  _d.copy(target).sub(_hip);
  const dist = Math.min(Math.max(_d.length(), Math.abs(a - b) + 1e-3), a + b - 1e-3);
  _d.normalize();
  // Knee direction: the current bend, made orthogonal to the hip -> target line.
  _pole.copy(_knee).sub(_hip);
  _pole.addScaledVector(_d, -_pole.dot(_d));
  if (_pole.lengthSq() < 1e-8) return;
  _pole.normalize();
  const cosA = (a * a + dist * dist - b * b) / (2 * a * dist);
  const sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
  _c.copy(_hip).addScaledVector(_d, a * cosA).addScaledVector(_pole, a * sinA); // new knee
  // Thigh: old knee direction -> new knee direction.
  _a.copy(_knee).sub(_hip).normalize();
  _b.copy(_c).sub(_hip).normalize();
  rotateWorld(leg.up, _qc.setFromUnitVectors(_a, _b));
  // Shin: old ankle direction -> target direction, from the new knee.
  leg.mid.getWorldPosition(_knee);
  leg.end.getWorldPosition(_ankle);
  _a.copy(_ankle).sub(_knee).normalize();
  _b.copy(_hip).addScaledVector(_d, dist).sub(_knee).normalize();
  rotateWorld(leg.mid, _qc.setFromUnitVectors(_a, _b));
}

/** Ground under a point: distance below it along -up (null if nothing within reach). */
export function probeGround(from: Vector3, up: Vector3, above: number, below: number, out: GroundHit): GroundHit {
  _down.copy(up).negate();
  _a.copy(from).addScaledVector(up, above);
  return physics.castGround(_a, _down, above + below, out);
}

/** Aim a chain of bones (spine -> head) at a world direction, spread over the chain, clamped. */
export function lookChain(
  bones: readonly (Bone | null)[],
  shares: readonly number[],
  yaw: number,
  pitch: number,
  up: Vector3,
  right: Vector3,
): void {
  for (let i = 0; i < bones.length; i++) {
    const bone = bones[i];
    if (!bone) continue;
    const s = shares[i]!;
    _ly.setFromAxisAngle(up, yaw * s);
    _lp.setFromAxisAngle(_lr.copy(right).applyQuaternion(_ly), -pitch * s);
    rotateWorld(bone, _lp.multiply(_ly));
  }
}
