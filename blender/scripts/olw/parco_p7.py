# -*- coding: utf-8 -*-
"""The little park south of C. Anzuelo (11/12, Daniele's photos 12 and 37-40). Where the lattice wall stood on the sidewalk there
is a garden of black picon with Canarian palms, round trees, agaves, aloes, columnar cacti and shrubs inside a border of rough lava
and ochre rocks; at its east end a children's playground behind a rainbow picket fence (swings, a tower with a slide, two spring
riders, benches, a bin). The white wall with the terracotta lattice now closes the park at the back (casa_p7).
The town plateau ends at y = 3.95 and the ground behind it rises to half a metre, so garden and playground are raised beds over
the real ground (never below it); the playground is reached by three steps. Local Corralejo coordinates, like casa_p7."""
import math
import numpy as np
from .core import *
from . import props_canarie as PC, plants_canarie as PLC, plants_pots as PP, carmen_p6 as CP6, anzuelo_p7 as AN
from .props_util import rng_, rbox, rod, revolve, mulc
from .lungomare import h_analytic, col_box, add_plant, put_prop, rect_grid, tint_noise

X0, X1 = -59.86, -41.30          # from the parapet over the coast to the slope of La Mamma
Y_BACK, Y_FRONT = -5.55, 3.95    # face of the lattice wall at the back, back edge of the sidewalk (end of the town plateau)
X_GIOCHI = -47.65                # the rainbow fence between the garden (west) and the playground (east)
Z_P, Z_G = .58, .55              # top of the picon bed and floor of the playground: the ground under them reaches 0.50
GATE = (-45.35, -44.05)          # the playground's gate, over three steps from the sidewalk
LAVA_T = hexc('#3b3631', .28); OCHRE_T = hexc('#8c6a46', .22); PICON_T = hexc('#2b2724', .30)
RAINBOW = [hexc(c, .10) for c in ('#d8433b', '#ec8a2e', '#f1c63a', '#58a449', '#3a7cc8', '#8a55b5')]
RUBBER_PAL = [hexc(c) for c in ('#5d8a50', '#557f49', '#64915a', '#5a854d')]
SQ = np.radians([45.0, 135.0, 225.0, 315.0]); K2 = math.sqrt(2)
# the palms (x, y, height), the round trees (x, y, height, radius)
PALME = [(-58.1, 1.2, 8.6), (-56.0, -3.3, 7.4), (-53.7, .7, 9.2), (-51.3, -3.7, 6.9), (-49.6, 1.8, 7.9), (-55.0, -.8, 6.4)]
ALBERI = [(-58.6, -3.9, 4.6, 1.9), (-49.3, -2.2, 4.1, 1.6)]


def _bed_z(X, Y):
    """Top of the picon: a gently uneven bed with low mounds around the palm trunks."""
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    fade = np.clip((3.30 - Y) / .6, 0, 1)                                   # exactly Z_P along the rock border
    z = Z_P + fade * (.018 * np.sin(1.7 * X + .4) * np.cos(1.3 * Y - .2) + .012 * np.sin(3.1 * Y + 1.1 * X))
    for px, py, _ in PALME:
        z = z + .10 * np.exp(-((X - px) ** 2 + (Y - py) ** 2) / .55)
    return z


