# -*- coding: utf-8 -*-
"""Canarian flora for Corralejo (P1 dunes & P4 Av. Maritima): Phoenix canariensis date palm, dune balancon
(Traganum moquinii), uvilla de mar (Zygophyllum fontanesii), aulaga (Launaea arborescens), coastal dune grass.
Registers additive GPU-instanced templates in plants_templates.REG (zero impact on Piazza plants).
Pure numpy, Z up, metres. Returns olw.plants_core.Plant."""
import math
import numpy as np
from .core import Geo, TAU, Rx, Ry, Rz, S, T, unit, fbm, apply
from .plants_core import Plant, Tpl, leaf_mesh, blade_mesh, kite_mesh, wood, frames, frame1, occlusion, leaf_tints, lerp, smooth, rgb, GOLD, UP
from .plants_templates import REG

Y = np.array([0.0, 1.0, 0.0]); Z = np.array([0.0, 0.0, 1.0])

def _reg(name):
    def deco(fn): REG[name] = fn; return fn
    return deco

# ================================================================ CANARIAN TEMPLATES (GPU-instanced)
@_reg('palm_frond')
def _tpl_palm_frond():
    """Phoenix canariensis arching pinnate frond (~2.35 m along +Y, drooping gently at tip, V-folded leaflets)."""
    r = np.random.default_rng(8101); t = Tpl('LEAF')
    L = 2.35; ns = 9; u = np.linspace(0, 1, ns)
    # gracefully arching rachis rising then weeping smoothly outward
    y = u * L * (1.0 - .09 * u ** 2.1)
    z = .24 * np.sin(np.pi * u ** .85) - .58 * u ** 2.35
    spine = np.c_[np.zeros(ns), y, z]
    rad = np.interp(u, [0, .15, .55, 1.0], [.024, .016, .010, .003])
    t.stick(spine, rad, tint=(.88, .92, .62), sides=4, flex=(.02, .95))
    # 20 pairs of V-folded lanceolate leaflets fanning cleanly along the rachis
    n_pairs = 20
    for i in range(n_pairs):
        f = .08 + .90 * (i / (n_pairs - 1))
        # interpolate position & tangent along spine
        p = np.array([0.0, float(np.interp(f, u, y)), float(np.interp(f, u, z))])
        df = .02; p2 = np.array([0.0, float(np.interp(min(1, f + df), u, y)), float(np.interp(min(1, f + df), u, z))])
        tan = unit(p2 - p); side_n = unit(np.cross(tan, Z)); up_n = unit(np.cross(side_n, tan))
        env = math.sin(math.pi * (.14 + .82 * f)) ** .75
        ll = (.44 * env + .08) * float(r.uniform(.92, 1.08))
        ww = .034 * (.65 + .35 * env)
        for sgn in (-1, 1):
            # leaflets angle forward along rachis & slightly upward in a crisp V-trough, drooping at tips
            sweep_a = lerp(.88, .42, f) + float(r.normal(0, .06))
            v_lift = lerp(.36, .14, f) + float(r.normal(0, .05))
            d = unit(tan * math.cos(sweep_a) + side_n * (sgn * math.sin(sweep_a)) + up_n * v_lift)
            nrm = unit(up_n * .85 - side_n * (sgn * .35))
            c = lerp(np.array([.84, .89, .78]), np.array([1.0, 1.0, .86]), f) * float(r.uniform(.90, 1.05))
            fl0 = .08 + .65 * f; fl1 = min(1.0, fl0 + .35)
            t.add(blade_mesh(ll, ww, bend=lerp(.25, .62, env) + float(r.uniform(-.08, .12)), k=2, tipc=(1.0, 1.0, .86), basec=(.78, .86, .68)),
                  frame1(p, d, nrm), c, (fl0, fl1))
    # terminal spear leaflet
    t.add(blade_mesh(.24, .026, bend=.35, k=2, tipc=(1.0, 1.0, .86), basec=(.82, .88, .70)), frame1(spine[-1], unit(spine[-1] - spine[-2]), Z), (.96, .98, .86), (.85, 1.0))
    return t.g

