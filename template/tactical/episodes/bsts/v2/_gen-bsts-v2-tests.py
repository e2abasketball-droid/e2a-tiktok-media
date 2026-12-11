#!/usr/bin/env python3
"""BSTS V2 TECHNICAL PREVIEWS (owner brief V2 sec. 60): NO graphics, NO titles, NO subtitles, real play time (plus one
half-speed repeat for inspection, clearly a repeat of the same seconds). Tactical camera + lateral camera.
  TEST01 handoff close-up   TEST02 full handoff exit (approach, transfer, dribbles, acceleration, stop)
  TEST03 X1 recovery        TEST04 decisive screen (screen the screener)   TEST05 pass + finish + ball after the score
  python3 tactical/episodes/bsts/v2/_gen-bsts-v2-tests.py --test 1 --out /tmp/bsts2/t1.json   (run from template/)"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
TI = os.path.join(D, '..', '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import Edit, key, r3, episode, ALL  # noqa: E402
ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['sts'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts-v2.json')))
ti_lib.M['sts'] = ti_lib.PL['sts']['marks']
MK = ti_lib.M['sts']
from v2_lib import mcam  # noqa: E402

SAFE = (0.06, 0.08, 0.10, 0.10)
TESTS = {   # (name, t0, t1, ids, tactical (yaw, pitch-from-vertical, fov), lateral, include the rim)
    1: ('TEST01 handoff close-up', MK['hoT0'] - 0.7, MK['hoT1'] + 0.7, ['O1', 'O4', 'X1', 'X4'], (0, 40, 24), (-72, 60, 26), False),
    2: ('TEST02 full handoff exit', MK['catch1'] - 0.1, MK['o1stop'] + 0.6, ['O1', 'O4', 'X1', 'X4'], (0, 40, 32), (-72, 58, 30), False),
    3: ('TEST03 X1 recovery', MK['hoT0'] - 0.6, MK['lob'] + 0.3, ['O1', 'X1'], (0, 32, 28), (-72, 58, 30), False),
    4: ('TEST04 decisive screen', MK['bsSet'] - 0.8, MK['catch5'], ['O5', 'O2', 'X5', 'X2'], (0, 42, 32), (72, 58, 30), False),
    5: ('TEST05 pass + finish + ball after the score', MK['lob'] - 0.6, MK['end'], ['O1', 'O5', 'X5', 'X3', 'X1'], (0, 44, 36), (72, 55, 32), True),
}

def build(n, voice):
    name, a, b, ids, ctac, clat, rim = TESTS[n]
    ex = ti_lib.RIM3 if rim else []
    a, b = r3(a), r3(b); d = r3(b - a)
    tc = [a + (b - a) * i / 4 for i in range(5)]
    TAC = mcam(f'{name} tactical', [('sts', tc)], ids, extra=ex, c2=ctac, safe=SAFE)
    LAT = mcam(f'{name} lateral', [('sts', tc)], ids, extra=ex, c2=clat, safe=SAFE)
    E = Edit(); t = 0.0
    for sid, cam, sp in [('tac', TAC, 1.0), ('lat', LAT, 1.0), ('slow', LAT if n in (1, 5) else TAC, 0.5)]:
        dd = r3(d / sp)
        E.add(sid, f'{name} {sid} x{sp}', r3(t), 'sts', [[0, a], [dd, b]], [key(0, cam), key(dd, cam)], [], [], lo=0.25)
        t = r3(t + dd)
    W = [{'text': ' ', 'start': 0.0, 'end': 0.1}]
    p = episode(f'bsts-v2-test{n:02d}', name, voice, W, [1], E.shots, t, [], [], plays=['sts'])
    p['episode']['noSubtitles'] = True
    return p, t


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--test', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--voice', default='bsts/v2/silence.wav')
    x = ap.parse_args()
    p, t = build(x.test, x.voice)
    json.dump(p, open(x.out, 'w')); print(json.dumps({'test': x.test, 'duration': t, 'frames': int(round(t * 30))}))
