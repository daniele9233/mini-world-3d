/**
 * The director: phases of the game, one-shot input actions, time of day, and the sequence of a memory
 * (walk up, camera move, gesture, card, back to play). Runs before the simulation every frame.
 */
import { Vector3, type PerspectiveCamera, type Scene } from 'three';
import { gioia } from '../characters/Gioia';
import { setDone } from '../components/loading';
import { rig } from '../camera/rig';
import { input, type Action } from '../interactions/input';
import { player } from '../physics/player';
import { projectOnTangent, upAt } from '../physics/planet';
import { emit } from '../store/events';
import { game, useGame } from '../store/game';
import { runtime } from '../store/runtime';
import { urlParams } from '../store/url';
import { loadMemories, story, type Memory } from './memories';
import { WORLD_PLACES, zoneNameAt, type PlaceTarget } from './corralejo';
import { globeFlight } from './globeFlight';
import { Mote } from './mote';
import { seats, type Seat } from './seats';
import { vespa } from './vespa';

const REACH = 1.9;
const SEAT_REACH = 1.6;
/** Seat height the sit clips were animated for (gioia_anim.json). */
const SEAT_CLIP = 0.45;
export const LETTERBOX = 0.105;

const _v = new Vector3();
const _up = new Vector3();
const _p = new Vector3();

type Step = 'approach' | 'gesture' | 'smile' | 'card' | 'closing';

interface Living {
  m: Memory;
  step: Step;
  t: number;
  mote: Mote | null;
}

class Director {
  readonly motes = new Map<string, Mote>();
  living: Living | null = null;
  private letterboxTarget = 0;
  private areaTimer = 0;
  private lastZone: string | null = 'La piazza';
  private worldReady = false;
  private started = false;
  private readonly auto = urlParams().auto;
  /** Set by App when the renderer has compiled the scene. */
  compiled = false;

  attach(scene: Scene): () => void {
    void seats.load();
    void loadMemories().then((list) => {
      story.memories = list;
      for (const m of list) {
        if (!m.world) continue;
        const mote = new Mote(m.id, m.world);
        this.motes.set(m.id, mote);
        scene.add(mote.group);
      }
      this.syncMotes();
      setDone('story');
    });
    const unsub = useGame.subscribe((s) => s.progress, () => this.syncMotes());
    return () => {
      unsub();
      for (const m of this.motes.values()) {
        scene.remove(m.group);
        m.dispose();
      }
      this.motes.clear();
    };
  }

  worldIsReady(): void {
    this.worldReady = true;
  }

  available(m: Memory): boolean {
    return m.unlocked || game().progress.unlocked.includes(m.id);
  }

  private syncMotes(): void {
    const seen = game().progress.seen;
    for (const m of story.memories) {
      const mote = this.motes.get(m.id);
      if (!mote) continue;
      mote.setAvailable(this.available(m));
      mote.seen = seen.includes(m.id);
    }
  }

