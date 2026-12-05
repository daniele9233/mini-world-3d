# sheets_final.py - contact sheets of every clip, rendered from the DELIVERED gioia.glb with three.js (engine loader)
import json, subprocess, sys
import numpy as np
from clips_turn import root_yaw

GLB = 'D:/3dGioia/storyboard/our-little-world/public/models/gioia.glb'
OUT = 'D:/3dGioia/storyboard/our-little-world/renders/avatar/'
HERE = 'D:/3dGioia/storyboard/our-little-world/blender/characters'
SPEED = dict(Walk=1.458, WalkBack=-.856, Run=4.22)
DUR = dict(Idle=7., IdleLook=6.4, Walk=26 / 30, WalkBack=1., Run=20 / 30, JumpStart=.25, JumpLoop=.8, Land=.45, TurnLeft=.6, TurnRight=.6,
           SitDown=1.1, SitIdle=5., StandUp=.9, Wave=2.2, Interact=1.6, Happy=2.)
LOOP = {'Idle', 'Walk', 'WalkBack', 'Run', 'JumpLoop', 'SitIdle'}
jobs = []
for name, d in DUR.items():
    n = 12 if name in ('Idle', 'IdleLook', 'SitIdle', 'Wave', 'Happy') else 10
    if name in ('JumpStart',):
        n = 9
    tt = [d * i / (n if name in LOOP else n - 1) for i in range(n)]
    j = dict(out=OUT + 'sheet_%s.png' % name, clip=name, times=tt, views=['front', 'left', 'q'], tw=140, th=235, size=1.9, cy=.9, label=name + ' (front / side / 3-4)')
    if name in SPEED:
        j['speed'] = SPEED[name]
    if name.startswith('Turn'):
        j['yaw'] = list(root_yaw(np.array(tt), 1 if name == 'TurnLeft' else -1))
        j['label'] = name + ' (root yaw applied like the engine: 90 deg * smoothstep(t/0.6))'
    if name.startswith('Sit') or name == 'StandUp':
        j['seat'] = dict(h=.45, front=-.15)
    jobs.append(j)
json.dump({'glb': GLB, 'jobs': jobs, 'list': True}, open(HERE + '/preview/_final.json', 'w'))
r = subprocess.run(['node', HERE + '/preview/sheet.mjs', HERE + '/preview/_final.json'], capture_output=True, text=True)
print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if '404' not in l))
