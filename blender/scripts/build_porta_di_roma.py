# -*- coding: utf-8 -*-
"""Builds, bakes and exports Galleria Commerciale Porta di Roma (Roma · Bufalotta) on plateau `riserva_3`.
Usage:
  blender -b --factory-startup --python-exit-code 1 -P build_porta_di_roma.py -- [draft|full] [nobake]
Writes to public/world:
  roma_porta_di_roma.glb, roma_porta_di_roma_trans.glb, roma_porta_di_roma_inst.glb/.bin, roma_porta_di_roma.json
  p0_layout.glb       removes ONLY `BLOCK__3` (riserva_3 grey placeholder slab), leaving everything else untouched
  planet.json         files.areas += roma_porta_di_roma & roma_porta_di_roma_trans (replaces previous roma_porta_di_roma* entries)
  colliders.glb       removes old p0_riserva_3 & _pdr_ colliders, appends Porta di Roma colliders
and tools/shots_porta_di_roma.json (all 3 terraced plazas, Ingresso Sud, Torre & Ingresso Nord, Leroy Merlin, IKEA, aerial).
The approved Piazza, Corralejo, La Mangiatoia, and Juvenia are NEVER touched."""
import sys, os, time, json, struct, math, hashlib
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector
from olw import view, bake as BK, export as EX, planet as PL, planet_layout as L, roma_porta_di_roma as RP
from olw.core import *

ROOT = r'D:\3dGioia\storyboard\our-little-world'
OUT = os.path.join(ROOT, 'public', 'world')
CACHE = os.path.join(ROOT, 'blender', 'scenes', 'cache')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DRAFT = 'draft' in args
NOBAKE = 'nobake' in args
R = L.R
SPP = (48, 32, 64, 96) if DRAFT else (192, 128, 256, 384)

FR = L.RESERVED['riserva_3']
SUN_PDR = next(a for a in L.ANCHORS if a['name'] == 'riserva_3')['sun']
t0 = time.time()
log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)

Rz4 = np.eye(4); Rz4[:3, :3] = FR.Rz
Q4 = np.eye(4); Q4[:3, :3] = FR.Q
def bend_pdr_frame(m): return Q4 @ bend_frame(Rz4 @ np.asarray(m, float), R)

# ---------------------------------------------------------------- shared terrain blocker
view.reset()
TG = PL.terrain(R)
tV, tF, tUV, tM, tT = TG.arrays()
tob = BK.make_mesh('terrain', tV, tF, s2l(tT[:, :3]) * np.array([.42, .40, .22]))
log('terrain blocker ready')

# ---------------------------------------------------------------- build Porta di Roma
sk = RP.build()
tag = 'roma_porta_di_roma'
log(f'=== {tag.upper()} built:', sk.g.tris(), 'tris,', len(sk.lights), 'lights,', len(sk.col), 'colliders, inst', {k: len(v) for k, v in sk.inst.items()})

for s in sk.inst.values():
    s.flat = np.array(s.m) if len(s) else np.zeros((0, 4, 4))
    s.m = [bend_pdr_frame(m) for m in s.m]

V, F, UV, M, Tn = sk.g.arrays()
V = FR.to_planet(V)
lights = [dict(l, pos=tuple(FR.to_planet([l['pos']])[0])) for l in sk.lights]
TRANS = ('GLASS', 'WATER', 'LAMP', 'POOL', 'SHALLOW')
op = ~np.isin(M.astype(str), TRANS)

alb = s2l(Tn[:, :3]).copy()
for k, c in BK.MEAN.items():
    f = M == k
    if f.any():
        vid = np.unique(F[f][F[f] >= 0])
        alb[vid] *= np.array(c)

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
    + np.asarray(SUN_PDR, np.float32).tobytes()
    + inst_sig
    + repr([(round(l['power'], 2), *np.round(l['pos'], 2)) for l in lights]).encode()
).hexdigest()

if NOBAKE and os.path.exists(cf) and str(np.load(cf)['sig']) == sig:
    z = np.load(cf)
    res = {t: z[t].astype(np.float32) for t in ('sky', 'lobe', 'bounce', 'lamps')}
    log(tag, 'bake cache ok')
else:
    res = BK.bake_scene({tag: ob}, blockers, SUN_PDR, lights, SPP)[tag]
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
    json.dump(dict(R=R, area='ROMA_PORTA_DI_ROMA', instances=imeta), open(os.path.join(OUT, ni_json), 'w'))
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

