/**
 * Touch controls: a joystick on the left, jump / interact on the right. Only on touch screens.
 * The joystick is shown only while playing, so its listeners are attached each time it appears
 * (before, they were attached once at start, when it was not on screen yet, and the joystick did nothing).
 */
import { useEffect, useRef, useState } from 'react';
import { input } from '../interactions/input';
import { useGame } from '../store/game';

function isTouchScreen(): boolean {
  if (typeof matchMedia === 'undefined') return false;
  if (matchMedia('(pointer: coarse)').matches) return true;
  // Some phones and tablets report a fine primary pointer (stylus, mouse emulation) but have no hover.
  return typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0 && matchMedia('(hover: none)').matches;
}

export function Touch() {
  const phase = useGame((s) => s.phase);
  const [coarse] = useState(isTouchScreen);
  const visible = coarse && phase === 'play';
  const knob = useRef<HTMLDivElement>(null);
  const base = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = base.current;
    if (!visible || !el) return;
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
    const release = () => {
      id = null;
      input.setTouchMove(0, 0, false);
      if (knob.current) knob.current.style.transform = '';
    };
    const up = (e: PointerEvent) => {
      if (e.pointerId === id) release();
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
      // Leaving play (pause, memory, flight) with the thumb still down must not keep her walking.
      if (id !== null) release();
    };
  }, [visible]);
  if (!visible) return null;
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
