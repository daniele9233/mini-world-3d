# -*- coding: utf-8 -*-
"""High-craft 3D props for Palestra Juvenia (Roma · Via Ischia di Castro, since 1970).
Built to La Piazza (piazza.glb) artisanal quality: sculpted cardio/strength equipment,
CrossFit functional rig, 'Juvenia Since 1970' bar counter, illuminated beverage fridge,
tripod turnstiles, burlap-wrapped citrus tree, Strelitzia ceramic planters, padel & soccer courts."""
import math
import numpy as np
from .core import *
from .props_util import rbox, bar, rod, revolve, torus, mulc


def sign_quad(g, v0, v1, v2, v3, r, mat='SIGN_JUVENIA'):
    """Single crisp UV-mapped quad on the Juvenia procedural 2K sign atlas."""
    u0, vv0, u1, vv1 = r
    uv = np.array([[u0, vv0], [u1, vv0], [u1, vv1], [u0, vv1]], float)
    g.add([v0, v1, v2, v3], [[0, 1, 2, 3]], mat, WHITE, [uv])


def _steel_col(): return hexc('#cdd3d8', 0.06)
def _dark_frame(): return hexc('#2a2e34', 0.14)
def _pad_brown(): return hexc('#5e3c2a', 0.12)
def _pad_black(): return hexc('#222428', 0.16)
def _silver_gym(): return hexc('#bec4ca', 0.08)


# ====================================================================
# 1. CARDIO & STRENGTH GYM EQUIPMENT (EXACT PHOTO 1 & PHOTO 6!)
# ====================================================================
def technogym_bike(rng):
    """Sculpted Technogym-style upright stationary bike facing +X (local origin on floor)."""
    g = Geo()
    slv = _silver_gym()
    blk = _dark_frame()
    pad = _pad_brown()
    # Base stabilizing feet & central runner
    g.merge(rbox(1.06, 0.24, 0.06, 0.015, 'IRON', blk, (0.0, 0.0, 0.045)))
    for fx in (-0.46, 0.46):
        g.merge(rbox(0.08, 0.56, 0.055, 0.014, 'IRON', blk, (fx, 0.0, 0.032)))
    # Sculpted curved flywheel housing shell (multi-section lofted profile)
    g.merge(rbox(0.68, 0.24, 0.42, 0.06, 'PAINTMETAL', slv, (-0.04, 0.0, 0.30)))
    # Recessed circular belt-guard flywheel disc on both flanks
    for sy in (-0.125, 0.125):
        g.merge(revolve([(0.005, -0.01), (0.14, -0.01), (0.145, 0.012), (0.005, 0.012)], 'IRON', blk, 16),
                T(-0.08, sy, 0.30) @ Rx(math.pi / 2))
        g.merge(revolve([(0.005, -0.012), (0.055, -0.012), (0.058, 0.015), (0.005, 0.015)], 'METAL', _steel_col(), 12),
                T(-0.08, sy, 0.30) @ Rx(math.pi / 2))
    # Crank arms & weighted pedals
    for sy, ang in ((-0.16, 0.5), (0.16, 0.5 + math.pi)):
        px = -0.08 + math.cos(ang) * 0.16
        pz = 0.30 + math.sin(ang) * 0.16
        g.merge(rod([[-0.08, sy, 0.30], [px, sy, pz]], 0.012, 'METAL', _steel_col(), 6))
        g.merge(rbox(0.11, 0.08, 0.028, 0.006, 'IRON', blk, (px, sy + (0.04 if sy > 0 else -0.04), pz)))
    # Sloped rear seat post + contoured ergonomic saddle
    g.merge(rod([[-0.22, 0.0, 0.44], [-0.34, 0.0, 0.88]], 0.026, 'METAL', _steel_col(), 8))
    g.merge(rbox(0.28, 0.20, 0.065, 0.026, 'WOOD', pad, (-0.34, 0.0, 0.92)))
    # Forward swept console column + curved triathlon handlebars + angled LED display console
    g.merge(bar([[0.22, 0.0, 0.36], [0.36, 0.0, 0.86], [0.40, 0.0, 1.14]], 0.10, 0.12, 'PAINTMETAL', slv, 0.02))
    g.merge(rbox(0.26, 0.38, 0.055, 0.012, 'IRON', blk, (0.0, 0.0, 0.0)), T(0.36, 0.0, 1.20) @ Ry(math.radians(-38)))
    g.merge(rbox(0.18, 0.28, 0.015, 0.004, 'LAMP', hexc('#88c8f0', 0.42), (0.0, 0.0, 0.0)), T(0.34, 0.0, 1.225) @ Ry(math.radians(-38)))
    # Curved ergonomic handlebar loop
    for sy in (-1, 1):
        hb = catmull([[0.36, sy * 0.08, 1.06], [0.30, sy * 0.24, 1.09], [0.16, sy * 0.25, 1.16], [0.22, sy * 0.14, 1.22]], 3)
        g.merge(rod(hb, 0.016, 'IRON', blk, 6))
    return g


def treadmill(rng):
    """Commercial gym treadmill facing +X (origin on floor)."""
    g = Geo()
    slv = _silver_gym()
    blk = _dark_frame()
    # Deck chassis & running belt
    g.merge(rbox(1.96, 0.84, 0.13, 0.022, 'PAINTMETAL', slv, (0.0, 0.0, 0.12)))
    g.merge(rbox(1.56, 0.62, 0.03, 0.005, 'IRON', hexc('#1e2024', 0.18), (-0.14, 0.0, 0.19)))
    # Front sculpted motor hood
    g.merge(rbox(0.46, 0.80, 0.22, 0.045, 'IRON', blk, (0.76, 0.0, 0.22)))
    # Twin forward-raked uprights + side handrails
    for sy in (-0.37, 0.37):
        g.merge(bar([[0.76, sy, 0.26], [0.64, sy, 1.26]], 0.075, 0.065, 'PAINTMETAL', slv, 0.014))
        g.merge(rod([[0.64, sy, 1.06], [0.20, sy, 0.98], [0.16, sy, 0.92]], 0.022, 'IRON', blk, 6))
    # Console bridge & bright touch display
    g.merge(rbox(0.32, 0.84, 0.12, 0.028, 'IRON', blk, (0.0, 0.0, 0.0)), T(0.60, 0.0, 1.30) @ Ry(math.radians(-30)))
    g.merge(rbox(0.22, 0.44, 0.015, 0.004, 'LAMP', hexc('#94d2f8', 0.46), (0.0, 0.0, 0.0)), T(0.56, 0.0, 1.35) @ Ry(math.radians(-30)))
    return g


