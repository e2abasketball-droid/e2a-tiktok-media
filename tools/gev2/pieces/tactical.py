#!/usr/bin/env python3
"""E2A TACTICAL PRO: one lesson of about 20 seconds, written from the play and its intelligence.

    python3 tools/gev2/pieces/tactical.py gev2-rotation --out /tmp/gev2/out/tac/rotation.json
    python3 tools/gev2/pieces/tactical.py gev2-zone23 --chain --out /tmp/gev2/out/tac/zone23_chain.json     # only the idea, 7 s: help -> next pass -> open man
    cd template && node scripts/gev2-export.mjs /tmp/gev2/out/tac/rotation.json /tmp/gev2/out/tac/rotation.mp4 --preset reel --serve <bundle>

Idea of the piece: a question on the picture of the decision, and a camera that goes for the answer. The film opens with what the man with the ball sees (the open man is in the
picture, small and far away), runs back to the start, plays the drive, stops at the same moment, and this time the camera travels round to the weak side: the viewer finds the
open man himself, half a second before the graphic does. One idea carries the whole film: DISTANCE. The same figure in the same place counts how far the defence still has to run.
Every number on the screen is measured in the play (feet of the drawn bodies, <play>.intel.json). Nothing here is typed in metres or seconds when a mark, an event or a beat
exists. Another play = one entry in LESSON (three marks and eight short texts).

SHOT TABLE (beats of 0.48 s)
 #  name      beats  what the viewer gets                             why                                camera                              words
 1  question    4    the decision stands still, then back to the      a question on a picture that        what he sees: ball near, help in     the question (complete in
                     start (last beat)                                hides the answer                    front of him, the far corner         the first frame: the cover)
 2  act         6    the drive; on beat 3 one defender leaves his     the cause of everything: the        behind him, a step to the side (his  who has to help
                     man: slow, all others step back, HELP            loudest second of the film          back would hide the ball)
 3  freeze      7    time stands still, the camera goes round, then   he finds the open man himself,      over the play to the weak side,      his man is alone
                     the free floor and the distance                  then the picture proves it          ball and next defender stay in it
 4  pass        5    first pass, first rotation, metres run live      the order of the defence            same place, follows the ball         first rotation
 5  extra       8    second pass, second rotation: the longest way,   the answer, and why it is open      down behind the shooter: release,    the second one is late
                     the figure stands while he catches, the shot                                          whole arc and rim in one picture     shoot on the catch
 6  recap       7    help, pass, rotation, pass: one step per beat    one picture to take home            the coach's board, basket up          the rule (from step 4)
 7  closing     5    logo                                             the signature                       navy                                 MORE THAN A GAME
Shots 1-5 are one take: no cut can lose the direction of the attack.
Colours: gold = attack, the free man, a pass. Pale blue = defence and the way it has to run. White = what is measured. No numbers on the defenders: they were read as jerseys.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from anim import Anim  # noqa: E402
from gev2.pieces.common import clock_lift  # noqa: E402

BEATS = {'question': 4, 'act': 6, 'freeze': 7, 'pass': 5, 'extra': 8, 'recap': 7, 'closing': 5}
#: 125 bpm. The quiet part of the track (15.8-18.7) is the frozen picture, its climax (19.2) the first pass, the next phrase (23.04) the ball in the net,
#: its last hit (26.88) the closing card; one bar (21.12-23.04) is played twice so that everything falls into place
MUSIC = {'src': 'music/cinematic/cine-01.mp3', 'beat': 0.48, 'climax': 19.2, 'bar': (21.12, 23.04), 'last': 26.88}
#: what only a person can write: three marks of the play and the words (`chain`: the same for the short cut)
LESSON = {
    'gev2-rotation': {
        'open': 'start', 'act': 'jab.end', 'freeze': 'KICK',
        'kicker': 'Drive & kick', 'question': ['Who is', 'open?'],
        'act_line': 'The low man has to help.', 'freeze_line': 'His man is alone.',
        'pass_line': 'First rotation gets there.', 'extra_line': 'The second one is late.', 'end_line': 'Shoot on the catch.',
        'rule': ['Two passes', 'beat one help.']},
    'gev2-zone23': {
        'open': 'start', 'act': 'corner.release', 'freeze': 'FEED',
        'kicker': '2-3 zone', 'question': ['Where is', 'the gap?'],
        'act_line': 'Overload: three on one side.', 'freeze_line': 'Ball in the gap. Who cuts?',
        'pass_line': 'The cutter draws the last man.', 'extra_line': 'One more: the dump-off.', 'end_line': 'Finish strong.',
        'rule': ['Pull the zone.', 'Hit the gap.'],
        'chain': {'freeze': 'DUMP', 'act_line': 'The cutter draws the last man.', 'freeze_line': 'His man is alone.', 'pass_line': 'One more pass.', 'end_line': 'Open man. Finish.'}},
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

    def __init__(self, name, anim_dir, chain=False):
        self.name = name
        self.play = json.load(open(f'{ROOT}/template/tactical/plays/{name}.json'))
        self.intel = json.load(open(f'{ROOT}/template/tactical/plays/{name}.intel.json'))
        self.L = {**LESSON[name], **(LESSON[name]['chain'] if chain else {})}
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
    rest = where the group sits when there is room left: 0 = low in the picture, 1 = high"""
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


