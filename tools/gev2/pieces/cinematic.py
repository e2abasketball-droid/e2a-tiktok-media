#!/usr/bin/env python3
"""PROTOTYPE 02 · E2A CINEMATIC 3D: one duel, told like the opening titles of a sports film. Style `cinematic3d`, music cine-08 (140 bpm).

  python3 tools/gev2/pieces/cinematic.py gev2-iso edit.json                  # writes the edit (docs/graphics-engine-v2/EDIT.md)
  python3 tools/gev2/pieces/cinematic.py gev2-iso edit.json --sheet s.jpg    # + contact sheet of the shots in ONE world: PRODUCTION look, half size, 1 s per frame
  python3 tools/gev2/pieces/cinematic.py gev2-hammer edit.json               # first draft for another play (a pass and a corner three)

Shots of gev2-iso. Beat = 0.4286 s; beat 0 = second 3.40 of the music: hits on beats 0, 8, 16, 24, 32, the drop on 6, silence from 26 to 30, impact on 30.5.
 #  beats      what we see                      why                              camera, lens                                     text
 1  0 - 8      dark hall, two outlines,         who against whom; the hall goes  a hand above the floor, square to the two,       -
               lights on at beat 6              on with the drop                 slow push, gold light behind attack, cold behind defence
 2  8 - 12     ball, then the defender's feet   where the answer is              behind the ball, 30 degrees, focus pull          Read his feet.
 3  12 - 14    face of the attacker             he has seen it                   over the defender's shoulder                     -
 4  14 - 16    face of the defender, eyes down  he watches the ball              over the attacker's shoulder                     -
 5  16 - 24    change of direction, 0.3 x       the weight goes the wrong way    low, beside the defender, goes with the ball     Show him the middle. / Go when he leans.
 6  24 - 26    the drive, 0.75 x                speed                            beside him at hip height                         -
 7  26 - 28    the helper steps in              the second defender decides      over the helper's shoulder                       Now the help comes.
 8  28 - 32    pull-up; silence until release   rise before he arrives           low behind the shooter, rim in the picture       Rise before he arrives.
 9  32 - 33.5  net                              the answer                       under the board, long lens                       -
 10 33.5 - 36  highest point, the picture       remember this                    in front of him, both hands in his face, motto   -
 11 36 - 40    closing on navy                  signature                        -                                                Read it. Then play it.

Everything is computed: who (intelligence of the play), when (marks and ball events), where (bodies of the baked animation). For another play change
`roles()` or write another `story_*()` from the same shots; no coordinates of players anywhere. Lamps move with the camera of the shot (`film()`), as on a set.
"""
import argparse
import json
import math
import pathlib
import subprocess
import sys

import numpy as np

R = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'tools/gev2'))
from anim import Anim  # noqa: E402

FPS, BEAT = 30, 60 / 140
MUSIC = {'src': 'music/cinematic/cine-08.mp3', 'from': 3.40, 'fadeIn': 0.02, 'fadeOut': 0.9}
RIM = np.array([0, 1.575, 3.05])
frame = lambda beat: round(beat * BEAT * FPS)   # noqa: E731


# ------------------------------------------------------------------------------------------------ the play: who, when, where
class Stage:
    def __init__(s, pid, anim_dir='/tmp/gev2/anim'):
        d = R / 'template/tactical/plays'
        s.id, s.play, s.intel = pid, json.load(open(d / f'{pid}.json')), json.load(open(d / f'{pid}.intel.json'))
        s.A, s.J, s.sums, s.marks = Anim.load(f'{anim_dir}/{pid}.anim.json'), {}, {}, s.play['marks']
        s.fps, s.n = s.A.fps, len(s.A.ball.pos)
        s.events = json.load(open(f'{anim_dir}/{pid}.anim.json'))['extra']['ball']['events']

    def points(s, who, joint):
        if who == 'ball':
            return s.A.ball.pos
        s.J.setdefault(who, s.A.joints(who))
        return (s.J[who]['anL'] + s.J[who]['anR']) / 2 if joint == 'feet' else s.J[who][joint]

    def at(s, who, joint, t):
        P = s.points(who, joint)
        f = max(0, min(s.n - 1, t * s.fps))
        i = min(s.n - 2, int(f))
        return P[i] + (P[i + 1] - P[i]) * (f - i)

    def avg(s, who, joint, t, w=0.5):
        """mean over w seconds of the play: a camera with weight. Integral of the path, so it is exact and fast"""
        if (who, joint) not in s.sums:
            P = np.asarray(s.points(who, joint), float)
            s.sums[who, joint] = np.vstack([np.zeros(3), np.cumsum((P[1:] + P[:-1]) / 2, 0)]), P
        C, P = s.sums[who, joint]

        def integral(f):
            if f <= 0:
                return P[0] * f
            if f >= s.n - 1:
                return C[-1] + P[-1] * (f - s.n + 1)
            i = int(f)
            return C[i] + P[i] * (f - i) + (P[i + 1] - P[i]) * (f - i) ** 2 / 2
        a, b = (t - w / 2) * s.fps, (t + w / 2) * s.fps
        return (integral(b) - integral(a)) / (b - a)

    def event(s, kind, who=None):
        return next((e for e in s.intel['events'] if e['type'] == kind and (who is None or who in e['players'])), None)

    def bounce(s, t):
        """first bounce of the ball after t"""
        return next(e['t'] for e in s.events if e['k'] == 'bounce' and e['t'] > t)


