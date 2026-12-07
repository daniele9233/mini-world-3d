/**
 * Places that sound: wind over the whole planet, swifts at golden hour, crickets at night, the fountain and the café
 * as positioned sources.
 */
import { Vector3 } from 'three';
import { audio } from './engine';
import { pick, rand } from './synth';

const cap = <T extends AudioNode>(n: T | null): T => n as T;

/** Loop of a noise buffer through a chain; returns the output gain. */
function noiseLoop(buf: AudioBuffer, ...chain: AudioNode[]): { src: AudioBufferSourceNode; out: GainNode } {
  const ctx = audio.ctx!;
  const src = ctx.createBufferSource();
  src.buffer = buf;
  src.loop = true;
  src.loopStart = 0;
  src.playbackRate.value = rand(0.92, 1.08);
  let node: AudioNode = src;
  for (const n of chain) node = node.connect(n);
  const out = ctx.createGain();
  node.connect(out);
  src.start(ctx.currentTime, Math.random() * buf.duration);
  return { src, out };
}

export class Ambience {
  private wind: GainNode | null = null;
  private windFilter: BiquadFilterNode | null = null;
  private birds: GainNode | null = null;
  private crickets: GainNode | null = null;
  private fountain: GainNode | null = null;
  private cafe: GainNode | null = null;
  private waves: GainNode | null = null;
  private wavesFilter: BiquadFilterNode | null = null;
  private nextSwift = 2;
  private nextSong = 4;
  private nextClink = 2;
  private nextVoice = 0;
  private nextDrop = 0;
  private t = 0;
  private last = -1;
  private dayK = 1;
  private nightK = 0;
  private cafePos = new Vector3();
  private fountainPanner: PannerNode | null = null;
  private cafePanner: PannerNode | null = null;
  private readonly voices: { f1: BiquadFilterNode; f2: BiquadFilterNode; g: GainNode }[] = [];

  start(fountainAt: Vector3, cafeAt: Vector3): void {
    const ctx = audio.ctx;
    if (!ctx || this.wind) return;
    this.cafePos.copy(cafeAt);
    // Wind: pink noise, a slow low-pass sweep and a gentle band of air.
    this.windFilter = ctx.createBiquadFilter();
    this.windFilter.type = 'lowpass';
    this.windFilter.frequency.value = 420;
    this.windFilter.Q.value = 0.4;
    const w = noiseLoop(audio.pink!, this.windFilter);
    this.wind = w.out;
    this.wind.gain.value = 0.0;
    this.wind.connect(audio.ambience!);

    this.birds = ctx.createGain();
    this.birds.connect(audio.ambience!);
    this.birds.connect(audio.reverb!);
    this.crickets = ctx.createGain();
    this.crickets.gain.value = 0;
    this.crickets.connect(audio.ambience!);

    // Fountain: two bands of water noise and droplets, at the fountain.
    this.fountainPanner = audio.panner(fountainAt, 2.2, 1.25);
    this.fountain = ctx.createGain();
    this.fountain.gain.value = 0.55;
    this.fountain.connect(cap(this.fountainPanner)).connect(audio.ambience!);
    const hp = ctx.createBiquadFilter();
    hp.type = 'highpass';
    hp.frequency.value = 500;
    const bp = ctx.createBiquadFilter();
    bp.type = 'bandpass';
    bp.frequency.value = 1500;
    bp.Q.value = 0.6;
    const water = noiseLoop(audio.white!, hp, bp);
    water.out.gain.value = 0.22;
    water.out.connect(this.fountain);
    const lp = ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 380;
    const rumble = noiseLoop(audio.brown!, lp);
    rumble.out.gain.value = 0.3;
    rumble.out.connect(this.fountain);

    // Café: murmur of a few voices (formant-filtered noise), clinks of cups.
    this.cafePanner = audio.panner(cafeAt, 2.5, 1.2);
    this.cafe = ctx.createGain();
    this.cafe.gain.value = 0.5;
    this.cafe.connect(cap(this.cafePanner)).connect(audio.ambience!);
    this.cafe.connect(audio.reverb!);
    for (let i = 0; i < 4; i++) {
      const f1 = ctx.createBiquadFilter();
      f1.type = 'bandpass';
      f1.Q.value = 6;
      const f2 = ctx.createBiquadFilter();
      f2.type = 'bandpass';
      f2.Q.value = 8;
      const g = ctx.createGain();
      g.gain.value = 0;
      const v = noiseLoop(audio.white!, f1);
      const v2 = noiseLoop(audio.white!, f2);
      v.out.gain.value = 0.9;
      v2.out.gain.value = 0.5;
      v.out.connect(g);
      v2.out.connect(g);
      const lp2 = ctx.createBiquadFilter();
      lp2.type = 'lowpass';
      lp2.frequency.value = 2600;
      g.connect(lp2).connect(this.cafe);
      this.voices.push({ f1, f2, g });
    }

    // Atlantic surf & gentle Corralejo shoreline lapping (silent in the Piazza, fades in on Corralejo).
    this.wavesFilter = ctx.createBiquadFilter();
    this.wavesFilter.type = 'lowpass';
    this.wavesFilter.frequency.value = 360;
    this.wavesFilter.Q.value = 0.5;
    const surf = noiseLoop(audio.brown!, this.wavesFilter);
    const foamLp = ctx.createBiquadFilter();
    foamLp.type = 'bandpass';
    foamLp.frequency.value = 1150;
    foamLp.Q.value = 0.7;
    const foam = noiseLoop(audio.pink!, foamLp);
    this.waves = ctx.createGain();
    this.waves.gain.value = 0;
    surf.out.gain.value = 0.48;
    foam.out.gain.value = 0.09;
    surf.out.connect(this.waves);
    foam.out.connect(this.waves);
    this.waves.connect(audio.ambience!);
  }

