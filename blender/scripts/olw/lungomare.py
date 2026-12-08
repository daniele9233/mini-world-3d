# -*- coding: utf-8 -*-
"""Portion P3 of Corralejo (docs/PROMPT_CORRALEJO.md): ~17 m of Av. Maritima, hero film-grade vertical sample.
Real-geometry running-bond granite promenade slabs, warm storefront apron, individual coping blocks, whitewashed sea wall
with damp tidal patina, chamfered cobalt-blue railing with stainless brackets, bullnose steps with handrail, blue ramp with
white side curbs, sunlit golden BEACHSAND with glossy wet swash zone and windblown drifts, stepped volcanic basalt shelves,
crystal-clear transparent SHALLOW turquoise water, Fogalera restaurant house (striped awning, warm festoon string lights,
coastal sconces, window flower boxes, climbing bougainvillea, hanging & fascia signs, fully dressed terrace with candlelit
tableware, oak wine barrel, chalkboard, potted agaves & geraniums), bicycles leaned on the railing, coastal bin, tall blue
lamps, watertight wooden rowing boat with oars & rope, coastal seagulls.
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py.
References (only looked at): riferimenti/luoghi/corralejo/03, 04, 10. No people, no palms, no umbrellas (CORRALEJO_ART.md)."""
import math
import numpy as np
from .core import *
from . import town as TN, arch as A, planet as PL, planet_layout as L, props_canarie as PC, signs
from .props_util import light, rng_, smooth, col, rbox, mulc

X0, X1 = -26.5, -9.6          # the strip cleared of P0 blocks (L.C_BUILT)
YH, YW = 46.4, 52.45          # house front, outer face of the sea wall (coping 51.95 .. 52.50)
STEPS = (-15.9, -13.1); RISE, RUN, NST = .158, .30, 6
RAMP_TOP, RAMP_LAND, RAMP_BOT, RAMP_W = -23.6, -22.4, -16.15, 1.35
SEA = PL.SEA; WATER_Z = SEA + .035
COPING_T = hexc('#eceae2', .08); STEP_T = hexc('#dad5cb', .18)
SWAP = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])

SLAB_PAL = [hexc(c) for c in ('#b8afa0', '#aca394', '#c2b9aa', '#a49b8d', '#b4ab9c', '#c6bdb0')]
APRON_PAL = [hexc(c) for c in ('#c4a694', '#ba9c8a', '#ccb09e', '#b29482', '#c0a290')]
GERA_COLS = ['#c42632', '#d84558', '#f2efe8', '#e07284']

def h_analytic(xy):
    xy = np.atleast_2d(np.asarray(xy, float)); D = unit(L.CORR.to_planet(np.c_[xy, np.zeros(len(xy))])); return PL.height(D, L.R)

def rect_grid(x0, x1, y0, y1, z, mat, tint_fn, step=.5):
    xs = np.linspace(x0, x1, max(2, int(round((x1 - x0) / step)) + 1)); ys = np.linspace(y0, y1, max(2, int(round((y1 - y0) / step)) + 1))
    X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = z(X, Y) if callable(z) else np.full(X.shape, float(z)); P = np.stack([X, Y, Z], -1)
    return grid(P, mat, tint_fn(P.reshape(-1, 3)).reshape(P.shape[:2] + (4,)), P[..., :2].reshape(-1, 2))

def tint_noise(base, P, amp=.06, scale=.35, seed=0, a=.22):
    n = fbm(P * scale + seed * 1.7, 3, seed); return np.c_[np.clip(np.array(base[:3])[None] * (1 + amp * n)[:, None], 0, 1), np.full(len(P), a)]

def keep_faces(g, mask):
    m = np.asarray(mask).ravel(); g.F[0] = g.F[0][m]; g.UV[0] = g.UV[0][m]; g.M[0] = g.M[0][m]; return g

def tris_of(g):
    V, F, UV, M, Tn = g.arrays(); q = F[:, 3] >= 0; t = np.r_[F[~q, :3], F[q][:, [0, 1, 2]], F[q][:, [0, 2, 3]]]; return V, t

def col_mesh(sk, name, g):
    V, t = tris_of(g); sk.col.append(dict(kind='mesh', name=name, pts=V, idx=t))

def col_box(sk, name, c, size, yaw=0.0):
    h = np.asarray(size, float) / 2; s = np.array([[a, b, e] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)], float) * h
    sk.col.append(dict(kind='hull', name=name, pts=apply(T(*c) @ Rz(yaw), s)))

def add_plant(sk, plant, m=None):
    """Merge a Plant (static wood + instanced leaves/flowers) into the Sink in local Corralejo coordinates."""
    p = plant.placed(m) if m is not None else plant
    sk.g.merge(p.static)
    for k, i in p.inst.items():
        if not len(i): continue
        if k not in sk.inst: sk.inst[k] = Instances(k, i.template)
        sk.inst[k].put_many(i.m, i.t)

def put_prop(sk, res, m, kind='prop'):
    """Place a prop returning Geo or (Geo, lights) at matrix m (local Corralejo coordinates)."""
    g, ls = res if isinstance(res, tuple) else (res, [])
    sk.g.merge(g, m)
    for l in ls:
        sk.lights.append(dict(pos=tuple(apply(m, [l['pos']])[0]), power=float(l['power']), color=tuple(l['color']), radius=float(l.get('radius', .06)), kind=kind))