def roles(S):
    """who is who, from the play and its intelligence: driver, his man, the helper, the shooter; and the seconds that matter"""
    m, shot = S.marks, next(b for b in S.play['ball'] if b['type'] in ('shot', 'layup'))
    adv, hlp = S.event('advantage'), S.event('help_commit')
    r = {'me': adv['players'][0], 'man': adv['players'][1], 'helper': hlp['players'][0], 'shooter': shot['player'], 'release': shot['t0'], 'make': shot['t1'],
         'beat': adv['t0'], 'help': hlp['t0'], 'go': m['drive.start'], 'turn': m.get('CROSSOVER', m['drive.start'])}
    return r


# ------------------------------------------------------------------------------------------------ camera, lens, light
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) or 1)   # noqa: E731
ease = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, u)))   # noqa: E731
mix = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u   # noqa: E731


def orbit(pos, look, fov, roll=0.0):
    """camera position and look-at point as an orbit key of src/t3d/camera3d.ts"""
    d = np.asarray(pos, float) - np.asarray(look, float)
    L = float(np.linalg.norm(d))
    return {'type': 'orbit', 'target': [round(float(x), 4) for x in look], 'dist': round(L, 4), 'pitch': round(math.degrees(math.acos(d[2] / L)), 4), 'yaw': round(math.degrees(math.atan2(-d[0], d[1])), 4),
            'fov': round(fov, 3), **({'roll': round(roll, 3)} if roll else {})}


def hand(p, k=1.0, seed=0.0):
    """a camera on a shoulder: slow sines without a common period, metres for a subject at 4 m; k 1 = just alive"""
    w = lambda a, b, q: math.sin(a * p + q + seed) + 0.6 * math.sin(b * p + 1.7 * q + 2 * seed)   # noqa: E731
    return np.array([w(1.1, 2.3, 0.4), w(1.3, 2.9, 2.1), 0.8 * w(1.7, 3.1, 4.0)]) * 0.0065 * k


def kick(p, at, k=1.0):
    """one short push through the tripod at a contact or a hit: metres"""
    d = p - at
    return np.zeros(3) if d < 0 else np.array([0.35, 0.2, 1.0]) * 0.022 * k * math.exp(-d / 0.10) * math.sin(d * 46)


def lamp(cam, az, el, r=12):
    """where a lamp stands, seen from the camera of the shot: az 0 = beside the camera, 90 = right, 180 = behind the subject; el = height in degrees"""
    v = unit(np.asarray(cam[1][:2]) - np.asarray(cam[0][:2]))
    right, a, e = np.array([v[1], -v[0]]), math.radians(az), math.radians(el)
    h = -v * math.cos(a) + right * math.sin(a)
    return [round(float(x), 3) for x in (h[0] * math.cos(e) * r, h[1] * math.cos(e) * r, math.sin(e) * r)]


def film(cam, gold=-1, az=100, el=40, back=140, rel=24, **k):
    """light of a shot: key from the far side, two rims from behind. gold = screen side of the gold rim (the attacker's back), cold on the other side.
    The key comes from the cold side unless az < 0. **k: any field of a `house` key (World.ts)"""
    return {'key': 1, 'rim': [1.4, 1.4], 'hall': 0.55, 'keyFrom': lamp(cam, -az * gold, el), 'rimFrom': [lamp(cam, back * gold, rel), lamp(cam, -back * gold, rel)], **k}


