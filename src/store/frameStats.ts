/** Ring buffer of frame times. No allocations while recording. */
export class FrameStats {
  private readonly ring: Float32Array;
  private readonly sorted: Float32Array;
  private head = 0;
  count = 0;

  constructor(readonly size = 600) {
    this.ring = new Float32Array(size);
    this.sorted = new Float32Array(size);
  }

  push(ms: number): void {
    this.ring[this.head] = ms;
    this.head = (this.head + 1) % this.size;
    if (this.count < this.size) this.count++;
  }

  clear(): void {
    this.head = 0;
    this.count = 0;
  }

  /** Average and percentiles over the last n frames. */
  summary(n = this.count): { frames: number; fps: number; avg: number; p50: number; p95: number; p99: number; max: number } {
    const c = Math.min(n, this.count);
    if (c === 0) return { frames: 0, fps: 0, avg: 0, p50: 0, p95: 0, p99: 0, max: 0 };
    let sum = 0;
    for (let i = 0; i < c; i++) {
      const v = this.ring[(this.head - 1 - i + this.size * 2) % this.size]!;
      this.sorted[i] = v;
      sum += v;
    }
    const s = this.sorted.subarray(0, c);
    s.sort();
    const at = (p: number) => s[Math.min(c - 1, Math.floor(p * c))]!;
    const avg = sum / c;
    return { frames: c, fps: avg > 0 ? 1000 / avg : 0, avg, p50: at(0.5), p95: at(0.95), p99: at(0.99), max: s[c - 1]! };
  }
}

export const frameStats = new FrameStats();
