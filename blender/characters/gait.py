# gait.py - procedural gait (walk forward / backward / run): analytic foot rollers in stance, splines in swing,
# pelvis height solved from a target knee curve, everything periodic (C2) so that loops are perfect.
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from body import *


def eps_d(f, x, h=1e-4, side=0):
    if side > 0:
        return (f(x + h) - f(x)) / h
    if side < 0:
        return (f(x) - f(x - h)) / h
    return (f(x + h) - f(x - h)) / (2 * h)


class Foot:
    """foot trajectory of one leg as a function of its own phase (0 = touch-down, P['to'] = toe-off). Left-leg convention (x>0 = outwards)."""

    def __init__(self, P):
        self.P = P
        self.S = P['v'] * P['T']
        to = P['to']
        e = 1e-5
        a0, a1 = self.st(np.array([to - e])), self.st(np.array([to]))
        b0, b1 = self.st(np.array([0.])), self.st(np.array([e]))
        self.sp = {}
        kto, khs = P.get('kto', 1.), P.get('khs', 1.)
        for c in ('x', 'y', 'z', 'p', 'r'):
            v0, v1 = a1[c][0], b0[c][0]
            s0, s1 = (a1[c][0] - a0[c][0]) / e * kto, (b1[c][0] - b0[c][0]) / e * khs
            if c == 'y':
                s1 = P.get('y_hs_v', s1)
            if c == 'z':
                s1 = s1 + P.get('z_hs_v', 0.)
            if c in P.get('slope_to', {}):
                s0 = P['slope_to'][c]
            if c in P.get('slope_hs', {}):
                s1 = P['slope_hs'][c]
            ks = [(to, v0)] + list(P['sw'].get(c, [])) + [(1., v1)]
            t, v = np.array(ks).T
            self.sp[c] = CubicSpline(t, v, bc_type=((1, s0), (1, s1)))

    def pq(self, ph):
        """foot pitch and toe pitch in stance"""
        P = self.P
        p = P['p_hs'] * (1 - asym(ph, 0, P['ff'], P.get('ffk', .42)))
        hr = np.clip((ph - P['hr']) / (P['to'] - P['hr']), 0, 1)
        p = p + P['p_to'] * hr ** P.get('p_pow', 2.1)
        tr = np.clip((ph - P['tr']) / (P['to'] - P['tr']), 0, 1)
        q = P['q_to'] * tr ** P.get('q_pow', 1.8) + P.get('q_hs', -8.) * (1 - ramp(ph, 0, P['ff'] * .9))
        return p, q

    def st(self, ph):
        P = self.P
        ph = np.asarray(ph, float)
        p, q = self.pq(ph)
        n = len(ph)
        x = arr(P['x'], n)
        f = stance('Left', x, P['z0'] - self.S * ph, P.get('yaw', 5.), n, p, q)
        a = f['ankle']
        rel = np.where(p < 0, np.minimum(q, 0), np.maximum(q, 0) - p)      # toe pitch relative to the foot
        return dict(x=a[:, 0], y=a[:, 1], z=a[:, 2], p=p, r=rel)

    def __call__(self, ph):
        P = self.P
        ph = np.asarray(ph, float) % 1
        st = self.st(np.minimum(ph, P['to']))
        sw = ph > P['to']
        o = {c: np.where(sw, self.sp[c](np.maximum(ph, P['to'])), st[c]) for c in st}
        yaw = P.get('yaw', 5.) + np.where(sw, P.get('yaw_sw', 0.) * np.sin(np.pi * np.clip((ph - P['to']) / (1 - P['to']), 0, 1)) ** 2, 0)
        return np.stack([o['x'], o['y'], o['z']], -1), o['p'], o['p'] + o['r'], yaw, ~sw


