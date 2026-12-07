#!/usr/bin/env python3
"""E2A THE EUROPEAN WAY V02: cinematic 3D insert (8.0 s, 1080x1920, Tactical3D, silent, no subtitles).
Same validated possession as V01 (tactical/plays/ew-three-skills.json, test-play 29/29), now cut into THREE camera shots,
each with graphics tied to the action it explains (V01 = one master shot):
  1 READ     clip 0.0-2.5  high wide, slow push + yaw drift   ring X2 (the help) + O1 drive route + travelling kick lane
  2 MOVE     clip 2.5-5.0  low tracking shot along the cut    raised arrow3d on O4's real route (progressive draw)
  3 DECISION clip 5.0-8.0  low defensive close-up             ring X3 (the low man) + travelling pass lane O4->O3 + open spot
Shot 3 is remapped so the extra pass leaves on the narrated words "the extra pass" (clip 6.84 = take 44.44).
Clip second c = take second - 37.6.
  python3 tactical/episodes/european-way/_gen-ew-3d-v02.py --out public/european-way-v2/ew3d-v02-props.json"""
import argparse, json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, pos_at  # noqa: E402

PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'ew-three-skills.json')))
GOLD, WHITE = '#C9A24D', '#FFFFFF'
ASPECT = 1080 / 1920
SAFE = (0.08, 0.08, 0.24, 0.27)
RIM = (0.0, 1.575, 3.05)
r3 = lambda x: round(x, 3)
lerp = lambda a, b, u: a + (b - a) * u


def pts(ids, t, extra=()):
    P = []
    for i in ids:
        x, y = pos_at(PLAY['tracks'][i], t)
        P += [(x, y, 0.0), (x, y, 1.95)]
    return P + list(extra)


def remap(rm, lt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1] if lt > rm[-1][0] else rm[0][1]


def shot_cam(dur, rm, ids, yaw0, yaw1, pitch, fov, extra=(), dmin=6.0, widen=False, push=1.0):
    samples, t = [], 0.0
    while t <= dur + 1e-6:
        P = []
        for la in (0.0, 0.3):
            pt = remap(rm, min(dur, t + la))
            P += pts(ids, min(PLAY['duration'], pt), extra)
        yaw = lerp(yaw0, yaw1, t / dur)
        o = fit_orbit(P, yaw, pitch, fov, ASPECT, safe=SAFE, dmin=dmin)
        o['dist'] = o['dist'] * lerp(1.0, push, t / dur)   # slow push-in over the shot
        samples.append((r3(t), o))
        t += 0.2
    return master_keys(samples, max_speed=2.2, max_zoom=0.18, widen_only=widen)


def main():
    a = argparse.ArgumentParser(); a.add_argument('--out', required=True)
    a.add_argument('--y1', type=float, nargs=2, default=[78, 64]); a.add_argument('--y2', type=float, nargs=2, default=[-20, -5])
    a.add_argument('--y3', type=float, nargs=2, default=[-70, -58]); a.add_argument('--p', type=float, nargs=3, default=[54, 62, 72])
    o = a.parse_args()
    m = PLAY['marks']
    # shot-local remaps [local, play]
    rm1 = [[0, 0.0], [2.5, 2.5]]
    rm2 = [[0, 2.5], [2.5, 4.75]]
    rm3 = [[0, 4.75], [1.84, 5.7], [3.0, 6.9]]
    s1 = {'id': 'read', 'name': 'READ: see the help coming', 'at': 0.0, 'play': 'A', 'remap': [[a_, b_] for a_, b_ in rm1],
          'camera': shot_cam(2.5, rm1, ['O1', 'X2', 'O2', 'X1'], o.y1[0], o.y1[1], o.p[0], 44, push=0.9),
          'ov3': [
              {'type': 'route', 'player': 'O1', 't0': m['drive'], 't1': m['gather'], 'color': WHITE, 'dashed': False, 'trail': True, 'width': 0.1, 'decay': 0.8, 'from': 0.15, 'to': 2.5},
              {'type': 'ring', 'player': 'X2', 'size': 1.15, 'color': GOLD, 'from': 0.45, 'to': 2.5},
              {'type': 'passLane', 'src': 'O1', 'dst': 'O2', 'travel': 0.6, 'dstAt': m['catch2'], 'color': GOLD, 'w': 1.4, 'from': 1.6, 'to': 2.5},
          ], 'screen': [], 'sfx': []}
    s2 = {'id': 'move', 'name': 'MOVE: cut into space', 'at': 2.5, 'play': 'A', 'remap': rm2,
          'camera': shot_cam(2.5, rm2, ['O4', 'X4'], o.y2[0], o.y2[1], o.p[1], 40, dmin=7.5, push=0.94),
          'ov3': [
              {'type': 'arrow3d', 'player': 'O4', 't0': m['cut'], 't1': m['catch4'], 'color': GOLD, 'width': 0.42, 'from': 0.5, 'to': 2.5},
              {'type': 'passLane', 'src': 'O2', 'dst': 'O4', 'travel': 0.8, 'dstAt': m['catch4'], 'color': WHITE, 'w': 1.2, 'from': 1.2, 'to': 2.5},
          ], 'screen': [], 'sfx': []}
    s3 = {'id': 'decision', 'name': 'DECISION: the extra pass', 'at': 5.0, 'play': 'A', 'remap': rm3,
          'camera': shot_cam(3.0, rm3, ['O4', 'X3', 'O3'], o.y3[0], o.y3[1], o.p[2], 38, extra=[RIM], dmin=4.5, push=0.95),
          'ov3': [
              {'type': 'ring', 'player': 'X3', 'size': 1.1, 'color': WHITE, 'from': 0.1, 'to': 1.9},
              {'type': 'openSpace', 'at': pos_at(PLAY['tracks']['O3'], 6.4), 'r': 1.25, 'color': GOLD, 'from': 0.9, 'to': 3.0},
              {'type': 'passLane', 'src': 'O4', 'dst': 'O3', 'travel': 0.7, 'dstAt': m['catch3'], 'color': GOLD, 'w': 1.5, 'from': 1.7, 'to': 3.0},
          ], 'screen': [], 'sfx': []}
    ep = {'id': 'ew-3d-skills-v02', 'title': 'THE EUROPEAN WAY V02 3D insert', 'fps': 30, 'voice': 'european-way/silence-8s.wav', 'tail': 0.4,
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33', 'noSubtitles': True, 'noLogo': True,
          'words': [{'text': 'x', 'start': 0.0, 'end': 7.6}], 'keywords': [], 'gradeBottom': 0.15,
          'shots': [s1, s2, s3], 'plays': {'A': PLAY}}
    os.makedirs(os.path.dirname(o.out), exist_ok=True)
    json.dump({'episode': ep}, open(o.out, 'w'))
    print('wrote', o.out)


if __name__ == '__main__':
    main()
