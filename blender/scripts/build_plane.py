# -*- coding: utf-8 -*-
"""Build a museum-grade 10/10 twin-engine Italian touring aircraft in Blender 5.3 -> public/world/plane.glb.
Local frame in Blender: +Y = nose, -Y = tail, +X = starboard wing, +Z = up.
With glTF export_yup=True this maps directly to Three.js: -Z = nose, +Z = tail, +X = starboard, +Y = up.
Separate animated child nodes: 'Prop_L' and 'Prop_R' (pivoted at exact spinner hubs, spin around local Y in Blender = local Z in Three.js).
"""
import os
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEX_DIR = os.path.join(ROOT, 'blender', 'cache', 'plane_tex')
OUT_GLB = os.path.join(ROOT, 'public', 'world', 'plane.glb')


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_img(name, non_color=False):
    path = os.path.join(TEX_DIR, name)
    im = bpy.data.images.load(path, check_existing=True)
    if non_color:
        im.colorspace_settings.name = 'Non-Color'
    try:
        im.pack()
    except Exception:
        pass
    return im


def make_pbr_mat(name, base_col=(0.95, 0.92, 0.87, 1.0), metallic=0.15, roughness=0.24,
                 coat=0.0, coat_rough=0.1, emission=None, emission_strength=0.0,
                 tex_c=None, tex_n=None, tex_mr=None, tex_scale=1.0, normal_str=0.8,
                 alpha=1.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    bsdf.inputs['Base Color'].default_value = base_col
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['IOR'].default_value = ior
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = coat_rough
    if alpha < 0.999:
        bsdf.inputs['Alpha'].default_value = alpha
        if hasattr(m, 'blend_method'):
            m.blend_method = 'BLEND'
    if transmission > 0.0 and 'Transmission Weight' in bsdf.inputs:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength

    if tex_c or tex_n or tex_mr:
        uv = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (tex_scale, tex_scale, tex_scale)
        nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])

        if tex_c:
            tc = nt.nodes.new('ShaderNodeTexImage')
            tc.image = load_img(tex_c, False)
            nt.links.new(mp.outputs['Vector'], tc.inputs['Vector'])
            if base_col != (1.0, 1.0, 1.0, 1.0):
                mix = nt.nodes.new('ShaderNodeMix')
                mix.data_type = 'RGBA'
                mix.blend_type = 'MULTIPLY'
                mix.inputs[0].default_value = 1.0
                mix.inputs[7].default_value = base_col
                nt.links.new(tc.outputs['Color'], mix.inputs[6])
                nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
            else:
                nt.links.new(tc.outputs['Color'], bsdf.inputs['Base Color'])

        if tex_mr:
            tmr = nt.nodes.new('ShaderNodeTexImage')
            tmr.image = load_img(tex_mr, True)
            nt.links.new(mp.outputs['Vector'], tmr.inputs['Vector'])
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(tmr.outputs['Color'], sep.inputs['Color'])
            # Roughness = G * factor, Metallic = max(B, metallic)
            rm = nt.nodes.new('ShaderNodeMath')
            rm.operation = 'MULTIPLY'
            rm.use_clamp = True
            rm.inputs[1].default_value = roughness / 0.22 if roughness > 0 else 1.0
            nt.links.new(sep.outputs['Green'], rm.inputs[0])
            nt.links.new(rm.outputs[0], bsdf.inputs['Roughness'])
            if metallic > 0.35:
                bsdf.inputs['Metallic'].default_value = metallic
            else:
                nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])

        if tex_n:
            tn = nt.nodes.new('ShaderNodeTexImage')
            tn.image = load_img(tex_n, True)
            nt.links.new(mp.outputs['Vector'], tn.inputs['Vector'])
            nmap = nt.nodes.new('ShaderNodeNormalMap')
            nmap.inputs['Strength'].default_value = normal_str
            nt.links.new(tn.outputs['Color'], nmap.inputs['Color'])
            nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def build_materials():
    M = {}
    M['pearl'] = make_pbr_mat(
        'Airframe_Pearl', base_col=(1.0, 0.99, 0.96, 1.0), metallic=0.14, roughness=0.21,
        coat=0.55, coat_rough=0.08, tex_c='airframe_c.png', tex_n='airframe_n.png',
        tex_mr='airframe_mr.png', tex_scale=1.0, normal_str=0.75)
    M['wing'] = make_pbr_mat(
        'Wing_Skin', base_col=(1.0, 0.99, 0.96, 1.0), metallic=0.16, roughness=0.22,
        coat=0.45, coat_rough=0.10, tex_c='wing_c.png', tex_n='wing_n.png',
        tex_mr='wing_mr.png', tex_scale=1.0, normal_str=0.80)
    M['belly'] = make_pbr_mat(
        'Belly_Silver', base_col=(0.76, 0.78, 0.81, 1.0), metallic=0.52, roughness=0.28,
        coat=0.25, coat_rough=0.14, tex_n='airframe_n.png', tex_scale=1.0, normal_str=0.65)
    M['burgundy'] = make_pbr_mat(
        'Livery_Burgundy', base_col=(0.46, 0.018, 0.042, 1.0), metallic=0.24, roughness=0.22,
        coat=0.70, coat_rough=0.06, tex_n='airframe_n.png', tex_scale=1.0, normal_str=0.6)
    M['gold'] = make_pbr_mat(
        'Livery_Gold', base_col=(0.86, 0.65, 0.28, 1.0), metallic=0.82, roughness=0.24,
        coat=0.35, coat_rough=0.08, tex_n='airframe_n.png', tex_scale=1.0, normal_str=0.4)
    M['chrome'] = make_pbr_mat(
        'Chrome_Polished', base_col=(0.90, 0.92, 0.95, 1.0), metallic=0.96, roughness=0.10)
    M['exhaust'] = make_pbr_mat(
        'Exhaust_Steel', base_col=(0.32, 0.27, 0.24, 1.0), metallic=0.86, roughness=0.36)
    M['rubber'] = make_pbr_mat(
        'DeIce_Rubber', base_col=(0.07, 0.075, 0.085, 1.0), metallic=0.04, roughness=0.62)
    M['dark_metal'] = make_pbr_mat(
        'Intake_Dark', base_col=(0.05, 0.055, 0.065, 1.0), metallic=0.65, roughness=0.45)
    M['mullion'] = make_pbr_mat(
        'Window_Frame', base_col=(0.16, 0.18, 0.21, 1.0), metallic=0.78, roughness=0.26)
    M['glass'] = make_pbr_mat(
        'Cockpit_Glass', base_col=(0.12, 0.20, 0.28, 1.0), metallic=0.10, roughness=0.05,
        coat=0.90, coat_rough=0.03, alpha=0.44, ior=1.52)
    M['cabin_glow'] = make_pbr_mat(
        'Cabin_Window_Glow', base_col=(0.96, 0.80, 0.50, 1.0), metallic=0.08, roughness=0.10,
        emission=(1.0, 0.72, 0.34), emission_strength=0.85)
    M['leather'] = make_pbr_mat(
        'Cockpit_Leather', base_col=(0.82, 0.70, 0.54, 1.0), metallic=0.0, roughness=0.58)
    M['leather_dark'] = make_pbr_mat(
        'Cockpit_Dash', base_col=(0.11, 0.11, 0.13, 1.0), metallic=0.05, roughness=0.52)
    M['avionics'] = make_pbr_mat(
        'Cockpit_Avionics', base_col=(1.0, 1.0, 1.0, 1.0), metallic=0.05, roughness=0.15,
        tex_c='avionics_c.png', emission=(0.42, 0.78, 1.0), emission_strength=0.65)
    M['decal_reg'] = make_pbr_mat(
        'Decal_Reg', base_col=(1.0, 1.0, 1.0, 1.0), metallic=0.15, roughness=0.22,
        coat=0.55, coat_rough=0.08, tex_c='decal_reg_c.png')
    M['tricolore_g'] = make_pbr_mat('Tricolore_G', base_col=(0.10, 0.48, 0.24, 1.0), metallic=0.15, roughness=0.24, coat=0.5)
    M['tricolore_w'] = make_pbr_mat('Tricolore_W', base_col=(0.96, 0.94, 0.90, 1.0), metallic=0.12, roughness=0.22, coat=0.5)
    M['tricolore_r'] = make_pbr_mat('Tricolore_R', base_col=(0.74, 0.12, 0.16, 1.0), metallic=0.15, roughness=0.24, coat=0.5)
    M['prop_blade'] = make_pbr_mat('Prop_Blade', base_col=(0.11, 0.12, 0.14, 1.0), metallic=0.35, roughness=0.32, coat=0.3)
    M['prop_tip'] = make_pbr_mat('Prop_Tip', base_col=(0.95, 0.76, 0.20, 1.0), metallic=0.15, roughness=0.26)
    M['nav_red'] = make_pbr_mat('Nav_Red', base_col=(1.0, 0.18, 0.18, 1.0), roughness=0.12, emission=(1.0, 0.14, 0.10), emission_strength=3.2)
    M['nav_green'] = make_pbr_mat('Nav_Green', base_col=(0.16, 0.95, 0.42, 1.0), roughness=0.12, emission=(0.12, 1.0, 0.44), emission_strength=3.2)
    M['landing'] = make_pbr_mat('Landing_Lamp', base_col=(1.0, 0.96, 0.84, 1.0), roughness=0.08, emission=(1.0, 0.94, 0.78), emission_strength=4.5)
    M['pilot_skin'] = make_pbr_mat('Pilot_Skin', base_col=(0.82, 0.62, 0.48, 1.0), roughness=0.55)
    M['pilot_jacket'] = make_pbr_mat('Pilot_Jacket', base_col=(0.24, 0.15, 0.10, 1.0), roughness=0.55)
    return M


