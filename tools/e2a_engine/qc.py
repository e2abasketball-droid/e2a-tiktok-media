"""E2A Sports Engine: the padel checks with the camera, the logo plate and the place changes of the engine. The original tools are read and not changed.

    /opt/venv-bpy/bin/python tools/e2a_engine/qc.py text|view film.json
    /opt/venv-bpy/bin/python tools/e2a_engine/qc.py frames film.json <frames dir> [--json report.json]

What the engine does and the padel studio does not: free splines between camera keys, a lens that stays out of net, walls and bodies, a lens that opens for `keep`,
its own size of the logo plate, and a sweep from one place to another (a light that crosses the picture on purpose). Films with library cameras are not covered."""
import json
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PADEL = os.path.join(HERE, '..', 'padel')
sys.path.insert(0, PADEL)
CMD, ARGS = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], *ARGS]
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import qc_text002 as X  # noqa: E402

F, W, H, Q = X.F, X.W, X.H, X.Q
sys.argv = [sys.argv[0], *ARGS]          # the text check empties it
if any('cam' not in s for s in F['shots']):
    sys.exit('this film uses library cameras: look at it by eye')


def spline(T, P, t):
    n = len(T)
    if n == 1 or t <= T[0]:
        return P[0]
    if t >= T[-1]:
        return P[-1]
    i = int(np.searchsorted(T, t, 'left')) - 1
    h, m = T[i + 1] - T[i], lambda k: (P[min(n - 1, k + 1)] - P[max(0, k - 1)]) / max(1e-6, T[min(n - 1, k + 1)] - T[max(0, k - 1)])
    u, a, b = (t - T[i]) / h, m(i), m(i + 1)
    return (2 * u**3 - 3 * u * u + 1) * P[i] + (u**3 - 2 * u * u + u) * h * a + (3 * u * u - 2 * u**3) * P[i + 1] + (u**3 - u * u) * h * b


def avoid(p, bodies):
    x, y, z = p
    inside = abs(x) < 5 and 0 < y < 20 and z < 3.2
    z = max(0.10, z)

    def soft(v, lo, hi, k=0.25):
        a, b = lo + k, hi - k
        return lo + k * np.exp((v - a) / k) if v < a else hi - k * np.exp((b - v) / k) if v > b else v
    if inside:
        x, y = soft(x, -4.93, 4.93), soft(y, 0.07, 19.93)
    for b in bodies:
        dx, dy = x - b[0], y - b[1]
        d = np.hypot(dx, dy)
        if z < 2.1 and d < 0.42:
            x, y = b[0] + dx * 0.42 / max(d, 0.05), b[1] + dy * 0.42 / max(d, 0.05)
    if z < 1.02 and abs(y - 10) < 0.16:
        y = 10 + (-0.16 if y < 10 else 0.16)
    return np.array([x, y, z])


def camera(s, v):
    K = s['cam']
    T = [k['at'] for k in K]

    def at(k, w):
        o = np.array(k[w], float)
        rel = k.get('relTgt', k.get('rel')) if w == 'tgt' else k.get('rel')
        if rel:
            c = X.soft(rel, s, v)
            o += [c[0], c[1], k.get('relZ', 0) * c[2] if w == 'tgt' else 0]
        return o
    P, G = (spline(T, [at(k, w) for k in K], v) for w in ('pos', 'tgt'))
    if not s.get('free'):
        P = avoid(P, [X.soft(i, s, v) for i in Q.A.players])
    fov = float(np.ravel(X.curve(np.c_[T, [k['fov'] for k in K]], v))[0]) if len(K) > 1 else K[0]['fov']
    d = Q.unit(G - P)
    r = Q.unit(np.cross(d, [0, 0, 1.0]))
    u, need = np.cross(r, d), np.tan(np.radians(fov) / 2)
    for k in s.get('keep', []):
        q = (X.soft(k, s, v) if isinstance(k, str) else np.array(k, float)) - P
        if q @ d > 0.2:
            need = max(need, abs(q @ r) / (q @ d) / (W / H) / 0.86, abs(q @ u) / (q @ d) / 0.86)
    return P, d, r, u, H / 2 / min(need, np.tan(np.radians(75) / 2))


X.camera = camera
d = os.path.join(HERE, '..', '..', 'template', 'public', 'e2a-engine', 'branding', F.get('engine', {}).get('client', 'e2a'))
lw, lh = Image.open(os.path.join(d, 'logo.png')).size
ar, k = lw / lh, min(W, H) / 1080
h, p = (46 if ar > 1.6 else 96) * k, (15 if ar > 1.6 else 12) * k
X.logo = (W - X.S['side'] - h * ar - 2 * p, X.S['top'], W - X.S['side'], X.S['top'] + h + 2 * p)
if CMD == 'frames':
    src = open(os.path.join(PADEL, 'qc_frames002.py')).read()
    a = "        if any(abs(L[n + 1] - c) <= 1 for c in cut):"
    assert a in src
    # a sweep is a light that crosses on purpose: its frames are looked at by eye
    src = src.replace(a, "        if any(abs(L[n + 1] - c) <= 1 for c in cut) or any('sweep' in q and q['sweep']['t0'] - 0.1 <= L[n + 1] / FPS <= q['sweep']['t1'] + 0.1 for q in F['shots']):")
    sys.modules['__main__'].__dict__.update(__file__=os.path.join(PADEL, 'qc_frames002.py'))
    exec(compile(src, 'qc_frames002.py', 'exec'), sys.modules['__main__'].__dict__)
elif CMD == 'view':
    runpy.run_path(os.path.join(PADEL, 'qc_view002.py'), run_name='__main__')
else:
    src = open(os.path.join(PADEL, 'qc_text002.py')).read()
    X.__dict__['__name__'] = '__main__'
    exec(compile(src[src.index("if __name__ == '__main__':"):], 'qc_text002.py', 'exec'), X.__dict__)
