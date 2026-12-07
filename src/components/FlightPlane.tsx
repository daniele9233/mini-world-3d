/**
 * Sculpted realistic twin-engine touring aircraft (smooth lathe fuselage, swept tapered airfoil wings
 * with dihedral & upturned winglets, dorsal fin fillet, streamlined cowlings, 3-blade spinning props,
 * flush curved cockpit windshield, warm cabin portholes & twin delicate vapor contrails).
 * Oriented with nose pointing along -Z (standard Three.js lookQuaternion forward).
 */
import { useFrame } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import * as THREE from 'three';
import { runtime } from '../store/runtime';
import { globeFlight } from '../story/globeFlight';

const MAX_TRAIL = 72;
const _up = new THREE.Vector3();
const _tan = new THREE.Vector3();
const _side = new THREE.Vector3();
const _pLeft = new THREE.Vector3();
const _pRight = new THREE.Vector3();

/** Builds a smooth tapered, swept wing half (side = +1 starboard, -1 port) with an airfoil cross-section. */
function buildSweptWing(side: 1 | -1): THREE.BufferGeometry {
  const span = 2.45;
  const nSpan = 8;
  const nProf = 16;
  const positions: number[] = [];
  const indices: number[] = [];

  // NACA-like cambered airfoil coordinates (u in [0, 1] from LE to TE)
  const airfoil: [number, number][] = [];
  for (let i = 0; i < nProf; i++) {
    const th = (i / nProf) * Math.PI * 2;
    const x = 0.5 * (1 - Math.cos(th)); // 0 at LE, 1 at TE
    const t = 0.13;
    const yt = 5 * t * (0.2969 * Math.sqrt(Math.max(0, x)) - 0.126 * x - 0.3516 * x * x + 0.2843 * x * x * x - 0.1015 * x * x * x * x);
    const yc = 0.025 * Math.sin(Math.PI * x);
    const y = Math.sin(th) >= 0 ? yc + yt : yc - yt * 0.72;
    airfoil.push([x - 0.32, y]);
  }

  for (let s = 0; s <= nSpan; s++) {
    const f = s / nSpan;
    const xPos = side * (0.26 + f * span);
    const chord = 0.92 * (1 - f * 0.54);
    const sweepZ = -0.36 + f * 0.42; // subtle aerodynamic sweep-back
    const dihedralY = -0.08 + f * 0.17; // graceful 4 deg upward dihedral
    const scaleY = 1 - f * 0.45;
    for (let i = 0; i < nProf; i++) {
      const [ax, ay] = airfoil[i]!;
      positions.push(xPos, dihedralY + ay * chord * scaleY, sweepZ + ax * chord);
    }
  }

  for (let s = 0; s < nSpan; s++) {
    for (let i = 0; i < nProf; i++) {
      const ni = (i + 1) % nProf;
      const a = s * nProf + i;
      const b = s * nProf + ni;
      const c = (s + 1) * nProf + ni;
      const d = (s + 1) * nProf + i;
      if (side > 0) indices.push(a, c, b, a, d, c);
      else indices.push(a, b, c, a, c, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

/** Builds a sculpted upturned winglet tip (side = +1 or -1). */
function buildWinglet(side: 1 | -1): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(-0.20, 0.0);
  s.lineTo(0.22, 0.0);
  s.quadraticCurveTo(0.28, 0.24, 0.24, 0.42);
  s.lineTo(0.06, 0.42);
  s.quadraticCurveTo(-0.08, 0.20, -0.20, 0.0);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.032, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.008, bevelSegments: 2 });
  g.center();
  g.rotateY(Math.PI / 2);
  g.rotateZ(side * -0.26);
  return g;
}

/** Builds a smooth aerodynamic vertical tail fin with dorsal strake fillet. */
function buildTailFin(): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(-0.88, 0.0);
  s.quadraticCurveTo(-0.35, 0.14, 0.10, 0.96);
  s.quadraticCurveTo(0.22, 1.06, 0.56, 1.02);
  s.lineTo(0.70, 0.0);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.052, bevelEnabled: true, bevelThickness: 0.016, bevelSize: 0.014, bevelSegments: 3 });
  g.center();
  g.rotateY(-Math.PI / 2);
  return g;
}

