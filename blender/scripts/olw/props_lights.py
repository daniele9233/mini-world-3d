# -*- coding: utf-8 -*-
"""Street lighting: lantern, lamp post, wall lantern, string lights, pendant."""
from .props_util import *

IRON = col('iron', .15); BRASS_ = col('#9c7b42', .3)
def _iron(rng): return jitter(rng, mixc(IRON, col('#2d3230', .15), float(rng.uniform(0, .6))), .10, .006)
def _age_iron(g, seed, z0=0.0, z1=.5, dirt=.5): return age(g, seed, .10, wl=.22, z0=z0, z1=z1, dirt=dirt, dark=.10, wear=.30, wear_c=col('#5a5048'), crev=.35, base=.25, stain=col('#4b3a2b'), hue=.01)

def bulb(z=0.0, r=.030, h=.105, power=.8, tint='warm', seg=10):
    """Warm lamp drop with brass socket, base at z."""
    g = revolve(cat([(.004, z - .005)], [(.014, z - .003)], [(.013, z + .020)], [(.010, z + .030)], [(.004, z + .031)]), 'BRASS', BRASS_, 8)
    return g.merge(revolve(bez((.009, z + .028), (r * 1.35, z + .045), (r * 1.15, z + h * .80), (.0015, z + .028 + h), 6), 'LAMP', col(tint, power), seg))

