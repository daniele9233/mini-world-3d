# -*- coding: utf-8 -*-
"""Portion P4 of Corralejo (docs/PROMPT_CORRALEJO.md): FULL Av. Maritima seafront (~105 m promenade from Old Port
to Paseo Sur), preserving the approved P3 Fogalera hero sample (x = -26.5..-9.6) in full and extending it seamlessly:
- West North Front: El Pescador 2-story restaurant, cobalt waterfront dining pergola with glass balustrade, granite slabs.
- Old Port Breakwater (C_HARBOUR): stone/concrete quay pier, basalt armor boulders, mooring bollards & hawsers,
  and 2 moored fishing boats.
- Approved P3 Hero Section: Fogalera, warm stone apron, dressed terrace, bullnose stairs, blue ramp, boat, bikes, gulls.
- East North Front: iconic 3D white CORRALEJO letters on the seawall (ref. 03), Av. del Carmen junction plaza with
  Canarian Date Palm, courtyard pergola terrace fronting the P5 Tapas Oscar block cleanly.
- NE Cove Bend: La Lonja coastal pavilion & cobalt dining pergola, cove stone staircase, beached Hobie catamaran (ref. 04),
  second rowing boat, Canarian Date Palms, volcanic reef shelves.
- East Promenade facing Isla de Lobos: Mirador Lobos (3-story) & Casa del Mare (2-story) Canarian seafront houses,
  continuous running-bond granite promenade, seafront benches, tall blue lamps, bikes, palms, east beach stair.
- Extended golden BEACHSAND coves, porous LAVA shelves, and transparent turquoise SHALLOW sea wrapping the full bay.
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py.
References (only looked at): riferimenti/luoghi/corralejo/03, 04, 10."""
import math
import numpy as np
from .core import *
from .canario import canario
from . import town as TN, arch as A, planet as PL, planet_layout as L, props_canarie as PC, plants_canarie as PLC, signs
from .props_util import light, rng_, smooth, col, rbox, mulc
from .lungomare import (
    h_analytic, rect_grid, tint_noise, keep_faces, tris_of, col_mesh, col_box, add_plant, put_prop,
    running_slabs, COPING_T, STEP_T, SLAB_PAL, APRON_PAL, GERA_COLS, SEA, WATER_Z,
)

YW = 52.45                    # north sea wall outer face
YH = 46.4                     # north house front line
XW0, XN1 = -33.2, 11.4        # north promenade west & east limits
YC_WALL = 46.85               # NE cove sea wall Y (x = 15.4 .. 26.8)
XE_WALL = 29.75               # east sea wall outer face (y = 5.8 .. 42.0)
XE_HOUSE = 23.8               # east promenade house front line
YE0 = 5.8                     # south limit of east promenade (meets Paseo Sur)

STEPS = (-15.9, -13.1); RISE, RUN, NST = .158, .30, 6
RAMP_TOP, RAMP_LAND, RAMP_BOT, RAMP_W = -23.6, -22.4, -16.15, 1.35

def _clean_awning(PR, width, depth, stripes, drop=.23, seed=12, slope=21.0, stripe_w=.18):
    """PR.awning with crisp white painted coastal roller cassette & outward-facing valance normals (zero orange/teal tint)."""
    aw_raw = PR.awning(width=width, depth=depth, stripes=stripes, drop=drop, seed=seed, slope=slope, stripe_w=stripe_w, frame='#242830', box='#f2f0ea')
    aw = Geo()
    for Vb, Fb, UVb, Mb, Tb in zip(*aw_raw.arrays_blocks()):
        mat0 = str(Mb[0]) if len(Mb) else ''
        if mat0 == 'IRON' and Vb[:, 2].mean() > -0.17:
            aw.add(Vb, Fb, 'PAINTMETAL', hexc('#f2f0ea', .03), UVb)
        elif mat0 == 'FABRIC':
            fn_ = face_normals(Vb, Fb)
            if abs(fn_[:, 1]).mean() > 0.7 and fn_[:, 1].mean() > 0:
                tri = Fb[:, 3] < 0; Fb = Fb.copy(); UVb = UVb.copy()
                Fb[~tri] = Fb[~tri][:, ::-1]; UVb[~tri] = UVb[~tri][:, ::-1]
                Fb[tri, :3] = Fb[tri][:, [2, 1, 0]]; UVb[tri, :3] = UVb[tri][:, [2, 1, 0]]
            aw.add(Vb, Fb, 'FABRIC', Tb, UVb)
        else:
            aw.add(Vb, Fb, mat0, Tb, UVb)
    return aw

def _wall_t(Q):
    z = Q[:, 2]; n = fbm(np.c_[Q[:, 0] * .45 + Q[:, 1] * .35, Q[:, 2] * .9, np.full(len(Q), 3.0)], 3, 5)
    c = np.array(hexc('#ece5d6')[:3])[None] * (.93 + .075 * n)[:, None]
    wet = smooth(-.32, -1.05, z)[:, None]; c = c * (1 - .38 * wet) * (1 - wet * np.array([.0, .035, .10]))
    return np.c_[np.clip(c, 0, 1), np.clip(.12 + .18 * wet[:, 0] + .06 * np.abs(n), 0.06, .36)]

def _seawall_seg(p0, p1, z0=-1.75, z1=.01, step=.85):
    """Vertical weathered Canarian lime-plaster sea wall ribbon from 2D p0 to p1 (facing LEFT of travel p0->p1 = sea side)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0))
    n = max(3, int(round(L_ / step)) + 1); ts = np.linspace(0, 1, n); zs = np.linspace(z0, z1, 7)
    d = unit(p1 - p0); out_n = np.array([-d[1], d[0], 0.0])
    P_ = np.stack([np.c_[np.full(len(zs), p0[0] + (p1[0] - p0[0]) * t), np.full(len(zs), p0[1] + (p1[1] - p0[1]) * t), zs] for t in ts], 0)
    return grid(P_, 'WHITEWASH', _wall_t(P_.reshape(-1, 3)).reshape(P_.shape[:2] + (4,)), 'arc').facing(out_n)

def _coping_run(g, sk, p0, p1, rng, name_tag, step=.95, w=.56, h=.092):
    """Individual bevelled coastal concrete coping blocks (STONE) along 2D line p0->p1 (centerline offset 0.22 m inland)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0))
    if L_ < .25: return
    d = (p1 - p0) / L_; a = math.atan2(d[1], d[0]); nc = max(1, int(round(L_ / step)))
    es = np.linspace(0, L_, nc + 1)
    for s0, s1 in zip(es[:-1], es[1:]):
        mid = p0 + d * ((s0 + s1) * .5)
        g.merge(rbox(s1 - s0 - .008, w, h, .016, 'STONE', jitter(rng, COPING_T, .022, .006)), T(mid[0], mid[1], .026) @ Rz(a))
    mid_all = (p0 + p1) * .5
    col_box(sk, f'hull_stone_p4_cop_{name_tag}', (mid_all[0], mid_all[1], -.9), (L_, w + .04, 1.9), a)

def _open_steps(g, sk, rng, origin, yaw_deg, width, nst=6, rise=.158, run=.30, name='steps', handrail_side=1):
    """Open-air bullnose coastal stone staircase with subdivided whitewashed cheek walls, smooth concrete cheek caps
    and slim cobalt handrail (zero black Cycles occlusion on risers or cheek ends!).
    Local frame: origin = top-centre at wall line, stairs descend along +Y_local, width along X_local."""
    M = T(origin[0], origin[1], 0.0) @ Rz(math.radians(yaw_deg))
    sg = Geo(); hw = width * .5
    for k in range(1, nst + 1):
        zt = -k * rise; y0 = (k - 1) * run; y1 = k * run
        sg.merge(box(width - .01, y1 - y0 - .014, zt + 1.56, 'STONE', STEP_T, 0.0), T(0, (y0 + y1) / 2 - .007, (zt - 1.62) / 2))
        z_hi = zt - .0445; z_lo = (zt - rise - .24) if k == nst else (zt - rise + .001)
        sg.merge(rbox(width, y1 - y0, max(z_hi - z_lo, .04), .006, 'STONE', jitter(rng, STEP_T, .032, .008), (0, (y0 + y1) / 2, (z_lo + z_hi) / 2), sub=(4, 1, 4 if k == nst else 3)))
        sg.merge(rbox(width + .01, y1 - y0 + .035, .046, .012, 'STONE', jitter(rng, hexc('#e0dcd2', .16), .022, .006), (0, (y0 + y1) / 2 + .012, zt - .021)))
        # collider hull per step
        pts_s = np.array([[a * hw, (y0 if b < 0 else y1), (zt if e > 0 else -1.6)] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)])
        sk.col.append(dict(kind='hull', name=f'hull_stone_p4_{name}_{k}', pts=apply(M, pts_s)))
    yend = nst * run; cy0, cy1 = 0.0, yend + .14; zc0, zc1 = .268, -nst * rise + .132
    cheek_2d = [(cy0, -1.6), (cy1, -1.6), (cy1, zc1), (cy0, zc0)]
    for x in (-hw - .11, hw + .11):
        ys_c = np.linspace(cy0, cy1, 9); zs_f = np.linspace(0.0, 1.0, 7); zt_y = np.interp(ys_c, [cy0, cy1], [zc0, zc1])
        for side in (-1, 1):
            xx = x + side * .11
            Ps = np.stack([np.c_[np.full(len(zs_f), xx), np.full(len(zs_f), yy), -1.48 + (zt_ + 1.48) * zs_f] for yy, zt_ in zip(ys_c, zt_y)], 0)
            sg.merge(grid(Ps, 'WHITEWASH', _wall_t(Ps.reshape(-1, 3)).reshape(Ps.shape[:2] + (4,)), 'arc').facing(np.array([float(side), 0, 0])))
        xs_f = np.linspace(x - .11, x + .11, 3); z_end = np.array([-1.48, -1.18, -1.04, -.94, -.86, zc1])
        Pf = np.stack([np.c_[np.full(len(z_end), xx), np.full(len(z_end), cy1), z_end] for xx in xs_f], 0)
        sg.merge(grid(Pf, 'WHITEWASH', _wall_t(Pf.reshape(-1, 3)).reshape(Pf.shape[:2] + (4,)), 'arc').facing(np.array([0, 1.0, 0])))
        cp_ = np.array([[x, cy0 - .02, zc0 + .028], [x, cy1 + .02, zc1 + .028]])
        sg.merge(PC.rail_bar(cp_, .25, .052, 'STONE', COPING_T))
        pts_c = np.array([[x + s * .12, y, z] for s in (-1, 1) for y, z in cheek_2d])
        sk.col.append(dict(kind='hull', name=f'hull_stone_p4_{name}_ch_{int(x > 0)}', pts=apply(M, pts_c)))
    hx = handrail_side * (hw + .11)
    sg.merge(PC.pipe_rail(np.array([[hx, .12, zc0 + .052], [hx, yend - .04, zc1 + .075]]), rng, h=.78, every=.95, r=.018, tint=PC.BLUE))
    g.merge(sg, M)

