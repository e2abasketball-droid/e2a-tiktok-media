#!/usr/bin/env python3
"""E2AL-059 V3 (owner review 20 Dec, item 3 'DRIVE AND KICK', 3:30): 059 copies of the two E2AL-038 plays it reuses,
with D2 (X2) in a real help position instead of glued to the weak-side corner.

E2AL-038 plays.py does not reproduce its committed JSONs any more (shared lib drift), so, as E2AL-006 V4 did, the
committed V2 JSONs are post-processed deterministically. Only X2's track changes (from the swing pass on); every other
player, the ball, the marks and the actions are the committed ones. E2AL-038 itself is untouched.

  e2al38-p3        -> e2al59-p3         swing (ball one pass away): D2 to the gap (5.0, 2.3); trailer pass (ball at the
                                        top, two passes away): HELP (3.9, 3.3), sees ball and man; drive: the big (D4)
                                        steps up to stop it -> D2 rotates to protect the pass to O5 (2.1, 3.6); kick-out
                                        to the far wing: D2 holds O5 until D4 is back, then on the swing back to the right
                                        wing (one pass away again) returns to the gap (4.9, 2.4)
  e2al38-m-trailer -> e2al59-m-trailer  same help positions up to the trailer's three (consistency of the mistake clip)

  python3 learn/episodes/E2AL-059/_v3plays.py        (from template/; idempotent)
"""
import json, math, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BASE = '8d1e822f'   # media commit of the V2 master (the 038 JSONs it rendered)
git = lambda path: json.loads(subprocess.check_output(['git', 'show', f'{BASE}:template/{path}'], cwd=T))
ss = lambda u: u * u * (3 - 2 * u)

# coach-frame keys (t, sx, y): X2 holds between keys with the same position, smoothstep between the others
P3 = [(5.45, None), (6.35, (5.0, 2.3)), (7.35, (5.0, 2.3)), (8.25, (3.9, 3.3)), (8.55, (3.9, 3.3)), ('via', (3.3, 4.4)), (9.6, (2.1, 3.7)),
      (12.4, (2.1, 3.7)), ('via', (3.4, 4.6)), (13.8, (4.9, 2.4))]   # 'via' = Bezier control point: around O5 (ball side)
MT = [(5.45, None), (6.35, (5.0, 2.3)), (7.35, (5.0, 2.3)), (8.25, (3.9, 3.3))]
JOBS = {'e2al38-p3': ('e2al59-p3', P3), 'e2al38-m-trailer': ('e2al59-m-trailer', MT)}


def pos(tr, t):
    if t <= tr[0][0]:
        return -tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return -(a[1] + u * (b[1] - a[1])), a[2] + u * (b[2] - a[2])
    return -tr[-1][1], tr[-1][2]


def rebuild(tr, keys):
    """keys (t, (sx, y)); ('via', c) between two keys = quadratic Bezier control point (one continuous move, no stop)"""
    keys = [(keys[0][0], pos(tr, keys[0][0]))] + keys[1:]
    segs, i = [], 0
    while i < len(keys) - 1:
        if keys[i + 1][0] == 'via':
            segs.append((keys[i][0], keys[i + 2][0], keys[i][1], keys[i + 1][1], keys[i + 2][1]))
            i += 2
        else:
            a, b = keys[i][1], keys[i + 1][1]
            segs.append((keys[i][0], keys[i + 1][0], a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b))
            i += 1
    out = []
    for t, x, y in tr:
        if t < keys[0][0]:
            out.append([t, x, y])
            continue
        sx, sy = keys[-1][1]
        for ta, tb, A, C, B in segs:
            if ta <= t <= tb:
                u = ss((t - ta) / (tb - ta))
                sx = (1 - u) ** 2 * A[0] + 2 * u * (1 - u) * C[0] + u * u * B[0]
                sy = (1 - u) ** 2 * A[1] + 2 * u * (1 - u) * C[1] + u * u * B[1]
                break
        out.append([t, round(-sx, 4), round(sy, 4)])
    return out


def audit(p, x='X2'):
    tr = p['tracks'][x]
    vmax = max(math.hypot(b[1] - a[1], b[2] - a[2]) / (b[0] - a[0]) for a, b in zip(tr, tr[1:]))
    dmin = min((math.dist(pos(tr, t), pos(p['tracks'][o], t)), o, round(t, 2)) for o in p['tracks'] if o != x
               for t in [k * 0.04 for k in range(int(p['duration'] / 0.04))])
    return round(vmax, 2), (round(dmin[0], 2), dmin[1], dmin[2])


for src, (dst, keys) in JOBS.items():
    p = git(f'tactical/plays/{src}.json')
    p['id'] = dst
    p['title'] = p['title'] + ' (E2AL-059 V3: D2 in help)'
    p['tracks']['X2'] = rebuild(p['tracks']['X2'], keys)
    p.setdefault('notes', [])
    if isinstance(p['notes'], list):
        p['notes'].append('E2AL-059 V3: X2 help positions from the swing pass (owner review 20 Dec, drive and kick)')
    json.dump(p, open(os.path.join(T, 'tactical', 'plays', f'{dst}.json'), 'w'), indent=1)
    print(dst, 'X2 vmax m/s, nearest player (m, who, t):', audit(p))
