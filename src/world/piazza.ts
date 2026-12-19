// Loads a baked area (static GLB + transparent GLB + instanced sets) and returns a THREE.Group.
import * as THREE from 'three';
import { familyOf, loadTextures, makeMaterial } from './materials';
import { scarica, scaricaGltf } from './scarica';
import { makeStreams, type Stream } from './streams';

export interface InstMeta { name: string; count: number; offset: number; parts: string[]; radius: number; tris: number }
export interface LightMeta { pos: [number, number, number]; color: [number, number, number]; power: number; kind: string }
export interface AreaMeta { R: number; sun: [number, number, number]; probes: { origin: [number, number]; step: number; nx: number; ny: number; z: number[] }; instances: InstMeta[]; lights: LightMeta[]; streams: Stream[]; anchors: { kind: string; name: string | null; pos: [number, number, number] }[] }
export interface Area { group: THREE.Group; meta: AreaMeta; probes: Uint8Array }

const TINY = /^(grass_|weed_|moss_|petal_|flower_|stem_green|tendril|fruit_|bud_|head_)/;
const NO_SHADOW = new Set(['GLASS', 'LAMP', 'WATER', 'SHALLOW', 'SOIL', 'COBBLE', 'STONEFINE', 'GROUND', 'BEACHSAND']);

/** Materials of the piazza, its planet and its sea: their textures travel together with the geometry (kept right by tests/unit/leggero.test.ts). */
export const PIAZZA_KEYS = ['BARK', 'BARKOLIVE', 'BARKPINE', 'BLOCKS', 'BRASS', 'BRICK', 'CERAMIC', 'COBBLE', 'FABRIC', 'FOOD', 'GLASS', 'GRASS', 'GROUND', 'IRON', 'LAMP', 'LEAF', 'METAL', 'PAPER', 'PETAL', 'PLANKS', 'PLASTER', 'POOL', 'ROOF', 'ROPE', 'SOIL', 'STONE', 'STONEFINE', 'TERRACOTTA', 'WATER', 'WICKER', 'WINDOW', 'WOOD', 'WOODPAINT'];
/** Materials named by the meshes of a scene: MATERIAL__n for the baked ones, set__MATERIAL for the instanced parts. */
function keysOf(root: THREE.Object3D | undefined, part: 0 | 1): string[] { const s = new Set<string>(); root?.traverse(o => { if ((o as THREE.Mesh).isMesh) { const k = o.name.split('__')[part]; if (k) s.add(k); } }); return [...s]; }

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
  const [g, inst, bin, meta] = await Promise.all([
    scaricaGltf(`${base}${spec.static}`),
    spec.inst ? scaricaGltf(`${base}${spec.inst}`).catch(() => null) : Promise.resolve(null),
    spec.bin ? scarica(`${base}${spec.bin}`).catch(() => null) : Promise.resolve(null),
    spec.meta && spec.inst ? fetch(`${base}${spec.meta}`).then(r => r.ok ? r.json() as Promise<{ instances?: InstMeta[] }> : null).catch(() => null) : Promise.resolve(null),
  ]);
  await loadTextures([...keysOf(g.scene, 0), ...keysOf(inst?.scene, 1)]);
  const group = new THREE.Group(); group.name = spec.static.replace(/\.glb$/, ''); g.scene.updateMatrixWorld(true);
  const { matFor, add } = baked(group); add(g.scene);
  if (inst && bin && meta?.instances?.length) addInstances(group, inst.scene, bin, meta.instances, matFor);
  return group;
}

export async function loadArea(name: string, onProgress?: (f: number) => void, base = '/world/'): Promise<Area> {
  const WEIGHT = { main: .6, inst: .06, trans: .04, tex: .3 }, prog = { main: 0, inst: 0, trans: 0, tex: 0 };
  const tick = (k: keyof typeof prog) => (f: number) => { prog[k] = f; onProgress?.(prog.main * WEIGHT.main + prog.inst * WEIGHT.inst + prog.trans * WEIGHT.trans + prog.tex * WEIGHT.tex); };
  const must = async (url: string) => { const b = await scarica(url); if (!b) throw new Error(`${url} not found`); return b; };
  const [meta, main, trans, inst, bin, probes, ...extras] = await Promise.all([
    fetch(`${base}${name}.json`).then(r => r.json() as Promise<AreaMeta>), scaricaGltf(`${base}${name}.glb`, tick('main')), scaricaGltf(`${base}${name}_trans.glb`, tick('trans')), scaricaGltf(`${base}${name}_inst.glb`, tick('inst')),
    must(`${base}${name}_inst.bin`), must(`${base}probes.bin`).then(b => new Uint8Array(b)),
    ...['planet', 'sea'].map(x => scaricaGltf(`${base}${x}.glb`).catch(() => null)),       // optional
    loadTextures(PIAZZA_KEYS, tick('tex')).then(() => null),
  ]);
  const ground = extras.filter(x => x !== null);
  await loadTextures([...[main, trans, ...ground].flatMap(x => keysOf(x.scene, 0)), ...keysOf(inst.scene, 1)]);
  const group = new THREE.Group(); group.name = name; const { matFor, add } = baked(group);
  main.scene.updateMatrixWorld(true); add(main.scene); add(trans.scene);
  for (const g of ground) add(g.scene);
  if (meta.streams?.length) group.add(makeStreams(meta.streams));
  addInstances(group, inst.scene, bin, meta.instances, matFor);
  return { group, meta, probes };
}
