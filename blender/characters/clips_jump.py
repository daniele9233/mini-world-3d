# clips_jump.py - JumpStart (0.25 s), JumpLoop (airborne loop), Land (0.45 s)
from clips_idle import *

TAKEOFF = .20            # JumpStart: the feet leave the ground here (engine should apply the jump impulse at this time)
TOUCH = .033             # Land: toes touch the ground


def air_leg(side, ankle, pitch, yaw, toe=0.):
    n = len(ankle)
    pitch, yaw, toe = arr(pitch, n), arr(yaw, n), arr(toe, n)
    return dict(ankle=ankle, D=mm(Ry(yaw), Rx(pitch)), Dt=mm(Ry(yaw), Rx(pitch + toe)), yaw=yaw, pitch=pitch, toe=pitch + toe)


def hip_joint(C, side):
    n = C['n']
    h = RIG.r['Hips'] + np.stack(tri(C['hips'], n), -1)
    return h + mv(ypr(*tri(C['pelvis'], n)), RIG.r[side + 'UpLeg'] - RIG.r['Hips'])


def leg_to(C, side, flex, fwd, out, yaw_extra=0.):
    """ankle position from hip joint: knee flexion `flex`, leg direction rotated fwd (deg, + forward) and out (deg, + outwards)"""
    hp = hip_joint(C, side)
    d = leg_len(side, flex)
    sg = SG[side]
    v = mv(mm(Rx(-np.asarray(fwd, float)), Rz(sg * np.asarray(out, float))), -Y)
    return hp + v * d[:, None]


def air_ctl(t, T_=.8):
    """JumpLoop: airborne, legs reaching a little down, arms out for balance (feet 3-7 cm above the root)"""
    n = len(t)
    u = np.asarray(t, float) / T_
    C = pose0(n)
    sw = lambda a, p: a * (np.sin(2 * np.pi * (u - p)) + np.sin(2 * np.pi * p))
    C['hips'] = [np.full(n, .004) + sw(.002, .3), np.full(n, .055) + sw(.006, .05), np.full(n, .0) + sw(.003, .2)]
    C['pelvis'] = (np.full(n, 3.) + sw(1.5, .15), np.full(n, 7.) + sw(1., .1), np.full(n, -1.5) + sw(1.2, .25))
    C['chest'] = (np.full(n, -1.) + sw(2., .25), np.full(n, 5.) + sw(1.2, .2), np.full(n, 1.) + sw(1.5, .35))
    C['head'] = (np.full(n, 0.) + sw(1.2, .4), np.full(n, 3.) + sw(1., .3), np.full(n, .5) + sw(1., .45))
    for s, fx, ff, fl, fo, pt in (('Left', .01, 14., 44., 2.5, 26.), ('Right', -.01, 3., 30., 3.5, 30.)):
        sg = SG[s]
        k = 1 if s == 'Left' else -1
        a = leg_to(C, s, fl + k * sw(6., .1), ff + k * sw(5., .0), fo)
        C['legs'][s] = air_leg(s, a, pt + k * sw(4., .15), FEET[s][2] * .8, -6.)
        C['arms'][s] = dict(flex=(19. if s == 'Left' else 12.) + sg * sw(5., .1), abd=(40. if s == 'Left' else 35.) + sw(3., .25), twist=10., elbow=(40. if s == 'Left' else 47.) + sg * sw(5., .2), pron=-2., wflex=12. + sw(5., .35), wdev=0.)
        C['clav'][s] = (5. + sw(1., .3), 0.)
    return C


def jumploop():
    T_ = .8
    t = np.arange(int(T_ * FPS) + 1) / FPS
    C = air_ctl(t, T_)
    return finish('JumpLoop', t, C, plant={s: np.zeros(len(t), bool) for s in SIDES}, loop=True, fix=False)


def blend_ctl(t, A, B, w):
    """per-channel blend of two control dicts (legs excluded)"""
    out = dict(A)
    w = np.asarray(w, float)
    for k in ('hips',):
        out[k] = [A[k][i] * (1 - w) + B[k][i] * w for i in range(3)]
    for k in ('pelvis', 'chest', 'head'):
        out[k] = tuple(A[k][i] * (1 - w) + B[k][i] * w for i in range(3))
    out['arms'] = {s: {q: A['arms'][s][q] * (1 - w) + B['arms'][s][q] * w for q in A['arms'][s]} for s in SIDES}
    out['clav'] = {s: tuple(A['clav'][s][i] * (1 - w) + B['clav'][s][i] * w for i in range(2)) for s in SIDES}
    return out


def kv(t, ks, kind='pc'):
    return keys(t, ks, kind)