def finalize_obj(name, bm, mats, smooth=True, bevel=0.0, subdiv=0, parent=None):
    mesh = bpy.data.meshes.new(name + '_Mesh')
    if name in ('Wings_Main','Tail_Assembly','Engine_Nacelles','Fuselage_Body'):
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    if smooth:
        mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
    if bevel > 0.0:
        mod = obj.modifiers.new('Bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(32)
    if subdiv > 0:
        mod = obj.modifiers.new('Subsurf', 'SUBSURF')
        mod.levels = subdiv
        mod.render_levels = subdiv
    if parent:
        obj.parent = parent
    return obj


def _naca2412(n_pts=32, thickness=0.135, camber=0.024):
    """Return closed airfoil loop (u in [0..1] chord, z thickness) starting at TE upper -> LE -> TE lower."""
    pts = []
    for i in range(n_pts):
        th = (i / n_pts) * math.tau
        # Cosine spacing clustered near LE and TE
        x = 0.5 * (1.0 + math.cos(th))
        yt = 5.0 * thickness * (
            0.2969 * math.sqrt(max(0.0, x))
            - 0.1260 * x
            - 0.3516 * x * x
            + 0.2843 * x ** 3
            - 0.1015 * x ** 4
        )
        yc = camber * math.sin(math.pi * x)
        z = yc + yt if math.sin(th) >= 0 else yc - yt * 0.85
        pts.append((x, z))
    return pts


def _loft_rings(bm, rings, uv_layer, closed_ring=True, cap_start=True, cap_end=True, mat_fn=None, uv_scale=(1.0, 1.0)):
    """Loft a list of rings [(x,y,z), ...] into clean quads with UVs and optional per-face material assignment."""
    n_rings = len(rings)
    n_seg = len(rings[0])
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(n_rings - 1):
        u0 = (i / max(1, n_rings - 1)) * uv_scale[0]
        u1 = ((i + 1) / max(1, n_rings - 1)) * uv_scale[0]
        r0, r1 = v_rings[i], v_rings[i + 1]
        count = n_seg if closed_ring else n_seg - 1
        for j in range(count):
            jn = (j + 1) % n_seg
            v0 = (j / max(1, n_seg)) * uv_scale[1]
            v1 = ((j + 1) / max(1, n_seg)) * uv_scale[1]
            try:
                f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            except ValueError:
                continue
            if mat_fn:
                f.material_index = mat_fn(i, j, f.calc_center_median())
            for loop, uv in zip(f.loops, ((u0, v0), (u0, v1), (u1, v1), (u1, v0))):
                loop[uv_layer].uv = uv
    if cap_start and len(v_rings[0]) >= 3:
        c = sum((v.co for v in v_rings[0]), Vector()) / len(v_rings[0])
        vc = bm.verts.new(c)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            try:
                f = bm.faces.new((v_rings[0][jn], v_rings[0][j], vc))
                if mat_fn:
                    f.material_index = mat_fn(0, j, f.calc_center_median())
            except ValueError:
                pass
    if cap_end and len(v_rings[-1]) >= 3:
        c = sum((v.co for v in v_rings[-1]), Vector()) / len(v_rings[-1])
        vc = bm.verts.new(c)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            try:
                f = bm.faces.new((v_rings[-1][j], v_rings[-1][jn], vc))
                if mat_fn:
                    f.material_index = mat_fn(n_rings - 1, j, f.calc_center_median())
            except ValueError:
                pass


def build_fuselage(M, root):
    """Multi-section sculpted Italian executive fuselage with stepped windscreen brow, flattened belly & flush livery."""
    # Station spec: (y_pos, half_width, z_bottom, z_top, crown_roundness)
    stations = [
        ( 2.58, 0.015, -0.09, -0.05, 0.50),
        ( 2.52, 0.085, -0.14,  0.00, 0.50),
        ( 2.40, 0.165, -0.20,  0.06, 0.50),
        ( 2.22, 0.245, -0.26,  0.11, 0.50),
        ( 1.98, 0.315, -0.31,  0.16, 0.52),
        ( 1.72, 0.365, -0.35,  0.20, 0.54),
        ( 1.50, 0.395, -0.37,  0.23, 0.55),  # windscreen base
        ( 1.32, 0.425, -0.38,  0.34, 0.56),  # windscreen slope
        ( 1.12, 0.448, -0.39,  0.46, 0.58),  # windscreen brow
        ( 0.90, 0.462, -0.40,  0.52, 0.60),  # cabin front
        ( 0.55, 0.468, -0.40,  0.54, 0.60),
        ( 0.15, 0.468, -0.40,  0.54, 0.60),  # mid cabin
        (-0.25, 0.462, -0.39,  0.53, 0.60),
        (-0.65, 0.442, -0.37,  0.50, 0.58),  # aft cabin
        (-1.05, 0.395, -0.32,  0.45, 0.56),
        (-1.45, 0.330, -0.24,  0.39, 0.54),
        (-1.82, 0.250, -0.15,  0.33, 0.52),
        (-2.15, 0.165, -0.05,  0.27, 0.50),
        (-2.42, 0.085,  0.04,  0.22, 0.50),
        (-2.62, 0.025,  0.10,  0.18, 0.50),
    ]
    n_seg = 40
    rings = []
    for y, hw, zb, zt, cr in stations:
        zc = 0.5 * (zb + zt)
        hz = 0.5 * (zt - zb)
        ring = []
        for j in range(n_seg):
            ang = (j / n_seg) * math.tau
            ca = math.cos(ang)
            sa = math.sin(ang)
            # Superellipse cross-section: gently flattened pressurized cabin floor & sleek curved flanks
            exp_x = 0.92 if sa < 0 else 0.96
            exp_z = 0.86 if sa < 0 else 0.96
            sx = math.copysign(abs(ca) ** exp_x, ca)
            sz = math.copysign(abs(sa) ** exp_z, sa)
            # Slight cockpit waist cinch around windscreen
            if 0.95 < y < 1.55 and sa > 0.25:
                sx *= 0.92
            ring.append((sx * hw, y, zc + sz * hz))
        rings.append(ring)

    mats = [M['pearl'], M['belly'], M['burgundy'], M['gold'], M['rubber'], M['glass'], M['mullion']]

    def mat_fn(i, j, c):
        y = c.y
        z = c.z
        # Nose anti-glare radome tip
        if y > 2.34:
            return 4
        # Recessed curved panoramic cockpit windscreen zone (transparent glass!)
        if 0.98 < y < 1.50 and z > 0.21 and abs(c.x) < 0.38:
            # Thin center & side mullions
            if abs(c.x) < 0.022 or abs(abs(c.x) - 0.26) < 0.022 or y > 1.46 or y < 1.03:
                return 6
            return 5
        # Sweeping Venetian burgundy & champagne gold cheatline rising gracefully toward the tail
        sweep_z = -0.10 + max(0.0, (-0.55 - y) * 0.14)
        if y < 2.25 and abs(z - (sweep_z + 0.075)) < 0.024:
            return 3  # Gold pinstripe
        if y < 2.30 and (sweep_z - 0.085) < z < (sweep_z + 0.052):
            return 2  # Venetian Burgundy main stripe
        if z < sweep_z - 0.085:
            return 1  # Brushed silver-titanium lower belly
        return 0  # Italian Pearl Ivory

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    _loft_rings(bm, rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=mat_fn, uv_scale=(2.2, 1.0))

    # Wing-root Karman aerodynamic fillets (blends wing into fuselage belly cleanly)
    for side in (-1, 1):
        f_rings = []
        for k in range(10):
            t = k / 9.0
            y = 0.72 - t * 1.38
            bulge = math.sin(t * math.pi)
            rx = 0.08 + bulge * 0.15
            rz = 0.06 + bulge * 0.11
            ring = []
            for j in range(12):
                a = (j / 12.0) * math.tau
                x = side * (0.37 + max(-0.04, math.cos(a)) * rx)
                z = -0.18 + math.sin(a) * rz
                ring.append((x, y, z))
            f_rings.append(ring)
        _loft_rings(bm, f_rings, uv, closed_ring=True, cap_start=True, cap_end=True,
                    mat_fn=lambda i, j, c: 1 if c.z < -0.19 else 2 if c.z < -0.11 else 0)

    # Ventral aerodynamic fin / strake under aft tailcone
    vb = bmesh.ops.create_cube(bm, size=1.0)['verts']
    for v in vb:
        x0, y0, z0 = v.co.x, v.co.y, v.co.z
        y = -1.65 + (y0 + 0.5) * -0.82
        t = (y0 + 0.5)
        depth = 0.14 * math.sin(max(0.05, min(0.95, t)) * math.pi)
        v.co = Vector((x0 * 0.028 * (1.0 - 0.5 * (0.5 - z0)), y, -0.02 + t * 0.11 - (0.5 - z0) * depth))
    for f in bm.faces:
        if f.calc_center_median().y < -1.55 and f.calc_center_median().z < -0.02:
            f.material_index = 2

    obj = finalize_obj('Fuselage_Body', bm, mats, smooth=True, subdiv=1, parent=root)

    # Flush contoured registration plates ('I-GIOIA') on both aft fuselage flanks
    bm_reg = bmesh.new()
    uv_reg = bm_reg.loops.layers.uv.new('UVMap')
    for side in (-1, 1):
        # 5x2 curved strip hugging fuselage surface between y=-0.72 and y=-1.52
        y_vals = [-0.72, -0.92, -1.12, -1.32, -1.52]
        z_vals = [0.06, 0.24]
        grid_v = []
        for yi, y in enumerate(y_vals):
            # Approximate fuselage half-width & center at y
            f_t = (-0.65 - y) / 0.80
            hw = 0.442 * (1.0 - f_t) + 0.330 * f_t
            zc = 0.065 * (1.0 - f_t) + 0.075 * f_t
            hz = 0.435 * (1.0 - f_t) + 0.315 * f_t
            col = []
            for zi, z in enumerate(z_vals):
                sz = max(-0.85, min(0.85, (z - zc) / max(0.1, hz)))
                x_surf = hw * math.sqrt(max(0.05, 1.0 - sz * sz)) + 0.008
                col.append(bm_reg.verts.new((side * x_surf, y, z)))
            grid_v.append(col)
        for yi in range(len(y_vals) - 1):
            u0 = yi / (len(y_vals) - 1)
            u1 = (yi + 1) / (len(y_vals) - 1)
            if side < 0:
                u0, u1 = 1.0 - u0, 1.0 - u1
                quad = (grid_v[yi][0], grid_v[yi + 1][0], grid_v[yi + 1][1], grid_v[yi][1])
            else:
                quad = (grid_v[yi + 1][0], grid_v[yi][0], grid_v[yi][1], grid_v[yi + 1][1])
            f = bm_reg.faces.new(quad)
            uvs = ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)) if side < 0 else ((u1, 0.0), (u0, 0.0), (u0, 1.0), (u1, 1.0))
            for loop, uvp in zip(f.loops, uvs):
                loop[uv_reg].uv = uvp
    finalize_obj('Fuselage_RegDecal', bm_reg, [M['decal_reg']], smooth=True, parent=root)

    # Framed oval executive cabin windows (4 per side) with beveled metallic bezels + warm glowing glass
    bm_win = bmesh.new()
    bm_win.loops.layers.uv.new('UVMap')
    win_ys = [0.64, 0.22, -0.20, -0.60]
    for side in (-1, 1):
        for wy in win_ys:
            hw = 0.468 if wy > -0.25 else 0.445
            wz = 0.16
            rx, rz = 0.135, 0.098
            n = 20
            # Outer brushed-metal bezel + inner glowing window pane
            outer_b, outer_f, inner_f = [], [], []
            for k in range(n):
                a = (k / n) * math.tau
                dy = math.cos(a) * rx
                dz = math.sin(a) * rz
                x_s = side * (hw * math.sqrt(max(0.1, 1.0 - ((wz + dz - 0.07) / 0.47) ** 2)))
                outer_b.append(bm_win.verts.new((x_s - side * 0.015, wy + dy * 1.14, wz + dz * 1.16)))
                outer_f.append(bm_win.verts.new((x_s + side * 0.012, wy + dy * 1.10, wz + dz * 1.12)))
                inner_f.append(bm_win.verts.new((x_s + side * 0.006, wy + dy * 0.92, wz + dz * 0.92)))
            for k in range(n):
                kn = (k + 1) % n
                pair1 = (outer_b[k], outer_b[kn], outer_f[kn], outer_f[k]) if side > 0 else (outer_b[kn], outer_b[k], outer_f[k], outer_f[kn])
                pair2 = (outer_f[k], outer_f[kn], inner_f[kn], inner_f[k]) if side > 0 else (outer_f[kn], outer_f[k], inner_f[k], inner_f[kn])
                f1 = bm_win.faces.new(pair1); f1.material_index = 0
                f2 = bm_win.faces.new(pair2); f2.material_index = 0
            vc = bm_win.verts.new((side * (hw * 0.985), wy, wz))
            for k in range(n):
                kn = (k + 1) % n
                tri = (inner_f[k], inner_f[kn], vc) if side > 0 else (inner_f[kn], inner_f[k], vc)
                fg = bm_win.faces.new(tri); fg.material_index = 1
    finalize_obj('Cabin_Windows', bm_win, [M['mullion'], M['cabin_glow']], smooth=True, parent=root)
    return obj


