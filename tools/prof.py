import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import town as TN, piazza as PZ
from olw.core import *
import cProfile, pstats
sk = TN.Sink(); pr = cProfile.Profile(); pr.enable(); PZ.town(sk); pr.disable()
pstats.Stats(pr).sort_stats('tottime').print_stats(14)
V, F, UV, M, Tn = sk.g.arrays(); t = np.where(F[:, 3] < 0, 1, 2); c = V[F[:, 0]]; far = np.hypot(c[:, 0], c[:, 1]) > 22
for k in sorted(set(M), key=lambda k: -t[M == k].sum()): print(k, int(t[M == k].sum()), 'far', int(t[(M == k) & far].sum()))
