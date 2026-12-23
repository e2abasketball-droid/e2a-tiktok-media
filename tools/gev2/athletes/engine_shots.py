"""E2A Graphics Engine V2 / athletes "A4": proof pictures in the REAL engine (three.js, court lights), as one labelled sheet.

  python3 engine_shots.py hands  out.jpg --serve /tmp/gev2/bundle/athletes [--before /tmp/gev2/bundle/old]    five hand situations from close
  python3 engine_shots.py cast | finishes | kits | defects  out.jpg --serve ...    twelve characters | production player and three finishes | five kits + greyscale + deuteranopia | the spots that used to fail
  python3 engine_shots.py cost --serve NEW --before OLD      milliseconds and processor seconds per frame, tactical view, PRODUCTION, both bundles in turn
  python3 engine_shots.py numbers      no browser: kits that can face each other (greyscale, deuteranopia), size of the numbers at phone width
Run from anywhere; every browser start goes through tools/gev2/lock.sh. Animations: /tmp/gev2/anim (or $GEV2_ANIM).
"""
import argparse
import base64
import json
import math
import os
import re
import resource
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2'))
from anim import Anim, BallAnim, PlayerAnim, Rig, qconj, qmul, qrot  # noqa: E402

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


MODE = {'prepare': None, 'collect': None}    # --prepare DIR writes the jobs without a browser (many sheets, one lock), --collect DIR joins the pictures


LOCK = [] if os.environ.get('GEV2_LOCKED') else [f'{ROOT}/tools/gev2/lock.sh']     # GEV2_LOCKED=1: the caller holds the render lock already


def run(jobs, serve, scale=1):
    """jobs: [(name, spec)] -> {name: image}; one browser per call"""
    d = MODE['prepare'] or MODE['collect'] or tempfile.mkdtemp(prefix='gev2-ath-'); d = os.path.join(d, os.path.basename(serve.rstrip('/'))) if MODE['prepare'] or MODE['collect'] else d
    if not MODE['collect']:
        os.makedirs(d, exist_ok=True); J = {'serveUrl': serve, 'comp': 'Gev2Still', 'scale': scale, 'jobs': [{'props': {'spec': s}, 'frame': 0, 'out': f'{d}/{n.replace(" ", "_")}.png'} for n, s in jobs]}
        json.dump(J, open(f'{d}/jobs.json', 'w'))
        if MODE['prepare']:
            print('prepared', f'{d}/jobs.json', len(jobs)); return {}
        r = subprocess.run([*LOCK, 'node', 'scripts/gev2-stills.mjs', f'{d}/jobs.json'], cwd=f'{ROOT}/template', capture_output=True, text=True)
        bad = [x for x in (r.stdout + r.stderr).splitlines() if not x.startswith('ok')]
        if bad:
            print('\n'.join(bad)[:3000])
    f = {n: f'{d}/{n.replace(" ", "_")}.png' for n, _ in jobs}
    return {n: Image.open(x).convert('RGB') for n, x in f.items() if os.path.exists(x)}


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
HAND_SHOTS = [('relaxed', 'gev2-spain', 'O2', 'R', 6.9, (0.8, 0.5, 0.0, 0.25), 1.55), ('dribble', 'gev2-spain', 'O1', None, None, (0.75, 0.45, -0.2, 0.3), 1.6), ('hold', 'gev2-spain', 'O5', None, None, (0.5, 0.75, 0.1, 0.2), 1.7),
              ('follow-through', 'gev2-hammer', None, None, None, (0.9, 0.3, 0.0, 0.1), 1.6), ('defence', 'gev2-spain', None, None, None, (0.35, -0.7, 0.3, 0.2), 1.6)]


def touch_frame(play, pid, t0, t1):
    """hand and second of the best ball contact between t0 and t1"""
    A = anim(play); best = None
    for f in range(int(t0 * A.fps), int(t1 * A.fps)):
        for s in 'LR':
            _, pa, n, _, _ = hand_frame(play, pid, s, f / A.fps); d = np.linalg.norm(pa + n * 0.133 - A.ball.pos[f])
            if best is None or d < best[0]:
                best = (d, s, f / A.fps)
    return best


