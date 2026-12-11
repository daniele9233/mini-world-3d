# -*- coding: utf-8 -*-
"""OLW architecture: Italian town houses. A facade lives in its own frame: x to the right (seen from outside), z up, wall plane y=0,
outside is -Y, inside +Y. A building is a CCW footprint (interior on the left of each edge), side 0 = front."""
import math
import numpy as np
from .core import *

TRAV = hexc('#d8c9ac', .25); STONE_D = hexc('#b9ab92', .4); IRON = hexc('#2a2624', .3); COPPER = hexc('#6b4f3f', .4); GLASSC = hexc('#1c2126')
WOOD_D = hexc('#4a3323', .3); WOOD_M = hexc('#6d4a2f', .3)

# ------------------------------------------------------------------ wall surface with openings
def _cuts(a, b, extra, step):
    v = sorted({round(x, 4) for x in [a, b] + [e for e in extra if a - 1e-6 <= e <= b + 1e-6]}); out = [v[0]]
    for x in v[1:]:
        n = max(1, int(math.ceil((x - out[-1]) / step - 1e-6))); s = out[-1]
        out += [s + (x - s) * k / n for k in range(1, n + 1)]
    return np.array(out)

def arc_pts(o, n=14):
    """Arch curve from right springing to left springing (seen from outside) for an arched opening."""
    x0, x1, z1, r = o['x0'], o['x1'], o['z1'], o.get('rise', 0); cx = (x0 + x1) / 2; hw = (x1 - x0) / 2; zs = z1 - r
    a = np.linspace(0, math.pi, n + 1); return np.c_[cx + np.cos(a) * hw, zs + np.sin(a) * r]

def wall(x0, x1, z0, z1, openings, mat, tint_fn, du=.5, uvo=(0, 0), top_fn=None):
    """Plaster surface facing -Y with rectangular/arched holes. tint_fn(P(n,3))->(n,4)."""
    xs = _cuts(x0, x1, [o[k] for o in openings for k in ('x0', 'x1')], du); zs = _cuts(z0, z1, [o[k] for o in openings for k in ('z0', 'z1')] + [o['z1'] - o.get('rise', 0) for o in openings], du)
    X, Z = np.meshgrid(xs, zs, indexing='ij'); Zt = Z if top_fn is None else z0 + (Z - z0) * ((top_fn(X) - z0) / (z1 - z0))
    P = np.stack([X, np.zeros_like(X), Zt], -1).reshape(-1, 3); idx = np.arange(X.size).reshape(X.shape); cx = (xs[:-1] + xs[1:]) / 2; cz = (zs[:-1] + zs[1:]) / 2
    keep = np.ones((len(cx), len(cz)), bool)
    for o in openings: keep &= ~((cx[:, None] > o['x0']) & (cx[:, None] < o['x1']) & (cz[None] > o['z0']) & (cz[None] < o['z1']))
    A, B = np.nonzero(keep); F = np.stack([idx[A, B], idx[A + 1, B], idx[A + 1, B + 1], idx[A, B + 1]], 1); uv = P[:, [0, 2]] + np.asarray(uvo)
    used = np.unique(F); lut = -np.ones(len(P), int); lut[used] = np.arange(len(used)); g = Geo().add(P[used], lut[F], mat, tint_fn(P[used]), uv[F])
    for o in openings:                                    # spandrels of arched holes
        r = o.get('rise', 0)
        if r <= 0: continue
        arc = arc_pts(o); n = len(arc) - 1; h = n // 2
        for cor, seq in (((o['x1'], o['z1']), arc[:h + 1]), ((o['x0'], o['z1']), arc[h:])):
            V = np.array([cor] + seq.tolist()); V3 = np.c_[V[:, 0], np.zeros(len(V)), V[:, 1]]; f = np.array([[0, i + 1, i + 2] for i in range(len(seq) - 1)])
            e1 = V3[f[0][1]] - V3[f[0][0]]; e2 = V3[f[0][2]] - V3[f[0][0]]
            if np.cross(e1, e2)[1] > 0: f = f[:, ::-1]
            F4 = np.c_[f, -np.ones(len(f), int)]; g.add(V3, F4, mat, tint_fn(V3), (V + np.asarray(uvo))[np.where(F4 >= 0, F4, 0)])
    return g

