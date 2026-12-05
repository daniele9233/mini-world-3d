# -*- coding: utf-8 -*-
"""Helpers shared by the prop builders (pure numpy, no bpy). Nothing here is project specific: profiles, lofts,
rounded solids, carved leaves, implicit surfaces, cloth solver, ageing of the tints.

Shading rule of the project: edges sharper than 38 degrees are hard. So every rounding here uses EQUAL TURNING
(a 90 degree corner with n=2 segments turns 30+30+30) and round rods that must look smooth get >= 10 sides.
"""
import math
from functools import lru_cache
import numpy as np
from .core import *

# ---------------------------------------------------------------- palette (sRGB) shared by the props
PAL = dict(
    travertine='#d8c9ac', travertine_l='#e4d8bf', travertine_d='#bfae8e', basalt='#5f5a55', iron='#23201f', iron_w='#3a332e', iron_g='#2f3430',
    copper='#6b4f3f', terracotta='#b8694a', terracotta_l='#c98464', linen='#efe6d6', cream='#e8d5b0', sage='#5f7d5f', deepgreen='#35584a', dusty='#6f93a8',
    brown='#5b4636', oak='#8a6a48', walnut='#5a3d2a', honey='#c08f52', rattan='#b98a4e', marble='#e9e4da', brass='#b08d4f', geranium='#b8242f', zinc='#8f9496',
    water='#7fb0a8', warm='#ffcf8a', warm2='#ffb866', leaf='#5f6f3a', leaf_d='#4c6238', leaf_l='#7d8a55', soil='#4a3a2c', bougainvillea='#b02a78', wisteria='#8f7ac0')
def col(k, a=0.0):
    """Palette colour by name or '#hex' with mask a."""
    return hexc(PAL.get(k, k), a)
def mulc(c, k): return tuple(float(np.clip(x * k, 0, 1)) for x in c[:3]) + (c[3] if len(c) > 3 else 0.0,)
def alpha(c, a): return tuple(c[:3]) + (a,)
def rng_(seed): return np.random.default_rng(seed)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def light(pos, power, color=(1.0, .74, .42), radius=.05): return dict(pos=tuple(float(v) for v in pos), power=float(power), color=tuple(color), radius=float(radius))

# ---------------------------------------------------------------- profiles and paths
def cat(*parts):
    """Concatenate polylines dropping repeated points."""
    p = np.concatenate([np.atleast_2d(np.asarray(q, float)) for q in parts]); k = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-7]; return p[k]

