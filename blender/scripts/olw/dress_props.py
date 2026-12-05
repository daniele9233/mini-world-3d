# -*- coding: utf-8 -*-
"""Street furniture of the piazza (fountain, lights, dehors, shops, details). Local flat frame of the piazza."""
import math
import numpy as np
from .core import *
from . import piazza as PZ

Z = .012                                                                         # top of the setts

def put(sk, res, m, kind='prop'):
    """Place a builder result: Geo, (Geo, lights) or dict(static, water, streams, lights)."""
    if isinstance(res, tuple): g, ls = res
    elif isinstance(res, dict):
        g = res['static']; ls = res.get('lights', [])
        for w in res.get('water', []): sk.g.merge(w, m)
        for st in res.get('streams', []): sk.streams.append(dict(points=apply(m, np.asarray(st['points'], float)).tolist(), width=float(st.get('width', .02)), kind=st.get('kind', 'stream')))
    else: g, ls = res, []
    sk.g.merge(g, m)
    for l in ls: sk.lights.append(dict(pos=tuple(apply(m, [l['pos']])[0]), power=float(l['power']), color=tuple(l['color']), radius=float(l.get('radius', .05)), kind=kind))

def hull_c(sk, name, x, y, r, h, z0=-.1, n=8):
    sk.col.append(dict(kind='hull', name=name, pts=np.array([[x + r * math.cos(a), y + r * math.sin(a), z] for a in np.linspace(0, TAU, n, endpoint=False) for z in (z0, h)])))

def hull_b(sk, name, m, sx, sy, sz):
    c = np.array([[x, y, z] for x in (-sx / 2, sx / 2) for y in (-sy / 2, sy / 2) for z in (-.1, sz)]); sk.col.append(dict(kind='hull', name=name, pts=apply(m, c)))

def face(p, target):
    """Rotation about Z so that the local -Y of an object at p looks at target (chairs facing a table)."""
    d = np.asarray(target, float)[:2] - np.asarray(p, float)[:2]; return Rz(math.atan2(d[0], -d[1]))

def heading(M): return math.atan2(M[1, 0], M[0, 0])

