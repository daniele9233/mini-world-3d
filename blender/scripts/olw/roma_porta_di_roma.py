# -*- coding: utf-8 -*-
"""Galleria Commerciale Porta di Roma (Roma · Bufalotta) on plateau `riserva_3` (right beside Palestra Juvenia & La Mangiatoia).
Authored to La Piazza+ artisanal & Cycles 4-channel GI standard:
Three terraced pedestrian plazas (Piano -1, Piano 0, Piano +1) linking Galleria Commerciale, IKEA, and Leroy Merlin:
  1. Piano -1 (Z_M1 = 0.14 m): Piazzale ribassato IKEA with pale diagonal-banded stone paving, royal-blue vertically ribbed
     IKEA building (yellow entrance ribbon, 'IKEA Arredamenti', rooftop photovoltaic arrays, outdoor parasols, P GARAGE access),
     and Leroy Merlin's iconic triangular glass/green A-frame pyramid at the south-west corner.
  2. Piano 0 (Z_0 = 3.14 m): Piazzale Decathlon paved in Roman sanpietrini, C-shaped around the central covered descending
     escalator (-1 <-> 0). Bounded by Leroy Merlin (south-west: white facade, 3D rooftop 'LEROY MERLIN' letters, Garden Center,
     green covered 'Entrata' escalator ramp + stairs, pitched greenhouse roofs), Decathlon (north-west blue micro-perforated
     storefront + exterior stairs), Ingresso Sud (north-center: permanent charcoal 'PORTA DI ROMA · GALLERIA COMMERCIALE' fascia,
     deep shadowed portico, Phase-2 modular sliding glass doors + glowing interior vestibule, black wayfinding totem, terraced
     olive/boxwood planters), and the iconic silver-canopy covered ascending escalator + flanking stairs (0 <-> +1).
  3. Piano +1 (Z_P1 = 7.24 m): Upper sanpietrini promenade (east) & cinema terrace (north). Features the sculptural tapered
     slanted metallic Entrance Tower (34 real 3D silver horizontal louver bands + rooftop skylight grid) directly above the
     MAIN EXTERIOR ENTRANCE (Ingresso Principale Nord · Piano 1, Phase-2 modular sliding glass doors + glowing interior vestibule),
     UCI Cinemas IMAX (glazed lobby with 3D horizontal silver brise-soleil louvers + corrugated cinema box + rooftop HVACs),
     Fratelli La Bufala glazed restaurant wing (dark zinc attic, cantilevered Maxischermo with uplights, white slatted benches,
     boxwood hedges, Italian flagpole), and gabled glass gallery skylights over the mall roof.
Authored flat in `L.RESERVED['riserva_3']`, bent onto the R = 90 m planet by `build_porta_di_roma.py`."""
import math
import numpy as np
from .core import *
from . import (
    town as TN,
    signs_porta_di_roma as SP,
    plants as PLNT,
    plants_trees2 as PT2,
    plants_shrubs as PSH,
    plants_pots as PLP,
    props_street as PST,
)
from .props_util import light, rng_, rbox, mulc, bar, rod, revolve, age
from .lungomare import col_mesh, col_box, add_plant

# ------------------------------------------------------------------ Documented 3-Level Terraced Elevations
Z_GND = 0.00   # planet ground / incoming white road apron
Z_M1  = 0.14   # Piano -1: Piazzale IKEA & Piramide Leroy Merlin
Z_0   = 3.14   # Piano 0 : Piazzale Decathlon & Ingresso Sud (Delta = +3.00 m above P-1)
Z_P1  = 7.24   # Piano +1: Terrazza Superiore, Promenade & Ingresso Principale Nord sotto la Torre (Delta = +4.10 m above P0)

# ------------------------------------------------------------------ Shared Material Palette
OCHRE_CONC   = hexc('#b79a6d', 0.14)
OCHRE_DARK   = hexc('#9b8058', 0.18)
OCHRE_LIGHT  = hexc('#c9b086', 0.10)
TRAV_CAP     = hexc('#ded5c4', 0.10)
CHARCOAL     = hexc('#22262c', 0.12)
ZINC_DARK    = hexc('#393f47', 0.14)
SILVER_LOUV  = hexc('#d8dee4', 0.06)
SILVER_DARK  = hexc('#aeb6be', 0.10)
STEEL_GALV   = hexc('#9ca4ac', 0.12)
WHITE_CLEAN  = hexc('#eeeff0', 0.06)
WHITE_CREAM  = hexc('#ebe6dc', 0.08)
IKEA_BLUE    = hexc('#0e4f96', 0.10)
IKEA_YELLOW  = hexc('#efc618', 0.06)
DECA_BLUE    = hexc('#0072ba', 0.08)
DECA_MESH    = hexc('#0b82c8', 0.10)
LEROY_GREEN  = hexc('#2a943a', 0.08)
LEROY_DARK   = hexc('#1d6e2c', 0.10)
LEROY_TEAL   = hexc('#1b4a4e', 0.10)
SANPIETRO_A  = hexc('#7b746c', 0.16)
GLASS_COOL   = hexc('#b8d4e8', 0.14)
GLASS_WARM   = hexc('#f6d8a6', 0.35)
LAMP_WARM    = hexc('#ffe4b2', 0.90)
LAMP_COOL    = hexc('#eef6ff', 0.85)


def _sanpietrini_slab(x0, x1, y0, y1, z, seed=101, step=0.65):
    """Tactile Roman sanpietrini piazza paving (COBBLEFAR stone-sett texture + warm porphyry/basalt variation)."""
    nx = max(4, int(round((x1 - x0) / step)) + 1)
    ny = max(4, int(round((y1 - y0) / step)) + 1)
    xs = np.linspace(x0, x1, nx)
    ys = np.linspace(y0, y1, ny)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    P3 = np.stack([X, Y, np.full_like(X, z)], -1)
    n_macro = fbm(P3.reshape(-1, 3) * 0.22 + seed * 0.7, 3, seed).reshape(X.shape)
    arc_x = (X % 1.60) - 0.80
    arc_y = (Y % 1.60) - 0.80
    fan = np.sin(np.hypot(arc_x, arc_y) * 8.2) * 0.055
    Z = z + 0.003 * n_macro
    P = np.stack([X, Y, Z], -1)
    # COBBLEFAR is non-neutral (tex * tint), so bright warm-grey tint preserves rich Roman basalt/porphyry contrast!
    base = np.array([0.86, 0.82, 0.78])
    tint_rgb = np.clip(base[None, None, :] * (0.94 + 0.10 * n_macro[:, :, None] + fan[:, :, None]), 0.58, 1.0)
    tint = np.concatenate([tint_rgb, np.full((nx, ny, 1), 0.22)], axis=-1)
    g = grid(P, 'COBBLEFAR', tint, 'arc').facing(np.array([0, 0, 1.0]))
    return g