def arc(p0, p1, bulge, n=6):
    """Circular arc, sagitta bulge (> 0 = right of travel = outwards for a bottom-to-top (r,z) profile)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; c = np.linalg.norm(d)
    if abs(bulge) < 1e-9 or c < 1e-9: return np.array([p0 + d * t for t in np.linspace(0, 1, n + 1)])
    e = d / c; nr = np.array([e[1], -e[0]]); s = abs(bulge); R = (c * c / 4 + s * s) / (2 * s); ph = 2 * math.atan2(2 * s, c); th = np.linspace(-ph, ph, n + 1)
    return (p0 + p1) / 2 + np.outer(R * np.sin(th), e) + np.outer((R * np.cos(th) - (R - s)) * (1 if bulge > 0 else -1), nr)

def ogee(p0, p1, n=8, axis=0):
    """S curve. axis=0: r eased along z (vertical tangents), axis=1: z eased along r (horizontal tangents)."""
    t = np.linspace(0, 1, n + 1); s = t * t * (3 - 2 * t); p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    a, b = (s, t) if axis == 0 else (t, s); return np.c_[p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * b]

def fillet(pts, d, n=2, closed=False):
    """Round the corners of a polyline (2D or 3D) with n equal-turn segments; d = tangent length (scalar or per point)."""
    p = np.asarray(pts, float); m = len(p); d = np.broadcast_to(np.asarray(d, float), (m,)); out = []
    for i in range(m):
        if not closed and i in (0, m - 1): out.append(p[i:i + 1]); continue
        a, b, c = p[i - 1], p[i], p[(i + 1) % m]; e0 = b - a; e1 = c - b; l0 = np.linalg.norm(e0); l1 = np.linalg.norm(e1)
        if l0 < 1e-9 or l1 < 1e-9: out.append(b[None]); continue
        e0 = e0 / l0; e1 = e1 / l1; ang = math.acos(float(np.clip(e0 @ e1, -1, 1))); f0 = .98 if (not closed and i == 1) else .49; f1 = .98 if (not closed and i == m - 2) else .49
        t = min(d[i], l0 * f0, l1 * f1)
        if t < 1e-6 or ang < 1e-3: out.append(b[None]); continue
        pe = e1 - e0 * (e0 @ e1); pe = pe / (np.linalg.norm(pe) + 1e-12); ks = np.arange(1, n + 1) * ang / (n + 1); D = np.cos(ks)[:, None] * e0 + np.sin(ks)[:, None] * pe
        q0 = b - e0 * t; sm = D.sum(0); L = (b + e1 * t - q0) @ sm / (sm @ sm); out.append(q0 + np.vstack([np.zeros_like(q0)[None], np.cumsum(D * L, 0)]))
    return np.concatenate(out)

def bez(p0, p1, p2, p3, n=10):
    t = np.linspace(0, 1, n + 1)[:, None]; p0, p1, p2, p3 = (np.asarray(q, float) for q in (p0, p1, p2, p3))
    return p0 * (1 - t) ** 3 + 3 * p1 * t * (1 - t) ** 2 + 3 * p2 * t * t * (1 - t) + p3 * t ** 3

def in_plane(p2, o=(0, 0, 0), ex=(1, 0, 0), ey=(0, 0, 1)):
    """Lift 2D points to 3D."""
    p2 = np.asarray(p2, float); return np.asarray(o, float) + p2[:, :1] * np.asarray(ex, float) + p2[:, 1:2] * np.asarray(ey, float)

def scroll(a, b, r=.06, turns=1.25, n=26, side=1, r0=.16):
    """2D volute: starts at a tangent to a->b and curls at b. side=+1 curls to the left. Returns points from a to the eye."""
    a = np.asarray(a, float); b = np.asarray(b, float); e = unit(b - a); nrm = np.array([-e[1], e[0]]) * side; c = b + nrm * r; t = np.linspace(0, 1, n)
    rr = r * (1 - (1 - r0) * t ** .85); th = -math.pi / 2 + turns * TAU * t; return cat(a[None], c + np.outer(rr * np.cos(th), e) + np.outer(rr * np.sin(th), nrm))

def circle(r, n, a0=0.0): a = a0 + np.linspace(0, TAU, n, endpoint=False); return np.c_[np.cos(a) * r, np.sin(a) * r]
def polygon(sides, apothem=1.0, ch=0.0, a0=None):
    """Regular polygon (flat side towards -Y) with optional chamfered corners (ch = fraction of the side)."""
    R = apothem / math.cos(math.pi / sides); a0 = -math.pi / 2 - math.pi / sides if a0 is None else a0; p = circle(R, sides, a0)
    if ch <= 0: return p
    nx = np.roll(p, -1, 0); out = np.empty((sides * 2, 2)); out[0::2] = p + (np.roll(p, 1, 0) - p) * ch; out[1::2] = p + (nx - p) * ch; return out
def rect_section(w, h, ch=0.0, n=1):
    """Chamfered / rounded rectangle, counter clockwise."""
    p = np.array([[-w, -h], [w, -h], [w, h], [-w, h]], float) / 2
    return p if ch <= 0 else fillet(p, ch, n, closed=True)

# ---------------------------------------------------------------- uv helpers
def uv_shift(g, du, dv): g.UV = [u + np.array([du, dv]) for u in g.UV]; return g
def uv_scale(g, k): g.UV = [u * k for u in g.UV]; return g
def uv_rand(g, rng, r=5.0): return uv_shift(g, float(rng.uniform(0, r)), float(rng.uniform(0, r)))
def uv_swap(g): g.UV = [u[..., ::-1].copy() for u in g.UV]; return g

# ---------------------------------------------------------------- solids
def weld(V, F, eps=1e-6):
    V = np.asarray(V, float); F = np.asarray(F, np.int64); k = np.round(V / eps).astype(np.int64); _, ix, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    F2 = np.where(F >= 0, inv[np.maximum(F, 0)], -1); out = []
    if F2.shape[1] == 3: F2 = np.c_[F2, -np.ones(len(F2), np.int64)]
    for f in F2:
        g = [int(x) for x in f if x >= 0]; h = [g[i] for i in range(len(g)) if g[i] != g[i - 1]]
        if len(h) >= 3: out.append(h + [-1] * (4 - len(h)))
    return V[ix], np.array(out, np.int64)

_RB = {}
def _rb_topology(nx, ny, nz):
    """Surface grid of a box with index coordinates, welded. Returns integer vertices (m,3) and quads."""
    key = (nx, ny, nz)
    if key in _RB: return _RB[key]
    n = (nx, ny, nz); ids = {}; V = []; Q = []
    def vid(t):
        if t not in ids: ids[t] = len(V); V.append(t)
        return ids[t]
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for s in (0, n[ax] - 1):
            for i in range(n[u] - 1):
                for j in range(n[v] - 1):
                    q = []
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        t = [0, 0, 0]; t[ax] = s; t[u] = a; t[v] = b; q.append(vid(tuple(t)))
                    Q.append(q if s else q[::-1])
    _RB[key] = (np.array(V, int), np.array(Q, int)); return _RB[key]

def rbox(sx, sy, sz, r, mat, tint=WHITE, c=(0, 0, 0), h=1, sub=(1, 1, 1), fn=None):
    """Rounded box. h=1 -> 3 equal turns of 30 degrees per edge (108 tris), h=2 -> softer. sub = subdivisions of the flat part per axis.
    fn(P)->P optional map applied before the UV projection (taper, bend...)."""
    half = np.array([sx, sy, sz], float) / 2; r = min(r, half.min() * .98); o1 = np.tan(np.linspace(math.pi / 4, 0, h + 1)); B = []; O = []
    for k in range(3):
        b = half[k] - r; m = np.linspace(-b, b, sub[k] + 1); B.append(np.r_[np.full(h, -b), m, np.full(h, b)]); O.append(np.r_[-o1[:-1], np.zeros(sub[k] + 1), o1[:-1][::-1]])
    iV, Q = _rb_topology(*(len(b) for b in B)); base = np.stack([B[k][iV[:, k]] for k in range(3)], 1); d = np.stack([O[k][iV[:, k]] for k in range(3)], 1); cnt = (np.abs(d) > .999).sum(1)
    P = base + unit(d) * r * (np.where(cnt == 2, .8966, np.where(cnt == 3, .845, 1.0))[:, None] if h == 1 else 1.0)
    P = P + np.asarray(c, float); P = fn(P) if fn is not None else P
    return Geo().add(P, Q, mat, tint)

def hexblock(quad, z0, z1, r, mat, tint=WHITE, sub=(2, 1, 1), h=1, fn=None):
    """Rounded block over a plan quadrilateral (4 xy corners, counter clockwise, first edge = +u)."""
    q = np.asarray(quad, float); lx = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2; ly = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    def mp(P):
        u = P[:, 0] / lx + .5; v = P[:, 1] / ly + .5; xy = (1 - u)[:, None] * (1 - v)[:, None] * q[0] + u[:, None] * (1 - v)[:, None] * q[1] + u[:, None] * v[:, None] * q[2] + (1 - u)[:, None] * v[:, None] * q[3]
        P = np.c_[xy, P[:, 2]]; return fn(P) if fn is not None else P
    return rbox(lx, ly, z1 - z0, r, mat, tint, (0, 0, (z0 + z1) / 2), h, sub, mp)

def revolve(profile, mat, tint=WHITE, n=32, angles=None, disp=None, ref=None, flip=False, closed_v=False, tintfn=None, tiles=None):
    """Lathe with free angular sampling. disp(A, R, Z) -> (R, Z) (arrays na x np). tintfn(P, A, t) -> (na,np,4) with t = profile fraction.
    Profile from bottom to top seen from outside. Full turn only."""
    pr = np.asarray(profile, float); a = np.linspace(0, TAU, n, endpoint=False) if angles is None else np.asarray(angles, float)
    R = np.broadcast_to(pr[:, 0][None], (len(a), len(pr))).copy(); Z = np.broadcast_to(pr[:, 1][None], R.shape).copy()
    if disp is not None: R, Z = disp(a[:, None], R, Z)
    P = np.stack([np.cos(a)[:, None] * R, np.sin(a)[:, None] * R, Z], 2); pc = np.concatenate([pr, pr[:1]]) if closed_v else pr
    lv = np.r_[0, np.cumsum(np.hypot(np.diff(pc[:, 0]), np.diff(pc[:, 1])))]; rr = ref or max(pr[:, 0].max() * .8, 1e-3)
    if tiles: rr = max(round(TAU * rr * tiles), 1) / (TAU * tiles)
    if tintfn is not None: tt = tintfn(P, a, lv[:len(pr)] / lv[-1])
    else:
        tt = np.asarray(tint, float)
        if tt.ndim == 2: tt = np.broadcast_to(tt[None], (len(a), len(pr), tt.shape[-1]))
    g = grid(P, mat, tt, None, closed_u=True, closed_v=closed_v, flip=flip); nu = len(a); nv = len(pr) if closed_v else len(pr) - 1; A, B = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); A = A.ravel(); B = B.ravel()
    ua = np.r_[a, a[0] + TAU] * rr; uv = np.stack([np.stack([ua[A], lv[B]], 1), np.stack([ua[A + 1], lv[B]], 1), np.stack([ua[A + 1], lv[B + 1]], 1), np.stack([ua[A], lv[B + 1]], 1)], 1)
    g.UV[0] = uv[:, ::-1] if flip else uv; return g

def torus(R, r, mat, tint=WHITE, z=0.0, n=24, m=8, squash=1.0):
    """Ring collar (horizontal)."""
    a = np.linspace(0, TAU, m, endpoint=False) - math.pi / 2; return revolve(np.c_[R + np.cos(a) * r, z + np.sin(a) * r * squash], mat, tint, n, closed_v=True)

def polylathe(profile, section, mat, tint=WHITE, flip=False, cap0=False, cap1=False, tintfn=None):
    """Loft a unit plan section (n,2) scaled by r along the (r,z) profile (faceted posts, lantern roofs, octagonal plinths)."""
    pr = np.asarray(profile, float); s = np.asarray(section, float); P = np.empty((len(s), len(pr), 3)); P[..., :2] = s[:, None] * pr[None, :, :1]; P[..., 2] = pr[None, :, 1]
    tt = np.asarray(tint, float); tt = np.broadcast_to(tt[None], (len(s), len(pr), tt.shape[-1])) if tt.ndim == 2 else tint
    if tintfn is not None: tt = tintfn(P)
    g = grid(P, mat, tt, 'arc', closed_u=True, flip=flip); t1 = tint if np.ndim(tint) == 1 else tuple(np.asarray(tint, float)[-1]); t0 = tint if np.ndim(tint) == 1 else tuple(np.asarray(tint, float)[0])
    if cap1: ring_cap(g, P[:, -1], mat, t1, up=not flip)
    if cap0: ring_cap(g, P[:, 0], mat, t0, up=flip)
    return g

def ring_cap(g, ring, mat, tint=WHITE, up=True, dome=0.0):
    """Close a (near) convex ring (n,3) with a fan; ring counter clockwise seen from the cap's outside when up=True."""
    ring = np.asarray(ring, float); n = len(ring); c = ring.mean(0)
    if dome: nn = np.cross(ring[1] - ring[0], ring[n // 3] - ring[0]); c = c + unit(nn) * dome
    F = np.array([[i, (i + 1) % n, n] for i in range(n)]); F = F if up else F[:, ::-1]; return g.add(np.r_[ring, c[None]], F, mat, tint)

def along(path, section, mat, tint=WHITE, up=(0, 0, 1), scale=None, twist=None, caps=True, closed=False, tip=0.0, frames=None):
    """Loft a 2D section (m,2) along a 3D path. section x -> N (starts towards `up`), y -> B = t x N. scale: (k,) or (k,2) per point.
    tip > 0 adds a chamfered end (length tip). tint may be per path point (k,4)."""
    p = np.asarray(path, float); k = len(p); s = np.asarray(section, float); sc = np.ones((k, 2)) if scale is None else np.asarray(scale, float)
    if sc.ndim == 0: sc = np.full((k, 2), float(sc))
    if sc.ndim == 1: sc = np.repeat(sc[:, None], 2, 1)
    t, N, B = frames_along(p, up, closed) if frames is None else frames; tt = np.asarray(tint, float)
    if twist is not None:
        w = np.broadcast_to(np.asarray(twist, float), (k,)); c, sn = np.cos(w)[:, None], np.sin(w)[:, None]; N, B = N * c + B * sn, B * c - N * sn
    if tip and not closed:
        p = np.concatenate([p[:1] - t[:1] * tip, p, p[-1:] + t[-1:] * tip]); N = np.concatenate([N[:1], N, N[-1:]]); B = np.concatenate([B[:1], B, B[-1:]]); sz = np.abs(s).max(); f = max(0.15, 1 - tip / sz)
        sc = np.concatenate([sc[:1] * f, sc, sc[-1:] * f]); k += 2; tt = tt if tt.ndim == 1 else np.concatenate([tt[:1], tt, tt[-1:]])
    P = p[:, None] + s[None, :, :1] * sc[:, None, :1] * N[:, None] + s[None, :, 1:] * sc[:, None, 1:] * B[:, None]
    g = grid(P, mat, tt if tt.ndim == 1 else np.repeat(tt[:, None], len(s), 1), 'arc', flip=True, closed_u=closed, closed_v=True)
    if caps and not closed:
        ring_cap(g, P[0], mat, tt if tt.ndim == 1 else tt[0], up=False); ring_cap(g, P[-1], mat, tt if tt.ndim == 1 else tt[-1], up=True)
    return g

def rod(path, r, mat, tint=WHITE, sides=10, up=(0, 0, 1), tip=0.0, closed=False, caps=True):
    """Round rod; r scalar or per point; tip > 0 = domed ends (two extra rings of length tip)."""
    p = np.asarray(path, float); rr = np.broadcast_to(np.asarray(r, float), (len(p),)).copy(); tt = np.asarray(tint, float)
    if tip and not closed:
        t = unit(np.gradient(p, axis=0)); p = np.concatenate([p[:1] - t[:1] * tip, p[:1] - t[:1] * tip * .62, p, p[-1:] + t[-1:] * tip * .62, p[-1:] + t[-1:] * tip]); rr = np.r_[rr[0] * .45, rr[0] * .82, rr, rr[-1] * .82, rr[-1] * .45]
        if tt.ndim == 2: tt = np.concatenate([tt[:1], tt[:1], tt, tt[-1:], tt[-1:]])
    return along(p, circle(1.0, sides), mat, tt, up, scale=rr, closed=closed, caps=caps)

def bar(path, w, h, mat, tint=WHITE, ch=None, up=(0, 0, 1), scale=None, tip=0.0, closed=False, caps=True):
    """Flat/square bar with chamfered corners: h along `up` side (N), w across (B)."""
    ch = min(w, h) * .22 if ch is None else ch; return along(path, rect_section(h, w, ch), mat, tint, up, scale=scale, tip=tip, closed=closed, caps=caps)

def board(L, W, H, mat, tint=WHITE, ch=.004, rng=None, sub=1, bow=0.0):
    """Wooden board along X (grain along u), chamfered; random uv offset and slight bow if rng."""
    g = box(L, W, H, mat, tint, bevel=ch) if sub <= 1 else along(np.c_[np.linspace(-L / 2 + ch, L / 2 - ch, sub + 1), np.zeros((sub + 1, 2))], rect_section(H, W, ch), mat, tint, tip=ch)
    if bow: g.map(lambda P: P + np.c_[np.zeros(len(P)), np.zeros(len(P)), bow * (1 - (2 * P[:, 0] / L) ** 2)])
    if rng is not None: uv_shift(g, float(rng.uniform(0, 4)), float(rng.uniform(0, 4)))
    return g

def arc_block(profile, a0, a1, mat, tint=WHITE, n=4, ch=.008, fn=None, ref=1.0, joint=.55):
    """Solid stone segment: closed (r,z) profile (counter clockwise seen with r to the right, z up) swept from a0 to a1, with chamfered ends."""
    pr = np.asarray(profile, float); m = len(pr); e0 = unit(pr - np.roll(pr, 1, 0)); e1 = unit(np.roll(pr, -1, 0) - pr); nn = unit(np.stack([e0[:, 1] + e1[:, 1], -e0[:, 0] - e1[:, 0]], 1)); ins = pr - nn * ch
    rm = pr[:, 0].mean(); da = ch / rm; A = np.r_[a0, np.linspace(a0 + da, a1 - da, n + 1), a1]; P = np.empty((len(A), m, 3))
    for i, a in enumerate(A):
        q = ins if i in (0, len(A) - 1) else pr; P[i] = np.c_[np.cos(a) * q[:, 0], np.sin(a) * q[:, 0], q[:, 1]]
    if fn is not None: P = fn(P.reshape(-1, 3)).reshape(P.shape)
    lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[pr, pr[:1]], axis=0), axis=1))]; nu = len(A); I, J = np.meshgrid(np.arange(nu - 1), np.arange(m), indexing='ij'); I = I.ravel(); J = J.ravel(); ua = A * ref
    td = mulc(tint, joint)[:3] + (max(tint[3], .6),); tt = np.broadcast_to(np.asarray(tint, float), (nu, m, 4)).copy(); tt[0] = tt[-1] = td
    g = grid(P, mat, tt, None, closed_v=True); g.UV[0] = np.stack([np.stack([ua[I], lv[J]], 1), np.stack([ua[I + 1], lv[J]], 1), np.stack([ua[I + 1], lv[J + 1]], 1), np.stack([ua[I], lv[J + 1]], 1)], 1)
    f = earclip(pr); g.add(P[0], f, mat, td); g.add(P[-1], f[:, ::-1], mat, td); return g

