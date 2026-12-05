# -*- coding: utf-8 -*-
"""Shared leaf / flower / fruit templates (real geometry, no alpha). Stem at (0,0,0), growth +Y, upper side +Z.
GROUND templates (grass_*, weed_*, moss_*) stand on the ground instead: growth +Z.
Colours: leaf_* and colourable flowers are RELATIVE (near white, the instance tint gives the real colour);
fruits, racemes, lavender, daisies... have FIXED colours (use a near-white instance tint).  Tint mask = wind flexibility."""
import math
import numpy as np
from .core import Geo, TAU, Rx, Ry, Rz, S, T, apply, unit, lathe, ico
from .plants_core import Tpl, leaf_mesh, blade_mesh, kite_mesh, lobed_mesh, petal_mesh, whorl, frame1, lerp, smooth, rgb, GOLD

REG = {}
def tpl(name):
    def deco(fn): REG[name] = fn; return fn
    return deco

Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
OV = ((.2, .72), (.48, 1.), (.78, .62))          # ovate-elliptic, 12 tris
OV2 = ((.3, .92), (.66, .8))                     # 8 tris
BROAD = ((.16, .78), (.4, 1.), (.74, .62))       # broad ovate, 12 tris


def _rng(k): return np.random.default_rng(7000 + k)


def rot_about(m, p):
    """Conjugate rotation m about point p."""
    return T(*p) @ m @ T(*(-np.asarray(p)))


# ================================================================ LEMON
def _lemon(k, n, dy):
    r = _rng(k); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.003, dy * .5, .002), (.001, dy, .006)], (.0026, .0022, .0014), (.66, .68, .5), flex=(0, .2))
    for m, u, L in whorl(r, n, dy * .28, dy, 1.2, .42, .112, .085, up_bias=.45):
        t.add(leaf_mesh(L, L * r.uniform(.36, .42), OV if u > .62 else OV2, fold=.30, bend=r.uniform(.3, .8), twist=r.uniform(-.35, .35), wave=.02, rng=r, edge=.80, basec=(.8, .86, .64), tipc=(1, 1, .84)), m, lerp(np.array([.78, .84, .82]), np.array([1, 1, .9]), u) * r.uniform(.9, 1.04), (.08 + .15 * u, 1.))
    return t.g
@tpl('leaf_lemon')
def _(): return _lemon(1, 8, .10)
@tpl('leaf_lemon_b')
def _(): return _lemon(2, 7, .15)

@tpl('fruit_lemon')
def _():
    pr = np.array([(.0035, 0), (.009, .002), (.0215, .012), (.0295, .030), (.0305, .046), (.0245, .062), (.0135, .0725), (.0085, .0775), (.005, .083), (.0008, .0845)]) * [1.06, 1]; n = 14
    g = lathe(pr, 'FOOD', (1, 1, 1, 0), n); V, F, UV, M, Tn = g.arrays(); z = V[:, 2] / .0845; a = np.arctan2(V[:, 1], V[:, 0])
    c = np.array([lerp(rgb('#b9ab35'), rgb('#eec62a'), smooth(min(1, x / .22))) for x in z]); c = np.array([lerp(q, rgb('#d9b52b'), smooth((x - .82) / .18)) for q, x in zip(c, z)]); c *= (1 + .05 * np.sin(a * 2 + z * 5))[:, None]
    o = Geo().add(np.stack([V[:, 0] * (1 + .02 * np.sin(3 * z)), V[:, 2], -V[:, 1]], 1), F, 'FOOD', np.c_[np.clip(c, 0, 1), np.zeros(len(V))], UV)
    s = Tpl('LEAF'); s.add(leaf_mesh(.016, .008, ((.5, 1.),), fold=.1, bend=.3), frame1([0, .001, 0], unit([1, .25, 0]), Y), rgb('#5c6a38'), (0, .1)); s.add(leaf_mesh(.014, .008, ((.5, 1.),), fold=.1, bend=.3), frame1([0, .001, 0], unit([-.6, .25, .8]), Y), rgb('#5c6a38'), (0, .1)); return o.merge(s.g)

def _citrus_flower(t, m, r, s=1.):
    for i in range(5): t.add(petal_mesh(.017 * s, .0085 * s, bend=.5, fold=.2, cw=(.7, 1), bend0=-.35, c0=(.93, .95, .84)), m @ Rz(0) @ Ry(i * TAU / 5 + r.normal(0, .1)) @ Rx(.75) , (1, .985, .955), (.1, 1.))
    t.blob(.004 * s, (1, 1.3, 1), apply(m, [[0, .006 * s, 0]])[0], rgb('#e9cf5a'), 0, .4)
@tpl('blossom_citrus')
def _():
    r = _rng(3); t = Tpl('PETAL')
    for i in range(4):
        a = i * GOLD; d = unit([math.cos(a) * .8, 1., math.sin(a) * .8]); p = d * r.uniform(.025, .04); t.stick([(0, 0, 0), p], (.0012, .0012), rgb('#7d8f4e'), flex=(0, .4)); m = frame1(p, d, Z)
        if i < 3: _citrus_flower(t, m, r)
        else: t.blob(.006, (1, 1.5, 1), p + d * .004, (.97, .96, .93), 0, .6)
    return t.g

# ================================================================ OLIVE
def _olive(k, pairs, L):
    r = _rng(k); t = Tpl('LEAF'); pts = np.array([(0, 0, 0), (.006, L * .35, .006), (-.004, L * .7, -.004), (.002, L, -.018)]); t.stick(pts, (.0026, .0022, .0016, .001), (.70, .66, .54), flex=(0, .45)); y = np.linspace(.10, .97, pairs)
    for i, u in enumerate(y):
        p = np.array([np.interp(u, np.linspace(0, 1, 4), pts[:, c]) for c in range(3)]); a = i * 1.45 + r.normal(0, .25)
        for sd in (0, math.pi):
            e = lerp(1.15, .55, u) + r.normal(0, .18); rad = np.array([math.cos(a + sd), 0, math.sin(a + sd)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); nrm = unit(Y - d * d[1]) * .6 + .6 * Z + r.normal(0, .35, 3); l = r.uniform(.072, .096) * (1 - .18 * u)
            silver = r.random() < .40; c = np.array([1., 1., .96]) * r.uniform(.92, 1) if silver else lerp(np.array([.70, .79, .60]), np.array([.86, .92, .66]), u) * r.uniform(.9, 1.06)
            if i % 2: t.add(kite_mesh(l, l * .25, .46, r.uniform(.0, .12), basec=(.88, .9, .8), tipc=(1, 1, .95)), frame1(p, d, nrm), c, (.12 + .3 * u, 1.))
            else: t.add(leaf_mesh(l, l * .25, ((.46, 1.),), fold=.2, bend=r.uniform(-.1, .5), twist=r.uniform(-.6, .6), edge=.93, basec=(.88, .9, .8), tipc=(1, 1, .95)), frame1(p, d, nrm), c, (.12 + .3 * u, 1.))
    t.add(leaf_mesh(.06, .016, ((.46, 1.),), fold=.2, bend=.2, edge=.95), frame1(pts[-1], unit([0, 1, -.15]), Z), (.92, .97, .74), (.45, 1.)); return t.g
@tpl('leaf_olive')
def _(): return _olive(11, 7, .22)
@tpl('leaf_olive_b')
def _(): return _olive(12, 6, .27)
@tpl('fruit_olive')
def _():
    t = Tpl('FOOD')
    for i, (x, z, l) in enumerate(((-.008, .004, .02), (.009, -.003, .027), (.001, -.008, .034))): t.blob(.0078, (1, 1.35, 1), (x, l + .008, z), rgb(('#4a5136', '#3b3340', '#5d6440')[i]), 1, 0.); t.stick([(0, 0, 0), (x, l, z)], (.0009, .0009), rgb('#6f7a4e'), flex=(0, 0), mat='LEAF')
    return t.g

# ================================================================ CYPRESS / PINE
def _cypress(k, n, L, w):
    """Plume of overlapping scale blades (2 tris each) along an ascending axis: reads as a feathery tongue."""
    r = _rng(k); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.003, L * .4, .004), (0, L * .72, 0)], (.005, .004, .002), (.6, .55, .42), flex=(0, .3))
    for i in range(n):
        u = (i + .5) / n; a = i * GOLD + r.normal(0, .2); e = lerp(.60, .10, u ** .8) + r.normal(0, .09); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); prof = math.sin(math.pi * (.22 + .70 * u)) ** .7; p = np.array([0, L * (.02 + .72 * u), 0]) + rad * w * .45 * prof; l = lerp(.125, .095, u) * r.uniform(.8, 1.2)
        c = lerp(np.array([.66, .71, .66]), np.array([1, 1, .84]), u ** .9) * r.uniform(.84, 1.08)
        t.add(kite_mesh(l, l * r.uniform(.26, .34), r.uniform(.36, .5), r.uniform(.05, .16), basec=(.62, .68, .60), midc=.92, tipc=(1, 1, .84), skew=r.uniform(-.07, .07)), frame1(p, d, rad + r.normal(0, .35, 3)), c, (.1 + .3 * u, .6 + .4 * u))
    return t.g
