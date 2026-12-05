# -*- coding: utf-8 -*-
"""Hero prop: round travertine fountain (octagonal steps, moulded basin, acanthus baluster, two shell bowls, pine cone)."""
from .props_util import *

BASE = col('travertine')

def _travertine(P, N, t, seed=0, drip=0.0, zt=None, zb=None, wl_water=None, amt=1.0):
    """Weathering of the stone: warm/grey clouds, old dark patches, drips under edges, algae at the water line, dust on top, worn light rims."""
    n1 = fbm(P / .95 + 1.7, 3, seed); n2 = fbm(P / .24 + 5.1, 3, seed + 3); n3 = fbm(P / .075, 2, seed + 7)
    c = t[:, :3] * (1 + amt * (.07 * n1 + .06 * n2 + .05 * n3))[:, None]; up = np.clip(N[:, 2], 0, 1); dn = np.clip(-N[:, 2], 0, 1)
    c = mixv(c, col('#c9a06a'), np.clip(n1 * .50 + n3 * .15, 0, .26) * amt); c = mixv(c, col('#a9a195'), np.clip(-n1 * .5 - n2 * .25 + .04, 0, .42) * amt)
    old = smooth(.04, .30, n2 + .25 * n1) * amt * (1 - .5 * up); c = mixv(c, col('#867a67'), old * .50); a = np.maximum(t[:, 3], np.clip(.10 + .22 * n2 + old * .35, 0, .6)); c = c * (1 + .05 * up - .16 * dn)[:, None]
    if drip > 0:
        ang = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); q = np.c_[ang * np.maximum(r, .4) / .15, P[:, 2] / .9, np.full(len(P), seed * 1.7)]
        s = fbm(q, 3, seed + 11); top = 1.0 if zt is None else smooth(zb, zt, P[:, 2]); k = smooth(-.05, .32, s) * (.40 + .60 * top) * (1 - up) * drip
        c = mixv(c, col('#655c4e'), k * .62); a = np.maximum(a, k * .85)
        k2 = smooth(.12, .45, fbm(q * np.array([.6, 1, 1]) + 31, 2, seed + 13)) * (1 - up) * drip; c = mixv(c, col('#efe6d4'), k2 * .38)
    if wl_water is not None:
        for zw in wl_water:
            k = np.exp(-((P[:, 2] - zw - .012 - .012 * n2) / .030) ** 2); c = mixv(c, col('#6f7a58'), k * .50 * np.clip(.7 + n2, .2, 1)); a = np.maximum(a, k * .75)
    t[:, :3] = np.clip(c, 0, 1); t[:, 3] = np.clip(a, 0, 1); return t

def stone_tone(rng, c, k=1.0):
    """Block to block difference: some greyer, some warmer, some lighter."""
    b = mixc(c, col('#b9b3a6'), float(np.clip(rng.normal(.12, .22), 0, .55)) * k); b = mixc(b, col('#cfae80'), float(np.clip(rng.normal(.0, .14), 0, .26)) * k); return mulc(jitter(rng, b, .06 * k, .008), 1.0)[:3] + (.15,)

def _angles(n, joints, w):
    """Regular sampling + 3 samples per joint (V groove)."""
    a = np.linspace(0, TAU, n, endpoint=False); j = np.mod(np.asarray(joints), TAU); d = np.abs((a[:, None] - j[None] + math.pi) % TAU - math.pi).min(1)
    a = a[d > w * 1.6]; return np.sort(np.mod(np.r_[a, j - w, j, j + w], TAU))

def _groove(joints, w, depth):
    j = np.mod(np.asarray(joints), TAU)
    def f(A, R, Z): d = np.abs((A[..., None] - j + math.pi) % TAU - math.pi).min(-1); return R - depth * np.clip(1 - d / w, 0, 1), Z
    return f

