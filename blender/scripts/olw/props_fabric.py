# -*- coding: utf-8 -*-
"""Fabric props: striped shop awning, market parasol, laundry line with garments and pegs, bunting."""
from .props_util import *

def _c(x, a=0.0): return hexc(x, a) if isinstance(x, str) and x.startswith('#') else (col(x, a) if isinstance(x, str) else tuple(x[:3]) + (a,))

def awning(width=2.4, depth=1.1, stripes=('#efe6d6', '#b8242f'), drop=.24, seed=0, slope=24.0, stripe_w=.16, frame='#2a2b28', box='#e9e1d0'):
    """Wall-mounted striped awning. Wall plane y=0, protrudes to -Y; origin = top of the roller box (fixing line).
    Fabric sags between the arms, scalloped valance, folding arms, front bar, roller cassette."""
    rng = rng_(seed); g = Geo(); W = width; D = depth; zf = -D * math.tan(math.radians(slope)) - .10; ic = jitter(rng, _c(frame, .2), .05); bc = jitter(rng, _c(box, .2), .03)
    prof = np.array([(0, 0), (-.13, 0), (-.165, -.03), (-.165, -.11), (-.13, -.15), (0, -.15)]); pr = fillet(prof, [0, .01, .02, .02, .01, 0], 2); P = np.stack([np.c_[np.full(len(pr), x), pr[:, 0], pr[:, 1]] for x in (-W / 2 - .06, W / 2 + .06)], 0)
    g.merge(grid(P, 'IRON', bc, 'arc', flip=True)); f2 = earclip(pr); g.add(P[0], f2[:, ::-1], 'IRON', bc); g.add(P[1], f2, 'IRON', bc)
    nS = max(2, int(round(W / stripe_w))); sw = W / nS; nd = 9; t = np.linspace(0, 1, nd); y = -.12 - (D - .12) * t; z = -.12 + (zf + .12) * t; tilt = np.array([0, -math.sin(math.radians(slope)), math.cos(math.radians(slope))])
    sag = .045 * W / 2.4; cols = [_c(c, 0) for c in stripes]
    for k in range(nS):
        xs = np.linspace(-W / 2 + k * sw, -W / 2 + (k + 1) * sw, 3); X, Tt = np.meshgrid(xs, t, indexing='ij'); s = np.sin(np.pi * (X / W + .5)) ** .8 * np.sin(np.pi * Tt) ** 1.2 * sag; Q = np.stack([X, np.interp(Tt, t, y), np.interp(Tt, t, z) - s], -1)
        c = jitter(rng, cols[k % len(cols)], .02, .004); tt = np.tile(np.asarray(c, float), Q.shape[:2] + (1,)); tt[..., 3] = .10 + .25 * Tt; tt[..., :3] *= (1 - .10 * np.sin(np.pi * Tt))[..., None]; g.merge(grid(Q, 'FABRIC', np.clip(tt, 0, 1), 'arc', flip=True))
        xv = np.linspace(xs[0], xs[-1], 7); u = (xv - xs[0]) / sw; sc = drop - .055 * (1 - np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))); zz = np.linspace(0, 1, 4); sway = .010 * np.sin(xv * 3.1 + seed)
        V = np.stack([np.stack([xv, np.full(7, -D - .012) - sway * f, np.full(7, zf - .015) - sc * f], -1) for f in zz], 1); tv = np.tile(np.asarray(c, float), V.shape[:2] + (1,)); tv[..., 3] = .25 + .6 * zz[None]; g.merge(grid(V, 'FABRIC', np.clip(tv, 0, 1), 'arc'))
    g.merge(bar(np.array([[-W / 2 - .02, -D - .006, zf], [W / 2 + .02, -D - .006, zf]]), .045, .028, 'IRON', ic, .006, up=(0, 0, 1)))
    for sx in (-1, 1):
        x = sx * (W / 2 - .12); sh = np.array([x, -.03, -.42]); fr = np.array([x, -D + .02, zf - .02]); el = (sh + fr) / 2 + [0, .05, -.06]; g.merge(bar(np.array([sh, el]), .040, .030, 'IRON', ic, .006, up=(1, 0, 0))); g.merge(bar(np.array([el, fr]), .036, .026, 'IRON', ic, .006, up=(1, 0, 0)))
        g.merge(rbox(.08, .05, .14, .010, 'IRON', ic, (x, -.025, -.42))); g.merge(revolve(cat([(.024, -.02)], [(.026, -.018)], [(.026, .018)], [(.024, .02)]), 'IRON', mulc(ic, 1.2), 12), T(*el) @ Ry(math.pi / 2))
    return age(g, seed, .04, wl=.4, z0=zf - drop, z1=zf - drop * .3, dirt=.15, dark=.04, base=.05)

