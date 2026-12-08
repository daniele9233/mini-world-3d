# -*- coding: utf-8 -*-
"""High-craft interior & veranda props for Pizzeria La Mangiatoia (Roma, Via dei Due Ponti - dal 1967).
Matches the sculptural density, real cloth draping, painted artwork, and material patina of piazza.glb:
- Photo 2: Bar/CASSA booth, sculpted 4-tap brass beer tower, beer mugs, mosaic watering can, hanging stemware,
  vintage green lanterns & double swing kitchen doors with riveted portholes, brass push-discs & shallow kitchen alcove.
- Photo 3: Tall gleaming brass vintage espresso machine (eagle finial, readable pressure gauge, twin portafilters,
  steam wands) on a staved oak barrel + rolling service trolley with draped pink cloth & wicker bread/fruit baskets,
  PBD-draped salmon/blush dining tables with full tableware, woven rush oak chairs, scalloped lattice dividers,
  backlit wine vitrines & cut wine-barrel rack.
- Photo 4: Open wood-fired pizza oven (beige tiled base, irregular split firewood stack, molded terracotta arch,
  refractory dome, 3D logs + embers + organic flames + Margherita pizza, 3 sepia prints, carved wooden plaque,
  brick grill with iron grate, pizza peels) + L-shaped granite pizzaiolo counter (glossy white tile backsplash,
  recessed sink & faucet, terracotta bowl with sculpted mushrooms, 3 ceramic plate stacks, refrigerated glass
  topping vitrine with ingredient pans, copper pitchers, braided chili bunch, black industrial lamp).
- Photo A: Ribbed-glass wrought-iron veranda lanterns, 3-arch scalloped wrought-iron chairs, granite veranda
  tables with organically folded kraft paper sheets, copper double-tap veranda beer counter & cast-iron urn."""
import math
import numpy as np
from .core import *
from . import (
    props_table as PT,
    props_furniture as PF,
    props_lights as PLG,
    props_street as PST,
    props_pots as PP,
)
from .props_util import (
    rng_, rbox, rod, bar, revolve, torus, along, circle, rect_section,
    mulc, bez, cat, uv_rand, fillet, age,
)


def sign_quad(g, v0, v1, v2, v3, rect, tint=(1, 1, 1, 0)):
    u0, v0_, u1, v1_ = rect
    UV = np.array([[[u0, v0_], [u1, v0_], [u1, v1_], [u0, v1_]]])
    g.add([v0, v1, v2, v3], [[0, 1, 2, 3]], 'SIGN_ROMA', tint, UV)