@tpl('spray_cypress')
def _(): return _cypress(21, 20, .30, .055)
@tpl('spray_cypress_b')
def _(): return _cypress(22, 16, .36, .042)
@tpl('cone_cypress')
def _():
    t = Tpl('FOOD'); V, F = ico(1., 1); V = V * .016 * (1 + .12 * np.sin(V[:, :1] * 9) * np.cos(V[:, 1:2] * 9)) + [0, .014, 0]; t.g.add(V, F, 'FOOD', (*rgb('#7d6d58'), 0)); return t.g

def _pine(k, n):
    r = _rng(k); t = Tpl('LEAF'); t.stick([(0, 0, 0), (0, .06, 0)], (.006, .004), (.62, .5, .38), flex=(0, .1))
    for i in range(n):
        u = (i + .5) / n; a = i * GOLD; e = lerp(1.45, .12, u ** .8) + r.normal(0, .1); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); l = r.uniform(.12, .165) * lerp(.92, 1.05, u); c = lerp(np.array([.70, .74, .66]), np.array([1, 1, .84]), u) * r.uniform(.84, 1.06)
        V, F, C = blade_mesh(l, .0125, bend=r.uniform(-.25, .35), k=1, tipc=(1, 1, .82), basec=(.66, .72, .54)); t.add((V, F, C), frame1([0, .012 + .05 * u, 0], d, r.normal(0, 1, 3)), c, (.05, .8))
    return t.g
@tpl('needle_pine')
def _(): return _pine(31, 36)
@tpl('cone_pine')
def _():
    n = 10; pr = np.array([(.004, 0), (.034, .012), (.043, .04), (.034, .072), (.013, .096), (.001, .102)]); g = lathe(pr, 'FOOD', (*rgb('#6d4f35'), 0), n, flute=lambda a, R, z: R * (1 + .08 * np.cos(5 * a + z * 90))); V, F, UV, M, Tn = g.arrays(); return Geo().add(np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1), F, 'FOOD', Tn, UV)

# ================================================================ OLEANDER / BOXWOOD
@tpl('leaf_oleander')
def _():
    r = _rng(41); t = Tpl('LEAF'); L = .20; t.stick([(0, 0, 0), (.003, L * .5, 0), (0, L, 0)], (.004, .0035, .002), (.72, .74, .5), flex=(0, .3))
    for w in range(4):
        u = w / 3
        for j in range(3):
            a = w * 1.05 + j * TAU / 3 + r.normal(0, .15); e = lerp(1.05, .32, u) + r.normal(0, .1); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); l = lerp(.145, .105, u) * r.uniform(.88, 1.1)
            t.add(leaf_mesh(l, l * .18, ((.25, .85), (.62, .95)) if w > 1 else ((.45, 1.),), fold=.2, bend=r.uniform(.15, .7), twist=r.uniform(-.2, .2), edge=.83, mid=1.0, basec=(.9, .92, .72), tipc=(1, 1, .85)), frame1([0, L * (.12 + .86 * u), 0], d, unit(Y - d * d[1]) + .3 * Z), lerp(np.array([.76, .82, .78]), np.array([1, 1, .9]), u) * r.uniform(.92, 1.05), (.08 + .2 * u, 1.))
    return t.g
@tpl('flower_oleander')
def _():
    r = _rng(42); t = Tpl('PETAL')
    for i in range(6):
        a = i * GOLD; e = .25 + .55 * (i / 5); d = unit(math.cos(e) * Y + math.sin(e) * np.array([math.cos(a), 0, math.sin(a)])); p = d * r.uniform(.05, .075); t.stick([(0, 0, 0), p], (.0016, .0014), (.45, .62, .4), flex=(0, .5)); m = frame1(p, d, Z)
        for j in range(5): t.add(petal_mesh(.030, .0245, bend=.45, fold=.10, cw=(1.05, 1), bend0=.05, c0=(.86, .70, .78), c1=(1, 1, 1)), m @ T(0, .004, 0) @ Ry(j * TAU / 5 + r.normal(0, .06)) @ Rx(1.18 + r.normal(0, .08)), np.ones(3) * r.uniform(.94, 1.), (.4, 1.))
    for i in range(4): a = i * 2.1 + 1; d = unit(Y + .5 * np.array([math.cos(a), 0, math.sin(a)])); t.stick([d * .06, d * .078, d * .096], (.0016, .0055, .002), (.86, .70, .76), sides=4, flex=(.7, .9))
    return t.g

@tpl('leaf_box')
def _():
    r = _rng(51); t = Tpl('LEAF')
    for s in range(4):
        a0 = s * TAU / 4; ax = unit(Y + .75 * np.array([math.cos(a0), 0, math.sin(a0)])); ms = frame1([0, 0, 0], ax, Z)
        for i in range(4):
            u = i / 3; a = i * GOLD + s; e = lerp(1.05, .35, u); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); l = r.uniform(.023, .031)
            t.add(petal_mesh(l, l * .66, bend=r.uniform(.2, .6), fold=.22, cw=(.62, 1), c0=(.78, .85, .68), c1=(1, 1, .9)), ms @ frame1([0, .010 + .026 * u, 0], d, unit(Y - d * d[1])), lerp(np.array([.76, .83, .76]), np.array([1, 1, .86]), u) * r.uniform(.9, 1.06), (.05, .5))
    return t.g

