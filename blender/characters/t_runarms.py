from clips_run import *; import collide, itertools
import clips_run as R
base = R.run_ctl
def mk(tw, abd, el):
    def ctl(ph, P=R.RUN, height=None):
        s, pl = base(ph, P, height)
        for sd in SIDES:
            q = ph - (0 if sd == 'Left' else .5)
            s['arms'][sd]['twist'] = tw + osc(q, -6., .06)
            s['arms'][sd]['abd'] = abd + (2 if sd == 'Right' else 0) + osc(q, 3.5, .05)
            s['arms'][sd]['elbow'] = el + osc(q, -11., .13) + osc(q, 5., .40, 2)
        return s, pl
    return ctl
for tw, abd, el in itertools.product((0, 10, 20), (22, 27), (80, 92)):
    c = make(get(), 'Run', mk(tw, abd, el))
    r = collide.worst(collide.check(c, range(0, 20, 2), verbose=False, pairs=('arm-body',)))
    print(tw, abd, el, {k: round(v[0]) for k, v in r.items()})
