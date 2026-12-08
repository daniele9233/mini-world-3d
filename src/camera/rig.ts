/** Chooses the camera mode and moves continuously between modes. One instance, driven by CameraRig.tsx. */
import { PerspectiveCamera, Vector3 } from 'three';
import { R, localToWorld, lookQuaternion, upAt } from '../physics/planet';
import { game, useGame, type CameraMode } from '../store/game';
import { runtime } from '../store/runtime';
import { globeFlight } from '../story/globeFlight';
import { Cinematic } from './cinematic';
import { Blend, Flight } from './flight';
import { Overview } from './overview';
import { Pose, clamp, smoothstep } from './pose';
import { ThirdPerson } from './thirdPerson';

export const FLY_IN_SECONDS = 6.2;

const _target = new Vector3();
const _dir = new Vector3();
const _up = new Vector3();

class CameraRigController {
  readonly overview = new Overview();
  readonly third = new ThirdPerson();
  readonly cinematic = new Cinematic();
  readonly flight = new Flight();
  private readonly blend = new Blend();
  /** What the camera showed last. */
  readonly current = new Pose();
  private mode: CameraMode = 'overview';
  /** Fixed pose for captures (window.__olw.setCameraPose). */
  private manual: Pose | null = null;
  /** Where to return after a cinematic. */
  private flightDone: (() => void) | null = null;
  private warned = false;

  /** Called by the store subscription and by the director. */
  setMode(next: CameraMode, blend?: number): void {
    if (next === this.mode) return;
    const prev = this.mode;
    this.mode = next;
    if (game().cameraMode !== next) useGame.setState({ cameraMode: next });
    if (this.flight.active) this.flight.active = false;
    if (next === 'overview') {
      this.overview.enterFrom(this.current);
      this.overview.offsetX = 0;
      this.overview.offsetY = 0;
      this.flyTo(2.6);
    } else if (next === 'third') {
      if (prev === 'overview') this.flyTo(FLY_IN_SECONDS * 0.6);
      else this.blend.start(this.current, blend ?? 1.5);
    } else {
      // Cinematic shots say themselves how to arrive.
      if (prev === 'overview') this.flyTo(3);
      else if (this.cinematic.pendingBlend === null) this.blend.start(this.current, blend ?? 1.4);
    }
  }

  get activeMode(): CameraMode {
    return this.mode;
  }

  get flying(): boolean {
    return this.flight.active || globeFlight.active;
  }

  private flyTo(seconds: number, done: (() => void) | null = null): void {
    this.flight.start(this.current, seconds);
    this.flightDone = done;
  }

  /** Title -> piazza. */
  flyIn(done: () => void): void {
    this.mode = 'third';
    useGame.setState({ cameraMode: 'third' });
    this.third.reset();
    this.third.alignBehind();
    this.flyTo(FLY_IN_SECONDS, done);
  }

  /** Jump to the end of a flight, with a short blend so that it is not a cut. */
  skipFlight(): void {
    if (!this.flight.active) return;
    this.flight.active = false;
    const near = this.current.pos.length() < R + 14;
    this.blend.start(this.current, near ? 0.7 : 1.3);
    const d = this.flightDone;
    this.flightDone = null;
    d?.();
  }

  /** No blend: straight to the live pose of the current mode. */
  cut(): void {
    this.flight.active = false;
    this.blend.start(this.current, 1e-3);
    this.third.reset();
  }

  setManual(local: Vector3 | null, look?: Vector3, fov = 46): void {
    if (!local || !look) {
      this.manual = null;
      return;
    }
    const p = new Pose();
    localToWorld(local.x, local.y, local.z, p.pos);
    localToWorld(look.x, look.y, look.z, _target);
    _dir.copy(_target).sub(p.pos).normalize();
    lookQuaternion(_dir, upAt(p.pos, _up), p.quat);
    p.fov = fov;
    this.manual = p;
  }

  update(dt: number, camera: PerspectiveCamera): void {
    const g = game();
    if (g.cameraMode !== this.mode) this.setMode(g.cameraMode);
    const playing = g.phase === 'play';
    const overviewOn = this.mode === 'overview';

    // The destination is always live: the player may move while the camera flies.
    let to: Pose;
    if (overviewOn) to = this.overview.update(dt, g.phase === 'title' || playing, camera.aspect);
    else if (this.mode === 'cinematic') {
      to = this.cinematic.update(dt);
      const b = this.cinematic.pendingBlend;
      if (b !== null) {
        this.cinematic.pendingBlend = null;
        if (b > 0 && !this.flight.active) this.blend.start(this.current, b);
      }
    } else to = this.third.update(dt, playing && !this.flight.active);

    let pose = to;
    if (globeFlight.active) {
      pose = globeFlight.update(dt, to, camera.aspect);
    } else if (this.flight.active) {
      _target.copy(runtime.player.pos).addScaledVector(runtime.player.up, 1.3);
      if (overviewOn) _target.set(0, 0, 0);
      pose = this.flight.update(dt, to, _target);
      if (!this.flight.active) {
        const d = this.flightDone;
        this.flightDone = null;
        d?.();
      }
    } else if (this.blend.active) pose = this.blend.update(dt, to);
    if (this.manual) pose = this.manual;
    if (!Number.isFinite(pose.pos.x + pose.pos.y + pose.pos.z + pose.quat.x + pose.quat.y + pose.quat.z + pose.quat.w + pose.fov)) {
      // A broken shot must never break the frame: stay where we are.
      if (!this.warned) console.warn('[olw] camera: invalid pose ignored', this.mode);
      this.warned = true;
      pose = this.current;
    }

    this.current.copy(pose);
    camera.position.copy(pose.pos);
    camera.quaternion.copy(pose.quat);
    const alt = pose.pos.length() - R;
    // Depth precision follows the altitude: centimetres on the ground, hundreds of metres from space.
    const near = clamp(alt * 0.02, 0.08, 4);
    const far = 900 + Math.max(0, alt) * 2;
    if (Math.abs(camera.fov - pose.fov) > 1e-3 || Math.abs(camera.near - near) > near * 0.02 || camera.far !== far) {
      camera.fov = pose.fov;
      camera.near = near;
      camera.far = far;
      camera.updateProjectionMatrix();
    }
    camera.up.copy(_up.set(0, 1, 0).applyQuaternion(pose.quat));
    camera.updateMatrixWorld();
    runtime.camera.ground = 1 - smoothstep(6, 60, alt);
  }
}

export const rig = new CameraRigController();
