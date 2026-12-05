import sys, pickle
from measure import *
B = GLB(NEW); model = Model(B)
info = {c['name']: c for c in pickle.load(open(CACHE, 'rb'))}
name = sys.argv[1]; side = sys.argv[2]; v = float(sys.argv[3])
an = next(a for a in B.js['animations'] if a['name'] == name); c = Clip(B, an)
t = np.linspace(0, c.dur, int(round(c.dur * 120)) + 1); G = model.globals(c, t)
dom = np.array([model.N[model.joints[k]]['name'] for k in model.J[np.arange(len(model.J)), model.W.argmax(1)]])
idx = np.flatnonzero(np.isin(dom, [side + 'Foot', side + 'ToeBase']) & (model.P[:, 1] < .022))
V = model.skin(G, idx)
gdir = np.array([0, 0, -1.]) if name != 'WalkBack' else np.array([0, 0, 1.])
vel = np.gradient(V, t, axis=0) - (v * gdir)
low = np.argsort(V[..., 1], axis=1)[:, :3]
hs = np.take_along_axis(vel[..., [0, 2]], low[..., None], 1).mean(1)
h = V[..., 1].min(1)
pk = np.interp(t, np.asarray(info[name]['times']), np.asarray(info[name]['plant'][side], float)) > .999
zl = np.take_along_axis(V[..., 2], low, 1).mean(1)
for i in range(0, len(t), 3):
    if pk[i]: print('%.3f h %5.1f mm  vx %6.3f vz %6.3f  lowz %.3f' % (t[i], h[i] * 1000, hs[i, 0], hs[i, 1], zl[i]))