def parasol(seed=0, r=1.30, h=2.45, color='#ece2cf', open_=True, base='iron', stripes=None):
    """Cream market umbrella: 8 sagging panels, scalloped valance, top vent, wooden pole with runner and stretchers, heavy base.
    stripes=(c1, c2): the panels alternate between the two colours (e.g. the black & white Bossa Beach parasol)."""
    rng = rng_(seed); g = Geo(); c = jitter(rng, _c(color, .0), .02, .006); wd = jitter(rng, col('#8a6a48', .2), .06); n = 8; zt = h; drop = .40
    cs = None if stripes is None else [jitter(rng, _c(x, .0), .02, .006) for x in stripes]
    g.merge(rod(np.array([[0, 0, .03], [0, 0, h + .05]]), np.array([.022, .019]), 'WOOD', wd, 10))
    if open_:
        rib = lambda rho: np.c_[rho * r, zt - drop * rho ** 1.25]; nr, na = 8, 5
        for k in range(n):
            ck = c if cs is None else cs[k % len(cs)]; a0 = TAU * k / n; a1 = TAU * (k + 1) / n; rho = np.linspace(.04, 1, nr); A = np.linspace(a0, a1, na); RR, AA = np.meshgrid(rho, A, indexing='ij'); f = np.sin(np.pi * (AA - a0) / (a1 - a0)); rr = RR * r * (1 - .035 * f * RR); zz = zt - drop * RR ** 1.25 - .045 * f * RR ** 1.5
            Q = np.stack([np.cos(AA) * rr, np.sin(AA) * rr, zz], -1); tt = np.tile(np.asarray(ck, float), Q.shape[:2] + (1,)); tt[..., 3] = .15 + .3 * RR; tt[..., :3] *= (1 - .06 * f * RR)[..., None]; g.merge(grid(Q, 'FABRIC', np.clip(tt, 0, 1), 'arc'))
            ue = np.linspace(0, 1, 9); Ae = a0 + (a1 - a0) * ue; fe = np.sin(np.pi * ue); re = r * (1 - .035 * fe); ze = zt - drop - .045 * fe; vh = .12 - .045 * (1 - np.sqrt(np.clip(1 - ((ue * 2) % 1 * 2 - 1) ** 2, 0, 1)))
            V = np.stack([np.stack([np.cos(Ae) * re * (1 + .01 * q), np.sin(Ae) * re * (1 + .01 * q), ze - vh * q], -1) for q in (0, .5, 1)], 1); tv = np.tile(np.asarray(ck, float), V.shape[:2] + (1,)); tv[..., 3] = .4 + .5 * np.array([0, .5, 1])[None]; g.merge(grid(V, 'FABRIC', np.clip(tv, 0, 1), 'arc', flip=True))
            ar = rib(np.linspace(.02, 1.0, 7)); P = np.c_[np.cos(a0) * ar[:, 0], np.sin(a0) * ar[:, 0], ar[:, 1] - .012]; g.merge(rod(P, .0075, 'WOOD', wd, 6, up=(0, 0, 1)))
            q = rib(np.array([.42]))[0]; st = np.array([[math.cos(a0) * .035, math.sin(a0) * .035, h - .62], [math.cos(a0) * q[0], math.sin(a0) * q[0], q[1] - .018]]); g.merge(rod(st, .0065, 'WOOD', wd, 6))
            g.merge(revolve(cat([(.0005, -.010)], [(.008, -.008)], [(.008, .006)], [(.0005, .008)]), 'BRASS', col('#8f7140', .3), 6), T(math.cos(a0) * r, math.sin(a0) * r, zt - drop - .014))
        vent = revolve(cat([(.0005, zt + .17)], [(.06, zt + .15)], [(.24, zt + .07)], [(.25, zt + .055)], [(.235, zt + .052)], [(.06, zt + .135)], [(.0005, zt + .15)]), 'FABRIC', c, 16); g.merge(vent)
        for k in range(4): g.merge(rod(np.array([[0, 0, zt + .02], [math.cos(k * TAU / 4) * .12, math.sin(k * TAU / 4) * .12, zt + .10]]), .005, 'WOOD', wd, 5))
        g.merge(revolve(cat([(.030, h - .66)], [(.034, h - .64)], [(.034, h - .58)], [(.030, h - .56)]), 'WOOD', mulc(wd, .85), 12)); g.merge(revolve(cat([(.0005, zt + .17)], [(.018, zt + .18)], bez((.018, zt + .18), (.026, zt + .20), (.016, zt + .24), (.0005, zt + .27), 3)), 'WOOD', wd, 10))
    else:
        zb, zt2 = h - 1.30, h + .02; z = np.linspace(zb, zt2, 12); base_r = .016 + .070 * np.sin(np.pi * np.clip((z - zb) / (zt2 - zb), 0, 1) ** 1.6) ** .9
        g.merge(revolve(np.c_[base_r, z], 'FABRIC', mulc(c, .97), 48, disp=lambda A, R, Z: (R * (1 + .42 * (np.abs(np.cos(A * 4 + .3 * Z)) ** 1.5 - .45)), Z)))
        g.merge(torus(.072, .009, 'FABRIC', mulc(c, .85), h - .62, 20, 5)); g.merge(revolve(cat([(.0005, h + .02)], [(.018, h + .03)], bez((.018, h + .03), (.026, h + .05), (.016, h + .09), (.0005, h + .12), 3)), 'WOOD', wd, 10))
    if base == 'iron':
        ic = jitter(rng, col('iron', .3), .08); g.merge(revolve(cat([(.0005, .085)], [(.050, .085)], [(.060, .070)], bez((.10, .065), (.24, .055), (.27, .040), (.275, .025), 4), [(.275, 0)], [(.0005, 0)]), 'IRON', ic, 28)); g.merge(revolve(cat([(.030, .085)], [(.034, .16)], [(.028, .17)]), 'IRON', ic, 12))
    else:
        g.merge(rbox(.48, .48, .10, .02, 'STONE', jitter(rng, col('travertine', .3), .04), (0, 0, .05)))
    return age(g, seed, .04, wl=.5, z0=0, z1=.15, dirt=.4, dark=.15, base=.06)

