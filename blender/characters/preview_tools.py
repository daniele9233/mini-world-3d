# preview_tools.py - write clips to a GLB (approved model + animations) and make contact sheets
import json, os, subprocess
import numpy as np
from body import *
from glb_io import *

OUT = 'D:/3dGioia/storyboard/our-little-world/renders/avatar/'
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')


def export(clips, path):
    js, bn = strip_animations(RIG.g)
    A = []
    for c in clips:
        A.append(dict(name=c['name'], times=c['times'], trans={RIG.node['Hips']: c['hips']},
                      rot={RIG.node[b]: c['lq'][b] for b in RIG.order}, extras=c.get('extras')))
    js, bn = add_animations(js, bn, A)
    write_glb(path, js, bn)


def sheet(glb, jobs):
    f = HERE + '/preview/_job.json'
    json.dump({'glb': glb, 'jobs': jobs}, open(f, 'w'))
    r = subprocess.run(['node', HERE + '/preview/sheet.mjs', f], capture_output=True, text=True)
    print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if '404' not in l))


def quick(clip, out, n=10, views=('front', 'left', 'q'), tw=150, th=250, **kw):
    g = HERE + '/_test.glb'
    export([clip], g)
    j = dict(out=OUT + out, clip=clip['name'], n=n, loop=bool(clip.get('loop')), views=list(views), tw=tw, th=th, size=1.85, cy=.88)
    j.update(kw)
    sheet(g, [j])


def stills(clip, out, times, views, tw=330, th=560, size=1.85, cy=.88, **kw):
    """one row: every (time, view) pair side by side"""
    from PIL import Image
    g = HERE + '/_test.glb'
    export([clip], g)
    jobs = []
    for i, (t, v) in enumerate((t, v) for t in times for v in views):
        j = dict(out=OUT + '_s%d.png' % i, clip=clip['name'], times=[t], views=[v], tw=tw, th=th, size=size, cy=cy)
        j.update(kw)
        jobs.append(j)
    sheet(g, jobs)
    im = [Image.open(j['out']).convert('RGB') for j in jobs]
    o = Image.new('RGB', (sum(i.width for i in im), im[0].height))
    x = 0
    for i in im:
        o.paste(i, (x, 0))
        x += i.width
    o.save(OUT + out)
    for j in jobs:
        os.remove(j['out'])
