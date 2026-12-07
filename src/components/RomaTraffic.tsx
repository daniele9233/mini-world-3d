/**
 * Sculpted, realistic animated European city cars gliding smoothly along Via dei Due Ponti
 * in front of Pizzeria La Mangiatoia. True multi-section lofted 3D automotive bodywork
 * (tapered rounded nose & tail, crowned hood, tumblehome curved flanks, wheel-arch cutouts
 * with dark liners & fender flares, curved greenhouse with A/B/C pillars, chrome-slat grille
 * with badge, sculpted LED headlights & ruby taillights, stalked mirrors, door handles,
 * wipers, exhaust, EU plates, and spinning toroidal tires with 5-spoke 3D alloy rims & brake discs).
 */
import { useFrame } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import * as THREE from 'three';
import { lookQuaternion, upAt } from '../physics/planet';
import { runtime } from '../store/runtime';
import { romaToWorld } from '../story/roma';

interface CarSpec {
  id: string;
  color: string;
  laneY: number;
  dir: 1 | -1;
  speed: number;
  phase: number;
  scale: [number, number, number];
}

const CARS: readonly CarSpec[] = [
  { id: 'car_alfa',  color: '#9c1c26', laneY: -16.95, dir: 1,  speed: 3.9, phase: 0.08, scale: [1.0, 1.0, 1.0] },
  { id: 'car_pearl', color: '#edeae2', laneY: -15.35, dir: -1, speed: 3.5, phase: 0.42, scale: [0.97, 0.98, 0.95] },
  { id: 'car_slate', color: '#2b3d52', laneY: -16.95, dir: 1,  speed: 3.9, phase: 0.62, scale: [1.04, 1.08, 1.05] },
];

const SPAN = 38.4;
const _p0 = new THREE.Vector3();
const _p1 = new THREE.Vector3();
const _fwd = new THREE.Vector3();
const _up = new THREE.Vector3();
const _q = new THREE.Quaternion();

interface Station {
  z: number;       // front = -Z, rear = +Z
  xBot: number;
  yBot: number;
  xBelt: number;
  yBelt: number;
  xTop: number;
  yTop: number;
  crown: number;
  bulge: number;
}

