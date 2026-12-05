from clips_run import *; from preview_tools import *; import collide
c = run()
print('gap', c['gap'])
r = collide.check(c, pairs=('arm-body', 'legs')); print(collide.worst(r))
quick(c, 't_run.png', n=10, views=('front', 'left', 'q2', 'back'), tw=150, th=240, speed=4.2)
