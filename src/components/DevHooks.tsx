/**
 * window.__olw: hooks for tests, captures and benchmarks.
 * Local coordinates are piazza metres (x east, y north, z up); headings are compass radians (0 north, +pi/2 east).
 */
import { useThree } from '@react-three/fiber';
import { useEffect } from 'react';
import { PerspectiveCamera, Vector3 } from 'three';
import { audio } from '../audio/engine';
import { rig } from '../camera/rig';
import { gioia } from '../characters/Gioia';
import { input } from '../interactions/input';
import { engine } from '../physics/loop';
import { vectorToHeading, worldToLocal } from '../physics/planet';
import { player } from '../physics/player';
import { physics } from '../physics/queries';
import { director } from '../story/director';
import { globeFlight } from '../story/globeFlight';
import { story } from '../story/memories';
import { frameStats } from '../store/frameStats';
import { worldComplete } from '../world/WorldVisual';
import { probeState } from './WorldBridge';
import { game, useGame, type CameraMode, type CameraView } from '../store/game';
import { isQuality } from '../store/quality';
import { runtime } from '../store/runtime';

const v = (p: Vector3, d = 3) => [+p.x.toFixed(d), +p.y.toFixed(d), +p.z.toFixed(d)];

/** Key names accepted by press(): KeyboardEvent.code, or a friendly name. */
const CODES: Record<string, string> = {
  q: 'KeyQ', w: 'KeyW', a: 'KeyA', s: 'KeyS', d: 'KeyD', e: 'KeyE', c: 'KeyC', m: 'KeyM',
  up: 'ArrowUp', down: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight',
  space: 'Space', ' ': 'Space', shift: 'ShiftLeft', esc: 'Escape', escape: 'Escape', enter: 'Enter',
  '1': 'Digit1', '2': 'Digit2', '3': 'Digit3', '4': 'Digit4', f3: 'F3',
};
const code = (k: string) => CODES[k.toLowerCase()] ?? k;
const keyOf = (c: string) => (c.startsWith('Key') ? c.slice(3).toLowerCase() : c.startsWith('Digit') ? c.slice(5) : c === 'Space' ? ' ' : c);

function send(type: 'keydown' | 'keyup', c: string): void {
  window.dispatchEvent(new KeyboardEvent(type, { code: c, key: keyOf(c), bubbles: true, cancelable: true }));
}

