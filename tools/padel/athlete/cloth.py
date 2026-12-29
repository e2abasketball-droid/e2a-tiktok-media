"""E2A Padel Studio: cloth simulation of a play. The garments hang on the moving body: collar and waistband are held, everything else falls, swings and folds.

    /opt/venv-bpy/bin/python tools/padel/athlete/cloth.py template/public/padel/padel002.anim.json S1        -> template/public/padel/cloth/padel002_S1.json + .bin

One player per process (Blender's solver uses one core). Order: shorts on the body, then the T-shirt on the body and the shorts. The result is stored as what the
cloth adds to the skinned garment in the rest space of the athlete: a mean and `RANK` shapes with one row of numbers per frame, so the renderer can ask for any
moment of a slow motion."""
import json
import os
import sys
import time

import bpy
import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'motion'))
from skeleton import ROOT, Skeleton, qconj, qmul, qnorm  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2'))
from anim import Anim  # noqa: E402

PUB = os.path.join(ROOT, 'template', 'public', 'padel')
FPS, LEAD, HOLD, RANK = 60, 40, 24, 48
HANG, GOAL, STIFF = (0.14, 0.38), (0.90, 0.92), 3.0
FABRIC = {'shirt': (36, 34, 16, 1.2), 'shorts': (30, 30, 16, 2.0)}                      # tension, compression, shear, bending
for kv in os.environ.get('CLOTH', '').split(';'):                                       # tests: CLOTH='GOAL=(.7,.7);STIFF=4'
    if kv:
        exec(kv)


def mat(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def top4(W):
    ix = np.argsort(-W, 1)[:, :4]
    w = np.take_along_axis(W, ix, 1)
    return ix, w / w.sum(1, keepdims=True)


class Motion:
    """bones of the take at FPS, with a lead-in from the rest pose"""

    def __init__(self, anim, pid):
        self.sk = sk = Skeleton(pid)
        p, r = anim.players[pid], sk.rig
        step = int(round(anim.fps / FPS))
        assert step * FPS == anim.fps
        q, H = np.asarray(p.q[::step], float), np.asarray(p.hips[::step], float)
        order = [anim.bones.index(n) for n in r.names]
        q = qnorm(q[:, order])
        R0 = np.broadcast_to(r.R, q[0].shape).copy()
        R0[(R0 * q[0]).sum(-1) < 0] *= -1
        u = np.concatenate([np.linspace(0, 1, LEAD), np.ones(HOLD)])
        u = (u * u * (3 - 2 * u))[:, None, None]
        q = np.concatenate([qnorm(R0[None] * (1 - u) + q[:1] * u), q])
        h0 = np.array([H[0, 0], H[0, 1], r.head[0][2] * sk.sc])
        H = np.concatenate([h0[None] * (1 - u[:, 0]) + H[:1] * u[:, 0], H])
        self.n, self.pre, self.sc = len(q), LEAD + HOLD, sk.sc
        self.M = mat(qmul(q, qconj(np.broadcast_to(r.R, q.shape)))) * sk.sc                     # rest -> world, linear part
        P = r.fk(q, H, sk.sc)
        self.t = P - np.einsum('nbij,bj->nbi', self.M, r.head)
        mo = np.asarray(p.morph)[:, ::step]
        self.morph = {k: np.concatenate([u[:, 0, 0] * mo[i, 0], mo[i]]) for i, k in enumerate(p.morph_names)}

    def skin(self, V, ix, w, f, corr=None):
        V = V if corr is None else V + sum(self.morph[k][f] * c for k, c in corr.items() if abs(self.morph[k][f]) > 1e-4)
        x = np.zeros_like(V)
        for j in range(ix.shape[1]):
            x += w[:, j:j + 1] * (np.einsum('vij,vj->vi', self.M[f][ix[:, j]], V) + self.t[f][ix[:, j]])
        return x

    def unskin(self, X, V, ix, w, f):
        A = np.einsum('vk,vkij->vij', w, self.M[f][ix])
        b = np.einsum('vk,vki->vi', w, self.t[f][ix])
        return np.linalg.solve(A, (X - b)[..., None])[..., 0] - V


def pc2(path, frames):
    a = np.asarray(frames, '<f4')
    with open(path, 'wb') as f:
        f.write(b'POINTCACHE2\0' + np.array([1, a.shape[1]], '<i4').tobytes() + np.array([1.0, 1.0], '<f4').tobytes() + np.array([len(a)], '<i4').tobytes())
        f.write(a.tobytes())


def obj(name, V, F, cache):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], np.asarray(F).tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('cache', 'MESH_CACHE')
    m.cache_format, m.filepath, m.frame_start = 'PC2', cache, 1
    return o


