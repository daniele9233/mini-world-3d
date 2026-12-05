from clips_back import *; import collide
c = walkback(); print(collide.worst(collide.check(c, range(0, 30, 3), verbose=False, pairs=('arm-body', 'legs'))))
