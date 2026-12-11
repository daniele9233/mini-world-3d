# -*- coding: utf-8 -*-
"""Portion P8 of Corralejo (10/12/2026): the stretch opened when the north of the town moved by planet_layout.C_DY,
y = C_CUT .. C_CUT + C_DY (38.4 .. 60.4), so that Av. Ntra. Sra. del Carmen and the east lungomare are longer, as on
the route map. Authored flat directly in the new layout (no warp); edges meet P4/P5/P6 exactly where they were cut.
- Avenida: grey pedestrian paving, kerbs, pink sidewalks, clipped ficus, double-arc lamps; two shop buildings on the
  west side and, behind them, the alley that goes on north between El Pescador and Fogalera; two houses west of it.
- East side: six buildings between the avenida, the new alley in front of the P5 houses, Calle la Iglesia and the
  lungomare: shops on the avenida, restaurants with awnings and terraces on the lungomare, with the real signs of the
  video (CANTANTE café, LA MARINA, Tropical on the awning), a pole sign, menu boards and an ice-cream board.
- East lungomare: deck, white sea wall, coping, white and cobalt railing, palms, lamps, benches; beach, rocks and
  shallow water east of the wall, joined to what P4 has to the south and (moved) to the north."""
import math
import numpy as np
from .core import *
from .canario import canario
from . import town as TN, planet_layout as L, props_canarie as PC, plants_canarie as PLC
from .props_util import light, rng_, smooth, rbox, mulc
from .lungomare import h_analytic, tint_noise, rect_grid, keep_faces, col_mesh, col_box, add_plant, put_prop, SEA, WATER_Z
from . import lungomare_p4 as LP4, tapas_p5 as TP5, carmen_p6 as CP6

Y0, Y1 = L.C_CUT, L.C_CUT + L.C_DY             # 38.4 .. 60.4
Y_IGL = 54.2                                    # Calle la Iglesia's south kerb (P5 moved by C_DY)
XA, XW_FRONT = 1.85, -13.0                      # east / west building lines of the avenida
XE_HOUSE, XE_WALL = LP4.XE_HOUSE, LP4.XE_WALL   # 23.8, 29.75
GREY_PAL = [hexc(c) for c in ('#bcb4a8', '#b2aa9e', '#c6beb2', '#a8a094', '#c0b8ac')]
ROSE_PAL = [hexc(c) for c in ('#d2a696', '#c89c8c', '#dab0a0', '#c09484', '#cea292', '#d5aa9a')]
WH = hexc('#f1ebdf', .12); CREAM = hexc('#ecdcc0', .14); OCHRE = hexc('#e0bf86', .12); SAND = hexc('#e8d3b2', .12)
GREEN = hexc('#336b49', .18); GREEN_D = hexc('#24492f', .18); BROWN = hexc('#5a3c28', .22); TRIM = hexc('#dfd6c4', .18)
ROOF = dict(type='flat', parapet=.58, t=.25, coping=hexc('#dfd7c8', .18))
FLOORS = {2: (6.75, (3.30,), (4.30,)), 3: (9.40, (3.28, 6.38), (4.38, 7.42))}   # wall height, string courses, window sills


def stile(base, accent, frame, render=False, rollo=False, zocalo='pinta'):
    return canario(dict(wallmat='RENDER' if render else 'PLASTER', plaster=base, plaster2=mulc(base, .95), h2=3.25, damage=0 if render else .16,
                streak=.1 if render else .5, band=accent, trim=TRIM, frame=frame, door=frame, shutter=accent, rail=frame, sur='stone', sh='open',
                plinth=.52, bands=(), string_sides=(0, 1, 2, 3)), zocalo=zocalo, rollo=rollo, vecchia=not render)


def lati(poly):
    P = np.asarray(poly, float); return [float(np.linalg.norm(P[(i + 1) % 4] - P[i])) for i in range(4)]


def win(W, zs, every=2.7, w=1.06, h=1.24, box=False, skip=(), lit=(.32, .52, .40)):
    """A row of windows per sill height in zs, evenly spread along a wall W long; skip holds (column, row) pairs."""
    k = max(1, int(round((W - .6) / every))); xs = [W * (i + .5) / k for i in range(k)]
    return [dict(t='win', x=x, w=w, h=h, z=z, sw=.14, lit=lit[(i + j) % 3], box=box) for j, z in enumerate(zs) for i, x in enumerate(xs) if (i, j) not in skip]