@_reg('palm_frond_dry')
def _tpl_palm_frond_dry():
    """Shorter golden-straw dry lower skirt frond (~1.15 m) hanging under the palm crownshaft."""
    r = np.random.default_rng(8102); t = Tpl('LEAF')
    L = 1.15; ns = 6; u = np.linspace(0, 1, ns)
    spine = np.c_[np.zeros(ns), u * L * .85, -.45 * u ** 1.7]
    t.stick(spine, np.linspace(.018, .004, ns), tint=(.82, .72, .50), sides=3, flex=(.02, .45))
    for i in range(11):
        f = .12 + .84 * (i / 10.0)
        p = np.array([0.0, float(np.interp(f, u, spine[:, 1])), float(np.interp(f, u, spine[:, 2]))])
        for sgn in (-1, 1):
            d = unit([sgn * .62, .58, -.48 + float(r.normal(0, .10))])
            ll = (.26 * math.sin(math.pi * (.15 + .80 * f)) + .07) * float(r.uniform(.85, 1.12))
            t.add(blade_mesh(ll, .028, bend=.55, k=1, tipc=(.95, .86, .62), basec=(.74, .62, .44)),
                  frame1(p, d, Z), np.array([.95, .90, .78]) * float(r.uniform(.88, 1.06)), (.10 + .35 * f, .75))
    return t.g

@_reg('leaf_balancon')
def _tpl_balancon():
    """Traganum moquinii (balancon): dense bushy olive-sage coastal dune spray with plump overlapping foliage."""
    r = np.random.default_rng(8103); t = Tpl('LEAF'); L = .30
    pts = np.array([(0, 0, 0), (.012, L * .36, .012), (-.008, L * .72, .018), (.006, L, .010)])
    t.stick(pts, (.0048, .0036, .0024, .0014), (.62, .62, .48), sides=3, flex=(.0, .22))
    for i in range(26):
        u = .06 + .92 * (i / 25.0)
        p = np.array([float(np.interp(u, [0, .36, .72, 1], pts[:, c])) for c in range(3)])
        a = i * GOLD + float(r.normal(0, .24)); e = lerp(1.28, .35, u) + float(r.normal(0, .18))
        rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad)
        nrm = unit(Z * .62 + rad * .58 + r.normal(0, .28, 3))
        ll = float(r.uniform(.068, .108)) * (1.0 - .18 * u)
        c = lerp(np.array([.74, .82, .70]), np.array([1.0, 1.0, .90]), u) * float(r.uniform(.88, 1.06))
        t.add(kite_mesh(ll, ll * float(r.uniform(.54, .72)), .44, float(r.uniform(.10, .22)), basec=(.78, .85, .72), midc=.96, tipc=(1.0, 1.0, .92)),
              frame1(p, d, nrm), c, (.06 + .22 * u, .58))
    return t.g

@_reg('leaf_uvilla')
def _tpl_uvilla():
    """Zygophyllum fontanesii (uvilla de mar): plump succulent yellow-green/amber coastal dune sprig."""
    r = np.random.default_rng(8104); t = Tpl('LEAF'); L = .18
    t.stick([(0, 0, 0), (.006, L * .5, .006), (0, L, .004)], (.004, .003, .0016), (.78, .76, .58), sides=3, flex=(0, .18))
    for i in range(12):
        u = .14 + .82 * (i / 11.0); a = i * GOLD; e = lerp(1.1, .35, u)
        rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad)
        p = np.array([0, L * u, .005 * math.sin(math.pi * u)]) + rad * .006
        c = lerp(np.array([.80, .86, .68]), np.array([1.0, .96, .76]), u) * float(r.uniform(.90, 1.06))
        t.blob(float(r.uniform(.014, .022)), (1.0, 1.55, .95), p + d * .022, c, sub=0, flex=.18 + .25 * u)
    return t.g

