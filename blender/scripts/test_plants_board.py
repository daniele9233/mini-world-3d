# -*- coding: utf-8 -*-
"""Final board: every plant at real scale next to a 1.7 m grey cylinder, a wall with the six climbers, window boxes,
hanging wisteria, a pergola and the big trees. Renders 5 views and composes renders/plants/board_final.jpg."""
import sys, os, math, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl
from olw.core import *

pv.setup(sun_dir=(-.72, -.58, .42), energy=5.0); T0 = time.time(); built = []; rng = np.random.default_rng(5)
def show(p, m, name): pv.show(p, m, name); built.append((name, p.static.tris(), p.ninst(), p.tris()))

# ---- wall: six 4 m sections, one climber each, boxes and a balcony
cols = ['#d9a862', '#e0b872', '#e8d5b0', '#d99a7c', '#c4754a', '#ddd6c8']; kinds = ['ivy', 'wisteria', 'bougainvillea', 'jasmine', 'vine', 'rose']; H = 7.2
for i, (col, kind) in enumerate(zip(cols, kinds)):
    x0 = -12 + 4 * i; door = i % 2 == 1; ops = [(1.35, 2.55, 0., 2.4)] if door else [(1.4, 2.4, 1.0, 2.3)]; ops += [(.6, 1.5, 3.7, 5.1), (2.5, 3.4, 3.7, 5.1), (1.5, 2.4, 5.9, 6.9)]
    pv.put(Geo().merge(pv.wall(4, H, ops, col), T(x0, 6, 0)), f'wall{i}'); obs = list(ops)
    if i in (0, 2, 4):
        bx = pl.geranium_box(.8, 10 + i, ('#b8242f', '#c8364a') if i != 2 else ('#e58fa2', '#efe6ee'), cascade=.8) if i != 4 else pl.petunia_box(.8, 10 + i)
        for ox in (1.05, 2.95): pv.put(Geo().merge(pv.planter(.8), T(x0 + ox, 6 - .16, 3.62)), 'planter'); show(bx, T(x0 + ox, 6 - .16, 3.62), f'box{i}{ox}')
        obs += [(.55, 1.55, 3.3, 3.75), (2.45, 3.45, 3.3, 3.75)]
    if i == 3:
        pv.put(Geo().merge(box(3.4, .7, .12, 'STONE', hexc('#d8c9ac'), .02, (x0 + 2, 6 - .35, 3.42))), 'balcony'); show(pl.hanging_wisteria(3.2, 4), T(x0 + 2, 6 - .55, 3.40), 'hw'); obs += [(.2, 3.8, 3.0, 3.6)]
    st = {'ivy': [.3, 3.6], 'wisteria': [.6], 'bougainvillea': [3.7], 'jasmine': [.4], 'vine': [3.6], 'rose': [.35, 3.7]}[kind]
    show(pl.climber(4, H, i + 1, kind, obs, st, .34), T(x0, 6, 0), f'cl_{kind}')
# ---- front row of small plants (pots where they belong) + the 1.7 m cylinder
row = [('lemon', .28, lambda: pl.lemon_tree(1)), ('oleander', 0, lambda: pl.oleander(2, 1.8, '#e58fae')), ('boxball', .26, lambda: pl.boxwood(1, .35)), ('boxcone', .24, lambda: pl.boxwood(2, .3, 'cone')),
       ('hydrangea', 0, lambda: pl.hydrangea(1, '#8fa6e0')), ('lavender', 0, lambda: pl.lavender(1)), ('rosemary', .18, lambda: pl.rosemary(1)), ('fern', .18, lambda: pl.fern(1)),
       ('agave', .22, lambda: pl.agave_or_aloe(1)), ('aloe', .16, lambda: pl.agave_or_aloe(2, 'aloe', .3)), ('geranium', .15, lambda: pl.geranium(1, '#b8242f')), ('gercasc', .15, lambda: pl.geranium(2, '#e58fa2', cascade=True)),
       ('mix0', .16, lambda: pl.potted_mix(0)), ('mix1', .16, lambda: pl.potted_mix(1)), ('mix2', .16, lambda: pl.potted_mix(2)), ('mix3', .16, lambda: pl.potted_mix(3)), ('hydr2', 0, lambda: pl.hydrangea(2, '#d89ac0'))]
