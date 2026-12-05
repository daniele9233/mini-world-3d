# -*- coding: utf-8 -*-
"""Window boxes and hanging wisteria on a wall."""
import sys, math, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl
from olw.core import *

pv.setup(); w = pv.wall(8, 4, ((1.0, 1.9, 1.0, 2.4), (3.2, 4.1, 1.0, 2.4), (5.4, 6.6, .0, 2.3)), '#e0b872'); pv.put(Geo().merge(w, T(-4, 0, 0)), 'wall')
def row(x, z, L, p, name): pv.put(Geo().merge(pv.planter(L), T(x, -.16, z)), 'planter'); pv.show(p, T(x, -.16, z), name); print(name, p.report(), flush=True)
row(-2.55, 1.10, 1.0, pl.geranium_box(1.0, 1, '#b8242f'), 'gbox')
row(-.35, 1.10, 1.0, pl.petunia_box(1.0, 2), 'pbox')
row(-1.45, 2.75, .8, pl.geranium_box(.8, 5, ('#b8242f', '#e58fa2'), cascade=1.), 'gbox2')
p = pl.hanging_wisteria(1.8, 3); pv.show(p, T(2.2, -.05, 2.75), 'wist'); print('wist', p.report())
pv.put(Geo().merge(box(1.9, .5, .10, 'STONE', hexc('#d8c9ac'), .02, (2.2, -.25, 2.80))), 'slab')
view.shot(pv.OUT + '/boxes.jpg', (-.5, -5.2, 1.75), (-.3, 0, 1.75), 38, (1400, 900), 48, .6)
view.shot(pv.OUT + '/boxes_close1.jpg', (-2.2, -1.6, 1.45), (-2.5, 0, 1.2), 42, (900, 900), 48, .6)
view.shot(pv.OUT + '/boxes_close2.jpg', (-.1, -1.6, 1.45), (-.4, 0, 1.15), 42, (900, 900), 48, .6)
view.shot(pv.OUT + '/boxes_close3.jpg', (1.9, -2.0, 1.75), (2.2, 0, 2.45), 42, (900, 900), 48, .6)