def build_cockpit_interior(M, root):
    """Detailed cockpit interior visible through the transparent curved canopy: seats, pilots, yokes & glowing avionics."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    mats = [M['leather_dark'], M['leather'], M['avionics'], M['chrome'], M['pilot_jacket'], M['pilot_skin'], M['rubber']]

    def add_box(cx, cy, cz, sx, sy, sz, mat_i, rot_x=0.0):
        res = bmesh.ops.create_cube(bm, size=1.0)
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_x, 4, 'X') @ Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.transform(bm, matrix=mat, verts=res['verts'])
        for v in res['verts']:
            for f in v.link_faces:
                f.material_index = mat_i
        return res['verts']

    def add_cyl(cx, cy, cz, r, h, mat_i, seg=12, rot_x=0.0):
        res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=h)
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_x, 4, 'X')
        bmesh.ops.transform(bm, matrix=mat, verts=res['verts'])
        for v in res['verts']:
            for f in v.link_faces:
                f.material_index = mat_i

    # Cockpit floor & center throttle console
    add_box(0.0, 0.75, -0.10, 0.72, 1.15, 0.05, 0)
    add_box(0.0, 0.98, 0.04, 0.14, 0.62, 0.24, 0)
    # 6 metallic throttle / prop / mixture levers on center pedestal
    for lx in (-0.045, -0.025, 0.0, 0.02, 0.042):
        add_cyl(lx, 1.12, 0.19, 0.006, 0.10, 3, 8, rot_x=-0.35)
        add_cyl(lx, 1.14, 0.24, 0.013, 0.02, 6, 8)

    # Instrument glareshield & glowing Garmin glass cockpit display (tucked cleanly inside fuselage crown)
    add_box(0.0, 1.24, 0.16, 0.64, 0.20, 0.16, 0)
    add_box(0.0, 1.25, 0.24, 0.66, 0.24, 0.030, 0, rot_x=0.10)
    # Avionics glowing screen facing rearward (-Y) toward pilots & chase camera
    v0 = bm.verts.new((-0.28, 1.13, 0.10))
    v1 = bm.verts.new(( 0.28, 1.13, 0.10))
    v2 = bm.verts.new(( 0.28, 1.15, 0.22))
    v3 = bm.verts.new((-0.28, 1.15, 0.22))
    f_av = bm.faces.new((v1, v0, v3, v2))
    f_av.material_index = 2
    for loop, uvp in zip(f_av.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = uvp

    # Dual leather pilot seats + headrests + dual control yokes + stylized aviator silhouettes
    for sx in (-0.185, 0.185):
        # Seat cushion & sculpted backrest + headrest
        add_box(sx, 0.78, -0.04, 0.23, 0.26, 0.07, 1)
        add_box(sx, 0.65, 0.12, 0.22, 0.07, 0.28, 1, rot_x=-0.16)
        add_box(sx, 0.61, 0.30, 0.14, 0.055, 0.095, 1, rot_x=-0.12)
        # Control yoke shaft & twin horns
        add_cyl(sx, 1.04, 0.14, 0.011, 0.22, 3, 8, rot_x=math.pi / 2)
        add_box(sx, 0.93, 0.13, 0.17, 0.022, 0.024, 6)
        add_box(sx - 0.078, 0.93, 0.18, 0.022, 0.022, 0.10, 6)
        add_box(sx + 0.078, 0.93, 0.18, 0.022, 0.022, 0.10, 6)
        # Pilot torso, head & aviation headset (left pilot only, co-pilot seat clean luxury leather!)
        if sx < 0:
            add_box(sx, 0.72, 0.16, 0.19, 0.13, 0.24, 4)
            res = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.078)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((sx, 0.73, 0.34)), verts=res['verts'])
            for v in res['verts']:
                for f in v.link_faces:
                    f.material_index = 5
            # Headset band & ear cups
            for ex in (-0.078, 0.078):
                add_cyl(sx + ex, 0.73, 0.34, 0.026, 0.022, 6, 10)

    # Rear passenger club seats (visible slightly behind)
    for sx in (-0.185, 0.185):
        add_box(sx, 0.12, -0.02, 0.24, 0.28, 0.08, 1)
        add_box(sx, -0.02, 0.16, 0.23, 0.08, 0.34, 1, rot_x=-0.16)

    return finalize_obj('Cockpit_Interior', bm, mats, smooth=True, bevel=0.006, parent=root)


def build_wings(M, root):
    """True NACA 2412 swept tapered wings, blended burgundy winglets, recessed flap/aileron seams, flap-track fairings & lights."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    mats = [M['wing'], M['rubber'], M['burgundy'], M['gold'], M['chrome'], M['nav_red'], M['nav_green'], M['landing']]

    prof = _naca2412(52, thickness=0.135, camber=0.024)
    n_span = 48

    for side in (-1, 1):
        rings = []
        for s in range(n_span + 1):
            f = s / n_span
            x = side * (0.34 + f * 2.50)
            chord = 1.04 * (1.0 - f * 0.54)
            le_y = 0.56 - f * 0.44  # aerodynamic leading-edge sweep back
            z_base = -0.14 + f * 0.21  # graceful 4.8 deg dihedral
            twist = math.radians(-2.2 * f)  # aerodynamic washout
            ct, st = math.cos(twist), math.sin(twist)
            ring = []
            for px, pz in prof:
                # px=0 is LE (+Y), px=1 is TE (-Y)
                lx = (0.30 - px) * chord
                lz = pz * chord * (1.0 - f * 0.15)
                ry = le_y + (lx - 0.30 * chord) * ct - lz * st
                rz = z_base + (lx - 0.30 * chord) * st + lz * ct
                ring.append((x, ry, rz))
            rings.append(ring)

        # Mirror winding cleanly so normals face outward on both port & starboard
        if side < 0:
            rings = [list(reversed(r)) for r in rings]

        def wing_mat(i, j, c, s_sign=side):
            f = (i + .5) / n_span
            chord = 1.04 * (1.0 - f * 0.54)
            le_y = 0.56 - f * 0.44
            te_y = le_y - chord
            z_mid = -0.14 + f * 0.21
            # Black rubber leading-edge de-icing boot outboard of nacelles
            if f > 0.36 and f < 0.94 and c.y > le_y - 0.085:
                return 1
            # Charcoal non-skid wing-walk pad near inboard wing root (iconic rear-view aviation detail!)
            if 0.03 < f < 0.24 and c.z > z_mid + 0.01 and (te_y + 0.14) < c.y < (le_y - 0.24):
                return 1
            # A continuous swept ribbon, wider towards the tip. Use normalised chord so both wings match.
            chord_pos = (le_y - c.y) / chord
            if f > .91:
                return 2
            if f > .87:
                return 3
            if .405 < f < .84:
                sweep = .58 - .55 * (f - .41)
                if sweep < chord_pos < sweep + .205:
                    return 2
                if sweep + .231 < chord_pos < sweep + .30:
                    return 3
            return 0

        _loft_rings(bm, rings, uv, closed_ring=True, cap_start=True, cap_end=False, mat_fn=wing_mat, uv_scale=(1.8, 1.0))

        # Blended upturned scimitar winglet flowing smoothly from wingtip (f=1.0)
        wl_rings = []
        base_x = side * (0.34 + 2.50)
        base_le = 0.56 - 0.44
        base_c = 1.04 * 0.46
        base_z = -0.14 + 0.21
        for k in range(9):
            t = k / 8.0
            ang = t * math.radians(78.0)
            r_curve = 0.22
            # Curve smoothly outward then upward
            x_off = side * (math.sin(ang) * r_curve + t * 0.08)
            z_off = (1.0 - math.cos(ang)) * r_curve + t * 0.26
            c_w = base_c * (1.0 - t * 0.62)
            le_w = base_le - t * 0.24
            ring = []
            for px, pz in prof:
                loc_y = le_w - px * c_w
                thick = pz * c_w * 0.80
                # Rotate thickness vector perpendicular to winglet curve
                nx = -side * math.sin(ang)
                nz = math.cos(ang)
                ring.append((base_x + x_off + nx * thick, loc_y, base_z + z_off + nz * thick))
            if side < 0:
                ring.reverse()
            wl_rings.append(ring)

        _loft_rings(bm, wl_rings, uv, closed_ring=True, cap_start=False, cap_end=True,
                    mat_fn=lambda i, j, c: 3 if i == 1 else 2)

        # Separate beveled Fowler flap & Aileron control-surface trailing strips (crisp mechanical separation!)
        for f0, f1, is_flap in ((0.14, 0.52, True), (0.56, 0.92, False)):
            c_rings = []
            for s in (0, 1):
                f = f0 if s == 0 else f1
                x = side * (0.34 + f * 2.50)
                chord = 1.04 * (1.0 - f * 0.54)
                le_y = 0.56 - f * 0.44
                te_y = le_y - chord
                z_base = -0.14 + f * 0.21
                hinge_y = te_y + chord * (0.24 if is_flap else 0.20)
                # Slight recessed seam gap & crisp beveled flap profile
                dz_drop = -0.012 if is_flap else 0.0
                ring = [
                    (x, hinge_y, z_base + 0.022),
                    (x, te_y - 0.015, z_base + dz_drop + 0.005),
                    (x, te_y - 0.015, z_base + dz_drop - 0.005),
                    (x, hinge_y, z_base - 0.018),
                ]
                if side < 0:
                    ring.reverse()
                c_rings.append(ring)
            _loft_rings(bm, c_rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=lambda i, j, c: 0)

        # 3 streamlined under-wing flap-track canoe fairings per wing (HUGE realism detail from rear chase view!)
        for f_ft in (0.22, 0.42, 0.62):
            fx = side * (0.34 + f_ft * 2.50)
            chord = 1.04 * (1.0 - f_ft * 0.54)
            le_y = 0.56 - f_ft * 0.44
            te_y = le_y - chord
            fz = -0.14 + f_ft * 0.21 - 0.048
            res = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
            mat = Matrix.Translation((fx, te_y + 0.05, fz)) @ Matrix.Diagonal((0.022, 0.16, 0.024, 1.0))
            bmesh.ops.transform(bm, matrix=mat, verts=res['verts'])
            for v in res['verts']:
                for fc in v.link_faces:
                    fc.material_index = 2 if f_ft < 0.5 else 0

        # Chrome wingtip navigation light housing + glowing port-red / starboard-green lens
        nx = side * (0.34 + 2.58)
        ny = base_le - 0.05
        nz = base_z + 0.06
        res = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((nx, ny, nz)) @ Matrix.Diagonal((0.042, 0.085, 0.036, 1.0)), verts=res['verts'])
        for v in res['verts']:
            for fc in v.link_faces:
                fc.material_index = (5 if side < 0 else 6) if fc.calc_center_median().y > ny - 0.01 else 4

        # Recessed chrome dual landing/taxi lamps at wing root leading edge
        for lx_off in (0.58, 0.72):
            f_l = (lx_off - 0.34) / 2.50
            ly = 0.56 - f_l * 0.44 + 0.005
            lz = -0.14 + f_l * 0.21
            res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.042, radius2=0.034, depth=0.045)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((side * lx_off, ly, lz)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=res['verts'])
            for v in res['verts']:
                for fc in v.link_faces:
                    fc.material_index = 7 if fc.calc_center_median().y > ly + 0.012 else 4

        # 3 slender static-discharge wicks on outer trailing edge
        for f_sw in (0.72, 0.82, 0.91):
            sx = side * (0.34 + f_sw * 2.50)
            chord = 1.04 * (1.0 - f_sw * 0.54)
            te_y = 0.56 - f_sw * 0.44 - chord
            sz = -0.14 + f_sw * 0.21
            res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.005, radius2=0.002, depth=0.14)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((sx, te_y - 0.065, sz)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), verts=res['verts'])
            for v in res['verts']:
                for fc in v.link_faces:
                    fc.material_index = 1

    return finalize_obj('Wings_Main', bm, mats, smooth=True, parent=root)


