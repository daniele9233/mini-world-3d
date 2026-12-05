# -*- coding: utf-8 -*-
"""Terracotta pots (classic, festoon 'limonaia', bell, bowl, orcio jar, cylinder), balcony planter box, stone planter, half-barrel planter.
Every pot: origin = base centre, real wall thickness, soil disc inside (SOIL), worn rims, mineral (lime) stains, damp darker foot."""
from .props_util import *

TERRA = ['#b8694a', '#c27a56', '#ab5f42', '#b9775a', '#a8644a']

def _clay(rng, tone=None):
    c = col(tone if tone else TERRA[int(rng.integers(len(TERRA)))], .15); c = mixc(c, col('#9a8a7e', .15), .16); return jitter(rng, c, .07, .015)

def _weather_clay(P, N, t, seed, H, R, lime=.5, moss=.3):
    """Lime bloom (white crust) in bands and drips, damp dark foot, a few greenish stains, lighter worn rim."""
    n1 = fbm(P / .09 + 2.3, 3, seed); n2 = fbm(P / .035, 2, seed + 4); z = P[:, 2] / max(H, 1e-3); c = t[:, :3] * (1 + .07 * n1 + .05 * n2)[:, None]
    up = np.clip(N[:, 2], 0, 1); a = np.clip(.12 + .2 * n1, 0, 1)
    k = smooth(-.05, .35, n1 + .30 * np.sin(z * 9 + n2 * 2)) * (smooth(.25, .0, z) + smooth(.55, .95, z) * .7) * lime; c = mixv(c, col('#ded3c3'), np.clip(k, 0, .75)); a = np.maximum(a, k * .4)
    dm = smooth(.18, .0, z) * (.6 + .4 * n1); c = c * (1 - .28 * dm)[:, None]; a = np.maximum(a, dm * .8)
    g = smooth(.25, .55, n2 + n1 * .5) * smooth(.45, .0, z) * moss; c = mixv(c, col('#6f7044'), g * .5)
    rim = smooth(.90, .99, z) * up; c = c * (1 + .10 * rim)[:, None]
    t[:, :3] = np.clip(c, 0, 1); t[:, 3] = np.clip(a, 0, 1); return t

PROFILES = ('classic', 'festoon', 'bell', 'bowl', 'orcio', 'cylinder')

def _profile(kind, H):
    """Outer (r,z) profile from the foot to the rim top for a pot of height H, plus (inner wall thickness, soil fraction)."""
    if kind == 'classic':
        R = H * .56; return cat([(R * .60, 0)], [(R * .64, H * .02)], [(R * .66, H * .04)], [(R * .86, H * .80)], [(R * .86, H * .82)], [(R * .97, H * .83)], arc((R * .99, H * .84), (R * .99, H * .985), R * .022, 3), [(R * .97, H)]), .028 * H / .45, .86
    if kind == 'festoon':
        R = H * .62; return cat([(R * .48, 0)], [(R * .52, H * .015)], arc((R * .53, H * .03), (R * .55, H * .10), R * .03, 3), [(R * .52, H * .11)], [(R * .55, H * .14)], bez((R * .55, H * .15), (R * .70, H * .30), (R * .86, H * .55), (R * .88, H * .76), 6), [(R * .88, H * .78)], [(R * .92, H * .79)], arc((R * .93, H * .80), (R * .94, H * .86), R * .02, 2), [(R * .93, H * .87)], [(R * .98, H * .88)], arc((R * 1.0, H * .89), (R * 1.0, H * .985), R * .03, 4), [(R * .98, H)]), .030 * H / .55, .88
    if kind == 'bell':
        R = H * .55; return cat([(R * .52, 0)], [(R * .56, H * .03)], [(R * .55, H * .06)], bez((R * .55, H * .07), (R * .58, H * .45), (R * .70, H * .72), (R * .96, H * .90), 6), [(R * 1.0, H * .92)], arc((R * 1.0, H * .93), (R * .98, H), R * .015, 2)), .022 * H / .40, .85
    if kind == 'bowl':
        R = H * 1.45; return cat([(R * .38, 0)], [(R * .42, H * .04)], [(R * .40, H * .10)], bez((R * .42, H * .11), (R * .72, H * .14), (R * .90, H * .45), (R * .93, H * .78), 6), [(R * .95, H * .80)], arc((R * .97, H * .81), (R * .97, H * .985), R * .02, 3), [(R * .95, H)]), .022 * H / .22, .78
    if kind == 'orcio':
        R = H * .36; return cat([(R * .48, 0)], [(R * .52, H * .015)], [(R * .52, H * .04)], bez((R * .54, H * .05), (R * 1.08, H * .22), (R * 1.08, H * .62), (R * .58, H * .84), 8), [(R * .50, H * .88)], [(R * .50, H * .90)], arc((R * .56, H * .905), (R * .58, H * .985), R * .05, 4), [(R * .52, H)]), .020 * H / .75, .82
    R = H * .48; return cat([(R * .86, 0)], [(R * .90, H * .02)], [(R * .90, H * .12)], [(R * .93, H * .13)], [(R * .93, H * .17)], [(R * .90, H * .18)], [(R * .90, H * .80)], [(R * .95, H * .81)], arc((R * .98, H * .82), (R * .98, H * .985), R * .025, 3), [(R * .96, H)]), .026 * H / .45, .87

