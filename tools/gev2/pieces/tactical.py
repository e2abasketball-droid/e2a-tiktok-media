#!/usr/bin/env python3
"""E2A TACTICAL PRO: one lesson of about 19 seconds, written from the play and its intelligence.

    python3 tools/gev2/pieces/tactical.py gev2-rotation --out /tmp/gev2/out/tac/rotation.json
    python3 tools/gev2/pieces/tactical.py gev2-zone23   --out /tmp/gev2/out/tac/zone23.json

Idea of the piece: the camera goes where the ball goes. It starts on the coach's board, stands behind the attacker, and when the picture
freezes it travels round to the weak side: the viewer finds the open man himself, half a second before the graphic does.
Every number on the screen is measured in the play (feet of the drawn bodies, <play>.intel.json). Nothing here is typed in metres or seconds
when a mark, an event or a beat exists. Another play = one entry in LESSON (three marks and seven short lines).

SHOT TABLE (beats of 0.48 s)
 #  name      beats  what the viewer gets                             why                                camera                              words
 1  question    4    the half court as on a board, spacing once       five and five, one question        aerial, basket up                   the question
 2  act         5    the ball attacks, one defender has to leave      the cause of everything            behind the attacker, rim ahead      who has to help
 3  freeze      7    time stands still, the camera goes round,        he finds the open man himself,     weak side, open man in front,       the distance
                     then the free floor and the distance             then the picture proves it         rim behind them
 4  pass        5    first pass, first rotation, metres run live      the order of the defence           same place, follows the ball         first rotation
 5  extra       8    second pass, second rotation: the longest way    the answer, and why it is open     behind the shooter, rim ahead       seconds before a hand is there
 6  recap       7    the chain once: 1 help, 2 and 3 rotations        one picture to take home           the board again                     the rule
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
#: 125 bpm; the climax of the track (19.2) falls on the first pass, its last hit on the rule
MUSIC = {'src': 'music/cinematic/cine-01.mp3', 'beat': 0.48, 'climax': 19.2}
#: what only a person can write: three marks of the play and the words
LESSON = {
    'gev2-rotation': {
        'open': 'start', 'act': 'jab.end', 'freeze': 'KICK',
        'question': ['Who is', 'open?'], 'kicker': 'One drive, one help',
        'act_line': 'The low man has to help.', 'freeze_line': 'His man is {left:.1f} m away.',
        'pass_line': 'First rotation.', 'extra_line': 'Second rotation: the longest way.',
        'rule': ['Two passes', 'beat one help.'], 'chain': ['help', 'rotate', 'rotate']},
    'gev2-zone23': {
        'open': 'start', 'act': 'corner.release', 'freeze': 'FEED',
        'question': ['Where is', 'the gap?'], 'kicker': 'Attacking the 2-3 zone',
        'act_line': 'Three on one side pull the zone over.', 'freeze_line': 'Ball in the gap: the zone looks at it.',
        'pass_line': 'The cutter gets it behind them.', 'extra_line': 'One more: the dump-off.',
        'rule': ['Overload. Gap.', 'Dump it off.'], 'chain': ['closeout', 'gap', 'help']},
}
HOOP = (0.0, 1.575, 3.05)
RIM = [[0.23, 1.575, 3.05], [-0.23, 1.575, 3.05]]
BOARD = [[0.9, 1.2, 3.95], [-0.9, 1.2, 3.95], [0.9, 1.2, 2.9], [-0.9, 1.2, 2.9]]
FPS = 30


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
        self.make = next((v for k, v in M.items() if k.endswith('make')), self.shot['t1'])
        self.handler = next(b['player'] for b in B if b['type'] == 'hold' and b['to'] >= self.t_key - 0.02)
        self.first, self.last = self.passes[0], self.passes[-1]
        self.open_man, self.shooter = self.first['to'], self.last['to']
        # the stop of the picture: a breath before the release (hands still on the ball)
        self.t_freeze = self.t_key - 0.02
        self.beaten = self.ev('advantage', t1=self.t_key, last=True)
        self.help = self.ev('help_commit', t1=self.t_key, last=True)
        self.helper = self.help['players'][0] if self.help else self.nearest(self.t_freeze, self.ball(self.t_freeze)[:2], 'X')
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


def ease(u):
    x = min(1.0, max(0.0, u))
    return x * x * x * (x * (x * 6 - 15) + 10)


def moves(first, legs, length, push=0.006):
    """a camera on heavy rails: every leg (t0, t1, pose) adds its change with a quintic ease, legs may overlap; push = share of the distance
    it comes nearer per second while nothing else happens. One key per frame: the path has no corner"""
    K, base = [], vec(first)
    n = int(round(length * FPS))
    for i in range(n + 1):
        t = i / FPS
        v, prev = base.copy(), base
        for t0, t1, pose in legs:
            q = vec(pose)
            v = v + (q - prev) * ease((t - t0) / max(1e-6, t1 - t0))
            prev = q
        v[3] -= push * (t - length / 2)
        K.append({'at': round(t, 4), 'rig': rig(v), 'ease': 'linear'})
    return K


# ------------------------------------------------------------------------------------------------ the piece
class Piece:
    def __init__(self, story, view='take', tier='FINAL_REEL'):
        self.s, self.view, self.tier, b = story, view, tier, MUSIC['beat']
        self.T, t = {}, 0.0
        for k, n in BEATS.items():
            self.T[k] = (round(t, 4), round(t + n * b, 4))
            t += n * b
        self.end = round(t, 4)
        self.b = b

    # ---- shots
    def spec(self, dur, time, camera, cam, **more):
        n = self.s.name
        return {'anim': f'gev2/anim/{n}.anim.json', 'play': self.s.play, 'style': 'tacticalPro', 'tier': self.tier, 'fps': FPS, 'duration': round(dur, 4),
                'time': [[round(a, 4), round(p, 4)] for a, p in time], 'camera': camera, 'cam': cam, **more}

    def board(self, safe=(0.05, 0.05, 0.27, 0.2)):
        """the coach's board: the whole half court from above, basket up"""
        yaw = {'ball': 90, 'weak': -90}.get(self.view, 0) * self.s.side
        P = [[x, y, 0] for x in (-7.5, 7.5) for y in (0, 10.2 if yaw == 0 else 9.4)]
        return fit(P, yaw, 14, 30, safe if yaw == 0 else (0.03, 0.03, 0.14, 0.14), rest=0.5)

    def question(self):
        s, T = self.s, self.T['question']
        d = T[1] - T[0]
        o = self.board()
        A = [i for i in s.J if i[0] == 'O']
        return self.spec(d, [[0, s.t_open], [d, s.t_act]], moves(o, [], d, 0.012), {'role': 'aerial', 'why': 'the board every coach knows: five and five, one question'},
                         floor=[{'painter': 'spacingGrid', 'args': {'ids': A, 'numbers': False}, 'clip': [0.12, d], 'in': 0.1, 'out': 0.2}])

    def poses(self):
        """camera places of the one take: behind the attacker, then the weak side, then behind the shooter"""
        s, k = self.s, self.s.side
        B, R = s.body, RIM + BOARD
        run = lambda ids, *ts: [p for i in ids for t in ts for p in B(i, t)]
        mark = [e['d'] for e in s.chasers]
        yaw = {'take': (42, 38, -72, -66, -58), 'classic': (0, 0, 0, 0, 0), 'ball': (42, 38, 75, 75, 70), 'weak': (-90, -85, -72, -66, -58)}[self.view]
        beaten = s.beaten['players'][1] if s.beaten else s.nearest(s.t_act, s.at(s.handler, s.t_act), 'X')
        ta, tf = s.t_act + 0.15, s.t_freeze
        p1, p2 = s.first, s.last
        a = fit(run([s.handler, beaten], ta) + run([s.helper], ta) + R, k * yaw[0], 62, 38, (0.07, 0.07, 0.12, 0.24))
        b = fit(run([s.handler, beaten, s.helper], tf) + R, k * yaw[1], 64, 38, (0.07, 0.07, 0.12, 0.24))
        c = fit(run([s.helper, s.handler, s.open_man, s.shooter, *mark], tf) + R, k * yaw[2], 58, 50, (0.06, 0.06, 0.12, 0.24))
        d = fit(run([s.open_man, s.shooter, *mark], p1['t0'], p1['t1'], p2['t0']) + RIM, k * yaw[3], 60, 46, (0.06, 0.08, 0.12, 0.24))
        e = fit(run([s.shooter, mark[-1]], p2['t1'], s.shot['t0']) + R, k * yaw[4], 68, 40, (0.07, 0.10, 0.12, 0.24))
        return a, b, c, d, e

    def take(self):
        s, T, b = self.s, self.T, self.b
        t0, d = T['act'][0], T['extra'][1] - T['act'][0]
        at = lambda name, beats=0.0: T[name][0] - t0 + beats * b      # seconds of this shot, counted in beats of a part
        fz, ps, ex = at('freeze'), at('pass'), at('extra')
        p1, p2, sh = s.first, s.last, s.shot
        # ---- time: full speed, still, slow while the defence runs, still again on the catch, full speed for the shot
        aim = 5.4 * b                                                  # release of the shot after the start of 'extra'
        time = [[0, s.t_act], [fz - 0.42, s.t_freeze - 0.2], [fz, s.t_freeze], [ps - 0.3, s.t_freeze + 0.004], [ps, p1['t0']], [ps + 5 * b * (p1['t1'] - p1['t0']) / (p2['t0'] - p1['t0']), p1['t1']],
                [ex, p2['t0']], [ex + 2 * b, p2['t1']], [ex + 4 * b, p2['t1'] + 0.07], [ex + aim, sh['t0']], [ex + aim + min(1.05, s.make - sh['t0']), s.make], [d, s.make + d - ex - aim - min(1.05, s.make - sh['t0'])]]
        a, bb, c, dd, e = self.poses()
        legs = [(0, fz, bb), (fz - 0.35, fz + 3 * b, c), (ps, ps + 4 * b, dd), (ex + 0.3 * b, ex + 3.2 * b, e)]
        return self.spec(d, time, moves(a, legs, d), {'role': 'tactical', 'why': 'the camera goes where the ball goes: behind the attacker, round to the weak side while time stands still, behind the shooter', 'allow': ['speed']}, **self.graphics(at))

    def graphics(self, at):
        s, b = self.s, self.b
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
        if s.space:
            floor.append({'painter': 'freeSpace', 'args': {'id': s.open_man, 'frames': s.space['geometry']['frames']}, 'clip': [g, ps + 0.1], 'in': 0.1, 'out': 0.25})
        floor.append({'painter': 'playerRing', 'args': {'ids': [s.open_man], 'state': 'open'}, 'clip': [g, ps + 0.6], 'in': 0.1, 'out': 0.25})
        floor.append({'painter': 'closeoutDistance', 'args': {'d': s.helper, 'o': s.open_man, 'number': True, 'size': 0.62}, 'clip': [g + b, ps], 'in': 0.1, 'out': 0.2})
        fx.append({'fx': 'trail', 'args': {}, 'clip': [ps, ex + 2.6 * b]})
        floor.append({'painter': 'closeoutDistance', 'args': {'d': ch1['d'], 'o': ch1['o'], 'number': True, 'size': 0.5}, 'clip': [ps + 0.1, ex - 0.1], 'in': 0.1, 'out': 0.2})
        floor.append({'painter': 'closeoutDistance', 'args': {'d': ch2['d'], 'o': ch2['o'], 'number': True, 'size': 0.5}, 'clip': [ex, ex + 3 * b], 'in': 0.1, 'out': 0.2})
        floor.append({'painter': 'contestClock', 'args': {'id': s.shooter}, 'clip': [ex + 3 * b, ex + 5.2 * b], 'in': 0.1, 'out': 0.2})
        return {'floor': floor, 'fx': fx}

    def recap(self):
        s, T = self.s, self.T['recap']
        d, b = T[1] - T[0], self.b
        t = s.shot['t0'] - 0.02
        links = [{'id': s.helper, 'from': s.help['t0'] if s.help else s.t_act, 'to': s.t_freeze}] + [{'id': c['d'], 'from': c['t0'], 'to': c['t1']} for c in s.chasers[:1] + s.chasers[-1:]]
        return self.spec(d, [[0, t], [d, t + 0.01]], moves(self.board(), [], d, 0.008), {'role': 'aerial', 'why': 'the same board as in the question: now with the answer'},
                         floor=[{'painter': 'rotationChain', 'args': {'links': links, 'steps': True, 'step': b}, 'clip': [0, d], 'in': 0.1, 'out': 0.2}])

    # ---- everything together
    def edit(self):
        s, T, L = self.s, self.T, self.s.L
        left = round(math.dist(s.at(s.helper, s.t_freeze), s.at(s.open_man, s.t_freeze)), 1)
        say = lambda k: L[k].format(left=left)
        cues = [(T['act'][0] + 0.25, T['act'][1] + 0.1, say('act_line')), (T['freeze'][0] + 5 * self.b, T['freeze'][1], say('freeze_line')),
                (T['pass'][0] + 0.2, T['pass'][1] - 0.05, say('pass_line')), (T['extra'][0] + 0.2, T['extra'][0] + 5 * self.b, say('extra_line'))]
        layers = [{'type': 'hook', 't0': 0.1, 't1': T['question'][1], 'args': {'kicker': L['kicker'], 'lines': L['question'], 'accent': 1}},
                  {'type': 'subtitles', 'args': {'cues': [{'t0': round(a, 3), 't1': round(z, 3), 'text': x} for a, z, x in cues]}},
                  {'type': 'hook', 't0': round(T['recap'][0] + 3 * self.b, 3), 't1': T['recap'][1], 'args': {'lines': L['rule'], 'accent': 1}},
                  {'type': 'closing', 't0': T['closing'][0]}]
        dc = T['closing'][1] - T['closing'][0]
        end = self.spec(dc, [[0, s.shot['t0']], [dc, s.shot['t0'] + 0.01]], moves(self.board(), [], 0.1), {'role': 'aerial'}, still='navy')
        shots = [self.question(), self.take(), self.recap(), end]
        start = round(MUSIC['climax'] - T['pass'][0], 3)
        return {'format': 'reel', 'fps': FPS, 'id': f'{s.name}-tactical-pro', 'shots': shots, 'cuts': [], 'layers': layers,
                'audio': [{'src': MUSIC['src'], 'from': start, 'at': 0, 'gainDb': 0, 'fadeIn': 0.05, 'fadeOut': 1.4}]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('play', choices=list(LESSON))
    ap.add_argument('--out')
    ap.add_argument('--anim', default='/tmp/gev2/anim', help='folder with <play>.anim.json (read only)')
    ap.add_argument('--view', default='take', choices=['take', 'classic', 'ball', 'weak'], help='the camera solutions that were compared')
    ap.add_argument('--tier', default='FINAL_REEL')
    a = ap.parse_args()
    s = Story(a.play, a.anim)
    e = Piece(s, a.view, a.tier).edit()
    out = a.out or f'/tmp/gev2/out/tac/{a.play}.json'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(e, open(out, 'w'))
    print(out, f"{sum(x['duration'] for x in e['shots']):.2f} s", f'{s.handler} -> {s.open_man} -> {s.shooter}, help {s.helper}, chasers', [(c['d'], c['o'], c['m']) for c in s.chasers])


if __name__ == '__main__':
    main()