def weight_frame(play, shape):
    """player, hand, second: the first moment at which a baked hand weight is at its maximum"""
    d = json.load(open(f'{ANIM}/{play}.anim.json')); best = (0, None)
    for pid, p in d['players'].items():
        for k, v in (p.get('hands') or {}).items():
            if k.startswith(shape):
                w = np.frombuffer(base64.b64decode(v), np.uint8)
                if w.max() > best[0]:
                    best = (w.max(), (pid, k[-1], float(np.argmax(w >= w.max() - 2) + 4) / d['fps']))
    return best[1]


def clear(play, pid, t, eye, at):
    """distance (m) between the line of sight and the nearest joint of anybody else, or the ball"""
    A = anim(play); f = int(round(t * A.fps)); q = [A.ball.pos[f] - 0.1]; d = eye - at; L = np.linalg.norm(d); d = d / L
    for k in A.players:
        if k != pid:
            H = A.heads(k)[f]; q += [H, H + [0, 0, 0.12]]
    q = np.vstack(q); u = np.clip((q - at) @ d, 0, L)
    return float(np.linalg.norm(q - at - u[:, None] * d, axis=1).min())


def defence_frame(play, w, dist):
    """player, hand, second: a defender with a wide or high arm, palm visible, nobody in between"""
    A = anim(play); best = None
    for pid in [k for k, p in A.players.items() if p.team == 'X']:
        H = A.heads(pid); I = Rig.get(A.players[pid].rig).index
        for f in range(20, A.n - 60, 6):
            for s in 'LR':
                sh, wr = H[f, I[f'upperarm.{s}']], H[f, I[f'hand.{s}']]
                if max(wr[2] - sh[2], np.hypot(*(wr - sh)[:2]) - 0.42) < 0.02:
                    continue
                e, at, up = hand_view(play, pid, s, f / A.fps, w); c = clear(play, pid, f / A.fps, at + e * dist, at) - (0.3 if at[2] + e[2] * dist < 0.6 else 0)
                if best is None or c > best[0]:
                    best = (c, pid, s, f / A.fps)
    return best


def hand_view(play, pid, s, t, w):
    a, b, c, u = w; wr, palm, n, f, hip = hand_frame(play, pid, s, t); side = unit(np.cross(f, n)); side = side * (1 if side @ (wr - hip) * 1.0 + 0.2 * side[1] > 0 else -1)
    e = unit(a * side - b * n + c * f + u * np.array([0, 0, 1.0])); e[2] = max(e[2], 0.05)
    return unit(e), palm + 0.04 * f, u


def hands_jobs(tier='PRODUCTION'):
    out = []
    for nm, play, pid, s, t, (a, b, c, u), dist in HAND_SHOTS:
        if nm == 'dribble':
            _, s, t = touch_frame(play, pid, 0.5, 1.6)
        if nm == 'hold':
            _, s, t = touch_frame(play, pid, 4.55, 4.85)
        if nm == 'follow-through':
            pid, s, t = weight_frame(play, 'flick')
        if nm == 'defence':
            _, pid, s, t = defence_frame(play, (a, b, c, u), dist)
        e, at, _ = hand_view(play, pid, s, t, (a, b, c, u))
        out.append((nm, spec(play, t, cam(e, at, dist, 22), tier=tier)))
    return out


def body_frame(play, pid, t):
    """joints and the horizontal forward / left direction of the chest"""
    A = anim(play); p = A.players[pid]; r = Rig.get(p.rig); f = int(round(t * A.fps)); H = r.fk(p.q[f:f + 1], p.hips[f:f + 1], p.sc)[0]; i = r.index['chest']
    fw = qrot(p.q[f, i], qrot(qconj(r.R[i]), np.array([0, -1.0, 0]))); fw = unit(fw * [1, 1, 0])
    return {n: H[k] for n, k in r.index.items()}, fw, np.array([-fw[1], fw[0], 0])