def bottega(W, name, room='negozio', bays=3, w=None, x=None, trim=TRIM):
    w = w or min(W - 1.6, 6.4)
    return dict(t='shop', x=W / 2 if x is None else x, w=w, h=2.66, bays=bays, doorbay=bays // 2, room=room, roommat='RENDER', name=name, trim=trim)


def porta(x, frame, w=.96):
    return dict(t='door', x=x, w=w, h=2.24, sur='plaster', trim=frame)


def casa(sk, rng, name, poly, floors, st, fac, seed, tank=True, quoins=(), tag='p8'):
    """A Canarian building at piazza quality (town.building): flat roof with parapet, water tank on the roof."""
    H, strings, _ = FLOORS[floors]
    fr = TN.building(sk, f'hull_stone_{tag}_{name}', poly, H, dict(st, strings=strings), fac, rng, roof=ROOF, bead=(0, 1, 2, 3), quoins=quoins, seed=seed, wob=.015)
    if tank:
        c = np.mean(np.asarray(poly, float), 0); sk.g.merge(PC.water_tank(seed), T(c[0] + .7, c[1] - .5, H - .58 + .015))
    return fr


def build(hfn=None, seed=88):
    """Returns the Sink for P8 in local Corralejo coordinates (new layout)."""
    from . import props as PR
    hfn = hfn or h_analytic
    rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    kerb_c = hexc('#cbc2ba', .18); z0f = lambda x, y: np.zeros_like(x, float)

    # ------------------------------------------------ 1. AVENIDA: GREY PAVING, KERBS, PINK SIDEWALKS (rows aligned with P6's cut rows)
    g.merge(CP6._bevel_tiles(-9.28, -2.72, 38.33, 60.33, sx=.72, sy=22.0 / 46, rng=rng, pal=GREY_PAL,
                             z_fn=lambda x, y: np.full_like(x, .016, float), mat='SLABS', mortar_hex='#8a847c'))
    g.merge(CP6._bevel_tiles(XW_FRONT, -9.32, 38.51, Y1, sx=.66, sy=.48, rng=rng, pal=ROSE_PAL, z_fn=z0f, mat='SLABS', mortar_hex='#96847c'))
    g.merge(CP6._bevel_tiles(-2.60, XA, 32.27, Y_IGL, sx=.66, sy=.48, rng=rng, pal=ROSE_PAL, z_fn=z0f, mat='SLABS', mortar_hex='#96847c'))
    for kx, ky0, ky1 in ((-9.32, 37.386, 59.386), (-2.68, 32.2, Y_IGL)):
        g.merge(rbox(.16, ky1 - ky0, .042, .008, 'STONE', kerb_c, (kx, (ky0 + ky1) * .5, .018), sub=(1, max(2, int((ky1 - ky0) / 2.2)), 1)))
    col_box(sk, 'col_stone_p8_avenida', ((XW_FRONT + XA) / 2, (38.3 + Y_IGL) / 2, -.12), (XA - XW_FRONT, Y_IGL - 38.3, .24))
    col_box(sk, 'col_stone_p8_avenida_n', ((XW_FRONT - 2.6) / 2, (Y_IGL + Y1) / 2, -.12), (-2.6 - XW_FRONT, Y1 - Y_IGL, .24))
    col_box(sk, 'col_stone_p8_marciapiede_e', ((-2.6 + XA) / 2, 35.25, -.12), (XA + 2.6, 6.2, .24))

    # the two alleys: in front of the P5 houses (to the lungomare) and behind the west shops (on to El Pescador / Fogalera)
    g.merge(TP5._slabs_alley(XA, 22.5, 32.25, 35.0, rng, sx=.96, sy=.42))
    col_box(sk, 'col_stone_p8_callejon', ((XA + 22.5) / 2, 33.6, -.12), (22.5 - XA, 2.8, .24))
    # 11/12 night: C. Palangre moved 8.65 m north and C. J. S. Elcano runs on to it (casa_p7): the alley starts at Palangre's
    # north sidewalk (y 45.4), wider where w4 got shorter
    g.merge(TP5._slabs_alley(-24.6, -20.16, 45.4, 49.4, rng, sx=.80, sy=.40))
    g.merge(TP5._slabs_alley(-24.6, -22.2, 49.4, Y1, rng, sx=.80, sy=.40))
    col_box(sk, 'col_stone_p8_vicolo_w', ((-24.6 - 20.16) / 2, 47.4, -.12), (4.44, 4.0, .24))
    col_box(sk, 'col_stone_p8_vicolo_w2', (-23.4, (49.4 + Y1) / 2, -.12), (2.4, Y1 - 49.4, .24))

    # ------------------------------------------------ 2. WEST SIDE OF THE AVENIDA (fronts on x = -13.0, facing east)
    P_ = [(-13.0, 38.5), (-13.0, 49.3), (-20.16, 49.3), (-20.16, 38.5)]; S = lati(P_)     # back on C. J. S. Elcano's sidewalk
    fac = {0: [bottega(S[0], 'p8_w4', 'cafe')] + win(S[0], (4.38, 7.42), box=True),
           1: win(S[1], (7.42,), every=3.2), 2: win(S[2], (1.25, 4.38, 7.42), every=3.0, w=.92, h=1.12), 3: []}
    fr_w4 = casa(sk, rng, 'w4', P_, 3, stile(WH, PC.BLUE, PC.BLUE_D, rollo=True), fac, 81)
    g.merge(PR.awning(width=6.7, depth=1.32, stripes=('#f4eee2', '#2f5a8a'), drop=.22, seed=81, frame='#242830', box='#efeae0'), fr_w4[0][0] @ T(S[0] / 2, 0, 2.95))
    for zb in (3.42, 6.50):                                        # thin balconies with dark iron rails over the cafe
        g.merge(rbox(.70, 3.0, .11, .010, 'RENDER', hexc('#ece6da', .06), (-12.66, 43.9, zb)))
        g.merge(PC.pipe_rail(np.array([[-12.95, 42.45, zb + .06], [-12.34, 42.45, zb + .06], [-12.34, 45.35, zb + .06], [-12.95, 45.35, zb + .06]]), rng, h=.88, every=1.2, tint=hexc('#2e3034', .2)))
    sk.lights.append(light((-12.1, 43.9, 2.35), 46.0, (1.0, .78, .48), .22))
    for ti, ty_ in enumerate((41.2, 46.6)):                         # cafe tables on the sidewalk, as at Edelweiss
        g.merge(PR.cafe_table_round(850 + ti, r=.36, top='marble'), T(-11.85, ty_, .003))
        for sy_, ang_ in ((-.56, 0.0), (.56, math.pi)):
            g.merge(PR.bistro_chair(852 + ti * 2 + int(sy_ > 0)), T(-11.85, ty_ + sy_, .003) @ Rz(ang_))

    P_ = [(-13.0, 49.5), (-13.0, 60.3), (-22.2, 60.3), (-22.2, 49.5)]; S = lati(P_)
    fac = {0: [bottega(S[0], 'p8_w5', 'forno', bays=2, w=4.4, x=3.4), porta(8.4, BROWN), dict(t='bal', x=3.4, z=3.34, w=1.08, h=2.2),
               dict(t='win', x=7.6, w=1.06, h=1.24, z=4.30, sw=.14, lit=.46, box=True)],
           1: [], 2: win(S[2], (1.25, 4.30), every=3.0, w=.92, h=1.12), 3: []}
    fr_w5 = casa(sk, rng, 'w5', P_, 2, stile(OCHRE, BROWN, BROWN, render=True, zocalo='lava'), fac, 82)
    g.merge(PR.awning(width=4.7, depth=1.25, stripes=('#f4eedc', '#b0523c'), drop=.22, seed=82, frame='#3a3028', box='#f2eee6'), fr_w5[0][0] @ T(3.4, 0, 2.92))
    sk.lights.append(light((-12.1, 52.9, 2.35), 40.0, (1.0, .78, .48), .20))

    # ------------------------------------------------ 3. WEST OF THE ALLEY: TWO HOUSES (front on C. Palangre and on the alley)
    P_ = [(-33.8, 45.55), (-24.6, 45.55), (-24.6, 51.6), (-33.8, 51.6)]; S = lati(P_)     # front on C. Palangre (moved north)
    fac = {0: [porta(2.0, GREEN_D)] + win(S[0], (1.25,), every=3.0, skip=((0, 0),)) + win(S[0], (4.38, 7.42), box=True),
           1: win(S[1], (1.25, 4.38, 7.42), every=3.2, w=.96, h=1.16), 2: win(S[2], (7.42,), every=3.0), 3: []}
    casa(sk, rng, 'vicolo_a', P_, 3, stile(WH, GREEN, GREEN_D), fac, 83)
    P_ = [(-24.6, 51.8), (-24.6, 60.2), (-33.8, 60.2), (-33.8, 51.8)]; S = lati(P_)
    fac = {0: [porta(2.4, PC.BLUE_D), porta(6.2, PC.BLUE_D)] + win(S[0], (1.25,), every=3.0) + win(S[0], (4.30,), box=True), 1: [], 2: [], 3: []}
    fr_vb = casa(sk, rng, 'vicolo_b', P_, 2, stile(SAND, PC.BLUE, PC.BLUE_D), fac, 84)

    # ------------------------------------------------ 4. EAST SIDE: SIX BUILDINGS (avenida, alley, Calle la Iglesia, lungomare)
    P_ = [(XA, 44.6), (XA, 35.0), (9.6, 35.0), (9.6, 44.6)]; S = lati(P_)
    fac = {0: [bottega(S[0], 'p8_b1')] + win(S[0], (4.38, 7.42), box=True),
           1: [porta(1.6, BROWN)] + win(S[1], (1.25,), every=3.0, skip=((0, 0),)) + win(S[1], (4.38, 7.42), every=3.0), 2: [], 3: []}
    fr_b1 = casa(sk, rng, 'b1', P_, 3, stile(CREAM, hexc('#c48042', .16), BROWN, render=True, rollo=True), fac, 85)
    g.merge(PR.awning(width=6.6, depth=1.3, stripes=('#f4eedc', '#d4b88c'), drop=.22, seed=85, frame='#3a3028', box='#f2eee6'), fr_b1[0][0] @ T(S[0] / 2, 0, 2.92))
    sk.lights.append(light((XA - .8, 39.8, 2.35), 44.0, (1.0, .78, .48), .22))

    P_ = [(XA, Y_IGL), (XA, 44.8), (9.6, 44.8), (9.6, Y_IGL)]; S = lati(P_)
    fac = {0: [bottega(S[0], 'p8_b2')] + win(S[0], (4.38, 7.42), box=True), 1: [], 2: [],
           3: [porta(5.8, PC.BLUE_D)] + win(S[3], (1.25,), every=3.0, skip=((1, 0),)) + win(S[3], (4.38, 7.42), every=3.0, box=True)}
    fr_b2 = casa(sk, rng, 'b2', P_, 3, stile(WH, PC.BLUE, PC.BLUE_D, rollo=True, zocalo='lava'), fac, 86, quoins=())
    g.merge(PR.awning(width=6.4, depth=1.3, stripes=('#f4eee2', '#2f5a8a'), drop=.22, seed=86, frame='#242830', box='#efeae0'), fr_b2[0][0] @ T(S[0] / 2, 0, 2.92))
    sk.lights.append(light((XA - .8, 49.5, 2.35), 44.0, (1.0, .78, .48), .22))

    P_ = [(9.8, 35.0), (15.9, 35.0), (15.9, 44.6), (9.8, 44.6)]; S = lati(P_)
    fac = {0: [porta(1.5, GREEN_D), dict(t='win', x=4.2, w=1.06, h=1.24, z=1.25, sw=.14, lit=.40), dict(t='bal', x=1.5, z=3.34, w=1.08, h=2.2),
               dict(t='win', x=4.4, w=1.06, h=1.24, z=4.30, sw=.14, lit=.50, box=True)], 1: [], 2: [], 3: []}
    fr_b5a = casa(sk, rng, 'b5a', P_, 2, stile(WH, GREEN, GREEN_D), fac, 87)

    P_ = [(15.9, Y_IGL), (9.8, Y_IGL), (9.8, 44.8), (15.9, 44.8)]; S = lati(P_)
    fac = {0: [bottega(S[0], 'p8_b5b', 'forno', bays=2, w=3.6, x=2.4), porta(5.0, BROWN, w=.92)] + [dict(t='win', x=x, w=1.0, h=1.2, z=4.30, sw=.14, lit=.45, box=True) for x in (1.6, 4.5)],
           1: [], 2: [], 3: []}
    casa(sk, rng, 'b5b', P_, 2, stile(CREAM, BROWN, BROWN, render=True, zocalo='lava'), fac, 88)
    sk.lights.append(light((12.0, Y_IGL + .9, 2.3), 36.0, (1.0, .78, .48), .2))

    P_ = [(XE_HOUSE, 35.0), (XE_HOUSE, 44.6), (16.1, 44.6), (16.1, 35.0)]; S = lati(P_)
    fac = {0: [bottega(S[0], 'p8_b3', 'trattoria', w=6.4)] + win(S[0], (4.30,), box=True), 1: [], 2: [],
           3: [porta(5.6, PC.BLUE)] + win(S[3], (1.25, 4.30), every=3.0, skip=((1, 0),))}
    fr_b3 = casa(sk, rng, 'b3', P_, 2, stile(WH, PC.BLUE, PC.BLUE_D), fac, 89)
    P_ = [(XE_HOUSE, 44.8), (XE_HOUSE, Y_IGL), (16.1, Y_IGL), (16.1, 44.8)]; S = lati(P_)
    fac = {0: [bottega(S[0], 'p8_b4', 'cafe', w=6.2)] + win(S[0], (4.38, 7.42), box=True),
           1: [porta(1.8, GREEN_D)] + win(S[1], (1.25,), every=3.0, skip=((0, 0),)) + win(S[1], (4.38, 7.42), every=3.0), 2: [], 3: win(S[3], (7.42,), every=3.0)}
    fr_b4 = casa(sk, rng, 'b4', P_, 3, stile(WH, GREEN, GREEN_D, rollo=True), fac, 90)

    # seafront terraces under deep awnings (B3 trattoria, B4 cafe), tables between the facade and the walkway
    for fr_, y_a, y_b, stripes, s0 in ((fr_b3, 35.0, 44.6, ('#f4eee2', '#2f5a8a'), 900), (fr_b4, 44.8, Y_IGL, ('#f4eee2', '#3c6e4e'), 920)):
        g.merge(LP4._clean_awning(PR, 6.8, 1.95, stripes, seed=s0), fr_[0][0] @ T((y_b - y_a) / 2, 0, 3.02))
        for ti, ty_ in enumerate(np.linspace(y_a + 1.7, y_b - 1.7, 3)):
            g.merge(PR.cafe_table_round(s0 + ti, r=.36, top='marble'), T(24.85, ty_, .003))
            for sy_, ang_ in ((-.56, 0.0), (.56, math.pi)):
                g.merge(PR.bistro_chair(s0 + 5 + ti * 2 + int(sy_ > 0)), T(24.85, ty_ + sy_, .003) @ Rz(ang_))
            sk.lights.append(light((24.6, float(ty_), 2.45), 30.0, (1.0, .76, .46), .18))

    # ------------------------------------------------ 4b. LUNGOMARE SIGNS as in the video (11:56-12:36): CANTANTE café on B3 (fascia,
    # pole sign at the alley corner, Tropical on its awning, menu board), LA MARINA on B4 (box sign, menu lectern), ice-cream board
    from . import signs_carmen as SC
    from .props_util import rod
    RC = SC.rects(); DARK = hexc('#151517', .1)

    def tabella(rect, u, z0, w, fr_, box, depth=.06):
        """Sign on side 0 of a building (side frame: x along the wall, -y out of it), on a painted box of the given depth."""
        h = CP6._sign_h(rect, w)
        g.merge(rbox(w + .08, depth, h + .08, .010, 'PAINTMETAL', box, (u, -depth * .5, z0 + h * .5)), fr_[0][0])
        g.merge(CP6._sign_panel_xy(rect, u, -depth - .004, z0, z0 + h, w, face='-y', mat='SIGN_CARMEN'), fr_[0][0])

    tabella(RC['cantante'], 4.8, 3.42, 2.60, fr_b3, DARK)
    tabella(RC['la_marina'], 4.7, 3.40, 2.70, fr_b4, hexc('#dfe3e2', .08), depth=.16)
    for y_ in (39.8, 49.5):                                              # small lamps that light the two signs at night
        sk.lights.append(light((XE_HOUSE + .7, y_, 4.5), 16.0, (1.0, .84, .62), .15))

    # Tropical printed twice on the valance of B3's awning (the same awning as above, rebuilt only to find its valance)
    Vs = np.concatenate(LP4._clean_awning(PR, 6.8, 1.95, ('#f4eee2', '#2f5a8a'), seed=900).arrays_blocks()[0])
    y_v = Vs[:, 1].min(); z_v = Vs[Vs[:, 1] < y_v + .04, 2].min(); w_t = 1.15; h_t = CP6._sign_h(RC['tropical'], w_t)
    for du in (-1.75, 1.75):
        z0 = 3.02 + z_v + max(.012, (.22 - h_t) * .5)
        g.merge(CP6._sign_panel_xy(RC['tropical'], 4.8 + du, y_v - .008, z0, z0 + h_t, w_t, face='-y', mat='SIGN_CARMEN'), fr_b3[0][0])

    def palo_insegna(rect, h=3.30, w=1.35):
        """Black pole with the sign on top, the same face on both sides (+/-y)."""
        sg = Geo(); sh = CP6._sign_h(rect, w)
        sg.merge(rbox(.20, .20, .03, .006, 'PAINTMETAL', DARK, (0, 0, .015)))
        sg.merge(rod(np.array([[0, 0, .02], [0, 0, h + sh * .5]]), .045, 'PAINTMETAL', DARK, 12, caps=True))
        sg.merge(rbox(w + .08, .09, sh + .08, .012, 'PAINTMETAL', DARK, (0, 0, h + sh * .5)))
        for face, yy in (('-y', -.047), ('+y', .047)):
            sg.merge(CP6._sign_panel_xy(rect, 0, yy, h, h + sh, w, face=face, mat='SIGN_CARMEN'))
        return sg
    g.merge(palo_insegna(RC['cantante']), T(25.2, 35.3, .002))
    col_box(sk, 'hull_stone_p8_palo_cantante_nocam', (25.2, 35.3, 1.7), (.16, .16, 3.4))

    def leggio(rect, w=.62, h=1.0):
        """Menu lectern: black post on a plate, the menu under glass tilted towards the reader at -y."""
        sg = Geo(); pc = hexc('#232527', .2); dh = CP6._sign_h(rect, w); u0, v0, u1, v1 = rect; hw, hh = w * .5, dh * .5
        sg.merge(rbox(.36, .30, .03, .006, 'PAINTMETAL', pc, (0, 0, .015)))
        sg.merge(rod(np.array([[0, 0, .02], [0, 0, h]]), .028, 'PAINTMETAL', pc, 10, caps=True))
        top = Geo(); top.merge(rbox(w + .06, dh + .06, .035, .006, 'PAINTMETAL', pc, (0, 0, 0)))
        top.add([[-hw, -hh, .019], [hw, -hh, .019], [hw, hh, .019], [-hw, hh, .019]], [[0, 1, 2, 3]], 'SIGN_CARMEN', (1, 1, 1, 0),
                np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]]))
        sg.merge(top, T(0, 0, h + .02) @ Rx(math.radians(32)))
        return sg
    g.merge(leggio(RC['marina_carta']), T(26.0, 46.0, .003) @ Rz(math.radians(90)))
    g.merge(CP6._aframe_board(RC['menu_cantante'], w=.56, h=.92, frame_tint=DARK), T(26.15, 36.9, .003))
    g.merge(CP6._aframe_board(RC['helados'], w=.60, h=.95, frame_tint=hexc('#1f3f8e', .2)), T(26.2, 42.7, .003) @ Rz(math.radians(8)))

    # wall lamps in the two alleys
    for k, (fr_, side, x_) in enumerate(((fr_w4, 2, 2.4), (fr_w5, 2, 6.0), (fr_vb, 0, 4.3), (fr_b1, 1, 5.0), (fr_b5a, 0, 3.0), (fr_b3, 3, 3.0))):
        put_prop(sk, PC.coastal_sconce(940 + k, power=.8), fr_[side][0] @ T(x_, 0, 2.6), 'facade')

    # ------------------------------------------------ 5. AVENIDA STREET FURNITURE (as P6: ficus pits, double-arc lamps, bins)
    for ti, ty_ in enumerate((39.6, 44.8, 50.0, 55.2)):
        tx_ = -10.35
        g.merge(rbox(1.12, 1.12, .07, .012, 'STONE', kerb_c, (tx_, ty_, .028)))
        g.merge(rbox(.88, .88, .05, .006, 'SOIL', hexc('#46382b', .42), (tx_, ty_, .042)))
        add_plant(sk, PLC.clipped_ficus(seed=860 + ti, h=3.7 + (ti % 2) * .15), T(tx_, ty_, .04))
        col_box(sk, f'hull_wood_p8_ficus_{ti}', (tx_, ty_, 1.25), (.44, .44, 2.5))
    for li, (lx, ly, lang) in enumerate(((-1.8, 38.0, 180.0), (-10.1, 47.4, 0.0), (-1.8, 50.8, 180.0), (-10.1, 58.2, 0.0))):
        put_prop(sk, PC.double_arc_lamp(seed=870 + li, h=5.95, twin=False, power=.95), T(lx, ly, .004) @ Rz(math.radians(lang)), 'lamp')
        col_box(sk, f'hull_metal_p8_lampione_nocam_{li}', (lx, ly, 2.4), (.32, .32, 4.8))
    for bi, (bx, by) in enumerate(((-10.2, 42.2), (-2.1, 45.6))):
        g.merge(PC.trash_bin(seed=880 + bi), T(bx, by, .004))

    # ------------------------------------------------ 6. EAST LUNGOMARE: DECK, SEA WALL, COPING, RAILING (seams on P4's cut lines)
    bed = lambda P_: tint_noise(hexc('#696259', .5), P_, .08, .5, 2, .55)
    g.merge(rect_grid(XE_HOUSE, 29.25, 38.48, 60.48, -.010, 'SOIL', bed, step=1.0))
    g.merge(LP4._slabs_poly(XE_HOUSE, 29.25, 38.48, 60.48, rng, sx=.52, sy=22.0 / 29, apron_fn=lambda cx_, cy_: cx_ < XE_HOUSE + 1.65))
    col_box(sk, 'col_stone_p8_paseo', ((XE_HOUSE + 29.5) / 2, (Y0 + Y1) / 2, -.12), (29.5 - XE_HOUSE, Y1 - Y0, .24))
    g.merge(LP4._seawall_seg([XE_WALL, 60.656], [XE_WALL, 38.656]))
    LP4._coping_run(g, sk, (29.52, 60.17), (29.52, 38.17), rng, 'p8e')
    sk.col[-1]['name'] = 'hull_stone_p8_cop_e'
    col_box(sk, 'hull_stone_p8_cop_n', (29.52, 62.1, -.9), (4.0, .60, 1.9))          # the moved P4 coping (60.2 .. 64) had none
    rg, _ = PC.railing_canaria(np.array([[29.52, 60.45, .072], [29.52, 38.45, .072]], float), rng, 1.95); g.merge(rg)
    col_box(sk, 'hull_stone_p8_ringhiera_nocam_e', (29.52, (38.2 + 64.1) / 2, .60), (.26, 64.1 - 38.2, 1.12))
    for k, (px_, py_, ph_, pln, psc) in enumerate(((28.10, 41.4, 7.1, .06, 1.04), (28.10, 50.2, 6.6, .08, 1.0), (28.10, 57.9, 7.3, .05, 1.06))):
        g.merge(PC.palm_planter(r=.92, h=.40, seed=880 + k), T(px_, py_, .002))
        add_plant(sk, PLC.canarian_palm(seed=880 + k, h=ph_, lean=pln, crown_scale=psc), T(px_, py_, .32))
        col_box(sk, f'hull_stone_p8_palma_{k}', (px_, py_, 1.2), (1.75, 1.75, 2.4))
    for i, (lx_, ly_) in enumerate(((28.85, 45.8), (28.85, 54.2))):
        put_prop(sk, PC.lamp_tall(890 + i), T(lx_, ly_, .002), 'street')
        col_box(sk, f'hull_stone_p8_lampione_nocam_{i}', (lx_, ly_, 2.4), (.34, .34, 4.8))
    for i, by_ in enumerate((39.4, 47.9, 52.6)):
        g.merge(PC.seafront_bench(seed=895 + i), T(28.58, by_, .003) @ Rz(math.radians(-90.0)))
        col_box(sk, f'hull_wood_p8_panchina_nocam_{i}', (28.58, by_, .45), (1.68, .64, .90), math.radians(-90.0))
    g.merge(PC.trash_bin(seed=899), T(28.92, 56.2, .003) @ Rz(math.radians(95)))

    # ------------------------------------------------ 7. EAST BEACH, ROCKS & SHALLOW WATER (P4's profile read at Yo: continuous at both seams)
    YB0 = 38.38                                                     # P4's east beach rows end here and (moved) start again at YB0 + C_DY
    def yo(Y): return YB0 - 6.6 * np.sin(np.pi * np.clip((np.asarray(Y, float) - YB0) / L.C_DY, 0, 1))
    def beach_z(X_, Y_):
        X_ = np.atleast_1d(np.asarray(X_, float)); Y_ = np.atleast_1d(np.asarray(Y_, float)); sh = X_.shape; Yo = yo(Y_)
        y_env = smooth(5.2, 12.5, Yo) * smooth(43.2, 35.5, Yo); w_shore = 9.0 + 4.8 * y_env
        t = np.clip((X_ - 29.65) / np.maximum(w_shore, 1.0), 0.0, 1.5)
        z_b = -.92 - .68 * (t ** 1.15) - .55 * smooth(1.0, 1.45, t)
        z_b = z_b + .028 * fbm(np.c_[X_.ravel() * .25, Yo.ravel() * .18, np.full(X_.size, 6.4)], 3, 28).reshape(sh) * smooth(1.2, .2, t)
        w_ = np.clip((Y_ - YB0) / L.C_DY, 0, 1); xr = X_.ravel()                  # P4's moved edge row kept the ground of y = YB0
        base = hfn(np.c_[xr, Y_.ravel()]).reshape(sh) + (hfn(np.c_[xr, np.full(xr.size, YB0)]) - hfn(np.c_[xr, np.full(xr.size, YB0 + L.C_DY)])).reshape(sh) * w_
        blend = y_env * smooth(49.5, 44.5, X_) * smooth(29.2, 29.8, X_)
        return np.maximum(base + .035, base * (1.0 - blend) + z_b * blend)
    def sand_t(Q):
        z = Q[:, 2]; p = Q * [1, 1, 0]; n1 = fbm(p * .45, 4, 11); n2 = fbm(p * 1.8 + 5, 3, 12); n3 = fbm(np.c_[Q[:, 0] * .24, Q[:, 1] * 1.5, np.zeros(len(Q))], 3, 13)
        c = np.array(hexc('#efd8a4')[:3])[None] * (.95 + .06 * n1 + .03 * n2)[:, None]
        w1 = smooth(.10, .38, n3 * .55 + n2 * .45) * smooth(SEA + .08, SEA + .18, z) * smooth(SEA + .52, SEA + .34, z)
        wr = np.clip(w1 * .52, 0, .55)[:, None]; c = c * (1 - wr) + np.array(hexc('#5c4c38')[:3])[None] * wr
        wet = smooth(SEA + .44, SEA + .03, z) * (1 - .45 * wr[:, 0])
        return np.c_[np.clip(c, 0, 1), np.clip(wet, 0, 1)]
    Xe, Ye = np.meshgrid(np.arange(29.6, 48.6, .42), np.linspace(YB0, YB0 + L.C_DY, 54), indexing='ij'); Ze = beach_z(Xe, Ye)
    P_se = np.stack([Xe, Ye, Ze], -1); Q_se = np.stack([Xe, yo(Ye), Ze], -1)
    sand = grid(P_se, 'BEACHSAND', sand_t(Q_se.reshape(-1, 3)).reshape(P_se.shape[:2] + (4,)), Q_se[..., :2].reshape(-1, 2))
    keep_faces(sand, (Ze[:-1, :-1] > SEA - .45) | (Ze[1:, 1:] > SEA - .45)); g.merge(sand)
    sc = Geo(); sc.merge(grid(P_se[::2, ::2], 'BEACHSAND', WHITE)); col_mesh(sk, 'col_sand_p8_spiaggia_e', sc)
    for i, (x, y, r) in enumerate(((30.6, 40.8, .42), (31.2, 46.2, .36), (30.5, 51.0, .48), (31.4, 55.8, .34), (42.6, 44.0, .46), (43.4, 52.6, .40), (41.8, 58.2, .38))):
        rk = PC.rock_lo(960 + i, r, .54, sub=2); z = float(beach_z([x], [y])[0]) - r * .18
        m = T(x, y, z) @ Rz(rng.uniform(0, TAU)); g.merge(rk, m)
        sk.col.append(dict(kind='hull', name=f'hull_stone_p8_sasso_{i}', pts=apply(m, rk.arrays()[0])[::4]))
    for k in range(24):
        px_, py_ = float(rng.uniform(30.4, 42.5)), float(rng.uniform(39.0, 60.0)); pz_ = float(beach_z([px_], [py_])[0]) + .018
        if pz_ < SEA + .05: continue
        g.merge(PC.rock_lo(970 + k, float(rng.uniform(.045, .105)), .48, tint=hexc('#595249', .25), sub=1), T(px_, py_, pz_) @ Rz(rng.uniform(0, TAU)))
    Xw, Yw = np.meshgrid(np.arange(-50.0, 56.01, .85), np.linspace(38.7, 60.7, 27), indexing='ij')   # P4's water columns, its cut rows
    Hw = hfn(np.c_[Xw.ravel(), Yw.ravel()]).reshape(Xw.shape); eb = (Xw >= 29.6) & (Xw <= 49.5)
    Hw[eb] = np.maximum(Hw[eb], beach_z(Xw[eb], Yw[eb]))
    fade = np.clip(1.0 - np.maximum(smooth(-43.0, -49.5, Xw), smooth(48.0, 55.5, Xw)), 0, 1); dep = np.clip((WATER_Z - Hw) / 3.0, 0, 1)
    P_w = np.stack([Xw, Yw, np.full_like(Xw, WATER_Z)], -1)
    wg = grid(P_w, 'SHALLOW', np.stack([fade, np.zeros_like(fade), np.zeros_like(fade), dep], -1), P_w[..., :2].reshape(-1, 2))
    wet = Hw < WATER_Z + .10; keep_faces(wg, wet[:-1, :-1] | wet[1:, :-1] | wet[:-1, 1:] | wet[1:, 1:]); g.merge(wg)

    sk.spots['p8_avenida'] = np.array([-6.0, 40.0, 0.0]); sk.spots['p8_lungomare'] = np.array([26.8, 40.0, 0.0])
    return sk
