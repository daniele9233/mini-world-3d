# -*- coding: utf-8 -*-
"""Builds a museum-grade 10/10 Rosso Corsa Italian Vespa scooter in Blender 5.3 and exports `public/world/vespa.glb`.
Axes: Blender +Y = forward (-Z in glTF after export), +Z = up (+Y in glTF), +X = right (+X in glTF).
Named animated hierarchy (cleanly exposed in Three.js via getObjectByName):
  Vespa_Root
    ├─ Vespa_Body      (sculpted legshield, horncast tie, teardrop cowls, stitched brown leather saddle, chrome rack, exhaust, plate)
    ├─ Vespa_Taillight (dynamic brake-light glow material)
    ├─ Vespa_Stand     (pivoted center kickstand at (0, -0.06, 0.20) in Blender -> retracts smoothly when riding!)
    ├─ Vespa_Wheel_R   (pivoted at rear axle (0, -0.50, 0.24) -> spins proportionally to speed!)
    └─ Vespa_Steer     (pivoted at steering head (0, +0.44, 0.72) -> turns left/right!)
         ├─ Front fork, wraparound red mudguard, sculpted handlebar headset, twin chrome mirrors, grips & brake levers
         ├─ Vespa_Headlight (chrome bezel + glowing warm lens!)
         └─ Vespa_Wheel_F   (pivoted at front axle (0, +0.58, 0.24) -> spins with road speed!)
Usage:
  blender -b --factory-startup --python-exit-code 1 -P blender/scripts/build_vespa.py
"""
import os, math
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT_GLB = os.path.join(ROOT, 'public', 'world', 'vespa.glb')

