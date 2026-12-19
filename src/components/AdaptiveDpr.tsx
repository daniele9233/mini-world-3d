/**
 * Pixel ratio = preset maximum, lowered while the 95th percentile of the frame time stays above 18 ms for 3 s
 * (never below 0.75), raised again slowly when there is plenty of margin.
 */
import { useEffect } from 'react';
import { useCopertura } from '../store/copertura';
import { frameStats } from '../store/frameStats';
import { game, useGame } from '../store/game';
import { DPR_MIN, QUALITY } from '../store/quality';
import { runtime } from '../store/runtime';
import { worldComplete } from '../world/WorldVisual';

const SLOW_MS = 18;
const FAST_MS = 11.5;

export function presetDpr(): number {
  return QUALITY[game().quality].dprMax(window.devicePixelRatio || 1);
}

export function useAdaptiveDpr(): void {
  useEffect(() => {
    let slow = 0;
    let fast = 0;
    const apply = () => {
      game().setDpr(presetDpr());
      slow = 0;
      fast = 0;
    };
    apply();
    const unsub = useGame.subscribe((s) => s.quality, apply);
    const onResize = () => {
      if (game().dpr > presetDpr()) apply();
    };
    window.addEventListener('resize', onResize);
    // ?adaptive=0: fixed pixel ratio (benchmarks).
    const fixed = new URLSearchParams(location.search).get('adaptive') === '0';
    const id = window.setInterval(() => {
      if (fixed) return;
      const g = game();
      // Not while tests drive the game by hand: their long synchronous steps are not rendering cost.
      const watching =
        runtime.realtime && (g.phase === 'play' || g.phase === 'title' || g.phase === 'memory') && document.visibilityState === 'visible';
      // Nor behind the landing: frozen, or sharing the computer with its video. It starts afresh when the world shows.
      const covered = useCopertura.getState().coperta;
      if (covered) frameStats.clear();
      if (!watching || covered) slow = fast = 0;
      if (!watching || frameStats.count < 60) return;
      // While the far towns arrive, single long frames are loading, not a slow GPU: the median tells them apart.
      const recent = frameStats.summary(90);
      const ms = worldComplete.value ? recent.p95 : recent.p50;
      slow = ms > SLOW_MS ? slow + 0.5 : 0;
      fast = ms < FAST_MS ? fast + 0.5 : 0;
      const max = presetDpr();
      if (slow >= 3 && g.dpr > DPR_MIN) {
        g.setDpr(Math.max(DPR_MIN, Math.round(g.dpr * 0.85 * 100) / 100));
        slow = 0;
        frameStats.clear();
      } else if (fast >= 10 && g.dpr < max) {
        g.setDpr(Math.min(max, Math.round(g.dpr * 1.1 * 100) / 100));
        fast = 0;
        frameStats.clear();
      }
    }, 500);
    return () => {
      unsub();
      window.removeEventListener('resize', onResize);
      window.clearInterval(id);
    };
  }, []);
}
