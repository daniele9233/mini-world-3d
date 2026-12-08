/**
 * Keyboard, mouse, wheel, gamepad and touch, reduced to a few numbers read once per frame.
 *
 * Movement is a normalised vector, look is an angle accumulated since the last frame, actions are one-shot events.
 * Everything is released when the window loses focus, so no key can stay stuck.
 */
import { game } from '../store/game';

export type Action =
  | 'jump'
  | 'interact'
  | 'pause'
  | 'camera'
  | 'view'
  | 'flightMenu'
  | 'pick'
  | 'mute'
  | 'perf'
  | 'skip'
  | 'emote1'
  | 'emote2'
  | 'emote3'
  | 'emote4';

const ACTIONS: Record<string, Action> = {
  Space: 'jump',
  KeyE: 'interact',
  Enter: 'interact',
  Escape: 'pause',
  KeyC: 'camera',
  KeyV: 'view',
  KeyF: 'flightMenu',
  KeyX: 'pick',
  KeyM: 'mute',
  F3: 'perf',
  Digit1: 'emote1',
  Digit2: 'emote2',
  Digit3: 'emote3',
  Digit4: 'emote4',
  Numpad1: 'emote1',
  Numpad2: 'emote2',
  Numpad3: 'emote3',
  Numpad4: 'emote4',
};

