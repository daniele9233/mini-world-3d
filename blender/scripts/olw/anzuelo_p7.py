# -*- coding: utf-8 -*-
"""C. Anzuelo's shops, from Daniele's photos of 11/12/2026 evening (built into the P7 sink).
North side: La Menara (brown stone, a Moorish horseshoe arch in a cream alfiz, the red sign, the cream clock tower rising over
the arch) and the beige 70s building west of it, with an orange ground floor behind a lava-stone arcade on the sidewalk (sucre
pasteleria, Santa Ana) and angular grey-stone balconies. South side, on the slope that rises to the dunes (terrain +0.1..+0.45 m,
so the terraces sit at the slope's level, reached by steps): Grill La Mamma's terrace behind lava and white low walls with a
white railing, a white gate and banners on poles; Komodo under its white pergola with two clothes racks; at the avenida end the
orange pizzeria with white umbrellas and aloes in pots, and the Citrus pole sign. Real shop names drawn without copied logos
(signs_carmen atlas); palms and black lanterns on both sides; no people."""
import math
import numpy as np
from .core import *
from . import town as TN, props as PR, props_canarie as PC, plants_canarie as PLC, plants as PL, carmen_p6 as CP6
from . import signs_carmen as SC
from .props_util import rng_, rbox, rod, revolve, light
from .lungomare import h_analytic, col_box, add_plant, put_prop
from .nord_p8 import casa, stile, win, porta, lati, ROOF, WH, SAND, BROWN

LAVA_C = hexc('#55504b', .20); WALL_C = hexc('#f2efe8', .04); COP_C = hexc('#d8d2c8', .14); GREY_ST = hexc('#a7a59f', .16)
CREAM = hexc('#efe3c8', .10); CREAM_D = hexc('#dccdaa', .12); ORANGE = hexc('#d9894c', .12); STEP_C = hexc('#c9c4ba', .14)
RAIL_W = hexc('#f4f3ef', .06); TERRA = hexc('#a4613f', .14); GLAZE = hexc('#2f6650', .10); BLACK = hexc('#222426', .24)
TILE_PAL = [hexc(c) for c in ('#c9a98a', '#c2a081', '#d0b293', '#bb9878', '#c6a586')]
SQ = np.radians([45.0, 135.0, 225.0, 315.0]); K2 = math.sqrt(2)
Y_WALK = 4.69            # back of the south sidewalk of C. Anzuelo (its kerb is at y = 4.95)


def scalini(g, sk, name, x, y_start, w, n=3, ny=-1, rise=.17, run=.30, tint=STEP_C):
    """n stone steps across x (width w): the lowest starts at y_start, each next one rise higher and run further along ny.
    One block per tread, so every top is in the open for the bake; walkable colliders col_stone_p7_gradino_<name>_<i>."""
    for i in range(n):
        top = rise * (i + 1); ya = y_start + ny * run * i; yb = ya + ny * run; yc = (ya + yb) / 2
        g.merge(rbox(w, run, top + .04, .010, 'STONE', tint, (x, yc, (top - .04) / 2), sub=(max(2, int(w / .6)), 1, i + 1)))
        col_box(sk, f'col_stone_p7_gradino_{name}_{i}', (x, yc, (top - .1) / 2), (w, run, top + .1))


def _ground(x, y):
    """Terrain height at a point (the slope south of C. Anzuelo)."""
    return float(h_analytic(np.array([[x, y]], float))[0])


def _palma(g, sk, name, x, y, seed, h=6.6):
    """Canarian palm in a round planter set on the slope."""
    z = max(_ground(x, y), 0.0) - .06
    g.merge(PC.palm_planter(r=.70, h=.40, seed=seed), T(x, y, z))
    add_plant(sk, PLC.canarian_palm(seed=seed, h=h, lean=.05, crown_scale=.95), T(x, y, z + .32))
    col_box(sk, f'hull_stone_p7_palma_{name}', (x, y, z + 1.2), (1.35, 1.35, 2.4))