def _side_block(prof, xl, xr, n, ch, tint, fn=None):
    """Block of an octagon side in the side frame (outwards = -Y): prof closed (y outwards, z) ccw; xl(y), xr(y) end planes."""
    pr = np.asarray(prof, float); e0 = unit(pr - np.roll(pr, 1, 0)); e1 = unit(np.roll(pr, -1, 0) - pr); s = e0 + e1; nn = unit(np.stack([s[:, 1], -s[:, 0]], 1)); ins = pr - nn * ch
    t = np.r_[0, np.linspace(0, 1, n + 1), 1]; R = np.empty((n + 3, len(pr), 3))
    for i, u in enumerate(t):
        e = i in (0, n + 2); q = ins if e else pr; l, r = xl(q[:, 0]), xr(q[:, 0]); l2, r2 = l + ch, r - ch; x = (l if i == 0 else r) if e else l2 + (r2 - l2) * u; R[i] = np.c_[x, -q[:, 0], q[:, 1]]
    if fn is not None: R = fn(R.reshape(-1, 3)).reshape(R.shape)
    td = mulc(tint, .55)[:3] + (.6,); tt = np.broadcast_to(np.asarray(tint, float), (n + 3, len(pr), 4)).copy(); tt[0] = tt[-1] = td
    g = grid(R, 'STONE', tt, 'arc', closed_v=True); uv_swap(g); f = earclip(pr); g.add(R[0], f, 'STONE', td); g.add(R[-1], f[:, ::-1], 'STONE', td); return g

def _octa_step(rng, ap_out, ap_in, z0, z1, blocks, kind, seed):
    g = Geo(); t8 = math.tan(math.pi / 8); gap = .0018; h = z1 - z0
    if kind == 'round': prof = fillet(np.array([(ap_in, z0), (ap_out - .004, z0), (ap_out, z1), (ap_in, z1)]), [0, 0, .026, 0], 3, closed=True)
    else:
        prof = cat([(ap_in, z0)], [(ap_out - .046, z0)], [(ap_out - .046, z0 + h * .36)], arc((ap_out - .046, z0 + h * .36), (ap_out - .012, z0 + h * .56), -.012, 3), [(ap_out - .010, z0 + h * .60)],
                   arc((ap_out - .010, z0 + h * .62), (ap_out - .012, z1 - .004), .020, 4), [(ap_out - .034, z1)], [(ap_in, z1)])
    for k in range(8):
        xs = np.linspace(-1, 1, blocks + 1); xs[1:-1] += rng.uniform(-.10, .10, blocks - 1)
        for b in range(blocks):
            x0, x1 = xs[b] * ap_out * t8, xs[b + 1] * ap_out * t8
            xl = (lambda y: -y * t8 + gap) if b == 0 else (lambda y, v=x0: np.full(len(y), v + gap)); xr = (lambda y: y * t8 - gap) if b == blocks - 1 else (lambda y, v=x1: np.full(len(y), v - gap))
            dz = float(rng.uniform(-.004, .003)); dy = float(rng.uniform(-.004, .004)); tilt = float(rng.uniform(-.004, .004)); sd = int(rng.integers(1e6))
            def fn(P, dz=dz, dy=dy, tilt=tilt, sd=sd):
                q = wobble(P, .0040, .20, sd); w = np.clip((P[:, 2] - z0) / h, 0, 1); q[:, 2] += (dz + tilt * P[:, 0]) * w; q[:, 1] -= dy; return q
            bl = _side_block(prof, xl, xr, 4 if blocks < 3 else 3, .007, stone_tone(rng, mulc(BASE, .95)), fn); uv_rand(bl, rng); g.merge(bl, Rz(TAU * k / 8))
    def hidden(c, n): rad = c[:, :2] / np.maximum(np.linalg.norm(c[:, :2], axis=1), 1e-6)[:, None]; return (n[:, 2] < -.9) | ((n[:, :2] * rad).sum(1) < -.9)
    g = cull(g, hidden); core = polylathe([(ap_out - .06, z0), (ap_out - .055, z1 - .012), (ap_in - .02, z1 - .010)], polygon(8), 'STONE', mulc(BASE, .42)); return g.merge(core)

# ------------------------------------------------------------------ bowls
def _lobes(n, per=6):
    """Angles with dense sampling at the valleys; returns (angles, x in [-1,1] inside the lobe)."""
    x = np.array([-1, -.80, -.40, 0, .40, .80]) if per == 6 else np.array([-1, -.72, -.24, .24, .72]); a = (np.arange(n)[:, None] + (x[None] + 1) / 2) * TAU / n; return a.ravel(), np.tile(x, n)

