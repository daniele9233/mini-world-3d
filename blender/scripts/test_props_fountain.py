# -*- coding: utf-8 -*-
"""Fountain test renders. args: views (comma list) [--bf] [--night]"""
import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
from test_props_lib import *
from olw import props_fountain as pf
from olw import props_util as pu
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
views = (a[0] if a and not a[0].startswith('--') else 'full').split(','); bf = '--bf' in a; night = '--night' in a
st = Stage(night=night, backface=bf); t = time.time(); f = pf.fountain(1); print('BUILD', round(time.time() - t, 2), 's', 'tris', f['static'].tris(), [w.tris() for w in f['water']], flush=True)
st.add(f['static'], name='fountain', lights=f['lights'], lamp_gain=1.0 if night else .25)
if not bf:
    for w in f['water']: st.add(w, name='water')
    sg = Geo()
    for s in f['streams']: sg.merge(tube(s['points'], s['width'] * .5 * np.linspace(1.0, .55, len(s['points'])), 'WATER', hexc('#e8f4f2', .3), 8))
    st.add(sg, name='streams')
st.scale_man(2.9, -1.6)
V = dict(full=((1.5, -8.2, 1.75), (0, 0, 1.15), 40, (1280, 720)), front=((-5.4, -6.4, 2.1), (0, 0, 1.15), 45, (900, 900)), bowl=((-1.5, -2.6, 1.75), (0, 0, 1.45), 35, (900, 900)), close=((-1.2, -3.35, 1.45), (-.2, -1.6, .62), 32, (900, 900)), ped=((.9, -1.9, 1.35), (0, 0, 1.18), 40, (900, 900)), top=((-1.0, -1.7, 2.55), (0, 0, 2.38), 45, (900, 900)), step=((-2.3, -3.9, .75), (-1.2, -2.2, .25), 35, (900, 900)))
for v in views:
    loc, look, lens, res = V[v]; st.shot(f'fountain_{v}{"_bf" if bf else ""}{"_night" if night else ""}', loc, look, lens, res, samples=48)
