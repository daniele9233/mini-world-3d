# -*- coding: utf-8 -*-
"""Pizzeria La Mangiatoia (Roma, Via dei Due Ponti - dal 1967) on plateau `riserva_1` (40 x 40 m).
Exact 1:1 floor plan preserved and elevated to Piazza (`piazza.glb`) craftsmanship standard:
1. Via dei Due Ponti street front (y = -20..-11.6): weathered FBM asphalt, travertine curb blocks,
   cast-iron manholes & drain grates, fallen leaves, 4 Piazza-grade Roman palazzine (arch.py/town.py
   mouldings, 3D louvered shutters, recessed windows, iron balconies with corbels & geraniums,
   3D ribbed shop shutters, scalloped striped awnings, neighbourhood shop signs, AC units & pergolas),
   8 multi-section lofted Italian cars + ultra-detailed red Vespa, crosswalk sign, bolted guardrails,
   detailed AMA bins, iconic burgundy oval 'La Mangiatoia · PIZZERIA' pole sign & historic lamp posts.
2. Hero arched entrance tunnel (x = -1.7..1.7, y = -11.6..-3.0): festooned terracotta Cycas urns,
   full-width cast-iron drain grate, herringbone brick walk with sawtooth terracotta borders, 3D diagonal
   wooden lattice walls revealing lush laurel hedges behind, 6 sculpted ground uplights, tensioned cream
   barrel canopy with iron collar joints & 3 longitudinal strings of INDIVIDUAL warm fairy bulbs +
   front arch fairy lights, opening through the animated double wooden door into the hall!
3. Indoor Dining Hall (x = -4.6..+15.8, y = -3.0..+7.0):
   - Left on entry: Photo 2 Bar/CASSA booth, sculpted 4-tap brass beer tower, handled beer mugs,
     mosaic watering can with cascading plant, hanging stemware, vintage green lanterns, CASSA sign,
     & double swing kitchen doors with riveted portholes, brass push-plates & recessed kitchen alcove.
   - 3 m right, on the left (north wall): Photo 4 open wood-fired pizza oven (beige tiled base, natural
     split oak firewood stack, molded terracotta arch, charred logs + embers + organic flames + Margherita
     pizza, 3 framed sepia prints, carved wooden plaque, pizza peels, red-brick grill with iron grate) &
     L-shaped granite pizzaiolo counter (glossy white tiles, recessed sink & faucet, mushroom bowl,
     3 white ceramic plate stacks, refrigerated glass topping vitrine, copper pitchers, braided chilis).
   - La Sala Grande: high-subdivision diagonal cotto floor, oak beams with iron U-brackets & bolts,
     twin metal ceiling ducts with flanged collars & hangers, tall gleaming brass vintage espresso machine
     with eagle finial & pressure gauge on a staved barrel + wheeled oak trolley with draped cloth & baskets,
     gnarled pillars with barometer/clock & curved twin iron sconces, arched diagonal lattice dividers,
     PBD-draped salmon/blush tablecloths with complete tableware, woven rush oak chairs, 4 framed oil
     paintings + black cat painting, brass wall plates, cut wine-barrel rack & backlit wine vitrines.
   - Halfway down on the right (x = +7.4..+10.6, y = -3.0): open double doorway with pleated draped
     curtains flanked by barred geranium windows exiting into the Outdoor Golden-Canopy Veranda!
4. Outdoor Golden-Canopy Veranda (x = +2.6..+15.8, y = -10.4..-3.0): dark timber trusses with 45-deg
   braces & bolted iron plates, tensioned ochre-yellow canvas roof with catenary bay sag & rolled side
   valances, 6 ribbed-glass wrought-iron lanterns (amber & aquamarine), bright warm herringbone brick
   patio, granite tables with organically folded kraft paper, 3-arch wrought-iron garden chairs,
   copper double-tap beer counter & cast-iron fern urn.
5. Traditional Roman terracotta roof over La Mangiatoia with REAL 3D coppi tiles, ridge tiles,
   exposed rafter eaves, copper gutters, downspouts & twin stainless steel chimney stacks!
Authored flat in `L.RESERVED['riserva_1']`, bent onto the planet by `build_roma.py`."""
import math
import numpy as np
from .core import *
from . import (
    arch as A,
    town as TN,
    ground as GR,
    planet_layout as L,
    signs_roma as SR,
    roma_vehicles as RV,
    roma_interior as RI,
    props_table as PT,
    props_pots as PP,
    props_lights as PLG,
    props_fabric as PFAB,
    props_street as PST,
    props_animals as PAN,
    plants as PLNT,
    plants_climb as PCOB,
    plants_trees2 as PT2,
    plants_shrubs as PS,
    plants_pots as PLP,
)
from .props_util import light, rng_, rbox, mulc, bar, rod, revolve, torus, along, circle, rect_section, fillet, age
from .lungomare import col_mesh, col_box, add_plant, put_prop
from .roma_suolo import ground as roma_ground


def _clip_convex_rect(pts, x0, x1, y0, y1):
    """Exact Sutherland-Hodgman clip of a 2D convex polygon to [x0, x1] x [y0, y1]."""
    poly = [tuple(p) for p in pts]
    for fn_in, fn_isect in (
        (lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0] + 1e-12))),
        (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0] + 1e-12))),
        (lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1] + 1e-12), y0)),
        (lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1] + 1e-12), y1)),
    ):
        if not poly:
            return []
        out = []
        s = poly[-1]
        for e in poly:
            if fn_in(e):
                if not fn_in(s):
                    out.append(fn_isect(s, e))
                out.append(e)
            elif fn_in(s):
                out.append(fn_isect(s, e))
            s = e
        poly = out
    return poly


def _tiled_floor(sk, x0, x1, y0, y1, z, tw, th, rng, palette, mat='TERRACOTTA', mortar_hex='#9a8b78',
                 angle=0.0, stagger=0.0, joint=0.0055, dome=0.0016, exclude_fn=None, margin=0.02):
    """Artisan Roman 3D beveled tiled floor with warm shallow lime-sand grout (zero black crevices, zero inverted tiles)."""
    nx_m = max(10, int(round((x1 - x0) / 0.55)))
    ny_m = max(10, int(round((y1 - y0) / 0.55)))
    Xm, Ym = np.meshgrid(np.linspace(x0, x1, nx_m), np.linspace(y0, y1, ny_m), indexing='ij')
    Pm = np.stack([Xm, Ym, np.full_like(Xm, z - 0.0032)], -1)
    sk.g.merge(grid(Pm, 'STONEFINE', hexc(mortar_hex, 0.14), Pm[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))

    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    hx, hy = (x1 - x0) * 0.5, (y1 - y0) * 0.5
    polys = []
    if abs(angle) < 1e-6:
        ny_t = max(1, int(math.ceil((y1 - y0) / th)))
        for j in range(ny_t):
            vy0 = max(y0 + margin, y0 + j * th)
            vy1 = min(y1 - margin, y0 + (j + 1) * th)
            if vy1 - vy0 < 0.05:
                continue
            off = (j % 2) * stagger * tw
            u = x0 - off
            while u < x1 - margin:
                ux0 = max(x0 + margin, u)
                ux1 = min(x1 - margin, u + tw)
                if ux1 - ux0 >= 0.05:
                    cx, cy = (ux0 + ux1) * 0.5, (vy0 + vy1) * 0.5
                    if exclude_fn is None or not exclude_fn(cx, cy):
                        polys.append(np.array([[ux0, vy0], [ux1, vy0], [ux1, vy1], [ux0, vy1]], float))
                u += tw
    else:
        R_b = math.hypot(hx, hy) + max(tw, th)
        ca, sa = math.cos(angle), math.sin(angle)
        us = np.arange(-R_b, R_b + tw, tw)
        vs = np.arange(-R_b, R_b + th, th)
        for j in range(len(vs) - 1):
            v0, v1 = vs[j], vs[j + 1]
            for i in range(len(us) - 1):
                u0, u1 = us[i], us[i + 1]
                pts = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]], float)
                wx = mx + pts[:, 0] * ca - pts[:, 1] * sa
                wy = my + pts[:, 0] * sa + pts[:, 1] * ca
                clipped = _clip_convex_rect(np.c_[wx, wy], x0 + margin, x1 - margin, y0 + margin, y1 - margin)
                if len(clipped) < 3:
                    continue
                P_c = np.asarray(clipped, float)
                cx, cy = float(P_c[:, 0].mean()), float(P_c[:, 1].mean())
                if exclude_fn is not None and exclude_fn(cx, cy):
                    continue
                area = 0.5 * abs(float(np.sum(P_c[:, 0] * np.roll(P_c[:, 1], -1) - np.roll(P_c[:, 0], -1) * P_c[:, 1])))
                if area >= 0.014:
                    polys.append(P_c)

    if not polys:
        return
    pal = np.array(palette)[:, :3]
    g_t = Geo()
    V_all, F_all, T_all, UV_all = [], [], [], []
    v_off = 0
    for P_c in polys:
        # Ensure CCW winding
        ar = 0.5 * float(np.sum(P_c[:, 0] * np.roll(P_c[:, 1], -1) - np.roll(P_c[:, 0], -1) * P_c[:, 1]))
        if ar < 0:
            P_c = P_c[::-1]
        k = len(P_c)
        c2 = P_c.mean(0)
        # Shrink inward by joint/2 along vectors from centroid for crisp clean grout lines
        d2 = P_c - c2
        lens = np.linalg.norm(d2, axis=1, keepdims=True)
        shr = np.maximum(0.25, 1.0 - (joint * 0.72) / np.maximum(lens, 0.03))
        P_out = c2 + d2 * shr
        P_bev = c2 + d2 * np.maximum(0.20, shr - 0.045)
        zt = z + float(rng.uniform(-0.0004, 0.0004))
        V_lo = np.c_[P_out, np.full(k, zt - 0.0042)]
        V_hi = np.c_[P_bev, np.full(k, zt)]
        V_ctr = np.array([[c2[0], c2[1], zt + dome]])
        V_tile = np.vstack([V_lo, V_hi, V_ctr])

        # Gentle artisan terracotta variation (never black!)
        col = pal[int(rng.integers(len(pal)))].copy()
        pat = float(fbm(np.array([[c2[0] * 0.35, c2[1] * 0.35, 0.0]]), 3, 9)[0])
        col = np.clip(col * (1.0 + float(rng.normal(0, 0.042)) + 0.08 * pat), 0.06, 0.98)
        T_tile = np.empty((2 * k + 1, 4))
        T_tile[:, :3] = col
        T_tile[:k, :3] *= 0.86  # soft warm edge bevel shading (no black lines!)
        T_tile[:, 3] = 0.14
        T_tile[:k, 3] = 0.24

        ang_uv = float(rng.uniform(0, TAU))
        cu, su = math.cos(ang_uv), math.sin(ang_uv)
        ou, ov = float(rng.uniform(0, 6)), float(rng.uniform(0, 6))
        rel = V_tile[:, :2] - c2
        uv_v = np.c_[rel[:, 0] * cu - rel[:, 1] * su + ou, rel[:, 0] * su + rel[:, 1] * cu + ov]

        F_tile = []
        for idx in range(k):
            nx_i = (idx + 1) % k
            F_tile.append([v_off + idx, v_off + nx_i, v_off + k + nx_i, v_off + k + idx])
            F_tile.append([v_off + k + idx, v_off + k + nx_i, v_off + 2 * k, -1])
        F_arr = np.asarray(F_tile, int)
        UV_tile = uv_v[np.where(F_arr >= 0, F_arr - v_off, 0)]
        V_all.append(V_tile)
        F_all.append(F_arr)
        T_all.append(T_tile)
        UV_all.append(UV_tile)
        v_off += 2 * k + 1

    g_t.add(np.vstack(V_all), np.vstack(F_all), mat, np.vstack(T_all), np.vstack(UV_all))
    sk.g.merge(g_t)


def _plaster_wall(w, d, h, cx, cy, zc, ext_side, sub=(4, 1, 6), seed=1,
                  in_hex='#f6ecd8', out_hex='#e6d1b3', out_dmg=0.22):
    """Piazza-grade PLASTER wall: luminous hand-troweled Venetian cream-apricot stucco inside (zero crumbling holes!),
    sun-baked weathered Roman stucco with patina & rising damp on exterior side."""
    g = rbox(w, d, h, 0.015, 'PLASTER', hexc(in_hex, 0.0), (cx, cy, zc), sub=sub)
    V = g.V[0]
    n_in = fbm(V * 0.55 + seed, 3, seed)
    n_out = fbm(V * 0.35 + seed * 3.1, 3, seed + 17)
    n_dmg = fbm(V * 0.72 + seed * 5.7, 3, seed + 31)
    c_in = np.asarray(hexc(in_hex, 0.0), float)
    c_out = np.asarray(hexc(out_hex, out_dmg), float)
    t = np.tile(c_in, (len(V), 1))
    # Soft warm sunlit venetian-plaster tonal variation indoors (alpha=0.0 -> zero dark brown plaster holes!)
    t[:, :3] = np.clip(c_in[:3] * (0.96 + 0.06 * n_in)[:, None], 0, 1)
    t[:, 3] = 0.0

    if ext_side == '-x':
        is_ext = V[:, 0] < cx - w * 0.10
    elif ext_side == '+x':
        is_ext = V[:, 0] > cx + w * 0.10
    elif ext_side == '-y':
        is_ext = V[:, 1] < cy - d * 0.10
    elif ext_side == '+y':
        is_ext = V[:, 1] > cy + d * 0.10
    elif ext_side == 'both':
        is_ext = np.ones(len(V), dtype=bool)
    else:
        is_ext = np.zeros(len(V), dtype=bool)

    if is_ext.any():
        damp = np.exp(-np.maximum(V[is_ext, 2] - 0.06, 0.0) / 0.85) * 0.18
        col_e = c_out[:3] * (0.92 + 0.12 * n_out[is_ext])[:, None] * (1.0 - damp)[:, None]
        dmg_e = np.clip(out_dmg * (0.65 + 0.85 * np.maximum(n_dmg[is_ext] + 0.25, 0.0)) + damp * 0.75, 0.06, 0.56)
        t[is_ext, :3] = np.clip(col_e, 0, 1)
        t[is_ext, 3] = dmg_e
    g.T[0] = t
    return g


def _cycas_palm(seed=1, r_spread=0.96):
    """High-detail pinnate radial Cycas / sago palm with textured caudex & arching leaflet fronds."""
    rng = rng_(seed)
    g = Geo()
    # Rough scaly palm caudex trunk
    g.merge(revolve([(0.01, -0.04), (0.14, 0.0), (0.17, 0.12), (0.155, 0.24), (0.12, 0.34), (0.01, 0.38)],
                    'BARK', hexc('#4b3726', 0.28), n=12))
    whorls = [
        (14, 0.22, 0.30, r_spread * 1.04, 0.18, '#234c21'),
        (12, 0.26, 0.62, r_spread * 0.86, 0.22, '#2f622a'),
        (8,  0.30, 1.00, r_spread * 0.58, 0.18, '#3f7a34'),
    ]
    for wi, (nf, z0, elev, flen, droop, col_hex) in enumerate(whorls):
        a0 = float(rng.uniform(0, TAU))
        for k in range(nf):
            a = a0 + k * TAU / nf + float(rng.uniform(-0.07, 0.07))
            el = elev + float(rng.uniform(-0.07, 0.07))
            ln = flen * float(rng.uniform(0.92, 1.08))
            ca, sa = math.cos(a), math.sin(a)
            ns = 9
            ts = np.linspace(0.0, 1.0, ns)
            rr = ts * ln * math.cos(el * 0.72)
            zz = z0 + ts * ln * math.sin(el) - (ts ** 2.1) * (droop + 0.14 * (1 - wi * 0.32))
            ww = 0.014 + 0.118 * (np.sin(np.pi * np.clip(ts, 0.02, 0.99)) ** 0.72) * (1.0 - 0.16 * wi)
            tc = jitter(rng, hexc(col_hex, 0.22), 0.07, 0.012)
            # Central rachis rib
            P_c = np.c_[ca * rr, sa * rr, zz]
            g.merge(rod(P_c, np.linspace(0.010, 0.003, ns), 'LEAF', mulc(tc, 0.85), 4))
            # Pinnate serrated leaflet blade pairs along the rachis!
            P_l = np.c_[ca * rr - sa * ww, sa * rr + ca * ww, zz + ww * 0.28]
            P_r = np.c_[ca * rr + sa * ww, sa * rr - ca * ww, zz + ww * 0.28]
            V = np.vstack([P_l, P_c, P_r])
            F = []
            for j in range(ns - 1):
                F.append([j, j + 1, ns + j + 1, ns + j])
                F.append([ns + j, ns + j + 1, 2 * ns + j + 1, 2 * ns + j])
            tn = np.tile(np.asarray(tc, float), (len(V), 1))
            grad = np.tile(0.74 + 0.38 * ts, 3)
            tn[:, :3] = np.clip(tn[:, :3] * grad[:, None], 0, 1)
            tn[:, 3] = np.tile(0.16 + 0.48 * (ts ** 1.4), 3)
            g.add(V, np.array(F), 'LEAF', tn)
    return g


