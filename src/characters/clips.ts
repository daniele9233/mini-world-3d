/**
 * Animation clips of Gioia: canonical names, optional metadata from public/models/gioia_anim.json and measurements
 * taken from the clips themselves (nominal speed of the feet, phase of the foot contacts), so that walking is in sync
 * with the ground even for clips nobody described.
 */
import { AnimationClip, AnimationMixer, LoopOnce, Vector3, type Bone, type Object3D } from 'three';

export const CLIP_NAMES = [
  'Idle',
  'IdleLook',
  'Walk',
  'WalkBack',
  'Run',
  'JumpStart',
  'JumpLoop',
  'Land',
  'TurnLeft',
  'TurnRight',
  'SitDown',
  'SitIdle',
  'StandUp',
  'Wave',
  'Interact',
  'Happy',
] as const;
export type ClipName = (typeof CLIP_NAMES)[number];

/** Loops when gioia_anim.json does not say otherwise. Turns are one-shots of 90 degrees (the root turns, see animator). */
export const LOOPING: ReadonlySet<ClipName> = new Set(['Idle', 'Walk', 'WalkBack', 'Run', 'JumpLoop', 'SitIdle']);
export const LOCOMOTION: readonly ClipName[] = ['Walk', 'Run', 'WalkBack'];

export interface ClipInfo {
  clip: AnimationClip;
  name: ClipName;
  duration: number;
  loop: boolean;
  /** Ground speed of the clip at playback rate 1 (m/s), locomotion only. */
  speed: number;
  /** Normalised times of the foot contacts. */
  left: number;
  right: number;
}

/** Nominal values used when a clip cannot be measured. */
const DEFAULT_SPEED: Partial<Record<ClipName, number>> = { Walk: 1.45, Run: 4.2, WalkBack: 1.0 };

export interface AnimMeta {
  speeds: Partial<Record<ClipName, number>>;
  /** First contact of each foot, in seconds from the start of the clip. */
  contacts: Partial<Record<ClipName, { left: number; right: number }>>;
  loops: Partial<Record<ClipName, boolean>>;
  /** JumpStart: when the feet leave the ground (s). */
  takeoff: number | null;
  /** Turns: degrees the root turns over the clip (+ left). */
  turnYaw: Partial<Record<ClipName, number>>;
}

const lower = new Map(CLIP_NAMES.map((n) => [n.toLowerCase(), n]));

/** 'walk', 'Walk', 'gioia|Walk', 'Armature|walk.001' -> 'Walk'. */
export function canonicalName(raw: string): ClipName | null {
  const base = raw.split(/[|:]/).pop()!.replace(/\.\d+$/, '').toLowerCase();
  return lower.get(base) ?? null;
}

/** Tolerant reader for gioia_anim.json: only what can be trusted is used (speeds in m/s). */
export function parseAnimMeta(v: unknown): AnimMeta {
  const meta: AnimMeta = { speeds: {}, contacts: {}, loops: {}, takeoff: null, turnYaw: {} };
  if (typeof v !== 'object' || v === null) return meta;
  const root = v as Record<string, unknown>;
  const clips = (root.clips ?? root.animations ?? root) as Record<string, unknown>;
  if (typeof clips !== 'object' || clips === null) return meta;
  for (const [k, c] of Object.entries(clips)) {
    const name = canonicalName(k);
    if (!name || typeof c !== 'object' || c === null) continue;
    const o = c as Record<string, unknown>;
    const s = o.speed ?? o.nominalSpeed ?? o.nominal_speed ?? o.velocity ?? o.groundSpeed;
    if (typeof s === 'number' && s > 0.1 && s < 12) meta.speeds[name] = s;
    if (typeof o.loop === 'boolean') meta.loops[name] = o.loop;
    const first = (v: unknown): number | null => {
      const a = Array.isArray(v) ? v[0] : null;
      return Array.isArray(a) && typeof a[0] === 'number' ? a[0] : null;
    };
    const ct = o.contacts as Record<string, unknown> | undefined;
    if (ct && typeof ct === 'object') {
      const l = first(ct.Left ?? ct.left ?? ct.L);
      const r = first(ct.Right ?? ct.right ?? ct.R);
      if (l !== null && r !== null) meta.contacts[name] = { left: l, right: r };
    }
    if (name === 'JumpStart' && typeof o.takeoff_s === 'number') meta.takeoff = o.takeoff_s;
    const yaw = (o.root_yaw as { deg?: unknown } | undefined)?.deg;
    if (Array.isArray(yaw) && typeof yaw[yaw.length - 1] === 'number') meta.turnYaw[name] = yaw[yaw.length - 1] as number;
  }
  return meta;
}