def lantern(seed=0, sides=4, w=.27, wb=.175, h=.30, power=.85, crown=True, muntin=True):
    """Tapered street lantern; origin = centre of the glass body bottom; hangs from (0,0,top). Returns (geo, top z, light)."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); a, b = w / 2, wb / 2; sec = polygon(sides, 1.0, .05); R = 1 / math.cos(math.pi / sides)
    g.merge(polylathe([(.012, -.046), (.030, -.044), (.036, -.036), (b * .62, -.026), (b + .006, -.015), (b + .012, -.012), (b + .013, .002), (b + .004, .009), (b - .012, .009), (.02, .006)], sec, 'IRON', c, cap0=True, cap1=True))
    g.merge(revolve(cat([(.001, -.104)], bez((.001, -.104), (.014, -.102), (.016, -.082), (.007, -.076), 3), arc((.010, -.068), (.010, -.056), .008, 2), [(.008, -.050)], [(.016, -.044)]), 'IRON', c, 10))
    top = cat([(a - .014, h - .004)], [(a - .006, h - .010)], [(a + .004, h - .010)], [(a + .007, h - .002)], [(a + .007, h + .006)], [(a + .026, h + .012)], [(a + .029, h + .020)], [(a + .024, h + .026)], bez((a + .018, h + .027), (a * .62, h + .050), (a * .46, h + .070), (.046, h + .126), 5), [(.046, h + .132)])
    g.merge(polylathe(top, sec, 'IRON', c, cap0=True)); ch = cat([(.036, h + .132)], [(.036, h + .166)], [(.056, h + .172)], [(.058, h + .180)], bez((.054, h + .182), (.044, h + .200), (.016, h + .205), (.012, h + .222), 3), arc((.016, h + .227), (.008, h + .252), .010, 3), [(.003, h + .256)]); g.merge(revolve(ch, 'IRON', c, 12))
    pr = np.array([math.cos(x) for x in np.linspace(0, TAU, 9)[:-1]]); ring = h + .270
    g.merge(along(np.c_[np.cos(np.linspace(0, TAU, 12, endpoint=False)) * .019, np.zeros(12), ring + np.sin(np.linspace(0, TAU, 12, endpoint=False)) * .019], circle(.0045, 4), 'IRON', c, up=(0, 1, 0), closed=True))
    cor = circle(1.0, sides, -math.pi / 2 - math.pi / sides); ins = .003
    for k in range(sides):
        d = cor[k]; p0 = np.r_[d * (b + .002) * R, .004]; p1 = np.r_[d * (a + .000) * R, h]; g.merge(bar([p0, (p0 + p1) / 2, p1], .013, .013, 'IRON', c, .003, up=(d[0], d[1], 0)))
        e0, e1 = cor[k], cor[(k + 1) % sides]; m = (e0 + e1) / 2; m = m / np.linalg.norm(m); tg = (e1 - e0) / np.linalg.norm(e1 - e0); q = lambda s, ap, z: np.r_[m * ap + tg * s * ap * math.tan(math.pi / sides), z]
        V = [q(-1, b - ins, .006), q(1, b - ins, .006), q(1, a - ins, h), q(-1, a - ins, h)]; g.add(V, [[0, 1, 2, 3]], 'GLASS', (1.0, .955, .87, power * .8), np.array([[[0, 0], [wb, 0], [w, h], [0, h]]]))
        if muntin:
            zt = h * .60; ap = b + (a - b) * .60; g.merge(bar([q(-.96, ap + .001, zt), q(.96, ap + .001, zt)], .007, .009, 'IRON', c, .0018, up=(0, 0, 1)))
        if crown:
            nl = 5; u = np.linspace(0, 1, nl * 4 + 1); x = u * 2 - 1; lh = np.array([.60, .78, 1.15, .78, .60])[np.minimum((u * nl).astype(int), nl - 1)]; hh = .012 + .026 * np.abs(np.sin(np.pi * u * nl)) ** .55 * lh; L = (a + .020) * math.tan(math.pi / sides) * .90; n = len(x)
            f = np.array([[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]); cr = Geo(); ang = math.atan2(m[1], m[0]) + math.pi / 2
            for yy, ff in ((-.0016, f), (.0016, f[:, ::-1])): cr.add(np.r_[np.c_[x * L, np.full(n, yy), np.zeros(n)], np.c_[x * L, np.full(n, yy), hh]], ff, 'IRON', mulc(c, 1.1))
            g.merge(cr, Rz(ang) @ T(0, -(a + .021), h + .020) @ Rx(math.radians(14))); dd = cor[k]
            fin = revolve(cat([(.008, .002)], arc((.0085, .005), (.006, .020), .004, 2), [(.0045, .024)], [(.0085, .036)], [(.0005, .056)]), 'IRON', c, 6); g.merge(fin, T(dd[0] * (a + .014) * R, dd[1] * (a + .014) * R, h + .018))
    g.merge(bulb(.010, .030, .105, power)); return g, ring + .019, light((0, 0, .10), 9 * power, (1, .74, .42), .04)

# ------------------------------------------------------------------ wrought iron
def flat_scroll(pts2, w=.016, t=.008, mat='IRON', tint=IRON, plane='yz', taper=True, o=(0, 0, 0), ch=False):
    """Flat bar along a 2D curve lying in the plane 'yz' (y outwards as -first) or 'xz'. w = width across the plane."""
    p = np.asarray(pts2, float); P = in_plane(p, o, (0, -1, 0), (0, 0, 1)) if plane == 'yz' else in_plane(p, o, (1, 0, 0), (0, 0, 1)); up = (1, 0, 0) if plane == 'yz' else (0, 1, 0)
    s = np.ones((len(P), 2))
    if taper: e = np.linspace(0, 1, len(P)); s[:, 1] = np.interp(e, [0, .06, .75, 1], [.85, 1, 1, .62]); s[:, 0] = np.interp(e, [0, .7, 1], [1, 1, .8])
    return along(P, rect_section(w, t, min(w, t) * .22 if ch else 0), mat, tint, up=up, scale=s, tip=t * .3 if ch else 0.0)

def volute(c, r, a0, turns, n=16, ccw=True, r1=.15, pw=.9):
    """2D spiral from the rim (angle a0) to the eye."""
    t = np.linspace(0, 1, n); rr = r * (1 - (1 - r1) * t ** pw); a = a0 + (1 if ccw else -1) * turns * TAU * t; return np.asarray(c, float) + np.c_[np.cos(a) * rr, np.sin(a) * rr]

def collar(p, d, s=.024, l=.018, tint=IRON):
    """Forged band around crossing bars at p, axis d."""
    f = look_frame(p, d); return Geo().merge(box(s, l, s, 'IRON', tint, .0035), f)

def _on(path, f):
    """Point and tangent of a 2D polyline at fraction f."""
    p = np.asarray(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; i = int(np.clip(np.searchsorted(d, d[-1] * f), 1, len(p) - 1)); return p[i], unit(p[i] - p[i - 1])

def lamp_post(seed=0, arms=2, height=3.6, sides=4, power=.85):
    """Cast iron street lamp with 1 or 2 hanging lanterns (arms=0: lantern on top). Returns (geo, lights)."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); oc = polygon(8, 1.0); L = []; st = jitter(rng, col('#a59a88', .4), .06, .01)
    g.merge(polylathe(fillet([(.285, 0), (.285, .085), (.262, .098), (.12, .100)], [0, .014, .012, 0], 2), polygon(8, 1.0, .05), 'STONEFINE', st)); z = .098
    g.merge(polylathe(cat([(.215, z)], [(.215, z + .046)], [(.207, z + .054)], [(.186, z + .056)], [(.186, z + .096)], [(.180, z + .102)], ogee((.176, z + .104), (.136, z + .150), 3, 0), [(.130, z + .156)], [(.130, z + .166)], [(.114, z + .172)], [(.104, z + .540)], [(.112, z + .548)], [(.112, z + .556)], ogee((.112, z + .558), (.142, z + .592), 2, 0), [(.148, z + .596)], [(.148, z + .612)], [(.140, z + .620)], ogee((.134, z + .622), (.088, z + .664), 3, 0), [(.07, z + .668)]), oc, 'IRON', c))
    pan = np.array([(-.028, .0), (.028, 0), (.028, .225)] + [(.028 * math.cos(t), .225 + .028 * math.sin(t)) for t in np.linspace(.6, math.pi - .6, 3)] + [(-.028, .225)]); pl = extrude(pan, .010, 'IRON', mulc(c, 1.08)); pl = cull(pl, lambda c_, n: n[:, 1] > .5); inn = cull(extrude(pan * [.62, .80] + [0, .026], .012, 'IRON', mulc(c, .80)), lambda c_, n: n[:, 1] > .5)
    for k in range(8): m = Rz(TAU * k / 8) @ T(0, -.108, z + .215) @ Rx(-.026); g.merge(pl, m); g.merge(inn, m @ T(0, -.002, 0))
    zc = z + .664; vase = cat([(.080, zc)], arc((.084, zc + .004), (.082, zc + .034), .014, 4), [(.068, zc + .038)], bez((.066, zc + .046), (.104, zc + .060), (.104, zc + .120), (.076, zc + .170), 5), bez((.076, zc + .170), (.060, zc + .200), (.052, zc + .215), (.050, zc + .250), 3), arc((.058, zc + .254), (.058, zc + .276), .011, 3), [(.049, zc + .280)]); g.merge(revolve(vase, 'IRON', c, 22))
    vz = np.linspace(zc + .050, zc + .225, 8); vr = np.interp(vz, vase[:, 1], vase[:, 0]) + .002; dr = np.gradient(vr, vz); cv = np.c_[np.zeros(8), vr, vz]; nn = unit(np.c_[np.zeros(8), np.ones(8), -dr]); cv[-1] += nn[-1] * .012; g.merge(around(carved_leaf(cv, nn, .036, 'IRON', c, lobes=2, depth=.008, curl=.018, nu=7, back=.6), 8, TAU / 16))
    z0 = zc + .280; z1 = 2.42; zz = np.r_[z0, z0 + .02, z0 + .05, np.linspace(z0 + .05, z1 - .05, 4)[1:], z1 - .02, z1]; F = 8; r_ = np.interp(zz, [z0, z1], [.0490, .0385])
    g.merge(revolve(np.c_[r_, zz], 'IRON', c, F * 4, disp=lambda A, Rr, Z: (Rr - .0070 * np.abs(np.sin(A * F / 2)) ** .0 * (1 - np.abs(np.sin(A * F / 2))) * smooth(z0 + .01, z0 + .05, Z) * smooth(z1 - .01, z1 - .05, Z), Z)))
    g.merge(revolve(cat([(.044, z0 + .604)], arc((.048, z0 + .606), (.048, z0 + .630), .009, 3), [(.0525, z0 + .636)], [(.0525, z0 + .684)], arc((.048, z0 + .690), (.047, z0 + .714), .009, 3), [(.043, z0 + .716)]), 'IRON', c, 18))
    cap = cat([(.040, z1 - .004)], arc((.046, z1), (.046, z1 + .020), .010, 3), [(.040, z1 + .023)], bez((.040, z1 + .036), (.046, z1 + .060), (.066, z1 + .066), (.074, z1 + .084), 3), [(.076, z1 + .096)], [(.066, z1 + .104)], bez((.040, z1 + .110), (.052, z1 + .140), (.044, z1 + .180), (.027, z1 + .215), 4), arc((.033, z1 + .219), (.033, z1 + .233), .007, 2), [(.026, z1 + .236)]); g.merge(revolve(cap, 'IRON', c, 18)); zt = z1 + .236
    if arms == 0:
        g.merge(revolve([(.026, zt), (.024, 2.80)], 'IRON', c, 12)); la, top, li = lantern(seed + 5, sides, .34, .22, .38, power); g.merge(la, T(0, 0, 2.895)); g.merge(revolve(cat([(.024, 2.79)], bez((.024, 2.79), (.05, 2.80), (.07, 2.82), (.075, 2.85), 4), [(.06, 2.86)], [(.02, 2.864)]), 'IRON', c, 16)); li = dict(li); li['pos'] = (0, 0, 2.895 + li['pos'][2]); return _age_iron(g, seed), [li]
    zh = height - .52; g.merge(revolve([(.026, zt), (.0225, zh + .18)], 'IRON', c, 12)); hub = cat([(.023, zh - .050)], [(.034, zh - .046)], bez((.034, zh - .032), (.050, zh - .022), (.050, zh + .022), (.034, zh + .032), 5), [(.034, zh + .040)], [(.022, zh + .048)]); g.merge(revolve(hub, 'IRON', c, 16))
    fi = cat([(.0225, zh + .17)], arc((.032, zh + .176), (.032, zh + .196), .010, 3), [(.020, zh + .204)], bez((.018, zh + .214), (.046, zh + .236), (.050, zh + .272), (.026, zh + .320), 5), arc((.026, zh + .322), (.026, zh + .334), .006, 2), bez((.018, zh + .336), (.030, zh + .360), (.018, zh + .410), (.0015, zh + .455), 4)); g.merge(revolve(fi, 'IRON', c, 16, disp=lambda A, Rr, Z: (Rr * (1 + .05 * np.cos(A * 8) * ((Z > zh + .22) & (Z < zh + .315))), Z)))
    for j, sg in enumerate([-1, 1] if arms == 2 else [-1]):
        A = Geo(); X = .475; main = np.r_[bez((.03, zh - .01), (.16, zh - .13), (.22, zh + .20), (.40, zh + .145), 12), volute((.44, zh + .085), .072, 2.15, .92, 13, False, .20)[1:]]; A.merge(flat_scroll(main, .018, .011, tint=c, plane='xz', ch=True))
        q, tg = _on(main, .34); nr = np.array([tg[1], -tg[0]]); ec = q + nr * (.0105 + .040); ea = math.atan2(-nr[1], -nr[0])
        low = np.r_[volute((.080, zh - .255), .046, -2.6, -1.05, 15, True, .22)[::-1], bez((.080 + .046 * math.cos(-2.6), zh - .255 + .046 * math.sin(-2.6)), (.055, zh - .335), (ec[0] - .02, zh - .24), (ec[0] + .038, ec[1] - .030), 7)[1:], volute(ec, .040, -.45, 1.35, 13, True, .22)[1:]]; A.merge(flat_scroll(low, .014, .008, tint=c, plane='xz', taper=False))
        A.merge(collar((q[0], 0, q[1]) - np.r_[nr[0], 0, nr[1]] * -.008, (tg[0], 0, tg[1]), .030, .016, c)); A.merge(collar((.032, 0, zh - .262), (0, 0, 1), .026, .020, c))
        q2, t2 = _on(main, .20); n2 = np.array([-t2[1], t2[0]]); c2 = q2 + n2 * (.0095 + .032); A.merge(flat_scroll(np.r_[volute(c2, .032, math.atan2(-n2[1], -n2[0]), -1.3, 14, True, .22)[::-1], [q2 + n2 * .0095 + t2 * .03], [q2 + n2 * .009 + t2 * .075]], .012, .006, tint=c, plane='xz', taper=False))
        A.merge(rod(np.array([[X, 0, zh + .018], [X, 0, zh - .005]]), .005, 'IRON', c, 6)); th = np.linspace(0, TAU, 10, endpoint=False); A.merge(along(np.c_[X + np.cos(th) * .014, np.zeros(10), zh - .018 + np.sin(th) * .018], circle(.0042, 4), 'IRON', c, up=(0, 1, 0), closed=True))
        la, top, li = lantern(seed + 11 + j, sides, power=power); zl = zh - .030 - top; A.merge(la, T(X, 0, zl) @ Rz(float(rng.uniform(-.12, .12))) @ Ry(float(rng.uniform(-.012, .012)))); g.merge(A, Rz(0 if sg > 0 else math.pi)); li = dict(li); li['pos'] = (sg * X, 0.0, zl + li['pos'][2]); L.append(li)
    return _age_iron(g, seed), L