def elliptical(rng):
    """Commercial elliptical cross-trainer facing +X."""
    g = Geo()
    slv = _silver_gym()
    blk = _dark_frame()
    g.merge(rbox(1.78, 0.68, 0.08, 0.016, 'IRON', blk, (0.0, 0.0, 0.05)))
    # Rear flywheel drum housing
    g.merge(rbox(0.64, 0.42, 0.56, 0.08, 'PAINTMETAL', slv, (-0.52, 0.0, 0.36)))
    # Front mast + console
    g.merge(bar([[0.66, 0.0, 0.08], [0.54, 0.0, 1.38]], 0.10, 0.11, 'PAINTMETAL', slv, 0.018))
    g.merge(rbox(0.28, 0.48, 0.08, 0.018, 'IRON', blk, (0.0, 0.0, 0.0)), T(0.50, 0.0, 1.42) @ Ry(math.radians(-34)))
    g.merge(rbox(0.18, 0.30, 0.015, 0.004, 'LAMP', hexc('#94d2f8', 0.40), (0.0, 0.0, 0.0)), T(0.47, 0.0, 1.45) @ Ry(math.radians(-34)))
    # Moving ski-arms & wide foot pedals
    for sy, off in ((-0.28, 0.12), (0.28, -0.12)):
        g.merge(rod([[0.54, sy * 0.85, 1.24], [0.46 + off, sy, 0.96], [0.34 + off, sy, 0.24], [-0.46, sy, 0.28]], 0.018, 'METAL', _steel_col(), 6))
        g.merge(rod([[0.46 + off, sy, 0.96], [0.38 + off, sy, 1.48]], 0.018, 'IRON', blk, 6))
        g.merge(rbox(0.36, 0.16, 0.038, 0.008, 'IRON', blk, (-0.06 + off * 0.5, sy, 0.28)))
    return g


def rowerg(rng):
    """Concept2-style rowing machine (exact Photo 1 middle!)."""
    g = Geo()
    slv = _silver_gym()
    blk = _dark_frame()
    # Front & rear stabilizer legs
    g.merge(rbox(0.08, 0.58, 0.05, 0.01, 'IRON', blk, (-0.98, 0.0, 0.03)))
    g.merge(rbox(0.08, 0.58, 0.05, 0.01, 'IRON', blk, (0.76, 0.0, 0.03)))
    g.merge(bar([[-0.98, 0.0, 0.04], [-0.90, 0.0, 0.34], [0.68, 0.0, 0.36]], 0.065, 0.055, 'METAL', _steel_col(), 0.01))
    # Sliding contoured rower seat
    g.merge(rbox(0.28, 0.32, 0.055, 0.016, 'IRON', blk, (-0.28, 0.0, 0.40)))
    # Angled foot-stretcher & circular slatted flywheel drum
    g.merge(rbox(0.14, 0.36, 0.28, 0.015, 'IRON', blk, (0.0, 0.0, 0.0)), T(0.46, 0.0, 0.40) @ Ry(math.radians(-32)))
    g.merge(bar([[0.64, 0.0, 0.34], [0.84, 0.0, 0.58]], 0.08, 0.08, 'IRON', blk, 0.014))
    g.merge(revolve([(0.01, -0.075), (0.24, -0.075), (0.25, -0.05), (0.25, 0.05), (0.24, 0.075), (0.01, 0.075)], 'IRON', blk, 18),
            T(0.88, 0.0, 0.56) @ Rx(math.pi / 2))
    g.merge(revolve([(0.01, -0.082), (0.12, -0.082), (0.12, 0.082), (0.01, 0.082)], 'PAINTMETAL', slv, 14),
            T(0.88, 0.0, 0.56) @ Rx(math.pi / 2))
    # Monitor arm & PM5 screen
    g.merge(rod([[0.74, 0.0, 0.58], [0.58, 0.0, 0.92]], 0.016, 'IRON', blk, 6))
    g.merge(rbox(0.05, 0.18, 0.14, 0.008, 'IRON', blk, (0.56, 0.0, 0.94)))
    return g


def weight_machine(rng):
    """Commercial selectorized strength station with chrome weight stack & stitched brown leather upholstery."""
    g = Geo()
    slv = _silver_gym()
    blk = _dark_frame()
    pad = _pad_brown()
    # Heavy welded base frame
    g.merge(rbox(1.38, 0.92, 0.065, 0.014, 'PAINTMETAL', slv, (0.0, 0.0, 0.04)))
    # Vertical weight-stack tower (front +X)
    for sy in (-0.28, 0.28):
        g.merge(rbox(0.075, 0.075, 1.72, 0.012, 'PAINTMETAL', slv, (0.50, sy, 0.90)))
    g.merge(rbox(0.24, 0.68, 0.08, 0.014, 'PAINTMETAL', slv, (0.50, 0.0, 1.78)))
    # 12 Stacked cast-iron weight plates + twin chrome guide rods + yellow selector pin!
    for k in range(12):
        g.merge(rbox(0.14, 0.42, 0.046, 0.006, 'IRON', blk, (0.50, 0.0, 0.20 + k * 0.054)))
    for sy in (-0.14, 0.14):
        g.merge(rod([[0.50, sy, 0.12], [0.50, sy, 1.74]], 0.010, 'METAL', _steel_col(), 6))
    g.merge(rbox(0.08, 0.03, 0.03, 0.006, 'PAINTMETAL', hexc('#e8b824', 0.06), (0.41, 0.0, 0.52)))
    # Seat & angled backrest pads (warm dark-brown stitched leather matching Photo 1 left!)
    g.merge(rbox(0.08, 0.08, 0.42, 0.012, 'PAINTMETAL', slv, (-0.24, 0.0, 0.26)))
    g.merge(rbox(0.42, 0.38, 0.085, 0.022, 'WOOD', pad, (-0.24, 0.0, 0.49)))
    g.merge(bar([[-0.48, 0.0, 0.06], [-0.52, 0.0, 1.18]], 0.08, 0.08, 'PAINTMETAL', slv, 0.012))
    g.merge(rbox(0.09, 0.34, 0.66, 0.022, 'WOOD', pad, (-0.44, 0.0, 0.88)))
    # Overhead articulated lever arms + ergonomic black handles
    g.merge(bar([[0.50, 0.0, 1.74], [-0.26, 0.0, 1.56]], 0.07, 0.07, 'PAINTMETAL', slv, 0.012))
    for sy in (-0.34, 0.34):
        g.merge(rod([[-0.22, sy * 0.6, 1.54], [-0.14, sy, 1.06], [-0.02, sy, 1.02]], 0.020, 'METAL', _steel_col(), 6))
        g.merge(rod([[-0.04, sy, 1.02], [0.06, sy, 1.02]], 0.026, 'IRON', blk, 8))
    return g


