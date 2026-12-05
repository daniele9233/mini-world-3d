# -*- coding: utf-8 -*-
"""Table settings: dinner for two, breakfast. Items sit on z = table height (parameter z)."""
from .props_util import *

CER = col('#f3efe6', .05)

def plate(r=.135, h=.022, tint=CER, band=None, n=18):
    """Dinner plate: foot ring, well, rim; optional coloured band on the rim."""
    p = cat([(r * .50, 0)], [(r * .55, .0045)], [(r * .70, .0058)], bez((r * .70, .0058), (r * .80, .0065), (r * .86, h * .55), (r * .96, h * .86), 2), arc((r * .985, h * .90), (r * .985, h), r * .012, 2), [(r * .955, h * .98)], bez((r * .955, h * .98), (r * .86, h * .80), (r * .80, h * .45), (r * .66, .0098), 2), [(.0005, .0090)])
    if band is None: return revolve(p, 'CERAMIC', tint, n)
    def tf(P, a, f): t = np.tile(np.asarray(tint, float), P.shape[:2] + (1,)); rr = np.hypot(P[..., 0], P[..., 1]); k = (rr > r * .90) & (rr < r * .945) & (P[..., 2] > h * .7); t[k, :3] = band[:3]; return t
    return revolve(p, 'CERAMIC', tint, n, tintfn=tf)

def wine_glass(fill=.35, wine='#5a1420', n=12):
    """Stemmed glass (outer + inner skin) with wine."""
    g = Geo(); out = cat([(.034, 0)], [(.035, .0015)], [(.030, .003)], bez((.012, .004), (.005, .008), (.004, .018), (.004, .070), 2), bez((.004, .070), (.012, .078), (.040, .085), (.041, .125), 4), bez((.041, .125), (.041, .150), (.036, .170), (.033, .178), 2))
    inn = cat([(.0315, .1775)], bez((.0345, .170), (.0395, .150), (.0395, .125), (.0385, .118), 3), bez((.0385, .118), (.036, .088), (.016, .080), (.0005, .079), 4)); g.merge(revolve(cat(out, inn), 'GLASS', col('#eef3f0', .1), n))
    zt = .080 + .085 * fill; pr = inn[::-1]; zs = pr[:, 1]; rr = np.interp(zt, zs[::-1] if zs[0] > zs[-1] else zs, pr[::-1, 0] if zs[0] > zs[-1] else pr[:, 0]) * .98
    lq = cat([(.0005, .0805)], [(.012, .0815)], [(.030, .092)], [(rr * .99, zt - .004)], [(rr, zt)], [(rr * .5, zt)], [(.0005, zt)]); g.merge(revolve(lq, 'FOOD', col(wine, .0), n)); return g

def bottle(h=.30, glass='#2f4a2e', n=14, label=True, seed=0):
    """Wine bottle, plain label (no text), foil capsule."""
    rng = rng_(seed); r = h * .125; p = cat([(r * .70, 0)], [(r * .95, .002)], [(r, .010)], [(r, h * .62)], bez((r, h * .62), (r, h * .72), (r * .36, h * .74), (r * .34, h * .82), 4), [(r * .34, h * .965)], [(r * .40, h * .975)], [(r * .40, h)], [(.0005, h)])
    g = revolve(p, 'GLASS', col(glass, .05), n); g.merge(revolve([(r * .355, h * .86), (r * .415, h * .865), (r * .42, h * 1.002), (r * .30, h * 1.004), (.0005, h * 1.004)], 'PAPER', jitter(rng, col('#5c1a22', .1), .1), n))
    if label: g.merge(revolve([(r * 1.004, h * .26), (r * 1.004, h * .50)], 'PAPER', jitter(rng, col('#e9dfc8', .1), .04), n))
    return g

