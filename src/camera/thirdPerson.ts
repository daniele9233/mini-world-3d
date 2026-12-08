/**
 * Third person camera: behind the shoulder, on a sphere, with Abeto-Messenger-style fluid auto-follow.
 *
 * There is no spring between the camera and the player: the camera is rigidly attached to the interpolated player and
 * then offset by filtered quantities (velocity, height, distance). Each filter is exact in dt, therefore nothing can
 * jitter, whatever the frame rate.
 */
import { Vector3 } from 'three';
import { input } from '../interactions/input';
import { lookQuaternion, projectOnTangent, signedAngle } from '../physics/planet';
import { physics } from '../physics/queries';
import { game, type CameraView } from '../store/game';
import { runtime } from '../store/runtime';
import { isInsideMangiatoia } from '../story/roma';
import { isInsideJuvenia } from '../story/juvenia';
import { vespa } from '../story/vespa';
import { Pose, Spring, clamp, ease, smoothstep } from './pose';

export const CAMERA_VIEWS = {
  near: { label: 'Standard', distance: 3.4, height: 1.55, pitch: 0.17, fov: 46, shoulder: 0.36 },
  mid: { label: 'Lontana', distance: 7.4, height: 2.05, pitch: 0.26, fov: 52, shoulder: 0.12 },
  far: { label: 'Ampia', distance: 13.8, height: 2.85, pitch: 0.38, fov: 56, shoulder: 0.0 },
} as const;

const CFG = {
  fov: 46,
  fovRun: 3.5,
  distance: 3.4,
  min: 1.35,
  max: 18.5,
  /** Height of the pivot above the ground and sideways offset (character slightly left of centre). */
  height: 1.55,
  shoulder: 0.36,
  pitch: 0.17,
  pitchMin: -0.42,
  pitchMax: 1.18,
  radius: 0.19,
  /** How far the camera trails behind / looks ahead of a moving player (seconds of motion). */
  trail: 0.085,
  ahead: 0.08,
  /** Brief grace period after manual mouse look before keyboard auto-follow resumes. */
  recentreDelay: 0.18,
} as const;

/** Whisker rays: [angle, weight]. They start the pull-in before a wall gets between the camera and the player. */
const WHISKERS: readonly (readonly [number, number])[] = [
  [0.24, 0.75],
  [-0.24, 0.75],
  [0.5, 0.38],
  [-0.5, 0.38],
];

const _up = new Vector3();
const _right = new Vector3();
const _view = new Vector3();
const _back = new Vector3();
const _head = new Vector3();
const _pivot = new Vector3();
const _dir = new Vector3();
const _look = { x: 0, y: 0 };

export class ThirdPerson {
  readonly pose = new Pose();
  pitch: number = CFG.pitch;
  private view: CameraView = 'near';
  private zoom: number = CFG.distance;
  private readonly zoomS = new Spring(CFG.distance, 7.5);
  private readonly dist = new Spring(CFG.distance, 11);
  private readonly shoulder = new Spring(CFG.shoulder, 8);
  private readonly heightS = new Spring(CFG.height, 7.5);
  private readonly fovS = new Spring(CFG.fov, 6.5);
  private readonly indoorS = new Spring(0, 6.0);
  private readonly vel = new Vector3();
  private alt = 0;
  private yawDebt = 0;
  private pitchDebt = 0;
  private autoYawVel = 0;
  private sinceLook = 99;
  private fresh = true;

  /** Switch between Standard / Lontana / Ampia camera distance presets smoothly. */
  setView(v: CameraView, instant = false): void {
    const p = CAMERA_VIEWS[v];
    const changed = v !== this.view;
    this.view = v;
    if (changed || instant) {
      this.zoom = p.distance;
      if (instant) {
        this.pitch = p.pitch;
        this.zoomS.set(p.distance);
        this.dist.set(p.distance);
        this.heightS.set(p.height);
        this.shoulder.set(p.shoulder);
        this.fovS.set(p.fov);
      }
    }
  }

  /** Forget the past (after a teleport or a cut). */
  reset(): void {
    const v = game().cameraView;
    const p = CAMERA_VIEWS[v];
    this.view = v;
    this.fresh = true;
    this.yawDebt = 0;
    this.pitchDebt = 0;
    this.autoYawVel = 0;
    this.sinceLook = 99;
    this.pitch = p.pitch;
    this.zoom = p.distance;
  }

  get distance(): number {
    return this.dist.value;
  }

  get targetDistance(): number {
    return this.zoom;
  }

  /** Put the camera behind the player. */
  alignBehind(): void {
    runtime.camera.heading.copy(runtime.player.facing);
  }