def fit(S, keys, ts, who, m=(0.07, 0.07, 0.10, 0.10), ball=True, calm=0.45, far=1.35, aspect=9 / 16):
    """keep whole bodies in the picture: the camera trucks, rises and steps back just enough, never closer than planned. Margins = left, right, top, bottom as shares of the frame.
    The step back is the largest one needed within `calm` seconds, then averaged, so the correction is as calm as the move itself"""
    J = ('head', 'palmL', 'palmR', 'elL', 'elR', 'toeL', 'toeR', 'heelL', 'heelR', 'knL', 'knR')
    N, out = len(keys), []
    D = np.zeros((N, 3))    # truck, rise, factor of the distance
    for i, (pos, look, fov, *_) in enumerate(keys):
        P = [S.at(w, j, ts[i]) + ([0, 0, 0.24] if j == 'head' else 0) for w in who for j in J] + ([S.at('ball', '', ts[i])] if ball else [])
        P = np.array(P)
        pos, look = np.asarray(pos, float), np.asarray(look, float)
        f = unit(look - pos)
        r = unit(np.cross(f, [0, 0, 1]))
        u = np.cross(r, f)
        L, ty = np.linalg.norm(look - pos), math.tan(math.radians(fov) / 2)
        tx, k, dx, dy = ty * aspect, 1.0, 0.0, 0.0
        for _ in range(12):
            q = P - (look - f * L * k + r * dx + u * dy)
            z = q @ f
            x, y = (q @ r) / z / tx, (q @ u) / z / ty
            lo, hi, bo, to = x.min(), x.max(), y.min(), y.max()
            L0, L1, B0, B1 = -1 + 2 * m[0], 1 - 2 * m[1], -1 + 2 * m[3], 1 - 2 * m[2]
            need = max((hi - lo) / (L1 - L0), (to - bo) / (B1 - B0))
            if need > 1.0:
                k = min(far, k * (1 + 0.8 * (need - 1)))
            shift = lambda a, b, A, B: (a + b) / 2 - (A + B) / 2 if b - a > B - A else min(0.0, a - A) + max(0.0, b - B)   # noqa: E731
            Z = L * k
            dx += 0.8 * shift(lo, hi, L0, L1) * tx * Z
            dy += 0.8 * shift(bo, to, B0, B1) * ty * Z
        D[i] = dx, dy, k
    w = max(1, round(calm * FPS))
    pad = lambda a: np.concatenate([np.repeat(a[:1], w, 0), a, np.repeat(a[-1:], w, 0)])   # noqa: E731
    kk = pad(D[:, 2:3])
    D[:, 2] = [kk[i:i + 2 * w + 1].max() for i in range(N)]
    g = np.hanning(2 * w + 3)[1:-1, None]
    E = pad(D)
    D = np.array([(E[i:i + 2 * w + 1] * g).sum(0) / g.sum() for i in range(N)])
    for (pos, look, fov, *rest), (dx, dy, k) in zip(keys, D):
        pos, look = np.asarray(pos, float), np.asarray(look, float)
        f = unit(look - pos)
        r = unit(np.cross(f, [0, 0, 1]))
        u = np.cross(r, f)
        o = r * dx + u * dy
        q = look - f * np.linalg.norm(look - pos) * k + o
        low = max(0.0, 0.24 - q[2])
        out.append((q + [0, 0, low], look + o + [0, 0, low * 0.5], fov, *rest))
    return out