def bench_and_dumbbells(rng):
    """Adjustable incline leather weight bench + loaded 2-tier hex dumbbell rack."""
    g = Geo()
    blk = _dark_frame()
    slv = _silver_gym()
    pad = _pad_brown()
    # Adjustable bench at y = 0
    g.merge(rbox(1.18, 0.48, 0.055, 0.01, 'PAINTMETAL', slv, (0.0, 0.0, 0.035)))
    for bx in (-0.44, 0.42):
        g.merge(rbox(0.07, 0.07, 0.38, 0.01, 'PAINTMETAL', slv, (bx, 0.0, 0.23)))
    g.merge(rbox(0.38, 0.30, 0.07, 0.02, 'WOOD', pad, (0.34, 0.0, 0.45)))
    g.merge(rbox(0.76, 0.30, 0.07, 0.02, 'WOOD', pad, (0.0, 0.0, 0.0)), T(-0.22, 0.0, 0.62) @ Ry(math.radians(-26)))
    # 2-tier steel dumbbell rack at y = -1.15
    ry = -1.15
    for sx in (-1.05, 0.0, 1.05):
        g.merge(rbox(0.07, 0.48, 0.78, 0.01, 'IRON', blk, (sx, ry, 0.40)))
    for sz in (0.34, 0.70):
        g.merge(rbox(2.24, 0.26, 0.04, 0.008, 'PAINTMETAL', slv, (0.0, ry, sz)))
        # 8 Graduated hex dumbbells per shelf
        for k, dx in enumerate(np.linspace(-0.92, 0.92, 8)):
            r_wt = 0.048 + k * 0.0045 + (0.012 if sz < 0.5 else 0.0)
            g.merge(rod([[dx, ry - 0.08, sz + r_wt + 0.02], [dx, ry + 0.08, sz + r_wt + 0.02]], 0.016, 'METAL', _steel_col(), 6))
            for dy in (-0.09, 0.09):
                g.merge(revolve([(0.005, -0.028), (r_wt, -0.028), (r_wt, 0.028), (0.005, 0.028)], 'IRON', blk, 6),
                        T(dx, ry + dy, sz + r_wt + 0.02) @ Rx(math.pi / 2))
    return g


def functional_rig(rng):
    """Hero black steel CrossFit / Calisthenics Rig (exact Photo 6!):
    3x2 bays (3.6 m x 1.8 m x 2.65 m), pull-up monkey bars, dip station, gymnastic rings, Olympic bar + bumper plates, kettlebells & plyo box."""
    g = Geo()
    rig = hexc('#1e2126', 0.14)
    chr_ = _steel_col()
    xs = (-1.80, 0.0, 1.80)
    ys = (-0.90, 0.90)
    H = 2.68
    # 6 Heavy perforated steel columns + bolted floor baseplates
    for px in xs:
        for py in ys:
            g.merge(rbox(0.22, 0.22, 0.022, 0.005, 'IRON', rig, (px, py, 0.012)))
            g.merge(rbox(0.085, 0.085, H, 0.008, 'IRON', rig, (px, py, H * 0.5 + 0.01)))
    # Top rectangular perimeter girders + monkey-bar ladder rungs
    for py in ys:
        g.merge(rbox(3.68, 0.075, 0.09, 0.008, 'IRON', rig, (0.0, py, H - 0.05)))
    for px in xs:
        g.merge(rbox(0.075, 1.88, 0.09, 0.008, 'IRON', rig, (px, 0.0, H - 0.05)))
        g.merge(rod([[px, -0.88, 2.28], [px, 0.88, 2.28]], 0.018, 'IRON', rig, 8))
    for rx in np.linspace(-1.55, 1.55, 10):
        g.merge(rod([[rx, -0.86, H - 0.05], [rx, 0.86, H - 0.05]], 0.017, 'IRON', rig, 8))
    # Projecting Dip-Bar Station on front-right column (exact Photo 6 action pose!)
    for sy in (-0.24, 0.24):
        g.merge(rod([[1.80, 0.90, 1.38], [1.80 + 0.56, 0.90 + sy, 1.38]], 0.022, 'IRON', rig, 8))
    # Hanging wooden gymnastic rings on crimson straps
    for sy in (-0.30, 0.30):
        g.merge(rbox(0.016, 0.036, 1.18, 0.003, 'FABRIC', hexc('#b82834', 0.06), (-0.85, sy, 2.02)))
        g.merge(torus(0.11, 0.016, 'WOOD', hexc('#b88e5a', 0.14), 0.0, 16, 6), T(-0.85, sy, 1.34) @ Rx(math.pi / 2))
    # Olympic barbell resting on J-cups loaded with black rubber bumper plates
    g.merge(rod([[-1.12, -0.98, 1.32], [1.12, -0.98, 1.32]], 0.016, 'METAL', chr_, 8))
    for bx in (-0.88, -0.80, 0.80, 0.88):
        g.merge(revolve([(0.025, -0.028), (0.225, -0.028), (0.225, 0.028), (0.025, 0.028)], 'IRON', hexc('#202226', 0.18), 18),
                T(bx, -0.98, 1.32) @ Ry(math.pi / 2))
    # Side vertical bumper-plate stack + 3 cast-iron kettlebells + blue/black plyo box
    for k in range(5):
        g.merge(revolve([(0.025, 0.0), (0.225 - k * 0.012, 0.0), (0.225 - k * 0.012, 0.052), (0.025, 0.052)], 'IRON', rig, 18),
                T(-2.22, -0.42, 0.01 + k * 0.054))
    for k, (kx, ky, kr) in enumerate(((-2.25, 0.25, 0.095), (-2.10, 0.50, 0.085), (-2.38, 0.48, 0.075))):
        g.merge(sphere(kr, 'IRON', rig, 1, (1, 1, 0.92), (kx, ky, kr)))
        g.merge(torus(kr * 0.65, 0.016, 'IRON', rig, 0.0, 12, 6), T(kx, ky, kr * 1.95) @ Rx(math.pi / 2))
    g.merge(rbox(0.56, 0.48, 0.42, 0.016, 'WOOD', hexc('#304c78', 0.12), (2.28, -0.45, 0.22)))
    g.merge(rbox(0.54, 0.46, 0.03, 0.008, 'IRON', rig, (2.28, -0.45, 0.435)))
    return g


