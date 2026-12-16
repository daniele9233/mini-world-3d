// Three art-directed atmospheres and their continuous blend. Every colour is linear RGB.
import * as THREE from 'three';

export interface Atmo {
  sun: number[]; sunI: number; // direct light (sun, or moon at night)
  sky: number[]; skyI: number; // ambient that multiplies the baked sky visibility
  lobe: number[]; lobeI: number; // warm glow around the sun
  bounceI: number; // baked sun bounce
  lamp: number[]; lampI: number; // baked artificial light
  glow: number; // emissive of bulbs and lanterns
  windows: number; // lit windows
  fogCool: number[]; fogWarm: number[]; fogD: number;
  zenith: number[]; mid: number[]; horizon: number[]; sunGlow: number[]; sunDisc: number; clouds: number[]; cloudShade: number[]; stars: number;
  exposure: number; saturation: number; contrast: number; lift: number[]; gain: number[];
  shaft: number; bloom: number;
}

const c = (hex: string, k = 1) => { const q = new THREE.Color(hex); return [q.r * k, q.g * k, q.b * k]; };

export const GOLDEN: Atmo = {
  sun: c('#ffc486'), sunI: 7.4, sky: c('#93acd8'), skyI: 0.92, lobe: c('#ffb684'), lobeI: 0.75, bounceI: 1.0, lamp: c('#ffb466'), lampI: 0.4, glow: 1.6, windows: 0.35,
  fogCool: c('#8ea6cc', 0.62), fogWarm: c('#ffc890', 1.1), fogD: 0.0038,
  zenith: c('#5d8cc6'), mid: c('#a9bfdc'), horizon: c('#ffd3a0'), sunGlow: c('#ffc27c', 1.6), sunDisc: 1, clouds: c('#ffd9b8', 1.15), cloudShade: c('#9a93b4', 0.8), stars: 0,
  exposure: 1.05, saturation: 1.2, contrast: 0.55, lift: [0.0, 0.0, 0.006], gain: [1.02, 1.0, 0.98], shaft: 1, bloom: 0.5,
};
export const BLUE: Atmo = {
  sun: c('#6f86c8'), sunI: 0.0, sky: c('#4f6db4'), skyI: 0.62, lobe: c('#d58a86'), lobeI: 0.55, bounceI: 0.0, lamp: c('#ffa552'), lampI: 1.35, glow: 5.0, windows: 1.0,
  fogCool: c('#3a4f86', 0.5), fogWarm: c('#b07a86', 0.5), fogD: 0.006,
  zenith: c('#16295e'), mid: c('#3c568f'), horizon: c('#d09a8c', 0.75), sunGlow: c('#e59a7a', 0.6), sunDisc: 0, clouds: c('#a98fa8', 0.55), cloudShade: c('#33406e', 0.7), stars: 0.25,
  exposure: 1.25, saturation: 1.15, contrast: 0.45, lift: [0.0, 0.002, 0.01], gain: [1.0, 1.0, 1.02], shaft: 0, bloom: 0.8,
};
export const NIGHT: Atmo = {
  sun: c('#9db3ea'), sunI: 0.95, sky: c('#2f4580'), skyI: 0.62, lobe: c('#2c3a66'), lobeI: 0.1, bounceI: 0.05, lamp: c('#ff9d48'), lampI: 1.6, glow: 6.0, windows: 1.0,
  fogCool: c('#131c3c', 0.6), fogWarm: c('#1b2346', 0.5), fogD: 0.006,
  zenith: c('#050a1e'), mid: c('#0d1738'), horizon: c('#26345f', 0.8), sunGlow: c('#9fb4ea', 0.25), sunDisc: 0.5, clouds: c('#3a466e', 0.4), cloudShade: c('#0c1330', 0.7), stars: 1,
  exposure: 1.75, saturation: 1.1, contrast: 0.5, lift: [0.0, 0.002, 0.008], gain: [1.0, 1.0, 1.03], shaft: 0, bloom: 0.9,
};