def jumpstart(P0, L0):
    """P0 = Idle first pose, L0 = JumpLoop first pose (both as packaged end poses)"""
    t = tgrid(.25)
    n = len(t)
    I = pose0(n)
    A = air_ctl(np.zeros(n))
    C = dict(I)
    # body channels: crouch at .105, extension at .19, air pose at .25
    wA = ramp(t, .17, .25)
    C = blend_ctl(t, I, A, wA)
    crouch = kv(t, [(0, 0), (.10, 1), (.135, .85), (.20, 0), (.25, 0)])
    push = kv(t, [(0, 0), (.10, 0), (.185, 1), (.25, 0)])
    C['hips'][1] = C['hips'][1] - .085 * crouch + .050 * push * (1 - wA)
    C['hips'][2] = C['hips'][2] - .028 * crouch + .012 * push
    C['pelvis'] = (C['pelvis'][0], C['pelvis'][1] + 15 * crouch + 3 * push, C['pelvis'][2])
    C['chest'] = (C['chest'][0], C['chest'][1] + 24 * crouch + 2 * push, C['chest'][2])
    C['head'] = (C['head'][0], C['head'][1] - 12 * crouch - 3 * push, C['head'][2])
    for s in SIDES:
        a = C['arms'][s]
        a['flex'] = a['flex'] - 40 * crouch + 34 * push
        a['elbow'] = a['elbow'] + 10 * crouch + 20 * push
        a['abd'] = a['abd'] + 5 * crouch + 12 * push
        a['wflex'] = a['wflex'] - 10 * crouch + 12 * push
    # feet: planted, heels rise from .12 (pivot on the toe joint), leave the ground at TAKEOFF and go to the air pose
    for s in SIDES:
        x, z, yaw = FEET[s]
        heel = kv(t, [(0, 0), (.115, 0), (.19, 38.), (.205, 44.), (.25, 44.)])
        st = stance(s, x, z, yaw, n, heel, 0.)
        ai = A['legs'][s]
        w = ramp(t, TAKEOFF - .005, .25)
        a = st['ankle'] * (1 - w[:, None]) + ai['ankle'] * w[:, None]
        p = st['pitch'] * (1 - w) + ai['pitch'] * w
        q = st['toe'] * (1 - w) + ai['toe'] * w
        yw = st['yaw'] * (1 - w) + ai['yaw'] * w
        C['legs'][s] = air_leg(s, a, p, yw, q - p)
    # keep the crouch reachable: the hips can't be higher than the legs allow while planted
    for s in SIDES:
        y = hips_y(C, s, 6.)
        pl = t < TAKEOFF
        C['hips'][1] = np.where(pl, np.minimum(C['hips'][1], y), C['hips'][1])
    plant = {s: t < TAKEOFF for s in SIDES}
    return finish('JumpStart', t, C, plant=plant, first=P0, last=L0, fix=True, ground_w={s: (t < TAKEOFF - .02).astype(float) for s in SIDES})


def land(L0, P0):
    t = tgrid(.45)
    n = len(t)
    I = pose0(n)
    A = air_ctl(np.zeros(n))
    w = kv(t, [(0, 0), (.03, .25), (.07, .55), (.14, .85), (.30, .98), (.45, 1.)])
    C = blend_ctl(t, A, I, w)
    comp = kv(t, [(0, 0), (.035, .25), (.075, .75), (.13, 1.), (.21, .62), (.31, .12), (.37, -.06), (.41, -.02), (.45, 0)], 'cs')
    C['hips'][1] = C['hips'][1] - .118 * comp
    C['hips'][2] = C['hips'][2] - .030 * comp
    C['pelvis'] = (C['pelvis'][0], C['pelvis'][1] + 14 * comp, C['pelvis'][2])
    lag = kv(t, [(0, 0), (.05, .2), (.10, .7), (.17, 1.), (.26, .7), (.36, .1), (.42, -.04), (.45, 0)], 'cs')
    C['chest'] = (C['chest'][0], C['chest'][1] + 20 * lag, C['chest'][2])
    C['head'] = (C['head'][0], C['head'][1] - 14 * lag + 2 * comp, C['head'][2])
    for s in SIDES:
        a = C['arms'][s]
        a['flex'] = a['flex'] + 16 * lag
        a['abd'] = a['abd'] + 10 * lag
        a['elbow'] = a['elbow'] + 14 * lag
        a['wflex'] = a['wflex'] + 8 * kv(t, [(0, 0), (.12, 0), (.22, 1.), (.34, 0), (.45, 0)], 'cs')
    for s in SIDES:
        x, z, yaw = FEET[s]
        ai = A['legs'][s]
        p_st = kv(t, [(0, 16.), (TOUCH, 16.), (.075, 0.), (.45, 0.)])
        st = stance(s, x, z, yaw, n, p_st, 0.)
        wa = 1 - ramp(t, 0, TOUCH)
        a = st['ankle'] * (1 - wa[:, None]) + ai['ankle'] * wa[:, None]
        p = st['pitch'] * (1 - wa) + ai['pitch'] * wa
        q = st['toe'] * (1 - wa) + ai['toe'] * wa
        yw = st['yaw'] * (1 - wa) + ai['yaw'] * wa
        C['legs'][s] = air_leg(s, a, p, yw, q - p)
    plant = {s: t >= TOUCH for s in SIDES}
    return finish('Land', t, C, plant=plant, first=L0, last=P0, fix=True, ground_w={s: ramp(t, TOUCH - .01, TOUCH + .02) for s in SIDES})


if __name__ == '__main__':
    from preview_tools import *
    import collide
    I = idle()
    P0 = end_pose(I, 0)
    J = jumploop()
    L0 = end_pose(J, 0)
    S = jumpstart(P0, L0)
    Ld = land(L0, P0)
    for c in (S, J, Ld):
        print(c['name'], 'ends', c.get('end0'), c.get('end1'), c.get('gap'), 'knees', [(c['info'][s + 'knee'].min().round(1), c['info'][s + 'knee'].max().round(1), c['info'][s + 'reach'].max().round(3)) for s in SIDES])
        print('  ', collide.worst(collide.check(c, verbose=False, pairs=('arm-body', 'legs'))))
    g = HERE + '/_test.glb'
    export([S, J, Ld], g)
    sheet(g, [dict(out=OUT + 't_jump.png', clip='JumpStart', times=list(S['times'][::1]), views=['left', 'q'], tw=120, th=230, size=1.95, cy=.9),
              dict(out=OUT + 't_jumploop.png', clip='JumpLoop', n=6, loop=True, views=['left', 'q', 'front'], tw=150, th=250, size=1.95, cy=.95),
              dict(out=OUT + 't_land.png', clip='Land', times=list(Ld['times'][::1]), views=['left', 'q'], tw=105, th=230, size=1.95, cy=.9)])
