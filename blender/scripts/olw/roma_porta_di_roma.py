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
from .core import TAU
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

# Piazzale IKEA / Leroy Merlin (Piano -1), as in Daniele's Google Earth photos (16/12): facing the covered stairs (east),
# Leroy Merlin's gable is on the right (south), the long blue IKEA wall is behind (west), Decathlon closes the left (north).
M1_X0, M1_X1, M1_Y0, M1_Y1 = -24.4, -11.8, -16.8, 21.0
GARD = (-17.6, -13.0, 11.4, 18.6)      # sunken garden beside the garage portal (x0, x1, y0, y1)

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
IKEA_BAND    = hexc('#ffe24a', 0.04)   # brighter: the entrance band and door sit in the facade's shade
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


def _rhombus_slab(x0, x1, y0, y1, z, step=0.22):
    """Beige-pink piazzale paving with light diagonal stripes drawing big rhombuses and a light border (Google Earth photos).
    The pattern is in absolute coordinates, so pieces laid around the sunken garden match up."""
    nx = max(4, int(round((x1 - x0) / step)) + 1)
    ny = max(4, int(round((y1 - y0) / step)) + 1)
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij')
    P = np.stack([X, Y, np.full_like(X, z)], -1)
    n = fbm(P.reshape(-1, 3) * 0.3 + 4.1, 3, 233).reshape(X.shape)
    th = math.radians(58.0)
    per, half = 6.8, 0.26
    def stripe(u):
        f = np.abs(((u + 1.3) / per + 0.5) % 1.0 - 0.5) * per
        return np.clip(1.0 - (f - half) / 0.12, 0.0, 1.0)
    band = np.maximum(stripe(X * math.cos(th) + Y * math.sin(th)), stripe(-X * math.cos(th) + Y * math.sin(th)))
    # light frame strip 1.1 m inside the piazzale edge
    de = np.minimum.reduce([X - M1_X0, M1_X1 - X, Y - M1_Y0, M1_Y1 - Y])
    frame = np.clip(1.0 - np.abs(de - 1.1) / 0.32, 0.0, 1.0)
    band = np.maximum(band, frame)
    c0 = np.array(hexc('#c7ab9c')[:3]); c1 = np.array(hexc('#e2d6ca')[:3])
    rgb = np.clip((c0 * (1 - band[:, :, None]) + c1 * band[:, :, None]) * (0.95 + 0.07 * n[:, :, None]), 0.3, 0.92)
    t = np.concatenate([rgb, np.full(X.shape + (1,), 0.14)], axis=-1)
    return grid(P, 'SLABS', t, 'arc').facing(np.array([0, 0, 1.0]))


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
    elif canopy == 'pitched':
        # White pitched metal roof on posts, like the covered stairs of the piazzale (Google Earth photos)
        cw = width + 0.9
        cl = diag + 2.2
        cm = T(run * 0.5 + 0.35, 0, rise * 0.5 + canopy_h) @ Ry(-slope)
        tilt = 0.30
        hw = cw * 0.27
        for sgn in (-1, 1):
            g.merge(rbox(cl, cw * 0.56, 0.08, 0.012, 'PAINTMETAL', hexc('#eef0f0', 0.06), (0, 0, 0)),
                    cm @ T(0, sgn * hw * math.cos(tilt), 0.30 - hw * math.sin(tilt)) @ Rx(-sgn * tilt))
            for rib in np.linspace(-cl * 0.48, cl * 0.48, 9):
                g.merge(rbox(0.06, cw * 0.56, 0.05, 0.006, 'METAL', hexc('#c9cfd3', 0.08), (rib, 0, 0.06)),
                        cm @ T(0, sgn * hw * math.cos(tilt), 0.30 - hw * math.sin(tilt)) @ Rx(-sgn * tilt))
            g.merge(rbox(cl, 0.08, 0.22, 0.008, 'PAINTMETAL', hexc('#dfe3e5', 0.06), (0, sgn * cw * 0.5, 0.30 - cw * 0.5 * math.tan(tilt) - 0.12)), cm)
        g.merge(rbox(cl + 0.04, 0.16, 0.08, 0.008, 'METAL', hexc('#b9c0c5', 0.08), (0, 0, 0.36)), cm)
        for u_p in (0.06, 0.38, 0.70, 1.02):
            px, pz = u_p * run, min(rise, u_p * rise)
            for sy in (-cw * 0.44, cw * 0.44):
                g.merge(rod([[px, sy, pz], [px, sy, pz + canopy_h + 0.02]], 0.055, 'METAL', STEEL_GALV, 8))
        g.merge(rbox(diag * 0.86, 0.12, 0.03, 0.004, 'LAMP', LAMP_WARM, (0, 0, 0.05)), cm)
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
    # Beige-pink paving with light rhombus stripes, laid around the sunken garden (Google Earth photos, 16/12)
    gx0, gx1, gy0, gy1 = GARD
    for ax0, ax1, ay0, ay1 in ((M1_X0, M1_X1, M1_Y0, gy0), (M1_X0, M1_X1, gy1, M1_Y1),
                               (M1_X0, gx0, gy0, gy1), (gx1, M1_X1, gy0, gy1)):
        sk.g.merge(_rhombus_slab(ax0, ax1, ay0, ay1, Z_M1))
    _flat_floor_collider(sk, 'pdr_piazza_m1', M1_X0, M1_X1, M1_Y0, M1_Y1, Z_M1)
    # Substructure under the piazzale up to the IKEA wall (seals the old apron edge)
    sk.g.merge(rbox(M1_X1 - M1_X0, M1_Y1 - M1_Y0, Z_M1 + 0.1, 0.01, 'STONE', OCHRE_DARK,
                    ((M1_X0 + M1_X1) * 0.5, (M1_Y0 + M1_Y1) * 0.5, (Z_M1 - 0.1) * 0.5 - 0.06), sub=(6, 14, 1)))

    # Sunken garden with trees beside the garage portal: low wall + railing round it, lawn 0.8 m below the piazzale
    z_g = Z_M1 - 0.80
    Xg2, Yg2 = np.meshgrid(np.linspace(gx0, gx1, 8), np.linspace(gy0, gy1, 12), indexing='ij')
    sk.g.merge(grid(np.stack([Xg2, Yg2, np.full_like(Xg2, z_g)], -1), 'GRASS', hexc('#5f7a3c', 0.40), 'arc').facing(np.array([0, 0, 1.0])))
    for (pa, pb) in (((gx0, gy0), (gx1, gy0)), ((gx1, gy0), (gx1, gy1)), ((gx1, gy1), (gx0, gy1)), ((gx0, gy1), (gx0, gy0))):
        _parapet(sk.g, pa, pb, z_g, Z_M1 + 0.48, 0.30, tint=OCHRE_LIGHT)
        pa_, pb_ = np.array(pa, float), np.array(pb, float)
        sk.g.merge(rod([[pa_[0], pa_[1], Z_M1 + 1.02], [pb_[0], pb_[1], Z_M1 + 1.02]], 0.03, 'METAL', STEEL_GALV, 6))
        for u_r in np.linspace(0.0, 1.0, max(2, int(np.linalg.norm(pb_ - pa_) / 1.2)) + 1):
            q = pa_ + (pb_ - pa_) * u_r
            sk.g.merge(rod([[q[0], q[1], Z_M1 + 0.55], [q[0], q[1], Z_M1 + 1.02]], 0.022, 'METAL', STEEL_GALV, 6))
    col_box(sk, 'hull_stone_pdr_garden', ((gx0 + gx1) * 0.5, (gy0 + gy1) * 0.5, Z_M1 + 0.5), (gx1 - gx0 + 0.3, gy1 - gy0 + 0.3, 1.2))

    # Retaining wall separating Piano -1 (x < -11.8) from Piano 0 (x >= -11.8) — mitered cleanly at corners!
    _parapet(sk.g, (-11.8, -17.0), (-11.8, -2.05), Z_M1 - 0.1, Z_0 + 1.05, 0.44)
    _parapet(sk.g, (-11.8, 1.45), (-11.8, 9.5), Z_M1 - 0.1, Z_0 + 1.05, 0.44)
    col_box(sk, 'hull_stone_pdr_m1_ret_s', (-11.8, -9.5, (Z_M1 + Z_0 + 1.1) * 0.5), (0.50, 14.6, Z_0 + 1.15 - Z_M1))
    col_box(sk, 'hull_stone_pdr_m1_ret_n', (-11.8, 5.5, (Z_M1 + Z_0 + 1.1) * 0.5), (0.50, 7.8, Z_0 + 1.15 - Z_M1))
    # Tall wall north of it, up to the Piano +1 terrace (where IKEA used to stand), with the garage portal
    _parapet(sk.g, (-11.8, 9.5), (-11.8, M1_Y1), Z_M1 - 0.1, Z_P1 + 1.05, 0.44)
    col_box(sk, 'hull_stone_pdr_m1_ret_nn', (-11.8, (9.5 + M1_Y1) * 0.5, (Z_M1 + Z_P1 + 1.1) * 0.5), (0.50, M1_Y1 - 9.5, Z_P1 + 1.15 - Z_M1))
    sk.g.merge(rbox(0.06, 4.0, 2.9, 0.008, 'IRON', hexc('#15181c', 0.10), (-12.05, 15.0, Z_M1 + 1.45)))
    sk.g.merge(rbox(0.22, 4.4, 0.30, 0.01, 'STONE', OCHRE_DARK, (-12.10, 15.0, Z_M1 + 3.05)))
    for yy_g in (12.85, 17.15):
        sk.g.merge(rbox(0.22, 0.30, 3.0, 0.01, 'STONE', OCHRE_DARK, (-12.10, yy_g, Z_M1 + 1.5)))
    _add_sign_panel(sk.g, 1.05, 1.05, rects['garage_sign'], T(-12.24, 15.0, Z_M1 + 3.9) @ Rz(-math.pi / 2), depth=0.05, frame_tint=STEEL_GALV)
    # Planter troughs on top of the raised terrace walls (Kiko / Marella terraces in the photos)
    for py_t in (-14.2, -10.6, -7.0, 4.2, 7.4):
        sk.g.merge(rbox(0.9, 2.6, 0.55, 0.015, 'STONE', OCHRE_CONC, (-11.0, py_t, Z_0 + 0.28)))
        sk.g.merge(rbox(0.75, 2.45, 0.08, 0.01, 'SOIL', hexc('#4a3c2e', 0.30), (-11.0, py_t, Z_0 + 0.53)))
        col_box(sk, f'hull_stone_pdr_trough_{int(py_t * 10)}', (-11.0, py_t, Z_0 + 0.3), (0.95, 2.65, 0.6))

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
    _escalator_assembly(sk, -11.8, -0.3, Z_M1, -4.4, -0.3, Z_0, width=2.35, canopy='pitched', stairs_side=0, name='m1_to_p0')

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
    # 9. IKEA — long blue wall closing the piazzale on the WEST (behind you when you face the covered stairs)
    # =========================================================================
    ix0, ix1, iy0, iy1 = -29.4, M1_X0, M1_Y0, 25.6
    iz_top = Z_M1 + 11.40
    icx, icy = (ix0 + ix1) * 0.5, (iy0 + iy1) * 0.5
    sk.g.merge(rbox(ix1 - ix0, iy1 - iy0, iz_top - Z_M1 + 0.3, 0.02, 'PAINTMETAL', IKEA_BLUE, (icx, icy, (Z_M1 - 0.3 + iz_top) * 0.5), sub=(3, 16, 4)))
    # Vertical corrugation ribs on the east facade (facing the piazzale) and on the north end
    ent_y0, ent_y1 = -5.0, 10.0      # entrance group (Daniele's photos, 16/12): yellow band, canopy, doors
    for ry_i in np.arange(iy0 + 0.35, iy1 - 0.2, 0.52):
        zr0 = Z_M1 + 7.45 if ent_y0 - 0.7 < ry_i < ent_y1 + 0.7 else Z_M1 + 0.1   # above the yellow band only
        sk.g.merge(rbox(0.12, 0.11, iz_top - zr0 - 0.1, 0.01, 'PAINTMETAL', hexc('#145ba8', 0.10), (ix1 + 0.04, ry_i, (zr0 + iz_top - 0.1) * 0.5)))
    for rx_i in np.arange(ix0 + 0.35, ix1 - 0.2, 0.52):
        sk.g.merge(rbox(0.11, 0.12, iz_top - Z_M1 - 0.2, 0.01, 'PAINTMETAL', hexc('#145ba8', 0.10), (rx_i, iy1 + 0.04, (Z_M1 + iz_top) * 0.5)))
    sk.g.merge(rbox(ix1 - ix0 + 0.20, iy1 - iy0 + 0.20, 0.24, 0.015, 'METAL', CHARCOAL, (icx, icy, iz_top + 0.08), sub=(3, 16, 1)))
    # ENTRANCE as in Daniele's photos (16/12). Built in a local frame: x = world y (left -> right for a viewer facing IKEA),
    # -y = out of the wall (world +x), then turned onto the facade line x = ix1.
    fac = Geo()
    zb0, zb1 = Z_M1 + 3.35, Z_M1 + 7.40          # big yellow band above the canopy
    fac.merge(rbox(ent_y1 - ent_y0, 0.26, zb1 - zb0, 0.01, 'PAINTMETAL', IKEA_BAND, ((ent_y0 + ent_y1) * 0.5, -0.13, (zb0 + zb1) * 0.5), sub=(10, 1, 3)))
    # front faces painted with the plain yellow of the 'entrata' sign, so band, door and sign are the same IKEA yellow
    eu0, ev0, eu1, ev1 = rects['ikea_entrata']
    YUV = [eu0 + 0.004 * (eu1 - eu0), ev1 - 0.10 * (ev1 - ev0), eu0 + 0.03 * (eu1 - eu0), ev1 - 0.03 * (ev1 - ev0)]
    def ylw(x0_, x1_, z0_, z1_, yy, n=1, nz=3):
        # light is baked per vertex: keep the quads small and their corners off the canopy / floor
        for i_ in range(n):
            xa_, xb_ = x0_ + (x1_ - x0_) * i_ / n, x0_ + (x1_ - x0_) * (i_ + 1) / n
            for j_ in range(nz):
                za_, zb_ = z0_ + (z1_ - z0_) * j_ / nz, z0_ + (z1_ - z0_) * (j_ + 1) / nz
                SP.sign_quad(fac, [xa_, yy, za_], [xb_, yy, za_], [xb_, yy, zb_], [xa_, yy, zb_], YUV)
    ylw(ent_y0, ent_y1, zb0 + 0.04, zb1 - 0.02, -0.266, 20, 6)
    GRIDC = hexc('#d9dcdc', 0.10)
    for gx_ in np.arange(ent_y0, ent_y1 + 0.01, 1.5):                 # white/grey panel grid lines
        fac.merge(rbox(0.06, 0.04, zb1 - zb0, 0.004, 'PAINTMETAL', GRIDC, (gx_, -0.27, (zb0 + zb1) * 0.5)))
    for gz_ in (zb0 + 0.02, zb0 + 1.08, zb1 - 0.95, zb1 - 0.02):
        fac.merge(rbox(ent_y1 - ent_y0, 0.04, 0.06, 0.004, 'PAINTMETAL', GRIDC, ((ent_y0 + ent_y1) * 0.5, -0.27, gz_), sub=(10, 1, 1)))
    # glazed strip in the middle of the yellow band, white mullion grid over the glass
    gs0, gs1, gz0, gz1 = ent_y0 + 1.5, ent_y1 - 1.5, zb0 + 1.20, zb1 - 1.05
    fac.merge(rbox(gs1 - gs0, 0.03, gz1 - gz0, 0.002, 'WINDOW', hexc('#e9d6b2', 0.45), ((gs0 + gs1) * 0.5, -0.28, (gz0 + gz1) * 0.5), sub=(8, 1, 2)))
    fac.merge(rbox(gs1 - gs0, 0.02, gz1 - gz0, 0.002, 'GLASS', GLASS_COOL, ((gs0 + gs1) * 0.5, -0.31, (gz0 + gz1) * 0.5), sub=(8, 1, 2)))
    for mx_ in np.arange(gs0, gs1 + 0.01, 0.75):
        fac.merge(rbox(0.07, 0.06, gz1 - gz0, 0.004, 'PAINTMETAL', WHITE_CLEAN, (mx_, -0.34, (gz0 + gz1) * 0.5)))
    for mz_ in np.linspace(gz0, gz1, 4):
        fac.merge(rbox(gs1 - gs0, 0.06, 0.07, 0.004, 'PAINTMETAL', WHITE_CLEAN, ((gs0 + gs1) * 0.5, -0.34, mz_), sub=(8, 1, 1)))
    # long dark grey canopy sticking out over the walkway
    cdp = 2.3
    fac.merge(rbox(ent_y1 - ent_y0 + 1.2, cdp, 0.36, 0.015, 'PAINTMETAL', hexc('#4a4f55', 0.12), ((ent_y0 + ent_y1) * 0.5, -cdp * 0.5, Z_M1 + 3.17), sub=(10, 2, 1)))
    for lx_c in np.arange(ent_y0 + 0.9, ent_y1, 2.2):
        fac.merge(revolve([(0.13, 0), (0.13, 0.02), (0.001, 0.02)], 'LAMP', LAMP_WARM, 10), T(lx_c, -cdp * 0.55, Z_M1 + 2.96))
    # 'entrata' in red on the canopy edge, above the yellow door
    dx0_, dx1_ = 1.6, 4.8                                   # yellow door portal (about 3 m wide)
    _add_sign_panel(fac, 3.1, 0.87, rects['ikea_entrata'], T((dx0_ + dx1_) * 0.5, -cdp + 0.06, Z_M1 + 3.35 + 0.44), depth=0.04, frame_tint=IKEA_YELLOW)
    # yellow box portal with glass sliding doors, as tall as the canopy
    pd = 0.75
    for px_ in (dx0_ + 0.2, dx1_ - 0.2):
        fac.merge(rbox(0.4, pd, Z_M1 + 3.0, 0.015, 'PAINTMETAL', IKEA_BAND, (px_, -pd * 0.5, (Z_M1 + 3.0) * 0.5)))
    fac.merge(rbox(dx1_ - dx0_, pd, 0.42, 0.015, 'PAINTMETAL', IKEA_BAND, ((dx0_ + dx1_) * 0.5, -pd * 0.5, Z_M1 + 2.79)))
    _glazed_storefront_bay(fac, dx0_ + 0.4, dx1_ - 0.4, -0.08, Z_M1, Z_M1 + 2.58, facing='-y', n_bays=2, lit=0.85)
    for px_ in (dx0_ + 0.2, dx1_ - 0.2):
        ylw(px_ - 0.2, px_ + 0.2, Z_M1 + 0.03, Z_M1 + 2.98, -pd - 0.006, 1, 5)
    ylw(dx0_ + 0.4, dx1_ - 0.4, Z_M1 + 2.6, Z_M1 + 2.98, -pd - 0.006, 4, 1)
    # dark navy wall with '(<-) cambi & resi', and a glazed door further left
    fac.merge(rbox(dx0_ + 3.2, 0.10, 3.0, 0.008, 'PAINTMETAL', hexc('#1a2746', 0.12), ((dx0_ - 3.2 + dx0_) * 0.5, -0.05, Z_M1 + 1.5), sub=(3, 1, 2)))
    _add_sign_panel(fac, 2.5, 0.61, rects['ikea_cambi'], T(dx0_ - 1.6, -0.11, Z_M1 + 2.15), depth=0.0)
    _glazed_storefront_bay(fac, ent_y0 + 0.2, dx0_ - 3.3, -0.06, Z_M1, Z_M1 + 2.6, facing='-y', n_bays=2, lit=0.75)
    # kids' play corner right of the door: low green fence of cartoon trees + a red and yellow slide
    kx0, kx1, kd = dx1_ + 0.8, ent_y1 - 0.4, 2.4
    for kx_ in np.linspace(kx0, kx1, 7):
        fac.merge(rod([[kx_, -kd, Z_M1], [kx_, -kd, Z_M1 + 0.42]], 0.05, 'WOODPAINT', hexc('#7a5634', 0.20), 6))
        fac.merge(rbox(0.52, 0.07, 0.55, 0.03, 'PAINTMETAL', hexc('#3fa34a', 0.10), (kx_, -kd, Z_M1 + 0.68)))
    for kd_ in (0.9, 1.65):
        for kx_ in (kx0, kx1):
            fac.merge(rod([[kx_, -kd_, Z_M1], [kx_, -kd_, Z_M1 + 0.42]], 0.05, 'WOODPAINT', hexc('#7a5634', 0.20), 6))
            fac.merge(rbox(0.07, 0.52, 0.55, 0.03, 'PAINTMETAL', hexc('#3fa34a', 0.10), (kx_, -kd_, Z_M1 + 0.68)))
    sx_s = (kx0 + kx1) * 0.5 - 0.6
    fac.merge(rbox(0.75, 0.75, 1.05, 0.02, 'PAINTMETAL', hexc('#d23a2c', 0.10), (sx_s, -1.2, Z_M1 + 0.52)))
    fac.merge(rbox(0.85, 0.85, 0.08, 0.01, 'PAINTMETAL', hexc('#e8c21e', 0.10), (sx_s, -1.2, Z_M1 + 1.09)))
    fac.merge(rbox(1.7, 0.55, 0.08, 0.02, 'PAINTMETAL', hexc('#efc618', 0.08), (0, 0, 0)), T(sx_s + 1.15, -1.2, Z_M1 + 0.62) @ Ry(0.52))
    for sgn in (-1, 1):
        fac.merge(rbox(1.7, 0.05, 0.16, 0.01, 'PAINTMETAL', hexc('#d23a2c', 0.10), (0, sgn * 0.28, 0.10)), T(sx_s + 1.15, -1.2, Z_M1 + 0.62) @ Ry(0.52))
    # blue steel truss propping the top of the blue wall at the right end
    tr_x = ent_y1 + 0.5
    for tx_ in (tr_x, tr_x + 0.9):
        fac.merge(rod([[tx_, -0.1, iz_top - 0.6], [tx_, -3.0, Z_M1]], 0.12, 'PAINTMETAL', hexc('#1a5aa8', 0.10), 8))
        fac.merge(rod([[tx_, -0.1, Z_M1 + 5.4], [tx_, -3.0, Z_M1]], 0.09, 'PAINTMETAL', hexc('#1a5aa8', 0.10), 8))
        for u_t in (0.3, 0.55, 0.8):
            za = Z_M1 + (iz_top - 0.6 - Z_M1) * (1 - u_t); ya = -0.1 - 2.9 * u_t
            zb = Z_M1 + 5.4 * (1 - u_t); yb = -0.1 - 2.9 * u_t
            fac.merge(rod([[tx_, -0.1, za], [tx_, yb, zb]], 0.05, 'PAINTMETAL', hexc('#1a5aa8', 0.10), 6))
    fac.merge(rod([[tr_x, -3.0, Z_M1 + 0.1], [tr_x + 0.9, -3.0, Z_M1 + 0.1]], 0.08, 'PAINTMETAL', hexc('#1a5aa8', 0.10), 6))
    fac.merge(rbox(1.5, 0.7, 0.12, 0.01, 'IRON', CHARCOAL, (tr_x + 0.45, -3.0, Z_M1 + 0.06)))
    # 'IKEA Arredamenti' on the blue wall right of the yellow band (+ a second one further south)
    _add_sign_panel(fac, 6.2, 4.12, rects['ikea_logo'], T(ent_y1 + 4.6, -0.12, Z_M1 + 6.9), depth=0.06, frame_tint=IKEA_BLUE)
    _add_sign_panel(fac, 4.6, 3.05, rects['ikea_logo'], T(-10.6, -0.12, Z_M1 + 7.9), depth=0.06, frame_tint=IKEA_BLUE)
    # facade built facing -y along local x = world y, turned to face +x on the line x = ix1
    sk.g.merge(fac, T(ix1, 0, 0) @ Rz(math.pi / 2))
    sk.lights.append(light((ix1 + 1.2, (dx0_ + dx1_) * 0.5, Z_M1 + 2.6), 140.0, hexc('#fff2d2')[:3], 0.40))
    sk.lights.append(light((ix1 + 1.2, dx0_ - 2.5, Z_M1 + 2.6), 100.0, hexc('#fff2d2')[:3], 0.40))
    # grey stone setts along the IKEA walkway
    sk.g.merge(_sanpietrini_slab(ix1 + 0.02, ix1 + 3.4, ent_y0 - 0.8, ent_y1 + 1.6, Z_M1 + 0.012, seed=311, step=0.5))
    # white panel and two flagpoles in front of the IKEA wall
    fpx = ix1 + 3.9
    sk.g.merge(rbox(0.14, 1.5, 2.1, 0.02, 'PAINTMETAL', WHITE_CLEAN, (fpx, ent_y1 + 1.6, Z_M1 + 1.25)))
    for ly_ in (ent_y1 + 1.15, ent_y1 + 2.05):
        sk.g.merge(rod([[fpx, ly_, Z_M1], [fpx, ly_, Z_M1 + 0.2]], 0.05, 'METAL', STEEL_GALV, 6))
    for k_f, fy_ in enumerate((ent_y1 + 2.9, ent_y1 + 3.8)):
        sk.g.merge(revolve([(0.07, 0), (0.06, 0.5), (0.04, 7.6), (0.06, 7.7), (0.001, 7.75)], 'METAL', STEEL_GALV, 10), T(fpx, fy_, Z_M1))
        sk.g.merge(rbox(0.03, 1.1, 0.75, 0.005, 'FABRIC', hexc('#1659a8' if k_f == 0 else '#f2c418', 0.35), (fpx, fy_ - 0.58, Z_M1 + 7.2)))
        col_box(sk, f'hull_metal_pdr_ikea_flag_{k_f}', (fpx, fy_, Z_M1 + 1.2), (0.2, 0.2, 2.4))
    # colliders: door portal posts, kids' corner, truss foot, white panel
    for px_ in (dx0_ + 0.2, dx1_ - 0.2):
        col_box(sk, f'hull_metal_pdr_ikea_door_{int(px_ * 10)}', (ix1 + pd * 0.5, px_, Z_M1 + 1.5), (pd, 0.45, 3.0))
    col_box(sk, 'hull_metal_pdr_ikea_kids', (ix1 + kd * 0.5 + 0.2, (kx0 + kx1) * 0.5, Z_M1 + 0.5), (kd + 0.2, kx1 - kx0 + 0.3, 1.0))
    col_box(sk, 'hull_metal_pdr_ikea_truss', (ix1 + 1.6, tr_x + 0.45, Z_M1 + 1.2), (2.9, 1.3, 2.4))
    col_box(sk, 'hull_metal_pdr_ikea_panel', (fpx, ent_y1 + 1.6, Z_M1 + 1.2), (0.3, 1.6, 2.4))
    # Rooftop photovoltaic arrays
    for sy_pv in np.arange(iy0 + 1.4, iy1 - 1.2, 2.2):
        for sx_pv in np.arange(ix0 + 1.3, ix1 - 1.0, 2.5):
            sk.g.merge(rbox(2.05, 1.35, 0.08, 0.008, 'PAINTMETAL', hexc('#1c2a44', 0.08), (0, 0, 0)),
                       T(sx_pv, sy_pv, iz_top + 0.48) @ Rx(0.24))
            sk.g.merge(rbox(1.90, 0.08, 0.38, 0.005, 'METAL', STEEL_GALV, (sx_pv, sy_pv + 0.35, iz_top + 0.26)))
    col_box(sk, 'hull_stone_pdr_ikea', (icx, icy, (Z_M1 + iz_top) * 0.5), (ix1 - ix0 + 0.3, iy1 - iy0 + 0.3, iz_top - Z_M1 + 0.5))

    # Decathlon side block closing the piazzale on the NORTH (blue facade facing Leroy Merlin, photo 1)
    dx0, dx1, dy0, dy1 = M1_X0, -11.6, M1_Y1, 25.6
    dz_top = Z_P1 + 2.6
    sk.g.merge(rbox(dx1 - dx0, dy1 - dy0, dz_top - Z_M1, 0.02, 'STONE', OCHRE_CONC, ((dx0 + dx1) * 0.5, (dy0 + dy1) * 0.5, (Z_M1 + dz_top) * 0.5), sub=(6, 2, 3)))
    sk.g.merge(rbox(dx1 - dx0 - 0.6, 0.30, dz_top - Z_M1 - 2.9, 0.015, 'PAINTMETAL', DECA_BLUE, ((dx0 + dx1) * 0.5, dy0 - 0.10, Z_M1 + 2.75 + (dz_top - Z_M1 - 2.9) * 0.5), sub=(6, 1, 3)))
    for dx_m in np.arange(dx0 + 0.6, dx1 - 0.5, 0.62):
        sk.g.merge(rbox(0.06, 0.36, dz_top - Z_M1 - 3.0, 0.008, 'PAINTMETAL', DECA_MESH, (dx_m, dy0 - 0.14, Z_M1 + 2.75 + (dz_top - Z_M1 - 2.9) * 0.5)))
    _add_sign_panel(sk.g, 8.2, 1.12, rects['decathlon_sign'], T((dx0 + dx1) * 0.5, dy0 - 0.30, Z_M1 + 6.4), depth=0.06, frame_tint=DECA_BLUE, lit_trim=True)
    _glazed_storefront_bay(sk.g, dx0 + 1.6, dx0 + 7.2, dy0 - 0.12, Z_M1, Z_M1 + 2.6, facing='-y', n_bays=4, lit=0.74)
    sk.g.merge(rbox(6.0, 1.3, 0.18, 0.012, 'IRON', CHARCOAL, (dx0 + 4.4, dy0 - 0.75, Z_M1 + 2.72)))
    sk.lights.append(light((dx0 + 4.4, dy0 - 1.2, Z_M1 + 2.4), 110.0, hexc('#e8f4ff')[:3], 0.35))
    col_box(sk, 'hull_stone_pdr_deca_block', ((dx0 + dx1) * 0.5, (dy0 + dy1) * 0.5, (Z_M1 + dz_top) * 0.5), (dx1 - dx0 + 0.3, dy1 - dy0 + 0.5, dz_top - Z_M1 + 0.4))

    # =========================================================================
    # 10. LEROY MERLIN — on the RIGHT of the covered stairs: white wings, GARDEN CENTER signs, green gable entrance
    # =========================================================================
    lx0, lx1, ly0, ly1 = M1_X0, -2.6, -24.6, -16.8
    lz_top = Z_0 + 5.85    # east wing over Piano 0 (~8.99 m)
    lz_w = Z_M1 + 6.0      # lower west wing on the piazzale, so the gable stands out as in the photos
    sk.g.merge(rbox(-11.8 - lx0, ly1 - ly0, lz_w - Z_M1, 0.02, 'WHITEWASH', WHITE_CLEAN, ((lx0 - 11.8) * 0.5, (ly0 + ly1) * 0.5, (Z_M1 + lz_w) * 0.5), sub=(6, 3, 3)))
    sk.g.merge(rbox(lx1 + 11.8, ly1 - ly0, lz_top - Z_M1, 0.02, 'WHITEWASH', WHITE_CLEAN, ((lx1 - 11.8) * 0.5, (ly0 + ly1) * 0.5, (Z_M1 + lz_top) * 0.5), sub=(5, 3, 3)))
    sk.g.merge(rbox(-11.8 - lx0 + 0.16, ly1 - ly0 + 0.16, 0.22, 0.01, 'PAINTMETAL', LEROY_GREEN, ((lx0 - 11.8) * 0.5, (ly0 + ly1) * 0.5, lz_w + 0.08)))
    sk.g.merge(rbox(lx1 + 11.8 + 0.16, ly1 - ly0 + 0.16, 0.22, 0.01, 'PAINTMETAL', LEROY_GREEN, ((lx1 - 11.8) * 0.5, (ly0 + ly1) * 0.5, lz_top + 0.08)))
    # White tent-like greenhouse roofs behind the facade (Garden Center)
    for gx_t in np.linspace(lx0 + 2.2, lx1 - 2.2, 7):
        if -22.6 < gx_t < -13.6:
            continue   # the entrance gable roof runs back here
        zt_ = lz_w if gx_t < -11.8 else lz_top
        sk.g.merge(lathe([(1.9, 0.0), (0.04, 1.30)], 'FABRIC', WHITE_CLEAN, n=4, a0=math.pi / 4, a1=math.pi / 4 + TAU),
                   T(gx_t, (ly0 + ly1) * 0.5 - 0.6, zt_ + 0.15) @ S(0.88, 1.65, 1.0))

    # Green 'GARDEN CENTER' + 'BRICOLAGE · DECORAZIONE · ARREDO BAGNO · GIARDINAGGIO' signs on both wings, small square windows
    for sx_g in (-23.0, -13.2):
        _add_sign_panel(sk.g, 2.5, 0.49, rects['leroy_garden'], T(sx_g, ly1 + 0.08, Z_M1 + 4.55) @ Rz(math.pi), depth=0.05, frame_tint=WHITE_CLEAN)
        for wx_l in (sx_g - 0.62, sx_g + 0.62):
            sk.g.merge(rbox(0.62, 0.08, 0.62, 0.01, 'GLASS', hexc('#5d6f78', 0.20), (wx_l, ly1 + 0.06, Z_M1 + 2.6)))
            sk.g.merge(rbox(0.72, 0.10, 0.72, 0.01, 'PAINTMETAL', LEROY_GREEN, (wx_l, ly1 + 0.04, Z_M1 + 2.6)))
    _add_sign_panel(sk.g, 5.6, 1.10, rects['leroy_garden'], T(-7.2, ly1 + 0.10, Z_0 + 4.35) @ Rz(math.pi), depth=0.05, frame_tint=WHITE_CLEAN)
    for wx_l in (-4.4, -3.4):
        sk.g.merge(rbox(0.62, 0.08, 0.62, 0.01, 'GLASS', hexc('#5d6f78', 0.20), (wx_l, ly1 + 0.06, Z_0 + 3.2)))
        sk.g.merge(rbox(0.72, 0.10, 0.72, 0.01, 'PAINTMETAL', LEROY_GREEN, (wx_l, ly1 + 0.04, Z_0 + 3.2)))

    # ENTRANCE GABLE (photo 4): green-framed opening, 'PORTA DI ROMA' green band, white sloped bands 'LEROY' / 'MERLIN'
    gw, gcx = 7.0, -18.1
    gxa, gxb = gcx - gw * 0.5, gcx + gw * 0.5
    gyf, gyb = ly1 + 3.0, ly1 - 3.4          # front plane (into the piazzale) and back end of the roof prism
    z_op = Z_M1 + 4.46                       # top of the opening = bottom of the band
    z_bd = z_op + 0.86                       # top of the band = base of the triangle
    z_ap = z_bd + 4.80                       # apex (same proportions as the painted gable)
    pil = 0.62
    for xp in (gxa + pil * 0.5, gxb - pil * 0.5):
        sk.g.merge(rbox(pil, gyf - ly1, z_op - Z_M1, 0.015, 'PAINTMETAL', LEROY_GREEN, (xp, (gyf + ly1) * 0.5, (Z_M1 + z_op) * 0.5), sub=(1, 2, 3)))
        col_box(sk, f'hull_metal_pdr_leroy_pil_{int(xp * 10)}', (xp, (gyf + ly1) * 0.5, (Z_M1 + z_op) * 0.5), (pil + 0.1, gyf - ly1 + 0.1, z_op - Z_M1))
    sk.g.merge(rbox(gw, gyf - ly1, z_bd - z_op, 0.015, 'PAINTMETAL', LEROY_DARK, (gcx, (gyf + ly1) * 0.5, (z_op + z_bd) * 0.5), sub=(5, 2, 1)))
    # inner green frame lip, soffit and dark recess with lit glass doors
    sk.g.merge(rbox(gw - 2 * pil, 0.30, 0.22, 0.01, 'PAINTMETAL', LEROY_GREEN, (gcx, gyf - 0.15, z_op - 0.11), sub=(4, 1, 1)))
    sk.g.merge(rbox(gw - 2 * pil, gyf - ly1, 0.06, 0.008, 'PLASTER', hexc('#e9ece8', 0.04), (gcx, (gyf + ly1) * 0.5, z_op - 0.25), sub=(4, 2, 1)))
    sk.g.merge(rbox(gw - 2 * pil, 0.12, z_op - Z_M1, 0.01, 'IRON', hexc('#23292b', 0.12), (gcx, ly1 + 0.20, (Z_M1 + z_op) * 0.5), sub=(4, 1, 2)))
    _glazed_storefront_bay(sk.g, gcx - 2.3, gcx + 2.3, ly1 + 0.36, Z_M1, Z_M1 + 3.0, facing='+y', n_bays=4, lit=0.85)
    sk.g.merge(rbox(gw - 2 * pil - 0.2, 0.10, 0.9, 0.01, 'PAINTMETAL', LEROY_GREEN, (gcx, ly1 + 0.34, Z_M1 + 3.55)))
    for lx_p in (gcx - 1.6, gcx, gcx + 1.6):
        sk.g.merge(revolve([(0.14, 0), (0.14, 0.02), (0.001, 0.02)], 'LAMP', LAMP_WARM, 10), T(lx_p, (gyf + ly1) * 0.5, z_op - 0.29))
    sk.lights.append(light((gcx, (gyf + ly1) * 0.5, z_op - 0.6), 150.0, hexc('#fff0cf')[:3], 0.45))
    col_box(sk, 'hull_stone_pdr_leroy_doors', (gcx, ly1 + 0.25, (Z_M1 + z_op) * 0.5), (gw, 0.5, z_op - Z_M1))
    col_box(sk, 'hull_stone_pdr_leroy_gable', (gcx, (gyf + gyb) * 0.5, (z_op + z_ap) * 0.5), (gw, gyf - gyb, z_ap - z_op))
    # painted front: band + triangle, cut in vertical strips so the R = 90 m bend stays smooth
    u0, v0, u1, v1 = rects['leroy_gable']
    vb = v0 + SP.GABLE_BAND * (v1 - v0)
    yfr = gyf + 0.02
    nst = 8
    q = Geo()
    for i in range(nst):
        xa_ = gxb - i * gw / nst; xb_ = gxb - (i + 1) * gw / nst          # viewer from +y: left = +x
        ua_ = u0 + i / nst * (u1 - u0); ub_ = u0 + (i + 1) / nst * (u1 - u0)
        SP.sign_quad(q, [xa_, yfr, z_op], [xb_, yfr, z_op], [xb_, yfr, z_bd], [xa_, yfr, z_bd], [ua_, v0, ub_, vb])
        ht = lambda x: z_bd + (z_ap - z_bd) * (1.0 - abs(x - gcx) / (gw * 0.5))
        vt = lambda x: vb + (v1 - vb) * (1.0 - abs(x - gcx) / (gw * 0.5))
        V = np.array([[xa_, yfr, z_bd], [xb_, yfr, z_bd], [xb_, yfr, ht(xb_)], [xa_, yfr, ht(xa_)]], float)
        UV = np.array([[[ua_, vb], [ub_, vb], [ub_, vt(xb_)], [ua_, vt(xa_)]]], float)
        q.add(V, np.array([[0, 1, 2, 3]], int), 'SIGN_PORTA_DI_ROMA', np.tile(np.array([1.0, 1.0, 1.0, 0.0]), (4, 1)), UV)
    sk.g.merge(q)
    # roof prism behind the gable: grey-green sloped panels, white back gable
    ov = 0.18
    for sgn in (-1, 1):
        xe = gcx + sgn * (gw * 0.5 + ov)
        ze = z_bd - ov * (z_ap - z_bd) / (gw * 0.5)
        Vr = np.array([[xe, gyf + 0.06, ze], [xe, gyb, ze], [gcx, gyb, z_ap + 0.04], [gcx, gyf + 0.06, z_ap + 0.04]], float)
        Fr = np.array([[0, 1, 2, 3]] if sgn > 0 else [[3, 2, 1, 0]], int)
        sk.g.add(Vr, Fr, 'METAL', np.tile(hexc('#a9b8b0', 0.10), (4, 1)))
        Vr2 = Vr + np.array([0, 0, -0.10])
        sk.g.add(Vr2, Fr[:, ::-1], 'PAINTMETAL', np.tile(WHITE_CLEAN, (4, 1)))
    sk.g.add(np.array([[gxa, gyb, z_bd], [gxb, gyb, z_bd], [gcx, gyb, z_ap], [gcx, gyb, z_ap]], float), np.array([[1, 0, 3, 2]], int), 'WHITEWASH', np.tile(WHITE_CLEAN, (4, 1)))
    sk.g.merge(rbox(gw, gyf - gyb, 0.10, 0.01, 'WHITEWASH', WHITE_CLEAN, (gcx, (gyf + gyb) * 0.5, z_bd - 0.02), sub=(4, 3, 1)))

    # Giant 3D Freestanding Rooftop Letters 'LEROY MERLIN' mounted on steel roof truss facing North (+y) into Piazzale Decathlon!
    ltr_g = Geo()
    word = 'LEROY MERLIN'
    x_cur = -4.3
    for ch in word:
        if ch == ' ':
            x_cur += 0.50
            continue
        _rooftop_letter(ltr_g, ch, x_cur, 0.0, 0.80, h=1.25, depth=0.20, tint=LEROY_TEAL)
        x_cur += 0.84
    ltr_g.merge(rbox(9.4, 0.08, 0.08, 0.008, 'METAL', STEEL_GALV, (0.0, 0.14, 0.22), sub=(6, 1, 1)))
    ltr_g.merge(rbox(9.4, 0.08, 0.08, 0.008, 'METAL', STEEL_GALV, (0.0, 0.14, 1.20), sub=(6, 1, 1)))
    sk.g.merge(ltr_g, T(-7.2, ly1 - 0.35, lz_top + 0.16) @ Rz(math.pi))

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
        (-20.6, 14.8, Z_M1, 6.4, 2, 0.0),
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
    # (e2) Sunken garden beside the garage portal
    add_plant(sk, PT2.stone_pine(seed=840, h=6.2, density=0.66), T(-15.0, 14.2, Z_M1 - 0.80))
    add_plant(sk, PT2.olive_tree(seed=841, h=3.4, density=0.66), T(-16.4, 17.2, Z_M1 - 0.80))
    add_plant(sk, PT2.olive_tree(seed=842, h=3.0, density=0.64), T(-14.0, 12.4, Z_M1 - 0.80))
    for k_b, (bx_b, by_b) in enumerate(((-16.9, 12.2), (-13.7, 17.8), (-16.8, 15.0), (-13.6, 15.6))):
        add_plant(sk, PSH.boxwood(seed=845 + k_b, r=0.55, shape='ball', density=0.70), T(bx_b, by_b, Z_M1 - 0.80))
    # (f) Welcoming Mediterranean olives & rosemary flanking the South arrival steps from La Piazza!
    add_plant(sk, PT2.olive_tree(seed=830, h=3.8, density=0.68), T(9.4, -22.2, 0.04))
    add_plant(sk, PT2.olive_tree(seed=831, h=3.6, density=0.68), T(-3.4, -25.4, 0.04))
    add_plant(sk, PLP.rosemary(seed=832, density=0.72, h=0.62), T(8.6, -18.2, 0.04))
    add_plant(sk, PLP.rosemary(seed=833, density=0.72, h=0.62), T(8.6, -24.2, 0.04))

    return sk
