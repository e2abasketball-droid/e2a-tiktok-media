"""E2A Padel Studio: T-shirt and shorts of an athlete for the renderer (static part: cut, skin weights, distances to the hems).

    /opt/venv-bpy/bin/python tools/padel/athlete/export_wear.py [S1 ...]     -> template/public/padel/cloth/wear_<id>.json + .bin

Little-endian blocks listed in the json: positions (three.js axes, rig units), triangles, four bones and weights per vertex, distances to the edges
(collar / sleeve / hem, waist / leg), and per vertex of the drawn body how deep it lies under the clothes (skin that is covered is not drawn)."""
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gev2', 'athletes'))
from a4lib import read_glb  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PUB = os.path.join(ROOT, 'template', 'public', 'padel', 'athletes')
OUT = os.path.join(ROOT, 'template', 'public', 'padel', 'cloth')


def export(pid):
    prof = json.load(open(os.path.join(HERE, 'players.json')))[pid]['body']
    g = np.load(os.path.join(PUB, f'garment_{pid}.npz'))
    rig = json.load(open(os.path.join(PUB, f'a4-{prof}.rig.json')))
    G = read_glb(os.path.join(PUB, f'a4_{prof}.glb'))
    names = [b['name'] for b in rig['bones']]
    buf, js = bytearray(), {'bones': names, 'parts': {}}

    def put(a, t):
        a = np.ascontiguousarray(a).astype(t)
        while len(buf) % 4:
            buf.append(0)
        o = len(buf)
        buf.extend(a.tobytes())
        return [o, int(a.size)]

    three = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    for k in ('shirt', 'shorts'):
        V, T, W, d = (g[f'{k}_{a}'] for a in ('V', 'T', 'W', 'd'))
        ix = np.argsort(-W, 1)[:, :4]
        w = np.take_along_axis(W, ix, 1)
        w = w / w.sum(1, keepdims=True)
        js['parts'][k] = {'n': len(V), 'pos': put(three(V), '<f4'), 'tri': put(T, '<u4'), 'joint': put(ix, '<u2'), 'weight': put(w, '<f4'), 'edge': put(d, '<f4')}
    js['chest'] = g['shirt_chest'].tolist()
    js['shirtHem'] = float(g['shirt_V'][g['shirt_d'][:, 2] < 0.004, 2].max())
    body = [p for p in G['prims'] if p['name'] == 'E2A_Body']
    P = np.asarray(body[0]['pos'], float)
    P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) if P[:, 1].max() > 1.9 else P                          # glb axes -> play axes
    cover = np.full(len(P), -1.0)
    for k, cols in (('shirt', (0, 1, 2)), ('shorts', (0, 1))):
        V, e = g[f'{k}_V'], g[f'{k}_d'][:, cols].min(1)
        d, i = cKDTree(V).query(P, k=4)
        w = 1 / np.maximum(d, 1e-4)
        c = (e[i] * w).sum(1) / w.sum(1)
        cover = np.maximum(cover, np.where(d[:, 0] < 0.055, c, -1))
    js['body'] = {'n': len(P), 'cover': put(cover, '<f4')}
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f'wear_{pid}.bin'), 'wb').write(bytes(buf))
    json.dump(js, open(os.path.join(OUT, f'wear_{pid}.json'), 'w'))
    print(pid, len(buf) // 1024, 'KB', 'covered', int((cover > 0.025).sum()), 'of', len(P))


if __name__ == '__main__':
    for p in sys.argv[1:] or ['S1', 'S2', 'R1', 'R2']:
        export(p)
