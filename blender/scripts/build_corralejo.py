# -*- coding: utf-8 -*-
"""Builds, bakes and exports the real built portions of Corralejo:
  - P2: Full Corralejo Dunes + complete FV-104 road + all 4 stone rings + west hills (olw/dune_p2.py) — 'corralejo_dune' sun
  - P4: Full Av. Maritima seafront including approved P3 Fogalera (olw/lungomare_p4.py) — 'corralejo_paese' sun
  - P5: Tapas Oscar (Calle Iglesia 17) & Calle Iglesia alley (olw/tapas_p5.py) — 'corralejo_paese' sun
  - P6: Av. Ntra. Sra. del Carmen + Piazza ALE-HOP & Sabina + Roundabout + Paseo Sur (olw/carmen_p6.py) — 'corralejo_paese' sun
Usage:
  blender -b --factory-startup --python-exit-code 1 -P build_corralejo.py -- [draft|full] [nobake] [p2] [p4] [p5] [p6]
Run after build_planet.py, which rewrites planet.json and colliders.glb. Writes to public/world:
  corralejo_p2.glb, corralejo_p2_trans.glb, corralejo_p2_inst.glb/.bin/.json
  corralejo_p4.glb, corralejo_p4_trans.glb, corralejo_p4_inst.glb/.bin/.json
  corralejo_p5.glb, corralejo_p5_trans.glb, corralejo_p5_inst.glb/.bin/.json
  planet.json             files.areas += built portions (replaces old corralejo_p* entries cleanly)
  colliders.glb           + colliders of built portions (replaces old _p1_ / _p2_ / _p3_ / _p4_ / _p5_ colliders cleanly)
and tools/shots_p2.json (3 atmospheres) + tools/shots_p5.json (2 atmospheres).
The approved Piazza is NEVER touched: no file of it is read or written."""
import sys, os, time, json, struct, math, hashlib
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector
from olw import view, bake as BK, export as EX, planet as PL, planet_layout as L, blockout_p0 as BO, dune_p2 as D2, lungomare_p4 as LP4, tapas_p5 as TP5, carmen_p6 as CP6, sposta as SP, lungomare as LM, nord_p8 as NP8, casa_p7 as CP7
from olw.core import *

ROOT = r'D:\3dGioia\storyboard\our-little-world'; OUT = os.path.join(ROOT, 'public', 'world'); CACHE = os.path.join(ROOT, 'blender', 'scenes', 'cache')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DRAFT = 'draft' in args; NOBAKE = 'nobake' in args; R = L.R
WANT = [p for p in ('p2', 'p4', 'p5', 'p6', 'p7', 'p8') if p in args]
PORTIONS = WANT if WANT else ['p2', 'p4', 'p5', 'p6', 'p7', 'p8']
SPP = (48, 32, 64, 96) if DRAFT else (256, 160, 384, 512)
SUN_DUNE = next(a for a in L.ANCHORS if a['name'] == 'corralejo_dune')['sun']
SUN_TOWN = next(a for a in L.ANCHORS if a['name'] == 'corralejo_paese')['sun']
SUN_NORD = next(a for a in L.ANCHORS if a['name'] == 'corralejo_nord')['sun']     # the moved north keeps its approved light
t0 = time.time(); log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)

Rz4 = np.eye(4); Rz4[:3, :3] = L.CORR.Rz; Q4 = np.eye(4); Q4[:3, :3] = L.CORR.Q
def bend_corr_frame(m): return Q4 @ bend_frame(Rz4 @ np.asarray(m, float), R)

# ---------------------------------------------------------------- shared terrain & P0 blockout mesh
view.reset()
TG = PL.terrain(R); tV, tF, tUV, tM, tT = TG.arrays(); tob = BK.make_mesh('terrain', tV, tF, s2l(tT[:, :3]) * np.array([.42, .40, .22]))
dg = bpy.context.evaluated_depsgraph_get(); bvh_t = BVHTree.FromObject(tob, dg)
def hfn(xy):
    """Height of the real terrain mesh (piecewise linear) at local (x, y) of Corralejo."""
    xy = np.atleast_2d(np.asarray(xy, float)); P = L.CORR.to_planet(np.c_[xy, np.full(len(xy), 12.0)]); out = np.empty(len(xy))
    for i, p in enumerate(P):
        hit = bvh_t.ray_cast(Vector(p), Vector(-unit(p)), 44.0)
        out[i] = np.linalg.norm(np.array(hit[0])) - R if hit[0] is not None else D2.h_analytic(xy[i:i + 1])[0]
    return out

