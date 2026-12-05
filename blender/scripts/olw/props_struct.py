# -*- coding: utf-8 -*-
"""Pergola: aged timber (or iron) posts, beams with shaped ends, rafters, knee braces, slight sag. The vine is made elsewhere."""
from .props_util import *

def _post_wood(p0, h, s, wt, rng, sd):
    g = rbox(s, s, h, .008, 'WOOD', wt, (0, 0, h / 2), h=1, sub=(1, 1, 4), fn=lambda P: wobble(P, .004, .5, sd)); g = Geo().merge(uv_swap(g), None); return Geo().merge(g, T(*p0))

def _beam(a, b, w, t, wt, rng, sag=.012, cut=True):
    """Beam from a to b (horizontal), with ogee-shaped cut ends and a slight sag."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); x = (b - a) / L; n = max(4, int(L / .35))
    u = np.linspace(-L / 2, L / 2, n + 1); P = np.c_[u, np.zeros(n + 1), -sag * (1 - (2 * u / L) ** 2)]; sc = np.ones((n + 1, 2))
    if cut: sc[0, 0] = sc[-1, 0] = .55; P[0, 2] -= t * .22; P[-1, 2] -= t * .22
    g = along(P, rect_section(t, w, .006), 'WOOD', wt, up=(0, 0, 1), scale=sc)
    uv_rand(g, rng); y = np.cross([0, 0, 1], x); return Geo().merge(g, frame((a + b) / 2, x, y, (0, 0, 1)))

def _brace(p, q, s, wt): return along(np.array([p, q]), rect_section(s, s * .8, .004), 'WOOD', wt, up=(0, 0, 1), tip=.003)

def pergola(w=3.2, d=2.4, h=2.55, seed=0, kind='wood', wall=False, rafter_step=.48):
    """Pergola over a w x d footprint (origin = ground centre, front -Y). wall=True: no back posts, a ledger fixed to a wall at y=+d/2.
    kind 'wood' (aged timber) or 'iron' (slender columns, flat bars, scrolls)."""
    rng = rng_(seed); g = Geo(); sd = int(rng.integers(1e6)); wt = jitter(rng, col('#6e6254' if kind == 'wood' else 'iron', .3), .06)
    nx = 2 + max(0, int((w - .3) / 3.2)); xs = np.linspace(-w / 2 + .1, w / 2 - .1, nx); ys = [-d / 2 + .1] + ([] if wall else [d / 2 - .1])
    if kind == 'wood':
        s = .12
        for y in ys:
            for x in xs: g.merge(_post_wood((x, y, 0), h, s, jitter(rng, wt, .06), rng, sd + int(x * 10)))
            g.merge(_beam((-w / 2 - .25, y, h + .085), (w / 2 + .25, y, h + .085), .17, .075, jitter(rng, wt, .05), rng))
            for x in xs:
                for sx in (-1, 1):
                    if (x + sx * .5 < -w / 2) or (x + sx * .5 > w / 2): continue
                    g.merge(_brace((x + sx * .06, y, h - .42), (x + sx * .45, y, h + .005), .07, jitter(rng, wt, .06)))
        if wall: g.merge(_beam((-w / 2, d / 2 - .03, h + .17), (w / 2, d / 2 - .03, h + .17), .16, .07, jitter(rng, wt, .05), rng, .0))
        for x in np.arange(-w / 2 + .05, w / 2 - .04, rafter_step):
            y0 = -d / 2 - .25; y1 = d / 2 - (.06 if wall else -.25); rf = _beam((x + rng.uniform(-.01, .01), y0, h + .17 + .055), (x, y1, h + .17 + .055), .13, .055, jitter(rng, wt, .07), rng, .01)
            g.merge(rf)
        for y in ys:
            for x in xs: g.merge(rbox(.16, .16, .03, .006, 'STONE', jitter(rng, col('travertine', .3), .05), (x, y, .015)))
        return age(g, seed, .10, wl=.4, z0=0, z1=.5, dirt=.5, dark=.22, wear=.18, crev=.3, base=.25, stain=col('#5e574b'), hue=.012)
    c = wt; s = .045
    for y in ys:
        for x in xs:
            g.merge(revolve(cat([(.07, 0)], [(.07, .03)], [(.05, .05)], [(.032, .09)], [(.026, h - .12)], [(.040, h - .08)], [(.055, h - .04)], [(.055, h)], [(.03, h + .01)]), 'IRON', c, 14))
        g.merge(bar(np.array([[-w / 2 - .1, y, h + .03], [w / 2 + .1, y, h + .03]]), .012, .07, 'IRON', c, .003, up=(0, 0, 1)))
        for x in xs:
            for sx in (-1, 1):
                if (x + sx * .4 < -w / 2) or (x + sx * .4 > w / 2): continue
                sc = np.r_[bez((0, -.34), (.02, -.10), (.20, -.05), (.34, 0), 8)]; g.merge(along(in_plane(sc * [sx, 1], (x, y, h), (1, 0, 0), (0, 0, 1)), rect_section(.012, .006), 'IRON', c, up=(0, 1, 0)))
    if wall: g.merge(bar(np.array([[-w / 2, d / 2 - .02, h + .06], [w / 2, d / 2 - .02, h + .06]]), .012, .06, 'IRON', c, .003, up=(0, 0, 1)))
    for x in np.arange(-w / 2 + .05, w / 2 - .04, rafter_step * .8): g.merge(bar(np.array([[x, -d / 2 - .15, h + .075], [x, d / 2 - (.02 if wall else -.15), h + .075]]), .010, .03, 'IRON', c, .002, up=(0, 0, 1)))
    return age(g, seed, .10, wl=.3, z0=0, z1=.3, dirt=.5, dark=.12, wear=.25, wear_c=col('#5c5148'), crev=.3, base=.2, stain=col('#54402f'))
