/**
 * Drivable Rosso Corsa Italian Vespa scooter spawned right in La Piazza (and summonable anywhere on the planet).
 * While riding, drives `PlanetController.stepScooter` so it gets full Rapier spherical collisions,
 * slope following, curb gliding, motorcycle banking, steerable handlebars, spinning wheels & kickstand.
 */
import { Quaternion, Vector3, type Object3D } from 'three';
import { input } from '../interactions/input';
import type { PlanetController } from '../physics/controller';
import {
  headingToVector,
  localToWorld,
  lookQuaternion,
  projectOnTangent,
  upAt,
} from '../physics/planet';
import { runtime } from '../store/runtime';

export const VESPA_PIAZZA_SPAWN = { x: 5.2, y: -9.0, heading: -0.64 } as const;

const MAX_SPEED = 11.8;       // ~42 km/h comfortable Piazza & country road cruise
const BOOST_SPEED = 16.0;     // ~58 km/h with Shift held
const MAX_REVERSE = -3.0;
const ACCEL = 11.5;
const BRAKE_DECEL = 28.0;
const COAST_DRAG = 4.6;
const WHEEL_RADIUS = 0.24;

const _v = new Vector3();
const _side = new Vector3();
const _up = new Vector3();
const _qBank = new Quaternion();
const _fwdLocal = new Vector3(0, 0, -1);

class VespaController {
  readonly pos = new Vector3();
  readonly up = new Vector3(0, 1, 0);
  readonly facing = new Vector3(0, 0, -1);
  readonly quat = new Quaternion();
  readonly grips: Record<'Left' | 'Right', Object3D | null> = { Left: null, Right: null };

  /** True when Gioia is seated on the Vespa and driving. */
  riding = false;
  /** Signed forward speed along facing (m/s). */
  speed = 0;
  /** Front fork/handlebar steering angle in radians (+ left, - right). */
  steer = 0;
  /** Realistic motorcycle lean angle in radians (+ rolls right, - rolls left). */
  lean = 0;
  /** Accumulated wheel rotation in radians. */
  wheelAngle = 0;
  /** True while actively braking (lights up ruby taillight!). */
  braking = false;
  /** 1 = parked kickstand deployed, 0 = retracted while riding. */
  standT = 1;

  private initialized = false;
  private listeners = new Set<() => void>();

  constructor() {
    this.placeAtPole(VESPA_PIAZZA_SPAWN.x, VESPA_PIAZZA_SPAWN.y, VESPA_PIAZZA_SPAWN.heading);
  }

  subscribe(fn: () => void): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  private notify(): void {
    this.listeners.forEach((fn) => fn());
  }

  /** Place the parked Vespa cleanly at a pole-chart (x, y) & compass heading (radians). */
  placeAtPole(x: number, y: number, heading: number, z = 0): void {
    localToWorld(x, y, z, this.pos);
    upAt(this.pos, this.up);
    headingToVector(heading, this.pos, this.facing);
    projectOnTangent(this.facing, this.up).normalize();
    lookQuaternion(this.facing, this.up, this.quat);
    this.speed = 0;
    this.steer = 0;
    this.lean = 0;
    this.braking = false;
    this.standT = 1;
  }

  /** Snap parked Vespa onto exact Rapier ground collider once physics world is ready. */
  ensureGrounded(c: PlanetController): void {
    if (this.initialized) return;
    this.initialized = true;
    const hit = c.probeGroundAt(this.pos);
    if (hit) {
      this.pos.copy(hit);
      upAt(this.pos, this.up);
      projectOnTangent(this.facing, this.up).normalize();
      lookQuaternion(this.facing, this.up, this.quat);
    }
  }

  /** Distance (m) from a world position to the parked Vespa. */
  distanceTo(worldPos: Vector3): number {
    return this.pos.distanceTo(worldPos);
  }

  /** Put Gioia on the red Vespa and hand over scooter controls! */
  mount(c: PlanetController): void {
    if (this.riding) return;
    this.ensureGrounded(c);
    this.riding = true;
    this.speed = 0;
    this.steer = 0;
    this.lean = 0;
    this.braking = false;
    c.teleport(this.pos, this.facing, true);
    runtime.camera.heading.copy(this.facing);
    this.notify();
  }

  /** Park the Vespa right here and step Gioia safely off to the left side. */
  dismount(c: PlanetController): void {
    if (!this.riding) return;
    this.riding = false;
    this.speed = 0;
    this.steer = 0;
    this.braking = false;
    // Freeze scooter world pose right where she stopped
    this.pos.copy(c.pos);
    this.up.copy(c.up);
    this.facing.copy(c.facing);
    lookQuaternion(this.facing, this.up, this.quat);

    // Step Gioia gently ~0.95 m to the left of the parked Vespa (or right if blocked)
    _side.crossVectors(this.up, this.facing).normalize(); // left vector
    _v.copy(this.pos).addScaledVector(_side, 0.95);
    c.teleport(_v, this.facing);
    this.notify();
  }

