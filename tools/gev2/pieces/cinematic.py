#!/usr/bin/env python3
"""PROTOTYPE 02 · E2A CINEMATIC 3D: one duel, told like the opening titles of a sports film. Style `cinematic3d`, music cine-08 (140 bpm).

  python3 tools/gev2/pieces/cinematic.py gev2-iso edit.json                  # writes the edit (docs/graphics-engine-v2/EDIT.md)
  python3 tools/gev2/pieces/cinematic.py gev2-iso edit.json --sheet s.jpg    # + contact sheet of the shots in ONE world: PRODUCTION look, half size, 1 s per frame
  python3 tools/gev2/pieces/cinematic.py gev2-hammer edit.json               # first draft for another play (a pass and a corner three)

Shots of gev2-iso. Beat = 0.4286 s; beat 0 = second 3.40 of the music: hits on beats 0, 8, 16, 24, 32, 36, the drop on 6, silence from 26 to 30, impact on 30.5.
 #  beats        what we see                      why                              camera, lens, light                                 text
 1  0 - 8        two burning outlines, shining    who against whom; frame 0 is a   a hand above the floor, walks round the two and     Your defender tells you where to go.
                 floor; the hall goes on (6)      picture already, then it opens   comes closer; gold edge attack, cold edge defence
 2  8 - 12       ball, then the defender's feet   where the answer is              push into the ball (depthPush), then a calm pan     Read his feet.
                                                                                   with a focus pull to both feet: the front one drops
 3  12 - 14      face of the attacker             he has seen it                   past the ear of the defender, point in the eyes      -
 4  14 - 16      face of the defender, eyes down  he watches the ball              past the dark shoulder of the attacker (`flag`)     -
 5  16 - 24      change of direction, 0.30 x      the weight goes the wrong way,   low BESIDE them, 80 degrees off the line to the rim:  Show him the middle. / Go when he leans.
                                                  the gap opens                    both bodies free all the time, leaves with the ball
 6  24 - 26      the first step past the hip,     speed becomes advantage          low beside his path on the free side: lean, stride   -
                 0.47 x                                                            and the defender left behind the hip
 7  26 - 32      the helper comes out of the      the second defender decides;     low behind the shooter, 35 degrees beside the line   Now the help comes. / Rise before he arrives.
                 depth, pull-up; silence until    his hand is late                 to the rim: ball free beside the head, late hand
                 the release (30.5)                                                between him and the glass; focus leaves with the ball
 8  32 - 33.5    net, match cut on the ball       the answer                       under the board, 20 degrees                         -
 9  33.5 - 35.7  highest point, nearly still      remember this picture            low in front of him, both hands in his face, motto  -
 10 35.7 - 39.7  closing on navy                  signature                        -                                                  Read it. Then play it.
Sounds (E2A library, under the music): lamps on (6), push into the ball (8), riser that ends with the release (30.5), shutter of the picture (33.5).
What he does is what the words say (gev2-iso): his front foot is the one on the middle side, the first step goes there, the defender drops and leans that way, the ball changes to the outside,
the helper is the low man of the weak side (X4), and he is 1.5 m away when the ball leaves the hand.
Kept by the generator and the tests: every subtitle at one height (`TEXT`) with the shoes above it, the words of the LED ribbon whole at the key moment of each shot (`lettering`), the shoulder of a
close-up dark (`flag`), one ball place across the cut to the net.

RECIPE for another play (about ten minutes)
 1. python3 tools/gev2/pieces/cinematic.py <play> /tmp/x.json        a duel with a pull-up takes `story_duel`, a drive that ends with a pass and a shot takes `story_pass`:
    gev2-hammer is ready as it is; gev2-rotation comes out whole (17 s) but its help shot stands in the basket support ($CAM check says it): give that shot another place.
    A play without a duel (gev2-spain-dunk: screens and a lob) needs its own `story_*()`: copy the nearest one and give the set-ups other people and other seconds
    (`dark_hall`, `ball_and_feet`, `face`, `read`, `turn`, `drive`, `help_in`, `clash`, `jumper`, `net`, `picture`). `roles()` reads who and when from the play and its intelligence
 2. $CAM previs /tmp/x.json /tmp/x.jpg 34 12 and $CAM check /tmp/x.json (docs CAMERA.md; two seconds, no render): is the story right, is everybody in the picture?
 3. the same command with --sheet /tmp/s.jpg --serve <bundle> [--only 5,7]: real light and lens, 1 s per frame; then tools/gev2/edit_frames.py for the texts
 4. tools/gev2/qc/run.py --spec /tmp/x.json --out dir, exporter --lint, final render with --shutter (see SHUTTER)

Everything is computed: who (intelligence of the play), when (marks, ball events, the moment he is level with the hip), where (bodies of the baked animation). No coordinates of players
anywhere, so the cut survives other bodies and other marks. Lamps move with the camera of the shot (`film()`), as on a set.
"""
import argparse
import json
import math
import os
import pathlib
import subprocess
import sys

import numpy as np

R = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'tools/gev2'))
from anim import Anim  # noqa: E402

FPS, BEAT = 30, 60 / 140
MUSIC, MUSIC_LUFS = {'src': 'music/cinematic/cine-08.mp3', 'from': 3.40, 'fadeIn': 0.02, 'fadeOut': 0.9}, -13.3     # ebur128 of these 17 s
RIM = np.array([0, 1.575, 3.05])
frame = lambda beat: round(beat * BEAT * FPS)   # noqa: E731
TEXT = 0.782     # height of every subtitle (share of the frame): dark floor under the shoes; shots with a text keep the feet above 0.745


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
         'beat': adv['t0'], 'help': hlp['t0'], 'go': m.get('drive.start', adv['t0'] - 0.9), 'turn': m.get('CROSSOVER', m.get('drive.start', adv['t0'] - 0.9))}
    ts = np.arange(r['turn'] + 0.2, r['release'], 1 / 60)                        # level with the hip of his man on the way to the rim: the picture of every drive
    gap = [np.linalg.norm(S.at(r['me'], 'pelvis', t)[:2] - RIM[:2]) - np.linalg.norm(S.at(r['man'], 'pelvis', t)[:2] - RIM[:2]) for t in ts]
    r['hip'] = float(next((t for t, g in zip(ts, gap) if g < 0), r['beat'] + 0.3))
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
    return {'key': 1, 'rim': [1.4, 1.4], 'hall': 0.55, 'ball': 0.15, 'keyFrom': lamp(cam, -az * gold, el), 'rimFrom': [lamp(cam, back * gold, rel), lamp(cam, -back * gold, rel)], **k}