def around(g, n, a0=0.0, out=None, rng=None, dv=0.0):
    """n copies rotated about Z (optional per-copy value jitter)."""
    o = Geo() if out is None else out
    for k in range(n):
        m = None if rng is None or dv == 0 else np.full(3, 1 + rng.uniform(-dv, dv)); o.merge(g, Rz(a0 + TAU * k / n), mul=m)
    return o

def prism(poly, z0, z1, mat, tint=WHITE, bevel=.004, bevel_bottom=None, n=1):
    """Vertical extrusion of a plan polygon with chamfered (n=1) or rounded (n=2) rims."""
    P = np.asarray(poly, float); area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if area > 0 else P[::-1]; bb = bevel if bevel_bottom is None else bevel_bottom
    e0 = unit(P - np.roll(P, 1, 0)); e1 = unit(np.roll(P, -1, 0) - P); s = e0 + e1; nn = np.stack([s[:, 1], -s[:, 0]], 1); ln = np.linalg.norm(nn, axis=1, keepdims=True); nn = nn / ln; k = 1 / np.clip(ln / 2, .5, 1)   # mitre
    sec = [(0.0, z0)] if bb <= 0 else [(-bb, z0), (0.0, z0 + bb)]
    sec = np.array(sec + ([(0.0, z1)] if bevel <= 0 else [(0.0, z1 - bevel), (-bevel, z1)]))
    if n > 1 and bevel > 0: sec = fillet(np.array([(-bb * 1.0, z0), (0, z0), (0, z1), (-bevel * 1.5, z1)]) if bb > 0 else np.array([(0, z0), (0, z1), (-bevel * 1.5, z1)]), [0, bb, bevel, 0][-(4 if bb > 0 else 3):], n)
    R = np.stack([np.c_[P + nn * k * o, np.full(len(P), z)] for o, z in sec], 1); g = grid(R, mat, tint, 'arc', closed_u=True); f = earclip(P); g.add(R[:, -1], f, mat, tint); g.add(R[:, 0], f[:, ::-1], mat, tint); return g

