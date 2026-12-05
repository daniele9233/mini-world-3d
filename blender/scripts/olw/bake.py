# -*- coding: utf-8 -*-
"""Light baking with Cycles into per-corner values. Four terms (all = diffuse light without albedo, i.e. E/pi):
 sky   RGB : uniform white sky (direct + bounces)      -> any ambient colour at runtime
 lobe  mono: glow of the sky around the sun            -> warm/pink horizon light
 bounce RGB: sun lamp, INDIRECT only (E=pi on a facing surface) ; the direct sun is real time with shadow maps
 lamps RGB : all the artificial lights
"""
import math, time
import numpy as np
import bpy
from mathutils import Vector
from .core import *
from . import view

MEAN = {'BLOCKS': (.47, .33, .19), 'RUBBLE': (.32, .24, .17), 'DRYSTONE': (.25, .18, .12), 'BRICK': (.22, .12, .08), 'PLANKS': (.15, .075, .035), 'BARKPINE': (.2, .13, .09), 'FLAG': (.2, .16, .13), 'GRANITE': (.3, .26, .22), 'COBBLEFAR': (.24, .21, .2)}

def make_mesh(name, V, F, alb, smooth_angle=38.0):
    """Plain mesh with 'alb' colour (linear) and 'bk' corner colour as bake target. V,F as in Geo; alb (n,3)."""
    me = bpy.data.meshes.new(name); tri = F[:, 3] < 0; cnt = np.where(tri, 3, 4); flat = F.ravel()[(F >= 0).ravel()]; st = np.r_[0, np.cumsum(cnt)[:-1]]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(flat)); me.loops.foreach_set('vertex_index', flat.astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', st.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    a = me.attributes.new('alb', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(alb, 0, .92), np.ones(len(V))].astype(np.float32).ravel()); me.attributes.new('bk', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = me.color_attributes['bk']; me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def bake_material():
    m = bpy.data.materials.new('BAKE'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); d = t.nodes.new('ShaderNodeBsdfDiffuse'); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; t.links.new(a.outputs['Color'], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0]); return m

def world_uniform(v):
    w = bpy.data.worlds.new('W'); w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (v, v, v, 1); bpy.context.scene.world = w

def world_lobe(sun):
    """Radiance 1 near the sun direction, fading to 0 at ~75 degrees, flattened on the horizon."""
    w = bpy.data.worlds.new('L'); w.use_nodes = True; bpy.context.scene.world = w; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); tc = t.nodes.new('ShaderNodeTexCoord'); vm = t.nodes.new('ShaderNodeVectorMath'); vm.operation = 'DOT_PRODUCT'; t.links.new(tc.outputs['Generated'], vm.inputs[0]); h = np.array([sun[0], sun[1], sun[2] * .45]); vm.inputs[1].default_value = tuple(h / np.linalg.norm(h)); mr = t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .18; mr.inputs[2].default_value = .98; t.links.new(vm.outputs['Value'], mr.inputs[0]); t.links.new(mr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0

def run(ob, spp, direct=True, indirect=True, bounces=4):
    sc = bpy.context.scene; sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False; sc.cycles.max_bounces = bounces; sc.cycles.diffuse_bounces = bounces; sc.cycles.sample_clamp_indirect = 8.0; sc.cycles.use_light_tree = True
    b = sc.render.bake; b.use_pass_direct = direct; b.use_pass_indirect = indirect; b.use_pass_color = False; b.target = 'VERTEX_COLORS'; b.margin = 0
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; t = time.time()
    with bpy.context.temp_override(active_object=ob, object=ob, selected_objects=[ob], selected_editable_objects=[ob]): bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS', pass_filter={k for k, f in (('DIRECT', direct), ('INDIRECT', indirect)) if f}, use_clear=True)
    n = len(ob.data.loops); a = np.empty(n * 4, np.float32); ob.data.color_attributes['bk'].data.foreach_get('color', a); print('  bake', ob.name, n, 'corners', spp, 'spp', round(time.time() - t, 1), 's', flush=True); return np.nan_to_num(a.reshape(n, 4)[:, :3], nan=0, posinf=8, neginf=0)

def corner_normals(ob):
    n = len(ob.data.loops); a = np.empty(n * 3, np.float32); ob.data.corner_normals.foreach_get('vector', a); return a.reshape(n, 3)

def planet(R, off=-.075, sub=7, alb=(.20, .17, .11)):
    V, F = ico(R + off, sub); return make_mesh('planet', V, np.c_[F, -np.ones(len(F), int)], np.tile(np.array(alb), (len(V), 1)))

def bake_scene(objs, blockers, sun, lights, spp=(192, 128, 256, 384), only=None):
    """objs: {name: object} to bake. Returns {name: {term: (corners,3)}}. lights: dicts pos,power,color,radius in world space."""
    sc = bpy.context.scene; mat = bake_material()
    for o in list(objs.values()) + blockers: o.data.materials.clear(); o.data.materials.append(mat)
    out = {k: {} for k in objs}; s = Vector(sun).normalized(); todo = only or ('sky', 'lobe', 'bounce', 'lamps')
    if 'sky' in todo:
        world_uniform(1.0)
        for k, o in objs.items(): out[k]['sky'] = run(o, spp[0])
    if 'lobe' in todo:
        world_lobe(s)
        for k, o in objs.items(): out[k]['lobe'] = run(o, spp[1]).mean(1, keepdims=True)
    if 'bounce' in todo:
        world_uniform(0.0); l = bpy.data.lights.new('S', 'SUN'); l.energy = math.pi; l.angle = math.radians(1.0); so = bpy.data.objects.new('S', l); sc.collection.objects.link(so); so.rotation_euler = s.to_track_quat('Z', 'Y').to_euler()
        for k, o in objs.items(): out[k]['bounce'] = run(o, spp[2], direct=False, indirect=True, bounces=5)
        bpy.data.objects.remove(so)
    if 'lamps' in todo:
        world_uniform(0.0); L = []
        for d in lights:
            l = bpy.data.lights.new('P', 'POINT'); l.energy = d['power']; l.color = d['color'][:3]; l.shadow_soft_size = d.get('radius', .08); o = bpy.data.objects.new('P', l); sc.collection.objects.link(o); o.location = d['pos']; L.append(o)
        for k, o in objs.items(): out[k]['lamps'] = run(o, spp[3], bounces=3)
        for o in L: bpy.data.objects.remove(o)
    return out
