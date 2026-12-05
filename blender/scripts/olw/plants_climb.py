# -*- coding: utf-8 -*-
"""Wall climbers (routed around windows and doors) and the pergola vine.
Wall plane y=0, x in [0,width], z in [0,height], the plant protrudes towards -Y."""
import math, heapq
import numpy as np
from .core import Geo, TAU, T, unit, noise3, fbm, catmull, resample
from .plants_core import (Plant, UP, GOLD, rgb, lerp, smooth, sstep, rdir, frames, frame1, wood, wood_skeleton, relax_tree, pipe_radii, occlusion, leaf_tints, poisson, farthest)
from .plants_pots import stems, flower_tints, _trail, Yn

IVY = ['#36492f', '#5a7444', '#82965a', '#adb06a']
WIST = ['#4a6234', '#728a44', '#99a854', '#bcbc68']
BOUG = ['#3f5a34', '#6a8a46', '#94aa56', '#bcbc68']
JASM = ['#2c4127', '#466234', '#687f45', '#8f9a55']
VINE = ['#4c6634', '#7f984a', '#abb45c', '#cac26c']
ROSE = ['#34502e', '#56743e', '#7c9450', '#a4a862']

# kind -> parameters. bare = (z start, z full) of the foliage; tmax thickness; dens clusters per m2; root/tip radius; spread of the ropes
KIND = {
    'ivy': dict(leaf=('leaf_ivy', 'leaf_ivy_b'), mix=.62, pal=IVY, bare=(-.4, .0), tmax=.14, dens=54, sdens=6, fill=9, rr=.020, rt=.0028, rope=0.6, reach=99, hang=1.2, run=2.4, bark='#6f6252', bark2='#7d7454', s=1.0, dead=.012),
    'wisteria': dict(leaf=('leaf_wisteria', 'leaf_wisteria_b'), mix=.55, pal=WIST, bare=(1.0, 2.0), tmax=.24, dens=52, sdens=6, fill=9, rr=.050, rt=.0032, rope=0.52, reach=9, hang=1.6, run=1.0, bark='#7b7062', bark2='#857a5c', s=1.0, dead=.01),
    'bougainvillea': dict(leaf=('leaf_bougainvillea', 'leaf_bougainvillea'), mix=1., pal=BOUG, bare=(.8, 1.8), tmax=.26, dens=52, sdens=6, fill=9, rr=.040, rt=.0030, rope=0.58, reach=7.5, hang=2.0, run=1.0, bark='#75695a', bark2='#7f7a52', s=1.08, dead=.01),
    'jasmine': dict(leaf=('leaf_jasmine', 'leaf_jasmine'), mix=1., pal=JASM, bare=(.2, .9), tmax=.17, dens=82, sdens=5, fill=9, rr=.022, rt=.0026, rope=0.72, reach=4.6, hang=1.2, run=1.6, bark='#6a5c4a', bark2='#75684a', s=1.15, dead=.008),
    'vine': dict(leaf=('leaf_vine', 'leaf_vine_b'), mix=.6, pal=VINE, bare=(1.0, 1.9), tmax=.22, dens=30, sdens=3, fill=9, rr=.042, rt=.0032, rope=0.52, reach=7.5, hang=1.2, run=1.2, bark='#75644e', bark2='#857650', s=.98, dead=.03),
    'rose': dict(leaf=('leaf_rose', 'leaf_rose'), mix=1., pal=ROSE, bare=(.5, 1.3), tmax=.20, dens=58, sdens=5, fill=9, rr=.024, rt=.0030, rope=0.7, reach=4.2, hang=1.0, run=1.0, bark='#75684c', bark2='#7f8a52', s=1.30, dead=.012),
}
NB = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def _route(cost, free, src, res):
    """Multi-source Dijkstra on a 16-connected grid (nx,nz). Returns dist, pred (flat index, -1 = source/unreached)."""
    nx, nz = cost.shape; dist = np.full(nx * nz, np.inf); pred = np.full(nx * nz, -1); c = cost.ravel().tolist(); fr = free.ravel().tolist(); nb = [(a, b, math.hypot(a, b) * res) for a, b in NB]; h = []
    d = dist.tolist(); pr = pred.tolist()
    for i, k in src:
        j = i * nz + k; d[j] = 0.; heapq.heappush(h, (0., j))
    while h:
        dd, j = heapq.heappop(h)
        if dd > d[j]: continue
        i, k = divmod(j, nz); cj = c[j]
        for a, b, L in nb:
            i2 = i + a; k2 = k + b
            if 0 <= i2 < nx and 0 <= k2 < nz:
                j2 = i2 * nz + k2
                if not fr[j2]: continue
                if (a == 2 or a == -2 or b == 2 or b == -2) and not (fr[(i + (a > 0) - (a < 0)) * nz + k + (b > 0) - (b < 0)]): continue
                nd = dd + L * (cj + c[j2]) * .5
                if nd < d[j2]: d[j2] = nd; pr[j2] = j; heapq.heappush(h, (nd, j2))
    return np.array(d), np.array(pr)


def _inside(q, obstacles, mx, mtop=None, mbot=None):
    """True where points q (n,2)=(x,z) are inside an obstacle grown by mx (sides), mtop (above it), mbot (below it)."""
    mtop = mx if mtop is None else mtop; mbot = mx if mbot is None else mbot; r = np.zeros(len(q), bool)
    for x0, x1, z0, z1 in obstacles: r |= (q[:, 0] > x0 - mx) & (q[:, 0] < x1 + mx) & (q[:, 1] > z0 - mbot) & (q[:, 1] < z1 + mtop)
    return r


