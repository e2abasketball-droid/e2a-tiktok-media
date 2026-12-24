"""E2A Graphics Engine V2 / Cycles: two meshes in the same plane, as the camera sees them. three.js hides such places with the draw order, a path
tracer paints them black (corners of the backboard frame). Only geometry: no render, no lock; run it before paying for a picture of a new arena.

  /opt/venv-bpy/bin/python tools/gev2/cycles/check.py <export dir> [--frame 0] [--step 6 pixels] [--gap 0.00005 m]
"""
import argparse
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def triangles(obs, dg):
    """(vertices, faces, object number per face) of evaluated objects in world space"""
    V, T, own, at = [], [], [], 0
    for k, o in enumerate(obs):
        m = o.evaluated_get(dg).to_mesh()
        m.calc_loop_triangles()
        v, t = np.empty(len(m.vertices) * 3, 'f4'), np.empty(len(m.loop_triangles) * 3, 'i4')
        m.vertices.foreach_get('co', v); m.loop_triangles.foreach_get('vertices', t)
        M = np.array(o.matrix_world)
        V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); T.append(t.reshape(-1, 3) + at)
        own.append(np.full(len(t) // 3, k)); at += len(v) // 3
    return np.concatenate(V), np.concatenate(T), np.concatenate(own)


def coplanar(tree, own, eye, D, gap):
    """per ray: None or the two object numbers that lie in one plane at the first hit"""
    from mathutils import Vector
    out = []
    for d in D:
        p, n, f, _ = tree.ray_cast(eye, Vector(d))
        pair = None
        if p is not None:
            for _, m, g, _ in tree.find_nearest_range(p, gap):
                if own[g] != own[f] and abs(n.dot(m)) > 0.999:
                    pair = tuple(sorted((int(own[f]), int(own[g]))))
                    break
        out.append(pair)
    return out


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('folder')
    for k, v, t in (('--frame', 0, int), ('--step', 6, int), ('--gap', 5e-5, float)):
        a.add_argument(k, type=t, default=v)
    a = a.parse_args()
    from bscene import Scene, bpy
    from cspace import camera_matrix
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    sc = Scene(a.folder, blur=False)
    sc.frame(a.frame)
    dg = bpy.context.evaluated_depsgraph_get()
    obs = [o for c in ('arena', 'stands', 'players') for o in sc.coll[c].objects if o.type == 'MESH' and o.name != 'crowd']
    V, T, own = triangles(obs, dg)
    tree = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)
    cam, W, H = sc.S['frames'][a.frame]['cam'], sc.S['width'], sc.S['height']
    M, f = camera_matrix(cam), H / 2 / np.tan(np.radians(cam['fov']) / 2)
    y, x = np.mgrid[a.step // 2:H:a.step, a.step // 2:W:a.step]
    D = np.stack([(x.ravel() - W / 2) / f, (H / 2 - y.ravel()) / f, -np.ones(x.size)], 1) @ M[:3, :3].T
    r = coplanar(tree, own, Vector(M[:3, 3]), D / np.linalg.norm(D, axis=1)[:, None], a.gap)
    n = Counter(p for p in r if p)
    print(f'{len(r)} rays, {sum(n.values())} of them hit two meshes in one plane')
    for (i, j), c in n.most_common(12):
        q = [k for k, p in enumerate(r) if p == (i, j)][0]
        print(f'  {obs[i].name:24s} {obs[j].name:24s} {c:5d} rays, first at pixel {x.ravel()[q]}, {y.ravel()[q]}')
    raise SystemExit(bool(n))
