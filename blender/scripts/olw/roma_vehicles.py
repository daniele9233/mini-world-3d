# -*- coding: utf-8 -*-
"""High-craft sculpted Italian vehicles for Via dei Due Ponti (Roma):
- Multi-section lofted European cars (hatchback, sedan, compact SUV) with curved hood, tumblehome flanks,
  real wheel-arch cutouts & liners, recessed windows with A/B/C pillars, chrome-slat grille, sculpted lamps,
  mirrors on stalks, door handles, wipers, exhaust, and 5-spoke 3D alloy wheels with brake discs.
- Classic Roman Vespa scooter with double-curved legshield, tear-drop side cowls, wraparound front fender,
  sculpted handlebars, chrome mirrors, stitched saddle, kickstand, luggage rack & spoked wheels."""
import math
import numpy as np
from .core import *
from .props_util import rng_, rbox, rod, bar, revolve, torus, along, circle, rect_section, mulc, bez, cat


def _wheel_3d(r_tire=0.30, w_tire=0.21, rim_tint=None, brake_tint=None):
    """True 3D automotive wheel (axis along Y, center at origin):
    toroidal rounded-tread tire + deep-dish alloy rim + 5 sculpted spokes + hub + brake disc & caliper."""
    g = Geo()
    tire_c = hexc('#17191d', 0.24)
    rim_c = rim_tint if rim_tint is not None else hexc('#d8dee6', 0.06)
    dark_c = hexc('#1f2328', 0.18)
    disc_c = hexc('#9ca2aa', 0.14)
    cal_c = brake_tint if brake_tint is not None else hexc('#b62824', 0.10)

    r_rim = r_tire * 0.64
    hw = w_tire * 0.5
    # 1. Toroidal tire profile with rounded shoulder and sidewall bulge (revolved about Z, then rotated to Y)
    t_prof = [
        (r_rim, -hw * 0.92),
        (r_rim + (r_tire - r_rim) * 0.35, -hw * 1.03),
        (r_tire * 0.94, -hw * 0.98),
        (r_tire, -hw * 0.72),
        (r_tire * 1.005, 0.0),
        (r_tire, hw * 0.72),
        (r_tire * 0.94, hw * 0.98),
        (r_rim + (r_tire - r_rim) * 0.35, hw * 1.03),
        (r_rim, hw * 0.92),
        (r_rim - 0.014, hw * 0.75),
        (r_rim - 0.014, -hw * 0.75),
    ]
    g.merge(revolve(t_prof, 'IRON', tire_c, n=24, closed_v=True), Rx(math.pi / 2))

    # 2. Alloy rim barrel + outer lip (revolved)
    r_prof = [
        (r_rim + 0.004, hw * 0.93),
        (r_rim + 0.004, hw * 0.80),
        (r_rim - 0.020, hw * 0.76),
        (r_rim - 0.024, -hw * 0.72),
        (r_rim + 0.004, -hw * 0.80),
        (r_rim + 0.004, -hw * 0.93),
    ]
    g.merge(revolve(r_prof, 'METAL', rim_c, n=22), Rx(math.pi / 2))

    # 3. Inner brake disc & dark backing drum
    disc_r = r_rim * 0.76
    g.merge(revolve([(0.01, -0.025), (disc_r, -0.025), (disc_r, 0.012), (0.01, 0.012)], 'METAL', disc_c, n=18), Rx(math.pi / 2))
    g.merge(rbox(disc_r * 0.42, 0.045, disc_r * 0.56, 0.008, 'PAINTMETAL', cal_c, (-disc_r * 0.68, 0.02, 0.04)))

    # 4. Sculpted 5-spoke star alloy wheel face (on both outer & inner faces slightly recessed so wheel looks good from either side)
    for side in (-1, 1):
        yo = side * (hw * 0.82)
        yi = side * (hw * 0.56)
        # Central hub cap
        g.merge(revolve([(0.005, yi), (r_rim * 0.27, yi), (r_rim * 0.25, yo + side * 0.010), (0.005, yo + side * 0.014)], 'METAL', rim_c, n=14), Rx(math.pi / 2))
        g.merge(revolve([(0.004, yo + side * 0.014), (r_rim * 0.12, yo + side * 0.014), (r_rim * 0.12, yo + side * 0.020), (0.004, yo + side * 0.020)], 'IRON', dark_c, n=12), Rx(math.pi / 2))
        # 5 tapered twin-rib spokes + lug bolts
        for k in range(5):
            a = k * TAU / 5
            ca, sa = math.cos(a), math.sin(a)
            p0 = np.array([ca * r_rim * 0.20, yo, sa * r_rim * 0.20])
            p1 = np.array([ca * r_rim * 0.62, yo + side * 0.006, sa * r_rim * 0.62])
            p2 = np.array([ca * (r_rim - 0.012), yi + side * 0.015, sa * (r_rim - 0.012)])
            g.merge(bar([p0, p1, p2], 0.032 * (r_tire / 0.30), 0.016, 'METAL', rim_c, 0.003, up=(0, side, 0)))
            # Lug bolt
            ba = a + TAU / 10
            g.merge(sphere(0.009, 'IRON', dark_c, 0, (1, 1, 1), (math.cos(ba) * r_rim * 0.18, yo + side * 0.012, math.sin(ba) * r_rim * 0.18)))
    return g


