# -*- coding: utf-8 -*-
"""The building site on the north side of C. Palangre (purple on Daniele's map of 11/12/2026; Street View photos 05-08 in
riferimenti/luoghi/corralejo/vie_casa/): a bare concrete frame with scaffolding and green safety nets on the west, a
yellow-walled shell with a yellow roof membrane on the east (the yellow block of the map), a tower crane, white hoarding
on the street with a mesh gate, yellow mobile barriers on the sidewalk, a skip and pallets of blocks. No logos or writing.
Local Corralejo coordinates (x east, y north); everything stands on the town plateau (z = 0)."""
import math
import numpy as np
from .core import *
from .props_util import rng_, rbox, rod, revolve, light
from .lungomare import col_box

CONC = hexc('#aaa79f', .10); CONC_D = hexc('#8f8c86', .12); BLOCK_C = hexc('#b4b1aa', .10); YEL = hexc('#d9b04a', .08)
IRON_C = hexc('#8e959c', .10); NET = hexc('#3e5c45', .10); CRANE = hexc('#d8662c', .08); WOOD_C = hexc('#a98a5c', .16)
X0, X1, Y0, Y1 = -54.9, -34.4, 36.75, 45.95          # site fence
H_FL = 3.1                                            # storey height


def _frame(g, x0, x1, y0, y1, nx, ny, levels, tag):
    """Concrete columns and slabs: a ground slab and `levels` floors above it. -> list of the column x and y."""
    xs, ys = np.linspace(x0 + .15, x1 - .15, nx), np.linspace(y0 + .15, y1 - .15, ny)
    g.merge(rbox(x1 - x0, y1 - y0, .30, .02, 'STONEFINE', CONC_D, ((x0 + x1) / 2, (y0 + y1) / 2, .15), sub=(4, 3, 1)))
    for k in range(1, levels + 1):
        z = k * H_FL
        g.merge(rbox(x1 - x0 + .1, y1 - y0 + .1, .26, .02, 'STONEFINE', CONC, ((x0 + x1) / 2, (y0 + y1) / 2, z), sub=(4, 3, 1)))
        for cx in xs:
            for cy in ys:
                g.merge(rbox(.30, .30, H_FL - .26, .015, 'STONEFINE', CONC, (cx, cy, z - H_FL / 2 + .02), sub=(1, 1, 5)))
    return xs, ys


def _scaffold(g, rng, x0, x1, y, z1, out=-1):
    """Tube scaffolding along a facade at y (standing on the street side, out = -1 for south), planks at each storey."""
    ya, yb = y + out * .25, y + out * 1.15
    for x in np.arange(x0, x1 + .01, 2.05):
        for yy in (ya, yb): g.merge(rod(np.array([[x, yy, 0.0], [x, yy, z1]]), .024, 'IRON', IRON_C, 6))
    for z in np.arange(1.0, z1 + .01, 2.0):
        for yy in (ya, yb): g.merge(rod(np.array([[x0, yy, z], [x1, yy, z]]), .022, 'IRON', IRON_C, 6))
    for k, x in enumerate(np.arange(x0, x1 - 2.0, 2.05)):          # diagonal braces on the outer plane
        g.merge(rod(np.array([[x, yb, 1.0 + (k % 2) * 2.0], [x + 2.05, yb, 3.0 - (k % 2) * 2.0 + 2.0 * (k % 3 == 2)]]), .018, 'IRON', IRON_C, 6))
    for z in np.arange(H_FL, z1, H_FL):
        g.merge(rbox(x1 - x0, .9, .05, .01, 'WOOD', jitter(rng, WOOD_C, .05, .01), ((x0 + x1) / 2, (ya + yb) / 2, z + .02), sub=(6, 1, 1)))


