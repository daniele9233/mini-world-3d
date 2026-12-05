# -*- coding: utf-8 -*-
"""Potted / bed plants, window boxes, hanging wisteria, ground scatter."""
import math
import numpy as np
from .core import Geo, TAU, T, unit, noise3, catmull, resample, hexc
from .plants_core import (Plant, UP, GOLD, rgb, lerp, smooth, sstep, rdir, frames, frame1, wood, occlusion, leaf_tints, ramp, poisson)
from .plants_trees2 import hdir

HYDR = ['#3f5c36', '#648a48', '#8fae5a', '#bcc476']
LAV = ['#62705a', '#8f9c80', '#b0b99c']
ROSM = ['#5a6a4e', '#83947a', '#a8b496']
FERN = ['#42602f', '#6f9044', '#9db357', '#c2c46c']
AGAVE = ['#6e8a86', '#8fa8a2', '#b4c6bd']
ALOE = ['#5c7848', '#7f9a60', '#a8b884']
GERA = ['#4a6a36', '#7c9c4a', '#a5bb5c', '#c8c870']
PETU = ['#4c6c38', '#7c9a4c', '#a6b860', '#c4c674']
WIST = ['#4c6834', '#7c9446', '#a6b258', '#c6c46c']
HERB = ['#4c7034', '#7fa048', '#aabb58', '#c8c870']
GRASS = ['#55703a', '#7c9a48', '#a2ae58', '#c0b872']
Yn = np.array([0, -1., 0])


def stems(p, A, B, r, tint, rng, dv=.06):
    """Instanced straight-ish green stems from A to B (n,3)."""
    A, B = np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3); n = len(A); d = B - A; L = np.linalg.norm(d, axis=1); r = np.broadcast_to(np.asarray(r, float), (n,))
    p.put('stem_green', frames(A, d, rdir(rng, n), np.stack([r, L, r], 1)), np.clip(np.asarray(tint)[:3] * (1 + rng.normal(0, dv, (n, 1))), 0, 1)); return p


def flower_tints(rng, n, color, dv=.06, dh=.02, alt=None, palt=0.):
    c = np.tile(rgb(color) if isinstance(color, str) else np.asarray(color)[:3], (n, 1))
    if alt is not None: m = rng.random(n) < palt; c[m] = rgb(alt) if isinstance(alt, str) else np.asarray(alt)[:3]
    return np.clip(c * (1 + rng.normal(0, dv, (n, 1))) + rng.normal(0, dh, (n, 3)), 0, 1)


# ---------------------------------------------------------------- HYDRANGEA
def hydrangea(seed=1, color='#8fa6e0', density=1.0, h=.75):
    """Dome of broad leaves with mophead flowers. Origin = soil."""
    rng = np.random.default_rng(seed * 313 + 1); p = Plant(); k = h / .75; n = int(34 * (.5 + .5 * density)); O, D, H, HD, ls = [], [], [], [], []
    for i in range(n):
        u = (i + .5) / n; a = i * GOLD + rng.normal(0, .15); th = math.acos(1 - .93 * u); d = np.array([math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)]); R = (.46 + .05 * rng.normal()) * k; tip = np.array([0, 0, .16 * k]) + d * R * [1.08, 1.08, .98]; base = hdir(a) * .05 * k; mid = lerp(base, tip, .55) + UP * .05 * k
        pts = resample(catmull(np.array([base - UP * .03, mid, tip]), 6), n=6); p.static.merge(wood(pts, np.linspace(.008, .0045, 6) * k, 'BARK', rgb('#7a6f52'), seed + i, 5, 0., tint2=rgb('#7f9450'))); t = unit(tip - mid)
        O.append(tip - t * .09 * k); D.append(unit(t + rng.normal(0, .12, 3))); ls.append(rng.uniform(.92, 1.12))
        for f in (.35, .62):
            if rng.random() < .85 * density: O.append(lerp(mid, tip, f)); D.append(unit(t * .7 + d * .5 + rng.normal(0, .25, 3))); ls.append(rng.uniform(.85, 1.08))
        if rng.random() < .62 and u < .9: H.append(tip + t * .055 * k); HD.append(unit(t * .7 + UP * .3 + d * .2))
    O, D = np.array(O), np.array(D); out = unit(O - [0, 0, .2 * k]); occ = occlusion(O, .20 * k, out); lum = .26 + .46 * (1 - occ) + .14 * out[:, 2]; p.put('leaf_hydrangea', frames(O, D, UP + rng.normal(0, .4, O.shape), np.array(ls) * k ** .8), leaf_tints(rng, lum, HYDR, dv=.06, dead=.01))
    H, HD = np.array(H), np.array(HD); m = len(H); c = flower_tints(rng, m, color, .05, .03); mx = rng.random((m, 1)) * .5; c = np.clip(c * (1 - mx * .5) + rgb('#c79fd0') * mx * .5, 0, 1); yg = rng.random(m) < .12; c[yg] = rgb('#cdd8b0')
    p.put('head_hydrangea', frames(H - HD * .02, HD, rdir(rng, m), rng.uniform(.85, 1.2, m) * k ** .8), c); return p


