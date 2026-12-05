# -*- coding: utf-8 -*-
"""Portion P1 of Corralejo (docs/PROMPT_CORRALEJO.md): hero sample of the Corralejo Dunes & FV-104 coastal road.
Cream-white wind-rippled dune sand (DUNESAND) with asymmetric NNE trade-wind crests, their 5 x 5 m hand-stacked
volcanic basalt dry-stone windbreak ring (corralito) at (15, -21), balancon bushes atop sculpted nebka sand mounds
with leeward SSW sand tails, uvilla de mar, aulaga, dune sea-grass, black volcanic asphalt FV-104 road with white
markings / FV-104 stencil / windblown sand tongues / weathered timber roadside posts / Parque Natural trail sign,
plus eastern volcanic lava shore rocks and crystal-clear turquoise SHALLOW surf.
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py.
References (only looked at): riferimenti/luoghi/corralejo/05, 06, 07."""
import math
import numpy as np
from .core import *
from . import town as TN, planet as PL, planet_layout as L, props_canarie as PC, plants_canarie as PLC, signs
from .props_util import rng_, smooth

X0, X1 = -7.0, 44.0
Y0, Y1 = -43.0, -4.5
RING_C = np.array([15.0, -21.0])              # Daniele & Gioia's volcanic stone ring (L.C_RINGS[0])
SEA = PL.SEA; WATER_Z = SEA + .035
WIND = unit(np.array([-.34, -.94]))           # trade wind blows FROM NNE TOWARD SSW
W_PERP = np.array([-WIND[1], WIND[0]])        # perpendicular to wind (ripple crests run along W_PERP)

# Balancon bushes (x, y, radius, height, seed): each gets a sculpted nebka sand mound + tapering SSW tail!
BALANCON = [
    (-4.8, -26.5, 1.35, .92, 101),            # west side of FV-104 road (ref 05)
    (-5.2, -16.0, 1.15, .78, 102),
    (6.8,  -33.5, 1.25, .86, 103),            # east side of FV-104 road
    (7.6,  -14.5, 1.30, .88, 104),
    (12.2, -29.5, 1.40, .95, 105),            # dune field around their stone ring (ref 07)
    (21.2, -14.8, 1.48, 1.02, 106),
    (23.8, -26.8, 1.38, .92, 107),
    (27.5, -18.5, 1.20, .82, 108),
    (19.0, -35.2, 1.18, .80, 109),
]

UVILLA = [
    (9.5, -24.0, .54, .34, 201), (18.8, -16.2, .50, .32, 202), (24.5, -21.5, .58, .36, 203),
    (29.8, -24.5, .52, .32, 204), (11.0, -13.0, .48, .30, 205), (-4.2, -32.0, .52, .32, 206),
    (28.5, -31.5, .56, .35, 207),
]

