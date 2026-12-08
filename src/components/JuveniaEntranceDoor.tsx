/**
 * Automatic sliding glass entrance doors of Palestra Juvenia (Via Ischia di Castro)
 * positioned at local (-3.8, +9.4, z = 0.64 m). Slides smoothly open when Gioia approaches.
 */
import { useFrame } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import * as THREE from 'three';
import { lookQuaternion, upAt } from '../physics/planet';
import { runtime } from '../store/runtime';
import { juveniaToWorld, worldToJuvenia } from '../story/juvenia';

export function JuveniaEntranceDoor() {
  const leftRef = useRef<THREE.Group>(null);
  const rightRef = useRef<THREE.Group>(null);
  const slideRef = useRef(0);

  const { pos, quat, mats } = useMemo(() => {
    const p0 = juveniaToWorld(-3.8, 9.4, 0.64);
    const pIn = juveniaToWorld(-4.8, 9.4, 0.64); // facing West into the reception lobby
    const up = upAt(p0);
    const fwd = pIn.clone().sub(p0).normalize();
    const q = lookQuaternion(fwd, up);

    return {
      pos: p0,
      quat: q,
      mats: {
        frame: new THREE.MeshStandardMaterial({ color: '#22262c', roughness: 0.36, metalness: 0.72 }),
        teal: new THREE.MeshStandardMaterial({ color: '#1c6c6e', roughness: 0.40, metalness: 0.35 }),
        chrome: new THREE.MeshStandardMaterial({ color: '#d8dee4', roughness: 0.18, metalness: 0.90 }),
        glass: new THREE.MeshPhysicalMaterial({
          color: '#d8eef8',
          emissive: '#9ad0e8',
          emissiveIntensity: 0.12,
          roughness: 0.06,
          metalness: 0.12,
          transparent: true,
          opacity: 0.34,
        }),
      },
    };
  }, []);

  useFrame((_, dt) => {
    const j = worldToJuvenia(runtime.player.pos);
    let target = 0;
    if (j) {
      const dist = Math.hypot(j[0] + 3.8, j[1] - 9.4);
      if (dist < 3.1) target = 0.98;
    }
    const alpha = 1 - Math.exp(-6.2 * Math.min(dt, 0.05));
    slideRef.current += (target - slideRef.current) * alpha;
    if (leftRef.current) leftRef.current.position.x = -0.58 - slideRef.current;
    if (rightRef.current) rightRef.current.position.x = 0.58 + slideRef.current;
    const night = Math.min(1, runtime.timeOfDay * 0.85);
    mats.glass.emissiveIntensity = 0.10 + night * 0.35;
  });

  const leafW = 1.16;
  const leafH = 2.48;
  return (
    <group name="juvenia_sliding_glass_doors" position={pos} quaternion={quat}>
      {/* Automatic sensor header bar */}
      <mesh position={[0, leafH + 0.06, 0]} material={mats.frame}>
        <boxGeometry args={[2.56, 0.12, 0.14]} />
      </mesh>
      {/* Left sliding glass leaf */}
      <group ref={leftRef} position={[-0.58, 0, 0]}>
        <mesh position={[0, leafH * 0.5, 0]} material={mats.glass}>
          <boxGeometry args={[leafW - 0.10, leafH - 0.14, 0.025]} />
        </mesh>
        <mesh position={[-leafW * 0.5 + 0.03, leafH * 0.5, 0]} material={mats.frame}>
          <boxGeometry args={[0.06, leafH, 0.055]} />
        </mesh>
        <mesh position={[leafW * 0.5 - 0.03, leafH * 0.5, 0]} material={mats.frame}>
          <boxGeometry args={[0.06, leafH, 0.055]} />
        </mesh>
        <mesh position={[0, 0.04, 0]} material={mats.frame}>
          <boxGeometry args={[leafW, 0.08, 0.055]} />
        </mesh>
        <mesh position={[0, leafH - 0.04, 0]} material={mats.frame}>
          <boxGeometry args={[leafW, 0.08, 0.055]} />
        </mesh>
        {/* Safety teal horizontal band + stainless pull bar */}
        <mesh position={[0, 1.05, 0]} material={mats.teal}>
          <boxGeometry args={[leafW - 0.08, 0.09, 0.032]} />
        </mesh>
        <mesh position={[leafW * 0.5 - 0.14, 1.08, 0.045]} material={mats.chrome}>
          <cylinderGeometry args={[0.014, 0.014, 0.42, 8]} />
        </mesh>
      </group>
      {/* Right sliding glass leaf */}
      <group ref={rightRef} position={[0.58, 0, 0]}>
        <mesh position={[0, leafH * 0.5, 0]} material={mats.glass}>
          <boxGeometry args={[leafW - 0.10, leafH - 0.14, 0.025]} />
        </mesh>
        <mesh position={[-leafW * 0.5 + 0.03, leafH * 0.5, 0]} material={mats.frame}>
          <boxGeometry args={[0.06, leafH, 0.055]} />
        </mesh>
        <mesh position={[leafW * 0.5 - 0.03, leafH * 0.5, 0]} material={mats.frame}>
          <boxGeometry args={[0.06, leafH, 0.055]} />
        </mesh>
        <mesh position={[0, 0.04, 0]} material={mats.frame}>
          <boxGeometry args={[leafW, 0.08, 0.055]} />
        </mesh>
        <mesh position={[0, leafH - 0.04, 0]} material={mats.frame}>
          <boxGeometry args={[leafW, 0.08, 0.055]} />
        </mesh>
        <mesh position={[0, 1.05, 0]} material={mats.teal}>
          <boxGeometry args={[leafW - 0.08, 0.09, 0.032]} />
        </mesh>
        <mesh position={[-leafW * 0.5 + 0.14, 1.08, 0.045]} material={mats.chrome}>
          <cylinderGeometry args={[0.014, 0.014, 0.42, 8]} />
        </mesh>
      </group>
    </group>
  );
}
