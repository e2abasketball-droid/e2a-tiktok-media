"""E2A Padel Studio V2 · from the raw cloth solution to the drape the film uses.

    /opt/venv-bpy/bin/python tools/padel/athlete/drape.py <anim.json> <player> [cm]

The solver leaves two things on a garment: folds (wider than a few centimetres, what a knitted shirt really does) and buckling of single triangles,
which looks like crushed paper. The displacement field is smoothed over the surface of the garment (implicit diffusion with cotangent weights, `cm` = radius),
so the folds stay and the buckling goes; what still leaves the skinned garment by more than a hand is held back softly. Then it is packed as before.
"""
import os
import sys

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, '..', '..', '..', 'template', 'public', 'padel')


def laplacian(V, T):
    I, J, W, A = [], [], [], np.zeros(len(V))
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        u, v = V[T[:, a]] - V[T[:, c]], V[T[:, b]] - V[T[:, c]]
        area = np.linalg.norm(np.cross(u, v), axis=1)
        w = np.clip((u * v).sum(1) / np.maximum(area, 1e-10), 0.02, 8) / 2
        I += [T[:, a], T[:, b]]
        J += [T[:, b], T[:, a]]
        W += [w, w]
        np.add.at(A, T[:, a], area / 6)
    M = sp.coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), shape=(len(V),) * 2).tocsr()
    return sp.diags(np.asarray(M.sum(1)).ravel()) - M, sp.diags(np.maximum(A, 1e-9))


def smoothed(V, T, D, r):
    """D (frames, n, 3) diffused over the surface with a radius of r metres (two implicit steps)"""
    L, M = laplacian(V, T)
    lu = splu((M + 0.25 * r * r * L).tocsc())
    X = np.moveaxis(D, 1, 0).reshape(len(V), -1)
    m = M.diagonal()[:, None]
    for _ in range(2):
        X = lu.solve(m * X)
    return np.moveaxis(X.reshape(len(V), len(D), 3), 0, 1)


def held(D, lim):
    d = np.linalg.norm(D, axis=-1, keepdims=True)
    return D * (lim * np.tanh(d / lim) / np.maximum(d, 1e-9))


if __name__ == '__main__':
    anim, pid = sys.argv[1:3]
    r = float(sys.argv[3]) / 100 if len(sys.argv) > 3 else 0.022
    S, G = np.load(f'/tmp/padel_cloth_{pid}/sim.npz'), np.load(os.path.join(PUB, 'athletes', f'garment_{pid}.npz'))
    out = {}
    for k in ('shirt', 'shorts'):
        V, T, D = G[f'{k}_V'].astype(float), G[f'{k}_T'], S[k].astype(float)
        a = np.linalg.norm(D, axis=-1)
        x = smoothed(V, T, held(D, 0.075), r if k == 'shirt' else 0.6 * r)
        q = np.array([1, 3, 5, 6, 5, 3, 1.0])
        q /= q.sum()
        x = sum(q[j + 3] * x[np.clip(np.arange(len(x)) + j, 0, len(x) - 1)] for j in range(-3, 4))
        b = np.linalg.norm(x, axis=-1)
        print(pid, k, len(V), 'vertices, raw offset 50/99/100 %%: %.1f %.1f %.1f cm -> %.1f %.1f %.1f cm' % tuple(100 * np.r_[np.quantile(a, [0.5, 0.99, 1]), np.quantile(b, [0.5, 0.99, 1])]))
        out[k] = x
    sys.path.insert(0, HERE)
    from cloth import pack  # noqa: E402
    pack(anim, pid, out)
