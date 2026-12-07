# -*- coding: utf-8 -*-
"""The whole little planet around the areas: terrain height field, coasts, sea. Planet coordinates (centre at origin,
piazza at +Z). Local flat frame of the piazza: (x, y) at arc distance d from the pole (core.bend).

Layout v2 (3/12/2026, docs/PLANET_LAYOUT.md): the approved planet of the piazza (planet_v1) is kept as it is within
`planet_layout.NEAR` (60 m) of the pole; further out the east cap has gone and the new layout adds Corralejo (an island
with town, dunes, volcanic hills, the islets of Lobos and Lanzarote), four reserved flat squares and land bridges along
the white roads. Same API as before: SEA, ROADS, _caps, height, terrain, sea."""
import math
import numpy as np
from .core import *
from . import planet_layout as L

SEA = -1.6          # sea level relative to the piazza ground
ROADS = L.ROADS     # white roads leaving the piazza (pole chart); first points as in planet_v1

def _caps(D):
    """Land field of the main land (positive inland). As planet_v1 without its east cap (now Corralejo, on its own) and
    without the cap on the far side (it closed the sea north of Corralejo)."""
    c0 = unit(np.array([0, math.sin(math.radians(25)), math.cos(math.radians(25))])); c3 = unit(np.array([-.75, .35, -.45]))
    F = np.max(np.stack([D @ c0 - math.cos(math.radians(66)), D @ c3 - math.cos(math.radians(18))]), 0)
    return F + .055 * fbm(D * 2.6 + 5, 4, 3) + .02 * fbm(D * 9 + 1, 3, 4)

def _height_main(D, R):
    """planet_v1.height without the town plateau (applied last in height())."""
    F = _caps(D)
    land = np.clip((F + .015) / .07, 0, 1); land = land * land * (3 - 2 * land); inland = 1 - np.exp(-np.maximum(F, 0) * 7)
    hills = (2.2 + 3.6 * (fbm(D * 2.1 + 9, 5, 11) * .5 + .5)) * inland + 1.6 * fbm(D * 7 + 2, 4, 12) * inland
    ridge = (1 - np.abs(fbm(D * 3.3 + 4, 4, 13))) ** 3 * 2.6 * inland
    h_land = .35 + hills + ridge; h_sea = SEA - .4 - 5.5 * (1 - land) ** .7
    h = h_sea + (h_land - h_sea) * land
    beach = np.exp(-((F + .002) / .026) ** 2); h = h + (np.clip(h, SEA - .5, SEA + .9) - h) * beach * .85
    return h

def _n2(P, k, seed, off=0.0):
    """2D fbm of local metres (P (n,2)) at frequency k."""
    return fbm(np.c_[P * k + off, np.full(len(P), seed * 1.37)], 4, seed)

# ------------------------------------------------------------------ Corralejo (in its local frame, see planet_layout)
def _beach(sd):
    """Coast profile from the coast line (sd = metres inland, negative = offshore): sea bed, waterline 3 m inside the line, sand."""
    return np.where(sd < 0, SEA - .35 - 4.2 * (1 - np.exp(np.minimum(sd, 0) / 10)), np.minimum(SEA - .35 + .12 * sd, -.1))      # the sand stops rising just under the plain

def dune_field(P):
    """Dune heights (m) at local points P (n,2): transverse ridges across the trade wind from NNE, gentle windward
    slopes and steep lee faces towards SSW, broken by noise. Without the masks (road, coast, edges)."""
    w = unit(np.array([-.34, -.94]))                 # where the wind blows to
    u = (P @ w) / 15.0 + .55 * _n2(P, .045, 61) + .18 * _n2(P, .13, 62)
    f = u - np.floor(u); p = np.where(f < .7, smooth3(f / .7), 1 - smooth3((f - .7) / .3))
    A = (2.4 + 1.5 * _n2(P, .03, 63)) * np.clip(.55 + .7 * _n2(P, .07, 64, 7), .12, 1.25)
    return .15 + A * p

