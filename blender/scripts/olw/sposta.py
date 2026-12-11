# -*- coding: utf-8 -*-
"""Split a Sink by position and move one part (10/12/2026: the old north of Corralejo moves north by planet_layout.C_DY).
Works on whole Geo blocks (one add/merge each: a box, a slab, a sign...). A large block that crosses the line is cut face by
face; a small one goes where its centre is. Instances, lights, colliders, spots and anchors go where their position is."""
import numpy as np
from .core import Geo, Instances
from . import town as TN

WHOLE = {'LAVA'}          # lava shelves are never cut: they go where their middle is

def _append(g, V, F, UV, M, T):
    if len(F) == 0: return
    g.V.append(V); g.F.append(np.where(F >= 0, F + g.nv, -1)); g.UV.append(UV); g.M.append(M); g.T.append(T); g.nv += len(V)

def _sub(V, F, sel):
    F2 = F[sel]; used = np.unique(F2[F2 >= 0]); rm = -np.ones(len(V), np.int64); rm[used] = np.arange(len(used))
    return used, np.where(F2 >= 0, rm[np.maximum(F2, 0)], -1)

def houses(sk, margin=1.7):
    """Boxes of the buildings in a Sink (the hull colliders TN.building makes), grown by margin: whatever lies inside one
    (walls, sills, shutters, awnings, lamps on the facade) goes with that building, never cut by the line."""
    out = []
    for c in sk.col:
        if c.get('kind') != 'hull' or not str(c.get('name', '')).startswith('hull_stone_') or 'pts' not in c: continue
        q = np.asarray(c['pts'], float).reshape(-1, 3); lo, hi = q.min(0), q.max(0)
        if (hi[0] - lo[0]) * (hi[1] - lo[1]) > 12 and hi[2] - lo[2] > 2.5: out.append((lo[:2] - margin, hi[:2] + margin, (lo[:2] + hi[:2]) / 2))
    return out

def _house_of(lo, hi, hs):
    c = (lo + hi) / 2; best = None
    for h0, h1, hc in hs:
        if (lo >= h0).all() and (hi <= h1).all() and (best is None or np.linalg.norm(hc - c) < np.linalg.norm(best - c)): best = hc
    return best

def split_geo(g, pred, small=3.0, hs=()):
    """-> (geo where pred(x, y) is true, geo where it is false). hs: houses() boxes, decided by the building's centre."""
    a, b = Geo(), Geo()
    for V, F, UV, M, T in zip(*g.arrays_blocks()):
        if len(F) == 0: continue
        hc = _house_of(V[:, :2].min(0), V[:, :2].max(0), hs) if len(hs) else None
        if hc is None and len(M) and set(np.asarray(M).ravel().tolist()) <= WHOLE: hc = (V[:, :2].min(0) + V[:, :2].max(0)) / 2
        if hc is not None: _append(a if pred(np.array([hc[0]]), np.array([hc[1]]))[0] else b, V, F, UV, M, T); continue
        p = pred(V[:, 0], V[:, 1])
        if p.all() or not p.any(): _append(a if p.all() else b, V, F, UV, M, T); continue
        ext = V[:, :2].max(0) - V[:, :2].min(0)
        if ext.max() < small:
            c = V.mean(0); _append(a if pred(np.array([c[0]]), np.array([c[1]]))[0] else b, V, F, UV, M, T); continue
        fc = np.array([V[f[f >= 0]].mean(0) for f in F]); s = pred(fc[:, 0], fc[:, 1])
        for dst, sel in ((a, s), (b, ~s)):
            if sel.any(): used, F3 = _sub(V, F, sel); _append(dst, V[used], F3, UV[sel], M[sel], T[used])
    return a, b

def _xy(c):
    if 'pts' in c: q = np.asarray(c['pts'], float).reshape(-1, 3); return q.mean(0)
    for k in ('V', 'verts', 'P'):
        if k in c: return np.asarray(c[k], float).reshape(-1, 3).mean(0)
    return None