@_reg('twig_aulaga')
def _tpl_aulaga():
    """Launaea arborescens (aulaga): tangled silvery-olive thorny coastal dune cushion sprig."""
    r = np.random.default_rng(8105); t = Tpl('LEAF'); L = .24
    pts = np.array([(0, 0, 0), (.024, L * .34, .016), (-.018, L * .68, .028), (.012, L, .020)])
    t.stick(pts, (.0042, .0032, .0022, .0012), (.86, .88, .80), sides=3, flex=(0, .28))
    for i in range(9):
        u = .18 + .78 * (i / 8.0); p = np.array([float(np.interp(u, [0, .34, .68, 1], pts[:, c])) for c in range(3)])
        a = i * GOLD + float(r.normal(0, .3)); rad = np.array([math.cos(a), 0, math.sin(a)])
        d = unit(.55 * Y + .85 * rad + np.array([0, 0, .25]))
        q1 = p + d * float(r.uniform(.045, .085))
        t.stick([p, q1], (.0024, .0009), np.array([.92, .94, .86]) * float(r.uniform(.86, 1.06)), sides=3, flex=(.05, .35))
        if i % 2 == 0:
            t.add(blade_mesh(.038, .011, bend=.25, k=1, tipc=(1, 1, .92), basec=(.82, .86, .76)), frame1(p, d, Z), (.92, .95, .86), (.1, .45))
    return t.g

@_reg('tuft_dune')
def _tpl_tuft_dune():
    """Pale golden-olive coastal dune sea-grass clump (grows +Z from sand surface)."""
    r = np.random.default_rng(8106); t = Tpl('GRASS')
    for i in range(13):
        a = i * GOLD + float(r.normal(0, .20)); tilt = float(r.uniform(.22, .72))
        d = unit([math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)])
        rad = np.array([math.cos(a), math.sin(a), 0.0]); nrm = unit(np.cross(np.cross(d, rad), d))
        ll = float(r.uniform(.22, .42)); ww = float(r.uniform(.014, .022))
        c = lerp(np.array([.86, .84, .68]), np.array([1.0, .96, .78]), float(r.random()))
        t.add(blade_mesh(ll, ww, bend=float(r.uniform(.45, .95)), k=2, tipc=(1.0, .96, .74), basec=(.76, .74, .56)),
              frame1(rad * float(r.uniform(0, .04)), d, nrm), c, (.05, .95))
    return t.g

# ================================================================ CANARIAN PLANT BUILDERS
def canarian_palm(seed=0, h=6.4, lean=.06, crown_scale=1.0):
    """Hero Canarian Date Palm (Phoenix canariensis, ref. 04): textured diamond-scarred trunk with root flare,
    bulbous pineapple crownshaft, 36 arching GPU-instanced green pinnate fronds + 10 hanging dry lower fronds."""
    rng = np.random.default_rng(seed); pl = Plant()
    n = 16; u = np.linspace(0, 1, n); la = float(rng.uniform(0, TAU))
    # graceful slight coastal lean curving gently back upright toward the crown
    bend = np.sin(np.pi * u * .82) * h * lean
    dx = math.cos(la) * bend + .05 * np.sin(u * 4.2 + seed)
    dy = math.sin(la) * bend + .05 * np.cos(u * 3.7 + seed)
    path = np.c_[dx, dy, u * h]
    # thick sturdy Phoenix canariensis trunk (0.30 m radius flaring to 0.44 m at base and 0.40 m bulbous crownshaft!)
    rad = np.interp(u, [0.0, .10, .35, .82, .93, .98, 1.0], [.36, .27, .25, .24, .34, .37, .22])
    trunk_c = rgb('#7b6d5c') * float(rng.uniform(.92, 1.06))
    crown_c = rgb('#655848') * float(rng.uniform(.92, 1.06))
    # diamond-patterned bark using opposing helical lobes + gnarl
    pl.static.merge(wood(path, rad, 'BARK', trunk_c, seed=seed + 3, sides=12, gnarl=.11, wl=.18, lobes=7, lobe_amp=.065, twist=6.2, flare=.24, flare_h=.45, flare_lobes=6, tint2=crown_c, cap=True))
    # subtle ring of dry woody petiole boots around the bulbous crownshaft
    top = path[-1]; top_d = unit(path[-1] - path[-3])
    # dry hanging skirt fronds tucked right under the green crown
    M_dry, T_dry = [], []
    for i in range(10):
        a = i * (TAU / 10.0) + float(rng.normal(0, .14))
        pitch = float(rng.uniform(-.92, -.56))
        d = unit([math.cos(a) * math.cos(pitch), math.sin(a) * math.cos(pitch), math.sin(pitch)])
        o = top + np.array([math.cos(a) * .28, math.sin(a) * .28, -.28 + float(rng.uniform(-.06, .06))])
        sc = crown_scale * float(rng.uniform(.82, 1.08))
        M_dry.append(frame1(o, d, UP, sc))
        T_dry.append(rgb('#b89b62') * float(rng.uniform(.86, 1.08)))
    pl.put('palm_frond_dry', np.array(M_dry), np.array(T_dry))
    # 44 arching green pinnate fronds in 3 lush Phoenix canariensis tiers
    M_fr, T_fr, L_pos = [], [], []
    tiers = [
        (10, (.86, 1.18), (.78, .94), ('#699345', '#7ea850')),   # inner upright spears
        (19, (.28, .74),  (1.02, 1.22), ('#4b7635', '#648f42')), # main spreading arch
        (15, (-.20, .24), (.96, 1.15), ('#3d622d', '#547838')),  # mature lower sweep
    ]
    idx_g = 0
    for cnt, (p0, p1), (s0, s1), pal in tiers:
        for i in range(cnt):
            a = idx_g * GOLD + float(rng.normal(0, .10)); idx_g += 1
            pitch = float(rng.uniform(p0, p1))
            d = unit([math.cos(a) * math.cos(pitch), math.sin(a) * math.cos(pitch), math.sin(pitch)])
            o = top + np.array([math.cos(a) * .16, math.sin(a) * .16, -.12 + .18 * max(0.0, pitch)])
            sc = crown_scale * float(rng.uniform(s0, s1))
            # gentle natural roll of frond plane
            up_v = unit(UP + np.array([-math.sin(a), math.cos(a), 0.0]) * float(rng.normal(0, .18)))
            M_fr.append(frame1(o, d, up_v, sc)); L_pos.append(o + d * (1.2 * sc))
            base_c = lerp(rgb(pal[0]), rgb(pal[1]), float(rng.random())) * float(rng.uniform(.90, 1.06))
            T_fr.append(base_c)
    pl.put('palm_frond', np.array(M_fr), np.array(T_fr))
    return pl

