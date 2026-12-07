# -*- coding: utf-8 -*-
"""Portion P7 of Corralejo (docs/PROMPT_CORRALEJO.md): Calle Geranio & Casa Loro (N 2), completing Corralejo island.
Modeled faithfully from Daniele's 3 Calle Geranio / C. Palangre reference photos (look-only, never textures):
- Calle Geranio asphalt street (x = -49.5..-22.2, y = 17.85..22.15) connecting seamlessly to P6 Av. del Carmen,
  with tiled grey concrete sidewalks, white zebra crosswalk, blue pedestrian crossing sign & classic black cast-iron lamps.
- Hero Corner Ochre-Mustard Yellow 3-Story Building (x = -29.6..-22.6, y = 6.4..16.0) with dark-brown bay window boxes,
  dark iron balcony railings & terracotta plinth, plus curved warm-peach garden wall with horizontal brown-brick stripe
  guiding into the private pedestrian passage (pasaje, x = -32.2..-29.6) with a warm ochre inner apartment at its end.
- HERO CASA LORO (N 2, x = -41.8..-32.2, y = 8.4..16.0, H = 9.45 m): crisp white 3-story Canarian apartment building
  with two projecting warm sandy-peach recessed balcony tiers facing Calle Geranio, crisp white multi-pane square windows,
  the signature vertical brick-framed diamond motif (losanghe) with centered windows on its east gable wall, the stepped
  rustic brick & terracotta-tile utility niche at the entrance corner, and the crisp 'N 2' house plaque!
- West continuation along Calle Geranio: warm apricot-terracotta 3-story Canarian apartment building (x = -49.8..-42.0),
  north neighborhood courtyard with low white perimeter wall, green railing, wooden bench facing Casa N 2, white 3-story
  residential block, Canarian Date Palms, bougainvillea & coastal transition linking cleanly to P4 El Pescador & P2 hills.
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py."""
import math
import numpy as np
from .core import *
from . import town as TN, arch as A, planet as PL, planet_layout as L, props_canarie as PC, plants_canarie as PLC
from .props_util import light, rng_, smooth, rbox, mulc, bar, rod, revolve
from .lungomare import (
    h_analytic, keep_faces, tris_of, col_mesh, col_box, add_plant, put_prop, GERA_COLS,
)

