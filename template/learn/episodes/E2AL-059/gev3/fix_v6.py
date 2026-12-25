"""E2AL-059 V6 (gev3 remake) props fixes on top of the V5 render props.

F1 corner spot ON the three-point line: O3 (talk, talk-bad) and O2 (p3, m-trailer) stood at x = -6.60, which is exactly the
   FIBA corner line (6.60 m from the rim, 0.90 m from the sideline): feet on the line = a two. talk-bad even shoots a "three"
   from there. Same fix as E2AL-017 (corner spot 6.95 m): x is moved 0.35 m towards the sideline, blended in on the way down
   (full below y 4, none above y 7), so the run, the catch and the shot are unchanged otherwise.
F2 floor words covered by players (Learn bridge QC, as 019): HALF COURT (02-spot) stood under the ball handler, FILL FROM THE
   BASKET OUT (04-rule) under D5, LAST LINE (02-beyond) on the centre logo (moved off it, between logo and arc). Moved to the nearest spot that stays >= 0.6 m clear of
   every body for the whole caption (players also hide the floor behind them from this camera: 1.6 m counted on the camera side).
usage: python3 fix_v6.py in.props.json out.props.json
"""
import json, sys

FIX = {'talk': ['O3'], 'talk-bad': ['O3'], 'p3': ['O2'], 'm-trailer': ['O2']}
X_OLD, X_NEW = -6.60, -6.95
TEXT = {'HALF COURT': {'at': [-4.75, 14.0]}, 'FILL FROM THE BASKET OUT': {'at': [3.75, 5.0], 'size': 0.77}, 'LAST LINE': {'at': [0.5, 11.75], 'size': 0.6}}


def w(y):
    if y <= 4.0: return 1.0
    if y >= 7.0: return 0.0
    u = (7.0 - y) / 3.0
    return u * u * (3 - 2 * u)


def main(src, dst):
    P = json.load(open(src))
    plays = P['episode']['plays']
    for k, ids in FIX.items():
        for pid in ids:
            tr = plays[k]['tracks'][pid]
            assert abs(min(q[1] for q in tr) - X_OLD) < 0.02, (k, pid)
            for q in tr:
                if q[1] < -5.0:
                    q[1] = round(q[1] + (X_NEW - X_OLD) * w(q[2]), 4)
            print('F1 %s %s end %s' % (k, pid, tr[-1][1:3]))
    for s in P['episode']['shots']:
        for o in s.get('ov3', []):
            if o['type'] == 'floorText' and o['text'] in TEXT:
                o.update(TEXT[o['text']])
                print('F2 %s %s -> %s' % (s['id'], o['text'], TEXT[o['text']]))
    json.dump(P, open(dst, 'w'))


if __name__ == '__main__':
    main(*sys.argv[1:3])