def reveal(o, depth, mat, tint_fn, sill=True, uvo=(0, 0)):
    """Jambs/soffit of a hole, from y=0 to y=depth, facing inside the hole."""
    x0, x1, z0, z1, r = o['x0'], o['x1'], o['z0'], o['z1'], o.get('rise', 0)
    if r > 0: path = np.r_[[[x1, z0]], arc_pts(o), [[x0, z0]]]
    else: path = np.array([[x1, z0], [x1, z1], [x0, z1], [x0, z0]])
    if sill: path = np.r_[path, path[:1]]
    path = np.concatenate([np.linspace(path[i], path[i + 1], max(2, int(np.linalg.norm(path[i + 1] - path[i]) / .6) + 1))[:-1] for i in range(len(path) - 1)] + [path[-1:]])
    ys = np.array([0, depth * .5, depth]); P = np.stack([np.stack([np.r_[p[0], y, p[1]] for y in ys]) for p in path]); P = P.reshape(len(path), 3, 3)
    g = grid(P, mat, tint_fn(P.reshape(-1, 3)).reshape(len(path), 3, 4), 'arc')
    n = face_normals(*g.arrays()[:2]); c = g.V[0][g.F[0]].mean(1); mid = np.array([(x0 + x1) / 2, 0, (z0 + z1) / 2]); d = mid - c; d[:, 1] = 0
    if (n * d).sum(1).mean() < 0: g.F[0] = g.F[0][:, ::-1]; g.UV[0] = g.UV[0][:, ::-1]
    return g

# ------------------------------------------------------------------ joinery
def shutter(w, h, tint, rng, louvers=True, pitch=.05):
    """Louvered leaf, hinge at x=0, extends +x, z from 0 to h, outer face towards -Y."""
    g = Geo(); t = .036; st = min(.06, w * .16); mk = lambda dv=.05: jitter(rng, tint, dv, .012)
    for x in (st / 2, w - st / 2): g.merge(box(st, t, h, 'WOODPAINT', mk(), .005), T(x, 0, h / 2))
    rails = [(.085, .0425), (.075, h * rng.uniform(.47, .53)), (.075, h - .0375)]
    for rh, z in rails: g.merge(box(w - 2 * st + .004, t * .92, rh, 'WOODPAINT', mk(), .004), T(w / 2, 0, z))
    if not louvers:
        for (a, za), (b, zb) in zip(rails[:-1], rails[1:]):
            lo, hi = za + a / 2, zb - b / 2; g.merge(box(w - 2 * st, t * .4, hi - lo, 'WOODPAINT', mk()), T(w / 2, 0, (lo + hi) / 2)); g.merge(box(w - 2 * st - .07, t * .75, hi - lo - .07, 'WOODPAINT', mk(), .012), T(w / 2, 0, (lo + hi) / 2))
        return g
    proto = box(w - 2 * st + .004, pitch, .0095, 'WOODPAINT', WHITE, 0, skip='xX')
    for (a, za), (b, zb) in zip(rails[:-1], rails[1:]):
        lo, hi = za + a / 2, zb - b / 2; n = max(2, int((hi - lo) / pitch)); tilt = rng.uniform(.66, .8)
        for i in range(n): g.merge(proto, T(w / 2, 0, lo + (i + .5) * (hi - lo) / n) @ Rx(tilt + rng.normal(0, .012)), tint=mk(.07))
    return g

def window_unit(w, h, tint, rng, lit=0.0, panes=3, rise=0.0, glass=(0.10, 0.11, 0.13)):
    """Casement window filling w x h (origin bottom centre), front face at y=0, glass at y=.035."""
    g = Geo(); f = .055; mk = lambda: jitter(rng, tint, .04, .01)
    for x in (-w / 2 + f / 2, w / 2 - f / 2): g.merge(box(f, .07, h, 'WOODPAINT', mk(), .006), T(x, .02, h / 2))
    for z in (f / 2, h - f / 2): g.merge(box(w - 2 * f, .07, f, 'WOODPAINT', mk(), .006), T(0, .02, z))
    g.merge(box(.085, .08, h - 2 * f, 'WOODPAINT', mk(), .008), T(0, .014, h / 2)); hw = (w - 2 * f - .085) / 2
    for s in (-1, 1):
        cx = s * (.0425 + hw / 2)
        for k in range(1, panes): g.merge(box(hw, .03, .026, 'WOODPAINT', mk(), .004), T(cx, .03, f + (h - 2 * f) * k / panes))
        for e in (-1, 1): g.merge(box(.03, .045, h - 2 * f, 'WOODPAINT', mk(), .004), T(cx + e * (hw / 2 - .015), .02, h / 2))
        g.add([[cx - hw / 2, .038, f], [cx + hw / 2, .038, f], [cx + hw / 2, .038, h - f], [cx - hw / 2, .038, h - f]], [[0, 1, 2, 3]], 'WINDOW', tuple(glass) + (lit,), np.array([[[cx - hw / 2, f], [cx + hw / 2, f], [cx + hw / 2, h - f], [cx - hw / 2, h - f]]]))
    g.merge(sphere(.016, 'BRASS', hexc('#8a6a3a'), 1), T(.018, -.034, h * .45))
    return g

