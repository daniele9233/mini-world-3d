# -*- coding: utf-8 -*-
"""Set dressing of the piazza and of the planet: vegetation now, street furniture when olw.props exists.
Called by build_piazza.py as dress.run(sk, plants=True). Works in the local flat frame of the piazza (bent later)."""
import math
import numpy as np
from .core import *
from . import ground as GR, piazza as PZ, planet as PLN

GERA = ['#b8242f', '#c8384a', '#d65a78', '#e27a8a', '#f2efe9', '#c63c2c']

def add(sk, plant, m=None):
    """Merge a Plant (static + instances) into the sink at matrix m."""
    p = plant.placed(m) if m is not None else plant
    sk.g.merge(p.static)
    for k, i in p.inst.items():
        if not len(i): continue
        if k not in sk.inst: sk.inst[k] = Instances(k, i.template)
        sk.inst[k].put_many(i.m, i.t)

def thin(plant, keep, grow, seed=0):
    """Far LOD of a plant: keep a fraction of every instanced set and enlarge what is left so that the mass reads the same."""
    from .plants import Plant
    r = np.random.default_rng(seed); q = Plant(); q.static.merge(plant.static)
    for k, i in plant.inst.items():
        if not len(i): continue
        m = np.array(i.m); t = np.array(i.t); sel = r.random(len(m)) < keep
        if not sel.any(): sel[int(r.integers(len(m)))] = True
        m = m[sel]; m[:, :3, :3] *= grow; q.inst[k] = Instances(k, i.template); q.inst[k].put_many(list(m), [tuple(x) for x in t[sel]])
    return q

def add_whole(sk, name, plant, ms, tints=None):
    """A whole plant flattened into one template, instanced many times (far trees, shrubs on the hills)."""
    if name not in sk.inst: sk.inst[name] = Instances(name, plant.flat())
    for k, m in enumerate(ms): sk.inst[name].put(m, (tints[k] if tints is not None else (1, 1, 1, 0)))

def planter(L, rng, tint=None):
    """Simple terracotta trough for a window sill (until props provides a richer one). Origin: centre of the soil surface."""
    tint = tint or jitter(rng, hexc('#b86a48', .35), .06, .015); g = Geo(); h = .15; d = .19
    g.merge(box(L, d, h, 'TERRACOTTA', tint, .012), T(0, 0, -h / 2 - .005)); g.merge(box(L + .03, d + .03, .03, 'TERRACOTTA', jitter(rng, tint, .05, .01), .01), T(0, 0, -.012))
    g.merge(box(L - .03, d - .03, .02, 'SOIL', hexc('#3a2c22', .6)), T(0, 0, -.006)); return g

def pot(r, h, rng, tint=None):
    """Classic rimmed terracotta pot; origin at the base centre; returns (geo, soil height)."""
    tint = tint or jitter(rng, hexc('#b8694a', .3), .07, .02); pr = [(r * .62, 0), (r * .66, .02), (r * .9, h * .80), (r * .9, h * .82), (r * 1.02, h * .84), (r * 1.05, h * .92), (r * 1.02, h), (r * .9, h), (r * .86, h * .95)]
    g = lathe(pr, 'TERRACOTTA', tint, 28); g.merge(disc(r * .86, 'SOIL', hexc('#3b2d22', .6), 20, h * .9)); g.merge(disc(r * .62, 'TERRACOTTA', tint, 20, 0.0, flip=True)); return g, h * .9

def facade_world(sk, name, side):
    f = sk.fac[name][side]; return f['M'], f['w'], f['H'], f['ops']

def run(sk, plants=True, props=True, seed=7):
    rng = np.random.default_rng(seed)
    try: from . import props as PR
    except ImportError: PR = None
    sk.streams = getattr(sk, 'streams', [])
    if props and PR is not None:
        from . import dress_props, plants as P
        dress_props.run(sk, rng, PR, P)
    if plants: dress_plants(sk, rng, PR)