def cutlery(kind='fork', L=.20, tint=col('#c9c6bf', .1)):
    """Fork / knife / spoon lying along +Y on z=0."""
    g = Geo(); hl = L * .58; y = np.linspace(-L / 2, -L / 2 + hl, 6); w = np.interp(y, [y[0], y[-1]], [.0085, .0055]); P = np.c_[np.zeros(6), y, .0035 + .002 * np.sin(np.linspace(0, math.pi, 6))]; g.merge(along(P, rect_section(.0045, 1.0), 'METAL', tint, up=(0, 0, 1), scale=np.c_[np.ones(6), w], tip=.002))
    y0 = -L / 2 + hl
    if kind == 'knife':
        yb = np.linspace(y0, L / 2, 6); wb = np.interp(yb, [y0, y0 + .02, L / 2 - .02, L / 2], [.006, .018, .016, .004]); P = np.c_[wb * .35, yb, np.full(6, .0042)]; g.merge(along(P, rect_section(.0018, 1.0), 'METAL', tint, up=(0, 0, 1), scale=np.c_[np.ones(6), wb]))
    elif kind == 'fork':
        yb = np.linspace(y0, y0 + .035, 4); P = np.c_[np.zeros(4), yb, .0038 + np.linspace(0, .004, 4)]; g.merge(along(P, rect_section(.0022, 1.0), 'METAL', tint, up=(0, 0, 1), scale=np.c_[np.ones(4), np.linspace(.006, .021, 4)]))
        for k in range(4): x = (k - 1.5) * .0052; g.merge(along(np.c_[np.full(3, x), np.linspace(y0 + .034, L / 2, 3), .0078 + np.array([0, .0015, .0025])], rect_section(.0018, .0028), 'METAL', tint, up=(0, 0, 1)))
    else:
        b = revolve(cat([(.0005, -.001)], bez((.006, -.001), (.016, .002), (.017, .006), (.0175, .008), 3), [(.016, .0085)], bez((.015, .008), (.013, .004), (.006, .002), (.0005, .002), 2)), 'METAL', tint, 12); g.merge(b, T(0, y0 + .022, .004) @ S(1, 1.45, 1))
    return g

def napkin(w=.13, d=.09, tint=col('linen', .0), seed=0):
    """Folded cloth napkin (soft layered fold)."""
    rng = rng_(seed); g = Geo(); sd = int(rng.integers(1e6))
    g.merge(rbox(w, d, .012, .0045, 'FABRIC', jitter(rng, tint, .02, .005), (0, 0, .006), h=1, sub=(2, 1, 1), fn=lambda P: wobble(P, .0012, .04, sd) + np.c_[np.zeros((len(P), 2)), .002 * (P[:, 0] > 0) * (P[:, 2] > .008)]))
    return g

def croissant(L=.12, tint=col('#c98a3e', .0)):
    """Crescent of rolled pastry layers."""
    t = np.linspace(0, 1, 21); a = (t - .5) * 2.7; R = L * .40; P = np.c_[np.sin(a) * R, -np.cos(a) * R + R * .55, np.zeros(21)]; env = np.sin(np.pi * np.clip(t * .96 + .02, 0, 1)) ** 1.25; lob = 1 + .24 * np.abs(np.sin(np.pi * t * 5)) ** .7 - .12
    r = L * .17 * env * lob + .003; P[:, 2] = r * .78; g = along(P, circle(1.0, 9), 'FOOD', tint, up=(0, 0, 1), scale=np.c_[r * .80, r]); V = g.V[0]; z = V[:, 2]; c = np.tile(np.asarray(tint, float), (len(V), 1)); c[:, :3] *= (.78 + .35 * np.clip(z / (L * .2), 0, 1))[:, None]; g.T[0] = np.clip(c, 0, 1); return g

def bread_roll(r=.035, seed=0):
    rng = rng_(seed); g = sphere(r, 'FOOD', jitter(rng, col('#c79354', .0), .06), 1, (1.25, 1.0, .62), (0, 0, r * .5)); V = g.V[0]; V[:, 2] = np.maximum(V[:, 2], .001); cut = np.exp(-(V[:, 1] / (r * .18)) ** 2) * (V[:, 2] > r * .7); V[:, 2] -= cut * r * .12
    c = np.tile(np.asarray(g.T[0][0]), (len(V), 1)); c[:, :3] *= (.82 + .30 * np.clip(V[:, 2] / (r * 1.1), 0, 1) + .25 * cut)[:, None]; g.T[0] = np.clip(c, 0, 1); return g

