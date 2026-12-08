# -*- coding: utf-8 -*-
"""Palestra Juvenia (Roma · Via Ischia di Castro, since 1970) on plateau `riserva_2` (right beside La Mangiatoia on `riserva_1`).
Built to 10/10 La Piazza (`piazza.glb`) artisanal & Cycles lighting standard:
1. Via Ischia di Castro (x = +1.0..+6.8, y = -26..+26): weathered FBM asphalt, travertine curbs, storm drains,
   zebra crosswalk + blue Italian pedestrian signs, streetlights, overhead wires & dappled Roman greenery.
2. East side (x = +7.4..+24.5):
   - Large sunlit Parking Lot (y = -24.5..+6.0) with open dark-green iron sliding gate & wooden slats,
     red-white barriers, chain-link fence, 10 sculpted 3D parked cars, cypresses/pines & 2 Roman brick palazzine.
   - 1 small multi-sport court + 2 Synthetic-Turf Soccer Fields (y = +6.8..+25.4) with white goals, cages & LED floodlights.
3. North-West (x = -21.2..-1.0, y = +15.0..+25.4): 4 Panoramic 3D Padel Courts (2 green + 2 blue with glass walls & lights).
4. Palestra Juvenia Complex (x = -24.4..-0.35, y = -16.5..+14.0):
   - Rustic tuff/brick retaining wall + dense photinia/laurel hedges + 2 iconic Phoenix palms.
   - Red-arrow path: crosswalk -> 4 concrete steps (smooth walkable ramp up to z = 0.64 m) -> turn RIGHT along 20.5 m
     landscaped walkway parallel to the street -> turn LEFT through automatic glass entrance doors.
   - Lobby (z = 0.64 m, satin light-gray resin floor, warm wood ceiling + steel trusses + silver air ducts):
     4 m ahead -> Reception desk -> 2 stainless tripod turnstiles -> 10 m open hall with burlap-sack citrus tree &
     '#juveniafriends' window -> Hero 'Juvenia Since 1970' tiled bar counter with warm golden backlit wood soffit,
     3 hanging dark-gray conical lamps, espresso machine, tiered pastry stand & pineapple -> 4 café tables + tall chilled
     beverage fridge on the right!
   - Turn LEFT into the 19.2 m corridor (3.0 m wide): on the right (West) wall, Spogliatoio Donne first then attached
     Spogliatoio Uomini; on the left (East), sleek dark-framed glass overlooking the sunlit Sala Pesi with wide open passages.
   - Cathedral-like Sala Pesi (11.8 m x 20.8 m) under curved teal corrugated metal barrel-vault roof & massive honey-oak
     glulam timber beams: warm honey parquet floor, Technogym bikes, treadmills, ellipticals, Concept2 RowErgs, brown-leather
     weight machines, dumbbell rack & bench, matte charcoal rubber Functional/CrossFit rig zone, ceiling fans, sports TVs,
     beam banners, continuous East garden windows & sculpted white Strelitzia ceramic planters!
Authored flat in `L.RESERVED['riserva_2']`, bent onto the planet by `build_juvenia.py`."""
import math
import numpy as np
from .core import *
from . import (
    arch as A,
    town as TN,
    signs_juvenia as SJ,
    roma_vehicles as RV,
    juvenia_props as JP,
    roma_mangiatoia as RM,
    props_street as PST,
    props_lights as PLG,
    props_pots as PP,
    plants as PLNT,
    plants_trees2 as PT2,
    plants_canarie as PCAN,
    plants_pots as PLP,
    plants_climb as PCOB,
)
from .props_util import light, rng_, rbox, mulc, bar, rod, revolve, torus, age
from .lungomare import col_mesh, col_box, add_plant, put_prop


def _clean_wall(w, d, h, cx, cy, cz, ext_side='none', sub=(4, 1, 4), tint_in='#f3f0e8', tint_out='#e8dfd0'):
    """Subdivided wall using clean zero-damage indoor plaster (alpha=0.0) and optional weathered exterior patina."""
    g = Geo()
    if ext_side == 'none':
        g.merge(rbox(w, d, h, 0.008, 'PLASTER', hexc(tint_in, 0.0), (cx, cy, cz), sub=sub))
        return g
    g.merge(rbox(w, d, h, 0.008, 'PLASTER', hexc(tint_in, 0.0), (cx, cy, cz), sub=sub))
    # Thin weathered exterior stucco skin strictly on outside face
    if ext_side == '+x':
        g.merge(rbox(0.03, d, h, 0.004, 'PLASTER', hexc(tint_out, 0.14), (cx + w * 0.5 + 0.01, cy, cz), sub=(1, max(2, sub[1]), sub[2])))
    elif ext_side == '-x':
        g.merge(rbox(0.03, d, h, 0.004, 'PLASTER', hexc(tint_out, 0.14), (cx - w * 0.5 - 0.01, cy, cz), sub=(1, max(2, sub[1]), sub[2])))
    elif ext_side == '+y':
        g.merge(rbox(w, 0.03, h, 0.004, 'PLASTER', hexc(tint_out, 0.14), (cx, cy + d * 0.5 + 0.01, cz), sub=(max(2, sub[0]), 1, sub[2])))
    elif ext_side == '-y':
        g.merge(rbox(w, 0.03, h, 0.004, 'PLASTER', hexc(tint_out, 0.14), (cx, cy - d * 0.5 - 0.01, cz), sub=(max(2, sub[0]), 1, sub[2])))
    return g


def _parquet_floor(sk, x0, x1, y0, y1, z0, rng):
    """Warm honey-varnished oak hardwood parquet floor (exact Photo 1!) — clean level beveled strips, zero black gaps."""
    # Warm golden-oak base sheet just 2 mm below plank tops so zero dark void shows
    nx, ny = max(10, int((x1 - x0) * 1.4)), max(14, int((y1 - y0) * 1.4))
    Xs, Ys = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij')
    Ps = np.stack([Xs, Ys, np.full_like(Xs, z0 - 0.002)], -1)
    sk.g.merge(grid(Ps, 'WOOD', hexc('#a66c34', 0.08), 'arc').facing(np.array([0, 0, 1.0])))
    # Luminous honey-amber hardwood plank strips running N-S (exact Photo 1 warm varnished parquet!)
    pal = [hexc(c, 0.05) for c in ('#da9c52', '#ce8e46', '#e2a65c', '#c4843e', '#d6984e', '#cf9048')]
    pw = 0.30
    pl = 1.95
    xs = np.arange(x0, x1 - 0.04, pw)
    for ix, px in enumerate(xs):
        w_ = min(pw - 0.004, x1 - px)
        y_off = (ix % 3) * (pl * 0.34)
        py = y0 - y_off
        while py < y1 - 0.04:
            ya = max(y0, py)
            yb = min(y1, py + pl - 0.004)
            if yb - ya > 0.12:
                c = jitter(rng, pal[int(rng.integers(len(pal)))], 0.025)
                sk.g.merge(rbox(w_, yb - ya, 0.008, 0.0018, 'WOOD', c, (px + w_ * 0.5, (ya + yb) * 0.5, z0), sub=(1, max(1, int((yb - ya) / 0.9)), 1)))
            py += pl


