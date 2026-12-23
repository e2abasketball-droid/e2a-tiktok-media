#!/usr/bin/env python3
"""The foot in the AIR, the half that slide.py and behaviour.py do not look at: a foot that travels must leave the floor and may not fly faster than a leg can.

    python3 tools/gev2/motion/swing.py a.anim.json [b.anim.json ...] [--json out.json] [--top 8]

skim   the lowest point of the shoe is under 2 cm while it moves faster than 3 m/s over the floor, for 3 frames or more: it scrapes or skates (a dragged toe of a stop is slower, a real swing passes at 4-10 cm)
whip   the ankle goes faster than 14 m/s for 2 frames or more: in a game the swing foot reaches two and a half to three times the speed of the body (about 12 m/s in a cut at 4.5 m/s)

Why it exists: closing the hops of V2.1 with extra quick steps took `hops` from 11 to 0 and left 13 skims (6 m of skating) that no judge saw. A repair of the feet counts only if this table stays at 0."""
import argparse
import json
import os
import sys

import numpy as np

sys.path[:0] = [os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))]
from anim import Anim  # noqa: E402

LOW, FAST, SKIM_FRAMES, WHIP, WHIP_FRAMES = 0.02, 3.0, 3, 14.0, 2


def runs(c):
    d = np.diff(np.concatenate([[0], np.asarray(c, int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def moments(heel, toe, ankle, fps):
    """[(kind, first frame, last + 1, cm travelled, peak speed)] of one foot; heel, toe, ankle (n, 3) in metres"""
    speed = lambda P, k: np.linalg.norm(np.gradient(P[:, :k], axis=0), axis=1) * fps
    tip = toe[:, 2] <= heel[:, 2]
    low, v, fly = np.where(tip, toe[:, 2], heel[:, 2]), np.where(tip, speed(toe, 2), speed(heel, 2)), speed(ankle, 3)
    return [(kind, p, q, round(100 * float(np.linalg.norm(P[q - 1] - P[p]))), round(float(w[p:q].max()), 1))
            for kind, P, c, w, least in (('skim', toe, (low < LOW) & (v > FAST), v, SKIM_FRAMES), ('whip', ankle, fly > WHIP, fly, WHIP_FRAMES)) for p, q in runs(c) if q - p >= least]


def judge(path):
    """list of events of one file: kind, player, foot, t0, t1 (play seconds), cm travelled, peak speed, mean speed of the body"""
    a, out = Anim.load(path), []
    for i in a.players:
        J = a.joints(i)
        go = np.linalg.norm(np.gradient(J['pelvis'][:, :2], axis=0), axis=1) * a.fps
        for s in 'LR':
            out += [{'kind': k, 'player': i, 'foot': s, 't0': round(p / a.fps, 3), 't1': round(q / a.fps, 3), 'cm': cm, 'peak': top, 'body': round(float(go[p:q].mean()), 1)}
                    for k, p, q, cm, top in moments(J['heel' + s], J['toe' + s], J['an' + s], a.fps)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--json')
    ap.add_argument('--top', type=int, default=8)
    o = ap.parse_args()
    res = {}
    for f in o.files:
        r = res[f] = judge(f)
        n = {k: [e for e in r if e['kind'] == k] for k in ('skim', 'whip')}
        print(f"{os.path.basename(f)}: {len(n['skim'])} skims ({sum(e['cm'] for e in n['skim'])} cm), {len(n['whip'])} whips")
        for k in ('skim', 'whip'):
            for e in sorted(n[k], key=lambda e: -e['cm'])[:o.top]:
                print(f"  {k} {e['player']} {e['foot']}  {e['t0']:.2f}-{e['t1']:.2f} s  {e['cm']} cm  peak {e['peak']} m/s  (body {e['body']} m/s)")
    if o.json:
        json.dump(res, open(o.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
