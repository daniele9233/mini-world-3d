from clips_look import *
import collide
c = look(end_pose(idle(), 0))
print(c['end0'], c['end1'], collide.worst(collide.check(c, range(0, len(c['times']), 2), verbose=False, pairs=('arm-body',))))