def run(sk, rng, PR, P):
    F = lambda b, side=0: sk.fac[b][side]
    # the fountain at the centre
    fx, fy = PZ.FC; fo = PR.fountain(seed=3); mt = fo['meta']
    for w in fo['water']: w.M = [np.full(len(m), 'POOL', dtype=object) for m in w.M]
    put(sk, fo, T(fx, fy, 0), 'fountain')
    V = np.concatenate(fo['static'].V); top = V[np.abs(V[:, 2] - mt['step_z'][0]) < .006]; far = top[np.argmax(np.hypot(top[:, 0], top[:, 1]))]; a0 = math.atan2(far[1], far[0])   # octagon orientation
    for k, (ap, h) in enumerate(zip(mt['step_apothem'], mt['step_z'])):
        rc = ap / math.cos(math.pi / 8); sk.col.append(dict(kind='hull', name=f'stone_fountain_step{k}', pts=np.array([[fx + rc * math.cos(a0 + i * math.pi / 4), fy + rc * math.sin(a0 + i * math.pi / 4), z] for i in range(8) for z in (-.1, h)])))
    hull_c(sk, 'stone_fountain_basin', fx, fy, mt['rim_r'][1], mt['rim_z'], n=24)
    for k in range(10):                                                   # sitting on the rim, facing out
        a = k * TAU / 10 + .2; d = np.array([math.cos(a), math.sin(a)]); pz = np.r_[PZ.FC + d * (mt['rim_r'][1] + .30), mt['step_z'][1]]; sk.anchor('seat', T(*pz) @ face(pz, pz[:2] + d), h=mt['rim_z'] - mt['step_z'][1], name='fountain')
    # lamp posts near the ring and at the street mouths
    for k, (x, y, arms) in enumerate(((5.9, -5.0, 2), (-5.7, 6.4, 2), (-3.0, -12.2, 0), (0.6, 12.3, 0))):
        m = T(x, y, Z) @ Rz(math.atan2(-(x - fx), (y - fy)) + (math.pi / 4 if arms else 0)); put(sk, PR.lamp_post(seed=10 + k, arms=arms, height=3.7 if arms else 3.3), m, 'street'); hull_c(sk, f'iron_lamp{k}_nocam', x, y, .2, 3.2)
    # wall lanterns beside doors and shops
    for b, info in sk.fac.items():
        for side, f in info.items():
            for e, o in zip([e for e in f['els'] if e['t'] != 'vent'], f['ops']):
                if e['t'] in ('door', 'shop') and (side == 0 or b.startswith('B')) and rng.random() < (.75 if b.startswith('B') else .3):
                    x = o['x1'] + .55 if o['x1'] + .55 < f['w'] - .3 else o['x0'] - .55
                    if .4 < x < f['w'] - .4: put(sk, PR.wall_lantern(seed=int(rng.integers(1000)), arm=.5, style='hang' if rng.random() < .6 else 'stand', scale=.95), f['M'] @ T(x, 0, min(o['z1'] + .55, 3.4)), 'facade')
    # strings of small bulbs across the square
    pairs = [(('B2', 0, 4.3), ('B7', 0, 4.6)), (('B3', 0, 3.0), ('B9', 0, 3.6)), (('B4', 0, 1.0), ('B10', 0, 4.4)), (('B1', 0, 7.5), ('B6', 0, 1.5))]
    for k, (a_, b_) in enumerate(pairs):
        A_ = apply(F(a_[0], a_[1])['M'], [[a_[2], -.06, 6.15 + .3 * (k % 2)]])[0]; B_ = apply(F(b_[0], b_[1])['M'], [[b_[2], -.06, 6.0 + .3 * (k % 2)]])[0]
        put(sk, PR.string_lights(A_, B_, sag=.9, n=int(np.linalg.norm(B_ - A_) / .9), seed=40 + k, power=.55), np.eye(4), 'string')
    # the cafe (B7): awning, marble tables, chairs, breakfasts and wine
    M = F('B7')['M']; put(sk, PR.awning(width=4.7, depth=1.6, stripes=('#efe6d6', '#6f8468'), seed=5, drop=.26), M @ T(3.4, 0, 3.32))
    for k, (x, d) in enumerate(((1.6, 1.9), (3.5, 2.6), (5.4, 1.9), (6.9, 3.4))):
        c = apply(M, [[x, -d, 0]])[0]; put(sk, PR.cafe_table_round(seed=60 + k), T(c[0], c[1], Z)); hull_c(sk, f'stone_table{k}_nocam', c[0], c[1], .40, .75)
        put(sk, (PR.breakfast if k % 2 else PR.tableware)(seed=70 + k, z=.742), T(c[0], c[1], Z) @ Rz(rng.uniform(0, TAU)))
        for j in range(2):
            a = rng.uniform(0, TAU) + j * math.pi; q = c[:2] + np.array([math.cos(a), math.sin(a)]) * .62; mc = T(q[0], q[1], Z) @ face(q, c) @ Rz(rng.normal(0, .15)); put(sk, (PR.bistro_chair if k % 2 else PR.wicker_chair)(seed=80 + k * 3 + j), mc); sk.anchor('seat', mc @ T(0, -.36, 0), h=.46, name='cafe')
    # the trattoria (B1): pergola with the vine, dressed tables, candles, hanging lamp
    M = F('B1')['M']; pg = M @ T(5.2, -1.65, Z); put(sk, PR.pergola(w=4.4, d=3.0, h=2.62, seed=7, wall=True), pg); D = __import__('olw.dress', fromlist=['add']); D.add(sk, P.pergola_vine(4.4, 3.0, 2.68, seed=8, density=.85), pg)
    for k, (x, y) in enumerate(((-1.2, -.45), (1.1, -.6))):
        c = apply(pg, [[x, y, 0]])[0]; mt = T(c[0], c[1], Z) @ Rz(heading(M) + rng.normal(0, .08)); put(sk, PR.cafe_table_square(seed=90 + k, cloth=True), mt); hull_b(sk, f'wood_table{k}_nocam', mt, .85, .85, .76)
        put(sk, PR.tableware(seed=95 + k, z=.742, lights=True), mt, 'candle')
        for j, dy in enumerate((.62, -.62)):
            q = apply(mt, [[0, dy, 0]])[0]; mc = T(q[0], q[1], Z) @ face(q, c); put(sk, PR.wicker_chair(seed=100 + k * 2 + j), mc); sk.anchor('seat', mc @ T(0, -.36, 0), h=.46, name='trattoria')
    put(sk, PR.hanging_lamp(seed=3, drop=.5), pg @ T(-.1, 0, 2.6), 'pergola'); put(sk, PR.chalkboard(seed=2), M @ T(3.1, -.55, Z) @ Rz(.25)); put(sk, PR.broom(seed=1), M @ T(.62, -.14, Z) @ Rx(-.12))
    # bakery (B6) and grocer (B3)
    put(sk, PR.awning(width=2.9, depth=1.2, stripes=('#efe6d6', '#c97a8a'), seed=6), F('B6')['M'] @ T(2.2, 0, 3.05))
    put(sk, PR.awning(width=2.6, depth=1.1, stripes=('#efe6d6', '#6f93a8'), seed=9), F('B3')['M'] @ T(4.7, 0, 2.95))
    for k, (kind, x) in enumerate((('lemons', 3.65), ('tomatoes', 4.2), ('peaches', 5.25), ('oranges', 5.8))):
        put(sk, PR.fruit_crate(kind, seed=120 + k), F('B3')['M'] @ T(x, -.42, Z + (.24 if k % 2 else 0)) @ Rz(rng.normal(0, .05)))
    hull_b(sk, 'crates', F('B3')['M'] @ T(4.7, -.42, 0), 2.6, .45, .55)
    # flower shop (B10)
    put(sk, PR.awning(width=3.2, depth=1.25, stripes=('#efe6d6', '#35584a'), seed=11), F('B10')['M'] @ T(2.9, 0, 2.95))
    cols = ['#b8242f', '#f2efe9', '#e27a8a', '#d9a862', '#8f7ac0', '#efe6d6', '#c8384a']
    for k in range(7): put(sk, PR.flower_bucket(seed=130 + k, color=cols[k], h=rng.uniform(.26, .36)), F('B10')['M'] @ T(1.55 + k * .34 + rng.normal(0, .03), -.38 - (k % 2) * .16, Z))
    put(sk, PR.watering_can(seed=4), F('B10')['M'] @ T(4.65, -.35, Z) @ Rz(.6)); hull_b(sk, 'buckets', F('B10')['M'] @ T(2.6, -.45, 0), 2.6, .6, .6)
    # benches facing the fountain, bicycle, cat, pigeons
    for k, a in enumerate((math.radians(205), math.radians(335))):
        p = PZ.FC + np.array([math.cos(a), math.sin(a)]) * 5.5; m = T(p[0], p[1], Z) @ face(p, PZ.FC); put(sk, PR.bench_wood_iron(seed=140 + k), m); hull_b(sk, f'wood_bench{k}_nocam', m, 1.6, .6, .5)
        for x in (-.36, .36): sk.anchor('seat', m @ T(x, -.41, 0), h=.45, name='bench')
    m = F('B2')['M'] @ T(3.0, -.30, Z) @ Rz(math.pi); put(sk, PR.bicycle(seed=2, lean=.18, color='#3f5e4c'), m); hull_b(sk, 'iron_bike_nocam', m, 1.75, .45, 1.0)
    put(sk, PR.cat_sleeping(seed=1), F('B8')['M'] @ T(2.0, -.25, .13) @ Rz(.4)); put(sk, PR.cat_bowl(seed=1), F('B8')['M'] @ T(2.7, -.6, Z))
    for k in range(4):
        p = PZ.FC + np.array([math.cos(1.0 + k * .9), math.sin(1.0 + k * .9)]) * rng.uniform(3.9, 5.0); put(sk, PR.pigeon('peck' if k % 2 else 'stand', seed=150 + k), T(p[0], p[1], Z) @ Rz(rng.uniform(0, TAU)))
    # wall details
    put(sk, PR.shrine_niche(seed=2), F('B9')['M'] @ T(4.65, 0, 2.35))
    for k, (b, x) in enumerate((('B2', .55), ('B8', 2.95), ('B9', 4.25), ('B3', 2.55))): put(sk, PR.letterbox(seed=160 + k), F(b)['M'] @ T(x, 0, 1.25))
    for k, (b, x) in enumerate((('B9', 3.4), ('B8', 2.0), ('B4', 3.4))): put(sk, PR.doormat('coir' if k % 2 else 'rag', seed=170 + k), F(b)['M'] @ T(x, -.75, Z - .004))
    # laundry over the alleys, bunting over the north street
    for k, (pa, pb, h) in enumerate(((('B6', 1, 1.2), ('B7', 3, 7.6), 5.8), (('B1', 1, 2.2), ('B2', 3, 6.8), 5.2))):
        A_ = apply(F(*pa[:2])['M'], [[pa[2], -.05, h]])[0]; B_ = apply(F(*pb[:2])['M'], [[pb[2], -.05, h + .15]])[0]; put(sk, PR.laundry_line(A_, B_, seed=180 + k), np.eye(4))
    A_ = apply(F('B3')['M'], [[6.4, -.05, 7.2]])[0]; B_ = apply(F('B4')['M'], [[.3, -.05, 7.4]])[0]; put(sk, PR.bunting(A_, B_, seed=3), np.eye(4))
    # on the ground
    for k, (x, y) in enumerate(((2.1, -16.0), (-2.6, 17.5), (-18.0, 2.3), (18.5, 1.4))): put(sk, PR.manhole(seed=190 + k), T(x, y, Z - .006) @ Rz(rng.uniform(0, TAU)))
    for k, (x, y) in enumerate(((1.9, -13.0), (6.1, -12.6))): put(sk, PR.bollard(seed=200 + k), T(x, y, Z)); hull_c(sk, f'stone_bollard{k}_nocam', x, y, .16, .6)
    print('props: lights', len(sk.lights), 'streams', len(sk.streams), 'colliders', len(sk.col), flush=True)