# ---------------------------------------------------------------- LAVENDER / ROSEMARY / FERN / AGAVE
def lavender(seed=1, density=1.0, h=.55):
    """Grey-green mound with a fan of flower spikes. Origin = soil."""
    rng = np.random.default_rng(seed * 331 + 2); p = Plant(); k = h / .55; n = int(46 * (.5 + .5 * density)); i = np.arange(n) + .5; th = np.arccos(1 - .95 * i / n); a = i * GOLD; d = np.stack([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)], 1); d = unit(d + rng.normal(0, .12, (n, 3))); O = d * rng.uniform(.04, .17, (n, 1)) * k * [1.15, 1.15, .8]; O[:, 2] = np.maximum(O[:, 2], 0)
    occ = occlusion(O, .12 * k, d); p.put('leaf_lavender', frames(O, unit(d + UP * .25), rdir(rng, n), rng.uniform(.85, 1.2, n) * k), leaf_tints(rng, .25 + .5 * (1 - occ) + .2 * d[:, 2], LAV, dv=.05))
    m = int(74 * density); i = np.arange(m) + .5; th = .95 * np.sqrt(i / m) + rng.normal(0, .06, m); a = i * GOLD + rng.normal(0, .2, m); d = np.stack([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)], 1); O = d * .07 * k + np.c_[rng.normal(0, .02, (m, 2)) * k, np.zeros(m)]; s = rng.uniform(.82, 1.15, m) * k; tn = np.clip(rng.uniform(.82, 1.06, (m, 1)) * np.array([1, .98, 1.]) + rng.normal(0, .03, (m, 3)), 0, 1)
    p.put('spike_lavender', frames(O, unit(d + UP * .12), -d + rng.normal(0, .4, (m, 3)), s), tn); return p


def rosemary(seed=1, density=1.0, h=.55):
    """Upright woody rosemary bush. Origin = soil."""
    rng = np.random.default_rng(seed * 337 + 3); p = Plant(); k = h / .55; n = int(24 * (.5 + .5 * density)); O, D, l = [], [], []
    for i in range(n):
        a = i * GOLD + rng.normal(0, .2); u = math.sqrt((i + .5) / n); el = lerp(.05, .72, u); d = UP * math.cos(el) + hdir(a) * math.sin(el); L = h * rng.uniform(.5, .82) * lerp(1, .8, u); pts = [hdir(a) * .03 * u * k - UP * .02]
        for s in range(5): d = unit(d + UP * .10 + rng.normal(0, .08, 3)); pts.append(pts[-1] + d * L / 5)
        pts = np.array(pts); p.static.merge(wood(pts, np.linspace(.006, .0022, 6) * k, 'BARK', rgb('#75664e'), seed + i, 4)); O.append(pts[-1] - d * .03 * k); D.append(d); l.append(.2)
        for j in (2, 3, 4):
            for _ in range(3 if rng.random() < .7 * density else 2): t = unit(pts[j + 1] - pts[j]); O.append(lerp(pts[j], pts[j + 1], rng.random())); D.append(unit(t * .8 + unit(np.cross(t, rdir(rng, 1)[0])) * .55 + UP * .2)); l.append(-.05)
    O, D = np.array(O), np.array(D); out = unit(O - [0, 0, .15 * k]); occ = occlusion(O, .13 * k, out); p.put('twig_rosemary', frames(O, D, rdir(rng, len(O)), rng.uniform(.8, 1.15, len(O)) * k ** .8), leaf_tints(rng, .25 + .45 * (1 - occ) + np.array(l), ROSM, dv=.06)); return p


