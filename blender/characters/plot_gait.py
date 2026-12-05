# plot_gait.py - joint-angle plots for a gait clip (dense sampling, before/after ground fix)
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from gait import *

NORM = dict(  # textbook free-speed walking (deg), phase 0..1
    knee=[(0, 5), (.05, 11), (.12, 18), (.2, 16), (.3, 9), (.4, 5), (.45, 7), (.5, 13), (.55, 24), (.6, 36), (.65, 50), (.72, 61), (.8, 52), (.88, 25), (.95, 5), (1, 5)],
    hip=[(0, 30), (.12, 25), (.25, 10), (.4, -5), (.5, -10), (.6, -5), (.7, 12), (.8, 28), (.88, 33), (.95, 31), (1, 30)],
    ank=[(0, 0), (.06, -6), (.12, -3), (.25, 4), (.42, 9), (.5, 5), (.56, -8), (.62, -18), (.7, -8), (.8, 1), (.9, 0), (1, 0)])


def angles(D, p):
    o = {}
    for s in SIDES:
        th = p[s + 'Leg'] - p[s + 'UpLeg']
        sh = p[s + 'Foot'] - p[s + 'Leg']
        ft = mv(D[s + 'Foot'], Z)
        o[s] = dict(hip=np.arctan2(th[:, 2], -th[:, 1]) / d2r, ank=(-np.arctan2(sh[:, 2], -sh[:, 1]) + np.arctan2(ft[:, 1], ft[:, 2])) / d2r)
    return o


def plot(ctl, P, out, norm=True, dense=130):
    N = int(round(P['T'] * FPS))
    P = dict(P)
    P['_ctl'] = lambda q: ctl(q, P)[0]
    ph = np.arange(dense + 1) / dense
    c0, _ = ctl(ph, P)
    h, x = pelvis_height(c0, ph, P)
    C, plant = ctl(ph, P, h)
    hips, D, p, info = solve(C)
    m, _ = sole_min(p, D, 'Left')
    an = angles(D, p)['Left']
    C2, plant2 = ctl(ph, P, h)
    hips2, D2, p2, info2 = ground(C2, {s: plant2[s].astype(float) for s in SIDES})
    m2, _ = sole_min(p2, D2, 'Left')
    f, ax = plt.subplots(2, 4, figsize=(22, 9))
    ax = ax.ravel()
    to = P['to']
    ax[0].plot(ph, info['Leftknee'], 'b', label='knee raw'); ax[0].plot(ph, info2['Leftknee'], 'r', lw=1, label='knee fixed')
    ax[1].plot(ph, an['hip'], 'b', label='thigh vs vertical')
    ax[2].plot(ph, an['ank'], 'b', label='ankle (dorsi +)')
    if norm:
        for k, a in (('knee', 0), ('hip', 1), ('ank', 2)):
            t, v = np.array(NORM[k]).T
            ax[a].plot(t, v, 'k--', lw=.8)
    ax[0].plot([k[0] for k in P['knee']], [k[1] for k in P['knee']], 'go', ms=4)
    ax[3].plot(ph, m * 1000, 'b', label='sole min mm raw'); ax[3].plot(ph, m2 * 1000, 'r', label='fixed'); ax[3].set_ylim(-25, 80)
    ax[4].plot(ph, hips[:, 1], label='hips y'); ax[4].plot(ph, RIG.r['Hips'][0] + hips[:, 0] + .75, label='hips x (+.75)')
    ax[5].plot(ph, C['legs']['Left']['pitch'], label='foot pitch'); ax[5].plot(ph, C['legs']['Left']['toe'], label='toe pitch')
    a = C['legs']['Left']['ankle']
    ax[6].plot(ph, a[:, 2], label='ankle z'); ax[6].plot(ph, a[:, 1], label='ankle y'); ax[6].plot(ph, np.gradient(a[:, 2], ph * P['T']) / 5, lw=.7, label='vz/5'); ax[6].plot(ph, np.gradient(a[:, 1], ph * P['T']) / 5, lw=.7, label='vy/5')
    ax[7].plot(a[:, 2], a[:, 1], '.-', ms=3, label='ankle path'); t = p['LeftToeBase']; ax[7].plot(t[:, 2], t[:, 1], '.-', ms=3, label='toe path'); k = p['LeftLeg']; ax[7].plot(k[:, 2], k[:, 1], '-', lw=.8, label='knee'); ax[7].set_aspect('equal')
    for k, A in enumerate(ax):
        A.grid(alpha=.3); A.legend(fontsize=8)
        if k < 7:
            A.axvline(to, color='gray', lw=.6); A.axvline(.5, color='orange', lw=.6)
    plt.tight_layout(); plt.savefig(out, dpi=62); plt.close()
    print('hips y', hips[:, 1].min().round(4), hips[:, 1].max().round(4), 'reach max mm', (info['Leftreach'].max() * 1000).round(1), 'knee max', info['Leftknee'].max().round(1))


if __name__ == '__main__':
    import importlib
    mod = importlib.import_module(sys.argv[1])
    plot(getattr(mod, sys.argv[3]), getattr(mod, sys.argv[2]), sys.argv[4])
