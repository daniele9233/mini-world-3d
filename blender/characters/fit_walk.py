import sys, json
from clips_walk import *
from plot_gait import NORM, plot
P = dict(WALK); P['hf'] = [-.022, -.022, -.004, -.002, -.001]
P['z0'] = .318; P['p_hs'] = -18.; P['ff'] = .105; P['ffk'] = .47; P['hr'] = .29; P['p_pow']=2.35; P['p_to']=60.; P['z_hs_v'] = 0.
P['sw'] = dict(y=[(.67, .222), (.74, .195), (.81, .155), (.90, .124)], z=[(.82, .10)], x=[(.80, .064)], p=[(.655, 64.5), (.72, 50.), (.78, 26.), (.84, 4.), (.90, -12.), (.955, -19.)], r=[(.66, -27.), (.72, -10.), (.80, -2.), (.93, -6.)])
names = ['hf.0', 'hf.1', 'hf.2', 'hf.3', 'hf.4', 'z0', 'p_hs', 'sw.y.0.1', 'sw.y.1.1', 'sw.y.2.1', 'sw.y.3.1', 'sw.z.0.1', 'y_hs_v']
sig = [.02, .012, .012, .006, .006, .03, 3, .02, .015, .02, .012, .04, .1]
tg = dict(knee=[(0, 7), (.05, 12), (.12, 18), (.2, 15.5), (.3, 10), (.38, 8), (.44, 9.5), (.5, 16), (.55, 25), (.6, 36), (.65, 49), (.72, 60), (.8, 52), (.88, 27), (.95, 9), (1, 7)],
          hip=[(0,29),(.12,24),(.25,8),(.4,-9),(.5,-15),(.6,-10),(.7,8),(.8,26),(.88,33),(.95,32),(1,29)], ank=NORM['ank'], w_hip=np.full(64,1.6))
P2, r = fit(P, lambda q, P, h=None: walk_ctl(q, P, h), names, sig, tg, verbose=0)
print('cost', r.cost, {n: round(float(flat_get(P2, n)), 4) for n in names})
json.dump({k: P2[k] for k in ('hf', 'z0', 'p_hs', 'p_to', 'ff', 'ffk', 'hr', 'p_pow', 'z_hs_v', 'y_hs_v', 'sw')}, open('walk_fit.json', 'w'), default=lambda o: float(o))
import gait
gait.pelvis_height = lambda c, ph, PP: (hf_eval(P2['hf'], ph), P2['hf'])
import plot_gait; plot_gait.pelvis_height = gait.pelvis_height
P2['knee'] = tg['knee']
plot_gait.plot(walk_ctl, P2, sys.argv[1])