def _sostegno(g, p0, p1, t, top, hfn, out, mat='DRYSTONE', tint=LAVA_T, seg=2.0):
    """Retaining wall of lava stone along a line, from below the ground outside (on the side `out`) up to `top`."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1])
    n = max(1, int(round(L_ / seg)))
    for k in range(n):
        q0 = p0 + (p1 - p0) * k / n; q1 = p0 + (p1 - p0) * (k + 1) / n; c = (q0 + q1) / 2
        q = q0 + (q1 - q0) * np.linspace(0, 1, 5)[:, None] + np.asarray(out, float) * .6
        zb = min(float(np.min(hfn(q))) - .35, -.30)
        g.merge(rbox(L_ / n + .002, t, top - zb, .012, mat, tint, (0, 0, (top + zb) / 2),
                     sub=(max(2, int(L_ / n / .5)), 1, max(2, int((top - zb) / .35)))), T(c[0], c[1], 0) @ Rz(a))


def _sassi(g, sk, rng, x0, x1, y, seed):
    """The border of rough lava and ochre rocks between the sidewalk and the raised garden (two rows, photos 37-40)."""
    x = x0; k = 0
    while x < x1 - .2:
        r = rng.uniform(.24, .38); tint = OCHRE_T if rng.random() < .32 else LAVA_T
        g.merge(PC.rock_lo(seed + k, r, rng.uniform(.85, 1.05), jitter(rng, tint, .07, .01), 2),
                T(x + r * .7, y - .10 + rng.uniform(-.05, .05), -.06) @ Rz(rng.uniform(0, TAU)))
        x += r * 1.45; k += 1
    x = x0 + .15
    while x < x1 - .2:
        r = rng.uniform(.20, .30); tint = OCHRE_T if rng.random() < .25 else LAVA_T
        g.merge(PC.rock_lo(seed + 500 + k, r, rng.uniform(.80, 1.0), jitter(rng, tint, .07, .01), 1),
                T(x + r * .7, y - .30 + rng.uniform(-.06, .06), Z_P - .16) @ Rz(rng.uniform(0, TAU)))
        x += r * 1.6; k += 1
    n = max(1, int(round((x1 - x0) / 3.0)))
    for i in range(n):
        a0 = x0 + (x1 - x0) * i / n; a1 = x0 + (x1 - x0) * (i + 1) / n
        col_box(sk, f'hull_stone_p7_parco_sassi_{i}', ((a0 + a1) / 2, y - .05, .40), (a1 - a0, .55, .80))


def _cardon(seed, h=1.6):
    """Columnar cactus (cardon, Euphorbia canariensis): a clump of ribbed upright columns."""
    rng = rng_(seed); g = Geo(); c0 = hexc('#5b7444', .20)
    for i in range(int(rng.integers(6, 10))):
        a = rng.uniform(0, TAU); d = rng.uniform(.08, .30) if i else 0.0; hh = h * rng.uniform(.55, 1.0); r = rng.uniform(.075, .10)
        prof = [(r * .8, -.06), (r, .05), (r, hh - r * 1.2), (r * .75, hh - r * .4), (r * .3, hh - .01), (.002, hh)]
        g.merge(lathe(prof, 'PLASTER', jitter(rng, c0, .07, .01), n=20, flute=lambda A, R, Z: R * (1 - .17 * (.5 + .5 * np.cos(4 * A)))),
                T(math.cos(a) * d, math.sin(a) * d, 0) @ Rz(rng.uniform(0, TAU)))
    return g


def _giardino(g, sk, rng, hfn):
    """The raised garden of black picon (x X0..X_GIOCHI): palms, round trees, succulents, cacti and shrubs, a few loose rocks."""
    g.merge(rect_grid(X0, X_GIOCHI - .08, Y_BACK, Y_FRONT - .25, _bed_z, 'LAVA',
                      lambda P: tint_noise(PICON_T, P, amp=.10, scale=.6, seed=31, a=.30), step=.35))
    col_box(sk, 'col_stone_p7_parco_aiuola', ((X0 + X_GIOCHI) / 2, (Y_BACK + Y_FRONT - .25) / 2, Z_P - .30),
            (X_GIOCHI - X0, Y_FRONT - .25 - Y_BACK, .60))
    _sostegno(g, (X0, Y_FRONT - .33), (X_GIOCHI, Y_FRONT - .33), .22, Z_P - .015, hfn, (0, 1))     # behind the rocks
    _sassi(g, sk, rng, X0 + .10, X_GIOCHI - .05, Y_FRONT - .25, 600)
    for k, (px, py, ph) in enumerate(PALME):
        z = float(_bed_z(px, py)) - .05
        add_plant(sk, PLC.canarian_palm(seed=880 + k, h=ph, lean=.05 + .02 * (k % 3), crown_scale=1.0 + .05 * (k % 2)), T(px, py, z))
        col_box(sk, f'hull_stone_p7_palma_parco_{k}', (px, py, Z_P + 1.2), (.95, .95, 2.4))
    for k, (px, py, ph, pr) in enumerate(ALBERI):
        add_plant(sk, PLC.ficus_tree(seed=890 + k, h=ph, r=pr), T(px, py, Z_P - .03))
        col_box(sk, f'hull_wood_p7_parco_albero_{k}', (px, py, Z_P + 1.2), (.7, .7, 2.4))
    for k, (px, py, kind, r) in enumerate([(-59.0, 2.9, 'agave', .52), (-57.0, 2.6, 'aloe', .34), (-55.3, 3.0, 'agave', .46),
                                           (-52.6, 2.8, 'aloe', .36), (-51.0, 3.0, 'agave', .55), (-48.6, 2.9, 'aloe', .32),
                                           (-57.4, -1.2, 'agave', .60), (-52.4, -1.6, 'agave', .50), (-50.2, -.2, 'aloe', .38),
                                           (-54.6, -4.5, 'aloe', .34), (-48.5, -4.6, 'agave', .48)]):
        add_plant(sk, PP.agave_or_aloe(seed=900 + k, kind=kind, r=r), T(px, py, float(_bed_z(px, py)) - .01))
    for k, (px, py, h) in enumerate([(-56.2, 1.6, 1.7), (-50.9, 1.0, 1.35), (-53.0, -3.0, 1.9)]):
        g.merge(_cardon(920 + k, h), T(px, py, float(_bed_z(px, py)) - .02))
        col_box(sk, f'hull_stone_p7_parco_cardon_{k}', (px, py, Z_P + .7), (.7, .7, 1.4))
    for k, (px, py, r) in enumerate([(-59.0, -1.6, 1.0), (-53.6, 2.4, .85), (-48.7, -.9, .80)]):
        add_plant(sk, PLC.balancon_bush(seed=930 + k, r=r, h=.70), T(px, py, float(_bed_z(px, py)) - .02))
    for k, (px, py) in enumerate([(-58.0, 3.1), (-54.3, 3.2), (-49.8, 3.2), (-55.6, -5.0), (-51.6, -5.0)]):
        add_plant(sk, PLC.uvilla_clump(seed=940 + k, r=.48, h=.32), T(px, py, float(_bed_z(px, py)) - .01))
    for k, (px, py) in enumerate([(-57.1, -4.9), (-50.4, -4.9), (-53.2, -.1)]):
        add_plant(sk, PLC.aulaga_shrub(seed=950 + k, r=.58, h=.42), T(px, py, float(_bed_z(px, py)) - .01))
    for k, (px, py, r, tint) in enumerate([(-56.9, .3, .34, OCHRE_T), (-52.0, .2, .30, LAVA_T), (-58.9, -.2, .28, OCHRE_T),
                                           (-50.5, -3.0, .32, LAVA_T), (-55.4, 2.1, .26, OCHRE_T)]):
        g.merge(PC.rock_lo(960 + k, r, .75, jitter(rng, tint, .06, .01), 2), T(px, py, float(_bed_z(px, py)) - .08) @ Rz(rng.uniform(0, TAU)))


def _steccato(g, sk, p0, p1, z0, name, k0=0):
    """Rainbow picket fence with rounded tops (photos 37-40): pickets 8.5 cm on two white rails, posts every two metres."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1])
    c = (p0 + p1) / 2; M = T(c[0], c[1], z0) @ Rz(a); rail = hexc('#f3efe6', .08)
    for zr in (.22, .60):
        g.merge(rbox(L_, .035, .06, .008, 'WOODPAINT', rail, (0, -.034, zr), sub=(max(2, int(L_ / 1.2)), 1, 1)), M)
    for s in np.linspace(-L_ / 2 + .05, L_ / 2 - .05, max(2, int(round(L_ / 2.0)) + 1)):
        g.merge(rbox(.09, .09, .92, .010, 'WOODPAINT', rail, (s, -.07, .46), sub=(1, 1, 3)), M)
    n = max(1, int((L_ - .10) / .16))
    for i in range(n):
        x = -L_ / 2 + .05 + (i + .5) * (L_ - .10) / n; col = RAINBOW[(k0 + i) % len(RAINBOW)]
        g.merge(rbox(.085, .028, .78, .006, 'WOODPAINT', col, (x, 0, .39), sub=(1, 1, 2)), M)
        g.merge(rod(np.array([[x, -.014, .78], [x, .014, .78]]), .0425, 'WOODPAINT', col, 10), M)
    col_box(sk, f'hull_wood_p7_giochi_steccato_nocam_{name}', (c[0], c[1], z0 + .45), (L_ + .05, .16, .9), a)


