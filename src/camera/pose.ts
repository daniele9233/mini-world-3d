/** Camera pose and the frame-rate independent filters used by every camera mode. */
import { Quaternion, Vector3 } from 'three';

export class Pose {
  readonly pos = new Vector3(0, 300, 0);
  readonly quat = new Quaternion();
  fov = 46;

  copy(p: Pose): this {
    this.pos.copy(p.pos);
    this.quat.copy(p.quat);
    this.fov = p.fov;
    return this;
  }
}

/** Fraction of the way to a target after dt with response `rate` (1/s). Exact for any dt. */
export const ease = (rate: number, dt: number): number => 1 - Math.exp(-rate * dt);

export const clamp = (x: number, a: number, b: number): number => Math.min(b, Math.max(a, x));

export const smoothstep = (a: number, b: number, x: number): number => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};

export const smootherstep = (t: number): number => {
  const x = clamp(t, 0, 1);
  return x * x * x * (x * (x * 6 - 15) + 10);
};

export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;

/**
 * Critically damped spring towards a moving value, solved exactly (no Euler step), so it behaves the same at 30 and at
 * 240 fps and cannot overshoot.
 */
export class Spring {
  velocity = 0;

  constructor(public value: number, private readonly omega: number) {}

  set(v: number): void {
    this.value = v;
    this.velocity = 0;
  }

  update(target: number, dt: number, omega = this.omega): number {
    const x = this.value - target;
    const c = this.velocity + omega * x;
    const e = Math.exp(-omega * dt);
    this.value = target + (x + c * dt) * e;
    this.velocity = (this.velocity - omega * c * dt) * e;
    return this.value;
  }
}