def _chain_link_fence(g, p0, p1, h=2.15, post_step=2.5, col_hex='#2d5438'):
    """Galvanized/green tubular fence with posts, top/mid/bottom rails & translucent mesh panel."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    if L < 0.2:
        return
    u = (p1 - p0) / L
    ang = math.atan2(u[1], u[0])
    fc = hexc(col_hex, 0.16)
    n_p = max(2, int(round(L / post_step)) + 1)
    for t in np.linspace(0, 1, n_p):
        q = p0 + (p1 - p0) * t
        g.merge(rod([[q[0], q[1], q[2]], [q[0], q[1], q[2] + h]], 0.028, 'IRON', fc, 6))
    for rz in (0.14, h * 0.52, h - 0.04):
        g.merge(rod([[p0[0], p0[1], p0[2] + rz], [p1[0], p1[1], p1[2] + rz]], 0.018, 'IRON', fc, 6))
    mid = (p0 + p1) * 0.5
    g.merge(rbox(L, 0.014, h - 0.16, 0.002, 'GLASS', hexc('#586a5e', 0.16), (0, 0, 0)), T(mid[0], mid[1], mid[2] + h * 0.52) @ Rz(ang))


def build(seed=1970):
    sk = TN.Sink()
    rng = rng_(seed)
    rects = SJ.rects()

    iron_dk = hexc('#22262c', 0.16)
    teal_roof = hexc('#1d6b6d', 0.14)
    teal_dark = hexc('#165458', 0.16)
    oak_beam = hexc('#d29a54', 0.08)
    oak_ceil = hexc('#b4783e', 0.10)
    resin_fl = hexc('#d0d6dc', 0.04)
    trav_c = hexc('#dfd6c4', 0.16)

    # ================================================================
    # 1. BASE GROUND APRON + VIA ISCHIA DI CASTRO (x = +1.0..+6.8, y = -26..+26)
    # ================================================================
    # Subtle landscaped ground apron covering the flat riserva_2 square (z = -0.02) so zero cracks against terrain
    Xg, Yg = np.meshgrid(np.linspace(-26.5, 26.5, 28), np.linspace(-26.5, 26.5, 28), indexing='ij')
    Pg = np.stack([Xg, Yg, np.full_like(Xg, -0.02)], -1)
    sk.g.merge(grid(Pg, 'GROUND', hexc('#687450', 0.35), 'arc').facing(np.array([0, 0, 1.0])))

    # Via Ischia di Castro weathered Roman asphalt (x = +1.0..+6.8, y = -26.0..+26.0)
    xr, yr = np.linspace(1.0, 6.8, 12), np.linspace(-26.0, 26.0, 42)
    Xr, Yr = np.meshgrid(xr, yr, indexing='ij')
    Zr = 0.018 * (1.0 - ((Xr - 3.9) / 2.9) ** 2) + 0.004 * np.sin(Yr * 0.55)
    Pr = np.stack([Xr, Yr, Zr], -1)
    asph_g = grid(Pr, 'ASPHALT', hexc('#44484e', 0.14), 'arc').facing(np.array([0, 0, 1.0]))
    sk.g.merge(age(asph_g, 811, 0.05, wl=0.35, z0=-0.1, z1=0.2, dirt=0.22, dark=0.14))

    # Subtle weathered white road edge lines & dashed centerline
    for ex_l in (1.28, 6.52):
        sk.g.merge(rbox(0.11, 51.2, 0.006, 0.002, 'WHITEWASH', hexc('#d8d6ce', 0.18), (ex_l, 0.0, 0.008), sub=(1, 24, 1)))
    for yc in np.arange(-24.0, 24.5, 3.6):
        if -14.2 < yc < -9.2:
            continue
        sk.g.merge(rbox(0.11, 1.65, 0.006, 0.002, 'WHITEWASH', hexc('#d8d6ce', 0.18), (3.90, yc, 0.022)))

    # Zebra crosswalk right between Parking Gate & 4 Entrance Steps (y = -13.0..-10.2, exact Photo 4!)
    for ix_z, xz in enumerate(np.linspace(1.48, 6.32, 7)):
        sk.g.merge(rbox(0.42, 2.55, 0.008, 0.003, 'WHITEWASH', hexc('#eceae2', 0.14), (xz, -11.60, 0.022)))

    # West sidewalk (x = -0.35..+1.0) & continuous East curb/apron sealing road-to-parking seamlessly (x = +6.75..+7.55)!
    Xs_w, Ys_w = np.meshgrid(np.linspace(-0.35, 1.02, 4), np.linspace(-26.0, 26.0, 36), indexing='ij')
    sk.g.merge(grid(np.stack([Xs_w, Ys_w, np.full_like(Xs_w, 0.085)], -1), 'STONEFINE', hexc('#b6b2a8', 0.18), 'arc').facing(np.array([0, 0, 1.0])))
    Xs_e, Ys_e = np.meshgrid(np.linspace(6.72, 7.58, 4), np.linspace(-26.0, 26.0, 36), indexing='ij')
    sk.g.merge(grid(np.stack([Xs_e, Ys_e, np.full_like(Xs_e, 0.032)], -1), 'STONEFINE', hexc('#b8b2a6', 0.18), 'arc').facing(np.array([0, 0, 1.0])))
    for yk in np.arange(-25.5, 25.5, 1.12):
        if -13.0 < yk < -10.2:  # dropped curb right at crosswalk!
            continue
        sk.g.merge(rbox(0.18, 1.08, 0.11, 0.012, 'STONE', jitter(rng, trav_c, 0.03), (0.96, yk + 0.54, 0.055)))
        sk.g.merge(rbox(0.18, 1.08, 0.11, 0.012, 'STONE', jitter(rng, trav_c, 0.03), (6.84, yk + 0.54, 0.055)))
    # Cast-iron roadside storm drains along curbs
    for yd in (-19.0, -5.5, 8.0, 19.5):
        sk.g.merge(rbox(0.36, 0.52, 0.014, 0.004, 'IRON', iron_dk, (1.22, yd, 0.010)))
        sk.g.merge(rbox(0.36, 0.52, 0.014, 0.004, 'IRON', iron_dk, (6.58, yd, 0.010)))

    # Official Italian blue crosswalk signs on BOTH sides of Via Ischia di Castro (exact Photo 2, 3, 4!)
    for sx_p, sy_p, rot_p in ((0.42, -9.55, 0.0), (7.18, -9.75, math.pi)):
        sk.g.merge(rod([[sx_p, sy_p, 0.08], [sx_p, sy_p, 2.38]], 0.028, 'METAL', hexc('#aeb4ba', 0.14), 8))
        sg = Geo()
        sg.merge(rbox(0.56, 0.025, 0.56, 0.006, 'METAL', hexc('#c4cacf', 0.12), (0, 0, 0)))
        JP.sign_quad(sg, [-0.26, -0.015, -0.26], [0.26, -0.015, -0.26], [0.26, -0.015, 0.26], [-0.26, -0.015, 0.26], rects['crosswalk_sign'])
        JP.sign_quad(sg, [0.26, 0.015, -0.26], [-0.26, 0.015, -0.26], [-0.26, 0.015, 0.26], [0.26, 0.015, 0.26], rects['crosswalk_sign'])
        sk.g.merge(sg, T(sx_p, sy_p, 2.24) @ Rz(rot_p))

    # Streetlights along Via Ischia di Castro (dark green poles matching Photo 2 & 3!)
    for sl_y in (-18.5, -8.8, 3.5, 16.5):
        sk.g.merge(rod([[7.08, sl_y, 0.08], [7.08, sl_y, 5.45]], 0.055, 'IRON', hexc('#204832', 0.18), 8))
        sk.g.merge(rod([[7.08, sl_y, 5.40], [5.85, sl_y, 5.62]], 0.036, 'IRON', hexc('#204832', 0.18), 6))
        sk.g.merge(rbox(0.48, 0.22, 0.10, 0.012, 'IRON', iron_dk, (5.72, sl_y, 5.62)))
        sk.g.merge(rbox(0.36, 0.16, 0.03, 0.004, 'LAMP', hexc('#ffe4b4', 1.55), (5.72, sl_y, 5.56)))
        sk.lights.append(light((5.45, sl_y, 5.15), 145.0, hexc('#ffdca6')[:3], 0.35))

    # Subdivided curved walkable collider covering the full road, parking lot & east/north grounds (ZERO sphere chord sag!)
    Xc_s, Yc_s = np.meshgrid(np.linspace(-2.0, 24.5, 16), np.linspace(-26.2, 26.2, 26), indexing='ij')
    col_mesh(sk, 'col_stone_juv_street_base', grid(np.stack([Xc_s, Yc_s, np.full_like(Xc_s, 0.02)], -1), 'STONE', WHITE).facing(np.array([0, 0, 1.0])))

    # ================================================================
    # 2. EAST SIDE: GRANDE PARCHEGGIO (x = +7.4..+22.6, y = -24.5..+6.0) + CAMPI DA CALCIO
    # ================================================================
    # Sunlit compacted gray-beige parking lot pavement (exact Photo 3 & Photo 7!)
    Xp, Yp = np.meshgrid(np.linspace(7.35, 22.6, 16), np.linspace(-24.5, 6.2, 24), indexing='ij')
    sk.g.merge(grid(np.stack([Xp, Yp, np.full_like(Xp, 0.025)], -1), 'STONEFINE', hexc('#bab4a8', 0.20), 'arc').facing(np.array([0, 0, 1.0])))
    # Faint painted parking stall lines
    for py_l in np.arange(-22.5, 4.5, 2.75):
        sk.g.merge(rbox(4.4, 0.09, 0.006, 0.002, 'WHITEWASH', hexc('#e2ded4', 0.22), (19.6, py_l, 0.032)))
        if py_l > -18.0 and not (-14.0 < py_l < -7.5):
            sk.g.merge(rbox(4.4, 0.09, 0.006, 0.002, 'WHITEWASH', hexc('#e2ded4', 0.22), (11.2, py_l, 0.032)))

    # Chain-link fence along Via Ischia di Castro bordering the parking lot (with wide open entrance at y = -13.4..-8.4!)
    _chain_link_fence(sk.g, [7.45, -24.5, 0.04], [7.45, -13.4, 0.04], h=2.05)
    _chain_link_fence(sk.g, [7.45, -8.4, 0.04],  [7.45, 6.2, 0.04],   h=2.05)
    # HERO OPEN DARK-GREEN IRON SLIDING GATE WITH VERTICAL WOODEN SLATS (exact Photo 3!)
    gate_g = Geo()
    g_green = hexc('#1e5c34', 0.16)
    g_wood = hexc('#7c5a3c', 0.18)
    gate_g.merge(rbox(0.08, 4.40, 0.08, 0.01, 'IRON', g_green, (0.0, 0.0, 0.18)))
    gate_g.merge(rbox(0.08, 4.40, 0.08, 0.01, 'IRON', g_green, (0.0, 0.0, 1.02)))
    gate_g.merge(rbox(0.08, 4.40, 0.08, 0.01, 'IRON', g_green, (0.0, 0.0, 1.88)))
    for sy_g in (-2.16, 0.0, 2.16):
        gate_g.merge(rbox(0.08, 0.08, 1.88, 0.01, 'IRON', g_green, (0.0, sy_g, 1.02)))
    for sl_y in np.linspace(-2.02, 2.02, 22):
        gate_g.merge(rbox(0.032, 0.11, 1.62, 0.005, 'WOOD', jitter(rng, g_wood, 0.03), (0.0, sl_y, 1.02)))
    # Gate slid open along the north side of the driveway + parking sign!
    sk.g.merge(gate_g, T(7.72, -6.10, 0.04))
    # Red-and-white tubular pedestrian barriers & wooden slatted trash bin right at parking mouth (exact Photo 3!)
    for bx_b, by_b in ((8.65, -13.1), (10.55, -13.1), (8.65, -8.7)):
        sk.g.merge(rod([[bx_b - 0.55, by_b, 0.04], [bx_b - 0.55, by_b, 0.92], [bx_b + 0.55, by_b, 0.92], [bx_b + 0.55, by_b, 0.04]], 0.024, 'PAINTMETAL', hexc('#f2f0ea', 0.08), 6))
        sk.g.merge(rod([[bx_b - 0.55, by_b, 0.50], [bx_b + 0.55, by_b, 0.50]], 0.022, 'PAINTMETAL', hexc('#cc2c2c', 0.08), 6))
    sk.g.merge(revolve([(0.005, 0.0), (0.24, 0.0), (0.26, 0.72), (0.23, 0.72), (0.21, 0.04)], 'WOOD', g_wood, 14), T(7.95, -13.75, 0.04))
    # 'P JUVENIA' parking sign pole
    sk.g.merge(rod([[7.85, -7.85, 0.04], [7.85, -7.85, 2.65]], 0.032, 'IRON', g_green, 8))
    psg = Geo()
    psg.merge(rbox(0.03, 0.62, 0.62, 0.006, 'METAL', hexc('#c4cacf', 0.12), (0, 0, 0)))
    JP.sign_quad(psg, [-0.018, 0.29, -0.29], [-0.018, -0.29, -0.29], [-0.018, -0.29, 0.29], [-0.018, 0.29, 0.29], rects['parking_sign'])
    sk.g.merge(psg, T(7.85, -7.85, 2.48))

    # 10 SCULPTED 3D PARKED CARS inside the big parking lot (matching Photo 3 colors: red SUV, dark gray, navy, silver, white!)
    parked_cars = [
        (10.8, -5.8,  math.pi,       '#c4262e', 'suv',   101),  # red SUV near gate (exact Photo 3!)
        (10.8, -2.6,  math.pi,       '#2e384e', 'sedan', 102),  # dark navy car beside red SUV
        (10.8,  0.8,  math.pi,       '#4a4e54', 'suv',   103),  # charcoal crossover
        (10.8,  3.8,  math.pi,       '#dad8d0', 'sedan', 104),  # pearl white compact
        (11.0, -16.8, math.pi,       '#505860', 'suv',   105),  # dark grey C-HR (Photo 3!)
        (11.0, -20.2, math.pi,       '#aeb6be', 'sedan', 106),  # silver sedan
        (19.6, -18.5, 0.0,           '#8c242c', 'sedan', 107),
        (19.6, -12.0, 0.0,           '#2c4460', 'hatch', 108),
        (19.6, -5.5,  0.0,           '#dcdad2', 'hatch', 109),
        (19.6,  2.2,  0.0,           '#586064', 'sedan', 110),
    ]
    for ci, (cx, cy, rot_c, col_c, style_c, sd_c) in enumerate(parked_cars):
        sk.g.merge(RV.roman_car(body_hex=col_c, kind=style_c, seed=sd_c), T(cx, cy, 0.028) @ Rz(rot_c))
        col_box(sk, f'hull_stone_juv_nocam_car_{ci}', (cx, cy, 0.72), (4.15, 1.85, 1.45))

    # Small yellow/green multi-sport court + 2 SYNTHETIC-TURF SOCCER FIELDS (North-East, x = +8.2..+21.8, y = +6.8..+25.4!)
    sk.g.merge(rbox(12.4, 3.0, 0.05, 0.004, 'FABRIC', hexc('#b8a444', 0.16), (14.8, 8.2, 0.022), sub=(4, 1, 1)))
    sk.g.merge(JP.soccer_field(rng, w=12.6, d=6.8), T(14.9, 13.8, 0.02))
    sk.g.merge(JP.soccer_field(rng, w=12.6, d=6.8), T(14.9, 21.4, 0.02))
    # Crisp 'CAMPI DA CALCIO' banner along Via Ischia di Castro fence
    cal_b = Geo()
    cal_b.merge(rbox(0.05, 3.20, 0.88, 0.008, 'IRON', iron_dk, (0, 0, 0)))
    JP.sign_quad(cal_b, [-0.03, 1.56, -0.41], [-0.03, -1.56, -0.41], [-0.03, -1.56, 0.41], [-0.03, 1.56, 0.41], rects['calcio_sign'])
    sk.g.merge(cal_b, T(8.45, 13.8, 2.35))
    col_box(sk, 'hull_stone_juv_nocam_calcio', (14.9, 17.6, 1.8), (12.8, 14.6, 3.6))

    # 2 Terracotta-brick Roman palazzine behind the trees on the East side of the parking lot (exact Photo 3!)
    RM._roman_palazzina(sk, 26.2, -16.5, 0.0, 6.2, 11.5, floors=3, wall_hex='#c66d4e', brick_trim=True, shop_ground=False, pergola=True, seed=301)
    RM._roman_palazzina(sk, 26.2, -2.5,  0.0, 6.2, 11.5, floors=3, wall_hex='#d49268', brick_trim=False, shop_ground=False, pergola=True, seed=302)

    # ================================================================
    # 3. NORTH-WEST: 4 PANORAMIC 3D PADEL COURTS (JUVENIA PADEL, x = -21.2..-1.0, y = +15.0..+25.4)
    # ================================================================
    # Paved padel plaza ground
    Xp_d, Yp_d = np.meshgrid(np.linspace(-22.2, -0.5, 14), np.linspace(14.4, 26.0, 10), indexing='ij')
    sk.g.merge(grid(np.stack([Xp_d, Yp_d, np.full_like(Xp_d, 0.04)], -1), 'STONEFINE', hexc('#c4beb2', 0.18), 'arc').facing(np.array([0, 0, 1.0])))
    # 2 Green padel courts (South row, exact Photo 7!) + 2 Blue panoramic padel courts (North row!)
    sk.g.merge(JP.padel_court(rng, w=9.0, d=4.6, surface='green'), T(-15.6, 17.4, 0.04))
    sk.g.merge(JP.padel_court(rng, w=9.0, d=4.6, surface='green'), T(-5.8,  17.4, 0.04))
    sk.g.merge(JP.padel_court(rng, w=9.0, d=4.6, surface='blue'),  T(-15.6, 22.8, 0.04))
    sk.g.merge(JP.padel_court(rng, w=9.0, d=4.6, surface='blue'),  T(-5.8,  22.8, 0.04))
    # Crisp 'JUVENIA PADEL' sign facing Via Ischia di Castro
    pad_b = Geo()
    pad_b.merge(rbox(0.05, 3.00, 0.84, 0.008, 'IRON', iron_dk, (0, 0, 0)))
    JP.sign_quad(pad_b, [0.03, -1.46, -0.39], [0.03, 1.46, -0.39], [0.03, 1.46, 0.39], [0.03, -1.46, 0.39], rects['padel_sign'])
    sk.g.merge(pad_b, T(-1.15, 20.1, 2.35))
    col_box(sk, 'hull_stone_juv_nocam_padel', (-10.7, 20.1, 1.8), (19.6, 10.6, 3.6))

    # ================================================================
    # 4. PALESTRA JUVENIA — EXTERIOR BOUNDARY, 4 STEPS & 20.5 m GARDEN WALKWAY!
    # ================================================================
    Z_FL = 0.64  # Elevated gym terrace & interior floor level (+4 concrete steps from street z = 0.0!)
    # Rustic Roman tuff/brick retaining wall along Via Ischia di Castro (x = -0.35, gap at steps y = -12.9..-10.3!)
    for wy0, wy1 in ((-16.6, -12.9), (-10.3, 14.2)):
        sk.g.merge(rbox(0.38, wy1 - wy0, 0.92, 0.018, 'RUBBLE', hexc('#9c7b5c', 0.24),
                        (-0.35, (wy0 + wy1) * 0.5, 0.46), sub=(1, max(3, int((wy1 - wy0) * 0.8)), 2)))
        sk.g.merge(rbox(0.46, wy1 - wy0 + 0.04, 0.075, 0.012, 'STONE', trav_c,
                        (-0.35, (wy0 + wy1) * 0.5, 0.94), sub=(1, max(3, int((wy1 - wy0) * 0.8)), 1)))
        # Dense lush Roman photinia/laurel hedges atop the retaining wall (ultra-dense foliage, zero dark box peek!)
        RM._laurel_hedge_block(sk, -0.66, -0.16, wy0 + 0.20, wy1 - 0.20, 0.96, 2.22, rng, seed=int(wy0 + 50), dense=1.75)
        col_box(sk, f'hull_stone_juv_retwall_{int(wy0+30)}', (-0.35, (wy0 + wy1) * 0.5, 1.05), (0.58, wy1 - wy0, 2.1))

    # 4 WIDE SUNLIT CONCRETE ENTRANCE STEPS (x = -1.65..-0.35, y = -12.9..-10.3, z = 0.00 -> 0.64 m, EXACT PHOTO 4!)
    for ks in range(4):
        sx_st = -0.52 - ks * 0.34
        sz_st = (ks + 1) * 0.16
        sk.g.merge(rbox(0.36, 2.58, sz_st, 0.012, 'STONE', hexc('#d8d4ca', 0.14), (sx_st, -11.60, sz_st * 0.5)))
        sk.g.merge(rbox(0.38, 2.60, 0.025, 0.006, 'STONE', hexc('#e8e4da', 0.10), (sx_st, -11.60, sz_st)))
    sk.lights.append(light((-0.95, -11.60, 1.85), 42.0, hexc('#fff6e8')[:3], 0.35))
    # Open dark-green iron gate leaves + green tubular handrail on the right of the 4 steps (exact Photo 4!)
    g_grn = hexc('#1e5232', 0.18)
    sk.g.merge(rod([[-0.38, -10.42, 0.95], [-1.75, -10.42, 1.56]], 0.024, 'IRON', g_grn, 8))
    for rx_h, rz_h in ((-0.45, 0.16), (-1.08, 0.44), (-1.70, 0.64)):
        sk.g.merge(rod([[rx_h, -10.42, rz_h], [rx_h, -10.42, rz_h + 0.88]], 0.020, 'IRON', g_grn, 6))
    # Smooth walkable ramp collider across the 4 steps so Gioia walks up seamlessly!
    st_pts = np.array([
        [-0.25, -12.95, 0.04], [-0.25, -10.25, 0.04],
        [-1.78, -10.25, Z_FL], [-1.78, -12.95, Z_FL],
    ])
    col_mesh(sk, 'col_stone_juv_steps_ramp', grid(st_pts.reshape(2, 2, 3), 'STONE', WHITE).facing(np.array([0.4, 0, 1.0])))

    # Trimmed dark-green hedge straight ahead at top of the 4 steps (forcing turn RIGHT/North, exact Photo 4!)
    RM._laurel_hedge_block(sk, -3.66, -3.26, -12.8, -10.2, Z_FL, Z_FL + 1.22, rng, seed=79, dense=1.75)

    # 20.5 m Landscaped Stone Garden Walkway parallel to Via Ischia di Castro (x = -3.80..-0.65, y = -13.2..+11.2, z = Z_FL!)
    Xw_g, Yw_g = np.meshgrid(np.linspace(-3.82, -0.55, 6), np.linspace(-13.6, 12.2, 28), indexing='ij')
    sk.g.merge(grid(np.stack([Xw_g, Yw_g, np.full_like(Xw_g, Z_FL)], -1), 'STONE', hexc('#d6d0c4', 0.14), 'arc').facing(np.array([0, 0, 1.0])))
    # Raised garden planter beds lining the walkway with warm bollard path lights!
    for y_bol in (-8.5, -3.5, 1.5, 6.2):
        sk.g.merge(revolve([(0.005, 0.0), (0.065, 0.0), (0.065, 0.56), (0.055, 0.68), (0.005, 0.70)], 'IRON', iron_dk, 10), T(-1.05, y_bol, Z_FL))
        sk.g.merge(revolve([(0.005, 0.54), (0.062, 0.54), (0.062, 0.65), (0.005, 0.65)], 'LAMP', hexc('#ffe4a8', 1.35), 10), T(-1.05, y_bol, Z_FL))
        sk.lights.append(light((-1.45, y_bol, Z_FL + 0.85), 32.0, hexc('#ffe4b4')[:3], 0.25))

    # 2 ICONIC LARGE PHOENIX PALMS (South beside steps & North beside main entrance, exact Photo 4, 7, 8!)
    add_plant(sk, PCAN.canarian_palm(seed=71, h=4.8), T(-2.10, -14.8, Z_FL))
    add_plant(sk, PCAN.canarian_palm(seed=72, h=5.2), T(-1.85,  12.4, Z_FL))

    # Subdivided curved elevated walkable floor collider spanning the entire Palestra Juvenia footprint (ZERO chord sag!)
    Xc_g, Yc_g = np.meshgrid(np.linspace(-24.8, -1.60, 18), np.linspace(-14.6, 14.0, 22), indexing='ij')
    col_mesh(sk, 'col_stone_juv_gym_floor', grid(np.stack([Xc_g, Yc_g, np.full_like(Xc_g, Z_FL)], -1), 'STONE', WHITE).facing(np.array([0, 0, 1.0])))

    # ================================================================
    # 5. PALESTRA JUVENIA — LOBBY, RECEPTION, 2 TORNELLI, OPEN BAR 'JUVENIA SINCE 1970', FRIDGE & TABLES
    #    (x = -24.4..-3.8, y = +6.4..+13.8, z = Z_FL = 0.64 m)
    # ================================================================
    LB_X0, LB_X1 = -24.4, -3.8
    LB_Y0, LB_Y1 = 6.4, 13.8
    WH_LB = 3.85  # Lobby ceiling height above Z_FL

    # Smooth satin light-gray epoxy resin floor across Lobby (CERAMIC = smooth modern sheen, ZERO paving cracks, exact Photo 9!)
    Xlf, Ylf = np.meshgrid(np.linspace(LB_X0 + 0.08, LB_X1 + 0.05, 22), np.linspace(LB_Y0 - 0.05, LB_Y1 - 0.08, 10), indexing='ij')
    sk.g.merge(grid(np.stack([Xlf, Ylf, np.full_like(Xlf, Z_FL + 0.005)], -1), 'CERAMIC', resin_fl, 'arc').facing(np.array([0, 0, 1.0])))

    # Lobby Perimeter Walls (clean interior PLASTER alpha=0.0, subdivided!)
    # North exterior wall (y = 13.8) with panoramic high windows overlooking the Padel courts!
    sk.g.merge(_clean_wall(LB_X1 - LB_X0 + 0.30, 0.30, 1.15, (LB_X0 + LB_X1) * 0.5, LB_Y1, Z_FL + 0.575, '+y', sub=(14, 1, 2)))
    sk.g.merge(_clean_wall(LB_X1 - LB_X0 + 0.30, 0.30, 0.85, (LB_X0 + LB_X1) * 0.5, LB_Y1, Z_FL + WH_LB - 0.425, '+y', sub=(14, 1, 2)))
    sk.g.merge(rbox(LB_X1 - LB_X0 - 0.4, 0.025, 1.85, 0.002, 'GLASS', hexc('#d8ecf8', 0.14), ((LB_X0 + LB_X1) * 0.5, LB_Y1, Z_FL + 2.08)))
    for mx_n in np.linspace(LB_X0 + 0.2, LB_X1 - 0.2, 11):
        sk.g.merge(rbox(0.08, 0.14, 1.90, 0.006, 'IRON', iron_dk, (mx_n, LB_Y1, Z_FL + 2.08)))
    col_box(sk, 'hull_stone_juv_wall_n', ((LB_X0 + LB_X1) * 0.5, LB_Y1, Z_FL + 1.9), (LB_X1 - LB_X0 + 0.4, 0.42, 3.8))

    # West exterior wall behind Bar & Spogliatoi (x = -24.4, y = -14.4..+13.8)
    sk.g.merge(_clean_wall(0.32, 28.5, WH_LB + 0.25, LB_X0, -0.3, Z_FL + (WH_LB + 0.25) * 0.5, '-x', sub=(1, 18, 5)))
    col_box(sk, 'hull_stone_juv_wall_w', (LB_X0, -0.3, Z_FL + 2.0), (0.44, 28.8, 4.0))

    # East Lobby Facade (x = -3.8, y = +6.4..+13.8) with WIDE MAIN ENTRANCE DOOR OPENING (y = +8.2..+10.6)!
    for ey0, ey1 in ((6.4, 8.2), (10.6, 13.8)):
        sk.g.merge(_clean_wall(0.30, ey1 - ey0, WH_LB, LB_X1, (ey0 + ey1) * 0.5, Z_FL + WH_LB * 0.5, '+x', sub=(1, 3, 4)))
        col_box(sk, f'hull_stone_juv_wall_elob_{int(ey0)}', (LB_X1, (ey0 + ey1) * 0.5, Z_FL + 1.9), (0.42, ey1 - ey0, 3.8))
    # Header above entrance sliding glass doors + crisp 'JUVENIA SPORT & FITNESS · SINCE 1970' exterior fascia sign!
    sk.g.merge(_clean_wall(0.30, 2.50, WH_LB - 2.55, LB_X1, 9.40, Z_FL + 2.55 + (WH_LB - 2.55) * 0.5, '+x', sub=(1, 3, 2)))
    sk.g.merge(rbox(0.14, 2.60, 0.10, 0.008, 'IRON', iron_dk, (LB_X1, 9.40, Z_FL + 2.54)))
    for sy_j in (8.22, 10.58):
        sk.g.merge(rbox(0.14, 0.10, 2.56, 0.008, 'IRON', iron_dk, (LB_X1, sy_j, Z_FL + 1.28)))
    # Exterior teal fascia canopy & sign above the main entrance door
    sk.g.merge(rbox(1.15, 3.80, 0.12, 0.012, 'PAINTMETAL', teal_roof, (LB_X1 + 0.55, 9.40, Z_FL + 2.74)))
    ef_g = Geo()
    ef_g.merge(rbox(0.06, 3.55, 0.92, 0.010, 'PAINTMETAL', teal_dark, (0, 0, 0)))
    JP.sign_quad(ef_g, [0.036, -1.72, -0.43], [0.036, 1.72, -0.43], [0.036, 1.72, 0.43], [0.036, -1.72, 0.43], rects['entrance_fascia'])
    sk.g.merge(ef_g, T(LB_X1 + 0.22, 9.40, Z_FL + 3.26))
    sk.lights.append(light((LB_X1 + 0.85, 9.40, Z_FL + 2.55), 85.0, hexc('#fff4de')[:3], 0.30))

    # South Lobby Divider Wall (y = +6.4) separating Lobby from Sala Pesi (x = -15.6..-3.8) — Photo 9 exact low white wall + black-framed glass + '#juveniafriends'!
    # Leaves WIDE OPEN TURN LEFT into the 19.2 m Corridor at x = -18.6..-15.6 (and closed Spogliatoi wall x = -24.4..-18.6)!
    sk.g.merge(_clean_wall(5.80, 0.24, WH_LB, -21.5, 6.40, Z_FL + WH_LB * 0.5, 'none', sub=(4, 1, 4)))
    col_box(sk, 'hull_stone_juv_wall_spog_n', (-21.5, 6.40, Z_FL + 1.9), (5.8, 0.36, 3.8))
    # Sleek half-wall + black-framed interior windows along x = -15.6..-3.8, y = +6.4 (exact Photo 9 left side!)
    sk.g.merge(_clean_wall(11.8, 0.22, 1.06, -9.70, 6.40, Z_FL + 0.53, 'none', sub=(8, 1, 2)))
    sk.g.merge(rbox(11.8, 0.025, 2.75, 0.002, 'GLASS', hexc('#d6eaf4', 0.12), (-9.70, 6.40, Z_FL + 2.44)))
    for mx_s in np.linspace(-15.5, -3.9, 8):
        sk.g.merge(rbox(0.075, 0.12, 2.80, 0.006, 'IRON', iron_dk, (mx_s, 6.40, Z_FL + 2.44)))
    for mz_s in (Z_FL + 1.08, Z_FL + 2.52, Z_FL + 3.78):
        sk.g.merge(rbox(11.8, 0.12, 0.075, 0.006, 'IRON', iron_dk, (-9.70, 6.40, mz_s)))
    # Playful '#juveniafriends' magenta window badge + BURLAP-SACK POTTED CITRUS TREE with REAL instanced glossy ficus leaves (1:1 Photo 9!)
    dec_g = Geo()
    JP.sign_quad(dec_g, [-0.52, 0.08, -0.18], [0.52, 0.08, -0.18], [0.52, 0.08, 0.18], [-0.52, 0.08, 0.18], rects['window_decal'])
    sk.g.merge(dec_g, T(-14.2, 6.46, Z_FL + 2.25))
    bx_tr, by_tr = -14.6, 7.12
    sk.g.merge(JP.burlap_citrus_tree(rng), T(bx_tr, by_tr, Z_FL + 0.01))
    # Scatter 260 crisp instanced evergreen leaves organically in a lush citrus/ficus crown (zero blobby spheres!)
    from .plants_core import frames as pframes, rdir
    sk.instances('leaf_ficus', PCAN._tpl_ficus)
    n_cl = 260
    th_cl = rng.uniform(0, TAU, n_cl)
    ph_cl = rng.uniform(-0.55, 1.15, n_cl)
    rad_cl = rng.uniform(0.10, 0.50, n_cl) ** 0.78 * 0.56
    O_cl = np.c_[bx_tr + np.cos(th_cl) * np.cos(ph_cl) * rad_cl,
                 by_tr + np.sin(th_cl) * np.cos(ph_cl) * rad_cl,
                 Z_FL + 1.54 + np.sin(ph_cl) * rad_cl * 1.18]
    D_cl = unit(O_cl - np.array([bx_tr, by_tr, Z_FL + 1.38]) + rng.normal(0, 0.25, (n_cl, 3)))
    c_cl = np.array([hexc('#367428', 0.22), hexc('#468a32', 0.22), hexc('#2c6420', 0.24)])[rng.integers(0, 3, n_cl)]
    sk.inst['leaf_ficus'].put_many(pframes(O_cl, D_cl, rdir(rng, n_cl), rng.uniform(0.95, 1.48, n_cl)), c_cl)
    col_box(sk, 'hull_stone_juv_wall_lob_glass', (-9.70, 6.40, Z_FL + 1.9), (11.8, 0.34, 3.8))

    # Lobby Warm Wooden Plank Ceiling (perlinato) + Gray Steel Trusses + Silver Air Ducts + Crisp Modern Daylight-White LED Panels (exact Photo 9!)
    Xlc, Ylc = np.meshgrid(np.linspace(LB_X0 + 0.05, LB_X1 - 0.05, 16), np.linspace(LB_Y0 + 0.05, LB_Y1 - 0.05, 8), indexing='ij')
    sk.g.merge(grid(np.stack([Xlc, Ylc, np.full_like(Xlc, Z_FL + WH_LB - 0.04)], -1), 'WOOD', oak_ceil, 'arc').facing(np.array([0, 0, -1.0])))
    for tx_l in np.linspace(LB_X0 + 1.8, LB_X1 - 1.4, 7):
        sk.g.merge(rbox(0.14, LB_Y1 - LB_Y0 - 0.2, 0.22, 0.008, 'METAL', hexc('#8e969e', 0.12), (tx_l, (LB_Y0 + LB_Y1) * 0.5, Z_FL + WH_LB - 0.18), sub=(1, 5, 1)))
    # Twin silver galvanized overhead ducts (exact Photo 9 upper right!)
    for dy_d in (7.15, 7.55):
        sk.g.merge(rod([[LB_X0 + 0.5, dy_d, Z_FL + WH_LB - 0.34], [LB_X1 - 0.5, dy_d, Z_FL + WH_LB - 0.34]], 0.11, 'METAL', hexc('#b6bcc2', 0.08), 14))
    # Bright square LED ceiling panels + crisp neutral-white archviz lights (so white walls & light-gray resin floor look true Photo 9!)
    for lx_l in (-6.5, -11.5, -16.5, -19.5):
        for ly_l in (8.4, 11.6):
            sk.g.merge(rbox(0.62, 0.62, 0.035, 0.006, 'LAMP', hexc('#f6fbff', 1.45), (lx_l, ly_l, Z_FL + WH_LB - 0.08)))
        sk.lights.append(light((lx_l, 10.0, Z_FL + WH_LB - 0.55), 185.0, hexc('#f4f8ff')[:3], 0.45))

    # --- LOBBY HERO PROPS ---
    # 1) ~4 m straight ahead from entrance: RECEPTION DESK (x = -7.8, y = +12.2, facing -Y!)
    sk.g.merge(JP.reception_desk(rng, rects), T(-7.4, 12.15, Z_FL + 0.005))
    col_box(sk, 'hull_wood_juv_nocam_reception', (-7.4, 12.15, Z_FL + 0.55), (3.15, 0.85, 1.10))

    # 2) Right past reception (x = -9.6): 2 STAINLESS TRIPOD TURNSTILES (2 TORNELLI!) with generous walkable lanes!
    sk.g.merge(JP.tripod_turnstile(), T(-9.60, 8.20, Z_FL + 0.005))
    sk.g.merge(JP.tripod_turnstile(), T(-9.60, 10.35, Z_FL + 0.005))
    # Low sleek glass barrier closing outer gap at y = 11.5..13.5 so turnstiles read authentic, while central/south lanes remain 100% walkable!
    sk.g.merge(rbox(0.06, 2.0, 0.96, 0.006, 'GLASS', hexc('#c8e2f0', 0.18), (-9.60, 12.35, Z_FL + 0.48)))
    col_box(sk, 'hull_stone_juv_nocam_turn1', (-9.60, 8.20, Z_FL + 0.48), (0.88, 0.32, 0.96))
    col_box(sk, 'hull_stone_juv_nocam_turn2', (-9.60, 10.35, Z_FL + 0.48), (0.88, 0.32, 0.96))

    # 3) ~10 m straight ahead (x = -21.0, y = +9.75): HERO BAR 'JUVENIA SINCE 1970' (1:1 PHOTO 9!)
    sk.g.merge(JP.juvenia_bar_station(rng, rects, length=5.4), T(-21.0, 9.75, Z_FL + 0.005))
    sk.lights.append(light((-20.1, 9.75, Z_FL + 2.35), 210.0, hexc('#ffe4a6')[:3], 0.38))  # warm golden bar soffit glow!
    sk.lights.append(light((-19.2, 9.75, Z_FL + 1.10), 115.0, hexc('#f6faff')[:3], 0.45))  # crisp front fill lighting 'Juvenia Since 1970' tiles!
    col_box(sk, 'hull_wood_juv_nocam_bar', (-21.4, 9.75, Z_FL + 0.65), (0.95, 5.45, 1.30))

    # 4) To the RIGHT of the bar (North lounge, y = +11.6..+13.5): 4 CAFÉ TABLES + TALL CHILLED BEVERAGE FRIDGE FACING THEM!
    # Tall glass-front beverage fridge on North wall facing -Y toward the café seating!
    sk.g.merge(JP.beverage_fridge(rects), T(-15.5, 13.26, Z_FL + 0.005))
    sk.lights.append(light((-15.5, 12.45, Z_FL + 1.55), 55.0, hexc('#e4f2ff')[:3], 0.28))
    col_box(sk, 'hull_stone_juv_nocam_fridge', (-15.5, 13.26, Z_FL + 1.0), (1.00, 0.72, 2.02))
    # 4 Modern Café Tables with chairs right beside the bar facing the beverage fridge!
    for ti_b, (tx_b, ty_b) in enumerate(((-18.6, 12.25), (-17.1, 11.45), (-13.8, 11.45), (-12.2, 12.25))):
        sk.g.merge(JP.cafe_table_set(rng, chairs=2), T(tx_b, ty_b, Z_FL + 0.005) @ Rz(float(rng.uniform(0, TAU))))
        col_box(sk, f'hull_wood_juv_nocam_bartab_{ti_b}', (tx_b, ty_b, Z_FL + 0.42), (0.90, 0.90, 0.84))

    # Exterior Teal Hipped-Roof Pavilion over the Lobby / Bar / Entrance Zone (exact Photo 7 & Photo 8 right side!)
    z_lr0, z_lr1 = Z_FL + WH_LB + 0.04, Z_FL + WH_LB + 2.45
    lp_sw = np.array([LB_X0 - 0.45, LB_Y0 - 0.15, z_lr0])
    lp_se = np.array([LB_X1 + 0.55, LB_Y0 - 0.15, z_lr0])
    lp_ne = np.array([LB_X1 + 0.55, LB_Y1 + 0.45, z_lr0])
    lp_nw = np.array([LB_X0 - 0.45, LB_Y1 + 0.45, z_lr0])
    # Raised central cupola cap (exact Photo 8 hipped roof with rectangular skylight cap!)
    lc_sw = np.array([-17.2,  8.8, z_lr1])
    lc_se = np.array([-10.2,  8.8, z_lr1])
    lc_ne = np.array([-10.2, 11.6, z_lr1])
    lc_nw = np.array([-17.2, 11.6, z_lr1])
    for qa in ((lp_sw, lp_se, lc_se, lc_sw), (lp_se, lp_ne, lc_ne, lc_se), (lp_ne, lp_nw, lc_nw, lc_ne), (lp_nw, lp_sw, lc_sw, lc_nw)):
        sk.g.merge(grid(TN._grid_poly(np.array(qa), 8, 0.0), 'PAINTMETAL', teal_roof, 'arc').facing(np.array([0, 0, 1.0])))
    sk.g.merge(grid(TN._grid_poly(np.array([lc_sw, lc_se, lc_ne, lc_nw]), 4, 0.0), 'PAINTMETAL', teal_dark, 'arc').facing(np.array([0, 0, 1.0])))
    # Raised cupola lantern collar
    sk.g.merge(rbox(7.1, 2.9, 0.48, 0.015, 'PAINTMETAL', teal_dark, (-13.7, 10.2, z_lr1 + 0.22), sub=(4, 2, 1)))

    # ================================================================
    # 6. 19.2 m CORRIDOR (x = -18.6..-15.6, y = -12.8..+6.4) + SPOGLIATOIO DONNE & UOMINI (x = -24.4..-18.6)
    # ================================================================
    CR_X0, CR_X1 = -18.6, -15.6
    CR_Y0, CR_Y1 = -14.4, 6.4

    # Smooth satin light-gray epoxy resin floor down the full 20 m corridor (CERAMIC = zero paving cracks!)
    Xcf, Ycf = np.meshgrid(np.linspace(CR_X0 + 0.05, CR_X1 + 0.04, 6), np.linspace(CR_Y0 + 0.08, CR_Y1 + 0.06, 22), indexing='ij')
    sk.g.merge(grid(np.stack([Xcf, Ycf, np.full_like(Xcf, Z_FL + 0.005)], -1), 'CERAMIC', resin_fl, 'arc').facing(np.array([0, 0, 1.0])))
    # Corridor warm wood plank ceiling + crisp neutral-white square LED panels
    sk.g.merge(grid(np.stack([Xcf, Ycf, np.full_like(Xcf, Z_FL + WH_LB - 0.04)], -1), 'WOOD', oak_ceil, 'arc').facing(np.array([0, 0, -1.0])))
    for yc_l in (-10.8, -5.8, -0.8, 3.8):
        sk.g.merge(rbox(0.56, 0.56, 0.035, 0.006, 'LAMP', hexc('#f6fbff', 1.42), (-17.1, yc_l, Z_FL + WH_LB - 0.08)))
        sk.lights.append(light((-17.1, yc_l, Z_FL + WH_LB - 0.52), 145.0, hexc('#f4f8ff')[:3], 0.38))

    # RIGHT WALL OF CORRIDOR (West, x = -18.6): SOLID WALL HOUSING SPOGLIATOIO DONNE (first) & SPOGLIATOIO UOMINI (attached next)!
    sk.g.merge(_clean_wall(0.24, CR_Y1 - CR_Y0, WH_LB, CR_X0, (CR_Y0 + CR_Y1) * 0.5, Z_FL + WH_LB * 0.5, 'none', sub=(1, 16, 4)))
    col_box(sk, 'hull_stone_juv_wall_spog_e', (CR_X0, (CR_Y0 + CR_Y1) * 0.5, Z_FL + 1.9), (0.36, CR_Y1 - CR_Y0, 3.8))
    # South wall closing locker rooms & corridor (y = -14.4)
    sk.g.merge(_clean_wall(LB_X1 - LB_X0 + 0.30, 0.32, WH_LB + 0.25, (LB_X0 + LB_X1) * 0.5, CR_Y0, Z_FL + (WH_LB + 0.25) * 0.5, '-y', sub=(16, 1, 5)))
    col_box(sk, 'hull_stone_juv_wall_s', ((LB_X0 + LB_X1) * 0.5, CR_Y0, Z_FL + 2.0), (LB_X1 - LB_X0 + 0.4, 0.44, 4.0))

    # Sculpted oak locker-room doors (cleanly offset proud of jambs = ZERO Z-fighting!) + crisp outward-facing 'SPOGLIATOIO DONNE' & 'SPOGLIATOIO UOMINI' signs!
    for dy_l, sign_k, accent_h in ((1.6, 'spogliatoio_donne', '#c43e6c'), (-7.4, 'spogliatoio_uomini', '#1862a8')):
        # Dark steel perimeter jambs + lintel framing the oak door cleanly
        for sy_j in (-0.61, 0.61):
            sk.g.merge(rbox(0.08, 0.08, 2.30, 0.008, 'IRON', iron_dk, (CR_X0 + 0.14, dy_l + sy_j, Z_FL + 1.15)))
        sk.g.merge(rbox(0.08, 1.30, 0.08, 0.008, 'IRON', iron_dk, (CR_X0 + 0.14, dy_l, Z_FL + 2.28)))
        # Clean warm oak door leaf proud of wall + frosted glass vision slot + stainless push-bar handle
        sk.g.merge(rbox(0.055, 1.14, 2.22, 0.008, 'WOOD', hexc('#c49660', 0.10), (CR_X0 + 0.145, dy_l, Z_FL + 1.11)))
        sk.g.merge(rbox(0.025, 0.18, 1.48, 0.004, 'GLASS', hexc('#dcecf6', 0.20), (CR_X0 + 0.178, dy_l + 0.28, Z_FL + 1.32)))
        sk.g.merge(rod([[CR_X0 + 0.21, dy_l - 0.36, Z_FL + 0.88], [CR_X0 + 0.21, dy_l - 0.36, Z_FL + 1.38]], 0.015, 'METAL', hexc('#d0d6dc', 0.06), 8))
        # Colored architectural accent trim strip + crisp +X outward-facing overhead signage plaque!
        sk.g.merge(rbox(0.03, 1.48, 0.055, 0.004, 'PAINTMETAL', hexc(accent_h, 0.08), (CR_X0 + 0.14, dy_l, Z_FL + 2.40)))
        ls_g = Geo()
        ls_g.merge(rbox(0.03, 1.44, 0.46, 0.006, 'IRON', iron_dk, (0, 0, 0)))
        # Counter-clockwise viewed from +X (inside corridor looking west!): bottom-left (-y) -> bottom-right (+y) -> top-right (+y) -> top-left (-y)
        JP.sign_quad(ls_g, [0.02, -0.70, -0.21], [0.02, 0.70, -0.21], [0.02, 0.70, 0.21], [0.02, -0.70, 0.21], rects[sign_k])
        sk.g.merge(ls_g, T(CR_X0 + 0.15, dy_l, Z_FL + 2.74))

    # LEFT WALL OF CORRIDOR (East, x = -15.6): Sleek Black-Framed Interior Glass Overlooking Sala Pesi (exact Photo 6 left!)
    # TWO WIDE OPEN WALKABLE PASSAGES into Sala Pesi: main end entry (y = -13.2..-9.6) + quick north passage (y = +2.8..+5.8)!
    sk.g.merge(_clean_wall(0.20, 12.4, 0.96, CR_X1, -3.40, Z_FL + 0.48, 'none', sub=(1, 10, 2)))
    sk.g.merge(rbox(0.025, 12.4, 2.82, 0.002, 'GLASS', hexc('#d6eaf4', 0.11), (CR_X1, -3.40, Z_FL + 2.38)))
    for my_c in np.linspace(-9.5, 2.7, 8):
        sk.g.merge(rbox(0.10, 0.075, 2.86, 0.006, 'IRON', iron_dk, (CR_X1, my_c, Z_FL + 2.38)))
    for mz_c in (Z_FL + 0.98, Z_FL + 2.48, Z_FL + 3.78):
        sk.g.merge(rbox(0.10, 12.4, 0.075, 0.006, 'IRON', iron_dk, (CR_X1, -3.40, mz_c)))
    col_box(sk, 'hull_stone_juv_wall_cor_glass', (CR_X1, -3.40, Z_FL + 1.9), (0.30, 12.4, 3.8))
    # Crisp 'SALA PESI' sign over the main entrance archway at y = -11.4!
    sp_g = Geo()
    sp_g.merge(rbox(0.04, 1.56, 0.48, 0.006, 'IRON', iron_dk, (0, 0, 0)))
    JP.sign_quad(sp_g, [-0.025, 0.75, -0.22], [-0.025, -0.75, -0.22], [-0.025, -0.75, 0.22], [-0.025, 0.75, 0.22], rects['sala_pesi_sign'])
    sk.g.merge(sp_g, T(CR_X1, -11.4, Z_FL + 3.12))

    # ================================================================
    # 7. LA SALA PESI (x = -15.6..-3.8, y = -14.4..+6.4, z = Z_FL = 0.64 m) — 1:1 PHOTO 1 & PHOTO 6!
    # ================================================================
    SP_X0, SP_X1 = -15.6, -3.8
    SP_Y0, SP_Y1 = -14.4, 6.4

    # 7a. WARM HONEY-VARNISHED HARDWOOD PARQUET FLOOR (exact Photo 1!)
    _parquet_floor(sk, SP_X0 + 0.06, SP_X1 - 0.06, SP_Y0 + 0.08, SP_Y1 - 0.06, Z_FL + 0.004, rng)

    # 7b. MATTE CHARCOAL RUBBER FUNCTIONAL TRAINING ZONE (x = -14.8..-9.4, y = -11.4..-4.4, exact Photo 1 & Photo 6!)
    sk.g.merge(rbox(5.40, 7.00, 0.022, 0.006, 'IRON', hexc('#2c3035', 0.16), (-12.10, -7.90, Z_FL + 0.012), sub=(5, 6, 1)))
    # Brushed steel bevel edging around rubber mat
    sk.g.merge(rbox(5.44, 0.05, 0.016, 0.004, 'METAL', hexc('#a6acb2', 0.10), (-12.10, -4.40, Z_FL + 0.012)))
    sk.g.merge(rbox(0.05, 7.04, 0.016, 0.004, 'METAL', hexc('#a6acb2', 0.10), (-9.40, -7.90, Z_FL + 0.012)))

    # 7c. CONTINUOUS DARK-FRAMED EAST GARDEN WINDOWS (x = -3.8, y = -14.4..+6.4, exact Photo 1 & Photo 4!)
    # Low clean travertine-cream window kneewall (z = 0..0.92 m, alpha = 0.04 crisp modern club facade!) + sunlit glass bays!
    sk.g.merge(_clean_wall(0.30, SP_Y1 - SP_Y0, 0.94, SP_X1, (SP_Y0 + SP_Y1) * 0.5, Z_FL + 0.47, 'none', sub=(1, 16, 2), tint_in='#ece8df'))
    sk.g.merge(rbox(0.025, SP_Y1 - SP_Y0, 0.94, 0.004, 'PLASTER', hexc('#ebe5da', 0.04), (SP_X1 + 0.155, (SP_Y0 + SP_Y1) * 0.5, Z_FL + 0.47), sub=(1, 16, 2)))
    sk.g.merge(rbox(0.38, SP_Y1 - SP_Y0, 0.06, 0.008, 'STONE', trav_c, (SP_X1, (SP_Y0 + SP_Y1) * 0.5, Z_FL + 0.95), sub=(1, 14, 1)))
    sk.g.merge(rbox(0.028, SP_Y1 - SP_Y0 - 0.4, 2.72, 0.002, 'GLASS', hexc('#d6ecf8', 0.12), (SP_X1, (SP_Y0 + SP_Y1) * 0.5, Z_FL + 2.34)))
    for wy_col in np.linspace(SP_Y0 + 0.3, SP_Y1 - 0.3, 7):
        sk.g.merge(rbox(0.34, 0.34, 3.65, 0.016, 'PLASTER', hexc('#f0eee8', 0.04), (SP_X1, wy_col, Z_FL + 1.85), sub=(1, 1, 4)))
    for wy_m in np.linspace(SP_Y0 + 0.6, SP_Y1 - 0.6, 22):
        sk.g.merge(rbox(0.08, 0.06, 2.75, 0.005, 'IRON', iron_dk, (SP_X1, wy_m, Z_FL + 2.34)))
    for wz_m in (Z_FL + 1.00, Z_FL + 2.65, Z_FL + 3.68):
        sk.g.merge(rbox(0.10, SP_Y1 - SP_Y0, 0.08, 0.006, 'IRON', iron_dk, (SP_X1, (SP_Y0 + SP_Y1) * 0.5, wz_m), sub=(1, 14, 1)))
    col_box(sk, 'hull_stone_juv_wall_sp_e', (SP_X1, (SP_Y0 + SP_Y1) * 0.5, Z_FL + 1.9), (0.42, SP_Y1 - SP_Y0, 3.8))

    # 7d. ICONIC CURVED TEAL CORRUGATED BARREL-VAULT ROOF + MASSIVE HONEY-OAK GLULAM BEAMS & PERLINATO CEILING (EXACT PHOTO 1, 4, 6, 8!)
    # Vault spans East-West across BOTH Spogliatoi/Corridor & Sala Pesi (x = -24.8..-3.3, y = -14.8..+6.6)!
    vx0, vx1 = -24.85, -3.25
    vy0, vy1 = -14.75, 6.65
    v_cx = (vx0 + vx1) * 0.5
    v_hw = (vx1 - vx0) * 0.5
    z_eave = Z_FL + 3.68
    z_crown = Z_FL + 6.18
    nx_v, ny_v = 29, 24
    ux_v = np.linspace(-1.0, 1.0, nx_v)
    yv_a = np.linspace(vy0, vy1, ny_v)
    Ux_v, Yv_g = np.meshgrid(ux_v, yv_a, indexing='ij')
    Xv_g = v_cx + Ux_v * v_hw
    Zv_base = z_eave + (z_crown - z_eave) * (1.0 - Ux_v ** 2) ** 0.78
    # Real 3D subtle corrugated rib waves along the teal exterior metal roof!
    Zv_out = Zv_base + 0.16 + 0.028 * np.sin(Yv_g * 14.0)
    sk.g.merge(grid(np.stack([Xv_g, Yv_g, Zv_out], -1), 'PAINTMETAL', teal_roof, 'arc').facing(np.array([0, 0, 1.0])))
    # Interior warm honey-wood perlinato ceiling smoothly following the barrel vault!
    sk.g.merge(grid(np.stack([Xv_g, Yv_g, Zv_base], -1), 'WOOD', oak_ceil, 'arc').facing(np.array([0, 0, -1.0])))

    # Front & back curved gable infill walls sealing BOTH exterior (teal) AND interior (crisp warm ivory plaster) so ZERO daylight gap!
    for y_gb, n_dir in ((SP_Y0, -1.0), (SP_Y1, 1.0)):
        Pg_b = np.zeros((nx_v, 3, 3))
        for i in range(nx_v):
            xb = v_cx + ux_v[i] * (v_hw - 0.35)
            zt = z_eave + (z_crown - z_eave) * (1.0 - ux_v[i] ** 2) ** 0.78 + 0.12
            zb = Z_FL + 3.55
            for j, frac in enumerate((0.0, 0.5, 1.0)):
                Pg_b[i, j] = [xb, y_gb, zb + (zt - zb) * frac]
        sk.g.merge(grid(Pg_b, 'PAINTMETAL', teal_dark, 'arc').facing(np.array([0, n_dir, 0])))
        Pg_in = Pg_b.copy()
        Pg_in[:, :, 1] = y_gb - n_dir * 0.14
        sk.g.merge(grid(Pg_in, 'PLASTER', hexc('#f3f0e8', 0.0), 'arc').facing(np.array([0, -n_dir, 0])))

    # MASSIVE CURVED HONEY-OAK GLULAM TIMBER ARCH BEAMS + LONGITUDINAL PURLINS + CEILING FANS + LED PANELS (1:1 PHOTO 1!)
    for yb_arch in np.linspace(SP_Y0 + 1.2, SP_Y1 - 1.2, 6):
        pts_arch = [[v_cx + u * (v_hw - 0.55), yb_arch, z_eave + (z_crown - z_eave) * (1.0 - u ** 2) ** 0.78 - 0.14]
                    for u in np.linspace(-0.22, 0.96, 13)]
        sk.g.merge(bar(pts_arch, 0.18, 0.34, 'WOOD', oak_beam, 0.014))
    # Longitudinal timber purlins + central white ceiling fans + recessed bright square LED ceiling panels!
    for px_p in (-13.6, -10.2, -6.8):
        u_p = (px_p - v_cx) / v_hw
        z_p = z_eave + (z_crown - z_eave) * (1.0 - u_p ** 2) ** 0.78 - 0.24
        sk.g.merge(rbox(0.20, SP_Y1 - SP_Y0 - 0.3, 0.26, 0.012, 'WOOD', oak_beam, (px_p, (SP_Y0 + SP_Y1) * 0.5, z_p), sub=(1, 14, 1)))
    # 4 White ceiling fans hanging under the glulam beams (Photo 1!)
    for fx_c, fy_c in ((-12.2, -9.2), (-12.2, 1.2), (-7.2, -9.2), (-7.2, 1.2)):
        u_f = (fx_c - v_cx) / v_hw
        z_f = z_eave + (z_crown - z_eave) * (1.0 - u_f ** 2) ** 0.78 - 0.22
        sk.g.merge(JP.ceiling_fan(), T(fx_c, fy_c, z_f))
    # Recessed square bright LED ceiling panels + crisp balanced archviz lighting + cool garden daylight bounce from East windows!
    for ly_sp in (-11.2, -6.2, -1.2, 3.8):
        for lx_sp in (-12.8, -7.4):
            u_l = (lx_sp - v_cx) / v_hw
            z_l = z_eave + (z_crown - z_eave) * (1.0 - u_l ** 2) ** 0.78 - 0.06
            sk.g.merge(rbox(0.68, 0.68, 0.04, 0.006, 'LAMP', hexc('#f8fbff', 1.48), (lx_sp, ly_sp, z_l)))
            sk.lights.append(light((lx_sp, ly_sp, z_l - 0.58), 205.0, hexc('#f6faff')[:3], 0.48))
        # Cool natural garden daylight pouring through the continuous East windows onto the honey parquet!
        sk.lights.append(light((SP_X1 - 1.15, ly_sp, Z_FL + 2.35), 165.0, hexc('#e8f4ff')[:3], 0.54))

    # Overhead Beam Banners ('JUVENIA', 'SPARTACUS 980') & 2 Live Sports TVs (OUTWARD-FACING ON BOTH SIDES = ZERO BLACK BACKFACES!)
    u_bn = (-10.2 - v_cx) / v_hw
    z_bn = z_eave + (z_crown - z_eave) * (1.0 - u_bn ** 2) ** 0.78 - 0.52
    for by_b, bk_b in ((-2.5, 'gym_banner_1'), (2.2, 'gym_banner_2')):
        bg_ = Geo()
        bg_.merge(rbox(0.05, 2.20, 0.74, 0.008, 'IRON', iron_dk, (0, 0, 0)))
        # +X outward face (CCW from +X: -y -> +y) AND -X outward face (CCW from -X: +y -> -y)
        JP.sign_quad(bg_, [0.03, -1.06, -0.34], [0.03, 1.06, -0.34], [0.03, 1.06, 0.34], [0.03, -1.06, 0.34], rects[bk_b])
        JP.sign_quad(bg_, [-0.03, 1.06, -0.34], [-0.03, -1.06, -0.34], [-0.03, -1.06, 0.34], [-0.03, 1.06, 0.34], rects[bk_b])
        sk.g.merge(bg_, T(-10.2, by_b, z_bn))
    for ty_tv, tk_tv in ((-8.2, 'tv_screen_1'), (0.2, 'tv_screen_2')):
        tv_g = Geo()
        tv_g.merge(rbox(0.08, 1.48, 0.90, 0.012, 'IRON', iron_dk, (0, 0, 0)))
        JP.sign_quad(tv_g, [0.046, -0.69, -0.40], [0.046, 0.69, -0.40], [0.046, 0.69, 0.40], [0.046, -0.69, 0.40], rects[tk_tv])
        JP.sign_quad(tv_g, [-0.046, 0.69, -0.40], [-0.046, -0.69, -0.40], [-0.046, -0.69, 0.40], [-0.046, 0.69, 0.40], rects[tk_tv])
        sk.g.merge(tv_g, T(-10.2, ty_tv, z_bn - 0.12) @ Ry(math.radians(14)))

    # 7e. SALA PESI HERO GYM EQUIPMENT (1:1 PHOTO 1 & PHOTO 6!)
    # 1) Hero Black Steel Functional / CrossFit Rig centered on the dark charcoal rubber mat!
    sk.g.merge(JP.functional_rig(rng), T(-12.2, -7.85, Z_FL + 0.022) @ Rz(math.pi / 2))
    col_box(sk, 'hull_stone_juv_nocam_rig', (-12.2, -7.85, Z_FL + 1.35), (2.10, 3.80, 2.70))

    # 2) Cardio Row facing the sunlit East garden windows (Technogym upright bikes + Concept2 RowErgs + Ellipticals + Treadmills!)
    for bi_k, by_k in enumerate((-2.0, -0.2, 1.6)):
        sk.g.merge(JP.technogym_bike(rng), T(-8.2, by_k, Z_FL + 0.008) @ Rz(math.radians(-18)))
        col_box(sk, f'hull_stone_juv_nocam_bike_{bi_k}', (-8.2, by_k, Z_FL + 0.62), (1.10, 0.62, 1.24))
    for ri_k, ry_k in enumerate((-2.4, -0.6)):
        sk.g.merge(JP.rowerg(rng), T(-5.6, ry_k, Z_FL + 0.008) @ Rz(math.radians(16)))
        col_box(sk, f'hull_stone_juv_nocam_row_{ri_k}', (-5.6, ry_k, Z_FL + 0.45), (1.95, 0.62, 0.90))
    for ti_k, ty_k in enumerate((1.8, 3.6, 5.2)):
        sk.g.merge(JP.treadmill(rng), T(-5.8, ty_k, Z_FL + 0.008) @ Rz(math.radians(0)))
        col_box(sk, f'hull_stone_juv_nocam_tread_{ti_k}', (-5.8, ty_k, Z_FL + 0.72), (1.98, 0.88, 1.44))
    for ei_k, ey_k in enumerate((3.8, 5.2)):
        sk.g.merge(JP.elliptical(rng), T(-9.4, ey_k, Z_FL + 0.008) @ Rz(math.radians(-10)))
        col_box(sk, f'hull_stone_juv_nocam_ellip_{ei_k}', (-9.4, ey_k, Z_FL + 0.75), (1.80, 0.72, 1.50))

    # 3) Strength Zone (South-East & South-West parquet bays): 3 selectorized machines + incline bench & hex dumbbell rack!
    for wi_k, (wx_k, wy_k, wr_k) in enumerate(((-6.2, -6.2, math.pi), (-6.2, -9.2, math.pi), (-6.2, -12.2, math.pi * 0.75))):
        sk.g.merge(JP.weight_machine(rng), T(wx_k, wy_k, Z_FL + 0.008) @ Rz(wr_k))
        col_box(sk, f'hull_stone_juv_nocam_wm_{wi_k}', (wx_k, wy_k, Z_FL + 0.90), (1.42, 0.98, 1.80))
    sk.g.merge(JP.bench_and_dumbbells(rng), T(-10.8, -12.8, Z_FL + 0.008))
    col_box(sk, 'hull_stone_juv_nocam_db', (-10.8, -13.9, Z_FL + 0.45), (2.30, 0.65, 0.90))

    # 4) 3 ICONIC WHITE CERAMIC STRELITZIA PLANTERS (exact Photo 1 foreground & corners!)
    for sx_p, sy_p, sc_p in ((-9.8, 2.8, 1.05), (-4.7, -4.2, 0.96), (-14.2, 4.8, 0.95)):
        sk.g.merge(JP.strelitzia_planter(rng, scale=sc_p), T(sx_p, sy_p, Z_FL + 0.008))

    # ================================================================
    # 8. SOUTH-WEST CONTEXT: SCOOTER BAY + ROMAN PALAZZINA + LUSH TREES RINGING VIA ISCHIA DI CASTRO!
    # ================================================================
    # 2 Parked Vespas by the south-west scooter bay (Centro estivo Juvenia, exact Photo 7!)
    sk.g.merge(RV.roman_vespa('#b82428'), T(-2.6, -18.2, 0.04) @ Rz(math.radians(38)))
    sk.g.merge(RV.roman_vespa('#2a4e78'), T(-2.6, -19.8, 0.04) @ Rz(math.radians(28)))
    # South-West Roman Palazzina in terracotta brick
    RM._roman_palazzina(sk, -14.5, -21.5, 0.0, 12.8, 7.6, floors=3, wall_hex='#c6704e', brick_trim=True, shop_ground=False, pergola=True, seed=303)

    # Mature Roman Cypresses, Mediterranean Stone Pines & Leafy Trees creating the iconic Via Ischia di Castro canopy (Photo 2, 3, 5!)
    for idx_c, (cx_t, cy_t, hc_t) in enumerate((
        (8.4, -15.2, 9.6), (8.4, -22.5, 10.2), (8.4, -4.0, 9.4), (8.4, 3.8, 9.8),
        (22.8, -21.0, 10.6), (22.8, -9.5, 10.0), (22.8, 2.5, 10.4), (22.8, 14.5, 9.8),
        (-2.2, -23.2, 9.8), (-23.2, 16.5, 9.5), (-23.2, 23.8, 9.8),
    )):
        add_plant(sk, PT2.cypress(seed=800 + idx_c, h=hc_t), T(cx_t, cy_t, 0.0))
    for idx_p, (px_t, py_t, hp_t) in enumerate((
        (16.2, -24.2, 11.4), (23.4, 22.8, 11.8), (-5.2, -24.4, 11.2), (-23.4, -17.5, 11.0),
    )):
        add_plant(sk, PT2.stone_pine(seed=850 + idx_p, h=hp_t), T(px_t, py_t, 0.0))
    # Medium decorative leafy tree right inside the parking lot entrance (exact Photo 3 center-left!)
    add_plant(sk, PCAN.ficus_tree(seed=880, h=4.2), T(12.2, -13.6, 0.02))
    add_plant(sk, PT2.olive_tree(seed=881, h=4.0), T(-1.8, 14.4, 0.04))

    return sk