def _grey_sidewalk_grid(x0, x1, y0, y1, step=.58, z=0.0, mask_fn=None):
    """Calle Geranio weathered grey square-tiled concrete sidewalk (Photos 1 & 3)."""
    xs = np.arange(x0, x1 + 1e-4, step); ys = np.arange(y0, y1 + 1e-4, step)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    P = np.stack([X, Y, np.full_like(X, z)], -1)
    q = P.reshape(-1, 3)
    n1 = fbm(np.c_[q[:, :2] * .45, np.full(len(q), 2.7)], 3, 71)
    n2 = fbm(np.c_[q[:, :2] * 1.80, np.full(len(q), 6.1)], 2, 72)
    tx = np.floor(q[:, 0] / .58).astype(int); ty = np.floor(q[:, 1] / .58).astype(int)
    chk = ((tx * 29 + ty * 19) % 5) * .014 - .028
    base = np.array(hexc('#b9b4ab')[:3])[None]
    c = base * (.94 + .06 * n1 + .025 * n2 + chk)[:, None]
    tn = np.c_[np.clip(c, 0, 1), np.full(len(q), .22)].reshape(X.shape + (4,))
    g = grid(P, 'STONE', tn, P[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    if mask_fn is not None:
        xc = .5 * (X[:-1, :-1] + X[1:, 1:]); yc = .5 * (Y[:-1, :-1] + Y[1:, 1:])
        keep_faces(g, mask_fn(xc, yc))
    return g

def _asphalt_grid(x0, x1, y0, y1, step=.55, z=.016, mask_fn=None):
    """Dark weathered residential asphalt roadway."""
    xs = np.arange(x0, x1 + 1e-4, step); ys = np.arange(y0, y1 + 1e-4, step)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    P = np.stack([X, Y, np.full_like(X, z)], -1)
    q = P.reshape(-1, 3)
    n1 = fbm(np.c_[q[:, :2] * .42, np.full(len(q), 5.3)], 3, 73)
    c = np.array(hexc('#3f4146')[:3])[None] * (.92 + .10 * n1)[:, None]
    tn = np.c_[np.clip(c, 0, 1), np.full(len(q), .24)].reshape(X.shape + (4,))
    g = grid(P, 'ASPHALT', tn, P[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    if mask_fn is not None:
        xc = .5 * (X[:-1, :-1] + X[1:, 1:]); yc = .5 * (Y[:-1, :-1] + Y[1:, 1:])
        keep_faces(g, mask_fn(xc, yc))
    return g

def _classic_street_lamp(seed=0, h=4.15, power=1.0):
    """Classic black cast-iron residential lantern lamp of Calle Geranio / C. Palangre (Photos 2 & 3)."""
    rng = rng_(seed); g = Geo()
    ic = jitter(rng, hexc('#282b2e', .26), .02, .005)
    # fluted cast base + slim tapered dark column + hexagonal lantern crown
    g.merge(revolve([(.18, -.02), (.18, .05), (.13, .12), (.105, .65), (.082, .72), (.058, h * .55), (.042, h - .28), (.072, h - .22), (.045, h - .18)], 'IRON', ic, 14))
    # hexagonal lantern frame + warm glowing opal core + pointed finial cap
    g.merge(revolve([(.045, h - .18), (.165, h - .02), (.185, h + .28), (.045, h + .32)], 'LAMP', hexc('#fff0d2', .96 * power), 6))
    for k in range(6):
        a = k * TAU / 6
        g.merge(rod(np.array([[math.cos(a) * .165, math.sin(a) * .165, h - .03], [math.cos(a) * .192, math.sin(a) * .192, h + .29]]), .010, 'IRON', ic, 6))
    g.merge(revolve([(.22, h + .27), (.22, h + .31), (.12, h + .42), (.03, h + .48), (.002, h + .56)], 'IRON', ic, 6))
    return g, [light((0, 0, h + .12), 95.0 * power, (1.0, .80, .52), .14)]

def _ped_crossing_sign(seed=0, h=2.55):
    """Spanish blue square pedestrian crossing street sign (Photos 2 & 3)."""
    g = Geo()
    g.merge(rod(np.array([[0, 0, -.02], [0, 0, h]]), .026, 'PAINTMETAL', PC.STEEL, 10, caps=True))
    # blue outer square + white inner triangle silhouette on both +/-X faces
    z0 = h - .28
    g.merge(rbox(.036, .58, .58, .008, 'PAINTMETAL', PC.BLUE, (0, 0, z0)))
    tri = [(-.20, -.16), (.20, -.16), (0.0, .20)]
    g.merge(extrude(tri, .044, 'WHITEWASH', hexc('#f6f4ee', .04), .003), T(0, 0, z0) @ Rz(math.pi / 2))
    # simple dark walker figure inside the triangle (both sides)
    for sx in (-.026, .026):
        g.merge(rbox(.008, .045, .14, .002, 'IRON', hexc('#222428', .2), (sx, 0, z0 - .02)))
        g.merge(rbox(.008, .045, .045, .004, 'IRON', hexc('#222428', .2), (sx, 0, z0 + .085)))
    return g

def _plaque_n2(cx, cy, cz):
    """Crisp ceramic 'N 2' house plaque mounted on Casa Loro's corner wall facing +Y onto Calle Geranio (Photo 1 right!).
    Viewed from +Y looking toward -Y, LEFT on screen is +X and RIGHT on screen is -X."""
    g = Geo(); dk = hexc('#262422', .20); br = hexc('#9c6248', .22)
    # rustic brown ceramic frame + crisp white tile face
    g.merge(rbox(.38, .032, .22, .006, 'BRICK', br, (cx, cy, cz)))
    g.merge(rbox(.32, .038, .16, .004, 'WHITEWASH', hexc('#f6f4ee', .03), (cx, cy + .004, cz)))
    # raised dark 'N' (screen-left = +X) and '2' (screen-right = -X) facing +Y
    yf = cy + .026; d_ = .012
    # 'N' at x = cx + 0.072 (left side when viewed from +Y!)
    nx = cx + .072
    g.merge(rbox(.016, d_, .096, .002, 'IRON', dk, (nx + .028, yf, cz)))     # left stem
    g.merge(rbox(.016, d_, .096, .002, 'IRON', dk, (nx - .028, yf, cz)))     # right stem
    g.merge(bar([[nx + .028, yf, cz + .042], [nx - .028, yf, cz - .042]], .015, d_, 'IRON', dk, .002))
    # '2' at x = cx - 0.068 (right side when viewed from +Y!)
    tx = cx - .068
    g.merge(rbox(.062, d_, .015, .002, 'IRON', dk, (tx, yf, cz + .040)))     # top bar
    g.merge(rbox(.015, d_, .044, .002, 'IRON', dk, (tx - .024, yf, cz + .020)))  # upper-right stem (-X = right!)
    g.merge(rbox(.062, d_, .015, .002, 'IRON', dk, (tx, yf, cz)))            # middle bar
    g.merge(rbox(.015, d_, .044, .002, 'IRON', dk, (tx + .024, yf, cz - .020)))  # lower-left stem (+X = left!)
    g.merge(rbox(.064, d_, .015, .002, 'IRON', dk, (tx, yf, cz - .040)))     # bottom bar
    return g

def _brick_diamond_motif(g, x_wall, yc, z_centers, rng):
    """Signature vertical brick-framed diamond motif (losanghe) on Casa N 2's east gable wall (Photos 1, 2, 3!).
    Wall lies at x = x_wall, motif protrudes gently toward +X into the passage."""
    br_c = hexc('#b47456', .24); peach_in = hexc('#ebd0ae', .08); dk_f = hexc('#383430', .22)
    hw, hh = .96, 1.38                                       # half-width along Y, half-height along Z
    for zc in z_centers:
        # warm sandy-peach inner diamond panel flush against the white gable
        pts_d = np.array([[0, -hw, 0], [0, 0, hh], [0, hw, 0], [0, 0, -hh]])
        V_in = pts_d + np.array([x_wall + .022, yc, zc])
        g.add(V_in, [[0, 1, 2, 3]], 'WHITEWASH', peach_in, None)
        # 4 rustic brown-brick border bars outlining each diamond crisply!
        corners = [
            np.array([x_wall + .034, yc - hw, zc]),
            np.array([x_wall + .034, yc,      zc + hh]),
            np.array([x_wall + .034, yc + hw, zc]),
            np.array([x_wall + .034, yc,      zc - hh]),
        ]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            g.merge(bar([a, b], .055, .14, 'BRICK', jitter(rng, br_c, .04), .008, up=(1, 0, 0)))
        # centered square window with dark frame & warm interior glass inside each diamond (Photo 1!)
        g.merge(rbox(.05, .58, .58, .008, 'BRICK', br_c, (x_wall + .030, yc, zc)))
        g.merge(rbox(.03, .44, .44, .006, 'PAINTMETAL', dk_f, (x_wall + .055, yc, zc)))
        g.merge(rbox(.02, .36, .36, .003, 'GLASS', hexc('#f4c47a', .18), (x_wall + .075, yc, zc)))
    # vertical brick edge strips framing the full vertical diamond column (Photo 1!)
    z_bot, z_top = min(z_centers) - hh, max(z_centers) + hh
    for sy in (-hw - .08, hw + .08):
        g.merge(rbox(.055, .14, z_top - z_bot, .008, 'BRICK', br_c, (x_wall + .030, yc + sy, (z_bot + z_top) * .5)))

def _casa_loro_n2(g, sk, x0, x1, y0, y1, rng):
    """HERO BUILDING: Daniele & Gioia's home — Casa N 2 on Calle Geranio (Photos 1, 2, 3)!
    x = x0..x1 (-41.8..-32.2), y = y0..y1 (8.4..16.0), H = 9.45 m.
    - Street front (y = y1 = 16.0, facing +Y onto Calle Geranio): crisp white ground floor & left stairwell pier with
      white multi-pane square windows; 2nd & 3rd floor projecting warm sandy-peach recessed balcony bands (Photos 2 & 3!).
    - East gable wall (x = x1 = -32.2, facing +X into the pedestrian passage): warm sandy-peach lower dado + brown brick
      band, 3-tier vertical brick-framed diamond windows (losanghe), stepped rustic brick & terracotta-tile utility niche
      at corner, ceramic 'N 2' plaque, and cozy recessed side entry door into the passage!"""
    W_ = x1 - x0; D_ = y1 - y0; XM = (x0 + x1) * .5; YM = (y0 + y1) * .5; H = 9.45
    WH = hexc('#f4f2ec', .02); PEACH = hexc('#e8c39b', .05); PEACH_D = hexc('#e2bc94', .06)
    BRICK_C = hexc('#b47456', .24); TILE_C = hexc('#c46240', .20); FR_W = hexc('#f2f0ea', .05)

    # 1. Main crisp white 3-story residential shell (subdivided for clean Cycles GI bounce)
    g.merge(rbox(W_, D_, H, .016, 'WHITEWASH', WH, (XM, YM, H * .5), sub=(8, 6, 8)))
    # Top parapet coping & recessed flat roof terrace
    g.merge(rbox(W_ + .08, D_ + .08, .12, .010, 'STONE', hexc('#e6e2da', .12), (XM, YM, H + .04)))
    g.merge(rbox(W_ - .36, D_ - .36, .08, .005, 'STONE', hexc('#cfc8be', .18), (XM, YM, H - .26)))

    # 2. STREET FRONT FACING CALLE GERANIO (y = y1 = 16.0, facing +Y, Photos 2 & 3!)
    # Warm sandy-peach projecting balcony volume on 2nd & 3rd floors covering the main right/center 74%
    xb0, xb1 = x0 + .15, x1 - 2.25; XBM = (xb0 + xb1) * .5; BW = xb1 - xb0
    # Solid peach cheek walls + thick sandy-peach balcony slabs & solid front parapets (signature look in Photos 2 & 3!)
    for z_fl in (3.10, 6.20):
        # cantilevered sandy-peach balcony floor + solid waist parapet (depth 0.92 m projecting +Y to y1 + 0.90!)
        g.merge(rbox(BW, .95, 1.08, .014, 'WHITEWASH', PEACH, (XBM, y1 + .44, z_fl + .54), sub=(6, 1, 2)))
        g.merge(rbox(BW + .04, .18, .06, .008, 'STONE', hexc('#e6d4bc', .12), (XBM, y1 + .86, z_fl + 1.10)))
        # side return cheek walls + warm sandy-peach recessed loggia backdrop (strictly OUTSIDE y1 -> zero black bake!)
        for sx in (xb0 + .14, xb1 - .14):
            g.merge(rbox(.26, .88, 3.02, .012, 'WHITEWASH', PEACH, (sx, y1 + .46, z_fl + 1.54), sub=(1, 2, 3)))
        g.merge(rbox(BW, .92, .16, .010, 'WHITEWASH', PEACH_D, (XBM, y1 + .46, z_fl + 3.04), sub=(6, 1, 1)))
        g.merge(rbox(BW - .48, .06, 1.92, .004, 'WHITEWASH', PEACH_D, (XBM, y1 + .09, z_fl + 2.02), sub=(6, 1, 3)))
        # recessed balcony sliding glass doors + dark interior WINDOW pane & crisp white frames (glows warm at blue hour!)
        for dx_w in (xb0 + 1.85, xb1 - 1.85):
            g.merge(rbox(1.52, .05, 1.86, .006, 'WOODPAINT', FR_W, (dx_w, y1 + .13, z_fl + 1.98)))
            g.merge(rbox(1.34, .035, 1.68, .003, 'WINDOW', hexc('#2c323b', .25), (dx_w, y1 + .162, z_fl + 1.98)))
            g.merge(rbox(1.32, .016, 1.66, .002, 'GLASS', hexc('#d8e6f0', .12), (dx_w, y1 + .184, z_fl + 1.98)))
            g.merge(rbox(.048, .032, 1.72, .003, 'WOODPAINT', FR_W, (dx_w, y1 + .192, z_fl + 1.98)))
        # warm balcony loggia light glowing softly onto the sandy-peach terrace at day & blue hour!
        sk.lights.append(light((XBM, y1 + .58, z_fl + 2.75), 36.0, (1.0, .82, .56), .16))
    # Top sandy-peach crowning fascia band above 3rd-floor balcony (Photos 2 & 3!)
    g.merge(rbox(BW + .04, .98, .56, .014, 'WHITEWASH', PEACH, (XBM, y1 + .45, H - .26), sub=(6, 1, 1)))

    # Helper for crisp white multi-pane square window with real dark reflective/glowing WINDOW pane & white cross mullions!
    def _sq_win(wx_, wz_, w_=1.02, h_=1.06):
        g.merge(rbox(w_, .06, h_, .006, 'WOODPAINT', FR_W, (wx_, y1 + .03, wz_)))
        g.merge(rbox(w_ - .14, .032, h_ - .14, .003, 'WINDOW', hexc('#2a313a', .32), (wx_, y1 + .064, wz_)))
        g.merge(rbox(w_ - .16, .014, h_ - .16, .002, 'GLASS', hexc('#d4e2ec', .10), (wx_, y1 + .082, wz_)))
        g.merge(rbox(.038, .028, h_ - .10, .003, 'WOODPAINT', FR_W, (wx_, y1 + .092, wz_)))
        g.merge(rbox(w_ - .10, .028, .038, .003, 'WOODPAINT', FR_W, (wx_, y1 + .092, wz_)))
        g.merge(rbox(w_ + .10, .16, .065, .008, 'STONE', hexc('#e6e2da', .12), (wx_, y1 + .055, wz_ - h_ * .5 - .03)))

    # Crisp white square multi-pane windows on the east vertical stairwell bay (x = x1 - 1.15) & ground floor (Photos 2 & 3!)
    xw_s = x1 - 1.15
    for wz in (1.68, 4.78, 7.82):
        _sq_win(xw_s, wz, .98, 1.04)
    # Ground-floor white windows across the main street bay + warm sandy-peach lower plinth band (Photos 2 & 3!)
    g.merge(rbox(W_ + .06, .08, .72, .010, 'WHITEWASH', PEACH, (XM, y1 + .02, .36)))
    for wx_g in np.linspace(xb0 + 1.05, xb1 - 1.05, 3):
        _sq_win(wx_g, 1.68, 1.04, 1.06)
    # Subtle warm sconce beside corner & ceramic 'N 2' plaque facing Calle Geranio (Photo 1 right!)
    g.merge(_plaque_n2(x1 - .52, y1 + .03, 2.30))
    put_prop(sk, PC.coastal_sconce(72, power=.85), T(x1 - 1.85, y1 + .06, 2.55) @ Rz(math.pi), 'facade')

    # 3. EAST GABLE WALL FACING THE PEDESTRIAN PASSAGE (x = x1, facing +X, Photos 1, 2, 3!)
    # Warm sandy-peach lower dado band (z = 0..2.15 m) topped by slim rustic brown-brick trim stripe (Photo 1 right!)
    g.merge(rbox(.08, D_ + .04, 2.15, .010, 'WHITEWASH', PEACH, (x1 + .02, YM, 1.075), sub=(1, 6, 2)))
    g.merge(rbox(.11, D_ + .06, .16, .008, 'BRICK', BRICK_C, (x1 + .03, YM, 2.18), sub=(1, 6, 1)))
    # SIGNATURE VERTICAL BRICK-FRAMED DIAMOND MOTIF (3 losanghe stacked forward at y = 13.0 so visible from Calle Geranio & passage!)
    _brick_diamond_motif(g, x1, 13.05, (3.65, 6.05, 8.20), rng)
    # STEPPED RUSTIC BRICK & RED TERRACOTTA-TILE UTILITY NICHE right at the front passage corner (Photo 1 right!)
    nx0, ny0 = x1 + .26, y1 - .95
    # decorative triangular brick gable accent rising on the wall right behind the niche (Photo 1 right!)
    tri_br = [(y1 - 1.85, 2.16), (y1 - .02, 2.16), (y1 - .82, 3.35)]
    g.merge(extrude(tri_br, .07, 'BRICK', BRICK_C, .006), T(x1 + .03, 0, 0) @ Rz(math.pi / 2))
    # main brick utility box + lower meter box with little pitched red terracotta-tile mini-roof caps!
    g.merge(rbox(.46, 1.15, 1.38, .014, 'BRICK', BRICK_C, (nx0, ny0 - .15, .69)))
    g.merge(rbox(.05, .72, .56, .006, 'PAINTMETAL', hexc('#d4d2cc', .18), (nx0 + .23, ny0 - .15, .92)))
    g.merge(rbox(.56, 1.24, .12, .010, 'ROOF', TILE_C, (0, 0, 0)), T(nx0 + .03, ny0 - .15, 1.44) @ Ry(.28))
    g.merge(rbox(.46, .62, 1.12, .014, 'BRICK', BRICK_C, (nx0, y1 - .32, .56)))
    g.merge(rbox(.56, .68, .12, .010, 'ROOF', TILE_C, (0, 0, 0)), T(nx0 + .03, y1 - .32, 1.18) @ Ry(.28))
    # Cozy warm passage entry door + glowing porch sconce halfway down the passage (x = x1, y = 11.4)
    g.merge(rbox(.12, 1.16, 2.26, .010, 'WOOD', hexc('#4a301e', .22), (x1 + .02, 10.6, 1.13)))
    g.merge(rbox(.06, .84, .88, .004, 'GLASS', hexc('#f4c47a', .18), (x1 + .075, 10.6, 1.56)))
    put_prop(sk, PC.coastal_sconce(73, power=.88), T(x1 + .08, 12.2, 2.65) @ Rz(math.pi / 2), 'facade')
    sk.lights.append(light((x1 + .95, 11.2, 2.35), 26.0, (1.0, .78, .48), .16))
    # Clean collider for Casa N 2 + front balconies
    col_box(sk, 'hull_stone_p7_casa_n2', (XM, YM + .35, H * .5), (W_ + .35, D_ + .95, H + .4))

def build(hfn=None, seed=77):
    """Returns the Sink for P7 (Calle Geranio & Casa N 2 + west Corralejo neighborhood) in local Corralejo coords."""
    from . import props as PR, plants as P
    rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    WH = hexc('#f4f2ec', .02); PEACH = hexc('#e8c39b', .05); BRICK_C = hexc('#945c44', .26)
    OCHRE_Y = hexc('#dfbb6e', .06); APRICOT = hexc('#dca174', .06)
    roof_flat = dict(type='flat', parapet=.56, t=.24, coping=hexc('#e8e4dc', .12))

    # ------------------------------------------------ 1. CALLE GERANIO STREET, SIDEWALKS, PASSAGE & NEIGHBORHOOD COURTYARD
    # Continuous grey-tiled concrete sidewalks + passage + north residential plaza (x = -52.0..-22.1, y = 4.2..38.4)
    def keep_sw(xc, yc):
        # Leave out P4 El Pescador footprint (x > -33.4 & y > 38.2) and stay inside western Corralejo town plateau
        in_p4 = (xc > -33.4) & (yc > 38.1)
        return (~in_p4) & (yc >= 4.2) & (yc <= 47.0) & (xc >= -52.5) & (xc <= -22.05)

    g.merge(_grey_sidewalk_grid(-52.5, -22.05, 4.2, 47.0, step=.68, z=0.0, mask_fn=keep_sw))
    # South retaining curb skirt separating Calle Geranio neighborhood from P2 western hills/dunes (y = 4.25)
    g.merge(rbox(30.4, .32, .62, .014, 'WHITEWASH', WH, (-37.3, 4.28, .22), sub=(14, 1, 1)))
    g.merge(rbox(30.5, .38, .08, .010, 'STONE', hexc('#d8d2c8', .14), (-37.3, 4.28, .56), sub=(14, 1, 1)))
    col_box(sk, 'hull_stone_p7_muretto_sud', (-37.3, 4.28, .30), (30.6, .42, .68))

    # Asphalt roadway: Calle Geranio (x = -49.5..-22.1, y = 17.85..22.15) + north residential cul-de-sac link
    def in_rd(xc, yc):
        geranio = (xc >= -49.5) & (xc <= -22.05) & (yc >= 17.85) & (yc <= 22.15)
        cross_n = (xc >= -26.8) & (xc <= -22.4) & (yc >= 22.15) & (yc <= 37.8)
        return geranio | cross_n

    g.merge(_asphalt_grid(-49.6, -22.05, 17.75, 37.9, step=.56, z=.016, mask_fn=in_rd))
    # Pale granite kerbs lining Calle Geranio (Photos 1 & 3)
    kerb_c = hexc('#cbc6bc', .20)
    for ky in (17.80, 22.20):
        g.merge(rbox(27.2, .16, .052, .010, 'STONE', kerb_c, (-35.8, ky, .022), sub=(14, 1, 1)))
    # Crisp white zebra crosswalk right at the corner of the ochre-yellow building & Casa N 2 approach (Photo 3!)
    pm_c = hexc('#eceae2', .20)
    for sy_ in np.linspace(18.25, 21.75, 6):
        g.merge(rbox(1.55, .36, .008, .002, 'STONE', pm_c, (-26.0, sy_, .021)))
    g.merge(rbox(.16, 4.20, .008, .002, 'STONE', pm_c, (-24.6, 20.0, .021)))
    # Yellow dashed kerb box along north curb (Photo 3 detail!)
    g.merge(rbox(3.4, .12, .008, .002, 'PAINTMETAL', hexc('#e6be44', .16), (-30.8, 21.85, .021)))
    # Walkable flat colliders across Calle Geranio, passage & west neighborhood
    col_box(sk, 'col_stone_p7_geranio_main', (-37.2, 21.2, -.12), (30.8, 34.4, .24))
    col_box(sk, 'col_stone_p7_west_north', (-43.0, 42.5, -.12), (19.5, 9.5, .24))

    # ------------------------------------------------ 2. HERO: CASA LORO — N 2 CALLE GERANIO (x = -42.2..-32.6, y = 8.4..16.0, Photos 1, 2, 3!)
    _casa_loro_n2(g, sk, -42.2, -32.6, 8.4, 16.0, rng)

    # ------------------------------------------------ 3. CURVED WARM-PEACH PASSAGE WALL + OCHRE-MUSTARD YELLOW CORNER BUILDING (Photos 1, 2, 3!)
    # 3a. Iconic curved warm-peach garden wall with horizontal brown-brick stripe wrapping cleanly from the yellow corner into the passage (Photo 1 left!)
    w_pts = []
    for yy in np.linspace(8.2, 14.3, 8): w_pts.append([-29.65, yy])
    for th in np.linspace(math.pi, math.pi * .5, 9)[1:]:
        w_pts.append([-28.15 + math.cos(th) * 1.50, 14.3 + math.sin(th) * 1.50])
    w_pts.append([-28.00, 15.80])
    w_arr = np.array(w_pts)
    p_3d = np.c_[w_arr, np.zeros(len(w_arr))]
    g.merge(sweep(np.array([(-.12, 0), (.12, 0), (.12, 2.42), (-.12, 2.42)]), p_3d, 'WHITEWASH', PEACH, caps=True))
    g.merge(sweep(np.array([(-.14, 1.56), (.14, 1.56), (.14, 1.76), (-.14, 1.76)]), p_3d, 'BRICK', hexc('#b47456', .24), caps=True))
    g.merge(sweep(np.array([(-.15, 2.40), (.15, 2.40), (.15, 2.48), (-.15, 2.48)]), p_3d, 'STONE', hexc('#e2d4c0', .14), caps=True))
    col_box(sk, 'hull_stone_p7_muro_curvo', (-29.55, 11.4, 1.2), (.42, 7.6, 2.5))

    # 3b. Warm Ochre-Mustard Yellow 3-Story Corner Apartment Building (x = -28.0..-22.6, y = 6.2..15.85, H = 9.60 m, ZERO clip with curved wall!)
    Hy = 9.60; DK_B = hexc('#3b2c22', .20)
    g.merge(rbox(5.4, 9.65, Hy, .016, 'WHITEWASH', OCHRE_Y, (-25.30, 11.02, Hy * .5), sub=(5, 8, 8)))
    g.merge(rbox(5.5, 9.75, .14, .010, 'STONE', hexc('#d6b874', .14), (-25.30, 11.02, Hy + .05)))
    # Crisp white upper facade behind the curved garden wall (matching Photo 1 upper-left white neighbor above peach curved wall!)
    g.merge(rbox(1.70, 7.4, Hy - 2.42, .014, 'WHITEWASH', WH, (-28.80, 11.2, 2.42 + (Hy - 2.42) * .5), sub=(2, 5, 6)))
    # Terracotta-tiled lower plinth + projecting dark-brown mirador bay windows & iron balconies on its east street facade (+X)
    g.merge(rbox(.10, 9.70, 1.35, .010, 'BRICK', hexc('#9e6c52', .24), (-22.58, 11.02, .675)))
    for zb in (3.15, 6.25):
        g.merge(rbox(.72, 3.6, 1.05, .012, 'WHITEWASH', OCHRE_Y, (-22.26, 13.6, zb + .52)))
        g.merge(PC.pipe_rail(np.array([[-22.55, 11.85, zb + 1.05], [-21.94, 11.85, zb + 1.05], [-21.94, 15.35, zb + 1.05], [-22.55, 15.35, zb + 1.05]]), rng, h=.82, every=1.1, tint=DK_B))
        g.merge(rbox(.75, 2.8, 2.45, .012, 'WOOD', DK_B, (-22.25, 8.8, zb + 1.55)))
        g.merge(rbox(.04, 2.4, 1.85, .004, 'GLASS', hexc('#e8bc78', .18), (-21.86, 8.8, zb + 1.62)))
    g.merge(rbox(.04, .46, .24, .006, 'WHITEWASH', WH, (-22.58, 15.65, 2.65)))
    col_box(sk, 'hull_stone_p7_palazzina_gialla', (-26.1, 11.02, Hy * .5), (7.1, 9.9, Hy + .3))

    # 3c. Warm Ochre Inner Courtyard Apartment visible at the back of the passage (Photo 1 red arrow, x = -36.0..-28.8, y = 4.6..8.2)
    g.merge(rbox(7.2, 3.5, 8.8, .016, 'WHITEWASH', hexc('#d8ae68', .08), (-32.4, 6.35, 4.4), sub=(5, 3, 7)))
    for wz in (2.2, 4.9, 7.4):
        g.merge(rbox(.96, .10, 1.12, .008, 'WOOD', DK_B, (-31.1, 8.12, wz)))
        g.merge(rbox(.78, .04, .94, .004, 'GLASS', hexc('#f2be72', .18), (-31.1, 8.16, wz)))
    # Low warm courtyard gate closing the far south end of the passage (Photo 1!)
    g.merge(rbox(2.95, .14, 1.85, .010, 'WHITEWASH', hexc('#deb268', .08), (-31.12, 8.20, .925)))
    col_box(sk, 'hull_stone_p7_corte_sud', (-32.4, 6.35, 4.4), (7.4, 3.8, 9.0))

    # 3d. Clean Canarian West Backing Walls sealing P6 W1, W2 & W3 rear facades (zero touch to approved P6!)
    # W1 rear at x = -21.65 (y = 10.8..17.4, H = 9.45); W2 rear at x = -22.25 (y = 22.6..30.6, H = 9.75); W3 rear at x = -22.25 (y = 30.6..38.35, H = 9.10)
    for rx_, ry0, ry1, rH, rcol, bcol in (
        (-21.68, 10.8, 17.4,  9.45, WH, hexc('#c48042', .12)),
        (-22.26, 22.6, 30.6,  9.75, hexc('#ece4d4', .03), hexc('#46423e', .18)),
        (-22.26, 30.6, 38.35, 9.10, WH, PC.BLUE),
    ):
        rym = (ry0 + ry1) * .5; rlen = ry1 - ry0
        g.merge(rbox(.26, rlen, rH, .014, 'WHITEWASH', rcol, (rx_, rym, rH * .5), sub=(1, 6, 6)))
        g.merge(rbox(.32, rlen + .04, .12, .010, 'PAINTMETAL', bcol, (rx_, rym, 3.32)))
        g.merge(rbox(.32, rlen + .04, .12, .010, 'PAINTMETAL', bcol, (rx_, rym, 6.36)))
        g.merge(rbox(.32, rlen + .06, .10, .010, 'STONE', hexc('#e6e2da', .12), (rx_, rym, rH + .03)))
        for wy_ in np.linspace(ry0 + 1.8, ry1 - 1.8, 2):
            for wz_ in (4.55, 7.45):
                g.merge(rbox(.06, .98, 1.18, .008, 'PAINTMETAL', bcol, (rx_ - .12, wy_, wz_)))
                g.merge(rbox(.03, .80, .98, .004, 'WINDOW', hexc('#2c323b', .25), (rx_ - .155, wy_, wz_)))
                g.merge(rbox(.014, .78, .96, .002, 'GLASS', hexc('#d6e4ee', .10), (rx_ - .175, wy_, wz_)))

    # ------------------------------------------------ 4. WEST CONTINUATION OF CALLE GERANIO: APRICOT APARTMENT & PALMS (Photos 2 & 3!)
    # Warm apricot-terracotta 3-story Canarian apartment block right next to Casa N 2 (x = -50.2..-42.3, y = 8.4..16.0, H = 9.25 m)
    Hap = 9.25
    st_ap = dict(wallmat='WHITEWASH', plaster=APRICOT, plaster2=None, h2=0, damage=.0, band=hexc('#c48056', .10),
                 trim=hexc('#edd8c2', .06), frame=hexc('#4c382a', .18), door=hexc('#4c382a', .18),
                 sur='plaster', sh=None, plinth=0, strings=(), bands=(3.15, 6.25), string_sides=(0, 1, 3))
    fac_ap = {
        0: [
            dict(t='door', x=1.6, w=1.02, h=2.24, sur='plaster', trim=hexc('#c48056', .12)),
            dict(t='win', x=3.9, w=1.12, h=1.22, z=1.55, sw=.14, lit=.42),
            dict(t='win', x=6.1, w=1.12, h=1.22, z=1.55, sw=.14, lit=.35),
            dict(t='win', x=2.0, w=1.18, h=1.28, z=4.38, sw=.14, lit=.58, box=True),
            dict(t='win', x=5.5, w=1.18, h=1.28, z=4.38, sw=.14, lit=.45, box=True),
            dict(t='win', x=2.0, w=1.18, h=1.28, z=7.42, sw=.14, lit=.38, box=True),
            dict(t='win', x=5.5, w=1.18, h=1.28, z=7.42, sw=.14, lit=.50, box=True),
        ],
    }
    TN.building(sk, 'hull_stone_p7_palazzina_pesca', [(-42.3, 16.0), (-50.2, 16.0), (-50.2, 8.4), (-42.3, 8.4)], Hap, st_ap, fac_ap, rng, roof=roof_flat, bead=(0, 1, 2, 3), seed=74, wob=.012)
    # Matching apricot projecting balcony slabs on 2nd & 3rd floor (Photo 2 far right!)
    for zb in (3.15, 6.25):
        g.merge(rbox(3.2, .72, .98, .012, 'WHITEWASH', APRICOT, (-46.5, 16.34, zb + .48)))

    # ------------------------------------------------ 5. NORTH SIDE OF CALLE GERANIO: NEIGHBORHOOD GARDEN, BENCH & WHITE APARTMENTS (Photo 3 right!)
    # Low white courtyard wall & dark green residential fence opposite Casa N 2 (y = 24.15, x = -49.5..-27.2, Photo 3 right!)
    g.merge(rbox(14.0, .24, .95, .012, 'WHITEWASH', WH, (-34.2, 24.22, .475), sub=(8, 1, 1)))
    g.merge(rbox(14.1, .30, .06, .008, 'STONE', hexc('#e2ded6', .14), (-34.2, 24.22, .98)))
    g.merge(PC.pipe_rail(np.array([[-41.1, 24.22, 1.00], [-27.3, 24.22, 1.00]]), rng, h=.78, every=1.6, tint=hexc('#2e5c3e', .16)))
    col_box(sk, 'hull_stone_p7_muretto_nord', (-34.2, 24.22, .85), (14.2, .36, 1.75))

    # Cozy neighborhood seating bench facing Casa Loro N 2 (P7 seat!) + terracotta pots & climbing bougainvillea!
    g.merge(PC.seafront_bench(seed=750), T(-36.6, 23.42, .004) @ Rz(math.pi))
    col_box(sk, 'hull_wood_p7_panchina_casa', (-36.6, 23.42, .45), (1.68, .64, .90))
    for pi_, (px_, py_) in enumerate(((-38.0, 23.48), (-35.2, 23.48), (-31.9, 16.55))):
        g.merge(PR.terracotta_pot('classic', size=.44, seed=755 + pi_), T(px_, py_, .004))
        sh_ = PR.pot_info('classic', .44)['soil_z'] + .004
        pl_ = P.geranium(seed=755 + pi_, color=GERA_COLS[pi_ % len(GERA_COLS)], cascade=True, r=.20)
        add_plant(sk, pl_, T(px_, py_, sh_) @ Rz(float(rng.uniform(0, TAU))))

    # Crisp White 3-Story Canarian Residential Block north of Calle Geranio (x = -49.6..-34.6, y = 27.6..37.2, H = 9.2 m, Photo 3 far right!)
    Hnw = 9.20
    st_nw = dict(wallmat='WHITEWASH', plaster=WH, plaster2=None, h2=0, damage=.0, band=PC.BLUE,
                 trim=hexc('#ece9e2', .04), frame=PC.BLUE_D, door=PC.BLUE_D,
                 sur='plaster', sh=None, plinth=0, strings=(), bands=(3.20, 6.25), string_sides=(0, 1, 3))
    fac_nw = {
        0: [
            dict(t='win', x=2.4, w=1.08, h=1.18, z=1.55, sw=.14, lit=.38),
            dict(t='win', x=6.2, w=1.08, h=1.18, z=1.55, sw=.14, lit=.45),
            dict(t='win', x=10.2, w=1.08, h=1.18, z=1.55, sw=.14, lit=.35),
            dict(t='win', x=2.4, w=1.12, h=1.22, z=4.35, sw=.14, lit=.55, box=True),
            dict(t='win', x=6.2, w=1.12, h=1.22, z=4.35, sw=.14, lit=.42, box=True),
            dict(t='win', x=10.2, w=1.12, h=1.22, z=4.35, sw=.14, lit=.60, box=True),
            dict(t='win', x=2.4, w=1.12, h=1.22, z=7.35, sw=.14, lit=.35, box=True),
            dict(t='win', x=6.2, w=1.12, h=1.22, z=7.35, sw=.14, lit=.48, box=True),
            dict(t='win', x=10.2, w=1.12, h=1.22, z=7.35, sw=.14, lit=.32, box=True),
        ],
    }
    TN.building(sk, 'hull_stone_p7_residenze_nord', [(-49.6, 27.6), (-34.6, 27.6), (-34.6, 37.2), (-49.6, 37.2)], Hnw, st_nw, fac_nw, rng, roof=roof_flat, bead=(0, 1, 2, 3), seed=75, wob=.012)

    # Second neat coastal white house on the NW pocket linking toward P4 El Pescador & Porto Vecchio (x = -46.5..-35.5, y = 39.4..46.4)
    Hnw2 = 6.80
    fac_nw2 = {
        0: [
            dict(t='door', x=2.2, w=1.00, h=2.22, sur='plaster', trim=PC.BLUE),
            dict(t='win', x=5.5, w=1.06, h=1.20, z=1.55, sw=.14, lit=.40),
            dict(t='win', x=8.6, w=1.06, h=1.20, z=1.55, sw=.14, lit=.36),
            dict(t='win', x=2.8, w=1.06, h=1.20, z=4.28, sw=.14, lit=.52, box=True),
            dict(t='win', x=7.4, w=1.06, h=1.20, z=4.28, sw=.14, lit=.44, box=True),
        ],
    }
    TN.building(sk, 'hull_stone_p7_casa_porto_ovest', [(-35.5, 46.4), (-46.5, 46.4), (-46.5, 39.4), (-35.5, 39.4)], Hnw2, st_nw, fac_nw2, rng, roof=roof_flat, bead=(0, 1, 2, 3), seed=76, wob=.012)

    # ------------------------------------------------ 6. STREET LAMPS, CROSSING SIGNS, CANARIAN PALMS & BOUGAINVILLEA
    # 5 Classic black cast-iron street lanterns lining Calle Geranio (Photos 2 & 3!)
    lamp_pts = [
        (-23.2, 16.65, 1.00),      # Yellow corner building beside crosswalk (Photo 3 left!)
        (-32.8, 16.85, 1.05),      # Directly outside Casa Loro N 2 (clear of passage sightline!)
        (-41.8, 16.85, 1.00),      # West side of Casa N 2
        (-36.6, 23.15, .95),       # Beside the seating bench facing Casa N 2
        (-48.6, 23.15, .92),       # West Calle Geranio cul-de-sac
    ]
    for li, (lx, ly, pw) in enumerate(lamp_pts):
        put_prop(sk, _classic_street_lamp(seed=760 + li, h=4.15, power=pw), T(lx, ly, .004), 'lamp')
        col_box(sk, f'hull_iron_p7_lampione_nocam_{li}', (lx, ly, 2.0), (.32, .32, 4.0))

    # 2 Spanish blue pedestrian crossing signs framing the Calle Geranio crosswalk (Photo 3!)
    g.merge(_ped_crossing_sign(seed=770), T(-23.75, 17.25, .004))
    g.merge(_ped_crossing_sign(seed=771), T(-25.15, 22.85, .004))

    # 3 Lush Canarian Date Palms framing the neighborhood garden & west horizon (Photos 2 & 3 background!)
    for pi_, (px_, py_, ph_) in enumerate(((-30.6, 26.8, 7.1), (-50.8, 13.5, 6.8), (-48.8, 25.4, 6.4))):
        g.merge(PC.palm_planter(r=.86, h=.38, seed=780 + pi_), T(px_, py_, .003))
        add_plant(sk, PLC.canarian_palm(seed=780 + pi_, h=ph_, lean=.07, crown_scale=1.00), T(px_, py_, .30))
        col_box(sk, f'hull_stone_p7_palma_{pi_}', (px_, py_, 1.2), (1.65, 1.65, 2.4))

    # Lush pink bougainvillea climbing the north garden wall across from Casa N 2 + coastal agaves in courtyard!
    add_plant(sk, P.climber(2.6, 1.65, seed=785, kind='bougainvillea', start_points=[.25, .75], coverage=.48, density=.90), T(-33.5, 24.08, 0.0) @ Rz(math.pi))
    for ai, (ax, ay) in enumerate(((-29.2, 25.4), (-33.0, 26.2), (-38.8, 25.5))):
        add_plant(sk, P.agave_or_aloe(seed=790 + ai, kind=('agave' if ai != 1 else 'aloe'), r=.42), T(ax, ay, .02) @ Rz(ai * 1.9))

    # Parked bicycle leaning near Casa N 2's wall & warm subtle neighborhood ambience
    g.merge(PR.bicycle(seed=795, lean=.15, color='#2c64a8', basket=True), T(-34.2, 16.52, .004) @ Rz(.08))

    sk.spots['casa_n2'] = np.array([-34.6, 19.6, .02])
    sk.spots['passaggio'] = np.array([-31.0, 16.4, .02])
    sk.spots['incrocio'] = np.array([-25.2, 20.0, .02])
    return sk
