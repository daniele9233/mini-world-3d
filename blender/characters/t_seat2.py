from clips_sit import *; from preview_tools import *; import collide
c = finish('pose', np.array([0, 1.]), seated(2), fix=False)
for s in SIDES: print(s, 'shoulder', c['p'][s+'Arm'][0].round(3), 'elbow', c['p'][s+'ForeArm'][0].round(3), 'wrist', c['p'][s+'Hand'][0].round(3))
rows = collide.check(c, [0])
# which arm vertices are inside?
V = RIG.skin('L3_corpo', c['p'], c['D'], frame=0)
for s in SIDES:
    a = collide.IX['arm' + s]; d = collide.depth(V[a], V, collide.TRI['body'])
    k = np.argsort(d)[:8]; print(s, [(DOM[a[i]], np.round(V[a[i]], 2).tolist(), round(d[i]*1000)) for i in k])
stills(c, 't_seat_b.png', [0], ['top', 'back', [60, 10]], tw=300, th=420, seat=dict(h=SEAT_H, front=-.15), size=1.6, cy=.75)
