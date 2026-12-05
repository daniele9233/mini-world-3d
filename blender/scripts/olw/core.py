# -*- coding: utf-8 -*-
"""OLW core: geometry accumulator in numpy + primitives. Units = metres, Blender Z up.

A Geo is a bag of welded polygon blocks. Every polygon has a material key (string), every vertex a tint
(sRGB 0..1 + mask in alpha) and every corner a UV in METRES (the shader scales them per material).
Nothing here needs bpy except `to_object`. See docs/CONVENTIONS.md.
"""
import math
import numpy as np

TAU = math.tau

# ---------------------------------------------------------------- colour helpers
def hexc(h, a=0.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def s2l(c):
    c = np.asarray(c, float); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def mixc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

def jitter(rng, c, dv=0.06, dh=0.02):
    """Small natural variation of a tint: value dv, channel drift dh. Keeps the mask."""
    k = 1 + rng.uniform(-dv, dv); d = rng.uniform(-dh, dh, 3)
    return tuple(float(np.clip(c[i] * k + d[i], 0, 1)) for i in range(3)) + (c[3] if len(c) > 3 else 0.0,)

WHITE = (1.0, 1.0, 1.0, 0.0)

# ---------------------------------------------------------------- matrices
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x=1, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z; return np.diag([x, y, z, 1.0])
def Rx(a): c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1:3, 1:3] = [[c, -s], [s, c]]; return m
def Ry(a): c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(a): c, s = math.cos(a), math.sin(a); m = np.eye(4); m[:2, :2] = [[c, -s], [s, c]]; return m
def frame(o, x, y, z):
    """4x4 from origin and three axes (columns)."""
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z; m[:3, 3] = o; return m
def look_frame(o, fwd, up=(0, 0, 1)):
    """Frame whose +Y looks along fwd, +Z as close as possible to up."""
    f = np.asarray(fwd, float); f = f / np.linalg.norm(f); u = np.asarray(up, float)
    x = np.cross(f, u); n = np.linalg.norm(x); x = x / n if n > 1e-8 else np.array([1.0, 0, 0])
    return frame(o, x, f, np.cross(x, f))
def apply(m, p): p = np.asarray(p, float); return p @ m[:3, :3].T + m[:3, 3]
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

# ---------------------------------------------------------------- noise (vectorised, deterministic)
def _hash(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)

def noise3(p, seed=0):
    """Smooth value noise in [-1,1]; p (n,3)."""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p - i; u = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out * 2 - 1

def fbm(p, octaves=4, seed=0, gain=0.5, lac=2.03):
    p = np.asarray(p, float); a = 1.0; s = 0.0; n = 0.0
    for o in range(octaves):
        s = s + a * noise3(p, seed + o * 17); n += a; a *= gain; p = p * lac + 7.31
    return s / n

def wobble(p, amp=0.02, wl=2.6, seed=0):
    """Hand-built irregularity: smooth displacement vector field evaluated at p."""
    q = np.asarray(p, float) / wl
    d = np.stack([noise3(q + 11.3 * k, seed + 101 * k) for k in range(3)], 1)
    return p + d * amp