def basket(rx=.12, ry=.085, h=.06, tint=col('#a87c4a', .1), seed=0):
    """Small woven oval basket."""
    rng = rng_(seed)
    def surf(u, v): a = u * TAU; z = .006 + h * v; k = .80 + .20 * v; P = np.c_[np.cos(a) * rx * k, np.sin(a) * ry * k, z]; N = unit(np.c_[np.cos(a) / rx, np.sin(a) / ry, np.full(len(u), -.25 / h)]); return P, N
    g = weave(surf, 16, 5, .0025, 'WICKER', tint, rng, back=True, gap=.10); g.merge(revolve([(.0005, .003), (rx * .8, .003)], 'WICKER', mulc(tint, .8), 16), S(1, ry / rx, 1)); g.merge(rope(np.c_[np.cos(np.linspace(0, TAU, 25)) * rx * 1.003, np.sin(np.linspace(0, TAU, 25)) * ry * 1.003, np.full(25, .006 + h)], .0055, 'WICKER', mulc(tint, 1.1), 2, .02, .25, 6)); return g

def weave(surf, nu, nv, amp, mat, tint, rng, back=True, gap=.10):
    g = Geo(); u = np.linspace(0, 1, nu + 1); ph = np.arange(nu + 1)
    for j in range(nv):
        s = np.where((ph + j) % 2 == 0, 1.0, -1.0); v0, v1 = (j + gap * .5) / nv, (j + 1 - gap * .5) / nv; R = []
        for k, v in enumerate((v0, (v0 + v1) / 2, v1)): P, N = surf(u, np.full(nu + 1, v)); R.append(P + N * (amp * s * (1.0 if k == 1 else .55) + (amp * .5 if k == 1 else 0))[:, None])
        c = jitter(rng, tint, .06, .01); cc = np.tile(np.asarray(c, float), (nu + 1, 3, 1)); cc[:, (0, 2), :3] *= .70; g.merge(grid(np.stack(R, 1), mat, np.clip(cc, 0, 1), 'arc'))
        if back: P0, N0 = surf(u, np.full(nu + 1, v0)); P1, N1 = surf(u, np.full(nu + 1, v1)); g.merge(grid(np.stack([P0 - N0 * amp, P1 - N1 * amp], 1), mat, mulc(c, .8), 'arc', flip=True))
    return g

def candle_jar(power=.6):
    """Tea light in a glass tumbler; flame = LAMP."""
    g = revolve(cat([(.030, 0)], [(.032, .002)], [(.033, .070)], [(.031, .072)], [(.029, .068)], [(.028, .006)], [(.0005, .006)]), 'GLASS', col('#f2ece0', .2), 14); g.merge(revolve([(.0005, .006), (.020, .006), (.020, .022), (.0005, .022)], 'CERAMIC', col('#efe6d2', .05), 12))
    g.merge(revolve(bez((.0005, .024), (.006, .026), (.005, .038), (.0004, .046), 4), 'LAMP', col('#ffb866', power), 8)); return g

