# export_npz.py - clip data (glTF local rotations + rest local rotations) for the Blender scripts
import pickle, numpy as np
from body import RIG
clips = pickle.load(open('_clips.pkl', 'rb'))
d = {'bones': np.array(RIG.order), 'names': np.array([c['name'] for c in clips])}
for b in RIG.order:
    d['rest_' + b] = RIG.lq[b]
d['rest_hips_t'] = RIG.lt['Hips']
for c in clips:
    d['t_' + c['name']] = c['times']
    d['h_' + c['name']] = c['hips']
    for b in RIG.order:
        d['q_%s_%s' % (c['name'], b)] = c['lq'][b]
np.savez('_clips.npz', **d)
print('ok', len(clips))
