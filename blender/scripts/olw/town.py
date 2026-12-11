# -*- coding: utf-8 -*-
"""OLW town: facade grammar and whole buildings. See arch.py for the parts."""
import math
import numpy as np
from .core import *
from . import arch as A
from .arch import TRAV, STONE_D, IRON, COPPER, WOOD_D, WOOD_M

class Sink:
    """Everything produced for an area: static geometry, instanced sets, lights, anchors for set dressing, colliders."""
    def __init__(self):
        self.g = Geo(); self.inst = {}; self.lights = []; self.anchors = []; self.col = []; self.emit = []; self.fac = {}
    def instances(self, name, tpl_fn):
        if name not in self.inst: self.inst[name] = Instances(name, tpl_fn())
        return self.inst[name]
    def anchor(self, kind, m, **kw): self.anchors.append(dict(kind=kind, m=np.asarray(m, float), **kw))

def plaster_fn(base, H, W, damage=.25, base2=None, h2=0.0, seed=0, sills=(), streak=.5):
    """Vertex tint of a plaster wall: limewash gradient, bleaching, damp base, streaks under sills, damage mask in alpha."""
    b = np.array(base[:3]); b2 = np.array((base2 or base)[:3])
    def fn(P):
        x, z = P[:, 0], P[:, 2]; q = np.c_[x * .33, np.full(len(x), seed * 3.1), z * .33]; n = fbm(q, 4, seed); n2 = fbm(q * 2.7 + 9, 3, seed + 5)
        c = np.where((z < h2)[:, None], b2, b) * (.93 + .10 * np.clip(z / H, 0, 1) + .085 * n + .035 * n2)[:, None]
        warm = np.clip(n2 * .5 + .5, 0, 1)[:, None]; c = c * (1 - .06 * warm * np.array([0, .5, 1]))
        damp = np.exp(-np.maximum(z, 0) / .55) * (.6 + .5 * n); c = c * (1 - .30 * np.clip(damp, 0, 1))[:, None] * (1 - np.clip(damp, 0, 1)[:, None] * np.array([.0, .02, .06])); st = np.zeros(len(x))
        for sx, sz, sw in sills:
            for e in (-1, 1): st += np.exp(-((x - sx - e * sw / 2) / .10) ** 2) * (z < sz) * np.exp(-(sz - z) / 1.1)
        c = c * (1 - .22 * streak * np.clip(st, 0, 1.2))[:, None]
        edge = np.exp(-np.minimum(x, W - x).clip(0) / .5); d = damage * (.62 + .95 * np.exp(-np.maximum(z, 0) / .8) + .35 * np.exp(-np.maximum(H - z, 0) / .6) + .35 * edge + .75 * n) + .10 * np.clip(st, 0, 1)
        return np.c_[np.clip(c, 0, 1), np.clip(d, 0, .98)]
    return fn

# ------------------------------------------------------------------ surrounds
def sur_rect(o, kind, tint, rng, sw=.15, t=.045, mat=None, sill_mat='STONE'):
    g = Geo(); x0, x1, z0, z1 = o['x0'], o['x1'], o['z0'], o['z1']; w = x1 - x0; mat = mat or ('STONE' if kind != 'plaster' else 'PLASTER'); j = lambda: jitter(rng, tint, .05, .01); by = .10
    sillz = o.get('sill', True); zb = z0
    for s, x in ((-1, x0 - sw / 2), (1, x1 + sw / 2)): g.merge(box(sw, t + by, z1 - zb + .002, mat, j(), .010), T(x, -t + (t + by) / 2, (z1 + zb) / 2))
    g.merge(box(w + 2 * sw, t + by, sw, mat, j(), .010), T((x0 + x1) / 2, -t - .004 + (t + by) / 2, z1 + sw / 2))
    for s, x in ((-1, x0 + .012), (1, x1 - .012)): g.merge(box(.03, .16, z1 - zb, mat, j(), .004), T(x, .07, (z1 + zb) / 2))
    if kind == 'hood': g.merge(A.run_moulding(x0 - sw - .06, x1 + sw + .06, z1 + sw + .03, 'hood', 'STONE', j()))
    if kind == 'hood':
        for x in (x0 - sw / 2, x1 + sw / 2): g.merge(A.corbel(.10, .20, .11, tint, rng), T(x, -.02, z1 + sw - .16))
    if sillz: g.merge(A.run_moulding(x0 - sw - .05, x1 + sw + .05, z0 - .075, 'sill', sill_mat, jitter(rng, tint, .04, .01), 1.25)); g.merge(box(w, .20, .03, sill_mat, j(), .004), T((x0 + x1) / 2, .08, z0 + .002))
    return g

