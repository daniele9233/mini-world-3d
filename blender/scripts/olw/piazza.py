# -*- coding: utf-8 -*-
"""The vertical slice: piazza A. Local frame: x east, y north, z up, origin at the centre. Buildings, streets, paving."""
import math
import numpy as np
from .core import *
from . import arch as A, town as TN, ground as GR
from .arch import TRAV, STONE_D, IRON, WOOD_D, WOOD_M

FC = np.array([0.0, 0.5])                       # fountain centre
CW = dict(a=(-12.5, -9.0), b=(-13.5, 1.0), c=(-13.6, 3.6), d=(-11.0, 10.5), e=(-4.6, 12.6), f=(-0.6, 13.0), g=(6.2, 12.2), h=(11.6, 8.8), i=(13.4, 2.4), j=(13.6, 0.2), k=(12.4, -8.4), l=(6.4, -12.4), m=(1.4, -13.2), n=(-5.4, -12.9))
PIAZZA = [CW[k] for k in 'abcdefghijklmn']      # clockwise outline of the open space
def _out(prev, cur, nxt, d):
    p, c, n = (np.array(q, float) for q in (prev, cur, nxt)); u = unit(c - p); v = unit(n - c); nu = np.array([-u[1], u[0]]); nv = np.array([-v[1], v[0]]); b = unit(nu + nv); return tuple(c + b * d / max(.4, b @ nu))
C = {k: np.array(v) for k, v in CW.items()}
O = dict(a=(-21.2, -12.4), b=(-22.6, .55), c=(-22.6, 3.25), d=_out(CW['c'], CW['d'], CW['e'], 8.6), e=(-4.9, 21.6), f=(-.5, 21.8), g=_out(CW['f'], CW['g'], CW['h'], 8.6), h=_out(CW['g'], CW['h'], CW['i'], 8.4), i=(22.4, 2.75), j=(22.6, .45), k=_out(CW['j'], CW['k'], CW['l'], 8.6), l=(7.0, -21.6), m=(1.7, -21.8), n=_out(CW['m'], CW['n'], CW['a'], 8.6))

SAGE, GREEN, BLUE, BROWN, TEAL, GREYB = hexc('#6f8468', .3), hexc('#3f5e4c', .3), hexc('#7f9cad', .3), hexc('#6b5444', .35), hexc('#4d7472', .3), hexc('#8b9a98', .3)
W = lambda x, z, w=.98, h=1.58, **k: dict(t='win', x=x, z=z, w=w, h=h, **k)
BAL = lambda x, z, w=1.08, h=2.28, **k: dict(t='bal', x=x, z=z, w=w, h=h, **k)
DOOR = lambda x, w=1.25, h=2.75, **k: dict(t='door', x=x, w=w, h=h, **k)
SHOP = lambda x, w=3.0, h=2.75, **k: dict(t='shop', x=x, w=w, h=h, **k)
G_ = lambda x, z=1.1, w=.9, h=1.45, **k: dict(t='win', x=x, z=z, w=w, h=h, sh=None, grate=1, **k)

