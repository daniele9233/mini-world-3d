/** Memories of the story (public/story/memories.json), validated so that a typo never breaks the game. */
import { Vector3 } from 'three';
import { fetchJson } from '../components/assets';
import { localToWorld } from '../physics/planet';
import { corrToWorld } from './corralejo';
import { romaToWorld } from './roma';
import type { ClipName } from '../characters/clips';
import { canonicalName } from '../characters/clips';

export const MEMORIES_URL = '/story/memories.json';

export interface MemoryMedia {
  type: 'image';
  src: string;
  alt: string;
}

export interface Memory {
  id: string;
  title: string;
  description: string;
  location: string;
  /** Local metres of an area (only 'piazza' exists for now) or null: not placed in the world yet. */
  position: { area: string; x: number; y: number; z: number } | null;
  date: string;
  media: MemoryMedia[];
  cameraPreset: string;
  animation: ClipName[];
  unlocked: boolean;
  nextMemory: string | null;
  /** World position of the light, computed from `position`. */
  world: Vector3 | null;
}

const str = (v: unknown, d = ''): string => (typeof v === 'string' ? v.trim() : d);
const num = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null);

/** Areas of the planet: north pole Piazza, Corralejo island, and Roma (La Mangiatoia). */
const AREAS = new Set(['piazza', 'corralejo', 'roma']);

export function parseMemories(raw: unknown): Memory[] {
  const list = (raw as { memories?: unknown })?.memories;
  if (!Array.isArray(list)) return [];
  const out: Memory[] = [];
  const ids = new Set<string>();
  for (const item of list) {
    if (typeof item !== 'object' || item === null) continue;
    const o = item as Record<string, unknown>;
    const id = str(o.id);
    if (!id || ids.has(id)) {
      console.warn('[olw] memories.json: missing or repeated id', o.id);
      continue;
    }
    ids.add(id);
    let position: Memory['position'] = null;
    const p = o.position as Record<string, unknown> | null | undefined;
    if (p && typeof p === 'object') {
      const x = num(p.x);
      const y = num(p.y);
      const z = num(p.z) ?? 1.1;
      const area = str(p.area, 'piazza');
      if (x !== null && y !== null && AREAS.has(area)) position = { area, x, y, z };
      else console.warn(`[olw] memories.json: ${id} has an invalid position`);
    }
    const media: MemoryMedia[] = Array.isArray(o.media)
      ? o.media
          .filter((m): m is Record<string, unknown> => typeof m === 'object' && m !== null && typeof (m as { src?: unknown }).src === 'string')
          .map((m) => ({ type: 'image' as const, src: str(m.src), alt: str(m.alt) }))
          .filter((m) => m.src.startsWith('/story/media/'))
      : [];
    const animation = (Array.isArray(o.animation) ? o.animation : [o.animation])
      .map((a) => (typeof a === 'string' ? canonicalName(a) : null))
      .filter((a): a is ClipName => a !== null);
    out.push({
      id,
      title: str(o.title, 'Ricordo'),
      description: str(o.description),
      location: str(o.location),
      position,
      date: str(o.date),
      media,
      cameraPreset: str(o.cameraPreset),
      animation: animation.length ? animation : ['Interact', 'Happy'],
      unlocked: o.unlocked === true,
      nextMemory: str(o.nextMemory) || null,
      world: position
        ? position.area === 'corralejo'
          ? corrToWorld(position.x, position.y, position.z)
          : position.area === 'roma'
            ? romaToWorld(position.x, position.y, position.z)
            : localToWorld(position.x, position.y, position.z)
        : null,
    });
  }
  return out;
}

export async function loadMemories(): Promise<Memory[]> {
  return parseMemories(await fetchJson(MEMORIES_URL));
}

export const story = {
  memories: [] as Memory[],
  byId(id: string): Memory | undefined {
    return this.memories.find((m) => m.id === id);
  },
};
