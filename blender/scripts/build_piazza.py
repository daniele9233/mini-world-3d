# -*- coding: utf-8 -*-
"""Builds, bakes and exports the piazza. Usage:
 blender -b --factory-startup --python-exit-code 1 -P build_piazza.py -- [draft|full] [nobake] [noplants] [noprops] [save]
Output: public/world/piazza.glb, piazza_inst.glb/.bin, piazza.json, probes.bin, colliders.glb ; cache in blender/scenes/cache."""
import sys, os, time, json, hashlib
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, bpy
from olw import view, bake as BK, export as EX, town as TN, piazza as PZ, ground as GR, planet as PL
from olw.core import *
ROOT = r'D:\3dGioia\storyboard\our-little-world'; OUT = os.path.join(ROOT, 'public', 'world'); CACHE = os.path.join(ROOT, 'blender', 'scenes', 'cache'); os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; DRAFT = 'draft' in args; R = 90.0; SUN = unit(np.array([-.82, -.36, .455]))
t0 = time.time(); log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)
view.reset(); sk = TN.Sink(); PZ.town(sk); PZ.paving(sk); log('town', sk.g.tris())
if 'noprops' not in args:
    try:
        from olw import dress; dress.run(sk, plants='noplants' not in args); log('dressed', sk.g.tris(), {k: len(v) for k, v in sk.inst.items()}, 'lights', len(sk.lights))
    except ImportError as e: log('no dressing:', e)

# ---------------------------------------------------------------- bend onto the planet
V, F, UV, M, Tn = sk.g.arrays(); flatV = V.copy(); V = bend(V, R); lights = [dict(l, pos=tuple(bend(np.array([l['pos']]), R)[0])) for l in sk.lights]
for s in sk.inst.values(): s.flat = np.array(s.m); s.m = [bend_frame(m, R) for m in s.m]
TRANS = ('GLASS', 'WATER', 'LAMP', 'POOL'); op = ~np.isin(M.astype(str), TRANS); log('bent; opaque faces', int(op.sum()), 'lights', len(lights))
def albedo(M, Tn):
    vert = np.zeros((len(Tn), 3)); lin = s2l(Tn[:, :3]); return lin
# per-vertex albedo: tint (linear); textured non-neutral materials multiply by their mean colour
alb = s2l(Tn[:, :3]).copy()
for k, c in BK.MEAN.items():
    f = M == k
    if f.any(): vid = np.unique(F[f][F[f] >= 0]); alb[vid] *= np.array(c)
def sub(mask):
    f = F[mask]; u = np.unique(f[f >= 0]); lut = -np.ones(len(V), np.int64); lut[u] = np.arange(len(u)); return u, np.where(f >= 0, lut[np.maximum(f, 0)], -1)
u, Fo = sub(op); ob = BK.make_mesh('static', V[u], Fo, alb[u]); log('mesh', len(u), 'verts')

# the whole planet: terrain (baked too) and sea (not a blocker)
TG = PL.terrain(R); SG = PL.sea(R); tV, tF, tUV, tM, tT = TG.arrays(); tob = BK.make_mesh('terrain', tV, tF, s2l(tT[:, :3]) * np.array([.42, .40, .22])); log('terrain', len(tF), 'faces; sea', SG.tris())
# leaves as light blockers (two triangles per leaf instance)
blockers = []; LV, LF, LC = [], [], []; nv = 0
for name, s in sk.inst.items():
    if name.startswith('roof') or not len(s): continue
    v, f, _, mk, tt = s.template.arrays()
    if 'WATER' in mk or 'LAMP' in mk: continue
    lo, hi = v.min(0), v.max(0); ext = hi - lo; c = (lo + hi) / 2; m = np.array(s.m); n = len(m); col = s2l(np.array(s.t)[:, :3]) * s2l(tt[:, :3].mean(0))
    if name.startswith('far_'):           # whole trees: an octahedron around the canopy
        lo2 = lo.copy(); lo2[2] = lo[2] + ext[2] * .35; c = (lo2 + hi) / 2; e = (hi - lo2) / 2 * .8; q = np.array([c + [e[0], 0, 0], c - [e[0], 0, 0], c + [0, e[1], 0], c - [0, e[1], 0], c + [0, 0, e[2]], c - [0, 0, e[2]]]); fo = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); k = 6
    else:
        ax = np.argsort(-ext)[:2]; e0 = np.zeros(3); e1 = np.zeros(3); e0[ax[0]] = ext[ax[0]] / 2; e1[ax[1]] = ext[ax[1]] / 2; q = np.array([c - e0 - e1 * .7, c + e0 - e1 * .7, c + e0 + e1 * .7, c - e0 + e1 * .7]); fo = np.array([[0, 1, 2, 3]]); k = 4
    P = (q @ m[:, :3, :3].transpose(0, 2, 1)) + m[:, None, :3, 3]; LV.append(P.reshape(-1, 3)); ff = (fo[None] + (np.arange(n) * k)[:, None, None] + nv).reshape(-1, fo.shape[1]); LF.append(ff if fo.shape[1] == 4 else np.c_[ff, -np.ones(len(ff), int)]); nv += n * k; LC.append(np.repeat(col, k, 0))
