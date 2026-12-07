/**
 * Game state that the interface reacts to. Nothing here changes every frame: hot values live in `runtime.ts`.
 */
import { create } from 'zustand';
import { subscribeWithSelector } from 'zustand/middleware';
import {
  clearProgress,
  emptyProgress,
  loadProgress,
  loadSettings,
  saveProgress,
  saveSettings,
  type CameraView,
  type Progress,
  type Settings,
} from './persist';
import type { QualityName } from './quality';
import { urlParams } from './url';

export type { CameraView };
export type Phase = 'loading' | 'title' | 'flyin' | 'play' | 'memory' | 'pause';
export type CameraMode = 'overview' | 'third' | 'cinematic';
const VIEW_ORDER: readonly CameraView[] = ['near', 'mid', 'far'];

export interface Prompt {
  id: string;
  label: string;
}

export interface GameState {
  phase: Phase;
  /** Phase to go back to when the pause ends. */
  resumeTo: Phase;
  cameraMode: CameraMode;
  /** Third-person distance preset: near (standard), mid (farther), far (wide environment). */
  cameraView: CameraView;
  /** Dev-only object selection / feedback pin mode. */
  pickMode: boolean;
  /** Compact floating airplane travel menu open/closed. */
  flightMenuOpen: boolean;
  /** Target time of day: 0 golden, 1 blue, 2 night. The continuous value is `runtime.timeOfDay`. */
  timeOfDay: number;
  quality: QualityName;
  /** Current pixel ratio (preset + adaptive). */
  dpr: number;
  volume: number;
  muted: boolean;
  pointerLock: boolean;
  progress: Progress;
  /** Memory being lived, if any, and whether its card is on screen. */
  memory: string | null;
  cardOpen: boolean;
  /** Letterbox bars. */
  letterbox: boolean;
  prompt: Prompt | null;
  /** Discreet area name on arrival. */
  areaName: string | null;
  perf: boolean;
  hud: boolean;
  hintsSeen: boolean;
  /** 0..1 for the loading screen. */
  loadProgress: number;

  setPhase(p: Phase): void;
  start(): void;
  pause(): void;
  resume(): void;
  setCameraMode(m: CameraMode): void;
  setCameraView(v: CameraView): void;
  cycleCameraView(): void;
  setPickMode(v: boolean): void;
  setFlightMenuOpen(v: boolean): void;
  toggleFlightMenu(): void;
  setTimeOfDay(v: number): void;
  setQuality(q: QualityName): void;
  setDpr(v: number): void;
  setVolume(v: number): void;
  toggleMute(): void;
  setPointerLock(v: boolean): void;
  setPrompt(p: Prompt | null): void;
  markSeen(id: string, next: string | null): void;
  resetProgress(): void;
}

const settings = loadSettings();
const url = urlParams();

export const useGame = create<GameState>()(
  subscribeWithSelector((set, get) => ({
    phase: 'loading',
    resumeTo: 'play',
    cameraMode: 'overview',
    cameraView: settings.cameraView,
    pickMode: false,
    flightMenuOpen: false,
    timeOfDay: url.time ?? settings.timeOfDay,
    quality: url.quality ?? settings.quality,
    dpr: 1,
    volume: settings.volume,
    muted: settings.muted,
    pointerLock: settings.pointerLock,
    progress: loadProgress(),
    memory: null,
    cardOpen: false,
    letterbox: false,
    prompt: null,
    areaName: null,
    perf: false,
    hud: url.hud,
    hintsSeen: false,
    loadProgress: 0,

    setPhase: (phase) => set({ phase }),
    start: () => {
      if (get().phase === 'title') set({ phase: 'flyin' });
    },
    pause: () => {
      const { phase } = get();
      if (phase === 'play' || phase === 'flyin') set({ phase: 'pause', resumeTo: phase, prompt: null });
    },
    resume: () => {
      const s = get();
      if (s.phase === 'pause') set({ phase: s.resumeTo });
    },
    setCameraMode: (cameraMode) => set({ cameraMode }),
    setCameraView: (cameraView) => set({ cameraView }),
    cycleCameraView: () => {
      const cur = get().cameraView;
      const next = VIEW_ORDER[(VIEW_ORDER.indexOf(cur) + 1) % VIEW_ORDER.length]!;
      set({ cameraView: next });
    },
    setPickMode: (pickMode) => set({ pickMode }),
    setFlightMenuOpen: (flightMenuOpen) => set({ flightMenuOpen }),
    toggleFlightMenu: () => set((s) => ({ flightMenuOpen: !s.flightMenuOpen })),
    setTimeOfDay: (v) => set({ timeOfDay: Math.min(2, Math.max(0, Number.isFinite(v) ? v : 0)) }),
    setQuality: (quality) => set({ quality }),
    setDpr: (dpr) => {
      if (Math.abs(get().dpr - dpr) > 1e-3) set({ dpr });
    },
    setVolume: (v) => set({ volume: Math.min(1, Math.max(0, v)), muted: false }),
    toggleMute: () => set({ muted: !get().muted }),
    setPointerLock: (pointerLock) => set({ pointerLock }),
    setPrompt: (prompt) => {
      if (get().prompt?.id !== prompt?.id) set({ prompt });
    },
    markSeen: (id, next) => {
      const p = get().progress;
      const progress: Progress = {
        seen: p.seen.includes(id) ? p.seen : [...p.seen, id],
        unlocked: next && !p.unlocked.includes(next) ? [...p.unlocked, next] : p.unlocked,
      };
      set({ progress });
      saveProgress(progress);
    },
    resetProgress: () => {
      clearProgress();
      set({ progress: emptyProgress(), hintsSeen: false });
    },
  })),
);

/** Settings are written a moment after they change (the volume slider moves a lot). */
let pending: ReturnType<typeof setTimeout> | null = null;
useGame.subscribe(
  (s): Settings => ({
    volume: s.volume,
    muted: s.muted,
    quality: s.quality,
    timeOfDay: s.timeOfDay,
    pointerLock: s.pointerLock,
    cameraView: s.cameraView,
  }),
  (v) => {
    if (pending) clearTimeout(pending);
    pending = setTimeout(() => saveSettings(v), 250);
  },
  { equalityFn: (a, b) => JSON.stringify(a) === JSON.stringify(b) },
);

export const game = () => useGame.getState();
