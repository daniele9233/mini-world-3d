# clips_attesa.py - gesti per la schermata di attesa (17/12): Impatient (braccia al cielo), FootTap (batte il piede, ciclo),
# Think (guancia sulla mano), DrinkTea (tazza con due mani), Annoyed (scocciata), Sly (furbetta, mani dietro la schiena).
# Stesso sistema delle 16 animazioni approvate (clips_*.py): partono e tornano alla posa zero dell'Idle (tranne FootTap, ciclo).
# NON scrive public/models/gioia.glb: build_attesa.py le aggiunge solo ai candidati.
import sys
from clips_idle import *

# tazza (DrinkTea): centro della tazza rispetto al punto 'palm' della mano destra, lungo la normale del palmo
CUP_R, CUP_H = .042, .092


def kp(t, ks):
    return keys(t, ks, 'pc')


def hips_on(C, side, k=1.0):
    """altezza del bacino col peso sulla gamba `side` (k = quanto)"""
    yR, yL = hips_y(C, 'Right', 7.5), hips_y(C, 'Left', 7.5)
    kk = np.clip(k, 0, 1)
    if side == 'Left':
        return yR * (1 - kk) + yL * kk if np.ndim(kk) else yR * (1 - kk) + yL * kk
    return yL * (1 - kk) + yR * kk


def hand_on_hip(side, n, depth=0.):
    """mano sul fianco (cresta iliaca): dita in avanti e in basso, palmo verso il corpo, gomito in fuori"""
    sg = SG[side]

    def tgt(c):
        Hd = c['D']['Hips']
        con = c['p']['Hips'] + mv(Hd, np.broadcast_to(np.array([sg * .158, .125, .012 + depth]), (n, 3)))
        fg = mv(Hd, np.broadcast_to(unit(np.array([sg * .10, -.55, 1.])), (n, 3)))
        palm = mv(Hd, np.broadcast_to(unit(np.array([-sg, -.05, -.15])), (n, 3)))
        wr, Dh = reach(side, con, fg, palm, 'palm')
        pole = mv(Hd, np.broadcast_to(unit(np.array([sg * 1., -.1, -.22])), (n, 3)))
        return wr, pole, Dh
    return tgt


# ---------------------------------------------------------------- Impatient: «uffa!», braccia al cielo e giu' sulle cosce
def impatient(P0):
    t = tgrid(3.3)
    n = len(t)
    C = pose0(n)
    up = asym(t, .42, 1.02, .42) - asym(t, 1.62, 2.02, .62)        # gomiti
    upa = asym(t, .36, .96, .42) - asym(t, 1.60, 2.00, .62)        # braccio
    uph = asym(t, .48, 1.08, .42) - asym(t, 1.64, 2.06, .62)       # mani in ritardo
    inh = bump(t, .05, .45, .75, 1.1)                               # inspira prima
    sigh = bump(t, 1.55, 1.95, 2.25, 3.1)                           # sbuffa dopo
    slap = bump(t, 1.92, 2.0, 2.04, 2.2)                            # le mani battono sulle cosce
    shake = np.sin(2 * np.pi * 3.2 * (t - 1.0)) * bump(t, .95, 1.15, 1.45, 1.6)
    C['hips'][2] = C['hips'][2] - .010 * up + .004 * sigh
    C['pelvis'] = (C['pelvis'][0], C['pelvis'][1] - 2. * up + 2.5 * sigh, C['pelvis'][2])
    C['chest'] = (C['chest'][0] + 1.5 * shake, C['chest'][1] - 5. * inh - 6. * up + 7. * sigh + 2. * slap, C['chest'][2])
    C['head'] = (C['head'][0] + 4. * shake - 7. * np.sin(2 * np.pi * 2.4 * (t - 2.1)) * bump(t, 2.0, 2.2, 2.6, 2.95),
                 C['head'][1] - 7. * inh - 13. * uph + 9. * sigh, C['head'][2] + 3. * up + 2. * shake)
    for s in SIDES:
        sg = SG[s]
        C['clav'][s] = (C['clav'][s][0] + 5. * inh + 10. * upa - 4. * sigh, C['clav'][s][1] + 3. * upa)
        C['arms'][s]['abd'] = C['arms'][s]['abd'] - 2. * slap
        C['arms'][s]['elbow'] = C['arms'][s]['elbow'] + 10. * bump(t, 1.62, 1.8, 1.9, 2.05)

    def mk(side):
        sg = SG[side]

        def tgt(c):
            B = c['D']['Spine2']
            sh = c['p'][side + 'Arm']
            wig = .015 * shake
            rel = np.stack([sg * (.36 + wig), .16 + 0 * t, .13 + 0 * t], -1)
            wr = sh + mv(B, rel)
            fg = mv(B, np.broadcast_to(unit(np.array([sg * .85, .55, .25])), (n, 3)))
            palm = mv(B, np.broadcast_to(unit(np.array([sg * .15, 1., .35])), (n, 3)))
            Dh = RIG.hand_frame(side, fg, palm)
            pole = mv(B, np.broadcast_to(unit(np.array([sg * .55, -.8, -.25])), (n, 3)))
            return wr, pole, Dh
        return tgt
    C['ik'] = {s: dict(w=up, wa=upa, wh=uph, fn=mk(s), pf=.6) for s in SIDES}
    return finish('Impatient', t, C, first=P0, last=P0, fix=True)


