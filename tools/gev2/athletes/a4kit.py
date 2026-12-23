"""Blender materials for the A4 athletes (proof renders): same numbers as materials.json / a4look.py"""
import os
from a4lib import OUTDIR, np
import a4look as K4
import bpy
from a4mat import img, lin, principled

TEX = os.path.join(OUTDIR, 'tex')
_c = {}


def node_tex(m, path, data=False, uv=None):
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img(path, data); n.interpolation = 'Linear'
    return n


def material(name, ctx, prim):
    ch, kit, fin = ctx.get('char', 'c1'), ctx.get('kit', 'white'), ctx.get('finish', 'semi')
    K = K4.KITS[kit]; p = K4.params(name, fin)
    tone = ctx.get('tone', 5)
    p_ = lambda n: os.path.join(TEX, n)
    has = lambda n: os.path.exists(p_(n))
    col = {'E2A_trim': K['trim'], 'E2A_trim_waist': K['shorts'], 'E2A_sock': K['sock'], 'E2A_shoe_lining': K['lining'], 'E2A_shoe_tongue': K['shoe'], 'E2A_shoe_lace': K['lace'], 'E2A_sole_mid': K['mid'], 'E2A_sole': K['sole'],
           'E2A_hair': K4.HAIRCOL.get(tone, '#0D0A09'), 'E2A_accessory': K['trim'], 'E2A_skin': K4.TONES[tone], 'E2A_jersey': K['jersey'], 'E2A_shorts': K['shorts'], 'E2A_shoe': K['shoe'], 'E2A_eye': '#2E1F16'}.get(name, '#888888')
    m, b = principled(f'{name}.{ctx["uid"]}', col, p['roughness'] if name != 'E2A_skin' else 0.55)
    nt = m.node_tree; L = nt.links
    base = None
    amap = {'E2A_skin': f'skin_{ch}.jpg', 'E2A_jersey': f'jersey_{kit}.jpg', 'E2A_shorts': f'shorts_{kit}.jpg', 'E2A_shoe': f'shoe_{kit}.jpg', 'E2A_eye': 'eye.jpg'}.get(name)
    if ctx.get('jersey_tex') and name == 'E2A_jersey':
        amap = ctx['jersey_tex']
    if amap and (has(amap) or os.path.isabs(amap)):
        base = node_tex(m, amap if os.path.isabs(amap) else p_(amap)).outputs['Color']
    # vertex AO multiplies the base colour (COLOR_0, as three.js does)
    if prim.get('color') is not None:
        va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'AO'
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
        if base is None:
            mx.inputs[6].default_value = lin(col)
        else:
            L.new(base, mx.inputs[6])
        L.new(va.outputs['Color'], mx.inputs[7]); base = mx.outputs[2]
    orm = {'E2A_skin': 'skin_orm.jpg', 'E2A_jersey': 'jersey_orm.jpg', 'E2A_shorts': 'shorts_orm.jpg'}.get(name)
    if orm and has(orm) and (name != 'E2A_skin' or p.get('roughnessMap')):
        n = node_tex(m, p_(orm), True); s = nt.nodes.new('ShaderNodeSeparateColor'); L.new(n.outputs['Color'], s.inputs[0])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = p['roughness'] if name == 'E2A_skin' else p['roughness'] / 0.86; L.new(s.outputs[1], mu.inputs[0]); L.new(mu.outputs[0], b.inputs['Roughness'])
        if base is not None and name != 'E2A_skin':   # aoMap: three.js darkens the ambient part only; half strength on the base colour here
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1 - 0.55 * p.get('aoMapIntensity', 1); mr.inputs[4].default_value = 1.0; L.new(s.outputs[0], mr.inputs[0])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            L.new(base, mx.inputs[6]); L.new(mr.outputs[0], mx.inputs[7]); base = mx.outputs[2]
    elif name == 'E2A_skin':
        b.inputs['Roughness'].default_value = 0.62
    if base is not None:
        L.new(base, b.inputs['Base Color'])
    nmap = {'E2A_skin': 'skin_normal.jpg', 'E2A_jersey': 'jersey_normal.jpg', 'E2A_shorts': 'shorts_normal.jpg', 'E2A_shoe': 'shoe_normal.jpg', 'E2A_hair': 'curl_normal.jpg', 'E2A_sock': 'rib_normal.jpg', 'E2A_trim': 'rib_normal.jpg',
            'E2A_trim_waist': 'rib_normal.jpg', 'E2A_accessory': 'rib_normal.jpg'}.get(name)
    nout = None
    if nmap and has(nmap):
        n = node_tex(m, p_(nmap), True); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = p.get('normalScale', 1.0) * (0.5 if 'rib' in nmap else 1.0)
        L.new(n.outputs['Color'], nm.inputs['Color']); nout = nm.outputs['Normal']
        L.new(nout, b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = 0.5 * p.get('specularIntensity', 1.0)
    if p.get('sheen'):
        b.inputs['Sheen Weight'].default_value = p['sheen'] * (0.35 if name == 'E2A_skin' else 0.30)
        b.inputs['Sheen Roughness'].default_value = p['sheenRoughness']
        if name == 'E2A_skin':
            b.inputs['Sheen Tint'].default_value = lin(p['sheenColor'])
    if p.get('clearcoat'):
        b.inputs['Coat Weight'].default_value = p['clearcoat']; b.inputs['Coat Roughness'].default_value = p.get('clearcoatRoughness', 0.2)
    if name == 'E2A_skin' and p.get('subsurface'):
        b.inputs['Subsurface Weight'].default_value = p['subsurface']; b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2); b.inputs['Subsurface Scale'].default_value = 0.012
    return m