def fit(S, keys, ts, who, m=(0.07, 0.07, 0.10, 0.10), ball=True, calm=0.45, far=1.35, loose=(), aspect=9 / 16):
    """keep whole bodies in the picture: the camera trucks, rises and steps back just enough, never closer than planned. Margins = left, right, top, bottom as shares of the frame.
    The step back is the largest one needed within `calm` seconds, then averaged, so the correction is as calm as the move itself. loose = players whose hands may touch the edge"""
    J = ('head', 'toeL', 'toeR', 'heelL', 'heelR', 'knL', 'knR', 'palmL', 'palmR', 'elL', 'elR')
    N, out = len(keys), []
    D = np.zeros((N, 3))    # truck, rise, factor of the distance
    for i, (pos, look, fov, *_) in enumerate(keys):
        P = [S.at(w, j, ts[i]) + ([0, 0, 0.24] if j == 'head' else 0) for w in who for j in (J[:7] if w in loose else J)] + ([S.at('ball', '', ts[i])] if ball else [])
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
        q[:2] = np.clip(q[:2], [-9.5, -2.2], [9.5, 30])                 # inside the LED boards
        low = max(0.0, 0.24 - q[2])
        out.append((q + [0, 0, low], look + o + [0, 0, low * 0.5], fov, *rest))
    return out


# ------------------------------------------------------------------------------------------------ one shot on the clock of the piece
# the LED ribbon between the decks (Arena.tsx): order and metres of its phrases, 0.022 of a loop per second, five loops round the house, 6.4 to 7.3 m above the floor
LED = [('E2A SPORTS', 5.0), ('MORE THAN A GAME', 6.5), ('E2A BASKETBALL', 6.9), ('MORE THAN A GAME', 6.5)]


def lettering(views):
    """`boards` of a shot: seconds added to the clock of the LED ribbon, so that no word is cut by the edge of the picture at the moments that matter and the name of the house is whole.
    views: [(camera key, clip second)], the first one counts double"""
    hx, hy, r = 11.2 + 11.07, 19.4 + 11.07, 6 + 11.07
    P = np.array([(cx + math.cos(a) * r, cy + 14 + math.sin(a) * r, 7.23) for cx, cy, a0 in ((hx - r, hy - r, 0), (r - hx, hy - r, 90), (r - hx, r - hy, 180), (hx - r, r - hy, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 15))])
    P = np.vstack([P, P[:1]])
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, way[-1], 1500)
    Q, loop = np.stack([np.interp(q, way, P[:, j]) for j in range(3)], 1), way[-1] / 5
    see = []
    for (pos, look, fov, *_), t in views:            # place of every point of the ribbon in the picture, 0 to 1 from left to right
        f = unit(np.asarray(look, float) - pos)
        side = unit(np.cross(f, [0, 0, 1]))
        z = (Q - pos) @ f
        see.append((np.where(z > 0.5, 0.5 + ((Q - pos) @ side) / np.maximum(z, 0.5) / (2 * math.tan(math.radians(fov) / 2) * 9 / 16), np.nan), t))
    best = (1e9, 0.0)
    for b in np.arange(0, 1 / 0.022, 0.25):
        cost = 0.0
        for j, (X, t) in enumerate(see):
            name = 0.0
            for i, (phrase, m) in enumerate(LED):
                for k in range(-1, 7):
                    c = loop * ((t + b) * 0.022 - (i + 0.5) / 4 + k)          # metres along the ribbon; the text reads against them
                    if not m < c < way[-1] - m:
                        continue
                    for w in phrase.split(' '):
                        a = phrase.index(w) / len(phrase)
                        e = np.interp([c + m * (0.5 - a), c + m * (0.5 - a - len(w) / len(phrase))], q, X)
                        if np.isnan(e).any() or abs(e[1] - e[0]) > 1.5:
                            continue
                        lo, hi = min(e), max(e)
                        inside = max(0.0, min(hi, 0.985) - max(lo, 0.015)) / (hi - lo)
                        cost += (2 if j == 0 else 1) * 4 * inside * (1 - inside)
                        if len(w) > 5 and inside > 0.999:
                            name = 1.0
            cost += (2 if j == 0 else 1) * 0.6 * (1 - name)
        if cost < best[0] - 1e-9:
            best = cost, float(b)
    return best[1]


class Shot:
    """times are BEATS of the piece. time: [(beat, play second)], cam(p, t) -> (position, look, fov[, roll]) with p = seconds since the cut and t = play second,
    focus(p, t) -> (point, aperture, range), house: [(beat, {...})], into: (transition, frames, args) from the shot before,
    sound: [(id in the E2A library, beat, dB against the music)]"""

    def __init__(s, name, a, b, time, cam, focus, house, why, who, part=None, role='hero', allow=(), text=(), fit=None, into=None, sound=(), words=(), **spec):
        s.name, s.a, s.b, s.time, s.cam, s.focus, s.house, s.why, s.who, s.part, s.role, s.allow, s.text, s.fit, s.into, s.sound, s.spec = name, a, b, time, cam, focus, house, why, who, part, role, list(allow), list(text), fit, into, list(sound), spec
        s.words = words      # seconds after the cut at which the words of the LED ribbon have to stand whole in the picture (`lettering`)
        s.pre = s.post = 0   # frames that a transition borrows before and after
        s.since = 0.0        # seconds after the cut from which the people of `who` matter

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
        if s.words:
            s.spec['boards'] = lettering([(s.keys[max(0, min(s.n - 1, round((w + head) * FPS)))], w + head) for w in s.words])
        ess = [{'ids': list(s.who), **({'part': s.part} if s.part else {}), 't0': round(time_at(s.K, s.since + head) if s.since else s.K[0][1], 3), 't1': round(s.K[-1][1], 3)}] if s.who else []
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


