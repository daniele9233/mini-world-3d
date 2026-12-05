# -*- coding: utf-8 -*-
"""Large trees: olive, cypress, stone pine."""
import math
import numpy as np
from .core import Geo, TAU, unit, noise3, catmull, resample, ico
from .plants_core import (Plant, UP, GOLD, rgb, lerp, smooth, sstep, rdir, frames, frame1, wood, wood_skeleton, colonise, pipe_radii, occlusion, leaf_tints, ramp)
from .plants_trees import crown_points, tips_of

OLIVE = ['#566150', '#838f74', '#a6b098', '#c6ccb2']
CYPRESS = ['#3a4b30', '#566c40', '#7d9054', '#a5ab63']
PINE = ['#43562f', '#66803e', '#92a652', '#b8bd68']


def hdir(a): return np.array([math.cos(a), math.sin(a), 0.])
def azimuth(v): return math.atan2(v[1], v[0])


# ---------------------------------------------------------------- OLIVE
def olive_tree(seed=1, h=4.5, density=1.0):
    """Old olive: twisted split trunk made of fused strands, rounded airy silvery crown. Origin = ground."""
    rng = np.random.default_rng(seed * 631 + 11); p = Plant(); k = h / 4.5; BK = 'BARKOLIVE'; bt = rgb('#7f766a')
    ld = hdir(rng.uniform(0, TAU)); sd = np.array([-ld[1], ld[0], 0]); Hf = 1.25 * k; tw = rng.choice([-1, 1]) * rng.uniform(.75, 1.05) / k; ph0 = rng.uniform(0, TAU)
    def axis(z): u = z / Hf; return ld * (.16 * u - .10 * math.sin(u * 2.6)) * k + sd * .07 * math.sin(u * 3.4 + .5) * k + UP * z
    P0, par0, Rf = [], [], []; limbs = 4
    for i in range(6):
        limb = i < limbs; ph = ph0 + i * 2.399 + rng.normal(0, .12); zt = Hf * (rng.uniform(.95, 1.1) if limb else rng.uniform(.55, .8)); z = np.linspace(-.10 * k, zt, 11)
        dd = (.115 + .15 * np.exp(-np.maximum(z, 0) / (.20 * k)) + .05 * np.maximum(0, z / Hf - .7) + rng.normal(0, .008)) * k; r0 = rng.uniform(.125, .155) * k
        pts = np.array([axis(max(a, -.02)) + np.array([math.cos(ph + tw * a) * b, math.sin(ph + tw * a) * b, min(a, 0)]) for a, b in zip(z, dd)])
        rr = np.interp(z / Hf, [-.08, .0, .25, .6, 1.1], [1.15, 1.08, .92, .82, .58]) * r0
        if not limb:
            p.static.merge(wood(pts, rr * .92, BK, bt, seed + i, 14, .26, .24 * k, lobes=3, lobe_amp=.12, twist=3., flare=.5, flare_h=.16 * k, flare_lobes=4)); continue
        d = unit(pts[-1] - pts[-3]); out = hdir(azimuth(pts[-1] - axis(zt)) + rng.normal(0, .2)); q = pts[-1]; L = rng.uniform(.85, 1.2) * k; ext, er = [], []
        for s in range(7):
            u = (s + 1) / 7; d = unit(d + (out * .75 + UP * lerp(.75, .40, u)) * .33 + rng.normal(0, .13, 3)); q = q + d * L / 7; ext.append(q); er.append(rr[-1] * lerp(.95, .42, u))
        pts = np.r_[pts, ext]; rr = np.r_[rr, er]; b = len(P0); P0 += list(pts); par0 += [-1] + list(range(b, b + len(pts) - 1)); Rf += list(rr)
    p.static.merge(wood(np.array([axis(z) for z in np.linspace(-.05, Hf * .98, 8)]), np.linspace(.20, .07, 8) * k, BK, rgb('#3a3128'), seed + 77, 10, .2, .2))     # dark heart closes the hollows
    c0 = axis(Hf); used = set(par0); ends = [i for i in range(len(P0)) if i not in used]; blobs = []
    for e in ends:
        a = azimuth(P0[e] - c0); blobs.append((P0[e] + (hdir(a) * .42 + UP * .45) * k, np.array([.78, .78, .62]) * k * rng.uniform(.88, 1.12)))
        a2 = a + rng.choice([-1, 1]) * rng.uniform(.6, .9); blobs.append((c0 + (hdir(a2) * 1.15 + UP * rng.uniform(1.15, 1.8)) * k, np.array([.66, .66, .5]) * k * rng.uniform(.85, 1.15)))
    blobs.append((c0 + (ld * .1 + UP * 2.35) * k, np.array([.85, .85, .62]) * k)); A = crown_points(rng, int(760 * (.4 + .6 * density)), blobs, .45); A = A[A[:, 2] > Hf + .25 * k]
    P, par = colonise(A, P0, par0, .13 * k, 1.6 * k, .165 * k, rng, bias=(0, 0, .05), jitter=.22, iters=60, inertia=.3)
    n0 = len(P0); rad, acc = pipe_radii(par, .0042 * k, .10 * k, root=0); rad[:n0] = np.maximum(np.array(Rf), rad[:n0] * .6)
    for i in range(n0, len(P)): rad[i] = min(rad[i], rad[par[i]] * (.92 if par[i] < n0 else .985))
    wood_skeleton(p.static, P, par, rad, BK, bt, seed, gnarl=.24, sides=(3, 14), rmax=.14 * k, tint2=rgb('#8d887a'), flare=.5, flare_h=.16 * k, smoothit=1, wl=.22 * k, dec=.016 * k, lobes=3, lobe_amp=.12, twist=3., knots=1.)
    O, D, l0 = [], [], []; cen = np.array([b[0] for b in blobs]); rb = np.array([b[1] for b in blobs])
    for i in tips_of(par, len(P)):
        t = unit(P[i] - P[par[i]]); j = i; n = 0
        while j >= n0 and acc[j] <= 4.5 and n < 5:
            for r in range(2 if n == 0 else 1):
                if (n == 0 and r < 1) or rng.random() < .80 * density:
                    side = unit(np.cross(t, rdir(rng, 1)[0])); f = .9 if (n == 0 and r == 0) else .25; O.append(P[j] + (rng.random() * .5) * (P[par[j]] - P[j])); D.append(t * f + side * (1 - f)); l0.append(-.04 * n)
            j = par[j]; n += 1
    O, D, l0 = np.array(O), np.array(D), np.array(l0); b = np.linalg.norm((O[:, None] - cen[None]) / rb[None], axis=2).argmin(1); out = unit((O - cen[b]) / rb[b]); occ = occlusion(O, .34 * k, out)
    D = unit(D + out * .35 + UP * (.10 + .22 * out[:, 2:3]) + rng.normal(0, .22, O.shape)); lum = .22 + .50 * (1 - occ) + .12 * out[:, 2] + l0; tn = leaf_tints(rng, lum, OLIVE, dv=.07, dead=.008)
    M = frames(O, D, unit(UP + out * .4 + rng.normal(0, .35, O.shape)), rng.uniform(1.15, 1.60, len(O)) * k ** .6 / max(density, .3) ** .4); pick = rng.random(len(O)) < .55; p.put('leaf_olive', M[pick], tn[pick]); p.put('leaf_olive_b', M[~pick], tn[~pick])
    fr = np.where(occ < .6)[0]; fr = rng.choice(fr, min(len(fr), int(16 * density)), replace=False); p.put('fruit_olive', frames(O[fr] + D[fr] * .07, unit(-UP + rng.normal(0, .3, (len(fr), 3))), rdir(rng, len(fr)), 1.15), (1, 1, 1))
    return p