# ------------------------------------------------------------------ laundry
def peg(tint=col('#b99068', .1)):
    """Wooden clothes peg, ~7 cm, gripping at z=0 and standing up."""
    g = Geo()
    for s in (-1, 1): g.merge(rbox(.010, .0045, .072, .0018, 'WOOD', tint, (0, s * .0032, .012), h=1, fn=lambda P, s=s: P + np.c_[np.zeros(len(P)), s * .0012 * np.clip((P[:, 2] - .03) / .03, 0, 1), np.zeros(len(P))]))
    g.merge(torus(.0045, .0011, 'METAL', col('#9a9a96', .2), .030, 8, 4), Rx(math.pi / 2)); return g

@lru_cache(maxsize=64)
def hang_sim(w, h, pins, variant, nx=11, ny=10, squeeze=.86, wind=.6):
    """PBD hanging cloth in a local frame: x along the rope, y outwards, z up, top at z=0. pins = tuple of u in [0,1] pinned on the top edge.
    Pegs are closer than the cloth width (squeeze) so the free top edge sags in swags and folds fall below."""
    r = np.random.default_rng(300 + variant); u = np.linspace(0, 1, nx); v = np.linspace(0, 1, ny); U, V = np.meshgrid(u, v, indexing='ij')
    X = np.stack([(U - .5) * w * squeeze, r.normal(0, .004, U.shape) + .01 * np.sin(U * 9 + variant), -V * h], -1); pins_m = np.zeros((nx, ny), bool)
    for q in pins: pins_m[int(round(q * (nx - 1))), 0] = True
    ru = np.full((nx - 1, ny), w / (nx - 1)); rv = np.full((nx, ny - 1), h / (ny - 1)); gust = r.uniform(.6, 1.4)
    def wnd(XX, st): return np.stack([np.zeros(len(XX)), (wind * gust * (.5 + .5 * np.sin(st * .05 + XX[:, 0] * 3))) * np.ones(len(XX)), np.zeros(len(XX))], 1)
    P = drape(X, ru, rv, steps=75, iters=6, dt=1 / 40, pins=pins_m, damp=.05, bend=.25, shear=.45, wind=wnd); return P

