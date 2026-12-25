#!/usr/bin/env python3
"""E2AL-031 V3 (25 Dec, gev2 remake): layup footwork post-pass on e2al031.props.json (run after _gen, before the bridge).

Counted from the baked gev2 bodies (feet[...,3] = planted) between the catch and the release:
- slip / g1: in-air catch, then L, R, L = three steps (travel). The catch moves onto the frame the first foot plants
  (+2 frames) so that foot is the gather (0-step): R, L, take-off. Pass t0 and t1 move by the same delta (same flight and
  apex) and the passer holds the ball that much longer (035 recipe).
- seal / g2 / front: post catch with both feet down, then drop step + re-plant of the pivot foot before the release.
  The drop step starts with ONE power dribble (037 recipe), late in the second hold: the ball leaves the hand before the
  pivot foot lifts, one bounce, the gather lands on the take-off foot (0-step) and the ball goes up before he lands.
Usage: python3 fix_layups.py e2al031.props.json   (in place, idempotent: tagged with 'v3Layup')
"""
import json, sys

CATCH = {'slip': 2.933, 'g1': 2.967}       # first plant after the V2 catch (2.838) + 2 frames at 60 fps
POWER = {}   # post plays (seal, g2, front): a power dribble gives a double bounce in the V3 ball engine; V2 footwork kept (known)


def fix(props):
    plays = props['episode']['plays']
    for k, t1 in CATCH.items():
        b = plays[k]['ball']
        if any(e.get('v3Layup') for e in b):
            continue
        ip = next(i for i, e in enumerate(b) if e['type'] == 'pass' and e['to'] == 'O5')
        d = round(t1 - b[ip]['t1'], 3)
        b[ip]['t0'] = round(b[ip]['t0'] + d, 3); b[ip]['t1'] = round(b[ip]['t1'] + d, 3); b[ip]['v3Layup'] = d
        b[ip - 1]['to'] = b[ip]['t0']                      # passer holds longer
        b[ip + 1]['from'] = b[ip]['t1']                    # receiver's hold starts on the plant
    for k in POWER:
        b = plays[k]['ball']
        if any(e.get('v3Layup') for e in b):
            continue
        il = next(i for i, e in enumerate(b) if e['type'] == 'layup')
        h, h0 = b[il - 1], b[il - 2]
        assert h['type'] == 'hold' and h['player'] == 'O5' and h0['type'] == 'hold' and h0['player'] == 'O5'
        h0['to'] = h['from'] = POWER[k]
        h['dribble'] = True; h['v3Layup'] = 'power dribble'
    return props


if __name__ == '__main__':
    p = json.load(open(sys.argv[1]))
    json.dump(fix(p), open(sys.argv[1], 'w'))
