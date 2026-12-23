"""E2A Graphics Engine V2 / QC: bodies. Feet that slide, sink or float, joints beyond their limits, jumps in the motion (metrics of
tools/gev2/motion/slide.py) and bodies that pass through each other (new, capsules of the ball judge)."""
import numpy as np

from piece import find, runs          # first: it puts the folders of the other judges on the path

import slide
from gev2.ball.common import capsules

SLIDE_WARN, SLIDE_FAIL = 0.02, 0.04      # m, drift of a planted foot
SINK = 0.012                             # m, sole under the floor
# how deep two bodies may be inside each other before the eye sees it (m). Contact itself is basketball: only depth is judged.
DEEP = {'core': (0.05, 0.09), 'limb': (0.07, 0.11)}
CORE = ('trunk', 'head', 'thighL', 'thighR', 'shinL', 'shinR')
HOLD = 0.05                              # s, shorter than that nobody sees it
AIR_WARN, AIR_FAIL = 0.80, 0.95          # s without a foot on the floor: a jump of 0.78 m (very good) and of 1.11 m (the best there are)
SIZE = {'trun': 9, 'head': 7, 'thig': 6, 'shin': 5, 'uppe': 4, 'fore': 3, 'foot': 2, 'hand': 1}


def part(n):
    side = {'L': 'left ', 'R': 'right '}.get(n[-1], '')
    return side + (n[:-1] if side else n).replace('upperarm', 'upper arm')


def hanging(A, pid):
    """[(from, to)] seconds in which a player hangs on the ring after a dunk (events of motion/dunk.py): held up, not flying"""
    who, out = None, []
    for e in ((A.extra or {}).get('ball') or {}).get('events') or []:
        who = e.get('who', who)
        if e['k'] == 'hang' and who == pid:
            out.append((e['t'], e['t1']))
    return out


def feet(A):
    """findings of one animation, play seconds"""
    out, M = [], slide.play_metrics(A)
    for pid, m in M['players'].items():
        for side, a, b, d in m['worst']:
            if d > SLIDE_WARN:
                out.append(find('bodies', 'FAIL' if d > SLIDE_FAIL else 'WARN', 'slide', f"{pid}: planted {'left' if side == 'L' else 'right'} foot slides {d * 100:.1f} cm", play_t=a, value=d))
        J = A.joints(pid)
        z = np.min([J['heelL'][:, 2], J['heelR'][:, 2], J['toeL'][:, 2], J['toeR'][:, 2]], 0)
        for a, b in runs(z < -SINK):
            out.append(find('bodies', 'FAIL' if z[a:b].min() < -0.03 or b - a > 0.2 * A.fps else 'WARN', 'sinks', f'{pid}: sole {-z[a:b].min() * 100:.1f} cm under the floor for {(b - a) / A.fps:.2f} s', play_t=a / A.fps, value=-z[a:b].min()))
        if m['float_frames']:
            held = hanging(A, pid)
            on_ring = lambda r: sum(max(0.0, min(t1, r[1] / A.fps) - max(t0, r[0] / A.fps)) for t0, t1 in held)      # noqa: E731
            r = max(runs(z > 0.05), key=lambda r: (r[1] - r[0]) / A.fps - on_ring(r))
            ring = on_ring(r)
            air = (r[1] - r[0]) / A.fps - ring
            if air > AIR_WARN:
                out.append(find('bodies', 'FAIL' if air > AIR_FAIL else 'WARN', 'floats',
                                f'{pid}: in the air for {air:.2f} s' + (f', plus {ring:.2f} s on the ring' if ring else ''), play_t=r[0] / A.fps, value=air))
        if m['limit_frames'] > 2:
            out.append(find('bodies', 'WARN', 'joint limit', f"{pid}: {', '.join(f'{k} {v}' for k, v in m['limits'].items())} frames beyond the joint limit", value=m['limit_frames']))
        for t in pop_times(A, pid)[:3]:
            out.append(find('bodies', 'WARN', 'pop', f'{pid}: the body jumps', play_t=t))
        # a joint that snaps: slide.py lists every frame over 1700 degrees/s; hands may (release, tap of a dribble), the rest may not
        snap = {}
        for t, bone in m['pop_list']:
            if bone.split('.')[0] in ('hips', 'spine', 'chest', 'neck', 'head', 'thigh', 'shin', 'upperarm'):
                snap.setdefault(bone, t)
        for bone, t in list(snap.items())[:3]:
            out.append(find('bodies', 'WARN', 'snap', f'{pid}: {bone} turns faster than 1700 degrees/s', play_t=t))
    return out, M


