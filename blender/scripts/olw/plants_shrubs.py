# -*- coding: utf-8 -*-
"""Shrubs: oleander, boxwood."""
import math
import numpy as np
from .core import Geo, TAU, unit, noise3, ico
from .plants_core import (Plant, UP, GOLD, rgb, lerp, smooth, rdir, frames, frame1, wood, occlusion, leaf_tints)
from .plants_trees2 import hdir

OLEANDER = ['#45603a', '#6c8a4c', '#93a765', '#bcc078']
BOX = ['#3d5530', '#648040', '#92a656', '#bdc068']


def oleander(seed=1, h=1.8, color='#e58fae', density=1.0):
    """Multi-stem oleander shrub, lanceolate leaves, terminal flower clusters of the given colour. Origin = soil."""
    rng = np.random.default_rng(seed * 389 + 7); p = Plant(); k = h / 1.8; n = int(round(14 * (.55 + .45 * density))); O, D, F, FD = [], [], [], []; a0 = rng.uniform(0, TAU); bc = rgb('#6b6248'); gc = rgb('#7d8a52')
    for i in range(n):
        a = a0 + i * GOLD; u = math.sqrt((i + .4) / n); el = lerp(.06, .62, u) + rng.normal(0, .05); rad = hdir(a); L = h * rng.uniform(.82, 1.02) * lerp(1., .86, u); d = unit(UP * math.cos(el) + rad * math.sin(el)); q = rad * .07 * k * u; pts = [q - UP * .04, q]
        for s in range(9): d = unit(d + rng.normal(0, .045, 3) + rad * .025 * (s / 9)); q = q + d * L / 9; pts.append(q)
        pts = np.array(pts); p.static.merge(wood(pts, np.linspace(.0135, .004, len(pts)) * k, 'BARK', bc, seed + i, 6, .1, .1, tint2=gc)); subs = [(pts, 3)]
        for b in range(rng.integers(2, 4)):
            j = rng.integers(4, 8); t = unit(pts[j + 1] - pts[j]); sd = unit(np.cross(t, rdir(rng, 1)[0])); dd = unit(t * .8 + sd * .65 + rad * .15); qq = pts[j]; LL = L * rng.uniform(.28, .45); bp = [qq]
            for s in range(5): dd = unit(dd + UP * .10 + rng.normal(0, .04, 3)); qq = qq + dd * LL / 5; bp.append(qq)
            bp = np.array(bp); p.static.merge(wood(bp, np.linspace(.0065, .0035, 6) * k, 'BARK', gc, seed + i * 7 + b, 5)); subs.append((bp, 1))
        for sp, j0 in subs:
            for j in range(j0, len(sp)):
                t = unit(sp[j] - sp[j - 1]); end = j == len(sp) - 1
                for _ in range((2 if (end or rng.random() < .30 * density) else 1) if (end or rng.random() < .45 + .45 * density) else 0): O.append(sp[j] - t * rng.uniform(.0, .10) * k); D.append(unit(t * (1. if end else .72) + (0 if end else .55) * unit(np.cross(t, rdir(rng, 1)[0])) + rng.normal(0, .10, 3)))
            if rng.random() < .85: t = unit(sp[-1] - sp[-2]); F.append(sp[-1] + t * .10 * k); FD.append(unit(t + .25 * rad + rng.normal(0, .15, 3)))
    O, D = np.array(O), np.array(D); out = unit((O - np.array([0, 0, h * .55])) * [1, 1, .7]); occ = occlusion(O, .20 * k, out); lum = .22 + .42 * (1 - occ) + .16 * out[:, 2]; tn = leaf_tints(rng, lum, OLEANDER, dv=.06, dead=.015)
    p.put('leaf_oleander', frames(O, D, UP + rng.normal(0, .5, O.shape), rng.uniform(.86, 1.14, len(O)) * k ** .5 / max(density, .3) ** .25), tn); F, FD = np.array(F), np.array(FD); m = len(F); ft = np.clip(rgb(color) * rng.uniform(.94, 1.08, (m, 1)) + rng.normal(0, .02, (m, 3)), 0, 1)
    p.put('flower_oleander', frames(F, FD, rdir(rng, m), rng.uniform(1.05, 1.4, m) * k ** .4), ft); ex = rng.choice(m, m // 3, replace=False)
    p.put('flower_oleander', frames(F[ex] + rng.normal(0, .05, (len(ex), 3)) * k - UP * .03, unit(FD[ex] + rng.normal(0, .5, (len(ex), 3))), rdir(rng, len(ex)), rng.uniform(.75, 1., len(ex)) * k ** .4), ft[ex] * .96)
    return p


def boxwood(seed=1, r=.35, shape='ball', density=1.0):
    """Clipped boxwood with real leaf relief. shape 'ball' (radius r, short stem) or 'cone' (base radius r, height 3 r). Origin = soil."""
    rng = np.random.default_rng(seed * 271 + 13); p = Plant(); cone = shape == 'cone'; H = 3 * r; stem = .05 if cone else .10; cz = stem + r * .96
    lump = lambda q: 1 + .045 * noise3(q * 1.9, seed) + .03 * noise3(q * 4.6, seed + 2)
    def surf(d):
        l = lump(d)[:, None]
        if not cone: return np.array([0, 0, cz]) + d * r * l * [1, 1, .96], d
        z = d[:, 2] * .5 + .5; rr = r * (1 - z) ** .80 * np.clip(z / .05, 0, 1) ** .5 + .015; a = np.arctan2(d[:, 1], d[:, 0]); q = np.stack([np.cos(a) * rr, np.sin(a) * rr, stem + z * H], 1); return q * np.c_[l, l, np.ones_like(l)], unit(np.stack([np.cos(a), np.sin(a), np.full(len(a), .36)], 1))
    V, F = ico(1., 3); Q, _ = surf(V); cen = np.array([0, 0, stem + H * .4 if cone else cz]); p.static.add(cen + (Q - cen) * (.86 if cone else .90), F, 'LEAF', (*rgb('#2c3b20'), 0.))
    p.static.merge(wood(np.array([[0, 0, -.03], [.004, 0, stem * .6], [0, 0, stem + .05]]), [.022, .018, .016], 'BARK', rgb('#6f6450'), seed, 8, .1))
    n = int((math.pi * r * H * 1.15 if cone else 4 * math.pi * r * r) * 200 * density); i = np.arange(n) + .5; a = i * GOLD
    if cone: z = (1 - np.sqrt(1 - i / n * .99)) * 2 - 1; d = np.stack([np.cos(a), np.sin(a), z], 1) + rng.normal(0, .035, (n, 3)) * [1, 1, 0]
    else: z = 1 - 2 * i / n; s = np.sqrt(np.clip(1 - z * z, 0, 1)); d = unit(np.stack([np.cos(a) * s, np.sin(a) * s, z], 1) + rng.normal(0, .035, (n, 3)))
    O, N = surf(d); dep = rng.uniform(-.026, .006, n); keep = O[:, 2] > .03; O, N, dep = O[keep], N[keep], dep[keep]; n = len(O); O = O + N * (dep - .020)[:, None]; D = unit(N + .25 * UP + rng.normal(0, .30, (n, 3)))
    lum = .46 + 9 * dep + .22 * N[:, 2] + .16 * noise3(O * 7, seed + 8); tn = leaf_tints(rng, lum, BOX, dv=.06, dead=.01); p.put('leaf_box', frames(O, D, rdir(rng, n), rng.uniform(1.0, 1.4, n) / max(density, .3) ** .45), tn)
    m = int(14 * density); j = rng.choice(n, m, replace=False); p.put('leaf_box', frames(O[j] + N[j] * .022, unit(N[j] + .5 * UP), rdir(rng, m), .9), leaf_tints(rng, np.full(m, .85), BOX))
    return p