def _loft_car_shell(stations, mat, tint, closed_ends=True):
    """Loft a smooth 20-point multi-station car body along X with soft automotive curvature."""
    n_st = len(stations)
    rings = []
    for (x, yb, zb, yw, zw, yt, zt, cr, bg) in stations:
        # Smooth 11-point half cross-section (20 perimeter points total -> silky automotive reflections!)
        pts_r = [
            (0.0, zt + cr),                                      # 0: crown center
            (yt * 0.42, zt + cr * 0.84),                         # 1: upper deck inner
            (yt * 0.78, zt + cr * 0.42),                         # 2: upper deck outer
            (yt * 0.98, zt - 0.015),                             # 3: rounded roof rail / hood shoulder
            (yw * 0.94 + bg * 0.25, zw + (zt - zw) * 0.62),      # 4: upper tumblehome
            (yw * 0.99 + bg * 0.72, zw + (zt - zw) * 0.22),      # 5: beltline upper crease
            (yw + bg, zw - 0.03),                                # 6: beltline max width
            (yw + bg * 0.70, zb + (zw - zb) * 0.52),             # 7: mid door bulge
            (yb * 1.02, zb + 0.07),                              # 8: lower rocker curve
            (yb * 0.62, zb),                                     # 9: underbody outer
            (0.0, zb),                                           # 10: underbody center
        ]
        loop = [(x, y, z) for (y, z) in pts_r] + [(x, -y, z) for (y, z) in pts_r[-2:0:-1]]
        rings.append(loop)
    P = np.array(rings, float)
    g = grid(P, mat, tint, 'arc', closed_v=True)
    nrm = face_normals(g.V[0], g.F[0])
    c_f = g.V[0][g.F[0]].mean(1)
    top_mask = c_f[:, 2] > (P[:, :, 2].max() - 0.15)
    if top_mask.any() and nrm[top_mask, 2].mean() < 0:
        g.F[0] = g.F[0][:, ::-1]
        g.UV[0] = g.UV[0][:, ::-1]
    if closed_ends:
        for idx, dir_x in ((0, -1.0), (-1, 1.0)):
            ring = P[idx]
            cen = ring.mean(0)
            cen[0] += dir_x * 0.025
            n_r = len(ring)
            V = np.vstack([ring, cen[None]])
            F = np.array([[i, (i + 1) % n_r, n_r] for i in range(n_r)])
            n_c = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])
            if n_c[0] * dir_x < 0:
                F = F[:, ::-1]
            g.add(V, np.c_[F, -np.ones(len(F), int)], mat, tint)
    return g


