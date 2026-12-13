/**
 * Places to sit, exported by the world in public/world/piazza.json:
 * { name, h: seat height above the root (m), pos: where her root stands when seated (world), forward: where she faces }.
 */
import { Vector3 } from 'three';
import { fetchJson } from '../components/assets';
import { projectOnTangent, upAt } from '../physics/planet';
import { buildCorralejoSeats } from './corralejo';
import { buildJuveniaSeats } from './juvenia';
import { buildPortaDiRomaSeats } from './portaDiRoma';
import { buildRomaSeats } from './roma';

export interface Seat {
  index: number;
  name: string;
  h: number;
  pos: Vector3;
  forward: Vector3;
}

const vec = (v: unknown): Vector3 | null =>
  Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === 'number' && Number.isFinite(x))
    ? new Vector3(v[0] as number, v[1] as number, v[2] as number)
    : null;

export function parseSeats(raw: unknown): Seat[] {
  const list = (raw as { seats?: unknown })?.seats;
  if (!Array.isArray(list)) return [];
  const out: Seat[] = [];
  for (const s of list) {
    const o = s as Record<string, unknown>;
    const pos = vec(o?.pos);
    const fwd = vec(o?.forward);
    const h = typeof o?.h === 'number' && o.h > 0.2 && o.h < 1 ? o.h : null;
    if (!pos || !fwd || h === null) continue;
    projectOnTangent(fwd, upAt(pos));
    if (fwd.lengthSq() < 1e-6) continue;
    out.push({ index: out.length, name: typeof o.name === 'string' ? o.name : 'seat', h, pos, forward: fwd.normalize() });
  }
  return out;
}

const _d = new Vector3();
const _u = new Vector3();

export const seats = {
  list: [] as Seat[],
  async load(): Promise<void> {
    const piazzaSeats = parseSeats(await fetchJson('/world/piazza.json'));
    const extra = [...buildCorralejoSeats(), ...buildRomaSeats(), ...buildJuveniaSeats(), ...buildPortaDiRomaSeats()];
    extra.forEach((s, i) => {
      s.index = piazzaSeats.length + i;
    });
    this.list = [...piazzaSeats, ...extra];
  },
  /** Nearest seat within `reach` metres (along the ground) of a point, and its distance. */
  nearest(p: Vector3, reach: number): { seat: Seat; dist: number } | null {
    let best: Seat | null = null;
    let bestD = reach;
    upAt(p, _u);
    for (const s of this.list) {
      _d.copy(s.pos).sub(p);
      if (Math.abs(_d.dot(_u)) > 1.2) continue;
      projectOnTangent(_d, _u);
      const d = _d.length();
      if (d < bestD) {
        best = s;
        bestD = d;
      }
    }
    return best ? { seat: best, dist: bestD } : null;
  },
};
