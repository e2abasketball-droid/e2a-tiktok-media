#!/usr/bin/env python3
"""Is the court the size of a court? Measured on PICTURES of the engine, not read from its code.

    python3 tools/gev2/qc/scale.py --serve <bundle> [--play gev2-z212-cut] [--style tacticalV21] [--json out.json] [--keep dir]

Five still pictures (three straight down, two level with the basket) whose cameras are known in metres: scale = 960 px / (distance x tan(fov / 2)). Across every line of the court the
brightness is sampled in many places and both edges are taken at half height; board and ring are measured the same way. What is compared: the FIBA Official Basketball Rules 2024,
Art. 2 and the equipment appendix, in metres. PASS = no edge is more than 1.5 cm away from the rule (a pixel is 0.5 cm in these pictures). Heights of the players: mesh of the body
in its rest pose times the scale of the play file, shoes included. Run it after any change of Court.tsx, ball/basket.ts, a style with another court, or the players' files."""
import argparse
import glob
import json
import os
import pathlib
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / 'tools' / 'gev2'), str(R / 'tools')]
from gev2.pieces.tactical import axes  # noqa: E402

FOV, DIST, TOL = 24, 24.0, 0.015
BASE = 1.575                                         # the ring over the floor, from the inner edge of the end line
CAMS = {'right': dict(target=[5.0, 4.0, 0], dist=DIST, pitch=0, yaw=0, fov=FOV), 'key': dict(target=[0, 5.0, 0], dist=DIST, pitch=0, yaw=0, fov=FOV),
        'centre': dict(target=[0, 14.0, 0], dist=DIST, pitch=0, yaw=0, fov=FOV), 'board': dict(target=[0, 1.2, 3.4], dist=12.0, pitch=90, yaw=0, fov=16),
        'ring': dict(target=[0, BASE, 3.05], dist=8.0, pitch=90, yaw=0, fov=9)}


def pixel(cam, p):
    """play space (m) -> picture (px of 1080 x 1920) and the metres per pixel there"""
    f, u, r = axes(cam['yaw'], cam['pitch'])
    T = np.tan(np.radians(cam['fov']) / 2)
    q = np.asarray(p, float) - (np.asarray(cam['target'], float) - f * cam['dist'])
    k = 960 / ((q @ f) * T)
    return np.array([540 + (q @ r) * k, 960 - (q @ u) * k]), 1 / k


def profile(img, cam, at, normal, reach=0.16, step=0.002):
    """brightness across a line: at = point of its middle, normal = direction (play space)"""
    d = np.arange(-reach, reach + step / 2, step)
    xy = np.array([pixel(cam, np.asarray(at, float) + s * np.asarray(normal, float))[0] for s in d])
    if (xy < 2).any() or (xy[:, 0] > 1077).any() or (xy[:, 1] > 1917).any():
        return None, None
    x0, y0 = np.floor(xy[:, 0]).astype(int), np.floor(xy[:, 1]).astype(int)
    a, b = xy[:, 0] - x0, xy[:, 1] - y0
    return d, img[y0, x0] * (1 - a) * (1 - b) + img[y0, x0 + 1] * a * (1 - b) + img[y0 + 1, x0] * (1 - a) * b + img[y0 + 1, x0 + 1] * a * b


def edges(d, v):
    """both edges (m along the normal) of the bright band nearest to the middle, at half height on either side; None = no clear line here (a man or a letter on it)"""
    c = np.abs(d) < 0.035
    top = v[c].max()
    mid = int(np.where(c)[0][v[c].argmax()])
    out = []
    for way in (-1, 1):
        side = v[:mid + 1][::-1] if way < 0 else v[mid:]
        far = side[int(0.055 / (d[1] - d[0])):int(0.11 / (d[1] - d[0]))]
        if len(far) < 5 or far.std() > 0.05 or top - far.mean() < 0.08:
            return None
        half = (top + far.mean()) / 2
        i = int(np.argmax(side < half))
        if i == 0:
            return None
        t = i - (half - side[i]) / max(side[i - 1] - side[i], 1e-9)
        out.append(d[mid] + way * t * (d[1] - d[0]))
    return out


def line(img, cam, points):
    """median of both edges over many places of a line; points = [(place, normal)]"""
    E = [e for p, n in points for d, v in [profile(img, cam, p, n)] if d is not None for e in [edges(d, v)] if e]
    return (np.median(np.array(E), 0), len(E)) if len(E) >= 5 else (None, len(E))


def straight(axis, c, lo, hi, n=60):
    return [((np.array([c, t, 0]) if axis == 'x' else np.array([t, c, 0])), (np.array([1, 0, 0]) if axis == 'x' else np.array([0, 1, 0]))) for t in np.linspace(lo, hi, n)]