  /** Summon the red Vespa right beside Gioia anywhere on the planet (Corralejo, Roma, Juvenia, Piazza!). */
  summonNearPlayer(c: PlanetController): void {
    if (this.riding) return;
    _side.crossVectors(c.facing, c.up).normalize(); // right vector
    _v.copy(c.pos).addScaledVector(c.facing, 1.9).addScaledVector(_side, 0.9);
    const ground = c.probeGroundAt(_v);
    if (ground) this.pos.copy(ground);
    else this.pos.copy(_v);
    upAt(this.pos, this.up);
    this.facing.copy(c.facing);
    projectOnTangent(this.facing, this.up).normalize();
    lookQuaternion(this.facing, this.up, this.quat);
    this.speed = 0;
    this.steer = 0;
    this.lean = 0;
    this.standT = 1;
    this.notify();
  }

  /** One fixed simulation step while Gioia is riding the Vespa. */
  stepRiding(dt: number, c: PlanetController, interactive: boolean): void {
    const throttle = interactive ? input.move.y : 0;
    const steerIn = interactive ? -input.move.x : 0; // +1 left (A), -1 right (D)
    const boost = interactive && input.run;
    const maxFwd = boost ? BOOST_SPEED : MAX_SPEED;

    this.braking = false;
    if (throttle > 0.05) {
      if (this.speed < 0) {
        this.speed = Math.min(0, this.speed + BRAKE_DECEL * throttle * dt);
        this.braking = true;
      } else {
        this.speed = Math.min(maxFwd, this.speed + ACCEL * throttle * (boost ? 1.35 : 1.0) * dt);
      }
    } else if (throttle < -0.05) {
      if (this.speed > 0) {
        this.speed = Math.max(0, this.speed - BRAKE_DECEL * Math.abs(throttle) * dt);
        this.braking = true;
      } else {
        this.speed = Math.max(MAX_REVERSE, this.speed + ACCEL * throttle * dt);
      }
    } else {
      // Smooth engine braking / rolling coast
      const drag = COAST_DRAG * dt;
      if (Math.abs(this.speed) <= drag) this.speed = 0;
      else this.speed -= Math.sign(this.speed) * drag;
    }

    // Smooth handlebar steering angle
    const targetSteer = steerIn * (0.52 - 0.16 * Math.min(1, Math.abs(this.speed) / MAX_SPEED));
    this.steer += (targetSteer - this.steer) * (1 - Math.exp(-11 * dt));

    // Yaw rate: responsive turning while moving, plus gentle low-speed pivot so Piazza maneuvers feel effortless
    const absSpd = Math.abs(this.speed);
    const dirSign = this.speed >= -0.05 ? 1 : -1;
    const turnAuthority = absSpd > 0.12 ? Math.min(1, 0.38 + absSpd / 4.2) : 0.48;
    const yawDelta = steerIn * dirSign * 2.15 * turnAuthority * dt;

    c.stepScooter(dt, this.speed, yawDelta);

    // If Rapier collision stopped forward progress (hit a wall/building), damp internal speed smoothly
    if (Math.abs(this.speed) > 0.8 && c.speed < Math.abs(this.speed) * 0.35) {
      this.speed = Math.sign(this.speed) * c.speed;
    }

    // Wheel spin & realistic motorcycle lean into curves
    this.wheelAngle -= (Math.sign(this.speed || 1) * c.speed / WHEEL_RADIUS) * dt;
    const targetLean = -this.steer * Math.min(1, c.speed / 6.5) * 0.56;
    this.lean += (targetLean - this.lean) * (1 - Math.exp(-9 * dt));
  }

  /** Sync visual transform every render frame (called by DrivableVespa.tsx). */
  syncRender(dt: number): void {
    const targetStand = this.riding ? 0 : 1;
    this.standT += (targetStand - this.standT) * (1 - Math.exp(-10 * dt));

    if (this.riding) {
      this.pos.copy(runtime.player.pos);
      this.up.copy(runtime.player.up);
      this.facing.copy(runtime.player.facing);
      lookQuaternion(this.facing, this.up, this.quat);
      // Roll Vespa cleanly around its local forward (-Z) axis for motorcycle banking
      _qBank.setFromAxisAngle(_fwdLocal, this.lean);
      this.quat.multiply(_qBank);
    } else {
      this.lean += (0 - this.lean) * (1 - Math.exp(-8 * dt));
      this.steer += (0.24 - this.steer) * (1 - Math.exp(-5 * dt)); // stylish slightly turned parked handlebar!
      upAt(this.pos, _up);
      this.up.copy(_up);
      lookQuaternion(this.facing, this.up, this.quat);
      // Subtle parked side tilt (0.04 rad)
      _qBank.setFromAxisAngle(_fwdLocal, 0.04 * this.standT);
      this.quat.multiply(_qBank);
    }
  }
}

export const vespa = new VespaController();
