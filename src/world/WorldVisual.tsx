// Visual world: sky, sun with soft shadows, baked piazza, reflections (sky everywhere, a captured probe of the piazza on its materials).
import { useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { applyAtmo, mixAtmo, goldenTowards, GOLDEN, SEA_DAY, U, type Atmo } from './atmosphere';
import { completeTextures, setAnisotropy, useKTX2 } from './materials';
import { loadArea, loadStatic, type Area } from './piazza';
import { AreaSuns, loadPlanetLayout } from './planetLayout';
import { makeSky, type SkyIslands } from './sky';
import { Arrivi, zonaDi } from './zone';
import { corralejoFrame, islandWeight, localAxes, type IslandFrame } from './islands';
import { CDM_NEAR, cdmLocal } from '../story/campoDiMare';
import { R as PLANET_R } from '../physics/planet';

/** The scooter can reflect its surroundings while parked near the fountain. */
export const piazzaReflection: { texture: THREE.Texture | null } = { texture: null };

/** True when every town and every full-size texture is in place. */
export const worldComplete = { value: false };

export interface WorldProps { space?: () => number; time: () => number; focus?: () => THREE.Vector3; shadowSize?: number; onReady?: (a: Area) => void; onProgress?: (f: number) => void; onAtmo?: (a: Atmo) => void; probe?: boolean }

const X = new THREE.Vector3(), Y = new THREE.Vector3(), POLE = new THREE.Vector3(0, 90, 0), A1 = new THREE.Vector3(0, 1, 0), A2 = new THREE.Vector3(1, 0, 0), SV = new THREE.Vector3(), CU = new THREE.Vector3();
const MOON0 = U.uMoonDir.value.clone();               // the approved moon of the piazza
const OUTSIDE = new Set(['GROUND', 'WATER']);           // planet terrain and sea keep the sky-only reflections

/** Local reflection probe of the piazza: a cube map captured at the fountain, one face per frame, then prefiltered. */
class PiazzaProbe {
  rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: false });
  cam: THREE.CubeCamera; env: THREE.WebGLRenderTarget | null = null; face = -1; t = -9; mats: THREE.MeshStandardMaterial[] = [];
  constructor(pos: THREE.Vector3) { this.cam = new THREE.CubeCamera(0.15, 400, this.rt); this.cam.position.copy(pos); this.cam.updateMatrixWorld(); }
  start(t: number) { if (this.face < 0) { this.face = 0; this.t = t; } }
  /** renders the next face; returns true when the probe is complete */
  step(gl: THREE.WebGLRenderer, scene: THREE.Scene): boolean {
    if (this.face < 0) return false;
    const cams = this.cam.children as THREE.PerspectiveCamera[]; const rt0 = gl.getRenderTarget(), auto = gl.shadowMap.autoUpdate, env = scene.environment;
    gl.shadowMap.autoUpdate = false; if (this.cam.coordinateSystem !== gl.coordinateSystem) { this.cam.coordinateSystem = gl.coordinateSystem; this.cam.updateCoordinateSystem(); this.cam.updateMatrixWorld(true); }
    gl.setRenderTarget(this.rt, this.face); gl.render(scene, cams[this.face]); gl.setRenderTarget(rt0); gl.shadowMap.autoUpdate = auto; scene.environment = env;
    if (++this.face < 6) return false;
    this.face = -1; const p = new THREE.PMREMGenerator(gl); const e = p.fromCubemap(this.rt.texture); p.dispose(); this.env?.dispose(); this.env = e;
    piazzaReflection.texture = e.texture;
    for (const m of this.mats) { const first = !m.envMap; m.envMap = e.texture; if (first) m.needsUpdate = true; }
    return true;
  }
}

const DETAIL_AREAS = new Set(['corralejo_p4', 'corralejo_p5', 'corralejo_p6', 'roma_mangiatoia', 'roma_juvenia']);

async function loadDistrict(file: import('./planetLayout').StaticFile) {
  const base = await loadStatic(file);
  if (DETAIL_AREAS.has(file.name)) {
    const key = file.name;
    const details = await loadStatic({ static: key + '.glb', inst: key + '_inst.glb',
      bin: key + '_inst.bin', meta: key + '.json' }, '/world/details/').catch(e => {
        console.warn('Street detail unavailable', key, e);
        return null;
      });
    if (details) {
      details.name = 'detail_' + key;
      // Cull tiny props and plants as a district before Three traverses their materials.
      const bounds = new THREE.Box3().setFromObject(details).getBoundingSphere(new THREE.Sphere());
      details.userData.bounds = bounds;
      base.userData.detailLayer = details;
      base.add(details);
    }
  }
  return base;
}

