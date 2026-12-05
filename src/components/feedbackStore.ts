/**
 * Dev-only feedback pin store: holds 3D objects clicked by Daniele so the AI can remove or edit them accurately.
 * Converts Three.js world coordinates to both Pole-chart (x, y, z) and Corralejo local (cx, cy, cz) metres.
 */
import { create } from 'zustand';
import { Vector3 } from 'three';
import { R, worldToLocal } from '../physics/planet';

export type PinAction = 'togli' | 'sposta' | 'modifica' | 'altro';

export interface FeedbackPin {
  id: string;
  num: number;
  action: PinAction;
  note: string;
  area: string;
  mesh: string;
  material: string;
  instanceId: number | null;
  world: [number, number, number];
  pole: [number, number, number];
  corralejo: [number, number, number] | null;
  camera: [number, number, number];
  shotDataUrl?: string;
  shotFile?: string;
}

export interface HoverTarget {
  area: string;
  mesh: string;
  material: string;
  instanceId: number | null;
  world: [number, number, number];
  normal: [number, number, number];
  corralejo: [number, number, number] | null;
}

interface FeedbackState {
  pins: FeedbackPin[];
  hover: HoverTarget | null;
  activeId: string | null;
  saving: boolean;
  status: string | null;

  setHover(h: HoverTarget | null): void;
  addPin(p: Omit<FeedbackPin, 'id' | 'num' | 'action' | 'note'>): string;
  setPinShot(id: string, dataUrl: string): void;
  updatePin(id: string, patch: Partial<Pick<FeedbackPin, 'action' | 'note'>>): void;
  removePin(id: string): void;
  clearPins(): void;
  setActiveId(id: string | null): void;
  saveToDisk(): Promise<void>;
}

// ---------------------------------------------------------------- Corralejo local frame (exact match to planet_layout.py)
const CORR_X = 36.23466631435291;
const CORR_Y = -135.22961568046955;
const CORR_YAW_DEG = -165.0;

const CORR_BASIS = (() => {
  // Pole-chart (x, y) -> Blender unit vector c (x east, y north, z up)
  const d0 = Math.hypot(CORR_X, CORR_Y);
  const th0 = d0 / R;
  const k0 = d0 > 1e-9 ? Math.sin(th0) / d0 : 1 / R;
  const cx = CORR_X * k0;
  const cy = CORR_Y * k0;
  const cz = Math.cos(th0);
  // Rodrigues transport(c): rotates +Z to c along the great circle
  const hd = Math.hypot(cx, cy);
  const th = Math.atan2(hd, cz);
  const ax = hd > 1e-12 ? -cy / hd : 0;
  const ay = hd > 1e-12 ? cx / hd : 0;
  const co = Math.cos(th);
  const si = Math.sin(th);
  const Q = [
    [co + ax * ax * (1 - co), ax * ay * (1 - co), ay * si],
    [ay * ax * (1 - co), co + ay * ay * (1 - co), -ax * si],
    [-ay * si, ax * si, co],
  ] as const;
  const a = (CORR_YAW_DEG * Math.PI) / 180;
  const ca = Math.cos(a);
  const sa = Math.sin(a);
  return { Q, ca, sa };
})();

const r2 = (n: number) => Math.round(n * 100) / 100;

/** Convert Three.js world position to Corralejo local metres (cx, cy, cz), or null if far from Corralejo (>110 m). */
export function worldToCorralejo(p: Vector3): [number, number, number] | null {
  const rad = p.length();
  if (rad < 1e-3) return null;
  // Three.js (x east, y up, z south) -> Blender planet unit vector (x east, y north, z up)
  const dx = p.x / rad;
  const dy = -p.z / rad;
  const dz = p.y / rad;
  const { Q, ca, sa } = CORR_BASIS;
  // L_sphere = D @ Q  (row-vector multiplication = Q^T * D)
  const lx = dx * Q[0][0] + dy * Q[1][0] + dz * Q[2][0];
  const ly = dx * Q[0][1] + dy * Q[1][1] + dz * Q[2][1];
  const lz = dx * Q[0][2] + dy * Q[1][2] + dz * Q[2][2];
  const s = Math.acos(Math.max(-1, Math.min(1, lz))) * R;
  if (s > 110) return null;
  const h = Math.hypot(lx, ly);
  const k = h > 1e-12 ? s / h : 0;
  const ux = lx * k;
  const uy = ly * k;
  // Inverse yaw: [ux, uy] @ Rz[:2, :2] where Rz = [[ca, -sa], [sa, ca]]
  const cx = ux * ca + uy * sa;
  const cy = -ux * sa + uy * ca;
  return [r2(cx), r2(cy), r2(rad - R)];
}