  update(dt: number, interactive: boolean): Pose {
    const p = runtime.player;
    const heading = runtime.camera.heading;
    const wantView = game().cameraView;
    if (wantView !== this.view) this.setView(wantView);
    const preset = CAMERA_VIEWS[this.view];
    _up.copy(p.up);

    if (this.fresh) {
      this.fresh = false;
      this.vel.copy(p.vel);
      this.alt = p.pos.length();
      const inNow = isInsideMangiatoia(p.pos) || isInsideJuvenia(p.pos) ? 1 : 0;
      this.indoorS.set(inNow);
      const initDist = inNow > 0.5 ? Math.min(this.zoom, 3.0) : this.zoom;
      this.zoomS.set(initDist);
      this.dist.set(initDist);
      this.heightS.set(inNow > 0.5 ? 1.52 : preset.height);
      this.shoulder.set(inNow > 0.5 ? 0.28 : preset.shoulder);
      this.fovS.set(inNow > 0.5 ? 55 : preset.fov);
    }

    // ---- look (optional mouse/pad orbit + wheel zoom)
    input.takeLook(_look);
    const z = input.takeZoom();
    if (interactive) {
      if (_look.x || _look.y) this.sinceLook = 0;
      else this.sinceLook += dt;
      if (input.dragging) this.sinceLook = 0;
      this.yawDebt -= _look.x;
      this.pitchDebt += _look.y;
      if (z) this.zoom = clamp(this.zoom * Math.exp(z * 0.13), CFG.min, CFG.max);
    }
    const k = ease(26, dt);
    const dyaw = this.yawDebt * k;
    const dpitch = this.pitchDebt * k;
    this.yawDebt -= dyaw;
    this.pitchDebt -= dpitch;
    if (dyaw) heading.applyAxisAngle(_up, dyaw);
    this.pitch = clamp(this.pitch + dpitch, CFG.pitchMin, CFG.pitchMax);

    // ---- Abeto-Messenger-style fluid auto-follow camera (no mouse required when turning A/D or moving)
    const speed = p.speed;
    let targetYawVel = 0;
    if (interactive && !input.dragging && this.sinceLook > CFG.recentreDelay) {
      const mx = input.move.x;
      const my = input.move.y;
      const pureBack = my < -0.5 && Math.abs(mx) < 0.25;
      if (!pureBack) {
        const a = signedAngle(heading, p.facing, _up);
        // Never flip 180 deg when walking straight toward the camera; smoothly follow any forward or lateral arc.
        const backFade = 1 - smoothstep(1.85, 2.55, Math.abs(a));
        const runFactor = smoothstep(1.5, 4.2, speed);
        // Immediate keyboard turn response when pressing A/D (even from standstill or against a rail).
        const steer = Math.abs(mx) > 0.05 ? -mx * (1.5 + 0.65 * runFactor) : 0;
        // Follow-through alignment that brings the camera cleanly behind Gioia's shoulders.
        const align = speed > 0.25 ? Math.sin(a) * backFade * (1.55 + 0.75 * runFactor) : 0;
        if (steer !== 0 && align !== 0 && Math.sign(steer) === Math.sign(align)) {
          targetYawVel = Math.sign(steer) * Math.max(Math.abs(steer), Math.abs(align));
        } else {
          targetYawVel = clamp(steer + align, -2.25, 2.25);
        }
        // Gently ease pitch toward the active preset pitch while exploring without mouse drag.
        if (speed > 0.35 || Math.abs(mx) > 0.05) {
          this.pitch += (preset.pitch - this.pitch) * ease(2.2, dt);
        }
      }
    } else if (input.dragging) {
      this.autoYawVel = 0;
    }
    // Smoothly ramp yaw velocity in and coast to a velvety stop on key release.
    const yawRate = targetYawVel !== 0 ? 7.8 : 6.2;
    this.autoYawVel += (targetYawVel - this.autoYawVel) * ease(yawRate, dt);
    if (Math.abs(this.autoYawVel) < 1e-4 && targetYawVel === 0) this.autoYawVel = 0;
    if (this.autoYawVel) heading.applyAxisAngle(_up, this.autoYawVel * dt);

    // When not touching the mouse, smoothly settle pitch towards the chosen view preset (e.g. after switching V).
    if (interactive && !input.dragging && this.sinceLook > 0.6) {
      this.pitch += (preset.pitch - this.pitch) * ease(3.2, dt);
    }
    projectOnTangent(heading, _up).normalize();

    // Smooth automatic indoor framing when Gioia walks inside La Mangiatoia or Palestra Juvenia,
    // and sleek wider chase framing when cruising on the red Vespa!
    const inK = this.indoorS.update(isInsideMangiatoia(p.pos) || isInsideJuvenia(p.pos) ? 1 : 0, dt);
    const vBoost = vespa.riding ? 1 : 0;
    const effPresetPitch = preset.pitch + (0.12 - preset.pitch) * inK + 0.04 * vBoost;
    const effPresetDist = this.zoom + (Math.min(this.zoom, 2.95) - this.zoom) * inK + 1.05 * vBoost;
    const effPresetHeight = preset.height + (1.50 - preset.height) * inK + 0.14 * vBoost;
    const effPresetShoulder = preset.shoulder + (0.28 - preset.shoulder) * inK - preset.shoulder * 0.6 * vBoost;
    const effPresetFov = preset.fov + (56 - preset.fov) * inK + 5 * vBoost;

    // Gently settle pitch toward indoor level when walking inside so the whole dining room opens ahead
    if (inK > 0.15 && !input.dragging && this.sinceLook > 0.25) {
      this.pitch += (effPresetPitch - this.pitch) * ease(4.2, dt);
    }

    // ---- pivot
    this.vel.lerp(p.vel, ease(6.5, dt));
    projectOnTangent(this.vel, _up);
    const r = p.pos.length();
    this.alt += (r - this.alt) * ease(p.grounded ? 11 : 7, dt);
    this.alt = clamp(this.alt, r - 0.4, r + 0.4);

    const cp = Math.cos(this.pitch);
    const sp = Math.sin(this.pitch);
    _view.copy(heading).multiplyScalar(cp).addScaledVector(_up, -sp);
    _right.crossVectors(heading, _up);
    _back.copy(_view).negate();

    const want = this.zoomS.update(effPresetDist, dt);
    const close = smoothstep(2.6, 1.3, want);
    const baseHeight = this.heightS.update(effPresetHeight, dt);
    const extraHeight = Math.max(0, baseHeight - CFG.height);

    // Head: always inside the player's own clearance, so every cast starts in free space and the chain
    // head -> extraHeight -> trail -> shoulder -> camera can never cross a wall or low pergola roof.
    _head.copy(_up).multiplyScalar(this.alt + CFG.height + close * 0.06);
    if (extraHeight > 0.01) {
      const lift = Math.max(0, physics.castBall(_head, _up, extraHeight, CFG.radius) - 0.02);
      _head.addScaledVector(_up, lift);
    }
    const v = this.vel.length();
    if (v > 0.05) {
      _dir.copy(this.vel).multiplyScalar(-1 / v);
      const back = v * CFG.trail * smoothstep(1.2, 3, want);
      _head.addScaledVector(_dir, Math.max(0, physics.castBall(_head, _dir, back, CFG.radius) - 0.01));
    }

    // Shoulder offset, if there is room for it (fades toward centre at wider distances).
    const wantSide = effPresetShoulder * (1 - close * 0.25) * (1 - 0.7 * smoothstep(4.5, 9.5, want));
    const room = physics.castBall(_head, _right, wantSide + 0.12, CFG.radius) - 0.12;
    const side = Math.min(this.shoulder.update(Math.min(wantSide, Math.max(0, room)), dt), Math.max(0, room));
    _pivot.copy(_head).addScaledVector(_right, side);

    // ---- distance: whiskers make it shorten early and softly, the ball is the hard limit.
    let soft = want;
    for (let i = 0; i < WHISKERS.length; i++) {
      const [angle, weight] = WHISKERS[i]!;
      _dir.copy(_back).applyAxisAngle(_up, angle);
      const t = physics.castRay(_pivot, _dir, want + 0.3);
      if (t < want) soft = Math.min(soft, want + (t * Math.cos(angle) - want) * weight);
    }
    const hard = physics.castBall(_pivot, _back, want, CFG.radius);
    soft = Math.max(Math.min(soft, hard), 0.35);
    const cur = this.dist.update(soft, dt, soft < this.dist.value ? 13 : 4.2);
    if (cur > hard) {
      this.dist.value = hard;
      this.dist.velocity = Math.min(0, this.dist.velocity);
    }
    const d = Math.max(0.2, Math.min(cur, hard));

    // ---- pose
    const pose = this.pose;
    pose.pos.copy(_pivot).addScaledVector(_back, d);
    _dir.copy(_pivot).addScaledVector(_view, 3).addScaledVector(this.vel, CFG.ahead).sub(pose.pos).normalize();
    lookQuaternion(_dir, _up, pose.quat);
    const run = smoothstep(2.2, 4.3, v);
    pose.fov = this.fovS.update(effPresetFov + run * CFG.fovRun, dt);
    runtime.camera.distance = pose.pos.distanceTo(_head);
    return pose;
  }
}

export const THIRD = CFG;