if LV: blockers.append(BK.make_mesh('leaves', np.concatenate(LV), np.concatenate([np.c_[f, -np.ones(len(f), int)] if f.shape[1] == 3 else f for f in LF]), np.concatenate(LC))); log('leaf blockers', nv // 4)

# probes
gx, gy, gz = np.arange(-27, 27.1, 1.5), np.arange(-36, 36.1, 1.5), np.array([.35, 1.2, 2.2, 3.4, 5.0, 7.0, 9.5, 12.5, 16.5]); GX, GY, GZ = np.meshgrid(gx, gy, gz, indexing='ij'); pf = np.stack([GX, GY, GZ], -1).reshape(-1, 3); bad = np.zeros(len(pf), bool)
for c in sk.col:
    if c['kind'] == 'hull' and c['name'] != 'tower': h = c['pts'][1][2] - 1.5; bad |= GR.in_poly(pf[:, :2], c['pts'][::2, :2]) & (pf[:, 2] < h + .3)
ax6 = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); pr = .03; PV = (pf[:, None] + ax6[None] * pr).reshape(-1, 3); of = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); PF = (of[None] + (np.arange(len(pf)) * 6)[:, None, None]).reshape(-1, 3); PF = np.c_[PF, -np.ones(len(PF), np.int64)]
pob = BK.make_mesh('probes', bend(PV, R), PF, np.full((len(PV), 3), .5), 180.0); log('probes', len(pf), 'bad', int(bad.sum()))

key = 'draft' if DRAFT else 'full'; cf = os.path.join(CACHE, f'piazza_{key}.npz'); sig = hashlib.md5(tV.astype(np.float32).tobytes() + V[u].astype(np.float32).tobytes() + Fo.tobytes() + alb[u].astype(np.float32).tobytes() + repr([(round(l['power'], 2), *np.round(l['pos'], 2)) for l in lights]).encode()).hexdigest()
if 'nobake' in args and os.path.exists(cf) and str(np.load(cf)['sig']) == sig: z = np.load(cf); res = {k: {t: z[f'{k}_{t}'] for t in ('sky', 'lobe', 'bounce', 'lamps')} for k in ('static', 'probes', 'terrain')}; log('bake cache ok')
else:
    res = BK.bake_scene({'static': ob, 'probes': pob, 'terrain': tob}, blockers, SUN, lights, (48, 32, 64, 96) if DRAFT else (256, 160, 384, 512)); np.savez(cf, sig=sig, **{f'{k}_{t}': v.astype(np.float16) for k, d in res.items() for t, v in d.items()}); log('baked')

# ---------------------------------------------------------------- normals (area weighted) and full corner arrays
md = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); md.mode = 'FACE_AREA'; md.keep_sharp = True; md.weight = 60; dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg).to_mesh(); N = np.empty(len(ev.loops) * 3, np.float32); ev.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); log('normals', len(N))
bs = {k: np.asarray(v, np.float32) for k, v in res['static'].items()}
# denoise: average the baked values of coincident corners with similar normals, then one smoothing pass along faces
vo, To, fo, mo = EX.corners(Fo); nc = len(vo)
def smooth(a, it=1):
    q = np.round(N * 3).astype(np.int64); h = vo * 1000003 + (q[:, 0] + 4) * 10007 + (q[:, 1] + 4) * 101 + (q[:, 2] + 4); _, inv = np.unique(h, return_inverse=True); cnt = np.bincount(inv).astype(np.float32)
    for _ in range(it):
        m = np.stack([np.bincount(inv, a[:, i]) / cnt for i in range(a.shape[1])], 1)[inv]; st = np.r_[0, np.cumsum(np.where(Fo[:, 3] < 0, 3, 4))[:-1]]; fs = np.add.reduceat(m, st, 0) / np.where(Fo[:, 3] < 0, 3, 4)[:, None]; fi = np.repeat(np.arange(len(Fo)), np.where(Fo[:, 3] < 0, 3, 4)); m2 = fs[fi]; a = np.stack([np.bincount(inv, m2[:, i]) / cnt for i in range(a.shape[1])], 1)[inv] * .5 + m * .5
    return a.astype(np.float32)