def build_nacelles(M, root):
    """Detailed twin under-wing engine nacelles with cooling intakes, louvers, chin scoop, twin exhausts & sleek tailcones."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    mats = [M['pearl'], M['burgundy'], M['gold'], M['dark_metal'], M['exhaust'], M['chrome']]

    # Nacelle station profile: (y_rel, rx, rz_bot, rz_top) centered at (x=±1.14, y=+0.34, z=-0.04)
    stations = [
        ( 0.82, 0.115, -0.11,  0.11),  # front spinner flange
        ( 0.78, 0.168, -0.15,  0.15),
        ( 0.66, 0.215, -0.19,  0.19),
        ( 0.42, 0.232, -0.20,  0.21),  # main engine bay
        ( 0.08, 0.225, -0.19,  0.20),
        (-0.30, 0.195, -0.16,  0.17),
        (-0.68, 0.140, -0.11,  0.12),
        (-0.98, 0.075, -0.06,  0.07),
        (-1.18, 0.022, -0.015, 0.025), # aerodynamic aft tailcone
    ]
    n_seg = 24
    for side in (-1, 1):
        cx, cy, cz = side * 1.14, 0.34, -0.04
        rings = []
        for yr, rx, zb, zt in stations:
            zc = 0.5 * (zb + zt)
            hz = 0.5 * (zt - zb)
            ring = []
            for j in range(n_seg):
                a = (j / n_seg) * math.tau
                ring.append((cx + math.cos(a) * rx, cy + yr, cz + zc + math.sin(a) * hz))
            rings.append(ring)

        def nac_mat(i, j, c, z0=cz):
            if i <= 1:
                return 1
            if i == 2 and abs(c.x - cx) < .055 and c.z > z0:
                return 2
            if abs(c.z - (z0 + 0.05)) < 0.020:
                return 2  # Gold pinstripe
            if (z0 - 0.055) < c.z < (z0 + 0.032):
                return 1  # Burgundy cowl band
            return 0

        _loft_rings(bm, rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=nac_mat, uv_scale=(1.2, 1.0))

        # Twin recessed front cooling air intakes flanking the spinner
        for ix in (-0.115, 0.115):
            res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.058, radius2=0.048, depth=0.07)
            bmesh.ops.transform(bm, matrix=Matrix.Translation((cx + ix, cy + 0.77, cz + 0.01)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((0.75, 1.15, 1.0, 1.0)), verts=res['verts'])
            for v in res['verts']:
                for fc in v.link_faces:
                    fc.material_index = 3

        # Lower chin oil-cooler intake scoop
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((cx, cy + 0.54, cz - 0.21)) @ Matrix.Diagonal((0.12, 0.34, 0.075, 1.0)), verts=res['verts'])
        for v in res['verts']:
            for fc in v.link_faces:
                fc.material_index = 3 if fc.calc_center_median().y > cy + 0.68 else 1

        # Twin angled heat-tinted exhaust stacks on both lower sides of each nacelle
        for ex_s in (-1, 1):
            for ey_off in (0.28, 0.14):
                res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10, radius1=0.022, radius2=0.018, depth=0.16)
                mat = (Matrix.Translation((cx + ex_s * 0.205, cy + ey_off, cz - 0.13))
                       @ Matrix.Rotation(math.radians(38), 4, 'X')
                       @ Matrix.Rotation(ex_s * math.radians(-26), 4, 'Z'))
                bmesh.ops.transform(bm, matrix=mat, verts=res['verts'])
                for v in res['verts']:
                    for fc in v.link_faces:
                        fc.material_index = 4

        # Cowl cooling gill louvers along flanks
        for g_side in (-1, 1):
            for k in range(3):
                res = bmesh.ops.create_cube(bm, size=1.0)
                bmesh.ops.transform(bm, matrix=Matrix.Translation((cx + g_side * 0.228, cy + 0.08 - k * 0.085, cz - 0.03)) @ Matrix.Diagonal((0.014, 0.042, 0.10, 1.0)), verts=res['verts'])
                for v in res['verts']:
                    for fc in v.link_faces:
                        fc.material_index = 3

    return finalize_obj('Engine_Nacelles', bm, mats, smooth=True, parent=root)


def build_tail(M, root):
    """Swept airfoil horizontal stabilizer + elevators, sculpted vertical fin + dorsal fillet + rudder + Italian tricolore."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    mats = [M['wing'], M['burgundy'], M['gold'], M['rubber'], M['tricolore_g'], M['tricolore_w'], M['tricolore_r'], M['chrome']]

    prof = _naca2412(22, thickness=0.11, camber=0.0)

    # 1. Swept Horizontal Stabilizer (both sides, subtle 5 deg dihedral)
    for side in (-1, 1):
        h_rings = []
        for s in range(9):
            f = s / 8.0
            x = side * (0.08 + f * 1.04)
            chord = 0.64 * (1.0 - f * 0.46)
            le_y = -1.96 - f * 0.34
            z_b = 0.18 + f * 0.085
            ring = []
            for px, pz in prof:
                ring.append((x, le_y - px * chord, z_b + pz * chord))
            if side < 0:
                ring.reverse()
            h_rings.append(ring)

        def h_mat(i, j, c):
            f = i / 8.0
            chord = 0.64 * (1.0 - f * 0.46)
            le_y = -1.96 - f * 0.34
            te_y = le_y - chord
            if f > 0.12 and f < 0.94 and c.y > le_y - 0.055:
                return 3  # Black de-ice boot
            if f > 0.69:
                return 1  # Burgundy tip cap
            if 0.15 < f < 0.86 and abs(c.y - (te_y + chord * 0.28)) < 0.025:
                return 2  # Crisp champagne-gold accent along elevator hinge
            return 0

        _loft_rings(bm, h_rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=h_mat)

        # Separate beveled Elevator control surface behind horizontal stabilizer
        e_rings = []
        for f in (0.12, 0.94):
            x = side * (0.08 + f * 1.04)
            chord = 0.64 * (1.0 - f * 0.46)
            te_y = -1.96 - f * 0.34 - chord
            z_b = 0.18 + f * 0.085
            ring = [
                (x, te_y + chord * 0.25, z_b + 0.015),
                (x, te_y - 0.014, z_b + 0.004),
                (x, te_y - 0.014, z_b - 0.004),
                (x, te_y + chord * 0.25, z_b - 0.015),
            ]
            if side < 0:
                ring.reverse()
            e_rings.append(ring)
        _loft_rings(bm, e_rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=lambda i, j, c: 0)

    # 2. Sculpted Swept Vertical Tail Fin with curved dorsal strake fillet
    v_specs = [
        # (z, le_y, te_y, half_thick)
        (0.24, -0.95, -2.54, 0.075),  # long dorsal strake fillet blending smoothly into fuselage spine
        (0.38, -1.42, -2.56, 0.066),
        (0.56, -1.70, -2.58, 0.056),
        (0.80, -1.94, -2.60, 0.046),
        (1.06, -2.14, -2.62, 0.036),
        (1.28, -2.28, -2.63, 0.026),
        (1.38, -2.36, -2.61, 0.014),  # sculpted fin tip fairing
    ]
    v_rings = []
    for z, ley, tey, ht in v_specs:
        chord = ley - tey
        ring = []
        for px, pz in prof:
            ring.append((pz * (ht / 0.055), ley - px * chord, z))
        v_rings.append(ring)

    def v_mat(i, j, c):
        # Sweeping Italian pearl + Venetian burgundy + champagne gold livery + crisp Italian tricolore tail flash!
        if c.z > 0.96 and c.z < 1.14 and -2.42 < c.y < -2.18:
            if c.y > -2.26:
                return 4  # Green
            elif c.y > -2.34:
                return 5  # White
            return 6      # Red
        if c.z > 0.62 and abs((c.z - 0.72) - (-c.y - 1.80) * 0.62) < 0.055:
            return 2  # Swept Champagne Gold band
        if c.z > 0.36:
            return 1  # Venetian Burgundy main fin
        return 0

    _loft_rings(bm, v_rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=v_mat)

    # Separate beveled Rudder panel + top strobe fairing
    r_rings = []
    for z, tey in ((0.28, -2.55), (1.30, -2.63)):
        ring = [
            ( 0.024, tey + 0.16, z),
            ( 0.005, tey - 0.04, z),
            (-0.005, tey - 0.04, z),
            (-0.024, tey + 0.16, z),
        ]
        r_rings.append(ring)
    _loft_rings(bm, r_rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=lambda i, j, c: 1)

    return finalize_obj('Tail_Assembly', bm, mats, smooth=True, parent=root)