#: radius of the ring under a man (vfx/lines.ts LIMIT.ring)
RING = 0.62


def figure_at(r, a, b, size):
    """middle on the floor of the figure of a distance a - b under this camera: the rule of the painter (vfx/lines.ts figureAt with the slide of `rule` in painters.ts), so that a test
    can say whether somebody stands before a number"""
    dn, rt = edges(r)
    a, b = np.array(a, float), np.array(b, float)
    L = max(1e-6, float(np.linalg.norm(b - a)))
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    side = -1 if (u @ rt) * (u @ dn) > 0 else 1
    way_out = dn * 0.8 + rt * 0.6 * side
    sg = 1 if n @ way_out >= 0 else -1
    near = min(1.0, max(0.0, (2.5 - L) / 0.6))
    near = near * near * (3 - 2 * near)
    a, b = a + n * near * 0.8 * sg, b + n * near * 0.8 * sg
    hw, hh, on = size * 1.06, size * 0.5, lambda v, w: abs(float(v @ w))
    gap = min(hw / max(1e-6, on(u, rt)), hh / max(1e-6, on(u, dn))) + 0.14
    if L / 2 - RING - gap > 0.45:
        k = min(L - RING - gap, max(L / 2, (hw + 0.42) / max(1e-3, on(u, rt))))
        return a + u * (L - k if u @ dn > 0 else k)
    return (a + b) / 2 + n * (hw * on(n, rt) + hh * on(n, dn) + 0.3) * sg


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
        return {'anim': f'gev2/anim/{n}.anim.json', 'play': self.s.play, 'style': 'tacticalPro', 'fps': FPS, 'shotClock': 18, 'duration': round(dur, 4),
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
        # the answer is in the picture, far away; the beaten man stands beside the ball, not before it; the camera is on its way round already while the question is asked
        q0, q = (fit(run([s.handler, s.helper, s.open_man, s.shooter, mark[0]], tf), k * y, 72, 38, (0.09, 0.025, 0.38, 0.14), rest=0.4) for y in (73, 67))      # no half board at the edge
        a = fit(run([*s.touch, s.near_ball, s.helper], ta) + R, k * 36, 76, 42, (0.07, 0.07, 0.07, 0.27), rest=0.85)
        b = fit(run([s.handler, s.near_ball, s.helper], tf - 0.7, tf - 0.2, tf) + R, k * 27, 77, 42, (0.07, 0.07, 0.07, 0.27), rest=0.85)      # it drives with him, a step to the side: from straight behind his back hides the ball; so low that the arc does not run through the subtitle
        m = [fit(run([s.handler, s.near_ball, s.helper, mark[0]], tf) + RIM, k * y, 61, 40, (0.07, 0.07, 0.10, 0.24)) for y in (-12, -48)]      # on the way round ball, help and the next defender stay in the picture
        ring = lambda i, t, r=0.85: [[*(s.at(i, t) + (x, y)), 0] for x in (-r, r) for y in (-r, r)]                          # nothing on the floor is cut by the edge
        # both high in the picture: the gold lines round the floor (9.47 and 9.97 m from the middle) pass over the words, not through them
        c = fit(run([s.helper, s.handler, s.open_man, s.shooter, *mark], tf) + ring(s.open_man, tf) + R, k * -84, 62, 36, (0.05, 0.05, 0.08, 0.27), rest=1)
        d = fit(run([s.open_man, s.shooter, *mark], p1['t0'], p1['t1'], p2['t0']) + ring(s.open_man, p1['t1']) + ring(s.shooter, p2['t1']) + RIM, k * -78, 62, 38, (0.05, 0.05, 0.10, 0.27), rest=0.6)
        # release, the whole arc and the rim in one picture: from low behind him, his defender between him and the rim
        arc = [list(s.ball(t)) for t in np.linspace(s.shot['t0'], s.make, 12)]
        e = fit(run([s.shooter, mark[-1]], p2['t1'], s.shot['t0']) + arc + R, k * -74, 77, 40, (0.05, 0.08, 0.065, 0.25), rest=0.6)
        e['dist'] = max(e['dist'], 9.0)                                # room for the floor, also when the shot is a layup
        return q0, q, a, b, m, c, d, e

    def take(self):
        """question, drive, frozen picture, both passes and the shot without a cut"""
        s, T, b = self.s, self.T, self.b
        d, ac, fz, ps, ex, lv = T['extra'][1], T['act'][0], T['freeze'][0], T['pass'][0], T['extra'][0], self.leave
        p1, p2, sh = s.first, s.last, s.shot
        fly, go, tf = s.make - sh['t0'], self.release, s.t_freeze
        # ---- time: the decision stands still (the ball is over his head: everybody can see it), back to the start, full speed, slow while he leaves his man, still, slow while the defence runs, full speed for the shot
        time = [[0, tf - 0.006], [ac - 0.55, tf], [ac - 0.04, s.t_act]]
        if s.help:
            time += [[lv - 0.06, s.help['t0'] - 0.1], [lv + 0.82, s.help['t0'] + 0.32]]
        time += [[fz - 0.3, tf - 0.2], [fz, tf], [ps - 0.3, tf + 0.004], [ps, p1['t0']], [ps + 5 * b * (p1['t1'] - p1['t0']) / (p2['t0'] - p1['t0']), p1['t1']],
                 [ex, p2['t0']], [ex + 2 * b, p2['t1']], [go - (sh['t0'] - p2['t1'] - 0.06) * 0.9, p2['t1'] + 0.06], [go, sh['t0']], [go + fly, s.make], [d, s.make + d - go - fly]]
        q0, q, a, bb, m, c, dd, e = self.poses()
        # the turn begins while he still runs and goes through the stop of time: the next defender is in the picture a third of a second after it
        legs = [(-0.9, ac - 0.4, q), (ac - 0.7, ac + 0.18, a), (ac + 0.2, lv + 0.6, bb), (fz - 0.7, fz + 1.3 * b, m[0]), (fz + 0.3 * b, fz + 3.0 * b, m[1]), (fz + 1.2 * b, fz + 3.9 * b, c), (ps, ps + 4 * b, dd), (ex + 1.5 * b, go + 0.1, e)]
        cam = moves(q0, legs, d, 0.004)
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
        cost, worst, n = np.zeros(len(M)), np.zeros(len(M)), 11
        for k in range(n):
            before = cost.copy()
            c = clip[0] + 0.1 + (clip[1] - clip[0] - 0.15) * k / (n - 1)
            r, t = cam[min(len(cam) - 1, int(round(c * FPS)))]['rig'], play_at(time, c)
            f, u, rt = axes(r['yaw'], r['pitch'])
            dn, right = edges(r)
            H, V, hw, hh = np.array(r['target']) - f * r['dist'], math.tan(math.radians(r['fov']) / 2), size * width / 2, size * 0.55
            P = np.stack([np.c_[M + right * hw * a + dn * hh * z, np.zeros(len(M))] for a in (-1, 1) for z in (-1, 1)], 1) - H
            D = P @ f
            sx, sy = 0.5 + 0.5 * (P @ rt) / (D * V * 9 / 16), 0.5 - 0.5 * (P @ u) / (D * V)
            x0, x1, y0, y1 = sx.min(1), sx.max(1), sy.min(1), sy.max(1)
            side = np.abs(P[..., 0] + H[0])
            cost += 0.8 * ((side.min(1) < 7.62) & (side.max(1) > 7.38))      # white figures do not lie on the white sideline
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
            worst = np.maximum(worst, cost - before)
        cost = cost / n + 0.7 * worst                                  # one bad moment is enough to lose a figure
        return [round(float(x), 2) for x in M[int(np.argmin(cost))]], float(cost.min())

    def still(self, cam, time, clip, size, who):
        """where a figure about these pairs (defender at a play second, receiver) stands for the whole clip"""
        s = self.s
        at, cost = self.place(cam, time, clip, size, FIGURE['m'], lines=lambda t: [(s.at(who(t)[0], t), s.at(who(t)[1], t))], ring=lambda t: [s.at(i, t) for i in who(t)])
        self.log.append(f"{'>'.join(who(play_at(time, clip[0])))} at {at} cost {cost:.2f}")
        return at

    def number(self, floor, cam, time, d, o, clip, size, at=None, soft=0.1, **args):
        """metres between two players, live: the bars and the ring move, the figure stands still; soft = 0: it takes over what is there from one frame to the next"""
        # V2.1: the figure belongs to its rule (vfx/lines.ts); the painter finds its place on the rule or beside it
        # and the number comes when nobody stands before it (at most 0.6 s later)
        clip = [clip[0] + next((k * 0.05 for k in range(12) if self.free(cam, time, d, o, clip[0] + 0.12 + k * 0.05, args.get('size', 0.5))), 0.6), clip[1]]
        floor.append({'painter': 'chase', 'args': {'d': d, 'o': o, **args}, 'clip': [round(q, 4) for q in clip], 'in': soft, 'out': 0.1})

    def free(self, cam, time, d, o, c, size, most=0.18, ahead=0.4):
        """no body covers more than this share of the figure of the distance d - o, now and in the next moments"""
        s = self.s
        for q in np.arange(c, c + ahead, 0.05):
            r, t = cam[min(len(cam) - 1, int(round(q * FPS)))]['rig'], play_at(time, q)
            x0, y0, x1, y1 = word(r, figure_at(r, s.at(d, t), s.at(o, t), size), size)
            for i in s.J:
                p0, q0, p1, q1 = bounds(r, s.body(i, t))
                if max(0, min(x1, p1) - max(x0, p0)) * max(0, min(y1, q1) - max(y0, q0)) > most * (x1 - x0) * (y1 - y0):
                    return False
        return True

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
        d0, same = s.helper if s.help else near, ch1['o'] == s.open_man
        # the same disc and the same ring go over to the next graphic between two frames: a fade out and a fade in would blink
        still = same and near == ch1['d']
        over = (round(ps * FPS) - 0.5) / FPS if still else ps - 0.02
        # one place beside the open man for both: first how far his own man is, then how far the next one still has to run
        # a breath between the two: another defender is measured, the number does not jump
        self.number(floor, cam, time, d0, s.open_man, [g + 0.6 * b, ps - 0.2], size=1.05, open=True)
        fx.append({'fx': 'trail', 'args': {}, 'clip': [ps, c2 + 0.3]})
        self.number(floor, cam, time, ch1['d'], ch1['o'], [over, ex - 0.2], size=1.05, soft=0.1, room=True, open='still' if same else True, **{'from': ch1['t0']})
        # there a moment before the ball leaves: the whole way can be read, then it runs, it stands while he catches (that is the room he has) and leaves before the camera goes down
        self.number(floor, cam, time, ch2['d'], ch2['o'], [ex - 0.22, min(go, c2 + 0.84)], size=1.05, room=True, **{'from': s.t_freeze})
        # the two the figure speaks about and the man with the ball keep their light; one goes over into the next (0.3 s), the hall does not pulse
        for a, z, who in ((g + 0.6 * b - 0.1, ps + 0.05, [d0, s.open_man, s.handler]), (ps - 0.25, ex, [ch1['d'], ch1['o'], s.handler]), (ex - 0.3, go - 0.1, [ch2['d'], ch2['o'], s.last['from']])):
            calm.append({'clip': [round(a, 3), round(z, 3)], 'players': who, 'k': 0.55, 'in': 0.3, 'out': 0.3})
        fx.append({'fx': 'shotArc', 'args': {'from': s.shot['t0'], 'to': round(s.make, 3)}, 'clip': [go, T['extra'][1]], 'in': 0.05, 'out': 0.05})
        # light: full for the question, a little under full so that white words read on the pale floor; the hall goes down when time stops, the graphics carry the picture; full light comes with the shot
        play, still = {'key': 0.85, 'rim': 1, 'hall': 0.9}, {'key': 0.5, 'rim': 0.9, 'hall': 0.55}
        house = [{'at': 0, 'key': 0.95, 'rim': 1.15, 'hall': 1.15}, {'at': ac - 0.5, 'key': 0.95, 'rim': 1.15, 'hall': 1.15}, {'at': ac, **play}, {'at': fz - 0.1, **play}, {'at': fz + 1.6 * b, **still}, {'at': ex + 2.8 * b, **still},
                 {'at': go, 'key': 0.95, 'rim': 1, 'hall': 1}]
        return {'floor': floor, 'fx': fx, 'calm': calm, 'labels': labels, 'house': house}

    def bend(self, p, till):
        """half a metre of bow to the side on which the number of this pass (same formula as in `lessonSteps`) stays free of bodies until the picture stands"""
        s, best = self.s, None
        for sign in (1, -1):
            a, z = s.at(p['from'], p['t0']), s.at(p['to'], p['t1'])
            L = float(np.linalg.norm(z - a))
            n = np.array([-(z - a)[1], (z - a)[0]]) / L * sign
            m = (a + z) / 2 + n * (0.25 + 0.76)
            room = min(math.dist(m, s.at(i, t)) for i in s.J for t in np.linspace(p['t1'], till + 0.06, 7))
            if best is None or min(room, 1.6) > best[0] + 0.05:
                best = (min(room, 1.6), round(sign * 0.5 / L, 3))
        return best[1]

    def recap(self):
        """the coach's board, basket up: the same seconds once more at nearly double speed, one step of the chain per beat, then the sentence over a picture that stands"""
        s, T = self.s, self.T['recap']
        d, b = T[1] - T[0], self.b
        p1, p2, c1, c2 = s.first, s.last, s.chasers[0], s.chasers[-1]
        t0 = s.t_freeze - 0.57                                         # every step runs at about the speed of the game
        time = [[0, t0], [0.94 * b, s.t_freeze], [b, p1['t0']], [2 * b, p1['t1']], [3 * b, p2['t0']], [4 * b, p2['t1']], [d, p2['t1'] + 0.06]]
        steps = [{'kind': 'help', 'id': s.helper, 'from': round(s.help['t0'] - 0.1, 3), 'to': round(s.t_freeze, 3), 'word': 'HELP', 'size': 0.72}] if s.help else [{'kind': 'rotation', 'id': s.helper, 'from': round(t0, 3), 'to': round(s.t_freeze, 3)}]
        steps += [{'kind': 'pass', 'from': p1['from'], 'to': p1['to'], 'n': 1, 'bend': self.bend(p1, p2['t1'])}, {'kind': 'rotation', 'id': c1['d'], 'from': round(c1['t0'], 3), 'to': round(c1['t1'], 3)},
                  {'kind': 'pass', 'from': p2['from'], 'to': p2['to'], 'n': 2, 'bend': self.bend(p2, p2['t1'])}]
        who = list(dict.fromkeys([s.handler, s.helper, c1['d'], c2['d'], *(p['to'] for p in s.passes)]))
        P = [q for i in who for t in (s.t_freeze, p1['t1'], p2['t1']) for q in s.body(i, t)] + s.body(s.handler, t0) + [[*(s.at(i, p2['t1']) + (x, 0)), 0] for i in (s.open_man, s.shooter) for x in (-0.8, 0.8)] + [[*s.at(l['id'], t), 0] for l in steps if 'id' in l for t in np.linspace(l['from'], l['to'], 6)] + RIM
        near = fit(P, 0, 40, 30, (0.05, 0.05, 0.36, 0.2), rest=0.5)
        up = fit(P, 0, 40, 30, (0.05, 0.05, 0.1, 0.3), rest=0.45)      # in the middle while the steps run; it sinks when the sentence needs the room
        cam = moves(up, [(1.7 * b, 3.75 * b, near)], d, 0.008)
        # the run that comes too late, on the beat of the second pass: without it nobody sees why the shooter is free
        steps.append({'kind': 'rotation', 'id': c2['d'], 'from': round(c2['t0'], 3), 'to': round(c2['t1'], 3), 'with': True})
        return self.spec(d, time, cam, {'role': 'aerial', 'why': 'the board every coach knows, basket up: help, pass, rotation, pass, one per beat'}, court={'word': '', 'circle': '', 'logo': {'center': 0, 'apron': 1.5}},      # no big sign at half court under the steps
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
        # a line leaves before a figure comes to its place; nothing is written while the picture asks or while the board counts.
        # the words of the second rotation leave with the catch: then the camera goes down behind the shooter and the lines of the floor would run through them
        cues = [(self.leave - 0.5, T['freeze'][0] + 1.3 * b, L['act_line']), (T['freeze'][0] + 4 * b, T['pass'][0] + 0.05, L['freeze_line']), (T['pass'][0] + 0.17, T['extra'][0] - 0.45, L['pass_line']),
                (T['extra'][0] - 0.33, min(self.release - 0.12, T['extra'][0] + 2 * b + 0.1), L['extra_line']), (self.release + 0.05, T['extra'][1], L['end_line'])]
        cover = 0.24                                                   # the navy of the last card has closed exactly on the last hit of the music
        layers = [{'type': 'hook', 't0': -0.75, 't1': round(T['question'][1] - 0.3, 3), 'args': {'kicker': L['kicker'], 'lines': L['question'], 'accent': 1, 'size': title(L['question'])}},   # complete in the first picture: it is the cover
                  {'type': 'subtitles', 'args': {'y': 0.78, 'cues': [{'t0': round(a, 3), 't1': round(z, 3), 'text': x} for a, z, x in cues]}},
                  {'type': 'replay', 't0': round(T['recap'][0] + 0.03, 3), 't1': round(T['recap'][0] + 3.0 * b, 3), 'args': {}},
                  {'type': 'hook', 't0': round(T['recap'][0] + 3.1 * b, 3), 't1': round(T['recap'][1] - 0.01, 3), 'args': {'lines': L['rule'], 'accent': 0, 'size': title(L['rule'])}},
                  {'type': 'closing', 't0': round(T['closing'][0] - cover, 3), 'args': {'pace': 1.9, 'cover': 0.42}}]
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


class Chain(Piece):
    """the idea alone, 15 beats, one camera that looks for its own best place: help -> next pass -> open man. For any play in which a pass follows a help"""
    PARTS = {'act': 5, 'freeze': 4, 'pass': 3, 'finish': 3}

    def __init__(self, story, tier=None):
        self.s, self.tier, self.b, self.T, t = story, tier, MUSIC['beat'], {}, 0.0
        for k, n in self.PARTS.items():
            self.T[k] = (round(t, 4), round(t + n * self.b, 4))
            t += n * self.b
        self.end, self.log = round(t, 4), []

    def look(self, ids, times, extra, pitch, fov, safe, near=None, rest=0.9):
        """the direction from which these players are large and nobody stands before them (search over the half circle on the side of the attack), not far from the last one"""
        s, best = self.s, None
        for yaw in range(-88, 89, 4):
            r = fit([q for i in ids for t in times for q in s.body(i, t)] + extra, yaw, pitch, fov, safe, rest=rest)
            f = axes(yaw, pitch)[0]
            hid = 0.0
            for t in times:
                box = {i: bounds(r, s.body(i, t)) for i in s.J}
                deep = {i: float(np.mean(s.body(i, t), 0) @ f) for i in s.J}
                for i in ids:
                    x0, y0, x1, y1 = box[i]
                    hid += max([0.0] + [max(0, min(x1, q[2]) - max(x0, q[0])) * max(0, min(y1, q[3]) - max(y0, q[1])) / ((x1 - x0) * (y1 - y0)) for j, q in box.items() if j != i and deep[j] < deep[i] - 0.2])
            size = min(bounds(r, s.body(i, times[-1]))[3] - bounds(r, s.body(i, times[-1]))[1] for i in ids)
            v = size - 0.3 * hid / len(times) - (0.0006 * abs(yaw - near) if near is not None else 0)
            if best is None or v > best[0]:
                best = (v, r)
        return best[1]

    def edit(self):
        s, T, b, L = self.s, self.T, self.b, self.s.L
        fz, ps, fi, end = T['freeze'][0], T['pass'][0], T['finish'][0], self.end
        p, sh, tf = s.last, s.shot, s.t_freeze
        # the helper leaves when he is nearest to his man for the last time
        ts = np.linspace(tf - 1.2, tf - 0.2, 41)
        away = [math.dist(s.at(s.helper, t), s.at(s.open_man, t)) for t in ts]
        t_leave = float(ts[max(i for i in range(len(ts)) if away[i] <= min(away) + 0.05)])
        lv, fly = 2 * b, s.make - p['t1']
        t0 = t_leave - lv * 0.55
        time = [[0, t0], [lv, t_leave], [lv + 0.8, t_leave + 0.32], [fz - 0.25, tf - 0.14], [fz, tf], [ps - 0.3, tf + 0.004], [ps, p['t0']], [fi, p['t1']], [fi + fly, s.make], [end, s.make + max(0, end - fi - fly)]]
        three, rim = [s.handler, s.helper, s.open_man], RIM + BOARD
        safe = (0.11, 0.03, 0.08, 0.27)                                # room beside the open man for his floor and the figure
        # it starts wide enough to show the man who passes and his ball, then it goes in; so low that the arc does not run through the subtitle
        passer = min(s.J, key=lambda i: math.dist(s.at(i, t0), s.ball(t0)[:2]))
        a = self.look(three, (t0, t_leave, tf), rim + s.body(passer, t0) + [list(s.ball(t)) for t in np.linspace(t0, t_leave, 6)], 72, 36, safe, rest=0.5)
        c = self.look(three, (t_leave, tf), rim, 72, 36, safe, near=a['yaw'])
        e = self.look([s.shooter, s.helper], (p['t1'], sh['t0'], s.make), [list(s.ball(t)) for t in np.linspace(sh['t0'], s.make, 8)] + [x for t in (p['t1'], s.make) for x in s.body(s.handler, t)] + rim, 74, 38, safe, near=c['yaw'])
        cam = moves(a, [(0.35, lv + 0.8, c), (ps + 0.5 * b, fi + b, e)], end, 0.004)
        floor, fx = [], [{'fx': 'trail', 'args': {}, 'clip': [ps, fi + 0.3]}]
        floor.append({'painter': 'helpStep', 'args': {'d': s.helper, 'man': s.open_man, 't0': round(t_leave, 3), 't1': round(tf, 3)}, 'clip': [lv, fz + 0.2], 'in': 0.04, 'out': 0.25})
        self.number(floor, cam, time, s.helper, s.open_man, [fz + b, fi + 0.06], size=0.72, room=True)
        play, still = {'key': 0.85, 'rim': 1, 'hall': 0.9}, {'key': 0.5, 'rim': 0.9, 'hall': 0.55}
        house = [{'at': 0, **play}, {'at': fz - 0.1, **play}, {'at': fz + b, **still}, {'at': ps + 2 * b, **still}, {'at': fi + 0.5 * b, 'key': 0.95, 'rim': 1, 'hall': 1}]
        shot = self.spec(end, time, cam, {'role': 'tactical', 'why': 'help, next pass, open man', 'allow': ['speed'], 'essential': [{'ids': [s.handler, s.helper, s.open_man], 't0': t0, 't1': p['t1']}, {'ids': [s.shooter], 't0': p['t1'], 't1': s.make}]},
                         floor=floor, fx=fx, house=house, calm=[{'clip': [lv - 0.06, lv + 1.0], 'players': [s.helper, s.handler], 'k': 0.85, 'in': 0.14, 'out': 0.4}],
                         labels=[{'text': 'HELP', 'on': s.helper, 'clip': [lv, fz + 0.1], 'px': 80, 'role': 'defence', 'in': 0.16}])
        cues = [(0.1, fz - 0.05, L['act_line']), (fz + b, ps - 0.02, L['freeze_line']), (ps + 0.08, fi - 0.02, L['pass_line']), (fi + 0.08, end, L['end_line'])]
        start = round(MUSIC['climax'] - ps, 3)
        return {'format': 'reel', 'fps': FPS, 'id': f'{s.name}-chain', **({'tier': self.tier} if self.tier else {}), 'shots': [shot], 'cuts': [],
                'layers': [{'type': 'subtitles', 'args': {'y': 0.78, 'cues': [{'t0': round(x, 3), 't1': round(z, 3), 'text': t} for x, z, t in cues]}}], 'audio': [{'src': MUSIC['src'], 'from': start, 'at': 0, 'gainDb': 0, 'fadeIn': 0.05, 'fadeOut': 0.5}]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play', choices=list(LESSON))
    ap.add_argument('--out')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), help='folder with <play>.anim.json (read only)')
    ap.add_argument('--chain', action='store_true', help='only the idea, about 7 seconds: help -> next pass -> open man (plays with a `chain` entry)')
    ap.add_argument('--tier', choices=['DEVELOPMENT', 'PRODUCTION', 'CINEMATIC_GL'], help='default: the preset of the exporter decides')
    a = ap.parse_args()
    if a.chain and 'chain' not in LESSON[a.play]:
        ap.error(f"{a.play} has no `chain` entry in LESSON (the mark of the pass after the help and four short texts)")
    s = Story(a.play, a.anim, a.chain)
    p = (Chain if a.chain else Piece)(s, a.tier)
    e = p.edit()
    p.log += clock_lift(e)
    out = a.out or f'/tmp/gev2/out/tac/{a.play}.json'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(e, open(out, 'w'))
    print(out, f"{sum(x['duration'] for x in e['shots']):.2f} s", f'{s.handler} -> {s.open_man} -> {s.shooter}, help {s.helper}, chasers', [(c['d'], c['o'], c['m']) for c in s.chasers], *p.log)


if __name__ == '__main__':
    main()
