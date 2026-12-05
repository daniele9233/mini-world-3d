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

BLUE = hexc('#1f58bd', .03)          # sunlit marine cobalt of Av. Maritima (rails, trims)
BLUE_D = hexc('#194798', .04)        # deeper cobalt (frames, doors, lamp poles)
BLUE_RAMP = hexc('#2d6dc4', .04)     # sun-bleached painted blue concrete of the beach ramp
WHITE_P = hexc('#f4f2ec', .02)       # warm sunlit Canarian lime whitewash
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
            z = P[..., 2]; damp = smooth(.26, .0, z)[..., None]
            c = np.asarray(wp[:3])[None, None] * (1 - .14 * damp) * (1 - damp * np.array([.0, .015, .04]))
            return np.concatenate([np.clip(c, 0, 1), np.clip(.02 + .14 * damp[..., 0], 0, .25)[..., None]], -1)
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
    return g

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
        g.merge(rbox(.46, .026, .16, .006, 'PAINTMETAL', wh, (x[0] - .26, yc, .40)), Ry(.35))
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