# ================================================================ HYDRANGEA / LAVENDER / ROSEMARY / FERN / AGAVE
@tpl('leaf_hydrangea')
def _():
    r = _rng(61); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.003, .06, 0), (0, .12, 0)], (.004, .0035, .003), (.7, .78, .5), flex=(0, .15))
    for i in range(5):
        pair = i // 2; u = pair / 2; a = pair * math.pi / 2 + (i % 2) * math.pi + r.normal(0, .2) if i < 4 else .6; e = lerp(1.15, .5, u); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); l = lerp(.135, .075, u) * r.uniform(.92, 1.08)
        t.add(leaf_mesh(l, l * .68, BROAD, fold=.22, bend=r.uniform(.45, .9), twist=r.uniform(-.2, .2), wave=.03, rng=r, edge=.83, basec=(.82, .88, .66), tipc=(1, 1, .86)), frame1([0, lerp(.03, .12, u), 0] + rad * .02, d, unit(Y - d * d[1]) + .3 * Z), lerp(np.array([.80, .85, .8]), np.array([1, 1, .88]), u) * r.uniform(.92, 1.05), (.1, 1.))
    return t.g
@tpl('head_hydrangea')
def _():
    r = _rng(62); t = Tpl('PETAL'); n = 30; R = .075
    for i in range(n):
        u = (i + .5) / n; cz = 1 - 1.32 * u; sz = math.sqrt(max(0, 1 - cz * cz)); a = i * GOLD; d = np.array([sz * math.cos(a), cz, sz * math.sin(a)]); p = np.array([0, .035, 0]) + d * R * np.array([1, .82, 1]) * r.uniform(.9, 1.06); m = frame1(p, unit(d + r.normal(0, .16, 3)), r.normal(0, 1, 3)); sc = r.uniform(.85, 1.12); col = np.array([r.uniform(.86, 1), r.uniform(.86, 1), r.uniform(.9, 1)])
        for j in range(4): t.add(petal_mesh(.0215 * sc, .0225 * sc, bend=-.25, fold=-.08, cw=(.8, 1), bend0=.12, c0=(.97, .97, .88)), m @ Ry(j * TAU / 4 + .2) @ Rx(math.pi / 2 - .28), col, (.5, .9))
    return t.g

@tpl('leaf_lavender')
def _():
    r = _rng(63); t = Tpl('LEAF')
    for i in range(11):
        a = i * GOLD; e = lerp(.15, .95, i / 10); d = unit(math.cos(e) * Y + math.sin(e) * np.array([math.cos(a), 0, math.sin(a)])); l = r.uniform(.10, .16); t.add(blade_mesh(l, .0062, bend=r.uniform(.1, .6), k=2, tipc=(1, 1, .95), basec=(.7, .74, .7)), frame1([0, r.uniform(0, .02), 0], d, Y), np.ones(3) * r.uniform(.8, 1.), (0, .8))
    return t.g
@tpl('spike_lavender')
def _():
    r = _rng(64); t = Tpl('PETAL'); L = .33; p = np.array([(0, 0, 0), (.004, L * .5, .004), (.0, L, .014)]); t.stick(p, (.0016, .0014, .0011), rgb('#7f8d68'), flex=(0, .75)); pur = [rgb('#6a5aa6'), rgb('#7f70bd'), rgb('#9488c8'), rgb('#5a4b8e')]
    for w in range(7):
        u = w / 6; y0 = L - .004 + .062 * u if w else L - .03; rr = .011 * (1 - .55 * u)
        for j in range(4):
            a = w * .8 + j * TAU / 4 + r.normal(0, .2); d = unit(np.array([math.cos(a), .85, math.sin(a)])); m = frame1([rr * .25 * math.cos(a), y0, .014 + rr * .25 * math.sin(a)], d, Y); l = lerp(.0165, .011, u) * r.uniform(.9, 1.15)
            V = np.array([[0, 0, 0], [-l * .33, l * .55, l * .12], [l * .33, l * .55, l * .12], [0, l, -l * .05]]); C = np.c_[np.array([.72, .95, .95, 1.1])[:, None] * pur[r.integers(4)], [.8, .85, .85, 1.]]; t.add((V, np.array([[0, 2, 1, -1], [1, 2, 3, -1]]), np.clip(C, 0, 1)), m, (1, 1, 1), (0, 1))
    return t.g

@tpl('twig_rosemary')
def _():
    r = _rng(65); t = Tpl('LEAF'); L = .19; p = np.array([(0, 0, 0), (.006, L * .5, .006), (0, L, .022)]); t.stick(p, (.003, .0024, .0012), (.75, .68, .52), flex=(0, .5))
    for i in range(30):
        u = .08 + .9 * i / 29; a = i * GOLD; e = lerp(1.0, .4, u); q = np.array([np.interp(u, [0, .5, 1], p[:, c]) for c in range(3)]); d = unit(math.cos(e) * Y + math.sin(e) * np.array([math.cos(a), 0, math.sin(a)])); t.add(blade_mesh(r.uniform(.024, .036) * (1 - .25 * u), .0048, bend=r.uniform(-.3, .3), k=1, basec=(.72, .76, .7), tipc=(1, 1, .92)), frame1(q, d, Y), lerp(np.array([.78, .82, .8]), np.ones(3), u) * r.uniform(.85, 1.05), (.4 * u, .4 * u + .3))
    for i in range(3):
        u = .45 + .18 * i; a = i * 2.2; q = np.array([np.interp(u, [0, .5, 1], p[:, c]) for c in range(3)]); d = unit(np.array([math.cos(a), .4, math.sin(a)]))
        for s in (-.4, .4): t.add(petal_mesh(.011, .008, bend=.5, fold=.1), frame1(q + d * .006, d, Y) @ Rz(s), (.95, .98, 1.35), (.5, .8))
    return t.g

@tpl('frond_fern')
def _():
    r = _rng(66); t = Tpl('LEAF'); L = .42; n = 14; f = np.linspace(0, 1, 15); th = .05 + 1.25 * f ** 1.3; y = np.r_[0, np.cumsum(np.cos(th[1:]))] / 14 * L; z = -np.r_[0, np.cumsum(np.sin(th[1:]))] / 14 * L; sp = np.c_[0 * y, y, z]; t.stick(sp[[0, 4, 8, 11, 14]], (.003, .0024, .0018, .0014, .001), (.75, .7, .5), flex=(0, .9))
    for i in range(n):
        u = .14 + .84 * i / (n - 1); q = np.array([np.interp(u, f, sp[:, c]) for c in range(3)]); an = np.interp(u, f, th); tg = np.array([0, math.cos(an), -math.sin(an)]); nn = np.array([0, math.sin(an), math.cos(an)]); l = L * .30 * math.sin(math.pi * min(1, (u + .12) ** .8)) ** .8 + .012
        for sd in (-1, 1):
            d = unit(np.array([sd, 0, 0]) + tg * .42 - nn * .12 + r.normal(0, .05, 3)); t.add(leaf_mesh(l * r.uniform(.9, 1.1), max(.014, l * .24), ((.3, 1.),), fold=.12, bend=.45, edge=.9, basec=(.85, .88, .75), tipc=(1, 1, .85)), frame1(q, d, nn), lerp(np.array([.82, .86, .8]), np.array([1, 1, .86]), u) * r.uniform(.92, 1.05), (u * .8, min(1, u * .8 + .25)))
    return t.g

