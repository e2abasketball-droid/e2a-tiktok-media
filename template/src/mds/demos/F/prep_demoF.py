#!/usr/bin/env python3
"""MDS DEMO F — data prep (run once; writes template/src/mds/demos/F/data/demoF.json, committed: E2A's own narration
timings + play coordinates, no media).

  python3 template/src/mds/demos/F/prep_demoF.py [PROPS_V7_JSON]

Source (READ ONLY): E2AL-004 V7 props on the mount (`e2al004.props.V7.json`, the props the V7 master was rendered from).
  * words: the episode's word timings (`episode.words`, the timings the master's own graphics are anchored to). They are
    NOT a new STT pass; the span's words were cross-checked against the V10 SRT of the same lines (text matches).
  * play + camera: shots 02-drop / 02-2v2 (play drop-good, remap edit->play time, orbit camera keys). The projector below
    re-implements t3d/camera3d.ts (orbit, pitch from straight down, cubic inOut, log-space dolly) and was verified against
    court landmarks on master frames (<= 3 px error, see README).
Outputs per frame of the span: play time + orbit camera; per subtitle group: a y that clears every projected player box
(feet -> head, 2.05 m), the ball and the master's own baked-in caption plates.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'mds'))
import mds_subs  # noqa: E402

PROPS = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/E2A_LEARN/E2AL-004_PNR_DEFENSIVE_COVERAGES/V7/e2al004.props.V7.json'
S0, S1, FPS = 52.0, 66.0, 30
W, H = 1920, 1080

d = json.load(open(PROPS))
ep = d['episode']
shots = [s for s in ep['shots'] if s['id'] in ('02-drop', '02-2v2')]
play = ep['plays']['drop-good']


def ease(name, u):
    u = max(0.0, min(1.0, u))
    if name == 'linear':
        return u
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def orbit_at(keys, lt):
    if lt <= keys[0]['at']:
        return dict(keys[0]['rig'])
    for a, b in zip(keys, keys[1:]):
        if a['at'] <= lt <= b['at']:
            e = ease(b.get('ease', 'inOut'), (lt - a['at']) / max(1e-6, b['at'] - a['at']))
            ra, rb = a['rig'], b['rig']
            L = lambda x, y: x + (y - x) * e
            return {'target': [L(ra['target'][i], rb['target'][i]) for i in range(3)], 'dist': math.exp(L(math.log(ra['dist']), math.log(rb['dist']))),
                    'pitch': L(ra['pitch'], rb['pitch']), 'yaw': L(ra['yaw'], rb['yaw']), 'fov': L(ra['fov'], rb['fov'])}
    return dict(keys[-1]['rig'])


def remap(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def projector(o):
    """t3d/camera3d.ts toCam + pinhole; court x is mirrored on screen (verified on master frames)."""
    p, yw = math.radians(o['pitch']), math.radians(o['yaw'])
    bx, by = -math.sin(yw), math.cos(yw)
    t = o['target']
    pos = [t[0] + o['dist'] * math.sin(p) * bx, t[1] + o['dist'] * math.sin(p) * by, t[2] + o['dist'] * math.cos(p)]
    f = [t[i] - pos[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    up = [0, 0, 1]
    r = [f[1] * up[2] - f[2] * up[1], f[2] * up[0] - f[0] * up[2], f[0] * up[1] - f[1] * up[0]]
    n = math.sqrt(sum(v * v for v in r)); r = [v / n for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    fpx = (H / 2) / math.tan(math.radians(o['fov']) / 2)

    def P(x, y, z=0.0):
        v = [-x - pos[0], y - pos[1], z - pos[2]]
        xc, yc, zc = (sum(v[i] * r[i] for i in range(3)), sum(v[i] * u[i] for i in range(3)), sum(v[i] * f[i] for i in range(3)))
        return W / 2 + fpx * xc / zc, H / 2 - fpx * yc / zc
    return P


def track_at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            k = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k
    return tr[-1][1], tr[-1][2]


# ----------------------------------------------------------------------------------------- per frame camera + play time
frames = []
for i in range(int(round((S1 - S0) * FPS))):
    T = S0 + i / FPS
    sh = shots[0] if T < shots[1]['at'] else shots[1]
    lt = T - sh['at']
    frames.append({'pt': round(remap(sh['remap'], lt), 4), 'cam': {k: (v if not isinstance(v, float) else round(v, 5)) for k, v in orbit_at(sh['camera'], lt).items() if k != 'type'}})

# ----------------------------------------------------------------------------------------- play as BranchData (20 Hz, [x, y])
dt = 0.05
n = int(math.floor(play['duration'] / dt)) + 1
tracks = {pid: [[round(c, 4) for c in track_at(tr, k * dt)] for k in range(n)] for pid, tr in play['tracks'].items()}
branch = {'play': play['id'], 'label': 'drop-good', 'duration': play['duration'], 'dt': dt, 'tracks': tracks,
          'nums': {p: p[1] for p in tracks}, 'ball': [{k: v for k, v in e.items() if k in ('type', 'player', 'from', 'to', 't0', 't1', 'style', 'dribble')} for e in play['ball']],
          'marks': play['marks']}

# ----------------------------------------------------------------------------------------- protected boxes per frame
# master's own baked graphics (from the props `learn` list; boxes measured on master frames at 1920x1080)
BAKED = [
    {'id': 'name-card DROP', 'kind': 'text', 't': [52.806, 55.123], 'box': [40, 40, 470, 300]},
    {'id': 'caption OVER THE TOP', 'kind': 'text', 't': [55.223, 59.583], 'box': [570, 884, 790, 92]},
    {'id': 'caption THE BIG BUYS TIME', 'kind': 'text', 't': [59.783, 66.063], 'box': [640, 852, 650, 124]},
    {'id': 'badge FREEZE', 'kind': 'text', 't': [61.343, 63.356], 'box': [1660, 46, 210, 64]},
    {'id': 'chapter tag', 'kind': 'text', 't': [52.556, 66.0], 'box': [40, 40, 470, 64]},
    {'id': 'legend', 'kind': 'text', 't': [52.0, 66.0], 'box': [70, 1028, 640, 40]},
    {'id': 'bug', 'kind': 'logo', 't': [52.0, 66.0], 'box': [1620, 1024, 260, 50]},
]


def player_boxes(fr):
    P = projector(fr['cam'])
    out = []
    for pid in tracks:
        x, y = track_at(play['tracks'][pid], fr['pt'])
        fx, fy = P(x, y, 0)
        hx, hy = P(x, y, 2.05)
        sx = abs(P(x + 0.45, y)[0] - P(x - 0.45, y)[0])
        out.append({'id': pid, 'kind': 'player', 'box': [min(fx, hx) - sx / 2, hy, sx, fy - hy + sx * 0.35]})
    return out


def boxes_at(i):
    T = S0 + i / FPS
    return player_boxes(frames[i]) + [b for b in BAKED if b['t'][0] <= T < b['t'][1]]


MARGIN = {'player': 12, 'ball': 40, 'text': 12, 'logo': 16}


def hit(b, sub):
    m = MARGIN[sub['kind']]
    x, y, w, h = sub['box']
    return not (b[0] + b[2] <= x - m or b[0] >= x + w + m or b[1] + b[3] <= y - m or b[1] >= y + h + m)


# ----------------------------------------------------------------------------------------- words + subtitle groups
# words that START inside the span; the last aligned word ('recovers.') runs into the pause, so its end is clipped to the span
words = [w for w in ep['words'] if S0 - 1e-6 <= w['start'] < S1 - 0.3]
ws = [{'text': w['text'], 'start': round(w['start'] - S0, 3), 'end': round(min(w['end'], S1 - 0.6) - S0, 3)} for w in words]
# one-line groups: the only clean band between the lowest player and the master's caption plate is ~80 px tall
subs = mds_subs.build(ws, cfg={'max_lines': 1, 'max_line': 50}, fps=FPS)
FS, CHW = 52.0, 0.52  # educational style at 1080 high (56-64 range * 0.85), Inter Tight ~0.52 em per char
positions, uncleared = [], []
prev_y = 800
for g in subs['groups']:
    tw = max(len(l) for l in g['lines']) * FS * CHW + 24
    i0, i1 = int(g['start'] * FPS), min(len(frames) - 1, int(g['end'] * FPS))
    best = None
    for y in range(760, 900, 2):  # candidate text tops; 1-line block ~ 1.16 * FS tall
        b = [(W - tw) / 2, y - 6, tw, FS * 1.16 + 12]
        bad = sum(1 for i in range(i0, i1 + 1, 3) for s in boxes_at(i) if hit(b, s))
        score = bad * 100 + abs(y - prev_y) * 0.05 + abs(y - 800) * 0.01  # stay put unless a subject forces a move
        if best is None or score < best[0]:
            best = (score, y, bad)
    prev_y = best[1]
    positions.append({'id': g['id'], 'slot': 'bottom', 'y': best[1]})
    if best[2]:
        uncleared.append({'id': g['id'], 'text': g['text'], 'y': best[1], 'conflict_samples': best[2]})

out = {
    'source': {'episode': 'E2AL-004 Pick and Roll Defensive Coverages', 'master': 'V7 (E2AL-004_Pick-and-Roll-Defensive-Coverages_16x9_1080p_master_V7.mp4)',
               'span_s': [S0, S1], 'props': 'e2al004.props.V7.json', 'shots': [s['id'] for s in shots], 'chapter': {'n': 2, 'total': 10, 'title': 'Drop coverage'}},
    'fps': FPS, 'frames': frames, 'branch': branch, 'words': ws, 'subs': {'groups': subs['groups'], 'meta': subs['meta']},
    'subPositions': positions, 'subReport': {**subs['report'], 'uncleared': uncleared}, 'baked': BAKED,
}
os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'data', 'demoF.json'), 'w'), separators=(',', ':'))
# a readable layout file for tools/mds/mds_qc.py --layout (subjects at a few times)
print(json.dumps({'groups': [(g['id'], g['text'], round(g['start'], 2), round(g['end'], 2)) for g in subs['groups']], 'positions': positions, 'uncleared': uncleared}, indent=1))
