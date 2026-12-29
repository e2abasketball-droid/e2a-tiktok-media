"""E2A Padel Studio V2: does the camera show what the film is about? Judges every shot of a film before it is rendered.

    /opt/venv-bpy/bin/python tools/padel/qc_view002.py film.json [--json report.json]

contact  every strike of the ball that happens inside a shot is in the picture and not behind the tape of the net, a body or a title
         (a strike the shot before has already shown may be out of the picture: it is listed as a note)
speed    the camera never moves the picture faster than 35 px per frame of a 1080 px picture (25 fps film pans stay under it); a shot marked `fast` may
lens     nobody comes nearer than 80 cm to the lens"""
import json
import sys

args = sys.argv[1:]
REPORT = args[args.index('--json') + 1] if '--json' in args else None
sys.argv = [sys.argv[0], args[0]]
import numpy as np  # noqa: E402
import qc_text002 as X  # noqa: E402

Q, F, W, H = X.Q, X.F, X.W, X.H
BALL, BF = Q.arr(Q.P['ball']['pos']), Q.P['ball']['fps']
HIT = {k: v[0] for k, v in Q.P['hits'].items()}
FIX = np.array([[-3, 18.6, 1.2], [0, 18.6, 1.2], [3, 18.6, 1.2], [0, 13.05, 0], [-2, 16.95, 0], [2, 16.95, 0], [2.5, 2.4, 1.2], [-1, 8, 1.2], [-3, 3.05, 0], [3, 3.05, 0]], float)
FAST = {'rewind': 60}
clock = lambda s, v: float(np.ravel(X.curve(s['time'], v))[0])
R, NOTE, B = [], [], X.boxes()


def hidden(s, v, t):
    p, C = BALL[int(round(t * BF))], X.camera(s, v)
    x, y, k, ok = X.proj(C, p)[0]
    r, c, why = 0.0325 * k, C[0], []
    if not (ok and r < x < W - r and r < y < H - r):
        return ['out of the picture']
    if (c[1] - 10) * (p[1] - 10) < 0:
        z = c[2] + (10 - c[1]) / (p[1] - c[1]) * (p[2] - c[2])
        if 0.83 < z < 0.95:
            why.append('behind the tape of the net')
    d, j = np.linalg.norm(p - c), int(round(t * Q.FPS))
    for pid, J in X.JO.items():
        for part, rad in (('body', 0.10), ('head', 0.11)):
            q = X.proj(C, J[part][j])
            if ((np.linalg.norm(J[part][j] - c, axis=1) < d - 0.12) & (q[:, 3] > 0) & (np.hypot(q[:, 0] - x, q[:, 1] - y) < rad * q[:, 2])).any():
                why.append(f'behind {part} of {pid}')
    return why + [f'under a {b[0]}' for b in B if b[2] <= v <= b[3] and b[4][0] - r < x < b[4][2] + r and b[4][1] - r < y < b[4][3] + r]


for n, s in enumerate(F['shots']):
    vs = np.arange(s['from'], s['to'], 1 / 120)
    ts = np.array([clock(s, v) for v in vs])
    for name, t in HIT.items():
        k = np.where((ts[:-1] - t) * (ts[1:] - t) <= 0)[0]
        if len(k):
            why = hidden(s, vs[k[0]], t)
            shown = n and why == ['out of the picture'] and any(min(clock(q, v) for v in (q['from'], q['to'])) < t < max(clock(q, v) for v in (q['from'], q['to'])) for q in F['shots'][:n])
            (NOTE if shown else R).append((not why, f'{s["id"]}: {name} is seen', f'at {vs[k[0]]:.2f} s' + (': ' + ', '.join(why) if why else '')))
    L = []
    for v in np.arange(s['from'], s['to'] - 1 / F['fps'], 1 / F['fps']):
        a, b = X.proj(X.camera(s, v), FIX), X.proj(X.camera(s, v + 1 / F['fps']), FIX)
        ok = (a[:, 3] > 0) & (b[:, 3] > 0) & (a[:, 0] > 0) & (a[:, 0] < W) & (a[:, 1] > 0) & (a[:, 1] < H)
        L.append(np.median(np.hypot(*(b - a)[ok, :2].T)) * 1080 / min(W, H) if ok.any() else 0)
    lim = FAST.get(s['id'], 35)
    R.append((max(L) <= lim, f'{s["id"]}: camera speed', f'at most {max(L):.0f} px per frame at {s["from"] + int(np.argmax(L)) / F["fps"]:.2f} s (limit {lim})'))
    near = (9, '', 0)
    for v in np.arange(s['from'], s['to'], 1 / 15):
        C, j = X.camera(s, v), min(Q.N - 1, int(round(clock(s, v) * Q.FPS)))
        for pid, J in X.JO.items():
            P = np.r_[J['body'][j], J['racket'][j]]
            q, d = X.proj(C, P), np.linalg.norm(P - C[0], axis=1)
            m = 0.1 * q[:, 2]
            i = (q[:, 3] > 0) & (q[:, 0] > -m) & (q[:, 0] < W + m) & (q[:, 1] > -m) & (q[:, 1] < H + m)
            if i.any() and d[i].min() < near[0]:
                near = (float(d[i].min()), pid, float(v))
    R.append((near[0] >= 0.8, f'{s["id"]}: nobody at the lens', f'nearest {near[0]:.2f} m, {near[1]} at {near[2]:.2f} s' if near[1] else 'nobody'))

if __name__ == '__main__':
    for ok, a, b in R:
        print('PASS' if ok else 'FAIL', a, '|', b)
    for _, a, b in NOTE:
        print('  note', a, '|', b, '(already shown by an earlier shot)')
    print(f'{sum(r[0] for r in R)} of {len(R)} view rules pass')
    if REPORT:
        json.dump(dict(film=F['id'], rules=[dict(ok=bool(o), rule=a, measured=b) for o, a, b in R], notes=[a + ' ' + b for _, a, b in NOTE]), open(REPORT, 'w'), indent=1, ensure_ascii=False)
    sys.exit(0 if all(r[0] for r in R) else 1)