def shell(P, thick, mat, tint=WHITE, tint2=None, uv='arc', closed_u=False, closed_v=False, N=None):
    """Closed thin solid from a grid of points (nu,nv,3): front as given (normal du x dv), back offset by -thick, rims stitched."""
    P = np.asarray(P, float); nu, nv = P.shape[:2]
    if N is None:
        du = np.gradient(P, axis=0) if not closed_u else (np.roll(P, -1, 0) - np.roll(P, 1, 0)); dv = np.gradient(P, axis=1) if not closed_v else (np.roll(P, -1, 1) - np.roll(P, 1, 1)); N = unit(np.cross(du, dv))
    Q = P - N * (thick if np.ndim(thick) == 0 else np.asarray(thick)[..., None]); t2 = tint if tint2 is None else tint2
    g = grid(P, mat, tint, uv, closed_u=closed_u, closed_v=closed_v); g.merge(grid(Q, mat, t2, uv, flip=True, closed_u=closed_u, closed_v=closed_v)); tv = lambda a: np.asarray(a, float)
    def strip(a, b, ta, rev, cl):
        n = len(a); g.merge(grid(np.stack([a, b], 1), mat, ta if np.ndim(ta) == 1 else np.repeat(np.asarray(ta)[:, None], 2, 1), 'arc', flip=rev, closed_u=cl))
    pick = lambda i, j: tint if np.ndim(tint) == 1 else tv(tint)[i, j]
    if not closed_v: strip(P[:, 0], Q[:, 0], pick(slice(None), 0), True, closed_u); strip(P[:, -1], Q[:, -1], pick(slice(None), -1), False, closed_u)
    if not closed_u: strip(P[0], Q[0], pick(0, slice(None)), False, closed_v); strip(P[-1], Q[-1], pick(-1, slice(None)), True, closed_v)
    return g

