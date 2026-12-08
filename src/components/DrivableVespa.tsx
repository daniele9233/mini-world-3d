/**
 * 10/10 Rosso Corsa Italian Vespa scooter loaded from `public/world/vespa.glb`.
 * Renders right in La Piazza at startup, animates steering fork, spinning front & rear wheels,
 * retractable center kickstand, warm night headlight, and bright ruby brake light!
 */
import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { piazzaReflection } from '../world/WorldVisual';
import { VehicleShadow, NumberPlate } from './VehicleSurface';
import { loadGltf } from './assets';
import { engine, ORDER } from '../physics/loop';
import { player } from '../physics/player';
import { runtime } from '../store/runtime';
import { vespa } from '../story/vespa';

export function DrivableVespa() {
  const groupRef = useRef<THREE.Group>(null!);
  const steerRef = useRef<THREE.Object3D | null>(null);
  const wheelFRef = useRef<THREE.Object3D | null>(null);
  const wheelRRef = useRef<THREE.Object3D | null>(null);
  const standRef = useRef<THREE.Object3D | null>(null);
  const reflective = useRef(new Set<THREE.MeshStandardMaterial>());
  const headMatRef = useRef<THREE.MeshStandardMaterial | null>(null);
  const tailMatRef = useRef<THREE.MeshStandardMaterial | null>(null);
  const [sceneRoot, setSceneRoot] = useState<THREE.Group | null>(null);

  useEffect(() => {
    let alive = true;
    void loadGltf('/world/vespa.glb').then((gltf) => {
      if (!alive || !gltf) return;
      const root = gltf.scene;
      steerRef.current = root.getObjectByName('Vespa_Steer') ?? null;
      vespa.grips.Left = root.getObjectByName('Grip_-1') ?? null;
      vespa.grips.Right = root.getObjectByName('Grip_1') ?? null;
      wheelFRef.current = root.getObjectByName('Vespa_Wheel_F') ?? null;
      wheelRRef.current = root.getObjectByName('Vespa_Wheel_R') ?? null;
      standRef.current = root.getObjectByName('Vespa_Stand') ?? null;

      root.traverse((o) => {
        if (!(o instanceof THREE.Mesh)) return;
        o.castShadow = true;
        o.receiveShadow = true;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        for (const m of mats) {
          if (!(m instanceof THREE.MeshStandardMaterial)) continue;
          if (/^Vespa_(Red|Alloy|Chrome|Mirror|Leather)$/.test(m.name)) reflective.current.add(m);
          if (m.name === 'Vespa_Headlight') {
            headMatRef.current = m;
          } else if (m.name === 'Vespa_Taillight') {
            tailMatRef.current = m;
          } else if (m.name === 'Vespa_Chrome') {
            m.envMapIntensity = 1.05;
          } else if (m.name === 'Vespa_Red') {
            m.envMapIntensity = 0.72;
          } else {
            m.envMapIntensity = 0.85;
          }
          m.needsUpdate = true;
        }
      });

      setSceneRoot(root);
    });
    return () => {
      alive = false;
      reflective.current.clear();
      vespa.grips.Left = null;
      vespa.grips.Right = null;
    };
  }, []);

  // Publish the scooter and both grips before Gioia's pose is solved for this frame.
  useEffect(() => engine.onFrame(ORDER.vehicle, (_, real) => {
    const grp = groupRef.current;
    if (!grp) return;
    if (player.controller) vespa.ensureGrounded(player.controller);
    vespa.syncRender(Math.min(real, 0.05));

    const env = vespa.pos.y > 85 ? piazzaReflection.texture : null;
    for (const m of reflective.current) {
      if (m.envMap === env) continue;
      m.envMap = env;
      m.envMapIntensity = env ? (m.metalness > .7 ? 1.7 : 1.03) : .67;
      m.needsUpdate = true;
    }
    grp.position.copy(vespa.pos);
    grp.quaternion.copy(vespa.quat);

    if (steerRef.current) steerRef.current.rotation.y = vespa.steer;
    if (wheelFRef.current) wheelFRef.current.rotation.x = vespa.wheelAngle;
    if (wheelRRef.current) wheelRRef.current.rotation.x = vespa.wheelAngle;
    if (standRef.current) standRef.current.rotation.x = -(1 - vespa.standT) * 1.32;

    const night = Math.min(1, runtime.timeOfDay * 0.9);
    if (headMatRef.current) {
      headMatRef.current.emissiveIntensity = (vespa.riding ? 1.15 : 0.35) + night * 2.2;
    }
    if (tailMatRef.current) {
      tailMatRef.current.emissiveIntensity = (vespa.braking ? 3.2 : vespa.riding ? 0.9 : 0.3) + night * 1.1;
    }
  }), []);

  return (
    <group ref={groupRef} name="drivable_red_vespa">
      {sceneRoot && <>
        <primitive object={sceneRoot} />
        <VehicleShadow width={.83} length={2.04} />
        <NumberPlate text="GI  030" scooter />
      </>}
    </group>
  );
}
