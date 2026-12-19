import { useEffect, useRef } from 'react';
import type { Sequenza } from './teSequenza';
import './teHero.css';

/**
 * Hero page del te' di Bimbi: un filmato che avanza scorrendo. Prima parte = stile Cuore (scelto da Daniele il 18/12),
 * seconda parte = il primo video (scatola, filtro, tazza Breakfast) rifatto sul rosa, viola e rosso (19/12).
 * Si apre quando i fotogrammi sono gia' tutti scaricati (teSequenza.ts). Si rifanno con intro/hero/fotogrammi_stili.py
 * (fuori dal repository).
 */

type Testo = { a: number; b: number; pos: 'titolo' | 'sx' | 'dx'; righe: string[] };

// a/b = inizio e fine, in frazione della prima parte (Cuore); a negativo = gia' pieno all'apertura.
// Testi decisi da Daniele il 19/12.
const TESTI: Testo[] = [
  { a: -0.1, b: 0.09, pos: 'titolo', righe: ['Il tè', 'di Bimbi'] },
  { a: 0.13, b: 0.22, pos: 'sx', righe: ['Self', 'Time'] },
  { a: 0.76, b: 0.88, pos: 'dx', righe: ['Stay wild,', 'moon child.'] },
];

/** Il pulsante compare qui (frazione di tutto il filmato). */
const FINE_DA = 0.955;
/** Scorrimento per ogni secondo di filmato, in pixel di rotella e di dito. */
const PX_ROTELLA = 135;
const PX_DITO = 82;
/** Molla senza rimbalzo: piu' alta = piu' pronta, piu' bassa = piu' morbida. */
const MOLLA = 7.5;

function fade(p: number, a: number, b: number): number {
  const d = Math.min(0.02, (b - a) / 4);
  if (p <= a - d || p >= b + d) return 0;
  if (p < a + d) return (p - (a - d)) / (2 * d);
  if (p > b - d) return (b + d - p) / (2 * d);
  return 1;
}

type Props = { seq: Sequenza; pronto: boolean; progresso: number; attivo: boolean; onEntra: () => void };