  update(dt: number, real: number, camera: PerspectiveCamera, heightPx: number): void {
    const g = game();
    input.drain((a) => this.action(a));

    // ---- phases
    if (g.phase === 'loading' && this.worldReady && this.compiled && player.controller && gioia.rig && !this.started) {
      this.started = true;
      if (this.auto) {
        useGame.setState({ phase: 'play', cameraMode: 'third' });
        rig.setMode('third');
        rig.third.reset();
        rig.third.alignBehind();
        rig.cut();
        this.arrive();
      } else useGame.setState({ phase: 'title' });
    }
    if (g.phase === 'title' || g.phase === 'loading') {
      const portrait = camera.aspect < 1;
      rig.overview.offsetX = portrait ? 0 : 0.3;
      rig.overview.offsetY = portrait ? -0.2 : -0.02;
    }

    // ---- time of day: a slow cross-fade towards the chosen moment
    const target = g.timeOfDay;
    const d = target - runtime.timeOfDay;
    if (Math.abs(d) > 1e-4) {
      const step = Math.max(0.0005, Math.min(Math.abs(d), 0.45 * Math.max(real, dt) * (0.3 + Math.min(1, Math.abs(d)))));
      runtime.timeOfDay += Math.sign(d) * Math.min(Math.abs(d), step);
    } else runtime.timeOfDay = target;

    // ---- letterbox
    const lb = runtime.letterbox;
    runtime.letterbox = lb + (this.letterboxTarget * LETTERBOX - lb) * (1 - Math.exp(-3.2 * Math.max(dt, real * (g.phase === 'pause' ? 0 : 1))));

    // ---- area name (soft arrival toast when entering a new part of the world)
    if (g.phase === 'play' && !this.living) {
      const z = zoneNameAt(runtime.player.pos);
      if (z && z !== this.lastZone) {
        this.lastZone = z;
        this.areaTimer = 3.8;
        useGame.setState({ areaName: z });
      }
    }
    if (this.areaTimer > 0) {
      this.areaTimer -= dt;
      if (this.areaTimer <= 0) useGame.setState({ areaName: null });
    }

    // ---- memories
    const mode = rig.activeMode;
    const p = runtime.player;
    let best: Memory | null = null;
    let bestD = REACH;
    for (const m of story.memories) {
      const mote = this.motes.get(m.id);
      if (!mote || !m.world) continue;
      mote.update(dt, camera, upAt(m.world, _up), heightPx);
      if (!this.available(m)) continue;
      _v.copy(m.world).sub(p.pos);
      const vertical = _v.dot(p.up);
      projectOnTangent(_v, p.up);
      const dist = _v.length();
      mote.setNear(Math.max(0, 1 - dist / 4));
      if (dist < bestD && vertical > -0.5 && vertical < 2.4) {
        best = m;
        bestD = dist;
      }
    }
    // A seat or the red Vespa is offered when no memory is nearer.
    const sitting = gioia.rig?.animator.sitting ?? 'no';
    const nearVespa =
      g.phase === 'play' && mode === 'third' && !vespa.riding && sitting === 'no' && !this.seating && vespa.distanceTo(p.pos) < 2.6;
    const seat = g.phase === 'play' && mode === 'third' && !vespa.riding && sitting === 'no' && !this.seating && gioia.rig?.animator.canSit
      ? seats.nearest(p.pos, SEAT_REACH)
      : null;
    if (g.phase === 'play' && mode === 'third' && vespa.riding) g.setPrompt({ id: 'vespa:dismount', label: 'Scendi dalla Vespa' });
    else if (nearVespa) g.setPrompt({ id: 'vespa:mount', label: 'Sali sulla Vespa' });
    else if (g.phase === 'play' && mode === 'third' && sitting === 'yes' && !this.seating) g.setPrompt({ id: 'stand', label: 'Alzati' });
    else if (g.phase === 'play' && mode === 'third' && best && (!seat || bestD <= seat.dist)) g.setPrompt({ id: best.id, label: 'Rivivi il ricordo' });
    else if (seat) g.setPrompt({ id: `seat:${seat.seat.index}`, label: 'Siediti' });
    else g.setPrompt(null);

    // Walking to a seat: when she arrives (or gives up), settle.
    if (this.afterWalk && !player.scripted) {
      const f = this.afterWalk;
      this.afterWalk = null;
      f();
    }

    if (this.living) this.live(dt);
  }

  // ------------------------------------------------------------------------------------------------ actions

