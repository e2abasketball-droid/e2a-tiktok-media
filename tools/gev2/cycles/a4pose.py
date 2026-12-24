"""E2A Graphics Engine V2 / Cycles: the A4 athletes of one play time as triangles in play space, posed exactly as Athlete.tsx poses them
(world rotation per bone, hips, correctives, face, linear blend skinning, hem motion of the cloth). numpy only.
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'athletes'), os.path.join(HERE, '..')]
from a4lib import pose_glb, read_glb  # noqa: E402
import anim as AN  # noqa: E402
from cspace import from3, to3  # noqa: E402

PUB = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'template', 'public'))


def hem_attributes(path):
    """{mesh name: (hem, ease)} of the garments: how far a vertex follows the cloth motion, and its room towards the body"""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    js, bin_ = json.loads(b[20:20 + n]), b[28 + n:]

    def acc(i):
        a = js['accessors'][i]
        v = js['bufferViews'][a['bufferView']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        dt = np.dtype({5121: 'u1', 5123: '<u2', 5126: '<f4'}[a['componentType']])
        st = v.get('byteStride') or dt.itemsize
        x = np.ndarray((a['count'],), dt, bin_, o, (st,)).astype(float)
        return x / {5121: 255, 5123: 65535}[a['componentType']] if a.get('normalized') else x
    return {m['name']: (acc(q['attributes']['_E2A_HEM']), acc(q['attributes']['_E2A_EASE'])) for m in js['meshes'] for q in m['primitives'] if '_E2A_HEM' in q['attributes']}


def cloth(P, N, hem, ease, c, hips, sc, panel):
    """hem motion of Athlete.tsx (CLOTH_VERT). P, N play space; c = sway x y z, twist, flutter, phase"""
    p, n, pel, sway = to3(P) / sc, to3(N), to3(hips) / sc, to3(c[:3]) / sc
    r = p[:, [0, 2]] - pel[[0, 2]]
    a = c[3] * hem
    rr = np.stack([r[:, 0] * np.cos(a) + r[:, 1] * np.sin(a), -r[:, 0] * np.sin(a) + r[:, 1] * np.cos(a)], 1)
    d = np.stack([rr[:, 0] - r[:, 0], np.zeros(len(p)), rr[:, 1] - r[:, 1]], 1) + sway * hem[:, None]
    s2, rl = sway[[0, 2]], np.maximum(np.linalg.norm(r, axis=1), 1e-9)
    sl = np.linalg.norm(s2)
    if sl > 1e-5:
        d[:, [0, 2]] += s2 * (hem * panel * (r @ s2) / (rl * sl) * min(1, sl / 0.03))[:, None]
    d += n * (c[4] / sc * hem * np.sin(6 * np.arctan2(-r[:, 1], r[:, 0]) + 2 * np.pi * (c[5] % 1)))[:, None]
    dl, lim = np.linalg.norm(d, axis=1), 0.06 / sc * hem
    d *= np.minimum(1, lim / np.maximum(dl, 1e-9))[:, None]
    nh = n[:, [0, 2]]
    nl = np.linalg.norm(nh, axis=1)
    nh = nh / np.maximum(nl, 1e-9)[:, None]
    inward = -(d[:, [0, 2]] * nh).sum(1)
    push = np.where(nl > 1e-5, np.maximum(0, inward - 0.85 * ease), 0)
    d[:, [0, 2]] += nh * push[:, None]
    return from3((p + d) * sc)


def slerp(a, b, u):
    d = (a * b).sum(-1, keepdims=True)
    b = np.where(d < 0, -b, b)
    d = np.clip(np.abs(d), 0, 1)
    th = np.arccos(d)
    s = np.sin(th)
    near = s < 1e-5
    s = np.where(near, 1, s)
    return AN.qnorm(np.where(near, a * (1 - u) + b * u, (a * np.sin((1 - u) * th) + b * np.sin(u * th)) / s))


def character_morphs(c):
    """morph weights of a character: face recipe and hair pressed by the headband. Same rule as `lookMorphs` in template/src/gev2/cast.ts; `face` is a
    name ('f3') or a mix ({'f4': 0.6, 'f2': 0.4}); f1 is baked into the body and has no target of its own"""
    c = c or {}
    f = c.get('face') or {}
    o = {(k if k.startswith('face.') else 'face.' + k): float(w) for k, w in ({f: 1.0} if isinstance(f, str) else f).items()}
    if 'Headband' in (c.get('wear') or []):
        o['band'] = 1.0
    return o


class Body:
    """one player: parts = [{name, node, material, tris, uv, color}], pose(t) -> [(P, N)] in the same order"""

    def __init__(self, pid, pl, anim):
        self.pid, self.pl, self.track, self.fps, self.n = pid, pl, anim.players[pid], anim.fps, anim.n
        path = lambda s: os.path.join(PUB, s)
        G = read_glb(path(pl['glb']))
        keep = lambda p: pl['ownHair'] or 'E2A_Hair' not in (p['node'], p['name'])
        self.sets = [{**G, 'prims': [p for p in G['prims'] if keep(p)]}]
        if pl['extras']:
            X = read_glb(path(pl['extrasGlb']))
            self.sets.append({**X, 'prims': [p for p in X['prims'] if p['node'] in pl['extras'] or p['name'] in pl['extras']]})
        self.rig = AN.Rig(path(pl['rig']))
        self.hem = hem_attributes(path(pl['glb']))
        self.look = character_morphs(pl.get('character'))
        self.parts = [p for s in self.sets for p in s['prims']]

    def state(self, t):
        a = self.track
        f = min(max(t * self.fps, 0), self.n - 1)
        i = min(int(f), self.n - 2)
        u = f - i
        mix = lambda x: x[i] * (1 - u) + x[i + 1] * u
        morph = {k: float(mix(a.morph[j])) for j, k in enumerate(a.morph_names)}
        morph.update(self.look)
        return slerp(a.q[i], a.q[i + 1], u), mix(a.hips), morph, mix(a.cloth)

    def pose(self, t):
        q, hips, morph, cl = self.state(t)
        out = []
        for s in self.sets:
            for pr, P, N in pose_glb(s, self.rig, q, hips, self.pl['sc'], morph):
                h = self.hem.get(pr['name'])
                if h is not None:
                    top = 'Jersey' in pr['name']
                    P = cloth(P, N, h[0], h[1], cl[0 if top else 1], hips, self.pl['sc'], 0.15 if top and pr['material'] in ('E2A_jersey', 'E2A_trim') else 0)
                out.append((P, N))
        return out
