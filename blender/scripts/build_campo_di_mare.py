# -*- coding: utf-8 -*-
"""Builds, bakes and exports Campo di Mare (Marina di Cerveteri), the neighbourhood of Daniele and Gioia, in frame `planet_layout.CDM`.
Usage:
  blender -b --factory-startup --python-exit-code 1 -P build_campo_di_mare.py -- [draft|full] [nobake]
Writes to public/world:
  roma_campo_di_mare.glb, roma_campo_di_mare_trans.glb, roma_campo_di_mare_inst.glb/.bin, roma_campo_di_mare.json
  planet.json         files.areas += roma_campo_di_mare & _trans (replaces previous roma_campo_di_mare* entries);
                      anchor `campo_di_mare` and areas.campo_di_mare added or replaced (from planet_layout)
  colliders.glb       removes old _cdm_ colliders, appends the Campo di Mare ones
and tools/shots_campo_di_mare.json. Nothing else is touched (no grey block to strip: the spot was open sea)."""
import sys, os, time, json, struct, math, hashlib
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector
from olw import view, bake as BK, export as EX, planet as PL, planet_layout as L, roma_campo_di_mare as CM
from olw.core import *

ROOT = r'D:\3dGioia\storyboard\our-little-world'
OUT = os.path.join(ROOT, 'public', 'world')
CACHE = os.path.join(ROOT, 'blender', 'scenes', 'cache')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DRAFT = 'draft' in args
NOBAKE = 'nobake' in args
R = L.R
SPP = (48, 32, 64, 96) if DRAFT else (192, 128, 256, 384)

FR = L.CDM
SUN_CDM = next(a for a in L.ANCHORS if a['name'] == 'campo_di_mare')['sun']
M_SW = CM.Z_SW
t0 = time.time()
log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)

Rz4 = np.eye(4); Rz4[:3, :3] = FR.Rz
Q4 = np.eye(4); Q4[:3, :3] = FR.Q
def bend_cdm_frame(m): return Q4 @ bend_frame(Rz4 @ np.asarray(m, float), R)

# ---------------------------------------------------------------- shared terrain blocker
view.reset()
TG = PL.terrain(R)
tV, tF, tUV, tM, tT = TG.arrays()
tob = BK.make_mesh('terrain', tV, tF, s2l(tT[:, :3]) * np.array([.42, .40, .22]))
log('terrain blocker ready')

# ---------------------------------------------------------------- build Campo di Mare
sk = CM.build()
tag = 'roma_campo_di_mare'
log(f'=== {tag.upper()} built:', sk.g.tris(), 'tris,', len(sk.lights), 'lights,', len(sk.col), 'colliders, inst', {k: len(v) for k, v in sk.inst.items()})

for s in sk.inst.values():
    s.flat = np.array(s.m) if len(s) else np.zeros((0, 4, 4))
    s.m = [bend_cdm_frame(m) for m in s.m]

V, F, UV, M, Tn = sk.g.arrays()
V = FR.to_planet(V)
lights = [dict(l, pos=tuple(FR.to_planet([l['pos']])[0])) for l in sk.lights]
TRANS = ('GLASS', 'WATER', 'LAMP', 'POOL', 'SHALLOW', 'SEATYR')
op = ~np.isin(M.astype(str), TRANS)

alb = s2l(Tn[:, :3]).copy()
for k, c in BK.MEAN.items():
    f = M == k
    if f.any():
        vid = np.unique(F[f][F[f] >= 0])
        alb[vid] *= np.array(c)
f = M == 'BRICKWARM'                       # the brick texture taken twice (neutral) under the orange tint of the photos
if f.any():
    vid = np.unique(F[f][F[f] >= 0]); alb[vid] *= np.array((.44, .25, .17))

def sub(mask):
    f = F[mask]
    u = np.unique(f[f >= 0])
    lut = -np.ones(len(V), np.int64)
    lut[u] = np.arange(len(u))
    return u, np.where(f >= 0, lut[np.maximum(f, 0)], -1)

u, Fo = sub(op)
ob = BK.make_mesh(tag, V[u], Fo, alb[u])

