/**
 * Museum-grade 10/10 twin-engine Italian touring aircraft (loaded from Blender PBR `public/world/plane.glb`),
 * with counter-rotating 3-blade variable-pitch propellers, transparent glazed cockpit & interior avionics,
 * warm cabin windows at dusk/night, pulsing tail anti-collision strobe & twin delicate vapor contrails.
 * Oriented with nose pointing along -Z (standard Three.js lookQuaternion forward).
 */
import { useFrame } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { loadGltf } from './assets';
import { runtime } from '../store/runtime';
import { globeFlight } from '../story/globeFlight';

const MAX_TRAIL = 72;
const _up = new THREE.Vector3();
const _tan = new THREE.Vector3();
const _side = new THREE.Vector3();
const _pLeft = new THREE.Vector3();
const _pRight = new THREE.Vector3();

function makeTrailGeo(): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry();
  const pos = new Float32Array(MAX_TRAIL * 2 * 3);
  const col = new Float32Array(MAX_TRAIL * 2 * 4);
  const idx: number[] = [];
  for (let i = 0; i < MAX_TRAIL - 1; i++) {
    const a = i * 2;
    idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 4));
  g.setIndex(idx);
  g.setDrawRange(0, 0);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 220);
  return g;
}

export function FlightPlane() {
  const groupRef = useRef<THREE.Group>(null!);
  const propL = useRef<THREE.Object3D | null>(null);
  const propR = useRef<THREE.Object3D | null>(null);
  const paint = useRef(new Set<THREE.MeshStandardMaterial>());
  const cabinMat = useRef<THREE.MeshStandardMaterial | null>(null);
  const strobeMat = useRef<THREE.MeshBasicMaterial>(null!);
  const trailLRef = useRef<THREE.Mesh>(null!);
  const trailRRef = useRef<THREE.Mesh>(null!);
  const [planeScene, setPlaneScene] = useState<THREE.Group | null>(null);

  const geos = useMemo(
    () => ({
      trailL: makeTrailGeo(),
      trailR: makeTrailGeo(),
    }),
    [],
  );

  const trailMat = useMemo(
    () =>
      new THREE.MeshBasicMaterial({
        vertexColors: true,
        transparent: true,
        opacity: 0.65,
        depthWrite: false,
        side: THREE.DoubleSide,
      }),
    [],
  );

  const propDiscMat = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    const ctx = c.getContext('2d');
    if (ctx) {
      const cx = 128, cy = 128;
      // Soft radial feathered motion blur with subtle 3-blade rotor sweep & golden safety tip ring
      const g = ctx.createRadialGradient(cx, cy, 22, cx, cy, 126);
      g.addColorStop(0.0, 'rgba(30,32,36,0.0)');
      g.addColorStop(0.18, 'rgba(42,44,48,0.16)');
      g.addColorStop(0.76, 'rgba(72,74,78,0.11)');
      g.addColorStop(0.86, 'rgba(232,188,68,0.22)');
      g.addColorStop(0.94, 'rgba(232,188,68,0.18)');
      g.addColorStop(1.0, 'rgba(232,188,68,0.0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, 126, 0, Math.PI * 2);
      ctx.fill();
      // Subtle swept motion-blur arcs
      for (let i = 0; i < 3; i++) {
        const a0 = (i * Math.PI * 2) / 3;
        ctx.fillStyle = 'rgba(28,30,34,0.10)';
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, 122, a0, a0 + 0.55);
        ctx.closePath();
        ctx.fill();
      }
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return new THREE.MeshBasicMaterial({
      map: tex,
      transparent: true,
      opacity: 0.72,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
  }, []);

  useEffect(() => {
    let alive = true;
    void loadGltf('/world/plane.glb').then((gltf) => {
      if (!alive || !gltf) return;
      const root = gltf.scene;
      propL.current = root.getObjectByName('Prop_L') ?? null;
      propR.current = root.getObjectByName('Prop_R') ?? null;

      root.traverse((o) => {
        if (!(o instanceof THREE.Mesh)) return;
        o.castShadow = true;
        o.receiveShadow = true;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        for (const m of mats) {
          if (!(m instanceof THREE.MeshStandardMaterial)) continue;
          if (m.name === 'Cabin_Window_Glow') {
            cabinMat.current = m;
            m.envMapIntensity = 1.2;
          } else if (m.name === 'Cockpit_Glass') {
            m.transparent = true;
            m.opacity = 0.44;
            m.depthWrite = false;
            m.roughness = 0.05;
            m.metalness = 0.12;
            m.envMapIntensity = 2.2;
          } else if (m.name === 'Chrome_Polished' || m.name === 'Livery_Gold') {
            m.envMapIntensity = 1.9;
          } else if (m.name === 'Livery_Burgundy' || m.name === 'Airframe_Pearl' || m.name === 'Wing_Skin') {
            paint.current.add(m);
            m.envMapIntensity = 1.10;
          } else {
            m.envMapIntensity = 1.15;
          }
          m.needsUpdate = true;
        }
      });

      setPlaneScene(root);
    });
    return () => {
      alive = false;
      paint.current.clear();
    };
  }, []);

  useFrame(({ clock }, dt) => {
    const grp = groupRef.current;
    const tL = trailLRef.current;
    const tR = trailRRef.current;
    if (!grp || !tL || !tR) return;

    const vis = globeFlight.active && globeFlight.planeVisible;
    grp.visible = vis;
    if (vis) {
      grp.position.copy(globeFlight.planePos);
      grp.quaternion.copy(globeFlight.planeQuat);
      grp.scale.setScalar(globeFlight.planeScale);

      // Spin counter-rotating 3-blade twin propellers smoothly
      const spin = dt * 42;
      if (propL.current) propL.current.rotation.z += spin;
      if (propR.current) propR.current.rotation.z -= spin;

      // Reflected cool fill keeps the pearl paint and the red wing tips legible in orbit.
      for (const m of paint.current) {
        m.emissive.copy(m.color).multiplyScalar(globeFlight.space * 0.23);
      }
      if (cabinMat.current) {
        const nightBoost = 0.45 + Math.min(1, Math.max(runtime.timeOfDay, globeFlight.space) * 0.85) * 1.65;
        cabinMat.current.emissiveIntensity = nightBoost;
      }
      if (strobeMat.current) {
        const pulse = Math.pow(Math.max(0, Math.sin(clock.elapsedTime * 5.5)), 8);
        strobeMat.current.color.setRGB(1.0, 0.94, 0.84).multiplyScalar(0.32 + pulse * 1.45);
      }
    }

    // Twin delicate wing-engine vapor contrails trailing cleanly behind the two nacelles
    const pts = globeFlight.trail;
    const n = Math.min(pts.length, MAX_TRAIL);
    const showTrail = globeFlight.active && n >= 2;
    tL.visible = showTrail;
    tR.visible = showTrail;
    if (showTrail) {
      const isChase = globeFlight.camMode === 'chase';
      const fadeGlobal = Math.min(1, globeFlight.planeScale) * (1 - 0.70 * globeFlight.space);
      const offsetWing = 1.14 * globeFlight.planeScale;
      const halfBase = isChase ? 0.055 : 0.18;
      const halfSpread = isChase ? 0.16 : 0.48;
      const alphaMul = isChase ? 0.46 : 0.85;

      const updateRibbon = (geo: THREE.BufferGeometry, sideSign: -1 | 1) => {
        const posAttr = geo.getAttribute('position') as THREE.BufferAttribute;
        const colAttr = geo.getAttribute('color') as THREE.BufferAttribute;
        const pArr = posAttr.array as Float32Array;
        const cArr = colAttr.array as Float32Array;

        for (let i = 0; i < n; i++) {
          const p = pts[i]!;
          const pPrev = pts[Math.max(0, i - 1)]!;
          const pNext = pts[Math.min(n - 1, i + 1)]!;
          _up.copy(p).normalize();
          _tan.copy(pNext).sub(pPrev);
          if (_tan.lengthSq() < 1e-8) _tan.set(0, 0, -1);
          _side.crossVectors(_tan, _up).normalize();

          const f = i / Math.max(1, n - 1);
          const center = sideSign < 0 ? _pLeft : _pRight;
          center.copy(p).addScaledVector(_side, sideSign * offsetWing);

          const hw = (halfBase + (1 - f) * halfSpread) * fadeGlobal;
          const alpha = Math.pow(f, 2.8) * (1 - Math.pow(f, 16) * 0.75) * alphaMul * fadeGlobal;

          const vi = i * 6;
          pArr[vi] = center.x - _side.x * hw;
          pArr[vi + 1] = center.y - _side.y * hw;
          pArr[vi + 2] = center.z - _side.z * hw;
          pArr[vi + 3] = center.x + _side.x * hw;
          pArr[vi + 4] = center.y + _side.y * hw;
          pArr[vi + 5] = center.z + _side.z * hw;

          const ci = i * 8;
          cArr[ci] = 1; cArr[ci + 1] = 0.98; cArr[ci + 2] = 0.95; cArr[ci + 3] = alpha;
          cArr[ci + 4] = 1; cArr[ci + 5] = 0.98; cArr[ci + 6] = 0.95; cArr[ci + 7] = alpha;
        }
        posAttr.needsUpdate = true;
        colAttr.needsUpdate = true;
        geo.setDrawRange(0, (n - 1) * 6);
      };

      updateRibbon(geos.trailL, -1);
      updateRibbon(geos.trailR, 1);
    }
  });

  return (
    <>
      <group ref={groupRef} visible={false} name="orbital_flight_plane">
        {planeScene && <primitive object={planeScene} />}
        {/* Subtle translucent motion-blur discs aligned with the twin spinning propellers */}
        <mesh position={[-1.14, -0.04, -1.20]} material={propDiscMat}>
          <circleGeometry args={[0.50, 28]} />
        </mesh>
        <mesh position={[1.14, -0.04, -1.20]} material={propDiscMat}>
          <circleGeometry args={[0.50, 28]} />
        </mesh>
        {/* Pulsing tail anti-collision beacon atop the vertical stabilizer */}
        <mesh position={[0, 1.40, 2.52]}>
          <sphereGeometry args={[0.048, 12, 12]} />
          <meshBasicMaterial ref={strobeMat} color="#fff4dc" />
        </mesh>
      </group>

      {/* Twin delicate vapor contrail ribbons behind both engines */}
      <mesh ref={trailLRef} geometry={geos.trailL} material={trailMat} frustumCulled={false} renderOrder={6} visible={false} />
      <mesh ref={trailRRef} geometry={geos.trailR} material={trailMat} frustumCulled={false} renderOrder={6} visible={false} />
    </>
  );
}
