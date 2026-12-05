/**
 * Ecctrl against our own controller, same planet, same obstacles, same metrics. Driven by tools/compare_controllers.mjs
 * with a virtual clock, so any display refresh rate can be simulated. Not part of the game.
 */
import { Canvas, advance, useThree } from '@react-three/fiber';
import { Physics, useRapier } from '@react-three/rapier';
import { Ecctrl, type EcctrlHandle } from 'ecctrl';
import { useCustomGravity } from 'ecctrl/gravity';
import { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Matrix4, Quaternion, Vector3 } from 'three';
import { BODY, FIXED_DT, GRAVITY, MAX_FRAME_DT, MOVE } from '../../src/physics/config';
import { PlanetController, type MoveIntent } from '../../src/physics/controller';
import {
  R,
  headingToVector,
  localToWorld,
  tangentQuaternion,
  transportHeading,
  upAt,
  worldToLocal,
} from '../../src/physics/planet';

interface Config {
  controller: 'ecctrl' | 'own';
  /** Simulated display rate. */
  hz: number;
  /** Random jitter of the frame time, 0..1. */
  jitter: number;
  timeStep: number | 'vary';
  props?: Record<string, unknown>;
}
interface Box {
  x: number;
  y: number;
  z: number;
  size: [number, number, number];
  yaw?: number;
  tilt?: number;
}
interface Input {
  forward: number;
  run?: boolean;
  jump?: boolean;
}
interface Driver {
  /** Feet. */
  pos(out: Vector3): Vector3;
  /** Body up axis. */
  axis(out: Vector3): Vector3;
  grounded(): boolean;
  frame(dt: number, input: Input): void;
  teleport(x: number, y: number, heading: number): void;
}

const HALF = (BODY.height - 0.2) / 2 - BODY.radius;
const CENTRE = 0.2 + HALF + BODY.radius;
const gravityOut = new Vector3();
const gravityField = (p: Vector3) => gravityOut.copy(p).normalize().multiplyScalar(-GRAVITY);

function boxPoints(b: Box): Float32Array {
  const p = localToWorld(b.x, b.y, b.z);
  const q = tangentQuaternion(p)
    .multiply(new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), b.yaw ?? 0))
    .multiply(new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), b.tilt ?? 0));
  const m = new Matrix4().compose(p, q, new Vector3(1, 1, 1));
  const out: number[] = [];
  const v = new Vector3();
  for (let i = 0; i < 8; i++) {
    v.set((i & 1 ? 0.5 : -0.5) * b.size[0], (i & 2 ? 0.5 : -0.5) * b.size[2], (i & 4 ? 0.5 : -0.5) * b.size[1]);
    v.applyMatrix4(m);
    out.push(v.x, v.y, v.z);
  }
  return new Float32Array(out);
}

let driver: Driver | null = null;
let boxes: { set(list: Box[]): void } | null = null;
let clock = 0;

