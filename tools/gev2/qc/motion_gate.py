"""E2A Graphics Engine V2 / QC: MOTION GATE (Zoom Rip V002, 27 Dec 2026). Strict, frame-by-frame basketball motion check of one baked play
(e2a.anim/v1 + play json), for the phases A-E of a tactical rebuild, BEFORE any edit or render.

Why a second judge: judge_bodies.py forgives what the eye rarely sees in a finished edit (5 cm of trunk, 7 cm of limb, anything
shorter than 0.05 s). A review frame by frame, a slow replay or a close camera shows those too. This gate tells apart
  * normal sporting proximity      (no capsule overlap)
  * legitimate contact             (screener vs the screened defender around the contact, a hand on a body: <= LEGAL depth)
  * impossible mesh penetration    (anything deeper, any duration, any pair)
and adds, from the existing validators (nothing is re-implemented): planted-foot slides (motion/slide.py), every ball finding of
ball/validate.py (possession, palm gaps, ball through bodies, gravity) and the legality of every screen (tactics/scenario.py).

Opt-in tool: no default of the engine changes. Usage
  python3 tools/gev2/qc/motion_gate.py /tmp/x/anim/<play>.anim.json template/tactical/plays/<play>.json [--json out.json] [--from 0 --to 9]
Exit code 0 = PASS, 1 = FAIL. Regression tests: tools/gev2/qc/test_motion_gate.py.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'motion'), os.path.join(HERE, '..', 'tactics'), os.path.join(HERE, '..', '..')]

from piece import runs                                   # noqa: E402  (puts the judges on the path)
import slide                                             # noqa: E402
from gev2.anim import Anim                               # noqa: E402
from gev2.ball.common import capsules                    # noqa: E402
from gev2.ball import validate as BV                     # noqa: E402
import judge_bodies as JB                                # noqa: E402

# metres of capsule overlap. Capsules are already a little fatter than the meshes, so 0 overlap = a visible gap of a few mm.
TOUCH = 0.012            # skin touches skin (shirts, a brushed shoulder): fine anywhere
LEGAL = 0.03             # legal screen contact
HAND = 0.06              # a hand on a body (hand check, arm bar, reaching): the hand capsule reaches the fingertips, so <= 6 cm is a hand
                         # pressed on a shirt; deeper = fingers through the body
SLIDE = 0.025            # m of drift of a planted foot that the eye catches in slow motion
CORE = JB.CORE


def pair_overlap(A, C, i, j):
    """per frame: (deepest core-core overlap, deepest overlap with a limb, names) of players i and j (-1 where far apart)"""
    near, core, limb, names = JB.depths(A, i, j, C)
    fc, fl = np.full(A.n, -1.0), np.full(A.n, -1.0)
    wc, wl = np.zeros(A.n, int), np.zeros(A.n, int)
    if core is not None:
        fc[near], fl[near] = core.max(1), limb.max(1)
        wc[near], wl[near] = core.argmax(1), limb.argmax(1)
    return fc, fl, wc, wl, names


def screen_windows(play, fps):
    """{(screener, defender): [(frame from, frame to)]} where contact is legal: from the set to 0.45 s after the contact (or the end of
    the screen). Read from the play's own screen list, so it follows any scenario."""
    out = {}
    for s in play.get('screens') or (play.get('gev2') or {}).get('screens') or []:      # scenario.py plays keep the list under gev2 (top level is empty)
        t0 = s.get('set', s.get('start', 0))
        t1 = s.get('end', t0 + 1.2)
        out.setdefault(tuple(sorted((s['who'], s['on']))), []).append((int(t0 * fps), int((t1 + 0.45) * fps)))
    return out


def arm_bar(i, j, who, guards):
    """a defender's forearm on the man he guards (legal arm bar / hand check, part of every on-ball and trail defence)"""
    d = i if guards.get(i) == j else j if guards.get(j) == i else None
    return d is not None and f'forearm of {d}' in who


def in_any(k, wins):
    return any(a <= k <= b for a, b in wins)


