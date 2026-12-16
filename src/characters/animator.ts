/**
 * Animation state machine of Gioia.
 *
 * Locomotion is a blend space driven by the real ground speed: idle -> walk -> run share one normalised phase (left foot
 * contact = 0), which advances at speed / stride, so the feet do not slide at any speed. One-shot actions (jump, land,
 * wave, sit...) fade over it, full body or upper body only. Clips that do not exist are replaced by something
 * reasonable (the approved fallback model only has idle, walk and run).
 */
import {
  AnimationClip,
  AnimationMixer,
  LoopOnce,
  LoopRepeat,
  type AnimationAction,
  type Object3D,
} from 'three';
import type { ClipInfo, ClipName } from './clips';

export interface Motion {
  /** Ground speed actually covered (m/s). */
  speed: number;
  backpedal: boolean;
  grounded: boolean;
  airTime: number;
  jumped: boolean;
  /** Impact speed of a landing this frame (0 if none). */
  landed: number;
  /** Body turn rate, rad/s, positive to the left. */
  turnRate: number;
}

export type AnimEvent =
  | { type: 'step'; foot: 0 | 1; strength: number }
  | { type: 'land'; strength: number }
  | { type: 'shot'; name: ClipName; phase: 'start' | 'end' };

const UPPER = /(Spine1|Spine2|Neck|Head|Shoulder|Arm|ForeArm|Hand)/;

const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const towards = (v: number, target: number, rate: number, dt: number) => v + (target - v) * (1 - Math.exp(-rate * dt));
const wrap = (x: number) => x - Math.floor(x);

interface Shot {
  name: ClipName;
  action: AnimationAction;
  /** Current and wanted weight. */
  w: number;
  upper: boolean;
  fadeIn: number;
  fadeOut: number;
  /** Loops until stopped. */
  hold: boolean;
  stopping: boolean;
  done: (() => void) | null;
}

export class Animator {
  readonly mixer: AnimationMixer;
  readonly events: AnimEvent[] = [];
  private readonly actions: Partial<Record<ClipName, AnimationAction>> = {};
  private readonly uppers: Partial<Record<ClipName, AnimationAction>> = {};
  /** Locomotion phase in cycles; 0 = left foot down. */
  phase = 0;
  private runB = 0;
  private moveW = 0;
  private backW = 0;
  private turnW = 0;
  private airW = 0;
  private shots: Shot[] = [];
  private idleFor = 0;
  private nextIdleLook = 9;
  /** 0..1 weight of the procedural air pose (only without jump clips). */
  airPose = 0;
  /** True while a one-shot wants the legs: locomotion input is ignored. */
  busy = false;
  sitting: 'no' | 'down' | 'yes' | 'up' = 'no';

  constructor(
    root: Object3D,
    readonly clips: Partial<Record<ClipName, ClipInfo>>,
    /** JumpStart take-off time (s). */
    private readonly takeoff = 0.2,
  ) {
    this.mixer = new AnimationMixer(root);
    for (const info of Object.values(clips)) {
      if (!info) continue;
      const a = this.mixer.clipAction(info.clip);
      a.setLoop(info.loop ? LoopRepeat : LoopOnce, Infinity);
      a.clampWhenFinished = !info.loop;
      a.enabled = true;
      a.setEffectiveWeight(0);
      a.play();
      this.actions[info.name] = a;
    }
    for (const name of ['Wave', 'Interact', 'Happy'] as const) {
      const info = clips[name];
      if (!info) continue;
      const tracks = info.clip.tracks.filter((t) => UPPER.test(t.name.split('.')[0] ?? ''));
      if (!tracks.length) continue;
      const a = this.mixer.clipAction(new AnimationClip(`${name}.upper`, info.clip.duration, tracks));
      a.setLoop(LoopOnce, 1);
      a.clampWhenFinished = true;
      a.setEffectiveWeight(0);
      this.uppers[name] = a;
    }
    for (const n of ['Walk', 'Run', 'WalkBack', 'Idle'] as const) {
      const a = this.actions[n];
      if (a && n !== 'Idle') a.timeScale = 0;
    }
  }

  has(name: ClipName): boolean {
    return !!this.actions[name];
  }

  get clipNames(): string[] {
    return Object.keys(this.actions);
  }

  /** Current one-shot, if any. */
  get playing(): ClipName | null {
    for (let i = this.shots.length - 1; i >= 0; i--) if (!this.shots[i]!.stopping) return this.shots[i]!.name;
    return null;
  }

