# -*- coding: utf-8 -*-
"""Portion P7 of Corralejo (10/12/2026): the residential streets west of the avenida, from the roundabout corner
(C. Anzuelo, C. Juan Sebastian Elcano, C. Palangre, C. Geraneo). The house group (house, passage, ochre corner
building, courtyard and bench opposite) is the 6/12 draft (olw/geranio_p7.py) turned onto its street; streets, walls,
the small square and the houses around are new. No house numbers.
Authored flat in the new layout; sidewalks flush with the street as in P6, granite kerbs between."""
import math
import numpy as np
from .core import *
from . import town as TN, sposta as SP, props_canarie as PC, plants_canarie as PLC, geranio_p7 as GP7, carmen_p6 as CP6
from .props_util import rng_, rbox
from .lungomare import h_analytic, col_box, add_plant, put_prop
from .nord_p8 import casa, stile, win, porta, lati, WH, CREAM, SAND, GREEN, GREEN_D, BROWN

DRAFT = (90.0, -24.85, 52.2)            # the draft turned by +90 deg about z, then shifted: its street becomes C. Geraneo
ASF = [(-47.0, -22.8, 4.9, 8.5),        # C. Anzuelo
       (-47.0, -42.7, 8.5, 34.8),       # C. Geraneo
       (-27.4, -23.8, 8.5, 34.8),       # C. J. S. Elcano
       (-42.7, -27.4, 31.2, 34.8)]      # C. Palangre
SIDE = [(-42.7, -27.4, 8.5, 10.3), (-23.8, -22.8, 8.5, 10.3), (-42.7, -40.85, 10.3, 31.2), (-29.0, -27.4, 10.3, 31.2),
        (-23.8, -22.2, 10.3, 34.8), (-22.2, -21.6, 10.3, 17.5), (-40.85, -29.0, 29.6, 31.2), (-48.6, -47.0, 4.9, 34.8),
        (-48.6, -22.2, 34.8, 36.4),
        (-53.5, -48.6, 10.3, 34.8),     # courtyard opposite the house (the draft's bench, wall and palm)
        (-52.5, -46.6, 34.8, 58.0),     # small square with palms north of C. Palangre
        (-40.85, -32.95, 20.0, 22.6), (-33.25, -29.13, 10.3, 16.2), (-30.95, -29.13, 23.4, 29.55)]   # passage and back yards
GREY_PAL = [hexc(c) for c in ('#bdb8ae', '#b3aea4', '#c5c0b6', '#aaa59b', '#c1bcb2')]