# ------------------------------------------------------------------------------------------------ one shot on the clock of the piece
class Shot:
    """times are BEATS of the piece. time: [(beat, play second)], cam(p, t) -> (position, look, fov[, roll]) with p = seconds since the cut and t = play second,
    focus(p, t) -> (point, aperture, range), house: [(beat, {...})]"""

    def __init__(s, name, a, b, time, cam, focus, house, why, who, part=None, role='hero', allow=(), text=(), fit=None, **spec):
        s.name, s.a, s.b, s.time, s.cam, s.focus, s.house, s.why, s.who, s.part, s.role, s.allow, s.text, s.fit, s.spec = name, a, b, time, cam, focus, house, why, who, part, role, list(allow), list(text), fit, spec
        s.pre = s.post = 0   # frames that a transition borrows before and after

    def build(s, S, style):
        f0, f1 = frame(s.a) - s.pre, frame(s.b) + s.post
        s.f0, s.n = f0, f1 - f0
        sec = lambda beat: (frame(beat) - f0) / FPS if abs(beat - round(beat * 2) / 2) < 1e-9 else beat * BEAT - f0 / FPS   # noqa: E731
        K = [[sec(b), t] for b, t in s.time]
        if K[0][0] > 0:
            v = (K[1][1] - K[0][1]) / (K[1][0] - K[0][0]); K.insert(0, [0.0, K[0][1] - v * K[0][0]])   # noqa: E702
        end = s.n / FPS
        if K[-1][0] < end:
            v = (K[-1][1] - K[-2][1]) / (K[-1][0] - K[-2][0]); K.append([end, K[-1][1] + v * (end - K[-1][0])])   # noqa: E702
        s.K = [[round(max(0, c), 4), round(t, 4)] for c, t in K]
        head = s.pre / FPS
        ts = [time_at(s.K, i / FPS) for i in range(s.n + 1)]
        s.keys = [s.cam(i / FPS - head, t) for i, t in enumerate(ts)]
        if s.fit:
            s.keys = fit(S, s.keys, ts, **{'who': s.who, **s.fit})
        cam = [{'at': round(i / FPS, 4), 'ease': 'linear', 'rig': orbit(*k)} for i, k in enumerate(s.keys)]
        foc = []
        for i in range(0, s.n + 1, 2):
            pt, ap, rg = s.focus(i / FPS - head, time_at(s.K, i / FPS))
            foc.append({'at': round(i / FPS, 4), 'on': [round(float(x), 3) for x in pt], 'aperture': round(ap, 4), 'range': round(rg, 3)})
        s.house_ = [{'at': round(max(0, sec(b)), 4), **h} for b, h in s.house]
        ess = [{'ids': list(s.who), **({'part': s.part} if s.part else {}), 't0': round(s.K[0][1], 3), 't1': round(s.K[-1][1], 3)}] if s.who else []
        return {'anim': f'gev2/anim/{S.id}.anim.json', 'play': S.play, 'style': style, 'duration': s.n / FPS, 'time': s.K, 'camera': cam, 'focus': foc, 'house': s.house_, 'shotClock': 9,
                'cam': {'beat': s.name, 'role': s.role, 'why': s.why, 'essential': ess, **({'allow': s.allow} if s.allow else {})}, **s.spec}