def _push_out(P, obstacles, m):
    """Move wall points (x,z of P) that fell inside an obstacle to its nearest vertical / top border."""
    for x0, x1, z0, z1 in obstacles:
        x0, x1, z0, z1 = x0 - m, x1 + m, z0 - m, z1 + m; i = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 2] > z0) & (P[:, 2] < z1)
        if not i.any(): continue
        q = P[i]; dx0, dx1, dz1 = q[:, 0] - x0, x1 - q[:, 0], z1 - q[:, 2]; w = np.argmin(np.stack([dx0, dx1, dz1]), 0); q[w == 0, 0] = x0; q[w == 1, 0] = x1; q[w == 2, 2] = z1; P[i] = q
    return P


def climber(width, height, seed=1, kind='ivy', obstacles=(), start_points=None, coverage=.35, density=1.0, margin=.09):
    """Plant growing on a wall (see module doc). kind: ivy | wisteria | bougainvillea | jasmine | vine | rose.
    obstacles: (x0,x1,z0,z1) windows / doors to avoid; start_points: list of x at the ground; coverage: fraction of the free wall covered by foliage;
    density: 1 = hero, .5 = far (fewer, larger clusters). Returns Plant."""
    K = KIND[kind]; rng = np.random.default_rng(seed * 401 + sum(map(ord, kind))); p = Plant(); obstacles = [tuple(map(float, o)) for o in obstacles]; start_points = [width * rng.uniform(.12, .3)] if start_points is None or len(start_points) == 0 else list(start_points); woody = K['rr'] >= .03
    res = .10 if width * height < 70 else .14; nx, nz = int(width / res) + 1, int(height / res) + 1; X, Zz = np.meshgrid(np.arange(nx) * res, np.arange(nz) * res, indexing='ij'); Q = np.stack([X.ravel(), Zz.ravel()], 1); free = (~_inside(Q, obstacles, margin)).reshape(nx, nz)
    def nz2(q, wl, s): return noise3(np.c_[q[:, 0] / wl, np.full(len(q), seed * 3.7 + s), q[:, 1] / wl], seed + s)
    n1 = (nz2(Q, .55, 1) * .6 + nz2(Q, .23, 2) * .4).reshape(nx, nz); near = (_inside(Q, obstacles, margin + .22).reshape(nx, nz)) & free; cost = 1 + 1.7 * np.clip(n1 + .35, 0, 2) ** 2 + (0 if not near.any() else -.12 * near)
    edge = np.minimum(X, width - X); cost += 1.2 * np.clip(.12 - edge, 0, 1) / .12
    if woody: cost += .0 * Zz
    src = []
    for x in start_points:
        i = int(round(np.clip(x, 0, width) / res)); k = 0
        if not free[i, 0]: c = np.where(free[:, 0])[0]; i = int(c[np.argmin(np.abs(c - i))]) if len(c) else i; free[i, 0] = True
        src.append((i, k))
    if woody:                                                              # trunks rise before they spread: dear horizontal moves near the ground
        for i, k in src: w = np.clip(np.abs(X - i * res) - .18, 0, 2) * np.clip(1 - Zz / K['bare'][1], 0, 1); cost += 2.6 * np.minimum.reduce([np.clip(np.abs(X - a * res) - .18, 0, 2) for a, _ in src]) * np.clip(1 - Zz / K['bare'][1], 0, 1); break
    dist, pred = _route(cost, free, src, res); ok = np.isfinite(dist) & free.ravel(); Dm = np.percentile(dist[ok], 95) + 1e-6
    # ropes: main stems towards far, well spread goals
    z = Q[:, 1]; reach = K['reach'] * (.8 + .4 * min(1., coverage / .3)); ok_r = ok & (dist < reach); cand = np.where(ok_r & (z > min(.30 * height, K['bare'][1])) & (edge.ravel() > .15))[0]; cand = cand if len(cand) > 3 else np.where(ok)[0]; ng = int(np.clip(2 + width * height * .16 * (.5 + coverage), 3, 16)); goals = cand[farthest(rng, Q[cand] * [1, .8], ng)]
    def trace(j, acc):
        while j >= 0: acc.append(j); j = pred[j]
        return acc
    main = sorted({j for g in goals for j in trace(g, [])}); mq = Q[main]; mq = mq[mq[:, 1] > K['bare'][0]]; mq = mq if len(mq) else Q[main]; dm = np.full(len(Q), np.inf)
    for s in range(0, len(Q), 600): dm[s:s + 600] = np.sqrt(((Q[s:s + 600, None] - mq[None]) ** 2).sum(2)).min(1)
    # growth field -> covered region
    b0, b1 = K['bare']; g = 1.05 * np.exp(-(dm / K['rope']) ** 2) + .42 * nz2(Q, .85, 5) + .22 * nz2(Q, .33, 6) - .22 * np.where(np.isfinite(dist), dist, 0) / Dm + .55 * (sstep(b0, b1, z) - 1) - .5 * np.clip(.16 - edge.ravel(), 0, 1) / .16 - .35 * sstep(height - .5, height, z); g[~ok] = -9
    lf = ok_r & ~_inside(Q, obstacles, margin + .04, margin - .06, margin + .02); g[~lf] = -9; n_cov = int(min(np.clip(coverage, .02, .95) * ok.sum(), .8 * lf.sum())); thr = np.sort(g[lf])[::-1][min(n_cov, lf.sum() - 1)]; reg = (g > thr) & lf; ri = np.where(reg)[0]; g95 = np.percentile(g[ri], 92); dep = np.zeros(len(Q)); dep[ri] = smooth((g[ri] - thr) / max(g95 - thr, 1e-6))
    nb_out = 1 - sum(np.roll(np.roll(reg.reshape(nx, nz), a, 0), b, 1) for a in (-2, 0, 2) for b in (-2, 0, 2)).ravel() / 9.; th = np.zeros(len(Q)); th[ri] = .035 + (K['tmax'] - .035) * np.clip((.25 + .75 * dep[ri]) * (.72 + .55 * nz2(Q[ri], .38, 8)), .05, 1.15) * np.clip(1.15 - nb_out[ri] * 1.1, .25, 1)
    # fine skeleton: every target is linked to the roots through the routing tree
    tg = ri[rng.permutation(len(ri))]; tg = tg[poisson(rng, Q[tg], .20 if K['dens'] > 40 else .26)]; used = set(main)
    for t in tg: trace(t, (path := [])); used.update(path)
    used = np.array(sorted(used, key=lambda j: dist[j])); idx = {j: i for i, j in enumerate(used)}; par = np.array([idx.get(pred[j], -1) if pred[j] >= 0 else -1 for j in used]); P = np.c_[Q[used, 0], np.zeros(len(used)), Q[used, 1]]
    d3 = np.stack([nz2(Q[used], .30, 11), nz2(Q[used], .30, 12)], 1); lowz = np.clip(P[:, 2] / .3, 0, 1)[:, None]; P[:, [0, 2]] += d3 * .075 * lowz; P[:, 2] = np.maximum(P[:, 2], -.02 + 0 * P[:, 2]); P = _push_out(P, obstacles, margin * .7); rad = np.full(len(used), K['rt']); roots = np.where(par < 0)[0]
    acc = np.ones(len(used)); ch = np.bincount(par[par >= 0], minlength=len(used)); acc[ch > 0] = 0
    for i in range(len(used) - 1, -1, -1):
        if par[i] >= 0: acc[par[i]] += acc[i]
    e = math.log(max(acc[roots].max(), 3)) / math.log(K['rr'] / K['rt']); rad = K['rt'] * acc ** (1 / e); P[:, 1] = -(rad * .75 + .006) - .25 * th[used] * (rad < .006) * rng.random(len(used)); P = relax_tree(P, par, rad, 3); P[roots, 2] = -.06
    wood_skeleton(p.static, P, par, rad, 'BARK', rgb(K['bark']), seed, gnarl=.22 if woody else .12, sides=(3, 12), rmax=K['rr'], tint2=rgb(K['bark2']), flare=.7, flare_h=.10, smoothit=0, wl=.13, dec=.012, lobes=3 if woody else 0, lobe_amp=.12, twist=6., knots=.8 if woody else 0.)
    if woody: _twins(p, rng, P, par, rad, K, seed)
    _foliage(p, rng, K, kind, Q, ri, th, dep, nb_out, res, density, obstacles, margin, g, thr)
    _stem_leaves(p, rng, K, P, par, rad, density, obstacles, height, reg[used])
    _filler(p, rng, K, Q, ri, th, dep, res, nx, nz, reg, seed)
    _shoots(p, rng, K, kind, Q, reg, ri, th, nx, nz, res, density, obstacles, margin, free, seed)
    return p