def arc(cy, r, a0, a1, n=90):
    return [(np.array([r * np.sin(a), cy + r * np.cos(a), 0]), np.array([np.sin(a), np.cos(a), 0])) for a in np.radians(np.linspace(a0, a1, n))]


#: name, picture, points of the middle of the line as the rule wants it, which edge the rule measures (0 inner, 1 outer), value of the middle, value of the rule, text
LINES = [
    ('end line, inner edge', 'right', straight('y', -0.025, 3.2, 7.2), 1, -0.025, 0.0, 'y = 0 is its inner edge'),
    ('side line, inner edge', 'right', straight('x', 7.525, 0.6, 7.6), 0, 7.525, 7.5, 'half of 15.00'),
    ('centre line', 'centre', straight('y', 14.0, 2.0, 2.7), None, 14.0, 14.0, 'half of 28.00'),
    ('centre circle, outer edge', 'centre', arc(14.0, 1.775, 0, 360), 1, 1.775, 1.80, 'radius'),
    ('restricted area, outer edge', 'key', straight('x', 2.425, 0.4, 5.4), 1, 2.425, 2.45, 'half of 4.90'),
    ('free-throw line, far edge', 'key', straight('y', 5.775, -2.2, 2.2), 1, 5.775, 5.80, 'from the end line'),
    ('free-throw circle, outer edge', 'key', arc(5.8, 1.775, -80, 80), 1, 1.775, 1.80, 'radius'),
    ('no-charge arc, inner edge', 'key', arc(BASE, 1.275, -85, 85), 0, 1.275, 1.25, 'radius from under the ring'),
    ('three points in the corner, outer edge', 'right', straight('x', 6.575, 0.3, 2.6), 1, 6.575, 6.60, '0.90 from the side line'),
    ('three points arc, outer edge', 'key', arc(BASE, 6.725, -22, 22), 1, 6.725, 6.75, 'radius from under the ring'),
    ('throw-in mark, far edge', 'right', straight('y', 8.325, 7.6, 7.68, 12), None, 8.325, 8.325, 'from the end line'),
]


def board(img, rgb, cam, level):
    """board and ring from the front: distances in the plane of the board (y = 1.20) and in the plane of the ring's centre"""
    out = []
    o, m = pixel(cam, [0, 1.2, 3.4])
    row = lambda z: int(round(pixel(cam, [0, 1.2, z])[0][1]))
    col = lambda x: int(round(pixel(cam, [x, 1.2, 3.4])[0][0]))
    white = lambda v: v > 0.5 * (np.percentile(v, 99) + np.percentile(v, 20))
    # outer edges of the white border: the first bright pixels from outside, median over many rows / columns
    rows = [np.where(white(img[row(z)]))[0] for z in np.linspace(3.55, 3.9, 25)]
    L, Rr = np.median([r[0] for r in rows if len(r)]), np.median([r[-1] for r in rows if len(r)])
    out.append(('board, width', (Rr - L + 1) * m, 1.80, 'outer edges of the white border'))
    top = lambda x, z0, z1: next((row(z0) + i for i, v in enumerate(white(img[row(z0):row(z1), col(x)])) if v), None)
    T = np.median([t for x in np.r_[np.linspace(-0.8, -0.45, 14), np.linspace(0.45, 0.8, 14)] for t in [top(x, 4.2, 3.0)] if t is not None])
    out.append(('board, upper edge over the floor', 3.4 - (T - 0.5 - o[1]) * m, 3.95, '2.90 plus 1.05; the pad covers the lowest 2 cm of the glass'))
    sq = [np.where(white(img[row(z), col(-0.36):col(0.36)] if col(-0.36) < col(0.36) else img[row(z), col(0.36):col(-0.36)]))[0] for z in np.linspace(3.2, 3.4, 15)]
    out.append(('small square, width', np.median([r[-1] - r[0] + 1 for r in sq if len(r)]) * m, 0.59, 'outer edges'))
    t = np.median([v for x in np.r_[np.linspace(-0.2, -0.14, 5), np.linspace(0.14, 0.2, 5)] for v in [top(x, 3.7, 3.2)] if v is not None])
    out.append(('small square, upper edge over the floor', 3.4 - (t - 0.5 - o[1]) * m, 3.50, 'base level with the ring, 3.05 plus 0.45'))
    orange = lambda v: (v[..., 0] > 0.35) & (v[..., 0] > 1.7 * v[..., 1]) & (v[..., 0] > 2.0 * v[..., 2])
    q, mr = pixel(cam, [0, BASE, 3.05])
    band = orange(rgb)[int(q[1]) - 14:int(q[1]) + 24]
    out.append(('ring, outer diameter', max((np.ptp(np.where(r)[0]) + 1 for r in band if r.any()), default=0) * mr, 0.486, '0.45 inside plus two tubes of 18 mm'))
    q, mr = pixel(CAMS['ring'], [0, BASE, 3.05])
    on = orange(level)[int(q[1]) - 80:int(q[1]) + 80]
    ys = [np.where(on[:, int(round(q[0] + x / mr))])[0] for x in np.r_[np.linspace(-0.2, -0.12, 9), np.linspace(0.12, 0.2, 9)]]
    out.append(('ring, top edge over the floor', 3.05 - (np.median([y[0] for y in ys if len(y)]) - 0.5 - 80) * mr, 3.05, 'height, from a camera level with it'))
    return out