# Reset scene cleanly
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def make_mat(name, color, rough=0.35, metal=0.0, coat=0.0, coat_rough=0.06, emissive=(0, 0, 0), em_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = coat_rough
    if em_str > 0 and 'Emission Color' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = (*emissive, 1.0)
        bsdf.inputs['Emission Strength'].default_value = em_str
    return m


# 10/10 PBR Italian Scooter Material Library (deep rich Rosso Corsa!)
M_RED     = make_mat('Vespa_Red',       (0.51, 0.009, 0.013), rough=0.235, metal=0.22, coat=0.48, coat_rough=0.06)
M_CHROME  = make_mat('Vespa_Chrome',    (0.58, 0.61, 0.64),   rough=0.12, metal=0.96)
M_ALLOY   = make_mat('Vespa_Alloy',     (0.74, 0.77, 0.80),   rough=0.24, metal=0.84)
M_LEATHER = make_mat('Vespa_Leather',   (0.155, 0.054, 0.021),  rough=0.58, metal=0.02)
M_RUBBER  = make_mat('Vespa_Rubber',    (0.013, 0.015, 0.018),rough=0.84, metal=0.02)
M_DARK    = make_mat('Vespa_DarkSteel', (0.11, 0.12, 0.13),   rough=0.42, metal=0.65)
M_CREAM   = make_mat('Vespa_Cream',     (0.92, 0.88, 0.78),   rough=0.35, metal=0.02)
M_HEAD    = make_mat('Vespa_Headlight', (1.0, 0.94, 0.78),    rough=0.08, metal=0.05, emissive=(1.0, 0.88, 0.62), em_str=0.8)
M_TAIL    = make_mat('Vespa_Taillight', (0.78, 0.04, 0.05),   rough=0.12, metal=0.05, emissive=(0.95, 0.08, 0.06), em_str=0.6)
M_DIAL    = make_mat('Vespa_Speedo',    (0.94, 0.93, 0.88),   rough=0.16, metal=0.05, emissive=(0.85, 0.92, 1.0), em_str=0.15)


M_INK = make_mat('Vespa_Enamel', (.012,.032,.07), rough=.24,metal=.27)
M_AMBER = make_mat('Vespa_Amber', (.96,.21,.013), rough=.21,coat=.4)
M_PIPING = make_mat('Vespa_Piping', (.64,.36,.15), rough=.52)
M_MIRROR = make_mat('Vespa_Mirror', (.23,.31,.37), rough=.08, metal=.85)


def smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def add_mesh(name, bm, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), subdiv=0, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    if bevel > 0:
        m = ob.modifiers.new('Bevel', 'BEVEL')
        m.width = bevel
        m.segments = 2
        m.limit_method = 'ANGLE'
    if subdiv > 0:
        m = ob.modifiers.new('Subsurf', 'SUBSURF')
        m.levels = subdiv
        m.render_levels = subdiv
    smooth(ob)
    if bevel and not subdiv:
        ob.modifiers.new('Balanced highlights', 'WEIGHTED_NORMAL')
    return ob


def mk_empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


def mk_box(name, sx, sy, sz, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.012, subdiv=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    return add_mesh(name, bm, mat, parent, loc, rot, subdiv=subdiv, bevel=bevel)


def mk_cyl(name, r1, r2, depth, segs, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    return add_mesh(name, bm, mat, parent, loc, rot)


def mk_sphere(name, r, mat, parent, loc=(0, 0, 0), scale=(1, 1, 1), segs=20, rings=14):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    return add_mesh(name, bm, mat, parent, loc)


def mk_tube(name, pts, radius, segs, mat, parent):
    """Smooth swept circular tube along 3D polyline pts."""
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        if i == 0:
            t = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            t = (p - Vector(pts[i - 1])).normalized()
        else:
            t = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(up).normalized()
        v = t.cross(u).normalized()
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append(bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * radius))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return add_mesh(name, bm, mat, parent)


def mk_wheel(name, parent, loc):
    """Toroidal rubber tire + 5-spoke silver alloy rim + chrome center hub cap (axle along X)."""
    w_root = mk_empty(name, loc=loc, parent=parent)
    # Toroidal tire (outer radius 0.24 m, tube radius 0.062 m, centered at axle!)
    bm = bmesh.new()
    R_maj, r_min, nu, nv = 0.178, 0.062, 28, 14
    rings = []
    for i in range(nu):
        th = 2 * math.pi * i / nu
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(nv):
            ph = 2 * math.pi * j / nv
            # Axle is X -> circle in YZ plane
            rr = R_maj + r_min * math.cos(ph)
            x = r_min * 0.78 * math.sin(ph)
            y = rr * ct
            z = rr * st
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(nu):
        r0, r1 = rings[i], rings[(i + 1) % nu]
        for j in range(nv):
            jn = (j + 1) % nv
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    add_mesh(f'{name}_Tire', bm, M_RUBBER, w_root)
    # Silver alloy rim dish + 5 sculpted spokes + chrome hub cap
    mk_cyl(f'{name}_Rim', 0.132, 0.132, 0.064, 36, M_DARK, w_root, rot=(0, math.pi / 2, 0))
    mk_cyl(f'{name}_Hub', 0.048, 0.044, 0.088, 16, M_CHROME, w_root, rot=(0, math.pi / 2, 0))
    for k in range(5):
        a = 2 * math.pi * k / 5
        mk_box(f'{name}_Spoke_{k}', 0.085, 0.020, 0.115, M_CHROME, w_root,
               loc=(0, math.sin(a) * 0.062, math.cos(a) * 0.062), rot=(-a, 0, 0), bevel=0.004)
    for side in (-1,1):
        for r,x,thick,mat in ((.124,.039,.007,M_ALLOY),(.162,.047,.004,M_CREAM),(.179,.048,.002,M_DARK)):
            mk_tube('RimLine',[(x*side,r*math.cos(a*math.tau/40),r*math.sin(a*math.tau/40)) for a in range(41)],thick,6,mat,w_root)
        for k in range(5):
            a=k*math.tau/5
            mk_cyl('Stud',.007,.007,.009,8,M_DARK,w_root,(side*.045,.031*math.sin(a),.031*math.cos(a)),(0,math.pi/2,0))
    return w_root


# ====================================================================
# BUILD HIERARCHY (Blender +Y = forward, +Z = up, ground at z = 0)
# ====================================================================
root = mk_empty('Vespa_Root')
body = mk_empty('Vespa_Body', parent=root)

# 1. SCULPTED DOUBLE-CURVED LEGSHIELD (front fairing curving smoothly into the floorboard!)
bm_ls = bmesh.new()
# Loft 9 vertical stations from floorboard (y=0.32, z=0.22) up to steering neck (y=0.45, z=0.90)
ls_stations = [
    (0.24, 0.21, 0.25, 0.02),
    (0.32, 0.24, 0.26, 0.03),
    (0.42, 0.32, 0.27, 0.05),
    (0.49, 0.45, 0.28, 0.06),
    (0.51, 0.60, 0.27, 0.06),
    (0.49, 0.74, 0.25, 0.05),
    (0.45, 0.86, 0.21, 0.04),
    (0.42, 0.92, 0.14, 0.02),
]
nx_ls = 13
grid_f, grid_b = [], []
for y_s, z_s, hw, bow in ls_stations:
    rf, rb = [], []
    for i in range(nx_ls):
        u = -1.0 + 2.0 * i / (nx_ls - 1)
        x = u * hw
        y_off = bow * (1.0 - u * u) - 0.035 * (u * u)
        rf.append(bm_ls.verts.new((x, y_s + y_off + 0.016, z_s)))
        rb.append(bm_ls.verts.new((x, y_s + y_off - 0.016, z_s)))
    grid_f.append(rf)
    grid_b.append(rb)
for r in range(len(ls_stations) - 1):
    for c in range(nx_ls - 1):
        bm_ls.faces.new((grid_f[r][c], grid_f[r][c + 1], grid_f[r + 1][c + 1], grid_f[r + 1][c]))
        bm_ls.faces.new((grid_b[r][c + 1], grid_b[r][c], grid_b[r + 1][c], grid_b[r + 1][c + 1]))
    # Side edges
    bm_ls.faces.new((grid_b[r][0], grid_f[r][0], grid_f[r + 1][0], grid_b[r + 1][0]))
    bm_ls.faces.new((grid_f[r][-1], grid_b[r][-1], grid_b[r + 1][-1], grid_f[r + 1][-1]))
for c in range(nx_ls - 1):
    bm_ls.faces.new((grid_f[-1][c], grid_f[-1][c + 1], grid_b[-1][c + 1], grid_b[-1][c]))
    bm_ls.faces.new((grid_b[0][c], grid_b[0][c + 1], grid_f[0][c + 1], grid_f[0][c]))
add_mesh('Legshield', bm_ls, M_RED, body, subdiv=1)

# Chrome legshield perimeter beading trim + Iconic Vespa front horncast tie + chrome crest!
bead_l = [(-hw, y_s - 0.035, z_s) for y_s, z_s, hw, _ in ls_stations]
bead_r = [(hw, y_s - 0.035, z_s) for y_s, z_s, hw, _ in ls_stations]
mk_tube('Legshield_Bead_L', bead_l, 0.011, 8, M_CHROME, body)
mk_tube('Legshield_Bead_R', bead_r, 0.011, 8, M_CHROME, body)
mk_box('Horncast_Tie', .100, .086, .34, M_RED, body, loc=(0, .555, .65), rot=(math.radians(14), 0, 0), bevel=.025, subdiv=1)
mk_cyl('Badge_Rim',.042,.042,.014,6,M_CHROME,body,(0,.566,.781),(math.radians(104),0,0))
mk_cyl('Badge_Blue',.035,.035,.016,6,M_INK,body,(0,.574,.783),(math.radians(104),0,0))
mk_tube('Badge_V',[(-.018,.584,.796),(0,.59,.766),(.018,.584,.796)],.0035,6,M_CREAM,body)
for gz in (0.58, 0.62, 0.66):
    mk_box(f'Horn_Slit_{gz:.2f}', .069, .016, .015, M_DARK, body, loc=(0, .600-(gz-.65)*.245, gz), bevel=0.002)
# Front glovebox behind legshield
mk_box('Glovebox', 0.34, 0.14, 0.24, M_RED, body, loc=(0, 0.40, 0.62), bevel=0.024, subdiv=1)

# 2. FLOORBOARD + CENTRAL TUNNEL + RUBBER FOOT STRIPS
mk_box('Floorboard', 0.48, 0.68, 0.045, M_RED, body, loc=(0, 0.04, 0.21), bevel=0.014, subdiv=1)
mk_box('Center_Tunnel', 0.14, 0.72, 0.11, M_RED, body, loc=(0, 0.02, 0.27), bevel=0.032, subdiv=1)
for sx in (-0.19, -0.12, 0.12, 0.19):
    mk_box(f'FootStrip_{sx:.2f}', 0.024, 0.52, 0.014, M_RUBBER, body, loc=(sx, 0.04, 0.236), bevel=0.004)
    mk_box(f'FootChrome_{sx:.2f}', 0.008, 0.51, 0.016, M_CHROME, body, loc=(sx, 0.04, 0.238), bevel=0.002)

# 3. ICONIC TEARDROP VESPA REAR CHASSIS + SLEEK BULBOUS SIDE COWLS
mk_sphere('Rear_Chassis', 0.25, M_RED, body, loc=(0, -0.36, 0.46), scale=(0.76, 1.54, 0.88), segs=24, rings=16)
for sx in (-1, 1):
    # Pressed side panels shaped around the wheel with a raised shoulder and a tapered trailing vent.
    bm=bmesh.new()
    rings=[]
    for y,x,r,zc,h in ((-.095,.126,.014,.46,.025),(-.16,.143,.06,.458,.101),
        (-.26,.158,.098,.461,.144),(-.40,.163,.116,.46,.16),(-.55,.162,.111,.445,.149),
        (-.68,.145,.083,.426,.122),(-.76,.129,.048,.403,.079),(-.805,.109,.009,.39,.013)):
        rings.append([bm.verts.new((sx*(x+r*math.cos(a*math.tau/20)),y,zc+h*math.sin(a*math.tau/20))) for a in range(20)])
    for a,b in zip(rings,rings[1:]):
        for k in range(20):
            bm.faces.new((a[k-1],a[k],b[k],b[k-1]))
    bm.faces.new(rings[0]);bm.faces.new(rings[-1][::-1])
    add_mesh('Pressed_Cowl',bm,M_RED,body,subdiv=1)
    mk_tube('Cowl_Spear',[(sx*x,y,z) for x,y,z in ((.198,-.16,.47),(.25,-.26,.495),
        (.275,-.40,.495),(.268,-.55,.479),(.245,-.63,.451),(.206,-.72,.414))],.006,8,M_CHROME,body)
    for j in range(4):
        mk_tube('Louvre',[(sx*.267,-.53,.43-j*.018),(sx*.252,-.60,.42-j*.018),
                (sx*.232,-.655,.405-j*.018)],.005,6,M_DARK,body)
    mk_tube('Saddle_Pipe',[(sx*.138,y,.712-(y+.34)*.052) for y in (-.61,-.46,-.29,-.17,-.074)],.0036,6,M_PIPING,body)
    for j in range(3):
        mk_box('Flag',.041,.014,.016,(M_INK,M_CREAM,M_RED)[j],body,(sx*.185,.484,.749-.017*j),
               (0,0,-sx*.51),bevel=.003)
    mk_sphere('Indicator_Rim',.032,M_CHROME,body,(sx*.201,.508,.566),(.73,.45,1.68),16,10)
    mk_sphere('Amber_Lens',.028,M_AMBER,body,(sx*.201,.519,.566),(.68,.43,1.63),16,10)
    mk_sphere('Rear_Indicator',.026,M_AMBER,body,(sx*.14,-.749,.44),(1,.7,1.4),14,8)
    mk_tube('Rail',[(sx*.14,-.68,.66),(sx*.115,-.645,.62),(sx*.09,-.625,.57)],.009,6,M_CHROME,body)
for y in (-.74,-.805,-.87):
    mk_tube('Rack_Slat',[(-.148,y,.67),(.148,y,.67)],.0065,8,M_CHROME,body)
# Rear mudguard tail skirt + Italian license plate ('ROMA')
mk_box('Rear_Skirt', 0.24, 0.10, 0.22, M_RED, body, loc=(0, -0.77, 0.34), rot=(math.radians(-18), 0, 0), bevel=0.02)
mk_box('License_Plate', 0.16, 0.014, 0.14, M_CREAM, body, loc=(0, -0.825, 0.31), rot=(math.radians(-18), 0, 0), bevel=0.004)

# 4. STITCHED WARM BROWN LEATHER SADDLE (seat top at z = 0.76 m!) + PASSENGER STRAP
mk_box('Saddle_Main', 0.28, 0.62, 0.125, M_LEATHER, body, loc=(0, -0.34, 0.70), rot=(math.radians(-3), 0, 0), bevel=0.045, subdiv=1)
mk_box('Saddle_Nose', 0.20, 0.18, 0.10, M_LEATHER, body, loc=(0, -0.02, 0.70), bevel=0.038, subdiv=1)
mk_box('Saddle_Strap', 0.295, 0.04, 0.13, M_LEATHER, body, loc=(0, -0.36, 0.70), bevel=0.01)

# 5. CHROME REAR LUGGAGE RACK + RUBY TAILLIGHT + UNDER-ENGINE EXHAUST
mk_tube('Rack_Loop', [
    (-0.14, -0.68, 0.66), (-0.16, -0.94, 0.68), (0.16, -0.94, 0.68), (0.14, -0.68, 0.66)
], 0.011, 8, M_CHROME, body)
for sx in (-0.14, 0.14):
    mk_tube(f'Rack_Back_{sx}', [(sx, -0.68, 0.66), (sx, -0.66, 0.84)], 0.010, 8, M_CHROME, body)
    mk_tube(f'Rack_Stay_{sx}', [(sx, -0.84, 0.68), (sx * 0.9, -0.72, 0.48)], 0.009, 8, M_CHROME, body)
mk_tube('Rack_Top', [(-0.14, -0.66, 0.84), (0.14, -0.66, 0.84)], 0.010, 8, M_CHROME, body)
# Taillight chrome housing + glowing ruby lens (named for dynamic brake glow!)
mk_box('Tail_Bezel', 0.11, 0.075, 0.085, M_CHROME, body, loc=(0, -0.79, 0.49), bevel=0.016)
mk_box('Vespa_Taillight', 0.088, 0.04, 0.064, M_TAIL, root, loc=(0, -0.825, 0.49), bevel=0.012)
# Brushed aluminum exhaust silencer on right rear
mk_cyl('Exhaust_Can', 0.046, 0.052, 0.36, 14, M_ALLOY, body, loc=(0.17, -0.46, 0.19), rot=(math.radians(82), 0, math.radians(-10)))
mk_cyl('Exhaust_Tip', 0.022, 0.022, 0.10, 10, M_CHROME, body, loc=(0.19, -0.66, 0.17), rot=(math.radians(82), 0, math.radians(-10)))

# 6. ANIMATED CENTER KICKSTAND (pivoted at (0, -0.06, 0.20))
stand = mk_empty('Vespa_Stand', loc=(0, -0.06, 0.20), parent=root)
mk_tube('Stand_U', [(-0.14, 0.0, 0.0), (-0.16, -0.06, -0.19), (0.16, -0.06, -0.19), (0.14, 0.0, 0.0)], 0.011, 8, M_DARK, stand)

# 7. REAR WHEEL (pivoted at rear axle (0, -0.50, 0.24))
mk_wheel('Vespa_Wheel_R', root, (0, -0.50, 0.24))

# 8. STEERABLE FRONT FORK, FENDER, HANDLEBAR HEADSET, MIRRORS, HEADLIGHT & FRONT WHEEL
# Pivoted cleanly at steering stem (0, +0.44, 0.72)
steer = mk_empty('Vespa_Steer', loc=(0, 0.44, 0.72), parent=root)
# Steering column + curved leading-link fork arm down to front axle (local (0, +0.14, -0.48))
mk_tube('Front_Fork', [(0, 0.0, 0.22), (0, 0.06, -0.12), (0.05, 0.12, -0.34), (0.05, 0.14, -0.48)], 0.022, 10, M_ALLOY, steer)
mk_cyl('Front_Shock', 0.022, 0.022, 0.20, 10, M_CHROME, steer, loc=(0.065, 0.15, -0.32), rot=(math.radians(16), 0, 0))
# Iconic sculpted wraparound red Vespa front mudguard + chrome fender crest!
# Domed steel mudguard with an open underside, following the actual tyre instead of covering the wheel hub.
bm=bmesh.new()
rows=[]
for step in range(29):
    a=-1.26+step*2.43/28
    row=[]
    for k in range(13):
        theta=-1.58+k*3.16/12
        r=.216+.092*math.cos(theta)
        row.append(bm.verts.new((.099*math.sin(theta),.14+r*math.sin(a),-.48+r*math.cos(a))))
    rows.append(row)
for a,b in zip(rows,rows[1:]):
    for k in range(12): bm.faces.new((a[k],a[k+1],b[k+1],b[k]))
for side in (0,12):
    mk_tube('Fender_Bead',[tuple(row[side].co) for row in rows],.0045,6,M_CHROME,steer)
fender=add_mesh('Front_Fender',bm,M_RED,steer)
fender.modifiers.new('Rolled steel','SOLIDIFY').thickness=.005
mk_tube('Fender_Crest',[(0,.14+.314*math.sin(t/20),-.48+.314*math.cos(t/20)) for t in range(-3,12)],.009,8,M_CHROME,steer)

# Sculpted Vespa handlebar headset nacelle (local z = +0.26 -> world z = 0.98 m!)
mk_sphere('Headset_Body', 0.135, M_RED, steer, loc=(0, 0.02, 0.26), scale=(1.55, 1.05, 0.68), segs=22, rings=14)
mk_cyl('Speedo_Bezel', 0.056, 0.058, 0.022, 18, M_CHROME, steer, loc=(0, 0.0, 0.345), rot=(math.radians(-16), 0, 0))
mk_cyl('Speedo_Dial', 0.048, 0.048, 0.010, 18, M_DIAL, steer, loc=(0, 0.0, 0.354), rot=(math.radians(-16), 0, 0))

# Chrome-bezel iconic round front headlight (named for dynamic night glow!)
mk_cyl('Headlight_Bezel', 0.092, 0.088, 0.052, 22, M_CHROME, steer, loc=(0, 0.135, 0.265), rot=(math.radians(90), 0, 0))
mk_sphere('Vespa_Headlight', 0.080, M_HEAD, steer, loc=(0, 0.148, 0.265), scale=(1.0, 0.35, 1.0), segs=20, rings=12)

# Sculpted handlebars, rubber grips, chrome brake levers & twin round chrome mirrors on stalks!
for sx in (-1, 1):
    mk_tube(f'Bar_Arm_{sx}', [(sx * 0.14, 0.01, 0.26), (sx * 0.24, -0.02, 0.265), (sx * 0.36, -0.06, 0.255)], 0.019, 10, M_RED, steer)
    mk_cyl(f'Grip_{sx}', 0.022, 0.022, 0.13, 12, M_RUBBER, steer, loc=(sx * 0.34, -0.055, 0.256), rot=(0, math.pi / 2, math.radians(-16 * sx)))
    mk_box(f'BrakeLever_{sx}', 0.11, 0.014, 0.014, M_CHROME, steer, loc=(sx * 0.33, 0.015, 0.252), rot=(0, 0, math.radians(-22 * sx)), bevel=0.004)
    # Mirror stalk + round chrome mirror pod
    mk_tube(f'Mirror_Stalk_{sx}', [(sx * 0.17, 0.02, 0.31), (sx * 0.24, 0.02, 0.44), (sx * 0.33, 0.00, 0.47)], 0.006, 8, M_CHROME, steer)
    mk_cyl(f'Mirror_Head_{sx}', 0.054, 0.052, 0.018, 18, M_CHROME, steer, loc=(sx * 0.35, 0.00, 0.475), rot=(math.radians(82), 0, math.radians(18 * sx)))

    mk_cyl('Mirror_Glass',.046,.046,.005,24,M_MIRROR,steer,(sx*.3535,-.010,.4765),(math.radians(82),0,math.radians(18*sx)))
    mk_sphere('Mirror_Back',.052,M_RED,steer,(sx*.347,.009,.474),(1,.34,1),20,10)
    mk_cyl('Bar_End',.023,.021,.015,16,M_CHROME,steer,(sx*.407,-.074,.256),(0,math.pi/2,math.radians(-16*sx)))

# Front wheel (child of steer, at local (0, +0.14, -0.48) -> world (0, +0.58, 0.24)!)
mk_wheel('Vespa_Wheel_F', steer, (0, 0.14, -0.48))

# Fuse only rigid pieces of like finish under each pivot. The named grips remain independent IK anchors.
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
batches={}
for ob in list(scene.objects):
    if ob.type!='MESH' or ob.name.startswith('Grip_'): continue
    batches.setdefault((ob.parent,ob.active_material),[]).append(ob)
for (parent,mat),pieces in batches.items():
    if len(pieces)<2: continue
    for ob in pieces:
        ob.select_set(True)
    bpy.context.view_layer.objects.active=pieces[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    bpy.context.object.name=parent.name+'_'+mat.name
    bpy.ops.object.select_all(action='DESELECT')

# Apply modifiers cleanly & export glTF binary (.glb)
os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    export_apply=True,
    export_yup=True,
    export_materials='EXPORT',
    export_normals=True,
)
print('Exported:', OUT_GLB, round(os.path.getsize(OUT_GLB) / 1024, 1), 'KB')
