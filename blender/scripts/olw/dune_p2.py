# -*- coding: utf-8 -*-
"""Portion P2 of Corralejo (docs/PROMPT_CORRALEJO.md): FULL Corralejo Dunes, complete FV-104 coastal road,
ALL 4 volcanic dry-stone windbreak rings (corralitos), full Canarian dune flora on nebka mounds, western
volcanic hills (Malpais / Bayuyo scoria cones) and continuous eastern basalt shore + turquoise SHALLOW surf.
Supersedes approved sample P1 cleanly. Per Daniele's explicit decision (6/12/2026): NO Isla de Lobos, NO Lanzarote.
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py.
References (only looked at): riferimenti/luoghi/corralejo/05, 06, 07."""
import math
import numpy as np
from .core import *
from . import town as TN, planet as PL, planet_layout as L, props_canarie as PC, plants_canarie as PLC, signs
from .props_util import rng_, smooth

X0, X1 = -62.0, 45.0
Y0, Y1 = -67.0, 4.4
SEA = PL.SEA; WATER_Z = SEA + .035
WIND = unit(np.array([-.34, -.94]))           # trade wind blows FROM NNE TOWARD SSW
W_PERP = np.array([-WIND[1], WIND[0]])        # perpendicular to wind (ripple crests run along W_PERP)

# All 4 volcanic dry-stone windbreak rings (x, y, r_in, r_out, h, open_deg, seed, is_hero)
RINGS_SPEC = [
    (15.0, -21.0, 2.12, 2.72, 1.06, 200.0, 11, True),    # Daniele & Gioia's hero ring (L.C_RINGS[0])
    (26.0, -37.0, 2.02, 2.60, 0.98, 206.0, 22, False),   # SE coastal dune ring (L.C_RINGS[1])
    (-15.0, -39.0, 1.98, 2.54, 0.96, 194.0, 33, False),  # SW inner dune ring facing west hills (L.C_RINGS[2])
    (27.0, -9.0, 2.06, 2.64, 1.02, 210.0, 44, False),    # NE crest ring near town & beach (L.C_RINGS[3])
]

# 26 lush balancon bushes across the entire dune field (each gets a sculpted nebka sand mound + tapering SSW tail!)
BALANCON = [
    # Original approved P1 hero cluster around FV-104 & their ring
    (-4.8, -26.5, 1.35, .92, 101),
    (-5.2, -16.0, 1.15, .78, 102),
    (6.8,  -33.5, 1.25, .86, 103),
    (7.6,  -14.5, 1.30, .88, 104),
    (12.2, -29.5, 1.40, .95, 105),
    (21.2, -14.8, 1.48, 1.02, 106),
    (23.8, -26.8, 1.38, .92, 107),
    (27.5, -18.5, 1.20, .82, 108),
    (19.0, -35.2, 1.18, .80, 109),
    # South dunes (between isthmus y=-55 and y=-36)
    (5.5,  -46.5, 1.32, .88, 110),
    (14.5, -49.0, 1.42, .96, 111),
    (23.2, -45.5, 1.26, .84, 112),
    (10.8, -41.0, 1.18, .80, 113),
    (-8.8, -48.5, 1.35, .90, 114),
    (-19.5, -47.0, 1.44, .96, 115),
    (-22.5, -35.5, 1.28, .86, 116),
    (-10.2, -33.2, 1.22, .82, 117),
    # West dunes (between FV-104 and western volcanic hills)
    (-14.5, -24.0, 1.38, .92, 118),
    (-24.0, -22.5, 1.45, .98, 119),
    (-19.0, -11.5, 1.24, .84, 120),
    (-9.5,  -7.8, 1.16, .78, 121),
    (-26.5, -6.5, 1.30, .88, 122),
    # North dunes (approaching town / Paseo Sur y=-12 .. +1.5)
    (8.8,   -6.2, 1.32, .88, 123),
    (18.5,  -5.5, 1.40, .94, 124),
    (32.5, -14.2, 1.18, .80, 125),
    (31.8, -29.8, 1.25, .84, 126),
]

UVILLA = [
    (9.5, -24.0, .54, .34, 201), (18.8, -16.2, .50, .32, 202), (24.5, -21.5, .58, .36, 203),
    (29.8, -24.5, .52, .32, 204), (11.0, -13.0, .48, .30, 205), (-4.2, -32.0, .52, .32, 206),
    (28.5, -31.5, .56, .35, 207), (16.2, -43.5, .54, .34, 208), (28.0, -42.5, .50, .32, 209),
    (6.2, -52.5, .52, .32, 210), (-11.5, -44.0, .56, .35, 211), (-21.0, -29.0, .54, .34, 212),
    (-12.5, -17.5, .48, .30, 213), (-22.0, -15.0, .52, .32, 214), (13.5, -7.2, .50, .32, 215),
    (23.5, -3.2, .54, .34, 216), (33.5, -22.0, .48, .30, 217), (31.0, -37.5, .52, .32, 218),
]