def split(sk, pred, small=3.0):
    """-> (Sink of what pred(x, y) selects, Sink of the rest). sk is consumed."""
    a, b = TN.Sink(), TN.Sink(); a.spots, b.spots = {}, {}
    hs = houses(sk); a.g, b.g = split_geo(sk.g, pred, small=small, hs=hs)
    def one(p):
        p = np.asarray(p, float).reshape(-1)[:2]; hc = _house_of(p, p, hs); q = p if hc is None else hc
        return bool(pred(np.array([q[0]], float), np.array([q[1]], float))[0])
    for name, s in sk.inst.items():
        for dst in (a, b): dst.inst[name] = Instances(name, s.template)
        for m, t in zip(s.m, s.t): (a if one(np.asarray(m)[:3, 3]) else b).inst[name].put(m, t)
    for l in sk.lights: (a if one(l['pos']) else b).lights.append(l)
    for c in sk.col:
        if c.get('kind') == 'mesh' and len(c.get('idx', ())) > 1:          # a walkable mesh is cut triangle by triangle
            P = np.asarray(c['pts'], float); I = np.asarray(c['idx']).reshape(-1, 3); C = P[I].mean(1)
            sel = np.array([bool(one(q)) for q in C[:, :2]])
            for part, m in ((a, sel), (b, ~sel)):
                if not m.any(): continue
                J = I[m]; u, inv = np.unique(J.ravel(), return_inverse=True)
                part.col.append(dict(c, name=c['name'] + ('' if m.all() else ('_n' if part is a else '_s')), pts=P[u], idx=inv.reshape(-1, 3)))
            continue
        q = _xy(c); (a if q is not None and one(q) else b).col.append(c)
    for k, v in getattr(sk, 'spots', {}).items(): (a if one(np.asarray(v, float)) else b).spots[k] = v
    for an in sk.anchors: (a if one(np.asarray(an['m'])[:3, 3]) else b).anchors.append(an)
    for dst in (a, b): dst.inst = {k: v for k, v in dst.inst.items() if len(v)}
    return a, b

def transform(sk, M4):
    """Moves a whole Sink by a 4x4 matrix (a turn about z and a shift)."""
    M4 = np.asarray(M4, float); R3, t = M4[:3, :3], M4[:3, 3]
    sk.g.map(lambda P: P @ R3.T + t)
    for s in sk.inst.values(): s.m = [M4 @ np.asarray(m, float) for m in s.m]
    sk.lights = [dict(l, pos=tuple(np.asarray(l['pos'], float) @ R3.T + t)) for l in sk.lights]
    for c in sk.col:
        for k in ('pts', 'V', 'verts', 'P'):
            if k in c: c[k] = np.asarray(c[k], float).reshape(-1, 3) @ R3.T + t
    sk.spots = {k: np.asarray(v, float) @ R3.T + t for k, v in getattr(sk, 'spots', {}).items()}
    for an in sk.anchors: an['m'] = M4 @ np.asarray(an['m'], float)
    return sk

def move(sk, dy):
    """Translate a whole Sink by dy along local y (north)."""
    T4 = np.eye(4); T4[1, 3] = dy; d = np.array([0.0, dy, 0.0])
    sk.g.map(lambda P: P + d)
    for s in sk.inst.values(): s.m = [T4 @ np.asarray(m, float) for m in s.m]
    sk.lights = [dict(l, pos=tuple(np.asarray(l['pos'], float) + d)) for l in sk.lights]
    for c in sk.col:
        for k in ('pts', 'V', 'verts', 'P'):
            if k in c: c[k] = np.asarray(c[k], float).reshape(-1, 3) + d
    sk.spots = {k: np.asarray(v, float) + d for k, v in getattr(sk, 'spots', {}).items()}
    for an in sk.anchors: an['m'] = T4 @ np.asarray(an['m'], float)
    return sk
