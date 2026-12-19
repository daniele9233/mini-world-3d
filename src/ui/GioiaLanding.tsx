import { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';
import { mountGioiaPortrait, type GioiaPortraitController } from './gioiaPortrait';
import { useCopertura } from '../store/copertura';
import { useGame } from '../store/game';
import { TeCarica } from './TeCarica';
import { TeHero } from './TeHero';
import { scaricaSequenza, type Sequenza } from './teSequenza';
import './gioiaLanding.css';

const TE_BASE = '/intro/te/bimbi/';
/** Il mondo, una volta pronto, disegna ancora per questo tempo (le texture vanno sulla scheda video), poi si ferma. */
const RODAGGIO_MS = 1200;
/** Oltre questo tempo la pagina del te' si apre anche se il mondo non e' pronto (finisce di caricare dietro)... */
const APRE_COMUNQUE_MS = 120_000;
/** ...e oltre questo si puo' entrare comunque. */
const ENTRA_COMUNQUE_MS = 240_000;

const SMILE_LINES = [
  'Eccolo, quel sorriso.',
  'Fedele, curiosa e zero filtri.',
  'Scorri giù per il resto.',
];

function shouldSkipLanding(): boolean {
  if (typeof window === 'undefined') return true;
  const q = new URLSearchParams(window.location.search);
  return q.get('auto') === '1' || q.get('intro') === '0';
}

export function GioiaLanding() {
  const skipLanding = shouldSkipLanding();
  const [splashDone, setSplashDone] = useState(false);
  const [waiting, setWaiting] = useState(true);
  const [attesaPronta, setAttesaPronta] = useState(false);
  const [seq, setSeq] = useState<Sequenza | null>(null);
  const [aperta, setAperta] = useState(false);
  const [carico, setCarico] = useState(0);
  const entraRef = useRef<() => void>(() => {});
  const loadProgress = useGame((s) => s.loadProgress);
  const [entered, setEntered] = useState(false);
  const [quoteText, setQuoteText] = useState('');
  const [quoteVisible, setQuoteVisible] = useState(false);

  const stageRef = useRef<HTMLDivElement>(null);
  const splashVidRef = useRef<HTMLVideoElement>(null);
  const splashFillRef = useRef<HTMLDivElement>(null);
  const layerAvatarRef = useRef<HTMLDivElement>(null);
  const hubRef = useRef<HTMLDivElement>(null);
  const hubTitleRef = useRef<HTMLHeadingElement>(null);
  const avatarRef = useRef<HTMLElement>(null);
  const replayTopRef = useRef<HTMLButtonElement>(null);
  const bottomCueRef = useRef<HTMLDivElement>(null);
  const irisRingRef = useRef<HTMLDivElement>(null);

  const portraitRef = useRef<GioiaPortraitController | null>(null);
  const splashClosedRef = useRef(false);
  const enteredRef = useRef(false);
  const targetPRef = useRef(0);
  const currentPRef = useRef(0);
  const portraitActiveRef = useRef(true);
  const quoteTimerRef = useRef<number>(0);

  useEffect(() => {
    if (skipLanding) return;
    useCopertura.setState({ coperta: true });

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const avatarEl = avatarRef.current;
    if (!avatarEl) return;

    const portrait = mountGioiaPortrait(avatarEl, {
      posesUrl: '/intro/gioia-poses.json',
      trackElement: window,
      clickElement: avatarEl,
      onSmile(count) {
        setQuoteText(SMILE_LINES[(count - 1) % SMILE_LINES.length]!);
        setQuoteVisible(true);
        window.clearTimeout(quoteTimerRef.current);
        quoteTimerRef.current = window.setTimeout(() => setQuoteVisible(false), 2200);
      },
    });
    portrait.pause();
    portraitRef.current = portrait;

    const closeSplash = () => {
      if (splashClosedRef.current) return;
      splashClosedRef.current = true;
      splashVidRef.current?.pause();
      useCopertura.setState({ ferma: false, coperta: false });
      setSplashDone(true);
      portrait.resume();
      portraitActiveRef.current = true;
      if (hubTitleRef.current) {
        gsap.fromTo(hubTitleRef.current, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.9, ease: 'power3.out' });
      }
      if (avatarRef.current) {
        gsap.fromTo(avatarRef.current, { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1, duration: 0.95, delay: 0.08, ease: 'power3.out' });
      }
    };

    const vid = splashVidRef.current;
    const onTimeUpdate = () => {
      if (!vid || !vid.duration) return;
      const p = vid.currentTime / vid.duration;
      if (splashFillRef.current) {
        splashFillRef.current.style.transform = `scaleX(${Math.min(1, p)})`;
      }
      if (vid.currentTime >= vid.duration - 0.35) {
        closeSplash();
      }
    };
    const onEnded = () => closeSplash();

    // Prima il caricamento (TeCarica): filmato del te', video e piazza. Poi la pagina del te', con il mondo
    // fermo dietro (Daniele, 19/12); intanto arrivano in sottofondo le altre zone e le texture piene (world/zone.ts).
    const t0 = performance.now();
    const annulla = new AbortController();
    let attesaTimer = 0;
    let vivo = true;
    let te = 0;
    let filmato: Sequenza | null = null;
    let senzaFilmato = false;
    let massimo = 0;
    let mondoDa = 0;
    let aperto = false;
    const startVideo = () => {
      if (!vid) return closeSplash();
      vid.play().catch(closeSplash);
    };
    const entra = () => {
      entraRef.current = () => {};
      setWaiting(false);
      // Il mondo riparte dietro il video: le zone arrivate entrano in scena adesso, non visto.
      useCopertura.setState({ ferma: false });
      if (reduceMotion) closeSplash();
      else startVideo();
    };
    const apri = async () => {
      aperto = true;
      if (!filmato || reduceMotion) return entra();
      await filmato.prepara();
      if (vivo) {
        setSeq(filmato);
        setAperta(true);
      }
    };
    const controllaAttesa = () => {
      const dt = performance.now() - t0;
      const g = useGame.getState();
      const mondo = g.phase !== 'loading';
      const video = !vid || vid.readyState >= 4 ? 1 : 0;
      if (mondo && !mondoDa) mondoDa = performance.now();
      const pronto = mondoDa > 0 && performance.now() - mondoDa > RODAGGIO_MS && video === 1;
      const tePronto = !!filmato || senzaFilmato;
      massimo = Math.max(massimo, 0.2 * te + 0.02 * video + 0.7 * g.loadProgress + (mondo ? 0.08 : 0));
      setCarico(pronto && tePronto ? 1 : Math.min(0.99, Math.round(massimo * 100) / 100));
      if (pronto && !useCopertura.getState().ferma) useCopertura.setState({ ferma: true });
      if (!aperto && tePronto && (pronto || dt > APRE_COMUNQUE_MS)) void apri();
      // Si prosegue solo premendo (Daniele, 18/12).
      if (tePronto && (pronto || dt > ENTRA_COMUNQUE_MS)) {
        setAttesaPronta(true);
        return;
      }
      attesaTimer = window.setTimeout(controllaAttesa, 120);
    };
    entraRef.current = entra;
    scaricaSequenza(TE_BASE, (f) => (te = f), annulla.signal).then(
      (s) => {
        if (vivo) filmato = s;
        else s.chiudi();
      },
      (e: unknown) => {
        if (!vivo) return;
        console.warn('[olw] tea page not available', e);
        te = 1;
        senzaFilmato = true;
      },
    );

    if (vid) {
      vid.addEventListener('timeupdate', onTimeUpdate);
      vid.addEventListener('ended', onEnded);
    }
    controllaAttesa();

    const applyProgress = (p: number) => {
      const k = Math.max(0, Math.min(1, p));
      const uiFade = Math.max(0, 1 - k * 3.0);
      if (bottomCueRef.current) bottomCueRef.current.style.opacity = String(uiFade);
      if (replayTopRef.current) {
        replayTopRef.current.style.opacity = String(uiFade);
        replayTopRef.current.style.pointerEvents = uiFade > 0.1 ? 'auto' : 'none';
      }

      if (splashClosedRef.current && !portraitActiveRef.current && k < 0.85) {
        portraitActiveRef.current = true;
        portrait.resume();
      } else if (portraitActiveRef.current && k >= 0.85) {
        portraitActiveRef.current = false;
        portrait.pause();
      }

      const avatarAlpha = Math.max(0, 1 - Math.max(0, (k - 0.16) / 0.72));
      if (layerAvatarRef.current) {
        layerAvatarRef.current.style.opacity = String(avatarAlpha);
        layerAvatarRef.current.style.visibility = avatarAlpha > 0.01 ? 'visible' : 'hidden';
        layerAvatarRef.current.style.pointerEvents = avatarAlpha > 0.2 ? 'auto' : 'none';
      }
      if (hubRef.current) {
        hubRef.current.style.transform = `scale(${1 + k * 0.22})`;
      }
      if (hubTitleRef.current) {
        hubTitleRef.current.style.opacity = String(Math.max(0, 1 - k * 1.55));
      }

      const ringPulse = Math.sin(k * Math.PI);
      if (irisRingRef.current) {
        irisRingRef.current.style.opacity = String(ringPulse * 0.45);
        irisRingRef.current.style.clipPath = `circle(${k * 135}% at 50% 44%)`;
      }
    };

    let rafId = 0;
    const tick = () => {
      const target = targetPRef.current;
      let cur = currentPRef.current;
      const diff = target - cur;
      if (Math.abs(diff) < 0.0015) {
        cur = target;
      } else {
        cur += diff * 0.12;
      }
      currentPRef.current = cur;
      applyProgress(cur);

      if (!enteredRef.current && cur >= 0.96 && target >= 0.96) {
        enteredRef.current = true;
        portraitActiveRef.current = false;
        portrait.pause();
        setEntered(true);
      }
      rafId = requestAnimationFrame(tick);
    };
    rafId = requestAnimationFrame(tick);

    const stageEl = stageRef.current;
    let touchStartY = 0;
    const onWheel = (e: WheelEvent) => {
      if (enteredRef.current || !splashClosedRef.current) return;
      e.preventDefault();
      e.stopPropagation();
      targetPRef.current = Math.max(0, Math.min(1, targetPRef.current + e.deltaY / 900));
    };
    const onTouchStart = (e: TouchEvent) => {
      if (e.touches[0]) touchStartY = e.touches[0].clientY;
    };
    const onTouchMove = (e: TouchEvent) => {
      if (enteredRef.current || !splashClosedRef.current || !e.touches[0]) return;
      e.preventDefault();
      e.stopPropagation();
      const dy = touchStartY - e.touches[0].clientY;
      touchStartY = e.touches[0].clientY;
      targetPRef.current = Math.max(0, Math.min(1, targetPRef.current + dy / 500));
    };

    if (stageEl) {
      stageEl.addEventListener('wheel', onWheel, { passive: false });
      stageEl.addEventListener('touchstart', onTouchStart, { passive: true });
      stageEl.addEventListener('touchmove', onTouchMove, { passive: false });
    }

    return () => {
      vivo = false;
      annulla.abort();
      filmato?.chiudi();
      useCopertura.setState({ ferma: false, coperta: false });
      cancelAnimationFrame(rafId);
      window.clearTimeout(attesaTimer);
      window.clearTimeout(quoteTimerRef.current);
      if (vid) {
        vid.removeEventListener('timeupdate', onTimeUpdate);
        vid.removeEventListener('ended', onEnded);
      }
      if (stageEl) {
        stageEl.removeEventListener('wheel', onWheel);
        stageEl.removeEventListener('touchstart', onTouchStart);
        stageEl.removeEventListener('touchmove', onTouchMove);
      }
      portrait.destroy();
      portraitRef.current = null;
    };
  }, [skipLanding]);

  // Entrati: i fotogrammi del te' non servono piu', si libera la memoria quando la pagina e' sparita.
  useEffect(() => {
    if (waiting || !seq) return;
    const t = window.setTimeout(() => {
      seq.chiudi();
      setSeq(null);
    }, 1200);
    return () => window.clearTimeout(t);
  }, [waiting, seq]);

  if (skipLanding) return null;

  const handleSkipSplash = () => {
    if (splashClosedRef.current) return;
    splashClosedRef.current = true;
    splashVidRef.current?.pause();
    useCopertura.setState({ ferma: false, coperta: false });
    setSplashDone(true);
    portraitRef.current?.resume();
    portraitActiveRef.current = true;
    if (hubTitleRef.current) {
      gsap.fromTo(hubTitleRef.current, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.9, ease: 'power3.out' });
    }
    if (avatarRef.current) {
      gsap.fromTo(avatarRef.current, { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1, duration: 0.95, delay: 0.08, ease: 'power3.out' });
    }
  };

  const handleReplayIntro = () => {
    useCopertura.setState({ coperta: true });
    splashClosedRef.current = false;
    enteredRef.current = false;
    targetPRef.current = 0;
    currentPRef.current = 0;
    setEntered(false);
    setSplashDone(false);
    portraitRef.current?.pause();
    portraitRef.current?.clearOverrideTarget();
    portraitActiveRef.current = false;
    if (splashFillRef.current) splashFillRef.current.style.transform = 'scaleX(0)';
    const vid = splashVidRef.current;
    if (vid) {
      vid.currentTime = 0;
      vid.play().catch(handleSkipSplash);
    }
  };

  const handleEnterWorld = () => {
    targetPRef.current = 1;
  };

  const handleBackToGioia = () => {
    enteredRef.current = false;
    setEntered(false);
    targetPRef.current = 0;
    portraitActiveRef.current = true;
    portraitRef.current?.resume();
  };

  return (
    <div className="gioia-landing">
      {/* ACT 0: Native 4K Intro Splash */}
      <div className={`gioia-splash${splashDone ? ' done' : ''}`}>
        <video
          ref={splashVidRef}
          src="/intro/intro_claude_gioia_1080p.mp4"
          muted
          playsInline
          preload="auto"
        />
        <button className="gioia-splash-skip" type="button" onClick={handleSkipSplash}>
          Salta
        </button>
        <div className="gioia-splash-bar">
          <div className="gioia-splash-fill" ref={splashFillRef} />
        </div>
      </div>

      {/* Prima di tutto: il caricamento, poi la hero page del te' */}
      <div className={`gioia-attesa${waiting ? '' : ' done'}`} aria-hidden={!waiting}>
        {seq && (
          <TeHero
            seq={seq}
            attivo={waiting}
            pronto={attesaPronta}
            progresso={loadProgress}
            onEntra={() => entraRef.current()}
          />
        )}
        <TeCarica progresso={carico} via={aperta} />
      </div>

      {/* ACT 1: Interactive GIOIA Avatar Hero revealing Our Little World on scroll */}
      <div
        className={`gioia-hero-stage${entered ? ' is-entered' : ''}`}
        ref={stageRef}
        aria-hidden={entered}
      >
        <div className="gioia-layer-avatar" ref={layerAvatarRef}>
          <div className="gioia-hub" ref={hubRef}>
            <button
              className="gioia-replay-top"
              ref={replayTopRef}
              type="button"
              onMouseEnter={() => portraitRef.current?.setOverrideTarget(0, -1)}
              onMouseLeave={() => portraitRef.current?.clearOverrideTarget()}
              onClick={handleReplayIntro}
            >
              ↑ Rivedi il prompt iniziale
            </button>
            <h1 className="gioia-hub-title" ref={hubTitleRef}>
              GIOIA
            </h1>
            <figure className="gioia-hub-avatar" ref={avatarRef} title="Cliccala">
              <canvas />
            </figure>
            <div className="gioia-bottom-cue" ref={bottomCueRef}>
              <p className={`gioia-smile-quote${quoteVisible ? ' visible' : ''}`}>{quoteText}</p>
              <button className="gioia-scroll-hint" type="button" onClick={handleEnterWorld}>
                <span>Scorri</span>
                <span className="gioia-scroll-hairline" />
              </button>
            </div>
          </div>
        </div>
        <div className="gioia-iris-ring" ref={irisRingRef} />
      </div>

      {/* Return pill visible once inside Our Little World */}
      <button
        className={`gioia-back-btn${entered ? ' visible' : ''}`}
        type="button"
        onClick={handleBackToGioia}
      >
        ↑ Torna a GIOIA
      </button>
    </div>
  );
}