# Foliage instances as Cycles GI blockers
blockers = [tob]
LV, LF, LC = [], [], []
nv = 0
for name, s in sk.inst.items():
    if not len(s): continue
    v, f, _, mk, tt = s.template.arrays()
    if 'WATER' in mk or 'LAMP' in mk: continue
    lo, hi = v.min(0), v.max(0); ext = hi - lo; c = (lo + hi) / 2; m = np.array(s.m); n = len(m)
    col_ = s2l(np.array(s.t)[:, :3]) * s2l(tt[:, :3].mean(0))
    ax = np.argsort(-ext)[:2]; e0 = np.zeros(3); e1 = np.zeros(3); e0[ax[0]] = ext[ax[0]] / 2; e1[ax[1]] = ext[ax[1]] / 2
    q = np.array([c - e0 - e1 * .7, c + e0 - e1 * .7, c + e0 + e1 * .7, c - e0 + e1 * .7]); fo_ = np.array([[0, 1, 2, 3]])
    P = (q @ m[:, :3, :3].transpose(0, 2, 1)) + m[:, None, :3, 3]
    LV.append(P.reshape(-1, 3))
    LF.append((fo_[None] + (np.arange(n) * 4)[:, None, None] + nv).reshape(-1, 4))
    nv += n * 4
    LC.append(np.repeat(col_, 4, 0))
if LV:
    leaf_ob = BK.make_mesh(f'{tag}_leaves', np.concatenate(LV), np.concatenate(LF), np.concatenate(LC))
    blockers.append(leaf_ob)
    log(tag, 'leaf blockers', nv // 4)

# Cycles bake (cached)
key = 'draft' if DRAFT else 'full'
cf = os.path.join(CACHE, f'{tag}_{key}.npz')
inst_sig = repr([(k, len(v)) for k, v in sorted(sk.inst.items())]).encode()
sig = hashlib.md5(
    V[u].astype(np.float32).tobytes()
    + Fo.tobytes()
    + alb[u].astype(np.float32).tobytes()
    + np.asarray(SUN_CDM, np.float32).tobytes()
    + inst_sig
    + repr([(round(l['power'], 2), *np.round(l['pos'], 2)) for l in lights]).encode()
).hexdigest()

if NOBAKE and os.path.exists(cf) and str(np.load(cf)['sig']) == sig:
    z = np.load(cf)
    res = {t: z[t].astype(np.float32) for t in ('sky', 'lobe', 'bounce', 'lamps')}
    log(tag, 'bake cache ok')
else:
    res = BK.bake_scene({tag: ob}, blockers, SUN_CDM, lights, SPP)[tag]
    np.savez(cf, sig=sig, **{t: v.astype(np.float16) for t, v in res.items()})
    log(tag, 'baked')

# Weighted normals, covered-corner fill & gentle smoothing
md = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); md.mode = 'FACE_AREA'; md.keep_sharp = True; md.weight = 60
dg2 = bpy.context.evaluated_depsgraph_get()
ev = ob.evaluated_get(dg2).to_mesh()
N = np.empty(len(ev.loops) * 3, np.float32); ev.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
bs = {k: np.asarray(v, np.float32) for k, v in res.items()}
vo, To, fo, mo = EX.corners(Fo)
qn = np.round(N * 3).astype(np.int64)
hk = vo * 1000003 + (qn[:, 0] + 4) * 10007 + (qn[:, 1] + 4) * 101 + (qn[:, 2] + 4)
_, rep, gid = np.unique(hk, return_index=True, return_inverse=True)
cnt_g = np.bincount(gid).astype(np.float64)
st_ = np.r_[0, np.cumsum(np.where(Fo[:, 3] < 0, 3, 4))[:-1]]
fi_ = np.repeat(np.arange(len(Fo)), np.where(Fo[:, 3] < 0, 3, 4))

def smooth_b(a, it=1):
    a = a.astype(np.float64)
    for _ in range(it):
        m = np.stack([np.bincount(gid, a[:, i]) / cnt_g for i in range(a.shape[1])], 1)[gid]
        fs = np.add.reduceat(m, st_, 0) / np.where(Fo[:, 3] < 0, 3, 4)[:, None]; m2 = fs[fi_]
        a = np.stack([np.bincount(gid, m2[:, i]) / cnt_g for i in range(a.shape[1])], 1)[gid] * .5 + m * .5
    return a.astype(np.float32)