def _cloth(P, tint, seed, stripes=None):
    nx, ny = P.shape[:2]; V = np.linspace(0, 1, ny)[None, :].repeat(nx, 0); U = np.linspace(0, 1, nx)[:, None].repeat(ny, 1); t = np.tile(np.asarray(tint, float), (nx, ny, 1)); t[..., 3] = np.clip(V * 1.1, 0, 1) ** 1.2
    if stripes is not None: t[..., :3] = stripes(U, V, t[..., :3])
    return grid(P, 'FABRIC', np.clip(t, 0, 1), 'arc')

GARMENTS = dict(sheet=(1.25, 1.20, (0, .5, 1)), towel=(.55, .72, (0, 1)), shirt=(.50, .66, (0, 1)), pillow=(.52, .46, (0, 1)), trousers=(.42, .95, (0, 1)))

def garment(kind, seed=0, tint=None):
    """One simulated hanging garment in its local frame (top centre at the origin, x along the rope). Returns (Geo, peg x positions)."""
    rng = rng_(seed); w, h, pins = GARMENTS[kind]; var = int(rng.integers(3)); P = hang_sim(w, h, pins, var); sq = .86
    tint = tint or jitter(rng, col(['#f4f1ea', '#eae4d6', '#dfe7ee', '#e9e1cf', '#c9d6dc', '#e5d0c8'][int(rng.integers(6))], 0), .02, .004); pegs = [(q - .5) * w * sq for q in pins]
    if kind == 'towel':
        st = jitter(rng, col(['#b8242f', '#35584a', '#6f93a8', '#c49a3a'][int(rng.integers(4))], 0), .04); return _cloth(P, tint, seed, lambda U, V, c: np.where(((V > .78) & (V < .84))[..., None] | ((V > .88) & (V < .91))[..., None], np.asarray(st[:3]), c)), pegs
    if kind == 'trousers': tint = jitter(rng, col(['#4e5f73', '#6b6a5a', '#8a7f6c'][int(rng.integers(3))], 0), .03)
    g = _cloth(P, tint, seed)
    if kind == 'shirt':
        for s_ in (0, -1):
            e = P[s_, -4:]; d = unit(np.r_[(P[s_, -1] - P[1 if s_ == 0 else -2, -1])[:2], 0]); L = np.linspace(0, 1, 4)[:, None]; inner = e; outer = e + d * (.07 + .02 * L) + np.array([0, .03, -.13]) * L
            sl = np.stack([inner, (inner + outer) / 2 + [0, .012, 0], outer], 1); tt = np.tile(np.asarray(tint, float), sl.shape[:2] + (1,)); tt[..., 3] = .95; sg = grid(sl, 'FABRIC', np.clip(tt, 0, 1), 'arc'); g.merge(sg)
    return g, pegs

