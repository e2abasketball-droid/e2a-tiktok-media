#!/usr/bin/env python3
"""The laboratory of hands and ball.

  python3 tools/gev2/ball/lab.py play [gev2-lab-ball]                        scenario -> template/tactical/plays/<id>.json (one handler, eight tests, their time marks)
  python3 tools/gev2/ball/lab.py strip a.anim.json [b.anim.json] --who O1 --times 1,1.1 --views 40,130 --out s.jpg      the real mesh, a camera that goes with him
  python3 tools/gev2/ball/lab.py table a.anim.json [b.anim.json] [--play P]  figures per state of the ball: palm to surface, slide on the hand, floor contact, height, period,
                                                                            spin, wrist angle. They know the state: a ball between two bounces is free, not lost
  python3 tools/gev2/ball/lab.py phases a.anim.json [b.anim.json ...]       wrist by phase (median over the touching hands in the 0.25 s before a pass / shot / dunk and after a
                                                                            catch, the window that reproduces BENCHMARK_RESULTS §6), slide after a catch, one-frame hand jump at a catch

The scenario engine writes tracks, defender and events; the `lab` block of the scenario adds what only a laboratory needs: the hand of the dribble, the seconds of the
crossovers, a body turned between ball and defender ("shield") and the marks of the tests (play.gev2.tests = [[name, from, to], ...]).
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
SCEN, PLAYS = os.path.join(ROOT, 'tools', 'gev2', 'tactics', 'scenarios'), os.path.join(ROOT, 'template', 'tactical', 'plays')


def at(track, t):
    k = max(0, min(len(track) - 2, sum(1 for p in track if p[0] <= t) - 1))
    a, b = track[k], track[k + 1]
    u = max(0.0, min(1.0, (t - a[0]) / max(1e-9, b[0] - a[0])))
    return [a[i] + (b[i] - a[i]) * u for i in (1, 2)]


def lab_play(spec):
    """the play of a scenario with a `lab` block"""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2', 'tactics'))
    import scenario as S
    play, R = S.build(spec)
    L, m = spec['lab'], play['marks']
    ev = lambda x: round(S.ev(x, m), 3)  # noqa: E731
    who = spec['ball']
    cross = [ev(x) for x in L.get('cross', [])]
    for e in play['ball']:
        if e['type'] == 'hold' and e.get('dribble') and e['player'] == who:
            e['hand'] = L.get('hand', 1)
            e['cross'] = [c for c in cross if e['from'] < c < e['to']]
    faces = []
    for f in L.get('face', []):
        a, b, side = ev(f['from']), ev(f['to']), L.get('hand', 1) * (-1) ** sum(c <= ev(f['from']) for c in cross)
        p, q = at(play['tracks'][who], 0.5 * (a + b)), at(play['tracks'][f['shield']], 0.5 * (a + b))
        d = math.atan2(q[1] - p[1], q[0] - p[0])                       # to the defender; the shoulder without the ball points at him, the ball is behind the far hip
        faces.append({'type': 'face', 'face': round(d - side * math.radians(70), 4), 'from': a, 'to': b})
    if faces:
        out = []
        for a in play['actions'][who]:                                 # the lab's headings cut a hole into the ones of the engine
            parts = [(a['from'], a['to'])]
            for f in faces:
                parts = [(x, y) for u, v in parts for x, y in ((u, min(v, f['from'])), (max(u, f['to']), v)) if y - x > 0.05]
            out += [{**a, 'from': x, 'to': y} for x, y in parts]
        play['actions'][who] = sorted(out + faces, key=lambda a: a['from'])
    t = sorted((ev(v), k) for k, v in L['tests'].items())
    play['gev2']['tests'] = [[k, a, t[i + 1][0] if i + 1 < len(t) else play['duration']] for i, (a, k) in enumerate(t)]
    return play


STATES = (('controlled', 'hand on a held ball'), ('dribble_touch', 'hand on the ball in a dribble'), ('dribble_free', 'ball between push and touch'), ('pass', 'pass in the air'), ('reception', 'catch'),
          ('shot', 'shot in the air'))


def figures(A, play=None):
    """{state: figures} of one file. Distances in cm, slide in m/s, angles in degrees, spin in degrees a second"""
    import numpy as np
    from gev2.ball import states as ST
    from gev2.ball.common import G, R, capsules, chest_frame, dot, hands, norm, qconj, qmul, qrot, rotvec
    n, f = A.n, A.fps
    X, st, ow = A.ball.pos, ST.expand(A.ball.state_rle, A.n), ST.expand(A.ball.holder_rle, A.n)
    bl = (A.extra or {}).get('ball') or {}
    touch = ST.expand(bl.get('touch') or [[0, '']], n)
    q = A.ball.spin
    om = np.zeros((n, 3))
    om[1:] = rotvec(qmul(q[1:], qconj(q[:-1]))) * f                          # turning of the ball, world, rad/s
    H = {k: hands(A, k) for k in A.players}
    raw = {k: [] for k, _ in STATES}
    free = np.zeros(n, bool)
    for i in range(1, n - 1):
        o, s = ow[i], st[i]
        if s in ('pass', 'shot'):
            raw[s].append((i, None))
            free[i] = True
            continue
        if o is None:
            continue
        gap = {h: float(np.linalg.norm(H[o][h].palm[i] - X[i]) - R) for h in 'LR'}
        on = [h for h in 'LR' if h in (touch[i] or '')]
        drib = str(s).startswith('dribble')
        if drib and not on:
            raw['dribble_free'].append((i, None))
            free[i] = True
            continue
        if not on:
            on = [min(gap, key=gap.get)]
        name = 'dribble_touch' if drib else 'reception' if s == 'reception' else 'controlled'
        for h in on:
            raw[name].append((i, (o, h, gap[h])))
    out = {}
    for name, rows in raw.items():
        if not rows:
            continue
        r = {'frames': len(rows)}
        i = np.array([x[0] for x in rows])
        r['spin'] = [round(float(np.degrees(np.percentile(np.linalg.norm(om[i], axis=1), p)))) for p in (50, 95)]
        if rows[0][1] is not None:
            g = 100 * np.array([x[1][2] for x in rows])
            r['palm'] = [round(float(np.percentile(g, p)), 1) for p in (50, 95, 100)]
            r['through'] = round(max(0.0, float(-g.min())), 1)
            sl, wr = [], []
            for k, (o, h, _) in rows:
                h_ = H[o][h]
                if h in (touch[k - 1] or '') and ow[k - 1] == o:                    # two frames with the same hand on it: a first touch is a meeting, not a slide
                    c = norm(h_.palm[k] - X[k]) * R                                # the point of the ball under the palm
                    vb = (X[k] - X[k - 1]) * f + np.cross(om[k], c)
                    sl.append(float(np.linalg.norm(vb - (h_.palm[k] - h_.palm[k - 1]) * f)))
                wr.append(float(np.degrees(np.arccos(np.clip(dot(h_.ax[k], norm(h_.wr[k] - h_.el[k])), -1, 1)))))
            r['slide'] = [round(float(np.percentile(sl, p)), 2) for p in (50, 95)] if sl else None
            r['wrist'] = [round(float(np.percentile(wr, p))) for p in (50, 95, 100)]
        out[name] = r
    # ---- the floor: what a film sees between two samples (linear between frames, or the exact contact of the engine)
    ev = [e for e in bl.get('events', []) if e['k'] == 'bounce' and e.get('who')]
    t = np.array([e['t'] for e in ev])
    if len(t):
        lin = [100 * (min(X[int(x * f), 2], X[min(n - 1, int(x * f) + 1), 2]) - R) for x in t]
        z = X[:, 2]
        top = [100 * float(z[int(a * f):int(b * f) + 1].max()) for a, b in zip(t[:-1], t[1:]) if b - a < 1.2]
        per = [b - a for a, b in zip(t[:-1], t[1:]) if b - a < 1.2]
        seg, sp = [], []
        for x in t:
            k = int(x * f)
            sp.append([round(float(np.degrees(np.linalg.norm(om[max(1, k - 2)])))), round(float(np.degrees(np.linalg.norm(om[min(n - 1, k + 3)]))))])
        # the hand while the ball is away: how much the wrist bends between push and touch, and how fast the palm goes when they meet
        out['bounces'] = {'n': len(t), 'floor_gap_linear_cm': [round(float(np.median(lin)), 1), round(float(max(lin)), 1)], 'floor_gap_engine_cm': 0.0 if bl.get('events') else None,
                          'period_s': [round(float(x), 2) for x in per], 'height_top_cm': [round(x) for x in top], 'spin_down_up': sp}
    return out


def table(files, play=None):
    from gev2.ball.common import Anim
    res = {}
    for p in files:
        res[p] = figures(Anim.load(p), play)
    return res


def phases(A, W=15):
    """per phase, in order of the play: wrist angle (median, degrees) of the touching hands in the W frames before a pass ('prepass'), a jump shot ('preshot'), a dunk or a
    finish that ends the hold ('predunk') and after a catch ('catch_wrist'); slide of the palms on the ball in those catch frames (95 %, m/s); the largest one-frame change of
    palm speed of the catcher from 6 frames before to 8 after the catch ('catch_jump', m/s per frame). W = 15 reproduces the V2 / V2.1 table of BENCHMARK_RESULTS.md section 6"""
    import numpy as np
    from gev2.ball import states as ST
    from gev2.ball.common import R, dot, hands, norm, qconj, qmul, rotvec
    n, f = A.n, A.fps
    X, st, ow = A.ball.pos, ST.expand(A.ball.state_rle, n), ST.expand(A.ball.holder_rle, n)
    touch = ST.expand(((A.extra or {}).get('ball') or {}).get('touch') or [[0, '']], n)
    om = np.zeros((n, 3))
    om[1:] = rotvec(qmul(A.ball.spin[1:], qconj(A.ball.spin[:-1]))) * f
    H = {k: hands(A, k) for k in A.players}
    wr = lambda h, i: float(np.degrees(np.arccos(np.clip(dot(h.ax[i], norm(h.wr[i] - h.el[i])), -1, 1))))  # noqa: E731
    out = {}
    for i in range(1, n):
        if st[i] == st[i - 1]:
            continue
        if st[i] in ('pass', 'shot') or (st[i] == 'dead' and st[i - 1] == 'controlled'):
            o = ow[i - 1]
            v = [wr(H[o][h], k) for k in range(max(0, i - W), i) for h in 'LR' if h in (touch[k] or '')]
            out.setdefault({'pass': 'prepass', 'shot': 'preshot', 'dead': 'predunk'}[st[i]], []).append(round(float(np.median(v)), 1) if v else None)
        if st[i] == 'reception' and ow[i] is not None:
            o, v, sl, jp = ow[i], [], [], []
            for k in range(i, min(n, i + W)):
                if st[k] not in ('reception', 'controlled'):
                    break
                for h in 'LR':
                    if h in (touch[k] or ''):
                        v.append(wr(H[o][h], k))
                        if h in (touch[k - 1] or '') and ow[k - 1] == o:
                            c = norm(H[o][h].palm[k] - X[k]) * R
                            vb = (X[k] - X[k - 1]) * f + np.cross(om[k], c)
                            sl.append(float(np.linalg.norm(vb - (H[o][h].palm[k] - H[o][h].palm[k - 1]) * f)))
            for h in 'LR':
                V = np.diff(H[o][h].palm[max(0, i - 6):i + 8], axis=0) * f
                jp.append(float(np.linalg.norm(np.diff(V, axis=0), axis=1).max()))
            out.setdefault('catch_wrist', []).append(round(float(np.median(v)), 1) if v else None)
            out.setdefault('catch_slide95', []).append(round(float(np.percentile(sl, 95)), 2) if sl else None)
            out.setdefault('catch_jump', []).append(round(max(jp), 2))
    return out


def show(res):
    names = [os.path.basename(p).replace('.anim.json', '') for p in res]
    F = list(res.values())
    print('| state | figure | ' + ' | '.join(names) + ' |\n|---|---|' + '---|' * len(names))
    for s, what in STATES:
        for k, lab in (('frames', 'frames'), ('palm', 'palm to surface, median / 95 % / max (cm; 1.2 = pads on it)'), ('through', 'hand through the ball (cm)'), ('slide', 'slide on the hand, median / 95 % (m/s)'),
                       ('wrist', 'wrist angle, median / 95 % / max (deg)'), ('spin', 'spin, median / 95 % (deg/s)')):
            if any(k in f.get(s, {}) for f in F):
                j = lambda v: ' / '.join(str(x) for x in v) if isinstance(v, list) else str(v)  # noqa: E731
                print(f'| {what} | {lab} | ' + ' | '.join(j(f.get(s, {}).get(k, '-')) for f in F) + ' |')
    for k in ('n', 'floor_gap_linear_cm', 'floor_gap_engine_cm', 'period_s', 'height_top_cm', 'spin_down_up'):
        if any('bounces' in f for f in F):
            print(f'| floor | {k} | ' + ' | '.join(str(f.get('bounces', {}).get(k, '-')) for f in F) + ' |')


def strip(files, who, times, out, views, size=(230, 330), dist=2.6, z=0.8, labels=None):
    """real light mesh without a browser, one row per file and camera; the camera goes with the player and is given against his chest: 0 = from the front, 90 = from his right"""
    sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2', 'motion'), os.path.join(ROOT, 'tools', 'gev2')]
    import meshstrip as M
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from gev2.ball.common import chest_frame
    An, (W, H) = [M.Anim.load(x) for x in files], size
    im = Image.new('RGB', (W * len(times), H * len(An) * len(views)))
    D, font = ImageDraw.Draw(im), ImageFont.load_default(15)
    for r, (v, k) in enumerate((v, k) for v in views for k in range(len(An))):
        A = An[k]
        fwd = chest_frame(A, who)[0]
        for c, t in enumerate(times):
            f = min(A.n - 1, int(round(t * M.FPS)))
            y = np.mean(fwd[max(0, f - 9):f + 10], 0)
            yaw = np.degrees(np.arctan2(y[1], y[0])) - v                        # where the camera stands, seen from him
            m = 0.5 * (A.players[who].hips[f] + A.ball.pos[f])
            cam = M.Cam([m[0], m[1], z], dist, 83, yaw - 90, 40, W * M.SS, H * M.SS)
            ids = [q for q, p in A.players.items() if q == who or 0.4 < float((np.append(p.hips[f, :2], 1.0) - cam.pos) @ cam.fwd) - dist < 5]
            im.paste(M.cell(A, f, ids, cam).resize((W, H), Image.LANCZOS), (c * W, r * H))
            D.text((c * W + 6, r * H + 5), f'{(labels or [""] * len(An))[k]} {t:.2f}', font=font, fill=(255, 220, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(out, quality=86)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['play', 'table', 'strip', 'phases'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--play')
    ap.add_argument('--json')
    ap.add_argument('--who', default='O1')
    ap.add_argument('--times')
    ap.add_argument('--views', default='40')
    ap.add_argument('--labels')
    ap.add_argument('--out')
    ap.add_argument('--dist', type=float, default=2.6)
    ap.add_argument('--z', type=float, default=0.8)
    a = ap.parse_args()
    if a.cmd == 'play':
        for i in a.args or ['gev2-lab-ball']:
            with open(os.path.join(SCEN, i + '.json')) as f:
                p = lab_play(json.load(f))
            out = os.path.join(PLAYS, i + '.json')
            with open(out, 'w') as f:
                json.dump(p, f, separators=(',', ':'))
            print('lab', i, '%.1f s' % p['duration'], ' '.join('%s %.2f-%.2f' % tuple(x) for x in p['gev2']['tests']), '->', out)
    elif a.cmd == 'strip':
        strip(a.args, a.who, [float(x) for x in a.times.split(',')], a.out, [float(x) for x in a.views.split(',')], dist=a.dist, z=a.z, labels=a.labels.split(',') if a.labels else None)
        print(a.out)
    elif a.cmd == 'phases':
        from gev2.ball.common import Anim
        res = {p: phases(Anim.load(p)) for p in a.args}
        for p, r in res.items():
            print(os.path.basename(p).replace('.anim.json', ''), json.dumps(r))
        if a.json:
            with open(a.json, 'w') as f:
                json.dump(res, f, indent=1)
    else:
        res = table(a.args)
        show(res)
        if a.json:
            with open(a.json, 'w') as f:
                json.dump(res, f, indent=1)


if __name__ == '__main__':
    main()
