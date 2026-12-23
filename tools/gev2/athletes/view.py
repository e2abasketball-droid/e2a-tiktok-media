"""E2A Graphics Engine V2 / athletes "A4": pose viewer (Blender Cycles CPU, headless).

Loads a GLB, applies one frame of an e2a.anim/v1 file exactly as template/src/t3d/SkinnedAthlete.tsx does (world rotation per bone
relative to the rest pose, hips position, corrective morph weights, linear blend skinning) and renders it in a neutral studio.

  /opt/venv-bpy/bin/python tools/gev2/athletes/view.py spec.json        (wrap with tools/gev2/lock.sh when it takes > 20 s)

spec = {"out": "x.jpg", "res": [480, 854], "samples": 32, "finish": "semi", "bg": 0.55,
        "cam": {"target": [0, 0, 1.0], "dist": 5, "az": 0, "el": 6, "lens": 60},          az 0 = in front of the athlete
        "athletes": [{"glb": "...", "rig": "...", "anim": "...", "pid": "O1", "frame": 120, "at": [0, 0], "yaw": null, "char": "c1", "kit": "white", "number": "23"}]}
A list of specs in one file renders them one after the other (one Blender start).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import *  # noqa
import a4mat
import bpy
import mathutils


def reset(res, samples, bg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 6
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.threads_mode = 'FIXED'; s.render.threads = 4
    s.render.resolution_x, s.render.resolution_y = res
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 93
    s.view_settings.view_transform = 'AgX' if False else 'Standard'
    s.view_settings.look = 'None'
    w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (bg, bg, bg * 1.03, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    return s


def area(name, loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = col
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def studio(center, R, floor=True, floor_col=0.42):
    """key / fill / two rims, placed relative to the camera azimuth (R = camera basis in the floor plane)"""
    c = np.array(center)
    f, r = R  # f: from the subject to the camera (floor plane), r: camera right
    p = lambda a, b, z: (c + f * a + r * b + np.array([0, 0, z])).tolist()
    area('key', p(3.2, -2.4, 3.0), c.tolist(), 1.6, 150, (1.0, 0.965, 0.92))
    area('fill', p(3.0, 3.2, 1.2), c.tolist(), 2.6, 42, (0.90, 0.95, 1.0))
    area('rimL', p(-2.8, -2.4, 2.6), c.tolist(), 1.2, 120, (0.95, 0.97, 1.0))
    area('rimR', p(-2.8, 2.6, 2.4), c.tolist(), 1.2, 100, (0.95, 0.97, 1.0))
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(c[0], c[1], 0))
        m = bpy.data.materials.new('floor'); m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (floor_col, floor_col, floor_col * 1.02, 1); b.inputs['Roughness'].default_value = 0.75
        bpy.context.object.data.materials.append(m)


def add_mesh(name, P, N, T, UV, mat, color=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(), [], T.tolist())
    me.update()
    if UV is not None:
        ul = me.uv_layers.new(name='UVMap')
        uv = np.stack([UV[:, 0], 1 - UV[:, 1]], 1)[T.ravel()]
        ul.data.foreach_set('uv', uv.ravel().astype(np.float32))
    if color is not None:
        ca = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
        c4 = np.ones((len(P), 4), np.float32); c4[:, :3] = color[:, :3]
        ca.data.foreach_set('color', c4.ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
    me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


_anims, _glbs = {}, {}


def posed(a):
    """[(prim, P, N)] of one athlete spec in the studio (body centred on `at`, facing -y when yaw is null = turned to the camera)"""
    if a['glb'] not in _glbs:
        _glbs[a['glb']] = read_glb(a['glb'])
    G = _glbs[a['glb']]
    rig = AN.Rig(a['rig'])
    if a.get('anim'):
        if a['anim'] not in _anims:
            _anims[a['anim']] = AN.Anim.load(a['anim'])
        A = _anims[a['anim']]
        p = A.players[a['pid']]
        f = a['frame']
        q, hips = p.q[f].copy(), p.hips[f].copy()
        sc = a.get('sc') or p.sc
        morph = {n: float(p.morph[i, f]) for i, n in enumerate(p.morph_names)}
    else:
        q, hips = rig.R.copy(), rig.head[0].copy()
        sc = a.get('sc') or 1.0
        hips = hips * sc
        morph = {}
        for bone, (ax, deg) in (a.get('rot') or {}).items():  # rest pose plus world rotations on a bone and its children (tests)
            Rr = AN.qnorm(np.array([*(np.array(ax, float) / np.linalg.norm(ax) * math.sin(math.radians(deg) / 2)), math.cos(math.radians(deg) / 2)]))
            for i in range(len(rig.names)):
                j = i
                while j >= 0 and rig.names[j] != bone:
                    j = rig.parent[j]
                if j >= 0:
                    q[i] = AN.qmul(Rr, q[i])
    morph.update(a.get('morph') or {})
    if a.get('face'):
        morph['face.' + a['face']] = 1.0
    out = pose_glb(G, rig, q, hips, sc, morph)
    # facing direction of the pelvis in the floor plane (rest = -y)
    d = qmat(q[0]) @ qmat(rig.R[0]).T @ np.array([0, -1.0, 0])
    yaw0 = math.atan2(d[0], -d[1])
    yaw = a.get('yaw')
    ang = -(yaw0) + math.radians(yaw or 0)
    c, s = math.cos(ang), math.sin(ang)
    Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    at = np.array([*(a.get('at') or [0, 0]), 0.0])
    piv = np.array([hips[0], hips[1], 0.0])
    zmin = 0.0
    if a.get('ground', True):  # studio floor under the lowest shoe point (jumps are shown standing on it)
        ref_ = out if 'ground_glb' not in a else pose_glb(read_cached(a['ground_glb']), rig, q, hips, sc, morph)
        zmin = min(P[:, 2].min() for pr, P, N in ref_)
    return [(pr, (P - piv - [0, 0, zmin]) @ Rz.T + at, N @ Rz.T) for pr, P, N in out]


_glb = {}


def read_cached(fn):
    if fn not in _glb:
        _glb[fn] = read_glb(fn)
    return _glb[fn]


def render(spec):
    bg = spec.get('bg', 0.5)
    s = reset(spec.get('res', [480, 854]), spec.get('samples', 32), bg)
    cam = spec.get('cam', {})
    tgt = np.array(cam.get('target', [0, 0, 1.05]), float)
    az, el = math.radians(cam.get('az', 0)), math.radians(cam.get('el', 5))
    f = np.array([math.sin(az), -math.cos(az), 0.0]); r = np.array([math.cos(az), math.sin(az), 0.0])
    pos = tgt + cam.get('dist', 5.5) * (f * math.cos(el) + np.array([0, 0, math.sin(el)]))
    cd = bpy.data.cameras.new('cam'); cd.lens = cam.get('lens', 60); cd.sensor_width = 36; cd.sensor_fit = 'VERTICAL' if spec.get('res', [1, 2])[1] >= spec.get('res', [1, 2])[0] else 'HORIZONTAL'
    if cd.sensor_fit == 'VERTICAL':
        cd.sensor_height = 36
    co = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(co)
    co.location = pos.tolist()
    co.rotation_euler = (mathutils.Vector((tgt - pos).tolist())).to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    studio([tgt[0], tgt[1], tgt[2]] if spec.get('light_on_target') else [tgt[0], tgt[1], 1.1], (f, r), floor=spec.get('floor', True), floor_col=spec.get('floor_col', 0.42))
    for k, a in enumerate(spec['athletes']):
        ctx = {'finish': spec.get('finish', 'semi'), **a, 'uid': k}
        for pr, P, N in posed(a):
            if a.get('hide') and any(pr['name'].startswith(h) for h in a['hide']):
                continue
            if a.get('only') and not any(pr['name'].startswith(h) for h in a['only']):
                continue
            m = a4mat.blender_material(pr['material'], ctx, pr)
            add_mesh(f"{pr['name']}.{k}", P, N, pr['tris'], pr['uv'], m, pr['color'] if not a.get('old') else None)
        if a.get('ball'):
            pass
    s.render.filepath = os.path.abspath(spec['out'])
    os.makedirs(os.path.dirname(s.render.filepath), exist_ok=True)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    import time
    S = json.load(open(sys.argv[1]))
    for sp_ in (S if isinstance(S, list) else [S]):
        t = time.time(); render(sp_); print('rendered', sp_['out'], '%.1fs' % (time.time() - t), flush=True)
