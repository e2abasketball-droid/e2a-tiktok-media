"""E2A Graphics Engine V2 / athletes "A4": proof pictures in the REAL engine (three.js, court lights), as one labelled sheet.

  python3 engine_shots.py hands  out.jpg --serve /tmp/gev2/bundle/athletes [--before /tmp/gev2/bundle/old]    five hand situations from close
  python3 engine_shots.py cast | finishes | kits | defects  out.jpg --serve ...
Run from anywhere; every browser start goes through tools/gev2/lock.sh. Animations: /tmp/gev2/anim (or $GEV2_ANIM).
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2'))
from anim import Anim, Rig, qconj, qrot  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
_an = {}


def anim(play):
    if play not in _an:
        _an[play] = Anim.load(f'{ANIM}/{play}.anim.json')
    return _an[play]


def hand_frame(play, pid, side, t):
    """wrist, palm point, palm normal, finger direction, pelvis, of the animation (play metres)"""
    A = anim(play); p = A.players[pid]; r = Rig.get(p.rig); f = int(round(t * A.fps))
    H = r.fk(p.q[f:f + 1], p.hips[f:f + 1], p.sc)[0]; i = r.index[f'hand.{side}']; g = r.fingers[side]
    D = lambda v: qrot(p.q[f, i], qrot(qconj(r.R[i]), np.asarray(v, float)))
    return H[i], H[i] + D(np.array(g['palm']) - r.head[i]) * p.sc, D(g['palmN']), unit(D(np.array(g['K']) - np.array(g['W']))), H[r.index['hips']]


def cam(eye, target, dist, fov):
    """orbit camera of the engine from a direction (unit vector target -> camera)"""
    e = unit(eye)
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': [round(float(x), 4) for x in target], 'dist': dist, 'pitch': math.degrees(math.acos(e[2])), 'yaw': math.degrees(math.atan2(-e[0], e[1])), 'fov': fov}}]


def spec(play, t, camera, w=720, h=720, tier='PRODUCTION', style='signature', **kw):
    return {'anim': f'gev2/anim/{play}.anim.json', 'play': json.load(open(f'{ROOT}/template/tactical/plays/{play}.json')), 'style': style, 'tier': tier, 'cast': 'a4', 'fps': 30, 'duration': 0.1,
            'width': w, 'height': h, 'time': [[0, t], [0.1, t + 1e-4]], 'focus': False, 'camera': camera, **kw}


def run(jobs, serve, scale=1):
    """jobs: [(name, spec)] -> {name: image}; one browser per call"""
    d = tempfile.mkdtemp(prefix='gev2-ath-'); J = {'serveUrl': serve, 'comp': 'Gev2Still', 'scale': scale, 'jobs': [{'props': {'spec': s}, 'frame': 0, 'out': f'{d}/{i}.png'} for i, (n, s) in enumerate(jobs)]}
    json.dump(J, open(f'{d}/jobs.json', 'w'))
    r = subprocess.run([f'{ROOT}/tools/gev2/lock.sh', 'node', 'scripts/gev2-stills.mjs', f'{d}/jobs.json'], cwd=f'{ROOT}/template', capture_output=True, text=True)
    bad = [x for x in (r.stdout + r.stderr).splitlines() if not x.startswith('ok')]
    if bad:
        print('\n'.join(bad)[:3000])
    return {n: Image.open(f'{d}/{i}.png').convert('RGB') for i, (n, s) in enumerate(jobs) if os.path.exists(f'{d}/{i}.png')}


def sheet(rows, out, w=480, title=None):
    """rows: [(label, [(caption, image)])]"""
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    H = [max(int(im.height * w / im.width) for _, im in r) for _, r in rows]; pad = 26 if title else 0
    S = Image.new('RGB', (w * max(len(r) for _, r in rows), sum(H) + pad), (12, 18, 34)); D = ImageDraw.Draw(S)
    if title:
        D.text((8, 3), title, font=ft, fill=(230, 210, 150))
    y = pad
    for (lab, r), h in zip(rows, H):
        for i, (c, im) in enumerate(r):
            S.paste(im.resize((w, int(im.height * w / im.width)), Image.LANCZOS), (i * w, y))
            D.text((i * w + 8, y + 6), f'{lab}{" | " if lab and c else ""}{c}', font=ft, fill=(255, 226, 140), stroke_width=2, stroke_fill=(0, 0, 0))
        y += h
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); S.save(out, quality=90); print(out, S.size)


# ------------------------------------------------------------------------------------------------ what to show
# (name, play, player, hand, play second, camera: weights of side of the hand, back of the hand, along the fingers, up; distance)
HAND_SHOTS = [('relaxed', 'gev2-spain', 'O2', 'R', 6.9, (0.8, 0.5, 0.0, 0.25), 1.55), ('dribble', 'gev2-spain', 'O1', None, None, (0.75, 0.45, -0.2, 0.3), 1.6), ('hold', 'gev2-spain', 'O5', 'R', 4.85, (0.5, 0.75, 0.1, 0.2), 1.7),
              ('follow-through', 'gev2-spain', 'O5', None, 5.3, (0.9, 0.3, 0.0, 0.1), 1.6), ('defence', 'gev2-spain', 'X1', 'L', 0.6, (0.35, -0.7, 0.3, 0.2), 1.6)]


def touch_frame(play, pid, t0, t1):
    """hand and second of the best ball contact between t0 and t1"""
    A = anim(play); best = None
    for f in range(int(t0 * A.fps), int(t1 * A.fps)):
        for s in 'LR':
            _, pa, n, _, _ = hand_frame(play, pid, s, f / A.fps); d = np.linalg.norm(pa + n * 0.133 - A.ball.pos[f])
            if best is None or d < best[0]:
                best = (d, s, f / A.fps)
    return best


def hands_jobs(tier='PRODUCTION'):
    out = []
    for nm, play, pid, s, t, (a, b, c, u), dist in HAND_SHOTS:
        if nm == 'dribble':
            _, s, t = touch_frame(play, pid, 0.5, 1.6)
        if nm == 'follow-through':
            s = max('LR', key=lambda q: hand_frame(play, pid, q, t)[0][2])
        w, palm, n, f, hip = hand_frame(play, pid, s, t)
        side = unit(np.cross(f, n)); side = side * (1 if side @ (w - hip) * 1.0 + 0.2 * side[1] > 0 else -1)
        e = unit(a * side - b * n + c * f + u * np.array([0, 0, 1.0])); e[2] = max(e[2], 0.05)
        out.append((nm, spec(play, t, cam(e, palm + 0.04 * f, dist, 22), tier=tier)))
    return out


def body_frame(play, pid, t):
    """joints and the horizontal forward / left direction of the chest"""
    A = anim(play); p = A.players[pid]; r = Rig.get(p.rig); f = int(round(t * A.fps)); H = r.fk(p.q[f:f + 1], p.hips[f:f + 1], p.sc)[0]; i = r.index['chest']
    fw = qrot(p.q[f, i], qrot(qconj(r.R[i]), np.array([0, -1.0, 0]))); fw = unit(fw * [1, 1, 0])
    return {n: H[k] for n, k in r.index.items()}, fw, np.array([-fw[1], fw[0], 0])


# (name, play, player, second, joint, offset up, camera: forward, left, up; distance)
DEFECT_SHOTS = [('headband', 'gev2-spain', 'O1', 6.9, 'head', 0.10, (0.8, 0.6, 0.12), 1.75), ('thigh high', 'gev2-spain', 'O5', 4.7, 'hips', -0.12, (0.85, -0.5, -0.12), 2.6), ('waist', 'gev2-spain', 'O5', 6.9, 'hips', 0.10, (-0.9, 0.45, 0.25), 1.9),
                ('arm hole', 'gev2-spain', 'X1', 0.6, 'upperarm.L', -0.03, (0.55, 0.85, 0.35), 1.7), ('arm hole up', 'gev2-spain', 'O5', 5.25, 'upperarm.R', -0.05, (0.5, -0.9, 0.0), 1.8), ('neck', 'gev2-spain', 'O2', 6.9, 'neck', -0.06, (0.95, -0.35, 0.35), 1.7)]


def defect_jobs(tier='PRODUCTION'):
    out = []
    for nm, play, pid, t, j, dz, (a, b, u), dist in DEFECT_SHOTS:
        J, fw, le = body_frame(play, pid, t)
        out.append((nm, spec(play, t, cam(a * fw + b * le + np.array([0, 0, u]), J[j] + [0, 0, dz], dist, 22), tier=tier)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what'); ap.add_argument('out'); ap.add_argument('--serve', default='/tmp/gev2/bundle/athletes'); ap.add_argument('--before'); ap.add_argument('--tier', default='PRODUCTION'); ap.add_argument('--w', type=int, default=480)
    a = ap.parse_args()
    if a.what in ('hands', 'defects'):
        J = hands_jobs(a.tier) if a.what == 'hands' else defect_jobs(a.tier); rows = []
        for lab, sv in (('before', a.before), ('now' if a.before else '', a.serve)):
            if sv:
                R = run(J, sv); rows.append((lab, [(n, R[n]) for n, _ in J if n in R]))
        sheet(rows, a.out, a.w)


if __name__ == '__main__':
    main()