@tpl('leaf_agave')
def _():
    k = 8; L = 1.; tt = np.linspace(0, 1, k); w = .085 * np.interp(tt, [0, .12, .35, .6, .85, 1], [.95, .72, .95, .9, .42, .02]); th = np.linspace(0, .55, k) ** 1.3 * 1.; y = np.r_[0, np.cumsum(np.cos(th[1:]))] / (k - 1) * L; z = np.r_[0, np.cumsum(np.sin(th[1:]))] / (k - 1) * L * -.6 + .35 * tt ** 2 * L * .15; V = []; C = []
    for i in range(k):
        a, b = w[i], max(w[i] * .42, .004); ch = w[i] * .30; ring = [(-a, ch), (-a * .5, ch * .05), (0, -ch * .15), (a * .5, ch * .05), (a, ch), (a * .55, -b * .8), (0, -b * 1.15), (-a * .55, -b * .8)]
        V += [(x, y[i], z[i] + q) for x, q in ring]; s = lerp(.80, 1., tt[i]); C += [np.r_[np.array([.98, .98, .80]) * s if j in (0, 4) else np.array([.86, .93, .88]) * s if j < 5 else np.array([.72, .8, .74]) * s, tt[i] * .12] for j in range(8)]
    F = []
    for i in range(k - 1):
        for j in range(8): j2 = (j + 1) % 8; F.append([i * 8 + j, i * 8 + j2, (i + 1) * 8 + j2, (i + 1) * 8 + j])
    F = np.array(F)[:, ::-1]; C = np.array(C); C[-8:, :3] = (.62, .5, .36); return Geo().add(np.array(V), F, 'LEAF', np.clip(C, 0, 1))

# ================================================================ GERANIUM / PETUNIA / POT HERBS
GER = [(-160, .55, 0), (-122, .90, 1), (-84, .96, 0), (-44, 1.0, 1), (0, .92, 0), (44, 1.0, 1), (84, .96, 0), (122, .90, 1), (160, .55, 0)]
@tpl('leaf_geranium')
def _():
    r = _rng(71); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.002, .035, 0), (0, .07, 0)], (.004, .0036, .0026), (.78, .82, .55), flex=(0, .15))
    for i in range(6):
        u = i / 5; a = i * GOLD; e = lerp(1.25, .35, u) + r.normal(0, .1); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); pl = lerp(.062, .03, u); q = np.array([0, .02 + .05 * u, 0]); p = q + d * pl; s = lerp(.039, .025, u) * r.uniform(.88, 1.12); t.stick([q, p], (.0019, .0016), (.8, .84, .6), flex=(.1, .45)); ld = unit(d * .75 + rad * .55 - Y * .15)
        t.add(lobed_mesh(GER, hub=(0, .1), L=s, cup=.22, droop=.16, vein=.09, hubc=.72, edgec=.90, tipc=(1, 1, .9), basec=(.70, .72, .62)), frame1(p - ld * s * .1, ld, Y + .5 * Z + r.normal(0, .15, 3)), lerp(np.array([.82, .86, .82]), np.array([1, 1, .88]), u) * r.uniform(.9, 1.05), (.35, .9))
    return t.g

def _umbel(k, n, R, fl):
    r = _rng(k); t = Tpl('PETAL')
    for i in range(n):
        u = (i + .5) / n; cz = 1 - 1.45 * u; sz = math.sqrt(max(0, 1 - cz * cz)); a = i * GOLD; d = np.array([sz * math.cos(a), cz, sz * math.sin(a)]); p = np.array([0, .026, 0]) + d * R * r.uniform(.8, 1.08); m = frame1(p, unit(d + r.normal(0, .22, 3)), r.normal(0, 1, 3)); s = fl * r.uniform(.88, 1.14); c = r.uniform(.80, 1.)
        ang = np.arange(8) * TAU / 8; rr = np.where(np.arange(8) % 2 == 0, 1., .84) * s; yy = np.where(np.arange(8) % 2 == 0, .16, .07) * s; V = np.r_[[[0, -.3 * s, 0]], np.c_[np.cos(ang) * rr, yy, np.sin(ang) * rr]]; F = [[0, 1 + (j + 1) % 8, 1 + j, -1] for j in range(8)]
        col = np.r_[[[.70, .62, .62]], np.where((np.arange(8) % 2 == 0)[:, None], 1., .92) * np.ones((8, 3))] * c; t.add((V, np.array(F), np.c_[col, np.full(9, .8)]), m, (1, 1, 1), (0, 1))
    for i in range(3): a = i * 2.2 + .5; t.blob(.0042, (1, 1.7, 1), np.array([math.cos(a) * R * .8, .004, math.sin(a) * R * .8]), (.6, .62, .5), 0, .7)
    return t.g
@tpl('petal_geranium')
def _(): return _umbel(72, 15, .029, .0175)
@tpl('petal_geranium_s')
def _(): return _umbel(73, 10, .021, .0155)

@tpl('leaf_petunia')
def _():
    r = _rng(74); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.004, .06, .002), (0, .12, -.004)], (.0026, .0022, .0014), (.78, .84, .58), flex=(0, .3))
    for m, u, L in whorl(r, 7, .02, .12, 1.15, .5, .052, .034, up_bias=.5): t.add(leaf_mesh(L, L * .58, OV2, fold=.16, bend=r.uniform(.3, .8), edge=.88, basec=(.85, .9, .7), tipc=(1, 1, .88)), m, lerp(np.array([.82, .87, .82]), np.array([1, 1, .88]), u) * r.uniform(.92, 1.05), (.1 + .2 * u, 1.))
    return t.g
@tpl('flower_petunia')
def _():
    r = _rng(75); t = Tpl('PETAL'); n = 10; a = np.arange(n) * TAU / n; lob = np.where(np.arange(n) % 2 == 0, 1., .80); R = .031
    ro = R * lob * (1 + r.normal(0, .04, n)); yo = np.where(np.arange(n) % 2 == 0, .038, .043) + r.normal(0, .0015, n); V = np.r_[np.c_[np.cos(a) * ro, yo, np.sin(a) * ro], np.c_[np.cos(a) * R * .34, np.full(n, .036), np.sin(a) * R * .34], [[0, .004, 0]]]; F = []
    for j in range(n): j2 = (j + 1) % n; F += [[n + j, n + j2, j2, j], [2 * n, n + j2, n + j, -1]]
    C = np.r_[np.tile([1., 1, 1], (n, 1)) * np.where(np.arange(n) % 2 == 0, 1., .9)[:, None], np.tile([.80, .74, .80], (n, 1)), [[.50, .46, .40]]]; fl = np.r_[np.ones(n), np.full(n, .7), 0.]; t.add((V, np.array(F)[:, ::-1] if False else np.array(F), np.c_[C, fl]), None, (1, 1, 1), (0, 1)); return t.g

@tpl('leaf_basil')
def _():
    r = _rng(76); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.002, .05, 0), (0, .10, 0)], (.003, .0026, .002), (.82, .88, .6), flex=(0, .2))
    for i in range(8):
        pair = i // 2; u = pair / 3; a = pair * math.pi / 2 + (i % 2) * math.pi + r.normal(0, .15); e = lerp(1.2, .45, u); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad); l = lerp(.05, .03, u) * r.uniform(.9, 1.1); t.add(leaf_mesh(l, l * .68, OV2, fold=-.22, bend=r.uniform(.5, 1.), edge=.86, basec=(.85, .92, .7), tipc=(1, 1, .86)), frame1([0, .025 + .075 * u, 0] + rad * .008, d, unit(Y - d * d[1])), lerp(np.array([.80, .86, .78]), np.array([1, 1, .84]), u) * r.uniform(.93, 1.04), (.1, .9))
    return t.g