  /**
   * Play a one-shot. `upper`: only arms, head and chest (she can keep walking). Returns false if the clip is missing.
   */
  play(name: ClipName, opts: { upper?: boolean; fadeIn?: number; fadeOut?: number; hold?: boolean; done?: () => void } = {}): boolean {
    const full = this.actions[name];
    const upper = opts.upper ? this.uppers[name] : undefined;
    const action = upper ?? full;
    if (!action) return false;
    for (const s of this.shots) if (!s.stopping && s.name !== name) s.stopping = true;
    action.reset();
    action.setEffectiveWeight(0);
    action.play();
    this.shots.push({
      name,
      action,
      w: 0,
      upper: !!upper,
      fadeIn: opts.fadeIn ?? 0.25,
      fadeOut: opts.fadeOut ?? 0.35,
      hold: !!opts.hold,
      stopping: false,
      done: opts.done ?? null,
    });
    this.events.push({ type: 'shot', name, phase: 'start' });
    return true;
  }

  stop(name?: ClipName): void {
    for (const s of this.shots) if (!name || s.name === name) s.stopping = true;
  }

  get canSit(): boolean {
    return !!this.actions.SitDown && !!this.actions.SitIdle;
  }

  /** SitDown then SitIdle. The root must already be where the seat wants it. */
  sit(done: (() => void) | null = null): boolean {
    if (this.sitting !== 'no' || !this.canSit) return false;
    this.sitting = 'down';
    this.play('SitDown', {
      fadeIn: 0.25,
      fadeOut: 0.2,
      done: () => {
        this.sitting = 'yes';
        this.play('SitIdle', { hold: true, fadeIn: 0.2 });
        done?.();
      },
    });
    return true;
  }

  /** StandUp, back to idle. */
  stand(done: (() => void) | null = null): boolean {
    if (this.sitting !== 'yes') return false;
    this.sitting = 'up';
    const finish = () => {
      this.sitting = 'no';
      done?.();
    };
    if (!this.play('StandUp', { fadeIn: 0.2, fadeOut: 0.35, done: finish })) {
      this.stop();
      finish();
    }
    return true;
  }

  /** Back to standing at once (teleports). */
  cancelSit(): void {
    if (this.sitting === 'no') return;
    for (const s of this.shots) if (s.name === 'SitDown' || s.name === 'SitIdle' || s.name === 'StandUp') s.stopping = true;
    this.sitting = 'no';
  }

  /** 0 standing .. 1 hips on the seat: how much of the seat height correction applies now. */
  get seatBlend(): number {
    for (let i = this.shots.length - 1; i >= 0; i--) {
      const s = this.shots[i]!;
      if (s.stopping && s.name !== 'SitDown') continue;
      const t = s.action.time / Math.max(1e-3, s.action.getClip().duration);
      if (s.name === 'SitDown') return smooth(0.1, 0.9, t);
      if (s.name === 'SitIdle') return 1;
      if (s.name === 'StandUp') return 1 - smooth(0.1, 0.8, t);
    }
    return 0;
  }

  /** The 90 degree stepping turn: the controller turns the root, this plays the legs. */
  turn(sign: number): void {
    this.play(sign > 0 ? 'TurnLeft' : 'TurnRight', { fadeIn: 0.08, fadeOut: 0.18 });
  }

  get hasTurns(): boolean {
    return !!this.actions.TurnLeft && !!this.actions.TurnRight;
  }