def _crane(g, sk, x, y, h=15.6, jib=14.5, cjib=5.0):
    """Tower crane: lattice mast, slewing cab, A-frame head with ties, jib east over the site, counter-jib with weights."""
    s = .70
    g.merge(rbox(1.9, 1.9, .6, .03, 'STONEFINE', CONC_D, (x, y, .3)))
    C = [(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)]
    for cx, cy in C: g.merge(rod(np.c_[np.full(9, cx), np.full(9, cy), np.linspace(.6, h, 9)], .055, 'PAINTMETAL', CRANE, 6))
    for z in np.arange(.6, h - .1, 1.4):
        for i in range(4):
            a, b = C[i], C[(i + 1) % 4]
            g.merge(rod(np.array([[a[0], a[1], z], [b[0], b[1], z + 1.4]]), .03, 'PAINTMETAL', CRANE, 5))
            g.merge(rod(np.array([[a[0], a[1], z], [b[0], b[1], z]]), .03, 'PAINTMETAL', CRANE, 5))
    zt = h + .5
    g.merge(revolve([(.95, h), (.95, zt), (.001, zt)], 'PAINTMETAL', CRANE, 16))
    g.merge(rbox(1.5, 1.2, 1.5, .05, 'PAINTMETAL', hexc('#e9e5dc', .06), (x + .4, y - 1.25, zt + .75)))
    g.merge(rbox(.04, 1.0, .9, .01, 'GLASS', hexc('#9fb4c2', .12), (x + 1.17, y - 1.25, zt + .9)))
    zj = zt + .3; top = zj + 4.2
    for dx in (-.45, .45): g.merge(rod(np.array([[x + dx, y, zj], [x, y, top]]), .06, 'PAINTMETAL', CRANE, 6))
    for dy in (-.45, .45): g.merge(rod(np.array([[x, y + dy, zj], [x, y, top]]), .06, 'PAINTMETAL', CRANE, 6))
    for sgn, L in ((1, jib), (-1, cjib)):                            # triangular lattice: two low chords and one top chord
        e = x + sgn * L
        for dy in (-.42, .42): g.merge(rod(np.c_[np.linspace(x, e, 8), np.full(8, y + dy), np.full(8, zj)], .045, 'PAINTMETAL', CRANE, 6))
        g.merge(rod(np.c_[np.linspace(x, e, 8), np.full(8, y), np.full(8, zj + .85)], .045, 'PAINTMETAL', CRANE, 6))
        for k, t in enumerate(np.arange(0, L, 1.1)):
            p = x + sgn * t; q = x + sgn * min(L, t + 1.1)
            for dy in (-.42, .42): g.merge(rod(np.array([[p, y + dy, zj], [q, y, zj + .85]]), .025, 'PAINTMETAL', CRANE, 5))
            g.merge(rod(np.array([[p, y - .42, zj], [p, y + .42, zj]]), .022, 'PAINTMETAL', CRANE, 5))
        g.merge(rod(np.array([[x, y, top], [x + sgn * L * (.62 if sgn > 0 else 1.0), y, zj + .85]]), .03, 'IRON', IRON_C, 6))
    for k in range(2):                                               # concrete counterweights on the counter-jib
        g.merge(rbox(.7, 1.1, 1.6, .03, 'STONEFINE', CONC_D, (x - cjib + .5 + k * .78, y, zj - .65)))
    tx = x + jib * .58                                               # trolley, cable and hook block
    g.merge(rbox(.7, .9, .3, .02, 'PAINTMETAL', CRANE, (tx, y, zj - .2)))
    g.merge(rod(np.array([[tx, y, zj - .3], [tx, y, 8.6]]), .012, 'IRON', hexc('#2c2e30', .1), 4))
    g.merge(rbox(.42, .32, .55, .03, 'PAINTMETAL', hexc('#e6c23a', .08), (tx, y, 8.3)))
    g.merge(revolve([(.001, top + .02), (.09, top + .06), (.09, top + .2), (.001, top + .28)], 'LAMP', hexc('#ff3b2a', .9), 8))
    sk.lights.append(light((x, y, top + .15), 3.0, (1.0, .2, .12), .08))
    col_box(sk, 'hull_metal_p7_cantiere_gru_nocam', (x, y, (top + .3) / 2), (1.6, 1.6, top + .3))


def _barrier(g, x, y, yaw, sign=False):
    """Yellow mobile site barrier on two concrete feet."""
    M = T(x, y, 0) @ Rz(yaw)
    pts = np.array([[-1.0, 0, .12], [-1.0, 0, 1.02], [1.0, 0, 1.02], [1.0, 0, .12], [-1.0, 0, .12]])
    g.merge(rod(pts, .022, 'PAINTMETAL', hexc('#e3b72a', .06), 6), M)
    for zz in (.42, .72): g.merge(rod(np.array([[-1.0, 0, zz], [1.0, 0, zz]]), .012, 'PAINTMETAL', hexc('#e3b72a', .06), 5), M)
    for fx in (-.9, .9): g.merge(rbox(.16, .55, .10, .02, 'STONEFINE', CONC_D, (fx, 0, .05)), M)
    if sign:
        g.merge(extrude([(-.25, -.21), (.25, -.21), (0.0, .22)], .02, 'PAINTMETAL', hexc('#e8c228', .05), .003), M @ T(0, -.03, .78) @ Rx(math.pi / 2))
        g.merge(extrude([(-.18, -.15), (.18, -.15), (0.0, .16)], .024, 'PAINTMETAL', hexc('#20201e', .1), .002), M @ T(0, -.045, .78) @ Rx(math.pi / 2))