# ---------------------------------------------------------------- Geo
class Geo:
    __slots__ = ('V', 'F', 'UV', 'M', 'T', 'nv')
    def __init__(self):
        self.V, self.F, self.UV, self.M, self.T = [], [], [], [], []; self.nv = 0

    def add(self, V, F, mat, tint=WHITE, uv=None):
        """V (n,3); F (m,4) int, -1 in column 3 for triangles; tint (4,) or (n,4); uv None=box projection or (m,4,2)."""
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, np.int64)
        if F.size == 0: return self
        if F.shape[1] == 3: F = np.c_[F, -np.ones(len(F), np.int64)]
        t = np.asarray(tint, float)
        if t.ndim == 1:
            if len(t) == 3: t = np.r_[t, 0.0]
            t = np.tile(t, (len(V), 1))
        if uv is None: uv = box_uv(V, F)
        self.V.append(V); self.F.append(np.where(F >= 0, F + self.nv, -1)); self.UV.append(np.asarray(uv, float)); self.T.append(t)
        self.M.append(np.full(len(F), mat, dtype=object)); self.nv += len(V); return self

    def merge(self, g, m=None, tint=None, mul=None, mats=None):
        """Append another Geo transformed by the 4x4 m. tint: replace tint; mul: multiply rgb; mats: {old: new}."""
        if g.nv == 0: return self
        for V, F, UV, M, t in zip(*g.arrays_blocks()):
            V2 = apply(m, V) if m is not None else V
            if m is not None and np.linalg.det(m[:3, :3]) < 0:
                tri = F[:, 3] < 0; F = F.copy(); UV = UV.copy()
                F[~tri] = F[~tri][:, ::-1]; UV[~tri] = UV[~tri][:, ::-1]
                F[tri, :3] = F[tri][:, [2, 1, 0]]; UV[tri, :3] = UV[tri][:, [2, 1, 0]]
            t2 = t.copy()
            if tint is not None: t2[:, :len(tint)] = tint
            if mul is not None: t2[:, :3] = np.clip(t2[:, :3] * np.asarray(mul)[:3], 0, 1)
            M2 = M if not mats else np.array([mats.get(x, x) for x in M], dtype=object)
            self.V.append(V2); self.F.append(np.where(F >= 0, F + self.nv, -1)); self.UV.append(UV); self.T.append(t2); self.M.append(M2); self.nv += len(V2)
        return self

    def arrays_blocks(self):
        off = 0; Fs = []
        for V, F in zip(self.V, self.F): Fs.append(np.where(F >= 0, F - off, -1)); off += len(V)
        return self.V, Fs, self.UV, self.M, self.T

    def arrays(self):
        if not self.V: return np.zeros((0, 3)), np.zeros((0, 4), np.int64), np.zeros((0, 4, 2)), np.zeros(0, object), np.zeros((0, 4))
        return np.concatenate(self.V), np.concatenate(self.F), np.concatenate(self.UV), np.concatenate(self.M), np.concatenate(self.T)

    def map(self, fn):
        """In-place vertex map fn(P)->P (bending, wobble...)."""
        if not self.V: return self
        P = fn(np.concatenate(self.V)); k = np.cumsum([len(v) for v in self.V])[:-1]; self.V = np.split(P, k); return self

    def tint_map(self, fn):
        """In-place tint map fn(P, T)->T."""
        if not self.V: return self
        P = fn(np.concatenate(self.V), np.concatenate(self.T)); k = np.cumsum([len(v) for v in self.V])[:-1]; self.T = np.split(P, k); return self

    def facing(self, d):
        """Flip whole blocks whose mean normal points against direction d."""
        off = 0
        for i, (V, F) in enumerate(zip(self.V, self.F)):
            L = np.where(F >= 0, F - off, -1); n = face_normals(V, L)
            if (n @ np.asarray(d, float)).mean() < 0:
                tri = F[:, 3] < 0; G = F[:, ::-1].copy(); U = self.UV[i][:, ::-1].copy()
                G[tri] = np.c_[F[tri][:, [2, 1, 0]], F[tri][:, 3]]; U[tri] = self.UV[i][tri][:, [2, 1, 0, 3]]; self.F[i] = G; self.UV[i] = U
            off += len(V)
        return self

    def tris(self):
        return int(sum((F[:, 3] >= 0).sum() * 2 + (F[:, 3] < 0).sum() for F in self.F))

    def bounds(self):
        v = np.concatenate(self.V); return v.min(0), v.max(0)

def face_normals(V, F):
    tri = F[:, 3] < 0; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; d = np.where(tri[:, None], a, V[np.where(tri, F[:, 0], F[:, 3])])
    n = np.cross(c - a, d - b); nt = np.cross(b - a, c - a); n = np.where(tri[:, None], nt, n)
    return unit(n)

