/**
 * Rapier world (no world gravity: it points to the planet centre and is applied by the controller), static colliders,
 * player body and the fixed-step loop. Nothing is rendered here.
 */
import { useFrame, useThree } from '@react-three/fiber';
import { CapsuleCollider, Physics, RigidBody, useRapier, type RapierRigidBody } from '@react-three/rapier';
import { useEffect, useRef, type ReactNode } from 'react';
import { Vector3 } from 'three';
import { loadGltf } from '../components/assets';
import { input } from '../interactions/input';
import { frameStats } from '../store/frameStats';
import { runtime } from '../store/runtime';
import { buildBlockout, buildFromScene, type ColliderSet } from './colliders';
import { BODY, FIXED_DT } from './config';
import { PlanetController } from './controller';
import { ORDER, engine } from './loop';
import { player } from './player';
import { physics } from './queries';

export const COLLIDERS_URL = '/world/colliders.glb';

export function PhysicsWorld({ children, onReady }: { children?: ReactNode; onReady?: () => void }) {
  return (
    <Physics gravity={[0, 0, 0]} timeStep={FIXED_DT} interpolate={false} paused>
      <Simulation onReady={onReady} />
      {children}
    </Physics>
  );
}

const _centre = new Vector3();

function Simulation({ onReady }: { onReady?: () => void }) {
  const { world, rapier, step } = useRapier();
  const gl = useThree((s) => s.gl);
  const body = useRef<RapierRigidBody>(null);
  const ready = useRef(onReady);
  ready.current = onReady;

  // Static collision, then the player on top of it.
  useEffect(() => {
    let set: ColliderSet | null = null;
    let dead = false;
    void (async () => {
      const gltf = await loadGltf(COLLIDERS_URL).catch(() => null);
      if (dead) return;
      set = gltf ? buildFromScene(rapier, world, gltf.scene) : buildBlockout(rapier, world);
      if (set.colliders.length === 0) set = buildBlockout(rapier, world);
      world.step();
      physics.attach(rapier, world, set, body.current);
      player.colliders = set;
      const controller = new PlanetController(rapier, world, body.current);
      controller.safety = set.safety;
      player.attach(controller);
      ready.current?.();
    })();
    return () => {
      dead = true;
      physics.detach();
      player.controller = null;
      player.colliders = null;
      set?.dispose();
    };
  }, [world, rapier]);

  useEffect(() => {
    const off = [
      engine.onFrame(ORDER.input, (dt) => input.update(dt)),
      engine.onFixed(0, (dt) => player.fixed(dt)),
      engine.onFixed(100, (dt) => {
        const c = player.controller;
        if (!c) return;
        // The body follows the controller so that sensors and dynamic props can feel her.
        const b = body.current;
        if (b) {
          b.setNextKinematicTranslation(_centre.copy(c.pos).addScaledVector(c.up, c.centre));
          b.setNextKinematicRotation(runtime.player.quat);
        }
        step(dt);
      }),
      engine.onFrame(ORDER.player, () => player.publish()),
    ];
    return () => off.forEach((f) => f());
  }, [step]);

  // Every pass of the post-processing chain counts in the statistics, not only the last one.
  useEffect(() => {
    gl.info.autoReset = false;
    return () => {
      gl.info.autoReset = true;
    };
  }, [gl]);

  useFrame((_, dt) => {
    gl.info.reset();
    // A stall (tab in the background, a test stepping the game) is not a frame time.
    if (dt < 0.25 && runtime.realtime) frameStats.push(dt * 1000);
    if (runtime.realtime) engine.update(dt);
  }, -100);

  return (
    <RigidBody ref={body} type="kinematicPosition" colliders={false} canSleep={false}>
      <CapsuleCollider args={[(BODY.height - BODY.hover) / 2 - BODY.radius, BODY.radius]} />
    </RigidBody>
  );
}