AULAGA = [
    (8.4, -19.2, .64, .42, 301), (16.5, -29.2, .68, .44, 302), (25.2, -13.2, .60, .40, 303),
    (-5.0, -21.2, .62, .40, 304), (22.0, -32.2, .66, .42, 305), (30.5, -15.8, .58, .38, 306),
    (11.5, -47.5, .64, .42, 307), (-16.8, -50.2, .68, .44, 308), (-25.5, -41.5, .70, .46, 309),
    (-18.5, -28.0, .62, .40, 310), (-29.5, -26.5, .66, .44, 311), (-15.0, -10.5, .60, .40, 312),
    (-30.5, -8.5, .64, .42, 313), (15.5, -3.8, .58, .38, 314), (29.5, -4.5, .62, .40, 315),
]

def h_analytic(xy):
    xy = np.atleast_2d(np.asarray(xy, float)); D = unit(L.CORR.to_planet(np.c_[xy, np.zeros(len(xy))])); return PL.height(D, L.R)

def keep_faces(g, mask):
    m = np.asarray(mask).ravel(); g.F[0] = g.F[0][m]; g.UV[0] = g.UV[0][m]; g.M[0] = g.M[0][m]; return g

def tris_of(g):
    V, F, UV, M, Tn = g.arrays(); q = F[:, 3] >= 0; t = np.r_[F[~q, :3], F[q][:, [0, 1, 2]], F[q][:, [0, 2, 3]]]; return V, t

def col_mesh(sk, name, g):
    V, t = tris_of(g); sk.col.append(dict(kind='mesh', name=name, pts=V, idx=t))

def add_plant(sk, plant, m=None):
    p = plant.placed(m) if m is not None else plant
    sk.g.merge(p.static)
    for k, i in p.inst.items():
        if not len(i): continue
        if k not in sk.inst: sk.inst[k] = Instances(k, i.template)
        sk.inst[k].put_many(i.m, i.t)

def _road_full(y0=-66.2, y1=2.2, step=.65):
    """Full FV-104 dune road centerline from the south isthmus curving smoothly straight into Corralejo roundabout (x=-6.0)."""
    raw = np.array([(-3.0, -70.0), (-3.0, -62.0), (1.0, -36.0), (1.0, -16.0), (-3.4, -7.2), (-6.0, -2.2), (-6.0, 2.8)], float)
    q = raw.copy()
    for _ in range(3):
        a_, b_ = q[:-1], q[1:]
        q = np.r_[q[:1], np.stack([a_ * .75 + b_ * .25, a_ * .25 + b_ * .75], 1).reshape(-1, 2), q[-1:]]
    p = resample(np.c_[q, np.zeros(len(q))], step=step)[:, :2]
    m = (p[:, 1] >= y0) & (p[:, 1] <= y1)
    return p[m]

def _hill_field(xy):
    """Volcanic cone mask (0..1) and rocky rib detail over the 3 western volcanic hills (L.C_HILLS)."""
    xy = np.atleast_2d(np.asarray(xy, float))
    hmax = np.zeros(len(xy))
    for (cx, cy), r, H in L.C_HILLS:
        d = np.hypot(xy[:, 0] - cx, xy[:, 1] - cy) * (1.0 + .12 * fbm(np.c_[xy * .09, np.full(len(xy), cx * .3)], 3, 53))
        cone = H * smooth(r, 0.0, d) ** .85
        hmax = np.maximum(hmax, cone)
    return np.clip(hmax / 4.2, 0.0, 1.0), hmax

