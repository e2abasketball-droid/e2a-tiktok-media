#!/usr/bin/env python3
"""THE SCREENER BECOMES THE THREAT: one off-ball screen, two cutters (format made for "E2A_LITHUANIA_HORNS_DOUBLE_CUT", owner brief 26 Dec 2026, Lithuania v USA reference).
One play (Horns entry to the big, back screen for the point guard, the screener dives, feed from the elbow: tools/gev2/tactics/scenarios/ltu/gev2-ltu.json), one Nathaniel take, Graphics Engine V3.
Reusable for any action where the FIRST mover drags the defence and the SECOND (usually the screener: slip, dive, pop, screen-the-screener) gets the ball: the cast is in the story (`cast`), the moments come from the play marks.

    python3 tools/gev2/pieces/screenthreat.py tools/gev2/pieces/stories/ltu-double-cut.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/screenthreat.py <story> --anim DIR --check

SHOTS   hook (cinematic: FIRST CUT on the cutter, then slow motion and the light moves to the screener: SECOND THREAT; frozen on the window before the pass) - rewind -
        setup (main camera, ten men, three role labels one after the other) - pass (entry to the big; the cutter's route written by his own feet) -
        screen (detail camera: the contact, the defender's way cut off, the separation measured live) - react (slow: the screener's defender steps to the first cutter: Defensive Reaction) -
        freeze ("But watch the screener": micro freeze, the rest of the picture calms down, the screener lit, his way to the rim appears hollow: Second Threat Reveal) -
        reveal (he dives, his route fills live) - replay (from above, one second and a half: the first cut drags his defender, the space it leaves: Tactical Replay) -
        window (the measured passing window opens and closes at the catch) - payoff (catch, gather, lay-up; the film stops at the release: the reference does not show the result) -
        recap (from above: SCREEN, CUT, FINISH on the floor where they happened) - end (clean, the logo).
RULES   gold = the attacker who matters, ice = defenders, red = only the defender who loses his place; every line follows the drawn bodies; never more than two floor graphics at once;
        titles are `headline` layers placed by tools/gev2/pieces/placement.py (never over players, ball, rim or floor graphics).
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
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = 30
ALL = RD.ALL
ORDER = ['hook', 'rewind', 'setup', 'pass', 'screen', 'react', 'freeze', 'reveal', 'replay', 'window', 'payoff', 'recap', 'end', 'last']
WHITE, GOLD, RED, ICE = '#FFFFFF', '#C9A24D', '#E5484D', '#BFD7EA'
SAFE = O.SAFE
CAST = {'ball': 'O1', 'passer': 'O5', 'screener': 'O4', 'cutter': 'O1', 'chaser': 'X1', 'helper': 'X4', 'on_passer': 'X5'}


class Reel(O.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.mx = -1.0 if S.get('mirror') else 1.0
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, c, a = self.b, self.c, S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.0, 2.0, 3.0, 4.0], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        core = [c['cutter'], c['screener'], c['passer'], c['chaser'], c['helper'], c['on_passer']]
        self.NEAR = T.fit(b.crowd(core, [1.6, 2.2, 2.8, 3.4], rim=True), a[0], a[1] + 3, a[2], SAFE, rest=0.12)
        self.WIN = T.fit(b.crowd([c['passer'], c['screener'], c['helper'], c['on_passer'], c['chaser']], [3.2, 3.5, 3.8, 4.0], rim=True), S['cams'].get('win', a[0]), a[1] + 4, a[2], SAFE, rest=0.12)
        d = S['cams']['detail']
        self.DETAIL = T.fit(b.crowd([c['cutter'], c['screener'], c['chaser']], [1.55, 1.85, 2.1], rim=False), d[0], d[1], d[2], SAFE, rest=0.2)
        r = S['cams']['replay']
        self.TOP = T.fit(b.crowd(core, [2.0, 2.6, 3.2], rim=True), r[0], r[1], r[2], (0.06, 0.06, 0.24, 0.3), rest=0.3)

    def calm(self, players, a, z, k=0.55):
        return {'clip': [round(a, 3), round(z, 3)], 'players': players, 'k': k, 'in': 0.5, 'out': 0.5}

    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

    def t(self, k):
        return self.cut[k] / FPS

    def w0(self, k):
        t0 = self.t(k)
        return lambda s, *q, **kw: self.say(s, *q, **kw) - t0

    def P(self, k):
        """play second of a shot, from the story (`clock` table): [[film second in the shot, play second or mark], ...]"""
        out = []
        for x, y in self.S['clock'][k]:
            out.append([round(self.d(k) if x == 'end' else float(x), 4), round(float(self.M[y]) if isinstance(y, str) else float(y), 4)])
        return out

    # ---- 1 the hook: FIRST CUT, then the light moves to the screener: SECOND THREAT; frozen on the window
    def hook(self):
        b, c, d = self.b, self.c, self.d('hook')
        w = self.w0('hook')
        K = self.P('hook')
        self.hook_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['hook']
        sec = w('The second') - 0.1
        need = [(0, {'ids': [c['cutter'], c['screener'], c['chaser']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3}),
                (sec, {'ids': [c['cutter'], c['screener'], c['passer'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fz = K[-2][0]                                                     # the picture stops here
        fl = [self.ring([c['cutter']], 'open', 0.15, sec, 0.3, 0.25),
              self.ring([c['screener']], 'open', sec + 0.05, d, 0.3, 0.0),
              {'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [round(fz - 0.15, 3), round(d, 3)], 'in': 0.35, 'out': 0.0}]
        self.add('hook', K, cam, 'socialV21', 'hero', 'first cut lit, then the light moves to the screener as he turns to the rim; slow, frozen on the window before the pass',
                 [{'ids': [c['cutter'], c['screener']], 't0': K[0][1], 't1': self.hook_end}], floor=fl,
                 calm=[self.calm([c['cutter'], c['chaser']], 0.0, sec, 0.45), self.calm([c['screener'], c['passer']], sec, d + 0.3, 0.55)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    def rewind(self):
        d, p1 = self.d('rewind'), self.hook_end
        K = [[round(d * u, 4), round(p1 + (0.0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind', K, T.moves(self.MAIN, [], d, push=0.003), 'tacticalV21', 'tactical', 'time runs back to the first picture', [], look='tactical', judge=False,
                 again='the way back to the start', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    # ---- 3 the Horns picture: who is who
    def setup(self):
        d = self.d('setup')
        K = self.P('setup')
        self.add('setup', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'ten men in the Horns picture: two bigs at the elbows, shooters wide, the point guard with the ball',
                 [{'ids': ALL, 't0': 0.0, 't1': K[-1][1]}], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the rewind: the play from its first second')

    # ---- 4 entry pass, the cut starts: his route written by his feet
    def pass_(self):
        b, c, d, M = self.b, self.c, self.d('pass'), self.M
        K = self.P('pass')
        cc = lambda t: clip_at(K, t)
        fl = [self.line(c['ball'], c['passer'], cc(M['entry.release']) - 0.05, cc(M['entry.catch']) + 0.45, WHITE, 0.04),
              {'painter': 'bodyRoute', 'args': {'id': c['cutter'], 'from': M['cut1.start'], 'to': M['cut1.end'], 'tail': 6.0}, 'clip': [round(max(0.0, cc(M['cut1.start']) - 0.05), 3), round(d, 3)], 'in': 0.2, 'out': 0.0}]
        self.add('pass', K, T.moves(self.MAIN, [(cc(M['cut1.start']), d + 0.3, self.NEAR)], d, push=0.004), 'tacticalV21', 'tactical', 'the entry pass to the big at the elbow; the point guard starts his cut, the line follows his feet',
                 [{'ids': [c['ball'], c['passer'], c['screener'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['screener'], c['passer'], c['chaser']], cc(M['entry.catch']), d + 0.3, 0.4)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the hook: the play from the entry pass, under the main camera')

    # ---- 5 the screen, close: contact, the way he wanted, the metres won
    def screen(self):
        b, c, d, M = self.b, self.c, self.d('screen'), self.M
        K = self.P('screen')
        cc = lambda t: clip_at(K, t)
        hit = M['contact.scr']
        late = cc(hit) + 0.65
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['chaser'], 't': hit, 'held': 1.0}, 'clip': [round(cc(hit) - 0.02, 3), round(late, 3)], 'in': 0.05, 'out': 0.2},
              self.line(self.pos(c['chaser'], hit - 0.15), self.pos(c['cutter'], hit + 0.35), cc(hit) + 0.1, late + 0.1, RED, 0.035, [0.22, 0.16], 0.3, why='the way X1 wanted to follow his man: the screen cuts it off'),
              {'painter': 'closeoutDistance', 'args': {'d': c['chaser'], 'o': c['cutter']}, 'clip': [round(late, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('screen', K, T.moves(self.DETAIL, [], d, push=0.004), 'tacticalV21', 'detail', 'close at the screen: the screener set with both feet, the point guard brushes his shoulder, his defender runs into it and loses his way',
                 [{'ids': [c['cutter'], c['screener'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['cutter'], c['screener'], c['chaser']], 0.0, d + 0.3)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='closer: the screen the main camera showed from far')

    # ---- 6 the defence reacts: the screener's man steps to the first cutter (computed by the defence engine, not drawn by hand)
    def react(self):
        b, c, d, M = self.b, self.c, self.d('react'), self.M
        K = self.P('react')
        cc = lambda t: clip_at(K, t)
        sh = M.get('show.' + c['helper'], K[0][1])
        fl = [self.ring([c['chaser']], 'beaten', 0.0, d, 0.2, 0.2),
              {'painter': 'helpStep', 'args': {'d': c['helper'], 'man': c['screener'], 't0': sh, 't1': M.get('recover.' + c['helper'], sh + 0.9)}, 'clip': [round(max(0.05, cc(sh) - 0.1), 3), round(d, 3)], 'in': 0.25, 'out': 0.0}]
        self.add('react', K, T.moves(self.NEAR, [], d, push=0.003), 'tacticalV21', 'tactical', 'slow: the cutter is in the lane, his defender is behind the screen, the screener\'s defender steps to stop the cut',
                 [{'ids': [c['cutter'], c['chaser'], c['helper'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['chaser'], c['helper'], c['screener']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='slow motion: the defensive reaction the hook only showed in passing')

    # ---- 7 "But watch the screener": micro freeze, everything else calms down, his way appears hollow
    def freeze(self):
        b, c, d, M = self.b, self.c, self.d('freeze'), self.M
        K = self.P('freeze')
        f = K[0][1]
        fl = [self.ring([c['screener']], 'open', 0.05, d, 0.35, 0.0),
              {'painter': 'ghostRoute', 'args': {'id': c['screener'], 'from': f, 'to': M['feed.catch'], 'color': GOLD, 'k': 1.0}, 'clip': [round(d * 0.45, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('freeze', K, T.moves(self.NEAR, [(0.1, d + 0.2, self.REVEAL())], d, push=0.002), 'tacticalV21', 'tactical', 'frozen: the light leaves the first cutter and finds the screener, his way to the rim appears',
                 [{'ids': [c['screener'], c['helper'], c['passer']], 't0': f, 't1': f + 0.004}], floor=fl, calm=[self.calm([c['screener']], 0.0, d + 0.3, 0.72)],
                 look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay'], again='the moment the screener turns, frozen')

    def REVEAL(self):
        c, a = self.c, self.S['cams']['main']
        P = self.b.crowd([c['screener'], c['helper'], c['passer'], c['cutter']], [2.6, 3.0, 3.4], rim=True)
        return T.fit(P, a[0], a[1] + 4, a[2] - 1, SAFE, rest=0.15)

    # ---- 8 he dives: the route fills under his feet
    def reveal(self):
        b, c, d, M = self.b, self.c, self.d('reveal'), self.M
        K = self.P('reveal')
        # no ring here: the route from his feet already names the screener, and the title SECOND THREAT is on (two graphics at most)
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['dive.start'], 'to': M['feed.catch'], 'tail': 5.0}, 'clip': [0.0, round(d, 3)], 'in': 0.0, 'out': 0.2}]
        self.add('reveal', K, T.moves(self.REVEAL(), [], d, push=0.003), 'tacticalV21', 'tactical', 'the screener dives to the rim, behind the defender who stepped to the first cut',
                 [{'ids': [c['screener'], c['helper']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener'], c['helper'], c['cutter']], 0.0, d + 0.3, 0.55)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the freeze, the same second goes on')

    # ---- 9 tactical replay from above: the first cut drags the helper, the floor it leaves
    def replay(self):
        b, c, d, M = self.b, self.c, self.d('replay'), self.M
        K = self.P('replay')
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['cutter'], 'from': M['cut1.start'], 'to': M['cut1.end'], 'tail': 6.0}, 'clip': [0.0, round(d * 0.55, 3)], 'in': 0.2, 'out': 0.25, 'beat': 'replay'},
              {'painter': 'bodyRoute', 'args': {'id': c['helper'], 'from': M['cut1.start'], 'to': M['feed.catch'], 'tail': 4.0}, 'clip': [0.0, round(d, 3)], 'in': 0.2, 'out': 0.2, 'beat': 'replay'},
              {'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['dive.start'], 'to': M['feed.catch'], 'tail': 5.0}, 'clip': [round(d * 0.5, 3), round(d, 3)], 'in': 0.25, 'out': 0.2, 'beat': 'replay'}]
        self.add('replay', K, T.moves(self.TOP, [], d, push=0.002), 'tacticalV21', 'aerial', 'from above, again: the first cut pulls the screener\'s defender down, the screener takes the floor he leaves',
                 [{'ids': [c['cutter'], c['helper'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'],
                 again='tactical replay: screen, first cut, second cut, from above')

    # ---- 10 the window
    def window(self):
        b, c, d, M = self.b, self.c, self.d('window'), self.M
        w = self.w0('window')
        rel, cat = M['feed.release'], M['feed.catch']
        go = w('window.') + 0.05
        K = self.P('window')
        K = [[0, K[0][1]], [round(go, 4), rel], [round(d, 4), round(rel + (d - go) * 0.6, 4)]]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [round(w('passing') - 0.3, 3), round(min(d, cc(cat) + 0.1), 3)], 'in': 0.4, 'out': 0.15}]   # the window ends on the screener: no ring needed (two graphics at most with the ball's trail)
        self.add('window', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'the measured passing window from the elbow to the diving screener opens; the ball goes on "window"',
                 [{'ids': [c['passer'], c['screener'], c['helper'], c['on_passer']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['passer'], c['screener'], c['helper'], c['on_passer']], 0.0, d + 0.3, 0.55)],
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(cc(rel), 3), round(d, 3)]}], look='tactical', allow=['line', 'angle', 'flight', 'replay'])

    # ---- 11 catch, gather, lay-up; the picture stops at the release
    def payoff(self):
        b, c, d, a = self.b, self.c, self.d('payoff'), self.S['cams']['finish']
        K = self.P('payoff')
        cc = lambda t: clip_at(K, t)
        rel = b.shot['t0']
        need = [(0, {'ids': [c['screener'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}),
                (cc(rel), {'ids': [c['screener'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.24, 0.26), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.25, calm=0.4)
        self.add('payoff', K, cam, 'socialV21', 'hero', 'the screener catches in the lane, two feet, goes up through the contact; the picture stops as the ball leaves his hand',
                 [{'ids': [c['screener']], 't0': K[0][1], 't1': K[-1][1]}], allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the catch of the window, now from the floor')

    # ---- 12 recap from above
    def recap(self):
        b, c, d, M = self.b, self.c, self.d('recap'), self.M
        K = self.P('recap')
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['recap']
        six = [c['cutter'], c['screener'], c['passer'], c['chaser'], c['helper'], c['on_passer']]
        at = {k: v for k, v in self.S['recap_at'].items()}
        P = list(b.crowd(six, [1.8, 2.6, 3.4, 4.2], rim=True))
        for word, mk in self.S['recap_words']:
            x, y = at[word]
            P += [[x - 0.2 * len(word), y, 0.0], [x + 0.2 * len(word), y, 0.0]]
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.35), [], d, push=0.003)
        fl = []
        for word, mk in self.S['recap_words']:
            fl.append({'painter': 'floorWord', 'args': {'at': at[word], 'text': word, 'size': 0.5}, 'clip': [round(cc(M[mk]), 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'recap'})
        fl.append({'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['dive.start'], 'to': M['finish.release'], 'tail': 6.0}, 'clip': [round(cc(M['dive.start']), 3), round(d, 3)], 'in': 0.2, 'out': 0.0, 'beat': 'recap'})
        self.add('recap', K, cam, 'tacticalV21', 'aerial', 'from above once more: the screen, the first cut, the finish, each written where it happened', [{'ids': six, 't0': K[0][1], 't1': K[-1][1]}],
                 floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'], again='the whole action from above')

    def end(self):
        b, c, d, a = self.b, self.c, self.d('end'), self.S['cams']['end']
        K = self.P('end')
        need = [(0, {'ids': [c['screener'], c['helper'], c['cutter']], 'rim': True, 'safe': (0.1, 0.1, 0.3, 0.3), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.3, calm=0.45)
        self.add('end', K, cam, 'socialV21', 'hero', 'the dive again, slow and without graphics, under the logo', [{'ids': [c['screener']], 't0': K[0][1], 't1': K[-1][1]}],
                 allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the second cut as the last picture')

    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        A = lambda size, mn, dur=0.6, **k: {'size': size, 'min': mn, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': dur, **k}
        L = []
        for key, (w0, w1) in S['title_at'].items():
            x0 = s(w0[0], a=w0[1]) if isinstance(w0, list) else (t(w0) if w0 in self.cut else s(w0))
            x1 = s(w1[0], a=w1[1]) if isinstance(w1, list) else (t(w1) if w1 in self.cut else s(w1, a=x0))
            big = key in ('first', 'second')
            L.append(H(Ti[key], x0 - 0.08, x1 - 0.05, A(104 if big else 66, 70 if big else 46, 0.5)))
        for who, text, w0, w1, *off in S['labels']:            # optional 5th item {"dx", "dy"} or {"auto": true}: where the label sits (default up-right)
            x0 = s(w0[0], a=w0[1]) if isinstance(w0, list) else s(w0)
            x1 = s(w1[0], a=w1[1]) if isinstance(w1, list) else s(w1, a=x0)
            L.append({'type': 'callout', 't0': round(x0 - 0.1, 3), 't1': round(x1 - 0.1, 3), 'args': {'on': who, 'text': text, **({k: v for k, v in off[0].items() if k != 'auto'} if off and off[0].get('auto') else {'dx': 0.06, 'dy': -0.07, **(off[0] if off else {})})}})   # {"auto": true}: the engine finds the quietest spot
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
        cues[-1]['t1'] = round(min(cues[-1]['t1'], t('last') - 0.05), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(t('last'), 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        self.hook(), self.rewind(), self.setup(), self.pass_(), self.screen(), self.react(), self.freeze(), self.reveal(), self.replay(), self.window(), self.payoff(), self.recap(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M = [], self.b, self.M
        pk = self.shots[self.at['payoff']]['time']
        if max(y for _, y in pk) >= b.make - 0.05:
            out.append('payoff: the ball reaches the ring inside the shot (the reference does not show the result: stop at the release)')
        if max(y for _, y in pk) < b.shot['t0']:
            out.append('payoff: the shot stops before the release')
        wk = self.shots[self.at['window']]['time']
        if abs(self.t('window') + clip_at(wk, M['feed.release']) - self.say('window.')) > 0.25:
            out.append('window: the ball does not leave the hands on "window"')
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
        return {'cutter_to_his_defender_at_contact_m': dist(c['cutter'], c['chaser'], M['contact.scr']),
                'cutter_to_his_defender_0.45s_after_contact_m': dist(c['cutter'], c['chaser'], M['contact.scr'] + 0.45),
                'helper_to_screener_at_release_m': dist(c['helper'], c['screener'], M['feed.release']),
                'helper_to_screener_at_catch_m': dist(c['helper'], c['screener'], M['feed.catch']),
                'nearest_defender_to_screener_at_catch_m': round(min(math.dist(b.at(x, M['feed.catch'])[:2], b.at(c['screener'], M['feed.catch'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'catch_to_rim_m': round(math.dist(b.at(c['screener'], M['feed.catch'])[:2], T.HOOP[:2]), 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/screenthreat.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays')
    a = ap.parse_args()
    RD.FIRST = a.plays
    S, words = O.load(a.story)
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
