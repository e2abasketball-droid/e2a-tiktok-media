#!/usr/bin/env python3
"""E2A Graphics Engine V2.1, benchmark film: the owner's five scenes as ONE edit, so that the same five pictures can be drawn with V2 and with V2.1.

    python3 tools/gev2/pieces/bench21.py --style before --out /tmp/gev2/w5/bench/before.json        # plays as they were in V2 (git tag gev2-v2.0)
    python3 tools/gev2/pieces/bench21.py --style after  --out /tmp/gev2/w5/bench/after.json         # plays of this working copy, same cameras, same seconds
    cd template && node scripts/gev2-export.mjs /tmp/gev2/w5/bench/before.json /tmp/gev2/w5/bench/before.mp4 --preset reel --serve /tmp/gev2/bundle/final --budget 55 --segment 45
    ... --serve <V2.1 bundle> for the other one.   --figures = both as simple figures in seconds, without a render (bodies of $GEV2_ANIM)

Rules of the benchmark: real speed, one continuous camera per scene, no words, no graphics, no cut inside a scene, the style of the V2 film of that play. The cameras are written down here
as control points (clip second, target x y z, distance, pitch, yaw, lens) and NOT solved again: a camera that follows better bodies would hide what has changed. They were solved with
`frameFor` on the V2 bodies, after a scan of 8 to 14 angles per scene (docs/graphics-engine-v2/CAMERA.md, "Benchmark").

| scene | play              | seconds of the play | what it judges                                                   | camera                                                    |
|-------|-------------------|---------------------|------------------------------------------------------------------|-----------------------------------------------------------|
| iso   | gev2-iso          | 1.35 - 5.35         | drive, crossover, beaten man, pull-up, net                       | court level, 44 degrees, both bodies beside each other    |
| spain | gev2-spain-dunk   | 1.75 - 4.75         | ball screen, back screen, lob, catch                             | first rows, 30 degrees: screener and defenders separated  |
| drive | gev2-rotation     | 1.30 - 4.43         | drive, help, kick-out; the open man is in the picture throughout | elevated, along the way of the pass                       |
| shot  | gev2-rotation     | 4.55 - 7.05         | catch, closeout, shot, net                                       | 35 degrees beside the line of the defender: the gap shows |
| dunk  | gev2-spain-dunk   | 4.25 - 6.75         | catch, gather, take-off, dunk, landing                           | low three-quarter view, walks 20 degrees round him: knees |
"""
import argparse
import json
import math
import pathlib
import subprocess
import sys

import numpy as np