# ---------------------------------------------------------------- north side
def _ferro_di_cavallo(g, cx, yf, zc, r, sw, rng, over=25.0, n=17, depth=.32):
    """Moorish horseshoe arch on a wall facing -y at y = yf: voussoirs alternating cream and brick red from -over to 180 + over
    degrees around (cx, zc), jambs to the ground, a cream alfiz around it, the lit entrance with a glass door inside.
    Returns the top of the alfiz."""
    a0, a1 = math.radians(-over), math.radians(180.0 + over); A_ = np.linspace(a0, a1, n + 1); yc = yf - depth / 2 + .02
    for k in range(n):
        aa = np.linspace(A_[k] + .004, A_[k + 1] - .004, 4)
        poly = np.r_[np.c_[cx + np.cos(aa) * r, zc + np.sin(aa) * r], np.c_[cx + np.cos(aa[::-1]) * (r + sw), zc + np.sin(aa[::-1]) * (r + sw)]]
        g.merge(extrude(poly, depth, 'STONE', jitter(rng, CREAM if k % 2 == 0 else TERRA, .04, .01), bevel=.010), T(0, yc, 0))
    xj = r * math.cos(a0); zj = zc + r * math.sin(a0)
    for s in (-1, 1):
        g.merge(rbox(sw, depth, zj, .010, 'STONE', CREAM, (cx + s * (xj + sw / 2), yc, zj / 2), sub=(1, 1, 3)))
    hw = r + sw + .14; zt = zc + r + sw + .14
    for s in (-1, 1):
        g.merge(rbox(.14, .10, zt + .14, .008, 'STONE', CREAM_D, (cx + s * (hw + .07), yf - .03, (zt + .14) / 2), sub=(1, 1, 4)))
    g.merge(rbox(2 * hw + .28, .10, .14, .008, 'STONE', CREAM_D, (cx, yf - .03, zt + .07)))
    aa = np.linspace(a0, a1, 33)
    poly = np.r_[[[cx + xj, 0.0]], np.c_[cx + np.cos(aa) * r, zc + np.sin(aa) * r], [[cx - xj, 0.0]]]
    g.merge(extrude(poly, .02, 'WINDOW', (.10, .11, .13, .55)), T(0, yf - .04, 0))
    fr = hexc('#2a2a2c', .20)
    for x in (cx - .84, cx, cx + .84):
        g.merge(rbox(.06, .05, 2.30, .004, 'PAINTMETAL', fr, (x, yf - .075, 1.15)))
    for z in (.04, 2.30):
        g.merge(rbox(1.74, .05, .07, .004, 'PAINTMETAL', fr, (cx, yf - .075, z)))
    g.merge(rbox(1.62, .012, 2.20, .002, 'GLASS', hexc('#cfdde6', .12), (cx, yf - .066, 1.15)))
    return zt + .14