def _twins(p, rng, P, par, rad, K, seed):
    """Companion strands that twist around the thick stems (old wisteria / vine look)."""
    from .plants_core import chains
    for ci, c in enumerate(chains(par, rad)):
        c = c[rad[c] > K['rr'] * .34]
        if len(c) < 8: continue
        q = resample(P[c], step=.06); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; r = np.interp(s, np.linspace(0, s[-1], len(c)), rad[c])
        for t in range(2 if ci == 0 else 1):
            ph = rng.uniform(0, TAU); w = rng.uniform(7, 10); rr = r * rng.uniform(.42, .60); tg = unit(np.gradient(q, axis=0)); a = unit(np.cross(tg, Yn)); b = np.cross(tg, a); L = int(len(q) * rng.uniform(.6, 1.)); off = (r * .85 + rr * .55)[:, None]; pts = q + (a * np.cos(ph + w * s)[:, None] + b * np.sin(ph + w * s)[:, None]) * off; pts[:, 1] = np.minimum(pts[:, 1], -rr * .4)
            if L > 5: p.static.merge(wood(pts[:L], (rr * np.linspace(1, .55, len(q)))[:L], 'BARK', rgb(K['bark']), seed + 31 * ci + t, 7, .2, .12, tint2=rgb(K['bark2'])))


def _stem_leaves(p, rng, K, P, par, rad, density, obst, height, inreg):
    """Leaves along the stems that cross the wall outside the masses (no bare wires)."""
    i = np.where((par >= 0) & (rad < K['rr'] * .45) & (P[:, 2] > K['bare'][0] + .15) & ~inreg)[0]
    if not len(i): return
    a, b = P[par[i]], P[i]; L = np.linalg.norm(b - a, axis=1); k = rng.poisson(L * K['sdens'] * (.4 + .6 * density) * np.clip((P[i, 2] - K['bare'][0]) / .6, .15, 1)); j = np.repeat(np.arange(len(i)), k)
    if not len(j): return
    t = rng.random(len(j)); O = lerp(a[j], b[j], t[:, None]); ok = ~_inside(O[:, [0, 2]], obst, .02); O, j = O[ok], j[ok]; n = len(O); tg = unit(b[j] - a[j]); sd = np.where(rng.random(n) < .5, 1., -1.)[:, None]; D = unit(tg * .55 + np.cross(tg, Yn) * sd * .75 + Yn * .35 + rng.normal(0, .2, (n, 3)) - UP * .15); O[:, 1] = np.minimum(O[:, 1], -.01)
    p.put(K['leaf'][1], frames(O, D, Yn + UP * .4 + rng.normal(0, .2, (n, 3)), rng.uniform(.7, 1., n) * K['s'] / max(density, .25) ** .3), leaf_tints(rng, rng.uniform(.30, .75, n), K['pal'], dead=K['dead']))


