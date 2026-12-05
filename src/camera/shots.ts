/**
 * Cinematic shots, written as data (public/story/shots.json) in local piazza metres: x east, y north, z up.
 *
 * A shot is a list of segments played one after the other. `blend` is the time (s) used to arrive from the previous
 * camera: 0 is a cut. Points can also be the words "player" (her chest), "face" or "mote" (the memory being lived).
 */
import { CatmullRomCurve3, Vector3 } from 'three';
import { localToWorld, lookQuaternion, projectOnTangent, upAt, vectorToHeading, worldToLocal } from '../physics/planet';
import { runtime } from '../store/runtime';
import { Pose, lerp } from './pose';

export type Triple = [number, number, number];
export type PointSpec = Triple | 'player' | 'face' | 'mote' | 'between';

export interface DollySegment {
  type: 'dolly';
  /** Two or more points: a smooth spline goes through all of them. */
  path: PointSpec[];
  look: PointSpec | PointSpec[];
}
export interface OrbitSegment {
  type: 'orbit';
  center: PointSpec;
  radius: number | [number, number];
  /** Compass degrees of the camera around the centre (0 = north of it, 90 = east). */
  angle: [number, number];
  /** Angles measured from where she faces (0 = in front of her, 90 = on her right) instead of from north. */
  relative?: boolean;
  height: number | [number, number];
  look?: PointSpec;
}
export interface CraneSegment {
  type: 'crane';
  base: Triple;
  height: [number, number];
  look: PointSpec;
}
export interface FocusSegment {
  type: 'focus';
  /** A fixed camera that only breathes and zooms. */
  from: Triple;
  look: PointSpec;
}
export type Segment = (DollySegment | OrbitSegment | CraneSegment | FocusSegment) & {
  duration: number;
  blend?: number;
  ease?: string;
  fov?: number | [number, number];
  /** Degrees of roll, for the odd dutch angle. */
  roll?: number | [number, number];
};
export interface Shot {
  segments: Segment[];
}
export type ShotBook = Record<string, Shot>;

const _p = new Vector3();
const _l = new Vector3();
const _v = new Vector3();
const _up = new Vector3();

const range = (v: number | [number, number] | undefined, d: number, t: number): number =>
  v === undefined ? d : typeof v === 'number' ? v : lerp(v[0], v[1], t);

/** World position of a point of a shot. */
export function resolvePoint(p: PointSpec, mote: Vector3 | null, out: Vector3): Vector3 {
  if (p === 'player') return out.copy(runtime.player.pos).addScaledVector(runtime.player.up, 1.12);
  if (p === 'face') return out.copy(runtime.player.pos).addScaledVector(runtime.player.up, 1.42);
  if (p === 'mote') return mote ? out.copy(mote) : out.copy(runtime.player.pos).addScaledVector(runtime.player.up, 1.2);
  if (p === 'between') {
    // Halfway between her face and the light: both in the frame.
    out.copy(runtime.player.pos).addScaledVector(runtime.player.up, 1.38);
    if (mote) out.lerp(mote, 0.42);
    return out;
  }
  return localToWorld(p[0], p[1], p[2], out);
}

/** Segment prepared for playback: splines are built once. */
export class SegmentPlayer {
  private readonly path: CatmullRomCurve3 | null = null;
  private readonly looks: CatmullRomCurve3 | null = null;
  /** Compass heading she faced when the segment started (for relative orbits). */
  private readonly facing: number;

  constructor(
    readonly seg: Segment,
    private readonly mote: Vector3 | null,
  ) {
    this.facing = vectorToHeading(runtime.player.facing, runtime.player.pos);
    if (seg.type !== 'dolly') return;
    const pts = seg.path.map((p) => resolvePoint(p, mote, new Vector3()));
    this.path = new CatmullRomCurve3(pts.length === 1 ? [pts[0]!, pts[0]!.clone()] : pts, false, 'centripetal');
    // A list of look points (not a single [x, y, z]): the gaze travels along them.
    if (Array.isArray(seg.look) && !isTriple(seg.look) && seg.look.length > 1) {
      const l = (seg.look as PointSpec[]).map((p) => resolvePoint(p, mote, new Vector3()));
      if (l.length > 1) this.looks = new CatmullRomCurve3(l, false, 'centripetal');
    }
  }

  evaluate(t: number, out: Pose): Pose {
    const s = this.seg;
    switch (s.type) {
      case 'dolly': {
        this.path!.getPoint(t, out.pos);
        if (this.looks) this.looks.getPoint(t, _l);
        else resolvePoint(s.look as PointSpec, this.mote, _l);
        break;
      }
      case 'orbit': {
        resolvePoint(s.center, this.mote, _p);
        worldToLocal(_p, _v);
        let a = (lerp(s.angle[0], s.angle[1], t) * Math.PI) / 180;
        if (s.relative) a += this.facing;
        const r = range(s.radius, 3, t);
        localToWorld(_v.x + Math.sin(a) * r, _v.y + Math.cos(a) * r, range(s.height, 1.5, t), out.pos);
        resolvePoint(s.look ?? s.center, this.mote, _l);
        break;
      }
      case 'crane':
        localToWorld(s.base[0], s.base[1], lerp(s.height[0], s.height[1], t), out.pos);
        resolvePoint(s.look, this.mote, _l);
        break;
      case 'focus':
        localToWorld(s.from[0], s.from[1], s.from[2], out.pos);
        resolvePoint(s.look, this.mote, _l);
        break;
    }
    upAt(out.pos, _up);
    const roll = (range(s.roll, 0, t) * Math.PI) / 180;
    _v.copy(_l).sub(out.pos).normalize();
    if (roll) {
      projectOnTangent(_l.crossVectors(_v, _up), _up);
      _up.applyAxisAngle(_v, roll);
    }
    lookQuaternion(_v, _up, out.quat);
    out.fov = range(s.fov, 40, t);
    return out;
  }
}

const isTriple = (v: unknown): v is Triple =>
  Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === 'number' && Number.isFinite(x));
const isPoint = (v: unknown): v is PointSpec => isTriple(v) || v === 'player' || v === 'face' || v === 'mote' || v === 'between';

function isSegment(v: unknown): v is Segment {
  if (typeof v !== 'object' || v === null) return false;
  const s = v as Record<string, unknown>;
  if (typeof s.duration !== 'number' || !(s.duration > 0)) return false;
  const look = (x: unknown) => isPoint(x) || (Array.isArray(x) && x.length > 1 && x.every(isPoint));
  switch (s.type) {
    case 'dolly':
      return Array.isArray(s.path) && s.path.length > 0 && s.path.every(isPoint) && look(s.look);
    case 'orbit':
      return isPoint(s.center) && Array.isArray(s.angle) && s.angle.length === 2;
    case 'crane':
      return isTriple(s.base) && Array.isArray(s.height) && isPoint(s.look);
    case 'focus':
      return isTriple(s.from) && isPoint(s.look);
    default:
      return false;
  }
}

/** Keep only what can be played; a mistake in the JSON never breaks the game. */
export function parseShots(v: unknown): ShotBook {
  const out: ShotBook = {};
  if (typeof v !== 'object' || v === null) return out;
  for (const [name, shot] of Object.entries(v)) {
    const segments = (shot as { segments?: unknown })?.segments;
    if (!Array.isArray(segments)) continue;
    const good = segments.filter(isSegment);
    if (good.length !== segments.length) console.warn(`[olw] shots.json: ${name} has invalid segments`);
    if (good.length) out[name] = { segments: good };
  }
  return out;
}
