import { Vector3 } from 'three';
import { worldToLocal } from './planet';

export type Surface = 'stone' | 'grass' | 'sand' | 'wood' | 'water';

/** 'auto' = decide from the position (used by the plain planet ball of the blockout). */
export type SurfaceTag = Surface | 'auto';

const KNOWN: readonly Surface[] = ['stone', 'grass', 'sand', 'wood', 'water'];
const _l = /* @__PURE__ */ new Vector3();

/** Surface from a collider mesh name: `col_stone_*`, `hull_wood_*`... Unknown names are stone. */
export function surfaceFromName(name: string): Surface {
  const m = /^(?:col|hull)_([a-z]+)/i.exec(name);
  const s = m?.[1]?.toLowerCase() as Surface | undefined;
  return s && KNOWN.includes(s) ? s : 'stone';
}

/** Resolve the surface under a point. */
export function resolveSurface(tag: SurfaceTag | undefined, at: Vector3): Surface {
  if (tag && tag !== 'auto') return tag;
  const l = worldToLocal(at, _l);
  return Math.hypot(l.x, l.y) < 30 ? 'stone' : 'grass';
}