def balancon_bush(seed=0, r=1.15, h=.82, wind_dir=(-.34, -.94)):
    """Corralejo dune balancon (Traganum moquinii, refs 05, 06, 07): lush dense rounded dark-olive pillow mound
    sitting tightly atop its sculpted nebka sand mound with woody interior branches tucked cleanly inside."""
    rng = np.random.default_rng(seed); pl = Plant()
    wd = unit(np.array([wind_dir[0], wind_dir[1], 0.0]))
    # compact woody skeleton tucked strictly inside the foliage cushion
    n_br = int(rng.integers(6, 9))
    for i in range(n_br):
        a = i * (TAU / n_br) + float(rng.normal(0, .25))
        dir2 = unit(np.array([math.cos(a), math.sin(a), 0.0]) + wd * .24)
        ll = r * float(rng.uniform(.42, .68)); hh = h * float(rng.uniform(.32, .62))
        p0 = np.array([0.0, 0.0, -.12])
        p1 = dir2 * (ll * .48) + np.array([0, 0, hh * .46])
        p2 = dir2 * (ll * .90) + np.array([0, 0, hh * .82])
        pl.static.merge(wood([p0, p1, p2], [.032, .018, .008], 'BARKOLIVE', rgb('#544d3e'), seed=seed + i * 7, sides=5, gnarl=.14))
    # lush dense pillow-dome foliage cloud hugging the sand mound (refs 05, 07)
    n_sprays = max(72, int(round(118 * (r / 1.15) ** 1.5)))
    Ms, Ps, Ds = [], [], []
    for i in range(n_sprays):
        a = i * GOLD + float(rng.normal(0, .20))
        rad_f = float(rng.random()) ** .52
        lobe = 1.0 + .16 * math.sin(a * 3 + seed) + .10 * math.cos(a * 5 - seed * 1.3)
        rr = r * .92 * rad_f * lobe
        xy = np.array([math.cos(a) * rr, math.sin(a) * rr, 0.0]) + wd * (r * .14 * rad_f)
        dome = math.sqrt(max(.02, 1.0 - min(.98, (rad_f * .96) ** 2)))
        zz = h * dome * float(rng.uniform(.62, 1.04)) - .08 * rad_f ** 2
        o = xy + np.array([0.0, 0.0, max(-.04, zz - .06)])
        d = unit(xy * .82 + np.array([0.0, 0.0, h * (.48 + .52 * (1.0 - rad_f))]) + wd * .18 + rng.normal(0, .20, 3))
        sc = float(rng.uniform(1.05, 1.62)) * (r / 1.15) ** .32
        Ms.append(frame1(o, d, UP, sc)); Ps.append(o); Ds.append(d)
    Ps = np.array(Ps); Ds = np.array(Ds)
    occ = occlusion(Ps, r * .48, Ds, up=.65)
    # rich dark-olive to sunlit sage Corralejo dune balancon palette (high contrast against pale cream sand, ref 07!)
    tints = leaf_tints(rng, 1.0 - occ, ['#27321d', '#39482a', '#4f603a', '#6a794f'], dv=.08, dh=.014, dead=.05, deadc=('#8d7d52', '#706342'))
    pl.put('leaf_balancon', np.array(Ms), tints)
    return pl

