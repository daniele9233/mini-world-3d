import sys, time
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np, math
from olw import view, mats, arch as A, town as TN
from olw.core import *
OUT = r'D:\3dGioia\storyboard\our-little-world\renders\arch\\'
view.reset(); view.sky(); view.sun((-.7, -.75, .55)); view.ground(40)
rng = np.random.default_rng(4); sk = TN.Sink(); t0 = time.time()
st = dict(plaster=hexc('#d9a074'), plaster2=hexc('#c98f68'), h2=3.35, shutter=hexc('#5f7d5f', .3), damage=.36, strings=(3.45,), plinth=.7)
els = [dict(t='door', x=1.5, w=1.25, h=2.75, arch=1), dict(t='shop', x=5.3, w=3.2, h=2.75, room='cafe', doorbay=1),
       dict(t='win', x=1.5, z=4.35, w=.98, h=1.62, box=1), dict(t='bal', x=4.1, z=3.75, w=1.1, h=2.3, bw=2.2), dict(t='win', x=6.6, z=4.35, w=.98, h=1.62, sh='half'),
       dict(t='win', x=1.5, z=7.35, w=.92, h=1.45, sh='closed'), dict(t='win', x=4.1, z=7.35, w=.92, h=1.45, sur='hood'), dict(t='win', x=6.6, z=7.35, w=.92, h=1.45, arch=1, h2=1, sh=None)]
side = [dict(t='win', x=2.2, z=4.35, w=.9, h=1.5), dict(t='small', x=5.5, z=7.6, w=.6, h=.8, sh=None), dict(t='win', x=2.2, z=1.1, w=.9, h=1.4, sh=None, grate=1)]
TN.building(sk, 'B', [(0, 0), (8.2, 0), (8.2, 8), (0, 8)], 9.6, st, {0: els, 1: side, 2: [], 3: []}, rng, roof=dict(type='gable', pitch=19, ov=.6, eave='rafter'), quoins=(), bead=(0, 1), seed=3, chimneys=[(.3, .6, {}), (.75, .35, dict(h=1.0))], downs=[(0, .12)])
st2 = dict(plaster=hexc('#e2cfa6'), shutter=hexc('#6f93a8', .3), damage=.22, rail='scroll', plinth=.85, sur='plaster')
els2 = [dict(t='door', x=3.2, w=1.5, h=3.0, arch=1, door=hexc('#35584a', .3)), dict(t='win', x=1.2, z=1.15, w=.9, h=1.5, sh=None, grate=1, sur='stone'), dict(t='win', x=5.2, z=1.15, w=.9, h=1.5, sh=None, grate=1, sur='stone')] + [dict(t='win', x=x, z=z, w=.95, h=1.5, sh=s) for x, z, s in ((1.2, 4.3, 'open'), (5.2, 4.3, 'ajar'), (1.2, 7.1, 'open'), (3.2, 7.1, 'closed'), (5.2, 7.1, 'open'))] + [dict(t='bal', x=3.2, z=3.7, w=1.05, h=2.2, bw=3.0, rail='scroll')]
TN.building(sk, 'C', [(8.2, 0), (14.6, -1.6), (16, 6.5), (8.2, 8)], 10.8, st2, {0: els2, 1: [], 2: [], 3: []}, rng, roof=dict(type='hip', pitch=18, ov=.55, eave='cornice'), quoins=(1,), bead=(), seed=8, downs=[(0, 6.2)])
print('build', round(time.time() - t0, 1), 's tris', sk.g.tris(), {k: (len(v), v.template.tris()) for k, v in sk.inst.items()}, 'lights', len(sk.lights))
ob = to_object(sk.g, 'town', mats.get)
for k, v in sk.inst.items(): to_instances(v, mats.get)
import bpy
for l in sk.lights:
    d = bpy.data.lights.new('l', 'POINT'); d.energy = l['power']; d.color = l['color']; d.shadow_soft_size = l['radius']; o = bpy.data.objects.new('l', d); bpy.context.scene.collection.objects.link(o); o.location = l['pos']
which = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['a', 'b', 'c']
S_ = 48
if 'a' in which: view.shot(OUT + 'a.jpg', (5.5, -13.5, 2.0), (7.2, 0, 5.0), 24, (1280, 900), S_)
if 'b' in which: view.shot(OUT + 'b.jpg', (4.6, -5.2, 2.2), (4.6, 0, 4.2), 24, (1280, 900), S_)
if 'c' in which: view.shot(OUT + 'c.jpg', (1.0, -3.6, 1.6), (2.2, 0, 1.6), 28, (1280, 900), S_)
if 'd' in which: view.shot(OUT + 'd.jpg', (9, -14, 15), (7, 3, 8), 28, (1280, 900), S_)