def door_leaf(w, h, tint, rng, panels=3, style='panel'):
    """Panelled wooden leaf, origin bottom-left, front towards -Y."""
    g = Geo(); t = .055; st = .1; mk = lambda dv=.05: jitter(rng, tint, dv, .012); mat = 'WOODPAINT' if style != 'wood' else 'WOOD'
    for x in (st / 2, w - st / 2): g.merge(box(st, t, h, mat, mk(), .008), T(x, 0, h / 2))
    cuts = np.linspace(0, h, panels + 1); cuts[1:-1] += rng.uniform(-.02, .02, panels - 1) + (.08 if panels == 3 else 0)
    for i, z in enumerate(cuts): rh = .16 if i == 0 else .11; g.merge(box(w - 2 * st + .004, t * .94, rh, mat, mk(), .006), T(w / 2, 0, min(max(z, rh / 2), h - rh / 2)))
    for a, b in zip(cuts[:-1], cuts[1:]):
        lo, hi = a + (.16 if a == 0 else .055), b - .055; pw, ph = w - 2 * st, hi - lo
        g.merge(box(pw, t * .35, ph, mat, mk()), T(w / 2, .008, (lo + hi) / 2)); g.merge(box(pw - .09, t * .62, ph - .09, mat, mk(), .022), T(w / 2, -.004, (lo + hi) / 2))
    return g

def grille(w, h, rng, bars=None):
    """Ground-floor iron grate, origin bottom centre, protrudes 6 cm."""
    g = Geo(); n = bars or max(3, int(w / .14)); tn = IRON
    for i in range(n): x = -w / 2 + w * (i + .5) / n; g.merge(tube([[x, 0, -.03], [x, 0, h + .03]], .0095, 'IRON', tn, 6))
    for z in np.linspace(.08, h - .08, 3): g.merge(box(w + .06, .012, .034, 'IRON', tn, .003), T(0, .004, z))
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n
        for z in np.linspace(.08, h - .08, 3)[1:2]: g.merge(sphere(.019, 'IRON', tn, 1, (1, 1, .8)), T(x, -.006, z))
    return g.map(lambda p: p + np.array([0, -.05, 0]))

# ------------------------------------------------------------------ stone parts
def moulding(kind, s=1.0):
    """Profiles (x outwards, y up), CCW, starting on the wall at the bottom."""
    P = {'sill': [(0, 0), (.06, 0), (.085, .015), (.09, .05), (.075, .068), (0, .075)],
         'band': [(0, 0), (.028, 0), (.034, .012), (.034, .1), (.028, .112), (0, .112)],
         'string': [(0, 0), (.02, 0), (.03, .02), (.03, .045), (.06, .06), (.075, .085), (.075, .115), (.05, .13), (0, .14)],
         'cornice': [(0, 0), (.03, 0), (.04, .03), (.04, .07), (.08, .10), (.11, .16), (.16, .20), (.22, .22), (.23, .25), (.23, .31), (.27, .33), (.31, .38), (.32, .42), (.30, .44), (0, .46)],
         'hood': [(0, 0), (.03, 0), (.045, .03), (.09, .05), (.12, .085), (.13, .12), (.11, .135), (0, .15)],
         'plinthcap': [(0, 0), (.05, 0), (.055, .02), (.03, .06), (0, .07)]}[kind]
    return np.array(P) * s

