/** Plays shots with GSAP. The timeline is paused and driven by game time, so it also works in accelerated tests. */
import { gsap } from 'gsap';
import { Vector3 } from 'three';
import { fetchJson } from '../components/assets';
import { Pose } from './pose';
import { SegmentPlayer, parseShots, type ShotBook } from './shots';

export const SHOTS_URL = '/story/shots.json';

export class Cinematic {
  readonly pose = new Pose();
  shots: ShotBook = {};
  /** Set when a segment starts: how long the rig should blend into it (0 = cut). */
  pendingBlend: number | null = null;
  private timeline: gsap.core.Timeline | null = null;
  private players: SegmentPlayer[] = [];
  private current = -1;
  private readonly state = { t: 0 };
  private name = '';
  private looping = false;
  private readonly mote = new Vector3();

  async load(): Promise<void> {
    this.shots = parseShots(await fetchJson(SHOTS_URL));
  }

  has(name: string): boolean {
    return name in this.shots;
  }

  get playing(): string {
    return this.name;
  }

  get done(): boolean {
    return !this.timeline || this.timeline.progress() >= 1;
  }

  get duration(): number {
    return this.timeline?.duration() ?? 0;
  }

  get time(): number {
    return this.timeline?.time() ?? 0;
  }

  play(name: string, mote: Vector3 | null = null, loop = false): boolean {
    const shot = this.shots[name];
    this.stop();
    if (!shot) return false;
    this.name = name;
    this.looping = loop;
    if (mote) this.mote.copy(mote);
    this.players = shot.segments.map((s) => new SegmentPlayer(s, mote ? this.mote : null));
    const tl = gsap.timeline({ paused: true });
    shot.segments.forEach((s, i) => {
      tl.fromTo(
        this.state,
        { t: 0 },
        {
          t: 1,
          duration: s.duration,
          ease: s.ease ?? 'sine.inOut',
          immediateRender: false,
          onStart: () => this.enter(i),
        },
      );
    });
    this.timeline = tl;
    this.enter(0);
    return true;
  }

  private enter(i: number): void {
    if (this.current === i) return;
    this.current = i;
    this.state.t = 0;
    this.pendingBlend = this.players[i]?.seg.blend ?? (i === 0 ? 1.4 : 0);
    this.players[i]?.evaluate(0, this.pose);
  }

  stop(): void {
    this.timeline?.kill();
    this.timeline = null;
    this.players = [];
    this.current = -1;
    this.name = '';
    this.pendingBlend = null;
  }

  update(dt: number): Pose {
    const tl = this.timeline;
    if (!tl) return this.pose;
    let t = tl.time() + dt;
    if (this.looping && t >= tl.duration()) {
      t = 0;
      this.current = -1;
      tl.time(0, true);
      this.enter(0);
    }
    tl.time(t);
    this.players[this.current]?.evaluate(this.state.t, this.pose);
    return this.pose;
  }
}