o_p0 = BO.build(); bV, bF, bUV, bM, bT = o_p0.g.arrays(); bob = BK.make_mesh('blocks', bV, bF, s2l(bT[:, :3]))
log('terrain & blocks ready; blocks:', len(bF), 'faces')

def bake_and_export(tag, sk, sun_vec):
    """Bend, Cycles-bake (with foliage GI blockers), smooth/fill covered corners, export static + trans + inst."""
    log(f'=== {tag.upper()} built:', sk.g.tris(), 'tris,', len(sk.lights), 'lights,', len(sk.col), 'colliders, inst', {k: len(v) for k, v in sk.inst.items()})
    for s in sk.inst.values(): s.flat = np.array(s.m) if len(s) else np.zeros((0, 4, 4)); s.m = [bend_corr_frame(m) for m in s.m]
    V, F, UV, M, Tn = sk.g.arrays(); V = L.CORR.to_planet(V)
    lights = [dict(l, pos=tuple(L.CORR.to_planet([l['pos']])[0])) for l in sk.lights]
    TRANS = ('GLASS', 'WATER', 'LAMP', 'POOL', 'SHALLOW'); op = ~np.isin(M.astype(str), TRANS)
    alb = s2l(Tn[:, :3]).copy()
    for k, c in BK.MEAN.items():
        f = M == k
        if f.any(): vid = np.unique(F[f][F[f] >= 0]); alb[vid] *= np.array(c)
    def sub(mask):
        f = F[mask]; u = np.unique(f[f >= 0]); lut = -np.ones(len(V), np.int64); lut[u] = np.arange(len(u)); return u, np.where(f >= 0, lut[np.maximum(f, 0)], -1)
    u, Fo = sub(op); ob = BK.make_mesh(tag, V[u], Fo, alb[u])

    # foliage instances as Cycles GI blockers (same approach as build_piazza.py)
    blockers = [tob, bob]; LV, LF, LC = [], [], []; nv = 0
    for name, s in sk.inst.items():
        if not len(s): continue
        v, f, _, mk, tt = s.template.arrays()
        if 'WATER' in mk or 'LAMP' in mk: continue
        lo, hi = v.min(0), v.max(0); ext = hi - lo; c = (lo + hi) / 2; m = np.array(s.m); n = len(m)
        col_ = s2l(np.array(s.t)[:, :3]) * s2l(tt[:, :3].mean(0))
        ax = np.argsort(-ext)[:2]; e0 = np.zeros(3); e1 = np.zeros(3); e0[ax[0]] = ext[ax[0]] / 2; e1[ax[1]] = ext[ax[1]] / 2
        q = np.array([c - e0 - e1 * .7, c + e0 - e1 * .7, c + e0 + e1 * .7, c - e0 + e1 * .7]); fo_ = np.array([[0, 1, 2, 3]])
        P = (q @ m[:, :3, :3].transpose(0, 2, 1)) + m[:, None, :3, 3]
        LV.append(P.reshape(-1, 3)); LF.append((fo_[None] + (np.arange(n) * 4)[:, None, None] + nv).reshape(-1, 4)); nv += n * 4; LC.append(np.repeat(col_, 4, 0))
    leaf_ob = None
    if LV:
        leaf_ob = BK.make_mesh(f'{tag}_leaves', np.concatenate(LV), np.concatenate(LF), np.concatenate(LC))
        blockers.append(leaf_ob); log(tag, 'leaf blockers', nv // 4)

    # bake (cached per portion)
    key = 'draft' if DRAFT else 'full'; cf = os.path.join(CACHE, f'corralejo_{tag}_{key}.npz')
    inst_sig = repr([(k, len(v)) for k, v in sorted(sk.inst.items())]).encode()
    sig = hashlib.md5(V[u].astype(np.float32).tobytes() + Fo.tobytes() + alb[u].astype(np.float32).tobytes() + np.asarray(sun_vec, np.float32).tobytes() + inst_sig + repr([(round(l['power'], 2), *np.round(l['pos'], 2)) for l in lights]).encode()).hexdigest()
    if NOBAKE and os.path.exists(cf) and str(np.load(cf)['sig']) == sig:
        z = np.load(cf); res = {t: z[t].astype(np.float32) for t in ('sky', 'lobe', 'bounce', 'lamps')}; log(tag, 'bake cache ok')
    else:
        res = BK.bake_scene({tag: ob}, blockers, sun_vec, lights, SPP)[tag]
        np.savez(cf, sig=sig, **{t: v.astype(np.float16) for t, v in res.items()}); log(tag, 'baked')

    # weighted normals, covered-corner fill, gentle smoothing
    md = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); md.mode = 'FACE_AREA'; md.keep_sharp = True; md.weight = 60
    dg2 = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg2).to_mesh()
    N = np.empty(len(ev.loops) * 3, np.float32); ev.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    bs = {k: np.asarray(v, np.float32) for k, v in res.items()}; vo, To, fo, mo = EX.corners(Fo)
    qn = np.round(N * 3).astype(np.int64); hk = vo * 1000003 + (qn[:, 0] + 4) * 10007 + (qn[:, 1] + 4) * 101 + (qn[:, 2] + 4)
    _, rep, gid = np.unique(hk, return_index=True, return_inverse=True); cnt_g = np.bincount(gid).astype(np.float64)
    st_ = np.r_[0, np.cumsum(np.where(Fo[:, 3] < 0, 3, 4))[:-1]]; fi_ = np.repeat(np.arange(len(Fo)), np.where(Fo[:, 3] < 0, 3, 4))
    def smooth_b(a, it=1):
        a = a.astype(np.float64)
        for _ in range(it):
            m = np.stack([np.bincount(gid, a[:, i]) / cnt_g for i in range(a.shape[1])], 1)[gid]
            fs = np.add.reduceat(m, st_, 0) / np.where(Fo[:, 3] < 0, 3, 4)[:, None]; m2 = fs[fi_]
            a = np.stack([np.bincount(gid, m2[:, i]) / cnt_g for i in range(a.shape[1])], 1)[gid] * .5 + m * .5
        return a.astype(np.float32)
    bvh = BVHTree.FromObject(ob, dg2); P0 = V[u][vo[rep]]; N0 = N[rep]; cov = np.zeros(len(rep), bool)
    for i in range(len(rep)):
        n = Vector(N0[i]); hit = bvh.ray_cast(Vector(P0[i]) + n * .004, n, .09)
        if hit[0] is not None: cov[i] = True
    def fill(a):
        a = a.astype(np.float64); g_ = np.stack([np.bincount(gid, a[:, i], len(rep)) / cnt_g for i in range(a.shape[1])], 1); ok = ~cov.copy()
        for _ in range(6):
            if ok.all(): break
            w = ok[gid].astype(np.float64); fs = np.add.reduceat(g_[gid] * w[:, None], st_, 0); fw = np.add.reduceat(w, st_)
            has = fw[fi_] > 0; val = fs[fi_] / np.maximum(fw[fi_], 1e-9)[:, None]
            acc = np.stack([np.bincount(gid, val[:, i] * has, len(rep)) for i in range(a.shape[1])], 1); n_ = np.bincount(gid, has, len(rep))
            new = (~ok) & (n_ > 0); g_[new] = acc[new] / n_[new][:, None]; ok |= new
        return g_[gid].astype(np.float32)
    WALL = np.isin(M[op].astype(str), ['PLASTER', 'WHITEWASH', 'BLOCKS', 'BRICK', 'RUBBLE', 'DRYSTONE', 'STONE', 'DUNESAND', 'ASPHALT', 'LAVA'])
    gw = np.zeros(len(rep), bool); gw[gid[WALL[fi_]]] = True; cov &= gw
    for k in bs: bs[k] = smooth_b(fill(bs[k]), 1)
    log(tag, 'covered corners filled', int(cov.sum()), 'of', len(rep), {k: (round(float(v.mean()), 3), round(float(np.percentile(v, 99)), 3)) for k, v in bs.items()})

    # split large static meshes cleanly into 2 halves for p6 (keeps draw calls low!) or 4 quadrants for wide p2/p4/p5
    def quad_sec(c):
        loc = L.CORR.local_of(unit(c))
        if tag in ('p6', 'p7'):
            return (loc[:, 1] > 20.0).astype(int)
        cx_ = 0.0 if tag == 'p2' else (5.0 if tag == 'p5' else 0.0)
        cy_ = -28.0 if tag == 'p2' else 36.0
        return (loc[:, 0] > cx_).astype(int) + 2 * (loc[:, 1] > cy_).astype(int)
    one = (lambda c: np.zeros(len(c), int)) if len(Fo) < 90000 else quad_sec
    name_static = f'corralejo_{tag}.glb'
    size, stats = EX.write_static(os.path.join(OUT, name_static), V[u], Fo, UV[op], M[op], Tn[u], N, bs, one)
    log(name_static, round(size / 1e6, 2), 'MB', stats)

    entries = []
    inst_entry = dict(name=f'corralejo_{tag}', static=name_static)
    if any(len(s) for s in sk.inst.values()):
        nv_ = len(u); cnt_v = np.maximum(np.bincount(vo, minlength=nv_), 1)
        vlight = {k: np.stack([np.bincount(vo, bs[k][:, i], minlength=nv_) / cnt_v for i in range(bs[k].shape[1])], 1) for k in bs}
        kd = KDTree(nv_)
        for i, p in enumerate(V[u]): kd.insert(p, i)
        kd.balance()
        def light_fn(pos, up_, name):
            out = {k: np.empty((len(pos), vlight[k].shape[1]), np.float32) for k in vlight}
            is_palm = name.startswith('palm_')
            for i, p in enumerate(pos):
                near = kd.find_n(p, 8); idx = np.array([j for _, j, _ in near]); ds = np.array([d for _, _, d in near]); w = 1.0 / (ds + .08) ** 2; w /= w.sum()
                for k in vlight:
                    val = (vlight[k][idx] * w[:, None]).sum(0)
                    if k == 'sky': val = np.maximum(val, .58 if is_palm else .36) * (1.12 if is_palm else 1.08)
                    elif k == 'lobe': val = np.maximum(val, .24 if is_palm else .16)
                    out[k][i] = val
            return out
        ni_glb, ni_bin, ni_json = f'corralejo_{tag}_inst.glb', f'corralejo_{tag}_inst.bin', f'corralejo_{tag}.json'
        si1, si2, imeta = EX.write_instances(os.path.join(OUT, ni_glb), os.path.join(OUT, ni_bin), sk.inst, light_fn)
        json.dump(dict(R=R, portion=tag.upper(), instances=imeta), open(os.path.join(OUT, ni_json), 'w'))
        inst_entry.update(inst=ni_glb, bin=ni_bin, meta=ni_json)
        log(f'corralejo_{tag}_inst', round(si1 / 1e6, 2), round(si2 / 1e6, 2), 'MB', [(m['name'], m['count']) for m in imeta])
    entries.append(inst_entry)

    tr = ~op
    if tr.any():
        u2, Ft = sub(tr); n2 = face_normals(V[u2], Ft); vt, _, _, _ = EX.corners(Ft); fid = np.repeat(np.arange(len(Ft)), np.where(Ft[:, 3] < 0, 3, 4)); Nt = EX.corner_normals_np(V[u2], Ft, n2, vt, fid)
        mt = M[tr][fid].astype(str); water = (mt == 'SHALLOW')[:, None]; nct = len(vt)
        bt = dict(sky=np.where(water, .7, .6) * np.ones((nct, 3)), lobe=np.where(water, .4, .3) * np.ones((nct, 1)), bounce=np.where(water, .1, .15) * np.ones((nct, 3)), lamps=np.where(water, 0., .32) * np.ones((nct, 3)))
        name_tr = f'corralejo_{tag}_trans.glb'
        s2, st2 = EX.write_static(os.path.join(OUT, name_tr), V[u2], Ft, UV[tr], M[tr], Tn[u2], Nt, bt, lambda c: np.zeros(len(c), int))
        log(name_tr, round(s2 / 1e6, 2), 'MB', st2)
        entries.append(dict(name=f'corralejo_{tag}_trans', static=name_tr))

    # clean up Blender scene objects before baking the next portion
    bpy.data.objects.remove(ob, do_unlink=True)
    if leaf_ob is not None: bpy.data.objects.remove(leaf_ob, do_unlink=True)
    bpy.context.view_layer.update()
    return entries

