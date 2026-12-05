/**
 * Baked light probes of the piazza (public/world/probes.bin, layout in piazza.json `probes`), read the same way as the
 * world shader reads its baked vertices (olwIrr): for each of 6 directions of the local frame, the visibility of sky,
 * sun lobe, sun bounce and lamps. Multiplied by the current colours of the atmosphere they give the ambient light that
 * reaches her from that direction.
 */
import { Color, Vector3 } from 'three';
import { tangentFrame, worldToLocal, type TangentFrame } from '../physics/planet';

export interface ProbeLayout {
  origin: [number, number];
  step: number;
  nx: number;
  ny: number;
  z: number[];
}

/** Sky, lobe, bounce, lamps colours of the atmosphere (linear). */
export interface ProbeColours {
  sky: Color;
  lobe: Color;
  bounce: Color;
  lamp: Color;
}

/** Directions of the local frame, in the file order. */
export const PROBE_DIRS = ['+x', '-x', '+y', '-y', '+z', '-z'] as const;

const W = 10; // sky rgb, lobe, bounce rgb, lamps rgb

export class ProbeField {
  private readonly nz: number;
  /** Decoded weights: probe * 6 dirs * 10 floats. */
  private readonly w: Float32Array;
  private readonly acc = new Float32Array(6 * W);
  private readonly local = new Vector3();
  readonly frame: TangentFrame = { east: new Vector3(), north: new Vector3(), up: new Vector3() };

  constructor(
    readonly layout: ProbeLayout,
    data: Uint8Array,
  ) {
    this.nz = layout.z.length;
    const n = layout.nx * layout.ny * this.nz * 6;
    if (data.length < n * 12) throw new Error(`probes.bin: ${data.length} bytes, expected ${n * 12}`);
    this.w = new Float32Array(n * W);
    const sq = (b: number) => (b / 255) * (b / 255);
    for (let i = 0; i < n; i++) {
      const s = i * 12;
      const o = i * W;
      this.w[o] = sq(data[s]!) * 1.5;
      this.w[o + 1] = sq(data[s + 1]!) * 1.5;
      this.w[o + 2] = sq(data[s + 2]!) * 1.5;
      this.w[o + 3] = sq(data[s + 3]!);
      this.w[o + 4] = sq(data[s + 4]!);
      this.w[o + 5] = sq(data[s + 5]!);
      this.w[o + 6] = sq(data[s + 6]!);
      this.w[o + 7] = sq(data[s + 8]!) * 4;
      this.w[o + 8] = sq(data[s + 9]!) * 4;
      this.w[o + 9] = sq(data[s + 10]!) * 4;
    }
  }

  /**
   * Trilinear sample at a world position, `height` metres above her feet. Fills `out[6]` with the radiance factor
   * from each direction (+x east, -x, +y north, -y, +z up, -z down) and returns how much of the probe grid covers the
   * point (0 outside, 1 inside, fading over one cell at the border).
   */
  sample(pos: Vector3, height: number, c: ProbeColours, out: Color[]): number {
    const L = this.layout;
    const l = worldToLocal(pos, this.local);
    tangentFrame(pos, this.frame);
    const fx = (l.x - L.origin[0]) / L.step;
    const fy = (l.y - L.origin[1]) / L.step;
    const z = Math.max(0, l.z) + height;
    const outside = Math.max(-fx, fx - (L.nx - 1), -fy, fy - (L.ny - 1), 0);
    const cover = Math.max(0, 1 - outside);
    if (cover <= 0) return 0;
    const cx = Math.min(Math.max(fx, 0), L.nx - 1.0001);
    const cy = Math.min(Math.max(fy, 0), L.ny - 1.0001);
    const ix = Math.floor(cx);
    const iy = Math.floor(cy);
    const tx = cx - ix;
    const ty = cy - iy;
    let iz = 0;
    while (iz < this.nz - 2 && L.z[iz + 1]! < z) iz++;
    const z0 = L.z[iz]!;
    const z1 = L.z[Math.min(iz + 1, this.nz - 1)]!;
    const tz = z1 > z0 ? Math.min(1, Math.max(0, (z - z0) / (z1 - z0))) : 0;
    const acc = this.acc.fill(0);
    for (let k = 0; k < 8; k++) {
      const dx = k & 1;
      const dy = (k >> 1) & 1;
      const dz = (k >> 2) & 1;
      const wgt = (dx ? tx : 1 - tx) * (dy ? ty : 1 - ty) * (dz ? tz : 1 - tz);
      if (wgt === 0) continue;
      const base = (((ix + dx) * L.ny + (iy + dy)) * this.nz + Math.min(iz + dz, this.nz - 1)) * 6 * W;
      for (let j = 0; j < 6 * W; j++) acc[j]! += this.w[base + j]! * wgt;
    }
    for (let d = 0; d < 6; d++) {
      const o = d * W;
      out[d]!.setRGB(
        acc[o]! * c.sky.r + acc[o + 3]! * c.lobe.r + acc[o + 4]! * c.bounce.r + acc[o + 7]! * c.lamp.r,
        acc[o + 1]! * c.sky.g + acc[o + 3]! * c.lobe.g + acc[o + 5]! * c.bounce.g + acc[o + 8]! * c.lamp.g,
        acc[o + 2]! * c.sky.b + acc[o + 3]! * c.lobe.b + acc[o + 6]! * c.bounce.b + acc[o + 9]! * c.lamp.b,
      );
    }
    return cover;
  }
}