def fern(seed=1, density=1.0, r=.42):
    """Arching fern rosette. Origin = soil."""
    rng = np.random.default_rng(seed * 347 + 4); p = Plant(); k = r / .42; n = int(round(17 * (.5 + .5 * density))); i = np.arange(n); u = (i + .5) / n; a = i * GOLD + rng.normal(0, .12, n); el = lerp(.22, 1.12, u) + rng.normal(0, .07, n); rad = np.stack([np.cos(a), np.sin(a), 0 * a], 1); D = rad * np.sin(el)[:, None] + UP * np.cos(el)[:, None]; s = lerp(.72, 1.08, u ** .6) * rng.uniform(.9, 1.1, n) * k
    p.put('frond_fern', frames(rad * .015 * k, D, -rad * .6 + UP + rng.normal(0, .12, (n, 3)), s), leaf_tints(rng, lerp(.80, .34, u) + rng.normal(0, .05, n), FERN, dv=.05, dead=.03)); return p


def agave_or_aloe(seed=1, kind='agave', r=.42, density=1.0):
    """Succulent rosette of thick channelled leaves; kind 'agave' (broad, blue-grey) or 'aloe' (narrow, more upright). Origin = soil."""
    rng = np.random.default_rng(seed * 349 + 5); p = Plant(); al = kind == 'aloe'; n = int(round((24 if al else 22) * (.6 + .4 * density))); i = np.arange(n); u = (i + .5) / n; a = i * GOLD + rng.normal(0, .08, n); el = (lerp(1.25, .12, u) if al else lerp(1.30, .16, u ** .9)) + rng.normal(0, .05, n); rad = np.stack([np.cos(a), np.sin(a), 0 * a], 1); D = rad * np.sin(el)[:, None] + UP * np.cos(el)[:, None]; L = r * lerp(1., .62, u ** 1.5) * rng.uniform(.92, 1.06, n); w = (.62 if al else 1.18) * rng.uniform(.92, 1.08, n)
    U = unit(UP * np.sin(el)[:, None] - rad * np.cos(el)[:, None]); p.put('leaf_agave', frames(rad * .02 * r + UP * (.02 + .07 * u[:, None]) * r, D, U, np.stack([L * w, L, L * w], 1)), leaf_tints(rng, lerp(.30, .72, u), ALOE if al else AGAVE, dv=.05, dh=.01)); return p


# ---------------------------------------------------------------- GERANIUM
def _trail(p, rng, start, out, drop, seed, leaf, pal, flowers, fname, color, n_leaf=5, ls=.9, reach=.10, stem_c='#7f8c52', fs=(.8, 1.05), lumb=.0, r=.0032):
    """Trailing stem: goes out, then hangs; leaves along, flowers on the lower part."""
    out = unit(out); side = np.cross(out, UP); pts = np.array([start, start + out * reach * .55 + UP * .035, start + out * reach + side * rng.normal(0, .02) - UP * .02, start + out * (reach * 1.15) + side * rng.normal(0, .04) - UP * drop * .55, start + out * reach * 1.05 + side * rng.normal(0, .06) - UP * drop]); pts = resample(catmull(pts, 5), n=9)
    p.static.merge(wood(pts, np.linspace(r, r * .55, 9), 'LEAF', rgb(stem_c), seed, 4, mask=.05)); u = (np.arange(n_leaf) + .6) / n_leaf; q = np.stack([np.interp(u, np.linspace(0, 1, 9), pts[:, c]) for c in range(3)], 1); sd = np.where(np.arange(n_leaf) % 2 == 0, 1, -1)[:, None]; D = unit(out * rng.uniform(.5, 1., (n_leaf, 1)) + side * sd * rng.uniform(.2, .8, (n_leaf, 1)) + UP * rng.uniform(-.35, .35, (n_leaf, 1))); p.put(leaf, frames(q, D, UP + out * .6 + rng.normal(0, .2, (n_leaf, 3)), rng.uniform(.75, 1.05, n_leaf) * ls), leaf_tints(rng, .50 + .16 * u + lumb + rng.normal(0, .05, n_leaf), pal, dead=.02))
    if flowers:
        v = np.r_[1., rng.uniform(.3, .95, flowers - 1)]; q = np.stack([np.interp(v, np.linspace(0, 1, 9), pts[:, c]) for c in range(3)], 1); d = unit(out * rng.uniform(.7, 1.1, (flowers, 1)) + UP * rng.uniform(-.1, .6, (flowers, 1)) + side * rng.normal(0, .4, (flowers, 1))); L = rng.uniform(.04, .08, (flowers, 1)); stems(p, q, q + d * L, .0015, rgb('#8a9a58'), rng); p.put(fname, frames(q + d * (L - .01), d, rdir(rng, flowers), rng.uniform(*fs, flowers)), flower_tints(rng, flowers, color))
    return pts


