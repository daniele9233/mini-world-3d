# -*- coding: utf-8 -*-
"""Test scene and renders. Used headless: blender -b --factory-startup -P script.py -- args"""
import bpy, math, os, sys, time
from mathutils import Vector

def reset(gpu=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    if gpu:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPTIX'
    except TypeError: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError: pass
    return sc

def sky(strength=.55, zen=(.16, .30, .62), hor=(.95, .62, .40), low=(.35, .27, .25)):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND')
    tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sp.inputs[0])
    mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; t.links.new(sp.outputs[2], mr.inputs[0])
    cr = t.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .42; e[0].color = (*low, 1); e[1].position = 1; e[1].color = (*zen, 1)
    for pos, c in ((.50, hor), (.58, tuple(h * .55 + z * .45 for h, z in zip(hor, zen)))): x = cr.color_ramp.elements.new(pos); x.color = (*c, 1)
    t.links.new(mr.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; return w

def sun(direction=(-.85, -.35, .50), energy=5.0, color=(1.0, .72, .42), angle=1.2):
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = energy; l.color = color; l.angle = math.radians(angle); o = bpy.data.objects.new('Sun', l); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat('Z', 'Y').to_euler(); return o

def camera(loc, look, lens=35):
    c = bpy.data.cameras.new('Cam'); c.lens = lens; o = bpy.data.objects.new('Cam', c); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o; return o

def shot(path, loc=None, look=None, lens=35, res=(1280, 720), samples=64, exposure=0.0):
    sc = bpy.context.scene
    if loc is not None: camera(loc, look, lens)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.cycles.samples = samples; sc.view_settings.exposure = exposure; sc.render.filepath = path
    sc.render.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; sc.render.image_settings.quality = 90
    t = time.time(); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.render.render(write_still=True); print('SHOT', path, round(time.time() - t, 1), 's', flush=True)

def ground(size=30, col=(.32, .28, .25)):
    m = bpy.data.materials.new('ground'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*col, 1)
    me = bpy.data.meshes.new('g'); s = size; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); return o