built_entries = []
built_cols = []
spots_all = {}

if 'p2' in PORTIONS:
    sk2 = D2.build(hfn)
    built_entries += bake_and_export('p2', sk2, SUN_DUNE)
    built_cols += sk2.col
    spots_all['p2'] = sk2.spots

# 10/12/2026 (Daniele's map): P4, P5 and P6 are authored in the OLD layout. Their part north of L.C_CUT (all of P5) moves north
# by L.C_DY; their terrain queries are warped the same way, so every piece stands on the ground it stood on before.
def authored(build, whole=False):
    mods = (LM, LP4, TP5, CP6); keep = [m.h_analytic for m in mods]; ha = LM.h_analytic
    for m in mods: m.h_analytic = lambda xy, _w=whole: ha(L.warp(np.atleast_2d(xy), _w))
    try: return build(lambda xy, _w=whole: hfn(L.warp(np.atleast_2d(xy), _w)))
    finally:
        for m, f in zip(mods, keep): m.h_analytic = f

def export_split(tag, sk, cut=None):
    global built_entries, built_cols
    skn, sks = SP.split(sk, (lambda x, y: L.moved(y)) if cut is None else (lambda x, y: np.asarray(y) > cut)); SP.move(skn, L.C_DY)
    for t, k, sun in ((tag, sks, SUN_TOWN), (tag + 'n', skn, SUN_NORD)):
        built_entries += bake_and_export(t, k, sun); built_cols += k.col; spots_all[t] = k.spots

