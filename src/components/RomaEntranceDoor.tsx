/**
 * Photo 1's iconic handcrafted double dark-wood multi-pane entrance door at the end of La Mangiatoia's
 * arched entrance tunnel (ry = -3.0). Upgraded with raised beveled molding frames, brass kickplates,
 * profiled 3x3 muntin grid, brass barrel hinges, central lock escutcheon & bolt, and sculpted arched
 * brass pull handles on rosettes. Smoothly swings open inward as Gioia approaches.
 */
import { useFrame } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import * as THREE from 'three';
import { lookQuaternion, upAt } from '../physics/planet';
import { runtime } from '../store/runtime';
import { romaToWorld, worldToRoma } from '../story/roma';

const LEAF_W = 1.50;
const LEAF_H = 2.54;
const PANEL_H = 0.96;

function DoorLeaf({
  side,
  woodMat,
  moldingMat,
  panelMat,
  glassMat,
  brassMat,
  darkBrassMat,
}: {
  side: -1 | 1;
  woodMat: THREE.MeshStandardMaterial;
  moldingMat: THREE.MeshStandardMaterial;
  panelMat: THREE.MeshStandardMaterial;
  glassMat: THREE.MeshStandardMaterial;
  brassMat: THREE.MeshStandardMaterial;
  darkBrassMat: THREE.MeshStandardMaterial;
}) {
  // Pivot is at outer jamb; leaf center sits inward by +LEAF_W/2 (left) or -LEAF_W/2 (right)
  const cx = -side * (LEAF_W * 0.5);
  const innerEdgeX = -side * (LEAF_W - 0.01);
  const handleX = -side * (LEAF_W - 0.14);
  const glassCenterY = PANEL_H + (LEAF_H - PANEL_H - 0.12) * 0.5;
  const glassH = LEAF_H - PANEL_H - 0.16;
  const glassW = LEAF_W - 0.22;

  return (
    <group>
      {/* Solid dark-oak lower kickboard with brass kickplate & twin raised beveled molding panels */}
      <mesh position={[cx, PANEL_H * 0.5, 0]} material={woodMat} castShadow receiveShadow>
        <boxGeometry args={[LEAF_W - 0.015, PANEL_H, 0.072]} />
      </mesh>
      {/* Polished brass kickplate along bottom edge (both sides) */}
      <mesh position={[cx, 0.085, 0]} material={darkBrassMat}>
        <boxGeometry args={[LEAF_W - 0.06, 0.14, 0.078]} />
      </mesh>
      {/* Twin stepped raised molding panels (left & right sub-panels on both faces!) */}
      {([-0.33, 0.33] as const).map((px) =>
        ([-1, 1] as const).map((fz) => (
          <group key={`pan_${px}_${fz}`} position={[cx + px, PANEL_H * 0.54, fz * 0.038]}>
            <mesh material={moldingMat}>
              <boxGeometry args={[0.56, 0.64, 0.018]} />
            </mesh>
            <mesh position={[0, 0, fz * 0.010]} material={panelMat}>
              <boxGeometry args={[0.46, 0.54, 0.014]} />
            </mesh>
          </group>
        )),
      )}

      {/* Horizontal molded lock rail separating lower panels & upper 3x3 glazing */}
      <mesh position={[cx, PANEL_H, 0]} material={moldingMat}>
        <boxGeometry args={[LEAF_W - 0.012, 0.085, 0.084]} />
      </mesh>

      {/* Outer & inner vertical stiles + top rail framing the 3x3 multi-pane glass */}
      <mesh position={[-side * 0.068, PANEL_H + (LEAF_H - PANEL_H) * 0.5, 0]} material={woodMat} castShadow>
        <boxGeometry args={[0.135, LEAF_H - PANEL_H, 0.072]} />
      </mesh>
      <mesh position={[-side * (LEAF_W - 0.068), PANEL_H + (LEAF_H - PANEL_H) * 0.5, 0]} material={woodMat} castShadow>
        <boxGeometry args={[0.135, LEAF_H - PANEL_H, 0.072]} />
      </mesh>
      <mesh position={[cx, LEAF_H - 0.068, 0]} material={woodMat} castShadow>
        <boxGeometry args={[LEAF_W - 0.015, 0.135, 0.072]} />
      </mesh>
      {/* Center meeting astragal molding strip on right leaf */}
      {side === 1 && (
        <mesh position={[innerEdgeX, LEAF_H * 0.5, 0]} material={moldingMat}>
          <boxGeometry args={[0.034, LEAF_H - 0.02, 0.084]} />
        </mesh>
      )}

      {/* Crisp profiled 3x3 dark-wood muntin grid bars (exact Photo 1 window divisions!) */}
      {([-1 / 6, 1 / 6] as const).map((frac) => (
        <mesh key={`v_${frac}`} position={[cx + frac * glassW, glassCenterY, 0]} material={woodMat}>
          <boxGeometry args={[0.038, glassH, 0.056]} />
        </mesh>
      ))}
      {([-1 / 6, 1 / 6] as const).map((frac) => (
        <mesh key={`h_${frac}`} position={[cx, glassCenterY + frac * glassH, 0]} material={woodMat}>
          <boxGeometry args={[glassW, 0.038, 0.056]} />
        </mesh>
      ))}

      {/* Warm translucent multi-pane window glass letting interior restaurant light glow into the tunnel */}
      <mesh position={[cx, glassCenterY, 0]} material={glassMat}>
        <boxGeometry args={[glassW, glassH, 0.018]} />
      </mesh>

      {/* 3 Heavy Brass Barrel Hinges along the outer jamb */}
      {([0.32, 1.28, 2.22] as const).map((hy) => (
        <group key={`hng_${hy}`} position={[0, hy, 0]}>
          <mesh material={darkBrassMat}>
            <cylinderGeometry args={[0.018, 0.018, 0.13, 10]} />
          </mesh>
          <mesh position={[0, 0.072, 0]} material={brassMat}>
            <sphereGeometry args={[0.020, 8, 8]} />
          </mesh>
          <mesh position={[0, -0.072, 0]} material={brassMat}>
            <sphereGeometry args={[0.020, 8, 8]} />
          </mesh>
        </group>
      ))}

      {/* Central Brass Lock Escutcheon Plate + Keyhole & Bolt */}
      {([-0.042, 0.042] as const).map((lz) => (
        <group key={`lk_${lz}`} position={[handleX, 0.96, lz]}>
          <mesh material={darkBrassMat}>
            <boxGeometry args={[0.055, 0.16, 0.012]} />
          </mesh>
          <mesh position={[0, -0.03, lz > 0 ? 0.012 : -0.012]} rotation={[Math.PI / 2, 0, 0]} material={brassMat}>
            <cylinderGeometry args={[0.012, 0.012, 0.016, 10]} />
          </mesh>
        </group>
      ))}

      {/* Sculpted Arched Bridge Pull Handles in Polished Brass with Top/Bottom Rosettes (both sides!) */}
      {([-1, 1] as const).map((hz) => (
        <group key={`bh_${hz}`} position={[handleX, 1.18, hz * 0.040]}>
          {/* Backplate rosettes */}
          {([-0.14, 0.14] as const).map((ry) => (
            <group key={`ros_${ry}`} position={[0, ry, 0]}>
              <mesh rotation={[Math.PI / 2, 0, 0]} material={darkBrassMat}>
                <cylinderGeometry args={[0.026, 0.028, 0.012, 12]} />
              </mesh>
              <mesh position={[0, 0, hz * 0.028]} rotation={[Math.PI / 2, 0, 0]} material={brassMat}>
                <cylinderGeometry args={[0.011, 0.013, 0.052, 10]} />
              </mesh>
            </group>
          ))}
          {/* Curved sculpted vertical grip bar */}
          <mesh position={[0, 0, hz * 0.054]} material={brassMat}>
            <cylinderGeometry args={[0.014, 0.014, 0.30, 12]} />
          </mesh>
          <mesh position={[0, 0, hz * 0.056]} material={brassMat}>
            <sphereGeometry args={[0.019, 10, 10]} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

export function RomaEntranceDoor() {
  const leftRef = useRef<THREE.Group>(null);
  const rightRef = useRef<THREE.Group>(null);
  const angleRef = useRef(0);

  const { pos, quat, mats } = useMemo(() => {
    const p0 = romaToWorld(0.0, -3.0, 0.075);
    const pIn = romaToWorld(0.0, -2.0, 0.075);
    const up = upAt(p0);
    const fwd = pIn.clone().sub(p0).normalize();
    const q = lookQuaternion(fwd, up);

    return {
      pos: p0,
      quat: q,
      mats: {
        wood: new THREE.MeshStandardMaterial({ color: '#3b2416', roughness: 0.48, metalness: 0.08 }),
        molding: new THREE.MeshStandardMaterial({ color: '#4c301e', roughness: 0.44, metalness: 0.10 }),
        panel: new THREE.MeshStandardMaterial({ color: '#2b180e', roughness: 0.56, metalness: 0.06 }),
        glass: new THREE.MeshStandardMaterial({
          color: '#ffe4b8',
          emissive: '#ffbe66',
          emissiveIntensity: 0.24,
          roughness: 0.10,
          metalness: 0.22,
          transparent: true,
          opacity: 0.40,
        }),
        brass: new THREE.MeshStandardMaterial({ color: '#dfb04c', roughness: 0.20, metalness: 0.90 }),
        darkBrass: new THREE.MeshStandardMaterial({ color: '#a87d34', roughness: 0.32, metalness: 0.85 }),
      },
    };
  }, []);

  useFrame((_, dt) => {
    const r = worldToRoma(runtime.player.pos);
    let target = 0;
    if (r) {
      const dist = Math.hypot(r[0], r[1] + 3.0);
      if (dist < 2.85) target = 1.44;
    }
    const alpha = 1 - Math.exp(-5.8 * Math.min(dt, 0.05));
    angleRef.current += (target - angleRef.current) * alpha;

    if (leftRef.current) leftRef.current.rotation.y = angleRef.current;
    if (rightRef.current) rightRef.current.rotation.y = -angleRef.current;

    const night = Math.min(1, runtime.timeOfDay * 0.85);
    mats.glass.emissiveIntensity = 0.20 + night * 0.55;
  });

  return (
    <group name="roma_entrance_wooden_door" position={pos} quaternion={quat}>
      <group ref={leftRef} position={[-1.52, 0, 0]}>
        <DoorLeaf
          side={-1}
          woodMat={mats.wood}
          moldingMat={mats.molding}
          panelMat={mats.panel}
          glassMat={mats.glass}
          brassMat={mats.brass}
          darkBrassMat={mats.darkBrass}
        />
      </group>
      <group ref={rightRef} position={[1.52, 0, 0]}>
        <DoorLeaf
          side={1}
          woodMat={mats.wood}
          moldingMat={mats.molding}
          panelMat={mats.panel}
          glassMat={mats.glass}
          brassMat={mats.brass}
          darkBrassMat={mats.darkBrass}
        />
      </group>
    </group>
  );
}