R = pathlib.Path(__file__).resolve().parents[3]
FPS, V2 = 30, 'gev2-v2.0'
#: the room of the V2 Tactical Pro film: side walls farther out, the camera looks across the floor (tools/gev2/pieces/tactical.py ROOM)
ROOM = {'arena': {'kind': 'studio', 'bg': '#0C1426', 'bgTop': '#070C18', 'wall': '#15223F', 'accent': '#8F7534', 'side': 25}, 'court': {'wordSides': False}}
#: mark + offset = first play second (when a play moves its marks, the scene follows), length, style, who matters (from .. to play seconds of V2), lens focus, control points of the camera
SCENES = {
    'iso': {'play': 'gev2-iso', 'at': ('drive.start', -0.066), 'seconds': 4.0, 'style': 'signatureV2', 'role': 'action', 'who': [(['O2', 'X2'], 0, 9)], 'focus': ('O2', 0.05, 6),
            'cam': [[0, -2.945, 7.93, 1.134, 5.831, 84, 44, 40], [0.4, -2.776, 7.716, 1.125, 6.255, 84, 44, 40], [0.8, -2.536, 7.272, 1.111, 7.523, 84, 44, 40], [1.2, -2.404, 6.724, 1.122, 9.413, 84, 44, 40],
                    [1.6, -2.376, 6.18, 1.166, 10.582, 84, 44, 40], [2, -2.316, 5.536, 1.223, 10.134, 84, 44, 40], [2.4, -2.237, 4.791, 1.293, 8.672, 84, 44, 40], [2.8, -2.18, 4.222, 1.384, 7.61, 84, 44, 40],
                    [3.2, -2.1, 4.004, 1.454, 7.369, 84, 44, 40], [3.6, -2.039, 4.007, 1.51, 7.247, 84, 44, 40], [4, -2.057, 4.07, 1.587, 6.937, 84, 44, 40]]},
    'spain': {'play': 'gev2-spain-dunk', 'at': ('BALL_SCREEN', 0.006), 'seconds': 3.0, 'style': 'signatureV2', 'role': 'tactical', 'who': [(['O1', 'O5', 'X1'], 0, 2.7), (['O1', 'O5', 'O2', 'X5'], 2.7, 3.5), (['O5', 'X5'], 3.5, 9)], 'focus': ('target', 0.04, 9),
              'cam': [[0, -0.092, 8.5, 1.344, 7.787, 75, 30, 40], [0.429, -0.482, 8.184, 1.355, 10.316, 75, 30, 40], [0.857, -0.804, 7.61, 1.323, 12.971, 75, 30, 40], [1.286, -1.049, 6.94, 1.281, 14.101, 75, 30, 40],
                      [1.714, -1.152, 6.345, 1.246, 13.839, 75, 30, 40], [2.143, -0.908, 5.579, 1.115, 13.356, 75, 30, 40], [2.571, -0.415, 4.671, 0.895, 12.398, 75, 30, 40], [3, 0.024, 4.015, 0.714, 11.295, 75, 30, 40]]},
    'drive': {'play': 'gev2-rotation', 'at': ('DRIVE', 0.056), 'seconds': 94 / 30, 'style': 'tacticalPro', 'role': 'tactical', 'who': [(['O2', 'X2', 'X4', 'O4'], 0, 3.5), (['O2', 'X4', 'O4', 'X3'], 3.5, 9)], 'focus': None,
              'cam': [[0, -0.893, 4.356, 0.483, 16.953, 68, 73, 32], [0.394, -0.775, 4.32, 0.448, 17.08, 68, 73, 32], [0.788, -0.531, 4.244, 0.398, 17.328, 68, 73, 32], [1.181, -0.205, 4.127, 0.351, 17.552, 68, 73, 32],
                      [1.575, 0.167, 3.921, 0.286, 17.351, 68, 73, 32], [1.969, 0.657, 3.551, 0.136, 16.497, 68, 73, 32], [2.363, 1.291, 3.09, -0.098, 15.508, 68, 73, 32], [2.756, 1.887, 2.727, -0.318, 15.029, 68, 73, 32],
                      [3.15, 2.255, 2.544, -0.447, 14.987, 68, 73, 32]]},
    'shot': {'play': 'gev2-rotation', 'at': ('extra.release', 0.073), 'seconds': 2.5, 'style': 'tacticalPro', 'role': 'hero', 'who': [(['O3', 'X4'], 0, 9)], 'focus': None,
             'cam': [[0, 4.211, 3.886, 1.178, 10.72, 73, -90, 44], [0.417, 4.537, 3.898, 1.276, 10.437, 73, -90, 44], [0.833, 4.85, 3.921, 1.368, 10.221, 73, -90, 44], [1.25, 5.01, 3.947, 1.413, 10.181, 73, -90, 44],
                     [1.667, 5.04, 3.965, 1.417, 10.237, 73, -90, 44], [2.083, 5.029, 3.972, 1.411, 10.28, 73, -90, 44], [2.5, 5.026, 3.973, 1.407, 10.291, 73, -90, 44]]},
    'dunk': {'play': 'gev2-spain-dunk', 'at': ('lob.catch', -0.257), 'seconds': 2.5, 'style': 'signatureV2', 'role': 'hero', 'who': [(['O5'], 0, 9)], 'focus': ('O5', 0.05, 6),
             'cam': [[0, 0.949, 4.075, 1.627, 6.852, 84, 120, 42], [0.417, 0.632, 3.26, 1.678, 6.931, 84, 119.28, 42], [0.833, 0.411, 2.35, 1.75, 6.146, 84, 115.13, 42], [1.25, 0.212, 1.976, 1.735, 6.145, 84, 110, 42],
                     [1.667, 0.178, 1.728, 1.666, 6.024, 84, 104.87, 42], [2.083, 0.196, 1.539, 1.573, 5.59, 84, 100.72, 42], [2.5, 0.182, 1.539, 1.54, 5.366, 84, 100, 42]]},
}


def spline(knots, t):
    """natural cubic through the control points: position, speed and acceleration without a step"""
    K = np.array(knots, float)
    x, y, n = K[:, 0], K[:, 1:], len(K)
    h, A, b = np.diff(x), np.eye(n), np.zeros_like(y)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b)
    i = int(np.clip(np.searchsorted(x, t, 'right') - 1, 0, n - 2))
    u, v = x[i + 1] - t, t - x[i]
    return (m[i] * u ** 3 + m[i + 1] * v ** 3) / (6 * h[i]) + (y[i] / h[i] - m[i] * h[i] / 6) * u + (y[i + 1] / h[i] - m[i + 1] * h[i] / 6) * v