def time_at(K, c):
    """the same monotone cubic as World.ts timeAt"""
    n = len(K)
    if c <= K[0][0]:
        return K[0][1]
    if c >= K[-1][0]:
        return K[-1][1]
    d = [(K[i + 1][1] - K[i][1]) / max(1e-6, K[i + 1][0] - K[i][0]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    i = next(j for j in range(n - 1) if c <= K[j + 1][0])
    h = K[i + 1][0] - K[i][0]
    u = (c - K[i][0]) / h
    return K[i][1] * (2 * u**3 - 3 * u**2 + 1) + m[i] * h * (u**3 - 2 * u**2 + u) + K[i + 1][1] * (3 * u**2 - 2 * u**3) + m[i + 1] * h * (u**3 - u**2)


# ------------------------------------------------------------------------------------------------ the set-ups (every one works for any two players)
HEAD = np.array([0, 0, 0.13])   # the joint is the base of the skull: eyes are a hand higher


def side_of(S, a, b, t, toward):
    """unit vectors: from a to b on the floor, and the side of that line on which `toward` lies"""
    u = unit((S.avg(b, 'pelvis', t) - S.avg(a, 'pelvis', t))[:2])
    n = np.array([u[1], -u[0]])
    return u, n * (1 if np.dot(np.asarray(toward[:2]) - S.avg(a, 'pelvis', t)[:2], n) >= 0 else -1)


def duel(S, a, b, t0, side, d=(5.25, 4.65), h=0.2, z=0.78, fov=34, slide=0.12):
    """square to the line between two players, a hand above the floor; both faces in profile"""
    u, n = side_of(S, a, b, t0, side)

    def cam(p, t):
        q = ease(p / 3.6)
        m = (S.avg(a, 'pelvis', t, 1.0) + S.avg(b, 'pelvis', t, 1.0))[:2] / 2
        D = d[0] + (d[1] - d[0]) * q
        pos = np.array([*(m + n * D + u * slide * (1 - 2 * q)), h]) + hand(p, 0.35)
        return pos, np.array([*(m + u * slide * 0.4 * (1 - 2 * q)), z]), fov
    return cam


def story_duel(S, r):
    """gev2-iso: one against one, change of direction, help, pull-up"""
    me, man, hp = r['me'], r['man'], r['helper']
    P = lambda who, j='pelvis': (lambda t, w=0.5: S.avg(who, j, t, w))   # noqa: E731
    O, X, H = P(me), P(man), P(hp)
    ball_side = S.avg('ball', '', 0.3, 0.6)          # the camera stays on the side of the ball hand: ball in front of the body, attack from left to right
    b0 = S.bounce(0.6)                               # second bounce: the ball of shot 2
    shots = []

    # 1 dark hall
    c1 = duel(S, me, man, 0.3, ball_side)
    L = lambda **k: film(c1(1.5, 0.4), gold=-1, back=146, rel=26, **k)   # noqa: E731
    shots.append(Shot('dark hall', 0, 8, [(0, 0.03), (8, b0 - 0.03)], c1, lambda p, t: ((O(t) + [0, 0, 0.4]), 0.10, 0.7),
                      [(0, L(key=0, rim=[0.5, 0], hall=0.03)), (1.1, L(key=0, rim=[3.4, 0.0], hall=0.03)), (2.9, L(key=0, rim=[3.4, 0.2], hall=0.03)), (4.1, L(key=0, rim=[3.4, 3.2], hall=0.03)),
                       (5.92, L(key=0, rim=[3.4, 3.2], hall=0.04)), (6.08, L(key=1, rim=[1.8, 1.8], hall=0.5, ev=0.85)), (7.9, L(key=1, rim=[1.5, 1.5], hall=0.65, ev=0))],
                      'two players, one ball: who against whom', [me, man], role='intro', fit={'m': (0.045, 0.045, 0.12, 0.16)}))

    # 2 ball, then the feet of the defender: the camera pans with the focus
    def c2(p, t):
        b, f, u = S.avg('ball', '', t, 0.5), S.avg(man, 'feet', t, 0.5), ease((p - 0.62) / 0.6)
        v = unit((f - b)[:2])
        n = np.array([v[1], -v[0]])
        pos = np.array([*(b[:2] - v * (1.55 - 0.10 * ease(p / 1.7)) - n * 0.25), 0.50])
        return pos + hand(p, 0.5, 1), np.array([*(b[:2] + v * 0.6 + n * (0.06 + 0.17 * u)), 0.46 - 0.07 * u]), 31
    k2 = c2(0.8, b0 + 0.2)

    def f2(p, t):
        u = ease((p - 0.70) / 0.42)
        return mix(S.at('ball', '', t), S.at(man, 'feet', t), u), 0.13, 0.08 + 0.10 * u
    shots.append(Shot('ball and feet', 8, 12, [(8, b0 - 0.02), (12, b0 + 0.40)], c2, f2, [(8, film(k2, gold=-1, az=105, hall=0.5, rim=[1.5, 1.6]))],
                      'the answer is on the floor: his feet', [man], part='legs', role='detail', allow=['angle'], text=[(9.6, 12.0, 'Read his feet.')]))

    # 3, 4 two faces, over the shoulders
    def face(of, over, back, off, fov, look_dx=0.08, z=1.5, drop=0.24, push=0.10):
        def cam(p, t):
            h, d = S.avg(of, 'head', t, 0.4) + HEAD, S.avg(over, 'head', t, 0.4) + HEAD
            a = unit((d - h)[:2])
            n = side_of(S, me, man, t, ball_side)[1]
            q = ease(p / 0.95) * push
            pos = np.array([*(d[:2] + a * (back - q) + n * off), z]) + hand(p, 0.45, 2)
            return pos, np.array([*(h[:2] + a * 0.1 + n * look_dx), h[2] - drop]), fov
        return cam
    eyes = lambda who: lambda p, t: (S.at(who, 'head', t) + HEAD, 0.13, 0.10)   # noqa: E731
    c3, c4 = face(me, man, 0.95, 0.62, 30), face(man, me, 1.0, 0.54, 31, look_dx=0.03)
    shots.append(Shot('attacker', 12, 14, [(12, b0 + 0.24), (14, b0 + 0.47)], c3, eyes(me), [(12, film(c3(0.4, b0 + 0.4), gold=-1, az=95, el=34, hall=0.5, body=0.9))], 'he has seen it', [me], part='upper', role='detail', allow=['angle', 'line']))
    shots.append(Shot('defender', 14, 16, [(14, b0 + 0.48), (16, b0 + 0.72)], c4, eyes(man), [(14, film(c4(0.4, b0 + 0.6), gold=-1, az=80, el=36, hall=0.5, body=1.25))], 'he watches the ball', [man], part='upper', role='detail', allow=['angle', 'line']))

    # 5 the change of direction: beside the defender, then with the ball
    t5 = [(16, r['turn'] - 0.56), (18.2, r['turn'] - 0.10), (22, r['turn'] + 0.36), (24, r['beat'] + 0.04)]

    def c5(p, t):
        q = ease((t - r['turn'] - 0.02) / 0.75)
        m = mix(O(t, 0.7), X(t, 0.7), 0.5)[:2]
        w, D = math.radians(136 - 24 * q), 4.3 + 0.5 * q
        return np.array([m[0] - math.sin(w) * D, m[1] + math.cos(w) * D, 0.42]) + hand(p, 0.7, 3), np.array([*m, 0.90]), 36
    k5 = c5(1.7, r['turn'] + 0.25)
    shots.append(Shot('change of direction', 16, 24, t5, c5, lambda p, t: (O(t) + [0, 0, 0.35], 0.11, 0.75), [(16, film(k5, gold=-1, az=100, el=38, rim=[1.5, 1.7], body=1.15))],
                      'he leans to the middle, the ball goes the other way', [me, man], role='action', allow=['line'], fit={'m': (0.05, 0.05, 0.14, 0.16)}, text=[(16.6, 19.4, 'Show him the middle.'), (20.6, 23.8, 'Go when he leans.')]))

    # 6 the drive: beside him at hip height, room in front of him
    def c6(p, t):
        o = O(t, 0.6)
        return np.array([o[0] - 4.15 + 0.3 * p, o[1] + 0.80, 0.86]) + hand(p, 1.5, 4), np.array([o[0] + 0.7, o[1] - 0.62, 0.92]), 37
    k6 = c6(0.4, r['help'])
    shots.append(Shot('drive', 24, 26, [(24, r['beat'] + 0.0), (26, r['help'] + 0.32)], c6, lambda p, t: (O(t, 0.2) + [0, 0, 0.3], 0.11, 0.45), [(24, film(k6, gold=-1, az=100, rim=[1.6, 1.6]))],
                      'one hard dribble past his hip', [me], role='action', allow=['angle', 'speed', 'line'], fit={'m': (0.05, 0.12, 0.14, 0.14)}))

    # 7 behind the helper: he steps into the picture and closes the lane
    def c7(p, t):
        x, o = H(t, 1.1), O(t, 0.6)
        a = unit((x - o)[:2])
        n = np.array([a[1], -a[0]])
        n = n * (1 if np.dot(n, np.asarray(k6[0][:2]) - o[:2]) > 0 else -1)          # same side of the line as the drive: attacker left, helper right
        return np.array([*(x[:2] + a * 2.05 + n * 0.62), 1.32]) + hand(p, 1.0, 5), np.array([*(o[:2] * 0.70 + x[:2] * 0.30 + n * 0.02), 1.12]), 35
    k7 = c7(0.4, r['help'] + 0.4)
    shots.append(Shot('help', 26, 28, [(26, r['help'] + 0.18), (28, r['help'] + 0.66)], c7, lambda p, t: (O(t, 0.2) + [0, 0, 0.35], 0.13, 0.35), [(26, film(k7, gold=-1, az=100, rim=[1.6, 2.0], hall=0.45, body=1.2))],
                      'the low man leaves his player: the second defender decides', [me], role='hero', allow=['angle', 'line'], text=[(25.4, 28.0, 'Now the help comes.')]))

    # 8 pull-up in the silence, released on the impact
    rel = r['release']
    o8 = S.at(me, 'pelvis', rel)
    g = math.atan2(*(RIM[:2] - o8[:2]))              # direction to the rim, clockwise from +y

    def c8(p, t):
        q, up = ease(p / 1.9), ease((t - rel + 0.40) / 0.42)
        w, D = g + math.radians(-14 + 5 * q), 4.75 - 0.45 * q
        f, n = np.array([math.sin(w), math.cos(w)]), np.array([math.cos(w), -math.sin(w)])
        return np.array([*(o8[:2] - f * D), 0.32 + 0.10 * q]) + hand(p, 0.6, 6) + kick(p, 2.5 * BEAT, 0.6), np.array([*(o8[:2] + f * 0.5 - n * 0.10), 1.20 + 0.62 * up]), 39
    k8 = c8(1.0, rel)
    F8 = lambda **k: film(k8, gold=-1, az=105, el=36, **k)   # noqa: E731
    shots.append(Shot('pull-up', 28, 32, [(28, rel - 0.42), (29.3, rel - 0.14), (30.5, rel), (32, rel + 0.62)], c8, lambda p, t: (O(t, 0.2) + [0, 0, 0.4], 0.10, 0.8),
                      [(28, F8(rim=[1.5, 1.7], hall=0.42)), (30.4, F8(rim=[1.6, 1.8], hall=0.42)), (30.6, F8(rim=[2.2, 2.2], hall=0.6, ev=0.25)), (31.6, F8(rim=[1.6, 1.8], hall=0.5))],
                      'up before the second hand is there', [me], role='hero', allow=['angle', 'line'], text=[(28.4, 31.4, 'Rise before he arrives.')]))

    # 9 the net
    def c9(p, t):
        d = unit(o8[:2] - RIM[:2])
        return np.array([RIM[0] - 2.6 * d[1] * 0.9 + 0.2, RIM[1] + 3.1, 1.25]) + hand(p, 0.6, 7) + kick(p, 0.0, 0.5), np.array([0.0, 1.62, 2.93]), 20.5 - 0.8 * p
    k9 = c9(0.3, r['make'])
    shots.append(Shot('net', 32, 33.5, [(32, r['make'] - 0.07), (33.5, r['make'] + 0.26)], c9, lambda p, t: (RIM - [0, 0, 0.2], 0.10, 0.3), [(32, film(k9, gold=1, az=100, rim=[1.6, 1.6]))],
                      'the answer', [], role='detail', allow=['angle', 'line']))

    # 10 the picture that stays
    def c10(p, t):
        w = math.radians(-148 + 3.0 * ease(p / 1.2))
        D = 5.0 - 0.18 * p
        return np.array([o8[0] + 0.3 - math.sin(w) * D, o8[1] - 0.05 + math.cos(w) * D, 0.34]) + hand(p, 0.3, 8), np.array([o8[0] + 0.32, o8[1], 1.66]), 35
    k10 = c10(0.5, rel)
    shots.append(Shot('the picture', 33.5, 36, [(33.5, rel - 0.055), (36, rel - 0.012)], c10, lambda p, t: (O(t, 0.1) + [0, 0, 0.5], 0.11, 0.45), [(33.5, film(k10, gold=1, az=70, el=34, rim=[1.8, 1.8], hall=0.5))],
                      'remember this picture', [me], role='hero', allow=['angle', 'line']))
    return shots


STORIES = {'gev2-iso': story_duel}


def piece(S, style='cinematic3d', story=None):
    r = roles(S)
    shots = (story or STORIES.get(S.id, story_duel))(S, r)
    end = 40
    specs = [s.build(S, style) for s in shots]
    a = frame(shots[-1].b)
    specs.append({'anim': f'gev2/anim/{S.id}.anim.json', 'duration': (min(frame(end), 510) - a) / FPS, 'camera': [{'at': 0, 'rig': specs[-1]['camera'][0]['rig']}], 'still': 'navy'})
    cues = [{'t0': round(b0 * BEAT, 3), 't1': round(b1 * BEAT, 3), 'text': t} for s in shots for b0, b1, t in s.text]
    layers = [{'type': 'subtitles', 'args': {'cues': cues}}, {'type': 'closing', 't0': round(a / FPS + 0.05, 3), 'args': {'line': 'Read it. Then play it.'}}]
    return {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'shots': specs, 'cuts': [], 'layers': layers, 'audio': MUSIC}, shots


# ------------------------------------------------------------------------------------------------ contact sheet: all shots in one world
def sheet(S, E, shots, out, serve, per=4, cols=8, only=None, width=2000, size=(540, 960), tier='PRODUCTION', at=None):
    """frames of all shots with their lens and light in ONE world: 8 s to start, then 1 s per frame. No titles, no closing card"""
    from PIL import Image, ImageDraw, ImageFont
    Q = []
    for i, s in enumerate(shots):
        if only and i + 1 not in only:
            continue
        cs = [min(s.n - 1, round(x * FPS)) for x in at] if at else [round((s.n - 1) * (j + 0.5) / per) for j in range(per)] if per > 1 else [s.n // 2]
        for f in cs:
            Q.append((i, f, f'{i + 1} {s.name} {(s.f0 + f) / FPS:.2f}s t{time_at(s.K, f / FPS):.2f}'))
    spec = {k: v for k, v in E['shots'][0].items() if k not in ('cam', 'duration')}
    foc = lambda sh, c: min(sh['focus'], key=lambda k: abs(k['at'] - c))   # noqa: E731
    spec.update(tier=tier, fps=1, width=size[0], height=size[1], duration=len(Q), time=[], camera=[], focus=[], house=[], shotClock=9)
    for j, (i, f, _) in enumerate(Q):
        sh, c = E['shots'][i], f / FPS
        spec['time'].append([j, time_at(sh['time'], c)])
        spec['camera'].append({**sh['camera'][f], 'at': j})
        spec['focus'].append({**foc(sh, c), 'at': j})
        spec['house'].append({**house_at(sh['house'], c), 'at': j})
    d = pathlib.Path(out).with_suffix('')
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.jp*g'):
        f.unlink()
    (d / 'spec.json').write_text(json.dumps(spec))
    q = subprocess.run([str(R / 'tools/gev2/lock.sh'), 'node', 'scripts/gev2-clip.mjs', str(d / 'spec.json'), f'{d}/', '--serve', serve], cwd=R / 'template', capture_output=True, text=True)
    fs = sorted(d.glob('*.jp*g'))
    if len(fs) < len(Q):
        sys.exit((q.stdout + q.stderr)[-1500:])
    im = [Image.open(f).convert('RGB') for f in fs]
    w = width // cols
    h = round(im[0].height * w / im[0].width)
    P = Image.new('RGB', (w * cols, (h + 20) * -(-len(im) // cols)), '#0B1C3D')
    D, font = ImageDraw.Draw(P), ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
    for j, m in enumerate(im):
        x, y = (j % cols) * w, (j // cols) * (h + 20)
        P.paste(m.resize((w - 3, h), Image.LANCZOS), (x, y + 20))
        D.text((x + 3, y + 3), Q[j][2], font=font, fill='#EBCB83')
    P.save(out, quality=91)
    print(out, len(im), 'frames', [l for l in q.stdout.splitlines() if 's/frame' in l][:1])


def house_at(H, c):
    i = max([j for j, k in enumerate(H) if k['at'] <= c], default=0)
    a, b = H[i], H[min(len(H) - 1, i + 1)]
    u = 0 if a is b else ease((c - a['at']) / max(1e-6, b['at'] - a['at']))
    out = {}
    for k in set(a) | set(b):
        d = 0 if k == 'ev' else 1
        x, y = a.get(k, d), b.get(k, d)
        out[k] = [mix(p, q, u).round(4).tolist() for p, q in zip(x, y)] if isinstance(x, list) else float(mix(x, y, u))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('play'), p.add_argument('out'), p.add_argument('--style', default='cinematic3d'), p.add_argument('--px', type=float), p.add_argument('--tier')
    p.add_argument('--sheet'), p.add_argument('--serve', default='/tmp/gev2/bundle/cine'), p.add_argument('--per', type=int, default=4), p.add_argument('--cols', type=int, default=8), p.add_argument('--only')
    p.add_argument('--at', help='seconds inside every shot'), p.add_argument('--width', type=int, default=2000), p.add_argument('--anim', default='/tmp/gev2/anim')
    a = p.parse_args()
    S = Stage(a.play, a.anim)
    E, shots = piece(S, a.style)
    if a.px:
        E['px'] = a.px
    if a.tier:
        E['tier'] = a.tier
    pathlib.Path(a.out).write_text(json.dumps(E))
    for i, s in enumerate(shots):
        print(f'{i + 1:2d} {s.name:22s} {s.f0 / FPS:6.2f} - {(s.f0 + s.n) / FPS:6.2f} s  play {s.K[0][1]:.2f} - {s.K[-1][1]:.2f}  {(s.K[-1][1] - s.K[0][1]) / (s.n / FPS):.2f} x  {" / ".join(t for *_, t in s.text)}')
    print(f'{a.out}: {sum(round(q["duration"] * FPS) for q in E["shots"]) / FPS:.2f} s')
    if a.sheet:
        sheet(S, E, shots, a.sheet, a.serve, a.per, a.cols, [int(x) for x in a.only.split(',')] if a.only else None, a.width, at=[float(x) for x in a.at.split(',')] if a.at else None)


if __name__ == '__main__':
    main()