# ------------------------------------------------------------------ vegetation
def dress_plants(sk, rng, PR=None):
    from . import plants as P
    # window boxes and balconies from the anchors
    for i, a in enumerate(sk.anchors):
        m = a['m']
        if a['kind'] == 'sill':
            L = a['w'] * .92
            if PR is not None: sk.g.merge(PR.planter_box(L, seed=i, depth=.2, height=.17), m @ T(0, 0, -.004))
            else: sk.g.merge(planter(L, rng), m @ T(0, 0, .17))
            col = GERA[int(rng.integers(len(GERA)))] if rng.random() < .7 else [GERA[int(rng.integers(len(GERA)))], '#f2efe9']
            add(sk, (P.geranium_box if rng.random() < .75 else P.petunia_box)(L - .06, seed=100 + i, **({'color': col} if True else {})) if rng.random() < .75 else P.petunia_box(L - .06, seed=100 + i), m @ T(0, 0, .17))
        elif a['kind'] == 'balcony':
            w = a['w']; n = max(2, int(w / .55))
            for k in range(n):
                x = -w / 2 + .25 + (w - .5) * (k / max(1, n - 1)); r = rng.uniform(.13, .19); mm = m @ T(x, .22 + rng.uniform(-.04, .04), 0) @ Rz(rng.uniform(0, TAU))
                if PR is not None: kd = ['classic', 'bell', 'bowl', 'cylinder'][int(rng.integers(4))]; sk.g.merge(PR.terracotta_pot(kd, size=r * 2.4, seed=i * 7 + k), mm); sh = PR.pot_info(kd, r * 2.4)['soil_z']
                else: g, sh = pot(r, r * 1.5, rng); sk.g.merge(g, mm)
                kind = rng.random(); pl = P.geranium(seed=200 + i * 7 + k, color=GERA[int(rng.integers(len(GERA)))], cascade=rng.random() < .5, r=r * .9) if kind < .55 else (P.potted_mix(seed=200 + i * 7 + k, r=r * .9) if kind < .8 else P.rosemary(seed=200 + i * 7 + k, h=.45))
                add(sk, pl, mm @ T(0, 0, sh))
            if rng.random() < .45: add(sk, P.hanging_wisteria(w * .9, seed=300 + i, drop=rng.uniform(.4, .7)), m @ T(0, -.02, -.16))
            elif rng.random() < .5: add(sk, P.petunia_box(min(1.2, w * .45), seed=330 + i), m @ T(rng.uniform(-w / 4, w / 4), -.10, .55))
    # climbers on chosen walls: (building, side, kind, start x list, coverage)
    plan = [('B8', 0, 'wisteria', [.35, 6.9], .34), ('B7', 0, 'bougainvillea', [.25, 8.2], .30), ('B3', 0, 'jasmine', [.25], .26), ('B10', 0, 'rose', [5.0], .26), ('B2', 3, 'ivy', [.5, 4.0], .42), ('B6', 1, 'ivy', [.4, 3.5], .40), ('B9', 3, 'vine', [.3], .3), ('B4', 0, 'ivy', [.2], .12)]
    for j, (b, side, kind, xs, cov) in enumerate(plan):
        if b not in sk.fac or side not in sk.fac[b]: continue
        M, w, H, ops = facade_world(sk, b, side); obs = [(o['x0'] - .12, o['x1'] + .12, o['z0'] - .2 if o['z0'] > .2 else 0, o['z1'] + .25) for o in ops]
        add(sk, P.climber(w, min(H - .4, 8.5), seed=400 + j, kind=kind, obstacles=obs, start_points=xs, coverage=cov, density=1.0 if b in ('B7', 'B8', 'B3', 'B10') else .7), M @ T(0, -.03, 0) @ Rz(0))
    for b in [k for k in sk.fac if k.startswith('R')][:6]:
        side = min(sk.fac[b]); M, w, H, ops = facade_world(sk, b, side)
        if rng.random() < .5: add(sk, P.climber(w, min(H - .4, 7), seed=hash(b) % 997, kind=['ivy', 'vine', 'bougainvillea'][int(rng.integers(3))], obstacles=[(o['x0'] - .1, o['x1'] + .1, o['z0'] - .2, o['z1'] + .2) for o in ops], coverage=.3, density=.5), M @ T(0, -.03, 0))
    # trees and shrubs in the town
    for (x, y, h, s) in ((-3.2, 29.0, 8.5, 1), (-1.5, 30.5, 9.5, 2), (19.5, 21.0, 9.0, 3)): add(sk, P.cypress(seed=s, h=h, density=.8), T(x, y, 0))
    add(sk, P.stone_pine(seed=4, h=10.5, density=.7), T(-28.0, 1.5, 0)); add(sk, P.olive_tree(seed=5, h=4.4, density=.9), T(-24.5, -16.0, 0))
    for k, (x, y, kind) in enumerate(((12.85, -.15, 'lemon'), (11.8, -7.95, 'lemon'), (-11.3, -.4, 'lemon'), (-10.4, 1.9, 'oleander'), (3.4, 11.2, 'box'), (-0.6, 11.4, 'box'), (8.2, -10.0, 'hyd'), (-4.3, -11.2, 'lemon'), (12.4, 3.6, 'box'))):
        r = .42 if kind == 'lemon' else .3
        if PR is not None: kd = 'festoon' if kind == 'lemon' else ['classic', 'orcio', 'bell'][k % 3]; sk.g.merge(PR.terracotta_pot(kd, size=r * 2.2, seed=600 + k), T(x, y, .012)); sh = PR.pot_info(kd, r * 2.2)['soil_z'] + .012
        else: g, sh = pot(r, r * 1.25, rng); sk.g.merge(g, T(x, y, 0))
        sk.col.append(dict(kind='hull', name=f'pot{k}', pts=np.array([[x + r * math.cos(a), y + r * math.sin(a), z] for a in np.linspace(0, TAU, 8, endpoint=False) for z in (-.1, r * 1.25)])))
        pl = {'lemon': lambda: P.lemon_tree(seed=500 + k, h=1.9), 'oleander': lambda: P.oleander(seed=500 + k, h=1.6), 'box': lambda: P.boxwood(seed=500 + k, r=.32, shape='ball' if k % 2 else 'cone'), 'hyd': lambda: P.hydrangea(seed=500 + k)}[kind]()
        add(sk, pl, T(x, y, sh) @ Rz(rng.uniform(0, TAU)))
    # grass and weeds in the joints: along the walls of the piazza and around the fountain
    poly = np.array(PZ.PIAZZA); pts = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        L = np.linalg.norm(b - a); n = int(L * 2.2); t = rng.random(n); d = (b - a) / L; nn = np.array([d[1], -d[0]]) * -1; q = a + (b - a) * t[:, None] + nn * rng.uniform(1.05, 1.25, n)[:, None]; pts.append(q)
    ang = rng.uniform(0, TAU, 90); pts.append(PZ.FC + np.c_[np.cos(ang), np.sin(ang)] * rng.uniform(3.48, 3.6, 90)[:, None])
    q = np.concatenate(pts); q = np.c_[q, np.full(len(q), -.008)]; add(sk, P.ground_scatter(q, seed=11, mix='joints'))
    ys = rng.uniform(-30, -14, 90); q2 = np.c_[np.where(rng.random(90) < .5, 1.4, 6.3) + rng.normal(0, .12, 90), ys, np.full(90, -.008)]; add(sk, P.ground_scatter(q2, seed=12, mix='wall'))
    dress_planet(sk, rng, P)