@tpl('leaf_parsley')
def _():
    r = _rng(77); t = Tpl('LEAF'); par = [(-120, .45, 0), (-95, .8, 1), (-62, .5, 0), (-38, .95, 1), (-16, .6, 0), (0, 1.05, 1), (16, .6, 0), (38, .95, 1), (62, .5, 0), (95, .8, 1), (120, .45, 0)]
    for i in range(6):
        a = i * GOLD; e = lerp(.2, .75, i / 5); d = unit(math.cos(e) * Y + math.sin(e) * np.array([math.cos(a), 0, math.sin(a)])); l = r.uniform(.09, .14); p = d * l; t.stick([(0, 0, 0), p * .55 + Y * .012, p], (.0016, .0014, .0012), (.8, .88, .6), flex=(0, .6))
        for s, o in ((1., 0), (.8, .9), (.8, -.9)): t.add(lobed_mesh(par, hub=(0, .15), L=.030 * s * r.uniform(.9, 1.1), cup=.35, droop=.2, vein=.12, hubc=.9, edgec=.82), frame1(p, d, Y + r.normal(0, .3, 3)) @ Rz(o) @ T(0, .006, 0), np.ones(3) * r.uniform(.86, 1.02), (.55, 1.))
    return t.g
@tpl('flower_daisy')
def _():
    r = _rng(78); t = Tpl('PETAL'); t.stick([(0, 0, 0), (.004, .09, 0), (0, .18, .006)], (.0016, .0015, .0014), rgb('#76885a'), flex=(0, .7)); m = frame1([0, .18, .006], unit([.1, 1, .25]), Z)
    for j in range(11): t.add(petal_mesh(.021, .0075, bend=.3, fold=.08, cw=(.8, 1), bend0=-.1, c0=(.92, .9, .86)), m @ Ry(j * TAU / 11 + r.normal(0, .08)) @ Rx(1.25 + r.normal(0, .1)), np.array([.98, .97, .94]) * r.uniform(.94, 1.), (.7, 1.))
    t.blob(.0078, (1, .55, 1), apply(m, [[0, .003, 0]])[0], rgb('#d9a62e'), 1, .7, axis=m * [[1, 1, 1, 0]] * 1.0 if False else None); return t.g

# ================================================================ WISTERIA
def _wist_leaf(k, pairs, L, leaflet):
    r = _rng(k); t = Tpl('LEAF'); f = np.linspace(0, 1, 9); th = .05 + .75 * f ** 1.2; y = np.r_[0, np.cumsum(np.cos(th[1:]))] / 8 * L; z = -np.r_[0, np.cumsum(np.sin(th[1:]))] / 8 * L; sp = np.c_[.01 * np.sin(f * 3), y, z]; t.stick(sp[[0, 3, 6, 8]], (.0019, .0016, .0012, .0009), (.86, .86, .6), flex=(0, .7))
    for i in range(pairs * 2 + 1):
        pr = i // 2; u = .26 + .72 * pr / pairs if i < pairs * 2 else 1.; q = np.array([np.interp(u, f, sp[:, c]) for c in range(3)]); an = np.interp(u, f, th); tg = np.array([0, math.cos(an), -math.sin(an)]); nn = np.array([0, math.sin(an), math.cos(an)]); sd = -1 if i % 2 else 1
        d = unit(np.array([sd, 0, 0]) + tg * .5 - nn * r.uniform(.05, .35) + r.normal(0, .07, 3)) if i < pairs * 2 else unit(tg - nn * .25); l = leaflet * r.uniform(.88, 1.1) * (1. if i < pairs * 2 else 1.15); t.add(leaf_mesh(l, l * .48, OV2 if k == 81 else ((.42, 1.),), fold=.16, bend=r.uniform(.2, .75), twist=r.uniform(-.25, .25), edge=.85, basec=(.86, .9, .72), tipc=(1, 1, .86)), frame1(q, d, nn + r.normal(0, .12, 3)), lerp(np.array([.88, .91, .84]), np.array([1, 1, .88]), u) * r.uniform(.92, 1.05), (u * .6, 1.))
    return t.g
@tpl('leaf_wisteria')
def _(): return _wist_leaf(81, 4, .23, .078)
@tpl('leaf_wisteria_b')
def _(): return _wist_leaf(82, 4, .22, .080)

def _raceme(k, L, n, R):
    r = _rng(k); t = Tpl('PETAL'); bend = .03; sp = lambda u: np.array([math.sin(u * 3.) * .006, u * L, bend * u * u]); t.stick([sp(0), sp(.35), sp(.7), sp(1.)], (.0022, .0018, .0013, .0008), rgb('#7f8656'), flex=(0, .9)); pale, mid, deep, bud = rgb('#e2daf0'), rgb('#b9a9e0'), rgb('#9583c8'), rgb('#7461b0')
    for i in range(n):
        u = .05 + .95 * ((i + .5) / n); a = i * GOLD + r.normal(0, .15); env = math.sin(math.pi * min(.5, .16 + u * .55)) ** .7 if u < .35 else (1 - ((u - .35) / .65) ** 1.5) * .93 + .07; s = lerp(.033, .012, u ** 1.4) * r.uniform(.9, 1.12); rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(rad + Y * lerp(.15, .9, u) + r.normal(0, .12, 3)); p = sp(u) + rad * (R * env) * r.uniform(.55, 1.); m = frame1(p - d * s * .4, d, -Y + r.normal(0, .25, 3))
        c = lerp(lerp(pale, mid, smooth(u * 2.2)), lerp(deep, bud, smooth((u - .6) * 2.5)), smooth((u - .25) * 1.5)) * r.uniform(.9, 1.06); c2 = lerp(c, deep, .55)
        V = np.array([[0, 0, 0], [-.46, .50, .22], [.46, .50, .22], [0, .95, .05], [0, .42, -.05], [-.2, .62, -.32], [.2, .62, -.32], [0, .92, -.30]]) * s; F = np.array([[0, 2, 4, -1], [0, 4, 1, -1], [4, 2, 3, -1], [1, 4, 3, -1], [0, 5, 6, -1], [5, 7, 6, -1]]); C = np.array([np.r_[c * .9, 0], np.r_[np.clip(c * 1.06, 0, 1), 1], np.r_[np.clip(c * 1.06, 0, 1), 1], np.r_[np.clip(c * 1.1, 0, 1), 1], np.r_[np.clip(lerp(c, pale, .5), 0, 1), .5], np.r_[c2, .8], np.r_[c2, .8], np.r_[c2 * .95, 1]]); t.add((V, F, np.clip(C, 0, 1)), m, (1, 1, 1), (u * .85, min(1, u * .85 + .15)))
    return t.g
@tpl('wisteria_raceme')
def _(): return _raceme(83, .36, 36, .034)
@tpl('wisteria_raceme_s')
def _(): return _raceme(84, .22, 22, .030)

