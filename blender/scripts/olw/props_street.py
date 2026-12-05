# -*- coding: utf-8 -*-
"""Street details: market crates with fruit, flower buckets, chalkboard, ladder, broom, watering can, letterbox, doormats, cat bowl,
door and wall hardware (knocker, bell pull, tie ring, shutter holder), window grille, drain grate, manhole, bollard, hitching stone,
wall shrine (edicola), cables and downspout brackets. No text anywhere."""
from .props_util import *

def _iron(rng, base='iron'): return jitter(rng, col(base, .25), .10, .008)
def _aiw(g, seed, z0=0.0, z1=.3, dirt=.5): return age(g, seed, .10, wl=.15, z0=z0, z1=z1, dirt=dirt, dark=.12, wear=.25, wear_c=col('#5c5148'), crev=.3, base=.2, stain=col('#54402f'), hue=.01)
def _aw(g, seed, z0=0.0, z1=.2, dirt=.45): return age(g, seed, .10, wl=.15, z0=z0, z1=z1, dirt=dirt, dark=.2, wear=.15, crev=.25, base=.12, stain=col('#6a5a48'), hue=.012)

# ------------------------------------------------------------------ market
FRUIT = dict(lemons=('#e8c22c', (1.28, 1, 1), .034, .05), oranges=('#e88a1e', (1, 1, .95), .038, .03), tomatoes=('#c2261c', (1, 1, .80), .034, .04), peaches=('#e39a5c', (1, 1, .96), .035, .03))

def fruit(kind='lemons', seed=0):
    """One fruit (FOOD), base at z=0."""
    rng = rng_(seed); c, sc, r, dv = FRUIT[kind]; r = r * rng.uniform(.9, 1.1); g = sphere(r, 'FOOD', hexc(c, 0), 1, sc, (0, 0, r * sc[2])); V = g.V[0]; tt = np.tile(np.asarray(jitter(rng, hexc(c, 0), dv, .01), float), (len(V), 1))
    if kind == 'lemons':
        for s in (-1, 1): k = np.clip((s * V[:, 0] - r * .95) / (r * .35), 0, 1); V[:, 0] += s * k * r * .22
        tt[:, 1] *= 1 + .05 * fbm(V / .01, 1, seed)
    if kind == 'peaches': k = np.clip(.5 + V[:, 1] / r * .8 + .3 * fbm(V / .02, 2, seed), 0, 1); tt[:, :3] = mixv(tt[:, :3], hexc('#c4433a'), k * .6)
    if kind == 'tomatoes': V[:, 2] -= .25 * r * np.exp(-((V[:, 0] ** 2 + V[:, 1] ** 2) / (r * .3) ** 2)) * (V[:, 2] > r)
    g.T[0] = np.clip(tt, 0, 1)
    if kind in ('tomatoes', 'oranges', 'lemons'):
        st = Geo(); n = 5 if kind == 'tomatoes' else 1; zt = V[:, 2].max() - (.004 if kind == 'tomatoes' else 0)
        for k in range(n): st.add(np.array([[0, 0, zt], [.004, .0018, zt + .001], [.013 if kind == 'tomatoes' else .004, 0, zt + .002], [.004, -.0018, zt + .001]]), [[0, 1, 2, 3]], 'LEAF', col('#4c6238', .1)), st.merge(Geo(), None)
        g.merge(Geo().merge(st, None), None); g.merge(rod(np.array([[0, 0, zt - .002], [0, 0, zt + .008]]), .0018, 'LEAF', col('#5f6f3a', .1), 4))
        if kind == 'tomatoes':
            for k in range(1, 5): g.merge(st, Rz(TAU * k / 5))
    return g

def crate(w=.50, d=.33, h=.24, seed=0, tint=None):
    """Slatted wooden market crate (open top)."""
    rng = rng_(seed); g = Geo(); wt = tint or jitter(rng, col('#b89a72', .2), .08); t = .010; post = .028
    for sx in (-1, 1):
        for sy in (-1, 1): g.merge(rbox(post, post, h, .003, 'WOOD', jitter(rng, wt, .06), (sx * (w / 2 - post / 2), sy * (d / 2 - post / 2), h / 2)))
    for k, z in enumerate((h * .14, h * .48, h * .84)):
        for sy in (-1, 1): g.merge(uv_rand(board(w, .075 if k != 2 else .055, t, 'WOOD', jitter(rng, wt, .08), .002), rng), T(0, sy * (d / 2 + t / 2 - .001), z) @ Rx(math.pi / 2))
        for sx in (-1, 1): g.merge(uv_rand(board(d - .002, .070 if k != 2 else .05, t, 'WOOD', jitter(rng, wt, .08), .002), rng), T(sx * (w / 2 + t / 2 - .001), 0, z) @ Rz(math.pi / 2) @ Rx(math.pi / 2))
    for k in range(4): g.merge(uv_rand(board(w - .01, d / 4 - .012, t, 'WOOD', jitter(rng, wt, .08), .002), rng), T(0, -d / 2 + d / 8 + d / 4 * k, .012))
    return _aw(g, seed, 0, .08)

