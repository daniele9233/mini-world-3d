# -*- coding: utf-8 -*-
"""Pergola vine on a simple timber frame."""
import sys, math, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl
from olw.core import *

w, d, h = 4.0, 3.0, 2.6
pv.setup(sun_dir=(-.8, -.45, .45)); g = Geo(); c = hexc('#6b5440')
for x in (-w / 2 + .06, w / 2 - .06):
    for y in (-d / 2 + .06, d / 2 - .06): g.merge(box(.12, .12, h, 'WOOD', c, .01, (x, y, h / 2)))
for y in (-d / 2 + .06, d / 2 - .06): g.merge(box(w + .3, .10, .16, 'WOOD', c, .01, (0, y, h - .08)))
for x in np.linspace(-w / 2 - .1, w / 2 + .1, 9): g.merge(box(.07, d + .3, .10, 'WOOD', c, .008, (x, 0, h + .05)))
pv.put(g, 'frame'); pv.put(Geo().merge(pv.wall(8, 5, (), '#e0b872'), T(-4, d / 2 + .2, 0)), 'wall')
t = time.time(); p = pl.pergola_vine(w, d, h, 1); print('PLANT pergola', p.report(), f'{time.time() - t:.2f}s', flush=True); pv.show(p, None, 'vine')
view.shot(pv.OUT + '/pergola.jpg', (3.6, -6.4, 2.3), (0, 0, 1.9), 36, (1280, 800), 48, .6)
view.shot(pv.OUT + '/pergola_under.jpg', (.6, -1.0, 1.65), (-.6, .6, 2.6), 30, (1000, 800), 48, .6)