# ====================================================================
# 2. ICONIC INDOOR GREENERY (PHOTO 1 STRELITZIA & PHOTO 9 BURLAP TREE!)
# ====================================================================
def strelitzia_planter(rng, scale=1.0):
    """Round matte-white ceramic planter with broad tropical Strelitzia leaves (exact Photo 1 foreground!)."""
    g = Geo()
    # Sculpted curved matte-white bowl pot
    pot_p = [(0.005, 0.0), (0.18, 0.0), (0.28, 0.14), (0.31, 0.28), (0.26, 0.40), (0.21, 0.44), (0.19, 0.41), (0.22, 0.36)]
    g.merge(revolve([(r * scale, z * scale) for r, z in pot_p], 'CERAMIC', hexc('#ebe6dc', 0.06), 20))
    g.merge(revolve([(0.005, 0.38 * scale), (0.21 * scale, 0.38 * scale), (0.21 * scale, 0.39 * scale)], 'SOIL', hexc('#3e2c1e', 0.25), 14))
    # 7 Tall arching stems with broad paddle-shaped tropical green leaves
    leaf_cols = [hexc('#3d6a2e', 0.14), hexc('#4a7a36', 0.14), hexc('#345e28', 0.14)]
    for k in range(7):
        ang = k * (TAU / 7.0) + float(rng.uniform(-0.18, 0.18))
        h_s = float(rng.uniform(0.85, 1.38)) * scale
        out_r = float(rng.uniform(0.32, 0.58)) * scale
        ca, sa = math.cos(ang), math.sin(ang)
        stem = catmull([[0.0, 0.0, 0.38 * scale],
                        [ca * out_r * 0.35, sa * out_r * 0.35, (0.38 + h_s * 0.55) * scale],
                        [ca * out_r * 0.85, sa * out_r * 0.85, (0.38 + h_s * 0.92) * scale]], 3)
        g.merge(rod(stem, 0.012 * scale, 'LEAF', hexc('#446e30', 0.12), 6))
        # Broad banana/strelitzia paddle blade at tip
        u_l = np.linspace(0, 1, 7)
        v_l = np.linspace(-1, 1, 5)
        Ul, Vl = np.meshgrid(u_l, v_l, indexing='ij')
        bl_len = 0.48 * scale
        bl_w = 0.155 * scale * np.sin(np.clip(Ul, 0.02, 0.98) * math.pi) ** 0.72
        Lx = Ul * bl_len
        Ly = Vl * bl_w
        Lz = -0.09 * scale * (Ul ** 1.7) + 0.025 * scale * (1 - Vl ** 2)
        Pl = np.stack([Lx, Ly, Lz], -1)
        tip = stem[-1]
        M_l = T(*tip) @ Rz(ang) @ Ry(math.radians(24 + (k % 3) * 10))
        g.merge(grid(Pl, 'LEAF', leaf_cols[k % len(leaf_cols)], 'arc'), M_l)
    return g


def burlap_citrus_tree(rng):
    """Iconic potted citrus/ficus tree wrapped in a folded rustic jute/burlap sack (exact Photo 9!).
    Returns (sack_and_trunk_geo, crown_center_local_z) so caller can scatter real instanced ficus leaves!"""
    g = Geo()
    # Sculpted crumpled jute/burlap sack base (revolved with organic cloth fold displacement!)
    sack_p = [(0.005, 0.0), (0.27, 0.0), (0.30, 0.09), (0.23, 0.25), (0.24, 0.39), (0.29, 0.47), (0.24, 0.52), (0.18, 0.45), (0.16, 0.38)]
    g.merge(revolve(sack_p, 'FABRIC', hexc('#cfa978', 0.16), n=24,
                    disp=lambda A, R, Z: (R * (1.0 + 0.095 * np.sin(A * 7 + Z * 8.0) * (Z > 0.05)), Z + 0.022 * np.cos(A * 5) * (Z > 0.36))))
    g.merge(revolve([(0.005, 0.38), (0.17, 0.38), (0.17, 0.40)], 'SOIL', hexc('#3c2b1e', 0.22), 12))
    # Slender natural woody trunk + 5 branching twigs supporting real instanced glossy leaves!
    trunk = catmull([[0.0, 0.0, 0.38], [0.012, -0.01, 0.80], [0.0, 0.01, 1.24]], 3)
    g.merge(rod(trunk, 0.024, 'BARK', hexc('#684a30', 0.18), 8))
    for k in range(6):
        a = k * (TAU / 6.0) + 0.2
        r_b = 0.26 + (k % 2) * 0.08
        z_t = 1.56 + (k % 3) * 0.14
        g.merge(rod([[0.0, 0.0, 1.12 + (k % 2) * 0.10], [math.cos(a) * r_b, math.sin(a) * r_b, z_t]], 0.011, 'BARK', hexc('#584028', 0.18), 5))
    return g