def _altalena(g, sk, cx, cy):
    """A-frame swing set with two rubber seats on chains: beam along x, legs splayed along y."""
    z = Z_G; top = 2.25; w = 3.0; fr = hexc('#2f7d4a', .12); beam = hexc('#c8432f', .12)
    for sx in (-w / 2, w / 2):
        for sy in (-1, 1):
            g.merge(rod(np.array([[cx + sx, cy + sy * .85, z], [cx + sx, cy, z + top]]), .045, 'PAINTMETAL', fr, 10))
        g.merge(rod(np.array([[cx + sx, cy - .46, z + 1.05], [cx + sx, cy + .46, z + 1.05]]), .028, 'PAINTMETAL', fr, 8))
    g.merge(rod(np.array([[cx - w / 2 - .10, cy, z + top], [cx + w / 2 + .10, cy, z + top]]), .055, 'PAINTMETAL', beam, 12))
    for sx in (-.72, .72):
        for dx in (-.21, .21):
            g.merge(rod(np.array([[cx + sx + dx, cy, z + top - .05], [cx + sx + dx, cy, z + .50]]), .009, 'METAL', hexc('#a3a39e', .30), 5))
        g.merge(rbox(.48, .18, .035, .012, 'PAINTMETAL', hexc('#1d1f22', .30), (cx + sx, cy, z + .48)))
    col_box(sk, 'hull_metal_p7_giochi_altalena', (cx, cy, z + 1.15), (w + .3, 1.85, 2.3))