# ---------------------------------------------------------------- carved ornament
def carved_leaf(curve, normal, width, mat, tint=WHITE, lobes=4, nu=None, depth=.012, thick=.010, curl=0.0, tip=.30, back=.62, cup=.0, cut=.34):
    """Acanthus-like leaf laid on a surface. curve (k,3) = mid rib from base to tip, normal (k,3) = outwards, width = half width at the belly.
    Lobed outline, raised mid rib between two grooves, rims falling into the stone; the part beyond `back` gets a rear face (free curling tip)."""
    c = np.asarray(curve, float); nu = nu or lobes * 4 + 3; s = np.linspace(0, 1, len(c)); u = np.linspace(0, 1, nu) ** .94; C = np.stack([np.interp(u, s, c[:, k]) for k in range(3)], 1); Nn = unit(np.stack([np.interp(u, s, np.asarray(normal, float)[:, k]) for k in range(3)], 1))
    t = unit(np.gradient(C, axis=0)); side = unit(np.cross(t, Nn)); env = np.interp(u, [0, .10, .35, .62, .85, .96, 1], [.62, .80, 1.0, .90, .62, tip * 1.15, tip * .55]); w = lobes * u; sn = np.abs(np.sin(np.pi * (w + .10))) ** .7; lob = 1 - cut + cut * sn
    hw = width * env * lob; lift = depth * (.70 + .45 * np.sin(np.pi * np.clip(u * 1.05, 0, 1))) + curl * np.clip((u - .35) / .65, 0, 1) ** 2.2; dip = (1 - sn) * .75
    vs = np.array([-1.0, -.90, -.56, -.20, 0, .20, .56, .90, 1.0]); hs = np.array([-1.1, .50, 1.0, .22, .80, .22, 1.0, .50, -1.1]); P = np.empty((nu, 9, 3))
    for j, (v, h) in enumerate(zip(vs, hs)): P[:, j] = C + side * (hw * v)[:, None] + Nn * (lift * (1 if 0 < j < 8 else 1 - .35 * np.clip(u - .3, 0, 1)) + depth * (h - 1 - (dip * min(1, abs(v) * 1.5) if 0 < j < 8 else 0)) - cup * (hw * v / width) ** 2)[:, None] - t * (hw * abs(v) * -.20)[:, None]
    if curl: P[-1] -= Nn[-1] * curl * .22
    g = grid(P, mat, tint, 'arc', flip=True)
    if back < 1 and curl: k = int(nu * back); g.merge(grid(P[k:][:, [0, 2, 4, 6, 8]] - Nn[k:, None] * thick * np.array([0, 1, 1, 1, 0.])[None, :, None], mat, tint, 'arc'))
    return g

