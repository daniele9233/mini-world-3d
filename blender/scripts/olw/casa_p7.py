# -*- coding: utf-8 -*-
"""Portion P7 of Corralejo, redone on 11/12/2026 from Daniele's map and the Street View photos (riferimenti/luoghi/corralejo/
vie_casa/): the loop C. Anzuelo (from the roundabout) - C. J. S. Elcano - C. Palangre - C. Geraneo; the dirt parking with cars
in front of the house, west of C. Geraneo, on a platform with a retaining wall over the coast; the building site on C. Palangre
(olw/cantiere_p7.py); the house's alley made longer and closed by more buildings. The house group (house, curved wall, yellow
corner building) is the 6/12 draft (olw/geranio_p7.py) turned onto C. Geraneo. No house numbers.
Authored flat in the new layout (the town plateau is at z = -0.05); sidewalks flush with the street, granite kerbs between."""
import math
import numpy as np
from .core import *
from . import sposta as SP, props_canarie as PC, plants_canarie as PLC, geranio_p7 as GP7, carmen_p6 as CP6, tapas_p5 as TP5
from . import roma_vehicles as RV, cantiere_p7 as CN, anzuelo_p7 as AN, parco_p7 as PK
from .props_util import rng_, rbox, rod, revolve, light
from .lungomare import h_analytic, col_box, add_plant, put_prop
from .nord_p8 import casa, stile, win, porta, bottega, lati, WH, SAND, BROWN

DRAFT = (90.0, -29.0, 52.95)            # the draft turned by +90 deg about z, then shifted: its street becomes C. Geraneo
XW = -59.86                             # inner face of the parapet over the coast: the platform's west edge
ASF = [(XW, -22.8, 4.95, 9.35),         # C. Anzuelo (P6 carries it on to the roundabout)
       (-50.5, -46.5, 9.35, 31.65),     # C. Geraneo
       (-24.9, -21.3, 9.35, 35.25),     # C. J. S. Elcano
       (XW, -24.9, 31.65, 35.25),       # C. Palangre
       (-58.4, -55.4, 9.35, 10.95)]     # the parking's driveway across the sidewalk
SIDE = [(XW, -40.6, 3.95, 4.95),        # C. Anzuelo south, in front of the little park (12/12, photos 37-40): beige squares
        (-40.6, -22.8, 4.69, 4.95),     # C. Anzuelo south, in front of La Mamma, Komodo and the pizzeria
        (XW, -50.5, 9.35, 10.95),       # C. Anzuelo north, along the parking wall (the driveway cuts it)
        (-46.5, -24.9, 9.35, 10.75), (-46.5, -45.0, 10.75, 30.35), (-26.3, -24.9, 10.75, 30.35), (-46.5, -24.9, 30.35, 31.65),
        (-21.3, -20.16, 9.35, 35.25),   # C. J. S. Elcano east, behind the avenida buildings
        (XW, -50.5, 30.35, 31.65),      # C. Palangre south, along the parking wall
        (XW, -34.4, 35.25, 36.75), (-34.4, -20.16, 35.25, 36.4), (-22.2, -20.16, 36.4, 38.35),   # C. Palangre north, behind w3
        (-52.5, -46.6, 46.2, 58.0)]     # the palm garden north of the building site
KERB = [('y', 4.95, XW, -22.8), ('y', 9.35, XW, -58.4), ('y', 9.35, -55.4, -50.5), ('y', 9.35, -46.5, -24.9),
        ('x', -50.5, 9.35, 31.65), ('x', -46.5, 9.35, 31.65), ('x', -24.9, 9.35, 31.65), ('x', -21.3, 9.35, 35.25),
        ('y', 31.65, XW, -50.5), ('y', 31.65, -46.5, -24.9), ('y', 35.25, XW, -21.3)]
