/**
 * A very soft generative music bed: slow arpeggios on a felt-piano-like voice through a long reverb.
 * Chords change every two bars; notes are chosen from the chord with rests, so it never loops exactly.
 */
import { audio } from './engine';
import { midi, pick, rand } from './synth';

/** D major, in the low-middle register: Dmaj9, Bm7(add11), Gmaj7, A6sus2. */
const CHORDS: readonly number[][] = [
  [50, 57, 62, 64, 66, 69, 73],
  [47, 54, 59, 62, 64, 66, 69],
  [43, 50, 55, 59, 62, 66, 69],
  [45, 52, 57, 59, 64, 66, 71],
];
const BPM = 62;

export class Music {
  private next = 0;
  private step = 0;
  private bus: GainNode | null = null;
  private filter: BiquadFilterNode | null = null;
  enabled = true;

  start(): void {
    const ctx = audio.ctx;
    if (!ctx || this.bus) return;
    this.filter = ctx.createBiquadFilter();
    this.filter.type = 'lowpass';
    this.filter.frequency.value = 2200;
    this.filter.Q.value = 0.3;
    this.bus = ctx.createGain();
    this.bus.gain.value = 0;
    this.bus.connect(this.filter);
    this.filter.connect(audio.music!);
    const send = ctx.createGain();
    send.gain.value = 0.85;
    this.filter.connect(send).connect(audio.reverb!);
    this.bus.gain.setTargetAtTime(1, ctx.currentTime + 1.5, 3);
    this.next = ctx.currentTime + 1.2;
  }

  /** Night is quieter and darker. */
  update(timeOfDay: number): void {
    const ctx = audio.ctx;
    if (!ctx || !this.bus || !this.enabled) return;
    this.filter!.frequency.setTargetAtTime(2400 - 600 * Math.min(1, timeOfDay / 2), ctx.currentTime, 2);
    // Schedule a little ahead of time: the timing does not depend on the frame rate.
    const beat = 60 / BPM / 2;
    while (this.next < ctx.currentTime + 0.4) {
      this.play(this.next, this.step);
      this.next += beat * (Math.random() < 0.12 ? 1.5 : 1);
      this.step++;
    }
  }

  private play(t: number, step: number): void {
    const chord = CHORDS[Math.floor(step / 16) % CHORDS.length]!;
    const inBar = step % 16;
    if (inBar === 0) {
      this.note(t, chord[0]!, 0.07, 6);
      this.note(t + 0.02, chord[1]! + 12, 0.035, 5);
      return;
    }
    if (Math.random() < 0.42) return;
    const upper = chord.slice(2);
    const n = pick(upper) + (Math.random() < 0.18 ? 12 : 0);
    this.note(t + rand(0, 0.025), n, rand(0.022, 0.045), rand(2.5, 4.5));
  }

  /** Felt piano: soft attack, partials that die at different rates, a hint of hammer noise. */
  private note(t: number, n: number, level: number, length: number): void {
    const ctx = audio.ctx!;
    const f = midi(n);
    const out = ctx.createGain();
    out.gain.value = 1;
    out.connect(this.bus!);
    for (const [ratio, a, d, det] of [[1, 1, 1, 0], [2, 0.42, 0.55, 2], [3, 0.16, 0.32, -3], [4.01, 0.07, 0.2, 4]] as const) {
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.type = 'sine';
      o.frequency.value = f * ratio;
      o.detune.value = det + rand(-2, 2);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(level * a, t + 0.012);
      g.gain.exponentialRampToValueAtTime(level * a * 0.35, t + 0.25 * d);
      g.gain.exponentialRampToValueAtTime(0.0001, t + length * d);
      o.connect(g).connect(out);
      o.start(t);
      o.stop(t + length * d + 0.05);
      audio.voices++;
      o.onended = () => {
        audio.voices--;
        o.disconnect();
        g.disconnect();
      };
    }
  }
}