def run_moulding(x0, x1, z, kind, mat, tint, s=1.0, ends=True, step=.6, y0=0.0):
    """Straight moulding along the facade with closed/returned ends."""
    n = max(2, int((x1 - x0) / step) + 1); xs = np.linspace(x0, x1, n); pr = moulding(kind, s); pts = np.c_[xs, np.full(n, y0), np.full(n, z)]
    if ends:
        d = pr[:, 0].max();
        return sweep(pr, np.r_[[[x0, y0 + .02, z]], pts, [[x1, y0 + .02, z]]], mat, tint, caps=False) if False else sweep(pr, pts, mat, tint)
    return sweep(pr, pts, mat, tint, caps=False)

def quoins(h, rng, tint, side=1, z0=0.0, mat='STONE'):
    """Corner blocks on both faces of a vertical corner at x=0; side=+1 blocks extend to +x."""
    g = Geo(); z = z0; i = 0
    while z < h - .12:
        hh = min(rng.uniform(.27, .33), h - z); L, D = (.46, .24) if i % 2 == 0 else (.27, .42); L *= rng.uniform(.94, 1.06); D *= rng.uniform(.95, 1.05)
        g.merge(box(L, D, hh - .012, mat, jitter(rng, tint, .07, .012), .014), T(side * (L / 2 - .028), D / 2 - .028, z + hh / 2)); z += hh; i += 1
    return g

def plinth(x0, x1, h, rng, tint, openings=(), mat='STONE', t=.05, grime=1.0):
    g = Geo(); spans = [(x0, x1)]
    for o in sorted(openings, key=lambda o: o['x0']):
        if o['z0'] > h * .6: continue
        ns = []
        for a, b in spans:
            lo, hi = o['x0'] - o.get('sw', .0), o['x1'] + o.get('sw', .0)
            if hi <= a or lo >= b: ns.append((a, b)); continue
            if lo > a: ns.append((a, lo))
            if hi < b: ns.append((hi, b))
        spans = ns
    for a, b in spans:
        if b - a < .05: continue
        n = max(1, int(round((b - a) / 1.15))); e = np.linspace(a, b, n + 1); e[1:-1] += rng.uniform(-.09, .09, n - 1)
        for p, q in zip(e[:-1], e[1:]):
            hh = h * rng.uniform(.985, 1.015); tn = np.tile(jitter(rng, tint, .06, .01), (24, 1)); gb = box(q - p - .006, .10 + t, hh, mat, WHITE, .014); gb.T[0] = tn.copy(); zz = gb.V[0][:, 2]; gb.T[0][:, 3] = np.clip(.75 - (zz + hh / 2) / hh * .6, .15, .8) * grime; g.merge(gb, T((p + q) / 2, -t + (.10 + t) / 2, hh / 2))
    return g

def corbel(d, h, t, tint, rng):
    """S-scroll bracket in profile (y outwards = -Y)."""
    k = np.array([(0, 0), (.10, .02), (.20, .10), (.26, .24), (.40, .36), (.62, .46), (.84, .60), (.96, .78), (.98, .92), (.90, 1.0), (0, 1.0)]); k = catmull(k[:9], 4); k = np.r_[k, [[.98, .93], [.93, 1.0], [0, 1.0]]]
    g = extrude(np.c_[k[:, 0] * d, k[:, 1] * h], t, 'STONE', jitter(rng, tint, .05, .01), bevel=.012); g.merge(lathe([(0, -t * .58), (h * .10, -t * .58), (h * .12, -t * .5), (h * .12, t * .5), (h * .10, t * .58), (0, t * .58)], 'STONE', tint, 14), T(d * .86, 0, h * .80) @ Rx(math.pi / 2))
    return Geo().merge(g, Rz(-math.pi / 2))

def balcony(w, d, rng, tint=TRAV, rail='belly', rh=.98, corbels=2, slab='STONE', rail_t=None):
    """Origin: wall plane, centre, top of slab at z=0."""
    g = Geo(); sh = .13; prof = np.array([(-.02, 0), (.0, -.005), (.015, -.02), (.018, -.05), (.0, -.065), (-.01, -.085), (-.03, -.10), (-.035, -.13), (-.1, -.13), (-.1, 0)])[::-1]
    g.merge(box(w - .04, d - .02, sh, slab, jitter(rng, tint, .04, .01)), T(0, -d / 2 + .02, -sh / 2)); path = np.array([[-w / 2, 0, 0], [-w / 2, -d, 0], [w / 2, -d, 0], [w / 2, 0, 0]]); g.merge(sweep(prof, path, slab, jitter(rng, tint, .04, .01), caps=False))
    xs = np.linspace(-w / 2 + .22, w / 2 - .22, corbels)
    for x in xs: g.merge(corbel(d * .78, .36, .14, tint, rng), T(x, 0, -sh - .36))
    g.merge(railing([(-w / 2 + .05, -.02), (-w / 2 + .05, -d + .06), (w / 2 - .05, -d + .06), (w / 2 - .05, -.02)], rh, rng, rail, tint=IRON if rail_t is None else rail_t)); return g