# ---------------------------------------------------------------- CYPRESS
def cypress(seed=1, h=9., density=1.0, width=1.0):
    """Mediterranean cypress: irregular flame of upward sprays with plumes, dark core. width scales the diameter (1 = 0.165 h)."""
    rng = np.random.default_rng(seed * 449 + 5); p = Plant(); R0 = .086 * h * width; z0 = .035 * h; sway = rng.normal(0, .012 * h, 2); kh = h / 9
    def prof(t): return np.where(t < .26, .50 + .50 * smooth(t / .26), np.clip((1 - t) / .74, 0, 1) ** .72 * (1 + .10 * np.sin((t - .26) * 7)))
    def ax(t): t = np.asarray(t, float); return np.stack([sway[0] * np.sin(t * 2.2), sway[1] * np.abs(t) ** 1.5 * 1.4, z0 + (h - z0) * t], -1)
    def lump(a, t):
        q = np.stack([np.cos(a) * 1.9, np.sin(a) * 1.9, t * 3.2 + seed * 3.1], -1); q2 = np.stack([np.cos(a) * 4.2, np.sin(a) * 4.2, t * 8 + seed], -1); return 1 + .38 * noise3(q, seed) + .17 * noise3(q2, seed + 9)
    # dark opaque core
    t = np.linspace(0, .985, 26); a = np.linspace(0, TAU, 14, endpoint=False); TT, AA = np.meshgrid(t, a, indexing='ij'); rr = R0 * prof(TT) * lump(AA.ravel(), TT.ravel()).reshape(TT.shape) * .66; rr[0] *= .3
    V = ax(TT) + np.stack([np.cos(AA) * rr, np.sin(AA) * rr, 0 * rr], -1); idx = np.arange(26 * 14).reshape(26, 14); I, J = np.meshgrid(np.arange(25), np.arange(14), indexing='ij'); I, J = I.ravel(), J.ravel(); J2 = (J + 1) % 14
    p.static.add(V.reshape(-1, 3), np.stack([idx[I, J], idx[I, J2], idx[I + 1, J2], idx[I + 1, J]], 1), 'LEAF', (*rgb('#334127'), 0.))
    p.static.merge(wood(np.array([[0, 0, -.1], [0, 0, z0 * .6], ax(.06)]), [.13 * kh, .11 * kh, .09 * kh], 'BARK', rgb('#6a5a4a'), seed, 12, .15, .2, flare=.6, flare_h=.12))
    # sprays
    n = int(1250 * density * kh ** 1.1 * width); w = np.linspace(0, 1, 400); cdf = np.cumsum(prof(w) + .10); cdf /= cdf[-1]; t = np.interp((np.arange(n) + rng.random(n)) / n, cdf, w); a = np.arange(n) * GOLD + rng.normal(0, .25, n)
    lay = rng.choice([1., .86, .70], n, p=[.55, .28, .17]) * (1 + rng.normal(0, .035, n)); e = lump(a, t); r = R0 * prof(t) * e * lay; rad = np.stack([np.cos(a), np.sin(a), 0 * a], 1); O = ax(t) + rad * r[:, None]
    tilt = lerp(.52, .14, smooth(t)) * rng.uniform(.6, 1.35, n) + .25 * np.maximum(0, .12 - t) / .12; D = unit(UP + rad * tilt[:, None] + rng.normal(0, .08, (n, 3))); s = rng.uniform(.95, 1.50, n) * kh ** .35 * lerp(1.08, .82, t) / max(density, .25) ** .42; O = O - D * (.16 * s)[:, None]
    lum = .30 + .85 * (e * lay - .92) + .12 * (t - .4) + .10 * noise3(O * 1.6, seed + 4); tn = leaf_tints(rng, lum, CYPRESS, dv=.08, dead=.006, deadc=('#7d6b45', '#6b5238')); pick = rng.random(n) < .6
    M = frames(O, D, rad + rng.normal(0, .4, (n, 3)), s); p.put('spray_cypress', M[pick], tn[pick]); p.put('spray_cypress_b', M[~pick], tn[~pick])
    top = ax(np.linspace(.965, 1., 4)); p.put('spray_cypress_b', frames(top - UP * .3, unit(UP + rng.normal(0, .10, (4, 3))), rdir(rng, 4), rng.uniform(.8, 1.1, 4)), leaf_tints(rng, np.array([.6, .62, .65, .7]), CYPRESS))
    nc = int(34 * density); ci = rng.choice(n, nc, replace=False); p.put('cone_cypress', frames(O[ci] + rad[ci] * .10 + UP * .12, unit(rad[ci] + .3 * UP), UP, rng.uniform(.9, 1.4, nc)), np.ones(3) * .95)
    return p