export function TeHero({ seq, pronto, progresso, attivo, onEntra }: Props) {
  const rootRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const testiRef = useRef<(HTMLDivElement | null)[]>([]);
  const fineRef = useRef<HTMLDivElement>(null);
  const cueRef = useRef<HTMLDivElement>(null);
  const barRef = useRef<HTMLElement>(null);
  const prontoRef = useRef(pronto);
  prontoRef.current = pronto;
  const onEntraRef = useRef(onEntra);
  onEntraRef.current = onEntra;

  useEffect(() => {
    if (!attivo) return;
    const root = rootRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d', { alpha: false });
    if (!root || !canvas || !ctx) return;
    const { man } = seq;
    const ultimoF = man.n - 1;
    const parte = man.cuore / man.n;

    // Tutto in fotogrammi: si va verso un fotogramma intero, cosi' da fermi l'immagine e' una sola e nitida.
    let voluto = 0;
    let target = 0;
    let cur = 0;
    let vel = 0;
    let prima = 0;
    let raf = 0;
    let disegnato = -1;
    let applicato = -1;

    const resize = () => {
      const dpr = Math.min(2, window.devicePixelRatio || 1, 2560 / Math.max(1, root.clientWidth));
      canvas.width = Math.round(root.clientWidth * dpr);
      canvas.height = Math.round(root.clientHeight * dpr);
      ctx.imageSmoothingQuality = 'high';
      disegnato = -1;
    };

    const disegna = (f: number) => {
      const i = Math.min(ultimoF, Math.floor(f));
      const t = f - i;
      const A = seq.prendi(i);
      if (!A) return;
      const cw = canvas.width;
      const ch = canvas.height;
      // copre lo schermo (come object-fit: cover), senza zoom: resta nitido
      const s = Math.max(cw / man.w, ch / man.h);
      const dw = man.w * s;
      const dh = man.h * s;
      const x = (cw - dw) / 2;
      const y = (ch - dh) / 2;
      ctx.globalAlpha = 1;
      ctx.drawImage(A, x, y, dw, dh);
      if (t > 0.02 && seq.ha(i) && seq.ha(i + 1)) {
        ctx.globalAlpha = t;
        ctx.drawImage(seq.prendi(i + 1)!, x, y, dw, dh);
        ctx.globalAlpha = 1;
      }
    };

    const applica = (p: number) => {
      TESTI.forEach((tx, k) => {
        const el = testiRef.current[k];
        if (!el) return;
        const o = fade(p, tx.a * parte, tx.b * parte);
        el.style.opacity = String(o);
        el.style.transform = `translate3d(0, ${(1 - o) * 18}px, 0)`;
        el.style.visibility = o > 0.001 ? 'visible' : 'hidden';
      });
      const of = Math.max(0, Math.min(1, (p - FINE_DA) / 0.03));
      if (fineRef.current) {
        fineRef.current.style.opacity = String(of);
        fineRef.current.style.transform = `translate3d(0, ${(1 - of) * 18}px, 0)`;
        fineRef.current.style.pointerEvents = of > 0.6 ? 'auto' : 'none';
      }
      if (cueRef.current) cueRef.current.style.opacity = String(Math.max(0, 1 - p * 28));
      if (barRef.current) barRef.current.style.transform = `scaleX(${p})`;
    };

    const tick = (ora: number) => {
      const dt = prima ? Math.min(0.05, (ora - prima) / 1000) : 1 / 60;
      prima = ora;
      // molla a smorzamento critico, esatta per qualsiasi durata del fotogramma
      const x = cur - target;
      const c = vel + MOLLA * x;
      const e = Math.exp(-MOLLA * dt);
      cur = target + (x + c * dt) * e;
      vel = (vel - MOLLA * c * dt) * e;
      if (Math.abs(cur - target) < 0.01 && Math.abs(vel) < 0.05) {
        cur = target;
        vel = 0;
      }
      cur = Math.max(0, Math.min(ultimoF, cur));
      if (cur !== disegnato) {
        seq.guarda(cur, target - cur);
        disegna(cur);
        disegnato = cur;
      }
      if (cur !== applicato) {
        applica(cur / ultimoF);
        applicato = cur;
      }
      raf = requestAnimationFrame(tick);
    };

    /** ds = secondi di filmato. */
    const sposta = (ds: number) => {
      voluto = Math.max(0, Math.min(ultimoF, voluto + (ds * man.n) / man.s));
      target = Math.round(voluto);
    };
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const px = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1);
      sposta(Math.max(-400, Math.min(400, px)) / PX_ROTELLA);
    };
    let ty = 0;
    let tt = 0;
    let tv = 0;
    const onTouchStart = (e: TouchEvent) => {
      if (!e.touches[0]) return;
      ty = e.touches[0].clientY;
      tt = e.timeStamp;
      tv = 0;
    };
    const onTouchMove = (e: TouchEvent) => {
      if (!e.touches[0]) return;
      e.preventDefault();
      const dy = ty - e.touches[0].clientY;
      const dt = Math.max(1, e.timeStamp - tt);
      ty = e.touches[0].clientY;
      tt = e.timeStamp;
      tv = tv * 0.6 + (dy / dt) * 0.4;
      sposta(dy / PX_DITO);
    };
    const onTouchEnd = (e: TouchEvent) => {
      // slancio: alzando il dito in corsa il filmato prosegue un po'
      if (e.timeStamp - tt < 80) sposta((Math.max(-3, Math.min(3, tv)) * 260) / PX_DITO);
      tv = 0;
    };
    const onKey = (e: KeyboardEvent) => {
      if (['ArrowDown', 'PageDown', ' '].includes(e.key)) sposta(2);
      else if (['ArrowUp', 'PageUp'].includes(e.key)) sposta(-2);
      else if (e.key === 'Enter' && target / ultimoF >= FINE_DA && prontoRef.current) onEntraRef.current();
      else return;
      e.preventDefault();
    };

    resize();
    seq.onPronta = () => {
      disegnato = -1;
    };
    window.addEventListener('resize', resize);
    root.addEventListener('wheel', onWheel, { passive: false });
    root.addEventListener('touchstart', onTouchStart, { passive: true });
    root.addEventListener('touchmove', onTouchMove, { passive: false });
    root.addEventListener('touchend', onTouchEnd, { passive: true });
    window.addEventListener('keydown', onKey);
    raf = requestAnimationFrame(tick);

    return () => {
      seq.onPronta = null;
      cancelAnimationFrame(raf);
      window.removeEventListener('resize', resize);
      root.removeEventListener('wheel', onWheel);
      root.removeEventListener('touchstart', onTouchStart);
      root.removeEventListener('touchmove', onTouchMove);
      root.removeEventListener('touchend', onTouchEnd);
      window.removeEventListener('keydown', onKey);
    };
  }, [attivo, seq]);

  const pct = Math.round(Math.min(1, progresso) * 100);
  return (
    <div className="te-hero" ref={rootRef}>
      <canvas ref={canvasRef} />
      <div className="te-velo" />
      <header className="te-top">
        <span>Il tè di Bimbi</span>
        <i className="te-bar"><b ref={barRef} /></i>
      </header>
      {TESTI.map((t, k) => (
        <div
          key={k}
          className={`te-testo te-${t.pos}`}
          ref={(el) => {
            testiRef.current[k] = el;
          }}
        >
          {t.pos === 'titolo' ? (
            <h1>
              {t.righe[0]}
              <br />
              {t.righe[1]}
            </h1>
          ) : (
            t.righe.map((r, j) => <p key={j} className="te-riga">{r}</p>)
          )}
        </div>
      ))}
      <div className="te-cue" ref={cueRef}>
        <span>Scorri</span>
        <i />
      </div>
      <div className="te-fine" ref={fineRef}>
        <p className="te-piccolo">Il nostro piccolo mondo</p>
        <button type="button" disabled={!pronto} onClick={() => pronto && onEntra()}>
          {pronto ? 'Entra' : `Sto preparando il mondo… ${pct}%`}
        </button>
      </div>
    </div>
  );
}