PARK = (XW, -50.5, 10.95, 30.35)        # dirt parking; the fence at x = -51.5, the bollards on its street edge
X_FENCE = -51.5
VIETTA = (-45.0, -29.4, 20.35, 23.3)    # the house's alley, from C. Geraneo to the building that closes it
CORTILE = (-37.1, -32.1, 15.6, 20.35)   # the parking court off the alley (blue line of Daniele's map, 11/12 evening)
CASA = (-31.9, -26.3)                   # x of their own building, at the end of the alley on the right (yellow line)
PORTONE_PRIMO, PORTONE_CASA = -39.6, -30.6   # x of the two doors up three steps (green and yellow lines)
GRADINI_Z = .51                         # their threshold: three steps of 0.17 m
GREY_PAL = [hexc(c) for c in ('#bdb8ae', '#b3aea4', '#c5c0b6', '#aaa59b', '#c1bcb2')]
BEIGE_PAL = [hexc(c) for c in ('#d9cbb0', '#d2c3a6', '#ddd0b6', '#cdbd9f', '#d6c8ac')]
WALL_C = hexc('#f2efe8', .04); COP_C = hexc('#d8d2c8', .14); LAVA_C = hexc('#55504b', .20); TERRA_C = hexc('#c8693a', .12)
CARS = [('#e9e9e5', 'suv'), ('#babdc0', 'hatch'), ('#2a2d31', 'sedan'), ('#8e2b26', 'hatch'), ('#d8d6d0', 'suv'),
        ('#3b4d63', 'hatch'), ('#5d6166', 'suv'), ('#f0efea', 'hatch'), ('#1c3b2c', 'sedan'), ('#a7a39a', 'suv')]


