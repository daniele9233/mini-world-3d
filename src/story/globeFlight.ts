/**
 * Orbital & behind-the-tail chase-cam airplane flight between destinations on the miniature planet.
 * Defaults to 'chase' (camera right behind & slightly above the little airplane looking down over
 * the curving world below), while keeping the panoramic 'globe' orbital view in memory and
 * switchable live at any moment during flight (button or C key).
 */
import { Quaternion, Vector3 } from 'three';
import { Pose, clamp } from '../camera/pose';
import { R, localToWorld, lookQuaternion } from '../physics/planet';
import type { PlaceTarget } from './corralejo';

const PULL_DUR = 1.65;
const CRUISE_DUR = 6.8;
const LAND_DUR = 1.65;
const TOTAL_DUR = PULL_DUR + CRUISE_DUR + LAND_DUR;

const ORBIT_DIST = 232; // panoramic orbital globe view (kept in memory!)
const CRUISE_ALT = 26.5; // soaring cleanly above Piazza bell tower & Roman palazzi with sweeping view of the globe below!

export type FlightCamMode = 'chase' | 'globe';

const _a = new Vector3();
const _b = new Vector3();
const _axis = new Vector3();
const _dir = new Vector3();
const _fwd = new Vector3();
const _side = new Vector3();
const _camPos = new Vector3();
const _lookAt = new Vector3();
const _lookDir = new Vector3();
const _up = new Vector3();
const _planeP = new Vector3();
const _planeFwd = new Vector3();
const _planeUp = new Vector3();
const _chasePose = new Pose();
const _globePose = new Pose();
const _q = new Quaternion();

function smooth5(t: number): number {
  const x = clamp(t, 0, 1);
  return x * x * x * (x * (x * 6 - 15) + 10);
}

/** Spherical linear interpolation between two unit directions along the great circle. */
function slerpUnit(u0: Vector3, u1: Vector3, t: number, out: Vector3): Vector3 {
  const dot = clamp(u0.dot(u1), -1, 1);
  if (dot > 0.9995) return out.copy(u0).lerp(u1, t).normalize();
  if (dot < -0.9995) {
    _axis.set(0, 1, 0).cross(u0);
    if (_axis.lengthSq() < 1e-4) _axis.set(1, 0, 0);
    _axis.normalize();
    return out.copy(u0).applyAxisAngle(_axis, Math.PI * t).normalize();
  }
  const omega = Math.acos(dot);
  const s = Math.sin(omega);
  const w0 = Math.sin((1 - t) * omega) / s;
  const w1 = Math.sin(t * omega) / s;
  return out.set(u0.x * w0 + u1.x * w1, u0.y * w0 + u1.y * w1, u0.z * w0 + u1.z * w1).normalize();
}

export interface FlightCallbacks {
  onMidpoint: (dest: PlaceTarget) => void;
  onArrive: (dest: PlaceTarget) => void;
}

class GlobeFlightController {
  active = false;
  dest: PlaceTarget | null = null;
  /** Default: 'chase' (behind-the-airplane view seeing the world below); 'globe' kept in memory & toggleable! */
  camMode: FlightCamMode = 'chase';
  elapsed = 0;
  readonly startPose = new Pose();
  readonly pose = new Pose();

  // Live airplane state read every frame by FlightPlane.tsx
  readonly planePos = new Vector3(0, R + 12, 0);
  readonly planeQuat = new Quaternion();
  planeScale = 0;
  planeVisible = false;
  cruiseT = 0;
  readonly trail: Vector3[] = [];
  readonly maxTrail = 72;

  private readonly startDir = new Vector3(0, 1, 0);
  private readonly endDir = new Vector3(0, 1, 0);
  private readonly sideNormal = new Vector3(0, 1, 0);
  /** Smooth 0..1 blend between chase (0) and globe (1) when user toggles camera mid-flight. */
  private modeBlend = 0;
  private teleported = false;
  private cb: FlightCallbacks | null = null;
  private listeners = new Set<() => void>();
  private trailTimer = 0;