def scale_leaf(w, h, t, mat, tint=WHITE, tipz=.35):
    """Small overlapping scale (pine cone, leaf collars): diamond-like pyramid. Base at origin, grows +Z, bulges +Y (outwards)."""
    V = np.array([[-w * .55, -t * .6, 0], [w * .55, -t * .6, 0], [-w, t * .55, h * .42], [w, t * .55, h * .42], [0, t * 1.15, h * .5], [0, t * tipz, h], [0, -t * .5, 0]]); F = np.array([[2, 4, 6, 0], [4, 3, 1, 6], [5, 4, 2, -1], [5, 3, 4, -1]]); return Geo().add(V, F, mat, tint)

# ---------------------------------------------------------------- ageing of the tints
def edge_curv(V, F):
    """Per-vertex largest convex and concave dihedral angle (radians) of a welded block."""
    tri = F[:, 3] < 0; n = face_normals(V, F); cen = np.where(tri[:, None], V[F[:, :3]].mean(1), V[np.where(F >= 0, F, F[:, :1])].mean(1)); nV = len(V); E = []; Fi = []
    for a, b in ((0, 1), (1, 2)): E.append(F[:, [a, b]]); Fi.append(np.arange(len(F)))
    q = np.where(~tri)[0]; E += [F[q][:, [2, 3]], F[q][:, [3, 0]]]; Fi += [q, q]; t = np.where(tri)[0]; E.append(F[t][:, [2, 0]]); Fi.append(t); E = np.concatenate(E); Fi = np.concatenate(Fi)
    k = E.min(1) * nV + E.max(1); o = np.argsort(k, kind='stable'); k = k[o]; E = E[o]; Fi = Fi[o]; same = np.where(k[1:] == k[:-1])[0]; f1, f2 = Fi[same], Fi[same + 1]; ang = np.arccos(np.clip((n[f1] * n[f2]).sum(1), -1, 1))
    conv = ((cen[f2] - cen[f1]) * n[f1]).sum(1) < 0; cv = np.zeros(nV); cc = np.zeros(nV)
    for e in (0, 1): np.maximum.at(cv, E[same, e], np.where(conv, ang, 0)); np.maximum.at(cc, E[same, e], np.where(conv, 0, ang))
    return cv, cc

def age(g, seed=0, var=.05, wl=.35, z0=0.0, z1=.45, dirt=.5, dark=.22, wear=.0, wear_c=None, crev=.0, base=0.0, stain=None, hue=.012):
    """Natural ageing written in the vertex tints: value/hue noise, dirt rising from z0 to z1 (dark + mask), lighter worn convex edges, dirty crevices.
    Mask alpha becomes max(old, dirt). stain = colour the dirt leans to."""
    st = None if stain is None else np.asarray(stain[:3], float); nT = []
    for b, (V, F, UV, M, t) in enumerate(zip(*g.arrays_blocks())):
        skip = np.isin(np.asarray(M, str), ('LAMP', 'GLASS', 'WATER')).any()
        if skip: nT.append(t); continue
        t = t.copy(); n1 = fbm(V / wl + 3.1, 3, seed) ; n2 = fbm(V / (wl * .35) + 9.7, 2, seed + 5); c = t[:, :3] * (1 + var * n1 + var * .6 * n2)[:, None]
        c = c + (np.stack([n1, n2 * .3, -n1], 1)) * hue; a = base * np.clip(.6 + .6 * n1, 0, 1)
        if dirt > 0 or dark > 0:
            gr = smooth(z1, z0, V[:, 2] + (n1 * .35 + n2 * .2) * (z1 - z0)); a = np.maximum(a, dirt * gr); k = dark * gr
            c = c * (1 - k)[:, None] if st is None else c * (1 - k)[:, None] + st * c.mean(1, keepdims=True) * 1.4 * k[:, None]
        if wear > 0 or crev > 0:
            cv, cc = edge_curv(V, F); w = np.clip(cv / 1.1, 0, 1) * wear * np.clip(.75 + .9 * n2, 0, 1.4); q = np.clip(cc / 1.0, 0, 1) * crev
            c = c * (1 + w)[:, None] if wear_c is None else c + (np.asarray(wear_c[:3]) - c) * np.clip(w, 0, 1)[:, None]
            c = c * (1 - q * .7)[:, None]; a = np.maximum(a * (1 - np.clip(w, 0, 1)), q)
        t[:, :3] = np.clip(c, 0, 1); t[:, 3] = np.clip(np.maximum(t[:, 3], a), 0, 1); nT.append(t)
    g.T = nT; return g

