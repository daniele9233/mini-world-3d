from clips_sit import *; import collide, itertools
import clips_sit as S
def var(along, inward, pole_back, pole_dn):
    def th(side, a, i, lift=0.):
        def f(c):
            p = c['p']; hp, kn = p[side + 'UpLeg'], p[side + 'Leg']; ax = unit(kn - hp); pt = hp + (kn - hp) * along
            lat = unit(np.cross(Y, ax)) * SG[side]; up = unit(Y - (Y * ax).sum(-1, keepdims=True) * ax)
            con = pt + up * .072 + lat * (-.012 - inward); fg = unit(ax - lat * .30)
            wr, Dh = reach(side, con, fg, -up, 'palm'); pole = unit(lat * 1. - Z * pole_back - Y * pole_dn); return wr, pole, Dh
        return f
    C = seated(2); C['ik'] = {s: dict(w=np.ones(2), fn=th(s, along, inward), pf=.6) for s in SIDES}
    c = finish('pose', np.array([0, 1.]), C, fix=False)
    r = collide.check(c, [0], verbose=False, pairs=('arm-body',))[0][1]
    return r['armL'][0], r['armR'][0], [c['p'][s+'ForeArm'][0].round(2).tolist() for s in SIDES]
for along, inward, pb, pdn in itertools.product((.55, .7), (0., -.03, -.05), (-.2, .2), (.2, .6)):
    print(along, inward, pb, pdn, [np.round(v, 1) if np.isscalar(v) else v for v in var(along, inward, pb, pdn)])