xs = np.linspace(-11.2, 11.2, len(row) + 1); xs = np.r_[xs[:8], xs[9:]]
for (name, pr, fn), x in zip(row, xs):
    z0 = pr * 1.75 if pr else 0.; y = 0.
    if pr: pv.put(Geo().merge(pv.terracotta(pr, z0), T(x, y, z0)), 'pot')
    show(fn(), T(x, y, z0) @ Rz(rng.uniform(0, TAU)), name)
pv.put(pv.person(), 'cyl'); pv.put(Geo().merge(pv.person(), T(20.5, -1.5, 0)), 'cyl2'); pv.put(Geo().merge(pv.person(), T(-17.5, -1.0, 0)), 'cyl3')
# ---- big trees on the right, pergola on the left
show(pl.olive_tree(1), T(17, 1.5, 0), 'olive'); show(pl.cypress(1), T(22.5, 4.0, 0), 'cypress'); show(pl.cypress(2, 8.), T(24.2, 6.0, 0), 'cypress2'); show(pl.stone_pine(1), T(31, 6, 0), 'pine')
w, d, h = 4.0, 3.0, 2.6; g = Geo(); c = hexc('#6b5440'); px = -17.5
for x in (-w / 2 + .06, w / 2 - .06):
    for y in (-d / 2 + .06, d / 2 - .06): g.merge(box(.12, .12, h, 'WOOD', c, .01, (x, y, h / 2)))
for y in (-d / 2 + .06, d / 2 - .06): g.merge(box(w + .3, .10, .16, 'WOOD', c, .01, (0, y, h - .08)))
for x in np.linspace(-w / 2 - .1, w / 2 + .1, 9): g.merge(box(.07, d + .3, .10, 'WOOD', c, .008, (x, 0, h + .05)))
pv.put(Geo().merge(g, T(px, 2.5, 0)), 'pergola'); show(pl.pergola_vine(w, d, h, 1), T(px, 2.5, 0), 'pergola_vine')
# ---- weeds along the wall foot and between the row
pts = np.c_[rng.uniform(-12, 12, 160), 6 - rng.uniform(.02, .12, 160), np.zeros(160)]; show(pl.ground_scatter(pts, 1, 'wall'), None, 'weeds')
pts = np.c_[rng.uniform(-12, 12, 220), rng.uniform(-1.5, 4.5, 220), np.zeros(220)]; show(pl.ground_scatter(pts, 2, 'joints'), None, 'tufts')
tb = time.time() - T0; tot = sum(b[3] for b in built); print(f'BOARD built + shown in {tb:.1f}s, {len(built)} plants, {sum(b[2] for b in built)} instances, {tot} tris', flush=True)
for b in built: print('  %-16s static %6d inst %5d total %7d' % b)
O = pv.OUT; S = 48
view.shot(O + '/board_a.jpg', (5, -40, 9.5), (5, 4, 4.2), 26, (2560, 1100), S, .6)
view.shot(O + '/board_b.jpg', (0, -15.5, 2.7), (0, 3, 2.9), 28, (1280, 760), S, .6)
view.shot(O + '/board_e.jpg', (24, -21, 4.2), (24, 3, 4.9), 32, (1280, 760), S, .6)
view.shot(O + '/board_c.jpg', (-6.2, -5.2, 1.35), (-6.2, 0, .6), 30, (1280, 720), S, .6)
view.shot(O + '/board_d.jpg', (6.2, -5.2, 1.35), (6.2, 0, .6), 30, (1280, 720), S, .6)
