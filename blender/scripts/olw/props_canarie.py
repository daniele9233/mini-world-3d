# -*- coding: utf-8 -*-
"""Props of Corralejo (the Canarian seafront, PROMPT_CORRALEJO.md; refs 03, 04, 10 only looked at):
whitewashed seafront railing with chamfered blue rails & brackets, tall blue seafront lamp with bolted base & opal globe,
watertight wooden rowing boat with ribs/oars/mooring rope, volcanic basalt boulders & pebbles, hanging & fascia shop signs
(olw/signs.py), oak wine barrel, coastal trash bin, nautical wall sconce, coastal seagull, roof water tank & pipe rail.
Pure numpy, Z up, metres. Hero Piazza-grade craft."""
import math
import numpy as np
from .core import *
from .props_util import (
    light, rng_, smooth, lerp, col, mulc, mixv, cat, arc, bez, fillet, circle, polygon, rect_section,
    rbox, revolve, polylathe, torus, along, rod, bar, board, ring_cap, rope, age, uv_rand,
    implicit, sd_ellipsoid, sd_capsule, smin,
)

def _Rx3(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _Rz3(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

BLUE = hexc('#355e8c', .14)          # sun-bleached Atlantic coastal slate-cobalt (Piazza-harmonized!)
BLUE_D = hexc('#27486e', .16)        # deeper weathered coastal marine blue (frames, doors, lamp poles)
BLUE_RAMP = hexc('#4c7498', .18)     # sun-faded sea-salt painted concrete of the beach ramp
WHITE_P = hexc('#efe9dc', .10)       # warm sunlit Canarian chalk-lime plaster
LAVA_T = hexc('#4b453e', .26)        # porous coastal volcanic basalt (catches grazing light)
STEEL = hexc('#b6bcc2', .14)         # marine stainless brackets/bolts

def _len(path): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1))]

def rail_bar(path, w, h, mat='PAINTMETAL', tint=BLUE):
    """Chamfered rectangular bar w (across) x h (vertical) along a 3D polyline so edges catch sunlight."""
    sec = rect_section(w, h, min(w, h) * .20, n=1)
    return sweep(sec, path, mat, tint)

def railing_canaria(path, rng, every=2.0, h=1.0, post=.21, rails=(.88, .46), rail_h=.105, ends=(True, True)):
    """Av. Maritima railing: chunky whitewashed concrete posts with plinth collar and pyramidal bevel cap,
    two chamfered cobalt-blue flat rails, and marine stainless sleeve brackets at each post.
    path (n,3): base line (z = top of the coping, may slope). Returns (geo, post positions)."""
    g = Geo(); p = np.asarray(path, float); s = _len(p); L = s[-1]; n = max(1, int(round(L / every))); posts = []
    oct_sq = polygon(4, 1.0, .14, math.pi / 4)
    for k in range(n + 1):
        if (k == 0 and not ends[0]) or (k == n and not ends[1]): continue
        t = L * k / n; q = np.array([np.interp(t, s, p[:, i]) for i in range(3)])
        j = min(np.searchsorted(s, t, 'right') - 1, len(p) - 2); d = p[j + 1] - p[j]; a = math.atan2(d[1], d[0])
        hh = h + rng.uniform(-.012, .012); r = post / 2; wp = jitter(rng, WHITE_P, .018, .005)
        prof = np.array([
            (r * 1.10, -.01), (r * 1.10, .042), (r * 1.03, .058),
            (r, .065), (r, hh - .055), (r * .95, hh - .040), (r * .66, hh - .008), (.002, hh),
        ])
        def post_tint(P, wp=wp, hh=hh):
            z = P[..., 2]; damp = smooth(.30, .0, z)[..., None]
            c = np.asarray(wp[:3])[None, None] * (1 - .16 * damp) * (1 - damp * np.array([.0, .018, .048]))
            return np.concatenate([np.clip(c, 0, 1), np.clip(.10 + .16 * damp[..., 0], 0, .30)[..., None]], -1)
        pg = polylathe(prof, oct_sq, 'WHITEWASH', wp, cap0=True, cap1=True, tintfn=post_tint)
        g.merge(pg, T(*q) @ Rz(a))
        # stainless mounting collar plates where the blue rails enter the post
        for zr in rails:
            for side in (-1, 1):
                if (k == 0 and side < 0) or (k == n and side > 0): continue
                g.merge(box(.022, .076, rail_h + .026, 'METAL', STEEL, .004), T(*q) @ Rz(a) @ T(side * (r + .005), 0, zr))
        posts.append(q)
    rp = resample(p, step=.28)                                       # keep vertices in the open (no black bleed from posts)
    for z in rails: g.merge(rail_bar(rp + [0, 0, z], .048, rail_h, 'PAINTMETAL', jitter(rng, BLUE, .025, .005)))
    return g, np.array(posts) if posts else np.zeros((0, 3))

def pipe_rail(path, rng, h=.62, every=1.25, r=.020, tint=BLUE):
    """Thin coastal painted steel pipe railing with bolted deck flanges (roof terraces and stair rails)."""
    g = Geo(); p = np.asarray(path, float); s = _len(p); n = max(1, int(round(s[-1] / every)))
    for k in range(n + 1):
        t = s[-1] * k / n; q = np.array([np.interp(t, s, p[:, i]) for i in range(3)])
        g.merge(revolve([(.001, 0), (.058, 0), (.058, .012), (.042, .018), (.024, .022), (.024, .035)], 'PAINTMETAL', mulc(tint, .92), 14), T(*q))
        g.merge(rod([q + [0, 0, .015], q + [0, 0, h]], r * .85, 'PAINTMETAL', tint, 10))
    rp = resample(p, step=.28)
    g.merge(rod(rp + [0, 0, h], r, 'PAINTMETAL', tint, 12, tip=.012))
    g.merge(rod(rp + [0, 0, h * .50], r * .72, 'PAINTMETAL', tint, 10))
    return g

def lamp_tall(seed=0, h=4.75, power=1.0):
    """Tall cobalt-blue seafront lamp (refs 04, 10): bolted octagonal flange base, clean tapered pole, recessed
    electrical inspection hatch, stepped luminaire neck with support ribs, opal egg globe + warm light."""
    rng = rng_(seed); g = Geo(); c = jitter(rng, BLUE_D, .025, .005); cd = mulc(c, .84)
    # concrete plinth + bolted octagonal cast flange
    g.merge(polylathe([(.21, -.02), (.21, .025), (.19, .035), (.002, .035)], polygon(8, 1.0, .06), 'STONE', hexc('#c4bfb6', .3), cap1=True))
    base_p = cat([(.175, .035)], [(.175, .062)], [(.155, .074)], bez((.155, .074), (.125, .11), (.105, .17), (.092, .25), 5),
                 [(.098, .265)], [(.098, .290)], [(.082, .310)], [(.074, .34)])
    g.merge(revolve(base_p, 'PAINTMETAL', cd, 24))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        g.merge(revolve([(.001, .062), (.014, .062), (.014, .082), (.008, .088), (.001, .088)], 'METAL', STEEL, 8), T(math.cos(a) * .138, math.sin(a) * .138, 0))
    # clean tapered continuous pole (smooth UVs, no dark seams)
    pole_p = cat([(.074, .33)], [(.070, 1.05)], [(.076, 1.065)], [(.076, 1.095)], [(.068, 1.11)],
                 [(.058, h * .55)], [(.046, h - .14)], [(.052, h - .10)], [(.052, h - .05)], [(.038, h - .02)])
    g.merge(revolve(pole_p, 'PAINTMETAL', c, 20, ref=.08))
    # recessed electrical service door on the pole
    g.merge(rbox(.064, .022, .36, .006, 'PAINTMETAL', mulc(c, .90), (0, -.068, .70)))
    # stepped luminaire collar + 3 slim mounting ribs cradling the opal globe
    neck = cat([(.038, h - .02)], [(.065, h)], [(.086, h + .022)], [(.092, h + .055)], [(.082, h + .070)], [(.055, h + .068)])
    g.merge(revolve(neck, 'PAINTMETAL', cd, 20))
    for k in range(3):
        a = k * TAU / 3
        rib = np.array([[.076, 0, h + .04], [.145, 0, h + .11], [.165, 0, h + .22], [.142, 0, h + .32]])
        g.merge(rod(rib, .007, 'PAINTMETAL', cd, 6, up=(0, 1, 0)), Rz(a))
    # warm glowing opal egg globe (LAMP)
    eg = np.array([(.001, 0), (.082, .016), (.142, .082), (.166, .185), (.154, .295), (.112, .380), (.052, .426), (.001, .438)])
    g.merge(revolve(eg + [0, h + .055], 'LAMP', hexc('#fff2dc', .95 * power), 24))
    return g, [light((0, 0, h + .27), 135 * power, (1.0, .80, .54), .16)]

def boat(seed=0, L=3.55, B=1.36, D=.54):
    """Traditional Canarian painted wooden rowing boat (barca): watertight double-skin hull, closed gunwale cap,
    welded transom, 7 curved internal ribs, elevated duckboard floorboards, bow bench, properly fitted thwarts,
    forged oarlocks, 2 wooden oars resting inside, bow mooring ring + coiled hemp rope onto the sand.
    Keel on z=0, bow towards +X."""
    rng = rng_(seed); g = Geo(); nu, nv = 26, 17; u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv)
    # fuller traditional fishing-boat beam profile with graceful pointed bow (+X) and square transom (-X)
    bh = np.where(u >= .40, np.sqrt(np.clip(1 - ((u - .40) / .60) ** 2, 0, 1)), 1 - .38 * (np.maximum(.40 - u, 0.0) / .40) ** 1.7) * (B / 2)
    zk = .22 * np.clip((u - .72) / .28, 0, 1) ** 2 + .035 * np.clip((.22 - u) / .22, 0, 1)
    zt = D + .14 * np.clip((u - .52) / .48, 0, 1) ** 2 + .04 * np.clip((.22 - u) / .22, 0, 1)
    x = (u - .5) * L

    def hull_pts(off):
        b = np.maximum(bh - off, .003); z0 = zk + off * 1.05
        return np.stack([np.stack([[x[i], b[i] * vv, z0[i] + (zt[i] - z0[i]) * abs(vv) ** 2.25] for vv in v]) for i in range(nu)])

    Po = hull_pts(0.0); Pi = hull_pts(.036); Pi[:, [0, -1], 2] = Po[:, [0, -1], 2]
    # slight weathered marine paint variation (sun-bleached white topsides, cobalt sheer, brick-red bottom, bright pale grey-blue inside)
    def paint(P, inside):
        z = P[..., 2]; zt_ = zt[:, None]; n = fbm(P.reshape(-1, 3) * 1.4, 3, seed + 11).reshape(P.shape[:2])
        if not inside:
            c = np.where((zt_ - z < .105)[..., None], np.array(BLUE[:3]), np.array(hexc('#f1eee6')[:3]))
            # thin cobalt pinstripe below the sheer strake
            stripe = ((zt_ - z > .135) & (zt_ - z < .155))[..., None]
            c = np.where(stripe, np.array(BLUE_D[:3]), c)
            c = np.where((z < .145 + zk[:, None])[..., None], np.array(hexc('#84332a')[:3]), c)
            c = c * (.94 + .08 * n[..., None])
        else:
            c = np.where((zt_ - z < .085)[..., None], np.array(BLUE[:3]), np.array(hexc('#c4cbd0')[:3]))
            c = c * (.92 + .08 * n[..., None])
        return np.concatenate([np.clip(c, 0, 1), np.full(z.shape + (1,), .24)], -1)

    go = grid(Po, 'WOODPAINT', paint(Po, False), 'arc'); gi = grid(Pi, 'WOODPAINT', paint(Pi, True), 'arc', flip=True)
    if face_normals(go.V[0], go.F[0])[:, 2].mean() > 0:
        go.F[0] = go.F[0][:, ::-1]; go.UV[0] = go.UV[0][:, ::-1]
        gi.F[0] = gi.F[0][:, ::-1]; gi.UV[0] = gi.UV[0][:, ::-1]
    g.merge(go); g.merge(gi)
    # external wooden keel timber along the bottom
    keel = np.c_[x, np.zeros(nu), zk - .018]
    g.merge(bar(keel, .055, .055, 'WOODPAINT', hexc('#7b2f27', .35), .010, up=(0, 0, 1)))
    # closed bevelled gunwale rubbing strakes on both sides
    for j in (0, nv - 1):
        path = np.array([(Po[i, j] + Pi[i, j]) / 2 + [0, 0, .010] for i in range(nu)])
        g.merge(bar(path, .052, .034, 'WOODPAINT', BLUE, .009, up=(0, 0, 1)))
    # welded solid transom board (outer + inner + top cap, zero gap)
    tr_o = np.c_[Po[0, :, 1], Po[0, :, 2]]; tr_i = np.c_[Pi[0, :, 1], Pi[0, :, 2]]
    fo = earclip(tr_o); fi = earclip(tr_i)
    g.add(np.c_[np.full(len(tr_o), x[0]), tr_o], fo[:, ::-1], 'WOODPAINT', hexc('#ece9e0', .28))
    g.add(np.c_[np.full(len(tr_i), x[0] + .036), tr_i], fi, 'WOODPAINT', hexc('#bdc5ca', .26))
    g.merge(bar(np.array([[x[0] + .018, Po[0, 0, 1], Po[0, 0, 2] + .010], [x[0] + .018, Po[0, -1, 1], Po[0, -1, 2] + .010]]), .054, .036, 'WOODPAINT', BLUE, .009, up=(0, 0, 1)))
    # 7 curved wooden internal frames/ribs hugging the inner hull
    for uu in np.linspace(.14, .82, 7):
        i = int(round(uu * (nu - 1))); rp = Pi[i, 1:-1].copy(); rp[:, 2] += .008
        g.merge(bar(rp, .024, .022, 'WOODPAINT', hexc('#b0b8bd', .26), .005, up=(1, 0, 0)))
    # elevated 5-slat sun-bleached duckboard floorboards (sit cleanly above hull bottom so sand never clips & bilge reads sunlit)
    for sy in (-2, -1, 0, 1, 2):
        sl_len = L * (.62 if abs(sy) <= 1 else .52)
        g.merge(board(sl_len, .105, .022, 'WOOD', jitter(rng, hexc('#baa88e', .24), .05, .01), .004, rng), T(-.14, sy * .122, .148))
    # triangular bow deck locker bench (+X end)
    i_bow = int(round(.80 * (nu - 1))); wb = bh[i_bow] * 1.75
    g.merge(rbox(.46, wb, .032, .008, 'WOODPAINT', hexc('#eef0ec', .20), (x[i_bow] + .18, 0, zt[i_bow] - .11)))
    # 2 fitted rowing thwarts nested strictly inside the inner hull beam
    for uu, zz in ((.28, .32), (.58, .35)):
        i = int(round(uu * (nu - 1)))
        # width of inner hull at height zz (invert |vv|^2.25)
        frac = np.clip((zz - (zk[i] + .038)) / max(zt[i] - zk[i] - .038, .1), .1, 1.0) ** (1.0 / 2.25)
        w = max(.35, (bh[i] - .042) * 2 * frac)
        g.merge(board(.24, w, .032, 'WOOD', jitter(rng, hexc('#b7a387', .25), .04, .01), .007, rng), T(x[i], 0, zz))
    # forged oarlocks (scalmi) mounted on the gunwales
    i_oar = int(round(.46 * (nu - 1)))
    for s in (-1, 1):
        oy = s * (bh[i_oar] - .015); oz = zt[i_oar] + .028
        g.merge(rod([[x[i_oar], oy, oz], [x[i_oar], oy, oz + .055]], .009, 'IRON', hexc('#353536', .25), 8))
        g.merge(rod([[x[i_oar] - .035, oy, oz + .095], [x[i_oar] - .022, oy, oz + .055], [x[i_oar] + .022, oy, oz + .055], [x[i_oar] + .035, oy, oz + .095]], .007, 'IRON', hexc('#353536', .25), 6))
    # 2 wooden oars resting neatly across both thwarts
    def oar(sd):
        r2 = rng_(sd); og = Geo(); wt = jitter(r2, hexc('#c4a374', .22), .05, .01)
        og.merge(rod([[0, 0, 0], [1.46, 0, 0]], [.016, .021], 'WOOD', wt, 10, up=(0, 0, 1), tip=.01))
        og.merge(rbox(.54, .112, .016, .006, 'WOODPAINT', hexc('#ebe7dd', .22), (1.70, 0, 0)))
        og.merge(rbox(.14, .114, .018, .004, 'WOODPAINT', BLUE, (1.85, 0, 0)))
        return og
    g.merge(oar(seed + 41), T(-.92, -.17, .356) @ Rz(.10) @ Ry(-.025))
    g.merge(oar(seed + 42), T(-.86, .16, .362) @ Rz(-.12) @ Ry(-.020))
    # bow mooring ring + coiled hemp rope draped over the bow onto the sand
    bow = np.array([x[-1] - .06, 0, zt[-1] - .02])
    g.merge(torus(.038, .009, 'IRON', hexc('#383736', .35), 0, 14, 6), T(*(bow + [.07, 0, -.04])) @ Ry(math.pi / 2))
    rpath = catmull([bow + [.08, 0, -.05], bow + [.26, .06, -.16], bow + [.42, .12, -.38], bow + [.58, .18, -.52],
                     bow + [.74, .06, -.54], bow + [.66, -.12, -.54], bow + [.50, -.08, -.54], bow + [.56, .08, -.53]], 5)
    g.merge(rope(rpath, .014, 'ROPE', hexc('#c9ba9b', .25), 2, .05, .20, 6))
    return g

