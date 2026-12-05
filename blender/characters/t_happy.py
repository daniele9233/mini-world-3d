import clips_gest as G, itertools, collide
from clips_gest import *
P0 = end_pose(idle(), 0)
src = open('clips_gest.py', encoding='utf8').read()
res = []
for cy, cz, px, py in itertools.product((-.06, -.02, .02), (.24, .29), (1., 1.6), (-.45, -.1)):
    code = src.replace("np.array([0, -.105, .300])", "np.array([0, %g, %g])" % (cy, cz)).replace("unit(np.array([sg * 1., -.45, -.15]))", "unit(np.array([sg * %g, %g, -.15]))" % (px, py))
    ns = {}
    exec(compile(code.split("if __name__")[0], 'g', 'exec'), ns)
    c = ns['happy'](P0)
    r = collide.worst(collide.check(c, [30], verbose=False, pairs=('arm-body', 'hand-hand')))
    res.append((min(r['armL'][0], r['armR'][0]), r['hands'][0], cy, cz, px, py, c['info']['Leftarmik']['elbow'][30].round(0)))
for q in sorted(res, reverse=True)[:8]: print(q)