def roman_car(body_hex='#d8d6d0', kind='hatch', seed=0):
    """Sculpted realistic European car (front = +X, rear = -X, ground at z = 0).
    Multi-section curved body with tapered nose/tail, arched wheel wells, tumblehome greenhouse,
    real A/B/C pillars, chrome grille, sculpted headlights/taillights, mirrors on stalks, wipers,
    door handles, exhaust, and 4 realistic 5-spoke 3D alloy wheels with brake discs."""
    rng = rng_(seed)
    g = Geo()

    sc_x = 1.0 if kind == 'hatch' else (1.10 if kind == 'suv' else 1.12)
    sc_y = 1.0 if kind != 'suv' else 1.06
    sc_z = 1.0 if kind != 'suv' else 1.14
    hw = 0.84 * sc_y
    r_wh = 0.295 if kind != 'suv' else 0.345
    wx_f = 1.18 * sc_x
    wx_r = -1.14 * sc_x

    bc = jitter(rng, hexc(body_hex, 0.06), 0.015)
    trim = hexc('#1b1e23', 0.16)
    chrome = hexc('#dfe4ea', 0.05)
    glass_c = hexc('#141f2c', 0.06)
    glass_spec = hexc('#8aa2b8', 0.14)

    # 1. MULTI-SECTION LOFTED LOWER BODY (19 X-stations from rear bumper -1.86 to front bumper +1.92)
    # Station tuple: (x, y_bot, z_bot, y_belt, z_belt, y_top, z_top, crown_z, bulge_y)
    # Notice wheel-arch clearance: z_bot lifts smoothly over wx_r and wx_f, and width tapers smoothly at nose & tail!
    def _arch_lift(x):
        lift = 0.0
        for wx in (wx_r, wx_f):
            dx = abs(x - wx)
            ra = r_wh + 0.075
            if dx < ra:
                lift = max(lift, (r_wh * 1.48) * math.sqrt(max(0.0, 1.0 - (dx / ra) ** 2)))
        return lift

    if kind == 'sedan':
        x_spec = [
            # (x_norm, plan_scale, z_bot, z_belt, z_top, crown, bulge)
            (-1.90, 0.66, 0.30, 0.56, 0.72, 0.02, 0.01),
            (-1.84, 0.84, 0.24, 0.64, 0.84, 0.03, 0.02),
            (-1.66, 0.94, 0.23, 0.74, 0.90, 0.04, 0.03),
            (-1.38, 0.99, 0.22, 0.78, 0.92, 0.03, 0.04),
            (-1.14, 1.01, 0.22, 0.80, 0.92, 0.03, 0.05),  # rear axle
            (-0.84, 0.99, 0.22, 0.80, 0.91, 0.02, 0.03),
            (-0.30, 0.99, 0.21, 0.79, 0.90, 0.02, 0.03),
            ( 0.30, 0.99, 0.21, 0.78, 0.89, 0.02, 0.03),
            ( 0.82, 0.99, 0.22, 0.78, 0.88, 0.04, 0.04),  # cowl / hood base
            ( 1.18, 1.01, 0.22, 0.76, 0.85, 0.05, 0.05),  # front axle
            ( 1.48, 0.95, 0.23, 0.72, 0.80, 0.05, 0.04),
            ( 1.72, 0.88, 0.25, 0.65, 0.73, 0.04, 0.02),
            ( 1.88, 0.72, 0.28, 0.54, 0.64, 0.02, 0.01),
            ( 1.94, 0.54, 0.32, 0.46, 0.56, 0.01, 0.00),
        ]
    else:
        x_spec = [
            (-1.82, 0.66, 0.30, 0.58, 0.78, 0.02, 0.01),
            (-1.75, 0.86, 0.24, 0.68, 0.88, 0.03, 0.02),
            (-1.54, 0.96, 0.23, 0.76, 0.92, 0.04, 0.03),
            (-1.14, 1.01, 0.22, 0.80, 0.92, 0.03, 0.05),  # rear axle
            (-0.80, 0.99, 0.22, 0.80, 0.91, 0.02, 0.03),
            (-0.20, 0.99, 0.21, 0.79, 0.90, 0.02, 0.03),
            ( 0.40, 0.99, 0.21, 0.78, 0.89, 0.02, 0.03),
            ( 0.86, 0.99, 0.22, 0.78, 0.88, 0.04, 0.04),  # hood base
            ( 1.18, 1.01, 0.22, 0.76, 0.85, 0.05, 0.05),  # front axle
            ( 1.48, 0.95, 0.23, 0.72, 0.80, 0.05, 0.04),
            ( 1.72, 0.88, 0.25, 0.64, 0.72, 0.04, 0.02),
            ( 1.86, 0.72, 0.28, 0.54, 0.63, 0.02, 0.01),
            ( 1.92, 0.52, 0.32, 0.45, 0.54, 0.01, 0.00),
        ]

    body_stations = []
    for (xn, ps, zb, zw, zt, cr, bg) in x_spec:
        x = xn * sc_x
        zb_eff = zb * sc_z + _arch_lift(x) * 0.38
        yb = hw * ps * 0.90
        yw = hw * ps
        yt = hw * ps * 0.88
        body_stations.append((x, yb, zb_eff, yw, zw * sc_z, yt, zt * sc_z, cr * sc_z, bg * sc_y))
    g.merge(_loft_car_shell(body_stations, 'PAINTMETAL', bc, closed_ends=True))

    # 2. SCULPTED WHEEL ARCH FLARES & DARK RECESSED WHEEL WELLS (x4)
    for wx in (wx_r, wx_f):
        for sy in (-1, 1):
            # Dark inner wheel well liner cylinder tucked just inside the fender
            g.merge(revolve([(0.01, -0.14), (r_wh + 0.055, -0.14), (r_wh + 0.055, 0.14), (0.01, 0.14)],
                            'IRON', hexc('#0e1013', 0.28), n=16), T(wx, sy * (hw - 0.12), r_wh + 0.02) @ Rx(math.pi / 2))
            # Sculpted dark fender arch lip curving over each wheel
            th_w = np.linspace(math.radians(-10), math.radians(190), 15)
            ra_out = r_wh + 0.068
            arch_pts = np.c_[wx + np.cos(th_w) * ra_out, np.full(15, sy * (hw + 0.018)), r_wh + 0.015 + np.sin(th_w) * ra_out]
            g.merge(rod(arch_pts, 0.022 if kind != 'suv' else 0.032, 'IRON', trim, 7, up=(0, sy, 0)))

    # 3. LOFTED SMOKE-GLASS GREENHOUSE (tapered inward with real tumblehome!)
    if kind == 'sedan':
        gl_spec = [
            (-1.38, 0.78, 0.86, 0.87, 0.89, 0.01),
            (-1.02, 0.72, 0.86, 1.12, 1.30, 0.04),
            (-0.50, 0.73, 0.86, 1.14, 1.38, 0.05),
            ( 0.26, 0.73, 0.86, 1.13, 1.35, 0.05),
            ( 0.62, 0.76, 0.86, 1.02, 1.11, 0.03),
            ( 0.88, 0.80, 0.85, 0.87, 0.89, 0.01),
        ]
        rf_spec = [
            (-1.04, 0.68, 1.29, 1.31, 1.33, 0.03),
            (-0.48, 0.70, 1.36, 1.39, 1.42, 0.05),
            ( 0.28, 0.69, 1.33, 1.36, 1.39, 0.05),
        ]
    else:
        gl_spec = [
            (-1.54, 0.78, 0.87, 0.89, 0.91, 0.01),
            (-1.32, 0.74, 0.87, 1.06, 1.24, 0.03),
            (-1.12, 0.72, 0.87, 1.15, 1.35, 0.04),
            (-0.55, 0.73, 0.86, 1.16, 1.40, 0.05),
            ( 0.05, 0.73, 0.86, 1.15, 1.38, 0.05),
            ( 0.34, 0.74, 0.86, 1.12, 1.32, 0.04),
            ( 0.64, 0.76, 0.86, 1.02, 1.11, 0.03),
            ( 0.90, 0.80, 0.85, 0.87, 0.89, 0.01),
        ]
        rf_spec = [
            (-1.24, 0.69, 1.31, 1.34, 1.37, 0.03),
            (-0.88, 0.70, 1.36, 1.39, 1.42, 0.04),
            (-0.35, 0.71, 1.38, 1.41, 1.44, 0.05),
            ( 0.10, 0.70, 1.36, 1.39, 1.42, 0.05),
            ( 0.36, 0.69, 1.30, 1.33, 1.36, 0.04),
        ]

    gl_stations = [(x * sc_x, hw * ps * 1.04, zb * sc_z, hw * ps * 1.00, zw * sc_z, hw * ps * 0.90, zt * sc_z, cr * sc_z, 0.01)
                   for (x, ps, zb, zw, zt, cr) in gl_spec]
    # Sleek sky-tinted automotive glazing (smooth glossy PAINTMETAL gradient -> zero curtain stripes!)
    gl_g = _loft_car_shell(gl_stations, 'PAINTMETAL', hexc('#1e2e40', 0.02), closed_ends=True)
    V_gl = gl_g.V[0]
    kz = np.clip((V_gl[:, 2] - 0.86 * sc_z) / max(0.52 * sc_z, 0.1), 0.0, 1.0)
    t_gl = np.empty((len(V_gl), 4), float)
    t_gl[:, 0] = 0.08 + 0.14 * kz
    t_gl[:, 1] = 0.13 + 0.20 * kz
    t_gl[:, 2] = 0.20 + 0.28 * kz
    t_gl[:, 3] = 0.02
    gl_g.T[0] = t_gl
    g.merge(gl_g)

    # 4. ARCHED PAINTED ROOF PANEL + REAL A / B / C PILLARS + WINDOW BELTLINE CHROME TRIM
    rf_stations = [(x * sc_x, hw * ps * 1.02, zb * sc_z, hw * ps * 1.00, zw * sc_z, hw * ps * 0.90, zt * sc_z, cr * sc_z, 0.01)
                   for (x, ps, zb, zw, zt, cr) in rf_spec]
    g.merge(_loft_car_shell(rf_stations, 'PAINTMETAL', bc, closed_ends=True))

    x_a_top = (0.28 if kind != 'sedan' else 0.26) * sc_x
    x_a_bot = (0.88 if kind != 'sedan' else 0.86) * sc_x
    x_c_top = (-1.20 if kind != 'sedan' else -1.02) * sc_x
    x_c_bot = (-1.52 if kind != 'sedan' else -1.36) * sc_x
    for sy in (-1, 1):
        # A-pillar (sloped painted pillar framing windshield)
        g.merge(bar([[x_a_bot, sy * hw * 0.83, 0.88 * sc_z], [x_a_top, sy * hw * 0.66, 1.36 * sc_z]], 0.055, 0.048, 'PAINTMETAL', bc, 0.012, up=(0, sy, 0.5)))
        # B-pillar (gloss black vertical divider between front & rear side windows)
        g.merge(bar([[-0.18 * sc_x, sy * hw * 0.81, 0.88 * sc_z], [-0.24 * sc_x, sy * hw * 0.67, 1.39 * sc_z]], 0.075, 0.036, 'IRON', trim, 0.008, up=(0, sy, 0.5)))
        # C-pillar (wide sculpted rear quarter pillar)
        g.merge(bar([[x_c_bot, sy * hw * 0.81, 0.89 * sc_z], [x_c_top, sy * hw * 0.66, 1.34 * sc_z]], 0.13, 0.045, 'PAINTMETAL', bc, 0.014, up=(0, sy, 0.5)))
        # Chrome lower window beltline strip
        g.merge(rod([[x_c_bot + 0.06, sy * hw * 0.87, 0.89 * sc_z], [x_a_bot - 0.05, sy * hw * 0.86, 0.88 * sc_z]], 0.010, 'METAL', chrome, 6))
        # Subtle door-panel seam crease + 2 sculpted door handles
        for hx in (0.12 * sc_x, -0.68 * sc_x):
            g.merge(rbox(0.14, 0.032, 0.034, 0.010, 'PAINTMETAL', bc, (hx, sy * (hw + 0.022), 0.78 * sc_z)))
            g.merge(rbox(0.11, 0.018, 0.024, 0.004, 'IRON', trim, (hx, sy * (hw + 0.006), 0.78 * sc_z)))
        # Aerodynamic side mirror mounted on angled stalk!
        g.merge(rod([[0.58 * sc_x, sy * (hw * 0.86), 0.88 * sc_z], [0.55 * sc_x, sy * (hw + 0.08), 0.94 * sc_z]], 0.018, 'IRON', trim, 6))
        g.merge(rbox(0.14, 0.16, 0.095, 0.038, 'PAINTMETAL', bc, (0.54 * sc_x, sy * (hw + 0.13), 0.95 * sc_z)))
        g.merge(box(0.012, 0.12, 0.070, 'METAL', glass_spec, c=(0.47 * sc_x, sy * (hw + 0.13), 0.95 * sc_z)))
        # SUV roof rails
        if kind == 'suv':
            g.merge(rod([[-1.12 * sc_x, sy * hw * 0.62, 1.44 * sc_z], [0.20 * sc_x, sy * hw * 0.62, 1.42 * sc_z]], 0.018, 'METAL', chrome, 6))

    # 5. FRONT FASCIA: CHROME-FRAMED SLATTED RADIATOR GRILLE + BADGE + LOWER AIR DAM + SCULPTED HEADLIGHTS
    xf = 1.91 * sc_x
    # Main upper grille housing + 4 chrome slats + central oval emblem
    g.merge(rbox(0.09, 0.86 * sc_y, 0.22 * sc_z, 0.03, 'IRON', trim, (xf - 0.02, 0.0, 0.54 * sc_z)))
    g.merge(rbox(0.06, 0.90 * sc_y, 0.25 * sc_z, 0.03, 'METAL', chrome, (xf - 0.04, 0.0, 0.54 * sc_z)))
    for zs in np.linspace(0.47, 0.61, 4):
        g.merge(rod([[xf + 0.015, -0.39 * sc_y, zs * sc_z], [xf + 0.032, 0.0, zs * sc_z], [xf + 0.015, 0.39 * sc_y, zs * sc_z]], 0.008, 'METAL', chrome, 5))
    g.merge(revolve([(0.005, -0.012), (0.048, -0.012), (0.048, 0.012), (0.005, 0.012)], 'METAL', chrome, n=14), T(xf + 0.028, 0.0, 0.55 * sc_z) @ Ry(math.pi / 2))
    # Lower bumper intake grille
    g.merge(rbox(0.08, 1.12 * sc_y, 0.12 * sc_z, 0.02, 'IRON', trim, (xf - 0.03, 0.0, 0.32 * sc_z)))
    # Sculpted wraparound headlights (housing + reflector + warm LED daytime strip)
    for sy in (-1, 1):
        hy = sy * 0.60 * sc_y
        m_hl = T(xf - 0.10, hy, 0.61 * sc_z) @ Rz(sy * -0.26)
        g.merge(rbox(0.18, 0.34, 0.13, 0.04, 'IRON', trim, (0, 0, 0)), m_hl)
        g.merge(rbox(0.14, 0.30, 0.10, 0.03, 'METAL', chrome, (0.025, 0, 0)), m_hl)
        g.merge(rbox(0.06, 0.28, 0.032, 0.01, 'CERAMIC', hexc('#fff6e0', 0.04), (0.078, 0, -0.025)), m_hl)
        g.merge(sphere(0.038, 'CERAMIC', hexc('#f6f8fa', 0.04), 1, (0.6, 1.0, 1.0), (0.072, -sy * 0.05, 0.012)), m_hl)
        # Lower fog lamp
        g.merge(revolve([(0.005, -0.015), (0.042, -0.015), (0.042, 0.015), (0.005, 0.015)], 'CERAMIC', hexc('#eef2f6', 0.05), n=10), T(xf - 0.08, sy * 0.64 * sc_y, 0.35 * sc_z) @ Ry(math.pi / 2))

    # 6. REAR FASCIA: RUBY WRAPAROUND TAILLIGHTS + DIFFUSER + CHROME EXHAUST + PLATES
    xr = (-1.88 if kind == 'sedan' else -1.80) * sc_x
    g.merge(rbox(0.12, 1.38 * sc_y, 0.16 * sc_z, 0.03, 'IRON', trim, (xr + 0.03, 0.0, 0.30 * sc_z)))
    # Chrome exhaust tailpipe tucked neatly under right rear diffuser
    g.merge(revolve([(0.028, 0.0), (0.036, 0.0), (0.036, 0.18), (0.028, 0.18)], 'METAL', chrome, n=12), T(xr - 0.02, -0.48 * sc_y, 0.25 * sc_z) @ Ry(math.pi / 2))
    for sy in (-1, 1):
        m_tl = T(xr + 0.08, sy * 0.56 * sc_y, 0.72 * sc_z) @ Rz(sy * 0.22)
        g.merge(rbox(0.14, 0.38, 0.13, 0.032, 'PAINTMETAL', hexc('#a81620', 0.04), (0, 0, 0)), m_tl)
        g.merge(rbox(0.06, 0.34, 0.036, 0.008, 'CERAMIC', hexc('#e63838', 0.04), (-0.052, 0, 0.02)), m_tl)
        g.merge(rbox(0.05, 0.14, 0.028, 0.006, 'CERAMIC', hexc('#f2f0ea', 0.04), (-0.054, -sy * 0.08, -0.028)), m_tl)
    # Italian license plates (white with blue EU bands on both ends!)
    for xp_pl, zp_pl, dir_pl in ((xf + 0.015, 0.36 * sc_z, 1), (xr - 0.015, 0.52 * sc_z, -1)):
        g.merge(rbox(0.024, 0.48, 0.11, 0.006, 'PAPER', hexc('#f4f3ee', 0.04), (xp_pl, 0.0, zp_pl)))
        for sy_b in (-1, 1):
            g.merge(box(0.028, 0.052, 0.106, 'PAINTMETAL', hexc('#1a4a9e', 0.06), c=(xp_pl + dir_pl * 0.002, sy_b * 0.21, zp_pl)))

    # 7. WINDSHIELD WIPERS (front pair + rear hatch wiper) + SHARK-FIN ANTENNA + LOWER ROCKER SKIRTS
    for wy_w in (-0.34, 0.16):
        g.merge(rod([[0.86 * sc_x, wy_w * sc_y, 0.90 * sc_z], [0.68 * sc_x, (wy_w + 0.32) * sc_y, 1.04 * sc_z]], 0.008, 'IRON', trim, 5))
    if kind != 'sedan':
        g.merge(rod([[xr + 0.26, 0.0, 0.93 * sc_z], [xr + 0.34, 0.24, 1.00 * sc_z]], 0.007, 'IRON', trim, 5))
    g.merge(rbox(0.18, 0.036, 0.085, 0.012, 'IRON', trim, (-0.78 * sc_x, 0.0, 1.44 * sc_z)))
    # Lower side sill rocker skirts between wheels
    for sy in (-1, 1):
        g.merge(rbox(1.56 * sc_x, 0.10, 0.11, 0.025, 'IRON', trim, (0.02 * sc_x, sy * (hw * 0.92), 0.24 * sc_z)))

    # 8. FOUR SCULPTED 3D WHEELS WITH 5-SPOKE ALLOY RIMS & BRAKE DISCS!
    wheel_geo = _wheel_3d(r_tire=r_wh, w_tire=0.215 if kind != 'suv' else 0.245)
    for wx in (wx_r, wx_f):
        for sy in (-1, 1):
            g.merge(wheel_geo, T(wx, sy * (hw - 0.065), r_wh) @ Rz(0 if sy > 0 else math.pi))
    return g


