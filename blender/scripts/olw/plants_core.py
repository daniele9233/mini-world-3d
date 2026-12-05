# -*- coding: utf-8 -*-
"""Vegetation toolbox (numpy only, no bpy): Plant container, vectorised frames, leaf / petal meshes, template builder,
woody tubes with grain-aligned UVs, skeleton growth (space colonisation, wall routing), foliage occlusion and tints.
Used by plants_templates / plants_trees / plants_pots / plants_climb. Public API is in plants.py."""
import math, heapq
import numpy as np
from .core import Geo, Instances, TAU, hexc, unit, noise3, fbm, apply, frames_along, catmull, resample, ico

UP = np.array([0.0, 0.0, 1.0])
GOLD = math.pi * (3 - 5 ** .5)
TILE = {'BARK': 1 / 1.2, 'BARKPINE': 1 / .9, 'BARKOLIVE': 1.0}


def rgb(h): return np.array(hexc(h)[:3])
def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def sstep(a, b, x): return smooth((np.asarray(x, float) - a) / (b - a + 1e-12))
def rdir(rng, n): return unit(rng.normal(size=(n, 3)))


# ---------------------------------------------------------------- plant container
class Plant:
    """static: Geo (wood, stems, agave leaves...). inst: dict template name -> Instances (shared templates)."""
    def __init__(self):
        self.static = Geo(); self.inst = {}

    def put(self, name, M, tint=(1., 1., 1.)):
        """Add instances of template `name`: M (4,4) or (n,4,4); tint (3|4,) or (n,3|4) sRGB."""
        from .plants_templates import TEMPLATES
        M = np.asarray(M, float); M = M[None] if M.ndim == 2 else M
        if len(M) == 0: return self
        t = np.atleast_2d(np.asarray(tint, float)); t = np.broadcast_to(t, (len(M), t.shape[1]))
        if t.shape[1] == 3: t = np.c_[t, np.zeros(len(t))]
        if name not in self.inst: self.inst[name] = Instances(name, TEMPLATES[name])
        self.inst[name].put_many(list(M), np.clip(t, 0, 1).tolist()); return self

    def merge(self, other, matrix=None):
        """Append another plant (transformed by the 4x4 matrix)."""
        m = np.eye(4) if matrix is None else np.asarray(matrix, float)
        self.static.merge(other.static, m if matrix is not None else None)
        for k, i in other.inst.items():
            if k not in self.inst: self.inst[k] = Instances(k, i.template)
            if len(i): self.inst[k].put_many(list(m @ np.asarray(i.m)) if matrix is not None else i.m, i.t)
        return self

    def placed(self, matrix):
        """Transformed copy."""
        return Plant().merge(self, matrix)

    def counts(self): return {k: len(i) for k, i in self.inst.items()}
    def ninst(self): return sum(len(i) for i in self.inst.values())
    def tris(self): return self.static.tris() + sum(len(i) * i.template.tris() for i in self.inst.values())
    def report(self): return f'static {self.static.tris()} | inst {self.ninst()} {self.counts()} | total {self.tris()} tris'

    def flat(self):
        """Everything baked in one Geo (tests, far LOD, collision)."""
        g = Geo().merge(self.static)
        for i in self.inst.values(): g.merge(flatten(i))
        return g


def flatten(inst):
    """Instances -> one Geo (tint = template tint x instance tint, mask from the template)."""
    g = Geo()
    if not len(inst): return g
    V, F, UV, M, Tn = inst.template.arrays(); m = np.asarray(inst.m); t = np.asarray(inst.t); n = len(m); nv = len(V)
    P = (np.einsum('nij,vj->nvi', m[:, :3, :3], V) + m[:, None, :3, 3]).reshape(-1, 3)
    FF = (np.where(F[None] >= 0, F[None] + (np.arange(n) * nv)[:, None, None], -1)).reshape(-1, 4)
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    C = srgb(lin(Tn[None, :, :3]) * lin(t[:, None, :3])).reshape(-1, 3); A = np.tile(Tn[:, 3], n)
    g.V.append(P); g.F.append(FF); g.UV.append(np.tile(UV, (n, 1, 1))); g.M.append(np.tile(M, n)); g.T.append(np.c_[C, A]); g.nv = len(P); return g


