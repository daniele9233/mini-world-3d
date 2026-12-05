// Loads a baked area (static GLB + transparent GLB + instanced sets) and returns a THREE.Group.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { familyOf, makeMaterial, preloadTextures } from './materials';
import { makeStreams, type Stream } from './streams';

export interface InstMeta { name: string; count: number; offset: number; parts: string[]; radius: number; tris: number }
export interface LightMeta { pos: [number, number, number]; color: [number, number, number]; power: number; kind: string }
export interface AreaMeta { R: number; sun: [number, number, number]; probes: { origin: [number, number]; step: number; nx: number; ny: number; z: number[] }; instances: InstMeta[]; lights: LightMeta[]; streams: Stream[]; anchors: { kind: string; name: string | null; pos: [number, number, number] }[] }
export interface Area { group: THREE.Group; meta: AreaMeta; probes: Uint8Array }

const TINY = /^(grass_|weed_|moss_|petal_|flower_|stem_green|tendril|fruit_|bud_|head_)/;
const NO_SHADOW = new Set(['GLASS', 'LAMP', 'WATER', 'SHALLOW', 'SOIL', 'COBBLE', 'STONEFINE', 'GROUND', 'BEACHSAND']);

/** Baked static meshes (one per material and sector, named MATERIAL__n) added to a group with the world materials. */
function baked(group: THREE.Group) {
  const mats = new Map<string, THREE.Material>();
  const matFor = (k: string, o: { instanced?: boolean; baked?: boolean }) => { const id = k + (o.instanced ? '#i' : '') + (o.baked ? '#b' : ''); let m = mats.get(id); if (!m) { m = makeMaterial(k, o); mats.set(id, m); } return m; };
  const add = (root: THREE.Object3D) => root.traverse(o => {
    const me = o as THREE.Mesh; if (!me.isMesh) return; const k = me.name.split('__')[0]; const mesh = new THREE.Mesh(me.geometry, matFor(k, { baked: true })); mesh.name = me.name; mesh.position.copy(me.position); mesh.quaternion.copy(me.quaternion); mesh.scale.copy(me.scale); mesh.updateMatrix();
    mesh.matrixAutoUpdate = false; mesh.castShadow = !NO_SHADOW.has(k); mesh.receiveShadow = k !== 'GLASS' && k !== 'LAMP'; const fm = familyOf(k); if (fm === 'glass' || fm === 'pool') mesh.renderOrder = 5; else if (fm === 'shallow') mesh.renderOrder = 4; group.add(mesh);
  });
  return { matFor, add };
}

function addInstances(group: THREE.Group, instScene: THREE.Object3D, bin: ArrayBuffer, list: InstMeta[], matFor: (k: string, o: { instanced?: boolean; baked?: boolean }) => THREE.Material) {
  const geos = new Map<string, THREE.Mesh>(); instScene.traverse(o => { if ((o as THREE.Mesh).isMesh) geos.set(o.name, o as THREE.Mesh); });
  for (const s of list) {
    const n = s.count; let off = s.offset; const pos = new Float32Array(bin.slice(off, off + n * 12)); off += n * 12; const rot = new Float32Array(bin.slice(off, off + n * 36)); off += n * 36; const u8 = () => { const a = new Uint8Array(bin.slice(off, off + n * 4)); off += n * 4; return new THREE.InstancedBufferAttribute(a, 4, true); }; const tint = u8(), A = u8(), B = u8(), C = u8();
    const mtx = new Float32Array(n * 16); for (let i = 0; i < n; i++) { const r = i * 9, k = i * 16; mtx[k] = rot[r]; mtx[k + 1] = rot[r + 1]; mtx[k + 2] = rot[r + 2]; mtx[k + 4] = rot[r + 3]; mtx[k + 5] = rot[r + 4]; mtx[k + 6] = rot[r + 5]; mtx[k + 8] = rot[r + 6]; mtx[k + 9] = rot[r + 7]; mtx[k + 10] = rot[r + 8]; mtx[k + 12] = pos[i * 3]; mtx[k + 13] = pos[i * 3 + 1]; mtx[k + 14] = pos[i * 3 + 2]; mtx[k + 15] = 1; }
    for (const p of s.parts) {
      const src = geos.get(p); if (!src) continue; const k = p.split('__')[1]; src.updateWorldMatrix(true, false); const g = src.geometry.clone().applyMatrix4(src.matrixWorld); g.setAttribute('iTint', tint); g.setAttribute('iA', A); g.setAttribute('iB', B); g.setAttribute('iC', C);
      const im = new THREE.InstancedMesh(g, matFor(k, { instanced: true }), n); im.instanceMatrix = new THREE.InstancedBufferAttribute(mtx, 16); im.name = p; const far = s.name.startsWith('far_'); im.castShadow = !far && !TINY.test(s.name); im.receiveShadow = true; im.matrixAutoUpdate = false; im.computeBoundingSphere(); im.frustumCulled = true; group.add(im);
    }
  }
}