def sign_disc(g, center, normal_axis, radius, rect, n=24, tint=(1, 1, 1, 0)):
    """Circular dial mapped to a square rect in SIGN_ROMA. normal_axis: '+x', '-x', '+y', '-y'."""
    cx, cy, cz = center
    u0, v0_, u1, v1_ = rect
    uc, vc = (u0 + u1) * 0.5, (v0_ + v1_) * 0.5
    du, dv = (u1 - u0) * 0.48, (v1_ - v0_) * 0.48
    ang = np.linspace(0, TAU, n, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    if normal_axis == '+x':
        ring = np.c_[np.full(n, cx), cy + ca * radius, cz + sa * radius]
        uv_r = np.c_[uc + ca * du, vc + sa * dv]
        F = np.array([[0, 1 + i, 1 + (i + 1) % n, -1] for i in range(n)])
        UV = np.array([[[uc, vc], uv_r[i], uv_r[(i + 1) % n], [uc, vc]] for i in range(n)])
    elif normal_axis == '-x':
        ring = np.c_[np.full(n, cx), cy - ca * radius, cz + sa * radius]
        uv_r = np.c_[uc + ca * du, vc + sa * dv]
        F = np.array([[0, 1 + i, 1 + (i + 1) % n, -1] for i in range(n)])
        UV = np.array([[[uc, vc], uv_r[i], uv_r[(i + 1) % n], [uc, vc]] for i in range(n)])
    elif normal_axis == '-y':
        ring = np.c_[cx + ca * radius, np.full(n, cy), cz + sa * radius]
        uv_r = np.c_[uc + ca * du, vc + sa * dv]
        F = np.array([[0, 1 + i, 1 + (i + 1) % n, -1] for i in range(n)])
        UV = np.array([[[uc, vc], uv_r[i], uv_r[(i + 1) % n], [uc, vc]] for i in range(n)])
    else:  # '+y'
        ring = np.c_[cx - ca * radius, np.full(n, cy), cz + sa * radius]
        uv_r = np.c_[uc + ca * du, vc + sa * dv]
        F = np.array([[0, 1 + i, 1 + (i + 1) % n, -1] for i in range(n)])
        UV = np.array([[[uc, vc], uv_r[i], uv_r[(i + 1) % n], [uc, vc]] for i in range(n)])
    V = np.vstack([[cx, cy, cz], ring])
    g.add(V, F, 'SIGN_ROMA', tint, UV)


def framed_art(w, h, rect, frame_col='#4a2e1a', gold_liner=True, depth=0.045):
    """Molded wooden picture frame facing -Y (local plane y=0, front at -Y) with SIGN_ROMA artwork."""
    g = Geo()
    fc = hexc(frame_col, 0.16)
    gc = hexc('#c49844', 0.10)
    fw = min(0.055, min(w, h) * 0.14)
    # 4 beveled frame rails
    for sy in (-1, 1):
        g.merge(rbox(w + fw * 2, depth, fw, 0.008, 'WOOD', fc, (0, -depth * 0.5, sy * (h * 0.5 + fw * 0.5))))
    for sx in (-1, 1):
        g.merge(rbox(fw, depth, h, 0.008, 'WOOD', fc, (sx * (w * 0.5 + fw * 0.5), -depth * 0.5, 0)))
    # Inner gilt fillet
    if gold_liner:
        for sy in (-1, 1):
            g.merge(rbox(w + 0.016, depth * 0.65, 0.014, 0.003, 'BRASS', gc, (0, -depth * 0.35, sy * (h * 0.5 + 0.004))))
        for sx in (-1, 1):
            g.merge(rbox(0.014, depth * 0.65, h, 0.003, 'BRASS', gc, (sx * (w * 0.5 + 0.004), -depth * 0.35, 0)))
    # Backboard + painted artwork quad facing -Y
    g.merge(box(w + 0.02, 0.012, h + 0.02, 'WOOD', mulc(fc, 0.7), c=(0, -0.010, 0)))
    sign_quad(g,
              [-w * 0.5, -0.020, -h * 0.5],
              [w * 0.5, -0.020, -h * 0.5],
              [w * 0.5, -0.020, h * 0.5],
              [-w * 0.5, -0.020, h * 0.5],
              rect)
    return g


# ====================================================================
# CHAIRS & TABLES (PBD DRAPED CLOTHS + ORGANIC KRAFT PAPER)
# ====================================================================
def wrought_iron_chair(seed=0):
    """Photo A iconic curved black wrought-iron Roman garden chair:
    3-arch scalloped wire fan backrest, continuous curved armrests, circular dished mesh seat, splayed legs."""
    rng = rng_(seed)
    g = Geo()
    ic = jitter(rng, hexc('#202428', 0.14), 0.04, 0.004)
    ic_mesh = jitter(rng, hexc('#2a2f34', 0.18), 0.04, 0.004)
    sh = 0.455

    # 4 gracefully splayed tubular legs with foot caps + lower curved cross-stretchers
    for sx in (-1, 1):
        g.merge(rod(catmull([[sx * 0.215, 0.215, 0.0], [sx * 0.195, 0.175, 0.24], [sx * 0.188, 0.145, sh]], 2), 0.010, 'IRON', ic, 7))
        g.merge(rod(catmull([[sx * 0.220, -0.225, 0.0], [sx * 0.198, -0.185, 0.24], [sx * 0.188, -0.155, sh]], 2), 0.010, 'IRON', ic, 7))
        for fy in (0.215, -0.225):
            g.merge(revolve([(0.004, 0.0), (0.015, 0.0), (0.014, 0.016), (0.010, 0.018)], 'IRON', ic, n=8), T(sx * (0.215 if fy > 0 else 0.220), fy, 0.0))
    # Ring stretcher connecting legs halfway down
    th_s = np.linspace(0, TAU, 21)[:-1]
    g.merge(along(np.c_[np.cos(th_s) * 0.185, np.sin(th_s) * 0.180, np.full(20, 0.185)], circle(0.0065, 6), 'IRON', ic, closed=True))

    # Circular rimmed slightly dished perforated-mesh iron seat (exact Photo A!)
    r_seat = 0.215
    th_r = np.linspace(0, TAU, 25)[:-1]
    g.merge(along(np.c_[np.cos(th_r) * r_seat, np.sin(th_r) * r_seat, np.full(24, sh)], circle(0.011, 7), 'IRON', ic, closed=True))
    g.merge(revolve([(0.005, sh - 0.010), (r_seat * 0.55, sh - 0.008), (r_seat * 0.94, sh + 0.002), (r_seat * 0.94, sh - 0.004), (r_seat * 0.55, sh - 0.014), (0.005, sh - 0.016)], 'IRON', ic_mesh, n=20))
    # Fine criss-cross wire bars under seat rim for authentic perforated look
    for k in range(-3, 4):
        off = k * 0.052
        hl = math.sqrt(max(0.0, (r_seat - 0.01) ** 2 - off * off))
        if hl > 0.04:
            g.merge(rod([[-hl, off, sh - 0.002], [hl, off, sh - 0.002]], 0.0025, 'IRON', ic, 4))
            g.merge(rod([[off, -hl, sh - 0.002], [off, hl, sh - 0.002]], 0.0025, 'IRON', ic, 4))

    # Signature Photo A backrest: outer hoop + 3 overlapping scalloped wire petal loops!
    # Outer curved hoop rising behind the seat (-Y is back, +Y is front)
    hoop_pts = catmull([
        (-0.188, -0.155, sh), (-0.215, -0.190, 0.62), (-0.220, -0.220, 0.78),
        (-0.135, -0.235, 0.875), (0.0, -0.242, 0.905),
        (0.135, -0.235, 0.875), (0.220, -0.220, 0.78), (0.215, -0.190, 0.62), (0.188, -0.155, sh),
    ], 3)
    g.merge(rod(hoop_pts, 0.0095, 'IRON', ic, 7))
    # 3 graceful scalloped arched wire petals inside backrest (central tall petal + 2 flanking petals!)
    for cx_p, pw, ph, tilt_x in ((0.0, 0.095, 0.885, 0.0), (-0.115, 0.085, 0.840, -0.025), (0.115, 0.085, 0.840, 0.025)):
        t_p = np.linspace(0, math.pi, 13)
        px = cx_p + np.cos(t_p) * pw + tilt_x * np.sin(t_p)
        pz = sh + 0.03 + np.sin(t_p) * (ph - sh - 0.03)
        py = -0.165 - 0.068 * np.sin(t_p) ** 0.8
        g.merge(rod(np.c_[px, py, pz], 0.0062, 'IRON', ic, 5))

    # Graceful continuous curved armrests curling back into the outer frame
    for sx in (-1, 1):
        arm = catmull([
            (sx * 0.218, -0.205, 0.68),
            (sx * 0.255, -0.06, 0.665),
            (sx * 0.245, 0.10, 0.635),
            (sx * 0.215, 0.165, 0.56),
            (sx * 0.192, 0.145, sh + 0.01),
        ], 3)
        g.merge(rod(arm, 0.0085, 'IRON', ic, 6))
    return g


def rustic_wood_chair(seed=0):
    """Photo 3 / Photo B rustic Roman trattoria oak ladder-back chair with woven rush/straw seat."""
    rng = rng_(seed)
    g = Geo()
    wc = jitter(rng, hexc('#52331c', 0.16), 0.06, 0.01)
    wc_d = mulc(wc, 0.88)
    straw = jitter(rng, hexc('#c8a05c', 0.14), 0.05, 0.008)
    sh = 0.455

    # Tapered oak legs (front + continuous tall back posts with slight rake)
    for sx in (-1, 1):
        # Front leg
        g.merge(along(np.array([[sx * 0.198, 0.195, 0.0], [sx * 0.190, 0.185, sh]]),
                      rect_section(0.036, 0.036, 0.006), 'WOOD', wc, scale=np.array([0.82, 1.0])))
        # Continuous back post rising to z = 0.93 with gentle backward curve + finial tip
        bp = catmull([[sx * 0.198, -0.200, 0.0], [sx * 0.188, -0.185, sh], [sx * 0.192, -0.212, 0.70], [sx * 0.198, -0.238, 0.925]], 2)
        g.merge(along(bp, rect_section(0.036, 0.034, 0.006), 'WOOD', wc, up=(1, 0, 0)))
        g.merge(sphere(0.018, 'WOOD', wc, 1, (1, 1, 1.2), (sx * 0.198, -0.238, 0.935)))
    # Double H-stretchers
    for sy, zs in ((0.188, 0.15), (-0.188, 0.17)):
        g.merge(rod([[-0.188, sy, zs], [0.188, sy, zs]], 0.012, 'WOOD', wc_d, 7))
    for sx in (-0.190, 0.190):
        for zs in (0.12, 0.22):
            g.merge(rod([[sx, -0.188, zs], [sx, 0.188, zs]], 0.011, 'WOOD', wc_d, 7))
    # Seat rail apron
    for sy in (-0.185, 0.185):
        g.merge(rbox(0.39, 0.028, 0.048, 0.006, 'WOOD', wc, (0, sy, sh - 0.015)))
    for sx in (-0.185, 0.185):
        g.merge(rbox(0.028, 0.39, 0.048, 0.006, 'WOOD', wc, (sx, 0, sh - 0.015)))

    # Woven rush/straw seat pad (4-quadrant woven cushion profile matching real Italian osteria rush seats!)
    def _rush_surf(u, v):
        x = (u * 2 - 1) * 0.176
        y = (v * 2 - 1) * 0.176
        # Slight central dip + puffed edges of real twisted rush cord
        r2 = (u * 2 - 1) ** 2 + (v * 2 - 1) ** 2
        z = sh + 0.012 + 0.016 * np.clip(1.0 - r2 * 0.35, 0, 1) * (1.0 - 0.28 * np.exp(-r2 * 4.0))
        return np.c_[x, y, z], np.tile([0.0, 0.0, 1.0], (len(u), 1))
    g.merge(PF.weave(_rush_surf, 9, 10, 0.0038, 'WICKER', straw, rng=rng, back=False, gap=0.06))
    g.merge(rbox(0.34, 0.34, 0.022, 0.006, 'WICKER', mulc(straw, 0.80), (0, 0, sh - 0.002)))

    # 3 curved arched oak backrest slats (matching Photo 3 & Photo B!)
    for zb, h_sl, arch_z in ((0.615, 0.056, 0.012), (0.745, 0.060, 0.016), (0.875, 0.068, 0.022)):
        u_s = np.linspace(-1, 1, 9)
        y_b = -0.188 - 0.050 * ((zb - sh) / (0.925 - sh))
        pts_sl = np.c_[u_s * 0.186, y_b + 0.020 * (1 - u_s * u_s), zb + arch_z * (1 - u_s * u_s)]
        g.merge(along(pts_sl, rect_section(h_sl, 0.018, 0.004), 'WOOD', jitter(rng, wc, 0.04), up=(0, 0.15, 1)))
    return g


def pizzeria_table(seed=0, w=1.08, d=0.90, style='indoor'):
    """Roman pizzeria table with REAL PBD draped tablecloths (indoor) or organically folded kraft paper (veranda),
    and complete Piazza-grade mise en place (plates, cutlery, folded napkins, wine glasses, bottle, bread basket, candle)."""
    rng = rng_(seed)
    g = Geo()
    h = 0.745

    if style == 'veranda':
        # Photo A: Scrolled black cast-iron pedestal + thick speckled granite slab + organically folded kraft paper sheet!
        ic = hexc('#202428', 0.16)
        g.merge(revolve([(0.036, 0.08), (0.048, 0.12), (0.036, 0.22), (0.032, h - 0.08), (0.095, h - 0.04), (0.095, h - 0.028)], 'IRON', ic, n=14))
        for k in range(4):
            a = k * TAU / 4 + math.pi / 4
            ca, sa = math.cos(a), math.sin(a)
            leg_p = catmull([
                (ca * 0.03, sa * 0.03, 0.28),
                (ca * 0.16, sa * 0.16, 0.18),
                (ca * 0.30, sa * 0.30, 0.05),
                (ca * 0.38, sa * 0.38, 0.015),
            ], 3)
            g.merge(bar(leg_p, 0.024, 0.014, 'IRON', ic, 0.003, up=(0, 0, 1)))
            g.merge(revolve([(0.004, 0), (0.022, 0), (0.020, 0.016), (0.010, 0.020)], 'IRON', ic, n=8), T(ca * 0.38, sa * 0.38, 0.0))
        g.merge(rbox(w, d, 0.038, 0.010, 'GRANITE', hexc('#d0c9be', 0.12), (0, 0, h - 0.018), sub=(3, 3, 1)))
        # Organically folded & draped kraft paper sheet ('carta paglia', signature Photo A!)
        nx_p, ny_p = 15, 13
        ux = np.linspace(-1, 1, nx_p)
        vy = np.linspace(-1, 1, ny_p)
        Ux, Vy = np.meshgrid(ux, vy, indexing='ij')
        pw_h, pd_h = w * 0.56, d * 0.56
        Xp = Ux * pw_h
        Yp = Vy * pd_h
        # Center rests flat on granite; edges overhang slightly and curl/fold organically like kraft paper!
        over_x = np.maximum(0.0, np.abs(Xp) - w * 0.48)
        over_y = np.maximum(0.0, np.abs(Yp) - d * 0.48)
        over = np.hypot(over_x, over_y)
        crinkle = 0.006 * np.sin(Xp * 9.5 + seed * 1.7) * np.cos(Yp * 8.2 + seed)
        corner_lift = 0.022 * np.exp(-((np.abs(Ux) - 0.88) ** 2 + (np.abs(Vy) - 0.88) ** 2) / 0.10) * np.sign(np.sin(seed + Ux * 2.1 + Vy * 1.3))
        Zp = h + 0.004 + crinkle * np.clip(over * 8.0 + 0.25, 0, 1) - over * 0.58 + np.maximum(0.0, corner_lift) * 0.55
        paper_c = jitter(rng, hexc('#e6d4ae', 0.06), 0.022)
        Pq = np.stack([Xp, Yp, Zp], -1)
        g_pap = grid(Pq, 'PAPER', paper_c, 'arc').facing(np.array([0, 0, 1.0]))
        g_pap.merge(grid(Pq - np.array([0, 0, 0.003]), 'PAPER', mulc(paper_c, 0.90), 'arc').facing(np.array([0, 0, -1.0])))
        g.merge(g_pap, Rz(float(rng.uniform(-0.07, 0.07))))
        zt = h + 0.009
    else:
        # Photo 3: Dark oak legs + REAL PBD draped dusty-rose/salmon tablecloth + soft blush top-cloth overlay!
        oak_leg = hexc('#352115', 0.20)
        for sx in (-1, 1):
            for sy in (-1, 1):
                g.merge(rbox(0.048, 0.048, h - 0.05, 0.007, 'WOOD', oak_leg, (sx * (w * 0.5 - 0.10), sy * (d * 0.5 - 0.10), (h - 0.05) * 0.5)))
        # Lower draped dusty-rose/salmon cloth via Piazza's real PBD cloth simulator (wind=0.0 indoors!)
        var = int(seed) % 3
        P_lo, U_lo, V_lo = PF.drape_cloth(w, d, 0.30, h, var, kind='box', n_top=6, n_over=7)
        base_c = jitter(rng, hexc('#c4756e', 0.0), 0.018, 0.005)
        g.merge(PF.cloth_geo(P_lo, U_lo, V_lo, h, base_c, seed=seed, wind=0.0, hem=True))
        # Upper crisp warm-blush/ivory topper cloth draped smoothly on top (authentic contrast with terracotta floor!)
        P_hi, U_hi, V_hi = PF.drape_cloth(w * 0.96, d * 0.94, 0.14, h + 0.010, (var + 1) % 3, kind='box', n_top=6, n_over=5)
        top_c = jitter(rng, hexc('#f4dad2', 0.0), 0.015, 0.004)
        g.merge(PF.cloth_geo(P_hi, U_hi, V_hi, h + 0.010, top_c, seed=seed + 17, wind=0.0, hem=True))
        zt = h + 0.017

    # Full mise en place for 4 guests: ceramic plates, folded napkins, forks & knives, wine glasses, bottle, bread basket & candle!
    band = jitter(rng, hexc('#8c2e2e', 0.05), 0.04)
    for sy_s in (-1, 1):
        for sx_s in (-1, 1):
            px, py = sx_s * w * 0.25, sy_s * d * 0.27
            ry_p = (0.0 if sy_s < 0 else math.pi) + float(rng.uniform(-0.05, 0.05))
            mp = T(px, py, zt) @ Rz(ry_p)
            g.merge(PT.plate(r=0.128, h=0.019, band=band, n=14), mp)
            g.merge(PT.napkin(0.11, 0.075, hexc('#f2e8dc' if style == 'veranda' else '#f4dcd6', 0.0), seed=seed + sx_s * 3 + sy_s), mp @ T(0, 0, 0.010) @ Rz(0.22))
            g.merge(PT.cutlery('fork', 0.185), mp @ T(-0.155, -0.01, 0.0) @ Rz(float(rng.uniform(-0.04, 0.04))))
            g.merge(PT.cutlery('knife', 0.195), mp @ T(0.152, -0.01, 0.0) @ Rz(float(rng.uniform(-0.04, 0.04))))
            if style == 'veranda':
                # Photo A detail: upturned water tumblers sitting neatly above plates!
                g.merge(revolve([(0.004, 0.088), (0.030, 0.088), (0.036, 0.004), (0.034, 0.0), (0.032, 0.006), (0.027, 0.082), (0.004, 0.082)],
                                'GLASS', hexc('#eef4f6', 0.16), n=10), mp @ T(0.09, 0.125, 0.0))
            else:
                g.merge(PT.wine_glass(fill=float(rng.uniform(0.15, 0.38)), n=10), mp @ T(0.105, 0.125, 0.0))
    # Centerpiece: wine bottle, woven bread basket with rolls, olive oil cruet, glass candle jar!
    g.merge(PT.bottle(h=0.295, glass='#244824', n=12, label=True, seed=seed), T(0.14, 0.02, zt))
    bk = PT.basket(rx=0.105, ry=0.075, h=0.052, seed=seed)
    bk.merge(PT.bread_roll(0.030, seed), T(-0.028, 0.0, 0.010))
    bk.merge(PT.bread_roll(0.028, seed + 1), T(0.030, 0.014, 0.012) @ Rz(0.9))
    bk.merge(PT.bread_roll(0.027, seed + 2), T(0.0, -0.022, 0.018) @ Rz(2.1))
    g.merge(bk, T(-0.15, -0.01, zt) @ Rz(0.35))
    g.merge(PT.candle_jar(power=0.88), T(0.0, 0.0, zt))
    return g


# ====================================================================
# VERANDA RIBBED-GLASS HANGING LANTERN (PHOTO A)
# ====================================================================
def pendant_lantern(z_top, z_lamp, globe_col='#ffbe66', power=1.22):
    """Photo A vintage wrought-iron & fluted/ribbed-glass hanging lantern (amber or aquamarine)."""
    g = Geo()
    ic = hexc('#1e2024', 0.16)
    brass = hexc('#9c7a40', 0.22)

    # Ceiling rose + chain links descending to lantern ring
    g.merge(revolve([(0.005, z_top), (0.042, z_top), (0.042, z_top - 0.016), (0.018, z_top - 0.028), (0.006, z_top - 0.034)], 'IRON', ic, n=12))
    z_hook = z_lamp + 0.23
    n_links = max(3, int((z_top - 0.03 - z_hook) / 0.034))
    for k in range(n_links):
        zl = z_top - 0.045 - k * ((z_top - 0.045 - z_hook) / max(n_links, 1))
        m_lk = T(0, 0, zl) @ (Rx(math.pi / 2) if k % 2 == 0 else Ry(math.pi / 2) @ Rx(math.pi / 2))
        g.merge(torus(0.012, 0.0028, 'IRON', ic, 0.0, 8, 4, squash=1.45), m_lk)

    # Ornate scalloped iron canopy cap + bottom finial
    cap = cat([(0.004, 0.23)], [(0.022, 0.215)], bez((0.024, 0.20), (0.065, 0.165), (0.125, 0.135), (0.145, 0.110), 5),
              [(0.142, 0.098)], [(0.095, 0.112)], [(0.030, 0.160)])
    g.merge(revolve(cap, 'IRON', ic, n=18), T(0, 0, z_lamp))
    g.merge(revolve(cat([(0.002, -0.225)], bez((0.002, -0.225), (0.020, -0.215), (0.022, -0.190), (0.014, -0.175), 3),
                        [(0.042, -0.155)], [(0.056, -0.142)], [(0.044, -0.138)]), 'IRON', ic, n=14), T(0, 0, z_lamp))

    # Fluted / vertically ribbed tear-drop glass globe (high-res 24-gon with 12-rib displacement!)
    gl_prof = cat([(0.038, -0.145)], bez((0.042, -0.140), (0.105, -0.115), (0.132, -0.035), (0.126, 0.035), 7),
                  bez((0.126, 0.035), (0.115, 0.088), (0.088, 0.112), (0.048, 0.124), 4))
    g.merge(revolve(gl_prof, 'LAMP', hexc(globe_col, power), n=24,
                    disp=lambda A, R, Z: (R * (1.0 + 0.062 * np.cos(A * 12)), Z)), T(0, 0, z_lamp))
    # Brass collar band around upper neck
    g.merge(torus(0.098, 0.007, 'BRASS', brass, z_lamp + 0.102, 18, 6))

    # 6-ribbed wrought-iron scrolled wire cage embracing the ribbed globe (signature Photo A!)
    for k in range(6):
        a = k * TAU / 6 + 0.25
        ca, sa = math.cos(a), math.sin(a)
        rib = catmull([
            (ca * 0.055, sa * 0.055, z_lamp + 0.125),
            (ca * 0.132, sa * 0.132, z_lamp + 0.055),
            (ca * 0.142, sa * 0.142, z_lamp - 0.020),
            (ca * 0.112, sa * 0.112, z_lamp - 0.105),
            (ca * 0.045, sa * 0.045, z_lamp - 0.152),
        ], 3)
        g.merge(rod(rib, 0.0052, 'IRON', ic, 5))
    # Decorative mid-waist wire ring
    g.merge(torus(0.140, 0.0048, 'IRON', ic, z_lamp - 0.010, 20, 5))
    return g


# ====================================================================
# PHOTO 2: BAR / CASSA BOOTH + 4-TAP BRASS TOWER + SWING KITCHEN DOORS
# ====================================================================
def _beer_mug(r=0.040, h=0.148):
    """Clear thick-bottomed glass beer mug with curved C-handle."""
    g = Geo()
    gc = hexc('#eef4f8', 0.22)
    prof = [(0.004, 0.0), (r * 0.94, 0.0), (r, 0.012), (r * 1.05, h), (r * 0.94, h), (r * 0.88, 0.022), (0.004, 0.022)]
    g.merge(revolve(prof, 'GLASS', gc, n=10))
    hdl = catmull([(r * 1.02, 0.0, h * 0.78), (r * 1.62, 0.0, h * 0.74), (r * 1.64, 0.0, h * 0.34), (r * 1.00, 0.0, h * 0.24)], 2)
    g.merge(rod(hdl, 0.0065, 'GLASS', gc, 5))
    return g


def cassa_bar_counter(rng, rects):
    """Photo 2: Immediately LEFT on entry — sculpted warm-walnut CASSA & bar booth, 4-tap sculpted copper/brass
    beer tower with foaming mugs, varied Italian aperitivo/liquor bottles, espresso machine, upside-down hanging
    stemware, mosaic watering can with cascading plant, twin green vintage lanterns, hanging CASSA plaque,
    AND double warm-walnut swing kitchen doors with riveted portholes, embossed brass push-plates & kitchen alcove."""
    g = Geo()
    w, d, h = 1.68, 2.78, 1.04
    oak = hexc('#583722', 0.14)
    oak_mid = hexc('#744b2f', 0.12)
    brass = hexc('#e6b44c', 0.04)
    brass_d = hexc('#b87836', 0.08)
    copper = hexc('#cf7940', 0.06)
    chrome = hexc('#dce2e8', 0.06)
    granite = hexc('#cbc1b0', 0.12)

    # 1. Sculpted front bar counter with recessed toe-kick & 3 raised molded panels
    g.merge(rbox(0.50, d - 0.06, 0.12, 0.008, 'WOOD', mulc(oak, 0.75), (w * 0.5 - 0.31, 0, 0.06)))  # recessed plinth
    g.merge(rbox(0.56, d, h - 0.16, 0.014, 'WOOD', oak, (w * 0.5 - 0.28, 0, 0.12 + (h - 0.16) * 0.5), sub=(2, 4, 2)))
    for py_p in (-0.86, 0.0, 0.86):
        g.merge(rbox(0.032, 0.72, 0.62, 0.010, 'WOOD', oak_mid, (w * 0.5 + 0.006, py_p, 0.54)))
        g.merge(rbox(0.022, 0.58, 0.48, 0.008, 'WOOD', oak, (w * 0.5 + 0.020, py_p, 0.54)))
    # Side counter return + beveled speckled granite top + soft blush-pink bar cloth
    g.merge(rbox(w, 0.46, h - 0.06, 0.014, 'WOOD', oak, (0, -d * 0.5 + 0.23, (h - 0.06) * 0.5)))
    g.merge(rbox(0.70, d + 0.12, 0.062, 0.012, 'GRANITE', granite, (w * 0.5 - 0.23, 0, h - 0.016), sub=(2, 5, 1)))
    # Draped blush-pink bar mat with soft edge overhang
    g.merge(rbox(0.56, d - 0.12, 0.012, 0.005, 'FABRIC', hexc('#e6a8a0', 0.06), (w * 0.5 - 0.24, 0, h + 0.021)))

    # 2. Heavy dark-oak booth framing posts, lattice side panel (Photo 2 left!) & molded top cornice
    h_top = 2.26
    for py in (-d * 0.5 + 0.06, d * 0.5 - 0.06):
        g.merge(rbox(0.11, 0.11, h_top, 0.010, 'WOOD', oak, (w * 0.5 - 0.06, py, h_top * 0.5)))
        g.merge(rbox(0.11, 0.11, h_top, 0.010, 'WOOD', oak, (-w * 0.5 + 0.06, py, h_top * 0.5)))
    # Left diagonal wooden lattice window on the bar side (visible in Photo 2 left!)
    for k in range(5):
        g.merge(bar([[-0.56 + k * 0.22, -d * 0.5 + 0.08, 1.12], [-0.14 + k * 0.22, -d * 0.5 + 0.08, 2.12]], 0.020, 0.020, 'WOOD', oak_mid))
        g.merge(bar([[-0.14 + k * 0.22, -d * 0.5 + 0.08, 1.12], [-0.56 + k * 0.22, -d * 0.5 + 0.08, 2.12]], 0.020, 0.020, 'WOOD', oak_mid))
    # Molded cornice header + hanging 'CASSA' wooden sign
    g.merge(rbox(w + 0.12, d + 0.14, 0.11, 0.012, 'WOOD', oak, (0.0, 0, h_top)))
    g.merge(rbox(w + 0.20, d + 0.22, 0.045, 0.010, 'WOOD', oak_mid, (0.0, 0, h_top + 0.065)))
    # Hanging 'CASSA' plaque dangling from top right front of bar canopy (Photo C!)
    g.merge(rbox(0.024, 0.44, 0.15, 0.005, 'WOOD', oak_mid, (w * 0.5 + 0.04, 0.15, h_top + 0.26)))
    sign_quad(g, [w * 0.5 + 0.054, -0.06, h_top + 0.19], [w * 0.5 + 0.054, 0.36, h_top + 0.19],
              [w * 0.5 + 0.054, 0.36, h_top + 0.33], [w * 0.5 + 0.054, -0.06, h_top + 0.33], rects['cassa_sign'])

    # 3. SCULPTED 4-TAP BRASS BEER DISPENSER TOWER (centerpiece of Photo 2!)
    bx_t, by_t = w * 0.5 - 0.22, 0.04
    # Perforated stainless steel drip tray with recessed dark grate slots
    g.merge(rbox(0.26, 0.54, 0.032, 0.006, 'METAL', chrome, (bx_t + 0.09, by_t, h + 0.036)))
    for sy_g in np.linspace(-0.22, 0.22, 11):
        g.merge(box(0.20, 0.014, 0.006, 'IRON', hexc('#22262b', 0.20), c=(bx_t + 0.09, by_t + sy_g, h + 0.054)))
    # Turned sculpted copper-and-brass column pedestal with ribbed rings & chrome collars
    col_p = cat([(0.005, 0.0)], [(0.092, 0.0)], [(0.096, 0.025)], [(0.072, 0.048)],
                bez((0.064, 0.068), (0.048, 0.16), (0.052, 0.28), (0.072, 0.36), 6),
                [(0.084, 0.39)], [(0.074, 0.41)], [(0.005, 0.42)])
    g.merge(revolve(col_p, 'METAL', copper, n=20), T(bx_t - 0.05, by_t, h + 0.022))
    for zr_t, rr_t in ((0.032, 0.096), (0.21, 0.056), (0.385, 0.085)):
        g.merge(torus(rr_t, 0.009, 'BRASS', brass, h + 0.022 + zr_t, 18, 6), T(bx_t - 0.05, by_t, 0))
    # Horizontal brushed-copper bridge housing + sculpted brass end-caps
    g.merge(revolve([(0.005, -0.33), (0.048, -0.32), (0.054, -0.28), (0.054, 0.28), (0.048, 0.32), (0.005, 0.33)], 'METAL', copper, n=18),
            T(bx_t - 0.05, by_t, h + 0.415) @ Rx(math.pi / 2))
    for sy_cap in (-0.31, 0.31):
        g.merge(torus(0.052, 0.010, 'BRASS', brass, 0.0, 16, 6), T(bx_t - 0.05, by_t + sy_cap, h + 0.415) @ Rx(math.pi / 2))
    badge_cols = ['#9e2428', '#224a78', '#b88628', '#245832']
    for ti, dy_t in enumerate((-0.21, -0.07, 0.07, 0.21)):
        # Sculpted oval/round brass medallion with colored brewery emblem + chrome collar
        g.merge(revolve([(0.005, -0.016), (0.058, -0.016), (0.060, 0.0), (0.054, 0.016), (0.005, 0.018)], 'BRASS', brass, n=16),
                T(bx_t + 0.00, by_t + dy_t, h + 0.515) @ Ry(math.pi / 2) @ S(1.15, 1.0, 1.0))
        g.merge(revolve([(0.004, 0.018), (0.042, 0.018), (0.042, 0.023), (0.004, 0.023)], 'CERAMIC', hexc(badge_cols[ti], 0.06), n=12),
                T(bx_t + 0.00, by_t + dy_t, h + 0.515) @ Ry(math.pi / 2) @ S(1.15, 1.0, 1.0))
        # Tap body, curved chrome nozzle & turned walnut-and-brass lever handle
        g.merge(rod([[bx_t - 0.03, by_t + dy_t, h + 0.415], [bx_t + 0.085, by_t + dy_t, h + 0.405], [bx_t + 0.095, by_t + dy_t, h + 0.325]],
                    [0.015, 0.012, 0.008], 'METAL', chrome, 8))
        g.merge(rod([[bx_t + 0.065, by_t + dy_t, h + 0.425], [bx_t + 0.045, by_t + dy_t, h + 0.545]], [0.006, 0.012], 'WOOD', oak_mid, 7))
        g.merge(sphere(0.016, 'BRASS', brass, 1, (1, 1, 1.3), (bx_t + 0.042, by_t + dy_t, h + 0.562)))
    # 2 Freshly poured golden draft beers with creamy white foam sitting right on the drip tray!
    for dy_p in (-0.12, 0.14):
        g.merge(_beer_mug(0.039, 0.146), T(bx_t + 0.095, by_t + dy_p, h + 0.056) @ Rz(0.5))
        g.merge(revolve([(0.004, 0.024), (0.033, 0.024), (0.035, 0.118), (0.004, 0.118)], 'FOOD', hexc('#dfa028', 0.08), n=10),
                T(bx_t + 0.095, by_t + dy_p, h + 0.056))
        g.merge(revolve([(0.004, 0.118), (0.036, 0.118), (0.037, 0.144), (0.028, 0.152), (0.004, 0.152)], 'FOOD', hexc('#faf4e4', 0.04), n=10),
                T(bx_t + 0.095, by_t + dy_p, h + 0.056))

    # 4. DENSE ROWS OF REAL HANDLED BEER MUGS ON BOTH SIDES OF THE TOWER (Photo 2!)
    mug_tpl = _beer_mug(0.038, 0.142)
    for gy_row in (-1.08, -0.96, -0.84, -0.72, -0.60, -0.48, 0.52, 0.64, 0.76, 0.88, 1.00, 1.12):
        for gx_row in (w * 0.5 - 0.10, w * 0.5 - 0.22, w * 0.5 - 0.34):
            if abs(gy_row) < 0.50 and gx_row > w * 0.5 - 0.15:
                continue
            g.merge(mug_tpl, T(gx_row + float(rng.uniform(-0.008, 0.008)), gy_row + float(rng.uniform(-0.008, 0.008)), h + 0.026) @ Rz(float(rng.uniform(-0.35, 0.35))))

    # 5. BACK BAR: STAINLESS ESPRESSO MACHINE, POS, SHELVES WITH HANGING STEMWARE & VARIED BOTTLES
    # Professional stainless steel 2-group espresso machine with stacked espresso cups on top
    ex, ey = -w * 0.5 + 0.32, -0.62
    g.merge(rbox(0.44, 0.72, 0.42, 0.018, 'METAL', chrome, (ex, ey, h + 0.21)))
    g.merge(rbox(0.18, 0.68, 0.16, 0.012, 'IRON', hexc('#202428', 0.16), (ex + 0.18, ey, h + 0.34)))
    for dy_e in (-0.18, 0.18):
        g.merge(rod([[ex + 0.22, ey + dy_e, h + 0.26], [ex + 0.38, ey + dy_e, h + 0.22]], 0.012, 'IRON', hexc('#1a1c20', 0.18), 6))
    for ci_e in range(6):
        g.merge(PT.espresso_cup(), T(ex - 0.06 + (ci_e % 2) * 0.11, ey - 0.22 + (ci_e // 2) * 0.16, h + 0.425))
    # Cash register & POS terminal on mid-shelf
    g.merge(rbox(0.32, 0.42, 0.24, 0.016, 'IRON', hexc('#22262c', 0.16), (w * 0.5 - 0.54, -0.82, h + 0.14)))
    g.merge(rbox(0.14, 0.18, 0.10, 0.008, 'PAPER', hexc('#e6e2d6', 0.08), (0, 0, 0)), T(w * 0.5 - 0.44, -0.78, h + 0.29) @ Ry(-0.35))

    # Back wall warm cream tile panel behind shelves + 2 shelves with hanging upside-down wine glasses & dense bottles!
    for si, zs in enumerate((1.52, 1.90)):
        g.merge(rbox(0.34, d - 0.20, 0.028, 0.005, 'WOOD', oak_mid, (-w * 0.5 + 0.24, 0, zs)))
        if si == 0:
            # Hanging upside-down wine glasses along lower shelf underside (exact Photo 2!)
            for gi in range(14):
                gy_g = -0.35 + gi * 0.11
                if gy_g < d * 0.44:
                    g.merge(PT.wine_glass(fill=0.0, n=8), T(-w * 0.5 + 0.28, gy_g, zs - 0.008) @ Rx(math.pi))
        # Natural organic clusters of Italian aperitivo, wine, grappa & liqueur bottles (varied heights, widths & colors — NO military line!)
        b_groups = [(-1.08, 0.31, '#b82226', 1.12), (-0.96, 0.24, '#e07a18', 1.25), (-0.85, 0.33, '#224824', 0.92),
                    (-0.56, 0.27, '#e2c846', 1.05), (-0.42, 0.21, '#6c3818', 1.32), (-0.28, 0.30, '#2a4d28', 0.96),
                    ( 0.06, 0.34, '#1e3820', 0.95), ( 0.18, 0.25, '#8c202a', 1.20), ( 0.34, 0.29, '#c86a1e', 1.08),
                    ( 0.68, 0.23, '#3c2416', 1.35), ( 0.84, 0.32, '#244a22', 0.98), ( 0.98, 0.26, '#d8b638', 1.10)]
        for bi, (by, bh, gc, sc_w) in enumerate(b_groups):
            if si == 1 and bi in (2, 7):
                # Vintage ceramic coffee/biscuit canister breaking up bottle repetition!
                g.merge(revolve([(0.005, 0.0), (0.065, 0.0), (0.068, 0.15), (0.060, 0.175), (0.064, 0.195), (0.005, 0.205)],
                                'CERAMIC', hexc('#efe6d4' if bi == 2 else '#c45238', 0.08), n=12),
                        T(-w * 0.5 + 0.24, by, zs + 0.016))
                continue
            by_j = by + float(rng.uniform(-0.025, 0.025))
            bx_j = -w * 0.5 + 0.22 + float(rng.uniform(-0.055, 0.055))
            g.merge(PT.bottle(h=bh + (0.02 if si == 0 else -0.02), glass=gc, n=9, label=True, seed=40 + si * 19 + bi),
                    T(bx_j, by_j, zs + 0.016) @ S(sc_w, sc_w, 1.0))
    # Warm under-canopy LED light bar
    g.merge(box(0.028, d - 0.24, 0.024, 'LAMP', hexc('#ffd48c', 1.15), c=(w * 0.5 - 0.14, 0, h_top - 0.07)))

    # 6. TOP OF BAR CANOPY DECORATIONS (signature Photo 2!):
    #    - Sculpted MOSAIC WATERING CAN with long spout, handle & overflowing green foliage!
    #    - Twin vintage wrought-iron & green-amber glass lanterns (PLG.lantern!)
    #    - Decorative green/amber decanters & round majolica wall plate behind!
    wx_c, wy_c, wz_c = w * 0.5 - 0.22, -0.74, h_top + 0.09
    # Mosaic watering can cylinder mapped with tile_mosaic!
    n_wc = 16
    a_wc = np.linspace(0, TAU, n_wc + 1)
    u0m, v0m, u1m, v1m = rects['tile_mosaic']
    Pw_can = np.stack([
        np.c_[wx_c + np.cos(a_wc) * 0.115, wy_c + np.sin(a_wc) * 0.115, np.full(n_wc + 1, wz_c)],
        np.c_[wx_c + np.cos(a_wc) * 0.132, wy_c + np.sin(a_wc) * 0.132, np.full(n_wc + 1, wz_c + 0.30)],
    ], 1)
    uv_wc = np.stack([
        np.c_[u0m + (u1m - u0m) * (a_wc / TAU), np.full(n_wc + 1, v0m)],
        np.c_[u0m + (u1m - u0m) * (a_wc / TAU), np.full(n_wc + 1, v1m)],
    ], 1)
    g_wc = grid(Pw_can, 'SIGN_ROMA', (1, 1, 1, 0), uv_wc)
    # Orient outward
    if face_normals(g_wc.V[0], g_wc.F[0])[0, 0] < 0:
        g_wc.F[0] = g_wc.F[0][:, ::-1]
        g_wc.UV[0] = g_wc.UV[0][:, ::-1]
    g.merge(g_wc)
    # Watering can spout + rose + handle
    g.merge(rod([[wx_c, wy_c - 0.11, wz_c + 0.05], [wx_c + 0.03, wy_c - 0.30, wz_c + 0.32]], [0.022, 0.012], 'METAL', chrome, 8))
    g.merge(revolve([(0.012, 0), (0.036, 0.03), (0.038, 0.038), (0.005, 0.040)], 'METAL', chrome, n=10), T(wx_c + 0.03, wy_c - 0.30, wz_c + 0.32) @ Rx(-0.85))
    g.merge(rod(catmull([[wx_c, wy_c + 0.12, wz_c + 0.28], [wx_c, wy_c + 0.22, wz_c + 0.18], [wx_c, wy_c + 0.12, wz_c + 0.06]], 2), 0.012, 'METAL', chrome, 6))
    # Cascading airy foliage spilling out of the mosaic watering can!
    for kf in range(18):
        af = kf * TAU / 18 + float(rng.uniform(-0.15, 0.15))
        rf = float(rng.uniform(0.08, 0.34))
        zf = wz_c + 0.32 + float(rng.uniform(0.04, 0.32))
        g.merge(rod([[wx_c, wy_c, wz_c + 0.27], [wx_c + math.cos(af) * rf, wy_c + math.sin(af) * rf, zf]], 0.005, 'LEAF', hexc('#385a26', 0.20), 4))
        for sf in range(3):
            t_s = 0.45 + sf * 0.26
            g.merge(sphere(0.045, 'LEAF', jitter(rng, hexc('#466e2c', 0.20), 0.08), 0, (1.3, 0.8, 0.6),
                           (wx_c + math.cos(af) * rf * t_s, wy_c + math.sin(af) * rf * t_s, wz_c + 0.27 + (zf - wz_c - 0.27) * t_s)))

    # Bottles & decanter on top of bar canopy (kept clear of the hanging CASSA plaque!)
    for by_top, bh_top, bc_top in ((-0.38, 0.30, '#6aa034'), (-0.18, 0.26, '#d8a654'), (0.50, 0.34, '#244a24'), (0.68, 0.28, '#8a4818')):
        g.merge(PT.bottle(h=bh_top, glass=bc_top, n=10, label=True, seed=91), T(w * 0.5 - 0.16, by_top, wz_c))
    # Twin sculpted wrought-iron vintage lanterns on short pedestals at both ends of bar canopy!
    for li, ly_l in enumerate((-1.16, 0.96)):
        g.merge(revolve([(0.005, 0), (0.09, 0), (0.075, 0.025), (0.025, 0.045), (0.018, 0.16)], 'IRON', hexc('#1e2024', 0.18), n=12), T(w * 0.5 - 0.16, ly_l, wz_c))
        lan_g, _, _ = PLG.lantern(seed=50 + li, sides=4, w=0.22, wb=0.14, h=0.24, power=0.95, crown=False, muntin=False)
        g.merge(lan_g, T(w * 0.5 - 0.16, ly_l, wz_c + 0.16))
        g.merge(sphere(0.055, 'LAMP', hexc('#c8d868', 0.90), 1, (1, 1, 1), (w * 0.5 - 0.16, ly_l, wz_c + 0.27)))

    # 7. DOUBLE DARK-WOOD SWING KITCHEN DOORS (Photo 2 right!) + REAL RECESSED KITCHEN ALCOVE (NO BLOWN-OUT WHITE BOX!)
    kx = -w * 0.5 + 0.20
    ky0 = d * 0.5 + 0.12
    # Outer dark-oak door casing jambs & lintel
    g.merge(rbox(0.14, 0.09, 2.52, 0.008, 'WOOD', oak, (kx, ky0, 1.26)))
    g.merge(rbox(0.14, 0.09, 2.52, 0.008, 'WOOD', oak, (kx, ky0 + 2.02, 1.26)))
    g.merge(rbox(0.14, 2.12, 0.10, 0.008, 'WOOD', oak, (kx, ky0 + 1.01, 2.50)))
    # Shallow kitchen interior alcove visible through the round portholes & above the saloon doors!
    g.merge(box(0.04, 1.94, 2.44, 'WHITEWASH', hexc('#dde6e8', 0.08), c=(kx - 0.65, ky0 + 1.01, 1.25)))
    g.merge(rbox(0.50, 1.80, 0.36, 0.012, 'METAL', chrome, (kx - 0.42, ky0 + 1.01, 2.22)))  # stainless range hood inside!
    g.merge(rbox(0.42, 1.72, 0.04, 0.006, 'METAL', chrome, (kx - 0.45, ky0 + 1.01, 1.48)))  # kitchen pass shelf
    g.merge(box(0.08, 1.40, 0.04, 'LAMP', hexc('#eef6fa', 0.95), c=(kx - 0.42, ky0 + 1.01, 2.02)))  # subtle fluorescent strip inside hood!

    # 2 Swing Saloon Kitchen Door Leaves (h = 2.04 m, slightly ajar like Photo 2!)
    for side_k, y_hinge, yaw_k in ((0, ky0 + 0.05, 0.16), (1, ky0 + 1.97, -0.13)):
        m_kd = T(kx, y_hinge, 0.0) @ Rz(yaw_k)
        sgn = 1.0 if side_k == 0 else -1.0
        dy_l = sgn * 0.46
        # Main dark-oak slab with subtle bevelled edge rails
        g.merge(rbox(0.056, 0.90, 2.04, 0.010, 'WOOD', oak, (0, dy_l, 1.04)), m_kd)
        g.merge(rbox(0.068, 0.075, 2.02, 0.006, 'WOOD', oak_mid, (0, sgn * 0.045, 1.04)), m_kd)
        g.merge(rbox(0.068, 0.075, 2.02, 0.006, 'WOOD', oak_mid, (0, sgn * 0.875, 1.04)), m_kd)
        # Double-action brass spring hinges
        for zh in (0.34, 1.72):
            g.merge(rod([[0.0, sgn * 0.01, zh - 0.07], [0.0, sgn * 0.01, zh + 0.07]], 0.016, 'BRASS', brass_d, 8), m_kd)
        # Signature large circular polished brass push-plate at center seam (exact Photo 2!)
        y_edge = sgn * 0.77
        g.merge(revolve([(0.005, -0.032), (0.24, -0.032), (0.24, 0.032), (0.005, 0.032)], 'BRASS', hexc('#c49844', 0.08), n=22),
                m_kd @ T(0.0, y_edge, 1.02) @ Ry(math.pi / 2))
        # Round porthole window ('oblò') with riveted iron bezel ring & soft kitchen-glow glass!
        g.merge(revolve([(0.155, -0.040), (0.195, -0.040), (0.198, -0.032), (0.198, 0.032), (0.195, 0.040), (0.155, 0.040)], 'IRON', hexc('#202226', 0.16), n=20),
                m_kd @ T(0.0, dy_l, 1.56) @ Ry(math.pi / 2))
        for kr in range(8):
            ar = kr * TAU / 8
            g.merge(sphere(0.008, 'BRASS', brass, 0, (0.6, 1, 1), (0.042, dy_l + math.cos(ar) * 0.176, 1.56 + math.sin(ar) * 0.176)), m_kd)
        g.merge(revolve([(0.005, -0.032), (0.156, -0.032), (0.156, 0.032), (0.005, 0.032)], 'LAMP', hexc('#e8f4f8', 0.58), n=18),
                m_kd @ T(0.0, dy_l, 1.56) @ Ry(math.pi / 2))
    return g


# ====================================================================
# PHOTO 3: VINTAGE BRASS-DOME ESPRESSO MACHINE + WHEELING TROLLEY
# ====================================================================
def espresso_and_trolley(rng, rects):
    """Photo 3 & Photo C centerpiece:
    1) Museum-grade vintage Italian hammered-copper & brass cupola espresso machine (Elektra Belle Epoque style!)
       with burnished copper fluted boiler, riveted brass bands, brass cup-warmer gallery rail with stacked
       porcelain espresso cups, readable pressure gauge, glass water-level sight tube, spread-wing brass eagle
       finial, sculpted chrome/copper brew groups with walnut portafilters & copper steam wands on a staved oak barrel!
    2) Wheeled warm-walnut serving trolley ('carrello') with 4 swivel casters, PBD-draped blush-ivory cloth,
       cutlery & woven wicker baskets filled with bread rolls and fruit!"""
    g = Geo()
    brass = hexc('#e8b84e', 0.04)
    brass_d = hexc('#b47c2e', 0.08)
    copper = hexc('#cd733c', 0.06)
    copper_d = hexc('#984e24', 0.10)
    chrome = hexc('#e2e8ee', 0.05)
    black = hexc('#222428', 0.16)
    oak = hexc('#5c3820', 0.16)
    oak_t = hexc('#6e4428', 0.14)

    # 1. STAVED OAK BARREL PEDESTAL (16 individual curved staves + 4 riveted iron hoops!)
    n_st = 16
    for k in range(n_st):
        a = k * TAU / n_st
        ca, sa = math.cos(a), math.sin(a)
        stave_c = jitter(rng, oak, 0.08, 0.01)
        zs_b = np.linspace(0.0, 0.84, 7)
        rs_b = 0.305 + 0.058 * np.sin(np.pi * zs_b / 0.84)
        pts_st = np.c_[ca * rs_b, sa * rs_b, zs_b]
        g.merge(bar(pts_st, 0.118, 0.028, 'WOOD', stave_c, 0.004, up=(ca, sa, 0)))
    g.merge(revolve([(0.005, 0.0), (0.30, 0.0), (0.35, 0.42), (0.30, 0.84), (0.005, 0.84)], 'WOOD', mulc(oak, 0.72), n=16))
    for zb in (0.08, 0.24, 0.60, 0.76):
        rb = 0.305 + 0.058 * math.sin(math.pi * zb / 0.84) + 0.016
        g.merge(revolve([(rb, zb - 0.018), (rb + 0.006, zb - 0.016), (rb + 0.006, zb + 0.016), (rb, zb + 0.018)], 'IRON', hexc('#26292e', 0.16), n=24))
    # Molded warm-walnut round tabletop resting on the barrel
    g.merge(revolve([(0.005, 0.84), (0.41, 0.84), (0.43, 0.865), (0.42, 0.89), (0.005, 0.89)], 'WOOD', hexc('#462a18', 0.14), n=24))

    # 2. SCULPTED VINTAGE TALL HAMMERED-COPPER & BRASS ESPRESSO MACHINE (z = 0.89 .. 2.04 m!)
    z0 = 0.89
    # Stepped molded antique-bronze plinth base with 4 brass claw/ball feet + circular stainless drip tray
    for k in range(4):
        a = k * TAU / 4 + math.pi / 4
        g.merge(sphere(0.028, 'BRASS', brass_d, 1, (1, 1, 0.75), (math.cos(a) * 0.25, math.sin(a) * 0.25, z0 + 0.015)))
    base_p = cat([(0.005, z0 + 0.02)], [(0.28, z0 + 0.02)], [(0.292, z0 + 0.042)], [(0.272, z0 + 0.075)],
                 [(0.284, z0 + 0.086)], [(0.266, z0 + 0.098)], [(0.242, z0 + 0.106)], [(0.005, z0 + 0.106)])
    g.merge(revolve(base_p, 'METAL', copper_d, n=28))
    g.merge(torus(0.286, 0.008, 'BRASS', brass, z0 + 0.042, 24, 6))
    g.merge(torus(0.280, 0.007, 'BRASS', brass, z0 + 0.086, 24, 6))
    # Perforated stainless drip tray grid on top of base lip
    g.merge(revolve([(0.16, z0 + 0.107), (0.262, z0 + 0.107), (0.262, z0 + 0.114), (0.16, z0 + 0.114)], 'METAL', chrome, n=24))
    for kd in range(18):
        ad = kd * TAU / 18
        g.merge(sphere(0.009, 'IRON', black, 0, (1, 1, 0.3), (math.cos(ad) * 0.22, math.sin(ad) * 0.22, z0 + 0.114)))

    # Tall vertical FLUTED BURNISHED-COPPER boiler cylinder + decorative riveted brass bands & fluted cupola dome!
    boil_cyl = [(0.176, z0 + 0.105), (0.194, z0 + 0.125), (0.194, z0 + 0.565), (0.192, z0 + 0.620)]
    g.merge(revolve(boil_cyl, 'METAL', copper, n=32,
                    disp=lambda A, R, Z: (R * (1.0 + 0.016 * np.cos(A * 16)), Z)))
    dome_p = cat(
        [(0.214, z0 + 0.575)], [(0.214, z0 + 0.608)], [(0.194, z0 + 0.622)],
        bez((0.194, z0 + 0.622), (0.190, z0 + 0.72), (0.145, z0 + 0.80), (0.068, z0 + 0.848), 8),
        [(0.078, z0 + 0.860)], [(0.046, z0 + 0.878)], [(0.024, z0 + 0.908)], [(0.004, z0 + 0.918)],
    )
    g.merge(revolve(dome_p, 'METAL', copper, n=32,
                    disp=lambda A, R, Z: (R * (1.0 + 0.018 * np.cos(A * 16) * (Z > z0 + 0.625) * (Z < z0 + 0.845)), Z)))
    # Contrasting gleaming brass waist & crown collars + brass rivets + upper cup-warmer gallery rail!
    for zb_r, rb_r in ((z0 + 0.135, 0.199), (z0 + 0.365, 0.200), (z0 + 0.588, 0.216), (z0 + 0.858, 0.078)):
        g.merge(torus(rb_r, 0.010, 'BRASS', brass, zb_r, 24, 6))
    for kr in range(16):
        ar = kr * TAU / 16
        g.merge(sphere(0.0085, 'BRASS', brass, 0, (1, 1, 1), (math.cos(ar) * 0.218, math.sin(ar) * 0.218, z0 + 0.592)))
        g.merge(sphere(0.0075, 'BRASS', brass, 0, (1, 1, 1), (math.cos(ar) * 0.202, math.sin(ar) * 0.202, z0 + 0.365)))
    # Vertical glass boiler water-level sight tube on side with brass end fittings!
    g.merge(rod([[0.0, 0.215, z0 + 0.19], [0.0, 0.215, z0 + 0.49]], 0.011, 'GLASS', hexc('#e8f4f8', 0.24), 8))
    for zs_f in (z0 + 0.18, z0 + 0.50):
        g.merge(revolve([(0.005, -0.016), (0.018, -0.016), (0.018, 0.016), (0.005, 0.016)], 'BRASS', brass, n=10), T(0.0, 0.215, zs_f))
    # 3 Porcelain espresso cups resting neatly on the stainless drip tray!
    for a_cup in (-0.55, 0.55, 2.35):
        g.merge(PT.espresso_cup(), T(math.cos(a_cup) * 0.225, math.sin(a_cup) * 0.225, z0 + 0.115))

    # Sculpted Brass Eagle Finial perched on orb atop the dome (signature Photo 3!)
    ze = z0 + 0.935
    g.merge(sphere(0.032, 'BRASS', brass, 2, (1, 1, 1), (0, 0, ze)))
    # Eagle body & head
    g.merge(sphere(0.034, 'BRASS', brass, 1, (0.85, 1.35, 1.25), (0, 0.01, ze + 0.055)))
    g.merge(sphere(0.022, 'BRASS', brass, 1, (1.0, 1.15, 1.0), (0, 0.035, ze + 0.100)))
    g.merge(rod([[0, 0.050, ze + 0.100], [0, 0.076, ze + 0.090]], [0.009, 0.002], 'BRASS', brass_d, 5))
    # Spread sculpted eagle wings sweeping gracefully up & outward!
    for sx in (-1, 1):
        wing = catmull([
            (sx * 0.018, 0.00, ze + 0.062),
            (sx * 0.085, -0.015, ze + 0.115),
            (sx * 0.165, -0.028, ze + 0.145),
            (sx * 0.135, -0.035, ze + 0.085),
            (sx * 0.055, -0.018, ze + 0.048),
        ], 2)
        g.merge(bar(wing, 0.022, 0.010, 'BRASS', brass, 0.003, up=(0, 1, 0)))

    # Readable Vintage Pressure Gauge on brass bezel facing -X (toward camera in Photo 3!) AND +X!
    for sx_g, ax_g in ((-1, '-x'), (1, '+x')):
        gx = sx_g * 0.205
        g.merge(revolve([(0.055, -0.018), (0.072, -0.018), (0.074, 0.016), (0.062, 0.022)], 'BRASS', brass_d, n=18),
                T(gx, 0.0, z0 + 0.50) @ Ry(math.pi / 2))
        sign_disc(g, (gx + sx_g * 0.018, 0.0, z0 + 0.50), ax_g, 0.060, rects['pressure_gauge'], n=18)

    # 3 Protruding Sculpted Chrome & Copper Brew Groups + Portafilters with Walnut Handles + Vertical Levers + Steam Wands!
    for ang_deg in (-145.0, 145.0, -35.0):
        ar = math.radians(ang_deg)
        m_grp = T(0, 0, z0) @ Rz(ar)
        # Protruding chrome & copper brew group housing + bell collar
        g.merge(rod([[0.17, 0.0, 0.35], [0.29, 0.0, 0.35]], 0.032, 'METAL', chrome, 12), m_grp)
        g.merge(revolve([(0.005, 0.25), (0.052, 0.26), (0.056, 0.30), (0.050, 0.38), (0.032, 0.42), (0.005, 0.43)], 'METAL', copper, n=18),
                m_grp @ T(0.28, 0.0, 0.0))
        g.merge(torus(0.054, 0.007, 'BRASS', brass, 0.30, 16, 5), m_grp @ T(0.28, 0.0, 0.0))
        # Chrome portafilter basket + twin spouts + turned walnut handle
        g.merge(revolve([(0.005, 0.21), (0.044, 0.22), (0.046, 0.26), (0.005, 0.26)], 'METAL', chrome, n=14), m_grp @ T(0.28, 0.0, 0.0))
        g.merge(rod([[0.32, 0.0, 0.24], [0.46, 0.0, 0.22]], [0.011, 0.019], 'WOOD', oak, 8), m_grp)
        g.merge(sphere(0.019, 'BRASS', brass, 1, (1, 1, 1), (0.465, 0.0, 0.22)), m_grp)
        # Extraction lever / curved chrome steam wand
        if ang_deg < 0:
            g.merge(rod([[0.28, 0.0, 0.42], [0.34, 0.0, 0.56]], [0.008, 0.011], 'METAL', chrome, 6), m_grp)
            g.merge(sphere(0.019, 'WOOD', oak, 1, (1, 1, 1.3), (0.345, 0.0, 0.575)), m_grp)
        else:
            wand = catmull([[0.19, 0.0, 0.48], [0.27, 0.0, 0.46], [0.30, 0.0, 0.34], [0.26, 0.0, 0.21]], 2)
            g.merge(rod(wand, 0.0065, 'METAL', chrome, 6), m_grp)
            g.merge(revolve([(0.005, 0), (0.026, 0), (0.026, 0.018), (0.005, 0.018)], 'IRON', black, n=10), m_grp @ T(0.23, 0.0, 0.49) @ Ry(math.pi / 2))

    # 3. ROLLING OAK SERVICE TROLLEY ('CARRELLO', exact Photo 3!) positioned at (+0.84, -0.50)
    tx, ty = 0.84, -0.50
    tw, td = 0.94, 0.56
    # 4 turned corner legs + 4 detailed swivel caster wheels
    for sx in (-tw * 0.45, tw * 0.45):
        for sy in (-td * 0.44, td * 0.44):
            g.merge(rod([[tx + sx, ty + sy, 0.11], [tx + sx, ty + sy, 0.82]], 0.022, 'WOOD', oak_t, 8))
            # Caster fork + rubber wheel
            g.merge(rbox(0.042, 0.034, 0.05, 0.006, 'METAL', chrome, (tx + sx, ty + sy, 0.085)))
            g.merge(revolve([(0.005, -0.016), (0.042, -0.016), (0.042, 0.016), (0.005, 0.016)], 'IRON', black, n=12),
                    T(tx + sx, ty + sy, 0.042) @ Rx(math.pi / 2))
    # Lower & upper framed oak trays + curved side push-handle!
    g.merge(rbox(tw, td, 0.036, 0.008, 'WOOD', oak_t, (tx, ty, 0.24)))
    g.merge(rbox(tw + 0.04, td + 0.04, 0.048, 0.010, 'WOOD', oak_t, (tx, ty, 0.80)))
    # Raised gallery rim around top tray + brass push handle at +X end
    for sy_r in (-td * 0.5, td * 0.5):
        g.merge(rbox(tw + 0.02, 0.024, 0.045, 0.005, 'WOOD', oak_t, (tx, ty + sy_r, 0.835)))
    g.merge(rod([[tx + tw * 0.5, ty - 0.22, 0.83], [tx + tw * 0.5 + 0.09, ty - 0.22, 0.88],
                 [tx + tw * 0.5 + 0.09, ty + 0.22, 0.88], [tx + tw * 0.5, ty + 0.22, 0.83]], 0.012, 'BRASS', brass_d, 7))
    # Soft PBD-draped blush-pink serving cloth over the top tray + cutlery & serving spoons!
    P_tc, U_tc, V_tc = PF.drape_cloth(tw * 0.90, td * 0.88, 0.09, 0.845, 2, kind='box', n_top=5, n_over=4)
    g.merge(PF.cloth_geo(P_tc, U_tc, V_tc, 0.845, hexc('#efb6ae', 0.0), seed=88, wind=0.0, hem=True), T(tx, ty, 0.0))
    for k_c in range(4):
        g.merge(PT.cutlery('knife' if k_c % 2 else 'fork', 0.21), T(tx - 0.22 + k_c * 0.12, ty + 0.02, 0.855) @ Rz(0.15 + k_c * 0.06))
    # Lower shelf: woven wicker baskets overflowing with bread rolls, red apples & grapes (exact Photo 3!)
    bk1 = PT.basket(rx=0.16, ry=0.13, h=0.095, tint=hexc('#9a6d3e', 0.14), seed=11)
    for k_b in range(5):
        a_b = k_b * TAU / 5
        bk1.merge(PT.bread_roll(0.036, 11 + k_b), T(math.cos(a_b) * 0.06, math.sin(a_b) * 0.045, 0.05 + (k_b % 2) * 0.018) @ Rz(a_b))
    g.merge(bk1, T(tx - 0.22, ty, 0.262) @ Rz(0.18))
    bk2 = PT.basket(rx=0.16, ry=0.13, h=0.095, tint=hexc('#8a5e34', 0.14), seed=12)
    for k_f, fk in enumerate(('tomatoes', 'oranges', 'lemons', 'peaches', 'tomatoes')):
        a_f = k_f * TAU / 5
        bk2.merge(PST.fruit(fk, 30 + k_f), T(math.cos(a_f) * 0.065, math.sin(a_f) * 0.045, 0.042))
    g.merge(bk2, T(tx + 0.22, ty, 0.262) @ Rz(-0.22))
    return g


# ====================================================================
# PHOTO 4: OPEN WOOD-FIRED PIZZA OVEN + BRICK GRILL + PIZZAIOLO COUNTER
# ====================================================================
def _organic_flame(height=0.45, rad=0.095, col_hex='#ff9a26', power=2.4, seed=0):
    """Curved organic multi-lobed flame tongue (never a rigid cone!)."""
    rng = rng_(seed)
    n_z = 9
    n_a = 10
    zs = np.linspace(0.0, 1.0, n_z)
    angs = np.linspace(0, TAU, n_a, endpoint=False)
    P = np.empty((n_z, n_a, 3))
    wx = float(rng.uniform(-0.04, 0.04))
    wy = float(rng.uniform(-0.03, 0.03))
    for i, t in enumerate(zs):
        r_env = rad * (math.sin(t * math.pi) ** 0.75) * (1.0 - 0.35 * t) + 0.004
        cx = wx * (t ** 1.4) + 0.022 * math.sin(t * 5.2 + seed)
        cy = wy * (t ** 1.4) + 0.018 * math.cos(t * 4.7 + seed)
        for j, a in enumerate(angs):
            lobe = 1.0 + 0.24 * math.sin(a * 3 + seed + t * 2.5)
            P[i, j] = [cx + math.cos(a) * r_env * lobe, cy + math.sin(a) * r_env * lobe * 0.72, t * height]
    g = grid(P, 'LAMP', hexc(col_hex, power), 'arc', closed_v=True)
    return g


def open_pizza_oven_station(rng, rects):
    """Photo 4: Open wood-fired pizza oven + brick grill + L-shaped speckled-granite pizzaiolo prep counter
    with glossy white tiles, recessed sink & chrome faucet, terracotta mushroom bowl with 18 sculpted mushrooms,
    3 tall white ceramic plate stacks, glass refrigerated topping vitrine with ingredient pans,
    3 framed sepia prints, carved 'La Mangiatoia' wooden plaque, copper wall pitchers, braided red chilis
    & matte-black industrial dome pendant lamp."""
    g = Geo()
    plaster = hexc('#f0e7d6', 0.04)
    tile_beige = hexc('#cbb082', 0.16)
    brick = hexc('#944330', 0.24)
    granite = hexc('#cdc4b4', 0.12)
    oak = hexc('#442a1a', 0.18)
    iron_d = hexc('#1e2024', 0.20)
    chrome = hexc('#cfd5dc', 0.10)
    copper = hexc('#c8763e', 0.06)

    # 1. FAR LEFT (x = -2.85..-1.72): RED-BRICK OPEN WOOD-FIRED GRILL HEARTH ('braciere', Photo 4 far left!)
    g.merge(rbox(1.12, 1.18, 0.92, 0.020, 'BRICK', brick, (-2.28, 0.32, 0.46), sub=(2, 2, 3)))
    g.merge(rbox(1.18, 1.24, 0.075, 0.012, 'STONEFINE', hexc('#b8ac98', 0.20), (-2.28, 0.32, 0.955)))
    # Recessed firebox back + glowing crimson embers + 3D charred coals + REAL WROUGHT-IRON GRILL GRATE!
    g.merge(rbox(1.10, 0.34, 0.90, 0.016, 'BRICK', hexc('#441c14', 0.28), (-2.28, 0.74, 1.42)))
    g.merge(rbox(0.18, 1.10, 0.85, 0.016, 'BRICK', brick, (-2.76, 0.32, 1.40)))
    g.merge(rbox(0.84, 0.54, 0.06, 0.02, 'BRICK', hexc('#22120e', 0.30), (-2.28, 0.26, 1.00)))
    for kg in range(9):
        g.merge(sphere(0.055, 'LAMP', hexc('#ff4a0e' if kg % 2 == 0 else '#ff7418', 1.65), 1, (1.3, 1.1, 0.45),
                       (-2.62 + kg * 0.085, 0.24 + (kg % 3 - 1) * 0.10, 1.035)))
    # Parallel iron grill bars + perimeter frame raised cleanly above embers
    for sy_g in (-0.02, 0.50):
        g.merge(rod([[-2.68, sy_g, 1.14], [-1.88, sy_g, 1.14]], 0.010, 'IRON', iron_d, 6))
    for gx_b in np.linspace(-2.66, -1.90, 12):
        g.merge(rod([[gx_b, -0.02, 1.14], [gx_b, 0.50, 1.14]], 0.007, 'IRON', iron_d, 5))
    # Heavy timber mantel beam + brick chimney hood + hanging grill tools & floor ash bucket
    g.merge(rbox(1.20, 0.26, 0.22, 0.014, 'WOOD', oak, (-2.28, -0.22, 1.78)))
    g.merge(rbox(1.12, 1.16, 1.88, 0.020, 'BRICK', brick, (-2.28, 0.32, 2.74), sub=(2, 2, 4)))
    g.merge(revolve([(0.005, 0), (0.14, 0), (0.17, 0.34), (0.16, 0.34), (0.13, 0.02)], 'METAL', hexc('#b8bcc0', 0.22), n=14), T(-1.82, -0.45, 0.0))

    # 2. CENTER-LEFT (x = -1.68..+0.48): BEIGE-TILED WOOD-FIRED PIZZA OVEN (exact Photo 4!)
    # Side masonry piers + tiled front faces mapped with `tile_beige_oven`!
    g.merge(rbox(0.46, 1.38, 0.96, 0.014, 'STONEFINE', tile_beige, (-1.44, 0.32, 0.48), sub=(1, 2, 4)))
    g.merge(rbox(0.46, 1.38, 0.96, 0.014, 'STONEFINE', tile_beige, (0.24, 0.32, 0.48), sub=(1, 2, 4)))
    for px_t in (-1.44, 0.24):
        sign_quad(g, [px_t - 0.22, -0.376, 0.02], [px_t + 0.22, -0.376, 0.02],
                  [px_t + 0.22, -0.376, 0.94], [px_t - 0.22, -0.376, 0.94], rects['tile_beige_oven'])
    # Wide terracotta/stone hearth slab + wooden dough-box shelf on left pier (Photo 4!)
    g.merge(rbox(2.18, 1.50, 0.11, 0.014, 'STONEFINE', tile_beige, (-0.60, 0.24, 0.995)))
    g.merge(rbox(0.56, 0.62, 0.05, 0.008, 'WOOD', hexc('#784c28', 0.18), (-1.44, -0.18, 1.06)))
    # Stacked white plastic/ceramic dough trays on left shelf (Photo 4!)
    for kz in (0, 1):
        g.merge(rbox(0.42, 0.34, 0.10, 0.012, 'CERAMIC', hexc('#ebe7dc', 0.08), (-1.46, -0.16, 1.14 + kz * 0.105)))

    # NATURAL IRREGULAR STACK OF SPLIT OAK FIREWOOD BENEATH THE OVEN (NO RIGID GRID!)
    for row in range(6):
        z_base = 0.08 + row * 0.115
        x_cur = -1.16 + float(rng.uniform(0.0, 0.05))
        while x_cur < -0.04:
            r_log = float(rng.uniform(0.036, 0.068))
            y_front = -0.30 + float(rng.uniform(-0.08, 0.10))
            y_back = 0.56 + float(rng.uniform(-0.08, 0.08))
            yaw_l = float(rng.uniform(-0.14, 0.14))
            pitch_l = float(rng.uniform(-0.06, 0.06))
            lc = jitter(rng, hexc('#684a30', 0.24), 0.14, 0.02)
            # Bark body + pale split wood end-cap facing out!
            p0 = np.array([x_cur, y_front, z_base + float(rng.uniform(-0.02, 0.02))])
            p1 = np.array([x_cur + math.sin(yaw_l) * 0.85, y_back, z_base + math.sin(pitch_l) * 0.85])
            g.merge(rod([p0, p1], [r_log, r_log * float(rng.uniform(0.86, 1.08))], 'BARK', lc, 7))
            g.merge(revolve([(0.004, 0), (r_log * 0.86, 0), (r_log * 0.86, 0.012), (0.004, 0.012)],
                            'WOOD', jitter(rng, hexc('#c49c6c', 0.16), 0.08), n=7), T(*p0) @ Rx(math.pi / 2))
            x_cur += r_log * 2.02 + float(rng.uniform(0.005, 0.025))

    # Cream plaster chimney breast & cheeks (warm luminous Roman stucco + subtle soot kiss right above oven mouth!)
    chim = Geo()
    chim.merge(rbox(0.58, 1.26, 2.55, 0.022, 'PLASTER', hexc('#f6ebd8', 0.0), (-1.38, 0.36, 2.32), sub=(2, 2, 5)))
    chim.merge(rbox(0.58, 1.26, 2.55, 0.022, 'PLASTER', hexc('#f6ebd8', 0.0), (0.18, 0.36, 2.32), sub=(2, 2, 5)))
    chim.merge(rbox(2.14, 1.26, 1.65, 0.022, 'PLASTER', hexc('#f6ebd8', 0.0), (-0.60, 0.36, 2.78), sub=(5, 2, 4)))
    chim.map(lambda P: wobble(P, 0.007, 1.8, 404))
    # Subtle warm wood-smoke soot kiss immediately above the arched mouth (z = 1.65..2.05, x = -0.9.. -0.3)
    for vi in range(len(chim.V)):
        Vc = chim.V[vi]
        tc = np.asarray(chim.T[vi], float).copy()
        soot = np.exp(-(((Vc[:, 0] + 0.60) / 0.46) ** 2 + ((Vc[:, 2] - 1.72) / 0.32) ** 2)) * (Vc[:, 1] < -0.15)
        tc[:, :3] = np.clip(tc[:, :3] * (1.0 - 0.42 * soot)[:, None], 0.05, 1.0)
        tc[:, 3] = 0.0
        chim.T[vi] = tc
    g.merge(chim)
    # Dark soot-lined refractory hearth floor & interior brick dome shell
    g.merge(rbox(1.16, 1.12, 0.06, 0.01, 'BRICK', hexc('#3c2018', 0.24), (-0.60, 0.26, 1.07)))
    g.merge(rbox(1.18, 0.36, 0.98, 0.02, 'BRICK', hexc('#361a14', 0.26), (-0.60, 0.84, 1.52)))
    # 17 INDIVIDUAL SCULPTED 3D BEVELED TERRACOTTA BRICK VOUSSOIRS + KEYSTONE around oven mouth (Piazza stone-arch craft!)
    r_mid = 0.56
    n_vous = 17
    v_pal = [hexc('#b85d38', 0.16), hexc('#a64e2c', 0.18), hexc('#c46842', 0.14), hexc('#9c4a2b', 0.20)]
    for kv in range(n_vous):
        a_v = (kv + 0.5) * (math.pi / n_vous)
        is_key = (kv == n_vous // 2)
        vw = 0.165 if is_key else 0.142
        vh = 0.115 if is_key else 0.090
        vd = 0.235 if is_key else 0.205
        vc = jitter(rng, hexc('#c97048', 0.12) if is_key else v_pal[kv % len(v_pal)], 0.06)
        vx_v = -0.60 + math.cos(a_v) * r_mid
        vz_v = 1.12 + math.sin(a_v) * r_mid
        g.merge(rbox(vw, vd, vh, 0.014, 'TERRACOTTA', vc, (0, 0, 0)),
                T(vx_v, -0.27, vz_v) @ Ry(-a_v))
    # Dark cast-iron mouth sill trim
    g.merge(rbox(1.14, 0.14, 0.032, 0.006, 'IRON', iron_d, (-0.60, -0.24, 1.095)))

    # REALISTIC 3D WOOD FIRE: uneven glowing ember bed + 3D crossed charred logs + layered organic flames!
    # Glowing crimson-orange ember mounds
    for ke in range(11):
        ex_e = -0.96 + ke * 0.072 + float(rng.uniform(-0.02, 0.02))
        ey_e = 0.26 + float(rng.uniform(-0.10, 0.14))
        g.merge(sphere(float(rng.uniform(0.055, 0.085)), 'LAMP', hexc('#ff5210' if ke % 2 == 0 else '#ff7e18', 2.1),
                       1, (1.3, 1.1, 0.55), (ex_e, ey_e, 1.11)))
    # 4 Crossed 3D charred firewood logs burning inside the hearth!
    for p_a, p_b in (
        ((-0.98, 0.20, 1.14), (-0.42, 0.44, 1.22)),
        ((-0.88, 0.46, 1.14), (-0.30, 0.22, 1.24)),
        ((-0.78, 0.18, 1.18), (-0.48, 0.40, 1.32)),
        ((-0.44, 0.42, 1.15), (-0.22, 0.24, 1.20)),
    ):
        g.merge(rod([p_a, p_b], 0.044, 'BARK', hexc('#221612', 0.30), 7))
    # Layered curved organic flames (bright white-gold cores + orange-red outer tongues)
    for fi, (fx, fy, fh, fr, fcol, fp) in enumerate((
        (-0.84, 0.28, 0.42, 0.088, '#ff7a18', 2.2),
        (-0.70, 0.24, 0.52, 0.095, '#ffba38', 2.5),
        (-0.62, 0.28, 0.36, 0.068, '#fff098', 2.8),
        (-0.50, 0.30, 0.46, 0.090, '#ff8e20', 2.3),
        (-0.36, 0.28, 0.34, 0.075, '#ff6a14', 2.1),
    )):
        g.merge(_organic_flame(fh, fr, fcol, fp, seed=50 + fi), T(fx, fy, 1.15))

    # Detailed Margherita pizza baking right near the front of the hearth!
    px_z, py_z, pz_z = -0.56, -0.02, 1.105
    # Puffed golden crust rim (cornicione) + flat base
    g.merge(revolve([(0.005, 0.0), (0.155, 0.0), (0.168, 0.012), (0.162, 0.026), (0.142, 0.028), (0.130, 0.012), (0.005, 0.012)],
                    'FOOD', hexc('#dca04e', 0.14), n=20), T(px_z, py_z, pz_z))
    g.merge(revolve([(0.005, 0.013), (0.132, 0.013), (0.132, 0.017), (0.005, 0.017)], 'FOOD', hexc('#c42a1e', 0.10), n=16), T(px_z, py_z, pz_z))
    # Melted white mozzarella blobs + fresh green basil leaves
    for km in range(8):
        am = km * TAU / 8 + 0.3
        rm = 0.045 + (km % 2) * 0.048
        g.merge(sphere(0.022, 'FOOD', hexc('#f6efe0', 0.06), 1, (1.2, 1.0, 0.32), (px_z + math.cos(am) * rm, py_z + math.sin(am) * rm, pz_z + 0.019)))
    for kb in range(5):
        ab = kb * TAU / 5 + 0.1
        g.merge(sphere(0.016, 'LEAF', hexc('#2c6824', 0.12), 0, (1.5, 0.9, 0.2), (px_z + math.cos(ab) * 0.062, py_z + math.sin(ab) * 0.062, pz_z + 0.022)))

    # 3 VERTICALLY STACKED FRAMED SEPIA PRINTS on left pier + CARVED 'La Mangiatoia' WOODEN PLAQUE above arch! (Photo 4!)
    for idx_s, zp in enumerate((1.84, 2.34, 2.84)):
        g.merge(framed_art(0.42, 0.32, rects[f'sepia_{idx_s + 1}'], frame_col='#422818', gold_liner=True), T(-1.38, -0.27, zp))
    g.merge(framed_art(0.58, 0.34, rects['oven_plaque'], frame_col='#301c10', gold_liner=True, depth=0.055), T(-0.60, -0.27, 2.28))

    # Pizza Peels & Brush leaning neatly against the right cheek of the oven (Photo 4!)
    # 1) Round perforated aluminum peel
    g.merge(rod([[0.52, -0.05, 0.06], [0.45, 0.24, 2.18]], 0.014, 'METAL', chrome, 7))
    g.merge(revolve([(0.005, -0.006), (0.165, -0.006), (0.165, 0.006), (0.005, 0.006)], 'METAL', chrome, n=16), T(0.52, -0.05, 0.22) @ Rx(math.pi / 2 - 0.12))
    # 2) Blue-handled oven brush / turning peel (exact Photo 4 blue pole!)
    g.merge(rod([[0.64, -0.02, 0.06], [0.68, 0.26, 2.28]], 0.014, 'PAINTMETAL', hexc('#245296', 0.14), 7))
    g.merge(rbox(0.24, 0.022, 0.28, 0.008, 'METAL', chrome, (0.64, -0.02, 0.20)))

    # 3. RIGHT SIDE (x = +0.8..+3.1): L-SHAPED SPECKLED-GRANITE PIZZAIOLO COUNTER (Photo 4!)
    # Glossy white ceramic tiled backsplash (`tile_white_grid`, tiled cleanly 2x horizontally!)
    for bx_w0, bx_w1 in ((0.68, 1.98), (1.98, 3.28)):
        sign_quad(g, [bx_w0, 0.90, 0.92], [bx_w1, 0.90, 0.92], [bx_w1, 0.90, 2.02], [bx_w0, 0.90, 2.02], rects['tile_white_grid'])
    # Back prep counter + marble dough slab + refrigerated stainless & glass topping vitrine with ingredient pans!
    g.merge(rbox(2.40, 0.86, 0.92, 0.016, 'WOOD', hexc('#9c643e', 0.18), (1.94, 0.45, 0.46)))
    g.merge(rbox(2.48, 0.94, 0.062, 0.010, 'GRANITE', granite, (1.94, 0.45, 0.945), sub=(4, 2, 1)))
    # Refrigerated stainless steel topping station with 6 colorful gastronorm ingredient pans + clear sneeze guard!
    vx, vy = 2.62, 0.44
    g.merge(rbox(0.92, 0.48, 0.42, 0.014, 'METAL', chrome, (vx, vy, 1.18)))
    # 6 gastronorm pans (tomato, mozzarella, basil, olives, mushrooms, prosciutto)
    ing_cols = ['#c4261c', '#f4efe2', '#2e6828', '#1e2024', '#dcd0b8', '#d47468']
    for ki, ic_f in enumerate(ing_cols):
        ix_p = vx - 0.34 + ki * 0.135
        g.merge(rbox(0.115, 0.26, 0.055, 0.006, 'METAL', chrome, (ix_p, vy, 1.40)))
        g.merge(rbox(0.098, 0.22, 0.035, 0.008, 'FOOD', hexc(ic_f, 0.10), (ix_p, vy, 1.425)))
    # Sloped glass sneeze-guard hood over ingredients (clear thin panes + chrome corner brackets!)
    g.merge(box(0.90, 0.012, 0.36, 'GLASS', hexc('#eef6fa', 0.16), c=(vx, vy - 0.22, 1.56)))
    g.merge(box(0.90, 0.44, 0.012, 'GLASS', hexc('#eef6fa', 0.16), c=(vx, vy, 1.74)))
    for sx_v in (-0.45, 0.45):
        g.merge(box(0.012, 0.44, 0.36, 'GLASS', hexc('#eef6fa', 0.16), c=(vx + sx_v, vy, 1.56)))
        g.merge(rod([[vx + sx_v, vy - 0.22, 1.38], [vx + sx_v, vy - 0.22, 1.74]], 0.010, 'METAL', chrome, 6))
        g.merge(rod([[vx + sx_v, vy + 0.22, 1.38], [vx + sx_v, vy + 0.22, 1.74]], 0.010, 'METAL', chrome, 6))

    # Front L-return pass counter (wood cabinet + granite counter + recessed stainless sink & chrome faucet!)
    g.merge(rbox(2.02, 0.64, 0.94, 0.016, 'WOOD', hexc('#a8683e', 0.18), (1.96, -0.95, 0.47)))
    g.merge(rbox(2.12, 0.72, 0.062, 0.010, 'GRANITE', granite, (1.96, -0.95, 0.962), sub=(4, 2, 1)))
    # Recessed stainless steel sink basin (4-strip rim around dark recessed well -> zero Z-fighting!) + gooseneck chrome faucet!
    sx_k, sy_k = 1.18, -0.94
    g.merge(rbox(0.42, 0.38, 0.010, 0.002, 'IRON', hexc('#3c4248', 0.20), (sx_k, sy_k, 0.996)))
    for sy_r in (-0.205, 0.205):
        g.merge(rbox(0.49, 0.045, 0.018, 0.004, 'METAL', chrome, (sx_k, sy_k + sy_r, 1.001)))
    for sx_r in (-0.225, 0.225):
        g.merge(rbox(0.045, 0.38, 0.018, 0.004, 'METAL', chrome, (sx_k + sx_r, sy_k, 1.001)))
    fauc = catmull([[sx_k - 0.18, sy_k + 0.14, 1.004], [sx_k - 0.18, sy_k + 0.14, 1.19],
                    [sx_k - 0.10, sy_k + 0.08, 1.25], [sx_k - 0.04, sy_k + 0.04, 1.18]], 3)
    g.merge(rod(fauc, 0.010, 'METAL', chrome, 7))

    # Red terracotta bowl overflowing with 18 SCULPTED WHITE CHAMPIGNON MUSHROOMS (Photo 4!)
    mx_b, my_b, mz_b = 1.36, -0.62, 0.992
    bowl_p = cat([(0.005, 0.0)], [(0.135, 0.0)], bez((0.145, 0.01), (0.205, 0.05), (0.215, 0.10), (0.212, 0.125), 4),
                 [(0.196, 0.128)], [(0.185, 0.06)], [(0.12, 0.025)], [(0.005, 0.022)])
    g.merge(revolve(bowl_p, 'TERRACOTTA', hexc('#b8442e', 0.16), n=18), T(mx_b, my_b, mz_b))
    for km in range(18):
        am = km * 2.39996
        rm = 0.028 * math.sqrt(km + 0.5)
        if rm > 0.165:
            continue
        mx = mx_b + math.cos(am) * rm
        my = my_b + math.sin(am) * rm
        mz = mz_b + 0.115 + 0.032 * (1.0 - (rm / 0.18) ** 2)
        mr = float(rng.uniform(0.026, 0.038))
        # Mushroom cap + short stem
        m_mush = T(mx, my, mz) @ Rx(float(rng.uniform(-0.45, 0.45))) @ Ry(float(rng.uniform(-0.45, 0.45)))
        g.merge(sphere(mr, 'FOOD', jitter(rng, hexc('#f4ede0', 0.08), 0.03), 1, (1.0, 1.0, 0.72), (0, 0, 0.014)), m_mush)
        g.merge(rod([[0, 0, -0.022], [0, 0, 0.012]], mr * 0.44, 'FOOD', hexc('#e6dcc8', 0.10), 6), m_mush)

    # 3 TALL REALISTIC STACKS OF CRISP WHITE CERAMIC PIZZA PLATES + flour-dusted dough prep & fresh basil pot!
    for px_st, py_st, n_pl in ((1.68, -0.95, 11), (2.16, -0.95, 12), (2.66, -0.78, 10)):
        for k in range(n_pl):
            jx = float(rng.uniform(-0.004, 0.004))
            jy = float(rng.uniform(-0.004, 0.004))
            g.merge(PT.plate(r=0.168, h=0.017, n=16), T(px_st + jx, py_st + jy, 0.992 + k * 0.0175))
    # Stretched pizza dough round + tomato sauce stainless bowl + ladle on back granite prep counter!
    g.merge(revolve([(0.005, 0.0), (0.155, 0.0), (0.162, 0.012), (0.140, 0.014), (0.005, 0.008)], 'FOOD', hexc('#f6efe2', 0.06), n=18), T(1.52, 0.34, 0.978))
    g.merge(revolve([(0.005, 0.0), (0.085, 0.0), (0.105, 0.085), (0.096, 0.088), (0.080, 0.015)], 'METAL', chrome, n=14), T(1.92, 0.42, 0.978))
    g.merge(revolve([(0.005, 0.065), (0.095, 0.065), (0.095, 0.072), (0.005, 0.072)], 'FOOD', hexc('#c4241a', 0.08), n=12), T(1.92, 0.42, 0.978))
    g.merge(rod([[1.92, 0.42, 1.04], [2.04, 0.30, 1.24]], 0.007, 'METAL', chrome, 6))
    # Stack of crisp cream cardboard pizza boxes on far right end of counter!
    for kb_p in range(5):
        g.merge(rbox(0.34, 0.34, 0.040, 0.004, 'PAPER', hexc('#ebe2cf', 0.08), (0, 0, 0)), T(1.16, 0.44, 1.00 + kb_p * 0.042) @ Rz(float(rng.uniform(-0.04, 0.04))))

    # Wall decor above the white tiles: 2 small framed prints + 4 sculpted copper pitchers/pots with handles + braided red chili bunch!
    g.merge(framed_art(0.36, 0.28, rects['painting_1'], frame_col='#462a18', gold_liner=False), T(1.16, 0.88, 2.50))
    g.merge(framed_art(0.24, 0.22, rects['painting_2'], frame_col='#462a18', gold_liner=False), T(1.52, 0.88, 2.28))
    for cx_p, cz_p, tilt_p in ((1.92, 2.54, 0.35), (2.22, 2.34, -0.45), (2.60, 2.62, 0.55), (2.88, 2.52, -0.25)):
        m_cp = T(cx_p, 0.86, cz_p) @ Ry(tilt_p)
        pitch_p = cat([(0.005, 0.0)], [(0.055, 0.0)], bez((0.060, 0.01), (0.088, 0.06), (0.072, 0.13), (0.042, 0.175), 5),
                      [(0.058, 0.215)], [(0.052, 0.218)], [(0.036, 0.175)])
        g.merge(revolve(pitch_p, 'BRASS', copper, n=14), m_cp)
        g.merge(rod(catmull([[0.045, 0, 0.18], [0.105, 0, 0.14], [0.095, 0, 0.06], [0.065, 0, 0.04]], 2), 0.007, 'BRASS', copper, 5), m_cp)
        g.merge(rod([[-0.045, 0, 0.18], [-0.095, 0, 0.22]], [0.010, 0.006], 'BRASS', copper, 5), m_cp)
    # Braided bunch of 12 curved red chili peppers hanging on twine!
    g.merge(rod([[1.86, 0.86, 2.48], [1.86, 0.86, 2.08]], 0.005, 'ROPE', hexc('#c4aa7e', 0.20), 5))
    for kc in range(12):
        zc_p = 2.42 - kc * 0.028
        sx_c = 1 if kc % 2 == 0 else -1
        chili_p = catmull([[1.86, 0.85, zc_p], [1.86 + sx_c * 0.045, 0.82, zc_p - 0.025],
                           [1.86 + sx_c * 0.065, 0.81, zc_p - 0.065], [1.86 + sx_c * 0.045, 0.81, zc_p - 0.10]], 2)
        g.merge(rod(chili_p, np.interp(np.linspace(0, 1, len(chili_p)), [0.0, 0.30, 0.70, 1.0], [0.004, 0.015, 0.011, 0.002]), 'FOOD', hexc('#cc1e16', 0.10), 6))
        g.merge(sphere(0.007, 'LEAF', hexc('#2c5e24', 0.14), 0, (1, 1, 1), (1.86, 0.85, zc_p)))

    # Matte-black enamel industrial dome pendant lamp above the pizzaiolo station (Photo 4!)
    lx_i, ly_i, zl_i = 1.42, 0.02, 2.46
    g.merge(rod([[lx_i, ly_i, 3.68], [lx_i, ly_i, zl_i + 0.30]], 0.008, 'IRON', iron_d, 6))
    dome_out = cat([(0.024, 0.32)], [(0.048, 0.28)], bez((0.055, 0.26), (0.14, 0.24), (0.24, 0.12), (0.265, 0.0), 7))
    dome_in = dome_out[::-1] - np.array([0.008, 0.004])
    g.merge(revolve(dome_out, 'IRON', hexc('#1c1e22', 0.22), n=22), T(lx_i, ly_i, zl_i))
    g.merge(revolve(dome_in, 'CERAMIC', hexc('#f6efe0', 0.05), n=22), T(lx_i, ly_i, zl_i))
    g.merge(sphere(0.075, 'LAMP', hexc('#fff2d2', 1.75), 1, (1, 1, 0.78), (lx_i, ly_i, zl_i + 0.08)))
    return g


# ====================================================================
# BACKLIT WINE VITRINE, SCALLOPED LATTICE DIVIDER, WINE BARREL RACK, VERANDA BEER BAR
# ====================================================================
def wine_vitrine(w=1.82, d=0.52, h=2.52, seed=0):
    """Photo 1 & Photo A backlit dark-oak glass wine cabinet with molded pediment, brass handles & dense varied bottles."""
    rng = rng_(seed)
    g = Geo()
    oak = hexc('#321e12', 0.18)
    oak_in = hexc('#583722', 0.16)
    brass = hexc('#d29e44', 0.08)

    g.merge(rbox(0.06, w, h, 0.008, 'WOOD', oak, (-d * 0.5 + 0.03, 0, h * 0.5)))
    for sy in (-1, 1):
        g.merge(rbox(d, 0.065, h, 0.008, 'WOOD', oak, (0, sy * (w * 0.5 - 0.032), h * 0.5)))
    # Molded stepped crown cornice (exact Photo 1!)
    g.merge(rbox(d + 0.08, w + 0.10, 0.10, 0.012, 'WOOD', oak, (0.03, 0, h - 0.05)))
    g.merge(rbox(d + 0.14, w + 0.16, 0.05, 0.010, 'WOOD', oak_in, (0.05, 0, h + 0.02)))
    # Lower paneled cabinet base
    g.merge(rbox(d, w - 0.04, 0.68, 0.012, 'WOOD', oak, (0, 0, 0.34)))
    for sy_p in (-0.42, 0.42):
        g.merge(rbox(0.024, 0.72, 0.48, 0.008, 'WOOD', oak_in, (d * 0.5 + 0.004, sy_p, 0.36)))
    # Warm golden interior backlight panel
    g.merge(box(0.02, w - 0.16, h - 0.86, 'LAMP', hexc('#f6be68', 0.58), c=(-d * 0.5 + 0.075, 0, 0.72 + (h - 0.86) * 0.5)))
    # 4 shelves densely packed with red/white/champagne bottles (some slightly angled!)
    for si, zs in enumerate((0.70, 1.12, 1.54, 1.96)):
        g.merge(rbox(d - 0.10, w - 0.12, 0.032, 0.005, 'WOOD', oak_in, (0.0, 0, zs)))
        for bi in range(9):
            by = -w * 0.41 + bi * (w * 0.82 / 8.0) + float(rng.uniform(-0.012, 0.012))
            bx = float(rng.uniform(-0.08, 0.08))
            bh = float(rng.uniform(0.27, 0.33))
            gc = ['#1e3820', '#2b4a24', '#4e3214', '#1a2c1a', '#7c621c', '#3c181e'][int(rng.integers(6))]
            g.merge(PT.bottle(h=bh, glass=gc, n=9, label=True, seed=seed * 31 + si * 13 + bi), T(bx, by, zs + 0.016))
    # Glazed double cabinet doors with central stile & twin brass handles
    g.merge(rbox(0.040, 0.055, h - 0.78, 0.006, 'WOOD', oak, (d * 0.5 - 0.016, 0, 0.70 + (h - 0.78) * 0.5)))
    for sy_h in (-0.045, 0.045):
        g.merge(rod([[d * 0.5 + 0.018, sy_h, 1.38], [d * 0.5 + 0.018, sy_h, 1.52]], 0.008, 'BRASS', brass, 6))
    g.merge(box(0.014, w - 0.14, h - 0.82, 'GLASS', hexc('#f6efe2', 0.12), c=(d * 0.5 - 0.03, 0, 0.70 + (h - 0.82) * 0.5)))
    return g


def lattice_divider(length=2.20, height=1.44):
    """Photo 3 & Photo B dark-oak diagonal lattice booth divider ('separé') with arched sculpted top rail & turned end posts."""
    g = Geo()
    oak = hexc('#362114', 0.18)
    oak_l = hexc('#5c3922', 0.16)
    hl = length * 0.5

    # Molded lower paneled wainscot base
    g.merge(rbox(0.085, length, 0.54, 0.010, 'WOOD', oak, (0, 0, 0.27)))
    for ky in (-0.52, 0.52):
        g.merge(rbox(0.105, length * 0.42, 0.36, 0.008, 'WOOD', oak_l, (0, ky, 0.28)))
    # Turned end newel posts with ball finials
    for sy in (-1, 1):
        py = sy * (hl + 0.02)
        g.merge(rbox(0.10, 0.10, height, 0.010, 'WOOD', oak, (0, py, height * 0.5)))
        g.merge(revolve([(0.005, 0), (0.042, 0.01), (0.048, 0.05), (0.032, 0.09), (0.042, 0.13), (0.005, 0.16)], 'WOOD', oak_l, n=14), T(0, py, height))
    # Sculpted curved arched top rail ('cimasa sagomata ad arco', exact Photo 3!)
    ys_r = np.linspace(-hl, hl, 15)
    zs_r = height - 0.08 + 0.14 * np.cos(np.pi * ys_r / (length * 1.15))
    g.merge(along(np.c_[np.zeros(15), ys_r, zs_r], rect_section(0.075, 0.095, 0.014), 'WOOD', oak, up=(0, 0, 1)))
    # Dense diagonal wooden lattice grid clipped neatly below the curved top rail!
    n_lat = 9
    step = (length - 0.12) / n_lat
    for k in range(-3, n_lat + 3):
        y0 = -hl + 0.06 + k * step
        for sgn in (1, -1):
            # Line from (y0, 0.54) with slope dy/dz = sgn * 0.85
            ya = y0
            za = 0.54
            zb = height + 0.04
            yb = ya + sgn * 0.85 * (zb - za)
            # Clip segment to [-hl+0.05, hl-0.05] and below arched top rail
            ts = np.linspace(0, 1, 16)
            yy = ya + (yb - ya) * ts
            zz = za + (zb - za) * ts
            z_lim = height - 0.10 + 0.14 * np.cos(np.pi * np.clip(yy, -hl, hl) / (length * 1.15))
            ok = (yy >= -hl + 0.05) & (yy <= hl - 0.05) & (zz <= z_lim)
            if ok.sum() >= 2:
                i0, i1 = np.where(ok)[0][[0, -1]]
                g.merge(bar([[0, yy[i0], zz[i0]], [0, yy[i1], zz[i1]]], 0.022, 0.018, 'WOOD', oak_l, 0.003))
    return g


def wine_barrel_rack(rng):
    """Photo 3 far left: Rustic wooden half-barrel wine bottle rack with lacy white doily on top!"""
    g = Geo()
    oak = hexc('#3b2214', 0.20)
    # Barrel shell facing +X (axis along X)
    th = np.linspace(-math.pi * 0.65, math.pi * 0.65, 19)
    r_b = 0.44
    pts_b = np.c_[np.zeros(19), np.sin(th) * r_b, 0.54 + np.cos(th) * r_b]
    g.merge(along(pts_b, rect_section(0.05, 0.46, 0.008), 'WOOD', oak, up=(1, 0, 0)))
    # Feet
    for sy in (-0.34, 0.34):
        g.merge(rbox(0.46, 0.09, 0.18, 0.010, 'WOOD', oak, (0, sy, 0.09)))
    # Horizontal bottle rack shelves + wine bottles lying horizontally!
    for zb in (0.28, 0.46, 0.64, 0.82):
        hw_b = math.sqrt(max(0.04, r_b * r_b - (zb - 0.54) ** 2)) - 0.04
        g.merge(rbox(0.40, hw_b * 2, 0.024, 0.004, 'WOOD', hexc('#5a3822', 0.18), (0, 0, zb)))
        nb = max(2, int(hw_b * 2 / 0.12))
        for kb in range(nb):
            yb = -hw_b + 0.06 + kb * (max(0.02, hw_b * 2 - 0.12) / max(1, nb - 1))
            g.merge(PT.bottle(h=0.30, glass='#244022', n=8, label=False, seed=kb), T(-0.08, yb, zb + 0.052) @ Ry(math.pi / 2))
    # Delicate white crocheted doily draped over the top curve (signature Photo 3 detail!)
    th_d = np.linspace(-0.75, 0.75, 11)
    xs_d = np.linspace(-0.22, 0.22, 5)
    Xd, Td = np.meshgrid(xs_d, th_d, indexing='ij')
    Pd = np.stack([Xd, np.sin(Td) * (r_b + 0.032), 0.54 + np.cos(Td) * (r_b + 0.032)], -1)
    g.merge(grid(Pd, 'FABRIC', hexc('#f6f2e8', 0.0), 'arc').facing(np.array([0, 0, 1.0])))
    return g


def beer_counter(rng):
    """Photo 7 right: Polished copper double-tap veranda beer & aperitivo counter."""
    g = Geo()
    w, d, h = 0.88, 3.16, 1.06
    dark_wood = hexc('#342014', 0.20)
    trim_wood = hexc('#503420', 0.18)
    copper = hexc('#d88444', 0.04)
    chrome = hexc('#d2d8de', 0.08)

    g.merge(rbox(w, d, h - 0.06, 0.016, 'WOOD', dark_wood, (0, 0, (h - 0.06) * 0.5), sub=(2, 4, 2)))
    for py in (-1.02, 0.0, 1.02):
        g.merge(rbox(0.036, 0.80, 0.68, 0.010, 'WOOD', trim_wood, (-w * 0.5 - 0.008, py, 0.52)))
    # Brass foot rail with wall brackets
    g.merge(rod([[-w * 0.5 - 0.13, -d * 0.45, 0.18], [-w * 0.5 - 0.13, d * 0.45, 0.18]], 0.018, 'BRASS', copper, 10))
    for by_f in (-1.1, 0.0, 1.1):
        g.merge(rod([[-w * 0.5, by_f, 0.18], [-w * 0.5 - 0.13, by_f, 0.18]], 0.012, 'BRASS', copper, 6))
    # Beveled travertine/marble bar top
    g.merge(rbox(w + 0.18, d + 0.14, 0.065, 0.014, 'STONEFINE', hexc('#eae2d4', 0.10), (-0.04, 0, h - 0.015)))
    zt = h + 0.018
    # Sculpted gleaming copper double-column beer tower (matching Photo 7 right!)
    for ty_c in (-0.42, -0.02):
        g.merge(revolve([(0.005, 0), (0.075, 0), (0.072, 0.03), (0.056, 0.05), (0.052, 0.36), (0.068, 0.39), (0.064, 0.44), (0.005, 0.45)],
                        'BRASS', copper, n=18), T(-0.08, ty_c, zt))
        g.merge(sphere(0.064, 'BRASS', copper, 2, (1, 1, 1), (-0.08, ty_c, zt + 0.46)))
        # Spout + ceramic tap handle
        g.merge(rod([[-0.12, ty_c, zt + 0.38], [-0.24, ty_c, zt + 0.36], [-0.25, ty_c, zt + 0.28]], [0.014, 0.012, 0.008], 'BRASS', copper, 8))
        g.merge(rod([[-0.20, ty_c, zt + 0.40], [-0.23, ty_c, zt + 0.58]], [0.008, 0.015], 'CERAMIC', hexc('#f4eee2', 0.06), 8))
    # Perforated stainless drip tray
    g.merge(rbox(0.22, 0.72, 0.024, 0.004, 'METAL', chrome, (-0.23, -0.22, zt + 0.012)))
    # Bottles, aperitivo glasses & ice bucket
    for i, (bx, by, gh) in enumerate([(0.12, 0.40, 0.30), (0.14, 0.56, 0.28), (0.10, 0.72, 0.31), (0.12, 0.88, 0.27), (0.08, -0.98, 0.29), (0.12, -1.14, 0.31)]):
        g.merge(PT.bottle(h=gh, glass=['#264a26', '#623a1a', '#244028', '#8c2228'][i % 4], n=9, label=True, seed=20 + i), T(bx, by, zt))
    for gy in (-0.82, -0.68, 0.22, 0.34, 1.05, 1.18):
        g.merge(PT.wine_glass(fill=0.0, n=9), T(-0.14, gy, zt))
    g.merge(box(0.03, d - 0.20, 0.03, 'LAMP', hexc('#ffb85c', 0.90), c=(-w * 0.5 - 0.03, 0, h - 0.065)))
    return g


def cast_iron_urn(scale=1.0):
    """Photo 7 bottom-right: Ornate dark patinated cast-iron pedestal garden urn with fern foliage."""
    g = Geo()
    c_ir = hexc('#343a32', 0.24)
    prof = cat(
        [(0.005, 0.0)], [(0.20, 0.0)], [(0.20, 0.06)], [(0.14, 0.09)], [(0.08, 0.14)],
        [(0.075, 0.24)], [(0.12, 0.28)], bez((0.12, 0.28), (0.24, 0.34), (0.25, 0.46), (0.22, 0.54), 6),
        [(0.27, 0.60)], [(0.275, 0.64)], [(0.23, 0.64)], [(0.19, 0.56)], [(0.005, 0.54)],
    )
    g.merge(revolve(prof * scale, 'IRON', c_ir, n=20))
    # Twin scrolled side handles
    for sy in (-1, 1):
        hdl = catmull([[0, sy * 0.22, 0.50], [0, sy * 0.29, 0.44], [0, sy * 0.24, 0.36]], 2) * scale
        g.merge(rod(hdl, 0.015 * scale, 'IRON', c_ir, 6))
    # Lush fern fronds radiating out of the urn
    for k in range(16):
        a = k * TAU / 16
        el = 0.25 + (k % 3) * 0.25
        ln = (0.34 + (k % 2) * 0.12) * scale
        pts_f = np.array([[math.cos(a) * t * ln, math.sin(a) * t * ln, (0.56 + t * ln * math.sin(el) - t * t * 0.16) * scale] for t in np.linspace(0, 1, 6)])
        g.merge(rod(pts_f, [0.008 * scale, 0.012 * scale, 0.014 * scale, 0.012 * scale, 0.008 * scale, 0.003 * scale],
                    'LEAF', hexc('#356228' if k % 2 == 0 else '#467a32', 0.22), 5))
    return g