def box_uv(V, F):
    """Box projection in metres; v is always 'up' on vertical faces."""
    n = np.abs(face_normals(V, F)); ax = np.argmax(n + np.array([0, 0, 0.12]) * (n[:, 2:3] > 0.75), 1)
    P = V[np.where(F >= 0, F, F[:, :1])]; uv = np.empty((len(F), 4, 2))
    for k, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        m = ax == k; uv[m] = P[m][:, :, (u, v)]
    return uv

# ---------------------------------------------------------------- primitives
def grid(P, mat, tint=WHITE, uv=None, flip=False, closed_u=False, closed_v=False):
    """Welded grid from points (nu,nv,3). Normal = du x dv (flip to invert). uv 'arc' = arc length in metres."""
    P = np.asarray(P, float); nu, nv = P.shape[:2]; idx = np.arange(nu * nv).reshape(nu, nv)
    iu = np.arange(nu if closed_u else nu - 1); iv = np.arange(nv if closed_v else nv - 1)
    A, B = np.meshgrid(iu, iv, indexing='ij'); A = A.ravel(); B = B.ravel(); A2 = (A + 1) % nu; B2 = (B + 1) % nv
    F = np.stack([idx[A, B], idx[A2, B], idx[A2, B2], idx[A, B2]], 1); UV = None
    if isinstance(uv, str) and uv == 'arc':
        Pu = np.concatenate([P, P[:1]], 0) if closed_u else P; Pv = np.concatenate([P, P[:, :1]], 1) if closed_v else P
        lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pu, axis=0), axis=2).mean(1))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pv, axis=1), axis=2).mean(0))]
        UV = np.stack([np.stack([lu[A], lv[B]], 1), np.stack([lu[A + 1], lv[B]], 1), np.stack([lu[A + 1], lv[B + 1]], 1), np.stack([lu[A], lv[B + 1]], 1)], 1)
    elif uv is not None:
        uv = np.asarray(uv, float).reshape(nu * nv, 2); UV = uv[F]
    if flip:
        F = F[:, ::-1]; UV = None if UV is None else UV[:, ::-1]
    t = np.asarray(tint, float)
    if t.ndim == 3: t = t.reshape(nu * nv, -1)
    return Geo().add(P.reshape(-1, 3), F, mat, t, UV)

_BOX_CACHE = {}
def box(sx, sy, sz, mat, tint=WHITE, bevel=0.0, c=(0, 0, 0), skip=''):
    """Box centred in c. bevel>0 chamfers all edges (26 faces, weighted normals make it look rounded).
    skip: string of faces to drop among 'x X y Y z Z' (lower = negative side); only without bevel."""
    h = np.array([sx, sy, sz]) / 2
    if bevel <= 0:
        s = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
        F = {'z': [0, 3, 2, 1], 'Z': [4, 5, 6, 7], 'y': [0, 1, 5, 4], 'Y': [2, 3, 7, 6], 'x': [3, 0, 4, 7], 'X': [1, 2, 6, 5]}
        V = []; Q = []
        for k, f in F.items():      # split vertices per face: hard edges
            if k in skip: continue
            Q.append([len(V) + i for i in range(4)]); V += [s[i] for i in f]
        return Geo().add(np.array(V) * h + np.asarray(c), Q, mat, tint)
    b = min(bevel, h.min() * 0.95)
    if 'bev' not in _BOX_CACHE:
        V = []; key = {}
        for ax in range(3):
            for sg in (-1, 1):
                o = [i for i in range(3) if i != ax]
                for a in (-1, 1):
                    for e in (-1, 1):
                        s3 = [0, 0, 0]; s3[ax] = sg; s3[o[0]] = a; s3[o[1]] = e; key[(ax,) + tuple(s3)] = len(V); V.append((ax, *s3))
        pos = np.array([[s * (1.0 if i == v[0] else 0.8) for i, s in enumerate(v[1:])] for v in V]); Q = []
        def q(ids):
            n = np.cross(pos[ids[1]] - pos[ids[0]], pos[ids[2]] - pos[ids[0]]); ids = list(ids) if np.dot(n, pos[ids].mean(0)) > 0 else list(ids)[::-1]; Q.append(ids if len(ids) == 4 else ids + [-1])
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for sg in (-1, 1):
                ids = []
                for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)): s3 = [0, 0, 0]; s3[ax] = sg; s3[o[0]] = a; s3[o[1]] = e; ids.append(key[(ax,) + tuple(s3)])
                q(ids)
            for a in (-1, 1):
                for e in (-1, 1):
                    ids = []
                    for sg, f in ((-1, o[0]), (1, o[0]), (1, o[1]), (-1, o[1])): s3 = [0, 0, 0]; s3[ax] = sg; s3[o[0]] = a; s3[o[1]] = e; ids.append(key[(f,) + tuple(s3)])
                    q(ids)
        for a in (-1, 1):
            for e in (-1, 1):
                for g in (-1, 1): q([key[(k, a, e, g)] for k in range(3)])
        sg = np.array([v[1:] for v in V], float); main = np.array([[i == v[0] for i in range(3)] for v in V]); _BOX_CACHE['bev'] = (sg, main, np.array(Q))
    sg, main, Q = _BOX_CACHE['bev']
    return Geo().add(sg * np.where(main, h, h - b) + np.asarray(c), Q, mat, tint)