def grime(g, z0=0.0, z1=.1, dark=.3, dirt=.4):
    """Plain gradient (no noise): darker and dirtier towards z0."""
    def f(P, t):
        k = smooth(z1, z0, P[:, 2]); t = t.copy(); t[:, :3] *= (1 - dark * k)[:, None]; t[:, 3] = np.maximum(t[:, 3], dirt * k); return t
    return g.tint_map(f)

# ---------------------------------------------------------------- implicit surfaces (surface nets) for organic shapes
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def sd_capsule(P, a, b, ra, rb=None):
    a = np.asarray(a, float); b = np.asarray(b, float); rb = ra if rb is None else rb; d = b - a; h = np.clip(((P - a) @ d) / (d @ d + 1e-12), 0, 1); return np.linalg.norm(P - a - h[:, None] * d, axis=1) - (ra + (rb - ra) * h)
def sd_ellipsoid(P, c, r, R=None):
    """Approximate distance to an ellipsoid; R = 3x3 rotation (columns = axes)."""
    q = P - np.asarray(c, float); q = q if R is None else q @ np.asarray(R, float); r = np.asarray(r, float); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1); return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -r.min())
def sd_chain(P, pts, rad, k=.02):
    """Smooth union of capsules along a polyline with per-point radii."""
    d = None
    for i in range(len(pts) - 1):
        e = sd_capsule(P, pts[i], pts[i + 1], rad[i], rad[i + 1]); d = e if d is None else smin(d, e, k)
    return d

def implicit(fn, lo, hi, cell, project=2, relax=2):
    """Surface nets of fn(P)=0 (negative inside) over a box; returns welded V, quads (outward). Vertices projected back on the surface."""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float); n = np.ceil((hi - lo) / cell).astype(int) + 2; lo = lo - cell * .5
    ax = [lo[k] + cell * np.arange(n[k]) for k in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D = fn(G.reshape(-1, 3)).reshape(tuple(n)); ins = D < 0
    c = np.stack([ins[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], -1); sm = c.sum(-1); act = (sm > 0) & (sm < 8); idx = -np.ones(act.shape, np.int64); idx[act] = np.arange(act.sum()); I = np.argwhere(act)
    acc = np.zeros((len(I), 3)); cnt = np.zeros(len(I)); cs = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(abs(x - y) for x, y in zip(cs[a], cs[b])) != 1: continue
            da = D[I[:, 0] + cs[a][0], I[:, 1] + cs[a][1], I[:, 2] + cs[a][2]]; db = D[I[:, 0] + cs[b][0], I[:, 1] + cs[b][1], I[:, 2] + cs[b][2]]; x = (da < 0) != (db < 0); t = np.where(x, da / np.where(x, da - db, 1), 0); p = np.asarray(cs[a]) + t[:, None] * (np.asarray(cs[b]) - np.asarray(cs[a])); acc += p * x[:, None]; cnt += x
    V = lo + cell * (I + acc / np.maximum(cnt, 1)[:, None]); Q = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, n[a] - 1); s1[a] = slice(1, n[a]); A = ins[tuple(s0)]; B = ins[tuple(s1)]; E = np.argwhere(A != B); E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < n[u] - 1) & (E[:, v] < n[v] - 1)]
        if len(E) == 0: continue
        def id_(du, dv): e = E.copy(); e[:, u] += du; e[:, v] += dv; return idx[e[:, 0], e[:, 1], e[:, 2]]
        q = np.stack([id_(-1, -1), id_(0, -1), id_(0, 0), id_(-1, 0)], 1); inside = A[E[:, 0], E[:, 1], E[:, 2]]; Q.append(np.where(inside[:, None], q, q[:, ::-1]))
    Q = np.concatenate(Q)
    for it in range(max(relax, 1)):
        if relax > 0:
            s = np.zeros_like(V); w = np.zeros(len(V))
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
                for x, y in ((a, b), (b, a)): np.add.at(s, Q[:, x], V[Q[:, y]]); np.add.at(w, Q[:, x], 1)
            V = V * .4 + .6 * s / np.maximum(w, 1)[:, None]
        for _ in range(project): V = project_iso(fn, V, cell * .25)
    return V, Q

def project_iso(fn, V, e):
    d = fn(V); g = np.stack([(fn(V + np.eye(3)[k] * e) - fn(V - np.eye(3)[k] * e)) / (2 * e) for k in range(3)], 1); g2 = (g * g).sum(1); return V - g * np.clip(d / np.maximum(g2, .05), -e * 4, e * 4)[:, None]

