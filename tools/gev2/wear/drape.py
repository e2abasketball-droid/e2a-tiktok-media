"""E2A Graphics Engine V2 / wear: cloth simulation of the garments of one player over a baked play (solver and clean-up of the padel studio, basketball bodies).

    /opt/venv-bpy/bin/python tools/gev2/wear/drape.py OUT <x.anim.json> O1 base [cm] [from to]        OUT = folder of build.py  ->  OUT/wear/<x>_O1.json + .bin
"""
import os
import sys

out, path, pid, prof = sys.argv[1:5]
cm = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
out = os.path.abspath(out)
name = os.path.basename(path).replace('.anim.json', '')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'padel', 'athlete'))
import json  # noqa: E402

import numpy as np  # noqa: E402

import cloth as C  # noqa: E402
import drape as D  # noqa: E402
from anim import Rig as RIG  # noqa: E402

sc = json.load(open(path))['players'][pid]['sc']
span = [float(x) for x in sys.argv[6:8]] or None         # only these seconds of the play
load = C.Anim.load


def part(p):
    a = load(p)
    if span:
        i, j, q = int(span[0] * a.fps), int(span[1] * a.fps) + 1, a.players[pid]
        q.q, q.hips, q.morph = np.asarray(q.q)[i:j], np.asarray(q.hips)[i:j], np.asarray(q.morph)[:, i:j]
    return a


C.Anim.load = staticmethod(part)


class Body:
    def __init__(self, _):
        self.rig, self.sc = RIG.get(os.path.join(out, 'athletes', f'a4-{prof}.rig.json')), sc


pub = os.path.join(out, 'run', f'{name}_{pid}')
os.makedirs(os.path.join(pub, 'athletes'), exist_ok=True)
os.makedirs(os.path.join(pub, 'cloth'), exist_ok=True)
for k in ('body', 'garment'):
    ln = os.path.join(pub, 'athletes', f'{k}_{pid}.npz')
    if os.path.lexists(ln):
        os.unlink(ln)
    os.symlink(os.path.join(out, f'{k}_{prof}.npz'), ln)
C.Skeleton, C.PUB = Body, pub
os.environ['SUFFIX'] = '@' + name                       # own scratch folder per play and player
raw = {}
C.pack = lambda a, p, o: raw.update(o)
import importlib.util  # noqa: E402
C.run(path, pid)
G = np.load(os.path.join(out, f'garment_{prof}.npz'))
done = {}
for k in ('shirt', 'shorts'):
    V, T = G[f'{k}_V'].astype(float), G[f'{k}_T']
    x = D.smoothed(V, T, D.held(raw[k].astype(float), 0.085), cm / 100 * (1 if k == 'shirt' else 0.6))
    q = np.array([1, 3, 5, 6, 5, 3, 1.0])
    q /= q.sum()
    done[k] = sum(q[j + 3] * x[np.clip(np.arange(len(x)) + j, 0, len(x) - 1)] for j in range(-3, 4))
    print(pid, k, 'offset 50/99/100 %% %.1f %.1f %.1f cm' % tuple(100 * np.quantile(np.linalg.norm(done[k], axis=-1), [0.5, 0.99, 1])))
sp = importlib.util.spec_from_file_location('cloth_pack', C.__file__)
P = importlib.util.module_from_spec(sp)
sp.loader.exec_module(P)
P.PUB = pub
P.pack(path, pid, done)
for e in ('json', 'bin'):
    os.replace(os.path.join(pub, 'cloth', f'{name}@{name}_{pid}.{e}'), os.path.join(out, 'wear', f'{name}_{pid}.{e}'))
if span:
    f = os.path.join(out, 'wear', f'{name}_{pid}.json')
    m = json.load(open(f))
    m['from'] = int(span[0] * 60) / 60
    json.dump(m, open(f, 'w'))