def geranium(seed=1, color='#b8242f', density=1.0, cascade=False, r=.15):
    """Bushy geranium for a pot of radius r (about .15); cascade=True adds trailing stems over the rim. Origin = soil."""
    rng = np.random.default_rng(seed * 353 + 6); p = Plant(); k = r / .15; n = int(24 * (.5 + .5 * density)); i = np.arange(n) + .5; th = np.arccos(1 - .97 * i / n); a = i * GOLD; d = np.stack([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)], 1); d = unit(d + rng.normal(0, .10, (n, 3))); R = .155 * k * (1 + .16 * noise3(d * 2, seed)); O = d * R[:, None] * rng.uniform(.62, 1., (n, 1)) * [1.12, 1.12, 1.]; O[:, 2] = np.maximum(O[:, 2] + .03 * k, .012)
    occ = occlusion(O, .10 * k, d); lum = .24 + .44 * (1 - occ) + .18 * d[:, 2]; p.put('leaf_geranium', frames(O - d * .03, unit(d + UP * .35), rdir(rng, n), rng.uniform(.85, 1.15, n) * k ** .7), leaf_tints(rng, lum, GERA, dead=.015)); b = np.arange(0, n, 2); stems(p, np.c_[O[b, :2] * .12, np.full(len(b), -.01)], O[b] - d[b] * .02, .0036, rgb('#8a7f52'), rng)
    m = int(round(11 * (.55 + .45 * density))); i = np.arange(m) + .5; th = 1.05 * np.sqrt(i / m) + rng.normal(0, .08, m); a = i * GOLD + 1.; dd = np.stack([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)], 1); A = dd * .10 * k + UP * .03; L = rng.uniform(.13, .19, (m, 1)) * k; B = A + unit(dd + UP * .55) * L; stems(p, A, B, .0020, rgb('#93a45c'), rng); big = rng.random(m) < .7; c = np.clip(flower_tints(rng, m, color, .07, .02) * 1.12, 0, 1)
    for nm, w in (('petal_geranium', big), ('petal_geranium_s', ~big)): p.put(nm, frames(B[w] - UP * .012, unit(dd[w] * .5 + UP), rdir(rng, w.sum()), rng.uniform(.9, 1.2, w.sum()) * k ** .6), c[w])
    if cascade:
        for j in range(int(9 * (.5 + .5 * density))): aa = j * GOLD + rng.normal(0, .2); _trail(p, rng, hdir(aa) * r * .75, hdir(aa), rng.uniform(.14, .34) * k, seed + j, 'leaf_geranium', GERA, rng.integers(1, 4), 'petal_geranium_s', color, 4, .8, .10 * k)
    return p


