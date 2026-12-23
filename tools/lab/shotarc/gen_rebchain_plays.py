#!/usr/bin/env python3
"""Lab rebchain: the two CHAINED-rebound plays (same missed three, same simulated carom, two outcomes).

  python3 -I tools/lab/shotarc/gen_rebchain_plays.py [--force] [--report /tmp/lab/rebchain/gen.json]

Base: zone32d-c-shot-boxout (2-3 zone, O3 misses a contested right-wing three, the zone boxes out). Both plays use the
gravity shot arc and the SAME miss (hit 0.10 m, hitLat 0.125 m -> the ball caroms long to the weak side, left block).
rebound_chain.py decides who gets it (first to reach a catch window under the human move / jump limits):
  zone32d-c-rebchain-def  X5 boxes out O4 (base tracks)       -> X5 defensive rebound, possession O -> X, X5 chins it
  zone32d-c-rebchain-off  X5 ball-watches into the lane, O4    -> O4 offensive rebound (possession stays O), kick-out
                          crashes the weak side unboxed           pass to O1 at the top
New ids only: refuses to overwrite unless --force (only for these two ids).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rebound_chain as rc  # noqa: E402
import feasible as fz  # noqa: E402

BASE = 'zone32d-c-shot-boxout'
MISS = dict(hit=0.10, hit_lat=0.125)
IDS = ('zone32d-c-rebchain-def', 'zone32d-c-rebchain-off')


def common(p, pid, title, note):
    p['id'] = pid
    p['title'] = title
    p['concept'] = p.get('concept', '') + ' + chained rebound (Lab rebchain)'
    p.setdefault('notes', []).append(note)
    return p


def base(dur):
    p = rc.extend(json.load(open(os.path.join(rc.PLAYS, BASE + '.json'))), dur)
    p['v33arms2'] = True          # Rebound IQ V2 human arms (existing opt-in); set BEFORE the chain: it moves the catch point
    return p


def build_def():
    p = base(5.3)
    out, rep = rc.chain(p, **MISS)
    out['marks'].update({'rebCatch': out['ball'][-2]['t1']})
    note = ('2026-12-21 Lab rebchain: zone32d-c-shot-boxout + gravity arc + CHAINED rebound bake (tools/lab/shotarc/rebound_chain.py): '
            f"the simulated carom is caught by {rep['rebounder']} at {rep['catch_t']} s (defensive rebound, possession O -> X), "
            'reb.path ends at his V3.3 overhead catch point. Not for production without owner review.')
    return common(out, IDS[0], 'Zone 2-3: box out -> defensive rebound (Lab rebchain)', note), rep


def build_off():
    p = base(6.2)
    T = p['tracks']
    # X5 does NOT box out: he turns to watch the ball and drifts into the lane
    # (from his rest at the lane line, 2.25 s, a feasible slow drift: tools/lab/motion/feasible.py)
    pl = fz.plan_move((-0.35, 2.35), (-0.9, 3.0), t_arrive=3.2, t_start=2.3, who='X5')
    assert pl.feasible, pl.explain()
    T['X5'] = [k for k in T['X5'] if k[0] <= 2.25] + [list(k) for k in pl.keys] + [[6.2, -0.9, 3.0]]
    # O4 crashes the weak side unboxed
    T['O4'] = [k for k in T['O4'] if k[0] <= 2.45] + [[2.65, -6.0, 1.42], [2.85, -5.25, 1.6], [3.05, -4.5, 1.78], [3.25, -3.95, 1.9], [3.4, -3.8, 1.93], [6.2, -3.8, 1.93]]
    for a in p['actions'].get('X5', []):
        if a['from'] >= 2.6:
            a['face'] = 'ball'
    # O4 squares up to O1 for the kick-out after landing (set before the chain: facing moves the catch point)
    p['actions']['O4'] = [{'type': 'face', 'from': 0, 'to': 4.35, 'face': 'ball'}, {'type': 'face', 'from': 4.35, 'to': 6.2, 'face': 'O1'}]
    p['claims'] = [c for c in p['claims'] if c.get('says') != 'find a body (X5 on O4)'] + [
        {'type': 'far', 'a': 'X5', 'b': 'O4', 'at': 'box', 'min': 2.0, 'says': 'X5 watches the ball: nobody boxes out O4'}]
    out, rep = rc.chain(p, hold_to=4.75, **MISS)
    reb = out['ball'][-2]
    rb = reb['player']
    # kick-out to O1 at the top (chest pass, 0.65 s), O1 holds to the end
    out['ball'] += [{'type': 'pass', 'from': rb, 'to': 'O1', 't0': 4.75, 't1': 5.4, 'style': 'chest', 'eyes': 0.3},
                    {'type': 'hold', 'player': 'O1', 'from': 5.4, 'to': 6.2}]
    out['marks'].update({'rebCatch': reb['t1'], 'kickOut': 4.75, 'kickCatch': 5.4})
    rep['finalize_residual_cm'] = round(rc.finalize(out) * 100, 2)
    note = ('2026-12-21 Lab rebchain: zone32d-c-shot-boxout with X5 ball-watching (no box-out) and O4 crashing + gravity arc + '
            f"CHAINED rebound bake: {rep['rebounder']} gets the offensive rebound at {rep['catch_t']} s and kicks out to O1. "
            'Same miss as zone32d-c-rebchain-def. Not for production without owner review.')
    return common(out, IDS[1], 'Zone 2-3: no box-out -> offensive rebound + kick-out (Lab rebchain)', note), rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--report')
    ap.add_argument('--out-dir', default=rc.PLAYS, help='write here instead of template/tactical/plays (determinism test)')
    a = ap.parse_args()
    reps = {}
    for build in (build_def, build_off):
        play, rep = build()
        dst = os.path.join(a.out_dir, play['id'] + '.json')
        if os.path.exists(dst) and not a.force and a.out_dir == rc.PLAYS:
            raise SystemExit(f'{dst} exists (use --force for these lab ids only)')
        json.dump(play, open(dst, 'w'), indent=1)
        reps[play['id']] = rep
        print('wrote', os.path.relpath(dst, rc.ROOT), rep['rebounder'], rep['kind'], rep['possession'], 'catch', rep['catch_t'],
              'residual cm', rep['final_residual_cm'], rep['move_limits'])
    if a.report:
        json.dump(reps, open(a.report, 'w'), indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
