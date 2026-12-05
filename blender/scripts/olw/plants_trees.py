# -*- coding: utf-8 -*-
"""Trees and shrubs: lemon, olive, cypress, stone pine, oleander, boxwood."""
import math
import numpy as np
from .core import Geo, TAU, T, Rx, Ry, Rz, hexc, unit, fbm, noise3, catmull, resample, apply, ico
from .plants_core import (Plant, UP, GOLD, rgb, lerp, smooth, sstep, rdir, frames, frame1, wood, wood_skeleton, colonise, pipe_radii, chains, relax, occlusion, leaf_tints, ramp, poisson, farthest)

LEMON = ['#456336', '#6d9044', '#97ac4e', '#c0c45e', '#d2ca70']
OLIVE = ['#3f4a33', '#6d7a55', '#8f9a76', '#aeb490']
CYPRESS = ['#1f2c1a', '#34472a', '#566a38', '#7f8a48']
PINE = ['#28361f', '#465a2c', '#6f8240', '#98a052']
OLEANDER = ['#2c4026', '#4d6a36', '#748a4a', '#a0a85a']
BOX = ['#26381f', '#46602c', '#708640', '#a0a84e']


def crown_points(rng, n, blobs, shell=.55):
    """Random points inside a union of ellipsoids [(centre, radii)], biased to the outside."""
    out = []; vol = np.array([np.prod(b[1]) for b in blobs]); vol = vol ** .8 / (vol ** .8).sum()
    for b, f in zip(blobs, vol):
        m = max(6, int(n * f * 1.1)); d = rdir(rng, m); r = (shell ** 3 + (1 - shell ** 3) * rng.random(m)) ** (1 / 3); out.append(np.asarray(b[0]) + d * r[:, None] * np.asarray(b[1]))
    return np.concatenate(out)


def tips_of(par, n): c = np.bincount(par[par >= 0], minlength=n); return np.where(c == 0)[0]


