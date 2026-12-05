/** Footsteps on each surface, landings and jumps, user interface chimes. */
import type { Surface } from '../physics/surfaces';
import { audio } from './engine';
import { midi, rand } from './synth';

interface StepVoice {
  /** Noise band. */
  freq: number;
  q: number;
  type: BiquadFilterType;
  decay: number;
  level: number;
  /** Low knock of the heel. */
  thump: number;
  thumpLevel: number;
}

const STEPS: Record<Surface, StepVoice> = {
  stone: { freq: 2300, q: 0.9, type: 'bandpass', decay: 0.07, level: 0.32, thump: 120, thumpLevel: 0.25 },
  grass: { freq: 3800, q: 0.5, type: 'highpass', decay: 0.16, level: 0.14, thump: 90, thumpLevel: 0.08 },
  sand: { freq: 1100, q: 0.7, type: 'bandpass', decay: 0.14, level: 0.22, thump: 80, thumpLevel: 0.1 },
  wood: { freq: 900, q: 2.5, type: 'bandpass', decay: 0.09, level: 0.2, thump: 190, thumpLevel: 0.35 },
  water: { freq: 1400, q: 0.6, type: 'bandpass', decay: 0.22, level: 0.3, thump: 70, thumpLevel: 0.05 },
};

function burst(out: AudioNode, t: number, v: StepVoice, gain: number): void {
  const ctx = audio.ctx!;
  const src = ctx.createBufferSource();
  src.buffer = audio.white!;
  src.playbackRate.value = rand(0.8, 1.2);
  const f = ctx.createBiquadFilter();
  f.type = v.type;
  f.frequency.value = v.freq * rand(0.85, 1.15);
  f.Q.value = v.q;
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(v.level * gain, t + 0.006);
  g.gain.exponentialRampToValueAtTime(0.0001, t + v.decay * rand(0.8, 1.2));
  src.connect(f).connect(g).connect(out);
  src.start(t, Math.random() * 2, v.decay + 0.1);
  done(src);
  if (v.thumpLevel > 0) {
    const o = ctx.createOscillator();
    const og = ctx.createGain();
    o.frequency.setValueAtTime(v.thump * rand(0.9, 1.1), t);
    o.frequency.exponentialRampToValueAtTime(v.thump * 0.6, t + 0.08);
    og.gain.setValueAtTime(0.0001, t);
    og.gain.exponentialRampToValueAtTime(v.thumpLevel * gain, t + 0.005);
    og.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
    o.connect(og).connect(out);
    o.start(t);
    o.stop(t + 0.12);
    done(o);
  }
}

function done(n: AudioScheduledSourceNode): void {
  audio.voices++;
  n.onended = () => {
    audio.voices--;
    n.disconnect();
  };
}

export function footstep(surface: Surface, strength: number, foot: 0 | 1): void {
  if (!audio.ctx || !audio.sfx) return;
  const ctx = audio.ctx;
  const pan = ctx.createStereoPanner();
  pan.pan.value = foot === 0 ? -0.08 : 0.08;
  pan.connect(audio.sfx);
  const t = ctx.currentTime + 0.005;
  const v = STEPS[surface];
  burst(pan, t, v, 0.35 + strength * 0.65);
  // Heel then toe on hard ground.
  if (surface === 'stone' || surface === 'wood') burst(pan, t + rand(0.035, 0.05), v, (0.35 + strength * 0.65) * 0.45);
  if (surface === 'water') burst(pan, t + 0.06, STEPS.sand, 0.3);
}

export function landing(surface: Surface, strength: number): void {
  if (!audio.ctx || !audio.sfx) return;
  const t = audio.ctx.currentTime + 0.003;
  const v = STEPS[surface];
  burst(audio.sfx, t, { ...v, decay: v.decay * 1.6, thumpLevel: v.thumpLevel * 1.8 + 0.12 }, 0.5 + strength * 0.7);
  burst(audio.sfx, t + 0.03, v, 0.4 + strength * 0.4);
}

export function jumpSound(surface: Surface): void {
  if (!audio.ctx || !audio.sfx) return;
  burst(audio.sfx, audio.ctx.currentTime + 0.003, STEPS[surface], 0.45);
}

/** Soft bell: a few partials with their own decays, through the reverb. */
function bell(t: number, note: number, level: number, length = 2.4): void {
  const ctx = audio.ctx!;
  const f = midi(note);
  for (const [ratio, a, d] of [[1, 1, 1], [2.01, 0.35, 0.55], [3.0, 0.12, 0.35], [4.2, 0.06, 0.22]] as const) {
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    o.frequency.value = f * ratio;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(level * a, t + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, t + length * d);
    o.connect(g);
    g.connect(audio.ui!);
    g.connect(audio.reverb!);
    o.start(t);
    o.stop(t + length * d + 0.05);
    done(o);
  }
}

export function chime(kind: 'open' | 'close' | 'select' | 'memory' | 'unlock'): void {
  if (!audio.ctx || !audio.ui) return;
  const t = audio.ctx.currentTime + 0.01;
  switch (kind) {
    case 'select':
      bell(t, 81, 0.05, 1.4);
      break;
    case 'open':
      bell(t, 76, 0.05);
      bell(t + 0.12, 83, 0.04);
      break;
    case 'close':
      bell(t, 83, 0.035, 1.6);
      bell(t + 0.1, 76, 0.03, 1.8);
      break;
    case 'memory':
      [74, 78, 81, 86].forEach((n, i) => bell(t + i * 0.09, n, 0.035, 3));
      break;
    case 'unlock':
      [81, 86, 90].forEach((n, i) => bell(t + i * 0.14, n, 0.03, 3.2));
      break;
  }
}
