"""E2AL-059 V6 (gev3 remake) props fixes on top of the V5 render props.

F1 corner spot ON the three-point line: O3 (talk, talk-bad) and O2 (p3, m-trailer) stood at x = -6.60, which is exactly the
   FIBA corner line (6.60 m from the rim, 0.90 m from the sideline): feet on the line = a two. talk-bad even shoots a "three"
   from there. Same fix as E2AL-017 (corner spot 6.95 m): x is moved 0.35 m towards the sideline, blended in on the way down
   (full below y 4, none above y 7), so the run, the catch and the shot are unchanged otherwise.
usage: python3 fix_v6.py in.props.json out.props.json
"""
import json, sys

FIX = {'talk': ['O3'], 'talk-bad': ['O3'], 'p3': ['O2'], 'm-trailer': ['O2']}
X_OLD, X_NEW = -6.60, -6.95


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
    json.dump(P, open(dst, 'w'))


if __name__ == '__main__':
    main(*sys.argv[1:3])