def pot_info(kind='classic', size=.45):
    """Where to plant: dict(height, radius, soil_z, soil_r)."""
    pr, th, sf = _profile(kind, size); r_in = np.interp(size * sf, pr[:, 1], pr[:, 0]) - th; return dict(height=float(size), radius=float(pr[:, 0].max()), soil_z=float(size * sf), soil_r=float(r_in))

def terracotta_pot(kind='classic', size=.45, seed=0, tone=None, soil=True, n=None):
    """Terracotta pot. kind in PROFILES; size = height (m). Returns Geo (origin base centre). See pot_info() for the soil level."""
    rng = rng_(seed); H = size; pr, th, sf = _profile(kind, H); c = _clay(rng, tone); n = n or (32 if H > .5 else 26)
    top = pr[-1]; inner = cat([(top[0] - th * .9, H - th * .15)], [(top[0] - th, H - th * .6)], [(np.interp(H * .80, pr[:, 1], pr[:, 0]) - th, H * .80)], [(max(np.interp(H * .2, pr[:, 1], pr[:, 0]) - th, .02), H * .16)])
    if kind == 'orcio': inner = cat([(top[0] - th * .9, H - th * .15)], [(np.interp(H * .90, pr[:, 1], pr[:, 0]) - th, H * .88)], [(np.interp(H * .80, pr[:, 1], pr[:, 0]) - th * 1.2, H * .78)])
    full = cat(pr, inner); sd = int(rng.integers(1e6)); lean = rng.normal(0, .004, 2)
    def disp(A, R, Z):
        w = 1 + .006 * np.cos(A * 2 + sd % 7) + .004 * np.cos(A * 3 + sd % 5); return R * w, Z + Z / H * (lean[0] * np.cos(A) + lean[1] * np.sin(A)) * R
    g = revolve(full, 'TERRACOTTA', c, n if kind != 'festoon' else 28, disp=disp, ref=H * .4)
    if kind == 'festoon': g.merge(_festoons(rng, pr, H, c))
    if kind == 'orcio':
        for s in (-1, 1):
            hz = H * .74; r0 = np.interp(hz, pr[:, 1], pr[:, 0]); p = in_plane(arc((0, 0), (0, -.10 * H / .75), -.035 * H / .75, 6), (s * (r0 - .004), 0, hz + .035 * H / .75), (s * 1.0, 0, 0), (0, 0, 1)); g.merge(rod(p, .011 * H / .75, 'TERRACOTTA', c, 7, up=(0, 1, 0)))
    retint(g, lambda P, N, t: _weather_clay(P, N, t, seed, H, pr[:, 0].max(), .55, .3))
    if soil and kind != 'orcio':
        zs = H * sf; rs = np.interp(zs, pr[:, 1], pr[:, 0]) - th * 1.05; k = 10; a = np.linspace(0, TAU, n, endpoint=False); rr = np.linspace(0, 1, 4)
        P = np.stack([np.cos(a)[:, None] * rr * rs, np.sin(a)[:, None] * rr * rs, zs + .012 * (1 - rr ** 2) + .004 * np.sin(a[:, None] * 5 + seed) * rr], -1); sc = jitter(rng, col('soil', .6), .08)
        g.merge(grid(P, 'SOIL', sc, P[..., :2], closed_u=True, flip=True))
    return g