export function WorldVisual({ time, space, focus, shadowSize = 4096, onReady, onProgress, onAtmo, probe = true }: WorldProps) {
  const { gl, scene, camera } = useThree();
  const [area, setArea] = useState<Area | null>(null); const [extras, setExtras] = useState<THREE.Group[]>([]);
  // planet layout (public/world/planet.json, optional): one sun and moon per area, blended at the focus; inside the piazza the approved ones as they are
  const suns = useRef<{ s: AreaSuns; piazza: number; cdm: number; sun0: THREE.Vector3 } | null>(null);
  const isl = useRef<{ f: IslandFrame; s: AreaSuns; v: SkyIslands } | null>(null);       // Lobos and Lanzarote seen from Corralejo
  const atmo = useRef<Atmo>({ ...GOLDEN }); const sky = useMemo(makeSky, []); const sun = useRef<THREE.DirectionalLight>(null!); const sunDir = useRef(new THREE.Vector3(-0.8, 0.45, 0.36).normalize());
  const env = useRef<{ t: number; rt: THREE.WebGLRenderTarget | null; sun: THREE.Vector3; up: THREE.Vector3 }>({ t: -9, rt: null, sun: new THREE.Vector3(), up: new THREE.Vector3() }); const pr = useRef<PiazzaProbe | null>(null);
  const arrivi = useRef<Arrivi | null>(null), intero = useRef(false);
  useEffect(() => {
    setAnisotropy(Math.min(12, gl.capabilities.getMaxAnisotropy())); useKTX2(gl, new URLSearchParams(location.search).get('tex') !== 'jpg'); let dead = false;
    // The piazza and the roads now; the far towns in the background, once the piazza can be walked (they join the scene in useFrame)
    const layout = loadPlanetLayout().then(async L => { if (!L) return null; const files = L.files?.areas ?? []; const g = await Promise.all(files.filter(f => !zonaDi(f.name)).map(f => loadDistrict(f).catch(() => null))); return { L, far: files.filter(f => zonaDi(f.name)), groups: g.filter((x): x is THREE.Group => x !== null) }; });
    Promise.all([loadArea('piazza', onProgress), layout]).then(([a, lay]) => {
      if (dead) return; sunDir.current.fromArray(a.meta.sun).normalize();
      if (lay) { const s = new AreaSuns(lay.L); suns.current = { s, piazza: s.index('piazza'), cdm: s.index('campo_di_mare'), sun0: sunDir.current.clone() }; const fr = corralejoFrame(lay.L); isl.current = fr ? { f: fr, s, v: { w: 0, n: new THREE.Vector3(), e: new THREE.Vector3() } } : null; setExtras(lay.groups); }
      if (probe) {
        const R = a.meta.R, up = new THREE.Vector3(0, 1, 0), fx = 0, fy = 0.5, z = 1.9, d = Math.hypot(fx, fy), th = d / R, k = Math.sin(th) / d, h = R + z;   // fountain centre, local (0, .5)
        const pos = new THREE.Vector3(fx * k * h, Math.cos(th) * h, -fy * k * h); const p = new PiazzaProbe(pos); void up; const seen = new Set<THREE.Material>();
        a.group.traverse(o => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (!m || !(m as THREE.MeshStandardMaterial).isMeshStandardMaterial || seen.has(m) || OUTSIDE.has(m.name)) return; seen.add(m); p.mats.push(m); });
        pr.current = p;
      }
      setArea(a); onReady?.(a);
      // Their shaders are compiled off screen too, so that a town never freezes the picture when it appears.
      const far = new Arrivi(lay?.far ?? [], async f => { const g = await loadDistrict(f); if (!dead) await gl.compileAsync(g, camera, scene).catch(() => undefined); return g; }); arrivi.current = far;
      void Promise.all([completeTextures(), far.avvia()]).then(() => completeTextures()).then(() => { intero.current = !dead; });
    });
    return () => { dead = true; if (arrivi.current) arrivi.current.fermo = true; };
  }, [gl, scene]);
  useEffect(() => () => { piazzaReflection.texture = null; pr.current?.env?.dispose(); pr.current?.rt.dispose(); env.current.rt?.dispose(); }, []);
  useFrame(({ clock }) => {
    const town = arrivi.current?.prendi(performance.now()); if (town) setExtras(e => [...e, town]);
    if (intero.current && arrivi.current?.finito) { intero.current = false; worldComplete.value = true; pr.current?.start(time()); }      // the piazza reflects the finished world
    // Campo di Mare and Corralejo face each other across the south pole: with the camera low in one, the other is hidden (never in flight)
    const cp = camera.position, cl = cp.length() - PLANET_R < 30 ? cdmLocal(cp) : null;
    const hideCorr = !!cl && cl[3] <= CDM_NEAR, hideCdm = !!cl && cl[3] > CDM_NEAR && cl[1] > 60;
    for (const district of extras) {
      if (district.name.startsWith('corralejo_')) district.visible = !hideCorr;
      else if (district.name.startsWith('roma_campo_di_mare')) district.visible = !hideCdm;
      const detail = district.userData.detailLayer as THREE.Group | undefined;
      if (detail) {
        const bounds = detail.userData.bounds as THREE.Sphere;
        detail.visible = bounds.distanceToPoint(camera.position) < 64;
      }
    }
    const t = time(), f = focus?.() ?? POLE, ls = suns.current; let local = false;
    if (ls) {                                        // the sun and the moon of the area around the focus
      const i = ls.s.at(f, 'sun', SV); if (i === ls.piazza) sunDir.current.copy(ls.sun0); else { sunDir.current.copy(SV); local = true; }
      const j = ls.s.at(f, 'moon', SV); if (j === ls.piazza) U.uMoonDir.value.copy(MOON0); else { U.uMoonDir.value.copy(SV); local = true; }
    }
    // Campo di Mare: a sunny day at the sea instead of the golden hour (its weight is 0 everywhere else, which keeps GOLDEN as it is)
    const wSea = ls && ls.cdm >= 0 ? ls.s.w[ls.cdm] : 0;
    U.uClear.value = wSea * Math.max(0, 1 - t);
    const flight = space?.() ?? -1;
    const orbit = Math.max(0, flight);
    U.uOrbit.value = orbit;
    mixAtmo(t, atmo.current, goldenTowards(SEA_DAY, wSea));
    if (orbit > 0) {
      // Preserve terrain colour and warm windows against the deep sky, even on the unlit hemisphere.
      atmo.current.skyI += 1.08 * orbit;
      atmo.current.sky[0] += .073 * orbit;
      atmo.current.sky[1] += .075 * orbit;
      atmo.current.lampI += 0.58 * orbit;
      atmo.current.glow += 1.3 * orbit;
    }
    applyAtmo(atmo.current, t, sunDir.current);
    // Free flight sees the entire planet. Keep the original fog response for all ground views.
    if (flight >= 0 || camera.position.length() <= 260) U.uFogD.value = 0;
    onAtmo?.(atmo.current);
    U.uTime.value = clock.elapsedTime;
    const il = isl.current; if (il) { il.v.w = islandWeight(il.s, camera.position); if (il.v.w > 0) localAxes(il.f, CU.copy(camera.position).normalize(), il.v.n, il.v.e); }
    sky.update(camera, orbit, il?.v);
    const l = sun.current, d = U.uSunDir.value, a = atmo.current;
    l.color.setRGB(a.sun[0], a.sun[1], a.sun[2]); l.intensity = a.sunI; l.castShadow = a.sunI > 0.02;
    // snap the shadow frustum to texels so that it does not shimmer while walking
    const step = 72 / shadowSize; X.crossVectors(Math.abs(d.y) < 0.95 ? A1 : A2, d).normalize(); Y.crossVectors(d, X); const u = Math.round(f.dot(X) / step) * step, v = Math.round(f.dot(Y) / step) * step;
    l.target.position.set(0, 0, 0).addScaledVector(X, u).addScaledVector(Y, v).addScaledVector(d, f.dot(d)); l.position.copy(l.target.position).addScaledVector(d, 60); l.target.updateMatrixWorld();
    CU.copy(camera.position).normalize(); const moved = local && (env.current.sun.dot(d) < 0.9995 || env.current.up.dot(CU) < 0.9986);     // away from the piazza: the sky follows the place
    if (area && (Math.abs(t - env.current.t) > 0.04 || (moved && flight < 0))) {
      env.current.t = t; env.current.sun.copy(d); env.current.up.copy(CU); const p = new THREE.PMREMGenerator(gl), s = new THREE.Scene(); s.add(sky.mesh); const rt = p.fromScene(s, 0.01, 0.1, 1000); scene.environment = rt.texture; env.current.rt?.dispose(); env.current.rt = rt; scene.add(sky.mesh); p.dispose();
    }
    const p = pr.current;
    if (area && p && flight < 0) { if (Math.abs(t - p.t) > 0.12) p.start(t); p.step(gl, scene); }
  });
  return (<>
    <primitive object={sky.mesh} />
    <directionalLight ref={sun} castShadow shadow-mapSize={[shadowSize, shadowSize]} shadow-camera-left={-36} shadow-camera-right={36} shadow-camera-top={36} shadow-camera-bottom={-36} shadow-camera-near={1} shadow-camera-far={130} shadow-bias={-0.00035} shadow-normalBias={0.03} shadow-radius={1.6} />
    {area && <primitive object={area.group} />}
    {area && extras.map(g => <primitive key={g.name} object={g} />)}
  </>);
}
