# write_json.py - public/models/gioia_anim.json from the measurements made on the delivered GLB
import json, pickle, os
import numpy as np
from measure import GLB, NEW, JSON_OUT, Model
from clips_turn import root_yaw

B = GLB(NEW)
M = pickle.load(open('_measure.pkl', 'rb'))
clips = {c['name']: c for c in pickle.load(open('_clips.pkl', 'rb'))}
clear = json.load(open('_clearance.json')) if os.path.exists('_clearance.json') else {}
N = B.js['nodes']
par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
mdl = Model(B)


def rest_world():
    G = {}
    for j in mdl.order:
        nd = N[j]
        from rigcore import quat2mat
        R = quat2mat(np.array(nd.get('rotation', [0, 0, 0, 1]))) * np.array(nd.get('scale', [1, 1, 1]))
        Mx = np.eye(4)
        Mx[:3, :3] = R
        Mx[:3, 3] = nd.get('translation', [0, 0, 0])
        p = par.get(j)
        G[N[j]['name']] = (G[N[p]['name']] @ Mx) if p is not None and N[p]['name'] in G else Mx
    return {k: v[:3, 3] for k, v in G.items()}


P = rest_world()
r3 = lambda v: round(float(v), 3)
ymax = {m['name']: float(B.acc(m['primitives'][0]['attributes']['POSITION'])[:, 1].max()) for m in B.js['meshes']}
out = dict(
    model='gioia.glb', fps=30, units='metres', interpolation='LINEAR (30 fps keys; one-shots that are not a whole number of frames have one extra key exactly at the end)',
    axes=dict(up='+Y', forward='+Z (the model faces +Z in glTF space)', left='+X', bone_axis='+Y of every joint points along the bone towards its child (Blender convention); knee and elbow hinge about local X'),
    root=dict(node='Gioia (scene root, identity) -> Hips', in_place=True,
              note='No root motion: only Hips translates (vertical bob, small sway, and the move back onto the seat in the sit clips). Rotations on all 22 joints, translation on Hips only, no scale tracks.'),
    skeleton=dict(
        joints=[N[j]['name'] for j in B.js['skins'][0]['joints']],
        hips_height=r3(P['Hips'][1]), hip_joint_height=r3(P['LeftUpLeg'][1]), knee_height=r3(P['LeftLeg'][1]),
        ankle_height={'Left': r3(P['LeftFoot'][1]), 'Right': r3(P['RightFoot'][1])}, toe_joint_height=r3(P['LeftToeBase'][1]),
        shoulder_height=r3(P['LeftArm'][1]), head_joint_height=r3(P['Head'][1]), skull_top=r3(ymax['testa']), total_height=r3(max(ymax.values())),
        shoe_length=.252, foot_width=.105, idle_feet={'Left': [.100, .030, 14.], 'Right': [-.086, -.010, -8.], 'format': 'x, z (m), toe-out yaw (deg) of the ankle projection on the ground'}),
    clips={})