def _parapet(g, p0, p1, z_bot, z_top, thick=0.38, mat='STONE', tint=OCHRE_CONC, cap=True):
    """Architectural ochre concrete retaining wall / parapet between p0(x,y) and p1(x,y) with travertine coping cap."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0; L = float(np.linalg.norm(d))
    if L < 0.05:
        return
    ang = math.atan2(d[1], d[0])
    mid = (p0 + p1) * 0.5
    h = z_top - z_bot
    m = T(mid[0], mid[1], z_bot) @ Rz(ang)
    sub_x = max(2, int(round(L / 1.8)))
    sub_z = max(1, int(round(h / 1.4)))
    g.merge(rbox(L, thick, h, 0.012, mat, tint, (0, 0, h * 0.5), sub=(sub_x, 1, sub_z)), m)
    # Subtle recessed horizontal architectural concrete formwork bands
    for zj in np.arange(1.2, h - 0.25, 1.25):
        g.merge(rbox(L + 0.01, thick + 0.014, 0.035, 0.004, 'STONE', OCHRE_DARK, (0, 0, zj)), m)
    if cap:
        g.merge(rbox(L + 0.04, thick + 0.09, 0.09, 0.014, 'STONEFINE', TRAV_CAP, (0, 0, h + 0.045), sub=(sub_x, 1, 1)), m)


def _walkable_ramp_collider(sk, name, x0, y0, z0, x1, y1, z1, width, surf='stone'):
    """Smooth inclined quad-strip collider connecting (x0,y0,z0) -> (x1,y1,z1) of given width."""
    a = np.array([x0, y0, z0], float); b = np.array([x1, y1, z1], float)
    d = b[:2] - a[:2]; L = float(np.linalg.norm(d))
    if L < 0.05:
        return
    u = d / L; perp = np.array([-u[1], u[0], 0.0]) * (width * 0.5)
    pts = np.array([a - perp, a + perp, b + perp, b - perp], float)
    idx = np.array([[0, 1, 2], [0, 2, 3]], int)
    sk.col.append(dict(kind='mesh', name=f'col_{surf}_{name}', pts=pts, idx=idx))


def _flat_floor_collider(sk, name, x0, x1, y0, y1, z, surf='stone'):
    """Flat tessellated walkable floor collider so bending onto the R = 90 m sphere stays exact."""
    nx = max(2, int(round((x1 - x0) / 3.0)) + 1)
    ny = max(2, int(round((y1 - y0) / 3.0)) + 1)
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij')
    P = np.stack([X, Y, np.full_like(X, z)], -1)
    g = grid(P, 'STONE', TRAV_CAP, 'arc').facing(np.array([0, 0, 1.0]))
    col_mesh(sk, f'col_{surf}_{name}', g)


def _add_sign_panel(g, w, h, uv_rect, m, depth=0.05, frame_mat='IRON', frame_tint=CHARCOAL, lit_trim=False):
    """Framed architectural sign panel subdivided along X so spherical R=90m planet curvature never clips wide signs!"""
    sub_x = max(1, int(round(w / 1.4)))
    if depth > 0:
        g.merge(rbox(w + 0.06, depth, h + 0.06, 0.008, frame_mat, frame_tint, (0, depth * 0.5, 0), sub=(sub_x, 1, 1)), m)
    y_f = -0.010
    u0, v0, u1, v1 = uv_rect
    q = Geo()
    for i in range(sub_x):
        t0, t1 = i / sub_x, (i + 1) / sub_x
        xa = -w * 0.5 + t0 * w
        xb = -w * 0.5 + t1 * w
        ua = u0 + t0 * (u1 - u0)
        ub = u0 + t1 * (u1 - u0)
        SP.sign_quad(q, [xa, y_f, -h * 0.5], [xb, y_f, -h * 0.5], [xb, y_f, h * 0.5], [xa, y_f, h * 0.5], [ua, v0, ub, v1])
    g.merge(q, m)
    if lit_trim:
        g.merge(rbox(w * 0.96, 0.04, 0.035, 0.005, 'LAMP', LAMP_WARM, (0, -0.02, -h * 0.5 - 0.03), sub=(sub_x, 1, 1)), m)


def _rooftop_letter(g, ch, x, y, z, h=1.75, depth=0.22, tint=LEROY_TEAL):
    """Clean 3D geometric block letter facing -Y (or rotated via wrapper) for giant rooftop 'LEROY MERLIN' sign."""
    w = h * 0.62
    t = h * 0.16
    hw, hh = w * 0.5, h * 0.5
    segs = []
    if ch == 'L':
        segs = [(-hw + t * 0.5, 0, t, h), (0, -hh + t * 0.5, w, t)]
    elif ch == 'E':
        segs = [(-hw + t * 0.5, 0, t, h), (0, hh - t * 0.5, w, t), (-t * 0.25, 0, w * 0.82, t), (0, -hh + t * 0.5, w, t)]
    elif ch == 'R':
        segs = [(-hw + t * 0.5, 0, t, h), (0, hh - t * 0.5, w, t), (0, 0.04 * h, w, t), (hw - t * 0.5, hh * 0.52, t, hh * 0.96)]
        # diagonal leg
        g.merge(bar([(x - 0.02, y, z + 0.04 * h), (x + hw - t * 0.3, y, z - hh + t * 0.2)], t * 0.95, depth, 'PAINTMETAL', tint))
    elif ch == 'O':
        segs = [(-hw + t * 0.5, 0, t, h), (hw - t * 0.5, 0, t, h), (0, hh - t * 0.5, w, t), (0, -hh + t * 0.5, w, t)]
    elif ch == 'Y':
        segs = [(0, -hh * 0.52, t, hh * 0.96)]
        g.merge(bar([(x - hw + t * 0.4, y, z + hh), (x, y, z + 0.02 * h)], t * 0.95, depth, 'PAINTMETAL', tint))
        g.merge(bar([(x + hw - t * 0.4, y, z + hh), (x, y, z + 0.02 * h)], t * 0.95, depth, 'PAINTMETAL', tint))
    elif ch == 'M':
        segs = [(-hw + t * 0.5, 0, t, h), (hw - t * 0.5, 0, t, h)]
        g.merge(bar([(x - hw + t * 0.4, y, z + hh - t * 0.2), (x, y, z - 0.08 * h)], t * 0.9, depth, 'PAINTMETAL', tint))
        g.merge(bar([(x + hw - t * 0.4, y, z + hh - t * 0.2), (x, y, z - 0.08 * h)], t * 0.9, depth, 'PAINTMETAL', tint))
    elif ch == 'I':
        segs = [(0, 0, t * 1.1, h)]
    elif ch == 'N':
        segs = [(-hw + t * 0.5, 0, t, h), (hw - t * 0.5, 0, t, h)]
        g.merge(bar([(x - hw + t * 0.5, y, z + hh - t * 0.2), (x + hw - t * 0.5, y, z - hh + t * 0.2)], t * 0.9, depth, 'PAINTMETAL', tint))
    for ox, oz, sw, sh in segs:
        g.merge(rbox(sw, depth, sh, 0.015, 'PAINTMETAL', tint, (x + ox, y, z + oz)))


def _light_pole(sk, x, y, z, h=6.4, arms=2, yaw=0.0):
    """Slender modern multi-head Roman piazza floodlight mast (commerciale4/6/10 silhouette)."""
    g = Geo()
    # Base plinth + tapered galvanized mast
    g.merge(revolve([(0.16, 0), (0.15, 0.35), (0.11, 0.42), (0.09, 1.2), (0.055, h), (0.001, h + 0.04)], 'METAL', STEEL_GALV, 12))
    # Crossbar & twin/triple architectural luminaire heads
    spread = 0.46 if arms == 2 else 0.58
    g.merge(rbox(spread * 2 + 0.14, 0.07, 0.06, 0.01, 'METAL', CHARCOAL, (0, 0, h - 0.18)))
    offs = (-spread, spread) if arms == 2 else (-spread, 0.0, spread)
    for ox in offs:
        g.merge(rbox(0.26, 0.18, 0.09, 0.012, 'METAL', CHARCOAL, (ox, 0.06, h - 0.06)))
        g.merge(rbox(0.22, 0.14, 0.025, 0.004, 'LAMP', LAMP_WARM, (ox, 0.06, h - 0.11)))
    m = T(x, y, z) @ Rz(yaw)
    sk.g.merge(g, m)
    sk.lights.append(light((x, y, z + h - 0.35), 220.0, hexc('#fff1d2')[:3], 0.42))
    col_box(sk, f'hull_metal_pdr_pole_{int(round(x * 10))}_{int(round(y * 10))}', (x, y, z + 1.4), (0.28, 0.28, 2.8))


def _slatted_bench(sk, x, y, z, yaw=0.0, white=True, tag=''):
    """Crisp slatted architectural bench (unnamed 1 white terrace benches & Leroy Merlin wooden benches)."""
    g = Geo()
    w, d, sh = 1.92, 0.56, 0.45
    slat_mat = 'WOODPAINT' if white else 'WOOD'
    slat_tint = hexc('#eceae4', 0.08) if white else hexc('#a6784c', 0.12)
    leg_tint = hexc('#30363e', 0.14)
    # 2 side steel frame legs + armrests
    for sx in (-w * 0.44, w * 0.44):
        g.merge(rbox(0.055, d * 0.88, 0.05, 0.008, 'IRON', leg_tint, (sx, 0, 0.025)))
        g.merge(rbox(0.05, 0.05, sh, 0.006, 'IRON', leg_tint, (sx, -d * 0.36, sh * 0.5)))
        g.merge(rbox(0.05, 0.05, sh + 0.42, 0.006, 'IRON', leg_tint, (sx, d * 0.36, (sh + 0.42) * 0.5)))
        g.merge(rbox(0.05, d * 0.80, 0.045, 0.006, 'IRON', leg_tint, (sx, 0, sh - 0.02)))
        g.merge(rbox(0.05, d * 0.72, 0.04, 0.006, 'IRON', leg_tint, (sx, 0.02, sh + 0.20)))
    # 5 seat slats
    for iy in np.linspace(-d * 0.34, d * 0.30, 5):
        g.merge(rbox(w, 0.082, 0.032, 0.006, slat_mat, slat_tint, (0, iy, sh)))
    # 3 backrest slats
    for iz in (sh + 0.16, sh + 0.28, sh + 0.40):
        g.merge(rbox(w, 0.030, 0.085, 0.006, slat_mat, slat_tint, (0, d * 0.33, iz)))
    m = T(x, y, z) @ Rz(yaw)
    sk.g.merge(g, m)
    col_box(sk, f'hull_wood_pdr_bench_{tag}', (x, y, z + 0.44), (w, d, 0.88), yaw)


def _street_bin(sk, x, y, z):
    """Sleek cylindrical brushed-steel piazza waste bin (visible in commerciale9 & unnamed 1)."""
    g = Geo()
    g.merge(revolve([(0.19, 0), (0.20, 0.04), (0.20, 0.82), (0.18, 0.86), (0.001, 0.86)], 'METAL', STEEL_GALV, 16))
    g.merge(rbox(0.24, 0.14, 0.12, 0.01, 'IRON', CHARCOAL, (0, -0.14, 0.70)))
    sk.g.merge(g, T(x, y, z))


def _escalator_assembly(sk, x0, y0, z0, x1, y1, z1, width=2.8, canopy='silver', stairs_side=1, name='esc'):
    """Detailed covered outdoor twin escalator + optional parallel stairs & walkable smooth ramp collider!
    Starts at low end (x0, y0, z0), climbs to high end (x1, y1, z1)."""
    a = np.array([x0, y0, z0], float)
    b = np.array([x1, y1, z1], float)
    d2 = b[:2] - a[:2]
    run = float(np.linalg.norm(d2))
    rise = float(z1 - z0)
    ang = math.atan2(d2[1], d2[0])
    slope = math.atan2(rise, run)
    diag = math.hypot(run, rise)

    g = Geo()
    # Base local frame: X = along climb (0..run), Y = across width, Z = up from z0
    m0 = T(x0, y0, z0) @ Rz(ang)

    # 1. Solid smooth sloped cheek wall / under-box sealing cleanly down to z0 - 0.15 (zero jagged underside!)
    sk_w = width + (1.68 if stairs_side != 0 else 0.0)
    sk_yc = stairs_side * 0.84 if stairs_side != 0 else 0.0
    # Smooth triangular-trapezoidal solid support prism along climb (X = 0..run, Z = -0.15 .. u*rise - 0.06)
    y_lo, y_hi = sk_yc - sk_w * 0.5, sk_yc + sk_w * 0.5
    Vs = np.array([
        [0.0, y_lo, -0.15], [run, y_lo, -0.15], [run, y_lo, rise - 0.08], [0.0, y_lo, -0.06],
        [0.0, y_hi, -0.15], [run, y_hi, -0.15], [run, y_hi, rise - 0.08], [0.0, y_hi, -0.06],
    ], float)
    Fs = np.array([[0, 1, 2, 3], [5, 4, 7, 6], [1, 5, 6, 2], [4, 0, 3, 7]], int)
    g.add(Vs, Fs, 'STONE', np.tile(OCHRE_CONC if canopy == 'silver' else CHARCOAL, (8, 1)))

    # 2. Ribbed stainless escalator step treads (visual steps along the inclined plane)
    n_steps = max(12, int(round(rise / 0.18)))
    for i in range(n_steps):
        u = (i + 0.5) / n_steps
        sx = u * run
        sz = u * rise
        # Twin tracks with narrow center steel divider
        g.merge(rbox(run / n_steps * 0.92, width - 0.36, 0.10, 0.008, 'METAL', hexc('#525860', 0.16), (sx, 0, sz - 0.03)))
        # Subtle yellow safety nosing stripe on every step edge
        g.merge(rbox(0.035, width - 0.40, 0.015, 0.002, 'PAINTMETAL', hexc('#c9a638', 0.10), (sx - run / n_steps * 0.42, 0, sz + 0.022)))

    # 3. Left, center & right stainless escalator balustrades + black rubber moving handrails
    for by in (-width * 0.5 + 0.10, 0.0, width * 0.5 - 0.10):
        # Inclined lower skirt
        g.merge(rbox(diag + 0.3, 0.12, 0.34, 0.012, 'METAL', STEEL_GALV, (run * 0.5, by, rise * 0.5 + 0.16)),
                T(0, 0, 0) @ T(run * 0.5, by, rise * 0.5 + 0.16) @ Ry(-slope) @ T(-run * 0.5, -by, -(rise * 0.5 + 0.16)))
        # Tempered glass balustrade panel
        g.merge(rbox(diag + 0.15, 0.03, 0.66, 0.004, 'GLASS', GLASS_COOL, (0, 0, 0)),
                T(run * 0.5, by, rise * 0.5 + 0.62) @ Ry(-slope))
        # Black moving rubber handrail
        g.merge(rbox(diag + 0.45, 0.095, 0.075, 0.018, 'IRON', CHARCOAL, (0, 0, 0)),
                T(run * 0.5, by, rise * 0.5 + 0.98) @ Ry(-slope))

    # 4. Overhead Canopy Roof
    canopy_h = 2.65 if canopy == 'silver' else 2.38
    if canopy == 'silver':
        # Iconic Porta di Roma sloped ribbed silver-aluminum canopy (trimmed cleanly inside the escalator slot!)
        cw = width + 0.34
        cl = diag + 1.15
        cm = T(run * 0.5 - 0.15, 0, rise * 0.5 + canopy_h) @ Ry(-slope)
        g.merge(rbox(cl, cw, 0.16, 0.02, 'METAL', SILVER_LOUV, (0, 0, 0)), cm)
        # Sculpted longitudinal roof ribs
        for ry in np.linspace(-cw * 0.45, cw * 0.45, 9):
            g.merge(rbox(cl + 0.02, 0.055, 0.065, 0.008, 'METAL', SILVER_DARK, (0, ry, 0.10)), cm)
        # Sloped side steel fascia skirts + support stanchions
        for sy in (-cw * 0.48, cw * 0.48):
            g.merge(rbox(cl, 0.065, 0.30, 0.01, 'IRON', CHARCOAL, (0, sy, -0.09)), cm)
        for u_p in (0.04, 0.36, 0.68, 0.94):
            px, pz = u_p * run, u_p * rise
            for sy in (-width * 0.5 + 0.06, width * 0.5 - 0.06):
                g.merge(rod([[px, sy, pz], [px, sy, pz + canopy_h - 0.06]], 0.055, 'METAL', CHARCOAL, 8))
        # Continuous warm linear soffit LED strip under canopy
        g.merge(rbox(diag * 0.86, 0.14, 0.03, 0.004, 'LAMP', LAMP_WARM, (0, 0, -0.10)), cm)
    else:
        # Curved dark-steel & glazed canopy on slender cylindrical posts (Piano 0 -> Piano -1 IKEA escalator, commerciale9!)
        cw = width + 0.82
        cl = diag + 1.95
        cm = T(run * 0.5 + 0.35, 0, rise * 0.5 + canopy_h) @ Ry(-slope)
        n_arc = 5
        for k in range(n_arc):
            f0 = -0.5 + k / n_arc; f1 = -0.5 + (k + 1) / n_arc
            fm = (f0 + f1) * 0.5
            ay = fm * cw
            az = 0.26 * (1.0 - (2.0 * fm) ** 2)
            tilt = math.atan2(-0.52 * 2.0 * fm, cw * 0.5)
            g.merge(rbox(cl, cw / n_arc + 0.04, 0.09, 0.01, 'IRON', ZINC_DARK, (0, 0, 0)),
                    cm @ T(0, ay, az) @ Rx(tilt))
        for u_p in (0.06, 0.38, 0.70, 1.02):
            px, pz = u_p * run, min(rise, u_p * rise)
            for sy in (-cw * 0.44, cw * 0.44):
                g.merge(rod([[px, sy, pz], [px, sy, pz + canopy_h + (0.28 if u_p > 0.9 else -0.02)]], 0.055, 'METAL', STEEL_GALV, 8))
        g.merge(rbox(diag * 0.86, 0.12, 0.03, 0.004, 'LAMP', LAMP_WARM, (0, 0, -0.05)), cm)

    # 5. Optional Parallel Open Concrete Steps + Lower Horizontal Shelter Awning (commerciale8/10!)
    if stairs_side != 0:
        sw = 1.65
        sy_c = stairs_side * (width * 0.5 + sw * 0.5 + 0.06)
        n_st = max(14, int(round(rise / 0.165)))
        for i in range(n_st):
            u0, u1 = i / n_st, (i + 1) / n_st
            xm = (u0 + u1) * 0.5 * run
            zt = (i + 1) / n_st * rise
            g.merge(rbox(run / n_st + 0.04, sw, max(0.25, zt + 0.15), 0.008, 'STONEFINE', hexc('#8e8982', 0.16), (xm, sy_c, (zt - 0.15) * 0.5)))
        # Outer stair handrail + low concrete cheek wall
        oy = sy_c + stairs_side * (sw * 0.5 + 0.08)
        g.merge(rbox(diag + 0.2, 0.16, 0.92, 0.01, 'STONE', OCHRE_DARK, (0, 0, 0)),
                T(run * 0.5, oy, rise * 0.5 + 0.38) @ Ry(-slope))
        g.merge(rbox(diag + 0.25, 0.05, 0.05, 0.01, 'METAL', STEEL_GALV, (0, 0, 0)),
                T(run * 0.5, oy, rise * 0.5 + 0.92) @ Ry(-slope))
        # Iconic lower horizontal glass/steel entrance awning at the foot of the stairs (commerciale8/10!)
        if canopy == 'silver':
            aw_y = sy_c - stairs_side * 0.2
            g.merge(rbox(3.4, width + sw + 0.6, 0.10, 0.012, 'METAL', ZINC_DARK, (1.1, stairs_side * (sw * 0.35), 2.55)))
            g.merge(rbox(3.1, width + sw + 0.2, 0.03, 0.004, 'GLASS', GLASS_COOL, (1.1, stairs_side * (sw * 0.35), 2.55)))
            for px_a in (-0.45, 2.55):
                g.merge(rod([[px_a, oy, 0.0], [px_a, oy, 2.55]], 0.055, 'METAL', STEEL_GALV, 8))

    sk.g.merge(g, m0)

    # Baked Cycles under-canopy lights (2 pools along the escalator run)
    for u_l in (0.28, 0.72):
        lp = a + (b - a) * u_l + np.array([0, 0, canopy_h - 0.35])
        sk.lights.append(light(tuple(lp), 95.0, hexc('#fff2d6')[:3], 0.35))

    # Smooth walkable ramp collider across BOTH escalator tracks + parallel stairs!
    tot_w = width + (1.72 if stairs_side != 0 else 0.0)
    y_shift = stairs_side * 0.85 if stairs_side != 0 else 0.0
    perp = np.array([-d2[1] / run, d2[0] / run])
    _walkable_ramp_collider(
        sk, f'pdr_ramp_{name}',
        x0 + perp[0] * y_shift, y0 + perp[1] * y_shift, z0,
        x1 + perp[0] * y_shift, y1 + perp[1] * y_shift, z1,
        tot_w,
    )
    # Guardrail side colliders so player doesn't walk off the sides mid-climb
    for sgn in (-1, 1):
        ey = y_shift + sgn * (tot_w * 0.5 + 0.12)
        c_mid = (a + b) * 0.5 + np.array([perp[0] * ey, perp[1] * ey, 0.8])
        col_box(sk, f'hull_metal_pdr_esc_rail_{name}_{sgn}', tuple(c_mid), (run, 0.24, 2.2), ang)


def _glazed_storefront_bay(g, x0, x1, y, z0, z1, facing='-y', n_bays=4, lit=0.65, depth=0.05):
    """Crisp dark-anodized architectural glazed storefront bay with mullions, transoms & warm recessed interior backing
    (WINDOW plane sits cleanly in front of the backing wall so warm interiors & dark glossy reflections ALWAYS read!)."""
    w = x1 - x0; h = z1 - z0; cx = (x0 + x1) * 0.5; cz = (z0 + z1) * 0.5
    ny = -1.0 if facing == '-y' else 1.0
    sub_x = max(2, n_bays)
    # Outer dark aluminum frame
    g.merge(rbox(w, 0.14, 0.12, 0.008, 'IRON', CHARCOAL, (cx, y, z1 - 0.06), sub=(sub_x, 1, 1)))
    g.merge(rbox(w, 0.14, 0.10, 0.008, 'IRON', CHARCOAL, (cx, y, z0 + 0.05), sub=(sub_x, 1, 1)))
    # Vertical mullions
    for ix in np.linspace(x0, x1, n_bays + 1):
        g.merge(rbox(0.08, 0.16, h, 0.008, 'IRON', CHARCOAL, (ix, y, cz)))
    # Transom bar at 2.48 m
    if h > 2.8:
        g.merge(rbox(w, 0.13, 0.08, 0.006, 'IRON', CHARCOAL, (cx, y, z0 + 2.48), sub=(sub_x, 1, 1)))
    # Interior lit window plane (proud of solid backing wall, 5 cm behind outer glass!)
    g.merge(rbox(w - 0.08, 0.03, h - 0.14, 0.002, 'WINDOW', hexc('#f6d7a4', lit), (cx, y - ny * depth, cz), sub=(sub_x, 1, 2)))
    # Outer crisp reflective glass
    g.merge(rbox(w - 0.08, 0.02, h - 0.14, 0.002, 'GLASS', GLASS_COOL, (cx, y + ny * 0.025, cz), sub=(sub_x, 1, 2)))


def build(seed=2007):
    sk = TN.Sink()
    rng = rng_(seed)
    rects = SP.rects()

    # =========================================================================
    # 0. BASE PLANET APRON (seals flat riserva_3 ground at z = -0.02 m)
    # =========================================================================
    Xg, Yg = np.meshgrid(np.linspace(-26.8, 26.8, 28), np.linspace(-26.8, 26.8, 28), indexing='ij')
    sk.g.merge(grid(np.stack([Xg, Yg, np.full_like(Xg, -0.02)], -1), 'GROUND', hexc('#687450', 0.35), 'arc').facing(np.array([0, 0, 1.0])))
    # Perimeter stone sidewalk apron meeting the incoming white road at (0, -26.5)
    Xa, Ya = np.meshgrid(np.linspace(-25.8, 25.8, 26), np.linspace(-26.6, -16.4, 10), indexing='ij')
    sk.g.merge(grid(np.stack([Xa, Ya, np.full_like(Xa, 0.04)], -1), 'STONEFINE', hexc('#c4baaa', 0.16), 'arc').facing(np.array([0, 0, 1.0])))
    _flat_floor_collider(sk, 'pdr_south_apron', -25.8, 25.8, -26.6, -16.4, 0.04)

    # =========================================================================
    # 1. PIAZZA 1 · PIANO -1 (Z_M1 = 0.14 m) — PIAZZALE RIBASSATO IKEA
    # =========================================================================
    # Pale warm travertine/stone paving with iconic pale diagonal bands (commerciale1 & aerial)
    X1, Y1 = np.meshgrid(np.linspace(-25.2, -11.6, 18), np.linspace(-17.0, 9.6, 30), indexing='ij')
    P1 = np.stack([X1, Y1, np.full_like(X1, Z_M1)], -1)
    n1 = fbm(P1.reshape(-1, 3) * 0.25 + 1.3, 3, 211).reshape(X1.shape)
    # Two pale diagonal stone accent strips crossing Piano -1
    band1 = np.exp(-((X1 * 0.72 + Y1 * 0.69 + 14.2) / 0.65) ** 2)
    band2 = np.exp(-((X1 * 0.68 - Y1 * 0.73 + 9.8) / 0.65) ** 2)
    band = np.clip(band1 + band2, 0.0, 1.0)
    c_base1 = np.array(hexc('#bdb19f')[:3])
    c_band1 = np.array(hexc('#dfd6c6')[:3])
    rgb1 = np.clip((c_base1 * (1 - band[:, :, None]) + c_band1 * band[:, :, None]) * (0.95 + 0.08 * n1[:, :, None]), 0.3, 0.92)
    t1 = np.concatenate([rgb1, np.full(X1.shape + (1,), 0.15)], axis=-1)
    sk.g.merge(grid(P1, 'SLABS', t1, 'arc').facing(np.array([0, 0, 1.0])))
    _flat_floor_collider(sk, 'pdr_piazza_m1', -25.2, -11.6, -17.0, 9.6, Z_M1)
    # Level walkway linking South Apron -> Piano -1 on the West edge (x = -25.4..-22.4, y = -26.2..-16.6)
    _walkable_ramp_collider(sk, 'pdr_south_to_m1', -23.8, -26.2, 0.04, -23.8, -16.6, Z_M1, 3.2)

    # Low stone edge curb on far West perimeter of Piano -1
    _parapet(sk.g, (-25.2, -16.8), (-25.2, 9.6), Z_GND - 0.1, Z_M1 + 0.95, 0.36)
    col_box(sk, 'hull_stone_pdr_m1_west_wall', (-25.2, -3.6, Z_M1 + 0.55), (0.45, 26.6, 1.4))

    # Retaining wall separating Piano -1 (x < -11.8) from Piano 0 (x >= -11.8) — mitered cleanly at corners!
    _parapet(sk.g, (-11.8, -17.0), (-11.8, -2.05), Z_M1 - 0.1, Z_0 + 1.05, 0.44)
    _parapet(sk.g, (-11.8, 1.45), (-11.8, 9.5), Z_M1 - 0.1, Z_0 + 1.05, 0.44)
    col_box(sk, 'hull_stone_pdr_m1_ret_s', (-11.8, -9.5, (Z_M1 + Z_0 + 1.1) * 0.5), (0.50, 14.6, Z_0 + 1.15 - Z_M1))
    col_box(sk, 'hull_stone_pdr_m1_ret_n', (-11.8, 5.5, (Z_M1 + Z_0 + 1.1) * 0.5), (0.50, 7.8, Z_0 + 1.15 - Z_M1))

    # =========================================================================
    # 2. PIAZZA 2 · PIANO 0 (Z_0 = 3.14 m) — PIAZZALE DECATHLON (C-SHAPED!)
    # =========================================================================
    # Built as clean non-overlapping Roman sanpietrini zones wrapping around the descending escalator cut-out
    # (cut-out sits at x = -11.8..-4.4, y = -2.2..+1.6) and extending east to x = +16.0 in front of Escalator 2!
    sk.g.merge(_sanpietrini_slab(-11.8, 16.0, -16.8, -2.2, Z_0, seed=301))
    sk.g.merge(_sanpietrini_slab(-4.4, 16.0, -2.2, 0.2, Z_0, seed=302))
    sk.g.merge(_sanpietrini_slab(-4.4, 11.8, 0.2, 9.2, Z_0, seed=305))
    sk.g.merge(_sanpietrini_slab(-11.8, -4.4, 1.6, 9.2, Z_0, seed=303))
    # Portico floor extending inside Ingresso Sud (y = +9.2..+13.8)
    sk.g.merge(_sanpietrini_slab(0.6, 11.6, 9.2, 13.8, Z_0, seed=304))

    _flat_floor_collider(sk, 'pdr_p0_south', -11.8, 16.0, -16.8, -2.2, Z_0)
    _flat_floor_collider(sk, 'pdr_p0_mid', -4.4, 16.0, -2.2, 0.2, Z_0)
    _flat_floor_collider(sk, 'pdr_p0_east', -4.4, 11.8, 0.2, 9.2, Z_0)
    _flat_floor_collider(sk, 'pdr_p0_north', -11.8, -4.4, 1.6, 9.2, Z_0)
    _flat_floor_collider(sk, 'pdr_p0_portico', 0.6, 11.6, 9.2, 13.6, Z_0)

    # Solid concrete substructure plinths sealing under Piano 0 (dropped -0.06m below Z_0 so ZERO tan dots ever poke through!)
    sk.g.merge(rbox(27.8, 14.6, Z_0 - 0.06, 0.02, 'STONE', OCHRE_DARK, (2.1, -9.5, (Z_0 - 0.06) * 0.5), sub=(8, 4, 2)))
    sk.g.merge(rbox(16.2, 11.4, Z_0 - 0.06, 0.02, 'STONE', OCHRE_DARK, (3.7, 3.5, (Z_0 - 0.06) * 0.5), sub=(5, 4, 2)))
    sk.g.merge(rbox(7.4, 7.6, Z_0 - 0.06, 0.02, 'STONE', OCHRE_DARK, (-8.1, 5.4, (Z_0 - 0.06) * 0.5), sub=(3, 3, 2)))
    # Subtle linear drainage channels across Piazzale Decathlon (visible in commerciale8/9/10)
    for dy_g in (-9.6, 2.2):
        sk.g.merge(rbox(15.2, 0.16, 0.014, 0.002, 'IRON', CHARCOAL, (3.4, dy_g, Z_0 + 0.004), sub=(8, 1, 1)))
    sk.g.merge(rbox(0.16, 24.5, 0.014, 0.002, 'IRON', CHARCOAL, (1.2, -3.8, Z_0 + 0.004), sub=(1, 12, 1)))

    # Guardrail parapets wrapping the descending escalator cut-out on Piano 0 (cleanly mitered corners!)
    _parapet(sk.g, (-11.95, -2.2), (-4.25, -2.2), Z_M1, Z_0 + 1.02, 0.36)
    _parapet(sk.g, (-11.95, 1.6), (-4.25, 1.6), Z_M1, Z_0 + 1.02, 0.36)
    col_box(sk, 'hull_stone_pdr_cut_s', (-8.1, -2.2, Z_0 + 0.55), (7.5, 0.42, 1.25))
    col_box(sk, 'hull_stone_pdr_cut_n', (-8.1, 1.6, Z_0 + 0.55), (7.5, 0.42, 1.25))

    # South arrival grand travertine stairs + smooth accessibility ramp (z = 0.04 -> Z_0 = 3.14 m, x = -2.2..+8.4, y = -25.4..-16.8)
    n_arr = 18
    for i in range(n_arr):
        u0, u1 = i / n_arr, (i + 1) / n_arr
        ym = -24.6 + (u0 + u1) * 0.5 * 7.8
        zt = 0.04 + (i + 1) / n_arr * (Z_0 - 0.04)
        sk.g.merge(rbox(6.8, 7.8 / n_arr + 0.04, zt + 0.08, 0.008, 'STONEFINE', TRAV_CAP, (4.4, ym, (zt - 0.08) * 0.5)))
    _walkable_ramp_collider(sk, 'pdr_arrival_stairs', 4.4, -24.8, 0.04, 4.4, -16.8, Z_0, 6.8)
    # Smooth accessibility ramp right beside the stairs (x = -2.0..+0.8)
    rx0, rx1, ry0, ry1 = -2.0, 0.8, -25.2, -16.8
    r_slope = math.atan2(Z_0 - 0.04, ry1 - ry0)
    r_diag = math.hypot(ry1 - ry0, Z_0 - 0.04)
    sk.g.merge(rbox(2.8, r_diag, 0.35, 0.015, 'STONEFINE', TRAV_CAP, (0, 0, 0)),
               T(-0.6, (ry0 + ry1) * 0.5, (Z_0 + 0.04) * 0.5 - 0.16) @ Rx(r_slope))
    sk.g.merge(rbox(2.8, ry1 - ry0, Z_0 * 0.5, 0.01, 'STONE', OCHRE_CONC, (-0.6, (ry0 + ry1) * 0.5, Z_0 * 0.22)))
    _walkable_ramp_collider(sk, 'pdr_arrival_ramp', -0.6, ry0, 0.04, -0.6, ry1, Z_0, 2.8)
    # Flanking arrival planter walls & South parapet on East side
    _parapet(sk.g, (8.0, -24.8), (8.0, -16.8), 0.0, Z_0 + 0.95, 0.42)
    _parapet(sk.g, (8.0, -16.8), (16.0, -16.8), 0.0, Z_0 + 1.02, 0.42)
    col_box(sk, 'hull_stone_pdr_arr_e', (8.0, -20.8, Z_0 * 0.65), (0.50, 8.2, Z_0 + 1.2))
    col_box(sk, 'hull_stone_pdr_p0_se_parapet', (12.0, -16.8, Z_0 + 0.52), (8.2, 0.50, 1.25))

    # =========================================================================
    # 3. BOTH ICONIC COVERED ESCALATORS + FLANKING STAIRS (100% WALKABLE!)
    # =========================================================================
    # Escalator 1: Piano -1 (x=-11.8, y=-0.3) -> Piano 0 (x=-4.4, y=-0.3) — curved dark canopy!
    _escalator_assembly(sk, -11.8, -0.3, Z_M1, -4.4, -0.3, Z_0, width=2.35, canopy='dark', stairs_side=0, name='m1_to_p0')

    # Escalator 2: Piano 0 (x=13.0, y=-0.2) -> Piano +1 (x=13.0, y=9.4) — open-air slot x=11.8..15.8!
    # Twin escalators at x=11.8..14.2 + parallel open stairs & lower awning on East (stairs_side=-1 -> x=14.25..15.85)!
    _escalator_assembly(sk, 13.0, -0.2, Z_0, 13.0, 9.4, Z_P1, width=2.40, canopy='silver', stairs_side=-1, name='p0_to_p1')

    # =========================================================================
    # 4. DECATHLON (Piano 0 NW) + INGRESSO SUD (Piano 0 N-Center)
    # =========================================================================
    # Retaining/facade wall under Piano +1 slab along y = +9.2 (x = -11.8..+12.4)
    # 4a. Decathlon storefront (x = -10.8..+0.4, y = +9.2, z = Z_0..Z_P1)
    # Cobalt-blue micro-perforated wrap panel on left + recessed glazed entrance
    sk.g.merge(rbox(11.4, 0.45, Z_P1 - Z_0, 0.015, 'PAINTMETAL', DECA_BLUE, (-5.2, 9.42, (Z_0 + Z_P1) * 0.5), sub=(6, 1, 3)))
    # Vertical architectural rib mullions across Decathlon blue mesh panel
    for dx_m in np.linspace(-10.6, -5.0, 9):
        sk.g.merge(rbox(0.06, 0.52, Z_P1 - Z_0 - 0.12, 0.008, 'PAINTMETAL', DECA_MESH, (dx_m, 9.38, (Z_0 + Z_P1) * 0.5)))
    # Glazed Decathlon Entrance bays (x = -4.8..+0.1, z = Z_0..Z_0 + 2.75)
    _glazed_storefront_bay(sk.g, -4.8, 0.1, 9.18, Z_0, Z_0 + 2.72, facing='-y', n_bays=4, lit=0.72)
    # Iconic DECATHLON fascia sign above storefront
    _add_sign_panel(sk.g, 8.6, 1.18, rects['decathlon_sign'], T(-4.9, 9.14, Z_P1 - 0.68), depth=0.06, frame_tint=DECA_BLUE, lit_trim=True)
    col_box(sk, 'hull_stone_pdr_decathlon', (-5.2, 10.6, (Z_0 + Z_P1) * 0.5), (11.4, 2.8, Z_P1 - Z_0 + 0.3))
    sk.lights.append(light((-2.4, 8.2, Z_0 + 3.2), 110.0, hexc('#e8f4ff')[:3], 0.35))

    # Exterior concrete stair tucked at far-left edge of Decathlon climbing to Piano +1 terrace (commerciale7/10!)
    n_ds = 20
    for i in range(n_ds):
        ym = 9.0 - (i + 0.5) * (6.8 / n_ds)
        zt = Z_P1 - (i + 0.5) * ((Z_P1 - Z_0) / n_ds)
        sk.g.merge(rbox(1.55, 6.8 / n_ds + 0.04, max(0.3, zt - Z_0 + 0.1), 0.006, 'STONEFINE', TRAV_CAP, (-10.95, ym, (Z_0 + zt) * 0.5)))
    _walkable_ramp_collider(sk, 'pdr_deca_stairs', -10.95, 2.2, Z_0, -10.95, 9.2, Z_P1, 1.55)
    sk.g.merge(rbox(0.12, 7.0, 0.96, 0.01, 'STONE', OCHRE_CONC, (-10.12, 5.6, (Z_0 + Z_P1) * 0.5 + 0.42)),
               T(-10.12, 5.6, (Z_0 + Z_P1) * 0.5 + 0.42) @ Rx(math.atan2(Z_P1 - Z_0, 6.8)) @ T(10.12, -5.6, -((Z_0 + Z_P1) * 0.5 + 0.42)))

    # 4b. INGRESSO SUD · PIANO 0 (x = +0.6..+11.6, y = +9.2..+13.8, z = Z_0..Z_P1)
    # Warm ochre architectural concrete piers flanking the deep recessed portico
    sk.g.merge(rbox(1.20, 4.8, Z_P1 - Z_0, 0.015, 'STONE', OCHRE_CONC, (0.95, 11.5, (Z_0 + Z_P1) * 0.5), sub=(2, 4, 3)))
    sk.g.merge(rbox(1.30, 4.8, Z_P1 - Z_0, 0.015, 'STONE', OCHRE_CONC, (11.35, 11.5, (Z_0 + Z_P1) * 0.5), sub=(2, 4, 3)))
    # Deep portico soffit ceiling pulled back to y = 9.35 so porta_fascia at y = 9.04 NEVER clips!
    sk.g.merge(rbox(10.8, 4.6, 1.15, 0.012, 'STONE', hexc('#d2cec6', 0.10), (6.1, 11.68, Z_P1 - 0.58), sub=(8, 3, 1)))
    # Permanent sleek anthracite 'PORTA DI ROMA · GALLERIA COMMERCIALE' fascia spanning proudly above the portal (commerciale2/6!)
    _add_sign_panel(sk.g, 9.8, 1.06, rects['porta_fascia'], T(6.1, 9.04, Z_P1 - 0.56), depth=0.14, frame_tint=CHARCOAL, lit_trim=True)

    # Recessed warm ceiling downlights inside the Ingresso Sud portico
    for lx_p in (2.8, 5.0, 7.2, 9.4):
        for ly_p in (10.4, 12.4):
            sk.g.merge(revolve([(0.12, 0), (0.12, 0.02), (0.001, 0.02)], 'LAMP', LAMP_WARM, 10), T(lx_p, ly_p, Z_P1 - 1.16))
    sk.lights.append(light((4.0, 11.4, Z_P1 - 1.35), 160.0, hexc('#fff0cf')[:3], 0.45))
    sk.lights.append(light((8.2, 11.4, Z_P1 - 1.35), 160.0, hexc('#fff0cf')[:3], 0.45))

    # Rear wall of Ingresso Sud portico (y = +13.65): FIXED glazed side-lights + PHASE-2 MODULAR DOUBLE SLIDING DOOR OPENING!
    # Left & right glazed sidelights flanking the animated sliding doors (doors mounted at x = 6.1, y = 13.65, width = 3.2 m in Three.js!)
    _glazed_storefront_bay(sk.g, 1.55, 4.45, 13.65, Z_0, Z_0 + 2.90, facing='-y', n_bays=2, lit=0.82)
    _glazed_storefront_bay(sk.g, 7.75, 10.65, 13.65, Z_0, Z_0 + 2.90, facing='-y', n_bays=2, lit=0.82)
    # Warm glowing recessed interior gallery vestibule backing behind the sliding doors (y = 13.65..16.2)
    sk.g.merge(rbox(9.4, 2.7, 0.08, 0.008, 'STONEFINE', hexc('#e6dfd2', 0.06), (6.1, 15.0, Z_0 - 0.02)))
    sk.g.merge(rbox(9.4, 0.14, 2.98, 0.008, 'WINDOW', hexc('#ffe4b8', 0.88), (6.1, 16.2, Z_0 + 1.49)))
    sk.g.merge(rbox(9.4, 2.6, 0.10, 0.008, 'PLASTER', hexc('#f2ece0', 0.02), (6.1, 15.0, Z_0 + 2.94)))
    sk.g.merge(rbox(4.8, 0.25, 0.04, 0.004, 'LAMP', LAMP_WARM, (6.1, 15.0, Z_0 + 2.86)))
    sk.lights.append(light((6.1, 14.9, Z_0 + 2.65), 180.0, hexc('#ffe8bf')[:3], 0.50))
    # Colliders sealing piers & interior back wall (leaving doorway clear up to y=13.55 for animated doors!)
    col_box(sk, 'hull_stone_pdr_sud_pier_l', (0.95, 11.5, (Z_0 + Z_P1) * 0.5), (1.28, 4.8, Z_P1 - Z_0))
    col_box(sk, 'hull_stone_pdr_sud_pier_r', (11.35, 11.5, (Z_0 + Z_P1) * 0.5), (1.36, 4.8, Z_P1 - Z_0))
    col_box(sk, 'hull_stone_pdr_sud_back', (6.1, 13.85, (Z_0 + Z_P1) * 0.5), (9.8, 0.45, Z_P1 - Z_0))

    # Terraced stone planter boxes & iconic tall matte-black PORTA DI ROMA wayfinding totem right of Ingresso Sud (commerciale6/8/10!)
    sk.g.merge(rbox(2.15, 3.10, 0.72, 0.02, 'STONE', OCHRE_CONC, (10.75, 7.35, Z_0 + 0.36)))
    sk.g.merge(rbox(2.23, 3.18, 0.08, 0.01, 'STONEFINE', TRAV_CAP, (10.75, 7.35, Z_0 + 0.74)))
    sk.g.merge(rbox(1.90, 2.85, 0.14, 0.01, 'SOIL', hexc('#4a3c2e', 0.30), (10.75, 7.35, Z_0 + 0.68)))
    col_box(sk, 'hull_stone_pdr_sud_planter', (10.75, 7.35, Z_0 + 0.55), (2.25, 3.20, 1.15))

    # Iconic tall matte-black wayfinding totem standing right beside the planter & escalator foot!
    tot_x, tot_y = 10.65, 5.15
    tot_g = Geo()
    tot_g.merge(rbox(0.76, 0.24, 3.65, 0.02, 'IRON', CHARCOAL, (0, 0, 1.825)))
    # Slanted architectural chamfer crown at top of totem (exact commerciale6/8!)
    tot_g.merge(rbox(0.78, 0.26, 0.16, 0.015, 'METAL', STEEL_GALV, (0, 0, 3.68)), T(0, 0, 3.68) @ Ry(-0.18) @ T(0, 0, -3.68))
    SP.sign_quad(tot_g, [-0.34, -0.128, 0.24], [0.34, -0.128, 0.24], [0.34, -0.128, 3.52], [-0.34, -0.128, 3.52], rects['totem_front'])
    SP.sign_quad(tot_g, [0.34, 0.128, 0.24], [-0.34, 0.128, 0.24], [-0.34, 0.128, 3.52], [0.34, 0.128, 3.52], rects['totem_front'])
    sk.g.merge(tot_g, T(tot_x, tot_y, Z_0))
    col_box(sk, 'hull_metal_pdr_totem', (tot_x, tot_y, Z_0 + 1.85), (0.82, 0.32, 3.75))

    # Ochre architectural retaining wall of Piano +1 terrace wrapping East along x = +16.0 (completely clear of Escalator 2!)
    _parapet(sk.g, (16.0, -16.8), (16.0, 9.4), Z_0 - 0.1, Z_P1 + 1.05, 0.46)
    # Decorative vertical wood-slat balustrade crowning the Piano +1 terrace wall (exact commerciale8!)
    for sy_sl in np.arange(-16.2, -0.4, 0.22):
        sk.g.merge(rbox(0.06, 0.06, 0.92, 0.008, 'WOOD', hexc('#8e7a62', 0.18), (15.82, sy_sl, Z_P1 + 0.56)))
    sk.g.merge(rbox(0.14, 16.0, 0.06, 0.01, 'METAL', CHARCOAL, (15.82, -8.3, Z_P1 + 1.04)))
    col_box(sk, 'hull_stone_pdr_east_ret', (16.0, -3.7, (Z_0 + Z_P1 + 1.1) * 0.5), (0.54, 26.4, Z_P1 + 1.2 - Z_0))
    # Subtle lower shop window & utility door recessed in the ochre wall at Piano 0 (visible in commerciale8/10!)
    sk.g.merge(rbox(0.08, 1.85, 1.35, 0.01, 'GLASS', GLASS_COOL, (15.74, -8.8, Z_0 + 1.65)))
    sk.g.merge(rbox(0.10, 1.95, 1.45, 0.01, 'IRON', CHARCOAL, (15.76, -8.8, Z_0 + 1.65)))
    sk.g.merge(rbox(0.08, 1.65, 2.25, 0.01, 'PAINTMETAL', WHITE_CLEAN, (15.74, -12.4, Z_0 + 1.12)))

    # =========================================================================
    # 5. PIAZZA 3 · PIANO +1 (Z_P1 = 7.24 m) — PROMENADE SUPERIORE & TERRAZZA
    # =========================================================================
    # L-shaped Roman sanpietrini upper terrace (exact right green polygon + terrace above Decathlon/Ingresso Sud!)
    #   (a) North cinema/gallery terrace & escalator landing: x = -11.4..+21.8, y = +9.4..+15.6
    #   (b) East main promenade (Fratelli La Bufala -> Entrance Tower): x = +16.0..+21.8, y = -16.4..+9.4
    sk.g.merge(_sanpietrini_slab(-11.4, 21.8, 9.4, 15.6, Z_P1, seed=401))
    sk.g.merge(_sanpietrini_slab(16.0, 21.8, -16.4, 9.4, Z_P1, seed=402))
    _flat_floor_collider(sk, 'pdr_p1_north', -11.4, 21.8, 9.4, 15.6, Z_P1)
    _flat_floor_collider(sk, 'pdr_p1_east', 16.0, 21.8, -16.4, 9.4, Z_P1)

    # Solid substructure strictly under the East Piano +1 promenade (top dropped -0.06m so ZERO tan dots poke through!)
    sk.g.merge(rbox(10.0, 32.4, Z_P1 - 0.06, 0.02, 'STONE', OCHRE_CONC, (21.0, -0.2, (Z_P1 - 0.06) * 0.5), sub=(3, 10, 3)))
    # South parapet closing the south end of Piano +1 promenade (y = -16.4)
    _parapet(sk.g, (16.0, -16.4), (21.8, -16.4), Z_P1 - 0.1, Z_P1 + 1.05, 0.40)
    col_box(sk, 'hull_stone_pdr_p1_south_par', (18.9, -16.4, Z_P1 + 0.55), (6.0, 0.48, 1.25))

    # North terrace edge parapet overlooking Piano 0 (y = +9.35, x = -10.0..+11.7) + lush planter troughs!
    _parapet(sk.g, (-10.0, 9.35), (11.7, 9.35), Z_P1 - 0.12, Z_P1 + 0.98, 0.36)
    col_box(sk, 'hull_stone_pdr_p1_n_par', (0.85, 9.35, Z_P1 + 0.52), (21.8, 0.44, 1.18))
    # Raised terrace olive planters right above Ingresso Sud (clearly visible in commerciale2/6/7!)
    sk.g.merge(rbox(6.4, 1.85, 0.72, 0.02, 'STONE', OCHRE_CONC, (6.2, 10.55, Z_P1 + 0.36)))
    sk.g.merge(rbox(6.1, 1.55, 0.12, 0.01, 'SOIL', hexc('#4a3c2e', 0.30), (6.2, 10.55, Z_P1 + 0.68)))
    col_box(sk, 'hull_stone_pdr_p1_planter', (6.2, 10.55, Z_P1 + 0.50), (6.5, 1.95, 1.10))

    # Low shop wing skylight strip edging the west side of the East Promenade (between P0 and P+1, aerial photo!)
    for iy_sk in np.arange(-14.2, -2.4, 2.2):
        sk.g.merge(rbox(1.35, 1.85, 0.42, 0.015, 'GLASS', GLASS_COOL, (16.85, iy_sk, Z_P1 + 0.22)))
        sk.g.merge(rbox(1.42, 0.08, 0.46, 0.008, 'METAL', CHARCOAL, (16.85, iy_sk - 0.92, Z_P1 + 0.23)))

    # =========================================================================
    # 6. HERO LANDMARK #1 — LA TORRE D'INGRESSO & INGRESSO PRINCIPALE NORD (PIANO +1)
    # =========================================================================
    tx0, tx1, ty0, ty1 = 12.6, 21.4, 14.8, 22.8
    tcx, tcy = (tx0 + tx1) * 0.5, (ty0 + ty1) * 0.5
    # 6a. Lower Entrance Vestibule Base at Piano +1 (z = Z_P1 .. Z_P1 + 4.10 m = 11.34 m)
    # Flanking warm-ochre & brushed-silver piers
    sk.g.merge(rbox(1.45, 8.0, 4.10, 0.015, 'STONE', OCHRE_CONC, (tx0 + 0.72, tcy, Z_P1 + 2.05)))
    sk.g.merge(rbox(1.45, 8.0, 4.10, 0.015, 'STONE', OCHRE_CONC, (tx1 - 0.72, tcy, Z_P1 + 2.05)))
    # Brushed-aluminum stepped cantilever soffit directly beneath the Tower (exact unnamed 2!)
    sk.g.merge(rbox(9.2, 8.4, 1.15, 0.02, 'METAL', SILVER_LOUV, (tcx, tcy - 0.12, Z_P1 + 3.65), sub=(6, 4, 1)))
    for zs_t in (Z_P1 + 3.22, Z_P1 + 3.62, Z_P1 + 4.02):
        sk.g.merge(rbox(9.32, 8.50, 0.05, 0.006, 'METAL', SILVER_DARK, (tcx, tcy - 0.12, zs_t), sub=(6, 1, 1)))
    # Transom Header Sign proudly in front of stepped silver cantilever: PORTA DI ROMA · INGRESSO NORD · PIANO 1
    _add_sign_panel(sk.g, 6.8, 0.92, rects['porta_nord_transom'], T(tcx, ty0 - 0.62, Z_P1 + 3.55), depth=0.10, frame_tint=CHARCOAL, lit_trim=True)

    # Recessed Main Entrance Glass Portal at y = 15.85 (PHASE-2 MODULAR SLIDING DOOR HOOK #2!)
    # Fixed glass side bays flanking the 3.0 m animated sliding doors centered at x = tcx = 17.0
    _glazed_storefront_bay(sk.g, tx0 + 1.45, tcx - 1.55, 15.85, Z_P1, Z_P1 + 3.05, facing='-y', n_bays=1, lit=0.88)
    _glazed_storefront_bay(sk.g, tcx + 1.55, tx1 - 1.45, 15.85, Z_P1, Z_P1 + 3.05, facing='-y', n_bays=1, lit=0.88)
    # Warm glowing interior Piano +1 Mall Vestibule behind the doors (y = 15.85..19.4)
    sk.g.merge(rbox(5.8, 3.6, 0.08, 0.008, 'STONEFINE', hexc('#eae3d6', 0.06), (tcx, 17.6, Z_P1 - 0.02)))
    sk.g.merge(rbox(5.8, 0.16, 3.15, 0.008, 'WINDOW', hexc('#ffe4b8', 0.92), (tcx, 19.4, Z_P1 + 1.58)))
    sk.g.merge(rbox(5.8, 3.6, 0.10, 0.008, 'PLASTER', hexc('#f4efe6', 0.02), (tcx, 17.6, Z_P1 + 3.08)))
    sk.g.merge(rbox(4.2, 0.26, 0.04, 0.004, 'LAMP', LAMP_WARM, (tcx, 17.4, Z_P1 + 3.00)))
    sk.lights.append(light((tcx, 15.1, Z_P1 + 2.85), 185.0, hexc('#fff0d0')[:3], 0.45))
    sk.lights.append(light((tcx, 17.6, Z_P1 + 2.75), 190.0, hexc('#ffe8bf')[:3], 0.50))
    col_box(sk, 'hull_stone_pdr_nord_pier_l', (tx0 + 0.72, tcy, Z_P1 + 2.1), (1.50, 8.0, 4.2))
    col_box(sk, 'hull_stone_pdr_nord_pier_r', (tx1 - 0.72, tcy, Z_P1 + 2.1), (1.50, 8.0, 4.2))
    col_box(sk, 'hull_stone_pdr_nord_back', (tcx, 16.08, Z_P1 + 2.1), (6.0, 0.45, 4.2))

    # 6b. THE SCULPTURAL SLANTED TAPERED METALLIC ENTRANCE TOWER (z = Z_P1 + 4.15 .. 26.8 m!)
    z_tb = Z_P1 + 4.15
    z_tt = 26.80
    th = z_tt - z_tb
    # Core dark tapered shadow prism (so deep shadow lines read crisply between every horizontal silver louver!)
    def _tower_ring(u, inset=0.0):
        # Taper smoothly + authentic slight raked lean northward (+y) and subtle inward taper on X/Y
        hw = (4.35 - 0.95 * u) - inset
        hd = (4.10 - 0.90 * u) - inset
        yc = tcy - 0.25 + 0.75 * u
        return tcx - hw, tcx + hw, yc - hd, yc + hd, z_tb + u * th

    # Inner dark core frustum (8 verts -> 4 quad sides + top cap)
    bx0, bx1, by0, by1, bz = _tower_ring(0.0, 0.14)
    tx0_, tx1_, ty0_, ty1_, tz = _tower_ring(1.0, 0.14)
    Vc = np.array([
        [bx0, by0, bz], [bx1, by0, bz], [bx1, by1, bz], [bx0, by1, bz],
        [tx0_, ty0_, tz], [tx1_, ty0_, tz], [tx1_, ty1_, tz], [tx0_, ty1_, tz],
    ], float)
    Fc = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], int)
    sk.g.add(Vc, Fc, 'IRON', np.tile(CHARCOAL, (8, 1)))

    # 34 REAL 3D CHAMFERED HORIZONTAL SILVER-ALUMINUM LOUVER BANDS wrapping all 4 tapered faces!
    n_louv = 34
    band_h = (th / n_louv) * 0.74
    for i in range(n_louv):
        u0 = i / n_louv
        u1 = (i + 0.74) / n_louv
        ax0, ax1, ay0, ay1, az0 = _tower_ring(u0, 0.0)
        cx0, cx1, cy0, cy1, az1 = _tower_ring(u1, 0.0)
        # Alternate subtle pearl-silver / cool-silver sheen so sunlight sparkles down the slats!
        c_slat = SILVER_LOUV if (i % 2 == 0) else hexc('#cfd6de', 0.07)
        Vl = np.array([
            [ax0, ay0, az0], [ax1, ay0, az0], [ax1, ay1, az0], [ax0, ay1, az0],
            [cx0, cy0, az1], [cx1, cy0, az1], [cx1, cy1, az1], [cx0, cy1, az1],
        ], float)
        Fl = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], int)
        sk.g.add(Vl, Fl, 'METAL', np.tile(c_slat, (8, 1)))
        # Top bevelled lip on each louver catching zenith sky bounce
        ax0i, ax1i, ay0i, ay1i, _ = _tower_ring(u1, 0.14)
        Vlip = np.array([
            [cx0, cy0, az1], [cx1, cy0, az1], [cx1, cy1, az1], [cx0, cy1, az1],
            [ax0i, ay0i, az1], [ax1i, ay0i, az1], [ax1i, ay1i, az1], [ax0i, ay1i, az1],
        ], float)
        Flip = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], int)
        sk.g.add(Vlip, Flip, 'METAL', np.tile(SILVER_DARK, (8, 1)))

    # Rooftop Glazed Skylight Grid crowning the Entrance Tower (verified in commerciale3 & annotated aerial!)
    sx0, sx1, sy0, sy1, sz = _tower_ring(1.0, 0.0)
    sk.g.merge(rbox(sx1 - sx0 + 0.16, sy1 - sy0 + 0.16, 0.24, 0.02, 'METAL', SILVER_LOUV, ((sx0 + sx1) * 0.5, (sy0 + sy1) * 0.5, sz + 0.10)))
    sk.g.merge(rbox(sx1 - sx0 - 0.55, sy1 - sy0 - 0.55, 0.08, 0.008, 'GLASS', GLASS_COOL, ((sx0 + sx1) * 0.5, (sy0 + sy1) * 0.5, sz + 0.22)))
    for gx in np.linspace(sx0 + 0.35, sx1 - 0.35, 7):
        sk.g.merge(rbox(0.08, sy1 - sy0 - 0.40, 0.12, 0.008, 'METAL', SILVER_DARK, (gx, (sy0 + sy1) * 0.5, sz + 0.24)))
    for gy in np.linspace(sy0 + 0.35, sy1 - 0.35, 6):
        sk.g.merge(rbox(sx1 - sx0 - 0.40, 0.08, 0.12, 0.008, 'METAL', SILVER_DARK, ((sx0 + sx1) * 0.5, gy, sz + 0.24)))

    # =========================================================================
    # 7. HERO LANDMARK #2 — UCI CINEMAS IMAX (Piano +1 North-West Wing)
    # =========================================================================
    # 7a. Lower Piano +1 continuous glazed retail strip along y = +14.52 (solid ochre wall pulled back to y=14.78 so glass glows!)
    sk.g.merge(rbox(22.6, 10.4, 3.65, 0.02, 'STONE', OCHRE_CONC, (0.1, 20.0, Z_P1 + 1.825), sub=(8, 4, 2)))
    _glazed_storefront_bay(sk.g, -10.4, 10.6, 14.52, Z_P1, Z_P1 + 3.18, facing='-y', n_bays=12, lit=0.72)
    # Iconic dark anthracite overhanging architectural canopy fascia across the whole Piano +1 cinema/retail strip
    sk.g.merge(rbox(23.0, 11.2, 1.15, 0.02, 'IRON', ZINC_DARK, (0.1, 19.8, Z_P1 + 4.18), sub=(8, 3, 1)))
    col_box(sk, 'hull_stone_pdr_uci_base', (0.1, 19.8, Z_P1 + 2.4), (22.8, 10.8, 4.9))

    # 7b. Cantilevered UCI Cinema Glass Lobby wrapped in 3D Horizontal Silver Brise-Soleil Louvers!
    # (x = -9.6..+1.8, y = +14.2..+22.8, z = Z_P1 + 4.75 .. Z_P1 + 10.65 = 11.99..17.89 m)
    z_ub = Z_P1 + 4.75
    z_ut = Z_P1 + 10.65
    sk.g.merge(rbox(11.4, 8.6, z_ut - z_ub, 0.02, 'METAL', SILVER_LOUV, (-3.9, 18.6, (z_ub + z_ut) * 0.5), sub=(4, 3, 2)))
    # Recessed tall glass curtain wall on the South (-y) & West (-x) lobby faces
    _glazed_storefront_bay(sk.g, -9.2, 1.4, 14.26, z_ub + 0.15, z_ut - 0.35, facing='-y', n_bays=7, lit=0.76)
    # 15 Projecting 3D Horizontal Silver Brise-Soleil Louver Blades across the cinema glass lobby!
    for zl in np.linspace(z_ub + 0.35, z_ut - 0.45, 15):
        sk.g.merge(rbox(11.1, 0.42, 0.10, 0.01, 'METAL', SILVER_LOUV, (-3.9, 14.02, zl)))
    # Vertical steel louver support fins
    for xl_f in np.linspace(-9.3, 1.5, 6):
        sk.g.merge(rbox(0.09, 0.48, z_ut - z_ub - 0.55, 0.008, 'METAL', SILVER_DARK, (xl_f, 14.08, (z_ub + z_ut) * 0.5 - 0.05)))
    # Projecting roof cornice eyebrow above the brise-soleil
    sk.g.merge(rbox(12.2, 9.2, 0.36, 0.02, 'METAL', SILVER_LOUV, (-3.9, 18.4, z_ut + 0.16)))

    # 7c. Corrugated Silver-Grey Cinema Auditorium Box + Iconic UCI CINEMAS IMAX Logo (x = +1.8..+10.2)
    z_ct = Z_P1 + 11.60
    sk.g.merge(rbox(8.6, 10.2, z_ct - z_ub, 0.02, 'METAL', hexc('#c4cbd2', 0.08), (6.0, 19.6, (z_ub + z_ct) * 0.5), sub=(4, 4, 3)))
    for zr in np.arange(z_ub + 0.4, z_ct - 0.2, 0.42):
        sk.g.merge(rbox(8.68, 10.28, 0.06, 0.006, 'METAL', SILVER_DARK, (6.0, 19.6, zr)))
    # Iconic oval UCI CINEMAS IMAX logo facing the piazza (-y) AND facing West toward IKEA (-x)!
    _add_sign_panel(sk.g, 4.4, 2.95, rects['uci_logo'], T(6.0, 14.44, z_ub + 3.65), depth=0.06, frame_tint=SILVER_DARK, lit_trim=False)
    _add_sign_panel(sk.g, 4.2, 2.80, rects['uci_logo'], T(-9.66, 18.6, z_ub + 3.15) @ Rz(-math.pi / 2), depth=0.06, frame_tint=SILVER_DARK, lit_trim=False)

    # Detailed Rooftop HVAC Chillers & Mechanical Plenums on UCI Cinemas roof (authentic aerial view!)
    for hx, hy, hw, hd, hh in (
        (-6.2, 18.8, 2.8, 2.0, 1.35), (-1.8, 19.6, 3.2, 2.4, 1.55),
        (4.2, 19.2, 2.6, 3.2, 1.45),  (7.6, 20.6, 2.2, 2.6, 1.30),
    ):
        hz0 = z_ut + 0.32 if hx < 1.8 else z_ct
        sk.g.merge(rbox(hw, hd, hh, 0.02, 'METAL', STEEL_GALV, (hx, hy, hz0 + hh * 0.5)))
        sk.g.merge(rbox(hw - 0.3, hd - 0.3, 0.14, 0.01, 'IRON', CHARCOAL, (hx, hy, hz0 + hh + 0.05)))

    # =========================================================================
    # 8. HERO LANDMARK #3 — ALA EST: FRATELLI LA BUFALA, MAXISCHERMO & GALLERIA ROOF
    # =========================================================================
    # East building wing along x = +21.95..+26.3, y = -16.4..+14.8 (pulled 15 cm east of storefront glass at x=21.76!)
    # Lower warm ochre-travertine concrete facade (z = Z_P1..Z_P1 + 4.15 m)
    sk.g.merge(rbox(4.4, 31.2, 4.15, 0.02, 'STONE', OCHRE_CONC, (24.15, -0.8, Z_P1 + 2.075), sub=(2, 12, 2)))
    # Upper dark ribbed charcoal-zinc attic band (z = Z_P1 + 4.15 .. Z_P1 + 6.95 m, exact unnamed 1/2!)
    sk.g.merge(rbox(4.6, 31.4, 2.80, 0.02, 'IRON', ZINC_DARK, (24.08, -0.8, Z_P1 + 5.55), sub=(2, 12, 2)))
    for zy_r in np.arange(-15.5, 14.5, 1.4):
        sk.g.merge(rbox(0.06, 0.05, 2.75, 0.006, 'METAL', CHARCOAL, (21.77, zy_r, Z_P1 + 5.55)))
    col_box(sk, 'hull_stone_pdr_east_wing', (24.1, -0.8, Z_P1 + 3.5), (4.6, 31.4, 7.2))

    # Fratelli La Bufala glazed multi-pane storefront doors facing West (-x) onto East Promenade (y = +3.5..+13.0)
    f_bay = Geo()
    _glazed_storefront_bay(f_bay, -4.6, 4.6, 0.0, 0.0, 3.10, facing='-y', n_bays=6, lit=0.84)
    sk.g.merge(f_bay, T(21.76, 8.2, Z_P1) @ Rz(-math.pi / 2))
    # Projecting vertical dark blade sign: FRATELLI LA BUFALA (exact unnamed 1 & 2!)
    fb_g = Geo()
    fb_g.merge(rbox(1.18, 0.14, 1.72, 0.015, 'IRON', CHARCOAL, (-0.59, 0, 0)))
    SP.sign_quad(fb_g, [-1.14, -0.078, -0.82], [-0.04, -0.078, -0.82], [-0.04, -0.078, 0.82], [-1.14, -0.078, 0.82], rects['fratelli_blade'])
    SP.sign_quad(fb_g, [-0.04, 0.078, -0.82], [-1.14, 0.078, -0.82], [-1.14, 0.078, 0.82], [-0.04, 0.078, 0.82], rects['fratelli_blade'])
    sk.g.merge(fb_g, T(21.78, 12.85, Z_P1 + 3.85))

    # Second casual food/bistrot glazed storefront further south along East Promenade (y = -12.5..-3.5)
    b_bay = Geo()
    _glazed_storefront_bay(b_bay, -4.4, 4.4, 0.0, 0.0, 3.00, facing='-y', n_bays=5, lit=0.74)
    sk.g.merge(b_bay, T(21.76, -8.0, Z_P1) @ Rz(-math.pi / 2))
    sk.lights.append(light((20.2, 8.2, Z_P1 + 3.2), 115.0, hexc('#ffe4b2')[:3], 0.35))
    sk.lights.append(light((20.2, -8.0, Z_P1 + 3.2), 95.0, hexc('#ffe8be')[:3], 0.35))

    # Cantilevered Architectural Maxischermo / Billboard Frame proudly clear of the zinc attic with twin uplights (exact unnamed 1!)
    bb_g = Geo()
    _add_sign_panel(bb_g, 5.4, 3.92, rects['billboard_clean'], T(0, 0, 0), depth=0.26, frame_tint=CHARCOAL, lit_trim=False)
    for ux_b in (-1.65, 1.65):
        bb_g.merge(rod([[ux_b, 0.10, -2.02], [ux_b, -0.72, -2.26]], 0.035, 'IRON', CHARCOAL, 6))
        bb_g.merge(rbox(0.32, 0.22, 0.14, 0.01, 'IRON', CHARCOAL, (ux_b, -0.76, -2.26)))
        bb_g.merge(rbox(0.24, 0.14, 0.03, 0.004, 'LAMP', LAMP_WARM, (ux_b, -0.76, -2.18)))
    sk.g.merge(bb_g, T(21.22, 5.2, Z_P1 + 6.45) @ Rz(-math.pi / 2 - 0.06))
    sk.lights.append(light((20.2, 5.2, Z_P1 + 4.4), 100.0, hexc('#fff2d6')[:3], 0.38))

    # Gabled Glass Gallery Skylights crowning the Mall Roof behind Tower & East Wing (aerial view!)
    sk.g.merge(rbox(4.8, 10.6, 5.6, 0.02, 'STONE', OCHRE_DARK, (23.8, 19.9, Z_P1 + 2.8)))
    for gy_s in np.arange(15.8, 24.4, 2.6):
        sk.g.merge(rbox(3.4, 2.2, 0.95, 0.02, 'GLASS', GLASS_COOL, (23.8, gy_s, Z_P1 + 6.10)))
        sk.g.merge(rbox(3.5, 0.10, 1.05, 0.008, 'METAL', STEEL_GALV, (23.8, gy_s - 1.1, Z_P1 + 6.12)))
    for gy_e in np.arange(-13.5, 12.5, 5.2):
        sk.g.merge(rbox(3.0, 3.8, 0.85, 0.02, 'GLASS', GLASS_COOL, (24.0, gy_e, Z_P1 + 7.35)))
        sk.g.merge(rbox(3.1, 0.10, 0.92, 0.008, 'METAL', STEEL_GALV, (24.0, gy_e, Z_P1 + 7.38)))

    # Tall Italian Tricolor Flagpole on the East Piano +1 Parapet (exact commerciale8!)
    fx, fy = 16.0, -6.2
    sk.g.merge(revolve([(0.09, 0), (0.075, 0.6), (0.045, 9.2), (0.07, 9.32), (0.001, 9.38)], 'METAL', STEEL_GALV, 10), T(fx, fy, Z_P1 + 1.0))
    for fi, fc_hex in enumerate(('#1c8c42', '#f2f2ee', '#c8262e')):
        sk.g.merge(rbox(0.55, 0.03, 1.05, 0.005, 'FABRIC', hexc(fc_hex, 0.35), (fx - 0.30 - fi * 0.55, fy, Z_P1 + 9.45)))

    # =========================================================================
    # 9. IKEA (North-West, Piano -1 — x = -25.8..-11.2, y = +9.5..+25.4)
    # =========================================================================
    ix0, ix1, iy0, iy1 = -25.8, -11.2, 9.5, 25.4
    iz_top = Z_M1 + 11.40
    # Main royal-blue vertically corrugated steel volume
    sk.g.merge(rbox(ix1 - ix0, iy1 - iy0, iz_top - Z_M1, 0.02, 'PAINTMETAL', IKEA_BLUE, ((ix0 + ix1) * 0.5, (iy0 + iy1) * 0.5, (Z_M1 + iz_top) * 0.5), sub=(8, 6, 4)))
    # Real 3D vertical metal corrugation ribs along south (-y) and east (+x) IKEA facades
    for rx_i in np.arange(ix0 + 0.35, ix1 - 0.2, 0.52):
        sk.g.merge(rbox(0.11, 0.12, iz_top - Z_M1 - 0.2, 0.01, 'PAINTMETAL', hexc('#145ba8', 0.10), (rx_i, iy0 - 0.04, (Z_M1 + iz_top) * 0.5)))
    for ry_i in np.arange(iy0 + 0.35, iy1 - 0.2, 0.52):
        sk.g.merge(rbox(0.12, 0.11, iz_top - Z_M1 - 0.2, 0.01, 'PAINTMETAL', hexc('#145ba8', 0.10), (ix1 + 0.04, ry_i, (Z_M1 + iz_top) * 0.5)))
    # Top parapet coping rim
    sk.g.merge(rbox(ix1 - ix0 + 0.20, iy1 - iy0 + 0.20, 0.24, 0.015, 'METAL', CHARCOAL, ((ix0 + ix1) * 0.5, (iy0 + iy1) * 0.5, iz_top + 0.08)))

    # Iconic golden-yellow horizontal glazed entrance band on IKEA south facade (x = -24.6..-15.2)
    sk.g.merge(rbox(9.6, 0.22, 3.85, 0.015, 'PAINTMETAL', IKEA_YELLOW, (-19.9, iy0 - 0.05, Z_M1 + 4.35), sub=(6, 1, 2)))
    _glazed_storefront_bay(sk.g, -24.2, -15.6, iy0 - 0.26, Z_M1 + 3.05, Z_M1 + 5.65, facing='-y', n_bays=7, lit=0.68)
    # Recessed IKEA Piano -1 ground-level entrance canopy & doors
    sk.g.merge(rbox(9.6, 1.65, 0.26, 0.015, 'IRON', CHARCOAL, (-19.9, iy0 - 0.85, Z_M1 + 2.82), sub=(6, 1, 1)))
    _glazed_storefront_bay(sk.g, -23.4, -16.4, iy0 - 0.16, Z_M1, Z_M1 + 2.70, facing='-y', n_bays=4, lit=0.80)
    sk.lights.append(light((-19.9, iy0 - 1.2, Z_M1 + 2.55), 130.0, hexc('#fff2d2')[:3], 0.40))

    # Bold 'IKEA Arredamenti' signage on East-South front facing both Piano -1 & Piano 0!
    _add_sign_panel(sk.g, 4.6, 3.05, rects['ikea_logo'], T(-13.6, iy0 - 0.12, Z_M1 + 7.65), depth=0.06, frame_tint=IKEA_BLUE)
    _add_sign_panel(sk.g, 4.6, 3.05, rects['ikea_logo'], T(ix1 + 0.12, 15.2, Z_M1 + 7.65) @ Rz(math.pi / 2), depth=0.06, frame_tint=IKEA_BLUE)

    # Rooftop Photovoltaic Solar Panel Arrays covering the IKEA roof (verified in commerciale3 & annotated aerial!)
    for sy_pv in np.arange(iy0 + 1.4, iy1 - 1.2, 2.2):
        for sx_pv in np.arange(ix0 + 1.4, ix1 - 1.2, 2.5):
            sk.g.merge(rbox(2.05, 1.35, 0.08, 0.008, 'PAINTMETAL', hexc('#1c2a44', 0.08), (0, 0, 0)),
                       T(sx_pv, sy_pv, iz_top + 0.48) @ Rx(0.24))
            sk.g.merge(rbox(1.90, 0.08, 0.38, 0.005, 'METAL', STEEL_GALV, (sx_pv, sy_pv + 0.35, iz_top + 0.26)))

    # P GARAGE sign & subtle landscaped corner between IKEA & Decathlon
    _add_sign_panel(sk.g, 1.05, 1.05, rects['garage_sign'], T(-12.2, 8.8, Z_M1 + 2.45), depth=0.05, frame_tint=STEEL_GALV)
    # 3 crisp cream café parasols along IKEA lower apron (visible in commerciale4!)
    for px_u in (-23.2, -20.8, -18.4):
        sk.g.merge(rod([[px_u, iy0 - 2.3, Z_M1], [px_u, iy0 - 2.3, Z_M1 + 2.35]], 0.032, 'METAL', STEEL_GALV, 8))
        sk.g.merge(revolve([(1.05, 0.0), (0.62, 0.24), (0.02, 0.42)], 'FABRIC', WHITE_CREAM, 8), T(px_u, iy0 - 2.3, Z_M1 + 2.08))
    col_box(sk, 'hull_stone_pdr_ikea', ((ix0 + ix1) * 0.5, (iy0 + iy1) * 0.5, (Z_M1 + iz_top) * 0.5), (ix1 - ix0 + 0.3, iy1 - iy0 + 0.3, iz_top - Z_M1 + 0.5))

    # =========================================================================
    # 10. LEROY MERLIN (South-West Autonomous Building — x = -24.5..-2.6, y = -24.6..-16.8)
    # =========================================================================
    lx0, lx1, ly0, ly1 = -24.5, -2.6, -24.6, -16.8
    lz_top = Z_0 + 5.85  # ~8.99 m total height
    # Main crisp white corrugated Leroy Merlin building box
    sk.g.merge(rbox(lx1 - lx0, ly1 - ly0, lz_top - Z_M1, 0.02, 'WHITEWASH', WHITE_CLEAN, ((lx0 + lx1) * 0.5, (ly0 + ly1) * 0.5, (Z_M1 + lz_top) * 0.5), sub=(8, 3, 3)))
    # Green parapet crown ribbon along the top edge
    sk.g.merge(rbox(lx1 - lx0 + 0.16, ly1 - ly0 + 0.16, 0.22, 0.01, 'PAINTMETAL', LEROY_GREEN, ((lx0 + lx1) * 0.5, (ly0 + ly1) * 0.5, lz_top + 0.08)))
    # Pitched white greenhouse tent canopies over the Garden Center roof (aerial photo commerciale3!)
    for gx_t in np.linspace(lx0 + 2.2, lx1 - 2.2, 6):
        sk.g.merge(lathe([(2.0, 0.0), (0.04, 1.35)], 'FABRIC', WHITE_CLEAN, n=4, a0=math.pi / 4, a1=math.pi / 4 + TAU),
                   T(gx_t, (ly0 + ly1) * 0.5, lz_top + 0.15) @ S(0.88, 1.75, 1.0))

    # GARDEN CENTER + BRICOLAGE green signage fascia cleanly positioned to the right of the green ramp (commerciale4/5!)
    _add_sign_panel(sk.g, 6.2, 1.45, rects['leroy_garden'], T(-11.4, ly1 + 0.10, Z_0 + 4.45) @ Rz(math.pi), depth=0.05, frame_tint=WHITE_CLEAN)
    # Small ground-level service windows along Piano 0
    for wx_l in (-11.6, -10.5, -9.4):
        sk.g.merge(rbox(0.72, 0.08, 0.92, 0.01, 'GLASS', GLASS_COOL, (wx_l, ly1 + 0.06, Z_0 + 1.45)))
        sk.g.merge(rbox(0.80, 0.10, 1.00, 0.01, 'METAL', STEEL_GALV, (wx_l, ly1 + 0.04, Z_0 + 1.45)))

    # Giant 3D Freestanding Rooftop Letters 'LEROY MERLIN' mounted on steel roof truss facing North (+y) into Piazzale Decathlon!
    ltr_g = Geo()
    word = 'LEROY MERLIN'
    x_cur = -5.6
    for ch in word:
        if ch == ' ':
            x_cur += 0.65
            continue
        _rooftop_letter(ltr_g, ch, x_cur, 0.0, 0.92, h=1.55, depth=0.22, tint=LEROY_TEAL)
        x_cur += 1.06
    ltr_g.merge(rbox(12.4, 0.08, 0.08, 0.008, 'METAL', STEEL_GALV, (0.0, 0.14, 0.25), sub=(8, 1, 1)))
    ltr_g.merge(rbox(12.4, 0.08, 0.08, 0.008, 'METAL', STEEL_GALV, (0.0, 0.14, 1.45), sub=(8, 1, 1)))
    sk.g.merge(ltr_g, T(-8.8, ly1 - 0.35, lz_top + 0.16) @ Rz(math.pi))

    # Iconic Green Covered Escalator Ramp + Steel Truss Stairs ('Entrata') hugging north face of Leroy Merlin (commerciale4/5!)
    # Cohesive enclosed glass-and-emerald bridge climbing smoothly from East (x=-2.9, z=Z_0) up to West landing (x=-8.1, z=Z_0+2.15)!
    lr_run, lr_rise = 5.2, 2.15
    lr_ang = math.atan2(lr_rise, lr_run)
    lr_diag = math.hypot(lr_run, lr_rise)
    rmp_g = Geo()
    # Lower solid emerald-green girder beam, upper emerald roof fascia & sloped tempered glass side curtain (all in one unified frame!)
    rmp_g.merge(rbox(lr_diag, 1.75, 0.56, 0.015, 'PAINTMETAL', LEROY_GREEN, (0, 0, -0.24)))
    rmp_g.merge(rbox(lr_diag + 0.12, 1.92, 0.18, 0.015, 'PAINTMETAL', LEROY_GREEN, (0, 0, 2.15)))
    rmp_g.merge(rbox(lr_diag - 0.08, 1.66, 0.04, 0.005, 'GLASS', GLASS_COOL, (0, 0, 2.24)))
    rmp_g.merge(rbox(lr_diag - 0.10, 0.04, 1.95, 0.005, 'GLASS', GLASS_COOL, (0, 0.85, 1.05)))
    # Crisp vertical white mullions along the glass ramp bridge
    for mx_r in np.linspace(-lr_diag * 0.45, lr_diag * 0.45, 5):
        rmp_g.merge(rbox(0.08, 0.08, 2.10, 0.008, 'PAINTMETAL', WHITE_CLEAN, (mx_r, 0.88, 1.05)))
    # Crisp '› Entrata' signage cleanly centered along the solid green lower girder facing North (+y)!
    _add_sign_panel(rmp_g, 3.6, 0.50, rects['leroy_entrata'], T(0, 0.90, -0.22) @ Rz(math.pi), depth=0.04, frame_tint=LEROY_DARK)
    # Place unified bridge rotated cleanly up from East (-2.9, Z_0) to West (-8.1, Z_0+2.15)
    sk.g.merge(rmp_g, T(-5.5, ly1 + 1.05, Z_0 + 1.25) @ Ry(lr_ang))
    # Upper green landing box & tidy descending green side staircase on the right (west) end
    sk.g.merge(rbox(2.1, 1.85, 0.42, 0.015, 'PAINTMETAL', LEROY_GREEN, (-9.0, ly1 + 1.05, Z_0 + 2.15)))
    sk.g.merge(rbox(2.1, 0.06, 1.05, 0.01, 'PAINTMETAL', LEROY_GREEN, (-9.0, ly1 + 1.95, Z_0 + 2.75)))
    st_ang = math.atan2(2.15, 2.6)
    sk.g.merge(rbox(math.hypot(2.6, 2.15), 1.15, 0.36, 0.012, 'PAINTMETAL', LEROY_GREEN, (0, 0, 0)),
               T(-11.2, ly1 + 1.05, Z_0 + 1.10) @ Ry(-st_ang))
    for px_lr in (-9.9, -8.1, -5.6, -3.1):
        sk.g.merge(rod([[px_lr, ly1 + 1.88, Z_0], [px_lr, ly1 + 1.88, Z_0 + (2.15 if px_lr < -7.5 else 1.25)]], 0.065, 'METAL', STEEL_GALV, 8))
    col_box(sk, 'hull_stone_pdr_leroy_main', ((lx0 + lx1) * 0.5, (ly0 + ly1) * 0.5, (Z_M1 + lz_top) * 0.5), (lx1 - lx0 + 0.3, ly1 - ly0 + 0.3, lz_top - Z_M1 + 0.5))
    col_box(sk, 'hull_metal_pdr_leroy_ramp', (-7.2, ly1 + 1.10, Z_0 + 1.8), (9.4, 2.25, 3.8))

    # ICONIC TRIANGULAR A-FRAME GLASS & GREEN PRISM PAVILION ('LEROY MERLIN / PORTA DI ROMA') — rebuilt clean & crisp!
    # Standing proudly at the NW corner of Leroy Merlin overlooking BOTH Piano -1 & Piano 0 (x=-18.4..-12.8, y=-16.8..-12.0)!
    px0, px1, py0, py1 = -18.4, -12.8, -16.8, -12.0
    pcx, pcy = (px0 + px1) * 0.5, (py0 + py1) * 0.5
    pz0, pz1 = Z_M1, Z_M1 + 8.65
    # Tapered A-frame prism: full width at base, crisp truncated ridge at top (commerciale4/5/9!)
    Vp = np.array([
        [px0, py0, pz0], [px1, py0, pz0], [px1, py1, pz0], [px0, py1, pz0],
        [pcx - 0.62, py0, pz1], [pcx + 0.62, py0, pz1], [pcx + 0.62, py1, pz1], [pcx - 0.62, py1, pz1],
    ], float)
    # Solid white gable faces (North & South) + ridge cap
    sk.g.add(Vp, np.array([[2, 3, 7, 6], [0, 1, 5, 4], [4, 5, 6, 7]], int), 'WHITEWASH', np.tile(WHITE_CLEAN, (8, 1)))
    # Sloped West & East glazed skylights (dark-tinted WINDOW inner backing + crisp GLASS outer skin!)
    sk.g.add(Vp, np.array([[3, 0, 4, 7], [1, 2, 6, 5]], int), 'WINDOW', np.tile(hexc('#dce8ee', 0.35), (8, 1)))
    # Clean flush steel skylight rafters lying strictly on the sloped West & East planes (NO crisscross!)
    slope_w = math.atan2(pz1 - pz0, (pcx - 0.62) - px0)
    slope_len = math.hypot(pz1 - pz0, (pcx - 0.62) - px0)
    for my_p in np.linspace(py0 + 0.25, py1 - 0.25, 6):
        # West sloped rafter
        sk.g.merge(rbox(slope_len, 0.09, 0.12, 0.01, 'METAL', WHITE_CLEAN, (0, 0, 0)),
                   T((px0 + pcx - 0.62) * 0.5, my_p, (pz0 + pz1) * 0.5) @ Ry(-slope_w))
        # East sloped rafter
        sk.g.merge(rbox(slope_len, 0.09, 0.12, 0.01, 'METAL', WHITE_CLEAN, (0, 0, 0)),
                   T((px1 + pcx + 0.62) * 0.5, my_p, (pz0 + pz1) * 0.5) @ Ry(slope_w))
    # Horizontal purlin rungs along the sloped glass skylight (classic greenhouse glazing grid!)
    for u_h in (0.28, 0.52, 0.76):
        z_h = pz0 + u_h * (pz1 - pz0)
        xw_h = px0 + u_h * ((pcx - 0.62) - px0)
        xe_h = px1 + u_h * ((pcx + 0.62) - px1)
        sk.g.merge(rbox(0.08, py1 - py0, 0.08, 0.008, 'METAL', STEEL_GALV, (xw_h, pcy, z_h)))
        sk.g.merge(rbox(0.08, py1 - py0, 0.08, 0.008, 'METAL', STEEL_GALV, (xe_h, pcy, z_h)))
    # Iconic green triangle 'LEROY MERLIN / PORTA DI ROMA' panel flush on the North gable facing Piano -1 & Piano 0!
    _add_sign_panel(sk.g, 4.4, 3.6, rects['leroy_pyramid'], T(pcx, py1 + 0.09, Z_0 + 2.15) @ Rz(math.pi), depth=0.04, frame_tint=LEROY_GREEN)
    # Green base wrap plinth around the pyramid base
    sk.g.merge(rbox(px1 - px0 + 0.14, py1 - py0 + 0.14, 1.05, 0.015, 'PAINTMETAL', LEROY_GREEN, (pcx, pcy, Z_0 + 0.25)))
    col_box(sk, 'hull_stone_pdr_leroy_pyramid', (pcx, pcy, (pz0 + pz1) * 0.5), (px1 - px0 + 0.3, py1 - py0 + 0.3, pz1 - pz0))

    # =========================================================================
    # 11. ARCHITECTURAL STREET FURNITURE, LIGHT POLES & MEDITERRANEAN BOTANICALS
    # =========================================================================
    # Tall sleek piazza light poles across all 3 terraced levels!
    for lx, ly, lz, lh, arms, yaw in (
        # Piano 0 — Piazzale Decathlon
        (-3.2, -11.5, Z_0, 6.4, 2, 0.2),
        (5.4,  -11.5, Z_0, 6.4, 2, -0.2),
        (1.6,   2.8,  Z_0, 6.6, 3, 0.0),
        (-7.6,  5.6,  Z_0, 6.2, 2, 0.4),
        # Piano -1 — Piazzale IKEA
        (-16.5, -4.5, Z_M1, 6.4, 2, 0.0),
        (-21.2,  3.5, Z_M1, 6.4, 2, 0.3),
        # Piano +1 — Promenade Superiore (aligned cleanly along west parapet edge so Tower vista is 100% unobstructed!)
        (16.45, -9.5, Z_P1, 5.6, 2, math.pi / 2),
        (16.45,  2.5, Z_P1, 5.6, 2, math.pi / 2),
        (-3.5,  11.8, Z_P1, 5.8, 2, 0.0),
    ):
        _light_pole(sk, lx, ly, lz, lh, arms, yaw)

    # Slatted white benches on Piano +1 Promenade outside Fratelli La Bufala (exact unnamed 1!)
    for idx_b, by_p1 in enumerate((1.5, 4.2, 6.9)):
        _slatted_bench(sk, 20.95, by_p1, Z_P1, yaw=math.pi / 2, white=True, tag=f'p1_{idx_b}')
    # Wooden park benches tucked neatly beneath Leroy Merlin's green escalator ramp (exact commerciale4/5!)
    _slatted_bench(sk, -4.6, -13.9, Z_0, yaw=0.0, white=False, tag='leroy_0')
    _slatted_bench(sk, -7.2, -13.9, Z_0, yaw=0.0, white=False, tag='leroy_1')
    # Portico side bench inside Ingresso Sud + bench on Piano -1 near IKEA
    _slatted_bench(sk, 2.25, 11.4, Z_0, yaw=-math.pi / 2, white=False, tag='sud_0')
    _slatted_bench(sk, -14.8, 5.8, Z_M1, yaw=0.0, white=False, tag='m1_0')

    # Cylindrical brushed-steel piazza waste bins
    for bx, by, bz in (
        (21.05, -0.4, Z_P1), (21.05, 9.6, Z_P1), (9.4, 5.1, Z_0),
        (-3.0, -13.9, Z_0), (-13.5, 5.8, Z_M1), (7.6, -15.4, Z_0),
    ):
        _street_bin(sk, bx, by, bz)

    # Low trimmed boxwood planter strip behind the white benches on Piano +1 Promenade (unnamed 1!)
    sk.g.merge(rbox(0.68, 9.2, 0.36, 0.015, 'STONE', OCHRE_DARK, (21.42, 4.2, Z_P1 + 0.18)))

    # Real instanced La Piazza botanicals (olives, boxwood hedges, oleanders & rosemary)!
    # (a) Terraced planters right beside Ingresso Sud (Piano 0)
    add_plant(sk, PSH.boxwood(seed=801, r=0.58, shape='ball', density=0.72), T(10.75, 6.45, Z_0 + 0.72))
    add_plant(sk, PSH.boxwood(seed=802, r=0.64, shape='ball', density=0.72), T(10.75, 7.65, Z_0 + 0.72))
    add_plant(sk, PSH.boxwood(seed=806, r=0.54, shape='ball', density=0.70), T(10.75, 8.55, Z_0 + 0.72))
    # (b) Upper terrace olive & shrub planters right above Ingresso Sud & below the Tower (commerciale2/6/7!)
    add_plant(sk, PT2.olive_tree(seed=803, h=3.4, density=0.68), T(4.4, 10.55, Z_P1 + 0.68))
    add_plant(sk, PT2.olive_tree(seed=804, h=2.9, density=0.65), T(7.8, 10.55, Z_P1 + 0.68))
    add_plant(sk, PSH.boxwood(seed=805, r=0.56, shape='ball', density=0.68), T(6.1, 10.55, Z_P1 + 0.68))
    # (c) Trimmed boxwood hedge row behind the Piano +1 white benches (unnamed 1!)
    for ih, hy_b in enumerate((0.4, 1.7, 3.0, 4.3, 5.6, 6.9, 8.1)):
        add_plant(sk, PSH.boxwood(seed=810 + ih, r=0.42, shape='ball', density=0.60), T(21.42, hy_b, Z_P1 + 0.34))
    # (d) Leroy Merlin green ramp planter bed (commerciale4/5!)
    add_plant(sk, PT2.olive_tree(seed=820, h=2.6, density=0.64), T(-3.8, -14.8, Z_0 + 0.02))
    add_plant(sk, PSH.oleander(seed=821, h=1.45, color='#e58fae', density=0.65), T(-6.0, -14.9, Z_0 + 0.02))
    # (e) Piano -1 IKEA terrace olive trees & greenery beside garage corner & parapet (commerciale4/9!)
    add_plant(sk, PT2.olive_tree(seed=825, h=3.6, density=0.68), T(-13.4, 7.6, Z_M1 + 0.02))
    add_plant(sk, PT2.olive_tree(seed=826, h=3.2, density=0.66), T(-13.2, -4.2, Z_M1 + 0.02))
    add_plant(sk, PSH.oleander(seed=827, h=1.6, color='#f2efe8', density=0.64), T(-12.6, 3.2, Z_M1 + 0.02))
    # (f) Welcoming Mediterranean olives & rosemary flanking the South arrival steps from La Piazza!
    add_plant(sk, PT2.olive_tree(seed=830, h=3.8, density=0.68), T(9.4, -22.2, 0.04))
    add_plant(sk, PT2.olive_tree(seed=831, h=3.6, density=0.68), T(-3.4, -25.4, 0.04))
    add_plant(sk, PLP.rosemary(seed=832, density=0.72, h=0.62), T(8.6, -18.2, 0.04))
    add_plant(sk, PLP.rosemary(seed=833, density=0.72, h=0.62), T(8.6, -24.2, 0.04))

    return sk
