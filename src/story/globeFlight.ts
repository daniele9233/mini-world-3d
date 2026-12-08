/**
 * Orbital & behind-the-tail chase-cam airplane flight between destinations on the miniature planet.
 * Defaults to 'chase' (camera right behind & slightly above the little airplane looking down over
 * the curving world below), while keeping the panoramic 'globe' orbital view in memory and
 * switchable live at any moment during flight (button or C key).
 */
import { Quaternion, Vector3 } from 'three';
import { Pose, clamp } from '../camera/pose';
import { physics } from '../physics/queries';
import { input } from '../interactions/input';
import { R, localToWorld, lookQuaternion, projectOnTangent, transportHeading } from '../physics/planet';
import { zoneNameAt, type PlaceTarget } from './corralejo';

const PULL_DUR = 1.65;
const CRUISE_DUR = 6.8;
const LAND_DUR = 1.65;
const TOTAL_DUR = PULL_DUR + CRUISE_DUR + LAND_DUR;

const ORBIT_DIST = 232; // panoramic orbital globe view (kept in memory!)
const CRUISE_ALT = 26.5; // soaring cleanly above Piazza bell tower & Roman palazzi with sweeping view of the globe below!

export type FlightCamMode = 'chase' | 'globe';
export type FlightMode = 'route' | 'free';

const FREE_TAKEOFF_DUR = 1.30;
const FREE_LAND_DUR = 1.35;
const FREE_ALT_MIN = 6.5;
export const FREE_ALT_MAX = 225;
const FREE_SPEED_MIN = 9.0;
const FREE_SPEED_CRUISE = 18.0;
const FREE_SPEED_MAX = 34.0;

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

export interface FreeFlightCallbacks {
  onLandBegin: (surfaceWorldPos: Vector3, heading: Vector3) => void;
  onLandComplete: (zoneLabel: string | null) => void;
}

class GlobeFlightController {
  active = false;
  mode: FlightMode = 'route';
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

  // Free-flight live telemetry for HUD
  freeAlt = 19.0;
  freeSpeed = FREE_SPEED_CRUISE;
  freeLanding = false;
  overZone: string | null = null;

  private readonly startDir = new Vector3(0, 1, 0);
  private readonly endDir = new Vector3(0, 1, 0);
  private readonly sideNormal = new Vector3(0, 1, 0);
  /** Free-flight spherical state (unit sphere position, unit tangent forward, bank, pitch). */
  private readonly freeDir = new Vector3(0, 1, 0);
  private readonly freeFwd = new Vector3(0, 0, -1);
  private freeBank = 0;
  private freePitch = 0;
  private freeLandT = 0;
  private landFromAlt = 0;
  private readonly landingDir = new Vector3();
  private landingHeight = 0;
  private clearance = 0;
  private readonly terrainHit = { hit: false, point: new Vector3(), normal: new Vector3(), distance: 0 };

  /** Derived from the rendered aircraft, so takeoff and automatic landing also fade smoothly. */
  get altitude(): number {
    return this.active && this.mode === 'free' ? Math.max(0, this.planePos.length() - R) : 0;
  }
  get space(): number {
    return smooth5((this.altitude - 35) / 145);
  }
  private readonly freeLandStartPose = new Pose();
  private freeZoneTimer = 0;
  private freeCb: FreeFlightCallbacks | null = null;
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