# ---------------------------------------------------------------- vectorised frames
def frames(O, D, U=UP, s=1.0):
    """(n,4,4): origin O, +Y along D, +Z as close as possible to U, scale s: scalar, (n,) or (n,3)."""
    O = np.asarray(O, float).reshape(-1, 3); n = len(O); D = unit(np.broadcast_to(np.asarray(D, float), (n, 3))); U = np.broadcast_to(np.asarray(U, float), (n, 3))
    X = np.cross(D, U); bad = np.linalg.norm(X, axis=1) < 1e-4
    if bad.any():
        alt = np.where(np.abs(D[:, :1]) < .8, np.array([[1., 0, 0]]), np.array([[0., 1, 0]])); X[bad] = np.cross(D[bad], alt[bad])
    X = unit(X); Z = np.cross(X, D); s = np.asarray(s, float)
    s = np.full((n, 3), float(s)) if s.ndim == 0 else (np.repeat(s[:, None], 3, 1) if s.ndim == 1 else s)
    M = np.zeros((n, 4, 4)); M[:, :3, 0] = X * s[:, :1]; M[:, :3, 1] = D * s[:, 1:2]; M[:, :3, 2] = Z * s[:, 2:]; M[:, :3, 3] = O; M[:, 3, 3] = 1; return M


def frame1(o, d, u=UP, s=1.0): return frames(np.asarray(o, float)[None], np.asarray(d, float)[None], np.asarray(u, float)[None], s)[0]


# ---------------------------------------------------------------- leaf meshes -> (V, F, T) with T = relative rgb + flexibility 0..1
def leaf_mesh(L=1., W=.4, prof=((.25, .75), (.52, 1.), (.8, .6)), fold=.22, bend=.5, twist=0., wave=0., mid=1., edge=.86, basec=(.86, .9, .78), tipc=(1., 1., .84), base_w=0., rng=None, bend0=0.):
    """Leaf folded along the midrib (4 + 4*(k-1) tris). Stem at origin, along +Y, upper side +Z, bends towards -Z.
    prof: (t, relative half width) of the inner stations. base_w: relative width at the base (0 = pointed)."""
    k = len(prof); tt = np.r_[0, [p[0] for p in prof], 1]; w = np.r_[base_w, [p[1] for p in prof], 0.] * W / 2
    f = np.linspace(0, 1, 25); th = bend0 + bend * f ** 1.15; y = np.r_[0, np.cumsum((np.cos(th[1:]) + np.cos(th[:-1])) / 2)] / 24; z = -np.r_[0, np.cumsum((np.sin(th[1:]) + np.sin(th[:-1])) / 2)] / 24
    my = np.interp(tt, f, y) * L; mz = np.interp(tt, f, z) * L; a = np.interp(tt, f, th); N = np.c_[0 * a, np.sin(a), np.cos(a)]; X = np.tile([1., 0, 0], (k + 2, 1)); tw = twist * tt
    Tn = np.c_[0 * a, np.cos(a), -np.sin(a)]; B = X * np.cos(tw)[:, None] + N * np.sin(tw)[:, None]; N = np.cross(B, Tn)
    M = np.c_[0 * my, my, mz]; fo = fold * np.ones(k + 2); wl = wr = 0.
    if wave and rng is not None: wl = rng.normal(0, wave, k + 2) * W; wr = rng.normal(0, wave, k + 2) * W
    L_ = M - B * (w * np.cos(fo))[:, None] + N * (w * np.sin(fo) + wl)[:, None]; R_ = M + B * (w * np.cos(fo))[:, None] + N * (w * np.sin(fo) + wr)[:, None]
    V = [M[0]]; col = [np.array([*basec, 0.])]; F = []; mc = np.array([mid, mid, mid]); ec = np.array([edge, edge, edge]); tc = np.asarray(tipc); bc = np.asarray(basec)
    for i in range(1, k + 1):
        t = tt[i]; g = smooth(t / .35); cM = lerp(bc, mc, g) * lerp(np.ones(3), tc / max(tc.max(), 1e-6), smooth((t - .55) / .45)); cE = cM * ec
        V += [L_[i], M[i], R_[i]]; col += [np.r_[cE, min(1, t * 1.05)], np.r_[cM, t], np.r_[cE, min(1, t * 1.05)]]
    V.append(M[-1]); col.append(np.r_[tc, 1.]); q = lambda i: 1 + 3 * (i - 1)      # q(i) = index of L at station i
    F += [[0, q(1) + 2, q(1) + 1, -1], [0, q(1) + 1, q(1), -1]]
    for i in range(1, k): a0, b0 = q(i), q(i + 1); F += [[a0 + 1, a0 + 2, b0 + 2, b0 + 1], [a0, a0 + 1, b0 + 1, b0]]
    e = q(k); tip = len(V) - 1; F += [[e + 1, e + 2, tip, -1], [e, e + 1, tip, -1]]
    return np.array(V), np.array(F), np.clip(np.array(col), 0, 1)