def _festoons(rng, pr, H, c):
    """Fruit-and-leaf garlands (twisted, lumpy) between rosettes on the belly of the limonaia pot."""
    g = Geo(); n = 4; z0 = H * .62; R = lambda z: np.interp(z, pr[:, 1], pr[:, 0]); k_ = H / .55
    ros = revolve(cat([(.0005, .024)], arc((.010, .022), (.034, .004), .009, 3), [(.036, -.008)]), 'TERRACOTTA', mulc(c, 1.04), 18, disp=lambda A, r, z: (r * (1 + .22 * np.cos(A * 6) * (r > .012)), z)); ros = Geo().merge(ros, Rx(-math.pi / 2))
    for k in range(n):
        a0 = TAU * k / n + .06; a1 = TAU * (k + 1) / n - .06; t = np.linspace(0, 1, 20); a = a0 + (a1 - a0) * t; z = z0 - H * .13 * np.sin(np.pi * t) ** 1.1; rad = (.011 + .019 * np.sin(np.pi * t) ** .8) * k_
        r = R(z) + rad * .62; p = np.c_[np.cos(a) * r, np.sin(a) * r, z]; g.merge(rope(p, rad, 'TERRACOTTA', mulc(c, 1.03), 3, .045 * k_, .30, 9))
        q = np.r_[np.cos(a0 - .06) * (R(z0) + .008), np.sin(a0 - .06) * (R(z0) + .008), z0 + .010]; g.merge(ros, look_frame(q, -np.r_[np.cos(a0 - .06), np.sin(a0 - .06), 0]) @ S(k_))
    return g

def planter_box(length=.8, seed=0, depth=.20, height=.17, tone=None, soil=True):
    """Terracotta balcony box with a moulded rim and a ribbed frieze. Origin base centre, long side along X."""
    rng = rng_(seed); c = _clay(rng, tone); L, D, Hh = length, depth, height; g = Geo(); th = .016
    sec = lambda k: np.array([(-L / 2 * k[0], -D / 2 * k[1]), (L / 2 * k[0], -D / 2 * k[1]), (L / 2 * k[0], D / 2 * k[1]), (-L / 2 * k[0], D / 2 * k[1])])
    prof = [(.92, .86, 0), (.94, .88, .01), (.95, .90, .80), (.985, .965, .81), (1, 1, .83), (1, 1, .97), (.98, .97, 1.0)]
    P = np.stack([np.c_[fillet(sec(k[:2]), .018, 2, closed=True), np.full(len(fillet(sec(k[:2]), .018, 2, closed=True)), k[2] * Hh)] for k in prof], 1)
    ins = np.stack([np.c_[fillet(sec((k0 - 2 * th / L, k1 - 2 * th / D)), .012, 2, closed=True), np.full(len(fillet(sec((k0, k1)), .012, 2, closed=True)), z)] for k0, k1, z in ((.98 - .01, .97 - .02, Hh * .985), (.95 - .01, .90 - .02, Hh * .5))], 1)
    full = np.concatenate([P, ins], 1); sd = int(rng.integers(1e6)); full = wobble(full.reshape(-1, 3), .0015, .15, sd).reshape(full.shape); g.merge(grid(full, 'TERRACOTTA', c, 'arc', closed_u=True))
    g.merge(ring_cap(Geo(), P[:, 0], 'TERRACOTTA', mulc(c, .6), up=False))
    for x in np.linspace(-L / 2 + .06, L / 2 - .06, max(3, int(L / .09))):
        for y in (-1, 1): g.merge(rbox(.012, .006, Hh * .42, .003, 'TERRACOTTA', mulc(c, 1.04), (x, y * (D / 2 * .925 + .002), Hh * .45)))
    retint(g, lambda P_, N, t: _weather_clay(P_, N, t, seed, Hh, L, .6, .2))
    if soil:
        sp = np.stack(np.meshgrid(np.linspace(-L / 2 * .93, L / 2 * .93, 9), np.linspace(-D / 2 * .84, D / 2 * .84, 3), indexing='ij'), -1); Z = Hh * .86 + .006 * fbm(np.c_[sp.reshape(-1, 2) * 9, np.zeros(sp.shape[0] * sp.shape[1])], 2, seed).reshape(sp.shape[:2])
        g.merge(grid(np.concatenate([sp, Z[..., None]], -1), 'SOIL', jitter(rng, col('soil', .6), .08), sp))
    return g