# ====================================================================
# 3. ENTRANCE TURNSTILES, RECEPTION, 'JUVENIA SINCE 1970' BAR & FRIDGE
# ====================================================================
def tripod_turnstile():
    """Brushed stainless-steel tripod turnstile (tornello) with glass card reader & green LED arrow."""
    g = Geo()
    st = _steel_col()
    dk = _dark_frame()
    # Sleek rounded stainless cabinet
    g.merge(rbox(0.86, 0.28, 0.94, 0.036, 'METAL', st, (0.0, 0.0, 0.47)))
    g.merge(rbox(0.88, 0.30, 0.05, 0.015, 'IRON', dk, (0.0, 0.0, 0.025)))
    # Sloped dark-glass RFID card reader pad + glowing green pass indicator
    g.merge(rbox(0.24, 0.22, 0.022, 0.006, 'IRON', dk, (0.28, 0.0, 0.955)))
    g.merge(rbox(0.07, 0.07, 0.018, 0.004, 'LAMP', hexc('#44e888', 1.15), (0.34, 0.0, 0.968)))
    # Rotating hub + 3 polished chrome tripod barrier arms extending along -Y
    g.merge(revolve([(0.005, -0.05), (0.075, -0.05), (0.075, 0.05), (0.005, 0.05)], 'METAL', st, 14),
            T(0.0, -0.15, 0.82) @ Rx(math.pi / 2))
    g.merge(rod([[0.0, -0.16, 0.82], [0.0, -0.66, 0.82]], 0.018, 'METAL', st, 8))
    g.merge(rod([[0.0, -0.16, 0.82], [-0.22, -0.34, 0.42]], 0.018, 'METAL', st, 8))
    g.merge(rod([[0.0, -0.16, 0.82], [0.22, -0.34, 0.42]], 0.018, 'METAL', st, 8))
    return g


def reception_desk(rng, rects):
    """Modern Juvenia reception counter facing -Y (w = 3.2 m, d = 0.88 m)."""
    g = Geo()
    oak = hexc('#b89264', 0.14)
    wht = hexc('#f2f0ea', 0.06)
    teal = hexc('#1c747a', 0.10)
    dk = _dark_frame()
    # Clean main counter carcass + recessed teal LED accent strip + oak top overhang
    g.merge(rbox(3.10, 0.72, 1.06, 0.018, 'PLASTER', wht, (0.0, 0.0, 0.53), sub=(4, 1, 2)))
    g.merge(rbox(3.16, 0.78, 0.06, 0.012, 'WOOD', oak, (0.0, 0.0, 1.08)))
    g.merge(rbox(3.12, 0.04, 0.12, 0.006, 'PAINTMETAL', teal, (0.0, -0.365, 0.96)))
    g.merge(rbox(3.14, 0.76, 0.12, 0.008, 'WOOD', oak, (0.0, 0.0, 0.06)))
    # Crisp 'RECEPTION' plaque mounted on front center
    sign_quad(g, [-0.62, -0.372, 0.36], [0.62, -0.372, 0.36], [0.62, -0.372, 0.76], [-0.62, -0.372, 0.76], rects['reception_sign'])
    # Dual computer monitors + card scanner + brochure holder on desk
    for mx in (-0.72, 0.68):
        g.merge(rbox(0.46, 0.035, 0.30, 0.008, 'IRON', dk, (mx, 0.04, 1.34)))
        g.merge(rbox(0.05, 0.05, 0.16, 0.006, 'IRON', dk, (mx, 0.06, 1.16)))
        g.merge(rbox(0.16, 0.14, 0.018, 0.004, 'IRON', dk, (mx, 0.06, 1.115)))
    g.merge(rbox(0.14, 0.16, 0.04, 0.006, 'IRON', dk, (0.0, -0.18, 1.13)))
    g.merge(rbox(0.10, 0.10, 0.01, 0.002, 'LAMP', hexc('#68d8f8', 0.85), (0.0, -0.18, 1.155)))
    return g


