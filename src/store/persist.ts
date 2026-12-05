/** localStorage with a versioned key. Anything missing, corrupted or from the future falls back to defaults. */
import { isQuality, type QualityName } from './quality';

export const PROGRESS_KEY = 'olw.progress.v1';
export const SETTINGS_KEY = 'olw.settings.v1';

export interface Progress {
  /** Memories already lived. */
  seen: string[];
  /** Memories available in the world (besides those unlocked by default in memories.json). */
  unlocked: string[];
}

export type CameraView = 'near' | 'mid' | 'far';
const VIEWS: readonly CameraView[] = ['near', 'mid', 'far'];
const isCameraView = (v: unknown): v is CameraView => typeof v === 'string' && (VIEWS as readonly string[]).includes(v);

export interface Settings {
  volume: number;
  muted: boolean;
  quality: QualityName;
  timeOfDay: number;
  pointerLock: boolean;
  cameraView: CameraView;
}

export const emptyProgress = (): Progress => ({ seen: [], unlocked: [] });

export const defaultSettings = (): Settings => ({
  volume: 0.7,
  muted: false,
  quality: 'high',
  timeOfDay: 0,
  pointerLock: false,
  cameraView: 'near',
});

type Store = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>;

/** Private mode or a sandboxed frame can make even the getter throw. */
function storage(): Store | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

function read(key: string, s: Store | null): unknown {
  try {
    const raw = s?.getItem(key);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

function write(key: string, value: unknown, s: Store | null): void {
  try {
    s?.setItem(key, JSON.stringify(value));
  } catch {
    // Quota or private mode: play on without saving.
  }
}

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);

const ids = (v: unknown): string[] =>
  Array.isArray(v)
    ? [...new Set(v.filter((x): x is string => typeof x === 'string' && x.length > 0 && x.length < 80))]
    : [];

export function loadProgress(s: Store | null = storage()): Progress {
  const v = read(PROGRESS_KEY, s);
  if (!isObject(v) || v.v !== 1) return emptyProgress();
  return { seen: ids(v.seen), unlocked: ids(v.unlocked) };
}

export function saveProgress(p: Progress, s: Store | null = storage()): void {
  write(PROGRESS_KEY, { v: 1, seen: p.seen, unlocked: p.unlocked }, s);
}

export function clearProgress(s: Store | null = storage()): void {
  try {
    s?.removeItem(PROGRESS_KEY);
  } catch {
    // Nothing to clear.
  }
}

const num = (v: unknown, lo: number, hi: number, d: number): number =>
  typeof v === 'number' && Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d;

export function loadSettings(s: Store | null = storage()): Settings {
  const d = defaultSettings();
  const v = read(SETTINGS_KEY, s);
  if (!isObject(v) || v.v !== 1) return d;
  return {
    volume: num(v.volume, 0, 1, d.volume),
    muted: typeof v.muted === 'boolean' ? v.muted : d.muted,
    quality: isQuality(v.quality) ? v.quality : d.quality,
    timeOfDay: num(v.timeOfDay, 0, 2, d.timeOfDay),
    pointerLock: typeof v.pointerLock === 'boolean' ? v.pointerLock : d.pointerLock,
    cameraView: isCameraView(v.cameraView) ? v.cameraView : d.cameraView,
  };
}

export function saveSettings(p: Settings, s: Store | null = storage()): void {
  write(SETTINGS_KEY, { v: 1, ...p }, s);
}