def _torre(g, sk, R, cx, yf, a=1.05, zb=6.40, zs=11.95):
    """La Menara's cream clock tower, rising from the roof over the arch: shaft with corner pilasters and slit windows,
    cornice, clock stage with four dials, a two-tone tiled pyramid roof and a finial."""
    cy = yf - .04 + a
    g.merge(rbox(2 * a, 2 * a, zs - zb, .012, 'RENDER', CREAM, (cx, cy, (zb + zs) / 2), sub=(3, 3, 7)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.merge(rbox(.18, .18, zs - zb, .008, 'STONE', CREAM_D, (cx + sx * (a - .07), cy + sy * (a - .07), (zb + zs) / 2), sub=(1, 1, 5)))
    zc = zs + .16 + .87
    for dx, dy, face in ((0, -1, '-y'), (0, 1, '+y'), (-1, 0, '-x'), (1, 0, '+x')):
        ex, ey = (.40, .03) if dx == 0 else (.03, .40)
        g.merge(rbox(ex, ey, 1.5, .002, 'WINDOW', (.10, .11, .13, .30), (cx + dx * (a + .004), cy + dy * (a + .004), 10.25)))
        d_ = a - .04 + .012
        g.merge(CP6._sign_panel_xy(R['menara_clock'], cx + dx * d_, cy + dy * d_, zc - .62, zc + .62, 1.24, face=face, mat='SIGN_CARMEN'))
    g.merge(rbox(2 * a + .22, 2 * a + .22, .16, .010, 'STONE', CREAM_D, (cx, cy, zs + .08)))
    g.merge(rbox(2 * a - .08, 2 * a - .08, 1.74, .012, 'RENDER', CREAM, (cx, cy, zc), sub=(2, 2, 2)))
    z0 = zs + 1.90 + .18
    g.merge(rbox(2 * a + .26, 2 * a + .26, .18, .010, 'STONE', CREAM_D, (cx, cy, z0 - .09)))
    g.merge(revolve([(K2 * (a + .10), z0), (K2 * .60, z0 + 1.0)], 'ROOF', TERRA, angles=SQ), T(cx, cy, 0))
    g.merge(revolve([(K2 * .60, z0 + 1.0), (.002, z0 + 1.85)], 'ROOF', GLAZE, angles=SQ), T(cx, cy, 0))
    g.merge(rod(np.array([[cx, cy, z0 + 1.80], [cx, cy, z0 + 2.30]]), .025, 'PAINTMETAL', BLACK, 8))
    g.merge(revolve([(.001, z0 + 2.12), (.05, z0 + 2.15), (.065, z0 + 2.20), (.05, z0 + 2.25), (.001, z0 + 2.28)], 'BRASS', hexc('#b08a3c', .1), 10),
            T(cx, cy, 0))
    sk.lights.append(light((cx, cy - a - 1.1, zc), 40.0, (1.0, .86, .62), .12))
    sk.lights.append(light((cx + a + 1.1, cy, zc), 28.0, (1.0, .86, .62), .12))
    col_box(sk, 'hull_stone_p7_menara_torre', (cx, cy, (zb + z0 + 1.85) / 2), (2 * a + .26, 2 * a + .26, z0 + 1.85 - zb))


def _menara(g, sk, rng, R):
    """La Menara (photo 27): low brown-stone shopping centre on the corner of C. J. S. Elcano."""
    P_ = [(-31.6, 10.75), (-26.3, 10.75), (-26.3, 15.4), (-31.6, 15.4)]; S = lati(P_)
    fr = hexc('#3c2c22', .10); base = hexc('#97704f', .16)
    st = stile(base, CREAM, fr, zocalo=None)
    st.update(wallmat='BLOCKS', plaster=base, plaster2=hexc('#8d6849', .16), string_t=CREAM, band=CREAM)
    sm = lambda x: dict(t='small', x=x, w=.62, h=.8, z=4.6, sw=.12, lit=.3)
    fac = {0: [sm(.6), sm(S[0] - .6)],
           1: [dict(t='win', x=1.3, w=1.3, h=1.7, z=.75, sw=.14, lit=.5), porta(3.45, fr, w=1.1)] + win(S[1], (4.30,), every=2.2),
           2: [], 3: []}
    TN.building(sk, 'hull_stone_p7_menara', P_, 6.75, dict(st, strings=()), fac, rng, roof=ROOF, bead=(0, 1, 2, 3), seed=87, wob=.010)
    cx = -28.95; zt = _ferro_di_cavallo(g, cx, 10.75, 2.5, 1.1, .30, rng)
    w_ = 2.8; h_ = CP6._sign_h(R['menara'], w_)
    g.merge(CP6._sign_panel_xy(R['menara'], cx, 10.75 - .05, zt + .12, zt + .12 + h_, w_, face='-y', mat='SIGN_CARMEN'))
    sk.lights.append(light((cx, 9.9, 3.3), 46.0, (1.0, .84, .60), .14))
    _torre(g, sk, R, cx, 10.75)


def _portici(g, sk, rng, R):
    """The 70s beige building west of La Menara (photos 28-29): orange ground floor behind a lava-stone arcade on the sidewalk
    (sucre pasteleria, the door, Santa Ana restaurant), angular grey-stone balconies on the second floor."""
    x0, x1, yf = -37.2, -31.8, 10.75
    P_ = [(x0, yf), (x1, yf), (x1, 15.4), (x0, 15.4)]; S = lati(P_)
    pw, yF, yB, zs, ztop = .32, 9.58, 9.90, 2.45, 3.85
    xp = np.linspace(x0 + pw / 2, x1 - pw / 2, 4); xa = (xp[:-1] + xp[1:]) / 2; loc = xa - x0
    W = lambda x, z, w=1.0, h=1.3, lit=.34, **k: dict(t='win', x=x, w=w, h=h, z=z, sw=.14, lit=lit, **k)
    shop = lambda x, name: dict(t='shop', x=x, w=1.15, h=2.5, bays=1, doorbay=0, room='cafe', roommat='RENDER', name=name, trim=hexc('#5a3a26', .12))
    fac = {0: [shop(loc[0], 'p7_sucre'), porta(loc[1], BROWN, w=1.0), shop(loc[2], 'p7_santa_ana')]
              + [W(x, 4.38) for x in loc] + [W(x, 6.52, w=.95, h=2.0, lit=.4) for x in loc],
           2: [W(1.3, 1.05, grate=True, lit=.26), W(S[2] - 1.3, 1.05, grate=True)] + win(S[2], (4.38, 7.42), every=2.4),
           1: [], 3: []}
    st = stile(SAND, GREY_ST, BROWN, rollo=True, zocalo='lava'); st['plaster2'] = ORANGE
    casa(sk, rng, 'anzuelo_beige', P_, 3, st, fac, 81, tag='p7')
    # the second floor's angular grey-stone balconies
    for x in xa:
        g.merge(rbox(1.46, .82, .14, .010, 'STONE', GREY_ST, (x, yf - .41, 6.45)))
        g.merge(rbox(1.06, .10, .90, .010, 'STONE', GREY_ST, (x, yf - .77, 6.97)))
        for s in (-1, 1):
            p0, p1 = np.array([x + s * .70, yf - .02]), np.array([x + s * .53, yf - .77]); c = (p0 + p1) / 2; d = p1 - p0
            g.merge(rbox(float(np.linalg.norm(d)), .10, .90, .010, 'STONE', GREY_ST, (0, 0, 0)), T(c[0], c[1], 6.97) @ Rz(math.atan2(d[1], d[0])))
    # the arcade: lava piers, arches with their spandrels and intrados, the flat roof with a grey stone parapet
    for k, x in enumerate(xp):
        g.merge(rbox(pw, yB - yF, ztop + .04, .012, 'LAVA', jitter(rng, LAVA_C, .04, .01), (x, (yF + yB) / 2, (ztop - .04) / 2), sub=(1, 1, 6)))
        g.merge(rbox(pw + .08, yB - yF + .08, .10, .008, 'LAVA', LAVA_C, (x, (yF + yB) / 2, zs - .05)))
        col_box(sk, f'hull_stone_p7_portico_{k}', (x, (yF + yB) / 2, 1.6), (pw + .04, yB - yF + .04, 3.2))
    for j in range(3):
        xa_, xb_ = xp[j] + pw / 2, xp[j + 1] - pw / 2; r = (xb_ - xa_) / 2; xc = (xa_ + xb_) / 2
        a = np.linspace(math.pi, 0, 13); ax_, az_ = xc + np.cos(a) * r, zs + np.sin(a) * r; n = len(a)
        for y_, d in ((yF, -1.0), (yB, 1.0)):
            P = np.stack([np.c_[ax_, np.full(n, y_), az_], np.c_[ax_, np.full(n, y_), np.full(n, ztop)]], 0)
            g.merge(grid(P, 'LAVA', LAVA_C, 'arc').facing(np.array([0, d, 0.0])))
        P = np.stack([np.c_[ax_, np.full(n, yF), az_], np.c_[ax_, np.full(n, yB), az_]], 0)
        g.merge(grid(P, 'LAVA', LAVA_C, 'arc').facing(np.array([0, 0, -1.0])))
        sk.lights.append(light((xc, 10.32, 3.45), 30.0, (1.0, .80, .52), .10))
    xm = (x0 + x1) / 2
    g.merge(rbox(x1 - x0 + .10, yf - yF + .06, .16, .010, 'STONE', GREY_ST, (xm, (yF + yf) / 2 - .01, ztop + .08), sub=(6, 2, 1)))
    g.merge(rbox(x1 - x0 + .10, .16, .40, .010, 'STONE', GREY_ST, (xm, yF + .04, ztop + .16 + .20), sub=(6, 1, 1)))
    col_box(sk, 'hull_stone_p7_portico_tetto', (xm, (yF + yf) / 2, ztop + .28), (x1 - x0 + .1, yf - yF + .06, .56))
    for key, j, w_ in (('sucre', 0, 1.10), ('santa_ana', 2, 2.0)):
        h_ = CP6._sign_h(R[key], w_); zc = (zs + (xp[1] - xp[0] - pw) / 2 + ztop) / 2
        g.merge(CP6._sign_panel_xy(R[key], xa[j], yF - .012, zc - h_ / 2, zc + h_ / 2, w_, face='-y', mat='SIGN_CARMEN'))


# ---------------------------------------------------------------- south side
def _piano(g, sk, name, x0, x1, y0, y1, z, rng, keep=None, body=None):
    """Paved terrace top at z (tiles) over stone bodies down into the slope; walkable collider."""
    g.merge(CP6._bevel_tiles(x0, x1, y0, y1, sx=.50, sy=.50, rng=rng, pal=TILE_PAL, z_fn=lambda x, y: np.full_like(x, z - .022, float),
                             mat='SLABS', keep_fn=keep, mortar_hex='#8f857a'))
    for k, (bx0, bx1, by0, by1) in enumerate(body or [(x0, x1, y0, y1)]):
        g.merge(rbox(bx1 - bx0, by1 - by0, z + .30, .008, 'STONE', STEP_C, ((bx0 + bx1) / 2, (by0 + by1) / 2, (z - .30) / 2 - .02),
                     sub=(max(2, int((bx1 - bx0) / 1.2)), max(1, int((by1 - by0) / 1.2)), 1)))
        col_box(sk, f'col_stone_p7_{name}_piano_{k}', ((bx0 + bx1) / 2, (by0 + by1) / 2, (z - .3) / 2), (bx1 - bx0, by1 - by0, z + .3))


def _pergola_bianca(g, sk, name, x0, x1, yw, yp, z0, h):
    """White timber pergola from a wall at y = yw to a row of posts at y = yp: posts, front beam, wall ledger, rafters."""
    c = hexc('#f3f1ec', .08); d = yp - yw; s = 1.0 if d > 0 else -1.0
    xs = np.linspace(x0 + .1, x1 - .1, max(2, int(round((x1 - x0) / 3.0)) + 1))
    for k, x in enumerate(xs):
        g.merge(rbox(.12, .12, h - z0, .008, 'WOODPAINT', c, (x, yp, (z0 + h) / 2)))
        col_box(sk, f'hull_wood_p7_pergola_nocam_{name}_{k}', (x, yp, (z0 + h) / 2), (.16, .16, h - z0))
    nb = max(2, int((x1 - x0) / 1.5))
    g.merge(rbox(x1 - x0, .10, .18, .008, 'WOODPAINT', c, ((x0 + x1) / 2, yp, h - .09), sub=(nb, 1, 1)))
    g.merge(rbox(x1 - x0, .08, .14, .006, 'WOODPAINT', c, ((x0 + x1) / 2, yw + s * .04, h - .07), sub=(nb, 1, 1)))
    for x in np.arange(x0 + .12, x1 - .05, .45):
        g.merge(rbox(.06, abs(d) + .30, .12, .005, 'WOODPAINT', c, (x, (yw + yp) / 2 + s * .15, h + .06)))


def _stender(g, x, y, z, seed, L=1.4, h=1.55):
    """Clothes rack along x: two T legs, a chrome rail and six garments hanging across it."""
    m = hexc('#c9ccd0', .10); kinds = ('shirt', 'shirt', 'trousers', 'shirt', 'towel', 'shirt')
    cols = ('#e9e2d3', '#2f4f6f', '#c9a27a', '#8e3b3b', '#f2efe6', '#4f6b4a', '#d8c7a8')
    for s in (-1, 1):
        g.merge(rod(np.array([[x + s * L / 2, y, z], [x + s * L / 2, y, z + h]]), .016, 'METAL', m, 8))
        g.merge(rod(np.array([[x + s * L / 2, y - .25, z + .02], [x + s * L / 2, y + .25, z + .02]]), .014, 'METAL', m, 8))
    g.merge(rod(np.array([[x - L / 2 - .03, y, z + h], [x + L / 2 + .03, y, z + h]]), .012, 'METAL', m, 8))
    for i, gx in enumerate(np.linspace(x - L / 2 + .18, x + L / 2 - .18, 6)):
        gg, _ = PR.garment(kinds[i], seed + i, hexc(cols[(seed + i) % len(cols)], .1))
        g.merge(gg, T(gx, y, z + h - .03) @ Rz(math.pi / 2))


def _tavolino(g, sk, name, x, y, z, seed, parasol=False):
    """Round cafe table with two chairs (and a white umbrella)."""
    g.merge(PR.cafe_table_round(seed, r=.36, top='marble'), T(x, y, z))
    for sx, ang in ((-.56, -math.pi / 2), (.56, math.pi / 2)):
        g.merge(PR.bistro_chair(seed + (1 if sx > 0 else 2)), T(x + sx, y, z) @ Rz(ang))
    col_box(sk, f'hull_wood_p7_tavolo_{name}', (x, y, z + .38), (1.6, .8, .76))
    if parasol:
        g.merge(PR.parasol(seed=seed + 5, r=1.10, color='#f2efe8'), T(x, y, z))
        col_box(sk, f'hull_metal_p7_ombrellone_nocam_{name}', (x, y, z + 1.2), (.14, .14, 2.4))


def _vaso_aloe(g, sk, name, x, y, z, seed):
    """Aloe in a terracotta pot (the pizzeria's cactus pots)."""
    g.merge(PR.terracotta_pot('classic', size=.50, seed=seed), T(x, y, z))
    info = PR.pot_info('classic', .50)
    add_plant(sk, PL.agave_or_aloe(seed, kind='aloe', r=.42), T(x, y, z + info['soil_z']))
    col_box(sk, f'hull_stone_p7_vaso_nocam_{name}', (x, y, z + .3), (.62, .62, .6))


def _ringhiera(g, p0, p1, z0, h=.86, step=.13):
    """White railing on a low wall: flat balusters, mid and top rails."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1])
    c = (p0 + p1) / 2; M = T(c[0], c[1], 0) @ Rz(a); n = max(2, int(L_ / step))
    g.merge(rbox(L_, .05, .05, .004, 'PAINTMETAL', RAIL_W, (0, 0, z0 + h - .025), sub=(max(1, int(L_ / 1.5)), 1, 1)), M)
    g.merge(rbox(L_, .03, .03, .003, 'PAINTMETAL', RAIL_W, (0, 0, z0 + .08)), M)
    for t in np.linspace(-L_ / 2 + .06, L_ / 2 - .06, n):
        g.merge(box(.018, .018, h - .10, 'PAINTMETAL', RAIL_W), M @ T(t, 0, z0 + .06 + (h - .10) / 2))


def _muretto_terrazza(g, sk, name, p0, p1, zt, rail=True):
    """The terrace's wall: lava stone up to the terrace, a white parapet with a stone coping, a white railing."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1])
    c = (p0 + p1) / 2; M = T(c[0], c[1], 0) @ Rz(a); nx = max(2, int(L_ / .9))
    g.merge(rbox(L_, .28, zt + .30, .012, 'LAVA', LAVA_C, (0, 0, (zt - .30) / 2), sub=(nx, 1, 2)), M)
    g.merge(rbox(L_, .28, .32, .012, 'WHITEWASH', WALL_C, (0, 0, zt + .16), sub=(nx, 1, 1)), M)
    g.merge(rbox(L_ + .04, .32, .06, .008, 'STONE', COP_C, (0, 0, zt + .35), sub=(max(1, nx // 2), 1, 1)), M)
    if rail: _ringhiera(g, p0, p1, zt + .38)
    col_box(sk, f'hull_stone_p7_terrazza_{name}', (c[0], c[1], (zt + 1.3) / 2), (L_ + .02, .30, zt + 1.3 + .3), a)


def _pilastro(g, x, y, z_top=1.85):
    g.merge(rbox(.34, .34, z_top + .05, .012, 'WHITEWASH', WALL_C, (x, y, (z_top - .05) / 2), sub=(1, 1, 5)))
    g.merge(rbox(.42, .42, .08, .008, 'STONE', COP_C, (x, y, z_top + .04)))


def _cancello(g, x, y0, y1, z0, h=1.05):
    """One white gate leaf (frame and bars) standing open along y, from y0 to y1."""
    L_ = abs(y1 - y0); yc = (y0 + y1) / 2
    for z in (z0 + .04, z0 + h - .03):
        g.merge(rbox(.04, L_, .05, .004, 'PAINTMETAL', RAIL_W, (x, yc, z)))
    for y in (y0, y1):
        g.merge(rbox(.04, .05, h, .004, 'PAINTMETAL', RAIL_W, (x, y, z0 + h / 2)))
    for y in np.linspace(min(y0, y1) + .1, max(y0, y1) - .1, 6):
        g.merge(box(.018, .018, h - .08, 'PAINTMETAL', RAIL_W), T(x, y, z0 + h / 2))


def _bandiera(g, sk, name, R, x, y, zb, seed):
    """Vertical La Mamma banner hanging from the arm of a black pole, readable from the street and from the terrace."""
    hp = 3.45; w = .56; h = CP6._sign_h(R['la_mamma'], w)
    g.merge(rod(np.array([[x, y, zb - .05], [x, y, zb + hp]]), .04, 'PAINTMETAL', BLACK, 10))
    g.merge(rod(np.array([[x, y, zb + hp - .08], [x + .66, y, zb + hp - .08]]), .02, 'PAINTMETAL', BLACK, 8))
    z1 = zb + hp - .14; z0 = z1 - h; xc = x + .36
    g.merge(CP6._sign_panel_xy(R['la_mamma'], xc, y + .006, z0, z1, w, face='+y', mat='SIGN_CARMEN'))
    g.merge(CP6._sign_panel_xy(R['la_mamma'], xc, y - .006, z0, z1, w, face='-y', mat='SIGN_CARMEN'))
    col_box(sk, f'hull_metal_p7_bandiera_nocam_{name}', (x, y, zb + hp / 2), (.12, .12, hp))


def _la_mamma(g, sk, rng, R):
    """Grill La Mamma (photos 28 and 30): the restaurant up on the slope, its terrace three steps above the sidewalk behind
    lava-stone walls with a white parapet and railing, a white gate over the steps, vertical banners on poles."""
    x0, x1, yb, yt, zt = -39.2, -31.6, 1.45, 4.41, .51
    gx0, gx1 = -36.1, -34.7; gx = (gx0 + gx1) / 2; yn = Y_WALK - .90
    P_ = [(x0 + .2, -2.6), (x1 - .2, -2.6), (x1 - .2, 1.40), (x0 + .2, 1.40)]; S = lati(P_)
    st = stile(WH, hexc('#8e2b26', .12), hexc('#2f2f31', .10), render=True, zocalo=None)
    fac = {2: [dict(t='door', x=(x1 - .2) - gx, w=1.1, h=2.24, z=zt, sur='plaster', trim=hexc('#2f2f31', .1)),
               dict(t='win', x=1.4, w=1.4, h=1.35, z=zt + 1.0, sw=.14, lit=.55), dict(t='win', x=S[2] - 1.4, w=1.4, h=1.35, z=zt + 1.0, sw=.14, lit=.55)]
              + win(S[2], (4.30,), every=2.4),
           1: win(S[1], (4.30,), every=2.4), 3: win(S[3], (4.30,), every=2.4), 0: []}
    casa(sk, rng, 'la_mamma', P_, 2, st, fac, 92, tag='p7')
    keep = lambda x, y: ~((np.asarray(x) > gx0) & (np.asarray(x) < gx1) & (np.asarray(y) > yn))
    _piano(g, sk, 'mamma', x0 + .28, x1 - .28, yb, yt, zt, rng, keep=keep,
           body=[(x0 + .28, gx0, yb, yt), (gx1, x1 - .28, yb, yt), (gx0, gx1, yb, yn)])
    scalini(g, sk, 'mamma', gx, Y_WALK, gx1 - gx0)
    yw = (yt + Y_WALK) / 2
    _muretto_terrazza(g, sk, 'mamma_w', (x0, yw), (gx0 - .17, yw), zt)
    _muretto_terrazza(g, sk, 'mamma_e', (gx1 + .17, yw), (x1, yw), zt)
    _muretto_terrazza(g, sk, 'mamma_lato_w', (x0 + .14, yb - .05), (x0 + .14, yt), zt)
    _muretto_terrazza(g, sk, 'mamma_lato_e', (x1 - .14, yb - .05), (x1 - .14, yt), zt)
    for px in (x0 + .17, gx0 - .17, gx1 + .17, x1 - .17): _pilastro(g, px, yw)
    _cancello(g, gx0 - .06, yt - .02, yt - .70, zt + .03); _cancello(g, gx1 + .06, yt - .02, yt - .70, zt + .03)
    for k, bx in enumerate((x0 + .55, x1 - 1.25)): _bandiera(g, sk, f'mamma_{k}', R, bx, yt - .35, zt, 830 + k)
    for k, (tx, ty, par) in enumerate(((-37.85, 2.75, True), (-33.0, 2.75, True), (-35.4, 2.15, False))):
        _tavolino(g, sk, f'mamma_{k}', tx, ty, zt, 840 + 10 * k, parasol=par)
    sk.lights.append(light((gx, yb + .6, 2.9), 36.0, (1.0, .80, .52), .14))


def _komodo(g, sk, rng, R):
    """Komodo (photo 27): clothes shop on the south side, behind a paved forecourt one step above the sidewalk, under a white
    pergola with two clothes racks."""
    x0, x1, yb, yf, zt = -30.0, -23.6, .30, 2.90, .34
    P_ = [(x0, yb), (x1, yb), (x1, yf), (x0, yf)]; S = lati(P_)
    dk = hexc('#2f2f31', .10)
    fac = {2: [dict(t='shop', x=S[2] / 2, w=4.6, h=2.6, z=zt, bays=3, doorbay=1, room='negozio', roommat='RENDER', name='p7_komodo', trim=dk)]
              + win(S[2], (4.30,), every=2.2),
           1: [dict(t='win', x=S[1] / 2, w=1.0, h=1.3, z=1.2, sw=.14, lit=.3)] + win(S[1], (4.30,), every=2.2),
           0: win(S[0], (4.30,), every=2.4), 3: []}
    casa(sk, rng, 'komodo', P_, 2, stile(WH, dk, dk, render=True, zocalo=None), fac, 91, tag='p7')
    w_ = 3.4; h_ = CP6._sign_h(R['komodo'], w_)
    g.merge(CP6._sign_panel_xy(R['komodo'], (x0 + x1) / 2, yf + .09, 3.12, 3.12 + h_, w_, face='+y', mat='SIGN_CARMEN'))
    yp = Y_WALK - .30
    _piano(g, sk, 'komodo', x0, x1, yf, yp, zt, rng)
    scalini(g, sk, 'komodo', (x0 + x1) / 2, Y_WALK, x1 - x0, n=1)
    _pergola_bianca(g, sk, 'komodo', x0, x1, yf, yp - .12, zt, 2.95)
    for k, sx in enumerate((x0 + 1.25, x1 - 1.25)): _stender(g, sx, 3.55, zt, 900 + 10 * k)
    sk.lights.append(light(((x0 + x1) / 2, 3.6, 2.6), 32.0, (1.0, .82, .56), .12))


def _pizzeria(g, sk, rng, R):
    """The orange pizzeria at the avenida end of C. Anzuelo (photo 26, left): terrace one step above the sidewalk with white
    umbrellas and aloes in terracotta pots; the Citrus pole sign at the corner."""
    x0, x1, yb, yf, zt = -20.4, -13.4, -1.6, 1.4, .34
    P_ = [(x0, yb), (x1, yb), (x1, yf), (x0, yf)]; S = lati(P_)
    fr = hexc('#3a2a20', .10)
    fac = {2: [dict(t='door', x=S[2] / 2, w=1.1, h=2.24, z=zt, sur='plaster', trim=fr),
               dict(t='win', x=1.6, w=1.6, h=1.35, z=zt + 1.0, sw=.14, lit=.55), dict(t='win', x=S[2] - 1.6, w=1.6, h=1.35, z=zt + 1.0, sw=.14, lit=.55)]
              + win(S[2], (4.30,), every=2.3),
           1: [dict(t='win', x=S[1] / 2, w=1.0, h=1.3, z=1.3, sw=.14, lit=.4)] + win(S[1], (4.30,), every=2.2),
           0: win(S[0], (4.30,), every=2.4), 3: win(S[3], (4.30,), every=2.2)}
    casa(sk, rng, 'pizzeria', P_, 2, stile(hexc('#e0853f', .12), hexc('#7a3b1e', .12), fr, render=True, zocalo=None), fac, 93, tag='p7')
    w_ = 3.4; h_ = CP6._sign_h(R['pizzeria'], w_)
    g.merge(CP6._sign_panel_xy(R['pizzeria'], (x0 + x1) / 2, yf + .09, 2.98, 2.98 + h_, w_, face='+y', mat='SIGN_CARMEN'))
    yp = Y_WALK - .30
    _piano(g, sk, 'pizzeria', x0, x1, yf, yp, zt, rng)
    scalini(g, sk, 'pizzeria', (x0 + x1) / 2, Y_WALK, x1 - x0, n=1)
    for k, tx in enumerate((-18.6, -15.2)): _tavolino(g, sk, f'pizzeria_{k}', tx, 2.85, zt, 860 + 10 * k, parasol=True)
    for k, vx in enumerate((-20.0, -17.95, -13.8)): _vaso_aloe(g, sk, f'pizzeria_{k}', vx, yp - .32, zt, 880 + k)
    sk.lights.append(light(((x0 + x1) / 2, 2.0, 2.7), 34.0, (1.0, .80, .52), .14))
    # Citrus pole sign (comer, beber, disfrutar), readable along C. Anzuelo both ways
    cxs, cys = -12.65, 4.25; gr = hexc('#2b4a36', .14); w_ = 1.0; h_ = CP6._sign_h(R['citrus'], w_)
    g.merge(rod(np.array([[cxs, cys, -.05], [cxs, cys, 3.35]]), .05, 'PAINTMETAL', gr, 10))
    g.merge(rbox(.08, w_ + .12, h_ + .12, .008, 'PAINTMETAL', gr, (cxs, cys, 2.30 + h_ / 2)))
    for fx, face in ((.045, '+x'), (-.045, '-x')):
        g.merge(CP6._sign_panel_xy(R['citrus'], cxs + fx, cys, 2.30, 2.30 + h_, w_, face=face, mat='SIGN_CARMEN'))
    col_box(sk, 'hull_metal_p7_citrus_nocam', (cxs, cys, 1.7), (.2, .2, 3.4))


def build(sk, rng, farol=None):
    """Adds C. Anzuelo's shops to the P7 sink; farol(seed) -> (Geo, lights) draws the street's black lanterns."""
    g = sk.g; R = SC.rects()
    _menara(g, sk, rng, R)
    _portici(g, sk, rng, R)
    _la_mamma(g, sk, rng, R)
    _komodo(g, sk, rng, R)
    _pizzeria(g, sk, rng, R)
    for k, (px, py, ph) in enumerate(((-39.9, 3.75, 6.8), (-30.8, 3.0, 6.2), (-22.85, 3.05, 7.0))):
        _palma(g, sk, f'anzuelo_{k}', px, py, 790 + k, ph)
    if farol is not None:
        for k, lx in enumerate((-40.9, -30.8)):
            put_prop(sk, farol(seed=795 + k), T(lx, Y_WALK + .13, .004), 'lamp')
            col_box(sk, f'hull_iron_p7_lampione_nocam_s{k}', (lx, Y_WALK + .13, 2.0), (.3, .3, 4.0))
