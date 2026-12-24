#!/usr/bin/env python3
"""Lab rebchain: Tactical3D props (V3.3 athletes, cinema env) for ONE frozen still of a chained-rebound play.

  python3 -I tools/lab/shotarc/still_props_v33.py --play zone32d-c-rebchain-def --at catch --out /tmp/p.json \
      [--dt 0] [--dist 7.5 --pitch 22 --yaw 200] [--title "BOX OUT|DEFENSIVE REBOUND"]
  cd template && flock /tmp/lab/render.lock npx remotion still <bundle> Tactical3D out.jpg --props=/tmp/p.json --frame=0 \
      --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=<headless shell>
--at catch = the reb event's t1 (+ --dt). The camera orbits the catch point; a gold ring marks the rebounder and the
existing `rebArc` overlay draws the flight of the reb event (= the chained path) up to the frozen time.
Lab rebclip (S2 wave 7) fix: overlays/title start at shot-local -0.5 s. Before, they started at 0 and the still was
rendered at --frame=0, where every Tactical3D overlay has age 0 -> fade-in alpha 0 (ring/rebArc/title invisible).
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
# overlays are age-faded (fade-in 0.25 s, ring grow 0.3 s): starting them before frame 0 makes frame 0 fully visible
PRE = -0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--at', default='catch')
    ap.add_argument('--dt', type=float, default=0.0)
    ap.add_argument('--dist', type=float, default=7.5)
    ap.add_argument('--pitch', type=float, default=22)
    ap.add_argument('--yaw', type=float, default=200)
    ap.add_argument('--fov', type=float, default=45)
    ap.add_argument('--title', default='')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    play = json.load(open(os.path.join(PLAYS, a.play + '.json')))
    reb = next(e for e in play['ball'] if e['type'] == 'reb')
    t = (reb['t1'] if a.at == 'catch' else float(a.at)) + a.dt
    tgt = [round(reb['to'][0], 3), round(reb['to'][1], 3), round(min(reb['to'][2], 2.0) * 0.6, 3)]
    rig = {'type': 'orbit', 'target': tgt, 'dist': a.dist, 'pitch': a.pitch, 'yaw': a.yaw, 'fov': a.fov}
    shot = {'id': 'still', 'name': 'rebchain still', 'at': 0.0, 'play': 'P', 'remap': [[0, t], [2.0, t]],
            'camera': [{'at': 0, 'rig': rig}],
            'ov3': [{'type': 'ring', 'player': reb['player'], 'color': '#C9A24D', 'size': 1.0, 'pulse': False, 'from': PRE, 'to': 2.0},
                    {'type': 'rebArc', 't0': reb['t0'], 't1': reb['t1'], 'ahead': 0.0, 'color': '#FFE3A3', 'size': 0.03, 'from': PRE, 'to': 2.0}]}
    if a.title:
        shot['screen'] = [{'type': 'title', 'lines': a.title.split('|'), 'gold': [0], 'reveal': 'none', 'from': PRE, 'to': 2.0, 'y': 230, 'size': 80, 'noOut': True}]
    ep = {'id': 'rebchain-still', 'title': a.play, 'fps': 30, 'voice': 'bhbs/silence.wav', 'tail': 1.0, 'autoSfx': False, 'pinV2': True, 'env': 'cinema',
          'athleteRenderer': 'v33', 'words': [{'text': '.', 'start': 0.0, 'end': 0.5}], 'subtitleGroups': [], 'keywords': [],
          'subtitleHide': [[0, 2.0]], 'shots': [shot], 'plays': {'P': play}}
    json.dump({'episode': ep}, open(a.out, 'w'))
    print(a.out, 'play time', round(t, 3), 'target', tgt)


if __name__ == '__main__':
    main()
