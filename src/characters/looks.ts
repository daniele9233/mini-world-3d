/**
 * One Gioia per place (Daniele, 15/12): the approved v2 everywhere, the Nuova 4 (yellow flowered top, bandana, denim
 * shorts; personaggi/lei/avatar/fuerteventura) in Corralejo and on the dunes.
 */
import type { Vector3 } from 'three';
import { CORR_BOX, worldToCorr } from '../story/corralejo';
import type { GioiaEyes } from './gioiaMaterial';

export type LookName = 'v2' | 'corralejo';

export interface Look {
  model: string;
  meta: string;
  /** Eyelids drawn by the shader (models without the approved face projection). */
  eyes: GioiaEyes | null;
}

/**
 * The Nuova 4 is public/models/gioia_corralejo.glb (the Tripo model c4i2m, in the repository since 16/12 by Daniele's
 * choice); if it fails to load she stays the v2. Eyes measured on a front orthographic render of the rest pose
 * (1200 px for 20 cm).
 */
export const LOOKS: Record<LookName, Look> = {
  v2: { model: '/models/gioia.glb', meta: '/models/gioia_anim.json', eyes: null },
  corralejo: {
    model: '/models/gioia_corralejo.glb',
    meta: '/models/gioia_corralejo_anim.json',
    eyes: {
      right: { corners: [-0.0705, 1.4262, -0.016, 1.4233], top: 0.02, bottom: 0.0051 },
      left: { corners: [0.0268, 1.4258, 0.0772, 1.4268], top: 0.0192, bottom: 0.0061 },
      front: 0.06,
      lid: [0.45, 0.205, 0.148],
      lash: [0.03, 0.016, 0.013],
    },
  },
};

/** Metres beyond the edge of Corralejo where she keeps the outfit she has, so that it does not flicker on the edge. */
export const LOOK_MARGIN = 4;

/** Which Gioia should be at this world position, given the one there is now. */
export function lookAt(pos: Vector3, current: LookName): LookName {
  const c = worldToCorr(pos);
  if (!c) return 'v2';
  const [cx, cy] = c;
  const m = current === 'corralejo' ? LOOK_MARGIN : 0;
  const inside = cx >= CORR_BOX.x0 - m && cx <= CORR_BOX.x1 + m && cy >= CORR_BOX.y0 - m && cy <= CORR_BOX.y1 + m;
  return inside ? 'corralejo' : 'v2';
}