# (name, play, player, second, joint, offset up, camera: forward, left, up; distance)
DEFECT_SHOTS = [('headband', 'gev2-spain', 'O1', 6.9, 'head', 0.10, (0.8, 0.6, 0.12), 1.75), ('thigh high', 'gev2-spain', 'O5', 4.7, 'hips', -0.12, (0.85, -0.5, -0.12), 2.6), ('waist', 'gev2-spain', 'O5', 6.9, 'hips', 0.10, (-0.9, 0.45, 0.25), 1.9),
                ('arm hole', 'gev2-spain', 'X1', 0.6, 'upperarm.L', -0.03, (0.55, 0.85, 0.35), 1.7), ('arm hole up', 'gev2-spain', 'O5', 5.25, 'upperarm.R', -0.05, (0.5, -0.9, 0.0), 1.8), ('neck', 'gev2-spain', 'O2', 6.9, 'neck', -0.06, (0.95, -0.35, 0.35), 1.7)]


def shoe_view(play, pid, side, t, w, dz=0.0):
    """centre of a shoe and a direction to it: weights of its outer side, its toes, up"""
    A = anim(play); p = A.players[pid]; r = Rig.get(p.rig); f = int(round(t * A.fps)); H = r.fk(p.q[f:f + 1], p.hips[f:f + 1], p.sc); q = p.q[f:f + 1]
    heel, ball = (r.point(q, H, p.sc, f'foot.{side}', r.restJoints[f'{k}{side}'])[0] for k in ('heel', 'ball')); d = unit((ball - heel) * [1, 1, 0]); o = np.array([-d[1], d[0], 0]) * (1 if side == 'L' else -1)
    return (heel + ball) / 2 + [0, 0, 0.05 + dz], unit(w[0] * o + w[1] * d + np.array([0, 0, w[2]])), heel[2] - ball[2]


def sole_frame(play, w, dist):
    """player, side, second: heel highest over the toes (the tread shows to the back) with a free view"""
    A = anim(play); best = None
    for pid in A.players:
        for f in range(20, A.n - 60, 3):
            for s in 'LR':
                at, e, lift = shoe_view(play, pid, s, f / A.fps, w)
                if lift > 0.13 and clear(play, pid, f / A.fps, at + e * dist, at) > 0.5 and (best is None or lift > best[0]):
                    best = (lift, pid, s, f / A.fps)
    return best


def shoe_jobs(tier='PRODUCTION'):
    a, b = (0.9, 0.35, 0.35), (0.35, -0.95, 0.12); _, pid, s, t = sole_frame('gev2-spain', b, 1.5); J = []
    for nm, (p, sd, tt), w in (('shoe', ('O2', 'R', 6.9), a), ('sole', (pid, s, t), b)):
        at, e, _ = shoe_view('gev2-spain', p, sd, tt, w); J.append((nm, spec('gev2-spain', tt, cam(e, at, 1.5, 22), tier=tier)))
    return J


def defect_jobs(tier='PRODUCTION'):
    out = shoe_jobs(tier)
    for nm, play, pid, t, j, dz, (a, b, u), dist in DEFECT_SHOTS:
        J, fw, le = body_frame(play, pid, t)
        out.append((nm, spec(play, t, cam(a * fw + b * le + np.array([0, 0, u]), J[j] + [0, 0, dz], dist, 22), tier=tier)))
    return out


# ------------------------------------------------------------------------------------------------ line-ups: any players side by side in a calm pose
CALM = ('gev2-spain', 'O2', 7.35)
PROFILE = {'base': 0.855, 'escolta': 0.90, 'alero': 0.914, 'ala-pivot': 0.937, 'pivot': 0.959}       # scale of the rig in the game
CAST = {'c1': 'base', 'c2': 'escolta', 'c3': 'alero', 'c4': 'ala-pivot', 'c5': 'pivot', 'c6': 'escolta', 'c7': 'pivot', 'c8': 'ala-pivot', 'c9': 'escolta', 'c10': 'base', 'c11': 'alero', 'c12': 'base'}   # cast.ts


def model(prof, lod=''):
    d = 'gev2/athletes/'
    return {'glb': f'{d}a4_{prof}{lod}.glb', 'rig': f'{d}a4-{prof}.rig.json', 'extras': f'{d}a4_{prof}_extras.glb', 'kind': 'a4', 'frontU': 0.25}


def far(width, height, wpx, hpx, fov=14):
    """distance from which a camera sees width x height metres"""
    return max(height, width * hpx / wpx) / 2 / math.tan(math.radians(fov / 2))


