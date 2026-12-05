# -*- coding: utf-8 -*-
"""Wood only close-ups (debug). Args: name loc(x,y,z) look(x,y,z) lens"""
import sys, math
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv, plants as pl, mats
from olw.core import *
A = pv.args(); name = A[0]; loc = tuple(map(float, A[1].split(','))); look = tuple(map(float, A[2].split(','))); lens = float(A[3]); leaves = 'leaves' in A
pv.setup(); p = {'olive': lambda: pl.olive_tree(1), 'lemon': lambda: pl.lemon_tree(1), 'pine': lambda: pl.stone_pine(1), 'cypress': lambda: pl.cypress(1)}[name]()
if not leaves: p.inst = {}
pv.show(p); view.shot(f'{pv.OUT}/wood_{name}.jpg', loc, look, lens, (900, 900), 48, .6)