bvh = BVHTree.FromObject(ob, dg2)
P0 = V[u][vo[rep]]; N0 = N[rep]; cov = np.zeros(len(rep), bool)
for i in range(len(rep)):
    n = Vector(N0[i]); hit = bvh.ray_cast(Vector(P0[i]) + n * .004, n, .09)
    if hit[0] is not None: cov[i] = True

def fill(a):
    a = a.astype(np.float64)
    g_ = np.stack([np.bincount(gid, a[:, i], len(rep)) / cnt_g for i in range(a.shape[1])], 1)
    ok = ~cov.copy()
    for _ in range(6):
        if ok.all(): break
        w = ok[gid].astype(np.float64)
        fs = np.add.reduceat(g_[gid] * w[:, None], st_, 0); fw = np.add.reduceat(w, st_)
        has = fw[fi_] > 0; val = fs[fi_] / np.maximum(fw[fi_], 1e-9)[:, None]
        acc = np.stack([np.bincount(gid, val[:, i] * has, len(rep)) for i in range(a.shape[1])], 1)
        n_ = np.bincount(gid, has, len(rep))
        new = (~ok) & (n_ > 0); g_[new] = acc[new] / n_[new][:, None]; ok |= new
    return g_[gid].astype(np.float32)

WALL = np.isin(M[op].astype(str), ['PLASTER', 'BRICK', 'TERRACOTTA', 'STONE', 'STONEFINE', 'COBBLE', 'COBBLEFAR', 'SLABS', 'WHITEWASH', 'WOOD', 'WOODPAINT', 'ROOF', 'FABRIC', 'PAINTMETAL', 'METAL', 'IRON'])
gw = np.zeros(len(rep), bool); gw[gid[WALL[fi_]]] = True; cov &= gw
for k in bs: bs[k] = smooth_b(fill(bs[k]), 1)
log(tag, 'covered corners filled', int(cov.sum()), 'of', len(rep), {k: (round(float(v.mean()), 3), round(float(np.percentile(v, 99)), 3)) for k, v in bs.items()})

# Export static GLB
name_static = f'{tag}.glb'
size, stats = EX.write_static(os.path.join(OUT, name_static), V[u], Fo, UV[op], M[op], Tn[u], N, bs, lambda c: np.zeros(len(c), int))
log(name_static, round(size / 1e6, 2), 'MB', stats)

entries = []
inst_entry = dict(name=tag, static=name_static)
if any(len(s) for s in sk.inst.values()):
    nv_ = len(u); cnt_v = np.maximum(np.bincount(vo, minlength=nv_), 1)
    vlight = {k: np.stack([np.bincount(vo, bs[k][:, i], minlength=nv_) / cnt_v for i in range(bs[k].shape[1])], 1) for k in bs}
    kd = KDTree(nv_)
    for i, p in enumerate(V[u]): kd.insert(p, i)
    kd.balance()
    def light_fn(pos, up_, name):
        out = {k: np.empty((len(pos), vlight[k].shape[1]), np.float32) for k in vlight}
        for i, p in enumerate(pos):
            near = kd.find_n(p, 8); idx = np.array([j for _, j, _ in near]); ds = np.array([d for _, _, d in near]); w = 1.0 / (ds + .12) ** 2; w /= w.sum()
            for k in vlight:
                val = (vlight[k][idx] * w[:, None]).sum(0)
                if k == 'sky': val = np.maximum(val, .42) * 1.08
                elif k == 'lobe': val = np.maximum(val, .20)
                out[k][i] = val
        return out
    ni_glb, ni_bin, ni_json = f'{tag}_inst.glb', f'{tag}_inst.bin', f'{tag}.json'
    si1, si2, imeta = EX.write_instances(os.path.join(OUT, ni_glb), os.path.join(OUT, ni_bin), sk.inst, light_fn)
    json.dump(dict(R=R, area='ROMA_CAMPO_DI_MARE', instances=imeta), open(os.path.join(OUT, ni_json), 'w'))
    inst_entry.update(inst=ni_glb, bin=ni_bin, meta=ni_json)
    log(f'{tag}_inst', round(si1 / 1e6, 2), round(si2 / 1e6, 2), 'MB', [(m['name'], m['count']) for m in imeta])
