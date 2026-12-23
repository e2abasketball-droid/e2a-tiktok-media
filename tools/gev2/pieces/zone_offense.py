#!/usr/bin/env python3
"""E2A ZONE OFFENSE REMASTER: "Two screens. Three ways to score." One attack against a 2-1-2 zone, one moment of decision, three answers.

    python3 tools/gev2/pieces/zone_offense.py --out /tmp/gev2/w6/reel/master.json                       # plays gev2-z212-{cut,three,inside}, bodies from $GEV2_ANIM
    python3 tools/gev2/pieces/zone_offense.py --end follow --out follow.json                            # the other last card
    python3 tools/gev2/pieces/zone_offense.py --clean --out clean.json                                  # the 3D action alone: no words, no floor graphics, no card
    cd template && node scripts/gev2-export.mjs /tmp/gev2/w6/reel/master.json out.mp4 --preset reel --serve <bundle>

It is the remaster of the reel of 4 December (Two Screens, Three Ways to Score, V3): same voice take, same words, same order, same play. New: the court, the players, the cameras, a zone that reacts.
Every second hangs on the voice (VOICE, seconds of the published master); nothing in the play is typed twice: people, moments and distances come from the marks of the three plays.

SHOT TABLE (seconds of the film)
 #  shot       seconds       what the viewer gets                                             speed            words (voice)
 1  hook        0.0 -  2.4   the ball handler from behind, close, his step, then the camera    1.0x             This play makes zone defenses look
                             rises: two marked defenders run into two screens
 2  glimpse     2.4 -  3.4   the reward: a lay-up with nobody there                           1.0x             USELESS.
 3  promise     3.4 -  6.1   the ball handler comes out between the two screens               0.55x            Two screens. Three ways to score.
 4  setup       6.1 - 16.1   one take from high behind half court: ten men, two screeners     1.0x, one stop   Watch the two screeners ... If the low defender steps up ... cuts behind him.
    + read 1                 (gold) and the two men they take (red), the way of the ball,
                             the decision, the low man comes (red), the floor he leaves,
                             the cut, the pass
 5  finish 1   16.1 - 18.7   the lay-up from the side of the pass                             0.62x            That's an easy finish.
 6  read 2     18.7 - 21.4   back to the same moment, same camera: nobody comes, the metres    1.0x, one stop   But what if the defense stays home?
 7  finish 2   21.4 - 24.2   the whole shot from behind the shooter: feet, wrist, arc, net    0.6x, 0.9x       The ball-handler has a wide-open three.
 8  read 3     24.2 - 28.1   back again: the man in the middle comes (red), the paint is free  1.0x, one stop   And if the middle defender steps out? The screener dives ...
 9  finish 3   28.1 - 30.4   the screener finishes                                            0.62x            ... into the space he leaves behind.
10  recap      30.4 - 33.4   the three baskets again from three new cameras                   0.7 - 1.0x       Same play. Three different answers.
11  card       33.4 - 37.4   the question to the club, the one thing to do, the logo                            Follow for more European basketball.
The high camera never changes sides and stands in one and the same place at the three decisions: what is different is the defence, nothing else.
Colours: gold = attack, red = the defender who gives the advantage away, pale blue = the rest of the defence. At most two graphics at a time.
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
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, clock, follow, play_at  # noqa: E402

FPS = 30
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
#: attack in white, defence in navy, as in the reel of 4 December; one floor for both looks (the lighter blue of the teaching court: navy shirts stay visible on it)
LOOK = {'kits': {'O': 'white', 'X': 'navy'}}
FLOOR = {'key': '#1B466F', 'apron': '#17406A', 'circle': '#1B466F'}
#: the teaching view: marks are paint more than light (a red ring stays red on maple and on blue), no logo in the centre circle, where the subtitle stands
BOARD = {'proj': {'gain': 1.3, 'under': 0.8, 'ink': 0.6}, 'logo': {'center': 0.02, 'apron': 1.5}}
#: first frame of every shot, and the end
CUT = {'hook': 0, 'glimpse': 72, 'promise': 102, 'setup': 184, 'finish1': 482, 'back2': 562, 'read2': 575, 'finish2': 641, 'back3': 725, 'read3': 737, 'finish3': 842, 'recap1': 911, 'recap2': 939, 'recap3': 974,
       'card': 1001, 'end': 1122}
#: subtitles: words of the published master, in the groups in which they are spoken (first word, last word, lines)
SUBS = [('Watch', 'screeners.', 'Watch the two screeners.'), ('They', 'defenders...', 'They move up to screen\nboth top defenders,'), ('opening', 'ball-handler.', 'opening a gap\nfor the ball-handler.'),
        ('If', 'up...', 'If the low defender\nsteps up...'), ('the corner', 'him.', 'the corner player\ncuts behind him.'), ("That's", 'finish.', "That's an easy finish."),
        ('But', 'home?', 'But what if the defense\nstays home?'), ('The ball-handler', 'has', 'The ball-handler has'), ('a WIDE-OPEN', 'three.', 'a wide-open three.'), ('And', 'out?', 'And if the middle defender\nsteps out?'),
        ('The screener', 'behind.', 'The screener dives into\nthe space he leaves behind.'), ('Same', 'play.', 'Same play.'), ('Three different', 'answers.', 'Three different answers.'),
        ('Follow', 'basketball.', 'Follow for more\nEuropean basketball.')]
#: the high camera: degrees round the floor (0 = from half court, more = towards the side to which the ball goes), degrees from straight above, lens
HIGH = {'wide': (10, 52, 30), 'screens': (16, 54, 29), 'read': (27, 55, 28)}
#: free part of the picture (left, right, top, bottom): counter and title above, subtitle below
SAFE = {'wide': (0.03, 0.03, 0.2, 0.3), 'title': (0.05, 0.05, 0.31, 0.29), 'read': (0.035, 0.04, 0.205, 0.3), 'near': (0.07, 0.07, 0.21, 0.315)}
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']


class Branch(T.Story):
    """one of the three plays with its drawn bodies (frame, at, body, ball: the ones of Story)"""

    def __init__(self, key, anim_dir):
        self.key, self.name = key, f'gev2-z212-{key}'
        self.play, self.intel = (json.load(open(f'{PLAYS}/{self.name}{e}')) for e in ('.json', '.intel.json'))
        self.anim = Anim.load(f'{anim_dir}/{self.name}.anim.json')
        self.J = {i: self.anim.joints(i) for i in self.anim.players}
        self.M, B = self.play['marks'], self.play['ball']
        self.shot = next(b for b in B if b['type'] in ('shot', 'layup'))
        self.feed = next((b for b in B if b['type'] == 'pass'), None)
        f0, f1 = self.frame(self.shot['t0'] + 0.15), self.frame(self.shot['t1'] + 0.6)
        P = np.asarray(self.anim.ball.pos)[f0:f1]
        down = [i for i in range(1, len(P)) if P[i - 1][2] >= 3.05 > P[i][2] and math.dist(P[i][:2], T.HOOP[:2]) < 0.3]          # the DRAWN ball decides when it is in
        self.make = (f0 + (down[0] if down else int(np.argmin(np.linalg.norm(P - T.HOOP, axis=1))))) / self.anim.fps
        self.finisher = self.shot['player']

    def crowd(self, ids, times, rim=False, ball=False, extra=()):
        """points of these people during these play seconds: what a camera has to keep"""
        P = [list(p) for t in times for i in ids for p in self.body(i, t)] + ([list(self.ball(t)) for t in times] if ball else [])
        return P + (T.RIM if rim else []) + [list(p) for p in extra]

    def arc(self, a, b, n=9):
        return [list(self.ball(t)) for t in np.linspace(a, b, n)]


def exact(p0, parts, d):
    """time map of a shot that lasts d seconds: the one ('hold', None) takes what is left; without a hold the last run goes on at real speed"""
    i = next((k for k, p in enumerate(parts) if p[0] == 'hold' and p[1] is None), None)
    if i is None:
        K = clock(p0, parts)
        if K[-1][0] < d - 1e-6:
            K.append([round(d, 4), round(K[-1][1] + d - K[-1][0], 4)])
        return K
    lo, hi = 0.0, d
    for _ in range(40):
        x = (lo + hi) / 2
        lo, hi = (x, hi) if clock(p0, [('hold', x) if k == i else p for k, p in enumerate(parts)])[-1][0] < d else (lo, x)
    K = clock(p0, [('hold', x) if k == i else p for k, p in enumerate(parts)])
    return [k for k in K[:-1] if k[0] < K[-1][0] - 1e-6] + K[-1:]                              # a last run shorter than its own ramp leaves a key behind its end


class Film:
    def __init__(self, anim_dir, words, end='content', clean=False, tier=None):
        self.B = {k: Branch(k, anim_dir) for k in ('cut', 'three', 'inside')}
        self.words, self.last, self.clean, self.tier = words, end, clean, tier
        self.shots, self.at = [], {}
        #: the one place of the high camera at the three decisions: everybody who matters in one of the three answers, from the last screen to the catch
        c, w = self.B['cut'], np.arange(8.6, 10.8, 0.2)
        P = c.crowd(['O1', 'X3', 'O3'], w, rim=True) + c.crowd(['O5', 'X5', 'X2'], [8.7, 9.0, 9.4]) + self.B['inside'].crowd(['O5', 'O1', 'X5'], w)
        self.READ = T.fit(P, *HIGH['read'], SAFE['read'], rest=0.35)
        #: from there it goes in, slowly, to the people of the answer: another place for every answer, the same side and the same angle
        i, h = self.B['inside'], self.B['three']
        near = lambda b, ids, t, **k: T.fit(b.crowd(ids, t, **k), *HIGH['read'], SAFE['near'], rest=0.35)
        self.NEAR = {'cut': near(c, ['O1', 'X3', 'O3'], [c.feed['t0'], c.feed['t0'] + 0.4, c.feed['t1']], rim=True, ball=True), 'three': near(h, ['O1', 'X3', 'X5'], [9.0, 9.3, 9.5]),
                     'inside': near(i, ['O5', 'O1', 'X5'], [i.feed['t0'], i.feed['t0'] + 0.3, i.feed['t1']], rim=True, ball=True)}

    # ---- helpers
    def d(self, k):
        ks = list(CUT)
        return (CUT[ks[ks.index(k) + 1]] - CUT[k]) / FPS

    def t(self, k):
        return CUT[k] / FPS

    def say(self, first, last=None, a=0.0):
        """film second at which a word begins (or the last one ends): 'the corner' = the word 'the' followed by 'corner'"""
        w, f = self.words, first.split()
        i = next(i for i, x in enumerate(w) if x['start'] >= a and x['word'] == f[0] and (len(f) == 1 or w[i + 1]['word'] == f[1]))
        return w[i]['start'] if last is None else next(x['end'] for x in w[i:] if x['word'] == last)

    def add(self, k, b, K, cam, style, role, why, essential=(), **more):
        if self.clean:
            more = {q: v for q, v in more.items() if q not in ('floor', 'fx', 'calm')}
        over = {**LOOK, 'court': FLOOR if style == 'socialV21' else BOARD}
        s = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': style, 'overrides': over, 'fps': FPS, 'shotClock': 14, 'duration': round(self.d(k), 4), 'time': K, 'camera': cam,
             'cam': {'role': role, 'beat': k, 'why': why, 'essential': list(essential), **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}
        self.at[k] = len(self.shots)
        self.shots.append(s)
        return s

    # ---- 1, 2, 3: the hook, the reward, the promise
    def hook(self):
        b, d = self.B['cut'], self.d('hook')
        p0 = 6.2
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        near = T.fit(b.crowd(['O1'], [6.2, 6.4, 6.6], ball=True), -62, 73, 31, (0.1, 0.1, 0.385, 0.06), rest=0.2)
        go = T.fit(b.crowd(['O1'], [6.7, 6.9, 7.0], ball=True), -56, 70, 31, (0.12, 0.12, 0.385, 0.09), rest=0.2)
        high = T.fit(b.crowd(['O1', 'O2', 'O5', 'X1', 'X2'], [7.6, 7.9, 8.2, 8.5, 8.6]) + b.crowd(['X5'], [8.0]), -20, 55, 29, (0.05, 0.05, 0.385, 0.2), rest=0.4)
        cam = T.moves(near, [(0.1, 0.95, go), (0.55, 1.6, high)], d, push=0.012)
        tops = {'painter': 'playerRing', 'args': {'ids': ['X1', 'X2'], 'state': 'helper'}, 'clip': [1.05, d], 'in': 0.25, 'out': 0.0}
        self.add('hook', b, K, cam, 'socialV21', 'hero', 'who has the ball, how he moves; then the camera rises and the two men at the top of the zone run into two screens', [{'ids': ['O1'], 't0': p0, 't1': p0 + d}],
                 floor=[tops], allow=['flight', 'contact', 'line', 'angle', 'speed'])

    def glimpse(self):
        b, d = self.B['cut'], self.d('glimpse')
        p0 = round(b.make + 0.1 - d, 3)
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        cam = follow(b, K, d, [(0, {'ids': [b.finisher], 'rim': True, 'safe': (0.1, 0.1, 0.37, 0.14), 'rest': 0.3})], [(0, -31), (d, -24)], [(0, 60), (d, 62)], [(0, 33)], look=0.35, calm=0.3)
        self.add('glimpse', b, K, cam, 'socialV21', 'hero', 'the reward before the explanation: a lay-up with nobody there', [{'ids': [b.finisher], 't0': p0, 't1': p0 + d}], allow=['line', 'angle', 'replay'], again='a look ahead, the answer comes later')

    def promise(self):
        b, d = self.B['cut'], self.d('promise')
        p0, v = 7.72, 0.55
        K = [[0, p0], [round(d, 4), round(p0 + v * d, 4)]]
        two = b.crowd(['O1', 'O2', 'O5', 'X1', 'X2'], [7.8, 8.0, 8.2, 8.4])
        a = T.fit(two, 72, 81, 31, (0.05, 0.05, 0.36, 0.2), rest=0.2)
        z = T.fit(b.crowd(['O1', 'O5', 'X2', 'O2', 'X1'], [8.7, 8.9]) + b.crowd(['O1'], [9.1, 9.2]), 60, 80, 31, (0.05, 0.05, 0.36, 0.14), rest=0.2)
        cam = T.moves(a, [(0.3, d + 0.3, z)], d, push=0.01)
        self.add('promise', b, K, cam, 'socialV21', 'hero', 'the two screens in one picture and the man who comes out between them', [{'ids': ['O1', 'O2', 'O5'], 't0': p0, 't1': p0 + v * d}], allow=['line', 'angle', 'replay', 'contact'], again='the action of the hook from the side it goes to')

    # ---- 4: the set-up and the first read in one take
    def setup(self):
        b, d, t0 = self.B['cut'], self.d('setup'), self.t('setup')
        M = b.M
        stop, end = round(M['cut.start'] + 0.07, 3), round(b.feed['t1'] + 0.07, 3)
        K = exact(round(M['free'] - (12.64 - t0), 3), [('run', round(M['out'] + 0.1, 3), 1.0), ('run', stop, 0.45), ('hold', None), ('run', end, 1.0)], d)
        c = lambda t: clip_at(K, t)
        self.K1 = K
        wide = T.fit(b.crowd(ALL, [2.4, 3.9, 4.6]), *HIGH['wide'], SAFE['wide'], rest=0.35)
        mid = T.fit(b.crowd(['O1', 'O2', 'O5', 'X1', 'X2', 'X5'], [5.4, 6.2, 6.6, 7.2, 7.9]), *HIGH['screens'], (0.04, 0.04, 0.22, 0.31), rest=0.35)
        w = lambda s, *a, **k: self.say(s, *a, **k) - t0                                      # a word, in clip seconds
        cam = T.moves(wide, [(0.12, w('They') + 0.55, mid), (c(M['go.start']) + 0.75, c(M['free']) + 0.47, self.READ), (c(stop + 0.01) - 0.55, d + 0.1, self.NEAR['cut'])], d, push=0.004)
        f = []
        # who screens (gold), whom (red), the way that opens
        f.append({'painter': 'playerRing', 'args': {'ids': ['O2', 'O5'], 'state': 'open'}, 'clip': [round(w('two', a=6.3), 3), round(c(M['go.start']) + 0.1, 3)], 'in': 0.25, 'out': 0.3})
        f.append({'painter': 'playerRing', 'args': {'ids': ['X1', 'X2'], 'state': 'error'}, 'clip': [round(w('both'), 3), round(c(M['free']) - 0.05, 3)], 'in': 0.25, 'out': 0.3})
        f.append({'painter': 'ghostRoute', 'args': {'id': 'O1', 'from': M['go.start'], 'to': M['go.end']}, 'clip': [round(c(M['go.start']) + 0.1, 3), round(c(M['free']) - 0.02, 3)], 'in': 0.15, 'out': 0.3})
        # the read: who comes, what he leaves, who takes it
        hold = c(stop - 0.002)
        self.stop1 = (round(t0 + hold, 3), round(t0 + c(stop + 0.01), 3))
        f.append({'painter': 'playerRing', 'args': {'ids': ['X3'], 'state': 'error'}, 'clip': [round(w('low') - 0.05, 3), round(hold + 0.42, 3)], 'in': 0.2, 'out': 0.25})
        f.append({'painter': 'room', 'args': {'at': self.left('X3', b), 'max': 1.7}, 'clip': [round(w('up...') - 0.45, 3), round(c(b.feed['t0']), 3)], 'in': 0.2, 'out': 0.3})
        f.append({'painter': 'ghostRoute', 'args': {'id': 'O3', 'from': M['cut.start'], 'to': round(b.feed['t1'], 3)}, 'clip': [round(hold + 0.42, 3), round(c(b.feed['t1']) - 0.05, 3)], 'in': 0.15, 'out': 0.2})
        calm = [{'clip': [round(w('low') - 0.1, 3), round(c(b.feed['t0']), 3)], 'players': ['O1', 'X3', 'O3'], 'k': 0.62, 'in': 0.5, 'out': 0.5}]
        ess = [{'ids': ALL, 't0': K[0][1], 't1': 4.2}, {'ids': ['O1', 'O2', 'O5', 'X1', 'X2'], 't0': 6.0, 't1': M['free']}, {'ids': ['O1', 'X3', 'O3'], 't0': M['free'], 't1': b.feed['t1']}]
        self.add('setup', b, K, cam, 'tacticalV21', 'tactical', 'one take: ten men, two screens, the free ball, the low man comes, the corner cuts behind him', ess, floor=f, calm=calm,
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(c(b.feed['t0']), 3), round(d, 3)]}], look='tactical', again='the play of the hook from its first pass, now explained')

    def left(self, i, b):
        """the floor a defender has given up: the place he stood on when the ball came free, half a step towards the rim (where he was needed)"""
        p, h = np.array(b.at(i, b.M['free'])), np.array(T.HOOP[:2])
        q = p + (h - p) / np.linalg.norm(h - p) * 0.9
        return [round(float(x), 2) for x in q]

    # ---- the way back to the decision: the last second runs backwards under the same camera, then the other answer goes on from the same picture
    def back(self, k, b, p1, p0):
        d = self.d(k)
        K = [[round(d * u, 4), round(p1 + (p0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add(k, b, K, T.moves(self.READ, [], d, push=0.004), 'tacticalV21', 'tactical', 'time runs back to the same moment under the same camera', [], look='tactical', judge=False, again='the way back to the decision',
                 allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    def finish(self, k, b, p0, yaw, pitch, fov=38, slow=0.62):
        d = self.d(k)
        K = exact(p0, [('run', round(b.make + 0.09, 3), slow)], d)
        who, c = b.finisher, lambda t: clip_at(K, t)
        need = [(0, {'ids': [who], 'rim': True, 'safe': (0.07, 0.08, 0.285, 0.235), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, yaw[0]), (c(b.make), yaw[1])], [(0, pitch[0]), (c(b.make), pitch[1])], [(0, fov)], look=0.2, calm=0.35)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'the advantage is explained: now it is a basket', [{'ids': [who], 't0': p0, 't1': b.make + 0.2}], allow=['line', 'angle', 'replay'], **({'again': 'the lay-up of the hook, now with its reason'} if k == 'finish1' else {}))
        return K

    def read2(self):
        b, d, t0 = self.B['three'], self.d('read2'), self.t('read2')
        M = b.M
        p0, stop, end = 8.55, 9.3, round(M['shot.release'] - 0.62, 3)
        K = exact(p0, [('run', 9.0, 1.0), ('run', stop, 0.5), ('hold', None), ('run', end, 1.0)], d)
        w = lambda s, **k: self.say(s, **k) - t0
        f = [{'painter': 'playerRing', 'args': {'ids': ['X3'], 'state': 'helper'}, 'clip': [round(w('defense', a=19), 3), round(d, 3)], 'in': 0.2, 'out': 0.0},
             {'painter': 'room', 'args': {'id': 'O1', 'ring': True, 'max': 2.0}, 'clip': [round(w('stays') - 0.1, 3), round(d, 3)], 'in': 0.2, 'out': 0.0}]
        calm = [{'clip': [round(w('defense', a=19) - 0.1, 3), round(d + 0.5, 3)], 'players': ['O1', 'X3', 'X5'], 'k': 0.5, 'in': 0.5, 'out': 0.5}]
        self.add('read2', b, K, T.moves(self.READ, [(0.2, d + 0.35, self.NEAR['three'])], d, push=0.0), 'tacticalV21', 'tactical', 'the same moment, the low man and the middle man stay at home: he is alone', [{'ids': ['O1', 'X3', 'X5'], 't0': p0, 't1': end}], floor=f, calm=calm, look='tactical',
                 again='same moment, other answer', allow=['replay', 'line'])

    def finish2(self):
        b, d = self.B['three'], self.d('finish2')
        r = b.shot['t0']
        p0 = round(r - 0.62, 3)
        K = exact(p0, [('run', round(r + 0.1, 3), 0.6), ('run', round(b.make + 0.08, 3), 0.92)], d)
        c = lambda t: clip_at(K, t)
        self.off = round(self.t('finish2') + c(r), 3)                                        # the ball leaves the hand
        need = [(0, {'ids': ['O1'], 'rim': True, 'safe': (0.1, 0.14, 0.285, 0.265), 'rest': 0.2}), (c(r) + 0.25, {'ids': ['O1'], 'rim': True, 'extra': b.arc(r, b.make), 'safe': (0.06, 0.1, 0.18, 0.2), 'rest': 0.2})]
        cam = follow(b, K, d, need, [(0, 24), (c(b.make), 27)], [(0, 90), (c(b.make), 90)], [(0, 40)], look=0.12, calm=0.35)
        self.add('finish2', b, K, cam, 'socialV21', 'hero', 'the whole shot in one look: last dribble, feet, wrist, arc, net', [{'ids': ['O1'], 't0': p0, 't1': b.make}], allow=['line', 'angle', 'replay'])

    def read3(self):
        b, d, t0 = self.B['inside'], self.d('read3'), self.t('read3')
        M = b.M
        p0, stop, end = 8.55, round(M['dive.start'] - 0.02, 3), round(b.feed['t1'] + 0.07, 3)
        K = exact(p0, [('run', 9.0, 1.0), ('run', stop, 0.5), ('hold', None), ('run', end, 1.0)], d)
        w, c = (lambda s, **k: self.say(s, **k) - t0), (lambda t: clip_at(K, t))
        hold = c(stop - 0.002)
        f = [{'painter': 'playerRing', 'args': {'ids': ['X5'], 'state': 'error'}, 'clip': [round(w('MIDDLE') - 0.05, 3), round(hold + 0.3, 3)], 'in': 0.2, 'out': 0.25},
             {'painter': 'room', 'args': {'at': [round(float(x), 2) for x in (np.array(b.at('O5', b.feed['t1'])) + [0, 0.35])], 'max': 1.7}, 'clip': [round(w('steps', a=25) - 0.05, 3), round(c(b.feed['t0']), 3)], 'in': 0.2, 'out': 0.3},
             {'painter': 'ghostRoute', 'args': {'id': 'O5', 'from': M['dive.start'], 'to': round(b.feed['t1'], 3)}, 'clip': [round(hold + 0.3, 3), round(c(b.feed['t1']) - 0.05, 3)], 'in': 0.15, 'out': 0.2}]
        calm = [{'clip': [round(w('MIDDLE') - 0.1, 3), round(c(b.feed['t0']), 3)], 'players': ['O1', 'X5', 'O5'], 'k': 0.62, 'in': 0.5, 'out': 0.5}]
        self.add('read3', b, K, T.moves(self.READ, [(hold + 0.1, d + 0.1, self.NEAR['inside'])], d, push=0.004), 'tacticalV21', 'tactical', 'the same moment, the man in the middle comes: the screener takes the paint', [{'ids': ['O1', 'X5', 'O5'], 't0': p0, 't1': end}], floor=f, calm=calm,
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(c(b.feed['t0']), 3), round(d, 3)]}], look='tactical', again='same moment, other answer', allow=['replay', 'line'])

    def recap(self):
        """the three answers again from three places that were not used yet: low from the side, the face of the shooter, low from the other end of the paint"""
        for k, key, yaw, pitch, safe in (('recap1', 'cut', (77, 71), 95, (0.08, 0.08, 0.33, 0.13)), ('recap2', 'three', (221, 215), 94, (0.12, 0.12, 0.35, 0.13)), ('recap3', 'inside', (54, 48), 93, (0.08, 0.08, 0.33, 0.13))):
            b, d = self.B[key], self.d(k)
            hero, v = key == 'three', 0.72
            p0 = round(b.shot['t0'] - 0.42 if hero else b.make + 0.14 - d * v, 3)
            K = [[0, p0], [round(d, 4), round(p0 + d * v, 4)]]
            cam = follow(b, K, d, [(0, {'ids': [b.finisher], 'rim': not hero, 'ball': not hero, 'safe': safe, 'rest': 0.3})], [(0, yaw[0]), (d, yaw[1])], [(0, pitch)], [(0, 50 if hero else 38)], look=0.2, calm=0.3)
            self.add(k, b, K, cam, 'socialV21', 'hero', 'the answer again, short, from a new place', [], judge=False, again='the three answers side by side', allow=['flight', 'line', 'angle', 'replay', 'contact', 'speed'])

    def card(self):
        b, d = self.B['inside'], self.d('card')
        cam = self.shots[-1]['camera'][-1]
        self.add('card', b, [[0, b.make + 0.14], [round(d, 4), round(b.make + 0.15, 4)]], [{**cam, 'at': 0}], 'socialV21', 'aerial', 'last card', [], still='navy', judge=False, allow=['flight', 'line', 'angle', 'replay', 'contact', 'speed'])

    # ---- words
    def layers(self):
        t, L = self.t, []
        s = lambda first, a=0.0: self.say(first, a=a)
        tops = dict(size=168, y=0.137)
        L.append({'type': 'statement', 't0': -0.6, 't1': round(t('promise') - 0.05, 3), 'args': {'lines': ['This play makes', 'zone defenses', '*look useless.*'], 'at': [0, 0.6 + s('zone') - 0.1, 0.6 + s('look') - 0.06], 'rule': False, **tops}})
        L.append({'type': 'statement', 't0': round(s('Two') - 0.1, 3), 't1': round(t('setup') - 0.04, 3), 'args': {'lines': ['Two *screens.*', '*Three ways* to score.'], 'at': [0, round(s('THREE') - s('Two'), 3)], 'size': 190, 'y': 0.182}})
        reveal = [round(t(k) + 0.12, 3) for k in ('finish1', 'finish2', 'finish3')]
        L.append({'type': 'tracker', 't0': round(s('THREE'), 3), 't1': round(t('card') + 0.3, 3), 'args': {'items': [{'word': w, 'at': r, 'from': f} for w, r, f in zip(('Cut', 'Three', 'Inside'), reveal, (round(s('If') - 0.1, 3), t('read2'), t('read3')))]}})
        for k, a, z, w in (('finish1', reveal[0] + 0.1, t('back2'), 'Cut *behind*'), ('finish2', t('finish2') - 0.02, self.off + 0.1, 'Open *three*'), ('finish3', reveal[2] + 0.1, t('recap1') - 0.1, 'Attack the *paint*')):
            L.append({'type': 'statement', 't0': round(a, 3), 't1': round(z - 0.03, 3), 'args': {'lines': [w], 'size': 178, 'y': 0.182}})
        for k, z, w in (('recap1', 'recap2', '*Cut.*'), ('recap2', 'recap3', 'Open *three.*'), ('recap3', 'card', '*Inside.*')):
            L.append({'type': 'statement', 't0': round(t(k) - 0.1, 3), 't1': round(t(z) - (0.04 if z == 'card' else 0.1), 3), 'args': {'lines': [w], 'size': 236, 'y': 0.182, 'rule': False}})
        cues, a = [], 0.0
        for first, last, text in SUBS:
            x = self.say(first, a=a)
            y = self.say(first, last, a=a)
            cues.append({'t0': round(x - 0.05, 3), 't1': round(y + 0.12, 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(CUT['end'] / FPS, 3), 'args': {'cues': cues}})
        end = {'content': {'lines': ['Videos like ours', 'for your *club?*'], 'action': "DM 'CONTENT'"}, 'follow': {'lines': ['Follow *E2A*', 'for more', '*basketball IQ.*'], 'size': 176}}[self.last]
        L.append({'type': 'cta', 't0': round(t('card') - 0.12, 3), 't1': round(CUT['end'] / FPS, 3), 'args': end})
        return L

    def edit(self):
        self.hook(), self.glimpse(), self.promise(), self.setup()
        c, h, i = self.B['cut'], self.B['three'], self.B['inside']
        self.finish('finish1', c, round(c.feed['t1'] + 0.07, 3), (68, 60), (86, 88))
        self.back('back2', c, 9.9, 8.55)
        self.read2(), self.finish2()
        self.back('back3', h, 9.9, 8.55)
        self.read3()
        self.finish('finish3', i, round(i.feed['t1'] + 0.07, 3), (25, 17), (74, 78))
        self.recap()
        if not self.clean:
            self.card()
        n = CUT['card'] if self.clean else CUT['end']
        assert sum(round(s['duration'] * FPS) for s in self.shots) == n, (sum(round(s['duration'] * FPS) for s in self.shots), n)
        return {'format': 'reel', 'fps': FPS, 'id': 'e2a-zone-offense-remaster', **({'tier': self.tier} if self.tier else {}), 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default='/tmp/gev2/w6/reel/master.json')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), help='folder with gev2-z212-{cut,three,inside}.anim.json (read only)')
    ap.add_argument('--words', default=os.path.join(HERE, 'zone_offense.words.json'), help='words of the voice with their film seconds')
    ap.add_argument('--end', choices=['content', 'follow'], default='content')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--tier')
    ap.add_argument('--mix', help='finished sound file: goes into the edit as its only sound')
    a = ap.parse_args()
    f = Film(a.anim, json.load(open(a.words)), a.end, a.clean, a.tier)
    e = f.edit()
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w') as h:
        json.dump(e, h)
    M = {k: {'release': round(b.shot['t0'], 3), 'make': round(b.make, 3)} for k, b in f.B.items()}
    print(f"{a.out}: {CUT['end'] / FPS:.2f} s, {len(f.shots)} shots; stop of read 1 at {f.stop1}; {M}")


if __name__ == '__main__':
    main()
