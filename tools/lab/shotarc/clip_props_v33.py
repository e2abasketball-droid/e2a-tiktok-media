#!/usr/bin/env python3
"""Lab rebclip (S2 wave 7): Tactical3D props for ONE short real-speed V3.3 clip of a chained-rebound play
(shot release -> rim -> catch -> landing -> first action after), cinema env, v33 athletes, silent.

  python3 -I tools/lab/shotarc/clip_props_v33.py --play zone32d-c-rebchain-def --out /tmp/p.json [--pre 0.1] [--post 1.3]
      [--yaw -35] [--dist 7.4] [--pitch 80] [--max 4.5] [--title "BOX OUT|DEFENSIVE REBOUND"] [--no-ov]
  cd template && flock /tmp/lab/render.lock npx remotion render <bundle> Tactical3D out.mp4 --props=/tmp/p.json \
      --gl=swangle --concurrency=3 --timeout=240000 --browser-executable=<headless shell>

Window: [shot.t0 - pre, min(next action after the catch, reb.t1 + post)], capped at --max seconds. For a kick-out
(pass after the reb) the window ends 0.2 s after the pass is caught. Camera: a wide 3/4 key on the release (shooter, rim,
rebounder in frame) held through the rim contact, dollies in to a low 3/4 / side view of the rebounder 0.3 s before the catch (jump + both hands),
then holds (def) or widens to the kick-out receiver (off). Overlays (max 2): gold floor ring on the rebounder from the
rim contact and the existing `rebArc` dots of the reb flight. Overlays use shot-local times (remap is 1:1 real speed).
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')


def window(play, pre=0.1, post=1.3, cap=4.5):
    """(start, end, reb, after) in play seconds. after = the first ball event after the reb hold (kick-out) or None."""
    ev = play['ball']
    shot = next(e for e in ev if e['type'] in ('shot', 'layup'))
    i = next(k for k, e in enumerate(ev) if e['type'] == 'reb')
    reb = ev[i]
    after = next((e for e in ev[i + 1:] if e['type'] == 'pass'), None)
    start = max(0.0, shot['t0'] - pre)
    end = (after['t1'] + 0.2) if after else reb['t1'] + post
    end = min(end, play['duration'], start + cap)
    return round(start, 4), round(end, 4), reb, after


def build(play, pre=0.1, post=1.3, cap=4.5, yaw=-35.0, dist=7.4, pitch=80.0, fov=40.0, title='', ov=True):
    start, end, reb, after = window(play, pre, post, cap)
    D = round(end - start, 4)
    L = lambda t: round(t - start, 4)  # play time -> shot-local time (1:1)
    rb = reb['player']
    tight = {'type': 'orbit', 'target': {'follow': rb, 'z': 1.95, 'window': 0.5}, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
    wide = {'type': 'orbit', 'target': [0.6, 3.4, 2.1], 'dist': 15.0, 'pitch': 74, 'yaw': yaw + 5, 'fov': 44}
    cam = [{'at': 0, 'rig': wide},
           {'at': L(reb['t0'] + 0.05), 'rig': wide, 'ease': 'inOut'},
           {'at': L(reb['t1'] - 0.3), 'rig': tight, 'ease': 'inOut'}]
    if after:
        widen = {'type': 'orbit', 'target': {'follow': [rb, after['to']], 'z': 1.3, 'window': 0.6}, 'dist': 12.5, 'pitch': 74, 'yaw': yaw, 'fov': 42}
        cam += [{'at': L(after['t0'] - 0.15), 'rig': tight, 'ease': 'inOut'}, {'at': min(D, L(after['t1'])), 'rig': widen, 'ease': 'inOut'}]
    shot = {'id': 'clip', 'name': 'rebclip', 'at': 0.0, 'play': 'P', 'remap': [[0, start], [D, end]], 'camera': cam, 'ov3': []}
    if ov:
        shot['ov3'] = [{'type': 'ring', 'player': rb, 'color': '#C9A24D', 'size': 0.9, 'pulse': False, 'from': L(reb['t0']), 'to': D},
                       {'type': 'rebArc', 't0': reb['t0'], 't1': reb['t1'], 'ahead': 0.0, 'color': '#FFE3A3', 'size': 0.03,
                        'from': L(reb['t0']), 'to': min(D, L(reb['t1'] + 0.6))}]
    if title:
        shot['screen'] = [{'type': 'title', 'lines': title.split('|'), 'gold': [0], 'reveal': 'none', 'from': -0.5, 'to': D,
                           'y': 230, 'size': 72, 'noOut': True}]
    ep = {'id': 'rebclip-' + play['id'], 'title': play['id'], 'fps': 30, 'voice': 'bhbs/silence.wav', 'tail': round(D - 0.5, 4),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': '.', 'start': 0.0, 'end': 0.5}], 'subtitleGroups': [], 'keywords': [],
          'subtitleHide': [[0, D]], 'shots': [shot], 'plays': {'P': play}}
    meta = {'start': start, 'end': end, 'dur': D, 'frames': int(round(D * 30)), 'reb_t0': reb['t0'], 'catch': reb['t1'],
            'catch_frame': int(round(L(reb['t1']) * 30)), 'rebounder': rb, 'after': after and [after['from'], after['to'], after['t0'], after['t1']]}
    return {'episode': ep}, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--pre', type=float, default=0.1)
    ap.add_argument('--post', type=float, default=1.3)
    ap.add_argument('--max', type=float, default=4.5)
    ap.add_argument('--yaw', type=float, default=-35)
    ap.add_argument('--dist', type=float, default=7.4)
    ap.add_argument('--pitch', type=float, default=80)
    ap.add_argument('--title', default='')
    ap.add_argument('--no-ov', action='store_true')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    path = a.play if a.play.endswith('.json') else os.path.join(PLAYS, a.play + '.json')
    play = json.load(open(path))
    props, meta = build(play, a.pre, a.post, a.max, a.yaw, a.dist, a.pitch, title=a.title, ov=not a.no_ov)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