  private action(a: Action): void {
    const g = game();
    switch (a) {
      case 'pause':
        if (globeFlight.active) {
          globeFlight.skip();
        } else if (g.flightMenuOpen) {
          g.setFlightMenuOpen(false);
        } else if (g.pickMode) {
          g.setPickMode(false);
        } else if (g.phase === 'memory' && this.living) {
          if (this.living.step === 'card') this.closeCard();
          else this.skip();
        } else if (g.phase === 'pause') this.resume();
        else if (g.phase === 'play' || g.phase === 'flyin') {
          input.exitLock();
          g.pause();
        }
        break;
      case 'flightMenu':
        if (g.phase === 'play' && !globeFlight.active) {
          if (!g.flightMenuOpen) input.exitLock();
          g.toggleFlightMenu();
        }
        break;
      case 'camera':
        if (globeFlight.active) globeFlight.toggleCamMode();
        else if (g.phase === 'play') this.cycleCamera();
        break;
      case 'view':
        if (g.phase === 'play') {
          if (rig.activeMode !== 'third') this.backToThird();
          g.cycleCameraView();
        }
        break;
      case 'pick':
        if (import.meta.env.DEV && g.phase === 'play') {
          if (g.pickMode) g.setPickMode(false);
          else {
            input.exitLock();
            g.setPickMode(true);
          }
        }
        break;
      case 'mute':
        g.toggleMute();
        break;
      case 'perf':
        useGame.setState({ perf: !g.perf });
        break;
      case 'interact':
        if (globeFlight.active) {
          if (globeFlight.mode === 'free') globeFlight.landHere();
          else globeFlight.skip();
        } else if (g.phase === 'title') this.start();
        else if (g.phase === 'play' && vespa.riding) this.dismountVespa();
        else if (g.phase === 'play' && g.prompt?.id === 'vespa:mount') this.mountVespa();
        else if (g.phase === 'play' && gioia.rig?.animator.sitting === 'yes') this.standUp();
        else if (g.phase === 'play' && g.prompt?.id.startsWith('seat:')) {
          const seat = seats.list[Number(g.prompt.id.slice(5))];
          if (seat) this.sitOn(seat);
        } else if (g.phase === 'play' && g.prompt) this.liveMemory(g.prompt.id);
        else if (g.phase === 'memory' && this.living) {
          if (this.living.step === 'card') this.closeCard();
          else this.skip();
        } else if (g.phase === 'flyin') rig.skipFlight();
        break;
      case 'jump':
      case 'skip':
        // In free flight, Space climbs altitude instead of landing/skipping!
        if (globeFlight.active && globeFlight.mode === 'route') globeFlight.skip();
        else if (g.phase === 'flyin') rig.skipFlight();
        else if (g.phase === 'memory' && this.living && this.living.step !== 'card') this.skip();
        break;
      case 'emote1':
      case 'emote2':
      case 'emote3':
      case 'emote4':
        if (g.phase === 'play' && rig.activeMode === 'third') this.emote(Number(a.slice(-1)));
        break;
    }
  }

  start(): void {
    const g = game();
    if (g.phase !== 'title') return;
    emit('chime', { kind: 'select' });
    g.start();
    rig.flyIn(() => {
      if (game().phase === 'flyin') useGame.setState({ phase: 'play' });
      this.arrive();
    });
  }

  /** Mount the red Vespa scooter if physics is ready. */
  mountVespa(): void {
    const c = player.controller;
    if (!c || vespa.riding || globeFlight.active) return;
    this.cancelSeat();
    this.backToThird();
    player.clearScript();
    player.locked = false;
    vespa.mount(c);
    rig.third.alignBehind();
    emit('chime', { kind: 'select' });
  }

  /** Dismount the red Vespa scooter cleanly onto the ground beside it. */
  dismountVespa(): void {
    const c = player.controller;
    if (!c || !vespa.riding) return;
    vespa.dismount(c);
    player.publish(1);
    emit('chime', { kind: 'select' });
  }

  /** Summon the red Vespa right beside Gioia (e.g. after flying to Corralejo or Roma!). */
  summonVespa(): void {
    const c = player.controller;
    if (!c || globeFlight.active) return;
    game().setFlightMenuOpen(false);
    if (vespa.riding) this.dismountVespa();
    vespa.summonNearPlayer(c);
    emit('chime', { kind: 'select' });
  }

  /** Launch free pilotable airplane flight from Gioia's current location! */
  flyFree(): void {
    const c = player.controller;
    if (!c || globeFlight.active) return;
    const g = game();
    g.setFlightMenuOpen(false);
    g.setPickMode(false);
    if (vespa.riding) this.dismountVespa();
    this.cancelSeat();
    this.backToThird();
    if (g.phase === 'pause') this.resume();
    input.exitLock();
    player.locked = true;
    emit('chime', { kind: 'select' });
    globeFlight.startFreeFlight(rig.current, runtime.player.pos, runtime.player.facing, {
      onLandBegin: (surfaceWorldPos, heading) => {
        c.teleport(surfaceWorldPos, heading);
        runtime.camera.heading.copy(c.facing);
        player.publish(1);
        rig.third.reset();
        rig.third.alignBehind();
      },
      onLandComplete: (z) => {
        rig.third.reset();
        rig.third.alignBehind();
        rig.cut();
        player.locked = false;
        const zName = zoneNameAt(runtime.player.pos) ?? z;
        if (zName) {
          this.lastZone = zName;
          this.areaTimer = 4.2;
          useGame.setState({ areaName: zName });
        }
      },
    });
  }

