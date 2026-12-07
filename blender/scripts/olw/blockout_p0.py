# -*- coding: utf-8 -*-
"""Portion P0 of Corralejo: the planning model of the planet in grey blocks (docs/PLANET_LAYOUT.md).
Corralejo (its five parts: streets, building volumes, Tapas Oscar, clock tower, roundabout, promenade, dune road with its
posts, stone rings, harbour) and the four reserved squares. Everything is authored flat in the local frame of its area and
bent onto the planet. Material BLOCK (flat grey, tint = colour). Returns (Geo in planet coords, colliders)."""
import math
import numpy as np
from .core import *
from . import planet as PL, planet_layout as L

R = L.R
G_WALL = (.74, .73, .71, 0.); G_LIGHT = (.84, .83, .80, 0.); G_ROAD = (.30, .30, .31, 0.); G_ASPH = (.11, .11, .12, 0.); G_TAPAS = (.86, .80, .70, 0.); G_DARK = (.36, .34, .33, 0.); G_POST = (.45, .40, .35, 0.); G_SLAB = (.60, .59, .57, 0.)

def tz(frame, xy):
    """Terrain height at local points of an area."""
    xy = np.atleast_2d(np.asarray(xy, float)); return PL.height(unit(frame.to_planet(np.c_[xy, np.zeros(len(xy))])), R)

class Out:
    def __init__(s): s.g = Geo(); s.col = []
    def add(s, frame, geo, name=None, hull=False, surf='stone', drape=False, lift=0.0, floor=None):
        """Local geo -> planet. drape: every vertex follows the terrain (+lift; never below `floor` if given); otherwise geo z is absolute (piazza level = 0)."""
        V, F, UV, M, Tn = geo.arrays()
        if not len(F): return
        if drape: V = V.copy(); h = tz(frame, V[:, :2]); V[:, 2] += (h if floor is None else np.maximum(h, floor)) + lift
        P = frame.to_planet(V); s.g.add(P, F, 'BLOCK', Tn, None)
        if name:
            if hull: s.col.append(dict(kind='hull', name=f'hull_{surf}_{name}', pts=P))
            else:
                T = np.concatenate([F[F[:, 3] < 0][:, :3], F[F[:, 3] >= 0][:, [0, 1, 2]], F[F[:, 3] >= 0][:, [0, 2, 3]]]); s.col.append(dict(kind='mesh', name=f'col_{surf}_{name}', pts=P, idx=T))

def outside(line, polys, step=.5):
    """Pieces of a polyline (local) that stay out of the polygons (the places already built for real)."""
    q = resample(np.c_[np.asarray(line, float), np.zeros(len(line))], step=step)[:, :2]; ok = np.ones(len(q), bool)
    for p in polys: ok &= L.poly_sd(q, p) < 0
    out, cur = [], []
    for v, k in zip(q, ok):
        if k: cur.append(v)
        elif cur: out.append(np.array(cur)); cur = []
    if cur: out.append(np.array(cur))
    return [c for c in out if len(c) >= 3]

def strip(line, w, t, z=0.03, n=None):
    """Flat ribbon along a polyline (local), width w, for roads and walks (drape it)."""
    q = np.asarray(line, float)
    for _ in range(3):                                           # round the sharp corners (Chaikin) so that the ribbon does not fold
        if len(q) < 3: break
        a_, b_ = q[:-1], q[1:]; q = np.r_[q[:1], np.stack([a_ * .75 + b_ * .25, a_ * .25 + b_ * .75], 1).reshape(-1, 2), q[-1:]]
    p = resample(np.c_[q, np.zeros(len(q))], step=1.0); xs = np.linspace(w / 2, -w / 2, max(2, int(math.ceil(w / 1.5)) + 1))      # several points across: it follows the planet; faces up
    return sweep([(x, z) for x in xs], p, 'BLOCK', t, caps=False, closed_profile=False)