  update(dt: number, m: Motion): void {
    const c = this.clips;
    const walk = c.Walk;
    const run = c.Run;
    const back = c.WalkBack ?? walk;

    // ---- one-shots
    let full = 0;
    let upper = 0;
    this.busy = this.sitting !== 'no';
    for (let i = this.shots.length - 1; i >= 0; i--) {
      const s = this.shots[i]!;
      const d = s.action.getClip().duration;
      const ending = !s.hold && s.action.time >= d - s.fadeOut - 1e-3;
      if ((ending || s.stopping) && !s.stopping) {
        s.stopping = true;
        const cb = s.done;
        s.done = null;
        this.events.push({ type: 'shot', name: s.name, phase: 'end' });
        cb?.();
      }
      s.w = s.stopping
        ? Math.max(0, s.w - dt / Math.max(0.05, s.fadeOut))
        : Math.min(1, s.w + dt / Math.max(0.05, s.fadeIn));
      if (s.stopping && s.w <= 0) {
        s.action.setEffectiveWeight(0);
        s.action.stop();
        this.shots.splice(i, 1);
        continue;
      }
      if (s.upper) upper = Math.max(upper, s.w);
      else {
        full = Math.max(full, s.w);
        if (!s.stopping) this.busy = true;
      }
    }

    // ---- air
    const loop = this.actions.JumpLoop;
    const inAir = !m.grounded && (m.airTime > 0.12 || m.jumped);
    if (m.jumped && this.actions.JumpStart) {
      // The capsule leaves at once: start the clip just before its take-off frame.
      this.play('JumpStart', { fadeIn: 0.05, fadeOut: 0.15 });
      const a = this.actions.JumpStart;
      a.time = Math.max(0, this.takeoff - 0.05);
    }
    this.airW = towards(this.airW, inAir ? 1 : 0, inAir ? 9 : 14, dt);
    if (m.landed > 0) {
      this.events.push({ type: 'land', strength: Math.min(1, m.landed / 9) });
      if (m.landed > 3.5 && this.actions.Land) this.play('Land', { fadeIn: 0.05, fadeOut: 0.3 });
    }
    this.airPose = loop ? 0 : this.airW;

    // ---- locomotion blend space
    const speed = m.speed;
    const vw = walk?.speed ?? 1.45;
    const vr = run?.speed ?? 4.2;
    this.moveW = towards(this.moveW, smooth(0.05, 0.45, speed), 14, dt);
    this.runB = towards(this.runB, run ? smooth(vw * 1.12, vr * 0.92, speed) : 0, 9, dt);
    this.backW = towards(this.backW, m.backpedal ? 1 : 0, 10, dt);
    // Without turn clips, turning on the spot is a few small steps of the walk.
    const turning = !this.hasTurns && speed < 0.35 && m.grounded ? smooth(1.2, 3.2, Math.abs(m.turnRate)) : 0;
    this.turnW = towards(this.turnW, turning, 10, dt);

    // Phase: cycles per second = speed / stride of the blended clips.
    const strideW = walk ? walk.speed * walk.duration : 1.2;
    const strideR = run ? run.speed * run.duration : 2.8;
    const stride = strideW + (strideR - strideW) * this.runB;
    let rate = speed / stride;
    rate = Math.max(rate, this.turnW * Math.abs(m.turnRate) * 0.16);
    const prev = this.phase;
    this.phase += (m.backpedal ? -1 : 1) * rate * dt;
    if (m.grounded && this.moveW + this.turnW * 0.5 > 0.3 && full < 0.5) this.emitSteps(prev, this.phase, speed);

    // ---- weights
    const loco = (1 - full) * (1 - (loop ? this.airW : 0));
    const moving = Math.max(this.moveW, this.turnW * 0.45);
    const idleW = loco * (1 - moving);
    const runW = loco * moving * this.runB;
    const walkW = loco * moving * (1 - this.runB);
    this.set('Idle', idleW + (this.actions.Idle ? 0 : 0));
    if (back !== walk && this.actions.WalkBack) {
      this.set('Walk', walkW * (1 - this.backW));
      this.set('WalkBack', walkW * this.backW);
    } else this.set('Walk', walkW);
    this.set('Run', runW);
    if (loop) this.set('JumpLoop', (1 - full) * this.airW);
    this.syncPhase('Walk', walk);
    this.syncPhase('Run', run);
    if (back !== walk) this.syncPhase('WalkBack', c.WalkBack);

    for (const s of this.shots) s.action.setEffectiveWeight(s.upper ? (s.w >= 0.999 ? 40 : s.w / (1 - s.w)) : s.w);
    void upper;

    // ---- idle variety
    const idle = speed < 0.1 && m.grounded && !this.busy && this.shots.length === 0;
    this.idleFor = idle ? this.idleFor + dt : 0;
    if (this.idleFor > this.nextIdleLook && this.actions.IdleLook) {
      this.play('IdleLook', { fadeIn: 0.5, fadeOut: 0.6 });
      this.idleFor = 0;
      this.nextIdleLook = 10 + Math.random() * 8;
    }

    this.mixer.update(dt);
  }

  /**
   * Take over from another Gioia (outfit change): the same step, blends and idle clock. One-shots are not copied: the
   * change waits until none is playing and she is not seated.
   */
  copyFrom(o: Animator): void {
    this.phase = o.phase;
    this.runB = o.runB;
    this.moveW = o.moveW;
    this.backW = o.backW;
    this.turnW = o.turnW;
    this.airW = o.airW;
    this.airPose = o.airPose;
    this.idleFor = o.idleFor;
    this.nextIdleLook = o.nextIdleLook;
    for (const n of ['Idle', 'JumpLoop'] as const) {
      const a = this.actions[n];
      const b = o.actions[n];
      if (a && b) a.time = b.time % a.getClip().duration;
    }
  }

  private set(name: ClipName, w: number): void {
    this.actions[name]?.setEffectiveWeight(w);
  }

  private syncPhase(name: ClipName, info: ClipInfo | undefined): void {
    const a = this.actions[name];
    if (!a || !info) return;
    a.time = wrap(this.phase + info.left) * info.duration;
  }

  private emitSteps(from: number, to: number, speed: number): void {
    const walk = this.clips.Walk;
    // Contacts at phase 0 (left) and at the right foot's phase relative to the left one.
    const right = walk ? wrap(walk.right - walk.left) : 0.5;
    const lo = Math.min(from, to);
    const hi = Math.max(from, to);
    const strength = Math.min(1, 0.35 + speed / 5);
    for (const [foot, off] of [
      [0, 0],
      [1, right],
    ] as const) {
      const k = Math.ceil(lo - off);
      if (k + off <= hi && k + off > lo) this.events.push({ type: 'step', foot, strength });
    }
  }

  dispose(): void {
    this.mixer.stopAllAction();
    this.mixer.uncacheRoot(this.mixer.getRoot());
  }
}
