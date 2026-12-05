/** F3 overlay: frame times and renderer counters, refreshed 4 times a second without React renders. */
import { useEffect, useRef } from 'react';
import { useGame } from '../store/game';

export function Perf() {
  const on = useGame((s) => s.perf);
  const el = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!on) return;
    const id = setInterval(() => {
      const api = (window as unknown as { __olw?: { stats(n?: number): Record<string, unknown>; getState(): Record<string, unknown> } }).__olw;
      if (!api || !el.current) return;
      const s = api.stats(240) as Record<string, number | number[]>;
      const g = api.getState() as { player: { local: number[]; speed: number; surface: string }; colliders: string; character: { source: string } | null };
      el.current.textContent =
        `${s.fps} fps  avg ${s.avg} ms  p95 ${s.p95}  p99 ${s.p99}\n` +
        `draws ${s.drawCalls}  tris ${(Number(s.triangles) / 1e6).toFixed(2)} M  geo ${s.geometries}  tex ${s.textures}  prog ${s.programs}\n` +
        `dpr ${s.dpr}  ${(s.size as number[]).join('x')}\n` +
        `pos ${g.player.local.map((x) => x.toFixed(2)).join(' ')}  ${g.player.speed.toFixed(2)} m/s  ${g.player.surface}\n` +
        `colliders ${g.colliders}\nmodel ${g.character?.source ?? '-'}`;
    }, 250);
    return () => clearInterval(id);
  }, [on]);
  return on ? <div ref={el} className="perf" /> : null;
}
