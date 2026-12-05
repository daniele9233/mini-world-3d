# -*- coding: utf-8 -*-
"""Grass tufts / weeds / moss between setts and at the foot of a wall."""
import sys, math, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl
from olw.core import *

pv.setup(ground=False, sun_dir=(-.7, -.55, .42)); rng = np.random.default_rng(3); g = Geo(); pts = []
for i in range(-10, 11):
    for j in range(-6, 14):
        x, y = i * .21 + (j % 2) * .1, j * .16; w, d = .19, .14; z = rng.uniform(-.004, .006)
        g.merge(box(w, d, .08, 'COBBLE', hexc('#625d58'), .018, (x + rng.normal(0, .005), y + rng.normal(0, .005), z - .04)))
        if rng.random() < .28: pts.append((x + w / 2 + .01, y + rng.uniform(-.06, .06), -.004))
        if rng.random() < .22: pts.append((x + rng.uniform(-.08, .08), y + d / 2 + .01, -.004))
g.merge(box(6, 6, .04, 'SOIL', hexc('#3f362c'), 0, (0, .5, -.035))); pv.put(g, 'setts'); pv.put(Geo().merge(pv.wall(6, 3, (), '#d99a7c'), T(-3, 2.05, 0)), 'wall')
wb = [(x, 2.0 - rng.uniform(0, .06), -.004) for x in rng.uniform(-2.5, 2.5, 60)]
p = pl.ground_scatter(np.array(pts), 1, 'joints'); print('joints', p.report()); pv.show(p, None, 'j')
q = pl.ground_scatter(np.array(wb), 2, 'wall'); print('wall', q.report()); pv.show(q, None, 'w')
view.shot(pv.OUT + '/ground.jpg', (.4, -1.4, .9), (.1, .9, 0), 32, (1280, 720), 48, .6)
view.shot(pv.OUT + '/ground_close.jpg', (.3, .9, .35), (0, 1.8, .03), 40, (1000, 700), 48, .6)