def roller_blind(w, h, tint, rng, drop=None):
    """Spanish persiana enrollable: aluminium slats let down from the top of the opening, a bottom bar and two side guides.
    Origin: bottom centre of the opening, in the plane of the blind (the window frame is behind it, +y).
    Light is baked per vertex, so no part enters another one (a closed-in vertex bakes black) and the curtain is one
    corrugated sheet with columns across the width, so the shade of the reveal reaches its middle."""
    mul = lambda c, k: tuple(v * k for v in c[:3]) + tuple(c[3:])
    g = Geo(); drop = h * float(rng.choice([.12, .28, .45, .62, .9])) if drop is None else drop
    drop = float(np.clip(drop, .03, h - .06)); n = max(2, min(30, int(round(drop / .052)))); sh = drop / n
    gw, gx = .03, w / 2 - .0165                       # side guides, 1.5 mm inside the blind's width
    wi = 2 * (gx - gw / 2) - .004                     # curtain and bar: 2 mm clear of each guide
    xs = np.linspace(-wi / 2, wi / 2, max(2, int(math.ceil(wi / .24))) + 1)
    zt = h - .003; prof = [(.006, zt)]; tp = [mul(tint, .86)]           # (y, z) from the top down: joint, front, front, joint
    for i in range(n):
        z0 = zt - i * sh; ti = jitter(rng, tint, .015, .004)
        prof += [(-.007, z0 - .18 * sh), (-.007, z0 - .82 * sh), (.006, z0 - sh)]; tp += [ti, ti, mul(ti, .86)]
    prof, tp = prof[::-1], np.array(tp[::-1], float)                     # bottom up: du x dv faces out (-y)
    g.merge(grid(np.array([[(x, y, z) for y, z in prof] for x in xs]), 'PAINTMETAL', np.repeat(tp[None], len(xs), 0), 'arc'))
    g.merge(box(wi, .026, .034, 'PAINTMETAL', mul(tint, .9), .006), T(0, -.001, zt - drop - .02))
    for s in (-1, 1): g.merge(box(gw, .045, h - .008, 'PAINTMETAL', mul(tint, .93), .004), T(s * gx, .004, h / 2))
    return g

def railing(path, h, rng, style='belly', pitch=.105, tint=IRON):
    """Wrought-iron railing along a 2D polyline."""
    g = Geo(); p = np.array(path, float); top = np.c_[p, np.full(len(p), h)]; bot = np.c_[p, np.full(len(p), .07)]
    g.merge(sweep([(-.02, -.006), (.02, -.006), (.024, 0), (.02, .009), (0, .013), (-.02, .009), (-.024, 0)], top, 'IRON', tint)); g.merge(sweep([(-.012, -.005), (.012, -.005), (.012, .005), (-.012, .005)], bot, 'IRON', tint)); g.merge(sweep([(-.01, -.004), (.01, -.004), (.01, .004), (-.01, .004)], np.c_[p, np.full(len(p), h - .13)], 'IRON', tint))
    for q in p[[0, -1]]: g.merge(box(.022, .022, h, 'IRON', tint, .003), T(q[0], q[1], h / 2))
    for a, b in zip(p[:-1], p[1:]):
        L = np.linalg.norm(b - a); n = max(1, int(round(L / pitch))); dirv = (b - a) / L; out = np.array([dirv[1], -dirv[0]])
        for i in range(1, n if True else n + 1):
            q = a + (b - a) * i / n; k = i % 4
            if style == 'belly':
                z = np.array([.07, .16, .28, .42, .58, .72, h - .13]); off = np.array([0, .045, .085, .085, .045, .012, 0]); pts = np.c_[q[0] + out[0] * off, q[1] + out[1] * off, z]; pts = catmull(pts, 2)
            else: pts = np.array([[q[0], q[1], .07], [q[0], q[1], h - .13]])
            g.merge(tube(pts, .0072, 'IRON', tint, 5, caps=False))
            if style == 'scroll' and k == 2:
                for s in (-1, 1):
                    sp = spiral(1.25, .012, .052, 22, math.pi / 2, s > 0); zc = h * .5 + s * .105; pp = np.c_[q[0] + dirv[0] * sp[:, 0], q[1] + dirv[1] * sp[:, 0], zc + sp[:, 1]]; g.merge(tube(pp, .0058, 'IRON', tint, 5))
            if k == 0: g.merge(sphere(.017, 'IRON', tint, 1, (1, 1, .75)), T(q[0] + (out[0] * .012 if style == 'belly' else 0), q[1] + (out[1] * .012 if style == 'belly' else 0), h - .17))
            c = q; ring = spiral(1.0, .034, .034, 14, 0, True)
            if i < n and style != 'plain': m = (q + a + (b - a) * (i + 1) / n) / 2; g.merge(tube(np.c_[m[0] + dirv[0] * ring[:, 0], m[1] + dirv[1] * ring[:, 0], h - .065 + ring[:, 1]], .005, 'IRON', tint, 4, caps=False))
    return g