def build(hfn=None, seed=23):
    """Returns the Sink for P2 (full Corralejo dunes + FV-104 + 4 stone rings + west volcanic hills)."""
    hfn = hfn or (lambda xy: h_analytic(xy)); rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    road_pts = _road_full()

    # Precompute strict above-planet.glb level floor elevation for each of the 4 stone rings
    ring_z0s = []
    for rx, ry, r_in, r_out, rh, open_deg, rsd, is_hero in RINGS_SPEC:
        rc = np.array([rx, ry])
        samp = np.array([rc] + [rc + np.array([math.cos(a) * rr, math.sin(a) * rr]) for rr in (1.6, 2.8) for a in np.linspace(0, TAU, 12, endpoint=False)])
        ring_z0s.append(float(hfn(samp).max()) + .14)

    # ------------------------------------------------ 1. SCULPTED FULL-FIELD DUNE & VOLCANIC HILL SURFACE
    # Town/roundabout boundary y_north(x): 1.15 west of x=1.5 (clears roundabout at (-6,7.5), r=6.5), rising smoothly to 4.15 east of x=3.5 (meets Paseo Sur at y=4.5)
    # 12/12: south of C. Anzuelo the sand stops at the back wall of the little park (parco_p7, y -5.84 for x -60..-41.3):
    # before, the street's lattice wall hid it; the usual town-edge fade brings it down to the ground there.
    def y_north(X_):
        return 1.15 + 3.00 * smooth(0.5, 4.0, X_) - 6.99 * smooth(-62.0, -60.2, X_) * smooth(-38.3, -41.3, X_)

    def dune_z(xy):
        xy = np.atleast_2d(np.asarray(xy, float)); X_, Y_ = xy[:, 0], xy[:, 1]
        base = hfn(xy)
        yn = y_north(X_)
        # Smooth perimeter blend to planet.glb at outer edges and town boundary (zero abrupt lip)
        em = (
            smooth(X0, X0 + 2.8, X_) * smooth(X1, X1 - 2.8, X_)
            * smooth(Y0, Y0 + 3.0, Y_) * smooth(yn + .2, yn - 2.6, Y_)
        )
        d_road = L.poly_dist(xy, road_pts)
        clear_road = smooth(4.0, 7.6, d_road)
        above_sea = smooth(SEA + .15, SEA + 1.05, base)
        hill_m, _ = _hill_field(xy)
        dune_w = 1.0 - smooth(.25, .62, hill_m)

        # Asymmetric transverse NNE trade-wind dune crests (strictly >= 0 so planet.glb NEVER pokes through!)
        uw = (xy @ WIND) / 11.8 + .44 * fbm(np.c_[xy * .055, np.full(len(xy), 1.7)], 3, 71)
        f = uw - np.floor(uw)
        crest = np.where(f < .72, smooth(0.0, .72, f), 1.0 - smooth(.72, 1.0, f))
        micro = .08 * (fbm(np.c_[xy * .22, np.full(len(xy), 3.3)], 3, 72) * .5 + .5)
        # Craggy basaltic ribs on the western volcanic cones
        crag = .36 * (fbm(np.c_[xy * .18, np.full(len(xy), 9.1)], 3, 75) * .5 + .5) * smooth(.22, .65, hill_m)

        z = base + .095 * em + em * clear_road * above_sea * (dune_w * (.62 * crest + micro) + crag)

        # Raised level sheltered sandy bowl + windward NNE crescent drift for ALL 4 stone rings!
        for (rx, ry, r_in, r_out, rh, open_deg, rsd, is_hero), rz0 in zip(RINGS_SPEC, ring_z0s):
            dv = xy - np.array([rx, ry]); dr = np.hypot(dv[:, 0], dv[:, 1])
            bowl_w = smooth(6.2, 2.4, dr)
            z = np.maximum(z, z * (1.0 - bowl_w) + rz0 * bowl_w)
            in_w = smooth(2.85, 1.95, dr)
            z = z * (1.0 - in_w) + np.maximum(rz0, base + .10) * in_w
            dir_n = dv / np.maximum(dr, 1e-6)[:, None]
            windward = np.clip(-(dir_n @ WIND), 0.0, 1.0) ** 1.6
            z = z + .30 * np.exp(-((dr - 3.0) / 1.10) ** 2) * windward * em

        # Sculpted nebka sand mounds + tapering leeward SSW sand tails under all 26 balancon bushes (ref 07!)
        for bx, by, br, bh, bsd in BALANCON:
            q = xy - np.array([bx, by])
            s_along = q @ WIND
            s_across = q @ W_PERP
            tail_w = np.where(s_along > 0, br * (1.05 - .14 * np.clip(s_along / (br * 3.0), 0, 1)), br * 1.05)
            d_core = np.hypot(s_across / (br * 1.25), np.minimum(s_along, 0.0) / (br * 1.15))
            d_tail = np.hypot(s_across / np.maximum(tail_w, .3), np.maximum(s_along, 0.0) / (br * 3.2))
            mound = np.where(s_along >= 0, np.exp(-(d_tail ** 2) * 1.45), np.exp(-(d_core ** 2) * 1.55))
            z = z + (.35 * (br / 1.25)) * mound * em * clear_road

        # Smooth roadbed cushion underneath the full FV-104 road (always strictly above planet.glb!)
        road_w = smooth(4.5, 3.0, d_road)
        z_road_base = base + .08 * em
        z = z * (1.0 - road_w) + z_road_base * road_w

        # Absolute guarantee: P2 surface never dips below coarse underlying planet.glb inside the island,
        # EXCEPT cleanly recessed under the north FV-104 -> roundabout join (y > -6) so sand NEVER buries the road!
        z_floor = np.maximum(z, base + .070 * em + .018)
        join_recess = smooth(-6.5, -1.5, Y_) * smooth(4.1, 3.15, d_road)
        return z_floor * (1.0 - join_recess) + (base + .008) * join_recess

    # ------------------------------------------------ 2. CREAM-WHITE DUNE SAND + WESTERN VOLCANIC HILLS MESH
    xs = np.arange(X0, X1 + .01, .76); ys = np.arange(Y0, Y1 + .01, .76)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    XY = np.c_[X.ravel(), Y.ravel()]
    Z = dune_z(XY).reshape(X.shape)
    hill_m, _ = _hill_field(XY); H_M = hill_m.reshape(X.shape)
    P_s = np.stack([X, Y, Z], -1)
    u_w = X * W_PERP[0] + Y * W_PERP[1]; v_w = X * WIND[0] + Y * WIND[1]
    UV_s = np.stack([u_w, v_w], -1)

    yn_grid = y_north(X)
    in_domain = (Y <= yn_grid + .05) & (Z > SEA - .36)
    cell_valid = in_domain[:-1, :-1] | in_domain[1:, :-1] | in_domain[:-1, 1:] | in_domain[1:, 1:]

    # 2a. Unbroken cream-white Corralejo DUNESAND smoothly transitioning into dark reddish-basalt volcanic cones (ZERO sawtooth seam!)
    def dune_tint(Q):
        z = Q[:, 2]; p = Q[:, :2]
        n1 = fbm(np.c_[p * .14, np.full(len(Q), 2.1)], 3, 14)
        n2 = fbm(np.c_[p * .58, np.full(len(Q), 5.4)], 3, 15)
        n3 = fbm(np.c_[p * .20, np.full(len(Q), 7.8)], 4, 31)
        hm, _ = _hill_field(p)
        coast_g = smooth(SEA + 1.4, SEA + .20, z)[:, None]
        c_dry = np.array(hexc('#f3e7cc')[:3])[None] * (.96 + .045 * n1 + .025 * n2)[:, None]
        c_shore = np.array(hexc('#ebd4a2')[:3])[None] * (.95 + .05 * n1)[:, None]
        c = c_dry * (1.0 - coast_g) + c_shore * coast_g
        # Velvety-smooth transition from white dune sand -> warm ochre dust -> dark Fuerteventura volcanic scoria/basalt cones
        c_dark = np.array(hexc('#4d3c33')[:3])[None]
        c_ochre = np.array(hexc('#8c5e42')[:3])[None]
        w_ochre = np.clip(.45 + .55 * n3, 0, 1)[:, None]
        c_volc = (c_dark * (1.0 - w_ochre) + c_ochre * w_ochre) * (.90 + .16 * n2)[:, None]
        w_hill = smooth(.10, .58, hm + .10 * n3)[:, None]
        c = c * (1.0 - w_hill) + c_volc * w_hill
        # Subtle footpath from FV-104 to Daniele & Gioia's ring entrance
        trail = np.array([[4.6, -23.5], [8.8, -23.8], [12.4, -24.5], [14.1, -23.4]])
        dt = L.poly_dist(p, trail); tr = smooth(1.05, .25, dt)[:, None] * .06
        c = c * (1.0 - tr) + np.array(hexc('#d9c298')[:3])[None] * tr
        wet = smooth(SEA + .46, SEA + .02, z) * (1.0 - w_hill[:, 0])
        return np.c_[np.clip(c, 0, 1), np.clip(wet, 0, 1)]

    sand_g = grid(P_s, 'DUNESAND', dune_tint(P_s.reshape(-1, 3)).reshape(P_s.shape[:2] + (4,)), UV_s)
    keep_faces(sand_g, cell_valid)
    g.merge(sand_g)

    # Walkable collider for the entire P2 dune & hill sheet (stride 2 -> ~1.5 m triangles, smooth footsteps everywhere)
    sc = Geo(); P2 = P_s[::2, ::2]
    in_c = (P2[:-1, :-1, 1] <= y_north(P2[:-1, :-1, 0]) + .4) & ((P2[:-1, :-1, 2] > SEA - .45) | (P2[1:, 1:, 2] > SEA - .45))
    cg = grid(P2, 'DUNESAND', WHITE); keep_faces(cg, in_c); sc.merge(cg)
    col_mesh(sk, 'col_sand_p2_dune', sc)

    # Embedded low volcanic basalt talus stones hugging only the gentle lower hill toes (aligned to local slope)
    for hi, ((cx, cy), rr, Hh) in enumerate(L.C_HILLS):
        for k in range(10):
            ang = float(rng.uniform(0, TAU))
            rad = rr * float(rng.uniform(.74, 1.04))
            bx, by = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad
            if by > y_north(bx) - 1.5: continue
            r_rk = float(rng.uniform(.26, .62))
            z0 = float(dune_z([[bx, by]])[0])
            if z0 < SEA + .45: continue
            gx = (float(dune_z([[bx + .4, by]])[0]) - float(dune_z([[bx - .4, by]])[0])) / .8
            gy = (float(dune_z([[bx, by + .4]])[0]) - float(dune_z([[bx, by - .4]])[0])) / .8
            bz = z0 - r_rk * .34
            g.merge(PC.rock_lo(900 + hi * 20 + k, r_rk, .36, sub=1),
                    T(bx, by, bz) @ Ry(-math.atan(gx)) @ Rx(math.atan(gy)) @ Rz(float(rng.uniform(0, TAU))))

    # ------------------------------------------------ 3. FULL FV-104 BLACK VOLCANIC ASPHALT ROAD + MARKINGS + SAND TONGUES + POSTS
    rp3 = np.c_[road_pts, np.zeros(len(road_pts))]
    tang = unit(np.gradient(rp3, axis=0)); side_r = np.cross(np.array([0, 0, 1.0]), tang)[:, :2]
    offs = np.array([-3.38, -3.18, -2.0, 0.0, 2.0, 3.18, 3.38])
    crowns = np.array([-.014, .012, .022, .028, .022, .012, -.014])
    # smoothly blend north end (y = -4.5 .. 1.4) straight into P6 roundabout approach (z = 0.095, strictly above h_analytic=0.05!)
    join_w = smooth(-4.5, 1.4, road_pts[:, 1])
    P_rd = np.empty((len(road_pts), len(offs), 3))
    for j, (of, dz) in enumerate(zip(offs, crowns)):
        xy_j = road_pts + side_r * of
        z_nat = dune_z(xy_j) + .026 + dz
        z_join = .095 + dz * .25
        P_rd[:, j, :2] = xy_j; P_rd[:, j, 2] = z_nat * (1.0 - join_w) + z_join * join_w

    def asph_t(Q, offs_grid):
        n1 = fbm(np.c_[Q[:, :2] * .35, np.full(len(Q), 8.2)], 3, 21)
        c = np.array(hexc('#393b40')[:3])[None] * (.92 + .11 * n1)[:, None]
        wear = np.exp(-((np.abs(offs_grid) - 1.50) / .55) ** 2)[:, None]
        c = c * (1.0 + .07 * wear)
        # fade edge sand completely off before the roundabout join so asphalt meets P6 cleanly!
        not_join = smooth(.5, -4.5, Q[:, 1])
        edge_sand = not_join * smooth(2.45, 3.35, np.abs(offs_grid)) * np.clip(.52 + .65 * fbm(np.c_[Q[:, :2] * .28, np.full(len(Q), 11.4)], 3, 22), 0, 1)
        c = c * (1.0 - .82 * edge_sand[:, None]) + np.array(hexc('#e8d8b5')[:3])[None] * (.82 * edge_sand[:, None])
        return np.c_[np.clip(c, 0, 1), np.clip(.18 + .28 * edge_sand, 0, .58)]

    OG = np.broadcast_to(offs[None, :], P_rd.shape[:2])
    rd_g = grid(P_rd, 'ASPHALT', asph_t(P_rd.reshape(-1, 3), OG.ravel()).reshape(P_rd.shape[:2] + (4,)), P_rd[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    g.merge(rd_g); col_mesh(sk, 'col_stone_p2_fv104', rd_g)

    # Painted white edge lines & dashed centerline along the full run (stopping cleanly before the zebra crosswalk!)
    paint_c = hexc('#e6e3da', .14)
    def road_stripe(i0, i1, of_c, hw):
        sub_p = road_pts[i0:i1]; sub_s = side_r[i0:i1]; sub_jw = join_w[i0:i1]
        if len(sub_p) < 2: return
        Pr = np.empty((len(sub_p), 2, 3))
        for j, d_ in enumerate((-hw, hw)):
            xy_ = sub_p + sub_s * (of_c + d_)
            zn = dune_z(xy_) + .026 + float(np.interp(of_c + d_, offs, crowns))
            zj = .095 + float(np.interp(of_c + d_, offs, crowns)) * .25
            Pr[:, j, :2] = xy_; Pr[:, j, 2] = zn * (1.0 - sub_jw) + zj * sub_jw + .007
        g.merge(grid(Pr, 'STONE', paint_c, 'arc').facing(np.array([0, 0, 1.0])))

    n_edge = int(np.searchsorted(road_pts[:, 1], 1.1))
    for sgn in (-1, 1): road_stripe(1, max(3, n_edge), sgn * 2.88, .060)
    idx_s = 2
    while idx_s < max(4, n_edge - 3):
        i_end = min(n_edge - 1, idx_s + 4)
        road_stripe(idx_s, i_end, 0.0, .055)
        idx_s += 8

    # Crisp 3D painted "FV-104" road markings (at y=-27 hero ref. 05, plus y=-49 arriving from isthmus!)
    def paint_fv104(y_mark):
        st_i = int(np.argmin(np.abs(road_pts[:, 1] - y_mark)))
        st_c = road_pts[st_i] + side_r[st_i] * (-1.52)
        st_t = tang[st_i, :2]; st_e = -side_r[st_i]
        def seg(p0_2d, p1_2d, sw=.044):
            a = st_c + st_e * p0_2d[0] + st_t * p0_2d[1]
            b = st_c + st_e * p1_2d[0] + st_t * p1_2d[1]
            d_ = b - a; L_ = float(np.linalg.norm(d_))
            if L_ < 1e-4: return
            n_ = np.array([-d_[1], d_[0]]) / L_
            q = np.array([a - n_ * sw, a + n_ * sw, b + n_ * sw, b - n_ * sw])
            g.add(np.c_[q, dune_z(q) + .035], [[0, 3, 2, 1]], 'STONE', paint_c)
        w_ch, h_ch = .23, 1.15; x_cur = -.78; sw_ = .044
        for k_, ch_ in enumerate('FV-104'):
            cx = x_cur + k_ * .31
            l, r, b, m, t = cx - w_ch * .5, cx + w_ch * .5, -h_ch * .5, 0.0, h_ch * .5
            if ch_ == 'F':
                seg((l, b), (l, t), sw_); seg((l - sw_, t), (r, t), sw_); seg((l - sw_, m + .04), (cx + w_ch * .36, m + .04), sw_)
            elif ch_ == 'V':
                seg((l, t), (cx, b), sw_); seg((r, t), (cx, b), sw_)
            elif ch_ == '-':
                seg((l + .03, m), (r - .03, m), sw_)
            elif ch_ == '1':
                seg((cx, b), (cx, t), sw_); seg((l + .02, t - .22), (cx, t), sw_); seg((l + .02, b), (r - .02, b), sw_)
            elif ch_ == '0':
                seg((l, b), (l, t), sw_); seg((r, b), (r, t), sw_); seg((l - sw_, t), (r + sw_, t), sw_); seg((l - sw_, b), (r + sw_, b), sw_)
            elif ch_ == '4':
                seg((r, b), (r, t), sw_); seg((l, m - .04), (l, t), sw_); seg((l - sw_, m - .04), (r + sw_, m - .04), sw_)
    paint_fv104(-27.0)
    paint_fv104(-49.0)

    # Windblown cream sand drift tongues feathering seamlessly into the FV-104 shoulders (zero rectangular lip!, ref 06)
    for yt, pen, lw, sgn_s in (
        (-54.5, .75, 4.4, -1), (-44.0, .82, 4.6, -1), (-34.5, .78, 4.2, -1),
        (-22.0, .68, 3.6, -1), (-13.5, .88, 4.8, -1), (-30.0, .62, 3.8, 1), (-6.5, .58, 3.4, -1),
    ):
        i_r = int(np.argmin(np.abs(road_pts[:, 1] - yt)))
        rc = road_pts[i_r]; sr = side_r[i_r] * (-sgn_s); tr = tang[i_r, :2]
        us = np.linspace(-lw * .5, lw * .5, 11); vs = np.linspace(-4.1, -3.4 + pen, 7)
        Ut, Vt = np.meshgrid(us, vs, indexing='ij')
        px = rc[0] + tr[0] * Ut + sr[0] * Vt; py = rc[1] + tr[1] * Ut + sr[1] * Vt
        pxy = np.c_[px.ravel(), py.ravel()]
        env_u = np.cos(np.pi * Ut / lw) ** 2.0
        env_v = smooth(-3.4 + pen, -3.55, Vt) * smooth(-4.1, -3.85, Vt)
        pz = (dune_z(pxy).reshape(Ut.shape)) - .006 + .046 * env_u * env_v
        Pt = np.stack([px, py, pz], -1)
        g.merge(grid(Pt, 'DUNESAND', hexc('#f2e6ca', .0), np.stack([px * W_PERP[0] + py * W_PERP[1], px * WIND[0] + py * WIND[1]], -1)).facing(np.array([0, 0, 1.0])))

    # Weathered dark-timber roadside posts every ~4.0 m along BOTH edges of the full FV-104 (ref 05!)
    post_idx = np.arange(4, len(road_pts) - 2, 6)
    for ki, idx_p in enumerate(post_idx):
        for sg in (-1, 1):
            px, py = road_pts[idx_p] + side_r[idx_p] * (sg * 4.45)
            if sg < 0 and -25.6 < py < -21.2: continue           # path opening to their hero ring
            if py < -61.5 or py > .2: continue
            pz = float(dune_z([[px, py]])[0])
            if pz < SEA + .35: continue
            pm = T(px, py, pz) @ Rz(float(rng.uniform(0, TAU))) @ Rx(float(rng.normal(0, .035))) @ Ry(float(rng.normal(0, .035)))
            g.merge(PC.dune_post(seed=400 + ki * 2 + (sg > 0)), pm)

    # Rustic cedar Parque Natural trail signpost beside the trail entrance to their ring
    rects = signs.rects()
    sg_x, sg_y = 5.4, -22.2; sg_z = float(dune_z([[sg_x, sg_y]])[0]) - .04
    g.merge(PC.dune_signpost(rects['parque_dune'], seed=55), T(sg_x, sg_y, sg_z) @ Rz(math.radians(-68)))
    sk.col.append(dict(kind='hull', name='hull_wood_p2_cartello_nocam', pts=apply(T(sg_x, sg_y, sg_z + .75), np.array([[a * .65, b * .25, e * .8] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]))))

    # ------------------------------------------------ 4. ALL 4 VOLCANIC DRY-STONE WINDBREAK RINGS (CORRALITOS)
    for ri, (rx, ry, r_in, r_out, rh, open_deg, rsd, is_hero) in enumerate(RINGS_SPEC):
        rc = np.array([rx, ry])
        rg_geo, rg_cols = PC.stone_ring(
            seed=rsd, r_in=r_in, r_out=r_out, h=rh, open_deg=open_deg, open_half=32.0,
            h_fn=lambda dx, dy, _rx=rx, _ry=ry: float(dune_z([[_rx + dx, _ry + dy]])[0]),
        )
        g.merge(rg_geo, T(rx, ry, 0.0))
        for j, pts in enumerate(rg_cols):
            sk.col.append(dict(kind='hull', name=f'hull_stone_p2_anello{ri}_{j}', pts=pts + np.array([rx, ry, 0.0])))
        if is_hero:
            # Sun-bleached driftwood sitting log + flat stepping/seat stones + woven picnic blanket & basket inside their hero ring!
            dw_xy = rc + np.array([.45, .85]); dw_z = float(dune_z([dw_xy])[0]) - .015
            g.merge(PC.driftwood(seed=77, L=1.35, r=.105), T(dw_xy[0], dw_xy[1], dw_z) @ Rz(math.radians(-26)))
            pb_xy = rc + np.array([-.45, -.15]); pb_z = float(dune_z([pb_xy])[0])
            g.merge(PC.dune_picnic_blanket(seed=88), T(pb_xy[0], pb_xy[1], pb_z) @ Rz(math.radians(18)))
            for k, (ox, oy, rr) in enumerate(((-.85, .55, .28), (-.20, -2.55, .22), (.95, -2.35, .18))):
                sx, sy = rx + ox, ry + oy; sz = float(dune_z([[sx, sy]])[0]) - .03
                g.merge(PC.rock_lo(880 + k, rr, .38, sub=2), T(sx, sy, sz) @ Rz(float(rng.uniform(0, TAU))))
            # Coastal seagull perched atop the dry-stone windbreak wall!
            sg_a = math.radians(42)
            sg_xy = rc + np.array([math.cos(sg_a) * (r_in + r_out) * .5, math.sin(sg_a) * (r_in + r_out) * .5])
            sg_z_g = float(dune_z([sg_xy])[0]) + rh + .01
            g.merge(PC.seagull(seed=71, scale=1.0), T(sg_xy[0], sg_xy[1], sg_z_g) @ Rz(math.radians(150)))
        elif ri == 1:
            # Small weathered driftwood branch near the SE coastal ring
            dw_xy = rc + np.array([-.35, .65]); dw_z = float(dune_z([dw_xy])[0]) - .015
            g.merge(PC.driftwood(seed=88, L=1.05, r=.085), T(dw_xy[0], dw_xy[1], dw_z) @ Rz(math.radians(38)))

    # Rustic weathered timber dune-protection posts with sagging nautical hemp rope along the Paseo Sur dune boundary (x = 4.5..22.5, y = 2.4)
    from .props_util import rope as pu_rope
    f_xs = np.linspace(4.5, 22.5, 7)
    f_tops = []
    for fi, fx_ in enumerate(f_xs):
        fz_ = float(dune_z([[fx_, 2.35]])[0])
        g.merge(PC.dune_post(seed=520 + fi, h=.72, w=.105), T(fx_, 2.35, fz_) @ Rz(float(rng.uniform(-.15, .15))))
        f_tops.append(np.array([fx_, 2.35, fz_ + .56]))
    for a_, b_ in zip(f_tops[:-1], f_tops[1:]):
        ts_r = np.linspace(0, 1, 9)
        rp_ = (1 - ts_r)[:, None] * a_ + ts_r[:, None] * b_
        rp_[:, 2] -= .14 * np.sin(ts_r * math.pi)
        g.merge(pu_rope(rp_, .016, 'ROPE', hexc('#c4b28e', .28), 2, .05, .18, 5))
    # Two extra sculpted coastal seagulls resting on the eastern volcanic reef & shoreline!
    for gi, (gx_, gy_, gyaw_) in enumerate(((37.4, -14.8, 125), (36.8, -28.2, 65))):
        gz_ = float(dune_z([[gx_, gy_]])[0]) + .05
        if gz_ > SEA + .08:
            g.merge(PC.seagull(seed=73 + gi, scale=.98), T(gx_, gy_, gz_) @ Rz(math.radians(gyaw_)))

    # ------------------------------------------------ 5. FULL CANARIAN DUNE FLORA (GPU-instanced!)
    for bx, by, br, bh, bsd in BALANCON:
        bz = float(dune_z([[bx, by]])[0]) - .05
        add_plant(sk, PLC.balancon_bush(seed=bsd, r=br, h=bh, wind_dir=WIND), T(bx, by, bz))
    for ux, uy, ur, uh, usd in UVILLA:
        uz = float(dune_z([[ux, uy]])[0]) - .03
        add_plant(sk, PLC.uvilla_clump(seed=usd, r=ur, h=uh), T(ux, uy, uz))
    for ax, ay, ar, ah, asd in AULAGA:
        az = float(dune_z([[ax, ay]])[0]) - .03
        add_plant(sk, PLC.aulaga_shrub(seed=asd, r=ar, h=ah), T(ax, ay, az))

    # ~210 coastal sea-grass tufts across the entire dune field & nebka wind shadows
    tuft_pts = []
    for k in range(180):
        tx = float(rng.uniform(-34.0, 35.5)); ty = float(rng.uniform(-56.0, 2.2))
        if ty > y_north(tx) - 1.4: continue
        if L.poly_dist([[tx, ty]], road_pts)[0] < 4.2: continue
        if any(np.hypot(tx - rx, ty - ry) < 3.4 for rx, ry, *_ in RINGS_SPEC): continue
        tz = float(dune_z([[tx, ty]])[0])
        if tz < SEA + .55: continue
        if _hill_field([[tx, ty]])[0][0] > .42: continue
        tuft_pts.append([tx, ty, tz - .02])
    for bx, by, br, bh, bsd in BALANCON:
        for j in range(3):
            p_t = np.array([bx, by]) + WIND * (br * float(rng.uniform(.9, 2.2))) + W_PERP * float(rng.uniform(-br * .6, br * .6))
            if p_t[1] > y_north(p_t[0]) - 1.0: continue
            tuft_pts.append([p_t[0], p_t[1], float(dune_z([p_t])[0]) - .02])
    if tuft_pts: add_plant(sk, PLC.dune_grass_scatter(np.array(tuft_pts), seed=91))

    # ------------------------------------------------ 6. EASTERN & SOUTHERN VOLCANIC LAVA SHELVES + OPEN-OCEAN TURQUOISE SURF
    def shore_shelf(c, rx, ry, ang, amp, sd, res=.34):
        us = np.arange(-1.3 * rx, 1.3 * rx + 1e-9, res); vs = np.arange(-1.3 * ry, 1.3 * ry + 1e-9, res); U, Vv = np.meshgrid(us, vs, indexing='ij')
        ca, sa = math.cos(ang), math.sin(ang); X_ = c[0] + U * ca - Vv * sa; Y_ = c[1] + U * sa + Vv * ca
        q = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, sd * 1.0)]; base = hfn(q[:, :2]).reshape(X_.shape)
        n2 = fbm(q * [1.0, 1.0, 1] + 3, 3, sd + 1).reshape(X_.shape); n3 = fbm(q * [4.0, 4.0, 1], 2, sd + 2).reshape(X_.shape)
        r = np.hypot(U / rx, Vv / ry) * (1 + .40 * fbm(q * [.5, .5, 1], 4, sd).reshape(X_.shape)) + .10 * n3; m = smooth(1.0, .82, r)
        lv = np.clip(.5 + .65 * n2, 0, 1); lv = np.round(lv * 3) / 3 * .6 + lv * .4
        Z_ = base - .20 + m * (.24 + amp * lv) + m * (.05 * n3); P_ = np.stack([X_, Y_, Z_], -1)
        c0 = np.array(PC.LAVA_T[:3]); wet = smooth(SEA + .16, SEA - .04, Z_)[..., None]
        tn = c0[None, None] * (.84 + .28 * lv[..., None] + .16 * n3[..., None])
        tn = tn * (1 - .38 * wet) + np.array(hexc('#242a1e')[:3]) * .55 * wet
        gg = grid(P_, 'LAVA', np.concatenate([np.clip(tn, 0, 1), np.full(Z_.shape + (1,), .26)], -1), P_[..., :2].reshape(-1, 2))
        mk = (m[:-1, :-1] + m[1:, 1:] + m[1:, :-1] + m[:-1, 1:]) > .02
        return keep_faces(gg, mk)

    for i, (c, rx, ry, ang, amp) in enumerate((
        ((38.2, -3.5),  2.8, 3.6, .18, .30),
        ((38.6, -14.5), 2.8, 3.8, .25, .30),
        ((39.0, -28.0), 3.1, 4.2, -.15, .32),
        ((35.5, -39.5), 2.8, 3.6, .45, .28),
        ((27.5, -51.0), 3.2, 3.4, .72, .30),
        ((14.5, -57.5), 3.4, 2.8, 1.15, .28),
    )):
        sh = shore_shelf(c, rx, ry, ang, amp, 500 + i); g.merge(sh); col_mesh(sk, f'col_stone_p2_lava_{i}', sh)

    for k in range(38):
        ang_c = float(rng.uniform(-1.35, .15))
        # sample rocks along the east/SE shoreline arc
        ry_ = float(rng.uniform(-55.0, 2.5))
        rx_ = float(np.interp(ry_, [-56, -44, -30, -14, -2, 4], [18.0, 34.5, 38.8, 39.2, 37.8, 35.0]) + rng.uniform(-3.2, 1.8))
        rz_ = float(dune_z([[rx_, ry_]])[0]) - .06
        if rz_ < SEA - .32: continue
        g.merge(PC.rock_lo(600 + k, float(rng.uniform(.15, .48)), .50, sub=2), T(rx_, ry_, rz_) @ Rz(float(rng.uniform(0, TAU))))

    # Continuous transparent crystal-clear turquoise SHALLOW surf wrapping the ENTIRE east & south dune coast
    xs_w = np.arange(8.0, 54.01, .85); ys_w = np.arange(-68.0, 6.51, .85)
    Xw, Yw = np.meshgrid(xs_w, ys_w, indexing='ij'); Hw = hfn(np.c_[Xw.ravel(), Yw.ravel()]).reshape(Xw.shape)
    edge = np.maximum.reduce([smooth(48.0, 53.6, Xw), smooth(-62.0, -67.6, Yw), smooth(3.5, 6.4, Yw), smooth(12.0, 8.2, Xw)])
    fade_in = np.clip(1.0 - edge, 0.0, 1.0); dep = np.clip((WATER_Z - Hw) / 3.0, 0, 1)
    P_w = np.stack([Xw, Yw, np.full_like(Xw, WATER_Z)], -1)
    wt = np.stack([fade_in, np.zeros_like(fade_in), np.zeros_like(fade_in), dep], -1)
    wg = grid(P_w, 'SHALLOW', wt, P_w[..., :2].reshape(-1, 2))
    wet_m = Hw < WATER_Z + .12; keep_w = wet_m[:-1, :-1] | wet_m[1:, :-1] | wet_m[:-1, 1:] | wet_m[1:, 1:]
    keep_faces(wg, keep_w); g.merge(wg)

    sk.spots.update(
        ring=(15.0, -21.0, float(ring_z0s[0])),
        ring_se=(26.0, -37.0, float(ring_z0s[1])),
        ring_w=(-15.0, -39.0, float(ring_z0s[2])),
        ring_ne=(27.0, -9.0, float(ring_z0s[3])),
        fv104=(float(road_pts[len(road_pts) // 2, 0]), float(road_pts[len(road_pts) // 2, 1]), float(dune_z([road_pts[len(road_pts) // 2]])[0])),
    )
    return sk