def wine_barrel(seed=0, h=.88, r_mid=.31, r_end=.245):
    """Standing oak wine barrel (used outside Fogalera in ref 04 and Tapas Oscar in P5): individual curved staves,
    recessed planked top/bottom heads, 4 forged iron hoops with rivets."""
    rng = rng_(seed); g = Geo(); ns = 20; a = np.linspace(0, TAU, ns, endpoint=False); da = TAU / ns
    zs = np.linspace(0, h, 9); rr = r_end + (r_mid - r_end) * np.sin(np.pi * zs / h) ** .85
    wt = jitter(rng, col('oak', .22), .06, .012)
    for k in range(ns):
        a0, a1 = a[k] + .004, a[k] + da - .004; sc = jitter(rng, wt, .09, .015)
        P = np.stack([np.c_[np.cos(a0) * rr, np.sin(a0) * rr, zs], np.c_[np.cos((a0 + a1) / 2) * (rr + .004), np.sin((a0 + a1) / 2) * (rr + .004), zs], np.c_[np.cos(a1) * rr, np.sin(a1) * rr, zs]], 1)
        g.merge(grid(P, 'WOOD', sc, 'arc', flip=True))
    # inner rim lip + recessed top head planks
    g.merge(revolve([(r_end, h), (r_end - .024, h), (r_end - .026, h - .05), (.002, h - .05)], 'WOOD', mulc(wt, .82), 28))
    for k in range(5):
        y = (k - 2) * (r_end * .35); lx = math.sqrt(max(.01, (r_end - .025) ** 2 - y * y)) * 2
        g.merge(board(lx, r_end * .33, .018, 'WOOD', jitter(rng, wt, .06), .003, rng), T(0, y, h - .042))
    # 4 forged iron hoops
    ic = jitter(rng, col('iron', .30), .08)
    for fz, hw in ((.08, .036), (.27, .032), (.73, .032), (.92, .036)):
        z = fz * h; rh = r_end + (r_mid - r_end) * math.sin(math.pi * fz) ** .85 + .006
        g.merge(revolve([(rh - .004, z - hw / 2), (rh + .005, z - hw / 2), (rh + .005, z + hw / 2), (rh - .004, z + hw / 2)], 'IRON', ic, 28))
    return age(g, seed, .08, wl=.2, z0=0, z1=.22, dirt=.45, dark=.16)

def trash_bin(seed=0, h=.88):
    """Coastal cylindrical dark-slate painted metal promenade bin on a slim post (ref 10, beside the steps)."""
    rng = rng_(seed); g = Geo(); c = jitter(rng, hexc('#2f3f52', .12), .04, .008); cd = mulc(c, .78)
    g.merge(revolve([(.001, 0), (.11, 0), (.11, .016), (.038, .024), (.034, h * .92)], 'PAINTMETAL', cd, 16), T(0, .18, 0))
    g.merge(bar([[0, .18, .28], [0, .06, .28]], .036, .030, 'PAINTMETAL', cd, .005))
    g.merge(bar([[0, .18, .72], [0, .06, .72]], .036, .030, 'PAINTMETAL', cd, .005))
    # perforated/ribbed cylinder body
    body = cat([(.001, .22)], [(.155, .22)], [(.168, .24)], [(.172, .74)], [(.165, .755)], [(.152, .755)], [(.148, .25)], [(.001, .25)])
    g.merge(revolve(body, 'PAINTMETAL', c, 24))
    for z in (.32, .46, .60): g.merge(torus(.174, .006, 'PAINTMETAL', mulc(c, 1.12), z, 24, 6))
    # domed rain hood
    hood = cat([(.175, .86)], bez((.175, .86), (.165, .91), (.09, .94), (.002, .945), 5))
    g.merge(revolve(hood, 'PAINTMETAL', cd, 24))
    for a in (0, math.pi): g.merge(rod([[math.cos(a) * .162, math.sin(a) * .162, .74], [math.cos(a) * .162, math.sin(a) * .162, .865]], .009, 'PAINTMETAL', cd, 8))
    return g

def coastal_sconce(seed=0, power=.85):
    """Coastal nautical caged brass/dark-iron bulkhead wall lamp (wall plane y=0, protrudes to -Y). Returns (geo, [light])."""
    rng = rng_(seed); g = Geo(); ic = jitter(rng, hexc('#272b30', .18), .06); br = jitter(rng, col('brass', .22), .05)
    # circular backplate + short curved swan arm + hood + caged glass dome
    g.merge(revolve([(.001, 0), (.072, 0), (.075, .012), (.062, .022), (.022, .028)], 'IRON', ic, 18), Rx(math.pi / 2))
    arm = bez((0, -.02, 0), (0, -.12, .04), (0, -.20, .06), (0, -.24, -.01), 7)
    g.merge(rod(arm, .011, 'IRON', ic, 8, up=(1, 0, 0)))
    hood = cat([(.022, .055)], [(.038, .048)], bez((.038, .048), (.105, .035), (.135, .010), (.142, -.018), 5), [(.128, -.018)], [(.032, .038)])
    g.merge(revolve(hood, 'IRON', ic, 22), T(0, -.24, -.01))
    # glass bell + warm bulb + cage guards
    gl = cat([(.001, -.135)], bez((.001, -.135), (.052, -.132), (.058, -.085), (.050, -.015), 5))
    g.merge(revolve(gl, 'GLASS', (1.0, .95, .86, power * .75), 16), T(0, -.24, -.01))
    g.merge(revolve(bez((.001, -.105), (.026, -.100), (.028, -.062), (.014, -.025), 4), 'LAMP', hexc('#ffd08a', power), 12), T(0, -.24, -.01))
    g.merge(torus(.056, .0045, 'IRON', br, -.082, 16, 5), T(0, -.24, -.01))
    for k in range(4):
        a = k * math.pi / 2
        wire = np.array([[.052, 0, -.018], [.058, 0, -.082], [.046, 0, -.132], [0, 0, -.144]])
        g.merge(rod(wire, .0038, 'IRON', br, 5, up=(0, 1, 0)), T(0, -.24, -.01) @ Rz(a))
    return g, [light((0, -.24, -.08), 18.0 * power, (1.0, .82, .56), .06)]

def rock(seed=0, r=.4, flat=.6, tint=LAVA_T):
    """Porous coastal volcanic basalt boulder with faceted ridges & sunlit edges; base at z=0."""
    rng = rng_(seed); V, F = ico(1.0, 3)
    n1 = fbm(V * 1.25 + seed * 3.7, 3, seed); n2 = fbm(V * 3.8 + seed, 2, seed + 1)
    ridge = 1 - np.abs(n2)
    k = 1 + .30 * n1 + .11 * ridge
    V = V * k[:, None] * [r * rng.uniform(.82, 1.22), r * rng.uniform(.72, 1.04), r * flat]
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * .32, V[:, 2])
    c = np.asarray(tint[:3])[None] * rng.uniform(.86, 1.12) * (.86 + .28 * np.clip(V[:, 2] / max(r * flat, .05), 0, 1) + .12 * ridge)[:, None]
    t = np.c_[np.clip(c, 0, 1), np.full(len(V), .26)]
    return Geo().add(V, F, 'LAVA', t)

def sign_hanging(rect, w=.86, h=.54, t=.048, arm=1.08, gap=.20, tint=hexc('#27282c', .22)):
    """Shop sign hanging at right angles to the facade (wall plane y=0, outside -Y) with wrought-iron scroll bracket
    and a small warm picture-light lamp above it so FOGALERA glows at blue hour. Returns (geo, [light])."""
    g = Geo(); u0, v0, u1, v1 = rect; y0, y1 = -gap - w, -gap; ic = hexc('#232224', .25)
    g.merge(rbox(t, w + .04, h + .04, .010, 'WOODPAINT', tint, (0, (y0 + y1) / 2, h / 2)))
    for s in (1, -1):                                                 # text reads left to right on both sides
        x = s * (t / 2 + .0025); V = [[x, y0, 0], [x, y1, 0], [x, y1, h], [x, y0, h]]
        uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]] if s > 0 else [[u1, v0], [u0, v0], [u0, v1], [u1, v1]]
        F = [[0, 1, 2, 3]] if s > 0 else [[3, 2, 1, 0]]; UV = np.array([uv]) if s > 0 else np.array([uv[::-1]])
        g.add(V, F, 'SIGN', (1, 1, 1, 0), UV)
    zb = h + .11
    g.merge(rod([[0, 0, zb], [0, -arm, zb]], .015, 'IRON', ic, 10, tip=.014))
    g.merge(rod([[0, 0, zb - .46], [0, -arm * .56, zb]], .011, 'IRON', ic, 8))
    # decorative wrought scroll curl under the arm
    sp = spiral(1.15, .016, .095, 22, 0.0, True)
    g.merge(rod(np.c_[np.zeros(len(sp)), -arm * .28 + sp[:, 0], zb - .11 + sp[:, 1]], .007, 'IRON', ic, 6, up=(1, 0, 0)))
    g.merge(rbox(.034, .022, .56, .006, 'IRON', ic, (0, -.011, zb - .22)))
    for y in (y0 + .10, y1 - .10):
        g.merge(rod([[0, y, zb], [0, y, h + .018]], .006, 'IRON', ic, 6))
        g.merge(torus(.016, .004, 'IRON', ic, 0, 12, 5), T(0, y, zb - .015) @ Ry(math.pi / 2))
    # tiny warm down-light spotlight hood over the sign centre
    yc = (y0 + y1) / 2
    g.merge(rbox(.16, .08, .035, .008, 'IRON', ic, (0, yc, zb + .022)))
    g.merge(sphere(.018, 'LAMP', hexc('#ffda9c', .85), 1), T(0, yc, zb + .004))
    return g, [light((0, yc, zb - .04), 8.0, (1.0, .80, .52), .05)]

def sign_fascia(rect, w=1.55, h=.52, t=.038, tint=hexc('#27282c', .22)):
    """Flat facade-mounted signboard (wall plane y=0, faces -Y, origin bottom centre)."""
    g = Geo(); u0, v0, u1, v1 = rect
    g.merge(rbox(w + .04, t, h + .04, .009, 'WOODPAINT', tint, (0, -t / 2, h / 2)))
    y = -(t + .0025); V = [[-w / 2, y, 0], [w / 2, y, 0], [w / 2, y, h], [-w / 2, y, h]]
    UV = np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]])
    g.add(V, [[0, 1, 2, 3]], 'SIGN', (1, 1, 1, 0), UV)
    return g

