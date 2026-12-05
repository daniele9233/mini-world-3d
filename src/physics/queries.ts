/** Scene queries for the camera, the feet and the story. Safe to call before the physics world exists. */
import type RAPIER from '@dimforge/rapier3d-compat';
import { Vector3 } from 'three';
import type { ColliderSet } from './colliders';

type Rapier = typeof RAPIER;

const EXCLUDE_SENSORS = 8;
const IDENTITY = { x: 0, y: 0, z: 0, w: 1 };

export interface GroundHit {
  hit: boolean;
  /** Distance along the ray. */
  distance: number;
  readonly point: Vector3;
  readonly normal: Vector3;
}

class PhysicsQueries {
  private rapier: Rapier | null = null;
  private world: RAPIER.World | null = null;
  private body: RAPIER.RigidBody | null = null;
  private colliderSet: ColliderSet | null = null;
  private ray: RAPIER.Ray | null = null;
  private readonly balls = new Map<number, RAPIER.Ball>();

  attach(rapier: Rapier, world: RAPIER.World, set: ColliderSet, body: RAPIER.RigidBody | null): void {
    this.rapier = rapier;
    this.world = world;
    this.colliderSet = set;
    this.body = body;
    this.ray = new rapier.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: -1, z: 0 });
  }

  detach(): void {
    this.rapier = null;
    this.world = null;
    this.colliderSet = null;
    this.body = null;
    this.ray = null;
    this.balls.clear();
  }

  get ready(): boolean {
    return this.world !== null;
  }

  get colliders(): ColliderSet | null {
    return this.colliderSet;
  }

  get source(): string {
    return this.colliderSet ? `${this.colliderSet.source} (${this.colliderSet.colliders.length} colliders, ${this.colliderSet.triangles} tris)` : 'none';
  }

  private readonly seesThrough = (c: RAPIER.Collider): boolean => !this.colliderSet?.transparent.has(c.handle);

  /** Free distance of a ball moving from a point along a unit direction; `max` if nothing is in the way. */
  castBall(from: Vector3, dir: Vector3, max: number, radius: number, forCamera = true): number {
    const w = this.world;
    if (!w || !this.rapier || max <= 0) return max;
    let ball = this.balls.get(radius);
    if (!ball) this.balls.set(radius, (ball = new this.rapier.Ball(radius)));
    const hit = w.castShape(
      from,
      IDENTITY,
      dir,
      ball,
      0,
      max,
      true,
      EXCLUDE_SENSORS,
      undefined,
      undefined,
      this.body ?? undefined,
      forCamera ? this.seesThrough : undefined,
    );
    return hit ? Math.min(max, hit.time_of_impact) : max;
  }

  /** Ray distance; `max` if nothing is hit. */
  castRay(from: Vector3, dir: Vector3, max: number, forCamera = true): number {
    const w = this.world;
    if (!w || !this.ray) return max;
    this.ray.origin = from;
    this.ray.dir = dir;
    const hit = w.castRay(
      this.ray,
      max,
      true,
      EXCLUDE_SENSORS,
      undefined,
      undefined,
      this.body ?? undefined,
      forCamera ? this.seesThrough : undefined,
    );
    return hit ? hit.timeOfImpact : max;
  }

  /** Ray with point and normal. */
  castGround(from: Vector3, dir: Vector3, max: number, out: GroundHit): GroundHit {
    out.hit = false;
    const w = this.world;
    if (!w || !this.ray) return out;
    this.ray.origin = from;
    this.ray.dir = dir;
    const h = w.castRayAndGetNormal(
      this.ray,
      max,
      true,
      EXCLUDE_SENSORS,
      undefined,
      undefined,
      this.body ?? undefined,
    );
    if (!h) return out;
    out.hit = true;
    out.distance = h.timeOfImpact;
    out.point.copy(from).addScaledVector(dir, h.timeOfImpact);
    out.normal.set(h.normal.x, h.normal.y, h.normal.z);
    return out;
  }

  /** Distance from a point to the nearest solid the camera cannot see through (negative inside). Debug and tests. */
  clearance(p: Vector3): number {
    const w = this.world;
    if (!w) return Infinity;
    const r = w.projectPoint(p, false, EXCLUDE_SENSORS, undefined, undefined, this.body ?? undefined, this.seesThrough);
    if (!r) return Infinity;
    const d = Math.hypot(r.point.x - p.x, r.point.y - p.y, r.point.z - p.z);
    return r.isInside ? -d : d;
  }
}

export const physics = new PhysicsQueries();