  subscribe(fn: () => void): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }
  private notify(): void {
    this.listeners.forEach((fn) => fn());
  }

  setCamMode(mode: FlightCamMode, instant = false): void {
    if (this.camMode === mode && !instant) return;
    this.camMode = mode;
    if (instant) this.modeBlend = mode === 'globe' ? 1 : 0;
    this.notify();
  }

  toggleCamMode(): void {
    this.setCamMode(this.camMode === 'chase' ? 'globe' : 'chase');
  }

  /** Start a scenic airplane flight from `fromWorldPos` to `dest`. */
  start(fromPose: Pose, fromWorldPos: Vector3, dest: PlaceTarget, cb: FlightCallbacks): void {
    this.startPose.copy(fromPose);
    this.startDir.copy(fromWorldPos).normalize();
    const endWorld = localToWorld(dest.pole[0], dest.pole[1], dest.z);
    this.endDir.copy(endWorld).normalize();
    this.sideNormal.crossVectors(this.startDir, this.endDir);
    if (this.sideNormal.lengthSq() < 1e-5) {
      this.sideNormal.set(0, 1, 0).cross(this.startDir);
      if (this.sideNormal.lengthSq() < 1e-5) this.sideNormal.set(1, 0, 0);
    }
    this.sideNormal.normalize();

    this.dest = dest;
    this.elapsed = 0;
    this.cruiseT = 0;
    this.modeBlend = this.camMode === 'globe' ? 1 : 0;
    this.teleported = false;
    this.cb = cb;
    this.active = true;
    this.planeVisible = true;
    this.planeScale = 0;
    this.trail.length = 0;
    this.trailTimer = 0;
    this.notify();
  }

  /** Skip straight to landing at the destination. */
  skip(): void {
    if (!this.active || !this.dest) return;
    if (!this.teleported) {
      this.teleported = true;
      this.cb?.onMidpoint(this.dest);
    }
    const d = this.dest;
    const cb = this.cb;
    this.active = false;
    this.planeVisible = false;
    this.planeScale = 0;
    this.dest = null;
    this.cb = null;
    this.trail.length = 0;
    this.notify();
    cb?.onArrive(d);
  }

  /** Dev/capture helper: jump flight to exact normalised progress (0..1) and populate trail immediately. */
  setProgress(p: number, mode?: FlightCamMode): void {
    if (!this.active) return;
    if (mode) this.setCamMode(mode, true);
    const clamped = clamp(p, 0, 0.98);
    this.elapsed = clamped * TOTAL_DUR;
    const ct = clamp((this.elapsed - PULL_DUR) / CRUISE_DUR, 0, 1);
    this.trail.length = 0;
    if (ct > 0.02) {
      const steps = 48;
      const t0 = Math.max(0, ct - 0.42);
      for (let i = 0; i <= steps; i++) {
        const s = t0 + (ct - t0) * (i / steps);
        const pos = new Vector3();
        this.evalPlane(s, pos, null);
        this.trail.push(pos);
      }
    }
    this.evalPlane(ct, this.planePos, this.planeQuat);
  }

  private evalPlane(u: number, posOut: Vector3, quatOut: Quaternion | null, fwdOut?: Vector3, upOut?: Vector3): void {
    const su = smooth5(u);
    slerpUnit(this.startDir, this.endDir, su, _dir);
    const arcEnv = Math.sin(Math.PI * clamp(u, 0, 1));
    const alt = 3.8 + CRUISE_ALT * Math.pow(arcEnv, 0.68);
    posOut.copy(_dir).multiplyScalar(R + alt);

    const eps = 0.004;
    slerpUnit(this.startDir, this.endDir, smooth5(clamp(u + eps, 0, 1)), _a);
    slerpUnit(this.startDir, this.endDir, smooth5(clamp(u - eps, 0, 1)), _b);
    _fwd.copy(_a).sub(_b);
    if (_fwd.lengthSq() < 1e-8) _fwd.crossVectors(this.sideNormal, _dir);
    _fwd.normalize();
    // Level tangent forward for chase camera stability before applying climb pitch
    if (fwdOut) fwdOut.copy(_fwd);
    if (upOut) upOut.copy(_dir);

    if (quatOut) {
      const pitch = (0.5 - clamp(u, 0, 1)) * 0.28;
      _side.crossVectors(_fwd, _dir).normalize();
      _fwd.applyAxisAngle(_side, pitch).normalize();
      // Gentle playful wing bank during cruise
      const bank = Math.sin(u * Math.PI * 2.0) * 0.14;
      _up.copy(_dir).applyAxisAngle(_fwd, bank).normalize();
      lookQuaternion(_fwd, _up, quatOut);
    }
  }

  /** Close behind-the-tail chase camera at the airplane's altitude looking forward & down over the curving world below! */
  private evalChaseCamera(u: number, out: Pose): void {
    this.evalPlane(u, _planeP, null, _planeFwd, _planeUp);
    // Position ~13.5 m behind the tail and ~5.2 m above the wings so the whole curved planet sweeps beneath the wings!
    const sway = Math.sin(u * Math.PI * 2.0) * 1.4;
    _side.crossVectors(_planeFwd, _planeUp).normalize();
    _camPos
      .copy(_planeP)
      .addScaledVector(_planeFwd, -13.5)
      .addScaledVector(_planeUp, 5.4)
      .addScaledVector(_side, sway);

    // Aim forward past the little airplane and tilted gently downward (~18 deg) over the curving world below
    _lookAt
      .copy(_planeP)
      .addScaledVector(_planeFwd, 24.0)
      .addScaledVector(_planeUp, -9.8);

    _lookDir.copy(_lookAt).sub(_camPos).normalize();
    // Subtle horizon bank following only 25% of the airplane's wing roll so the view feels alive yet rock-steady
    const camBank = Math.sin(u * Math.PI * 2.0) * 0.04;
    _up.copy(_planeUp).applyAxisAngle(_planeFwd, camBank).normalize();
    out.pos.copy(_camPos);
    lookQuaternion(_lookDir, _up, out.quat);
    out.fov = 54;
  }

  /** Panoramic orbital globe camera (kept in memory & toggleable mid-flight!). */
  private evalOrbitCamera(u: number, out: Pose): void {
    const su = smooth5(u);
    slerpUnit(this.startDir, this.endDir, su, _dir);
    _camPos
      .copy(_dir)
      .multiplyScalar(0.84)
      .addScaledVector(this.sideNormal, 0.48)
      .normalize()
      .multiplyScalar(ORBIT_DIST);

    _a.copy(_dir).multiplyScalar(R * 0.24);
    _lookDir.copy(_a).sub(_camPos).normalize();
    _up.set(0, 1, 0);
    if (Math.abs(_lookDir.dot(_up)) > 0.94) _up.copy(this.sideNormal);
    out.pos.copy(_camPos);
    lookQuaternion(_lookDir, _up, out.quat);
    out.fov = 46;
  }

  private evalActiveFlightPose(u: number, out: Pose): void {
    if (this.modeBlend <= 0.001) {
      this.evalChaseCamera(u, out);
    } else if (this.modeBlend >= 0.999) {
      this.evalOrbitCamera(u, out);
    } else {
      this.evalChaseCamera(u, _chasePose);
      this.evalOrbitCamera(u, _globePose);
      const b = smooth5(this.modeBlend);
      out.pos.lerpVectors(_chasePose.pos, _globePose.pos, b);
      out.quat.slerpQuaternions(_chasePose.quat, _globePose.quat, b);
      out.fov = _chasePose.fov + (_globePose.fov - _chasePose.fov) * b;
    }
  }

  update(dt: number, destThirdPose: Pose): Pose {
    if (!this.active || !this.dest) return destThirdPose;
    this.elapsed += dt;

    // Smoothly blend if user toggles between chase-cam and globe-cam mid-flight
    const targetBlend = this.camMode === 'globe' ? 1 : 0;
    if (Math.abs(targetBlend - this.modeBlend) > 1e-4) {
      this.modeBlend += (targetBlend - this.modeBlend) * (1 - Math.exp(-3.8 * dt));
    } else {
      this.modeBlend = targetBlend;
    }

    if (!this.teleported && this.elapsed >= PULL_DUR + CRUISE_DUR * 0.48) {
      this.teleported = true;
      this.cb?.onMidpoint(this.dest);
    }

    if (this.elapsed >= TOTAL_DUR) {
      this.skip();
      return destThirdPose;
    }

    const u = clamp((this.elapsed - PULL_DUR) / CRUISE_DUR, 0, 1);
    this.cruiseT = u;
    this.evalPlane(u, this.planePos, this.planeQuat);

    // Slightly sleeker airplane scale in close chase-cam (1.05x) vs globe-cam (1.65x) so proportions always feel ideal!
    const modeScale = 1.05 + 0.60 * smooth5(this.modeBlend);

    if (this.elapsed < PULL_DUR) {
      const k = smooth5(this.elapsed / PULL_DUR);
      this.planeScale = k * modeScale;
      this.evalActiveFlightPose(0, this.pose);
      this.pose.pos.lerpVectors(this.startPose.pos, this.pose.pos, k);
      this.pose.quat.slerpQuaternions(this.startPose.quat, this.pose.quat, k);
      this.pose.fov = this.startPose.fov + (this.pose.fov - this.startPose.fov) * k;
    } else if (this.elapsed < PULL_DUR + CRUISE_DUR) {
      this.planeScale = modeScale;
      this.evalActiveFlightPose(u, this.pose);
      this.trailTimer += dt;
      if (this.trailTimer >= 0.04 || this.trail.length === 0) {
        this.trailTimer = 0;
        this.trail.push(this.planePos.clone());
        if (this.trail.length > this.maxTrail) this.trail.shift();
      }
    } else {
      const k = smooth5((this.elapsed - PULL_DUR - CRUISE_DUR) / LAND_DUR);
      this.planeScale = Math.max(0, (1 - k * 1.35) * modeScale);
      this.evalActiveFlightPose(1, this.pose);
      this.pose.pos.lerpVectors(this.pose.pos, destThirdPose.pos, k);
      this.pose.quat.slerpQuaternions(this.pose.quat, destThirdPose.quat, k);
      this.pose.fov = this.pose.fov + (destThirdPose.fov - this.pose.fov) * k;
    }

    this.planeVisible = this.planeScale > 0.02;
    void _q;
    return this.pose;
  }
}

export const globeFlight = new GlobeFlightController();
