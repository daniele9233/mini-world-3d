/** The player: controller + intent + interpolated state. Created by PlayerBody once the physics world exists. */
import { Vector3 } from 'three';
import { input } from '../interactions/input';
import { game } from '../store/game';
import { runtime } from '../store/runtime';
import { vespa } from '../story/vespa';
import { SPAWN } from './blockout';
import type { ColliderSet } from './colliders';
import type { MoveIntent, PlanetController } from './controller';
import { engine } from './loop';
import {
  headingQuaternion,
  localToWorld,
  projectOnTangent,
  signedAngle,
  slerpUnit,
  transportHeading,
  upAt,
} from './planet';
import { resolveSurface } from './surfaces';

const _side = new Vector3();
const _to = new Vector3();
const _dir = new Vector3();

/** A short move without physics (onto a seat, off it): position along the sphere, facing turned smoothly. */
interface Glide {
  from: Vector3;
  to: Vector3;
  fromFacing: Vector3;
  toFacing: Vector3;
  t: number;
  duration: number;
  done: (() => void) | null;
}

const smooth = (x: number) => x * x * (3 - 2 * x);

/** Orders given by the story or by an emote while the keyboard is not in charge. */
export interface Script {
  /** Walk here (world). */
  goTo: Vector3 | null;
  /** Then face this point (world). */
  face: Vector3 | null;
  arrive: number;
}

class Player {
  controller: PlanetController | null = null;
  colliders: ColliderSet | null = null;
  readonly intent: MoveIntent = { wish: new Vector3(), run: false, jump: false, backpedal: false };
  readonly script: Script = { goTo: null, face: null, arrive: 0.12 };
  /** Movement keys ignored (story, sitting). */
  locked = false;
  /** No physics at all: she is seated (the seat would push the capsule away). */
  frozen = false;
  private glideState: Glide | null = null;
  private readonly transportUp = new Vector3(0, 1, 0);
  private stuck = 0;

  attach(c: PlanetController): void {
    this.controller = c;
    this.spawn();
  }

  spawn(): void {
    this.teleport(SPAWN.x, SPAWN.y, SPAWN.heading);
  }

  /** Local piazza metres + compass heading in radians (0 = north, positive = east). */
  teleport(x: number, y: number, heading: number, z = 0): void {
    const c = this.controller;
    if (!c) return;
    c.teleport(localToWorld(x, y, z, _to), heading);
    this.transportUp.copy(c.up);
    runtime.camera.heading.copy(c.facing);
    this.clearScript();
    this.publish(1);
  }

  /** Move the feet to `to` and face `facing` in `seconds`, ignoring collisions, then call `done`. */
  glide(to: Vector3, facing: Vector3, seconds: number, done: (() => void) | null = null): void {
    const c = this.controller;
    if (!c) return;
    this.glideState = {
      from: c.pos.clone(),
      to: to.clone(),
      fromFacing: c.facing.clone(),
      toFacing: facing.clone(),
      t: 0,
      duration: Math.max(0.05, seconds),
      done,
    };
  }

  cancelGlide(): void {
    this.glideState = null;
  }

  get gliding(): boolean {
    return this.glideState !== null;
  }

  private stepGlide(dt: number): void {
    const c = this.controller!;
    const g = this.glideState!;
    c.snapshot();
    g.t = Math.min(1, g.t + dt / g.duration);
    const k = smooth(g.t);
    const r = g.from.length() + (g.to.length() - g.from.length()) * k;
    slerpUnit(_dir.copy(g.from).normalize(), _to.copy(g.to).normalize(), k, _dir);
    c.pos.copy(_dir).multiplyScalar(r);
    const oldUp = _side.copy(c.up);
    upAt(c.pos, c.up);
    transportHeading(runtime.camera.heading, oldUp, c.up);
    this.transportUp.copy(c.up);
    slerpUnit(g.fromFacing, g.toFacing, k, c.facing);
    projectOnTangent(c.facing, c.up).normalize();
    c.vel.set(0, 0, 0);
    c.vUp = 0;
    c.speed = 0;
    c.turnRate = 0;
    c.grounded = true;
    if (g.t >= 1) {
      this.glideState = null;
      g.done?.();
    }
  }