def resample(path, step=None, n=None, closed=False):
    """Uniform resampling of a polyline."""
    p = np.asarray(path, float); p = np.concatenate([p, p[:1]]) if closed else p
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = d[-1]
    n = n or max(2, int(round(L / step)) + 1); t = np.linspace(0, L, n + (1 if closed else 0)); t = t[:-1] if closed else t
    return np.stack([np.interp(t, d, p[:, k]) for k in range(p.shape[1])], 1)

def catmull(pts, n=8, closed=False):
    """Catmull-Rom through points, n samples per span."""
    p = np.asarray(pts, float); m = len(p); out = []
    for i in range(m if closed else m - 1):
        g = lambda k: p[k % m] if closed else p[min(max(k, 0), m - 1)]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(p[-1:])
    return np.concatenate(out)

def frames_along(path, up=(0, 0, 1), closed=False):
    """Parallel-transport frames: returns tangent, normal, binormal (k,3 each)."""
    p = np.asarray(path, float); k = len(p)
    if closed: t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0))
    else: t = unit(np.gradient(p, axis=0))
    u = np.asarray(up, float); n0 = u - t[0] * u.dot(t[0])
    if np.linalg.norm(n0) < 1e-4: n0 = np.cross(t[0], [1, 0, 0]); n0 = n0 if np.linalg.norm(n0) > 1e-4 else np.cross(t[0], [0, 1, 0])
    N = [unit(n0)]
    for i in range(1, k):
        ax = np.cross(t[i - 1], t[i]); s = np.linalg.norm(ax); c = t[i - 1].dot(t[i]); n = N[-1]
        if s > 1e-7:
            ax = ax / s; a = math.atan2(s, c); n = n * math.cos(a) + np.cross(ax, n) * math.sin(a) + ax * ax.dot(n) * (1 - math.cos(a))
        N.append(unit(n - t[i] * n.dot(t[i])))
    N = np.array(N); return t, N, np.cross(t, N)