def stone_planter(seed=0, w=.55, h=.52, soil=True):
    """Square travertine planter: moulded base, panel sides, projecting rim."""
    rng = rng_(seed); c = jitter(rng, col('travertine', .2), .05, .01); sec = polygon(4, 1.0, .04, a0=-math.pi / 4 - 0 * math.pi); a = w / 2
    prof = cat([(a * .98, 0)], [(a * .98, h * .07)], [(a * .93, h * .09)], arc((a * .92, h * .10), (a * .86, h * .16), -a * .03, 3), [(a * .84, h * .17)], [(a * .84, h * .80)], [(a * .88, h * .82)], arc((a * .90, h * .83), (a * .98, h * .88), -a * .03, 3), [(a * 1.0, h * .89)], [(a * 1.0, h * .985)], [(a * .97, h)], [(a * .85, h)], [(a * .83, h * .97)], [(a * .82, h * .75)])
    sd = int(rng.integers(1e6)); g = polylathe(prof, polygon(4, 1.0, .05), 'STONE', c); g.map(lambda P: wobble(P, .003, .2, sd))
    for k in range(4): g.merge(rbox(w * .60, .010, h * .44, .004, 'STONE', mulc(c, .95), (0, -a * .84 - .002, h * .48)), Rz(k * math.pi / 2))
    age(g, seed, .07, wl=.3, z0=0, z1=h * .45, dirt=.7, dark=.28, wear=.12, crev=.3, base=.15, stain=col('#5f5948'))
    if soil:
        s = a * .82; sp = np.stack(np.meshgrid(np.linspace(-s, s, 5), np.linspace(-s, s, 5), indexing='ij'), -1); Z = h * .90 + .01 * (1 - (sp[..., 0] / s) ** 2) * (1 - (sp[..., 1] / s) ** 2); g.merge(grid(np.concatenate([sp, Z[..., None]], -1), 'SOIL', jitter(rng, col('soil', .6), .08), sp))
    return g

def wooden_barrel_planter(seed=0, r=.30, h=.40, soil=True):
    """Half wine barrel: bulged oak staves with gaps, two iron hoops."""
    rng = rng_(seed); g = Geo(); ns = 18; wt = jitter(rng, col('#6e5038', .25), .06); ic = jitter(rng, col('#2b2622', .4), .08); bul = lambda z: r * (1 - .10 * (1 - (z / h) * .5) ** 2 + .0)
    for k in range(ns):
        a0 = TAU * k / ns + .004; a1 = TAU * (k + 1) / ns - .004; rb, rm, rt = bul(0), bul(h * .5), bul(h); prof = np.array([(rb - .022, 0), (rb, 0), (rm, h * .5), (rt, h), (rt - .022, h), (rm - .022, h * .5)])
        st = arc_block(prof, a0, a1, 'WOOD', jitter(rng, wt, .10, .015), 2, .003, ref=1)
        g.merge(uv_swap(uv_rand(st, rng)))
    for z in (h * .18, h * .80): rr = bul(z) + .002; g.merge(revolve([(rr, z - .022), (rr + .003, z - .018), (rr + .003, z + .018), (rr, z + .022)], 'IRON', ic, 48))
    age(g, seed, .08, wl=.2, z0=0, z1=.12, dirt=.6, dark=.25, wear=.15, crev=.3, base=.2, stain=col('#4a4237'))
    if soil:
        rs = bul(h * .9) - .024; a = np.linspace(0, TAU, 24, endpoint=False); rr = np.linspace(0, 1, 3); P = np.stack([np.cos(a)[:, None] * rr * rs, np.sin(a)[:, None] * rr * rs, h * .9 + .01 * (1 - rr ** 2) + 0 * a[:, None]], -1); g.merge(grid(P, 'SOIL', jitter(rng, col('soil', .6), .08), P[..., :2], closed_u=True, flip=True))
    g.merge(disc(bul(0) - .02, 'WOOD', mulc(wt, .7), 18, .02))
    return g
