# -*- coding: utf-8 -*-
"""Single plant renders. Args: name[:seed] ... [close] [back] [night]. Output renders/plants/<name>.jpg"""
import sys, math, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl
from olw.core import *

A = pv.args(); opt = {'close', 'sky', 'back', 'top', 'front'}; flags = {a for a in A if a in opt}
# name: (pot radius or None, camera distance, look z, lens, builder)
SPEC = {
    'lemon': (.28, 4.0, .75, 42, lambda s: pl.lemon_tree(s)),
    'olive': (None, 9.0, 2.2, 45, lambda s: pl.olive_tree(s)),
    'cypress': (None, 16, 4.6, 48, lambda s: pl.cypress(s)),
    'pine': (None, 18, 5.2, 42, lambda s: pl.stone_pine(s)),
    'oleander': (None, 4.2, .95, 42, lambda s: pl.oleander(s, 1.8, '#e58fae')),
    'boxwood': (.26, 1.9, .30, 42, lambda s: pl.boxwood(s, .35)),
    'boxcone': (.26, 2.2, .45, 42, lambda s: pl.boxwood(s, .3, 'cone')),
    'hydrangea': (None, 2.6, .45, 42, lambda s: pl.hydrangea(s, '#8fa6e0')),
    'lavender': (None, 2.0, .32, 42, lambda s: pl.lavender(s)),
    'rosemary': (.18, 1.7, .25, 42, lambda s: pl.rosemary(s)),
    'fern': (.18, 1.7, .22, 42, lambda s: pl.fern(s)),
    'agave': (.22, 1.9, .25, 42, lambda s: pl.agave_or_aloe(s)),
    'aloe': (.16, 1.4, .2, 42, lambda s: pl.agave_or_aloe(s, kind='aloe')),
    'geranium': (.15, 1.35, .18, 42, lambda s: pl.geranium(s, '#c22a34')),
    'geraniumc': (.15, 1.5, .02, 42, lambda s: pl.geranium(s, '#e07f98', cascade=True)),
    'potted': (.17, 1.4, .18, 42, lambda s: pl.potted_mix(s)),
}
for a in [x for x in A if x not in opt]:
    name, _, sd = a.partition(':'); sd = int(sd or 1); pr, dist, lz, lens, fn = SPEC[name]
    pv.setup(); t = time.time(); p = fn(sd); t = time.time() - t; print('PLANT', name, p.report(), f'build {t:.2f}s', flush=True); z0 = 0.
    if pr: z0 = pr * 1.75; pv.put(Geo().merge(pv.terracotta(pr, z0), T(0, 0, z0)), 'pot')
    m = T(0, 0, z0); pv.show(p, m, name)
    if 'sky' not in flags and dist < 8: w = pv.wall(9, 5, (), '#d99a7c'); pv.put(Geo().merge(w, T(-4.5, 1.5, 0)), 'wall')
    if name == 'geraniumc' or 1: pass
    dr = np.array([.18, -1, .0]) if 'back' not in flags else np.array([-.6, .8, 0]); dr = dr / np.linalg.norm(dr); zc = 1.45 if dist < 6 else 1.6
    loc = dr * dist + np.array([0, 0, max(zc if dist > 1.5 else z0 + lz + .35, 0)]); view.shot(f'{pv.OUT}/{name}.jpg', tuple(loc), (0, 0, lz + z0), lens, (900, 900), 48, .6)
    if 'close' in flags:
        loc = dr * min(dist * .5, 1.5) + np.array([.15, 0, lz + z0 + .12]); view.shot(f'{pv.OUT}/{name}_close.jpg', tuple(loc), (0, 0, lz + z0 + .05), 50, (900, 900), 48, .6)