def lineup(name, who, serve, eye=(0.0, 1.0), at=(0.0, 9.0), level=None, dist=1e3):
    """writes an animation of 0.1 s into the bundle. who: [dict(id, x (m along the picture, left to right), sc, turn (degrees away from the camera), pose, team)];
    eye = horizontal direction from the players to the camera, dist = how far away it is: everybody shows the same side; level = put every head at this
    height (portraits)"""
    e = unit(np.array([eye[0], eye[1], 0.0])); right = np.array([-e[1], e[0], 0]); P = {}; n = 7
    for w in who:
        play, pid, t = w.get('pose', CALM); A = anim(play); p = A.players[pid]; f = min(A.n - 1, int(round(t * A.fps))); r = Rig.get(p.rig)
        fw = qrot(p.q[f, r.index['chest']], qrot(qconj(r.R[r.index['chest']]), np.array([0, -1.0, 0])))
        to = e * dist - right * w['x']; want = math.atan2(to[1], to[0]) + math.radians(w.get('turn', 0)); h = (want - math.atan2(fw[1], fw[0])) / 2
        z = np.array([0, 0, math.sin(h), math.cos(h)]); q = qmul(np.tile(z, (p.q.shape[1], 1)), p.q[f])
        H = r.fk(q[None], np.zeros((1, 3)), w['sc'])[0]
        low = min(r.point(q[None], H[None], w['sc'], f'foot.{s}', r.restJoints[f'{k}{s}'])[0][2] for s in 'LR' for k in ('heel', 'ball'))
        hips = np.array([at[0], at[1], 0]) - right * w['x'] * -1.0 - np.array([0, 0, low]); hips[:2] -= (H[r.index['chest']] * [1, 1, 0])[:2] * 0.8
        if level is not None:
            hips[2] = level - H[r.index['head']][2]
        P[w['id']] = PlayerAnim(w.get('team', 'O'), p.rig, w['sc'], np.repeat(q[None], n, 0), np.repeat(hips[None], n, 0), tags=[[0, 'idle']])
    d = f'{serve}/public/gev2/anim'; os.makedirs(d, exist_ok=True)
    Anim(name, 60, 0.1, P, BallAnim(np.tile([0.0, -4, -3], (n, 1)), [[0, None]], [[0, None]]), engine='line-up').save(f'{d}/{name}.anim.json')


def line_spec(name, width, height, wpx, hpx, eye=(0.0, 1.0), at=(0.0, 9.0), zc=1.05, up=0.05, tier='PRODUCTION', style='signature', fov=14, **kw):
    """camera square to the line that frames `width` x `height` metres"""
    s = {'anim': f'gev2/anim/{name}.anim.json', 'style': style, 'tier': tier, 'cast': 'a4', 'fps': 30, 'duration': 0.1, 'width': wpx, 'height': hpx, 'focus': False,
         'camera': cam((eye[0], eye[1], up), (at[0], at[1], zc), far(width, height, wpx, hpx, fov), fov)}
    return {**s, **kw}


def cast_jobs(serve, tier, style='tacticalStudio', lod=''):
    """all twelve, front three-quarter: whole body and portrait"""
    J, C = [], list(CAST.items())
    for k in (0, 6):
        g = C[k:k + 6]
        pl = {f'P{i}': {'model': model(pr, lod), 'character': {'$cast': c}, 'num': str(int(c[1:]) + 3), 'kit': 'navy' if k == 0 else 'white'} for i, (c, pr) in enumerate(g)}
        lineup(f'cast{k}', [dict(id=f'P{i}', x=(i - 2.5) * 0.98, sc=PROFILE[pr], turn=32, team='O') for i, (c, pr) in enumerate(g)], serve, dist=far(5.9, 2.22, 2160, 820))
        lineup(f'heads{k}', [dict(id=f'P{i}', x=(i - 2.5) * 0.60, sc=PROFILE[pr], turn=32, team='O') for i, (c, pr) in enumerate(g)], serve, level=1.60, dist=far(3.6, 0.6, 2160, 480))
        J.append((f'body{k}', line_spec(f'cast{k}', 5.9, 2.22, 2160, 820, zc=1.0, tier=tier, style=style, players=pl)))
        J.append((f'head{k}', line_spec(f'heads{k}', 3.6, 0.6, 2160, 480, zc=1.64, tier=tier, style=style, players=pl)))
    return J