def fruit_crate(kind='lemons', seed=0, w=.50, d=.33, h=.24, fill=.9):
    """Crate full of fruit (top layer of fruit over a mound). kind: lemons, oranges, tomatoes, peaches."""
    rng = rng_(seed); g = crate(w, d, h, seed); c, sc, r, _ = FRUIT[kind]; zt = h * fill; tmpl = [fruit(kind, seed * 10 + k) for k in range(4)]
    mound = rbox(w - .03, d - .03, zt - .03, .02, 'FOOD', mulc(hexc(c, 0), .55), (0, 0, (zt - .03) / 2 + .012)); g.merge(mound); nx, ny = int((w - .04) / (2 * r * 1.05)), int((d - .04) / (2 * r * 1.0))
    for i in range(nx):
        for j in range(ny):
            x = -w / 2 + .03 + (i + .5 + .5 * (j % 2)) * (w - .06) / (nx + .5); y = -d / 2 + .03 + (j + .5) * (d - .06) / ny; zz = zt - r * .9 + rng.uniform(-.006, .01) + .02 * (1 - (2 * x / w) ** 2) * (1 - (2 * y / d) ** 2)
            g.merge(tmpl[int(rng.integers(4))], T(x + rng.uniform(-.006, .006), y + rng.uniform(-.006, .006), zz) @ Rz(rng.uniform(0, TAU)) @ Rx(rng.uniform(-.4, .4)))
    return g

def flower_bucket(seed=0, color='#b8242f', kind='mixed', h=.30):
    """Zinc bucket with a bunch of flowers (simple clusters)."""
    rng = rng_(seed); zc = jitter(rng, col('zinc', .25), .06); r0, r1 = .11, .145; g = revolve(cat([(r0, 0)], [(r0 + .004, .004)], [(r1 - .004, h - .012)], arc((r1, h - .010), (r1, h + .006), .006, 3), [(r1 - .006, h)], [(r1 - .012, h - .02)], [(r0 - .006, .03)], [(.0005, .03)]), 'METAL', zc, 24)
    for z in (h * .3, h * .7): rr = r0 + (r1 - r0) * z / h + .002; g.merge(revolve([(rr, z - .008), (rr + .004, z), (rr, z + .008)], 'METAL', mulc(zc, 1.05), 24))
    for s in (-1, 1): g.merge(revolve(cat([(.010, 0)], [(.010, .016)], [(.0005, .016)]), 'METAL', zc, 8), T(s * (r1 - .004), 0, h - .03) @ Ry(s * math.pi / 2))
    ha = np.c_[np.cos(np.linspace(0, math.pi, 12)) * (r1 + .004), np.zeros(12), h - .03 + np.sin(np.linspace(0, math.pi, 12)) * .03]; g.merge(rod(ha, .0025, 'METAL', zc, 5, up=(0, 1, 0)))
    pal = {'mixed': ['#b8242f', '#efe6d6', '#d9a862', '#b02a78'], 'red': ['#b8242f', '#a51d2a'], 'white': ['#f1ece2', '#e9e1cf'], 'yellow': ['#e8b830', '#d9a24a'], 'lavender': ['#8f7ac0', '#7d6aa8']}.get(kind, [color])
    blossom = {}; leaf = Geo().add(np.array([[0, 0, 0], [.012, -.008, .006], [.045, 0, .010], [.012, .008, .006]]), [[0, 1, 2, 3], [3, 2, 1, 0]], 'LEAF', col('#4c6238', .3))
    for k in range(int(rng.integers(14, 20))):
        a = rng.uniform(0, TAU); rr = rng.uniform(0, r1 * .75); top = np.array([math.cos(a) * rr * 1.6, math.sin(a) * rr * 1.6, h + rng.uniform(.18, .34)]); base = np.array([math.cos(a) * rr * .5, math.sin(a) * rr * .5, h * .4])
        g.merge(rod(bez(base, base + [0, 0, .15], top - [0, 0, .08], top, 4), .0022, 'LEAF', col('#5f6f3a', .3), 4)); c = pal[int(rng.integers(len(pal)))]; key = c
        if key not in blossom:
            b = Geo()
            for j in range(6): b.merge(Geo().add(np.array([[0, 0, 0], [.010, -.006, .004], [.022, 0, .008], [.010, .006, .004]]), [[0, 1, 2, 3], [3, 2, 1, 0]], 'PETAL', jitter(rng, col(c, .4), .06)), Rz(TAU * j / 6) @ Ry(-.25))
            b.merge(sphere(.005, 'PETAL', col('#d9b23a', .4), 0, (1, 1, .6), (0, 0, .004))); blossom[key] = b
        g.merge(blossom[key], T(*top) @ Rx(rng.uniform(-.4, .4)) @ Ry(rng.uniform(-.4, .4)))
        if k % 2 == 0: g.merge(leaf, T(*(base * .4 + top * .6)) @ Rz(a + rng.uniform(-1, 1)) @ Ry(rng.uniform(-.6, .2)))
    return g

