"""E2A Graphics Engine V2 / athletes "A4": the look. Skin tones, kits, material parameters per finish. Writes materials.json and the
glTF default materials (textures = external relative URIs in tex/, shared by every GLB)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import OUTDIR, np

TONES = {1: '#E2B08E', 2: '#CF9A72', 3: '#A9714A', 4: '#84523A', 5: '#64402D', 6: '#462C20'}   # mean albedo (sRGB), light -> deep
HAIRCOL = {1: '#2A1C13', 2: '#15100D', 3: '#120D0B', 4: '#0F0B09', 5: '#0D0A09', 6: '#0B0908'}
KITS = {
    'white': dict(jersey='#F3F2EE', shorts='#F3F2EE', trim='#C9A24D', number='#C9A24D', outline='#0B1C3D', panel='#C9A24D', panel2='#0B1C3D', sock='#F4F4F2', shoe='#F2F2EF', accent='#C9A24D', mid='#FAFAF8', sole='#C9A24D', lace='#F7F7F5', lining='#1B1D22'),
    'navy': dict(jersey='#0B1C3D', shorts='#0B1C3D', trim='#FFFFFF', number='#FFFFFF', outline='#C9A24D', panel='#FFFFFF', panel2='#C9A24D', sock='#0B1C3D', shoe='#101B33', accent='#FFFFFF', mid='#F4F4F2', sole='#12161F', lace='#F4F4F2', lining='#0A0F1C'),
    'black': dict(jersey='#17181B', shorts='#17181B', trim='#C9A24D', number='#C9A24D', outline='#FFFFFF', panel='#C9A24D', panel2='#A9842F', sock='#17181B', shoe='#1B1C20', accent='#C9A24D', mid='#1F2024', sole='#C9A24D', lace='#17181B', lining='#C9A24D'),
    'lab': dict(jersey='#F0F0EE', shorts='#F0F0EE', trim='#D5D7DA', number='#7E8690', outline='#F0F0EE', panel='#DDDFE2', panel2='#C9CDD2', sock='#EFEFED', shoe='#EDEDEB', accent='#D2D5D9', mid='#F4F4F2', sole='#DADCDF', lace='#F2F2F0', lining='#B9BEC5'),
}
# finishes: improved stylised / semi-realistic (recommended) / realistic. All numbers are three.js MeshPhysicalMaterial parameters.
FINISH = {
    'stylised': {
        'E2A_skin': dict(roughness=0.62, roughnessMap=False, normalScale=0.35, sheen=0.25, sheenRoughness=0.5, sheenColor='#7a4a34', specularIntensity=0.35, albedoDetail=0.45),
        'cloth': dict(roughness=0.92, normalScale=0.75, sheen=0.35, sheenRoughness=0.8, specularIntensity=0.25, aoMapIntensity=0.8, fabricScale=0.0),
        'shoe': dict(roughness=0.55, normalScale=0.6, clearcoat=0.0, specularIntensity=0.5), 'hair': dict(roughness=0.9, normalScale=0.6), 'eye': dict(roughness=0.25, clearcoat=0.6, clearcoatRoughness=0.1)},
    'semi': {
        'E2A_skin': dict(roughness=1.0, roughnessMap=True, normalScale=0.8, sheen=0.18, sheenRoughness=0.45, sheenColor='#8a5238', specularIntensity=0.5, albedoDetail=0.85),
        'cloth': dict(roughness=0.86, normalScale=1.0, sheen=0.5, sheenRoughness=0.6, specularIntensity=0.35, aoMapIntensity=1.0, fabricScale=0.35),
        'shoe': dict(roughness=0.46, normalScale=1.0, clearcoat=0.15, clearcoatRoughness=0.35, specularIntensity=0.6), 'hair': dict(roughness=0.82, normalScale=1.0), 'eye': dict(roughness=0.12, clearcoat=1.0, clearcoatRoughness=0.04)},
    'realistic': {
        'E2A_skin': dict(roughness=0.86, roughnessMap=True, normalScale=1.15, sheen=0.12, sheenRoughness=0.4, sheenColor='#9a5a3c', specularIntensity=0.65, albedoDetail=1.0, clearcoat=0.08, clearcoatRoughness=0.45, subsurface=0.12),
        'cloth': dict(roughness=0.78, normalScale=1.15, sheen=0.7, sheenRoughness=0.45, specularIntensity=0.45, aoMapIntensity=1.0, fabricScale=0.7),
        'shoe': dict(roughness=0.38, normalScale=1.2, clearcoat=0.35, clearcoatRoughness=0.25, specularIntensity=0.7), 'hair': dict(roughness=0.74, normalScale=1.3), 'eye': dict(roughness=0.05, clearcoat=1.0, clearcoatRoughness=0.02)},
}
CLOTH = ('E2A_jersey', 'E2A_shorts', 'E2A_trim', 'E2A_trim_waist', 'E2A_sock', 'E2A_accessory', 'E2A_shoe_lace', 'E2A_shoe_tongue', 'E2A_shoe_lining')
SHOE = ('E2A_shoe', 'E2A_sole_mid', 'E2A_sole')


def params(name, finish):
    f = FINISH[finish]
    if name == 'E2A_skin':
        return dict(f['E2A_skin'])
    if name in SHOE:
        p = dict(f['shoe'])
        if name == 'E2A_sole':
            p['roughness'] = min(1, p['roughness'] + 0.2); p['clearcoat'] = 0
        return p
    if name == 'E2A_hair':
        return dict(f['hair'])
    if name == 'E2A_eye':
        return dict(f['eye'])
    return dict(f['cloth'])


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [round(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4, 5) for x in c]


def gltf(ch, kit='white'):
    """(materials, images) of the default GLB look"""
    K = KITS[kit]
    img = []

    def tex(n):
        p = 'tex/' + n
        if not os.path.exists(os.path.join(OUTDIR, p)):
            return None
        if p not in img:
            img.append(p)
        return img.index(p)
    col = {'E2A_trim': K['trim'], 'E2A_trim_waist': K['shorts'], 'E2A_sock': K['sock'], 'E2A_shoe_lining': K['lining'], 'E2A_shoe_tongue': K['shoe'], 'E2A_shoe_lace': K['lace'], 'E2A_sole_mid': K['mid'], 'E2A_sole': K['sole'],
           'E2A_hair': HAIRCOL[ch['tone']], 'E2A_accessory': K['trim'], 'E2A_shoe': '#FFFFFF', 'E2A_eye': '#FFFFFF', 'E2A_skin': '#FFFFFF', 'E2A_jersey': '#FFFFFF', 'E2A_shorts': '#FFFFFF'}
    maps = {'E2A_skin': (f'skin_{ch["char"]}.jpg', 'skin_normal.jpg', 'skin_orm.jpg'), 'E2A_jersey': (f'jersey_{kit}.jpg', 'jersey_normal.jpg', 'jersey_orm.jpg'), 'E2A_shorts': (f'shorts_{kit}.jpg', 'shorts_normal.jpg', 'shorts_orm.jpg'),
            'E2A_shoe': (f'shoe_{kit}.jpg', 'shoe_normal.jpg', None), 'E2A_eye': ('eye.jpg', None, None), 'E2A_hair': (None, 'curl_normal.jpg', None), 'E2A_sock': (None, 'rib_normal.jpg', None), 'E2A_trim': (None, 'rib_normal.jpg', None),
            'E2A_trim_waist': (None, 'rib_normal.jpg', None), 'E2A_accessory': (None, 'rib_normal.jpg', None)}
    fallback = {'E2A_skin': TONES[ch['tone']], 'E2A_jersey': K['jersey'], 'E2A_shorts': K['shorts'], 'E2A_shoe': K['shoe'], 'E2A_eye': '#3A2A20'}
    out = []
    for n, c in col.items():
        p = params(n, 'semi')
        a, b, r = maps.get(n, (None, None, None))
        ia, ib, ir = (tex(a) if a else None), (tex(b) if b else None), (tex(r) if r else None)
        if a and ia is None:
            c = fallback[n]
        m = {'name': n, 'pbrMetallicRoughness': {'baseColorFactor': lin(c) + [1.0], 'metallicFactor': 0.0, 'roughnessFactor': p['roughness'] if (ir is not None or n != 'E2A_skin') else 0.55}}
        if ia is not None:
            m['pbrMetallicRoughness']['baseColorTexture'] = {'index': ia}
        if ib is not None:
            m['normalTexture'] = {'index': ib, 'scale': p['normalScale'] * (0.5 if 'rib' in b else 1)}
        if ir is not None:
            m['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': ir}
            m['occlusionTexture'] = {'index': ir, 'strength': p.get('aoMapIntensity', 1.0)}
            if n in ('E2A_jersey', 'E2A_shorts'):
                m['pbrMetallicRoughness']['roughnessFactor'] = 1.0
        ex = {}
        if p.get('sheen'):
            s = lin(p.get('sheenColor', '#8c8f96')) if n == 'E2A_skin' else [0.5 * x + 0.06 for x in lin(K['jersey'])]
            ex['KHR_materials_sheen'] = {'sheenColorFactor': [round(x * p['sheen'], 4) for x in s], 'sheenRoughnessFactor': p['sheenRoughness']}
        if p.get('clearcoat'):
            ex['KHR_materials_clearcoat'] = {'clearcoatFactor': p['clearcoat'], 'clearcoatRoughnessFactor': p.get('clearcoatRoughness', 0.2)}
        if 'specularIntensity' in p:
            ex['KHR_materials_specular'] = {'specularFactor': p['specularIntensity']}
        if ex:
            m['extensions'] = ex
        if n in ('E2A_jersey', 'E2A_shorts', 'E2A_shoe_tongue', 'E2A_shoe_lace', 'E2A_hair', 'E2A_shoe_lining'):
            m['doubleSided'] = True
        out.append(m)
    return out, img
