/** Quality presets. The world (materials, post-processing) reads them through `useGame(s => s.quality)` + `QUALITY`. */
export type QualityName = 'cinematic' | 'high' | 'balanced';

export interface QualityPreset {
  label: string;
  /** Upper bound of the device pixel ratio for a given display. */
  dprMax(devicePixelRatio: number): number;
  shadowMapSize: number;
  /** MSAA samples of the main pass. */
  msaa: 0 | 2 | 4 | 8;
  ambientOcclusion: boolean;
  depthOfField: boolean;
  bloom: boolean;
  anisotropy: number;
  /** 0..1 multiplier for instanced vegetation and small props. */
  density: number;
  /** Whether the curls cast shadows (130k triangles in the shadow pass). */
  hairShadow: boolean;
}

export const DPR_MIN = 0.75;

const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));

export const QUALITY: Record<QualityName, QualityPreset> = {
  cinematic: {
    label: 'Cinematica',
    dprMax: (d) => clamp(d * 1.25, 1.25, 2),
    shadowMapSize: 4096,
    msaa: 4,
    ambientOcclusion: true,
    depthOfField: true,
    bloom: true,
    anisotropy: 16,
    density: 1,
    hairShadow: true,
  },
  high: {
    label: 'Alta',
    dprMax: (d) => clamp(d, 1, 1.5),
    shadowMapSize: 2048,
    msaa: 4,
    ambientOcclusion: true,
    depthOfField: false,
    bloom: true,
    anisotropy: 8,
    density: 0.85,
    hairShadow: true,
  },
  balanced: {
    label: 'Bilanciata',
    dprMax: (d) => clamp(d * 0.85, DPR_MIN, 1),
    shadowMapSize: 1024,
    msaa: 2,
    ambientOcclusion: false,
    depthOfField: false,
    bloom: true,
    anisotropy: 4,
    density: 0.6,
    hairShadow: false,
  },
};

export const isQuality = (v: unknown): v is QualityName => typeof v === 'string' && v in QUALITY;