entries.append(inst_entry)

# Export transparent GLB (GLASS + LAMP)
tr = ~op
if tr.any():
    u2, Ft = sub(tr)
    n2 = face_normals(V[u2], Ft)
    vt, _, _, _ = EX.corners(Ft)
    fid = np.repeat(np.arange(len(Ft)), np.where(Ft[:, 3] < 0, 3, 4))
    Nt = EX.corner_normals_np(V[u2], Ft, n2, vt, fid)
    nct = len(vt)
    bt = dict(
        sky=0.68 * np.ones((nct, 3)),
        lobe=0.36 * np.ones((nct, 1)),
        bounce=0.20 * np.ones((nct, 3)),
        lamps=0.55 * np.ones((nct, 3)),
    )
    name_tr = f'{tag}_trans.glb'
    s2, st2 = EX.write_static(os.path.join(OUT, name_tr), V[u2], Ft, UV[tr], M[tr], Tn[u2], Nt, bt, lambda c: np.zeros(len(c), int))
    log(name_tr, round(s2 / 1e6, 2), 'MB', st2)
    entries.append(dict(name=f'{tag}_trans', static=name_tr))

# ---------------------------------------------------------------- update planet.json and colliders.glb
pj_path = os.path.join(OUT, 'planet.json')
pj = json.load(open(pj_path))
ar = [a for a in pj.get('files', {}).get('areas', []) if not a['name'].startswith('roma_campo_di_mare')]
ar += entries
pj.setdefault('files', {})['areas'] = ar
lj = L.layout_json(EX.yup)
pj['anchors'] = [a for a in pj.get('anchors', []) if a['name'] != 'campo_di_mare'] + [a for a in lj['anchors'] if a['name'] == 'campo_di_mare']
pj.setdefault('areas', {})['campo_di_mare'] = lj['areas']['campo_di_mare']
json.dump(pj, open(pj_path, 'w'), indent=1)
log('planet.json areas:', [a['name'] for a in ar])

