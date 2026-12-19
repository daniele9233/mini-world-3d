/**
 * Fotogrammi della pagina del te'. Stanno tutti in un file solo (public/intro/te/bimbi/frames.bin, webp uno dietro
 * l'altro; posizioni in manifest.json): una richiesta invece di centinaia, scaricata per intero prima di aprire la
 * pagina. Si decodificano fuori dal filo principale, solo quelli intorno al punto in cui si e': scorrere non aspetta
 * mai la rete ne' una decodifica.
 */

export type Manifest = {
  n: number;
  w: number;
  h: number;
  /** Fotogrammi della prima parte (Cuore): i testi sono riferiti a questa. */
  cuore: number;
  /** Secondi di filmato: danno la lunghezza dello scorrimento. */
  s: number;
  /** n + 1 posizioni in frames.bin. */
  off: number[];
};

const INSIEME = 4;

export class Sequenza {
  private readonly pronte = new Map<number, ImageBitmap>();
  private readonly inCorso = new Set<number>();
  private readonly avanti: number;
  private readonly dietro: number;
  private centro = 0;
  private verso = 1;
  private chiusa = false;
  /** Chiamata quando arriva un fotogramma vicino a quello che si sta guardando. */
  onPronta: (() => void) | null = null;

  constructor(
    readonly man: Manifest,
    private dati: Blob | null,
  ) {
    // Sul telefono meno fotogrammi in memoria (circa 6 MB l'uno).
    const piccolo = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches;
    this.avanti = piccolo ? 14 : 26;
    this.dietro = piccolo ? 5 : 9;
  }

  /** Sposta la finestra intorno al fotogramma f (verso = direzione dello scorrimento). */
  guarda(f: number, verso: number): void {
    this.centro = Math.round(f);
    if (verso) this.verso = verso > 0 ? 1 : -1;
    const da = this.centro - (this.verso > 0 ? this.dietro : this.avanti);
    const a = this.centro + (this.verso > 0 ? this.avanti : this.dietro);
    for (const [i, b] of this.pronte) {
      if (i < da - 4 || i > a + 4) {
        b.close();
        this.pronte.delete(i);
      }
    }
    this.riempi();
  }

  /** Il fotogramma i, o il piu' vicino gia' pronto. */
  prendi(i: number): ImageBitmap | null {
    const b = this.pronte.get(i);
    if (b) return b;
    let meglio: ImageBitmap | null = null;
    let d = Infinity;
    for (const [k, v] of this.pronte) {
      if (Math.abs(k - i) < d) {
        d = Math.abs(k - i);
        meglio = v;
      }
    }
    return meglio;
  }

  ha(i: number): boolean {
    return this.pronte.has(i);
  }

  /** I primi fotogrammi, prima di aprire la pagina. */
  async prepara(): Promise<void> {
    this.guarda(0, 1);
    const fine = performance.now() + 4000;
    while (!this.chiusa && this.pronte.size < Math.min(10, this.man.n) && performance.now() < fine) {
      await new Promise((r) => setTimeout(r, 30));
    }
  }

  chiudi(): void {
    this.chiusa = true;
    this.onPronta = null;
    for (const b of this.pronte.values()) b.close();
    this.pronte.clear();
    this.dati = null;
  }

  private prossimo(): number {
    const { n } = this.man;
    for (let k = 0; k <= this.avanti; k++) {
      const i = this.centro + k * this.verso;
      if (i >= 0 && i < n && !this.pronte.has(i) && !this.inCorso.has(i)) return i;
      const j = this.centro - k * this.verso;
      if (k <= this.dietro && j >= 0 && j < n && !this.pronte.has(j) && !this.inCorso.has(j)) return j;
    }
    return -1;
  }

  private riempi(): void {
    while (!this.chiusa && this.dati && this.inCorso.size < INSIEME) {
      const i = this.prossimo();
      if (i < 0) return;
      this.inCorso.add(i);
      const { off } = this.man;
      createImageBitmap(this.dati.slice(off[i]!, off[i + 1]!, 'image/webp'))
        .then((b) => {
          this.inCorso.delete(i);
          if (this.chiusa) {
            b.close();
            return;
          }
          this.pronte.set(i, b);
          if (Math.abs(i - this.centro) <= 1) this.onPronta?.();
          this.riempi();
        })
        .catch(() => {
          this.inCorso.delete(i);
        });
    }
  }
}

/** Scarica tutto il filmato. onProgress riceve 0..1. */
export async function scaricaSequenza(base: string, onProgress: (f: number) => void, segnale: AbortSignal): Promise<Sequenza> {
  const r = await fetch(`${base}manifest.json`, { signal: segnale });
  const man = (await r.json()) as Manifest;
  const tot = man.off[man.n]!;
  const f = await fetch(`${base}frames.bin`, { signal: segnale });
  if (!f.ok || !f.body) throw new Error('fotogrammi del te\' non trovati');
  const pezzi: BlobPart[] = [];
  let letti = 0;
  const lettore = f.body.getReader();
  for (;;) {
    const { done, value } = await lettore.read();
    if (done) break;
    pezzi.push(value);
    letti += value.length;
    onProgress(Math.min(1, letti / tot));
  }
  if (letti < tot) throw new Error('fotogrammi del te\' incompleti');
  return new Sequenza(man, new Blob(pezzi));
}