def smooth3(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def spiaggetta(P, h):
    """The old-port beach in front of the north promenade (L.C_SPIAGGETTA): never higher than its profile."""
    c = L.C_SPIAGGETTA; d = P[:, 1] - c['wall']; w2 = (c['top'] - SEA) / c['slope']        # metres from the wall to the waterline
    prof = np.where(d < w2, c['top'] - c['slope'] * d, SEA - c['slope2'] * (d - w2))
    w = smooth3((P[:, 0] - c['x0'] + c['blend']) / c['blend']) * smooth3((c['x1'] + c['blend'] - P[:, 0]) / c['blend']) * smooth3((24 - d) / 8) * (d > -3)
    return h + (np.minimum(h, prof) - h) * w

def corralejo(P):
    """Height (m) of the Corralejo island at local points P (n,2), and a dict of masks (coast distance, town, dunes, hills)."""
    sd = L.poly_sd(P, L.C_COAST); sdT = L.poly_sd(P, L.C_TOWN); sdD = L.poly_sd(P, L.C_DUNES)
    road = L.poly_dist(P, L.C_ROADS['dune_road'][0])
    plain = .3 + .35 * _n2(P, .05, 51) + .12 * _n2(P, .2, 52)
    hills = np.zeros(len(P))
    for (cx, cy), r, H in L.C_HILLS:
        d = np.hypot(P[:, 0] - cx, P[:, 1] - cy) * (1 + .12 * _n2(P, .09, 53, cx)); cone = H * smooth3(1 - d / r) ** .8 - H * .22 * np.exp(-(d / (r * .2)) ** 2)
        hills = np.maximum(hills, cone)
    dm = smooth3(sdD / 8) * smooth3((road - 4.5) / 7) * smooth3((sd - 5) / 10)
    dunes = dune_field(P) * dm
    h_in = np.maximum(np.maximum(plain, hills), plain * (1 - dm) + dunes)
    h_in = h_in + (.05 - h_in) * smooth3(1 - (road - 3.5) / 3.5) * (sdT < 0)      # the road through the dunes is flat
    b = _beach(sd); h = np.where(sd < 0, b, b + (np.maximum(h_in, b) - b) * smooth3((sd - 3) / 9))      # beach first, then the land
    h = spiaggetta(P, h)
    town = smooth3((sdT + 1.2) / 1.2); h = h + (-.05 - h) * town
    return h, dict(sd=sd, town=town, dunes=dm, hills=np.clip(hills / 4, 0, 1))

def _islet(P, c, r, H):
    """Volcanic islet: cone of height H, coast at about 0.92 r, sea shelf around."""
    d = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]); i = SEA - .3 + (H - SEA + .3) * np.clip(1 - d / r, 0, 1) ** 1.4 - H * .25 * np.exp(-(d / (r * .18)) ** 2) * (d < r)
    o = SEA - .3 - 8.0 * (1 - np.exp(-np.maximum(d - r, 0) / 6)); return np.where(d < r, i, o)      # shelf down to below the open sea bed (-7.5)

def islets(P):
    out = np.full(len(P), SEA - 8.3)
    if L.LOBOS is not None:
        (lc, lr, lh) = L.LOBOS
        out = np.maximum(out, _islet(P, lc, lr, lh))
    if L.LANZAROTE is not None:
        (zc, (ax, ay), rot, zh) = L.LANZAROTE
        a = math.radians(rot); q = P - np.array(zc); q = np.c_[q[:, 0] * math.cos(a) + q[:, 1] * math.sin(a), -q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)]
        e = np.hypot(q[:, 0] / ax, q[:, 1] / ay) * ay
        out = np.maximum(out, _islet(np.c_[e, np.zeros(len(e))], (0, 0), ay, zh))
    return out

# ------------------------------------------------------------------ everything together
def _sarc(D, R): return np.arccos(np.clip(D[:, 2], -1, 1)) * R