def blade_mesh(L=1., W=.05, bend=.4, k=2, fold=0., mid=1., tipc=(1., 1., .8), basec=(.75, .8, .7), bend0=0.):
    """Grass blade / needle: tapered strip (2k-1 tris), optionally V-folded (k=1 gives a single triangle)."""
    tt = np.linspace(0, 1, k + 1); f = np.linspace(0, 1, 17); th = bend0 + bend * f ** 1.4; y = np.r_[0, np.cumsum((np.cos(th[1:]) + np.cos(th[:-1])) / 2)] / 16; z = -np.r_[0, np.cumsum((np.sin(th[1:]) + np.sin(th[:-1])) / 2)] / 16
    my = np.interp(tt, f, y) * L; mz = np.interp(tt, f, z) * L; w = W / 2 * (1 - tt ** 1.6); V = []; C = []; F = []
    for i in range(k): c = lerp(np.asarray(basec), np.ones(3) * mid, tt[i]); V += [[-w[i], my[i], mz[i]], [w[i], my[i], mz[i]]]; C += [np.r_[c, tt[i]]] * 2
    V.append([0, my[-1], mz[-1]]); C.append(np.r_[tipc, 1.])
    for i in range(k - 1): F.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
    F.append([2 * k - 2, 2 * k - 1, 2 * k, -1]); return np.array(V, float), np.array(F), np.clip(np.array(C), 0, 1)


def kite_mesh(L=1., W=.3, wpos=.45, lift=.08, basec=(.8, .84, .74), midc=1., tipc=(1., 1., .9), flexm=.5, skew=0.):
    """Cheapest leaf: 2 triangles bent across the middle (base, left, right, tip). lift>0 = convex upper side."""
    V = np.array([[0, 0, 0], [-W / 2, (wpos - skew) * L, lift * L], [W / 2, (wpos + skew) * L, lift * L], [0, L, 0]]); m = np.ones(3) * midc
    return V, np.array([[0, 2, 1, -1], [1, 2, 3, -1]]), np.clip(np.array([[*basec, 0.], [*m, flexm], [*m, flexm], [*tipc, 1.]]), 0, 1)


def lobed_mesh(pts, hub=(0, .12), L=1., cup=.15, droop=.25, vein=.05, hubc=1., edgec=.86, tipc=(1., 1., .88), basec=None, ridge=None):
    """Leaf from an outline (polar list of (angle deg from +Y, radius, is_tip)), fan from a hub. z: cup up at the borders, droop of the tip, veins raised."""
    P = np.array([[math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r] for a, r, *_ in pts]); tip = np.array([bool(p[2]) if len(p) > 2 else False for p in pts])
    h = np.asarray(hub, float); Q = np.r_[h[None], P + h]; r = np.linalg.norm(Q - h, axis=1); rm = r.max()
    z = cup * (r / rm) ** 1.5 * rm - droop * np.maximum(Q[:, 1] - h[1], 0) ** 2; z[1:] += np.where(tip, vein, -vein) * r[1:]
    V = np.c_[Q, z] * L; n = len(P); F = [[0, 1 + (i + 1) % n, 1 + i, -1] for i in range(n)]
    c = np.ones((n + 1, 3)); c[0] = hubc if basec is None else basec; c[1:] = np.where(tip[:, None], np.asarray(tipc), edgec); fl = np.clip(np.linalg.norm(Q, axis=1) / (np.linalg.norm(Q, axis=1).max()), 0, 1)
    return V, np.array(F), np.clip(np.c_[c, fl], 0, 1)