def finish_jobs(serve, tier, who='c1'):
    """the production player (engine V3.x) and the three finishes: same pose, camera, light, kit"""
    pr = CAST[who]; L = [('v32', None), ('stylised', 'stylised'), ('semi', 'semi'), ('realistic', 'realistic')]
    pl = {}
    for i, (n, f) in enumerate(L):
        pl[f'F{i}'] = {'model': {'glb': 'players3d/e2a_player_off_v32_straps.glb', 'bias': True}, 'num': '4', 'skin': '#6A4532', 'hair': '#15100D'} if f is None else {'model': model(pr), 'character': {'$cast': who, 'finish': f}, 'num': '4'}
    lineup('finish', [dict(id=f'F{i}', x=(i - 1.5) * 1.0, sc=PROFILE[pr], turn=28, team='O') for i in range(4)], serve, dist=far(11.4, 3.0, 1080, 400, 22))
    lineup('finishx', [dict(id=f'F{i}', x=(i - 1.5) * 0.72, sc=PROFILE[pr], turn=28, team='O') for i in range(4)], serve, dist=far(2.9, 0.98, 1920, 650))
    wide = line_spec('finish', 11.4, 3.0, 1080, 400, zc=0.95, up=0.55, tier=tier, players=pl, fov=22)
    near = line_spec('finishx', 2.9, 0.98, 1920, 650, zc=1.42, up=0.03, tier=tier, players=pl)
    return [('far', wide), ('close', near)]


def kit_jobs(serve, tier):
    """five kits, front and back"""
    K = ['white', 'navy', 'black', 'gold', 'lab']; pl = {}; who = []
    for i, k in enumerate(K):
        for j, turn in enumerate((14, 180 + 14)):
            pl[f'K{i}{j}'] = {'model': model('alero'), 'character': {'$cast': 'c3'}, 'kit': k, 'num': str((23, 8, 14, 5, 30)[i])}; who.append(dict(id=f'K{i}{j}', x=(i * 2 + j - 4.5) * 0.86, sc=0.914, turn=turn, team='O'))
    lineup('kits', who, serve, dist=far(8.7, 2.2, 2400, 640))
    return [('kits', line_spec('kits', 8.7, 2.2, 2400, 640, zc=1.0, tier=tier, players=pl))]


def resolve(jobs):
    """{'$cast': 'c1'} -> the character of cast.ts (one source of truth: read through node)"""
    src = open(f'{ROOT}/template/src/gev2/cast.ts').read(); a = src.index('export const CAST = {') + len('export const CAST = '); b = src.index('\n} satisfies', a) + 2
    C = json.loads(subprocess.run(['node', '-e', f'console.log(JSON.stringify({src[a:b]}))'], capture_output=True, text=True, check=True).stdout)
    for _, s in jobs:
        for p in s.get('players', {}).values():
            c = p.get('character')
            if c and '$cast' in c:
                k = c.pop('$cast'); p['character'] = {**{x: y for x, y in C[k].items() if x != 'profile'}, **c}
    return jobs


# ------------------------------------------------------------------------------------------------ colour vision
def deuteranopia(im):
    """dichromat simulation (Vienot, Brettel, Mollon 1999) in linear light"""
    x = np.asarray(im.convert('RGB'), float) / 255; l = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    M = np.array([[17.8824, 43.5161, 4.11935], [3.45565, 27.1554, 3.86714], [0.0299566, 0.184309, 1.46709]]); D = np.array([[1, 0, 0], [0.494207, 0, 1.24827], [0, 0, 1.0]])
    l = np.clip(l @ (np.linalg.inv(M) @ D @ M).T, 0, 1); x = np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
    return Image.fromarray((x * 255 + 0.5).astype(np.uint8))


grey = lambda im: im.convert('L').convert('RGB')


def ts_const(file, name, end):
    """a constant of a TypeScript file as data (read through node)"""
    src = open(f'{ROOT}/template/src/gev2/{file}').read(); a = src.index(f'export const {name} = ') + len(f'export const {name} = '); b = src.index(end, a) + 2
    return json.loads(subprocess.run(['node', '-e', f'console.log(JSON.stringify({src[a:b]}))'], capture_output=True, text=True, check=True).stdout)


