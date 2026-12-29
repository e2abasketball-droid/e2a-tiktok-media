"""E2A Padel Studio V2: is every word of a film inside its margins, big enough, on screen long enough, and clear of players, rackets and ball?

    /opt/venv-bpy/bin/python tools/padel/qc_text002.py <film.json> [--json report.json]

Measures the real fonts and the real skeletons and cameras (the layout rules are those of template/src/padel/v2/Overlay.tsx). Titles must not touch a head,
a racket or the ball; the subtitle line may lie over legs and turf but not over a head or the ball at a contact."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILM = next(a for a in sys.argv[1:] if a.endswith('.film.json'))
OUT = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
sys.argv = [sys.argv[0]]
import qc002 as Q  # noqa: E402
from edit002 import curve  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

F = json.load(open(FILM))
W, H, S = F['width'], F['height'], F['safe']
PUB = os.path.join(Q.ROOT, 'template', 'public')
FONT = {}


def width(text, weight, size, family='padel/fonts/barlow-condensed-%d.woff2'):
    path = os.path.join(PUB, family % weight if '%' in family else family)
    if path not in FONT:
        f = TTFont(path)
        FONT[path] = (f.getBestCmap(), f['hmtx'].metrics, f['head'].unitsPerEm)
    cmap, m, em = FONT[path]
    return sum(m[cmap.get(ord(c), cmap[32])][0] for c in text) / em * size


# ---- people
JO = {}
for pid, p in Q.A.players.items():
    sk = Q.Skeleton(pid)
    r = sk.rig
    q = Q.qnorm(np.asarray(p.q, float)[:, [Q.A.bones.index(n) for n in r.names]])
    Hd = r.fk(q, np.asarray(p.hips, float), sk.sc)
    ix = r.index
    top = Hd[:, ix['head']] + np.array([0, 0, 0.20])
    g, ax = Q.arr(Q.P['paddles'][pid]['P']), Q.arr(Q.P['paddles'][pid]['A'])
    JO[pid] = dict(head=np.stack([Hd[:, ix['head']], top], 1), body=Hd[:, [ix[b] for b in r.names if not b.startswith(('finger', 'thumb'))]], racket=np.stack([g + k * ax for k in (0.10, 0.215, 0.345)], 1))


def soft(pid, s, v):
    """the renderer's calm place of a player for a camera that goes with him"""
    h, o, w = s.get('calm', 0.35) / 7, np.zeros(3), 0
    for i in range(-7, 8):
        t = float(np.ravel(curve(s['time'], max(s['from'], min(s['to'], v + i * h))))[0])
        k = 1 - abs(i) / 8
        o += k * np.asarray(Q.A.players[pid].hips, float)[min(Q.N - 1, int(round(t * Q.FPS)))]
        w += k
    return o / w


def camera(s, v):
    K = s['cam']
    X = [k['at'] for k in K]
    c = lambda f: float(np.ravel(curve(np.c_[X, [f(k) for k in K]], v))[0]) if len(K) > 1 else f(K[0])
    ab = lambda k, w: np.array(k[w], float) + (soft(k['rel'], s, v) * [1, 1, 0] if 'rel' in k else 0)
    P, T = (np.array([c(lambda k: ab(k, w)[j]) for j in range(3)]) for w in ('pos', 'tgt'))
    d = Q.unit(T - P)
    r = Q.unit(np.cross(d, [0, 0, 1.0]))
    return P, d, r, np.cross(r, d), H / 2 / np.tan(np.radians(c(lambda k: k['fov'])) / 2)


def proj(C, p):
    P, d, r, u, k = C
    q = np.atleast_2d(p) - P
    z = q @ d
    ok = z > 0.15
    z = np.where(ok, z, 1)
    return np.c_[W / 2 + q @ r / z * k, H / 2 - q @ u / z * k, k / z, ok]


def boxes():
    tall, out = H > W, []
    top = S['top'] + (84 if tall else 118 if F.get('chapters') else 70)
    lists = [t for t in F['titles'] if t['kind'] == 'list']
    for t in F['titles']:
        sz, L = t['size'], t['text'].split('\n')
        if t['kind'] == 'step':
            continue
        if t['kind'] == 'list':
            y = top + sum(len(r['text'].split('\n')) * sz + 0.46 * sz for r in lists if r['index'] < t['index'])
            w, h = sz * 0.34 + 5 + 0.62 * sz + max(width(x, 700, sz) for x in L), len(L) * sz
        else:
            y, w, h = top, max(width(x, 800, sz) for x in L), len(L) * sz * 0.94
            if t['kind'] == 'title':
                h += 47 + len(t['sub'].split('\n')) * 46
                w = max(w, max(width(x, 500, 36, 'inter.woff2') for x in t['sub'].split('\n')))
        out.append((t['kind'], t['text'].replace('\n', ' '), t['t0'], t['t1'], (S['side'], y, S['side'] + w, y + h), sz))
    for t in F['subs']:
        sz = F.get('subSize', 52)
        w = width(t['text'], 700, sz, 'inter.woff2') * 1.06
        n = int(np.ceil(w / (W - 2 * S['side'])))
        w = min(w / n * 1.1, W - 2 * S['side'])
        out.append(('sub', t['text'], t['t0'], t['t1'], ((W - w) / 2, H - S['bottom'] - n * sz * 1.18, (W + w) / 2, H - S['bottom']), sz))
    return out