def duel(S, a, b, t0, side, ob=(44, 26), d=(4.1, 3.7), h=0.16, z=0.97, fov=37, push=3.6):
    """two players face to face, a hand above the floor; the camera walks round them and comes closer. ob = degrees from square towards the back of a (from, to): the more, the closer both
    fit into a portrait frame and the freer the ball between them"""
    u, n = side_of(S, a, b, t0, side)

    def cam(p, t):
        q = ease(p / push)
        m, w = (S.avg(a, 'pelvis', t, 1.0) + S.avg(b, 'pelvis', t, 1.0))[:2] / 2, math.radians(ob[0] + (ob[1] - ob[0]) * q)
        return np.array([*(m + (n * math.cos(w) - u * math.sin(w)) * (d[0] + (d[1] - d[0]) * q)), h]) + hand(p, 0.35), np.array([*m, z]), fov
    return cam


def on_body(S, who, up=0.35, w=0.2, aperture=0.11, rng=0.5):
    """focus on a player as a whole"""
    return lambda p, t: (S.avg(who, 'pelvis', t, w) + [0, 0, up], aperture, rng)


def on_eyes(S, who, aperture=0.13, rng=0.10):
    return lambda p, t: (S.at(who, 'head', t) + HEAD, aperture, rng)


def pull(a, b, at, dur=0.42, aperture=0.13, rng=(0.08, 0.18)):
    """focus pull from one point to another: a, b = functions of the play second, at = seconds after the cut"""
    def f(p, t):
        u = ease((p - at) / dur)
        return mix(a(t), b(t), u), aperture, rng[0] + (rng[1] - rng[0]) * u
    return f


def dark_hall(S, a, b, beats, time, side, on=6, **k):
    """two outlines and a shining floor from the FIRST frame (a phone at half brightness must show them); the hall goes on with the drop, the iris is still open for a moment"""
    c, b0 = duel(S, a, b, time[0][1] + 0.27, side), beats[0]
    L = lambda back=132, **q: film(c(1.5, time[0][1] + 0.37), gold=-1, back=back, rel=26, **q)   # noqa: E731
    dark = dict(key=0, ball=0.10)
    house = [(b0, L(**dark, hall=0.20, rim=[3.8, 3.6], ev=0.35)), (b0 + 1.5, L(**dark, hall=0.10, rim=[2.9, 2.9])), (b0 + on - 0.6, L(**dark, hall=0.10, rim=[2.9, 2.9])), (b0 + on - 0.08, L(**dark, hall=0.12, rim=[3.2, 3.4])),
             (b0 + on + 0.08, L(key=1, rim=[1.8, 1.8], hall=0.6, ev=0.9)), (b0 + on + 1.9, L(key=1, rim=[1.5, 1.5], hall=0.7, ev=0))]
    return Shot('dark hall', *beats, time, c, on_body(S, a, 0.4, 0.5, 0.10, 0.7), house, 'two players, one ball: who against whom', [a, b], role='intro', allow=['size'], fit={'m': (0.02, 0.02, 0.10, 0.12), 'far': 1.6}, words=(0, 0.3, on * BEAT + 0.2, on * BEAT + 0.7), **k)


def free_place(S, man, side, t0, t1, ds=(1.45, 1.6, 1.75, 1.9, 2.05)):
    """where a low camera stands behind the ball so that BOTH feet of a player are free: the legs of the others may not stand in the way at the end (t1), the ball
    must be free at the start (t0), the way from one to the other is as short as possible, and the camera stays on its side of the pair (side = a point on that side)"""
    b, f = S.avg('ball', '', t0, 0.3)[:2], S.avg(man, 'feet', t1, 0.2)[:2]
    near = min((w for w in S.A.players if w != man), key=lambda w: np.linalg.norm(S.at(w, 'pelvis', t0)[:2] - b))
    o = S.avg(near, 'pelvis', t0)[:2]
    u = unit(S.avg(man, 'pelvis', t0)[:2] - o)
    n = np.array([u[1], -u[0]]) * (1 if np.dot(np.asarray(side[:2]) - o, [u[1], -u[0]]) >= 0 else -1)
    close = [w for w in S.A.players if w != man and np.linalg.norm(S.at(w, 'pelvis', t1)[:2] - f) < 2.6]
    parts = [('an' + q, 0.08) for q in 'LR'] + [('kn' + q, 0.09) for q in 'LR'] + [('toe' + q, 0.05) for q in 'LR']
    legs = lambda t: (np.array([S.at(w, j, t)[:2] for w in close for j, _ in parts]), np.array([r for _ in close for _, r in parts]))   # noqa: E731
    w = np.radians(np.arange(0, 360, 4))
    C = np.concatenate([b + d * np.stack([np.cos(w), np.sin(w)], 1) for d in ds])                                    # the candidates
    far = np.repeat(ds, len(w))

    def free(P, r, t):
        """for every candidate: angle between a point of radius r and the nearest leg in front of it, in degrees"""
        X, R_ = legs(t)
        v, x = P[:2] - C, X[None] - C[:, None]
        D, L = np.linalg.norm(v, axis=1), np.linalg.norm(x, axis=2)
        dot = (x * v[:, None]).sum(2)
        a = np.degrees(np.arccos(np.clip(dot / L / D[:, None], -1, 1)) - R_ / L - r / D[:, None])
        return np.where((L < D[:, None]) & (dot > 0), a, 9.0).min(1)

    cosine = lambda p, q: ((p - C) * (q - C)).sum(1) / np.linalg.norm(p - C, axis=1) / np.linalg.norm(q - C, axis=1)   # noqa: E731
    pan = np.degrees(np.arccos(np.clip(cosine(b, f), -1, 1)))
    feet = np.min([free(S.at(man, 'an' + q, t), 0.05, t) for q in 'LR' for t in np.linspace(t1 - 0.12, t1, 3)], 0)
    ball = np.min([free(S.at('ball', '', t), 0.12, t) for t in np.linspace(t0, t0 + 0.12, 3)], 0)
    score = 1.2 * np.minimum(feet, 2.5) + 0.5 * np.minimum(ball, 3) - 0.16 * pan - 3 * (far - 1.45)
    score[((C - o) @ n < 0.6) | (np.linalg.norm(C - f, axis=1) < far)] = -99
    return C[int(np.argmax(score))]