// Campo di Mare only (WorldVisual blends it in by the area's weight): a sunny summer day at the sea, high warm-white sun,
// clear saturated blue sky with few clouds, crisp shadows. Blue hour and night stay the shared ones.
export const SEA_DAY: Atmo = {
  sun: c('#fff3e2'), sunI: 5.4, sky: c('#9ec2ee'), skyI: 0.85, lobe: c('#fff0dc'), lobeI: 0.35, bounceI: 1.0, lamp: c('#ffb466'), lampI: 0.12, glow: 0.4, windows: 0.06,
  fogCool: c('#a9c3e6', 0.7), fogWarm: c('#fff0d8', 1.0), fogD: 0.0026,
  zenith: c('#2a6cd0'), mid: c('#7fb2ec'), horizon: c('#d4e6f8'), sunGlow: c('#fff3e0', 1.25), sunDisc: 1, clouds: c('#ffffff', 1.3), cloudShade: c('#a9bad6', 0.95), stars: 0,
  exposure: 0.95, saturation: 1.3, contrast: 0.62, lift: [0.0, 0.0, 0.003], gain: [1.0, 1.0, 1.0], shaft: 0.2, bloom: 0.3,
};

const lerpV = (a: number[], b: number[], t: number) => a.map((x, i) => x + (b[i] - x) * t);
const _g: Atmo = { ...GOLDEN };
/** GOLDEN moved towards `b` by k. With k = 0 it is GOLDEN itself, so every other area stays exactly as it was. */
export function goldenTowards(b: Atmo, k: number): Atmo {
  if (k <= 0) return GOLDEN;
  for (const key of Object.keys(GOLDEN) as (keyof Atmo)[]) {
    const x = GOLDEN[key], y = b[key];
    (_g as unknown as Record<string, unknown>)[key] = Array.isArray(x) ? lerpV(x, y as number[], k) : (x as number) + ((y as number) - (x as number)) * k;
  }
  return _g;
}
export function mixAtmo(t: number, out: Atmo = { ...GOLDEN }, g: Atmo = GOLDEN): Atmo {
  const a = t <= 1 ? g : BLUE, b = t <= 1 ? BLUE : NIGHT, k = THREE.MathUtils.clamp(t <= 1 ? t : t - 1, 0, 1), s = k * k * (3 - 2 * k);
  for (const key of Object.keys(a) as (keyof Atmo)[]) {
    const x = a[key], y = b[key];
    (out as unknown as Record<string, unknown>)[key] = Array.isArray(x) ? lerpV(x, y as number[], s) : (x as number) + ((y as number) - (x as number)) * s;
  }
  // the direct light crosses zero at blue hour: sun before, moon after
  out.sunI = t <= 1 ? g.sunI * Math.max(0, 1 - t * 1.6) : NIGHT.sunI * Math.max(0, (t - 1.3) / 0.7);
  return out;
}

/** Uniforms shared by every world material. */
export const U = {
  uTime: { value: 0 }, uWind: { value: 1 },
  uSkyC: { value: new THREE.Color() }, uLobeC: { value: new THREE.Color() }, uBounceC: { value: new THREE.Color() }, uLampC: { value: new THREE.Color() },
  uGlow: { value: 1 }, uWindows: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color() },
  uFogCool: { value: new THREE.Color() }, uFogWarm: { value: new THREE.Color() }, uOrbit: { value: 0 }, uFogD: { value: 0.005 }, uEnvK: { value: 1 },
  uZenith: { value: new THREE.Color() }, uMid: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() }, uSunGlow: { value: new THREE.Color() }, uSunDisc: { value: 1 },
  uCloud: { value: new THREE.Color() }, uClear: { value: 0 }, uCloudSh: { value: new THREE.Color() }, uStars: { value: 0 }, uMoonDir: { value: new THREE.Vector3(0.45, 0.66, -0.6).normalize() }, uNightK: { value: 0 },
};

export function applyAtmo(a: Atmo, t: number, sunDir: THREE.Vector3) {
  const set = (u: { value: THREE.Color }, v: number[], k = 1) => u.value.setRGB(v[0] * k, v[1] * k, v[2] * k);
  set(U.uSkyC, a.sky, a.skyI); set(U.uLobeC, a.lobe, a.lobeI); set(U.uBounceC, a.sun, a.bounceI * a.sunI * 0.32); set(U.uLampC, a.lamp, a.lampI); set(U.uSunC, a.sun, a.sunI);
  set(U.uFogCool, a.fogCool); set(U.uFogWarm, a.fogWarm); U.uFogD.value = a.fogD; U.uGlow.value = a.glow; U.uWindows.value = a.windows;
  set(U.uZenith, a.zenith); set(U.uMid, a.mid); set(U.uHorizon, a.horizon); set(U.uSunGlow, a.sunGlow); U.uSunDisc.value = a.sunDisc; set(U.uCloud, a.clouds); set(U.uCloudSh, a.cloudShade); U.uStars.value = a.stars;
  U.uNightK.value = THREE.MathUtils.clamp(t - 1, 0, 1); U.uSunDir.value.copy(t > 1.15 ? U.uMoonDir.value : sunDir);
}
