# build.py - generate every clip, write public/models/gioia.glb (approved meshes untouched + new animations)
# and keep the clip data for the measurement pass (measure.py writes gioia_anim.json).
import pickle, sys, time
import numpy as np
from body import *
from glb_io import *
from clips_idle import idle
from clips_look import look
from clips_walk import make as make_walk, WALK, load_fit
from clips_run import run
from clips_back import walkback
from clips_jump import jumpstart, jumploop, land, TAKEOFF, TOUCH
from clips_turn import turn, root_yaw
from clips_sitmove import sitdown, sitidle, standup
from clips_sit import SEAT_H
from clips_gest import wave, interact, happy

OUT_GLB = r'D:\3dGioia\storyboard\our-little-world\public\models\gioia.glb'
CACHE = r'D:\3dGioia\storyboard\our-little-world\blender\characters\_clips.pkl'


def build():
    t0 = time.time()
    I = idle()
    P0 = end_pose(I, 0)
    WP = load_fit(WALK, 'walk_fit.json')
    WP['sw'] = {k: [tuple(q) for q in v] for k, v in WP['sw'].items()}
    J = jumploop()
    L0 = end_pose(J, 0)
    SI = sitidle()
    S0 = end_pose(SI, 0)
    clips = [I, look(P0), make_walk(WP), walkback(), run(), jumpstart(P0, L0), J, land(L0, P0), turn(1, P0), turn(-1, P0),
             sitdown(P0, S0), SI, standup(S0, P0), wave(P0), interact(P0), happy(P0)]
    meta = dict(
        Walk=dict(speed_nominal=1.45), WalkBack=dict(speed_nominal=.85), Run=dict(speed_nominal=4.2),
        JumpStart=dict(takeoff=TAKEOFF), Land=dict(touchdown=TOUCH),
        TurnLeft=dict(root_yaw_deg=90.), TurnRight=dict(root_yaw_deg=-90.),
        SitDown=dict(seat=SEAT_H), SitIdle=dict(seat=SEAT_H), StandUp=dict(seat=SEAT_H))
    for c in clips:
        print('%-10s %5.2fs keys %3d loop %-5s ends %s %s gap %s' % (c['name'], c['times'][-1], len(c['times']), c.get('loop'), c.get('end0'), c.get('end1'), c.get('gap')))
    js, bn = strip_animations(RIG.g)
    A = [dict(name=c['name'], times=c['times'], trans={RIG.node['Hips']: c['hips']}, rot={RIG.node[b]: c['lq'][b] for b in RIG.order}) for c in clips]
    js, bn = add_animations(js, bn, A)
    js['asset']['extras'] = {'animations': 'procedural, rigcore/body/clips_*.py in blender/characters (Claude, Character Animator)'}
    write_glb(OUT_GLB, js, bn)
    keep = [{k: c[k] for k in ('name', 'times', 'hips', 'lq', 'loop', 'plant') if k in c} for c in clips]
    for k, c in zip(keep, clips):
        k['meta'] = meta.get(c['name'], {})
        if 'root_yaw' in c:
            k['root_yaw'] = c['root_yaw']
    pickle.dump(keep, open(CACHE, 'wb'))
    print('wrote', OUT_GLB, 'in %.1fs' % (time.time() - t0))
    return clips


if __name__ == '__main__':
    build()
