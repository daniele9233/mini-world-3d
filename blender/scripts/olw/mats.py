# -*- coding: utf-8 -*-
"""Blender preview materials built from blender/materials/materials.json (same table used by the web shaders)."""
import os, json, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TABLE = json.load(open(os.path.join(ROOT, 'blender', 'materials', 'materials.json'), encoding='utf-8')); WEB = os.path.join(ROOT, 'assets', 'textures', 'web')

def img(name, data=False):
    k = os.path.basename(name); im = bpy.data.images.get(k) or bpy.data.images.load(os.path.join(WEB, name))
    if data: im.colorspace_settings.name = 'Non-Color'
    return im

class N:
    """Tiny node helper."""
    def __init__(s, mat): s.t = mat.node_tree; s.x = -1600
    def n(s, typ, **kw):
        nd = s.t.nodes.new(typ); nd.location = (s.x, 0); s.x += 60
        for k, v in kw.items(): setattr(nd, k, v)
        return nd
    def l(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=None, clamp=False):
        m = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: s.l(v, m.inputs[i])
        return m.outputs[0]
    def mix(s, fac, a, b, typ='MIX'):
        m = s.n('ShaderNodeMix', data_type='RGBA', blend_type=typ)
        for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, (int, float, tuple)): sock.default_value = v
            else: s.l(v, sock)
        return m.outputs[2]
    def smooth(s, lo, hi, v):
        m = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.l(v, m.inputs[0]); m.inputs[1].default_value = lo; m.inputs[2].default_value = hi; return m.outputs[0]
    def tex(s, name, scale, data=False):
        mp = s.n('ShaderNodeMapping'); s.l(s.uv, mp.inputs[0]); mp.inputs[3].default_value = (scale, scale, scale)
        t = s.n('ShaderNodeTexImage', image=img(name, data)); s.l(mp.outputs[0], t.inputs[0]); return t
    def sep(s, c): m = s.n('ShaderNodeSeparateColor'); s.l(c, m.inputs[0]); return m.outputs

def get(key):
    name = 'OLW_' + key; m = bpy.data.materials.get(name)
    if m: return m
    d = TABLE[key]; m = bpy.data.materials.new(name); m.use_nodes = True; k = N(m)
    bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    at = k.n('ShaderNodeAttribute', attribute_name='tint'); oi = k.n('ShaderNodeObjectInfo'); tint = k.mix(1.0, at.outputs['Color'], oi.outputs['Color'], 'MULTIPLY'); mask = at.outputs['Alpha']
    k.uv = k.n('ShaderNodeTexCoord').outputs['UV']; rough = d.get('rough', .6); bs.inputs['Roughness'].default_value = min(rough, 1); bs.inputs['Metallic'].default_value = d.get('metal', 0); fam = d['fam']
    if 'set' in d and fam in ('std', 'plaster', 'leaf', 'ground', 'beachsand', 'dunesand'):
        c = k.tex(d['set'] + '_c.jpg', d['uv']); o = k.sep(k.tex(d['set'] + '_r.jpg', d['uv'], True).outputs[0]); nt = k.tex(d['set'] + '_n.png', d['uv'], True); col = c.outputs[0]
        if d.get('neutral'): col = k.mix(1.0, col, (2, 2, 2, 1), 'MULTIPLY')
        col = k.mix(1.0, col, tint, 'MULTIPLY'); r = k.math('MULTIPLY', o[1], rough, True); nm = k.n('ShaderNodeNormalMap'); nm.inputs[0].default_value = d.get('n', 1); k.l(nt.outputs[0], nm.inputs[1])
        if fam == 'plaster':
            gs = k.sep(k.tex('grunge.png', .24, True).outputs[0]); leak = k.sep(k.tex('grunge.png', .31, True).outputs[0])[1]
            over = k.math('SUBTRACT', k.math('MULTIPLY', mask, 1.15), gs[0]); e1 = k.smooth(0.0, .05, over); e2 = k.smooth(.22, .30, over)
            un = k.tex('under_c.jpg', .55).outputs[0]; br = k.tex('brick_c.jpg', .45).outputs[0]
            st = k.math('SUBTRACT', 1.0, k.math('MULTIPLY', k.math('MULTIPLY', leak, gs[2]), .62)); s3 = k.n('ShaderNodeCombineColor')
            for i in range(3): k.l(st, s3.inputs[i])
            col = k.mix(1.0, col, s3.outputs[0], 'MULTIPLY'); col = k.mix(e1, col, un); col = k.mix(e2, col, br)
        k.l(col, bs.inputs['Base Color']); k.l(r, bs.inputs['Roughness']); k.l(nm.outputs[0], bs.inputs['Normal'])
    else: k.l(tint, bs.inputs['Base Color'])
    if fam == 'leaf':
        tr = k.n('ShaderNodeBsdfTranslucent'); k.l(bs.inputs['Base Color'].links[0].from_socket, tr.inputs[0]); ms = k.n('ShaderNodeMixShader'); ms.inputs[0].default_value = d.get('trans', .4)
        k.l(bs.outputs[0], ms.inputs[1]); k.l(tr.outputs[0], ms.inputs[2]); k.l(ms.outputs[0], out.inputs[0])
    if fam == 'lamp': k.l(tint, bs.inputs['Emission Color']); k.l(k.math('MULTIPLY', mask, 12.0), bs.inputs['Emission Strength'])
    if fam == 'window': bs.inputs['Roughness'].default_value = .06; bs.inputs['Specular IOR Level'].default_value = .8
    if fam in ('glass', 'water'):
        bs.inputs['Transmission Weight'].default_value = 1.0; bs.inputs['Roughness'].default_value = .02; bs.inputs['IOR'].default_value = 1.33 if fam == 'water' else 1.1
    return m