def juvenia_bar_station(rng, rects, length=5.2):
    """Hero 'Juvenia Since 1970' Bar Counter facing +X (exact Photo 9!):
    Pale sky-blue vertical subway tiles, oak plinth, bold blue 'Juvenia Since 1970' wave logo,
    warm backlit wood soffit with 3 hanging dark-gray conical lamps, espresso machine, tiered pastry stand, pineapple & back shelves."""
    g = Geo()
    oak = hexc('#c49e6c', 0.12)
    tile_bg = hexc('#cedee8', 0.06)
    dk = _dark_frame()
    st = _steel_col()
    # Main bar counter body (x = 0 front facing +X, depth back along -X to -0.82)
    g.merge(rbox(0.76, length, 1.04, 0.016, 'CERAMIC', tile_bg, (-0.38, 0.0, 0.52), sub=(1, 6, 2)))
    # Warm oak kick-plinth + marble/white quartz countertop overhang
    g.merge(rbox(0.80, length + 0.04, 0.16, 0.008, 'WOOD', oak, (-0.38, 0.0, 0.08), sub=(1, 6, 1)))
    g.merge(rbox(0.88, length + 0.10, 0.06, 0.012, 'STONE', hexc('#f2efe8', 0.06), (-0.36, 0.0, 1.07), sub=(1, 6, 1)))
    # Crisp 1:1 'Juvenia Since 1970' tiled front graphic panel spanning center 3.6 m of front face!
    hw = min(1.85, length * 0.44)
    sign_quad(g, [0.008, -hw, 0.02], [0.008, hw, 0.02], [0.008, hw, 1.02], [0.008, -hw, 1.02], rects['bar_juvenia_front'])

    # Countertop props (exact Photo 9!): 3-tier pastry stand, pineapple, glass cloche, coffee machine & cups!
    # 1) 3-tier silver pastry/fruit stand (center)
    g.merge(rod([[-0.22, 0.08, 1.10], [-0.22, 0.08, 1.62]], 0.010, 'METAL', st, 8))
    for tz, tr in ((1.22, 0.16), (1.38, 0.13), (1.54, 0.10)):
        g.merge(revolve([(0.005, -0.008), (tr, -0.008), (tr + 0.01, 0.012), (0.005, 0.006)], 'METAL', st, 16), T(-0.22, 0.08, tz))
        for k in range(5):
            a = k * TAU / 5
            g.merge(sphere(0.026, 'FOOD', hexc('#d8944a', 0.14), 1, (1.2, 0.9, 0.7), (-0.22 + math.cos(a) * tr * 0.55, 0.08 + math.sin(a) * tr * 0.55, tz + 0.022)))
    # 2) Decorative pineapple right beside the pastry stand (Photo 9 detail!)
    g.merge(sphere(0.075, 'FOOD', hexc('#c48a2e', 0.18), 1, (0.85, 0.85, 1.35), (-0.24, 0.46, 1.20)))
    for k in range(6):
        a = k * TAU / 6
        g.merge(rod([[-0.24, 0.46, 1.29], [-0.24 + math.cos(a) * 0.06, 0.46 + math.sin(a) * 0.06, 1.42]], 0.009, 'LEAF', hexc('#3c722c', 0.14), 5))
    # 3) Glass pastry cloche dome on right end + small green counter plant
    g.merge(revolve([(0.005, 0.0), (0.16, 0.0), (0.17, 0.015), (0.005, 0.015)], 'CERAMIC', hexc('#f4f0e8', 0.06), 16), T(-0.25, 1.35, 1.10))
    g.merge(sphere(0.145, 'GLASS', hexc('#eaf4f8', 0.12), 1, (1, 1, 0.82), (-0.25, 1.35, 1.12)))
    # 4) Professional stainless espresso machine on left side of counter
    g.merge(rbox(0.46, 0.72, 0.42, 0.022, 'METAL', st, (-0.36, -1.25, 1.31)))
    g.merge(rbox(0.48, 0.74, 0.05, 0.010, 'IRON', dk, (-0.36, -1.25, 1.125)))
    for cy_c in (-1.45, -1.32, -1.18, -1.06):
        g.merge(revolve([(0.004, 0.0), (0.032, 0.0), (0.038, 0.065), (0.032, 0.065)], 'CERAMIC', hexc('#f4f2ec', 0.06), 10), T(-0.34, cy_c, 1.52))

    # Back-bar counter & stocked shelves (-1.75 m behind front!)
    bx = -1.95
    g.merge(rbox(0.62, length, 0.94, 0.014, 'WOOD', oak, (bx, 0.0, 0.47), sub=(1, 6, 1)))
    g.merge(rbox(0.66, length, 0.05, 0.010, 'STONE', hexc('#efeae0', 0.06), (bx, 0.0, 0.965)))
    for sz in (1.42, 1.82):
        g.merge(rbox(0.28, length - 0.3, 0.04, 0.006, 'WOOD', oak, (bx - 0.16, 0.0, sz)))
        for k, sy in enumerate(np.linspace(-length * 0.42, length * 0.42, 14)):
            bc = ('#285226', '#722828', '#c88430', '#ece8dc', '#2c4c78')[k % 5]
            bh = 0.22 + (k % 3) * 0.04
            g.merge(revolve([(0.003, 0.0), (0.036, 0.0), (0.038, bh * 0.62), (0.015, bh * 0.78), (0.016, bh), (0.003, bh)],
                            'CERAMIC', hexc(bc, 0.10), 10), T(bx - 0.14, sy, sz + 0.022))

    # Signature Photo 9 Overhead Warm Golden-Wood Soffit + Brushed-Steel Upper Fascia + 3 Dark-Gray Conical Pendants!
    g.merge(rbox(1.75, length + 0.2, 0.10, 0.010, 'WOOD', hexc('#dda448', 0.08), (-0.98, 0.0, 2.74), sub=(2, 6, 1)))
    g.merge(rbox(0.14, length + 0.2, 0.56, 0.010, 'METAL', hexc('#8e969e', 0.10), (-0.08, 0.0, 3.06), sub=(1, 6, 1)))
    # Recessed warm glow strip illuminating the wooden soffit
    g.merge(rbox(0.12, length - 0.4, 0.03, 0.004, 'LAMP', hexc('#ffd684', 1.35), (-0.30, 0.0, 2.68)))
    for py in (-1.55, 0.0, 1.55):
        g.merge(rod([[-0.22, py, 2.74], [-0.22, py, 2.26]], 0.007, 'IRON', dk, 6))
        g.merge(revolve([(0.022, 0.16), (0.045, 0.12), (0.145, 0.0), (0.135, 0.0), (0.038, 0.11)], 'PAINTMETAL', hexc('#464c52', 0.12), 16), T(-0.22, py, 2.12))
        g.merge(sphere(0.045, 'LAMP', hexc('#ffe4a8', 1.50), 1, (1, 1, 1), (-0.22, py, 2.16)))
    return g


def beverage_fridge(rects):
    """Tall commercial glass-front chilled beverage fridge facing -Y (w = 0.96, d = 0.68, h = 2.02)."""
    g = Geo()
    dk = _dark_frame()
    st = _steel_col()
    g.merge(rbox(0.96, 0.68, 2.02, 0.022, 'PAINTMETAL', dk, (0.0, 0.0, 1.01), sub=(2, 1, 3)))
    # Crisp stocked chilled-drinks display right behind the front glass
    sign_quad(g, [-0.41, -0.346, 0.18], [0.41, -0.346, 0.18], [0.41, -0.346, 1.94], [-0.41, -0.346, 1.94], rects['fridge_drinks'])
    # Thin brushed aluminum door frame + vertical pull handle + cool top glow
    g.merge(rbox(0.035, 0.03, 1.80, 0.006, 'METAL', st, (-0.43, -0.352, 1.06)))
    g.merge(rbox(0.035, 0.03, 1.80, 0.006, 'METAL', st, (0.43, -0.352, 1.06)))
    g.merge(rod([[0.38, -0.38, 0.86], [0.38, -0.38, 1.38]], 0.012, 'METAL', st, 8))
    return g