def dress_planet(sk, rng, P, R=90.0):
    """Olive groves, cypress rows, stone pines and macchia on the hills, as whole-plant instances."""
    def place(x, y):
        d = unit(bend(np.array([[x, y, 0.0]]), R)); z = PLN.height(d, R)[0]; return T(x, y, z - .05), z
    def land_ok(x, y):
        d = unit(bend(np.array([[x, y, 0.0]]), R)); return PLN._caps(d)[0] > .045 and PLN.height(d, R)[0] > PLN.SEA + 1.0
    trees = {'olive': [thin(P.olive_tree(seed=s, h=4.0 + s % 3 * .4, density=.28), .22, 1.7, s) for s in (11, 12, 13)], 'cyp': [thin(P.cypress(seed=s, h=8 + s % 3, density=.3), .25, 1.6, s) for s in (21, 22)], 'pine': [thin(P.stone_pine(seed=s, h=10, density=.3), .22, 1.7, s) for s in (31, 32)], 'ole': [thin(P.oleander(seed=s, h=1.6, density=.35), .14, 1.9, s) for s in (41, 42)], 'ros': [thin(P.rosemary(seed=s, h=.6, density=.5), .2, 1.7, s) for s in (51,)]}
    ms = {k: [[] for _ in v] for k, v in trees.items()}
    def put(kind, x, y, s=1.0):
        if np.hypot(x, y) < 44 or not land_ok(x, y): return False
        m, z = place(x, y); i = int(rng.integers(len(trees[kind]))); ms[kind][i].append(m @ Rz(rng.uniform(0, TAU)) @ S(s * rng.uniform(.9, 1.1))); return True
    # olive groves on terraces
    for c in range(14):
        a = rng.uniform(0, TAU); r = rng.uniform(52, 135); cx, cy = math.cos(a) * r, math.sin(a) * r
        for i in range(-3, 4):
            for j in range(-2, 3):
                if rng.random() < .8: put('olive', cx + i * 5.2 + rng.normal(0, .6), cy + j * 5.2 + rng.normal(0, .6))
    # cypress rows along roads
    for c in range(6):
        a = rng.uniform(0, TAU); r = rng.uniform(48, 115); d = rng.uniform(0, TAU)
        for k in range(9): put('cyp', math.cos(a) * r + math.cos(d) * k * 3.4, math.sin(a) * r + math.sin(d) * k * 3.4)
    for k in range(400):
        a = rng.uniform(0, TAU); r = rng.uniform(46, 175); x, y = math.cos(a) * r, math.sin(a) * r; d = unit(bend(np.array([[x, y, 0.0]]), R)); F = PLN._caps(d)[0]
        if .045 < F < .10 and rng.random() < .35: put('pine', x, y)
        elif rng.random() < .55: put('ole' if rng.random() < .5 else 'ros', x, y)
        elif rng.random() < .25: put('cyp', x, y)
    for kind, lst in ms.items():
        for i, mlist in enumerate(lst):
            if mlist: add_whole(sk, f'far_{kind}{i}', trees[kind][i], mlist, [tuple(np.clip(np.array([.78, .80, .70]) * rng.uniform(.85, 1.05), 0, 1)) + (0.,) for _ in mlist])
    print('planet trees', {k: sum(len(x) for x in v) for k, v in ms.items()}, {f'far_{k}{i}': trees[k][i].tris() for k in trees for i in range(len(trees[k]))}, flush=True)

# ------------------------------------------------------------------ street furniture (filled in when olw.props is ready)
def dress_props(sk, rng, PR):
    pass
