# -*- coding: utf-8 -*-
"""Stage for the prop test renders (Cycles, golden light). Used by test_props_view.py / test_props_boards.py."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
from mathutils import Vector
from olw import view, mats
from olw.core import *
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'renders', 'props'))

def bf_mat():
    m = bpy.data.materials.get('BF') or bpy.data.materials.new('BF'); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    o = t.nodes.new('ShaderNodeOutputMaterial'); g = t.nodes.new('ShaderNodeNewGeometry'); a = t.nodes.new('ShaderNodeBsdfDiffuse'); a.inputs[0].default_value = (.5, .5, .5, 1); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1); e.inputs[1].default_value = 2
    mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], mx.inputs[0]); t.links.new(a.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m

class Stage:
    def __init__(self, night=False, backface=False, sun_dir=(-.85, -.35, .50), energy=5.0, strength=.55, gcol=(.17, .155, .145), size=30):
        view.reset(); self.bf = backface; self.night = night
        if night: view.sky(.10, (.02, .05, .16), (.06, .08, .18), (.02, .02, .03)); view.sun((.4, -.5, .8), .06, (.5, .6, 1.0), 2)
        else: view.sky(strength); view.sun(sun_dir, energy)
        view.ground(size, gcol); self.n = 0; self.tris = 0
    def add(self, geo, m=None, name=None, lights=None, lamp_gain=1.0):
        g = Geo().merge(geo, m); self.tris += g.tris(); nm = name or f'p{self.n}'; self.n += 1; ob = to_object(g, nm, (lambda k: bf_mat()) if self.bf else mats.get)
        for l in (lights or []):
            d = bpy.data.lights.new(nm + '_l', 'POINT'); d.energy = l['power'] * lamp_gain; d.color = l['color']; d.shadow_soft_size = l['radius']; o = bpy.data.objects.new(nm + '_l', d); bpy.context.scene.collection.objects.link(o)
            p = np.asarray(l['pos'], float); p = apply(m, p[None])[0] if m is not None else p; o.location = p
        return ob
    def scale_man(self, x=0, y=0, h=1.7):
        """1.7 m grey cylinder."""
        c = (.42, .42, .42, 0); g = lathe([(0.0, 0.0), (.17, 0), (.18, .01), (.18, h - .06), (.14, h - .01), (0.0, h)], 'CERAMIC', c, 32); return self.add(g, T(x, y, 0), 'man')
    def wall(self, w=4, h=3, y=0.0, x=0.0, c=(.85, .67, .46, 0.05)):
        P = np.stack(np.meshgrid(np.linspace(x - w / 2, x + w / 2, 12), np.linspace(0, h, 9), indexing='ij'), -1); V = np.stack([P[..., 0], np.full(P.shape[:2], y), P[..., 1]], -1); return self.add(grid(V, 'PLASTER', c, P), name='wall')
    def table_top(self, x=0, y=0, w=1.0, d=.8, z=.74):
        return self.add(box(w, d, .03, 'WOOD', hexc('#7a5738', .2), .006, (x, y, z - .015)), name='tt')
    def shot(self, name, loc, look, lens=50, res=(900, 900), samples=48, exposure=0.0, dof=None):
        for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
        c = view.camera(loc, look, lens)
        if dof: c.data.dof.use_dof = True; c.data.dof.focus_distance = dof[0]; c.data.dof.aperture_fstop = dof[1]
        p = os.path.join(OUT, name if name.endswith('.jpg') else name + '.jpg'); view.shot(p, res=res, samples=samples, exposure=exposure); return p

def backwall(st, w=8, h=4, y=2.2, c=(.80, .60, .42, .05)): return st.wall(w, h, y, 0, c)
