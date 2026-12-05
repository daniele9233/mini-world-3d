# clips_sitmove.py - SitDown (1.1 s), SitIdle (5 s loop), StandUp (0.9 s)
from clips_sit import *
from clips_jump import blend_ctl


def kp(t, ks):
    return keys(t, ks, 'pc')


def legs_blend(C, t, heel, kyaw_w):
    n = len(t)
    for s in SIDES:
        x, z, yw = FEET[s]
        C['legs'][s] = stance(s, x, z, yw, n, heel, 0.)
        C['legs'][s]['kyaw'] = -SG[s] * 9. * kyaw_w


def sitdown(P0, S0):
    t = tgrid(1.1)
    n = len(t)
    I, E = pose0(n), seated(n)
    C = blend_ctl(t, I, E, ramp(t, .15, .9))
    C['hips'][0] = I['hips'][0] * (1 - ramp(t, .15, .85)) + E['hips'][0] * ramp(t, .15, .85)
    z0, y0 = I['hips'][2][0], I['hips'][1][0]
    C['hips'][2] = kp(t, [(0, z0), (.12, z0 - .008), (.32, -.06), (.52, -.165), (.70, -.262), (.82, -.297), (.92, -.305), (1.1, -.305)])
    C['hips'][1] = kp(t, [(0, y0), (.12, y0 - .010), (.32, -.068), (.52, -.150), (.70, -.207), (.80, -.229), (.865, -.2385), (.96, -.2315), (1.1, -.233)])
    C['pelvis'] = (C['pelvis'][0], kp(t, [(0, I['pelvis'][1][0]), (.25, 9.), (.5, 15.), (.68, 8.), (.82, -5.), (.95, -11.5), (1.1, -11.)]), C['pelvis'][2])
    C['chest'] = (C['chest'][0], kp(t, [(0, I['chest'][1][0]), (.25, 13.), (.5, 27.), (.70, 25.), (.86, 19.), (1.0, 15.5), (1.1, 16.)]), C['chest'][2])
    C['head'] = (kp(t, [(0, I['head'][0][0]), (.12, -7.), (.32, -15.), (.52, -7.), (.76, 2.), (1.1, 3.)]),
                 kp(t, [(0, I['head'][1][0]), (.15, 6.), (.45, 8.), (.7, 6.), (.9, 3.), (1.1, 2.5)]), C['head'][2])
    # arms: counterbalance forward while lowering, then the hands land on the thighs
    for s in SIDES:
        a = C['arms'][s]
        fw = bump(t, .2, .5, .6, .9)
        a['flex'] = I['arms'][s]['flex'] * (1 - ramp(t, .2, .6)) + 26. * fw + E['arms'][s]['flex'] * ramp(t, .6, .95)
        a['elbow'] = a['elbow'] + 14. * fw
        a['abd'] = a['abd'] + 4. * fw
    lift = .045 * (1 - ramp(t, .80, .97))           # the hands come down onto the thighs from above
    C['ik'] = {s: dict(w=ramp(t, .60, .93), wa=ramp(t, .56, .90), wh=ramp(t, .66, .97), fn=thigh_hand(s, *HANDS[s], lift=lift), pf=.6) for s in SIDES}
    legs_blend(C, t, kp(t, [(0, 0.), (.55, 0.), (.85, 20.), (.95, 24.), (1.1, 23.)]), ramp(t, .3, .95))
    return finish('SitDown', t, C, first=P0, last=S0, fix=True)


def sitidle_ctl(t, T_=5.):
    n = len(t)
    E = seated(n)
    u = t / T_
    b = breath(t / 2.5)
    lf = lambda a, k, p: a * (np.sin(2 * np.pi * (k * u - p)) + np.sin(2 * np.pi * p))
    look = 12. * bump(t, 1.0, 1.7, 2.3, 3.0) - 8. * bump(t, 3.2, 3.8, 4.2, 4.85)
    E['hips'][0] = E['hips'][0] + lf(.003, 1, .2)
    E['hips'][1] = E['hips'][1] - .0012 * b
    E['chest'] = (E['chest'][0] + .3 * look + lf(.4, 1, .1), E['chest'][1] - 1.0 * b + lf(.6, 1, .35), E['chest'][2] + lf(.5, 1, .6))
    E['pelvis'] = (E['pelvis'][0] + lf(.4, 1, .3), E['pelvis'][1] + lf(.4, 1, .5), E['pelvis'][2] + lf(.3, 2, .1))
    E['head'] = (E['head'][0] + look + lf(.6, 2, .2), E['head'][1] + .4 * b - 2. * bump(t, 1.1, 1.8, 2.2, 2.9) + lf(.5, 2, .4), E['head'][2] + 2.5 * bump(t, 1.2, 1.9, 2.2, 3.0) - 1.5 * bump(t, 3.3, 3.9, 4.1, 4.8) + lf(.4, 1, .7))
    for s in SIDES:
        E['clav'][s] = (E['clav'][s][0] + 1.4 * b, E['clav'][s][1])
    # one heel lowers a little and comes back (the ball of the foot never moves)
    heel = {'Left': 23. - 6. * bump(t, 1.4, 2.2, 3.2, 4.0), 'Right': 23. - 2. * bump(t, 2.6, 3.2, 3.8, 4.6)}
    for s in SIDES:
        x, z, yw = FEET[s]
        E['legs'][s] = stance(s, x, z, yw, n, heel[s], 0.)
        E['legs'][s]['kyaw'] = -SG[s] * 9.
    E['ik'] = {s: dict(w=np.ones(n), fn=thigh_hand(s, HANDS[s][0] + .015 * bump(t, 2.0, 2.8, 3.4, 4.2) * (s == 'Left'), HANDS[s][1]), pf=.6) for s in SIDES}
    return E