def tube(path, r, mat, tint=WHITE, sides=8, caps=True, closed=False, up=(0, 0, 1), squash=1.0):
    """Tube along a polyline; r scalar or per-point. squash scales the binormal axis (flat bars)."""
    p = np.asarray(path, float); k = len(p); r = np.broadcast_to(np.asarray(r, float), (k,)); t, N, B = frames_along(p, up, closed)
    a = np.linspace(0, TAU, sides, endpoint=False); P = p[:, None] + (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None] * squash) * r[:, None, None]
    g = grid(P, mat, tint if np.ndim(tint) == 1 else np.repeat(np.asarray(tint, float)[:, None], sides, 1), 'arc', flip=True, closed_u=closed, closed_v=True)
    if caps and not closed:
        for e, rev in ((0, True), (k - 1, False)):
            c = p[e]; ring = P[e]; V = np.r_[ring, c[None]]; F = [[i, (i + 1) % sides, sides] for i in range(sides)]
            F = np.array(F if not rev else [f[::-1] for f in F]); tt = tint if np.ndim(tint) == 1 else np.asarray(tint, float)[e]; g.add(V, F, mat, tt)
    return g

def lathe(profile, mat, tint=WHITE, n=24, a0=0.0, a1=TAU, flute=None, ref=None):
    """Revolve (r,z) profile (from bottom to top, outside view) about Z. flute(angle, r, z)->r modifies radius. Open ends are not capped."""
    pr = np.asarray(profile, float); full = abs(a1 - a0 - TAU) < 1e-6
    a = np.linspace(a0, a1, n + (0 if full else 1), endpoint=not full); R = np.broadcast_to(pr[:, 0][None], (len(a), len(pr))).copy(); Z = np.broadcast_to(pr[:, 1][None], R.shape).copy()
    if flute is not None: R = flute(a[:, None], R, Z)
    P = np.stack([np.cos(a)[:, None] * R, np.sin(a)[:, None] * R, Z], 2)
    lv = np.r_[0, np.cumsum(np.hypot(np.diff(pr[:, 0]), np.diff(pr[:, 1])))]; rr = ref or max(pr[:, 0].max() * 0.7, 1e-3)
    tt = np.asarray(tint, float); tt = np.broadcast_to(tt[None], (len(a), len(pr), tt.shape[-1])) if tt.ndim == 2 else tint
    g = grid(P, mat, tt, None, closed_u=full); idx_u = np.r_[a, a1] * rr
    nu = len(a) if full else len(a) - 1; nv = len(pr) - 1; A, B = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); A = A.ravel(); B = B.ravel()
    g.UV[0] = np.stack([np.stack([idx_u[A], lv[B]], 1), np.stack([idx_u[A + 1], lv[B]], 1), np.stack([idx_u[A + 1], lv[B + 1]], 1), np.stack([idx_u[A], lv[B + 1]], 1)], 1)
    return g

def sweep(profile, path, mat, tint=WHITE, up=(0, 0, 1), closed=False, caps=True, closed_profile=True, flip=False):
    """Mitred sweep. profile (m,2): x = outwards (right of travel), y = along up. path (k,3). Sharp corners of the path are mitred."""
    pr = np.asarray(profile, float); p = np.asarray(path, float); k = len(p); u = unit(up)
    seg = unit(np.roll(p, -1, 0) - p) if closed else unit(np.diff(p, axis=0)); P = np.empty((k, len(pr), 3))
    for i in range(k):
        a = seg[(i - 1) % k] if closed else seg[max(i - 1, 0)]; b = seg[i % k] if closed else seg[min(i, k - 2)]
        sa = unit(np.cross(a, u)); sb = unit(np.cross(b, u)); s = sa + sb; L = np.linalg.norm(s)
        s = sb if L < 1e-6 else s / L; s = s / max(s.dot(sb), 0.25); P[i] = p[i] + pr[:, :1] * s + pr[:, 1:] * u
    g = grid(P, mat, tint, 'arc', flip=flip, closed_u=closed, closed_v=closed_profile)
    if caps and not closed and closed_profile:
        for e, rev in ((0, flip), (k - 1, not flip)):
            F = earclip(pr); F = F[:, ::-1] if rev else F; g.add(P[e], F, mat, tint)
    return g

