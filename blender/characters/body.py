# body.py - control layer: turns a dict of control curves into bone world deltas, with ground contact correction on the real skinned shoe.
import numpy as np
from rigcore import *

RIG = Rig()
SIDES = ('Left', 'Right')
SG = {'Left': 1.0, 'Right': -1.0}


def arr(v, n):
    return np.broadcast_to(np.asarray(v, float), (n,)).copy()


def tri(c, n):
    c = c or (0, 0, 0)
    return [arr(v, n) for v in c]


# sole vertices of each shoe (body mesh)
_m = RIG.mesh['L3_corpo']
_dom = np.array(RIG.joints)[_m['J'][np.arange(len(_m['J'])), _m['W'].argmax(1)]]
DOM = _dom
SOLE = {s: np.flatnonzero(((_dom == s + 'Foot') | (_dom == s + 'ToeBase')) & (_m['P'][:, 1] < .022)) for s in SIDES}


def solve(C):
    """C: control dict (see clips). Returns (hips position, D, positions, info)"""
    n = C['n']
    D, info = {}, {}
    hips = RIG.r['Hips'] + np.stack(tri(C.get('hips'), n), -1)
    D['Hips'] = ypr(*tri(C.get('pelvis'), n))
    chest = ypr(*tri(C.get('chest'), n))
    rel = T(D['Hips']) @ chest
    w = C.get('spine_w', (.30, .66, 1.))
    D['Spine'], D['Spine1'], D['Spine2'] = [D['Hips'] @ powm(rel, k) for k in w]
    head = ypr(*tri(C.get('head'), n))
    D['Head'] = head
    D['Neck'] = chest @ powm(T(chest) @ head, C.get('neck_w', .45))
    # legs
    p = {'Hips': hips}

    def place(b):
        q = RIG.parent[b]
        p[b] = p[q] + mv(D[q], RIG.r[b] - RIG.r[q])

    for b in ('Spine', 'Spine1', 'Spine2', 'Neck', 'Head'):
        place(b)
    pel_yaw = np.arctan2(D['Hips'][:, 0, 2], D['Hips'][:, 2, 2]) / d2r
    for s in SIDES:
        F = C['legs'][s]
        place(s + 'UpLeg')
        fyaw = np.arctan2(F['D'][:, 0, 2] if 'yaw' not in F else np.sin(F['yaw'] * d2r), F['D'][:, 2, 2] if 'yaw' not in F else np.cos(F['yaw'] * d2r)) / d2r
        kw = F.get('kw', .55)
        axis = mv(Ry(pel_yaw * (1 - kw) + fyaw * kw + arr(F.get('kyaw', 0), n)), X)
        Du, Dl, flex, err = RIG.leg(s, p[s + 'UpLeg'], F['ankle'], axis)
        D[s + 'UpLeg'], D[s + 'Leg'] = Du, Dl
        place(s + 'Leg')
        place(s + 'Foot')
        D[s + 'Foot'], D[s + 'ToeBase'] = F['D'], F['Dt']
        place(s + 'ToeBase')
        info[s + 'knee'], info[s + 'reach'] = flex, err
    # arms
    for s in SIDES:
        sg = SG[s]
        el, pr = [arr(v, n) for v in C.get('clav', {}).get(s, (0, 0))]
        D[s + 'Shoulder'] = mm(chest, Ry(-sg * pr), Rz(sg * el))
        place(s + 'Shoulder')
        place(s + 'Arm')
        B = slerpm(Ry(np.arctan2(chest[:, 0, 2], chest[:, 2, 2]) / d2r), chest, C.get('arm_b', .6))
        fk = {k: arr(v, n) for k, v in C['arms'][s].items()}
        Da, Df, Dh = RIG.arm_fk(s, B, **fk)
        ik = C.get('ik', {}).get(s)
        if ik is not None:
            wr, pole, Dh2 = ik['fn'](dict(p=p, D=D, n=n, fk=(Da, Df, Dh)))
            Da2, Df2, Dh2, inf = RIG.arm_ik(s, p[s + 'Arm'], wr, pole, Dh2, pf=ik.get('pf', .5))
            wgt = arr(ik['w'], n)
            wa = arr(ik.get('wa', wgt), n)
            wh = arr(ik.get('wh', wgt), n)
            # blend in joint space (shoulder, elbow, wrist): keeps every joint inside its natural range while blending
            e, h = slerpm(T(Da) @ Df, T(Da2) @ Df2, wgt), slerpm(T(Df) @ Dh, T(Df2) @ Dh2, wh)
            Da = slerpm(Da, Da2, wa)
            Df = Da @ e
            Dh = Df @ h
            info[s + 'armik'] = inf
        D[s + 'Arm'], D[s + 'ForeArm'], D[s + 'Hand'] = Da, Df, Dh
        place(s + 'ForeArm')
        place(s + 'Hand')
    return hips, D, p, info