def sur_arch(o, tint, rng, sw=.22, t=.06, voussoirs=True, key=True, z_imp=None, mat='STONE'):
    """Stone arch: jamb blocks + wedge voussoirs + keystone."""
    g = Geo(); x0, x1, z0, z1, r = o['x0'], o['x1'], o['z0'], o['z1'], o['rise']; zs = z1 - r; by = .12; cx = (x0 + x1) / 2; hw = (x1 - x0) / 2; z = 0.0 if not o.get('sill') else z0; i = 0
    while z < zs - .02:
        hh = min(rng.uniform(.34, .44), zs - z); hh = zs - z if zs - z - hh < .14 else hh; ww = sw * (1.0 if not voussoirs else (1.18 if i % 2 == 0 else .86))
        for s, x in ((-1, x0 - ww / 2), (1, x1 + ww / 2)): g.merge(box(ww, t + by, hh - .008, mat, jitter(rng, tint, .07, .012), .014), T(x, -t + (t + by) / 2, z + hh / 2))
        z += hh; i += 1
    n = 11 if hw > .55 else 9; a = np.linspace(0, math.pi, n + 1)
    for k in range(n):
        a0, a1 = a[k] + .004 / max(hw, .3), a[k + 1] - .004 / max(hw, .3); mid = k == n // 2; so = sw * (1.30 if mid and key else (1.0 if k % 2 == 0 or not voussoirs else .88)); pr = t + (.035 if mid and key else 0); aa = np.linspace(a0, a1, 4); inner = np.c_[np.cos(aa) * hw, np.sin(aa) * r]; outer = np.c_[np.cos(aa) * (hw + so), np.sin(aa) * (r + so)]; poly = np.r_[inner, outer[::-1]]
        g.merge(extrude(poly + [cx, zs], pr + by, mat, jitter(rng, tint, .07, .012), bevel=.012), T(0, -pr + (pr + by) / 2, 0))
    if z_imp is not False:
        for s, x in ((-1, x0 - sw / 2), (1, x1 + sw / 2)): g.merge(box(sw + .10, t + by + .05, .085, mat, jitter(rng, tint, .04, .01), .016), T(x, -t - .02 + (t + by) / 2, zs - .03))
    return g

def arch_panel(o, depth, mat, tint, y=None, inset=0.0):
    """Filled semicircle (fanlight plane) at the top of an arched opening, facing -Y at y."""
    p = A.arc_pts(o, 18); zs = o['z1'] - o['rise']; V = np.r_[[[(o['x0'] + o['x1']) / 2, zs]], p]; F = np.array([[0, i + 1, i + 2] for i in range(len(p) - 1)]); V3 = np.c_[V[:, 0], np.full(len(V), depth), V[:, 1]]; n = face_normals(V3, np.c_[F, -np.ones(len(F), int)])
    if n[:, 1].mean() > 0: F = F[:, ::-1]
    return Geo().add(V3, F, mat, tint)

def fanlight(o, depth, rng, frame_tint, lit=0.0):
    g = arch_panel(o, depth + .03, 'WINDOW', (.10, .11, .13, lit)); x0, x1 = o['x0'], o['x1']; cx = (x0 + x1) / 2; hw = (x1 - x0) / 2; zs = o['z1'] - o['rise']; k = o['rise'] / hw
    arc = A.arc_pts(o, 20); g.merge(sweep([(-.05, -.03), (0, -.03), (0, .03), (-.05, .03)], np.c_[arc[:, 0], np.full(len(arc), depth), arc[:, 1]], 'WOODPAINT', frame_tint, up=(0, -1, 0)))
    for a in np.linspace(0, math.pi, 8)[1:-1]: g.merge(tube([[cx + math.cos(a) * hw * .22, depth - .01, zs + math.sin(a) * hw * .22 * k], [cx + math.cos(a) * hw * .96, depth - .01, zs + math.sin(a) * hw * .96 * k]], .009, 'IRON', IRON, 6))
    for rr in (.22, .62): s = np.linspace(0, math.pi, 15); g.merge(tube(np.c_[cx + np.cos(s) * hw * rr, np.full(15, depth - .012), zs + np.sin(s) * hw * rr * k], .009, 'IRON', IRON, 6))
    return g

# ------------------------------------------------------------------ facade elements
def el_open(e):
    w, h = e.get('w', 1.0), e.get('h', 1.6); z = e.get('z', 0.0); o = dict(x0=e['x'] - w / 2, x1=e['x'] + w / 2, z0=z, z1=z + h, rise=0, sill=e['t'] in ('win', 'small'))
    if e.get('arch'): o['rise'] = min(w / 2, e.get('rise', w / 2))
    return o