def chalkboard(seed=0, h=.95, w=.52):
    """A-frame chalkboard with a small chalk heart (geometry, no text) and a dashed chalk border."""
    rng = rng_(seed); g = Geo(); wt = jitter(rng, col('#6b4a32', .2), .06); a = math.radians(11); bc = col('#262a28', .25)
    for s in (-1, 1):
        fr = Geo(); fr.merge(rbox(.032, .022, h, .004, 'WOOD', wt, (-w / 2 + .016, 0, h / 2))); fr.merge(rbox(.032, .022, h, .004, 'WOOD', wt, (w / 2 - .016, 0, h / 2)))
        for z in (h - .03, .16): fr.merge(Geo().merge(board(w - .06, .04, .022, 'WOOD', wt, .003), Rx(math.pi / 2)), T(0, 0, z))
        fr.merge(box(w - .06, .008, h - .24, 'PAPER', bc, .002, (0, -.006 * s, (h + .14) / 2)))
        ch = col('#e9e6dd', .1)
        if s < 0:
            t = np.linspace(0, TAU, 40); x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); hp = np.c_[x, np.full(40, -.0125), y] * [.0042, 1, .0042] + [0, 0, (h + .14) / 2 + .10]; fr.merge(rod(hp, .0032, 'PAPER', ch, 4, up=(0, -1, 0), closed=True))
            for k in range(14):
                u = (k + .5) / 14; L = w - .12; pts = [(-L / 2 + u * L, h - .09), (-L / 2 + u * L, .23)]
                for x0, z0 in pts: fr.merge(rod(np.array([[x0 - .012, -.0118, z0], [x0 + .012, -.0118, z0]]), .0022, 'PAPER', ch, 3))
        g.merge(fr, T(0, s * h * math.sin(a), 0) @ Rx(s * a) @ Rz(0 if s < 0 else math.pi))
    yh = h * .55 * math.sin(a); g.merge(rod(np.array([[-w / 2 + .03, -yh, h * .45], [-w / 2 + .03, yh, h * .45]]), .003, 'IRON', col('iron', .2), 4)); g.merge(rod(np.array([[w / 2 - .03, -yh, h * .45], [w / 2 - .03, yh, h * .45]]), .003, 'IRON', col('iron', .2), 4))
    return _aw(g, seed, 0, .15)

def ladder(h=2.0, seed=0, w=.42):
    """Old wooden ladder (lean it with a rotation about X)."""
    rng = rng_(seed); g = Geo(); wt = jitter(rng, col('#8d7457', .2), .08)
    for s in (-1, 1): g.merge(uv_rand(along(np.array([[s * w / 2 * 1.1, 0, 0], [s * w / 2 * .92, 0, h]]), rect_section(.055, .030, .006), 'WOOD', jitter(rng, wt, .05), up=(1, 0, 0), tip=.004), rng))
    for k in range(int(h / .28)): z = .22 + k * .28; ww = w / 2 * (1.1 - .18 * z / h); g.merge(rod(np.array([[-ww, 0, z], [ww, 0, z]]), .014, 'WOOD', jitter(rng, wt, .07), 8))
    return _aw(g, seed, 0, .3, .55)

def broom(seed=0, L=1.25):
    """Straw broom (head down, standing)."""
    rng = rng_(seed); g = rod(np.array([[0, 0, .24], [0, 0, L]]), .0125, 'WOOD', jitter(rng, col('#a08262', .2), .06), 8)
    head = revolve(cat([(.016, .26)], [(.030, .20)], bez((.032, .19), (.055, .12), (.085, .05), (.095, .0), 4), [(.0005, 0)]), 'WICKER', jitter(rng, col('#c8a86a', .3), .06), 16); head.map(lambda P: P * [1, .45, 1]); g.merge(head)
    for z in (.17, .205, .235): g.merge(torus(.034 - (z - .17) * .25, .0032, 'ROPE', col('#7a2a2a', .2), z, 14, 4), S(1, .5, 1))
    return _aw(g, seed, 0, .1)

def watering_can(seed=0, color='#4c6b55'):
    """Painted metal watering can with a rose spout."""
    rng = rng_(seed); c = jitter(rng, col(color, .3), .06); g = revolve(cat([(.0005, 0)], [(.075, 0)], [(.080, .006)], [(.080, .20)], [(.075, .205)], [(.060, .215)], [(.0005, .22)]), 'IRON', c, 22); g.map(lambda P: P * [1.25, 1, 1])
    sp = bez((.09, 0, .04), (.20, 0, .10), (.26, 0, .20), (.31, 0, .30), 6); g.merge(rod(sp, np.linspace(.014, .009, len(sp)), 'IRON', c, 8))
    g.merge(revolve(cat([(.009, 0)], [(.028, .025)], [(.030, .032)], [(.0005, .034)]), 'METAL', col('#8a8b86', .3), 12), look_frame((.31, 0, .30), unit([.5, 0, .9])) @ Rx(-math.pi / 2))
    hd = np.c_[np.cos(np.linspace(math.pi * .95, math.pi * .05, 12)) * .085 - .02, np.zeros(12), .215 + np.sin(np.linspace(math.pi * .95, math.pi * .05, 12)) * .085]; g.merge(rod(hd, .008, 'IRON', c, 6, up=(0, 1, 0)))
    g.merge(rod(np.array([[-.10, 0, .19], [-.13, 0, .12], [-.10, 0, .05]]), .007, 'IRON', c, 6, up=(0, 1, 0))); return _aiw(g, seed, 0, .1)

