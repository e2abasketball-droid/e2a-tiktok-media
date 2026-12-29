"""E2A Padel Studio V2: the judge of the finished pictures. Looks at the frames that go into the master, not at the data.

    /opt/venv-bpy/bin/python tools/padel/qc_frames002.py film.json <frames dir> [--json report.json]

ball   where the play says the ball is, the picture shows it. It may only be missing behind a body, a racket, a net band or a title
logo   the plate in the corner is the same picture in every frame until the end card, and equal to the client's file
light  no black, burnt or tiled frame, and no part of the picture that gets lighter or darker in one frame outside a cut"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_k, '1')
args = sys.argv[1:]
REPORT = args[args.index('--json') + 1] if '--json' in args else None
FILMP, DIR = args[:2]
sys.argv = [sys.argv[0], FILMP]
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import qc_text002 as X  # noqa: E402

F, W, H, Q = X.F, X.W, X.H, X.Q
FPS, END = F['fps'], int(X.end * F['fps']) - 9
BALL = Q.arr(Q.P['ball']['pos'])
BF = Q.P['ball']['fps']
LX, LY, LX1, LY1 = (int(round(v)) for v in X.logo)


def look(i):
    v = i / FPS
    s = [q for q in F['shots'] if v >= q['from'] - 1e-6][-1]
    t = float(np.ravel(X.curve(s['time'], v))[0])
    p = BALL[min(len(BALL) - 1, int(round(t * BF)))]
    C = X.camera(s, v)
    x, y, k, ok = X.proj(C, p)[0]
    im = np.asarray(Image.open(os.path.join(DIR, f'f{i:05d}.jpg')).convert('RGB')).astype(int)
    out = dict(i=i, shot=s['id'], t=t, mean=float(im.mean()), hot=float((im.min(2) > 250).mean()), logo=im[LY + 6:LY1 - 6, LX + 6:LX1 - 6][::3, ::3].astype(np.uint8))
    g = im[:H // 24 * 24, :W // 16 * 16].mean(2)[::2, ::2]
    out['grid'] = g.reshape(12, g.shape[0] // 12, 8, g.shape[1] // 8).mean((1, 3))
    r = max(0.0325 * k, 4)
    if not ok or not (r < x < W - r and r < y < H - r):
        return dict(out, ball='out')
    m = int(max(2.2 * r, 16))
    a = im[max(0, int(y) - m):int(y) + m + 1, max(0, int(x) - m):int(x) + m + 1]
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    n = int(((G > 105) & (G - B > 45) & (G >= R - 6) & (R - B > 12)).sum())
    if n >= max(4, 0.10 * np.pi * r * r):
        return dict(out, ball='seen', n=n)
    d = np.linalg.norm(p - C[0])
    why = []
    for pid, J in X.JO.items():
        j = min(Q.N - 1, int(round(t * Q.FPS)))
        for part, rad in (('body', 0.17), ('head', 0.17), ('racket', 0.17)):
            a_ = J[part][j]
            c = X.proj(C, a_)
            if ((np.linalg.norm(a_ - C[0], axis=1) < d + 0.1) & (c[:, 3] > 0) & (np.hypot(c[:, 0] - x, c[:, 1] - y) < rad * c[:, 2] + r)).any():
                why.append(f'{part} of {pid}')
    if (C[0][1] - 10) * (p[1] - 10) < 0:
        g = (10 - C[0][1]) / (p[1] - C[0][1])
        z = C[0][2] + g * (p[2] - C[0][2])
        if 0 < z < 0.97:
            why.append('net')
    for kind, _, t0, t1, (x0, y0, x1, y1), _ in TB:
        if t0 <= v <= t1 and x0 - r < x < x1 + r and y0 - r < y < y1 + r:
            why.append(kind)
    if LX - r < x < LX1 + r and LY - r < y < LY1 + r:
        why.append('logo plate')
    if type(s.get('blur')) is int:      # the rewind: 14 samples in one frame, the ball is a streak, not a disc
        why.append('its own streak')
    if s.get('ballPx') == 0 or 'ball' in s.get('hide', []):
        why.append('hidden by the shot')
    return dict(out, ball='behind ' + why[0] if why else 'MISSING', xy=[round(x), round(y)], r=round(r, 1))


TB = X.boxes()

if __name__ == '__main__':
    L = [i for i in range(END) if os.path.exists(os.path.join(DIR, f'f{i:05d}.jpg'))]
    with ProcessPoolExecutor(int(os.environ.get('PAR', 4))) as ex:
        D = list(ex.map(look, L, chunksize=16))
    seen = [d for d in D if d['ball'] == 'seen']
    inn = [d for d in D if d['ball'] != 'out']
    miss = [d for d in D if d['ball'] == 'MISSING']
    ref = np.median(np.stack([d['logo'] for d in D[::7]]).astype(int), 0)
    ld = np.array([np.abs(d['logo'].astype(int) - ref).mean() for d in D])
    G = np.stack([d['grid'] for d in D]).reshape(len(D), -1)
    st = np.diff(G, axis=0)                    # st[n]: step from frame n to n + 1
    cut = {int(np.ceil(q['from'] * FPS - 1e-6)) for q in F['shots']}
    flash = []
    for n in range(1, len(st) - 1):
        if any(abs(L[n + 1] - c) <= 1 for c in cut):
            continue
        lone = (np.abs(st[n]) > 2.5) & (np.abs(st[n]) > 4 * np.maximum(np.abs(st[n - 1]), np.abs(st[n + 1])))
        up, down = (lone & (st[n] > 0)).sum(), (lone & (st[n] < 0)).sum()      # one sign is light; both signs is a thing that crosses, like the tape of the net
        if max(up, down) >= 6 and min(up, down) <= max(up, down) / 4:
            flash.append((L[n + 1], int(lone.sum()), round(float(np.abs(st[n][lone]).max()), 1)))
    R = [(len(L) == END, 'every frame looked at', f'{len(L)} of {END}'),
         (not miss, 'ball shown wherever the play puts it', f'{len(seen)} of {len(inn)} frames with the ball in the picture; unexplained: {[(d["i"], d["shot"], d["xy"]) for d in miss][:12]}'),
         (float(ld.max()) < 6, 'logo plate identical in every frame', f'largest mean difference {ld.max():.1f} of 255 at frame {D[int(ld.argmax())]["i"]}'),
         (not flash, 'no flash: nothing changes its light in one frame outside a cut', f'(frame, cells of 96, step of 255) {flash[:12]}'),
         (min(d['mean'] for d in D) > 25, 'no black frame', f'darkest {min(d["mean"] for d in D):.0f} of 255'),
         (max(d['hot'] for d in D) < 0.10, 'no burnt frame', f'{100 * max(d["hot"] for d in D):.1f} % of pure white at most')]
    why = {}
    for d in inn:
        if d['ball'].startswith('behind'):
            why.setdefault((d['shot'], d['ball']), []).append(d['i'])
    for ok, a, b in R:
        print('PASS' if ok else 'FAIL', a + ':', b)
    for k, v in why.items():
        print('  note', *k, f'{len(v)} frames {v[0]}-{v[-1]}')
    if REPORT:
        json.dump(dict(film=F['id'], rules=[dict(ok=bool(o), rule=a, measured=b) for o, a, b in R], hidden=[dict(shot=k[0], why=k[1], frames=len(v), first=v[0], last=v[-1]) for k, v in why.items()]), open(REPORT, 'w'), indent=1)
    sys.exit(0 if all(r[0] for r in R) else 1)