def uvilla_clump(seed=0, r=.52, h=.34):
    """Low succulent coastal dune cushion (Zygophyllum fontanesii)."""
    rng = np.random.default_rng(seed); pl = Plant()
    n = max(14, int(round(22 * (r / .50) ** 1.4)))
    Ms, Ps = [], []
    for i in range(n):
        a = i * GOLD + float(rng.normal(0, .25)); rf = float(rng.random()) ** .55
        rr = r * rf; z = h * math.sqrt(max(.05, 1.0 - rf * rf)) * float(rng.uniform(.7, 1.05))
        o = np.array([math.cos(a) * rr, math.sin(a) * rr, max(.01, z - .04)])
        d = unit(o * np.array([.8, .8, 1.4]) + rng.normal(0, .2, 3))
        Ms.append(frame1(o, d, UP, float(rng.uniform(.85, 1.25)))); Ps.append(o)
    occ = occlusion(np.array(Ps), r * .5, up=.7)
    tints = leaf_tints(rng, 1.0 - occ, ['#566335', '#748244', '#949450', '#aa9958'], dv=.08)
    pl.put('leaf_uvilla', np.array(Ms), tints)
    return pl

def aulaga_shrub(seed=0, r=.62, h=.42):
    """Spiny silvery-olive coastal dune cushion (Launaea arborescens)."""
    rng = np.random.default_rng(seed); pl = Plant()
    n = max(16, int(round(26 * (r / .60) ** 1.4)))
    Ms, Ps = [], []
    for i in range(n):
        a = i * GOLD + float(rng.normal(0, .25)); rf = float(rng.random()) ** .58
        rr = r * rf; z = h * math.sqrt(max(.05, 1.0 - rf * rf)) * float(rng.uniform(.72, 1.05))
        o = np.array([math.cos(a) * rr, math.sin(a) * rr, max(.01, z - .04)])
        d = unit(o * np.array([.9, .9, 1.1]) + rng.normal(0, .22, 3))
        Ms.append(frame1(o, d, UP, float(rng.uniform(.85, 1.30)))); Ps.append(o)
    occ = occlusion(np.array(Ps), r * .5, up=.7)
    tints = leaf_tints(rng, 1.0 - occ, ['#525949', '#6c7361', '#888f7a', '#a1a48e'], dv=.08)
    pl.put('twig_aulaga', np.array(Ms), tints)
    return pl

def dune_grass_scatter(pts, seed=0):
    """Scatter coastal dune sea-grass clumps vertically at 3D points `pts` (n,3)."""
    rng = np.random.default_rng(seed); pl = Plant(); pts = np.atleast_2d(np.asarray(pts, float))
    if not len(pts): return pl
    Ms, Ts = [], []
    pal = ['#7a8056', '#949363', '#aba26f', '#bfb07b']
    for p in pts:
        yaw = float(rng.uniform(0, TAU)); sc = float(rng.uniform(.78, 1.35))
        m = T(*p) @ Rz(yaw) @ S(sc, sc, sc * float(rng.uniform(.85, 1.15)))
        Ms.append(m); Ts.append(rgb(pal[int(rng.integers(len(pal)))]) * float(rng.uniform(.90, 1.08)))
    pl.put('tuft_dune', np.array(Ms), np.array(Ts))
    return pl