# ---------------------------------------------------------------- strip BLOCK__3 (riserva_3 grey slab) from p0_layout.glb cleanly
def strip_p0_riserva3():
    p0_path = os.path.join(OUT, 'p0_layout.glb')
    b = open(p0_path, 'rb').read()
    jl = struct.unpack_from('<I', b, 12)[0]
    J = json.loads(b[20:20 + jl])
    off = 20 + jl
    bl = struct.unpack_from('<I', b, off)[0]
    B = b[off + 8: off + 8 + bl]
    drop = [i for i, m in enumerate(J['meshes']) if m['name'] == 'BLOCK__3']
    if not drop:
        log('p0_layout.glb already has no BLOCK__3')
        return
    drop_idx = drop[0]
    J['scenes'][0]['nodes'] = [ni for ni in J['scenes'][0]['nodes'] if J['nodes'][ni].get('mesh') != drop_idx]
    jb = json.dumps(J, separators=(',', ':')).encode()
    jb += b' ' * ((4 - len(jb) % 4) % 4)
    bb = B + b'\x00' * ((4 - len(B) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb)
    out = struct.pack('<3I', 0x46546C67, 2, total) + struct.pack('<2I', len(jb), 0x4E4F534A) + jb + struct.pack('<2I', len(bb), 0x004E4942) + bb
    open(p0_path, 'wb').write(out)
    log('p0_layout.glb stripped BLOCK__3 (riserva_3), nodes remaining:', len(J['scenes'][0]['nodes']))

strip_p0_riserva3()

# ---------------------------------------------------------------- update planet.json and colliders.glb
pj_path = os.path.join(OUT, 'planet.json')
pj = json.load(open(pj_path))
ar = [a for a in pj.get('files', {}).get('areas', []) if not a['name'].startswith('roma_porta_di_roma')]
ar += entries
pj.setdefault('files', {})['areas'] = ar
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
    if 'p0_riserva_3' in name or '_pdr_' in name:
        continue
    g_col.mesh(name, pos, nrm, None, idx, mat)
    kept += 1
for c in sk.col:
    p = FR.to_planet(np.asarray(c['pts'], float))
    g_col.mesh(c['name'], EX.yup(p), EX.yup(unit(p)), None, np.array([[0, 1, 2], [1, 2, 3]]) if c['kind'] == 'hull' else np.asarray(c['idx']), 'col')
log('colliders.glb', g_col.save(cp) // 1024, 'KB: kept', kept, '+', len(sk.col), 'porta_di_roma')

# ---------------------------------------------------------------- verification cameras (tools/shots_porta_di_roma.json)
def ch(x, y): return [round(float(v), 3) for v in FR.chart([(x, y)])[0]]
def heading(a, b):
    p, q = FR.chart([a, b]); d = q - p; return round(math.atan2(d[0], d[1]), 4)
def shot(name, time_, player, face, pos, look, fov, pz=3.14):
    px, py = player; pl = ch(px, py) + [heading((px, py), face), round(float(pz), 3)]
    return dict(name=name, time=time_, player=pl, pose=dict(pos=ch(*pos[:2]) + [pos[2]], look=ch(*look[:2]) + [look[2]], fov=fov), wait=3)

cams = [
    # 1. Hero Piazzale Decathlon (Piano 0) looking North-East toward Decathlon, Ingresso Sud, Escalator, UCI & Tower!
    ('pdr_hero_p0',       (1.5, -10.0), (7.0, 9.0),    (1.2, -12.8, 5.15),   (7.2, 10.5, 9.2),    60, RP.Z_0),
    # 2. Close-up Ingresso Sud (Piano 0), black totem, olive planters, silver escalator & Tower soaring above!
    ('pdr_ingresso_sud',  (6.0, 1.5),   (6.1, 13.5),   (5.8, -2.5, 5.10),    (7.6, 12.0, 8.8),    58, RP.Z_0),
    # 3. Piazzale Decathlon looking South-West toward Leroy Merlin (green ramp, Garden Center, 3D rooftop letters & pyramid)!
    ('pdr_leroy_merlin',  (3.0, -3.5),  (-9.0, -16.8), (5.5, -3.0, 5.45),    (-10.5, -16.8, 6.2), 62, RP.Z_0),
    # 4. Piazzale IKEA (Piano -1) facing the covered stairs: Leroy Merlin gable on the right, Decathlon on the left, IKEA behind
    ('pdr_piazzale_scale', (-20.5, -1.0), (-11.8, -0.3), (-21.2, 2.2, 2.45),  (-11.0, -3.2, 3.6),   74, RP.Z_M1),
    # 5. Leroy Merlin entrance gable from the piazzale
    ('pdr_leroy_ingresso', (-18.1, -6.0), (-18.1, -13.8),(-15.6, 3.2, 2.6),    (-18.4, -14.0, 6.4),  58, RP.Z_M1),
    # 5b. Turning round: the long blue IKEA wall behind
    ('pdr_ikea_spalle',    (-15.5, 0.5),  (-24.4, 2.0),  (-12.9, -3.0, 2.6),   (-24.4, 4.0, 6.0),    66, RP.Z_M1),
    # 6. Piano +1 East Promenade looking North straight at the Slanted Tower, Ingresso Principale Nord & Fratelli La Bufala!
    ('pdr_promenade_p1',  (18.6, 1.5),  (17.0, 15.8),  (18.5, -4.5, 9.25),   (17.6, 15.8, 12.6),  62, RP.Z_P1),
    # 7. Piano +1 Cinema Terrace looking West-North-West at UCI Cinemas IMAX brise-soleil + IKEA beyond!
    ('pdr_uci_terrace',   (10.0, 11.8), (-4.0, 16.0),  (11.5, 11.6, 9.45),   (-5.0, 15.5, 12.8),  62, RP.Z_P1),
    # 8. Aerial 3-Plaza Master Overview (matching the user's annotated reference photo angle!)
    ('pdr_aerea',         (1.5, -10.0), (2.0, 4.0),    (-4.0, -34.0, 29.0),  (2.0, 6.0, 5.5),     56, RP.Z_0),
]
shots = []
for n, pl, face, pos, look, fov, pz in cams:
    for t, tag_t in ((0, 'giorno'), (1, 'blu')):
        shots.append(shot(f'{n}_{tag_t}', t, pl, face, pos, look, fov, pz))
json.dump(shots, open(os.path.join(ROOT, 'tools', 'shots_porta_di_roma.json'), 'w'), indent=1)
log('tools/shots_porta_di_roma.json:', len(shots), 'shots')
log('done')
