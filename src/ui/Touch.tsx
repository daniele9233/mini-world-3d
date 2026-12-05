/** Optional touch controls: a joystick on the left, jump / interact on the right. Only on touch screens. */
import { useEffect, useRef, useState } from 'react';
import { input } from '../interactions/input';
import { useGame } from '../store/game';

export function Touch() {
  const phase = useGame((s) => s.phase);
  const [coarse] = useState(() => typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches);
  const knob = useRef<HTMLDivElement>(null);
  const base = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = base.current;
    if (!el) return;
    let id: number | null = null;
    const move = (e: PointerEvent) => {
      if (e.pointerId !== id) return;
      const r = el.getBoundingClientRect();
      let x = (e.clientX - r.left - r.width / 2) / (r.width / 2);
      let y = (e.clientY - r.top - r.height / 2) / (r.height / 2);
      const l = Math.hypot(x, y);
      if (l > 1) {
        x /= l;
        y /= l;
      }
      input.setTouchMove(x, -y, l > 0.92);
      if (knob.current) knob.current.style.transform = `translate(${x * 38}px, ${y * 38}px)`;
      e.stopPropagation();
    };
    const down = (e: PointerEvent) => {
      id = e.pointerId;
      el.setPointerCapture(e.pointerId);
      move(e);
    };
    const up = (e: PointerEvent) => {
      if (e.pointerId !== id) return;
      id = null;
      input.setTouchMove(0, 0, false);
      if (knob.current) knob.current.style.transform = '';
    };
    el.addEventListener('pointerdown', down);
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
    return () => {
      el.removeEventListener('pointerdown', down);
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerup', up);
      el.removeEventListener('pointercancel', up);
    };
  }, [coarse]);
  if (!coarse || phase !== 'play') return null;
  return (
    <>
      <div ref={base} className="stick">
        <div ref={knob} className="stick__knob" />
      </div>
      <div className="touch-buttons">
        <button type="button" onPointerDown={() => input.trigger('interact')}>
          E
        </button>
        <button type="button" onPointerDown={() => input.trigger('jump')}>
          salta
        </button>
      </div>
    </>
  );
}