def running_slabs(x0, x1, y0, y1, rng, sx=.66, sy=.44, joint=.0060, h=.038, bev=.0075, apron_y=None):
    """Vectorised real-geometry bevelled running-bond granite slabs (16 verts, 24 tris per slab) with subtle
    height/tilt/colour variation and warm pinkish-stone apron near the storefront (ref 04)."""
    ny = max(1, int(round((y1 - y0) / sy))); dy = (y1 - y0) / ny
    rects = []
    for j in range(ny):
        ya, yb = y0 + j * dy, y0 + (j + 1) * dy; stag = (sx * .5) if (j % 2) else 0.0
        xs = [x0]
        x = x0 + (sx - stag if stag else sx)
        while x < x1 - .12: xs.append(x); x += sx
        xs.append(x1)
        for xa, xb in zip(xs[:-1], xs[1:]):
            if xb - xa > .05: rects.append((xa, xb, ya, yb))
    R = np.array(rects, float); n = len(R)
    cx = (R[:, 0] + R[:, 1]) / 2; cy = (R[:, 2] + R[:, 3]) / 2
    hx = np.maximum((R[:, 1] - R[:, 0]) / 2 - joint / 2, .015); hy = np.maximum((R[:, 3] - R[:, 2]) / 2 - joint / 2, .015)
    # gentle micro-undulation & per-slab artisan tolerance
    zc = .0035 * fbm(np.c_[cx * .28, cy * .28, np.zeros(n)], 3, 21) + rng.normal(0, .0016, n)
    gx = rng.normal(0, .0030, n); gy = rng.normal(0, .0030, n)
    b = np.minimum(bev, np.minimum(hx, hy) * .35)
    c4 = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)
    def ring(rx, ry, dz):
        px = cx[:, None] + c4[None, :, 0] * rx[:, None]; py = cy[:, None] + c4[None, :, 1] * ry[:, None]
        pz = zc[:, None] + dz + (px - cx[:, None]) * gx[:, None] + (py - cy[:, None]) * gy[:, None]
        return np.stack([px, py, pz], -1)
    R0 = ring(hx, hy, -h); R1 = ring(hx, hy, -bev * .85); R2 = ring(hx - b, hy - b, 0.0)
    V = np.concatenate([R0, R1, R2], 1)                              # (n, 12, 3)
    i = np.arange(4); k = (i + 1) % 4
    F0 = np.stack([i, k, 4 + k, 4 + i], 1); F1 = np.stack([4 + i, 4 + k, 8 + k, 8 + i], 1); Ftop = np.array([[8, 9, 10, 11]])
    F_one = np.concatenate([F0, F1, Ftop]); off = (np.arange(n) * 12)[:, None, None]
    FF = (F_one[None] + off).reshape(-1, 4)
    # colour: cool-warm grey promenade slabs + warm pinkish-sandstone apron right in front of Fogalera (ref 04)
    pal_s = np.array(SLAB_PAL)[:, :3]; pal_a = np.array(APRON_PAL)[:, :3]
    cs = pal_s[rng.integers(len(pal_s), size=n)]; ca = pal_a[rng.integers(len(pal_a), size=n)]
    is_apron = (cy < apron_y) if apron_y is not None else np.zeros(n, bool)
    col_ = np.where(is_apron[:, None], ca, cs)
    pat = fbm(np.c_[cx * .22, cy * .22, np.full(n, 4.1)], 3, 25)
    col_ = col_ * (1 + rng.normal(0, .048, (n, 1)) + .075 * pat[:, None]) * (1 + rng.normal(0, .009, (n, 3)))
    # light windblown sand dusting near the sea-wall coping (y > 51.1)
    dust = smooth(50.8, 52.0, cy)[:, None] * (.45 + .55 * np.clip(pat + .5, 0, 1))[:, None]
    col_ = col_ * (1 - .18 * dust) + np.array(hexc('#d4c29e')[:3]) * (.18 * dust)
    t = np.empty((n, 12, 4)); t[..., :3] = np.clip(col_, .04, 1)[:, None]; t[..., 3] = .14
    t[:, :4, :3] *= .78; t[:, 4:8, :3] *= .90; t[:, :4, 3] = .42; t[:, 4:8, 3] = .26
    # random per-slab UV offset so zero repetition is ever visible
    uo = rng.uniform(0, 6, (n, 1, 2)); uv_v = V[..., :2] + uo
    return Geo().add(V.reshape(-1, 3), FF, 'SLABS', t.reshape(-1, 4), uv_v.reshape(-1, 2)[FF])