def shell_bowl(R, z_rim, z_stem, r_stem, n, gad=.04, per=6, rim_w=.02, rim_z=.014):
    """Scalloped stone bowl: gadrooned body, bead, cove, wavy rolled lip, shell-fluted inside."""
    a, x = _lobes(n, per); lobe = (1 - np.abs(x) ** 2.2)[:, None]; H = z_rim - z_stem; q = lambda r, h: (R * r, z_stem + H * h)
    body = bez((r_stem, z_stem), q(.46, -.04), q(.82, .08), q(.855, .58), 8); bead = cat([q(.838, .600)], arc(q(.840, .605), q(.842, .690), R * .022, 3), [q(.838, .700)])
    cove = arc(q(.842, .705), q(.950, .835), -R * .016, 3); lip = arc(q(.958, .840), q(.945, .995), R * .038, 5); ins = cat([q(.895, .955)], bez(q(.895, .955), q(.85, .66), q(.62, .44), q(.16, .38), 5))
    pr = cat(body, bead, cove, lip, ins); nb = len(body); nl = len(cat(body, bead, cove, lip)) - 1; ks = np.arange(len(pr))
    fg = np.where(ks < nb, np.sin(np.pi * np.clip(ks / (nb - 1.0), 0, 1) ** .8) ** .55, 0); fg[nb - 1] = .45
    fw = np.where(ks < nb, 0, np.where(ks <= nl, smooth(nb + 2, nl - 3, ks), np.clip(1 - (ks - nl) / 5.0, 0, 1))); fi = np.where(ks > nl, np.clip(1 - (ks - nl - 1) / 5.0, 0, 1), 0)
    nn = profile_normals(pr); am = gad * (lobe - .60) * fg[None]
    def disp(A, Rr, Z): return Rr + am * nn[None, :, 0] + rim_w * (lobe - .55) * fw[None], Z + am * nn[None, :, 1] - rim_z * (lobe - .45) * fw[None] - .010 * (R / .85) * lobe * fi[None]
    g = revolve(pr, 'STONE', BASE, angles=a, disp=disp, ref=R * .8); return g.merge(torus(r_stem * 1.06, .018 * (R / .85) ** .5, 'STONE', BASE, z_stem + .004, 36, 8))

def pinecone(z0, h, r, rows=9, per=11):
    """Carved pine cone with overlapping scales, around Z."""
    g = Geo(); prof = lambda t: r * np.sin(np.pi * np.clip(t * .86 + .10, 0, 1)) ** .75 * (1 - .22 * t); t = np.linspace(0, 1, 12); g.merge(revolve(np.c_[np.maximum(prof(t) * .93, .004), z0 + h * t], 'STONE', mulc(BASE, .9), 20))
    for i in range(rows):
        u = .03 + .90 * (i / (rows - 1)) ** .95; rr = prof(u) * .93; n = max(per if i < rows - 3 else per - 2 * (i - rows + 4), 5); w = TAU * rr / n * .60; hh = h / rows * (1.75 if i < rows - 1 else 1.4); du = .02
        tilt = math.atan((prof(min(u + du, 1)) - prof(max(u - du, 0))) / (2 * du * h)); s = scale_leaf(w, hh, max(.018 * r / .13, w * .42), 'STONE', BASE)
        for k in range(n): g.merge(s, Rz(TAU * (k + .5 * (i % 2)) / n - math.pi / 2) @ T(0, rr, z0 + h * u - hh * .18) @ Rx(-tilt))
    return g.merge(sphere(r * .17, 'STONE', BASE, 1, (1, 1, 1.3), (0, 0, z0 + h)))