# ------------------------------------------------------------------ roof
def tile_template():
    """One coppo unit: convex cover + concave channel. Lower end at y=0, up-slope +Y, pitch .215 (x), row step .345. ~38 triangles."""
    g = Geo(); L = .47; a = np.linspace(0, math.pi, 6)
    def cover(y, r, h, z): return np.stack([np.cos(a) * r, np.full(6, y), np.sin(a) * h + z], 1)
    P = np.stack([cover(0, .103, .088, .030), cover(L, .080, .070, -.004)], 1); t = np.tile(np.array([1, 1, 1, .1]), (6, 2, 1)); t[:, 1, :3] = .76; t[:, 1, 3] = .6; g.merge(grid(P, 'ROOF', t, 'arc').facing((0, 0, 1)))
    lip = np.stack([cover(0, .103, .088, .030), cover(0, .084, .068, .030)], 1); g.merge(grid(lip, 'ROOF', np.array([.74, .70, .68, .3]), 'arc').facing((0, -1, 0)))
    b = np.linspace(math.pi, TAU, 5); ch = lambda y, r, z: np.stack([np.cos(b) * r + .1075, np.full(5, y), np.sin(b) * .052 + z], 1)
    P = np.stack([ch(-.01, .098, .058), ch(L, .085, .034)], 1); t = np.tile(np.array([.62, .58, .56, .55]), (5, 2, 1)); g.merge(grid(P, 'ROOF', t, 'arc').facing((0, 0, 1)))
    return g

ROOF_PAL = [hexc(c, .2) for c in ('#a8623f', '#b5714b', '#96553a', '#c08a5c', '#8c5540', '#ad7a56', '#82573f', '#c69a6c', '#9e6a4a', '#b98d62')]

def roof_tiles(poly, inst, rng, palette=ROOF_PAL, mossy=.15):
    """Fill a planar roof polygon (k,3), first edge = eave (left to right seen from outside/below), with tile instances."""
    p = np.array(poly, float); o = p[0]; x = unit(p[1] - p[0]); n = unit(np.cross(p[1] - p[0], p[-1] - p[0])); n = n if n[2] > 0 else -n; y = np.cross(n, x)
    if y[2] < 0: y = -y
    x = np.cross(y, n); uv = np.stack([(p - o) @ x, (p - o) @ y], 1); lo, hi = uv.min(0), uv.max(0); px, py = .215, .345
    def inside(q):
        c = np.zeros(len(q), bool); k = len(uv); j = k - 1
        for i in range(k):
            a, b = uv[i], uv[j]; m = ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0]); c ^= m; j = i
        return c
    nx = int((hi[0] - lo[0]) / px) + 1; ny = int((hi[1] - lo[1]) / py) + 1; I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); q = np.c_[lo[0] + (I.ravel() + .5) * px * ((hi[0] - lo[0]) / (nx * px) if nx else 1), lo[1] + J.ravel() * py + .02]
    ok = inside(q + [0, .12]); q = q[ok]; rowj = J.ravel()[ok]; P0 = o + q[:, :1] * x + q[:, 1:] * y; pat = fbm(np.c_[P0 * .55], 3, 5)
    for k in range(len(q)):
        a = rng.normal(0, .016); m = frame(P0[k] + n * rng.uniform(0, .012), x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a), n) @ S(rng.uniform(.97, 1.03), 1, rng.uniform(.95, 1.06))
        c = np.array(palette[int(rng.integers(len(palette)))]); c = c * .72 + np.array(palette[int((pat[k] * .5 + .5) * .999 * len(palette))]) * .28; mo = max(0, pat[k] + rng.normal(0, .2) - .25) * mossy * 4; c = np.r_[c[:3] * (1 - mo) + np.array([.42, .42, .30]) * mo, .2 + mo]
        inst.put(m, jitter(rng, tuple(np.clip(c, 0, 1)), .07, .012))