def _inside(rects, x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); m = np.zeros(np.broadcast(x, y).shape, bool)
    for x0, x1, y0, y1 in rects: m |= (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    return m


def _house_group(hfn):
    """The draft around the house without its street surfaces, its far buildings and the house plaque, turned onto C. Geraneo."""
    saved = {n: f for n, f in vars(GP7).items() if n.startswith('_plaque')}
    for n in saved: setattr(GP7, n, lambda *a, **k: Geo())
    try: d = GP7.build(hfn)
    finally:
        for n, f in saved.items(): setattr(GP7, n, f)
    yaw, dx, dy = DRAFT; SP.transform(d, T(dx, dy, 0.0) @ Rz(math.radians(yaw)))
    d, _ = SP.split(d, lambda x, y: (x >= -53.5) & (x <= -28.9) & (y >= 10.3) & (y <= 31.0), small=12.0)
    g2 = Geo()
    for V, F, UV, M, Tt in zip(*d.g.arrays_blocks()):
        e = V.max(0) - V.min(0)
        if V[:, 2].max() < .30 and e[2] < .25 and max(e[0], e[1]) > 1.5: continue      # street, sidewalks, kerbs, zebra: made new below
        if max(e[0], e[1]) > 12 and min(e[0], e[1]) < .6 and V[:, 2].max() < .8: continue   # the long low back wall: made new below
        SP._append(g2, V, F, UV, M, Tt)
    d.g = g2
    d.col = [dict(c, name='hull_stone_p7_casa' if c['name'].startswith('hull_stone_p7_casa') else c['name'])
             for c in d.col if not c['name'].startswith('col_') and 'muretto_sud' not in c['name']]
    d.spots = {}
    return d


def build(hfn=None, seed=77):
    """Returns the Sink for P7 in local Corralejo coordinates (new layout)."""
    from . import props as PR
    hfn = hfn or h_analytic; rng = rng_(seed)
    sk = _house_group(hfn); g = sk.g; sk.spots = {}
    kerb_c = hexc('#cbc2ba', .18); wall_c = hexc('#f2efe8', .04); cop_c = hexc('#d8d2c8', .14)

    # ------------------------------------------------ 1. STREETS: ASPHALT, FLUSH GREY SIDEWALKS, GRANITE KERBS, ZEBRA, BOLLARDS
    xs0, xs1, ys0, ys1 = -53.6, -21.5, 4.8, 58.1
    g.merge(CP6._asphalt_strip(xs0, xs1, ys0, ys1, step=.48, z=.018, mask_fn=lambda x, y: _inside(ASF, x, y)))
    g.merge(CP6._bevel_tiles(xs0, xs1, ys0, ys1, sx=.60, sy=.40, rng=rng, pal=GREY_PAL, z_fn=lambda x, y: np.zeros_like(x, float),
                             mat='SLABS', keep_fn=lambda x, y: _inside(SIDE, x, y) & ~_inside(ASF, x, y), mortar_hex='#8e8a84'))
    for x0, x1, y0, y1 in ASF + SIDE:
        col_box(sk, f'col_stone_p7_strada_{int(abs(x0))}_{int(y0)}', ((x0 + x1) / 2, (y0 + y1) / 2, -.12), (x1 - x0, y1 - y0, .24))
    for ax, c, a0, a1 in (('y', 8.5, -42.7, -27.4), ('y', 8.5, -23.8, -22.8), ('x', -47.0, 4.9, 34.8), ('x', -42.7, 8.5, 31.2),
                          ('y', 34.8, -47.0, -23.8), ('x', -27.4, 8.5, 31.2), ('x', -23.8, 8.5, 34.8), ('y', 31.2, -42.7, -27.4)):
        n = max(2, int((a1 - a0) / 2.2))
        if ax == 'x': g.merge(rbox(.16, a1 - a0, .042, .008, 'STONE', kerb_c, (c, (a0 + a1) / 2, .018), sub=(1, n, 1)))
        else: g.merge(rbox(a1 - a0, .16, .042, .008, 'STONE', kerb_c, ((a0 + a1) / 2, c, .018), sub=(n, 1, 1)))
    for sx in np.linspace(-46.5, -43.2, 6):                            # zebra across C. Geraneo at the Palangre corner
        g.merge(rbox(.40, 1.5, .006, .002, 'STONE', hexc('#eceae2', .2), (sx, 28.9, .022)))
    for k, by in enumerate((5.4, 6.3, 7.2, 8.1)):                       # cars stop where C. Anzuelo meets the roundabout square
        g.merge(PC.bollard_black(seed=720 + k, h=.82), T(-23.1, by, .016))
        col_box(sk, f'hull_metal_p7_paletto_nocam_{k}', (-23.1, by, .42), (.18, .18, .86))

    # ------------------------------------------------ 2. WALLS: DUNE EDGE ALONG C. ANZUELO, BACKYARD, COURTYARD AND SQUARE
    def muro(name, p0, p1, h, t=.28):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1]); c = (p0 + p1) / 2
        g.merge(rbox(L_, t, h, .014, 'WHITEWASH', wall_c, (0, 0, h / 2 - .04), sub=(max(1, int(L_ / 1.8)), 1, 1)), T(c[0], c[1], 0) @ Rz(a))
        g.merge(rbox(L_ + .06, t + .06, .07, .010, 'STONE', cop_c, (0, 0, h - .01), sub=(max(1, int(L_ / 1.8)), 1, 1)), T(c[0], c[1], 0) @ Rz(a))
        col_box(sk, f'hull_stone_p7_muro_{name}', (c[0], c[1], h / 2), (L_ + .1, t + .12, h + .1), a)
    muro('dune', (-48.6, 4.55), (-22.8, 4.55), .62)
    muro('jse', (-29.13, 10.3), (-29.13, 30.2), .66)
    muro('cortile_s', (-33.25, 10.25), (-29.13, 10.25), .66)
    muro('cortile_n', (-30.9, 29.55), (-29.13, 29.55), .66)
    muro('corte_w', (-53.6, 10.2), (-53.6, 34.8), .92)
    muro('corte_s', (-53.6, 10.2), (-48.6, 10.2), .92)
    muro('piazza_w', (-52.6, 34.8), (-52.6, 58.1), .92)
    muro('piazza_n', (-52.6, 58.1), (-46.6, 58.1), .92)

    # ------------------------------------------------ 3. HOUSES NORTH OF C. PALANGRE (fronts on the street and on the square)
    P_ = [(-46.6, 36.6), (-34.0, 36.6), (-34.0, 46.0), (-46.6, 46.0)]; S = lati(P_)
    fac = {0: [porta(3.0, PC.BLUE_D), porta(9.6, PC.BLUE_D), dict(t='bal', x=6.3, z=3.36, w=1.08, h=2.2)] + win(S[0], (1.25,), every=3.0)
              + win(S[0], (4.38, 7.42), box=True, skip=((2, 0),)),
           1: [], 2: win(S[2], (7.42,), every=3.0), 3: win(S[3], (1.25, 4.38, 7.42), every=3.0)}
    casa(sk, rng, 'palangre_a', P_, 3, stile(WH, PC.BLUE, PC.BLUE_D, rollo=True), fac, 71, tag='p7')
    P_ = [(-46.6, 58.0), (-46.6, 46.2), (-34.0, 46.2), (-34.0, 58.0)]; S = lati(P_)
    fac = {0: [porta(2.4, BROWN)] + win(S[0], (1.25,), every=3.0, skip=((0, 0),)) + win(S[0], (4.30,), box=True), 1: [], 2: [],
           3: win(S[3], (1.25, 4.30), every=3.0)}
    casa(sk, rng, 'palangre_b', P_, 2, stile(CREAM, BROWN, BROWN, render=True), fac, 72, tag='p7')

    # ------------------------------------------------ 4. LAMPS, SQUARE PALMS & BENCHES
    for k, (lx, ly) in enumerate(((-35.0, 9.6), (-23.3, 9.6), (-28.2, 15.0), (-28.2, 24.5), (-36.0, 35.6), (-29.0, 35.6), (-49.6, 40.0), (-49.6, 54.0))):
        put_prop(sk, GP7._classic_street_lamp(seed=730 + k, h=4.15, power=.95), T(lx, ly, .004), 'lamp')
        col_box(sk, f'hull_iron_p7_lampione_nocam_a{k}', (lx, ly, 2.0), (.32, .32, 4.0))
    for k, (px_, py_, ph_) in enumerate(((-50.6, 43.6, 6.9), (-50.6, 50.4, 7.3), (-50.6, 56.2, 6.5))):
        g.merge(PC.palm_planter(r=.92, h=.40, seed=740 + k), T(px_, py_, .002))
        add_plant(sk, PLC.canarian_palm(seed=740 + k, h=ph_, lean=.06, crown_scale=1.0), T(px_, py_, .32))
        col_box(sk, f'hull_stone_p7_palma_q{k}', (px_, py_, 1.2), (1.75, 1.75, 2.4))
    for k, by_ in enumerate((39.4, 47.0, 53.3)):
        g.merge(PC.seafront_bench(seed=745 + k), T(-51.9, by_, .003) @ Rz(math.radians(-90.0)))
        col_box(sk, f'hull_wood_p7_panchina_q{k}', (-51.9, by_, .45), (1.68, .64, .90), math.radians(-90.0))

    sk.spots['p7_casa'] = np.array([-44.8, 15.2, 0.0]); sk.spots['p7_anzuelo'] = np.array([-24.5, 6.7, 0.0])
    return sk