def sitidle():
    T_ = 5.
    t = np.arange(int(T_ * FPS) + 1) / FPS
    return finish('SitIdle', t, sitidle_ctl(t, T_), loop=True, fix=True)


def standup(S0, P0):
    t = tgrid(.9)
    n = len(t)
    I, E = pose0(n), seated(n)
    C = blend_ctl(t, E, I, ramp(t, .25, .85))
    z0, y0 = I['hips'][2][0], I['hips'][1][0]
    C['hips'][0] = E['hips'][0] * (1 - ramp(t, .2, .8)) + I['hips'][0] * ramp(t, .2, .8)
    C['hips'][2] = kp(t, [(0, -.305), (.16, -.293), (.36, -.205), (.56, -.075), (.74, -.012), (.9, z0)])
    C['hips'][1] = kp(t, [(0, -.233), (.14, -.2315), (.30, -.207), (.45, -.135), (.60, -.052), (.74, -.009), (.82, y0 + .0015), (.9, y0)])
    C['pelvis'] = (C['pelvis'][0], kp(t, [(0, -11.), (.18, 5.), (.36, 15.), (.54, 12.), (.72, 5.), (.9, I['pelvis'][1][0])]), C['pelvis'][2])
    C['chest'] = (C['chest'][0], kp(t, [(0, 16.), (.18, 29.), (.36, 32.), (.54, 21.), (.71, 7.), (.81, -.8), (.9, I['chest'][1][0])]), C['chest'][2])
    C['head'] = (C['head'][0], kp(t, [(0, 2.5), (.2, 5.), (.45, 3.), (.7, 0.), (.9, I['head'][1][0])]), C['head'][2])
    for s in SIDES:
        a = C['arms'][s]
        sw = bump(t, .35, .55, .62, .9)
        a['abd'] = a['abd'] + 5. * sw
        a['elbow'] = a['elbow'] + 10. * sw
        a['flex'] = a['flex'] + 6. * sw
    lift = .04 * ramp(t, .26, .42)                  # the hands leave the thighs upwards
    C['ik'] = {s: dict(w=1 - ramp(t, .32, .64), wa=1 - ramp(t, .28, .6), wh=1 - ramp(t, .36, .7), fn=thigh_hand(s, *HANDS[s], lift=lift), pf=.6) for s in SIDES}
    legs_blend(C, t, kp(t, [(0, 23.), (.14, 12.), (.27, 0.), (.9, 0.)]), 1 - ramp(t, .15, .75))
    return finish('StandUp', t, C, first=S0, last=P0, fix=True)


def seat_check(c):
    """buttocks / seat: lowest point behind the seat front edge, every frame"""
    out = []
    for f in range(len(c['times'])):
        V = RIG.skin('L3_corpo', c['p'], c['D'], frame=f)
        m = np.isin(DOM, ['Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine'])
        q = V[m]
        k = q[q[:, 2] < -.15]
        out.append(float(k[:, 1].min()) if len(k) else 9.)
    return np.array(out)


if __name__ == '__main__':
    from preview_tools import *
    import collide
    P0 = end_pose(idle(), 0)
    SI = sitidle()
    S0 = end_pose(SI, 0)
    SD = sitdown(P0, S0)
    SU = standup(S0, P0)
    for c in (SD, SI, SU):
        sc = seat_check(c)
        print(c['name'], 'ends', c.get('end0'), c.get('end1'), c.get('gap'), 'seat min (behind edge)', sc.min().round(3), 'knees', [(c['info'][s + 'knee'].min().round(0), c['info'][s + 'knee'].max().round(0), c['info'][s + 'reach'].max().round(3)) for s in SIDES])
        print('   seat by frame', np.round(sc, 3)[::3].tolist())
    g = HERE + '/_test.glb'
    export([SD, SI, SU], g)
    sheet(g, [dict(out=OUT + 't_SitDown.png', clip='SitDown', n=10, views=['left', 'q', 'front'], tw=130, th=220, size=1.85, cy=.85, seat=dict(h=SEAT_H, front=-.15)),
              dict(out=OUT + 't_SitIdle.png', clip='SitIdle', n=8, loop=True, views=['q', 'front'], tw=130, th=220, size=1.85, cy=.85, seat=dict(h=SEAT_H, front=-.15)),
              dict(out=OUT + 't_StandUp.png', clip='StandUp', n=10, views=['left', 'q', 'front'], tw=130, th=220, size=1.85, cy=.85, seat=dict(h=SEAT_H, front=-.15))])