def letterbox(seed=0, color='#35584a'):
    """Wall letterbox (no text): painted box with hooded slot. Wall plane y=0, origin = fixing centre."""
    rng = rng_(seed); c = jitter(rng, col(color, .3), .06); g = rbox(.30, .10, .38, .012, 'IRON', c, (0, -.05, 0)); g.merge(rbox(.22, .030, .035, .006, 'IRON', mulc(c, 1.05), (0, -.106, .10)))
    g.merge(box(.18, .01, .010, 'IRON', col('#111111', .3), .002, (0, -.108, .078))); g.merge(rbox(.24, .010, .20, .004, 'IRON', mulc(c, .95), (0, -.103, -.07)))
    g.merge(revolve(cat([(.010, 0)], [(.010, .010)], [(.0005, .012)]), 'BRASS', col('brass', .2), 10), T(.08, -.108, -.07) @ Rx(-math.pi / 2)); return _aiw(g, seed, -.3, .0, .3)

def doormat(kind='coir', w=.62, d=.40, seed=0):
    """Doormat: 'coir' (bristle, bordered) or 'rag' (striped woven cotton)."""
    rng = rng_(seed)
    if kind == 'coir':
        g = rbox(w, d, .020, .008, 'WICKER', jitter(rng, col('#a88552', .4), .06), (0, 0, .010), sub=(4, 3, 1)); g.merge(rbox(w + .008, d + .008, .014, .006, 'WICKER', jitter(rng, col('#5a4632', .4), .06), (0, 0, .007)))
        return age(g, seed, .08, wl=.2, z0=0, z1=.02, dirt=.6, dark=.1, base=.4)
    pal = [col(x, .2) for x in ('#b8242f', '#efe6d6', '#6f93a8', '#d9a862', '#35584a')]; g = Geo(); n = 9
    for k in range(n): x0 = -w / 2 + w * k / n; c = jitter(rng, pal[int(rng.integers(len(pal)))], .05); g.merge(rbox(w / n + .002, d, .010, .004, 'FABRIC', c, (x0 + w / n / 2, 0, .005), sub=(1, 2, 1)))
    return age(g, seed, .08, wl=.2, z0=0, z1=.01, dirt=.4, dark=.06, base=.3)

def cat_bowl(seed=0, color='#d97c5a', full=True):
    """Small glazed bowl with water (or kibble)."""
    rng = rng_(seed); c = jitter(rng, col(color, .1), .06); g = revolve(cat([(.050, 0)], [(.056, .004)], bez((.060, .008), (.075, .030), (.078, .040), (.079, .046), 3), [(.073, .048)], bez((.071, .045), (.064, .020), (.05, .012), (.0005, .012), 3)), 'CERAMIC', c, 20)
    if full: g.merge(revolve([(.0005, .032), (.068, .032)], 'WATER', col('#c9e1e0', .1), 16))
    return g

# ------------------------------------------------------------------ door and wall hardware (wall plane y=0, protrude to -Y)
def knocker(seed=0, kind='ring', metal='BRASS'):
    """Door knocker: rosette back plate + hanging ring (or a pear drop). Origin = fixing point."""
    rng = rng_(seed); c = jitter(rng, col('#8f7140' if metal == 'BRASS' else 'iron', .3), .06); g = Geo()
    ros = revolve(cat([(.050, 0)], [(.052, .004)], arc((.050, .006), (.030, .016), .006, 3), [(.022, .018)], arc((.020, .020), (.0005, .030), .006, 3)), metal, c, 24, disp=lambda A, R, Z: (R * (1 + .08 * np.cos(A * 8) * (R > .02)), Z)); g.merge(ros, Rx(math.pi / 2))
    if kind == 'ring': th = np.linspace(0, TAU, 25)[:-1]; ring = np.c_[np.cos(th) * .055, np.full(24, -.024), -.055 + np.sin(th) * .060]; g.merge(along(ring, circle(.0075, 8), metal, c, up=(0, 1, 0), closed=True)); g.merge(rbox(.020, .020, .030, .006, metal, c, (0, -.024, .0)))
    else: g.merge(revolve(cat([(.0005, -.13)], bez((.0005, -.13), (.032, -.13), (.034, -.07), (.014, -.045), 4), [(.010, -.020)], [(.0005, -.012)]), metal, c, 14), T(0, -.026, 0))
    return _aiw(g, seed, -.2, .0, .2) if metal != 'BRASS' else g