def heights(anim):
    """height of every player with shoes: top of the body mesh of his profile times the scale of the play"""
    from anim import Anim
    A, top = Anim.load(anim), {}
    for p in glob.glob(str(R / 'template/public/gev2/athletes/a4_*.glb')):
        n = os.path.basename(p)[3:-4]
        if '_' in n:
            continue
        b = open(p, 'rb').read()
        j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
        top[n] = max(j['accessors'][q['attributes']['POSITION']]['max'][1] for m in j['meshes'] if m['name'] == 'E2A_Body' for q in m['primitives'])
    who = dict(zip('12345', ('base', 'escolta', 'alero', 'ala-pivot', 'pivot')))
    return {k: round(top[who[k[1]]] * p.sc, 2) for k, p in A.players.items()}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--serve', required=True)
    a.add_argument('--play', default='gev2-z212-cut')
    a.add_argument('--at', type=float, default=1.0, help='second of the play')
    a.add_argument('--style', default='tacticalV21')
    a.add_argument('--anim', help='baked play (heights of the players)')
    a.add_argument('--json')
    a.add_argument('--keep')
    o = a.parse_args()
    d = pathlib.Path(o.keep or tempfile.mkdtemp(prefix='gev2-scale-'))
    d.mkdir(parents=True, exist_ok=True)
    play = json.loads((R / 'template/tactical/plays' / f'{o.play}.json').read_text())
    shots = [{'anim': f'gev2/anim/{o.play}.anim.json', 'play': play, 'style': o.style, 'duration': 0.2, 'time': [[0, o.at], [0.2, o.at]], 'camera': [{'at': 0, 'rig': {'type': 'orbit', **c}}], 'overrides': {'dof': {'aperture': 0}}, 'judge': False}
             for c in CAMS.values()]
    (d / 'edit.json').write_text(json.dumps({'format': 'reel', 'fps': 30, 'id': 'scale', 'tier': 'PRODUCTION', 'shots': shots, 'cuts': [], 'layers': []}))
    r = subprocess.run([sys.executable, str(R / 'tools/gev2/edit_frames.py'), str(d / 'edit.json'), str(d / 'sheet.jpg'), '--frames', '3,9,15,21,27', '--cols', '5', '--full', '--serve', o.serve, '--keep', str(d)],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    rgb = {n: np.asarray(Image.open(d / f'f{f:05d}.jpg').convert('RGB'), np.float32) / 255 for n, f in zip(CAMS, (3, 9, 15, 21, 27))}
    grey = {n: v @ np.array([0.2126, 0.7152, 0.0722], np.float32) for n, v in rgb.items()}
    rows = []
    for name, pic, pts, edge, mid, rule, what in LINES:
        e, n = line(grey[pic], CAMS[pic], pts)
        rows.append({'what': name, 'rule': rule, 'measured': None if e is None else round(float(mid + (e.mean() if edge is None else e[edge])), 3), 'width': None if e is None else round(float(e[1] - e[0]), 3), 'places': n, 'note': what})
    rows += [{'what': n, 'rule': w, 'measured': round(float(v), 3), 'note': t} for n, v, w, t in board(grey['board'], rgb['board'], CAMS['board'], rgb['ring'])]
    bad = 0
    print(f'{"what":42s} {"rule":>7s} {"picture":>8s} {"error":>8s}  line width')
    for x in rows:
        ok = x['measured'] is not None and abs(x['measured'] - x['rule']) <= TOL
        x['ok'] = bool(ok)
        bad += not ok
        print(f"{x['what']:42s} {x['rule']:7.3f} " + ('  hidden' if x['measured'] is None else f"{x['measured']:8.3f} {100 * (x['measured'] - x['rule']):+6.1f} cm") + (f"  {100 * x['width']:.1f} cm" if x.get('width') else '') + ('' if ok else '   <-- FAIL'))
    out = {'pass': not bad, 'rows': rows, 'pictures': str(d)}
    if o.anim:
        out['heights'] = heights(o.anim)
        print('players with shoes (m):', ', '.join(f'{k} {v:.2f}' for k, v in sorted(out['heights'].items())))
    print('PASS' if not bad else f'FAIL: {bad} of {len(rows)}', '|', d)
    if o.json:
        pathlib.Path(o.json).write_text(json.dumps(out, indent=1))
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
