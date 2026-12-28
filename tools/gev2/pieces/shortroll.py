#!/usr/bin/env python3
"""THE SHORT ROLL REEL: a ball screen whose danger is NOT the ball handler (format made for "E2A_SHORT_ROLL_BASELINE_CUT_V001", owner brief 27 Dec 2026, 2D board reference).
One play (entry and return, ball screen, short roll, baseline cut, the low man steps up, extra pass, lay-up: tools/gev2/tactics/scenarios/srbc/gev2-srbc.json), one voice take, Graphics Engine V3.
Reusable for any pick and roll that is won by the screener's read (short roll to the dunker, to the corner, short roll vs blitz): the cast is in the story (`cast`), the moments come from the play marks.

    python3 tools/gev2/pieces/shortroll.py tools/gev2/pieces/stories/short-roll-cut.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/shortroll.py <story> --anim DIR --check

SHOTS   hook (cinematic: the short roll catches, the low man steps up, frozen with the cutter behind him) - rewind (time runs back under the main camera) -
        setup (main tactical camera, ten men: entry and return pass, the big leaves the corner, the ball screen hits) - roll (closer: frozen as the screen is used; the roll and the
        baseline cut are drawn hollow, then run) - help (same moment again from the baseline side, slower: the cutter's defender leaves him for the roller; frozen, the cutter is open) -
        pass (the extra pass over the help) - finish (the lay-up from the floor, slow) - lesson (from above, frozen at the decision: BALL or RIM) - end (the pass and the finish again, slow, logo).
RULES   gold = the attacker who matters, ice = defence, red = only the defender who loses his place; hollow = what has not happened yet; dashes = passes only; every line follows the drawn
        bodies; never more than two graphics at once; titles are `headline` layers placed by tools/gev2/pieces/placement.py (never over players, ball, rim or floor graphics).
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
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = 30
ALL = RD.ALL
ORDER = ['hook', 'rewind', 'setup', 'roll', 'help', 'pass', 'finish', 'lesson', 'end', 'last']
WHITE, GOLD, RED = '#FFFFFF', '#C9A24D', '#E5484D'
SAFE = (0.04, 0.04, 0.215, 0.3)          # left, right, top, bottom of the picture kept free (titles above, subtitles below)
CAST = {'ball': 'O1', 'wing': 'O2', 'screener': 'O5', 'cutter': 'O3', 'corner': 'O4', 'on_ball': 'X1', 'big': 'X5', 'helper': 'X3'}


class Reel:
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        self.order = [k for k in ORDER if k in self.cut]                    # a trial may leave out the rewind (cut straight from the hook into the screen)
        assert self.order in (ORDER, [k for k in ORDER if k != 'rewind']), f'the table `cut` needs these shots in this order: {ORDER} (rewind may be left out)'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, c, M = self.b, self.c, self.M
        a = S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.2, 2.4, 3.5, 4.4], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        six = [c['ball'], c['screener'], c['cutter'], c['on_ball'], c['big'], c['helper']]
        self.NEAR = T.fit(b.crowd(six, [M['pnr.set'], M['use.shoulder'], M['feed.catch'], M['extra.release']], rim=True), a[0], a[1] + 3, a[2], SAFE, rest=0.12)
        d = S['cams']['detail']
        self.DETAIL = T.fit(b.crowd([c['screener'], c['cutter'], c['helper'], c['big'], c['ball']], [M['tag'] - 0.1, M['feed.catch'], M['extra.release']], rim=True), d[0], d[1], d[2], SAFE, rest=0.14)
        self.WIN = T.fit(b.crowd([c['screener'], c['cutter'], c['helper'], c['big']], [M['extra.release'], M['extra.catch'], M['finish.release']], rim=True), S['cams'].get('win', a[0]), a[1] + 4, a[2], SAFE, rest=0.12)

    # ---- helpers
    def d(self, k):
        return (self.cut[self.order[self.order.index(k) + 1]] - self.cut[k]) / FPS

    def t(self, k):
        return self.cut[k] / FPS

    def say(self, first, last=None, a=0.0):
        return RD.Film.say(self, first, last, a)

    def pos(self, i, t):
        return [round(float(x), 2) for x in self.b.at(i, t)[:2]]

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        if self.clean:
            more = {q: v for q, v in more.items() if q not in ('floor', 'fx', 'calm')}
        b = self.b
        over = {**self.look, 'court': RD.FLOOR if style == 'socialV21' else RD.BOARD}
        s = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': style, 'overrides': over, 'fps': FPS, 'shotClock': b.play.get('shotClock', 14),
             'duration': round(self.d(k), 4), 'time': [[round(x, 4), round(y, 4)] for x, y in K], 'camera': cam,
             'cam': {'role': role, 'beat': k, 'why': why, 'essential': list(ess), **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}
        if self.S.get('numbers'):
            s['players'] = {pid: {'num': str(n)} for pid, n in self.S['numbers'].items()}
        if k in self.S.get('tiers', {}):
            s['tier'] = self.S['tiers'][k]
        self.at[k] = len(self.shots)
        self.shots.append(s)
        return s

    def ring(self, ids, state, a, z, i=0.25, o=0.25):
        return {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}

    def line(self, a, b, z0, z1, color=WHITE, w=0.045, dash=None, draw=0.35):
        args = {'a': a, 'b': b, 'color': color, 'width': w, 'draw': draw}
        if dash is not None:
            args['dash'] = dash
        return {'painter': 'pass', 'args': args, 'clip': [round(z0, 3), round(z1, 3)], 'in': 0.15, 'out': 0.25}

    def calm(self, players, a, z, k=0.55):
        return {'clip': [round(a, 3), round(z, 3)], 'players': players, 'k': k, 'in': 0.5, 'out': 0.5}

    # ---- 1 the hook: the short roll catches, the low man steps up, the picture stops with the cutter behind him
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        f = round(M['extra.release'] - 0.03, 4)
        K = [[0, round(M['feed.release'] - 0.35, 4)], [1.0, round(M['feed.catch'] - 0.05, 4)], [round(d - 0.75, 4), f], [d, round(f + 0.003, 4)]]
        self.hook_end = K[-1][1]
        a = self.S['cams']['hook']
        need = [(0, {'ids': [c['screener'], c['helper'], c['cutter'], c['ball']], 'ball': True, 'rim': True, 'safe': (0.06, 0.06, 0.25, 0.26), 'rest': 0.25}),
                (d - 0.8, {'ids': [c['screener'], c['helper'], c['cutter']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.26), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fl = [self.ring([c['screener']], 'handler', 0.85, d - 0.7, 0.3, 0.2),
              self.ring([c['cutter']], 'open', d - 0.75, d, 0.3, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the short roll catches in the middle, the low man steps up to him, the picture stops with the cutter alone behind the help',
                 [{'ids': [c['screener'], c['helper'], c['cutter']], 't0': K[0][1], 't1': f}], floor=fl, calm=[self.calm([c['screener'], c['helper'], c['cutter']], 0.3, d + 0.3, 0.5)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 time runs back to the first picture under the main camera
    def rewind(self):
        d, p1 = self.d('rewind'), self.hook_end
        p0 = self.S.get('setup_from', 0.15)
        K = [[round(d * u, 4), round(p1 + (p0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind', K, T.moves(self.MAIN, [], d, push=0.003), 'tacticalV21', 'tactical', 'time runs back to the start of the play', [], look='tactical', judge=False,
                 again='the way back to the start', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    # ---- 3 ten men: entry and return pass, the big leaves the corner and screens the ball defender
    def setup(self):
        b, c, d, t0, M = self.b, self.c, self.d('setup'), self.t('setup'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.S.get('setup_from', 0.15)
        hit = M['contact.pnr']
        hw = w('screen.') + 0.05                              # the screen hits on "screen"
        p1 = round(hit + 0.06, 4)
        K = [[0, p0], [round(hw, 4), hit], [round(d, 4), round(hit + (d - hw) * 0.9, 4)]]
        self.setup_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        fl = [self.line(c['ball'], c['wing'], cc(M['entry.release']) - 0.05, cc(M['entry.catch']) + 0.35, WHITE, 0.04),
              self.line(c['wing'], c['ball'], cc(M['back.release']) - 0.05, cc(M['back.catch']) + 0.3, WHITE, 0.04)]
        fl = [x for x in fl if x['clip'][0] >= 0]                            # a pass before the first picture of the shot is not drawn
        fl += [{'painter': 'route', 'args': {'id': c['screener'], 'from': max(M['pnr.start'], p0), 'to': M['pnr.set'], 'color': GOLD}, 'clip': [round(max(0.0, cc(M['pnr.start']) + 0.2), 3), round(cc(hit) + 0.1, 3)], 'in': 0.3, 'out': 0.25},
              {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['on_ball'], 't': hit, 'held': 0.6}, 'clip': [round(cc(hit) - 0.02, 3), round(d, 3)], 'in': 0.05, 'out': 0.2}]
        self.add('setup', K, T.moves(self.MAIN, [(cc(M['pnr.set']) - 0.6, d + 0.3, self.NEAR)], d, push=0.004), 'tacticalV21', 'tactical',
                 'ten men: the ball goes to the wing and back, the big leaves the corner through the lane and screens the ball defender',
                 ([{'ids': ALL, 't0': p0, 't1': M['back.catch']}] if p0 < M['back.catch'] else []) + [{'ids': [c['ball'], c['screener'], c['on_ball']], 't0': max(p0, M['back.catch']), 't1': p1}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='after the rewind: the play from its first second, under the main camera' if 'rewind' in self.cut else 'straight after the hook: the ball screen that made it, under the main camera')

    # ---- 4 the roll and the cut: frozen as the screen is used, both ways drawn hollow, then they run
    def roll(self):
        b, c, d, t0, M = self.b, self.c, self.d('roll'), self.t('roll'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.setup_end
        f = round(max(p0 + 0.21, M['use.shoulder'] - 0.12), 4)
        go = w('baseline.') - 0.55                               # the bodies run again before the end of the sentence
        K = [[0, p0], [0.5, f], [round(go, 4), round(f + 0.004, 4)], [round(d, 4), round(M['feed.catch'] - 0.02, 4)]]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['screener'], 'from': f, 'to': M['feed.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(w('rolls') - 0.15, 3), round(d, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': f, 'to': M['extra.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(w('cuts') - 0.2, 3), round(d, 3)], 'in': 0.3, 'out': 0.2}]
        self.add('roll', K, T.moves(self.NEAR, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'frozen as the ball handler comes off the screen: the short roll to the middle and the cut along the baseline are drawn hollow, then both run',
                 [{'ids': [c['ball'], c['screener'], c['cutter'], c['helper'], c['big']], 't0': p0, 't1': M['feed.catch']}], floor=fl,
                 calm=[self.calm([c['ball'], c['screener'], c['cutter'], c['helper'], c['big'], c['on_ball']], 0.2, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay'],
                 again='the short roll the hook showed, now from the screen on, with both ways drawn before they happen')

    # ---- 5 the help: the same moment again from the baseline side, slower; the cutter's defender leaves him; frozen, the cutter is behind him
    def help(self):
        b, c, d, t0, M = self.b, self.c, self.d('help'), self.t('help'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = round(M['tag'] - 0.25, 4)
        f = round(M['extra.release'] - 0.03, 4)
        stop = w('three', a=self.say('collapses'))
        K = [[0, p0], [round(stop, 4), f], [round(d, 4), round(f + 0.004, 4)]]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'helpCommit', 'args': {'d': c['helper'], 'man': c['cutter'], 't0': M['tag'] - 0.1, 't1': f, 'ball': c['screener']}, 'clip': [round(w('collapses') - 0.15, 3), round(stop + 0.1, 3)], 'in': 0.3, 'out': 0.2},
              self.ring([c['cutter']], 'open', stop + 0.1, d, 0.3, 0.0),
              {'painter': 'closeoutDistance', 'args': {'d': c['helper'], 'o': c['cutter']}, 'clip': [round(w('behind') - 0.05, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('help', K, T.moves(self.DETAIL, [], d, push=0.003), 'tacticalV21', 'detail',
                 'from the baseline side, slower: the roller catches, the cutter\'s defender leaves him and steps up; frozen, the cutter is alone behind the help',
                 [{'ids': [c['screener'], c['helper'], c['cutter'], c['big']], 't0': p0, 't1': f}], floor=fl,
                 calm=[self.calm([c['screener'], c['helper'], c['cutter'], c['big']], 0.0, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the short roll again from the baseline side, slower: now the help is the idea')

    # ---- 6 the extra pass over the help
    def pas(self):
        b, c, d, t0, M = self.b, self.c, self.d('pass'), self.t('pass'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        rel, cat = M['extra.release'], M['extra.catch']
        go = w('extra') + 0.02
        p0 = round(rel - 0.03, 4)
        K = [[0, p0], [round(go, 4), rel], [round(d, 4), round(rel + (d - go) * 0.95, 4)]]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'passWindow', 'args': {'a': c['screener'], 'b': c['cutter'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [round(go - 0.3, 3), round(cc(cat) + 0.12, 3)], 'in': 0.3, 'out': 0.15}]
        self.add('pass', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'the extra pass over the help to the cutter behind it; the window closes at the catch',
                 [{'ids': [c['screener'], c['cutter'], c['helper']], 't0': p0, 't1': min(cat + 0.2, K[-1][1])}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'],
                 again='the moment the hook stopped on, now it goes on: the pass')

    # ---- 7 the finish, slow, from the floor
    def finish(self):
        b, d, a = self.b, self.d('finish'), self.S['cams']['finish']
        net = self.say('two.', 'two.') + 0.05 - self.t('finish')  # the ball drops through the ring just after "two" (the swish in the pause, never over the word)
        sp = self.S.get('finish_speed', 0.95)
        p0 = round(b.make - net * sp, 3)
        assert p0 >= self.M['extra.catch'] - 0.3, 'finish: the shot would start before the catch'
        K = [[0, p0], [round(d, 4), round(p0 + d * sp, 4)]]
        cc = lambda t: clip_at(K, t)
        need = [(0, {'ids': [b.finisher], 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}), (cc(b.shot['t0']), {'ids': [b.finisher], 'rim': True, 'extra': b.arc(b.shot['t0'], b.make), 'safe': (0.07, 0.07, 0.22, 0.24), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (cc(b.make), a['yaw'][1])], [(0, a['pitch'][0]), (cc(b.make), a['pitch'][1])], [(0, a['fov'])], look=0.2, calm=0.35)
        self.add('finish', K, cam, 'socialV21', 'hero', 'the advantage becomes a basket: catch on the move, lay-up, net', [{'ids': [b.finisher], 't0': p0, 't1': b.make}], allow=['line', 'angle', 'replay', 'flight'],
                 again='the catch of the pass, now from the floor')

    # ---- 8 from above, frozen at the decision: the helper between BALL and RIM
    def lesson(self):
        b, c, d, t0, M = self.b, self.c, self.d('lesson'), self.t('lesson'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        f = round(M['extra.release'] - 0.03, 4)
        K = [[0, f], [round(d, 4), round(f + 0.004, 4)]]
        a = self.S['cams']['lesson']
        ball = self.pos(c['screener'], f)
        rim = [0.0, 1.0]
        hp = self.pos(c['helper'], f)
        ballw = [round(ball[0] + 1.5, 2), round(ball[1] - 0.1, 2)]         # beside the roller, on the empty side (engine +x = viewer's left), clear of the subtitles
        rimw = [round(-1.9, 2), 1.45]                                        # beside the rim, the side nobody stands on
        five = [c['screener'], c['cutter'], c['helper'], c['big'], c['ball'], c['on_ball']]
        P = list(b.crowd(five, [f], rim=True))
        for x, y in (ballw, rimw):
            P += [[x - 0.8, y, 0.0], [x + 0.8, y, 0.0]]
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.35), [], d, push=0.003)
        fl = [self.ring([c['helper']], 'helper', w('Make') - 0.1, d, 0.3, 0.0),
              {'painter': 'floorWord', 'args': {'at': ballw, 'text': 'BALL', 'size': 0.55}, 'clip': [round(w('ball', a=self.say('stopping')) - 0.1, 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'lesson'},
              {'painter': 'floorWord', 'args': {'at': rimw, 'text': 'RIM', 'size': 0.55}, 'clip': [round(w('rim.') - 0.1, 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'lesson'}]
        self.add('lesson', K, cam, 'tacticalV21', 'aerial', 'from above, frozen at the decision: the help between the ball and the rim; BALL and RIM written where they are', [{'ids': five, 't0': f, 't1': f}],
                 floor=fl, calm=[self.calm([c['screener'], c['helper'], c['cutter']], 0.0, d + 0.3, 0.6)], look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'],
                 again='the decision from above, frozen: the lesson')

    # ---- 9 the pass and the finish again, slow, clean: the logo
    def end(self):
        b, c, d, a, M = self.b, self.c, self.d('end'), self.S['cams']['end'], self.M
        p0 = round(M['extra.release'] - 0.4, 4)
        K = [[0, p0], [round(d, 4), round(min(p0 + d * 0.48, b.play['duration'] - 0.05), 4)]]
        need = [(0, {'ids': [c['screener'], c['helper'], c['cutter']], 'rim': True, 'safe': (0.1, 0.1, 0.3, 0.3), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.3, calm=0.45)
        self.add('end', K, cam, 'socialV21', 'hero', 'the extra pass and the finish again, slow and without graphics, under the logo', [{'ids': [c['screener'], c['cutter']], 't0': p0, 't1': K[-1][1]}],
                 allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the extra pass as the last picture')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, at=None, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': at or [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6, **k}
        L = [H(Ti['hook'], 0.08, t(self.order[1]) - 0.05, {'size': 112, 'min': 80, 'prefer': 'top', 'align': ['left', 'center', 'right'], 'pad': 6}, [0.0, round(s(S.get('hook_word', 'dangerous')) - 0.1, 3)]),
             H(Ti['screen'], s('One') - 0.1, t('roll') - 0.05, A(size=66, min=46)),
             H(Ti['roll'], max(s('Five') - 0.1, t('roll') + 0.02), s('cuts') - 0.05, A(size=66, min=46)),          # off before the second hollow route: two graphics at most
             H(Ti['help'], s('collapses') - 0.1, s('behind') - 0.1, A(size=66, min=46)),                            # off when the distance is drawn
             H(Ti['pass'], t('pass') + 0.02, t('finish') - 0.05, A(size=66, min=46)),
             H(Ti['lesson'], s('key?') - 0.08, s('ball', a=s('stopping')) - 0.12,                                    # off when BALL / RIM are written on the floor
                A(size=92, min=50, min_dur=1.2, fallback={'lines': [Ti['lesson'][-1]], 'size': 70, 'min': 50}))]
        for who, text, a0, a1 in S['labels']:                                          # numbers one after the other with the words (never more than two graphics), in film seconds
            L.append({'type': 'callout', 't0': round(a0, 3), 't1': round(a1, 3), 'args': {'on': who, 'text': text, 'dx': 0.06, 'dy': -0.07}})
        e = S['end']
        L.append({'type': 'mark', 't0': round(e['mark'], 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
        cues, a = [], 0.0
        for first, last, text in S['subs']:
            x = s(first, a=a)
            y = s(first, last, a=a)
            cues.append({'t0': round(x - 0.05, 3), 't1': round(y + 0.15, 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(t('last'), 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        self.hook(), 'rewind' in self.cut and self.rewind(), self.setup(), self.roll(), self.help(), self.pas(), self.finish(), self.lesson(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        L = self.layers()
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else L}

    def check(self):
        out, b, M = [], self.b, self.M
        k = self.at['finish']
        if clip_at(self.shots[k]['time'], b.make) > self.d('finish') - 0.15:
            out.append('finish: the ball goes in after the end of the shot')
        pk = self.shots[self.at['pass']]['time']
        if abs(self.t('pass') + clip_at(pk, M['extra.release']) - self.say('extra')) > 0.25:
            out.append('pass: the ball does not leave the hands on "extra"')
        sk = self.shots[self.at['setup']]['time']
        if abs(self.t('setup') + clip_at(sk, M['contact.pnr']) - self.say('screen.')) > 0.3:
            out.append('setup: the screen does not hit on "screen"')
        for kk in ('roll', 'help'):                                                    # time never runs slower than 0.4 x outside a freeze
            K = self.shots[self.at[kk]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.4:
                    out.append(f'{kk}: slow motion {v:.2f} x under 0.4 x ({x0:.2f}-{x1:.2f} s)')
        K = self.shots[self.at['setup']]['time']
        for (x0, y0), (x1, y1) in zip(K, K[1:]):
            v = (y1 - y0) / max(1e-6, x1 - x0)
            if v > 1.35:
                out.append(f'setup: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'helper_to_roller_at_extra_release_m': dist(c['helper'], c['screener'], M['extra.release']),
                'helper_to_cutter_at_extra_release_m': dist(c['helper'], c['cutter'], M['extra.release']),
                'helper_to_cutter_at_catch_m': dist(c['helper'], c['cutter'], M['extra.catch']),
                'nearest_defender_at_catch_m': round(min(math.dist(b.at(x, M['extra.catch'])[:2], b.at(c['cutter'], M['extra.catch'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'catch_to_rim_m': round(math.dist(b.at(c['cutter'], M['extra.catch'])[:2], T.HOOP[:2]), 2),
                'roller_catch_to_rim_m': round(math.dist(b.at(c['screener'], M['feed.catch'])[:2], T.HOOP[:2]), 2)}


def load(path):
    here = os.path.dirname(os.path.abspath(path))
    s = json.load(open(path))
    w = json.load(open(os.path.join(here, s['words'])))
    w = w['words'] if isinstance(w, dict) else w
    return s, [{'word': x.get('word', x.get('text')), 'start': x['start'], 'end': x['end']} for x in w]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/shortroll.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays')
    a = ap.parse_args()
    RD.FIRST = a.plays
    S, words = load(a.story)
    r = Reel(S, a.anim, words, a.clean)
    e = r.edit()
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
        open(a.srt, 'w').write(RD.srt(r.cues))
    print(f"{a.out}: {sum(s['duration'] for s in e['shots']):.2f} s, {len(e['shots'])} shots")


if __name__ == '__main__':
    main()
