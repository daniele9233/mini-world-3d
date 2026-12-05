/**
 * Web Audio engine. Everything is synthesised here: no file is downloaded.
 * The context starts on the first gesture (browsers do not allow sound before).
 */
import type { Vector3 } from 'three';
import { impulseResponse, noiseBuffer } from './synth';

export interface Bus {
  in: GainNode;
}

class AudioEngine {
  ctx: AudioContext | null = null;
  master: GainNode | null = null;
  /** Buses (levels are mixed in mix.ts). */
  ambience: GainNode | null = null;
  sfx: GainNode | null = null;
  music: GainNode | null = null;
  ui: GainNode | null = null;
  /** Send to the shared reverb. */
  reverb: GainNode | null = null;
  white: AudioBuffer | null = null;
  pink: AudioBuffer | null = null;
  brown: AudioBuffer | null = null;
  private volume = 0.7;
  private muted = false;
  private ducked = 1;
  private readonly starters: (() => void)[] = [];
  voices = 0;

  /** Create the graph on the first user gesture. */
  unlock = (): void => {
    if (this.ctx) {
      if (this.ctx.state === 'suspended') void this.ctx.resume();
      return;
    }
    const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!Ctx) return;
    const ctx = new Ctx({ latencyHint: 'interactive' });
    this.ctx = ctx;
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -14;
    comp.knee.value = 12;
    comp.ratio.value = 3;
    comp.attack.value = 0.01;
    comp.release.value = 0.25;
    this.master = ctx.createGain();
    this.master.gain.value = 0;
    this.master.connect(comp).connect(ctx.destination);
    const convolver = ctx.createConvolver();
    convolver.buffer = impulseResponse(ctx);
    this.reverb = ctx.createGain();
    this.reverb.gain.value = 0.9;
    this.reverb.connect(convolver).connect(this.master);
    this.ambience = this.bus(0.9);
    this.sfx = this.bus(0.85);
    this.music = this.bus(0.5);
    this.ui = this.bus(0.6);
    this.white = noiseBuffer(ctx, 3, 'white');
    this.pink = noiseBuffer(ctx, 4, 'pink', 2);
    this.brown = noiseBuffer(ctx, 5, 'brown', 2);
    this.applyVolume(0.8);
    for (const s of this.starters) s();
  };

  private bus(level: number): GainNode {
    const g = this.ctx!.createGain();
    g.gain.value = level;
    g.connect(this.master!);
    return g;
  }

  /** Run once the context exists (now, if it already does). */
  whenReady(fn: () => void): void {
    this.starters.push(fn);
    if (this.ctx) fn();
  }

  get now(): number {
    return this.ctx?.currentTime ?? 0;
  }

  get running(): boolean {
    return this.ctx?.state === 'running';
  }

  setVolume(volume: number, muted: boolean): void {
    this.volume = volume;
    this.muted = muted;
    this.applyVolume(0.25);
  }

  /** Quieter while paused. */
  duck(on: boolean): void {
    this.ducked = on ? 0.35 : 1;
    this.applyVolume(0.4);
  }

  private applyVolume(seconds: number): void {
    if (!this.ctx || !this.master) return;
    // Perceptual curve: the slider is in loudness, not in amplitude.
    const target = this.muted ? 0 : Math.pow(this.volume, 2) * this.ducked;
    const g = this.master.gain;
    g.cancelScheduledValues(this.ctx.currentTime);
    g.setTargetAtTime(target, this.ctx.currentTime, seconds / 3);
  }

  /** The ears are the camera. */
  listen(pos: Vector3, forward: Vector3, up: Vector3): void {
    const l = this.ctx?.listener;
    if (!l || !Number.isFinite(pos.x + pos.y + pos.z + forward.x + forward.y + forward.z + up.x + up.y + up.z)) return;
    if (l.positionX) {
      l.positionX.value = pos.x;
      l.positionY.value = pos.y;
      l.positionZ.value = pos.z;
      l.forwardX.value = forward.x;
      l.forwardY.value = forward.y;
      l.forwardZ.value = forward.z;
      l.upX.value = up.x;
      l.upY.value = up.y;
      l.upZ.value = up.z;
    } else {
      l.setPosition(pos.x, pos.y, pos.z);
      l.setOrientation(forward.x, forward.y, forward.z, up.x, up.y, up.z);
    }
  }

  panner(at: Vector3, ref = 2, rolloff = 1.1): PannerNode | null {
    if (!this.ctx) return null;
    const p = this.ctx.createPanner();
    p.panningModel = 'HRTF';
    p.distanceModel = 'inverse';
    p.refDistance = ref;
    p.rolloffFactor = rolloff;
    p.maxDistance = 400;
    if (p.positionX) {
      p.positionX.value = at.x;
      p.positionY.value = at.y;
      p.positionZ.value = at.z;
    } else p.setPosition(at.x, at.y, at.z);
    return p;
  }

  state() {
    return {
      unlocked: !!this.ctx,
      context: this.ctx?.state ?? 'none',
      volume: this.volume,
      muted: this.muted,
      voices: this.voices,
      master: this.master ? +this.master.gain.value.toFixed(3) : 0,
    };
  }
}

export const audio = new AudioEngine();