def _box_mass(rng, length, n, depth, hmax, front, seed):
    """Bushy mass over a planter: returns O, D, outward normals. Front (-Y) leans out and droops."""
    x = (np.arange(n) + rng.random(n)) / n * length - length / 2; x = x * (1 + .06 / max(length, .2)); v = rng.random(n); th = lerp(-1.25, 1.45, v); hz = hmax * (.80 + .28 * noise3(np.c_[x * 3.1, np.full(n, seed), 0 * x], seed) + .10 * noise3(np.c_[x * 9, np.full(n, seed), 0 * x], seed + 1)); edge = np.clip((length / 2 + .03 - np.abs(x)) / .10, .45, 1); rr = rng.uniform(.55, 1., n); y = -np.sin(th) * depth * rr; z = np.maximum(np.cos(th), -.15) * hz * rr * edge; fr = (th > .75) & (rng.random(n) < front); y[fr] -= .03; z[fr] -= rng.uniform(.0, .06, fr.sum()); N = np.stack([rng.normal(0, .3, n) + np.sign(x) * np.maximum(0, np.abs(x) - length / 2 + .08) * 6, -np.sin(th), np.maximum(np.cos(th), -.2)], 1); return np.stack([x, y, z], 1), unit(N), th


def geranium_box(length=1.0, seed=1, color='#b8242f', density=1.0, cascade=.6, depth=.11):
    """Row of geraniums for a planter: origin = centre of the soil surface, x along the planter, cascading over the front edge (-Y).
    cascade 0..1 = amount of trailing stems; color hex or list of hex."""
    rng = np.random.default_rng(seed * 359 + 7); p = Plant(); cols = [color] if isinstance(color, str) else list(color); n = int(length * 56 * (.4 + .6 * density)) + 4; O, N, th = _box_mass(rng, length, n, depth, .18, .6, seed); occ = occlusion(O, .085, N); lum = .24 + .42 * (1 - occ) + .16 * N[:, 2]; p.put('leaf_geranium', frames(O - N * .02, unit(N + UP * .25 + rng.normal(0, .15, O.shape)), UP + rng.normal(0, .6, O.shape), rng.uniform(.82, 1.12, n)), leaf_tints(rng, lum, GERA, dead=.015))
    b = rng.choice(n, n // 2, replace=False); stems(p, np.c_[O[b, 0] + rng.normal(0, .015, len(b)), rng.uniform(-.04, .04, len(b)), np.full(len(b), -.01)], O[b], .0034, rgb('#8a7f52'), rng)
    nc = max(1, int(round(length * 2.6))); cx = (np.arange(nc) + .5) / nc * length - length / 2 + rng.normal(0, .04, nc); m = int(length * 24 * (.45 + .55 * density)) + 2; x = np.clip(cx[rng.integers(nc, size=m)] + rng.normal(0, .075, m), -length / 2, length / 2); t = rng.uniform(-.7, 1.35, m); dd = unit(np.stack([rng.normal(0, .28, m), -np.sin(t) * .9, np.cos(t) * .9 + .25], 1)); A = np.c_[x, -np.sin(t) * .05, np.maximum(np.cos(t), 0) * .08]; L = rng.uniform(.11, .19, (m, 1)); B = A + dd * L; stems(p, A, B, .0019, rgb('#93a45c'), rng); big = rng.random(m) < .68
    ci = [cols[int(j)] for j in (np.clip(((x / length + .5) * len(cols)), 0, len(cols) - 1e-6)).astype(int)]; c = np.clip(np.array([flower_tints(rng, 1, q, .07, .02)[0] for q in ci]) * 1.12, 0, 1)
    for nm, w in (('petal_geranium', big), ('petal_geranium_s', ~big)): p.put(nm, frames(B[w] - dd[w] * .015, unit(dd[w] + UP * .3), rdir(rng, w.sum()), rng.uniform(.85, 1.18, w.sum())), c[w])
    nt = int(round(length * 9 * cascade * (.5 + .5 * density)))
    for j in range(nt): xx = (j + rng.random()) / nt * length - length / 2; _trail(p, rng, np.array([xx, -depth * .55, .015]), np.array([rng.normal(0, .25), -1, 0]), rng.uniform(.10, .36), seed + j, 'leaf_geranium', GERA, rng.integers(1, 3), 'petal_geranium_s', cols[min(len(cols) - 1, int((xx / length + .5) * len(cols)))], 4, .72, .09)
    return p


def petunia_box(length=1.0, seed=1, color=('#7a4aa6', '#efe7f0'), density=1.0, depth=.11):
    """Cascading petunias (purple / white by default, any list of hex). Same frame as geranium_box."""
    rng = np.random.default_rng(seed * 367 + 8); p = Plant(); cols = [color] if isinstance(color, str) else list(color); n = int(length * 46 * (.4 + .6 * density)) + 4; O, N, th = _box_mass(rng, length, n, depth, .12, .9, seed); occ = occlusion(O, .08, N); p.put('leaf_petunia', frames(O - N * .03, unit(N + rng.normal(0, .25, O.shape)), UP + rng.normal(0, .5, O.shape), rng.uniform(.8, 1.1, n)), leaf_tints(rng, .26 + .42 * (1 - occ) + .14 * N[:, 2], PETU, dead=.01)); nt = int(round(length * 15 * (.45 + .55 * density))); F, FD = [O[rng.random(n) < .75]], []; FD.append(N[rng.random(n) < 2][:0]); F, FD = [], []
    s = rng.choice(n, int(n * .85), replace=False); F.append(O[s] + N[s] * .055); FD.append(unit(N[s] + Yn * .35 + UP * .1 + rng.normal(0, .25, (len(s), 3))))
    for j in range(nt):
        xx = (j + rng.random()) / nt * length - length / 2; pts = _trail(p, rng, np.array([xx, -depth * .6, .01]), np.array([rng.normal(0, .25), -1, 0]), rng.uniform(.14, .42), seed + j, 'leaf_petunia', PETU, 0, None, None, 6, .78, .08, r=.0026); m = rng.integers(3, 6); u = rng.uniform(.35, 1., m); q = np.stack([np.interp(u, np.linspace(0, 1, 9), pts[:, c]) for c in range(3)], 1); d = unit(Yn + rng.normal(0, .45, (m, 3)) + UP * .1); F.append(q + d * .035); FD.append(d)
    F, FD = np.concatenate(F), np.concatenate(FD); nc = len(F); g = noise3(np.c_[F[:, 0] * 2.2, np.full(nc, seed * 1.3), F[:, 2]], seed) * .5 + .5 + rng.normal(0, .10, nc); ci = np.clip((g * len(cols)).astype(int), 0, len(cols) - 1); c = np.array([flower_tints(rng, 1, cols[i], .06, .02)[0] for i in ci]); p.put('flower_petunia', frames(F - FD * .035, FD, rdir(rng, nc), rng.uniform(.8, 1.1, nc)), c); return p


# ---------------------------------------------------------------- HANGING WISTERIA
def hanging_wisteria(width=1.5, seed=1, density=1.0, drop=.55, racemes=True):
    """Wisteria hanging from a line: x in [-width/2, width/2], y=0 (protrudes to -Y up to .25 m), z=0 is the line (balcony edge)."""
    rng = np.random.default_rng(seed * 373 + 9); p = Plant(); nv = 2 + int(width > 1.)
    for j in range(nv):
        x = np.linspace(-width / 2 * rng.uniform(.85, 1.), width / 2 * rng.uniform(.85, 1.), int(width * 7) + 5); a = x * rng.uniform(5, 7) + j * 2.1; pts = np.stack([x, -.045 + .03 * np.cos(a) - .02 * j, .015 + .035 * np.sin(a) + .03 * noise3(np.c_[x * 2, 0 * x + j, 0 * x], seed)], 1); p.static.merge(wood(pts, np.linspace(.013, .006, len(x)) * (1 - .25 * j), 'BARK', rgb('#75685a'), seed + j, 6, .12, .07, cap0=True))
    env = lambda x: .35 + .65 * np.clip(.62 + .75 * noise3(np.c_[x * 1.5, np.full(len(x), seed * 2.7), 0 * x], seed) + .25 * noise3(np.c_[x * 5, 0 * x, 0 * x], seed + 3), 0, 1)
    n = int(width * 62 * (.4 + .6 * density)) + 4; x = (np.arange(n) + rng.random(n)) / n * width - width / 2; e = env(x); v = rng.random(n) ** 1.6; z = .10 * rng.random(n) - v * drop * .50 * e; y = -.03 - rng.uniform(.0, .17, n) * (1 - .4 * v) * (.5 + .5 * e); O = np.stack([x, y, z], 1); N = unit(np.stack([rng.normal(0, .5, n), np.full(n, -1.), .25 - .4 * v], 1)); D = unit(np.stack([rng.normal(0, .55, n), rng.uniform(-.9, -.3, n), lerp(.45, -.75, v ** .5) + rng.normal(0, .2, n)], 1)); occ = occlusion(O, .11, N); lum = .26 + .44 * (1 - occ) + .16 * (z > 0); pick = rng.random(n) < .6; tn = leaf_tints(rng, lum, WIST, dead=.01); M = frames(O - D * .08, D, N * .8 + UP * .5, rng.uniform(.85, 1.15, n)); p.put('leaf_wisteria', M[pick], tn[pick]); p.put('leaf_wisteria_b', M[~pick], tn[~pick])
    ns = int(width * 5 * density)
    for j in range(ns):
        xx = (j + rng.random()) / ns * width - width / 2; L = rng.uniform(.3, .8) * drop * env(np.array([xx]))[0] + .08; pts = np.array([[xx, -.05, .0], [xx + rng.normal(0, .03), -.11, -.02 - L * .25], [xx + rng.normal(0, .05), -.12, -L * .65], [xx + rng.normal(0, .06), -.11, -L]]); pts = resample(catmull(pts, 4), n=7); p.static.merge(wood(pts, np.linspace(.004, .0016, 7), 'BARK', rgb('#7d7452'), seed + j, 4, mask=.05)); u = np.array([.45, .7, .95]); q = np.stack([np.interp(u, np.linspace(0, 1, 7), pts[:, c]) for c in range(3)], 1); D = unit(np.stack([rng.normal(0, .5, 3), rng.uniform(-.8, -.2, 3), rng.uniform(-.9, -.3, 3)], 1)); p.put('leaf_wisteria_b', frames(q, D, Yn + UP * .4, rng.uniform(.8, 1.05, 3)), leaf_tints(rng, np.array([.5, .6, .72]), WIST))
    if racemes:
        m = int(width * 24 * (.4 + .6 * density)) + 2; nc = max(2, int(width * 3.6)); cx = (np.arange(nc) + .5) / nc * width - width / 2 + rng.normal(0, .05, nc); x = np.clip(cx[rng.integers(nc, size=m)] + rng.normal(0, .07, m), -width / 2, width / 2); e = env(x); O = np.stack([x, -.12 - rng.uniform(0, .14, m), -.04 - rng.random(m) * drop * .30 * e], 1); D = unit(np.stack([rng.normal(0, .07, m), rng.normal(-.05, .06, m), np.full(m, -1.)], 1)); big = rng.random(m) < .6; s = rng.uniform(.8, 1.22, m); c = np.clip(rng.uniform(.92, 1.05, (m, 1)) + rng.normal(0, .025, (m, 3)), 0, 1); A = O + UP * rng.uniform(.03, .07, (m, 1)) + np.stack([0 * x, np.full(m, .03), 0 * x], 1); stems(p, A, O - D * .0, .0018, rgb('#8a9458'), rng)
        for nm, w in (('wisteria_raceme', big), ('wisteria_raceme_s', ~big)): p.put(nm, frames(O[w], D[w], rdir(rng, w.sum()), s[w]), c[w])
    return p


# ---------------------------------------------------------------- POTTED MIX
def potted_mix(seed=1, density=1.0, r=.16):
    """Small kitchen-garden pot (radius r): basil / parsley / rosemary / daisies / trailing ivy, recipe chosen by the seed. Origin = soil."""
    rng = np.random.default_rng(seed * 379 + 10); p = Plant(); k = r / .16; kind = seed % 4
    def spot(n, R=.8, z=0.): a = np.arange(n) * GOLD + rng.uniform(0, 6); q = np.sqrt((np.arange(n) + .5) / n) * r * R; return np.stack([np.cos(a) * q, np.sin(a) * q, np.full(n, z)], 1)
    def tuft(name, n, R, lo, hi, pal, sc, lean=.5, lum=.5):
        O = spot(n, R); O[:, 2] = rng.uniform(lo, hi, n) * k; out = unit(O * [1, 1, 0] + 1e-6); D = unit(UP + out * lean * (np.linalg.norm(O[:, :2], axis=1) / r)[:, None] + rng.normal(0, .14, (n, 3))); oc = occlusion(O, .07 * k, unit(out + UP)); p.put(name, frames(O, D, rdir(rng, n), rng.uniform(.82, 1.15, n) * sc * k), leaf_tints(rng, lum - .18 + .34 * (1 - oc), pal)); return O, D
    if kind == 0:
        O, D = tuft('leaf_basil', int(26 * density) + 3, .85, .03, .16, HERB, 1.05, .7); stems(p, O * [.4, .4, 0], O, .0028, rgb('#93ac5c'), rng)
    elif kind == 1:
        tuft('leaf_parsley', int(15 * density) + 3, .8, .0, .03, HERB, 1.1, .8); O = spot(8, .75); p.put('flower_daisy', frames(O, unit(UP + O * 3 + rng.normal(0, .12, O.shape)), rdir(rng, 8), rng.uniform(.8, 1.15, 8) * k), (1, 1, 1))
    elif kind == 2:
        O, D = tuft('leaf_petunia', int(22 * density) + 3, .8, .0, .07, PETU, 1., 1.0); F = O[:14] + D[:14] * .10 * k; c = np.array([flower_tints(rng, 1, ('#7a4aa6', '#efe7f0', '#c2578f')[i % 3], .05)[0] for i in range(14)]); p.put('flower_petunia', frames(F, unit(D[:14] + rng.normal(0, .35, (14, 3))), rdir(rng, 14), rng.uniform(.8, 1.05, 14) * k), c)
    else:
        m = rosemary(seed + 3, density * .7, .34 * k); p.merge(m, T(.04 * k, .03 * k, 0)); tuft('leaf_basil', 9, .8, .02, .09, HERB, .9, .7)
    for j in range(int(4 * density)): a = j * GOLD * 1.3 + seed; _trail(p, rng, hdir(a) * r * .82, hdir(a), rng.uniform(.10, .24) * k, seed + j, 'leaf_ivy_b', ['#42583a', '#6a824c', '#93a45e'], 0, None, None, 4, .62 * k, .05 * k, stem_c='#7a6f50', r=.002)
    return p


# ---------------------------------------------------------------- GROUND
GROUND_MIX = {'joints': (('grass_a', .46), ('grass_c', .30), ('grass_b', .10), ('weed_plantain', .03), ('weed_dandelion', .04), ('weed_fern', .03), ('moss_patch', .04)),
              'wall': (('grass_b', .34), ('grass_a', .22), ('weed_fern', .14), ('weed_plantain', .10), ('weed_dandelion', .10), ('moss_patch', .10)),
              'grass': (('grass_b', .55), ('grass_a', .40), ('weed_dandelion', .05))}


def ground_tint(rng, n, name):
    """Natural tints for grass / weed / moss instances."""
    return leaf_tints(rng, rng.uniform(.1, .9, n), ['#56682f', '#70823a', '#8f9a48'] if name == 'moss_patch' else GRASS, dv=.08)


def ground_scatter(points, seed=1, mix='joints', scale=1.0, normals=None):
    """Grass tufts, weeds and moss at the given points (n,3). mix: 'joints' | 'wall' | 'grass' or a list of (template, weight). Templates grow along +Z."""
    rng = np.random.default_rng(seed * 383 + 11); p = Plant(); P = np.asarray(points, float).reshape(-1, 3); n = len(P); mx = GROUND_MIX[mix] if isinstance(mix, str) else mix; w = np.array([q[1] for q in mx], float); ch = rng.choice(len(mx), n, p=w / w.sum())
    for i, (nm, _) in enumerate(mx):
        j = np.where(ch == i)[0]
        if not len(j): continue
        a = rng.uniform(0, TAU, len(j)); s = rng.uniform(.7, 1.25, len(j)) * scale; M = np.zeros((len(j), 4, 4)); M[:, 0, 0] = np.cos(a) * s; M[:, 0, 1] = -np.sin(a) * s; M[:, 1, 0] = np.sin(a) * s; M[:, 1, 1] = np.cos(a) * s; M[:, 2, 2] = s * rng.uniform(.85, 1.2, len(j)); M[:, :3, 3] = P[j]; M[:, 3, 3] = 1; p.put(nm, M, ground_tint(rng, len(j), nm))
    return p
