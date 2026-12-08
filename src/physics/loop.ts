/**
 * The game loop: frame systems in a fixed order, with the fixed-step simulation in the middle.
 *
 * `engine.update(dt)` is called once per rendered frame; tests call `engine.advance(seconds)` to run the same code
 * faster than real time. Simulation steps are always FIXED_DT long, so both give the same result.
 */
import { game } from '../store/game';
import { runtime } from '../store/runtime';
import { FIXED_DT, MAX_FRAME_DT } from './config';

/** Order of the frame systems. */
export const ORDER = {
  input: 0,
  director: 10,
  simulation: 20,
  player: 30,
  vehicle: 35,
  character: 40,
  camera: 50,
  world: 60,
  audio: 70,
} as const;

/** dt = game seconds (0 while paused), real = wall seconds. */
export type FrameSystem = (dt: number, real: number) => void;
export type FixedSystem = (dt: number) => void;

interface Entry<F> {
  order: number;
  fn: F;
}

function insert<F>(list: Entry<F>[], order: number, fn: F): () => void {
  const entry = { order, fn };
  let i = list.length;
  while (i > 0 && list[i - 1]!.order > order) i--;
  list.splice(i, 0, entry);
  return () => {
    const k = list.indexOf(entry);
    if (k >= 0) list.splice(k, 1);
  };
}

class Engine {
  private readonly frames: Entry<FrameSystem>[] = [];
  private readonly fixeds: Entry<FixedSystem>[] = [];
  private accumulator = 0;
  /** Interpolation factor between the last two simulation steps. */
  alpha = 0;
  /** Simulation steps since the start. */
  steps = 0;

  onFrame(order: number, fn: FrameSystem): () => void {
    return insert(this.frames, order, fn);
  }

  onFixed(order: number, fn: FixedSystem): () => void {
    return insert(this.fixeds, order, fn);
  }

  update(real: number): void {
    const phase = game().phase;
    const dt = phase === 'pause' || phase === 'loading' ? 0 : Math.min(Math.max(real, 0), MAX_FRAME_DT);
    runtime.dt = dt;
    runtime.time += dt;
    let i = 0;
    const list = this.frames;
    for (; i < list.length && list[i]!.order < ORDER.simulation; i++) list[i]!.fn(dt, real);
    this.accumulator += dt;
    while (this.accumulator >= FIXED_DT) {
      this.accumulator -= FIXED_DT;
      this.steps++;
      for (let k = 0; k < this.fixeds.length; k++) this.fixeds[k]!.fn(FIXED_DT);
    }
    this.alpha = this.accumulator / FIXED_DT;
    for (; i < list.length; i++) list[i]!.fn(dt, real);
  }

  /** Run the game for some seconds without waiting for them. */
  advance(seconds: number, dt = 1 / 60): void {
    const n = Math.max(1, Math.round(seconds / dt));
    for (let i = 0; i < n; i++) this.update(dt);
  }
}

export const engine = new Engine();
