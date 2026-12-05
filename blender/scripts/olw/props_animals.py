# -*- coding: utf-8 -*-
"""Organic little animals from implicit surfaces (surface nets in numpy): a curled sleeping cat and a pigeon (standing / pecking)."""
from .props_util import *

def _ell(P, c, r, rot=None): return sd_ellipsoid(P, c, r, rot)
def _Rz3(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
def _Ry3(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def cat_sleeping(seed=0, coat=None, size=1.0):
    """Curled sleeping cat (~45 cm long curled into a 36 cm round), smooth implicit body, ears, tail wrapped to the nose, closed eyes.
    Material FABRIC with mask 0 (fur). Origin = ground centre, head towards -Y."""
    rng = rng_(seed); kind = coat or ['tabby', 'ginger', 'grey', 'calico', 'black'][int(rng.integers(5))]; s = size
    th = np.linspace(math.radians(-40), math.radians(215), 9); Rb = .105 * s; body = np.c_[np.cos(th) * Rb, np.sin(th) * Rb * .92, np.full(9, .060 * s)]; rad = np.interp(th, [th[0], th[3], th[6], th[-1]], [.050, .072, .068, .050]) * s
    head = np.array([math.cos(th[0]) * Rb * .98 - .040 * s, math.sin(th[0]) * Rb - .055 * s, .055 * s]); tail_t = np.linspace(math.radians(220), math.radians(370), 10); tail = np.c_[np.cos(tail_t) * Rb * 1.50, np.sin(tail_t) * Rb * 1.34, np.full(10, .024 * s)]; tail[-3:, 2] += np.array([.005, .010, .012]) * s
    ears = [head + np.array([dx, -.006, .040]) * s for dx in (-.030, .028)]; e_dir = [unit([-.45, -.25, 1]), unit([.45, -.25, 1])]
    def F(P):
        d = sd_chain(P, body, rad, .03 * s); d = smin(d, _ell(P, head, np.array([.050, .046, .040]) * s), .022 * s); d = smin(d, _ell(P, head + np.array([0, -.030, -.012]) * s, np.array([.026, .020, .018]) * s), .012 * s)
        d = smin(d, sd_chain(P, tail, np.linspace(.019, .012, 10) * s, .01 * s), .012 * s)
        for k in (-1, 1): d = smin(d, _ell(P, head + np.array([k * .030, -.020, -.040]) * s, np.array([.020, .030, .014]) * s), .012 * s)
        for e, dd in zip(ears, e_dir): d = smin(d, sd_capsule(P, e, e + dd * .030 * s, .016 * s, .003 * s), .008 * s)
        return np.maximum(d, -(P[:, 2] - .004))
    V, Q = implicit(F, np.array([-.25, -.25, 0]) * s, np.array([.25, .25, .16]) * s, .0118 * s, project=2, relax=2)
    base = {'tabby': '#9b8668', 'ginger': '#d4884a', 'grey': '#8d8c8a', 'calico': '#efe7dc', 'black': '#2a2624'}[kind]; c = np.tile(np.asarray(col(base, 0), float), (len(V), 1)); ang = np.arctan2(V[:, 1], V[:, 0])
    if kind in ('tabby', 'ginger', 'grey'):
        dark = {'tabby': '#4e4234', 'ginger': '#9a5526', 'grey': '#5a5a5c'}[kind]; st = np.sin(ang * 11 + 2.2 * fbm(V / .03, 2, seed)) * .5 + .5; k = smooth(.55, .85, st) * smooth(.03, .09, V[:, 2] / s) * .75; c[:, :3] = mixv(c[:, :3], col(dark), k)
    if kind == 'calico':
        n = fbm(V / .06 + 3, 2, seed); c[:, :3] = mixv(c[:, :3], col('#c97a3a'), smooth(.05, .15, n)); c[:, :3] = mixv(c[:, :3], col('#2f2a26'), smooth(.10, .2, -n))
    wh = np.exp(-np.sum(((V - (head + np.array([0, -.035, -.02]) * s)) / (np.array([.035, .03, .03]) * s)) ** 2, 1)); c[:, :3] = mixv(c[:, :3], col('#f1ebe2'), np.clip(wh * (.9 if kind != 'black' else .5), 0, 1))
    for k in (-1, 1): p = np.exp(-np.sum(((V - (head + np.array([k * .030, -.040, -.040]) * s)) / (np.array([.018, .02, .015]) * s)) ** 2, 1)); c[:, :3] = mixv(c[:, :3], col('#f1ebe2'), np.clip(p * 1.2, 0, 1))
    nose = head + np.array([0, -.049, -.003]) * s; c[:, :3] = mixv(c[:, :3], col('#c9847c'), np.exp(-np.sum(((V - nose) / (np.array([.008, .006, .006]) * s)) ** 2, 1)))
    c[:, :3] *= (1 + .05 * fbm(V / .015, 2, seed + 3))[:, None]; c[:, 3] = 0; g = Geo().add(V, Q, 'FABRIC', np.clip(c, 0, 1))
    for e, dd in zip(ears, e_dir):
        q = e + dd * .010 * s + np.array([0, -.010, 0]) * s; tri = np.array([q + np.array([-.008, 0, -.004]) * s, q + np.array([.008, 0, -.004]) * s, q + dd * .020 * s]); g.add(tri, [[0, 1, 2, -1], [2, 1, 0, -1]], 'FABRIC', col('#c98f8a', 0))
    for k in (-1, 1):
        e0 = head + np.array([k * .019, -.040, .010]) * s; arcp = np.array([e0 + np.array([k * t * .016, -.004 * math.sin(t * math.pi), -.004 * math.sin(t * math.pi) + .0]) * s for t in np.linspace(0, 1, 5)]); arcp = project_iso(F, arcp, .002) - np.array([0, .0015, 0]) * s; g.merge(rod(arcp, .0016 * s, 'FABRIC', col('#1d1a18', 0), 4))
    for k in (-1, 1):
        for j in range(3): w0 = head + np.array([k * .018, -.044, -.010 + .004 * j]) * s; g.merge(rod(np.array([w0, w0 + np.array([k * .05, -.012, .004 - .006 * j]) * s]), .0006 * s, 'FABRIC', col('#efe9e0', 0), 3))
    return g

def pigeon(pose='stand', seed=0):
    """Rock pigeon (~32 cm). pose 'stand' or 'peck' (head down). Material PAPER. Origin = between the feet, beak towards -Y."""
    rng = rng_(seed); peck = pose == 'peck'; zb = .060; body_c = np.array([0, .01, zb + .045]); Rb = _Rx3(.30 if not peck else .55)
    head = np.array([0, -.075, zb + .135]) if not peck else np.array([0, -.105, zb + .030]); neck = (body_c + head) / 2 + np.array([0, -.005, .005]) if not peck else (body_c + head) / 2 + np.array([0, -.01, .02])
    tail0 = np.array([0, .085, zb + .060 if not peck else zb + .085]); tail1 = tail0 + (np.array([0, .075, -.020]) if not peck else np.array([0, .07, .035]))
    def F(P):
        d = sd_ellipsoid(P, body_c, np.array([.048, .078, .050]), Rb); d = smin(d, sd_ellipsoid(P, body_c + np.array([0, -.035, .005]) + (np.array([0, -.01, -.012]) if peck else 0), np.array([.044, .040, .046])), .02)
        d = smin(d, sd_capsule(P, body_c + np.array([0, -.03, .02]), neck, .024, .017), .018); d = smin(d, sd_capsule(P, neck, head, .017, .015), .012); d = smin(d, sd_ellipsoid(P, head, np.array([.020, .024, .021])), .008)
        ta = math.atan2(tail1[2] - tail0[2], tail1[1] - tail0[1]); tl = sd_ellipsoid(P, (tail0 + tail1) / 2, np.array([.030, .050, .008]), _Rx3(ta)); d = smin(d, tl, .014)
        for k in (-1, 1): d = smin(d, sd_ellipsoid(P, body_c + np.array([k * .036, .025, .012]), np.array([.016, .070, .036]), Rb), .008)
        return d
    V, Q = implicit(F, np.array([-.08, -.15, zb - .04]), np.array([.08, .22, zb + .18]), .0080, project=2, relax=1)
    c = np.tile(np.asarray(col('#6c737e', 0), float), (len(V), 1)); u = (V - body_c) @ Rb; wing = smooth(.022, .034, np.abs(V[:, 0])) * smooth(zb + .01, zb + .04, V[:, 2]); c[:, :3] = mixv(c[:, :3], col('#8d949d'), wing * .8)
    for k in (-1, 1):
        for yb in (.030, .058): band = np.exp(-((u[:, 1] - yb) / .007) ** 2) * wing; c[:, :3] = mixv(c[:, :3], col('#2a2d33'), np.clip(band * 1.2, 0, 1))
    nk = np.exp(-np.sum(((V - neck) / np.array([.035, .03, .03])) ** 2, 1)); iri = np.where(V[:, 0] > 0, 1, 0)[:, None]; c[:, :3] = mixv(c[:, :3], col('#3f7a58'), np.clip(nk * 1.1, 0, 1))
    c[:, :3] = mixv(c[:, :3], col('#74508a'), np.clip(nk * .6 * smooth(-.01, .02, V[:, 0] + .01 * fbm(V / .01, 1, seed)), 0, 1)); hd = np.exp(-np.sum(((V - head) / .028) ** 2, 1)); c[:, :3] = mixv(c[:, :3], col('#59606b'), np.clip(hd * 1.2, 0, 1)); br = np.exp(-np.sum(((V - body_c - np.array([0, -.05, -.005])) / np.array([.04, .03, .035])) ** 2, 1)); c[:, :3] = mixv(c[:, :3], col('#857c86'), np.clip(br * .6, 0, 1))
    tt = smooth(tail0[1] + .045, tail1[1], V[:, 1]); c[:, :3] = mixv(c[:, :3], col('#2f3238'), tt * .85); bel = smooth(zb + .03, zb - .01, V[:, 2]); c[:, :3] = mixv(c[:, :3], col('#a7adb3'), bel * .4); c[:, :3] *= (1 + .05 * fbm(V / .01, 2, seed))[:, None]; c[:, 3] = .1
    g = Geo().add(V, Q, 'PAPER', np.clip(c, 0, 1)); fwd = unit(np.array([0, -1.0, -.30])) if not peck else unit(np.array([0, -.45, -.9]))
    tip = head + fwd * .040; base = head + fwd * .016; bk = rod(np.array([base, (base + tip) / 2, tip]), np.array([.0045, .0030, .0010]), 'PAPER', col('#2b2826', .1), 6); g.merge(bk); g.merge(sphere(.0048, 'PAPER', col('#e9e6df', .1), 0, (1, 1.3, .8), tuple(base + fwd * .002 + [0, 0, .004])))
    for k in (-1, 1): g.merge(sphere(.0042, 'CERAMIC', col('#c46a2a', 0), 1, (1, 1, 1), tuple(head + np.array([k * .0155, -.006, .006]))))
    for k in (-1, 1):
        hip = np.array([k * .016, .012, zb + .005]); ft = np.array([k * .020, -.002, .004]); g.merge(rod(np.array([hip, ft + [0, 0, .010]]), .0032, 'PAPER', col('#b5504a', .1), 5))
        for a in (-.5, 0, .5, math.pi): L = .026 if a != math.pi else .014; d = np.array([math.sin(a) * L, -math.cos(a) * L, 0]); g.merge(rod(np.array([ft + [0, 0, .003], ft + d + [0, 0, .002]]), .0018, 'PAPER', col('#b5504a', .1), 4))
    return g

def _Rx3(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