# ================================================================ IVY / BOUGAINVILLEA / JASMINE / VINE / ROSE
IVY = [(-150, .47, 0), (-120, .64, 1), (-88, .55, 0), (-54, .80, 1), (-27, .68, 0), (0, 1.0, 1), (27, .68, 0), (54, .80, 1), (88, .55, 0), (120, .64, 1), (150, .47, 0)]
def _ivy(k, n, L, size):
    """Ivy spray: wavy shoot with alternate 5-lobed leaves (9 tris each) lying on the wall side (+Z = outwards)."""
    r = _rng(k); t = Tpl('LEAF'); p = np.array([(0, 0, 0), (.01, L * .35, .006), (-.008, L * .7, .004), (.004, L, 0)]); t.stick(p, (.0026, .0022, .0018, .0012), (.78, .70, .52), flex=(0, .35))
    for i in range(n):
        u = (i + .4) / n; sd = -1 if i % 2 else 1; q = np.array([np.interp(u, np.linspace(0, 1, 4), p[:, c]) for c in range(3)]); s = lerp(size, size * .62, u) * r.uniform(.86, 1.14); ld = unit(np.array([sd * lerp(.85, .35, u), .62, -.32]) + r.normal(0, .2, 3)); e = q + ld * s * .06 + Z * r.uniform(.006, .02)
        t.add(lobed_mesh(IVY, hub=(0, .10), L=s, cup=.12, droop=.24, vein=.045, hubc=1., edgec=.82, tipc=(.95, .97, .86), basec=(1, 1, .92)), frame1(e, ld, Z + r.normal(0, .25, 3)), lerp(np.array([.78, .84, .82]), np.array([1, 1, .86]), u ** 1.4) * r.uniform(.9, 1.05), (.35, .85))
    return t.g
@tpl('leaf_ivy')
def _(): return _ivy(91, 7, .23, .082)
@tpl('leaf_ivy_b')
def _(): return _ivy(92, 5, .16, .07)

@tpl('leaf_bougainvillea')
def _():
    r = _rng(93); t = Tpl('LEAF'); L = .17; p = np.array([(0, 0, 0), (.006, L * .5, .004), (0, L, -.006)]); t.stick(p, (.0026, .0022, .0013), (.72, .64, .48), flex=(0, .4))
    for i in range(7):
        u = (i + .3) / 7; a = i * 2.6 + r.normal(0, .25); e = lerp(1.2, .5, u); rad = np.array([math.cos(a), 0, math.sin(a) * .8]); d = unit(math.cos(e) * Y + math.sin(e) * rad); l = lerp(.072, .048, u) * r.uniform(.9, 1.12); q = np.array([np.interp(u, [0, .5, 1], p[:, c]) for c in range(3)]); t.add(leaf_mesh(l, l * .62, OV2, fold=.2, bend=r.uniform(.2, .8), twist=r.uniform(-.2, .2), wave=.02, rng=r, edge=.84, basec=(.84, .9, .68), tipc=(1, 1, .84)), frame1(q + rad * .006, d, Z + unit(Y - d * d[1]) * .6), lerp(np.array([.82, .87, .82]), np.array([1, 1, .87]), u) * r.uniform(.9, 1.05), (.1 + .3 * u, 1.))
    return t.g
@tpl('bract_bougainvillea')
def _():
    """Inflorescence: 5 triple-bract flowers (paper bracts, 4 tris each) on thin pedicels."""
    r = _rng(94); t = Tpl('PETAL')
    for i in range(5):
        a = i * GOLD; e = .25 + .85 * (i / 4); d = unit(math.cos(e) * Y + math.sin(e) * np.array([math.cos(a), 0, math.sin(a)])); p = d * r.uniform(.035, .06); t.stick([(0, 0, 0), p], (.0012, .001), (.55, .5, .42), flex=(0, .5)); m = frame1(p, d, r.normal(0, 1, 3)); s = r.uniform(.88, 1.12)
        for j in range(3): t.add(petal_mesh(.046 * s, .044 * s, bend=r.uniform(-.25, .25), fold=.30, cw=(.78, 1), bend0=-.2, c0=(.80, .76, .80), c1=(1, .97, 1)), m @ Ry(j * TAU / 3 + r.normal(0, .12)) @ Rx(.42 + r.normal(0, .10)), np.ones(3) * r.uniform(.86, 1.), (.45, 1.))
        t.stick([apply(m, [[0, .002, 0]])[0], apply(m, [[0, .016, 0]])[0]], (.0024, .0012), (1., .97, .86), flex=(.5, .7))
    return t.g

@tpl('leaf_jasmine')
def _():
    """Star-jasmine spray: two shoots with opposite glossy dark leaves (4-8 tris)."""
    r = _rng(95); t = Tpl('LEAF')
    for sh, (ang, L, nl) in enumerate(((-.30, .20, 9), (.40, .13, 5))):
        b = Rz(ang); p = apply(b, np.array([(0, 0, 0), (.006, L * .5, .006), (0, L, 0)])); t.stick(p, (.0022, .0018, .0011), (.74, .64, .46), flex=(0, .4))
        for i in range(nl):
            pr = i // 2; u = (pr + .4) / (nl / 2 + .1); sd = -1 if i % 2 else 1; q = np.array([np.interp(u, [0, .5, 1], p[:, c]) for c in range(3)]); a = pr * .5; d = apply(b, unit(np.array([sd * math.cos(a), .75, math.sin(a) * sd * .5]) + r.normal(0, .12, 3))[None])[0] - b[:3, 3] if i < nl - 1 else apply(b, np.array([[.1, 1, .1]]))[0]; l = lerp(.060, .042, u) * r.uniform(.9, 1.1)
            t.add(leaf_mesh(l, l * .46, OV2 if (i % 3 == 0 or i == nl - 1) else ((.45, 1.),), fold=.2, bend=r.uniform(.1, .6), edge=.82, basec=(.84, .88, .7), tipc=(1, 1, .86)), frame1(q, unit(d), Z + r.normal(0, .25, 3)), lerp(np.array([.78, .84, .8]), np.array([1, 1, .86]), u) * r.uniform(.9, 1.05), (.1 + .3 * u, 1.))
    return t.g
@tpl('flower_jasmine')
def _():
    r = _rng(96); t = Tpl('PETAL')
    for i in range(6):
        a = i * GOLD; e = .3 + .7 * (i / 5); d = unit(math.cos(e) * Y + math.sin(e) * np.array([math.cos(a), 0, math.sin(a)])); p = d * r.uniform(.03, .052); t.stick([(0, 0, 0), p], (.001, .001), rgb('#8a9a62'), flex=(0, .5)); m = frame1(p, unit(d + .2 * Z), r.normal(0, 1, 3)); s = r.uniform(.9, 1.1)
        if i == 5: t.blob(.003, (1, 3, 1), p + d * .006, (.95, .93, .86), 0, .8); continue
        for j in range(5):
            V = np.array([[0, 0, 0], [-.0048, .0085, .0012], [.0058, .0105, -.0005], [.001, .0185, -.001]]) * s; t.add((V, np.array([[0, 2, 1, -1], [1, 2, 3, -1]]), np.array([[.93, .90, .72, 0], [1, 1, .98, .6], [1, 1, .98, .6], [.98, .98, .96, 1]])), m @ Ry(j * TAU / 5) @ Rx(1.28), (.985, .975, .95), (.5, 1.))
    return t.g