def seagull(seed=0, scale=1.0):
    """Organic coastal yellow-legged gull (Larus michahellis) sculpted via implicit surface nets (matching
    props_animals.py pigeon craft): smooth torso/neck/head, sculpted folded wings tapering cleanly into dark
    primary tips, hooked yellow bill with crimson spot, glossy dark eyes, slender jointed legs & webbed toes.
    Origin = between feet at z=0, facing -Y."""
    rng = rng_(seed); s = scale; zb = .105
    yaw = float(rng.uniform(-.28, .28)); Rh = _Rz3(yaw)
    body_c = np.array([0, .012, zb + .062]) * s
    Rb = _Rx3(.18)
    chest = body_c + np.array([0, -.052, .004]) * s
    neck0 = body_c + np.array([0, -.056, .042]) * s
    neck1 = body_c + np.array([0, -.082, .092]) * s
    head = body_c + np.array([0, -.092, .122]) * s
    tail0 = body_c + np.array([0, .105, .004]) * s
    tail1 = body_c + np.array([0, .205, -.026]) * s
    ta = math.atan2(tail1[2] - tail0[2], tail1[1] - tail0[1])

    def F(P):
        # streamlined gull torso + plump breast
        d = sd_ellipsoid(P, body_c, np.array([.058, .112, .054]) * s, Rb)
        d = smin(d, sd_ellipsoid(P, chest, np.array([.052, .052, .050]) * s), .024 * s)
        # graceful curved neck & slightly turned ovoid gull head
        d = smin(d, sd_capsule(P, neck0, neck1, .034 * s, .026 * s), .020 * s)
        d = smin(d, sd_capsule(P, neck1, head, .026 * s, .024 * s), .015 * s)
        d = smin(d, sd_ellipsoid(P, head, np.array([.028, .038, .029]) * s, Rh), .010 * s)
        # sculpted folded wings hugging flanks and tapering smoothly into a streamlined crossed point over the tail
        for k in (-1, 1):
            wc = body_c + np.array([k * .042, .032, .016]) * s
            d = smin(d, sd_ellipsoid(P, wc, np.array([.022, .105, .042]) * s, _Rx3(.14) @ _Rz3(-k * .07)), .012 * s)
            # smooth tapered primary wingtip flowing seamlessly back over the tail
            wt0 = body_c + np.array([k * .026, .110, .012]) * s
            wt1 = body_c + np.array([k * .005, .220, -.020]) * s
            d = smin(d, sd_capsule(P, wt0, wt1, .018 * s, .006 * s), .010 * s)
        # clean white fanned tail tucked gently underneath the dark wingtips
        d = smin(d, sd_ellipsoid(P, (tail0 + tail1) / 2 + np.array([0, -.010, -.012]) * s, np.array([.036, .062, .010]) * s, _Rx3(ta)), .014 * s)
        return d

    lo = np.array([-.10, -.17, zb - .03]) * s; hi = np.array([.10, .28, zb + .24]) * s
    V, Q = implicit(F, lo, hi, .0092 * s, project=2, relax=2)
    # vertex-painted Larus plumage: snow-white head/neck/chest/tail, smooth pearl-grey mantle/wings, jet-charcoal primaries with subtle white mirrors
    c = np.tile(np.asarray(col('#f4f2ec', .05), float), (len(V), 1))
    u = (V - body_c) @ Rb
    # pearl-slate gull mantle & folded wings (back + upper flanks, stopping cleanly before neck & chest)
    mantle = (
        smooth(-.035 * s, .005 * s, u[:, 1])
        * smooth(-.006 * s, .022 * s, u[:, 2] + .022 * s * smooth(.020 * s, .052 * s, np.abs(V[:, 0])))
        * (1.0 - smooth(.145 * s, .185 * s, V[:, 1]))
    )
    c[:, :3] = mixv(c[:, :3], col('#8f99a6'), np.clip(mantle * .95, 0, 1))
    # crisp white tertial crescent edge separating grey wing coverts from dark primaries
    cres = np.exp(-((V[:, 1] - .132 * s) / (.011 * s)) ** 2) * smooth(-.004 * s, .012 * s, V[:, 2] - body_c[2])
    c[:, :3] = mixv(c[:, :3], col('#f6f4ef'), np.clip(cres * .85, 0, 1))
    # jet-charcoal primary wingtips along the streamlined tapered tail point (upper half; white tail visible underneath)
    prim = smooth(.138 * s, .165 * s, V[:, 1]) * smooth(-.024 * s, -.005 * s, V[:, 2] - body_c[2])
    c[:, :3] = mixv(c[:, :3], col('#24262b'), np.clip(prim * .96, 0, 1))
    # tiny white mirror flecks right near the very wingtip
    mir = np.exp(-((V[:, 1] - .206 * s) / (.008 * s)) ** 2) * prim
    c[:, :3] = mixv(c[:, :3], col('#f2f0ea'), np.clip(mir * .65, 0, 1))
    # soft feather micro-variation
    c[:, :3] *= (1 + .035 * fbm(V / (.014 * s), 2, seed))[:, None]
    c[:, 3] = .06
    g = Geo().add(V, Q, 'PAPER', np.clip(c, 0, 1))

    # sculpted hooked yellow gull bill with iconic red gonys spot
    fwd = Rh @ unit(np.array([0, -1.0, -.12]))
    up_h = np.array([0.0, 0.0, 1.0])
    side_h = unit(np.cross(fwd, up_h))
    b0 = head + fwd * (.028 * s) + np.array([0, 0, -.004 * s])
    b1 = head + fwd * (.062 * s) + np.array([0, 0, -.006 * s])
    b2 = head + fwd * (.084 * s) + np.array([0, 0, -.016 * s])
    g.merge(rod(np.array([b0, b1, b2]), np.array([.0095, .0075, .0022]) * s, 'CERAMIC', col('#e6b632', .06), 8))
    # crimson gonys spot on lower mandible
    g.merge(sphere(.0046 * s, 'CERAMIC', col('#c8322a', .05), 1, (.85, 1.2, .9), tuple(head + fwd * (.064 * s) + np.array([0, 0, -.011 * s]))))
    # glossy dark eyes with tiny pale-yellow orbital ring
    for k in (-1, 1):
        ep = head + side_h * (k * .022 * s) + fwd * (.010 * s) + np.array([0, 0, .008 * s])
        g.merge(sphere(.0058 * s, 'CERAMIC', col('#dcc064', .05), 1, (1, 1, 1), tuple(ep)))
        g.merge(sphere(.0046 * s, 'CERAMIC', col('#151517', .02), 1, (1, 1, 1), tuple(ep + side_h * (k * .0022 * s))))
    # slender jointed yellow legs + 3-toed webbed feet resting cleanly on z=0
    leg_c = col('#d89c36', .08)
    for k in (-1, 1):
        hip = np.array([k * .024, .010, zb + .022]) * s
        ankle = np.array([k * .026, .022, zb * .52]) * s
        ft = np.array([k * .025, -.002, .004]) * s
        g.merge(rod(np.array([hip, ankle, ft + [0, 0, .006 * s]]), np.array([.0052, .0038, .0035]) * s, 'PAPER', leg_c, 6))
        toes = []
        for a, L in ((-.42, .036), (0.0, .042), (.42, .036)):
            p_end = ft + np.array([math.sin(a) * L, -math.cos(a) * L, -.001]) * s
            toes.append(p_end)
            g.merge(rod(np.array([ft + [0, 0, .003 * s], p_end]), np.array([.0024, .0016]) * s, 'PAPER', leg_c, 5))
        # subtle thin webbed membrane connecting the three front toes
        web_v = np.array([ft + [0, 0, .002 * s], toes[0], toes[1], toes[2]])
        g.add(web_v, [[0, 1, 2, -1], [0, 2, 3, -1], [2, 1, 0, -1], [3, 2, 0, -1]], 'PAPER', col('#cf9232', .10))
    return g

def water_tank(seed=0, r=.46, h=1.08, tint=hexc('#eceae3', .18)):
    """Roof water tank on a braced steel stand with lid and feed pipe (Canarian flat roofs)."""
    rng = rng_(seed); g = Geo(); z0 = .34; st = hexc('#7b8084', .25)
    for a in (.785, 2.356, 3.927, 5.498):
        x, y = math.cos(a) * r * .72, math.sin(a) * r * .72
        g.merge(rbox(.050, .050, z0, .006, 'PAINTMETAL', st, (x, y, z0 / 2)))
    g.merge(torus(r * .74, .018, 'PAINTMETAL', st, z0 - .02, 20, 6))
    prof = cat([(.001, z0)], [(r * .95, z0)], [(r, z0 + .05)], [(r, z0 + h - .09)], [(r * .88, z0 + h - .02)],
               [(r * .30, z0 + h + .02)], [(r * .30, z0 + h + .08)], [(.001, z0 + h + .085)])
    g.merge(revolve(prof, 'PAINTMETAL', jitter(rng, tint, .025, .008), 24))
    # feed pipe down to the roof slab
    g.merge(rod([[r * .72, 0, z0 + .12], [r * 1.15, 0, z0 + .12], [r * 1.15, 0, .0]], .018, 'PAINTMETAL', st, 8, up=(0, 1, 0)))
    return g

def roof_vent(seed=0):
    """Small whitewashed rooftop vent stack / skylight box so flat Canarian roofs look authentic."""
    rng = rng_(seed); g = Geo(); w = jitter(rng, WHITE_P, .02, .005)
    g.merge(rbox(.82, .64, .52, .016, 'WHITEWASH', w, (0, 0, .26)))
    g.merge(rbox(.88, .70, .06, .012, 'WHITEWASH', hexc('#e6e3dc', .12), (0, 0, .54)))
    for z in (.16, .24, .32, .40):
        g.merge(box(.48, .025, .022, 'PAINTMETAL', BLUE_D, .003), T(0, -.32, z) @ Rx(.45))
    return g

# ================================================================ P1 DUNES & P4 AV. MARITIMA HERO PROPS
def rock_lo(seed=0, r=.35, flat=.62, tint=LAVA_T, sub=2):
    """Lightweight faceted volcanic basalt boulder/stone (sub=2 -> 320 tris, sub=1 -> 80 tris); base near z=0."""
    rng = rng_(seed); V, F = ico(1.0, sub)
    n1 = fbm(V * 1.3 + seed * 3.1, 3, seed); n2 = fbm(V * 3.6 + seed, 2, seed + 1)
    k = 1 + .26 * n1 + .10 * (1 - np.abs(n2))
    V = V * k[:, None] * [r * rng.uniform(.80, 1.25), r * rng.uniform(.72, 1.10), r * flat * rng.uniform(.85, 1.15)]
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * .45, V[:, 2])
    c = np.asarray(tint[:3])[None] * rng.uniform(.82, 1.16) * (.86 + .24 * np.clip(V[:, 2] / max(r * flat, .05), 0, 1))[:, None]
    return Geo().add(V, F, 'LAVA', np.c_[np.clip(c, 0, 1), np.full(len(V), .26)])

def stone_ring(seed=0, r_in=2.12, r_out=2.72, h=1.06, open_deg=200.0, open_half=32.0, h_fn=None):
    """Corralejo Dunes volcanic dry-stone windbreak corral (~5 x 5 m, ~1.05 m high, leeward SSW opening, ref. 07).
    Course-by-course hand-stacked irregular dark basalt stones with recessed shadow core so zero daylight leaks.
    Returns (geo, col_hulls) in local ring frame (origin at ring centre; stones follow h_fn(x, y) if provided)."""
    rng = rng_(seed); g = Geo(); cols = []
    a_open = math.radians(90.0 - open_deg); half = math.radians(open_half)
    arc_span = TAU - 2 * half; a_start = a_open + half; a_end = a_start + arc_span
    z_at = (lambda x, y: float(h_fn(x, y))) if h_fn is not None else (lambda x, y: 0.0)
    # recessed dark basalt core inside the stone stack (prevents pinhole leaks between irregular dry stones)
    r_mid = (r_in + r_out) * .5
    n_seg = 28; angs = np.linspace(a_start + .05, a_end - .05, n_seg)
    c_prof = np.array([(-.15, -.14), (.15, -.14), (.11, h * .80), (-.11, h * .80)])
    c_path = np.array([[r_mid * math.cos(a), r_mid * math.sin(a), z_at(r_mid * math.cos(a), r_mid * math.sin(a))] for a in angs])
    g.merge(sweep(c_prof, c_path, 'LAVA', hexc('#2a2622', .36), caps=True))
    # 5 interlocking dry-stone courses (larger rugged foundation boulders -> flatter capstones on top)
    courses = [
        (-.02, .25, .24, .56, 36),   # base course (slightly embedded in sand)
        (.22,  .22, .21, .52, 40),
        (.43,  .21, .19, .48, 42),
        (.63,  .20, .18, .44, 44),
        (.82,  .18, .16, .40, 44),   # top capstones
    ]
    pal = [hexc(c, .26) for c in ('#46403a', '#3d3732', '#524b43', '#36312d', '#5c5247', '#4a423a')]
    sid = seed * 1000
    for ci, (z_off, dz, r_nom, w_wall, n_st) in enumerate(courses):
        # stagger angular phase on alternate courses like real masonry
        phase = .5 / n_st if (ci % 2) else 0.0
        for side_r in (-1, 1) if ci < 3 else (0,):
            for k in range(n_st):
                u = (k + .5 + phase * (1 if side_r >= 0 else -1)) / n_st
                if u <= .01 or u >= .99: continue
                a = a_start + u * arc_span
                if side_r == 0:
                    rad = r_mid + float(rng.uniform(-.04, .04))
                    sr = r_nom * float(rng.uniform(.95, 1.28))
                    flat_s = (dz * .72) / max(sr, .05)
                else:
                    rad = r_mid + side_r * (w_wall * .26) + float(rng.uniform(-.03, .03))
                    sr = r_nom * float(rng.uniform(.82, 1.15))
                    flat_s = (dz * .78) / max(sr, .05)
                x, y = rad * math.cos(a), rad * math.sin(a)
                z0 = z_at(x, y) + z_off + float(rng.uniform(-.025, .025))
                # warm sunlit highlight on top capstones, darker weathered basalt low down
                tc = pal[int(rng.integers(len(pal)))]
                if ci == 4: tc = mulc(tc, 1.12)
                elif ci == 0: tc = mulc(tc, .88)
                st = rock_lo(sid, sr, flat_s, tc, sub=1); sid += 1
                m = T(x, y, z0 + dz * .38) @ Rz(a + math.pi / 2 + float(rng.uniform(-.35, .35))) @ Rx(float(rng.uniform(-.14, .14))) @ Ry(float(rng.uniform(-.14, .14)))
                g.merge(st, m)
    # finished door-jamb stone buttresses at both sides of the SSW entrance
    for ea in (a_start, a_end):
        for ci in range(5):
            x, y = r_mid * math.cos(ea), r_mid * math.sin(ea)
            z0 = z_at(x, y) + ci * .20 + .08
            st = rock_lo(sid, .24 - ci * .012, .56, pal[ci % len(pal)], sub=2); sid += 1
            g.merge(st, T(x, y, z0) @ Rz(ea + float(rng.uniform(-.4, .4))))
    # 8 arc collision hulls leaving the SSW entrance cleanly walkable
    for j in range(8):
        a0 = a_start + j * arc_span / 8; a1 = a_start + (j + 1) * arc_span / 8
        pts = []
        for a in (a0, (a0 + a1) * .5, a1):
            for r_ in (r_in - .04, r_out + .04):
                x, y = r_ * math.cos(a), r_ * math.sin(a); z0 = z_at(x, y)
                pts.append([x, y, z0 - .2]); pts.append([x, y, z0 + h + .05])
        cols.append(np.array(pts, float))
    return g, cols

def dune_post(seed=0, h=.74, w=.115):
    """Weathered sun-bleached timber roadside post lining FV-104 in the dunes (ref. 05). Base embedded -0.18 m."""
    rng = rng_(seed); g = Geo(); wt = jitter(rng, hexc('#8b7862', .28), .08, .012)
    hh = h + float(rng.uniform(-.04, .05))
    prof = np.array([
        (w * .52, -.18), (w * .52, hh - .04), (w * .48, hh - .025), (.003, hh)
    ])
    sq = polygon(4, 1.0, .16, math.pi / 4)
    def post_t(P):
        z = P[..., 2]; sand_col = smooth(.20, -.04, z)[..., None]
        c = np.asarray(wt[:3])[None, None] * (1.0 - .18 * sand_col) + np.array(hexc('#d4c4a2')[:3]) * (.14 * sand_col)
        return np.concatenate([np.clip(c, 0, 1), np.clip(.24 + .22 * sand_col[..., 0], 0, .55)[..., None]], -1)
    g.merge(polylathe(prof, sq, 'WOOD', wt, cap0=True, cap1=True, tintfn=post_t))
    # Authentic Canary Islands FV-104 roadside reflective marker strip near top of wooden bollard
    g.merge(rbox(w * .74, w * .74, .065, .004, 'PAINTMETAL', hexc('#f0ece4', .06), (0, 0, hh - .14)))
    g.merge(rbox(w * .77, w * .28, .042, .003, 'PAINTMETAL', hexc('#c83228', .06), (0, 0, hh - .14)))
    return age(g, seed, .08, wl=.20, z0=-.05, z1=.22, dirt=.35, dark=.14)

def dune_signpost(rect, seed=0):
    """Rustic weathered cedar Parque Natural signpost (origin bottom centre, board faces -Y & +Y)."""
    rng = rng_(seed); g = Geo(); u0, v0, u1, v1 = rect
    wt = jitter(rng, hexc('#785c40', .28), .06, .01)
    for sx in (-.52, .52):
        g.merge(rbox(.095, .095, 1.62, .010, 'WOOD', wt, (sx, 0, .71)))
    # pitched little cedar cap + plank backing
    g.merge(rbox(1.22, .055, .64, .010, 'WOOD', mulc(wt, .92), (0, 0, 1.18)))
    g.merge(rbox(1.28, .12, .048, .010, 'WOOD', mulc(wt, .82), (0, 0, 1.52)))
    w, h = 1.08, .54; z0, z1 = 1.18 - h / 2, 1.18 + h / 2
    for s in (-1, 1):
        y = s * (.029)
        V = [[-w / 2, y, z0], [w / 2, y, z0], [w / 2, y, z1], [-w / 2, y, z1]]
        uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]] if s < 0 else [[u1, v0], [u0, v0], [u0, v1], [u1, v1]]
        F = [[0, 1, 2, 3]] if s < 0 else [[3, 2, 1, 0]]; UV = np.array([uv]) if s < 0 else np.array([uv[::-1]])
        g.add(V, F, 'SIGN', (1, 1, 1, 0), UV)
    return g

def driftwood(seed=0, L=1.38, r=.105):
    """Sun-bleached gnarled coastal driftwood log resting on z=0 along X."""
    rng = rng_(seed); n = 11; u = np.linspace(0, 1, n)
    p = np.c_[(u - .5) * L, .09 * np.sin(u * 4.1 + seed), np.full(n, r * .72) + .025 * np.cos(u * 5.3 + seed)]
    rad = r * (.85 + .22 * np.sin(np.pi * u) + .08 * np.sin(u * 13 + seed))
    rad[0] *= .55; rad[-1] *= .48
    return rod(p, rad, 'WOOD', jitter(rng, hexc('#bcb2a0', .30), .05, .01), 10, up=(0, 0, 1), caps=True)

