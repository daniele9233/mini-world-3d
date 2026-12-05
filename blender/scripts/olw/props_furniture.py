# -*- coding: utf-8 -*-
"""Cafe furniture: tables (with draped cloth), bentwood / rattan / folding iron chairs, benches."""
from .props_util import *

def wood_tint(rng, k='walnut', dv=.10): return jitter(rng, col(k, .15), dv, .015)
def _age_wood(g, seed, z0=0.0, z1=.22, dirt=.45, wear=.16): return age(g, seed, .10, wl=.16, z0=z0, z1=z1, dirt=dirt, dark=.22, wear=wear, crev=.25, base=.12, stain=col('#6a5a48'), hue=.012)
def _age_iron(g, seed, z0=0.0, z1=.25, dirt=.5): return age(g, seed, .10, wl=.2, z0=z0, z1=z1, dirt=dirt, dark=.12, wear=.26, wear_c=col('#5c5148'), crev=.3, base=.2, stain=col('#54402f'), hue=.01)

def plank(p0, p1, w, t, mat='WOOD', tint=WHITE, up=(0, 0, 1), ch=.004, rng=None, sub=1, bow=0.0, round_=0.0):
    """Board from p0 to p1: w across, t along `up`. round_>0 = rounded edges (smoother, heavier)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); x = p1 - p0; L = float(np.linalg.norm(x)); x = x / L; u = np.asarray(up, float); z = unit(u - x * (u @ x)); y = np.cross(z, x)
    g = rbox(L, w, t, round_, mat, tint, sub=(sub, 1, 1)) if round_ > 0 else board(L, w, t, mat, tint, ch, None, sub)
    if bow: g.map(lambda P: P + np.c_[np.zeros(len(P)), np.zeros(len(P)), bow * (1 - (2 * P[:, 0] / L) ** 2)])
    if rng is not None: uv_rand(g, rng)
    return Geo().merge(g, frame((p0 + p1) / 2, x, y, z))

# ------------------------------------------------------------------ draped cloth
def _sdf_push(P, half, c, r, kind):
    """Signed distance + gradient of a rounded box or a vertical rounded cylinder."""
    q0 = P - c
    if kind == 'box':
        s = np.sign(q0); q = np.abs(q0) - (half - r); m = np.maximum(q, 0); ln = np.linalg.norm(m, axis=1); d = ln + np.minimum(q.max(1), 0) - r; inside = ln < 1e-9; g = np.where(inside[:, None], 0.0, m / np.maximum(ln, 1e-9)[:, None]); ax = np.argmax(q, 1); g[inside, ax[inside]] = 1; return d, g * np.where(s == 0, 1, s)
    rad = np.hypot(q0[:, 0], q0[:, 1]); q = np.c_[rad - (half[0] - r), np.abs(q0[:, 2]) - (half[2] - r)]; m = np.maximum(q, 0); ln = np.linalg.norm(m, axis=1); d = ln + np.minimum(q.max(1), 0) - r; inside = ln < 1e-9; g2 = np.where(inside[:, None], 0.0, m / np.maximum(ln, 1e-9)[:, None]); ax = np.argmax(q, 1); g2[inside, ax[inside]] = 1
    e = q0[:, :2] / np.maximum(rad, 1e-9)[:, None]; return d, np.c_[e * g2[:, :1], g2[:, 1] * np.where(q0[:, 2] >= 0, 1, -1)]

def _ticks(half, over, n_top, n_over):
    a = np.linspace(0, half - .045, n_top // 2 + 1); b = np.array([half - .018, half + .004, half + .020]); c = np.linspace(half + .020, half + over, n_over + 1)[1:]; h = np.r_[a, b, c]; return np.r_[-h[::-1], h[1:]]

@lru_cache(maxsize=32)
def drape_cloth(w, d, over, z, variant, kind='box', steps=190, n_top=6, n_over=9, twist=0.0):
    """Simulated table cloth: returns (P (nu,nv,3), U, V material coordinates). w,d = table top size (w = diameter for 'cyl')."""
    r = np.random.default_rng(900 + variant); us = _ticks(w / 2, over, n_top, n_over); vs = _ticks(d / 2, over, n_top, n_over); U, Vv = np.meshgrid(us, vs, indexing='ij'); a = twist + float(r.uniform(-.035, .035)); ox, oy = r.uniform(-.010, .010, 2)
    X = np.stack([U * math.cos(a) - Vv * math.sin(a) + ox, U * math.sin(a) + Vv * math.cos(a) + oy, np.full_like(U, z + .006)], -1); nz = fbm(np.c_[U.ravel() * 5, Vv.ravel() * 5, np.full(U.size, variant * 3.3)], 2, 40 + variant).reshape(U.shape); X[..., 2] += nz * .012 * (np.maximum(np.abs(U) - w / 2, np.abs(Vv) - d / 2) > 0)
    ru = np.repeat(np.diff(us)[:, None], len(vs), 1); rv = np.repeat(np.diff(vs)[None], len(us), 0); half = np.array([w / 2 + .004, d / 2 + .004, .20]); c = np.array([0, 0, z - .20]); th = .003
    def collide(P, Xp):
        dd, g = _sdf_push(P, half, c, .020, kind); m = dd < th; P = P.copy(); P[m] += g[m] * (th - dd[m])[:, None]; top = m & (g[:, 2] > .7); P[top, :2] = Xp[top, :2]; sd = m & ~top; P[sd] = P[sd] + (Xp[sd] - P[sd]) * .35; lo = P[:, 2] < .02; P[lo, 2] = .02; return P
    gust = r.uniform(-1, 1, 3)
    def wind(XX, st): k = max(0.0, 1 - st / 90.0) * 1.6; return k * np.stack([np.sin(XX[:, 1] * 9 + st * .11 + gust[0] * 5), np.sin(XX[:, 0] * 8 + st * .13 + gust[1] * 5), np.zeros(len(XX))], 1)
    P = drape(X, ru, rv, steps=steps, iters=9, dt=1 / 50, collide=collide, damp=.035, bend=.42, shear=.30, wind=wind)
    for _ in range(3):      # soften numerical crumples of the hanging part
        Q = P.copy(); Q[1:-1, 1:-1] = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 4; Q[0, 1:-1] = (P[0, :-2] + P[0, 2:]) / 2; Q[-1, 1:-1] = (P[-1, :-2] + P[-1, 2:]) / 2; Q[1:-1, 0] = (P[:-2, 0] + P[2:, 0]) / 2; Q[1:-1, -1] = (P[:-2, -1] + P[2:, -1]) / 2
        k = np.clip((z - .008 - P[..., 2]) / .04, 0, 1)[..., None] * .55; P = P + (Q - P) * k
        dd, g = _sdf_push(P.reshape(-1, 3), half, c, .020, kind); m = dd < th * .6; q = P.reshape(-1, 3); q[m] += g[m] * (th * .6 - dd[m])[:, None]; P = q.reshape(P.shape)
    return P, U, Vv

def cloth_geo(P, U, Vv, z_top, tint, seed=0, wind=.35, hem=True, pattern=None):
    """FABRIC grid from a draped surface; wind mask grows below the table top; uv = material coordinates."""
    nu, nv = P.shape[:2]; h = np.clip((z_top - .02 - P[..., 2]) / .30, 0, 1); t = np.empty((nu, nv, 4)); n = fbm(P.reshape(-1, 3) / .16, 2, seed).reshape(nu, nv); t[..., :3] = np.asarray(tint[:3]) * (1 + .025 * n[..., None]); t[..., 3] = wind * h ** 1.3
    if pattern is not None: t[..., :3] = pattern(U, Vv, t[..., :3])
    if hem:
        for s in ((0, slice(None)), (-1, slice(None)), (slice(None), 0), (slice(None), -1)): t[s][..., :3] *= .95
    g = grid(P, 'FABRIC', np.clip(t, 0, 1), np.stack([U, Vv], -1)); nrm = face_normals(g.V[0], g.F[0])
    if nrm[(nu * nv) // 2 - nv // 2 if False else len(nrm) // 2, 2] < 0: g.F[0] = g.F[0][:, ::-1]; g.UV[0] = g.UV[0][:, ::-1]
    return g

# ------------------------------------------------------------------ tables
def cafe_table_round(seed=0, r=.35, h=.74, top='marble', cloth=None):
    """Bistro table: marble (or wood) top, cast-iron column with three scrolled legs. cloth = colour name to add a square draped cloth."""
    rng = rng_(seed); g = Geo(); c = jitter(rng, col('iron', .2), .12, .006); t = .022
    if cloth: r0, h0 = r, h; r, h = r - .11, h - .016
    if True:
        prof = cat([(0.0, 0)], [(r - .02, 0)], fillet([(r - .02, 0), (r, 0), (r, t), (r - .02, t)], [0, .008, .009, 0], 2)); prof = prof[1:]; ring = np.r_[prof, [[r * .74, t], [r * .44, t], [r * .14, t], [.0005, t]]] if top == 'marble' and not cloth else np.r_[prof, [[r * .5, t], [.0005, t]]]
        mt = 'CERAMIC' if top == 'marble' else 'WOOD'; base = col('marble', .08) if top == 'marble' else wood_tint(rng, 'oak')
        def tf(P, a, f):
            q = P.reshape(-1, 3); tt = np.tile(np.asarray(base, float), (len(q), 1))
            if top == 'marble':
                wv = np.c_[q[:, :2] * 5.5, np.full(len(q), seed * 2.1)]; w = fbm(wv + 1.6 * np.stack([fbm(wv * .7 + 3, 2, seed + 1)] * 3, 1), 3, seed); v = np.exp(-(w / .055) ** 2); tt[:, :3] = mixv(tt[:, :3], col('#a9a49d'), v * .45); tt[:, :3] *= (1 + .03 * fbm(wv * .5, 2, seed + 5))[:, None]
            return np.clip(tt, 0, 1).reshape(P.shape[:2] + (4,))
        g.merge(revolve(np.r_[[[r * .3, 0]], ring], mt, base, 48 if not cloth else 16, tintfn=tf), T(0, 0, h - t)); g.merge(revolve([(r - .012, -.004), (r - .006, -.004), (r - .004, .002)], 'IRON', c, 32), T(0, 0, h - t))
    ir = Geo(); z1 = h - t; ir.merge(revolve(cat([(.018, z1 - .050)], [(.060, z1 - .020)], [(.125, z1 - .010)], [(.128, z1 - .002)], [(.10, z1)]), 'IRON', c, 18))
    column = cat([(.030, .165)], arc((.042, .170), (.042, .196), .012, 2), [(.030, .200)], bez((.028, .208), (.052, .225), (.050, .275), (.026, .315), 4), arc((.031, .319), (.031, .333), .007, 2), [(.023, .337)], bez((.022, .345), (.020, .46), (.020, .52), (.024, h - .165), 3), arc((.034, h - .160), (.034, h - .142), .008, 2), [(.026, h - .138)], bez((.026, h - .132), (.044, h - .118), (.040, h - .092), (.024, h - .075), 3), [(.020, z1 - .045)]); ir.merge(revolve(column, 'IRON', c, 14))
    leg2 = cat(bez((.020, .225), (.10, .250), (.125, .085), (.235, .048), 9), bez((.235, .048), (.262, .040), (.285, .030), (.292, .010), 4)[1:]); P = in_plane(leg2, (0, 0, 0), (0, -1, 0), (0, 0, 1)); e = np.linspace(0, 1, len(P)); lg = along(P, rect_section(.040, .024, .006), 'IRON', c, up=(1, 0, 0), scale=np.c_[np.interp(e, [0, .3, .8, 1], [.62, .75, .70, .95]), np.interp(e, [0, .35, .8, 1], [1.5, 1.25, .85, .80])])
    vol = volute2((.112, .108), .042, 1.15, 1.2, 14); lg.merge(along(in_plane(vol, (0, 0, 0), (0, -1, 0), (0, 0, 1)), rect_section(.020, .008), 'IRON', c, up=(1, 0, 0))); lg.merge(revolve(cat([(.018, 0)], arc((.021, .002), (.021, .014), .005, 3), [(.012, .019)], [(.0005, .020)]), 'IRON', c, 10), T(0, -.292, 0)); ir.merge(around(lg, 3, TAU / 6 + float(rng.uniform(-.2, .2)))); g.merge(_age_iron(ir, seed))
    if cloth:
        var = int(seed) % 3; over = .20 if r0 < .37 else .22; Pc, U, V = drape_cloth(2 * r0, 2 * r0, over, h0, var, 'cyl', n_top=10, n_over=8); g.merge(cloth_geo(Pc, U, V, h0, jitter(rng, col(cloth), .03, .006), seed), Rz(float(rng.uniform(0, 1.5))))
    return g

def volute2(c, r, a0, turns, n=14, ccw=True, r1=.2):
    t = np.linspace(0, 1, n); rr = r * (1 - (1 - r1) * t ** .9); a = a0 + (1 if ccw else -1) * turns * TAU * t; return np.asarray(c, float) + np.c_[np.cos(a) * rr, np.sin(a) * rr]

def cafe_table_square(seed=0, w=.80, d=.80, h=.74, cloth=True, color='#f1eae0', leg='wood', over=.24, runner=None):
    """Trattoria table with tapered wooden legs; cloth=True adds a simulated linen cloth. color = cloth colour."""
    rng = rng_(seed); g = Geo(); wt = wood_tint(rng, ['oak', 'walnut', '#7a5738'][int(rng.integers(3))]); tt = .026; a, b = w / 2 - .078, d / 2 - .078
    if cloth: g.merge(prism(fillet(np.array([(-w / 2 + .055, -d / 2 + .055), (w / 2 - .055, -d / 2 + .055), (w / 2 - .055, d / 2 - .055), (-w / 2 + .055, d / 2 - .055)]), .09, 3, closed=True), h - .048, h - .020, 'WOOD', wt, .006))
    else:
        nb = 5; bw = d / nb
        for k in range(nb): g.merge(uv_rand(board(w, bw - .0015, tt, 'WOOD', jitter(rng, wt, .07, .01), .003), rng), T(0, -d / 2 + bw * (k + .5), h - tt / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = np.array([[sx * a, sy * b, h - tt - (.026 if cloth else 0)], [sx * a, sy * b, h - .13], [sx * (a + .012), sy * (b + .012), 0]]); lg = along(p, rect_section(.046, .046, .007), 'WOOD', wt, up=(0, 1, 0), scale=np.array([1, 1, .66]), tip=.003); g.merge(uv_rand(lg, rng))
    for sy in (-1, 1): g.merge(plank((-a, sy * b, h - tt - .045), (a, sy * b, h - tt - .045), .085, .020, 'WOOD', wt, (0, 1, 0), .003, rng))
    for sx in (-1, 1): g.merge(plank((sx * a, -b, h - tt - .045), (sx * a, b, h - tt - .045), .085, .020, 'WOOD', wt, (1, 0, 0), .003, rng))
    _age_wood(g, seed)
    if cloth:
        P, U, V = drape_cloth(w, d, over, h, int(seed) % 3); c = jitter(rng, hexc(color) if color.startswith('#') else col(color), .025, .006); g.merge(cloth_geo(P, U, V, h, c, seed))
    return g

def iron_folding_table(seed=0, r=.30, h=.72, color='#6e4331'):
    """Round folding bistro table: pressed sheet top with rolled rim, X legs in round iron."""
    rng = rng_(seed); g = Geo(); c = jitter(rng, col(color, .25), .10, .012); ic = jitter(rng, col('iron', .2), .12, .006); t = .010
    top = cat([(r * .3, -.004)], [(r - .020, -.004)], [(r - .012, -.016)], arc((r - .010, -.018), (r - .010, .004), .0115, 5), [(r - .020, .0055)], [(r - .034, .0025)], [(r * .55, .0020)], [(r * .28, .0022)], [(.0005, .0022)]); g.merge(revolve(top, 'IRON', c, 40), T(0, 0, h - .006)); g.merge(revolve([(r * .80, .004), (r * .815, .0046), (r * .83, .004)], 'IRON', mulc(c, .85), 36), T(0, 0, h - .006))
    ir = Geo(); s = .21
    for sx in (-1, 1):
        ir.merge(rod(fillet([(sx * .165, -.195, h - .016), (sx * .165, .225, .012)], 0), .0085, 'IRON', ic, 8)); ir.merge(rod([(sx * .145, .195, h - .016), (sx * .145, -.225, .012)], .0085, 'IRON', ic, 8))
        zc = h * .50; ir.merge(rod([(sx * .135, -.003, zc), (sx * .180, -.003, zc)], .0065, 'IRON', ic, 8, tip=.004))
    for y, x in ((.225, .165), (-.225, .145)): ir.merge(rod(fillet([(-x, y, .030), (-x, y * 1.02, .008), (x, y * 1.02, .008), (x, y, .030)], .018, 3), .0085, 'IRON', ic, 8))
    ir.merge(rod([(-.165, -.130, h * .85), (.165, -.130, h * .85)], .006, 'IRON', ic, 8)); ir.merge(rod([(-.145, .150, h * .84), (.145, .150, h * .84)], .006, 'IRON', ic, 8))
    for y in (-.195, .195): ir.merge(plank((-.19, y, h - .016), (.19, y, h - .016), .022, .006, 'IRON', ic, (0, 0, 1), .0015))
    g.merge(ir); return _age_iron(g, seed)

# ------------------------------------------------------------------ chairs
def bistro_chair(seed=0, tone=None):
    """Bentwood (Thonet) chair with woven cane seat. Front towards -Y."""
    rng = rng_(seed); g = Geo(); wt = wood_tint(rng, tone or ['walnut', '#70472d', '#4a3122'][int(rng.integers(3))], .08); W = 'WOOD'; zs = .452
    th = np.linspace(0, TAU, 30, endpoint=False); ring = np.c_[np.cos(th) * .200, np.sin(th) * .198, np.full(30, zs)]; g.merge(uv_rand(along(ring, rect_section(.034, .028, .009), W, wt, closed=True), rng))
    n = 24; a = np.linspace(0, TAU, n, endpoint=False); rr = np.array([.001, .06, .12, .19]); zz = zs + .010 - .007 * (1 - (rr / .19) ** 2); P = np.stack([np.cos(a)[:, None] * rr, np.sin(a)[:, None] * rr, np.broadcast_to(zz, (n, 4))], -1); ct = jitter(rng, col('#c9a468', .12), .05); uv = P[..., :2]
    def cane(P_): q = P_.reshape(-1, 3); return np.clip(np.c_[np.asarray(ct[:3]) * (1 + .07 * fbm(q / .03, 2, seed))[:, None], np.full(len(q), .15)], 0, 1).reshape(P_.shape[:2] + (4,))
    g.merge(grid(P, 'WICKER', cane(P), uv, closed_u=True, flip=True)); g.merge(grid(P - [0, 0, .006], 'WICKER', cane(P) * [.8, .8, .8, 1], uv, closed_u=True))
    half = [(.190, .222, .0), (.182, .205, .20), (.176, .186, .40), (.175, .182, .47), (.181, .205, .60), (.186, .240, .72), (.168, .264, .815), (.100, .276, .868)]; ctrl = half + [(0, .279, .884)] + [(-x, y, z) for x, y, z in half[::-1]]; p = catmull(ctrl, 3)[::1]; zv = p[:, 2]; rad = np.interp(zv, [0, .25, .46, .70, .88], [.0120, .0150, .0160, .0140, .0135]); g.merge(uv_rand(rod(p, rad, W, wt, 10, up=(0, 1, 0)), rng))
    hi = [(.098, .176, .455), (.102, .186, .52), (.112, .216, .64), (.096, .242, .735), (.052, .254, .780)]; ci = hi + [(0, .258, .792)] + [(-x, y, z) for x, y, z in hi[::-1]]; g.merge(uv_rand(rod(catmull(ci, 2), .0105, W, jitter(rng, wt, .04), 10, up=(0, 1, 0)), rng))
    for sx in (-1, 1):
        p = catmull([(sx * .150, -.140, zs), (sx * .158, -.150, .40), (sx * .170, -.170, .20), (sx * .186, -.196, 0)], 2); g.merge(uv_rand(rod(p, np.interp(p[:, 2], [0, .18, .40, .452], [.0125, .0165, .0190, .0150]), W, wt, 10), rng))
        br = catmull([(sx * .176, -.085, zs - .004), (sx * .172, -.140, .405), (sx * .165, -.166, .345)], 3); g.merge(rod(br, .0085, W, wt, 8))
    th = np.linspace(0, TAU, 24, endpoint=False); g.merge(along(np.c_[np.cos(th) * .166, np.sin(th) * .170 + .008, np.full(24, .232)], circle(.0090, 8), W, wt, closed=True)); return _age_wood(g, seed, 0, .16)

def weave(surf, nu, nv, amp, mat='WICKER', tint=WHITE, rng=None, dv=.06, back=True, closed_u=False, tints=None, gap=.12, round_=.5):
    """Over-under basket weave on a surface. surf(u,v)->(P,N) arrays with u,v in [0,1]; nu ribs, nv strips along u. Returns Geo."""
    g = Geo(); u = np.linspace(0, 1, nu + 1); ph = np.arange(nu + 1)
    for j in range(nv):
        s = np.where((ph + j) % 2 == 0, 1.0, -1.0); v0, v1 = (j + gap * .5) / nv, (j + 1 - gap * .5) / nv; vs = [v0, (v0 + v1) / 2, v1]; R = []
        for k, v in enumerate(vs): P, N = surf(u, np.full(nu + 1, v)); R.append(P + N * (amp * s * (1.0 if k == 1 else .55) + (amp * round_ if k == 1 else 0))[:, None])
        Q = np.stack(R, 1); c = tint if tints is None else tints[j % len(tints)]; c = c if rng is None else jitter(rng, c, dv, .01); cc = np.tile(np.asarray(c, float), (nu + 1, 3, 1)); cc[:, (0, 2), :3] *= .66; cc[:, :, :3] *= (1 + .13 * s)[:, None, None]; g.merge(grid(Q, mat, np.clip(cc, 0, 1), 'arc'))
        if back: P0, N0 = surf(u, np.full(nu + 1, v0)); P1, N1 = surf(u, np.full(nu + 1, v1)); b = np.stack([P0 + N0 * (amp * s * .55 - amp * .5)[:, None], P1 + N1 * (amp * s * .55 - amp * .5)[:, None]], 1); g.merge(grid(b, mat, mulc(c, .85), 'arc', flip=True))
    return g

def lattice(surf, n, asp, w, amp, mat='WICKER', tint=WHITE, rng=None, dv=.06, inside=None):
    """Open diagonal cane lattice on surf(u,v)->(P,N): two families of flat strips crossing over and under. n = cells along u, asp = height/width."""
    g = Geo(); m = n * asp; lim = n + m
    for fam in (0, 1):
        k = 0.5
        while k < lim:
            # family 0: n*u + m*v = k ; family 1: n*u - m*v = k - m
            f = (lambda t: (t / n, (k - t) / m)) if fam == 0 else (lambda t: (t / n, (t - k + m) / m)); lo = max(0.0, k - m); hi = min(float(n), k)
            if hi - lo > .3:
                ts = np.unique(np.round(np.r_[lo, np.arange(math.ceil(lo * 2 - 1e-6), math.floor(hi * 2 + 1e-6) + 1) / 2.0, hi], 5)); ts = ts[np.r_[True, np.diff(ts) > .12]]; u, v = f(ts); u, v = np.clip(u, 0, 1), np.clip(v, 0, 1)
                if inside is not None:
                    ok = inside(u, v)
                    if ok.sum() < 2: k += 1; continue
                    i0, i1 = np.where(ok)[0][[0, -1]]; ts, u, v = ts[i0:i1 + 1], u[i0:i1 + 1], v[i0:i1 + 1]
                P, N = surf(u, v); t = unit(np.gradient(P, axis=0)); sd = unit(np.cross(N, t)); sg = np.where(np.floor(ts + .01).astype(int) % 2 == (0 if fam == 0 else 1), 1.0, -1.0); P = P + N * (amp * sg)[:, None]; c = tint if rng is None else jitter(rng, tint, dv, .01); cc = np.tile(np.asarray(c, float), (len(P), 2, 1)); cc[..., :3] *= (1 + .10 * sg)[:, None, None]; Q = np.stack([P - sd * w / 2, P + sd * w / 2], 1)
                g.merge(grid(Q, mat, np.clip(cc, 0, 1), 'arc', flip=True)); g.merge(grid(Q - N[:, None] * .0012, mat, np.clip(cc * [.85, .85, .85, 1], 0, 1), 'arc'))
            k += 1
    return g

def wicker_chair(seed=0, tone='#b98a4e', accent=None):
    """Parisian rattan chair: bent cane frame, woven back and seat, arched braces. Front towards -Y."""
    rng = rng_(seed); g = Geo(); rt = jitter(rng, col(tone, .12), .07, .012); rd = mulc(rt, .72); W = 'WOOD'; zs = .450; sec = 10
    def node_r(p, r): L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return r * (1 + .05 * np.cos(L / .085 * TAU + seed))
    sec = 8
    half = [(.195, .232, .0), (.188, .214, .20), (.182, .196, .42), (.184, .205, .52), (.198, .240, .66), (.190, .270, .78), (.130, .290, .862)]; ctrl = half + [(0, .296, .890)] + [(-x, y, z) for x, y, z in half[::-1]]; p = catmull(ctrl, 3); g.merge(uv_rand(rod(p, node_r(p, .0135), W, rt, sec, up=(0, 1, 0)), rng))
    # seat frame: rounded trapezoid
    sf = fillet(np.array([(-.205, -.200), (.205, -.200), (.180, .190), (-.180, .190)]), [.075, .075, .05, .05], 3, closed=True); sp = np.c_[sf, np.full(len(sf), zs)]; g.merge(uv_rand(along(sp, circle(.0145, 7), W, rt, closed=True), rng))
    def seat(u, v): x = (u * 2 - 1); y = -.198 + .382 * v; hw = np.interp(y, [-.2, .19], [.200, .176]); e = 1 - np.clip((np.abs(v - .5) - .38) / .12, 0, 1) ** 2 * .16; xx = x * hw * e; zc = zs + .006 + .010 * (1 - x ** 2) * (1 - (2 * v - 1) ** 2); return np.c_[xx, y, zc], np.tile([0, 0, 1.0], (len(u), 1))
    tl = [rt, rt, rt] if accent is None else [rt, col(accent, .1), rt]; g.merge(weave(seat, 10, 14, .0040, tint=rt, rng=rng, back=False, tints=tl)); P = np.array([seat(np.linspace(0, 1, 5), np.full(5, v))[0] for v in np.linspace(0, 1, 4)]); g.merge(grid(P - [0, 0, .012], 'WICKER', mulc(rt, .8), 'arc'))
    # back panel inside the hoop
    za, zb = .520, .872; hz = np.array([h_[2] for h_ in half] + [.890]); hx = np.array([h_[0] for h_ in half] + [0.0]); hy = np.array([h_[1] for h_ in half] + [.296]); dense = catmull(np.c_[hx, hy, hz], 8)
    def back(u, v): z = za + (zb - za) * v; w = np.interp(z, dense[3:, 2], dense[3:, 0]) - .010; y = np.interp(z, dense[:, 2], dense[:, 1]); x = (u * 2 - 1) * w; y = y - .004 + .012 * (1 - (u * 2 - 1) ** 2); return np.c_[x, y, z], np.tile([0, -1.0, .15], (len(u), 1))
    tb = [rt, rt, rd, rt] if accent is None else [rt, rt, col(accent, .1), rt]; g.merge(lattice(back, 9, 1.0, .0095, .0017, tint=rt, rng=rng)); g.merge(rod(np.array([back(np.array([u]), np.array([0.0]))[0][0] for u in np.linspace(0, 1, 7)]), .0095, W, rt, 8, up=(0, 0, 1)))
    for sx in (-1, 1):
        p = catmull([(sx * .186, -.182, zs), (sx * .190, -.192, .25), (sx * .200, -.212, 0)], 2); g.merge(uv_rand(rod(p, node_r(p, .0140), W, rt, sec), rng))
        ar = catmull([(sx * .194, -.198, .16), (sx * .180, -.160, .36), (sx * .186, .0, .418), (sx * .182, .150, .36), (sx * .190, .218, .16)], 2); g.merge(rod(ar, .0085, W, rd, 7, up=(1, 0, 0), caps=False))
        for q, d in (((sx * .186, -.182, .425), (0, 0, 1)), ((sx * .184, .196, .455), (0, .1, 1))): g.merge(torus(.0165, .0040, 'WICKER', mulc(rt, 1.12), 0, 8, 4, 1.6), look_frame(q, d) @ Rx(-math.pi / 2))
    af = catmull([(-.197, -.206, .16), (-.150, -.200, .35), (0, -.198, .412), (.150, -.200, .35), (.197, -.206, .16)], 2); g.merge(rod(af, .0085, W, rd, 7, up=(0, 1, 0), caps=False)); ab = catmull([(-.190, .216, .16), (-.140, .205, .36), (0, .198, .415), (.140, .205, .36), (.190, .216, .16)], 2); g.merge(rod(ab, .0085, W, rd, 7, up=(0, 1, 0), caps=False))
    return _age_wood(g, seed, 0, .14, .4, .10)

def iron_folding_chair(seed=0, slat='wood', color=None):
    """Folding bistro chair: flat iron X frames, slatted seat and back. Front towards -Y."""
    rng = rng_(seed); g = Geo(); ic = jitter(rng, col('iron', .2), .12, .006); sc = wood_tint(rng, '#654632', .10) if slat == 'wood' else jitter(rng, col(color or 'deepgreen', .25), .08, .01); sm = 'WOOD' if slat == 'wood' else 'IRON'; X = .192; ir = Geo()
    for sx in (-1, 1):
        A = fillet(np.array([(sx * X, -.245, .0), (sx * X, -.222, .035), (sx * X, .095, .46), (sx * X, .190, .66), (sx * X, .232, .845)]), [0, .03, .10, .10, 0], 4); ir.merge(along(A, rect_section(.0065, .022, .0015), 'IRON', ic, up=(1, 0, 0), tip=.002))
        B = fillet(np.array([(sx * (X - .012), .250, .0), (sx * (X - .012), .228, .030), (sx * (X - .012), -.165, .438)]), [0, .03, 0], 3); ir.merge(along(B, rect_section(.0065, .020, .0015), 'IRON', ic, up=(1, 0, 0), tip=.002))
        S = np.array([(sx * (X - .006), -.185, .442), (sx * (X - .006), .165, .446)]); ir.merge(along(S, rect_section(.0060, .022, .0015), 'IRON', ic, up=(1, 0, 0), tip=.002))
        for y, z in ((.005, .262), (-.150, .436), (.092, .450)): ir.merge(rod([(sx * (X - .020), y, z), (sx * (X + .010), y, z)], .006, 'IRON', ic, 8, tip=.003))
    for y, z, w in ((-.232, .018, X), (.238, .016, X - .012), (.215, .770, X)): ir.merge(rod([(-w, y, z), (w, y, z)], .0060, 'IRON', ic, 8))
    g.merge(ir); nS = 7
    for k in range(nS): y = -.180 + .350 * k / (nS - 1); g.merge(plank((-X - .010, y, .459), (X + .010, y, .459 + .002 * (k % 2)), .042, .013, sm, jitter(rng, sc, .06, .008), (0, 0, 1), .003, rng, 1, round_=.0045))
    for z, y, hw in ((.800, .214, .040), (.725, .199, .040), (.650, .179, .036)):
        u = np.linspace(-1, 1, 7); p = np.c_[u * (X + .004), y - .012 + .020 * (1 - u ** 2), np.full(7, z)]; s = along(p, rect_section(hw, .011, .003), sm, jitter(rng, sc, .06, .008), up=(0, .22, 1), tip=.002); g.merge(uv_rand(s, rng))
    return _age_iron(g, seed, 0, .18) if slat != 'wood' else age(g, seed, .10, wl=.15, z0=0, z1=.18, dirt=.5, dark=.18, wear=.20, crev=.25, base=.15, stain=col('#5b4a3a'))

def stacked_chairs(seed=0, n=3):
    """n rattan chairs stacked."""
    rng = rng_(seed); g = Geo()
    for k in range(n): g.merge(wicker_chair(seed * 7 + k), T(float(rng.uniform(-.008, .008)), -.050 * k, .125 * k) @ Rx(.045 * min(k, 3)) @ Rz(float(rng.uniform(-.02, .02))))
    return g

# ------------------------------------------------------------------ benches
def bench_wood_iron(seed=0, L=1.55, color=None):
    """Park bench: cast-iron scrolled ends and wooden slats. Front towards -Y."""
    rng = rng_(seed); g = Geo(); ic = jitter(rng, col('iron_g', .25), .10, .008); sc = wood_tint(rng, '#7d5b40', .06) if color is None else jitter(rng, col(color, .3), .06, .01); sm = 'WOOD' if color is None else 'WOODPAINT'; ir = Geo()
    seatc = fillet(np.array([(-.225, .415), (-.205, .450), (.10, .420), (.195, .50), (.300, .86)]), [0, .03, .14, .14, 0], 4)
    for x in (-L / 2 + .10, L / 2 - .10):
        F = lambda p: in_plane(p, (x, 0, 0), (0, 1, 0), (0, 0, 1)); sec = rect_section(.044, .020)
        ir.merge(along(F(seatc), sec, 'IRON', ic, up=(1, 0, 0), tip=.004)); fl = np.r_[volute2((-.200, .059), .045, -2.9, -1.1, 14)[::-1], bez((-.2437, .0485), (-.262, .16), (-.160, .25), (-.175, .425), 8)[1:]]; ir.merge(along(F(fl), rect_section(.040, .020), 'IRON', ic, up=(1, 0, 0)))
        rl = np.r_[volute2((.255, .057), .042, -.2, 1.1, 14)[::-1], bez((.2962, .0487), (.300, .15), (.130, .25), (.150, .440), 8)[1:]]; ir.merge(along(F(rl), rect_section(.040, .020), 'IRON', ic, up=(1, 0, 0)))
        st = np.r_[volute2((-.128, .262), .045, 3.4, -1.2, 14, True)[::-1], bez((-.1715, .2505), (-.15, .165), (.13, .165), (.1585, .2505), 8)[1:], volute2((.115, .262), .045, -.25, 1.2, 14)[1:]]; ir.merge(along(F(st), rect_section(.028, .010), 'IRON', ic, up=(1, 0, 0)))
        arm = np.r_[volute2((-.185, .615), .040, -1.2, -1.3, 14)[::-1], bez((-.170, .578), (-.10, .690), (.10, .655), (.222, .640), 8)[1:]]; ir.merge(along(F(arm), rect_section(.046, .016, .004), 'IRON', ic, up=(1, 0, 0))); ar2 = bez((-.185, .440), (-.215, .50), (-.150, .55), (-.170, .600), 6); ir.merge(along(F(ar2), rect_section(.036, .014), 'IRON', ic, up=(1, 0, 0)))
        for y in (-.215, .268): ir.merge(rbox(.062, .085, .016, .005, 'IRON', ic, (x, y, .008)))
        for q in ((-.168, .435), (.150, .435)): ir.merge(revolve(cat([(.016, 0)], arc((.016, .002), (.004, .010), .003, 2), [(.0005, .011)]), 'IRON', ic, 8), T(x + (.010 if x > 0 else -.010), q[0], q[1]) @ Ry(math.pi / 2 if x > 0 else -math.pi / 2))
    g.merge(_age_iron(ir, seed, 0, .2)); wd = Geo(); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(seatc, axis=0), axis=1))]; tot = d[-1]
    for s0 in [.035, .105, .175, .245, .315] + [.50, .575, .650, .725, .795]:
        if s0 > tot - .02: continue
        i = min(np.searchsorted(d, s0), len(seatc) - 1); tg = unit(seatc[i] - seatc[i - 1]); q = seatc[i - 1] + tg * (s0 - d[i - 1]); nr = np.array([-tg[1], tg[0]]); nr = nr if nr[1] > 0 or nr[0] < 0 else -nr; c_ = q + nr * .027; y, z = c_; wd.merge(plank((-L / 2, y, z), (L / 2, y, z), .060, .026, sm, jitter(rng, sc, .07, .010), (0, nr[0], nr[1]), .004, rng, 2, round_=.007))
        for x in (-L / 2 + .10, L / 2 - .10): wd.merge(revolve([(.007, 0), (.0055, .0025), (.0005, .0032)], 'IRON', mulc(ic, 1.3), 8), frame((x, c_[0] + nr[0] * .0128, c_[1] + nr[1] * .0128), (1, 0, 0), (0, -nr[1], nr[0]) if False else tuple(np.cross((0, nr[0], nr[1]), (1, 0, 0))), (0, nr[0], nr[1])))
    age(wd, seed + 1, .10, wl=.3, z0=.35, z1=.50, dirt=.3, dark=.08, wear=.16, base=.18, stain=col('#8a8172')); return g.merge(wd)

def bench_stone(seed=0, L=1.45):
    """Travertine bench on two scrolled supports."""
    rng = rng_(seed); c = col('travertine', .2); g = Geo(); sd = int(rng.integers(1e6)); slab = rbox(L, .44, .085, .022, 'STONE', jitter(rng, mulc(c, 1.02), .04), (0, 0, .430), h=1, sub=(8, 2, 1), fn=lambda P: wobble(P, .006, .22, sd) - np.c_[np.zeros((len(P), 2)), .010 * np.exp(-(P[:, 0] / .45) ** 2) * (P[:, 2] > .44) * np.exp(-(P[:, 1] / .15) ** 2)]); g.merge(slab)
    half = cat([(.0, 0)], [(.185, 0)], [(.185, .048)], [(.165, .060)], bez((.160, .064), (.075, .085), (.085, .190), (.120, .235), 6), bez((.120, .235), (.150, .270), (.185, .275), (.188, .315), 4), [(.188, .345)], [(.172, .352)], [(.172, .388)], [(0, .388)]); pr = np.r_[half, (half[1:-1] * [-1, 1])[::-1]]; sup = extrude(pr, .16, 'STONE', c, .010); uvs = Geo().merge(sup, Rz(math.pi / 2))
    for x in (-L * .31, L * .31):
        g.merge(uv_rand(Geo().merge(uvs, None, mul=np.full(3, 1 + rng.uniform(-.06, .06))), rng), T(x, 0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): sp = volute2((sy * .118, .305), .040, -.4 if sy > 0 else math.pi + .4, 1.4, 16, sy > 0, .12); g.merge(along(in_plane(sp, (x + sx * .080, 0, 0), (0, 1, 0), (0, 0, 1)), rect_section(.012, .014), 'STONE', mulc(c, .96), up=(1, 0, 0)))
    return age(g, seed, .07, wl=.35, z0=0, z1=.22, dirt=.7, dark=.30, wear=.12, crev=.25, base=.15, stain=col('#5f5948'))
