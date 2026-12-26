#!/usr/bin/env python3
"""THE HIGH POST REEL: "one catch, three reads" against a 2-3 zone, made from three plays that are one and the same play until the catch at the free-throw line
(tools/gev2/tactics/scenarios/z23hp/, coverage keys `highpost`, `stay`, `collapse`, `late` of defense.py). Built for the remaster of "How to destroy a 2-3 zone" (owner brief 24 Dec 2026),
storyboard of nine scenes; the shots, words and graphics come from the story file, the moments from the marks and the drawn bodies of the plays.

    python3 tools/gev2/pieces/highpost.py tools/gev2/pieces/stories/zone-23-high-post.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/highpost.py <story> --anim DIR --check

SCENES  hook (perimeter passing, the zone slides) - zone (from above: 2 up top, 3 down low, they shift) - post (the flash and the catch at the free-throw line) - read (the frozen catch:
        who has to choose) - stay/shoot (read 1) - back2/steps/dump (read 2) - back3/coll/kick (read 3) - recap (the three answers from the same catch, from above) - end (the entry again,
        slow, no graphics, MAKE THE ZONE CHOOSE, the logo)
RULES   gold = the attacker who matters, red = the defender who decides, pale blue = the rest of the zone; dashed white = the ball, thin solid gold = a run; never more than two graphics at once.
        The tactical camera of the decision is one place: every read starts from the same picture.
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
ZONE = ['X1', 'X2', 'X3', 'X4', 'X5']
ORDER = ['hook', 'zone', 'post', 'read', 'stay', 'shoot', 'back2', 'steps', 'dump', 'back3', 'coll', 'kick', 'recap', 'end', 'last']
WHITE, GOLD, ICE = '#FFFFFF', '#C9A24D', '#9FC3E6'
SAFE = (0.04, 0.04, 0.215, 0.3)


class Reel:
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.B = {k: RD.Branch(n, anim) for k, n in S['plays'].items()}
        for b in self.B.values():                                                      # the pass of the read is the LAST one before the finish (the first ones go round the zone)
            b.feed = [e for e in b.play['ball'] if e['type'] == 'pass'][-1]
        self.b0 = self.B['shoot']
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b0.M
        self.C = self.M['entry.catch']                                                 # THE moment: the ball at the free-throw line
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at = [], {}
        c = self.C
        # the camera of the decision: the passer of every read, the middle man, the short corner, the corner, the rim, from the catch to the passes
        P = []
        for k, b in self.B.items():
            P += b.crowd(['O5', 'X5', 'O4', 'X3', 'O3', 'X1', 'X2'], [c, c + 0.4, c + 0.8], rim=True)
        self.READ = self.fit(P, S['cams']['read'])

    # ---- helpers
    def fit(self, P, a, safe=SAFE, rest=0.12):
        return T.fit(P, a[0], a[1], a[2], safe, rest=rest)

    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS if k != 'last' else 0.0

    def t(self, k):
        return self.cut[k] / FPS

    def say(self, first, last=None, a=0.0):
        return RD.Film.say(self, first, last, a)

    def add(self, k, b, K, cam, style, role, why, ess=(), **more):
        if self.clean:
            more = {q: v for q, v in more.items() if q not in ('floor', 'fx', 'calm')}
        over = {**self.look, 'court': RD.FLOOR if style == 'socialV21' else RD.BOARD}
        s = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': style, 'overrides': over, 'fps': FPS, 'shotClock': b.play.get('shotClock', 14),
             'duration': round(self.d(k), 4), 'time': K, 'camera': cam, 'cam': {'role': role, 'beat': k, 'why': why, 'essential': list(ess), **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}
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

    def pos(self, b, i, t):
        return [round(float(x), 2) for x in b.at(i, t)[:2]]

    # ---- 1 hook: perimeter passing, the zone slides with the ball, the headline at once
    def hook(self):
        b, d, S = self.b0, self.d('hook'), self.S['time']
        p0, p1 = S['hook']
        K = [[0, p0], [round(d, 4), p1]]
        a = self.S['cams']['hook']
        cam0 = self.fit(b.crowd(ALL, [p0, p0 + 0.6]), a[0])
        cam1 = self.fit(b.crowd(ALL, [p1 - 0.6, p1]), a[1])
        cam = T.moves(cam0, [(0.2, d + 0.2, cam1)], d, push=0.006)
        sw = self.M['swing.release'], self.M['swing.catch']
        c = lambda t: clip_at(K, t)
        f = [self.ring(ZONE, 'defender', 0.15, d, 0.4, 0.0), self.line('O1', 'O2', c(sw[0]) - 0.05, c(sw[1]) + 0.45, WHITE, 0.04)]
        self.add('hook', b, K, cam, 'tacticalV21', 'tactical', 'ten men from the high camera: the ball goes round the zone and the zone just slides', [{'ids': ALL, 't0': p0, 't1': p1}], floor=f, look='tactical', allow=['line', 'angle', 'flight'])

    # ---- 2 the zone from above: two up top, three down low, they shift
    def zone(self):
        b, d, t0 = self.b0, self.d('zone'), self.t('zone')
        K = self.S['time']['zone']
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        a = self.S['cams']['zone']
        cam0 = self.fit(b.crowd(ALL, [K[0][1], K[-1][1]]), a[0], rest=0.08)
        cam1 = self.fit(b.crowd(ALL, [K[-1][1] - 0.5, K[-1][1]]), a[1], rest=0.08)
        cam = T.moves(cam0, [(1.0, d + 0.2, cam1)], d, push=0.003)
        bk = self.M['back.release'], self.M['back.catch']
        c = lambda t: clip_at(K, t)
        up, low, shift = w('Two'), w('Three'), w('They')
        f = [self.ring(['X1', 'X2'], 'helper', up - 0.05, d, 0.3, 0.2), self.line('X1', 'X2', up + 0.1, d, ICE, 0.035, [], 0.45),
             self.ring(['X3', 'X5', 'X4'], 'helper', low - 0.05, d, 0.3, 0.2), self.line('X3', 'X5', low + 0.1, d, ICE, 0.035, [], 0.45), self.line('X5', 'X4', low + 0.18, d, ICE, 0.035, [], 0.45),
             self.line('O2', 'O1', c(bk[0]) - 0.05, min(d, c(bk[1]) + 0.4), WHITE, 0.04)]
        for q in f[:5]:
            q['beat'] = 'zone'                                                          # the shape of the zone is one idea
        self.add('zone', b, K, cam, 'tacticalV21', 'aerial', 'the whole zone from above: two up top, three down low; the ball goes back and the five slide together', [{'ids': ALL, 't0': K[0][1], 't1': K[-1][1]}],
                 floor=f, look='tactical', allow=['line', 'angle', 'replay', 'flight'], again='the hook from above')

    # ---- 3 the high post: the floor lights before he arrives, the cut, the pass, the catch
    def post(self):
        b, d, t0 = self.b0, self.d('post'), self.t('post')
        K = self.S['time']['post']
        c = lambda t: clip_at(K, t)
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        a = self.S['cams']['post']
        M = self.M
        cam0 = self.fit(b.crowd(['O1', 'O5', 'X1', 'X2', 'X5', 'X4'], [K[0][1], K[0][1] + 0.4]) + [[0, 5.8, 0]], a[0], rest=0.15)
        cam1 = self.fit(b.crowd(['O1', 'O5', 'X1', 'X2', 'X5'], [M['entry.release'], self.C, self.C + 0.08]), a[1], rest=0.15)
        cam = T.moves(cam0, [(0.3, c(M['entry.release']) + 0.3, cam1)], d, push=0.004)
        spot = self.pos(b, 'O5', self.C)
        f = [{'painter': 'glow', 'args': {'at': [spot], 'r': 1.05, 'a': 0.42, 'color': GOLD}, 'clip': [round(w('HERE...') - 0.35, 3), round(c(self.C) + 0.35, 3)], 'in': 0.35, 'out': 0.4},
             {'painter': 'ghostRoute', 'args': {'id': 'O5', 'from': M['flash.start'], 'to': self.C, 'color': GOLD, 'k': 0.7}, 'clip': [round(max(0.05, w('Want') - 0.1), 3), round(c(self.C) + 0.1, 3)], 'in': 0.2, 'out': 0.3},
             self.line('O1', 'O5', c(M['entry.release']) - 0.05, c(self.C) + 0.45, WHITE, 0.045),
             self.ring(['O5'], 'open', c(self.C) - 0.05, d, 0.2, 0.0)]
        calm = [{'clip': [round(w('Get') - 0.1, 3), round(d + 0.2, 3)], 'players': ['O5', 'O1'], 'k': 0.5, 'in': 0.5, 'out': 0.3}]
        self.add('post', b, K, cam, 'tacticalV21', 'tactical', 'the big reads, changes pace, flashes into the gap, shows his hands, catches at the free-throw line and faces the rim', [{'ids': ['O1', 'O5'], 't0': K[0][1], 't1': self.C}],
                 floor=f, calm=calm, look='tactical', allow=['line', 'angle', 'flight', 'replay'])
        self.post_label = (round(t0 + w('free-throw') - 0.05, 3), round(t0 + d - 0.05, 3))

    # ---- 4 the decision: the frozen catch, who has to choose, what each choice leaves
    def read(self):
        b, d, t0, c = self.b0, self.d('read'), self.t('read'), self.C
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        q = round(c + 0.05, 3)
        K = [[0, q], [round(d, 4), round(q + 0.004, 4)]]
        cam = T.moves(self.READ, [], d, push=0.006)
        mid = w('middle')
        f = [self.ring(['O5'], 'handler', 0.0, d, 0.0, 0.2), self.ring(['X5'], 'error', mid - 0.05, d, 0.25, 0.2),
             {'painter': 'closeoutDistance', 'args': {'d': 'X5', 'o': 'O5'}, 'clip': [round(mid + 0.35, 3), round(w('choose.') - 0.1, 3)], 'in': 0.25, 'out': 0.25},
             {'painter': 'glow', 'args': {'at': ['O4'], 'r': 0.95, 'a': 0.36, 'color': GOLD}, 'clip': [round(w('has') - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.1},
             {'painter': 'room', 'args': {'id': 'O3', 'max': 2.0}, 'clip': [round(w('choose.') - 0.25, 3), round(d, 3)], 'in': 0.3, 'out': 0.1}]
        self.add('read', b, K, cam, 'tacticalV21', 'tactical', 'the catch stands still: the middle man has to choose; the big near the rim, the open corner', [{'ids': ['O5', 'X5', 'O4', 'O3'], 't0': q, 't1': q}],
                 floor=f, look='tactical', judge=False, allow=['replay', 'line', 'angle'], again='the catch, frozen')

    # ---- the reads: tactical part (from the camera of the decision) then the finish (hero camera)
    def tactical(self, k, b, who, finisher, z_play, f_extra, t_word, why, room=None, line=None):
        d, t0, c = self.d(k), self.t(k), self.C
        w = lambda s, *q, **kk: self.say(s, *q, **kk) - t0
        q = round(c + 0.05, 3)
        hold = self.S.get('hold', {}).get(k)
        hold = round(max(0.25, min(0.7, w(t_word) + 0.3)) if hold is None else hold, 3)
        K = RD.exact(q, [('hold', hold), ('run', round(z_play, 3), 1.0)], d)
        if K[-1][1] > z_play + 0.05 or K[-1][0] < d - 1e-6:
            K = [[0, q], [hold, round(q + 0.003, 4)], [round(d, 4), round(z_play, 3)]]
        cc = lambda t: clip_at(K, t)
        f = [self.ring([who], 'error', w(t_word) - 0.05, d, 0.2, 0.1), self.ring([finisher], 'open', 0.0, d, 0.0, 0.1), *f_extra(cc)]
        self.add(k, b, K, T.moves(self.READ, [(hold, d + 0.4, self.near(b, who, finisher, z_play))], d, push=0.004), 'tacticalV21', 'tactical', why, [{'ids': [who, finisher], 't0': q, 't1': z_play}],
                 floor=f, look='tactical', allow=['replay', 'line', 'flight'], again='same catch, other answer')
        return K

    def near(self, b, who, finisher, z):
        c = self.C
        P = b.crowd(['O5', who, finisher], [c + 0.3, (c + z) / 2, z], rim=True)
        return self.fit(P, self.S['cams']['near'], rest=0.12)

    def finish(self, k, b, a, slow=0.85, shot=True):
        d = self.d(k)
        fin, t = b.finisher, b.shot['t0']
        p0 = round(b.shot['t0'] - a.get('lead', 0.62), 3)
        K = RD.exact(p0, [('run', round(t + 0.1, 3), a.get('slow', slow)), ('run', round(b.make + 0.15, 3), a.get('slow2', 0.9))], d)
        c = lambda u: clip_at(K, u)
        need = [(0, {'ids': [fin], 'rim': True, 'safe': (0.1, 0.12, 0.285, 0.265), 'rest': 0.2}), (c(t) + 0.2, {'ids': [fin], 'rim': True, 'extra': b.arc(t, b.make), 'safe': (0.06, 0.1, 0.2, 0.2), 'rest': 0.2})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (c(b.make), a['yaw'][1])], [(0, a['pitch'][0]), (c(b.make), a['pitch'][1])], [(0, a.get('fov', 40))], look=0.15, calm=0.35)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'the whole finish in one look: catch, feet, release, arc, net', [{'ids': [fin], 't0': p0, 't1': b.make}], allow=['line', 'angle', 'replay', 'flight'],
                 again='the pass of the read once more, now from the floor, then the finish')
        return K

    def back(self, k, b):
        """the last second runs back to the catch under the camera of the decision"""
        d = self.d(k)
        p1, p0 = round(min(b.make + 0.1, self.C + 1.6), 3), round(self.C + 0.05, 3)
        K = [[round(d * u, 4), round(p1 + (p0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add(k, b, K, T.moves(self.READ, [], d, push=0.004), 'tacticalV21', 'tactical', 'time runs back to the same catch', [], look='tactical', judge=False, again='the way back to the catch', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    def reads(self):
        M = self.B
        s, dp, kk = M['shoot'], M['dump'], M['kick']
        A = self.S['finish']
        # 1 he stays low: the shot
        self.tactical('stay', s, 'X5', 'O5', s.shot['t0'] - 0.3, lambda c: [{'painter': 'room', 'args': {'id': 'O5', 'max': 1.6}, 'clip': [0.35, round(self.d('stay'), 3)], 'in': 0.25, 'out': 0.1}], 'stays',
                      'the middle man stays low: nobody in front of the catch')
        self.K1 = self.finish('shoot', s, A['shoot'])
        # 2 he steps up: the dump-off behind him
        self.back('back2', s)
        f = dp.feed
        self.tactical('steps', dp, 'X5', 'O4', f['t0'] + 0.08, lambda c: [{'painter': 'room', 'args': {'at': self.pos(dp, 'O4', f['t1']), 'max': 1.3}, 'clip': [0.45, round(self.d('steps'), 3)], 'in': 0.25, 'out': 0.1},
                                                                         {'painter': 'ghostRoute', 'args': {'id': 'O4', 'from': dp.M['slide.start'], 'to': f['t1'], 'color': GOLD, 'k': 0.7}, 'clip': [0.4, round(self.d('steps'), 3)], 'in': 0.2, 'out': 0.1}],
                      'steps', 'the middle man steps up to the ball: the floor behind him is empty, the short corner slides into it')
        self.K2 = self.finish('dump', dp, {**A['dump'], 'lead': round(dp.shot['t0'] - f['t0'] - 0.08, 3)})
        dmp = self.shots[self.at['dump']]
        dmp['floor'] = [] if self.clean else [self.line('O5', 'O4', 0.0, round(clip_at(self.K2, f['t1']) + 0.35, 3), WHITE, 0.045, None, 0.25)]
        # 3 the corner man collapses: the kick-out
        self.back('back3', dp)
        f = kk.feed
        self.tactical('coll', kk, 'X3', 'O3', f['t0'] + 0.08, lambda c: [{'painter': 'room', 'args': {'id': 'O3', 'max': 2.0}, 'clip': [0.5, round(self.d('coll'), 3)], 'in': 0.3, 'out': 0.1}],
                      'collapses...', 'the corner man collapses on the big under the rim: the corner is open')
        self.K3 = self.finish('kick', kk, {**A['kick'], 'lead': round(kk.shot['t0'] - f['t0'] - 0.08, 3)})
        kck = self.shots[self.at['kick']]
        kck['floor'] = [] if self.clean else [self.line('O5', 'O3', 0.0, round(clip_at(self.K3, f['t1']) + 0.35, 3), WHITE, 0.045, None, 0.3)]

    # ---- 8 the three answers from the same catch, from above, one after the other
    def recap(self):
        b, d, t0, c = self.b0, self.d('recap'), self.t('recap'), self.C
        q = round(c + 0.05, 3)
        K = [[0, q], [round(d, 4), round(q + 0.004, 4)]]
        a = self.S['cams']['recap']
        P = []
        for k, br in self.B.items():
            P += br.crowd(ALL, [c], rim=True)
        cam = T.moves(self.fit(P, a, rest=0.06), [], d, push=0.003)
        o5 = self.pos(b, 'O5', c)
        dp, kk = self.B['dump'], self.B['kick']
        u = self.S['recap_at']
        f = [self.line(o5, [0.0, 1.575], u[0] - t0, d, GOLD, 0.06, [], 0.4),
             self.line(o5, self.pos(dp, 'O4', dp.feed['t1']), u[1] - t0, d, GOLD, 0.06, None, 0.4),
             self.line(o5, self.pos(kk, 'O3', kk.feed['t1']), u[2] - t0, d, GOLD, 0.06, None, 0.4)]
        for i, (txt, at, dx, dy) in enumerate(self.S['recap_words']):
            f.append({'painter': 'floorWord', 'args': {'at': at, 'text': txt, 'size': 0.62}, 'clip': [round(u[i] - t0 + 0.15, 3), round(d, 3)], 'in': 0.25, 'out': 0.1})
        for q in f:
            q['beat'] = 'recap'                                                         # three answers of one catch: one idea
        self.add('recap', b, K, cam, 'tacticalV21', 'aerial', 'one catch, three answers: shot, dump-off, kick-out, each from the same picture', [{'ids': ALL, 't0': q, 't1': q}], floor=f, look='tactical', judge=False,
                 allow=['replay', 'line', 'angle'], again='the catch from above')

    # ---- 9 the entry again, slow, clean: MAKE THE ZONE CHOOSE
    def end(self):
        b, d = self.b0, self.d('end')
        K = self.S['time']['end']
        a = self.S['cams']['end']
        need = [(0, {'ids': ['O5', 'O1'], 'safe': (0.1, 0.1, 0.33, 0.3), 'rest': 0.25}), (1.4, {'ids': ['O5', 'X5'], 'safe': (0.12, 0.12, 0.36, 0.32), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a.get('fov', 40))], look=0.3, calm=0.45)
        self.add('end', b, K, cam, 'socialV21', 'hero', 'the entry pass again, slow, without graphics: the ball where the zone has to choose', [{'ids': ['O5'], 't0': K[0][1], 't1': K[-1][1]}], allow=['line', 'angle', 'replay', 'flight'],
                 again='the catch of the high post, now as the last picture')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        L = []
        h = S['hook']
        L.append({'type': 'statement', 't0': 0.0, 't1': round(t('zone') - 0.06, 3), 'args': {'lines': h['lines'], 'at': [round(s(q) - 0.05, 3) for q in h['say']], 'size': 190, 'y': 0.17, 'rule': False}})
        z = S['zone_lines']
        L.append({'type': 'statement', 't0': round(s('Two') - 0.05, 3), 't1': round(t('post') - 0.08, 3), 'args': {'lines': z, 'at': [0, round(s('Three') - s('Two'), 3)], 'size': 168, 'y': 0.17}})
        L.append({'type': 'callout', 't0': self.post_label[0], 't1': self.post_label[1], 'args': {'on': [0, 5.8, 0], 'text': 'THE HIGH POST', 'dx': 0.09, 'dy': -0.11}})
        L.append({'type': 'callout', 't0': round(s('middle') - 0.05, 3), 't1': round(s('choose.') + 0.2, 3), 'args': {'on': 'X5', 'text': 'MIDDLE', 'error': True, 'why': 'the middle defender is the one who has to choose: whatever he does gives one answer away'}})
        reads = S['reads']
        starts = [t('stay'), t('steps'), t('coll')]
        ats = [round(s(r['say']), 3) for r in reads]
        L.append({'type': 'tracker', 't0': round(s('Now') - 0.05, 3), 't1': round(t('end') - 0.1, 3), 'args': {'items': [{'word': r['tab'], 'at': a, 'from': f} for r, a, f in zip(reads, ats, starts)]}})
        ends = [self.release('shoot', self.K1, self.B['shoot']), t('back3') - 0.03, t('recap') - 0.08]
        for r, a0, a, z in zip(reads, starts, ats, ends):
            L.append({'type': 'statement', 't0': round(a0 + 0.05, 3), 't1': round(z, 3), 'args': {'lines': r['lines'], 'at': [0.05, round(a - a0 - 0.12, 3)], 'size': 170, 'y': 0.182}})
        r = S['recap_lines']
        L.append({'type': 'statement', 't0': round(s('One') - 0.05, 3), 't1': round(t('end') - 0.06, 3), 'args': {'lines': r, 'at': [0, round(s('Three', a=22) - s('One'), 3)], 'size': 200, 'y': 0.182}})
        e = S['end']
        L.append({'type': 'statement', 't0': round(s('Make') - 0.08, 3), 't1': round(t('last'), 3), 'args': {'lines': e['lines'], 'at': [0, round(s('choose.', a=26) - s('Make'), 3)], 'size': 230, 'y': 0.2, 'align': 'center', 'rule': False}})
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

    def release(self, k, K, b):
        return round(self.t(k) + clip_at(K, b.shot['t0']) + 0.1, 3)

    def edit(self):
        self.hook(), self.zone(), self.post(), self.read(), self.reads(), self.recap(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        L = self.layers()
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else L}

    def check(self):
        out = []
        c = self.C
        for k, b in self.B.items():
            for t in np.arange(max(0.0, c - 3.0), c + 0.04, 0.2):
                far = max(ALL, key=lambda q: math.dist(self.b0.at(q, t)[:2], b.at(q, t)[:2]))
                if math.dist(self.b0.at(far, t)[:2], b.at(far, t)[:2]) > 0.45:                # less than a step (the drawn bodies anticipate what comes)
                    out.append(f'{b.name}: {far} stands elsewhere than in the first read at {t:.2f} s, before the catch')
                    break
            near, x = min((math.dist(b.at(x, b.shot['t0'])[:2], b.at(b.finisher, b.shot['t0'])[:2]), x) for x in ZONE)
            if near < 1.0:
                out.append(f'{b.name}: {x} is only {near:.1f} m from {b.finisher} at the release')
        for k, b in (('shoot', self.B['shoot']), ('dump', self.B['dump']), ('kick', self.B['kick'])):
            if clip_at(self.shots[self.at[k]]['time'], b.make) > self.d(k) - 0.15:
                out.append(f'{k}: the ball goes in after the end of the shot')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 30]
        out += [f"subtitle with {q['text'].count(chr(10)) + 1} lines" for q in self.cues if q['text'].count('\n') > 1]
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn plays"""
        s = self.B['shoot']
        rel = s.shot['t0']
        return {'shot_distance_m': round(math.dist(s.at('O5', rel)[:2], T.HOOP[:2]), 2),
                'middle_to_ball_at_catch_m': round(math.dist(s.at('X5', self.C)[:2], s.at('O5', self.C)[:2]), 2),
                'corner_open_at_catch_m': round(min(math.dist(self.B['kick'].at(x, self.B['kick'].feed['t1'])[:2], self.B['kick'].at('O3', self.B['kick'].feed['t1'])[:2]) for x in ZONE), 2)}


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
    ap.add_argument('--out', default='/tmp/gev2/highpost.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays (e.g. the mirrored plays of tools/gev2/motion/flip.py)')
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