@_reg('leaf_ficus')
def _tpl_ficus():
    """Glossy deep-emerald Ficus microcarpa spray for Av. del Carmen clipped round-canopy street trees (ref. 02)."""
    r = np.random.default_rng(8107); t = Tpl('LEAF'); L = .34
    pts = np.array([(0, 0, 0), (.01, L * .4, .012), (-.008, L * .75, .016), (.005, L, .008)])
    t.stick(pts, (.005, .0038, .0024, .0014), (.46, .42, .34), sides=3, flex=(.0, .18))
    for i in range(28):
        u = .08 + .90 * (i / 27.0)
        p = np.array([float(np.interp(u, [0, .4, .75, 1], pts[:, c])) for c in range(3)])
        a = i * GOLD + float(r.normal(0, .22)); e = lerp(1.22, .38, u) + float(r.normal(0, .16))
        rad = np.array([math.cos(a), 0, math.sin(a)]); d = unit(math.cos(e) * Y + math.sin(e) * rad)
        nrm = unit(Z * .65 + rad * .55 + r.normal(0, .25, 3))
        ll = float(r.uniform(.076, .118)) * (1.0 - .14 * u)
        c = lerp(np.array([.66, .80, .54]), np.array([.98, 1.0, .80]), u) * float(r.uniform(.88, 1.06))
        t.add(kite_mesh(ll, ll * float(r.uniform(.58, .76)), .46, float(r.uniform(.10, .20)), basec=(.72, .84, .60), midc=.96, tipc=(1.0, 1.0, .86)),
              frame1(p, d, nrm), c, (.05 + .20 * u, .48))
    return t.g

def ficus_tree(seed=0, h=3.95, r=1.45):
    """Clipped umbrella/round-canopy Ficus street tree lining Av. del Carmen (ref. 02 left side!).
    Straight grey-brown smooth trunk rising to ~2.1 m, splitting into 4 short boughs inside a crisp rounded
    clipped emerald dome canopy (GPU-instanced leaf_ficus sprays)."""
    rng = np.random.default_rng(seed); pl = Plant()
    z_fork = h * .50
    trunk_pts = np.array([[0, 0, -.04], [float(rng.normal(0, .02)), float(rng.normal(0, .02)), z_fork * .5], [0, 0, z_fork]])
    pl.static.merge(wood(trunk_pts, [.125, .105, .092], 'BARK', rgb('#665d52'), seed=seed, sides=7, gnarl=.05))
    # 5 primary boughs splaying inside the clipped crown
    for k in range(5):
        a = k * TAU / 5 + float(rng.uniform(-.2, .2))
        p0 = np.array([0, 0, z_fork - .08])
        p1 = np.array([math.cos(a) * r * .36, math.sin(a) * r * .36, z_fork + (h - z_fork) * .35])
        p2 = np.array([math.cos(a) * r * .68, math.sin(a) * r * .68, z_fork + (h - z_fork) * .62])
        pl.static.merge(wood([p0, p1, p2], [.062, .036, .016], 'BARK', rgb('#5e554a'), seed=seed + 11 + k, sides=5, gnarl=.06))
    # dense neatly-trimmed lollipop/mushroom-dome canopy (flat clipped underside at z_fork, lush domed top up to h, ref. 02!)
    zc = z_fork + (h - z_fork) * .48; hz = (h - z_fork) * .54
    n_spr = 236
    Ms, Ps, Ds = [], [], []
    for i in range(n_spr):
        u = (i + .5) / n_spr
        # tightly packed outer pruned shell + full interior fill so silhouette reads crisp like clipped Corralejo ficus!
        shell = .50 + .50 * (float(rng.random()) ** .32)
        cos_t = 1.0 - 1.62 * u                                    # -0.62 (flat pruned bottom) .. +1.0 (rounded top dome)
        sin_t = math.sqrt(max(0.0, 1.0 - cos_t * cos_t))
        a = i * GOLD + float(rng.normal(0, .12))
        rad_xy = r * sin_t * shell * (1.0 + .04 * math.sin(a * 4 + seed))
        zz = zc + (hz * cos_t * shell if cos_t >= 0 else hz * .42 * cos_t * shell)
        o = np.array([math.cos(a) * rad_xy, math.sin(a) * rad_xy, max(z_fork + .04, zz)])
        d = unit(np.array([math.cos(a) * sin_t, math.sin(a) * sin_t, max(-.18, cos_t * .85)]) + rng.normal(0, .14, 3))
        sc = float(rng.uniform(1.42, 1.88))
        Ms.append(frame1(o, d, UP, sc)); Ps.append(o); Ds.append(d)
    Ps = np.array(Ps); Ds = np.array(Ds)
    occ = occlusion(Ps, r * .55, Ds, up=.60)
    tints = leaf_tints(rng, 1.0 - occ, ['#223f19', '#305822', '#44742a', '#609236'], dv=.08, dh=.012)
    pl.put('leaf_ficus', np.array(Ms), tints)
    return pl