def town(sk, seed=11):
    R = lambda s: np.random.default_rng(seed * 1000 + s); B = lambda *a, **k: TN.building(sk, *a, **k)
    raf = lambda **k: dict(dict(type='gable', pitch=18, ov=.62, eave='rafter'), **k); cor = lambda **k: dict(dict(type='hip', pitch=17, ov=.5, eave='cornice'), **k)
    # B1 trattoria, low, ochre: lets the sun in
    B('B1', [C['a'], C['b'], O['b'], O['a']], 6.75, dict(plaster=hexc('#dcb477'), plaster2=hexc('#cfa268'), h2=1.35, shutter=GREEN, damage=.27, bands=(3.42,), plinth=.55, sur='plaster'),
      {0: [DOOR(1.5, 1.15, 2.55, arch=1, door=hexc('#5a3f2c', .3)), SHOP(5.2, 2.7, 2.6, room='trattoria', doorbay=1, door=hexc('#51402f', .3), name='trattoria'), G_(8.3, .95, 1.1, 1.5, sur='stone', lit=1), W(1.5, 4.15, .95, 1.5, sh='open', box=1), W(3.9, 4.15, .95, 1.5, sh='half', lit=1), W(6.3, 4.15, .95, 1.5, sh='open', box=1), W(8.6, 4.15, .95, 1.5, sh='ajar')],
       1: [W(2.3, 4.2, .85, 1.35, sh='open', lit=1), dict(t='small', x=5.2, z=4.6, w=.6, h=.8, sh=None), G_(2.3, 1.2, .8, 1.2), DOOR(5.6, 1.0, 2.2)], 2: [W(3, 4.2), W(7, 4.2)], 3: [W(4, 4.2)]},
      R(1), roof=raf(pitch=16), bead=(0, 1), seed=1, chimneys=[(.25, .6, {}), (.8, .42, dict(h=1.0))], downs=[(0, .16)])
    # B2 grey-white over faded pink, blue shutters
    B('B2', [C['c'], C['d'], O['d'], O['c']], 9.9, dict(plaster=hexc('#d9d2c4'), plaster2=hexc('#d3a692'), h2=6.35, shutter=BLUE, damage=.31, strings=(3.3,), plinth=.7, sur='stone', rail='scroll'),
      {0: [DOOR(1.25, 1.05, 2.45, sur='hood', door=hexc('#3c5a63', .3)), G_(3.6, lit=1), DOOR(5.9, 1.2, 2.65, arch=1, door=hexc('#5b412e', .3)), W(1.3, 4.1, sh='open', box=1), BAL(4.3, 3.62, bw=3.1, rail='scroll'), W(1.3, 7.15, .95, 1.45, sh='closed'), W(3.7, 7.15, .95, 1.45, sh='open', lit=1), W(6.0, 7.15, .95, 1.45, sh='open')],
       3: [W(6.6, 4.1, sh='half', lit=1), W(6.6, 7.1), G_(6.6), dict(t='small', x=3.0, z=4.6, w=.6, h=.85, sh=None)], 2: [], 1: []},
      R(2), roof=raf(pitch=19, ov=.55), bead=(0,), seed=2, chimneys=[(.6, .55, {})], downs=[(0, 7.1)])
    # B3 cream, green shutters, narrow
    B('B3', [C['d'], C['e'], O['e'], O['d']], 10.7, dict(plaster=hexc('#e6d3ab'), plaster2=hexc('#dcc193'), h2=3.4, shutter=SAGE, damage=.22, strings=(3.5,), plinth=.75),
      {0: [DOOR(1.7, 1.35, 2.9, arch=1, door=GREEN), SHOP(4.7, 2.4, 2.6, room='forno', bays=2, doorbay=1, door=hexc('#4f6a5c', .3), name='bottega'), W(1.5, 4.45, sh='open', box=1), BAL(4.4, 3.82, bw=2.1), W(1.5, 7.5, .95, 1.5, sh='half'), W(4.6, 7.5, .95, 1.5, sh='open', lit=1), dict(t='small', x=3.1, z=9.35, w=.62, h=.7, sh=None)],
       1: [W(2.2, 4.4, sh='open', lit=1), W(5.6, 4.4, sh='closed'), W(2.2, 7.4, .9, 1.4), G_(2.4), DOOR(5.6, 1.0, 2.3), W(5.6, 7.4, .9, 1.4, sh='ajar')], 2: [W(3, 5)], 3: []},
      R(3), roof=raf(pitch=20), bead=(1,), seed=3, chimneys=[(.4, .5, dict(h=1.4))], downs=[(0, 6.55)])
    # B4 palazzetto, sienna, hooded windows, quoins, hip roof
    B('B4', [C['f'], C['g'], O['g'], O['f']], 11.6, dict(plaster=hexc('#c98a62'), shutter=BROWN, damage=.20, strings=(3.75, 7.15), plinth=.95, sur='hood', trim=hexc('#dccdb2', .2), rail='belly'),
      {0: [DOOR(3.4, 1.6, 3.2, arch=1, door=hexc('#4a3324', .3)), G_(1.2, 1.25, .95, 1.5, lit=1), G_(5.65, 1.25, .95, 1.5), W(1.2, 4.75, 1.0, 1.7, sh=None, lit=1), BAL(3.4, 4.0, 1.15, 2.45, bw=2.5, sh=None, lit=1), W(5.65, 4.75, 1.0, 1.7, sh=None), W(1.2, 8.0, .95, 1.5, sur='stone', sh='open'), W(3.4, 8.0, .95, 1.5, sur='stone', sh='open', lit=1), W(5.65, 8.0, .95, 1.5, sur='stone', sh='half'), dict(t='small', x=1.2, z=10.25, w=.6, h=.5, sh=None), dict(t='small', x=3.4, z=10.25, w=.6, h=.5, sh=None), dict(t='small', x=5.65, z=10.25, w=.6, h=.5, sh=None)],
       3: [W(6.5, 4.75, 1, 1.6, sur='stone', sh='open', lit=1), W(3.0, 4.75, 1, 1.6, sur='stone', sh='closed'), W(6.5, 8.0, .95, 1.5, sur='stone'), W(3, 8, .95, 1.5, sur='stone', sh='half'), G_(6.5), G_(3)], 2: [W(2.6, 4.8), W(5, 8)], 1: []},
      R(4), roof=cor(), quoins=(0,), seed=4, chimneys=[(.35, .35, dict(h=1.1))], downs=[(0, 6.7)])
    chapel(sk, R(5));
    # B6 tall dusty pink, bakery
    B('B6', [C['h'], C['i'], O['i'], O['h']], 12.7, dict(plaster=hexc('#d8a996'), plaster2=hexc('#cd9a80'), h2=3.3, shutter=GREYB, damage=.28, strings=(3.4,), plinth=.7, sur='stone'),
      {0: [SHOP(2.2, 2.7, 2.6, room='forno', bays=3, doorbay=1, door=hexc('#6b4a36', .3), name='forno'), DOOR(5.2, 1.15, 2.55, arch=1, door=hexc('#57493c', .3)), W(1.2, 4.25, sh='open', box=1, lit=1), BAL(3.6, 3.7, bw=2.0), W(5.6, 4.25, sh='half'), W(1.2, 7.15, .95, 1.5, sh='open'), W(3.6, 7.15, .95, 1.5, sh='open', box=1), W(5.6, 7.15, .95, 1.5, sh='closed'), W(1.5, 10.0, .85, 1.35, sh='open', lit=1), W(3.6, 9.95, 1.0, 1.75, arch=1, sh=None), W(5.6, 10.0, .85, 1.35, sh='ajar')],
       1: [W(2.5, 4.3, sh='open', lit=1), W(6.0, 4.3), W(2.5, 7.2, .9, 1.4), W(6, 7.2, .9, 1.4, sh='closed'), G_(2.4), DOOR(5.4, 1.0, 2.3)], 2: [W(3, 5), W(6, 8)], 3: []},
      R(6), roof=raf(pitch=18, ov=.6), bead=(1,), seed=6, chimneys=[(.7, .45, {}), (.2, .6, dict(h=1.5))], downs=[(0, .15)])
    # B7 cafe, warm salmon, long balcony
    B('B7', [C['j'], C['k'], O['k'], O['j']], 10.3, dict(plaster=hexc('#dda57c'), plaster2=hexc('#e1c193'), h2=3.55, shutter=SAGE, damage=.23, strings=(3.62,), plinth=.6, sur='stone'),
      {0: [SHOP(3.4, 4.3, 2.85, room='cafe', bays=4, doorbay=2, door=hexc('#5d4433', .3), name='cafe'), DOOR(7.4, 1.2, 2.7, arch=1, door=GREEN), BAL(2.0, 3.95, 1.1, 2.3, bw=5.2, bx=3.4, corbels=4), W(4.8, 4.5, 1.0, 1.6, sh='open', lit=1), W(7.3, 4.5, sh='open', box=1), W(1.6, 7.5, .95, 1.5, sh='open'), W(4.2, 7.5, .95, 1.5, sh='half', lit=1), W(6.9, 7.5, .95, 1.5, sh='open')],
       3: [W(6.4, 4.4, sh='open', lit=1), W(3, 4.4, sh='closed'), W(6.4, 7.4), G_(6.4), DOOR(3.2, 1.0, 2.3)], 2: [W(4, 5)], 1: []},
      R(7), roof=raf(pitch=18, ov=.65), bead=(0,), seed=7, chimneys=[(.5, .55, {})], downs=[(0, 8.5)])
    # B8 faded rose, dusty blue
    B('B8', [C['k'], C['l'], O['l'], O['k']], 9.5, dict(plaster=hexc('#e0c0a8'), plaster2=hexc('#d6ae90'), h2=1.3, shutter=TEAL, damage=.30, bands=(3.4,), plinth=.6, sur='plaster'),
      {0: [DOOR(2.0, 1.2, 2.65, arch=1, door=hexc('#4d6b73', .3)), G_(4.2, lit=1), DOOR(6.1, 1.0, 2.35, sur='stone', door=hexc('#6b4f3a', .3)), W(1.6, 4.2, sh='open', box=1, lit=1), W(3.7, 4.2, sh='open'), W(5.8, 4.2, sh='half', box=1), W(1.6, 7.0, .95, 1.4, sh='ajar'), W(3.7, 7.0, .95, 1.4, sh='open', lit=1), W(5.8, 7.0, .95, 1.4, sh='closed')],
       1: [W(2.4, 4.2, sh='open', lit=1), W(6.2, 4.2), W(2.4, 7, .9, 1.35), W(6.2, 7, .9, 1.35, sh='half'), G_(2.4), DOOR(6, 1.0, 2.3)], 2: [W(4, 5)], 3: []},
      R(8), roof=raf(pitch=17), bead=(1,), seed=8, chimneys=[(.3, .6, {})], downs=[(0, 7.0)])
    # B9 ochre, brown shutters
    B('B9', [C['m'], C['n'], O['n'], O['m']], 10.1, dict(plaster=hexc('#d6a868'), plaster2=hexc('#c99a5e'), h2=3.3, shutter=BROWN, damage=.24, strings=(3.4,), plinth=.75, sur='stone', rail='scroll'),
      {0: [G_(1.3, lit=1), DOOR(3.4, 1.35, 2.85, arch=1, door=hexc('#46362a', .3)), G_(5.6), BAL(1.6, 3.7, bw=1.9, rail='scroll'), W(3.6, 4.3, sh='open', box=1), W(5.6, 4.3, sh='half', lit=1), W(1.4, 7.25, .95, 1.5, sh='open', lit=1), W(3.5, 7.25, .95, 1.5, sh='closed'), W(5.6, 7.25, .95, 1.5, sh='open')],
       3: [W(6.2, 4.3, sh='open', lit=1), W(2.6, 4.3), W(6.2, 7.2, .9, 1.4), W(2.6, 7.2, .9, 1.4, sh='closed'), G_(6.2), DOOR(3, 1.0, 2.3)], 2: [], 1: []},
      R(9), roof=raf(pitch=18), bead=(0,), seed=9, chimneys=[(.7, .5, {})], downs=[(0, .2)])
    # B10 terracotta, flower shop, lower
    B('B10', [C['n'], C['a'], O['a'], O['n']], 8.1, dict(plaster=hexc('#cf8f68'), plaster2=hexc('#e0c8a0'), h2=3.2, shutter=GREEN, damage=.27, bands=(3.3,), plinth=.6, sur='plaster'),
      {0: [SHOP(2.9, 3.0, 2.6, room='fiori', bays=3, doorbay=2, door=hexc('#6a8274', .3), name='fiori'), DOOR(6.5, 1.15, 2.5, arch=1, door=hexc('#5c4636', .3)), W(1.6, 4.2, sh='open', box=1), W(4.0, 4.2, sh='open', lit=1, box=1), W(6.5, 4.2, sh='half'), dict(t='small', x=1.6, z=6.75, w=.7, h=.75, sh=None), dict(t='small', x=4.0, z=6.75, w=.7, h=.75, sh=None, lit=1), dict(t='small', x=6.5, z=6.75, w=.7, h=.75, sh=None)], 1: [], 2: [W(3, 4.2)], 3: []},
      R(10), roof=raf(pitch=17), seed=10, chimneys=[(.5, .4, dict(h=1.3))], downs=[(0, 7.9)])
    # alley arches
    for (p, q, z, th) in ((C['i'] + (C['i'] * 0 + [2.6, .1]), C['j'] + [2.4, 0], 2.95, 1.9), (np.array([16.9, 2.55]), np.array([16.8, .28]), 3.3, .8)): buttress(sk, p, q, z, th, R(31))
    back_rows(sk, R, B, raf)