  /** Launch the scenic orbital globe airplane flight to another place on the miniature planet. */
  flyTo(target: PlaceTarget | string): void {
    const dest = typeof target === 'string' ? WORLD_PLACES.find((p) => p.id === target) : target;
    if (!dest) return;
    const g = game();
    g.setFlightMenuOpen(false);
    g.setPickMode(false);
    if (vespa.riding) this.dismountVespa();
    this.cancelSeat();
    this.backToThird();
    if (g.phase === 'pause') this.resume();
    input.exitLock();
    player.locked = true;
    emit('chime', { kind: 'select' });
    globeFlight.start(rig.current, runtime.player.pos, dest, {
      onMidpoint: (d) => {
        player.teleport(d.pole[0], d.pole[1], d.heading, d.z);
        rig.third.reset();
        rig.third.alignBehind();
      },
      onArrive: (d) => {
        rig.third.reset();
        rig.third.alignBehind();
        rig.cut();
        player.locked = false;
        const zName = zoneNameAt(runtime.player.pos) ?? d.label;
        this.lastZone = zName;
        this.areaTimer = 4.5;
        useGame.setState({ areaName: zName });
      },
    });
  }

  resume(): void {
    game().resume();
  }

  private arrive(): void {
    useGame.setState({ areaName: 'La piazza' });
    this.areaTimer = 5.5;
  }

  cycleCamera(): void {
    const order = ['third', 'overview', 'cinematic'] as const;
    const next = order[(order.indexOf(rig.activeMode) + 1) % order.length]!;
    if (next === 'cinematic') {
      if (!rig.cinematic.play('piazza-tour', null, true)) {
        rig.setMode('third');
        return;
      }
      this.letterboxTarget = 1;
    } else {
      rig.cinematic.stop();
      this.letterboxTarget = 0;
    }
    rig.setMode(next);
  }

  /** Back to third person from any free camera (movement keys do it too). */
  backToThird(): void {
    if (rig.activeMode === 'third') return;
    rig.cinematic.stop();
    this.letterboxTarget = 0;
    rig.setMode('third');
  }

  emote(n: number): void {
    const r = gioia.rig;
    if (!r || this.living) return;
    const moving = runtime.player.speed > 0.4;
    if (n === 1) r.play('Wave', { upper: moving, fadeIn: 0.2, fadeOut: 0.4 });
    else if (n === 2 && !moving) r.play('Happy', { fadeIn: 0.2, fadeOut: 0.4 });
    else if (n === 3) {
      if (r.animator.sitting === 'yes') this.standUp();
      else if (!moving) {
        const near = seats.nearest(runtime.player.pos, SEAT_REACH);
        if (near) this.sitOn(near.seat);
      }
    } else if (n === 4 && !moving) r.play('IdleLook', { fadeIn: 0.4, fadeOut: 0.5 });
  }

  /** Walk to the seat, settle onto it (no physics: the seat would push the capsule), sit. */
  sitOn(seat: Seat): boolean {
    const r = gioia.rig;
    if (!r || !r.animator.canSit || r.animator.sitting !== 'no' || this.seating) return false;
    this.seating = true;
    player.locked = true;
    r.seatOffset = seat.h - SEAT_CLIP;
    const front = seat.pos.clone().addScaledVector(seat.forward, 0.32);
    const settle = () => {
      const d = runtime.player.pos.distanceTo(seat.pos);
      player.glide(seat.pos, seat.forward, 0.25 + d * 0.35, () => {
        player.frozen = true;
        r.animator.sit(() => (this.seating = false));
      });
    };
    if (front.distanceTo(runtime.player.pos) > 0.45) {
      player.script.goTo = front;
      player.script.arrive = 0.15;
      this.afterWalk = settle;
    } else settle();
    emit('chime', { kind: 'select' });
    return true;
  }

  /** E, 3 or a movement key while seated. */
  standUp(): void {
    const r = gioia.rig;
    if (!r || r.animator.sitting !== 'yes' || this.seating) return;
    this.seating = true;
    r.animator.stand(() => {
      // Off the seat's collider before the physics takes her back, so that nothing pushes her.
      const c = player.controller;
      if (!c) return;
      const out = c.pos.clone().addScaledVector(c.facing, 0.16);
      player.glide(out, c.facing.clone(), 0.3, () => {
        player.frozen = false;
        player.locked = false;
        this.seating = false;
        r.seatOffset = 0;
      });
    });
  }

  private seating = false;
  private afterWalk: (() => void) | null = null;

