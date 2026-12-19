// The far places of the planet arrive in the background, after the piazza (which is what the loading page waits for).
import * as THREE from 'three';
import { create } from 'zustand';
import type { StaticFile } from './planetLayout';

export type Zona = 'corralejo' | 'roma_campo_di_mare' | 'roma_mangiatoia' | 'roma_juvenia' | 'roma_porta_di_roma';
/** In order of arrival: the first two face the title screen. */
const ORDINE: Zona[] = ['corralejo', 'roma_campo_di_mare', 'roma_mangiatoia', 'roma_juvenia', 'roma_porta_di_roma'];
const LUOGHI: Record<string, Zona> = { roma: 'roma_mangiatoia', juvenia: 'roma_juvenia', porta_di_roma: 'roma_porta_di_roma', campo_di_mare: 'roma_campo_di_mare', campo_di_mare_mare: 'roma_campo_di_mare', carmen: 'corralejo', maritima: 'corralejo', tapas: 'corralejo', dune: 'corralejo' };

/** The place a file of planet.json belongs to; null for what is needed from the start (roads and reserved plots). */
export const zonaDi = (file: string): Zona | null => ORDINE.find(z => file.startsWith(z)) ?? null;

interface Stato { totale: number; arrivati: number; mancano: Partial<Record<Zona, number>>; prima: Zona | null }
export const useZone = create<Stato>(() => ({ totale: 0, arrivati: 0, mancano: {}, prima: null }));
/** Whether a destination (id of WORLD_PLACES) can be visited. */
export const arrivata = (mancano: Stato['mancano'], luogo: string): boolean => { const z = LUOGHI[luogo]; return !z || !mancano[z]; };
/** Someone wants to go there: its files come next. */
export const chiedi = (luogo: string): void => useZone.setState({ prima: LUOGHI[luogo] ?? null });

/** Downloads the far districts two at a time and keeps them until the world takes them (one at a time, between frames). */
export class Arrivi {
  private coda: StaticFile[]; private pronti: { zona: Zona; gruppo: THREE.Group | null }[] = []; private ultimo = -1e3; private inViaggio = 0; fermo = false;
  constructor(files: StaticFile[], private carica: (f: StaticFile) => Promise<THREE.Group | null>) {
    this.coda = files; const mancano: Stato['mancano'] = {};
    for (const f of files) { const z = zonaDi(f.name)!; mancano[z] = (mancano[z] ?? 0) + 1; }
    useZone.setState({ totale: files.length, arrivati: 0, mancano, prima: null });
  }
  get finito() { return !this.coda.length && !this.inViaggio && !this.pronti.length; }
  private prossimo(): StaticFile | undefined {
    const prima = useZone.getState().prima, voto = (f: StaticFile) => { const z = zonaDi(f.name)!; return z === prima ? -1 : ORDINE.indexOf(z); };
    let i = 0; this.coda.forEach((f, k) => { if (voto(f) < voto(this.coda[i]!)) i = k; });
    return this.coda.splice(i, 1)[0];
  }
  async avvia(insieme = 2): Promise<void> {
    await Promise.all(Array.from({ length: insieme }, async () => {
      for (let f = this.prossimo(); f && !this.fermo; f = this.prossimo()) {
        this.inViaggio++; const gruppo = await this.carica(f).catch(e => { console.warn('[olw] district not available', f!.name, e); return null; });
        this.inViaggio--; this.pronti.push({ zona: zonaDi(f.name)!, gruppo });
      }
    }));
  }
  /** Called every frame with performance.now() (the clock of the scene restarts after a pause): a district that is ready, at most one every 0.1 s. */
  prendi(t: number): THREE.Group | null {
    if (!this.pronti.length || t - this.ultimo < 100) return null;
    this.ultimo = t; const { zona, gruppo } = this.pronti.shift()!;
    useZone.setState(s => ({ arrivati: s.arrivati + 1, mancano: { ...s.mancano, [zona]: s.mancano[zona]! - 1 } }));
    return gruppo;
  }
}
