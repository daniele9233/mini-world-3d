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
const _start = new Vector3();
const _middle = new Vector3();
const _end = new Vector3();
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

export interface TwoBoneChain {
  up: Bone;
  mid: Bone;
  end: Bone;
  lengthA: number;
  lengthB: number;
}

export interface Leg extends TwoBoneChain {
  toe: Bone | null;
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

/** Move the end joint to a world target with an optional world-space bend direction. */
export function solveTwoBone(chain: TwoBoneChain, target: Vector3, bend?: Vector3): void {
  const { up, mid, end, lengthA: a, lengthB: b } = chain;
  up.getWorldPosition(_start);
  mid.getWorldPosition(_middle);
  _d.copy(target).sub(_start);
  const dist = Math.min(Math.max(_d.length(), Math.abs(a - b) + 1e-3), a + b - 1e-3);
  _d.normalize();
  // Keep the current bend by default and project it onto the plane across the target line.
  if (bend) _pole.copy(bend);
  else _pole.copy(_middle).sub(_start);
  _pole.addScaledVector(_d, -_pole.dot(_d));
  if (_pole.lengthSq() < 1e-8) return;
  _pole.normalize();
  const cosA = (a * a + dist * dist - b * b) / (2 * a * dist);
  const sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
  _c.copy(_start).addScaledVector(_d, a * cosA).addScaledVector(_pole, a * sinA);
  _a.copy(_middle).sub(_start).normalize();
  _b.copy(_c).sub(_start).normalize();
  rotateWorld(up, _qc.setFromUnitVectors(_a, _b));
  mid.getWorldPosition(_middle);
  end.getWorldPosition(_end);
  _a.copy(_end).sub(_middle).normalize();
  _b.copy(_start).addScaledVector(_d, dist).sub(_middle).normalize();
  rotateWorld(mid, _qc.setFromUnitVectors(_a, _b));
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