def _slabs_poly(x0, x1, y0, y1, rng, keep_fn=None, sx=.74, sy=.50, apron_fn=None):
    """Bevelled running-bond granite slabs over [x0,x1]x[y0,y1], optionally filtered by keep_fn(cx, cy) for angled corners."""
    ny = max(1, int(round((y1 - y0) / sy))); dy = (y1 - y0) / ny
    rects = []
    for j in range(ny):
        ya, yb = y0 + j * dy, y0 + (j + 1) * dy; stag = (sx * .5) if (j % 2) else 0.0
        xs = [x0]; x = x0 + (sx - stag if stag else sx)
        while x < x1 - .14: xs.append(x); x += sx
        xs.append(x1)
        for xa, xb in zip(xs[:-1], xs[1:]):
            if xb - xa <= .06: continue
            cx_, cy_ = (xa + xb) * .5, (ya + yb) * .5
            if keep_fn is not None and not keep_fn(cx_, cy_): continue
            rects.append((xa, xb, ya, yb))
    if not rects: return Geo()
    R = np.array(rects, float); n = len(R); joint = .0060; h = .038; bev = .0075
    cx = (R[:, 0] + R[:, 1]) / 2; cy = (R[:, 2] + R[:, 3]) / 2
    hx = np.maximum((R[:, 1] - R[:, 0]) / 2 - joint / 2, .015); hy = np.maximum((R[:, 3] - R[:, 2]) / 2 - joint / 2, .015)
    zc = .0035 * fbm(np.c_[cx * .28, cy * .28, np.zeros(n)], 3, 21) + rng.normal(0, .0016, n)
    gx = rng.normal(0, .0028, n); gy = rng.normal(0, .0028, n)
    b = np.minimum(bev, np.minimum(hx, hy) * .35)
    c4 = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)
    def ring(rx, ry, dz):
        px = cx[:, None] + c4[None, :, 0] * rx[:, None]; py = cy[:, None] + c4[None, :, 1] * ry[:, None]
        pz = zc[:, None] + dz + (px - cx[:, None]) * gx[:, None] + (py - cy[:, None]) * gy[:, None]
        return np.stack([px, py, pz], -1)
    V = np.concatenate([ring(hx, hy, -h), ring(hx, hy, -bev * .85), ring(hx - b, hy - b, 0.0)], 1)
    i = np.arange(4); k = (i + 1) % 4
    F_one = np.concatenate([np.stack([i, k, 4 + k, 4 + i], 1), np.stack([4 + i, 4 + k, 8 + k, 8 + i], 1), np.array([[8, 9, 10, 11]])])
    FF = (F_one[None] + (np.arange(n) * 12)[:, None, None]).reshape(-1, 4)
    pal_s = np.array(SLAB_PAL)[:, :3]; pal_a = np.array(APRON_PAL)[:, :3]
    cs = pal_s[rng.integers(len(pal_s), size=n)]; ca = pal_a[rng.integers(len(pal_a), size=n)]
    is_ap = apron_fn(cx, cy) if apron_fn is not None else np.zeros(n, bool)
    col_ = np.where(is_ap[:, None], ca, cs)
    pat = fbm(np.c_[cx * .22, cy * .22, np.full(n, 4.1)], 3, 25)
    col_ = col_ * (1 + rng.normal(0, .048, (n, 1)) + .075 * pat[:, None]) * (1 + rng.normal(0, .009, (n, 3)))
    t = np.empty((n, 12, 4)); t[..., :3] = np.clip(col_, .04, 1)[:, None]; t[..., 3] = .14
    t[:, :4, :3] *= .78; t[:, 4:8, :3] *= .90; t[:, :4, 3] = .42; t[:, 4:8, 3] = .26
    uo = rng.uniform(0, 6, (n, 1, 2)); uv_v = V[..., :2] + uo
    return Geo().add(V.reshape(-1, 3), FF, 'SLABS', t.reshape(-1, 4), uv_v.reshape(-1, 2)[FF])