def buttress(sk, p, q, z, th, rng):
    """Arch between two facing walls over an alley."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); x = (q - p) / L; n = 16; a = np.linspace(0, math.pi, n + 1); g = Geo(); tn = hexc('#d2b08c', .45); up = 1.1
    arc = np.stack([L / 2 - np.cos(a) * L / 2, np.sin(a) * L * .32], 1); top = np.stack([arc[:, 0], np.full(n + 1, L * .32 + up)], 1); f = frame([*p, z], [*x, 0], [-x[1], x[0], 0], [0, 0, 1.0])
    for y, nd in ((-th / 2, -1), (th / 2, 1)):
        P = np.stack([np.stack([np.r_[arc[i][0], y, arc[i][1]] * (1 - t) + np.r_[top[i][0], y, top[i][1]] * t for t in (0, .5, 1)]) for i in range(n + 1)]); g.merge(grid(P, 'PLASTER', tn, 'arc').facing((0, nd, 0)))
    P = np.stack([np.stack([np.r_[arc[i][0], y, arc[i][1]] for y in np.linspace(-th / 2, th / 2, 4)]) for i in range(n + 1)]); g.merge(grid(P, 'PLASTER', tn, 'arc').facing((0, 0, -1))); P = np.stack([np.stack([np.r_[t * L, y, L * .32 + up] for y in np.linspace(-th / 2 - .06, th / 2 + .06, 4)]) for t in np.linspace(0, 1, 5)]); g.merge(grid(P, 'ROOF', hexc('#9a5f45', .5), 'arc').facing((0, 0, 1)))
    for s in (-1, 1): g.merge(A.run_moulding(0, L, L * .32 + up - .1, 'band', 'PLASTER', hexc('#dcc7a6', .3)), T(0, s * th / 2, 0) @ (np.eye(4) if s < 0 else T(L, 0, 0) @ Rz(math.pi)))
    sk.g.merge(g, f)

def chapel(sk, rng):
    """B5: little stone chapel with portal, rose window and pediment; bell tower behind."""
    a, b = C['g'], C['h']; L = np.linalg.norm(b - a); x = np.r_[(b - a) / L, 0]; f = frame([*a, 0], x, np.cross([0, 0, 1.0], x), [0, 0, 1.0]); H = 7.6; g = Geo(); tr = hexc('#dccfb4', .25); j = lambda k=.05: jitter(rng, tr, k, .012)
    st = dict(TN.STYLE, plaster=hexc('#e4d8bf'), damage=.26); fn = TN.plaster_fn(st['plaster'], H, L, .26, None, 0, 50); cx = L / 2; portal = dict(x0=cx - .95, x1=cx + .95, z0=.36, z1=4.1, rise=.95); rose = dict(x0=cx - .72, x1=cx + .72, z0=5.05, z1=6.49, rise=.72)
    g.merge(A.wall(0, L, 0, H, [portal, dict(rose)], 'PLASTER', fn, .45)); pz = H; ap = 1.75      # pediment wall
    n = 12; t = np.linspace(0, 1, n); V = np.stack([np.stack([[L * u, 0, pz + ap * (1 - abs(2 * u - 1)) * v] for v in (0, .5, 1)]) for u in t]); g.merge(grid(V, 'PLASTER', fn(V.reshape(-1, 3)).reshape(n, 3, 4), 'arc').facing((0, -1, 0)))
    g.merge(A.reveal(portal, .42, 'STONE', lambda P: np.tile(np.array(tr), (len(P), 1)), sill=False)); lw = .95
    for k in range(2): g.merge(A.door_leaf(lw - .006, 2.75, hexc('#5b4030', .3), rng, 4, 'wood'), T(portal['x0'] + k * lw + .003, .40, .37))
    g.merge(box(1.9, .12, .12, 'STONE', j(), .01), T(cx, .38, 3.18)); g.merge(TN.arch_panel(portal, .40, 'STONE', j())); g.merge(TN.sur_arch(dict(portal, sill=True), tr, rng, .34, .10))
    # rose window: circle = arch above + mirrored arch below
    ring = np.linspace(0, TAU, 41); cz = 5.77; R0 = .72
    g.merge(Geo().add(np.r_[[[cx, .16, cz]], np.c_[cx + np.cos(ring) * R0, np.full(41, .16), cz + np.sin(ring) * R0]], np.array([[0, i + 1, i + 2] for i in range(40)])[:, [0, 1, 2]], 'WINDOW', (.16, .13, .12, 1.0)).facing((0, -1, 0)))
    arc = np.linspace(math.pi, TAU, 15)
    for lo, hi in ((0, 7), (7, 14)):
        cor = (cx - R0, 5.05) if lo == 0 else (cx + R0, 5.05); q = np.c_[cx + np.cos(arc[lo:hi + 1]) * R0, cz + np.sin(arc[lo:hi + 1]) * R0]; V = np.array([cor] + q.tolist()); V3 = np.c_[V[:, 0], np.zeros(len(V)), V[:, 1]]; F = np.array([[0, i + 1, i + 2] for i in range(len(q) - 1)]); g.merge(Geo().add(V3, F, 'PLASTER', fn(V3), V[np.c_[F, np.zeros(len(F), int)]]).facing((0, -1, 0)))
    for r_, w_, y_ in ((R0 + .13, .26, -.05), (R0 - .02, .10, .04)): p = np.linspace(0, TAU, 48, endpoint=False); g.merge(sweep([(-w_ / 2, 0), (w_ / 2, 0), (w_ / 2, .10), (w_ / 2 - .03, .13), (-w_ / 2 + .03, .13), (-w_ / 2, .10)], np.c_[cx + np.cos(p) * r_, np.full(48, y_ + .08), cz + np.sin(p) * r_], 'STONE', j(), up=(0, -1, 0), closed=True))
    for k in range(8):
        an = k * TAU / 8; d = np.array([math.cos(an), 0, math.sin(an)]); o = np.array([cx, .10, cz]); g.merge(tube([o + d * .16, o + d * (R0 - .05)], .028, 'STONE', j(), 8)); p = np.linspace(0, TAU, 13); cc = o + np.array([math.cos(an + TAU / 16), 0, math.sin(an + TAU / 16)]) * .50; g.merge(tube(np.c_[cc[0] + np.cos(p) * .13, np.full(13, cc[1]), cc[2] + np.sin(p) * .13], .02, 'STONE', j(), 6))
    p = np.linspace(0, TAU, 25); g.merge(tube(np.c_[cx + np.cos(p) * .16, np.full(25, .10), cz + np.sin(p) * .16], .03, 'STONE', j(), 8))
    for s in (0, 1):                                              # pilasters
        xx = .36 if s == 0 else L - .36; g.merge(box(.56, .16, H - .9, 'STONE', j(), .012), T(xx, -.04, .55 + (H - .9) / 2)); g.merge(box(.74, .26, .22, 'STONE', j(), .03), T(xx, -.06, .66)); g.merge(box(.68, .22, .10, 'STONE', j(), .03), T(xx, -.05, .82))
        for dz, w_ in ((0, .62), (.10, .68), (.2, .76)): g.merge(box(w_, .16 + (w_ - .5) * .4, .09, 'STONE', j(), .02), T(xx, -.06, H - .62 + dz))
    g.merge(A.run_moulding(-.1, L + .1, H - .30, 'cornice', 'STONE', j(), .85)); rk = unit(np.array([L / 2, 0, ap])); pr = A.moulding('cornice', .75)
    for s in (0, 1):
        P = [[-.22, 0, pz - .02], [L / 2, 0, pz + ap + .06]] if s == 0 else [[L / 2, 0, pz + ap + .06], [L + .22, 0, pz - .02]]; u = np.array([-rk[2], 0, rk[0]]) if s == 0 else np.array([rk[2], 0, rk[0]]); g.merge(sweep(pr, np.array(P), 'STONE', j(), up=u))
    g.merge(box(.10, .10, .62, 'STONE', j(), .012), T(cx, -.1, pz + ap + .62)); g.merge(box(.36, .09, .10, 'STONE', j(), .012), T(cx, -.1, pz + ap + .74)); g.merge(box(.34, .34, .26, 'STONE', j(), .03), T(cx, -.06, pz + ap + .2))
    for k, (w_, d_) in enumerate(((3.9, 1.35), (3.2, .95), (2.6, .55))): g.merge(box(w_, d_, .125, 'STONE', jitter(rng, STONE_D, .05, .01), .025), T(cx, -d_ / 2 + .12, .06 + k * .12))
    g.merge(A.plinth(0, L, .75, rng, STONE_D, [dict(portal, sw=.4)])); g.map(lambda q: wobble(q, .018, 2.6, 555)); sk.g.merge(g, f); sk.anchor('door', f @ T(cx, -.6, .36), w=1.9, name='chapel'); sk.lights.append(dict(pos=apply(f, [[cx, -.6, 3.6]])[0], power=10, color=(1, .74, .45), radius=.1, kind='facade'))
    # nave box behind + roof
    poly = [a, b, np.array(O['h']), np.array(O['g'])]; TN.building(sk, 'B5', poly, 7.45, dict(plaster=hexc('#dfd0b4'), damage=.3, plinth=0), {1: [], 2: [], 3: []}, rng, roof=dict(type='gable', pitch=0.1, ov=.0, eave='plain', ovb=.2) if False else None, seed=55)
    p3 = [np.r_[q, 0.0] for q in poly]; fr = []
    for i in range(4): q0, q1 = p3[i], p3[(i + 1) % 4]; xx = unit(q1 - q0); fr.append((frame(q0, xx, np.cross([0, 0, 1.0], xx), [0, 0, 1.0]), np.linalg.norm(q1 - q0)))
    # roof with ridge perpendicular to the facade: use sides 1 and 3 as eaves
    Z = np.array([0, 0, 7.45]); rp = ap - .12; m0 = (p3[0] + p3[1]) / 2 + Z + [0, 0, rp]; m1 = (p3[2] + p3[3]) / 2 + Z + [0, 0, rp]; tiles = sk.instances('roof_tile', A.tile_template); rid = sk.instances('roof_ridge', A.ridge_template)
    for E0, E1, K1, K0 in ((p3[1] + Z, p3[2] + Z, m1, m0), (p3[3] + Z, p3[0] + Z, m0, m1)):
        q = np.array([E0, E1, K1, K0]); sk.g.merge(grid(TN._grid_poly(q, 14, .02), 'ROOF', np.array([.52, .40, .34, .3]), 'arc').facing((0, 0, 1)))
        qt = q.copy(); fwd = unit(a - O['g']) if False else None
        for i in range(4):          # keep the tiles 12 cm behind the pediment (the facade is wobbled, the tiles are not)
            if np.linalg.norm((qt[i][:2] - (a + b) / 2) @ np.r_[unit(b - a)[1], -unit(b - a)[0]]) < .05 or np.dot(qt[i][:2] - a, np.r_[-unit(b - a)[1], unit(b - a)[0]]) < .05: qt[i][:2] += np.r_[-unit(b - a)[1], unit(b - a)[0]] * .12
        A.roof_tiles(qt + [0, 0, .05], tiles, rng)
    A.ridge_tiles(m0 + [0, 0, .08] + np.r_[-unit(b - a)[1], unit(b - a)[0], 0] * .14, m1 + [0, 0, .08], rid, rng)
    bell_tower(sk, np.array([13.4, 16.2]), rng)

def bell_tower(sk, c, rng):
    g = Geo(); w = 3.7; tr = hexc('#d9c8a8', .3); j = lambda: jitter(rng, tr, .05, .01); Hs = [0, 6.2, 11.4, 15.2, 19.6]; fn = lambda P: np.c_[np.ones((len(P), 3)) * np.array([1.0, .97, .93]) * (.9 + .12 * fbm(P * .35 + 4, 3, 7))[:, None], np.exp(-np.maximum(P[:, 2], 0) / 1.2)]
    ops = [dict(x0=w / 2 - .95, x1=w / 2 - .12, z0=15.75, z1=18.7, rise=.415), dict(x0=w / 2 + .12, x1=w / 2 + .95, z0=15.75, z1=18.7, rise=.415), dict(x0=w / 2 - .22, x1=w / 2 + .22, z0=8.2, z1=9.9, rise=.22), dict(x0=w / 2 - .22, x1=w / 2 + .22, z0=12.6, z1=14.2, rise=.22)]
    for s in range(4):
        m = Rz(s * math.pi / 2) @ T(-w / 2, -w / 2, 0); f = Geo(); f.merge(A.wall(0, w, 0, 19.6, ops, 'BLOCKS', fn, .55, (s * 2.3, 0)))
        for o in ops: f.merge(A.reveal(o, .45, 'BLOCKS', fn)); f.merge(TN.sur_arch(dict(o, sill=True), tr, rng, .14, .035, voussoirs=False, key=False, z_imp=False) if o['z0'] > 15 else Geo())
        f.merge(lathe([(.10, 0), (.085, .05), (.075, .4), (.07, 2.0), (.085, 2.3), (.12, 2.42), (.12, 2.52)], 'STONE', j(), 14), T(w / 2, -.02, 15.75))
        for z in Hs[1:]: f.merge(A.run_moulding(-.02, w + .02, z - .14, 'string' if z < 19 else 'cornice', 'STONE', j(), 1.15 if z < 19 else .9))
        f.merge(A.run_moulding(-.05, w + .05, 15.62, 'sill', 'STONE', j(), 1.6)); f.merge(A.quoins(19.0, rng, tr, 1)); g.merge(f, m)
    g.merge(box(w - .4, w - .4, .1, 'PLANKS', WHITE), T(0, 0, 15.6)); g.merge(lathe([(0, 0), (.46, 0), (.44, .06), (.34, .3), (.27, .55), (.2, .68), (.0, .74)], 'BRASS', hexc('#7a6038', .5), 24), T(0, 0, 16.9)); g.merge(box(2.6, .14, .18, 'WOOD', WOOD_D, .02), T(0, 0, 17.75))
    z = 19.75; ov = .38; tiles = sk.instances('roof_tile', A.tile_template); rid = sk.instances('roof_ridge', A.ridge_template); apx = np.array([c[0], c[1], z + 2.1])
    cs = [np.array([c[0] + sx * (w / 2 + ov), c[1] + sy * (w / 2 + ov), z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        E0, E1 = cs[i], cs[(i + 1) % 4]; sk.g.merge(grid(TN._grid_poly(np.array([E0, E1, apx, apx]), 8, -.02), 'ROOF', np.array([.52, .40, .34, .3]), 'arc').facing((0, 0, 1))); sk.g.merge(grid(TN._grid_poly(np.array([E0, E1, apx, apx]), 4, -.06), 'PLANKS', np.array([.5, .45, .4, .3]), 'arc').facing((0, 0, -1))); A.roof_tiles([E0, E1, apx], tiles, rng); A.ridge_tiles(E0 + [0, 0, .03], apx + [0, 0, .03], rid, rng)
    g.merge(lathe([(.10, 0), (.07, .12), (.03, .2), (.02, .9), (0, .92)], 'IRON', IRON, 10), T(0, 0, z + 2.05)); g.merge(sphere(.11, 'BRASS', hexc('#a88648'), 2), T(0, 0, z + 2.75)); g.merge(box(.42, .03, .05, 'IRON', IRON, .005), T(0, 0, z + 3.0)); g.map(lambda q: wobble(q, .02, 3.0, 321)); sk.g.merge(g, T(c[0], c[1], 0) @ Rz(.32)); sk.col.append(dict(kind='hull', name='tower', pts=np.array([[c[0] + sx * 2.0, c[1] + sy * 2.0, zz] for sx in (-1, 1) for sy in (-1, 1) for zz in (-.5, 20)])))

def back_rows(sk, R, B, raf):
    """Second row: what is seen at the end of the streets and above the roofs (simpler)."""
    pal = ['#dcc08e', '#d7a688', '#e2d2b2', '#cf9a70', '#d9b98f', '#dcb0a0', '#d4c6ab', '#c9906a', '#e0c79a', '#d6b08a']; shut = [GREEN, BLUE, SAGE, BROWN, TEAL, GREYB, SAGE, GREEN, BROWN, BLUE]
    def simple(i, poly, H, sides, vis):
        r = R(100 + i); st = dict(plaster=hexc(pal[i % 10]), shutter=shut[i % 10], lod=1, damage=.22 + .08 * r.random(), plinth=.6, sur='plaster' if i % 3 else 'stone', bands=(3.4,) if i % 2 else ())
        fac = {}
        for s in range(4):
            a, b = np.array(poly[s]), np.array(poly[(s + 1) % 4]); w = np.linalg.norm(b - a); els = []
            if s in vis:
                n = max(1, int(w / 2.5)); xs = (np.arange(n) + .5) * w / n; dr = int(r.integers(n)); fl = 1
                for k, xx in enumerate(xs): els.append(DOOR(xx, 1.15, 2.5, arch=int(r.random() < .6), door=jitter(r, hexc('#5a4433', .3), .15, .03)) if k == dr else G_(xx, 1.15, .85, 1.35, lit=int(r.random() < .4)))
                z = 4.15
                while z + 1.9 < H:
                    for k, xx in enumerate(xs): els.append(W(xx, z, .92, 1.45, sh=['open', 'open', 'half', 'closed', 'ajar'][int(r.integers(5))], lit=int(r.random() < .35), box=int(r.random() < .3)))
                    z += 2.95
            fac[s] = els
        B(f'R{i}', [tuple(q) for q in poly], H, st, fac, r, roof=raf(pitch=16 + 5 * r.random(), ov=.5), seed=100 + i, chimneys=[(.2 + .6 * r.random(), .5, dict(h=1.0 + .5 * r.random()))], downs=[(vis[0], .2)] if vis else [])
    e, f_, l, m, b, c_, i_, j_ = (np.array(O[k]) for k in 'efmlbcij'[:3] + 'mbcij') if False else (np.array(O['e']), np.array(O['f']), np.array(O['l']), np.array(O['m']), np.array(O['b']), np.array(O['c']), np.array(O['i']), np.array(O['j']))
    # north street, gently turning left
    simple(0, [(-13.8, 22.0), (-5.0, 21.9), (-6.6, 30.8), (-14.6, 30.6)], 8.8, 2, [1, 0]); simple(1, [(-.4, 22.1), (8.6, 22.0), (7.6, 31.0), (-1.9, 31.2)], 10.4, 2, [3, 0]); simple(2, [(-9.0, 34.0), (1.2, 34.4), (1.0, 42.5), (-9.4, 42.0)], 9.6, 2, [0, 1, 3])
    # south street
    simple(3, [(7.3, -22.0), (16.2, -22.3), (16.0, -30.5), (7.9, -30.4)][::-1], 8.6, 2, [0, 1, 2, 3]); simple(4, [(1.6, -22.2), (1.1, -31.0), (-7.4, -30.6), (-7.0, -22.2)][::-1], 9.4, 2, [0, 1, 2, 3])
    # west side beyond the trattoria and alley
    simple(5, [(-33.0, 3.6), (-23.2, 3.4), (-23.0, 12.6), (-32.6, 13.0)], 8.2, 2, [0, 1]); simple(6, [(-26.0, 14.0), (-18.6, 18.2), (-22.6, 25.8), (-30.2, 21.4)], 9.2, 2, [0, 1])
    # east side
    simple(7, [(23.2, 2.9), (32.4, 3.4), (32.0, 11.8), (23.2, 11.2)], 9.0, 2, [0, 3]); simple(8, [(23.4, -.2), (23.6, -9.0), (32.2, -9.2), (32.4, .0)], 8.4, 2, [0, 3]); simple(9, [(20.0, -11.6), (28.6, -12.6), (28.0, -20.6), (18.6, -20.0)][::-1], 9.0, 2, [0, 1, 2, 3])
    simple(10, [(-31.6, -2.2), (-23.4, -1.6), (-23.0, -11.0), (-31.2, -11.4)][::-1], 5.6, 2, [1, 2])

# ------------------------------------------------------------------ paving
STREETS = {'N': ((-2.6, 12.4), (-3.2, 33.6), 2.2, 2.2), 'S': ((3.9, -12.4), (4.6, -33.5), 2.7, 2.7), 'W': ((-13.0, 2.3), (-24.5, 1.75), 1.35, 1.35), 'E': ((13.0, 1.3), (24.5, 1.6), 1.2, 1.2)}

def paving(sk, seed=21):
    rng = np.random.default_rng(seed); g = Geo(); poly = np.array(PIAZZA); inner = GR.offset_poly(poly, 1.15); band_out = GR.offset_poly(poly, 1.0); rr = .36
    # fountain curb + ring bands
    rings = [(3.25, .42), (7.2, .34)]
    for r, w in rings:
        a = np.linspace(0, TAU, int(TAU * r / .12), endpoint=False); path = np.c_[FC[0] + np.cos(a) * r, FC[1] + np.sin(a) * r]; cells = GR.strip_cells(path, w, rng, .55, .95, closed=True); cells = cells[GR.in_poly(cells.mean(1), inner)]; g.merge(GR.stones(cells, rng, [hexc('#cfc0a2'), hexc('#c4b496'), hexc('#d8caad'), hexc('#b9aa8e')], 'STONE', .006, .06, .004, .10, .005, .05))
    spokes = []
    for k in range(8):
        an = math.radians(22.5 + 45 * k); d = np.array([math.cos(an), math.sin(an)]); p0, p1 = FC + d * 3.5, FC + d * 14; pts = np.linspace(p0, p1, 60); pts = pts[GR.in_poly(pts, inner)]; pts = pts[(np.abs(np.linalg.norm(pts - FC, axis=1) - 7.2) > .20)]
        for lo, hi in ((3.5, 7.02), (7.38, 14)):
            q = pts[(np.linalg.norm(pts - FC, axis=1) > lo - .1) & (np.linalg.norm(pts - FC, axis=1) < hi + .1)]
            if len(q) > 3: spokes.append((q[0], q[-1])); g.merge(GR.stones(GR.strip_cells(np.array([q[0], q[-1]]), .30, rng, .5, .9)[:, ::-1] if False else GR.strip_cells(np.array([q[0], q[-1]]), .30, rng, .5, .9), rng, [hexc('#cfc0a2'), hexc('#c4b496'), hexc('#b9aa8e')], 'STONE', .006, .06, .004, .10, .005, .05))
    moss = lambda q: np.clip(fbm(np.c_[q * .5, np.zeros(len(q))], 3, 31) * 1.6 + .05, 0, 1) * .55
    # setts, concentric courses (also under the fountain, so that no soil shows between its steps and the curb)
    for r0, r1 in ((1.2, 3.03), (3.47, 7.02), (7.38, 18.5)):
        cells = GR.ring_cells(FC, r0, r1, rng); c = cells.mean(1); k = GR.in_poly(c, inner)
        for a, b in spokes: k &= GR.seg_dist(c, a, b) > .235
        g.merge(GR.stones(cells[k], rng, GR.BASALT, moss=moss))
    # pavement slabs along the facades (skip street mouths)
    mouths = [('b', 'c'), ('e', 'f'), ('i', 'j'), ('l', 'm')]; keys = 'abcdefghijklmn'
    for k in range(len(keys)):
        a, b = keys[k], keys[(k + 1) % len(keys)]; A0, B0, A1, B1 = poly[k], poly[(k + 1) % len(keys)], inner[k], inner[(k + 1) % len(keys)]
        if (a, b) in mouths:
            cells = GR.course_cells((A0 + B0) / 2, (A1 + B1) / 2, np.linalg.norm(B0 - A0) / 2, np.linalg.norm(B0 - A0) / 2, rng); g.merge(GR.stones(cells, rng, GR.BASALT, moss=moss)); continue
        L = np.linalg.norm(B0 - A0); n = max(2, int(L / .85)); t = np.r_[0, np.sort(np.linspace(0, 1, n + 1)[1:-1] + rng.uniform(-.2, .2, n - 1) / n), 1]; wid = (0, .48, .98) if L > 2 else (0, 1)
        for u0, u1 in zip(wid[:-1], wid[1:]):
            tt = np.r_[0, np.clip(t[1:-1] + rng.uniform(-.35, .35) / n, .03, .97), 1]; P = lambda s, u: (A0 + (B0 - A0) * s[:, None]) * (1 - u) + (A1 + (B1 - A1) * s[:, None]) * u; Q = np.stack([P(tt[:-1], u0), P(tt[:-1], u1), P(tt[1:], u1), P(tt[1:], u0)], 1)
            ar = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); Q = np.where((ar > 0)[:, None, None], Q, Q[:, ::-1]); g.merge(GR.stones(Q, rng, GR.SLAB, 'STONEFINE', .007, .07, .004, .06, .004, .07, z=.018, moss=moss))
    # streets
    for k, (a, b, wl, wr) in STREETS.items():
        a, b = np.array(a), np.array(b); a = a + (b - a) / np.linalg.norm(b - a) * .9; w = wl + wr
        for lo, hi in ((-wl - .35, -.17), (.17, wr + .35)):
            mid = (lo + hi) / 2; x = unit(b - a); n = np.array([-x[1], x[0]]); cells = GR.course_cells(a + n * mid, b + n * mid, (hi - lo) / 2, (hi - lo) / 2, rng, bow=.10 * (1 if lo < 0 else -1) * 0); g.merge(GR.stones(cells, rng, GR.BASALT, moss=moss))
        g.merge(GR.stones(GR.strip_cells(np.linspace(a, b, 50), .30, rng, .5, .9), rng, [hexc('#a79c88'), hexc('#b5a993'), hexc('#978c7a')], 'STONE', .006, .06, .003, .10, .004, .06, z=-.018))
    inside = lambda q: GR.in_poly(q, GR.offset_poly(poly, -.25)) | np.any([GR.seg_dist(q, *[np.array(v) for v in (s[0], s[1])]) < s[2] + .6 for s in STREETS.values()], 0)
    def soil(P): n = fbm(P * [.5, .5, 0] + 2, 3, 41)[:, None]; gr = np.clip(n * 1.8 + .1, 0, 1); c = np.array([.30, .255, .20]) * (1 - gr * .5) + np.array([.27, .29, .15]) * gr * .5; return np.c_[c, np.full(len(P), .5)]
    g.merge(GR.base_sheet((-26, -35, 26, 35), .45, inside, -.030, 'SOIL', soil)); sk.g.merge(g)