def ball_and_feet(S, man, side, beats, time, at=0.38, dur=1.0, fov=(37, 45), **k):
    """detail from behind the ball; the focus goes from the ball to BOTH feet of the defender and the camera goes with it: from the ball in the left third to the stance in the middle"""
    c0 = free_place(S, man, side, time[0][1] + 0.05, time[-1][1])
    way = lambda q: math.atan2(q[1] - c0[1], q[0] - c0[0])   # noqa: E731
    both = lambda t: sum(S.avg(man, j, t, 0.4) for j in ('anL', 'anR', 'toeL', 'toeR')) / 4   # noqa: E731
    reach = max(abs(way(S.at(man, j + q, t)) - way(both(t))) for j in ('toe', 'heel') for q in 'LR' for t in (time[-1][1] - 0.1, time[-1][1]))
    fov = fov[0], max(fov[1], math.degrees(2 * math.atan(math.tan(1.22 * reach) * 16 / 9)))       # a wide stance needs a wider lens

    def cam(p, t):
        u, f = ease((p - at) / dur), both(t)
        b = way(S.avg('ball', '', t, 0.5))
        turn_ = (way(f) - b + math.pi) % (2 * math.pi) - math.pi
        w, D = b + turn_ * (0.22 + 0.86 * u), float(np.linalg.norm(f[:2] - c0))
        v = np.array([math.cos(w), math.sin(w)])
        pos = np.array([*(c0 + v * 0.10 * ease(p / 1.7)), 0.46])
        return pos + hand(p, 0.5, 1), np.array([*(c0 + v * D), 0.46 - 0.17 * u]), fov[0] + (fov[1] - fov[0]) * u
    c = cam(0.8, time[0][1] + 0.22)
    s = Shot('ball and feet', *beats, time, cam, pull(lambda t: S.at('ball', '', t), lambda t: S.at(man, 'feet', t), at + 0.22, 0.5, rng=(0.08, 0.36)), [(beats[0], film(c, gold=-1, az=105, hall=0.5, rim=[1.5, 1.6]))],
             'the answer is on the floor: his feet', [man], part='feet', role='detail', allow=['angle', 'size'], **k)
    s.since = at + 0.85 * dur     # the feet matter from the moment the camera is there
    return s


def face(S, of, over, side, beats, time, name, why, back=0.90, off=0.62, fov=24, look_dx=0.05, z=1.5, drop=0.13, push=0.10, az=-50, el=28, body=0.8, rim=(1.4, 1.4), **k):
    """a face over the shoulder of the other one. side = a point on the side of the line where the camera stays.
    The shoulder in the foreground is dark (`flag`): everything nearer than it, never the face"""
    def cam(p, t):
        h, d = S.avg(of, 'head', t, 0.4) + HEAD, S.avg(over, 'head', t, 0.4) + HEAD
        a, n = unit((d - h)[:2]), side_of(S, of, over, t, side)[1]
        pos = np.array([*(d[:2] + a * (back - ease(p / 0.95) * push) + n * off), z]) + hand(p, 0.45, 2)
        return pos, np.array([*(h[:2] + a * 0.1 + n * look_dx), h[2] - drop]), fov
    face_, near = [], []
    for u in np.linspace(0, 1, 5):                   # metres from the lens along the view: the face, and what of the other one is in the picture
        t = time[0][1] + (time[-1][1] - time[0][1]) * u
        pos, look, _ = cam(u * (beats[1] - beats[0]) * BEAT, t)
        f = unit(look - pos)
        r_ = unit(np.cross(f, [0, 0, 1]))
        face_.append((S.at(of, 'head', t) + HEAD - pos) @ f)
        near += [v @ f for v in (S.at(over, j, t) - pos for j in ('head', 'shL', 'shR')) if abs(v @ r_) < 0.45 * max(0.1, v @ f)]
    flag = round(float(min(min(face_) - 0.12, max([min(face_) - 0.30, *(q + 0.15 for q in near)]))), 3)
    return Shot(name, *beats, time, cam, on_eyes(S, of), [(beats[0], film(cam(0.4, time[0][1] + 0.1), gold=-1, az=az, el=el, hall=0.6, body=body, rim=list(rim), eyes=1, flag=flag))], why, [], role='detail', allow=['angle', 'line'], words=(0.4, 0.15, 0.7), **k)      # no `essential`: the validator knows no part smaller than the upper body


def turn(S, me, man, at, beats, time, yaw=(117, 101), D=(4.3, 4.8), fov=36, **k):
    """change of direction, whole bodies, camera beside the defender at knee height; it goes with the ball. at = play second of the turn"""
    def cam(p, t):
        q = ease((t - at + 0.10) / 0.80)
        m = mix(S.avg(me, 'pelvis', t, 0.7), S.avg(man, 'pelvis', t, 0.7), 0.5)[:2]
        w, d = math.radians(yaw[0] + (yaw[1] - yaw[0]) * q), D[0] + (D[1] - D[0]) * q
        return np.array([m[0] - math.sin(w) * d, m[1] + math.cos(w) * d, 0.42]) + hand(p, 0.7, 3), np.array([*m, 0.90]), fov
    c = cam(1.7, at + 0.25)
    return Shot('change of direction', *beats, time, cam, on_body(S, me, 0.35, 0.5, 0.11, 0.75), [(beats[0], film(c, gold=-1, az=100, el=38, rim=[1.5, 1.7], body=1.15))],
                'he leans to the middle, the ball goes the other way', [me, man], role='action', allow=['line'], fit={'m': (0.05, 0.05, 0.14, 0.16)}, **k)


def read(S, me, man, at, beats, time, off=0.0, D=3.9, h=0.42, z=0.86, fov=38, share=(0.50, 0.70), **k):
    """the first step as the ball handler feels it: low behind him on his line to the rim (off = degrees beside it), the feet and the chest of the defender open to us, the rim in the gap that opens.
    Straight behind him his back covers the defender while he crosses in front of him (three jurors did not see the lean): 80 degrees beside the line both bodies are free, 0.99 of the defender on average.
    at = play second of the change of direction; then the camera leaves with the ball"""
    w = lambda t, s_: mix(S.avg(man, 'pelvis', t, 0.6), S.avg(me, 'pelvis', t, 0.6), s_)[:2]   # noqa: E731
    f = unit(RIM[:2] - w(at, 0.5))
    a = math.radians(off)
    f = np.array([f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a)])

    def cam(p, t):
        m = w(t, share[0] + (share[1] - share[0]) * ease((t - at) / 0.5))
        return np.array([*(m - f * D), h]) + hand(p, 0.7, 3), np.array([*m, z]), fov
    return Shot('the read', *beats, time, cam, on_body(S, man, 0.35, 0.5, 0.10, 1.1), [(beats[0], film(cam(1.7, at + 0.2), gold=-1, az=100, el=38, rim=[1.5, 1.7], body=1.15))],
                'he leans to the middle, the ball goes the other way: the gap opens', [me, man], role='action', allow=['line', 'angle'], fit={'m': (0.05, 0.05, 0.12, 0.255), 'loose': [man], 'calm': 0.35, 'far': 1.6},
                words=[(beats[1] - beats[0]) * BEAT * x for x in (0.72, 0.2, 0.45, 0.95)], **k)