export function DevHooks() {
  const gl = useThree((s) => s.gl);
  const camera = useThree((s) => s.camera) as PerspectiveCamera;
  const size = useThree((s) => s.size);

  useEffect(() => {
    const api = {
      get ready() {
        const p = game().phase;
        return p !== 'loading' && !!player.controller && !!gioia.rig;
      },
      /** The far towns and the full-size textures are in place too (they arrive after `ready`). */
      get complete() {
        return worldComplete.value;
      },
      teleport(x: number, y: number, heading = 0, z = 0) {
        director.cancelSeat();
        player.teleport(x, y, heading, z);
        rig.third.reset();
        rig.third.alignBehind();
        rig.cut();
      },
      /** Hold her eyelids: 0 open .. 1 closed; null gives the blink back to her. */
      blink(v: number | null) {
        if (gioia.rig) gioia.rig.forceBlink = v;
      },
      setTime(t: number, instant = true) {
        game().setTimeOfDay(t);
        if (instant) runtime.timeOfDay = game().timeOfDay;
      },
      setMode(m: CameraMode) {
        if (m === 'cinematic') {
          if (rig.activeMode !== 'cinematic') director.cycleCamera();
          while (rig.activeMode !== 'cinematic') director.cycleCamera();
        } else if (m === 'third') director.backToThird();
        else rig.setMode(m);
      },
      setView(v: CameraView) {
        game().setCameraView(v);
      },
      /** Fixed camera for captures; call with no argument to give the camera back. */
      setCameraPose(local?: number[], look?: number[], fov = 46) {
        if (!local || !look) return rig.setManual(null);
        rig.setManual(new Vector3(local[0], local[1], local[2]), new Vector3(look[0], look[1], look[2]), fov);
      },
      setQuality(q: string) {
        if (isQuality(q)) game().setQuality(q);
      },
      start() {
        director.start();
      },
      flyTo(id: string) {
        director.flyTo(id);
      },
      setFlightProgress(p: number, mode?: 'chase' | 'globe') {
        globeFlight.setProgress(p, mode);
      },
      skip() {
        if (globeFlight.active) globeFlight.skip();
        else rig.skipFlight();
      },
      live(id: string) {
        return director.liveMemory(id);
      },
      press(key: string, ms = 120) {
        const c = code(key);
        send('keydown', c);
        if (runtime.realtime) setTimeout(() => send('keyup', c), ms);
        else engine.advance(ms / 1000);
        if (!runtime.realtime) send('keyup', c);
      },
      hold(key: string) {
        send('keydown', code(key));
      },
      release(key?: string) {
        if (key) send('keyup', code(key));
        else input.releaseAll();
      },
      look(dx: number, dy = 0) {
        input.addLook(dx, dy);
      },
      zoom(steps: number) {
        (input as unknown as { zoom: number }).zoom += steps;
      },
      /** Run the game faster than real time: `seconds` of game in fixed frames of `dt`. */
      advance(seconds: number, dt = 1 / 60) {
        engine.advance(seconds, dt);
      },
      setRealtime(on: boolean) {
        runtime.realtime = on;
      },
      clearProgress() {
        game().resetProgress();
      },
      getState() {
        const g = game();
        const p = runtime.player;
        const local = worldToLocal(p.pos);
        const cam = worldToLocal(camera.position);
        const r = gioia.rig;
        return {
          phase: g.phase,
          cameraMode: g.cameraMode,
          cameraView: g.cameraView,
          activeCamera: rig.activeMode,
          flying: rig.flying,
          flightAltitude: +globeFlight.altitude.toFixed(2),
          flightSpace: +globeFlight.space.toFixed(4),
          flightCamera: globeFlight.camMode,
          landing: globeFlight.freeLanding,
          timeOfDay: g.timeOfDay,
          timeNow: +runtime.timeOfDay.toFixed(4),
          quality: g.quality,
          dpr: g.dpr,
          volume: g.volume,
          muted: g.muted,
          progress: g.progress,
          memory: g.memory,
          cardOpen: g.cardOpen,
          prompt: g.prompt?.id ?? null,
          letterbox: +runtime.letterbox.toFixed(3),
          perf: g.perf,
          time: runtime.time,
          player: {
            local: v(local),
            world: v(p.pos),
            heading: +vectorToHeading(p.facing, p.pos).toFixed(4),
            speed: +p.speed.toFixed(3),
            grounded: p.grounded,
            surface: p.surface,
            altitude: +(p.pos.length() - 90).toFixed(4),
            locked: player.locked,
          },
          camera: {
            local: v(cam),
            fov: +camera.fov.toFixed(2),
            distance: +runtime.camera.distance.toFixed(3),
            clearance: +physics.clearance(camera.position).toFixed(3),
            heading: +vectorToHeading(runtime.camera.heading, p.pos).toFixed(4),
          },
          character: r
            ? {
                source: gioia.source,
                look: gioia.look,
                swapping: gioia.swapping,
                loaded: [...gioia.loaded],
                clips: r.animator.clipNames,
                playing: r.animator.playing,
                sitting: r.animator.sitting,
                speeds: Object.fromEntries(
                  Object.values(r.animator.clips)
                    .filter((c) => c && c.speed > 0)
                    .map((c) => [c!.name, { speed: +c!.speed.toFixed(3), left: +c!.left.toFixed(3), right: +c!.right.toFixed(3) }]),
                ),
              }
            : null,
          memories: story.memories.map((m) => ({ id: m.id, placed: !!m.world, available: director.available(m) })),
          colliders: physics.source,
          colliderNames: physics.colliders?.names ?? [],
          light: probeState(),
          fountainFallback: physics.colliders?.fountainFallback ?? null,
          audio: audio.state(),
          input: { move: { ...input.move }, run: input.run },
        };
      },
      stats(n = 300) {
        const s = frameStats.summary(n);
        const i = gl.info;
        return {
          fps: +s.fps.toFixed(1),
          avg: +s.avg.toFixed(2),
          p50: +s.p50.toFixed(2),
          p95: +s.p95.toFixed(2),
          p99: +s.p99.toFixed(2),
          max: +s.max.toFixed(2),
          frames: s.frames,
          drawCalls: i.render.calls,
          triangles: i.render.triangles,
          geometries: i.memory.geometries,
          textures: i.memory.textures,
          programs: i.programs?.length ?? 0,
          dpr: gl.getPixelRatio(),
          size: [size.width, size.height],
          heap: (performance as unknown as { memory?: { usedJSHeapSize: number } }).memory?.usedJSHeapSize ?? 0,
        };
      },
      resetStats() {
        frameStats.clear();
      },
      mountVespa() {
        director.mountVespa();
      },
      dismountVespa() {
        director.dismountVespa();
      },
      summonVespa() {
        director.summonVespa();
      },
      flyFree() {
        director.flyFree();
      },
      landHere() {
        globeFlight.landHere();
      },
    };
    (window as unknown as { __olw: typeof api }).__olw = api;
    return () => {
      delete (window as unknown as { __olw?: unknown }).__olw;
    };
  }, [gl, camera, size]);

  useEffect(() => useGame.subscribe((s) => s.phase, () => undefined), []);
  return null;
}