def sole_min(p, D, side):
    v = RIG.skin('L3_corpo', p, D, SOLE[side])
    return v[..., 1].min(1), v


def smooth(x, k, loop=False):
    """small gaussian smoothing"""
    if k <= 0:
        return x
    r = int(np.ceil(3 * k))
    w = np.exp(-.5 * (np.arange(-r, r + 1) / k) ** 2)
    w /= w.sum()
    pad = np.pad(x, r, mode='wrap' if loop else 'edge')
    return np.convolve(pad, w, 'valid')


def ground(C, plant, loop=False, it=2, sm=.0, clear=.0):
    """lift/lower each ankle so that the real shoe sole touches y=0 while planted (plant[side] in 0..1), and never goes below `clear` in swing"""
    for _ in range(it):
        hips, D, p, info = solve(C)
        for s in SIDES:
            m, _v = sole_min(p, D, s)
            w = plant[s]
            corr = -m * w + np.maximum(clear - m, 0) * (1 - w)
            corr = smooth(corr, sm, loop) if sm else corr
            C['legs'][s]['ankle'] = C['legs'][s]['ankle'] + corr[:, None] * Y
    return solve(C)


def stance(side, x, z, yaw, n, pitch=0., toe=0., y=0., xz_tip=None):
    """planted foot: x,z = ground position of the ankle projection when flat; pitch>0 = heel up about the toe joint, pitch<0 = toe up about
    the heel; toe = global pitch of the toe segment (>0: the toe joint rises about the shoe tip; <0 only toe-up together with the foot)"""
    L = RIG.L[side]
    x, z, yaw, pitch, y, toe = [arr(v, n) for v in (x, z, yaw, pitch, y, toe)]
    flat = np.stack([x, y * 0 + L['ankle'][1], z], -1)           # ankle of the flat foot
    Dy = Ry(yaw)
    Df = mm(Dy, Rx(pitch))
    tip = flat + mv(Dy, L['tip'] - L['ankle'])
    tj = np.where((toe > 0)[:, None], tip + mv(mm(Dy, Rx(np.maximum(toe, 0))), L['toe'] - L['tip']), flat + mv(Dy, L['toe'] - L['ankle']))
    heel = flat + mv(Dy, L['heel'] - L['ankle'])
    a = np.where((pitch >= 0)[:, None], tj + mv(Df, L['ankle'] - L['toe']), heel + mv(Df, L['ankle'] - L['heel']))
    qg = np.where(pitch < 0, pitch + np.minimum(toe, 0), np.maximum(toe, 0))
    a[:, 1] = ankle_h(side, pitch, qg) + y
    return dict(ankle=a, D=Df, Dt=mm(Dy, Rx(qg)), yaw=yaw, pitch=pitch, toe=qg)


def to_clip(name, times, hips, D):
    lq = RIG.locals(D)
    return dict(name=name, times=np.asarray(times, float), hips=np.asarray(hips, float), lq=lq)


def close_loop(clip):
    """make the last key identical to the first one (bitwise) for perfect loops"""
    clip['hips'][-1] = clip['hips'][0]
    for b in clip['lq']:
        a, z = clip['lq'][b][0], clip['lq'][b][-1]
        clip['lq'][b][-1] = a if (a * z).sum() > 0 else -a
    return clip


def leg_len(side, flex):
    """hip-ankle distance for a knee flexion (deg from straight)"""
    L = RIG.L[side]
    return np.sqrt(2 * (L['c0'] + L['amp'] * np.cos(np.asarray(flex, float) * d2r)))


def hips_y(C, side, flex):
    """vertical hips offset that gives this knee flexion on that side (other controls fixed)"""
    n = C['n']
    h = np.stack(tri(C.get('hips'), n), -1)
    Dp = ypr(*tri(C.get('pelvis'), n))
    off = RIG.r['Hips'] + h + mv(Dp, RIG.r[side + 'UpLeg'] - RIG.r['Hips'])
    a = C['legs'][side]['ankle']
    d = leg_len(side, arr(flex, n))
    q = d * d - (off[:, 0] - a[:, 0]) ** 2 - (off[:, 2] - a[:, 2]) ** 2
    return a[:, 1] + np.sqrt(np.maximum(q, 1e-6)) - off[:, 1] + h[:, 1]