def legs(P, ph):
    F = Foot(P)
    out, plant = {}, {}
    for s, off in (('Left', 0.), ('Right', .5)):
        a, p, q, yaw, st = F(ph - off)
        sg = SG[s]
        a = a * np.array([sg, 1, 1])
        out[s] = dict(ankle=a, D=mm(Ry(sg * yaw), Rx(p)), Dt=mm(Ry(sg * yaw), Rx(q)), yaw=sg * yaw, pitch=p, toe=q)
        plant[s] = st
    return out, plant


def pelvis_height(C, ph, P):
    """Fourier pelvis height (period = half cycle) that best matches the target stance knee flexion P['knee'] [(phase,deg,weight)]"""
    tgt = P['knee']
    kt = np.array([k[0] for k in tgt])
    kv = np.array([k[1] for k in tgt], float)
    kw = np.array([k[2] if len(k) > 2 else 1. for k in tgt])
    nh = P.get('nh', 2)

    def build(x, ph):
        y = np.full(len(ph), x[0])
        for k in range(nh):
            y = y + x[1 + 2 * k] * np.cos(4 * np.pi * (k + 1) * ph) + x[2 + 2 * k] * np.sin(4 * np.pi * (k + 1) * ph)
        return y

    C2 = P['_ctl'](kt)

    def res(x):
        c = dict(C2)
        c['hips'] = [C2['hips'][0], build(x, kt), C2['hips'][2]]
        n = c['n']
        h = RIG.r['Hips'] + np.stack(tri(c['hips'], n), -1)
        Dp = ypr(*tri(c['pelvis'], n))
        hip = h + mv(Dp, RIG.r['LeftUpLeg'] - RIG.r['Hips'])
        L = RIG.L['Left']
        d = np.linalg.norm(c['legs']['Left']['ankle'] - hip, axis=-1)
        cosv = (d * d / 2 - L['c0']) / L['amp']
        fl = np.where(cosv < 1, np.arccos(np.clip(cosv, -1, 1)) / d2r, -(cosv - 1) * 900)
        return np.concatenate([(fl - kv) * kw, np.array(x[1:]) * P.get('reg', 60.)])

    s = least_squares(res, np.r_[0., np.zeros(2 * nh)])
    return build(s.x, ph), s.x


def report(C, hips, D, p, info, ph, plant, v, T_):
    """numbers an animator wants: knee flexion, contact height, slide of the planted foot (mm)"""
    o = {}
    n = len(ph)
    for s in SIDES:
        m, V = sole_min(p, D, s)
        pl = plant[s]
        o[s] = dict(knee=info[s + 'knee'], reach=info[s + 'reach'], sole=m)
    return o


# ------------------------------------------------------------------ parameter fitting against textbook gait curves
def flat_get(P, name):
    k = name.split('.')
    if len(k) == 1:
        return P[k[0]]
    if len(k) == 4:                              # sw.c.i.v  -> value (v=1) or phase (v=0) of a swing key
        return P['sw'][k[1]][int(k[2])][int(k[3])]
    return P[k[0]][int(k[1])]                    # list entry, e.g. hf.0


def flat_set(P, name, v):
    k = name.split('.')
    if len(k) == 1:
        P[k[0]] = v
    elif len(k) == 4:
        l = [list(q) for q in P['sw'][k[1]]]
        l[int(k[2])][int(k[3])] = v
        P['sw'] = dict(P['sw'])
        P['sw'][k[1]] = [tuple(q) for q in l]
    else:
        l = list(P[k[0]])
        l[int(k[1])] = v
        P[k[0]] = l