def earclip(poly):
    """Triangulate a simple 2D polygon (n,2) -> (n-2,3)."""
    P = np.asarray(poly, float); n = len(P); area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); idx = list(range(n)) if area > 0 else list(range(n))[::-1]; out = []
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); guard = 0
    while len(idx) > 3 and guard < 5000:
        guard += 1; ok = False
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(P[a], P[b], P[c]) <= 1e-12: continue
            if any(cr(P[a], P[b], P[q]) >= -1e-12 and cr(P[b], P[c], P[q]) >= -1e-12 and cr(P[c], P[a], P[q]) >= -1e-12 for q in idx if q not in (a, b, c)): continue
            out.append([a, b, c]); idx.pop(i); ok = True; break
        if not ok: idx.pop(0)
    if len(idx) == 3: out.append(idx)
    F = np.array(out); return F if area > 0 else F[:, ::-1]

def extrude(poly, depth, mat, tint=WHITE, bevel=0.0):
    """Extrude a 2D polygon (x,z plane) along Y, centred. bevel chamfers the front/back rims."""
    P = np.asarray(poly, float); area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if area > 0 else P[::-1]
    n = len(P); h = depth / 2; rings = []
    if bevel > 0:
        e0 = unit(P - np.roll(P, 1, 0)); e1 = unit(np.roll(P, -1, 0) - P); nn = unit(np.stack([e0[:, 1] + e1[:, 1], -e0[:, 0] - e1[:, 0]], 1)); Q = P - nn * bevel
        rings = [(Q, -h), (P, -h + bevel), (P, h - bevel), (Q, h)]
    else: rings = [(P, -h), (P, h)]
    R = np.stack([np.c_[q[:, 0], np.full(n, y), q[:, 1]] for q, y in rings], 0)   # (r,n,3)
    g = grid(R, mat, tint, 'arc', closed_v=True); f = earclip(rings[0][0])
    g.add(R[0], f, mat, tint); g.add(R[-1], f[:, ::-1], mat, tint); return g

def spiral(turns=1.5, r0=0.02, r1=0.10, n=28, a0=0.0, ccw=True):
    """2D spiral points (n,2) from the outside to the centre, useful for wrought-iron scrolls."""
    t = np.linspace(0, 1, n); r = r1 + (r0 - r1) * t ** 0.8; a = a0 + (1 if ccw else -1) * turns * TAU * t
    return np.c_[np.cos(a) * r, np.sin(a) * r]

def disc(r, mat, tint=WHITE, n=24, z=0.0, flip=False, rings=1):
    P = [[0, 0, z]];
    for k in range(1, rings + 1):
        a = np.linspace(0, TAU, n, endpoint=False); P += np.c_[np.cos(a) * r * k / rings, np.sin(a) * r * k / rings, np.full(n, z)].tolist()
    F = [[0, 1 + i, 1 + (i + 1) % n, -1] for i in range(n)]
    for k in range(1, rings):
        o = 1 + (k - 1) * n; F += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
    F = np.array(F)
    if flip: F = np.where(F[:, 3:4] < 0, np.c_[F[:, [2, 1, 0]], -np.ones(len(F), int)], F[:, ::-1])
    return Geo().add(P, F, mat, tint)

def ico(r=1.0, sub=2):
    """Icosphere vertices/faces (n,3),(m,3)."""
    t = (1 + 5 ** 0.5) / 2; V = unit(np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float))
    F = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    for _ in range(sub):
        V = list(V); c = {}; F2 = []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in c: c[k] = len(V); V.append(unit((np.array(V[a]) + V[b]) / 2))
            return c[k]
        for a, b, d in F: x, y, z = m(a, b), m(b, d), m(d, a); F2 += [[a, x, z], [b, y, x], [d, z, y], [x, y, z]]
        F = np.array(F2); V = np.array(V)
    return V * r, F

def sphere(r, mat, tint=WHITE, sub=2, scale=(1, 1, 1), c=(0, 0, 0)):
    V, F = ico(1.0, sub); return Geo().add(V * r * np.asarray(scale) + np.asarray(c), F, mat, tint)