def petal_mesh(L=1., W=.7, bend=-.5, fold=.15, notch=0., k=1, cw=(.55, 1.), c0=(.85, .85, .85), c1=(1., 1., 1.), bend0=0.):
    """Petal: 5-gon (3 tris, k=1) or with a midrib (6 tris, k=2). bend<0 curls up (cup), >0 curls back."""
    th = bend0; y1 = .5; a1 = bend0 + bend * .5; a2 = bend0 + bend
    p1 = np.array([0, math.cos(a1) * .55, -math.sin(a1) * .55]); p2 = p1 + np.array([0, math.cos(a2) * .45, -math.sin(a2) * .45]); n1 = np.array([0, math.sin(a1), math.cos(a1)]); n2 = np.array([0, math.sin(a2), math.cos(a2)])
    hw = W / L / 2; x = np.array([1., 0, 0]); c0 = np.asarray(c0); c1 = np.asarray(c1); cm = lerp(c0, c1, .7)
    a, b = p1 - x * hw + n1 * hw * fold, p1 + x * hw + n1 * hw * fold; c, d = p2 - x * hw * cw[0] + n2 * hw * fold * .6, p2 + x * hw * cw[0] + n2 * hw * fold * .6
    if k == 1:
        V = np.array([[0, 0, 0], a, b, d, c]); F = [[0, 2, 1, -1], [1, 2, 3, 4]]; C = np.array([[*c0, 0], [*cm, .5], [*cm, .5], [*c1, 1], [*c1, 1]])
    else:
        e = p2 + np.array([0, math.cos(a2), -math.sin(a2)]) * (.06 - notch); V = np.array([[0, 0, 0], a, p1, b, d, e, c]); F = [[0, 3, 2, -1], [0, 2, 1, -1], [2, 3, 4, 5], [1, 2, 5, 6]]
        C = np.array([[*c0, 0], [*cm, .5], [*lerp(c0, c1, .5), .5], [*cm, .5], [*c1, 1], [*c1, 1], [*c1, 1]])
    V = V * L; return V, np.array(F), np.clip(C, 0, 1)


# ---------------------------------------------------------------- template builder
class Tpl:
    """Accumulates parts of one template. Colours are RELATIVE (the instance tint multiplies them) unless you want fixed ones."""
    def __init__(self, mat='LEAF'): self.g = Geo(); self.mat = mat

    def add(self, mesh, m=None, tint=(1., 1., 1.), flex=(0., 1.), mat=None):
        V, F, C = mesh; V = V if m is None else apply(np.asarray(m), V); c = C.copy(); c[:, :3] = np.clip(c[:, :3] * np.asarray(tint)[:3], 0, 1); c[:, 3] = np.clip(flex[0] + (flex[1] - flex[0]) * c[:, 3], 0, 1)
        self.g.add(V, F, mat or self.mat, c); return self

    def stick(self, pts, r, tint=(.6, .55, .4), sides=3, flex=(0., .3), mat=None, tip=True):
        """Thin stem along pts, r scalar / per point; last point collapses to a tip when tip=True."""
        p = np.asarray(pts, float); k = len(p); r = np.broadcast_to(np.asarray(r, float), (k,)); t, N, B = frames_along(p); a = np.linspace(0, TAU, sides, endpoint=False); kk = k - 1 if tip else k
        R = p[:kk, None] + (np.cos(a)[None, :, None] * N[:kk, None] + np.sin(a)[None, :, None] * B[:kk, None]) * r[:kk, None, None]; V = R.reshape(-1, 3); F = []
        for i in range(kk - 1):
            for j in range(sides): j2 = (j + 1) % sides; F.append([i * sides + j2, (i + 1) * sides + j2, (i + 1) * sides + j, i * sides + j])
        fl = np.repeat(np.linspace(flex[0], flex[1], k)[:kk], sides)
        if tip:
            V = np.r_[V, p[-1:]]; o = (kk - 1) * sides; F += [[o + (j + 1) % sides, len(V) - 1, o + j, -1] for j in range(sides)]; fl = np.r_[fl, flex[1]]
        tn = np.asarray(tint, float); tn = np.tile(tn[:3], (len(V), 1)); self.g.add(V, np.array(F), mat or self.mat, np.c_[tn, fl]); return self

    def blob(self, r, scale=(1, 1, 1), c=(0, 0, 0), tint=(1, 1, 1), sub=0, flex=1., mat=None, axis=None):
        V, F = ico(1., sub); V = V * r * np.asarray(scale)
        if axis is not None: V = apply(axis, V)
        self.g.add(V + np.asarray(c), F, mat or self.mat, np.r_[np.asarray(tint, float)[:3], flex]); return self