def _laurel_hedge_block(sk, x0, x1, y0, y1, z0, z1, rng, seed=1, wall_h=0.0, dense=1.0):
    """Trimmed Roman laurel hedge with optional low red-brick wall + lush real instanced leaf_box foliage."""
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    w, d = x1 - x0, y1 - y0
    if wall_h > 0.02:
        sk.g.merge(rbox(w + 0.08, d + 0.08, wall_h, 0.015, 'BRICK', hexc('#a4503e', 0.24),
                        (cx, cy, z0 + wall_h * 0.5), sub=(max(2, int(w // 1.6)), max(1, int(d)), 2)))
        sk.g.merge(rbox(w + 0.16, d + 0.16, 0.075, 0.014, 'STONEFINE', hexc('#d8ccb8', 0.20),
                        (cx, cy, z0 + wall_h + 0.036), sub=(max(2, int(w // 1.6)), 1, 1)))
    hz0 = z0 + wall_h
    hh = z1 - hz0
    if hh <= 0.1:
        return
    nx = max(2, int(round(w / 0.75)))
    ny = max(2, int(round(d / 0.75)))
    nz = max(2, int(round(hh / 0.65)))
    # Inset inner dark foliage core so the exterior silhouette is 100% dense real leaf_box leaves!
    iw, id_, ih = max(0.18, w - 0.14), max(0.18, d - 0.14), max(0.18, hh - 0.08)
    hb = rbox(iw, id_, ih, 0.14, 'LEAF', hexc('#1d3417', 0.12), (cx, cy, hz0 + ih * 0.5), sub=(nx, ny, nz))
    hb.map(lambda P: P + np.c_[
        0.048 * np.sin(P[:, 1] * 3.7 + P[:, 2] * 2.9 + seed),
        0.048 * np.cos(P[:, 0] * 3.5 + P[:, 2] * 3.1 + seed),
        0.036 * np.sin(P[:, 0] * 2.8 + P[:, 1] * 2.6 + seed),
    ])
    V0 = hb.V[0]
    t0 = np.asarray(hb.T[0], float).copy()
    k_top = np.clip((V0[:, 2] - hz0) / max(hh, 0.1), 0, 1)
    t0[:, :3] = np.clip(t0[:, :3] * (0.70 + 0.42 * k_top)[:, None], 0, 1)
    t0[:, 3] = 0.06 * k_top
    hb.T[0] = t0
    sk.g.merge(hb)

    from .plants_templates import TEMPLATES
    from .plants_core import frames as pframes, rdir, leaf_tints
    if 'leaf_box' not in sk.inst:
        sk.inst['leaf_box'] = Instances('leaf_box', TEMPLATES['leaf_box'])
    O_list, D_list = [], []
    step_l = 0.21 / max(0.6, dense)
    nx_l = max(2, int(w / step_l))
    ny_l = max(2, int(d / step_l))
    nz_l = max(2, int(hh / step_l))
    xs_t = np.linspace(x0 + 0.06, x1 - 0.06, nx_l)
    ys_t = np.linspace(y0 + 0.06, y1 - 0.06, ny_l)
    Xt, Yt = np.meshgrid(xs_t, ys_t, indexing='ij')
    Pt = np.c_[Xt.ravel(), Yt.ravel(), np.full(Xt.size, z1 + 0.01)] + rng.normal(0, 0.07, (Xt.size, 3))
    O_list.append(Pt); D_list.append(unit(np.tile([0.0, 0.0, 1.0], (len(Pt), 1)) + rng.normal(0, 0.38, Pt.shape)))
    for sgn, yf in ((-1.0, y0 - 0.01), (1.0, y1 + 0.01)):
        zs_f = np.linspace(hz0 + 0.10, z1 - 0.04, nz_l)
        Xf, Zf = np.meshgrid(xs_t, zs_f, indexing='ij')
        Pf = np.c_[Xf.ravel(), np.full(Xf.size, yf), Zf.ravel()] + rng.normal(0, 0.065, (Xf.size, 3))
        O_list.append(Pf); D_list.append(unit(np.tile([0.0, sgn, 0.30], (len(Pf), 1)) + rng.normal(0, 0.35, Pf.shape)))
    for sgn, xf in ((-1.0, x0 - 0.01), (1.0, x1 + 0.01)):
        zs_s = np.linspace(hz0 + 0.10, z1 - 0.04, nz_l)
        Ys, Zs = np.meshgrid(ys_t, zs_s, indexing='ij')
        Ps = np.c_[np.full(Ys.size, xf), Ys.ravel(), Zs.ravel()] + rng.normal(0, 0.065, (Ys.size, 3))
        O_list.append(Ps); D_list.append(unit(np.tile([sgn, 0.0, 0.30], (len(Ps), 1)) + rng.normal(0, 0.35, Ps.shape)))
    O_all = np.vstack(O_list); D_all = np.vstack(D_list)
    cap = int(1520 * dense)
    if len(O_all) > cap:
        keep_i = rng.choice(len(O_all), cap, replace=False)
        O_all, D_all = O_all[keep_i], D_all[keep_i]
    n_lf = len(O_all)
    lum = np.clip(0.28 + 0.48 * (O_all[:, 2] - hz0) / max(hh, 0.1) + rng.normal(0, 0.09, n_lf), 0.10, 0.94)
    LAUREL = ['#1b3315', '#2a4d1f', '#426b2a', '#648e3c']
    tn_l = leaf_tints(rng, lum, LAUREL, dv=0.08, dead=0.015)
    tn_l4 = np.c_[tn_l[:, :3], np.full(n_lf, 0.28)]
    sk.inst['leaf_box'].put_many(pframes(O_all, D_all, rdir(rng, n_lf), rng.uniform(2.05, 3.05, n_lf)), tn_l4)


def _roman_palazzina(sk, cx, cy, z0, w, d, floors, wall_hex='#d99f72', brick_trim=True, shop_ground=False, pergola=True, seed=0, rects=None):
    """Piazza-grade Roman palazzina (cortina brick or weathered limewash plaster) built using arch.py, town.py & props_fabric.py:
    - Real plaster_fn patina & damage, stone plinth, quoins, molded string courses & rooftop cornice
    - Real recessed windows (arch.window_unit) with stone surrounds, sills & 3D louvered shutters (arch.shutter)
    - Molded stone balconies with S-scroll corbels & wrought-iron belly/scroll railings (arch.balcony)
    - Terracotta balcony planters with real geraniums, AC split outdoor units, copper downspouts
    - Ground-floor Roman shops with 3D ribbed rolling shutters (serrande), scalloped striped awnings (props_fabric.awning)
      and painted neighborhood shop signs!
    - Rooftop parapet terrace with masonry chimneys & wooden pergola with rafters."""
    rng = rng_(seed)
    g = Geo()
    fh = 3.20
    h_tot = floors * fh + 0.65
    trav = hexc('#dfd4c0', 0.22)
    stone_d = hexc('#beb29c', 0.30)
    iron_c = hexc('#24272c', 0.18)
    shut_pal = [hexc('#3d5a46', 0.24), hexc('#5c4230', 0.26), hexc('#466664', 0.24), hexc('#687e5e', 0.24)]
    shut_c = jitter(rng, shut_pal[seed % len(shut_pal)], 0.03)
    frame_c = hexc('#dfd6c4', 0.18)
    wall_mat = 'BRICK' if brick_trim else 'PLASTER'
    base_col = hexc(wall_hex, 0.16)

    # 4 facade frames around rectangle centered at (0, 0):
    # Side 0: front facing +Y (towards Via dei Due Ponti for south palazzi, or -Y for north palazzi)
    # Build in local coordinates centered at (0,0,0), then merge at T(cx, cy, z0)
    # Facade helper in arch.py expects wall plane at y=0, outside at -Y, x left-to-right seen from outside.
    corners = [(-w * 0.5, -d * 0.5), (w * 0.5, -d * 0.5), (w * 0.5, d * 0.5), (-w * 0.5, d * 0.5)]
    # Edges in CCW order: 0=(-Y front), 1=(+X right), 2=(+Y back), 3=(-X left)
    # Note: for south palazzine at y = -22.6, the street-facing side is +Y (side 2)!
    # For north palazzine at y = +19.8, the restaurant-facing side is -Y (side 0)!
    for side in range(4):
        p0 = np.array([corners[side][0], corners[side][1], 0.0])
        p1 = np.array([corners[(side + 1) % 4][0], corners[(side + 1) % 4][1], 0.0])
        L_e = float(np.linalg.norm(p1 - p0))
        ex = (p1 - p0) / L_e
        ey = np.cross([0, 0, 1.0], ex)  # points INWARD; outside is -ey!
        M_f = frame(p0, ex, ey, [0, 0, 1.0])
        is_long = (side in (0, 2))
        is_street_shop = (shop_ground and side == 2)

        # Build wall openings list
        ops = []
        win_specs = []
        if is_long:
            n_win = max(3, int(round(L_e / 3.1)))
            start_fl = 1 if is_street_shop else 0
            for fl in range(start_fl, floors):
                zf = fl * fh + 0.55
                for wi in range(n_win):
                    wx = (wi + 0.5) * (L_e / n_win)
                    is_bal = (fl >= 1)
                    wh_o = 2.15 if is_bal else 1.55
                    z0_o = zf if is_bal else (zf + 0.55)
                    o = dict(x0=wx - 0.54, x1=wx + 0.54, z0=z0_o, z1=z0_o + wh_o, rise=0.0, sill=not is_bal)
                    ops.append(o)
                    win_specs.append((fl, wi, wx, o, is_bal))
        else:
            # Side walls get 1–2 recessed windows per floor so NO bare flat side slabs!
            for fl in range(1, floors):
                zf = fl * fh + 1.05
                wx = L_e * 0.5
                o = dict(x0=wx - 0.44, x1=wx + 0.44, z0=zf, z1=zf + 1.42, rise=0.0, sill=True)
                ops.append(o)
                win_specs.append((fl, 0, wx, o, False))

        # Patinated plaster or cortina brick wall with real cutout holes!
        if wall_mat == 'PLASTER':
            sills = [((o['x0'] + o['x1']) * 0.5, o['z0'] - 0.08, o['x1'] - o['x0'] + 0.28) for o in ops]
            tf = TN.plaster_fn(base_col, h_tot, L_e, damage=0.22, base2=mulc(base_col, 0.94), h2=3.3, seed=seed * 17 + side, sills=sills)
        else:
            def tf(P, _bc=base_col, _sd=seed * 17 + side):
                n = fbm(P * 0.35 + _sd, 3, _sd)
                c = np.asarray(_bc[:3]) * (0.90 + 0.14 * n)[:, None]
                damp = np.exp(-np.maximum(P[:, 2], 0) / 0.85) * 0.25
                return np.c_[np.clip(c * (1.0 - damp)[:, None], 0, 1), np.full(len(P), 0.22)]

        gf = Geo()
        gf.merge(A.wall(0.0, L_e, 0.0, h_tot, ops, wall_mat, tf, du=0.72, uvo=(side * 2.1, 0)))
        # Stone plinth & corner quoins
        gf.merge(A.plinth(0.0, L_e, 0.62, rng, stone_d, [dict(o, sw=0.15) for o in ops if o['z0'] < 0.8]))
        gf.merge(A.quoins(h_tot - 0.25, rng, trav, side=1, z0=0.62))
        # String courses between floors & top rooftop stone cornice
        for fl in range(1, floors):
            gf.merge(A.run_moulding(0.0, L_e, fl * fh + 0.36, 'string', 'STONE', jitter(rng, trav, 0.03), s=0.90))
        gf.merge(A.run_moulding(-0.08, L_e + 0.08, h_tot - 0.38, 'cornice', 'STONE', jitter(rng, trav, 0.03), s=0.95))

        # Windows: stone reveal + surround + casement window + REAL 3D LOUVERED SHUTTERS!
        for fl, wi, wx, o, is_bal in win_specs:
            ww = o['x1'] - o['x0']
            wh_o = o['z1'] - o['z0']
            gf.merge(A.reveal(o, 0.20, 'STONE', lambda P: np.tile(np.array(trav), (len(P), 1)), sill=o['sill']))
            gf.merge(TN.sur_rect(o, 'stone', trav, rng, sw=0.13, t=0.042))
            lit = float(rng.uniform(0.50, 0.92)) if rng.random() < 0.62 else 0.10
            gf.merge(A.window_unit(ww, wh_o, frame_c, rng, lit=lit, panes=3 if wh_o > 1.6 else 2), T(wx, 0.16, o['z0']))
            # Real 3D louvered shutters (varied open / ajar / half / closed!)
            mode = ['open', 'open', 'half', 'ajar', 'closed'][int(rng.integers(5))]
            pw = ww * 0.5
            for s_sh in (-1, 1):
                ang_sh = {
                    'open': math.radians(rng.uniform(168, 176)),
                    'half': math.radians(rng.uniform(100, 145)),
                    'ajar': math.radians(rng.uniform(18, 42)),
                    'closed': math.radians(rng.uniform(0, 4)),
                }[mode]
                leaf = A.shutter(pw - 0.006, wh_o - 0.02, jitter(rng, shut_c, 0.04), rng, louvers=True, pitch=0.085)
                hx = wx + s_sh * ww * 0.5
                y_sh = -0.095 if ang_sh > 1.2 else -0.02
                ms = T(hx, y_sh, o['z0'] + 0.01) @ Rz(ang_sh if s_sh > 0 else -ang_sh) @ (S(-1, 1, 1) if s_sh > 0 else np.eye(4))
                gf.merge(leaf, ms)

        # Full-width Roman balconies with S-scroll corbels, wrought-iron railings, geranium planters & AC split units!
        # Keep ornate scroll/belly railings on the visible front facing Via dei Due Ponti / La Mangiatoia,
        # and sleek plain railings on the unseen outward back side to keep GLB compact (~22 MB)!
        is_visible_front = (side == 2 and cy < 0) or (side == 0 and cy > 0)
        if is_long:
            for fl in range(1, floors):
                zf = fl * fh + 0.50
                bw = L_e - 0.70
                bd = 1.05
                rail_kind = ('scroll' if (seed + fl) % 2 == 0 else 'belly') if is_visible_front else 'plain'
                gf.merge(A.balcony(bw, bd, rng, tint=trav, rail=rail_kind, rh=0.98, corbels=max(3, int(bw / 2.8))),
                         T(L_e * 0.5, 0.0, zf))
                # Terracotta planter boxes with lush geraniums along the balcony!
                n_pl = max(2, int(bw / 3.4))
                for pi_b in range(n_pl):
                    px_b = L_e * 0.5 - bw * 0.38 + pi_b * (bw * 0.76 / max(1, n_pl - 1))
                    gf.merge(PP.planter_box(length=0.88, seed=seed * 31 + fl * 7 + pi_b, depth=0.22, height=0.18),
                             T(px_b, -bd + 0.22, zf + 0.02))
                    # World matrix for instanced geranium plants on the balcony
                    M_pl = T(cx, cy, z0) @ M_f @ T(px_b, -bd + 0.22, zf + 0.20)
                    add_plant(sk, PLP.geranium_box(length=0.82, seed=seed * 53 + fl * 11 + pi_b,
                                                   color=['#c82838', '#e66c84', '#f0ece4'][pi_b % 3], density=0.65, cascade=0.55), M_pl)
                # Realistic outdoor AC split condenser unit tucked neatly on one end of the balcony!
                if fl == 1:
                    ac_x = 0.85 if side == 2 else (L_e - 0.85)
                    gf.merge(rbox(0.76, 0.30, 0.52, 0.014, 'PAINTMETAL', hexc('#dddad0', 0.16), (ac_x, -0.22, zf + 0.52)))
                    gf.merge(revolve([(0.005, -0.01), (0.19, -0.01), (0.19, 0.01), (0.005, 0.01)], 'IRON', hexc('#2c3036', 0.22), n=14),
                             T(ac_x - 0.14, -0.38, zf + 0.52) @ Rx(math.pi / 2))
                    for kl in range(5):
                        gf.merge(box(0.36, 0.01, 0.012, 'IRON', iron_c, c=(ac_x - 0.14, -0.39, zf + 0.40 + kl * 0.06)))

        # Ground-floor Roman neighborhood shops (street-facing side 2): 3D ribbed serrande + scalloped striped awnings + painted shop signs!
        if is_street_shop:
            n_sh = max(2, int(L_e // 4.2))
            shop_keys = ['shop_sign_1', 'shop_sign_2', 'shop_sign_3']
            stripe_pals = [('#efe6d6', '#8c2828'), ('#efe6d6', '#325a46'), ('#efe6d6', '#2c4870')]
            for si in range(n_sh):
                sx = (si + 0.5) * (L_e / n_sh)
                sw = (L_e / n_sh) - 0.90
                # Stone surround around shop bay
                gf.merge(TN.sur_rect(dict(x0=sx - sw * 0.5, x1=sx + sw * 0.5, z0=0.0, z1=2.55, sill=False), 'stone', trav, rng, sw=0.18, t=0.055))
                if si % 2 == 0:
                    # Open illuminated Roman shop window with wooden framing + warm interior glow
                    gf.merge(rbox(sw, 0.14, 2.52, 0.010, 'WOOD', hexc('#3b2416', 0.18), (sx, 0.04, 1.26)))
                    gf.merge(box(sw - 0.22, 0.04, 2.26, 'WINDOW', hexc('#ffe2ac', 0.78), c=(sx, 0.09, 1.28)))
                    for mx_s in (-sw * 0.24, sw * 0.24):
                        gf.merge(rbox(0.05, 0.10, 2.30, 0.005, 'WOOD', hexc('#3b2416', 0.18), (sx + mx_s, 0.03, 1.28)))
                else:
                    # Authentic Italian 3D ribbed metal rolling shutter ('serranda avvolgibile') with slats & lock handle!
                    ser_c = hexc('#c4beb2', 0.22)
                    gf.merge(rbox(sw, 0.08, 2.52, 0.006, 'METAL', mulc(ser_c, 0.85), (sx, 0.06, 1.26)))
                    for zs_r in np.linspace(0.10, 2.46, 20):
                        gf.merge(rbox(sw - 0.06, 0.045, 0.068, 0.006, 'METAL', jitter(rng, ser_c, 0.03), (sx, 0.01, zs_r)))
                    gf.merge(rbox(0.18, 0.06, 0.06, 0.008, 'IRON', iron_c, (sx, -0.02, 0.26)))
                # Painted neighborhood shop fascia sign above the bay!
                if rects is not None:
                    sk_key = shop_keys[(seed + si) % len(shop_keys)]
                    gf.merge(rbox(sw + 0.10, 0.06, 0.56, 0.010, 'WOOD', hexc('#2c1e16', 0.18), (sx, -0.04, 2.94)))
                    RI.sign_quad(gf,
                                 [sx - sw * 0.48, -0.075, 2.70], [sx + sw * 0.48, -0.075, 2.70],
                                 [sx + sw * 0.48, -0.075, 3.18], [sx - sw * 0.48, -0.075, 3.18],
                                 rects[sk_key])
                # Real scalloped striped fabric shop awning from Piazza's props_fabric.py!
                gf.merge(PFAB.awning(width=sw + 0.24, depth=1.18, stripes=stripe_pals[(seed + si) % len(stripe_pals)],
                                     drop=0.22, seed=seed * 19 + si), T(sx, -0.03, 2.66))

        # Copper downspout on facade corner!
        if side in (0, 2):
            gf.merge(A.downspout(0.28, h_tot - 0.15, rng, reach=0.26))
        g.merge(gf, M_f)

    # Rooftop flat Roman terrace floor + low parapet + coping + masonry chimneys + optional wooden pergola!
    par_h = 0.82
    g.merge(rbox(w - 0.30, d - 0.30, 0.12, 0.01, 'STONEFINE', hexc('#cfc5b2', 0.24), (0, 0, h_tot - 0.04), sub=(4, 2, 1)))
    for sy in (-d * 0.5 + 0.14, d * 0.5 - 0.14):
        g.merge(rbox(w, 0.28, par_h, 0.014, 'PLASTER', hexc('#e6d8c0', 0.16), (0, sy, h_tot + par_h * 0.5)))
        g.merge(rbox(w + 0.08, 0.34, 0.07, 0.010, 'STONE', trav, (0, sy, h_tot + par_h + 0.03)))
    for sx in (-w * 0.5 + 0.14, w * 0.5 - 0.14):
        g.merge(rbox(0.28, d - 0.4, par_h, 0.014, 'PLASTER', hexc('#e6d8c0', 0.16), (sx, 0, h_tot + par_h * 0.5)))
        g.merge(rbox(0.34, d - 0.36, 0.07, 0.010, 'STONE', trav, (sx, 0, h_tot + par_h + 0.03)))
    # Traditional tiled Roman chimneys on the roof!
    g.merge(A.chimney(rng, w=0.58, d=0.46, h=1.35), T(-w * 0.32, 0.0, h_tot))
    if w > 12.0:
        g.merge(A.chimney(rng, w=0.52, d=0.44, h=1.15), T(w * 0.34, -0.4, h_tot))
    if pergola:
        pw, pd = w * 0.56, d * 0.62
        z0p = h_tot + 0.04
        tw = hexc('#442d1c', 0.20)
        for sx in (-pw * 0.5, pw * 0.5):
            for sy in (-pd * 0.5, pd * 0.5):
                g.merge(rbox(0.14, 0.14, 2.35, 0.010, 'WOOD', tw, (sx, sy, z0p + 1.18)))
                g.merge(bar([[sx, sy, z0p + 1.80], [sx - math.copysign(0.45, sx), sy, z0p + 2.28]], 0.09, 0.09, 'WOOD', tw, 0.008))
        for ry in (-pd * 0.5, pd * 0.5):
            g.merge(rbox(pw + 0.55, 0.12, 0.16, 0.008, 'WOOD', tw, (0, ry, z0p + 2.32)))
        for rx in np.linspace(-pw * 0.54, pw * 0.54, 11):
            g.merge(rbox(0.07, pd + 0.60, 0.11, 0.007, 'WOOD', tw, (rx, 0, z0p + 2.44)))

    sk.g.merge(g, T(cx, cy, z0))


def _ama_bin(lid_hex='#2d66a8', rects=None):
    """Detailed Roman AMA dumpster: ribbed green body, sloped hinged lid with deposit slot,
    4 swivel wheels, foot pedal, chrome grab bars, reflective red/white chevrons & AMA sticker."""
    g = Geo()
    body_c = hexc('#27402e', 0.22)
    lid_c = hexc(lid_hex, 0.16)
    iron_c = hexc('#1c1e22', 0.20)
    chrome = hexc('#cfd4da', 0.10)

    # Main tapered body + vertical stiffening ribs
    g.merge(rbox(1.48, 0.94, 1.00, 0.045, 'PAINTMETAL', body_c, (0, 0, 0.60)))
    for rx in (-0.54, -0.22, 0.22, 0.54):
        g.merge(rbox(0.055, 0.98, 0.88, 0.012, 'PAINTMETAL', mulc(body_c, 0.92), (rx, 0, 0.60)))
    # Sloped double-pitch lid with recessed waste deposit slot
    g.merge(rbox(1.54, 0.98, 0.22, 0.045, 'PAINTMETAL', lid_c, (0, 0, 1.18)))
    g.merge(rbox(1.48, 0.72, 0.14, 0.035, 'PAINTMETAL', lid_c, (0, 0.04, 1.32)))
    g.merge(rbox(0.92, 0.12, 0.16, 0.010, 'IRON', hexc('#121416', 0.28), (0, -0.44, 1.18)))
    # 4 heavy-duty caster wheels + front foot pedal bar + side grab handles
    for sx in (-0.56, 0.56):
        for sy in (-0.34, 0.34):
            g.merge(revolve([(0.005, -0.024), (0.085, -0.024), (0.085, 0.024), (0.005, 0.024)], 'IRON', iron_c, n=12),
                    T(sx, sy, 0.085) @ Rx(math.pi / 2))
        g.merge(rod([[sx * 1.35, -0.25, 0.88], [sx * 1.35, 0.25, 0.88]], 0.015, 'METAL', chrome, 6))
    g.merge(rod([[-0.38, -0.46, 0.14], [-0.38, -0.60, 0.14], [0.38, -0.60, 0.14], [0.38, -0.46, 0.14]], 0.016, 'METAL', chrome, 6))
    # Reflective red/white hazard stripes on both front corners (exact photo_5!)
    for sx in (-0.64, 0.64):
        for kz in range(4):
            col_s = hexc('#d82424', 0.06) if kz % 2 == 0 else hexc('#f2f0ea', 0.06)
            g.merge(box(0.11, 0.02, 0.09, 'PAINTMETAL', col_s, c=(sx, -0.478, 0.42 + kz * 0.10)))
    # Official AMA ROMA front sticker mapped via SIGN_ROMA
    if rects is not None:
        RI.sign_quad(g, [-0.26, -0.482, 0.42], [0.26, -0.482, 0.42], [0.26, -0.482, 0.84], [-0.26, -0.482, 0.84], rects['ama_sticker'])
    return g


def build(seed=67):
    """Build Pizzeria La Mangiatoia (exact 1:1 floor plan elevated to Piazza quality standard)."""
    rng = rng_(seed)
    sk = TN.Sink()
    rects = SR.rects()
    iron_dark = hexc('#222428', 0.16)

    # ================================================================
    # 1. PLATEAU BASE + VIA DEI DUE PONTI STREET FRONT (y = -20..-11.6)
    # ================================================================
    xs_b = np.linspace(-20.4, 20.4, 25)
    ys_b = np.linspace(-20.4, 20.4, 25)
    Xb, Yb = np.meshgrid(xs_b, ys_b, indexing='ij')
    Pb = np.stack([Xb, Yb, np.full_like(Xb, 0.015)], -1)
    tb = np.tile(np.asarray(hexc('#54683b', 0.18), float), (Xb.size, 1))
    n_b = fbm(Pb.reshape(-1, 3) * 0.18, 3, seed)
    tb[:, :3] = np.clip(tb[:, :3] * (1.0 + 0.10 * n_b)[:, None], 0, 1)
    sk.g.merge(grid(Pb, 'GROUND', tb.reshape(Xb.shape + (4,)), Pb[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))

    xs_a = np.linspace(-3.8, 3.8, 7)
    ys_a = np.linspace(-22.5, -18.8, 5)
    Xa, Ya = np.meshgrid(xs_a, ys_a, indexing='ij')
    Pa = np.stack([Xa, Ya, np.full_like(Xa, 0.032)], -1)
    sk.g.merge(grid(Pa, 'GRAVEL', hexc('#cfc5b0', 0.14), Pa[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))

    # High-subdivision weathered Roman asphalt with tonal FBM patches & darker curb wear!
    xs_r = np.linspace(-20.2, 20.2, 43)
    ys_r = np.linspace(-19.0, -13.2, 11)
    Xr, Yr = np.meshgrid(xs_r, ys_r, indexing='ij')
    Pr = np.stack([Xr, Yr, np.full_like(Xr, 0.038)], -1)
    n_as = fbm(Pr.reshape(-1, 3) * 0.28 + 3.0, 3, seed + 2)
    n_patch = fbm(Pr.reshape(-1, 3) * 0.65 + 7.0, 2, seed + 5)
    tr = np.tile(np.asarray(hexc('#323438', 0.16), float), (Xr.size, 1))
    # Subtle darker tire-track bands + lighter sun-bleached center + bitumen repair patches
    track = np.exp(-((Yr.ravel() + 15.2) / 0.55) ** 2) + np.exp(-((Yr.ravel() + 17.0) / 0.55) ** 2)
    patch = (n_patch > 0.28).astype(float) * 0.12
    tr[:, :3] = np.clip(tr[:, :3] * (1.0 + 0.12 * n_as - 0.09 * track - patch)[:, None], 0, 1)
    sk.g.merge(grid(Pr, 'ASPHALT', tr.reshape(Xr.shape + (4,)), Pr[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))

    # Slightly weathered crosswalk & lane dashes
    white_paint = hexc('#e8e4da', 0.12)
    for lx in (-16.0, -11.5, -7.0, 7.0, 11.5, 16.0):
        sk.g.merge(rbox(2.4, 0.14, 0.010, 0.002, 'STONEFINE', jitter(rng, white_paint, 0.04), (lx, -16.1, 0.048), sub=(5, 1, 1)))
    for zi, zx in enumerate(np.linspace(-2.1, 2.1, 7)):
        sk.g.merge(rbox(0.42, 3.6, 0.010, 0.002, 'STONEFINE', jitter(rng, white_paint, 0.05), (zx, -16.1, 0.048), sub=(2, 8, 1)))

    # Sidewalks + INDIVIDUAL TRAVERTINE CURB BLOCKS (Piazza stone-block craft!)
    curb_pal = [hexc('#cfc6b4', 0.20), hexc('#c4baa8', 0.22), hexc('#d8cfc0', 0.18), hexc('#bab09e', 0.24)]
    for y0_s, y1_s in ((-20.0, -19.0), (-13.2, -11.6)):
        xs_sw = np.linspace(-20.2, 20.2, 33)
        ys_sw = np.linspace(y0_s, y1_s, 4)
        Xs, Ys = np.meshgrid(xs_sw, ys_sw, indexing='ij')
        Ps = np.stack([Xs, Ys, np.full_like(Xs, 0.085)], -1)
        n_sw = fbm(Ps.reshape(-1, 3) * 0.45, 3, seed + 9)
        tsw = np.tile(np.asarray(hexc('#bab1a2', 0.22), float), (Xs.size, 1))
        tsw[:, :3] = np.clip(tsw[:, :3] * (1.0 + 0.08 * n_sw)[:, None], 0, 1)
        sk.g.merge(grid(Ps, 'STONEFINE', tsw.reshape(Xs.shape + (4,)), Ps[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))
        y_curb = y1_s if y0_s < -16 else y0_s
        # Individual beveled travertine curb stones (0.88 m each with natural joints!)
        x_c = -20.0
        while x_c < 19.6:
            bl = float(rng.uniform(0.78, 0.96))
            xc_mid = x_c + bl * 0.5
            # Gently lower curb right in front of the entrance ramp (-1.75..1.75 on north sidewalk)
            is_drop = (y_curb > -15.0 and abs(xc_mid) < 1.85)
            zh_c = 0.058 if is_drop else 0.095
            sk.g.merge(rbox(bl - 0.012, 0.19, zh_c, 0.014, 'STONE', jitter(rng, curb_pal[int(rng.integers(4))], 0.04),
                            (xc_mid, y_curb, 0.036 + zh_c * 0.42)))
            x_c += bl

    # Cast-iron street manholes & roadside stormwater drain grates (from Piazza's props_street.py!)
    for mx_h, my_h in ((-8.2, -16.2), (8.6, -15.9), (-1.2, -17.8)):
        sk.g.merge(PST.manhole(r=0.33, seed=int(abs(mx_h) * 10)), T(mx_h, my_h, 0.044))
    for dx_g, dy_g in ((-4.8, -13.45), (5.0, -13.45), (-5.2, -18.75), (5.4, -18.75)):
        sk.g.merge(PST.drain_grate(w=0.32, l=0.58, seed=int(abs(dx_g) * 10)), T(dx_g, dy_g, 0.046) @ Rz(math.pi / 2))

    # Subtle scattered fallen autumn/olive leaves along the curbs & near the laurel hedge!
    leaf_cols = [hexc('#8c6838', 0.25), hexc('#a6783e', 0.25), hexc('#6b5230', 0.25), hexc('#5c6632', 0.22)]
    for kl in range(55):
        lx_f = float(rng.uniform(-16.0, 16.0))
        ly_f = -13.38 + float(rng.uniform(-0.35, 0.25)) if kl % 3 != 0 else -18.85 + float(rng.uniform(-0.25, 0.35))
        sk.g.merge(rbox(0.055, 0.032, 0.005, 0.002, 'LEAF', leaf_cols[kl % 4], (0, 0, 0)),
                   T(lx_f, ly_f, 0.045 if abs(ly_f + 16.1) < 2.8 else 0.090) @ Rz(float(rng.uniform(0, TAU))))

    # Walkable ground that follows the curve of the planet (roma_suolo.py) + overhead ceiling colliders
    Vg, Tg = roma_ground()
    g_col = Geo(); g_col.add(Vg, np.c_[Tg, -np.ones(len(Tg), int)], 'STONE', WHITE)
    col_mesh(sk, 'col_stone_roma_ground', g_col)
    col_box(sk, 'hull_stone_roma_ceil_tunnel', (0.0, -6.35, 3.55), (3.6, 7.0, 0.45))
    col_box(sk, 'hull_stone_roma_ceil_sala', (5.6, 2.0, 4.05), (21.0, 10.6, 0.55))
    col_box(sk, 'hull_stone_roma_ceil_veranda', (9.2, -6.7, 3.35), (13.6, 7.8, 0.55))

    # Street-front red-brick wall + lush leafy laurel hedges
    _laurel_hedge_block(sk, -19.2, -2.25, -11.65, -10.55, 0.06, 2.52, rng, seed=11, wall_h=0.52, dense=1.15)
    _laurel_hedge_block(sk, 2.25, 19.2, -11.65, -10.55, 0.06, 2.52, rng, seed=12, wall_h=0.52, dense=1.15)
    col_box(sk, 'hull_stone_roma_hedge_sw', (-10.7, -11.1, 1.25), (17.0, 1.15, 2.5))
    col_box(sk, 'hull_stone_roma_hedge_se', (10.7, -11.1, 1.25), (17.0, 1.15, 2.5))

    # Iconic tall burgundy-red oval street pole sign: 'La Mangiatoia · PIZZERIA' (with scrolled bracket + dual gooseneck lamps!)
    px_s, py_s = -3.35, -12.05
    pole_c = hexc('#202226', 0.16)
    sk.g.merge(rod([[px_s, py_s, 0.06], [px_s, py_s, 3.92]], 0.046, 'IRON', pole_c, 12))
    sk.g.merge(revolve([(0.01, 0), (0.16, 0), (0.16, 0.08), (0.11, 0.15), (0.075, 0.24), (0.055, 0.30)], 'IRON', pole_c, n=14), T(px_s, py_s, 0.06))
    ow, oh, od = 2.08, 0.98, 0.11
    n_ov = 32
    angs = np.linspace(0, TAU, n_ov, endpoint=False)
    ov_x = np.cos(angs) * (ow * 0.5)
    ov_z = np.sin(angs) * (oh * 0.5)
    burg = hexc('#681622', 0.10)
    V_rim = np.vstack([
        np.c_[px_s + ov_x, np.full(n_ov, py_s - od * 0.5), 3.94 + ov_z],
        np.c_[px_s + ov_x, np.full(n_ov, py_s + od * 0.5), 3.94 + ov_z],
    ])
    F_rim = np.array([[i, (i + 1) % n_ov, n_ov + (i + 1) % n_ov, n_ov + i] for i in range(n_ov)])
    sk.g.add(V_rim, F_rim, 'PAINTMETAL', burg)
    u0, v0_, u1, v1_ = rects['oval_pole']
    for sgn in (-1, 1):
        yf = py_s + sgn * (od * 0.5 + 0.004)
        V_d = np.vstack([[px_s, yf, 3.94], np.c_[px_s + ov_x, np.full(n_ov, yf), 3.94 + ov_z]])
        u_c, v_c = (u0 + u1) * 0.5, (v0_ + v1_) * 0.5
        du, dv = (u1 - u0) * 0.5 * (-sgn), (v1_ - v0_) * 0.5
        uv_ring = np.c_[u_c + np.cos(angs) * du, v_c + np.sin(angs) * dv]
        F_d, UV_d = [], []
        for i in range(n_ov):
            j = (i + 1) % n_ov
            if sgn < 0:
                F_d.append([0, 1 + i, 1 + j, -1]); UV_d.append([[u_c, v_c], uv_ring[i], uv_ring[j], [u_c, v_c]])
            else:
                F_d.append([0, 1 + j, 1 + i, -1]); UV_d.append([[u_c, v_c], uv_ring[j], uv_ring[i], [u_c, v_c]])
        sk.g.add(V_d, np.array(F_d), 'SIGN_ROMA', (1, 1, 1, 0), np.array(UV_d))
    # Gooseneck lamp illuminating the oval sign
    sk.g.merge(rod(catmull([[px_s, py_s - 0.04, 4.46], [px_s, py_s - 0.24, 4.66], [px_s, py_s - 0.44, 4.56], [px_s, py_s - 0.46, 4.46]], 2), 0.011, 'IRON', pole_c, 7))
    sk.g.merge(revolve([(0.01, 0.06), (0.075, 0.01), (0.08, 0.0), (0.07, 0.0)], 'IRON', pole_c, n=12), T(px_s, py_s - 0.46, 4.42))
    sk.g.merge(sphere(0.042, 'LAMP', hexc('#ffd28a', 1.25), 1, (1, 1, 0.7), (px_s, py_s - 0.46, 4.42)))
    sk.lights.append(light((px_s, py_s - 0.55, 4.35), 48.0, hexc('#ffcf86')[:3], 0.25))
    col_box(sk, 'hull_stone_roma_nocam_pole', (px_s, py_s, 1.5), (0.28, 0.28, 3.0))

    for sx_p, key_p, pw, ph in ((4.8, 'hedge_pizzeria', 1.55, 0.46), (-7.8, 'hedge_ristorante', 1.28, 0.46)):
        yp, zp = -11.72, 1.48
        sk.g.merge(rbox(pw + 0.06, 0.05, ph + 0.06, 0.008, 'PAINTMETAL', burg, (sx_p, yp + 0.025, zp)))
        RI.sign_quad(sk.g, [sx_p - pw * 0.5, yp - 0.003, zp - ph * 0.5], [sx_p + pw * 0.5, yp - 0.003, zp - ph * 0.5],
                     [sx_p + pw * 0.5, yp - 0.003, zp + ph * 0.5], [sx_p - pw * 0.5, yp - 0.003, zp + ph * 0.5], rects[key_p])

    # Historic Roman wrought-iron double-arm street lamp posts (Piazza PLG.lamp_post!)
    for lx, ly in ((-11.2, -12.35), (11.2, -12.35), (-11.0, -19.45), (11.0, -19.45)):
        put_prop(sk, PLG.lamp_post(seed=int(abs(lx) + abs(ly)), arms=2, height=3.85, sides=4, power=0.92), T(lx, ly, 0.085))
        sk.lights.append(light((lx, ly, 3.78), 110.0, hexc('#ffc772')[:3], 0.28))
        col_box(sk, f'hull_stone_roma_nocam_lamp_{int(lx)}_{int(abs(ly))}', (lx, ly, 1.8), (0.34, 0.34, 3.6))

    # ================================================================
    # 2. HERO ARCHED ENTRANCE TUNNEL (x = -1.70..1.70, y = -11.6..-3.0) — EXACT PHOTO 1!
    # ================================================================
    # Real 3D beveled Roman brick walkway over warm sand-lime mortar joints
    tunnel_pal = [hexc(c) for c in ('#ce9078', '#c4866e', '#d89b82', '#ba7c64', '#d0967e')]
    _tiled_floor(sk, -1.72, 1.72, -11.75, -2.95, 0.072, 0.38, 0.22, rng, tunnel_pal,
                 mat='BRICK', mortar_hex='#94867a', angle=0.0, stagger=0.5, joint=0.006, dome=0.0018)
    # Continuous terracotta curb rails + angled sawtooth edging bricks along both sides (Photo 1 & photo_2!)
    for sx in (-1, 1):
        sk.g.merge(rbox(0.08, 8.6, 0.11, 0.010, 'TERRACOTTA', hexc('#9e4e38', 0.22), (sx * 1.72, -7.3, 0.11)))
        for iy in range(30):
            by = -11.45 + iy * 0.285
            sk.g.merge(rbox(0.13, 0.19, 0.14, 0.014, 'TERRACOTTA', jitter(rng, hexc('#bf6a4b', 0.20), 0.06), (0, 0, 0)),
                       T(sx * 1.65, by, 0.12) @ Rz(sx * 0.44))

    # Full-width cast-iron drainage grate right across the entrance threshold (Photo 1 & photo_3!)
    for gx_gr in np.linspace(-1.45, 1.45, 6):
        sk.g.merge(PST.drain_grate(w=0.26, l=0.58, seed=int(abs(gx_gr) * 10)), T(gx_gr, -11.60, 0.082) @ Rz(math.pi / 2))

    # Giant festooned terracotta urns with lush pinnate Cycas palms framing the entrance (photo_3!)
    for pi, sx in enumerate((-2.18, 2.18)):
        py_p = -11.05
        sk.g.merge(PP.terracotta_pot(kind='festoon', size=0.92, seed=40 + pi), T(sx, py_p, 0.08))
        sh_p = PP.pot_info('festoon', 0.92)['soil_z']
        sk.g.merge(_cycas_palm(seed=50 + pi, r_spread=0.98), T(sx, py_p, 0.08 + sh_p - 0.04))
        col_box(sk, f'hull_stone_roma_nocam_cycas_{pi}', (sx, py_p, 0.65), (0.95, 0.95, 1.25))

    # Lush laurel hedges behind BOTH tunnel sides (stopped at y = -3.35 so ZERO leaves clip inside the south wall!)
    _laurel_hedge_block(sk, -3.12, -1.94, -10.5, -3.36, 0.06, 2.62, rng, seed=21, dense=1.2)
    _laurel_hedge_block(sk, 1.94, 3.12, -10.5, -3.36, 0.06, 2.62, rng, seed=22, dense=1.2)
    col_box(sk, 'hull_stone_roma_hedge_tw', (-2.50, -6.75, 1.3), (1.15, 7.6, 2.6))
    col_box(sk, 'hull_stone_roma_hedge_te', (2.50, -6.75, 1.3), (1.15, 7.6, 2.6))

    # Open diagonal wooden/iron trellis screens lining the tunnel walls (x = +-1.74, y = -9.7..-3.0, z = 0.22..2.38!)
    lat_c = hexc('#222a22', 0.20)
    for sx in (-1, 1):
        xl = sx * 1.74
        for k_l in range(-4, 24):
            y_a = -9.70 + k_l * 0.34
            for sgn_d in (1, -1):
                z_a, z_b = 0.22, 2.38
                y_b = y_a + sgn_d * (z_b - z_a) * 0.85
                ts = np.linspace(0, 1, 12)
                yy = y_a + (y_b - y_a) * ts
                zz = z_a + (z_b - z_a) * ts
                ok = (yy >= -9.72) & (yy <= -3.02)
                if ok.sum() >= 2:
                    i0, i1 = np.where(ok)[0][[0, -1]]
                    sk.g.merge(bar([[xl, yy[i0], zz[i0]], [xl, yy[i1], zz[i1]]], 0.018, 0.014, 'IRON', lat_c, 0.002))

    # 6 Sculpted ground uplights (angled metal spotlight cylinder + glare hood + glowing warm lens!)
    for uy in (-9.15, -6.60, -4.15):
        for sx in (-1.54, 1.54):
            m_up = T(sx, uy, 0.08) @ Rz(0 if sx < 0 else math.pi) @ Ry(-0.32)
            sk.g.merge(revolve([(0.005, 0), (0.055, 0), (0.055, 0.015), (0.032, 0.025), (0.044, 0.13), (0.048, 0.155), (0.042, 0.155)],
                               'IRON', iron_dark, n=12), m_up)
            sk.g.merge(sphere(0.036, 'LAMP', hexc('#ffc668', 1.45), 1, (1, 1, 0.55), (0, 0, 0.135)), m_up)
            sk.lights.append(light((sx * 0.84, uy, 0.44), 30.0, hexc('#ffc46a')[:3], 0.18))

    # Arched cream barrel canopy with iron rib joints, subtle bay-sag canvas & 3 STRINGS OF INDIVIDUAL WARM BULBS!
    tw_half, ty0, ty1, z_sp, r_arch = 1.72, -9.75, -2.95, 2.38, 1.15
    cream_canv = hexc('#ece0c8', 0.10)
    n_arc = 19
    th_a = np.linspace(0, math.pi, n_arc)
    ax_p = -np.cos(th_a) * tw_half
    az_p = z_sp + np.sin(th_a) * r_arch
    rib_ys = np.linspace(ty0, ty1, 6)
    for ry in rib_ys:
        for sx in (-tw_half, tw_half):
            sk.g.merge(rod([[sx, ry, 0.06], [sx, ry, z_sp]], 0.026, 'IRON', iron_dark, 8))
            # Riveted iron joint collar where vertical post meets arched rib
            sk.g.merge(rbox(0.075, 0.075, 0.11, 0.010, 'IRON', iron_dark, (sx, ry, z_sp)))
        sk.g.merge(rod(np.c_[ax_p, np.full(n_arc, ry), az_p], 0.024, 'IRON', iron_dark, 8))
    for sx in (-tw_half, tw_half):
        sk.g.merge(rod([[sx, ty0, z_sp], [sx, ty1, z_sp]], 0.024, 'IRON', iron_dark, 8))
    # Subtle longitudinal purlins under the canvas
    for a_deg in (45.0, 90.0, 135.0):
        ar = math.radians(a_deg)
        sk.g.merge(rod([[-math.cos(ar) * tw_half, ty0, z_sp + math.sin(ar) * r_arch],
                        [-math.cos(ar) * tw_half, ty1, z_sp + math.sin(ar) * r_arch]], 0.016, 'IRON', iron_dark, 6))

    # Tensioned barrel canvas with subtle dip between iron rib bays + seam folds!
    ys_can = np.linspace(ty0, ty1, 21)
    Th, Yc = np.meshgrid(th_a, ys_can, indexing='ij')
    bay_phase = ((Yc - ty0) / ((ty1 - ty0) / 5.0)) * math.pi
    sag_c = -0.018 * np.abs(np.sin(bay_phase)) * np.sin(Th)
    Pc_top = np.stack([-np.cos(Th) * (tw_half + 0.022), Yc, z_sp + np.sin(Th) * (r_arch + 0.022) + sag_c], -1)
    Pc_bot = np.stack([-np.cos(Th) * (tw_half - 0.018), Yc, z_sp + np.sin(Th) * (r_arch - 0.018) + sag_c], -1)
    sk.g.merge(grid(Pc_top, 'FABRIC', cream_canv, 'arc').facing(np.array([0, 0, 1.0])))
    sk.g.merge(grid(Pc_bot, 'FABRIC', mulc(cream_canv, 0.94), 'arc').facing(np.array([0, 0, -1.0])))

    # Front arched gable valance + 'La Mangiatoia · dal 1967' scroll crest + front perimeter fairy bulbs!
    V_gab = np.vstack([[0.0, ty0, z_sp], np.c_[ax_p, np.full(n_arc, ty0), az_p]])
    F_gab = np.array([[0, 1 + i, 2 + i, -1] for i in range(n_arc - 1)])
    sk.g.add(V_gab, F_gab, 'FABRIC', cream_canv)
    sk.g.add(V_gab + [0, 0.025, 0], F_gab[:, [0, 2, 1, 3]], 'FABRIC', mulc(cream_canv, 0.92))
    sw_c, sh_c, zc_mid = 2.68, 0.65, z_sp + 0.56
    sk.g.merge(rbox(sw_c + 0.06, 0.05, sh_c + 0.06, 0.010, 'WOOD', hexc('#4a301e', 0.16), (0, ty0 - 0.025, zc_mid)))
    RI.sign_quad(sk.g, [-sw_c * 0.5, ty0 - 0.054, zc_mid - sh_c * 0.5], [sw_c * 0.5, ty0 - 0.054, zc_mid - sh_c * 0.5],
                 [sw_c * 0.5, ty0 - 0.054, zc_mid + sh_c * 0.5], [-sw_c * 0.5, ty0 - 0.054, zc_mid + sh_c * 0.5], rects['scroll_crest'])
    sk.lights.append(light((0.0, ty0 - 0.85, zc_mid + 0.25), 55.0, hexc('#ffd48e')[:3], 0.25))

    # 3 LONGITUDINAL STRINGS OF INDIVIDUAL WARM BULBS ALONG THE BARREL VAULT (Photo 1! Zero laser tubes!)
    bulb_tpl = PLG.string_bulb(power=1.15, tint='#ffcf80', r=0.021, seg=8)
    for a_deg in (56.0, 90.0, 124.0):
        ar = math.radians(a_deg)
        lx_f = -math.cos(ar) * (tw_half - 0.07)
        lz_f = z_sp + math.sin(ar) * (r_arch - 0.07)
        # Thin black festoon wire cable
        sk.g.merge(rod([[lx_f, ty0 + 0.14, lz_f], [lx_f, ty1 - 0.06, lz_f]], 0.0055, 'IRON', iron_dark, 5))
        # 18 individual warm glass festoon bulbs per row!
        for by_b in np.linspace(ty0 + 0.28, ty1 - 0.22, 18):
            sk.g.merge(bulb_tpl, T(lx_f, by_b, lz_f))
    # Front arch perimeter twinkle bulbs (exact Photo 1!)
    for a_b in np.linspace(math.radians(12), math.radians(168), 17):
        sk.g.merge(sphere(0.018, 'LAMP', hexc('#ffe0a0', 1.30), 1, (1, 1, 1),
                          (-math.cos(a_b) * (tw_half + 0.025), ty0 - 0.022, z_sp + math.sin(a_b) * (r_arch + 0.025))))
    # Warm center ribbed lantern hanging mid-tunnel + soft distributed Cycles lights
    sk.g.merge(RI.pendant_lantern(z_sp + r_arch - 0.04, 2.74, '#ffce7a', 1.15), T(0, -6.35, 0))
    for fy_l in (-8.4, -6.35, -4.1):
        sk.lights.append(light((0.0, fy_l, 2.88), 52.0, hexc('#ffe4b4')[:3], 0.32))

    # ================================================================
    # 3. INDOOR HALL — LA SALA GRANDE (x = -4.6..+15.8, y = -3.0..+7.0) — EXACT 1:1 FLOOR PLAN!
    # ================================================================
    rx0, rx1, ry0, ry1 = -4.6, 15.8, -3.0, 7.0
    rw, rd = rx1 - rx0, ry1 - ry0
    wh = 3.88
    wt = 0.34
    dado_wood = hexc('#623e26', 0.14)
    dado_trim = hexc('#7a4e30', 0.12)
    beam_wood = hexc('#4c301e', 0.14)

    # Real 3D beveled 45-degree DIAGONAL ROMAN TERRACOTTA COTTO TILES with warm Roman lime-sand grout!
    # Excludes closed NW kitchen/storage block (x < 0.58 and y > 3.12).
    cotto_pal = [hexc(c) for c in ('#d28b5e', '#c88052', '#da9568', '#bf784c', '#d59064', '#cc8658')]
    _tiled_floor(sk, rx0 + 0.14, rx1 - 0.14, ry0 + 0.14, ry1 - 0.14, 0.078, 0.50, 0.50, rng, cotto_pal,
                 mat='TERRACOTTA', mortar_hex='#9e8e7a', angle=math.pi / 4.0, joint=0.0055, dome=0.0014,
                 exclude_fn=lambda cx, cy: (cx < 0.58) and (cy > 3.12))

    # ---- WEST, NORTH & EAST WALLS (Piazza PLASTER: warm Roman ivory inside, weathered stucco outside!)
    sk.g.merge(_plaster_wall(wt, rd + 0.34, wh + 0.02, rx0, (ry0 + ry1) * 0.5, (wh + 0.02) * 0.5 + 0.07, '-x', sub=(1, 10, 6), seed=101))
    sk.g.merge(rbox(0.045, rd - 0.18, 1.02, 0.005, 'WOOD', dado_wood, (rx0 + wt * 0.5 + 0.018, (ry0 + ry1) * 0.5, 0.58), sub=(1, 10, 2)))
    sk.g.merge(_plaster_wall(rw + 0.34, wt, wh + 0.02, (rx0 + rx1) * 0.5, ry1, (wh + 0.02) * 0.5 + 0.07, '+y', sub=(18, 1, 6), seed=102))
    sk.g.merge(rbox(rw - 0.18, 0.045, 1.02, 0.005, 'WOOD', dado_wood, ((rx0 + rx1) * 0.5, ry1 - wt * 0.5 - 0.018, 0.58), sub=(18, 1, 2)))
    sk.g.merge(_plaster_wall(wt, rd + 0.34, wh + 0.02, rx1, (ry0 + ry1) * 0.5, (wh + 0.02) * 0.5 + 0.07, '+x', sub=(1, 10, 6), seed=103))
    sk.g.merge(rbox(0.045, rd - 0.18, 1.02, 0.005, 'WOOD', dado_wood, (rx1 - wt * 0.5 - 0.018, (ry0 + ry1) * 0.5, 0.58), sub=(1, 10, 2)))
    # Molded chair-rail cap atop dark-oak dado wainscoting
    sk.g.merge(rbox(0.065, rd - 0.16, 0.045, 0.008, 'WOOD', hexc('#523420', 0.16), (rx0 + wt * 0.5 + 0.024, (ry0 + ry1) * 0.5, 1.10), sub=(1, 8, 1)))
    sk.g.merge(rbox(rw - 0.16, 0.065, 0.045, 0.008, 'WOOD', hexc('#523420', 0.16), ((rx0 + rx1) * 0.5, ry1 - wt * 0.5 - 0.024, 1.10), sub=(12, 1, 1)))
    sk.g.merge(rbox(0.065, rd - 0.16, 0.045, 0.008, 'WOOD', hexc('#523420', 0.16), (rx1 - wt * 0.5 - 0.024, (ry0 + ry1) * 0.5, 1.10), sub=(1, 8, 1)))

    # ---- CLOSED FRONT WALL AHEAD OF ENTRANCE DOOR (User floor-plan fix: solid wall at y = +3.12 from West wall to brick grill at x = +0.62!)
    fw_y, fw_x1 = 3.12, 0.62
    fw_w = fw_x1 - rx0
    sk.g.merge(_plaster_wall(fw_w + 0.16, wt, wh + 0.02, (rx0 + fw_x1) * 0.5, fw_y, (wh + 0.02) * 0.5 + 0.07, 'none', sub=(8, 1, 6), seed=108))
    sk.g.merge(rbox(fw_w - 0.06, 0.045, 1.02, 0.005, 'WOOD', dado_wood, ((rx0 + fw_x1) * 0.5, fw_y - wt * 0.5 - 0.018, 0.58), sub=(6, 1, 2)))
    sk.g.merge(rbox(fw_w - 0.04, 0.065, 0.045, 0.008, 'WOOD', hexc('#523420', 0.16), ((rx0 + fw_x1) * 0.5, fw_y - wt * 0.5 - 0.024, 1.10), sub=(6, 1, 1)))
    # North-South return wall from y = +3.12 to North wall y = +7.0, meeting the left cheek of the brick grill cleanly!
    ret_d = ry1 - fw_y
    sk.g.merge(_plaster_wall(wt, ret_d + 0.16, wh + 0.02, fw_x1, (fw_y + ry1) * 0.5, (wh + 0.02) * 0.5 + 0.07, 'none', sub=(1, 6, 6), seed=109))
    sk.g.merge(rbox(0.045, ret_d - 0.12, 1.02, 0.005, 'WOOD', dado_wood, (fw_x1 + wt * 0.5 + 0.018, (fw_y + ry1) * 0.5, 0.58), sub=(1, 4, 2)))
    sk.g.merge(rbox(0.065, ret_d - 0.10, 0.045, 0.008, 'WOOD', hexc('#523420', 0.16), (fw_x1 + wt * 0.5 + 0.024, (fw_y + ry1) * 0.5, 1.10), sub=(1, 4, 1)))
    # Warm framed Roman oil painting, sculpted repoussé copper-brass wall plates & wall sconce on the closed front wall!
    sk.g.merge(RI.framed_art(1.18, 0.84, rects['painting_1'], frame_col='#56341e', gold_liner=True),
               T(-1.10, fw_y - wt * 0.5 - 0.02, 2.08))
    for bx_fw in (-2.25, 0.02):
        plate_fw = [(0.005, -0.010), (0.12, -0.016), (0.16, -0.028), (0.21, -0.032), (0.245, -0.022), (0.255, -0.012), (0.21, -0.006), (0.005, 0.006)]
        sk.g.merge(revolve(plate_fw, 'METAL', hexc('#c8763e', 0.08), n=24,
                           disp=lambda A, R, Z: (R * (1.0 + 0.042 * np.cos(A * 18) * (R > 0.17)), Z)),
                   T(bx_fw, fw_y - wt * 0.5 - 0.02, 2.15) @ Rx(math.pi / 2))
        sk.g.merge(torus(0.145, 0.010, 'BRASS', hexc('#e6b64c', 0.06), 0.0, 20, 6),
                   T(bx_fw, fw_y - wt * 0.5 - 0.046, 2.15) @ Rx(math.pi / 2))
        sk.g.merge(sphere(0.038, 'BRASS', hexc('#e6b64c', 0.06), 1, (1, 0.45, 1), (bx_fw, fw_y - wt * 0.5 - 0.044, 2.15)))
    # Subtle warm sconce illuminating the closed entrance wall
    for sg_x in (-0.22, 0.22):
        arm_fw = catmull([[-1.10 + sg_x * 0.4, fw_y - wt * 0.5 - 0.02, 2.72],
                          [-1.10 + sg_x * 0.85, fw_y - wt * 0.5 - 0.12, 2.66],
                          [-1.10 + sg_x, fw_y - wt * 0.5 - 0.16, 2.74]], 2)
        sk.g.merge(rod(arm_fw, 0.008, 'IRON', iron_dark, 6))
        sk.g.merge(revolve([(0.022, 0.0), (0.04, 0.03), (0.088, 0.085), (0.095, 0.10), (0.085, 0.10)], 'LAMP', hexc('#fff0d2', 1.10), n=14),
                   T(-1.10 + sg_x, fw_y - wt * 0.5 - 0.16, 2.74))
    sk.lights.append(light((-1.10, fw_y - 0.65, 2.65), 88.0, hexc('#fff0d8')[:3], 0.35))

    col_box(sk, 'hull_stone_roma_wall_w', (rx0, (ry0 + ry1) * 0.5, 1.9), (0.45, rd + 0.4, 3.8))
    col_box(sk, 'hull_stone_roma_wall_n', ((rx0 + rx1) * 0.5, ry1, 1.9), (rw + 0.4, 0.45, 3.8))
    col_box(sk, 'hull_stone_roma_wall_e', (rx1, (ry0 + ry1) * 0.5, 1.9), (0.45, rd + 0.4, 3.8))
    col_box(sk, 'hull_stone_roma_wall_front_close', ((rx0 + fw_x1) * 0.5, fw_y, 1.9), (fw_w + 0.30, 0.44, 3.8))
    col_box(sk, 'hull_stone_roma_wall_nw_return', (fw_x1, (fw_y + ry1) * 0.5, 1.9), (0.44, ret_d + 0.30, 3.8))

    # ---- SOUTH WALL (y = ry0 = -3.0): Entrance doorway (-1.56..+1.56) + Veranda doorway (+7.4..+10.6) + 2 Barred Geranium Windows
    sw_solid = [(rx0, -1.56), (1.56, 3.8), (6.6, 7.4), (10.6, 11.4), (14.4, rx1)]
    sw_wins = [(3.8, 6.6), (11.4, 14.4)]
    for si_w, (x_a, x_b) in enumerate(sw_solid):
        sk.g.merge(_plaster_wall(x_b - x_a, wt, wh, (x_a + x_b) * 0.5, ry0, wh * 0.5 + 0.06, '-y', sub=(max(2, int((x_b - x_a) * 1.2)), 1, 5), seed=110 + si_w))
        sk.g.merge(rbox(x_b - x_a - 0.04, 0.045, 1.02, 0.005, 'WOOD', dado_wood, ((x_a + x_b) * 0.5, ry0 + wt * 0.5 + 0.018, 0.58), sub=(max(2, int((x_b - x_a))), 1, 2)))
    # Entrance doorway header + dark-wood jambs
    sk.g.merge(_plaster_wall(3.20, wt, wh - 2.60, 0.0, ry0, 2.60 + (wh - 2.60) * 0.5 + 0.06, '-y', sub=(4, 1, 2), seed=118))
    for sgn in (-1, 1):
        sk.g.merge(rbox(0.10, 0.20, 2.62, 0.010, 'WOOD', dado_wood, (sgn * 1.56, ry0, 1.37)))
    sk.g.merge(rbox(3.26, 0.22, 0.11, 0.010, 'WOOD', dado_wood, (0.0, ry0, 2.63)))

    # Veranda doorway header + dark jambs + REAL PLEATED DRAPED VELVET CURTAINS ON WROUGHT-IRON ROD (Photo B!)
    sk.g.merge(_plaster_wall(3.28, wt, wh - 2.62, 9.0, ry0, 2.62 + (wh - 2.62) * 0.5 + 0.06, '-y', sub=(4, 1, 2), seed=119))
    sk.g.merge(rod([[7.12, ry0 + 0.24, 2.74], [10.88, ry0 + 0.24, 2.74]], 0.015, 'IRON', iron_dark, 8))
    for sx_f in (7.10, 10.90):
        sk.g.merge(sphere(0.032, 'IRON', iron_dark, 1, (1, 1, 1), (sx_f, ry0 + 0.24, 2.74)))
    for sx_d in (7.42, 10.58):
        sk.g.merge(rbox(0.10, 0.20, 2.62, 0.010, 'WOOD', dado_wood, (sx_d, ry0, 1.37)))
        # Pleated flowing curtain panel (multi-wave sinusoidal drapery!)
        cx_cur = sx_d + (0.16 if sx_d < 9.0 else -0.16)
        u_c = np.linspace(-0.22, 0.22, 13)
        z_c = np.linspace(0.10, 2.72, 12)
        Uc, Zc = np.meshgrid(u_c, z_c, indexing='ij')
        pinch = 1.0 - 0.22 * np.exp(-((Zc - 1.15) / 0.45) ** 2)  # gently gathered waist!
        Yc_d = ry0 + 0.24 + 0.055 * np.sin(Uc * 36.0) * pinch
        Pc_d = np.stack([cx_cur + Uc * pinch, Yc_d, Zc], -1)
        sk.g.merge(grid(Pc_d, 'FABRIC', hexc('#5c463a', 0.0), 'arc').facing(np.array([0, 1.0, 0])))
        sk.g.merge(grid(Pc_d - np.array([0, 0.012, 0]), 'FABRIC', hexc('#4a372d', 0.0), 'arc').facing(np.array([0, -1.0, 0])))

    # Iconic Black Cat Painting beside the veranda doorway (exact Photo B right!)
    sk.g.merge(RI.framed_art(0.76, 0.94, rects['cat_painting'], frame_col='#3a2416', gold_liner=True),
               T(6.96, ry0 + 0.20, 1.98) @ Rz(math.pi))

    col_box(sk, 'hull_stone_roma_wall_sw', ((rx0 - 1.56) * 0.5, ry0, 1.9), (-1.56 - rx0, 0.45, 3.8))
    col_box(sk, 'hull_stone_roma_wall_sm', ((1.56 + 7.4) * 0.5, ry0, 1.9), (7.4 - 1.56, 0.45, 3.8))
    col_box(sk, 'hull_stone_roma_wall_se', ((10.6 + rx1) * 0.5, ry0, 1.9), (rx1 - 10.6, 0.45, 3.8))

    # Wrought-iron barred windows (with subtle belly-curved bars like Photo A!) & geranium flower boxes
    ger_cols = ['#d63858', '#f07890', '#c42438', '#e86882']
    for wi, (wx0, wx1) in enumerate(sw_wins):
        ww = wx1 - wx0
        wcx = (wx0 + wx1) * 0.5
        sk.g.merge(_plaster_wall(ww + 0.04, wt, 0.98, wcx, ry0, 0.55, '-y', sub=(4, 1, 2), seed=120 + wi))
        sk.g.merge(rbox(ww, 0.045, 0.98, 0.005, 'WOOD', dado_wood, (wcx, ry0 + wt * 0.5 + 0.018, 0.55)))
        sk.g.merge(_plaster_wall(ww + 0.04, wt, wh - 2.62, wcx, ry0, 2.62 + (wh - 2.62) * 0.5 + 0.06, '-y', sub=(4, 1, 2), seed=124 + wi))
        sk.g.merge(rbox(ww + 0.16, wt + 0.18, 0.075, 0.014, 'STONE', hexc('#d9cebc', 0.18), (wcx, ry0 - 0.04, 1.02)))
        sk.g.merge(rbox(ww, 0.08, 0.08, 0.008, 'WOOD', dado_wood, (wcx, ry0, 2.60)))
        sk.g.merge(box(ww - 0.08, 0.016, 1.56, 'GLASS', hexc('#f6efe0', 0.12), c=(wcx, ry0 + 0.02, 1.82)))
        # Piazza-grade wrought-iron window grille with curved belly bars (matching Photo A!)
        sk.g.merge(PST.window_grille(w=ww - 0.08, h=1.54, pattern='belly', seed=20 + wi, depth=0.14), T(wcx, ry0 - 0.10, 1.06))
        pb_len = min(1.48, ww - 0.36)
        sk.g.merge(PP.planter_box(length=pb_len, seed=10 + wi, depth=0.22, height=0.18), T(wcx, ry0 - 0.30, 1.06))
        add_plant(sk, PLP.geranium_box(length=pb_len * 0.92, seed=20 + wi, color=ger_cols[wi % len(ger_cols)], density=0.90, cascade=0.68),
                  T(wcx, ry0 - 0.30, 1.22) @ Rz(math.pi))

    # Piazza-grade travertine plinth (split cleanly around open veranda doorway 7.40..10.60!) & lush climbing Roman ivy!
    for pl_x0, pl_x1 in ((2.6, 7.38), (10.62, rx1)):
        sk.g.merge(rbox(pl_x1 - pl_x0, 0.14, 0.44, 0.014, 'STONE', hexc('#cec2ae', 0.22),
                        ((pl_x0 + pl_x1) * 0.5, ry0 - wt * 0.5 - 0.03, 0.29),
                        sub=(max(4, int((pl_x1 - pl_x0) * 1.2)), 1, 2)))
    add_plant(sk, PCOB.climber(2.4, 2.8, seed=94, kind='ivy', coverage=0.38, density=0.72, start_points=[0.35, 1.9]),
              T(2.65, ry0 - wt * 0.5 - 0.02, 0.08))
    add_plant(sk, PCOB.climber(2.2, 2.8, seed=95, kind='ivy', coverage=0.36, density=0.72, start_points=[0.35, 1.7]),
              T(14.05, ry0 - wt * 0.5 - 0.02, 0.08))

    # Cool-daylight garden sky bounce lights entering through the open veranda doorway & both south barred windows!
    # (Creates true archviz warm-vs-cool lighting depth against the warm tungsten table lamps & pizza oven fire!)
    sk.lights.append(light((9.0, -2.15, 1.98), 165.0, hexc('#eaf4ff')[:3], 0.55))
    sk.lights.append(light((5.2, -2.15, 1.92), 115.0, hexc('#eef5ff')[:3], 0.48))
    sk.lights.append(light((12.9, -2.15, 1.92), 115.0, hexc('#eef5ff')[:3], 0.48))

    # ---- INTERIOR CEILING (30 x 18, bright crisp warm limewash white for true Photo 3 dark-beam contrast!)
    xs_cl = np.linspace(rx0 - 0.12, rx1 + 0.12, 31)
    ys_cl = np.linspace(ry0 - 0.12, ry1 + 0.12, 19)
    Xcl, Ycl = np.meshgrid(xs_cl, ys_cl, indexing='ij')
    Pcl = np.stack([Xcl, Ycl, np.full_like(Xcl, wh - 0.02)], -1)
    sk.g.merge(grid(Pcl, 'WHITEWASH', hexc('#f8f4ea', 0.02), 'arc').facing(np.array([0, 0, -1.0])))
    beam_xs = np.linspace(rx0 + 0.9, rx1 - 0.9, 10)
    for bx_b in beam_xs:
        sk.g.merge(rbox(0.24, rd - 0.1, 0.28, 0.018, 'WOOD', beam_wood, (bx_b, (ry0 + ry1) * 0.5, wh - 0.18), sub=(1, 8, 1)))
    # Secondary timber joists between main beams (exact Photo 3 & Photo B rhythm!)
    for ix_j in range(len(beam_xs) - 1):
        xm_j = (beam_xs[ix_j] + beam_xs[ix_j + 1]) * 0.5
        sk.g.merge(rbox(0.11, rd - 0.1, 0.13, 0.010, 'WOOD', hexc('#3c2618', 0.18), (xm_j, (ry0 + ry1) * 0.5, wh - 0.09), sub=(1, 8, 1)))
    for by_b in (-1.0, 1.5, 4.4):
        sk.g.merge(rbox(rw - 0.1, 0.26, 0.30, 0.018, 'WOOD', beam_wood, ((rx0 + rx1) * 0.5, by_b, wh - 0.24), sub=(14, 1, 1)))
        # Forged-iron U-brackets & bolt heads at main beam intersections (exact Photo B!)
        for bx_b in beam_xs[1:-1]:
            sk.g.merge(rbox(0.29, 0.30, 0.12, 0.008, 'IRON', iron_dark, (bx_b, by_b, wh - 0.32)))

    # Twin gleaming cylindrical ventilation ducts with flanged ring joints, suspension hangers & end-elbows (Photo 3 & C!)
    duct_c = hexc('#383e46', 0.05)
    flange_c = hexc('#646c76', 0.08)
    xs_d = np.linspace(0.5, 15.1, 15)
    for dy_d in (0.85, 2.35):
        sk.g.merge(rod(np.c_[xs_d, np.full_like(xs_d, dy_d), np.full_like(xs_d, wh - 0.52)], 0.118, 'METAL', duct_c, 18))
        # End-cap elbows curving up into ceiling
        sk.g.merge(rod([[0.5, dy_d, wh - 0.52], [0.25, dy_d, wh - 0.44], [0.20, dy_d, wh - 0.12]], 0.115, 'METAL', duct_c, 14))
        for rx_band in np.linspace(1.4, 14.4, 9):
            sk.g.merge(revolve([(0.120, -0.024), (0.132, -0.018), (0.132, 0.018), (0.120, 0.024)], 'METAL', flange_c, n=16),
                       T(rx_band, dy_d, wh - 0.52) @ Ry(math.pi / 2))
            # Threaded suspension rod bolting collar to ceiling beam
            sk.g.merge(rod([[rx_band, dy_d, wh - 0.40], [rx_band, dy_d, wh - 0.04]], 0.008, 'IRON', iron_dark, 5))

    # ---- EXTERIOR TRADITIONAL ROMAN TERRACOTTA ROOF WITH REAL 3D COPPI TILES, EAVES, GUTTERS, DOWNSPOUTS & CHIMNEYS!
    ro = 0.58
    z_rf0, z_rf1 = wh + 0.02, wh + 2.24
    ym_r = (ry0 + ry1) * 0.5
    tiles_inst = sk.instances('roof_tile', A.tile_template)
    ridge_inst = sk.instances('roof_ridge', A.ridge_template)
    p_sw = np.array([rx0 - ro, ry0 - ro, z_rf0])
    p_se = np.array([rx1 + ro, ry0 - ro, z_rf0])
    p_nw = np.array([rx0 - ro, ry1 + ro, z_rf0])
    p_ne = np.array([rx1 + ro, ry1 + ro, z_rf0])
    r_w = np.array([rx0 - ro, ym_r, z_rf1])
    r_e = np.array([rx1 + ro, ym_r, z_rf1])

    # Subdivided under-roof deck + REAL 3D INSTANCED COPPI ROOF TILES on both slopes (identical to Piazza!)
    for E0, E1, K1, K0, out_v in ((p_sw, p_se, r_e, r_w, (0, -1, 0)), (p_ne, p_nw, r_w, r_e, (0, 1, 0))):
        q_rf = np.array([E0, E1, K1, K0])
        base_rf = grid(TN._grid_poly(q_rf, 16, 0.0), 'ROOF', np.array([0.52, 0.38, 0.30, 0.3]), 'arc').facing(np.array([0, 0, 1.0]))
        sk.g.merge(base_rf)
        A.roof_tiles(q_rf + np.array([0, 0, 0.05]), tiles_inst, rng, mossy=0.14)
        # Exposed wooden rafter eaves + half-round copper gutter!
        sl_dir = unit(((K0 + K1) * 0.5) - ((E0 + E1) * 0.5))
        wall_e0 = np.array([E0[0], ry0 if out_v[1] < 0 else ry1, z_rf0 + 0.14])
        wall_e1 = np.array([E1[0], ry0 if out_v[1] < 0 else ry1, z_rf0 + 0.14])
        eg, _ = A.eaves(wall_e0, wall_e1, np.array(out_v, float), sl_dir, rng, ro, tint=beam_wood)
        sk.g.merge(eg)
        sk.g.merge(A.gutter(E0 + np.array(out_v) * 0.02, E1 + np.array(out_v) * 0.02, out_v, rng))

    # Ridge tiles along main East-West ridge + verge tiles on both gable ends!
    A.ridge_tiles(r_w + np.array([0, 0, 0.075]), r_e + np.array([0, 0, 0.075]), ridge_inst, rng)
    for e_pt, k_pt in ((p_sw, r_w), (p_nw, r_w), (p_se, r_e), (p_ne, r_e)):
        A.ridge_tiles(e_pt + np.array([0, 0, 0.06]), k_pt + np.array([0, 0, 0.06]), ridge_inst, rng)
    # Subdivided gable end walls (West & East) with weathered Roman PLASTER patina!
    for sx_g in (-1, 1):
        xg = rx0 if sx_g < 0 else rx1
        ts_g = np.linspace(0, 1, 9)
        Pg = np.stack([np.stack([[xg, ry0 - 0.18 + (ry1 - ry0 + 0.36) * u, z_rf0 + (z_rf1 - z_rf0) * (1 - abs(2 * u - 1)) * v]
                                 for v in (0, 0.5, 1.0)]) for u in ts_g])
        sk.g.merge(grid(Pg, 'PLASTER', hexc('#e6d1b3', 0.22), 'arc').facing(np.array([float(sx_g), 0, 0])))
    # Copper downspouts on exterior corners of La Mangiatoia!
    sk.g.merge(A.downspout(0.0, z_rf0 - 0.05, rng, reach=0.52), T(rx0 + 0.25, ry0 - 0.17, 0.06))
    sk.g.merge(A.downspout(0.0, z_rf0 - 0.05, rng, reach=0.52), T(rx1 - 0.25, ry0 - 0.17, 0.06))

    # Twin detailed stainless-steel pizza-oven chimney stacks with flanged collars, guy-wires & louvered storm caps (photo_3!)
    steel = hexc('#d2d8de', 0.10)
    steel_d = hexc('#9ca4ac', 0.16)
    for cx_ch, cy_ch, ch_top in ((2.4, 5.4, 7.35), (3.8, 5.6, 6.80)):
        sk.g.merge(revolve([(0.16, 4.10), (0.16, ch_top), (0.195, ch_top + 0.04), (0.155, ch_top + 0.04)], 'METAL', steel, n=18), T(cx_ch, cy_ch, 0))
        # Section clamping collars every 0.9 m + flashing cone at roof penetration
        sk.g.merge(revolve([(0.28, 4.75), (0.17, 5.05)], 'METAL', steel_d, n=16), T(cx_ch, cy_ch, 0))
        for zc_r in np.arange(5.3, ch_top - 0.2, 0.85):
            sk.g.merge(revolve([(0.165, zc_r - 0.025), (0.182, zc_r - 0.02), (0.182, zc_r + 0.02), (0.165, zc_r + 0.025)], 'METAL', steel_d, n=16), T(cx_ch, cy_ch, 0))
        # Double-tier storm cap + 3 vertical struts
        sk.g.merge(revolve([(0.01, ch_top + 0.36), (0.29, ch_top + 0.17), (0.27, ch_top + 0.16), (0.01, ch_top + 0.33)], 'METAL', steel, n=18), T(cx_ch, cy_ch, 0))
        sk.g.merge(revolve([(0.20, ch_top + 0.09), (0.22, ch_top + 0.13), (0.20, ch_top + 0.13)], 'METAL', steel_d, n=16), T(cx_ch, cy_ch, 0))
        for k in range(3):
            a = k * TAU / 3
            sk.g.merge(rod([[cx_ch + math.cos(a) * 0.15, cy_ch + math.sin(a) * 0.15, ch_top],
                            [cx_ch + math.cos(a) * 0.15, cy_ch + math.sin(a) * 0.15, ch_top + 0.22]], 0.012, 'METAL', steel_d, 6))

    # ---- PHOTO 2: IMMEDIATELY LEFT ON ENTRY (x = -3.35, y = -0.70): BAR/CASSA + 4-TAP BRASS TOWER + SWING KITCHEN DOORS!
    sk.g.merge(RI.cassa_bar_counter(rng, rects), T(-3.35, -0.70, 0.078))
    sk.lights.append(light((-1.95, -0.70, 2.38), 165.0, hexc('#fff2dc')[:3], 0.42))
    sk.lights.append(light((-2.15,  0.65, 1.92), 115.0, hexc('#fff3e0')[:3], 0.45))
    sk.lights.append(light((-2.35,  1.85, 2.75), 145.0, hexc('#fff6e4')[:3], 0.38))
    put_prop(sk, PLG.hanging_lamp(seed=41, drop=0.82, r=0.20, kind='opal', power=1.25), T(-3.15, 1.85, wh - 0.18))
    col_box(sk, 'hull_stone_roma_nocam_cassa', (-3.35, -0.70, 1.15), (1.75, 2.85, 2.3))
    col_box(sk, 'hull_stone_roma_nocam_kdoors', (-4.10, 1.75, 1.05), (0.60, 2.10, 2.1))
    # Antique Roman-numeral wall clock mounted right above the swing kitchen doors (exact Photo 2!)
    x_clk2, y_clk2, z_clk2, r_clk2 = rx0 + 0.22, 1.80, 2.86, 0.25
    sk.g.merge(revolve([(r_clk2 - 0.03, -0.045), (r_clk2 + 0.035, -0.045), (r_clk2 + 0.045, 0.03), (r_clk2 - 0.02, 0.045)],
                       'WOOD', hexc('#281b12', 0.16), n=24), T(x_clk2, y_clk2, z_clk2) @ Ry(math.pi / 2))
    RI.sign_disc(sk.g, (x_clk2 + 0.048, y_clk2, z_clk2), '+x', r_clk2 - 0.018, rects['clock_face'], n=24)
    # Decorative ceramic majolica plate mounted on wall behind bar canopy (exact Photo 2!)
    sk.g.merge(revolve([(0.01, -0.015), (0.19, -0.015), (0.20, 0.015), (0.01, 0.015)], 'CERAMIC', hexc('#efe8da', 0.08), n=20),
               T(rx0 + 0.21, -0.50, 2.75) @ Ry(math.pi / 2))
    RI.sign_disc(sk.g, (rx0 + 0.228, -0.50, 2.75), '+x', 0.165, rects['tile_mosaic'], n=20)

    # ---- PHOTO 4: OPEN WOOD-FIRED PIZZA OVEN + BRICK GRILL + PIZZAIOLO GRANITE COUNTER!
    sk.g.merge(RI.open_pizza_oven_station(rng, rects), T(3.45, 5.75, 0.078))
    sk.lights.append(light((2.85, 4.95, 1.55), 190.0, hexc('#ff8834')[:3], 0.34))
    sk.lights.append(light((1.35, 4.75, 1.85), 108.0, hexc('#ffe4c0')[:3], 0.42))  # warm fill illuminating brick braciere hood!
    sk.lights.append(light((4.85, 5.45, 2.45), 155.0, hexc('#fff4e0')[:3], 0.38))
    col_box(sk, 'hull_stone_roma_nocam_oven', (2.30, 6.05, 1.25), (3.40, 1.55, 2.5))
    col_box(sk, 'hull_stone_roma_nocam_pizzacnt', (5.35, 5.45, 0.55), (2.55, 2.15, 1.1))

    # ---- PHOTO 3: LA SALA GRANDE
    # 1) 3 Gnarled dark-oak pillars with aged stone plinths, curved wrought-iron twin wall sconces & antique barometer/clock!
    for pi_k, (px_c, py_c) in enumerate(((2.4, 1.5), (7.2, 1.5), (12.0, 1.5))):
        plinth_g = Geo()
        plinth_g.merge(rbox(0.52, 0.52, 0.24, 0.022, 'STONE', hexc('#c4b9a6', 0.22), (0, 0, 0.19)))
        plinth_g.merge(rbox(0.44, 0.44, 0.06, 0.012, 'STONE', hexc('#cfc4b0', 0.20), (0, 0, 0.32)))
        sk.g.merge(age(plinth_g, 700 + pi_k, 0.07, wl=0.25, z0=0.07, z1=0.35, dirt=0.45, dark=0.18, wear=0.14), T(px_c, py_c, 0))
        pillar = rbox(0.36, 0.36, wh - 0.34, 0.048, 'WOOD', beam_wood, (px_c, py_c, 0.30 + (wh - 0.34) * 0.5), sub=(2, 2, 10))
        pillar.map(lambda P: P + np.c_[0.016 * np.sin(P[:, 2] * 3.1 + pi_k), 0.016 * np.cos(P[:, 2] * 2.7 + pi_k), np.zeros(len(P))])
        sk.g.merge(pillar)
        for sx_k, sy_k in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sk.g.merge(bar([[px_c, py_c, wh - 0.80], [px_c + sx_k * 0.48, py_c + sy_k * 0.48, wh - 0.28]], 0.11, 0.11, 'WOOD', beam_wood, 0.010))
        # Twin wrought-iron curved-arm wall sconces with warm-ivory opal bell shades (exact Photo 3!)
        for sg_y in (-0.28, 0.28):
            arm_s = catmull([[px_c - 0.18, py_c + sg_y * 0.35, 2.46], [px_c - 0.26, py_c + sg_y * 0.80, 2.38], [px_c - 0.22, py_c + sg_y, 2.48]], 2)
            sk.g.merge(rod(arm_s, 0.009, 'IRON', iron_dark, 6))
            sk.g.merge(revolve([(0.025, 0.0), (0.042, 0.03), (0.095, 0.09), (0.102, 0.11), (0.092, 0.11)], 'LAMP', hexc('#fff0d2', 1.12), n=16),
                       T(px_c - 0.22, py_c + sg_y, 2.48))
            sk.g.merge(sphere(0.042, 'LAMP', hexc('#fff8e6', 1.48), 1, (1, 1, 1), (px_c - 0.22, py_c + sg_y, 2.55)))
        # Vintage carved wooden weather-station plaque with Roman clock & barometer on first pillar (Photo 3 & photo_1!)
        if pi_k == 0:
            sk.g.merge(rbox(0.055, 0.28, 0.68, 0.018, 'WOOD', hexc('#382214', 0.18), (px_c - 0.19, py_c, 2.08)))
            sk.g.merge(revolve([(0.10, -0.016), (0.12, -0.016), (0.122, 0.018), (0.105, 0.020)], 'BRASS', hexc('#cca046', 0.10), n=18),
                       T(px_c - 0.22, py_c, 2.24) @ Ry(math.pi / 2))
            RI.sign_disc(sk.g, (px_c - 0.238, py_c, 2.24), '-x', 0.102, rects['clock_face'], n=18)
            sk.g.merge(revolve([(0.088, -0.016), (0.106, -0.016), (0.108, 0.018), (0.092, 0.020)], 'BRASS', hexc('#cca046', 0.10), n=18),
                       T(px_c - 0.22, py_c, 1.92) @ Ry(math.pi / 2))
            RI.sign_disc(sk.g, (px_c - 0.238, py_c, 1.92), '-x', 0.090, rects['barometer_face'], n=18)
        sk.lights.append(light((px_c - 0.44, py_c, 2.65), 145.0, hexc('#fff0d8')[:3], 0.36))
        col_box(sk, f'hull_stone_roma_nocam_pillar_{pi_k}', (px_c, py_c, 1.8), (0.56, 0.56, 3.6))

    # 2) Iconic tall gleaming BRASS-DOME VINTAGE ESPRESSO MACHINE + rolling wooden trolley (Photo 3 & C!)
    sk.g.merge(RI.espresso_and_trolley(rng, rects), T(1.10, 1.45, 0.078))
    sk.lights.append(light((0.75, 0.65, 2.95), 140.0, hexc('#fff2dc')[:3], 0.40))
    col_box(sk, 'hull_stone_roma_nocam_espresso', (1.10, 1.45, 0.95), (0.85, 0.85, 1.9))
    col_box(sk, 'hull_stone_roma_nocam_trolley', (1.94, 0.95, 0.45), (1.00, 0.66, 0.9))

    # 3) Arched-top dark-oak diagonal lattice booth dividers ('separé a graticcio', exact Photo 3!)
    for lx_d, ly_d, lyaw in ((4.8, 1.5, math.pi / 2), (9.6, 1.5, math.pi / 2), (13.6, 4.2, 0.0)):
        sk.g.merge(RI.lattice_divider(length=2.22, height=1.44), T(lx_d, ly_d, 0.078) @ Rz(lyaw))
        col_box(sk, f'hull_stone_roma_nocam_lat_{int(lx_d * 10)}', (lx_d, ly_d, 0.7), (0.20, 2.25, 1.4), yaw=lyaw)

    # 4) Backlit dark-oak glass wine vitrines (north wall) + rustic cut wine-barrel rack!
    for vi, vx_v in enumerate((8.4, 10.6)):
        sk.g.merge(RI.wine_vitrine(w=1.82, d=0.52, h=2.52, seed=40 + vi), T(vx_v, ry1 - 0.44, 0.078) @ Rz(-math.pi / 2))
        sk.lights.append(light((vx_v, ry1 - 0.95, 1.65), 72.0, hexc('#ffe0a2')[:3], 0.25))
    col_box(sk, 'hull_stone_roma_nocam_vitrines_n', (9.5, ry1 - 0.44, 1.25), (4.2, 0.62, 2.5))
    # Cut wine-barrel bottle rack with white doily neatly beside the north wine vitrines!
    sk.g.merge(RI.wine_barrel_rack(rng), T(7.15, ry1 - 0.62, 0.078) @ Rz(-0.22))

    # 5) 4 REAL FRAMED OIL PAINTINGS + SCULPTED REPOUSSÉ BRASS WALL PLATES along East wall (exact Photo 3!)
    for ai, ay_p in enumerate((-1.2, 0.7, 2.9, 4.9)):
        sk.g.merge(RI.framed_art(0.92, 0.68, rects[f'painting_{ai + 1}'], frame_col='#4a2c18', gold_liner=True),
                   T(rx1 - 0.18, ay_p, 2.15) @ Rz(-math.pi / 2))
    for by_pl in (-0.25, 1.80, 3.90):
        plate_p = [(0.005, -0.010), (0.12, -0.016), (0.16, -0.028), (0.21, -0.032), (0.255, -0.022), (0.265, -0.012), (0.21, -0.006), (0.005, 0.006)]
        sk.g.merge(revolve(plate_p, 'METAL', hexc('#c8763e', 0.08), n=24,
                           disp=lambda A, R, Z: (R * (1.0 + 0.042 * np.cos(A * 18) * (R > 0.17)), Z)),
                   T(rx1 - 0.19, by_pl, 2.26) @ Ry(-math.pi / 2))
        sk.g.merge(torus(0.150, 0.010, 'BRASS', hexc('#e6b64c', 0.06), 0.0, 20, 6),
                   T(rx1 - 0.216, by_pl, 2.26) @ Ry(-math.pi / 2))
        sk.g.merge(sphere(0.038, 'BRASS', hexc('#e6b64c', 0.06), 1, (0.45, 1, 1), (rx1 - 0.214, by_pl, 2.26)))
    # Additional wall shelf with decorative wine bottles on North wall east of vitrines (Photo 1/3!)
    sk.g.merge(rbox(2.20, 0.24, 0.045, 0.008, 'WOOD', dado_wood, (13.4, ry1 - 0.30, 1.56)))
    for kb in range(8):
        sk.g.merge(PT.bottle(h=0.29 + (kb % 3) * 0.02, glass=['#224020', '#543218', '#2a4a26'][kb % 3], n=8, label=True, seed=60 + kb),
                   T(12.45 + kb * 0.26, ry1 - 0.30, 1.585))

    # 6) 6 Cozy PBD-draped salmon/blush dining tables + 24 woven rush oak chairs + natural warm-white opal pendant lamps!
    # (No table ahead of entrance door — that area is closed off by the real front wall at y = +3.12!)
    indoor_tables = [
        (4.8, -1.2), (12.8, -1.2),
        (5.0,  3.2), (9.6,  3.8), (13.4,  3.2),
        (13.8, 0.2),
    ]
    for ii, (tx, ty) in enumerate(indoor_tables):
        sk.g.merge(RI.pizzeria_table(seed=70 + ii, w=1.08, d=0.90, style='indoor'), T(tx, ty, 0.078))
        col_box(sk, f'hull_stone_roma_nocam_itbl_{ii}', (tx, ty, 0.45), (1.15, 0.96, 0.8))
        for ci, (cx_o, cy_o, cyaw) in enumerate([(-0.30, -0.74, 0.0), (0.30, -0.74, 0.0), (-0.30, 0.74, math.pi), (0.30, 0.74, math.pi)]):
            sk.g.merge(RI.rustic_wood_chair(seed=200 + ii * 5 + ci), T(tx + cx_o, ty + cy_o, 0.078) @ Rz(cyaw + float(rng.uniform(-0.06, 0.06))))
        put_prop(sk, PLG.hanging_lamp(seed=10 + ii, drop=1.35, r=0.18, kind='opal', power=1.22), T(tx, ty, wh - 0.15))
        sk.lights.append(light((tx, ty, 2.38), 102.0, hexc('#fff0d8')[:3], 0.35))

    # ================================================================
    # 4. OUTDOOR GOLDEN-CANOPY VERANDA GARDEN (x = +2.6..+15.8, y = -10.4..-3.0) — EXACT PHOTO A & PHOTO 7!
    # ================================================================
    vx0, vx1, vy0, vy1 = 2.6, 15.8, -10.4, -3.0
    # Real 3D beveled sunlit dusty-rose Roman brick pavers over warm travertine-sand mortar joints!
    veranda_pal = [hexc(c) for c in ('#dab4a4', '#cfa898', '#e2beb0', '#c8a090', '#d8baa8', '#d2ab9c')]
    _tiled_floor(sk, vx0, vx1, vy0, vy1, 0.075, 0.44, 0.26, rng, veranda_pal,
                 mat='BRICK', mortar_hex='#aca092', angle=0.0, stagger=0.5, joint=0.006, dome=0.0016)

    timber = hexc('#523522', 0.16)
    z_eave, z_ridge, x_ridge = 2.94, 4.02, 9.0
    # Timber posts with iron base shoes + 45-degree diagonal knee braces ('saette') & iron gusset plates!
    for py_p in (vy0 + 0.22, -6.7, vy1 - 0.22):
        for px_p in (vx0 + 0.22, 6.2, x_ridge, 11.8, vx1 - 0.22):
            if abs(px_p - x_ridge) < 0.8 and py_p > vy0 + 1.0:
                continue
            zh = z_ridge if abs(px_p - x_ridge) < 0.5 else (z_eave + (z_ridge - z_eave) * (1.0 - abs(px_p - x_ridge) / max(x_ridge - vx0, 1.0)))
            sk.g.merge(rbox(0.18, 0.18, zh, 0.012, 'WOOD', timber, (px_p, py_p, zh * 0.5 + 0.06)))
            # Forged-iron post base anchor shoe + bolts
            sk.g.merge(rbox(0.22, 0.22, 0.18, 0.008, 'IRON', iron_dark, (px_p, py_p, 0.16)))
            # 45-degree timber knee braces ('saette') supporting eaves/beams!
            if abs(px_p - x_ridge) > 0.5:
                for dy_b in (-0.52, 0.52):
                    if vy0 + 0.15 < py_p + dy_b < vy1 - 0.15:
                        sk.g.merge(bar([[px_p, py_p, z_eave - 0.58], [px_p, py_p + dy_b, z_eave - 0.06]], 0.10, 0.10, 'WOOD', timber, 0.008))
            col_box(sk, f'hull_stone_roma_nocam_vpost_{int(px_p * 10)}_{int(abs(py_p) * 10)}', (px_p, py_p, 1.4), (0.24, 0.24, 2.8))

    # Longitudinal beams + sloped rafters + king-post trusses with bolted iron tie plates (exact Photo A!)
    for xb, zb in ((vx0 + 0.22, z_eave), (x_ridge, z_ridge), (vx1 - 0.22, z_eave)):
        sk.g.merge(rbox(0.18, vy1 - vy0 + 0.4, 0.22, 0.012, 'WOOD', timber, (xb, (vy0 + vy1) * 0.5, zb), sub=(1, 8, 1)))
    rafter_ys = np.linspace(vy0 + 0.2, vy1 - 0.2, 6)
    for ry_r in rafter_ys:
        sk.g.merge(bar([[vx0 - 0.08, ry_r, z_eave - 0.06], [x_ridge, ry_r, z_ridge + 0.04]], 0.12, 0.15, 'WOOD', timber, 0.008))
        sk.g.merge(bar([[x_ridge, ry_r, z_ridge + 0.04], [vx1 + 0.18, ry_r, z_eave - 0.06]], 0.12, 0.15, 'WOOD', timber, 0.008))
        # Iron ridge gusset tie-plate with rivets at the peak of every truss!
        sk.g.merge(rbox(0.38, 0.16, 0.14, 0.006, 'IRON', iron_dark, (x_ridge, ry_r, z_ridge - 0.04)))
    for ry_t in (-9.6, -6.7, -3.5):
        sk.g.merge(rbox(vx1 - vx0 - 0.3, 0.12, 0.15, 0.008, 'WOOD', timber, ((vx0 + vx1) * 0.5, ry_t, z_eave - 0.04), sub=(8, 1, 1)))
        # King-post vertical tie + diagonal truss struts (exact Photo A ceiling truss!)
        sk.g.merge(rbox(0.14, 0.14, z_ridge - z_eave, 0.008, 'WOOD', timber, (x_ridge, ry_t, (z_eave + z_ridge) * 0.5)))
        sk.g.merge(rbox(0.20, 0.16, 0.22, 0.006, 'IRON', iron_dark, (x_ridge, ry_t, z_eave - 0.02)))
        for sx_st in (-1, 1):
            sk.g.merge(bar([[x_ridge, ry_t, z_eave + 0.02], [x_ridge + sx_st * 1.45, ry_t, z_ridge - 0.24]], 0.10, 0.10, 'WOOD', timber, 0.008))

    # Tensioned OCHRE-YELLOW veranda canvas roof with real catenary sag between every rafter bay + rolled side valances!
    ochre_top = hexc('#dca83e', 0.12)
    ochre_bot = hexc('#f2cc64', 0.10)
    ys_c = np.linspace(vy0 - 0.15, vy1 + 0.10, 21)
    bay_len = (vy1 - vy0 - 0.4) / 5.0
    for x_a, x_b, z_a, z_b in ((vx0 - 0.08, x_ridge, z_eave + 0.06, z_ridge + 0.14), (x_ridge, vx1 + 0.22, z_ridge + 0.14, z_eave + 0.06)):
        xs_c = np.linspace(x_a, x_b, 11)
        Xc, Yc = np.meshgrid(xs_c, ys_c, indexing='ij')
        t_c = (Xc - x_a) / max(x_b - x_a, 1e-4)
        bay_sag = -0.036 * (np.abs(np.sin(((Yc - (vy0 + 0.2)) / bay_len) * math.pi)) ** 1.15)
        span_sag = -0.022 * np.sin(t_c * math.pi)
        crease = 0.008 * np.sin(Xc * 4.5 + Yc * 2.2)
        Zc = z_a + (z_b - z_a) * t_c + bay_sag + span_sag + crease
        # Sunlit warm ochre tint variation across the weathered translucent canvas (matching Photo A & photo_7!)
        n_cv = fbm(np.stack([Xc, Yc, Zc], -1).reshape(-1, 3) * 0.65, 3, seed + 33).reshape(Xc.shape)
        t_top = np.tile(np.asarray(ochre_top, float), Xc.shape + (1,))
        t_bot = np.tile(np.asarray(ochre_bot, float), Xc.shape + (1,))
        t_top[..., :3] = np.clip(t_top[..., :3] * (0.94 + 0.10 * n_cv)[..., None], 0, 1)
        t_bot[..., :3] = np.clip(t_bot[..., :3] * (0.95 + 0.09 * n_cv)[..., None], 0, 1)
        sk.g.merge(grid(np.stack([Xc, Yc, Zc], -1), 'FABRIC', t_top, 'arc').facing(np.array([0, 0, 1.0])))
        sk.g.merge(grid(np.stack([Xc, Yc, Zc - 0.022], -1), 'FABRIC', t_bot, 'arc').facing(np.array([0, 0, -1.0])))

    # Rolled-up canvas side valances strapped under the veranda eaves (exact Photo A & photo_7 detail!)
    val_c = hexc('#e6d298', 0.12)
    for xv_r in (vx0 + 0.22, vx1 - 0.22):
        sk.g.merge(rod([[xv_r, vy0 + 0.2, z_eave - 0.18], [xv_r, vy1 - 0.2, z_eave - 0.18]], 0.075, 'FABRIC', val_c, 12))
        for ys_st in np.linspace(vy0 + 0.8, vy1 - 0.8, 6):
            sk.g.merge(torus(0.080, 0.008, 'FABRIC', hexc('#4a3828', 0.18), 0.0, 12, 4), T(xv_r, ys_st, z_eave - 0.18) @ Rx(math.pi / 2))
    # Rolled valance tubes above the two barred south windows too (Photo A!)
    for wx0_v, wx1_v in sw_wins:
        sk.g.merge(rod([[wx0_v, ry0 - 0.20, 2.74], [wx1_v, ry0 - 0.20, 2.74]], 0.062, 'FABRIC', val_c, 10))

    # 6 Ribbed-glass wrought-iron hanging lanterns (cohesive warm honey-amber & soft champagne-gold, Photo A!)
    lantern_spots = [
        (5.4, -5.0, '#ffc46c'), (12.6, -5.0, '#f8dca2'),
        (9.0, -6.7, '#ffc46c'),
        (5.4, -8.6, '#f8dca2'), (12.6, -8.6, '#ffc46c'),
        (9.0, -4.4, '#ffc46c'),
    ]
    for lx, ly, lcol in lantern_spots:
        z_top_l = z_ridge - 0.05 if abs(lx - x_ridge) < 0.8 else z_eave + 0.34
        sk.g.merge(RI.pendant_lantern(z_top_l, 2.52, lcol, 1.24), T(lx, ly, 0))
        sk.lights.append(light((lx, ly, 2.38), 125.0, hexc(lcol)[:3], 0.38))
    # Extra soft sunlit warm-ivory bounce fill lights under the translucent ochre canopy so rosy-sand brick patio & trusses glow warmly like Photo A!
    for fvx, fvy in ((5.4, -6.7), (9.0, -7.8), (12.6, -6.7), (9.0, -5.2)):
        sk.lights.append(light((fvx, fvy, 2.75), 118.0, hexc('#fff2d8')[:3], 0.65))

    # 6 Outdoor Granite-Top & Organically Folded Kraft-Paper Tables + 24 Curved 3-Arch Wrought-Iron Chairs!
    veranda_tables = [
        (5.2, -5.2, 0.0), (12.6, -5.2, -0.02),
        (5.2, -8.4, 0.02), (9.0, -8.8, 0.0), (12.6, -8.4, -0.02),
        (3.8, -6.8, 0.03),
    ]
    for ti, (tx, ty, tyaw) in enumerate(veranda_tables):
        sk.g.merge(RI.pizzeria_table(seed=30 + ti, w=1.12, d=0.88, style='veranda'), T(tx, ty, 0.075) @ Rz(tyaw))
        col_box(sk, f'hull_stone_roma_nocam_vtbl_{ti}', (tx, ty, 0.45), (1.20, 0.96, 0.8))
        for ci, (cx_o, cy_o, cyaw) in enumerate([(-0.28, -0.74, 0.05), (0.28, -0.74, -0.06), (-0.28, 0.74, math.pi - 0.05), (0.28, 0.74, math.pi + 0.06)]):
            sk.g.merge(RI.wrought_iron_chair(seed=100 + ti * 7 + ci), T(tx, ty, 0.075) @ Rz(tyaw) @ T(cx_o, cy_o, 0) @ Rz(cyaw))

    # Copper double-tap veranda beer counter + ornate cast-iron fern urn (photo_7 right!)
    sk.g.merge(RI.beer_counter(rng), T(14.95, -6.70, 0.075))
    sk.g.merge(RI.cast_iron_urn(scale=1.0), T(14.15, -8.75, 0.075))
    sk.lights.append(light((14.15, -6.70, 1.50), 68.0, hexc('#ffc476')[:3], 0.28))
    col_box(sk, 'hull_stone_roma_nocam_bar', (14.95, -6.70, 0.55), (0.95, 3.20, 1.10))

    # Low leafy laurel hedge bordering east edge of veranda
    _laurel_hedge_block(sk, 15.85, 16.85, -10.5, -2.8, 0.06, 1.88, rng, seed=32, wall_h=0.45, dense=1.1)
    col_box(sk, 'hull_stone_roma_hedge_ve', (16.35, -6.65, 0.95), (1.0, 7.8, 1.9))

    # Terracotta boxwood pots framing the open veranda doorway (exact Photo A!)
    for bi, (bx, by) in enumerate([(7.10, -3.55), (10.90, -3.55), (3.30, -3.55), (14.40, -3.55)]):
        sk.g.merge(PP.terracotta_pot(kind='classic', size=0.48, seed=80 + bi), T(bx, by, 0.075))
        add_plant(sk, PS.boxwood(seed=80 + bi, r=0.29, shape='ball', density=0.85), T(bx, by, 0.46))

    # ================================================================
    # 5. LUSH ROMAN HILLSIDE PERIMETER GREENERY
    # ================================================================
    _laurel_hedge_block(sk, -18.6, 18.6, 15.2, 16.4, 0.04, 2.35, rng, seed=41)
    _laurel_hedge_block(sk, -18.8, -17.6, -10.5, 16.2, 0.04, 2.20, rng, seed=42)
    _laurel_hedge_block(sk, 17.6, 18.8, -10.5, 16.2, 0.04, 2.20, rng, seed=43)
    col_box(sk, 'hull_stone_roma_hedge_n', (0.0, 15.8, 1.2), (37.5, 1.3, 2.4))
    col_box(sk, 'hull_stone_roma_hedge_w', (-18.2, 2.8, 1.1), (1.3, 27.0, 2.2))
    col_box(sk, 'hull_stone_roma_hedge_e', (18.2, 2.8, 1.1), (1.3, 27.0, 2.2))

    tree_specs = [
        ('pine',    -13.5, 17.6, 8.8, 1),
        ('pine',     13.2, 17.4, 9.2, 2),
        ('pine',      1.8, 18.0, 8.2, 3),
        ('cypress', -16.2, 13.8, 8.6, 4),
        ('cypress', -15.8,  5.5, 7.8, 5),
        ('cypress',  16.6, 14.2, 8.4, 6),
        ('cypress',  16.8,  9.2, 7.6, 7),
        ('cypress',  -6.5, 17.6, 8.0, 8),
        ('cypress',   7.2, 17.5, 8.4, 9),
        ('olive',   -14.2, -5.8, 4.4, 10),
        ('olive',    12.4, 11.8, 4.6, 11),
        ('olive',   -13.4,  9.8, 4.2, 12),
        ('oleander', -7.2, -8.6, 1.9, 14),
        ('oleander', -11.2, -7.8, 1.9, 15),
    ]
    for kind, tx, ty, th, tseed in tree_specs:
        yaw = float(rng.uniform(0, TAU))
        if kind == 'pine': pl = PT2.stone_pine(seed=tseed, h=th, density=0.68)
        elif kind == 'cypress': pl = PT2.cypress(seed=tseed, h=th, density=0.72)
        elif kind == 'olive': pl = PT2.olive_tree(seed=tseed, h=th, density=0.72)
        else: pl = PS.oleander(seed=tseed, h=th, color='#e67ea2' if tseed % 2 == 0 else '#f2ece4', density=0.78)
        add_plant(sk, pl, T(tx, ty, 0.02) @ Rz(yaw))
        if kind in ('pine', 'cypress', 'olive'):
            col_box(sk, f'hull_stone_roma_nocam_tree_{tseed}', (tx, ty, 1.4), (0.65, 0.65, 2.8))

    # ================================================================
    # 6. ROMAN STREET LIFE: PIAZZA-GRADE PALAZZINE, SCULPTED LOFTED CARS, VESPA & STREET PROPS
    # ================================================================
    _roman_palazzina(sk, -12.2, -22.6, 0.04, 13.6, 5.2, floors=3, wall_hex='#c67852', brick_trim=True, shop_ground=True, pergola=False, seed=1, rects=rects)
    col_box(sk, 'hull_stone_roma_palazzo_sw', (-12.2, -22.6, 5.0), (14.0, 5.6, 10.5))
    _roman_palazzina(sk, 12.2, -22.6, 0.04, 13.6, 5.2, floors=3, wall_hex='#e0c29b', brick_trim=False, shop_ground=True, pergola=True, seed=2, rects=rects)
    col_box(sk, 'hull_stone_roma_palazzo_se', (12.2, -22.6, 5.0), (14.0, 5.6, 10.5))
    _roman_palazzina(sk, -16.2, 19.8, 0.04, 10.8, 6.2, floors=4, wall_hex='#d49266', brick_trim=True, shop_ground=False, pergola=True, seed=3, rects=rects)
    col_box(sk, 'hull_stone_roma_palazzo_nw', (-16.2, 19.8, 6.5), (11.2, 6.6, 13.5))
    _roman_palazzina(sk, 16.2, 19.8, 0.04, 10.8, 6.2, floors=4, wall_hex='#dcc7a4', brick_trim=False, shop_ground=False, pergola=True, seed=4, rects=rects)
    col_box(sk, 'hull_stone_roma_palazzo_ne', (16.2, 19.8, 6.5), (11.2, 6.6, 13.5))

    # 8 Multi-section lofted sculpted European cars with 5-spoke 3D alloy rims & brake discs!
    parked_specs = [
        (-15.2, -13.65, math.pi, '#e8e6e0', 'hatch', 1),
        (-10.6, -13.65, math.pi, '#2d333c', 'suv',   2),
        (-6.1,  -13.65, math.pi, '#b8bec4', 'hatch', 3),
        (6.4,   -13.65, math.pi, '#f0ede6', 'hatch', 4),
        (11.3,  -13.65, math.pi, '#2b3d52', 'sedan', 5),
        (16.0,  -13.65, math.pi, '#8c1c28', 'hatch', 6),
        (-12.6, -18.55, 0.0,     '#c6cbd0', 'sedan', 7),
        (12.8,  -18.55, 0.0,     '#4f6c84', 'hatch', 8),
    ]
    for ci, (cx_p, cy_p, cyaw, ccol, ckind, cseed) in enumerate(parked_specs):
        sk.g.merge(RV.roman_car(ccol, ckind, seed=cseed), T(cx_p, cy_p, 0.04) @ Rz(cyaw))
        col_box(sk, f'hull_stone_roma_nocam_car_{ci}', (cx_p, cy_p, 0.72), (3.7, 1.72, 1.48))

    # Ultra-detailed classic red Roman Vespa!
    sk.g.merge(RV.roman_vespa('#b8242e'), T(3.85, -12.35, 0.085) @ Rz(-0.55))
    col_box(sk, 'hull_stone_roma_nocam_vespa', (3.85, -12.35, 0.55), (1.45, 0.65, 1.08))

    # Complete Italian pedestrian crosswalk sign (SIGN_ROMA graphic + grey steel back + bolted mounting clamps!)
    sx_cw, sy_cw = -3.15, -19.15
    sk.g.merge(rod([[sx_cw, sy_cw, 0.08], [sx_cw, sy_cw, 2.52]], 0.024, 'METAL', hexc('#c4c8cc', 0.14), 10))
    sk.g.merge(rbox(0.58, 0.024, 0.58, 0.012, 'METAL', hexc('#aeb4ba', 0.18), (sx_cw, sy_cw + 0.032, 2.38)))
    for z_cl in (2.22, 2.52):
        sk.g.merge(torus(0.028, 0.008, 'METAL', hexc('#9ca2a8', 0.16), z_cl, 10, 4), T(sx_cw, sy_cw, 0))
    # Sign face visible both north (+Y, toward La Mangiatoia) and south (-Y)!
    RI.sign_quad(sk.g, [sx_cw - 0.28, sy_cw + 0.047, 2.10], [sx_cw + 0.28, sy_cw + 0.047, 2.10],
                 [sx_cw + 0.28, sy_cw + 0.047, 2.66], [sx_cw - 0.28, sy_cw + 0.047, 2.66], rects['crosswalk_sign'])
    RI.sign_quad(sk.g, [sx_cw + 0.28, sy_cw + 0.017, 2.10], [sx_cw - 0.28, sy_cw + 0.017, 2.10],
                 [sx_cw - 0.28, sy_cw + 0.017, 2.66], [sx_cw + 0.28, sy_cw + 0.017, 2.66], rects['crosswalk_sign'])

    # Detailed Roman pedestrian guardrails ('transenne romane') with rounded fillets, bolted base plates & red bands!
    for gx, gy in ((-3.8, -13.25), (3.8, -13.25), (-4.0, -19.05), (4.0, -19.05)):
        pts_tr = fillet(np.array([[gx - 0.46, gy, 0.09], [gx - 0.46, gy, 0.88], [gx + 0.46, gy, 0.88], [gx + 0.46, gy, 0.09]]), [0, 0.09, 0.09, 0], 4)
        sk.g.merge(rod(pts_tr, 0.022, 'PAINTMETAL', hexc('#ebe9e2', 0.12), 8))
        sk.g.merge(rod([[gx - 0.46, gy, 0.52], [gx + 0.46, gy, 0.52]], 0.020, 'PAINTMETAL', hexc('#c82828', 0.12), 8))
        for s_ft in (-0.46, 0.46):
            sk.g.merge(rbox(0.11, 0.11, 0.016, 0.004, 'IRON', iron_dark, (gx + s_ft, gy, 0.092)))
            sk.g.merge(rod([[gx + s_ft, gy, 0.68], [gx + s_ft, gy, 0.78]], 0.024, 'PAINTMETAL', hexc('#c82828', 0.10), 8))

    # Detailed Roman AMA waste bins
    sk.g.merge(_ama_bin('#2d66a8', rects), T(-17.8, -12.35, 0.085))
    sk.g.merge(_ama_bin('#8a9096', rects), T(-19.5, -12.35, 0.085))
    col_box(sk, 'hull_stone_roma_nocam_bins', (-18.65, -12.35, 0.65), (3.3, 1.0, 1.3))

    # ================================================================
    # 7. PIAZZA-GRADE MICRO-LIFE: CURB WEEDS, CLIMBERS ON PALAZZINE, CABLES, SLEEPING CAT & PIGEONS
    # ================================================================
    # Spontaneous Roman grass & weed tufts tucked into sidewalk curb joints & hedge wall base
    weed_pts = []
    for wx_g in np.linspace(-18.5, 18.5, 28):
        if abs(wx_g) < 2.2:
            continue
        weed_pts.append([wx_g + float(rng.uniform(-0.25, 0.25)), -11.72 + float(rng.uniform(-0.08, 0.05)), 0.085])
        if rng.random() < 0.45:
            weed_pts.append([wx_g + float(rng.uniform(-0.25, 0.25)), -19.04 + float(rng.uniform(-0.06, 0.04)), 0.085])
    add_plant(sk, PLNT.ground_scatter(np.array(weed_pts), seed=77, mix='joints', scale=0.82), np.eye(4))

    # Climbing Roman ivy & bougainvillea on the street-facing facades of the two south palazzine!
    # South palazzina front faces +Y at y = -22.6 + 2.6 = -20.0. PCOB.climber builds on y=0 protruding towards -Y,
    # so rotate by Rz(math.pi) to protrude toward +Y (into Via dei Due Ponti)!
    add_plant(sk, PCOB.climber(3.4, 7.2, seed=81, kind='ivy', obstacles=[(1.1, 3.4, 0.0, 3.2)], coverage=0.34, density=0.68, start_points=[0.35, 0.75]),
              T(-5.50, -19.96, 0.08) @ Rz(math.pi))
    add_plant(sk, PCOB.climber(3.4, 7.2, seed=82, kind='bougainvillea', obstacles=[(0.0, 2.3, 0.0, 3.2)], coverage=0.32, density=0.68, start_points=[2.65, 3.05]),
              T(8.90, -19.96, 0.08) @ Rz(math.pi))

    # Overhead Roman neighborhood electric cables slung gently between the two south palazzine facades
    sk.g.merge(PST.cable([[-5.4, -19.95, 6.6], [5.4, -19.95, 6.6]], sag=0.34, r=0.008, seed=91))
    sk.g.merge(PST.cable([[-5.4, -19.95, 6.3], [5.4, -19.95, 6.3]], sag=0.42, r=0.007, seed=92))

    # Living Roman street details: curled ginger cat napping by the shop front & 3 rock pigeons pecking along the sidewalk!
    sk.g.merge(PAN.cat_sleeping(seed=33, coat='ginger', size=1.05), T(-6.2, -19.45, 0.085) @ Rz(0.55))
    sk.g.merge(PAN.pigeon(pose='stand', seed=41), T(4.65, -12.60, 0.085) @ Rz(-1.2))
    sk.g.merge(PAN.pigeon(pose='peck',  seed=42), T(5.10, -12.82, 0.085) @ Rz(2.1))
    sk.g.merge(PAN.pigeon(pose='peck',  seed=43), T(-4.35, -19.35, 0.085) @ Rz(0.6))

    sk.spots = dict(
        street=(0.0, -16.0, 0.06),
        entrance=(0.0, -11.4, 0.08),
        hall=(0.0, 0.5, 0.08),
        veranda=(9.0, -6.6, 0.08),
    )
    return sk