def wall_lantern(seed=0, arm=.55, style='hang', sides=4, scale=1.0, power=.85):
    """Scrolled wrought-iron bracket + lantern (style 'hang' or 'stand'). Wall plane y=0, origin = arm fixing. Returns (geo, lights)."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); s = scale; a = arm
    pl = np.array([(0, -.300), (.020, -.275), (.030, -.250), (.022, -.225), (.030, -.200), (.032, -.02), (.030, .060), (.022, .085), (.034, .110), (.026, .138), (0, .170)]); poly = np.r_[pl, (pl[1:-1] * [-1, 1])[::-1]]; g.merge(cull(extrude(poly, .010, 'IRON', c, .003), lambda c_, n: n[:, 1] > .7), T(0, -.005, 0))
    for zb in (-.248, .030, .118): g.merge(revolve(cat([(.011, 0)], arc((.011, .001), (.004, .007), .002, 2), [(.0005, .008)]), 'IRON', mulc(c, 1.2), 8), T(0, -.010, zb) @ Rx(math.pi / 2))
    rise = .06 * a / .55
    if style == 'stand': main = np.r_[bez((0.0, -.02), (a * .40, -.06), (a * .62, -.02), (a * .92, rise * .2), 10)]; zend = rise * .2
    else: main = np.r_[bez((0.0, 0.0), (a * .35, .0), (a * .60, rise * .6), (a * .86, rise), 10), volute((a * .90, rise + .050), .052, -1.95, 1.05, 13, True, .22)[1:]]
    g.merge(flat_scroll(main, .017, .012, tint=c, ch=True))
    k = a / .55; yc = float(np.interp(.262 * k, main[:14, 0], main[:14, 1])) - .011 - .048 * k; low = np.r_[volute((.070 * k, -.185), .052 * k, -2.5, -1.15, 15, True, .2)[::-1], bez((.0283 * k, -.2161), (.06 * k, -.262), (.24 * k, -.215), (.262 * k + .036 * k, yc - .032 * k), 8)[1:], volute((.262 * k, yc), .048 * k, -.72, 1.25, 14, True, .22)[1:]]; g.merge(flat_scroll(low, .014, .008, tint=c, taper=False))
    up = np.r_[volute((.105 * k, .060), .040 * k, -1.57, -1.2, 16, True, .22)[::-1], bez((.105 * k, .020), (.16 * k, .018), (.20 * k, .030), (.245 * k, .065), 5)[1:], volute((.262 * k, .098), .036 * k, -2.05, 1.05, 14, True, .25)[1:]]; g.merge(flat_scroll(up, .012, .006, tint=c, taper=False))
    yv = np.interp(.300 * k, main[:14, 0], main[:14, 1]); g.merge(collar((0, -.300 * k, yv - .006), (0, -1, .1), .030, .020, c)); yv = np.interp(.105 * k, main[:14, 0], main[:14, 1]); g.merge(collar((0, -.105 * k, yv + .008), (0, -1, 0), .030, .020, c)); g.merge(collar((0, -.012, -.205), (0, 0, 1), .027, .022, c))
    lf = np.linspace(0, 1, 7)[:, None] * np.array([[0, -.11 * k, .07 * k]]) + np.array([[0, -.315 * k, -.066]]); lf[:, 2] -= .030 * np.sin(np.linspace(0, math.pi * .9, 7)); g.merge(carved_leaf(lf, np.tile([0, .4, -1.0], (7, 1)), .018, 'IRON', c, lobes=2, depth=.004, curl=.012, nu=8, back=0))
    la, top, li = lantern(seed + 3, sides, .27 * s, .175 * s, .30 * s, power); li = dict(li)
    if style == 'stand':
        zt = zend; cup = cat([(.004, zt - .050)], bez((.004, zt - .050), (.02, zt - .046), (.016, zt - .020), (.030, zt - .010), 4), [(.052, zt + .004)], [(.052, zt + .010)], [(.015, zt + .012)]); y = -a * .92; g.merge(revolve(cup, 'IRON', c, 16), T(0, y, 0)); zl = zt + .058; g.merge(la, T(0, y, zl))
    else:
        y = -a * .905; zr = rise - .004; hook = np.array([[0, y, zr], [0, y, zr - .030]]); g.merge(rod(hook, .0045, 'IRON', c, 8))
        for q, axis in ((0, 'y'), (1, 'x'), (2, 'y')):
            t_ = np.linspace(0, TAU, 10, endpoint=False); cc = np.c_[np.cos(t_) * .011, np.zeros(10), np.sin(t_) * .017] if axis == 'y' else np.c_[np.zeros(10), np.cos(t_) * .011, np.sin(t_) * .017]; g.merge(along(cc + [0, y, zr - .040 - q * .026], circle(.0036, 4), 'IRON', c, up=(0, 1, 0) if axis == 'y' else (1, 0, 0), closed=True))
        zl = zr - .100 - top; g.merge(la, T(0, y, zl) @ Rz(float(rng.uniform(-.1, .1))))
    li['pos'] = (0.0, y, zl + li['pos'][2]); return _age_iron(g, seed, -.5, -.2, .2), [li]

# ------------------------------------------------------------------ strings and pendants
def sag_curve(p0, p1, sag, n=24):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); t = np.linspace(0, 1, n + 1)[:, None]; p = p0 + (p1 - p0) * t; p[:, 2] -= (4 * sag * t * (1 - t))[:, 0]; return p

def string_bulb(power=.75, tint='warm', r=.026, seg=10):
    """Festoon bulb hanging from the origin (cap + drop)."""
    g = revolve(cat([(.0105, -.046)], [(.0135, -.044)], [(.0135, -.014)], [(.010, -.006)], [(.004, .002)]), 'IRON', col('#1d1b1a', .2), 8)
    b = np.r_[[(.001, -.046 - r * 2.75)], bez((.001, -.046 - r * 2.75), (r * .75, -.046 - r * 2.75), (r * 1.25, -.046 - r * 1.35), (.0105, -.044), 6)[1:]]; return g.merge(revolve(b, 'LAMP', col(tint, power), seg))

def string_lights(p0, p1, sag=.5, n=12, seed=0, power=.75, r=.026, cable=.0065):
    """Cable with n hanging bulbs between two points. Returns (geo, lights) (one light every ~3 bulbs)."""
    rng = rng_(seed); p = sag_curve(p0, p1, sag, max(16, n * 2)); g = along(p, circle(cable, 5), 'IRON', col('#201d1b', .2), up=(0, 0, 1)); L = []; bl = {}
    for k in range(n):
        u = (k + .5) / n; q = np.array([np.interp(u, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)]); tn = ['warm', '#ffc982', '#ffd89c'][int(rng.integers(3))]; pw = float(np.round(power * rng.uniform(.85, 1.0), 1)); key = (tn, pw)
        if key not in bl: bl[key] = string_bulb(pw, tn, r)
        g.merge(bl[key], T(q[0], q[1], q[2] - .004) @ Rx(float(rng.uniform(-.10, .10))) @ Ry(float(rng.uniform(-.10, .10))) @ Rz(float(rng.uniform(0, 6))))
        if k % 3 == 1: L.append(light((q[0], q[1], q[2] - .09), 3.0 * power, (1, .74, .42), .05))
    return g, L

def hanging_lamp(seed=0, drop=.55, r=.15, kind='opal', power=.8):
    """Pendant lamp: origin = hook on the beam (z=0), hangs down to -drop. kind 'opal' (glass dome) or 'enamel'. Returns (geo, lights)."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); zb = -drop; H = r * .95
    g.merge(revolve(cat([(.030, -.016)], [(.032, -.010)], arc((.032, -.009), (.012, -.001), .004, 3), [(.004, 0)]), 'IRON', c, 14)); g.merge(rod(np.c_[np.zeros((3, 2)), np.linspace(-.012, zb + H + .07, 3)], .0042, 'IRON', col('#2a2522', .2), 6))
    cap = cat([(r * .34, zb + H * .965)], [(r * .36, zb + H * .98)], bez((r * .35, zb + H), (r * .30, zb + H + .030), (.020, zb + H + .026), (.017, zb + H + .050), 4), [(.020, zb + H + .054)], [(.020, zb + H + .066)], [(.006, zb + H + .076)]); g.merge(revolve(cap, 'BRASS', col('#8f7140', .35), 18))
    outp = cat([(r * 1.0, zb)], [(r * 1.015, zb + .006)], bez((r * .985, zb + .014), (r * .97, zb + H * .62), (r * .62, zb + H * .97), (r * .33, zb + H * .98), 8)); inn = outp[::-1] - np.c_[np.full(len(outp), .006), np.full(len(outp), .003)]
    if kind == 'opal': g.merge(revolve(outp, 'LAMP', (1.0, .90, .74, .10 * power), 28)); g.merge(revolve(inn, 'LAMP', (1.0, .86, .62, .22 * power), 28))
    else: g.merge(revolve(outp, 'CERAMIC', jitter(rng, col('#2f4a40', .25), .08), 28)); g.merge(revolve(inn, 'CERAMIC', col('#efe6d2', .1), 28))
    g.merge(torus(r * 1.005, .0045, 'BRASS' if kind == 'opal' else 'CERAMIC', col('#8f7140', .3) if kind == 'opal' else col('#1f2a26', .2), zb + .002, 28, 6)); b = bez((.012, 0), (r * .42, -.004), (r * .40, -.075), (.001, -.085), 8) + [0, zb + H * .72]; g.merge(revolve(b[::-1], 'LAMP', col('warm', power), 14)); g.merge(revolve([(.013, zb + H * .70), (.015, zb + H * .95)], 'BRASS', col('#8f7140', .3), 10))
    return g, [light((0, 0, zb + H * .30), 10 * power, (1, .76, .45), .05)]