def read_glb(path):
    b = open(path, 'rb').read(); jl = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + jl]); off = 20 + jl; bl = struct.unpack_from('<I', b, off)[0]; B = b[off + 8: off + 8 + bl]
    DT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5120: np.int8, 5122: np.int16}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def acc_(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt = np.dtype(DT[a['componentType']]); nc = NC[a['type']]; stride = v.get('byteStride', nc * dt.itemsize)
        return np.ndarray((a['count'], nc), dt, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (stride, dt.itemsize)).copy()
    return [(m['name'], acc_(m['primitives'][0]['attributes']['POSITION']).astype(np.float64), acc_(m['primitives'][0]['attributes']['NORMAL'])[:, :3] / 127.0, acc_(m['primitives'][0]['indices']).reshape(-1, 3), J['materials'][m['primitives'][0]['material']]['name']) for m in J['meshes']]

cp = os.path.join(OUT, 'colliders.glb')
g_col = EX.Glb()
kept = 0
for name, pos, nrm, idx, mat in read_glb(cp):
    if '_cdm_' in name:
        continue
    g_col.mesh(name, pos, nrm, None, idx, mat)
    kept += 1
for c in sk.col:
    p = FR.to_planet(np.asarray(c['pts'], float))
    g_col.mesh(c['name'], EX.yup(p), EX.yup(unit(p)), None, np.array([[0, 1, 2], [1, 2, 3]]) if c['kind'] == 'hull' else np.asarray(c['idx']), 'col')
log('colliders.glb', g_col.save(cp) // 1024, 'KB: kept', kept, '+', len(sk.col), 'campo_di_mare')

# ---------------------------------------------------------------- verification cameras (tools/shots_campo_di_mare.json)
def ch(x, y): return [round(float(v), 3) for v in FR.chart([(x, y)])[0]]
def heading(a, b):
    p, q = FR.chart([a, b]); d = q - p; return round(math.atan2(d[0], d[1]), 4)
def shot(name, time_, player, face, pos, look, fov, pz=3.14):
    px, py = player; pl = ch(px, py) + [heading((px, py), face), round(float(pz), 3)]
    return dict(name=name, time=time_, player=pl, pose=dict(pos=ch(*pos[:2]) + [pos[2]], look=ch(*look[:2]) + [look[2]], fov=fov), wait=3)

HX = CM.HOME_DOOR_X
cams = [
    # 1. casa nostra from the front as in photo 20: carports and shade nets, the path between the peeling low walls, the door
    ('cdm_casa',        (HX, -38.4), (HX, -34.0),  (HX - .6, -47.0, 1.7), (HX, -34.0, 4.6),  60, 0.0),
    # 2. their balcony (photo 22): first floor, right of the front
    ('cdm_balcone',     (HX, -38.4), (HX, -34.0),  (HX - 2.6, -41.8, 1.9), (-15.5, -34.6, 4.3), 46, 0.0),
    # 3. the door and the forecourt, close
    ('cdm_portone',     (HX, -38.4), (HX, -34.0),  (HX + 1.2, -42.5, 1.8), (HX - .3, -34.0, 2.4), 58, 0.0),
    # 4. Via delle Peonie towards Via degli Eucalipti
    ('cdm_peonie',      (-42.0, -30.0), (-42.0, -10.0), (-42.6, -41.0, 2.2), (-41.0, -8.0, 3.0), 64, 0.0),
    # 5. Via degli Eucalipti towards the roundabout
    ('cdm_eucalipti',   (-22.0, -8.0), (10.0, -8.0),  (-36.0, -7.0, 2.4),   (14.0, -8.5, 3.2),    62, 0.0),
    # 6. left into Viale Adriatico: roundabouts, median, shops, the sea at the end
    ('cdm_adriatico',   (28.0, 2.0), (28.0, 30.0),    (24.6, -3.2, 2.6),    (28.5, 34.0, 3.6),    62, 0.0),
    # 7. the Lungomare as in photos 23-24: promenade, palms, block seats, lamps, the fence and the sea on the right
    ('cdm_lungomare',   (18.0, 55.8), (-20.0, 56.4),  (26.0, 55.0, 1.9),    (-18.0, 57.4, 1.3),   60, M_SW),
    # 8. from the promenade towards the sea
    ('cdm_mare',        (10.0, 57.6), (10.0, 80.0),   (8.6, 54.4, 2.3),     (11.0, 80.0, -1.4),   62, M_SW),
    # 9. the beach and the sea
    ('cdm_spiaggia',    (28.0, 63.4), (28.0, 90.0),   (26.5, 57.4, 2.4),    (29.5, 86.0, -1.6),   64, CM.SPOT_SPIAGGIA_Z),
    # 10. the beach establishment from its parking (photos 27-28)
    ('cdm_stabilimento', (49.3, 58.0), (49.3, 62.0),  (47.4, 52.0, 1.8),    (51.0, 61.6, 1.7),    62, .03),
    # 11. the lido from the water's edge: umbrellas in rows, loungers, the deck and its pergola, the lifeguard chair; 12. the shore and its foam
    ('cdm_lido',        (49.3, 67.0), (45.0, 66.0),   (51.2, 71.6, 3.3),    (41.0, 64.6, .4),     58, float(CM.beach_z(np.array([49.3]), np.array([67.0]))[0]) + .14),
    ('cdm_riva',        (24.0, 65.2), (30.0, 68.0),   (18.6, 63.4, 1.7),    (30.0, 68.2, -1.1),   56, float(CM.beach_z(np.array([24.0]), np.array([65.2]))[0])),
    # 8. aerial view of the neighbourhood: condos, villas, the seafront and the sea
    ('cdm_aerea',       (HX, -38.4), (HX, -34.0),     (-30.0, 20.0, 80.0),  (0.0, 10.0, 0.0),     60, 0.0),
]
shots = []
for n, pl, face, pos, look, fov, pz in cams:
    for t, tag_t in ((0, 'giorno'), (1, 'blu')):
        shots.append(shot(f'{n}_{tag_t}', t, pl, face, pos, look, fov, pz))
json.dump(shots, open(os.path.join(ROOT, 'tools', 'shots_campo_di_mare.json'), 'w'), indent=1)
log('tools/shots_campo_di_mare.json:', len(shots), 'shots')
log('done')