# ---------------------------------------------------------------- STONE PINE
def stone_pine(seed=1, h=10., density=1.0):
    """Umbrella pine: leaning reddish forked trunk, flat layered clouds of needles with gaps. Origin = ground."""
    rng = np.random.default_rng(seed * 733 + 17); p = Plant(); k = h / 10; ld = hdir(rng.uniform(0, TAU)); sd = np.array([-ld[1], ld[0], 0]); Hf = .56 * h; a0 = rng.uniform(0, TAU)
    ctl = np.array([[0, 0, -.15], [0, 0, .05], ld * .25 * k + UP * .18 * h, ld * .32 * k + sd * .16 * k + UP * .36 * h, ld * .62 * k + sd * .10 * k + UP * Hf]); tr = resample(catmull(ctl, 10), n=20)
    P0 = list(tr); par0 = [-1] + list(range(len(tr) - 1)); top = len(P0) - 1; Rf = list(np.interp(np.linspace(0, 1, 20), [0, .1, 1], [.215, .185, .135]) * k); c0 = tr[-1]; Rc = .37 * h; nc = 17; blobs = []
    for i in range(nc):
        u = math.sqrt((i + .35) / nc); r = u * Rc * rng.uniform(.82, 1.0); z = h * .905 - (.155 * h) * u ** 2.2 + rng.normal(0, .018 * h) - .05 * h * (1 - u); rr = rng.uniform(.95, 1.30) * k * lerp(1.1, .88, u)
        blobs.append((np.array([c0[0], c0[1], z]) + hdir(a0 + i * GOLD + rng.normal(0, .18)) * r, np.array([rr, rr, rr * rng.uniform(.40, .50)])))
    for i in range(6):
        a = a0 + i * TAU / 6 + rng.normal(0, .2); el = rng.uniform(.72, 1.02); d = hdir(a) * math.cos(el) + UP * math.sin(el); b = top - (i % 4); q = P0[b]; last = b; L = rng.uniform(1.0, 1.7) * k; r0 = rng.uniform(.072, .095) * k
        for s in range(7): d = unit(d + rng.normal(0, .12, 3) + UP * .04); q = q + d * L / 7; P0.append(q); par0.append(last); last = len(P0) - 1; Rf.append(r0 * lerp(1, .72, (s + 1) / 7))
    A = np.concatenate([c + rdir(rng, 16) * R * rng.uniform(.2, .9, (16, 1)) * [1, 1, .75] - [0, 0, R[2] * .35] for c, R in blobs]); n0 = len(P0)
    P, par = colonise(A, P0, par0, .24 * k, 4.5 * k, .40 * k, rng, bias=(0, 0, .04), jitter=.20, iters=60, inertia=.35); rad, acc = pipe_radii(par, .012 * k, .14 * k); rad[:n0] = np.maximum(np.array(Rf), rad[:n0] * .8)
    for i in range(n0, len(P)): rad[i] = min(rad[i], rad[par[i]] * (.9 if par[i] < n0 else .985))
    wood_skeleton(p.static, P, par, rad, 'BARKPINE', (.95, .92, .90), seed, gnarl=.10, sides=(3, 20), rmax=.18 * k, tint2=(1., .92, .84), flare=.35, flare_h=.35 * k, smoothit=2, wl=.35 * k, dec=.04 * k, lobes=3, lobe_amp=.03, twist=.4, knots=.8)
    # opaque lumpy hearts of the clouds (they close the crown), then the needle tufts all around them
    for bi, (c, R) in enumerate(blobs):
        V, F = ico(1., 2); V = V * (1 + .30 * noise3(V * 1.9 + bi * 3.1, seed) + .14 * noise3(V * 4.5 + bi, seed + 1))[:, None]; p.static.add(c + V * R * [.60, .60, .52] + [0, 0, R[2] * .12], F, 'LEAF', np.c_[ramp(V[:, 2] * .5 + .5, [(0, rgb('#39482b')), (1, rgb('#50643a'))]), np.zeros(len(V))])
    n = int(1620 * density); w = np.array([b[1][0] * b[1][1] for b in blobs]); w /= w.sum(); O, N, hh = [], [], []
    for (c, R), f in zip(blobs, w):
        m = int(n * f) + 1; u = (np.arange(m) + .5) / m; cz = 1 - 1.86 * u ** 1.12; sz = np.sqrt(np.clip(1 - cz ** 2, 0, 1)); a = np.arange(m) * GOLD + rng.uniform(0, 6); d = unit(np.stack([np.cos(a) * sz, np.sin(a) * sz, cz], 1) + rng.normal(0, .06, (m, 3)))
        lump = 1 + .22 * noise3(d * 2.4 + c * 1.7, seed) + .10 * noise3(d * 6 + c, seed + 3); sh = np.where(rng.random(m) < .78, rng.uniform(.84, 1.06, m), rng.uniform(.55, .85, m)) * np.where(d[:, 2] < 0, .86, 1.); O.append(c + d * R * (lump * sh)[:, None]); N.append(unit(d / R)); hh.append((lump - 1) * 2.0 + (sh - .95) * 1.2 + .30 * d[:, 2])
    O, N, hh = np.concatenate(O), np.concatenate(N), np.concatenate(hh); inside = np.zeros(len(O), bool)
    for c, R in blobs: inside |= (np.linalg.norm((O - c) / R, axis=1) < .52)
    O, N, hh = O[~inside], N[~inside], hh[~inside]; occ = occlusion(O, .55 * k, N, up=.8); D = unit(N * [.75, .75, .40] + UP * np.where(N[:, 2:] < 0, .30, .60) + rng.normal(0, .24, O.shape)); lum = .34 + .36 * (1 - occ) + .26 * hh + .12 * np.clip(N[:, 2], 0, 1); tn = leaf_tints(rng, lum, PINE, dv=.07, dead=.004)
    s = rng.uniform(1.20, 1.90, len(O)) * k ** .7 / max(density, .25) ** .4; p.put('needle_pine', frames(O - D * .10, D, rdir(rng, len(O)), s), tn)
    cs = rng.choice(len(O), int(14 * density), replace=False); p.put('cone_pine', frames(O[cs] - UP * .05, unit(N[cs] + .2 * UP), UP, rng.uniform(.9, 1.3, len(cs))), (1, 1, 1))
    return p
