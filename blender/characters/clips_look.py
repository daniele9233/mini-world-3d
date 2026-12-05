# clips_look.py - IdleLook: looks around, then tucks a curl behind her ear
from clips_idle import *

DUR = 6.4


def look_ctl(t):
    n = len(t)
    C = pose0(n)
    # ---- weight: goes to the left leg while she looks right, comes back at the end
    w = -1 + 2 * (asym(t, 1.75, 2.9, .45) - asym(t, 4.75, 5.95, .45))
    wl = -1 + 2 * (asym(t, 1.85, 3.1, .45) - asym(t, 4.85, 6.15, .45))
    b = breath(t / 3.2)
    C['hips'][0] = .0195 * w
    C['hips'][2] = C['hips'][2] + .004 * bump(t, .5, 1.1, 1.7, 2.3)
    # head: left (hold with drift), sweep right with a dip, back to centre looking slightly down while touching the hair
    L = bump(t, .22, .86, 1.50, 2.30)
    R_ = bump(t, 1.50, 2.36, 2.95, 3.75)
    H = bump(t, 2.9, 3.7, 4.45, 5.5)                         # hair moment
    drift = 3. * np.sin(np.pi * np.clip((t - .86) / .8, 0, 1))
    C['head'][0] += 44 * L + drift * L - 40 * R_ + (9. * ramp(t, 3.0, 3.8) - 9. * ramp(t, 4.6, 5.6))
    C['head'][1] += -3.5 * L - 2. * R_ + 5.5 * np.sin(np.pi * np.clip((t - 1.5) / .86, 0, 1)) ** 2 + 4.5 * H - 1.5 * bump(t, 4.0, 4.5, 4.7, 5.3)
    C['head'][2] += -2.5 * L + 2.5 * R_ + 8.5 * H
    C['chest'][0] += 13 * bump(t, .34, 1.10, 1.62, 2.5) - 12 * bump(t, 1.62, 2.55, 3.0, 3.95) + 3. * H
    C['chest'][1] += -1.2 * b - .8 * L + 1.2 * H
    C['chest'][2] += -1.55 * (wl + 1) + 1.8 * H
    C['pelvis'][0] += 4.5 * bump(t, .42, 1.2, 1.7, 2.6) - 4.5 * bump(t, 1.7, 2.7, 3.1, 4.1)
    C['pelvis'][2] = 2.8 * w
    for s in SIDES:
        sg = SG[s]
        near = sg * (wl + 1)
        C['arms'][s]['abd'] += 2.1 * near + .9 * b
        C['arms'][s]['flex'] += -.9 * near + 2.2 * (bump(t, .5, 1.25, 1.7, 2.7) * -sg + bump(t, 1.75, 2.75, 3.1, 4.2) * sg)
        C['arms'][s]['twist'] += -5 * near
        C['arms'][s]['elbow'] += 1.2 * b + 2.5 * bump(t, .6, 1.3, 1.8, 2.8)
        C['clav'][s][0] += 1.7 * b
    # ---- right hand to the hair
    up = ramp(t, 2.62, 3.62) - ramp(t, 4.42, 5.55)
    upe = asym(t, 2.50, 3.42, .5) - asym(t, 4.52, 5.75, .5)          # upper arm leads going up, trails coming down
    hand = asym(t, 2.78, 3.70, .48) - asym(t, 4.34, 5.40, .5)
    C['clav']['Right'][0] += 9.5 * upe
    C['clav']['Right'][1] += 2.5 * upe
    C['arms']['Right']['abd'] += 3.5 * bump(t, 5.0, 5.5, 5.7, 6.3) + 9. * bump(t, 2.45, 2.75, 2.95, 3.3)   # clears the waist on the way up
    C['arms']['Right']['elbow'] += 12. * bump(t, 2.45, 2.75, 2.95, 3.3)
    C['arms']['Right']['flex'] += -3. * bump(t, 5.2, 5.75, 5.85, 6.38)
    C['arms']['Right']['elbow'] += 5. * bump(t, 5.0, 5.5, 5.6, 6.2)
    C['arms']['Right']['wflex'] += -10. * bump(t, 4.9, 5.35, 5.5, 6.15)

    def tgt(c):
        He, hD = c['p']['Head'], c['D']['Head']
        # contact in head space: temple curl -> back over the ear -> release outwards
        cl = path(t, [(2.4, (-.215, .05, .13)), (3.15, (-.195, .105, .115)), (3.70, (-.140, .150, .058)), (4.00, (-.142, .142, .026)),
                      (4.32, (-.150, .112, -.022)), (4.62, (-.190, .075, -.01)), (5.3, (-.24, -.02, .10)), (5.6, (-.24, -.03, .10))])
        fg = path(t, [(2.4, (.10, .95, .10)), (3.70, (.16, .96, -.18)), (4.00, (.14, .93, -.32)), (4.32, (.08, .86, -.50)), (5.0, (.05, .95, -.10)), (5.6, (.1, .95, .1))])
        pm = path(t, [(2.4, (.75, -.10, -.62)), (3.70, (.93, -.08, -.10)), (4.32, (.95, .05, .05)), (5.0, (.9, -.1, -.3)), (5.6, (.8, -.1, -.5))])
        con = He + mv(hD, cl)
        wr, Dh = reach('Right', con, mv(hD, fg), mv(hD, pm), 'pads')
        pole = np.broadcast_to(np.array([-.72, -.62, .22]), wr.shape)
        return wr, pole, Dh
    C['ik'] = {'Right': dict(w=up, wa=upe, wh=hand, fn=tgt, pf=.7)}
    yR, yL = hips_y(C, 'Right', 7.5), hips_y(C, 'Left', 7.5)
    k = .5 + .5 * np.clip(w, -1, 1)
    C['hips'][1] = yR * (1 - k) + yL * k - .0035 * (1 - np.clip(w, -1, 1) ** 2) - .0012 * (1 - b)
    return C


def look(P0):
    t = tgrid(DUR)
    return finish('IdleLook', t, look_ctl(t), first=P0, last=P0, fix=False)


if __name__ == '__main__':
    from preview_tools import *
    import collide
    I = idle()
    c = look(end_pose(I, 0))
    print('ends', c['end0'], c['end1'], 'knees', c['info']['Leftknee'].min().round(1), c['info']['Rightknee'].min().round(1))
    k = c['info']['Rightarmik']
    print('ik elbow', k['elbow'].min().round(0), k['elbow'].max().round(0), 'twist', k['twist'].min().round(0), k['twist'].max().round(0), 'err', k['err'].max().round(4))
    collide.check(c, range(0, 193, 12), pairs=('arm-body', 'hand-head'))
    quick(c, 't_look.png', n=12, views=('front', 'q2', 'left'), tw=125, th=215)
