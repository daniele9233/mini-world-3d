# clips_walk.py - Walk (1.45 m/s, natural, feminine, confident)
from gait import *

WALK = dict(
    v=1.45, T=26 / 30, to=.615, ff=.095, hr=.33, tr=.50,
    x=.052, yaw=5., yaw_sw=-2.,
    z0=.335, p_hs=-21., p_to=54., q_to=24., q_hs=-6., p_pow=2.2, q_pow=1.7,
    y_hs_v=-.10, z_hs_v=.30, khs=.8,
    sw=dict(
        y=[(.665, .216), (.80, .150), (.905, .121)],
        z=[],
        x=[(.80, .064)],
        p=[(.68, 57.), (.80, 14.), (.90, -15.), (.96, -22.5)],
        r=[(.70, -8.), (.82, -3.), (.93, -6.)]),
    # target knee flexion of the stance leg (phase, degrees from straight, weight)
    knee=[(0., 7., 1.2), (.06, 12.), (.12, 16.5, 1.2), (.18, 15.), (.25, 11.), (.32, 8.), (.38, 7., 1.3), (.44, 9., 1.2), (.50, 17.)],
    nh=2, reg=30.)


def load_fit(P, f):
    import json, os
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f)
    P = dict(P)
    if os.path.exists(f):
        for k, v in json.load(open(f)).items():
            flat_set(P, k, v) if '.' in k else P.__setitem__(k, v)
    return P


def walk_ctl(ph, P=WALK, height=None):
    ph = np.asarray(ph, float)
    n = len(ph)
    lg, plant = legs(P, ph)
    s = dict(
        n=n,
        # pelvis: lateral sway towards the stance leg, small fore-aft surge, vertical solved from the knees
        hips=[osc(ph, .021, .295), np.zeros(n) if height is None else height, P.get('zoff', .004) + osc(ph, .006, .13, 2)],
        pelvis=(osc(ph, -7.5, .015), 3.2 + osc(ph, 1.1, .06, 2), osc(ph, 5.2, .16) + osc(ph, .7, .10, 3)),
        chest=(osc(ph, 5.5, .035), 1.2 + osc(ph, 1.2, .12, 2), osc(ph, -2.6, .20)),
        head=(osc(ph, -.8, .05), 1.0 + osc(ph, .9, .30, 2), osc(ph, -.9, .24)),
        spine_w=(.24, .60, 1.), neck_w=.5, arm_b=.45,
        clav={}, arms={}, legs=lg)
    for sd, off in (('Left', 0.), ('Right', .5)):
        q = ph - off
        # arm of this side is back when its own leg lands (q = 0) and forward at q = .5
        fl = -2.5 + osc(q, -21., .045) + osc(q, 1.6, .30, 2)
        el = 23. + osc(q, -9., .105) + osc(q, 1.8, .40, 2)
        s['arms'][sd] = dict(
            flex=fl, abd=P.get('abd', {'Left': 22.5, 'Right': 23.})[sd] + osc(q, -.8, .05) + osc(q, 1.1, .30, 2),
            twist=33. + osc(q, -6., .07), elbow=el, pron=13. + osc(q, -5., .12),
            wflex=5. + osc(q, 7., .16), wdev=osc(q, 3., .16))
        s['clav'][sd] = (-1.5 + osc(q, .9, .16, 2), .5 + osc(q, -3.6, .05))
    return s, plant


def make(P=WALK, name='Walk', ctl=walk_ctl, fix=True):
    N = int(round(P['T'] * FPS))
    ph = np.arange(N + 1) / N
    P = dict(P)
    P['_ctl'] = lambda q: ctl(q, P)[0]
    if 'hf' in P or 'y0' in P:
        h, x = height_of(P, ph), P.get('hf')
    else:
        c0, _ = ctl(ph, P)
        h, x = pelvis_height(c0, ph, P)
    C, plant = ctl(ph, P, h)
    if fix:
        hips, D, p, info = ground(C, {s: plant[s].astype(float) for s in SIDES}, loop=False)
    else:
        hips, D, p, info = solve(C)
    cl = to_clip(name, ph * P['T'], hips, D)
    gap = max(np.abs(cl['lq'][b][0] - cl['lq'][b][-1] * np.sign((cl['lq'][b][0] * cl['lq'][b][-1]).sum())).max() for b in cl['lq'])
    cl['gap'] = max(gap, np.abs(cl['hips'][0] - cl['hips'][-1]).max())
    close_loop(cl)
    cl.update(C=C, D=D, p=p, info=info, plant=plant, ph=ph, P=P, hfit=x, loop=True)
    return cl


if __name__ == '__main__':
    c = make()
    print('gap', c['gap'], 'height fit', np.round(c['hfit'], 4), 'hips y range', c['hips'][:, 1].min(), c['hips'][:, 1].max())
    for s in SIDES:
        m, _ = sole_min(c['p'], c['D'], s)
        print(s, 'knee', np.round(c['info'][s + 'knee'][:26], 0).astype(int).tolist())
        print('   reach err', np.round(c['info'][s + 'reach'].max(), 4), 'sole mm', np.round(m * 1000, 1).tolist())