  /** day = 1 at golden hour, night = 1 at night; altitude in metres of the ears; optional Corralejo weights. */
  update(paused: boolean, timeOfDay: number, altitude: number, corr?: { corralejo: number; dunes: number; coast: number }): void {
    const ctx = audio.ctx;
    if (!ctx || !this.wind) return;
    const now = ctx.currentTime;
    // Sound lives in audio time: accelerated tests must not schedule hours of birds in one second.
    const dt = paused || this.last < 0 ? 0 : Math.min(0.1, Math.max(0, now - this.last));
    this.last = now;
    this.t += dt;
    this.dayK = Math.max(0, 1 - timeOfDay * 1.25);
    this.nightK = Math.min(1, Math.max(0, (timeOfDay - 1.1) / 0.8));
    const high = Math.min(1, Math.max(0, (altitude - 8) / 120));
    const cK = corr?.corralejo ?? 0;
    const dK = corr?.dunes ?? 0;
    const sK = corr?.coast ?? 0;
    const piazzaK = 1 - cK;
    // Wind breathes; louder and brighter high above or across the Corralejo dunes (trade winds / alisei).
    const gust = 0.5 + 0.5 * Math.sin(this.t * 0.13) * Math.sin(this.t * 0.071 + 1);
    this.wind.gain.setTargetAtTime(0.05 + 0.05 * gust + 0.2 * high + 0.14 * dK * (0.6 + 0.4 * gust), now, 0.5);
    this.windFilter!.frequency.setTargetAtTime(300 + 380 * gust + 900 * high + 320 * dK, now, 0.6);
    const ground = 1 - high;
    // Slow breathing Atlantic wave swells along Corralejo dunes & Av. Maritima seafront.
    if (this.waves && this.wavesFilter) {
      const swell = 0.5 + 0.5 * Math.sin(this.t * 0.72 + Math.sin(this.t * 0.21) * 0.8);
      this.waves.gain.setTargetAtTime(sK * ground * (0.14 + 0.20 * swell), now, 0.45);
      this.wavesFilter.frequency.setTargetAtTime(220 + 440 * swell, now, 0.45);
    }
    this.birds!.gain.setTargetAtTime(0.85 * this.dayK * ground * (0.35 + 0.65 * piazzaK), now, 1);
    this.crickets!.gain.setTargetAtTime(0.5 * this.nightK * ground * (0.4 + 0.6 * piazzaK), now, 1);
    this.fountain!.gain.setTargetAtTime(0.55 * ground * piazzaK, now, 0.5);
    this.cafe!.gain.setTargetAtTime(0.5 * ground * (1 - 0.6 * this.nightK) * (0.35 + 0.65 * piazzaK), now, 1);

    if (ground > 0.05) {
      this.nextSwift -= dt;
      if (this.nextSwift < 0 && this.dayK > 0.05) {
        this.swifts();
        this.nextSwift = rand(4, 11);
      }
      this.nextSong -= dt;
      if (this.nextSong < 0 && this.dayK > 0.2) {
        this.song();
        this.nextSong = rand(6, 15);
      }
      this.nextClink -= dt;
      if (this.nextClink < 0) {
        this.clink();
        this.nextClink = rand(1.6, 6.5) * (1 + this.nightK);
      }
      this.nextDrop -= dt;
      if (this.nextDrop < 0) {
        this.drop();
        this.nextDrop = rand(0.05, 0.28);
      }
      if (this.nightK > 0.05) this.crick(now);
    }
    this.nextVoice -= dt;
    if (this.nextVoice < 0) {
      this.speak(now);
      this.nextVoice = rand(0.09, 0.2);
    }
  }