def whorl(rng, n, y0, y1, open0, open1, L0, L1, up_bias=.35, start=0., ang=GOLD, jit=.12):
    """Leaf frames around a twig along +Y: yields (matrix, t, length). open = angle from the twig axis (radians)."""
    out = []
    for i in range(n):
        t = i / max(n - 1, 1); e = lerp(open0, open1, t) + rng.normal(0, jit); a = start + i * ang + rng.normal(0, jit * 1.5); rad = np.array([math.cos(a), 0, math.sin(a)]); d = math.cos(e) * np.array([0, 1., 0]) + math.sin(e) * rad
        nrm = np.array([0, 1., 0]) - d * d[1]; nrm = unit(unit(nrm) + up_bias * np.array([0, 0, 1.])); L = lerp(L0, L1, t) * (1 + rng.normal(0, .08)); out.append((frame1([0, lerp(y0, y1, t), 0], d, nrm, 1.), t, L))
    return out


# ---------------------------------------------------------------- wood
def wood(path, radii, mat='BARK', tint=(.4, .35, .3), seed=0, sides=8, gnarl=0., wl=.25, lobes=0, lobe_amp=0., twist=0., flare=0., flare_h=.15, flare_lobes=5, cap=True, along=1., mask=0., tint2=None, knots=(), fr=None, s0=0., cap0=False):
    """Woody tube: radial noise (gnarl = relative amplitude), twisted lobes, root flare, grain along the path, seamless UVs.
    knots: list of (arc fraction, angle, relative size). gnarl / lobe_amp: scalar or per ring. fr / s0: frames and arc offset (continuity)."""
    p = np.asarray(path, float); k = len(p); r = np.broadcast_to(np.asarray(radii, float), (k,)).copy(); t, N, B = frames_along(p) if fr is None else fr; s = s0 + np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    a = np.linspace(0, TAU, sides, endpoint=False); Ca, Sa = np.cos(a), np.sin(a); m = np.ones((k, sides)); col = lambda x: np.asarray(x, float).reshape(-1, 1) if np.ndim(x) else x
    if np.any(gnarl):
        q = np.stack([np.broadcast_to(Ca[None], (k, sides)) * 1.1, np.broadcast_to(Sa[None], (k, sides)) * 1.1, np.broadcast_to((s / wl)[:, None], (k, sides))], 2).reshape(-1, 3); m += col(gnarl) * fbm(q, 3, seed).reshape(k, sides) * 1.5
    if lobes: m += col(lobe_amp) * np.cos(lobes * (a[None] + twist * s[:, None]) + seed) + col(lobe_amp) * .5 * np.cos((lobes + 2) * (a[None] - .6 * twist * s[:, None]) + seed * 1.7)
    if flare:
        f = np.exp(-(s - s0) / flare_h); m += flare * f[:, None] * (1 + .45 * np.cos(flare_lobes * a[None] + seed) + .25 * np.cos((flare_lobes - 2) * a[None] + seed * 2.1))
    for fk, ang, sz in knots:
        sk = lerp(s[0], s[-1], fk); d2 = ((s - sk)[:, None] / (np.interp(sk, s, r) * 1.3)) ** 2 + (np.angle(np.exp(1j * (a[None] - ang))) / .55) ** 2; m += sz * np.exp(-d2 * 1.4)
    P = p[:, None] + (Ca[None, :, None] * N[:, None] + Sa[None, :, None] * B[:, None]) * (r[:, None] * m)[..., None]
    idx = np.arange(k * sides).reshape(k, sides); A, J = np.meshgrid(np.arange(k - 1), np.arange(sides), indexing='ij'); A = A.ravel(); J = J.ravel(); J2 = (J + 1) % sides; F = np.stack([idx[A, J2], idx[A + 1, J2], idx[A + 1, J], idx[A, J]], 1)
    per = TILE.get(mat, 1.); circ = TAU * np.median(r); nt = max(1, int(round(circ / per))); sq = along * min(3., max(1., (nt * per / max(circ, 1e-4)) ** .5)); u = nt * per / sides; v = s * sq
    UV = np.stack([np.stack([(J + 1) * u, v[A]], 1), np.stack([(J + 1) * u, v[A + 1]], 1), np.stack([J * u, v[A + 1]], 1), np.stack([J * u, v[A]], 1)], 1)
    tn = np.asarray(tint, float)[:3]; tb = tn if tint2 is None else np.asarray(tint2, float)[:3]; shade = np.clip(1 + (m - m.mean(1, keepdims=True)) * 1.1, .55, 1.25); c = lerp(tn, tb, np.linspace(0, 1, k)[:, None])[:, None] * shade[..., None]
    g = Geo().add(P.reshape(-1, 3), F, mat, np.c_[np.clip(c.reshape(-1, 3), 0, 1), np.full(k * sides, mask)], UV)
    if cap: g.add(np.r_[P[-1], (p[-1] + t[-1] * r[-1] * .7)[None]], [[(j + 1) % sides, sides, j] for j in range(sides)], mat, np.r_[np.clip(c[-1, 0], 0, 1), mask])
    if cap0: g.add(np.r_[P[0], (p[0] - t[0] * r[0] * .4)[None]], [[j, sides, (j + 1) % sides] for j in range(sides)], mat, np.r_[np.clip(c[0, 0], 0, 1), mask])
    return g