# ---------------------------------------------------------------- LEMON
def lemon_tree(seed=1, h=1.9, density=1.0, fruits=14):
    """Standard lemon for a pot: bent trunk, airy rounded crown of leaf rosettes, lemons, some blossom. Origin = soil level."""
    rng = np.random.default_rng(seed * 977 + 3); p = Plant(); k = h / 1.9; lean = rng.uniform(0, TAU); ld = np.array([math.cos(lean), math.sin(lean), 0]); sd = np.array([-ld[1], ld[0], 0]); fz = rng.uniform(.36, .41) * h
    ctl = np.array([[0, 0, -.06 * k], [0, 0, 0], *(ld * .055 * k + sd * .02 * k + UP * fz * .3,), *(ld * .02 * k - sd * .05 * k + UP * fz * .64,), *(ld * .085 * k + sd * .01 * k + UP * fz,)])
    tr = resample(catmull(ctl, 10), n=15); P0 = [tr[0]]; par0 = [-1]
    for q in tr[1:]: P0.append(q); par0.append(len(P0) - 2)
    top = len(P0) - 1; nl = rng.integers(4, 6); az0 = rng.uniform(0, TAU)
    for i in range(nl):                                                                     # main limbs
        a = az0 + i * TAU / nl + rng.normal(0, .25); el = rng.uniform(.75, 1.12) if i else 1.32; d = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]); b = top - (i % 3); q = P0[b]; L = rng.uniform(.20, .30) * k; last = b
        for s in range(4): d = unit(d + rng.normal(0, .10, 3) + UP * .05); q = q + d * L / 4; P0.append(q); par0.append(last); last = len(P0) - 1
    c = np.array([tr[-1][0], tr[-1][1], .675 * h]) + ld * .02 * k; R = np.array([.335, .335, .325]) * h; blobs = [(c, R * .8)]
    for i in range(8): a = az0 + .6 + i * 2.399; blobs.append((c + np.array([math.cos(a) * .50, math.sin(a) * .50, -.36 + .12 * i + rng.normal(0, .08)]) * R, R * rng.uniform(.40, .56)))
    blobs.append((c + np.array([rng.normal(0, .12), rng.normal(0, .12), .52]) * R, R * .48)); A = crown_points(rng, int(380 * (.4 + .6 * density)), blobs, .5); A = A[A[:, 2] > fz + .06 * k + .25 * np.maximum(0, .22 * h - np.linalg.norm(A[:, :2] - tr[-1][:2], axis=1))]
    P, par = colonise(A, P0, par0, .052 * k, .5 * k, .085 * k, rng, bias=(0, 0, .10), jitter=.16, iters=60, inertia=.4)
    rad, acc = pipe_radii(par, .0021 * k, .027 * k); wood_skeleton(p.static, P, par, rad, 'BARK', rgb('#6b6150'), seed, gnarl=.16, sides=(3, 14), rmax=.027 * k, tint2=rgb('#66703f'), flare=.55, flare_h=.05 * k, smoothit=2, wl=.09 * k, dec=.009 * k)
    # foliage: rosettes on the tips + shoots below them
    tip = tips_of(par, len(P)); O, D = [], []; lum0 = []
    for i in tip:
        g = par[i]; t = unit(P[i] - P[g]); outw = unit((P[i] - c) / R); O.append(P[i] - t * .01 * k); D.append(unit(t * .55 + outw * .35 + UP * .32 + rng.normal(0, .18, 3))); lum0.append(0.)
        j = i
        for s in range(3):
            j = par[j]
            if j < 0 or acc[j] > 3.5: break
            if rng.random() < (.85 if s == 0 else .5) * density: side = unit(np.cross(t, rdir(rng, 1)[0])); O.append(P[j]); D.append(unit(t * .35 + side * .8 + UP * .25 + outw * .2)); lum0.append(-.12)
    O = np.array(O); D = np.array(D); lum0 = np.array(lum0); out = unit((O - c) / R); e = np.linalg.norm((O - c) / R, axis=1); occ = occlusion(O, .17 * k, out); s = rng.uniform(.82, 1.12, len(O)) * k ** .5
    lum = .20 + .42 * (1 - occ) + .16 * sstep(.5, 1.1, e) + .10 * out[:, 2] + lum0; young = (rng.random(len(O)) < .16) & (occ < .45); lum[young] += .2; s[young] *= .86; tn = leaf_tints(rng, lum, LEMON, dv=.07, dead=.012)
    pick = rng.random(len(O)) < .55; U = unit(UP + .5 * out + rng.normal(0, .25, (len(O), 3))); M = frames(O, D, U, s); p.put('leaf_lemon', M[pick], tn[pick]); p.put('leaf_lemon_b', M[~pick], tn[~pick])
    # water sprouts above the crown
    for i in np.argsort(-O[:, 2])[:max(2, int(5 * density))]:
        d = unit(UP + rng.normal(0, .28, 3)); L = rng.uniform(.05, .12) * k; q = O[i] + d * L; p.static.merge(wood(np.array([O[i], O[i] + d * L * .5 + rng.normal(0, .004, 3), q]), np.array([.0022, .0018, .0012]) * k, 'LEAF', rgb('#7c8a48'), seed, 4)); p.put('leaf_lemon', frame1(q - d * .02, d, rdir(rng, 1)[0], .9 * k ** .5), leaf_tints(rng, np.array([.86]), LEMON)[0])
    # lemons: spread on the outer shell, hanging
    cand = np.where((e > .62) & (out[:, 2] < .62) & (O[:, 2] > fz + .12 * k) & (np.linalg.norm(O[:, :2] - c[:2], axis=1) > .15 * h))[0]
    if len(cand) and fruits:
        sel = cand[farthest(rng, O[cand] * [1, 1, 1.15], int(round(fruits * (.5 + .5 * density))))]; extra = sel[rng.random(len(sel)) < .22]; sel = np.r_[sel, extra]; off = np.zeros((len(sel), 3)); off[len(sel) - len(extra):] = rng.normal(0, .035, (len(extra), 3)) * k
        base = O[sel] + out[sel] * .045 * k + off; dr = unit(-UP + .22 * out[sel] + rng.normal(0, .12, (len(sel), 3))); drop = rng.uniform(.03, .07, len(sel)) * k; q = base + dr * drop[:, None]
        for a, b in zip(base, q): p.static.merge(wood(np.array([a, (a + b) / 2 + rng.normal(0, .004, 3), b]), np.array([.0018, .0018, .0022]) * k, 'LEAF', rgb('#6f7a40'), 0, 4, cap=False))
        g = rng.random(len(sel)); ft = np.where((g < .2)[:, None], np.array([[.80, .96, .62]]), 1.) * rng.uniform(.92, 1., (len(sel), 1)); p.put('fruit_lemon', frames(q, dr, rdir(rng, len(sel)), rng.uniform(.95, 1.25, len(sel)) * k ** .4), ft)
    bl = np.where((e > .75) & (occ < .5))[0]
    if len(bl): bl = rng.choice(bl, min(len(bl), int(9 * density)), replace=False); p.put('blossom_citrus', frames(O[bl] + D[bl] * .07 * k, unit(out[bl] + .4 * UP + rng.normal(0, .3, (len(bl), 3))), rdir(rng, len(bl)), .95), (1, 1, 1))
    return p
