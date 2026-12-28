#!/usr/bin/env python3
"""THE SHORT ROLL REEL, V002 (owner brief 28 Dec 2026 "V002 MASTER": perfect V001, basketball first). Same play family, same look, new edit:

    python3 tools/gev2/pieces/shortroll2.py tools/gev2/pieces/stories/short-roll-cut-v2.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]

What changes against shortroll.py (V001, kept untouched for its re-renders):
- ONE PLAY CLOCK. The main action (setup -> roll -> read -> play) runs on one forward play timeline: each shot starts at the play second where the previous ended, so the
  shot clock never goes back. It is shown only there. The hook (a teaser of the future), the rewind, the analysis from above and the replay have no clock; the replay says REPLAY.
- THE KEY SHOT (roll): one camera with the ball, the roller, the cutter, the drop big (15) and the basket together, never cut at the start of an action.
- THE READ: the help commits to the roller (13 on 5), the cutter's floor is a live free-space disc (`room`, it shrinks as defenders come: no invented metres), 15's rotation
  to the rim is drawn hollow in defence colour before it happens.
- PASS + FINISH in one uncut shot (pass, 15's late rotation, lay-up, net), real time: "Two points" lands on the made basket.
- ANALYSIS FROM ABOVE runs (slow) instead of a freeze: the catch of the roller, 13 stepping to the BALL, 15 running to the RIM, the pass beating him.
- CINEMATIC REPLAY at the end, marked REPLAY.
RULES   as shortroll.py: gold = attacker who matters, ice = defence; hollow = not yet happened; never more than two graphics at once; titles placed by placement.py.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'rewind', 'setup', 'roll', 'read', 'play', 'lesson', 'replay', 'last']
CLOCKED = ('setup', 'roll', 'read', 'play')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = V1.SAFE


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**V1.CAST, **S.get('cast', {})}
        self.cut = S['cut']
        if S.get('order'):                                     # opt-in (trial B): another shot order, e.g. the lesson first, no hook/replay; the clocked four stay in their order
            self.order = list(S['order']) + ['last']
            assert [k for k in self.order if k in CLOCKED] == list(CLOCKED) and set(self.order) <= set(ORDER) and set(self.order) == set(self.cut), f'story `order` {S["order"]} must name the shots of `cut` and keep {CLOCKED} in order'
        else:
            self.order = [k for k in ORDER if k in self.cut]
            assert self.order in (ORDER, [k for k in ORDER if k != 'rewind']), f'the table `cut` needs these shots in this order: {ORDER} (rewind may be left out)'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, c, M = self.b, self.c, self.M
        a = S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.9, 2.0, 3.1, 3.8, 4.4], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        six = [c['ball'], c['screener'], c['cutter'], c['on_ball'], c['big'], c['helper']]
        self.NEAR = T.fit(b.crowd(six, [M['pnr.set'], M['use.shoulder'], M['feed.catch']], rim=True), a[0], a[1] + 3, a[2], SAFE, rest=0.12)
        k = S['cams']['key']                                   # ball, roller, cutter, 15 and the basket in one picture
        self.KEY = T.fit(b.crowd(six, [M['use.shoulder'], M['feed.release'], M['feed.catch'], M['feed.catch'] + 0.15], rim=True), k[0], k[1], k[2], SAFE, rest=0.06)
        d = S['cams']['read']
        self.READ = T.fit(b.crowd([c['screener'], c['cutter'], c['helper'], c['big'], c['ball']], [M['feed.catch'], M['extra.release'] - 0.2], rim=True), d[0], d[1], d[2], SAFE, rest=0.14)
        w = S['cams']['win']
        self.WIN = T.fit(b.crowd([c['screener'], c['cutter'], c['helper'], c['big']], [M['extra.release'] - 0.2, M['extra.catch'], M['finish.release'], b.make], rim=True), w[0], w[1], w[2], SAFE, rest=0.12)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        """time table from (film s, play s) pairs, rounded"""
        return [[round(x, 4), round(y, 4)] for x, y in K]

    # ---- 1 the hook (as V001): the short roll catches, the low man steps up, frozen with the cutter behind him; no clock (it is the future)
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        f = round(min(M['extra.release'] - 0.03, M['feed.catch'] + self.S.get('hook_hold', 0.55)), 4)       # the help is on the roller, the cutter behind him
        K = self.seg([[0, M['feed.release'] - 0.25], [1.0, M['feed.catch'] + 0.05], [d - 0.5, f], [d, f + 0.003]])     # never faster than real time
        self.hook_end = K[-1][1]
        a = self.S['cams']['hook']
        need = [(0, {'ids': [c['screener'], c['helper'], c['cutter'], c['ball']], 'ball': True, 'rim': True, 'safe': (0.06, 0.06, 0.25, 0.26), 'rest': 0.25}),
                (d - 0.6, {'ids': [c['screener'], c['helper'], c['cutter']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.26), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fl = [self.ring([c['screener']], 'handler', 0.75, d - 0.5, 0.3, 0.2),
              self.ring([c['cutter']], 'open', d - 0.5, d, 0.25, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the teaser: the short roll catches in the middle, the help steps up, the picture stops with the cutter alone behind it (no clock: it is the future)',
                 [{'ids': [c['screener'], c['helper'], c['cutter']], 't0': K[0][1], 't1': f}], floor=fl, calm=[self.calm([c['screener'], c['helper'], c['cutter']], 0.3, d + 0.3, 0.5)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 time runs back (no clock: it would run backwards)
    def rewind(self):
        V1.Reel.rewind(self)

    # ---- 3 the preparation and the screen, main camera, real time
    def setup(self):
        b, c, d, t0, M = self.b, self.c, self.d('setup'), self.t('setup'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.S.get('setup_from', 0.95)
        hit = M['contact.pnr']
        hw = w('One.', a=self.say('screens')) - 0.05                       # the screen hits on "for One"
        p1 = self.S.get('setup_to', 4.40)
        K = self.seg([[0, p0], [hw, hit], [d, p1]])
        self.setup_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'route', 'args': {'id': c['screener'], 'from': max(M['pnr.start'], p0), 'to': M['pnr.set'], 'color': GOLD}, 'clip': [round(max(0.0, cc(max(M['pnr.start'], p0)) + 0.1), 3), round(cc(hit) + 0.1, 3)], 'in': 0.3, 'out': 0.25},
               {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['on_ball'], 't': hit, 'held': 0.6}, 'clip': [round(cc(hit) - 0.02, 3), round(d, 3)], 'in': 0.05, 'out': 0.2}]
        self.add('setup', K, T.moves(self.MAIN, [(cc(M['pnr.set']) - 0.4, d + 0.3, self.NEAR)], d, push=0.004), 'tacticalV21', 'tactical',
                 'ten men: the return pass, the big leaves the corner through the lane and screens the ball defender; the ball handler turns the corner',
                 [{'ids': ALL, 't0': p0, 't1': M['back.catch']}, {'ids': [c['ball'], c['screener'], c['on_ball']], 't0': M['back.catch'], 't1': p1}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='after the rewind: the play from the return pass, under the main camera' if 'rewind' in self.cut else 'straight after the hook: the ball screen, under the main camera')

    # ---- 4 THE KEY SHOT: off the screen, roll and baseline cut, the catch; one picture with ball, 5, 3, 15 and the rim
    def roll(self):
        b, c, d, t0, M = self.b, self.c, self.d('roll'), self.t('roll'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.setup_end
        f = round(p0 + 0.10, 4)
        run = w('cuts') + 0.25                                              # the bodies run again while "cuts along the baseline" is said
        catch = w('receives') + 0.08                                        # the roller catches on "receives"
        p1 = self.S.get('roll_to', 5.30)
        K = self.seg([[0, p0], [0.2, f], [run, f + 0.004], [catch, M['feed.catch']], [d, p1]])
        self.roll_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['screener'], 'from': f, 'to': M['feed.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(w('turns') - 0.1, 3), round(catch + 0.2, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': f, 'to': M['extra.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(w('cuts') - 0.15, 3), round(d, 3)], 'in': 0.3, 'out': 0.2}]
        self.add('roll', K, T.moves(self.KEY, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'the key picture: ball handler off the screen, the short roll to the middle, the baseline cut, the drop big and the rim together; both ways drawn hollow, then they run to the catch',
                 [{'ids': [c['ball'], c['screener'], c['cutter'], c['helper'], c['big']], 't0': p0, 't1': p1}], floor=fl,
                 calm=[self.calm([c['ball'], c['screener'], c['cutter'], c['helper'], c['big'], c['on_ball']], 0.2, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the ball screen goes on: from the corner turn to the catch of the short roll')

    # ---- 5 THE READ: the defence collapses on the roller, 15 sees the cut; frozen a beat, the cutter's free floor and 15's way to the rim drawn
    def read(self):
        b, c, d, t0, M = self.b, self.c, self.d('read'), self.t('read'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.roll_end
        f = self.S.get('read_freeze', 5.75)
        stop = w('collapses,') - 0.4                                        # the picture stops while "collapses" is said
        p1 = self.S.get('read_to', 5.95)
        K = self.seg([[0, p0], [stop, f], [d - 0.7, f + 0.004], [d, p1]])
        self.read_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'helpCommit', 'args': {'d': c['helper'], 'man': c['cutter'], 't0': M['tag'] - 0.1, 't1': f, 'ball': c['screener']}, 'clip': [round(w('collapses,') - 0.05, 3), round(w('cutter') - 0.1, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'room', 'args': {'id': c['cutter'], 'ring': True, 'max': 2.4}, 'clip': [round(w('cutter') - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.15, 'beat': 'advantage'},
              {'painter': 'ghostRoute', 'args': {'id': c['big'], 'from': f, 'to': M['finish.release'], 'color': ICE, 'k': 0.6}, 'clip': [round(w('advantage.') - 0.15, 3), round(d, 3)], 'in': 0.3, 'out': 0.15, 'beat': 'advantage'}]
        self.add('read', K, T.moves(self.READ, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'the defence collapses on the short roll: 13 leaves the cutter for the roller, 15 reads the cut; the picture stops a beat on the free floor behind the help and 15\'s way to the rim',
                 [{'ids': [c['screener'], c['helper'], c['cutter'], c['big']], 't0': p0, 't1': p1}], floor=fl,
                 calm=[self.calm([c['screener'], c['helper'], c['cutter'], c['big']], 0.0, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same play second, closer: now the help is the idea')

    # ---- 6 PASS + FINISH, one shot, real time: the extra pass beats 15's rotation, the lay-up goes through the net on "Two points"
    def play(self):
        b, c, d, t0, M = self.b, self.c, self.d('play'), self.t('play'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.read_end
        rel = M['extra.release']
        go = w('extra') + 0.02                                              # the ball leaves the hands on "extra"
        net = self.say('points.', 'points.') - t0                           # through the ring as "points" ends
        K = self.seg([[0, p0], [go, rel], [net, b.make], [d, min(b.make + (d - net) * 0.6, b.play['duration'] - 0.05)]])
        cc = lambda t: clip_at(K, t)
        fl = [self.line(c['screener'], self.pos(c['cutter'], M['extra.catch']), go - 0.05, cc(M['extra.catch']) + 0.3, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3),   # the pass: dashes, to the spot of the catch
              {'painter': 'bodyRoute', 'args': {'id': c['big'], 'from': self.S.get('read_freeze', 5.75), 'to': M['finish.release'], 'color': ICE, 'k': 0.55, 'tail': 2.5}, 'clip': [round(w('Two') - 0.05, 3), round(cc(b.make), 3)], 'in': 0.2, 'out': 0.3}]
        self.add('play', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'one picture: the extra pass over the help, 15 rotating too late, the lay-up, the net',
                 [{'ids': [c['screener'], c['cutter'], c['helper'], c['big']], 't0': p0, 't1': b.make}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='the moment the hook stopped on, now it goes on: pass and basket')

    # ---- 7 THE ANALYSIS from above, running slow: the roller catches, 13 goes to the BALL, 15 to the RIM, the pass beats him
    def lesson(self):
        b, c, d, t0, M = self.b, self.c, self.d('lesson'), self.t('lesson'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0, p1 = self.S.get('lesson_from', 4.95), self.S.get('lesson_to', 6.35)
        K = self.seg([[0, p0], [d, p1]])
        a = self.S['cams']['lesson']
        ball = self.pos(c['screener'], M['extra.release'])
        ballw = [round(ball[0] + 1.5, 2), round(ball[1] - 0.1, 2)]
        rimw = [-1.9, 1.45]
        five = [c['screener'], c['cutter'], c['helper'], c['big'], c['ball'], c['on_ball']]
        P = list(b.crowd([c['screener'], c['cutter'], c['helper'], c['big']], [p0, (p0 + p1) / 2, p1], rim=True))     # the four of the decision fill the picture
        for x, y in (ballw, rimw):
            P += [[x - 0.8, y, 0.0], [x + 0.8, y, 0.0]]
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.15), [], d, push=0.002)
        bw, rw = w('stopping') - 0.3, w('protecting') - 0.3
        fl = [self.ring([c['helper']], 'helper', w('Make') - 0.1, d, 0.3, 0.0),
              {'painter': 'floorWord', 'args': {'at': ballw, 'text': 'BALL', 'size': 0.55}, 'clip': [round(bw, 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'lesson'},
              {'painter': 'floorWord', 'args': {'at': rimw, 'text': 'RIM', 'size': 0.55}, 'clip': [round(rw, 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'lesson'},
              {'painter': 'bodyRoute', 'args': {'id': c['big'], 'from': self.S.get('read_freeze', 5.75), 'to': p1, 'color': ICE, 'k': 0.55, 'tail': 2.5}, 'clip': [round(rw, 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'lesson'}]
        self.add('lesson', K, cam, 'tacticalV21', 'aerial', 'from above, running slow: the roller catches, 13 steps to the ball, 15 runs to the rim, the pass beats him; BALL and RIM written where they are',
                 [{'ids': five, 't0': p0, 't1': p1}], floor=fl, calm=[self.calm([c['screener'], c['helper'], c['cutter'], c['big']], 0.0, d + 0.3, 0.6)], look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the decision from above, running slow: the lesson')

    # ---- 8 the cinematic replay: pass and finish from the floor, slow, REPLAY, logo
    def replay(self):
        b, c, d, a, M = self.b, self.c, self.d('replay'), self.S['cams']['replay'], self.M
        p0 = round(M['extra.release'] - 0.25, 4)
        sp = self.S.get('replay_speed', 0.6)
        K = self.seg([[0, p0], [d, min(p0 + d * sp, b.play['duration'] - 0.05)]])
        cc = lambda t: clip_at(K, t)
        need = [(0, {'ids': [c['screener'], c['cutter'], c['big']], 'rim': True, 'ball': True, 'safe': (0.09, 0.09, 0.27, 0.29), 'rest': 0.3}),        # the roller matters until his pass is caught
                (cc(b.shot['t0']), {'ids': [b.finisher, c['big']], 'rim': True, 'extra': b.arc(b.shot['t0'], b.make), 'safe': (0.08, 0.08, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.25, calm=0.4)
        self.add('replay', K, cam, 'socialV21', 'hero', 'the cinematic replay: the extra pass, 15 too late, the lay-up and the net from the floor, slow, under the logo',
                 [{'ids': [c['screener'], c['cutter']], 't0': p0, 't1': M['extra.catch']}, {'ids': [c['cutter']], 't0': M['extra.catch'], 't1': b.make}], allow=['line', 'angle', 'replay', 'flight', 'contact', 'speed'], again='the replay, marked REPLAY')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, at=None, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': at or [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6, **k}
        hook_end = s('Five') - 0.2 if not any(w['word'] == 'handler.' for w in self.words) else min(s('handler.', 'handler.') + 0.15, s('Five') - 0.2)   # a trial hook may be another line
        first = self.order[0] == 'lesson'                                   # trial B opens on the lesson: its title is the hook
        L = [H(Ti['hook'], 0.08, hook_end, {'size': 112, 'min': 80, 'prefer': 'top', 'align': ['left', 'center', 'right'], 'pad': 6}, [0.0, round(s(S.get('hook_word', 'dangerous')) - 0.1, 3)])] if 'hook' in self.order else []
        L += [H(Ti['screen'], s('Five') - 0.1, s('As') - 0.1, A(size=66, min=46)),
             H(Ti['roll'], s('As') - 0.05, s('cuts') - 0.27, A(size=66, min=46)),                                           # off before the second hollow route
             H(Ti['help'], s('receives') + 0.35, s('collapses,') - 0.1, A(size=66, min=46)),                               # off when the help is drawn
             H(Ti['pass'], s('makes') - 0.3, s('Two') - 0.1, A(size=66, min=46)),
             H(Ti['lesson'], 0.05 if first else s('key?') - 0.08, s('stopping') - 0.42,
               A(size=92, min=50, min_dur=1.2, fallback={'lines': [Ti['lesson'][-1]], 'size': 70, 'min': 50}))]
        if 'replay' in self.order:
            L.append({'type': 'replay', 't0': round(t('replay') + 0.1, 3), 't1': round(t('last') - 1.3, 3), 'args': {'label': 'REPLAY'}})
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
        if self.S.get('order'):
            for k in self.order[:-1]:
                getattr(self, k)()
        else:
            self.hook()
            if 'rewind' in self.cut:
                self.rewind()
            self.setup(), self.roll(), self.read(), self.play(), self.lesson(), self.replay()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M = [], self.b, self.M
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if abs(film('setup', M['contact.pnr']) - self.say('One.', a=self.say('screens'))) > 0.35:
            out.append('setup: the screen does not hit on "for One"')
        if film('roll', M['feed.catch']) > self.say('receives') + 0.2:
            out.append('roll: the catch is announced before it is seen')
        if abs(film('play', M['extra.release']) - self.say('extra')) > 0.2:
            out.append('play: the ball does not leave the hands on "extra"')
        if film('play', b.make) > self.say('points.', 'points.') + 0.05:
            out.append('play: "Two points" before the ball goes in')
        if clip_at(self.shots[self.at['play']]['time'], b.make) > self.d('play') - 0.3:
            out.append('play: the shot ends before the net has moved')
        for kk in [k for k in ('roll', 'read', 'play', 'lesson', 'replay') if k in self.at]:
            K = self.shots[self.at[kk]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.25:
                    out.append(f'{kk}: slow motion {v:.2f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.1:
                    out.append(f'{kk}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        K = self.shots[self.at['setup']]['time']
        for (x0, y0), (x1, y1) in zip(K, K[1:]):
            if (y1 - y0) / max(1e-6, x1 - x0) > 1.1:
                out.append(f'setup: time runs faster than real ({x0:.2f}-{x1:.2f} s)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/shortroll2.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays')
    a = ap.parse_args()
    RD.FIRST = a.plays
    S, words = V1.load(a.story)
    r = Reel(S, a.anim, words, a.clean)
    e = r.edit()
    bad = r.check()
    print('\n'.join('CHECK ' + b for b in bad) or 'CHECK nothing found')
    print('FACTS', json.dumps(r.facts()))
    print('TIMELINE', json.dumps(r.timeline()))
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