def build(sk, rng=None):
    """Adds the building site to the Sink sk (P7)."""
    rng = rng or rng_(97); g = sk.g
    # ground of the site: dusty compacted earth with gravel
    g.merge(rbox(X1 - X0 - .2, Y1 - Y0 - .2, .03, .01, 'GRAVEL', hexc('#a89c88', .16), ((X0 + X1) / 2, (Y0 + Y1) / 2, .0), sub=(8, 4, 1)))

    # west: bare frame, three storeys and a roof slab with rebar, block walls on the ground floor
    xw0, xw1, yb0, yb1 = -52.6, -44.7, 37.7, 45.2
    xs, ys = _frame(g, xw0, xw1, yb0, yb1, 4, 3, 3, 'w')
    for cx in xs:
        for cy in ys:
            for k in range(3): g.merge(rod(np.array([[cx - .08 + k * .08, cy, 3 * H_FL + .13], [cx - .08 + k * .08, cy, 3 * H_FL + .95]]), .009, 'IRON', hexc('#6c4b36', .2), 4))
    g.merge(rbox(xw1 - xw0 - .3, .2, H_FL - .3, .01, 'BLOCKS', BLOCK_C, ((xw0 + xw1) / 2, yb1 - .1, (H_FL - .3) / 2 + .3), sub=(8, 1, 5)))
    g.merge(rbox(.2, yb1 - yb0 - .3, H_FL - .3, .01, 'BLOCKS', BLOCK_C, (xw0 + .1, (yb0 + yb1) / 2, (H_FL - .3) / 2 + .3), sub=(1, 8, 5)))
    g.merge(rbox(xw1 - xw0 - .3, .2, 1.1, .01, 'BLOCKS', BLOCK_C, ((xw0 + xw1) / 2, yb0 + .1, H_FL + .68), sub=(8, 1, 3)))
    _scaffold(g, rng, xw0 - .2, xw1 + .2, yb0, 3 * H_FL + 1.0)
    for z0 in (H_FL + .4, 2 * H_FL + .4):                            # green safety nets on the scaffold's outer plane
        g.merge(rbox(xw1 - xw0 + .3, .012, 2.6, .002, 'FABRIC', jitter(rng, NET, .03, .01), ((xw0 + xw1) / 2, yb0 - 1.2, z0 + 1.3), sub=(8, 1, 3)))
    col_box(sk, 'hull_stone_p7_cantiere_ovest', ((xw0 + xw1) / 2, (yb0 + yb1) / 2 - .6, 5.0), (xw1 - xw0 + .4, yb1 - yb0 + 1.4, 10.0))

    # east: the yellow shell (yellow block walls with rough openings, yellow roof membrane)
    xe0, xe1 = -44.1, -35.0
    xs, ys = _frame(g, xe0, xe1, yb0, yb1, 4, 3, 3, 'e')
    g.merge(rbox(xe1 - xe0 - .1, yb1 - yb0 - .1, .04, .01, 'RENDER', hexc('#e0b441', .06), ((xe0 + xe1) / 2, (yb0 + yb1) / 2, 3 * H_FL + .15), sub=(4, 3, 1)))
    for k in range(3):
        zb = k * H_FL + (.3 if k == 0 else .13)
        for (ax0, ay0), (ax1, ay1) in (((xe0, yb0), (xe1, yb0)), ((xe1, yb0), (xe1, yb1)), ((xe1, yb1), (xe0, yb1))):
            L_ = math.hypot(ax1 - ax0, ay1 - ay0); c = ((ax0 + ax1) / 2, (ay0 + ay1) / 2); a = math.atan2(ay1 - ay0, ax1 - ax0)
            M = T(c[0], c[1], 0) @ Rz(a)
            g.merge(rbox(L_ - .3, .2, .95, .01, 'RENDER', jitter(rng, YEL, .03, .01), (0, 0, zb + .475), sub=(6, 1, 3)), M)
            g.merge(rbox(L_ - .3, .2, .5, .01, 'RENDER', jitter(rng, YEL, .03, .01), (0, 0, zb + H_FL - .26 - .25 - (.17 if k == 0 else 0)), sub=(4, 1, 1)), M)
            for t in np.linspace(-L_ / 2 + .6, L_ / 2 - .6, max(2, int(L_ / 2.3))):       # piers between the openings
                g.merge(rbox(.55, .2, H_FL - 1.71, .01, 'RENDER', jitter(rng, YEL, .03, .01), (t, 0, zb + .95 + (H_FL - 1.71) / 2), sub=(1, 1, 3)), M)
    col_box(sk, 'hull_stone_p7_cantiere_giallo', ((xe0 + xe1) / 2, (yb0 + yb1) / 2, 4.8), (xe1 - xe0 + .3, yb1 - yb0 + .3, 9.6))

    _crane(g, sk, -54.0, 41.4)

    # hoarding: white panels on C. Palangre with a mesh gate, mesh fence on the other three sides
    def panels(p0, p1, h, solid=True):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = float(np.linalg.norm(p1 - p0)); a = math.atan2(*(p1 - p0)[::-1]); c = (p0 + p1) / 2
        M = T(c[0], c[1], 0) @ Rz(a); n = max(1, int(round(L_ / 2.0)))
        for k in range(n + 1): g.merge(rbox(.07, .07, h + .05, .01, 'PAINTMETAL', IRON_C, (-L_ / 2 + k * L_ / n, 0, (h + .05) / 2)), M)
        if solid: g.merge(rbox(L_, .03, h - .1, .005, 'PAINTMETAL', jitter(rng, hexc('#e4e2dc', .05), .02, .01), (0, 0, h / 2 + .05), sub=(n * 2, 1, 2)), M)
        else:
            g.merge(rbox(L_, .012, h - .15, .002, 'GLASS', hexc('#7d8780', .14), (0, 0, h / 2 + .05), sub=(n, 1, 1)), M)
            for k in range(n): g.merge(rbox(.36, .2, .12, .02, 'STONEFINE', CONC_D, (-L_ / 2 + (k + .5) * L_ / n, 0, .06)), M)
        col_box(sk, f'hull_metal_p7_cantiere_recinto_{int(abs(c[0]))}_{int(c[1])}', (c[0], c[1], h / 2), (L_ + .1, .3, h), a)
    panels((X0, Y0), (-48.4, Y0), 2.1); panels((-45.0, Y0), (X1, Y0), 2.1); panels((-48.4, Y0), (-45.0, Y0), 2.0, solid=False)
    g.merge(rbox(5.2, .035, .5, .005, 'PAINTMETAL', hexc('#2d5d93', .08), (-38.6, Y0 - .03, 1.35)))       # plain blue banner, no logo
    panels((X1, Y0), (X1, Y1), 2.0, solid=False); panels((X1, Y1), (X0, Y1), 2.0, solid=False); panels((X0, Y1), (X0, Y0), 2.0, solid=False)

    # skip, pallets of blocks, sand heap
    g.merge(rbox(3.4, 1.7, 1.15, .05, 'PAINTMETAL', hexc('#cf8a2a', .1), (-47.0, 40.4, .58)))
    g.merge(rbox(3.0, 1.4, .08, .01, 'RUBBLE', hexc('#9d968a', .2), (-47.0, 40.4, 1.12)))
    for k, (px, py) in enumerate(((-36.0, 37.3), (-34.95, 38.4), (-46.2, 43.9))):
        g.merge(rbox(1.0, 1.2, .14, .01, 'WOOD', jitter(rng, WOOD_C, .05, .01), (px, py, .07)))
        g.merge(rbox(.96, 1.16, .8, .01, 'BLOCKS', BLOCK_C, (px, py, .55)))
    g.merge(revolve([(1.4, 0.0), (1.0, .45), (.4, .8), (.001, .9)], 'SAND', hexc('#c9b48c', .1), 14), T(-37.2, 44.3, 0))

    # yellow mobile barriers on the sidewalk in front of the gate (photo 08)
    for k, bx in enumerate((-49.6, -46.7, -43.8)):
        _barrier(g, bx, 36.05, 0.0, sign=(k == 1))
        col_box(sk, f'hull_metal_p7_cantiere_transenna_nocam_{k}', (bx, 36.05, .5), (2.0, .4, 1.0))
