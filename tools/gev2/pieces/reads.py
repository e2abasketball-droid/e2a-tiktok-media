#!/usr/bin/env python3
"""ONE ACTION, SEVERAL ANSWERS: the reel format of the Zone Offense Remaster for any play that the engine knows. The play has a common part and two or three answers of the defence ("reads"),
each answer is a play of its own that is one and the same until the decision (scenario files with `base`, see docs/graphics-engine-v2/TACTICS_V2.md).

    python3 tools/gev2/pieces/reads.py tools/gev2/pieces/stories/zone-212-two-screens.json --out master.json            # bodies from $GEV2_ANIM
    python3 tools/gev2/pieces/reads.py <story> --end follow --out follow.json                                           # another last card of the story
    python3 tools/gev2/pieces/reads.py <story> --clean --out clean.json                                                 # the 3D action alone: no words, no floor graphics, no card
    python3 tools/gev2/pieces/reads.py <story> --check                                                                  # what is missing or does not fit, without writing anything
    cd template && node scripts/gev2-export.mjs master.json out.mp4 --preset reel --serve <bundle>

THE STORY FILE says what the play cannot know: who has which part, the texts, the words of the voice on which something happens and the first frame of every shot. All the rest (moments, people in the
picture, distances, cameras) comes from the marks and the drawn bodies of the plays. docs/graphics-engine-v2/kit/LECTURAS.md explains every key.

SHOTS   hook (the ball handler close, then the camera rises) - glimpse (the reward) - promise (the screens in one picture) - setup (one take from high: people, screens, decision, first answer) -
        finish1 - for every other answer: back (time runs back under the same camera), read, finish - recap (one new camera per answer) - card
RULES   the high camera never changes sides and stands in one and the same place at every decision: what is different is the defence, nothing else. Gold = attack, red = the defender who gives the
        advantage away, pale blue = the rest of the defence. At most two graphics at a time.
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
from gev2.pieces.tactical21 import clip_at, clock, follow  # noqa: E402

FPS = 30
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
#: a folder whose plays win over the ones of the repository (--plays): the same story with plays that were generated again
FIRST = None
#: one floor for both looks (the lighter blue of the teaching court: navy shirts stay visible on it)
FLOOR = {'key': '#1B466F', 'apron': '#17406A', 'circle': '#1B466F'}
#: the teaching view: marks are paint more than light (a red ring stays red on maple and on blue)
BOARD = {'proj': {'gain': 1.3, 'under': 0.8, 'ink': 0.6}, 'logo': {'center': 3.0, 'apron': 1.5}}
#: the high camera: degrees round the floor (0 = from half court, more = towards the side to which the ball goes), degrees from straight above, lens
HIGH = {'wide': (10, 52, 30), 'screens': (16, 54, 29), 'read': (27, 55, 28)}
#: free part of the picture (left, right, top, bottom): counter and title above, subtitle below
SAFE = {'wide': (0.03, 0.03, 0.2, 0.3), 'screens': (0.04, 0.04, 0.22, 0.31), 'read': (0.035, 0.04, 0.205, 0.3), 'near': (0.07, 0.07, 0.21, 0.315)}
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
QUIETLY = ['flight', 'line', 'angle', 'replay', 'contact', 'speed']


def play_file(name, ext):
    f = f'{FIRST}/{name}{ext}' if FIRST else ''
    return f if os.path.exists(f) else f'{PLAYS}/{name}{ext}'


class Branch(T.Story):
    """one of the plays with its drawn bodies (frame, at, body, ball: the ones of Story)"""

    def __init__(self, name, anim_dir):
        self.name = name
        self.play, self.intel = (json.load(open(play_file(name, e))) for e in ('.json', '.intel.json'))
        self.anim = Anim.load(f'{anim_dir}/{name}.anim.json')
        self.J = {i: self.anim.joints(i) for i in self.anim.players}
        self.M, B = self.play['marks'], self.play['ball']
        self.shot = next(b for b in B if b['type'] in ('shot', 'layup', 'dunk'))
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


def order(n, opening='ball'):
    """names of the shots of a film with n answers, in their order"""
    first = ['hook', 'glimpse', 'promise'] if opening == 'ball' else ['within', 'above', *[f'flash{i}' for i in range(1, n + 1)]]
    more = [x for i in range(2, n + 1) for x in (f'back{i}', f'read{i}', f'finish{i}')]
    return [*first, 'setup', 'finish1', *more, *[f'recap{i}' for i in range(1, n + 1)], 'card', 'end']


class Film:
    def __init__(self, story, anim_dir, words, end=None, clean=False, tier=None):
        self.S, self.words, self.clean, self.tier = story, words, clean, tier
        self.R = story['reads']
        self.B = [Branch(r['play'], anim_dir) for r in self.R]
        self.cut, self.last = story['cut'], end or next(iter(story['end']))
        self.opening = story.get('opening', 'ball')
        assert list(self.cut) == order(len(self.R), self.opening), f"the table `cut` needs these shots in this order: {order(len(self.R), self.opening)}"
        self.high = {**HIGH, **story.get('high', {})}
        c = story['cast']
        self.man, self.up, self.held, self.middle = c['ball'], c['screeners'], c['screened'], c['middle']
        self.side = story.get('side', 1)                                                       # 1 = the ball goes to the right of the picture, -1 = to the left (every angle turns round)
        self.look = {'kits': story.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        #: the one place of the high camera at every decision: everybody who matters in one of the answers, from the last screen to the catch
        b0, F = self.B[0], self.B[0].M['free']
        self.F, self.G = F, b0.M['go.start']
        w = np.arange(F - 0.14, F + 2.06, 0.2)
        big = [self.up[-1], self.middle, self.held[-1]]                                        # the last screen: who sets it, who runs into it, who stands behind it
        P = []
        for r, b in zip(self.R, self.B):
            if r['kind'] == 'comes' and b is b0:
                P += b.crowd(r['with'], w, rim=True) + b.crowd(big, [F - 0.04, F + 0.26, F + 0.66])
            elif r['kind'] == 'comes':
                P += b.crowd(self.ordered(r, b), w)
        self.READ = self.fit(P, 'read', 'read', 0.12)
        #: from there it goes in, slowly, to the people of the answer: another place for every answer, the same side and the same angle
        self.NEAR = []
        for r, b in zip(self.R, self.B):
            if r['kind'] == 'comes':
                f = b.feed
                self.NEAR.append(self.fit(b.crowd(self.ordered(r, b), [f['t0'], f['t0'] + (0.4 if b is b0 else 0.3), f['t1']], rim=True, ball=True), 'read', 'near', 0.12))
            else:
                self.NEAR.append(self.fit(b.crowd(r['with'], [F + 0.26, F + 0.56, F + 0.76]), 'read', 'near', 0.12))

    # ---- helpers
    def ordered(self, r, b):
        return r['with'] if b is self.B[0] else [b.finisher, *[i for i in r['with'] if i != b.finisher]]

    def fit(self, P, angle, safe, rest):
        yaw, pitch, fov = self.high[angle]
        return T.fit(P, self.side * yaw, pitch, fov, self.mirror(SAFE[safe]), rest=rest)

    def mirror(self, s):
        return s if self.side > 0 else (s[1], s[0], s[2], s[3])

    def d(self, k):
        ks = list(self.cut)
        return (self.cut[ks[ks.index(k) + 1]] - self.cut[k]) / FPS

    def t(self, k):
        return self.cut[k] / FPS

    def say(self, first, last=None, a=0.0):
        """film second at which a word begins (or the last one ends): 'the corner' = the word 'the' followed by 'corner'; ['two', 6.3] = the first 'two' after second 6.3"""
        if isinstance(first, list):
            first, a = first
        w, f = self.words, first.split()
        i = next((i for i, x in enumerate(w) if x['start'] >= a and x['word'] == f[0] and (len(f) == 1 or (i + 1 < len(w) and w[i + 1]['word'] == f[1]))), None)
        if i is None:
            raise SystemExit(f'the voice does not say "{first}" after second {a}')
        return w[i]['start'] if last is None else next(x['end'] for x in w[i:] if x['word'] == last)

    def add(self, k, b, K, cam, style, role, why, essential=(), **more):
        if self.clean:
            more = {q: v for q, v in more.items() if q not in ('floor', 'fx', 'calm')}
        over = {**self.look, 'court': FLOOR if style == 'socialV21' else BOARD}
        s = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': style, 'overrides': over, 'fps': FPS, 'shotClock': b.play.get('shotClock', 14), 'duration': round(self.d(k), 4), 'time': K, 'camera': cam,
             'cam': {'role': role, 'beat': k, 'why': why, 'essential': list(essential), **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}
        if k in self.S.get('tiers', {}):                       # drawing quality of one shot (tiers.ts); it wins over the one of the export
            s['tier'] = self.S['tiers'][k]
        self.at[k] = len(self.shots)
        self.shots.append(s)
        return s

    # ---- 1, 2, 3: the hook, the reward, the promise
    def hook(self):
        b, d, G, F, s = self.B[0], self.d('hook'), self.G, self.F, self.side
        p0 = round(G - 0.3, 3)
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        turn = self.S['hook'].get('yaw', [-62, -56])   # from which side the ball handler is seen: the ball must be free of his body on the first picture
        near = T.fit(b.crowd([self.man], [G - 0.3, G - 0.1, G + 0.1], ball=True), s * turn[0], 73, 31, self.mirror((0.1, 0.1, 0.385, 0.06)), rest=0.2)
        go = T.fit(b.crowd([self.man], [G + 0.2, G + 0.4, G + 0.5], ball=True), s * turn[1], 70, 31, self.mirror((0.12, 0.12, 0.385, 0.09)), rest=0.2)
        high = T.fit(b.crowd([self.man, *self.up, *self.held], [F - 1.14, F - 0.84, F - 0.54, F - 0.24, F - 0.14]) + b.crowd([self.middle], [F - 0.74]), s * -20, 55, 29, self.mirror((0.05, 0.05, 0.385, 0.2)), rest=0.0)
        cam = T.moves(near, [(0.1, 0.95, go), (0.55, 1.6, high)], d, push=0.012)
        tops = {'painter': 'playerRing', 'args': {'ids': self.held, 'state': 'helper'}, 'clip': [1.05, d], 'in': 0.25, 'out': 0.0}
        self.add('hook', b, K, cam, 'socialV21', 'hero', 'who has the ball, how he moves; then the camera rises and the two men at the top of the zone run into two screens', [{'ids': [self.man], 't0': p0, 't1': p0 + d}],
                 floor=[tops], allow=['flight', 'contact', 'line', 'angle', 'speed'])

    def glimpse(self):
        b, d, s = self.B[0], self.d('glimpse'), self.side
        p0 = round(b.make + 0.1 - d, 3)
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        cam = follow(b, K, d, [(0, {'ids': [b.finisher], 'rim': True, 'safe': self.mirror((0.1, 0.1, 0.37, 0.14)), 'rest': 0.3})], [(0, s * -31), (d, s * -24)], [(0, 60), (d, 62)], [(0, 33)], look=0.35, calm=0.3)
        self.add('glimpse', b, K, cam, 'socialV21', 'hero', 'the reward before the explanation: a lay-up with nobody there', [{'ids': [b.finisher], 't0': p0, 't1': p0 + d}], allow=['line', 'angle', 'replay'], again='a look ahead, the answer comes later')

    def promise(self):
        b, d, F, s = self.B[0], self.d('promise'), self.F, self.side
        p0, v = round(F - 1.02, 3), 0.55
        K = [[0, p0], [round(d, 4), round(p0 + v * d, 4)]]
        five = [self.man, *self.up, *self.held]
        a = T.fit(b.crowd(five, [F - 0.94, F - 0.74, F - 0.54, F - 0.34]), s * 72, 81, 31, self.mirror((0.05, 0.05, 0.36, 0.2)), rest=0.2)
        z = T.fit(b.crowd(five, [F - 0.04, F + 0.16]) + b.crowd([self.man], [F + 0.36, F + 0.46]), s * 60, 80, 31, self.mirror((0.05, 0.05, 0.36, 0.14)), rest=0.2)
        cam = T.moves(a, [(0.3, d + 0.3, z)], d, push=0.01)
        self.add('promise', b, K, cam, 'socialV21', 'hero', 'the two screens in one picture and the man who comes out between them', [{'ids': [self.man, *self.up], 't0': p0, 't1': p0 + v * d}], allow=['line', 'angle', 'replay', 'contact'], again='the action of the hook from the side it goes to')

    # ---- the other opening ("opening": "answers"): the man with the ball comes at us between his two screens, the whole zone from straight above, then every answer for half a second
    def within(self):
        b, d, F, s = self.B[0], self.d('within'), self.F, self.side
        q = {'yaw': [128, 118], 'pitch': [84, 82], 'fov': 34, 'from': -0.95, **self.S['hook'].get('within', {})}
        p0 = round(F + q['from'], 3)
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        who = [self.man, self.up[0], self.held[0]]
        cam = follow(b, K, d, [(0, {'ids': who, 'safe': (0.06, 0.14, 0.37, 0.1), 'rest': 0.25})], [(0, s * q['yaw'][0]), (d, s * q['yaw'][1])], [(0, q['pitch'][0]), (d, q['pitch'][1])], [(0, q['fov'])], look=0.3, calm=0.35)
        self.add('within', b, K, cam, 'socialV21', 'hero', 'he comes at us out of his two screens', [{'ids': [self.man], 't0': p0, 't1': p0 + d}], allow=['line', 'angle', 'contact', 'flight'])

    def above(self):
        b, d, F, s = self.B[0], self.d('above'), self.F, self.side
        p0 = round(F - 0.3, 3)
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        zone = [i for i in ALL if i[0] == 'X']
        a = T.fit(b.crowd([self.man, *self.up, *zone], [F - 0.3, F + 0.2, F + 0.7]), s * 6, 12, 32, self.mirror((0.03, 0.03, 0.37, 0.1)), rest=0.1)
        z = T.fit(b.crowd([self.man, *self.held, self.middle, self.R[0]['who']], [F + 0.7, F + 1.2, F + 1.5]), s * 16, 26, 32, self.mirror((0.06, 0.06, 0.37, 0.12)), rest=0.1)
        rings = [{'painter': 'playerRing', 'args': {'ids': self.held, 'state': 'error'}, 'clip': [0.0, d], 'in': 0.0, 'out': 0.0},
                 {'painter': 'playerRing', 'args': {'ids': [i for i in zone if i not in self.held], 'state': 'helper'}, 'clip': [0.0, d], 'in': 0.0, 'out': 0.0}]
        self.add('above', b, K, T.moves(a, [(0.1, d + 0.2, z)], d, push=0.004), 'tacticalV21', 'aerial', 'the whole zone from straight above: two men are taken out, the ball is through', [{'ids': [self.man], 't0': p0, 't1': p0 + d}],
                 floor=rings, look='tactical', allow=['line', 'angle', 'replay', 'contact'], again='the same second from above')

    def flashes(self):
        for i, (r, b) in enumerate(zip(self.R, self.B)):
            k, face = f'flash{i + 1}', r['kind'] == 'stays'
            d, a = self.d(k), {'yaw': [-20, -14], 'pitch': 70, 'fov': 36, **r.get('flash', {})}
            p0 = round(b.shot['t0'] - 0.3 if face else b.make + 0.12 - d, 3)
            K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
            need = {'ids': [b.finisher], 'rim': not face, 'safe': self.mirror((0.1, 0.1, 0.37, 0.09)), 'rest': 0.3}
            cam = follow(b, K, d, [(0, need)], [(0, self.side * a['yaw'][0]), (d, self.side * a['yaw'][1])], [(0, a['pitch'])], [(0, a['fov'])], look=0.25, calm=0.3)
            self.add(k, b, K, cam, 'socialV21', 'hero', 'the reward before the explanation', [], judge=False, again='a look ahead, the answer comes later', allow=QUIETLY)

    # ---- 4: the set-up and the first read in one take
    def setup(self):
        b, d, t0, r, V = self.B[0], self.d('setup'), self.t('setup'), self.R[0], self.S['say']
        M, G, F = b.M, self.G, self.F
        go = M[r['start']]
        stop, end = round(go + 0.07, 3), round(b.feed['t1'] + 0.07, 3)
        K = exact(round(F - (V['free'] - t0), 3), [('run', round(M['out'] + 0.1, 3), 1.0), ('run', stop, 0.45), ('hold', None), ('run', end, 1.0)], d)
        c = lambda t: clip_at(K, t)
        w = lambda s, *a, **k: self.say(s, *a, **k) - t0                                      # a word, in clip seconds
        wide = self.fit(b.crowd(ALL, [2.4, 3.9, 4.6]), 'wide', 'wide', 0.08)
        mid = self.fit(b.crowd([self.man, *self.up, *self.held, self.middle], [G - 1.1, G - 0.3, G + 0.1, G + 0.7, G + 1.4]), 'screens', 'screens', 0.12)
        cam = T.moves(wide, [(0.12, w(V['move']) + 0.55, mid), (c(G) + 0.75, c(F) + 0.47, self.READ), (c(stop + 0.01) - 0.55, d + 0.1, self.NEAR[0])], d, push=0.004)
        f = []
        # who screens (gold), whom (red), the way that opens
        f.append({'painter': 'playerRing', 'args': {'ids': self.up, 'state': 'open'}, 'clip': [round(w(V['screeners']), 3), round(c(G) + 0.1, 3)], 'in': 0.25, 'out': 0.3})
        f.append({'painter': 'playerRing', 'args': {'ids': self.held, 'state': 'error'}, 'clip': [round(w(V['screened']), 3), round(c(F) - 0.05, 3)], 'in': 0.25, 'out': 0.3})
        f.append({'painter': 'ghostRoute', 'args': {'id': self.man, 'from': G, 'to': M['go.end']}, 'clip': [round(c(G) + 0.1, 3), round(c(F) - 0.02, 3)], 'in': 0.15, 'out': 0.3})
        # the read: who comes, what he leaves, who takes it
        hold = c(stop - 0.002)
        self.stop1 = (round(t0 + hold, 3), round(t0 + c(stop + 0.01), 3))
        f += self.comes(r, b, K, w, hold, 0.42)
        calm = [{'clip': [round(w(r['say']['who']) - 0.1, 3), round(c(b.feed['t0']), 3)], 'players': r['with'], 'k': 0.62, 'in': 0.5, 'out': 0.5}]
        ess = [{'ids': ALL, 't0': K[0][1], 't1': 4.2}, {'ids': [self.man, *self.up, *self.held], 't0': 6.0, 't1': F}, {'ids': r['with'], 't0': F, 't1': b.feed['t1']}]
        self.add('setup', b, K, cam, 'tacticalV21', 'tactical', r['why'], ess, floor=f, calm=calm, fx=[{'fx': 'trail', 'args': {}, 'clip': [round(c(b.feed['t0']), 3), round(d, 3)]}], look='tactical',
                 again='the play of the hook from its first pass, now explained')

    def comes(self, r, b, K, w, hold, late):
        """a defender steps out: red ring on him, the floor that is free now, the way of the man who takes it"""
        c, V = (lambda t: clip_at(K, t)), r['say']
        return [{'painter': 'playerRing', 'args': {'ids': [r['who']], 'state': 'error'}, 'clip': [round(w(V['who']) - 0.05, 3), round(hold + late, 3)], 'in': 0.2, 'out': 0.25},
                {'painter': 'room', 'args': {'at': self.room(r, b), 'max': 1.7}, 'clip': [round(w(V['room']) - (0.45 if r['room'] == 'left' else 0.05), 3), round(c(b.feed['t0']), 3)], 'in': 0.2, 'out': 0.3},
                {'painter': 'ghostRoute', 'args': {'id': b.finisher, 'from': b.M[r['start']], 'to': round(b.feed['t1'], 3)}, 'clip': [round(hold + late, 3), round(c(b.feed['t1']) - 0.05, 3)], 'in': 0.15, 'out': 0.2}]

    def room(self, r, b):
        """the free floor: `left` = the place the defender stood on when the ball came free, half a step towards the rim (where he was needed); `catch` = where the ball arrives"""
        if r['room'] == 'catch':
            return [round(float(x), 2) for x in (np.array(b.at(b.finisher, b.feed['t1'])) + [0, 0.35])]
        p, h = np.array(b.at(r['who'], b.M['free'])), np.array(T.HOOP[:2])
        return [round(float(x), 2) for x in p + (h - p) / np.linalg.norm(h - p) * 0.9]

    # ---- the way back to the decision: the last second runs backwards under the same camera, then the other answer goes on from the same picture
    def back(self, i):
        k, b, p1, p0 = f'back{i + 1}', self.B[i - 1], round(self.F + 1.16, 3), round(self.F - 0.19, 3)
        d = self.d(k)
        K = [[round(d * u, 4), round(p1 + (p0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add(k, b, K, T.moves(self.READ, [], d, push=0.004), 'tacticalV21', 'tactical', 'time runs back to the same moment under the same camera', [], look='tactical', judge=False, again='the way back to the decision', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    def read(self, i):
        k, r, b = f'read{i + 1}', self.R[i], self.B[i]
        d, t0, F = self.d(k), self.t(k), self.F
        w, p0 = (lambda s, **q: self.say(s, **q) - t0), round(F - 0.19, 3)
        if r['kind'] == 'comes':
            stop, end = round(b.M[r['start']] - 0.02, 3), round(b.feed['t1'] + 0.07, 3)
            K = exact(p0, [('run', round(F + 0.26, 3), 1.0), ('run', stop, 0.5), ('hold', None), ('run', end, 1.0)], d)
            c = lambda t: clip_at(K, t)
            hold = c(stop - 0.002)
            calm = [{'clip': [round(w(r['say']['who']) - 0.1, 3), round(c(b.feed['t0']), 3)], 'players': r['with'], 'k': 0.62, 'in': 0.5, 'out': 0.5}]
            self.add(k, b, K, T.moves(self.READ, [(hold + 0.1, d + 0.1, self.NEAR[i])], d, push=0.004), 'tacticalV21', 'tactical', r['why'], [{'ids': r['with'], 't0': p0, 't1': end}], floor=self.comes(r, b, K, w, hold, 0.3), calm=calm,
                     fx=[{'fx': 'trail', 'args': {}, 'clip': [round(c(b.feed['t0']), 3), round(d, 3)]}], look='tactical', again='same moment, other answer', allow=['replay', 'line'])
            return
        stop, end = round(F + 0.56, 3), round(b.shot['t0'] - 0.62, 3)
        K = exact(p0, [('run', round(F + 0.26, 3), 1.0), ('run', stop, 0.5), ('hold', None), ('run', end, 1.0)], d)
        f = [{'painter': 'playerRing', 'args': {'ids': [r['who']], 'state': 'helper'}, 'clip': [round(w(r['say']['who']), 3), round(d, 3)], 'in': 0.2, 'out': 0.0},
             {'painter': 'room', 'args': {'id': b.finisher, 'ring': True, 'max': 2.0}, 'clip': [round(w(r['say']['room']) - 0.1, 3), round(d, 3)], 'in': 0.2, 'out': 0.0}]
        calm = [{'clip': [round(w(r['say']['who']) - 0.1, 3), round(d + 0.5, 3)], 'players': r['with'], 'k': 0.5, 'in': 0.5, 'out': 0.5}]
        self.add(k, b, K, T.moves(self.READ, [(0.2, d + 0.35, self.NEAR[i])], d, push=0.0), 'tacticalV21', 'tactical', r['why'], [{'ids': r['with'], 't0': p0, 't1': end}], floor=f, calm=calm, look='tactical', again='same moment, other answer', allow=['replay', 'line'])

    def finish(self, i, slow=0.62):
        k, r, b, s = f'finish{i + 1}', self.R[i], self.B[i], self.side
        d, a = self.d(k), r['finish']
        if r['kind'] == 'stays':                                                              # the whole shot in one look
            t = b.shot['t0']
            p0 = round(t - 0.62, 3)
            K = exact(p0, [('run', round(t + 0.1, 3), 0.6), ('run', round(b.make + 0.08, 3), 0.92)], d)
            c = lambda t: clip_at(K, t)
            self.off = round(self.t(k) + c(t), 3)                                             # the ball leaves the hand
            need = [(0, {'ids': [b.finisher], 'rim': True, 'safe': self.mirror((0.1, 0.14, 0.285, 0.265)), 'rest': 0.2}), (c(t) + 0.25, {'ids': [b.finisher], 'rim': True, 'extra': b.arc(t, b.make), 'safe': self.mirror((0.06, 0.1, 0.18, 0.2)), 'rest': 0.2})]
            cam = follow(b, K, d, need, [(0, s * a['yaw'][0]), (c(b.make), s * a['yaw'][1])], [(0, a['pitch'][0]), (c(b.make), a['pitch'][1])], [(0, a.get('fov', 40))], look=0.12, calm=0.35)
            self.add(k, b, K, cam, 'socialV21', 'hero', 'the whole shot in one look: last dribble, feet, wrist, arc, net', [{'ids': [b.finisher], 't0': p0, 't1': b.make}], allow=['line', 'angle', 'replay'],
                     **({} if self.opening == 'ball' else {'again': 'the shot of the hook, now with its reason'}))
            return
        p0 = round(b.feed['t1'] + 0.07, 3)
        K = exact(p0, [('run', round(b.make + 0.09, 3), slow)], d)
        c = lambda t: clip_at(K, t)
        up = next((t for t in np.arange(p0, b.shot['t0'], 1 / FPS) if min(q[2] for q in b.body(b.finisher, t)) > 0.1), b.shot['t0'] - 0.2)
        need = [(u, {'ids': [b.finisher], 'rim': True, 'safe': self.mirror((0.07, 0.08, 0.285, low)), 'rest': 0.3}) for u, low in ((0, 0.305), (c(up), 0.235))]      # his steps stay clear of the subtitle, then the lens comes in with the jump
        cam = follow(b, K, d, need, [(0, s * a['yaw'][0]), (c(b.make), s * a['yaw'][1])], [(0, a['pitch'][0]), (c(b.make), a['pitch'][1])], [(0, a.get('fov', 38))], look=0.2, calm=0.35)
        self.add(k, b, K, cam, 'socialV21', 'hero', 'the advantage is explained: now it is a basket', [{'ids': [b.finisher], 't0': p0, 't1': b.make + 0.2}], allow=['line', 'angle', 'replay'],
                 **({'again': 'the lay-up of the hook, now with its reason'} if i == 0 or self.opening != 'ball' else {}))

    def recap(self):
        """the answers again from places that were not used yet"""
        for i, (r, b) in enumerate(zip(self.R, self.B)):
            k, a, face = f'recap{i + 1}', r['again'], r['kind'] == 'stays'
            d, v = self.d(k), 0.72
            p0 = round(b.shot['t0'] - 0.42 if face else b.make + 0.14 - d * v, 3)
            K = [[0, p0], [round(d, 4), round(p0 + d * v, 4)]]
            need = {'ids': [b.finisher], 'rim': not face, 'ball': not face, 'safe': (0.12, 0.12, 0.35, 0.13) if face else (0.08, 0.08, 0.33, 0.13), 'rest': 0.3}
            cam = follow(b, K, d, [(0, need)], [(0, self.side * a['yaw'][0]), (d, self.side * a['yaw'][1])], [(0, a['pitch'])], [(0, 50 if face else 38)], look=0.2, calm=0.3)
            self.add(k, b, K, cam, 'socialV21', 'hero', 'the answer again, short, from a new place', [], judge=False, again='the three answers side by side', allow=QUIETLY)

    def card(self):
        b, d = self.B[-1], self.d('card')
        cam = self.shots[-1]['camera'][-1]
        self.add('card', b, [[0, b.make + 0.14], [round(d, 4), round(b.make + 0.15, 4)]], [{**cam, 'at': 0}], 'socialV21', 'aerial', 'last card', [], still='navy', judge=False, allow=QUIETLY, tier='DEVELOPMENT')       # the card covers all of the picture: no time for a scene nobody sees

    # ---- words
    def layers(self):
        t, s, S, L, n = self.t, self.say, self.S, [], len(self.R)
        tops, V = dict(size=168, y=0.137), S['say']
        L.append({'type': 'statement', 't0': -0.6, 't1': round(t('promise' if self.opening == 'ball' else 'flash1') - 0.05, 3), 'args': {'lines': S['hook']['lines'], 'at': [0, *[0.6 + s(q) - e for q, e in zip(S['hook']['say'], (0.1, 0.06))]], 'rule': False, **tops}})
        a, *z = S['promise']['say']
        L.append({'type': 'statement', 't0': round(s(a) - 0.1, 3), 't1': round(t('setup') - 0.04, 3), 'args': {'lines': S['promise']['lines'], 'at': [0, *[round(s(q) - s(a), 3) for q in z]], 'size': 190, 'y': 0.182}})
        reveal = [round(t(f'finish{i}') + 0.12, 3) for i in range(1, n + 1)]
        starts = [round(s(V['decide']) - 0.1, 3), *[t(f'read{i}') for i in range(2, n + 1)]]
        L.append({'type': 'tracker', 't0': round(s(z[0]), 3), 't1': round(t('card') + 0.3, 3), 'args': {'items': [{'word': r['tab'], 'at': u, 'from': f} for r, u, f in zip(self.R, reveal, starts)]}})
        for i, r in enumerate(self.R):
            a, z = reveal[i] + 0.1, t(f'back{i + 2}') if i < n - 1 else t('recap1') - 0.1
            if r['kind'] == 'stays':                                                          # a shot needs the picture for itself once the ball is in the air
                a, z = t(f'finish{i + 1}') - 0.02, self.off + 0.1
            L.append({'type': 'statement', 't0': round(a, 3), 't1': round(z - 0.03, 3), 'args': {'lines': [r['title']], 'size': 178, 'y': 0.182}})
        for i, r in enumerate(self.R):
            z = f'recap{i + 2}' if i < n - 1 else 'card'
            L.append({'type': 'statement', 't0': round(t(f'recap{i + 1}') - 0.1, 3), 't1': round(t(z) - (0.04 if z == 'card' else 0.1), 3), 'args': {'lines': [r['recap']], 'size': 236, 'y': 0.182, 'rule': False}})
        cues, a = [], 0.0
        for first, last, text in S['subs']:
            x = s(first, a=a)
            y = s(first, last, a=a)
            cues.append({'t0': round(x - 0.05, 3), 't1': round(y + 0.12, 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        whole = round(self.cut['end'] / FPS, 3)
        L.append({'type': 'subtitles', 't0': 0, 't1': whole, 'args': {'cues': cues}})
        L.append({'type': 'cta', 't0': round(t('card') - 0.12, 3), 't1': whole, 'args': S['end'][self.last]})
        return L

    def edit(self):
        if self.opening == 'ball':
            self.hook(), self.glimpse(), self.promise()
        else:
            self.within(), self.above(), self.flashes()
        self.setup(), self.finish(0)
        for i in range(1, len(self.R)):
            self.back(i), self.read(i), self.finish(i)
        self.recap()
        if not self.clean:
            self.card()
        n = self.cut['card'] if self.clean else self.cut['end']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], **({'tier': self.tier} if self.tier else {}), 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    # ---- does the story fit?
    def check(self):
        """things a person would only see after an hour of drawing"""
        out = []
        for i, (r, b) in enumerate(zip(self.R, self.B)):
            m = b.M.get('free')
            if m is None:
                out.append(f"{r['play']}: no mark `free` (the moment of the decision)")
            elif abs(m - self.F) > 0.02:
                out.append(f"{r['play']}: the decision is at {m:.2f} s, in the first play at {self.F:.2f} s: the answers are not one play until then")
            if r['kind'] == 'comes' and b.feed is None:
                out.append(f"{r['play']}: somebody comes, but there is no pass")
            for t in np.arange(max(0.0, self.F - 2.5), self.F, 0.25):
                far = max(ALL, key=lambda q: math.dist(self.B[0].at(q, t)[:2], b.at(q, t)[:2]))
                if math.dist(self.B[0].at(far, t)[:2], b.at(far, t)[:2]) > 0.45:                # less than a step: another foot in front, nobody sees it
                    out.append(f"{r['play']}: {far} stands somewhere else than in the first play at {t:.2f} s, before the decision")
                    break
            near, x = min((math.dist(b.at(x, b.shot['t0'])[:2], b.at(b.finisher, b.shot['t0'])[:2]), x) for x in ALL if x[0] == 'X')
            if near < 1.5:
                out.append(f"{r['play']}: {x} is only {near:.1f} m from {b.finisher} when he shoots: that is not an advantage")
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s (rule: at most 2.9 s)")
        long = [q['text'] for q in self.cues if max(map(len, q['text'].split('\n'))) > 30]
        out += [f'subtitle line too long: {q!r}' for q in long]
        if any(z <= a for a, z in zip(list(self.cut.values()), list(self.cut.values())[1:])):
            out.append('the table `cut` does not go up')
        return out


def srt(cues):
    at = lambda t: f"00:00:{int(max(0, t)):02d},{int(round(max(0, t) * 1000)) % 1000:03d}"
    return '\n'.join(f"{i}\n{at(q['t0'])} --> {at(q['t1'])}\n{q['text']}\n" for i, q in enumerate(cues, 1))


def over(a, b):
    """a with b on top: objects are merged, everything else is replaced whole"""
    return {**a, **{k: over(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v for k, v in b.items()}}


def load(path):
    """(story, words of the voice). A story may be a variant of another one next to it: {"base": "that.json", ...only what changes}. Besides the keys of a story a variant can say
    "flip": true (the plays of tools/gev2/motion/flip.py, to the other side) and "read": {"cut": {...}} (something else for one answer, without repeating the list)"""
    here = os.path.dirname(os.path.abspath(path))
    s = json.load(open(path))
    if 'base' in s:
        v, s = s, load(os.path.join(here, s['base']))[0]
        s = over(s, {k: x for k, x in v.items() if k not in ('base', 'flip', 'read', 'cut')})
        s['cut'] = v.get('cut', s['cut'])                                                      # the table of the shots only makes sense whole
        s['reads'] = [{**over(r, v.get('read', {}).get(r['key'], {})), 'play': r['play'] + ('-flip' if v.get('flip') else '')} for r in s['reads']]
        if v.get('flip') and 'side' not in v:
            s['side'] = -s.get('side', 1)
    return s, json.load(open(os.path.join(here, s['words'])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--out', default='/tmp/gev2/reads.json')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'), help='folder with the bodies of the plays (read only)')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays (e.g. template/tactical/plays/v3)')
    ap.add_argument('--end', help='which last card of the story (default: the first one)')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--tier')
    ap.add_argument('--mix', help='finished sound file: goes into the edit as its only sound')
    ap.add_argument('--srt', help='writes the subtitles as a file too')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    global FIRST
    FIRST = a.plays
    S, words = load(a.story)
    f = Film(S, a.anim, words, a.end, a.clean, a.tier)
    e = f.edit()
    bad = f.check()
    print('\n'.join('CHECK ' + b for b in bad) or 'CHECK nothing found')
    if a.check:
        sys.exit(1 if bad else 0)
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w') as h:
        json.dump(e, h)
    if a.srt and f.cues:
        with open(a.srt, 'w') as h:
            h.write(srt(f.cues))
    print(f"{a.out}: {sum(s['duration'] for s in e['shots']):.2f} s, {len(e['shots'])} shots; " + ', '.join(f"{r['key']} {b.shot['t0']:.2f} / {b.make:.2f}" for r, b in zip(f.R, f.B)) + ' (release / in the net, play seconds)')


if __name__ == '__main__':
    main()
