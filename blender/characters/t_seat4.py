from clips_sit import *; import collide, itertools
TT = collide.tris(collide.TORSO)
TH = collide.tris(collide.LEGU['Left'] | collide.LEGU['Right'])
def var(chest, along, inward, pole_back, pole_dn, hz=-.305):
    def th(side):
        def f(c):
            p = c['p']; hp, kn = p[side + 'UpLeg'], p[side + 'Leg']; ax = unit(kn - hp); pt = hp + (kn - hp) * along
            lat = unit(np.cross(Y, ax)) * SG[side]; up = unit(Y - (Y * ax).sum(-1, keepdims=True) * ax)
            con = pt + up * .072 + lat * (-.012 - inward); fg = unit(ax - lat * .30)
            wr, Dh = reach(side, con, fg, -up, 'palm'); pole = unit(lat * 1. - Z * pole_back - Y * pole_dn); return wr, pole, Dh
        return f
    S = dict(SEAT); SEAT['chest'] = chest
    C = seated(2); C['ik'] = {s: dict(w=np.ones(2), fn=th(s), pf=.6) for s in SIDES}
    SEAT.update(S)
    c = finish('pose', np.array([0, 1.]), C, fix=False)
    V = RIG.skin('L3_corpo', c['p'], c['D'], frame=0)
    o = []
    for s in SIDES:
        a = collide.IX['arm' + s]
        o.append(round(collide.depth(V[a], V, TT).min() * 1000)); o.append(round(collide.depth(V[a], V, TH).min() * 1000))
    return o, [c['p'][s + 'ForeArm'][0].round(2).tolist() for s in SIDES]
if __name__ == '__main__':
    for chest, along, inward, pb, pdn in itertools.product((4, 12, 18), (.62, .8), (0., -.03), (-.2, .3), (.4,)):
        print(chest, along, inward, pb, pdn, *var(chest, along, inward, pb, pdn))