def _filler(p, rng, K, Q, ri, th, dep, res, nx, nz, reg, seed):
    """Dark recessed mound under the thickest masses (hides the wall behind them so they read deep; 2 tris a cell).
    Its rim is pulled inwards and down to the wall, with noise, so it never shows a staircase outline."""
    R = reg.reshape(nx, nz).copy(); D = dep.reshape(nx, nz); core = R & (D > K['fill'])
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)): core &= np.roll(np.roll(R, a, 0), b, 1)
    ci = np.argwhere(core)
    if len(ci) < 3: return
    vid = -np.ones((nx + 1, nz + 1), int); corners = np.unique(np.r_[ci, ci + [1, 0], ci + [0, 1], ci + [1, 1]], axis=0); vid[corners[:, 0], corners[:, 1]] = np.arange(len(corners))
    C = np.zeros((nx + 1, nz + 1)); C[:-1, :-1] += core; C[1:, :-1] += core; C[:-1, 1:] += core; C[1:, 1:] += core; inner = C[corners[:, 0], corners[:, 1]] == 4
    x = (corners[:, 0] - .5) * res; z = (corners[:, 1] - .5) * res; nn = noise3(np.c_[x / .17, np.full(len(x), seed * .9), z / .17], seed + 41); n2 = noise3(np.c_[x / .17, np.full(len(x), 3.3), z / .17], seed + 42)
    cx = np.zeros((nx + 1, nz + 1)); cz = np.zeros((nx + 1, nz + 1)); ii = ci.astype(float)
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): np.add.at(cx, (ci[:, 0] + a, ci[:, 1] + b), ii[:, 0] * res); np.add.at(cz, (ci[:, 0] + a, ci[:, 1] + b), ii[:, 1] * res)
    k = np.maximum(C[corners[:, 0], corners[:, 1]], 1); mx, mz = cx[corners[:, 0], corners[:, 1]] / k, cz[corners[:, 0], corners[:, 1]] / k; pull = np.where(inner, 0., .55 + .25 * nn)
    X = lerp(x, mx, pull) + nn * .03; Z = lerp(z, mz, pull) + n2 * .03; T_ = th.reshape(nx, nz); tt = T_[np.clip(corners[:, 0], 0, nx - 1), np.clip(corners[:, 1], 0, nz - 1)]
    V = np.c_[X, np.where(inner, -.010 - tt * (.24 + .12 * nn), -.006), Z]; F = np.stack([vid[ci[:, 0], ci[:, 1]], vid[ci[:, 0], ci[:, 1] + 1], vid[ci[:, 0] + 1, ci[:, 1] + 1], vid[ci[:, 0] + 1, ci[:, 1]]], 1)
    c = lerp(rgb(K['pal'][0]) * .62, rgb(K['pal'][0]) * .92, np.clip(nn * .5 + .5, 0, 1)[:, None]); p.static.add(V, F, 'LEAF', np.c_[c, np.full(len(V), .03)])