/** Keys whose browser default (scrolling, find, focus) must not happen while playing. */
const CAPTURED = new Set(['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'F3', 'Tab']);

/** Radians per pixel of drag. */
const LOOK = 0.0042;
const LOOK_LOCKED = 0.0022;
const PAD_LOOK = 2.6;
const DEAD = 0.16;

class Input {
  /** x right, y forward, length <= 1. */
  readonly move = { x: 0, y: 0 };
  run = false;
  /** Right button held: keep facing forward while walking backwards. */
  aim = false;
  dragging = false;
  /** Any sign of life since the game started (used to fade the hints). */
  moved = false;
  looked = false;

  private readonly down = new Set<string>();
  private readonly queue: Action[] = [];
  private readonly look = { x: 0, y: 0 };
  private zoom = 0;
  private jumpQueued = 0;
  private element: HTMLElement | null = null;
  private readonly pointers = new Map<number, { x: number; y: number; left: boolean }>();
  private readonly touchMove = { x: 0, y: 0 };
  private touchRun = false;
  private readonly padButtons: boolean[] = [];
  private lockWanted = false;

  attach(el: HTMLElement): () => void {
    this.element = el;
    const w = window;
    const d = document;
    const on: [EventTarget, string, EventListener, AddEventListenerOptions?][] = [
      [w, 'keydown', this.onKeyDown as EventListener],
      [w, 'keyup', this.onKeyUp as EventListener],
      [w, 'blur', this.releaseAll],
      [d, 'visibilitychange', this.releaseAll],
      [d, 'pointerlockchange', this.onLockChange],
      [el, 'pointerdown', this.onPointerDown as EventListener],
      [w, 'pointermove', this.onPointerMove as EventListener],
      [w, 'pointerup', this.onPointerUp as EventListener],
      [w, 'pointercancel', this.onPointerUp as EventListener],
      [el, 'wheel', this.onWheel as EventListener, { passive: false }],
      [el, 'contextmenu', this.stop],
    ];
    for (const [t, n, f, o] of on) t.addEventListener(n, f, o);
    return () => {
      for (const [t, n, f, o] of on) t.removeEventListener(n, f, o);
      this.releaseAll();
      this.element = null;
    };
  }

  /** Once per frame, before the simulation. */
  update(dt: number): void {
    const k = this.down;
    let x = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0);
    let y = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    let run = k.has('ShiftLeft') || k.has('ShiftRight');
    if (x === 0 && y === 0) {
      x = this.touchMove.x;
      y = this.touchMove.y;
      run ||= this.touchRun;
    }
    const pad = this.pollPad(dt);
    if (pad && x === 0 && y === 0) {
      x = pad.x;
      y = pad.y;
      run ||= pad.run;
    }
    const l = Math.hypot(x, y);
    if (l > 1) {
      x /= l;
      y /= l;
    }
    this.move.x = x;
    this.move.y = y;
    this.run = run;
    if (l > 0.2 && game().phase === 'play') this.moved = true;
    this.jumpQueued = Math.max(0, this.jumpQueued - dt);
  }

  /** One-shot actions since the last call. */
  drain(handle: (a: Action) => void): void {
    for (let i = 0; i < this.queue.length; i++) handle(this.queue[i]!);
    this.queue.length = 0;
  }

  takeJump(): boolean {
    if (this.jumpQueued <= 0) return false;
    this.jumpQueued = 0;
    return true;
  }

  takeLook(out: { x: number; y: number }): void {
    out.x = this.look.x;
    out.y = this.look.y;
    this.look.x = 0;
    this.look.y = 0;
  }

  takeZoom(): number {
    const z = this.zoom;
    this.zoom = 0;
    return z;
  }

  isDown(code: string): boolean {
    return this.down.has(code);
  }

  get anyKey(): boolean {
    return this.down.size > 0;
  }

  releaseAll = (): void => {
    this.down.clear();
    this.pointers.clear();
    this.dragging = false;
    this.aim = false;
    this.touchMove.x = 0;
    this.touchMove.y = 0;
    this.touchRun = false;
    this.jumpQueued = 0;
    this.move.x = 0;
    this.move.y = 0;
    this.run = false;
  };

  /** Used by the on-screen controls and by the dev hooks. */
  trigger(a: Action): void {
    if (a === 'jump') this.jumpQueued = 0.15;
    this.queue.push(a);
  }

  setTouchMove(x: number, y: number, run: boolean): void {
    this.touchMove.x = x;
    this.touchMove.y = y;
    this.touchRun = run;
  }

  addLook(dx: number, dy: number): void {
    this.look.x += dx;
    this.look.y += dy;
  }

  // ---------------------------------------------------------------------------------------------- events

  private readonly stop = (e: Event): void => e.preventDefault();

  private readonly onKeyDown = (e: KeyboardEvent): void => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const t = e.target;
    const typing = t instanceof HTMLInputElement || t instanceof HTMLTextAreaElement || t instanceof HTMLSelectElement;
    const phase = game().phase;
    const inGame = phase === 'play' || phase === 'flyin' || phase === 'memory';
    if (typing && e.code !== 'Escape') return;
    if ((inGame && CAPTURED.has(e.code)) || e.code === 'F3') e.preventDefault();
    if (!e.repeat && !this.down.has(e.code)) {
      const a = ACTIONS[e.code];
      // A focused button already reacts to Enter and Space by itself.
      const onButton = t instanceof HTMLButtonElement && (e.code === 'Enter' || e.code === 'Space');
      // The introduction advertises any key, including keys bound to gameplay or picking.
      if (phase === 'flyin') this.trigger('skip');
      else if (a && !onButton) this.trigger(a);
    }
    this.down.add(e.code);
  };

  private readonly onKeyUp = (e: KeyboardEvent): void => {
    this.down.delete(e.code);
  };

  private readonly onPointerDown = (e: PointerEvent): void => {
    const el = this.element;
    if (!el) return;
    // Give the keyboard back to the game after a click on a button of the interface.
    if (document.activeElement instanceof HTMLElement && document.activeElement !== document.body) {
      document.activeElement.blur();
    }
    const phase = game().phase;
    if (phase === 'flyin') this.trigger('skip');
    if (e.pointerType === 'mouse') {
      // In dev selection mode, left-click selects objects instead of dragging the camera (right-click still orbits).
      if (game().pickMode && e.button === 0) return;
      if (e.button === 2) this.aim = true;
      if (game().pointerLock && phase === 'play' && document.pointerLockElement !== el) {
        this.lockWanted = true;
        void Promise.resolve(el.requestPointerLock()).catch(() => (this.lockWanted = false));
      }
    }
    this.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, left: false });
    this.dragging = true;
  };

  private readonly onPointerMove = (e: PointerEvent): void => {
    if (document.pointerLockElement && document.pointerLockElement === this.element) {
      this.look.x += e.movementX * LOOK_LOCKED;
      this.look.y += e.movementY * LOOK_LOCKED;
      this.looked = true;
      return;
    }
    const p = this.pointers.get(e.pointerId);
    if (!p) return;
    if (e.pointerType === 'mouse' && e.buttons === 0) {
      this.onPointerUp(e);
      return;
    }
    const dx = e.clientX - p.x;
    const dy = e.clientY - p.y;
    p.x = e.clientX;
    p.y = e.clientY;
    if (this.pointers.size === 2 && e.pointerType === 'touch') {
      // Pinch: the distance between the two fingers drives the zoom.
      const [a, b] = [...this.pointers.values()];
      const now = Math.hypot(a!.x - b!.x, a!.y - b!.y);
      const before = Math.hypot(a!.x - b!.x - dx, a!.y - b!.y - dy);
      this.zoom += (before - now) * 0.01;
      return;
    }
    this.look.x += dx * LOOK;
    this.look.y += dy * LOOK;
    if (Math.abs(dx) + Math.abs(dy) > 1) this.looked = true;
  };

  private readonly onPointerUp = (e: PointerEvent): void => {
    if (e.button === 2 || e.buttons === 0) this.aim = false;
    this.pointers.delete(e.pointerId);
    this.dragging = this.pointers.size > 0;
  };

  private readonly onWheel = (e: WheelEvent): void => {
    e.preventDefault();
    const unit = e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1;
    this.zoom += Math.max(-3, Math.min(3, (e.deltaY * unit) / 100));
  };

  /** The browser swallows Esc while the pointer is locked: losing the lock is the pause. */
  private readonly onLockChange = (): void => {
    const locked = document.pointerLockElement === this.element && this.element !== null;
    if (!locked && this.lockWanted && game().phase === 'play' && document.hasFocus()) game().pause();
    this.lockWanted = locked;
  };

  exitLock(): void {
    this.lockWanted = false;
    if (document.pointerLockElement) document.exitPointerLock();
  }

  private readonly padOut = { x: 0, y: 0, run: false };
  private pollPad(dt: number): { x: number; y: number; run: boolean } | null {
    const pads = typeof navigator !== 'undefined' && navigator.getGamepads ? navigator.getGamepads() : null;
    if (!pads) return null;
    let pad: Gamepad | null = null;
    for (let i = 0; i < pads.length; i++) if (pads[i]?.connected && pads[i]!.mapping === 'standard') pad = pads[i]!;
    if (!pad) return null;
    const ax = (i: number) => {
      const v = pad.axes[i] ?? 0;
      return Math.abs(v) < DEAD ? 0 : (v - Math.sign(v) * DEAD) / (1 - DEAD);
    };
    this.look.x += ax(2) * PAD_LOOK * dt;
    this.look.y += ax(3) * PAD_LOOK * 0.7 * dt;
    const map: [number, Action][] = [
      [0, 'jump'],
      [2, 'interact'],
      [3, 'camera'],
      [9, 'pause'],
      [12, 'emote1'],
      [13, 'emote3'],
      [14, 'emote2'],
      [15, 'emote4'],
    ];
    for (const [b, a] of map) {
      const on = !!pad.buttons[b]?.pressed;
      if (on && !this.padButtons[b]) this.trigger(a);
      this.padButtons[b] = on;
    }
    this.padOut.x = ax(0);
    this.padOut.y = -ax(1);
    this.padOut.run = !!pad.buttons[7]?.pressed || !!pad.buttons[5]?.pressed || !!pad.buttons[10]?.pressed;
    return this.padOut;
  }
}

export const input = new Input();
