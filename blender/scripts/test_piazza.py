import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, math, bpy
from olw import view, mats, town as TN, piazza as PZ
from olw.core import *
OUT = r'D:\3dGioia\storyboard\our-little-world\renders\piazza\\'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
R = 90.0 if 'bend' in args else None
view.reset(); view.sky(); view.sun((-.80, -.36, .50))
sk = TN.Sink(); t0 = time.time(); PZ.town(sk); t1 = time.time(); PZ.paving(sk); t2 = time.time()
print('town', round(t1 - t0, 1), 'paving', round(t2 - t1, 1), 'tris', sk.g.tris(), {k: (len(v), v.template.tris()) for k, v in sk.inst.items()}, 'lights', len(sk.lights), 'anchors', len(sk.anchors), flush=True)
if R:
    sk.g.map(lambda P: bend(P, R) - np.array([0, 0, R]))
    for v in sk.inst.values(): v.m = [T(0, 0, -R) @ bend_frame(m, R) for m in v.m]
ob = to_object(sk.g, 'town', mats.get, weighted=False)
for k, v in sk.inst.items(): to_instances(v, mats.get)
print('blender', round(time.time() - t2, 1), flush=True)
if not R: view.ground(200, (.25, .24, .18)).location.z = -.15
cams = {'a': ((3.6, -11.0, 1.75), (-1.2, 2, 2.6), 24), 'b': ((-9.5, -6.0, 1.7), (6, 4, 3.2), 24), 'c': ((9.5, 7.0, 1.7), (-6, -4, 2.6), 24), 'top': ((-6, -46, 46), (0, 2, 2), 28), 'n': ((-2.4, 3.0, 1.7), (-2.6, 20, 3.0), 28), 'e': ((6.0, -1.0, 1.7), (16, 1.2, 3), 28), 'gnd': ((2.5, -7.5, .9), (0, -2, .2), 35)}
for k in args:
    if k in cams: view.shot(OUT + k + ('_bend' if R else '') + '.jpg', *cams[k], res=(1280, 720), samples=40)