def bell_pull(seed=0):
    """Wall bell on a scrolled bracket with a pull handle hanging on a chain. Origin = bracket fixing."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); g.merge(rbox(.050, .010, .12, .004, 'IRON', c, (0, -.005, 0)))
    arm = np.r_[bez((0, 0), (.06, -.005), (.10, .02), (.13, .04), 5), scroll_end((.13, .04))]; g.merge(along(in_plane(arm, (0, 0, 0), (0, -1, 0), (0, 0, 1)), rect_section(.010, .008), 'IRON', c, up=(1, 0, 0)))
    bell = revolve(cat([(.0005, .0)], [(.048, .0)], [(.050, .006)], bez((.046, .012), (.034, .040), (.030, .065), (.022, .078), 4), [(.0005, .085)]), 'BRASS', jitter(rng, col('#8a6a38', .4), .06), 18); g.merge(bell, T(0, -.13, -.045))
    for k in range(8): g.merge(torus(.007, .0016, 'IRON', c, 0, 6, 3), T(0, -.13, -.06 - k * .016) @ (Rx(math.pi / 2) if k % 2 else Ry(math.pi / 2) @ Rx(math.pi / 2)))
    g.merge(revolve(cat([(.0005, -.215)], bez((.0005, -.215), (.018, -.214), (.020, -.19), (.008, -.18), 3), [(.004, -.19)]), 'BRASS', col('#8f7140', .3), 10), T(0, -.13, 0)); return _aiw(g, seed, -.3, -.1, .2)

def scroll_end(p, r=.018, turns=1.0, n=10):
    p = np.asarray(p, float); c = p + [0, -r]; a = np.linspace(math.pi / 2, math.pi / 2 - turns * TAU, n); rr = np.linspace(r, r * .35, n); return np.c_[c[0] + np.cos(a) * rr, c[1] + np.sin(a) * rr][1:]

def tie_ring(seed=0, r=.05):
    """Iron ring hanging from a wall eye (for animals / bicycles)."""
    rng = rng_(seed); c = _iron(rng); g = revolve(cat([(.026, 0)], arc((.026, .002), (.012, .016), .004, 2), [(.0005, .018)]), 'IRON', c, 12); g = Geo().merge(g, Rx(math.pi / 2))
    g.merge(rod(np.array([[0, -.016, 0], [0, -.034, 0]]), .006, 'IRON', c, 6)); th = np.linspace(0, TAU, 21)[:-1]; g.merge(along(np.c_[np.zeros(20) + np.sin(th) * .006, -.034 - .006 + np.zeros(20), -r + np.cos(th) * r], circle(.006, 6), 'IRON', c, up=(0, 1, 0), closed=True))
    return _aiw(g, seed, -.2, 0, .3)

def shutter_holder(seed=0):
    """Ferma-persiana: small cast iron figure-of-eight catch on the wall that holds the open shutter."""
    rng = rng_(seed); c = _iron(rng); g = rod(np.array([[0, 0, 0], [0, -.05, 0]]), .006, 'IRON', c, 6)
    loop = np.r_[volute2d((0, .028), .022, -math.pi / 2, .95, 12), volute2d((0, -.028), .022, math.pi / 2, .95, 12)]; g.merge(along(in_plane(loop, (0, -.058, 0), (1, 0, 0), (0, 0, 1)), rect_section(.008, .012), 'IRON', c, up=(0, 1, 0)))
    g.merge(sphere(.009, 'IRON', c, 1, (1, 1, 1), (0, -.058, 0))); return _aiw(g, seed, -.1, 0, .2)

def volute2d(c, r, a0, turns, n=14, ccw=True, r1=.25):
    t = np.linspace(0, 1, n); rr = r * (1 - (1 - r1) * t); a = a0 + (1 if ccw else -1) * turns * TAU * t; return np.asarray(c, float) + np.c_[np.cos(a) * rr, np.sin(a) * rr]

def window_grille(w=.9, h=1.3, pattern='bars', seed=0, depth=.10):
    """Iron window grille. Wall plane y=0 (grille sits at y=-depth/2... -depth); origin = bottom centre of the opening. pattern: bars, belly (inginocchiata), diamond, scroll."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); y0 = -.03; sec = rect_section(.016, .016, .003)
    fr = np.array([[-w / 2, y0, 0], [w / 2, y0, 0], [w / 2, y0, h], [-w / 2, y0, h]]); g.merge(along(fr, rect_section(.022, .010), 'IRON', c, up=(0, -1, 0), closed=True))
    nb = max(3, int(w / .12)); xs = np.linspace(-w / 2, w / 2, nb + 1)[1:-1]
    for x in xs:
        if pattern == 'belly': z = np.linspace(0, h, 9); y = y0 - depth * np.sin(np.pi * np.clip(1 - z / (h * .72), 0, 1)) ** 1.4 * (z < h * .72); P = np.c_[np.full(9, x), y, z]
        else: P = np.array([[x, y0, 0], [x, y0, h]])
        g.merge(along(P, sec, 'IRON', c, up=(0, -1, 0)))
    zbs = [h * .33, h * .66] if pattern != 'belly' else [h * .80, h * .93]
    for zb in zbs:
        yb = y0 if pattern != 'belly' else y0; g.merge(along(np.array([[-w / 2, yb - .012, zb], [w / 2, yb - .012, zb]]), rect_section(.024, .008), 'IRON', c, up=(0, 0, 1)))
        for x in xs: g.merge(rbox(.026, .028, .030, .004, 'IRON', mulc(c, 1.1), (x, yb - .006, zb)))
    if pattern == 'diamond':
        for k in range(-nb, nb):
            x0 = -w / 2 + k * w / nb * 2; P = np.array([[x0, y0 - .008, 0], [x0 + h * .6, y0 - .008, h]]); t = np.linspace(0, 1, 2)
            for sgn in (1, -1):
                Q = P.copy(); Q[:, 0] = x0 + sgn * (Q[:, 0] - x0); ok = (Q[:, 0].min() < w / 2) and (Q[:, 0].max() > -w / 2)
                if ok:
                    a = Q[0]; b = Q[1]; ts = [];
                    for xb in (-w / 2, w / 2):
                        if (a[0] - xb) * (b[0] - xb) < 0: ts.append((xb - a[0]) / (b[0] - a[0]))
                    t0 = 0.0 if -w / 2 <= a[0] <= w / 2 else min(ts); t1 = 1.0 if -w / 2 <= b[0] <= w / 2 else max(ts) if ts else 1.0
                    if t1 > t0 + .02: g.merge(along(np.array([a + (b - a) * t0, a + (b - a) * t1]), rect_section(.010, .012), 'IRON', c, up=(0, -1, 0)))
    if pattern == 'scroll':
        for k in range(nb):
            x0 = -w / 2 + w * (k + .5) / nb; sc = np.r_[volute2d((x0 - .025, h - .07), .025, 0, .9, 12)[::-1], volute2d((x0 + .025, h - .07), .025, math.pi, -.9, 12, False)]; g.merge(along(in_plane(sc, (0, y0 - .006, 0), (1, 0, 0), (0, 0, 1)), rect_section(.012, .006), 'IRON', c, up=(0, -1, 0)))
    for x in (-w / 2, w / 2):
        for z in (h * .1, h * .9): g.merge(rod(np.array([[x, y0, z], [x, .0, z]]), .008, 'IRON', c, 6))
    return _aiw(g, seed, 0, .3, .3)