# covered corners: something solid right in front of them (sills, plinths, frames, steps). Cycles bakes them black and the
# black would bleed by interpolation onto the visible faces: replace them with the values of their uncovered neighbours.
from mathutils.bvhtree import BVHTree
from mathutils import Vector
qn = np.round(N * 3).astype(np.int64); hk = vo * 1000003 + (qn[:, 0] + 4) * 10007 + (qn[:, 1] + 4) * 101 + (qn[:, 2] + 4); _, rep, gid = np.unique(hk, return_index=True, return_inverse=True)
bvh = BVHTree.FromObject(ob, dg); P0 = V[u][vo[rep]]; N0 = N[rep]; cov = np.zeros(len(rep), bool)
for i in range(len(rep)):
    n = Vector(N0[i]); hit = bvh.ray_cast(Vector(P0[i]) + n * .004, n, .09)
    if hit[0] is not None: cov[i] = True
st_ = np.r_[0, np.cumsum(np.where(Fo[:, 3] < 0, 3, 4))[:-1]]; fi_ = np.repeat(np.arange(len(Fo)), np.where(Fo[:, 3] < 0, 3, 4)); cnt_g = np.bincount(gid).astype(np.float64)
def fill(a):
    a = a.astype(np.float64); g = np.stack([np.bincount(gid, a[:, i], len(rep)) / cnt_g for i in range(a.shape[1])], 1); ok = ~cov.copy()
    for _ in range(6):
        if ok.all(): break
        w = ok[gid].astype(np.float64); fs = np.add.reduceat(g[gid] * w[:, None], st_, 0); fw = np.add.reduceat(w, st_)
        has = fw[fi_] > 0; val = fs[fi_] / np.maximum(fw[fi_], 1e-9)[:, None]; acc = np.stack([np.bincount(gid, val[:, i] * has, len(rep)) for i in range(a.shape[1])], 1); n = np.bincount(gid, has, len(rep))
        new = (~ok) & (n > 0); g[new] = acc[new] / n[new][:, None]; ok |= new
    return g[gid].astype(np.float32)
WALL = np.isin(M[op].astype(str), ['PLASTER', 'BLOCKS', 'BRICK', 'RUBBLE', 'DRYSTONE']); gw = np.zeros(len(rep), bool); gw[gid[WALL[fi_]]] = True; cov &= gw
for k in bs: bs[k] = fill(bs[k])
log('covered corners filled', int(cov.sum()), 'of', len(rep))
for k in bs: bs[k] = smooth(bs[k], 1 if k != 'lamps' else 1)
log('smoothed', {k: (round(float(v.mean()), 3), round(float(np.percentile(v, 99)), 3)) for k, v in bs.items()})
sector = lambda c: np.where(np.hypot(c[:, 0], c[:, 1]) < 8.5, 0, 1 + np.clip(((np.arctan2(c[:, 1], c[:, 0]) + math.pi) / TAU * 6).astype(int), 0, 5))
size, stats = EX.write_static(os.path.join(OUT, 'piazza.glb'), V[u], Fo, UV[op], M[op], Tn[u], N, bs, sector); log('static glb', round(size / 1e6, 1), 'MB verts', stats, sum(stats.values()))
# transparent / emissive parts: constant light
tr = ~op
if tr.any():
    u2, Ft = sub(tr); n2 = face_normals(V[u2], Ft); vt, Tt, ft, mt = EX.corners(Ft); fid = np.repeat(np.arange(len(Ft)), np.where(Ft[:, 3] < 0, 3, 4)); Nt = EX.corner_normals_np(V[u2], Ft, n2, vt, fid); nct = len(vt); bt = dict(sky=np.full((nct, 3), .6), lobe=np.full((nct, 1), .3), bounce=np.full((nct, 3), .15), lamps=np.full((nct, 3), .2)); s2, st2 = EX.write_static(os.path.join(OUT, 'piazza_trans.glb'), V[u2], Ft, UV[tr], M[tr], Tn[u2], Nt, bt, lambda c: np.zeros(len(c), int)); log('trans glb', round(s2 / 1e6, 2), 'MB', st2)