def ridge_tiles(a, b, inst, rng, palette=ROOF_PAL):
    """Single row of cover tiles along a ridge/hip/verge from a to b."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, int(L / .36)); d = (b - a) / L
    for k in range(n):
        m = look_frame(a + d * (k * L / n) + np.array([0, 0, .03]), d) @ S(1.12, 1.0, 1.1) @ T(0, 0, 0); inst.put(m, jitter(rng, palette[int(rng.integers(len(palette)))], .08, .012))

def ridge_template():
    g = Geo(); L = .47; a = np.linspace(-.15, math.pi + .15, 9); c = lambda y, r, z: np.stack([np.cos(a) * r, np.full(9, y), np.sin(a) * r * .92 + z], 1)
    P = np.stack([c(0, .118, .012), c(L, .098, -.012)], 1); g.merge(grid(P, 'ROOF', np.array([1, 1, 1, .2]), 'arc').facing((0, 0, 1))); lip = np.stack([c(0, .118, .012), c(0, .1, .012)], 1); g.merge(grid(lip, 'ROOF', np.array([.75, .72, .7, .3]), 'arc').facing((0, -1, 0)))
    return g

def eaves(e0, e1, out, rise_dir, rng, ov, kind='rafter', tint=WOOD_D):
    """Underside of an overhanging eave from e0 to e1 (points at wall top, left->right seen from outside). out = outward unit (xy), rise_dir = unit vector going up the slope (towards the ridge)."""
    g = Geo(); e0, e1 = np.array(e0, float), np.array(e1, float); L = np.linalg.norm(e1 - e0); x = (e1 - e0) / L; down = -np.asarray(rise_dir)
    n = max(2, int(L / .46)); tip = down * (ov / max(1e-6, abs(np.dot(down, out))))
    for i in range(n + 1):
        c = e0 + x * (L * i / n if 0 < i < n else (.06 if i == 0 else L - .06)); m = frame(c + tip * .46 - np.array([0, 0, .075]), x, -down, np.cross(x, -down)); h = np.linalg.norm(tip); g.merge(box(.085, h * 1.1, .115, 'WOOD', jitter(rng, tint, .12, .015), .012), m)
        g.merge(box(.085, .07, .07, 'WOOD', jitter(rng, tint, .12, .015), .02), frame(c + tip * 1.02 - np.array([0, 0, .058]), x, -down, np.cross(x, -down)))
    P = np.stack([np.stack([e0 + x * L * t + np.array([0, 0, -.012]), e0 + x * L * t + tip * 1.04 + np.array([0, 0, -.012])]) for t in np.linspace(0, 1, max(2, int(L / .6) + 1))]); gg = grid(P, 'PLANKS', np.array([.62, .55, .5, .2]), 'arc')
    if face_normals(gg.V[0], gg.F[0])[:, 2].mean() > 0: gg.F[0] = gg.F[0][:, ::-1]; gg.UV[0] = gg.UV[0][:, ::-1]
    g.merge(gg); P2 = P + np.array([0, 0, .03]); g2 = grid(P2, 'ROOF', np.array([.5, .42, .38, .3]), 'arc');
    if face_normals(g2.V[0], g2.F[0])[:, 2].mean() < 0: g2.F[0] = g2.F[0][:, ::-1]
    g.merge(g2); return g, tip

def gutter(a, b, out, rng, tint=COPPER):
    """Half-round gutter from a to b (eave edge)."""
    a, b = np.array(a, float), np.array(b, float); x = unit(b - a); r = .062; th = np.linspace(math.pi, TAU, 7); o = np.r_[np.asarray(out)[:2], 0]; n = max(2, int(np.linalg.norm(b - a) / .8) + 1)
    P = np.stack([a + (b - a) * t for t in np.linspace(0, 1, n)]); cen = o * (r + .015); ring = lambda rr: np.stack([np.cos(th)[:, None] * o * rr + np.sin(th)[:, None] * np.array([0, 0, 1]) * rr]).reshape(-1, 3)
    g = Geo(); sag = (np.sin(np.linspace(0, math.pi, n)) * -.012)[:, None] * np.array([0, 0, 1]); t = jitter(rng, tint, .08, .015)
    A = P[:, None] + cen + ring(r)[None] + sag[:, None]; B = P[:, None] + cen + ring(r - .006)[None] + sag[:, None]; ga = grid(A, 'METAL', t, 'arc'); gb = grid(B, 'METAL', t, 'arc', flip=True)
    nn = face_normals(ga.V[0], ga.F[0])
    if nn[:, 2].mean() > 0: ga.F[0] = ga.F[0][:, ::-1]; gb.F[0] = gb.F[0][:, ::-1]
    g.merge(ga).merge(gb); g.merge(tube(P + cen + o * r + sag, .009, 'METAL', t, 6)); return g

def downspout(x, z_top, rng, reach=.45, tint=COPPER, z0=.12):
    """Pipe on the facade plane: from the gutter (reach out) to the wall and down. Facade frame."""
    y = -.075; pts = [[x, -reach, z_top], [x, -reach, z_top - .12], [x, (-reach + y) / 2, z_top - .42], [x, y, z_top - .62], [x, y, z_top - .8]]; pts = np.r_[catmull(pts, 5), np.c_[np.full(8, x), np.full(8, y), np.linspace(z_top - 1.1, z0, 8)]]
    g = tube(pts, .042, 'METAL', jitter(rng, tint, .08, .015), 10); t = jitter(rng, tint, .1, .02)
    for z in np.arange(1.2, z_top - .9, 1.75): g.merge(lathe([(.044, -.03), (.052, -.025), (.052, .025), (.044, .03)], 'METAL', t, 10), T(x, y, z)); g.merge(box(.03, .07, .03, 'IRON', IRON, .004), T(x, y / 2, z))
    g.merge(tube(catmull([[x, y, z0 + .05], [x, y, z0 - .02], [x, y - .06, z0 - .07], [x, y - .13, z0 - .09]], 4), .046, 'METAL', t, 10)); return g

def chimney(rng, w=.55, d=.45, h=1.25, tint=hexc('#cfa27a', .35)):
    g = Geo(); g.merge(box(w, d, h, 'PLASTER', tint, .02), T(0, 0, h / 2)); g.merge(box(w + .10, d + .10, .06, 'STONE', STONE_D, .012), T(0, 0, h + .02))
    for x in (-1, 1):
        for y in (-1, 1): g.merge(box(.10, .10, .24, 'BRICK', WHITE, .008), T(x * (w / 2 - .06), y * (d / 2 - .06), h + .16))
    rw, rd, z = w / 2 + .12, d / 2 + .12, h + .28
    for s in (-1, 1):
        P = np.array([[[-rw, s * rd, z], [-rw, 0, z + .20]], [[rw, s * rd, z], [rw, 0, z + .20]]]); gg = grid(P, 'ROOF', hexc('#b06a48', .4)); gg.F[0] = gg.F[0] if (face_normals(gg.V[0], gg.F[0])[:, 2] > 0).all() else gg.F[0][:, ::-1]; g.merge(gg)
        Q = P.copy(); Q[..., 2] -= .035; g2 = grid(Q, 'ROOF', hexc('#70483a', .5)); g2.F[0] = g2.F[0] if (face_normals(g2.V[0], g2.F[0])[:, 2] < 0).all() else g2.F[0][:, ::-1]; g.merge(g2)
        for x in np.linspace(-rw + .05, rw - .05, 4): g.merge(tube([[x, s * rd * 1.02, z + .02], [x, 0, z + .225]], [.055, .048], 'ROOF', jitter(rng, hexc('#b86f4c', .3), .1, .02), 8))
    g.merge(tube([[-rw - .02, 0, z + .23], [rw + .02, 0, z + .23]], .062, 'ROOF', hexc('#b06a48', .3), 8)); return g
