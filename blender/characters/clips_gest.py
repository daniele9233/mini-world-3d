# clips_gest.py - Wave (2.2 s, right arm), Interact (1.6 s, right hand reaches forward at chest height), Happy (2 s, bounce + hands together)
from clips_idle import *


def kp(t, ks):
    return keys(t, ks, 'pc')


def wave(P0):
    t = tgrid(2.2)
    n = len(t)
    C = pose0(n)
    up = asym(t, .06, .46, .45) - asym(t, 1.66, 2.10, .5)          # IK weight (elbow): the forearm folds up early, unfolds last
    upa = asym(t, .11, .56, .45) - asym(t, 1.56, 2.04, .5)         # upper arm
    uph = asym(t, .16, .60, .45) - asym(t, 1.54, 2.02, .5)         # hand follows (overlap)
    env = ramp(t, .42, .62) * (1 - ramp(t, 1.38, 1.62))
    f = 2.35
    ph = 2 * np.pi * f * (t - .55)
    osc_h = np.sin(ph) * env
    osc_w = np.sin(ph - .9) * env                                  # wrist lags the forearm
    # body: weight a bit to the left, lean away, head tilts towards the hand
    C['hips'][0] = C['hips'][0] + .016 * up
    C['pelvis'] = (C['pelvis'][0] + 2. * up, C['pelvis'][1], C['pelvis'][2] + 2.4 * up)
    C['chest'] = (C['chest'][0] + 4. * up, C['chest'][1] - 2.0 * up + .7 * np.sin(2 * ph) * env, C['chest'][2] - 3.2 * up)
    C['head'] = (C['head'][0] - 6. * uph + 1.5 * osc_w, C['head'][1] - 2.5 * up + 2. * bump(t, .05, .18, .25, .45), C['head'][2] + 7. * uph + .8 * osc_w)
    C['clav']['Right'] = (C['clav']['Right'][0] + 12. * upa, C['clav']['Right'][1] + 4. * upa)
    C['clav']['Left'] = (C['clav']['Left'][0] + 1.5 * up, C['clav']['Left'][1])
    C['arms']['Left']['abd'] = C['arms']['Left']['abd'] + 2.5 * up
    C['arms']['Left']['elbow'] = C['arms']['Left']['elbow'] + 4. * up
    # anticipation: the right shoulder dips before the raise
    C['clav']['Right'] = (C['clav']['Right'][0] - 3. * bump(t, 0, .06, .08, .2), C['clav']['Right'][1])

    def tgt(c):
        sh = c['p']['RightArm']
        B = c['D']['Spine2']
        # wrist relative to the shoulder, in the chest frame (x her left, y up, z forward)
        rel = np.stack([-.205 - .060 * osc_h, .215 - .022 * np.abs(osc_h) ** 1.5, .085 + .02 * osc_h], -1)
        wr = sh + mv(B, rel)
        fg = mv(B, unit(np.stack([-.10 - .35 * osc_w, np.ones(n), .05 + 0 * osc_w], -1)))
        palm = mv(B, unit(np.stack([-.25 + .15 * osc_w, -.1 + 0 * osc_w, 1. + 0 * osc_w], -1)))
        Dh = RIG.hand_frame('Right', fg, palm)
        pole = mv(B, np.broadcast_to(unit(np.array([-.75, -.62, -.1])), wr.shape))
        return wr, pole, Dh
    C['ik'] = {'Right': dict(w=up, wa=upa, wh=uph, fn=tgt, pf=.7)}
    return finish('Wave', t, C, first=P0, last=P0, fix=True)


def interact(P0):
    t = tgrid(1.6)
    n = len(t)
    C = pose0(n)
    r = asym(t, .12, .62, .44) - asym(t, .98, 1.48, .5)
    ra = asym(t, .08, .56, .44) - asym(t, 1.0, 1.52, .5)
    rh = asym(t, .16, .66, .44) - asym(t, .96, 1.44, .5)
    look = asym(t, .02, .34, .45) - asym(t, 1.02, 1.5, .5)
    press = bump(t, .66, .74, .78, .88)
    C['hips'][2] = C['hips'][2] + .018 * r - .006 * bump(t, 0, .06, .08, .16)
    C['hips'][0] = C['hips'][0] + .006 * r
    C['pelvis'] = (C['pelvis'][0] + 3. * r, C['pelvis'][1] + 2. * r, C['pelvis'][2])
    C['chest'] = (C['chest'][0] + 10. * r, C['chest'][1] + 8. * r - 1.5 * bump(t, 0, .06, .08, .18) + 1. * press, C['chest'][2] + 1. * r)
    C['head'] = (C['head'][0] - 6. * look, C['head'][1] + 15. * look, C['head'][2] - 2. * look)
    C['arms']['Left']['flex'] = C['arms']['Left']['flex'] - 7. * r
    C['arms']['Left']['abd'] = C['arms']['Left']['abd'] + 5. * r
    C['arms']['Left']['elbow'] = C['arms']['Left']['elbow'] + 6. * r
    C['clav']['Right'] = (C['clav']['Right'][0] + 3. * ra, C['clav']['Right'][1] + 9. * ra)

    def tgt(c):
        con = np.stack([np.full(n, -.075), np.full(n, 1.07), .425 + .016 * press], -1)
        fg = np.broadcast_to(unit(np.array([.18, -.08, 1.])), (n, 3))
        palm = np.broadcast_to(unit(np.array([.25, -.9, .35])), (n, 3))
        wr, Dh = reach('Right', con, fg, palm, 'pads')
        pole = np.broadcast_to(unit(np.array([-.8, -.6, -.1])), (n, 3))
        return wr, pole, Dh
    C['ik'] = {'Right': dict(w=r, wa=ra, wh=rh, fn=tgt, pf=.65)}
    yR = hips_y(C, 'Right', 7.5)
    C['hips'][1] = C['hips'][1] + np.minimum(yR - C['hips'][1], 0) * r
    return finish('Interact', t, C, first=P0, last=P0, fix=True)