function World({ config }: { config: Config }) {
  const { world, rapier } = useRapier();
  const state = useThree();
  const ecctrl = useRef<EcctrlHandle>(null);
  const setGravityField = useCustomGravity((s) => s.setGravityField);

  useEffect(() => {
    setGravityField(gravityField);
    // Ecctrl only accepts ground that belongs to a rigid body.
    const fixed = world.createRigidBody(rapier.RigidBodyDesc.fixed());
    world.createCollider(rapier.ColliderDesc.ball(R).setFriction(0.5), fixed);
    const list: { free(): void }[] = [];
    boxes = {
      set(bs) {
        for (const b of list) b.free();
        list.length = 0;
        for (const b of bs) {
          const c = world.createCollider(rapier.ColliderDesc.convexHull(boxPoints(b))!.setFriction(0.5), fixed);
          list.push({ free: () => world.removeCollider(c, false) });
        }
      },
    };
    const heading = new Vector3();
    const lastUp = new Vector3();
    const up = new Vector3();
    if (config.controller === 'ecctrl') {
      driver = {
        pos: (o) => {
          const t = ecctrl.current!.body.translation();
          o.set(t.x, t.y, t.z);
          const q = ecctrl.current!.body.rotation();
          return o.addScaledVector(up.set(0, 1, 0).applyQuaternion(new Quaternion(q.x, q.y, q.z, q.w)), -CENTRE);
        },
        axis: (o) => {
          const q = ecctrl.current!.body.rotation();
          return o.set(0, 1, 0).applyQuaternion(new Quaternion(q.x, q.y, q.z, q.w));
        },
        grounded: () => ecctrl.current!.isOnGround,
        frame(dt, input) {
          const e = ecctrl.current!;
          const t = e.body.translation();
          upAt(up.set(t.x, t.y, t.z), up);
          transportHeading(heading, lastUp, up);
          lastUp.copy(up);
          e.setForwardDir(heading);
          e.setMovement({ forward: input.forward > 0, backward: input.forward < 0, run: !!input.run, jump: !!input.jump });
          clock += dt;
          advance(clock, true, state);
        },
        teleport(x, y, h) {
          const p = localToWorld(x, y, CENTRE);
          upAt(p, lastUp);
          headingToVector(h, p, heading);
          const q = tangentQuaternion(p);
          const f = new Vector3(0, 0, 1).applyQuaternion(q);
          const a = Math.atan2(new Vector3().crossVectors(f, heading).dot(lastUp), f.dot(heading));
          q.premultiply(new Quaternion().setFromAxisAngle(lastUp, a));
          const b = ecctrl.current!.body;
          b.setTranslation(p, true);
          b.setRotation(q, true);
          b.setLinvel({ x: 0, y: 0, z: 0 }, true);
          b.setAngvel({ x: 0, y: 0, z: 0 }, true);
        },
      };
    } else {
      const c = new PlanetController(rapier, world);
      const intent: MoveIntent = { wish: new Vector3(), run: false, jump: false, backpedal: false };
      const sp = new Vector3();
      const su = new Vector3();
      const sf = new Vector3();
      let acc = 0;
      let jumpHeld = false;
      driver = {
        // What the player sees: the interpolated state.
        pos: (o) => {
          c.sample(acc / FIXED_DT, sp, su, sf);
          return o.copy(sp);
        },
        axis: (o) => o.copy(c.up),
        grounded: () => c.grounded,
        frame(dt, input) {
          acc += Math.min(dt, MAX_FRAME_DT);
          let edge = !!input.jump && !jumpHeld;
          jumpHeld = !!input.jump;
          while (acc >= FIXED_DT) {
            transportHeading(heading, lastUp, c.up);
            lastUp.copy(c.up);
            intent.wish.copy(heading).multiplyScalar(input.forward);
            intent.run = !!input.run;
            intent.jump = edge;
            edge = false;
            c.step(FIXED_DT, intent);
            world.step();
            acc -= FIXED_DT;
          }
        },
        teleport(x, y, h) {
          world.step();
          const p = localToWorld(x, y, 0);
          headingToVector(h, p, heading);
          upAt(p, lastUp);
          c.teleport(p, heading);
          acc = 0;
        },
      };
    }
    (window as unknown as { __ready: boolean }).__ready = true;
    return () => {
      driver = null;
      boxes = null;
    };
  }, [config, world, rapier, setGravityField, state]);

  if (config.controller !== 'ecctrl') return null;
  return (
    <Ecctrl
      ref={ecctrl}
      position={localToWorld(0, 0, CENTRE).toArray()}
      capsuleHalfHeight={HALF}
      capsuleRadius={BODY.radius}
      floatHeight={0.2}
      enableCustomGravity
      useCustomForward
      enableToggleRun={false}
      maxWalkVel={MOVE.walk}
      maxRunVel={MOVE.run}
      jumpVel={MOVE.jump}
      fallingGravityScale={MOVE.fallGravity}
      canSleep={false}
      {...(config.props ?? {})}
    />
  );
}

function App() {
  const [config, setConfig] = useState<Config | null>(null);
  useEffect(() => {
    (window as unknown as { __mount(c: Config): void }).__mount = (c) => {
      (window as unknown as { __ready: boolean }).__ready = false;
      setConfig(null);
      setTimeout(() => setConfig(c), 50);
    };
    (window as unknown as { __idle: boolean }).__idle = true;
  }, []);
  if (!config) return null;
  return (
    <Canvas frameloop="never" camera={{ position: [0, 200, 200] }}>
      <Physics
        key={JSON.stringify(config)}
        gravity={[0, 0, 0]}
        timeStep={config.timeStep}
        paused={config.controller === 'own'}
      >
        <World config={config} />
      </Physics>
    </Canvas>
  );
}