def hf_eval(hf, ph):
    y = np.full(len(ph), hf[0])
    for k in range((len(hf) - 1) // 2):
        y = y + hf[1 + 2 * k] * np.cos(4 * np.pi * (k + 1) * ph) + hf[2 + 2 * k] * np.sin(4 * np.pi * (k + 1) * ph)
    return y


def shoe_points(side, leg):
    L = RIG.L[side]
    tj = leg['ankle'] + mv(leg['D'], L['toe'] - L['ankle'])
    return dict(tip=tj + mv(leg['Dt'], np.array([L['toe'][0], .012, .190]) - L['toe']), tipl=tj + mv(leg['Dt'], L['tip'] - L['toe']),
                ball=tj + mv(leg['Dt'], L['ball'] - L['toe']), heel=leg['ankle'] + mv(leg['D'], L['heel'] - L['ankle']), tj=tj)


def fit(P0, ctl, names, sigma, targets, dense=64, clear=(.66, .965, .016), wk=1., verbose=0, extra=None):
    """least squares on chosen parameters so that knee / thigh / ankle follow target curves, with toe clearance and reach limits"""
    from scipy.interpolate import PchipInterpolator
    ph = np.arange(dense) / dense
    tg = {k: PchipInterpolator(*np.array(v).T)(ph) for k, v in targets.items() if not k.startswith('w_')}
    x0 = np.array([flat_get(P0, n) for n in names], float)
    sg = np.array(sigma, float)

    def build(x):
        P = dict(P0)
        for n, v in zip(names, x0 + x * sg):
            flat_set(P, n, v)
        return P

    def res(x):
        P = build(x)
        try:
            C, plant = ctl(ph, P, height_of(P, ph))
        except ValueError:
            return np.full(dense * 4 + len(x) + 1, 50.)
        n = len(ph)
        h = RIG.r['Hips'] + np.stack(tri(C['hips'], n), -1)
        hip = h + mv(ypr(*tri(C['pelvis'], n)), RIG.r['LeftUpLeg'] - RIG.r['Hips'])
        L = RIG.L['Left']
        F = C['legs']['Left']
        v = F['ankle'] - hip
        d = np.linalg.norm(v, axis=-1)
        cv = (d * d / 2 - L['c0']) / L['amp']
        knee = np.where(cv < .9998, np.arccos(np.clip(cv, -1, .9998)) / d2r, 1.15 - (cv - .9998) * 2500)
        Du, Dl, fx, er = RIG.leg('Left', hip, F['ankle'], mv(Ry(F['yaw'] * .55), X))
        th = mv(Du, L['t0'])
        sh = mv(Dl, L['s0'])
        thigh = np.arctan2(th[:, 2], -th[:, 1]) / d2r
        ank = -np.arctan2(sh[:, 2], -sh[:, 1]) / d2r - F['pitch']
        o = [(knee - tg['knee']) / 4. * wk * targets.get('w_knee', np.ones(n)), (thigh - tg['hip']) / 9. * targets.get('w_hip', np.ones(n)), (ank - tg['ank']) / 12. * targets.get('w_ank', np.ones(n))]
        o.append(np.maximum(6. - knee, 0) / 1.2)
        m = F['ankle'][:, 1] - ankle_h('Left', F['pitch'], F['toe'])
        win = np.clip((ph - P['to']) / .05, 0, 1) * np.clip((1. - ph) / .05, 0, 1)
        o.append(np.where(ph > P['to'], np.maximum(clear[2] * win - m, 0) / .004, 0))
        # smooth ankle acceleration in swing
        o.append(x * .35)
        if extra is not None:
            o.append(extra(P, C))
        return np.concatenate([np.ravel(q) for q in o])

    r = least_squares(res, np.zeros(len(names)), max_nfev=40, verbose=verbose)
    P = build(r.x)
    return P, r


def ballistic(P, ph):
    """pelvis height offset for running: spring-mass dip in stance, free-fall parabola in flight (C1 at touch-down / take-off)"""
    ph = np.asarray(ph, float) % .5
    to, T_ = P['to'], P['T']
    tf = (.5 - to) * T_
    ts = to * T_
    v = 9.81 * tf / 2 * P.get('kv', 1.)
    A = v * ts / np.pi
    s = np.clip(ph / to, 0, 1)
    tau = (ph - to) * T_
    y = np.where(ph < to, -A * np.sin(np.pi * s), v * tau - 9.81 * P.get('kv', 1.) * tau * tau / 2)
    return P['y0'] + y


def height_of(P, ph):
    return ballistic(P, ph) if 'y0' in P else hf_eval(P['hf'], ph)
