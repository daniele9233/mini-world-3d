/**
 * Planet overview: the whole little world from space. Free trackball drag with inertia (quaternion only: no pole, no
 * clamp), then a slow turntable around the axis of the piazza when nobody touches it.
 */
import { Quaternion, Vector3 } from 'three';
import { input } from '../interactions/input';
import { R, localToWorld, lookQuaternion } from '../physics/planet';
import { runtime } from '../store/runtime';
import { Pose, Spring, clamp, ease } from './pose';

const CFG = {
  fov: 46,
  near: 1.5,
  far: 3.2,
  /** rad/s */
  spin: 0.035,
  inertia: 1.9,
  idle: 3.5,
} as const;

const _q = new Quaternion();
const _v = new Vector3();
const _axis = new Vector3();
const _look = { x: 0, y: 0 };
const X = new Vector3(1, 0, 0);
const Y = new Vector3(0, 1, 0);

export class Overview {
  readonly pose = new Pose();
  /** Orientation of the orbit: the camera sits on its +Z. */
  readonly orbit = new Quaternion();
  private readonly vel = { x: 0, y: 0 };
  private zoom: number = CFG.far;
  private readonly dist = new Spring(CFG.far, 4.5);
  private idle = 99;
  private spin = 1;
  /** Screen offset of the planet (fraction of the half frame), set by the interface: title on the left. */
  offsetX = 0;
  offsetY = 0;
  private readonly sx = new Spring(0, 3);
  private readonly sy = new Spring(0, 3);
  private readonly axis = new Vector3(0, 1, 0);

  constructor() {
    this.frame(localToWorld(0, 0, 0), 0.9, -0.35);
  }

  /** Aim at a point of the surface, seen `tilt` radians off its zenith, turned by `turn` about its up. */
  frame(point: Vector3, tilt: number, turn: number): void {
    this.axis.copy(point).normalize();
    // Camera direction: the point's up tilted towards an arbitrary tangent, then turned.
    _v.set(0.3, 0.1, 1).addScaledVector(this.axis, -(0.3 * this.axis.x + 0.1 * this.axis.y + this.axis.z)).normalize();
    _v.applyAxisAngle(this.axis, turn);
    _v.multiplyScalar(Math.sin(tilt)).addScaledVector(this.axis, Math.cos(tilt)).normalize();
    lookQuaternion(_axis.copy(_v).negate(), this.axis, this.orbit);
    this.zoom = CFG.far;
    this.dist.set(CFG.far);
    this.vel.x = 0;
    this.vel.y = 0;
  }

  /** Continue from wherever the camera is now, so that entering this mode never turns the planet abruptly. */
  enterFrom(pose: Pose): void {
    _v.copy(pose.pos).normalize();
    _axis.set(0, 1, 0).applyQuaternion(pose.quat);
    // Look back at the centre, tilted so that the place we come from sits in the upper part of the frame.
    const up = _axis.dot(_v) > 0.98 ? runtime.camera.heading : _axis;
    _axis.crossVectors(_v, up).normalize();
    _v.applyAxisAngle(_axis, -0.75);
    this.axis.copy(runtime.player.up);
    lookQuaternion(_v.negate(), this.axis, this.orbit);
    this.zoom = 2.7;
    this.dist.set(this.zoom);
    this.vel.x = 0;
    this.vel.y = 0;
    this.idle = 0;
    this.spin = 0;
  }

  get distance(): number {
    return this.dist.value;
  }

  update(dt: number, interactive: boolean, aspect: number): Pose {
    input.takeLook(_look);
    const z = input.takeZoom();
    if (interactive) {
      // Nearer, the same gesture moves the surface by the same amount on screen.
      const gain = 0.62 * clamp((this.dist.value - 1) / 2.2, 0.25, 1);
      if (_look.x || _look.y) {
        this.idle = 0;
        this.turn(-_look.x * gain, -_look.y * gain);
        if (dt > 0) {
          const k = ease(18, dt);
          this.vel.x += ((-_look.x * gain) / dt - this.vel.x) * k;
          this.vel.y += ((-_look.y * gain) / dt - this.vel.y) * k;
        }
      } else if (input.dragging) {
        const k = ease(14, dt);
        this.vel.x -= this.vel.x * k;
        this.vel.y -= this.vel.y * k;
      }
      if (z) {
        this.idle = Math.min(this.idle, 1);
        this.zoom = clamp(this.zoom * Math.exp(z * 0.1), CFG.near, CFG.far);
      }
    }
    if (!input.dragging) {
      this.idle += dt;
      this.turn(this.vel.x * dt, this.vel.y * dt);
      const k = Math.exp(-CFG.inertia * dt);
      this.vel.x *= k;
      this.vel.y *= k;
    }
    // Turntable.
    this.spin += ((this.idle > CFG.idle ? 1 : 0) - this.spin) * ease(0.8, dt);
    if (this.spin > 1e-3) {
      this.orbit.premultiply(_q.setFromAxisAngle(this.axis, CFG.spin * this.spin * dt));
    }
    this.orbit.normalize();

    const d = this.dist.update(this.zoom, dt) * R;
    const pose = this.pose;
    pose.pos.set(0, 0, d).applyQuaternion(this.orbit);
    pose.fov = CFG.fov;
    // Composition: turn the camera a little so that the planet slides off centre.
    const t = Math.tan((CFG.fov * Math.PI) / 360);
    const ox = this.sx.update(this.offsetX, dt);
    const oy = this.sy.update(this.offsetY, dt);
    pose.quat
      .copy(this.orbit)
      .multiply(_q.setFromAxisAngle(Y, Math.atan(ox * t * aspect)))
      .multiply(_q.setFromAxisAngle(X, -Math.atan(oy * t)));
    return pose;
  }

  private turn(x: number, y: number): void {
    if (x === 0 && y === 0) return;
    // Local axes: whatever is under the pointer follows the pointer, from any side of the planet.
    this.orbit.multiply(_q.setFromAxisAngle(Y, x)).multiply(_q.setFromAxisAngle(X, y));
  }
}
