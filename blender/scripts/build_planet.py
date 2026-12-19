# -*- coding: utf-8 -*-
"""Builds, bakes and exports the planet with its layout (portion P0 of Corralejo: docs/PLANET_LAYOUT.md). Usage:
 blender -b --factory-startup --python-exit-code 1 -P build_planet.py -- [draft|full]
planet.json and colliders.glb start again from zero: afterwards run build_corralejo, build_roma, build_juvenia, build_porta_di_roma and
build_campo_di_mare, or those places disappear from the game (tests/unit/leggero.test.ts says which one is missing).
The piazza is not rebuilt: piazza.glb, piazza_trans.glb, piazza_inst.glb and probes.bin stay the approved files.
sea.glb is rebuilt on the new terrain (P3: the approved one had holes where the old land was; identical near the piazza).
Reads the approved originals (blender/scenes/versions/piazza_approvata_2026-12-03/public_world) and the approved bake
(blender/scenes/cache/piazza_full.npz). Writes to public/world:
  planet.glb       terrain v2 (olw/planet.py). Within 55 m of the pole its baked light is the approved one, bit for bit.
  p0_layout.glb    Corralejo and the reserved places in grey blocks (olw/blockout_p0.py), baked with the sun of its area.
  p0_layout.json   what the engine and the tools need to know about the layout (part centres, labels).
  planet.json      area suns (anchors) and frames (olw/planet_layout.layout_json).
  colliders.glb    the approved colliders with the new terrain and sea, plus the colliders of the blocks.
  piazza_inst.bin, piazza.json   the far trees only: the ones now in the sea, on Corralejo or on a reserved place are
                   removed, the others sit on the new ground (all trees within 60 m of the pole are untouched).
Baked light per area: the sky once; the sun lobe and the sun bounce once per area sun, blended per corner with the
weights of olw/planet_layout.weights (the engine blends the real-time sun with the same weights)."""
import sys, os, time, json, struct, math
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, bpy
from olw import view, bake as BK, export as EX, planet as PL, planet_layout as L, blockout_p0 as BO
from olw.core import *
ROOT = r'D:\3dGioia\storyboard\our-little-world'; OUT = os.path.join(ROOT, 'public', 'world'); CACHE = os.path.join(ROOT, 'blender', 'scenes', 'cache')
ORIG = os.path.join(ROOT, 'blender', 'scenes', 'versions', 'piazza_approvata_2026-12-03', 'public_world')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; DRAFT = 'draft' in args; R = L.R
SPP = (48, 32, 64, 96) if DRAFT else (256, 160, 384, 512)
KEEP_IN, KEEP_OUT = 55.0, 60.0           # approved terrain light inside KEEP_IN, blended to the new one by KEEP_OUT
t0 = time.time(); log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)
arc = lambda V: np.arccos(np.clip(unit(V)[:, 2], -1, 1)) * R

view.reset()
# ---------------------------------------------------------------- geometry
TG = PL.terrain(R); tV, tF, tUV, tM, tT = TG.arrays(); talb = s2l(tT[:, :3]) * np.array([.42, .40, .22]); tob = BK.make_mesh('terrain', tV, tF, talb)
o = BO.build(); bV, bF, bUV, bM, bT = o.g.arrays(); balb = s2l(bT[:, :3]); bob = BK.make_mesh('block', bV, bF, balb)
log('terrain', len(tF), 'faces; blocks', o.g.tris(), 'tris,', len(o.col), 'colliders')
tv_c = EX.corners(tF)[0]; bv_c = EX.corners(bF)[0]                     # corner -> vertex (the order of the baked loops)
def face_of_corner(F): return np.repeat(np.arange(len(F)), np.where(F[:, 3] < 0, 3, 4))
tfc = face_of_corner(tF); bfc = face_of_corner(bF)
WT = L.weights(unit(tV)); WB = L.weights(unit(bV)); NA = len(L.ANCHORS); names = [a['name'] for a in L.ANCHORS]; ip = names.index('piazza')