export function worldToPoleTuple(p: Vector3): [number, number, number] {
  const l = worldToLocal(p);
  return [r2(l.x), r2(l.y), r2(l.z)];
}

export function formatSummaryText(pins: FeedbackPin[]): string {
  if (!pins.length) return 'Nessun oggetto selezionato.';
  const lines = ['Segnalazioni 3D (reports/feedback_pins.json):'];
  for (const p of pins) {
    const loc = p.corralejo
      ? `Corralejo (${p.corralejo[0]}, ${p.corralejo[1]}, z=${p.corralejo[2]})`
      : `Polo (${p.pole[0]}, ${p.pole[1]}, z=${p.pole[2]})`;
    const inst = p.instanceId !== null ? ` #inst${p.instanceId}` : '';
    const note = p.note.trim() ? ` — "${p.note.trim()}"` : '';
    lines.push(`#${p.num} [${p.action.toUpperCase()}] ${p.area} / ${p.mesh}${inst} @ ${loc}${note}`);
  }
  return lines.join('\n');
}

let seq = 1;

export const useFeedback = create<FeedbackState>((set, get) => ({
  pins: [],
  hover: null,
  activeId: null,
  saving: false,
  status: null,

  setHover: (hover) => set({ hover }),

  addPin: (data) => {
    const id = `pin_${Date.now()}_${seq++}`;
    const pins = get().pins;
    const num = pins.length ? Math.max(...pins.map((p) => p.num)) + 1 : 1;
    const pin: FeedbackPin = { ...data, id, num, action: 'togli', note: '' };
    set({ pins: [...pins, pin], activeId: id, status: null });
    return id;
  },

  setPinShot: (id, dataUrl) =>
    set((s) => ({
      pins: s.pins.map((p) => (p.id === id ? { ...p, shotDataUrl: dataUrl } : p)),
    })),

  updatePin: (id, patch) =>
    set((s) => ({
      pins: s.pins.map((p) => (p.id === id ? { ...p, ...patch } : p)),
      status: null,
    })),

  removePin: (id) =>
    set((s) => ({
      pins: s.pins.filter((p) => p.id !== id),
      activeId: s.activeId === id ? null : s.activeId,
      status: null,
    })),

  clearPins: () => set({ pins: [], activeId: null, status: null }),

  setActiveId: (activeId) => set({ activeId }),

  saveToDisk: async () => {
    const pins = get().pins;
    if (!pins.length) {
      set({ status: 'Clicca prima almeno un oggetto nella scena.' });
      return;
    }
    set({ saving: true, status: null });
    try {
      const res = await fetch('/__olw_feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ savedAt: new Date().toISOString(), pins }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const out = (await res.json()) as { file: string; count: number };
      try {
        await navigator.clipboard.writeText(formatSummaryText(pins));
      } catch {
        // Clipboard optional
      }
      set({ saving: false, status: `Salvate ${out.count} segnalazioni in ${out.file} (+ copiato negli appunti)` });
    } catch (e) {
      try {
        await navigator.clipboard.writeText(formatSummaryText(pins));
        set({ saving: false, status: 'Copiato negli appunti (salvataggio su file non disponibile).' });
      } catch {
        set({ saving: false, status: `Errore salvataggio: ${String(e)}` });
      }
    }
  },
}));