  clearScript(): void {
    this.script.goTo = null;
    this.script.face = null;
    this.stuck = 0;
  }

  get scripted(): boolean {
    return this.script.goTo !== null || this.script.face !== null;
  }

  /** One simulation step. */
  fixed(dt: number): void {
    const c = this.controller;
    if (!c) return;
    if (this.glideState) {
      this.stepGlide(dt);
      return;
    }
    if (this.frozen) {
      c.snapshot();
      c.speed = 0;
      c.turnRate = 0;
      return;
    }
    const i = this.intent;
    const phase = game().phase;
    const third = game().cameraMode === 'third';
    i.wish.set(0, 0, 0);
    i.run = false;
    i.jump = false;
    i.backpedal = false;

    // The view heading lives in the tangent plane of the player: carry it along.
    transportHeading(runtime.camera.heading, this.transportUp, c.up);
    this.transportUp.copy(c.up);

    if (vespa.riding) {
      vespa.stepRiding(dt, c, phase === 'play' && third && !this.locked);
    } else {
      if (this.scripted) this.follow(c, dt);
      else if (phase === 'play' && third && !this.locked) {
        const h = runtime.camera.heading;
        _side.crossVectors(h, c.up);
        i.wish.copy(h).multiplyScalar(input.move.y).addScaledVector(_side, input.move.x);
        i.run = input.run;
        i.backpedal = input.aim && input.move.y < -0.1;
        i.jump = input.takeJump();
      }
      c.step(dt, i);
    }
    // Fell through the terrain onto the safety net: put her back on top of the world.
    if (c.safety !== null && c.grounded && c.groundCollider?.handle === c.safety) {
      c.teleport(_to.copy(c.pos), c.facing.clone());
      this.transportUp.copy(c.up);
    }
  }

  private follow(c: PlanetController, dt: number): void {
    const s = this.script;
    const i = this.intent;
    if (s.goTo) {
      _to.copy(s.goTo).sub(c.pos);
      projectOnTangent(_to, c.up);
      const d = _to.length();
      this.stuck = c.speed < 0.15 ? this.stuck + dt : 0;
      if (d < s.arrive || this.stuck > 0.8) {
        s.goTo = null;
        this.stuck = 0;
      } else {
        i.wish.copy(_to).multiplyScalar(Math.min(1, 0.25 + d * 0.9) / d);
        return;
      }
    }
    if (s.face) {
      _to.copy(s.face).sub(c.pos);
      projectOnTangent(_to, c.up);
      if (_to.lengthSq() < 1e-4) {
        s.face = null;
        return;
      }
      _to.normalize();
      const a = signedAngle(c.facing, _to, c.up);
      const step = Math.sign(a) * Math.min(Math.abs(a) * (1 - Math.exp(-5.5 * dt)), 3.4 * dt);
      c.facing.applyAxisAngle(c.up, step);
      projectOnTangent(c.facing, c.up).normalize();
      c.turnRate = step / dt;
      if (Math.abs(a) < 0.03) s.face = null;
    }
  }

  /** Interpolate and publish what the rest of the game sees. */
  publish(alpha = engine.alpha): void {
    const c = this.controller;
    if (!c) return;
    const p = runtime.player;
    c.sample(alpha, p.pos, p.up, p.facing);
    headingQuaternion(p.facing, p.up, p.quat);
    p.vel.copy(c.vel);
    p.speed = c.speed;
    p.vUp = c.vUp;
    p.turnRate = c.turnRate;
    p.grounded = c.grounded;
    p.airTime = c.airTime;
    p.groundNormal.copy(c.groundNormal);
    if (c.groundCollider) p.surface = resolveSurface(this.colliders?.surface.get(c.groundCollider.handle), c.pos);
  }
}

export const player = new Player();
