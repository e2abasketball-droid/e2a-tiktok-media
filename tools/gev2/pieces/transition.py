#!/usr/bin/env python3
"""DEFENSIVE TRANSITION: one mistake, three rules, the 3 v 2, the foul you must not commit, the play done right (format made for
"E2A_DEFENSIVE_TRANSITION_V001", owner brief 26 Dec 2026, reference video 1). Several plays in one film, one Nathaniel take, Graphics Engine V3.
Plays: template/tactical/episodes/deftransition/plays.py (dt-watch, dt-good, dt-flat, dt-tandem, dt-foul). Reusable for any transition lesson:
the shots name their play, the moments come from the play marks, every number on the screen is measured on the drawn bodies.

    python3 tools/gev2/pieces/transition.py tools/gev2/pieces/stories/defensive-transition.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/transition.py <story> --anim DIR --check

SHOTS   hook (cinematic: number two watches his miss while four men run; frozen, the rest dimmed: DEFENSIVE TRANSITION) - error (from above: the runners' way,
        the empty paint, the reaction clock and the defenders back, live) - pov (FIRST PERSON from number two's eyes: the ball in front of him, the runners
        behind him; he turns when he reacts) - complain / first (the same second twice: he complains, he gets back) - rewind (before the shot: who is the
        safety) - rim / open / shut (rule 1, then the attacker's view of an open and of a protected rim) - ball (rule 2) - middle (rule 3, the cross-match) -
        numbers / flat / tandem (3 v 2: side by side gets split; one up one back) - foul (the late grab, frozen at the contact, the FIBA 2026 card) -
        replay (the right play, whole) - recap (three rules) - end (save + follow, the logo).
COMPONENTS (template/src/gev2/edit/transition.tsx): reactionClock, backCount, numbers, gap, ruleCard; the first-person camera is `pov()` below.
RULES   our team = navy (X), opponents white; gold = key information, green = correct, red = only the error; two graphics at most at any time (titles count);
        titles are `headline` layers placed by tools/gev2/pieces/placement.py; subtitles white, phrase groups on the real voice.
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
from gev2.pieces import offball as O  # noqa: E402
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow, play_at  # noqa: E402
from anim import Anim  # noqa: E402

FPS = 30
ALL = RD.ALL
ORDER = ['hook', 'error', 'pov', 'complain', 'first', 'rewind', 'rim', 'open', 'shut', 'ball', 'middle', 'numbers', 'flat', 'tandem', 'foul', 'replay', 'recap', 'end', 'last']
WHITE, GOLD, RED, GREEN = '#FFFFFF', '#C9A24D', '#E5484D', '#3DDC84'
SAFE = (0.05, 0.05, 0.215, 0.3)
L = 28.0
FAR_RIM = [[0.23, L - 1.575, 3.05], [-0.23, L - 1.575, 3.05]]
NEAR_RIM = T.RIM
FAR_PAINT = [[-2.45, L], [2.45, L], [2.45, L - 5.8], [-2.45, L - 5.8]]
NEAR_PAINT = [[-2.45, 0.0], [2.45, 0.0], [2.45, 5.8], [-2.45, 5.8]]


class Play(RD.Branch):
    """a play with its drawn bodies; it may have no shot (a break that is stopped) and no intelligence file"""

    def __init__(self, name, anim_dir):
        self.name = name
        self.play = json.load(open(RD.play_file(name, '.json')))
        f = RD.play_file(name, '.intel.json')
        self.intel = json.load(open(f)) if os.path.exists(f) else {'play': name, 'duration': self.play['duration'], 'events': []}
        self.anim = Anim.load(f'{anim_dir}/{name}.anim.json')
        self.J = {i: self.anim.joints(i) for i in self.anim.players}
        self.M = self.play['marks']
        self.shot = next((b for b in self.play['ball'] if b['type'] in ('shot', 'layup', 'dunk')), None)

    def head(self, i, t):
        return np.array(self.J[i]['head'][self.frame(t)], float)


class Reel(O.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.P = {k: Play(k, anim) for k in S['plays']}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues, self.L = [], {}, [], []
        self.mx = 1.0

    # ------------------------------------------------------------------ helpers
    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

    def t(self, k):
        return self.cut[k] / FPS

    def w0(self, k):
        t0 = self.t(k)
        return lambda s, last=None, a=None: self.say(s, last, a=t0 - 0.1 if a is None else a) - t0

    def m(self, p, key):
        return float(self.P[p].M[key])

    def K(self, k, pairs):
        """[[film second in the shot | 'end', play second | mark], ...]"""
        b = self.P[self.S['shot_play'][k]]
        out = []
        for x, y in pairs:
            out.append([round(self.d(k) if x == 'end' else float(x), 4), round(float(b.M[y]) if isinstance(y, str) else float(y), 4)])
        return out

    def add(self, k, b, K, cam, style, role, why, ess=(), **more):
        if self.clean:
            more = {q: v for q, v in more.items() if q not in ('floor', 'fx', 'calm')}
        over = {**self.look, 'court': RD.FLOOR if style == 'socialV21' else RD.BOARD}
        s = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': style, 'overrides': over, 'fps': FPS, 'shotClock': b.play.get('shotClock', 14),
             'duration': round(self.d(k), 4), 'time': [[round(x, 4), round(y, 4)] for x, y in K], 'camera': cam,
             'cam': {'role': role, 'beat': k, 'why': why, 'essential': list(ess), **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}
        s.setdefault('again', 'a lesson in several plays: this second is shown again on purpose (' + k + ')')
        self.at[k] = len(self.shots)
        self.shots.append(s)
        return s

    def ring(self, ids, state, a, z, i=0.25, o=0.25, color=None, why=None):
        return {'painter': 'playerRing', 'args': {'ids': ids, 'state': state, **({'color': color} if color else {}), **({'why': why} if why else {})}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}

    def zone(self, poly, color, a, z, fill=0.22, why=None):
        return {'painter': 'zone', 'args': {'poly': poly, 'color': color, 'fill': fill, **({'why': why, 'error': True} if why else {})}, 'clip': [round(a, 3), round(z, 3)], 'in': 0.3, 'out': 0.25}

    def route(self, who, f, t, a, z, tail=6.0, color=None):
        return {'painter': 'bodyRoute', 'args': {'id': who, 'from': f, 'to': t, 'tail': tail, **({'color': color} if color else {})}, 'clip': [round(a, 3), round(z, 3)], 'in': 0.2, 'out': 0.25}

    def follow(self, k, b, K, ids, yaw, pitch, fov, far=True, look=0.4, calm=0.45, safe=(0.07, 0.07, 0.25, 0.3), rest=0.3, ball=True, extra=None, rim_from=0.0, rims=True):
        d = self.d(k)
        R = (FAR_RIM if far else NEAR_RIM) if rims else []
        need = [(0, {'ids': ids, 'ball': ball, 'extra': (R if rim_from <= 0 else []) + (extra or []), 'safe': safe, 'rest': rest})]
        if rim_from > 0:
            need.append((rim_from, {'ids': ids, 'ball': ball, 'extra': R + (extra or []), 'safe': safe, 'rest': rest}))
        return follow(b, K, d, need, [(0, yaw[0]), (d, yaw[1])], [(0, pitch[0]), (d, pitch[1])], [(0, fov)], look=look, calm=calm)

    def fixed(self, b, ids, times, yaw, pitch, fov, far=True, safe=SAFE, rest=0.25, ball=False, extra=(), rims=True):
        P = b.crowd(ids, times, rim=False, ball=ball, extra=list(extra) + ((FAR_RIM if far else NEAR_RIM) if rims else []))
        return T.fit(P, yaw, pitch, fov, safe, rest=rest)

    def headline(self, lines, t0, t1, size=84, mn=52, dur=0.6, error=False):
        self.L.append({'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False,
                       'auto': {'size': size, 'min': mn, 'prefer': 'top', 'align': ['left', 'center', 'right'], 'min_dur': dur}}})

    def layer(self, ty, t0, t1, **args):
        self.L.append({'type': ty, 't0': round(t0, 3), 't1': round(t1, 3), 'args': args})

    def callout(self, on, text, t0, t1, error=False, why=None, dx=0.06, dy=-0.07):
        self.L.append({'type': 'callout', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'on': on, 'text': text, 'dx': dx, 'dy': dy, **({'error': True, 'why': why} if error else {})}})

    def calm(self, players, a, z, k=0.55):
        return {'clip': [round(a, 3), round(z, 3)], 'players': players, 'k': k, 'in': 0.5, 'out': 0.5}

    # ------------------------------------------------------------------ the first-person camera (reusable)
    def pov(self, b, who, K, d, yaw, pitch=84.0, fov=64.0, ahead=0.16, lift=0.02, smooth=0.18):
        """FIRST PERSON: one key per frame, the camera stands in front of the eyes of `who` (head joint of the drawn body, smoothed so it does not bob
        with every step) and looks along `yaw` (degrees, keys [(film s, deg)]); pitch from straight down (90 = level)"""
        N = int(round(d * FPS)) + 1
        H = np.array([b.head(who, play_at(K, i / FPS)) for i in range(N)])
        g = np.exp(-0.5 * (np.arange(-12, 13) / (smooth * FPS)) ** 2)
        g /= g.sum()
        Hs = np.array([(g[:, None] * H[np.clip(np.arange(i - 12, i + 13), 0, N - 1)]).sum(0) for i in range(N)])
        keys = []
        for i in range(N):
            y = float(_way(yaw, i / FPS))
            f, u, r = T.axes(y, pitch)
            fh = np.array([f[0], f[1], 0.0]) / max(1e-6, math.hypot(f[0], f[1]))
            pos = Hs[i] + fh * ahead + np.array([0, 0, lift])
            dist = 3.0
            keys.append({'at': round(i / FPS, 4), 'ease': 'linear', 'rig': {'type': 'orbit', 'target': [round(float(x), 4) for x in pos + f * dist], 'dist': dist, 'pitch': round(pitch, 3), 'yaw': round(y, 3), 'fov': round(fov, 3)}})
        return keys

    # ================================================================== shots
    def hook(self):
        k, b = 'hook', self.P['dt-watch']
        d, w = self.d(k), self.w0(k)
        fz = w('Here\'s') - 0.25
        K = [[0, 0.35], [1.3, 0.95], [3.2, 2.1], [round(fz, 4), 4.1], [round(d, 4), 4.104]]
        self.hook_end = 4.104
        cam = self.follow(k, b, K, ['X2', 'O2', 'O3'], (80, 104), (66, 68), 32, far=False, safe=(0.08, 0.08, 0.26, 0.3), rest=0.35, rims=False)
        fl = [self.ring(['X2'], 'error', 0.25, d, 0.3, 0.0, color=RED, why='number two watches his shot instead of getting back'),
              self.route('O2', 'change', 'react.X2', w('But') - 0.1, w('Here\'s') - 0.05, tail=8.0)]   # off before the title: two graphics at most
        self.add(k, b, K, cam, 'socialV21', 'hero', 'number two shoots, the ball misses, he stays and complains while the others run; frozen, the rest dimmed',
                 [{'ids': ['X2', 'O2'], 't0': K[0][1], 't1': self.hook_end}], floor=fl, calm=[self.calm(['X2', 'O2', 'O3'], fz, d + 0.3, 0.55)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])
        self.headline(['*DEFENSIVE*', 'TRANSITION'], w('Here\'s'), d + self.t(k) - 0.05, size=118, mn=80, dur=1.2)

    def error(self):
        k, b = 'error', self.P['dt-watch']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 2.35], [6.4, self.m('dt-watch', 'ahead_c')], [round(d, 4), self.m('dt-watch', 'ahead_c') + 0.02]]
        half = w('Watch') - 0.1
        cam = self.follow(k, b, K, ['O2', 'X2', 'O1'], (180, 180), (36, 40), 32, far=True, safe=(0.05, 0.05, 0.25, 0.28), rest=0.4, rim_from=half, look=0.6, calm=0.6, ball=False)
        fl = [self.route('O2', 'change', 'ahead_c', 0.2, half + 0.2, tail=10.0),
              self.zone(FAR_PAINT, RED, half, d, 0.2, why='nobody between the ball and the basket: the rim is empty')]
        self.add(k, b, K, cam, 'tacticalV21', 'aerial', 'from above: the miss changes possession, four men sprint, number two stays; the runner passes him and the paint is empty',
                 [{'ids': ['X2', 'O2', 'O1'], 't0': 2.35, 't1': K[1][1]}], floor=fl, look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay', 'speed'])
        self.layer('reactionClock', t0 + 0.2, t0 + half, **{'from': 2.35, 'stop': self.m('dt-watch', 'react.X2'), 'label': 'REACTION #2', 'tone': 'error'})
        self.layer('backCount', t0 + half, t0 + d - 0.05, team='X', dir=1, ref='runner', label='DEFENDERS BACK', need=1)

    def pov_(self):
        k, b = 'pov', self.P['dt-watch']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        react = self.m('dt-watch', 'react.X2')
        tr = w('When') + 0.05
        K = [[0, 2.3], [round(tr, 4), react], [round(d, 4), react + 0.75]]
        o2, x2 = b.at('O2', react + 0.6), b.at('X2', react + 0.6)
        aim = math.degrees(math.atan2(o2[0] - x2[0], -(o2[1] - x2[1]))) % 360          # yaw that looks from number two at the runner
        cam = self.pov(b, 'X2', K, d, [(0, 0.0), (tr - 0.05, 0.0), (tr + 0.75, aim), (d, aim)], fov=78.0)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'first person from number two: the rebound and the outlet in front of him, the runners behind him; he turns as he reacts and they are gone',
                 [], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact', 'framing'], judge=False)
        self.layer('reactionClock', t0 + w('You\'re') - 0.1, t0 + d - 0.05, **{'from': 2.35, 'stop': react, 'label': 'YOU REACT', 'tone': 'error'})
        self.layer('gap', t0 + tr + 0.8, t0 + d - 0.05, a='X2', b='O2', label='HE IS AHEAD', tone='error')

    def complain(self):
        k, b = 'complain', self.P['dt-watch']
        d = self.d(k)
        K = [[0, 2.35], [round(d, 4), 3.45]]
        self.CLOSE = self.fixed(b, ['X2', 'O1'], [2.4, 3.0, 3.4], 230, 64, 30, far=False, safe=(0.12, 0.12, 0.28, 0.3), rest=0.3)
        cam = T.moves(self.CLOSE, [], d, push=0.006)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'number two asks for a foul with both hands up while the break starts',
                 [{'ids': ['X2'], 't0': 2.35, 't1': 3.45}], floor=[self.ring(['X2'], 'error', 0.1, d, 0.2, 0.0, color=RED, why='number two asks for a foul instead of getting back')], allow=['flight', 'line', 'angle', 'replay', 'contact'])

    def first(self):
        k, b = 'first', self.P['dt-good']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 2.35], [round(d, 4), 4.3]]
        cam = self.follow(k, b, K, ['X2', 'O1', 'O2'], (230, 205), (64, 62), 32, far=True, safe=(0.08, 0.08, 0.27, 0.3))
        self.add(k, b, K, cam, 'socialV21', 'hero', 'the same second, done right: number two turns and sprints at once',
                 [{'ids': ['X2'], 't0': 2.35, 't1': 4.3}], floor=[self.ring(['X2'], 'defender', 0.05, d, 0.2, 0.0, color=GREEN)], allow=['flight', 'line', 'angle', 'replay', 'contact'])
        self.headline(['*GET BACK* FIRST'], t0 + 0.05, t0 + d - 0.05, size=96, mn=60, dur=1.0)

    def rewind(self):
        k, b = 'rewind', self.P['dt-good']
        d, w = self.d(k), self.w0(k)
        back = 1.3
        hold = w('It') - 0.05
        K = [[round(back * u, 4), round(4.3 + (0.3 - 4.3) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        K += [[round(hold, 4), 0.5], [round(d, 4), 0.56]]
        self.MAIN_FAR = self.fixed(b, ALL, [0.3, 0.5], 196, 50, 32, far=False, safe=(0.05, 0.05, 0.26, 0.3), rest=0.35)
        cam = T.moves(self.MAIN_FAR, [], d, push=0.003)
        fl = [self.ring(['X2'], 'defender', hold, d, 0.3, 0.0, color=GOLD),
              {'painter': 'ghostRoute', 'args': {'id': 'X2', 'from': 'shot', 'to': 'stopped', 'color': GREEN, 'k': 0.8}, 'clip': [round(hold + 0.6, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add(k, b, K, cam, 'tacticalV21', 'tactical', 'time runs back to before the shot: number two at the top is the man best placed to get back (the safety)',
                 [], floor=fl, look='tactical', judge=False, again='the way back to before the shot', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])
        # no callout here: gold ring + ghost route already name the safety (two graphics at most)

    def rim(self):
        k, b = 'rim', self.P['dt-good']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 2.4], [round(d, 4), 6.3]]
        cam = self.follow(k, b, K, ['X2', 'O2', 'O1'], (196, 186), (54, 58), 32, far=True, safe=(0.06, 0.06, 0.27, 0.3), rest=0.35)
        mid = w('The first') - 0.05
        fl = [self.ring(['X2'], 'defender', 0.1, d, 0.25, 0.0, color=GREEN),
              self.zone(FAR_PAINT, GREEN, mid + 1.2, d, 0.18)]
        self.add(k, b, K, cam, 'tacticalV21', 'tactical', 'rule one: the first man back runs to the rim, between the ball and the basket',
                 [{'ids': ['X2', 'O2'], 't0': 2.4, 't1': 6.3}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay'])
        self.headline(['*1* PROTECT THE *RIM*'], t0 + 0.05, t0 + mid + 1.1, size=96, mn=60, dur=1.0)

    def attacker_view(self, k, play, t_from, t_to, ids, text, ok):
        b = self.P[play]
        d = self.d(k)
        K = [[0, t_from], [round(d, 4), t_to]]
        cam = self.follow(k, b, K, ids, (182, 180), (74, 76), 44, far=True, safe=(0.08, 0.08, 0.27, 0.28), rest=0.2)
        fl = [self.zone(FAR_PAINT, GREEN, 0.15, d, 0.2)] if not ok else [self.ring(['O2'], 'attacker', 0.1, d, 0.2, 0.0), self.ring(['X2'], 'defender', 0.1, d, 0.2, 0.0, color=GREEN)]   # open: the empty paint + title (two graphics at most)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'behind the runner, his view of the rim: ' + ('empty, he keeps going' if not ok else 'a defender there, he slows and fades'),
                 [{'ids': ids, 't0': t_from, 't1': t_to}], floor=fl, allow=['flight', 'line', 'angle', 'replay', 'contact'])
        self.headline([text], self.t(k) + 0.05, self.t(k) + d - 0.05, size=96, mn=60, dur=0.8)

    def ball(self):
        k, b = 'ball', self.P['dt-good']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 3.7], [round(d, 4), self.m('dt-good', 'stopped')]]
        cam = self.follow(k, b, K, ['X3', 'O1'], (214, 200), (60, 60), 30, far=True, safe=(0.1, 0.1, 0.28, 0.3), rest=0.3)
        get = w('Get') - 0.1
        fl = [self.ring(['X3'], 'defender', 0.1, d, 0.25, 0.0, color=GREEN)]
        self.add(k, b, K, cam, 'socialV21', 'hero', 'rule two: number three gets in front of the ball, controls the path, the handler slows down',
                 [{'ids': ['X3', 'O1'], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, allow=['line', 'angle', 'flight', 'replay', 'contact'])
        self.headline(['*2* STOP THE *BALL*'], t0 + 0.05, t0 + get, size=96, mn=60, dur=1.0)
        self.layer('gap', t0 + get + 0.05, t0 + d - 0.05, a='O1', b='X3', label='IN FRONT OF THE BALL', tone='good')

    def middle(self):
        k, b = 'middle', self.P['dt-good']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 3.9], [round(d - 0.8, 4), self.m('dt-good', 'organized')], [round(d, 4), self.m('dt-good', 'organized') + 0.2]]
        find = w('then') - 0.1
        cam = self.follow(k, b, K, ['X1', 'X4', 'X5', 'O2', 'O3', 'O4'], (180, 180), (36, 38), 34, far=True, safe=(0.06, 0.06, 0.26, 0.3), rest=0.4, look=0.6, calm=0.6)
        lane = [[-1.9, 9.0], [1.9, 9.0], [1.9, L - 1.0], [-1.9, L - 1.0]]
        fl = [self.zone(lane, GREEN, 0.4, find + 0.2, 0.14),
              {'painter': 'pass', 'args': {'a': 'X4', 'b': 'O2', 'color': GREEN, 'width': 0.05, 'draw': 0.5}, 'clip': [round(find, 3), round(d, 3)], 'in': 0.2, 'out': 0.2},
              {'painter': 'pass', 'args': {'a': 'X5', 'b': 'O4', 'color': GREEN, 'width': 0.05, 'draw': 0.5}, 'clip': [round(find + 0.8, 3), round(d, 3)], 'in': 0.2, 'out': 0.2}]
        self.add(k, b, K, cam, 'tacticalV21', 'aerial', 'rule three from above: the others sprint back through the middle, then pick up the open men; number four takes number two, not his own man',
                 [{'ids': ['X1', 'X4', 'X5'], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay'])
        self.headline(['*3* BACK THROUGH', 'THE *MIDDLE*'], t0 + 0.05, t0 + find - 0.1, size=92, mn=58, dur=1.0)

    def numbers(self):
        k, b = 'numbers', self.P['dt-flat']
        d, t0 = self.d(k), self.t(k)
        K = [[0, 0.0], [round(d, 4), 1.4]]
        cam = self.follow(k, b, K, ['O1', 'O2', 'O3', 'X1', 'X2'], (0, 0), (46, 48), 32, far=False, safe=(0.06, 0.06, 0.26, 0.3), rest=0.35, look=0.6, calm=0.6)
        fl = [{'painter': 'superiority', 'args': {'att': ['O1', 'O2', 'O3'], 'def': ['X1', 'X2']}, 'clip': [0.3, round(d, 3)], 'in': 0.3, 'out': 0.2}]
        self.add(k, b, K, cam, 'tacticalV21', 'tactical', 'three attackers on the break against two defenders back',
                 [{'ids': ['O1', 'O2', 'O3', 'X1', 'X2'], 't0': 0.0, 't1': 1.4}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay'])
        self.layer('numbers', t0 + 0.2, t0 + d - 0.05, att='O', **{'def': 'X'}, dir=-1, label='NUMBERS')

    def flat(self):
        k, b = 'flat', self.P['dt-flat']
        d = self.d(k)
        g = self.m('dt-flat', 'gather')
        K = [[0, 1.4], [round(d - 0.5, 4), g], [round(d, 4), g + 0.12]]
        cam = self.follow(k, b, K, ['O1', 'O2', 'O3', 'X1', 'X2'], (0, 6), (48, 52), 32, far=False, safe=(0.06, 0.06, 0.26, 0.3), rest=0.35, look=0.6, calm=0.6)
        fl = [{'painter': 'pass', 'args': {'a': 'X1', 'b': 'X2', 'color': RED, 'width': 0.05, 'draw': 0.3, 'why': 'side by side: the gap between them is the way to the rim', 'error': True},
               'clip': [0.2, round(clip_at(K, self.m('dt-flat', 'split')) + 0.2, 3)], 'in': 0.2, 'out': 0.2},
              self.ring(['O1'], 'handler', 0.2, d, 0.2, 0.0)]
        self.add(k, b, K, cam, 'tacticalV21', 'tactical', 'the two stand side by side; the ball attacks the gap and splits them, the rim is open (the film stops at the take-off)',
                 [{'ids': ['O1', 'X1', 'X2'], 't0': 1.4, 't1': g}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay'])

    def tandem(self):
        k, b = 'tandem', self.P['dt-tandem']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 0.0], [round(d, 4), 7.6]]
        cam = self.follow(k, b, K, ['O1', 'O2', 'O3', 'X1', 'X2'], (0, -8), (50, 52), 32, far=False, safe=(0.06, 0.06, 0.26, 0.3), rest=0.35, look=0.7, calm=0.7)
        top = w('Top') - 0.1
        swap = w('On the') - 0.05
        buy = w('Buy') - 0.1
        fl = [self.ring(['X3', 'X4'], 'defender', buy, d, 0.25, 0.0, color=GREEN)]
        self.add(k, b, K, cam, 'tacticalV21', 'tactical', 'one up, one back: the top man stops the ball, the bottom man has the rim; on the pass to the wing they swap; help arrives',
                 [{'ids': ['O1', 'O2', 'X1', 'X2'], 't0': 0.0, 't1': 7.6}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay'])
        self.headline(['ONE *UP*, ONE *BACK*'], t0 + 0.05, t0 + top - 0.05, size=96, mn=60, dur=1.0)
        self.callout('X1', 'BALL', t0 + top, t0 + swap)
        self.callout('X2', 'RIM', t0 + top + 0.4, t0 + swap)
        self.callout('X2', 'BALL', t0 + swap + 0.6, t0 + buy - 0.05)
        self.callout('X1', 'ROTATE', t0 + swap + 1.0, t0 + buy - 0.05)

    def foul(self):
        k, b = 'foul', self.P['dt-foul']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        c = self.m('dt-foul', 'contact')
        hit = w('contact') + 0.1
        K = [[0, 0.3], [round(hit, 4), c], [round(hit + 0.12, 4), c + 0.01], [round(d, 4), c + 0.012]]
        cam = T.moves(self.fixed(b, ['O2', 'X4'], [0.6, 1.2, 1.7, 2.09], 104, 58, 30, far=False, safe=(0.12, 0.12, 0.3, 0.3), rest=0.3, rims=False), [], d, push=0.004)
        card = w('is a') - 0.1
        fl = [self.ring(['X4'], 'error', hit - 0.2, d, 0.2, 0.0, color=RED)]
        self.add(k, b, K, cam, 'socialV21', 'hero', 'beaten on the break, number four comes from behind and puts his arm across the runner with no play on the ball; frozen at the contact',
                 [{'ids': ['O2', 'X4'], 't0': 0.3, 't1': c + 0.012}], floor=fl, calm=[self.calm(['O2', 'X4'], hit, d + 0.3, 0.55)], allow=['line', 'angle', 'flight', 'replay', 'contact', 'speed'])
        self.headline(['DON\'T *GRAB*'], t0 + w('don\'t') - 0.1, t0 + card - 0.1, size=104, mn=64, dur=1.0)
        self.layer('ruleCard', t0 + card, t0 + d - 0.05, title='Disruptive foul', lines=['No play on the ball', '2 free throws + their ball'],
                   source='FIBA Official Basketball Rules 2026, Art. 37', tone='error')

    def replay(self):
        k, b = 'replay', self.P['dt-good']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 1.5], [round(d, 4), 9.6]]
        cam = self.follow(k, b, K, ['X2', 'X3', 'O1', 'O2', 'X4'], (200, 186), (60, 56), 34, far=True, safe=(0.06, 0.06, 0.27, 0.3), rest=0.3)
        one = w('One') - 0.1
        fl = [self.ring(['X2'], 'defender', 0.3, d, 0.25, 0.0, color=GREEN)]
        self.add(k, b, K, cam, 'socialV21', 'hero', 'the same play done right, whole: number two reacts at once, rim, ball, middle',
                 [{'ids': ['X2', 'X3', 'O1'], 't0': 1.5, 't1': 9.6}], floor=fl, allow=['flight', 'line', 'angle', 'replay', 'contact', 'speed'])
        self.layer('reactionClock', t0 + w('Number') - 0.1, t0 + one - 0.05, **{'from': 2.35, 'stop': 2.35 + 0.2, 'label': 'REACTION #2', 'tone': 'good'})
        self.callout('X2', 'RIM', t0 + one, t0 + w('one stops') - 0.1)   # the ring stays on #2; one callout at a time
        self.callout('X3', 'BALL', t0 + w('one stops') - 0.05, t0 + d - 0.05)

    def recap(self):
        k, b = 'recap', self.P['dt-good']
        d, w, t0 = self.d(k), self.w0(k), self.t(k)
        K = [[0, 9.6], [round(d, 4), 9.95]]
        cam = T.moves(self.fixed(b, ['X2', 'X3', 'O1', 'O2', 'X4', 'X1', 'O3'], [9.6, 9.95], 196, 50, 30, safe=(0.05, 0.05, 0.3, 0.3), rest=0.45), [], d, push=0.003)
        self.add(k, b, K, cam, 'tacticalV21', 'aerial', 'from above, organized: one at the rim, one on the ball, the rest matched up', [{'ids': ALL, 't0': 9.6, 't1': 9.95}],
                 floor=[self.ring(['X2', 'X3'], 'defender', 0.2, d, 0.3, 0.0, color=GREEN)], look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'])
        rel = lambda s, a: round(self.say(s, a=a) - self.say('Remember:'), 3)
        # the three rules as a title without a plate (house rule), one line per spoken rule
        self.L.append({'type': 'headline', 't0': round(t0 + w('protect') - 0.1, 3), 't1': round(t0 + d - 0.05, 3), 'args': {
            'lines': ['*1* PROTECT THE RIM', '*2* STOP THE BALL', '*3* BACK THROUGH THE MIDDLE'], 'plate': False,
            'at': [0.0, round(rel('stop', 99) - rel('protect', 98.5), 3), round(rel('get', 100.5) - rel('protect', 98.5), 3)],
            'auto': {'size': 72, 'min': 48, 'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 2.0}}})

    def end(self):
        k, b = 'end', self.P['dt-good']
        d, t0 = self.d(k), self.t(k)
        K = [[0, 8.6], [round(d, 4), 9.95]]
        cam = self.follow(k, b, K, ['X2', 'X3', 'O1'], (220, 200), (64, 62), 36, far=True, safe=(0.1, 0.1, 0.3, 0.3), rest=0.3)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'the organized defence, slow and clean, under the logo', [{'ids': ['X2'], 't0': 8.6, 't1': 9.95}], allow=['line', 'angle', 'replay', 'flight', 'contact'])
        self.headline(['*SAVE* IT · FOLLOW *E2A*'], t0 + 0.05, self.S['end']['mark'] - 0.05, size=92, mn=60, dur=1.5)
        self.L.append({'type': 'mark', 't0': round(self.S['end']['mark'], 3), 't1': round(self.t('last'), 3), 'args': {}})

    # ------------------------------------------------------------------ subtitles from the words: phrase groups, two lines of 32 at most
    def subtitles(self):
        stop = self.S['voice_end']
        W = [x for x in self.words if x['end'] <= stop + 0.05]
        groups, cur = [], []
        for x in W:
            cur.append(x)
            txt = ' '.join(y['word'] for y in cur)
            if x['word'][-1] in '.?!:' or (x['word'][-1] == ',' and len(txt) > 22) or len(txt) > 52:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        i = 0
        while i < len(groups):                                   # a group shorter than 0.8 s joins its neighbour (if two lines still hold it)
            g = groups[i]
            if g[-1]['end'] - g[0]['start'] < 0.8 and len(groups) > 1:
                ends = g[-1]['word'][-1] in '.?!'                 # the end of a sentence stays with its sentence
                j = i - 1 if (ends and i > 0) or i + 1 >= len(groups) else i + 1
                a, b = sorted((i, j))
                if len(' '.join(y['word'] for y in groups[a] + groups[b])) <= 64:
                    groups[a:b + 1] = [groups[a] + groups[b]]
                    i = max(0, a - 1)
                    continue
            i += 1
        cues = []
        for g in groups:
            words = [y['word'] for y in g]
            txt = ' '.join(words)
            if len(txt) > 30:
                best = min(range(1, len(words)), key=lambda i: abs(len(' '.join(words[:i])) - len(' '.join(words[i:]))))
                txt = ' '.join(words[:best]) + '\n' + ' '.join(words[best:])
            cues.append({'t0': round(g[0]['start'] - 0.05, 3), 't1': round(g[-1]['end'] + 0.2, 3), 'text': txt})
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        return {'type': 'subtitles', 't0': 0, 't1': round(self.t('last'), 3), 'args': {'cues': cues}}

    def edit(self):
        for f in (self.hook, self.error, self.pov_, self.complain, self.first, self.rewind, self.rim):
            f()
        m = self.m
        self.attacker_view('open', 'dt-watch', m('dt-watch', 'ahead') - 0.4, m('dt-watch', 'ahead_c') + 0.4, ['O2', 'X2'], '*OPEN* RIM', False)
        self.attacker_view('shut', 'dt-good', 5.2, 7.4, ['O2', 'X2'], 'RIM *TAKEN*', True)
        for f in (self.ball, self.middle, self.numbers, self.flat, self.tandem, self.foul, self.replay, self.recap, self.end):
            f()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        layers = [] if self.clean else self.L + [self.subtitles()]
        if self.clean:
            self.subtitles()
            layers = [x for x in self.L if x['type'] == 'mark']
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': layers}

    def check(self):
        out = []
        for s in self.shots:
            dur = s['play']['duration']
            if max(y for _, y in s['time']) > dur + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        fl = self.shots[self.at['flat']]['time']
        if max(y for _, y in fl) >= self.m('dt-flat', 'layup'):
            out.append('flat: the layup is inside the shot (its flight does not clear the iron in this engine: stop at the take-off)')
        return out

    def facts(self):
        """every number that is written or said, measured on the drawn bodies"""
        w, g, f = self.P['dt-watch'], self.P['dt-good'], self.P['dt-flat']
        dist = lambda b, i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        rw = self.m('dt-watch', 'react.X2')
        ahead = lambda b, t: round((b.at('O2', t)[1] - b.at('X2', t)[1]), 2)
        back = lambda b, t: sum(1 for x in ALL if x[0] == 'X' and b.at(x, t)[1] > max(b.at(o, t)[1] for o in ALL if o[0] == 'O') + 0.5)
        return {'watch_reaction_s': round(rw - 2.35, 2), 'good_reaction_s': 0.2,
                'watch_O2_ahead_of_X2_at_reaction_m': ahead(w, rw), 'watch_O2_ahead_of_X2_at_catch_m': ahead(w, self.m('dt-watch', 'ahead_c')),
                'good_X2_ahead_of_O2_at_same_time_m': -ahead(g, rw), 'watch_X2_to_O2_at_catch_m': dist(w, 'X2', 'O2', self.m('dt-watch', 'ahead_c')),
                'watch_defenders_between_runner_and_rim_at_catch': back(w, self.m('dt-watch', 'ahead_c')),
                'good_defenders_between_runner_and_rim_at_6s': back(g, 6.0),
                'good_X3_to_O1_when_stopped_m': dist(g, 'X3', 'O1', self.m('dt-good', 'stopped')),
                'flat_gap_X1_X2_at_gap_m': dist(f, 'X1', 'X2', self.m('dt-flat', 'gap'))}


def _way(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * T.ease((t - a) / max(1e-6, b - a))
    return keys[-1][1]


def srt(cues):
    def at(t):
        t = max(0.0, t)
        ms = int(round(t * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    return '\n'.join(f"{i}\n{at(q['t0'])} --> {at(q['t1'])}\n{q['text']}\n" for i, q in enumerate(cues, 1))


def cube_off(shots):
    """`cube: false` on every shot whose camera is high (> 7.5 m) with the hanging cube over the centre circle inside the lens: seen from
    above it covers the far half of the floor (in V001 it hid #2 in the error shot). Low shots keep it."""
    import math
    for s in shots:
        for k in s.get('camera', []):
            r = k.get('rig', {})
            if r.get('type') != 'orbit' or not isinstance(r.get('target'), list):
                continue
            y, p = math.radians(r['yaw']), math.radians(r['pitch'])
            f = (math.sin(y) * math.sin(p), -math.cos(y) * math.sin(p), -math.cos(p))
            c = [r['target'][i] - f[i] * r['dist'] for i in range(3)]
            if c[2] <= 7.5:
                continue
            seen = False
            for cz in (7.8, 9.4, 10.6):
                d = (0 - c[0], 14 - c[1], cz - c[2]); n = math.sqrt(sum(x * x for x in d))
                if math.degrees(math.acos(max(-1, min(1, sum(d[i] * f[i] for i in range(3)) / n)))) < r['fov'] / 2:
                    seen = True
                    break
            if seen:
                s['cube'] = False
                break
    for s in shots:   # banners under the roof (y -12.6 and 40.6, 11.2 m up): a camera behind one (beyond its plane) sees its letters mirrored
        for k in s.get('camera', []):
            r = k.get('rig', {})
            if r.get('type') != 'orbit' or not isinstance(r.get('target'), list):
                continue
            y, p = math.radians(r['yaw']), math.radians(r['pitch'])
            f = (math.sin(y) * math.sin(p), -math.cos(y) * math.sin(p), -math.cos(p))
            c = [r['target'][i] - f[i] * r['dist'] for i in range(3)]
            hit = False
            for by in (-12.6, 40.6):
                for bx in (-8.2, -4.1, 0, 4.1, 8.2):
                    d = (bx - c[0], by - c[1], 11.2 - c[2]); n = math.sqrt(sum(x * x for x in d))
                    if (c[1] < by if by < 0 else c[1] > by) and math.degrees(math.acos(max(-1, min(1, sum(d[i] * f[i] for i in range(3)) / n)))) < r['fov'] / 2:
                        hit = True
            if hit:
                s['banners'] = False
                break
    return shots


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/transition.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    S, words = O.load(a.story)
    r = Reel(S, a.anim, words, a.clean)
    e = r.edit()
    cube_off(e['shots'])
    bad = r.check()
    print('\n'.join('CHECK ' + b for b in bad) or 'CHECK nothing found')
    print('FACTS', json.dumps(r.facts()))
    if a.check:
        sys.exit(1 if bad else 0)
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(srt(r.cues))
    print(f"{a.out}: {sum(s['duration'] for s in e['shots']):.2f} s, {len(e['shots'])} shots")


if __name__ == '__main__':
    main()
