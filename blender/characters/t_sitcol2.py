from clips_sitmove import *
import collide
P0 = end_pose(idle(), 0); SI = sitidle(); S0 = end_pose(SI, 0)
for c in (sitdown(P0, S0), standup(S0, P0)):
    print(c['name'], c['end0'], c['end1'], collide.worst(collide.check(c, range(0, len(c['times']), 1), verbose=False, pairs=('arm-body',))))