def lab(c):
    x = np.asarray(c, float) / 255; l = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    q = l @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / [0.9505, 1, 1.089]; f = np.where(q > 0.008856, np.cbrt(q), 7.787 * q + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def kit_numbers(names=('white', 'navy', 'black', 'gold', 'lab')):
    """which kits can face each other: difference of lightness in greyscale (L*, 25 = clearly apart) and of colour for a deuteranope (dE); then the
    size of the numbers at 360 px width from the tactical camera of a play"""
    K = ts_const('kits.ts', 'KITS', '\n} satisfies'); rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); out = {}
    print('pair              dL* grey   dE deuteranopia')
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = (Image.new('RGB', (1, 1), rgb(K[k]['jersey'])) for k in (a, b))
            g = abs(lab(grey(A).getpixel((0, 0)))[0] - lab(grey(B).getpixel((0, 0)))[0]); d = np.linalg.norm(lab(deuteranopia(A).getpixel((0, 0))) - lab(deuteranopia(B).getpixel((0, 0))))
            out[a, b] = (g, d); print(f'{a:6s} {b:8s} {g:8.1f} {d:14.1f}   {"ok" if g >= 25 else "do not pair"}')
    for n in names:
        A, B = (Image.new('RGB', (1, 1), rgb(K[n][k])) for k in ('jersey', 'number')); print(f'number on {n:6s} dL* {abs(lab(grey(A).getpixel((0, 0)))[0] - lab(grey(B).getpixel((0, 0)))[0]):.1f}')
    L = ts_const('kits.ts', 'LAYOUTS', '\n} satisfies')['a4']; cam_ = dict(target=(0, 4.6, 1.0), dist=14, pitch=56, yaw=14, fov=42); p, y = math.radians(cam_['pitch']), math.radians(cam_['yaw'])
    e = np.array([-math.sin(p) * math.sin(y), math.sin(p) * math.cos(y), math.cos(p)]); C = np.array(cam_['target']) + e * cam_['dist']; f = 1920 / 2 / math.tan(math.radians(cam_['fov'] / 2)) / 3
    A = anim('gev2-spain'); P = []
    for k, pl in A.players.items():
        z = (A.heads(k)[int(2.95 * A.fps)][Rig.get(pl.rig).index['chest']] - C) @ -e; P.append((k, *(h * pl.sc * f / z * math.sin(p) for h in (L['back'][0], L['front'][0]))))
    F = ImageFont.truetype(f'{ROOT}/template/public/anton.woff2', 1000); W, H = 2048, 1024

    def widen(n, side):                                            # kits.ts digits(): horizontal scale of a number
        h, i = L[side][0], ('front', 'back').index(side); px = h / L['m'] * H / L['sy'] / 0.86
        return min(L['sx'], 2 * L['fit'][i] * W / (px * (F.getlength(n) / 1000 + L['gap'] * (len(n) - 1) + L['ring'][0])))
    print('horizontal scale of the digits:', {f'{side} {n}': round(widen(n, side), 2) for side in ('front', 'back') for n in ('5', '11', '23')})
    kf, kb = widen('23', 'front'), widen('23', 'back')
    print('height / stroke of a two-digit number in px at 360 px width (tactical camera 14 m, 42 deg; stroke of Anton = 0.21 of the height)')
    for k, b, fr in P:
        print(f'{k}  back {b:4.1f} / {b * 0.21 * kb:.1f}   front {fr:4.1f} / {fr * 0.21 * kf:.1f}')
    return out