def build_aviation_details(M, root):
    """Scale aviation details: dorsal VHF blade antenna, GPS dome, VOR towel-bar antennas, pitot tubes & door handle."""
    bm = bmesh.new()
    bm.loops.layers.uv.new('UVMap')
    mats = [M['pearl'], M['chrome'], M['rubber'], M['burgundy']]

    def add_box(pos, scale, mat_i, rot=(0, 0, 0)):
        res = bmesh.ops.create_cube(bm, size=1.0)
        m = (Matrix.Translation(pos)
             @ Matrix.Rotation(rot[2], 4, 'Z')
             @ Matrix.Rotation(rot[1], 4, 'Y')
             @ Matrix.Rotation(rot[0], 4, 'X')
             @ Matrix.Diagonal((*scale, 1.0)))
        bmesh.ops.transform(bm, matrix=m, verts=res['verts'])
        for v in res['verts']:
            for fc in v.link_faces:
                fc.material_index = mat_i

    # Dorsal swept VHF shark-fin antenna
    add_box((0.0, -0.52, 0.57), (0.016, 0.18, 0.16), 0, rot=(math.radians(-26), 0, 0))
    # Teardrop GPS antenna dome on cabin crown
    res = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((0.0, 0.42, 0.545)) @ Matrix.Diagonal((0.055, 0.09, 0.028, 1.0)), verts=res['verts'])
    for v in res['verts']:
        for fc in v.link_faces:
            fc.material_index = 0

    # Twin swept VOR V-antennas on upper vertical tail fin
    for side in (-1, 1):
        add_box((side * 0.14, -2.35, 1.18), (0.28, 0.012, 0.012), 1, rot=(0, side * math.radians(-18), side * math.radians(-28)))

    # Dual chrome nose pitot tubes
    for side in (-1, 1):
        add_box((side * 0.25, 2.15, -0.10), (0.045, 0.012, 0.012), 1)
        add_box((side * 0.275, 2.22, -0.10), (0.010, 0.15, 0.010), 1)

    # Belly VHF blade antenna + boarding step
    add_box((0.0, -0.78, -0.40), (0.014, 0.15, 0.14), 2, rot=(math.radians(24), 0, 0))
    add_box((-0.34, -0.52, -0.34), (0.12, 0.04, 0.014), 1)

    return finalize_obj('Airframe_Details', bm, mats, smooth=True, parent=root)


