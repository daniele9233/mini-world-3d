# -*- coding: utf-8 -*-
"""Blender preview helpers for the vegetation tests (needs bpy)."""
import math, sys, os
import numpy as np
import bpy
from . import view, mats
from .core import Geo, T, S, Rx, Ry, Rz, to_object, lathe, disc, box, grid, hexc, fbm
from .plants_core import flatten

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.path.join(ROOT, 'renders', 'plants')


def args():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def setup(ground=True, sun_dir=(-.85, -.35, .50), energy=5.0, sky=.55, col=(.30, .26, .23)):
    sc = view.reset(); view.sky(sky); view.sun(sun_dir, energy)
    if ground: view.ground(60, col)
    sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 8
    return sc


def show(plant, m=None, name='plant'):
    """Plant -> Blender objects (instances baked into one mesh per template)."""
    from .plants_core import Plant
    p = plant if m is None else plant.placed(m)
    if p.static.nv: to_object(p.static, name + '_static', mats.get)
    for k, i in p.inst.items():
        if len(i): to_object(flatten(i), name + '_' + k, mats.get, weighted=False)
    return p


def terracotta(r=.24, h=.42, seed=0):
    """Simple rolled-rim terracotta pot, soil top at z=0 of the returned Geo (so plants sit at the origin)."""
    pr = [(r * .66, -h), (r * .70, -h + .02), (r * .86, -.11), (r * .90, -.10), (r * .98, -.085), (r * 1.0, -.02), (r * .99, .012), (r * .95, .02), (r * .90, .012), (r * .88, -.06)]
    g = lathe(pr, 'TERRACOTTA', hexc('#b8694a'), 40); g.merge(disc(r * .9, 'SOIL', hexc('#4a3a2c'), 32, 0., rings=3)); return g


def planter(L, w=.2, h=.2, seed=0):
    """Terracotta window planter: soil surface centre at the origin."""
    g = Geo(); t = .018; c = hexc('#b8694a')
    g.merge(box(L, w, h, 'TERRACOTTA', c, .012, (0, 0, -h / 2 + .015))); g.merge(box(L + .02, t, .04, 'TERRACOTTA', c, .008, (0, -w / 2, .005))); g.merge(box(L + .02, t, .04, 'TERRACOTTA', c, .008, (0, w / 2, .005)))
    for s in (-1, 1): g.merge(box(t, w + .02, .04, 'TERRACOTTA', c, .008, (s * L / 2, 0, .005)))
    g.merge(box(L - .03, w - .03, .01, 'SOIL', hexc('#4a3a2c'), 0, (0, 0, .012))); return g


def person(h=1.7, r=.2):
    """Grey 1.7 m reference cylinder."""
    return lathe([(0.001, 0), (r, 0), (r, .02), (r, h - .03), (r * .97, h), (0.001, h)], 'CERAMIC', (.42, .42, .42, 0), 40)


def wall(w, h, openings=(), col='#d99a7c', t=.25, frame='#d8c9ac', shutter='#5f7d5f'):
    """Plaster wall on plane y=0 (front towards -Y), x in [0,w], z in [0,h], with dark recessed openings, stone frames and shutters."""
    g = Geo(); xs = sorted({0., w, *[o[0] for o in openings], *[o[1] for o in openings]}); zs = sorted({0., h, *[o[2] for o in openings], *[o[3] for o in openings]}); c = hexc(col, .18)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for z0, z1 in zip(zs[:-1], zs[1:]):
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            if any(o[0] < cx < o[1] and o[2] < cz < o[3] for o in openings): continue
            g.add([[x0, 0, z0], [x1, 0, z0], [x1, 0, z1], [x0, 0, z1]], [[0, 1, 2, 3]], 'PLASTER', c)
    for x0, x1, z0, z1 in openings:
        g.add([[x0, .16, z0], [x1, .16, z0], [x1, .16, z1], [x0, .16, z1]], [[0, 1, 2, 3]], 'WOODPAINT', hexc('#4a3626'))
        for a, b in (((x0, z0), (x0, z1)), ((x1, z1), (x1, z0)), ((x0, z1), (x1, z1)), ((x1, z0), (x0, z0))): g.add([[a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], .16, b[1]], [a[0], .16, a[1]]], [[0, 1, 2, 3]], 'PLASTER', c)
        f = .12; fc = hexc(frame); lo = z0 > .05
        g.merge(box(f, .05, z1 - z0 + f * (2 if lo else 1), 'STONE', fc, .008, (x0 - f / 2, -.015, (z0 + z1) / 2 + (0 if lo else f / 2)))); g.merge(box(f, .05, z1 - z0 + f * (2 if lo else 1), 'STONE', fc, .008, (x1 + f / 2, -.015, (z0 + z1) / 2 + (0 if lo else f / 2)))); g.merge(box(x1 - x0, .05, f, 'STONE', fc, .008, ((x0 + x1) / 2, -.015, z1 + f / 2)))
        if lo: g.merge(box(x1 - x0 + .3, .14, .07, 'STONE', fc, .01, ((x0 + x1) / 2, -.05, z0 - .035)))
    return g


def put(g, name='geo'): return to_object(g, name, mats.get)
