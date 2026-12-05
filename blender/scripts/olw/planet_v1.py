# -*- coding: utf-8 -*-
"""FROZEN COPY of planet.py as approved with the piazza (3/12/2026): used only to know the old terrain (trees, bake reuse). Do not edit.
The whole little planet around the town: terrain height field, coast, sea. Planet coordinates (centre at origin, piazza at +Z).
Local flat frame of the piazza: (x, y) at arc distance d from the pole (core.bend)."""
import math
import numpy as np
from .core import *

SEA = -1.6          # sea level relative to the piazza ground
ROADS = [[(-3.2, 33), (-6, 48), (-14, 70), (-30, 98), (-38, 128)], [(4.6, -33), (6, -48), (12, -62), (24, -74)], [(-24, 1.8), (-44, 0), (-70, 9), (-96, 26)], [(24, 1.6), (44, 3), (70, -4), (100, -18)], [(-44, 0), (-56, -26), (-62, -54)]]
def _caps(D):
    c0 = unit(np.array([0, math.sin(math.radians(25)), math.cos(math.radians(25))])); c1 = unit(np.array([math.cos(math.radians(-12)), math.sin(math.radians(-12)), .12])); c2 = unit(np.array([.15, -.35, -.92])); c3 = unit(np.array([-.75, .35, -.45]))
    F = np.max(np.stack([D @ c0 - math.cos(math.radians(66)), D @ c1 - math.cos(math.radians(30)), D @ c2 - math.cos(math.radians(26)), D @ c3 - math.cos(math.radians(18))]), 0)
    return F + .055 * fbm(D * 2.6 + 5, 4, 3) + .02 * fbm(D * 9 + 1, 3, 4)

def height(D, R):
    """Ground height (m) above the piazza level for unit directions D (n,3)."""
    D = np.asarray(D, float); s = np.arccos(np.clip(D[:, 2], -1, 1)) * R; F = _caps(D)
    land = np.clip((F + .015) / .07, 0, 1); land = land * land * (3 - 2 * land); inland = 1 - np.exp(-np.maximum(F, 0) * 7)
    hills = (2.2 + 3.6 * (fbm(D * 2.1 + 9, 5, 11) * .5 + .5)) * inland + 1.6 * fbm(D * 7 + 2, 4, 12) * inland
    ridge = (1 - np.abs(fbm(D * 3.3 + 4, 4, 13))) ** 3 * 2.6 * inland
    h_land = .35 + hills + ridge; h_sea = SEA - .4 - 5.5 * (1 - land) ** .7
    h = h_sea + (h_land - h_sea) * land
    beach = np.exp(-((F + .002) / .026) ** 2); h = h + (np.clip(h, SEA - .5, SEA + .9) - h) * beach * .85                      # gentle beaches along the coast
    town = np.clip((58 - s) / 16, 0, 1); town = town * town * (3 - 2 * town); h = h * (1 - town) + (-.065) * town          # the town plateau
    return h

def terrain(R, sub=7, seed=5):
    """Terrain Geo in PLANET coordinates (already bent). Tint: rgb colour variation, a = bare soil / path mask."""
    rng = np.random.default_rng(seed); V, F = ico(1.0, sub); h = height(V, R); P = V * (R + h)[:, None]
    n1 = fbm(V * 6 + 3, 4, 21); n2 = fbm(V * 17 + 1, 3, 22); s = np.arccos(np.clip(V[:, 2], -1, 1)) * R
    dry = np.clip(.5 + .5 * n1, 0, 1); col = np.array([.58, .66, .40]) * (1 - dry)[:, None] + np.array([.78, .70, .46]) * dry[:, None]; col *= (.9 + .12 * n2)[:, None]
    # patchwork of fields (spherical Voronoi), never on the town plateau or near the coast
    S = unit(rng.normal(size=(420, 3))); FIELD = np.array([hexc(c)[:3] for c in ('#c9b26a', '#d6bf7c', '#8e9c55', '#a3aa62', '#a8875e', '#b59a70', '#7f8f4e', '#c4a46c', '#9a8fa8', '#b8b06e')])
    pick = rng.integers(len(FIELD), size=len(S)); best = np.full(len(V), -2.0); second = np.full(len(V), -2.0); idx = np.zeros(len(V), int)
    for k in range(0, len(S), 60):
        d = V @ S[k:k + 60].T
        for j in range(d.shape[1]):
            v = d[:, j]; up1 = v > best; second = np.where(up1, best, np.maximum(second, v)); idx = np.where(up1, k + j, idx); best = np.maximum(best, v)
    edge = np.clip((best - second) * R / 1.2, 0, 1); Fc = _caps(V); farm = np.clip((s - 52) / 10, 0, 1) * np.clip((Fc - .06) / .05, 0, 1) * (rng.random(len(S))[idx] < .78)
    fc = FIELD[pick[idx]] * (.92 + .1 * n2)[:, None]; col = col * (1 - farm * edge)[:, None] + fc * (farm * edge)[:, None]; hedge = farm * (1 - edge)
    col = col * (1 - .45 * hedge)[:, None]
    bare = np.clip(.10 + .45 * n2 + .35 * np.exp(-((s - 40) / 5) ** 2), 0, 1) * (h > SEA + .6)
    # white roads leaving the town
    P2 = np.c_[V[:, :2] / np.maximum(np.linalg.norm(V[:, :2], axis=1, keepdims=True), 1e-9) * (np.arccos(np.clip(V[:, 2], -1, 1)) * R)[:, None]]
    for road in ROADS:
        q = np.array(road, float); dmin = np.full(len(V), 1e9)
        for a, b in zip(q[:-1], q[1:]):
            ab = b - a; t = np.clip(((P2 - a) @ ab) / (ab @ ab), 0, 1); dmin = np.minimum(dmin, np.linalg.norm(P2 - a - t[:, None] * ab, axis=1))
        rd = np.clip(1.6 - dmin / 1.15, 0, 1) * (s < 160) * (h > SEA + .3); bare = np.maximum(bare, rd); col = col * (1 - rd)[:, None] + np.array([.86, .80, .66]) * rd[:, None]
    t = np.c_[np.clip(col, 0, 1), bare]; F4 = np.c_[F, -np.ones(len(F), int)]
    return Geo().add(P, F4, 'GROUND', t, None)

def sea(R, sub=6):
    """Sea sphere with water depth in tint alpha (0 = shore, 1 = 6 m deep)."""
    V, F = ico(1.0, sub); h = height(V, R); depth = np.clip((SEA - h) / 6, 0, 1); keep = (depth > 0)
    Fk = F[keep[F].any(1)]; t = np.c_[np.tile([.2, .45, .5], (len(V), 1)), depth]; return Geo().add(V * (R + SEA), np.c_[Fk, -np.ones(len(Fk), int)], 'WATER', t, None)