def collider(o, thick, friction):
    o.modifiers.new('hit', 'COLLISION')
    c = o.collision
    c.thickness_outer, c.thickness_inner, c.cloth_friction, c.damping = thick, 0.03, friction, 0.3
    c.use_culling = False


def cloth(o, pin, kind, quality):
    g = o.vertex_groups.new(name='pin')
    for i, w in enumerate(pin):
        if w > 1e-3:
            g.add([i], float(w), 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH')
    s, c = m.settings, m.collision_settings
    s.quality, s.mass, s.air_damping, s.time_scale = quality, 0.12 if kind == 'shirt' else 0.15, 1.2, 1.0
    s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness = FABRIC[kind]
    s.tension_damping, s.compression_damping, s.shear_damping, s.bending_damping = 6, 6, 5, 0.6
    s.vertex_group_mass, s.pin_stiffness = 'pin', STIFF
    c.use_collision, c.collision_quality, c.distance_min, c.use_self_collision, c.impulse_clamp = True, 3, 0.004, False, 0
    m.point_cache.frame_start, m.point_cache.frame_end = 1, bpy.context.scene.frame_end
    return m


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def run(anim_path, pid, frames=None):
    t0 = time.time()
    anim = Anim.load(anim_path)
    M = Motion(anim, pid)
    n = min(M.n, frames + M.pre) if frames else M.n
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, n
    tmp = f"/tmp/padel_cloth_{pid}{os.environ.get('SUFFIX', '')}"
    os.makedirs(tmp, exist_ok=True)
    B, G = np.load(os.path.join(PUB, 'athletes', f'body_{pid}.npz')), np.load(os.path.join(PUB, 'athletes', f'garment_{pid}.npz'))
    names = M.sk.rig.names
    V, F, W = B['V'], B['F'], B['W']
    off = [names.index(b) for b in names if b.startswith(('head', 'hand', 'foot', 'toe', 'finger', 'thumb'))]
    keep = (W[:, off].sum(1) < 0.5) & (V[:, 2] > 0.60) & (V[:, 2] < 1.86)
    fk = F[keep[F].all(1)]
    used = np.unique(fk)
    new = np.full(len(V), -1)
    new[used] = np.arange(len(used))
    ix, w = top4(W[used])
    corr = {str(k): B['corr'][i][used] for i, k in enumerate(B['corr_names'])}
    body = np.stack([M.skin(V[used], ix, w, f, corr) for f in range(n)])
    pc2(f'{tmp}/body.pc2', body)
    collider(obj('body', body[0], new[fk], f'{tmp}/body.pc2'), 0.0035, 6)
    out = {}
    for kind in ('shorts', 'shirt'):
        gV, gT, gW, d = (G[f'{kind}_{a}'] for a in ('V', 'T', 'W', 'd'))
        gi, gw = top4(gW)
        base = np.stack([M.skin(gV, gi, gw, f) for f in range(n)])
        pc2(f'{tmp}/{kind}.pc2', base)
        if kind == 'shorts':
            pin = np.maximum(1 - smooth(0.035, 0.085, d[:, 0]), 0)
            keep_sim = np.ones(len(gV))
        else:
            # cut and sewing keep a T-shirt on the shoulders: there the solver may only add folds. Below the chest it is free
            held = 1 - smooth(HANG[0], HANG[1], gV[:, 2].max() - gV[:, 2])
            arm = gV[d[:, 1] < 0.395]
            cap = 1 - smooth(0.02, 0.12, cKDTree(arm).query(gV)[0])
            pin = np.maximum.reduce([1 - smooth(0.018, 0.070, d[:, 0]), GOAL[0] * held, GOAL[1] * cap])
            top = 1 - smooth(0.05, 0.20, gV[:, 2].max() - gV[:, 2])
            keep_sim = 1 - np.maximum(top, cap * smooth(0.08, 0.20, d[:, 1])) * 0.88
        o = obj(kind, base[0], gT, f'{tmp}/{kind}.pc2')
        cloth(o, pin, kind, 7)
        X = np.zeros((n, len(gV), 3), np.float32)
        for f in range(n):
            sc.frame_set(f + 1)
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            a = np.zeros(len(gV) * 3, np.float32)
            e.data.vertices.foreach_get('co', a)
            X[f] = a.reshape(-1, 3)
        print(pid, kind, f'{n} frames {time.time() - t0:.0f}s', 'largest offset from the skinned garment %.1f cm' % (100 * np.abs(X[M.pre:] - base[M.pre:]).max()), 'finite', bool(np.isfinite(X).all()), flush=True)
        if kind == 'shorts':                                                     # the T-shirt hangs over the shorts that were just simulated
            pc2(f'{tmp}/shorts_sim.pc2', X)
            bpy.data.objects.remove(o)
            collider(obj('shorts_hit', X[0].astype(float), gT, f'{tmp}/shorts_sim.pc2'), 0.003, 4)
        D = np.stack([M.unskin(X[f].astype(float), gV, gi, gw, f) for f in range(M.pre, n)])
        k = np.array([1, 4, 6, 4, 1.0]) / 16                                     # solver noise above ~15 Hz is not cloth
        D = sum(k[j + 2] * D[np.clip(np.arange(len(D)) + j, 0, len(D) - 1)] for j in range(-2, 3))
        out[kind] = D * keep_sim[None, :, None]
    np.savez(f'{tmp}/sim.npz', **{k: v.astype(np.float32) for k, v in out.items()})
    pack(anim_path, pid, out)


def pack(anim_path, pid, out):
    buf, js = bytearray(), {'fps': FPS, 'frames': len(out['shirt']), 'rank': RANK, 'parts': {}}

    def put(a, t):
        a = np.ascontiguousarray(a).astype(t)
        while len(buf) % 4:
            buf.append(0)
        o = len(buf)
        buf.extend(a.tobytes())
        return [o, int(a.size)]

    three = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
    for k in ('shirt', 'shorts'):
        D = three(out[k])
        n, m = D.shape[:2]
        A = D.reshape(n, -1)
        mu = A.mean(0)
        C = (A - mu) @ (A - mu).T
        val, vec = np.linalg.eigh(C)
        U = vec[:, ::-1][:, :RANK]
        S = U.T @ (A - mu)                                                      # rank x 3m, orthogonal rows
        if S.shape[0] < RANK:
            S, U = np.pad(S, ((0, RANK - S.shape[0]), (0, 0))), np.pad(U, ((0, 0), (0, RANK - U.shape[1])))
        amp = np.abs(S).max(1, keepdims=True) + 1e-12
        err = np.abs(U @ S + mu - A).reshape(n, m, 3)
        q = np.round(S / amp * 32000)
        js['parts'][k] = {'n': m, 'scale': 1 / 32000, 'mean': put(mu, '<f4'), 'shapes': put(q, '<i2'), 'coef': put(U * amp.T, '<f4')}
        print(pid, k, f'shapes: error mean {1000 * err.mean():.2f} mm, 99.9 % {1000 * np.quantile(err, 0.999):.1f} mm, max {1000 * err.max():.1f} mm (rig units)')
    name = os.path.basename(anim_path).replace('.anim.json', '') + os.environ.get('SUFFIX', '')
    p = os.path.join(PUB, 'cloth', f'{name}_{pid}')
    open(p + '.bin', 'wb').write(bytes(buf))
    json.dump(js, open(p + '.json', 'w'))
    print(pid, 'saved', p, f'{len(buf) / 1e6:.1f} MB')


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