# ---------------------------------------------------------------- instanced sets
class Instances:
    """Many copies of one template: matrices (n,4,4) + tint (n,4). Template is authored around its own origin."""
    def __init__(self, name, template):
        self.name, self.template = name, template; self.m, self.t = [], []
    def put(self, m, tint=WHITE): self.m.append(np.asarray(m, float)); self.t.append(tuple(tint) if len(tint) == 4 else tuple(tint) + (0.0,)); return self
    def put_many(self, ms, ts): self.m += [np.asarray(x, float) for x in ms]; self.t += [tuple(x) for x in ts]; return self
    def __len__(self): return len(self.m)

# ---------------------------------------------------------------- planet bending
def bend(P, R):
    """Azimuthal-equidistant wrap: local (x,y,z) around the +Z pole -> planet coordinates (planet centre = origin)."""
    P = np.asarray(P, float); d = np.hypot(P[:, 0], P[:, 1]); th = d / R; k = np.where(d > 1e-9, np.sin(th) / np.maximum(d, 1e-9), 1 / R); h = R + P[:, 2]
    return np.stack([P[:, 0] * k * h, P[:, 1] * k * h, np.cos(th) * h], 1)

def bend_frame(m, R):
    """Rigid placement of an instance matrix on the planet: position bent, axes rotated with the local up."""
    o = m[:3, 3]; d = math.hypot(o[0], o[1]); p = bend(o[None], R)[0]
    if d < 1e-9: rot = np.eye(3)
    else:
        th = d / R; ax = np.array([-o[1], o[0], 0]) / d; c, s = math.cos(th), math.sin(th); x, y, z = ax
        rot = np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
    out = np.eye(4); out[:3, :3] = rot @ m[:3, :3]; out[:3, 3] = p; return out

# ---------------------------------------------------------------- Blender bridge
def to_object(geo, name, mats, collection=None, angle=38.0, weighted=True):
    """Build a Blender object. mats: callable key->bpy material. Writes UVMap, 'tint' (linear RGB + mask)."""
    import bpy
    V, F, UV, M, Tn = geo.arrays(); me = bpy.data.meshes.new(name)
    tri = F[:, 3] < 0; cnt = np.where(tri, 3, 4); flat = F.ravel()[(F >= 0).ravel()]; st = np.r_[0, np.cumsum(cnt)[:-1]]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(flat)); me.loops.foreach_set('vertex_index', flat.astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', st.astype(np.int32))
    keys = list(dict.fromkeys(M.tolist())); lut = {k: i for i, k in enumerate(keys)}
    me.polygons.foreach_set('material_index', np.array([lut[k] for k in M], np.int32))
    for k in keys: me.materials.append(mats(k))
    uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', UV.reshape(-1, 2)[(F >= 0).ravel()].astype(np.float32).ravel())
    at = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); c = np.c_[s2l(Tn[:, :3]), Tn[:, 3]].astype(np.float32); at.data.foreach_set('color', c.ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); me.validate(clean_customdata=False)
    me.set_sharp_from_angle(angle=math.radians(angle)); ob = bpy.data.objects.new(name, me); (collection or bpy.context.scene.collection).objects.link(ob)
    if weighted:
        md = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); md.mode = 'FACE_AREA'; md.keep_sharp = True; md.weight = 60
    return ob

def to_instances(inst, mats, collection=None):
    """Preview an Instances set in Blender as linked duplicates (shared mesh). Tint per object via object color."""
    import bpy
    from mathutils import Matrix
    src = to_object(inst.template, inst.name + '_tpl', mats, collection); out = []
    for i, (m, t) in enumerate(zip(inst.m, inst.t)):
        o = src if i == 0 else bpy.data.objects.new(f'{inst.name}_{i}', src.data)
        if i: (collection or bpy.context.scene.collection).objects.link(o)
        o.matrix_world = Matrix(m.tolist()); c = s2l(t[:3]); o.color = (c[0], c[1], c[2], 1); out.append(o)
    return out
