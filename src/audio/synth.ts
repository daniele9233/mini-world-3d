/** Small building blocks for the synthesised sound: noise buffers, impulse response, envelopes. */

export function noiseBuffer(ctx: BaseAudioContext, seconds: number, color: 'white' | 'pink' | 'brown' = 'white', channels = 1): AudioBuffer {
  const n = Math.floor(seconds * ctx.sampleRate);
  const buf = ctx.createBuffer(channels, n, ctx.sampleRate);
  for (let c = 0; c < channels; c++) {
    const d = buf.getChannelData(c);
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0, last = 0;
    for (let i = 0; i < n; i++) {
      const w = Math.random() * 2 - 1;
      if (color === 'white') d[i] = w;
      else if (color === 'pink') {
        // Paul Kellet's filter.
        b0 = 0.99886 * b0 + w * 0.0555179;
        b1 = 0.99332 * b1 + w * 0.0750759;
        b2 = 0.969 * b2 + w * 0.153852;
        b3 = 0.8665 * b3 + w * 0.3104856;
        b4 = 0.55 * b4 + w * 0.5329522;
        b5 = -0.7616 * b5 - w * 0.016898;
        d[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.11;
        b6 = w * 0.115926;
      } else {
        last = (last + 0.02 * w) / 1.02;
        d[i] = last * 3.5;
      }
    }
    // Cross-fade the loop point.
    const f = Math.min(2048, n >> 3);
    for (let i = 0; i < f; i++) {
      const k = i / f;
      d[n - f + i] = d[n - f + i]! * (1 - k) + d[i]! * k;
    }
  }
  return buf;
}

/** Stereo reverb tail: exponentially decaying noise, darker as it fades, with a short pre-delay. */
export function impulseResponse(ctx: BaseAudioContext, seconds = 3.2, decay = 2.6, preDelay = 0.025): AudioBuffer {
  const rate = ctx.sampleRate;
  const n = Math.floor(seconds * rate);
  const buf = ctx.createBuffer(2, n, rate);
  const pre = Math.floor(preDelay * rate);
  for (let c = 0; c < 2; c++) {
    const d = buf.getChannelData(c);
    let lp = 0;
    for (let i = pre; i < n; i++) {
      const t = (i - pre) / rate;
      const env = Math.pow(1 - t / (seconds - preDelay), decay) * Math.exp(-t * 1.2);
      const k = 0.15 + 0.8 * Math.exp(-t * 2.2);
      lp += (Math.random() * 2 - 1 - lp) * k;
      d[i] = lp * env * 0.55;
    }
    // Early reflections.
    for (const [ms, g] of [[11, 0.32], [19, 0.24], [31, 0.18], [43, 0.12]] as const) {
      const at = pre + Math.floor(((ms + c * 3) / 1000) * rate);
      if (at < n) d[at] = (d[at] ?? 0) + g * (c ? -1 : 1);
    }
  }
  return buf;
}

/** Attack-decay envelope on a gain, from now. */
export function pluck(g: AudioParam, t: number, peak: number, attack: number, decay: number): void {
  g.cancelScheduledValues(t);
  g.setValueAtTime(0.0001, t);
  g.exponentialRampToValueAtTime(Math.max(0.0002, peak), t + attack);
  g.exponentialRampToValueAtTime(0.0001, t + attack + decay);
}

export const rand = (a: number, b: number) => a + Math.random() * (b - a);
export const pick = <T>(xs: readonly T[]): T => xs[Math.floor(Math.random() * xs.length)]!;
export const midi = (n: number) => 440 * Math.pow(2, (n - 69) / 12);