/** A baked static GLB of the planet layout (optionally with its own instanced foliage/props) as a group. */
export async function loadStatic(file: string | { static: string; inst?: string; bin?: string; meta?: string }, base = '/world/'): Promise<THREE.Group> {
  const spec = typeof file === 'string' ? { static: file } : file;
  const gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder);
  const [g, inst, bin, meta] = await Promise.all([
    gl.loadAsync(`${base}${spec.static}`),
    spec.inst ? gl.loadAsync(`${base}${spec.inst}`).catch(() => null) : Promise.resolve(null),
    spec.bin ? fetch(`${base}${spec.bin}`).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null) : Promise.resolve(null),
    spec.meta && spec.inst ? fetch(`${base}${spec.meta}`).then(r => r.ok ? r.json() as Promise<{ instances?: InstMeta[] }> : null).catch(() => null) : Promise.resolve(null),
  ]);
  await preloadTextures();
  const group = new THREE.Group(); group.name = spec.static.replace(/\.glb$/, ''); g.scene.updateMatrixWorld(true);
  const { matFor, add } = baked(group); add(g.scene);
  if (inst && bin && meta?.instances?.length) addInstances(group, inst.scene, bin, meta.instances, matFor);
  return group;
}

export async function loadArea(name: string, onProgress?: (f: number) => void, base = '/world/'): Promise<Area> {
  const gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder);
  const prog: Record<string, number> = {}; const tick = (k: string) => (e: ProgressEvent) => { prog[k] = e.total ? e.loaded / e.total : 0; onProgress?.(Object.values(prog).reduce((a, b) => a + b, 0) / 4); };
  const [meta, main, trans, inst, bin, probes] = await Promise.all([
    fetch(`${base}${name}.json`).then(r => r.json() as Promise<AreaMeta>), gl.loadAsync(`${base}${name}.glb`, tick('main')), gl.loadAsync(`${base}${name}_trans.glb`, tick('trans')), gl.loadAsync(`${base}${name}_inst.glb`, tick('inst')),
    fetch(`${base}${name}_inst.bin`).then(r => r.arrayBuffer()), fetch(`${base}probes.bin`).then(r => r.arrayBuffer()).then(b => new Uint8Array(b)),
  ]);
  await preloadTextures();
  const group = new THREE.Group(); group.name = name; const { matFor, add } = baked(group);
  main.scene.updateMatrixWorld(true); add(main.scene); add(trans.scene);
  for (const extra of ['planet', 'sea']) { try { const g = await gl.loadAsync(`${base}${extra}.glb`); add(g.scene); } catch { /* optional */ } }
  if (meta.streams?.length) group.add(makeStreams(meta.streams));
  addInstances(group, inst.scene, bin, meta.instances, matFor);
  return { group, meta, probes };
}