def build_element(e, o, st, rng, sk, M):
    """Adds one facade element (in facade frame) to Geo g; anchors are written in the sink through M."""
    g = Geo(); t = e['t']; w, h = o['x1'] - o['x0'], o['z1'] - o['z0']; cx = (o['x0'] + o['x1']) / 2; trim = e.get('trim', st['trim']); sh_t = e.get('tint', st['shutter']); fr_t = e.get('frame', st['frame']); lit = e.get('lit', 0.0)
    if t in ('win', 'bal', 'small'):
        dep = .16; z0 = o['z0']; hh = h - (o['rise'] if o['rise'] else 0); sur = e.get('sur', st['sur'])
        g.merge(A.window_unit(w, hh, fr_t, rng, lit, panes=e.get('panes', 3 if h > 1.2 else 2)), T(cx, dep, z0))
        if o['rise']: g.merge(fanlight(o, dep, rng, fr_t, lit)); g.merge(sur_arch(dict(o, sill=True), trim, rng, .17, .045, voussoirs=e.get('vous', False), z_imp=False, mat=st.get('arch_mat', 'STONE'))); g.merge(A.run_moulding(o['x0'] - .2, o['x1'] + .2, z0 - .075, 'sill', st.get('sill_mat', 'STONE'), jitter(rng, trim, .04, .01), 1.2))
        elif sur: g.merge(sur_rect(dict(o, sill=t != 'bal'), sur, trim if sur != 'plaster' else st['band'], rng, e.get('sw', .13), mat=st.get('sur_mat'), sill_mat=st.get('sill_mat', 'STONE')))
        if t == 'bal':
            bw, bd = e.get('bw', w + 1.0), e.get('bd', .78); g.merge(A.balcony(bw, bd, rng, st.get('bal_t', trim), e.get('rail', st['rail']), corbels=e.get('corbels', st.get('corbels', 2 if bw < 2.6 else 3)), slab=st.get('slab_mat', 'STONE'), rail_t=st.get('rail_t')), T(e.get('bx', cx), 0, z0 - .01)); sk.anchor('balcony', M @ T(e.get('bx', cx), -bd + .06, z0), w=bw - .1, rail=.98, d=bd, name=e.get('name'))
        if e.get('grate'): g.merge(A.grille(w - .06, h - .06, rng), T(cx, .02, z0 + .03))
        if t != 'bal' and e.get('box'): sk.anchor('sill', M @ T(cx, -.16, z0 + .015), w=w, name=e.get('name'))
        sh = e.get('sh', st['sh'])
        if sh == 'rollo':                                   # Spanish roller blind, lowered part way (Corralejo)
            g.merge(A.roller_blind(w - .02, hh, e.get('rollo_t', st.get('rollo_t', sh_t)), rng), T(cx, dep - .045, z0)); sh = None
        if sh:
            mode = sh if isinstance(sh, str) else 'custom'; pw = w / 2; zz = z0 + .01; ph = hh - .02; off = -.05 - (.045 if sur else 0)
            for s in (-1, 1):
                a = {'open': math.radians(rng.uniform(170, 177)), 'half': math.radians(rng.uniform(95, 150)), 'closed': math.radians(rng.uniform(0, 3)), 'ajar': math.radians(rng.uniform(16, 40)), 'custom': 0}[mode]
                if mode == 'custom': a = math.radians(sh[0 if s < 0 else 1])
                leaf = A.shutter(pw - .006, ph, jitter(rng, sh_t, .04, .01), rng, e.get('louvers', st.get('louvers', True)), .05 if not st.get('lod') else .105); hx = cx + s * w / 2; y = off if a > 1.2 else -.02
                m = T(hx, y, zz) @ Rz(a if s > 0 else -a) @ (S(-1, 1, 1) if s > 0 else np.eye(4)); g.merge(leaf, m)
                for zc in (.14, .86): g.merge(tube([[hx, y - .0, zz + ph * zc - .05], [hx, y, zz + ph * zc + .05]], .012, 'IRON', IRON, 6))
                if a > 2.6: g.merge(box(.02, .05, .10, 'IRON', IRON, .004), T(hx + s * pw * .82, off - .01, zz - .02))
    elif t == 'door':
        dep = e.get('dep', .30); hh = h - o['rise']; n = 2 if w > 1.05 else 1; style = e.get('style', 'panel'); dt = e.get('door', st['door']); lw = w / n
        for k in range(n):
            leaf = A.door_leaf(lw - .008, hh - .02, dt, rng, e.get('panels', 3), style); a = math.radians(e.get('ajar', 0)) if k == n - 1 else 0
            m = T(o['x0'] + k * lw + .004, dep, o['z0'] + .01) if a == 0 else T(o['x1'] - .004, dep, o['z0'] + .01) @ Rz(-a) @ S(-1, 1, 1); g.merge(leaf, m)
        g.merge(box(w, .10, .09, 'WOOD', WOOD_D, .01), T(cx, dep + .01, o['z0'] + hh + .02)) if o['rise'] else None
        for s in ((-1, 1) if n == 2 else (1,)): g.merge(lathe([(0, -.03), (.020, -.026), (.026, -.01), (.018, .0), (.012, .03)], 'BRASS', hexc('#7d6238'), 12), T(cx + (s * .07 if n == 2 else w * .36), dep - .045, o['z0'] + 1.05) @ Rx(math.pi / 2))
        if o['rise']: g.merge(fanlight(o, dep, rng, dt, lit)); g.merge(sur_arch(o, trim, rng, e.get('sw', .24), e.get('st', .065), voussoirs=st.get('vous', True), key=st.get('vous', True), mat=st.get('arch_mat', 'STONE')))
        else: g.merge(sur_rect(dict(o, sill=False), e.get('sur', st.get('door_sur', 'stone')), trim, rng, e.get('sw', .18), .06, mat=st.get('sur_mat')))
        g.merge(box(w + .5, .46, .13, st.get('step_mat', 'STONE'), jitter(rng, st.get('step_t', STONE_D), .05, .01), .02), T(cx, -.12, .055)); sk.anchor('door', M @ T(cx, -.35, 0), w=w, name=e.get('name'))
    elif t == 'shop':
        dep = e.get('dep', .28); g.merge(shopfront(o, e, st, rng, dep, sk, M))
        if o['rise']: g.merge(sur_arch(o, trim, rng, .26, .06, voussoirs=st.get('vous', True), key=st.get('vous', True), mat=st.get('arch_mat', 'STONE')))
        else: g.merge(sur_rect(dict(o, sill=False), st.get('shop_sur', 'stone'), trim, rng, .22, .055, mat=st.get('sur_mat')))
        sk.anchor('shop', M @ T(cx, 0, 0), w=w, h=h, name=e.get('name'))
    elif t == 'vent':
        g.merge(box(w + .06, .05, h + .06, st.get('sur_mat') or 'STONE', trim, .008), T(cx, 0, o['z0'] + h / 2))
        for z in np.linspace(.04, h - .04, max(2, int(h / .06))): g.merge(box(w - .04, .04, .012, 'IRON', IRON), T(cx, -.02, o['z0'] + z) @ Rx(.6))
    return g