# ---------------------------------------------------------------- FootTap: peso a sinistra, mani sui fianchi, punta destra che batte
TAP_T = 2.4


def foottap():
    t = tgrid(TAP_T)
    n = len(t)
    C = pose0(n)
    u = t / TAP_T
    # 6 colpi: la punta sale piano e scende di scatto
    ph = (u * 6) % 1
    tap = np.where(ph < .62, mj(ph / .62), 1 - mj(np.clip((ph - .62) / .2, 0, 1))) * 15.
    hit = np.where((ph > .8) & (ph < .95), np.sin(np.pi * (ph - .8) / .15), 0.)
    b = breath(u * 2)
    C['legs'] = {'Left': stance('Left', .098, .028, 12., n),
                 'Right': stance('Right', -.118, .092, -18., n, pitch=-tap)}
    C['hips'][0] = np.full(n, .030)
    C['hips'][2] = np.full(n, .006) + .0015 * hit
    C['pelvis'] = (np.full(n, -3.), np.full(n, 1.6) + .3 * hit, np.full(n, 4.2))
    C['chest'] = (np.full(n, 2.) + .4 * hit, np.full(n, -.6) - 1.1 * b, np.full(n, -2.6))
    look = 9. * np.sin(2 * np.pi * u + .4)
    C['head'] = (2. + look, -3.5 + .6 * hit + .4 * b, 3.5 + 1.5 * np.sin(2 * np.pi * u * 2))
    for s in SIDES:
        C['clav'][s] = (C['clav'][s][0] + 3. + 1.6 * b, C['clav'][s][1] - 1.)
    one = np.ones(n)
    C['ik'] = {s: dict(w=one, wa=one, wh=one, fn=hand_on_hip(s, n), pf=.6) for s in SIDES}
    C['hips'][1] = hips_on(C, 'Left', .9) - .002
    c = finish('FootTap', t, C, loop=True, fix=True, ground_w={'Left': np.ones(n), 'Right': np.zeros(n)})
    return c


# ---------------------------------------------------------------- Think: guancia appoggiata alla mano destra, sinistra sotto il gomito
CHIN = (-.006, -.032, .122)   # sotto il davanti del mento, nel riferimento della testa (x a sinistra di lei, y su, z avanti)


