# clips_sit.py - SitDown (1.1 s) onto a 0.45 m seat behind her, SitIdle (5 s loop), StandUp (0.9 s)
# Feet stay planted on the idle footprints the whole time (no sliding): the hips travel back onto the seat.
# Her legs are short for a 45 cm seat, so in the seated pose the heels come up and she rests on the balls of the feet.
from clips_idle import *

SEAT_H = .45
SEAT = dict(hips_z=-.305, pelvis=-11., chest=16., heel=23.)
HANDS = dict(Left=(.78, -.04), Right=(.78, -.06))


def seated(n, t=None, hy=None):
    """control dict of the seated pose (SitIdle first frame when t is None)"""
    C = pose0(n)
    z = SEAT['hips_z']
    C['hips'] = [np.full(n, .002), np.full(n, -.233) if hy is None else hy, np.full(n, z)]
    C['pelvis'] = (np.full(n, 1.5), np.full(n, SEAT['pelvis']), np.full(n, .5))
    C['chest'] = (np.full(n, .5), np.full(n, SEAT['chest']), np.full(n, -.6))
    C['head'] = (np.full(n, 3.), np.full(n, 2.5), np.full(n, 1.5))
    for s in SIDES:
        x, zz, yw = FEET[s]
        C['legs'][s] = stance(s, x, zz, yw, n, SEAT['heel'], 0.)
        C['legs'][s]['kyaw'] = -SG[s] * 9.          # knees a little closer together
    C['ik'] = {s: dict(w=np.ones(n), fn=thigh_hand(s, *HANDS[s]), pf=.6) for s in SIDES}
    for s in SIDES:
        C['arms'][s] = dict(flex=np.full(n, 30.), abd=np.full(n, 20.), twist=np.full(n, 30.), elbow=np.full(n, 60.), pron=np.full(n, 40.), wflex=np.full(n, 0.), wdev=np.full(n, 0.))
        C['clav'][s] = (np.full(n, 1.), np.full(n, 3.))
    return C


def thigh_hand(side, along, inward, lift=0.):
    """hand resting on the top of the thigh: `along` = fraction hip->knee, palm down, fingers forward and slightly inwards"""
    def f(c):
        p = c['p']
        hp, kn = p[side + 'UpLeg'], p[side + 'Leg']
        ax = unit(kn - hp)
        al = np.asarray(along, float)
        pt = hp + (kn - hp) * (al[:, None] if al.ndim else al)
        lat = unit(np.cross(Y, ax)) * SG[side]             # points outwards on that side
        up = unit(Y - (Y * ax).sum(-1, keepdims=True) * ax)
        lf = np.asarray(lift, float)
        con = pt + up * (.072 + (lf[:, None] if lf.ndim else lf)) + lat * (-.012 - inward)
        fg = unit(ax - lat * .30)
        palm = -up
        wr, Dh = reach(side, con, fg, palm, 'palm')
        pole = unit(lat * 1. + Z * .2 - Y * .4)
        return wr, pole, Dh
    return f


def measure_seat(c, f=-1):
    """lowest point of the buttocks and the thigh underside profile in the seated frame"""
    V = RIG.skin('L3_corpo', c['p'], c['D'], frame=f % len(c['times']))
    m = (np.isin(DOM, ['Hips', 'LeftUpLeg', 'RightUpLeg', 'Spine']))
    q = V[m]
    but = q[(q[:, 2] < -.12)]
    prof = []
    for z0 in np.arange(-.30, .12, .03):
        k = q[np.abs(q[:, 2] - z0) < .015]
        if len(k):
            prof.append((round(z0, 2), round(float(k[:, 1].min()), 3)))
    return float(but[:, 1].min()), prof


