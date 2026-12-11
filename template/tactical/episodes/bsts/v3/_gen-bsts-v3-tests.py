#!/usr/bin/env python3
"""BSTS V3 TECHNICAL PREVIEWS (owner brief V3 sec. 76-83, 94): NO graphics, NO titles, NO subtitles, real play time + one
half-speed repeat of the same seconds. Tactical + lateral camera. Also an --adhoc mode for audit stills of ANY play.
  python3 tactical/episodes/bsts/v3/_gen-bsts-v3-tests.py --test 1 --out /tmp/bsts3/t1.json          (run from template/)
  python3 tactical/episodes/bsts/v3/_gen-bsts-v3-tests.py --play bsts-v2 --adhoc 3.5 4.5 O1,O4,X1 -72 60 22 --out x.json"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
TI = os.path.join(D, '..', '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import Edit, key, r3, episode  # noqa: E402

SAFE = (0.06, 0.08, 0.10, 0.10)


def load(play):
    ti_lib.PL.clear(); ti_lib.M.clear()
    ti_lib.PL['sts'] = json.load(open(os.path.join(T, 'tactical', 'plays', f'{play}.json')))
    ti_lib.M['sts'] = ti_lib.PL['sts'].get('marks', {})
    return ti_lib.M['sts']


def tests(MK):
    """(name, t0, t1, ids, tactical (yaw, pitch-from-vertical, fov), lateral, include the rim, slow repeat camera)"""
    return {
        1: ('TEST01 natural first pass', MK['pass1'] - 0.7, MK['catch1'] + 0.5, ['O1', 'O4', 'X1'], (0, 36, 22), (-70, 60, 22), False, 'lat'),
        2: ('TEST02 stationary ball holder O4', MK['catch1'] - 0.15, MK['hoT1'] + 0.4, ['O4'], (0, 36, 20), (-70, 62, 20), False, 'lat'),
        3: ('TEST03 complete handoff', MK['pass1'] - 0.4, MK['o4clear'] + 0.4, ['O1', 'O4', 'X1', 'X4'], (0, 40, 30), (-70, 58, 30), False, 'tac'),
        4: ('TEST04 handoff close-up', MK['hoT0'] - 0.5, MK['hoT1'] + 0.6, ['O1', 'O4'], (0, 34, 14), (-70, 64, 14), False, 'lat'),
        5: ('TEST05 dribble exit', MK['hoT0'] - 0.2, MK['pickup'] + 0.3, ['O1', 'X1'], (0, 38, 28), (-70, 58, 28), False, 'lat'),
        6: ('TEST06 X1 defensive recovery', MK['pass1'] - 0.3, MK['lob'] + 0.3, ['O1', 'O4', 'X1'], (0, 34, 30), (-70, 58, 30), False, 'tac'),
        7: ('TEST07 decisive screen', MK['bsSet'] - 0.8, MK['catch5'], ['O5', 'O2', 'X5', 'X2'], (0, 42, 30), (70, 58, 30), False, 'tac'),
        8: ('TEST08 final pass + finish', MK['jab0'] - 0.4, MK['end'], ['O1', 'O5', 'X5', 'X1'], (0, 44, 34), (70, 55, 32), True, 'lat'),
        9: ('TEST09 full play, no graphics', 0.0, MK['end'], None, (0, 44, 40), None, True, None),
    }


def build(name, a, b, ids, ctac, clat, rim, slow, voice):
    from v2_lib import mcam
    ex = ti_lib.RIM3 if rim else []
    a, b = r3(a), r3(b); d = r3(b - a)
    ids = ids or [p['id'] for p in ti_lib.PL['sts']['players']]
    tc = [a + (b - a) * i / 4 for i in range(5)]
    cams = {'tac': mcam(f'{name} tactical', [('sts', tc)], ids, extra=ex, c2=ctac, safe=SAFE)}
    if clat:
        cams['lat'] = mcam(f'{name} lateral', [('sts', tc)], ids, extra=ex, c2=clat, safe=SAFE)
    seq = [('tac', 'tac', 1.0)] + ([('lat', 'lat', 1.0)] if clat else []) + ([('slow', slow, 0.5)] if slow else [])
    E = Edit(); t = 0.0
    for sid, cn, sp in seq:
        dd = r3(d / sp)
        E.add(sid, f'{name} {sid} x{sp}', r3(t), 'sts', [[0, a], [dd, b]], [key(0, cams[cn]), key(dd, cams[cn])], [], [], lo=0.25)
        t = r3(t + dd)
    W = [{'text': ' ', 'start': 0.0, 'end': 0.1}]
    p = episode('bsts-v3-test', name, voice, W, [1], E.shots, t, [], [], plays=['sts'])
    p['episode']['noSubtitles'] = True
    return p, t


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--test', type=int); ap.add_argument('--out', required=True)
    ap.add_argument('--play', default='bsts-v3'); ap.add_argument('--voice', default='bsts/v2/silence.wav')
    ap.add_argument('--adhoc', nargs=6, metavar=('T0', 'T1', 'IDS', 'YAW', 'PITCH', 'FOV'))
    x = ap.parse_args()
    MK = load(x.play)
    if x.adhoc:
        t0, t1, ids, yaw, pit, fov = x.adhoc
        p, t = build('ADHOC', float(t0), float(t1), ids.split(','), (float(yaw), float(pit), float(fov)), None, False, None, x.voice)
    else:
        p, t = build(*tests(MK)[x.test], x.voice)
    json.dump(p, open(x.out, 'w')); print(json.dumps({'test': x.test, 'duration': t, 'frames': int(round(t * 30))}))
