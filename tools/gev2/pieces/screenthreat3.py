#!/usr/bin/env python3
"""THE SCREENER BECOMES THE THREAT, V003 edit (owner brief "LITHUANIA HORNS DOUBLE CUT V003", 26 Dec 2026): the rebuilt play (screener on the rim side of the
point guard's defender, that defender always BEHIND the screener, the help defender forced to choose) and BOTH READS, each played out completely from the
same decision instant and the same camera.

    python3 tools/gev2/pieces/screenthreat3.py tools/gev2/pieces/stories/ltu-double-cut-v003.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]

The story names two plays (`plays.a`: the help stays with the first cutter, pass to the screener; `plays.b`: the help jumps to the screener, pass to the first
cutter). They are one and the same play until `decision` (tools/gev2/tactics/tworead_check.py proves it).

SHOTS   hook (teaser: the screener dives with his defender behind him; FIRST CUT / SECOND CUT) - rewind (marked) - setup (main camera, #4 #8 #15 labelled) -
        pass (entry, the first cut starts) - screen (close: legal screen mark, the defender's way cut) - help (the help steps into the first cutter's way) -
        watch ("Now, watch the screener": light on the screener) - dive (gold way of the second cut, TRAILING DEFENDER) - twovone (near freeze: 2 VS 1) -
        opta (read A to the made basket) - rewind2 (marked, back to the decision) - optb (read B to the made basket) - recap (SCREEN, the two cuts, the choice) - end (logo).
Effects of the brief: 1 screenImpact + light on #8; 2 TRAILING DEFENDER callout + chase rule; 3 bodyRoute (gold, written by his feet); 4 spaceReveal (subtle, from the
help defender's real spot); 5 superiority 2 v 1; 6 the helper's way + passWindow only while the window exists; 7 one camera for both reads.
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
from gev2.pieces import screenthreat as ST  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = ST.FPS
ALL = ST.ALL
ORDER = ['hook', 'rewind', 'setup', 'pass', 'screen', 'help', 'watch', 'dive', 'twovone', 'opta', 'rewind2', 'optb', 'recap', 'end', 'last']
WHITE, GOLD = ST.WHITE, ST.GOLD
SAFE = ST.SAFE
AGAIN = 'after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back'


class Reel(ST.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.A = RD.Branch(S['plays']['a'], anim)
        self.B = RD.Branch(S['plays']['b'], anim)
        self.b = self.A
        self.c = {**ST.CAST, **S.get('cast', {})}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M, self.MB = self.A.M, self.B.M
        self.dec = S['decision']
        self.mx = 1.0
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        c, a = self.c, S['cams']['main']
        core = [c['cutter'], c['screener'], c['passer'], c['chaser'], c['helper'], c['on_passer']]
        self.MAIN = T.fit(self.A.crowd(core, [0.0, 0.4, 1.0, 1.5], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)          # V003: the protagonists and the rim, players bigger than V002
        self.NEAR = T.fit(self.A.crowd(core, [1.4, 2.0, 2.6, 3.2], rim=True), a[0], a[1] + 3, a[2], SAFE, rest=0.12)
        d = S['cams']['detail']
        self.DETAIL = T.fit(self.A.crowd([c['cutter'], c['screener'], c['chaser']], [1.9, 2.1, 2.3], rim=False), d[0], d[1], d[2], SAFE, rest=0.2)
        self.HELP = T.fit(self.A.crowd([c['cutter'], c['helper'], c['screener'], c['chaser'], c['passer']], [2.3, 2.5, 2.7], rim=True), a[0], a[1] + 4, a[2], SAFE, rest=0.14)
        self.DIVE = T.fit(self.A.crowd(core, [2.9, 3.2, 3.6], rim=True), a[0], a[1] + 4, a[2], SAFE, rest=0.13)
        # effect 7: ONE camera for the decision and both reads (it holds both finishes)
        q = S['cams']['decision']
        P = list(self.A.crowd(core, [self.dec, self.M['feed.catch'], self.A.shot['t0']], rim=True)) + list(self.B.crowd(core, [self.MB['feed.catch'], self.B.shot['t0']], rim=True))
        self.DEC = T.fit(P, q[0], q[1], q[2], SAFE, rest=0.12)

    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

    def P(self, k, M=None):
        M = M or self.M
        return [[round(self.d(k) if x == 'end' else float(x), 4), round(float(M[y]) if isinstance(y, str) else float(y), 4)] for x, y in self.S['clock'][k]]

    def route(self, who, t0, t1, a, z, tail=6.0, i=0.2, o=0.0, k=None):
        args = {'id': who, 'from': round(t0, 3), 'to': round(t1, 3), 'tail': tail}
        if k is not None:
            args['k'] = k
        return {'painter': 'bodyRoute', 'args': args, 'clip': [round(max(0.0, a), 3), round(z, 3)], 'in': i, 'out': o}

    def space_at(self):
        """effect 4: where the help defender stood before he left, pulled toward the screener's way in (engine metres: x = -coach x)"""
        c = self.c
        h = np.array(self.A.at(c['helper'], self.M['chase.' + c['helper']])[:2])
        s = np.array(self.A.at(c['screener'], self.M['feed.catch'])[:2])
        q = h + (s - h) * self.S.get('space_k', 0.6)
        return [round(-float(q[0]), 2), round(float(q[1]), 2)]

    def space(self, a, z, i=0.3, o=0.3):
        sp = self.S.get('space', {})
        return {'painter': 'spaceReveal', 'args': {'helper': self.c['helper'], 'at': self.space_at(), 'r0': sp.get('r0', 0.5), 'rmax': sp.get('rmax', 1.5),
                                                   'others': [x for x in ALL if x[0] == 'X' and x != self.c['helper']]}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}

    # ---- 1 hook: the advantage in one look, #7 chasing #8; FIRST CUT, then SECOND CUT
    def hook(self):
        b, c, d = self.A, self.c, self.d('hook')
        w = self.w0('hook')
        K = self.P('hook')
        self.hook_end = K[-1][1]
        a = self.S['cams']['hook']
        sec = w('The second') - 0.1
        sf = (0.07, 0.07, 0.25, 0.27)
        need = [(0, {'ids': [c['cutter'], c['screener'], c['chaser'], c['helper']], 'ball': True, 'rim': True, 'safe': sf, 'rest': 0.3}),
                (sec, {'ids': [c['screener'], c['chaser'], c['passer'], c['helper']], 'ball': True, 'rim': True, 'safe': sf, 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fl = [self.ring([c['cutter']], 'open', 0.15, sec, 0.3, 0.25), self.ring([c['screener']], 'open', sec + 0.05, d, 0.3, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the first cutter on the block lit, then the light moves to the screener diving with his defender behind him; slow, stops before the pass',
                 [{'ids': [c['screener'], c['chaser']], 't0': K[0][1], 't1': self.hook_end}], floor=fl,
                 calm=[self.calm([c['cutter'], c['helper']], 0.0, sec, 0.45), self.calm([c['screener'], c['chaser']], sec, d + 0.3, 0.55)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    def setup(self):
        d = self.d('setup')
        K = self.P('setup')
        self.add('setup', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'the Horns picture from above: #15 at the elbow, #8 at the other elbow, #4 with the ball',
                 [{'ids': ALL, 't0': 0.0, 't1': K[-1][1]}], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the rewind: the play from its first second')

    def pass_(self):
        c, d, M = self.c, self.d('pass'), self.M
        K = self.P('pass')
        cc = lambda t: clip_at(K, t)
        fl = [self.line(c['ball'], c['passer'], cc(M['entry.release']) - 0.05, cc(M['entry.catch']) + 0.45, WHITE, 0.04),
              self.route(c['cutter'], M['cut1.start'], M['cut1.end'], cc(M['cut1.start']) - 0.05, d, k=0.7)]
        self.add('pass', K, T.moves(self.MAIN, [(cc(M['cut1.start']) - 0.3, d + 0.3, self.NEAR)], d, push=0.004), 'tacticalV21', 'tactical',
                 'the entry to #15 at the elbow; #8 walks up and sets on the rim side of #7; #4 starts his cut',
                 [{'ids': [c['ball'], c['passer'], c['screener'], c['chaser'], c['cutter']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['screener'], c['passer'], c['chaser']], cc(M['entry.catch']), d + 0.3, 0.4)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- effect 1: the screen, close: the mark at the contact, the light on #8, #7's way cut
    def screen(self):
        c, d, M = self.c, self.d('screen'), self.M
        K = self.P('screen')
        cc = lambda t: clip_at(K, t)
        hit = M['contact.scr']
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['chaser'], 't': hit, 'held': 1.0}, 'clip': [round(max(0.0, cc(hit) - 0.05), 3), round(d, 3)], 'in': 0.05, 'out': 0.2},
              self.route(c['cutter'], M['cut1.start'], M['cut1.end'], 0.0, d, i=0.0, k=0.7)]
        self.add('screen', K, T.moves(self.DETAIL, [], d, push=0.004), 'tacticalV21', 'detail', 'close at the screen: #8 set and still on the rim side of #7, feet down, #4 brushes his shoulder, #7 runs into him and has to go round',
                 [{'ids': [c['cutter'], c['screener'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['cutter'], c['screener'], c['chaser']], 0.0, d + 0.3)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='closer: the same second as the main camera, the time goes on')

    # ---- the help: #9 steps into #4's way to the rim
    def help(self):
        c, d, M = self.c, self.d('help'), self.M
        K = self.P('help')
        h = M['chase.' + c['helper']]
        fl = [{'painter': 'helpPath', 'args': {'id': c['helper'], 'from': round(h - 0.05, 3), 'to': round(self.dec, 3)}, 'clip': [0.0, round(d, 3)], 'in': 0.25, 'out': 0.0},
              self.ring([c['cutter']], 'attacker', 0.0, d, 0.2, 0.2)]
        self.add('help', K, T.moves(self.HELP, [], d, push=0.003), 'tacticalV21', 'tactical', 'slow: #4 attacks the rim, #9 leaves #8 and steps into his way; #7 is still behind the screen',
                 [{'ids': [c['cutter'], c['chaser'], c['helper'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['helper'], c['screener'], c['chaser']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- "Now, watch the screener": light on #8 (he turns)
    def watch(self):
        c, d = self.c, self.d('watch')
        K = self.P('watch')
        fl = [self.ring([c['screener']], 'handler', 0.05, d, 0.3, 0.0)]
        self.add('watch', K, T.moves(self.HELP, [(0.2, d + 0.3, self.DIVE)], d, push=0.002), 'tacticalV21', 'tactical', 'near still: the light leaves #4 and goes to #8, who starts to turn; #7 behind him',
                 [{'ids': [c['screener'], c['chaser'], c['helper']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener'], c['chaser']], 0.0, d + 0.3, 0.7)],
                 look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- effects 3 + 2: the gold way of the second cut, #7 chasing from behind
    def dive(self):
        c, d, M = self.c, self.d('dive'), self.M
        w = self.w0('dive')
        K = self.P('dive')
        ch = max(0.3, w('with') - 0.1)
        fl = [self.ring([c['screener']], 'handler', 0.0, 0.6, 0.0, 0.3),
              self.route(c['screener'], M['dive.start'], self.dec + 0.6, 0.25, d, tail=5.0, i=0.15),
              {'painter': 'chase', 'args': {'d': c['chaser'], 'o': c['screener'], 'number': False, 'open': False}, 'clip': [round(ch, 3), round(d, 3)], 'in': 0.25, 'out': 0.1}]
        self.add('dive', K, T.moves(self.DIVE, [], d, push=0.003), 'tacticalV21', 'tactical', 'slow: #8 turns and runs straight at the rim, his gold way under his feet; #7 chases from behind and never gets level',
                 [{'ids': [c['screener'], c['chaser'], c['helper'], c['passer']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['screener'], c['chaser'], c['helper'], c['passer'], c['cutter']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- effect 5: 2 v 1 (near freeze, the decision camera)
    def twovone(self):
        c, d = self.c, self.d('twovone')
        K = self.P('twovone')
        fl = [{'painter': 'superiority', 'args': {'att': [c['cutter'], c['screener']], 'def': [c['helper']]}, 'clip': [0.2, round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('twovone', K, T.moves(self.DIVE, [(0.0, 1.2, self.DEC)], d, push=0.002), 'tacticalV21', 'tactical', 'near still at the decision: #4 on the block, #8 coming down the lane, #9 between them alone, #7 behind, #15 with the ball',
                 [{'ids': [c['cutter'], c['screener'], c['helper'], c['chaser'], c['passer']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['screener'], c['helper'], c['chaser'], c['passer']], 0.0, d + 0.3, 0.75)], look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- effect 6, read A: the help stays, the window to #8 opens, the basket
    def opta(self):
        c, d, M = self.c, self.d('opta'), self.M
        K = self.P('opta')
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [0.0, round(cc(M['feed.catch']) + 0.1, 3)], 'in': 0.25, 'out': 0.15},
              self.ring([c['screener']], 'open', round(cc(M['feed.catch']), 3), d, 0.15, 0.2)]
        self.add('opta', K, T.moves(self.DEC, [], d, push=0.003), 'tacticalV21', 'tactical', 'read A: #9 stays with #4, the window to #8 is open, the lob, the catch with #7 behind, the layup goes in',
                 [{'ids': [c['screener'], c['helper'], c['passer'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(cc(M['feed.release']), 3), round(cc(M['feed.catch']), 3)]}],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='read A starts from the frozen decision, same camera')

    def rewind2(self):
        d = self.d('rewind2')
        p0, p1 = self.P('opta')[-1][1], self.dec
        K = [[round(d * u, 4), round(p0 + (p1 - p0) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind2', K, T.moves(self.DEC, [], d, push=0.002), 'tacticalV21', 'tactical', 'marked transition: time runs back to the same decision', [], look='tactical', judge=False,
                 again='the way back to the decision', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    # ---- effect 6, read B: the help jumps to #8, the window to #4, the basket (same start, same camera)
    def optb(self):
        c, d, M = self.c, self.d('optb'), self.MB
        self.b = self.B
        K = self.P('optb', M)
        cc = lambda t: clip_at(K, t)
        jump = self.S.get('jump', 3.62)
        fl = [{'painter': 'helpPath', 'args': {'id': c['helper'], 'from': round(jump, 3), 'to': round(M['feed.catch'], 3)}, 'clip': [0.0, round(cc(M['feed.release']), 3)], 'in': 0.2, 'out': 0.2},
              {'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['cutter'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [round(cc(M['feed.release']) - 0.25, 3), round(cc(M['feed.catch']) + 0.1, 3)], 'in': 0.25, 'out': 0.15},
              self.ring([c['cutter']], 'open', round(cc(M['feed.catch']), 3), d, 0.15, 0.2)]
        self.add('optb', K, T.moves(self.DEC, [], d, push=0.003), 'tacticalV21', 'tactical', 'read B: #9 jumps to #8, #15 sees it, the window to #4 opens, the catch on the block, the layup goes in; #7 still behind #8',
                 [{'ids': [c['cutter'], c['helper'], c['passer'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(cc(M['feed.release']), 3), round(cc(M['feed.catch']), 3)]}],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='read B starts from the same frozen decision, same camera')
        self.b = self.A

    # ---- recap from above: SCREEN, the two cuts, the choice
    def recap(self):
        b, c, d, M = self.A, self.c, self.d('recap'), self.M
        w = self.w0('recap')
        K = self.P('recap')
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['recap']
        six = [c['cutter'], c['screener'], c['passer'], c['chaser'], c['helper'], c['on_passer']]
        sp = self.A.at(c['screener'], M['contact.scr'])[:2]
        word_at = [round(-float(sp[0]) + 1.6, 2), round(float(sp[1]) + 0.5, 2)]
        P = list(b.crowd(six, [2.2, 3.0, 3.6], rim=True)) + [[-word_at[0] - 0.9, word_at[1], 0.0], [-word_at[0] + 0.9, word_at[1], 0.0]]
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.35), [], d, push=0.003)
        t2, t3 = w('Two') - 0.05, w('One', a=self.t('recap') + w('Two')) - 0.05
        fl = [{'painter': 'floorWord', 'args': {'at': word_at, 'text': 'SCREEN', 'size': 0.5}, 'clip': [0.0, round(t2, 3)], 'in': 0.25, 'out': 0.2, 'beat': 'recap'},
              self.route(c['cutter'], M['cut1.start'], M['cut1.end'], t2, t3, i=0.25, o=0.2, k=0.7),
              self.route(c['screener'], M['dive.start'], self.dec + 0.6, t2 + 0.15, t3, i=0.25, o=0.2),
              {'painter': 'superiority', 'args': {'att': [c['cutter'], c['screener']], 'def': [c['helper']]}, 'clip': [round(t3, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('recap', K, cam, 'tacticalV21', 'aerial', 'from above once more: the screen, the two cuts, the one defender between them', [{'ids': six, 't0': K[0][1], 't1': K[-1][1]}],
                 floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'], again='recap after the two reads')

    def layers(self):
        L = super().layers()
        for x in L:                                                     # the two read titles and 2 VS 1 sit lower than the hook titles
            if x['type'] == 'headline' and x['args']['lines'][0] in ('HELP STAYS', 'HELP SWITCHES', '*2* VS *1*'):
                x['args']['auto']['size'] = 74 if x['args']['lines'][0] == '*2* VS *1*' else 60
        return L

    def edit(self):
        self.hook(), self.rewind(), self.setup(), self.pass_(), self.screen(), self.help(), self.watch(), self.dive(), self.twovone(), self.opta(), self.rewind2(), self.optb(), self.recap(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, M = [], self.M
        for k, br in (('opta', self.A), ('optb', self.B)):
            if max(y for _, y in self.shots[self.at[k]]['time']) < br.make + 0.05:
                out.append(f'{k}: the basket is not on screen')
            if abs(self.shots[self.at[k]]['time'][0][1] - self.dec) > 0.01:
                out.append(f'{k}: does not start at the decision {self.dec}')
        ca, cb = self.shots[self.at['opta']]['camera'][0]['rig'], self.shots[self.at['optb']]['camera'][0]['rig']
        if any(abs(ca[k] - cb[k]) > 0.02 for k in ('dist', 'pitch', 'yaw', 'fov')) or ca['target'] != cb['target']:
            out.append('the two reads do not share one camera')
        last = -1.0
        for k in ORDER[2:10]:
            s = self.shots[self.at[k]]['time']
            if s[0][1] < last - 0.02:
                out.append(f'{k}: the play time goes back ({s[0][1]:.2f} < {last:.2f}) inside the explanation')
            last = s[-1][1]
        if self.dec > min(M['feed.release'], self.S.get('jump', 3.62) + 0.12):
            out.append('the decision is after the first difference between the reads')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 34]
        for s in self.shots:
            if max(y for _, y in s['time']) > self.A.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        A, B, c, M = self.A, self.B, self.c, self.M
        dist = lambda br, i, j, t: round(math.dist(br.at(i, t)[:2], br.at(j, t)[:2]), 2)
        return {'decision_t': self.dec,
                'cutters_apart_at_decision_m': dist(A, c['cutter'], c['screener'], self.dec),
                'helper_to_first_cutter_at_decision_m': dist(A, c['helper'], c['cutter'], self.dec),
                'helper_to_screener_at_decision_m': dist(A, c['helper'], c['screener'], self.dec),
                'A_chaser_behind_screener_at_catch_m': dist(A, c['chaser'], c['screener'], M['feed.catch']),
                'B_helper_to_first_cutter_at_catch_m': dist(B, c['helper'], c['cutter'], self.MB['feed.catch'])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/screenthreat3.json')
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
