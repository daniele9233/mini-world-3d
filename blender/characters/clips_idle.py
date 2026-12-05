# clips_idle.py - Idle (7 s loop) and the shared "pose zero" every one-shot starts from / returns to
from body import *

TI = 7.0                                   # idle length (s)
FEET = dict(Left=(.100, .030, 14.), Right=(-.086, -.010, -8.))     # x, z, yaw of the planted feet


def breath(ph):
    """0 = end of the exhale, 1 = full inhale; inhale 42% of the cycle, velocity 0 at phase 0"""
    ph = np.asarray(ph, float) % 1
    return np.where(ph < .42, mj(ph / .42) * .55 + .45 * .5 * (1 - np.cos(np.pi * ph / .42)),
                    1 - (mj((ph - .42) / .58) * .4 + .6 * .5 * (1 - np.cos(np.pi * (ph - .42) / .58))))


def feet(n):
    return {s: stance(s, FEET[s][0], FEET[s][1], FEET[s][2], n) for s in SIDES}


def idle_ctl(t, T_=TI):
    t = np.asarray(t, float)
    n = len(t)
    u = t / T_
    # weight: -1 = on her right leg, +1 = on her left leg
    w = -1 + 2 * (asym(t, 2.45, 3.75, .46) - asym(t, 5.35, 6.75, .46))
    w = w + .06 * np.sin(2 * np.pi * u * 2)
    wl = -1 + 2 * (asym(t, 2.55, 3.95, .46) - asym(t, 5.45, 6.92, .46))         # chest follows a little later
    ww = -1 + 2 * (asym(t, 2.62, 4.15, .42) - asym(t, 5.52, 7.0, .42))          # arms drag
    b = breath(t / 3.5)
    # head: glance left (her left), later a smaller glance right; constant life
    look = 13. * bump(t, .75, 1.45, 2.35, 3.15) - 10.5 * bump(t, 3.95, 4.55, 5.25, 6.1)
    tilt = 2.2 * bump(t, .95, 1.75, 2.5, 3.4) - 2.6 * bump(t, 4.1, 4.8, 5.3, 6.3)
    nod = -1.5 * bump(t, .8, 1.5, 2.2, 3.0) + 1.6 * bump(t, 3.9, 4.4, 4.9, 5.7)
    lf = lambda a, k, p: a * np.sin(2 * np.pi * (k * u - p)) + a * np.sin(2 * np.pi * p)       # periodic, 0 at t = 0
    C = dict(n=n,
             hips=[.0195 * w, np.zeros(n), -.003 + .004 * w * -1 + lf(.0015, 2, .2)],
             pelvis=(-1.6 * -w * -1 + lf(.35, 3, .1), 1.6 + .4 * np.cos(2 * np.pi * u) - .4, 2.8 * w),
             chest=(.6 + .9 * wl + .14 * look * .6 + lf(.3, 2, .3), -.2 - 1.15 * b, -1.55 * wl + .1 * tilt),
             head=(1.4 + look + lf(.5, 3, .25), .6 + nod + .35 * b + lf(.4, 2, .4), .7 - .55 * wl * -1 + .55 + tilt + lf(.35, 3, .6)),
             spine_w=(.28, .64, 1.), neck_w=.5, arm_b=.55, arms={}, clav={}, legs=feet(n))
    for s in SIDES:
        sg = SG[s]
        near = sg * ww                      # +1 when the hips are shifted towards this arm
        C['arms'][s] = dict(flex=2.5 - .9 * near + lf(.5, 2, .15 if sg > 0 else .5), abd=21.9 + 2.1 * near + .9 * b + lf(.25, 3, .3), twist=36. - 5. * near,
                            elbow=20.5 + 1.2 * near + 1.2 * b + lf(.6, 2, .7), pron=10. + lf(1., 2, .35), wflex=6. + lf(1.2, 2, .62), wdev=lf(.8, 1, .2))
        C['clav'][s] = (-1.4 + 1.7 * b + .5 * near, 1.0 - .5 * b)
    yR, yL = hips_y(C, 'Right', 7.5), hips_y(C, 'Left', 7.5)
    k = .5 + .5 * np.clip(w, -1, 1)
    y = yR * (1 - k) + yL * k - .0035 * (1 - np.clip(w, -1, 1) ** 2) - .0012 * (1 - b)
    C['hips'][1] = y
    return C


def idle(name='Idle', T_=TI):
    N = int(round(T_ * FPS))
    t = np.arange(N + 1) / FPS
    C = idle_ctl(t)
    hips, D, p, info = solve(C)
    c = to_clip(name, t, hips, D)
    c['gap'] = max(max(np.abs(np.abs((c['lq'][b][0] * c['lq'][b][-1]).sum()) - 1) for b in c['lq']), np.abs(hips[0] - hips[-1]).max())
    close_loop(c)
    c.update(C=C, D=D, p=p, info=info, loop=True, plant={s: np.ones(N + 1, bool) for s in SIDES})
    return c


def pose0(n):
    """control dict of Idle's first pose repeated n times"""
    C = idle_ctl(np.zeros(1))

    def rep(v):
        if isinstance(v, dict):
            return {k: rep(q) for k, q in v.items()}
        if isinstance(v, (list, tuple)):
            return [rep(q) for q in v]
        v = np.asarray(v, float)
        if v.ndim >= 1 and v.shape[0] == 1:
            return np.repeat(v, n, 0)
        return np.full(n, float(v))
    out = {k: rep(v) for k, v in C.items() if k not in ('n', 'spine_w', 'neck_w', 'arm_b')}
    for k in ('spine_w', 'neck_w', 'arm_b'):
        out[k] = C[k]
    out['n'] = n
    return out


if __name__ == '__main__':
    from preview_tools import *
    import collide
    c = idle()
    print('gap', c['gap'], 'knees L', c['info']['Leftknee'].min().round(1), c['info']['Leftknee'].max().round(1), 'R', c['info']['Rightknee'].min().round(1), c['info']['Rightknee'].max().round(1))
    print('hips y', c['hips'][:, 1].min().round(4), c['hips'][:, 1].max().round(4), 'reach', max(c['info'][s + 'reach'].max() for s in SIDES))
    r = collide.check(c, range(0, 210, 15), pairs=('arm-body', 'legs'))
    quick(c, 't_idle.png', n=12, views=('front', 'left', 'q'), tw=125, th=215)