def laundry_line(p0, p1, seed=0, sag=None, items=None, density=.85):
    """Rope between two points with simulated garments pinned by wooden pegs. Returns Geo (FABRIC mask = wind: 0 at the rope, 1 at the free bottom)."""
    rng = rng_(seed); p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); sag = sag if sag is not None else .035 * L + .04
    f = lambda u: p0 + (p1 - p0) * u - np.array([0, 0, 4 * sag * u * (1 - u)]); n = max(16, int(L / .15)); rp = np.array([f(u) for u in np.linspace(0, 1, n + 1)])
    g = rope(rp, .0042, 'ROPE', col('#d9d2c2', .2), 2, .012, .2, 5); ex = unit(p1 - p0); ex2 = unit(np.r_[ex[:2], 0]); ey = np.cross([0, 0, 1], ex2); pg = jitter(rng, col('#b99068', .1), .08)
    kinds = items or ['sheet', 'shirt', 'towel', 'shirt', 'pillow', 'towel', 'trousers', 'sheet', 'towel', 'shirt']; u = .05; i = 0
    while u < .95:
        kind = kinds[i % len(kinds)]; i += 1; w = GARMENTS[kind][0] * .86; du = w / L
        if u + du > .97: break
        if rng.random() < density:
            gm, pegs = garment(kind, int(rng.integers(1e6))); uc = u + du / 2; c = f(uc); slope = (f(uc + .01)[2] - f(uc - .01)[2]) / (.02 * L)
            m = T(*c) @ frame((0, 0, 0), ex2, ey, (0, 0, 1)); sh = np.eye(4); sh[2, 0] = slope; curv = 8 * sag / (L * L)
            gm.map(lambda P: P - np.c_[np.zeros((len(P), 2)), .5 * curv * P[:, 0] ** 2]); g.merge(gm, m @ sh)
            for x in pegs: pp = f(uc + x / L); g.merge(peg(jitter(rng, pg, .06)), T(*pp) @ frame((0, 0, 0), ex2, ey, (0, 0, 1)) @ T(0, 0, -.022) @ Rz(rng.uniform(-.2, .2)))
        u += du + rng.uniform(.03, .08) / L * 2
    return g

def bunting(p0, p1, seed=0, sag=None, n=None, colors=('#b8242f', '#efe6d6', '#35584a', '#d9a862', '#6f93a8')):
    """String of small triangular cloth flags (no text)."""
    rng = rng_(seed); p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); sag = sag if sag is not None else .05 * L; n = n or max(3, int(L / .28))
    f = lambda u: p0 + (p1 - p0) * u - np.array([0, 0, 4 * sag * u * (1 - u)]); g = rod(np.array([f(u) for u in np.linspace(0, 1, 20)]), .0025, 'ROPE', col('#d9d2c2', .2), 4)
    for k in range(n):
        a, b = (k + .15) / n, (k + .85) / n; pa, pb = f(a), f(b); m = (pa + pb) / 2 - [0, 0, .20]; m += np.cross(unit(pb - pa), [0, 0, 1]) * rng.uniform(-.03, .03); c = jitter(rng, col(colors[k % len(colors)], 0), .04)
        V = np.array([pa, pb, (pa * .5 + m * .5), m]); g.add(V, [[0, 1, 2, -1], [0, 2, 3, -1], [2, 1, 3, -1]], 'FABRIC', np.c_[np.tile(np.asarray(c[:3]), (4, 1)), [0, 0, .5, 1]])
    return g
