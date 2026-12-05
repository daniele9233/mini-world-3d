from clips_gest import *; import collide
from preview_tools import *
P0 = end_pose(idle(), 0)
c = happy(P0)
print(collide.worst(collide.check(c, range(0, 61, 5), verbose=False, pairs=('arm-body', 'hand-hand'))))
stills(c, 't_happy_big.png', [1.0], ['front', 'q2', 'left'], tw=300, th=420, size=1.3, cy=1.05)
