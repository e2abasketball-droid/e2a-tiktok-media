#!/usr/bin/env python3
"""E2A THE EUROPEAN WAY documentary V01: the 3D fundamentals insert (8.0 s, 1080x1920, Tactical3D, no subtitles, silent).
One continuous possession (tactical/plays/ew-three-skills.json, test-play 29/29), one shot, E2A Tactical Master Camera
(scripts/tactical_framing.py fit_orbit + master_keys) solved per beat over the players that beat is about:
  READ (0-2.6 s)   O1, X2, O2 (+ X1)          ring X2 (the help), O1 drive route
  CUT  (2.6-4.9 s) O2, O4, X4 (+ ball)        O4 cut route
  EXTRA(4.9-8.0 s) O4, X3, O3 (+ rim)         ring X3 (the low man), O3 ring at the catch
Clip second c = narration (take) second - 37.6. Labels and subtitles are drawn by the documentary composition.
  python3 tactical/episodes/european-way/_gen-ew-3d.py --out public/european-way/ew3d-props.json"""
import argparse, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, pos_at  # noqa: E402

PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'ew-three-skills.json')))
GOLD, RED = '#C9A24D', '#E5483A'
DUR = 8.0
ASPECT = 1080 / 1920
SAFE = (0.07, 0.07, 0.22, 0.26)          # top band for the editorial label, bottom band for subtitles
RIM = (0.0, 1.575, 3.05)
r3 = lambda x: round(x, 3)


def pts(ids, t, extra=()):
    P = []
    for i in ids:
        x, y = pos_at(PLAY['tracks'][i], t)
        P += [(x, y, 0.0), (x, y, 1.95)]
    return P + list(extra)


def ids_at(t):
    if t < 2.5:
        return ['O1', 'X2', 'O2', 'X1'], []
    if t < 4.9:
        return ['O2', 'O4', 'X4', 'X2'], []
    return ['O4', 'X3', 'O3'], [RIM]


def cam_keys(yaw=12, pitch=50, fov=46):
    samples, t = [], 0.0
    while t <= DUR + 1e-6:
        P = []
        for la in (0.0, 0.35, 0.7):
            ids, ex = ids_at(min(DUR, t + la))
            P += pts(ids, min(PLAY['duration'], t + la), ex)
        samples.append((r3(t), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=SAFE, dmin=8.0)))
        t += 0.2
    return master_keys(samples, max_speed=1.6, max_zoom=0.12, widen_only=False)


def main():
    a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--yaw', type=float, default=12)
    o = a.parse_args()
    m = PLAY['marks']
    ov3 = [
        {'type': 'route', 'player': 'O1', 't0': m['drive'], 't1': m['gather'], 'color': GOLD, 'dashed': False, 'trail': True, 'width': 0.12, 'decay': 0.8, 'from': 0.15, 'to': 2.5},
        {'type': 'ring', 'player': 'X2', 'lite': True, 'size': 1.0, 'color': GOLD, 'from': 0.6, 'to': 2.45},
        {'type': 'route', 'player': 'O4', 't0': m['cut'], 't1': m['catch4'], 'color': GOLD, 'dashed': False, 'trail': True, 'width': 0.12, 'decay': 0.8, 'from': 3.0, 'to': 4.95},
        {'type': 'ring', 'player': 'X3', 'lite': True, 'size': 1.0, 'color': GOLD, 'from': 4.55, 'to': 6.0},
        {'type': 'ring', 'player': 'O3', 'lite': True, 'size': 1.0, 'from': 5.8, 'to': 7.2},
    ]
    shot = {'id': 'skills', 'name': 'READ / CUT / EXTRA PASS (one possession)', 'at': 0.0, 'play': 'A', 'remap': [[0, 0], [DUR, DUR]],
            'camera': cam_keys(yaw=o.yaw), 'ov3': ov3, 'screen': [], 'sfx': []}
    ep = {'id': 'ew-3d-skills', 'title': 'THE EUROPEAN WAY 3D insert', 'fps': 30, 'voice': 'european-way/silence-8s.wav', 'tail': 0.4,
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33', 'noSubtitles': True, 'noLogo': True,
          'words': [{'text': 'x', 'start': 0.0, 'end': DUR - 0.4}], 'keywords': [], 'gradeBottom': 0.15,
          'shots': [shot], 'plays': {'A': PLAY}}
    json.dump({'episode': ep}, open(o.out, 'w'))
    print('wrote', o.out, len(shot['camera']), 'camera keys')


if __name__ == '__main__':
    main()