// -------------------------------------------------------------------------------------------------- scenarios

let seed = 1;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

interface Sample {
  t: number;
  alt: number;
  x: number;
  y: number;
  tilt: number;
  grounded: boolean;
}

function play(config: Config, seconds: number, input: (t: number) => Input, each?: (s: Sample, p: Vector3) => void): Sample[] {
  const d = driver!;
  const out: Sample[] = [];
  const p = new Vector3();
  const a = new Vector3();
  const u = new Vector3();
  const l = new Vector3();
  let t = 0;
  while (t < seconds) {
    const dt = (1 / config.hz) * (1 + (rnd() * 2 - 1) * config.jitter);
    d.frame(dt, input(t));
    t += dt;
    d.pos(p);
    d.axis(a);
    upAt(p, u);
    worldToLocal(p, l);
    const s: Sample = {
      t,
      alt: p.length() - R,
      x: l.x,
      y: l.y,
      tilt: (Math.acos(Math.min(1, Math.max(-1, a.dot(u)))) * 180) / Math.PI,
      grounded: d.grounded(),
    };
    out.push(s);
    each?.(s, p);
  }
  return out;
}

const std = (v: number[]) => {
  const m = v.reduce((s, x) => s + x, 0) / Math.max(1, v.length);
  return Math.sqrt(v.reduce((s, x) => s + (x - m) ** 2, 0) / Math.max(1, v.length));
};
const max = (v: number[]) => v.reduce((s, x) => Math.max(s, x), -Infinity);
const min = (v: number[]) => v.reduce((s, x) => Math.min(s, x), Infinity);