def build(hfn=None, seed=7):
    """Returns the Sink (Corralejo local coordinates) with sk.spots (named local points for cameras and tests)."""
    from . import props as PR, plants as P
    hfn = hfn or (lambda xy: h_analytic(xy)); rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}

    # ------------------------------------------------ 1. PROMENADE: real running-bond granite slabs + mortar sub-sheet
    # sandy mortar bed underneath all slab joints
    bed = lambda P_: tint_noise(hexc('#696259', .5), P_, .08, .5, 2, .55)
    pav_col = Geo()
    for r in ((X0, X1, YH, 51.95), (X0, -22.5, 38.4, YH), (-13.0, X1, 38.4, YH),
              (RAMP_TOP - .05, RAMP_LAND + .05, 51.95, YW), (-16.0, -13.05, 51.95, YW)):
        g.merge(rect_grid(*r, -.010, 'SOIL', bed, step=.75))
        pav_col.merge(rect_grid(*r, 0.0, 'SLABS', bed, step=1.0))
    # real bevelled granite slabs on the promenade + side alleys
    g.merge(running_slabs(X0, X1, YH, 51.95, rng, sx=.66, sy=.44, apron_y=YH + 1.75))
    g.merge(running_slabs(X0, -22.5, 38.4, YH, rng, sx=.62, sy=.44))
    g.merge(running_slabs(-13.0, X1, 38.4, YH, rng, sx=.62, sy=.44))
    g.merge(running_slabs(RAMP_TOP - .05, RAMP_LAND + .05, 51.95, YW, rng, sx=.58, sy=.48))
    g.merge(running_slabs(-16.0, -13.05, 51.95, YW, rng, sx=.60, sy=.48))
    for x in (X0, X1):                                             # side skirts where P3 meets P0 blocks
        P_ = np.array([[[x, y, .0], [x, y, -.32]] for y in np.linspace(38.4, 51.95, 28)])
        g.merge(grid(P_, 'SLABS', hexc('#767471', .25), 'arc').facing(np.array([1.0 if x == X1 else -1.0, 0, 0])))
    col_mesh(sk, 'col_stone_p3_paseo', pav_col)
    # 2 flush cast-iron drainage grates on the promenade
    for gx_ in (-14.55, -21.25): g.merge(PR.drain_grate(seed=int(abs(gx_ * 10))), T(gx_, 51.45, -.004))

    # ------------------------------------------------ 2. SEA WALL & INDIVIDUAL COPING BLOCKS (smooth coastal cast concrete)
    for a, b in ((X0, RAMP_TOP - .05), (RAMP_LAND + .05, -16.0), (-13.05, X1)):
        nc = max(2, int(round((b - a) / .95))); es = np.linspace(a, b, nc + 1)
        for xa, xb in zip(es[:-1], es[1:]):
            g.merge(rbox(xb - xa - .008, .56, .092, .016, 'STONE', jitter(rng, COPING_T, .022, .006), ((xa + xb) / 2, 52.23, .026)))
        col_box(sk, f'hull_stone_p3_coping_{int(a)}', ((a + b) / 2, 52.22, -.9), (b - a, .6, 1.9))
    wz = np.linspace(-1.6, .01, 7); wx = np.linspace(X0, X1, 44); P_ = np.stack([np.stack([[x, YW, z] for z in wz]) for x in wx])
    def wall_t(Q):
        z = Q[:, 2]; n = fbm(np.c_[Q[:, 0] * .5, Q[:, 2] * .9, np.full(len(Q), 3.0)], 3, 5)
        c = np.array(hexc('#eeece5')[:3])[None] * (.94 + .055 * n)[:, None]
        wet = smooth(-.38, -1.05, z)[:, None]; c = c * (1 - .34 * wet) * (1 - wet * np.array([.0, .03, .09]))
        return np.c_[np.clip(c, 0, 1), np.clip(.03 + .14 * wet[:, 0] + .04 * n, 0, .24)]
    g.merge(grid(P_, 'WHITEWASH', wall_t(P_.reshape(-1, 3)).reshape(P_.shape[:2] + (4,)), 'arc').facing(np.array([0, 1.0, 0])))

    # ------------------------------------------------ 3. RAILING (main promenade + ramp outer edge, clean transitions)
    east_posts = np.zeros((0, 3))
    for a, b, ends in ((X0 + .22, RAMP_TOP - .14, (True, True)), (RAMP_LAND + .16, -16.12, (True, True)), (-12.88, X1 - .20, (True, True))):
        rg, posts_ = PC.railing_canaria(np.array([[a, 52.23, .072], [b, 52.23, .072]]), rng, 1.95, ends=ends)
        if a > -13.0: east_posts = posts_
        g.merge(rg); col_box(sk, f'hull_stone_p3_ringhiera_nocam_{int(a)}', ((a + b) / 2, 52.23, .6), (abs(b - a) + .22, .26, 1.1))
    xe = RAMP_BOT - .16
    rp = np.array([
        [RAMP_TOP + .06, YW + .14, .06],
        [RAMP_TOP + .06, YW + RAMP_W - .08, .06],
        [RAMP_LAND, YW + RAMP_W - .08, .06],
        [xe, YW + RAMP_W - .08, float(np.interp(xe, sorted([RAMP_BOT, RAMP_LAND]), [0.06, -.89] if RAMP_LAND < RAMP_BOT else [-.89, 0.06]))],
    ])
    rg, _ = PC.railing_canaria(rp, rng, 1.85, h=.95, post=.18, rails=(.84, .44), rail_h=.095); g.merge(rg)
    for i in range(len(rp) - 1):
        sk.col.append(dict(kind='hull', name=f'hull_stone_p3_ringhiera_nocam_rampa{i}', pts=np.array([q + [0, s, dz] for q in rp[i:i + 2] for s in (-.11, .11) for dz in (-.35, 1.1)])))

    # ------------------------------------------------ 4. STEPS (open-air stone risers, bullnose treads, subdivided cheek walls with concrete coping, blue handrail)
    sx0, sx1 = STEPS; cx = (sx0 + sx1) / 2
    for k in range(1, NST + 1):
        zt = -k * RISE; y0 = YW + (k - 1) * RUN; y1 = YW + k * RUN
        # solid recessed foundation backing (1.2 cm behind front riser so zero gap can leak light, zero overlap with riser vertices)
        g.merge(box(sx1 - sx0 - .01, y1 - y0 - .014, zt + 1.56, 'STONE', STEP_T, 0.0), T(cx, (y0 + y1) / 2 - .007, (zt - 1.62) / 2))
        # open-air subdivided riser block sitting cleanly below bullnose (zt - .0445) so Cycles bakes bright sunlit stone on every riser!
        z_hi = zt - .0445
        z_lo = (zt - RISE - .22) if k == NST else (zt - RISE + .001)
        sz_r = max(z_hi - z_lo, .04)
        g.merge(rbox(sx1 - sx0, y1 - y0, sz_r, .006, 'STONE', jitter(rng, STEP_T, .032, .008), (cx, (y0 + y1) / 2, (z_lo + z_hi) / 2), sub=(4, 1, 4 if k == NST else 3)))
        # overhanging bullnose tread slab on top of each riser (z = zt - .044 .. zt + .002)
        g.merge(rbox(sx1 - sx0 + .01, y1 - y0 + .035, .046, .012, 'STONE', jitter(rng, hexc('#e0dcd2', .16), .022, .006), (cx, (y0 + y1) / 2 + .012, zt - .021)))
        col_box(sk, f'hull_stone_p3_gradino_{k}', (cx, (y0 + y1) / 2, (zt - 1.6) / 2), (sx1 - sx0, y1 - y0, zt + 1.6))
    yend = YW + NST * RUN; cheek_y0, cheek_y1 = YW, yend + .14; zc0, zc1 = .268, -NST * RISE + .132
    cheek = [(cheek_y0, -1.6), (cheek_y1, -1.6), (cheek_y1, zc1), (cheek_y0, zc0)]
    for x in (sx0 - .11, sx1 + .11):
        # subdivided cheek wall sides + subdivided front vertical end face so Cycles never hits buried vertices
        ys_c = np.linspace(cheek_y0, cheek_y1, 9); zs_f = np.linspace(0.0, 1.0, 7)
        zt_y = np.interp(ys_c, [cheek_y0, cheek_y1], [zc0, zc1])
        for side in (-1, 1):
            xx = x + side * .11
            Ps = np.stack([np.c_[np.full(len(zs_f), xx), np.full(len(zs_f), yy), -1.48 + (zt_ + 1.48) * zs_f] for yy, zt_ in zip(ys_c, zt_y)], 0)
            g.merge(grid(Ps, 'WHITEWASH', wall_t(Ps.reshape(-1, 3)).reshape(Ps.shape[:2] + (4,)), 'arc').facing(np.array([float(side), 0, 0])))
        # front beach-facing vertical cheek end face (subdivided in Z above the sand!)
        xs_f = np.linspace(x - .11, x + .11, 3); z_end = np.array([-1.48, -1.18, -1.04, -.94, -.86, zc1])
        Pf = np.stack([np.c_[np.full(len(z_end), xx), np.full(len(z_end), cheek_y1), z_end] for xx in xs_f], 0)
        g.merge(grid(Pf, 'WHITEWASH', wall_t(Pf.reshape(-1, 3)).reshape(Pf.shape[:2] + (4,)), 'arc').facing(np.array([0, 1.0, 0])))
        # smooth coastal concrete sloped coping cap strictly ABOVE the cheek top (bottom = z_top + .001, zero occlusion!)
        cp_ = np.array([[x, cheek_y0 - .02, zc0 + .028], [x, cheek_y1 + .02, zc1 + .028]])
        g.merge(PC.rail_bar(cp_, .25, .052, 'STONE', COPING_T))
        sk.col.append(dict(kind='hull', name=f'hull_stone_p3_spalletta_{int(x * 10)}', pts=np.array([[x + s * .12, y, z] for s in (-1, 1) for y, z in cheek])))
    # slim cobalt coastal handrail along east stair cheek
    g.merge(PC.pipe_rail(np.array([[sx1 + .11, YW + .12, zc0 + .052], [sx1 + .11, yend - .04, zc1 + .075]]), rng, h=.78, every=.95, r=.018, tint=PC.BLUE))
    sk.spots['steps_top'] = (cx, YW - .6, 0.0); sk.spots['steps_bottom'] = (cx, yend + .8, None)

    # ------------------------------------------------ 5. BLUE BEACH RAMP (clean painted concrete + raised smooth concrete side curb, ref 10)
    prof = [(RAMP_BOT, -1.6), (RAMP_TOP, -1.6), (RAMP_TOP, 0.0), (RAMP_LAND, 0.0), (RAMP_BOT, -.95)]; ry = YW + RAMP_W / 2
    g.merge(extrude(prof, RAMP_W, 'WHITEWASH', hexc('#f2f0ea', .03), .012), T(0, ry, 0))
    top_r = np.array([(RAMP_TOP, 0.0), (RAMP_LAND, 0.0)] + [(x, -.95 * (x - RAMP_LAND) / (RAMP_BOT - RAMP_LAND)) for x in np.linspace(RAMP_LAND, RAMP_BOT, 15)[1:]])
    # raised smooth concrete outer edge curb along the beach side of the ramp (ref 10)
    g.merge(PC.rail_bar(np.c_[top_r[:, 0], np.full(len(top_r), YW + RAMP_W - .08), top_r[:, 1] + .035], .16, .085, 'STONE', COPING_T))
    P_r = np.stack([np.stack([[x, y, z + .007] for y in (YW + .02, YW + RAMP_W - .16)]) for x, z in top_r])
    def ramp_t(Q):
        # weathered sun-faded cobalt painted concrete with subtle golden sand dusting at the bottom
        sd_ = smooth(RAMP_BOT - 2.2, RAMP_BOT, Q[:, 0])[:, None]
        n = fbm(Q * .8, 3, 17)[:, None]
        c = np.array(PC.BLUE_RAMP[:3])[None] * (.96 + .06 * n)
        c = c * (1 - .32 * sd_) + np.array(hexc('#e2cba0')[:3]) * (.32 * sd_)
        return np.c_[np.clip(c, 0, 1), np.full(len(Q), .05)]
    rt = grid(P_r, 'PAINTMETAL', ramp_t(P_r.reshape(-1, 3)).reshape(P_r.shape[:2] + (4,)), P_r[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    g.merge(rt); col_mesh(sk, 'col_stone_p3_rampa', rt)

    # ------------------------------------------------ 6. GOLDEN CANARIAN BEACH SAND (BEACHSAND + glossy wet swash zone + windblown drifts)
    def sand_t(Q):
        z = Q[:, 2]; p = Q * [1, 1, 0]; n1 = fbm(p * .45, 4, 11); n2 = fbm(p * 1.8 + 5, 3, 12); n3 = fbm(np.c_[Q[:, 0] * .24, Q[:, 1] * 1.5, np.zeros(len(Q))], 3, 13)
        # sunlit bright Canarian golden sand (#efd8a4)
        c = np.array(hexc('#efd8a4')[:3])[None] * (.95 + .06 * n1 + .03 * n2)[:, None]
        # subtle organic posidonia wrack ribbon near high-tide line (restrained, never harsh black)
        w1 = smooth(.10, .38, n3 * .55 + n2 * .45) * smooth(SEA + .08, SEA + .18, z) * smooth(SEA + .52, SEA + .34, z)
        wr = np.clip(w1 * .52, 0, .55)[:, None]
        c = c * (1 - wr) + np.array(hexc('#5c4c38')[:3])[None] * wr
        # glossy wet swash zone stored directly in tint alpha (BEACHSAND shader drops roughness to 0.13 when wet=1!)
        wet = smooth(SEA + .44, SEA + .03, z) * (1 - .45 * wr[:, 0])
        return np.c_[np.clip(c, 0, 1), np.clip(wet, 0, 1)]
    xs = np.arange(-27.6, -7.8, .24); ys = np.arange(YW - .05, 60.4, .24); X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = (hfn(np.c_[X.ravel(), Y.ravel()]) + .038).reshape(X.shape)
    # soft windblown sand banking against the sea wall (y = 52.45..53.6) and subtle natural beach micro-undulation
    wall_drift = .14 * smooth(53.9, 52.45, Y) * (.6 + .4 * fbm(np.c_[X.ravel() * .35, Y.ravel() * .35, np.zeros(X.size)], 2, 19).reshape(X.shape))
    # keep sand slightly cleared on the steps themselves so steps stay clean
    not_steps = 1.0 - smooth(1.9, 1.3, np.abs(X - cx)) * smooth(yend + .3, yend - .3, Y)
    Z = Z + wall_drift * not_steps + .018 * fbm(np.c_[X.ravel() * .4, Y.ravel() * .4, np.full(X.size, 2.0)], 3, 18).reshape(X.shape)
    P_s = np.stack([X, Y, Z], -1); sand = grid(P_s, 'BEACHSAND', sand_t(P_s.reshape(-1, 3)).reshape(P_s.shape[:2] + (4,)), P_s[..., :2].reshape(-1, 2))
    keep = (Z[:-1, :-1] > SEA - .30) | (Z[1:, 1:] > SEA - .30); keep_faces(sand, keep); g.merge(sand)
    sc = Geo(); P2 = P_s[::2, ::2]; sc.merge(grid(P2, 'BEACHSAND', WHITE)); col_mesh(sk, 'col_sand_p3_spiaggia', sc)

    # ------------------------------------------------ 7. VOLCANIC LAVA SHELVES, BOULDERS & SHORE PEBBLES
    def shelf(c, rx, ry, ang, amp, sd, res=.20):
        us = np.arange(-1.35 * rx, 1.35 * rx + 1e-9, res); vs = np.arange(-1.35 * ry, 1.35 * ry + 1e-9, res); U, Vv = np.meshgrid(us, vs, indexing='ij'); ca, sa = math.cos(ang), math.sin(ang)
        X_ = c[0] + U * ca - Vv * sa; Y_ = c[1] + U * sa + Vv * ca; q = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, sd * 1.0)]; base = hfn(q[:, :2]).reshape(X_.shape)
        n2 = fbm(q * [1.1, 1.1, 1] + 3, 3, sd + 1).reshape(X_.shape); n3 = fbm(q * [4.5, 4.5, 1], 2, sd + 2).reshape(X_.shape); n4 = fbm(q * [11.0, 11.0, 1], 2, sd + 3).reshape(X_.shape)
        r = np.hypot(U / rx, Vv / ry) * (1 + .42 * fbm(q * [.5, .5, 1], 4, sd).reshape(X_.shape)) + .10 * n3; m = smooth(1.0, .86, r)
        lv = np.clip(.5 + .7 * n2, 0, 1); lv = np.round(lv * 3) / 3 * .65 + lv * .35
        Z_ = base - .22 + m * (.24 + amp * lv) + m * (.055 * n3 + .025 * n4); P_ = np.stack([X_, Y_, Z_], -1)
        c0 = np.array(PC.LAVA_T[:3]); wet = smooth(SEA + .14, SEA - .02, Z_)[..., None]
        # warm sunlit basalt ledges + wet dark-olive intertidal algae sheen
        tn = c0[None, None] * (.86 + .28 * lv[..., None] + .18 * n3[..., None])
        tn = tn * (1 - .38 * wet) + np.array(hexc('#282e20')[:3]) * .55 * wet
        gg = grid(P_, 'LAVA', np.concatenate([np.clip(tn, 0, 1), np.full(Z_.shape + (1,), .26)], -1), P_[..., :2].reshape(-1, 2))
        mk = (m[:-1, :-1] + m[1:, 1:] + m[1:, :-1] + m[:-1, 1:]) > .02
        return keep_faces(gg, mk)
    for i, (c, rx, ry, ang, amp) in enumerate((((-24.3, 57.6), 3.7, 3.1, .35, .28), ((-9.9, 57.2), 2.3, 2.7, -.2, .25), ((-20.4, 60.6), 1.6, 1.2, .8, .20))):
        sh = shelf(c, rx, ry, ang, amp, 40 + i); g.merge(sh); col_mesh(sk, f'col_stone_p3_lava_{i}', sh)
    boulders = [
        (-26.8, 53.6, .52), (-25.9, 54.3, .36), (-22.6, 53.3, .28), (-21.0, 55.4, .28), (-20.2, 56.1, .22),
        (-19.6, 58.9, .32), (-17.5, 57.6, .18), (-14.9, 58.4, .20), (-12.5, 58.6, .24), (-11.6, 54.5, .28),
        (-10.5, 54.8, .38), (-9.8, 55.6, .30), (-23.4, 54.8, .22), (-18.6, 56.8, .16),
    ]
    for i, (x, y, r) in enumerate(boulders):
        rk = PC.rock(60 + i, r, .54); z = float(hfn(np.array([[x, y]]))[0]) - r * .18; m = T(x, y, z) @ Rz(rng.uniform(0, TAU)); g.merge(rk, m)
        V_ = apply(m, rk.arrays()[0]); sk.col.append(dict(kind='hull', name=f'hull_stone_p3_sasso_{i}', pts=V_[::3]))
    # scattered small coastal basalt pebbles along the tide/wall margin
    for k in range(38):
        px_ = float(rng.uniform(-26.2, -9.8)); py_ = float(rng.uniform(53.0, 58.6))
        if abs(px_ - cx) < 1.8 and py_ < yend + 1.0: continue
        pz_ = float(hfn(np.array([[px_, py_]]))[0]) + .018
        if pz_ < SEA + .05: continue
        g.merge(PC.rock(200 + k, float(rng.uniform(.045, .105)), .48, tint=hexc('#595249', .25)), T(px_, py_, pz_) @ Rz(rng.uniform(0, TAU)))

    # ------------------------------------------------ 8. CRYSTAL-CLEAR TRANSPARENT SHALLOW TURQUOISE WATER
    xs = np.arange(-36.0, .01, .45); ys = np.arange(55.0, 76.01, .45); Xw, Yw = np.meshgrid(xs, ys, indexing='ij')
    H = hfn(np.c_[Xw.ravel(), Yw.ravel()]).reshape(Xw.shape)
    edge = np.maximum.reduce([smooth(-31.5, -35.8, Xw), smooth(-4.0, -.2, Xw), smooth(71.0, 75.8, Yw)])
    fade_in = np.clip(1.0 - edge, 0.0, 1.0)
    dep = np.clip((WATER_Z - H) / 3.0, 0, 1)
    # tint.r = outer patch fade (blends seamlessly into sea.glb!), tint.a = depth/3m
    P_w = np.stack([Xw, Yw, np.full_like(Xw, WATER_Z)], -1)
    wt = np.stack([fade_in, np.zeros_like(fade_in), np.zeros_like(fade_in), dep], -1)
    wg = grid(P_w, 'SHALLOW', wt, P_w[..., :2].reshape(-1, 2))
    wet = H < WATER_Z + .08; keep = wet[:-1, :-1] | wet[1:, :-1] | wet[:-1, 1:] | wet[1:, 1:]; keep_faces(wg, keep); g.merge(wg)

    # ------------------------------------------------ 9. HERO FOGALERA RESTAURANT HOUSE (whitewash, cobalt frames, flat roof, awning, signs, lights, plants)
    WH = hexc('#f7f5ef', .0); st = dict(
        wallmat='WHITEWASH', plaster=WH, plaster2=None, h2=0, damage=.0, band=PC.BLUE, trim=hexc('#ece9e1', .03),
        frame=PC.BLUE_D, door=PC.BLUE_D, sur='plaster', sh=None, plinth=0, strings=(), bands=(3.34,), string_sides=(0, 1, 3),
    )
    Hh = 7.05; roof = dict(type='flat', parapet=.58, t=.25, coping=hexc('#f0eee7', .12))
    fac = {
        0: [
            dict(t='shop', x=3.45, w=4.50, h=2.66, bays=3, doorbay=1, room='cafe', name='fogalera', trim=hexc('#e9e5dc', .12)),
            dict(t='door', x=7.35, w=1.00, h=2.26, sur='plaster', trim=PC.BLUE, name='casa_fogalera'),
            dict(t='small', x=8.75, w=.58, h=.78, z=1.26, sw=.12, lit=.28),
            dict(t='win', x=1.55, w=1.02, h=1.24, z=4.28, sw=.15, lit=.38, box=True),
            dict(t='win', x=4.70, w=1.02, h=1.24, z=4.28, sw=.15, lit=.78, box=True),
            dict(t='win', x=7.85, w=1.02, h=1.24, z=4.28, sw=.15, lit=.32, box=True),
        ],
        1: [
            dict(t='win', x=2.2, w=.92, h=1.12, z=4.30, sw=.14, lit=.25),
            dict(t='win', x=5.6, w=.92, h=1.12, z=4.30, sw=.14, lit=.42),
            dict(t='small', x=2.6, w=.60, h=.80, z=1.30, sw=.12, lit=.20),
        ],
        2: [dict(t='win', x=4.7, w=.92, h=1.12, z=4.30, sw=.14)],
        3: [
            dict(t='door', x=1.6, w=.95, h=2.20, sur='plaster', trim=PC.BLUE),
            dict(t='small', x=4.2, w=.60, h=.80, z=1.30, sw=.12, lit=.25),
            dict(t='win', x=5.8, w=.92, h=1.12, z=4.30, sw=.14, lit=.45),
        ],
    }
    poly = [(-13.0, YH), (-22.5, YH), (-22.5, 38.4), (-13.0, 38.4)]
    fr = TN.building(sk, 'hull_stone_p3_casa_fogalera', poly, Hh, st, fac, rng, roof=roof, bead=(0, 1, 2, 3), seed=31, wob=.014)
    M0 = fr[0][0]; M3 = fr[3][0]
    rect = signs.rects()['fogalera']
    # marine striped restaurant awning (crisp white & royal cobalt, ref 04) with clean white painted cassette & outward-facing valance normals
    aw_raw = PR.awning(width=4.85, depth=1.42, stripes=('#f8f6f0', '#1d56d4'), drop=.23, seed=12, slope=21.0, stripe_w=.18, frame='#242830', box='#f2f0ea')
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
    g.merge(aw, M0 @ T(3.45, 0, 3.06))
    # warm festoon string lights tucked neatly back under the awning canopy (zero color wash on the front valance)
    put_prop(sk, PR.string_lights(apply(M0, [[1.15, -.88, 2.46]])[0], apply(M0, [[5.75, -.88, 2.46]])[0], sag=.11, n=9, seed=41, power=.52), np.eye(4), 'string')
    # both the hanging FOGALERA bracket sign (with picture-light) and flat fascia board above the awning (ref 04)
    put_prop(sk, PC.sign_hanging(rect), M0 @ T(.62, 0, 2.74), 'sign')
    g.merge(PC.sign_fascia(rect, w=1.48, h=.48), M0 @ T(3.45, 0, 3.49))
    # nautical wall sconces flanking the restaurant & house door
    put_prop(sk, PC.coastal_sconce(1, power=.85), M0 @ T(.62, 0, 2.15), 'facade')
    put_prop(sk, PC.coastal_sconce(2, power=.80), M0 @ T(6.42, 0, 2.28), 'facade')
    # fine architectural details: blue letterbox, coir doormat, whitewashed downspout, discrete facade cable
    g.merge(PR.letterbox(seed=5, color='#1b4992'), M0 @ T(6.46, 0, 1.32))
    g.merge(PR.doormat('coir', w=.68, d=.42, seed=9), M0 @ T(7.35, -.56, .006))
    g.merge(A.downspout(9.32, Hh - .05, rng, reach=.12, tint=hexc('#e4e2dc', .12)), M0)
    g.merge(PR.cable(np.array([[.15, -.035, 3.46], [9.35, -.035, 3.46]]), r=.007), M0)
    # rooftop details: water tank, pipe rail, roof vent stack
    g.merge(PC.water_tank(3), T(-20.6, 40.3, Hh - .58 + .015))
    g.merge(PC.roof_vent(7), T(-15.5, 41.0, Hh - .58 + .015))
    g.merge(PC.pipe_rail(np.array([[-13.15, YH - .12, Hh + .075], [-22.35, YH - .12, Hh + .075]]), rng, h=.58))
    # rich warm interior lighting spilling onto the terrace at blue hour
    sk.lights.append(light((-16.45, YH - 1.7, 2.38), 85.0, (1.0, .72, .42), .26))
    sk.lights.append(light((-15.0, YH - .65, 2.25), 32.0, (1.0, .74, .44), .22))
    sk.lights.append(light((-17.9, YH - .65, 2.25), 26.0, (1.0, .74, .44), .22))
    sk.lights.append(light((-14.6, 39.9, 5.2), 8.0, (1.0, .72, .44), .20))

    # ------------------------------------------------ 10. WINDOW BOXES, CLIMBING BOUGAINVILLEA & COASTAL POTTED PLANTS (GPU-instanced!)
    for idx_a, a in enumerate(sk.anchors):
        if a['kind'] == 'sill':
            Lw = a['w'] * .92; m = a['m']
            g.merge(PR.planter_box(Lw, seed=30 + idx_a, depth=.19, height=.16), m @ T(0, 0, -.004))
            col_f = [GERA_COLS[idx_a % len(GERA_COLS)], '#f2efe8'] if idx_a != 1 else ['#c42632', '#d84558']
            add_plant(sk, P.geranium_box(Lw - .06, seed=110 + idx_a, color=col_f, cascade=.7), m @ T(0, 0, .16))
    # lush Canarian bougainvillea climbing the east corner of Fogalera (vivid magenta against crisp whitewash!)
    f0_ops = [(o['x0'] - .14, o['x1'] + .14, o['z0'] - .20 if o['z0'] > .2 else 0, o['z1'] + .22) for o in sk.fac['hull_stone_p3_casa_fogalera'][0]['ops']] + [(.35, .92, 1.95, 3.45)]
    add_plant(sk, P.climber(1.30, 5.20, seed=412, kind='bougainvillea', obstacles=f0_ops, start_points=[.20], coverage=.38, density=.95), M0 @ T(0, -.035, 0))
    # potted coastal agaves, aloe, rosemary & geraniums framing the terrace and doorway
    pots_plan = [
        (-13.38, 46.88, 'orcio', .52, lambda: P.agave_or_aloe(seed=501, kind='agave', r=.36)),
        (-19.58, 46.85, 'classic', .42, lambda: P.geranium(seed=502, color='#c42632', cascade=True, r=.18)),
        (-21.12, 46.84, 'bell', .38, lambda: P.rosemary(seed=503, h=.48)),
        (-22.15, 46.86, 'classic', .44, lambda: P.agave_or_aloe(seed=504, kind='aloe', r=.30)),
    ]
    for k, (px_, py_, kd, sz, pl_fn) in enumerate(pots_plan):
        g.merge(PR.terracotta_pot(kd, size=sz, seed=610 + k), T(px_, py_, .004))
        sh = PR.pot_info(kd, sz)['soil_z'] + .004
        add_plant(sk, pl_fn(), T(px_, py_, sh) @ Rz(rng.uniform(0, TAU)))
        col_box(sk, f'hull_stone_p3_vaso_nocam_{k}', (px_, py_, sh * .5), (sz * .9, sz * .9, sh))
    # subtle hardy coastal grass tufts tucked along the dry foot of the sea wall
    tuft_pts = []
    for tx_ in np.linspace(-25.8, -10.4, 24):
        if -16.2 < tx_ < -12.8 or -23.7 < tx_ < -16.1: continue
        ty_ = YW + float(rng.uniform(.08, .38)); tz_ = float(hfn(np.array([[tx_, ty_]]))[0]) + .05
        if tz_ > SEA + .40: tuft_pts.append([tx_, ty_, tz_])
    if tuft_pts: add_plant(sk, P.ground_scatter(np.array(tuft_pts), seed=71, mix='wall'))

    # ------------------------------------------------ 11. LIVED-IN FOGALERA TERRACE (tableware, candles, wine barrel, chalkboard)
    # Table 1: dressed square table with linen cloth, full dinner-for-two tableware & glowing candle
    t1 = T(-15.35, 48.12, .003) @ Rz(.04)
    g.merge(PR.cafe_table_square(90, .80, .80, cloth=True, color='#f3ede2'), t1)
    put_prop(sk, PR.tableware(seed=71, z=.744, lights=True, flowers='#c42632'), t1, 'candle')
    col_box(sk, 'hull_wood_p3_tavolo_nocam_0', (-15.35, 48.12, .4), (.82, .82, .8))
    for sx_, sy_, ang in ((-.68, .05, math.pi / 2 - .16), (.68, -.04, -math.pi / 2 + .14)):
        g.merge(PR.wicker_chair(seed=95 + int(sx_ > 0)), T(-15.35 + sx_, 48.12 + sy_, .003) @ Rz(ang))
    # Table 2: warm wooden square table with breakfast setting (espresso, croissants, juice, newspaper) & bentwood chairs
    t2 = T(-17.45, 48.20, .003) @ Rz(-.05)
    g.merge(PR.cafe_table_square(91, .78, .78, cloth=False), t2)
    g.merge(PR.breakfast(seed=72, z=.742), t2 @ Rz(.4))
    col_box(sk, 'hull_wood_p3_tavolo_nocam_1', (-17.45, 48.20, .4), (.80, .80, .8))
    for s, yy in ((0, 48.82), (math.pi, 47.54)):
        g.merge(PR.bistro_chair(98 + int(s > 0)), T(-17.45 + rng.uniform(-.06, .06), yy, .003) @ Rz(s + rng.uniform(-.18, .18)))
    # Table 3: round marble bistro table with two wine glasses & glowing candle jar
    t3 = T(-19.25, 47.88, .003)
    g.merge(PR.cafe_table_round(92, r=.35, top='marble'), t3)
    g.merge(PR.wine_glass(.40), t3 @ T(-.12, .08, .742)); g.merge(PR.wine_glass(.32), t3 @ T(.14, -.07, .742))
    g.merge(PR.candle_jar(.75), t3 @ T(.01, .02, .742))
    sk.lights.append(light((-19.24, 47.90, .79), 2.0, (1.0, .70, .38), .03))
    col_box(sk, 'hull_wood_p3_tavolo_nocam_2', (-19.25, 47.88, .4), (.74, .74, .8))
    for ang, dx, dy in ((.35, -.15, .58), (math.pi - .25, .18, -.56)):
        g.merge(PR.bistro_chair(102 + int(dx > 0)), T(-19.25 + dx, 47.88 + dy, .003) @ Rz(ang))
    # Standing oak wine barrel beside the storefront corner (ref 04!) topped with bottle & 2 wine glasses
    bm_ = T(-13.68, 47.55, .003)
    g.merge(PC.wine_barrel(seed=14), bm_); col_box(sk, 'hull_wood_p3_botte_nocam', (-13.68, 47.55, .44), (.64, .64, .88))
    g.merge(PR.bottle(.30, seed=19), bm_ @ T(-.06, .04, .845))
    g.merge(PR.wine_glass(.35), bm_ @ T(.09, -.05, .845)); g.merge(PR.wine_glass(.28), bm_ @ T(.05, .10, .845))
    # A-frame chalkboard menu outside Fogalera (ref 04!)
    g.merge(PR.chalkboard(seed=7), T(-14.12, 48.68, .003) @ Rz(math.radians(146)))
    col_box(sk, 'hull_wood_p3_lavagna_nocam', (-14.12, 48.68, .48), (.56, .46, .96))

    # ------------------------------------------------ 12. PROMENADE STREET LIFE: lamps, bicycles, trash bin, boat, seagulls
    for i, x in enumerate((-24.6, -12.35)):
        put_prop(sk, PC.lamp_tall(80 + i), T(x, 51.56, .002), 'street')
        col_box(sk, f'hull_stone_p3_lampione_nocam_{i}', (x, 51.56, 2.4), (.34, .34, 4.8))
    # 2 vintage bicycles leaned casually against the white-and-blue seafront railing (iconic detail of ref 04!)
    for i, (bx_, col_b, yaw_b, lean_b) in enumerate(((-19.95, '#3d637a', .06, .17), (-17.85, '#a83c34', -.08, .19))):
        bm_b = T(bx_, 51.78, .003) @ Rz(yaw_b)
        g.merge(PR.bicycle(seed=30 + i, lean=lean_b, color=col_b, basket=(i == 0)), bm_b)
        col_box(sk, f'hull_iron_p3_bici_nocam_{i}', (bx_, 51.78, .50), (1.72, .48, 1.0), yaw_b)
    # coastal promenade trash bin cleanly east of the lamp post (ref 10!)
    g.merge(PC.trash_bin(seed=9), T(-11.45, 51.62, .003) @ Rz(math.radians(-165)))
    col_box(sk, 'hull_iron_p3_cestino_nocam', (-11.45, 51.62, .48), (.38, .38, .96))
    # watertight wooden rowing boat cleanly clear of the stair cheek wall & nicely framed from the paseo!
    bx, by = -11.45, 56.05; bz = float(hfn(np.array([[bx, by]]))[0]) + .01
    bm_boat = T(bx, by, bz) @ Rz(math.radians(46)) @ Rx(.11)
    bg = PC.boat(5); g.merge(bg, bm_boat)
    sk.col.append(dict(kind='hull', name='hull_wood_p3_barca', pts=apply(bm_boat, bg.arrays()[0])[::9]))
    sk.spots['boat'] = (bx, by, bz)
    # 2 organically sculpted coastal seagulls: one perched squarely on an east railing post, one on the boat's bow bench!
    if len(east_posts) > 1:
        gp_ = east_posts[1]
        g.merge(PC.seagull(seed=3, scale=1.02), T(gp_[0], gp_[1], gp_[2] + .992) @ Rz(math.radians(140)))
    g.merge(PC.seagull(seed=4, scale=.96), bm_boat @ T(1.24, .02, .494) @ Rz(math.radians(-42)))

    sk.spots.update(house_front=(-17.75, YH, 0.0), promenade_east=(-11.0, 49.8, 0.0), promenade_west=(-25.0, 49.6, 0.0), sign=(-13.8, YH - .6, 2.95), cove=(-17.5, 56.0, None))
    return sk