def cafe_table_set(rng, chairs=2):
    """Modern gym-bar bistro table (warm oak top + matte black pedestal + drinks) & sculpted chairs."""
    g = Geo()
    oak = hexc('#c49866', 0.14)
    dk = _dark_frame()
    # Table pedestal & round oak top
    g.merge(revolve([(0.005, 0.0), (0.24, 0.0), (0.23, 0.028), (0.04, 0.04), (0.036, 0.72), (0.14, 0.73), (0.005, 0.73)], 'IRON', dk, 16))
    g.merge(revolve([(0.005, 0.73), (0.42, 0.73), (0.425, 0.768), (0.005, 0.768)], 'WOOD', oak, 22))
    # Water bottle & espresso cup on table
    g.merge(revolve([(0.003, 0.0), (0.032, 0.0), (0.032, 0.14), (0.014, 0.19), (0.015, 0.22), (0.003, 0.22)], 'GLASS', hexc('#a6d8f2', 0.16), 10), T(0.12, 0.08, 0.77))
    g.merge(revolve([(0.004, 0.0), (0.028, 0.0), (0.034, 0.055), (0.028, 0.055)], 'CERAMIC', hexc('#f6f2ea', 0.06), 10), T(-0.14, -0.06, 0.77))
    # Modern café chairs arranged around table
    for k in range(chairs):
        a = k * (TAU / max(chairs, 2)) + float(rng.uniform(-0.18, 0.18))
        M_c = T(math.cos(a) * 0.62, math.sin(a) * 0.62, 0.0) @ Rz(a + math.pi)
        cg = Geo()
        for lx in (-0.17, 0.17):
            for ly in (-0.17, 0.17):
                cg.merge(rod([[lx * 1.15, ly * 1.15, 0.0], [lx, ly, 0.45]], 0.014, 'IRON', dk, 6))
        cg.merge(rbox(0.40, 0.40, 0.038, 0.012, 'WOOD', oak, (0.0, 0.0, 0.46)))
        for ly in (-0.16, 0.16):
            cg.merge(rod([[-0.18, ly, 0.46], [-0.21, ly, 0.82]], 0.014, 'IRON', dk, 6))
        cg.merge(rbox(0.036, 0.40, 0.22, 0.012, 'WOOD', oak, (-0.20, 0.0, 0.75)))
        g.merge(cg, M_c)
    return g


def ceiling_fan():
    """White commercial 4-blade ceiling fan mounted under glulam roof beams (exact Photo 1!)."""
    g = Geo()
    wht = hexc('#eeece6', 0.08)
    g.merge(rod([[0.0, 0.0, 0.0], [0.0, 0.0, -0.46]], 0.018, 'PAINTMETAL', wht, 8))
    g.merge(revolve([(0.005, -0.05), (0.14, -0.05), (0.14, 0.04), (0.005, 0.04)], 'PAINTMETAL', wht, 14), T(0, 0, -0.48))
    for k in range(4):
        a = k * math.pi / 2 + 0.35
        g.merge(rbox(0.68, 0.13, 0.014, 0.004, 'PAINTMETAL', wht, (0.42, 0.0, -0.48)), Rz(a))
    return g


# ====================================================================
# 4. OUTDOOR SPORTS COURTS: PADEL COURTS & SYNTHETIC SOCCER FIELDS
# ====================================================================
def padel_court(rng, w=9.2, d=4.8, surface='blue'):
    """Complete 3D panoramic padel court (blue or green turf, crisp white lines, center net,
    panoramic glass walls with dark-steel framing, black mesh upper cages & 4 floodlights)."""
    g = Geo()
    turf = hexc('#225ba8', 0.14) if surface == 'blue' else hexc('#2c7c48', 0.14)
    line_w = hexc('#f2f4f6', 0.04)
    st = hexc('#1e262e', 0.14)
    # Playing turf slab + crisp white court markings
    g.merge(rbox(w, d, 0.06, 0.006, 'FABRIC', turf, (0.0, 0.0, 0.02), sub=(4, 2, 1)))
    hw, hd = w * 0.5, d * 0.5
    for sy in (-hd + 0.16, hd - 0.16):
        g.merge(rbox(w - 0.32, 0.06, 0.012, 0.002, 'WHITEWASH', line_w, (0.0, sy, 0.054), sub=(4, 1, 1)))
    for sx in (-hw + 0.16, -hw * 0.62, hw * 0.62, hw - 0.16):
        g.merge(rbox(0.06, d - 0.32, 0.012, 0.002, 'WHITEWASH', line_w, (sx, 0.0, 0.054)))
    g.merge(rbox(hw * 1.24, 0.06, 0.012, 0.002, 'WHITEWASH', line_w, (0.0, 0.0, 0.054)))
    # Center net + metal net posts
    for sy in (-hd, hd):
        g.merge(rod([[0.0, sy, 0.04], [0.0, sy, 0.94]], 0.032, 'IRON', st, 8))
    g.merge(rbox(0.025, d, 0.06, 0.004, 'WHITEWASH', line_w, (0.0, 0.0, 0.90)))
    g.merge(rbox(0.016, d - 0.08, 0.80, 0.002, 'GLASS', hexc('#262c32', 0.18), (0.0, 0.0, 0.48)))
    # Perimeter steel frame posts + panoramic glass end walls (z = 0..3.0 m) + upper mesh rim (z = 3.0..4.0 m)
    for sx in (-hw, hw):
        for py in np.linspace(-hd, hd, 4):
            g.merge(rbox(0.07, 0.07, 3.85, 0.008, 'IRON', st, (sx, py, 1.94)))
        g.merge(rbox(0.07, d + 0.07, 0.07, 0.008, 'IRON', st, (sx, 0.0, 3.85)))
        g.merge(rbox(0.07, d + 0.07, 0.07, 0.008, 'IRON', st, (sx, 0.0, 2.85)))
        g.merge(rbox(0.022, d - 0.10, 2.75, 0.002, 'GLASS', hexc('#cbe4f2', 0.16), (sx, 0.0, 1.44)))
    for sy in (-hd, hd):
        for px in np.linspace(-hw, hw, 6):
            g.merge(rbox(0.07, 0.07, 3.00, 0.008, 'IRON', st, (px, sy, 1.52)))
        g.merge(rbox(w + 0.07, 0.07, 0.07, 0.008, 'IRON', st, (0.0, sy, 3.00)))
        for sx_g in (-hw + 1.1, hw - 1.1):
            g.merge(rbox(2.10, 0.022, 2.88, 0.002, 'GLASS', hexc('#cbe4f2', 0.16), (sx_g, sy, 1.48)))
    # 4 Overhead curved floodlight masts with bright LED heads
    for sx in (-hw * 0.52, hw * 0.52):
        for sy in (-hd, hd):
            g.merge(rod([[sx, sy, 3.00], [sx, sy, 4.95], [sx, sy * 0.86, 5.25]], 0.042, 'IRON', st, 8))
            g.merge(rbox(0.36, 0.18, 0.08, 0.008, 'IRON', st, (sx, sy * 0.84, 5.26)))
            g.merge(rbox(0.30, 0.14, 0.03, 0.004, 'LAMP', hexc('#eef6ff', 1.45), (sx, sy * 0.84, 5.21)))
    return g


