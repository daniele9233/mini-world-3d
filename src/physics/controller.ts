/**
 * Kinematic character controller for a spherical world, built on Rapier scene queries.
 *
 * The capsule floats `BODY.hover` above the feet. Everything lower than that (cobbles, curbs, stairs, slopes) is handled
 * by a ball cast down, so the character rolls over it like a wheel and never bumps; everything higher is a wall and is
 * handled by collide-and-slide. "Up" is recomputed every step from the position: there is no pole and no world axis.
 *
 * Works in Node too (see tests/unit/controller.test.ts).
 */
import type RAPIER from '@dimforge/rapier3d-compat';
import { Quaternion, Vector3 } from 'three';
import { BODY, GRAVITY, MOVE } from './config';
import { headingQuaternion, headingToVector, projectOnTangent, signedAngle, transportHeading, upAt } from './planet';

type Rapier = typeof RAPIER;

export interface MoveIntent {
  /** Wanted direction, tangent at the character, length 0..1. */
  wish: Vector3;
  run: boolean;
  /** Edge: true only on the step the key went down. */
  jump: boolean;
  /** Keep facing forward while moving backwards. */
  backpedal: boolean;
}

/** QueryFilterFlags.EXCLUDE_SENSORS, inlined so that this file only needs Rapier types. */
const EXCLUDE_SENSORS = 8;

const PROBE_START = 0.8;
const COS_SLOPE = Math.cos(BODY.maxSlope);
const COS_FLAT = Math.cos((8 * Math.PI) / 180);
const MAX_SLIDES = 4;
const TURN_TIME = 0.6;
const STILL: MoveIntent = { wish: new Vector3(), run: false, jump: false, backpedal: false };
/** How far the centre may hang over an edge before the character falls off it. */
const LEDGE = 0.1;

const _dir = new Vector3();
const _rem = new Vector3();
const _c = new Vector3();
const _n = new Vector3();
const _firstN = new Vector3();
const _d = new Vector3();
const _p = new Vector3();
const _start = new Vector3();
const _target = new Vector3();
const _newUp = new Vector3();
const _down = new Vector3();
const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
const _identity = { x: 0, y: 0, z: 0, w: 1 };
const _q = new Quaternion();

export class PlanetController {
  /** Feet, world. */
  readonly pos = new Vector3(0, 90, 0);
  readonly up = new Vector3(0, 1, 0);
  /** Unit tangent the body faces. */
  readonly facing = new Vector3(0, 0, -1);
  /** Tangent velocity. */
  readonly vel = new Vector3();
  /** Radial velocity, positive away from the centre. */
  vUp = 0;
  grounded = true;
  readonly groundNormal = new Vector3(0, 1, 0);
  groundCollider: RAPIER.Collider | null = null;
  /** Seconds since the feet left the ground. */
  airTime = 0;
  /** Distance actually covered along the ground in the last step / dt. */
  speed = 0;
  /** Radians/s of body turn in the last step, positive to the left. */
  turnRate = 0;
  /** Visual offset along up that hides the pop of a step (decays to 0). */
  stepOffset = 0;
  /** Handle of the safety net under the world: standing on it means she fell through, and is put back. */
  safety: number | null = null;

  /** One-shot events, cleared by the consumer. */
  jumped = false;
  landed = 0;
  /** +1 / -1 when a stepping turn on the spot starts (left / right). */
  turnStarted = 0;
  /** Stepping turns from standing, with the root following yaw = angle * smoothstep(t / 0.6) (gioia_anim.json). */
  turnClips = false;
  private turning = false;
  private turnSign = 0;
  private turnTotal = 0;
  private turnT = 0;
  private readonly turnFrom = new Vector3();
  private turnK = 0;
  private turnCooldown = 0;

  // Interpolation.
  readonly prevPos = new Vector3(0, 90, 0);
  readonly prevUp = new Vector3(0, 1, 0);
  readonly prevFacing = new Vector3(0, 0, -1);
  prevStepOffset = 0;

  private coyote = 0;
  private jumpBuffer = 0;
  private readonly quat = new Quaternion();
  private readonly capsule: RAPIER.Capsule;
  private readonly inner: RAPIER.Capsule;
  private readonly probe: RAPIER.Ball;
  private readonly ray: RAPIER.Ray;
  /** Height of the capsule centre above the feet. */
  readonly centre: number;
  readonly halfHeight: number;

