# beauty_blender.py - Blender 5.3: puts the 16 clips on the APPROVED rig (a copy of gioia_rig.blend), saves a working
# copy blender/characters/gioia_anim.blend, and renders Cycles beauty frames of Idle and Walk with the approved materials.
# blender -b --factory-startup --python-exit-code 1 -P beauty_blender.py -- [--norender]
import bpy, sys, os, shutil, math
import numpy as np
from mathutils import Quaternion, Vector, Euler

HERE = r'D:\3dGioia\storyboard\our-little-world\blender\characters'
SRC = r'D:\3dGioia\storyboard\personaggi\lei\avatar\approvata_2026-12-01\gioia_rig.blend'
OUT = r'D:\3dGioia\storyboard\our-little-world\renders\avatar'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
st0 = os.stat(SRC)
bpy.ops.wm.open_mainfile(filepath=SRC)           # read only: saved below under a NEW name, the approved file is never written
bpy.ops.file.make_paths_absolute()               # textures keep pointing at the approved folder
LAV = 'D:/3dGioia/storyboard/personaggi/lei/avatar/lavoro'
for im in bpy.data.images:                       # the approved blend expects its textures next to it: they live in avatar/lavoro (read only)
    if im.source == 'FILE' and not os.path.exists(bpy.path.abspath(im.filepath)):
        alt = os.path.join(LAV, os.path.basename(bpy.path.abspath(im.filepath)))
        if os.path.exists(alt):
            im.filepath = alt
            im.reload()
WORK = os.path.join(HERE, 'gioia_anim.blend')
bpy.ops.wm.save_as_mainfile(filepath=WORK)
SC = bpy.context.scene
arm = next(o for o in SC.objects if o.type == 'ARMATURE')
D = np.load(os.path.join(HERE, '_clips.npz'))
bones = [str(b) for b in D['bones']]
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'
SC.render.fps = 30
acts = {}
for name in [str(n) for n in D['names']]:
    t = D['t_' + name]
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    fr = t * 30.0
    for b in bones:
        pb = arm.pose.bones[b]
        r = D['rest_' + b]
        qr = Quaternion((r[3], r[0], r[1], r[2]))
        Q = D['q_%s_%s' % (name, b)]
        prev = None
        for i in range(len(t)):
            q = qr.inverted() @ Quaternion((Q[i, 3], Q[i, 0], Q[i, 1], Q[i, 2]))
            if prev is not None and prev.dot(q) < 0:
                q = -q
            prev = q
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=float(fr[i]))
            if b == 'Hips':
                pb.location = Vector(D['h_' + name][i] - D['rest_hips_t'])
                pb.keyframe_insert('location', frame=float(fr[i]))
    # linear interpolation like the glTF file
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_ensure_channelbag_for_slot(act, arm.animation_data.action_slot)
        for fc in cb.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    except Exception as e:
        print('interp', e)
    acts[name] = act
    print('action', name, len(t))
for a in list(bpy.data.actions):
    if a.name not in acts:
        a.use_fake_user = False
arm.animation_data.action = acts['Idle']
bpy.ops.wm.save_mainfile()
st1 = os.stat(SRC)
print('saved gioia_anim.blend; approved blend untouched:', st0.st_mtime == st1.st_mtime and st0.st_size == st1.st_size)
print('missing images:', [i.filepath for i in bpy.data.images if i.source == 'FILE' and not os.path.exists(bpy.path.abspath(i.filepath))])
if '--norender' in args:
    sys.exit(0)

# ---------------------------------------------------------------- beauty set: ground, sky, warm key light, camera
for o in list(SC.objects):
    if o.type in ('CAMERA', 'LIGHT') or (o.type == 'MESH' and o.name not in ('testa', 'capelli', 'corpo')):
        bpy.data.objects.remove(o)
me = bpy.data.meshes.new('ground')
me.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
g = bpy.data.objects.new('ground', me)
SC.collection.objects.link(g)
mat = bpy.data.materials.new('ground')
mat.use_nodes = True
bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value = (.42, .36, .31, 1)
bs.inputs['Roughness'].default_value = .85
g.data.materials.append(mat)
w = bpy.data.worlds.new('w')
SC.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
sky = w.node_tree.nodes.new('ShaderNodeTexGradient')
bg.inputs[0].default_value = (.55, .62, .78, 1)
bg.inputs[1].default_value = .9
sun = bpy.data.lights.new('sun', 'SUN')
sun.energy = 3.2
sun.angle = math.radians(3)
sun.color = (1., .86, .70)
so = bpy.data.objects.new('sun', sun)
so.rotation_euler = Euler((math.radians(52), 0, math.radians(-38)))
SC.collection.objects.link(so)
rim = bpy.data.lights.new('rim', 'AREA')
rim.energy = 140
rim.size = 2.
rim.color = (.75, .82, 1.)
ro = bpy.data.objects.new('rim', rim)
ro.location = (-1.6, 2.2, 2.2)
ro.rotation_euler = Euler((math.radians(-55), 0, math.radians(215)))
SC.collection.objects.link(ro)
cam = bpy.data.cameras.new('cam')
cam.lens = 55
co = bpy.data.objects.new('cam', cam)
SC.collection.objects.link(co)
SC.camera = co
SC.render.engine = 'CYCLES'
SC.cycles.samples = 64
SC.cycles.use_denoising = True
try:
    SC.cycles.device = 'GPU'
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'OPTIX'
    pr.get_devices()
    for d in pr.devices:
        d.use = True
except Exception as e:
    print('gpu', e)
SC.view_settings.view_transform = 'AgX'
SC.render.resolution_x, SC.render.resolution_y = 560, 760
SC.render.film_transparent = False


def shot(action, frame, az, path, tgt=(0, 0, .86), dist=3.6, el=8):
    arm.animation_data.action = acts[action]
    try:
        arm.animation_data.action_slot = acts[action].slots[0]
    except Exception:
        pass
    SC.frame_set(int(frame), subframe=frame - int(frame))
    a, e = math.radians(az), math.radians(el)
    # Blender: character faces -Y. az measured from her front, positive = towards her left (+X)
    co.location = Vector(tgt) + Vector((math.sin(a) * math.cos(e) * dist, -math.cos(a) * math.cos(e) * dist, math.sin(e) * dist))
    d = Vector(tgt) - co.location
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    SC.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('render', path)


shot('Idle', 0, 28, os.path.join(OUT, '_b0.png'))
shot('Idle', 141, -32, os.path.join(OUT, '_b1.png'))
shot('Walk', 0, 62, os.path.join(OUT, '_b2.png'))
shot('Walk', 7, 30, os.path.join(OUT, '_b3.png'))
shot('Walk', 13, 90, os.path.join(OUT, '_b4.png'))