# ---------------------------------------------------------------- planet terrain and sea
def wn_normals(o):
    m = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.keep_sharp = True; m.weight = 60; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(e.loops) * 3, np.float32); e.corner_normals.foreach_get('vector', a); return a.reshape(-1, 3)
Nt = wn_normals(tob); bt = {k: np.asarray(v, np.float32) for k, v in res['terrain'].items()}
oct8 = lambda c: (c[:, 0] > 0).astype(int) + 2 * (c[:, 1] > 0) + 4 * (c[:, 2] > 0)
sz, st3 = EX.write_static(os.path.join(OUT, 'planet.glb'), tV, tF, tUV, tM, tT, Nt, bt, oct8); log('planet glb', round(sz / 1e6, 1), 'MB', st3)
sV, sF, sUV, sM, sT = SG.arrays(); vs_, _, _, _ = EX.corners(sF); ncs = len(vs_); bconst = dict(sky=np.full((ncs, 3), .7), lobe=np.full((ncs, 1), .4), bounce=np.full((ncs, 3), .1), lamps=np.zeros((ncs, 3)))
sz, st4 = EX.write_static(os.path.join(OUT, 'sea.glb'), sV, sF, sUV, sM, sT, unit(sV[vs_]), bconst, oct8); log('sea glb', round(sz / 1e6, 1), 'MB', st4)

# ---------------------------------------------------------------- probes grid
def per_vertex(d): return {k: np.stack([np.bincount(pv, np.asarray(a, float)[:, i]) / np.bincount(pv) for i in range(a.shape[1])], 1) for k, a in d.items()}
pv = EX.corners(PF)[0]; pb = per_vertex(res['probes']); shp = (len(gx), len(gy), len(gz), 6)
for k in pb:
    a = pb[k].reshape(*shp, -1); ok = ~bad.reshape(shp[:3]); ok &= (a.sum((3, 4)) > 1e-4) if k == 'sky' else True
    for _ in range(12):
        if ok.all(): break
        acc = np.zeros_like(a); w = np.zeros(shp[:3])
        for ax in range(3):
            for s in (-1, 1):
                r = np.roll(a, s, ax); rk = np.roll(ok, s, ax).copy(); sl = [slice(None)] * 3; sl[ax] = 0 if s == 1 else -1; rk[tuple(sl)] = False; acc += r * rk[..., None, None]; w += rk
        new = (~ok) & (w > 0); a[new] = (acc / np.maximum(w, 1)[..., None, None])[new]; ok |= new
    pb[k] = a
E = EX.enc({k: v.reshape(-1, v.shape[-1]) for k, v in pb.items()}); open(os.path.join(OUT, 'probes.bin'), 'wb').write(np.concatenate([E['A'], E['B'], E['C']], 1).astype(np.uint8).tobytes())
def probe_sample(pl, up):
    """pl: local flat positions (n,3); average of the ambient cube weighted by the up vector."""
    fx = np.clip((pl[:, 0] - gx[0]) / 1.5, 0, len(gx) - 1.001); fy = np.clip((pl[:, 1] - gy[0]) / 1.5, 0, len(gy) - 1.001); fz = np.clip(np.interp(pl[:, 2], gz, np.arange(len(gz))), 0, len(gz) - 1.001); w6 = np.maximum(up @ ax6.T, 0) ** 2 * .6 + .4 / 6; w6 /= w6.sum(1, keepdims=True); out = {}
    for k, a in pb.items():
        v = 0
        for i in (0, 1):
            for j in (0, 1):
                for l in (0, 1): w = (fx % 1 if i else 1 - fx % 1) * (fy % 1 if j else 1 - fy % 1) * (fz % 1 if l else 1 - fz % 1); v = v + w[:, None] * (a[fx.astype(int) + i, fy.astype(int) + j, fz.astype(int) + l] * w6[..., None]).sum(1)
        out[k] = v
    return out
