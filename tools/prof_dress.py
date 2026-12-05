import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import town as TN, piazza as PZ, dress
sk = TN.Sink(); t = time.time(); PZ.town(sk); PZ.paving(sk); t1 = time.time(); dress.run(sk, props=True); t2 = time.time()
tot = sum(len(v) * v.template.tris() for v in sk.inst.values())
print('town', round(t1 - t, 1), 's dress', round(t2 - t1, 1), 's static tris', sk.g.tris(), 'instances', sum(len(v) for v in sk.inst.values()), 'inst tris', tot)
big = sorted(((len(v) * v.template.tris(), k, len(v), v.template.tris()) for k, v in sk.inst.items()), reverse=True)[:14]
for b in big: print(b)