def clipped_ficus(seed=0, h=3.7, r=1.2):
    """Clipped ficus of Av. del Carmen as in the Corralejo video: straight clean grey trunk up to 1.9-2.1 m, then a full
    ellipsoid crown (semi-axes r, r, 0.85 r, top at h) pruned flat underneath, dense with fresh green leaf_ficus sprays.
    ficus_tree (Roma) stays as it is."""
    rng = np.random.default_rng(seed); pl = Plant()
    c = .85 * r; zc = h - c; z_cut = float(np.clip(zc - .62 * c, 1.9, 2.1)); r_cut = r * math.sqrt(max(0.0, 1 - ((z_cut - zc) / c) ** 2))
    trunk = np.array([[0, 0, -.04], [float(rng.normal(0, .008)), float(rng.normal(0, .008)), z_cut * .5], [0, 0, z_cut + .35]])
    pl.static.merge(wood(trunk, [.115, .098, .085], 'BARK', rgb('#7a746b'), seed=seed, sides=8, gnarl=.015))
    for k in range(4):                                             # short boughs hidden inside the crown
        a = k * TAU / 4 + float(rng.uniform(-.3, .3))
        pts = [[0, 0, z_cut + .25], [math.cos(a) * r * .28, math.sin(a) * r * .28, zc - .05], [math.cos(a) * r * .50, math.sin(a) * r * .50, zc + .25]]
        pl.static.merge(wood(np.array(pts), [.055, .034, .016], 'BARK', rgb('#6e685f'), seed=seed + 11 + k, sides=5, gnarl=.04))
    Ms, Ps, Ds = [], [], []; n_shell, n_bot = 340, 60
    for i in range(n_shell):                                       # Fibonacci shell over the WHOLE ellipsoid + interior fill, kept above the cut
        cos_t = 1.0 - 2.0 * (i + .5) / n_shell; sin_t = math.sqrt(max(0.0, 1 - cos_t * cos_t)); a = i * GOLD + float(rng.normal(0, .10))
        shell = .55 + .45 * float(rng.random()) ** .30
        o = np.array([math.cos(a) * sin_t * r * shell, math.sin(a) * sin_t * r * shell, zc + cos_t * c * shell])
        if o[2] < z_cut + .06: continue
        d = unit(np.array([o[0] / r ** 2, o[1] / r ** 2, (o[2] - zc) / c ** 2]) + rng.normal(0, .12, 3))
        Ms.append(frame1(o, d, UP, float(rng.uniform(1.42, 1.82)))); Ps.append(o); Ds.append(d)
    for k in range(n_bot):                                         # the flat clipped underside
        rr = r_cut * .94 * math.sqrt((k + .5) / n_bot); a = k * GOLD
        o = np.array([math.cos(a) * rr, math.sin(a) * rr, z_cut + .06]); d = unit(np.array([0, 0, -1.0]) + rng.normal(0, .22, 3))
        Ms.append(frame1(o, d, UP, float(rng.uniform(1.42, 1.82)))); Ps.append(o); Ds.append(d)
    Ps = np.array(Ps); Ds = np.array(Ds)
    occ = occlusion(Ps, r * .55, Ds, up=.60)
    pl.put('leaf_ficus', np.array(Ms), leaf_tints(rng, 1.0 - occ, ['#5f8a3c', '#668f40', '#6d9a45'], dv=.07, dh=.010))
    return pl