def happy(P0):
    t = tgrid(2.0)
    n = len(t)
    C = pose0(n)
    h = asym(t, .12, .45, .45) - asym(t, 1.45, 1.88, .5)
    ha = asym(t, .08, .40, .45) - asym(t, 1.50, 1.92, .5)
    hh = asym(t, .16, .48, .45) - asym(t, 1.42, 1.85, .5)
    # two little bounces: down (knees) - up (heels rise, toes stay) ...
    bz = kp(t, [(0, 0), (.12, -.012), (.30, .006), (.47, -.022), (.63, .024), (.80, -.020), (.96, .022), (1.13, -.014), (1.30, .006), (1.45, 0), (2.0, 0)])
    heel = kp(t, [(0, 0), (.50, 0), (.63, 20.), (.74, 2.), (.80, 0), (.86, 3.), (.96, 19.), (1.08, 2.), (1.13, 0), (2.0, 0)])
    C['hips'][1] = C['hips'][1] + bz
    C['hips'][0] = C['hips'][0] + .012 * h
    C['pelvis'] = (C['pelvis'][0], C['pelvis'][1] + 40 * np.minimum(bz, 0), C['pelvis'][2] + 1.2 * h)
    tilt = kp(t, [(0, 0), (.45, 0), (.63, 5.), (.80, 0), (.96, -5.), (1.13, 0), (1.3, 2.), (1.5, 0), (2.0, 0)])
    C['chest'] = (C['chest'][0], C['chest'][1] - 3. * h + 30 * np.minimum(bz, 0), C['chest'][2] - .3 * tilt)
    C['head'] = (C['head'][0] + .4 * tilt, C['head'][1] - 5. * hh + 20 * np.minimum(bz, 0), C['head'][2] + tilt)
    for s in SIDES:
        C['clav'][s] = (C['clav'][s][0] + 7. * ha + 60 * np.maximum(bz, 0), C['clav'][s][1] + 4. * ha)
        x, z, yw = FEET[s]
        C['legs'][s] = stance(s, x, z, yw, n, heel, 0.)

    def mk(side):
        sg = SG[side]

        def tgt(c):
            B = c['D']['Spine2']
            ctr = c['p']['Spine2'] + mv(B, np.array([0, .02, .29]))
            con = ctr + mv(B, np.array([sg * .007, 0, 0])) + np.outer(np.maximum(bz, 0) * .4, Y)
            fg = mv(B, np.broadcast_to(unit(np.array([0, .62, .78])), (n, 3)))
            palm = mv(B, np.broadcast_to(np.array([-sg, 0, 0.]), (n, 3)))
            wr, Dh = reach(side, con, fg, palm, 'palm')
            pole = mv(B, np.broadcast_to(unit(np.array([sg * 1.6, -.1, -.15])), (n, 3)))
            return wr, pole, Dh
        return tgt
    C['ik'] = {s: dict(w=h, wa=ha, wh=hh, fn=mk(s), pf=.65) for s in SIDES}
    return finish('Happy', t, C, first=P0, last=P0, fix=True)


if __name__ == '__main__':
    from preview_tools import *
    import collide
    P0 = end_pose(idle(), 0)
    cl = [wave(P0), interact(P0), happy(P0)]
    for c in cl:
        k = {s: c['info'][s + 'armik'] for s in SIDES if s + 'armik' in c['info']}
        print(c['name'], 'ends', c.get('end0'), c.get('end1'), 'knees', [(c['info'][s + 'knee'].min().round(0), c['info'][s + 'reach'].max().round(3)) for s in SIDES],
              'ik', {s: (v['elbow'].max().round(0), v['twist'].min().round(0), v['twist'].max().round(0), v['err'].max().round(3)) for s, v in k.items()})
        print('  ', collide.worst(collide.check(c, verbose=False, pairs=('arm-body', 'hand-head', 'hand-hand'))))
    g = HERE + '/_test.glb'
    export(cl, g)
    sheet(g, [dict(out=OUT + 't_%s.png' % c['name'], clip=c['name'], n=10, views=['front', 'q2', 'left'], tw=130, th=230, size=1.9, cy=.9) for c in cl])