# ---------------------------------------------------------------- the approved bake of the terrain (same ico(1,7) topology)
z = np.load(os.path.join(CACHE, 'piazza_full.npz')); old = {t: z[f'terrain_{t}'].astype(np.float32) for t in ('sky', 'lobe', 'bounce', 'lamps')}
assert len(old['sky']) == len(tv_c), (len(old['sky']), len(tv_c))
s_c = arc(tV)[tv_c]
from olw import planet_v1 as P1
V1, F1, UV1, M1, T1 = P1.terrain(R).arrays(); nr = arc(tV) < KEEP_OUT      # the approved terrain: same mesh and colours near the piazza
assert np.array_equal(F1, tF) and np.abs(V1[nr] - tV[nr]).max() < 1e-6 and np.abs(T1[nr] - tT[nr]).max() < 1e-6 and np.array_equal(UV1.reshape(len(F1), -1)[(arc(tV)[np.maximum(F1, 0)] < KEEP_OUT).all(1)], tUV.reshape(len(tF), -1)[(arc(tV)[np.maximum(tF, 0)] < KEEP_OUT).all(1)]), 'terrain near the piazza differs from the approved one'

# ---------------------------------------------------------------- bake: sky once, lobe and bounce per area sun
sky = BK.bake_scene({'t': tob, 'b': bob}, [], L.PIAZZA_SUN, [], SPP, only=('sky',)); log('sky baked')
col = bpy.context.scene.collection; col.objects.unlink(tob); col.objects.unlink(bob); bpy.context.view_layer.update()
acc = {k: dict(lobe=np.zeros((n, 1), np.float32), bounce=np.zeros((n, 3), np.float32), w=np.zeros(n, np.float32)) for k, n in (('t', len(tv_c)), ('b', len(bv_c)))}
for a_i, a in enumerate(L.ANCHORS):
    wt = WT[:, a_i]; wb = WB[:, a_i]
    if a_i == ip:                        # the piazza sun: the approved bake (only where its weight is > 0, i.e. within 58 m)
        w = wt[tv_c]; acc['t']['lobe'] += old['lobe'] * w[:, None]; acc['t']['bounce'] += old['bounce'] * w[:, None]; acc['t']['w'] += w; continue
    kt = np.zeros(len(tF), bool); np.logical_or.at(kt, tfc, wt[tv_c] > 1e-3); kb = np.zeros(len(bF), bool); np.logical_or.at(kb, bfc, wb[bv_c] > 1e-3)
    objs, blk, sel = {}, [], {}
    for key, F, V, alb, k, fc in (('t', tF, tV, talb, kt, tfc), ('b', bF, bV, balb, kb, bfc)):
        if k.any(): objs[key] = BK.make_mesh(f'{key}_{a["name"]}', V, F[k], alb); sel[key] = np.nonzero(k[fc])[0]
        if (~k).any(): blk.append(BK.make_mesh(f'{key}_rest_{a["name"]}', V, F[~k], alb))
    log(a['name'], {k: len(v) for k, v in sel.items()}, 'corners to bake')
    r = BK.bake_scene(objs, blk, a['sun'], [], SPP, only=('lobe', 'bounce'))
    for key, ix in sel.items():
        vc = tv_c if key == 't' else bv_c; w = (wt if key == 't' else wb)[vc[ix]]
        acc[key]['lobe'][ix] += r[key]['lobe'] * w[:, None]; acc[key]['bounce'][ix] += r[key]['bounce'] * w[:, None]; acc[key]['w'][ix] += w
    for ob in list(objs.values()) + blk: bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()
col.objects.link(tob); col.objects.link(bob); bpy.context.view_layer.update()
def final(key):
    a = acc[key]; w = np.maximum(a['w'], 1e-6)[:, None]; return dict(sky=sky[key]['sky'].astype(np.float32), lobe=a['lobe'] / w, bounce=a['bounce'] / w, lamps=np.zeros((len(a['w']), 3), np.float32))
bt = final('t'); bb = final('b')
t = np.clip((s_c - KEEP_IN) / (KEEP_OUT - KEEP_IN), 0, 1); t = (t * t * (3 - 2 * t))[:, None]
for k in bt: bt[k] = (old[k] * (1 - t) + bt[k] * t).astype(np.float32)
same = s_c < KEEP_IN; log('terrain light inside', KEEP_IN, 'm identical to the approved bake:', all(np.array_equal(bt[k][same], old[k][same]) for k in bt))