if 'p4' in PORTIONS: export_split('p4', authored(LP4.build))

# P5: Calle Iglesia and Tapas Oscar move; its two south houses (y < 32.32) are the backs of the via al mare and stay.
if 'p5' in PORTIONS: export_split('p5', authored(TP5.build, whole=True), cut=L.C_CUT_P5)

if 'p6' in PORTIONS: export_split('p6', authored(CP6.build))
# P7 (home: Anzuelo, J. S. Elcano, Palangre, Geraneo) and P8 (the new stretch of avenida and lungomare): authored in the new layout
for tag, mod, sun in (('p7', CP7, SUN_TOWN), ('p8', NP8, SUN_NORD)):
    if tag in PORTIONS:
        skx = mod.build(hfn); built_entries += bake_and_export(tag, skx, sun); built_cols += skx.col; spots_all[tag] = skx.spots



# ---------------------------------------------------------------- update planet.json and colliders.glb
pj_path = os.path.join(OUT, 'planet.json'); pj = json.load(open(pj_path))
drop_prefixes = tuple(f'corralejo_{p}' for p in PORTIONS) + (('corralejo_p1',) if 'p2' in PORTIONS else ()) + (('corralejo_p3',) if 'p4' in PORTIONS else ())
ar = [a for a in pj.get('files', {}).get('areas', []) if not a['name'].startswith(drop_prefixes)]
ar += built_entries
pj.setdefault('files', {})['areas'] = ar
json.dump(pj, open(pj_path, 'w'), indent=1); log('planet.json areas', [a['name'] for a in ar])

