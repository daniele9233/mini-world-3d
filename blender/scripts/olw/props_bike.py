# -*- coding: utf-8 -*-
"""Vintage city bicycle (step-through frame, sprung leather saddle, mudguards, chain guard, front wicker basket, kickstand)."""
from .props_util import *

def _wheel(R, c_rim, c_tire, seed, nsp=32):
    g = Geo(); rng = rng_(seed)
    g.merge(torus(R - .006, .0175, 'FABRIC', c_tire, 0, 40, 8), Rx(math.pi / 2))
    rim = cat([(R - .026, -.009)], [(R - .010, -.012)], [(R - .006, -.008)], [(R - .006, .008)], [(R - .010, .012)], [(R - .026, .009)], [(R - .028, 0)]); P = revolve(rim, 'METAL', c_rim, 40, closed_v=True); g.merge(P, Rx(math.pi / 2))
    hub = revolve(cat([(.006, -.050)], [(.020, -.040)], [(.022, -.034)], [(.014, -.030)], [(.013, .030)], [(.022, .034)], [(.020, .040)], [(.006, .050)]), 'METAL', c_rim, 12); g.merge(hub, Rx(math.pi / 2))
    sp = Geo()
    for k in range(nsp):
        side = 1 if k % 2 else -1; a = TAU * k / nsp; a2 = a + side * .35 * (1 if (k // 2) % 2 else -1); p0 = np.array([math.cos(a2) * .020, side * .036, math.sin(a2) * .020]); p1 = np.array([math.cos(a) * (R - .028), side * .003, math.sin(a) * (R - .028)])
        sp.merge(along(np.array([p0, p1]), circle(.0011, 3), 'METAL', c_rim, up=(0, 1, 0), caps=False))
    return g.merge(sp)

def _tube(a, b, r, c, sides=10): return rod(np.array([a, b]), r, 'IRON', c, sides)

def bicycle(seed=0, lean=0.0, color=None, basket=True, steer=.15, stand=True):
    """City bike along X (front wheel +X), right side towards -Y, origin = ground between the wheels.
    lean > 0 tilts it towards +Y (to rest against a wall at +Y); otherwise it stands on its kickstand. Returns Geo."""
    rng = rng_(seed); g = Geo(); c = jitter(rng, col(color or ['#2f4a40', '#6b2a2a', '#d9d2bf', '#2b3a4e', '#c9b48a'][int(rng.integers(5))], .25), .05); cm = col('#b9b9b4', .2); tire = col('#2a2622', .2); leather = jitter(rng, col('#6b4228', .2), .06); R = .35
    wb = 1.10; xr, xf = -wb / 2, wb / 2; zh = R; g.merge(_wheel(R, cm, tire, seed), T(xr, 0, zh))
    BB = np.array([xr + .43, 0, .29]); ST = np.array([xr + .30, 0, .86]); HT0 = np.array([xf - .17, 0, .62]); HT1 = np.array([xf - .21, 0, .80])
    g.merge(rod(np.array([HT0 - [0, 0, .015], HT1 + [0, 0, .02]]), .019, 'IRON', c, 12)); g.merge(_tube(BB, ST, .0145, c)); g.merge(rod(catmull([HT1 - [0, 0, .03], (HT1 * .6 + BB * .4) + [0, 0, -.12], BB + [.06, 0, .05]], 4), .016, 'IRON', c, 10)); g.merge(rod(catmull([HT0 + [0, 0, .02], (HT0 * .55 + BB * .45) + [0, 0, -.06], BB + [.03, 0, .02]], 4), .015, 'IRON', c, 10))
    for s in (-1, 1): g.merge(_tube(BB + [0, s * .02, 0], [xr, s * .052, zh], .0085, c, 8)); g.merge(_tube(ST - [0, 0, .05] + [0, s * .016, 0], [xr, s * .054, zh + .005], .0075, c, 8))
    g.merge(revolve(cat([(.040, -.018)], [(.044, -.010)], [(.044, .010)], [(.040, .018)]), 'METAL', cm, 16), T(*BB) @ Rx(math.pi / 2))
    f = Geo(); fk = [HT0 - [0, 0, .02], HT0 + [.015, 0, -.20], [xf - .005, 0, zh + .03], [xf, 0, zh]]
    for s in (-1, 1): f.merge(rod(catmull(np.array(fk) + [0, s * .045, 0], 3), np.linspace(.012, .007, 10), 'IRON', c, 8))
    f.merge(revolve(cat([(.026, -.018)], [(.030, -.012)], [(.030, .012)], [(.026, .018)]), 'IRON', c, 14), T(*(HT0 - [0, 0, .01])) @ Rx(math.pi / 2) @ Rx(math.pi / 2)); f.merge(_wheel(R, cm, tire, seed + 1), T(xf, 0, zh))
    hb = HT1 + [-.03, 0, .16]; f.merge(rod(np.array([HT1 + [0, 0, .02], hb]), .011, 'METAL', cm, 8)); bar_ = catmull([hb + [.02, -.28, .02], hb + [-.07, -.24, .02], hb + [-.01, -.10, .0], hb + [.0, .0, -.005], hb + [-.01, .10, .0], hb + [-.07, .24, .02], hb + [.02, .28, .02]], 3); f.merge(rod(bar_, .0105, 'METAL', cm, 8, up=(0, 0, 1)))
    for s in (-1, 1): f.merge(rod(np.array([hb + [-.05, s * .21, .02], hb + [.02, s * .30, .024]]) if False else np.array([hb + [-.06, s * .225, .02], hb + [.01, s * .285, .02]]), .0165, 'FABRIC', leather, 10, tip=.006)); f.merge(rod(np.array([hb + [-.04, s * .20, .015], hb + [.07, s * .22, -.03]]), .004, 'METAL', cm, 5))
    f.merge(revolve(cat([(.0005, 0)], [(.026, 0)], bez((.026, .004), (.024, .016), (.012, .022), (.0005, .024), 3)), 'METAL', cm, 14), T(*(hb + [-.03, -.17, .025])))
    lamp = revolve(cat([(.0005, -.03)], [(.030, -.025)], [(.034, .0)], [(.034, .02)], [(.030, .024)]), 'METAL', cm, 14); lamp.merge(disc(.030, 'GLASS', col('#f4ecd6', .2), 14, .024)); f.merge(lamp, T(*(HT0 + [.06, 0, .06])) @ Ry(math.pi / 2))
    if basket:
        bk = Geo(); bw, bd, bh = .34, .26, .20
        def surf(u, v): a = u * TAU; ca, sa = np.cos(a), np.sin(a); k = .9 + .1 * v; P = np.c_[ca * bw / 2 * k, sa * bd / 2 * k, v * bh]; P[:, :2] = np.sign(P[:, :2]) * np.abs(P[:, :2]) ** 1 ; N = unit(np.c_[ca / bw, sa / bd, np.full(len(u), -.4)]); return P, N
        from .props_table import weave as _wv
        bk.merge(_wv(surf, 26, 7, .004, 'WICKER', jitter(rng, col('#a87c4a', .2), .06), rng, back=True)); bk.merge(rope(np.c_[np.cos(np.linspace(0, TAU, 33)) * bw / 2, np.sin(np.linspace(0, TAU, 33)) * bd / 2, np.full(33, bh + .004)], .008, 'WICKER', jitter(rng, col('#8f6a3e', .2), .05), 3, .03, .25, 6, caps=False))
        bk.merge(revolve([(.0005, .004), (1.0, .004)], 'WICKER', col('#7d5a36', .2), 20), S(bw / 2, bd / 2, 1)); f.merge(bk, T(*(HT1 + [.21, 0, -.05]))); f.merge(rod(np.array([HT0 + [.01, 0, -.05], HT1 + [.15, 0, -.06]]), .006, 'METAL', cm, 6))
    mg = lambda cx: np.array([[cx + math.cos(a) * (R + .045), 0, zh + math.sin(a) * (R + .045)] for a in np.linspace(math.radians(-20), math.radians(160), 16)])
    for cx, part in ((xf, f), (xr, g)):
        P = mg(cx) if cx > 0 else np.array([[cx + math.cos(a) * (R + .045), 0, zh + math.sin(a) * (R + .045)] for a in np.linspace(math.radians(20), math.radians(200), 16)])
        part.merge(along(P, np.array([(-.030, 0), (-.022, .010), (.022, .010), (.030, 0), (.022, .004), (-.022, .004)]), 'IRON', c, up=(0, 0, 1) if False else (0, 1, 0)) if False else along(P, np.array([(0, -.030), (.010, -.022), (.010, .022), (0, .030), (.004, .022), (.004, -.022)]), 'IRON', c, up=(0, 1, 0)))
    st = np.r_[[[-.012, 0]], [[.0, -.022]], [[.0, .022]], [[-.012, 0]]]; ax = steer
    g.merge(f, T(*HT0) @ Rz(ax) @ T(*-HT0))
    sad = Geo(); sp = ST + [-.01, 0, .10]; g.merge(rod(np.array([ST - [0, 0, .02], sp - [0, 0, .015]]), .011, 'METAL', cm, 8)); shape = np.array([(-.13, -.095), (-.11, -.105), (.0, -.075), (.10, -.035), (.13, 0), (.10, .035), (.0, .075), (-.11, .105), (-.13, .095), (-.135, 0)])
    sh = fillet(shape, .02, 2, closed=True); top = np.c_[sh, .060 + .010 * np.cos(sh[:, 0] * 12)]; bot = np.c_[sh * .96, np.full(len(sh), .030)]; Pz = np.stack([bot, top], 1); sad.merge(grid(Pz, 'FABRIC', leather, 'arc', closed_u=True)); sad.merge(ring_cap(Geo(), top, 'FABRIC', mulc(leather, 1.05), dome=.008))
    for s in (-1, 1): sad.merge(along(np.c_[np.full(14, -.10), s * .045 + .012 * np.cos(np.linspace(0, 6 * math.pi, 14)), .006 + .022 * np.linspace(0, 1, 14)] + np.c_[.012 * np.sin(np.linspace(0, 6 * math.pi, 14)), np.zeros((14, 2))], circle(.0025, 4), 'METAL', cm, up=(0, 1, 0)))
    sad.merge(rod(np.array([[-.10, -.05, .006], [.10, 0, .02], [-.10, .05, .006]]), .004, 'METAL', cm, 5)); g.merge(sad, T(*sp) @ Ry(.05))
    cr = revolve(cat([(.0005, -.004)], [(.100, -.004)], [(.102, .0)], [(.100, .004)], [(.0005, .004)]), 'METAL', cm, 32); g.merge(cr, T(*(BB + [0, -.05, 0])) @ Rx(math.pi / 2))
    gd = np.c_[np.r_[np.linspace(BB[0] + .10, xr - .02, 6), np.linspace(xr - .02, BB[0] + .10, 6)], np.full(12, -.062), np.r_[np.linspace(BB[2] + .11, zh + .05, 6), np.linspace(zh - .04, BB[2] - .10, 6)]]; g.merge(along(fillet(gd[:, [0, 2]], .03, 2, closed=True) @ np.array([[1, 0, 0], [0, 0, 1]]) + [0, -.062, 0], rect_section(.004, .006), 'IRON', c, up=(0, 1, 0), closed=True))
    gp = fillet(gd[:, [0, 2]], .03, 2, closed=True); g.add(np.c_[gp[:, 0], np.full(len(gp), -.064), gp[:, 1]], earclip(gp)[:, ::-1], 'IRON', c); g.add(np.c_[gp[:, 0], np.full(len(gp), -.060), gp[:, 1]], earclip(gp), 'IRON', mulc(c, .7))
    for s in (-1, 1):
        a = .9 if s < 0 else .9 + math.pi; pc = BB + [math.cos(a) * .17, s * .075, math.sin(a) * .17]; g.merge(bar(np.array([BB + [0, s * .055, 0], pc]), .018, .010, 'METAL', cm, .003, up=(0, 1, 0)))
        g.merge(rbox(.10, .045, .022, .006, 'FABRIC', col('#1c1a19', .3), tuple(pc + [0, s * .040, 0])))
    rk = Geo(); rk.merge(rod(np.array([[xr - .16, -.06, zh + .40], [xr + .20, -.06, zh + .40]]), .0055, 'METAL', cm, 6)); rk.merge(rod(np.array([[xr - .16, .06, zh + .40], [xr + .20, .06, zh + .40]]), .0055, 'METAL', cm, 6)); rk.merge(rod(np.array([[xr - .16, -.06, zh + .40], [xr - .16, .06, zh + .40]]), .0055, 'METAL', cm, 6))
    for s in (-1, 1): rk.merge(rod(np.array([[xr - .10, s * .06, zh + .40], [xr, s * .058, zh]]), .005, 'METAL', cm, 6)); rk.merge(rod(np.array([[xr + .20, s * .06, zh + .40], ST + [-.02, s * .02, -.08]]), .005, 'METAL', cm, 6))
    g.merge(rk); g.merge(revolve(cat([(.0005, -.006)], [(.030, -.006)], [(.032, .0)], [(.0005, .002)]), 'FABRIC', col('#9c1f1f', .3), 10), T(xr - .40, 0, zh + .27) @ Ry(-math.pi / 2))
    if stand and lean <= 0: ks = np.array([BB + [-.06, .04, -.02], [xr + .25, .16, .006]]); g.merge(rod(ks, .0065, 'METAL', cm, 6)); g.merge(rbox(.03, .02, .008, .003, 'METAL', cm, tuple(ks[1] + [0, 0, -.002])))
    g = age(g, seed, .06, wl=.2, z0=0, z1=.35, dirt=.4, dark=.1, wear=.2, wear_c=col('#8a8070'), base=.1)
    tilt = lean if lean > 0 else (.10 if stand else 0.0); return Geo().merge(g, Rx(-tilt))