def build_propeller(name, center_xyz, spin_sign, M, root):
    """Separate pivot-centered 3-blade variable-pitch propeller with chrome paraboloid spinner & twisted airfoil blades."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    mats = [M['chrome'], M['prop_blade'], M['prop_tip'], M['dark_metal']]

    # 1. Parabolic polished chrome spinner cone (pointing along +Y)
    sp_stations = [
        ( 0.28, 0.004),
        ( 0.24, 0.036),
        ( 0.17, 0.072),
        ( 0.08, 0.102),
        (-0.02, 0.118),
        (-0.06, 0.118),
    ]
    n_seg = 24
    sp_rings = []
    for y, r in sp_stations:
        sp_rings.append([(math.cos(j / n_seg * math.tau) * r, y, math.sin(j / n_seg * math.tau) * r) for j in range(n_seg)])
    _loft_rings(bm, sp_rings, uv, closed_ring=True, cap_start=True, cap_end=True, mat_fn=lambda i, j, c: 0)

    # 2. Three sculpted twisted NACA airfoil blades radiating at 120 deg intervals around Y axis
    blade_prof = _naca2412(14, thickness=0.14, camber=0.02)
    for b_idx in range(3):
        ang0 = b_idx * (math.tau / 3.0)
        rot_y = Matrix.Rotation(ang0, 4, 'Y')
        b_rings = []
        for s in range(9):
            f = s / 8.0
            rad = 0.08 + f * 0.44  # total prop radius = 0.52 m
            chord = 0.036 + math.sin(max(0.15, min(0.95, f)) * math.pi) * 0.056
            if f > 0.85:
                chord *= (1.0 - (f - 0.85) * 2.2)
            pitch = spin_sign * math.radians(38.0 - f * 22.0)  # realistic aerodynamic twist
            cp, sp = math.cos(pitch), math.sin(pitch)
            ring = []
            for px, pz in blade_prof:
                lx = (px - 0.40) * chord
                ly = pz * chord * (1.8 - f * 0.9)
                rx = lx * cp - ly * sp
                ry = lx * sp + ly * cp
                p_loc = rot_y @ Vector((rx, ry + 0.03, rad))
                ring.append((p_loc.x, p_loc.y, p_loc.z))
            b_rings.append(ring)

        _loft_rings(bm, b_rings, uv, closed_ring=True, cap_start=True, cap_end=True,
                    mat_fn=lambda i, j, c: 3 if i == 0 else (2 if i >= 7 else 1))

    obj = finalize_obj(name, bm, mats, smooth=True, parent=root)
    obj.location = center_xyz
    return obj


def main():
    clear_scene()
    M = build_materials()

    root = bpy.data.objects.new('Aircraft_Root', None)
    bpy.context.collection.objects.link(root)

    build_fuselage(M, root)
    build_cockpit_interior(M, root)
    build_wings(M, root)
    build_nacelles(M, root)
    build_tail(M, root)
    build_aviation_details(M, root)

    # Twin counter-rotating 3-blade propellers pivoted at nacelle spinner flanges
    build_propeller('Prop_L', (-1.14, 1.18, -0.04),  1.0, M, root)
    build_propeller('Prop_R', ( 1.14, 1.18, -0.04), -1.0, M, root)

    # Export clean PBR GLB (export_yup=True maps Blender +Y -> Three.js -Z nose, +Z -> +Y up!)
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format='GLB',
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_tangents=False,
        export_texcoords=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_draco_mesh_compression_enable=False,
    )
    print(f'Exported 10/10 aircraft GLB to {OUT_GLB} ({os.path.getsize(OUT_GLB) / 1024:.1f} KB)')


if __name__ == '__main__':
    main()