def height(D, R, masks=False):
    """Ground height (m) above the piazza level for unit directions D (n,3). masks=True also returns region masks."""
    D = np.asarray(D, float); s = _sarc(D, R); h = _height_main(D, R)
    far = smooth3((s - L.NEAR) / 6)                                                # 0 inside NEAR: the approved planet is untouched
    M = dict(corr=np.zeros(len(D)), sand=np.zeros(len(D)), hills=np.zeros(len(D)), town=np.zeros(len(D)), res=np.zeros(len(D)), road=np.zeros(len(D)))
    # land bridges along the white roads (only out of NEAR)
    C = L.chart_of(D); near_roads = s < 150
    if near_roads.any():
        dr = np.full(len(D), 1e9)
        for road in ROADS: dr[near_roads] = np.minimum(dr[near_roads], L.poly_dist(C[near_roads], road))
        bridge = .12 - .3 * np.maximum(dr - 3.2, 0); h = np.maximum(h, h + (bridge - h) * far * (bridge > h)); M['road'] = np.clip(1.6 - dr / 1.15, 0, 1) * far
    # Corralejo
    k = L.arc_to(D, L.CORR.c) < 128
    if k.any():
        P = L.CORR.local_of(D[k]); hc, mk = corralejo(P); hi = islets(P)
        reach = smooth3((mk['sd'] + 45) / 15)                                          # its sea bed reaches 30-45 m offshore
        hc2 = np.maximum(-12 + (hc + 12) * reach, hi); hk = np.maximum(h[k], hc2); f = far[k]; h[k] = h[k] + (hk - h[k]) * f
        M['corr'][k] = np.maximum(smooth3((mk['sd'] + 3) / 3), (hi > SEA - .2)) * f; M['sand'][k] = mk['dunes'] * f; M['hills'][k] = np.maximum(mk['hills'], np.clip((hi - SEA) / 6, 0, 1)) * f; M['town'][k] = mk['town'] * f
        rk = L.poly_dist(P, L.C_ROADS['dune_road'][0]); bridge = .12 - .3 * np.maximum(rk - 4, 0); h[k] = np.maximum(h[k], h[k] + (bridge - h[k]) * f * (bridge > h[k]) * (mk['sd'] < 6))
    # reserved squares: flat at the piazza level, with a walkable border
    for fr in L.RESERVED.values():
        k = L.arc_to(D, fr.c) < 60
        if not k.any(): continue
        P = fr.local_of(D[k]); db = (np.abs(P[:, 0]) ** 6 + np.abs(P[:, 1]) ** 6) ** (1 / 6) - (L.RES_HALF + L.RES_MARGIN)     # rounded square
        m = smooth3(1 - db / 8) * far[k]; shore = h[k] + (np.maximum(h[k], SEA + .4 - .35 * np.maximum(db, 0)) - h[k]) * far[k]; h[k] = shore + (-.05 - shore) * m
        M['res'][k] = np.maximum(M['res'][k], (db < 0) * 1.0)
    town = np.clip((58 - s) / 16, 0, 1); town = town * town * (3 - 2 * town); h = h * (1 - town) + (-.065) * town          # the town plateau of the piazza
    return (h, M) if masks else h

def terrain(R, sub=7, seed=5):
    """Terrain Geo in PLANET coordinates (already bent). Tint: rgb colour variation, a = bare soil / path mask.
    Within NEAR of the pole exactly as planet_v1 (same colours, same fields, same roads)."""
    rng = np.random.default_rng(seed); V, F = ico(1.0, sub); h, MK = height(V, R, masks=True); P = V * (R + h)[:, None]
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
    farm = farm * (1 - MK['res'])                                                    # no fields on the reserved squares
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
    # Corralejo (P0: a planning model in warm greys; sand, rock and the real colours come with portions P1-P2)
    c = MK['corr'][:, None]; sand = np.array([.80, .77, .71]) * (.95 + .06 * n2)[:, None]; rock = np.array([.50, .46, .43]) * (.92 + .1 * n2)[:, None]
    cc = sand * (1 - MK['hills'])[:, None] + rock * MK['hills'][:, None]; col = col * (1 - c) + cc * c; bare = bare * (1 - c[:, 0])
    t = np.c_[np.clip(col, 0, 1), bare]; F4 = np.c_[F, -np.ones(len(F), int)]
    return Geo().add(P, F4, 'GROUND', t, None)

def sea(R, sub=6):
    """Sea sphere with water depth in tint alpha (0 = shore, 1 = 6 m deep)."""
    V, F = ico(1.0, sub); h = height(V, R); depth = np.clip((SEA - h) / 6, 0, 1); keep = (depth > 0)
    Fk = F[keep[F].any(1)]; t = np.c_[np.tile([.2, .45, .5], (len(V), 1)), depth]; return Geo().add(V * (R + SEA), np.c_[Fk, -np.ones(len(Fk), int)], 'WATER', t, None)