def slab(w, d, z0, z1, t, step=1.0):
    """Flat slab w x d centred at the origin, top at z1 and sides down to z0, tessellated every `step` m so that it bends with the planet."""
    nx, ny = max(1, int(math.ceil(w / step))), max(1, int(math.ceil(d / step))); X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-d / 2, d / 2, ny + 1), indexing='ij')
    V = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z1)]; idx = np.arange(X.size).reshape(nx + 1, ny + 1); F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    g = Geo().add(V, F, 'BLOCK', np.tile(t, (len(V), 1)), None)
    b = np.r_[idx[:, 0], idx[-1, 1:], idx[-2::-1, -1], idx[0, -2:0:-1]]; B = V[b]; n = len(B); V2 = np.r_[B, np.c_[B[:, :2], np.full(n, z0)]]
    return g.add(V2, np.array([[n + i, n + (i + 1) % n, (i + 1) % n, i] for i in range(n)]), 'BLOCK', np.tile(t, (len(V2), 1)), None)

def build():
    o = Out(); C = L.CORR; rng = np.random.default_rng(7)
    def in_built(xy):
        q = np.atleast_2d(np.asarray(xy, float))
        return any((L.poly_sd(q, poly) >= 0).any() for poly in L.C_BUILT)

    # ---------------- streets, roundabout, promenade (draped on the terrain)
    for n, (line, w) in L.C_ROADS.items():
        for i, piece in enumerate(outside(line, L.C_BUILT)): o.add(C, strip(piece, w, G_ASPH if n == 'dune_road' else G_ROAD), f'p0_{n}' + (f'_{i}' if i else ''), drape=True, lift=.02)
    (cx, cy), ro, ri = L.C_ROUNDABOUT
    if not in_built([(cx, cy)]):
        ring = lathe([(ro, .04), (ri, .04)], 'BLOCK', G_ROAD, n=40); o.add(C, ring.map(lambda V: V + [cx, cy, 0]), 'p0_rotonda', drape=True, lift=.02)
        isl = lathe([(ri, .04), (ri, .22), (0.01, .22)], 'BLOCK', G_LIGHT, n=40); o.add(C, isl.map(lambda V: V + [cx, cy, 0]), drape=True)
    for i, piece in enumerate(outside(L.C_PROMENADE, L.C_BUILT)):
        o.add(C, strip(piece, 6.0, G_LIGHT, z=.06), f'p0_av_maritima_{i}', drape=True, lift=.02, floor=-.05)      # level with the town, over the sea wall
        # sea wall + railing of the promenade, on the sea side (left of the walking direction): from the beach up to the hand rail
        p = resample(np.c_[piece, np.zeros(len(piece))], step=1.0); side = np.cross(np.array([0, 0, 1.0]), unit(np.gradient(p, axis=0)))
        o.add(C, sweep([(-.1, -1.6), (.1, -1.6), (.1, .95), (-.1, .95)], p + side * 3.0, 'BLOCK', G_LIGHT), f'p0_ringhiera_{i}')
    # ---------------- building volumes: along the streets, then the rest of the town plateau
    occ = Occ(L.C_TOWN)
    for n, (line, w) in L.C_ROADS.items():
        if n != 'dune_road': occ.mark_line(line, w / 2 + 1.6)
    for poly in L.C_BUILT: occ.mark_poly(poly, .5)
    occ.mark_line(L.C_PROMENADE, 4.2); occ.mark_disc(L.C_ROUNDABOUT[0], L.C_ROUNDABOUT[1] + 2); occ.mark_disc(L.C_CLOCK, 3.5); occ.mark_disc(L.C_COVE[0], L.C_COVE[1] + 1.5)
    tx, ty = L.C_TAPAS; tapas = [(tx - 4.5, ty - 3.2), (tx + 4.5, ty - 3.2), (tx + 4.5, ty + 3.4), (tx - 4.5, ty + 3.4)]; occ.mark_poly(tapas, 1.2)
    k = 0
    for n, (line, w) in list(L.C_ROADS.items()) + [('paseo', (L.C_PROMENADE, 6.0))]:
        if n == 'dune_road': continue
        q = np.asarray(line, float)
        for a, b in zip(q[:-1], q[1:]):
            d = b - a; Ls = np.linalg.norm(d); u = d / Ls; nrm = np.array([-u[1], u[0]]); t = 1.0
            while t < Ls - 3:
                fw = rng.uniform(6.5, 10.0)
                for sgn in (1, -1):
                    off = w / 2 + 1.8; c0 = a + u * t + nrm * sgn * off
                    for f2, dep in ((fw, rng.uniform(8, 11)), (fw, 6.0), (5.0, 6.0), (3.5, 5.0)):
                        poly = [c0, c0 + u * f2, c0 + u * f2 + nrm * sgn * dep, c0 + nrm * sgn * dep]
                        if occ.free(poly): occ.mark_poly(poly, .3); floors = int(rng.choice([2, 3, 3, 4] if n in ('av_carmen', 'paseo') else [2, 2, 3])); o.add(C, prism(poly, -.5, floors * 3.1 + .4, G_WALL), f'p0_casa{k}', hull=True); k += 1; break
                t += fw + .3
    for sz in (8.0, 5.5, 4.0):                  # filler of the town plateau (P0 only: generic volumes, then smaller ones in the gaps)
        for x in np.arange(-58, 32, sz / 2):
            for y in np.arange(2, 60, sz / 2):
                poly = [(x, y), (x + sz, y), (x + sz, y + sz), (x, y + sz)]
                if occ.free(poly, inside=1.5): occ.mark_poly(poly, 1.2); o.add(C, prism(poly, -.5, float(rng.choice([6.6, 6.6, 9.7])), G_WALL), f'p0_casa{k}', hull=True); k += 1
    if not in_built([(tx, ty)]):
        o.add(C, prism(tapas, -.5, 3.9, G_TAPAS), 'p0_tapas_oscar', hull=True)
        o.add(C, slab(9.0, 3.0, -.3, .1, G_LIGHT).map(lambda V: V + [tx, ty - 4.7, 0]), drape=False)                                  # its terrace on Calle Iglesia
    cx_, cy_ = L.C_CLOCK
    if not in_built([(cx_, cy_)]):
        tower = box(3.2, 3.2, 11.0, 'BLOCK', G_WALL, c=(cx_, cy_, 5.5)); tower.merge(lathe([(2.4, 0), (0.02, 2.6)], 'BLOCK', G_DARK, n=4, a0=math.pi / 4, a1=math.pi / 4 + TAU), T(cx_, cy_, 11.0))
        o.add(C, tower, 'p0_torre_orologio', hull=True)

    if not in_built(L.C_HARBOUR):
        o.add(C, sweep([(-2, -2.5), (2, -2.5), (2, .9), (-2, .9)], resample(np.c_[np.asarray(L.C_HARBOUR, float), np.zeros(len(L.C_HARBOUR))], step=1.5), 'BLOCK', G_LIGHT), 'p0_porto')
    for i, (cx2, cy2) in enumerate([(-28, 73), (-38, 70)]):
        if not in_built([(cx2, cy2)]):
            o.add(C, box(1.6, 1.6, 9, 'BLOCK', G_DARK, c=(cx2, cy2, 4.5)).merge(box(7, 1.0, 1.0, 'BLOCK', G_DARK, c=(1.5, 0, 8.6)), T(cx2, cy2, 0)), f'p0_gru{i}', hull=True)
    # ---------------- the dune road: wooden posts on both edges, every 4 m (skip where P1 built them for real)
    road = resample(np.c_[np.asarray(L.C_ROADS['dune_road'][0], float), np.zeros(len(L.C_ROADS['dune_road'][0]))], step=4.0)
    side = np.cross(np.array([0, 0, 1.0]), unit(np.gradient(road, axis=0)))
    for i, (p_, s_) in enumerate(zip(road[2:-1], side[2:-1])):
        for sg in (1, -1):
            q = p_[:2] + s_[:2] * sg * 4.3
            if in_built([q]): continue
            z = tz(C, q)[0]; o.add(C, box(.13, .13, .75, 'BLOCK', G_POST, c=(q[0], q[1], z + .3)))
    # ---------------- stone rings (about 5 x 5 m, 1 m high, opening to leeward = SSW; skip rings built for real)
    for i, ((x, y), tag) in enumerate(L.C_RINGS):
        if in_built([(x, y)]): continue
        z = tz(C, [(x, y)])[0] - .25; a_open = math.radians(90 - 200); half = math.radians(32)
        for j in range(8):
            a0 = a_open + half + j * (TAU - 2 * half) / 8; a1 = a0 + (TAU - 2 * half) / 8
            prof = [(1.85, 0), (2.5, 0), (2.42, 1.25), (1.95, 1.25), (1.85, 0)]; tc = G_DARK if not tag else (.30, .22, .20, 0.)
            seg = lathe(prof, 'BLOCK', tc, n=4, a0=a0, a1=a1)
            for a_, flip in ((a0, False), (a1, True)):                      # close the ends of the opening
                if (j == 0 and not flip) or (j == 7 and flip):
                    q = np.array([(r_ * math.cos(a_), r_ * math.sin(a_), z_) for r_, z_ in prof[:4]]); f_ = np.array([[0, 1, 2, 3]]); seg.add(q, f_[:, ::-1] if flip else f_, 'BLOCK', np.tile(tc, (4, 1)), None)
            o.add(C, seg.map(lambda V: V + [x, y, z]), f'p0_anello{i}_{j}', hull=True)
    # ---------------- reserved squares: a slab at the piazza level and four corner posts (skip built places like riserva_1 = Roma La Mangiatoia)
    for n, f in L.RESERVED.items():
        if n == 'riserva_1': continue
        hs = L.RES_HALF; o.add(f, slab(2 * hs, 2 * hs, -.5, .1, G_SLAB), f'p0_{n}')
        for sx in (-1, 1):
            for sy in (-1, 1): o.add(f, box(.5, .5, 2.6, 'BLOCK', G_DARK, c=(sx * (hs - .25), sy * (hs - .25), 1.3)), f'p0_{n}_palo{sx}{sy}', hull=True)
    return o