def roman_vespa(color='#b8262e'):
    """Ultra-detailed classic Italian Vespa (front = +X, rear = -X, ground at z = 0):
    double-curved legshield with chrome trim & horncast tie, wraparound front fender, floorboard strips,
    bulbous tear-drop side cowls, stitched saddle, sculpted handlebar headset with chrome headlight & mirrors,
    center kickstand, chrome rear luggage rack & spoked wheels."""
    g = Geo()
    vc = hexc(color, 0.06)
    chrome = hexc('#e0e4ea', 0.05)
    black = hexc('#1a1c20', 0.22)
    leather = hexc('#3b2418', 0.20)
    leather_trim = hexc('#d8c8a8', 0.12)

    # 1. Spoked scooter wheels (front + rear) with rounded tires
    r_w = 0.23
    w_geo = _wheel_3d(r_tire=r_w, w_tire=0.11, rim_tint=chrome, brake_tint=black)
    g.merge(w_geo, T(0.56, 0.0, r_w))
    g.merge(w_geo, T(-0.52, 0.0, r_w))

    # 2. Wraparound sculpted front mudguard (parafango) + front steering fork + chrome crest
    th_f = np.linspace(math.radians(-10), math.radians(150), 13)
    nu_f = 9
    ang_w = np.linspace(-0.85, 0.85, nu_f)
    Pf = np.empty((len(th_f), nu_f, 3))
    for i, t in enumerate(th_f):
        r_arc = r_w + 0.045
        cx, cz = 0.56 + math.cos(t) * r_arc, r_w + math.sin(t) * r_arc
        for j, a in enumerate(ang_w):
            Pf[i, j] = [cx + math.cos(t) * math.cos(a) * 0.035, math.sin(a) * 0.088, cz + math.sin(t) * math.cos(a) * 0.035]
    g.merge(grid(Pf, 'PAINTMETAL', vc, 'arc').facing(np.array([0.4, 0.0, 1.0])))
    g.merge(rbox(0.09, 0.018, 0.026, 0.006, 'METAL', chrome, (0.64, 0.0, r_w + 0.27)))
    # Front fork tube & suspension spring
    g.merge(rod([[0.54, 0.05, r_w], [0.36, 0.0, 0.94]], 0.022, 'METAL', chrome, 8))
    g.merge(rod([[0.58, 0.08, r_w + 0.04], [0.50, 0.07, r_w + 0.22]], 0.016, 'IRON', black, 6))

    # 3. Iconic double-curved Vespa front legshield (scudo) + chrome rim beading + horncast tie (cravatta)
    zs_s = np.linspace(0.24, 0.90, 10)
    us_s = np.linspace(-1.0, 1.0, 9)
    Ps = np.empty((len(zs_s), len(us_s), 3))
    for i, z in enumerate(zs_s):
        t = (z - 0.24) / 0.66
        hw_s = 0.25 - 0.055 * (t ** 1.6)
        x_base = 0.44 - 0.14 * t + 0.04 * math.sin(t * math.pi)
        for j, u in enumerate(us_s):
            y = u * hw_s
            x = x_base - 0.075 * (u * u)
            Ps[i, j] = [x, y, z]
    g.merge(grid(Ps, 'PAINTMETAL', vc, 'arc').facing(np.array([1.0, 0.0, 0.2])))
    g.merge(grid(Ps - np.array([0.025, 0.0, 0.0]), 'PAINTMETAL', mulc(vc, 0.92), 'arc').facing(np.array([-1.0, 0.0, -0.2])))
    # Chrome perimeter beading along legshield edges
    g.merge(rod(Ps[:, 0], 0.009, 'METAL', chrome, 6))
    g.merge(rod(Ps[:, -1], 0.009, 'METAL', chrome, 6))
    g.merge(rod(Ps[-1, :], 0.009, 'METAL', chrome, 6))
    # Classic central horncast tie ("cravatta") + emblem
    g.merge(rbox(0.055, 0.095, 0.42, 0.022, 'PAINTMETAL', vc, (0.43, 0.0, 0.64)), Ry(-0.22))
    for zh in (0.50, 0.54, 0.58):
        g.merge(rbox(0.020, 0.052, 0.012, 0.003, 'METAL', chrome, (0.47, 0.0, zh)))
    g.merge(revolve([(0.004, -0.006), (0.022, -0.006), (0.022, 0.006), (0.004, 0.006)], 'METAL', chrome, n=10), T(0.42, 0.0, 0.78) @ Ry(math.pi / 2))

    # 4. Curved floorboard (pedana) with black rubber grip rails + glovebox behind shield
    g.merge(rbox(0.54, 0.42, 0.045, 0.016, 'PAINTMETAL', vc, (0.14, 0.0, 0.23)))
    g.merge(rbox(0.50, 0.14, 0.075, 0.020, 'PAINTMETAL', vc, (0.14, 0.0, 0.26)))  # center tunnel
    for fy in (-0.16, -0.10, 0.10, 0.16):
        g.merge(rbox(0.44, 0.016, 0.012, 0.004, 'IRON', black, (0.14, fy, 0.256)))
    g.merge(rbox(0.14, 0.34, 0.26, 0.030, 'PAINTMETAL', vc, (0.31, 0.0, 0.56)))  # inner glovebox

    # 5. Bulbous Vespa rear body & iconic tear-drop side cowls (pance)
    cowl_stations = [
        (-0.82, 0.08, 0.42, 0.10, 0.52, 0.07, 0.62, 0.02, 0.01),
        (-0.68, 0.16, 0.36, 0.24, 0.52, 0.16, 0.68, 0.03, 0.04),
        (-0.42, 0.20, 0.32, 0.28, 0.50, 0.18, 0.70, 0.03, 0.06),
        (-0.14, 0.17, 0.28, 0.22, 0.48, 0.15, 0.68, 0.02, 0.03),
        ( 0.04, 0.12, 0.24, 0.13, 0.42, 0.11, 0.62, 0.01, 0.01),
    ]
    g.merge(_loft_car_shell(cowl_stations, 'PAINTMETAL', vc, closed_ends=True))
    # Engine cooling louvers on right side cowl
    for kl in range(5):
        g.merge(rbox(0.012, 0.018, 0.12, 0.003, 'IRON', black, (-0.30 - kl * 0.04, -0.32, 0.48)))

    # 6. Sculpted stitched leather saddle (sella) + passenger strap
    g.merge(rbox(0.56, 0.26, 0.11, 0.045, 'WOOD', leather, (-0.30, 0.0, 0.74)))
    g.merge(rbox(0.58, 0.27, 0.020, 0.006, 'PAPER', leather_trim, (-0.30, 0.0, 0.70)))
    g.merge(rbox(0.035, 0.28, 0.016, 0.005, 'IRON', black, (-0.24, 0.0, 0.79)))

    # 7. Sculpted handlebar headset (manubrio), chrome headlight, speedometer, grips, levers & 2 round chrome mirrors!
    g.merge(rbox(0.18, 0.32, 0.14, 0.05, 'PAINTMETAL', vc, (0.34, 0.0, 0.98)))
    # Round chrome headlight bezel + glowing lens
    g.merge(revolve([(0.065, -0.02), (0.088, -0.02), (0.092, 0.02), (0.072, 0.04)], 'METAL', chrome, n=16), T(0.43, 0.0, 0.98) @ Ry(math.pi / 2))
    g.merge(sphere(0.072, 'LAMP', hexc('#fff2cc', 0.85), 1, (0.45, 1.0, 1.0), (0.44, 0.0, 0.98)))
    # Speedometer bezel on top of headset
    g.merge(revolve([(0.005, 0.0), (0.045, 0.0), (0.045, 0.015), (0.005, 0.015)], 'CERAMIC', hexc('#efeae0', 0.06), n=12), T(0.32, 0.0, 1.05))
    # Handlebar grips, brake levers & twin chrome mirrors on curved stalks
    g.merge(rod([[0.32, -0.36, 0.98], [0.32, 0.36, 0.98]], 0.018, 'IRON', black, 8))
    for sy in (-1, 1):
        g.merge(rod([[0.32, sy * 0.24, 0.98], [0.32, sy * 0.37, 0.98]], 0.022, 'IRON', black, 8))
        g.merge(rod([[0.36, sy * 0.22, 0.96], [0.39, sy * 0.34, 0.95]], 0.007, 'METAL', chrome, 6))
        # Curved chrome mirror stalk + round mirror head
        g.merge(rod([[0.33, sy * 0.18, 1.02], [0.32, sy * 0.25, 1.15], [0.30, sy * 0.31, 1.20]], 0.006, 'METAL', chrome, 6))
        g.merge(revolve([(0.005, -0.012), (0.052, -0.012), (0.052, 0.008), (0.005, 0.008)], 'METAL', chrome, n=14), T(0.30, sy * 0.32, 1.21) @ Ry(math.pi / 2))

    # 8. Chrome rear luggage rack (portapacchi), ruby taillight, plate, exhaust & center kickstand
    g.merge(rod([[-0.60, -0.15, 0.72], [-0.86, -0.15, 0.70], [-0.86, 0.15, 0.70], [-0.60, 0.15, 0.72]], 0.010, 'METAL', chrome, 6))
    for ly in (-0.08, 0.0, 0.08):
        g.merge(rod([[-0.60, ly, 0.72], [-0.86, ly, 0.70]], 0.008, 'METAL', chrome, 6))
    g.merge(rod([[-0.62, -0.15, 0.72], [-0.62, -0.15, 0.88], [-0.62, 0.15, 0.88], [-0.62, 0.15, 0.72]], 0.009, 'METAL', chrome, 6))
    g.merge(rbox(0.06, 0.09, 0.10, 0.015, 'PAINTMETAL', hexc('#c41c24', 0.04), (-0.82, 0.0, 0.56)))
    g.merge(rbox(0.02, 0.16, 0.14, 0.004, 'PAPER', hexc('#f4f2ec', 0.04), (-0.81, 0.0, 0.40)))
    # Exhaust muffler
    g.merge(rod([[-0.22, -0.14, 0.22], [-0.56, -0.16, 0.20], [-0.72, -0.15, 0.22]], [0.020, 0.042, 0.022], 'IRON', black, 8))
    # Dual-leg chrome kickstand resting on the pavement
    for sy in (-1, 1):
        g.merge(rod([[-0.08, sy * 0.08, 0.20], [-0.14, sy * 0.17, 0.01]], 0.010, 'METAL', chrome, 6))
    g.merge(rod([[-0.14, -0.17, 0.01], [-0.14, 0.17, 0.01]], 0.010, 'METAL', chrome, 6))
    return g
