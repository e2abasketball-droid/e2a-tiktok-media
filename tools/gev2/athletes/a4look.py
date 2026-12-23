"""E2A Graphics Engine V2 / athletes "A4": the look. Skin tones, kits, material parameters per finish. Writes materials.json and the
glTF default materials (textures = external relative URIs in tex/, shared by every GLB)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import OUTDIR, np

TONES = {1: '#D8A58F', 2: '#CB977E', 3: '#A8765F', 4: '#8A6554', 5: '#6E5143', 6: '#584136'}   # mean albedo (sRGB), light -> deep. V2.1: hue 18 to 20 and less colour, because the warm lights of the arena add yellow and saturation; the two deepest are lighter: a face in the shade must stay a face
HAIRCOL = {1: '#2A1C13', 2: '#15100D', 3: '#120D0B', 4: '#0F0B09', 5: '#0D0A09', 6: '#0B0908'}
KITS = {
    'white': dict(jersey='#F3F2EE', shorts='#F3F2EE', trim='#C9A24D', number='#C9A24D', outline='#0B1C3D', panel='#C9A24D', panel2='#0B1C3D', sock='#F4F4F2', shoe='#F2F2EF', overlay='#E6E6E2', ink='#0B1C3D', accent='#C9A24D', mid='#FAFAF8', sole='#C9A24D', lace='#F7F7F5', lining='#1B1D22'),
    'navy': dict(jersey='#0B1C3D', shorts='#0B1C3D', trim='#FFFFFF', number='#FFFFFF', outline='#C9A24D', panel='#FFFFFF', panel2='#C9A24D', sock='#0B1C3D', shoe='#101B33', overlay='#172543', ink='#0B1C3D', accent='#C9A24D', mid='#F4F4F2', sole='#12161F', lace='#F4F4F2', lining='#0A0F1C'),
    'black': dict(jersey='#17181B', shorts='#17181B', trim='#C9A24D', number='#C9A24D', outline='#FFFFFF', panel='#C9A24D', panel2='#A9842F', sock='#17181B', shoe='#1B1C20', overlay='#26272C', ink='#17181B', accent='#C9A24D', mid='#1F2024', sole='#C9A24D', lace='#17181B', lining='#C9A24D'),
    'lab': dict(jersey='#F0F0EE', shorts='#F0F0EE', trim='#D5D7DA', number='#7E8690', outline='#F0F0EE', panel='#DDDFE2', panel2='#C9CDD2', sock='#EFEFED', shoe='#EDEDEB', overlay='#E2E3E3', ink='#8A929C', accent='#D2D5D9', mid='#F4F4F2', sole='#DADCDF', lace='#F2F2F0', lining='#B9BEC5'),
}
# finishes: improved stylised / semi-realistic (recommended) / realistic. All numbers are three.js MeshPhysicalMaterial parameters.
FINISH = {
    'stylised': {
        'E2A_skin': dict(roughness=0.62, roughnessMap=False, normalScale=0.35, sheen=0.25, sheenRoughness=0.5, sheenColor='#7a4a34', specularIntensity=0.35, albedoDetail=0.45),
        'cloth': dict(roughness=0.92, normalScale=0.75, sheen=0.35, sheenRoughness=0.8, specularIntensity=0.25, aoMapIntensity=0.8, fabricScale=0.0),
        'shoe': dict(roughness=0.55, normalScale=0.6, clearcoat=0.0, specularIntensity=0.5), 'hair': dict(roughness=0.9, normalScale=0.6), 'eye': dict(roughness=0.45, clearcoat=0.12, clearcoatRoughness=0.08, specularIntensity=0.25)},
    'semi': {
        'E2A_skin': dict(roughness=1.0, roughnessMap=True, normalScale=0.8, sheen=0.18, sheenRoughness=0.45, sheenColor='#8a5238', specularIntensity=0.5, albedoDetail=0.85),
        'cloth': dict(roughness=0.86, normalScale=1.0, sheen=0.28, sheenRoughness=0.7, specularIntensity=0.22, aoMapIntensity=1.0, fabricScale=0.35),
        'shoe': dict(roughness=0.46, normalScale=1.0, clearcoat=0.15, clearcoatRoughness=0.35, specularIntensity=0.6), 'hair': dict(roughness=0.82, normalScale=1.0), 'eye': dict(roughness=0.38, clearcoat=0.25, clearcoatRoughness=0.06, specularIntensity=0.30)},
    'realistic': {
        'E2A_skin': dict(roughness=0.86, roughnessMap=True, normalScale=1.15, sheen=0.12, sheenRoughness=0.4, sheenColor='#9a5a3c', specularIntensity=0.65, albedoDetail=1.0, clearcoat=0.08, clearcoatRoughness=0.45, subsurface=0.12),
        'cloth': dict(roughness=0.78, normalScale=1.25, sheen=0.45, sheenRoughness=0.55, specularIntensity=0.35, aoMapIntensity=1.0, fabricScale=0.7),
        'shoe': dict(roughness=0.38, normalScale=1.2, clearcoat=0.35, clearcoatRoughness=0.25, specularIntensity=0.7), 'hair': dict(roughness=0.74, normalScale=1.3), 'eye': dict(roughness=0.30, clearcoat=0.45, clearcoatRoughness=0.03, specularIntensity=0.35)},
}
CLOTH = ('E2A_jersey', 'E2A_shorts', 'E2A_trim', 'E2A_trim_waist', 'E2A_sock', 'E2A_accessory', 'E2A_shoe_lace', 'E2A_shoe_lining')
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
    p = dict(f['cloth'])
    if name in ('E2A_jersey', 'E2A_shorts'):
        p['normalScale'] = round(p['normalScale'] * 1.35, 3)      # folds must read at phone size
    return p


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
    col = {'E2A_trim': K['trim'], 'E2A_trim_waist': K['shorts'], 'E2A_sock': K['sock'], 'E2A_shoe_lining': K['lining'], 'E2A_shoe_lace': K['lace'], 'E2A_sole_mid': K['mid'], 'E2A_sole': K['sole'],
           'E2A_hair': HAIRCOL[ch['tone']], 'E2A_accessory': K['trim'], 'E2A_frame': '#15171C', 'E2A_lens': '#DDE6F0', 'E2A_shoe': '#FFFFFF', 'E2A_eye': '#FFFFFF', 'E2A_skin': '#FFFFFF', 'E2A_jersey': '#FFFFFF', 'E2A_shorts': '#FFFFFF'}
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
        if n in ('E2A_jersey', 'E2A_shorts', 'E2A_shoe_lace', 'E2A_hair', 'E2A_shoe_lining'):
            m['doubleSided'] = True
        if n == 'E2A_lens':
            m['alphaMode'] = 'BLEND'; m['pbrMetallicRoughness']['baseColorFactor'][3] = 0.16; m['pbrMetallicRoughness']['roughnessFactor'] = 0.06
        out.append(m)
    return out, img


# ------------------------------------------------------------------------------------------------ materials.json
MESHES = {  # mesh: (material, what it is)
    'E2A_Body': ('E2A_skin', 'skin that is visible outside the kit'), 'E2A_Eyes': ('E2A_eye', ''), 'E2A_Hair': ('E2A_hair', 'only on characters with hair volume (twists, curls, afro); buzz and fade are painted on the skin'),
    'E2A_Jersey': ('E2A_jersey', 'numbers and colours: jersey canvas'), 'E2A_JerseyTrim': ('E2A_trim', 'neck and arm-hole piping'), 'E2A_Shorts': ('E2A_shorts', ''), 'E2A_ShortsTrim': ('E2A_trim', 'hem piping'),
    'E2A_Waistband': ('E2A_trim_waist', 'elastic waistband'), 'E2A_Socks': ('E2A_sock', 'ribbed crew socks'), 'E2A_Shoes': ('E2A_shoe', 'upper'), 'E2A_ShoeLining': ('E2A_shoe_lining', ''), 'E2A_ShoeTongue': ('E2A_shoe', 'tongue with label, padded collar, pull tab'),
    'E2A_ShoeLaces': ('E2A_shoe_lace', ''), 'E2A_Midsole': ('E2A_sole_mid', ''), 'E2A_Outsole': ('E2A_sole', ''),
    'E2A_Headband': ('E2A_accessory', 'optional; set the morph `band` of the hair to 1'), **{f'E2A_{n}_{s}': ('E2A_accessory', 'optional') for n in ('Wristband', 'ArmSleeve', 'KneeSleeve', 'KneePad') for s in 'LR'},
    'E2A_Glasses': ('E2A_frame', 'optional, with E2A_GlassesLens'), 'E2A_GlassesLens': ('E2A_lens', 'transparent, casts no shadow'), **{'E2A_HairAlt_' + h: ('E2A_hair', 'optional, instead of E2A_Hair') for h in ('twists', 'curls', 'afro', 'crop', 'hightop', 'bun')}}
JERSEY_UV = {  # metres on the cloth, measured on the pattern of the reference body
    'circumference_m': 1.1581, 'height_m': 0.7661, 'front_centre_u': 0.25, 'back_centre_u': 0.75, 'v': '0 = top of the strap, 1 = hem edge (inside the shorts)',
    'canvas_px': [2048, 1024], 'px_per_m': [1768.5, 1336.7], 'drape_x': 0.885, 'text_y_scale': 0.669, 'note': 'on a 2:1 canvas draw text with ctx.scale(1, 0.669): 0.756 for the pixel aspect x 0.885 because the draped cloth is 11.5 % narrower than the pattern; font size in px = height_m * 1336.7 / 0.669 / cap height ratio (Anton 0.73)',
    'front_neckline_bottom_v': 0.371, 'back_neckline_bottom_v': 0.121, 'waistband_v': 0.74,
    'wordmark': {'u': 0.25, 'centre_v': 0.420, 'height_m': 0.040}, 'front_number': {'u': 0.25, 'centre_v': 0.572, 'height_m': 0.160}, 'back_number': {'u': 0.75, 'centre_v': 0.437, 'height_m': 0.265}}
SHORTS_UV = {'front_centre_u': 0.25, 'back_centre_u': 0.75, 'his_left_side_u': 0.5, 'his_right_side_u': [0.0, 1.0], 'v': '0 = waist, 1 = hem', 'canvas_px': [1024, 512]}


def spec():
    import a4parts_np as AP
    maps = {'E2A_skin': {'map': 'tex/skin_<character>.jpg', 'normalMap': 'tex/skin_normal.jpg', 'roughnessMap': 'tex/skin_orm.jpg'},
            'E2A_jersey': {'map': 'tex/jersey_<kit>.jpg or a canvas', 'normalMap': 'tex/jersey_normal.jpg', 'aoMap': 'tex/jersey_orm.jpg', 'roughnessMap': 'tex/jersey_orm.jpg'},
            'E2A_shorts': {'map': 'tex/shorts_<kit>.jpg or a canvas', 'normalMap': 'tex/shorts_normal.jpg', 'aoMap': 'tex/shorts_orm.jpg', 'roughnessMap': 'tex/shorts_orm.jpg'},
            'E2A_shoe': {'map': 'tex/shoe_<kit>.jpg', 'normalMap': 'tex/shoe_normal.jpg'}, 'E2A_eye': {'map': 'tex/eye.jpg'}, 'E2A_hair': {'normalMap': 'tex/curl_normal.jpg'},
            **{n: {'normalMap': 'tex/rib_normal.jpg'} for n in ('E2A_trim', 'E2A_trim_waist', 'E2A_sock', 'E2A_accessory')}}
    kitcol = {'E2A_trim': 'trim', 'E2A_trim_waist': 'shorts', 'E2A_sock': 'sock', 'E2A_shoe_lining': 'lining', 'E2A_shoe_lace': 'lace', 'E2A_sole_mid': 'mid', 'E2A_sole': 'sole', 'E2A_accessory': 'trim'}
    mats = {}
    for n in ('E2A_skin', 'E2A_eye', 'E2A_hair', 'E2A_jersey', 'E2A_shorts', 'E2A_trim', 'E2A_trim_waist', 'E2A_sock', 'E2A_accessory', 'E2A_shoe', 'E2A_shoe_lace', 'E2A_shoe_lining', 'E2A_sole_mid', 'E2A_sole'):
        fin = {}
        for f in FINISH:
            p = params(n, f); q = {'metalness': 0.0}
            hasn = 'normalMap' in maps.get(n, {})
            for k, v in p.items():
                if k in ('roughnessMap', 'albedoDetail', 'fabricScale', 'subsurface'):
                    continue
                if k == 'normalScale':
                    if hasn:
                        v = round(v * (0.5 if 'rib' in maps[n]['normalMap'] else 1), 3); q[k] = [v, v]
                    continue
                if k == 'aoMapIntensity' and 'aoMap' not in maps.get(n, {}):
                    continue
                q[k] = v
            if n == 'E2A_skin' and not p.get('roughnessMap'):
                q['useRoughnessMap'] = False
            if n == 'E2A_skin':
                q['albedoDetail'] = p.get('albedoDetail', 1.0)
            if 'subsurface' in p:
                q['subsurfaceHint'] = p['subsurface']
            fin[f] = q
        mats[n] = {'three': 'MeshPhysicalMaterial', 'vertexColors': True, 'side': 'DoubleSide' if n in ('E2A_jersey', 'E2A_shorts', 'E2A_shoe_lace', 'E2A_hair', 'E2A_shoe_lining') else 'FrontSide',
                   'maps': maps.get(n, {}), 'color': ('kit.' + kitcol[n]) if n in kitcol else ('hair.<tone>' if n == 'E2A_hair' else '#ffffff'), 'finish': fin}
    d = {'schema': 'e2a.gev2.athletes/1', 'recommendedFinish': 'semi', 'licence': 'CC0-1.0 parts from MakeHuman (base mesh, skins, eyebrows, eyes) + E2A own work, see docs/graphics-engine-v2/LICENSES.md',
         'conventions': {'colorTextures': 'sRGB', 'dataTextures': 'linear (normal, orm)', 'flipY': False, 'normalMap': 'tangent space, green = up in the image (glTF). GLTFLoader sets normalScale (s, s) or (s, -s) itself; for hand-made materials without tangents use (s, -s)', 'orm': 'R = ambient occlusion, G = roughness', 'vertexColors': 'COLOR_0 = baked ambient occlusion of the assembled athlete (grey), multiply'},
         'profiles': {p: {'glb': f'a4_{p}.glb', 'lod1': f'a4_{p}_lod1.glb', 'extras': f'a4_{p}_extras.glb', 'rig': f'a4-{p}.rig.json', 'defaultCharacter': c['char']} for p, c in AP.DEFAULT.items()},
         'characters': {c['char']: {k: v for k, v in c.items() if k != 'char'} for c in AP.CHARS}, 'skinTones': {str(k): v for k, v in TONES.items()}, 'hairColour': {str(k): v for k, v in HAIRCOL.items()}, 'kits': KITS,
         'morphs': {'hands (E2A_Body, .L and .R)': ['grip', 'open', 'flick', 'fist'], 'correctives': ['knee', 'elbow', 'hip', 'shoulder', 'trunk'], 'faces (body, eyes, hair)': ['face.f1', 'face.f2', 'face.f3', 'face.f4', 'face.f5'], 'hair': ['band']},
         'meshes': {k: {'material': m, **({'note': t} if t else {})} for k, (m, t) in MESHES.items()}, 'materials': mats, 'jerseyUV': JERSEY_UV, 'shortsUV': SHORTS_UV}
    mats['E2A_frame'] = {'three': 'MeshPhysicalMaterial', 'color': '#15171C', 'roughness': 0.42, 'clearcoat': 0.3}
    mats['E2A_lens'] = {'three': 'MeshPhysicalMaterial', 'color': '#E8EEF6', 'roughness': 0.08, 'transparent': True, 'opacity': 0.14, 'depthWrite': False, 'side': 'DoubleSide'}
    fn = os.path.join(OUTDIR, 'materials.json'); json.dump(d, open(fn, 'w'), indent=1); print(fn, os.path.getsize(fn))


if __name__ == '__main__':
    spec()