def flower_vase(seed=0, color='#b8242f'):
    """Bud vase with three small flowers and leaves."""
    rng = rng_(seed); g = revolve(cat([(.020, 0)], [(.022, .003)], bez((.024, .010), (.032, .040), (.012, .075), (.010, .110), 4), [(.013, .114)], [(.009, .116)], [(.0005, .112)]), 'CERAMIC', jitter(rng, col('#6f93a8', .1), .08), 14)
    for k in range(3):
        a = TAU * k / 3 + rng.uniform(-.3, .3); tip = np.array([math.cos(a) * .035, math.sin(a) * .035, .19 + rng.uniform(-.02, .03)]); p = bez((0, 0, .10), (0, 0, .15), tip * [.5, .5, 1], tip, 5); g.merge(rod(p, .0016, 'LEAF', col('#5f6f3a', .25), 4))
        pet = Geo()
        for j in range(6): pet.merge(Geo().add([[0, 0, 0], [.009, -.0045, .002], [.016, 0, .004], [.009, .0045, .002]], [[0, 1, 2, 3]], 'PETAL', jitter(rng, col(color, .35), .08)), Rz(TAU * j / 6))
        pet.merge(sphere(.003, 'PETAL', col('#d9b23a', .3), 0, (1, 1, .6), (0, 0, .003))); g.merge(pet, T(*tip) @ Rx(rng.uniform(-.5, .5)) @ Ry(rng.uniform(-.5, .5)))
        lf = np.array([[0, 0, 0], [.012, -.008, .004], [.030, 0, .008], [.012, .008, .004]]); g.merge(Geo().add(lf, [[0, 1, 2, 3]], 'LEAF', col('#4c6238', .3)).merge(Geo().add(lf, [[3, 2, 1, 0]], 'LEAF', col('#4c6238', .3))), T(0, 0, .12 + .02 * k) @ Rz(a + 1) @ Ry(-.5))
    return g

def tableware(seed=0, z=.742, lights=False, wine='#5a1420', flowers='#b8242f'):
    """Dinner for two on a table top at height z (places at -Y and +Y): plates, napkins, cutlery, wine glasses, bottle, bread basket, candle, bud vase.
    Returns Geo (or (Geo, lights) with lights=True: the candle)."""
    rng = rng_(seed); g = Geo(); band = jitter(rng, col(['#2f5d7c', '#7a2a2a', '#3d5a3a'][int(rng.integers(3))], .05), .05)
    for s in (-1, 1):
        y = s * .215; rz = 0 if s < 0 else math.pi; m = T(0, y, 0) @ Rz(rz + rng.uniform(-.05, .05)); g.merge(plate(.135, .022, jitter(rng, CER, .02), band), m); g.merge(napkin(.12, .085, jitter(rng, col('linen', .0), .02, .005), seed + s), m @ T(0, 0, .0095) @ Rz(.3))
        g.merge(cutlery('fork'), m @ T(-.165, -.01, 0) @ Rz(rng.uniform(-.04, .04))); g.merge(cutlery('knife'), m @ T(.160, -.01, 0) @ Rz(rng.uniform(-.04, .04))); g.merge(wine_glass(rng.uniform(.25, .45), wine), m @ T(.120, .130, 0))
    g.merge(bottle(.30, seed=seed), T(.16, .02, 0)); bk = basket(seed=seed); bk.merge(bread_roll(.034, seed), T(-.03, .0, .010)); bk.merge(bread_roll(.032, seed + 1), T(.035, .015, .014) @ Rz(.8)); bk.merge(bread_roll(.030, seed + 2), T(.0, -.03, .02) @ Rz(1.9)); g.merge(bk, T(-.15, .03, 0) @ Rz(.4))
    g.merge(candle_jar(), T(.02, .05, 0)); g.merge(flower_vase(seed, flowers), T(-.03, -.04, 0))
    g.merge(revolve(cat([(.0005, 0)], [(.016, 0)], [(.017, .004)], bez((.016, .006), (.012, .02), (.010, .040), (.011, .055), 3), [(.006, .058)], [(.0005, .058)]), 'GLASS', col('#e9efe9', .1), 10), T(.06, -.07, 0)); g.merge(revolve(cat([(.0005, .004)], [(.0095, .004)], [(.0085, .030)], [(.0005, .030)]), 'FOOD', col('#b59a35', .0), 8), T(.06, -.07, 0))
    out = Geo().merge(g, T(0, 0, z) @ Rz(rng.uniform(-.03, .03)))
    return (out, [light((.02, .05, z + .04), 1.2, (1, .70, .38), .02)]) if lights else out

