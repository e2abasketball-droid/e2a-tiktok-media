"""E2A Graphics Engine V2 / Cycles: Blender scene of one exported Gev2Spec (export.mjs). Runs in the Blender venv; used by render.py.

Same world as three.js: camera, bodies, kits, boards, basket, net, crowd and court maps come from the export. Only the transport of
light is new: soft area lights, one bounce of real floor light, glossy varnish, subsurface skin, physical lens and shutter.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a4pose import AN, PUB, Body  # noqa: E402  (first: it opens the way to Pillow for the Blender venv)
import bpy  # noqa: E402
import mathutils  # noqa: E402
import numpy as np  # noqa: E402

import court_maps  # noqa: E402
from cspace import camera_matrix, floor_region, from3, lens_mm, lin, linear_to_srgb, mat_from3, spot_power  # noqa: E402

TEX = os.path.join(PUB, 'gev2/athletes/tex')
F = np.float32
#: quality of the light transport and the few looks that three.js cannot give; every value can be overridden with --set key=value
LOOK = {'lens': 0.42,          # share of the spec aperture that the physical lens uses at 5 m (three.js keeps `range` metres sharp, a lens does not)
        'key_radius': 0.75,    # radius of the key lights in metres (soft shadow edge that starts hard at the shoe)
        'gain': 1.1,           # all lights together: same mean brightness as three.js (compare.py light)
        'key': 1.0, 'rim': 1.0, 'env': 1.0, 'fill': 0.4, 'skin_sss': 0.5, 'skin_rough': 0.95, 'sweat': 0.08, 'varnish': 1.0, 'varnish_ior': 1.9, 'varnish_rough': 0.06, 'floor_rough': 0.85, 'crowd': 1.0, 'led': 1.0}


# ------------------------------------------------------------------------------------------------ meshes and node helpers
def mesh_object(name, V, T, mat=None, uv=None, col=None, smooth=True, coll=None):
    """uv: per corner (3m, 2), v up; col: per vertex (n, 3) linear -> attribute `Col`"""
    me = bpy.data.meshes.new(name)
    V, T = np.asarray(V, F), np.asarray(T, np.int32)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.ravel())
    me.loops.add(T.size)
    me.loops.foreach_set('vertex_index', T.ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32))
    if uv is not None:
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, F).ravel())
    if col is not None:
        c = np.ones((len(V), 4), F)
        c[:, :3] = col
        me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(T), smooth))
    me.update(calc_edges=True)
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


class Mat:
    """small wrapper around a node material"""

    def __init__(self, name, color=(0.8, 0.8, 0.8), rough=0.6, spec=0.5, metal=0.0):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = self.t.nodes['Principled BSDF']
        self.set('Base Color', (*color, 1))
        self.set('Roughness', rough)
        self.set('Specular IOR Level', spec)
        self.set('Metallic', metal)

    def set(self, k, v):
        self.b.inputs[k].default_value = v
        return self

    def node(self, kind, **kw):
        n = self.t.nodes.new('ShaderNode' + kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.t.links.new(a, self.b.inputs[b] if isinstance(b, str) else b)

    def tex(self, image, data=False, uv=None, ext='REPEAT', interp='Linear'):
        n = self.node('TexImage', extension=ext, interpolation=interp)
        n.image = image if not isinstance(image, str) else load_image(image, data)
        if uv is not None:
            self.link(uv, n.inputs[0])
        return n

    def math(self, op, a, b=None, c=None):
        n = self.node('Math', operation=op)
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                self.link(x, n.inputs[i])
        return n.outputs[0]

    def mix(self, k, a, b, blend='MIX'):
        n = self.node('Mix', data_type='RGBA', blend_type=blend)
        for i, x in ((0, k), (6, a), (7, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif isinstance(x, (tuple, list, np.ndarray)):
                n.inputs[i].default_value = (*[float(q) for q in x[:3]], 1)
            else:
                self.link(x, n.inputs[i])
        return n.outputs[2]

    def remap(self, x, a, b, c, d, smooth=True):
        n = self.node('MapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
        self.link(x, n.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a, b, c, d)):
            n.inputs[i].default_value = v
        return n.outputs[0]


def load_image(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return im


def array_image(name, a, byte=None):
    """array (h, w) or (h, w, 3), row 0 = top -> Blender image. byte None: linear floats; 'sRGB' / 'Non-Color': uint8 array, a quarter of the memory"""
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=byte is None, is_data=byte != 'sRGB')
    im.colorspace_settings.name = byte or 'Non-Color'
    p = np.ones((h, w, 4), F)
    p[..., :3] = (a if a.ndim == 3 else a[..., None]) if byte is None else a.astype(F) / 255
    im.pixels.foreach_set(p[::-1].ravel())
    im.update()
    im.pack()
    return im


# ------------------------------------------------------------------------------------------------ athletes
def athlete_material(part, body, folder, look):
    n, pl, ch = part['material'], body.pl, body.pl.get('character') or {}
    kit = pl['kit']
    lower = 'Shorts' in part['name'] or 'Waistband' in part['name']
    T = lambda f: os.path.join(TEX, f)
    lum = lin(kit['shoe']) @ np.array([0.21, 0.72, 0.07])
    maps = {'E2A_skin': T(f"skin_{ch.get('skin', 'c1')}.jpg"), 'E2A_jersey': os.path.join(folder, pl['jersey']), 'E2A_shorts': os.path.join(folder, pl['shorts']), 'E2A_shoe': T('shoe_white.jpg' if lum > 0.35 else 'shoe_navy.jpg'), 'E2A_eye': T('eye.jpg')}
    col = {'E2A_trim': kit['stripe'] if lower else kit['trim'], 'E2A_trim_waist': kit['shorts'], 'E2A_sock': kit['sock'], 'E2A_accessory': kit['trim'], 'E2A_shoe_tongue': kit['shoe'], 'E2A_shoe_lace': '#F4F3EE', 'E2A_shoe_lining': '#1B1D22',
           'E2A_sole_mid': '#F6F5F1', 'E2A_sole': kit['shoeAccent'], 'E2A_hair': pl['hair'], 'E2A_frame': '#15171C', 'E2A_lens': '#E8EEF6'}.get(n, '#888888')
    rough = {'E2A_skin': 0.5, 'E2A_jersey': 0.9, 'E2A_shorts': 0.86, 'E2A_shoe': 0.44, 'E2A_shoe_tongue': 0.75, 'E2A_shoe_lace': 0.8, 'E2A_shoe_lining': 0.9, 'E2A_sole_mid': 0.5, 'E2A_sole': 0.62, 'E2A_hair': 0.8, 'E2A_eye': 0.25, 'E2A_frame': 0.42, 'E2A_lens': 0.08}.get(n, 0.82)
    m = Mat(f'{n}.{body.pid}.{part["name"]}', lin(col), rough)
    base = m.tex(maps[n]).outputs[0] if n in maps else None
    # occlusion baked in the vertices: a third of it, the rest is computed by the light itself
    ao = m.node('VertexColor', layer_name='Col').outputs[0]
    base = m.mix(0.3 if n != 'E2A_eye' else 0.7, base if base is not None else lin(col), m.mix(1.0, base if base is not None else lin(col), ao, 'MULTIPLY'))
    nmap = {'E2A_skin': 'skin_normal.jpg', 'E2A_jersey': 'jersey_normal.jpg', 'E2A_shorts': 'shorts_normal.jpg', 'E2A_shoe': 'shoe_normal.jpg', 'E2A_hair': 'curl_normal.jpg', 'E2A_sock': 'rib_normal.jpg', 'E2A_trim': 'rib_normal.jpg', 'E2A_trim_waist': 'rib_normal.jpg', 'E2A_accessory': 'rib_normal.jpg'}.get(n)
    if nmap:
        nm = m.node('NormalMap')
        nm.inputs[0].default_value = {'E2A_skin': 1.25, 'E2A_jersey': 1.7, 'E2A_shorts': 1.6}.get(n, 0.7)          # soft light needs more relief than the hard key of three.js
        m.link(m.tex(T(nmap), True).outputs[0], nm.inputs[1])
        m.link(nm.outputs[0], 'Normal')
    if n == 'E2A_skin':
        bw = m.node('RGBToBW')
        m.link(base, bw.inputs[0])
        hair = m.remap(bw.outputs[0], 0.006, 0.016, 1, 0)                       # painted hair stays matte
        hs = m.node('HueSaturation')
        hs.inputs[1].default_value = 0.86
        m.link(base, hs.inputs[4])
        base = hs.outputs[0]
        orm = m.node('SeparateColor')
        m.link(m.tex(T('skin_orm.jpg'), True).outputs[0], orm.inputs[0])
        r = m.math('MULTIPLY', orm.outputs[1], look['skin_rough'])
        m.link(m.math('ADD', m.math('MULTIPLY', r, m.math('SUBTRACT', 1, hair)), m.math('MULTIPLY', hair, 0.95)), 'Roughness')
        m.set('Subsurface Weight', look['skin_sss']).set('Subsurface Radius', (1.0, 0.36, 0.2)).set('Subsurface Scale', 0.0045)   # mean free path of skin: 4 / 1.5 / 0.9 mm
        m.set('Coat Roughness', 0.38).set('Specular IOR Level', 0.4)
        m.link(m.math('MULTIPLY', m.math('SUBTRACT', 1, hair), look['sweat']), 'Coat Weight')
        pore = m.node('TexNoise')                                               # pores and fine folds: they break the highlights that make skin look like plastic
        pore.inputs['Scale'].default_value, pore.inputs['Detail'].default_value = 700, 2
        m.link(m.node('TexCoord').outputs[2], pore.inputs['Vector'])
        bp = m.node('Bump')
        bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.35, 0.0006
        m.link(pore.outputs[0], bp.inputs['Height'])
        m.link(nm.outputs[0], bp.inputs['Normal'])
        m.link(bp.outputs[0], 'Normal')
    elif n in ('E2A_jersey', 'E2A_shorts'):
        orm = m.node('SeparateColor')
        m.link(m.tex(T(f'{n[4:]}_orm.jpg'), True).outputs[0], orm.inputs[0])
        base = m.mix(1.0, base, m.math('ADD', 0.72, m.math('MULTIPLY', orm.outputs[0], 0.28)), 'MULTIPLY')
        back = m.node('NewGeometry').outputs[6]
        base = m.mix(m.math('MULTIPLY', back, 0.6), base, (0, 0, 0))              # inside of the cloth
        m.set('Sheen Weight', 0.22).set('Sheen Roughness', 0.45).set('Sheen Tint', (*lin('#BFC9DD'), 1)).set('Specular IOR Level', 0.35)
    elif n in ('E2A_trim', 'E2A_trim_waist', 'E2A_sock', 'E2A_accessory'):
        m.set('Sheen Weight', 0.15).set('Specular IOR Level', 0.3)
    elif n == 'E2A_shoe':
        m.set('Coat Weight', 0.35).set('Coat Roughness', 0.2)
    elif n == 'E2A_eye':
        m.set('Coat Weight', 0.6).set('Coat Roughness', 0.04)
    elif n == 'E2A_hair':
        m.set('Specular IOR Level', 0.25)
    elif n == 'E2A_lens':
        m.set('Alpha', 0.14)                                                   # clear glasses, as in Athlete.tsx, not sunglasses
    m.link(base, 'Base Color')
    return m.m


class Athlete:
    def __init__(self, body, folder, look, coll, blur):
        self.body, self.obs, self.weld = body, [], []
        P0 = body.pose(0)
        for part, (P, _) in zip(body.parts, P0):
            # vertices that were split only for the UVs are joined again, so Blender's own normals are smooth across a seam at every shutter time
            key = np.concatenate([np.round(part['pos'] / 2e-5), np.round(part['nor'] * 24)], 1).astype(np.int64)
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            inv = inv.ravel()
            T = inv[part['tris']]
            ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
            uv = np.stack([part['uv'][:, 0], 1 - part['uv'][:, 1]], 1)[part['tris'][ok].ravel()] if part['uv'] is not None else None
            col = part['color'][first][:, :3] if part['color'] is not None else np.ones((len(first), 3))
            o = mesh_object(f'{body.pid}.{part["name"]}', P[first], T[ok], athlete_material(part, body, folder, look), uv, col, coll=coll)
            if blur:
                o.shape_key_add(name='Basis')
                for k, on in (('open', 0.75), ('close', 1.25)):
                    kb = o.shape_key_add(name=k, from_mix=False)
                    for f in (0.75, 1.0, 1.25):
                        kb.value = 1.0 if f == on else 0.0
                        kb.keyframe_insert('value', frame=f)
            self.obs.append(o)
            self.weld.append(first)

    def pose(self, t, sub=None):
        """vertices at play time t; sub = play times at the opening and the closing of the shutter"""
        now = self.body.pose(t)
        at = [self.body.pose(x) for x in sub] if sub else None
        for i, (o, w) in enumerate(zip(self.obs, self.weld)):
            P = now[i][0][w].astype(F).ravel()
            me = o.data
            me.vertices.foreach_set('co', P)
            if me.shape_keys:
                K = me.shape_keys.key_blocks
                K[0].data.foreach_set('co', P)
                for k, A in zip(('open', 'close'), at or (now, now)):
                    K[k].data.foreach_set('co', A[i][0][w].astype(F).ravel())
            me.update()


# ------------------------------------------------------------------------------------------------ ball and net
def ball_object(coll):
    """UV sphere in the axes of the engine's ball; seams and pebbles painted on an equirectangular map with the engine's formula"""
    nu, nv = 96, 48
    u, v = np.meshgrid(np.arange(nu + 1) / nu, np.arange(nv + 1) / nv)
    d = lambda u, v: np.stack([np.sin(np.pi * v) * np.cos(2 * np.pi * u), np.cos(np.pi * v), np.sin(np.pi * v) * np.sin(2 * np.pi * u)], -1)  # three.js axes
    V = from3(d(u, v).reshape(-1, 3) * 0.121)
    i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)).ravel()
    T = np.concatenate([np.stack([i, i + 1, i + nu + 2], 1), np.stack([i, i + nu + 2, i + nu + 1], 1)])
    W, H = 3072, 1536
    U, VV = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H)
    q = np.abs(d(U, VV))
    s = np.minimum(np.minimum(q[..., 0], q[..., 1]), np.abs(q[..., 0] - (0.46 + 0.5 * q[..., 1] ** 2)) * 0.8)
    x = np.clip((s - 0.016) / 0.006, 0, 1)
    seam = 1 - x * x * (3 - 2 * x)
    r = np.random.RandomState(7)
    lo = np.asarray(court_maps.Image.fromarray((r.rand(24, 48) * 255).astype('uint8')).resize((W, H), 3), F) / 255
    C = lin('#C0521A') * (0.88 + 0.22 * lo)[..., None]
    C = C + (np.array([0.012, 0.010, 0.010]) - C) * seam[..., None]
    m = Mat('ball', rough=0.6, spec=0.3)
    m.link(m.tex(array_image('ball', C)).outputs[0], 'Base Color')
    h = m.tex(array_image('ballseam', seam)).outputs[0]
    vor = m.node('TexVoronoi', feature='F1')
    vor.inputs['Scale'].default_value = 330                                        # pebbles of about 3 mm
    co = m.node('TexCoord').outputs[3]
    m.link(co, vor.inputs['Vector'])
    peb = m.math('MULTIPLY', m.math('SUBTRACT', 1, h), m.math('SUBTRACT', 0.5, vor.outputs[0]))
    bp = m.node('Bump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.55, 0.0012
    m.link(m.math('SUBTRACT', m.math('MULTIPLY', peb, 0.5), h), bp.inputs['Height'])
    m.link(bp.outputs[0], 'Normal')
    m.set('Coat Weight', 0.04).set('Coat Roughness', 0.4)
    uv = np.stack([u, 1 - v], -1).reshape(-1, 2)
    o = mesh_object('ball', V, T, m.m, uv[T.ravel()], coll=coll)
    o.rotation_mode = 'QUATERNION'
    return o


def net_mesh(knots, cords, radius):
    """every cord = a six-sided tube"""
    K, C = np.asarray(knots, float), np.asarray(cords)
    A, B = K[C[:, 0]], K[C[:, 1]]
    d = B - A
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    e = np.cross(d, np.where(np.abs(d[:, 2:]) > 0.9, [1.0, 0, 0], [0, 0, 1.0]))
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    f = np.cross(d, e)
    a = np.arange(6) * np.pi / 3
    off = radius * (np.cos(a)[None, :, None] * e[:, None] + np.sin(a)[None, :, None] * f[:, None])
    return np.concatenate([A[:, None] + off, B[:, None] + off], 1).reshape(-1, 3)


def net_tris(n):
    k = np.arange(6)
    one = np.concatenate([np.stack([k, (k + 1) % 6, 6 + (k + 1) % 6], 1), np.stack([k, 6 + (k + 1) % 6, 6 + k], 1)])
    return (one[None] + np.arange(n)[:, None, None] * 12).reshape(-1, 3)


# ------------------------------------------------------------------------------------------------ world
def env_map(light, w=512):
    """the softbox rig of lights.ts (buildEnv + hemisphere light) as an equirectangular image, radiance"""
    e, h = light['env'], w // 2
    u, v = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)
    ph, th = (0.5 - u) * 2 * np.pi, v * np.pi                                       # Blender: u = 0.5 - atan2(y, x) / 2 pi, row 0 = up
    D = np.stack([np.sin(th) * np.cos(ph), np.cos(th), -np.sin(th) * np.sin(ph)], -1)  # play direction -> three.js axes
    L = np.broadcast_to(lin(e['horizon']), D.shape).copy()

    def disc(y, r, c):
        with np.errstate(divide='ignore', invalid='ignore'):
            t = y / D[..., 1]
        L[(t > 0) & (np.hypot(D[..., 0], D[..., 2]) * t < r)] = c

    def quad(p, sx, sy, c):
        p = np.array(p, float)
        z = -p / np.linalg.norm(p)
        x = np.cross([0, 1.0, 0], z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        dn = D @ z
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (p @ z) / dn
        q = D * t[..., None] - p
        L[(t > 0) & (np.abs(q @ x) < sx / 2) & (np.abs(q @ y) < sy / 2)] = c
    disc(19, 36, lin(e['top']))
    disc(-8, 36, lin(e['floor']))
    for i in range(e['boxes']):
        a = (i + 0.5) / e['boxes'] * 2 * np.pi
        quad((np.cos(a) * 9, 14, np.sin(a) * 9), 6, 2.6, lin(e.get('boxColor') or '#FFF8EC') * e['boxK'])
    if e.get('ribbon'):
        for p in ((0, 3.2, 20), (20, 3.2, 0), (0, 3.2, -20), (-20, 3.2, 0)):
            quad(p, 22, 0.8, lin(e['ribbon']) * (e.get('ribbonK') or 2))
    if e.get('front'):
        quad((0, 5, 18), 12, 7, lin('#F2F4FF') * e['front'])
    sky, ground, k = lin(light['hemi'][0]), lin(light['hemi'][1]), light['hemi'][2] / np.pi
    return (L * e['k'] + np.maximum(0, (sky + ground) / 2 + (sky - ground) * 0.75 * D[..., 1:2]) * k).astype(F)


def look_at(o, pos, target):
    o.location = [float(x) for x in pos]
    o.rotation_euler = (mathutils.Vector([float(x) for x in target]) - o.location).to_track_quat('-Z', 'Y').to_euler()


class Scene:
    """everything that does not move is built once; frame(i) moves the rest"""

    def __init__(self, folder, blur=True, look=None, anim=None, lens=True):
        self.folder, self.blur, self.lens = folder, blur, lens
        self.S = json.load(open(os.path.join(folder, 'scene.json')))
        self.look = {**LOOK, **(look or {})}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
        s = self.s = bpy.context.scene
        self.coll = {}
        for n in ('players', 'arena', 'stands'):
            self.coll[n] = bpy.data.collections.new(n)
            s.collection.children.link(self.coll[n])
        self.anim = AN.Anim.load(anim or os.path.join(folder, 'anim.json'))
        self.lit = bpy.data.collections.new('lit')            # receivers of the rim lights
        self.lit.children.link(self.coll['players'])
        self.lit.children.link(self.coll['arena'])
        self.camera()
        self.world()
        self.lights()
        self.court()
        self.arena()
        self.players = [Athlete(Body(k, p, self.anim), folder, self.look, self.coll['players'], blur) for k, p in self.S['players'].items()]
        self.ball = ball_object(self.coll['players'])
        for i, obs in enumerate([p.obs for p in self.players] + [[self.ball]]):          # one number per body for the layers of hold.py, the ball is the last
            for o in obs:
                o.pass_index = i + 1
        n = self.S['net']
        cord = Mat('net', lin('#F6F5F1'), 0.85)
        self.net = mesh_object('net', net_mesh(self.S['frames'][0]['net'], n['cords'], n['radius']), net_tris(len(n['cords'])), cord.m, coll=self.coll['arena'])

    # ---- camera: position, lens and roll of three.js; physical aperture
    def camera(self):
        c = self.cd = bpy.data.cameras.new('cam')
        c.sensor_fit, c.sensor_height = 'VERTICAL', 24.0
        c.clip_start, c.clip_end = 0.05, 200
        self.cam = bpy.data.objects.new('cam', c)
        self.cam.rotation_mode = 'QUATERNION'
        self.s.collection.objects.link(self.cam)
        self.s.camera = self.cam

    def world(self):
        A, w = self.S['arena'], bpy.data.worlds.new('world')
        self.s.world = w
        w.use_nodes = True
        t = w.node_tree
        bg = t.nodes['Background']
        env = t.nodes.new('ShaderNodeTexEnvironment')
        env.image = array_image('env', env_map(self.S['light']) * self.look['env'])
        t.links.new(env.outputs[0], bg.inputs[0])
        see = t.nodes.new('ShaderNodeBackground')
        see.inputs[0].default_value = (*A['bg'], 1)
        mix, lp = t.nodes.new('ShaderNodeMixShader'), t.nodes.new('ShaderNodeLightPath')
        t.links.new(lp.outputs[0], mix.inputs[0])
        t.links.new(bg.outputs[0], mix.inputs[1])
        t.links.new(see.outputs[0], mix.inputs[2])
        t.links.new(mix.outputs[0], t.nodes['World Output'].inputs[0])
        w.cycles.sampling_method, w.cycles.sample_map_resolution = 'MANUAL', 512

    # ---- lights: same colours, directions and strengths; the keys become round lamps whose cone draws the pool of light on the floor
    def lights(self):
        L, focus = self.S['light'], np.array([0, 5.4, 0.0])
        pool, K = L['pool'], self.look
        for i, l in enumerate(L['lights']):
            d = np.array(l['from'], float)
            d /= np.linalg.norm(d)
            key = bool(l.get('shadow'))
            dist = 15.0 if key else np.linalg.norm(l['from'])
            b = bpy.data.lights.new(f'light{i}', 'SPOT')
            b.color = [float(x) for x in lin(l['color'])]
            b.energy = spot_power(l['k'] * (K['key'] if key else K['rim']), dist)
            b.shadow_soft_size = K['key_radius'] * max(0.5, l['shadow'] / 0.045) ** 0.5 if key else 0.7
            b.spot_size = 2 * math.atan(min(pool['r1'], 16) * 0.92 / dist) if key else math.radians(75)
            b.spot_blend = 0.75
            o = bpy.data.objects.new(b.name, b)
            self.s.collection.objects.link(o)
            c = np.array([*(pool.get('c') or [0, 5.2]), 0.0]) if key else focus + [0, 0, 1.0]
            look_at(o, focus + d * dist, c)
            if not key:                                       # flagged off the floor, as in the engine: there they would wash out the shadows of the keys
                o.light_linking.receiver_collection = self.lit
        # a soft lamp beside the camera that only the players see (`body` of the light preset): readable faces, a light in the eyes
        if K['fill']:
            b = bpy.data.lights.new('fill', 'AREA')
            b.shape, b.size, b.color = 'DISK', 1.8, [float(x) for x in lin('#F2F4FF')]
            self.fill = bpy.data.objects.new('fill', b)
            self.s.collection.objects.link(self.fill)
            self.fill.light_linking.receiver_collection = self.coll['players']
        # the stands: the same directions as plain suns (the keys are narrow cones now)
        for i, l in enumerate(sorted(L['lights'], key=lambda l: -l['k'])[:3]):
            b = bpy.data.lights.new(f'stands{i}', 'SUN')
            b.energy, b.angle, b.color = l['k'], 0.15, [float(x) for x in lin(l['color'])]
            o = bpy.data.objects.new(b.name, b)
            self.s.collection.objects.link(o)
            look_at(o, np.array(l['from'], float), (0, 0, 0))
            o.light_linking.receiver_collection = self.coll['stands']

    def maps(self, region, ppm, floor=None):
        """[albedo sRGB, (roughness, height, 0)] as uint8, light of the projection layer; kept beside the export: 3-8 s to compute, 0.1 s to read"""
        S = self.S
        key = hashlib.sha1(json.dumps([S['court'], [round(x, 4) for x in region], round(ppm, 3), floor and os.path.getmtime(os.path.join(self.folder, floor)), 2]).encode()).hexdigest()[:12]
        fn = os.path.join(self.folder, f'court_{key}.npz')
        if not os.path.exists(fn):
            C, r, h, light = court_maps.court_maps(S['court'], region, ppm, self.folder, os.path.join(self.folder, floor) if floor else None, S['floorRect'])
            u8 = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
            srf = np.stack([u8(r), u8(h * 1000 + 0.8), np.zeros_like(u8(r))], -1)      # height in millimetres + 0.8
            np.savez(fn, a=u8(linear_to_srgb(C)), s=srf, **({'l': light.astype(np.float16)} if light is not None else {}))
        with np.load(fn) as z:
            return [z['a'], z['s']], z['l'].astype(F) if 'l' in z else None

    # ---- court: maps evaluated from the signed distances of Court.tsx, sharp where the camera looks, coarse elsewhere
    def court(self):
        S, f0 = self.S, self.S['frames'][0]
        W, H = S['width'], S['height']
        R = np.array([floor_region(f['cam'], W, H) for f in S['frames']])
        reg = [R[:, 0].min(), R[:, 1].max(), R[:, 2].min(), R[:, 3].max()]
        ppm = min(500, 4200 / max(reg[1] - reg[0], reg[3] - reg[2]))
        whole = [-9.7, 9.7, -2.6, 30.6]
        m = self.floor_mat = Mat('court')
        self.floor_reg, self.floor_ppm = reg, ppm
        pos = m.node('NewGeometry').outputs[0]

        def uv(r):
            n = m.node('Mapping', vector_type='POINT')
            n.inputs[1].default_value = (-r[0] / (r[1] - r[0]), -r[2] / (r[3] - r[2]), 0)
            n.inputs[3].default_value = (1 / (r[1] - r[0]), 1 / (r[3] - r[2]), 1)
            m.link(pos, n.inputs[0])
            return n.outputs[0]
        near, far = uv(reg), uv(whole)
        self.floor_nodes = {}
        lo, _ = self.maps(whole, 50)
        hi, light = self.maps(reg, ppm, f0.get('floor'))
        sep = m.node('SeparateXYZ')
        m.link(near, sep.inputs[0])
        ins = m.math('MULTIPLY', m.math('MULTIPLY', m.math('GREATER_THAN', sep.outputs[0], 0), m.math('LESS_THAN', sep.outputs[0], 1)), m.math('MULTIPLY', m.math('GREATER_THAN', sep.outputs[1], 0), m.math('LESS_THAN', sep.outputs[1], 1)))
        out = []
        for k, (name, space) in enumerate((('albedo', 'sRGB'), ('surface', 'Non-Color'))):
            a = m.tex(array_image(f'court.{name}', hi[k], space), uv=near, ext='CLIP')
            b = m.tex(array_image(f'court.{name}.far', lo[k], space), uv=far, ext='EXTEND')
            self.floor_nodes[name] = a
            out.append(m.mix(ins, b.outputs[0], a.outputs[0]))
        m.link(out[0], 'Base Color')
        srf = m.node('SeparateColor')
        m.link(out[1], srf.inputs[0])
        m.link(m.math('MULTIPLY', srf.outputs[0], self.look['floor_rough']), 'Roughness')
        n1 = m.node('TexNoise')
        n1.inputs['Scale'].default_value, n1.inputs['Detail'].default_value = 2.2, 2
        m.link(pos, n1.inputs['Vector'])
        bump = m.node('Bump')
        bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = 0.5, 0.001
        m.link(m.math('ADD', srf.outputs[1], m.math('MULTIPLY', n1.outputs[0], 1.6)), bump.inputs['Height'])   # boards never lie perfectly flat: the mirror breaks a little
        m.link(bump.outputs[0], 'Normal')
        m.set('Coat Weight', self.look['varnish']).set('Coat Roughness', self.look['varnish_rough']).set('Coat IOR', self.look['varnish_ior'])
        if light is not None:
            e = m.tex(array_image('court.light', light), uv=near, ext='CLIP')
            self.floor_nodes['light'] = e
            m.link(e.outputs[0], 'Emission Color')
            m.set('Emission Strength', 1.0)
        v = np.array([[-45, -31, 0], [45, -31, 0], [45, 59, 0], [-45, 59, 0.0]])
        mesh_object('court', v, [[0, 1, 2], [0, 2, 3]], m.m, smooth=False)

    # ---- arena: the meshes of Arena.tsx; people outside the horizontal view are left out
    def arena(self):
        A = self.S['arena']
        B = np.fromfile(os.path.join(self.folder, 'arena.bin'), '<f4')
        get = lambda r: B[r[0]:r[0] + r[1]]
        cams = [f['cam'] for f in self.S['frames']]
        half = math.degrees(math.atan(math.tan(math.radians(cams[0]['fov']) / 2) * self.S['width'] / self.S['height'])) + 9

        def visible(p):
            ok = np.zeros(len(p), bool)
            for c in cams[::12] + cams[-1:]:
                a = np.array(c['target'][:2]) - c['pos'][:2]
                d = p[:, :2] - c['pos'][:2]
                r = np.linalg.norm(d, axis=1)
                ang = np.degrees(np.arccos(np.clip(d @ a / np.maximum(r * np.linalg.norm(a), 1e-9), -1, 1)))
                ok |= (ang < half) & (r > 3.2)
            return ok
        dim, led = self.S['light']['crowd'] * self.look['crowd'], self.look['led']
        ppl, cols, T, at = [], [], [], 0
        for k, e in enumerate(A['meshes']):
            v = get(e['v']).reshape(-1, 3).astype(float)
            t = get(e['i']).astype(int).reshape(-1, 3) if 'i' in e else np.arange(len(v)).reshape(-1, 3)
            M = np.stack([mat_from3(m) for m in get(e['inst']).reshape(-1, 16).astype(float)]) if e['count'] else np.zeros((0, 4, 4))
            if e['key'] in ('crowd', 'seat') and e['count'] > 1 or 'part' in e:
                keep = visible(M[:, :3, 3])
                M = M[keep]
                if not len(M):
                    continue
            else:
                keep = None
            vp = from3(v)
            P = (np.einsum('nij,vj->nvi', M[:, :3, :3], vp) + M[:, None, :3, 3]).reshape(-1, 3)
            P[:, 1] += (k % 8) * 2e-4                                                       # bars of the glass board overlap in one plane: a path tracer would paint that black
            Tk = (t[None] + np.arange(len(M))[:, None, None] * len(v)).reshape(-1, 3)
            if e['key'] in ('crowd', 'seat'):
                if 'part' in e:
                    part = np.clip(get(e['part']).astype(int), 0, 4)
                    c4 = [get(r).reshape(-1, 3)[keep] for r in e['colors']]
                    c4 = np.stack(c4 + [np.full_like(c4[0], 0.05)], 1)
                    C = c4[:, part].reshape(-1, 3)
                else:
                    C = np.broadcast_to(np.array(e['color']), P.shape)
                ppl.append(P); cols.append(C * dim); T.append(Tk + at); at += len(P)
                continue
            uv = np.tile(get(e['uv']).reshape(-1, 2)[t.ravel()], (len(M), 1)) if 'uv' in e else None
            o = mesh_object(f'arena{k}.{e["key"]}', P, Tk, None, uv, smooth=e['key'] in ('rim', 'truss', 'lamp', 'pad'), coll=self.coll['stands' if e['key'] == 'step' else 'arena'])
            col = np.array(e['color'])
            if e['type'] == 'MeshBasicMaterial':
                m = Mat(o.name, (0, 0, 0), 1.0, 0.0)
                m.set('Emission Strength', 1.0)
                if e.get('map'):
                    n = m.tex(os.path.join(self.folder, e['map']))
                    m.link(m.mix(1.0, n.outputs[0], [min(q, 50) * led for q in col], 'MULTIPLY'), 'Emission Color')
                    if e.get('scroll'):
                        mp = m.node('Mapping')
                        m.link(m.node('TexCoord').outputs[2], mp.inputs[0])
                        m.link(mp.outputs[0], n.inputs[0])
                        o['scroll'] = e['scroll']
                        self.scroll = getattr(self, 'scroll', []) + [mp]
                else:
                    m.b.inputs['Emission Color'].default_value = (*[float(q) for q in col], 1)
                    if col.max() > 3:
                        o.visible_diffuse = False                                          # small strong lamps: only camera and varnish see them (no fireflies)
                m.m.cycles.emission_sampling = 'NONE'
            elif e['opacity'] < 1:                                                          # glass board
                m = Mat(o.name)
                tr, gl, mx, fr = m.node('BsdfTransparent'), m.node('BsdfGlossy'), m.node('MixShader'), m.node('Fresnel')
                tr.inputs[0].default_value = (0.86, 0.90, 0.95, 1)
                gl.inputs['Roughness'].default_value = 0.02
                m.link(fr.outputs[0], mx.inputs[0]); m.link(tr.outputs[0], mx.inputs[1]); m.link(gl.outputs[0], mx.inputs[2])
                m.link(mx.outputs[0], m.t.nodes['Material Output'].inputs[0])
            else:
                m = Mat(o.name, col * (dim if e['key'] == 'step' else 1), e['rough'], 0.5, e['metal'])
                if e['key'] == 'rim':
                    m.set('Coat Weight', 0.3)
            o.data.materials.append(m.m)
        if ppl:
            m = Mat('crowd', rough=0.9, spec=0.2)
            m.link(m.node('VertexColor', layer_name='Col').outputs[0], 'Base Color')
            rim = self.S['light'].get('crowdRim')
            if rim:                                                                         # edge light of the LED ribbon, keeps people of a dark arena as silhouettes
                sep = m.node('SeparateXYZ')
                m.link(m.node('NewGeometry').outputs[1], sep.inputs[0])
                m.link(m.math('MULTIPLY', m.math('POWER', m.math('MAXIMUM', sep.outputs[2], 0), 2), rim[1] * 0.5), 'Emission Strength')
                m.b.inputs['Emission Color'].default_value = (*[float(x) for x in lin(rim[0])], 1)
            self.crowd = mesh_object('crowd', np.concatenate(ppl), np.concatenate(T), m.m, col=np.concatenate(cols), coll=self.coll['stands'])

    # ---- per frame
    def frame(self, i):
        f = self.S['frames'][i]
        sub = f['sub']
        c, W = self.cd, self.S['width'] / self.S['height']
        c.lens = lens_mm(f['cam']['fov'])
        a = (f.get('focus') or {}).get('aperture', 0) * self.look['lens'] * f['focus']['dist'] / 5 if f.get('focus') else 0   # the blur of the stands does not depend on the distance of the subject
        c.dof.use_dof = bool(a) and self.lens
        if c.dof.use_dof:
            c.dof.focus_distance, c.dof.aperture_fstop = f['focus']['dist'], c.lens / 1000 / a
        key = lambda o, at: (o.keyframe_insert('location', frame=at), o.keyframe_insert('rotation_quaternion', frame=at))
        for at, g in ((0.75, sub[0]), (1.25, sub[1]), (1.0, f)):
            M = mathutils.Matrix(camera_matrix(g['cam']).tolist())
            q = M.to_quaternion()
            if at != 0.75 and q.dot(self.cam.rotation_quaternion) < 0:
                q.negate()
            self.cam.location, self.cam.rotation_quaternion = M.to_translation(), q
            if self.blur:
                key(self.cam, at)
            x, y, z, w = g['ballQ']
            q = mathutils.Quaternion((w, x, y, z))
            if at != 0.75 and q.dot(self.ball.rotation_quaternion) < 0:
                q.negate()
            self.ball.location, self.ball.rotation_quaternion = g['ball'], q
            if self.blur:
                key(self.ball, at)
        if getattr(self, 'fill', None):
            M, d = camera_matrix(f['cam']), max(2.0, (f.get('focus') or {}).get('dist') or 5.0)
            tgt = M[:3, 3] - M[:3, 2] * d
            look_at(self.fill, M[:3, 3] - M[:3, 0] * 1.7 + np.array([0, 0, 1.3]), tgt)
            self.fill.data.energy = self.look['fill'] * self.S['light'].get('body', 1) * math.pi * ((np.array(self.fill.location) - tgt) ** 2).sum()
        for p in self.players:
            p.pose(f['t'], [sub[0]['t'], sub[1]['t']] if self.blur else None)
        me, n = self.net.data, self.S['net']
        me.vertices.foreach_set('co', net_mesh(f['net'], n['cords'], n['radius']).astype(F).ravel())
        me.update()
        for mp in getattr(self, 'scroll', []):
            mp.inputs[1].default_value[0] = (f['clip'] - self.S['frames'][0]['clip']) * 0.022
        if 'light' in self.floor_nodes and i and f.get('floor'):
            hi, light = self.maps(self.floor_reg, self.floor_ppm, f['floor'])
            self.floor_nodes['albedo'].image = array_image('court.albedo', hi[0], 'sRGB')
            self.floor_nodes['light'].image = array_image('court.light', light)
        self.s.frame_set(1)
        return f