    this.mode = 'route';
    this.dest = dest;
    this.elapsed = 0;
    this.cruiseT = 0;
    this.modeBlend = this.camMode === 'globe' ? 1 : 0;
    this.teleported = false;
    this.cb = cb;
    this.freeCb = null;
    this.freeLanding = false;
    this.active = true;
    this.planeVisible = true;
    this.planeScale = 0;
    this.trail.length = 0;
    this.trailTimer = 0;
    this.notify();
  }

  /** Start free pilotable airplane flight from Gioia's current position & facing direction! */
  startFreeFlight(fromPose: Pose, fromWorldPos: Vector3, fromFacing: Vector3, cb: FreeFlightCallbacks): void {
    this.startPose.copy(fromPose);
    this.freeDir.copy(fromWorldPos).normalize();
    this.startDir.copy(this.freeDir);
    this.freeFwd.copy(fromFacing);
    projectOnTangent(this.freeFwd, this.freeDir);
    if (this.freeFwd.lengthSq() < 1e-5) {
      this.freeFwd.set(0, 0, -1);
      projectOnTangent(this.freeFwd, this.freeDir);
      if (this.freeFwd.lengthSq() < 1e-5) this.freeFwd.set(1, 0, 0);
    }
    this.freeFwd.normalize();
    this.clearance = 0;
    this.freeAlt = 19.0;
    this.freeSpeed = FREE_SPEED_CRUISE;
    this.freeBank = 0;
    this.freePitch = 0.16;
    this.freeLanding = false;
    this.freeLandT = 0;
    this.freeZoneTimer = 0;
    this.overZone = zoneNameAt(fromWorldPos);

    this.mode = 'free';
    this.dest = null;
    this.cb = null;
    this.freeCb = cb;
    this.elapsed = 0;
    this.cruiseT = 0;
    this.modeBlend = this.camMode === 'globe' ? 1 : 0;
    this.active = true;
    this.planeVisible = true;
    this.planeScale = 0.05;
    this.trail.length = 0;
    this.trailTimer = 0;
    this.planePos.copy(this.freeDir).multiplyScalar(R + 4.0);
    lookQuaternion(this.freeFwd, this.freeDir, this.planeQuat);
    this.notify();
  }

  /** Over open water, look for the nearest gently sloping dry patch instead of teleporting to the seabed. */
  // Look along the flight path, leaving time to rise over steep slopes and roofs.
  // Keep the pilot's requested altitude so the plane settles again beyond the ridge.
  private safeHeight(dt: number): number {
    if (!physics.ready || this.freeAlt >= 35) return this.freeAlt;
    let floor = FREE_ALT_MIN;
    const hit = this.terrainHit;
    for (let i = 0; i <= 5; i++) {
      const ahead = i * this.freeSpeed * .14;
      _b.copy(this.freeDir).multiplyScalar(R).addScaledVector(this.freeFwd, ahead).normalize();
      physics.castGround(_a.copy(_b).multiplyScalar(R + 32), _b.negate(), 42, hit);
      if (hit.hit) {
        const obstacle = hit.point.length() - R + 4.2;
        floor = Math.max(floor, obstacle - Math.max(0, i - 1) * 1.2);
      }
    }
    this.clearance += (floor - this.clearance) * (1 - Math.exp(-(floor > this.clearance ? 10 : 2.8) * dt));
    return Math.max(this.freeAlt, this.clearance);
  }

  private chooseLanding(): void {
    this.landingHeight = 0;
    this.landingDir.copy(this.freeDir);
    if (!physics.ready) return;
    const hit = { hit: false, point: new Vector3(), normal: new Vector3(), distance: 0 };
    const dry = (dir: Vector3) => {
      physics.castGround(_a.copy(dir).multiplyScalar(R + 30), _b.copy(dir).negate(), 42, hit);
      const height = hit.point.length() - R;
      if (!hit.hit || height <= -1.35 || height > 7.5 || hit.normal.dot(dir) <= 0.73) return false;
      this.landingHeight = height;
      return true;
    };
    if (dry(this.freeDir)) return;
    const right = new Vector3().crossVectors(this.freeFwd, this.freeDir).normalize();
    for (let metres = 2; metres <= 170; metres += metres < 16 ? 2 : 5) {
      const arc = metres / R;
      for (let i = 0; i < 32; i++) {
        const angle = i * Math.PI / 16;
        this.landingDir.copy(this.freeDir).multiplyScalar(Math.cos(arc))
          .addScaledVector(this.freeFwd, Math.sin(arc) * Math.cos(angle))
          .addScaledVector(right, Math.sin(arc) * Math.sin(angle)).normalize();
        if (dry(this.landingDir)) return;
      }
    }
    this.landingDir.copy(this.startDir);
  }

  landHere(): void {
    if (!this.active || this.mode !== 'free' || this.freeLanding) return;
    this.freeLanding = true;
    this.freeLandT = 0;
    this.freeLandStartPose.copy(this.pose);
    this.landFromAlt = this.altitude;
    this.trail.length = 0;
    this.chooseLanding();
    const surfacePos = this.landingDir.clone().multiplyScalar(R + this.landingHeight);
    this.overZone = zoneNameAt(surfacePos);
    this.freeCb?.onLandBegin(surfacePos, transportHeading(this.freeFwd.clone(), this.freeDir, this.landingDir));
    this.notify();
  }

  /** Skip straight to landing at the destination (or immediately land in free flight). */
  skip(): void {
    if (!this.active) return;
    if (this.mode === 'free') {
      if (!this.freeLanding) {
        this.landHere();
        return;
      }
      const cb = this.freeCb;
      const z = this.overZone;
      this.active = false;
      this.planeVisible = false;
      this.planeScale = 0;
      this.freeLanding = false;
      this.freeCb = null;
      this.trail.length = 0;
      this.notify();
      cb?.onLandComplete(z);
      return;
    }
    if (!this.dest) return;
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

  private updateFreeFlight(dt: number, destThirdPose: Pose, aspect: number): Pose {
    const safeDt = Math.min(dt, 0.05);
    this.elapsed += safeDt;

    // Smooth camera mode toggle (chase <-> globe) works identically in free flight!
    const targetBlend = this.camMode === 'globe' ? 1 : 0;
    if (Math.abs(targetBlend - this.modeBlend) > 1e-4) {
      this.modeBlend += (targetBlend - this.modeBlend) * (1 - Math.exp(-3.8 * safeDt));
    } else {
      this.modeBlend = targetBlend;
    }
    const modeScale = 1.05 + 0.60 * smooth5(this.modeBlend);

    // ---- Smooth landing descent right onto Gioia's new location
    if (this.freeLanding) {
      this.freeLandT += safeDt / (FREE_LAND_DUR + 2.3 * smooth5(this.landFromAlt / FREE_ALT_MAX));
      const k = smooth5(clamp(this.freeLandT, 0, 1));
      this.planeScale = Math.max(0, (1 - k * 1.35) * modeScale);
      const altNow = this.landFromAlt * (1 - k) + (this.landingHeight + 2.0) * k;
      slerpUnit(this.freeDir, this.landingDir, k, _dir);
      this.planePos.copy(_dir).multiplyScalar(R + altNow);
      transportHeading(_fwd.copy(this.freeFwd), this.freeDir, _dir);
      lookQuaternion(_fwd, _dir, this.planeQuat);
      // Spherical interpolation keeps long coastal approaches above the water.
      const from = this.freeLandStartPose.pos;
      const to = destThirdPose.pos;
      slerpUnit(_a.copy(from).normalize(), _b.copy(to).normalize(), k, this.pose.pos);
      this.pose.pos.multiplyScalar(from.length() * (1 - k) + to.length() * k);
      // Hold the downward view through the long approach, then ease behind Gioia.
      const turn = this.landFromAlt > 35 ? smooth5((k - 0.58) / 0.42) : k;
      this.pose.quat.slerpQuaternions(this.freeLandStartPose.quat, destThirdPose.quat, turn);
      this.pose.fov = this.freeLandStartPose.fov + (destThirdPose.fov - this.freeLandStartPose.fov) * k;
      this.planeVisible = this.planeScale > 0.02;
      if (this.freeLandT >= 1) {
        const cb = this.freeCb;
        const z = this.overZone;
        this.active = false;
        this.planeVisible = false;
        this.planeScale = 0;
        this.freeLanding = false;
        this.freeCb = null;
        this.trail.length = 0;
        this.notify();
        cb?.onLandComplete(z);
        return destThirdPose;
      }
      return this.pose;
    }

    // ---- Pilot inputs: A/D bank & turn, W/S throttle, Space climb, Shift/Q descend
    const steerIn = input.move.x; // +1 right (D), -1 left (A)
    const thrIn = input.move.y;   // +1 faster (W), -1 slower (S)
    // Descent wins even during an overlapping key change.
    const descending = input.isDown('ShiftLeft') || input.isDown('ShiftRight') || input.isDown('KeyQ');
    const climbIn = descending ? -1 : input.isDown('Space') ? 1 : 0;

    const wantSpeed =
      thrIn > 0.05
        ? FREE_SPEED_CRUISE + (FREE_SPEED_MAX - FREE_SPEED_CRUISE) * thrIn
        : thrIn < -0.05
          ? FREE_SPEED_CRUISE + (FREE_SPEED_CRUISE - FREE_SPEED_MIN) * thrIn
          : FREE_SPEED_CRUISE;
    this.freeSpeed += (wantSpeed - this.freeSpeed) * (1 - Math.exp(-3.4 * safeDt));

    // Positive roll about the nose lowers the right wing; positive yaw about local up turns left.
    const wantBank = steerIn * 0.56;
    this.freeBank += (wantBank - this.freeBank) * (1 - Math.exp(-6.0 * safeDt));

    const yawRate = -this.freeBank * 2.15;
    if (Math.abs(yawRate) > 1e-4) {
      this.freeFwd.applyAxisAngle(this.freeDir, yawRate * safeDt);
      projectOnTangent(this.freeFwd, this.freeDir).normalize();
    }

    const prevAlt = this.freeAlt;
    if (climbIn !== 0) {
      const rate = 14 + 23 * smooth5((this.freeAlt - 15) / 88);
      this.freeAlt = clamp(this.freeAlt + climbIn * rate * safeDt, FREE_ALT_MIN, FREE_ALT_MAX);
    }
    const wantPitch = clamp((this.freeAlt - prevAlt) / Math.max(safeDt, 0.008) * 0.028, -0.28, 0.28);
    this.freePitch += (wantPitch - this.freePitch) * (1 - Math.exp(-6.0 * safeDt));

    // Advance along planet great circle smoothly with parallel transport (zero pole singularity!)
    // On a steep ascent trade forward travel for vertical motion. Keep the departure district in view.
    const climbFactor = climbIn > 0 && this.freeAlt < FREE_ALT_MAX ? 0.48 : 1;
    const arcStep = (this.freeSpeed * climbFactor * safeDt) / (R + this.freeAlt);
    _a.copy(this.freeDir);
    _side.crossVectors(this.freeDir, this.freeFwd).normalize();
    this.freeDir.applyAxisAngle(_side, arcStep).normalize();
    transportHeading(this.freeFwd, _a, this.freeDir);
    projectOnTangent(this.freeFwd, this.freeDir).normalize();

    // Takeoff ramp over first 1.3 s
    const takeK = smooth5(clamp(this.elapsed / FREE_TAKEOFF_DUR, 0, 1));
    const displayAlt = 3.6 + (this.safeHeight(safeDt) - 3.6) * takeK;
    this.planePos.copy(this.freeDir).multiplyScalar(R + displayAlt);

    // Orient aircraft with pitch & wing bank
    _side.crossVectors(this.freeFwd, this.freeDir).normalize();
    _planeFwd.copy(this.freeFwd).applyAxisAngle(_side, this.freePitch + (1 - takeK) * 0.22).normalize();
    _planeUp.copy(this.freeDir).applyAxisAngle(_planeFwd, this.freeBank).normalize();
    lookQuaternion(_planeFwd, _planeUp, this.planeQuat);

    this.planeScale = (0.15 + 0.85 * takeK) * modeScale;
    this.planeVisible = this.planeScale > 0.02;

    // Update contrails
    this.trailTimer += safeDt;
    if (this.trailTimer >= 0.04 || this.trail.length === 0) {
      this.trailTimer = 0;
      this.trail.push(this.planePos.clone());
      if (this.trail.length > this.maxTrail) this.trail.shift();
    }

    // Periodically report area directly beneath the wings for the live HUD!
    this.freeZoneTimer += safeDt;
    if (this.freeZoneTimer >= 0.28) {
      this.freeZoneTimer = 0;
      const surfaceProbe = _b.copy(this.freeDir).multiplyScalar(R);
      const z = zoneNameAt(surfaceProbe);
      if (z !== this.overZone) {
        this.overZone = z;
        this.notify();
      }
    }

    // Pitch down around the aircraft, lifting its silhouette clear of the globe.
    const reveal = smooth5((displayAlt - 22) / 164);
    const pitch = Math.atan2(5.2, 13.5) + reveal * 0.89;
    const distance = 14.47 + 3.5 * reveal;
    const cameraPitch = pitch + reveal * 0.28;
    _chasePose.pos.copy(this.planePos)
      .addScaledVector(this.freeFwd, -distance * Math.cos(pitch))
      .addScaledVector(this.freeDir, distance * Math.sin(pitch));
    _lookDir.copy(this.freeFwd).multiplyScalar(Math.cos(cameraPitch))
      .addScaledVector(this.freeDir, -Math.sin(cameraPitch));
    _up.copy(this.freeDir).multiplyScalar(Math.cos(cameraPitch))
      .addScaledVector(this.freeFwd, Math.sin(cameraPitch))
      .applyAxisAngle(_lookDir, this.freeBank * 0.22);
    lookQuaternion(_lookDir, _up, _chasePose.quat);
    // Fit the full silhouette on portrait displays as well as desktop.
    const fit = (radius: number) => 360 / Math.PI * Math.atan(
      Math.tan(Math.asin((R + 14) / radius)) / (0.86 * Math.max(0.36, aspect)));
    const wide = Math.max(59, fit(Math.max(235, _chasePose.pos.length())));
    _chasePose.fov = 54 + (wide - 54) * reveal + Math.max(0, (this.freeSpeed - FREE_SPEED_CRUISE) * 0.25);
    this.pose.copy(_chasePose);
    if (this.modeBlend > 0.001) {
      // Orbit in the pilot's tangent frame to avoid pole flips. Keep the plane inside the frame.
      const orbitRadius = ORBIT_DIST + displayAlt * 0.97;
      const sideAngle = Math.min(1, aspect) * (0.46 - 0.29 * reveal);
      _globePose.pos.copy(this.freeDir).multiplyScalar(Math.cos(sideAngle))
        .addScaledVector(_side, Math.sin(sideAngle)).multiplyScalar(orbitRadius);
      _lookDir.copy(this.freeDir).multiplyScalar(R * 0.24).sub(_globePose.pos).normalize();
      lookQuaternion(_lookDir, this.freeFwd, _globePose.quat);
      _globePose.fov = Math.max(46 - 8 * reveal, fit(orbitRadius));
      const b = smooth5(this.modeBlend);
      this.pose.pos.lerp(_globePose.pos, b);
      this.pose.quat.slerp(_globePose.quat, b);
      this.pose.fov += (_globePose.fov - this.pose.fov) * b;
    }

    if (takeK < 1) {
      this.pose.pos.lerpVectors(this.startPose.pos, this.pose.pos, takeK);
      this.pose.quat.slerpQuaternions(this.startPose.quat, this.pose.quat, takeK);
      this.pose.fov = this.startPose.fov + (this.pose.fov - this.startPose.fov) * takeK;
    }
    return this.pose;
  }

  update(dt: number, destThirdPose: Pose, aspect = 16 / 9): Pose {
    if (!this.active) return destThirdPose;
    if (this.mode === 'free') return this.updateFreeFlight(dt, destThirdPose, aspect);
    if (!this.dest) return destThirdPose;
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
