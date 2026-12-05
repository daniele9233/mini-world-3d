# clips_run.py - Run (relaxed, 4.2 m/s)
import sys
from clips_walk import *

RUN = dict(
    v=4.2, T=20 / 30, to=.272, ff=.045, ffk=.5, hr=.085, tr=.175,
    x=.050, yaw=4., yaw_sw=0.,
    z0=.235, p_hs=-9., p_to=62., q_to=30., q_hs=-3., p_pow=1.75, q_pow=1.6,
    y_hs_v=-.9, z_hs_v=.0, khs=.9, kto=1.,
    sw=dict(
        y=[(.36, .330), (.46, .425), (.57, .395), (.70, .270), (.84, .185), (.93, .155)],
        z=[(.36, -.45), (.48, -.385), (.60, -.14), (.72, .16), (.84, .345), (.93, .345)],
        x=[(.40, .058), (.60, .066), (.80, .060)],
        p=[(.335, 82.), (.43, 100.), (.54, 92.), (.66, 52.), (.77, 18.), (.87, -2.), (.95, -9.)],
        r=[(.34, -12.), (.45, -4.), (.60, 0.), (.80, -3.), (.93, -4.)]),
    y0=-.045, kv=1., zoff=.0)

KNEE = [(0, 18), (.06, 32), (.12, 41), (.18, 36), (.23, 27), (.272, 22), (.34, 36), (.42, 66), (.50, 92), (.57, 102), (.64, 95), (.71, 73), (.79, 45), (.87, 23), (.94, 14), (1, 18)]
HIP = [(0, 29), (.06, 25), (.12, 15), (.18, 2), (.24, -13), (.29, -21), (.35, -23), (.42, -14), (.5, 5), (.58, 23), (.66, 36), (.74, 43), (.82, 43), (.9, 38), (1, 29)]
ANK = [(0, 5), (.06, 12), (.12, 22), (.18, 18), (.24, -4), (.28, -20), (.35, -24), (.45, -14), (.6, 0), (.8, 3), (1, 5)]


def run_ctl(ph, P=RUN, height=None):
    ph = np.asarray(ph, float)
    n = len(ph)
    lg, plant = legs(P, ph)
    s = dict(
        n=n,
        hips=[osc(ph, .011, .16), np.zeros(n) if height is None else height, P.get('zoff', 0.) + osc(ph, .008, .02, 2)],
        pelvis=(osc(ph, -8.5, .0), 9.5 + osc(ph, 2.2, .24, 2), osc(ph, 5.2, .145) + osc(ph, 1.0, .12, 3)),
        chest=(osc(ph, 12.5, .045), 8.5 + osc(ph, 2.2, .17, 2), osc(ph, -3.2, .19)),
        head=(osc(ph, 1.2, .08), 3.2 + osc(ph, 1.4, .30, 2), osc(ph, -1.1, .24)),
        spine_w=(.24, .58, 1.), neck_w=.45, arm_b=.75,
        clav={}, arms={}, legs=lg)
    for sd, off in (('Left', 0.), ('Right', .5)):
        q = ph - off
        fl = -17. + osc(q, -30., .05) + osc(q, 2.5, .32, 2)
        el = 86. + osc(q, -11., .13) + osc(q, 5., .40, 2)
        s['arms'][sd] = dict(
            flex=fl, abd={'Left': 27., 'Right': 29.}[sd] + osc(q, 3.5, .05), twist=1. + osc(q, -6., .06), elbow=el,
            pron=4. + osc(q, -6., .16), wflex=6. + osc(q, 7., .19), wdev=osc(q, 4., .19))
        s['clav'][sd] = (2. + osc(q, 1.6, .20, 2), 1. + osc(q, -5.5, .05))
    return s, plant


def fit_run(verbose=0):
    P = dict(RUN)
    names = ['y0', 'kv', 'z0', 'y_hs_v'] + ['sw.y.%d.1' % i for i in range(6)] + ['sw.z.%d.1' % i for i in range(6)]
    sig = [.02, .15, .03, .4] + [.03] * 6 + [.04] * 6
    n = 72
    ph = np.arange(n) / n

    def extra(P, C):
        # smooth ankle path in swing: penalise jerky second differences
        F = C['legs']['Left']
        a = F['ankle']
        dd = np.diff(np.vstack([a, a[:2]]), 2, axis=0)
        sw = (ph > P['to'] + .02) & (ph < .97)
        j = np.diff(np.vstack([dd, dd[:1]]), axis=0) * sw[:, None]
        return np.r_[j[:, 1] * 60, j[:, 2] * 60, (P['kv'] - 1) * 3]
    P2, r = fit(P, lambda q, P, h=None: run_ctl(q, P, h), names, sig, dict(knee=KNEE, hip=HIP, ank=ANK, w_hip=np.full(n, 1.4)), dense=n, clear=(.3, .97, .03), extra=extra)
    return P2, r, names


def get():
    P = load_fit(RUN, 'run_fit.json')
    P['sw'] = {k: [tuple(q) for q in v] for k, v in P['sw'].items()}
    return P


def run():
    return make(get(), 'Run', run_ctl)


if __name__ == '__main__':
    import json
    import plot_gait
    P2, r, names = fit_run()
    print('cost', r.cost, {n: round(float(flat_get(P2, n)), 3) for n in names})
    json.dump({k: P2[k] for k in ('y0', 'kv', 'z0', 'y_hs_v', 'sw')}, open('run_fit.json', 'w'), default=lambda o: float(o))
    plot_gait.pelvis_height = lambda c, ph, PP: (ballistic(P2, ph), None)
    P2['knee'] = KNEE
    plot_gait.NORM = dict(knee=KNEE, hip=HIP, ank=ANK)
    plot_gait.plot(run_ctl, P2, sys.argv[1])
