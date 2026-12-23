"""E2A Graphics Engine V2: baked animation (e2a.anim/v1) -> USD, FBX or Alembic, for Unreal Engine, Maya, Houdini or another Blender.

  /opt/venv-bpy/bin/python tools/gev2/cycles/exchange.py gev2-iso out.usdc [--players O2,X2] [--t0 2 --t1 4] [--fps 30] [--verify]
      out.usdc / .usdz   UsdSkel: one skeleton, one skinned mesh set and blend shapes per player, ball as a moving sphere
      out.fbx            the same as skeletal meshes with one take (what Unreal's importer expects; needs the add-on io_scene_fbx, part of Blender)
      out.abc            points per frame, no skeleton: for a render elsewhere, not for editing
  --verify imports the file again and compares every bone of every player with the forward kinematics of anim.py (millimetres).
Metres, z up, y towards half court. Names of bones and materials are those of CONTRACTS.md. No rendering: no lock needed.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a4pose import AN, PUB, slerp  # noqa: E402
import bpy  # noqa: E402
import mathutils  # noqa: E402
import numpy as np  # noqa: E402

PROFILE = {1: 'base', 2: 'escolta', 3: 'alero', 4: 'ala-pivot', 5: 'pivot'}      # cast.ts a4Of


def quat(q):
    return mathutils.Quaternion((q[3], q[0], q[1], q[2]))


def sample(track, fps, n, t):
    f = min(max(t * fps, 0), n - 1)
    i = min(int(f), n - 2)
    u = f - i
    mix = lambda x: x[i] * (1 - u) + x[i + 1] * u
    return slerp(track.q[i], track.q[i + 1], u), mix(track.hips), {k: float(track.morph[j, i] * (1 - u) + track.morph[j, i + 1] * u) for j, k in enumerate(track.morph_names)}


def add_player(pid, A, times):
    prof = PROFILE[int(''.join(c for c in pid if c.isdigit()) or 1)]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PUB, f'gev2/athletes/a4_{prof}.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    for o in new:                                                  # bone display shapes of the importer
        if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers):
            bpy.data.objects.remove(o)
    arm.name = pid
    for o in arm.children:
        o.name = f'{pid}_{o.name.split(".")[0]}'
    tr = A.players[pid]
    arm.scale = (tr.sc,) * 3
    rig = AN.Rig(os.path.join(PUB, f'gev2/athletes/a4-{prof}.rig.json'))
    B = {b.name: b.matrix_local.copy() for b in arm.data.bones}
    keys = [k for o in arm.children if o.type == 'MESH' and o.data.shape_keys for k in o.data.shape_keys.key_blocks]
    for b in arm.pose.bones:
        b.rotation_mode = 'QUATERNION'
    last = {}
    for f, t in enumerate(times):
        q, hips, morph = sample(tr, A.fps, A.n, t)
        P = {}
        for i in rig.order:
            n, pb = rig.names[i], arm.pose.bones[rig.names[i]]
            R = (quat(q[i]) @ quat(rig.R[i]).inverted()).to_matrix() @ B[n].to_3x3().normalized()
            par = pb.parent.name if pb.parent else None
            pos = mathutils.Vector(hips / tr.sc) if par is None else P[par] @ (B[par].inverted() @ B[n].translation)
            P[n] = mathutils.Matrix.Translation(pos) @ R.to_4x4()
            basis = (P[par] @ B[par].inverted() @ B[n] if par else B[n]).inverted() @ P[n]
            r = basis.to_quaternion()
            if n in last and r.dot(last[n]) < 0:
                r.negate()
            last[n] = pb.rotation_quaternion = r
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if par is None:
                pb.location = basis.translation
                pb.keyframe_insert('location', frame=f)
        for k in keys:
            if k.name in morph:
                k.value = min(1, max(0, morph[k.name]))
                k.keyframe_insert('value', frame=f)
    return arm


def heads(objs, frames):
    """{armature name: (frames, bones, 3)} in play space"""
    s, out = bpy.context.scene, {o.name: [] for o in objs}
    for f in frames:
        s.frame_set(f)
        for o in objs:
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            out[o.name].append({b.name: np.array(e.matrix_world @ b.head) for b in e.pose.bones})
    return out


def verify(path, A, pids, times, truth):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ext = os.path.splitext(path)[1]
    if ext == '.fbx':
        bpy.ops.wm.fbx_import(filepath=path) if hasattr(bpy.ops.wm, 'fbx_import') else bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.abc':
        bpy.ops.wm.alembic_import(filepath=path)
    else:
        bpy.ops.wm.usd_import(filepath=path)
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    rep = {'file_mb': round(os.path.getsize(path) / 1e6, 2), 'armatures': len(arms), 'meshes': len(meshes), 'blend_shapes': sum(len(o.data.shape_keys.key_blocks) - 1 for o in meshes if o.data.shape_keys)}
    if not arms:
        return rep
    pick = sorted({0, len(times) // 3, len(times) // 2, len(times) - 1})
    off = 1 if ext == '.fbx' and bpy.context.scene.frame_start == 1 else 0
    H, worst, all_ = heads(arms, [f + off for f in pick]), 0, []
    norm = lambda n: n.replace('.', '_')
    for o in arms:
        pid = next(p for p in pids if o.name.startswith(p) or (o.parent and o.parent.name.startswith(p)))
        for j, f in enumerate(pick):
            got = {norm(k): v for k, v in H[o.name][j].items()}
            for n, p in truth[pid][f].items():
                if norm(n) in got:
                    all_.append(np.linalg.norm(got[norm(n)] - p) * 1000)
    rep.update(bones_checked=len(all_), error_mm_median=round(float(np.median(all_)), 3), error_mm_max=round(float(np.max(all_)), 3))
    return rep


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('anim'); p.add_argument('out'); p.add_argument('--players'); p.add_argument('--t0', type=float, default=0); p.add_argument('--t1', type=float); p.add_argument('--fps', type=float, default=30); p.add_argument('--verify', action='store_true')
    a = p.parse_args()
    f = a.anim if os.path.exists(a.anim) else os.path.join(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), f'{a.anim}.anim.json')
    A = AN.Anim.load(f)
    pids = a.players.split(',') if a.players else list(A.players)
    t1 = min(A.duration, a.t1 if a.t1 is not None else A.duration)
    times = [a.t0 + i / a.fps for i in range(int(round((t1 - a.t0) * a.fps)) + 1)]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    for m in ('io_scene_gltf2', 'io_scene_fbx'):
        addon_utils.enable(m)
    s = bpy.context.scene
    s.unit_settings.system, s.render.fps = 'METRIC', int(round(a.fps))
    s.frame_start, s.frame_end = 0, len(times) - 1
    arms = {k: add_player(k, A, times) for k in pids}
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.121, segments=32, ring_count=16)
    ball = bpy.context.object
    ball.name, ball.rotation_mode = 'ball', 'QUATERNION'
    for i, t in enumerate(times):
        fr = min(int(round(t * A.fps)), A.n - 1)
        ball.location = A.ball.pos[fr]
        ball.keyframe_insert('location', frame=i)
        if A.ball.spin is not None:
            ball.rotation_quaternion = quat(A.ball.spin[fr])
            ball.keyframe_insert('rotation_quaternion', frame=i)
    # what every bone should do: forward kinematics of the baked file with the skeleton of the mesh
    truth = {}
    for k in pids:
        rig = AN.Rig(os.path.join(PUB, f'gev2/athletes/a4-{PROFILE[int("".join(c for c in k if c.isdigit()) or 1)]}.rig.json'))
        S = [sample(A.players[k], A.fps, A.n, t) for t in times]
        P = rig.fk(np.stack([x[0] for x in S]), np.stack([x[1] for x in S]), A.players[k].sc)
        truth[k] = [dict(zip(rig.names, P[i])) for i in range(len(times))]
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ext = os.path.splitext(out)[1]
    if ext == '.fbx':
        bpy.ops.export_scene.fbx(filepath=out, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim_simplify_factor=0.0, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, axis_forward='-Y', axis_up='Z', use_mesh_modifiers=False)
    elif ext == '.abc':
        bpy.ops.wm.alembic_export(filepath=out, start=0, end=len(times) - 1)
    else:
        bpy.ops.wm.usd_export(filepath=out, export_animation=True, export_armatures=True, export_shapekeys=True, export_materials=True, export_textures_mode='NEW')
    rep = {'file': out, 'players': pids, 'frames': len(times)}
    rep.update(verify(out, A, pids, times, truth) if a.verify else {'file_mb': round(os.path.getsize(out) / 1e6, 2)})
    print(json.dumps(rep))