  /** Forget any seat (teleports). */
  cancelSeat(): void {
    const r = gioia.rig;
    this.seating = false;
    this.afterWalk = null;
    player.frozen = false;
    player.cancelGlide();
    if (!this.living) player.locked = false;
    if (r) {
      r.animator.cancelSit();
      r.seatOffset = 0;
    }
  }

  // ------------------------------------------------------------------------------------------------ a memory

  liveMemory(id: string): boolean {
    const m = story.byId(id);
    if (!m || !m.world || !this.available(m) || this.living) return false;
    const g = game();
    const mote = this.motes.get(id) ?? null;
    useGame.setState({ phase: 'memory', memory: id, cardOpen: false, prompt: null });
    player.locked = true;
    // Stand a step in front of the light, on the side she comes from, and face it.
    const p = runtime.player;
    upAt(m.world, _up);
    _p.copy(m.world).addScaledVector(_up, -m.world.clone().sub(p.pos).dot(_up));
    _v.copy(p.pos).sub(_p);
    projectOnTangent(_v, _up);
    if (_v.lengthSq() < 1e-4) _v.copy(p.facing).negate();
    _v.normalize();
    const stand = _p.clone().addScaledVector(_v, 0.85);
    if (stand.distanceTo(p.pos) > 0.2) player.script.goTo = stand;
    player.script.face = m.world.clone();
    player.script.arrive = 0.1;
    if (gioia.rig) gioia.rig.interest = m.world;
    const shot = rig.cinematic.has(m.cameraPreset) ? m.cameraPreset : 'ricordo-fontana';
    if (rig.cinematic.play(shot, m.world)) rig.setMode('cinematic');
    this.letterboxTarget = 1;
    this.living = { m, step: 'approach', t: 0, mote };
    emit('memory', { id, phase: 'start' });
    emit('chime', { kind: 'memory' });
    void g;
    return true;
  }

  private live(dt: number): void {
    const l = this.living!;
    l.t += dt;
    const r = gioia.rig;
    switch (l.step) {
      case 'approach':
        if (!player.scripted || l.t > 2.4) {
          player.clearScript();
          const ok = r?.play(l.m.animation[0] ?? 'Interact', { fadeIn: 0.25, fadeOut: 0.4 }) ?? false;
          l.mote?.ignite();
          l.step = 'gesture';
          l.t = ok ? 0 : 0.6;
        }
        break;
      case 'gesture': {
        const name = l.m.animation[0] ?? 'Interact';
        const d = r?.animator.clips[name]?.duration ?? 1.2;
        if (l.t > Math.max(0.9, d - 0.35)) {
          r?.play(l.m.animation[1] ?? 'Happy', { fadeIn: 0.3, fadeOut: 0.5 });
          l.step = 'smile';
          l.t = 0;
        }
        break;
      }
      case 'smile':
        if (l.t > 1.1) this.openCard();
        break;
      case 'card':
        break;
      case 'closing':
        if (l.t > 0.45) this.finish();
        break;
    }
  }

  private openCard(): void {
    const l = this.living;
    if (!l || l.step === 'card' || l.step === 'closing') return;
    player.clearScript();
    l.step = 'card';
    l.t = 0;
    useGame.setState({ cardOpen: true });
    emit('memory', { id: l.m.id, phase: 'card' });
    emit('chime', { kind: 'open' });
  }

  /** Esc / E / Space before the card: go straight to it. */
  skip(): void {
    const l = this.living;
    if (!l || l.step === 'card' || l.step === 'closing') return;
    if (l.step === 'approach') l.mote?.ignite();
    this.openCard();
  }

  closeCard(): void {
    const l = this.living;
    if (!l || l.step !== 'card') return;
    l.step = 'closing';
    l.t = 0;
    useGame.setState({ cardOpen: false });
    emit('chime', { kind: 'close' });
    const next = l.m.nextMemory;
    const wasNew = next !== null && !this.available(story.byId(next) ?? l.m) && !!story.byId(next);
    game().markSeen(l.m.id, next);
    if (wasNew) emit('chime', { kind: 'unlock' });
  }

  private finish(): void {
    const l = this.living;
    if (!l) return;
    this.living = null;
    rig.cinematic.stop();
    rig.setMode('third', 1.8);
    this.letterboxTarget = 0;
    if (gioia.rig) gioia.rig.interest = null;
    player.locked = false;
    useGame.setState({ phase: 'play', memory: null, cardOpen: false });
    emit('memory', { id: l.m.id, phase: 'end' });
  }
}

export const director = new Director();