def baluster_leaves(g, n, prof, z0, z1, width, lobes, depth, curl, a0=0.0, out=.004, nu=None):
    """Ring of acanthus leaves laid on a revolved profile (r(z) sampled by np.interp)."""
    z = np.linspace(z0, z1, 9); r = np.interp(z, prof[:, 1], prof[:, 0]) + out; dr = np.gradient(r, z); c = np.c_[np.zeros(9), r, z]; nn = unit(np.c_[np.zeros(9), np.ones(9), -dr]); c[-1] += nn[-1] * curl * .35; c[-2] += nn[-2] * curl * .10
    return around(carved_leaf(c, nn, width, 'STONE', BASE, lobes=lobes, depth=depth, thick=depth * .8, curl=curl, nu=nu, cup=width ** 2 / 2 / max(r[3], .05) * 1.0), n, a0, g)

def _basin(rng, seed):
    J = 12; jw = np.linspace(0, TAU, J, endpoint=False); zB = .262; joints = jw + TAU / J / 2 + .07; pj = jw + .02; w = .006 / 2.0
    pl = cat([(2.155, zB)], [(2.155, zB + .040)], fillet([(2.155, zB + .040), (2.155, zB + .052), (2.140, zB + .054)], .008, 2)[1:], arc((2.136, zB + .056), (2.112, zB + .104), .026, 4), [(2.078, zB + .108)], [(2.078, zB + .120)],
             arc((2.074, zB + .122), (2.008, zB + .166), -.016, 4), [(1.994, zB + .172)])
    wz = np.linspace(zB + .172, .622, 6); tones = np.array([stone_tone(rng, mulc(BASE, .90)) for _ in range(J)]); tp = np.array([stone_tone(rng, mulc(BASE, .95)) for _ in range(J)]); js = np.sort(np.mod(joints, TAU)); ps = np.sort(np.mod(pj, TAU))
    def wallt(P, a, t): return np.broadcast_to(tones[np.searchsorted(js, np.mod(a, TAU)) % J][:, None], P.shape[:2] + (4,)).copy()
    def plt(P, a, t): return np.broadcast_to(tp[np.searchsorted(ps, np.mod(a, TAU)) % J][:, None], P.shape[:2] + (4,)).copy()
    g = revolve(pl, 'STONE', BASE, angles=_angles(64, pj, w), disp=_groove(pj, w, .006), ref=2.0, tintfn=plt)
    g.merge(uv_shift(revolve(np.c_[1.988 - .010 * smooth(zB + .17, .622, wz), wz], 'STONE', BASE, angles=_angles(120, joints, w), disp=_groove(joints, w, .005), ref=2.0, tintfn=wallt), .3, 0))
    cop = cat([(1.735, .620)], [(1.976, .620)], arc((1.980, .624), (2.046, .668), -.016, 3), [(2.056, .672)], [(2.056, .682)], arc((2.066, .686), (2.060, .756), .036, 5), [(2.030, .7665)], [(1.80, .7690)],
              fillet([(1.80, .769), (1.682, .764), (1.674, .690)], [0, .030, 0], 3)[1:], [(1.684, .650)], [(1.735, .640)])
    gap = .0012 / 1.9
    for k in range(J):
        dz = float(rng.uniform(-.003, .003)); dr = float(rng.uniform(-.004, .004)); sd = int(rng.integers(1e6))
        def fn(P, dz=dz, dr=dr, sd=sd):
            q = wobble(P, .0035, .28, sd); r = np.hypot(P[:, 0], P[:, 1]); k_ = np.clip((P[:, 2] - .62) / .06, 0, 1); q[:, :2] *= (1 + dr * k_ / r)[:, None]; q[:, 2] += dz * k_; return q
        g.merge(uv_rand(arc_block(cop, jw[k] + gap, jw[k] + TAU / J - gap, 'STONE', stone_tone(rng, mulc(BASE, 1.03)), 4, .006, fn, ref=1.9), rng))
    g.merge(revolve([(1.97, .612), (1.75, .616)], 'STONE', mulc(BASE, .4), 48)); retint(g, lambda P, N, t: _travertine(P, N, t, seed + 4, 1.0, .64, .26))
    return age(g, seed + 1, 0, z0=.25, z1=.44, dirt=.60, dark=.26, stain=col('#625947'), hue=0, wear=.13, crev=.30)