def espresso_cup(tint=CER):
    g = plate(.060, .012, tint, None, 14); c = cat([(.020, .010)], [(.021, .012)], bez((.024, .014), (.032, .020), (.033, .040), (.033, .060), 3), [(.031, .061)], bez((.030, .058), (.029, .030), (.024, .020), (.0005, .019), 3))
    g.merge(revolve(c, 'CERAMIC', tint, 14)); g.merge(revolve([(.0005, .048), (.029, .048)], 'FOOD', col('#4a2a18', .0), 10)); g.merge(rod(np.array([[.031, 0, .051], [.043, 0, .050], [.045, 0, .036], [.032, 0, .028]]), .0028, 'CERAMIC', tint, 6, up=(0, 1, 0)))
    g.merge(cutlery('spoon', .095), T(.035, -.01, .012) @ Rz(.5)); return g

def newspaper(w=.30, d=.21, tint=col('#e8e3d6', .1), seed=0):
    """Folded newspaper (plain, no print): two slightly curled leaves."""
    rng = rng_(seed); g = Geo()
    for k in range(2):
        x = np.linspace(-w / 2, w / 2, 7); y = np.linspace(-d / 2, d / 2, 3); X, Y = np.meshgrid(x, y, indexing='ij'); Z = .0015 + k * .0025 + .006 * (np.abs(X) / (w / 2)) ** 2 * (k + .5) + .002 * np.sin(Y * 20 + k)
        P = np.stack([X, Y, Z], -1); g.merge(grid(P, 'PAPER', jitter(rng, tint, .03), np.stack([X, Y], -1))); g.merge(grid(P - [0, 0, .0006], 'PAPER', mulc(tint, .92), np.stack([X, Y], -1), flip=True))
    return g

def breakfast(seed=0, z=.742):
    """Breakfast for two: espresso cups on saucers, croissants on small plates, juice, sugar bowl and sachets, folded newspaper."""
    rng = rng_(seed); g = Geo()
    for s in (-1, 1):
        y = s * .17; m = T(0, y, 0) @ Rz((0 if s < 0 else math.pi) + rng.uniform(-.1, .1)); g.merge(espresso_cup(jitter(rng, CER, .02)), m @ T(.09, -.02, 0)); g.merge(plate(.085, .016, jitter(rng, CER, .02), None, 14), m @ T(-.06, 0, 0)); g.merge(croissant(.12), m @ T(-.06, 0, .010) @ Rz(rng.uniform(-.6, .6)))
        g.merge(revolve(cat([(.0005, 0)], [(.028, 0)], [(.030, .006)], [(.033, .095)], [(.031, .096)], [(.029, .008)], [(.0005, .008)]), 'GLASS', col('#eef2ee', .1), 12), m @ T(.02, .10, 0)); g.merge(revolve([(.0005, .008), (.028, .008), (.030, .070), (.0005, .070)], 'FOOD', col('#e89a2c', .0), 10), m @ T(.02, .10, 0))
    g.merge(revolve(cat([(.024, 0)], [(.026, .004)], bez((.030, .010), (.036, .030), (.034, .050), (.032, .054), 3), [(.029, .053)], [(.026, .010)], [(.0005, .010)]), 'CERAMIC', jitter(rng, col('#e9e1cf', .05), .03), 16), T(.12, .02, 0)); g.merge(revolve([(.0005, .044), (.030, .044)], 'FOOD', col('#f4f1ea', .0), 12), T(.12, .02, 0))
    for k in range(3): g.merge(box(.045, .020, .006, 'PAPER', jitter(rng, col(['#f1ece2', '#c99a5a', '#f1ece2'][k], .05), .03), bevel=.0015, c=(0, 0, .003)), T(.16 + .01 * k, -.05 + .008 * k, .006 * k) @ Rz(rng.uniform(-.4, .4)))
    g.merge(newspaper(seed=seed), T(-.16, .02, 0) @ Rz(rng.uniform(1.2, 1.9))); return Geo().merge(g, T(0, 0, z))
