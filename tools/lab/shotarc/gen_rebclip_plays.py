#!/usr/bin/env python3
"""Lab rebclip (S2 wave 7): lower-jump variant of the chained DEFENSIVE rebound (new id, the wave-6 play is untouched).

  python3 -I tools/lab/shotarc/gen_rebclip_plays.py [--force] [--out-dir DIR]

Why: zone32d-c-rebchain-def catches the carom at its earliest window point (ball z 2.91 m, H 0.667). Measured on the
V3.3 skeleton (rebclip_motion.py, 120 Hz): ankle rise 0.79 m, pelvis 0.97 -> 1.82 m = a standing two-foot vertical above
the elite range for a big boxing out. Same play, same miss, same rebounder, `rebound_chain.chain(h_max=0.55)`: X5 waits
for the ball to drop and catches it lower (z 2.71 m, H 0.464) 42 ms later. h_max 0.5 also works (11 cm hand residual,
close to the 12 cm refusal), 0.45 / 0.40 are refused (hands miss the ball by 14-15 cm).

Second defect fixed here (present in zone32d-c-rebchain-def, NOT in the base zone32d-c-shot-boxout): X5's pelvis drops to
0.15 m (sits on the floor, 0.2 s, 2.80-2.95 s) during the box-out backpedal. Isolated: only the `reb` event causes it
(no reb -> pelvis >= 0.94 m; v33arms2 / shotArc / reb.path are innocent). compile33 merges the box-out move with the
chain's 0.27 m approach drift (stand gap < 0.3 s) and cuts that long move at the jump stop, and the V3.3 stepper leaves
the back foot planted 1.2 m behind the root. Fix with the EXISTING opt-in `v33still` (no engine edit): X5 stands (glides
0.27 m over planted feet) from the box-out arrival 3.15 s to 3.75 s, so the box-out move ends at 3.15 s as in the base.
`finalize(tol 0.10)` then re-solves the hands (re-blends the 8.5 cm residual into the path tail; ball max step 6.2 m/s).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'motion'))
import gen_rebchain_plays as g  # noqa: E402
import rebound_chain as rc  # noqa: E402

NEW_ID = 'zone32d-c-rebchain-def-lj'
H_MAX = 0.55
STILL = [3.15, 3.75]   # box-out arrival -> after the take-off (s): stand, no stepping


def build_def_lj():
    p = g.base(5.3)
    out, rep = rc.chain(p, h_max=H_MAX, **g.MISS)
    out['marks'].update({'rebCatch': out['ball'][-2]['t1']})
    note = ('2026-12-21 Lab rebclip: zone32d-c-rebchain-def regenerated with rebound_chain h_max 0.55 (was 0.75): '
            f"{rep['rebounder']} catches the same carom lower, at {rep['catch_t']} s (smaller, plausible two-foot jump). "
            'Not for production without owner review.')
    out = g.common(out, NEW_ID, 'Zone 2-3: box out -> defensive rebound, lower jump (Lab rebclip)', note)
    out['v33still'] = {rep['rebounder']: [list(STILL)]}
    rep['still_residual_cm'] = round(rc.finalize(out, tol=0.10) * 100, 2)
    return out, rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--out-dir', default=rc.PLAYS)
    a = ap.parse_args()
    play, rep = build_def_lj()
    dst = os.path.join(a.out_dir, play['id'] + '.json')
    if os.path.exists(dst) and not a.force and a.out_dir == rc.PLAYS:
        raise SystemExit(f'{dst} exists (use --force for this lab id only)')
    json.dump(play, open(dst, 'w'), indent=1)
    print('wrote', dst, rep['rebounder'], rep['possession'], 'catch', rep['catch_t'], 'residual cm', rep['final_residual_cm'], 'after v33still', rep['still_residual_cm'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
