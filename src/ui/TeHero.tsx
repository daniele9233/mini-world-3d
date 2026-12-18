import { useEffect, useRef } from 'react';
import './teHero.css';

/**
 * Hero page del te' di Gioia, stile Cuore (scelto da Daniele il 18/12): sequenza di fotogrammi
 * (public/intro/te/cuore/) che avanza scorrendo, con i testi del suo rito. Fa anche da attesa: il mondo 3D
 * e il video caricano dietro e il pulsante finale si accende solo quando sono pronti.
 * I fotogrammi si rifanno con intro/hero/fotogrammi_stili.py (fuori dal repository).
 */

type Manifest = { n: number; w: number; h: number; ext: string };

type Testo = { a: number; b: number; pos: 'centro' | 'sx' | 'dx'; righe: string[]; piccolo?: string };

const BASE = '/intro/te/cuore/';

// a/b = inizio e fine (0..1 dello scorrimento). Solo cose che si vedono nelle foto del suo te'.
const TESTI: Testo[] = [
  { a: 0.0, b: 0.08, pos: 'centro', piccolo: 'Un rito piccolo', righe: ['Il tè di Gioia'] },
  { a: 0.12, b: 0.21, pos: 'sx', righe: ['Un cuore', 'rosso.'] },
  { a: 0.29, b: 0.43, pos: 'dx', piccolo: 'Tè cinese', righe: ['Al gelsomino.'] },
  { a: 0.52, b: 0.66, pos: 'sx', righe: ['Dentro', 'la tazza.'] },
  { a: 0.76, b: 0.88, pos: 'dx', righe: ['Stay wild,', 'moon child.'] },
];

const FINE_DA = 0.93;

function fade(p: number, a: number, b: number): number {
  const d = Math.min(0.035, (b - a) / 4);
  if (p <= a - d || p >= b + d) return 0;
  if (p < a + d) return (p - (a - d)) / (2 * d);
  if (p > b - d) return ((b + d) - p) / (2 * d);
  return 1;
}

type Props = { pronto: boolean; progresso: number; attivo: boolean; onEntra: () => void };