def drain_grate(w=.30, l=.60, seed=0):
    """Cast iron drain grate flush with the ground (top at z=0, frame slightly below)."""
    rng = rng_(seed); c = _iron(rng); g = Geo(); t = .012
    for s in (-1, 1): g.merge(box(w, .025, t, 'IRON', c, .003, (0, s * (l / 2 - .0125), -t / 2))); g.merge(box(.025, l, t, 'IRON', c, .003, (s * (w / 2 - .0125), 0, -t / 2)))
    n = int(l / .045)
    for k in range(1, n): y = -l / 2 + l * k / n; g.merge(box(w - .04, .014, t, 'IRON', jitter(rng, c, .05), .003, (0, y, -t / 2)))
    g.merge(box(w - .02, l - .02, .004, 'IRON', col('#0c0c0c', .8), 0, (0, 0, -.06))); return _aiw(g, seed, -.1, 0, .8)

def manhole(r=.33, seed=0):
    """Round cast iron cover with ornamental relief (rosette, rings, radial ribs and studs; no text). Top at z=0."""
    rng = rng_(seed); c = _iron(rng); g = revolve(cat([(r + .03, -.02)], [(r + .03, -.002)], [(r + .026, 0)], [(r + .006, 0)], [(r + .004, -.003)], [(r, -.003)], [(r - .004, 0)], [(r * .86, .002)], [(r * .84, 0)], [(r * .52, .0025)], [(r * .50, 0)], [(r * .22, .003)], [(r * .20, .0)], [(.0005, .002)]), 'IRON', c, 48)
    n = 16
    for k in range(n):
        a = TAU * (k + .5) / n; d = np.array([math.cos(a), math.sin(a), 0]); g.merge(box(.012, r * .26, .008, 'IRON', mulc(c, 1.1), .002), T(*(d * r * .68)) @ Rz(a - math.pi / 2))
        if k % 2 == 0: g.merge(sphere(.009, 'IRON', mulc(c, 1.1), 1, (1, 1, .45), tuple(d * r * .36)))
    g.merge(revolve(cat([(.0005, .009)], [(.045, .006)], [(.05, .002)]), 'IRON', mulc(c, 1.1), 24, disp=lambda A, R, Z: (R * (1 + .15 * np.cos(A * 8)), Z))); return _aiw(g, seed, -.05, .005, .7)