def _pedestal(seed, R1, Z1, R2, Z2):
    ped = Geo()
    foot = cat([(.46, .30)], fillet([(.46, .30), (.46, .598), (.435, .612)], [0, .02, 0], 2)[1:], [(.435, .632)], arc((.426, .636), (.420, .700), .032, 5), [(.390, .704)], [(.386, .716)], arc((.380, .718), (.322, .764), -.018, 4), [(.318, .768)],
               [(.318, .776)], arc((.314, .779), (.308, .822), .021, 4), [(.280, .826)], [(.276, .834)], ogee((.268, .836), (.196, .872), 4, 1), [(.186, .880)])
    ped.merge(revolve(foot, 'STONE', BASE, 48, ref=.4)); bul = cat([(.186, .880)], bez((.186, .880), (.270, .884), (.335, .945), (.312, 1.020), 6), bez((.312, 1.020), (.290, 1.090), (.150, 1.100), (.132, 1.200), 7)); N = 16
    def flut(A, R, Z): x = (A * N / TAU) % 1 * 2 - 1; return R + .011 * ((1 - np.abs(x) ** 2) - .6) * smooth(.88, .93, Z) * smooth(1.20, 1.16, Z), Z
    ped.merge(revolve(bul, 'STONE', mulc(BASE, .95), N * 5, disp=flut, ref=.3)); baluster_leaves(ped, 8, bul, .886, 1.150, .085, 3, .018, .022, TAU / 16, .001, nu=12); baluster_leaves(ped, 8, bul, .884, 1.120, .118, 3, .026, .045, 0, .008, nu=14)
    neck = cat([(.132, 1.198)], [(.132, 1.204)], arc((.140, 1.208), (.140, 1.242), .019, 4), [(.128, 1.246)], [(.126, 1.254)], arc((.126, 1.256), (.168, 1.288), -.012, 3), [(.180, 1.292)], [(.180, 1.302)], [(.15, 1.308)]); ped.merge(revolve(neck, 'STONE', BASE, 36, ref=.25))
    ped.merge(shell_bowl(R1, Z1, 1.298, .168, 16, gad=.046, rim_w=.024, rim_z=.015)); ped.merge(shell_bowl(R2, Z2, 2.092, .100, 12, gad=.026, per=5, rim_w=.016, rim_z=.011))
    b0 = cat([(.20, 1.40)], [(.20, 1.462)], arc((.196, 1.468), (.190, 1.514), .020, 4), [(.160, 1.518)], [(.156, 1.528)], arc((.154, 1.532), (.112, 1.568), -.013, 3), [(.112, 1.576)], arc((.114, 1.579), (.112, 1.606), .014, 3), [(.094, 1.610)]); ped.merge(revolve(b0, 'STONE', BASE, 32, ref=.2))
    v2 = cat([(.092, 1.608)], bez((.092, 1.608), (.142, 1.616), (.182, 1.667), (.172, 1.717), 5), bez((.172, 1.717), (.158, 1.792), (.080, 1.802), (.072, 1.946), 7)); M = 14
    def flut2(A, R, Z): x = (A * M / TAU) % 1 * 2 - 1; return R + .008 * ((1 - np.abs(x) ** 2) - .6) * smooth(1.607, 1.64, Z) * smooth(1.946, 1.90, Z), Z
    ped.merge(revolve(v2, 'STONE', mulc(BASE, .97), M * 4, disp=flut2, ref=.16)); baluster_leaves(ped, 7, v2, 1.614, 1.756, .074, 3, .010, .022, 0, .005, nu=13)
    n2 = cat([(.070, 1.944)], arc((.076, 1.948), (.076, 1.976), .014, 4), [(.066, 1.980)], [(.064, 1.992)], [(.066, 2.010)], arc((.066, 2.010), (.096, 2.062), -.010, 3), arc((.102, 2.066), (.104, 2.090), .010, 3), [(.08, 2.102)]); ped.merge(revolve(n2, 'STONE', BASE, 32, ref=.15))
    dz = -.030; f0 = cat([(.115, 2.180)], [(.115, 2.262)], arc((.112, 2.268), (.104, 2.300), .014, 4), [(.080, 2.304)], arc((.078, 2.308), (.054, 2.350), -.012, 3), [(.054, 2.372)], arc((.060, 2.376), (.060, 2.400), .012, 4), [(.046, 2.404)],
             bez((.046, 2.406), (.060, 2.420), (.118, 2.420), (.124, 2.470), 5), [(.100, 2.474)]) + [0, dz]; ped.merge(revolve(f0, 'STONE', BASE, 32, ref=.15))
    cy = np.array([(.052, 2.40), (.10, 2.43), (.128, 2.475), (.140, 2.53)]) + [0, dz]; baluster_leaves(ped, 8, cy, 2.405 + dz, 2.525 + dz, .050, 2, .008, .020, 0, .004, nu=10); ped.merge(pinecone(2.450 + dz, .440, .132))
    retint(ped, lambda P, N_, t: _travertine(P, N_, t, seed + 6, .80, 2.4, .9, (.615, 1.485, 2.225))); age(ped, seed + 2, 0, z0=.55, z1=.75, dirt=.5, dark=.16, stain=col('#5c6148'), hue=0, wear=.10, crev=.42)
    def under(P, N_, t):      # wet darker stone under the lips where water runs
        r = np.hypot(P[:, 0], P[:, 1]); k = np.maximum(smooth(.60, .80, r) * smooth(1.30, 1.42, P[:, 2]) * smooth(1.55, 1.50, P[:, 2]), smooth(.33, .42, r) * smooth(2.10, 2.16, P[:, 2])) * np.clip(1 - N_[:, 2] * 1.5, 0, 1)
        k = k * np.clip(.55 + fbm(P / .12, 2, seed + 21), 0, 1); t[:, :3] = mixv(t[:, :3], col('#7c7b62'), k * .48); t[:, 3] = np.maximum(t[:, 3], k * .7); return t
    return retint(ped, under)