def pop_times(A, pid):
    """seconds at which the pelvis changes speed like no body can (more than 60 m/s2, the "pops" of slide.py)"""
    acc = np.linalg.norm(np.diff(slide.gauss(A.players[pid].hips, 0.7), 2, axis=0), axis=1) * A.fps ** 2
    return [(r[0] + 1) / A.fps for r in runs(acc > 60)]


def seg_seg(p1, q1, p2, q2):
    """distance of the segments p1-q1 and p2-q2, arrays (..., 3)"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = (d1 * d1).sum(-1), (d2 * d2).sum(-1), (d2 * r).sum(-1)
    c, b = (d1 * r).sum(-1), (d1 * d2).sum(-1)
    den = a * e - b * b
    s = np.where(den > 1e-9, np.clip((b * f - c * e) / np.maximum(den, 1e-9), 0, 1), 0.0)
    t = (b * s + f) / np.maximum(e, 1e-9)
    t2 = np.clip(t, 0, 1)
    s = np.where(t != t2, np.clip((t2 * b - c) / np.maximum(a, 1e-9), 0, 1), s)
    return np.linalg.norm(p1 + d1 * s[..., None] - p2 - d2 * t2[..., None], axis=-1)


def depths(A, i, j, C=None):
    """(frames, core depth, limb depth) of two players over the frames in which they are close"""
    hi, hj = A.players[i].hips, A.players[j].hips
    near = np.where(np.linalg.norm(hi[:, :2] - hj[:, :2], axis=1) < 1.5)[0]
    if not len(near):
        return near, None, None, None
    ci, cj = (C[i], C[j]) if C else (capsules(A, i), capsules(A, j))
    P = lambda c, k: np.stack([x[k][near] for x in c], 1)       # noqa: E731
    d = seg_seg(P(ci, 1)[:, :, None], P(ci, 2)[:, :, None], P(cj, 1)[:, None], P(cj, 2)[:, None])
    dep = np.array([x[3] for x in ci])[None, :, None] + np.array([x[3] for x in cj])[None, None, :] - d
    core = np.array([[a[0] in CORE and b[0] in CORE for b in cj] for a in ci])
    # two arms or a hand on a body are soft contact; the forearm through the trunk is not
    return near, np.where(core, dep, -1).reshape(len(near), -1), np.where(~core, dep, -1).reshape(len(near), -1), ([x[0] for x in ci], [x[0] for x in cj])


def through(A):
    """bodies that are inside each other for longer than HOLD"""
    ids, out, C = list(A.players), [], {}
    for k in ids:
        C[k] = capsules(A, k)
    for n, i in enumerate(ids):
        for j in ids[n + 1:]:
            near, core, limb, names = depths(A, i, j, C)
            if core is None:
                continue
            for kind, D in (('core', core), ('limb', limb)):
                m, w = D.max(1), D.argmax(1)
                full = np.full(A.n, -1.0)
                full[near] = m
                for a, b in runs(full > DEEP[kind][0]):
                    if (b - a) / A.fps < HOLD:
                        continue
                    k = a + int(full[a:b].argmax())
                    p, q = divmod(int(w[np.where(near == k)[0][0]]), len(names[1]))
                    x, y = sorted([(SIZE[names[0][p][:4]], names[0][p], i), (SIZE[names[1][q][:4]], names[1][q], j)])
                    out.append(find('bodies', 'FAIL' if full[k] > DEEP[kind][1] else 'WARN', 'through each other', f'{part(x[1])} of {x[2]} is {full[k] * 100:.0f} cm inside the {part(y[1])} of {y[2]}, for {(b - a) / A.fps:.2f} s', play_t=k / A.fps, value=full[k]))
    return out


def judge(piece):
    out, info = [], {}
    for s in piece.plays():
        A = piece.anim(s)
        if A is None:
            out.append(find('bodies', 'WARN', 'not judged', f'{s.id}: no baked bodies found', shot=s.i + 1))
            continue
        f, M = feet(A)
        T = M['total']
        info[s.id] = {'stances': int(T['stances']), 'drift_max_cm': round(T['drift_max'] * 100, 2), 'slides_over_2_cm': int(T['slides2']), 'sole_under_floor_cm': round(T['pen_max'] * 100, 2)}
        g = through(A)
        info[s.id]['deepest_overlap_cm'] = round(100 * max([x['value'] for x in g], default=0), 1)
        out += [piece.on_screen(x, s.id) for x in f + g]
    return out, info
