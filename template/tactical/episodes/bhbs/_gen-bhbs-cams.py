#!/usr/bin/env python3
"""BOX HANDOFF INTO BACK SCREEN - three full-play camera renders from ONE simulation (owner brief 12 Dec 13:52Z).

Play: tactical/specs/_gen-bhbs.py -> plays/bhbs.json (validated: test-play, bsts_validate, e2a_ball_control, qc-realism-v33).
The three props differ ONLY in the camera: same play file, same remap (1.0x, play 0 -> END), no graphics, no subtitles.
  tactical   near-overhead (pitch 14), fixed, all ten players inside the frame for the whole play
  player     player-level cinematic (pitch ~74), slow keyed dolly that follows the phases (screens -> handoff -> back screen -> dunk)
  broadcast  elevated sideline (yaw 90, pitch 58) like a TV game camera, fixed, all ten players
Composition Tactical3DLandscape (1920x1080, 30 fps). No voice: a silent placeholder file, audio added after render.
  python3 tactical/episodes/bhbs/_gen-bhbs-cams.py --cam tactical --out /tmp/bhbs/props-tactical.json   (run from template/)"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..'))
TI = os.path.join(D, '..', 'ti')
sys.path.insert(0, TI)
import ti_lib  # noqa: E402
from ti_lib import ALL, RIM3, Edit, cam, key, r3, pos, episode  # noqa: E402

ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['bh'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'bhbs.json')))
MK = ti_lib.M['bh'] = ti_lib.PL['bh']['marks']
LAND = 16 / 9
T0 = 0.0
END = r3(MK['make'] + 1.6)          # box start -> landing after the dunk
DUR = r3(END - T0)
TS = [round(T0 + 0.25 * i, 2) for i in range(int((END - T0) / 0.25) + 1)]
SAFE_L = (0.05, 0.05, 0.06, 0.06)


def tactical():
    return [key(0, cam([('bh', TS)], ALL, 0, 14, 40, SAFE_L, RIM3, LAND))]


def broadcast(yaw=60):
    return [key(0, cam([('bh', TS)], ALL, yaw, 62, 26, SAFE_L, RIM3, LAND, dmax=60))]


def player():
    """low cinematic dolly: each key frames the players that matter in that phase, blended with the engine's inOut ease"""
    ph = [  # (shot time, play times, ids, yaw)
        (0.0, [0.0, 0.5, 1.0], ['O1', 'O2', 'O3', 'O4', 'O5', 'X2', 'X3', 'X4', 'X5'], -24),
        (2.0, [1.8, 2.3, 2.8], ['O1', 'O2', 'O4', 'O5', 'O3', 'X4', 'X3'], -30),
        (3.6, [3.4, 3.9, 4.3], ['O1', 'O4', 'X1', 'X4', 'O5'], -36),
        (5.4, [5.3, 5.8, 6.3], ['O2', 'O5', 'X5', 'X2', 'O1'], -40),
        (6.9, [6.8, 7.3, 7.6], ['O1', 'O5', 'X5', 'O2'], -34),
        (8.0, [7.8, 8.2, 8.6], ['O5', 'X5'], -28),
        (DUR, [8.6, 9.2, 9.8], ['O5', 'X5', 'O2'], -24),
    ]
    out = []
    for at, pts, ids, yaw in ph:
        c = cam([('bh', pts)], ids, yaw, 74, 38, (0.08, 0.08, 0.10, 0.08), [RIM3[0]], LAND, dmax=30)
        out.append(key(at, c))
    return out


def build(which, yaw=60):
    camk = {'tactical': tactical, 'player': player, 'broadcast': lambda: broadcast(yaw)}[which]()
    E = Edit()
    E.add('full', f'FULL PLAY - {which.upper()} CAMERA', 0.0, 'bh', [[0, T0], [DUR, END]], camk, lo=1.0, hi=1.0)
    W = [{'text': '.', 'start': 0.0, 'end': r3(DUR - 0.2)}]
    props = episode(f'e2a-bhbs-cam-{which}', f'BOX HANDOFF INTO BACK SCREEN - {which}', 'bhbs/silence.wav', W, [1], E.shots, DUR,
                    [[0, DUR]], [], plays=['bh'])
    ep = props['episode']
    ep['noSubtitles'] = True
    ep['subtitleStyle'] = 'white'
    return props


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--cam', required=True, choices=['tactical', 'player', 'broadcast'])
    ap.add_argument('--yaw', type=float, default=60)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    p = build(a.cam, a.yaw)
    json.dump(p, open(a.out, 'w'))
    print(json.dumps({'cam': a.cam, 'duration': DUR, 'frames': int(round(DUR * 30)), 'keys': p['episode']['shots'][0]['camera']}))