logo = (W - S['side'] - 104 * 643 / 737 - 24, S['top'], W - S['side'], S['top'] + 128)
end = F['end']['card']
if __name__ == '__main__':
    hits = [h[0] for h in Q.HITS.values()]
    R = []
    for kind, text, a, b, (x0, y0, x1, y1), sz in boxes():
        if a >= end:
            continue
        R.append((x0 >= S['side'] - 1 and x1 <= W - S['side'] + 1 and y0 >= S['top'] and y1 <= H - S['bottom'] + 1, f'{kind} "{text}" inside the margins', f'x {x0:.0f}-{x1:.0f} of {W}, y {y0:.0f}-{y1:.0f} of {H}'))
        R.append((not (x1 > logo[0] - 8 and x0 < logo[2] and y1 > logo[1] and y0 < logo[3] + 8) or kind == 'sub', f'{kind} "{text}" clear of the logo', ''))
        R.append((sz >= (0.030 if H > W else 0.040) * min(W, H), f'{kind} "{text}" size', f'{sz} px'))
        need = 0.30 * len(text.split()) if kind != 'sub' else 0.12 * len(text.split())
        R.append((b - a >= need, f'{kind} "{text}" time to read', f'{b - a:.2f} s for {len(text.split())} words'))
        worst = {}
        for v in np.arange(a + 0.2, b - 0.12, 0.1):
            s = [q for q in F['shots'] if v >= q['from'] - 1e-6][-1]
            t = float(np.ravel(curve(s['time'], v))[0])
            C, i = camera(s, v), min(Q.N - 1, int(round(t * Q.FPS)))
            near = lambda p, rad: bool(((p[:, 3] > 0) & (p[:, 0] > x0 - rad * p[:, 2]) & (p[:, 0] < x1 + rad * p[:, 2]) & (p[:, 1] > y0 - rad * p[:, 2]) & (p[:, 1] < y1 + rad * p[:, 2])).any())
            for pid, J in JO.items():
                if near(proj(C, J['head'][i]), 0.10):
                    worst.setdefault(f'head of {pid}', v)
                if kind != 'sub' and near(proj(C, J['racket'][i]), 0.13):
                    worst.setdefault(f'racket of {pid}', v)
                if kind != 'sub' and near(proj(C, J['body'][i]), 0.06):
                    worst.setdefault(f'body of {pid}', v)
            if near(proj(C, Q.ball(t)[None]), 0.04) and (kind != 'sub' or min(abs(t - h) for h in hits) < 0.03):
                worst.setdefault('ball', v)
        R.append((not worst, f'{kind} "{text}" clear of players and ball', ', '.join(f'{k} at {v:.1f} s' for k, v in worst.items()) or 'free'))
    # the numbered tags of the recap hang from a point of the court: their box moves with the camera
    k = min(W, H) / 1080
    subs = [b for b in boxes() if b[0] == 'sub']
    for q in [q for q in F['titles'] if q['kind'] == 'step']:
        sz, right, worst = q['size'], q.get('x', 1) >= 0, {}
        w, h, L_ = 4 * k + 0.84 * sz + width(str(q['index']), 800, sz) + width(q['text'], 700, sz), 1.2 * sz, 1.25 * sz
        for v in np.arange(q['t0'] + 0.1, q['t1'] - 0.1, 1 / 30):
            s = [r for r in F['shots'] if v >= r['from'] - 1e-6][-1]
            t = float(np.ravel(curve(s['time'], v))[0])
            C, i = camera(s, v), min(Q.N - 1, int(round(t * Q.FPS)))
            x, y = proj(C, q['p'])[0][:2]
            gap = L_ if q.get('flat') else -1.5 * k
            x0, x1 = (x + gap, x + gap + w) if right else (x - gap - w, x - gap)
            y0 = y - 0.60 * sz if q.get('flat') else y - L_ - 1.16 * sz
            y1 = y0 + h
            hit = lambda p, rad: bool(((p[:, 3] > 0) & (p[:, 0] > x0 - rad * p[:, 2]) & (p[:, 0] < x1 + rad * p[:, 2]) & (p[:, 1] > y0 - rad * p[:, 2]) & (p[:, 1] < y1 + rad * p[:, 2])).any())
            if x0 < S['side'] or x1 > W - S['side'] or y0 < 24 * k or y1 > H - S['bottom']:
                worst.setdefault('edge of the picture', v)
            if x1 > logo[0] - 8 and y0 < logo[3] + 8:
                worst.setdefault('logo', v)
            for b in subs:
                if b[2] <= v < b[3] and x0 < b[4][2] and x1 > b[4][0] and y1 > b[4][1]:
                    worst.setdefault('subtitle', v)
            for pid, J in JO.items():
                if hit(proj(C, J['head'][i]), 0.10):
                    worst.setdefault(f'head of {pid}', v)
                if hit(proj(C, J['racket'][i]), 0.10):
                    worst.setdefault(f'racket of {pid}', v)
            if hit(proj(C, Q.ball(t)[None]), 0.033):
                worst.setdefault('ball', v)
        R.append((not worst, f'step "{q["text"]}" clear of heads, rackets, ball, logo and subtitle', ', '.join(f'{a} at {b:.2f} s' for a, b in worst.items()) or 'free'))
    bad = [r for r in R if not r[0]]
    for ok, n, t in bad:
        print('FAIL', n, '|', t)
    print(f'{len(R) - len(bad)} of {len(R)} text rules pass')
    if OUT:
        json.dump([dict(ok=bool(o), rule=n, measured=t) for o, n, t in R], open(OUT, 'w'), ensure_ascii=False, indent=1)
