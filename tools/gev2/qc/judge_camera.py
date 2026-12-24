"""E2A Graphics Engine V2 / QC: camera, through the validator of src/gev2/cam (scripts/gev2-cam.mts check). With GEV2_CONTINUITY=1 also the rules between two shots
(scripts/gev2-cam.mts continuity, V2.1); off by default, so that the verdicts of the V2 pieces stay what they are."""
import json
import os
import tempfile

import numpy as np

from piece import find, node, runs

BONES = [('pelvis', 'chest', 0.17), ('chest', 'neck', 0.14), ('neck', 'head', 0.10)] + [(a + s, b + s, r) for s in 'LR' for a, b, r in (('hip', 'kn', 0.10), ('kn', 'an', 0.06), ('sh', 'el', 0.05), ('el', 'wr', 0.04))]
R_BALL, LOST = 0.12, 0.45                # radius of the ball; so many seconds behind bodies = the viewer has lost it (a dribble on the far side takes 0.2 to 0.35 s)


def apart(a, b, P, Q):
    """distance of every segment a-b[i] to every segment P[j]-Q[j]: (i, j)"""
    u, v, w = (b - a)[:, None], (Q - P)[None], (a - P)[None]
    A, B, C, D, E = (u * u).sum(-1), (u * v).sum(-1), (v * v).sum(-1), (u * w).sum(-1), (v * w).sum(-1)
    n = np.maximum(A * C - B * B, 1e-12)
    s = np.clip((B * E - C * D) / n, 0, 1)
    t = np.clip((B * s + E) / np.maximum(C, 1e-12), 0, 1)
    s = np.clip((B * t - D) / np.maximum(A, 1e-12), 0, 1)
    return np.linalg.norm(w + s[..., None] * u - t[..., None] * v, axis=-1)


def free(eye, ball, P, Q, R):
    """share of the ball that the eye sees past the capsules P-Q (radius R): nine rays"""
    f = (ball - eye) / np.linalg.norm(ball - eye)
    x = np.cross(f, [0, 0, 1.0])
    x /= max(np.linalg.norm(x), 1e-9)
    y, k = np.cross(x, f), np.linspace(0, 2 * np.pi, 8, endpoint=False)
    to = np.vstack([ball, ball + 0.72 * R_BALL * (np.cos(k)[:, None] * x + np.sin(k)[:, None] * y)]) - f * 1.15 * R_BALL      # just in front of the ball: what holds it from behind hides nothing
    return float((apart(eye, to, P, Q) > R).all(1).mean())


def ball_view(piece):
    """is the ball behind a body? Long stretches, and a film whose first picture has no ball"""
    from redraw import lens, play_time
    out, info, bones = [], [], {}
    for i, s in enumerate(piece.shots):
        A = None if s.still or not s.spec.get('camera') else piece.anim(s)
        if A is None:
            info.append(None)
            continue
        if s.anim_path not in bones:
            J = [A.joints(p) for p in A.players]
            bones[s.anim_path] = [np.stack([np.asarray(j[b[e]]) for j in J for b in BONES], 1) for e in (0, 1)] + [np.array([b[2] for _ in J for b in BONES])]
        P, Q, R = bones[s.anim_path]
        K, n, seen = s.spec.get('time') or [[0, 0], [1, 1]], round(s.seconds * piece.fps), []
        for f in range(n):
            c = f / piece.fps
            sec = play_time(K, c)
            k = min(len(P) - 1, len(A.ball.pos) - 1, max(0, round(sec * A.fps)))
            eye = lens(s.spec['camera'], c, s.play, sec)[0]
            seen.append(free(eye, np.array(A.ball.pos[k], float), P[k], Q[k], R))
        lost = [v < 0.25 for v in seen]
        for a, b in runs(lost):
            if (b - a) / piece.fps >= LOST:
                out.append(find('camera', 'WARN', 'ball hidden', f'the ball is behind a body for {(b - a) / piece.fps:.2f} s', t=s.start + a / piece.fps, t1=s.start + b / piece.fps, shot=i + 1, value=(b - a) / piece.fps))
        if i == 0 and seen and seen[0] < 0.34:
            out.append(find('camera', 'WARN', 'film begins without the ball', f'the first picture shows {seen[0] * 100:.0f} % of the ball, it is free after {next((f for f, v in enumerate(seen) if v >= 0.5), n) / piece.fps:.2f} s', t=0.0, shot=1, value=seen[0]))
        info.append({'free': round(float(np.mean(seen)), 3), 'hidden_frames': int(sum(lost))})
    return out, info


def continuity(piece):
    """what the cuts and the pictures can lie about; the seconds are those of the piece already"""
    f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    try:
        node('continuity', piece.path, '--json', f, ok=(0, 1))
        r = json.load(open(f))
    finally:
        os.unlink(f)
    return [find('camera', x['level'], x['code'], x['text'], t=x['clip'], shot=x['shot'], play_t=x['play'], value=x['value']) for x in r]


def judge(piece):
    f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    try:
        node('check', piece.path, '--json', f, ok=(0, 1))
        r = json.load(open(f))
    finally:
        os.unlink(f)
    out, before = [], [sum(s.seconds for s in piece.shots[:i]) for i in range(len(piece.shots))]
    for x in r['findings']:
        i = (x.get('shot') or 1) - 1
        c = x.get('clip')
        # the validator counts the shots one after the other; in the piece a transition lets two of them overlap
        out.append(find('camera', x['level'], x['code'], x['text'], t=None if c is None else piece.shots[i].start + c - before[i], shot=i + 1, play_t=x.get('play'), value=x.get('value')))
    if os.environ.get('GEV2_CONTINUITY') == '1':
        out += continuity(piece)
    if os.environ.get('GEV2_FINAL') == '1':
        out += ball_view(piece)[0]
    info = [{k: s.get(k) for k in ('shot', 'role', 'preset', 'seconds', 'refs', 'speed', 'accel')} | {'smallest_player': min([p['height'] for p in s['players']], default=None), 'ball_inside': (s.get('ball') or {}).get('inside')} for s in r['shots']]
    return out, info