def bollard(seed=0, h=.62, kind='stone'):
    """Stone paracarro: tapered post with rounded cap and iron band (kind 'stone') or cast iron bollard (kind 'iron')."""
    rng = rng_(seed)
    if kind == 'iron':
        c = _iron(rng); g = revolve(cat([(.10, 0)], [(.10, .03)], [(.085, .045)], [(.075, h * .75)], [(.085, h * .78)], [(.085, h * .82)], [(.070, h * .84)], bez((.075, h * .86), (.080, h * .95), (.04, h), (.0005, h + .01), 4)), 'IRON', c, 20); return _aiw(g, seed, 0, .2)
    c = jitter(rng, col('#c9bba3', .3), .05); sd = int(rng.integers(1e6)); g = revolve(cat([(.15, -.05)], [(.15, .0)], [(.13, h * .70)], bez((.13, h * .72), (.13, h * .92), (.09, h), (.0005, h + .004), 5)), 'STONE', c, 24); g.map(lambda P: wobble(P, .008, .15, sd))
    g.merge(revolve([(.133, h * .58), (.137, h * .585), (.137, h * .64), (.133, h * .645)], 'IRON', _iron(rng), 24)); return age(g, seed, .07, wl=.3, z0=0, z1=.25, dirt=.7, dark=.3, wear=.12, base=.2, stain=col('#5f5948'))

def hitching_stone(seed=0):
    """Low stone block with an iron ring (old hitching post)."""
    rng = rng_(seed); c = jitter(rng, col('#bdb09a', .3), .05); sd = int(rng.integers(1e6)); g = rbox(.30, .26, .38, .035, 'STONE', c, (0, 0, .19), sub=(2, 2, 2), fn=lambda P: wobble(P, .010, .14, sd)); g.merge(tie_ring(seed), T(0, -.13, .30))
    return age(g, seed, .07, wl=.3, z0=0, z1=.2, dirt=.7, dark=.3, wear=.12, base=.2, stain=col('#5f5948'))

def shrine_niche(seed=0, w=.62, h=.95, color='#6f93a8'):
    """Wall edicola: moulded stone frame with pediment, arched niche, ceramic relief heart, tiny lantern, small vases with flowers.
    Wall plane y=0, origin = bottom centre (sill). Returns (geo, lights)."""
    rng = rng_(seed); g = Geo(); sc = jitter(rng, col('travertine', .25), .04); ni = jitter(rng, col(color, .2), .05); d = .14
    g.merge(rbox(w + .10, d + .06, .06, .012, 'STONE', sc, (0, -(d + .06) / 2 + .01, -.03))); g.merge(revolve(cat([(.0005, -.11)], bez((.0005, -.11), (.05, -.10), (.07, -.07), (.10, -.06), 3)), 'STONE', sc, 12), T(0, -d * .55, 0) @ S(1, .6, 1))
    for s in (-1, 1): g.merge(rbox(.07, d + .02, h, .010, 'STONE', sc, (s * (w / 2 - .035), -d / 2 - .005, h / 2)))
    ar = np.c_[np.cos(np.linspace(0, math.pi, 13)) * (w / 2 - .07), np.sin(np.linspace(0, math.pi, 13)) * (w / 2 - .07)]; zA = h - (w / 2 - .07) - .03
    for k in range(12):
        a0, a1 = math.pi * k / 12, math.pi * (k + 1) / 12; ro, ri = w / 2 - .005, w / 2 - .07; Q = np.array([[math.cos(a0) * ri, math.sin(a0) * ri], [math.cos(a0) * ro, math.sin(a0) * ro], [math.cos(a1) * ro, math.sin(a1) * ro], [math.cos(a1) * ri, math.sin(a1) * ri]]) + [0, zA]
        g.merge(Geo().merge(extrude(Q, d + .02, 'STONE', jitter(rng, sc, .03), .006), None), T(0, -d / 2 - .005, 0))
    ped = np.array([(-w / 2 - .06, 0), (w / 2 + .06, 0), (0, .16)]); g.merge(extrude(ped, .05, 'STONE', sc, .008), T(0, -d - .03, h + .04)); g.merge(rbox(w + .14, d + .08, .04, .010, 'STONE', sc, (0, -(d + .08) / 2 + .01, h + .02)))
    back = Geo(); xs = np.linspace(-(w / 2 - .07), w / 2 - .07, 7); zs = np.linspace(0, zA, 6); X, Z = np.meshgrid(xs, zs, indexing='ij'); back.merge(grid(np.stack([X, np.full(X.shape, -.006), Z], -1), 'PLASTER', ni, np.stack([X, Z], -1), flip=True))
    hp = np.c_[ar[:, 0], np.full(13, -.006), ar[:, 1] + zA]; back.add(np.r_[hp, [[0, -.006, zA]]], [[12, i + 1, i, -1] if False else [i, i + 1, 13, -1] for i in range(12)], 'PLASTER', ni); g.merge(back)
    t = np.linspace(0, TAU, 33)[:-1]; x = 16 * np.sin(t) ** 3; z = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); heart = np.c_[x, z] * .0062; hz = zA * .62 + .05
    hg = Geo(); prof = cat([(1.0, 0)], [(1.0, .004)], [(.94, .012)], [(.70, .020)], [(.0, .024)]); rings = [np.c_[heart[:, 0] * k_, np.full(len(heart), -.012 - dz), heart[:, 1] * k_ + hz] for k_, dz in prof]; P = np.stack(rings, 1); hg.merge(grid(P, 'CERAMIC', jitter(rng, col('#c23b3b', .1), .04), 'arc', closed_u=True).facing((0, -1, 0)))
    hg.merge(rbox(.22, .012, .22, .008, 'CERAMIC', col('#efe9dd', .1), (0, -.006, hz))); g.merge(hg)
    for s in (-1, 1):
        v = revolve(cat([(.015, 0)], bez((.018, .01), (.028, .03), (.016, .055), (.012, .07), 3), [(.014, .074)], [(.0005, .070)]), 'CERAMIC', jitter(rng, col('#efe6d6', .1), .04), 10); g.merge(v, T(s * .16, -d * .55, 0))
        for k in range(3):
            tip = np.array([s * .16 + rng.uniform(-.03, .03), -d * .55 + rng.uniform(-.02, .02), .13 + rng.uniform(0, .05)]); g.merge(rod(np.array([[s * .16, -d * .55, .06], tip]), .0015, 'LEAF', col('#5f6f3a', .3), 3))
            b = Geo()
            for j in range(5): b.merge(Geo().add(np.array([[0, 0, 0], [.008, -.005, .003], [.016, 0, .006], [.008, .005, .003]]), [[0, 1, 2, 3], [3, 2, 1, 0]], 'PETAL', jitter(rng, col(['#b8242f', '#efe6d6', '#b02a78'][k], .4), .05)), Rz(TAU * j / 5))
            g.merge(b, T(*tip) @ Rx(rng.uniform(-.5, .5)))
    lc = _iron(rng); lan = Geo(); lan.merge(revolve(cat([(.0005, 0)], [(.030, 0)], [(.032, .006)], [(.028, .010)], [(.0005, .010)]), 'IRON', lc, 10)); lan.merge(revolve([(.026, .010), (.026, .085)], 'GLASS', col('#f6efe0', .6), 10))
    lan.merge(revolve(cat([(.030, .085)], [(.032, .090)], bez((.030, .092), (.022, .11), (.010, .12), (.006, .135), 3), [(.0005, .14)]), 'IRON', lc, 10)); lan.merge(revolve([(.007, .010), (.008, .030), (.0005, .032)], 'CERAMIC', col('#efe6d2', .1), 8)); lan.merge(revolve(bez((.0005, .032), (.005, .034), (.004, .046), (.0004, .052), 3), 'LAMP', col('#ffb866', .7), 6))
    g.merge(lan, T(0, -d * .55, 0)); return age(g, seed, .06, wl=.3, z0=-.1, z1=.2, dirt=.4, dark=.1, wear=.1, base=.15), [light((0, -d * .55, .045), 1.5, (1, .70, .38), .015)]

