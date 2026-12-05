# -*- coding: utf-8 -*-
"""Climbers on a wall with windows and a door. Args: kind[:seed] ... ; output renders/plants/climb_<kind>.jpg"""
import sys, math, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl
from olw.core import *

OBS = [(1.0, 1.9, 1.0, 2.3), (3.4, 4.5, 0.0, 2.35), (1.0, 1.9, 3.5, 4.9), (3.5, 4.4, 3.5, 4.9)]
CFG = {'ivy': ([.35, 2.6], .34), 'wisteria': ([2.65], .30), 'bougainvillea': ([5.4], .30), 'jasmine': ([.4], .26), 'vine': ([2.6], .28), 'rose': ([5.3, .3], .26)}
WALL = {'ivy': '#d9a862', 'wisteria': '#e0b872', 'bougainvillea': '#e8d5b0', 'jasmine': '#d99a7c', 'vine': '#c4754a', 'rose': '#ddd6c8'}
for a in [x for x in pv.args() if not x.startswith('close')]:
    kind, _, sd = a.partition(':'); sd = int(sd or 1); st, cov = CFG[kind]; pv.setup(sun_dir=(-.75, -.60, .55)); pv.put(pv.wall(6, 6, OBS, WALL[kind]), 'wall')
    t = time.time(); p = pl.climber(6, 6, sd, kind, OBS, st, cov); t = time.time() - t; print('PLANT', kind, p.report(), f'{t:.2f}s', flush=True); pv.show(p, None, kind)
    view.shot(f'{pv.OUT}/climb_{kind}.jpg', (2.4, -8.6, 2.6), (3.0, 0, 2.75), 40, (1100, 1000), 48, .6)
    if 'close' in pv.args(): view.shot(f'{pv.OUT}/climb_{kind}_close.jpg', (2.2, -1.9, 1.75), (2.7, 0, 2.55), 38, (1000, 900), 48, .6)