export function TeHero({ pronto, progresso, attivo, onEntra }: Props) {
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
    if (!root || !canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const testi = TESTI;
    const base = BASE;

    let vivo = true;
    let man: Manifest | null = null;
    let imgs: (HTMLImageElement | null)[] = [];
    let target = 0;
    let cur = 0;
    let raf = 0;
    let ultimo = -1;

    const resize = () => {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.round(root.clientWidth * dpr);
      canvas.height = Math.round(root.clientHeight * dpr);
      ctx.imageSmoothingQuality = 'high';
      ultimo = -1;
    };

    const caricata = (i: number): HTMLImageElement | null => {
      for (let k = i; k >= 0; k--) {
        const im = imgs[k];
        if (im && im.complete && im.naturalWidth) return im;
      }
      return null;
    };

    const disegna = (f: number) => {
      if (!man) return;
      const i = Math.floor(f);
      const t = f - i;
      const A = caricata(i);
      if (!A) return;
      const B = t > 0.02 && i + 1 < man.n ? imgs[i + 1] : null;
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
      if (B && B.complete && B.naturalWidth) {
        ctx.globalAlpha = t;
        ctx.drawImage(B, x, y, dw, dh);
        ctx.globalAlpha = 1;
      }
    };

    const applica = (p: number) => {
      testi.forEach((tx, k) => {
        const el = testiRef.current[k];
        if (!el) return;
        const o = fade(p, tx.a, tx.b);
        el.style.opacity = String(o);
        el.style.transform = `translateY(${(1 - o) * 18}px)`;
        el.style.visibility = o > 0.001 ? 'visible' : 'hidden';
      });
      const of = Math.max(0, Math.min(1, (p - FINE_DA) / 0.05));
      if (fineRef.current) {
        fineRef.current.style.opacity = String(of);
        fineRef.current.style.transform = `translateY(${(1 - of) * 18}px)`;
        fineRef.current.style.pointerEvents = of > 0.6 ? 'auto' : 'none';
      }
      if (cueRef.current) cueRef.current.style.opacity = String(Math.max(0, 1 - p * 14));
      if (barRef.current) barRef.current.style.transform = `scaleX(${p})`;
    };

    const tick = () => {
      const d = target - cur;
      cur = Math.abs(d) < 0.0004 ? target : cur + d * 0.085;
      if (man) {
        const f = cur * (man.n - 1);
        if (Math.abs(f - ultimo) > 0.01) {
          disegna(f);
          ultimo = f;
        }
      }
      applica(cur);
      raf = requestAnimationFrame(tick);
    };

    const sposta = (dp: number) => {
      target = Math.max(0, Math.min(1, target + dp));
    };
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      sposta(e.deltaY / 4200);
    };
    let ty = 0;
    const onTouchStart = (e: TouchEvent) => {
      if (e.touches[0]) ty = e.touches[0].clientY;
    };
    const onTouchMove = (e: TouchEvent) => {
      if (!e.touches[0]) return;
      e.preventDefault();
      const dy = ty - e.touches[0].clientY;
      ty = e.touches[0].clientY;
      sposta(dy / 2600);
    };
    const onKey = (e: KeyboardEvent) => {
      if (['ArrowDown', 'PageDown', ' '].includes(e.key)) sposta(0.06);
      else if (['ArrowUp', 'PageUp'].includes(e.key)) sposta(-0.06);
      else if (e.key === 'Enter' && target >= FINE_DA && prontoRef.current) onEntraRef.current();
      else return;
      e.preventDefault();
    };

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    resize();
    window.addEventListener('resize', resize);
    root.addEventListener('wheel', onWheel, { passive: false });
    root.addEventListener('touchstart', onTouchStart, { passive: true });
    root.addEventListener('touchmove', onTouchMove, { passive: false });
    window.addEventListener('keydown', onKey);
    raf = requestAnimationFrame(tick);

    // fotogrammi: prima il primo, poi in ordine, 6 alla volta
    fetch(base + 'manifest.json')
      .then((r) => r.json())
      .then((m: Manifest) => {
        if (!vivo) return;
        man = m;
        imgs = new Array(m.n).fill(null);
        let prossimo = 0;
        const url = (i: number) => `${base}f_${String(i + 1).padStart(4, '0')}.${m.ext}`;
        const avvia = () => {
          if (!vivo || prossimo >= m.n) return;
          const i = prossimo++;
          const im = new Image();
          im.decoding = 'async';
          im.onload = im.onerror = () => {
            if (i <= Math.ceil(cur * (m.n - 1)) + 1) ultimo = -1;
            avvia();
          };
          im.src = url(i);
          imgs[i] = im;
        };
        for (let k = 0; k < 6; k++) avvia();
      })
      .catch(() => {});

    return () => {
      vivo = false;
      cancelAnimationFrame(raf);
      window.removeEventListener('resize', resize);
      root.removeEventListener('wheel', onWheel);
      root.removeEventListener('touchstart', onTouchStart);
      root.removeEventListener('touchmove', onTouchMove);
      window.removeEventListener('keydown', onKey);
    };
  }, [attivo]);

  const pct = Math.round(Math.min(1, progresso) * 100);
  return (
    <div className="te-hero te-s-cuore" ref={rootRef}>
      <canvas ref={canvasRef} />
      <div className="te-velo" />
      <header className="te-top">
        <span>Il tè di Gioia</span>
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
          {t.piccolo && <p className="te-piccolo">{t.piccolo}</p>}
          {k === 0 ? <h1>{t.righe[0]}</h1> : t.righe.map((r, j) => <p key={j} className="te-riga">{r}</p>)}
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