notes = dict(
    Idle='7 s loop: breathing (3.5 s), weight shift right->left->right with planted feet, small head glances. Its FIRST pose is the shared start/end pose of every one-shot.',
    IdleLook='one-shot variation of Idle: looks left, sweeps right, tucks a curl behind her right ear with the right hand.',
    Walk='1 cycle loop, left heel strike at t=0. Scale playback by (ground speed / speed) to avoid foot sliding.',
    WalkBack='backward walk loop, toes land first. The ground moves towards +Z under her (she travels towards -Z).',
    Run='relaxed run loop with flight phases, left foot strike at t=0.',
    JumpStart='crouch, push, take-off. Apply the vertical jump impulse at takeoff_s (feet leave the ground there). Ends on JumpLoop first pose.',
    JumpLoop='airborne loop (legs slightly reaching down, feet 3-7 cm above the root). Start and end pose of the jump chain.',
    Land='starts on JumpLoop first pose, toes touch at touchdown_s, absorbs and settles on Idle first pose. Play it when the capsule hits the ground.',
    TurnLeft='90 deg stepping turn to her left. The clip contains only the body mechanics: the ENGINE must rotate the root by root_yaw (deg) over the clip, yaw(t)=+90*smoothstep(t/0.6), smoothstep(s)=s*s*(3-2*s). With that curve the feet stay planted.',
    TurnRight='as TurnLeft, to her right: yaw(t)=-90*smoothstep(t/0.6). The right foot steps first (her weight starts on the right leg).',
    SitDown='sits on a seat behind her: seat top 0.45 m, seat FRONT EDGE 0.15 m behind the root origin (z=-0.15, local space), seat at least 0.32 m deep; the hips end 0.305 m behind the root. Feet stay on the idle footprints. Ends on SitIdle first pose.',
    SitIdle='5 s seated loop (same seat placement). Heels lifted: she rests on the balls of her feet because a 45 cm seat is high for her legs.',
    StandUp='from SitIdle first pose back to Idle first pose, hands push on the thighs.',
    Wave='friendly wave with the right arm, three waves.',
    Interact='right hand reaches forward to chest height (about x=-0.08, y=1.07, z=+0.43 m in local space) and presses lightly while she looks at it.',
    Happy='two small joyful bounces on the balls of the feet with the hands together at the chest.')
for an in B.js['animations']:
    n = an['name']
    m = M[n]
    c = clips[n]
    e = dict(duration=m['duration'], loop=m['loop'], speed=m['speed'], contacts=m['contacts'], note=notes.get(n, ''))
    e['first_pose'] = 'Idle[0]' if n in ('Idle', 'IdleLook', 'JumpStart', 'TurnLeft', 'TurnRight', 'SitDown', 'Wave', 'Interact', 'Happy') else {'JumpLoop': 'JumpLoop[0]', 'Land': 'JumpLoop[0]', 'SitIdle': 'SitIdle[0]', 'StandUp': 'SitIdle[0]'}.get(n, 'own loop')
    e['last_pose'] = {'JumpStart': 'JumpLoop[0]', 'SitDown': 'SitIdle[0]', 'Land': 'Idle[0]', 'StandUp': 'Idle[0]'}.get(n, 'Idle[0]' if not m['loop'] else 'equals first (perfect loop)')
    chk = {s: m['check'][s] for s in ('Left', 'Right')}
    chk['joints'] = m['check']['joints']
    if n in clear:
        chk['clearance_mm'] = clear[n]
    e['measured'] = chk
    if n == 'JumpStart':
        e['takeoff_s'] = .2
    if n == 'Land':
        e['touchdown_s'] = .033
    if n.startswith('Turn'):
        tt = np.asarray(c['times'])
        e['root_yaw'] = dict(curve='%+d * smoothstep(t / 0.6)' % (90 if n == 'TurnLeft' else -90), times=[round(float(x), 4) for x in tt], deg=[round(float(x), 3) for x in c['root_yaw']])
    if n in ('SitDown', 'SitIdle', 'StandUp'):
        e['seat'] = dict(height=.45, front_edge_z=-.15, min_depth=.32, hips_z_seated=-.305)
    out['clips'][n] = e
out['measurement_method'] = ('Evaluated from gioia.glb itself at 120 Hz like three.js (linear translation, slerp rotation, inverse bind matrices) on the real shoe soles. '
                             'speed = mean travel speed of the planted sole during mid-stance. contacts = authored plant intervals, verified by sole height (loops: an interval crossing '
                             'the loop seam is written [start, end + duration]). slide_mm = worst per-contact integral of the horizontal motion of the sole vertices that stay within '
                             '1.5 mm of the ground on two consecutive samples, relative to the ground moving at `speed` (rolling over heel, ball and toe counts as 0). '
                             'sole_min/max = lowest sole point while planted. knee/elbow angles = angle between the bone vectors (rest pose: knee 8.8, elbow 8.5). '
                             'clearance_mm = signed distance (winding number) of sleeve/forearm/hand vertices to torso+thighs, every 3rd key; negative = inside.')
json.dump(out, open(JSON_OUT, 'w'), indent=1)
print('wrote', JSON_OUT, os.path.getsize(JSON_OUT))