def _torre(g, sk, cx, cy):
    """Wooden play tower with a red pyramid roof, a ladder on the west and a yellow slide down to the north."""
    z = Z_G; ph = 1.0; wood = hexc('#b07c4c', .18); roof = hexc('#c8432f', .12); slide = hexc('#f1c63a', .10)
    for sx in (-.55, .55):
        for sy in (-.55, .55):
            g.merge(rbox(.10, .10, 2.30, .012, 'WOOD', wood, (cx + sx, cy + sy, z + 1.15), sub=(1, 1, 4)))
    g.merge(rbox(1.22, 1.22, .07, .010, 'WOOD', wood, (cx, cy, z + ph)))
    for (dx, dy, w_, d_), col in zip(((0, -.55, 1.0, .03), (.55, 0, .03, 1.0)), (RAINBOW[4], RAINBOW[1])):
        g.merge(rbox(w_, d_, .55, .010, 'WOODPAINT', col, (cx + dx, cy + dy, z + ph + .36)))
    g.merge(revolve([(.88 * K2, z + 2.28), (.002, z + 2.85)], 'WOODPAINT', roof, angles=SQ))
    g.merge(revolve([(.002, z + 2.27), (.88 * K2, z + 2.28)], 'WOODPAINT', mulc(roof, .8), angles=SQ))
    for sy in (-.24, .24):                                                     # the ladder on the west side
        g.merge(rod(np.array([[cx - 1.05, cy + sy, z], [cx - .60, cy + sy, z + ph + .05]]), .028, 'WOOD', wood, 8))
    for t in np.linspace(.18, .85, 4):
        x_ = cx - 1.05 + .45 * t; g.merge(rod(np.array([[x_, cy - .24, z + t * (ph + .05)], [x_, cy + .24, z + t * (ph + .05)]]), .018, 'METAL', hexc('#a3a39e', .3), 6))
    s = np.linspace(0, 1, 14); ys = cy + .60 + 1.95 * s; zs = z + ph - (ph - .32) * (3 * s * s - 2 * s ** 3) + .02    # the chute
    prof = np.array([(-.27, .20), (-.27, .03), (-.21, 0.0), (.21, 0.0), (.27, .03), (.27, .20)])
    P = np.stack([np.stack([np.full(len(prof), cx) + prof[:, 0], np.full(len(prof), y_), z_ + prof[:, 1]], 1) for y_, z_ in zip(ys, zs)])
    g.merge(grid(P, 'PAINTMETAL', slide)); g.merge(grid(P - [0, 0, .025], 'PAINTMETAL', mulc(slide, .85), flip=True))
    for sx in (-.20, .20):
        g.merge(rod(np.array([[cx + sx, ys[-1] - .05, z], [cx + sx, ys[-1] - .05, zs[-1] - .02]]), .025, 'PAINTMETAL', hexc('#3a3d40', .2), 6))
    col_box(sk, 'hull_wood_p7_giochi_torre', (cx, cy, z + 1.3), (1.3, 1.3, 2.6))
    col_box(sk, 'hull_metal_p7_giochi_scivolo', (cx, cy + 1.6, z + .55), (.7, 2.0, 1.1))


