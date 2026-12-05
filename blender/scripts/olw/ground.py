# -*- coding: utf-8 -*-
"""OLW ground: real-geometry stone paving (setts, slabs, curbs), joints, undulation."""
import math
import numpy as np
from .core import *

def undulate(P, amp=.012):
    P = np.asarray(P, float); return amp * noise3(np.c_[P[:, :2] * .42, np.zeros(len(P))], 71) + amp * .5 * noise3(np.c_[P[:, :2] * 1.3, np.zeros(len(P)) + 3], 72)

def in_poly(q, poly):
    q = np.asarray(q, float); poly = np.asarray(poly, float); c = np.zeros(len(q), bool); j = len(poly) - 1
    for i in range(len(poly)):
        a, b = poly[i], poly[j]; m = ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0]); c ^= m; j = i
    return c

def seg_dist(q, a, b):
    q = np.asarray(q, float); a = np.asarray(a, float); d = np.asarray(b, float) - a; t = np.clip(((q - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(q - a - t[:, None] * d, axis=1)

BASALT = [hexc(c) for c in ('#6a645c', '#787065', '#5e5850', '#80756a', '#67645f', '#867b6e', '#5b554e', '#736c62')]
SLAB = [hexc(c) for c in ('#b8ab95', '#a99c88', '#c2b59e', '#9d9382', '#b1a58f')]

def stones(Q, rng, palette, mat='COBBLE', joint=.0065, h=.05, dome=.008, round_=.13, tilt=.010, var=.10, zfn=undulate, dirt=.45, z=0.0, moss=None):
    """Q (n,4,2) CCW cells -> bevelled stones (25 verts, 40 tris each), vectorised."""
    Q = np.asarray(Q, float); n = len(Q)
    if n == 0: return Geo()
    ar = .5 * (Q[..., 0] * np.roll(Q[..., 1], -1, 1) - np.roll(Q[..., 0], -1, 1) * Q[..., 1]).sum(1); Q = np.where((ar > 0)[:, None, None], Q, Q[:, ::-1]); c = Q.mean(1, keepdims=True); e0 = np.roll(Q, -1, 1) - Q; L = np.linalg.norm(e0, axis=2, keepdims=True); sz = np.minimum(L.min(1, keepdims=True), 1.0)
    Q = c + (Q - c) * (1 - 2 * joint / np.maximum(sz, .05)); e0 = np.roll(Q, -1, 1) - Q; e1 = np.roll(Q, 1, 1) - Q; r = round_ * (1 + rng.uniform(-.35, .35, (n, 4, 1))); r = r * np.minimum(1, .2 / np.maximum(sz, .2) + .25)
    O = np.stack([Q + e1 * r, Q + e0 * r], 2).reshape(n, 8, 2); O = O + rng.normal(0, .0035, O.shape)       # 8-gon outline
    cc = O.mean(1, keepdims=True); zc = zfn(np.c_[cc[:, 0], np.zeros(n)]) + rng.normal(0, .0035, n) + z; gx, gy = rng.normal(0, tilt, n), rng.normal(0, tilt, n)
    ring = lambda k, dz: np.concatenate([cc + (O - cc) * k, np.broadcast_to(0, (n, 8, 1))], 2) + np.array([0, 0, 1.0]) * ((zc + dz)[:, None, None] + ((O - cc)[..., :1] * k * gx[:, None, None] + (O - cc)[..., 1:] * k * gy[:, None, None]))
    d = dome * rng.uniform(.6, 1.5, n); s1 = 1 - np.minimum(.012 / np.maximum(sz[:, 0, 0], .05) * 2.2, .25); R0 = ring(1.0, -h * np.ones(n)); R1 = ring(1.0, -.011 * np.ones(n)); R2 = ring(s1[:, None, None], np.zeros(n)); C = np.concatenate([cc, (zc + d)[:, None, None]], 2)
    R3 = ring((s1 * .55)[:, None, None], d * .75); V = np.concatenate([R0, R1, R2, R3, C], 1); m = V.shape[1]; i = np.arange(8); k = (i + 1) % 8; F = []
    for a in (0, 8, 16): F.append(np.stack([a + i, a + k, a + 8 + k, a + 8 + i], 1))
    F = np.concatenate(F); Ft = np.stack([24 + i, 24 + k, np.full(8, 32), np.full(8, -1)], 1); F = np.concatenate([F, Ft]); off = (np.arange(n) * m)[:, None, None]; FF = np.where(F[None] >= 0, F[None] + off, -1).reshape(-1, 4)
    pal = np.array(palette)[:, :3]; col = pal[rng.integers(len(pal), size=n)]; pat = fbm(np.c_[cc[:, 0] * .33, np.zeros(n)], 3, 9); col = col * (1 + rng.normal(0, var, (n, 1)) * .8 + .13 * pat[:, None]) * (1 + rng.normal(0, .012, (n, 3)))
    t = np.empty((n, m, 4)); t[..., :3] = np.clip(col, 0.02, 1)[:, None]; t[..., 3] = .15; t[:, :8, :3] *= .55; t[:, 8:16, :3] *= .80; t[:, :8, 3] = 1; t[:, 8:16, 3] = dirt + .2; t[:, 16:24, 3] = dirt * .55
    if moss is not None: mo = moss(np.c_[cc[:, 0]])[:, None]; g = np.array([.36, .38, .22]); t[:, :16, :3] = t[:, :16, :3] * (1 - .6 * mo[..., None]) + g * .6 * mo[..., None]; t[:, 16:24, :3] = t[:, 16:24, :3] * (1 - .25 * mo[..., None]) + g * .25 * mo[..., None]
    VV = V.reshape(-1, 3); a = rng.uniform(0, TAU, n); o = rng.uniform(0, 8, (n, 1, 2)); P = V[..., :2] - cc; uv = np.stack([P[..., 0] * np.cos(a)[:, None] - P[..., 1] * np.sin(a)[:, None], P[..., 0] * np.sin(a)[:, None] + P[..., 1] * np.cos(a)[:, None]], 2) + o; uv[:, :8] += .03
    return Geo().add(VV, FF, mat, t.reshape(-1, 4), uv.reshape(-1, 2)[np.where(FF >= 0, FF, 0)])

def ring_cells(center, r0, r1, rng, course=.185, lmin=.19, lmax=.36):
    """Concentric courses of setts between two radii."""
    out = []; n = max(1, int(round((r1 - r0) / course))); e = np.linspace(r0, r1, n + 1)
    for k in range(n):
        ra, rb = e[k], e[k + 1]; rm = (ra + rb) / 2; N = max(6, int(TAU * rm / ((lmin + lmax) / 2))); w = rng.uniform(lmin, lmax, N); a = np.r_[0, np.cumsum(w)] / w.sum() * TAU + rng.uniform(0, TAU)
        cs = lambda r, t: np.stack([center[0] + r * np.cos(t), center[1] + r * np.sin(t)], -1); out.append(np.stack([cs(ra, a[:-1]), cs(rb, a[:-1]), cs(rb, a[1:]), cs(ra, a[1:])], 1)[:, [0, 1, 2, 3]])
    return np.concatenate(out)[:, ::-1]

def course_cells(a, b, w0, w1, rng, course=.19, lmin=.19, lmax=.37, bow=.0):
    """Straight/bowed courses across a street: axis a->b, half widths w0..w1 (left,right)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); x = (b - a) / L; y = np.array([-x[1], x[0]]); n = max(1, int(round(L / course))); out = []
    for k in range(n):
        s0, s1 = L * k / n, L * (k + 1) / n; W = w0 + w1; N = max(2, int(W / ((lmin + lmax) / 2))); w = rng.uniform(lmin, lmax, N); e = np.r_[0, np.cumsum(w)] / w.sum() * W - w0
        p = lambda s, t: a + x * (s + bow * (1 - (2 * (t + w0) / W - 1) ** 2))[:, None] + y * t[:, None]; N = len(e) - 1; o = np.ones(N); out.append(np.stack([p(s0 * o, e[:-1]), p(s1 * o, e[:-1]), p(s1 * o, e[1:]), p(s0 * o, e[1:])], 1)[:, ::-1])
    return np.concatenate(out)

def strip_cells(path, w, rng, lmin=.6, lmax=1.15, closed=False):
    """Slabs along a polyline, w wide, centred on it."""
    p = np.asarray(path, float); q = np.r_[p, p[:1]] if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; L = d[-1]; s = [0.0]
    while s[-1] < L - lmin: s.append(min(L, s[-1] + rng.uniform(lmin, lmax)))
    if L - s[-1] > 1e-6: s.append(L) if L - s[-1] > lmin * .6 else s.__setitem__(-1, L)
    s = np.array(s); P = np.stack([np.interp(s, d, q[:, k]) for k in (0, 1)], 1); e = 1e-3; A = np.stack([np.interp(np.clip(s - e, 0, L), d, q[:, k]) for k in (0, 1)], 1); B = np.stack([np.interp(np.clip(s + e, 0, L), d, q[:, k]) for k in (0, 1)], 1); t = unit(B - A); n = np.stack([-t[:, 1], t[:, 0]], 1) * w / 2
    return np.stack([P[:-1] - n[:-1], P[1:] - n[1:], P[1:] + n[1:], P[:-1] + n[:-1]], 1)

def offset_poly(poly, d):
    """Inward offset (d>0) of a polygon given clockwise or CCW (2D, convex-ish)."""
    p = np.asarray(poly, float); area = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); s = 1 if area > 0 else -1; e = unit(np.roll(p, -1, 0) - p); n = np.stack([-e[:, 1], e[:, 0]], 1) * s; n0 = np.roll(n, 1, 0); b = unit(n + n0); k = 1 / np.maximum((b * n).sum(1), .35); return p + b * (d * k)[:, None]

def base_sheet(bounds, step, inside, z, mat, tint_fn, zfn=undulate):
    """Soil/mortar sheet under the stones."""
    x0, y0, x1, y1 = bounds; xs = np.arange(x0, x1 + step, step); ys = np.arange(y0, y1 + step, step); X, Y = np.meshgrid(xs, ys, indexing='ij'); idx = np.arange(X.size).reshape(X.shape); P = np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)]; P[:, 2] = z + zfn(P)
    F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); c = P[F].mean(1); k = inside(c[:, :2]); F = F[k]; u = np.unique(F); l = -np.ones(len(P), int); l[u] = np.arange(len(u)); return Geo().add(P[u], l[F], mat, tint_fn(P[u]), P[:, :2][F])