# ---------------------------------------------------------------- skeletons
def colonise(A, P0, par0, step, infl, kill, rng, bias=(0, 0, 0), jitter=.12, iters=160, maxn=3000, inertia=.25):
    """Space colonisation. A attractors (n,3); P0/par0 initial nodes. Returns P, par (parents always come first)."""
    A = np.asarray(A, float); P = [np.asarray(x, float) for x in P0]; par = list(par0); kids = [[] for _ in P]; alive = np.ones(len(A), bool); best = np.full(len(A), np.inf); near = np.zeros(len(A), int); bias = np.asarray(bias, float)
    def update(i0):
        Q = np.array(P[i0:]); d = np.linalg.norm(A[:, None] - Q[None], axis=2); j = d.argmin(1); dm = d[np.arange(len(A)), j]; b = dm < best; best[b] = dm[b]; near[b] = j[b] + i0; alive[best < kill] = False
    update(0); D = [np.zeros(3)] * len(P)
    for i in range(len(P)):
        if par[i] >= 0: D[i] = unit(P[i] - P[par[i]]); kids[par[i]].append(i)
    for _ in range(iters):
        v = alive & (best < infl)
        if not v.any() or len(P) > maxn: break
        d = unit(A[v] - np.array(P)[near[v]]); n = len(P); acc = np.zeros((n, 3)); np.add.at(acc, near[v], d); idx = np.unique(near[v]); i0 = n; added = 0
        for i in idx:
            if len(kids[i]) >= 3:
                w = v & (near == i); alive[w] = False; continue
            g = unit(acc[i]); g = unit(g + inertia * D[i] + bias + rng.normal(0, jitter, 3)); q = P[i] + g * step
            if kids[i] and min(np.linalg.norm(q - P[c]) for c in kids[i]) < step * .4:
                w = v & (near == i); alive[w] = False; continue
            kids[i].append(len(P)); P.append(q); par.append(int(i)); D.append(g); kids.append([]); added += 1
        if not added: continue
        update(i0)
    return np.array(P), np.array(par)