def build(hfn=None, seed=7):
    """Returns the Sink for FULL Av. Maritima (P4 including approved P3) in local Corralejo coordinates."""
    from . import props as PR, plants as P
    hfn = hfn or (lambda xy: h_analytic(xy)); rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    rects = signs.rects()
    bed = lambda P_: tint_noise(hexc('#696259', .5), P_, .08, .5, 2, .55)

    # ------------------------------------------------ 1. PROMENADE DECK (full ~105 m granite slabs + mortar sub-sheet)
    # exact seawall perimeter polygon (CCW? Walked from west -> north -> NE bend -> east -> south!)
    # Seaward wall points (outer face):
    W_PTS = np.array([
        [XW0, YW],          # 0: west end north front (-33.2, 52.45)
        [XN1, YW],          # 1: east end north front (11.4, 52.45)
        [15.4, YC_WALL],    # 2: NE cove corner (15.4, 46.85)
        [26.8, YC_WALL],    # 3: NE point north (26.8, 46.85)
        [XE_WALL, 42.0],    # 4: NE point east (29.75, 42.0)
        [XE_WALL, YE0],     # 5: south end east front (29.75, 5.8)
    ])
    # mortar bed + smooth walkable deck colliders across all promenade segments
    pav_col = Geo()
    # A. Approved P3 core slabs (exact 0.66 x 0.44 rhythm & warm Fogalera apron!)
    for r in ((XW0, XN1, YH, 51.95), (-24.2, -22.5, 38.4, YH), (-13.0, -9.6, 38.4, YH), (-9.6, -2.4, 45.2, YH),
              (RAMP_TOP - .05, RAMP_LAND + .05, 51.95, YW), (-16.0, -13.05, 51.95, YW)):
        g.merge(rect_grid(*r, -.010, 'SOIL', bed, step=.9))
        pav_col.merge(rect_grid(*r, 0.0, 'SLABS', bed, step=1.2))
    # Approved P3 exact strip (-26.5 .. -9.6)
    g.merge(running_slabs(-26.5, -9.6, YH, 51.95, rng, sx=.66, sy=.44, apron_y=YH + 1.75))
    g.merge(running_slabs(-24.2, -22.5, 38.4, YH, rng, sx=.62, sy=.44))
    g.merge(running_slabs(-13.0, -9.6, 38.4, YH, rng, sx=.62, sy=.44))
    g.merge(running_slabs(RAMP_TOP - .05, RAMP_LAND + .05, 51.95, YW, rng, sx=.58, sy=.48))
    g.merge(running_slabs(-16.0, -13.05, 51.95, YW, rng, sx=.60, sy=.48))
    # West north extension (-33.2 .. -26.5) + East north extension (-9.6 .. 11.4) + Av. del Carmen junction plaza
    g.merge(running_slabs(XW0, -26.5, YH, 51.95, rng, sx=.72, sy=.48, apron_y=YH + 1.65))
    g.merge(running_slabs(-9.6, XN1, YH, 51.95, rng, sx=.74, sy=.48, apron_y=YH + 1.45))
    g.merge(running_slabs(-9.6, -2.4, 45.2, YH, rng, sx=.74, sy=.48))
    # B. NE Cove Bend deck (x = 9.0 .. 29.25, y = 42.0 .. 52.25, completely covering the bend with ZERO gaps!)
    def inside_bend(cx_, cy_):
        ok1 = (cy_ <= 52.30 - (52.30 - 46.62) * np.clip((cx_ - 11.4) / 4.0, 0, 1))
        ok2 = (cy_ <= 46.62 - (46.62 - 41.95) * np.clip((cx_ - 26.6) / 2.9, 0, 1))
        return ok1 & ok2 & (cx_ <= 29.30)
    g.merge(_slabs_poly(11.2, 29.30, 42.0, 52.15, rng, keep_fn=inside_bend, sx=.72, sy=.48, apron_fn=lambda cx_, cy_: cy_ < 43.4))
    g.merge(running_slabs(9.0, 11.4, 42.0, YH, rng, sx=.72, sy=.48))
    bend_poly_bed = np.array([[9.0, 42.0], [29.35, 42.0], [26.75, 46.65], [15.4, 46.65], [11.4, 52.25], [9.0, 52.25]])
    fb_ = earclip(bend_poly_bed)
    g.add(np.c_[bend_poly_bed, np.full(len(bend_poly_bed), -.006)], fb_, 'SLABS', hexc('#7c7a76', .22))
    pav_col.add(np.c_[bend_poly_bed, np.zeros(len(bend_poly_bed))], fb_, 'SLABS', WHITE)
    # flush stone apron strips along both diagonal seawall borders so zero jagged slab edge is ever exposed
    g.merge(PC.rail_bar(np.array([[11.35, 51.80, -.010], [15.35, 46.25, -.010]]), .62, .024, 'STONE', hexc('#8e8b85', .22)))
    g.merge(PC.rail_bar(np.array([[26.65, 46.25, -.010], [29.15, 41.95, -.010]]), .62, .024, 'STONE', hexc('#8e8b85', .22)))
    # C. East Promenade (split cleanly around the downhill beach street arrival y = 21.2..28.6 from ALE-HOP!)
    for r in ((XE_HOUSE, 29.25, YE0, 21.2), (XE_HOUSE, 29.25, 28.6, 42.0), (19.2, XE_HOUSE, 39.2, 42.0), (22.5, XE_HOUSE, 32.5, 39.2)):
        g.merge(rect_grid(*r, -.010, 'SOIL', bed, step=1.0))
        pav_col.merge(rect_grid(*r, 0.0, 'SLABS', bed, step=1.4))
    g.merge(_slabs_poly(XE_HOUSE, 29.25, YE0, 21.2, rng, sx=.52, sy=.76, apron_fn=lambda cx_, cy_: cx_ < XE_HOUSE + 1.65))
    g.merge(_slabs_poly(XE_HOUSE, 29.25, 28.6, 42.0, rng, sx=.52, sy=.76, apron_fn=lambda cx_, cy_: cx_ < XE_HOUSE + 1.65))
    g.merge(_slabs_poly(19.2, XE_HOUSE, 39.2, 42.0, rng, sx=.68, sy=.52))
    g.merge(_slabs_poly(22.5, XE_HOUSE, 32.5, 39.2, rng, sx=.68, sy=.52))
    # side transition skirts at west & south ends where P4 meets P0
    for xy0, xy1, nrm_ in (
        ((XW0, 38.4), (XW0, YW), (-1, 0, 0)),
        ((XE_HOUSE, YE0), (XE_WALL, YE0), (0, -1, 0)),
    ):
        ts_ = np.linspace(0, 1, 14)
        Psk = np.array([[[xy0[0] + (xy1[0] - xy0[0]) * t, xy0[1] + (xy1[1] - xy0[1]) * t, 0.0],
                         [xy0[0] + (xy1[0] - xy0[0]) * t, xy0[1] + (xy1[1] - xy0[1]) * t, -.32]] for t in ts_])
        g.merge(grid(Psk, 'SLABS', hexc('#767471', .25), 'arc').facing(np.array(nrm_, float)))
    col_mesh(sk, 'col_stone_p4_paseo', pav_col)
    # flush cast-iron drainage grates spaced along the full promenade
    for gx_, gy_, yaw_ in ((-29.5, 51.45, 0), (-21.25, 51.45, 0), (-14.55, 51.45, 0), (-4.0, 51.45, 0), (5.5, 51.45, 0), (21.5, 45.85, 0), (28.75, 29.0, 90), (28.75, 14.5, 90)):
        g.merge(PR.drain_grate(seed=int(abs(gx_ * 13 + gy_ * 7))), T(gx_, gy_, -.004) @ Rz(math.radians(yaw_)))

    # ------------------------------------------------ 2. CONTINUOUS WHITEWASHED SEA WALL & SMOOTH CONCRETE COPING
    # sea wall runs around all 5 outer segments (remember: left of travel p0->p1 is sea side -> walk W -> N -> E -> S!)
    # Check left normal of (p1 - p0): for (-33.2, 52.45) -> (11.4, 52.45), d = (+1, 0), left = (0, +1) = NORTH (sea)!
    # For (29.75, 42.0) -> (29.75, 5.8), d = (0, -1), left = (+1, 0) = EAST (sea)! PERFECT!
    for i in range(len(W_PTS) - 1):
        if i == 4:
            # Open the east seawall cleanly across y = 22.85..26.95 for the wide downhill beach stairs from ALE-HOP!
            g.merge(_seawall_seg(W_PTS[4], [XE_WALL, 26.95]))
            g.merge(_seawall_seg([XE_WALL, 26.95], [XE_WALL, 22.85], z0=-1.75, z1=-.20))
            g.merge(_seawall_seg([XE_WALL, 22.85], W_PTS[5]))
        else:
            g.merge(_seawall_seg(W_PTS[i], W_PTS[i + 1]))
    # coping runs along north wall (leaving clean openings for ramp & P3 stairs)
    for a, b, tg in ((XW0, RAMP_TOP - .05, 'nw'), (RAMP_LAND + .05, -16.0, 'nm'), (-13.05, XN1, 'ne')):
        _coping_run(g, sk, (a, 52.23), (b, 52.23), rng, tg)
    # diagonal NE cove coping (11.4, 52.23) -> (15.4, 46.63)
    _coping_run(g, sk, (11.4, 52.23), (15.4, 46.63), rng, 'diag1')
    # cove front coping (15.4..19.5) and (22.3..26.7) leaving opening for cove stairs at x = 19.6..22.2
    _coping_run(g, sk, (15.4, 46.63), (19.5, 46.63), rng, 'covew')
    _coping_run(g, sk, (22.3, 46.63), (26.7, 46.63), rng, 'covee')
    # NE point diagonal coping (26.7, 46.63) -> (29.52, 42.0)
    _coping_run(g, sk, (26.7, 46.63), (29.52, 42.0), rng, 'diag2')
    # east seafront coping (opening wide across y = 21.3..28.5 for the downhill beach street arrival from ALE-HOP!)
    _coping_run(g, sk, (29.52, 42.0), (29.52, 28.60), rng, 'eastn')
    _coping_run(g, sk, (29.52, 21.25), (29.52, YE0), rng, 'easts')

    # ------------------------------------------------ 3. CONTINUOUS CANARIAN WHITE & COBALT RAILING + 3D CORRALEJO LETTERS
    east_p3_posts = np.zeros((0, 3)); east_lobos_posts = np.zeros((0, 3))
    rail_runs = [
        # north front west of ramp, ramp-to-stairs, stairs-to-CORRALEJO, CORRALEJO-to-bend
        ([(XW0 + .22, 52.23, .072), (RAMP_TOP - .14, 52.23, .072)], 'rnw', ''),
        ([(RAMP_LAND + .16, 52.23, .072), (-16.12, 52.23, .072)], 'rnm', ''),
        ([(-12.88, 52.23, .072), (-9.05, 52.23, .072)], 'rnp3', 'p3'),       # capture post for P3 seagull!
        ([(-2.10, 52.23, .072), (11.25, 52.23, .072)], 'rne', ''),
        # NE diagonal + cove west + cove east + NE point diagonal
        ([(11.45, 52.16, .072), (15.35, 46.68, .072)], 'rdiag1', ''),
        ([(15.55, 46.63, .072), (19.38, 46.63, .072)], 'rcovew', ''),
        ([(22.42, 46.63, .072), (26.62, 46.63, .072)], 'rcovee', ''),
        ([(26.75, 46.55, .072), (29.52, 42.05, .072)], 'rdiag2', ''),
        # east oceanfront north & south of the wide beach street arrival (y = 21.3..28.5)
        ([(29.52, 41.85, .072), (29.52, 28.72, .072)], 'reastn', 'lobos'),
        ([(29.52, 21.12, .072), (29.52, YE0 + .22, .072)], 'reasts', ''),
    ]
    for pts_r, tag, keep_posts in rail_runs:
        arr = np.array(pts_r, float)
        rg, posts_ = PC.railing_canaria(arr, rng, 1.95)
        if keep_posts == 'p3': east_p3_posts = posts_
        elif keep_posts == 'lobos': east_lobos_posts = posts_
        g.merge(rg)
        d_ = arr[1, :2] - arr[0, :2]; L_ = float(np.linalg.norm(d_)); mid = (arr[0, :2] + arr[1, :2]) * .5; ang = math.atan2(d_[1], d_[0])
        col_box(sk, f'hull_stone_p4_ringhiera_nocam_{tag}', (mid[0], mid[1], .60), (L_ + .22, .26, 1.12), ang)

    # ICONIC 3D WHITE "CORRALEJO" LETTERS ON THE SEAWALL (x = -5.58, y = 52.23, ref. 03!) + subtle warm blue-hour uplights
    g.merge(PC.corralejo_letters(h=.98, depth=.22, w=6.10), T(-5.58, 52.23, .072))
    for ux_ in (-7.6, -5.6, -3.6):
        sk.lights.append(light((ux_, 51.78, .28), 10.0, (1.0, .86, .66), .06))
    col_box(sk, 'hull_stone_p4_corralejo_letters', (-5.58, 52.23, .62), (6.55, .44, 1.24))

    # Ramp outer railing (approved P3)
    xe = RAMP_BOT - .16
    rp = np.array([
        [RAMP_TOP + .06, YW + .14, .06],
        [RAMP_TOP + .06, YW + RAMP_W - .08, .06],
        [RAMP_LAND, YW + RAMP_W - .08, .06],
        [xe, YW + RAMP_W - .08, float(np.interp(xe, sorted([RAMP_BOT, RAMP_LAND]), [0.06, -.89] if RAMP_LAND < RAMP_BOT else [-.89, 0.06]))],
    ])
    rg_ramp, _ = PC.railing_canaria(rp, rng, 1.85, h=.95, post=.18, rails=(.84, .44), rail_h=.095); g.merge(rg_ramp)
    for i in range(len(rp) - 1):
        sk.col.append(dict(kind='hull', name=f'hull_stone_p4_ringhiera_nocam_rampa{i}', pts=np.array([q + [0, s, dz] for q in rp[i:i + 2] for s in (-.11, .11) for dz in (-.35, 1.1)])))

    # ------------------------------------------------ 4. THREE BEACH STAIRCASES & BLUE BEACH RAMP
    cx_p3 = (STEPS[0] + STEPS[1]) * .5; yend = YW + NST * RUN
    # 4a. Approved P3 spiaggetta stairs
    _open_steps(g, sk, rng, (cx_p3, YW), 0.0, STEPS[1] - STEPS[0], NST, RISE, RUN, 'gradino_p3', handrail_side=1)
    # 4b. NE Cove beach stairs (descending +Y into cove at x = 20.9)
    _open_steps(g, sk, rng, (20.9, YC_WALL), 0.0, 2.55, 5, .165, .30, 'gradino_cove', handrail_side=1)
    # 4c. Broad East Spiaggetta Beach Arrival & Wide Golden Beach (Playa de Corralejo Viejo, strada.mp4 f_025, f_028!)
    def east_beach_z(X_, Y_):
        """Wide golden sandy beach shelf extending ~13.5 m east from the seawall (dry sand x = 29.6..43.2 -> turquoise surf!)."""
        X_ = np.atleast_1d(np.asarray(X_, float)); Y_ = np.atleast_1d(np.asarray(Y_, float))
        sh = X_.shape
        y_env = smooth(5.2, 12.5, Y_) * smooth(43.2, 35.5, Y_)
        w_shore = 9.0 + 4.8 * y_env
        t = np.clip((X_ - 29.65) / np.maximum(w_shore, 1.0), 0.0, 1.5)
        z_shelf = -.92 - .68 * (t ** 1.15) - .55 * smooth(1.0, 1.45, t)
        rip = .028 * fbm(np.c_[X_.ravel() * .25, Y_.ravel() * .18, np.full(X_.size, 6.4)], 3, 28).reshape(sh)
        z_b = z_shelf + rip * smooth(1.2, .2, t)
        base = hfn(np.c_[X_.ravel(), Y_.ravel()]).reshape(sh)
        blend = y_env * smooth(49.5, 44.5, X_) * smooth(29.2, 29.8, X_)
        return np.maximum(base + .035, base * (1.0 - blend) + z_b * blend)

    # Clean warm sandy-stone arrival landing covering x = 28.6..29.85 at z = -0.02 m (ZERO dark-green sliver at top of steps!)
    g.merge(rbox(1.30, 7.30, .16, .012, 'STONE', hexc('#d9c9b0', .20), (29.20, 25.0, -.09)))
    col_box(sk, 'col_stone_p4_landing_east', (29.20, 25.0, -.09), (1.35, 7.35, .18))
    # Broad 4.2 m white-cheek beach staircase descending from z = -0.02 m cleanly onto dry golden sand (z = -0.92 m!)
    M_eb = T(XE_WALL, 24.9, -.02) @ Rz(math.radians(-90.0))
    eg_b = Geo(); hw_b = 2.08
    for k in range(1, 6):
        zt = -k * .182; y0_ = (k - 1) * .36; y1_ = k * .36
        eg_b.merge(rbox(hw_b * 2, y1_ - y0_ + .02, .19, .012, 'STONE', jitter(rng, hexc('#e6dfd2', .16), .02, .005), (0, (y0_ + y1_) * .5, zt - .095)))
        pts_s = np.array([[a * hw_b, (y0_ if b < 0 else y1_), (zt if e > 0 else -1.5)] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)])
        sk.col.append(dict(kind='hull', name=f'hull_stone_p4_gradino_east_{k}', pts=apply(M_eb, pts_s)))
    # Crisp low white cheek walls framing the wide beach steps (strada.mp4 f_025!)
    for sx_ in (-hw_b - .12, hw_b + .12):
        eg_b.merge(rbox(.22, 1.95, 1.15, .014, 'WHITEWASH', hexc('#f4f2ec', .03), (sx_, .92, -.46)))
    g.merge(eg_b, M_eb)

    # 14 Sunlit Cream-White Beach Umbrellas + 28 Sun-Loungers + Wooden Beach Kiosk Hut on the wide golden East Beach! (strada.mp4 f_025, f_028!)
    parasols_east = [
        # Row 1 (upper dry beach, leaving wide sandy path straight down from stairs at y = 23.5..26.5!)
        (33.2, 13.0), (33.2, 16.5), (33.2, 20.0), (33.2, 28.2), (33.2, 31.6), (33.2, 35.0),
        # Row 2 (mid golden sand)
        (36.6, 14.5), (36.6, 18.2), (36.6, 21.8), (36.6, 27.6), (36.6, 31.2), (36.6, 34.8),
        # Row 3 (front row near turquoise surf)
        (39.6, 19.6), (39.6, 29.8),
    ]
    towel_cols = ('#2a84c8', '#e65844', '#f0c444', '#3ca078', '#e888a0')
    for pi_, (px_, py_) in enumerate(parasols_east):
        pz_ = float(east_beach_z([px_], [py_])[0])
        if pz_ < SEA + .10: continue
        # Piazza-grade 12-rib scalloped coastal beach umbrella with wooden ribs, brass ferrule & natural pole
        stripe_c = '#ebe1cb' if pi_ % 2 == 0 else '#dce6ec'
        g.merge(PC.beach_umbrella(seed=400 + pi_, r=1.24, h=2.04, ribs=12, col_hex='#f7eedb', stripe_hex=stripe_c),
                T(px_, py_, pz_ - .03) @ Rz(float(rng.uniform(0, TAU))))
        # Pair of Piazza-grade slatted coastal sun-loungers with reclined backrests, bolsters & draped striped towels!
        for li_, dy_ in enumerate((-.56, .56)):
            lz_ = float(east_beach_z([px_ - .12], [py_ + dy_])[0])
            lm_ = T(px_ - .12, py_ + dy_, lz_ - .015) @ Rz(float(rng.uniform(-.07, .07)))
            tw_c = towel_cols[(pi_ + li_) % len(towel_cols)] if (pi_ + li_) % 2 == 0 else None
            g.merge(PC.sun_lounger(seed=450 + pi_ * 3 + li_, frame_hex='#f4f1ea', cushion_hex='#eae2cf', towel_hex=tw_c), lm_)
        col_box(sk, f'hull_wood_p4_ombr_e_nocam_{pi_}', (px_, py_, pz_ + .6), (1.75, 1.75, 1.2))
    # Piazza-grade Canarian slatted driftwood beach chiringuito kiosk with pitched reed roof, counter, stools & surfboards!
    kx_, ky_ = 33.4, 22.4; kz_ = float(east_beach_z([kx_], [ky_])[0])
    put_prop(sk, PC.beach_chiringuito(seed=44), T(kx_, ky_, kz_ - .03), 'facade')
    g.merge(PR.chalkboard(seed=440), T(kx_ - 1.25, ky_ + 1.15, float(east_beach_z([kx_ - 1.25], [ky_ + 1.15])[0]) - .01) @ Rz(math.radians(-32)))
    col_box(sk, 'hull_wood_p4_kiosk_spiaggia', (kx_, ky_, kz_ + .85), (1.65, 2.05, 1.80))

    # Approved P3 blue beach ramp with smooth concrete outer curb
    prof = [(RAMP_BOT, -1.6), (RAMP_TOP, -1.6), (RAMP_TOP, 0.0), (RAMP_LAND, 0.0), (RAMP_BOT, -.95)]; ry = YW + RAMP_W / 2
    g.merge(extrude(prof, RAMP_W, 'WHITEWASH', hexc('#f2f0ea', .03), .012), T(0, ry, 0))
    top_r = np.array([(RAMP_TOP, 0.0), (RAMP_LAND, 0.0)] + [(x, -.95 * (x - RAMP_LAND) / (RAMP_BOT - RAMP_LAND)) for x in np.linspace(RAMP_LAND, RAMP_BOT, 15)[1:]])
    g.merge(PC.rail_bar(np.c_[top_r[:, 0], np.full(len(top_r), YW + RAMP_W - .08), top_r[:, 1] + .035], .16, .085, 'STONE', COPING_T))
    P_r = np.stack([np.stack([[x, y, z + .007] for y in (YW + .02, YW + RAMP_W - .16)]) for x, z in top_r])
    def ramp_t(Q):
        sd_ = smooth(RAMP_BOT - 2.2, RAMP_BOT, Q[:, 0])[:, None]; n = fbm(Q * .8, 3, 17)[:, None]
        c = np.array(PC.BLUE_RAMP[:3])[None] * (.96 + .06 * n)
        c = c * (1 - .32 * sd_) + np.array(hexc('#e2cba0')[:3]) * (.32 * sd_)
        return np.c_[np.clip(c, 0, 1), np.full(len(Q), .05)]
    rt = grid(P_r, 'PAINTMETAL', ramp_t(P_r.reshape(-1, 3)).reshape(P_r.shape[:2] + (4,)), P_r[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    g.merge(rt); col_mesh(sk, 'col_stone_p4_rampa', rt)

    # ------------------------------------------------ 5. OLD PORT STONE BREAKWATER & 2 STEEL LATTICE HARBOUR CRANES (ref. 04)
    hb_pts = resample(np.c_[np.asarray(L.C_HARBOUR_AUTHOR, float), np.zeros(len(L.C_HARBOUR_AUTHOR))], step=1.4)
    # massive chamfered stone-block masonry pier quay (BLOCKS + coping cap + wooden quay fenders + pier-head beacon!)
    hb_prof = np.array([(-2.25, -2.6), (2.25, -2.6), (2.15, .82), (-2.15, .82)])
    g.merge(sweep(hb_prof, hb_pts, 'BLOCKS', hexc('#c6bfb0', .28), caps=True))
    g.merge(sweep(np.array([(-2.24, .78), (2.24, .78), (2.24, .94), (-2.24, .94)]), hb_pts, 'STONE', hexc('#dfd8ca', .20), caps=True))
    # low weathered stone safety parapet along outer NW ocean edge
    t_hb = unit(np.gradient(hb_pts, axis=0)); s_hb = np.cross(np.array([0, 0, 1.0]), t_hb)
    g.merge(PC.rail_bar(hb_pts + s_hb * 1.85 + [0, 0, 1.15], .42, .52, 'WHITEWASH', hexc('#e8e2d4', .14)))
    # Vertical timber harbour fenders along inner calm basin face
    for idx_f in range(2, len(hb_pts) - 1, 2):
        fp = hb_pts[idx_f] - s_hb[idx_f] * 2.22
        g.merge(rbox(.18, .18, 2.25, .016, 'WOOD', hexc('#584434', .34), (fp[0], fp[1], -.30)))
    # Harbour pier-head green/amber coastal navigation beacon at tip of breakwater!
    tip_p = hb_pts[-1]
    g.merge(rbox(.68, .68, .95, .022, 'WHITEWASH', hexc('#eee8dc', .10), (tip_p[0], tip_p[1], 1.38)))
    g.merge(rbox(.74, .74, .12, .012, 'STONE', hexc('#d8d0c0', .20), (tip_p[0], tip_p[1], 1.88)))
    put_prop(sk, PC.lamp_tall(seed=99, h=2.45, power=1.15), T(tip_p[0], tip_p[1], 1.92), 'street')
    # basalt rip-rap armor boulders along outer breakwater toe
    for k in range(28):
        idx_h = int(rng.integers(1, len(hb_pts) - 1))
        bp = hb_pts[idx_h] + s_hb[idx_h] * float(rng.uniform(2.1, 3.6)) + t_hb[idx_h] * float(rng.uniform(-.7, .7))
        g.merge(PC.rock_lo(710 + k, float(rng.uniform(.65, 1.25)), .58, sub=1), T(bp[0], bp[1], SEA + float(rng.uniform(.1, .7))) @ Rz(float(rng.uniform(0, TAU))))
    # 5 heavy cast-iron mooring bollards along the inner harbour quay
    for idx_b in (2, 6, 10, 14, 18):
        if idx_b < len(hb_pts):
            bp = hb_pts[idx_b] - s_hb[idx_b] * 1.45
            g.merge(PC.harbour_bollard(seed=80 + idx_b), T(bp[0], bp[1], .92) @ Rz(float(rng.uniform(0, TAU))))
    # 2 moored fishing boats floating gently inside the calm Old Port basin
    g.merge(PC.boat(seed=14, L=3.8, B=1.45, D=.56), T(-34.2, 67.8, WATER_Z - .14) @ Rz(math.radians(32)))
    g.merge(PC.boat(seed=15, L=3.4, B=1.32, D=.52), T(-39.5, 62.5, WATER_Z - .14) @ Rz(math.radians(82)))

    # ------------------------------------------------ 6. GOLDEN BEACH SAND, VOLCANIC LAVA SHELVES & TURQUOISE SHALLOW WATER
    def sand_t(Q):
        z = Q[:, 2]; p = Q * [1, 1, 0]; n1 = fbm(p * .45, 4, 11); n2 = fbm(p * 1.8 + 5, 3, 12); n3 = fbm(np.c_[Q[:, 0] * .24, Q[:, 1] * 1.5, np.zeros(len(Q))], 3, 13)
        c = np.array(hexc('#efd8a4')[:3])[None] * (.95 + .06 * n1 + .03 * n2)[:, None]
        w1 = smooth(.10, .38, n3 * .55 + n2 * .45) * smooth(SEA + .08, SEA + .18, z) * smooth(SEA + .52, SEA + .34, z)
        wr = np.clip(w1 * .52, 0, .55)[:, None]
        c = c * (1 - wr) + np.array(hexc('#5c4c38')[:3])[None] * wr
        wet = smooth(SEA + .44, SEA + .03, z) * (1 - .45 * wr[:, 0])
        return np.c_[np.clip(c, 0, 1), np.clip(wet, 0, 1)]

    # 6a. Extended north bay spiaggetta & cove sand (x = -34.5 .. 27.5, y = 46.7 .. 63.0, strictly outside the promenade!)
    xs_s = np.arange(-34.5, 27.6, .34); ys_s = np.arange(46.7, 63.2, .34); X, Y = np.meshgrid(xs_s, ys_s, indexing='ij')
    Z = (hfn(np.c_[X.ravel(), Y.ravel()]) + .038).reshape(X.shape)
    # sea-wall line Y_wall(X): 52.45 for x<=11.4, sloping to 46.85 at x=15.4, then 46.85
    Y_wall = np.where(X <= 11.4, YW, np.where(X <= 15.4, YW - (YW - YC_WALL) * (X - 11.4) / 4.0, YC_WALL))
    wall_drift = .14 * smooth(1.45, 0.0, np.maximum(Y - Y_wall, 0.0)) * (.6 + .4 * fbm(np.c_[X.ravel() * .35, Y.ravel() * .35, np.zeros(X.size)], 2, 19).reshape(X.shape))
    not_steps = (1.0 - smooth(1.9, 1.3, np.abs(X - cx_p3)) * smooth(yend + .3, yend - .3, Y)) * (1.0 - smooth(1.8, 1.2, np.abs(X - 20.9)) * smooth(YC_WALL + 1.8, YC_WALL + .6, Y))
    Z = Z + wall_drift * not_steps + .018 * fbm(np.c_[X.ravel() * .4, Y.ravel() * .4, np.full(X.size, 2.0)], 3, 18).reshape(X.shape)
    P_s = np.stack([X, Y, Z], -1); sand_n = grid(P_s, 'BEACHSAND', sand_t(P_s.reshape(-1, 3)).reshape(P_s.shape[:2] + (4,)), P_s[..., :2].reshape(-1, 2))
    out_prom = (Y[:-1, :-1] > Y_wall[:-1, :-1] - .15) | (Y[1:, 1:] > Y_wall[1:, 1:] - .15)
    keep_s = out_prom & ((Z[:-1, :-1] > SEA - .30) | (Z[1:, 1:] > SEA - .30))
    keep_faces(sand_n, keep_s); g.merge(sand_n)
    sc = Geo(); P2 = P_s[::2, ::2]; sc.merge(grid(P2, 'BEACHSAND', WHITE)); col_mesh(sk, 'col_sand_p4_spiaggia_n', sc)

    # 6b. Wide Golden East Beach (Playa de Corralejo Viejo, x = 29.6 .. 48.5, y = 5.2 .. 43.2, strada.mp4 f_025, f_028!)
    xs_e = np.arange(29.6, 48.6, .42); ys_e = np.arange(5.2, 43.3, .42); Xe, Ye = np.meshgrid(xs_e, ys_e, indexing='ij')
    Ze = east_beach_z(Xe, Ye)
    P_se = np.stack([Xe, Ye, Ze], -1); sand_e = grid(P_se, 'BEACHSAND', sand_t(P_se.reshape(-1, 3)).reshape(P_se.shape[:2] + (4,)), P_se[..., :2].reshape(-1, 2))
    keep_se = (Ze[:-1, :-1] > SEA - .45) | (Ze[1:, 1:] > SEA - .45)
    keep_faces(sand_e, keep_se); g.merge(sand_e)
    sce = Geo(); sce.merge(grid(P_se[::2, ::2], 'BEACHSAND', WHITE)); col_mesh(sk, 'col_sand_p4_spiaggia_e', sce)

    # 6c. Volcanic basalt lava shelves & boulders wrapping the entire Av. Maritima coast
    def shelf(c, rx, ry, ang, amp, sd, res=.26):
        us = np.arange(-1.35 * rx, 1.35 * rx + 1e-9, res); vs = np.arange(-1.35 * ry, 1.35 * ry + 1e-9, res); U, Vv = np.meshgrid(us, vs, indexing='ij'); ca, sa = math.cos(ang), math.sin(ang)
        X_ = c[0] + U * ca - Vv * sa; Y_ = c[1] + U * sa + Vv * ca; q = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, sd * 1.0)]
        base = east_beach_z(X_, Y_) if c[0] > 35.0 else hfn(q[:, :2]).reshape(X_.shape)
        n2 = fbm(q * [1.1, 1.1, 1] + 3, 3, sd + 1).reshape(X_.shape); n3 = fbm(q * [4.5, 4.5, 1], 2, sd + 2).reshape(X_.shape); n4 = fbm(q * [11.0, 11.0, 1], 2, sd + 3).reshape(X_.shape)
        r = np.hypot(U / rx, Vv / ry) * (1 + .42 * fbm(q * [.5, .5, 1], 4, sd).reshape(X_.shape)) + .10 * n3; m = smooth(1.0, .86, r)
        lv = np.clip(.5 + .7 * n2, 0, 1); lv = np.round(lv * 3) / 3 * .65 + lv * .35
        Z_ = base - .22 + m * (.24 + amp * lv) + m * (.055 * n3 + .025 * n4); P_ = np.stack([X_, Y_, Z_], -1)
        c0 = np.array(PC.LAVA_T[:3]); wet = smooth(SEA + .14, SEA - .02, Z_)[..., None]
        tn = c0[None, None] * (.86 + .28 * lv[..., None] + .18 * n3[..., None])
        tn = tn * (1 - .38 * wet) + np.array(hexc('#282e20')[:3]) * .55 * wet
        gg = grid(P_, 'LAVA', np.concatenate([np.clip(tn, 0, 1), np.full(Z_.shape + (1,), .26)], -1), P_[..., :2].reshape(-1, 2))
        mk = (m[:-1, :-1] + m[1:, 1:] + m[1:, :-1] + m[:-1, 1:]) > .02
        return keep_faces(gg, mk)
    shelves = (
        ((-31.5, 56.5), 3.4, 2.8, .20, .30),   # west headland near Old Port
        ((-24.3, 57.6), 3.7, 3.1, .35, .28),   # P3 west reef
        ((-9.9, 57.2),  2.3, 2.7, -.20, .25),  # P3 east reef
        ((-20.4, 60.6), 1.6, 1.2, .80, .20),
        ((6.8, 56.8),   3.2, 2.4, -.35, .26),  # cove east headland (ref 04)
        ((27.8, 49.6),  2.8, 2.5, .45, .32),   # NE point volcanic reef
        ((43.8, 33.0),  3.2, 4.8, .12, .42),   # East beach outer volcanic reef ledge (strada.mp4 f_025, f_028!)
        ((44.0, 17.5),  3.0, 4.6, -.15, .40),  # East beach south volcanic reef ledge (strada.mp4 f_025!)
    )
    for i, (c, rx, ry, ang, amp) in enumerate(shelves):
        sh = shelf(c, rx, ry, ang, amp, 40 + i); g.merge(sh); col_mesh(sk, f'col_stone_p4_lava_{i}', sh)
    boulders = [
        (-26.8, 53.6, .52), (-25.9, 54.3, .36), (-22.6, 53.3, .28), (-21.0, 55.4, .28), (-20.2, 56.1, .22),
        (-19.6, 58.9, .32), (-17.5, 57.6, .18), (-14.9, 58.4, .20), (-12.5, 58.6, .24), (-11.6, 54.5, .28),
        (-10.5, 54.8, .38), (-9.8, 55.6, .30), (-30.2, 54.2, .46), (-3.5, 54.8, .34), (4.8, 54.4, .42),
        (11.8, 53.8, .38), (24.5, 49.4, .36), (42.0, 36.5, .48), (42.5, 29.0, .40), (42.2, 16.5, .44), (41.0, 10.5, .40),
    ]
    for i, (x, y, r) in enumerate(boulders):
        rk = PC.rock_lo(60 + i, r, .54, sub=2)
        z = (float(east_beach_z([x], [y])[0]) if (x > 29.6 and 5.2 <= y <= 43.2) else float(hfn(np.array([[x, y]]))[0])) - r * .18
        m = T(x, y, z) @ Rz(rng.uniform(0, TAU)); g.merge(rk, m)
        V_ = apply(m, rk.arrays()[0]); sk.col.append(dict(kind='hull', name=f'hull_stone_p4_sasso_{i}', pts=V_[::4]))
    for k in range(52):
        if k < 34:
            px_ = float(rng.uniform(-31.0, 24.0)); py_ = float(rng.uniform(53.0, 58.6))
            if abs(px_ - cx_p3) < 1.8 and py_ < yend + 1.0: continue
            pz_ = float(hfn(np.array([[px_, py_]]))[0]) + .018
        else:
            px_ = float(rng.uniform(30.4, 42.5)); py_ = float(rng.uniform(8.0, 40.0))
            pz_ = float(east_beach_z([px_], [py_])[0]) + .018
        if pz_ < SEA + .05: continue
        g.merge(PC.rock_lo(200 + k, float(rng.uniform(.045, .105)), .48, tint=hexc('#595249', .25), sub=1), T(px_, py_, pz_) @ Rz(rng.uniform(0, TAU)))

    # 6d. Seamless transparent turquoise SHALLOW water wrapping the ENTIRE north harbour/cove + wide East Beach!
    xs_w = np.arange(-50.0, 56.01, .85); ys_w = np.arange(3.0, 82.01, .85); Xw, Yw = np.meshgrid(xs_w, ys_w, indexing='ij')
    Hw = hfn(np.c_[Xw.ravel(), Yw.ravel()]).reshape(Xw.shape)
    in_eb = (Xw >= 29.6) & (Xw <= 49.5) & (Yw >= 5.2) & (Yw <= 43.2)
    if np.any(in_eb):
        Hw[in_eb] = np.maximum(Hw[in_eb], east_beach_z(Xw[in_eb], Yw[in_eb]))
    edge = np.maximum.reduce([smooth(-43.0, -49.5, Xw), smooth(48.0, 55.5, Xw), smooth(9.0, 3.2, Yw), smooth(75.0, 81.5, Yw)])
    fade_in = np.clip(1.0 - edge, 0.0, 1.0); dep = np.clip((WATER_Z - Hw) / 3.0, 0, 1)
    P_w = np.stack([Xw, Yw, np.full_like(Xw, WATER_Z)], -1)
    wt = np.stack([fade_in, np.zeros_like(fade_in), np.zeros_like(fade_in), dep], -1)
    wg = grid(P_w, 'SHALLOW', wt, P_w[..., :2].reshape(-1, 2))
    wet = Hw < WATER_Z + .10; keep_w = wet[:-1, :-1] | wet[1:, :-1] | wet[:-1, 1:] | wet[1:, 1:]; keep_faces(wg, keep_w); g.merge(wg)

    # ------------------------------------------------ 7. PIAZZA-GRADE CANARIAN LIME-PLASTER SEAFRONT ARCHITECTURE (5 HERO BUILDINGS!)
    WH = hexc('#f0e9db', .14)
    def can_style(bands=(3.34,), plaster_c=None, dmg=.17, sh_c=None):
        pc_ = plaster_c or WH
        return canario(dict(wallmat='PLASTER', plaster=pc_, plaster2=mulc(pc_, .95), h2=3.25, damage=dmg, band=PC.BLUE,
                    trim=hexc('#dfd6c4', .18), frame=PC.BLUE_D, door=PC.BLUE_D, shutter=sh_c or PC.BLUE,
                    sur='stone', sh='open', plinth=.52, strings=(3.32,), bands=(), string_sides=(0, 1, 2, 3)), vecchia=True)

    # --- 7a. APPROVED P3 HERO HOUSE: FOGALERA (x = -22.5 .. -13.0, y = 38.4 .. 46.4)
    Hh = 7.05; roof_flat = dict(type='flat', parapet=.58, t=.25, coping=hexc('#dfd7c8', .18))
    fac_fog = {
        0: [
            dict(t='shop', x=3.45, w=4.50, h=2.66, bays=3, doorbay=1, room='cafe', name='fogalera', trim=hexc('#dfd6c6', .16)),
            dict(t='door', x=7.35, w=1.00, h=2.26, arch=1, sur='stone', trim=PC.BLUE, name='casa_fogalera'),
            dict(t='small', x=8.75, w=.58, h=.78, z=1.26, sw=.12, lit=.28),
            dict(t='win', x=1.55, w=1.02, h=1.24, z=4.28, sw=.15, lit=.38, box=True),
            dict(t='win', x=4.70, w=1.02, h=1.24, z=4.28, sw=.15, lit=.78, box=True),
            dict(t='win', x=7.85, w=1.02, h=1.24, z=4.28, sw=.15, lit=.32, box=True),
        ],
        1: [dict(t='win', x=2.2, w=.92, h=1.12, z=4.30, sw=.14, lit=.25), dict(t='win', x=5.6, w=.92, h=1.12, z=4.30, sw=.14, lit=.42), dict(t='small', x=2.6, w=.60, h=.80, z=1.30, sw=.12, lit=.20)],
        2: [dict(t='win', x=4.7, w=.92, h=1.12, z=4.30, sw=.14)],
        3: [dict(t='door', x=1.6, w=.95, h=2.20, sur='stone', trim=PC.BLUE), dict(t='small', x=4.2, w=.60, h=.80, z=1.30, sw=.12, lit=.25), dict(t='win', x=5.8, w=.92, h=1.12, z=4.30, sw=.14, lit=.45)],
    }
    fr_fog = TN.building(sk, 'hull_stone_p4_casa_fogalera', [(-13.0, YH), (-22.5, YH), (-22.5, 38.4), (-13.0, 38.4)], Hh, can_style(), fac_fog, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=31, wob=.016)
    M0 = fr_fog[0][0]
    g.merge(_clean_awning(PR, 4.85, 1.42, ('#f4eee2', '#2f5a8a'), seed=12), M0 @ T(3.45, 0, 3.06))
    put_prop(sk, PR.string_lights(apply(M0, [[1.15, -.88, 2.46]])[0], apply(M0, [[5.75, -.88, 2.46]])[0], sag=.11, n=9, seed=41, power=.52), np.eye(4), 'string')
    put_prop(sk, PC.sign_hanging(rects['fogalera']), M0 @ T(.62, 0, 2.74), 'sign')
    g.merge(PC.sign_fascia(rects['fogalera'], w=1.48, h=.48), M0 @ T(3.45, 0, 3.49))
    put_prop(sk, PC.coastal_sconce(1, power=.85), M0 @ T(.62, 0, 2.15), 'facade')
    put_prop(sk, PC.coastal_sconce(2, power=.80), M0 @ T(6.42, 0, 2.28), 'facade')
    g.merge(PR.letterbox(seed=5, color='#1b4992'), M0 @ T(6.46, 0, 1.32))
    g.merge(PR.doormat('coir', w=.68, d=.42, seed=9), M0 @ T(7.35, -.56, .006))
    g.merge(A.downspout(9.32, Hh - .05, rng, reach=.12, tint=hexc('#e4e2dc', .12)), M0)
    g.merge(PR.cable(np.array([[.15, -.035, 3.46], [9.35, -.035, 3.46]]), r=.007), M0)
    g.merge(PC.water_tank(3), T(-20.6, 40.3, Hh - .58 + .015)); g.merge(PC.roof_vent(7), T(-15.5, 41.0, Hh - .58 + .015))
    g.merge(PC.pipe_rail(np.array([[-13.15, YH - .12, Hh + .075], [-22.35, YH - .12, Hh + .075]]), rng, h=.58))
    sk.lights += [light((-16.45, YH - 1.7, 2.38), 85.0, (1.0, .72, .42), .26), light((-15.0, YH - .65, 2.25), 32.0, (1.0, .74, .44), .22), light((-17.9, YH - .65, 2.25), 26.0, (1.0, .74, .44), .22), light((-14.6, 39.9, 5.2), 8.0, (1.0, .72, .44), .20)]

    # --- 7b. WEST BUILDING W1: EL PESCADOR (x = -33.2 .. -24.2, y = 38.4 .. 46.4, H = 6.75 m, ref. 04 foreground left!)
    Hw1 = 6.75
    fac_w1 = {
        0: [
            dict(t='shop', x=4.6, w=5.0, h=2.62, bays=3, doorbay=1, room='cafe', name='pescador', trim=hexc('#e9e5dc', .12)),
            dict(t='door', x=1.25, w=.96, h=2.24, sur='plaster', trim=PC.BLUE),
            dict(t='win', x=1.65, w=.98, h=1.20, z=4.18, sw=.14, lit=.45, box=True),
            dict(t='win', x=4.50, w=1.02, h=1.20, z=4.18, sw=.14, lit=.65, box=True),
            dict(t='win', x=7.35, w=.98, h=1.20, z=4.18, sw=.14, lit=.30, box=True),
        ],
        1: [dict(t='win', x=3.5, w=.90, h=1.10, z=4.18, sw=.14, lit=.35)],
        2: [
            dict(t='win', x=2.2, w=.96, h=1.14, z=4.18, sw=.14, lit=.30),
            dict(t='win', x=6.6, w=.96, h=1.14, z=4.18, sw=.14, lit=.38),
            dict(t='small', x=4.5, w=.64, h=.82, z=1.34, sw=.12, lit=.22),
        ],
        3: [dict(t='win', x=2.6, w=.90, h=1.10, z=4.18, sw=.14, lit=.30), dict(t='small', x=5.5, w=.60, h=.78, z=1.32, sw=.12, lit=.22)],
    }
    fr_w1 = TN.building(sk, 'hull_stone_p4_el_pescador', [(-24.2, YH), (-33.2, YH), (-33.2, 38.4), (-24.2, 38.4)], Hw1, can_style(bands=(3.28,), plaster_c=hexc('#ece4d4', .14), dmg=.19), fac_w1, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=32, wob=.016)
    Mw1 = fr_w1[0][0]
    g.merge(PC.sign_fascia(rects['pescador'], w=1.85, h=.54), Mw1 @ T(4.6, 0, 3.44))
    put_prop(sk, PC.sign_hanging(rects['pescador']), Mw1 @ T(8.15, 0, 2.70), 'sign')
    put_prop(sk, PC.coastal_sconce(3, power=.82), Mw1 @ T(.55, 0, 2.25), 'facade')
    g.merge(PC.water_tank(4), T(-30.5, 41.2, Hw1 - .58 + .015))
    g.merge(PC.pipe_rail(np.array([[-24.35, YH - .12, Hw1 + .075], [-33.05, YH - .12, Hw1 + .075]]), rng, h=.58))
    sk.lights.append(light((-28.8, YH - 1.5, 2.35), 72.0, (1.0, .74, .44), .24))
    # Cobalt waterfront pergola in front of El Pescador (ref. 04 foreground left!)
    put_prop(sk, PC.coastal_pergola(w=6.6, d=2.65, h=2.76, glass_front=True, lights=True, seed=21), T(-28.7, 47.92, .003), 'string')
    for ti, tx_ in enumerate((-30.8, -28.7, -26.6)):
        tm = T(tx_, 47.92, .003) @ Rz(float(rng.uniform(-.06, .06)))
        g.merge(PR.cafe_table_square(120 + ti, .78, .78, cloth=(ti != 1), color='#f4efe6'), tm)
        if ti == 1: put_prop(sk, PR.tableware(seed=121, z=.744, lights=True, flowers='#c42632'), tm, 'candle')
        else: g.merge(PR.wine_glass(.36), tm @ T(-.14, .10, .744)); g.merge(PR.wine_glass(.30), tm @ T(.14, -.08, .744))
        for sy_, ang_ in ((.62, 0.0), (-.60, math.pi)): g.merge(PR.bistro_chair(130 + ti * 2 + int(sy_ > 0)), T(tx_, 47.92 + sy_, .003) @ Rz(ang_))
        col_box(sk, f'hull_wood_p4_w1tab_nocam_{ti}', (tx_, 47.92, .4), (.82, .82, .8))

    # --- 7c. NORTH COURTYARD PERGOLA TERRACE (x = -0.2 .. 9.0, y = 47.0 .. 49.4, cleanly fronting P5 Tapas Oscar block)
    # weathered lime-plaster courtyard wall at y=47.08 with stone plinth, molded stone cornice & coastal crest band!
    g.merge(rbox(9.2, .26, 3.65, .016, 'WHITEWASH', hexc('#efe8d9', .06), (4.4, 47.08, 1.825), sub=(8, 1, 4)))
    g.merge(rbox(9.26, .32, .52, .014, 'STONE', hexc('#c4baa8', .26), (4.4, 47.08, .26), sub=(8, 1, 1)))
    g.merge(rbox(9.34, .34, .14, .012, 'STONE', hexc('#dfd7c8', .20), (4.4, 47.08, 3.68), sub=(8, 1, 1)))
    g.merge(rbox(9.30, .29, .09, .008, 'PAINTMETAL', PC.BLUE, (4.4, 47.08, 3.52)))
    for nx_ in (1.4, 4.4, 7.4):
        put_prop(sk, PC.coastal_sconce(10 + int(nx_), power=.72), T(nx_, 47.20, 2.28) @ Rz(math.pi), 'facade')
    put_prop(sk, PC.coastal_pergola(w=7.8, d=2.30, h=2.72, glass_front=True, lights=True, seed=22), T(4.4, 48.35, .003), 'string')
    for ti, tx_ in enumerate((1.8, 4.4, 7.0)):
        tm = T(tx_, 48.35, .003)
        g.merge(PR.cafe_table_round(140 + ti, r=.36, top='marble'), tm)
        g.merge(PR.wine_glass(.34), tm @ T(-.10, .08, .742)); g.merge(PR.candle_jar(.70), tm @ T(.06, -.04, .742))
        sk.lights.append(light((tx_ + .06, 48.31, .79), 2.0, (1.0, .72, .40), .03))
        for dx_, ang_ in ((-.58, math.pi / 2), (.58, -math.pi / 2)): g.merge(PR.bistro_chair(150 + ti * 2 + int(dx_ > 0)), T(tx_ + dx_, 48.35, .003) @ Rz(ang_))
        col_box(sk, f'hull_wood_p4_ctab_nocam_{ti}', (tx_, 48.35, .4), (.76, .76, .8))

    # --- 7d. NE COVE PAVILION & PERGOLA: LA LONJA (x = 12.2 .. 19.2, y = 38.8 .. 42.8 -> full 4.0 m depth so cafe room stays 100% enclosed!)
    Hc1 = 3.95
    fac_c1 = {
        0: [
            dict(t='shop', x=3.5, w=4.6, h=2.58, bays=3, doorbay=1, room='cafe', name='la_lonja', trim=hexc('#e9e5dc', .12)),
            dict(t='small', x=.65, w=.55, h=.74, z=1.26, sw=.10, lit=.35),
        ],
        1: [],
        2: [],
        3: [dict(t='small', x=1.6, w=.58, h=.78, z=1.30, sw=.10, lit=.25)],
    }
    fr_c1 = TN.building(sk, 'hull_stone_p4_la_lonja', [(19.2, 42.8), (12.2, 42.8), (12.2, 38.8), (19.2, 38.8)], Hc1, can_style(bands=(3.20,), plaster_c=hexc('#eee6d8', .15), dmg=.18), fac_c1, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=33, wob=.016)
    Mc1 = fr_c1[0][0]
    g.merge(PC.sign_fascia(rects['la_lonja'], w=1.82, h=.54), Mc1 @ T(3.5, 0, 3.30))
    g.merge(PC.pipe_rail(np.array([[12.35, 42.68, Hc1 + .075], [19.05, 42.68, Hc1 + .075]]), rng, h=.58))
    sk.lights.append(light((15.7, 41.2, 2.30), 68.0, (1.0, .74, .44), .24))
    # iconic cobalt-blue open cove pergola extending out along y=43.95 leaving wide promenade & cove-stair approach (ref. 04!)
    put_prop(sk, PC.coastal_pergola(w=7.2, d=2.20, h=2.74, glass_front=True, lights=True, seed=23), T(17.1, 43.95, .003), 'string')
    for ti, tx_ in enumerate((14.8, 17.1, 19.4)):
        tm = T(tx_, 43.95, .003)
        g.merge(PR.cafe_table_square(160 + ti, .76, .76, cloth=(ti == 1), color='#f4efe6'), tm)
        if ti == 1: put_prop(sk, PR.tableware(seed=161, z=.744, lights=True, flowers='#c42632'), tm, 'candle')
        else: g.merge(PR.breakfast(seed=162 + ti, z=.742), tm)
        for dx_, ang_ in ((-.66, math.pi / 2), (.66, -math.pi / 2)): g.merge(PR.wicker_chair(seed=170 + ti * 2 + int(dx_ > 0)), T(tx_ + dx_, 43.95, .003) @ Rz(ang_))
        col_box(sk, f'hull_wood_p4_ltab_nocam_{ti}', (tx_, 43.95, .4), (.80, .80, .8))
    g.merge(PC.wine_barrel(seed=24), T(21.4, 43.3, .003)); g.merge(PR.bottle(.3, seed=25), T(21.4, 43.3, .848))

    # --- 7e. (Moved Mirador Lobos out of y = 21.4..28.6 to open the authentic strada.mp4 downhill beach street from ALE-HOP to the East Beach!)
    # --- 7f. EAST PROMENADE BUILDING E2: CASA DEL MARE (x = 16.6 .. 23.8, y = 11.4 .. 20.6, 2 stories H = 6.95 m, south of beach street!)
    He2 = 6.95
    fac_e2 = {
        0: [
            dict(t='shop', x=4.6, w=4.0, h=2.58, bays=2, doorbay=0, room='cafe', name='casa_mare', trim=hexc('#e9e5dc', .12)),
            dict(t='door', x=1.5, w=.96, h=2.24, sur='plaster', trim=PC.BLUE),
            dict(t='small', x=7.8, w=.58, h=.78, z=1.28, sw=.12, lit=.28),
            dict(t='win', x=1.7, w=1.00, h=1.22, z=4.22, sw=.14, lit=.36, box=True),
            dict(t='win', x=4.6, w=1.02, h=1.22, z=4.22, sw=.14, lit=.68, box=True),
            dict(t='win', x=7.5, w=1.00, h=1.22, z=4.22, sw=.14, lit=.40, box=True),
        ],
        1: [dict(t='win', x=3.2, w=.92, h=1.12, z=4.22, sw=.14, lit=.28)],
        2: [dict(t='win', x=3.0, w=.92, h=1.12, z=4.22, sw=.14, lit=.26), dict(t='win', x=6.2, w=.92, h=1.12, z=4.22, sw=.14, lit=.30)],
        3: [dict(t='win', x=3.2, w=.92, h=1.12, z=4.22, sw=.14, lit=.32)],
    }
    fr_e2 = TN.building(sk, 'hull_stone_p4_casa_mare', [(XE_HOUSE, 11.4), (XE_HOUSE, 20.6), (16.6, 20.6), (16.6, 11.4)], He2, can_style(plaster_c=hexc('#ede5d6', .15), dmg=.18, sh_c=hexc('#48685c', .20)), fac_e2, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=35, wob=.016)
    Me2 = fr_e2[0][0]
    g.merge(_clean_awning(PR, 4.30, 1.32, ('#f4eee2', '#2f5a8a'), seed=15), Me2 @ T(4.6, 0, 3.02))
    put_prop(sk, PC.coastal_sconce(6, power=.78), Me2 @ T(.95, 0, 2.25), 'facade')
    g.merge(PC.water_tank(6), T(18.8, 14.2, He2 - .58 + .015))
    g.merge(PC.pipe_rail(np.array([[XE_HOUSE - .12, 11.55, He2 + .075], [XE_HOUSE - .12, 20.45, He2 + .075]]), rng, h=.58))
    sk.lights.append(light((XE_HOUSE - 1.4, 16.0, 2.32), 62.0, (1.0, .74, .44), .22))

    # ------------------------------------------------ 8. WINDOW BOXES, BOUGAINVILLEA, POTTED PLANTS & CANARIAN DATE PALMS (GPU-instanced!)
    for idx_a, a in enumerate(sk.anchors):
        if a['kind'] == 'sill':
            Lw = a['w'] * .92; m = a['m']
            g.merge(PR.planter_box(Lw, seed=30 + idx_a, depth=.19, height=.16), m @ T(0, 0, -.004))
            col_f = [GERA_COLS[idx_a % len(GERA_COLS)], '#f2efe8'] if idx_a != 1 else ['#c42632', '#d84558']
            add_plant(sk, P.geranium_box(Lw - .06, seed=110 + idx_a, color=col_f, cascade=.7), m @ T(0, 0, .16))

    # Lush climbing bougainvillea framing Fogalera, El Pescador, Courtyard wall, La Lonja & Casa del Mare (Piazza greenery craft!)
    f0_ops = [(o['x0'] - .14, o['x1'] + .14, o['z0'] - .20 if o['z0'] > .2 else 0, o['z1'] + .22) for o in sk.fac['hull_stone_p4_casa_fogalera'][0]['ops']] + [(.35, .92, 1.95, 3.45)]
    add_plant(sk, P.climber(1.30, 5.20, seed=412, kind='bougainvillea', obstacles=f0_ops, start_points=[.20], coverage=.38, density=.95), M0 @ T(0, -.035, 0))
    add_plant(sk, P.climber(1.40, 4.80, seed=413, kind='bougainvillea', start_points=[.25], coverage=.34, density=.85), Mw1 @ T(.20, -.035, 0))
    add_plant(sk, P.climber(1.80, 3.45, seed=415, kind='bougainvillea', start_points=[.35, 1.35], coverage=.40, density=.88), T(8.5, 47.22, 0) @ Rz(math.pi))
    add_plant(sk, P.climber(1.35, 3.55, seed=416, kind='bougainvillea', start_points=[.25], coverage=.36, density=.85), Mc1 @ T(.15, -.035, 0))
    add_plant(sk, P.climber(1.45, 5.10, seed=417, kind='bougainvillea', start_points=[.25], coverage=.34, density=.85), Me2 @ T(.20, -.035, 0))
    # Overhead warm coastal festoon Edison string lights draping across Av. del Carmen junction & NE Cove corner!
    put_prop(sk, PR.string_lights(np.array([-13.0, 46.5, 4.45]), np.array([-1.2, 51.3, 4.55]), sag=.42, n=13, seed=418, power=.72), np.eye(4), 'string')
    put_prop(sk, PR.string_lights(np.array([9.0, 47.1, 3.70]), np.array([17.2, 46.0, 4.40]), sag=.35, n=10, seed=419, power=.72), np.eye(4), 'string')

    # 7 HERO CANARIAN DATE PALMS (Phoenix canariensis!) framing Av. Maritima & the beach street arrival (strada.mp4 f_024, f_028!)
    palms_plan = [
        (-10.85, 47.85, 6.4, .06, .98, 701),    # Av. del Carmen junction east of Fogalera
        (10.35,  49.85, 7.1, .08, 1.06, 702),   # NE cove entrance (framing La Lonja cleanly!)
        (24.90,  43.40, 6.8, .07, 1.04, 703),   # NE point overlooking bay & catamaran (ref. 04!)
        (27.95,  37.20, 6.2, .06, .96, 704),    # east promenade north (Calle Iglesia corner)
        (28.10,  29.55, 7.4, .07, 1.08, 705),   # beach street arrival north hero palm (strada.mp4 f_024, f_028!)
        (28.10,  20.15, 7.0, .06, 1.04, 707),   # beach street arrival south hero palm (strada.mp4 f_020!)
        (27.95,  11.40, 6.5, .07, 1.00, 706),   # east promenade south (Paseo Sur corner)
    ]
    for k, (px_, py_, ph_, pln, psc, psd) in enumerate(palms_plan):
        g.merge(PC.palm_planter(r=.92, h=.40, seed=psd), T(px_, py_, .002))
        add_plant(sk, PLC.canarian_palm(seed=psd, h=ph_, lean=pln, crown_scale=psc), T(px_, py_, .32))
        col_box(sk, f'hull_stone_p4_palma_{k}', (px_, py_, 1.2), (1.75, 1.75, 2.4))

    # Potted coastal agaves, aloe, rosemary & geraniums (P3 + full P4 storefronts)
    pots_plan = [
        (-13.38, 46.88, 'orcio', .52, lambda: P.agave_or_aloe(seed=501, kind='agave', r=.36)),
        (-19.58, 46.85, 'classic', .42, lambda: P.geranium(seed=502, color='#c42632', cascade=True, r=.18)),
        (-21.12, 46.84, 'bell', .38, lambda: P.agave_or_aloe(seed=503, kind='aloe', r=.28)),
        (-22.15, 46.86, 'classic', .44, lambda: P.agave_or_aloe(seed=504, kind='aloe', r=.30)),
        (-24.65, 46.86, 'orcio', .48, lambda: P.agave_or_aloe(seed=505, kind='agave', r=.34)),
        (-32.65, 46.86, 'classic', .44, lambda: P.geranium(seed=506, color='#d84558', cascade=True, r=.18)),
        (0.25,   47.55, 'orcio', .50, lambda: P.agave_or_aloe(seed=507, kind='agave', r=.35)),
        (12.65,  42.85, 'classic', .44, lambda: P.agave_or_aloe(seed=508, kind='aloe', r=.30)),
        (24.30,  19.80, 'classic', .44, lambda: P.geranium(seed=511, color='#c42632', cascade=True, r=.18)),
        (24.30,  12.10, 'orcio', .48, lambda: P.agave_or_aloe(seed=512, kind='agave', r=.34)),
    ]
    for k, (px_, py_, kd, sz, pl_fn) in enumerate(pots_plan):
        g.merge(PR.terracotta_pot(kd, size=sz, seed=610 + k), T(px_, py_, .004))
        sh = PR.pot_info(kd, sz)['soil_z'] + .004
        add_plant(sk, pl_fn(), T(px_, py_, sh) @ Rz(rng.uniform(0, TAU)))
        col_box(sk, f'hull_stone_p4_vaso_nocam_{k}', (px_, py_, sh * .5), (sz * .9, sz * .9, sh))

    # ------------------------------------------------ 9. APPROVED P3 FOGALERA TERRACE (preserved 100%!)
    t1 = T(-15.35, 48.12, .003) @ Rz(.04)
    g.merge(PR.cafe_table_square(90, .80, .80, cloth=True, color='#f3ede2'), t1)
    put_prop(sk, PR.tableware(seed=71, z=.744, lights=True, flowers='#c42632'), t1, 'candle')
    col_box(sk, 'hull_wood_p4_tavolo_nocam_0', (-15.35, 48.12, .4), (.82, .82, .8))
    for sx_, sy_, ang in ((-.68, .05, math.pi / 2 - .16), (.68, -.04, -math.pi / 2 + .14)):
        g.merge(PR.wicker_chair(seed=95 + int(sx_ > 0)), T(-15.35 + sx_, 48.12 + sy_, .003) @ Rz(ang))
    t2 = T(-17.45, 48.20, .003) @ Rz(-.05)
    g.merge(PR.cafe_table_square(91, .78, .78, cloth=False), t2); g.merge(PR.breakfast(seed=72, z=.742), t2 @ Rz(.4))
    col_box(sk, 'hull_wood_p4_tavolo_nocam_1', (-17.45, 48.20, .4), (.80, .80, .8))
    for s, yy in ((0, 48.82), (math.pi, 47.54)): g.merge(PR.bistro_chair(98 + int(s > 0)), T(-17.45 + rng.uniform(-.06, .06), yy, .003) @ Rz(s + rng.uniform(-.18, .18)))
    t3 = T(-19.25, 47.88, .003)
    g.merge(PR.cafe_table_round(92, r=.35, top='marble'), t3)
    g.merge(PR.wine_glass(.40), t3 @ T(-.12, .08, .742)); g.merge(PR.wine_glass(.32), t3 @ T(.14, -.07, .742)); g.merge(PR.candle_jar(.75), t3 @ T(.01, .02, .742))
    sk.lights.append(light((-19.24, 47.90, .79), 2.0, (1.0, .70, .38), .03))
    col_box(sk, 'hull_wood_p4_tavolo_nocam_2', (-19.25, 47.88, .4), (.74, .74, .8))
    for ang, dx, dy in ((.35, -.15, .58), (math.pi - .25, .18, -.56)): g.merge(PR.bistro_chair(102 + int(dx > 0)), T(-19.25 + dx, 47.88 + dy, .003) @ Rz(ang))
    bm_ = T(-13.68, 47.55, .003)
    g.merge(PC.wine_barrel(seed=14), bm_); col_box(sk, 'hull_wood_p4_botte_nocam', (-13.68, 47.55, .44), (.64, .64, .88))
    g.merge(PR.bottle(.30, seed=19), bm_ @ T(-.06, .04, .845)); g.merge(PR.wine_glass(.35), bm_ @ T(.09, -.05, .845)); g.merge(PR.wine_glass(.28), bm_ @ T(.05, .10, .845))
    g.merge(PR.chalkboard(seed=7), T(-14.12, 48.68, .003) @ Rz(math.radians(146)))
    col_box(sk, 'hull_wood_p4_lavagna_nocam', (-14.12, 48.68, .48), (.56, .46, .96))

    # ------------------------------------------------ 10. PROMENADE STREET LIFE: LAMPS, BENCHES, BIKES, BINS, BOATS, CATAMARAN, GULLS
    lamps = [
        (-31.8, 51.56), (-24.6, 51.56), (-12.35, 51.56), (-1.2, 51.56), (9.8, 51.56),
        (17.2, 46.05), (25.6, 45.85), (28.85, 34.8), (28.85, 29.0), (28.85, 14.2),
    ]
    for i, (lx_, ly_) in enumerate(lamps):
        put_prop(sk, PC.lamp_tall(80 + i), T(lx_, ly_, .002), 'street')
        col_box(sk, f'hull_stone_p4_lampione_nocam_{i}', (lx_, ly_, 2.4), (.34, .34, 4.8))

    # Coastal teak-and-cobalt seafront benches facing the ocean & Isla de Lobos
    benches = [
        (-28.8, 51.42, 0.0), (1.8, 51.42, 0.0), (6.5, 51.42, 0.0),
        (28.58, 31.2, -90.0), (28.58, 18.2, -90.0), (28.58, 8.6, -90.0),
    ]
    for i, (bx_, by_, byaw) in enumerate(benches):
        g.merge(PC.seafront_bench(seed=50 + i), T(bx_, by_, .003) @ Rz(math.radians(byaw)))
        col_box(sk, f'hull_wood_p4_panchina_nocam_{i}', (bx_, by_, .45), (1.68, .64, .90), math.radians(byaw))

    # Vintage bicycles leaned along the white-and-blue seafront railing (ref. 04!)
    bikes = [
        (-19.95, 51.78, '#3d637a', .06, .17, True),
        (-17.85, 51.78, '#a83c34', -.08, .19, False),
        (3.85,   51.78, '#4e7a5e', .05, .18, True),
        (29.02,  30.4,  '#c26e32', -math.pi / 2 + .06, .18, False),
    ]
    for i, (bx_, by_, col_b, yaw_b, lean_b, bsk) in enumerate(bikes):
        g.merge(PR.bicycle(seed=30 + i, lean=lean_b, color=col_b, basket=bsk), T(bx_, by_, .003) @ Rz(yaw_b))
        col_box(sk, f'hull_iron_p4_bici_nocam_{i}', (bx_, by_, .50), (1.72, .48, 1.0), yaw_b)

    # Coastal trash bins
    for i, (tx_, ty_, tyaw) in enumerate(((-11.45, 51.62, -165), (10.5, 51.52, -145), (28.92, 20.6, 95))):
        g.merge(PC.trash_bin(seed=9 + i), T(tx_, ty_, .003) @ Rz(math.radians(tyaw)))
        col_box(sk, f'hull_iron_p4_cestino_nocam_{i}', (tx_, ty_, .48), (.38, .38, .96))

    # Beached rowing boats + iconic Hobie sailing catamaran on the cove beach (ref. 04!)
    bx, by = -11.45, 56.05; bz = float(hfn(np.array([[bx, by]]))[0]) + .01
    bm_boat = T(bx, by, bz) @ Rz(math.radians(46)) @ Rx(.11)
    bg = PC.boat(5); g.merge(bg, bm_boat)
    sk.col.append(dict(kind='hull', name='hull_wood_p4_barca0', pts=apply(bm_boat, bg.arrays()[0])[::9]))

    # Second rowing boat pulled onto the dry golden eastern spiaggetta
    b2x, b2y = 2.4, 54.3; b2z = float(hfn(np.array([[b2x, b2y]]))[0]) + .02
    bm_b2 = T(b2x, b2y, b2z) @ Rz(math.radians(118)) @ Rx(.08)
    bg2 = PC.boat(8, L=3.35, B=1.30); g.merge(bg2, bm_b2)
    sk.col.append(dict(kind='hull', name='hull_wood_p4_barca1', pts=apply(bm_b2, bg2.arrays()[0])[::9]))

    # Beached white sailing catamaran resting dry on the golden cove sand (ref. 04!)
    cx_cat, cy_cat = 16.9, 50.0; cz_cat = float(hfn(np.array([[cx_cat, cy_cat]]))[0]) + .03
    bm_cat = T(cx_cat, cy_cat, cz_cat) @ Rz(math.radians(52)) @ Rx(.07)
    cat_g = PC.catamaran(seed=17); g.merge(cat_g, bm_cat)
    sk.col.append(dict(kind='hull', name='hull_wood_p4_catamarano', pts=apply(bm_cat, cat_g.arrays()[0])[::12]))

    # ------------------------------------------------ 10b. SPIAGGETTA AUTHENTIC DETAILS (from Daniele's beach refs!)
    # 1. Weathered wooden beach boardwalk (passerella in legno) extending from foot of P3 stairs onto dry sand
    bw_wood = hexc('#b7966e', .28); bw_str = hexc('#8b6d4d', .32)
    ys_bw = np.linspace(yend + .12, yend + 3.22, 13)
    zs_bw = np.array([float(hfn(np.array([[cx_p3, yy]]))[0]) + .055 for yy in ys_bw])
    for side_x in (-.46, .46):
        pts_st = np.c_[np.full(len(ys_bw), cx_p3 + side_x), ys_bw, zs_bw - .022]
        g.merge(PC.rail_bar(pts_st, .075, .048, 'WOOD', bw_str))
    for k, (yy, zz) in enumerate(zip(ys_bw, zs_bw)):
        sl_z = (zs_bw[min(k + 1, len(zs_bw) - 1)] - zs_bw[max(k - 1, 0)]) / max(ys_bw[min(k + 1, len(zs_bw) - 1)] - ys_bw[max(k - 1, 0)], .1)
        g.merge(rbox(1.32, .19, .036, .006, 'WOOD', jitter(rng, bw_wood, .04, .02)), T(cx_p3, yy, zz) @ Rx(math.atan(sl_z)))

    # 2. Three Piazza-grade slatted white beach sun-loungers with bright coral-red cushions + timber rope posts on the golden spiaggetta
    rope_c = hexc('#222428', .32)
    for li, lx_ in enumerate((-8.35, -6.95, -5.55)):
        ly_ = 54.25
        lz_ = float(hfn(np.array([[lx_, ly_]]))[0]) + .02
        lz_f = float(hfn(np.array([[lx_, ly_ + .85]]))[0]) + .02
        tilt_x = math.atan2(lz_f - lz_, .85)
        lm = T(lx_, ly_, lz_) @ Rz(math.pi / 2 + float(rng.uniform(-.06, .06))) @ Ry(-tilt_x)
        g.merge(PC.sun_lounger(seed=780 + li, frame_hex='#f4f2ec', cushion_hex='#d63d34', towel_hex='#f4efe6' if li == 1 else None), lm)
        col_box(sk, f'hull_wood_p4_lettino_nocam_{li}', (lx_, ly_, lz_ + .28), (.72, 1.92, .56))
    # 4 short rustic timber rope posts & sagging dark nautical rope framing the sun-loungers
    post_xs = (-9.05, -7.65, -6.25, -4.85)
    post_pts = []
    for px_ in post_xs:
        pz_ = float(hfn(np.array([[px_, 53.20]]))[0]) + .03
        g.merge(rbox(.095, .095, .72, .014, 'WOOD', bw_str, (px_, 53.20, pz_ + .34)))
        post_pts.append(np.array([px_, 53.20, pz_ + .58]))
    for a_, b_ in zip(post_pts[:-1], post_pts[1:]):
        ts_r = np.linspace(0, 1, 9)
        rp_ = (1 - ts_r)[:, None] * a_ + ts_r[:, None] * b_
        rp_[:, 2] -= .14 * np.sin(ts_r * math.pi)
        g.merge(PC.rail_bar(rp_, .024, .024, 'FABRIC', rope_c))

    # 3. Two Piazza-grade 12-rib white café umbrellas shading tables at the Av. del Carmen -> Spiaggetta arrival plaza
    for ui, (ux_, uy_) in enumerate(((-8.45, 48.20), (-3.35, 48.20))):
        tm = T(ux_, uy_, .003)
        g.merge(PR.cafe_table_round(220 + ui, r=.36, top='marble'), tm)
        g.merge(PR.wine_glass(.32), tm @ T(-.10, .06, .742))
        for sy_, ang_ in ((-.58, 0.0), (.58, math.pi)):
            g.merge(PR.bistro_chair(225 + ui * 2 + int(sy_ > 0)), T(ux_, uy_ + sy_, .003) @ Rz(ang_))
        g.merge(rbox(.42, .42, .06, .010, 'STONE', hexc('#706c66', .25), (ux_, uy_, .03)))
        g.merge(PC.beach_umbrella(seed=810 + ui, r=1.34, h=2.24, ribs=8, col_hex='#f8f6f0'), T(ux_, uy_, .05))
        col_box(sk, f'hull_wood_p4_ombr_nocam_{ui}', (ux_, uy_, .50), (.84, .84, 1.0))

    # Living Canarian seafront details: sleeping coastal cat basking beside Fogalera + 3 pigeons on the granite promenade!
    from . import props_animals as PAN
    g.merge(PAN.cat_sleeping(seed=88, coat='calico', size=1.0), T(-20.4, 46.72, .004) @ Rz(math.radians(24)))
    g.merge(PAN.pigeon(pose='stand', seed=89), T(-7.8, 50.65, .004) @ Rz(math.radians(-40)))
    g.merge(PAN.pigeon(pose='peck',  seed=90), T(-7.3, 50.90, .004) @ Rz(math.radians(110)))
    g.merge(PAN.pigeon(pose='peck',  seed=91), T(26.8, 33.4, .004) @ Rz(math.radians(65)))

    # 4 organically sculpted coastal seagulls (P3 post + P3 boat + Lobos east post + atop the 'A' of CORRALEJO!)
    if len(east_p3_posts) > 1:
        gp_ = east_p3_posts[1]
        g.merge(PC.seagull(seed=3, scale=1.02), T(gp_[0], gp_[1], gp_[2] + .992) @ Rz(math.radians(140)))
    g.merge(PC.seagull(seed=4, scale=.96), bm_boat @ T(1.24, .02, .494) @ Rz(math.radians(-42)))
    if len(east_lobos_posts) > 3:
        gp2 = east_lobos_posts[3]
        g.merge(PC.seagull(seed=6, scale=1.00), T(gp2[0], gp2[1], gp2[2] + .992) @ Rz(math.radians(-78)))
    g.merge(PC.seagull(seed=7, scale=.98), T(-5.58, 52.23, 1.236) @ Rz(math.radians(160)))

    sk.spots.update(
        house_front=(-17.75, YH, 0.0), promenade_east=(-11.0, 49.8, 0.0), promenade_west=(-28.5, 49.8, 0.0),
        corralejo_letters=(-5.58, 50.0, 0.0), cove_bend=(18.0, 45.2, 0.0), lobos_walk=(26.5, 27.0, 0.0),
        boat=(bx, by, bz), cove=(-17.5, 56.0, None),
    )
    return sk