# ------------------------------------------------------------ exact shoe contact: ankle height that makes the real sole touch y=0
from scipy.interpolate import RectBivariateSpline
_P, _Q = np.arange(-60, 92, 2.), np.arange(-70, 72, 2.)


def _contact(side):
    m = RIG.mesh['L3_corpo']
    ix = SOLE[side]
    P, J, W = m['P'][ix], m['J'][ix], m['W'][ix]
    jn = np.array(RIG.joints)
    wt = (W * (jn[J] == side + 'ToeBase')).sum(1)
    wf = (W * ((jn[J] == side + 'Foot') | (jn[J] == side + 'Leg'))).sum(1)
    s = wt + wf
    wt, wf = wt / s, wf / s
    a, t = RIG.r[side + 'Foot'], RIG.r[side + 'ToeBase']
    tab = np.empty((len(_P), len(_Q)))
    for i, pp in enumerate(_P):
        Df = Rx(pp)
        yf = (P - a) @ Df.T[:, 1]
        yj = (Df @ (t - a))[1]
        Dt = Rx(_Q)                                  # (nq,3,3)
        yt = np.einsum('vj,qj->qv', P - t, Dt[:, 1, :]) + yj
        tab[i] = -(wf * yf + wt * yt).min(1)
    return tab


_TAB = {s: _contact(s) for s in SIDES}
_SPL = {s: RectBivariateSpline(_P, _Q, _TAB[s], kx=1, ky=1) for s in SIDES}


def ankle_h(side, p, q):
    """ankle height for ground contact given foot pitch p and global toe pitch q (deg)"""
    return _SPL[side](p, q, grid=False)


# ------------------------------------------------------------ hand landmarks (hand frame: along fingers, thumb side, palm normal)
HPT = dict(tips=(.183, 0., .020), pads=(.160, .004, .026), palm=(.080, .0, .030), heelp=(.030, .0, .026), wrist=(0, 0, 0), knuck=(.095, 0, -.03))


def hand_vec(side, pt):
    A = RIG.A
    a, b, c = HPT[pt] if isinstance(pt, str) else pt
    v = A['hl'] * a + A['ht'] * b + A['hp'] * c
    return v @ MIR if side == 'Right' else v


def reach(side, contact, fingers, palm, pt='pads'):
    """wrist position and hand D so that landmark pt of the hand sits on `contact`"""
    Dh = RIG.hand_frame(side, unit(np.asarray(fingers, float)), np.asarray(palm, float))
    return contact - mv(Dh, hand_vec(side, pt)), Dh


def path(t, ks, kind='cs'):
    """3D path through keys [(t,(x,y,z)),...]"""
    return np.stack([keys(t, [(k[0], k[1][i]) for k in ks], kind) for i in range(3)], -1)


def qang(a, b):
    return np.degrees(2 * np.arccos(min(1, abs((a * b).sum()))))


def finish(name, t, C, plant=None, loop=False, first=None, last=None, fix=True, ground_w=None):
    """solve, optional ground contact fix, package. first/last: (hips, lq) poses to copy bit-exact on the ends"""
    n = len(t)
    if fix:
        w = ground_w or {s: np.ones(n) for s in SIDES}
        hips, D, p, info = ground(C, w)
    else:
        hips, D, p, info = solve(C)
    c = to_clip(name, t, hips, D)
    for e, i in ((first, 0), (last, -1)):
        if e is not None:
            dd = {b: qang(c['lq'][b][i], e['lq'][b]) for b in c['lq']}
            wb = max(dd, key=dd.get)
            c['end%d' % (0 if i == 0 else 1)] = (round(dd[wb], 3), wb, round(np.abs(c['hips'][i] - e['hips']).max() * 1000, 2))
            c['hips'][i] = e['hips']
            for b in c['lq']:
                q = e['lq'][b]
                c['lq'][b][i] = q if (q * c['lq'][b][1 if i == 0 else -2]).sum() > 0 else -q
    if loop:
        c['gap'] = max(max(qang(c['lq'][b][0], c['lq'][b][-1]) for b in c['lq']), np.abs(c['hips'][0] - c['hips'][-1]).max() * 1000)
        close_loop(c)
    c.update(C=C, D=D, p=p, info=info, loop=loop, plant=plant or {s: np.ones(n, bool) for s in SIDES})
    return c


def end_pose(clip, i):
    return dict(hips=clip['hips'][i].copy(), lq={b: clip['lq'][b][i].copy() for b in clip['lq']})


def tgrid(dur):
    """30 fps keys plus a last key exactly at the duration"""
    k = np.arange(int(np.floor(dur * FPS + 1e-6)) + 1) / FPS
    return k if abs(k[-1] - dur) < 1e-6 else np.append(k, dur)