/** Lofts a smooth 20-point closed multi-station automotive shell along Z (front = -Z, up = +Y, right = +X). */
function loftCarShell(stations: Station[]): THREE.BufferGeometry {
  const rings: [number, number, number][][] = [];
  for (const s of stations) {
    const half: [number, number][] = [
      [0, s.yTop + s.crown],
      [s.xTop * 0.42, s.yTop + s.crown * 0.84],
      [s.xTop * 0.78, s.yTop + s.crown * 0.42],
      [s.xTop * 0.98, s.yTop - 0.015],
      [s.xBelt * 0.94 + s.bulge * 0.25, s.yBelt + (s.yTop - s.yBelt) * 0.62],
      [s.xBelt * 0.99 + s.bulge * 0.72, s.yBelt + (s.yTop - s.yBelt) * 0.22],
      [s.xBelt + s.bulge, s.yBelt - 0.03],
      [s.xBelt + s.bulge * 0.70, s.yBot + (s.yBelt - s.yBot) * 0.52],
      [s.xBot * 1.02, s.yBot + 0.07],
      [s.xBot * 0.62, s.yBot],
      [0, s.yBot],
    ];
    const loop: [number, number, number][] = [];
    for (const [x, y] of half) loop.push([x, y, s.z]);
    for (let i = half.length - 2; i >= 1; i--) loop.push([-half[i]![0], half[i]![1], s.z]);
    rings.push(loop);
  }

  const nSt = rings.length;
  const nR = rings[0]!.length;
  const pos: number[] = [];
  const idx: number[] = [];

  for (let i = 0; i < nSt; i++) {
    for (let j = 0; j < nR; j++) {
      const p = rings[i]![j]!;
      pos.push(p[0], p[1], p[2]);
    }
  }

  // Side quads (stations go from -Z nose to +Z tail; loop goes CW looking from +Z, so ensure outward normals!)
  for (let i = 0; i < nSt - 1; i++) {
    for (let j = 0; j < nR; j++) {
      const jn = (j + 1) % nR;
      const a = i * nR + j;
      const b = i * nR + jn;
      const c = (i + 1) * nR + jn;
      const d = (i + 1) * nR + j;
      idx.push(a, d, c, a, c, b);
    }
  }

  // Front cap (station 0, facing -Z) & Rear cap (station nSt-1, facing +Z)
  for (const [stIdx, dz, flip] of [[0, -0.024, false], [nSt - 1, 0.024, true]] as const) {
    const ring = rings[stIdx]!;
    let cx = 0; let cy = 0; let cz = 0;
    for (const p of ring) { cx += p[0]; cy += p[1]; cz += p[2]; }
    cx /= nR; cy /= nR; cz = cz / nR + dz;
    const cIdx = pos.length / 3;
    pos.push(cx, cy, cz);
    for (let j = 0; j < nR; j++) {
      const a = stIdx * nR + j;
      const b = stIdx * nR + ((j + 1) % nR);
      if (flip) idx.push(cIdx, b, a);
      else idx.push(cIdx, a, b);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

function buildSculptedCarGeometries() {
  const hw = 0.84;
  const rWh = 0.295;
  const wzF = -1.18;
  const wzR = 1.14;

  const archLift = (z: number) => {
    let lift = 0;
    for (const wz of [wzF, wzR]) {
      const dz = Math.abs(z - wz);
      const ra = rWh + 0.075;
      if (dz < ra) lift = Math.max(lift, rWh * 1.48 * Math.sqrt(Math.max(0, 1 - (dz / ra) ** 2)));
    }
    return lift;
  };

  // Lower body stations from front bumper (-1.92) to rear bumper (+1.82)
  const rawBody: [number, number, number, number, number, number, number][] = [
    [-1.92, 0.52, 0.32, 0.45, 0.54, 0.01, 0.00],
    [-1.86, 0.72, 0.28, 0.54, 0.63, 0.02, 0.01],
    [-1.72, 0.88, 0.25, 0.64, 0.72, 0.04, 0.02],
    [-1.48, 0.95, 0.23, 0.72, 0.80, 0.05, 0.04],
    [-1.18, 1.01, 0.22, 0.76, 0.85, 0.05, 0.05], // front axle
    [-0.86, 0.99, 0.22, 0.78, 0.88, 0.04, 0.04], // hood cowl
    [-0.35, 0.99, 0.21, 0.78, 0.89, 0.02, 0.03],
    [ 0.25, 0.99, 0.21, 0.79, 0.90, 0.02, 0.03],
    [ 0.80, 0.99, 0.22, 0.80, 0.91, 0.02, 0.03],
    [ 1.14, 1.01, 0.22, 0.80, 0.92, 0.03, 0.05], // rear axle
    [ 1.54, 0.96, 0.23, 0.76, 0.92, 0.04, 0.03],
    [ 1.75, 0.86, 0.24, 0.68, 0.88, 0.03, 0.02],
    [ 1.82, 0.66, 0.30, 0.58, 0.78, 0.02, 0.01],
  ];
  const lowerBody = loftCarShell(
    rawBody.map(([z, ps, yb, yw, yt, cr, bg]) => ({
      z,
      xBot: hw * ps * 0.90,
      yBot: yb + archLift(z) * 0.38,
      xBelt: hw * ps,
      yBelt: yw,
      xTop: hw * ps * 0.88,
      yTop: yt,
      crown: cr,
      bulge: bg,
    })),
  );

  // Curved smoked-glass greenhouse cabin (8 smooth stations for sleek roofline!)
  const rawGlass: [number, number, number, number, number, number][] = [
    [-0.90, 0.80, 0.85, 0.87, 0.89, 0.01],
    [-0.64, 0.76, 0.86, 1.02, 1.11, 0.03],
    [-0.34, 0.74, 0.86, 1.12, 1.32, 0.04],
    [-0.05, 0.73, 0.86, 1.15, 1.38, 0.05],
    [ 0.55, 0.73, 0.86, 1.16, 1.40, 0.05],
    [ 1.12, 0.72, 0.87, 1.15, 1.35, 0.04],
    [ 1.32, 0.74, 0.87, 1.06, 1.24, 0.03],
    [ 1.54, 0.78, 0.87, 0.89, 0.91, 0.01],
  ];
  const glass = loftCarShell(
    rawGlass.map(([z, ps, yb, yw, yt, cr]) => ({
      z,
      xBot: hw * ps * 1.04,
      yBot: yb,
      xBelt: hw * ps * 1.00,
      yBelt: yw,
      xTop: hw * ps * 0.90,
      yTop: yt,
      crown: cr,
      bulge: 0.01,
    })),
  );

  // Sleek arched painted roof panel (5 smooth stations!)
  const rawRoof: [number, number, number, number, number, number][] = [
    [-0.36, 0.69, 1.30, 1.33, 1.36, 0.04],
    [-0.10, 0.70, 1.36, 1.39, 1.42, 0.05],
    [ 0.35, 0.71, 1.38, 1.41, 1.44, 0.05],
    [ 0.88, 0.70, 1.36, 1.39, 1.42, 0.04],
    [ 1.24, 0.69, 1.31, 1.34, 1.37, 0.03],
  ];
  const roofCap = loftCarShell(
    rawRoof.map(([z, ps, yb, yw, yt, cr]) => ({
      z,
      xBot: hw * ps * 1.02,
      yBot: yb,
      xBelt: hw * ps * 1.00,
      yBelt: yw,
      xTop: hw * ps * 0.90,
      yTop: yt,
      crown: cr,
      bulge: 0.01,
    })),
  );

  // True toroidal rounded-tread tire via LatheGeometry (axis rotated to X!)
  const rRim = rWh * 0.64;
  const hwT = 0.11;
  const tirePts = [
    new THREE.Vector2(rRim - 0.01, -hwT * 0.82),
    new THREE.Vector2(rRim + (rWh - rRim) * 0.35, -hwT * 1.03),
    new THREE.Vector2(rWh * 0.94, -hwT * 0.98),
    new THREE.Vector2(rWh, -hwT * 0.70),
    new THREE.Vector2(rWh * 1.005, 0),
    new THREE.Vector2(rWh, hwT * 0.70),
    new THREE.Vector2(rWh * 0.94, hwT * 0.98),
    new THREE.Vector2(rRim + (rWh - rRim) * 0.35, hwT * 1.03),
    new THREE.Vector2(rRim - 0.01, hwT * 0.82),
  ];
  const tire = new THREE.LatheGeometry(tirePts, 24);
  tire.rotateZ(Math.PI / 2);

  // Deep-dish alloy rim barrel
  const rimBarrel = new THREE.CylinderGeometry(rRim, rRim, hwT * 1.68, 20, 1, true);
  rimBarrel.rotateZ(Math.PI / 2);

  // Brake disc behind spokes
  const brakeDisc = new THREE.CylinderGeometry(rRim * 0.78, rRim * 0.78, 0.028, 16);
  brakeDisc.rotateZ(Math.PI / 2);

  // Center hub cap
  const hub = new THREE.CylinderGeometry(rRim * 0.26, rRim * 0.28, hwT * 1.72, 12);
  hub.rotateZ(Math.PI / 2);

  // Wheel-arch curved fender flare tube (half torus)
  const archFlare = new THREE.TorusGeometry(rWh + 0.068, 0.022, 8, 18, Math.PI * 1.08);
  archFlare.rotateY(Math.PI / 2);

  // Dark inner wheel well liner
  const wellLiner = new THREE.CylinderGeometry(rWh + 0.052, rWh + 0.052, 0.26, 16);
  wellLiner.rotateZ(Math.PI / 2);

  return { lowerBody, glass, roofCap, tire, rimBarrel, brakeDisc, hub, archFlare, wellLiner, rRim, hwT };
}

export function RomaTraffic() {
  const carRefs = useRef<(THREE.Group | null)[]>([]);
  const wheelRefs = useRef<THREE.Group[]>([]);
  const headMats = useRef<THREE.MeshStandardMaterial[]>([]);
  const tailMats = useRef<THREE.MeshStandardMaterial[]>([]);

  const { geos, shared } = useMemo(() => {
    const g = buildSculptedCarGeometries();
    return {
      geos: g,
      shared: {
        glass: new THREE.MeshPhysicalMaterial({
          color: '#1b2c3e',
          roughness: 0.05,
          metalness: 0.35,
          clearcoat: 1.0,
          clearcoatRoughness: 0.04,
          envMapIntensity: 1.6,
        }),
        tire: new THREE.MeshStandardMaterial({ color: '#16181c', roughness: 0.88, metalness: 0.05 }),
        rim: new THREE.MeshStandardMaterial({ color: '#dde3ea', roughness: 0.16, metalness: 0.90 }),
        chrome: new THREE.MeshStandardMaterial({ color: '#e6ecf2', roughness: 0.14, metalness: 0.92 }),
        disc: new THREE.MeshStandardMaterial({ color: '#9ca2aa', roughness: 0.34, metalness: 0.85 }),
        caliper: new THREE.MeshStandardMaterial({ color: '#b82824', roughness: 0.35, metalness: 0.35 }),
        trim: new THREE.MeshStandardMaterial({ color: '#191c20', roughness: 0.48, metalness: 0.22 }),
        well: new THREE.MeshStandardMaterial({ color: '#0d0f12', roughness: 0.92, metalness: 0.05 }),
        plate: new THREE.MeshStandardMaterial({ color: '#f4f3ee', roughness: 0.38, metalness: 0.05 }),
        plateBlue: new THREE.MeshStandardMaterial({ color: '#1a4a9e', roughness: 0.38, metalness: 0.08 }),
        bodies: CARS.map(
          (c) =>
            new THREE.MeshPhysicalMaterial({
              color: c.color,
              roughness: 0.22,
              metalness: 0.38,
              clearcoat: 0.9,
              clearcoatRoughness: 0.08,
            }),
        ),
      },
    };
  }, []);

  useFrame(({ clock }, dt) => {
    const t = clock.elapsedTime;
    const night = Math.min(1, runtime.timeOfDay * 0.9);
    const headGlow = 0.40 + night * 2.4;
    const tailGlow = 0.50 + night * 2.1;
    for (let i = 0; i < headMats.current.length; i++) {
      if (headMats.current[i]) headMats.current[i]!.emissiveIntensity = headGlow;
      if (tailMats.current[i]) tailMats.current[i]!.emissiveIntensity = tailGlow;
    }

    for (let i = 0; i < CARS.length; i++) {
      const grp = carRefs.current[i];
      if (!grp) continue;
      const c = CARS[i]!;
      const u = ((t * c.speed) / SPAN + c.phase) % 1;
      const x = c.dir > 0 ? -SPAN * 0.5 + u * SPAN : SPAN * 0.5 - u * SPAN;

      const edge = Math.min(u, 1 - u);
      const env = Math.min(1, edge / 0.09);
      const s = env * env * (3 - 2 * env);
      grp.visible = s > 0.02;
      if (!grp.visible) continue;

      romaToWorld(x, c.laneY, 0.045, _p0);
      romaToWorld(x + c.dir * 0.45, c.laneY, 0.045, _p1);
      upAt(_p0, _up);
      _fwd.copy(_p1).sub(_p0).normalize();
      lookQuaternion(_fwd, _up, _q);

      grp.position.copy(_p0);
      grp.quaternion.copy(_q);
      grp.scale.set(c.scale[0] * s, c.scale[1] * s, c.scale[2] * s);

      // Spin all 4 wheels smoothly
      for (let w = 0; w < 4; w++) {
        const wg = wheelRefs.current[i * 4 + w];
        if (wg) wg.rotation.x -= (c.speed / 0.295) * dt;
      }
    }
  });

  const spokes = [0, 1, 2, 3, 4];

  return (
    <group name="roma_street_traffic">
      {CARS.map((c, i) => (
        <group
          key={c.id}
          ref={(el) => {
            carRefs.current[i] = el;
          }}
        >
          {/* Multi-section lofted bodywork, curved smoked-glass greenhouse & arched roof */}
          <mesh geometry={geos.lowerBody} material={shared.bodies[i]} castShadow receiveShadow />
          <mesh geometry={geos.glass} material={shared.glass} />
          <mesh geometry={geos.roofCap} material={shared.bodies[i]} castShadow />

          {/* Real sloped A-pillars, B-pillars, C-pillars, chrome window beltline, door handles & stalked mirrors */}
          {([-1, 1] as const).map((sx) => (
            <group key={`side_${sx}`}>
              {/* A-pillar */}
              <mesh position={[sx * 0.62, 1.11, -0.60]} rotation={[0.84, 0, sx * 0.22]} material={shared.bodies[i]}>
                <boxGeometry args={[0.048, 0.64, 0.048]} />
              </mesh>
              {/* Gloss-black B-pillar */}
              <mesh position={[sx * 0.62, 1.13, 0.21]} rotation={[0.08, 0, sx * 0.22]} material={shared.trim}>
                <boxGeometry args={[0.045, 0.54, 0.085]} />
              </mesh>
              {/* Wide C-pillar */}
              <mesh position={[sx * 0.62, 1.12, 1.36]} rotation={[-0.64, 0, sx * 0.22]} material={shared.bodies[i]}>
                <boxGeometry args={[0.055, 0.58, 0.14]} />
              </mesh>
              {/* Chrome window beltline trim */}
              <mesh position={[sx * 0.72, 0.89, 0.30]} material={shared.chrome}>
                <boxGeometry args={[0.02, 0.02, 2.26]} />
              </mesh>
              {/* Sculpted door handles (front + rear) */}
              {([-0.14, 0.68] as const).map((hz) => (
                <mesh key={`dh_${hz}`} position={[sx * 0.86, 0.78, hz]} material={shared.bodies[i]}>
                  <boxGeometry args={[0.036, 0.032, 0.14]} />
                </mesh>
              ))}
              {/* Aerodynamic side mirror on angled stalk */}
              <mesh position={[sx * 0.80, 0.91, -0.56]} rotation={[0, 0, -sx * 0.55]} material={shared.trim}>
                <cylinderGeometry args={[0.015, 0.018, 0.13, 6]} />
              </mesh>
              <mesh position={[sx * 0.93, 0.95, -0.54]} material={shared.bodies[i]}>
                <boxGeometry args={[0.15, 0.095, 0.14]} />
              </mesh>
              {/* Side sill rocker skirt */}
              <mesh position={[sx * 0.78, 0.24, -0.02]} material={shared.trim}>
                <boxGeometry args={[0.10, 0.11, 1.56]} />
              </mesh>
            </group>
          ))}

          {/* Chrome-framed slatted front radiator grille + oval badge + lower intake */}
          <mesh position={[0, 0.54, -1.89]} material={shared.trim}>
            <boxGeometry args={[0.84, 0.22, 0.09]} />
          </mesh>
          <mesh position={[0, 0.54, -1.87]} material={shared.chrome}>
            <boxGeometry args={[0.88, 0.25, 0.06]} />
          </mesh>
          {([0.47, 0.52, 0.57, 0.61] as const).map((sy) => (
            <mesh key={`slat_${sy}`} position={[0, sy, -1.94]} material={shared.chrome}>
              <boxGeometry args={[0.78, 0.014, 0.02]} />
            </mesh>
          ))}
          <mesh position={[0, 0.55, -1.95]} rotation={[Math.PI / 2, 0, 0]} material={shared.chrome}>
            <cylinderGeometry args={[0.048, 0.048, 0.02, 14]} />
          </mesh>
          <mesh position={[0, 0.32, -1.88]} material={shared.trim}>
            <boxGeometry args={[1.10, 0.12, 0.08]} />
          </mesh>

          {/* Rear diffuser + chrome exhaust tailpipe */}
          <mesh position={[0, 0.30, 1.79]} material={shared.trim}>
            <boxGeometry args={[1.38, 0.16, 0.10]} />
          </mesh>
          <mesh position={[0.48, 0.25, 1.83]} rotation={[Math.PI / 2, 0, 0]} material={shared.chrome}>
            <cylinderGeometry args={[0.034, 0.034, 0.16, 12]} />
          </mesh>

          {/* Italian EU license plates (front & rear with blue side bands!) */}
          {([[-1.93, 0.36], [1.84, 0.52]] as const).map(([pz, py], pi) => (
            <group key={`pl_${pi}`} position={[0, py, pz]}>
              <mesh material={shared.plate}>
                <boxGeometry args={[0.46, 0.105, 0.02]} />
              </mesh>
              <mesh position={[-0.205, 0, pi === 0 ? -0.002 : 0.002]} material={shared.plateBlue}>
                <boxGeometry args={[0.052, 0.102, 0.022]} />
              </mesh>
              <mesh position={[0.205, 0, pi === 0 ? -0.002 : 0.002]} material={shared.plateBlue}>
                <boxGeometry args={[0.052, 0.102, 0.022]} />
              </mesh>
            </group>
          ))}

          {/* Windshield wipers (front pair + rear wiper) & shark-fin roof antenna */}
          <mesh position={[-0.20, 0.96, -0.78]} rotation={[0.48, 0.22, 0.42]} material={shared.trim}>
            <boxGeometry args={[0.40, 0.015, 0.015]} />
          </mesh>
          <mesh position={[0.26, 0.96, -0.78]} rotation={[0.48, 0.22, 0.42]} material={shared.trim}>
            <boxGeometry args={[0.40, 0.015, 0.015]} />
          </mesh>
          <mesh position={[0.12, 0.96, 1.50]} rotation={[-0.35, 0, 0.25]} material={shared.trim}>
            <boxGeometry args={[0.26, 0.014, 0.014]} />
          </mesh>
          <mesh position={[0, 1.44, 0.78]} rotation={[-0.35, 0, 0]} material={shared.trim}>
            <boxGeometry args={[0.036, 0.09, 0.18]} />
          </mesh>

          {/* 4 Recessed Wheel Wells + Curved Arch Flares + Spinning Toroidal Tires with 5-Spoke Alloy Rims & Brake Discs */}
          {([-1, 1] as const).map((sx, xi) =>
            ([-1.18, 1.14] as const).map((wz, zi) => (
              <group key={`wh_${sx}_${wz}`}>
                <mesh position={[sx * 0.72, 0.31, wz]} geometry={geos.wellLiner} material={shared.well} />
                <mesh position={[sx * 0.855, 0.31, wz]} rotation={[0, 0, 0]} geometry={geos.archFlare} material={shared.trim} />
                <group
                  position={[sx * 0.775, 0.295, wz]}
                  ref={(el) => {
                    if (el) wheelRefs.current[i * 4 + xi * 2 + zi] = el;
                  }}
                >
                  <mesh geometry={geos.tire} material={shared.tire} />
                  <mesh geometry={geos.rimBarrel} material={shared.rim} />
                  <mesh geometry={geos.brakeDisc} material={shared.disc} />
                  <mesh position={[sx * 0.02, 0.03, -0.09]} material={shared.caliper}>
                    <boxGeometry args={[0.04, 0.08, 0.06]} />
                  </mesh>
                  <mesh geometry={geos.hub} material={shared.rim} />
                  {spokes.map((k) => {
                    const ang = (k * Math.PI * 2) / 5;
                    return (
                      <mesh
                        key={`sp_${k}`}
                        position={[sx * 0.082, Math.cos(ang) * geos.rRim * 0.50, Math.sin(ang) * geos.rRim * 0.50]}
                        rotation={[ang, 0, 0]}
                        material={shared.rim}
                      >
                        <boxGeometry args={[0.024, geos.rRim * 0.86, 0.032]} />
                      </mesh>
                    );
                  })}
                </group>
              </group>
            )),
          )}

          {/* Sculpted Swept LED Headlights (-Z) */}
          {([-0.58, 0.58] as const).map((hx, hi) => (
            <group key={`h_${hx}`} position={[hx, 0.61, -1.82]} rotation={[0, hx > 0 ? -0.26 : 0.26, 0]}>
              <mesh material={shared.trim}>
                <boxGeometry args={[0.35, 0.13, 0.12]} />
              </mesh>
              <mesh position={[0, 0, -0.04]}>
                <boxGeometry args={[0.31, 0.095, 0.06]} />
                <meshStandardMaterial
                  ref={(m) => {
                    if (m) headMats.current[i * 2 + hi] = m;
                  }}
                  color="#fff8e6"
                  emissive="#ffe7b0"
                  emissiveIntensity={0.55}
                  roughness={0.12}
                />
              </mesh>
            </group>
          ))}

          {/* Sculpted Wraparound Ruby-Red Taillights (+Z) */}
          {([-0.55, 0.55] as const).map((tx, ti) => (
            <group key={`t_${tx}`} position={[tx, 0.72, 1.75]} rotation={[0, tx > 0 ? 0.22 : -0.22, 0]}>
              <mesh material={shared.trim}>
                <boxGeometry args={[0.39, 0.135, 0.10]} />
              </mesh>
              <mesh position={[0, 0, 0.035]}>
                <boxGeometry args={[0.35, 0.10, 0.06]} />
                <meshStandardMaterial
                  ref={(m) => {
                    if (m) tailMats.current[i * 2 + ti] = m;
                  }}
                  color="#c81822"
                  emissive="#ff2424"
                  emissiveIntensity={0.65}
                  roughness={0.18}
                />
              </mesh>
            </group>
          ))}
        </group>
      ))}
    </group>
  );
}