def think(P0):
    t = tgrid(4.6)
    n = len(t)
    C = pose0(n)
    r = asym(t, .35, 1.05, .42) - asym(t, 3.55, 4.35, .55)
    ra = asym(t, .28, .98, .42) - asym(t, 3.6, 4.4, .55)
    rh = asym(t, .45, 1.15, .42) - asym(t, 3.5, 4.3, .55)
    lf = asym(t, .55, 1.25, .45) - asym(t, 3.45, 4.2, .55)
    hm = bump(t, 1.35, 1.9, 2.15, 2.7) - bump(t, 2.5, 3.0, 3.2, 3.6)   # «mmm»: sguardo in alto a sinistra, poi a destra
    C['hips'][0] = C['hips'][0] - .014 * r
    C['pelvis'] = (C['pelvis'][0] - 3. * r, C['pelvis'][1], C['pelvis'][2] - 2.2 * r)
    C['chest'] = (C['chest'][0] - 4. * r, C['chest'][1] + 4. * r, C['chest'][2] + 2. * r)
    C['head'] = (C['head'][0] - 5. * r + 12. * hm, C['head'][1] - 7. * r - 6. * np.abs(hm), C['head'][2] - 6. * rh + 2.5 * hm)
    C['clav']['Right'] = (C['clav']['Right'][0] + 4. * ra, C['clav']['Right'][1] + 6. * ra)

    def tgt_r(c):
        # «pensa» (17/12, Daniele: «mano al mento»): polpastrelli sotto il davanti del mento, dita in su, palmo verso
        # il centro, gomito giu'. Prima la mano stava di lato alla guancia e sembrava una telefonata.
        He, hD = c['p']['Head'], c['D']['Head']
        app = 1 - (asym(t, .8, 1.22, .45) - asym(t, 3.4, 3.85, .5))       # 1 mentre arriva e se ne va: arriva dal davanti
        con = He + mv(hD, np.stack([CHIN[0] - .03 * app, CHIN[1] - .07 * app, CHIN[2] + .07 * app], -1))
        fg = mv(hD, np.broadcast_to(unit(np.array([.04, 1., -.12])), (n, 3)))
        palm = mv(hD, np.broadcast_to(unit(np.array([.95, 0., .15])), (n, 3)))
        wr, Dh = reach('Right', con, fg, palm, 'pads')
        pole = mv(c['D']['Spine2'], np.broadcast_to(unit(np.array([-.75, -.4, .5])), (n, 3)))   # gomito in fuori e avanti: l'avambraccio non entra nel seno
        return wr, pole, Dh

    def tgt_l(c):
        B = c['D']['Spine2']
        con = c['p']['Spine2'] + mv(B, np.broadcast_to(np.array([-.085, -.215, .218]), (n, 3)))
        fg = mv(B, np.broadcast_to(unit(np.array([-1., .05, .15])), (n, 3)))
        palm = mv(B, np.broadcast_to(unit(np.array([0., 1., .15])), (n, 3)))
        wr, Dh = reach('Left', con, fg, palm, 'palm')
        pole = mv(B, np.broadcast_to(unit(np.array([.75, -.55, -.2])), (n, 3)))
        return wr, pole, Dh
    C['ik'] = {'Right': dict(w=r, wa=ra, wh=rh, fn=tgt_r, pf=.65), 'Left': dict(w=lf, wa=lf, wh=lf, fn=hand_on_hip('Left', n), pf=.6)}
    yR = hips_y(C, 'Right', 7.5)
    C['hips'][1] = C['hips'][1] + np.minimum(yR - C['hips'][1], 0) * r
    return finish('Think', t, C, first=P0, last=P0, fix=True)


# ---------------------------------------------------------------- DrinkTea: tazza davanti al petto con due mani, sorso, sospiro
TEA_T = 5.2


def cup_path(t):
    """centro della tazza nel riferimento del petto (Spine2) e inclinazione verso di lei (gradi)"""
    chest = (-.010, .055, .336)
    lips = (-.006, .205, .225)
    c = path(t, [(0, chest), (1.35, chest), (1.95, lips), (2.75, lips), (3.3, chest), (TEA_T, chest)])
    tilt = kp(t, [(0, 0), (1.5, 0), (2.0, 22.), (2.35, 34.), (2.75, 30.), (3.25, 0), (TEA_T, 0)])
    return c, tilt


def drinktea(P0):
    t = tgrid(TEA_T)
    n = len(t)
    C = pose0(n)
    r = asym(t, .2, .95, .42) - asym(t, 4.1, 4.95, .55)
    ra = asym(t, .15, .9, .42) - asym(t, 4.15, 5.0, .55)
    rh = asym(t, .28, 1.0, .42) - asym(t, 4.05, 4.9, .55)
    sip = bump(t, 1.7, 2.05, 2.6, 2.9)
    ahh = bump(t, 3.0, 3.35, 3.6, 4.2)                                  # sospiro contento dopo il sorso
    C['chest'] = (C['chest'][0], C['chest'][1] + 3. * r - 3. * sip + 2.5 * ahh, C['chest'][2])
    C['head'] = (C['head'][0] + 2. * ahh, C['head'][1] + 10. * r - 6. * sip - 9. * ahh + 4. * bump(t, 1.2, 1.5, 1.7, 1.9),
                 C['head'][2] + 6. * ahh)
    for s in SIDES:
        C['clav'][s] = (C['clav'][s][0] + 3. * ra + 4. * sip - 3. * ahh, C['clav'][s][1] + 4. * ra)
    cp, tilt = cup_path(t)

    def frame(c):
        B = c['D']['Spine2']
        ctr = c['p']['Spine2'] + mv(B, cp)
        # la tazza si inclina verso di lei ruotando attorno all'asse x del petto
        up = mv(B, np.stack([0 * t, np.cos(np.radians(tilt)), -np.sin(np.radians(tilt))], -1))
        return B, ctr, up

    def tgt_r(c):
        B, ctr, up = frame(c)
        side_in = mv(B, np.broadcast_to(np.array([1., 0, 0]), (n, 3)))   # dal palmo destro verso la tazza
        con = ctr - side_in * (CUP_R + .012)
        fg = unit(np.cross(up, side_in) * -1 + .15 * side_in)            # dita in avanti, avvolgono la tazza
        wr, Dh = reach('Right', con, fg, side_in, 'palm')
        pole = mv(B, np.broadcast_to(unit(np.array([-.9, -.42, -.1])), (n, 3)))
        return wr, pole, Dh

    def tgt_l(c):
        B, ctr, up = frame(c)
        con = ctr - up * (CUP_H * .5 + .012) + mv(B, np.broadcast_to(np.array([.012, 0, 0]), (n, 3)))
        fg = mv(B, np.broadcast_to(unit(np.array([-1., 0, .55])), (n, 3)))
        wr, Dh = reach('Left', con, fg, up, 'palm')
        pole = mv(B, np.broadcast_to(unit(np.array([.9, -.45, -.1])), (n, 3)))
        return wr, pole, Dh
    C['ik'] = {'Right': dict(w=r, wa=ra, wh=rh, fn=tgt_r, pf=.65), 'Left': dict(w=r, wa=ra, wh=rh, fn=tgt_l, pf=.6)}
    c = finish('DrinkTea', t, C, first=P0, last=P0, fix=True)
    c['cup'] = dict(radius=CUP_R, height=CUP_H, palm_offset=CUP_R + .012, visible=[.12, TEA_T - .12])
    return c


