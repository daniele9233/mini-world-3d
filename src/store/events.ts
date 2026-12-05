/** Tiny synchronous event bus between systems (character -> audio, story -> interface...). */
import type { Surface } from '../physics/surfaces';

export interface GameEvents {
  step: { foot: 0 | 1; strength: number; surface: Surface };
  land: { strength: number; surface: Surface };
  jump: { surface: Surface };
  chime: { kind: 'open' | 'close' | 'select' | 'memory' | 'unlock' };
  memory: { id: string; phase: 'start' | 'card' | 'end' };
}

type Handler<K extends keyof GameEvents> = (e: GameEvents[K]) => void;

const handlers = new Map<keyof GameEvents, Set<(e: never) => void>>();

export function on<K extends keyof GameEvents>(type: K, fn: Handler<K>): () => void {
  let set = handlers.get(type);
  if (!set) handlers.set(type, (set = new Set()));
  set.add(fn as (e: never) => void);
  return () => set.delete(fn as (e: never) => void);
}

export function emit<K extends keyof GameEvents>(type: K, e: GameEvents[K]): void {
  const set = handlers.get(type) as Set<Handler<K>> | undefined;
  if (set) for (const fn of set) fn(e);
}