def fountain(seed=1):
    """Travertine fountain, total diameter 5.6 m, height 2.9 m.
    Returns dict(static=Geo, water=[Geo basin, mid, upper], streams=[{points,width,kind}], lights=[...], impacts=[(x,y,z,r)], meta)."""
    rng = rng_(seed); st = Geo(); Z1, R1, Z2, R2 = 1.520, .850, 2.258, .450; W0, W1, W2 = .615, 1.485, 2.225
    steps = Geo().merge(_octa_step(rng, 2.587, 2.20, 0.0, .130, 3, 'round', seed)).merge(_octa_step(rng, 2.285, 1.94, .118, .268, 2, 'nose', seed + 1))
    retint(steps, lambda P, N, t: _travertine(P, N, t, seed + 2, .35, .26, 0.0)); age(steps, seed, .0, z0=0.0, z1=.10, dirt=.75, dark=.34, stain=col('#5d5646'), hue=0, wear=.16, crev=.2); st.merge(steps); st.merge(_basin(rng, seed))
    inner = revolve(cat([(.30, .318)], [(.7, .315)], [(1.1, .312)], fillet([(1.1, .312), (1.715, .305), (1.730, .640)], [0, .06, 0], 3)[1:]), 'STONE', col('#b3bba9'), 48, flip=True, ref=1.0)
    def fi(P, N, t):
        t = _travertine(P, N, t, seed + 5); t[:, :3] = mixv(t[:, :3], col('#86aeb0'), smooth(.66, .40, P[:, 2]) * .60); t[:, :3] = mixv(t[:, :3], col('#5f6b4c'), np.exp(-((P[:, 2] - W0) / .03) ** 2) * .5); t[:, 3] = np.maximum(t[:, 3], .35); return t
    st.merge(retint(inner, fi)); st.merge(_pedestal(seed, R1, Z1, R2, Z2))
    # underwater lamps (brass pucks)
    lights = []; pk = revolve(cat([(.060, .305)], [(.060, .330)], fillet([(.060, .330), (.058, .342), (.040, .344)], .006, 2), [(.036, .340)]), 'BRASS', col('#4d4a36', .6), 16); lens = disc(.036, 'LAMP', col('warm', .30), 14, .345)
    for k in range(6):
        an = TAU * k / 6 + .26; x, y = math.cos(an) * .80, math.sin(an) * .80; st.merge(pk, T(x, y, 0)); st.merge(lens, T(x, y, 0)); lights.append(light((x * .86, y * .86, .40), 14, (1, .78, .50), .10))
    for k in range(3): an = TAU * k / 3 + .4; lights.append(light((math.cos(an) * .45, math.sin(an) * .45, 1.44), 5, (1, .80, .54), .05))
    lights.append(light((.2, .1, 2.205), 2.5, (1, .82, .58), .04))
    # falling water
    GR = 9.81; streams = []; impacts = []
    def fall(r0, z0, an, v0, z_end, jit):
        tt = np.linspace(0, math.sqrt(2 * (z0 - z_end) / GR), 11); r = r0 + v0 * tt; z = z0 - .5 * GR * tt ** 2; a = an + jit * tt; lead = np.array([[math.cos(an) * (r0 - .05), math.sin(an) * (r0 - .05), z0 + .004]]); return np.r_[lead, np.c_[np.cos(a) * r, np.sin(a) * r, z]]
    for n, rim, z0, zw, wb, ws, v, kf in ((16, R1 + .004, Z1 - .012, W0, .020, .009, ((.26, .36), (.10, .18)), (9, 6)), (12, R2 + .002, Z2 - .009, W1, .014, .007, ((.20, .28), (.08, .14)), (8, 5))):
        for k in range(n):
            an = TAU * (k + .5) / n; big = k % 2 == 0; wd = (wb if big else ws) * float(rng.uniform(.8, 1.2)); p = fall(rim, z0, an, float(rng.uniform(*v[0 if big else 1])), zw, float(rng.uniform(-.05, .05)))
            streams.append(dict(points=p, width=wd, kind='fall')); impacts.append((float(p[-1, 0]), float(p[-1, 1]), zw, wd * kf[0 if big else 1]))
    ztop = 2.895; streams.append(dict(points=np.c_[np.zeros((6, 2)), np.linspace(ztop - .02, ztop + .13, 6)], width=.026, kind='jet'))
    for k in range(8):
        an = TAU * k / 8 + float(rng.uniform(-.1, .1)); vz = float(rng.uniform(.9, 1.35)); vr = float(rng.uniform(.40, .52)); tE = (vz + math.sqrt(vz * vz + 2 * GR * (ztop + .06 - W2))) / GR; tt = np.linspace(0, tE, 14); r = .012 + vr * tt; z = ztop + .06 + vz * tt - .5 * GR * tt ** 2
        streams.append(dict(points=np.c_[np.cos(an) * r, np.sin(an) * r, z], width=.008, kind='arc')); impacts.append((float(np.cos(an) * r[-1]), float(np.sin(an) * r[-1]), W2, .035))
    imp = np.array(impacts)
    def water_disc(r0, r1, z, rings, n, edge):
        g = revolve(np.c_[np.linspace(r1, r0, rings + 1), np.full(rings + 1, z)], 'WATER', col('#b9dfe0'), n, ref=r1); V = g.V[0]; foam = np.zeros(len(V)); r = np.hypot(V[:, 0], V[:, 1])
        for x, y, _, w_ in imp[np.abs(imp[:, 2] - z) < .02]: foam = np.maximum(foam, np.exp(-((V[:, 0] - x) ** 2 + (V[:, 1] - y) ** 2) / (w_ * 1.6) ** 2))
        foam = np.maximum(np.maximum(foam * .9, np.exp(-((r - r0) / .06) ** 2) * .55), np.exp(-((r - r1) / .05) ** 2) * edge); g.T[0][:, 3] = np.clip(foam, 0, 1); g.UV[0] = V[:, :2][np.where(g.F[0] >= 0, g.F[0], 0)]; return g
    water = [water_disc(.425, 1.725, W0, 16, 80, .15), water_disc(.15, R1 * .900, W1, 7, 56, .25), water_disc(.095, R2 * .895, W2, 4, 32, .25)]
    return dict(static=st, water=water, streams=streams, lights=lights, impacts=impacts, meta=dict(rim_z=.768, rim_r=(1.67, 2.08), water_z=W0, height=2.89, step_z=(.130, .268), step_apothem=(2.587, 2.285)))
