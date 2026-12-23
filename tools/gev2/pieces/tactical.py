#!/usr/bin/env python3
"""E2A TACTICAL PRO: one lesson of about 19 seconds, written from the play and its intelligence.

    python3 tools/gev2/pieces/tactical.py gev2-rotation --out /tmp/gev2/out/tac/rotation.json
    python3 tools/gev2/pieces/tactical.py gev2-zone23   --out /tmp/gev2/out/tac/zone23.json
    cd template && node scripts/gev2-export.mjs /tmp/gev2/out/tac/rotation.json /tmp/gev2/out/tac/rotation.mp4 --preset reel --serve <bundle>

Idea of the piece: the camera goes where the ball goes. It starts on the coach's board, stands behind the attacker, and when the picture
freezes it travels round to the weak side: the viewer finds the open man himself, half a second before the graphic does.
Every number on the screen is measured in the play (feet of the drawn bodies, <play>.intel.json). Nothing here is typed in metres or seconds
when a mark, an event or a beat exists. Another play = one entry in LESSON (three marks and nine short texts).

SHOT TABLE (beats of 0.48 s)
 #  name      beats  what the viewer gets                             why                                camera                              words
 1  question    4    the half court as on a board, spacing once       five and five, one question        aerial, basket up                   the question
 2  act         5    the ball attacks, one defender has to leave      the cause of everything            behind the attacker, drives with him who has to help
 3  freeze      7    time stands still, the camera goes round,        he finds the open man himself,     weak side, open man in front,       the distance
                     then the free floor and the distance             then the picture proves it         rim behind them
 4  pass        5    first pass, first rotation, metres run live      the order of the defence           same place, follows the ball         first rotation
 5  extra       8    second pass, second rotation: the longest way    the answer, and why it is open     behind the shooter, rim ahead       seconds before a hand is there
 6  recap       7    the chain once: 1 help, 2 and 3 rotations        one picture to take home           the board, then nearer to the chain the rule
 7  closing     4    logo                                             the signature                      navy                                MORE THAN A GAME
Shots 2-5 are one take: no cut can lose the direction of the attack.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2'))
from anim import Anim  # noqa: E402

BEATS = {'question': 4, 'act': 5, 'freeze': 7, 'pass': 5, 'extra': 8, 'recap': 7, 'closing': 4}
#: 125 bpm. The quiet part of the track (15.8-18.7) is the frozen picture, its climax (19.2) the first pass, the next phrase (23.04) the ball in the net,
#: its last hit (26.88) the closing card; one bar (21.12-23.04) is played twice so that everything falls into place
MUSIC = {'src': 'music/cinematic/cine-01.mp3', 'beat': 0.48, 'climax': 19.2, 'bar': (21.12, 23.04), 'last': 26.88}
#: what only a person can write: three marks of the play and the words
LESSON = {
    'gev2-rotation': {
        'open': 'start', 'act': 'jab.end', 'freeze': 'KICK',
        'kicker': 'Drive & kick', 'question': ['Who is', 'open?'],
        'act_line': 'The low man has to help.', 'freeze_line': 'His man is alone.',
        'pass_line': 'First rotation gets there.', 'extra_line': 'The second one is late.', 'end_line': 'Shoot on the catch.',
        'recap_line': 'One help. Two rotations.', 'rule': ['Two passes', 'beat one help.']},
    'gev2-zone23': {
        'open': 'start', 'act': 'corner.release', 'freeze': 'FEED',
        'kicker': '2-3 zone', 'question': ['Where is', 'the gap?'],
        'act_line': 'Overload: three on one side.', 'freeze_line': 'Ball in the gap. Who cuts?',
        'pass_line': 'The cutter draws the last man.', 'extra_line': 'One more: the dump-off.', 'end_line': 'Finish strong.',
        'recap_line': 'Overload. Gap. Dump-off.', 'rule': ['Pull the zone.', 'Hit the gap.']},
}
HOOP = (0.0, 1.575, 3.05)
RIM = [[0.23, 1.575, 3.05], [-0.23, 1.575, 3.05]]
BOARD = [[0.9, 1.2, 3.7], [-0.9, 1.2, 3.7], [0.9, 1.2, 2.9], [-0.9, 1.2, 2.9]]
FPS = 30
#: the drawing room of the style with its side walls farther out: the camera looks across the whole floor from the weak side
ROOM = {'kind': 'studio', 'bg': '#0C1426', 'bgTop': '#070C18', 'wall': '#15223F', 'accent': '#8F7534', 'side': 25}


# ------------------------------------------------------------------------------------------------ the play
class Story:
    """who does what, read from the ball events, the marks and the intelligence"""

    def __init__(self, name, anim_dir):
        self.name = name
        self.play = json.load(open(f'{ROOT}/template/tactical/plays/{name}.json'))
        self.intel = json.load(open(f'{ROOT}/template/tactical/plays/{name}.intel.json'))
        self.L = LESSON[name]
        self.anim = Anim.load(f'{anim_dir}/{name}.anim.json')
        self.J = {i: self.anim.joints(i) for i in self.anim.players}
        M = self.M = self.play['marks']
        self.t_open, self.t_act, self.t_key = M[self.L['open']], M[self.L['act']], M[self.L['freeze']]
        B = self.play['ball']
        P = [b for b in B if b['type'] == 'pass']
        self.passes = [b for b in P if b['t0'] >= self.t_key - 0.02]          # from the frozen moment on
        self.shot = next(b for b in B if b['type'] in ('shot', 'layup'))
        # the DRAWN ball decides when it is in: nearest to the middle of the ring after the release
        f0, f1 = self.frame(self.shot['t0']), self.frame(self.shot['t1'] + 0.4)
        self.make = (f0 + int(np.argmin(np.linalg.norm(np.asarray(self.anim.ball.pos)[f0:f1] - HOOP, axis=1)))) / self.anim.fps
        self.handler = next(b['player'] for b in B if b['type'] == 'hold' and b['to'] >= self.t_key - 0.02)
        #: everybody who has the ball between the start of the action and the frozen moment
        self.touch = list(dict.fromkeys(b['player'] for b in B if b['type'] == 'hold' and b['to'] > self.t_act and b['from'] < self.t_key))
        self.first, self.last = self.passes[0], self.passes[-1]
        self.open_man, self.shooter = self.first['to'], self.last['to']
        # the stop of the picture: a breath before the release (hands still on the ball)
        self.t_freeze = self.t_key - 0.02
        self.beaten = self.ev('advantage', t1=self.t_key, last=True)
        self.help = self.ev('help_commit', t1=self.t_key, last=True)
        self.helper = self.help['players'][0] if self.help else self.nearest(self.t_freeze, self.ball(self.t_freeze)[:2], 'X')
        self.near_ball = self.beaten['players'][1] if self.beaten else self.nearest(self.t_act, self.at(self.touch[0], self.t_act), 'X')
        # who guards the first receiver when the picture stops, and who runs to every catch
        self.chasers = [self.chaser(p) for p in self.passes]
        self.space = self.ev('free_space', who=self.open_man, t0=self.t_act, near=self.t_freeze)
        self.window = self.ev('passing_window', who=self.handler, to=self.open_man, near=self.t_freeze)
        self.ready = self.ev('open_shooter', who=self.shooter, near=self.last['t1'])
        #: +1 = the ball is on the side x < 0 (right of the picture seen from half court) when it stops
        self.side = 1 if self.at(self.handler, self.t_freeze)[0] <= self.at(self.open_man, self.t_freeze)[0] else -1

    def ev(self, kind, who=None, to=None, t0=-1.0, t1=99.0, near=None, last=False):
        E = [e for e in self.intel['events'] if e['type'] == kind and e['t1'] > t0 and e['t0'] < t1 and (who is None or e['players'][0] == who) and (to is None or to in e['players'][1:])]
        if near is not None:
            E.sort(key=lambda e: max(e['t0'] - near, near - e['t1'], 0))
        return (E[-1] if last else E[0]) if E else None

    def frame(self, t):
        return min(self.anim.n - 1, max(0, int(round(t * self.anim.fps))))

    def at(self, i, t):
        """where he stands: middle of his feet"""
        f = self.frame(t)
        J = self.J[i]
        return np.mean([J[k][f][:2] for k in ('heelL', 'heelR', 'toeL', 'toeR')], axis=0)

    def ball(self, t):
        return np.array(self.anim.ball.pos[self.frame(t)])

    def body(self, i, t):
        f = self.frame(t)
        J = self.J[i]
        return [J[k][f] for k in ('head', 'heelL', 'heelR', 'toeL', 'toeR', 'palmL', 'palmR') if k in J] + [J['head'][f] + np.array([0, 0, 0.17])]

    def nearest(self, t, p, team, but=()):
        return min((i for i in self.J if i[0] == team and i not in but), key=lambda i: math.dist(self.at(i, t), p))

    def chaser(self, p):
        """the defender who has to get to the receiver: from the measured closeout, otherwise the nearest one at the catch"""
        e = self.ev('closeout', to=p['to'], t0=p['t0'] - 0.1, t1=p['t1'] + 0.3)
        d = e['players'][0] if e else self.nearest(p['t1'], self.at(p['to'], p['t1']), 'X')
        return {'d': d, 'o': p['to'], 't0': e['t0'] if e else p['t0'], 't1': e['t1'] if e else p['t1'] + 0.3, 'm': e['geometry']['distance_m'] if e else round(math.dist(self.at(d, p['t0']), self.at(p['to'], p['t0'])), 2)}


# ------------------------------------------------------------------------------------------------ the camera
def axes(yaw, pitch):
    p, y = math.radians(pitch), math.radians(yaw)
    bx, by = -math.sin(y), math.cos(y)
    f = np.array([-math.sin(p) * bx, -math.sin(p) * by, -math.cos(p)])
    u = np.array([-math.cos(p) * bx, -math.cos(p) * by, math.sin(p)])
    return f, u, np.cross(f, u)


def fit(P, yaw, pitch, fov, safe=(0.05, 0.05, 0.12, 0.2), rest=0.5, rad=0.1, asp=9 / 16):
    """nearest camera with this view that keeps all points inside the safe area (left, right, top, bottom); closed form.
    rest = where the group sits when there is room left: 0 = high in the picture, 1 = low"""
    f, u, r = axes(yaw, pitch)
    T = math.tan(math.radians(fov) / 2)
    sl, sr, st, sb = safe
    kR, kL, kT, kB = (1 - 2 * sr) * T * asp, (2 * sl - 1) * T * asp, (1 - 2 * st) * T, (2 * sb - 1) * T
    P = np.array(P, float)
    a, h, d = P @ r, P @ u, P @ f
    A, B = (a - kR * d + rad * math.hypot(1, kR)).max(), (a - kL * d - rad * math.hypot(1, kL)).min()
    C, E = (h - kT * d + rad * math.hypot(1, kT)).max(), (h - kB * d - rad * math.hypot(1, kB)).min()
    cf = min((B - A) / (kR - kL), (E - C) / (kT - kB))
    cr, lo, hi = (A + kR * cf + B + kL * cf) / 2, C + kT * cf, E + kB * cf
    pos = cr * r + (hi + (lo - hi) * rest) * u + cf * f
    D = d.mean() - cf
    return {'type': 'orbit', 'target': [float(x) for x in pos + f * D], 'dist': float(D), 'pitch': pitch, 'yaw': yaw, 'fov': fov}


def vec(o):
    return np.array([*o['target'], math.log(o['dist']), o['pitch'], o['yaw'], o['fov']])


def rig(v):
    return {'type': 'orbit', 'target': [round(float(x), 3) for x in v[:3]], 'dist': round(math.exp(float(v[3])), 3), 'pitch': round(float(v[4]), 2), 'yaw': round(float(v[5]), 2), 'fov': round(float(v[6]), 2)}


def bounds(r, P):
    """x0, y0, x1, y1 of points on the screen (0..1, y down)"""
    f, u, rt = axes(r['yaw'], r['pitch'])
    T = math.tan(math.radians(r['fov']) / 2)
    q = np.array(P, float) - (np.array(r['target']) - f * r['dist'])
    d = q @ f
    x, y = 0.5 + 0.5 * (q @ rt) / (d * T * 9 / 16), 0.5 - 0.5 * (q @ u) / (d * T)
    return float(x.min()), float(y.min()), float(x.max()), float(y.max())


def edges(r):
    """lower and right edge of the picture as directions on the floor"""
    y, rt = math.radians(r['yaw']), axes(r['yaw'], r['pitch'])[2]
    return np.array([-math.sin(y), math.cos(y)]), rt[:2] / np.linalg.norm(rt[:2])


def word(r, m, size):
    """box on the screen of a figure like 7.3 M that lies on the floor at m"""
    dn, right = edges(r)
    return bounds(r, [[*(m + right * size * 1.3 * a + dn * size * 0.6 * z), 0] for a in (-1, 1) for z in (-1, 1)])


def figure(s, r, t, d, o, size, side, u):
    """box on the screen of the metres that the painter `chase` writes beside the way of d to o (same formula as in vfx/painters.ts); None = he is there"""
    right, P, Q = edges(r)[1], s.at(o, t), s.at(d, t)
    L = float(np.linalg.norm(Q - P))
    if L < 1.6:
        return None
    way = (Q - P) / L
    n = np.array([-way[1], way[0]])
    n = n if (n @ right >= 0) == (side > 0) else -n
    return word(r, P + way * (0.66 + u * max(0, L - 0.62 - 0.66)) + n * (size * 0.62 + 0.2 + size * 0.85 * abs(n @ right)), size)


def seconds(s, r, t, i, size, side):
    """box on the screen of the seconds of the painter `contestClock` (same formula)"""
    (dn, right), z = edges(r), math.radians(side)
    return word(r, s.at(i, t) + dn * ((0.92 + size / 2) * math.cos(z) + 0.12 * abs(math.sin(z))) + right * (0.8 + 1.25 * size) * math.sin(z), size)


def play_at(time, c):
    return float(np.interp(c, [k[0] for k in time], [k[1] for k in time]))


def ease(u):
    x = min(1.0, max(0.0, u))
    return x * x * x * (x * (x * 6 - 15) + 10)


def moves(first, legs, length, push=0.006):
    """a camera on heavy rails: every leg (t0, t1, pose, lift) adds its change with a quintic ease, legs may overlap; lift = degrees it looks more from above half way
    (a crane over the heads); push = share of the distance it comes nearer per second while nothing else happens. One key per frame: the path has no corner"""
    K, base = [], vec(first)
    for i in range(int(round(length * FPS)) + 1):
        t = i / FPS
        v, prev = base.copy(), base
        for t0, t1, pose, *lift in legs:
            q, u = vec(pose), min(1.0, max(0.0, (t - t0) / max(1e-6, t1 - t0)))
            v = v + (q - prev) * ease(u)
            prev = q
            if lift:
                up = math.sin(math.pi * u) ** 2
                v[4] -= lift[0] * up
                v[3] += lift[0] / 80 * up
        v[3] -= push * (t - length / 2)
        K.append({'at': round(t, 4), 'rig': rig(v), 'ease': 'linear'})
    return K


def title(lines, width=0.845, top=176):
    """size of a title that really fits the safe area: real widths of the letters (the layer estimates them, a long line then runs 7 % wide)"""
    A = json.load(open(f'{ROOT}/template/src/gev2/edit/anton-outlines.json'))
    w = lambda x: (sum(A['g'][c][0] if c in A['g'] else 0.21 * A['em'] for c in x) + sum(A['k'].get(x[i:i + 2], 0) for i in range(len(x) - 1))) / A['em']
    return int(min(top, width * 1080 / max(w(x.upper()) for x in lines)))


# ------------------------------------------------------------------------------------------------ the piece
class Piece:
    def __init__(self, story, view='take', tier=None):
        self.s, self.view, self.tier, b = story, view, tier, MUSIC['beat']
        self.T, t = {}, 0.0
        for k, n in BEATS.items():
            self.T[k] = (round(t, 4), round(t + n * b, 4))
            t += n * b
        self.end = round(t, 4)
        self.b = b
        #: the shot runs at its real speed and falls on the phrase of the music; half a beat after the catch the metres become seconds
        self.release = self.T['extra'][0] + 7 * b - (story.make - story.shot['t0'])
        self.tick = self.T['extra'][0] + 2.55 * b

    # ---- shots
    def spec(self, dur, time, camera, cam, **more):
        n = self.s.name
        return {'anim': f'gev2/anim/{n}.anim.json', 'play': self.s.play, 'style': 'tacticalPro', 'fps': FPS, 'duration': round(dur, 4),
                'time': [[round(a, 4), round(p, 4)] for a, p in time], 'camera': camera, 'cam': cam, 'overrides': {'arena': ROOM, 'court': {'wordSides': False}}, **more}

    def board(self, pitch=30, safe=(0.02, 0.02, 0.34, 0.2)):
        """the coach's board: the whole half court from above, basket up"""
        yaw = {'ball': 90, 'weak': -90}.get(self.view, 0) * self.s.side
        P = [[x, y, 0] for x in (-7.5, 7.5) for y in (0, 10.2 if yaw == 0 else 9.4)]
        return fit(P, yaw, pitch, 30, safe if yaw == 0 else (0.03, 0.03, 0.14, 0.14), rest=0.25)

    def question(self):
        s, T = self.s, self.T['question']
        d = T[1] - T[0]
        A = [i for i in s.J if i[0] == 'O']                            # flat like a board, then it tilts and the marks become players
        return self.spec(d, [[0, s.t_open], [d, s.t_act]], moves(self.board(22), [(-0.3, d + 0.1, self.board(36))], d, 0), {'role': 'aerial', 'why': 'the board every coach knows: five and five, one question'},
                         house=[{'at': 0, 'key': 0.72, 'hall': 0.75}],
                         floor=[{'painter': 'spacingGrid', 'args': {'ids': A, 'numbers': False, 'role': 'attack'}, 'clip': [0.12, d], 'in': 0.1, 'out': 0.2}])

    def poses(self):
        """camera places of the one take: behind the attacker, then the weak side, then behind the shooter"""
        s, k = self.s, self.s.side
        B, R = s.body, RIM + BOARD
        run = lambda ids, *ts: [p for i in ids for t in ts for p in B(i, t)]
        mark = [e['d'] for e in s.chasers]
        yaw = {'take': (42, 38, -84, -78, -74), 'classic': (0, 0, 0, 0, 0), 'ball': (42, 38, 75, 75, 70), 'weak': (-90, -88, -84, -78, -74)}[self.view]
        ta, tf = s.t_act + 0.15, s.t_freeze
        p1, p2 = s.first, s.last
        # chosen by the size of the players that matter (search over yaw, pitch, lens): a long lens from far away keeps the far group large as well
        a = fit(run([*s.touch, s.near_ball, s.helper], ta) + R, k * yaw[0], 67, 42, (0.07, 0.07, 0.09, 0.28))
        b = fit(run([s.handler, s.near_ball, s.helper], tf - 0.2, tf) + R, k * yaw[1], 67, 42, (0.07, 0.07, 0.09, 0.29))      # it drives with him
        c = fit(run([s.helper, s.handler, s.open_man, s.shooter, *mark], tf) + R, k * yaw[2], 62, 36, (0.06, 0.06, 0.08, 0.27))
        d = fit(run([s.open_man, s.shooter, *mark], p1['t0'], p1['t1'], p2['t0']) + RIM, k * yaw[3], 63, 38, (0.06, 0.08, 0.10, 0.27))
        e = fit(run([s.shooter, mark[-1]], p2['t1'], s.shot['t0']) + R, k * yaw[4], 70, 40, (0.07, 0.10, 0.09, 0.28))
        e['dist'] = max(e['dist'], 10.0)                               # room for the floor and its figures, also when the shot is a layup
        return a, b, c, d, e

    def take(self):
        s, T, b = self.s, self.T, self.b
        t0, d = T['act'][0], T['extra'][1] - T['act'][0]
        at = lambda name, beats=0.0: T[name][0] - t0 + beats * b      # seconds of this shot, counted in beats of a part
        fz, ps, ex = at('freeze'), at('pass'), at('extra')
        p1, p2, sh = s.first, s.last, s.shot
        # ---- time: full speed, still, slow while the defence runs, still again on the catch, full speed for the shot
        fly, go = s.make - sh['t0'], self.release - t0
        time = [[0, s.t_act], [fz - 0.42, s.t_freeze - 0.2], [fz, s.t_freeze], [ps - 0.3, s.t_freeze + 0.004], [ps, p1['t0']], [ps + 5 * b * (p1['t1'] - p1['t0']) / (p2['t0'] - p1['t0']), p1['t1']],
                [ex, p2['t0']], [ex + 2 * b, p2['t1']], [go - (sh['t0'] - p2['t1'] - 0.06) * 0.9, p2['t1'] + 0.06], [go, sh['t0']], [go + fly, s.make], [d, s.make + d - go - fly]]
        a, bb, c, dd, e = self.poses()
        legs = [(0.3, fz, bb), (fz - 0.4, fz + 3 * b, c, 16), (ps, ps + 4 * b, dd), (ex + 0.3 * b, ex + 3.2 * b, e)]
        cam = moves(a, legs, d)
        return self.spec(d, time, cam, {'role': 'tactical', 'why': 'the camera goes where the ball goes: behind the attacker, round to the weak side while time stands still, behind the shooter', 'allow': ['speed'], 'essential': self.essential()}, **self.graphics(at, cam, time, go))

    def essential(self):
        """who has to be in the picture, by play time (read by scripts/gev2-cam.mts check)"""
        s = self.s
        return [{'ids': [s.handler, s.near_ball, s.helper], 't0': s.t_act, 't1': s.t_freeze - 0.01}, {'ids': [s.helper, s.open_man, s.shooter, s.chasers[0]['d']], 't0': s.t_freeze + 0.0015, 't1': s.last['t0']},
                {'ids': [s.shooter, s.chasers[-1]['d']], 't0': s.last['t0'], 't1': s.make}]

    def quiet(self, cam, time, clip, box, places, low=0.715):
        """the first best place of a figure on the floor for the whole time it stands: no body before it, no app button over it, seen with the real camera"""
        s, best = self.s, None
        for n, place in enumerate(places):
            cost = 0.004 * n
            for k in range(9):
                c = clip[0] + 0.2 + (clip[1] - clip[0] - 0.3) * k / 8
                r, t = cam[min(len(cam) - 1, int(round(c * FPS)))]['rig'], play_at(time, c)
                q = box(r, t, *place)
                if not q:
                    continue
                x0, y0, x1, y1 = q
                cost += 6 * (max(0, 0.05 - x0) + max(0, x1 - (0.88 if y1 > 0.5 else 0.93)) + max(0, y1 - low))
                for i in s.J:
                    a0, b0, a1, b1 = bounds(r, s.body(i, t))
                    cost += max(0, min(x1, a1 + 0.012) - max(x0, a0 - 0.012)) * max(0, min(y1, b1) - max(y0, b0)) / max(1e-6, (x1 - x0) * (y1 - y0))
            if best is None or cost < best[0]:
                best = (cost, place)
        return best[1]

    def number(self, floor, cam, time, d, o, clip, size, **args):
        """metres between two players, live"""
        side, u = self.quiet(cam, time, clip, lambda r, t, side, u: figure(self.s, r, t, d, o, size, side, u), [(1, 0.5), (-1, 0.5), (1, 0.36), (-1, 0.36), (1, 0.64), (-1, 0.64)])
        floor.append({'painter': 'chase', 'args': {'d': d, 'o': o, 'size': size, 'side': side, 'u': u, **args}, 'clip': [round(q, 3) for q in clip], 'in': 0.1, 'out': 0.1})

    def graphics(self, at, cam, time, go):
        s, b, T0 = self.s, self.b, self.T['act'][0]
        fz, ps, ex = at('freeze'), at('pass'), at('extra')
        floor, fx = [], []
        ch1, ch2 = s.chasers[0], s.chasers[-1]
        clip = lambda t: fz * (t - s.t_act) / (s.t_freeze - s.t_act)
        if s.beaten:
            q = clip(s.beaten['t0'])
            floor.append({'painter': 'advantagePulse', 'args': {'a': s.beaten['players'][0], 'd': s.beaten['players'][1]}, 'clip': [q, q + 0.8], 'in': 0.1, 'out': 0.25})
        if s.help:
            floor.append({'painter': 'helpCommit', 'args': {'d': s.helper, 'man': s.open_man, 't0': s.help['t0'], 't1': s.help['t1']}, 'clip': [clip(s.help['t0']), fz + 0.1], 'in': 0.1, 'out': 0.25})
        g = fz + 4 * b                                                 # three beats of camera, one beat of nothing: the viewer looks first
        c1, c2 = ps + 5 * b * (s.first['t1'] - s.first['t0']) / (s.last['t0'] - s.first['t0']), ex + 2 * b     # the two catches
        # never more than two graphics: the numbers carry the ring and the floor of the receiver themselves (still = it is there already)
        near = s.nearest(s.t_freeze, s.at(s.open_man, s.t_freeze), 'X')
        n = 2 if s.help else 1                                         # the help is number 1
        tick = self.tick - T0
        floor.append({'painter': 'room', 'args': {'id': s.open_man, 'by': near}, 'clip': [g, ps], 'in': 0.1, 'out': 0.1})
        floor.append({'painter': 'playerRing', 'args': {'ids': [s.open_man], 'state': 'open'}, 'clip': [g, g + b + 0.1], 'in': 0.1, 'out': 0.1})
        self.number(floor, cam, time, s.helper if s.help else near, s.open_man, [g + b, ps], size=0.74, open='still')
        fx.append({'fx': 'trail', 'args': {}, 'clip': [ps, c2 + 0.3]})
        same = ch1['o'] == s.open_man
        self.number(floor, cam, time, ch1['d'], ch1['o'], [ps - 0.1, ex - 0.2], size=0.66, n=n, room='still' if same and near == ch1['d'] else True, open='still' if same else True, **{'from': ch1['t0']})
        # there a moment before the ball leaves: the whole way can be read, then it runs
        self.number(floor, cam, time, ch2['d'], ch2['o'], [ex - 0.22, tick + 0.05], size=0.66, n=n + 1, room=True, **{'from': s.t_freeze})
        secs = [tick - 0.05, go + 0.05]
        side, = self.quiet(cam, time, secs, lambda r, t, side: seconds(s, r, t, s.shooter, 0.62, side), [(-90,), (90,), (-50,), (50,), (-30,), (30,), (0,)], 0.76)
        floor.append({'painter': 'contestClock', 'args': {'id': s.shooter, 'size': 0.62, 'side': side}, 'clip': secs, 'in': 0.1, 'out': 0.15})
        # light: a little under full so that white words read on the pale floor; the hall goes down when time stops, the graphics carry the picture; full light comes with the shot
        play, still = {'key': 0.8, 'rim': 0.95, 'hall': 0.85}, {'key': 0.45, 'rim': 0.8, 'hall': 0.5}
        house = [{'at': 0, **play}, {'at': fz - 0.1, **play}, {'at': fz + 1.6 * b, **still}, {'at': ex + 4.8 * b, **still}, {'at': ex + 6.8 * b, 'key': 0.95, 'rim': 1, 'hall': 1}]
        return {'floor': floor, 'fx': fx, 'house': house}

    def recap(self):
        s, T = self.s, self.T['recap']
        d, b = T[1] - T[0], self.b
        t = s.shot['t0'] - 0.02
        links = ([{'id': s.helper, 'from': s.help['t0'], 'to': s.t_freeze}] if s.help else []) + [{'id': c['d'], 'from': c['t0'], 'to': c['t1']} for c in s.chasers[:1] + s.chasers[-1:]]
        # first the whole board, then nearer to the players of the chain and their ways: the numbers grow while they are counted
        who = [s.handler, *(l['id'] for l in links), *(p['to'] for p in s.passes)]
        P = RIM + [q for i in who for q in s.body(i, t)] + [[*s.at(l['id'], a), 0] for l in links for a in np.linspace(l['from'], l['to'], 7)]
        wide, near = self.board(36), fit(P, 0, 30, 30, (0.05, 0.05, 0.36, 0.235), rest=0.35)
        near['dist'] = max(near['dist'], 0.58 * wide['dist'])          # still a board, not a close-up
        return self.spec(d, [[0, t], [d, t + 0.01]], moves(wide, [(-0.5, 5.2 * b, near)], d, 0.004), {'role': 'aerial', 'why': 'the same board as in the question: now with the answer'},
                         house=[{'at': 0, 'key': 0.5, 'hall': 0.55}],
                         floor=[{'painter': 'rotationChain', 'args': {'links': links, 'steps': True, 'step': b, 'ends': True, 'size': 0.46, 'passes': [[p['from'], p['to']] for p in s.passes]}, 'clip': [0, d], 'in': 0.1, 'out': 0.2}])

    def sounds(self):
        """three quiet events of the E2A library, each one tells the ear what the eye sees; nothing that could be taken for a ball or a shoe"""
        T, b = self.T, self.b
        lib = {x['id']: x for x in json.load(open(f'{ROOT}/template/public/sfx/e2a/library.json'))['sounds']}
        E = [('shutter_a', T['freeze'][0], -22, 'time stops'), ('reveal_air', T['freeze'][0] + 4 * b, -25, 'the free floor opens'), ('click_double_select', T['extra'][0] + 2.55 * b, -27, 'the seconds stand')]
        return [{'src': 'sfx/e2a/' + lib[i]['file'], 'at': round(t, 3), 'gainDb': round(level - lib[i]['measured']['k_loud_db'], 1), 'fadeIn': 0.0, 'fadeOut': 0.05, 'why': why} for i, t, level, why in E]

    # ---- everything together
    def edit(self):
        s, T, L = self.s, self.T, self.s.L
        left = round(math.dist(s.at(s.helper, s.t_freeze), s.at(s.open_man, s.t_freeze)), 1)
        say = lambda k: L[k].format(left=left)
        b = self.b                                                     # a line leaves before a figure comes to its place: the seconds stand alone
        cues = [(T['act'][0] + 0.25, T['act'][1] + 0.1, say('act_line')), (T['freeze'][0] + 4 * b, T['pass'][0] + 0.05, say('freeze_line')), (T['pass'][0] + 0.17, T['extra'][0] - 0.45, say('pass_line')),
                (T['extra'][0] - 0.33, self.tick - 0.03, say('extra_line')), (self.release + 0.05, T['extra'][1], say('end_line')), (T['recap'][0] + 0.15, T['recap'][0] + 2.85 * b, say('recap_line'))]
        layers = [{'type': 'hook', 't0': 0.04, 't1': T['question'][1], 'args': {'kicker': L['kicker'], 'lines': L['question'], 'accent': 1, 'size': title(L['question'])}},
                  {'type': 'subtitles', 'args': {'y': 0.78, 'cues': [{'t0': round(a, 3), 't1': round(z, 3), 'text': x} for a, z, x in cues]}},
                  {'type': 'hook', 't0': round(T['recap'][0] + 2.9 * b, 3), 't1': T['recap'][1], 'args': {'lines': L['rule'], 'accent': 1, 'size': title(L['rule'])}},
                  {'type': 'closing', 't0': T['closing'][0]}]
        dc = T['closing'][1] - T['closing'][0]
        end = self.spec(dc, [[0, s.shot['t0']], [dc, s.shot['t0'] + 0.01]], moves(self.board(), [], 0.1), {'role': 'aerial'}, still='navy')
        shots = [self.question(), self.take(), self.recap(), end]
        m0, m1 = MUSIC['bar']
        start = round(MUSIC['climax'] - T['pass'][0], 3)
        again = round(m1 - start, 3)
        assert abs(again + MUSIC['last'] - m0 - T['closing'][0]) < 0.02, 'the last hit of the track misses the closing card'
        music = [{'src': MUSIC['src'], 'from': start, 'at': 0, 'dur': again + 0.02, 'gainDb': 0, 'fadeIn': 0.05, 'fadeOut': 0.02}, {'src': MUSIC['src'], 'from': m0, 'at': again, 'gainDb': 0, 'fadeIn': 0.02, 'fadeOut': 0.6}] + self.sounds()
        # quality is not a matter of the lesson: the exporter decides (preset, --tier); a shot with a tier of its own would ignore it
        return {'format': 'reel', 'fps': FPS, 'id': f'{s.name}-tactical-pro', **({'tier': self.tier} if self.tier else {}), 'shots': shots, 'cuts': [], 'layers': layers, 'audio': music}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play', choices=list(LESSON))
    ap.add_argument('--out')
    ap.add_argument('--anim', default='/tmp/gev2/anim', help='folder with <play>.anim.json (read only)')
    ap.add_argument('--view', default='take', choices=['take', 'classic', 'ball', 'weak'], help='the camera solutions that were compared')
    ap.add_argument('--tier', choices=['DEVELOPMENT', 'PRODUCTION', 'CINEMATIC_GL'], help='default: the preset of the exporter decides')
    a = ap.parse_args()
    s = Story(a.play, a.anim)
    e = Piece(s, a.view, a.tier).edit()
    out = a.out or f'/tmp/gev2/out/tac/{a.play}.json'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(e, open(out, 'w'))
    print(out, f"{sum(x['duration'] for x in e['shots']):.2f} s", f'{s.handler} -> {s.open_man} -> {s.shooter}, help {s.helper}, chasers', [(c['d'], c['o'], c['m']) for c in s.chasers])


if __name__ == '__main__':
    main()