# ------------------------------------------------------------------ cables, gutters
def cable(points, sag=.12, r=.006, seed=0, tint=col('#1c1b1a', .2)):
    """Electric cable hanging between consecutive points (wall clips at the points)."""
    rng = rng_(seed); P = np.asarray(points, float); g = Geo(); path = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a); s = sag * min(1, L / 3) * rng.uniform(.8, 1.2); t = np.linspace(0, 1, max(4, int(L / .25)) + 1)[1:, None]; q = a + (b - a) * t; q[:, 2] -= 4 * s * t[:, 0] * (1 - t[:, 0]); path += list(q)
    g.merge(rod(np.array(path), r, 'IRON', tint, 5))
    for p in P: g.merge(rbox(.020, .012, .028, .003, 'CERAMIC', col('#d9d2c2', .3), tuple(p + [0, .004, 0])))
    return g

def downspout_bracket(r=.055, seed=0, tint=None):
    """Iron collar holding a downspout of radius r; wall plane y=0, pipe axis at y=-(r+.04)."""
    rng = rng_(seed); c = tint or _iron(rng); off = r + .04; th = np.linspace(-.15, TAU + .15, 26); ring = np.c_[np.cos(th) * (r + .004), -off + np.sin(th) * (r + .004), np.zeros(26)]
    g = along(ring, rect_section(.004, .022), 'IRON', c, up=(0, 0, 1)); g.merge(bar(np.array([[0, 0, 0], [0, -off + r + .004, 0]]), .022, .008, 'IRON', c, .002, up=(0, 0, 1))); g.merge(rbox(.04, .006, .03, .002, 'IRON', c, (0, -.003, 0)))
    for s in (-1, 1): g.merge(revolve(cat([(.006, 0)], [(.006, .006)], [(.0005, .008)]), 'IRON', c, 6), T(s * .014, -off + r + .006, 0) @ Rx(math.pi / 2))
    return _aiw(g, seed, -.1, 0, .3)