def pipe_radii(par, r_tip, r_root, root=0, weight=None):
    """Pipe model with the exponent solved so that tips have r_tip and the root r_root."""
    n = len(par); acc = np.zeros(n); nch = np.bincount(par[par >= 0], minlength=n); acc[nch == 0] = 1. if weight is None else weight[nch == 0]
    for i in range(n - 1, -1, -1):
        if par[i] >= 0: acc[par[i]] += acc[i]
    e = math.log(max(acc[root], 2.)) / math.log(max(r_root / r_tip, 1.2)); return r_tip * acc ** (1 / e), acc


def chains(par, R):
    """Split a tree in paths (index arrays), thickest child continues the path; side branches start at their parent node."""
    n = len(par); ch = [[] for _ in range(n)]
    for i in range(n):
        if par[i] >= 0: ch[par[i]].append(i)
    out = []; stack = [(i, -1) for i in range(n) if par[i] < 0]
    while stack:
        i, p = stack.pop(); c = [p, i] if p >= 0 else [i]
        while ch[c[-1]]:
            k = sorted(ch[c[-1]], key=lambda j: -R[j]); stack += [(j, c[-1]) for j in k[1:]]; c.append(k[0])
        out.append(np.array(c))
    return out


def relax(p, it=2, keep=1):
    """Laplacian smoothing of a polyline, ends fixed."""
    p = p.copy()
    for _ in range(it): p[keep:-1] = p[keep:-1] * .5 + (p[keep - 1:-2] + p[keep + 1:]) * .25
    return p


SIDES = np.array([3, 4, 5, 6, 8, 10, 12, 16, 20, 24])
def is_root_chain(c, par, R):
    """True when the chain starts AT a root (side branches of a root start at the root node too, but are thinner)."""
    k = np.where(par == c[0])[0]; return len(k) == 0 or c[1] == k[np.argmax(R[k])]

def relax_tree(P, par, R, it=2, fixed=0):
    """Smooth a skeleton as a whole (every node moves towards its parent / thickest child): branches stay attached."""
    n = len(P); ch = np.full(n, -1); P = P.copy()
    for i in np.argsort(R):
        if par[i] >= 0: ch[par[i]] = i
    m = (par >= 0) & (ch >= 0); m[:fixed] = False; i = np.where(m)[0]
    for _ in range(it): P[i] = P[i] * .5 + (P[par[i]] + P[ch[i]]) * .25
    return P


def wood_skeleton(g, P, par, R, mat, tint, seed=0, gnarl=.12, sides=(3, 14), rmax=.1, min_r=0., tint2=None, flare=0., flare_h=.12, smoothit=2, wl=.2, along=1., mask=0., start_scale=.85, dec=.0, lobes=0, lobe_amp=0., twist=0., knots=0., keep=None):
    """Skin every chain of a skeleton into Geo g. Chains are split where the number of sides changes (radius classes).
    keep: optional bool mask of nodes to skin."""
    lo, hi = sides; rng = np.random.default_rng(seed + 5); P = relax_tree(P, par, R, smoothit) if smoothit else P
    for ci, c in enumerate(chains(par, R)):
        if keep is not None and not keep[c].any(): continue
        r = R[c].copy(); root = par[c[0]] < 0 and is_root_chain(c, par, R)
        if not root and len(c) > 1: r[0] = min(r[0] * .72, r[1] * 1.25)
        if r.max() < min_r or len(c) < 2: continue
        p = P[c]
        if dec and len(c) > 3:
            thin = r < dec; k = [0]
            for i in range(1, len(c) - 1):
                if not thin[i] or i - k[-1] >= 2: k.append(i)
            k.append(len(c) - 1); p = p[k]; r = r[k]
        want = lo + (hi - lo) * np.clip(r / rmax, 0, 1) ** .6; cls = np.searchsorted(SIDES, np.clip(want, lo, hi) - .5); cls = np.minimum.accumulate(cls); n = len(r); fr = frames_along(p); ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; i0 = 0
        while i0 < n - 1:
            i1 = i0 + 1
            while i1 < n - 1 and cls[i1] == cls[i0]: i1 += 1
            sl = slice(i0, i1 + 1); rr = r[sl]; big = rr.max(); tt = tint if tint2 is None else tuple(lerp(np.asarray(tint2)[:3], np.asarray(tint)[:3], float(np.clip(big / rmax, 0, 1) ** .7)))
            kn = [(rng.uniform(.1, .9), rng.uniform(0, TAU), rng.uniform(.18, .4)) for _ in range(int(knots * (i1 - i0) * .12 + rng.random()))] if knots and big > rmax * .3 else ()
            g.merge(wood(p[sl], rr, mat, tt, seed + ci * 13, int(SIDES[cls[i0]]), gnarl * np.clip(rr / rmax * 2.2, .15, 1) if big > .006 else 0., wl, flare=flare if (root and i0 == 0) else 0., flare_h=flare_h, along=along, mask=mask, lobes=lobes, lobe_amp=lobe_amp * np.clip(rr / rmax, 0, 1), twist=twist, knots=kn, cap=i1 == n - 1, fr=tuple(f[sl] for f in fr), s0=ss[i0])); i0 = i1
    return g