def _molla(g, sk, k, cx, cy, col, yaw):
    """Spring rider: a coil spring on a base plate, a rounded animal body with a head, handles and footrests."""
    z = Z_G; dk = hexc('#2c2f33', .25); gr = hexc('#a3a39e', .30); M = T(cx, cy, z) @ Rz(yaw); h = Geo()
    h.merge(rbox(.42, .42, .03, .006, 'PAINTMETAL', dk, (0, 0, .015)))
    t = np.linspace(0, 1, 70); ang = t * 6 * TAU
    h.merge(rod(np.c_[.085 * np.cos(ang), .085 * np.sin(ang), .04 + .34 * t], .012, 'PAINTMETAL', dk, 6))
    h.merge(sphere(.22, 'PAINTMETAL', col, sub=2, scale=(1.45, .62, .72), c=(0, 0, .60)))
    h.merge(sphere(.13, 'PAINTMETAL', col, sub=2, scale=(1.0, .8, 1.1), c=(.30, 0, .86)))
    h.merge(rbox(.24, .25, .05, .02, 'PAINTMETAL', dk, (-.06, 0, .76)))
    h.merge(rod(np.array([[.18, -.15, .82], [.18, .15, .82]]), .015, 'METAL', gr, 6))
    h.merge(rod(np.array([[.04, -.26, .46], [.04, .26, .46]]), .015, 'METAL', gr, 6))
    g.merge(h, M)
    col_box(sk, f'hull_metal_p7_giochi_molla_{k}', (cx, cy, z + .5), (.8, .45, 1.0), yaw)


