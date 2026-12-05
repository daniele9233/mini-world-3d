# clips_turn.py - TurnLeft / TurnRight: 90 degree stepping turn in place, 0.6 s.
# Authored in WORLD space with real foot plants, then the root yaw (engine side: yaw(t) = 90 deg * smoothstep(t / 0.6))
# is removed, so the clip contains only the body mechanics. If the engine rotates the root with that exact curve the feet do not slide.
from clips_idle import *

DUR = .6


def root_yaw(t, sign):
    s = np.clip(np.asarray(t, float) / DUR, 0, 1)
    return sign * 90. * s * s * (3 - 2 * s)


def rot2(xz, a):
    a = np.asarray(a, float) * d2r
    x, z = xz[..., 0], xz[..., 1]
    return np.stack([x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a)], -1)


BALL = .1326          # ankle -> ball distance (flat foot)


def turn(sign, P0):
    t = tgrid(DUR)
    n = len(t)
    Yr = root_yaw(t, sign)
    C = pose0(n)
    first, second = ('Left', 'Right') if sign > 0 else ('Right', 'Left')
    if sign > 0:
        (a1, b1), (a2, b2) = (.035, .27), (.27, .52)
    else:
        (a1, b1), (a2, b2) = (.085, .305), (.30, .535)
    W = {}
    plant = {}
    for s in SIDES:
        x, z, yw = FEET[s]
        p0 = np.array([x, z])
        p1 = rot2(p0, sign * 90.)
        W[s] = dict(p0=p0, p1=p1, y0=yw, y1=yw + sign * 90.)
    # ---- first foot: lifts, lands at its final place
    s = first
    u = np.clip((t - a1) / (b1 - a1), 0, 1)
    m = mj(u)
    xz = W[s]['p0'] * (1 - m[:, None]) + W[s]['p1'] * m[:, None]
    # small outward arc so the feet never brush
    out = np.array([-np.sin(W[s]['y0'] * d2r), 0])
    xz = xz + np.outer(np.sin(np.pi * u) * .035 * SG[s] * sign, [1, 0]) * 0
    yw = W[s]['y0'] * (1 - m) + W[s]['y1'] * m
    lift = .058 * np.sin(np.pi * u) ** 1.3
    pit = keys(u, [(0, 0), (.14, 17.), (.5, 4.), (.84, -4.), (1, 0)], 'pc') * (u > 0) * (u < 1)
    F = stance(s, xz[:, 0], xz[:, 1], yw, n, pit, 0., lift)
    W[s]['F'] = F
    plant[s] = (t <= a1 + .02) | (t >= b1 - .005)
    # ---- second foot: pivots on the ball while the first one steps, then steps itself
    s = second
    x0, z0 = W[s]['p0']
    y0 = W[s]['y0']
    ball = np.array([x0 + BALL * np.sin(y0 * d2r), z0 + BALL * np.cos(y0 * d2r)])
    piv = 24. * sign * ramp(t, a1 + .03, b1)
    ypv = y0 + piv
    flat_p = np.stack([ball[0] - BALL * np.sin(ypv * d2r), ball[1] - BALL * np.cos(ypv * d2r)], -1)
    hp = 13. * ramp(t, a1 + .01, a1 + .14)
    u = np.clip((t - a2) / (b2 - a2), 0, 1)
    m = mj(u)
    xz = flat_p * (1 - m[:, None]) + W[s]['p1'] * m[:, None]
    yw = ypv * (1 - m) + W[s]['y1'] * m
    lift = .055 * np.sin(np.pi * u) ** 1.3
    pit = np.where(t < a2, hp, keys(u, [(0, 13.), (.14, 20.), (.5, 4.), (.84, -4.), (1, 0)], 'pc'))
    pit = np.where(u >= 1, 0, pit)
    F = stance(s, xz[:, 0], xz[:, 1], yw, n, pit, 0., lift)
    W[s]['F'] = F
    plant[s] = (t <= a2 + .02) | (t >= b2 - .005)
    # ---- world -> root-local
    Rl = Ry(-Yr)
    for s in SIDES:
        F = W[s]['F']
        C['legs'][s] = dict(ankle=mv(Rl, F['ankle']), D=Rl @ F['D'], Dt=Rl @ F['Dt'], yaw=F['yaw'] - Yr, pitch=F['pitch'], toe=F['toe'])
    # ---- torso: head leads, chest, pelvis follow (world yaw), anticipation the other way first
    ant = -sign * 4. * bump(t, 0, .06, .07, .16)
    Hy = sign * 90. * mj(np.clip((t - .015) / .33, 0, 1)) + sign * 5. * bump(t, .28, .36, .38, .56) + ant
    Cy = sign * 90. * mj(np.clip((t - .02) / .42, 0, 1)) + ant * .6
    Py = sign * 90. * mj(np.clip((t - .03) / .50, 0, 1)) + ant * .3
    C['head'] = (C['head'][0] + Hy - Yr, C['head'][1] - 3. * bump(t, .05, .2, .3, .5), C['head'][2] - sign * 3. * bump(t, .05, .2, .3, .55))
    C['chest'] = (C['chest'][0] + Cy - Yr, C['chest'][1] + 2.5 * bump(t, .05, .2, .35, .55), C['chest'][2] - sign * 1.5 * bump(t, .1, .25, .35, .55))
    C['pelvis'] = (C['pelvis'][0] + Py - Yr, C['pelvis'][1] + 2. * bump(t, .05, .2, .35, .55), C['pelvis'][2])
    # ---- hips: over the support foot while the other one steps, end at the rotated idle position
    h0 = np.array([C['hips'][0][0], C['hips'][2][0]])
    h1 = rot2(h0, sign * 90.)
    sup1 = W[second]['p0'] * .62 + h0 * .38
    sup2 = W[first]['p1'] * .62 + h1 * .38
    hx = keys(t, [(0, h0[0]), (a1 + .05, sup1[0]), (b1 - .02, (sup1[0] + sup2[0]) / 2), (a2 + .06, sup2[0]), (b2 + .03, h1[0]), (DUR, h1[0])], 'pc')
    hz = keys(t, [(0, h0[1]), (a1 + .05, sup1[1]), (b1 - .02, (sup1[1] + sup2[1]) / 2), (a2 + .06, sup2[1]), (b2 + .03, h1[1]), (DUR, h1[1])], 'pc')
    hl = rot2(np.stack([hx, hz], -1), -Yr)
    C['hips'][0], C['hips'][2] = hl[:, 0], hl[:, 1]
    # ---- arms: drag behind the turn, the outside arm swings across, the inside one opens
    lag = bump(t, .05, .22, .30, .55)
    out_, ins = ('Right', 'Left') if sign > 0 else ('Left', 'Right')
    C['arms'][out_]['flex'] += 13. * lag
    C['arms'][out_]['elbow'] += 8. * lag
    C['arms'][out_]['twist'] += 6. * lag
    C['arms'][ins]['flex'] -= 9. * lag
    C['arms'][ins]['abd'] += 6. * lag
    for s in SIDES:
        C['arms'][s]['wflex'] += 6. * bump(t, .2, .33, .4, .6)
        C['arms'][s]['abd'] += 4. * bump(t, .03, .18, .38, .58)
    # ---- height: dips while stepping, solved from the support knee
    sup = np.where((t > a1) & (t < b1), 1, 0)
    yA = hips_y(C, second, 7.5 + 10. * bump(t, a1, a1 + .1, b1 - .08, b1 + .04))
    yB = hips_y(C, first, 7.5 + 10. * bump(t, a2 - .04, a2 + .08, b2 - .06, b2 + .06))
    y0 = C['hips'][1].copy()
    k = ramp(t, b1 - .08, b1 + .02)
    yy = yA * (1 - k) + yB * k
    e = ramp(t, b2, DUR)
    st = ramp(t, 0, a1 + .07)
    C['hips'][1] = y0 + (np.minimum(yy, y0 + .01) - y0) * st * (1 - e)
    for s in SIDES:
        y = hips_y(C, s, 6.)
        C['hips'][1] = np.where(plant[s] & (st * (1 - e) > 0), np.minimum(C['hips'][1], y), C['hips'][1])
    name = 'TurnLeft' if sign > 0 else 'TurnRight'
    c = finish(name, t, C, plant=plant, first=P0, last=P0, fix=True, ground_w={s: plant[s].astype(float) for s in SIDES})
    c['root_yaw'] = Yr
    return c


if __name__ == '__main__':
    from preview_tools import *
    import collide
    I = idle()
    P0 = end_pose(I, 0)
    g = HERE + '/_test.glb'
    cl = [turn(1, P0), turn(-1, P0)]
    for c in cl:
        print(c['name'], 'ends', c['end0'], c['end1'], 'knees', [(c['info'][s + 'knee'].min().round(1), c['info'][s + 'knee'].max().round(1), c['info'][s + 'reach'].max().round(3)) for s in SIDES])
        print('  ', collide.worst(collide.check(c, verbose=False, pairs=('arm-body', 'legs'))))
    export(cl, g)
    jobs = []
    for c in cl:
        tt = list(c['times'][::2])
        yaw = list(root_yaw(np.array(tt), 1 if c['name'] == 'TurnLeft' else -1))
        jobs.append(dict(out=OUT + 't_%s.png' % c['name'], clip=c['name'], times=tt, yaw=yaw, views=['front', 'top', 'q'], tw=120, th=200, size=1.9, cy=.9))
    sheet(g, jobs)