# ---------------------------------------------------------------- foliage shading
def occlusion(P, rho, out=None, up=.6):
    """0 = exposed, 1 = deep inside: neighbours weighted by how much they sit above / outside of each point."""
    P = np.asarray(P, float); n = len(P); o = np.zeros(n); D = np.tile(UP * up, (n, 1)) + (0 if out is None else out * (1 - up * .5)); D = unit(D)
    for i0 in range(0, n, 400):
        d = P[None] - P[i0:i0 + 400, None]; r = np.linalg.norm(d, axis=2) + 1e-6; w = np.exp(-(r / rho) ** 2); f = np.maximum(0, (d * D[i0:i0 + 400, None]).sum(2) / r); o[i0:i0 + 400] = (w * f).sum(1)
    return np.clip(o / max(np.percentile(o, 92), 1e-6), 0, 1)


def ramp(t, stops):
    t = np.clip(np.asarray(t, float), 0, 1); x = [s[0] for s in stops]; c = np.array([s[1] for s in stops]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], 1)


def leaf_tints(rng, lum, pal, dv=.07, dh=.012, dead=0., deadc=('#a8893c', '#8c6a3c')):
    """lum 0 (deep shade) .. 1 (sun-bleached tip) -> sRGB tints along palette pal (list of hex)."""
    n = len(lum); c = ramp(np.clip(lum + rng.normal(0, .06, n), 0, 1), [(i / (len(pal) - 1), rgb(h)) for i, h in enumerate(pal)]); c = c * (1 + rng.normal(0, dv, (n, 1))) + rng.normal(0, dh, (n, 3))
    if dead:
        m = rng.random(n) < dead; c[m] = ramp(rng.random(m.sum()), [(0, rgb(deadc[0])), (1, rgb(deadc[1]))]) if m.any() else c[m]
    return np.clip(c, .02, 1)


# ---------------------------------------------------------------- sampling
def poisson(rng, pts, r):
    """Greedy Poisson-disc filter of candidate points (n,d) with minimum distance r (scalar or per point). Returns indices."""
    pts = np.asarray(pts, float); keep = []; K = np.zeros((0, pts.shape[1])); r = np.broadcast_to(np.asarray(r, float), (len(pts),))
    for i in range(len(pts)):
        if len(keep) == 0 or ((K - pts[i]) ** 2).sum(1).min() > r[i] ** 2: keep.append(i); K = np.r_[K, pts[i:i + 1]]
    return np.array(keep, int)


def farthest(rng, pts, n):
    """Farthest-point sampling (indices)."""
    pts = np.asarray(pts, float); n = min(n, len(pts)); idx = [int(rng.integers(len(pts)))]; d = np.linalg.norm(pts - pts[idx[0]], axis=1)
    while len(idx) < n: j = int((d * rng.uniform(.75, 1, len(d))).argmax()); idx.append(j); d = np.minimum(d, np.linalg.norm(pts - pts[j], axis=1))
    return np.array(idx)