# roof tiles: nearest baked vertex of the roof sheets
from mathutils.kdtree import KDTree
rm = (M[op][fo] == 'ROOF'); rc = np.unique(To[rm].ravel()); rc = rc[(N[rc] * unit(V[u][vo[rc]])).sum(1) > .5]; kd = KDTree(len(rc)); rp = V[u][vo[rc]]
for i, p in enumerate(rp): kd.insert(p, i)
kd.balance()
kdt = KDTree(len(tV)); [kdt.insert(p, i) for i, p in enumerate(tV)]; kdt.balance(); vt_, _, _, _ = EX.corners(tF); tvb = {k: np.stack([np.bincount(vt_, np.asarray(a, float)[:, i], len(tV)) / np.maximum(np.bincount(vt_, minlength=len(tV)), 1) for i in range(np.asarray(a).shape[1])], 1) for k, a in bt.items()}
def light_fn(pos, up, name):
    if name.startswith('roof'): idx = np.array([rc[kd.find(p)[1]] for p in pos]); return {k: bs[k][idx] for k in bs}
    if name.startswith('far_'): idx = np.array([kdt.find(p)[1] for p in pos]); return {k: tvb[k][idx] * (.85 if k != 'lamps' else 1) for k in tvb}
    return probe_sample(sk.inst[name].flat[:, :3, 3], unit(sk.inst[name].flat[:, :3, 2]))
s1, s2, meta = EX.write_instances(os.path.join(OUT, 'piazza_inst.glb'), os.path.join(OUT, 'piazza_inst.bin'), sk.inst, light_fn); log('instances', round(s1 / 1e6, 2), round(s2 / 1e6, 2), 'MB', [(m['name'], m['count'], m['tris']) for m in meta])

# ---------------------------------------------------------------- colliders
g = EX.Glb(); n = 37; a = np.linspace(-36, 36, n); X, Y = np.meshgrid(a, a, indexing='ij'); P = bend(np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)], R); idx = np.arange(n * n).reshape(n, n); q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); g.mesh('col_stone_ground', EX.yup(P), EX.yup(unit(P)), None, np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], 'col')
cv, cf = ico(1.0, 6); ch = PL.height(cv, R); cp = cv * (R + ch)[:, None]; sdist = np.arccos(np.clip(cv[:, 2], -1, 1)) * R; keep = (sdist[cf] > 33).any(1) & (ch[cf] > PL.SEA - .45).any(1); g.mesh('col_grass_terrain', EX.yup(cp), EX.yup(cv), None, cf[keep], 'col')
sv = cv * (R + PL.SEA - .45); deep = (ch[cf] < PL.SEA - .2).any(1); g.mesh('col_water_sea', EX.yup(sv), EX.yup(cv), None, cf[deep], 'col')
for c in sk.col:
    p = bend(np.asarray(c['pts'], float), R); g.mesh(('hull_' if c['kind'] == 'hull' else 'col_') + c['name'], EX.yup(p), EX.yup(unit(p)), None, np.array([[0, 1, 2], [1, 2, 3]]) if c['kind'] == 'hull' else np.asarray(c['idx']), 'col')
log('colliders', g.save(os.path.join(OUT, 'colliders.glb')) // 1024, 'KB', len(sk.col))
json.dump(dict(R=R, sun=EX.yup(SUN).tolist(), probes=dict(origin=[float(gx[0]), float(gy[0])], step=1.5, nx=len(gx), ny=len(gy), z=gz.tolist()), instances=meta, lights=[dict(pos=EX.yup(np.array(l['pos'])).tolist(), color=list(l['color']), power=l['power'], kind=l.get('kind', '')) for l in lights], streams=[dict(s_, points=EX.yup(bend(np.asarray(s_['points'], float), R)).tolist()) for s_ in getattr(sk, 'streams', [])], anchors=[dict(kind=c['kind'], name=c.get('name'), pos=EX.yup(bend(c['m'][None, :3, 3], R)[0]).tolist()) for c in sk.anchors if c['kind'] in ('shop', 'door')], seats=[dict(name=c.get('name'), h=float(c.get('h', .45)), pos=EX.yup(bend_frame(c['m'], R)[:3, 3]).tolist(), forward=EX.yup(-bend_frame(c['m'], R)[:3, 1]).tolist()) for c in sk.anchors if c['kind'] == 'seat']), open(os.path.join(OUT, 'piazza.json'), 'w'))
if 'save' in args: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'scenes', 'piazza_bake.blend'), compress=True)
log('done')
