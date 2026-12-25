"""E2AL-060 gev2 remake: fixes applied on top of the V6 render props (e2al060.props.V6.json).

F1  Corner spot on the three-point line. Every corner player stood at |x| = 6.55-6.7 m, y = 1.35 (FIBA corner line = 6.60 m),
    so the feet were on the line and the corner threes of `abandon` (O2) and `g1` (O2) read as twos. All corner track points move
    0.35 m towards the sideline (|x| 6.95-7.05, 0.45 m inside the 7.50 sideline), blended to 0 between y 3.0 and 3.4 so cuts
    out of / into the corner stay smooth. Only offensive players at the corner are moved; defenders and passes follow the player.
Usage: python3 fix.py <V6 props> <out props>
"""
import json, sys

SHIFT, Y_FULL, Y_ZERO, X_MIN = 0.35, 3.0, 3.4, 6.4


def corner_shift(x, y):
    if abs(x) < X_MIN or y >= Y_ZERO:
        return x
    k = 1.0 if y <= Y_FULL else (Y_ZERO - y) / (Y_ZERO - Y_FULL)
    return round(x + (SHIFT * k if x > 0 else -SHIFT * k), 4)


def main(src, dst):
    p = json.load(open(src))
    moved = {}
    for k, pl in p['episode']['plays'].items():
        for pid, tr in pl['tracks'].items():
            if not pid.startswith('O'):
                continue
            for q in tr:
                nx = corner_shift(q[1], q[2])
                if nx != q[1]:
                    moved[(k, pid)] = moved.get((k, pid), 0) + 1
                    q[1] = nx
    json.dump(p, open(dst, 'w'))
    print('F1 corner points moved:', sum(moved.values()), 'in', len(moved), 'tracks')


if __name__ == '__main__':
    main(*sys.argv[1:3])