def camera(knots, seconds):
    """one key per frame, linear in between: exactly this path in every renderer"""
    out = []
    for f in range(int(round(seconds * FPS)) + 1):
        x, y, z, d, pitch, yaw, fov = (round(float(q), 4) for q in spline(knots, min(seconds, f / FPS)))
        out.append({'at': round(f / FPS, 4), 'ease': 'linear', 'rig': {'type': 'orbit', 'target': [x, y, z], 'dist': d, 'pitch': pitch, 'yaw': yaw, 'fov': fov}})
    return out


def read(name, style):
    """a file of a play: before = as it was in V2, after = as it is in this working copy"""
    p = f'template/tactical/plays/{name}.json'
    if style == 'before':
        r = subprocess.run(['git', '-C', str(R), 'show', f'{V2}:{p}'], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f'the plays of V2 are read from the git tag {V2}: {r.stderr.strip()}')
        return json.loads(r.stdout)
    return json.loads((R / p).read_text())


def build(style='before', scenes=None, looks=None):
    """the edit; `looks` = {'signatureV2': 'name of the V2.1 profile', ...} for the new film"""
    shots, table, at = [], [], 0
    for name in scenes or SCENES:
        s = SCENES[name]
        play, intel = read(s['play'], style), read(s['play'] + '.intel', style)
        mark, off = s['at']
        t0, d = round(play['marks'][mark] + off, 4), s['seconds']
        t1, look = round(min(t0 + d, play['duration'] - 0.02), 4), (looks or {}).get(s['style'], s['style'])
        shot = {'anim': f"gev2/anim/{s['play']}.anim.json", 'play': play, 'intel': intel, 'style': look, 'fps': FPS, 'shotClock': 18, 'duration': d, 'time': [[0, t0], [round(t1 - t0, 4), t1]], 'camera': camera(s['cam'], d),
                'cam': {'role': s['role'], 'beat': name, 'why': f'benchmark: {name}', 'essential': [{'ids': i, 't0': a, 't1': b} for i, a, b in s['who']], 'allow': ['flight', 'contact', 'line', 'angle', 'replay']}}
        if s['focus']:
            on, aperture, rng = s['focus']
            shot['focus'] = [{'at': 0, 'on': on, 'aperture': aperture, 'range': rng}]
        if s['style'] == 'tacticalPro':        # V2 as in its film; V2.1 keeps its own light and walls, only the side walls stay out of the way of the camera
            shot['overrides'] = ROOM if style == 'before' else {'arena': {'side': 25}, 'court': {'wordSides': False}}
        n = int(round(d * FPS))
        table.append({'scene': name, 'play': s['play'], 'style': look, 'frames': [at, at + n - 1], 'play_seconds': [t0, t1]})
        shots.append(shot)
        at += n
    return {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': f'bench21-{style}', 'shots': shots}, table


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('--style', choices=['before', 'after'], default='before')
    q.add_argument('--out', default=None)
    q.add_argument('--scenes', default=None, help='iso,spain,drive,shot,dunk')
    q.add_argument('--look', action='append', default=[], help='signatureV2=<style of V2.1>; may be repeated')
    q.add_argument('--figures', action='store_true', help='contact sheet with simple figures beside the edit')
    o = q.parse_args()
    out = pathlib.Path(o.out or f'/tmp/gev2/w5/bench/{o.style}.json')
    edit, table = build(o.style, o.scenes.split(',') if o.scenes else None, dict(x.split('=') for x in o.look))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(edit))
    out.with_suffix('.scenes.json').write_text(json.dumps(table, indent=1))
    for t in table:
        print(f"{t['scene']:6} {t['play']:16} {t['style']:12} frames {t['frames'][0]:4}-{t['frames'][1]:<4} play {t['play_seconds'][0]:.3f}-{t['play_seconds'][1]:.3f}")
    print(out, f"{table[-1]['frames'][1] + 1} frames, {(table[-1]['frames'][1] + 1) / FPS:.2f} s")
    if o.figures:
        node = ['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts']
        for a in (['check', str(out)], ['previs', str(out), str(out.with_suffix('.fig.jpg')), '40', '10']):
            print(subprocess.run(node + a, cwd=R / 'template', capture_output=True, text=True).stdout.rstrip())


if __name__ == '__main__':
    sys.exit(main())