# ---------------------------------------------------------------- Annoyed: peso sul fianco destro, mano sul fianco, occhi al cielo e sbuffo
def annoyed(P0):
    t = tgrid(3.8)
    n = len(t)
    C = pose0(n)
    w = asym(t, .15, .75, .45) - asym(t, 3.0, 3.7, .5)                 # peso sulla destra
    hip = asym(t, .25, .85, .45) - asym(t, 2.95, 3.65, .5)
    roll = bump(t, .7, 1.0, 1.25, 1.75)                                 # occhi al cielo: testa su e giro
    sweep = keys(t, [(0, 0), (.75, 0), (1.05, -1.), (1.45, 1.), (1.8, .4), (2.3, 0), (3.8, 0)], 'cs')
    sigh = bump(t, 1.6, 1.95, 2.2, 2.9)
    flick = bump(t, 2.05, 2.25, 2.35, 2.6)
    C['hips'][0] = C['hips'][0] - .024 * w
    C['pelvis'] = (C['pelvis'][0] + 4. * w, C['pelvis'][1], C['pelvis'][2] - 5.5 * w)
    C['chest'] = (C['chest'][0] - 3. * w, C['chest'][1] - 3. * roll + 6. * sigh, C['chest'][2] + 3.5 * w)
    C['head'] = (C['head'][0] + 15. * sweep - 6. * w, C['head'][1] - 21. * roll + 8. * sigh, C['head'][2] + 6. * w + 5. * sweep * roll)
    C['clav']['Left'] = (C['clav']['Left'][0] + 6. * roll - 5. * sigh, C['clav']['Left'][1])
    C['clav']['Right'] = (C['clav']['Right'][0] + 3. * hip + 4. * roll - 4. * sigh, C['clav']['Right'][1] + 3. * hip)
    # sinistra: gesto di sufficienza all'altezza della vita
    la = bump(t, 1.85, 2.1, 2.45, 2.95)
    C['arms']['Left']['flex'] = C['arms']['Left']['flex'] + 20. * la
    C['arms']['Left']['abd'] = C['arms']['Left']['abd'] + 10. * la + 8. * flick
    C['arms']['Left']['elbow'] = C['arms']['Left']['elbow'] + 55. * la
    C['arms']['Left']['pron'] = C['arms']['Left']['pron'] - 60. * la
    C['arms']['Left']['wflex'] = C['arms']['Left']['wflex'] - 35. * flick
    C['ik'] = {'Right': dict(w=hip, wa=hip, wh=hip, fn=hand_on_hip('Right', n), pf=.6)}
    k = .5 + .5 * w
    C['hips'][1] = hips_on(C, 'Right', k) * w + C['hips'][1] * (1 - w)
    return finish('Annoyed', t, C, first=P0, last=P0, fix=True)


