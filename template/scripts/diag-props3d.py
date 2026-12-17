#!/usr/bin/env python3
"""E2A diagnostic preview props (2026-12-06, Box Elevator V2): a play window seen from several cameras, no graphics, no
subtitles, no voice, for animation checks (owner rule: diagnose with light previews, not full renders).
  python3 scripts/diag-props3d.py --play tactical/plays/x.json --t0 5.6 --t1 7.0 --slow 2 --target 0.5,5.1 \
      --cams main:40:14:9,side:78:90:7,top:6:0:8 --out /tmp/diag.json [--fps 30] [--rings O5,X3]
  cam = name:pitch(deg from vertical):yaw(deg):dist(m); target = engine x,y of the subject (follow with --follow ID)."""
import argparse, json, os
ap = argparse.ArgumentParser()
ap.add_argument('--play', required=True); ap.add_argument('--t0', type=float, required=True); ap.add_argument('--t1', type=float, required=True)
ap.add_argument('--slow', type=float, default=1.0); ap.add_argument('--target', default='0,4'); ap.add_argument('--follow')
ap.add_argument('--cams', default='main:40:0:11'); ap.add_argument('--out', required=True); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--rings', default=''); ap.add_argument('--env', default='cinema')
a = ap.parse_args()
play = json.load(open(a.play))
tx, ty = [float(v) for v in a.target.split(',')]
def pos(t):
    w = play['tracks'][a.follow]
    for p, q in zip(w, w[1:]):
        if p[0] <= t <= q[0]:
            u = (t - p[0]) / (q[0] - p[0]) if q[0] > p[0] else 0
            return [p[1] + u * (q[1] - p[1]), p[2] + u * (q[2] - p[2])]
    return w[-1][1:3]
d = (a.t1 - a.t0) * a.slow
shots, at = [], 0.0
for c in a.cams.split(','):
    name, pitch, yaw, dist = c.split(':')
    cam = []
    for k in range(0, 11):
        tl = d * k / 10
        tg = pos(a.t0 + (a.t1 - a.t0) * k / 10) if a.follow else [tx, ty]
        cam.append({'at': round(tl, 3), 'rig': {'type': 'orbit', 'target': [round(tg[0], 3), round(tg[1], 3), 0.8], 'dist': float(dist), 'pitch': float(pitch), 'yaw': float(yaw), 'fov': 50}})
    ov3 = [{'type': 'ring', 'player': p, 'color': '#C9A24D' if p.startswith('O') else '#E5484D', 'r': 0.6, 'from': 0, 'to': round(d, 3)} for p in a.rings.split(',') if p]
    shots.append({'id': name, 'name': f'DIAG {name}', 'at': round(at, 3), 'play': 'P', 'remap': [[0, a.t0], [round(d, 3), a.t1]], 'camera': cam, 'ov3': ov3,
                  'screen': [{'type': 'micro', 'text': f'{name.upper()}  {a.t0:.2f}-{a.t1:.2f} s  x{1 / a.slow:.2f}', 'y': 120, 'from': 0, 'to': round(d, 3)}], 'sfx': []})
    at += d
ep = {'id': 'diag', 'title': 'DIAG', 'fps': a.fps, 'voice': 'box-elevator/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': a.env,
      'athleteRenderer': 'v33', 'words': [{'text': '.', 'start': 0.0, 'end': round(at, 3)}], 'noSubtitles': True, 'shots': shots, 'plays': {'P': play}}
json.dump({'episode': ep}, open(a.out, 'w'))
print(json.dumps({'duration': round(at, 3), 'frames': int(round(at * a.fps))}))