def _giochi(g, sk, rng, hfn):
    """The playground (x X_GIOCHI..X1): rubber floor, lava kerbs, the rainbow fence, the gate with three steps, the games."""
    gate = lambda x, y: (np.asarray(x) > GATE[0] - .02) & (np.asarray(x) < GATE[1] + .02)
    flat = lambda x, y: np.full(np.shape(x), Z_G)
    g.merge(CP6._bevel_tiles(X_GIOCHI + .05, X1 - .17, Y_BACK + .05, 3.35, sx=.50, sy=.50, rng=rng, pal=RUBBER_PAL, z_fn=flat,
                             mat='SLABS', mortar_hex='#3d4a39', stagger=0.0))
    g.merge(CP6._bevel_tiles(X_GIOCHI + .05, X1 - .17, 3.35, 3.63, sx=.50, sy=.28, rng=rng, pal=RUBBER_PAL, z_fn=flat,
                             mat='SLABS', mortar_hex='#3d4a39', stagger=0.0, keep_fn=lambda x, y: ~gate(x, y)))
    col_box(sk, 'col_stone_p7_parco_giochi_pavimento', ((X_GIOCHI + X1) / 2, (Y_BACK + 3.63) / 2, Z_G - .30), (X1 - X_GIOCHI, 3.63 - Y_BACK, .60))
    # kerbs: the front on the sidewalk (open at the gate), the east side over La Mamma's slope, the sill under the garden fence
    for x0_, x1_ in ((X_GIOCHI, GATE[0]), (GATE[1], X1 - .16)):
        _sostegno(g, (x0_, 3.78), (x1_, 3.78), .30, Z_G + .06, hfn, (0, 1))
        col_box(sk, f'hull_stone_p7_giochi_cordolo_{int(x0_ < GATE[0])}', ((x0_ + x1_) / 2, 3.78, .30), (x1_ - x0_, .32, .62))
    _sostegno(g, (X1 - .08, Y_BACK), (X1 - .08, 3.93), .16, Z_G + .06, hfn, (1, 0))
    g.merge(rbox(.22, Y_FRONT - .30 - Y_BACK, .10, .010, 'DRYSTONE', LAVA_T, (X_GIOCHI - .03, (Y_BACK + Y_FRONT - .30) / 2, Z_G + .04),
                 sub=(1, 8, 1)))
    AN.scalini(g, sk, 'parco_giochi', (GATE[0] + GATE[1]) / 2, 4.25, GATE[1] - GATE[0] - .04, n=3, ny=-1, rise=Z_G / 3, run=.30)
    for gx in GATE:                                                            # gate posts
        g.merge(rbox(.12, .12, 1.10, .012, 'WOODPAINT', hexc('#f3efe6', .08), (gx, 3.78, Z_G + .06 + .55), sub=(1, 1, 3)))
        g.merge(sphere(.075, 'WOODPAINT', RAINBOW[2], sub=1, c=(gx, 3.78, Z_G + .06 + 1.14)))
    _steccato(g, sk, (X_GIOCHI + .03, Y_BACK + .20), (X_GIOCHI + .03, Y_FRONT - .30), Z_G + .09, 'ovest', 0)
    _steccato(g, sk, (X_GIOCHI + .03, 3.80), (GATE[0] - .08, 3.80), Z_G + .06, 'fronte_o', 2)
    _steccato(g, sk, (GATE[1] + .08, 3.80), (X1 - .10, 3.80), Z_G + .06, 'fronte_e', 4)
    _steccato(g, sk, (X1 - .10, 3.70), (X1 - .10, Y_BACK + .20), Z_G + .06, 'est', 1)
    _altalena(g, sk, -45.3, -3.45)
    _torre(g, sk, -42.75, -.65)
    for k, (cx, cy, col, yaw) in enumerate(((-46.55, .95, RAINBOW[2], 0.3), (-45.15, 1.95, RAINBOW[4], -.4))):
        _molla(g, sk, k, cx, cy, col, yaw)
    for k, by in enumerate((-3.40, 1.75)):                                    # two benches along the east fence, facing the games
        g.merge(PC.seafront_bench(seed=970 + k), T(-41.95, by, Z_G + .003) @ Rz(math.radians(90.0)))
        col_box(sk, f'hull_wood_p7_giochi_panchina_{k}', (-41.95, by, Z_G + .45), (1.68, .64, .90), math.radians(90.0))
    g.merge(PC.trash_bin(seed=975), T(-46.95, 3.05, Z_G + .003))
    col_box(sk, 'hull_metal_p7_giochi_cestino_nocam', (-46.95, 3.20, Z_G + .45), (.35, .35, .9))


def build(sk, rng, hfn=None, farol=None):
    """Adds the park south of C. Anzuelo to the P7 sink; farol(seed) -> (Geo, lights) draws the street's black lanterns."""
    hfn = hfn or h_analytic; g = sk.g
    _giardino(g, sk, rng, hfn)
    _giochi(g, sk, rng, hfn)
    if farol is not None:                                                      # the park's lanterns on the sidewalk (photo 12)
        for k, lx in enumerate((-57.3, -50.6)):
            put_prop(sk, farol(seed=985 + k), T(lx, 4.80, .004), 'lamp')
            col_box(sk, f'hull_iron_p7_lampione_nocam_p{k}', (lx, 4.80, 2.0), (.3, .3, 4.0))