const scenarios: Record<string, (c: Config) => Record<string, number | boolean>> = {
  /** One full lap running. */
  lap(c) {
    boxes!.set([]);
    driver!.teleport(0, 0, 0.73);
    play(c, 1, () => ({ forward: 0 }));
    const p0 = driver!.pos(new Vector3());
    const up0 = p0.clone().normalize();
    const h0 = headingToVector(0.73, p0);
    const axis = up0.clone().cross(h0).normalize();
    let dist = 0;
    let side = 0;
    let lap = 0;
    const prev = p0.clone();
    const alts: number[] = [];
    const tilts: number[] = [];
    const speeds: number[] = [];
    let air = 0;
    let n = 0;
    let lastT = 0;
    play(c, 170, () => ({ forward: lap ? 0 : 1, run: true }), (s, p) => {
      const step = p.distanceTo(prev);
      if (!lap) {
        dist += step;
        side = Math.max(side, Math.abs(Math.asin(p.clone().normalize().dot(axis))) * R);
        if (s.t > 3) {
          alts.push(s.alt);
          tilts.push(s.tilt);
          speeds.push(step / (s.t - lastT));
          if (!s.grounded) air++;
          n++;
        }
        if (dist >= 2 * Math.PI * R) lap = s.t;
      }
      lastT = s.t;
      prev.copy(p);
    });
    const end = driver!.pos(new Vector3());
    return {
      finished: lap > 0,
      lapSeconds: lap,
      meanSpeed: speeds.reduce((a, b) => a + b, 0) / Math.max(1, speeds.length),
      speedStd: std(speeds),
      altMean: alts.reduce((a, b) => a + b, 0) / Math.max(1, alts.length),
      altMin: min(alts),
      altMax: max(alts),
      altStd: std(alts),
      maxTiltDeg: max(tilts),
      maxSideDrift: side,
      notGroundedFrames: air,
      frames: n,
      endDistanceFromStart: end.distanceTo(p0),
    };
  },
  walk(c) {
    boxes!.set([]);
    driver!.teleport(10, -20, 0.2);
    play(c, 1, () => ({ forward: 0 }));
    const s = play(c, 6, () => ({ forward: 1 })).filter((q) => q.t > 2);
    const a = s[0]!;
    const b = s[s.length - 1]!;
    const speed = Math.hypot(b.x - a.x, b.y - a.y) / (b.t - a.t);
    const stopAt = s[s.length - 1]!;
    const st = play(c, 4, () => ({ forward: 0 }));
    const e = st[st.length - 1]!;
    const idle = play(c, 20, () => ({ forward: 0 }));
    const f = idle[idle.length - 1]!;
    return {
      walkSpeed: speed,
      stopDistance: Math.hypot(e.x - stopAt.x, e.y - stopAt.y),
      idleDrift20s: Math.hypot(f.x - e.x, f.y - e.y),
      altStd: std(s.map((q) => q.alt)),
    };
  },
  jump(c) {
    boxes!.set([]);
    driver!.teleport(-20, 15, 0);
    play(c, 1.5, () => ({ forward: 0 }));
    const base = play(c, 0.5, () => ({ forward: 0 })).at(-1)!.alt;
    const s = play(c, 2.5, (t) => ({ forward: 0, jump: t < 0.08 }));
    const air = s.filter((q) => !q.grounded);
    return {
      apex: max(s.map((q) => q.alt)) - base,
      airSeconds: air.length ? air[air.length - 1]!.t - air[0]!.t : 0,
      undershoot: min(s.map((q) => q.alt)) - base,
      settleError: s.at(-1)!.alt - base,
    };
  },
  curb(c) {
    const out: Record<string, number | boolean> = {};
    for (const h of [0.15, 0.22, 0.32]) {
      boxes!.set([{ x: 0, y: 4, z: h - 0.5, size: [6, 3, 1] }]);
      driver!.teleport(0, 0, 0);
      play(c, 1, () => ({ forward: 0 }));
      const s = play(c, 6, () => ({ forward: 1 }));
      const rates = s.slice(1).map((q, i) => Math.abs(q.alt - s[i]!.alt) / (q.t - s[i]!.t));
      out[`crossed_${h}`] = s.at(-1)!.y > 6;
      out[`overshoot_${h}`] = max(s.map((q) => q.alt)) - h;
      out[`maxVerticalSpeed_${h}`] = max(rates);
      out[`maxTilt_${h}`] = max(s.map((q) => q.tilt));
    }
    return out;
  },
  wall(c) {
    boxes!.set([{ x: 0, y: 6, z: 1.5, size: [10, 1, 4] }]);
    driver!.teleport(0, 0, 0);
    play(c, 1, () => ({ forward: 0 }));
    play(c, 4, () => ({ forward: 1, run: true }));
    const s = play(c, 6, () => ({ forward: 1, run: true }));
    return {
      jitterY: max(s.map((q) => q.y)) - min(s.map((q) => q.y)),
      jitterX: max(s.map((q) => q.x)) - min(s.map((q) => q.x)),
      jitterAlt: max(s.map((q) => q.alt)) - min(s.map((q) => q.alt)),
      penetration: max(s.map((q) => q.y)) - (5.5 - BODY.radius),
      maxTilt: max(s.map((q) => q.tilt)),
    };
  },
  slope(c) {
    const t = (30 * Math.PI) / 180;
    boxes!.set([{ x: 0, y: 2 + 3 * Math.cos(t), z: 3 * Math.sin(t) - 0.5, size: [6, 6, 1], tilt: t }]);
    driver!.teleport(0, 0, 0);
    play(c, 1, () => ({ forward: 0 }));
    const up = play(c, 3.4, () => ({ forward: 1 }));
    const a = play(c, 1, () => ({ forward: 0 })).at(-1)!;
    const s = play(c, 10, () => ({ forward: 0 }));
    const b = s.at(-1)!;
    return {
      climbed: a.alt,
      drift10s: Math.hypot(b.x - a.x, b.y - a.y),
      climbAltStd: std(up.slice(1).map((q, i) => q.alt - up[i]!.alt)),
      maxTilt: max(up.map((q) => q.tilt)),
    };
  },
};

(window as unknown as { __run(name: string, c: Config): Record<string, number | boolean> }).__run = (name, c) => {
  seed = 7;
  return scenarios[name]!(c);
};

createRoot(document.getElementById('root')!).render(<App />);
