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

BEATS = {'question': 4, 'act': 6, 'freeze': 7, 'pass': 5, 'extra': 8, 'recap': 7, 'closing': 5}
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


#: width of a figure like 7.3 m in cap heights: cells of light.ts FIGURE (two figures, the point, the gap, the unit in lower case)
FIGURE = {'m': (2 * 0.505 + 0.235 + 0.09 + 0.62 * 0.76) / 0.86, 's': (2 * 0.505 + 0.235 + 0.09 + 0.62 * 0.44) / 0.86}


def word(r, m, size, unit='m'):
    """box on the screen of a figure like 7.3 m that lies on the floor at m"""
    dn, right = edges(r)
    return bounds(r, [[*(m + right * size * FIGURE[unit] / 2 * a + dn * size * 0.55 * z), 0] for a in (-1, 1) for z in (-1, 1)])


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
    def __init__(self, story, tier=None):
        self.s, self.tier, b = story, tier, MUSIC['beat']
        self.T, t = {}, 0.0
        for k, n in BEATS.items():
            self.T[k] = (round(t, 4), round(t + n * b, 4))
            t += n * b
        self.end = round(t, 4)
        self.b = b
        #: the shot runs at its real speed and falls on the phrase of the music
        self.release = self.T['extra'][0] + 7 * b - (story.make - story.shot['t0'])
        #: the defender leaves his man exactly on a beat
        self.leave = self.T['act'][0] + 3 * b

    # ---- shots
    def spec(self, dur, time, camera, cam, court=None, **more):
        n = self.s.name
        return {'anim': f'gev2/anim/{n}.anim.json', 'play': self.s.play, 'style': 'tacticalPro', 'fps': FPS, 'duration': round(dur, 4),
                'time': [[round(a, 4), round(p, 4)] for a, p in time], 'camera': camera, 'cam': cam, 'overrides': {'arena': ROOM, 'court': {'wordSides': False, **(court or {})}}, **more}

    def poses(self):
        """camera places of the one take: what the man with the ball sees, behind the attacker, over the play, the weak side, behind the shooter"""
        s, k = self.s, self.s.side
        B, R = s.body, RIM + BOARD
        run = lambda ids, *ts: [p for i in ids for t in ts for p in B(i, t)]
        mark = [e['d'] for e in s.chasers]
        ta, tf = s.t_act + 0.15, s.t_freeze
        p1, p2 = s.first, s.last
        # chosen by the size of the players that matter (search over yaw, pitch, lens): a long lens from far away keeps the far group large as well
        q = fit(run([s.handler, s.helper, s.open_man, s.shooter, mark[0]], tf - 0.2, tf), k * 75, 73, 38, (0.05, 0.05, 0.38, 0.14), rest=0.4)   # the answer is in the picture, far away
        a = fit(run([*s.touch, s.near_ball, s.helper], ta) + R, k * 42, 67, 42, (0.07, 0.07, 0.09, 0.28))
        b = fit(run([s.handler, s.near_ball, s.helper], tf - 0.2, tf) + R, k * 38, 67, 42, (0.07, 0.07, 0.09, 0.29))      # it drives with him
        m = fit(run([s.handler, s.helper, mark[0], s.shooter], tf) + RIM, k * -20, 62, 40, (0.07, 0.07, 0.10, 0.24))      # half way round: ball, help and the next defender stay in the picture
        c = fit(run([s.helper, s.handler, s.open_man, s.shooter, *mark], tf) + R, k * -84, 62, 36, (0.06, 0.06, 0.08, 0.27))
        d = fit(run([s.open_man, s.shooter, *mark], p1['t0'], p1['t1'], p2['t0']) + RIM, k * -78, 62, 38, (0.06, 0.08, 0.10, 0.27))
        # release, the whole arc and the rim in one picture: from low behind him, his defender between him and the rim
        arc = [list(s.ball(t)) for t in np.linspace(s.shot['t0'], s.make, 12)]
        e = fit(run([s.shooter, mark[-1]], p2['t1'], s.shot['t0']) + arc + R, k * -74, 77, 40, (0.05, 0.08, 0.045, 0.25), rest=0.6)
        e['dist'] = max(e['dist'], 9.0)                                # room for the floor, also when the shot is a layup
        return q, a, b, m, c, d, e

    def take(self):
        """question, drive, frozen picture, both passes and the shot without a cut"""
        s, T, b = self.s, self.T, self.b
        d, ac, fz, ps, ex, lv = T['extra'][1], T['act'][0], T['freeze'][0], T['pass'][0], T['extra'][0], self.leave
        p1, p2, sh = s.first, s.last, s.shot
        fly, go, tf = s.make - sh['t0'], self.release, s.t_freeze
        # ---- time: the decision in slow motion, back to the start, full speed, slow while he leaves his man, still, slow while the defence runs, full speed for the shot
        time = [[0, tf - 0.16], [ac - 0.55, tf], [ac - 0.04, s.t_act]]
        if s.help:
            time += [[lv - 0.06, s.help['t0'] - 0.1], [lv + 0.82, s.help['t0'] + 0.32]]
        time += [[fz - 0.3, tf - 0.2], [fz, tf], [ps - 0.3, tf + 0.004], [ps, p1['t0']], [ps + 5 * b * (p1['t1'] - p1['t0']) / (p2['t0'] - p1['t0']), p1['t1']],
                 [ex, p2['t0']], [ex + 2 * b, p2['t1']], [go - (sh['t0'] - p2['t1'] - 0.06) * 0.9, p2['t1'] + 0.06], [go, sh['t0']], [go + fly, s.make], [d, s.make + d - go - fly]]
        q, a, bb, m, c, dd, e = self.poses()
        legs = [(ac - 0.6, ac + 0.35, a), (ac + 0.6, fz, bb), (fz - 0.3, fz + 2.3 * b, m), (fz + 0.8 * b, fz + 3.8 * b, c), (ps, ps + 4 * b, dd), (ex + 1.5 * b, go + 0.1, e)]
        cam = moves(q, legs, d, 0.004)
        return self.spec(d, time, cam, {'role': 'tactical', 'why': 'one take: what he sees, back to the start, behind the attacker, round to the weak side while time stands still, behind the shooter', 'allow': ['speed'], 'essential': self.essential()},
                         **self.graphics(cam, time, go))

    def essential(self):
        """who has to be in the picture, by play time (read by scripts/gev2-cam.mts check)"""
        s = self.s
        return [{'ids': [s.handler, s.near_ball, s.helper], 't0': s.t_act, 't1': s.t_freeze - 0.21}, {'ids': [s.helper, s.open_man, s.shooter, s.chasers[0]['d']], 't0': s.t_freeze + 0.0015, 't1': s.last['t0']},
                {'ids': [s.shooter, s.chasers[-1]['d']], 't0': s.last['t0'], 't1': s.make}]

    def place(self, cam, time, clip, size, width, lines=lambda t: [], ring=lambda t: [], low=0.715, step=0.3):
        """the quiet place on the floor for a figure or a word for its WHOLE life, found with the real camera: no body before it, no foot on it, no line under it, inside the
        picture, clear of the app buttons, near the way it speaks about. It never moves: only its value changes"""
        s, X, Y = self.s, np.arange(-7.3, 8.3, step), np.arange(0.4, 11.5, step)
        M = np.array([(x, y) for x in X for y in Y])
        cost, n = np.zeros(len(M)), 11
        for k in range(n):
            c = clip[0] + 0.1 + (clip[1] - clip[0] - 0.15) * k / (n - 1)
            r, t = cam[min(len(cam) - 1, int(round(c * FPS)))]['rig'], play_at(time, c)
            f, u, rt = axes(r['yaw'], r['pitch'])
            dn, right = edges(r)
            H, V, hw, hh = np.array(r['target']) - f * r['dist'], math.tan(math.radians(r['fov']) / 2), size * width / 2, size * 0.55
            P = np.stack([np.c_[M + right * hw * a + dn * hh * z, np.zeros(len(M))] for a in (-1, 1) for z in (-1, 1)], 1) - H
            D = P @ f
            sx, sy = 0.5 + 0.5 * (P @ rt) / (D * V * 9 / 16), 0.5 - 0.5 * (P @ u) / (D * V)
            x0, x1, y0, y1 = sx.min(1), sx.max(1), sy.min(1), sy.max(1)
            cost += 8 * (np.maximum(0, 0.055 - x0) + np.maximum(0, x1 - np.where(y1 > 0.5, 0.88, 0.94)) + np.maximum(0, y1 - low) + np.maximum(0, 0.3 - y0))
            for i in s.J:
                a0, b0, a1, b1 = bounds(r, s.body(i, t))
                cost += 1.5 * np.maximum(0, np.minimum(x1, a1 + 0.014) - np.maximum(x0, a0 - 0.014)) * np.maximum(0, np.minimum(y1, b1 + 0.006) - np.maximum(y0, b0)) / ((x1 - x0) * (y1 - y0))
            for p, q in lines(t):
                W = p + (q - p) * np.linspace(0, 1, 15)[:, None]
                rel = W[None] - M[:, None]
                cost += 0.12 * ((np.abs(rel @ right) < hw + 0.2) & (np.abs(rel @ dn) < hh + 0.16)).sum(1)
                cost += 0.11 * np.linalg.norm(M - (p + q) / 2, axis=1) - 0.05 * (M - (p + q) / 2) @ dn      # beside the way, rather on the side of the camera: larger there
            for p in ring(t):
                rel = M - p
                cost += 0.6 * ((np.abs(rel @ right) < hw + 0.62) & (np.abs(rel @ dn) < hh + 0.62))
        return [round(float(x), 2) for x in M[int(np.argmin(cost / n))]], float(cost.min() / n)

    def number(self, floor, cam, time, d, o, clip, size, **args):
        """metres between two players, live: the bars and the ring move, the figure stands still"""
        s = self.s
        at, cost = self.place(cam, time, clip, size, FIGURE['m'], lines=lambda t: [(s.at(d, t), s.at(o, t))], ring=lambda t: [s.at(o, t), s.at(d, t)])
        self.log.append(f'{d}->{o} at {at} cost {cost:.2f}')
        floor.append({'painter': 'chase', 'args': {'d': d, 'o': o, 'size': size, 'at': at, **args}, 'clip': [round(q, 3) for q in clip], 'in': 0.1, 'out': 0.1})

    def graphics(self, cam, time, go):
        s, b, T = self.s, self.b, self.T
        ac, fz, ps, ex, lv = T['act'][0], T['freeze'][0], T['pass'][0], T['extra'][0], self.leave
        floor, fx, calm, labels, self.log = [], [], [], [], []
        ch1, ch2 = s.chasers[0], s.chasers[-1]
        if s.help:                                                     # the loudest moment of the film: one thing, everything else steps back
            floor.append({'painter': 'helpStep', 'args': {'d': s.helper, 'man': s.open_man, 't0': round(s.help['t0'] - 0.1, 3), 't1': round(s.t_freeze - 0.1, 3)}, 'clip': [lv, fz + 0.2], 'in': 0.04, 'out': 0.25})
            calm.append({'clip': [lv - 0.06, lv + 1.0], 'players': [s.helper, s.handler], 'k': 0.85, 'in': 0.14, 'out': 0.4})
            labels.append({'text': 'HELP', 'on': s.helper, 'clip': [lv, fz + 0.1], 'px': 80, 'role': 'defence', 'in': 0.16})
        g = fz + 4 * b                                                 # nearly four beats of camera: the viewer looks first
        c2 = ex + 2 * b                                                # the second catch
        # never more than two graphics: the figure carries the ring and the floor of the receiver itself (still = it is there already)
        near = s.nearest(s.t_freeze, s.at(s.open_man, s.t_freeze), 'X')
        floor.append({'painter': 'room', 'args': {'id': s.open_man, 'by': near}, 'clip': [g, ps], 'in': 0.1, 'out': 0.1})
        floor.append({'painter': 'playerRing', 'args': {'ids': [s.open_man], 'state': 'open'}, 'clip': [g, g + b + 0.1], 'in': 0.1, 'out': 0.1})
        self.number(floor, cam, time, s.helper if s.help else near, s.open_man, [g + b, ps], size=1.05, open='still')
        fx.append({'fx': 'trail', 'args': {}, 'clip': [ps, c2 + 0.3]})
        same = ch1['o'] == s.open_man
        self.number(floor, cam, time, ch1['d'], ch1['o'], [ps - 0.1, ex - 0.2], size=0.95, room='still' if same and near == ch1['d'] else True, open='still' if same else True, **{'from': ch1['t0']})
        # there a moment before the ball leaves: the whole way can be read, then it runs, and it stands while he catches
        self.number(floor, cam, time, ch2['d'], ch2['o'], [ex - 0.22, go + 0.04], size=0.95, room=True, **{'from': s.t_freeze})
        fx.append({'fx': 'shotArc', 'args': {'from': s.shot['t0'], 'to': round(s.make, 3)}, 'clip': [go, T['extra'][1]], 'in': 0.05, 'out': 0.05})
        # light: full for the question, a little under full so that white words read on the pale floor; the hall goes down when time stops, the graphics carry the picture; full light comes with the shot
        play, still = {'key': 0.85, 'rim': 1, 'hall': 0.9}, {'key': 0.5, 'rim': 0.9, 'hall': 0.55}
        house = [{'at': 0, 'key': 0.95, 'rim': 1.15, 'hall': 1.15}, {'at': ac - 0.5, 'key': 0.95, 'rim': 1.15, 'hall': 1.15}, {'at': ac, **play}, {'at': fz - 0.1, **play}, {'at': fz + 1.6 * b, **still}, {'at': ex + 2.8 * b, **still},
                 {'at': go, 'key': 0.95, 'rim': 1, 'hall': 1}]
        return {'floor': floor, 'fx': fx, 'calm': calm, 'labels': labels, 'house': house}

    def recap(self):
        """the coach's board, basket up: the same seconds once more at nearly double speed, one step of the chain per beat, then the sentence over a picture that stands"""
        s, T = self.s, self.T['recap']
        d, b = T[1] - T[0], self.b
        p1, p2, c1, c2 = s.first, s.last, s.chasers[0], s.chasers[-1]
        t0 = s.help['t0'] - 0.08 if s.help else s.t_freeze - 0.5
        time = [[0, t0], [0.94 * b, s.t_freeze], [b, p1['t0']], [2 * b, p1['t1']], [3 * b, p2['t0']], [4 * b, p2['t1']], [d, p2['t1'] + 0.06]]
        steps = [{'kind': 'help', 'id': s.helper, 'from': round(s.help['t0'] - 0.1, 3), 'to': round(s.t_freeze, 3), 'word': 'HELP', 'size': 0.72}] if s.help else [{'kind': 'rotation', 'id': s.helper, 'from': round(t0, 3), 'to': round(s.t_freeze, 3)}]
        steps += [{'kind': 'pass', 'from': p1['from'], 'to': p1['to'], 'n': 1}, {'kind': 'rotation', 'id': c1['d'], 'from': round(c1['t0'], 3), 'to': round(c1['t1'], 3)}, {'kind': 'pass', 'from': p2['from'], 'to': p2['to'], 'n': 2}]
        who = list(dict.fromkeys([s.handler, s.helper, c1['d'], c2['d'], *(p['to'] for p in s.passes)]))
        P = [q for i in who for t in (t0, s.t_freeze, p1['t1'], p2['t1']) for q in s.body(i, t)] + RIM
        near = fit(P, 0, 30, 30, (0.05, 0.05, 0.365, 0.2), rest=0.3)
        cam = moves(near, [], d, 0.008)
        if s.help:                                                     # beside his way, not on a pass
            at = lambda i, t: s.at(i, t)
            lines = lambda t: [(at(p['from'], p['t0']), at(p['to'], p['t1'])) for p in s.passes]
            way = (s.at(s.helper, s.help['t0']) + s.at(s.helper, s.t_freeze)) / 2
            near_way = lambda t: [(way + (0, 0.9), way + (0.01, 0.9))]
            steps[0]['at'], _ = self.place(cam, time, [0.1, d], 0.72, 2.2, lines=lambda t: lines(t) + near_way(t) * 6, low=0.8)
        return self.spec(d, time, cam, {'role': 'aerial', 'why': 'the board every coach knows, basket up: help, pass, rotation, pass, one per beat'}, court={'word': ''},
                         house=[{'at': 0, 'key': 0.6, 'hall': 0.6}],
                         floor=[{'painter': 'lessonSteps', 'args': {'steps': steps, 'step': b}, 'clip': [0, d + 1], 'in': 0.04, 'out': 0.2}])

    def sounds(self):
        """quiet events of the E2A library, each one tells the ear what the eye sees; nothing that could be taken for a ball or a shoe"""
        T, b = self.T, self.b
        lib = {x['id']: x for x in json.load(open(f'{ROOT}/template/public/sfx/e2a/library.json'))['sounds']}
        E = [('whoosh_deep_rewind', T['act'][0] - 0.55, -25, 'back to the start'), ('shutter_a', T['freeze'][0], -22, 'time stops'), ('reveal_air', T['freeze'][0] + 4 * b, -25, 'the free floor opens')]
        if self.s.help:
            E.insert(1, ('accent_threat', self.leave, -25, 'he leaves his man'))
        return [{'src': 'sfx/e2a/' + lib[i]['file'], 'at': round(t, 3), 'gainDb': round(level - lib[i]['measured']['k_loud_db'], 1), 'fadeIn': 0.0, 'fadeOut': 0.05, 'why': why} for i, t, level, why in E]

    # ---- everything together
    def edit(self):
        s, T, L, b = self.s, self.T, self.s.L, self.b
        # a line leaves before a figure comes to its place; nothing is written while the picture asks or while the board counts
        cues = [(self.leave - 0.5, T['freeze'][0] + 1.3 * b, L['act_line']), (T['freeze'][0] + 4 * b, T['pass'][0] + 0.05, L['freeze_line']), (T['pass'][0] + 0.17, T['extra'][0] - 0.45, L['pass_line']),
                (T['extra'][0] - 0.33, self.release - 0.12, L['extra_line']), (self.release + 0.05, T['extra'][1], L['end_line'])]
        cover = 0.24                                                   # the navy of the last card has closed exactly on the last hit of the music
        layers = [{'type': 'hook', 't0': -0.75, 't1': round(T['question'][1] - 0.3, 3), 'args': {'kicker': L['kicker'], 'lines': L['question'], 'accent': 1, 'size': title(L['question'])}},   # complete in the first picture: it is the cover
                  {'type': 'subtitles', 'args': {'y': 0.78, 'cues': [{'t0': round(a, 3), 't1': round(z, 3), 'text': x} for a, z, x in cues]}},
                  {'type': 'hook', 't0': round(T['recap'][0] + 3.25 * b, 3), 't1': round(T['recap'][1] - cover + 0.02, 3), 'args': {'lines': L['rule'], 'accent': 0, 'size': title(L['rule'])}},
                  {'type': 'closing', 't0': round(T['closing'][0] - cover, 3), 'args': {'pace': 1.5, 'cover': 0.34}}]
        dc = T['closing'][1] - T['closing'][0]
        end = self.spec(dc, [[0, s.shot['t0']], [dc, s.shot['t0'] + 0.01]], moves(self.poses()[0], [], 0.1), {'role': 'aerial'}, still='navy')
        shots = [self.take(), self.recap(), end]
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
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), help='folder with <play>.anim.json (read only)')
    ap.add_argument('--tier', choices=['DEVELOPMENT', 'PRODUCTION', 'CINEMATIC_GL'], help='default: the preset of the exporter decides')
    a = ap.parse_args()
    s = Story(a.play, a.anim)
    p = Piece(s, a.tier)
    e = p.edit()
    out = a.out or f'/tmp/gev2/out/tac/{a.play}.json'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(e, open(out, 'w'))
    print(out, f"{sum(x['duration'] for x in e['shots']):.2f} s", f'{s.handler} -> {s.open_man} -> {s.shooter}, help {s.helper}, chasers', [(c['d'], c['o'], c['m']) for c in s.chasers], *p.log)


if __name__ == '__main__':
    main()