# ---------------------------------------------------------------- cloth (position based dynamics on a regular grid)
def drape(X0, rest_u, rest_v, steps=160, iters=10, dt=1 / 60, collide=None, pins=None, gravity=9.81, damp=.02, bend=.15, shear=.6, wind=None, noise=None, pin_to=None):
    """Grid cloth. X0 (nu,nv,3) start; rest_u (nu-1,nv) / rest_v (nu,nv-1) rest lengths. collide(P)->P pushes points out (and may add friction).
    pins: boolean (nu,nv) fixed points. Deterministic."""
    X = X0.copy(); V = np.zeros_like(X); nu, nv = X.shape[:2]; W = np.ones((nu, nv, 1))
    if pins is not None: W[pins] = 0
    C = []
    def add(i0, j0, di, dj, L, k):
        i0 = np.asarray(i0); j0 = np.asarray(j0)
        C.append((i0, j0, i0 + di, j0 + dj, L, k))
    I, J = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij')
    for par in (0, 1):
        m = (I[:-1] % 2) == par; add(I[:-1][m], J[:-1][m], 1, 0, rest_u[m], 1.0); m = (J[:, :-1] % 2) == par; add(I[:, :-1][m], J[:, :-1][m], 0, 1, rest_v[m], 1.0)
    du = rest_u; dv = rest_v
    for par in (0, 1):
        m = (I[:-1, :-1] % 2) == par; L = np.hypot(du[:, :-1], dv[:-1, :]); add(I[:-1, :-1][m], J[:-1, :-1][m], 1, 1, L[m], shear); add(I[:-1, 1:][m], J[:-1, 1:][m], 1, -1, np.hypot(du[:, 1:], dv[:-1, :])[m], shear)
    for par in range(4):
        m = (I[:-2] % 4) == par; add(I[:-2][m], J[:-2][m], 2, 0, (rest_u[:-1] + rest_u[1:])[m], bend); m = (J[:, :-2] % 4) == par; add(I[:, :-2][m], J[:, :-2][m], 0, 2, (rest_v[:, :-1] + rest_v[:, 1:])[m], bend)
    # flatten indices, split groups so that no vertex appears twice in one batch
    XX = X.reshape(-1, 3); WW = W.reshape(-1, 1); B = []
    for i0, j0, i1, j1, L, k in C:
        a = i0 * nv + j0; b = i1 * nv + j1
        B.append((a, b, np.asarray(L, float)[:, None], k))
    P0 = XX.copy(); G = np.array([0, 0, -gravity])
    for st in range(steps):
        VV = V.reshape(-1, 3); f = G if wind is None else G + wind(XX, st)
        VV = (VV + f * dt) * (1 - damp); P = XX + VV * dt * (WW > 0)
        for it in range(iters):
            for a, b, L, k in B:
                d = P[b] - P[a]; l = np.linalg.norm(d, axis=1, keepdims=True); w = WW[a] + WW[b]; c = np.where(w > 0, (l - L) / np.maximum(l * w, 1e-9), 0) * k * d
                if k < 1: c = np.where((l > L) if False else True, c, 0)
                P[a] = P[a] + c * WW[a]; P[b] = P[b] - c * WW[b]
            if collide is not None: P = collide(P, XX)
            if pins is not None:
                pf = pins.reshape(-1); P[pf] = P0[pf] if pin_to is None else pin_to(st, steps)
        V = (P - XX) / dt; XX = P
    return XX.reshape(nu, nv, 3)

# ---------------------------------------------------------------- checks
def check(g):
    """Report (tris, verts, bounds, blocks with negative volume that look closed)."""
    bad = 0
    for V, F, UV, M, t in zip(*g.arrays_blocks()):
        pass
    lo, hi = g.bounds(); return dict(tris=g.tris(), verts=g.nv, lo=np.round(lo, 3).tolist(), hi=np.round(hi, 3).tolist())

def vnormals(V, F):
    """Area weighted vertex normals of a welded block."""
    tri = F[:, 3] < 0; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; d = np.where(tri[:, None], a, V[np.where(tri, F[:, 0], F[:, 3])]); n = np.where(tri[:, None], np.cross(b - a, c - a), np.cross(c - a, d - b)); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    q = ~tri; np.add.at(N, F[q, 3], n[q]); return unit(N)

def cull(g, fn):
    """Drop the faces for which fn(centroids, normals) is True (hidden bottoms...)."""
    out = Geo()
    for V, F, UV, M, t in zip(*g.arrays_blocks()):
        n = face_normals(V, F); tri = F[:, 3] < 0; c = np.where(tri[:, None], V[F[:, :3]].mean(1), V[np.where(F >= 0, F, F[:, :1])].mean(1)); k = ~fn(c, n)
        if not k.any(): continue
        F2 = F[k]; used = np.unique(F2[F2 >= 0]); lut = -np.ones(len(V) + 1, np.int64); lut[used] = np.arange(len(used)); out.V.append(V[used]); out.F.append(np.where(F2 >= 0, lut[F2] + out.nv, -1)); out.UV.append(UV[k]); out.M.append(M[k]); out.T.append(t[used]); out.nv += len(used)
    return out

def retint(g, fn):
    """tint map with normals: fn(P, N, T) -> T."""
    out = []
    for V, F, UV, M, t in zip(*g.arrays_blocks()): out.append(fn(V, vnormals(V, F), t.copy()))
    g.T = out; return g

def mixv(c, b, k): return c + (np.asarray(b[:3], float) - c) * np.asarray(k)[:, None]

def profile_normals(pr):
    """Outward normals (right of travel) of a bottom-to-top (r,z) profile."""
    d = np.gradient(np.asarray(pr, float), axis=0); return unit(np.c_[d[:, 1], -d[:, 0]])

def rope(path, r, mat, tint=WHITE, strands=3, pitch=.05, amp=.28, sides=9, up=(0, 0, 1), caps=False):
    """Twisted rod (rope, garland, wicker coil): radius modulated by `strands` helical lobes advancing one turn per `pitch` metres."""
    p = np.asarray(path, float); g = rod(p, r, mat, tint, sides, up, caps=caps); V = g.V[0]; k = len(p); ring = V[:k * sides].reshape(k, sides, 3)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; th = np.linspace(0, TAU, sides, endpoint=False)
    f = 1 + amp * np.cos(strands * th[None] - TAU * L[:, None] / pitch * strands / strands); ring[:] = p[:, None] + (ring - p[:, None]) * f[..., None]; V[:k * sides] = ring.reshape(-1, 3); return g
