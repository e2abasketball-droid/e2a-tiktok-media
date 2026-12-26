#!/usr/bin/env python3
"""THE OFF-BALL REEL: one action without the ball, explained step by step (format made for "E2A_OFF_BALL_CURL", owner brief 25 Dec 2026, Miami v Washington reference).
One play (baseline cut, screen on the block, curl, feed, finish: tools/gev2/tactics/scenarios/obc/gev2-obc.json), one voice take, Graphics Engine V3.
Reusable for any play where the advantage is made by the man WITHOUT the ball (curl, back cut, flare, pin-down...): the cast is in the story (`cast`), the moments come from the play marks.

    python3 tools/gev2/pieces/offball.py tools/gev2/pieces/stories/off-ball-curl.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/offball.py <story> --anim DIR --check

SHOTS   hook (cinematic: the cutter coming round the screen, slow, frozen; the ball is in the picture but he is the light) - rewind (time runs back to the start under the main camera) -
        setup (main tactical camera, ten men: who is who, the entry pass, then the light moves to the man away from the ball and his way is drawn hollow) - screen (detail camera at the block:
        the cut along the baseline, the contact, the defender's way cut off, the live separation) - key (frozen beside the screener: the straight way he does NOT take, then the curl) -
        window (main camera again: the defender has lost his place, the passing window opens with the measured clearance and closes at the catch) - finish (the lay-up, slow) -
        recap (from above: SCREEN, SEPARATION, FINISH on the floor where they happened) - end (the curl again, slow, clean, the logo).
RULES   gold = the attacker who matters, red = only the defender who loses his place, pale blue = others; dashed = what has not happened yet; every line follows the drawn bodies;
        never more than two floor graphics at once; titles are `headline` layers placed by tools/gev2/pieces/placement.py (never over players, ball, rim or floor graphics).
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
ORDER = ['hook', 'rewind', 'setup', 'screen', 'key', 'window', 'finish', 'recap', 'end', 'last']
WHITE, GOLD, RED = '#FFFFFF', '#C9A24D', '#E5484D'
SAFE = (0.04, 0.04, 0.215, 0.3)          # left, right, top, bottom of the picture kept free (titles above, subtitles below)
CAST = {'ball': 'O1', 'passer': 'O4', 'screener': 'O5', 'cutter': 'O3', 'chaser': 'X3', 'big': 'X5', 'on_passer': 'X4'}


class Reel:
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.mx = -1.0 if S.get('mirror') else 1.0           # plays mirrored with tools/gev2/motion/flip.py (trial version): places written in metres go to the other side
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, c = self.b, self.c
        a = S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.2, 2.4, 3.6, 4.6], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        # the passer, the cutter, the screener and their three defenders from the curl to the catch: the camera of the window
        self.WIN = T.fit(b.crowd([c['passer'], c['cutter'], c['screener'], c['chaser'], c['big'], c['on_passer']], [3.5, 3.8, 4.1, 4.3], rim=True), S['cams'].get('win', a[0]), a[1] + 4, a[2], SAFE, rest=0.12)
        d = S['cams']['detail']
        self.DETAIL = T.fit(b.crowd([c['cutter'], c['screener'], c['chaser'], c['big']], [2.6, 3.0, 3.34, 3.6], rim=True), d[0], d[1], d[2], SAFE, rest=0.15)
        self.KEY = T.fit(b.crowd([c['cutter'], c['screener'], c['chaser'], c['big']], [3.4, 3.7, 4.0, 4.17], rim=True), d[0], d[1], d[2], SAFE, rest=0.15)

    # ---- helpers
    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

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
        if k in self.S.get('tiers', {}):
            s['tier'] = self.S['tiers'][k]
        self.at[k] = len(self.shots)
        self.shots.append(s)
        return s

    def ring(self, ids, state, a, z, i=0.25, o=0.25):
        return {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}

    def line(self, a, b, z0, z1, color=WHITE, w=0.045, dash=None, draw=0.35, why=None):
        args = {'a': a, 'b': b, 'color': color, 'width': w, 'draw': draw, **({'why': why, 'error': True} if why else {})}
        if dash is not None:
            args['dash'] = dash
        return {'painter': 'pass', 'args': args, 'clip': [round(z0, 3), round(z1, 3)], 'in': 0.15, 'out': 0.25}

    def calm(self, players, a, z, k=0.55):
        return {'clip': [round(a, 3), round(z, 3)], 'players': players, 'k': k, 'in': 0.5, 'out': 0.4}

    # ---- 1 the hook: the cutter comes round the screen, slow, frozen beside the screener; the ball is in the picture, he is the light
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        f = M['curl.shoulder']
        K = [[0, 2.45], [1.5, 3.05], [2.9, f], [d, round(f + 0.004, 4)]]
        if self.S.get('hook_payoff'):                     # trial version: the payoff first, the ball arrives in his hands and the picture stops there
            f = M['feed.catch']
            K = [[0, round(f - 1.5, 4)], [1.5, round(f - 0.9, 4)], [2.9, f], [d, round(f + 0.004, 4)]]
        self.hook_end = K[-1][1]
        a = self.S['cams']['hook']
        rim = bool(self.S.get('hook_payoff'))             # the catch happens near the basket: keep the rim (and the measured distance) in the picture
        need = [(0, {'ids': [c['cutter'], c['screener'], c['chaser'], c['passer']], 'ball': True, 'rim': rim, 'safe': (0.06, 0.06, 0.25, 0.26), 'rest': 0.25}),
                (2.3, {'ids': [c['cutter'], c['screener'], c['chaser'], c['passer']], 'ball': True, 'rim': rim, 'safe': (0.07, 0.07, 0.25, 0.26), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fl = [self.ring([c['cutter']], 'open', 0.25, 3.0, 0.35, 0.25),               # the ring gives way to the measured distance (two graphics at most)
              {'painter': 'closeoutDistance', 'args': {'d': c['chaser'], 'o': c['cutter']}, 'clip': [3.0, round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the man without the ball comes round the screen: slow, then frozen; the ball is in the picture, he is the light',
                 [{'ids': [c['cutter'], c['passer']], 't0': K[0][1], 't1': f}], floor=fl, calm=[self.calm([c['cutter']], 0.2, d + 0.3, 0.5)], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 time runs back to the first picture under the main camera
    def rewind(self):
        d, p1 = self.d('rewind'), self.hook_end
        K = [[round(d * u, 4), round(p1 + (0.0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind', K, T.moves(self.MAIN, [], d, push=0.003), 'tacticalV21', 'tactical', 'time runs back to the start of the play', [], look='tactical', judge=False,
                 again='the way back to the start', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    # ---- 3 who is who, the entry pass, then the light moves away from the ball
    def setup(self):
        b, c, d, t0, M = self.b, self.c, self.d('setup'), self.t('setup'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        rel = M['entry.release']
        go = w('passes') + 0.03 - rel                              # the ball leaves the hands on "passes"
        e1 = go + 1.15
        K = [[0, 0.0], [round(go, 4), 0.0], [round(e1, 4), 1.15], [round(d, 4), round(1.15 + (d - e1) * 0.4, 4)]]
        self.setup_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        real = w('real')
        cam = T.moves(self.MAIN, [(real, d + 0.3, self.MAIN_NEAR())], d, push=0.004)
        fl = [self.line(c['ball'], c['passer'], cc(rel) - 0.05, cc(M['entry.catch']) + 0.45, WHITE, 0.04),
              {'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': M['base.start'], 'to': M['curl.catch'], 'color': GOLD, 'k': 0.7}, 'clip': [round(w('away') - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('setup', K, cam, 'tacticalV21', 'tactical', 'ten men: who is who, the entry pass to the power forward, then the light goes to the small forward away from the ball',
                 [{'ids': ALL, 't0': 0.0, 't1': 1.2}, {'ids': [c['cutter'], c['screener'], c['chaser']], 't0': 1.2, 't1': K[-1][1]}],
                 floor=fl, calm=[self.calm([c['cutter'], c['screener'], c['chaser']], real - 0.1, d + 0.3)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the rewind: the play from its first second, under the main camera')

    def MAIN_NEAR(self):
        c, a = self.c, self.S['cams']['main']
        P = self.b.crowd([c['cutter'], c['screener'], c['chaser'], c['big'], c['passer'], c['on_passer']], [1.4, 2.2, 3.0], rim=True)
        return T.fit(P, a[0], a[1] + 3, a[2], SAFE, rest=0.12)

    # ---- 4 the screen, close: the cut along the baseline, the contact, the defender's way cut off, the separation measured live
    def screen(self):
        b, c, d, t0, M = self.b, self.c, self.d('screen'), self.t('screen'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        hit, f = M['contact.scr'], M['curl.shoulder']
        p0 = round(max(self.setup_end - 0.35, 2.3), 3)
        K = [[0, p0], [round(w('using'), 4), 2.98], [round(w('screen') + 0.05, 4), hit], [round(d, 4), round(f - 0.002, 4)]]
        cc = lambda t: clip_at(K, t)
        sep = w('separation')
        want = self.pos(c['cutter'], hit + 0.45)                     # where he was running to: his man
        late = sep + 0.45                                                            # after the title: never more than two graphics
        fl = [self.ring([c['cutter']], 'open', 0.1, w('screen') - 0.25, 0.25, 0.2),
              {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['chaser'], 't': hit, 'held': 1.2}, 'clip': [round(cc(hit) - 0.02, 3), round(sep + 0.2, 3)], 'in': 0.05, 'out': 0.25},
              self.line(self.pos(c['chaser'], hit - 0.12), want, late, d, RED, 0.035, [0.22, 0.16], 0.3, why='the way X3 wanted to follow his man: the screen cuts it off'),
              {'painter': 'closeoutDistance', 'args': {'d': c['chaser'], 'o': c['cutter']}, 'clip': [round(late, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('screen', K, T.moves(self.DETAIL, [], d, push=0.004), 'tacticalV21', 'detail', 'close at the block: the cut along the baseline, the screener set with both feet, the defender runs into him and his way is cut off',
                 [{'ids': [c['cutter'], c['screener'], c['chaser']], 't0': p0, 't1': f}], floor=fl, calm=[self.calm([c['cutter'], c['screener'], c['chaser']], 0.0, d + 0.3)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='closer, from the baseline side: the cut and the screen the main camera showed from far')

    # ---- 5 the key: frozen beside the screener; the straight way he does not take; the curl back to the rim
    def key(self):
        b, c, d, t0, M = self.b, self.c, self.d('key'), self.t('key'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        f = M['curl.shoulder']
        K = [[0, f], [round(w('Instead'), 4), round(f + 0.002, 4)], [round(w('curls'), 4), 3.56], [round(d, 4), 3.66]]
        p = np.array(self.b.at(c['cutter'], f)[:2])
        straight = [round(float(p[0] + 1.5 * self.mx), 2), round(float(max(0.75, p[1] - 0.1)), 2)]     # on along the baseline, out to the corner
        catch = self.pos(c['cutter'], M['curl.catch'])
        fl = [self.line(self.pos(c['cutter'], f), straight, w('continuing') - 0.1, w('curls') - 0.15, WHITE, 0.05, [0.2, 0.14], 0.35),
              {'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': f, 'to': M['finish.release'], 'color': GOLD, 'k': 1.0}, 'clip': [round(w('curls') - 0.1, 3), round(d, 3)], 'in': 0.25, 'out': 0.0}]
        self.add('key', K, T.moves(self.DETAIL, [(w('curls'), d + 0.2, self.KEY)], d, push=0.003), 'tacticalV21', 'detail',
                 'frozen beside the screener: straight on would take him away; he curls back to the rim, the defender is behind the screener',
                 [{'ids': [c['cutter'], c['screener'], c['chaser']], 't0': f, 't1': 3.66}], floor=fl, calm=[self.calm([c['cutter'], c['screener'], c['chaser']], 0.0, d + 0.3, 0.5)],
                 look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay', 'contact'], again='the moment of the screen, frozen')

    # ---- 6 the window: back to the tactical picture, the defender has lost his place, the corridor opens, the pass, the catch
    def window(self):
        b, c, d, t0, M = self.b, self.c, self.d('window'), self.t('window'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        rel, cat = M['feed.release'], M['feed.catch']
        go = w('delivers') + 0.02
        K = [[0, 3.66], [round(go - 0.2, 4), round(rel - 0.016, 4)], [round(go, 4), rel], [round(d, 4), round(rel + (d - go), 4)]]
        cc = lambda t: clip_at(K, t)
        fl = [self.ring([c['chaser']], 'error', 0.0, w('passing') - 0.1, 0.0, 0.25),
              {'painter': 'closeoutDistance', 'args': {'d': c['chaser'], 'o': c['cutter']}, 'clip': [round(w('defender') - 0.05, 3), round(w('passing') - 0.1, 3)], 'in': 0.25, 'out': 0.25},
              {'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['cutter'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [round(w('passing') - 0.05, 3), round(cc(cat) + 0.12, 3)], 'in': 0.4, 'out': 0.15}]
        self.add('window', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'the defender is behind the screener, the passing window opens as wide as the measured clearance; the ball goes at the right moment and the window closes at the catch',
                 [{'ids': [c['passer'], c['cutter'], c['chaser'], c['big']], 't0': 3.66, 't1': cat}], floor=fl, calm=[self.calm([c['passer'], c['cutter'], c['chaser'], c['big']], 0.0, d + 0.3, 0.6)],
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(cc(rel), 3), round(d, 3)]}], look='tactical', allow=['line', 'angle', 'flight', 'replay'],
                 **({'again': 'the pass and the catch the hook showed first, now with the window that made them'} if self.S.get('hook_payoff') else {}))

    # ---- 7 the finish, slow, from the floor
    def finish(self):
        b, d, a = self.b, self.d('finish'), self.S['cams']['finish']
        p0 = round(self.M['feed.catch'] - 0.05, 3)
        K = [[0, p0], [round(d, 4), round(p0 + d * 0.68, 4)]]
        cc = lambda t: clip_at(K, t)
        need = [(0, {'ids': [b.finisher], 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}), (cc(b.shot['t0']), {'ids': [b.finisher], 'rim': True, 'extra': b.arc(b.shot['t0'], b.make), 'safe': (0.07, 0.07, 0.22, 0.24), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (cc(b.make), a['yaw'][1])], [(0, a['pitch'][0]), (cc(b.make), a['pitch'][1])], [(0, a['fov'])], look=0.2, calm=0.35)
        self.add('finish', K, cam, 'socialV21', 'hero', 'the advantage becomes a basket: catch on the move, gather, lay-up, net', [{'ids': [b.finisher], 't0': p0, 't1': b.make}], allow=['line', 'angle', 'replay', 'flight'],
                 again='the catch of the window, now from the floor')

    # ---- 8 from above: screen, separation, finish where they happened
    def recap(self):
        b, c, d, t0, M = self.b, self.c, self.d('recap'), self.t('recap'), self.M
        K = [[0, 2.95], [4.1, 5.05], [round(d, 4), 5.3]]
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['recap']
        six = [c['passer'], c['cutter'], c['screener'], c['chaser'], c['big'], c['on_passer']]
        # the words go on the empty floor between the action and the basket (never outside it, where the lens would cut them)
        m = self.mx
        at = {'SCREEN': lambda t: [1.0 * m, 2.95],                                     # under the screen, inside the lane
              'SEPARATION': lambda t: [0.5 * m, 4.3],                                    # under the curl, where the gap opened
              'FINISH': lambda t: [-1.5 * m, 1.9]}                                      # beside the rim
        P = list(b.crowd(six, [3.0, 3.7, 4.6], rim=True))
        for word, mk in self.S['recap_words']:
            x, y = at[word](M[mk])
            P += [[x - 0.2 * len(word), y, 0.0], [x + 0.2 * len(word), y, 0.0]]                                  # the whole word inside the picture
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.35), [], d, push=0.003)
        fl = [{'painter': 'route', 'args': {'id': c['cutter'], 'from': M['base.start'], 'to': M['finish.release'], 'color': GOLD}, 'clip': [0.1, round(d, 3)], 'in': 0.3, 'out': 0.0}]
        for word, mk in self.S['recap_words']:
            tm = M[mk]
            fl.append({'painter': 'floorWord', 'args': {'at': [round(x, 2) for x in at[word](tm)], 'text': word, 'size': 0.5}, 'clip': [round(cc(tm), 3), round(d, 3)], 'in': 0.25, 'out': 0.0})
        for q in fl:
            q['beat'] = 'recap'                                                         # three words of one action: one idea
        self.add('recap', K, cam, 'tacticalV21', 'aerial', 'from above, once more: the screen, the separation, the finish, each written where it happened', [{'ids': six, 't0': 2.95, 't1': 5.05}],
                 floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'], again='the whole action from above')

    # ---- 9 the curl again, slow, clean: the logo
    def end(self):
        b, c, d, a = self.b, self.c, self.d('end'), self.S['cams']['end']
        K = [[0, 3.05], [round(d, 4), round(3.05 + d * 0.25, 4)]]
        need = [(0, {'ids': [c['cutter'], c['screener'], c['chaser']], 'safe': (0.1, 0.1, 0.3, 0.3), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.3, calm=0.45)
        self.add('end', K, cam, 'socialV21', 'hero', 'the curl round the screen again, slow and without graphics, under the logo', [{'ids': [c['cutter'], c['screener']], 't0': 3.05, 't1': K[-1][1]}],
                 allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the curl as the last picture')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, at=None, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': at or [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        L = [H(Ti['hook'], 0.08, t('rewind') - 0.05, {'size': 118, 'min': 84, 'prefer': 'top', 'align': ['left', 'center', 'right'], 'pad': 6}, [0.0, round(s('dangerous') - 0.1, 3)], plate=False),
             H(Ti['away'], s('away') - 0.1, t('screen') - 0.05, {'size': 66, 'min': 46, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6}),
             H(Ti['screen'], s('screen') - 0.15, s('separation') + 0.4, {'size': 66, 'min': 46, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6}),
             H(Ti['curl'], s('curls') - 0.1, t('window') - 0.05, {'size': 70, 'min': 48, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6}),
             H(Ti['window'], s('window') - 0.1, s('delivers'), {'size': 66, 'min': 46, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6}),
             H(Ti['lesson'], s('Great') - 0.08, t('end') - 0.05, {'size': 92, 'min': 50, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 1.2, 'fallback': {'lines': ['*MOVEMENT*'], 'size': 70, 'min': 50}}, plate=False)]
        for who, text, w0, w1 in S['labels']:                                         # role labels one after the other with the words (never more than two graphics)
            L.append({'type': 'callout', 't0': round(s(w0) - 0.1, 3), 't1': round(s(w1, a=s(w0)) - 0.1, 3), 'args': {'on': who, 'text': text, 'dx': 0.06, 'dy': -0.07}})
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
        self.hook(), self.rewind(), self.setup(), self.screen(), self.key(), self.window(), self.finish(), self.recap(), self.end()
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
        wk = self.shots[self.at['window']]['time']
        if abs(self.t('window') + clip_at(wk, M['feed.release']) - self.say('delivers')) > 0.25:
            out.append('window: the ball does not leave the hands on "delivers"')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        for s in self.shots:                                                             # no play second past the drawn bodies
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'cutter_to_defender_at_contact_m': dist(c['cutter'], c['chaser'], M['contact.scr']),
                'cutter_to_defender_at_release_m': dist(c['cutter'], c['chaser'], M['feed.release']),
                'cutter_to_defender_at_catch_m': dist(c['cutter'], c['chaser'], M['feed.catch']),
                'nearest_defender_at_catch_m': round(min(math.dist(b.at(x, M['feed.catch'])[:2], b.at(c['cutter'], M['feed.catch'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'catch_to_rim_m': round(math.dist(b.at(c['cutter'], M['feed.catch'])[:2], T.HOOP[:2]), 2)}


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
    ap.add_argument('--out', default='/tmp/gev2/offball.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays (mirrored plays of a trial version)')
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