def _foliage(p, rng, K, kind, Q, ri, th, dep, nb_out, res, density, obst, margin, g, thr):
    area = len(ri) * res * res; n = max(4, int(area * K['dens'] * density)); w = .45 + .9 * dep[ri] + .25 * nb_out[ri]; pick = rng.choice(ri, n, p=w / w.sum()); q = Q[pick] + rng.uniform(-.5, .5, (n, 2)) * res; t = th[pick]; u = np.where(rng.random(n) < .66, rng.uniform(.55, 1., n), rng.uniform(.08, .5, n)); lat = rng.normal(0, 1, n); edge = nb_out[pick]; sz = K['s'] / max(density, .25) ** .42
    O = np.stack([q[:, 0], -.012 - t * u * .62, q[:, 1]], 1); outw = .30 + 1.0 * u * np.clip(t / K['tmax'], .2, 1)
    if kind in ('ivy', 'jasmine'): D = np.stack([lat * .75, -outw * .42, rng.normal(-.05, .62, n)], 1); U = np.stack([lat * .12, np.full(n, -1.), np.full(n, .35)], 1)
    elif kind == 'wisteria': D = np.stack([lat * .6, -outw * .75, rng.normal(-.30, .40, n)], 1); U = np.stack([lat * .15, np.full(n, -.8), np.full(n, .75)], 1)
    elif kind == 'vine': D = np.stack([lat * .8, -outw * .40, rng.normal(-.1, .55, n)], 1); U = np.stack([lat * .15, np.full(n, -1.), np.full(n, .55)], 1)
    else: D = np.stack([lat * .62, -outw * .85, rng.normal(.08, .50, n)], 1); U = np.stack([lat * .15, np.full(n, -.6), np.full(n, .85)], 1)
    D = unit(D); s = rng.uniform(.80, 1.16, n) * sz * np.where(u < .5, .95, 1.) * np.clip(1.05 - .3 * edge, .6, 1.1) * (1 + .18 * dep[pick]); O = O - D * (.06 * s)[:, None]; O[:, 1] = np.minimum(O[:, 1], -.006)
    N = np.tile(Yn, (n, 1)); occ = occlusion(O, .12, N + UP * .5, up=.35); lum = .16 + .36 * (1 - occ) + .26 * u + .16 * edge + .10 * noise3(np.c_[q[:, 0] * 1.8, 0 * lat, q[:, 1] * 1.8], 5); tn = leaf_tints(rng, lum, K['pal'], dv=.07, dead=K['dead']); m = rng.random(n) < K['mix']; M = frames(O, D, U + rng.normal(0, .22, (n, 3)), s); p.put(K['leaf'][0], M[m], tn[m])
    if (~m).any(): p.put(K['leaf'][1], M[~m], tn[~m])
    # flowers
    top = lambda c: -.012 - th[c] * rng.uniform(.85, 1.12, len(c)) - .02
    if kind == 'wisteria':
        k = max(3, int(area * 4.5 * (.5 + .5 * density))); c = rng.choice(ri, min(k * 4, len(ri)), replace=False, p=(.2 + dep[ri]) / (.2 + dep[ri]).sum()); c = c[poisson(rng, Q[c], .26)][:k]; cl = np.repeat(c, rng.integers(2, 6, len(c))); m = len(cl); O = np.stack([Q[cl, 0] + rng.normal(0, .085, m), -.04 - th[cl] * rng.uniform(.7, 1.1, m) - .03, Q[cl, 1] + rng.normal(.02, .06, m)], 1); D = unit(np.stack([rng.normal(0, .06, m), rng.normal(-.08, .06, m), np.full(m, -1.)], 1)); ok = ~_inside(np.c_[O[:, 0], O[:, 2] - .12], obst, -.02); O, D = O[ok], D[ok]; m = len(O); b = rng.random(m) < .6; sc = rng.uniform(.80, 1.2, m); tn = np.clip(rng.uniform(.93, 1.05, (m, 1)) + rng.normal(0, .025, (m, 3)), 0, 1)
        for nm, ww in (('wisteria_raceme', b), ('wisteria_raceme_s', ~b)): p.put(nm, frames(O[ww], D[ww], rdir(rng, ww.sum()), sc[ww]), tn[ww])
    elif kind == 'bougainvillea':
        f = noise3(np.c_[Q[ri, 0] / .55, np.full(len(ri), 7.7), Q[ri, 1] / .55], 21) + .4 * noise3(np.c_[Q[ri, 0] / .2, np.full(len(ri), 1.7), Q[ri, 1] / .2], 22) + .5 * dep[ri] + .25 * nb_out[ri]; hot = ri[f > np.percentile(f, 44)]; m = int(len(hot) * res * res * 58 * density) + 6; cl = rng.choice(hot, m); O = np.stack([Q[cl, 0] + rng.uniform(-.06, .06, m), top(cl) + .035, Q[cl, 1] + rng.uniform(-.06, .06, m)], 1); D = unit(np.stack([rng.normal(0, .5, m), np.full(m, -1.), rng.normal(.15, .45, m)], 1)); v = noise3(O * 2.2, 33) * .5 + .5; col = lerp(rgb('#b02a78'), rgb('#d85aa2'), np.clip(v + rng.normal(0, .15, m), 0, 1)[:, None]); lo = th[cl] < .06; p.put('bract_bougainvillea', frames(O, D, rdir(rng, m), rng.uniform(.85, 1.15, m) * np.where(lo, .85, 1.) / max(density, .25) ** .35), np.clip(col * 1.12 + rng.normal(0, .02, (m, 3)), 0, 1))
    elif kind == 'jasmine':
        f = noise3(np.c_[Q[ri, 0] / .4, np.full(len(ri), 3.3), Q[ri, 1] / .4], 23); hot = ri[f > np.percentile(f, 40)]; m = int(len(hot) * res * res * 64 * density) + 4; cl = rng.choice(hot, m); O = np.stack([Q[cl, 0] + rng.uniform(-.06, .06, m), top(cl) + .02, Q[cl, 1] + rng.uniform(-.06, .06, m)], 1); D = unit(np.stack([rng.normal(0, .45, m), np.full(m, -1.), rng.normal(.2, .4, m)], 1)); p.put('flower_jasmine', frames(O, D, rdir(rng, m), rng.uniform(.9, 1.2, m)), np.clip(rng.uniform(.94, 1., (m, 1)) * np.ones(3), 0, 1))
    elif kind == 'rose':
        k = max(4, int(area * 7.5 * density)); c = rng.choice(ri, min(k * 4, len(ri)), replace=False); c = c[poisson(rng, Q[c], .18)][:k]; cl = np.repeat(c, rng.integers(1, 5, len(c))); m = len(cl); O = np.stack([Q[cl, 0] + rng.normal(0, .07, m), top(cl) - .035, Q[cl, 1] + rng.normal(0, .07, m)], 1); D = unit(np.stack([rng.normal(0, .40, m), np.full(m, -1.), rng.normal(.45, .30, m)], 1)); A = O.copy(); A[:, 1] = -.03 - .3 * th[cl]; A[:, 2] -= .05; stems(p, A, O, .0022, rgb('#8a9458'), rng); big = rng.random(m) < .70; v = np.clip(noise3(O * 1.4, 35) * .9 + .5 + rng.normal(0, .12, m), 0, 1)[:, None]; col = np.clip(lerp(rgb('#e58f98'), rgb('#f1ddc6'), v) * 1.03 + rng.normal(0, .015, (m, 3)), 0, 1); p.put('flower_rose', frames(O[big], D[big], rdir(rng, big.sum()), rng.uniform(.95, 1.30, big.sum())), col[big]); p.put('bud_rose', frames(O[~big], unit(D[~big] + UP * .6), rdir(rng, (~big).sum()), rng.uniform(.9, 1.2, (~big).sum())), col[~big] * .97)
    elif kind == 'vine':
        m = max(1, int(area * 1.0)); cl = rng.choice(ri, m); O = np.stack([Q[cl, 0], -.03 - th[cl] * .75, Q[cl, 1]], 1); p.put('grape_bunch', frames(O, unit(np.stack([rng.normal(0, .06, m), np.full(m, -.10), np.full(m, -1.)], 1)), rdir(rng, m), rng.uniform(.85, 1.15, m)), (1, 1, 1)); m = int(area * 3); cl = rng.choice(ri, m); O = np.stack([Q[cl, 0], -.02 - th[cl] * .8, Q[cl, 1]], 1); p.put('tendril', frames(O, unit(rng.normal(0, 1, (m, 3)) + Yn), rdir(rng, m), rng.uniform(.8, 1.4, m)), rgb('#a4ae5a'))


