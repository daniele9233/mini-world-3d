# -*- coding: utf-8 -*-
"""Contact sheet of every template. Args: [names...] (default all)."""
import sys, math
sys.path.insert(0, r'D:\3dGioia\storyboard\our-little-world\blender\scripts')
import numpy as np
from olw import view, plants_preview as pv
from olw.core import *
from olw.plants_core import Plant, frame1, frames
from olw.plants_templates import TEMPLATES, REG

COL = {'leaf_lemon': '#6f8740', 'leaf_lemon_b': '#7f9448', 'leaf_olive': '#8d9879', 'leaf_olive_b': '#8d9879', 'spray_cypress': '#5f7048', 'spray_cypress_b': '#5f7048', 'needle_pine': '#7a8c4c', 'leaf_oleander': '#748c4e', 'flower_oleander': '#e79ab2', 'leaf_box': '#6f8448', 'leaf_hydrangea': '#6f8f46',
       'head_hydrangea': '#8fa8e0', 'leaf_lavender': '#9aa68a', 'twig_rosemary': '#7f8f68', 'frond_fern': '#7f9a4c', 'leaf_agave': '#9aab84', 'leaf_geranium': '#83a04c', 'petal_geranium': '#d0303c', 'petal_geranium_s': '#d0303c', 'leaf_petunia': '#83a050', 'flower_petunia': '#8f4fb0', 'leaf_basil': '#8aab48', 'leaf_parsley': '#7c9c48',
       'leaf_wisteria': '#8fa352', 'leaf_wisteria_b': '#8fa352', 'leaf_ivy': '#667f4c', 'leaf_ivy_b': '#667f4c', 'leaf_bougainvillea': '#6f8f46', 'bract_bougainvillea': '#d04a98', 'leaf_jasmine': '#5f7c46', 'leaf_vine': '#86a04a', 'leaf_vine_b': '#86a04a', 'tendril': '#9aa84c', 'leaf_rose': '#6f8a4c', 'flower_rose': '#e79aa0', 'bud_rose': '#e07f8c',
       'stem_green': '#7f9a50', 'leaf_dry': '#a8793c', 'grass_a': '#8a9a4c', 'grass_b': '#8a9a4c', 'grass_c': '#8a9a4c', 'weed_dandelion': '#83994c', 'weed_plantain': '#83994c', 'weed_fern': '#83a04c', 'moss_patch': '#76863c'}

a = pv.args(); names = [n for n in a if n in REG] or [n for n in REG if n != 'stem_green']
pv.setup(); nc = 9 if len(names) > 12 else min(6, len(names)); cell = .3
for i, n in enumerate(names):
    g = TEMPLATES[n]; lo, hi = g.bounds(); s = .23 / (hi - lo).max(); c = (lo + hi) / 2; x = (i % nc) * cell; z = -(i // nc) * cell; ground = n.startswith(('grass', 'weed', 'moss'))
    col = hexc(COL.get(n, '#ffffff'))[:3]
    R = Rx(math.radians(0)) if ground else Rx(math.radians(62))   # template +Z towards the camera, +Y up and slightly back
    m = T(x, 0, z + 2) @ R @ S(s) @ T(*(-c)); p = Plant(); p.put(n, m, col); pv.show(p, None, n)
rows = (len(names) - 1) // nc + 1; W = nc * cell; H = rows * cell
import bpy
wallm = bpy.data.materials.new('bk'); wallm.use_nodes = True; next(n for n in wallm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.36, .33, .30, 1)
me = bpy.data.meshes.new('bk'); me.from_pydata([(-3, .35, -3), (6, .35, -3), (6, .35, 4), (-3, .35, 4)], [], [(0, 1, 2, 3)]); me.materials.append(wallm); bpy.context.scene.collection.objects.link(bpy.data.objects.new('bk', me))
cx = (nc - 1) * cell / 2; cz = 2 - (rows - 1) * cell / 2; d = max(W, H * 1.5) * 2.6
bpy.data.objects.remove(bpy.data.objects['g'])
view.shot(pv.OUT + ('/templates.jpg' if len(names) > 12 else '/templates_sel.jpg'), (cx, -d, cz), (cx, 0, cz), 90, (1500, int(1500 * H / W)), 48)