/** Builds a swept horizontal tailplane (full span). */
function buildTailPlane(): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(-0.92, 0.24);
  s.lineTo(-0.82, -0.06);
  s.lineTo(-0.12, -0.24);
  s.lineTo(0.12, -0.24);
  s.lineTo(0.82, -0.06);
  s.lineTo(0.92, 0.24);
  s.lineTo(0.18, 0.22);
  s.lineTo(-0.18, 0.22);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.04, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 2 });
  g.center();
  g.rotateX(Math.PI / 2);
  return g;
}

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
  const propL = useRef<THREE.Group>(null!);
  const propR = useRef<THREE.Group>(null!);
  const strobeMat = useRef<THREE.MeshBasicMaterial>(null!);
  const cabinMat = useRef<THREE.MeshStandardMaterial>(null!);
  const trailLRef = useRef<THREE.Mesh>(null!);
  const trailRRef = useRef<THREE.Mesh>(null!);

  const geos = useMemo(() => {
    // Aerodynamically lofted fuselage profile (y runs from -2.25 nose to +2.45 tail, rotated so -Z = nose)
    const fPts: THREE.Vector2[] = [
      new THREE.Vector2(0.001, -2.28),
      new THREE.Vector2(0.11,  -2.20),
      new THREE.Vector2(0.22,  -2.02),
      new THREE.Vector2(0.31,  -1.72),
      new THREE.Vector2(0.38,  -1.35),
      new THREE.Vector2(0.41,  -0.85),
      new THREE.Vector2(0.41,   0.25),
      new THREE.Vector2(0.36,   0.95),
      new THREE.Vector2(0.26,   1.60),
      new THREE.Vector2(0.14,   2.15),
      new THREE.Vector2(0.04,   2.45),
      new THREE.Vector2(0.001,  2.50),
    ];
    const fuselage = new THREE.LatheGeometry(fPts, 24);
    fuselage.rotateX(Math.PI / 2); // now -Z = nose, +Z = tail!
    fuselage.scale(0.94, 1.06, 1.0); // subtle oval pressurized cabin cross-section

    // Streamlined twin engine nacelles
    const nPts: THREE.Vector2[] = [
      new THREE.Vector2(0.001, -0.52),
      new THREE.Vector2(0.10,  -0.46),
      new THREE.Vector2(0.16,  -0.32),
      new THREE.Vector2(0.17,   0.10),
      new THREE.Vector2(0.13,   0.42),
      new THREE.Vector2(0.05,   0.64),
      new THREE.Vector2(0.001,  0.68),
    ];
    const nacelle = new THREE.LatheGeometry(nPts, 16);
    nacelle.rotateX(Math.PI / 2);

    // Chrome propeller spinner cone
    const spPts: THREE.Vector2[] = [
      new THREE.Vector2(0.001, -0.22),
      new THREE.Vector2(0.055, -0.14),
      new THREE.Vector2(0.095, -0.02),
      new THREE.Vector2(0.105,  0.04),
    ];
    const spinner = new THREE.LatheGeometry(spPts, 14);
    spinner.rotateX(Math.PI / 2);

    return {
      fuselage,
      nacelle,
      spinner,
      wingR: buildSweptWing(1),
      wingL: buildSweptWing(-1),
      wingletR: buildWinglet(1),
      wingletL: buildWinglet(-1),
      tailFin: buildTailFin(),
      tailPlane: buildTailPlane(),
      trailL: makeTrailGeo(),
      trailR: makeTrailGeo(),
    };
  }, []);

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

  const mats = useMemo(
    () => ({
      pearl: new THREE.MeshStandardMaterial({ color: '#f7f3eb', roughness: 0.22, metalness: 0.16 }),
      belly: new THREE.MeshStandardMaterial({ color: '#cfd4da', roughness: 0.28, metalness: 0.34 }),
      burgundy: new THREE.MeshStandardMaterial({ color: '#8c1f2e', roughness: 0.26, metalness: 0.22 }),
      gold: new THREE.MeshStandardMaterial({ color: '#d9a44e', roughness: 0.24, metalness: 0.68 }),
      chrome: new THREE.MeshStandardMaterial({ color: '#dde2e8', roughness: 0.16, metalness: 0.88 }),
      cockpit: new THREE.MeshStandardMaterial({ color: '#1b2836', roughness: 0.10, metalness: 0.65 }),
      propBlade: new THREE.MeshStandardMaterial({ color: '#22252a', roughness: 0.38, metalness: 0.45 }),
      propTip: new THREE.MeshStandardMaterial({ color: '#e6b84c', roughness: 0.3, metalness: 0.2 }),
      propDisc: new THREE.MeshBasicMaterial({ color: '#f2eee6', transparent: true, opacity: 0.20, depthWrite: false, side: THREE.DoubleSide }),
      redLight: new THREE.MeshBasicMaterial({ color: '#ff4242' }),
      greenLight: new THREE.MeshBasicMaterial({ color: '#3ae880' }),
      landingLight: new THREE.MeshBasicMaterial({ color: '#fff4d4' }),
    }),
    [],
  );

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

      // Spin 3-blade twin propellers smoothly
      const spin = dt * 38;
      if (propL.current) propL.current.rotation.z += spin;
      if (propR.current) propR.current.rotation.z -= spin;

      if (cabinMat.current) {
        const nightBoost = 0.45 + Math.min(1, runtime.timeOfDay * 0.85) * 1.6;
        cabinMat.current.emissiveIntensity = nightBoost;
      }
      if (strobeMat.current) {
        const pulse = Math.pow(Math.max(0, Math.sin(clock.elapsedTime * 5.5)), 8);
        strobeMat.current.color.setRGB(1.0, 0.94, 0.84).multiplyScalar(0.30 + pulse * 1.4);
      }
    }

    // Twin delicate wing-engine vapor contrails trailing cleanly behind the two engines
    const pts = globeFlight.trail;
    const n = Math.min(pts.length, MAX_TRAIL);
    const showTrail = globeFlight.active && n >= 2;
    tL.visible = showTrail;
    tR.visible = showTrail;
    if (showTrail) {
      const isChase = globeFlight.camMode === 'chase';
      const fadeGlobal = Math.min(1, globeFlight.planeScale);
      const offsetWing = 1.08 * globeFlight.planeScale;
      const halfBase = isChase ? 0.055 : 0.18;
      const halfSpread = isChase ? 0.16 : 0.48;
      const alphaMul = isChase ? 0.48 : 0.85;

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
          const alpha = Math.pow(f, 1.8) * (1 - Math.pow(f, 16) * 0.75) * alphaMul * fadeGlobal;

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
        {/* Aerodynamically lofted pearl-white fuselage */}
        <mesh geometry={geos.fuselage} material={mats.pearl} />
        {/* Brushed silver-grey lower belly fairing */}
        <mesh position={[0, -0.22, -0.15]} scale={[0.82, 0.45, 2.8]} material={mats.belly}>
          <sphereGeometry args={[0.38, 16, 12]} />
        </mesh>
        {/* Burgundy & gold Italian fuselage cheatline stripes (curved snug along cabin flanks) */}
        {([-0.37, 0.37] as const).map((sx) => (
          <group key={sx}>
            <mesh position={[sx, -0.02, -0.12]} material={mats.burgundy}>
              <boxGeometry args={[0.04, 0.085, 2.95]} />
            </mesh>
            <mesh position={[sx * 1.01, 0.045, -0.12]} material={mats.gold}>
              <boxGeometry args={[0.032, 0.032, 2.90]} />
            </mesh>
          </group>
        ))}

        {/* Sleek wrap-around dark-tinted cockpit windshield + metallic center pillar */}
        <mesh position={[0, 0.20, -1.26]} scale={[0.88, 0.62, 1.05]} material={mats.cockpit}>
          <sphereGeometry args={[0.36, 16, 12]} />
        </mesh>
        {/* Flush oval passenger cabin windows glowing warm amber at dusk & night */}
        {[-0.72, -0.34, 0.04, 0.42, 0.80].map((zOff, i) => (
          <mesh key={i} position={[0, 0.12, zOff]}>
            <boxGeometry args={[0.78, 0.13, 0.21]} />
            <meshStandardMaterial
              ref={i === 0 ? cabinMat : undefined}
              color="#ffd690"
              emissive="#ffbd59"
              emissiveIntensity={0.75}
              roughness={0.12}
              metalness={0.25}
            />
          </mesh>
        ))}

        {/* Sculpted swept tapered airfoil wings (starboard & port) */}
        <mesh geometry={geos.wingR} material={mats.pearl} />
        <mesh geometry={geos.wingL} material={mats.pearl} />
        {/* Sculpted upturned winglets in Italian burgundy */}
        <mesh geometry={geos.wingletR} position={[2.72, 0.22, 0.14]} material={mats.burgundy} />
        <mesh geometry={geos.wingletL} position={[-2.72, 0.22, 0.14]} material={mats.burgundy} />

        {/* Swept horizontal tailplane & sculpted vertical fin with gold emblem stripe */}
        <mesh geometry={geos.tailPlane} position={[0, 0.14, 2.02]} material={mats.pearl} />
        <mesh geometry={geos.tailFin} position={[0, 0.56, 1.88]} material={mats.burgundy} />
        <mesh position={[0, 0.72, 1.94]} rotation={[-0.36, 0, 0]} material={mats.gold}>
          <boxGeometry args={[0.088, 0.09, 0.52]} />
        </mesh>

        {/* Twin streamlined under-wing engine nacelles, chrome spinners & 3-blade propellers */}
        {([-1.08, 1.08] as const).map((xPos, idx) => (
          <group key={xPos} position={[xPos, -0.05, -0.34]}>
            <mesh geometry={geos.nacelle} material={mats.pearl} />
            <mesh position={[0, 0.02, -0.10]} material={mats.burgundy}>
              <boxGeometry args={[0.35, 0.055, 0.56]} />
            </mesh>
            <mesh geometry={geos.spinner} position={[0, 0, -0.50]} material={mats.chrome} />
            {/* 3-blade feathered propeller + subtle motion-blur disc */}
            <group ref={idx === 0 ? propL : propR} position={[0, 0, -0.56]}>
              {[0, 1, 2].map((b) => (
                <group key={b} rotation={[0, 0, (b * Math.PI * 2) / 3]}>
                  <mesh position={[0, 0.22, 0]} rotation={[0, 0.22, 0]} material={mats.propBlade}>
                    <boxGeometry args={[0.068, 0.42, 0.018]} />
                  </mesh>
                  <mesh position={[0, 0.41, 0]} material={mats.propTip}>
                    <boxGeometry args={[0.066, 0.06, 0.020]} />
                  </mesh>
                </group>
              ))}
              <mesh material={mats.propDisc}>
                <circleGeometry args={[0.45, 24]} />
              </mesh>
            </group>
          </group>
        ))}

        {/* Wingtip navigation beacons (port red, starboard green), warm wing-root landing lights & tail strobe */}
        <mesh position={[-2.78, 0.36, 0.16]} material={mats.redLight}>
          <sphereGeometry args={[0.055, 10, 10]} />
        </mesh>
        <mesh position={[2.78, 0.36, 0.16]} material={mats.greenLight}>
          <sphereGeometry args={[0.055, 10, 10]} />
        </mesh>
        <mesh position={[-0.58, -0.04, -0.56]} material={mats.landingLight}>
          <sphereGeometry args={[0.045, 8, 8]} />
        </mesh>
        <mesh position={[0.58, -0.04, -0.56]} material={mats.landingLight}>
          <sphereGeometry args={[0.045, 8, 8]} />
        </mesh>
        <mesh position={[0, 1.07, 2.04]}>
          <sphereGeometry args={[0.055, 10, 10]} />
          <meshBasicMaterial ref={strobeMat} color="#fff4dc" />
        </mesh>
      </group>

      {/* Twin delicate vapor contrail ribbons behind both engines */}
      <mesh ref={trailLRef} geometry={geos.trailL} material={trailMat} frustumCulled={false} renderOrder={6} visible={false} />
      <mesh ref={trailRRef} geometry={geos.trailR} material={trailMat} frustumCulled={false} renderOrder={6} visible={false} />
    </>
  );
}
