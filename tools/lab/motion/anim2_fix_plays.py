#!/usr/bin/env python3
"""E2A INNOVATION LAB - Wave D anim2: generator-side feasibility fixes under NEW ids (originals and v2 never written).

  python3 -I tools/lab/motion/anim2_fix_plays.py            # writes the 3 *-v3 plays into template/tactical/plays/

Every change is made with tools/lab/motion/feasible.py (retime_run: the SAME authored path, a feasible speed profile,
start / arrival moved only into standing time). Ball events, marks, claims, actions: identical to the v2 source.

  horns-rp-a-help-v3  (from horns-rp-a-help-v2)  X1 over-the-screen trail 4.14 m in 1.45 s (5.50-6.95 s, turn r 0.66 m,
        qc2 16.5 m/s2 x2). Needs >= 1.81 s (design limits). Now starts with O1 using the screen (screenUse 5.25 s) and
        arrives 7.10 s (his next move is 7.15 s): 1.85 s, same path.
  horns-rp-b-stay-v3  (from horns-rp-b-stay-v2)  same X1 fix (next move 7.45 s) + X4 'stays with Four' 2.01 m in 0.75 s
        (6.80-7.55 s, qc2 17.7 m/s2 x2). Needs >= 1.12 s: still starts at the 'stay' mark 6.80 s, arrives 7.95 s (the
        claim 'X4 near O4 at rollCatch 8.10 s' is read after the arrival).
  lab-lm-right-v3     (from lab-lm-right-v2)  key intervals of 2-9 ms (generator rounding: a dense key at 2.28 s plus the
        exact arrival at 2.2845 s) make the engine's clamped spline spike (test-play.mts X4 37.6 m/s2 at 2.28 s). The micro
        keys are dropped, then every run that still exceeds test-play's 22 m/s2 (1/120 s) is re-timed on its own times
        (design limits, else QC_SAFE).
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, HERE)
import feasible as F  # noqa: E402
import lint_play as LP  # noqa: E402

NOTE = 'ANIM2 (2026-12-20, Innovation Lab Wave D, tools/lab/motion/anim2_fix_plays.py + feasible.py): '


def load(pid):
    return json.load(open(os.path.join(PLAYS, f'{pid}.json')))


def derive(src_v2, note):
    p = copy.deepcopy(load(src_v2))
    base = src_v2[:-3]
    p['id'] = f'{base}-v3'
    p['title'] = p.get('title', base).replace('(playfix', '(anim2 feasible timing; playfix')
    p['notes'] = list(p.get('notes') or []) + [NOTE + note]
    p['feasibleOf'] = src_v2
    return p


def save(p):
    assert p['id'].endswith('-v3') and p['id'] != p['feasibleOf']
    out = os.path.join(PLAYS, f'{p["id"]}.json')
    json.dump(p, open(out, 'w'), indent=1)
    return out


def retime(p, pid, t_in, t0=None, t1=None, log=None):
    for L, name in ((F.LIMITS, 'design'), (F.QC_SAFE, 'qc_safe')):
        new, pl = F.retime_run(p['tracks'][pid], t_in, t0, t1, L=L, who=pid)
        if pl.feasible:
            p['tracks'][pid] = new
            if log is not None:
                log.append(f'{pid} run@{t_in:.2f}: {name}: {pl.explain()}')
            return pl
    raise SystemExit(f'infeasible: {pl.explain()}')


def x1_trail(p, log):
    # the over-the-screen trail (authored 5.50-6.95 s); O1 uses the screen at marks.screenUse
    return retime(p, 'X1', 6.0, t0=p['marks']['screenUse'], t1=7.10, log=log)


def a_help():
    log = []
    p = derive('horns-rp-a-help-v2', 'X1 trail over the screen re-timed on the same path: 5.25-7.10 s (was 5.50-6.95 s, qc2 16.5 m/s2 turn).')
    x1_trail(p, log)
    return p, log


def b_stay():
    log = []
    p = derive('horns-rp-b-stay-v2', 'X1 trail over the screen re-timed 5.25-7.10 s (was 5.50-6.95 s); X4 stays with Four re-timed '
               '6.80-7.95 s (was 6.80-7.55 s, qc2 17.7 m/s2), same paths.')
    x1_trail(p, log)
    retime(p, 'X4', 7.2, t0=6.8, t1=7.95, log=log)
    return p, log


def lm_right():
    log = []
    p = derive('lab-lm-right-v2', 'micro key intervals (< 12 ms) dropped; runs still above test-play 22 m/s2 re-timed on their own times.')
    for pid, tr in p['tracks'].items():
        keep = [tr[0]]
        for w in tr[1:]:
            if w[0] - keep[-1][0] < F.MICRO_KNOT and len(keep) > 1:
                log.append(f'{pid}: dropped key {keep[-1]} ({(w[0] - keep[-1][0]) * 1000:.1f} ms before {w})')
                keep[-1] = w            # keep the later (exact arrival / stop) key
            else:
                keep.append(w)
        p['tracks'][pid] = keep
    for _ in range(3):
        rep = LP.lint_dict(p)
        hot = [f for f in rep['findings'] if f['cls'] == 'ERROR']
        if not hot:
            break
        done = set()
        for f in hot:
            k = (f['player'], tuple(f['run'] or ()))
            if f['run'] and k not in done:
                done.add(k)
                retime(p, f['player'], (f['run'][0] + f['run'][1]) / 2, log=log)
    return p, log


def main():
    for fn in (a_help, b_stay, lm_right):
        p, log = fn()
        print('wrote', save(p))
        for l in log:
            print('   ', l)


if __name__ == '__main__':
    main()