# ---------------------------------------------------------------- export
def wn_normals(ob):
    m = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.keep_sharp = True; m.weight = 60; e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(e.loops) * 3, np.float32); e.corner_normals.foreach_get('vector', a); return a.reshape(-1, 3)
oct8 = lambda c: (c[:, 0] > 0).astype(int) + 2 * (c[:, 1] > 0) + 4 * (c[:, 2] > 0)
sz, st = EX.write_static(os.path.join(OUT, 'planet.glb'), tV, tF, tUV, tM, tT, wn_normals(tob), bt, oct8); log('planet glb', round(sz / 1e6, 1), 'MB', st)
# the sea follows the new terrain (the approved sea.glb had no water where the old land was: holes around Corralejo).
# Same code as build_piazza; near the piazza (terrain identical within 85 m) the sea is the approved one.
SG = PL.sea(R); sV, sF, sUV, sM, sT = SG.arrays(); vs_ = EX.corners(sF)[0]; ncs = len(vs_); bconst = dict(sky=np.full((ncs, 3), .7), lobe=np.full((ncs, 1), .4), bounce=np.full((ncs, 3), .1), lamps=np.zeros((ncs, 3)))
sz, st = EX.write_static(os.path.join(OUT, 'sea.glb'), sV, sF, sUV, sM, sT, unit(sV[vs_]), bconst, oct8); log('sea glb', round(sz / 1e6, 1), 'MB', st)
AREAS = ['corralejo'] + list(L.RESERVED)
def area_of(c):
    fr = [L.CORR] + list(L.RESERVED.values()); d = np.stack([L.arc_to(unit(c), f.c) for f in fr], 1); return d.argmin(1)
sz, st = EX.write_static(os.path.join(OUT, 'p0_layout.glb'), bV, bF, bUV, bM, bT, wn_normals(bob), bb, area_of); log('p0_layout glb', round(sz / 1e3), 'KB', st)
cen = lambda fr, xy: [round(float(v), 2) for v in fr.chart(np.array([xy], float))[0]]
parts = {n: dict(centre=cen(L.CORR, np.mean(np.array(p, float), 0))) for n, p in L.C_PARTS.items()}
json.dump(dict(R=R, portion='P0', sectors=AREAS, parts=parts, reserved={n: dict(centre=cen(f, (0, 0)), entry=cen(f, (0, -27))) for n, f in L.RESERVED.items()},
               spots=dict(tapas_oscar=cen(L.CORR, L.C_TAPAS), clock=cen(L.CORR, L.C_CLOCK), cove=cen(L.CORR, L.C_COVE[0]), ring=cen(L.CORR, L.C_RINGS[0][0]), dune_road_start=cen(L.CORR, L.C_ROADS['dune_road'][0][0]), roundabout=cen(L.CORR, L.C_ROUNDABOUT[0])),
               note='Pole-chart coordinates (m): x east, y north, as look.mjs cams.json and the dev teleport.'), open(os.path.join(OUT, 'p0_layout.json'), 'w'), indent=1)
pj = L.layout_json(EX.yup); pj['files'] = dict(planet='planet.glb', areas=[dict(name='p0_layout', static='p0_layout.glb', meta='p0_layout.json')])
json.dump(pj, open(os.path.join(OUT, 'planet.json'), 'w'), indent=1); log('planet.json', len(pj['anchors']), 'anchors')