  constructor(
    rapier: Rapier,
    private readonly world: RAPIER.World,
    /** Own body, ignored by every query. */
    readonly body: RAPIER.RigidBody | null = null,
  ) {
    const r = BODY.radius;
    this.halfHeight = (BODY.height - BODY.hover) / 2 - r;
    this.centre = BODY.hover + r + this.halfHeight;
    this.capsule = new rapier.Capsule(this.halfHeight, r);
    this.inner = new rapier.Capsule(this.halfHeight, r - 0.01);
    this.probe = new rapier.Ball(BODY.probe);
    this.ray = new rapier.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: -1, z: 0 });
  }

  /** Put the character on the ground under a world position (ray cast from above), facing a tangent direction. */
  teleport(p: Vector3, facing: Vector3 | number, keepHeight = false): void {
    this.pos.copy(p);
    upAt(p, this.up);
    if (typeof facing === 'number') headingToVector(facing, p, this.facing);
    else projectOnTangent(this.facing.copy(facing), this.up).normalize();
    this.vel.set(0, 0, 0);
    this.vUp = 0;
    this.speed = 0;
    this.turnRate = 0;
    this.stepOffset = 0;
    this.coyote = 0;
    this.jumpBuffer = 0;
    this.airTime = 0;
    this.jumped = false;
    this.landed = 0;
    this.turning = false;
    this.turnStarted = 0;
    this.grounded = false;
    this.groundCollider = null;
    this.groundNormal.copy(this.up);
    headingQuaternion(this.facing, this.up, this.quat);
    if (!keepHeight) {
      // From 2.2 m so that a teleport under an arch or an awning does not land on its roof; from high above when
      // that finds nothing but the safety net (the point is inside a hill).
      let from = 2.2;
      let hit = this.castRay(_p.copy(p).addScaledVector(this.up, from), from + 60);
      if (hit === null || (this.safety !== null && hit.collider.handle === this.safety)) {
        from = 40;
        hit = this.castRay(_p.copy(p).addScaledVector(this.up, from), from + 60) ?? hit;
      }
      if (hit !== null) {
        this.pos.copy(p).addScaledVector(this.up, from - hit.timeOfImpact);
        this.groundNormal.set(hit.normal.x, hit.normal.y, hit.normal.z);
        this.groundCollider = hit.collider;
        this.grounded = true;
      }
    }
    this.depenetrate();
    this.snapshot();
  }

  /** Copy the current state into the previous one (no interpolation across a cut). */
  snapshot(): void {
    this.prevPos.copy(this.pos);
    this.prevUp.copy(this.up);
    this.prevFacing.copy(this.facing);
    this.prevStepOffset = this.stepOffset;
  }

  /** Interpolated state for rendering. */
  sample(alpha: number, pos: Vector3, up: Vector3, facing: Vector3): void {
    const off = this.prevStepOffset + (this.stepOffset - this.prevStepOffset) * alpha;
    up.copy(this.prevUp).lerp(this.up, alpha).normalize();
    pos.copy(this.prevPos).lerp(this.pos, alpha).addScaledVector(up, off);
    facing.copy(this.prevFacing).lerp(this.facing, alpha);
    projectOnTangent(facing, up);
    if (facing.lengthSq() < 1e-8) facing.copy(this.facing);
    facing.normalize();
  }

  step(dt: number, intent: MoveIntent): void {
    this.snapshot();
    const up = this.up;
    upAt(this.pos, up);

    const onTheSpot = this.turn(dt, intent);
    this.accelerate(dt, onTheSpot ? STILL : intent);

    // Jump: coyote time + input buffer.
    this.coyote = this.grounded ? MOVE.coyote : this.coyote - dt;
    this.jumpBuffer = intent.jump ? MOVE.jumpBuffer : this.jumpBuffer - dt;
    if (this.jumpBuffer > 0 && this.coyote > 0) {
      this.vUp = MOVE.jump;
      this.jumpBuffer = 0;
      this.coyote = 0;
      this.grounded = false;
      this.jumped = true;
    }

    _start.copy(this.pos);
    headingQuaternion(this.facing, up, this.quat);

    // Tangential motion.
    _rem.copy(this.vel).multiplyScalar(dt);
    this.slide(_rem);

    // Radial motion.
    let drop: number = BODY.snap;
    if (!this.grounded) {
      const g = GRAVITY * (this.vUp < 0 ? MOVE.fallGravity : 1);
      const dv = -g * dt;
      let dz = this.vUp * dt + 0.5 * dv * dt;
      this.vUp = Math.max(this.vUp + dv, -MOVE.maxFall);
      if (dz > 0) dz = this.castCeiling(dz);
      this.pos.addScaledVector(up, dz);
      this.airTime += dt;
      drop = 0.01;
    }

    // Ground.
    if (this.vUp <= 0 || this.grounded) this.followGround(drop, dt);

    this.depenetrate();

    // New up: transport everything that lives in the tangent plane.
    upAt(this.pos, _newUp);
    transportHeading(this.facing, up, _newUp);
    this.vel.applyQuaternion(_q.setFromUnitVectors(up, _newUp));
    projectOnTangent(this.vel, _newUp);

    _d.copy(this.pos).sub(_start);
    projectOnTangent(_d, _newUp);
    this.speed = _d.lengthSq() > 1e-10 ? _d.length() / dt : 0;
    up.copy(_newUp);

    this.stepOffset *= Math.exp(-15 * dt);
    if (Math.abs(this.stepOffset) < 1e-5) this.stepOffset = 0;

    if (!Number.isFinite(this.pos.x + this.pos.y + this.pos.z)) this.recover();
  }

  /** Probe exact ground position beneath a world point (for parking/summoning vehicles or landing). */
  probeGroundAt(p: Vector3, out = new Vector3()): Vector3 | null {
    const up = _newUp.copy(p).normalize();
    let from = 3.0;
    let hit = this.castRay(_p.copy(p).addScaledVector(up, from), from + 40);
    if (hit === null || (this.safety !== null && hit.collider.handle === this.safety)) {
      from = 42;
      hit = this.castRay(_p.copy(p).addScaledVector(up, from), from + 60) ?? hit;
    }
    if (!hit) return null;
    return out.copy(p).addScaledVector(up, from - hit.timeOfImpact);
  }

  /** Spherical scooter physics step reusing Rapier collide-and-slide, ground following & depenetration. */
  stepScooter(dt: number, forwardSpeed: number, yawDelta: number): void {
    this.snapshot();
    const up = this.up;
    this.turning = false;
    this.turnStarted = 0;
    this.jumped = false;
    this.landed = 0;

    if (Math.abs(yawDelta) > 1e-6) {
      this.facing.applyAxisAngle(up, yawDelta);
      projectOnTangent(this.facing, up).normalize();
    }
    this.turnRate = dt > 1e-6 ? yawDelta / dt : 0;
    this.vel.copy(this.facing).multiplyScalar(forwardSpeed);

    _start.copy(this.pos);
    headingQuaternion(this.facing, up, this.quat);

    _rem.copy(this.vel).multiplyScalar(dt);
    this.slide(_rem);

    let drop: number = BODY.snap * 1.4;
    if (!this.grounded) {
      const g = GRAVITY * (this.vUp < 0 ? MOVE.fallGravity : 1);
      const dv = -g * dt;
      let dz = this.vUp * dt + 0.5 * dv * dt;
      this.vUp = Math.max(this.vUp + dv, -MOVE.maxFall);
      if (dz > 0) dz = this.castCeiling(dz);
      this.pos.addScaledVector(up, dz);
      this.airTime += dt;
      drop = 0.02;
    }
    if (this.vUp <= 0 || this.grounded) this.followGround(drop, dt);
    this.depenetrate();

    upAt(this.pos, _newUp);
    transportHeading(this.facing, up, _newUp);
    this.vel.applyQuaternion(_q.setFromUnitVectors(up, _newUp));
    projectOnTangent(this.vel, _newUp);

    _d.copy(this.pos).sub(_start);
    projectOnTangent(_d, _newUp);
    this.speed = _d.lengthSq() > 1e-10 ? _d.length() / dt : 0;
    up.copy(_newUp);

    this.stepOffset *= Math.exp(-15 * dt);
    if (Math.abs(this.stepOffset) < 1e-5) this.stepOffset = 0;
    if (!Number.isFinite(this.pos.x + this.pos.y + this.pos.z)) this.recover();
  }

  // ---------------------------------------------------------------------------------------------- pieces

  /** Returns true while a stepping turn on the spot holds her in place. */
  private turn(dt: number, intent: MoveIntent): boolean {
    this.turnRate = 0;
    if (this.turning) {
      this.turnT += dt;
      const s = Math.min(1, this.turnT / TURN_TIME);
      const before = this.turnTotal * this.turnK;
      this.turnK = s * s * (3 - 2 * s);
      this.facing.copy(this.turnFrom).applyAxisAngle(this.up, this.turnSign * this.turnTotal * this.turnK);
      projectOnTangent(this.facing, this.up).normalize();
      this.turnRate = (this.turnSign * (this.turnTotal * this.turnK - before)) / dt;
      if (s >= 1) {
        this.turning = false;
        this.turnCooldown = 0.6;
      }
      return true;
    }
    if (intent.wish.lengthSq() < 1e-4) return false;
    _dir.copy(intent.wish);
    if (intent.backpedal) _dir.negate();
    const a = signedAngle(this.facing, _dir, this.up);
    this.turnCooldown = Math.max(0, this.turnCooldown - dt);
    // Quarter turns only: a full reversal is turned while walking, it would take two clips (1.2 s) otherwise.
    const quarter = Math.abs(a) > 1.0 && Math.abs(a) < 2.2;
    if (this.turnClips && quarter && this.turnCooldown === 0 && this.grounded && !intent.backpedal && this.vel.lengthSq() < 0.06) {
      // From standing, a big change of direction is a stepping turn: the legs come from the clip, the root from here.
      this.turning = true;
      this.turnSign = Math.sign(a);
      this.turnTotal = Math.min(Math.abs(a), Math.PI / 2);
      this.turnT = 0;
      this.turnK = 0;
      this.turnFrom.copy(this.facing);
      this.turnStarted = this.turnSign;
      return this.turn(dt, intent);
    }
    let da = a * (1 - Math.exp(-MOVE.turn * dt));
    const lim = MOVE.turnMax * dt;
    if (da > lim) da = lim;
    else if (da < -lim) da = -lim;
    this.facing.applyAxisAngle(this.up, da);
    projectOnTangent(this.facing, this.up).normalize();
    this.turnRate = da / dt;
    return false;
  }

  private accelerate(dt: number, intent: MoveIntent): void {
    const top = intent.backpedal ? MOVE.backpedal : intent.run ? MOVE.run : MOVE.walk;
    _target.copy(intent.wish).multiplyScalar(top);
    projectOnTangent(_target, this.up);
    _d.copy(_target).sub(this.vel);
    if (!this.grounded) {
      this.vel.addScaledVector(_d, 1 - Math.exp(-MOVE.airResponse * dt));
      return;
    }
    _d.multiplyScalar(1 - Math.exp(-MOVE.response * dt));
    const slowing = _target.lengthSq() < this.vel.lengthSq();
    const lim = (slowing ? MOVE.decel : intent.run ? MOVE.accelRun : MOVE.accel) * dt;
    const l = _d.length();
    if (l > lim) _d.multiplyScalar(lim / l);
    this.vel.add(_d);
    if (_target.lengthSq() === 0 && this.vel.lengthSq() < 4e-4) this.vel.set(0, 0, 0);
  }

  /** Collide and slide in the tangent plane. Consumes `rem`, moves the feet, removes blocked velocity. */
  private slide(rem: Vector3): void {
    const up = this.up;
    let slides = 0;
    for (let i = 0; i < MAX_SLIDES; i++) {
      const len = rem.length();
      if (len < 1e-6) return;
      _dir.copy(rem).multiplyScalar(1 / len);
      _c.copy(this.pos).addScaledVector(up, this.centre);
      const hit = this.world.castShape(
        _c,
        this.quat,
        _dir,
        this.capsule,
        0,
        len + BODY.skin * 4,
        false,
        EXCLUDE_SENSORS,
        undefined,
        undefined,
        this.body ?? undefined,
      );
      if (hit === null) {
        this.pos.add(rem);
        return;
      }
      _n.set(hit.normal1.x, hit.normal1.y, hit.normal1.z);
      const approach = -_dir.dot(_n);
      if (approach < 1e-3) {
        // Grazing or moving away: not an obstacle.
        this.pos.add(rem);
        return;
      }
      // Advance until the capsule is one skin away along the normal.
      const free = hit.time_of_impact - BODY.skin / approach;
      if (free >= len) {
        this.pos.add(rem);
        return;
      }
      if (free > 0) {
        this.pos.addScaledVector(_dir, free);
        rem.addScaledVector(_dir, -free);
      }
      // A wall in the tangent plane. Floors and ceilings have no horizontal part: ignore them.
      projectOnTangent(_n, up);
      const nl = _n.length();
      if (nl < 0.08) {
        this.pos.add(rem);
        return;
      }
      _n.multiplyScalar(1 / nl);
      let into = rem.dot(_n);
      if (into < 0) rem.addScaledVector(_n, -into);
      into = this.vel.dot(_n);
      if (into < 0) this.vel.addScaledVector(_n, -into);
      if (slides === 0) _firstN.copy(_n);
      else if (rem.dot(_firstN) < -1e-7) {
        // Inner corner between two walls: the crease is vertical, so there is nowhere to go.
        rem.set(0, 0, 0);
        const v = this.vel.dot(_firstN);
        if (v < 0) this.vel.addScaledVector(_firstN, -v);
      }
      slides++;
    }
  }

  private castCeiling(dz: number): number {
    _c.copy(this.pos).addScaledVector(this.up, this.centre);
    const hit = this.world.castShape(
      _c,
      this.quat,
      this.up,
      this.inner,
      0,
      dz + BODY.skin,
      false,
      EXCLUDE_SENSORS,
      undefined,
      undefined,
      this.body ?? undefined,
    );
    if (hit === null) return dz;
    this.vUp = Math.min(this.vUp, 0);
    return Math.max(0, hit.time_of_impact - BODY.skin);
  }

  /** Ball probe down. Sticks to the ground, climbs steps, starts falls, reports landings. */
  private followGround(drop: number, dt: number): void {
    const up = this.up;
    const wasGrounded = this.grounded;
    _down.copy(up).negate();
    _p.copy(this.pos).addScaledVector(up, PROBE_START);
    const reach = PROBE_START - BODY.probe + drop;
    const hit = this.world.castShape(
      _p,
      _identity,
      _down,
      this.probe,
      0,
      reach,
      true,
      EXCLUDE_SENSORS,
      undefined,
      undefined,
      this.body ?? undefined,
    );

    let h = -Infinity;
    let collider: RAPIER.Collider | null = null;
    if (hit !== null && hit.time_of_impact > 0) {
      const w = hit.witness1;
      const rise = (w.x - this.pos.x) * up.x + (w.y - this.pos.y) * up.y + (w.z - this.pos.z) * up.z;
      if (rise <= BODY.step + 2e-3) {
        h = PROBE_START - BODY.probe - hit.time_of_impact;
        collider = hit.collider;
        _n.set(hit.normal1.x, hit.normal1.y, hit.normal1.z);
        if (_n.dot(up) < COS_FLAT) {
          // Touching an edge or a slope: ask the surface itself, a hair further in.
          _d.set(w.x - this.pos.x, w.y - this.pos.y, w.z - this.pos.z);
          projectOnTangent(_d, up);
          const l = _d.length();
          _c.set(w.x, w.y, w.z).addScaledVector(up, 0.06);
          if (l > 1e-4) _c.addScaledVector(_d, 0.02 / l);
          const r = this.castRay(_c, 0.14);
          // Nothing there: the witness sits on the lip of a step, which is walkable by definition.
          if (r !== null) _n.set(r.normal.x, r.normal.y, r.normal.z);
          else _n.copy(up);
          // Hanging over the lip of something too high to be a step: that is a ledge, not ground.
          if (l > LEDGE) {
            _c.copy(this.pos).addScaledVector(up, BODY.step);
            const under = this.castRay(_c, BODY.step + BODY.snap);
            if (under === null) collider = null;
          }
        }
      }
    }
    if (collider === null) {
      // Too high to step on, or a ledge: what is right under the centre?
      _c.copy(this.pos).addScaledVector(up, BODY.step);
      const r = this.castRay(_c, BODY.step + drop);
      if (r !== null) {
        h = BODY.step - r.timeOfImpact;
        collider = r.collider;
        _n.set(r.normal.x, r.normal.y, r.normal.z);
      }
    }

    if (collider === null || h < -drop) {
      if (wasGrounded) this.leaveGround();
      return;
    }

    if (_n.dot(up) < COS_SLOPE) {
      // Too steep to stand on. Its horizontal normal points downhill: never move up it.
      projectOnTangent(_n, up);
      const l = _n.length();
      if (l > 1e-3) {
        _n.multiplyScalar(1 / l);
        const into = this.vel.dot(_n);
        if (into < 0) this.vel.addScaledVector(_n, -into);
      }
      if (h > 0) {
        // A steep rise in front of her: she stays on the ground she stands on (a wall for the feet).
        if (!wasGrounded) this.vUp = Math.min(this.vUp, 0);
        return;
      }
      // Standing on a steep face: follow it down, sliding.
      this.pos.addScaledVector(up, h);
      if (l > 1e-3) this.vel.addScaledVector(_n, GRAVITY * 0.6 * dt);
      if (!wasGrounded) {
        this.landed = Math.max(this.landed, -this.vUp);
        this.airTime = 0;
      }
      this.vUp = 0;
      this.grounded = true;
      this.groundCollider = collider;
      this.groundNormal.copy(up);
      return;
    }

    if (wasGrounded) {
      // Hide from the eye whatever the slope of the ground does not explain: the rise of a step, a dip between stones.
      const slope = (-this.vel.dot(_n) / Math.max(0.2, _n.dot(up))) * dt;
      const pop = h - slope;
      if (Math.abs(pop) > 1.5e-3) this.stepOffset = clamp(this.stepOffset - pop, -0.4, 0.4);
    } else {
      this.landed = Math.max(this.landed, -this.vUp);
      this.vUp = 0;
      this.airTime = 0;
    }
    this.pos.addScaledVector(up, h);
    this.grounded = true;
    this.groundCollider = collider;
    this.groundNormal.copy(_n);
  }

  private leaveGround(): void {
    this.grounded = false;
    this.groundCollider = null;
    this.vUp = Math.min(this.vUp, 0);
    this.airTime = 0;
  }

  /** Push the capsule out of anything it overlaps (moving colliders, teleports, numerical creep). */
  private depenetrate(): void {
    const up = this.up;
    const r = BODY.radius;
    for (let it = 0; it < 4; it++) {
      _c.copy(this.pos).addScaledVector(up, this.centre);
      const touching = this.world.intersectionWithShape(
        _c,
        this.quat,
        this.inner,
        EXCLUDE_SENSORS,
        undefined,
        undefined,
        this.body ?? undefined,
      );
      if (touching === null) return;
      let best = 0;
      for (let k = 0; k < 5; k++) {
        _p.copy(_c).addScaledVector(up, this.halfHeight * (k / 2 - 1));
        const proj = touching.projectPoint(_p, false);
        if (proj === null) continue;
        _n.set(proj.point.x - _p.x, proj.point.y - _p.y, proj.point.z - _p.z);
        const dist = _n.length();
        if (dist < 1e-6) continue;
        _n.multiplyScalar(proj.isInside ? 1 / dist : -1 / dist);
        const depth = proj.isInside ? dist + r : r - dist;
        if (depth <= best) continue;
        // Only push sideways; the ground probe owns the vertical.
        projectOnTangent(_n, up);
        const l = _n.length();
        if (l < 0.15) continue;
        best = depth;
        _d.copy(_n).multiplyScalar(Math.min(depth / l, 0.5));
      }
      if (best <= 0) return;
      this.pos.add(_d);
      _d.normalize();
      const into = this.vel.dot(_d);
      if (into < 0) this.vel.addScaledVector(_d, -into);
    }
  }

  private castRay(origin: Vector3, length: number): RAPIER.RayColliderIntersection | null {
    this.ray.origin = origin;
    this.ray.dir = _down.copy(this.up).negate();
    return this.world.castRayAndGetNormal(
      this.ray,
      length,
      true,
      EXCLUDE_SENSORS,
      undefined,
      undefined,
      this.body ?? undefined,
    );
  }

  /** Should never happen; better a hop than a black screen. */
  private recover(): void {
    this.pos.copy(this.prevPos);
    this.up.copy(this.prevUp);
    this.facing.copy(this.prevFacing);
    this.vel.set(0, 0, 0);
    this.vUp = 0;
    this.speed = 0;
  }
}