def corralejo_letters(h=1.02, depth=.22, w=6.35):
    """Iconic 3D bevelled white CORRALEJO letters on a low volcanic-stone & cobalt plinth along the spiaggetta
    seawall (ref. 03). Centered at x=0, bottom at z=0, reads C-O-R-R-A-L-E-J-O left-to-right from -Y (promenade)."""
    g = Geo(); wt = hexc('#faf9f4', .02); sw = h * .168; ch = .016; ph = .15
    # stepped basalt + cobalt plinth bar supporting all 9 letters
    g.merge(rbox(w + .46, depth + .18, ph, .014, 'LAVA', hexc('#45403b', .26), (0, 0, ph * .5)))
    g.merge(rbox(w + .34, depth + .08, .042, .008, 'PAINTMETAL', BLUE, (0, 0, ph + .018)))
    z0 = ph + .036
    word = 'CORRALEJO'; n = len(word); pitch = w / n; lw = pitch * .78; hh = h
    sec = rect_section(depth, sw, ch, n=1)

    def stroke(p0, p1):
        """Bevelled 3D straight bar from 2D (x,z) p0 to p1 in the letter plane."""
        a = np.array([p0[0], 0.0, p0[1]], float); b = np.array([p1[0], 0.0, p1[1]], float)
        return bar(np.array([a, b]), sw, depth, 'STONE', wt, ch, up=(0, 1, 0))

    def curve(pts2, closed=False):
        P = np.c_[pts2[:, 0], np.zeros(len(pts2)), pts2[:, 1]]
        return along(P, sec, 'STONE', wt, up=(0, 1, 0), closed=closed)

    for idx, ch_ in enumerate(word):
        cx = -w * .5 + pitch * (idx + .5); lg = Geo()
        rx = lw * .5 - sw * .5; rz = hh * .5 - sw * .5; zm = hh * .5
        if ch_ == 'C':
            th = np.linspace(math.radians(44), math.radians(316), 20)
            lg.merge(curve(np.c_[np.cos(th) * rx, zm + np.sin(th) * rz]))
        elif ch_ == 'O':
            th = np.linspace(0, TAU, 24, endpoint=False)
            lg.merge(curve(np.c_[np.cos(th) * rx, zm + np.sin(th) * rz], closed=True))
        elif ch_ == 'R':
            xL = -rx
            lg.merge(stroke((xL, 0), (xL, hh)))
            th = np.linspace(math.pi / 2, -math.pi / 2, 13)
            r_b = hh * .23; y_b = hh - sw * .5 - r_b
            pts = np.vstack([[(xL, hh - sw * .5)], np.c_[.02 + np.cos(th) * (rx * .92), y_b + np.sin(th) * r_b], [(xL, y_b - r_b)]])
            lg.merge(curve(pts))
            lg.merge(stroke((.02, y_b - r_b + .02), (rx + sw * .35, 0)))
        elif ch_ == 'A':
            lg.merge(stroke((-rx - sw * .25, 0), (-sw * .22, hh)))
            lg.merge(stroke((rx + sw * .25, 0), (sw * .22, hh)))
            lg.merge(stroke((-sw * .38, hh - sw * .5), (sw * .38, hh - sw * .5)))
            lg.merge(stroke((-rx * .68, hh * .34), (rx * .68, hh * .34)))
        elif ch_ == 'L':
            lg.merge(stroke((-rx, 0), (-rx, hh)))
            lg.merge(stroke((-rx - sw * .5, sw * .5), (rx + sw * .35, sw * .5)))
        elif ch_ == 'E':
            lg.merge(stroke((-rx, 0), (-rx, hh)))
            lg.merge(stroke((-rx - sw * .5, hh - sw * .5), (rx + sw * .35, hh - sw * .5)))
            lg.merge(stroke((-rx - sw * .5, zm), (rx * .82, zm)))
            lg.merge(stroke((-rx - sw * .5, sw * .5), (rx + sw * .35, sw * .5)))
        elif ch_ == 'J':
            th = np.linspace(0, -math.pi, 13)
            r_j = rx * .92; y_j = sw * .5 + r_j
            pts = np.vstack([[(r_j, hh)], np.c_[np.cos(th) * r_j, y_j + np.sin(th) * r_j]])
            lg.merge(curve(pts))
            lg.merge(stroke((-rx * .2, hh - sw * .5), (rx + sw * .35, hh - sw * .5)))
        g.merge(lg, T(cx, 0, z0))
    return g

def catamaran(seed=0, L=4.55, B=2.12):
    """Beached white Hobie-style twin-hull sailing catamaran on Av. Maritima cove (ref. 04): sculpted twin banana hulls
    with cobalt sheer stripes, 2 brushed aluminum crossbeams, taut black mesh trampoline, stub mast step & twin rudders.
    Keels near z=0, bows toward +X."""
    rng = rng_(seed); g = Geo(); nu, nv = 22, 13; u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv)
    # sleek symmetric banana hull profile
    x = (u - .5) * L
    hb = np.sin(np.pi * np.clip(u, .02, .98)) ** .75 * .20
    zk = .18 * np.clip((u - .70) / .30, 0, 1) ** 2.2 + .06 * np.clip((.18 - u) / .18, 0, 1) ** 2
    zt = .48 + .14 * np.clip((u - .68) / .32, 0, 1) ** 1.8 - .05 * np.clip((.25 - u) / .25, 0, 1)
    wh = hexc('#f4f3ee', .08); al = hexc('#c2c7cc', .16)
    for sy in (-1, 1):
        yc = sy * (B * .5 - .20)
        # closed hull surface (v=-1..1 around bottom, plus flat deck cap)
        P = np.stack([np.stack([[x[i], yc + hb[i] * vv, zk[i] + (zt[i] - zk[i]) * abs(vv) ** 1.7] for vv in v]) for i in range(nu)])
        t_h = np.empty(P.shape[:2] + (4,)); z_ = P[..., 2]; stripe = ((zt[:, None] - z_) > .05) & ((zt[:, None] - z_) < .12)
        t_h[..., :3] = np.where(stripe[..., None], np.array(BLUE[:3]), np.array(wh[:3]))
        t_h[..., 3] = .08
        hg = grid(P, 'PAINTMETAL', t_h, 'arc')
        if face_normals(hg.V[0], hg.F[0])[:, 2].mean() > 0: hg.F[0] = hg.F[0][:, ::-1]; hg.UV[0] = hg.UV[0][:, ::-1]
        g.merge(hg)
        # closed top deck strip
        Pd = np.stack([np.c_[x, np.full(nu, yc - hb), zt], np.c_[x, np.full(nu, yc + hb), zt]], 1)
        g.merge(grid(Pd, 'PAINTMETAL', wh, 'arc').facing(np.array([0, 0, 1.0])))
        # kicked-up stern rudder blade (-X end)
        g.merge(rbox(.08, .05, .36, .008, 'PAINTMETAL', BLUE_D, (x[0] - .06, yc, .34)))
        g.merge(rbox(.46, .026, .16, .006, 'PAINTMETAL', wh, (0, 0, 0)), T(x[0] - .26, yc, .40) @ Ry(.35))
        # aluminum pylon uprights supporting crossbeams
        for xb in (-.85, .82):
            g.merge(rbox(.08, .08, .22, .008, 'METAL', al, (xb, yc, .52)))
    # 2 extruded aluminum crossbeams + black taut trampoline deck
    for xb in (-.85, .82):
        g.merge(bar([[xb, -B * .5 + .14, .61], [xb, B * .5 - .14, .61]], .095, .075, 'METAL', al, .012, up=(0, 0, 1)))
    # longitudinal trampoline rails + taut dark mesh sheet
    for sy in (-1, 1):
        g.merge(rod([[-.86, sy * (B * .5 - .22), .61], [.84, sy * (B * .5 - .22), .61]], .020, 'METAL', al, 8))
    xs_t = np.linspace(-.82, .78, 8); ys_t = np.linspace(-B * .5 + .23, B * .5 - .23, 8)
    Xt, Yt = np.meshgrid(xs_t, ys_t, indexing='ij')
    sag = .028 * (1 - (Xt / .82) ** 2) * (1 - (Yt / (B * .5 - .23)) ** 2)
    Pt = np.stack([Xt, Yt, .615 - sag], -1)
    g.merge(grid(Pt, 'FABRIC', hexc('#262a30', .12), 'arc').facing(np.array([0, 0, 1.0])))
    # stepped mast base + dolphin striker strut + neatly resting lowered mast / boom along the trampoline
    g.merge(revolve([(.001, .64), (.055, .64), (.045, .74), (.001, .76)], 'METAL', al, 12), T(.82, 0, 0))
    g.merge(rod([[-1.75, -.14, .67], [1.95, .08, .69]], .030, 'METAL', al, 10, up=(0, 0, 1), caps=True))
    # coiled white bow painter rope
    rpath = catmull([[L * .48, -B * .5 + .20, .54], [L * .54, -B * .5 + .30, .28], [L * .62, -B * .5 + .45, .04],
                     [L * .74, -B * .5 + .32, .02], [L * .66, -B * .5 + .14, .02], [L * .56, -B * .5 + .24, .03]], 4)
    g.merge(rope(rpath, .012, 'ROPE', hexc('#ded8c8', .18), 2, .05, .20, 6))
    return g

def coastal_pergola(w=7.6, d=2.9, h=2.76, tint=BLUE_D, roof_tint=WHITE_P, glass_front=True, lights=True, seed=0):
    """Av. Maritima cobalt-blue waterfront dining pergola (ref. 04): chamfered cobalt timber posts with plinth shoes,
    perimeter header beams, overhead white/blue shade rafters, low glass sea-breeze windbreak balustrade & festoon lights.
    Origin = floor centre; +Y = sea side, -Y = town/facade side. Returns (geo, lights)."""
    rng = rng_(seed); g = Geo(); ls = []
    nx = max(2, int(round(w / 2.55)) + 1); xs = np.linspace(-w * .5, w * .5, nx); ys = (-d * .5, d * .5)
    for x in xs:
        for y in ys:
            # stainless base shoe + subdivided chamfered cobalt timber post strictly in open air (z = .062 .. h-.142, zero black Cycles bleed!)
            g.merge(rbox(.16, .16, .06, .008, 'METAL', STEEL, (x, y, .03)))
            pz0, pz1 = .062, h - .142
            g.merge(rbox(.125, .125, pz1 - pz0, .012, 'PAINTMETAL', tint, (x, y, (pz0 + pz1) * .5), sub=(1, 1, 4)))
    # perimeter fascia beams
    for y in ys: g.merge(rbox(w + .24, .14, .18, .012, 'PAINTMETAL', tint, (0, y, h - .05)))
    for x in (xs[0], xs[-1]): g.merge(rbox(.14, d + .24, .18, .012, 'PAINTMETAL', tint, (x, 0, h - .05)))
    # overhead shade slats casting rhythmic Mediterranean shadows onto the tables
    n_slat = max(8, int(round(w / .26)))
    for sx in np.linspace(-w * .5 + .14, w * .5 - .14, n_slat):
        g.merge(rbox(.045, d + .14, .085, .006, 'PAINTMETAL', roof_tint, (sx, 0, h + .04)))
    # low glass windbreak balustrade along the sea/promenade edge (+Y) and both ends
    if glass_front:
        gh = 1.08
        for a, b in zip(xs[:-1], xs[1:]):
            g.merge(rbox(b - a - .12, .055, .055, .006, 'PAINTMETAL', tint, ((a + b) * .5, d * .5, gh)))
            g.merge(rbox(b - a - .12, .055, .055, .006, 'PAINTMETAL', tint, ((a + b) * .5, d * .5, .16)))
            g.merge(box(b - a - .16, .012, gh - .20, 'GLASS', (.92, .97, 1.0, .12), 0.0, ((a + b) * .5, d * .5, (gh + .16) * .5)))
    # warm festoon bulbs along the sea-side eave
    if lights:
        from . import props as PR
        sg, sl = PR.string_lights((-w * .48, d * .5 - .10, h - .14), (w * .48, d * .5 - .10, h - .14), sag=.10, n=max(7, int(w * 1.4)), seed=seed + 17, power=.55)
        g.merge(sg); ls += sl
    return g, ls

def harbour_crane(seed=0, h=9.2, boom=8.0):
    """Old Port steel lattice harbour crane (ref. 04 background, replacing grey P0 crane cubes): splayed portal legs
    with X-bracing, steel operator cab with glass window, counterweighted angled lattice jib boom & hoist hook.
    Origin = pier centre at z=0, boom reaches +X."""
    rng = rng_(seed); g = Geo(); ls = []
    c_main = jitter(rng, hexc('#35567c', .14), .04, .008)      # weathered marine industrial steel blue
    c_dark = jitter(rng, hexc('#2b3642', .20), .04, .008)      # dark machinery grey
    c_warn = hexc('#d49a2a', .18)                              # safety-ochre crane hook & cab trim
    # 4 splayed portal gantry legs (2.6 x 2.6 m base tapering to 1.7 x 1.7 m at z=4.8 m)
    zb = 4.6; r0, r1 = 1.35, .88
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = np.array([sx * r0, sy * r0, -.1]); p1 = np.array([sx * r1, sy * r1, zb])
            g.merge(bar([p0, p1], .24, .24, 'PAINTMETAL', c_main, .016))
            g.merge(rbox(.42, .42, .22, .015, 'IRON', c_dark, (sx * r0, sy * r0, .10)))
            legs.append((p0, p1))
    # horizontal portal beams + diagonal X-bracing
    for zf in (.48, .96):
        pts_r = [p0 + (p1 - p0) * zf for p0, p1 in legs]
        for a, b in ((0, 1), (1, 3), (3, 2), (2, 0)):
            g.merge(bar([pts_r[a], pts_r[b]], .14, .14, 'PAINTMETAL', c_main, .010))
    for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
        p0a, p1a = legs[a]; p0b, p1b = legs[b]
        g.merge(rod([p0a + (p1a - p0a) * .50, p0b + (p1b - p0b) * .94], .042, 'PAINTMETAL', c_main, 6))
        g.merge(rod([p0b + (p1b - p0b) * .50, p0a + (p1a - p0a) * .94], .042, 'PAINTMETAL', c_main, 6))
    # slewing ring + machinery deck + operator cab + rear counterweight
    g.merge(revolve([(.88, zb), (.88, zb + .32), (.68, zb + .38), (.68, zb + .56), (.001, zb + .56)], 'IRON', c_dark, 18))
    zc = zb + .56
    g.merge(rbox(2.8, 1.9, 1.85, .035, 'PAINTMETAL', c_main, (-.25, 0, zc + .92)))
    g.merge(rbox(1.15, 1.45, .95, .025, 'IRON', c_dark, (-1.85, 0, zc + .65)))     # rear counterweight
    # glazed operator cab front (+X side) + warm beacon light
    g.merge(rbox(1.05, 1.25, 1.45, .025, 'PAINTMETAL', hexc('#ebe9e2', .12), (1.10, 0, zc + .82)))
    g.merge(box(.04, 1.05, .82, 'GLASS', (1.0, .92, .74, .65), 0.0, (1.63, 0, zc + .92)))
    g.merge(sphere(.08, 'LAMP', hexc('#ffb454', .9), 1, (1, 1, 1), (-.25, 0, zc + 2.02)))
    ls.append(light((-.25, 0, zc + 2.06), 14.0, (1.0, .70, .38), .08))
    # angled lattice jib boom rising from cab top out over the water (+X, +Z)
    b0 = np.array([.55, 0, zc + 1.45]); b1 = np.array([.55 + boom, 0, h + 1.85])
    # 4 corner chords of the tapering lattice jib
    n_bay = 8; d_b = b1 - b0; t_b = unit(d_b); s_b = np.array([0, 1.0, 0]); u_b = unit(np.cross(s_b, t_b))
    def chord(f, sy, su):
        w_ = lerp(.52, .22, f); h_ = lerp(.58, .24, f)
        return b0 + d_b * f + s_b * (sy * w_) + u_b * (su * h_)
    for sy in (-1, 1):
        for su in (-1, 1):
            g.merge(rod([chord(0, sy, su), chord(1, sy, su)], .048, 'PAINTMETAL', c_main, 6))
    for k in range(n_bay):
        f0, f1 = k / n_bay, (k + 1) / n_bay
        for sy in (-1, 1):
            g.merge(rod([chord(f0, sy, -1), chord(f1, sy, 1)], .028, 'PAINTMETAL', c_main, 5))
            g.merge(rod([chord(f0, sy, 1), chord(f0, sy, -1)], .028, 'PAINTMETAL', c_main, 5))
        for su in (-1, 1):
            g.merge(rod([chord(f0, -1, su), chord(f0, 1, su)], .028, 'PAINTMETAL', c_main, 5))
    # stay cables from gantry A-frame apex to boom tip + hanging hoist cable & yellow hook block
    apex = np.array([-.65, 0, zc + 3.45])
    for sy in (-.55, .55):
        g.merge(rod([[-.95, sy, zc + 1.80], apex + [0, sy * .35, 0], [.55, sy, zc + 1.80]], .055, 'PAINTMETAL', c_main, 6))
        g.merge(rod([apex + [0, sy * .35, 0], chord(.96, 1 if sy > 0 else -1, 1)], .018, 'IRON', c_dark, 5))
    tip = b1
    g.merge(rod([tip + [0, -.07, -.1], tip + [0, -.07, -3.4]], .012, 'IRON', c_dark, 5))
    g.merge(rod([tip + [0, .07, -.1], tip + [0, .07, -3.4]], .012, 'IRON', c_dark, 5))
    g.merge(rbox(.26, .28, .44, .025, 'PAINTMETAL', c_warn, tuple(tip + [0, 0, -3.55])))
    return g, ls