def cost(new, old, rounds=2, n=6):
    """cost of a frame with ten players, both bundles in turn: best and median of the wall clock per stage (other work on the machine only adds), and
    processor seconds of the whole browser for n more frames (start-up cancels out)"""
    d = tempfile.mkdtemp(prefix='gev2-cost-'); c = [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 4.6, 1.0], 'dist': 14, 'pitch': 56, 'yaw': 14, 'fov': 42}}]
    s = {k: v for k, v in spec('gev2-spain', 2.95, c, 1080, 1920, profile=True).items() if k != 'focus'}; s.update(duration=0.4, time=[[0, 2.95], [0.4, 3.35]]); json.dump(s, open(f'{d}/s.json', 'w')); F, CPU = {}, {}

    def go(b, k):
        u = resource.getrusage(resource.RUSAGE_CHILDREN); u0 = u.ru_utime + u.ru_stime
        r = subprocess.run([*LOCK, 'node', 'scripts/gev2-clip.mjs', f'{d}/s.json', f'{d}/f', '--serve', b, '--range', f'0-{k}'], cwd=f'{ROOT}/template', capture_output=True, text=True); u = resource.getrusage(resource.RUSAGE_CHILDREN)
        L = [dict([('all', float(m.group(2)))] + [(a, float(v)) for a, v in re.findall(r'([a-z+]+) (\d+) \|', m.group(3))]) for m in re.finditer(r'gev2 frame (\d+): (\d+) ms \|(.*)', r.stdout + r.stderr) if int(m.group(1)) > 0]
        return L, u.ru_utime + u.ru_stime - u0
    for _ in range(rounds):
        for nm, b in (('before', old), ('now', new)):
            _, c0 = go(b, 0); L, c1 = go(b, n); F.setdefault(nm, []).extend(L); CPU.setdefault(nm, []).append((c1 - c0) / n)
    for k in ('all', 'shadow+reflection', 'beauty', 'ao'):
        a, b = ([x[k] for x in F[q] if k in x] for q in ('before', 'now')); print(f'{k:18s} best {min(a):6.0f} -> {min(b):6.0f} ms ({100 * (min(b) / min(a) - 1):+.1f} %)   median {np.median(a):6.0f} -> {np.median(b):6.0f} ms ({100 * (np.median(b) / np.median(a) - 1):+.1f} %)')
    print('processor seconds per frame, every round:', {k: [round(x, 2) for x in v] for k, v in CPU.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what'); ap.add_argument('out', nargs='?', default='/tmp/gev2/out/athletes/sheet.jpg'); ap.add_argument('--serve', default='/tmp/gev2/bundle/athletes'); ap.add_argument('--before'); ap.add_argument('--tier', default='PRODUCTION'); ap.add_argument('--w', type=int, default=480); ap.add_argument('--prepare'); ap.add_argument('--collect')
    a = ap.parse_args(); MODE.update(prepare=a.prepare, collect=a.collect)
    if a.what == 'numbers':
        return kit_numbers()
    if a.what == 'cost':
        return cost(a.serve, a.before)
    if a.what in ('hands', 'defects'):
        J = hands_jobs(a.tier) if a.what == 'hands' else defect_jobs(a.tier); rows = []
        for lab, sv in (('before', a.before), ('now' if a.before else '', a.serve)):
            if sv:
                R = run(J, sv); rows.append((lab, [(n, R[n]) for n, _ in J if n in R]))
        return sheet(rows, a.out, a.w) if rows and any(r for _, r in rows) else None
    J = resolve({'cast': cast_jobs, 'finishes': finish_jobs, 'kits': kit_jobs}[a.what](a.serve, a.tier)); R = run(J, a.serve); w = a.w if a.w != 480 else 1920
    if not R:
        return
    if a.what == 'cast':
        rows = [('', [('', R[k])]) for k in ('body0', 'head0', 'body6', 'head6') if k in R]
        lab = {k: [f'{c}  {pr}' for c, pr in list(CAST.items())[int(k[4:]):int(k[4:]) + 6]] for k in R}
        for (_, r), k in zip(rows, [k for k in ('body0', 'head0', 'body6', 'head6') if k in R]):
            D = ImageDraw.Draw(r[0][1]); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
            for i, t in enumerate(lab[k]):
                D.text((i * 360 + 14, r[0][1].height - 36), t, font=ft, fill=(255, 226, 140), stroke_width=3, stroke_fill=(0, 0, 0))
        sheet(rows, a.out, w)
    elif a.what == 'finishes':
        sheet([('far (tactical distance)', [('production V3.x, stylised, semi (default), realistic', R['far'])]), ('close', [('production V3.x, stylised, semi (default), realistic', R['close'])])], a.out, w)
    else:
        im = R['kits']; sheet([('white, navy, black, gold, lab: front and back', [('', im)]), ('greyscale', [('', grey(im))]), ('deuteranopia (simulated)', [('', deuteranopia(im))])], a.out, w)


if __name__ == '__main__':
    main()
