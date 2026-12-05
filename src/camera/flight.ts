/**
 * Continuous flight between two far apart poses, e.g. from space to behind the character.
 *
 * Altitude is interpolated logarithmically (constant perceived speed). The point over the ground moves along the sphere
 * and reaches the axis behind the destination long before the camera comes down, so the last part is a straight
 * approach from behind and above. The orientation never uses a world up: the first frame is carried along the path,
 * swung to the current view direction and slowly rolled into the final frame. Everything is integrated step by step, so
 * there is no direction in which it could flip.
 */
import { Quaternion, Vector3 } from 'three';
import { R, signedAngle, slerpUnit } from '../physics/planet';
import { Pose, clamp, lerp, smootherstep, smoothstep } from './pose';

const _up = new Vector3();
const _startDir = new Vector3();
const _endDir = new Vector3();
const _behind = new Vector3();
const _dir = new Vector3();
const _right = new Vector3();
const _fwd = new Vector3();
const _heading = new Vector3();
const _look = new Vector3();
const _aim = new Vector3();
const _hint = new Vector3();
const _q = new Quaternion();

const FORWARD = new Vector3(0, 0, -1);
const UP = new Vector3(0, 1, 0);

export class Flight {
  readonly pose = new Pose();
  private readonly from = new Pose();
  /** First orientation, carried along the path. */
  private readonly base = new Quaternion();
  private readonly lastDir = new Vector3();
  private roll = 0;
  private rollKnown = false;
  private t = 0;
  duration = 6;
  active = false;

  start(from: Pose, duration: number): void {
    this.from.copy(from);
    this.pose.copy(from);
    this.base.copy(from.quat);
    this.lastDir.copy(from.pos).normalize();
    this.roll = 0;
    this.rollKnown = false;
    this.duration = duration;
    this.t = 0;
    this.active = true;
  }

  get progress(): number {
    return clamp(this.t / this.duration, 0, 1);
  }

  /** `to` is the live destination; `target` the point looked at while flying (world). */
  update(dt: number, to: Pose, target: Vector3): Pose {
    this.t += dt;
    const u = this.progress;
    const out = this.pose;
    const from = this.from;
    _startDir.copy(from.pos).normalize();
    _endDir.copy(to.pos).normalize();
    const a0 = Math.max(0.5, from.pos.length() - R);
    const a1 = Math.max(0.3, to.pos.length() - R);

    // ---- position: slow departure, long soft arrival.
    const s = smootherstep(u ** 0.92);
    const alt = Math.max(a1, Math.exp(lerp(Math.log(a0 + 0.9), Math.log(a1 + 0.9), s)) - 0.9);

    _up.copy(_endDir);
    _heading.copy(FORWARD).applyQuaternion(to.quat);
    _heading.addScaledVector(_up, -_heading.dot(_up)).normalize();
    _right.crossVectors(_heading, _up);
    // The approach axis at this altitude: behind the destination, about 45 degrees up.
    const back = Math.min(0.85, (Math.max(0, alt - a1) * 0.95) / R);
    _behind.copy(_endDir).applyAxisAngle(_right, back);
    slerpUnit(_startDir, _behind, smoothstep(0.02, 0.66, u), _dir);
    out.pos.copy(_dir).multiplyScalar(R + alt);
    const land = smoothstep(0.8, 1, u);
    out.pos.lerp(to.pos, land * land);
    _dir.copy(out.pos).normalize();

    // ---- view direction: from "the planet where it was" to the target, then exactly the final one.
    this.base.premultiply(_q.setFromUnitVectors(this.lastDir, _dir)).normalize();
    this.lastDir.copy(_dir);
    _fwd.copy(FORWARD).applyQuaternion(this.base);
    _look.copy(target).sub(out.pos).normalize();
    slerpUnit(_fwd, _look, smoothstep(0, 0.42, u), _aim);
    _look.copy(FORWARD).applyQuaternion(to.quat);
    slerpUnit(_aim, _look, smoothstep(0.72, 1, u), _aim);

    // ---- roll
    out.quat.setFromUnitVectors(_fwd, _aim).multiply(this.base);
    _hint.copy(_up).add(_heading);
    _hint.addScaledVector(_aim, -_hint.dot(_aim));
    if (_hint.lengthSq() > 0.06) {
      _hint.normalize();
      _look.copy(UP).applyQuaternion(out.quat);
      const raw = signedAngle(_look, _hint, _aim);
      if (!this.rollKnown) this.roll = raw;
      else this.roll += Math.atan2(Math.sin(raw - this.roll), Math.cos(raw - this.roll));
      this.rollKnown = true;
    }
    out.quat.premultiply(_q.setFromAxisAngle(_aim, this.roll * smoothstep(0.06, 0.8, u)));
    out.quat.slerp(to.quat, smoothstep(0.85, 1, u)).normalize();

    out.fov = lerp(from.fov, to.fov, smoothstep(0.3, 1, u));
    if (u >= 1) this.active = false;
    return out;
  }
}

/** Short blend between two camera modes that are close to each other. */
export class Blend {
  readonly pose = new Pose();
  private readonly from = new Pose();
  private t = 1;
  private duration = 1;

  start(from: Pose, duration: number): void {
    this.from.copy(from);
    this.t = 0;
    this.duration = Math.max(1e-3, duration);
  }

  get active(): boolean {
    return this.t < 1;
  }

  update(dt: number, to: Pose): Pose {
    this.t = Math.min(1, this.t + dt / this.duration);
    const k = smootherstep(this.t);
    const out = this.pose;
    // Along the sphere, so that a blend between distant points cannot cut through the ground.
    const r0 = this.from.pos.length();
    const r1 = to.pos.length();
    _startDir.copy(this.from.pos).multiplyScalar(1 / r0);
    _endDir.copy(to.pos).multiplyScalar(1 / r1);
    slerpUnit(_startDir, _endDir, k, out.pos).multiplyScalar(lerp(r0, r1, k));
    out.quat.copy(this.from.quat).slerp(to.quat, k);
    out.fov = lerp(this.from.fov, to.fov, k);
    return out;
  }
}