# ---------------------------------------------------------------- Sly: mani dietro la schiena, testa piegata, dondola sui talloni
def sly(P0):
    t = tgrid(3.6)
    n = len(t)
    C = pose0(n)
    h = asym(t, .2, .85, .42) - asym(t, 2.85, 3.5, .55)
    ha = asym(t, .15, .8, .42) - asym(t, 2.9, 3.55, .55)
    hh = asym(t, .28, .92, .42) - asym(t, 2.8, 3.45, .55)
    tilt = asym(t, .55, 1.05, .45) - asym(t, 2.75, 3.3, .5)
    rock = keys(t, [(0, 0), (1.0, 0), (1.3, 1.), (1.6, -.6), (1.9, .9), (2.2, -.4), (2.5, 0), (3.6, 0)], 'cs') * h
    shrug = bump(t, 1.15, 1.35, 1.5, 1.8)
    C['hips'][2] = C['hips'][2] + .008 * rock + .006 * tilt
    C['pelvis'] = (C['pelvis'][0] + 3. * tilt, C['pelvis'][1] - 2. * tilt, C['pelvis'][2])
    C['chest'] = (C['chest'][0] + 6. * tilt, C['chest'][1] + 5. * tilt - 2. * shrug, C['chest'][2] - 3. * tilt)
    C['head'] = (C['head'][0] + 13. * tilt, C['head'][1] + 7. * tilt + 2. * rock, C['head'][2] - 12. * tilt)
    for s in SIDES:
        sg = SG[s]
        C['clav'][s] = (C['clav'][s][0] + 4. * ha + (9. if s == 'Left' else 4.) * shrug, C['clav'][s][1] - 6. * ha)
        x, z, yw = FEET[s]
        C['legs'][s] = stance(s, x, z, yw, n, pitch=np.maximum(rock, 0) * 9., toe=0.)
        if s == 'Right':
            C['legs'][s] = stance(s, x, z, yw, n, pitch=np.maximum(rock, 0) * 9. - np.maximum(-rock, 0) * 7.)

    for s in SIDES:
        C['arms'][s]['abd'] = C['arms'][s]['abd'] + 24. * (bump(t, .06, .3, .45, .85) + bump(t, 2.8, 3.1, 3.28, 3.56))
        C['arms'][s]['flex'] = C['arms'][s]['flex'] - 10. * (bump(t, .1, .35, .5, .85) + bump(t, 2.8, 3.1, 3.25, 3.5))
    def mk(side):
        sg = SG[side]

        def tgt(c):
            Hd = c['D']['Hips']
            con = c['p']['Hips'] + mv(Hd, np.broadcast_to(np.array([sg * .025, .05, -.192]), (n, 3)))
            fg = mv(Hd, np.broadcast_to(unit(np.array([-sg * .9, -.35, -.15])), (n, 3)))
            palm = mv(Hd, np.broadcast_to(unit(np.array([0., .1, -1.])), (n, 3)))
            wr, Dh = reach(side, con, fg, palm, 'palm')
            pole = mv(Hd, np.broadcast_to(unit(np.array([sg * .85, -.3, -.4])), (n, 3)))
            return wr, pole, Dh
        return tgt
    C['ik'] = {s: dict(w=h, wa=ha, wh=hh, fn=mk(s), pf=.6) for s in SIDES}
    return finish('Sly', t, C, first=P0, last=P0, fix=True)


ALL = ('Impatient', 'FootTap', 'Think', 'DrinkTea', 'Annoyed', 'Sly')


def build_all(P0):
    return [impatient(P0), foottap(), think(P0), drinktea(P0), annoyed(P0), sly(P0)]


if __name__ == '__main__':
    from preview_tools import *
    import collide
    P0 = end_pose(idle(), 0)
    sel = sys.argv[1:] or ALL
    fn = dict(Impatient=lambda: impatient(P0), FootTap=foottap, Think=lambda: think(P0), DrinkTea=lambda: drinktea(P0),
              Annoyed=lambda: annoyed(P0), Sly=lambda: sly(P0))
    cl = [fn[k]() for k in sel]
    for c in cl:
        k = {s: c['info'][s + 'armik'] for s in SIDES if s + 'armik' in c['info']}
        print(c['name'], 'ends', c.get('end0'), c.get('end1'), 'gap', c.get('gap'), 'knees', [c['info'][s + 'knee'].min().round(0) for s in SIDES],
              'ik', {s: (v['elbow'].max().round(0), v['err'].max().round(3)) for s, v in k.items()})
        print('  ', collide.worst(collide.check(c, verbose=False, pairs=('arm-body', 'hand-head', 'hand-hand'))))
    g = HERE + '/_test_attesa.glb'
    export(cl, g)
    sheet(g, [dict(out=OUT + 'a_%s.png' % c['name'], clip=c['name'], n=10, views=['front', 'q2', 'left'], tw=130, th=230, size=1.9, cy=.9) for c in cl])