const _a = new Vector3();
const _b = new Vector3();
const _inv = new Vector3();

/**
 * Plays a locomotion clip on the skeleton and watches the feet in model space: while a foot is on the ground it moves
 * backwards at exactly the speed the clip walks at.
 */
function measure(root: Object3D, clip: AnimationClip, left: Bone, right: Bone): { speed: number; left: number; right: number } | null {
  const mixer = new AnimationMixer(root);
  const action = mixer.clipAction(clip);
  action.setLoop(LoopOnce, 1).play();
  const n = 64;
  const d = clip.duration;
  const h: number[][] = [[], []];
  const z: number[][] = [[], []];
  root.updateMatrixWorld(true);
  _inv.setFromMatrixPosition(root.matrixWorld);
  for (let i = 0; i < n; i++) {
    mixer.setTime((i / n) * d);
    root.updateMatrixWorld(true);
    [left, right].forEach((bone, k) => {
      bone.getWorldPosition(_a);
      root.worldToLocal(_b.copy(_a));
      h[k]!.push(_b.y);
      z[k]!.push(_b.z);
    });
  }
  action.stop();
  mixer.uncacheRoot(root);
  const speeds: number[] = [];
  const contact = [0, 0];
  for (let k = 0; k < 2; k++) {
    const hk = h[k]!;
    const min = Math.min(...hk);
    const low = hk.map((v) => v < min + 0.03);
    // First frame of the stance: low now, not low before.
    let first = hk.indexOf(min);
    for (let i = 0; i < n; i++) if (low[i] && !low[(i - 1 + n) % n]) first = i;
    contact[k] = first / n;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      if (low[i] && low[j]) speeds.push(-(z[k]![j]! - z[k]![i]!) / (d / n));
    }
  }
  if (speeds.length < 4) return null;
  speeds.sort((p, q) => p - q);
  const speed = Math.abs(speeds[Math.floor(speeds.length / 2)]!);
  return speed > 0.2 ? { speed, left: contact[0]!, right: contact[1]! } : null;
}

export function prepareClips(
  root: Object3D,
  clips: AnimationClip[],
  meta: AnimMeta,
  feet: { left: Bone | null; right: Bone | null },
): Partial<Record<ClipName, ClipInfo>> {
  const out: Partial<Record<ClipName, ClipInfo>> = {};
  for (const clip of clips) {
    const name = canonicalName(clip.name);
    if (!name || out[name]) continue;
    const info: ClipInfo = {
      clip,
      name,
      duration: clip.duration,
      loop: meta.loops[name] ?? LOOPING.has(name),
      speed: 0,
      left: 0,
      right: 0.5,
    };
    if (LOCOMOTION.includes(name)) {
      const m = feet.left && feet.right ? measure(root, clip, feet.left, feet.right) : null;
      info.speed = meta.speeds[name] ?? m?.speed ?? DEFAULT_SPEED[name] ?? 1.4;
      const ct = meta.contacts[name];
      if (ct) {
        info.left = (ct.left / clip.duration) % 1;
        info.right = (ct.right / clip.duration) % 1;
      } else if (m) {
        info.left = m.left;
        info.right = m.right;
      }
    }
    out[name] = info;
  }
  return out;
}