def shopfront(o, e, st, rng, dep, sk, M):
    """Wooden glazed shopfront with an open door and a furnished room behind."""
    g = Geo(); w, h = o['x1'] - o['x0'], o['z1'] - o['z0'] - o['rise']; cx = (o['x0'] + o['x1']) / 2; tn = e.get('door', st['door']); j = lambda: jitter(rng, tn, .05, .01); p = .10; bays = e.get('bays', 3); door = e.get('doorbay', 1); bw = (w - p) / bays; z0 = o['z0']
    g.merge(box(w, .12, .14, 'WOODPAINT', j(), .012), T(cx, dep, z0 + h - .07)); g.merge(box(w, .10, .08, 'WOODPAINT', j(), .01), T(cx, dep, z0 + h * .78))
    for k in range(bays + 1): g.merge(box(p, .13, h, 'WOODPAINT', j(), .014), T(o['x0'] + p / 2 + k * bw, dep, z0 + h / 2))
    for k in range(bays):
        xc = o['x0'] + p / 2 + (k + .5) * bw; iw = bw - p
        q = lambda a, b, zt, zb: g.add([[a, dep + .02, zb], [b, dep + .02, zb], [b, dep + .02, zt], [a, dep + .02, zt]], [[0, 1, 2, 3]], 'GLASS', (.75, .80, .82, .2), np.array([[[a, zb], [b, zb], [b, zt], [a, zt]]]))
        q(xc - iw / 2, xc + iw / 2, z0 + h - .14, z0 + h * .78 + .04); g.merge(box(.03, .05, h * .78 * .22, 'WOODPAINT', j(), .006), T(xc, dep, z0 + h * .88))
        if k == door:
            for s in (-1, 1):
                lw = iw / 2 - .004; leaf = Geo(); hh = h * .78 - .05
                for x in (.04, lw - .04): leaf.merge(box(.08, .05, hh, 'WOODPAINT', j(), .008), T(x, 0, hh / 2))
                for z, rh in ((.06, .12), (.62, .07), (hh - .05, .10)): leaf.merge(box(lw - .16, .05, rh, 'WOODPAINT', j(), .006), T(lw / 2, 0, z))
                leaf.merge(box(lw - .16, .02, .46, 'WOODPAINT', j(), .0), T(lw / 2, 0, .34)); leaf.merge(box(lw - .24, .035, .38, 'WOODPAINT', j(), .015), T(lw / 2, -.004, .34)); leaf.add([[.08, 0, .65], [lw - .08, 0, .65], [lw - .08, 0, hh - .1], [.08, 0, hh - .1]], [[0, 1, 2, 3]], 'GLASS', (.75, .80, .82, .2)); leaf.merge(sphere(.022, 'BRASS', hexc('#8a6a3a'), 1), T(lw - .05, -.05, 1.02))
                a = math.radians(rng.uniform(78, 100)); m = T(xc - s * iw / 2, dep, z0 + .01) @ Rz(a if s > 0 else -a) @ (np.eye(4) if s > 0 else S(-1, 1, 1)); g.merge(leaf, m)
        else:
            q(xc - iw / 2, xc + iw / 2, z0 + h * .78 - .04, z0 + .78); g.merge(box(iw, .06, .74, 'WOODPAINT', j(), .0), T(xc, dep, z0 + .39)); n = max(1, int(round(iw / .5)))
            for i in range(n): g.merge(box(iw / n - .10, .04, .52, 'WOODPAINT', j(), .02), T(xc - iw / 2 + (i + .5) * iw / n, dep - .035, z0 + .40))
            g.merge(box(iw + .02, .14, .05, 'WOODPAINT', j(), .01), T(xc, dep - .02, z0 + .76))
            for s in (-1, 1): g.merge(box(.035, .05, h * .78 - .8, 'WOODPAINT', j(), .006), T(xc + s * (iw / 2 - .018), dep, z0 + .78 + (h * .78 - .8) / 2))
    g.merge(room(w + .5, e.get('room_d', 3.0), h + .25, rng, e.get('room', 'cafe'), sk, M @ T(cx, dep + .08, z0), e.get('roommat', st.get('roommat', 'PLASTER'))), T(cx, dep + .08, z0)); return g