VINE = [(-152, .50, 0), (-120, .74, 1), (-97, .62, 0), (-76, .76, 0), (-56, .92, 1), (-38, .70, 0), (-20, .88, 0), (0, 1.04, 1), (20, .88, 0), (38, .70, 0), (56, .92, 1), (76, .76, 0), (97, .62, 0), (120, .74, 1), (152, .50, 0)]
def _vine(k, n, L, size):
    r = _rng(k); t = Tpl('LEAF'); p = np.array([(0, 0, 0), (.012, L * .35, .012), (-.008, L * .7, .006), (.004, L, -.01)]); t.stick(p, (.0034, .003, .0024, .0014), (.80, .68, .46), flex=(0, .4))
    for i in range(n):
        u = (i + .4) / n; sd = -1 if i % 2 else 1; q = np.array([np.interp(u, np.linspace(0, 1, 4), p[:, c]) for c in range(3)]); d = unit(np.array([sd, .55, .35]) + r.normal(0, .18, 3)); pl = lerp(.085, .04, u); e = q + d * pl; s = lerp(size, size * .55, u) * r.uniform(.88, 1.14); t.stick([q, e], (.0021, .0016), (.86, .76, .56), flex=(.05, .45)); ld = unit(np.array([sd * .5, .6, -.35]) + r.normal(0, .25, 3))
        t.add(lobed_mesh(VINE, hub=(0, .14), L=s, cup=.14, droop=.28, vein=.05, hubc=1., edgec=.84, tipc=(1, 1, .84), basec=(1, 1, .84)), frame1(e, ld, Z + r.normal(0, .22, 3)), lerp(np.array([.82, .87, .80]), np.array([1, 1, .82]), u ** 1.2) * r.uniform(.9, 1.05), (.4, 1.))
    return t.g
@tpl('leaf_vine')
def _(): return _vine(101, 5, .30, .088)
@tpl('leaf_vine_b')
def _(): return _vine(102, 3, .17, .098)
@tpl('tendril')
def _():
    u = np.linspace(0, 1, 12); a = u * 11; rr = .012 * (1 - .4 * u) * np.minimum(1, u * 3); p = np.c_[np.cos(a) * rr, u * .13, np.sin(a) * rr]; t = Tpl('LEAF'); t.stick(p, .0012 * (1.2 - u * .8), (.95, 1, .7), sides=3, flex=(0, 1.)); return t.g
@tpl('grape_bunch')
def _():
    r = _rng(103); t = Tpl('FOOD'); t.stick([(0, 0, 0), (0, .05, 0)], (.0022, .002), rgb('#7d7a48'), flex=(0, 0), mat='LEAF'); cols = [rgb('#3c2644'), rgb('#4a3050'), rgb('#33213c'), rgb('#5b3a52'), rgb('#54476a')]
    for i in range(30):
        u = i / 29; R = .038 * (1 - u) ** .75 + .003; a = i * GOLD; rad = np.array([math.cos(a), 0, math.sin(a)]) * R * r.uniform(.75, 1.05); t.blob(.0112 * r.uniform(.9, 1.08), (1, 1.1, 1), np.array([0, .035 + .125 * u, 0]) + rad, cols[r.integers(5)] * r.uniform(.9, 1.15), 1 if False else 0, 0.)
    return t.g

@tpl('leaf_rose')
def _():
    r = _rng(111); t = Tpl('LEAF'); t.stick([(0, 0, 0), (.004, .05, 0), (0, .10, 0)], (.0024, .002, .0014), (.82, .74, .5), flex=(0, .2))
    for j in range(2):
        a = j * 2.5; e = lerp(1.0, .55, j); rad = np.array([math.cos(a), 0, math.sin(a) * .7]); d = unit(math.cos(e) * Y + math.sin(e) * rad); b = np.array([0, .035 + .06 * j, 0]); L = .105; m = frame1(b, d, unit(Y - d * d[1]) * .6 + Z); t.stick(apply(m, np.array([(0, 0, 0), (0, L * .55, -.004), (0, L, -.016)])), (.0014, .0012, .0009), (.86, .84, .58), flex=(.1, .5))
        for i in range(5):
            u = (.42, .42, .78, .78, 1.)[i]; sd = (1, -1, 1, -1, 0)[i]; dd = unit(np.array([sd, .55, -.15]) + r.normal(0, .08, 3)) if sd else unit([0, 1, -.35]); l = (.044, .044, .050, .050, .058)[i] * r.uniform(.92, 1.08); t.add(leaf_mesh(l, l * .62, OV2 if j == 0 else ((.45, 1.),), fold=.2, bend=r.uniform(.2, .65), edge=.82, basec=(.84, .88, .7), tipc=(1, 1, .86)), m @ frame1([0, L * u, -.016 * u * u], dd, Z + r.normal(0, .12, 3)), np.ones(3) * r.uniform(.86, 1.02), (.3 + .2 * u, 1.))
    return t.g
def _cup(a0, a1, r0, r1, y0, y1, nu, flare, rr):
    """One wrapped rose petal: patch of a bowl between angles a0..a1; returns mesh (3 rows)."""
    u = np.linspace(a0, a1, nu); rows = []; col = []
    for v, (rad, y, w, c) in enumerate(((r0, y0, .55, .70), (lerp(r0, r1, .75), lerp(y0, y1, .55), 1., .88), (r1 + flare, y1, .78, 1.))):
        um = (a0 + a1) / 2; uu = um + (u - um) * w; edge = 1 - .10 * ((np.linspace(-1, 1, nu)) ** 2) * (v == 2); rows.append(np.c_[np.cos(uu) * rad, np.full(nu, y) * edge, np.sin(uu) * rad]); col.append(np.full((nu, 3), c))
    V = np.concatenate(rows); C = np.concatenate(col); F = []
    for i in range(2):
        for j in range(nu - 1): F.append([i * nu + j, (i + 1) * nu + j, (i + 1) * nu + j + 1, i * nu + j + 1])
    return V, np.array(F), np.c_[C, np.repeat([.3, .6, 1.], nu)]
@tpl('flower_rose')
def _():
    r = _rng(112); t = Tpl('PETAL'); s = 1.
    for n, r0, r1, y0, y1, fl, span, sh in ((5, .012, .030, .004, .022, .014, 1.75, 1.), (5, .010, .022, .006, .032, .007, 1.9, .95), (4, .007, .0145, .008, .037, .002, 2.3, .90), (3, .003, .008, .01, .039, -.001, 2.8, .82)):
        off = r.uniform(0, TAU)
        for j in range(n): a = off + j * TAU / n; k = 1 + r.normal(0, .05); t.add(_cup(a - span / 2, a + span / 2, r0 * k, r1 * k, y0, y1 * (1 + r.normal(0, .05)), 4 if n > 3 else 4, fl, r), None, np.array([1, 1, 1]) * sh * r.uniform(.94, 1.02), (.3, .8))
    t.blob(.006, (1, 1.6, 1), (0, .03, 0), (.74, .74, .74), 0, .4); return t.g
@tpl('bud_rose')
def _():
    r = _rng(113); t = Tpl('PETAL')
    for j in range(3): a = j * TAU / 3; t.add(_cup(a - 1.3, a + 1.3, .004, .010, .0, .028, 4, -.005, r), None, np.ones(3) * (.86 + .06 * j), (.3, .8))
    return t.g

# ================================================================ STEM (unit length along +Y, radius 1: scale it (r, L, r))
@tpl('stem_green')
def _():
    t = Tpl('LEAF'); t.stick([(0, 0, 0), (0, .5, .0), (0, 1, 0)], (1, .88, .75), (1, 1, 1), sides=3, flex=(0, .25), tip=False); return t.g
@tpl('leaf_dry')
def _():
    r = _rng(121); t = Tpl('LEAF'); t.add(leaf_mesh(.075, .034, OV2, fold=.5, bend=1.1, twist=.6, wave=.06, rng=r, edge=.8), None, (1, 1, 1), (0, .2)); return t.g