# ---------------------------------------------------------------- colliders: the approved ones, new terrain and sea, the blocks
def read_glb(path):
    b = open(path, 'rb').read(); jl = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + jl]); off = 20 + jl; bl = struct.unpack_from('<I', b, off)[0]; B = b[off + 8: off + 8 + bl]
    DT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5120: np.int8, 5122: np.int16}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def acc_(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt = np.dtype(DT[a['componentType']]); nc = NC[a['type']]; stride = v.get('byteStride', nc * dt.itemsize)
        return np.ndarray((a['count'], nc), dt, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (stride, dt.itemsize)).copy()
    out = []
    for m in J['meshes']:
        p = m['primitives'][0]; out.append((m['name'], acc_(p['attributes']['POSITION']).astype(np.float64), acc_(p['attributes']['NORMAL'])[:, :3] / 127.0, acc_(p['indices']).reshape(-1, 3), J['materials'][p['material']]['name']))
    return out
g = EX.Glb(); kept = 0
for name, pos, nrm, idx, mat in read_glb(os.path.join(ORIG, 'colliders.glb')):
    if name in ('col_grass_terrain', 'col_water_sea'): continue
    g.mesh(name, pos, nrm, None, idx, mat); kept += 1
cv, cf = ico(1.0, 6); ch = PL.height(cv, R); cp = cv * (R + ch)[:, None]; sdist = np.arccos(np.clip(cv[:, 2], -1, 1)) * R; keep = (sdist[cf] > 33).any(1) & (ch[cf] > PL.SEA - .45).any(1); g.mesh('col_grass_terrain', EX.yup(cp), EX.yup(cv), None, cf[keep], 'col')
sv = cv * (R + PL.SEA - .45); deep = (ch[cf] < PL.SEA - .2).any(1); g.mesh('col_water_sea', EX.yup(sv), EX.yup(cv), None, cf[deep], 'col')
for c in o.col:
    p = np.asarray(c['pts'], float); g.mesh(c['name'], EX.yup(p), EX.yup(unit(p)), None, np.array([[0, 1, 2], [1, 2, 3]]) if c['kind'] == 'hull' else np.asarray(c['idx']), 'col')
log('colliders', g.save(os.path.join(OUT, 'colliders.glb')) // 1024, 'KB: approved', kept, '+ terrain, sea +', len(o.col), 'blocks')

# ---------------------------------------------------------------- far trees on the new ground
meta = json.load(open(os.path.join(ORIG, 'piazza.json'))); blob = open(os.path.join(ORIG, 'piazza_inst.bin'), 'rb').read(); REC = 64
from mathutils.kdtree import KDTree
kd = KDTree(len(tV)); [kd.insert(p, i) for i, p in enumerate(tV)]; kd.balance()
tvb = {k: np.stack([np.bincount(tv_c, np.asarray(a, float)[:, i], len(tV)) / np.maximum(np.bincount(tv_c, minlength=len(tV)), 1) for i in range(np.asarray(a).shape[1])], 1) for k, a in bt.items()}
nb = bytearray(); moved = removed = 0
for m in meta['instances']:
    n = m['count']; raw = blob[m['offset']: m['offset'] + n * REC]; m['offset'] = len(nb)
    if not m['name'].startswith('far_'): nb += raw; continue
    pos = np.frombuffer(raw, '<f4', n * 3).reshape(n, 3); R3 = np.frombuffer(raw, '<f4', n * 9, n * 12).reshape(n, 9); c = np.frombuffer(raw, np.uint8, n * 4, n * 48).reshape(n, 4)
    A, B, C = (np.frombuffer(raw, np.uint8, n * 4, n * (52 + 4 * j)).reshape(n, 4) for j in range(3))
    P = np.c_[pos[:, 0], -pos[:, 2], pos[:, 1]]; D = unit(P); s = arc(P); h, MK = PL.height(D, R, masks=True)
    ok = (s < L.NEAR) | ((PL._caps(D) > .045) & (h > PL.SEA + 1.0) & (MK['corr'] < .01) & (MK['res'] < .01) & (MK['road'] < .3)); fix = ok & (s >= L.NEAR)
    newP = P.copy(); newP[fix] = D[fix] * (R + h[fix] - .05)[:, None]
    if fix.any():
        idx = np.array([kd.find(p)[1] for p in newP[fix]]); e = EX.enc({k: tvb[k][idx] * .85 for k in tvb}); A, B, C = A.copy(), B.copy(), C.copy(); A[fix], B[fix], C[fix] = e['A'], e['B'], e['C']
    pos2 = EX.yup(newP).astype('<f4'); pos2[~fix] = pos[~fix]                         # untouched trees keep their exact bytes
    k = ok; m['count'] = int(k.sum()); moved += int(fix.sum()); removed += int((~k).sum())
    nb += pos2[k].tobytes() + R3[k].astype('<f4').tobytes() + c[k].tobytes() + A[k].tobytes() + B[k].tobytes() + C[k].tobytes()
open(os.path.join(OUT, 'piazza_inst.bin'), 'wb').write(nb); json.dump(meta, open(os.path.join(OUT, 'piazza.json'), 'w')); log('far trees: re-seated', moved, 'removed', removed)
log('done')