def harbour_bollard(seed=0):
    """Chunky weathered cast-iron port mooring bollard + coiled thick mooring hawser."""
    rng = rng_(seed); g = Geo(); ic = jitter(rng, hexc('#292c30', .28), .06)
    g.merge(rbox(.46, .46, .07, .012, 'IRON', ic, (0, 0, .035)))
    g.merge(revolve([(.15, .06), (.13, .16), (.125, .44), (.18, .48), (.18, .55), (.14, .58), (.002, .59)], 'IRON', ic, 18))
    # coiled hawser loop around the bollard neck
    th = np.linspace(0, TAU * 2.4, 32); r_ = .155 + .018 * (th / TAU)
    rp = np.c_[np.cos(th) * r_, np.sin(th) * r_, .10 + .026 * (th / TAU)]
    g.merge(rope(rp, .022, 'ROPE', hexc('#c5b696', .28), 3, .08, .22, 6))
    return g

def seafront_bench(seed=0, w=1.65):
    """Coastal slatted warm-teak & cobalt-enamel iron promenade bench (faces +Y toward the sea)."""
    rng = rng_(seed); g = Geo(); wt = jitter(rng, hexc('#9f7c56', .20), .05, .01); ic = BLUE_D
    for sx in (-w * .42, w * .42):
        # curved cast-iron coastal side frame
        g.merge(bar([[sx, -.22, 0], [sx, -.22, .44], [sx, .24, .44], [sx, .24, 0]], .042, .048, 'PAINTMETAL', ic, .008, up=(1, 0, 0)))
        g.merge(bar([[sx, -.22, .44], [sx, -.30, .86]], .040, .044, 'PAINTMETAL', ic, .008, up=(1, 0, 0)))
        g.merge(bar([[sx, -.26, .64], [sx, .20, .64], [sx, .22, .44]], .030, .032, 'PAINTMETAL', ic, .006, up=(1, 0, 0)))
    for k, y_ in enumerate((-.16, -.03, .10, .22)):
        g.merge(board(w, .095, .028, 'WOOD', jitter(rng, wt, .05), .005, rng), T(0, y_, .455))
    for k, z_ in enumerate((.58, .70, .82)):
        y_ = -.22 - (z_ - .44) * .19
        g.merge(board(w, .090, .026, 'WOOD', jitter(rng, wt, .05), .005, rng), T(0, y_, z_) @ Rx(math.radians(78)))
    return g

def palm_planter(r=.98, h=.42, seed=0):
    """Circular whitewashed Canarian tree well with smooth coastal concrete rim & volcanic gravel mulch bed."""
    rng = rng_(seed); g = Geo()
    # subdivided outer wall strictly in open air above slabs (z = 0.004 .. h - 0.074) so Cycles bakes bright sunlit whitewash!
    g.merge(revolve([(r, -.02), (r, .015), (r, .12), (r, .23), (r, h - .074), (r - .14, h - .074), (r - .14, .06)], 'WHITEWASH', jitter(rng, WHITE_P, .02), 28))
    g.merge(revolve([(r + .03, h - .07), (r + .03, h), (r - .16, h), (r - .16, h - .07)], 'STONE', hexc('#eae7df', .10), 28))
    # dark porous volcanic picón (lapilli) gravel mulch inside the well
    g.merge(revolve([(.002, h - .06), (r - .15, h - .08)], 'LAVA', hexc('#3c3732', .30), 22))
    return g

# ================================================================ P5 TAPAS OSCAR & CALLE IGLESIA HERO PROPS
def wagon_wheel(r=.45, depth=.075, spokes=10, seed=0):
    """Authentic rustic weathered dark-wood wagon wheel mounted flat on the facade (plane XZ, faces -Y; refs 08, 09)."""
    rng = rng_(seed); g = Geo()
    wt = jitter(rng, hexc('#543824', .26), .06, .01)
    ic = hexc('#2a2624', .34)
    # outer wooden felloe rim + thin iron outer tire band (in XZ plane)
    th = np.linspace(0, TAU, 28, endpoint=False)
    p_rim = np.c_[np.cos(th) * (r - .036), np.zeros(len(th)), np.sin(th) * (r - .036)]
    g.merge(along(p_rim, rect_section(.062, depth, .009, 1), 'WOOD', wt, up=(0, 1, 0), closed=True))
    p_iron = np.c_[np.cos(th) * (r - .005), np.zeros(len(th)), np.sin(th) * (r - .005)]
    g.merge(along(p_iron, rect_section(.014, depth + .006, .003, 1), 'IRON', ic, up=(0, 1, 0), closed=True))
    # central turned wooden hub + iron hubcap along Y
    hub = revolve([(0.002, -.058), (.072, -.058), (.095, -.035), (.095, .035), (.072, .055), (.002, .055)], 'WOOD', mulc(wt, .88), 14)
    g.merge(hub, Rx(-math.pi / 2))
    cap = revolve([(.002, -.068), (.042, -.068), (.048, -.054), (.002, -.054)], 'IRON', ic, 12)
    g.merge(cap, Rx(-math.pi / 2))
    # radial tapered wooden spokes (endpoints cleanly inside open gap between hub and felloe)
    for k in range(spokes):
        a = k * TAU / spokes
        p0 = np.array([math.cos(a) * .088, 0.0, math.sin(a) * .088])
        p1 = np.array([math.cos(a) * (r - .064), 0.0, math.sin(a) * (r - .064)])
        g.merge(rod(np.array([p0, (p0 + p1) * .5, p1]), np.array([.020, .016, .015]), 'WOOD', jitter(rng, wt, .07), 8, up=(0, 1, 0), caps=True))
    return g

def tapas_oscar_letters(w=3.20, h_line=.50, depth=.075):
    """Iconic 3D sculptural dark-iron stacked TAPAS / OSCAR facade letters on slim horizontal rails (refs 08, 09).
    Centered at x=0, z=0, faces -Y (mounted ~0.06 m proud of the ochre parapet wall)."""
    g = Geo(); ic = hexc('#2c241e', .32); sw = h_line * .195; ch = .008
    sec = rect_section(depth, sw, ch, n=1)

    def stroke(p0, p1):
        a = np.array([p0[0], 0.0, p0[1]], float); b = np.array([p1[0], 0.0, p1[1]], float)
        return bar(np.array([a, (a + b) * .5, b]), sw, depth, 'IRON', ic, ch, up=(0, 1, 0))

    def curve(pts2, closed=False):
        P = np.c_[pts2[:, 0], np.zeros(len(pts2)), pts2[:, 1]]
        return along(P, sec, 'IRON', ic, up=(0, 1, 0), closed=closed)

    def make_word(word, w_tot, hh, z_base):
        n = len(word); pitch = w_tot / n; lw = pitch * .76
        rx = lw * .5 - sw * .5; rz = hh * .5 - sw * .5; zm = hh * .5
        # slim horizontal iron mounting bar + 4 standoff pins behind letters (refs 08, 09!)
        g.merge(rbox(w_tot * .94, .022, .030, .004, 'IRON', ic, (0, .042, z_base + hh * .12)))
        g.merge(rbox(w_tot * .94, .022, .030, .004, 'IRON', ic, (0, .042, z_base + hh * .84)))
        for sx in np.linspace(-w_tot * .42, w_tot * .42, 4):
            g.merge(rbox(.024, .09, .024, .004, 'IRON', ic, (sx, .085, z_base + hh * .48)))
        for idx, ch_ in enumerate(word):
            cx = -w_tot * .5 + pitch * (idx + .5); lg = Geo()
            if ch_ == 'T':
                lg.merge(stroke((0, 0), (0, hh - sw * .45)))
                lg.merge(stroke((-rx - sw * .35, hh - sw * .5), (rx + sw * .35, hh - sw * .5)))
            elif ch_ == 'A':
                lg.merge(stroke((-rx - sw * .15, 0), (-sw * .20, hh)))
                lg.merge(stroke((rx + sw * .15, 0), (sw * .20, hh)))
                lg.merge(stroke((-sw * .32, hh - sw * .48), (sw * .32, hh - sw * .48)))
                lg.merge(stroke((-rx * .62, hh * .34), (rx * .62, hh * .34)))
            elif ch_ == 'P':
                xL = -rx; lg.merge(stroke((xL, 0), (xL, hh)))
                th = np.linspace(math.pi / 2, -math.pi / 2, 11)
                rb = hh * .24; yb = hh - sw * .5 - rb
                pts = np.vstack([[(xL, hh - sw * .5)], np.c_[.01 + np.cos(th) * (rx * .92), yb + np.sin(th) * rb], [(xL, yb - rb)]])
                lg.merge(curve(pts))
            elif ch_ == 'S':
                # clean bold S from top-right -> top-left -> middle -> bottom-right -> bottom-left
                th1 = np.linspace(math.radians(32), math.radians(245), 11)
                th2 = np.linspace(math.radians(65), math.radians(-148), 11)
                rb = hh * .225
                pts = np.vstack([
                    np.c_[np.cos(th1) * (rx * .88), hh - sw * .5 - rb + np.sin(th1) * rb],
                    np.c_[np.cos(th2) * (rx * .92), sw * .5 + rb + np.sin(th2) * rb],
                ])
                lg.merge(curve(pts))
            elif ch_ == 'O':
                th = np.linspace(0, TAU, 20, endpoint=False)
                lg.merge(curve(np.c_[np.cos(th) * rx, zm + np.sin(th) * rz], closed=True))
            elif ch_ == 'C':
                th = np.linspace(math.radians(44), math.radians(316), 16)
                lg.merge(curve(np.c_[np.cos(th) * rx, zm + np.sin(th) * rz]))
            elif ch_ == 'R':
                xL = -rx; lg.merge(stroke((xL, 0), (xL, hh)))
                th = np.linspace(math.pi / 2, -math.pi / 2, 11)
                rb = hh * .23; yb = hh - sw * .5 - rb
                pts = np.vstack([[(xL, hh - sw * .5)], np.c_[.01 + np.cos(th) * (rx * .92), yb + np.sin(th) * rb], [(xL, yb - rb)]])
                lg.merge(curve(pts))
                lg.merge(stroke((.02, yb - rb + .02), (rx + sw * .25, 0)))
            g.merge(lg, T(cx, 0, z_base))

    make_word('TAPAS', w * .92, h_line, .10)
    make_word('OSCAR', w, h_line, -h_line - .08)
    return g

def x_timber_railing(w, h=.94, bays=None, seed=0):
    """Dark stained-wood rooftop terrace railing with crisp X cross-braces (refs 08, 09). Centered X in [-w/2, w/2], z in [0, h]."""
    rng = rng_(seed); g = Geo(); wt = jitter(rng, hexc('#3b2d23', .26), .05, .01)
    nb = bays or max(2, int(round(w / .95)))
    xs = np.linspace(-w * .5, w * .5, nb + 1)
    # bottom & top horizontal rails (open above z=0.015 so zero parapet-occlusion!)
    g.merge(rbox(w + .06, .085, .055, .008, 'WOOD', wt, (0, 0, .065), sub=(max(2, nb * 2), 1, 1)))
    g.merge(rbox(w + .10, .105, .062, .010, 'WOOD', mulc(wt, 1.06), (0, 0, h - .031), sub=(max(2, nb * 2), 1, 1)))
    # vertical posts strictly between z=0.015 and z=h+0.04
    for x in xs:
        g.merge(rbox(.088, .088, h + .04, .009, 'WOOD', jitter(rng, wt, .06), (x, 0, h * .5 + .02), sub=(1, 1, 3)))
    # crisp X cross-braces inside each bay (slightly inset inside rails)
    z0, z1 = .10, h - .07
    for x0, x1 in zip(xs[:-1], xs[1:]):
        xi0, xi1 = x0 + .055, x1 - .055
        if xi1 - xi0 < .18: continue
        for p0, p1 in (([xi0, 0, z0], [xi1, 0, z1]), ([xi0, 0, z1], [xi1, 0, z0])):
            pa, pb = np.array(p0, float), np.array(p1, float)
            g.merge(bar(np.array([pa, (pa + pb) * .5, pb]), .044, .056, 'WOOD', jitter(rng, wt, .06), .005, up=(0, 1, 0)))
    return g

