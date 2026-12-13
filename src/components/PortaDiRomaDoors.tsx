/**
 * Modular automatic sliding glass entrance doors for Galleria Commerciale Porta di Roma (riserva_3):
 *   1. Ingresso Sud (Piano 0, Piazzale Decathlon) at local (6.1, 13.65, Z_0 = 3.14 m)
 *   2. Ingresso Principale Nord (Piano +1, under the Entrance Tower) at local (17.0, 15.85, Z_P1 = 7.24 m)
 * Both doors slide smoothly open as Gioia approaches and are pre-aligned for Phase 2 interior gallery linkage.
 */
import { useFrame } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import * as THREE from 'three';
import { lookQuaternion, upAt } from '../physics/planet';
import { runtime } from '../store/runtime';
import { PDR_Z_0, PDR_Z_P1, pdrToWorld, worldToPortaDiRoma } from '../story/portaDiRoma';

interface PortalProps {
  name: string;
  localX: number;
  localY: number;
  localZ: number;
  leafW: number;
  leafH: number;
  accentColor: string;
}

function SlidingPortal({ name, localX, localY, localZ, leafW, leafH, accentColor }: PortalProps) {
  const leftRef = useRef<THREE.Group>(null);
  const rightRef = useRef<THREE.Group>(null);
  const slideRef = useRef(0);

  const { pos, quat, mats } = useMemo(() => {
    const p0 = pdrToWorld(localX, localY, localZ);
    const pIn = pdrToWorld(localX, localY + 1.0, localZ); // facing North into the Galleria interior
    const up = upAt(p0);
    const fwd = pIn.clone().sub(p0).normalize();
    const q = lookQuaternion(fwd, up);

    return {
      pos: p0,
      quat: q,
      mats: {
        frame: new THREE.MeshStandardMaterial({ color: '#1e2329', roughness: 0.34, metalness: 0.78 }),
        accent: new THREE.MeshStandardMaterial({ color: accentColor, roughness: 0.38, metalness: 0.42 }),
        chrome: new THREE.MeshStandardMaterial({ color: '#dce2e8', roughness: 0.16, metalness: 0.92 }),
        glass: new THREE.MeshPhysicalMaterial({
          color: '#d4e8f6',
          emissive: '#f5cfa0',
          emissiveIntensity: 0.16,
          roughness: 0.05,
          metalness: 0.10,
          transparent: true,
          opacity: 0.34,
        }),
      },
    };
  }, [localX, localY, localZ, accentColor]);

  useFrame((_, dt) => {
    const p = worldToPortaDiRoma(runtime.player.pos);
    let target = 0;
    if (p) {
      const horiz = Math.hypot(p[0] - localX, p[1] - localY);
      const vert = Math.abs(p[2] - localZ);
      if (horiz < 3.4 && vert < 2.2) target = leafW * 0.82;
    }
    const alpha = 1 - Math.exp(-5.8 * Math.min(dt, 0.05));
    slideRef.current += (target - slideRef.current) * alpha;
    if (leftRef.current) leftRef.current.position.x = -leafW * 0.5 - slideRef.current;
    if (rightRef.current) rightRef.current.position.x = leafW * 0.5 + slideRef.current;
    const night = Math.min(1, runtime.timeOfDay * 0.85);
    mats.glass.emissiveIntensity = 0.14 + night * 0.42;
  });

  const renderLeaf = (side: -1 | 1) => (
    <>
      <mesh position={[0, leafH * 0.5, 0]} material={mats.glass}>
        <boxGeometry args={[leafW - 0.10, leafH - 0.14, 0.024]} />
      </mesh>
      <mesh position={[-leafW * 0.5 + 0.032, leafH * 0.5, 0]} material={mats.frame}>
        <boxGeometry args={[0.064, leafH, 0.056]} />
      </mesh>
      <mesh position={[leafW * 0.5 - 0.032, leafH * 0.5, 0]} material={mats.frame}>
        <boxGeometry args={[0.064, leafH, 0.056]} />
      </mesh>
      <mesh position={[0, 0.055, 0]} material={mats.frame}>
        <boxGeometry args={[leafW, 0.11, 0.056]} />
      </mesh>
      <mesh position={[0, leafH - 0.045, 0]} material={mats.frame}>
        <boxGeometry args={[leafW, 0.09, 0.056]} />
      </mesh>
      {/* Architectural frosted safety band & vertical stainless pull bars */}
      <mesh position={[0, 1.12, 0]} material={mats.accent}>
        <boxGeometry args={[leafW - 0.09, 0.075, 0.030]} />
      </mesh>
      <mesh position={[-side * (leafW * 0.5 - 0.15), 1.14, 0.042]} material={mats.chrome}>
        <cylinderGeometry args={[0.015, 0.015, 0.56, 8]} />
      </mesh>
    </>
  );

  return (
    <group name={name} position={pos} quaternion={quat}>
      {/* Automatic sensor transom header bar */}
      <mesh position={[0, leafH + 0.07, 0]} material={mats.frame}>
        <boxGeometry args={[leafW * 2 + 0.36, 0.14, 0.16]} />
      </mesh>
      <group ref={leftRef} position={[-leafW * 0.5, 0, 0]}>
        {renderLeaf(-1)}
      </group>
      <group ref={rightRef} position={[leafW * 0.5, 0, 0]}>
        {renderLeaf(1)}
      </group>
    </group>
  );
}

export function PortaDiRomaDoors() {
  return (
    <>
      <SlidingPortal
        name="pdr_ingresso_sud_doors"
        localX={6.1}
        localY={13.65}
        localZ={PDR_Z_0}
        leafW={1.58}
        leafH={2.84}
        accentColor="#c8a97e"
      />
      <SlidingPortal
        name="pdr_ingresso_nord_doors"
        localX={17.0}
        localY={15.85}
        localZ={PDR_Z_P1}
        leafW={1.50}
        leafH={2.96}
        accentColor="#d8dee4"
      />
    </>
  );
}