def bodies(A, play, f0, f1):
    ids, C = list(A.players), {}
    for k in ids:
        C[k] = capsules(A, k)
    legal = screen_windows(play, A.fps)
    guards = {p['id']: p.get('guards') for p in play.get('players') or [] if p.get('guards')}
    out, worst = [], {}
    for n, i in enumerate(ids):
        for j in ids[n + 1:]:
            fc, fl, wc, wl, names = pair_overlap(A, C, i, j)
            if names is None:
                continue
            wins = legal.get(tuple(sorted((i, j))), [])
            for kind, D, W in (('core', fc, wc), ('limb', fl, wl)):
                d = D.copy()
                d[:f0], d[f1:] = -1, -1
                worst[(i, j, kind)] = float(d.max())
                for a, b in runs(d > TOUCH):
                    k = a + int(d[a:b].argmax())
                    p, q = divmod(int(W[k]), len(names[1]))
                    who = f'{JB.part(names[0][p])} of {i} / {JB.part(names[1][q])} of {j}'
                    screen = all(in_any(x, wins) for x in range(a, b))
                    if screen and d[k] <= LEGAL:
                        level = 'OK'
                        why = 'legal screen contact'
                    elif kind == 'limb' and d[k] <= LEGAL:
                        level = 'WARN'
                        why = 'limb touch'
                    elif kind == 'limb' and 'hand' in who and d[k] <= HAND:
                        level = 'WARN'
                        why = 'hand on body'
                    elif kind == 'limb' and d[k] <= HAND and arm_bar(i, j, who, guards):
                        level = 'WARN'
                        why = 'arm bar on his man'
                    else:
                        level = 'FAIL'
                        why = 'bodies inside each other'
                    out.append({'cat': 'bodies', 'level': level, 'code': why, 't': round(a / A.fps, 3), 't1': round(b / A.fps, 3),
                                'value': round(float(d[k]), 3), 'text': f'{who}: {d[k] * 100:.1f} cm for {(b - a) / A.fps:.2f} s'})
    return out, worst


def feet(A, f0, f1):
    out, M = [], slide.play_metrics(A)
    for pid, m in M['players'].items():
        for side, a, b, d in m['worst']:
            if d > SLIDE and f0 <= a < f1:
                out.append({'cat': 'feet', 'level': 'FAIL', 'code': 'planted foot slides', 't': round(a / A.fps, 3), 't1': round(b / A.fps, 3),
                            'value': round(d, 3), 'text': f"{pid}: {'left' if side == 'L' else 'right'} foot slides {d * 100:.1f} cm"})
    return out


def ball(A, play, f0, f1):
    out, r = [], BV.validate(A, play)
    for f in r['findings']:
        if f['level'] not in ('ERROR', 'WARN') or not (f0 / A.fps - 0.05 <= f['t'] <= f1 / A.fps):
            continue
        out.append({'cat': 'ball', 'level': 'FAIL' if f['level'] == 'ERROR' else 'WARN', 'code': f['code'].lower().replace('_', ' '),
                    't': f['t'], 't1': f.get('t1', f['t']), 'value': f.get('value'),
                    'text': f"{(f.get('who') or '') + ': ' if f.get('who') else ''}{f['info']}"})
    return out


BALL_R = 0.12            # m, radius of the ball
GRIP = 0.17              # m from the ball centre to the nearest hand capsule axis while a hand holds it (radius + palm + capsule)


def hand_gap(A, C, pid, k, P):
    """distance from ball centre P (3,) to the nearest of the two hand segments of player pid at frame k"""
    best = 9.0
    for name, a, b, r in C[pid]:
        if name in ('handL', 'handR'):
            best = min(best, float(JB.seg_seg(P[None], P[None], a[k][None], b[k][None])[0]))
    return best