def awning_post_flowers(h=2.76, flower_z=2.12, flowers=True, seed=0):
    """Piazza-craft dark wrought-iron awning post with scrolled brackets & twin handcrafted terracotta flower boxes (ref 08)."""
    rng = rng_(seed); g = Geo(); ic = hexc('#343230', .22); ic_d = hexc('#242220', .26)
    # Molded cast-iron plinth base & turned column strictly in open air (z = 0.01 .. h - 0.04)
    g.merge(revolve([(.004, .0), (.115, .0), (.110, .035), (.082, .065), (.052, .14), (.042, .18)], 'IRON', ic_d, 14))
    g.merge(rod(np.array([[0, 0, .14], [0, 0, h * .45], [0, 0, h - .02]]), .036, 'IRON', ic, 12, caps=True))
    g.merge(torus(.044, .009, 'IRON', ic_d, h - .32, 14, 5))
    # Forged horizontal cross-arm & scrolled diagonal braces supporting the awning frame!
    g.merge(rod(np.array([[-.26, 0, h - .28], [.26, 0, h - .28]]), .014, 'IRON', ic, 8, caps=True))
    for s_br in (-1, 1):
        br_p = catmull([[0, 0, h - .56], [s_br * .11, 0, h - .42], [s_br * .22, 0, h - .28]], 2)
        g.merge(rod(br_p, .009, 'IRON', ic_d, 6))
    if flowers:
        pot_c = hexc('#b85d46', .20)         # authentic weathered terracotta coastal flower boxes (replaces plastic neon pink!)
        soil_c = hexc('#4a382a', .34)
        for sx in (-.17, .17):
            g.merge(rbox(.28, .18, .15, .014, 'TERRACOTTA', jitter(rng, pot_c, .05), (sx, -.02, flower_z)))
            g.merge(rbox(.30, .20, .026, .007, 'TERRACOTTA', mulc(pot_c, .90), (sx, -.02, flower_z + .072)))
            g.merge(rbox(.24, .14, .025, .004, 'SOIL', soil_c, (sx, -.02, flower_z + .070)))
            # Forged iron cradle strap holding the terracotta box
            g.merge(rbox(.29, .19, .016, .003, 'IRON', ic_d, (sx, -.02, flower_z - .02)))
            # Lush overflowing Mediterranean crimson/coral/rose geranium & trailing ivy sprays
            for k in range(38):
                a_f = float(rng.uniform(0, TAU))
                rr_f = float(rng.uniform(0.01, .16))
                fx = sx + math.cos(a_f) * rr_f
                fy = -.02 + math.sin(a_f) * rr_f * .76
                cascade_drop = -.09 * max(0.0, rr_f - .08) / .08
                fz = flower_z + .090 + float(rng.uniform(0, .135)) + cascade_drop
                is_bl = (k % 3 == 0)
                if is_bl:
                    fc = hexc(rng.choice(['#cc3252', '#e46278', '#d8385c', '#f2e8dc']), .10)
                    V_, F_ = ico(float(rng.uniform(.018, .028)), 1)
                    g.add(V_ * [1.15, 1.05, .82] + [fx, fy, fz], F_, 'PETAL', fc)
                else:
                    fc = hexc(rng.choice(['#2c5824', '#3d6e30', '#4f823a', '#24481e']), .14)
                    lf = Geo().add(np.array([[0, 0, 0], [.018, -.016, .006], [.042, 0, .004], [.018, .016, .006]]),
                                   [[0, 1, 2, 3], [3, 2, 1, 0]], 'LEAF', fc)
                    g.merge(lf, T(fx, fy, fz) @ Rz(a_f + float(rng.uniform(-.5, .5))) @ Ry(float(rng.uniform(-.35, .45))))
    return g

def tapas_table_set(seed=0, cloth=True, chairs=3):
    """Tapas Oscar rustic dark-walnut table with Piazza-grade PBD-draped mustard-yellow tablecloth,
    ceramic tapas bowls, olives/bread, stoneware plates, wine & bentwood chairs (refs 08, 09).
    Returns (geo, lights)."""
    from . import props as PR
    rng = rng_(seed); g = Geo(); ls = []
    w, d, h = .86, .86, .75
    if cloth:
        # True Piazza PBD-simulated flowing mustard-gold linen tablecloth!
        g.merge(PR.cafe_table_square(seed=seed, w=w, d=d, h=h, cloth=True, color='#daa13c', over=.25))
        z_top = h + .008
    else:
        g.merge(PR.cafe_table_square(seed=seed, w=w, d=d, h=h, cloth=False))
        z_top = h + .002
    # Ceramic stoneware plates, terracotta cazuela tapas dish, bread basket, wine glasses, bottle & warm candle!
    plate_c = hexc('#ece4d0', .10)
    for px_, py_ in ((-.21, -.16), (.20, .16)):
        g.merge(revolve([(.002, 0), (.078, 0), (.118, .018), (.108, .022), (.072, .007), (.002, .007)], 'CERAMIC', plate_c, 16), T(px_, py_, z_top))
    # Glazed terracotta tapas cazuela dish with golden patatas/olives in center
    g.merge(revolve([(.002, 0), (.068, 0), (.082, .032), (.074, .034), (.062, .010), (.002, .010)], 'TERRACOTTA', hexc('#b85232', .14), 16), T(-.14, .18, z_top))
    for ko in range(5):
        ao = ko * TAU / 5
        g.merge(sphere(.014, 'FOOD', hexc('#c88234' if ko % 2 == 0 else '#5a6e2e', .18), 1, (1.1, .9, .7),
                       (-.14 + math.cos(ao) * .032, .18 + math.sin(ao) * .032, z_top + .024)))
    g.merge(PR.bottle(.30, seed=seed + 3), T(.08, -.14, z_top))
    g.merge(PR.wine_glass(.36), T(-.08, .08, z_top)); g.merge(PR.wine_glass(.28), T(.22, -.08, z_top))
    g.merge(PR.candle_jar(.75), T(-.01, -.02, z_top))
    ls.append(light((-.01, -.02, z_top + .06), 3.0, (1.0, .78, .46), .04))
    # Classic warm dark-walnut bentwood chairs cleanly clear of the flowing PBD cloth!
    chair_spots = [(-.68, .02, math.pi / 2), (.68, -.02, -math.pi / 2), (.02, -.68, 0.0), (-.02, .68, math.pi)]
    for k in range(min(chairs, len(chair_spots))):
        cx_, cy_, ang_ = chair_spots[k]
        g.merge(PR.bistro_chair(seed * 10 + k + 1), T(cx_, cy_, 0.0) @ Rz(ang_ + float(rng.uniform(-.14, .14))))
    return g, ls

def canarian_balcony(w=3.30, d=.88, h=2.55, bays=3, seed=0):
    """Iconic projecting dark-wood Canarian arched balcony (balcone canario di legno ad archi, right side of ref 08).
    Origin at wall attachment line (y=0), projects outward along -Y to y=-d, floor at z=0, eave roof at z=h."""
    rng = rng_(seed); g = Geo(); ls = []
    wt = jitter(rng, hexc('#5b341c', .22), .05, .01)
    wt_d = mulc(wt, .78); wt_l = mulc(wt, 1.15)
    # 5 cantilevered scrolled timber floor corbels projecting along -Y
    for cx in np.linspace(-w * .44, w * .44, 5):
        g.merge(rbox(.095, d + .08, .14, .010, 'WOOD', wt_d, (cx, -d * .5, -.07)))
        g.merge(rbox(.085, d * .55, .14, .012, 'WOOD', wt_d, (cx, -d * .28, -.19)))
    # moulded floor fascia slab
    g.merge(rbox(w + .10, d + .08, .12, .012, 'WOOD', wt, (0, -d * .5, .05)))
    # lower raised panelled wood balustrade (waist height z = 0.11 .. 1.02) on front & both sides!
    zh = .92
    g.merge(rbox(w + .04, .08, zh, .008, 'WOOD', wt, (0, -d + .04, .11 + zh * .5), sub=(bays * 2, 1, 2)))
    for sx in (-w * .5 + .04, w * .5 - .04):
        g.merge(rbox(.08, d, zh, .008, 'WOOD', wt, (sx, -d * .5, .11 + zh * .5), sub=(1, 2, 2)))
    # recessed decorative wooden panels + horizontal sill rail
    xs = np.linspace(-w * .5 + .06, w * .5 - .06, bays + 1)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        xm = (x0 + x1) * .5; bw = (x1 - x0) - .16
        g.merge(rbox(bw, .035, zh - .22, .006, 'WOOD', wt_l, (xm, -d - .005, .11 + zh * .5)))
    g.merge(rbox(w + .12, .12, .065, .009, 'WOOD', wt_d, (0, -d + .04, 1.04)))
    for sx in (-w * .5 + .04, w * .5 - .04):
        g.merge(rbox(.12, d + .06, .065, .009, 'WOOD', wt_d, (sx, -d * .5, 1.04)))
    # vertical colonnette posts + 3 graceful semicircular Canarian timber arches (front + 1 side arch each side!)
    z_col0, z_col1 = 1.07, h - .42
    for x in xs:
        g.merge(rbox(.085, .085, z_col1 - z_col0, .010, 'WOOD', wt, (x, -d + .04, (z_col0 + z_col1) * .5), sub=(1, 1, 3)))
    for x0, x1 in zip(xs[:-1], xs[1:]):
        xm = (x0 + x1) * .5; ra = (x1 - x0 - .08) * .5
        # spandrel arch header panel + curved semicircular arch moulding
        th = np.linspace(0, math.pi, 13)
        p_arch = np.c_[xm + np.cos(th) * ra, np.full(len(th), -d + .04), z_col1 - ra * .75 + np.sin(th) * (ra * .75)]
        g.merge(along(p_arch, rect_section(.075, .09, .008, 1), 'WOOD', wt_d, up=(0, 1, 0)))
    # side colonnettes at wall line + top timber frieze header beam
    for sx in (-w * .5 + .04, w * .5 - .04):
        g.merge(rbox(.085, .085, z_col1 - z_col0, .010, 'WOOD', wt, (sx, -.05, (z_col0 + z_col1) * .5), sub=(1, 1, 3)))
    g.merge(rbox(w + .16, d + .14, .18, .012, 'WOOD', wt_d, (0, -d * .5 - .02, h - .32)))
    # warm glowing interior glass backdrop inside the balcony gallery
    g.merge(rbox(w - .24, .04, h - .65, .004, 'GLASS', hexc('#f2b66a', .18), (0, -.06, .18 + (h - .65) * .5)))
    ls.append(light((0, -d * .45, h - .55), 14.0, (1.0, .74, .42), .10))
    # pitched Canarian terracotta-tiled balcony roof cap (ROOF)
    prof_r = np.array([[0.0, h - .18], [-d - .18, h - .38], [-d - .18, h - .45], [0.0, h - .25]])
    g.merge(extrude(prof_r, w + .24, 'ROOF', hexc('#b45a3a', .22), .008), Rz(math.pi / 2) @ T(0, 0, 0))
    return g, ls

def banner_sign_pole(rect, h=3.15, w=.72, bh=.98, seed=0):
    """Galvanized pole carrying a double-sided hanging street banner (e.g. '13 BISTROT & TAPAS BAR', ref 08)."""
    rng = rng_(seed); g = Geo(); u0, v0, u1, v1 = rect
    sc = hexc('#aeb4ba', .18); sc_d = hexc('#767c82', .22)
    g.merge(rbox(.16, .16, .032, .006, 'PAINTMETAL', sc_d, (0, 0, .018)))
    g.merge(rod(np.array([[0, 0, .035], [0, 0, h * .45], [0, 0, h]]), .036, 'PAINTMETAL', sc, 12, caps=True))
    # top & bottom banner spreader bars projecting +X from the pole
    z_top = h - .12; z_bot = z_top - bh
    g.merge(rod(np.array([[.03, 0, z_top], [w + .10, 0, z_top]]), .016, 'PAINTMETAL', sc_d, 8, caps=True))
    g.merge(rod(np.array([[.03, 0, z_bot], [w + .10, 0, z_bot]]), .016, 'PAINTMETAL', sc_d, 8, caps=True))
    g.merge(rbox(w + .02, .028, bh + .02, .004, 'WOOD', hexc('#8e7a5a', .20), (w * .5 + .05, 0, (z_top + z_bot) * .5)))
    for s in (-1, 1):
        y = s * .016
        V = [[.05, y, z_bot], [.05 + w, y, z_bot], [.05 + w, y, z_top], [.05, y, z_top]]
        uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]] if s < 0 else [[u1, v0], [u0, v0], [u0, v1], [u1, v1]]
        F = [[0, 1, 2, 3]] if s < 0 else [[3, 2, 1, 0]]; UV = np.array([uv]) if s < 0 else np.array([uv[::-1]])
        g.add(V, F, 'SIGN', (1, 1, 1, 0), UV)
    return g

# ================================================================ P6 AV. NTRA. SRA. DEL CARMEN PROPS (refs 01, 02)
def double_arc_lamp(seed=0, h=5.95, twin=True, power=1.0):
    """Iconic Av. del Carmen silver-grey tapered street lamp with sweeping arched boomerang arm(s) & sleek LED head
    (lampioni grigi ad arco doppio, refs 01 & 02!). Arms project along +X (and -X if twin=True)."""
    rng = rng_(seed); g = Geo(); ls = []
    sc = jitter(rng, hexc('#9ca2a8', .18), .02, .005); sc_d = mulc(sc, .78)
    # concrete plinth + bolted flange base + slim tapered galvanized pole
    g.merge(rbox(.32, .32, .06, .010, 'STONE', hexc('#c0bab0', .28), (0, 0, .03)))
    g.merge(revolve([(.14, .06), (.14, .09), (.095, .12), (.085, .55), (.068, h * .55), (.046, h - .05), (.038, h + .04), (.002, h + .06)], 'PAINTMETAL', sc, 16))
    # swept boomerang arm(s) curving gracefully upward and outward (ref 01!)
    arms = (1, -1) if twin else (1,)
    for sgn in arms:
        pts = np.array([
            [sgn * .03, 0, h - .95],
            [sgn * .36, 0, h - .42],
            [sgn * .86, 0, h - .04],
            [sgn * 1.48, 0, h + .14],
        ])
        g.merge(rod(pts, .026, 'PAINTMETAL', sc, 10, caps=True))
        # lower diagonal tension fin brace (signature detail in ref 01!)
        g.merge(rod(np.array([[sgn * .04, 0, h - 1.30], [sgn * .48, 0, h - .42]]), .014, 'PAINTMETAL', sc_d, 8, caps=True))
        # sleek flat cobra LED luminaire housing + glowing warm-white underside lens
        lx, lz = sgn * 1.62, h + .16
        g.merge(rbox(.46, .20, .068, .012, 'PAINTMETAL', sc_d, (lx, 0, lz)))
        g.merge(rbox(.34, .14, .020, .004, 'LAMP', hexc('#fff4e2', .96 * power), (lx, 0, lz - .036)))
        ls.append(light((lx, 0, lz - .14), 145.0 * power, (1.0, .86, .66), .16))
    return g, ls

def bollard_black(seed=0, h=.82):
    """Slim matte-charcoal pedestrian street bollard with brushed silver reflective band (paletti neri, ref. 02)."""
    rng = rng_(seed); g = Geo()
    bc = jitter(rng, hexc('#27292e', .24), .02, .005)
    g.merge(revolve([(.085, -.02), (.085, .025), (.062, .035), (.054, h - .04), (.048, h - .015), (.002, h)], 'PAINTMETAL', bc, 14))
    g.merge(revolve([(.057, h - .16), (.057, h - .11)], 'METAL', hexc('#d8dce0', .12), 14))
    return g

def ring_sculpture(seed=0):
    """Iconic curved laminated pale-wood solar ring sculpture on Av. del Carmen pedestrian plaza (scultura ad anello,
    ref. 02 right-center!). Stands ~2.05 m tall, faces along +/-Y (wide face toward approaching walkers)."""
    rng = rng_(seed); g = Geo(); ls = []
    # low stone plinth base
    g.merge(rbox(1.55, .64, .14, .014, 'STONE', hexc('#cfc8be', .22), (0, 0, .07)))
    # organic slightly teardrop-oval ring (outer radius ~0.94 m, inner hole ~0.52 m, thickness 0.36 m along Y)
    n_seg = 28; th = np.linspace(0, TAU, n_seg + 1)
    # pale honey-birch laminated ribs running radially around the ring (signature ribbed look in ref. 02!)
    zc = 1.06
    for k in range(n_seg):
        a0 = th[k]; am = (th[k] + th[k + 1]) * .5
        # slightly wider at upper-left like the organic pebble ring in ref. 02
        oval = 1.0 + .06 * math.sin(am * 2 + .5) + .04 * math.cos(am - .6)
        r_mid = .73 * oval; w_rad = .40 * oval
        px = math.cos(am) * r_mid; pz = zc + math.sin(am) * (r_mid * 1.04)
        wc = jitter(rng, hexc('#d8c096', .18), .04, .008)
        g.merge(rbox(w_rad, .36, .155, .012, 'WOOD', wc, (0, 0, 0)), T(px, 0, pz) @ Ry(-am))
    # dark recessed photovoltaic solar lattice panel centered inside the ring aperture (ref. 02!)
    g.merge(rbox(.72, .08, .86, .012, 'PAINTMETAL', hexc('#22262e', .16), (0, 0, zc)))
    # low-contrast graphite grid cells on front & back faces of the panel: the centre reads as a dark lens (video v_00275)
    for sy in (-.044, .044):
        for gx in (-.22, 0.0, .22):
            g.merge(rbox(.012, .008, .80, .002, 'METAL', hexc('#2a2d31', .16), (gx, sy, zc)))
        for gz in (zc - .26, zc, zc + .26):
            g.merge(rbox(.66, .008, .012, .002, 'METAL', hexc('#2a2d31', .16), (0, sy, gz)))
    # two small low dark planters flanking the sculpture base (ref. 02!)
    for sx in (-1.02, 1.02):
        g.merge(revolve([(.18, 0), (.24, .34), (.26, .37), (.21, .37), (.19, .32)], 'STONE', hexc('#4a4c50', .28), 14), T(sx, 0, 0))
        g.merge(revolve([(.001, .31), (.19, .31)], 'SOIL', hexc('#483828', .40), 12), T(sx, 0, 0))
    return g, ls