  /** A few swifts screaming past, high and quick. */
  private swifts(): void {
    const ctx = audio.ctx!;
    const n = Math.floor(rand(2, 6));
    const pan = ctx.createStereoPanner();
    pan.pan.value = rand(-0.9, 0.9);
    pan.connect(this.birds!);
    let t = ctx.currentTime + 0.05;
    for (let i = 0; i < n; i++) {
      const o = ctx.createOscillator();
      const m = ctx.createOscillator();
      const mg = ctx.createGain();
      const g = ctx.createGain();
      const f = rand(5200, 7600);
      o.frequency.setValueAtTime(f, t);
      o.frequency.exponentialRampToValueAtTime(f * rand(0.72, 0.86), t + 0.12);
      m.frequency.value = rand(60, 110);
      mg.gain.value = f * 0.05;
      m.connect(mg).connect(o.frequency);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(0.012 * rand(0.5, 1), t + 0.015);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.14);
      o.connect(g).connect(pan);
      o.start(t);
      m.start(t);
      o.stop(t + 0.16);
      m.stop(t + 0.16);
      this.count(o, 0.2);
      t += rand(0.06, 0.2);
    }
  }

  /** A blackbird-like phrase far away. */
  private song(): void {
    const ctx = audio.ctx!;
    const pan = ctx.createStereoPanner();
    pan.pan.value = rand(-0.8, 0.8);
    pan.connect(this.birds!);
    let t = ctx.currentTime + 0.05;
    const base = rand(1900, 2600);
    const notes = Math.floor(rand(3, 7));
    for (let i = 0; i < notes; i++) {
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      const f = base * pick([1, 1.12, 1.26, 1.5, 0.89]);
      const d = rand(0.07, 0.2);
      o.frequency.setValueAtTime(f, t);
      o.frequency.linearRampToValueAtTime(f * rand(0.9, 1.15), t + d);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(0.006, t + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      o.connect(g).connect(pan);
      o.start(t);
      o.stop(t + d + 0.02);
      this.count(o, d);
      t += d + rand(0.03, 0.12);
    }
  }

  private crickAt = 0;
  /** Crickets: groups of three pulses of a high tone, a few individuals. */
  private crick(now: number): void {
    if (now < this.crickAt) return;
    const ctx = audio.ctx!;
    this.crickAt = now + rand(0.35, 0.8);
    const pan = ctx.createStereoPanner();
    pan.pan.value = rand(-0.9, 0.9);
    pan.connect(this.crickets!);
    const f = rand(4100, 4700);
    for (let i = 0; i < 3; i++) {
      const t = now + 0.05 + i * 0.045;
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.frequency.value = f;
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(0.01, t + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.032);
      o.connect(g).connect(pan);
      o.start(t);
      o.stop(t + 0.04);
      this.count(o, 0.05);
    }
  }

  /** Droplets in the basin. */
  private drop(): void {
    const ctx = audio.ctx!;
    const t = ctx.currentTime + 0.02;
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    const f = rand(900, 2600);
    o.frequency.setValueAtTime(f, t);
    o.frequency.exponentialRampToValueAtTime(f * 1.6, t + 0.05);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.02 * rand(0.3, 1), t + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.06);
    o.connect(g).connect(this.fountain!);
    o.start(t);
    o.stop(t + 0.08);
    this.count(o, 0.08);
  }

  /** Cup on saucer: a few inharmonic partials. */
  private clink(): void {
    const ctx = audio.ctx!;
    const t = ctx.currentTime + 0.02;
    const k = rand(0.85, 1.25);
    for (const [f, a, d] of [[2210, 0.02, 0.28], [3480, 0.012, 0.2], [5230, 0.008, 0.12], [1160, 0.006, 0.18]] as const) {
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.frequency.value = f * k;
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(a, t + 0.002);
      g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      o.connect(g).connect(this.cafe!);
      o.start(t);
      o.stop(t + d + 0.02);
      this.count(o, d);
    }
  }

  /** Syllables of the murmur: each voice moves its formants and opens and closes. */
  private speak(now: number): void {
    for (const v of this.voices) {
      if (Math.random() < 0.45) continue;
      const vowel = pick([[730, 1090], [530, 1840], [270, 2290], [570, 840], [300, 870], [660, 1720]] as const);
      const scale = rand(0.85, 1.15);
      v.f1.frequency.setTargetAtTime(vowel[0] * scale, now, 0.03);
      v.f2.frequency.setTargetAtTime(vowel[1] * scale, now, 0.03);
      const talk = Math.random() < 0.7 ? rand(0.012, 0.03) : 0.0005;
      v.g.gain.setTargetAtTime(talk, now, 0.04);
    }
  }

  private count(node: AudioScheduledSourceNode, seconds: number): void {
    audio.voices++;
    node.onended = () => {
      audio.voices--;
      node.disconnect();
    };
    void seconds;
  }
}
