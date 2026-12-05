import pickle
from body import *
import collide
c = next(c for c in pickle.load(open('_clips.pkl', 'rb')) if c['name'] == 'SitDown')
D = RIG.from_locals(c['lq']); p = RIG.positions(c['hips'], D)
collide.check(dict(p=p, D=D, times=c['times']), range(14, 34, 2), pairs=('arm-body',))