AULAGA = [
    (8.4, -19.2, .64, .42, 301), (16.5, -29.2, .68, .44, 302), (25.2, -13.2, .60, .40, 303),
    (-5.0, -21.2, .62, .40, 304), (22.0, -32.2, .66, .42, 305), (30.5, -15.8, .58, .38, 306),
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

def _road_clip(y0=Y0 + .4, y1=Y1 - .3, step=.5):
    """Clipped FV-104 dune road centerline inside P1 (y in [y0, y1])."""
    raw = np.asarray(L.C_ROADS['dune_road'][0], float)
    # smooth corners gently with Chaikin then resample
    q = raw.copy()
    for _ in range(2):
        a_, b_ = q[:-1], q[1:]; q = np.r_[q[:1], np.stack([a_ * .75 + b_ * .25, a_ * .25 + b_ * .75], 1).reshape(-1, 2), q[-1:]]
    p = resample(np.c_[q, np.zeros(len(q))], step=step)[:, :2]
    m = (p[:, 1] >= y0) & (p[:, 1] <= y1)
    return p[m]

def build(hfn=None, seed=13):
    """Returns the Sink for P1 dunes & FV-104 in local Corralejo coordinates."""
    hfn = hfn or (lambda xy: h_analytic(xy)); rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    road_pts = _road_clip()
    # baseline elevation of their stone ring: strictly ABOVE the highest underlying terrain point around the 5 m ring
    # so ZERO brown planet.glb terrain can ever poke through the cream-white sand floor!
    ring_samp = np.array([RING_C] + [RING_C + np.array([math.cos(a) * rr, math.sin(a) * rr]) for rr in (1.6, 2.8) for a in np.linspace(0, TAU, 12, endpoint=False)])
    ring_z0 = float(hfn(ring_samp).max()) + .14

    # ------------------------------------------------ 1. SCULPTED DUNE SURFACE FUNCTION (strictly >= planet.glb + nebka mounds + ring terrace)
    def dune_z(xy):
        xy = np.atleast_2d(np.asarray(xy, float)); X_, Y_ = xy[:, 0], xy[:, 1]
        base = hfn(xy)
        # smooth perimeter fade to planet.glb over 2.6 m margin so zero seam is visible
        em = smooth(X0, X0 + 2.6, X_) * smooth(X1, X1 - 2.6, X_) * smooth(Y0, Y0 + 2.6, Y_) * smooth(Y1, Y1 - 2.6, Y_)
        d_road = L.poly_dist(xy, road_pts)
        clear_road = smooth(3.9, 7.2, d_road)
        above_sea = smooth(SEA + .15, SEA + 1.0, base)
        # crisp secondary wind-sculpted transverse dune crests (strictly >= 0 so planet.glb NEVER pokes through!)
        uw = (xy @ WIND) / 11.5 + .42 * fbm(np.c_[xy * .06, np.full(len(xy), 1.7)], 3, 71)
        f = uw - np.floor(uw)
        crest = np.where(f < .72, smooth(0.0, .72, f), 1.0 - smooth(.72, 1.0, f))
        micro = .08 * (fbm(np.c_[xy * .22, np.full(len(xy), 3.3)], 3, 72) * .5 + .5)
        z = base + .09 * em + em * clear_road * above_sea * (.58 * crest + micro)
        # raised level sheltered sandy bowl inside their 5 m volcanic stone ring + crescent windblown drift outside NNE wall
        dv = xy - RING_C; dr = np.hypot(dv[:, 0], dv[:, 1])
        bowl_w = smooth(6.2, 2.4, dr)
        z = np.maximum(z, z * (1.0 - bowl_w) + ring_z0 * bowl_w)
        # flatten strictly inside the 2.4 m ring interior around ring_z0 (always >= base + .10!)
        in_w = smooth(2.9, 2.0, dr)
        z = z * (1.0 - in_w) + np.maximum(ring_z0, base + .10) * in_w
        dir_n = dv / np.maximum(dr, 1e-6)[:, None]
        windward = np.clip(-(dir_n @ WIND), 0.0, 1.0) ** 1.6
        drift_ring = .32 * np.exp(-((dr - 3.05) / 1.10) ** 2) * windward
        z = z + drift_ring * em
        # nebka sand mounds + tapering leeward SSW sand tails under every balancon bush (ref 07!)
        for bx, by, br, bh, bsd in BALANCON:
            q = xy - np.array([bx, by])
            s_along = q @ WIND
            s_across = q @ W_PERP
            tail_w = np.where(s_along > 0, br * (1.05 - .14 * np.clip(s_along / (br * 3.0), 0, 1)), br * 1.05)
            d_core = np.hypot(s_across / (br * 1.25), np.minimum(s_along, 0.0) / (br * 1.15))
            d_tail = np.hypot(s_across / np.maximum(tail_w, .3), np.maximum(s_along, 0.0) / (br * 3.2))
            mound = np.where(s_along >= 0, np.exp(-(d_tail ** 2) * 1.45), np.exp(-(d_core ** 2) * 1.55))
            z = z + (.36 * (br / 1.25)) * mound * em * clear_road
        # smooth roadbed cushion underneath FV-104 (always strictly above base + .06!)
        road_w = smooth(4.4, 3.0, d_road)
        z_road_base = base + .075 * em
        z = z * (1.0 - road_w) + z_road_base * road_w
        # absolute guarantee: DUNESAND never dips below underlying coarse planet.glb mesh anywhere inside P1!
        return np.maximum(z, base + .065 * em + .018)

    # ------------------------------------------------ 2. CREAM-WHITE WIND-RIPPLED DUNE SAND MESH (DUNESAND)
    xs = np.arange(X0, X1 + .01, .48); ys = np.arange(Y0, Y1 + .01, .48)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    XY = np.c_[X.ravel(), Y.ravel()]; Z = dune_z(XY).reshape(X.shape)
    P_s = np.stack([X, Y, Z], -1)
    # orient UVs strictly perpendicular to NNE trade wind!
    u_w = X * W_PERP[0] + Y * W_PERP[1]; v_w = X * WIND[0] + Y * WIND[1]
    UV_s = np.stack([u_w, v_w], -1)
    def dune_tint(Q):
        z = Q[:, 2]; p = Q[:, :2]
        n1 = fbm(np.c_[p * .16, np.full(len(Q), 2.1)], 3, 14)
        n2 = fbm(np.c_[p * .65, np.full(len(Q), 5.4)], 3, 15)
        # pale cream-white Corralejo dune sand (#f3e7cc) warming slightly toward golden beach sand at the water's edge
        coast_g = smooth(SEA + 1.4, SEA + .20, z)[:, None]
        c_dry = np.array(hexc('#f3e7cc')[:3])[None] * (.96 + .045 * n1 + .025 * n2)[:, None]
        c_shore = np.array(hexc('#ebd4a2')[:3])[None] * (.95 + .05 * n1)[:, None]
        c = c_dry * (1.0 - coast_g) + c_shore * coast_g
        # subtle warm ochre-tan footprints/footpath leading from FV-104 to the ring entrance
        trail = np.array([[4.6, -23.5], [8.8, -23.8], [12.4, -24.5], [14.1, -23.4]])
        dt = L.poly_dist(p, trail); tr = smooth(1.05, .25, dt)[:, None] * .06
        c = c * (1.0 - tr) + np.array(hexc('#d9c298')[:3])[None] * tr
        # glossy wet swash sand near shoreline stored in tint alpha
        wet = smooth(SEA + .46, SEA + .02, z)
        return np.c_[np.clip(c, 0, 1), np.clip(wet, 0, 1)]
    sand_g = grid(P_s, 'DUNESAND', dune_tint(P_s.reshape(-1, 3)).reshape(P_s.shape[:2] + (4,)), UV_s)
    keep = (Z[:-1, :-1] > SEA - .32) | (Z[1:, 1:] > SEA - .32)
    keep_faces(sand_g, keep); g.merge(sand_g)
    # walkable collider for the entire P1 dune sheet (stride 2 -> ~0.96 m resolution, smooth footsteps)
    sc = Geo(); P2 = P_s[::2, ::2]; sc.merge(grid(P2, 'DUNESAND', WHITE)); col_mesh(sk, 'col_sand_p1_dune', sc)

    # ------------------------------------------------ 3. FV-104 BLACK VOLCANIC ASPHALT ROAD + MARKINGS + SAND TONGUES + POSTS (refs 05, 06)
    rp3 = np.c_[road_pts, np.zeros(len(road_pts))]
    tang = unit(np.gradient(rp3, axis=0)); side_r = np.cross(np.array([0, 0, 1.0]), tang)[:, :2]
    # road cross-section: 6.8 m wide asphalt crowned +3.2 cm at center, bevelled smoothly -2 cm into sandy shoulders
    offs = np.array([-3.65, -3.40, -2.2, 0.0, 2.2, 3.40, 3.65])
    crowns = np.array([-.022, .014, .026, .034, .026, .014, -.022])
    P_rd = np.empty((len(road_pts), len(offs), 3))
    for j, (of, dz) in enumerate(zip(offs, crowns)):
        xy_j = road_pts + side_r * of
        P_rd[:, j, :2] = xy_j; P_rd[:, j, 2] = dune_z(xy_j) + dz
    def asph_t(Q, offs_grid):
        n1 = fbm(np.c_[Q[:, :2] * .35, np.full(len(Q), 8.2)], 3, 21)
        # dark volcanic charcoal asphalt with subtle paler tyre tracks & pale windblown sand dusting on shoulders!
        c = np.array(hexc('#35373b')[:3])[None] * (.92 + .12 * n1)[:, None]
        # subtle tire wear polish along ±1.6 m lanes
        wear = np.exp(-((np.abs(offs_grid) - 1.55) / .55) ** 2)[:, None]
        c = c * (1.0 + .08 * wear)
        # windblown pale cream dune sand creeping onto the asphalt edges (refs 05, 06)
        edge_sand = smooth(2.55, 3.55, np.abs(offs_grid)) * np.clip(.52 + .65 * fbm(np.c_[Q[:, :2] * .28, np.full(len(Q), 11.4)], 3, 22), 0, 1)
        c = c * (1.0 - .82 * edge_sand[:, None]) + np.array(hexc('#e8d8b5')[:3])[None] * (.82 * edge_sand[:, None])
        return np.c_[np.clip(c, 0, 1), np.clip(.18 + .30 * edge_sand, 0, .6)]
    OG = np.broadcast_to(offs[None, :], P_rd.shape[:2])
    rd_g = grid(P_rd, 'ASPHALT', asph_t(P_rd.reshape(-1, 3), OG.ravel()).reshape(P_rd.shape[:2] + (4,)), P_rd[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    g.merge(rd_g); col_mesh(sk, 'col_stone_p1_fv104', rd_g)

    # painted white edge stripes (+3.05 m, -3.05 m) and dashed centerline along FV-104 (refs 05, 06)
    paint_c = hexc('#e6e3da', .14)
    def road_stripe(i0, i1, of_c, hw):
        sub_p = road_pts[i0:i1]; sub_s = side_r[i0:i1]
        if len(sub_p) < 2: return
        Pr = np.empty((len(sub_p), 2, 3))
        for j, d_ in enumerate((-hw, hw)):
            xy_ = sub_p + sub_s * (of_c + d_)
            Pr[:, j, :2] = xy_; Pr[:, j, 2] = dune_z(xy_) + float(np.interp(of_c + d_, offs, crowns)) + .006
        g.merge(grid(Pr, 'STONE', paint_c, 'arc').facing(np.array([0, 0, 1.0])))
    for sgn in (-1, 1): road_stripe(1, len(road_pts) - 1, sgn * 3.05, .062)
    # dashed center stripe (2.5 m painted, 2.5 m gap)
    s_arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(road_pts, axis=0), axis=1))]
    idx_s = 2
    while idx_s < len(road_pts) - 4:
        i_end = min(len(road_pts) - 2, idx_s + 5)
        road_stripe(idx_s, i_end, 0.0, .055)
        idx_s += 10

    # iconic bold "FV-104" painted directly on the dark asphalt as crisp individual white traffic-paint strokes (ZERO grey rectangle border!, ref 05!)
    rects = signs.rects()
    st_i = int(np.argmin(np.abs(road_pts[:, 1] - (-27.0))))
    st_c = road_pts[st_i] + side_r[st_i] * (-1.52)               # right (east) northbound lane
    st_t = tang[st_i, :2]; st_e = -side_r[st_i]                  # st_e = East (+X across lane), st_t = North (+Y along road)
    def road_paint_seg(p0_2d, p1_2d, sw=.058):
        """Flat painted white traffic-line segment directly on the asphalt surface (u across lane, v along road)."""
        a = st_c + st_e * p0_2d[0] + st_t * p0_2d[1]
        b = st_c + st_e * p1_2d[0] + st_t * p1_2d[1]
        d_ = b - a; L_ = float(np.linalg.norm(d_))
        if L_ < 1e-4: return
        n_ = np.array([-d_[1], d_[0]]) / L_
        q = np.array([a - n_ * sw, a + n_ * sw, b + n_ * sw, b - n_ * sw])
        qz = dune_z(q) + .035
        g.add(np.c_[q, qz], [[0, 3, 2, 1]], 'STONE', paint_c)
    # Draw crisp elongated road-stencil "FV-104" (total width 1.68 m across lane, height 1.25 m along lane)
    w_ch, h_ch = .23, 1.15; x_cur = -.78; sw_ = .044
    def draw_ch(cx, ch_):
        l, r, b, m, t = cx - w_ch * .5, cx + w_ch * .5, -h_ch * .5, 0.0, h_ch * .5
        if ch_ == 'F':
            road_paint_seg((l, b), (l, t), sw_); road_paint_seg((l - sw_, t), (r, t), sw_); road_paint_seg((l - sw_, m + .04), (cx + w_ch * .36, m + .04), sw_)
        elif ch_ == 'V':
            road_paint_seg((l, t), (cx, b), sw_); road_paint_seg((r, t), (cx, b), sw_)
        elif ch_ == '-':
            road_paint_seg((l + .03, m), (r - .03, m), sw_)
        elif ch_ == '1':
            road_paint_seg((cx, b), (cx, t), sw_); road_paint_seg((l + .02, t - .22), (cx, t), sw_); road_paint_seg((l + .02, b), (r - .02, b), sw_)
        elif ch_ == '0':
            road_paint_seg((l, b), (l, t), sw_); road_paint_seg((r, b), (r, t), sw_); road_paint_seg((l - sw_, t), (r + sw_, t), sw_); road_paint_seg((l - sw_, b), (r + sw_, b), sw_)
        elif ch_ == '4':
            road_paint_seg((r, b), (r, t), sw_); road_paint_seg((l, m - .04), (l, t), sw_); road_paint_seg((l - sw_, m - .04), (r + sw_, m - .04), sw_)
    for k_, ch_ in enumerate('FV-104'):
        draw_ch(x_cur + k_ * .31, ch_)

    # delicate windblown cream sand drift tongues licking softly onto the eastern road edge (ref 06)
    for k, (yt, pen, lw) in enumerate(((-34.5, .95, 4.2), (-22.0, .75, 3.6), (-13.5, 1.05, 4.8))):
        i_r = int(np.argmin(np.abs(road_pts[:, 1] - yt)))
        rc = road_pts[i_r]; sr = side_r[i_r]; tr = tang[i_r, :2]
        # patch from outside edge (-4.2 m east) inward across the asphalt edge
        us = np.linspace(-lw * .5, lw * .5, 9); vs = np.linspace(-4.2, -3.4 + pen, 6)
        Ut, Vt = np.meshgrid(us, vs, indexing='ij')
        px = rc[0] + tr[0] * Ut + sr[0] * Vt; py = rc[1] + tr[1] * Ut + sr[1] * Vt
        pxy = np.c_[px.ravel(), py.ravel()]
        env = np.cos(np.pi * Ut / lw) ** 1.4 * smooth(-3.4 + pen, -3.6, Vt)
        pz = (dune_z(pxy).reshape(Ut.shape)) + .018 + .042 * env
        Pt = np.stack([px, py, pz], -1)
        g.merge(grid(Pt, 'DUNESAND', hexc('#f2e6ca', .0), np.stack([px * W_PERP[0] + py * W_PERP[1], px * WIND[0] + py * WIND[1]], -1)).facing(np.array([0, 0, 1.0])))

    # weathered dark-timber roadside posts every ~4.0 m on both shoulders of FV-104 (ref 05!)
    post_idx = np.arange(3, len(road_pts) - 2, 8)
    for ki, idx_p in enumerate(post_idx):
        for sg in (-1, 1):
            px, py = road_pts[idx_p] + side_r[idx_p] * (sg * 4.45)
            # leave a welcoming 4.5 m trail opening on the east shoulder near y=-23.5 for the path to their stone ring!
            if sg < 0 and -25.6 < py < -21.2: continue
            pz = float(dune_z([[px, py]])[0])
            pm = T(px, py, pz) @ Rz(float(rng.uniform(0, TAU))) @ Rx(float(rng.normal(0, .035))) @ Ry(float(rng.normal(0, .035)))
            g.merge(PC.dune_post(seed=400 + ki * 2 + (sg > 0)), pm)

    # rustic weathered cedar Parque Natural trail signpost beside the trail entrance to their stone ring
    sg_x, sg_y = 5.4, -22.2; sg_z = float(dune_z([[sg_x, sg_y]])[0]) - .04
    g.merge(PC.dune_signpost(rects['parque_dune'], seed=55), T(sg_x, sg_y, sg_z) @ Rz(math.radians(-68)))
    sk.col.append(dict(kind='hull', name='hull_wood_p1_cartello_nocam', pts=apply(T(sg_x, sg_y, sg_z + .75), np.array([[a * .65, b * .25, e * .8] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]))))

    # ------------------------------------------------ 4. THEIR 5 x 5 m VOLCANIC DRY-STONE RING (15, -21) (ref 07!)
    rg_geo, rg_cols = PC.stone_ring(
        seed=11, r_in=2.12, r_out=2.72, h=1.06, open_deg=200.0, open_half=32.0,
        h_fn=lambda dx, dy: float(dune_z([[RING_C[0] + dx, RING_C[1] + dy]])[0]),
    )
    g.merge(rg_geo, T(RING_C[0], RING_C[1], 0.0))
    for j, pts in enumerate(rg_cols):
        sk.col.append(dict(kind='hull', name=f'hull_stone_p1_anello_{j}', pts=pts + np.array([RING_C[0], RING_C[1], 0.0])))
    # sun-bleached driftwood sitting log + 2 flat basalt stepping/seat stones tucked cosily inside the sheltered NNE arc
    dw_xy = RING_C + np.array([.45, .85]); dw_z = float(dune_z([dw_xy])[0]) - .015
    g.merge(PC.driftwood(seed=77, L=1.35, r=.105), T(dw_xy[0], dw_xy[1], dw_z) @ Rz(math.radians(-26)))
    for k, (ox, oy, rr) in enumerate(((-.85, .55, .28), (-.20, -2.55, .22), (.95, -2.35, .18))):
        sx, sy = RING_C[0] + ox, RING_C[1] + oy; sz = float(dune_z([[sx, sy]])[0]) - .03
        g.merge(PC.rock_lo(880 + k, rr, .38, sub=2), T(sx, sy, sz) @ Rz(float(rng.uniform(0, TAU))))

    # ------------------------------------------------ 5. DUNE FLORA (GPU-instanced balancon on nebka mounds, uvilla, aulaga, sea-grass)
    for bx, by, br, bh, bsd in BALANCON:
        bz = float(dune_z([[bx, by]])[0]) - .05
        add_plant(sk, PLC.balancon_bush(seed=bsd, r=br, h=bh, wind_dir=WIND), T(bx, by, bz))
    for ux, uy, ur, uh, usd in UVILLA:
        uz = float(dune_z([[ux, uy]])[0]) - .03
        add_plant(sk, PLC.uvilla_clump(seed=usd, r=ur, h=uh), T(ux, uy, uz))
    for ax, ay, ar, ah, asd in AULAGA:
        az = float(dune_z([[ax, ay]])[0]) - .03
        add_plant(sk, PLC.aulaga_shrub(seed=asd, r=ar, h=ah), T(ax, ay, az))
    # coastal dune sea-grass tufts clustered naturally along nebka tails, road edges & dune troughs
    tuft_pts = []
    for k in range(72):
        tx = float(rng.uniform(X0 + 1.5, 34.0)); ty = float(rng.uniform(Y0 + 1.5, Y1 - 1.5))
        if L.poly_dist([[tx, ty]], road_pts)[0] < 4.1: continue
        if np.hypot(tx - RING_C[0], ty - RING_C[1]) < 3.4: continue
        tz = float(dune_z([[tx, ty]])[0])
        if tz < SEA + .55: continue
        tuft_pts.append([tx, ty, tz - .02])
    # add extra tufts right behind the nebka mounds along the wind shadow
    for bx, by, br, bh, bsd in BALANCON:
        for j in range(3):
            p_t = np.array([bx, by]) + WIND * (br * float(rng.uniform(.9, 2.2))) + W_PERP * float(rng.uniform(-br * .6, br * .6))
            tuft_pts.append([p_t[0], p_t[1], float(dune_z([p_t])[0]) - .02])
    if tuft_pts: add_plant(sk, PLC.dune_grass_scatter(np.array(tuft_pts), seed=91))

    # ------------------------------------------------ 6. EAST SHORE VOLCANIC BASALT SHELVES & TURQUOISE SHALLOW WATER (refs 06, 07)
    def shore_shelf(c, rx, ry, ang, amp, sd, res=.28):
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
        ((38.2, -14.5), 2.8, 3.8, .25, .30),
        ((38.8, -28.0), 3.1, 4.2, -.15, .32),
        ((35.5, -38.5), 2.6, 3.2, .45, .28),
    )):
        sh = shore_shelf(c, rx, ry, ang, amp, 500 + i); g.merge(sh); col_mesh(sk, f'col_stone_p1_lava_{i}', sh)
    for k in range(22):
        rx_ = float(rng.uniform(32.5, 39.2)); ry_ = float(rng.uniform(Y0 + 2, Y1 - 2))
        rz_ = float(dune_z([[rx_, ry_]])[0]) - .06
        if rz_ < SEA - .30: continue
        g.merge(PC.rock_lo(600 + k, float(rng.uniform(.14, .44)), .50, sub=2), T(rx_, ry_, rz_) @ Rz(float(rng.uniform(0, TAU))))

    # transparent crystal-clear turquoise SHALLOW surf along the eastern dune coast
    xs_w = np.arange(31.5, 52.01, .55); ys_w = np.arange(Y0 - 4.0, Y1 + 4.01, .55)
    Xw, Yw = np.meshgrid(xs_w, ys_w, indexing='ij'); Hw = hfn(np.c_[Xw.ravel(), Yw.ravel()]).reshape(Xw.shape)
    edge = np.maximum.reduce([smooth(47.0, 51.8, Xw), smooth(Y0, Y0 - 3.8, Yw), smooth(Y1, Y1 + 3.8, Yw)])
    fade_in = np.clip(1.0 - edge, 0.0, 1.0); dep = np.clip((WATER_Z - Hw) / 3.0, 0, 1)
    P_w = np.stack([Xw, Yw, np.full_like(Xw, WATER_Z)], -1)
    wt = np.stack([fade_in, np.zeros_like(fade_in), np.zeros_like(fade_in), dep], -1)
    wg = grid(P_w, 'SHALLOW', wt, P_w[..., :2].reshape(-1, 2))
    wet_m = Hw < WATER_Z + .10; keep_w = wet_m[:-1, :-1] | wet_m[1:, :-1] | wet_m[:-1, 1:] | wet_m[1:, 1:]
    keep_faces(wg, keep_w); g.merge(wg)

    sk.spots.update(
        ring=(float(RING_C[0]), float(RING_C[1]), float(ring_z0)),
        fv104=(float(road_pts[len(road_pts) // 2, 0]), float(road_pts[len(road_pts) // 2, 1]), float(dune_z([road_pts[len(road_pts) // 2]])[0])),
        dune_crest=(21.5, -21.0, float(dune_z([[21.5, -21.0]])[0])),
        shore=(35.5, -21.0, float(dune_z([[35.5, -21.0]])[0])),
    )
    return sk