def _shoots(p, rng, K, kind, Q, reg, ri, th, nx, nz, res, density, obst, margin, free, seed):
    """Loose ends: hanging strands under the masses, runners creeping out of their borders."""
    R = reg.reshape(nx, nz); below = R & ~np.roll(R, 2, 1); below[:, :int(.5 / res)] = False; bc = np.where(below.ravel())[0]; pal = K['pal']; leafs = K['leaf'][1]
    if len(bc):
        m = int(len(bc) * res * K['hang'] * (.4 + .6 * density)); c = rng.choice(bc, min(m, len(bc)), replace=False)
        for j, i in enumerate(c):
            L = rng.uniform(.14, .48) * (1 if kind != 'ivy' else .8); x, z = Q[i]
            if _inside(np.array([[x, z - L * .6], [x, z - L], [x, z - L * .25]]), obst, .02).any(): L = .12
            if z - L < .15: continue
            o = np.array([x, -.02 - th[i] * .55, z]); s = np.array([x + rng.normal(0, .03), -.04 - th[i] * .95, z - .05]); e = np.array([x + rng.normal(0, .06), -.03 - th[i] * .7, z - L]); pts = resample(catmull(np.array([o, s, lerp(s, e, .55) + [rng.normal(0, .02), -.01, 0], e]), 4), n=7); p.static.merge(wood(pts, np.linspace(.0030, .0012, 7), 'LEAF', rgb(K['bark2']) * 1.0, seed + j, 3, mask=.06)); n = 2 + int(L / .13); u = np.linspace(.25, 1., n); q = np.stack([np.interp(u, np.linspace(0, 1, 7), pts[:, k]) for k in range(3)], 1); D = unit(np.stack([rng.normal(0, .5, n), rng.uniform(-.7, -.2, n), rng.uniform(-.9, -.2, n)], 1)); p.put(leafs, frames(q, D, Yn + UP * .4 + rng.normal(0, .15, (n, 3)), rng.uniform(.55, .85, n) * K['s']), leaf_tints(rng, .42 + .36 * u, pal, dead=.02))
            if kind == 'bougainvillea' and rng.random() < .8: p.put('bract_bougainvillea', frames(q[-2:], unit(Yn + rng.normal(0, .4, (2, 3)) - UP * .2), rdir(rng, 2), rng.uniform(.75, 1., 2)), flower_tints(rng, 2, '#c8418f'))
            if kind == 'wisteria' and rng.random() < .45: p.put('wisteria_raceme_s', frames(q[-1:], np.array([[0, -.08, -1.]]), rdir(rng, 1), rng.uniform(.8, 1.1, 1)), (1, 1, 1))
            if kind == 'rose' and rng.random() < .5: p.put('flower_rose', frames(q[-1:], unit(Yn + UP * .2)[None], rdir(rng, 1), .7), flower_tints(rng, 1, '#e9aeb0'))
    border = np.where((R & ~(np.roll(R, 1, 0) & np.roll(R, -1, 0) & np.roll(R, -1, 1))).ravel())[0]
    if len(border):
        m = int(len(border) * res * K['run'] * .55 * (.4 + .6 * density)); c = rng.choice(border, min(m, len(border)), replace=False)
        for j, i in enumerate(c):
            x, z = Q[i]; cx = R[max(0, i // nz - 3):i // nz + 4, max(0, i % nz - 3):i % nz + 4]; a = np.argwhere(~cx); d = (a.mean(0) - np.array(cx.shape) / 2 + .5) if len(a) else np.array([0, 1.]); d = unit(np.array([d[0], 0, d[1]]) + np.array([rng.normal(0, .4), 0, .45 + rng.normal(0, .3)])); q = np.array([x, -.018, z]); pts = [q]; n = rng.integers(4, 8)
            for s in range(n):
                d = unit(d + np.array([rng.normal(0, .32), 0, rng.normal(.06, .25)])); q = q + d * .085
                if _inside(q[None][:, [0, 2]], obst, .03).any() or q[0] < .03 or q[2] < .05 or q[0] > (nx - 1) * res - .03 or q[2] > (nz - 1) * res: break
                pts.append(q + [0, rng.uniform(-.012, 0), 0])
            if len(pts) < 3: continue
            pts = np.array(pts); p.static.merge(wood(pts, np.linspace(.0026, .0010, len(pts)), 'LEAF', rgb(K['bark2']), seed + 500 + j, 3, mask=.02)); k = np.arange(1, len(pts)); u = k / len(pts); sd = np.where(k % 2 == 0, 1., -1.)[:, None]; t = unit(np.gradient(pts, axis=0))[k]; D = unit(t * .6 + np.cross(t, Yn) * sd * .7 + Yn * .25); p.put(leafs, frames(pts[k], D, Yn + UP * .3, lerp(.70, .42, u) * K['s'] * rng.uniform(.85, 1.1, len(k))), leaf_tints(rng, .50 + .34 * u, pal))


# ---------------------------------------------------------------- PERGOLA
def pergola_vine(w=4., d=3., h=2.5, seed=1, density=1.0, posts=None):
    """Grape vine on the top of a pergola: plane z=h, x in [-w/2,w/2], y in [-d/2,d/2]; leaves droop at the edges, two twisted trunks
    rise at two posts (default the front ones at y=-d/2), a few grape bunches and tendrils."""
    rng = np.random.default_rng(seed * 419 + 23); p = Plant(); pal = VINE; posts = [(-w / 2 + .06, -d / 2 + .06), (w / 2 - .06, -d / 2 + .06)] if posts is None else list(posts); bark, bark2 = rgb('#75644e'), rgb('#857650')
    nzf = lambda q, wl, s: noise3(np.c_[q[:, 0] / wl, q[:, 1] / wl, np.full(len(q), seed * 2.3 + s)], seed + s)
    for j, (px, py) in enumerate(posts):                                                    # trunks
        a0 = rng.uniform(0, TAU); n = 15; z = np.linspace(-.05, h + .05, n); tw = rng.choice([-1, 1]) * rng.uniform(1.6, 2.2); off = np.interp(z, [0, .3, h], [.17, .13, .10]); cx, cy = px, py; main = np.stack([cx + np.cos(a0 + tw * z) * off, cy + np.sin(a0 + tw * z) * off, z], 1)
        for s, (dr, ph, sc) in enumerate(((0, 0, 1.), (.0, 2.2, .62), (0, 4.1, .45))):
            oo = np.interp(z, [0, h], [.045, .03]) * (s > 0); pts = main + np.stack([np.cos(ph + z * 6.5) * oo, np.sin(ph + z * 6.5) * oo, 0 * z], 1); k = n if s < 2 else int(n * .75); p.static.merge(wood(pts[:k], np.linspace(.050, .030, n)[:k] * sc, 'BARK', bark, seed + j * 10 + s, 12 - 2 * s, .25, .16, flare=.6 if s == 0 else .3, flare_h=.10, lobes=3, lobe_amp=.12, twist=5., tint2=bark2, knots=((.45, 1., .35), (.75, 4., .3)) if s == 0 else ()))
        top = main[-1]; c = np.array([0, 0, h + .05])
        for b in range(5):                                                                    # arms over the roof
            tgt = np.array([rng.uniform(-w / 2, w / 2) * .95, rng.uniform(-d / 2, d / 2) * .95, h + .06]) if b else np.array([-px * .9, py * .4, h + .06]); m1 = lerp(top, tgt, .35) + [rng.normal(0, .15), rng.normal(0, .15), .05]; m2 = lerp(top, tgt, .7) + [rng.normal(0, .2), rng.normal(0, .2), .02]; pts = resample(catmull(np.array([top - UP * .12, top, m1, m2, tgt]), 5), n=13); pts[2:, 2] = h + .035 + .03 * np.sin(np.arange(11) * 1.1 + b); p.static.merge(wood(pts, np.linspace(.026, .008, 13), 'BARK', bark, seed + j * 50 + b, 7, .18, .12, tint2=bark2))
        for s in range(int(7 * density)):                                                     # leaves climbing on the posts
            u = rng.uniform(.28, .98); q = np.array([np.interp(u, np.linspace(0, 1, n), main[:, k]) for k in range(3)]); dd = unit(np.array([rng.normal(), rng.normal(), rng.uniform(-.3, .4)])); p.put('leaf_vine_b', frames(q[None] + dd * .03, dd, UP + dd * .6, rng.uniform(.6, .9, 1)), leaf_tints(rng, rng.uniform(.35, .7, 1), pal, dead=.03))
    n = int(w * d * 50 * density); x = rng.uniform(-w / 2 - .06, w / 2 + .06, n); y = rng.uniform(-d / 2 - .06, d / 2 + .06, n); q = np.stack([x, y], 1); f = nzf(q, .9, 1) + .4 * nzf(q, .35, 2); keep = f > -.48; q, f = q[keep], f[keep]; n = len(q); hh = .04 + .24 * np.clip(.5 + .6 * f, .05, 1.2); u = np.where(rng.random(n) < .62, rng.uniform(.6, 1, n), rng.uniform(0, .5, n)); O = np.c_[q, h + .03 + hh * u]; out = np.c_[q / [w / 2, d / 2], np.zeros(n)]; ed = np.maximum(np.abs(q[:, 0]) - w / 2 + .30, np.abs(q[:, 1]) - d / 2 + .30); ed = np.clip(ed / .30, 0, 1); side = np.where((np.abs(q[:, 0]) - w / 2 > np.abs(q[:, 1]) - d / 2)[:, None], np.c_[np.sign(q[:, 0]), 0 * x[:n], 0 * x[:n]], np.c_[0 * x[:n], np.sign(q[:, 1]), 0 * x[:n]])
    D = unit(np.c_[rng.normal(0, 1, (n, 2)), rng.normal(.10, .30, n)] * (1 - .6 * ed)[:, None] + side * (ed * 1.1)[:, None] - UP * (ed * .35)[:, None]); U = unit(UP + side * (ed * .55)[:, None] + rng.normal(0, .22, (n, 3))); occ = occlusion(O, .20, np.tile(UP, (n, 1))); lum = .16 + .40 * (1 - occ) + .24 * u + .14 * f; s = rng.uniform(.82, 1.15, n) / max(density, .25) ** .42; tn = leaf_tints(rng, lum, pal, dead=.025); m = rng.random(n) < .40; M = frames(O - D * .08, D, U, s); p.put('leaf_vine', M[m], tn[m]); p.put('leaf_vine_b', M[~m], tn[~m])
    # drooping edges
    per = 2 * (w + d); n = int(per * 12 * (.4 + .6 * density))
    for j in range(n):
        t = (j + rng.random()) / n * per; (x, y, nx_, ny_) = ((-w / 2 + t, -d / 2, 0, -1) if t < w else (w / 2, -d / 2 + t - w, 1, 0) if t < w + d else (w / 2 - (t - w - d), d / 2, 0, 1) if t < 2 * w + d else (-w / 2, d / 2 - (t - 2 * w - d), -1, 0)); o = np.array([nx_, ny_, 0.]); e = .5 + .5 * noise3(np.array([[x * 1.3, y * 1.3, seed]]), seed + 7)[0]; L = (.12 + .62 * rng.random() ** 1.5) * (.35 + .9 * e) * (1.25 if y < -d / 2 + .01 else 1.); side_ = np.array([-ny_, nx_, 0.]); st = np.array([x, y, h + .08]) - o * .12; pts = np.array([st, st + o * .20 + UP * .03, st + o * rng.uniform(.22, .32) - UP * L * .45 + side_ * rng.normal(0, .05), st + o * rng.uniform(.2, .3) - UP * L + side_ * rng.normal(0, .09)]); pts = resample(catmull(pts, 4), n=7); p.static.merge(wood(pts, np.linspace(.0045, .0016, 7), 'LEAF', rgb('#8a7c4e'), seed + j, 3, mask=.05)); k = 2 + int(L / .16); uu = np.linspace(.35, 1., k); qq = np.stack([np.interp(uu, np.linspace(0, 1, 7), pts[:, c]) for c in range(3)], 1); sd = np.where(np.arange(k) % 2 == 0, 1., -1.)[:, None]; D = unit(o * rng.uniform(.4, .9, (k, 1)) + side_ * sd * .6 - UP * rng.uniform(.1, .7, (k, 1))); p.put('leaf_vine_b', frames(qq, D, o * .9 + UP * .7 + rng.normal(0, .2, (k, 3)), rng.uniform(.75, 1.05, k)), leaf_tints(rng, .46 + .30 * uu + rng.normal(0, .06, k), pal, dead=.03))
        if rng.random() < .25: p.put('tendril', frames(qq[-1:], unit(o + rng.normal(0, .6, 3))[None], rdir(rng, 1), rng.uniform(.9, 1.4, 1)), rgb('#a4ae5a'))
    m = int(w * d * 1.6 * density) + 2; st = np.c_[rng.uniform(-w / 2, w / 2, m), rng.uniform(-d / 2, d / 2, m), np.full(m, h + .10)]
    for j in range(m):
        dd = unit(UP + rng.normal(0, .35, 3)); L = rng.uniform(.18, .42); pts = np.array([st[j], st[j] + dd * L * .5 + rng.normal(0, .03, 3), st[j] + dd * L]); p.static.merge(wood(pts, np.array([.004, .003, .0015]), 'LEAF', rgb('#8a8a4e'), seed + 900 + j, 3, mask=.1)); u = np.array([.45, .8, 1.]); q = np.stack([np.interp(u, [0, .5, 1], pts[:, c]) for c in range(3)], 1); D = unit(rdir(rng, 3) + UP * .3); p.put('leaf_vine_b', frames(q, D, UP + rng.normal(0, .3, (3, 3)), rng.uniform(.55, .8, 3)), leaf_tints(rng, np.array([.6, .75, .9]), pal))
        if rng.random() < .5: p.put('tendril', frames(pts[-1:], dd[None], rdir(rng, 1), 1.2), rgb('#a4ae5a'))
    m = int(w * d * .85 * (.5 + .5 * density)) + 2; b = np.c_[rng.uniform(-w / 2 + .15, w / 2 - .15, m), rng.uniform(-d / 2 + .05, d / 2 - .2, m), np.full(m, h - rng.uniform(.02, .10, m))]; p.put('grape_bunch', frames(b, unit(np.c_[rng.normal(0, .06, (m, 2)), -np.ones(m)]), rdir(rng, m), rng.uniform(.9, 1.25, m)), np.clip(rng.uniform(.9, 1.06, (m, 1)) * np.ones(3), 0, 1)); m2 = int(w * d * 3.2 * density); b2 = np.c_[rng.uniform(-w / 2, w / 2, m2), rng.uniform(-d / 2, d / 2, m2), np.full(m2, h + .02)]; p.put('leaf_vine_b', frames(b2, unit(np.c_[rng.normal(0, .5, (m2, 2)), np.full(m2, -.8)]), rdir(rng, m2), rng.uniform(.6, .9, m2)), leaf_tints(rng, rng.uniform(.15, .42, m2), pal, dead=.04))
    return p