def room(w, d, h, rng, kind, sk, M, mat='PLASTER'):
    """Small furnished interior, origin at floor centre of the front opening, extends to +Y."""
    g = Geo(); wall_t = {'cafe': hexc('#d8b98a', .05), 'trattoria': hexc('#d9a77a', .05), 'fiori': hexc('#cfd3c0', .05), 'forno': hexc('#e3d2b0', .05)}.get(kind, hexc('#d8c4a0'));
    def panel(P, mat, t, nd):
        gg = grid(np.array(P, float), mat, t, 'arc'); n = face_normals(gg.V[0], gg.F[0]).mean(0)
        if np.dot(n, nd) < 0: gg.F[0] = gg.F[0][:, ::-1]; gg.UV[0] = gg.UV[0][:, ::-1]
        g.merge(gg)
    def quadgrid(a, b, c, e, n=6): a, b, c, e = map(np.array, (a, b, c, e)); t = np.linspace(0, 1, n); return np.stack([np.stack([(a * (1 - u) + b * u) * (1 - v) + (e * (1 - u) + c * u) * v for v in t]) for u in t])
    x0, x1 = -w / 2, w / 2; panel(quadgrid((x0, d, 0), (x1, d, 0), (x1, d, h), (x0, d, h)), mat, wall_t, (0, -1, 0)); panel(quadgrid((x0, 0, 0), (x0, d, 0), (x0, d, h), (x0, 0, h)), mat, wall_t, (1, 0, 0)); panel(quadgrid((x1, 0, 0), (x1, d, 0), (x1, d, h), (x1, 0, h)), mat, wall_t, (-1, 0, 0))
    panel(quadgrid((x0, 0, 0), (x1, 0, 0), (x1, d, 0), (x0, d, 0)), 'TERRACOTTA', hexc('#a8674a', .3), (0, 0, 1)); panel(quadgrid((x0, 0, h), (x1, 0, h), (x1, d, h), (x0, d, h)), 'PLANKS', np.array([.8, .75, .7, .1]), (0, 0, -1))
    for x in np.linspace(x0 + .4, x1 - .4, max(2, int(w / .9))): g.merge(box(.12, d, .15, 'WOOD', WOOD_D, .012), T(x, d / 2, h - .08))
    n = 3;
    for i in range(n):                                                          # pendant lamps
        x = x0 + w * (i + .5) / n; y = d * (.45 + .2 * ((i + 1) % 2)); zl = h - .75; g.merge(tube([[x, y, h - .1], [x, y, zl + .2]], .006, 'IRON', IRON, 5)); g.merge(lathe([(.16, .0), (.15, .02), (.06, .13), (.03, .2), (0, .21)], 'BRASS', hexc('#8f6a38'), 20), T(x, y, zl)); g.merge(sphere(.055, 'LAMP', hexc('#ffcf8a', 1.0), 2), T(x, y, zl + .03)); sk.lights.append(dict(pos=apply(M, [[x, y, zl - .04]])[0], power=26, color=(1.0, .72, .42), radius=.08, kind='room'))
    def bottles(x, z, y, n, pal):
        for k in range(n):
            s = rng.uniform(.85, 1.15); g.merge(lathe(np.array([(.0, 0), (.036, 0), (.038, .01), (.038, .17), (.030, .205), (.014, .235), (.013, .29), (.016, .292), (.016, .30), (0, .30)]) * s, 'CERAMIC', jitter(rng, pal[int(rng.integers(len(pal)))], .1, .02), 10), T(x + k * .095 + rng.normal(0, .006), y + rng.normal(0, .01), z))
    glassp = [hexc(c) for c in ('#2f4a2c', '#5b2f1d', '#7a5a2a', '#8c8c7a', '#3a2320', '#a8782f')]
    for s in range(4):                                                          # shelves on the back wall
        z = 1.15 + s * .42; g.merge(box(w * .72, .24, .035, 'WOOD', jitter(rng, WOOD_M, .06, .01), .006), T(0, d - .13, z))
        if kind in ('cafe', 'trattoria'):
            x = -w * .34
            while x < w * .32: k = int(rng.integers(2, 6)); bottles(x, z + .018, d - .14, k, glassp); x += k * .095 + rng.uniform(.08, .3)
        else:
            x = -w * .34
            while x < w * .33:
                r = rng.uniform(.06, .10); hh = rng.uniform(.10, .20); g.merge(lathe([(0, 0), (r * .8, 0), (r, hh * .5), (r * .75, hh), (r * .8, hh + .01), (r * .65, hh), (r * .6, hh * .6)], 'CERAMIC', jitter(rng, hexc('#c9b79a'), .2, .05), 14), T(x, d - .14, z + .018)); x += r * 2 + rng.uniform(.04, .12)
    cw = w * .62; g.merge(box(cw, .55, .98, 'WOOD', jitter(rng, WOOD_M, .05, .01), .015), T(.1, d - 1.1, .49)); g.merge(box(cw + .08, .64, .05, 'STONE', hexc('#cfc4b0'), .012), T(.1, d - 1.1, 1.005))
    for i in range(5): g.merge(box(cw / 5 - .08, .03, .66, 'WOOD', jitter(rng, WOOD_M, .08, .01), .012), T(.1 - cw / 2 + (i + .5) * cw / 5, d - 1.385, .5))
    if kind == 'cafe':
        g.merge(box(.62, .38, .34, 'METAL', hexc('#b9b4a8'), .03), T(.5, d - 1.1, 1.2)); g.merge(box(.5, .30, .05, 'BRASS', hexc('#b08a4a'), .012), T(.5, d - 1.1, 1.40)); bottles(-.7, 1.03, d - 1.0, 4, glassp)
        for i in range(8): g.merge(lathe([(0, 0), (.03, 0), (.042, .05), (.04, .052), (.028, .01)], 'CERAMIC', hexc('#efe8da'), 12), T(.3 + (i % 4) * .1, d - 1.05 - (i // 4) * .09, 1.43))
    for k in range(4): # pictures
        px = x0 + .03 if k < 2 else x1 - .03; py = .6 + (k % 2) * .95; pz = rng.uniform(1.5, 1.8); a, b = rng.uniform(.26, .42), rng.uniform(.3, .46); sgn = 1 if k < 2 else -1; g.merge(box(.03, a + .06, b + .06, 'WOOD', WOOD_D, .008), T(px, py, pz)); g.merge(box(.012, a, b, 'PAPER', jitter(rng, hexc('#b9a27c'), .25, .08)), T(px + sgn * .014, py, pz))
    return g

# ------------------------------------------------------------------ facade + building
def facade(w, h, elems, st, rng, sk, M, r0=0.0, r1=0.0, seed=0, plinth=True, strings=True, floors=()):
    """One wall in its own frame. r0/r1 trim the wall at the left/right end for the rounded corner bead."""
    g = Geo(); ops = [el_open(e) for e in elems if e['t'] not in ('vent',)]; els = [e for e in elems if e['t'] not in ('vent',)]
    sills = [((o['x0'] + o['x1']) / 2, o['z0'] - .08, o['x1'] - o['x0'] + .3) for o, e in zip(ops, els) if e['t'] in ('win', 'small')]
    fn = plaster_fn(st['plaster'], h, w, st['damage'], st.get('plaster2'), st.get('h2', 0), seed, sills, streak=st.get('streak', .5)); uvo = (rng.uniform(0, 7), rng.uniform(0, 3)); mat = st.get('wallmat', 'PLASTER')
    tf = fn if mat in ('PLASTER', 'WHITEWASH', 'RENDER') else (lambda P: np.c_[np.ones((len(P), 3)) * (.92 + .08 * fbm(P * .4, 3, seed))[:, None], np.exp(-np.maximum(P[:, 2], 0) / .6)])
    g.merge(A.wall(r0, w - r1, 0, h, ops, mat, tf, .5, uvo))
    for e, o in zip(els, ops):
        g.merge(A.reveal(o, e.get('dep', .30) + .02 if e['t'] in ('door', 'shop') else .20, mat if e['t'] != 'shop' else st.get('shop_mat', 'STONE'), tf if e['t'] != 'shop' else (lambda P: np.tile(np.array(st['trim']), (len(P), 1))), sill=o['sill']))
        g.merge(build_element(e, o, st, rng, sk, M))
    for e in elems:
        if e['t'] == 'vent': g.merge(build_element(e, el_open(e), st, rng, sk, M))
    if plinth and st.get('plinth', 0) > 0: g.merge(A.plinth(0, w, st['plinth'], rng, st.get('plinth_t', STONE_D), [dict(o, sw=.24 if e['t'] in ('door', 'shop') else 0) for o, e in zip(ops, els)], st.get('plinth_mat', 'STONE'), grime=st.get('plinth_grime', 1.0)))
    if strings:
        for z in st.get('strings', ()): g.merge(A.run_moulding(0, w, z, 'string', st.get('string_mat', 'STONE'), jitter(rng, st.get('string_t', st['trim']), .03, .01)))
        for z in st.get('bands', ()): g.merge(A.run_moulding(0, w, z, 'band', 'PLASTER', st['band']))
    return g

STYLE = dict(trim=TRAV, band=hexc('#e6d9c0', .05), shutter=hexc('#5f7d5f', .3), frame=hexc('#d9cfbb', .2), door=hexc('#4f3a2a', .3), sur='stone', sh='open', rail='belly', plinth=.62, strings=(), bands=(), damage=.25, plaster=hexc('#d9a862'))

def building(sk, name, poly, H, st, facades, rng, roof=None, quoins=(), bead=(), seed=0, chimneys=(), downs=(), wob=.022):
    """poly: 4 CCW (x,y) corners, edge 0 = front. H: wall height. facades: {side: [elements]} (a side missing = not built, [] = plain wall)."""
    s = dict(STYLE); s.update(st); p = [np.array([*q, 0.0]) for q in poly]; G = Geo(); r = .05; inst_before = {k: len(v) for k, v in sk.inst.items()}; n_anchor, n_light = len(sk.anchors), len(sk.lights)
    fr = []
    for i in range(4):
        a, b = p[i], p[(i + 1) % 4]; x = unit(b - a); fr.append((frame(a, x, np.cross([0, 0, 1.0], x), [0, 0, 1.0]), np.linalg.norm(b - a)))
    for i, els in facades.items():
        M, w = fr[i]; sk.fac.setdefault(name, {})[i] = dict(M=M, w=w, H=H, ops=[el_open(e) for e in els if e['t'] != 'vent'], els=list(els)); r0 = r if i in bead else 0; r1 = r if (i + 1) % 4 in bead else 0; G.merge(facade(w, H, els, s, rng, sk, M, r0, r1, seed + i * 7, strings=(i in s.get('string_sides', (0, 1, 3)))), M)
    for c in bead:                                          # rounded vertical corner between side c-1 and c
        M0, w0 = fr[(c - 1) % 4]; M1, w1 = fr[c]; a = apply(M0, [[w0 - r, 0, 0]])[0]; b = apply(M1, [[r, 0, 0]])[0]; k = p[c]; t = np.linspace(0, 1, 5)[:, None]; cur = a * (1 - t) ** 2 + 2 * k * t * (1 - t) + b * t ** 2; zs = np.linspace(0, H, max(2, int(H / .5) + 1)); P = np.stack([np.stack([[q[0], q[1], z] for z in zs]) for q in cur]); fn = plaster_fn(s['plaster'], H, 10, s['damage'] * 1.35, s.get('plaster2'), s.get('h2', 0), seed + 3); tt = fn(np.c_[np.full(P.reshape(-1, 3).shape[0], .05), np.zeros(P.reshape(-1, 3).shape[0]), P.reshape(-1, 3)[:, 2]]).reshape(len(cur), len(zs), 4); gg = grid(P, s.get('wallmat', 'PLASTER'), tt, 'arc'); nn = face_normals(gg.V[0], gg.F[0]).mean(0); cen = np.mean(p, 0) - k
        if np.dot(nn, cen) > 0: gg.F[0] = gg.F[0][:, ::-1]; gg.UV[0] = gg.UV[0][:, ::-1]
        G.merge(gg)
    for c in quoins:
        M1, w1 = fr[c]; G.merge(A.quoins(H - .1, rng, s['trim'], 1), M1)
    for side, x in downs: M, w = fr[side]; G.merge(A.downspout(x, H - .05, rng, (roof or {}).get('ov', .5) + .02), M)
    if roof: build_roof(sk, G, p, H, roof, s, rng, fr, chimneys, facades)
    for (kind, args, M) in st.get('extra', []): G.merge(kind(*args), M)
    G.map(lambda q: wobble(q, wob, 2.4, seed + 900)); sk.g.merge(G)
    for k in range(n_anchor, len(sk.anchors)): sk.anchors[k]['m'][:3, 3] = wobble(sk.anchors[k]['m'][:3, 3][None], wob, 2.4, seed + 900)[0]
    sk.col.append(dict(kind='hull', name=name, pts=np.array([[*q[:2], z] for q in p for z in (-.5, H + 1.5)])))
    return fr

def _grid_poly(q, n=10, off=0.0):
    """Subdivided bilinear patch of a quad q (4,3)."""
    t = np.linspace(0, 1, n); P = np.stack([np.stack([(q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v for v in t]) for u in t]); P[..., 2] += off; return P

def _flat_roof(G, p, H, roof, s, rng, fr, chimneys):
    """Flat roof (Canarian azotea, Corralejo): the walls go on up to H as a parapet; the roof floor lies `parapet` lower,
    behind the inner faces of the parapet (wall thickness t), and a coping covers the top of the walls."""
    ph = roof.get('parapet', .9); t = roof.get('t', .25); zf = H - ph; co = roof.get('coping', s['trim']); fl = roof.get('floor', hexc('#cbc5ba', .3))
    nin = [fr[i][0][:3, 1] for i in range(4)]; q = []                  # inner corners: the 4 sides moved inwards by t, intersected
    for i in range(4):
        a0 = p[(i - 1) % 4] + nin[(i - 1) % 4] * t; d0 = p[i] - p[(i - 1) % 4]; a1 = p[i] + nin[i] * t; d1 = p[(i + 1) % 4] - p[i]
        k = np.linalg.solve(np.array([[d0[0], -d1[0]], [d0[1], -d1[1]]]), (a1 - a0)[:2]); q.append(a0 + d0 * k[0])
    q = np.array(q); q[:, 2] = zf + .015; fg = grid(_grid_poly(q, max(3, int(np.linalg.norm(q[1] - q[0]) / .8))), s.get('wallmat', 'PLASTER'), fl, 'arc')
    if face_normals(fg.V[0], fg.F[0])[:, 2].mean() < 0: fg.F[0] = fg.F[0][:, ::-1]; fg.UV[0] = fg.UV[0][:, ::-1]
    G.merge(fg); inner = np.r_[np.array(s['plaster'][:3]) * .93, .05]
    for i in range(4):
        a, b = q[i].copy(), q[(i + 1) % 4].copy(); a[2] = b[2] = zf; P = np.array([[a, a + [0, 0, ph]], [b, b + [0, 0, ph]]]); gg = grid(P, s.get('wallmat', 'PLASTER'), inner, 'arc')
        if np.dot(face_normals(gg.V[0], gg.F[0])[0], nin[i]) < 0: gg.F[0] = gg.F[0][:, ::-1]; gg.UV[0] = gg.UV[0][:, ::-1]
        G.merge(gg); M, w = fr[i]; G.merge(box(w + .02, t + .09, .075, s.get('wallmat', 'PLASTER'), jitter(rng, co, .02, .006), .012), M @ T(w / 2, t / 2 - .035, H + .036))
    for (u, v, kw) in chimneys:
        c = (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v; ang = math.atan2(*(p[1] - p[0])[[1, 0]]); G.merge(A.chimney(rng, **kw), T(c[0], c[1], zf - .35) @ Rz(ang))

def build_roof(sk, G, p, H, roof, s, rng, fr, chimneys, facades):
    if roof.get('type') == 'flat': return _flat_roof(G, p, H, roof, s, rng, fr, chimneys)
    typ = roof.get('type', 'gable'); pitch = math.radians(roof.get('pitch', 20)); ov = roof.get('ov', .5); ovb = roof.get('ovb', .25); vg = roof.get('verge', .10); kind = roof.get('eave', 'rafter'); up = np.array([0, 0, 1.0]); P = [q + up * H for q in p]; mid = lambda a, b: (a + b) / 2
    tiles = sk.instances('roof_tile', A.tile_template); ridge = sk.instances('roof_ridge', A.ridge_template); planes = []   # (E0,E1,R1,R0, overhang, kind)
    half = (np.linalg.norm(p[3] - p[0]) + np.linalg.norm(p[2] - p[1])) / 4
    if typ == 'gable':
        rise = math.tan(pitch) * half; R0 = mid(P[0], P[3]) + up * rise; R1 = mid(P[1], P[2]) + up * rise; planes = [(P[0], P[1], R1, R0, ov, kind, 0), (P[2], P[3], R0, R1, ovb, 'plain', 2)]; gables = [(3, P[3], P[0], R0), (1, P[1], P[2], R1)]
    elif typ == 'shed':
        rise = math.tan(pitch) * half * 2; R0 = P[3] + up * rise; R1 = P[2] + up * rise; planes = [(P[0], P[1], R1, R0, ov, kind, 0)]; gables = [(3, P[3], P[0], None), (1, P[1], P[2], None)]
    elif typ == 'hip':
        rise = math.tan(pitch) * half; c0 = mid(P[0], P[3]); c1 = mid(P[1], P[2]); L = np.linalg.norm(c1 - c0); ins = min(half, L * .46); d = (c1 - c0) / L; R0 = c0 + d * ins + up * rise; R1 = c1 - d * ins + up * rise; planes = [(P[0], P[1], R1, R0, ov, kind, 0), (P[1], P[2], R1, R1, ov, kind, 1), (P[2], P[3], R0, R1, ovb, kind, 2), (P[3], P[0], R0, R0, ov, kind, 3)]; gables = []
    hips = []
    for E0, E1, K1, K0, o, kd, side in planes:
        out = fr[side][0][:3, 1] * -1; m = mid(K0, K1); e = mid(E0, E1); sl = unit(m - e); sl = unit(sl - unit(E1 - E0) * np.dot(sl, unit(E1 - E0))); down = -sl * (o / max(.2, math.hypot(sl[0], sl[1]))); x = unit(E1 - E0); ext = vg if typ != 'hip' else 0.0
        if typ == 'hip':        # extend eave corners along the hips
            def corner(E, K): h = unit(E - K); t = np.dot(down, sl) / np.dot(h, sl); return E + h * abs(t)
            a, b = corner(E0, K0), corner(E1, K1)
        else: a, b = E0 + down - x * ext, E1 + down + x * ext
        K0e, K1e = (K0 - x * ext, K1 + x * ext) if typ != 'hip' else (K0, K1); q = np.array([a, b, K1e, K0e]); lift = np.array([0, 0, .055])
        base = grid(_grid_poly(q, max(4, int(np.linalg.norm(b - a) / .55)), .035), 'ROOF', np.array([.52, .40, .34, .3]), 'arc'); nn = face_normals(base.V[0], base.F[0])
        if nn[:, 2].mean() < 0: base.F[0] = base.F[0][:, ::-1]; base.UV[0] = base.UV[0][:, ::-1]
        G.merge(base); poly = q + lift
        if np.linalg.norm(K0e - K1e) < .05: poly = poly[:3]
        A.roof_tiles(poly, tiles, rng, mossy=roof.get('moss', .15))
        if kd == 'rafter':
            eg, tip = A.eaves(E0 - x * ext, E1 + x * ext, out, sl, rng, o, tint=roof.get('wood', WOOD_D)); G.merge(eg); G.merge(A.gutter(a - up * .0 + out * .01, b - up * .0 + out * .01, out, rng))
        elif kd == 'cornice':
            M, w = fr[side]; G.merge(A.run_moulding(-.02, w + .02, H - .46 * .95, 'cornice', 'STONE', jitter(rng, s['trim'], .03, .01), .95), M)
            und = grid(_grid_poly(np.array([E0 - x * ext, E1 + x * ext, b, a]), 6, -.01), 'STONE', STONE_D, 'arc'); nn = face_normals(und.V[0], und.F[0]); und.F[0] = und.F[0][:, ::-1] if nn[:, 2].mean() > 0 else und.F[0]; G.merge(und); G.merge(A.gutter(a + out * .01, b + out * .01, out, rng))
        else:
            und = grid(_grid_poly(np.array([E0, E1, b, a]), 4, -.01), 'PLANKS', np.array([.6, .5, .45, .3]), 'arc'); nn = face_normals(und.V[0], und.F[0]); und.F[0] = und.F[0][:, ::-1] if nn[:, 2].mean() > 0 else und.F[0]; G.merge(und)
        if typ == 'hip': hips += [(a, K0), (b, K1)]
        else:
            for sg, e_, k_ in ((-1, a, K0e), (1, b, K1e)):
                A.ridge_tiles(e_ + lift, k_ + lift, ridge, rng); dv = unit(k_ - e_); nv = unit(np.cross(x, dv)); nv = nv if nv[2] > 0 else -nv; xs = x * sg; c0, c1 = e_ - xs * .02, k_ - xs * .02
                Pv = np.stack([np.stack([c - nv * .03 + xs * .05, c + nv * .075 + xs * .05, c + nv * .075 - xs * .12, c - nv * .03 - xs * .12]) for c in np.linspace(c0, c1, max(2, int(np.linalg.norm(c1 - c0) / .5)))]); G.merge(grid(Pv[:, [0, 1]], 'PLASTER', np.array([.80, .70, .56, .25]), 'arc').facing(xs)); G.merge(grid(Pv[:, [1, 2]], 'PLASTER', np.array([.72, .60, .48, .3]), 'arc').facing(nv)); G.merge(grid(Pv[:, [3, 0]], 'PLASTER', np.array([.70, .60, .48, .3]), 'arc').facing(-nv))
    if typ in ('gable', 'hip'): A.ridge_tiles(R0 + up * .075 - (unit(R1 - R0) * vg if typ == 'gable' else 0), R1 + up * .075 + (unit(R1 - R0) * vg if typ == 'gable' else 0), ridge, rng)
    if typ == 'hip':
        for a, b in hips[:2] + hips[4:6]: A.ridge_tiles(a + up * .06, b + up * .06, ridge, rng)
    fnw = plaster_fn(s['plaster'], H + 1, 9, s['damage'], s.get('plaster2'), 0, 77); fcol = lambda V: fnw(np.c_[V[:, 0] * .5 + V[:, 1] * .5, np.zeros(len(V)), V[:, 2]])
    for side, a, b, R in gables:        # triangular infill above the side walls (a->b in the facade direction)
        if typ == 'shed': R = a + up * (math.tan(pitch) * np.linalg.norm(a - b)) if side == 3 else None
        n = 10; t = np.linspace(0, 1, n); base = a[None] * (1 - t)[:, None] + b[None] * t[:, None]
        if typ == 'gable': top = H + (R[2] - H) * (1 - np.abs(t * 2 - 1))
        else: top = H + math.tan(pitch) * np.linalg.norm(a - b) * ((1 - t) if side == 3 else t)
        V = np.stack([np.stack([np.r_[base[i][:2], H + (top[i] - H) * v] for v in (0, .5, 1)]) for i in range(n)]); gg = grid(V, s.get('wallmat', 'PLASTER'), fcol(V.reshape(-1, 3)).reshape(n, 3, 4), 'arc'); nn = face_normals(gg.V[0], gg.F[0]); out = fr[side][0][:3, 1] * -1
        if np.dot(nn[len(nn) // 2], out) < 0: gg.F[0] = gg.F[0][:, ::-1]; gg.UV[0] = gg.UV[0][:, ::-1]
        G.merge(gg)
    if typ == 'shed':
        M, w = fr[2]; rise = math.tan(pitch) * half * 2; gg = A.wall(0, w, H, H + rise, [], s.get('wallmat', 'PLASTER'), fnw, .6); G.merge(gg, M)
    for (u, v, kw) in chimneys:          # u along the front 0..1, v from front to back 0..1
        q = (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v; z = {'gable': H + math.tan(pitch) * half * 2 * min(v, 1 - v), 'shed': H + math.tan(pitch) * half * 2 * v, 'hip': H + math.tan(pitch) * half * 2 * min(v, 1 - v) * .8}[typ]
        ang = math.atan2(*(P[1] - P[0])[[1, 0]]); G.merge(A.chimney(rng, **kw), T(q[0], q[1], z - .35) @ Rz(ang))
