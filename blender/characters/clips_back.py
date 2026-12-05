# clips_back.py - WalkBack: backward walk (~0.85 m/s). Authored as a slow forward gait played in reverse time,
# so the toes touch down first and the heel peels off last; the upper body is authored in real time (lags stay lags).
import sys
from clips_walk import *

BACK = dict(
    v=.85, T=30 / 30, to=.64, ff=.10, ffk=.5, hr=.36, tr=.54,
    x=.060, yaw=6., yaw_sw=-1.,
    z0=.20, p_hs=-14., p_to=34., q_to=12., q_hs=-4., p_pow=2.0, q_pow=1.6,
    y_hs_v=-.25, z_hs_v=0., khs=.8,
    sw=dict(
        y=[(.71, .175), (.80, .160), (.90, .128)],
        z=[(.82, .02)],
        x=[(.82, .068)],
        p=[(.70, 36.), (.78, 22.), (.86, 4.), (.93, -10.)],
        r=[(.72, -6.), (.85, -3.), (.94, -4.)]),
    hf=[-.010, -.010, 0., 0., 0.])

KNEE = [(0, 6), (.08, 11), (.16, 13), (.26, 10), (.36, 7), (.46, 7), (.56, 13), (.64, 24), (.72, 42), (.79, 52), (.86, 42), (.93, 20), (1, 6)]
HIP = [(0, 20), (.15, 14), (.3, 3), (.45, -8), (.6, -11), (.7, -4), (.8, 10), (.9, 19), (1, 20)]
ANK = [(0, 0), (.1, -3), (.3, 5), (.5, 8), (.64, -6), (.75, -2), (.9, 0), (1, 0)]


def back_ctl(ph, P=BACK, height=None):
    ph = np.asarray(ph, float)
    n = len(ph)
    q = (1 - ph) % 1                       # reversed gait phase
    lg, plant = legs(P, q)
    hb = np.zeros(n) if height is None else height
    s = dict(
        n=n,
        hips=[osc(ph, .018, .62), hb, -.012 + osc(ph, .004, .80, 2)],
        pelvis=(osc(ph, -5., .985), 4.5 + osc(ph, .8, .94, 2), osc(ph, 3.6, .55)),
        chest=(osc(ph, 3.5, .95), 3.0 + osc(ph, .8, .90, 2), osc(ph, -1.6, .50)),
        head=(osc(ph, -.7, .95), -1.5 + osc(ph, .7, .75, 2), osc(ph, -.7, .55)),
        spine_w=(.26, .62, 1.), neck_w=.5, arm_b=.5,
        clav={}, arms={}, legs=lg)
    for sd, off in (('Left', 0.), ('Right', .5)):
        u = ph - off
        # the arm is forward when its own leg is back (opposition), small swing, a touch more bent and away from the hips
        s['arms'][sd] = dict(
            flex=1. + osc(u, 9., .07), abd={'Left': 24.5, 'Right': 26.5}[sd] + osc(u, .8, .05),
            twist=34. + osc(u, -3., .1), elbow=27. + osc(u, 5., .13), pron=12. + osc(u, -3., .15),
            wflex=7. + osc(u, 4., .2), wdev=osc(u, 2., .2))
        s['clav'][sd] = (-1. + osc(u, .6, .15, 2), .5 + osc(u, 2., .07))
    return s, plant


def fit_back():
    P = dict(BACK)
    names = ['hf.0', 'hf.1', 'hf.2', 'hf.3', 'hf.4', 'z0', 'sw.y.0.1', 'sw.y.1.1', 'sw.y.2.1', 'sw.z.0.1']
    sig = [.02, .012, .012, .006, .006, .03, .02, .02, .012, .04]

    def ctl(qq, P, h=None):
        # fit in the forward (gait) phase: feed reversed phase so that legs() sees qq
        return back_ctl((1 - np.asarray(qq)) % 1, P, h)
    P2, r = fit(P, ctl, names, sig, dict(knee=KNEE, hip=HIP, ank=ANK), clear=(.68, .97, .014))
    return P2, r, names


def get():
    P = load_fit(BACK, 'back_fit.json')
    P['sw'] = {k: [tuple(q) for q in v] for k, v in P['sw'].items()}
    return P


def walkback():
    P = get()
    N = int(round(P['T'] * FPS))
    ph = np.arange(N + 1) / N
    h = hf_eval(P['hf'], (1 - ph) % 1)
    C, plant = back_ctl(ph, P, h)
    hips, D, p, info = ground(C, {s: plant[s].astype(float) for s in SIDES})
    cl = to_clip('WalkBack', ph * P['T'], hips, D)
    cl['gap'] = max(max(qang(cl['lq'][b][0], cl['lq'][b][-1]) for b in cl['lq']), np.abs(cl['hips'][0] - cl['hips'][-1]).max() * 1000)
    close_loop(cl)
    cl.update(C=C, D=D, p=p, info=info, plant=plant, ph=ph, P=P, loop=True)
    return cl


if __name__ == '__main__':
    import json
    P2, r, names = fit_back()
    print('cost', r.cost, {n: round(float(flat_get(P2, n)), 3) for n in names})
    json.dump({k: P2[k] for k in ('hf', 'z0', 'sw')}, open('back_fit.json', 'w'), default=lambda o: float(o))
    from preview_tools import *
    import collide
    c = walkback()
    print('gap', c['gap'], 'knee', c['info']['Leftknee'].min().round(1), c['info']['Leftknee'].max().round(1))
    print(collide.worst(collide.check(c, range(0, 30, 3), verbose=False, pairs=('arm-body', 'legs'))))
    quick(c, 't_back.png', n=10, views=('front', 'left', 'q2', 'back'), tw=150, th=240, speed=-.85)
