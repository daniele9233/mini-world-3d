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
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { VehicleShadow, NumberPlate } from './VehicleSurface';
import { lookQuaternion, upAt } from '../physics/planet';
import { runtime } from '../store/runtime';
import { romaToWorld } from '../story/roma';

export interface CarSpec {
  id: string;
  color: string;
  lane: number;
  dir: 1 | -1;
  speed: number;
  phase: number;
  scale: [number, number, number];
}

const CARS: readonly CarSpec[] = [
  { id: 'car_alfa',  color: '#9c1c26', lane: -16.93, dir: 1,  speed: 3.9, phase: 0.08, scale: [1.0, 1.0, 1.0] },
  { id: 'car_pearl', color: '#edeae2', lane: -15.28, dir: -1, speed: 3.5, phase: 0.42, scale: [0.97, 0.98, 0.95] },
  { id: 'car_slate', color: '#2b3d52', lane: -16.93, dir: 1,  speed: 3.9, phase: 0.62, scale: [1.04, 1.08, 1.05] },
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
function loftCarShell(stations: Station[], wheelCentres?: number[]): THREE.BufferGeometry {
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
      [s.xBot * 1.02, Math.min(s.yBelt - .033, s.yBot + 0.07)],
      [s.xBot * 0.62, s.yBot],
      [0, s.yBot],
    ];
    const loop: [number, number, number][] = [];
    for (const [x, y] of half) loop.push([x, y, s.z]);
    for (let i = half.length - 2; i >= 1; i--) loop.push([-half[i]![0], half[i]![1], s.z]);
    rings.push(loop);
  }

  // Interpolate corresponding points along the shoulder, hood and roof for continuous highlights.
  const sections = rings.length;
  const curves = rings[0]!.map((_,j) => new THREE.CatmullRomCurve3(
    rings.map(r => new THREE.Vector3(...r[j]!)), false, 'catmullrom', .40));
  rings.length = 0;
  const steps = (sections - 1) * (wheelCentres ? 20 : 4);
  for (let i = 0; i <= steps; i++) {
    const ring = curves.map(c => c.getPoint(i / steps).toArray());
    // Cut the wheel openings after interpolation. Raising entire stations also lifted
    // the underbody and left triangular gaps at the ends of the rocker panels.
    if (wheelCentres) {
      const z = ring[0]![2];
      for (const axle of wheelCentres) {
        const dz = Math.abs(z - axle);
        if (dz >= .363) continue;
        const edge = .301 + Math.sqrt(.363 ** 2 - dz ** 2);
        for (const side of [1,-1]) {
          const shoulder = ring[side > 0 ? 6 : 14]!;
          const flank = ring[side > 0 ? 7 : 13]!;
          const lip = ring[side > 0 ? 8 : 12]!;
          lip[0] = side * .862;
          lip[1] = edge;
          flank[1] = (edge + shoulder[1]) * .5;
          flank[0] = (shoulder[0] + lip[0]) * .5;
          const inner = ring[side > 0 ? 9 : 11]!;
          inner[0] = side * .63;
          inner[1] = edge - .01;
        }
      }
    }
    rings.push(ring);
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

export function buildSculptedCarGeometries() {
  const hw = 0.84;
  const rWh = 0.295;
  const wzF = -1.18;
  const wzR = 1.14;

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
      yBot: yb,
      xBelt: hw * ps,
      yBelt: yw,
      xTop: hw * ps * 0.88,
      yTop: yt,
      crown: cr,
      bulge: bg,
    })), [wzF, wzR],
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
  const hwT = 0.104;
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
  const tire = new THREE.LatheGeometry(tirePts, 36);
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
  const archFlare = new THREE.TorusGeometry(rWh + 0.068, 0.016, 8, 32, Math.PI);
  archFlare.rotateY(Math.PI / 2);

  // Dark inner wheel well liner
  const wellLiner = new THREE.CylinderGeometry(.354, .354, .15, 36, 1, false, 0, Math.PI);
  wellLiner.rotateZ(Math.PI / 2);

  // Each rigid finish is one draw call. Wheel hubs and spokes rotate together, calipers stay on the axle.
  type Part = THREE.BufferGeometry;
  const paint: Part[] = [lowerBody,roofCap], trim: Part[] = [], metal: Part[] = [], mirrors: Part[] = [glass];
  const headlights: Part[] = [], tails: Part[] = [], rims: Part[] = [rimBarrel,hub];
  function piece(parts: Part[], x:number,y:number,z:number, w:number,h:number,d:number,
                 radius=.008, rx=0,ry=0,rz=0) {
    const geo = radius > 0 ? new RoundedBoxGeometry(w,h,d,2,radius) : new THREE.BoxGeometry(w,h,d);
    geo.rotateX(rx).rotateY(ry).rotateZ(rz).translate(x,y,z);
    parts.push(geo);
  }
  const batch = (parts: Part[]) => mergeGeometries(parts.map(g => {
    const geo = g.index ? g.toNonIndexed() : g;
    geo.deleteAttribute('uv');
    return geo;
  }));
  for (const side of [-1,1]) {
    const x = (n:number) => n * side;
    piece(paint,x(.625),1.117,-.601,.058,.688,.061,.017,.818,0,x(.20));
    piece(trim,x(.623),1.143,.235,.060,.546,.092,.011,.05,0,x(.17));
    piece(paint,x(.622),1.135,1.335,.082,.620,.165,.027,-.642,0,x(.21));
    piece(metal,x(.695),.91,.28,.023,.022,2.233,.006);
    piece(trim,x(.783),.268,-.02,.119,.082,1.614,.022);
    piece(metal,x(.843),.284,-.02,.012,.016,1.525,.004);
    for(const z of [-.11,.82]) piece(metal,x(.858),.782,z,.045,.035,.142,.015);
    piece(trim,x(.78),.924,-.583,.183,.047,.051,.013,0,0,x(.36));
    piece(paint,x(.9),.969,-.546,.168,.108,.152,.048);
    piece(mirrors,x(.9),.972,-.475,.138,.077,.019,.008);
    piece(metal,x(.9),.958,-.622,.128,.013,.009,.004);
    // Smoked bezels and two independent light guides per lamp follow each corner.
    piece(trim,x(.569),.590,-1.81,.369,.147,.128,.042,0,-x(.424));
    piece(headlights,x(.552),.616,-1.875,.308,.037,.032,.014,0,-x(.424));
    piece(headlights,x(.524),.569,-1.886,.224,.023,.021,.009,0,-x(.424));
    piece(trim,x(.544),.712,1.768,.414,.150,.131,.045,0,x(.244));
    piece(tails,x(.561),.736,1.833,.358,.044,.035,.016,0,x(.244));
    piece(tails,x(.692),.694,1.798,.092,.076,.032,.014,0,x(.244));
    for (const z of [wzF,wzR]) {
      trim.push(archFlare.clone().translate(x(.868),.301,z));
      trim.push(wellLiner.clone().translate(x(.715),.311,z));
    }
    piece(trim,x(.218),.977,-.798,.426,.014,.014,0,.30,x(.14),x(.12));
    // Follow the panel curvature with a narrow recessed door joint.
    const seam = new THREE.CatmullRomCurve3([
      new THREE.Vector3(x(.816),.303,.264),new THREE.Vector3(x(.851),.497,.252),
      new THREE.Vector3(x(.862),.755,.235),new THREE.Vector3(x(.841),.825,.229),
    ]);
    trim.push(new THREE.TubeGeometry(seam,12,.004,5,false));
    for(let i=0;i<5;i++) {
      const a=i*Math.PI*2/5;
      for(const offset of [-.12,.12]) {
        const inner=new THREE.BoxGeometry(.025,.155,.019);
        inner.rotateX(offset*1.9).translate(x(.086),.111,offset*.089).rotateX(a);
        rims.push(inner);
      }
    }
    const lip = new THREE.TorusGeometry(rRim,.011,6,32);
    rims.push(lip.rotateY(Math.PI/2).translate(x(.088),0,0));
  }
  piece(trim,0,.51,-1.916,.846,.201,.076,.034);
  for (const y of [.461,.502,.543,.584]) piece(metal,0,y,-1.956,.765,.011,.013,0);
  metal.push(new THREE.CylinderGeometry(.046,.046,.019,20).rotateX(Math.PI/2).translate(0,.536,-1.966));
  piece(trim,0,.312,-1.869,1.095,.117,.098,.037);
  piece(trim,0,.306,1.787,1.342,.134,.121,.047);
  metal.push(new THREE.CylinderGeometry(.043,.043,.154,16,1,true).rotateX(Math.PI/2).translate(.49,.258,1.822));
  piece(trim,0,1.458,.78,.041,.082,.172,.018,-.33);
  piece(trim,.12,1.013,1.50,.314,.017,.016,0,-.35,0,.18);
  piece(tails,0,1.335,1.291,.38,.021,.038,.009);
  return {paint:batch(paint),trim:batch(trim),metal:batch(metal), glass:batch(mirrors),
          head:batch(headlights), tail:batch(tails),rim:batch(rims), tire, brakeDisc};
}