def dir_signpost(rect, seed=0, h=3.25):
    """Galvanized Av. del Carmen directional street signpost carrying stacked yellow & white signs (ref. 01 right)."""
    rng = rng_(seed); g = Geo(); u0, v0, u1, v1 = rect
    sc = hexc('#aeb4ba', .18); sc_d = hexc('#6e747a', .22)
    g.merge(rbox(.18, .18, .035, .006, 'PAINTMETAL', sc_d, (0, 0, .018)))
    bw, bh = 1.04, 1.38; z0, z1 = h - bh - .04, h - .04
    # slim pole (r=0.024) neatly enclosed inside the 0.068 m thick sign housing so zero metal pokes through the text!
    g.merge(rod(np.array([[0, 0, .035], [0, 0, z0 + .06]]), .026, 'PAINTMETAL', sc, 12, caps=True))
    g.merge(rbox(bw + .04, .068, bh + .04, .006, 'PAINTMETAL', sc_d, (0, 0, (z0 + z1) * .5)))
    for s in (-1, 1):
        y = s * .036
        V = [[-bw * .5, y, z0], [bw * .5, y, z0], [bw * .5, y, z1], [-bw * .5, y, z1]]
        uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]] if s < 0 else [[u1, v0], [u0, v0], [u0, v1], [u1, v1]]
        F = [[0, 1, 2, 3]] if s < 0 else [[3, 2, 1, 0]]; UV = np.array([uv]) if s < 0 else np.array([uv[::-1]])
        g.add(V, F, 'SIGN', (1, 1, 1, 0), UV)
    return g

def bike_rack(seed=0, hoops=4):
    """Galvanized tubular U-hoop sidewalk bicycle rack (rastrelliera bici, ref. 01 foreground right)."""
    rng = rng_(seed); g = Geo()
    sc = hexc('#aeb4ba', .18); sc_d = hexc('#787e84', .22)
    L_ = (hoops - 1) * .52 + .36
    # twin bottom ground rails
    for sy in (-.26, .26):
        g.merge(rod(np.array([[-L_ * .5, sy, .022], [L_ * .5, sy, .022]]), .020, 'PAINTMETAL', sc_d, 8, caps=True))
    # inverted U steel hoops
    for k in range(hoops):
        x = -L_ * .5 + .18 + k * .52
        u_pts = np.array([[x, -.26, .02], [x, -.26, .58], [x, -.18, .72], [x, .18, .72], [x, .26, .58], [x, .26, .02]])
        g.merge(rod(u_pts, .018, 'PAINTMETAL', sc, 8, caps=True))
    return g


# ================================================================ 10/10 PIAZZA-GRADE CORRALEJO HERO PROPS
def _sd_rbox(P, c, b, r):
    """Rounded box SDF: centre c, half extents b (rounding included), edge radius r."""
    q = np.abs(P - np.asarray(c, float)) - (np.asarray(b, float) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


def alehop_cow(seed=66, decal_rect=None):
    """Life-size fibreglass Holstein cow of the ALE-HOP shops (Corralejo video, corner of Av. del Carmen), one SDF surface:
    2.20 m muzzle to tail, withers 1.32 m, flat flanks carrying the ALE-HOP decal, black patches on about half the body,
    cream horns curving up and forward, level ears, orange leather collar with buckle and a 16 cm brass bell, hooves bolted
    to 4 dark steel plates. decal_rect = [u0, v0, u1, v1] of 'alehop_cow' (signs_carmen): one SIGN_CARMEN quad 0.55 x 0.28 m
    on each flank, 1 cm off the surface. Origin on the ground under the middle of the body, facing +X."""
    ZP = .03                                                       # top of the hoof plates
    HF, HR = (.40, .165), (-.72, .165)                             # hoof centres (x, |y|): front, rear
    NA, NB = np.array([.40, 0, 1.06]), np.array([.74, 0, 1.30])    # neck axis

    def F(P):
        d = _sd_rbox(P, (-.20, 0, 1.00), (.58, .30, .30), .17)                                       # barrel, flat flanks
        d = smin(d, sd_ellipsoid(P, np.array([-.20, 0, .96]), np.array([.62, .29, .30])), .08)      # round belly
        d = smin(d, sd_ellipsoid(P, np.array([.30, 0, 1.03]), np.array([.28, .28, .29])), .10)      # chest, withers 1.32
        d = smin(d, sd_ellipsoid(P, np.array([-.68, 0, 1.05]), np.array([.30, .28, .29])), .10)     # rump
        for sy in (-1, 1):                                                                             # hook bones
            d = smin(d, sd_ellipsoid(P, np.array([-.56, sy * .19, 1.27]), np.array([.10, .08, .07])), .06)
        d = smin(d, sd_ellipsoid(P, np.array([-.52, 0, .66]), np.array([.16, .14, .11])), .05)      # udder + 4 teats
        for tx in (-.58, -.46):
            for ty in (-.055, .055):
                d = smin(d, sd_capsule(P, np.array([tx, ty, .60]), np.array([tx, ty, .49]), .02, .016), .015)
        for sy in (-1, 1):                                                                             # legs and hooves
            x, y = HF[0], sy * HF[1]
            d = smin(d, sd_capsule(P, np.array([x - .04, y * 1.06, .96]), np.array([x - .02, y, .50]), .105, .062), .07)
            d = smin(d, sd_capsule(P, np.array([x - .02, y, .50]), np.array([x, y, .11]), .058, .050), .03)
            d = smin(d, sd_ellipsoid(P, np.array([x + .015, y, ZP + .045]), np.array([.072, .056, .05])), .02)
            x, y = HR[0], sy * HR[1]
            d = smin(d, sd_capsule(P, np.array([x + .02, y * 1.08, 1.00]), np.array([x - .08, y, .52]), .125, .068), .07)
            d = smin(d, sd_capsule(P, np.array([x - .08, y, .52]), np.array([x, y, .11]), .060, .050), .03)
            d = smin(d, sd_ellipsoid(P, np.array([x + .015, y, ZP + .045]), np.array([.072, .056, .05])), .02)
        d = smin(d, sd_capsule(P, NA, NB, .22, .15), .08)                                              # neck
        d = smin(d, sd_ellipsoid(P, np.array([.44, 0, .90]), np.array([.15, .07, .12])), .06)        # dewlap
        d = smin(d, sd_ellipsoid(P, np.array([.80, 0, 1.35]), np.array([.13, .14, .12])), .06)        # skull
        d = smin(d, sd_capsule(P, np.array([.82, 0, 1.30]), np.array([1.00, 0, 1.08]), .125, .10), .05)   # face
        d = smin(d, sd_ellipsoid(P, np.array([1.02, 0, 1.04]), np.array([.09, .115, .09])), .04)     # muzzle
        d = smin(d, sd_capsule(P, np.array([-.96, 0, 1.26]), np.array([-1.03, .02, .64]), .034, .022), .03)  # tail
        d = smin(d, sd_ellipsoid(P, np.array([-1.04, .02, .56]), np.array([.05, .05, .10])), .02)    # tail tuft
        return np.maximum(d, -(P[:, 2] - ZP))

    V, Q = implicit(F, np.array([-1.16, -.42, 0.0]), np.array([1.18, .42, 1.52]), .024, project=2, relax=2)
    # glossy painted coat: white, black patches on about half the body, pink-grey muzzle, pink udder, dark hooves
    c = np.tile(np.asarray(col('#f4f2ee', .06), float), (len(V), 1)); n_sp = fbm(V * 3.1 + 1.7, 3, seed); spots = np.zeros(len(V))
    for sc_, sr_ in (([-.22, .30, 1.00], [.42, .20, .27]), ([-.20, -.30, 1.00], [.44, .20, .27]),     # big flank patches
                     ([-.25, .00, 1.31], [.50, .26, .10]),                                              # back
                     ([.52, .20, 1.12], [.22, .14, .22]), ([.46, -.20, 1.06], [.24, .14, .24]),      # neck, shoulders
                     ([-.74, .22, 1.10], [.18, .14, .17]), ([-.66, -.20, .96], [.15, .14, .16]),     # rump
                     ([.80, .12, 1.33], [.12, .07, .11]), ([.80, -.12, 1.33], [.12, .07, .11]),      # eyes and ears
                     ([.80, .00, 1.44], [.10, .12, .05]), ([-.99, .01, 1.05], [.07, .06, .24])):     # poll, tail
        r2 = np.sum(((V - np.array(sc_)) / np.array(sr_)) ** 2, 1)
        spots = np.maximum(spots, smooth(1.2, .78, r2 + .30 * n_sp))
    c[:, :3] = mixv(c[:, :3], col('#141414'), np.clip(spots, 0, 1))
    c[:, :3] = mixv(c[:, :3], col('#c99a96'), smooth(.13, .085, np.linalg.norm((V - np.array([1.03, 0, 1.03])) / np.array([1.0, 1.2, 1.0]), axis=1)))
    c[:, :3] = mixv(c[:, :3], col('#e89aa6'), smooth(.20, .13, np.linalg.norm((V - np.array([-.52, 0, .60])) / np.array([1.0, 1.0, 1.25]), axis=1)))
    c[:, :3] = mixv(c[:, :3], col('#2a2622'), smooth(.13, .10, V[:, 2]))
    g = Geo().add(V, Q, 'CERAMIC', np.clip(c, 0, 1))
    # horns (cream, up and forward), level ears, eyes, nostrils
    horn_c, ear_c = hexc('#efe4cf', .08), hexc('#141414', .06)
    for sy in (-1, 1):
        hp = catmull([[.78, sy * .09, 1.43], [.80, sy * .19, 1.48], [.83, sy * .25, 1.58], [.88, sy * .24, 1.68]], 4)
        g.merge(rod(hp, np.linspace(.045, .012, len(hp)), 'CERAMIC', horn_c, 10, caps=True))
        ep = catmull([[.78, sy * .12, 1.37], [.76, sy * .22, 1.375], [.74, sy * .32, 1.355]], 3)
        g.merge(along(ep, circle(1.0, 10), 'CERAMIC', ear_c, up=(0, 0, 1), scale=np.c_[np.linspace(.030, .016, len(ep)), np.linspace(.05, .065, len(ep))]))
        g.merge(sphere(.026, 'CERAMIC', hexc('#101114', .04), 1, (1, .85, 1), (.885, sy * .128, 1.31)))
        g.merge(sphere(.016, 'CERAMIC', hexc('#5a3432', .10), 1, (1, .8, .7), (1.10, sy * .046, 1.02)))
    # leather collar 7 cm tall hugging the real neck surface (bisection on F), brass buckle, 16 cm brass bell under the throat
    ax = (NB - NA) / np.linalg.norm(NB - NA); u = np.array([0, 1.0, 0]); w = np.cross(ax, u); cc = NA + (NB - NA) * .47
    th = np.linspace(0, TAU, 36, endpoint=False); dv = np.cos(th)[:, None] * w + np.sin(th)[:, None] * u
    lo, hi = np.full(36, .02), np.full(36, .60)
    for _ in range(28):
        mid = (lo + hi) * .5; ins = F(cc + dv * mid[:, None]) < 0; lo = np.where(ins, mid, lo); hi = np.where(ins, hi, mid)
    ring = cc + dv * (hi + .012)[:, None]
    g.merge(along(ring, rect_section(.07, .022, .006, 1), 'CERAMIC', hexc('#b8622a', .10), up=tuple(ax), closed=True))
    g.merge(rbox(.05, .03, .06, .006, 'BRASS', hexc('#c9a24a', .10), tuple(ring[9] + u * .012)))
    b = ring[int(np.argmin(ring[:, 2]))]; zt = b[2] - .03
    g.merge(rod([[b[0], 0, b[2] + .005], [b[0], 0, zt]], .012, 'BRASS', hexc('#b8913e', .10), 8))
    g.merge(revolve([(.002, .16), (.048, .16), (.052, .145), (.068, .012), (.064, 0.0), (.055, .012), (.042, .145), (.002, .15)],
                    'BRASS', hexc('#b8913e', .10), 4), T(b[0], 0, zt - .16) @ Rz(math.pi / 4))
    # 4 dark steel plates the hooves are bolted to
    for hx, hy in (HF, HR):
        for sy in (-1, 1):
            g.merge(rbox(.22, .14, ZP, .005, 'PAINTMETAL', hexc('#2a2a2a', .12), (hx + .015, sy * hy, ZP * .5)))
    # ALE-HOP decal on each flank patch, 1 cm off the outermost point of the flank under it
    if decal_rect is not None:
        u0, v0, u1, v1 = decal_rect; hw, hh, xc, zc = .275, .14, -.22, 1.00
        reg = (np.abs(V[:, 0] - xc) < hw + .02) & (np.abs(V[:, 2] - zc) < hh + .02)
        for sy in (1, -1):
            y = sy * ((sy * V[reg & (sy * V[:, 1] > 0), 1]).max() + .01)
            P4 = ([[xc + hw, y, zc - hh], [xc - hw, y, zc - hh], [xc - hw, y, zc + hh], [xc + hw, y, zc + hh]] if sy > 0 else
                  [[xc - hw, y, zc - hh], [xc + hw, y, zc - hh], [xc + hw, y, zc + hh], [xc - hw, y, zc + hh]])
            g.add(P4, [[0, 1, 2, 3]], 'SIGN_CARMEN', (1, 1, 1, 0), np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]]))
    return g