def _inside(rects, x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); m = np.zeros(np.broadcast(x, y).shape, bool)
    for x0, x1, y0, y1 in rects: m |= (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    return m


def _house_group(hfn):
    """The draft around the house without its street surfaces and its far buildings, turned onto C. Geraneo."""
    d = GP7.build(hfn)
    yaw, dx, dy = DRAFT; SP.transform(d, T(dx, dy, 0.0) @ Rz(math.radians(yaw)))
    d, _ = SP.split(d, lambda x, y: (x >= -46.6) & (x <= -35.6) & (y >= 10.9) & (y <= 31.0), small=12.0)
    g2 = Geo()
    for V, F, UV, M, Tt in zip(*d.g.arrays_blocks()):
        e = V.max(0) - V.min(0)
        if V[:, 2].max() < .30 and e[2] < .25 and max(e[0], e[1]) > 1.5: continue      # street, sidewalks, kerbs, zebra: made new below
        if max(e[0], e[1]) > 12 and min(e[0], e[1]) < .6 and V[:, 2].max() < .8: continue   # the long low back wall: made new below
        SP._append(g2, V, F, UV, M, Tt)
    d.g = g2
    d.col = [dict(c, name='hull_stone_p7_primo' if c['name'].startswith('hull_stone_p7_casa') else c['name'])
             for c in d.col if not c['name'].startswith('col_') and 'muretto_sud' not in c['name']]
    d.spots = {}
    return d


def _sterrato(x0, x1, y0, y1, z=.012, step=.5):
    """Compacted earth and gravel of the parking, with darker wheel-worn patches."""
    xs = np.linspace(x0, x1, max(2, int(round((x1 - x0) / step)) + 1)); ys = np.linspace(y0, y1, max(2, int(round((y1 - y0) / step)) + 1))
    X, Y = np.meshgrid(xs, ys, indexing='ij'); P = np.stack([X, Y, np.full_like(X, z)], -1); q = P.reshape(-1, 3)
    n1 = fbm(np.c_[q[:, :2] * .32, np.full(len(q), 2.2)], 3, 91); n2 = fbm(np.c_[q[:, :2] * 1.7, np.full(len(q), 5.1)], 2, 92)
    c = np.array(hexc('#cdbd9f')[:3])[None] * (.86 + .14 * n1 + .06 * n2)[:, None]
    tn = np.c_[np.clip(c, 0, 1), np.full(len(q), .30)].reshape(X.shape + (4,))
    return grid(P, 'GRAVEL', tn, P[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))


def _footing(hfn, p0, p1, out, n=5):
    """Lowest terrain just outside a wall stretch, minus a buried footing (never above the plateau)."""
    t = np.linspace(0, 1, n)[:, None]; q = np.asarray(p0, float) + (np.asarray(p1, float) - np.asarray(p0, float)) * t + np.asarray(out, float) * .6
    return min(float(hfn(q).min()) - .35, -.30)


def _contenimento(g, sk, name, p0, p1, top, hfn, out, seg=2.0, lava=True):
    """Wall on a line: dark lava stone from its footing up to the platform (where the ground outside drops), whitewash above."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1])
    n = max(1, int(round(L_ / seg))); zb_all = []
    for k in range(n):
        q0, q1 = p0 + (p1 - p0) * k / n, p0 + (p1 - p0) * (k + 1) / n; zb = _footing(hfn, q0, q1, out); zb_all.append(zb); c = (q0 + q1) / 2
        g.merge(rbox(L_ / n + .002, .40, -zb, .012, 'LAVA' if lava else 'WHITEWASH', LAVA_C if lava else WALL_C, (0, 0, zb / 2),
                     sub=(3, 1, max(2, int(-zb / .4)))),
                T(c[0], c[1], 0) @ Rz(a))
    c = (p0 + p1) / 2; M = T(c[0], c[1], 0) @ Rz(a)
    g.merge(rbox(L_, .28, top + .04, .014, 'WHITEWASH', WALL_C, (0, 0, (top - .04) / 2), sub=(max(2, int(L_ / .9)), 1, max(3, int(top / .3)))), M)
    g.merge(rbox(L_ + .06, .34, .07, .010, 'STONE', COP_C, (0, 0, top - .01), sub=(max(1, int(L_ / 1.8)), 1, 1)), M)
    zb = min(zb_all); col_box(sk, f'hull_stone_p7_muro_{name}', (c[0], c[1], (zb + top) / 2), (L_ + .1, .42, top - zb), a)


def _muro_celosia(g, sk, x0, x1, y, hfn, rng):
    """C. Anzuelo's south wall (photo 12): white wall with a terracotta brick lattice on top and pilasters; its foot follows
    the ground falling to the coast at the west end."""
    _contenimento(g, sk, 'anzuelo', (x0, y), (x1, y), 1.70, hfn, (0, -1))
    zl0, zl1 = 1.70, 2.08
    g.merge(rbox(x1 - x0, .24, .06, .006, 'TERRACOTTA', TERRA_C, ((x0 + x1) / 2, y, zl0 + .03), sub=(int((x1 - x0) / 1.8), 1, 1)))
    g.merge(rbox(x1 - x0 + .04, .26, .06, .006, 'TERRACOTTA', TERRA_C, ((x0 + x1) / 2, y, zl1 - .03), sub=(int((x1 - x0) / 1.8), 1, 1)))
    for x in np.arange(x0 + .09, x1 - .05, .19):
        g.merge(box(.065, .22, zl1 - zl0 - .12, 'TERRACOTTA', jitter(rng, TERRA_C, .04, .01)), T(x, y, zl0 + .06 + (zl1 - zl0 - .12) / 2))
        g.merge(box(.19, .22, .045, 'TERRACOTTA', jitter(rng, TERRA_C, .04, .01)), T(x + .095, y, (zl0 + zl1) / 2))
    for x in np.arange(x0 + .2, x1, 3.6):                               # pilasters with a stone cap
        g.merge(rbox(.40, .40, zl1 + .06, .012, 'WHITEWASH', WALL_C, (x, y, (zl1 + .06) / 2), sub=(1, 1, 6)))
        g.merge(rbox(.48, .48, .07, .010, 'STONE', COP_C, (x, y, zl1 + .095)))
    col_box(sk, 'hull_stone_p7_muro_anzuelo_celosia', ((x0 + x1) / 2, y, zl1 / 2 + .6), (x1 - x0, .42, zl1 - 1.1))


def _muretto(g, sk, name, p0, p1, h, t=.28):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1]); c = (p0 + p1) / 2
    M = T(c[0], c[1], 0) @ Rz(a)
    g.merge(rbox(L_, t, h, .014, 'WHITEWASH', WALL_C, (0, 0, h / 2 - .04), sub=(max(2, int(L_ / .9)), 1, max(3, int(h / .3)))), M)
    g.merge(rbox(L_ + .06, t + .06, .07, .010, 'STONE', COP_C, (0, 0, h - .01), sub=(max(1, int(L_ / 1.8)), 1, 1)), M)
    col_box(sk, f'hull_stone_p7_muro_{name}', (c[0], c[1], h / 2), (L_ + .1, t + .12, h + .1), a)


def _rete(g, p0, p1, h=1.9, post_step=2.5, col_hex='#2d5438'):
    """Green chain-link fence: posts, three rails and a see-through mesh (as roma_juvenia's, photo 01)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); u = (p1 - p0) / L; ang = math.atan2(u[1], u[0])
    fc = hexc(col_hex, 0.16)
    for t in np.linspace(0, 1, max(2, int(round(L / post_step)) + 1)):
        q = p0 + (p1 - p0) * t; g.merge(rod([[q[0], q[1], q[2]], [q[0], q[1], q[2] + h]], 0.028, 'IRON', fc, 6))
    for rz in (0.14, h * 0.52, h - 0.04):
        g.merge(rod([[p0[0], p0[1], p0[2] + rz], [p1[0], p1[1], p1[2] + rz]], 0.018, 'IRON', fc, 6))
    mid = (p0 + p1) * 0.5
    g.merge(rbox(L, 0.014, h - 0.16, 0.002, 'GLASS', hexc('#586a5e', 0.16), (0, 0, 0)), T(mid[0], mid[1], mid[2] + h * 0.52) @ Rz(ang))


def _paletto_verde(seed=0, h=.86):
    """Green street bollard with two white reflective bands and a domed top (C. Geraneo along the parking, photo 01)."""
    rng = rng_(seed); g = Geo(); gc = jitter(rng, hexc('#1f6a3c', .16), .02, .006); wc = hexc('#eef0ec', .10); r = .085
    g.merge(revolve([(r + .012, -.02), (r + .012, .03), (r, .045), (r, h - .07), (r * .8, h - .02), (.002, h + .005)], 'PAINTMETAL', gc, 16))
    for zb in (h - .31, h - .18): g.merge(revolve([(r + .004, zb), (r + .004, zb + .075)], 'PAINTMETAL', wc, 16))
    return g


def _farol(seed=0, h=3.85, power=1.0):
    """Black post-top lantern with an inverted square-pyramid glass head and a flat square cap (C. Anzuelo, photo 12)."""
    rng = rng_(seed); g = Geo(); ic = jitter(rng, hexc('#222426', .24), .02, .005); sq = np.radians([45.0, 135.0, 225.0, 315.0]); k = math.sqrt(2)
    g.merge(revolve([(.13, -.02), (.13, .06), (.10, .10), (.075, .34), (.058, .42), (.05, h - .14), (.062, h - .08), (.062, h)], 'PAINTMETAL', ic, 12))
    g.merge(revolve([(.07 * k, h - .02), (.07 * k, h + .02)], 'PAINTMETAL', ic, angles=sq))
    g.merge(revolve([(.075 * k, h + .02), (.20 * k, h + .44)], 'LAMP', hexc('#ffe9c4', .92 * power), angles=sq))
    for a in sq:
        c_, s_ = math.cos(a), math.sin(a)
        g.merge(rod(np.array([[c_ * .075 * k, s_ * .075 * k, h + .02], [c_ * .20 * k, s_ * .20 * k, h + .44]]), .011, 'PAINTMETAL', ic, 5))
    g.merge(rbox(.46, .46, .06, .008, 'PAINTMETAL', ic, (0, 0, h + .47)))
    g.merge(revolve([(.17 * k, h + .50), (.002, h + .60)], 'PAINTMETAL', ic, angles=sq))
    return g, [light((0, 0, h + .22), 85.0 * power, (1.0, .80, .52), .14)]


def _lanterna_muro(g, sk, x, y, z, ny):
    """Small black wall lantern on a bracket (the alley), ny = +1/-1: the wall's outward normal along y."""
    ic = hexc('#232527', .22)
    g.merge(rod(np.array([[x, y, z + .18], [x, y + ny * .30, z + .18]]), .014, 'IRON', ic, 6))
    g.merge(rbox(.07, .03, .2, .006, 'IRON', ic, (x, y + ny * .015, z + .12)))
    g.merge(rbox(.20, .20, .05, .006, 'PAINTMETAL', ic, (x, y + ny * .30, z + .12)))
    g.merge(rbox(.16, .16, .22, .004, 'LAMP', hexc('#ffe9c4', .85), (x, y + ny * .30, z)))
    g.merge(revolve([(.13, z - .12), (.13, z - .10), (.002, z - .08)], 'PAINTMETAL', ic, 4), T(x, y + ny * .30, 0))
    sk.lights.append(light((x, y + ny * .30, z), 38.0, (1.0, .80, .52), .08))


def _divieto(g, sk, x, y, h=2.35):
    """No-entry sign facing west, where C. J. S. Elcano meets C. Anzuelo (photo 12)."""
    st = hexc('#9aa0a6', .14)
    g.merge(rod(np.array([[x, y, -.02], [x, y, h + .02]]), .03, 'PAINTMETAL', st, 10))
    for face, tint, dx in ((-1, hexc('#c8231c', .08), -.04), (1, st, .035)):
        g.merge(disc(.30, 'PAINTMETAL', tint, n=28), T(x + dx, y, h - .05) @ Ry(face * math.pi / 2))
    g.merge(rbox(.012, .42, .09, .003, 'PAINTMETAL', hexc('#f4f2ee', .05), (x - .05, y, h - .05)))
    col_box(sk, 'hull_iron_p7_segnale_nocam', (x, y, h / 2), (.16, .16, h + .3))


def _case_isolato(sk, rng):
    """The block between the house's alley and C. Palangre / C. J. S. Elcano (Daniele's map, 11/12 evening): their own building
    at the end of the alley on the right (door up three steps), the narrow corner building that closes the alley, the yellow
    building on its north side. La Menara and the beige arcade building on C. Anzuelo are in anzuelo_p7."""
    BLU, BLU_D = PC.BLUE, PC.BLUE_D; VERDE, VERDE_D = hexc('#2f6a4f', .12), hexc('#24513d', .10)
    W = lambda x, z, w=1.0, h=1.2, lit=.3, **k: dict(t='win', x=x, w=w, h=h, z=z, sw=.14, lit=lit, **k)
    # theirs (yellow line of the map): white with green woodwork; on the alley only its last 2.5 m show, door up three steps
    P_ = [(CASA[0], CORTILE[2]), (CASA[1], CORTILE[2]), (CASA[1], VIETTA[2]), (CASA[0], VIETTA[2])]; S = lati(P_)
    fac = {0: [],
           1: [W(1.3, 1.05, grate=True, lit=.26), W(3.45, 1.05, grate=True), dict(t='bal', x=S[1] / 2, z=3.36, w=1.06, h=2.2)]
              + win(S[1], (7.42,), every=2.2),
           2: [dict(t='door', x=CASA[1] - PORTONE_CASA, w=1.1, h=2.24, z=GRADINI_Z, sur='plaster', trim=VERDE_D),
               W(CASA[1] - PORTONE_CASA, 4.38, w=.9, lit=.42), W(CASA[1] - PORTONE_CASA, 7.42, w=.9)],
           3: [W(1.3, 1.05, grate=True), W(3.5, 1.05, grate=True, lit=.24)] + win(S[3], (4.38, 7.42), every=2.2)}
    casa(sk, rng, 'casa', P_, 3, stile(WH, VERDE, VERDE_D), fac, 84, tag='p7')
    # north: yellow, roller blinds on C. Palangre, small windows on the alley
    P_ = [(-35.0, 23.55), (-29.6, 23.55), (-29.6, 30.35), (-35.0, 30.35)]; S = lati(P_)
    fac = {0: [W(1.6, 1.3, w=.8, h=1.0, lit=.2, grate=True), W(4.0, 1.3, w=.8, h=1.0, lit=.26, grate=True)]
              + [dict(t='small', x=x, w=.62, h=.8, z=z, sw=.12, lit=.3) for x in (1.6, 4.0) for z in (4.6, 7.65)], 1: [], 3: [],
           2: [porta(1.0, BROWN), W(3.1, 1.05, w=1.1), W(4.6, 1.05, w=.9)] + win(S[2], (4.38, 7.42), every=2.2, box=True)}
    casa(sk, rng, 'palangre_gialla', P_, 3, stile(hexc('#e9cf78', .12), BROWN, BROWN, rollo=True), fac, 85, tag='p7')
    # east: the narrow white corner building that closes the alley (door and windows at its end), glass shops on both streets
    P_ = [(VIETTA[1], 20.55), (-26.3, 20.55), (-26.3, 30.35), (VIETTA[1], 30.35)]; S = lati(P_)
    yd = S[3] - (21.85 - 20.55)                          # side 3 runs south from y = 30.35: the door faces the alley's axis
    fac = {0: [],
           1: [W(1.5, 1.05, lit=.28), porta(3.95, BLU_D), bottega(S[1], 'p7_bottega_elcano', bays=3, w=4.4, x=7.35)] + win(S[1], (4.38, 7.42), every=2.4),
           2: [bottega(S[2], 'p7_bottega_palangre', bays=2, w=2.2, x=S[2] / 2)] + win(S[2], (4.38, 7.42), every=2.2),
           3: [porta(yd, BLU_D), dict(t='small', x=yd + .85, w=.6, h=.8, z=1.3, sw=.12, lit=.3), W(yd, 4.38, w=.9, lit=.4), W(yd, 7.42, w=.9)]}
    casa(sk, rng, 'angolo_elcano', P_, 3, stile(WH, BLU, BLU), fac, 86, tag='p7')


def _cortile(g, sk, rng):
    """The little parking court off the alley (blue line of the map): concrete tiles, a white line, wheel stops, two cars."""
    x0, x1, y0, y1 = -37.38, CASA[0] - .02, 15.42, VIETTA[2]
    pal = [hexc(c) for c in ('#b9b6af', '#b1aea7', '#c0bdb6', '#aca9a2')]
    g.merge(CP6._bevel_tiles(x0, x1, y0, y1, sx=.62, sy=.62, rng=rng, pal=pal, z_fn=lambda x, y: np.zeros_like(x, float), mat='SLABS',
                             mortar_hex='#7d7a75'))
    col_box(sk, 'col_stone_p7_cortile', ((x0 + x1) / 2, (y0 + y1) / 2, -.12), (x1 - x0, y1 - y0, .24))
    xm = (x0 + x1) / 2; white = hexc('#eceae2', .20)
    g.merge(rbox(.10, 4.1, .006, .002, 'STONE', white, (xm, (y0 + y1) / 2 + .2, .031)))
    for i, (cx, hx, kind) in enumerate(((xm - 1.25, '#c9c7c0', 'hatch'), (xm + 1.25, '#24415f', 'suv'))):
        g.merge(rbox(1.3, .16, .11, .010, 'STONE', hexc('#a9a59d', .2), (cx, y0 + .55, .055)))
        a = math.radians(-90.0 + rng.uniform(-2.5, 2.5)); cy = (y0 + y1) / 2 + .2 + rng.uniform(-.06, .06)
        g.merge(RV.roman_car(body_hex=hx, kind=kind, seed=880 + i), T(cx, cy, .016) @ Rz(a))
        col_box(sk, f'hull_metal_p7_auto_cortile_nocam_{i}', (cx, cy, .016 + .725), (4.15, 1.85, 1.45), a)


def build(hfn=None, seed=77):
    """Returns the Sink for P7 in local Corralejo coordinates (new layout)."""
    hfn = hfn or h_analytic; rng = rng_(seed)
    sk = _house_group(hfn); g = sk.g; sk.spots = {}
    kerb_c = hexc('#cbc2ba', .18); z0f = lambda x, y: np.zeros_like(x, float)

    # ------------------------------------------------ 1. STREETS, SIDEWALKS, KERBS, THE ALLEY
    g.merge(CP6._asphalt_strip(XW, -21.3, 4.95, 35.25, step=.48, z=.018, mask_fn=lambda x, y: _inside(ASF, x, y)))
    for k, (x0, x1, y0, y1) in enumerate(SIDE):
        pal_, sx_, st_ = (BEIGE_PAL, .40, 0.0) if k == 0 else (GREY_PAL, .60, .5)
        g.merge(CP6._bevel_tiles(x0, x1, y0, y1, sx=sx_, sy=.40, rng=rng, pal=pal_, z_fn=z0f, mat='SLABS',
                                 keep_fn=lambda x, y: ~_inside(ASF, x, y), mortar_hex='#8e8a84', stagger=st_))
    for ax, c, a0, a1 in KERB:
        n = max(2, int((a1 - a0) / 2.2))
        if ax == 'x': g.merge(rbox(.16, a1 - a0, .042, .008, 'STONE', kerb_c, (c, (a0 + a1) / 2, .018), sub=(1, n, 1)))
        else: g.merge(rbox(a1 - a0, .16, .042, .008, 'STONE', kerb_c, ((a0 + a1) / 2, c, .018), sub=(n, 1, 1)))
    g.merge(TP5._slabs_alley(*VIETTA, rng, sx=.80, sy=.40))
    for k, (x0, x1, y0, y1) in enumerate(ASF + SIDE + [PARK, VIETTA]):
        col_box(sk, f'col_stone_p7_strada_{k}', ((x0 + x1) / 2, (y0 + y1) / 2, -.12), (x1 - x0, y1 - y0, .24))

    # ------------------------------------------------ 2. WALLS: C. ANZUELO'S LATTICE WALL, THE PARAPET OVER THE COAST
    # 12/12 (photos 12, 37-40): the lattice wall closes the little park at the back; east of it La Mamma, Komodo, the pizzeria
    _muro_celosia(g, sk, -60.0, -41.3, -5.70, hfn, rng)
    _contenimento(g, sk, 'costa_w', (-60.0, -5.85), (-60.0, 37.03), .95, hfn, (-1, 0))
    _contenimento(g, sk, 'costa_n', (-60.0, 36.89), (-54.9, 36.89), .95, hfn, (0, 1))

    # ------------------------------------------------ 3. THE PARKING IN FRONT OF THE HOUSE: DIRT, WALLS, FENCE, BOLLARDS, CARS
    g.merge(_sterrato(*PARK))
    _muretto(g, sk, 'park_s_w', (XW, 11.09), (-58.4, 11.09), 1.2)
    _muretto(g, sk, 'park_s_e', (-55.4, 11.09), (X_FENCE, 11.09), 1.2)
    _muretto(g, sk, 'park_n', (XW, 30.21), (-50.5, 30.21), 1.2)
    for k, px in enumerate((-58.6, -55.2)):                               # gate pillars
        g.merge(rbox(.42, .42, 1.45, .014, 'WHITEWASH', WALL_C, (px, 11.09, .705), sub=(1, 1, 4)))
        g.merge(rbox(.5, .5, .08, .010, 'STONE', COP_C, (px, 11.09, 1.47)))
        col_box(sk, f'hull_stone_p7_park_pilastro_{k}', (px, 11.09, .75), (.46, .46, 1.5))
    _rete(g, (X_FENCE, 11.23, 0.0), (X_FENCE, 30.07, 0.0))
    col_box(sk, 'hull_metal_p7_park_rete_nocam', (X_FENCE, 20.65, .95), (.12, 18.84, 1.9))
    for k, by in enumerate(np.arange(11.7, 30.0, 1.66)):
        g.merge(_paletto_verde(seed=750 + k), T(-50.72, by, .012))
        col_box(sk, f'hull_metal_p7_paletto_nocam_g{k}', (-50.72, by, .44), (.2, .2, .9))
    spots = [(-53.85, y, 0.0) for y in (12.6, 15.2, 17.8, 20.4, 23.0, 25.6, 28.2)] + [(-58.75, 15.0, 90.0), (-58.75, 20.4, -90.0), (-58.75, 25.8, 90.0)]
    for i, ((cx, cy, yaw), (hx, kind)) in enumerate(zip(spots, CARS)):
        a = math.radians(yaw + rng.uniform(-3.0, 3.0)); cx += rng.uniform(-.1, .1); cy += rng.uniform(-.08, .08)
        g.merge(RV.roman_car(body_hex=hx, kind=kind, seed=760 + i), T(cx, cy, .016) @ Rz(a))
        col_box(sk, f'hull_metal_p7_auto_nocam_{i}', (cx, cy, .016 + .725), (4.15, 1.85, 1.45), a)

    # ------------------------------------------------ 4. THE BLOCK: FIVE BUILDINGS AROUND THE LONGER ALLEY
    _case_isolato(sk, rng)
    _cortile(g, sk, rng)
    _muretto(g, sk, 'vietta_n', (-36.65, 23.4), (-35.05, 23.4), 2.45, t=.3)   # closes the gap between the curved wall and the yellow building
    AN.scalini(g, sk, 'primo', PORTONE_PRIMO, 20.45 + .90, 1.70)              # the first building's door (green line)
    AN.scalini(g, sk, 'casa', PORTONE_CASA, VIETTA[2] + .02 + .90, 1.70)      # their door (yellow line)
    _lanterna_muro(g, sk, -29.72, VIETTA[2], 3.05, 1)
    _lanterna_muro(g, sk, -33.0, 23.55, 2.85, -1)
    AN.build(sk, rng_(83), farol=_farol)                                       # C. Anzuelo's shops from the photos
    PK.build(sk, rng_(85), hfn, farol=_farol)                                  # the little park with the palms and the playground

    # ------------------------------------------------ 5. THE BUILDING SITE ON C. PALANGRE, THE HOUSE NORTH OF IT, THE PALM GARDEN
    CN.build(sk, rng_(97))
    P_ = [(-46.6, 58.0), (-46.6, 46.2), (-34.0, 46.2), (-34.0, 58.0)]; S = lati(P_)
    fac = {0: [porta(2.4, BROWN)] + win(S[0], (1.25,), every=3.0, skip=((0, 0),)) + win(S[0], (4.30,), box=True), 1: [], 2: [],
           3: win(S[3], (1.25, 4.30), every=3.0)}
    casa(sk, rng, 'palangre_b', P_, 2, stile(hexc('#ecdcc0', .14), BROWN, BROWN, render=True), fac, 72, tag='p7')
    _muretto(g, sk, 'piazza_w', (-52.6, 46.2), (-52.6, 58.1), .92)
    _muretto(g, sk, 'piazza_n', (-52.6, 58.1), (-46.6, 58.1), .92)
    for k, (px_, py_, ph_) in enumerate(((-50.6, 50.4, 7.3), (-50.6, 56.2, 6.5))):
        g.merge(PC.palm_planter(r=.92, h=.40, seed=741 + k), T(px_, py_, .002))
        add_plant(sk, PLC.canarian_palm(seed=741 + k, h=ph_, lean=.06, crown_scale=1.0), T(px_, py_, .32))
        col_box(sk, f'hull_stone_p7_palma_q{k}', (px_, py_, 1.2), (1.75, 1.75, 2.4))
    for k, by_ in enumerate((47.0, 53.3)):
        g.merge(PC.seafront_bench(seed=746 + k), T(-51.9, by_, .003) @ Rz(math.radians(-90.0)))
        col_box(sk, f'hull_wood_p7_panchina_q{k}', (-51.9, by_, .45), (1.68, .64, .90), math.radians(-90.0))

    # ------------------------------------------------ 6. LAMPS AND SIGNS
    for k, (lx, ly) in enumerate(((-53.0, 9.62), (-41.5, 9.62), (-26.85, 9.62), (-25.2, 14.5), (-25.2, 26.0), (-21.05, 22.6))):
        put_prop(sk, _farol(seed=770 + k), T(lx, ly, .004), 'lamp')
        col_box(sk, f'hull_iron_p7_lampione_nocam_f{k}', (lx, ly, 2.0), (.3, .3, 4.0))
    for k, (lx, ly) in enumerate(((-57.0, 35.6), (-41.0, 35.6), (-29.0, 35.6), (-49.6, 54.0))):
        put_prop(sk, GP7._classic_street_lamp(seed=730 + k, h=4.15, power=.95), T(lx, ly, .004), 'lamp')
        col_box(sk, f'hull_iron_p7_lampione_nocam_a{k}', (lx, ly, 2.0), (.32, .32, 4.0))
    _divieto(g, sk, -23.2, 4.84)

    sk.spots['p7_casa'] = np.array([PORTONE_CASA, 21.9, 0.0]); sk.spots['p7_anzuelo'] = np.array([-24.5, 6.7, 0.0])
    return sk