# ================================================================ GROUND: grass, weeds, moss (growth +Z)
def _grass(k, n, h0, h1, spread, w):
    r = _rng(k); t = Tpl('GRASS')
    for i in range(n):
        a = r.uniform(0, TAU); e = abs(r.normal(0, .38)) + .08; rad = np.array([math.cos(a), math.sin(a), 0]); d = unit(Z * math.cos(e) + rad * math.sin(e)); p = np.array([r.normal(0, spread), r.normal(0, spread * .8), -.004]); l = r.uniform(h0, h1); u = r.random(); t.add(blade_mesh(l, w * r.uniform(.7, 1.2), bend=r.uniform(.3, 1.2), k=2 if l < .075 else 3, basec=(.62, .66, .50), tipc=lerp(np.array([1, 1, .8]), np.array([1, .92, .66]), u)), frame1(p, d, -rad), np.ones(3) * r.uniform(.78, 1.04), (0, 1.))
    return t.g
@tpl('grass_a')
def _(): return _grass(131, 14, .035, .08, .014, .0054)
@tpl('grass_b')
def _(): return _grass(132, 20, .05, .13, .020, .0056)
@tpl('grass_c')
def _(): return _grass(133, 13, .02, .05, .018, .006)
@tpl('weed_dandelion')
def _():
    r = _rng(134); t = Tpl('GRASS')
    for i in range(9):
        a = i * GOLD + r.normal(0, .2); rad = np.array([math.cos(a), math.sin(a), 0]); d = unit(rad + Z * lerp(.18, .75, i / 8)); l = r.uniform(.07, .11) * lerp(1, .6, i / 8); t.add(leaf_mesh(l, l * .26, ((.35, .55), (.5, .95), (.66, .6), (.82, .95)), fold=.2, bend=r.uniform(.4, .9), edge=.88, mid=1., basec=(.88, .72, .6), tipc=(1, 1, .86)), frame1([0, 0, .002], d, Z), np.ones(3) * r.uniform(.8, 1.02), (0, .6))
    for sx, sy, h in ((.012, -.01, .10), (-.012, .012, .075)):
        t.stick([(0, 0, 0), (sx * .6, sy * .6, h * .6), (sx, sy, h)], (.0016, .0015, .0015), (1.0, .95, .72), flex=(0, .7))
        for j in range(11): a = j * TAU / 11; d = unit(np.array([math.cos(a), math.sin(a), .5 if j % 2 else 1.4])); V = np.array([[0, 0, 0], [-.0028, .009, 0], [.0028, .009, 0], [0, .0135, 0]]); t.add((V, np.array([[0, 2, 1, -1], [1, 2, 3, -1]]), np.c_[np.tile(rgb('#e6b62c'), (4, 1)), [.8, .9, .9, 1.]]), frame1([sx, sy, h], d, Z), (1, 1, 1) if j % 2 else (.95, .9, .8), (0, 1), mat='PETAL')
    return t.g
@tpl('weed_plantain')
def _():
    r = _rng(135); t = Tpl('GRASS')
    for i in range(8):
        a = i * GOLD; rad = np.array([math.cos(a), math.sin(a), 0]); d = unit(rad + Z * lerp(.15, .8, i / 7)); l = r.uniform(.07, .10) * lerp(1, .7, i / 7); t.add(leaf_mesh(l, l * .52, ((.22, .25), (.45, .9), (.75, .8)), fold=.22, bend=r.uniform(.4, .8), edge=.84, basec=(.9, .88, .66), tipc=(1, 1, .86)), frame1([0, 0, .002], d, Z), np.ones(3) * r.uniform(.8, 1.02), (0, .5))
    for sx, sy, h in ((.016, .008, .13), (-.01, .016, .105)):
        t.stick([(0, 0, 0), (sx, sy, h * .6)], (.0014, .0012), (.9, .95, .7), flex=(0, .5), tip=False); t.stick([(sx, sy, h * .58), (sx * 1.2, sy * 1.2, h * .75), (sx * 1.3, sy * 1.3, h)], (.0036, .0034, .001), (.72, .64, .42), sides=5, flex=(.5, .8))
    return t.g
@tpl('weed_fern')
def _():
    r = _rng(136); t = Tpl('GRASS')
    for i in range(6):
        a = i * GOLD; rad = np.array([math.cos(a), math.sin(a), 0]); d = unit(rad + Z * r.uniform(.6, 1.4)); L = r.uniform(.07, .115); n = 6; f = np.linspace(0, 1, 7); th = .1 + 1.1 * f ** 1.3; y = np.r_[0, np.cumsum(np.cos(th[1:]))] / 6 * L; z = -np.r_[0, np.cumsum(np.sin(th[1:]))] / 6 * L; m = frame1([0, 0, 0], d, Z); t.stick(apply(m, np.c_[0 * y, y, z][[0, 3, 6]]), (.001, .0009, .0006), (.55, .45, .35), flex=(0, .8))
        for j in range(n):
            u = (j + .8) / n; q = [0, np.interp(u, f, y), np.interp(u, f, z)]
            for sd in (-1, 1):
                l = .02 * (1 - .55 * u) * r.uniform(.9, 1.1); V = np.array([[0, 0, 0], [-l * .3, l * .5, l * .06], [l * .3, l * .5, l * .06], [0, l, -l * .1]]); t.add((V, np.array([[0, 2, 1, -1], [1, 2, 3, -1]]), np.c_[np.array([[.75, .8, .7], [.95, .95, .88], [.95, .95, .88], [1, 1, .86]]), [.2, .6, .6, 1]]), m @ frame1(q, unit([sd, .5, -.15]), Z), np.ones(3) * r.uniform(.84, 1.02), (u * .6, u * .6 + .3))
    return t.g
@tpl('moss_patch')
def _():
    r = _rng(137); n, m = 12, 4; V = [[0, 0, .012]]; C = [[1, 1, .9]]
    for k in range(1, m + 1):
        for j in range(n): a = j * TAU / n + .2 * k; q = k / m; rr = .055 * q * (1 + .28 * math.sin(3 * a + 1) + .18 * math.sin(5 * a + 2) + .1 * math.sin(7 * a)) * (1 + r.normal(0, .08)); V.append([math.cos(a) * rr, math.sin(a) * rr * .8, .010 * (1 - q ** 2.2) + abs(r.normal(0, .003)) * (k < m) - .002 * (k == m)]); C.append(np.array([.95, 1, .86]) * r.uniform(.72, 1.02) * (1 - .25 * q))
    F = [[0, 1 + j, 1 + (j + 1) % n, -1] for j in range(n)]
    for k in range(1, m):
        o = 1 + (k - 1) * n; F += [[o + j, o + n + j, o + n + (j + 1) % n, o + (j + 1) % n] for j in range(n)]
    return Geo().add(np.array(V), np.array(F), 'GRASS', np.c_[np.clip(np.array(C), 0, 1), np.zeros(len(V))])


class _Templates(dict):
    """Name -> Geo, each template built once (on first use); iterating builds them all."""
    def __missing__(self, k): self[k] = REG[k](); return dict.__getitem__(self, k)
    def build_all(self):
        for k in REG: self[k]
        return self
    def keys(self): self.build_all(); return dict.keys(self)
    def items(self): self.build_all(); return dict.items(self)
    def values(self): self.build_all(); return dict.values(self)
    def __iter__(self): self.build_all(); return dict.__iter__(self)
    def __len__(self): return len(REG)
    def __contains__(self, k): return k in REG

TEMPLATES = _Templates()
