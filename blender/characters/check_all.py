# check_all.py - arm/torso, hand/head, hand/hand, leg/leg clearance on every 3rd key of every delivered clip (mm, negative = inside)
import pickle, json
from body import *
import collide
clips = pickle.load(open('_clips.pkl', 'rb'))
out = {}
for c in clips:
    D = RIG.from_locals(c['lq'])
    p = RIG.positions(c['hips'], D)
    cc = dict(p=p, D=D, times=c['times'])
    n = len(c['times'])
    pairs = ['arm-body', 'legs'] + (['hand-head'] if c['name'] in ('IdleLook', 'Wave') else []) + (['hand-hand'] if c['name'] == 'Happy' else [])
    w = collide.worst(collide.check(cc, range(0, n, 3), verbose=False, pairs=tuple(pairs)))
    out[c['name']] = {k: round(v[0], 1) for k, v in w.items()}
    print('%-10s' % c['name'], out[c['name']])
json.dump(out, open('_clearance.json', 'w'))