def handoffs(A, play, f0, f1):
    """every dribble handoff of the play, the 8 steps of a real exchange: the giver holds and presents the ball, the taker's hands arrive,
    BOTH have a hand on it at the same moment, the giver lets go, the taker secures it, and only then the first bounce. Numbers per phase."""
    C = {}
    out = []
    for e in play.get('ball') or []:
        if e.get('type') != 'pass' or e.get('style') != 'handoff':
            continue
        g, r, t0, t1 = e['from'], e['to'], e['t0'], e['t1']
        if not (f0 / A.fps <= t0 <= f1 / A.fps):
            continue
        for x in (g, r):
            C.setdefault(x, capsules(A, x))
        P = A.ball.pos
        fr = lambda a, b: range(max(0, int(a * A.fps)), min(A.n, int(b * A.fps) + 1))       # noqa: E731
        before = max(hand_gap(A, C, g, k, P[k]) for k in fr(t0 - 0.15, t0))
        both = [max(hand_gap(A, C, g, k, P[k]), hand_gap(A, C, r, k, P[k])) for k in fr(t0, t1)]
        float_ = max(min(hand_gap(A, C, g, k, P[k]), hand_gap(A, C, r, k, P[k])) for k in fr(t0, t1))
        after = max(hand_gap(A, C, r, k, P[k]) for k in fr(t1 - 0.05, t1))       # the taker's hand is on the ball when the exchange ends (a catch-and-go push may start at t1)
        shared = sum(1 for x in both if x <= GRIP) / A.fps
        nxt = next((x for x in play['ball'] if x.get('type') == 'hold' and x.get('player') == r and x['from'] >= t1 - 1e-3), None)
        bounce = None
        if nxt and nxt.get('dribble'):
            z = P[int(t1 * A.fps):int((t1 + 1.0) * A.fps), 2]
            low = [k for k in range(1, len(z) - 1) if z[k] <= z[k - 1] and z[k] < z[k + 1] and z[k] < BALL_R + 0.13]     # floor contact (sampled)
            bounce = round(float(low[0]) / A.fps, 2) if low else None
        checks = [('giver holds and presents', before <= GRIP, f'{before * 100:.0f} cm'),
                  ('both hands on the ball together', shared >= 2 / A.fps, f'{shared:.2f} s ({round(shared * A.fps)} frames)'),
                  ('ball never floats between them', float_ <= GRIP + 0.03, f'{float_ * 100:.0f} cm'),
                  ('taker secures it', after <= GRIP, f'{after * 100:.0f} cm'),
                  ('first bounce only after the catch', bounce is None or bounce >= 0.12, f'{bounce} s after')]
        for name, ok, val in checks:
            out.append({'cat': 'handoff', 'level': 'OK' if ok else 'FAIL', 'code': name, 't': t0, 't1': t1,
                        'text': f'{g} -> {r} {t0:.2f}-{t1:.2f} s: {name}: {val}'})
    return out


def screens(play_path):
    import scenario as SC
    out, r = [], SC.validate(json.load(open(play_path)))
    for s in r.get('screens', []):
        ok = s.get('verdict') == 'LEGAL' and s.get('contact') is not None
        out.append({'cat': 'screens', 'level': 'OK' if ok else 'FAIL', 'code': 'screen ' + ('legal' if ok else 'not legal / no contact'),
                    't': s.get('contact') or s.get('set') or 0, 'text': f"{s.get('who')} on {s.get('on')}: {s.get('verdict')} set {s.get('set')} contact {s.get('contact')}"})
    return out


def gate(anim_path, play_path, t_from=0.0, t_to=None):
    A = Anim.load(anim_path)
    play = json.load(open(play_path))
    f0, f1 = int(t_from * A.fps), int((t_to if t_to is not None else A.duration) * A.fps) + 1
    b, worst = bodies(A, play, f0, f1)
    out = b + feet(A, f0, f1) + ball(A, play, f0, f1) + handoffs(A, play, f0, f1)
    try:
        out += screens(play_path)
    except Exception as e:                       # noqa: BLE001  (the screens summary is optional: the play may have none)
        out.append({'cat': 'screens', 'level': 'WARN', 'code': 'not read', 't': 0, 'text': str(e)[:120]})
    out.sort(key=lambda x: (x['t'], x['cat']))
    fails = [x for x in out if x['level'] == 'FAIL']
    return {'verdict': 'FAIL' if fails else 'PASS', 'fails': len(fails), 'warns': sum(x['level'] == 'WARN' for x in out), 'findings': out,
            'deepest_core_cm': round(100 * max([v for (i, j, k), v in worst.items() if k == 'core'] + [0]), 1),
            'deepest_limb_cm': round(100 * max([v for (i, j, k), v in worst.items() if k == 'limb'] + [0]), 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('anim')
    ap.add_argument('play')
    ap.add_argument('--json')
    ap.add_argument('--from', dest='t_from', type=float, default=0.0)
    ap.add_argument('--to', dest='t_to', type=float)
    ap.add_argument('--all', action='store_true', help='also list OK lines (legal screen contacts, legal screens)')
    a = ap.parse_args()
    r = gate(a.anim, a.play, a.t_from, a.t_to)
    print(f"MOTION GATE {r['verdict']}: {r['fails']} FAIL, {r['warns']} WARN, deepest core {r['deepest_core_cm']} cm, limb {r['deepest_limb_cm']} cm")
    for x in r['findings']:
        if x['level'] != 'OK' or a.all:
            print(f"  {x['level']:4} {x['t']:6.2f}s {x['cat']:7} {x['code']}: {x['text']}")
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    sys.exit(0 if r['verdict'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