def prism(poly, z0, z1, t):
    """Vertical prism over a convex polygon (local), as a closed Geo."""
    p = np.asarray(poly, float); a = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if a > 0 else p[::-1]; n = len(p)
    V = np.r_[np.c_[p, np.full(n, z0)], np.c_[p, np.full(n, z1)]]; F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    g = Geo().add(V, np.array(F), 'BLOCK', np.tile(t, (len(V), 1)), None); top = earclip(p); g.add(V[n:], np.c_[top, -np.ones(len(top), int)], 'BLOCK', np.tile(t, (n, 1)), None)
    g.add(V[:n], np.c_[top[:, ::-1], -np.ones(len(top), int)], 'BLOCK', np.tile(t, (n, 1)), None); return g

class Occ:
    """Occupancy raster of the town (0.5 m) to place volumes without covering streets or each other."""
    def __init__(s, poly, step=.5):
        s.st = step; s.x0, s.y0 = -70, -10; n = int(150 / step); s.n = n; xs = s.x0 + (np.arange(n) + .5) * step; ys = s.y0 + (np.arange(n) + .5) * step
        X, Y = np.meshgrid(xs, ys, indexing='ij'); s.P = np.c_[X.ravel(), Y.ravel()]; s.sd = L.poly_sd(s.P, poly).reshape(n, n); s.busy = np.zeros((n, n), bool)
    def _cells(s, poly, grow=0.0):
        p = np.asarray(poly, float); lo = ((p.min(0) - grow - [s.x0, s.y0]) / s.st).astype(int).clip(0, s.n - 1); hi = ((p.max(0) + grow - [s.x0, s.y0]) / s.st).astype(int).clip(0, s.n - 1) + 1
        i, j = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]), indexing='ij'); i = i.ravel(); j = j.ravel(); q = s.P.reshape(s.n, s.n, 2)[i, j]
        ins = L.poly_sd(q, p) > -grow; return i[ins], j[ins]
    def free(s, poly, inside=1.0):
        i, j = s._cells(poly); return len(i) > 0 and not s.busy[i, j].any() and (s.sd[i, j] > inside).all()
    def mark_poly(s, poly, grow=0.0): i, j = s._cells(poly, grow); s.busy[i, j] = True
    def mark_line(s, line, r):
        d = L.poly_dist(s.P, line).reshape(s.n, s.n); s.busy |= d < r
    def mark_disc(s, c, r):
        d = np.hypot(s.P[:, 0] - c[0], s.P[:, 1] - c[1]).reshape(s.n, s.n); s.busy |= d < r