def read_glb(path):
    b = open(path, 'rb').read(); jl = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + jl]); off = 20 + jl; bl = struct.unpack_from('<I', b, off)[0]; B = b[off + 8: off + 8 + bl]
    DT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5120: np.int8, 5122: np.int16}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def acc_(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt = np.dtype(DT[a['componentType']]); nc = NC[a['type']]; stride = v.get('byteStride', nc * dt.itemsize)
        return np.ndarray((a['count'], nc), dt, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (stride, dt.itemsize)).copy()
    return [(m['name'], acc_(m['primitives'][0]['attributes']['POSITION']).astype(np.float64), acc_(m['primitives'][0]['attributes']['NORMAL'])[:, :3] / 127.0, acc_(m['primitives'][0]['indices']).reshape(-1, 3), J['materials'][m['primitives'][0]['material']]['name']) for m in J['meshes']]

cp = os.path.join(OUT, 'colliders.glb'); g_col = EX.Glb(); kept = 0
drop_col_tags = tuple(f'_{p}_' for p in PORTIONS) + (('_p1_',) if 'p2' in PORTIONS else ()) + (('_p3_',) if 'p4' in PORTIONS else ())
for name, pos, nrm, idx, mat in read_glb(cp):
    if any(t in name for t in drop_col_tags): continue
    g_col.mesh(name, pos, nrm, None, idx, mat); kept += 1
for c in built_cols:
    p = L.CORR.to_planet(np.asarray(c['pts'], float))
    g_col.mesh(c['name'], EX.yup(p), EX.yup(unit(p)), None, np.array([[0, 1, 2], [1, 2, 3]]) if c['kind'] == 'hull' else np.asarray(c['idx']), 'col')
log('colliders.glb', g_col.save(cp) // 1024, 'KB: kept', kept, '+', len(built_cols), 'of', PORTIONS)

# ---------------------------------------------------------------- fixed cameras for P2 (3 atmospheres) & P5 (2 atmospheres)
def ch(x, y): return [round(float(v), 3) for v in L.CORR.chart([(x, y)])[0]]
def heading(a, b):
    p, q = L.CORR.chart([a, b]); d = q - p; return round(math.atan2(d[0], d[1]), 4)
def shot(name, time_, player, face, pos, look, fov, pz=None):
    px, py = player; pl = ch(px, py) + [heading((px, py), face)] + ([round(float(pz), 3)] if pz is not None else [])
    return dict(name=name, time=time_, player=pl, pose=dict(pos=ch(*pos[:2]) + [pos[2]], look=ch(*look[:2]) + [look[2]], fov=fov), wait=3)
H = lambda x, y: float(hfn(np.array([[x, y]]))[0])

if 'p2' in PORTIONS:
    rz = spots_all['p2']['ring'][2]
    rz_w = spots_all['p2']['ring_w'][2]
    cams_p2 = [
        # 1. Full FV-104 road arriving from the south isthmus looking north through the white dunes & west volcanic hills (ref. 05)
        ('p2_strada',    (2.6, -24.0),  (1.0, -34.0),   (1.5, -35.5, H(1.5, -35.5) + 1.80),  (0.5, -12.0, H(0.5, -12.0) + .60), 54, H(2.6, -24.0) + .22),
        # 2. High sweeping aerial over full FV-104, all 4 stone rings, full white dune field, west volcanic hills & open ocean (NO Lobos/Lanzarote!, ref. 06)
        ('p2_aerea',     (14.8, -21.2), (14.8, -26.0),  (-4.0, -56.0, H(-4.0, -56.0) + 18.5), (14.0, -16.0, -0.5), 62, rz + .15),
        # 3. East dunes & open turquoise coastline looking east/north-east (confirming open Atlantic with NO Lobos/Lanzarote!, ref. 07)
        ('p2_dune_riva', (22.0, -21.5), (36.0, -20.0),  (16.0, -34.0, rz + 7.2),              (42.0, -12.0, -1.0), 60, H(22.0, -21.5) + .85),
        # 4. West dunes & volcanic hills + western stone ring (-15, -39)
        ('p2_colline',   (-15.0, -39.2), (-36.0, -25.0), (-6.0, -48.5, rz_w + 5.2),           (-35.0, -26.0, 2.2), 58, rz_w + .15),
    ]
    shots_p2 = []
    for n, pl, face, pos, look, fov, pz in cams_p2:
        for t, tag_t in ((0, 'giorno'), (1, 'blu'), (2, 'notte')):
            shots_p2.append(shot(f'{n}_{tag_t}', t, pl, face, pos, look, fov, pz))
    json.dump(shots_p2, open(os.path.join(ROOT, 'tools', 'shots_p2.json'), 'w'), indent=1); log('tools/shots_p2.json', len(shots_p2), 'shots')

if 'p5' in PORTIONS:
    cams_p5 = [
        # 1. Hero 3/4 street view of Tapas Oscar, 13 Bistrot, barrels, yellow tablecloths & Canarian balcony house (exact ref. 08 angle!)
        ('p5_tapas_sera',   (3.6, 35.6),  (4.6, 40.3),  (-2.6, 34.4, 1.72), (7.6, 40.6, 2.35), 54),
        # 2. Front architectural closeup of Tapas Oscar: 3D TAPAS/OSCAR letters, 2 wagon wheels, X-railings, COCINA|TAPAS|OSCAR awnings & stone wall (ref. 09!)
        ('p5_tapas_fronte', (6.4, 35.4),  (4.5, 40.3),  (4.5, 33.4, 1.85),  (4.5, 40.4, 2.55), 56),
        # 3. Looking west down Calle Iglesia from the Av. Maritima corner: festoon lights, Canarian balcony, ochre TAPAS OSCAR sign & street life!
        ('p5_vicolo_est',   (14.6, 35.6), (8.0, 36.5),  (21.6, 35.4, 1.95), (6.5, 39.2, 2.45), 55),
        # 4. Close terrace detail: oak wine barrels, yellow tablecloths, pink flower boxes, glowing interior arch & Edison lights!
        ('p5_terrazza',     (4.3, 35.6),  (5.5, 40.3),  (8.4, 34.8, 1.68),  (3.8, 40.2, 2.05), 54),
    ]
    shots_p5 = []
    for n, pl, face, pos, look, fov in cams_p5:
        for t, tag_t in ((0, 'giorno'), (1, 'blu')):
            shots_p5.append(shot(f'{n}_{tag_t}', t, pl, face, pos, look, fov))
    json.dump(shots_p5, open(os.path.join(ROOT, 'tools', 'shots_p5.json'), 'w'), indent=1); log('tools/shots_p5.json', len(shots_p5), 'shots')

if 'p6' in PORTIONS:
    cams_p6 = [
        # 1. Iconic roundabout entry looking north up Av. del Carmen: Clock Tower left, orange Pizzeria, palm, yellow signpost, bike rack & shoes arcade right (exact ref. 01 angle!)
        ('p6_rotonda',     (-4.2, 2.2),  (-6.0, 12.0), (-4.8, -3.2, 2.15),  (-8.4, 14.0, 4.25), 65),
        # 2. Pedestrian Av. del Carmen shopping street looking north: 5 black bollards, wooden solar ring sculpture, ALE-HOP right, EDELWEISS & clipped Ficus trees left (exact ref. 02 angle!)
        ('p6_negozi',      (-7.2, 22.8), (-6.0, 34.0), (-5.6, 17.6, 1.88),  (-4.5, 30.0, 2.45), 60),
        # 3. Looking south-west from Av. del Carmen pedestrian zone toward Clock Tower, clipped Ficus trees, EDELWEISS & wooden ring sculpture
        ('p6_viale_sud',   (-6.2, 33.4), (-6.0, 20.0), (-5.8, 39.2, 2.05),  (-8.5, 18.0, 3.10), 58),
        # 4. Junction where Av. del Carmen opens onto Av. Maritima (CORRALEJO letters) & Calle Iglesia (Tapas Oscar right, Fogalera left)
        ('p6_sbocco_mare', (-6.0, 41.2), (-5.8, 52.0), (-6.2, 34.0, 2.05),  (-4.2, 50.5, 1.85), 58),
    ]
    shots_p6 = []
    for n, pl, face, pos, look, fov in cams_p6:
        for t, tag_t in ((0, 'giorno'), (1, 'blu'), (2, 'notte')):
            shots_p6.append(shot(f'{n}_{tag_t}', t, pl, face, pos, look, fov))
    json.dump(shots_p6, open(os.path.join(ROOT, 'tools', 'shots_p6.json'), 'w'), indent=1); log('tools/shots_p6.json', len(shots_p6), 'shots')

log('done')