type Road = (along:number,lane:number,height:number,out:THREE.Vector3)=>THREE.Vector3;
export function RomaTraffic() {
  return <StreetTraffic name="roma_street_traffic" cars={CARS} road={romaToWorld} span={SPAN} height={.045} />;
}

export function StreetTraffic({cars,road,span,height,name}:{
  cars:readonly CarSpec[];road:Road;span:number;height:number;name:string;
}) {
  const carRefs = useRef<(THREE.Group | null)[]>([]);
  const wheelRefs = useRef<THREE.Group[]>([]);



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
        head: new THREE.MeshStandardMaterial({color:'#f6f0dd',emissive:'#ffe3b1',roughness:.14}),
        tail: new THREE.MeshStandardMaterial({color:'#950617',emissive:'#f01521',roughness:.18}),
        bodies: cars.map(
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
  }, [cars]);

  useFrame(({ clock }, dt) => {
    const t = clock.elapsedTime;
    const night = Math.min(1, runtime.timeOfDay * 0.9);
    shared.head.emissiveIntensity = .46 + night*2.55;
    shared.tail.emissiveIntensity = .44 + night*1.38;
    for (let i = 0; i < cars.length; i++) {
      const grp = carRefs.current[i];
      if (!grp) continue;
      const c = cars[i]!;
      const u = ((t * c.speed) / span + c.phase) % 1;
      const x = c.dir > 0 ? -span * 0.5 + u * span : span * 0.5 - u * span;

      const edge = Math.min(u, 1 - u);
      const env = Math.min(1, edge / 0.09);
      const s = env * env * (3 - 2 * env);
      grp.visible = s > 0.02;
      if (!grp.visible) continue;

      road(x, c.lane, height, _p0);
      road(x + c.dir * 0.45, c.lane, height, _p1);
      upAt(_p0, _up);
      _fwd.copy(_p1).sub(_p0).normalize();
      lookQuaternion(_fwd, _up, _q);

      grp.position.copy(_p0);
      grp.quaternion.copy(_q);
      // The narrow Roman lanes also have parked vehicles on both sides.
      const width = name === 'roma_street_traffic' ? .805 : .975;
      grp.scale.set(width * c.scale[0] * s, c.scale[1] * s, c.scale[2] * s);

      // Spin all 4 wheels smoothly
      for (let w = 0; w < 4; w++) {
        const wg = wheelRefs.current[i * 4 + w];
        if (wg) wg.rotation.x -= (c.speed / 0.295) * dt;
      }
    }
  });

  return <group name={name}>
    {cars.map((c,i) => (
      <group key={c.id} name={c.id} ref={el=>{carRefs.current[i]=el;}}>
        <VehicleShadow width={2.05} length={4.15} />
        <mesh geometry={geos.paint} material={shared.bodies[i]} castShadow receiveShadow />
        <mesh geometry={geos.glass} material={shared.glass} />
        <mesh geometry={geos.trim} material={shared.trim} />
        <mesh geometry={geos.metal} material={shared.chrome} />
        <mesh geometry={geos.head} material={shared.head} />
        <mesh geometry={geos.tail} material={shared.tail} />
        <NumberPlate text={['RM 321 GI','FV 018 DJ','RM 723 OL'][i]!} />
        {[-1,1].map((sx,xi)=>[-1.18,1.14].map((wz,zi)=>(
          <group key={sx+'_'+wz} position={[sx*.78,.295,wz]}>
            <mesh geometry={geos.brakeDisc} material={shared.disc} position={[sx*.048,0,0]} />
            <mesh position={[sx*.057,.045,-.097]} material={shared.caliper}>
              <boxGeometry args={[.038,.114,.051]} />
            </mesh>
            <group ref={el=>{if(el) wheelRefs.current[i*4+xi*2+zi]=el;}}>
              <mesh geometry={geos.tire} material={shared.tire} />
              <mesh geometry={geos.rim} material={shared.rim} />
            </group>
          </group>
        )))}
      </group>
    ))}
  </group>;
}