def drive(S, me, beats, time, out=None, man=None, ahead=75, lead=0.22, along=0.80, D=4.15, h=0.86, z=0.92, fov=37, **k):
    """past the hip of his man. With man: low beside them on the free side, `ahead` degrees off his path (75 shows lean and stride; 40 and 58 looked like walking and brought the legs of others
    into the picture); lead = metres that the camera gains on him, room for the step.
    With out (unit vector from him to the camera): beside him at hip height, room in front of him, the hall flies past"""
    v = unit((S.avg(me, 'pelvis', time[-1][1], 0.4) - S.avg(me, 'pelvis', time[0][1], 0.4))[:2])
    if man:
        n = np.array([v[1], -v[0]])
        mid = time[len(time) // 2][1]
        n = n * (1 if np.dot(S.avg(me, 'pelvis', mid)[:2] - S.avg(man, 'pelvis', mid)[:2], n) >= 0 else -1)      # the free side: away from the defender
        out, D, h, along, a = v * math.cos(math.radians(ahead)) + n * math.sin(math.radians(ahead)), 3.5, 0.40, 0.0, math.radians(ahead)
    else:
        out = np.asarray(out, float)
        v = unit(v - out * np.dot(v, out))

    def cam(p, t):
        o = S.avg(me, 'pelvis', t, 0.6)
        if man:
            m = mix(o, S.avg(man, 'pelvis', t, 0.6), 0.3)[:2] + v * lead * ease(p / ((beats[1] - beats[0]) * BEAT))
            return np.array([*(m + out * (D - 0.2 * p)), h]) + hand(p, 1.3, 4), np.array([*m, z]), fov
        return np.array([*(o[:2] + out * (D - 0.3 * p) - v * along), h]) + hand(p, 1.5, 4), np.array([*(o[:2] - out * 0.7 + v * 0.62), z]), fov
    c = cam(0.4, (time[0][1] + time[-1][1]) / 2)
    s = Shot('drive', *beats, time, cam, on_body(S, me, 0.3, 0.2, 0.11, 0.45), [(beats[0], film(c, gold=-1, az=100, rim=[1.7, 1.8], body=1.1))],
             'one hard dribble past his hip', [me], role='action', allow=['angle', 'speed', 'line'], fit={'m': (0.05, 0.03, 0.12, 0.14), 'who': [me, man], 'loose': [man], 'far': 1.6} if man else {'m': (0.10, 0.12, 0.14, 0.14)},
             words=[(beats[1] - beats[0]) * BEAT * x for x in (0.95, 0.7, 0.4)], **k)
    s.stand = c[0]
    return s


def help_in(S, helper, me, beats, time, near, back=2.35, off=0.98, z=0.84, **k):
    """behind the helper: he steps into the picture and closes the lane; the attacker stays free and sharp. near = a point on the side of the line where the camera stays;
    it takes the other side when somebody else stands there"""
    def line(t):
        x, o = S.avg(helper, 'pelvis', t, 1.1), S.avg(me, 'pelvis', t, 0.6)
        a = unit((x - o)[:2])
        return x, o, a, np.array([a[1], -a[0]])
    _, o0, _, n0 = line(time[0][1])
    sign = 1 if np.dot(n0, np.asarray(near[:2]) - o0[:2]) > 0 else -1            # decided once: a camera does not change sides during a shot

    def place(t, side):
        x, o, a, n = line(t)
        return x, o, n * side * sign, x[:2] + a * back + n * side * sign * off
    ts = np.linspace(time[0][1], time[-1][1], 6)
    room = lambda side: min(np.linalg.norm(S.at(w, 'pelvis', t)[:2] - place(t, side)[3]) for t in ts for w in S.A.players if w not in (helper, me))   # noqa: E731
    side = 1 if room(1) > 1.0 or room(1) >= room(-1) else -1

    def cam(p, t):
        x, o, n, q = place(t, side)
        return np.array([*q, 1.30]) + hand(p, 1.0, 5), np.array([*(o[:2] * 0.70 + x[:2] * 0.30 + n * 0.20), z]), 35
    c = cam(0.4, (time[0][1] + time[-1][1]) / 2)
    return Shot('help', *beats, time, cam, on_body(S, me, 0.35, 0.2, 0.13, 0.35), [(beats[0], film(c, gold=-side, az=100, rim=[1.6, 2.0], hall=0.45, body=1.2))],
                'the low man leaves his player: the second defender decides', [me], role='hero', allow=['angle', 'line'], **k)


def jumper(S, me, rel, beats, time, hit, swing=(-14, -9), D=(4.75, 4.30), fov=39, z=1.20, aim=-0.10, tilt=0.54, helper=None, **k):
    """low behind the shooter, rim in the picture; the light opens with the release. hit = beat of the release. swing = degrees beside the line to the rim: 30 and more frees the ball
    beside the head and shows the space between him and the next defender. helper: he comes out of the depth first, the focus goes from him to the shooter"""
    o1 = S.at(me, 'pelvis', rel)
    g = math.atan2(*(RIM[:2] - o1[:2]))             # direction to the rim, clockwise from +y

    def cam(p, t):
        o = S.avg(me, 'pelvis', min(t, rel), 0.5) if helper else o1
        q, up = ease(p / 1.9), ease((t - rel + 0.40) / 0.42)
        w, d = g + math.radians(swing[0] + (swing[1] - swing[0]) * q), D[0] + (D[1] - D[0]) * q
        f, n = np.array([math.sin(w), math.cos(w)]), np.array([math.cos(w), -math.sin(w)])
        return np.array([*(o[:2] - f * d), 0.32 + 0.10 * q]) + hand(p, 0.6, 6) + kick(p, (hit - beats[0]) * BEAT, 0.5), np.array([*(o[:2] + f * 0.5 + n * aim), z + tilt * up]), fov
    c = cam(1.0, rel)
    F = lambda **q: film(c, gold=-1, az=105, el=36, **q)   # noqa: E731
    body = on_body(S, me, 0.4, 0.2, 0.10, 0.8)
    deep = lambda p: 1 - ease((p - 0.75) / 0.5) if helper else 0.0   # noqa: E731   (while the helper comes out of the depth both are sharp, then the shooter alone)
    lens = lambda p, t: (mix(body(p, t)[0], S.at('ball', '', t), ease((t - rel - 0.06) / 0.30)), 0.10 - 0.045 * deep(p), 0.8 + 2.6 * deep(p))   # noqa: E731   (the focus leaves with the ball)
    return Shot('jump shot', *beats, time, cam, lens,
                [(beats[0], F(rim=[1.5, 1.7], hall=0.42) if not helper else F(rim=[2.0, 2.6], hall=0.5, body=1.7)), (hit - 0.1, F(rim=[1.6, 1.8], hall=0.42)), (hit + 0.1, F(rim=[2.2, 2.2], hall=0.6, ev=0.25)), (hit + 1.1, F(rim=[1.6, 1.8], hall=0.5))],
                'up before the second hand is there', [me], role='hero', allow=['angle', 'line', 'flight'], words=[(hit - beats[0]) * BEAT + x for x in (0, -0.3, 0.3)], **k)


def net(S, me, make, rel, beats, **k):
    """the answer: under the board with a long lens, on the side of the shooter; the gold light of the board burns with the make"""
    d = unit(S.at(me, 'pelvis', rel)[:2] - RIM[:2])
    x = -2.34 * d[1] + 0.1 if abs(d[1]) > 0.35 else math.copysign(2.1, d[0])

    def cam(p, t):
        return np.array([RIM[0] + x, RIM[1] + 3.1, 1.25]) + hand(p, 0.6, 7), np.array([0.0, 1.62, 2.93]), 20.5 - 0.8 * p
    return Shot('net', *beats, [(beats[0], make - 0.07), (beats[1], make + 0.26)], cam, lambda p, t: (RIM - [0, 0, 0.2], 0.10, 0.3), [(beats[0], film(cam(0.3, make), gold=1, az=100, rim=[1.6, 1.6]))],
                'the answer', [], role='detail', allow=['angle', 'line', 'flight'], **k)


def picture(S, me, rel, beats, off=32.5, D=4.9, look=0.20, boards=0.0, **k):
    """the highest point of the jump, seen from the rim side, nearly standing still while the camera breathes in and the hands close on him.
    off = degrees beside the line to the rim: 32.5 keeps the scoreboard cube out of the corner of the picture"""
    o = S.at(me, 'pelvis', rel)
    w0 = math.degrees(math.atan2(*(RIM[:2] - o[:2]))) + off
    r = np.array([-math.cos(math.radians(w0)), math.sin(math.radians(w0))])         # to the right in the picture

    def cam(p, t):
        w, d = math.radians(w0 - 2.0 * ease(p / 1.2)), D - 0.18 * p
        return np.array([*(o[:2] + np.array([math.sin(w), math.cos(w)]) * d + r * look), 0.30]) + hand(p, 0.3, 8), np.array([*(o[:2] + r * look), 1.68]), 35
    c = cam(0.5, rel)
    F = lambda **q: film(c, gold=-1, az=80, el=34, rim=[1.8, 1.8], hall=0.5, **q)   # noqa: E731   (one soft flash with the shutter)
    return Shot('the picture', *beats, [(beats[0], rel - 0.034), (beats[1], rel - 0.002)], cam, on_body(S, me, 0.5, 0.1, 0.11, 0.45), [(beats[0], F(ev=0.45)), (beats[0] + 0.9, F())],
                'remember this picture', [me], role='hero', allow=['angle', 'line'], boards=boards, **k)


# ------------------------------------------------------------------------------------------------ the stories
def story_duel(S, r):
    """gev2-iso: one against one, change of direction, help, pull-up"""
    me, man, hp, rel = r['me'], r['man'], r['helper'], r['release']
    side = S.avg('ball', '', 0.3, 0.6)               # the camera stays on the side of the ball hand: ball in front of the body, attack from left to right
    b0 = S.bounce(0.6)                               # second bounce: the ball of shot 2
    return [
        dark_hall(S, me, man, (0, 8), [(0, 0.03), (8, b0 - 0.03)], side, sound=[('impact_hook_sub_b', 6, -8)], text=[(0.6, 7.4, 'Your defender tells you where to go.', 0.215)]),      # the lamps go on; the first words say what to look at
        ball_and_feet(S, man, side, (8, 12), [(8, b0 - 0.02), (12, b0 + 0.40)], into=('depthPush', 12, {'at': 'ball', 'to': 'ball'}), sound=[('whoosh_deep_a', 8, -12)], text=[(9.6, 12.0, 'Read his feet.')]),
        face(S, me, man, side, (12, 14), [(12, b0 + 0.24), (14, b0 + 0.47)], 'attacker', 'he has seen it', az=-75, el=30, body=0.9),
        face(S, man, me, side, (14, 16), [(14, b0 + 0.48), (16, b0 + 0.72)], 'defender', 'he watches the ball', back=0.82, off=0.92, fov=27, look_dx=0.01, z=1.54, drop=0.11, az=-80, el=32, body=1.45, rim=(0.6, 1.2)),
        read(S, me, man, r['turn'], (16, 24), off=80, time=[(16, r['turn'] - 0.56), (18.2, r['turn'] - 0.10), (24, r['turn'] + 0.47)], text=[(16.6, 19.4, 'Show him the middle.'), (20.6, 23.8, 'Go when he leans.')]),
        drive(S, me, (24, 26), [(24, r['hip'] - 0.41), (26, r['hip'] - 0.02)], man=man),
        jumper(S, me, rel, (26, 32), [(26, r['help'] + 0.20), (28, r['help'] + 0.61), (29.3, rel - 0.14), (30.5, rel), (32, rel + 0.66)], 30.5, swing=(-38, -32), D=(3.75, 4.4), fov=45, z=0.78, aim=0.60, tilt=0.50, helper=hp,
               sound=[('riser_2s', 30.5, -14)], text=[(26.0, 28.2, 'Now the help comes.'), (28.4, 31.0, 'Rise before he arrives.')]),
        net(S, me, r['make'], rel, (32, 33.5)),
        picture(S, me, rel, (33.5, 35.7), boards=6.2, sound=[('shutter_a', 33.5, -12)]),                                                 # a photograph is taken; MORE THAN A GAME stands behind him
    ]


def clash(S, a, b, at, beats, time, side, name, why, D=4.3, fov=37, floor=0.14, **k):
    """contact between two bodies (a screen, a box-out), square to them at knee height; the camera shakes once at the contact. floor = free share under the shoes (0.26 with a text)"""
    u, n = side_of(S, a, b, at, side)

    def cam(p, t):
        m = mix(S.avg(a, 'pelvis', t, 0.8), S.avg(b, 'pelvis', t, 0.8), 0.5)[:2]
        return np.array([*(m + n * (D - 0.25 * p) - u * 0.5), 0.45]) + hand(p, 0.8, 9) + kick(p, hit, 0.6), np.array([*m, 1.05]), fov
    q = [(b_, t_) for b_, t_ in time]
    hit = (q[0][0] + (q[-1][0] - q[0][0]) * (at - q[0][1]) / (q[-1][1] - q[0][1]) - beats[0]) * BEAT
    return Shot(name, *beats, time, cam, on_body(S, b, 0.35, 0.3, 0.11, 0.8), [(beats[0], film(cam(0.4, at), gold=-1, az=100, rim=[1.6, 1.9], hall=0.5, body=1.15))], why, [a, b], role='action', allow=['angle', 'line', 'flight', 'contact'],
                fit={'m': (0.05, 0.05, 0.12, floor), 'ball': False}, **k)


def story_pass(S, r):
    """a drive that opens a shot for somebody else (gev2-hammer: hammer screen, corner three). First draft: same beats, same set-ups, other people"""
    me, man, hp, sh, rel = r['me'], r['man'], r['helper'], r['shooter'], r['release']
    side, b0 = S.avg('ball', '', 0.3, 0.6), S.bounce(0.6)
    ps = next(b for b in reversed(S.play['ball']) if b['type'] == 'pass' and b['to'] == sh)
    scr = S.event('screen_impact')
    v = unit((S.avg(me, 'pelvis', r['help'] + 0.4, 0.4) - S.avg(me, 'pelvis', r['beat'], 0.4))[:2])
    dr = drive(S, me, (21, 24), [(21, r['beat'] + 0.10), (24, r['help'] + 0.34)], (v[1], -v[0]), D=3.4, fov=44)     # attack from left to right, inside the boards
    out = [
        dark_hall(S, me, man, (0, 8), [(0, 0.03), (8, b0 - 0.03)], side, sound=[('impact_hook_sub_b', 6, -8)], text=[(0.6, 7.4, 'Your defender tells you where to go.', 0.215)]),      # the lamps go on; the first words say what to look at
        ball_and_feet(S, man, side, (8, 12), [(8, b0 - 0.02), (12, b0 + 0.40)], into=('depthPush', 12, {'at': 'ball', 'to': 'ball'}), sound=[('whoosh_deep_a', 8, -12)], text=[(9.6, 12.0, 'Read his feet.')]),
        face(S, me, man, side, (12, 14), [(12, b0 + 0.02), (14, b0 + 0.25)], 'attacker', 'he has seen it', body=1.3),
        face(S, man, me, side, (14, 16), [(14, b0 + 0.26), (16, b0 + 0.50)], 'defender', 'he watches the ball', back=0.95, off=0.88, fov=31, look_dx=0.03, z=1.60, drop=0.14, az=80, body=1.25),
        read(S, me, man, r['go'] + 0.3, (16, 21), [(16, r['go'] - 0.10), (18, r['go'] + 0.25), (21, r['beat'] - 0.15)], text=[(17, 20.8, 'Beat the first man.')]),
        dr,
        help_in(S, hp, me, (24, 26), [(24, r['help'] + 0.55), (26, r['help'] + 1.05)], dr.stand, text=[(23.75, 26, 'Now the help comes.')]),
    ]
    if scr:
        a, b, at = scr['players'][0], scr['players'][1], scr['t0']
        up = S.avg(b, 'pelvis', at) + [0, 3, 0]      # from half court: the pass crosses the picture behind the screen, towards the shooter of the next shot
        out.append(clash(S, a, b, at, (26, 28), [(26, at - 0.04), (28, at + 0.28)], up, 'screen', 'the shooter\'s man runs into the screen while the pass is in the air', floor=0.30, text=[(26.2, 28.4, 'Screen his man.')]))
    k = 1 if S.at(sh, 'pelvis', rel)[0] > 0 else -1  # corner on the right or on the left
    b1, t1 = (28, ps['t1'] + 0.02) if scr else (26, ps['t1'] - 0.35)            # no screen in the play: the pass arrives in this shot
    out += [
        jumper(S, sh, rel, (b1, 32), [(b1, t1), (30.5, rel), (32, rel + 0.33)], 30.5, sound=[('riser_2s', 30.5, -14)], swing=(-52 * k, -48 * k), D=(4.0, 4.2), fov=46, z=0.66, aim=0.42 * k, tilt=0.42, text=[(28.8, 31.6, 'The corner is open.')]),
        net(S, sh, r['make'], rel, (32, 33.5)),
        picture(S, sh, rel, (33.5, 35.7), off=48 * k, sound=[('shutter_a', 33.5, -12)]),
    ]
    return out


def sounds(shots):
    """stems of the E2A sound library on the beat they belong to (onset, peak or end of the sound), level against the loudness of the music"""
    L, out = json.load(open(R / 'template/public/sfx/e2a/library.json')), []
    L = {x['id']: x for x in (L.get('sounds') or L.get('assets') or [y for v in L.values() if isinstance(v, list) for y in v]) if isinstance(x, dict) and 'id' in x}
    for name, beat, db in [e for s in shots for e in s.sound]:
        x = L[name]
        off = {'onset': 0.0, 'peak': x['measured']['peak_at_s'], 'end': x['duration_s']}[x['default_anchor']]
        out.append({'src': f'sfx/e2a/{x["file"]}', 'at': round(beat * BEAT - off, 3), 'gainDb': round(MUSIC_LUFS + db - x['measured']['k_loud_db'], 1), 'fadeIn': 0.002, 'fadeOut': 0.02})
    return out


# SHUTTER: which pictures gain from a true shutter (tier CINEMATIC_GL, 7-8 s per frame). Measured on the screen at 1080 px: the ball falls 98 px per frame through the net, hands and ball leave with 50 to 160 px after the
# release, legs and ball of the drive move 26 to 85 px. Everything else is slow motion (2 to 13 px) or stands. gev2-iso: 25 + 19 + 20 = 64 pictures, about 8 minutes. (shot, beat from which it matters or None)
SPEED = {'drive': None, 'jump shot': 30.5, 'net': None}


def split(E, i, k):
    """shot i of the edit as two shots that meet at frame k without a visible join: same camera path, clock, light, focus and words on the boards. A tier belongs to a whole shot, so only the second part pays for the shutter"""
    q = E['shots'][i]
    n = round(q['duration'] * FPS)
    k -= k % 2                       # the focus has a key on every second frame
    out = []
    for a, b in ((0, k), (k, n)):
        c = lambda f: round((f - a) / FPS, 4)   # noqa: E731
        out.append({**q, 'duration': (b - a) / FPS, 'time': [[c(f), round(time_at(q['time'], f / FPS), 5)] for f in range(a, b + 1)], 'camera': [{**q['camera'][f], 'at': c(f)} for f in range(a, b + 1)],
                    'focus': [{**x, 'at': c(round(x['at'] * FPS))} for x in q['focus'] if a <= round(x['at'] * FPS) <= b], 'house': [{**house_at(q['house'], f / FPS), 'at': c(f)} for f in range(a, b + 1)],
                    'boards': q.get('boards', 0) + a / FPS})
    out[1]['cam'] = {**q['cam'], 'allow': [*q['cam'].get('allow', []), 'angle', 'size', 'contact']}
    E['shots'][i:i + 1] = out
    for x in E['cuts']:
        x['after'] += x['after'] >= i


STORIES = {'gev2-iso': story_duel, 'gev2-hammer': story_pass}


def piece(S, style='cinematic3d', story=None):
    r = roles(S)
    shots = (story or STORIES.get(S.id, story_duel if r['shooter'] == r['me'] else story_pass))(S, r)
    end = 40
    cuts = []
    for i, s in enumerate(shots):
        if s.into:                                   # (type, frames, args): both shots give half of the frames, so the beat of the cut stays where it is
            typ, n, args = s.into
            shots[i - 1].post, s.pre = n // 2, n - n // 2
            cuts.append({'after': i - 1, 'type': typ, 'frames': n, 'args': args})
    specs = [s.build(S, style) for s in shots]
    a = frame(shots[-1].b)
    specs.append({'anim': f'gev2/anim/{S.id}.anim.json', 'duration': (min(frame(end), 510) - a) / FPS, 'camera': [{'at': 0, 'rig': specs[-1]['camera'][0]['rig']}], 'still': 'navy'})
    cues = {}                                        # by height: whole bodies down to the shoes leave no floor for a text, it stands in the dark above their heads (4th field of a text)
    for b0, b1, t, *y in (x for s in shots for x in s.text):
        cues.setdefault(y[0] if y else TEXT, []).append({'t0': round(frame(b0) / FPS, 3), 't1': round(frame(b1) / FPS, 3), 'text': t})     # whole frames: a text is gone when its shot is cut
    layers = [*({'type': 'subtitles', 'args': {'cues': c, 'y': y}} for y, c in cues.items()), {'type': 'closing', 't0': round(a / FPS, 3), 'args': {'line': 'Read it. Then play it.', 'cover': 0.22, 'pace': 1.5, 'logoAt': -0.2}}]
    return {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'shots': specs, 'cuts': cuts, 'layers': layers, 'audio': [MUSIC, *sounds(shots)]}, shots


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
        d = 0 if k in ('ev', 'ball', 'eyes', 'flag') else 1
        x, y = a.get(k, d), b.get(k, d)
        out[k] = [mix(p, q, u).round(4).tolist() for p, q in zip(x, y)] if isinstance(x, list) else float(mix(x, y, u))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('play'), p.add_argument('out'), p.add_argument('--style', default='cinematic3d'), p.add_argument('--px', type=float), p.add_argument('--tier')
    p.add_argument('--shutter', action='store_true', help='final render: true shutter blur (CINEMATIC_GL, 7-8 s per frame) for the pictures with speed only (SPEED): drive, release, net')
    p.add_argument('--sheet'), p.add_argument('--serve', default='/tmp/gev2/bundle/v2'), p.add_argument('--per', type=int, default=4), p.add_argument('--cols', type=int, default=8), p.add_argument('--only')
    p.add_argument('--at', help='seconds inside every shot'), p.add_argument('--width', type=int, default=2000), p.add_argument('--size', type=int, default=540, help='width of a frame in the sheet; 1080 = final size'), p.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), help='baked bodies, the same folder as in the bundle ($GEV2_ANIM)')
    a = p.parse_args()
    S = Stage(a.play, a.anim)
    E, shots = piece(S, a.style)
    if a.px:
        E['px'] = a.px
    if a.tier:
        E['tier'] = a.tier
    if a.shutter:
        for i in range(len(shots) - 1, -1, -1):
            s = shots[i]
            if s.name in SPEED:
                if SPEED[s.name]:
                    split(E, i, frame(SPEED[s.name]) - s.f0)
                    i += 1
                E['shots'][i]['tier'] = 'CINEMATIC_GL'
        print('true shutter:', sum(round(q['duration'] * FPS) for q in E['shots'] if q.get('tier') == 'CINEMATIC_GL'), 'pictures')
    pathlib.Path(a.out).write_text(json.dumps(E))
    for i, s in enumerate(shots):
        print(f'{i + 1:2d} {s.name:22s} {s.f0 / FPS:6.2f} - {(s.f0 + s.n) / FPS:6.2f} s  play {s.K[0][1]:.2f} - {s.K[-1][1]:.2f}  {(s.K[-1][1] - s.K[0][1]) / (s.n / FPS):.2f} x  {" / ".join(x[2] for x in s.text)}')
    print(f'{a.out}: {(sum(round(q["duration"] * FPS) for q in E["shots"]) - sum(c["frames"] for c in E["cuts"])) / FPS:.2f} s')
    if a.sheet:
        sheet(S, E, shots, a.sheet, a.serve, a.per, a.cols, [int(x) for x in a.only.split(',')] if a.only else None, a.width, (a.size, a.size * 16 // 9), at=[float(x) for x in a.at.split(',')] if a.at else None)


if __name__ == '__main__':
    main()