def soccer_field(rng, w=12.6, d=6.8):
    """Synthetic-turf calcetto field with crisp white pitch markings, 2 3D white goals, green perimeter fencing & floodlights."""
    g = Geo()
    turf = hexc('#2c823e', 0.16)
    turf_alt = hexc('#267436', 0.16)
    wht = hexc('#f4f6f4', 0.04)
    fence_g = hexc('#1e442c', 0.16)
    # Alternating mowed turf stripes (subtle sports realism!)
    n_st = 6
    sw = w / n_st
    for k in range(n_st):
        cx = -w * 0.5 + (k + 0.5) * sw
        g.merge(rbox(sw + 0.02, d, 0.06, 0.004, 'FABRIC', turf if k % 2 == 0 else turf_alt, (cx, 0.0, 0.02), sub=(2, 2, 1)))
    hw, hd = w * 0.5 - 0.35, d * 0.5 - 0.35
    # Touchlines, goal lines & halfway line
    for sy in (-hd, hd):
        g.merge(rbox(hw * 2, 0.08, 0.012, 0.002, 'WHITEWASH', wht, (0.0, sy, 0.054), sub=(6, 1, 1)))
    for sx in (-hw, 0.0, hw):
        g.merge(rbox(0.08, hd * 2, 0.012, 0.002, 'WHITEWASH', wht, (sx, 0.0, 0.054), sub=(1, 4, 1)))
    # Center circle
    g.merge(torus(1.05, 0.045, 'WHITEWASH', wht, 0.0, 24, 6), T(0.0, 0.0, 0.052))
    # Penalty boxes & 2 sculpted white 3D soccer goals at east & west ends!
    for sgn in (-1, 1):
        gx = sgn * hw
        g.merge(rbox(0.07, 3.0, 0.012, 0.002, 'WHITEWASH', wht, (gx - sgn * 1.45, 0.0, 0.054)))
        for py in (-1.5, 1.5):
            g.merge(rbox(1.45, 0.07, 0.012, 0.002, 'WHITEWASH', wht, (gx - sgn * 0.72, py, 0.054)))
        # 3D White tubular goal frame + back net stanchions
        gw_half, gh, gd = 1.05, 1.85, 0.72
        for py in (-gw_half, gw_half):
            g.merge(rod([[gx, py, 0.04], [gx, py, gh]], 0.045, 'PAINTMETAL', wht, 8))
            g.merge(rod([[gx, py, gh], [gx + sgn * gd, py, gh * 0.84], [gx + sgn * gd, py, 0.04], [gx, py, 0.04]], 0.024, 'PAINTMETAL', wht, 6))
        g.merge(rod([[gx, -gw_half, gh], [gx, gw_half, gh]], 0.045, 'PAINTMETAL', wht, 8))
        g.merge(rod([[gx + sgn * gd, -gw_half, gh * 0.84], [gx + sgn * gd, gw_half, gh * 0.84]], 0.022, 'PAINTMETAL', wht, 6))
        # Subtle translucent goal net panels
        g.merge(rbox(0.02, gw_half * 2, gh * 0.82, 0.002, 'GLASS', hexc('#e6ecea', 0.14), (gx + sgn * gd, 0.0, gh * 0.42)))
    # Tall dark-green cage posts + top perimeter rail + 4 stadium LED poles
    for px in np.linspace(-w * 0.5, w * 0.5, 6):
        for sy in (-d * 0.5, d * 0.5):
            g.merge(rod([[px, sy, 0.02], [px, sy, 3.80]], 0.036, 'IRON', fence_g, 6))
    for py in np.linspace(-d * 0.5, d * 0.5, 4):
        for sx in (-w * 0.5, w * 0.5):
            g.merge(rod([[sx, py, 0.02], [sx, py, 3.80]], 0.036, 'IRON', fence_g, 6))
    for sy in (-d * 0.5, d * 0.5):
        g.merge(rod([[-w * 0.5, sy, 3.80], [w * 0.5, sy, 3.80]], 0.032, 'IRON', fence_g, 6))
    for sx in (-w * 0.5, w * 0.5):
        g.merge(rod([[sx, -d * 0.5, 3.80], [sx, d * 0.5, 3.80]], 0.032, 'IRON', fence_g, 6))
    for sx in (-w * 0.28, w * 0.28):
        for sy in (-d * 0.5 - 0.12, d * 0.5 + 0.12):
            g.merge(rod([[sx, sy, 0.02], [sx, sy, 6.20]], 0.055, 'IRON', fence_g, 8))
            g.merge(rbox(0.55, 0.20, 0.12, 0.010, 'IRON', _dark_frame(), (sx, sy * 0.94, 6.18)))
            g.merge(rbox(0.46, 0.16, 0.03, 0.004, 'LAMP', hexc('#eef6ff', 1.55), (sx, sy * 0.94, 6.11)))
    return g