def beach_umbrella(seed=0, r=1.24, h=2.14, ribs=12, col_hex='#f6ecd8', stripe_hex=None):
    """Piazza-grade coastal beach parasol: turned teak pole with brass coupling & finial, 12-rib domed cloth canopy
    with bay sag between every rib, scalloped hanging valance & real wooden radial ribs visible underneath."""
    rng = rng_(seed); g = Geo()
    pole_c = jitter(rng, hexc('#96724a', .24), .05, .01)
    brass_c = hexc('#c89c42', .12)
    c1 = jitter(rng, hexc(col_hex, .08), .022, .005)
    c2 = jitter(rng, hexc(stripe_hex, .08), .022, .005) if stripe_hex else mulc(c1, .97)
    # Turned wooden mast + brass mid-joint ferrule + top wooden acorn finial
    g.merge(revolve([(.024, -.12), (.024, 1.06), (.021, h + .34), (.030, h + .39), (.002, h + .45)], 'WOOD', pole_c, 12))
    g.merge(revolve([(.027, 1.04), (.027, 1.12), (.023, 1.12)], 'BRASS', brass_c, 12))
    # 12-rib curved dome cloth canopy (top & underside) with catenary sag between ribs + scalloped valance!
    sub_per_rib = 3; n_th = ribs * sub_per_rib
    th = np.linspace(0, TAU, n_th, endpoint=False)
    rs_frac = np.array([0.02, 0.25, 0.55, 0.82, 1.00, 1.01, 1.01])
    zs_base = np.array([.38,  .33,  .22,  .09,  0.00, -.07, -.13])
    bay_phase = np.abs(np.sin(th * ribs * .5))
    P_top = np.empty((n_th, len(rs_frac), 3))
    T_top = np.empty((n_th, len(rs_frac), 4))
    for i, a in enumerate(th):
        rib_idx = (i // sub_per_rib) % 2
        col_i = c1 if rib_idx == 0 else c2
        sag_a = bay_phase[i]
        for j, (rf, zb) in enumerate(zip(rs_frac, zs_base)):
            rr_ = rf * r
            sag_z = -.026 * sag_a * math.sin(min(1.0, rf) * math.pi) if j < 5 else (.025 * (1.0 - sag_a) if j == 6 else 0.0)
            P_top[i, j] = [math.cos(a) * rr_, math.sin(a) * rr_, h + zb + sag_z]
            T_top[i, j] = col_i
    g.merge(grid(P_top, 'FABRIC', T_top, 'arc', closed_u=True).facing(np.array([0, 0, 1.0])))
    P_bot = P_top.copy(); P_bot[..., 2] -= .012
    T_bot = T_top.copy(); T_bot[..., :3] *= .93
    g.merge(grid(P_bot, 'FABRIC', T_bot, 'arc', closed_u=True).facing(np.array([0, 0, -1.0])))
    # Real wooden radial ribs & runner hub visible underneath the parasol!
    g.merge(revolve([(.024, h - .06), (.046, h - .05), (.046, h + .02), (.024, h + .03)], 'WOOD', mulc(pole_c, .85), 10))
    for k in range(ribs):
        a = k * TAU / ribs; ca, sa = math.cos(a), math.sin(a)
        rib_p = np.array([[ca * .03, sa * .03, h + .35], [ca * r * .55, sa * r * .55, h + .20], [ca * r * .98, sa * r * .98, h - .01]])
        g.merge(rod(rib_p, .009, 'WOOD', mulc(pole_c, .88), 5))
        g.merge(rod([[ca * .04, sa * .04, h - .01], [ca * r * .52, sa * r * .52, h + .19]], .007, 'WOOD', mulc(pole_c, .85), 5))
    return g


def sun_lounger(seed=0, frame_hex='#f3f0e8', cushion_hex='#e6decb', towel_hex=None):
    """Piazza-grade coastal slatted beach sun-lounger: curved perimeter frame, 4 tapered legs + rear wheels,
    individual wooden bed slats, hinged reclined backrest + rear prop bar, tufted mattress cushion + headrest bolster
    & optional organically draped beach towel. Origin ground center, headrest at -X, foot toward +X."""
    rng = rng_(seed); g = Geo()
    fc = jitter(rng, hexc(frame_hex, .08), .02, .005)
    cc = jitter(rng, hexc(cushion_hex, .14), .025, .005)
    # 2 longitudinal curved side rails + 4 legs + twin small rear wheels
    for sy in (-.28, .28):
        g.merge(rbox(1.82, .048, .058, .012, 'WHITEWASH', fc, (0, sy, .22)))
        for sx in (-.72, .72):
            g.merge(rbox(.046, .046, .22, .008, 'WHITEWASH', fc, (sx, sy, .11)))
        # Small beach wheels on rear legs (-X)
        g.merge(revolve([(.005, -.016), (.062, -.016), (.062, .016), (.005, .016)], 'IRON', hexc('#2c3036', .20), 10),
                T(-.74, sy * 1.14, .062) @ Rx(math.pi / 2))
    # Individual slatted bed planks
    for sx in np.linspace(-.22, .84, 9):
        g.merge(rbox(.085, .54, .022, .005, 'WHITEWASH', mulc(fc, .96), (sx, 0, .235)))
    # Hinged reclined backrest frame + slats + rear diagonal prop bar
    bm = T(-.28, 0, .24) @ Ry(math.radians(-28))
    for sy in (-.26, .26):
        g.merge(rbox(.68, .042, .042, .009, 'WHITEWASH', fc, (-.32, sy, 0)), bm)
    for sx_b in np.linspace(-.08, -.60, 5):
        g.merge(rbox(.078, .50, .020, .005, 'WHITEWASH', mulc(fc, .96), (sx_b, 0, .012)), bm)
    g.merge(rod([[-.70, -.22, .22], [-.56, -.22, .35]], .009, 'METAL', STEEL, 6))
    g.merge(rod([[-.70,  .22, .22], [-.56,  .22, .35]], .009, 'METAL', STEEL, 6))
    # Plump tufted mattress cushion (seat + backrest) + rolled cylindrical headrest pillow!
    g.merge(rbox(1.14, .54, .062, .024, 'FABRIC', cc, (.28, 0, .276), sub=(4, 2, 1)))
    g.merge(rbox(.64, .54, .060, .024, 'FABRIC', cc, (-.30, 0, .044), sub=(3, 2, 1)), bm)
    g.merge(revolve([(.002, -.24), (.058, -.24), (.064, -.18), (.064, .18), (.058, .24), (.002, .24)], 'FABRIC', mulc(cc, 1.04), 12),
            bm @ T(-.54, 0, .095) @ Rx(math.pi / 2))
    # Optional organically folded/draped colorful striped beach towel resting naturally on the lounger!
    if towel_hex:
        tc1 = hexc(towel_hex, .16); tc2 = hexc('#f6f2e8', .12)
        ut = np.linspace(-.44, .46, 11); vt = np.linspace(-.24, .24, 7)
        Ut, Vt = np.meshgrid(ut, vt, indexing='ij')
        Zt = .312 + .009 * np.sin(Ut * 9.0 + seed) * np.cos(Vt * 6.0)
        Pt = np.stack([Ut + .26, Vt, Zt], -1)
        Tt = np.empty(Ut.shape + (4,))
        stripe_m = ((np.floor((Ut + .44) / .14).astype(int)) % 2) == 0
        Tt[stripe_m] = tc1; Tt[~stripe_m] = tc2
        g.merge(grid(Pt, 'FABRIC', Tt, 'arc').facing(np.array([0, 0, 1.0])))
    return g


def beach_chiringuito(seed=0):
    """Piazza-grade open 360-degree breezy Canarian Playa de Corralejo driftwood beach bar pavilion:
    sun-bleached whitewashed driftwood planks, open serving counters on BOTH beach (+X) and stairs (-X) sides
    so it is NEVER a dark solid wall from any angle, warm glowing interior pendant & Edison bulbs, propped-up
    slatted beach shutters, pitched reed-thatch roof with exposed rafters, 3 leaning painted surfboards & bar stools!"""
    from . import props as PR
    rng = rng_(seed); g = Geo(); ls = []
    w, d, h = 1.62, 2.24, 2.32
    drift = jitter(rng, hexc('#e8dac0', .14), .04, .008)      # sun-bleached cream coastal driftwood!
    cedar = jitter(rng, hexc('#c49866', .18), .04, .008)      # warm sunlit honey-cedar posts & counters
    roof_c = hexc('#dfd0a2', .20)
    # Raised driftwood timber deck + 4 chamfered corner posts with diagonal knee braces
    g.merge(rbox(w + .26, d + .26, .14, .014, 'WOOD', cedar, (0, 0, .07)))
    for sx in (-w * .45, w * .45):
        for sy in (-d * .45, d * .45):
            g.merge(rbox(.12, .12, h, .010, 'WOOD', cedar, (sx, sy, h * .5 + .08)))
            g.merge(bar([[sx, sy, h - .42], [sx - math.copysign(.36, sx), sy, h + .04]], .065, .065, 'WOOD', cedar, .006))
    # Lower horizontal sun-bleached driftwood wainscoting (z = 0.14 .. 1.06 ONLY -> upper half completely OPEN & AIRY!)
    for kz, zz in enumerate(np.linspace(.20, 1.02, 6)):
        for sx in (-w * .46, w * .46):
            g.merge(rbox(.045, d - .08, .135, .006, 'WOOD', jitter(rng, drift, .05), (sx, 0, zz)))
        for sy in (-d * .46, d * .46):
            g.merge(rbox(w - .08, .045, .135, .006, 'WOOD', jitter(rng, drift, .05), (0, sy, zz)))
    # Wide varnished honey-cedar serving counters on BOTH beach (+X) AND promenade (-X) sides!
    for sx_c in (-1, 1):
        g.merge(rbox(.40, d + .10, .058, .010, 'WOOD', mulc(cedar, 1.08), (sx_c * (w * .48), 0, 1.09)))
        # Propped-up slatted driftwood sun-shutter awnings on both sides (gives iconic beach-bar silhouette!)
        sh_m = T(sx_c * (w * .46), 0, 2.08) @ Ry(math.radians(-sx_c * 68))
        g.merge(rbox(.048, d - .18, .88, .008, 'WOOD', drift, (0, 0, -.44)), sh_m)
        for sy_p in (-d * .38, d * .38):
            g.merge(rod([[sx_c * (w * .48), sy_p, 1.12], [sx_c * (w * .48 + .74), sy_p, 1.72]], .016, 'WOOD', cedar, 6))
    # Center island bar shelf with colorful tropical cocktails, rum/juice bottles, fruit basket & cooler!
    g.merge(rbox(.56, d - .50, .045, .008, 'WOOD', drift, (0, 0, 1.08)))
    g.merge(rbox(.28, .44, .26, .012, 'PAINTMETAL', BLUE, (-.34, -.52, 1.24)))
    for kb, (bx_, by_) in enumerate(((-.42, .12), (-.38, .38), (.36, -.28), (.40, .10), (.34, .44))):
        g.merge(PR.bottle(.27, seed=seed + 10 + kb), T(bx_, by_, 1.12))
    # Warm woven-rattan hanging pendant lamp & Edison bulbs glowing inside the airy open pavilion!
    g.merge(rod([[0, 0, h + .35], [0, 0, 1.96]], .008, 'ROPE', hexc('#c4aa7c', .20), 5))
    g.merge(revolve([(.02, .22), (.16, .14), (.24, .0), (.22, .0), (.14, .13)], 'WICKER', hexc('#d8b87c', .18), 16), T(0, 0, 1.76))
    g.merge(sphere(.065, 'LAMP', hexc('#ffe4a6', 1.45), 1, (1, 1, 1), (0, 0, 1.84)))
    ls.append(light((0, 0, 1.78), 115.0, (1.0, .86, .62), .34))
    ls.append(light((w * .85, 0, 1.80), 65.0, (1.0, .88, .68), .32))
    # Pitched overhanging Canarian rafter & ribbed golden reed-thatch roof!
    z_e, z_r = h + .04, h + .62
    for sgn in (-1, 1):
        xs_r = np.linspace(0.0, sgn * (w * .5 + .50), 5); ys_r = np.linspace(-d * .5 - .42, d * .5 + .42, 9)
        Xr, Yr = np.meshgrid(xs_r, ys_r, indexing='ij')
        Zr = z_r - (z_r - z_e) * (np.abs(Xr) / (w * .5 + .50)) + .020 * np.sin(Yr * 18.0)
        g.merge(grid(np.stack([Xr, Yr, Zr], -1), 'WICKER', roof_c, 'arc').facing(np.array([0, 0, 1.0])))
        g.merge(grid(np.stack([Xr, Yr, Zr - .045], -1), 'WOOD', drift, 'arc').facing(np.array([0, 0, -1.0])))
    g.merge(rbox(.12, d + .86, .10, .014, 'WOOD', cedar, (0, 0, z_r + .02)))
    # 3 Colorful sculpted surfboards leaning casually against the north side (+Y)!
    for sbi, (sb_x, sb_c, sb_str) in enumerate(((-.38, '#356898', '#f6f2e8'), (.02, '#e6b842', '#cc4a38'), (.42, '#4a8c76', '#f4eee2'))):
        u_s = np.linspace(0, 1, 11)
        bw_s = .23 * np.sin(np.pi * np.clip(u_s, .02, .98)) ** .62
        zs_s = u_s * 1.92
        sb_g = Geo()
        pts_sb = np.vstack([np.c_[bw_s, zs_s], np.c_[-bw_s[::-1], zs_s[::-1]]])
        sb_g.merge(extrude(pts_sb, .052, 'PAINTMETAL', hexc(sb_c, .10), .014))
        sb_g.merge(rbox(.065, .058, 1.65, .006, 'PAINTMETAL', hexc(sb_str, .08), (0, .026, .94)))
        g.merge(sb_g, T(sb_x, d * .55, .06) @ Rx(math.radians(-14)) @ Rz(float(rng.uniform(-.14, .14))))
    # Coastal driftwood bar stools on BOTH beach side (+X) and stairs side (-X)!
    for sx_s in (-w * .82, w * .82):
        for sy_s in (-.54, .54):
            sm = T(sx_s, sy_s, .04)
            g.merge(revolve([(.002, .72), (.17, .72), (.175, .75), (.16, .76), (.002, .76)], 'WOOD', drift, 14), sm)
            for kl in range(4):
                al = kl * math.pi / 2 + math.pi / 4
                g.merge(rod([[math.cos(al) * .11, math.sin(al) * .11, .72], [math.cos(al) * .18, math.sin(al) * .18, 0.0]], .018, 'WOOD', cedar, 6), sm)
            g.merge(torus(.15, .012, 'WOOD', cedar, .24, 14, 5), sm)
    return age(g, seed, .05, wl=.18, z0=0.0, z1=.30, dirt=.22, dark=.08), ls


def dune_picnic_blanket(seed=0):
    """Tasteful woven striped coastal beach blanket + wicker picnic basket + wine bottle & 2 glasses inside Daniele & Gioia's hero dune ring."""
    from . import props as PR
    rng = rng_(seed); g = Geo()
    # Soft undulating woven striped cotton blanket hugging the sand
    ub = np.linspace(-.85, .85, 13); vb = np.linspace(-.62, .62, 11)
    Ub, Vb = np.meshgrid(ub, vb, indexing='ij')
    Zb = .018 + .012 * np.sin(Ub * 4.5 + seed) * np.cos(Vb * 3.8)
    Pb = np.stack([Ub, Vb, Zb], -1)
    Tb = np.empty(Ub.shape + (4,))
    st = ((np.floor((Ub + .85) / .16).astype(int)) % 3)
    Tb[st == 0] = hexc('#f2ead8', .12)
    Tb[st == 1] = hexc('#2c64a8', .14)
    Tb[st == 2] = hexc('#d49a4c', .14)
    g.merge(grid(Pb, 'FABRIC', Tb, 'arc').facing(np.array([0, 0, 1.0])))
    # Woven wicker picnic basket with hinged twin lid & arched handle
    bk = T(-.36, .18, .02) @ Rz(.35)
    g.merge(rbox(.42, .30, .24, .022, 'WICKER', hexc('#b88e56', .24), (0, 0, .12)), bk)
    g.merge(rbox(.44, .32, .032, .008, 'WICKER', hexc('#a67c46', .24), (0, 0, .25)), bk)
    ha = np.c_[np.zeros(11), np.cos(np.linspace(0, math.pi, 11)) * .15, .24 + np.sin(np.linspace(0, math.pi, 11)) * .16]
    g.merge(rod(ha, .012, 'WICKER', hexc('#946c3a', .26), 6), bk)
    # Wine bottle & 2 wine glasses resting on the woven blanket
    g.merge(PR.bottle(.30, seed=seed + 5), T(.22, -.08, .024))
    g.merge(PR.wine_glass(.34), T(.06, -.16, .024))
    g.merge(PR.wine_glass(.32), T(.36, .04, .024))
    return g

