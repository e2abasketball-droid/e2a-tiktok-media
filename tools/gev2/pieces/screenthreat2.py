#!/usr/bin/env python3
"""THE SCREENER BECOMES THE THREAT, V002 edit (owner brief "LITHUANIA HORNS DOUBLE CUT V002", 26 Dec 2026): same play family as screenthreat.py, but
ONE CONTINUOUS TIMELINE for the explanation (the only jumps back are the hook's rewind and the recap, both marked by a rewind transition),
the defensive help shown as a reaction (soft red dashed way), a gold SPACE REVEAL tied to the help defender, the measured passing window only while it exists,
and the RESULT of the finish on screen before the recap.

    python3 tools/gev2/pieces/screenthreat2.py tools/gev2/pieces/stories/ltu-double-cut-v002.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]

SHOTS   hook (cinematic teaser: FIRST CUT, then the light moves to the screener: SECOND CUT) - rewind (marked) -
        setup (main camera, ten men, three role labels) - pass (entry to the big, the first cut starts, his line written by his feet) -
        screen (detail: the legal screen mark at the contact) - help (the help defender recognises the cut and steps into its way: soft red dashed way) -
        freeze ("But watch the screener": micro slow motion, the spot the helper left lights up gold, a footprint where he stood) -
        dive (the screener cuts into the gold space; the zone grows and shrinks with the helper) - window (the measured corridor, the ball leaves on "window") -
        payoff (catch on the move, finish, the ball goes in) - rewind2 (marked) - recap (from above: SCREEN, HELP, CUT) - end (logo).
Effects 01-07 of the brief: screenImpact (01), bodyRoute cutter (02), helpPath (03), spaceReveal (04), bodyRoute screener (05), passWindow (06), ghostSpot (07).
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
ORDER = ['hook', 'rewind', 'setup', 'pass', 'screen', 'help', 'freeze', 'dive', 'window', 'payoff', 'rewind2', 'recap', 'end', 'last']
WHITE, GOLD, ICE = ST.WHITE, ST.GOLD, ST.ICE
SAFE = ST.SAFE


class Reel(ST.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**ST.CAST, **S.get('cast', {})}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.mx = 1.0
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, c, a = self.b, self.c, S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.0, 2.0, 3.0, 4.0], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        core = [c['cutter'], c['screener'], c['passer'], c['chaser'], c['helper'], c['on_passer']]
        self.NEAR = T.fit(b.crowd(core, [1.6, 2.2, 2.8, 3.4], rim=True), a[0], a[1] + 3, a[2], SAFE, rest=0.12)
        self.HELP = T.fit(b.crowd([c['cutter'], c['helper'], c['screener'], c['chaser'], c['passer']], [2.1, 2.4, 2.7], rim=True), a[0], a[1] + 4, a[2], SAFE, rest=0.14)
        self.WIN = T.fit(b.crowd([c['passer'], c['screener'], c['helper'], c['on_passer'], c['chaser']], [3.7, 3.95, 4.3, 4.55], rim=True), S['cams'].get('win', a[0]), a[1] + 4, a[2], SAFE, rest=0.12)
        d = S['cams']['detail']
        self.DETAIL = T.fit(b.crowd([c['cutter'], c['screener'], c['chaser']], [1.7, 1.96, 2.2], rim=False), d[0], d[1], d[2], SAFE, rest=0.2)

    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

    def REVEAL(self):
        c, a = self.c, self.S['cams']['main']
        P = self.b.crowd([c['screener'], c['helper'], c['passer'], c['cutter']], [2.8, 3.3, 3.8], rim=True)
        return T.fit(P, a[0], a[1] + 4, a[2] - 1, SAFE, rest=0.15)

    def space_at(self):
        """the spot the help defender guarded before he helped, a little toward the screener's way in: where the space opens (engine metres)"""
        c, M = self.c, self.M
        h = np.array(self.b.at(c['helper'], M['show.' + c['helper']])[:2])
        s = np.array(self.b.at(c['screener'], M['feed.catch'])[:2])
        q = h + (s - h) * self.S.get('space_k', 0.55)
        return [round(-float(q[0]), 2), round(float(q[1]), 2)]                     # Branch.at = coach metres; floor painters = engine metres (x = -x)

    def space(self, a, z, i=0.3, o=0.3):
        sp = self.S.get('space', {})
        return {'painter': 'spaceReveal', 'args': {'helper': self.c['helper'], 'at': self.space_at(), 'r0': sp.get('r0', 0.7), 'rmax': sp.get('rmax', 1.6), 'others': [x for x in ALL if x[0] == 'X' and x != self.c['helper']]}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}

    # ---- 1 the hook (as in V001: FIRST CUT, then the light moves to the screener; frozen before the pass)
    def hook(self):
        b, c, d = self.b, self.c, self.d('hook')
        w = self.w0('hook')
        K = self.P('hook')
        self.hook_end = K[-1][1]
        a = self.S['cams']['hook']
        sec = w('The second') - 0.1
        need = [(0, {'ids': [c['cutter'], c['screener'], c['chaser']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3}),
                (sec, {'ids': [c['cutter'], c['screener'], c['passer'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fl = [self.ring([c['cutter']], 'open', 0.15, sec, 0.3, 0.25), self.ring([c['screener']], 'open', sec + 0.05, d, 0.3, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'first cut lit, then the light moves to the screener as he turns to the rim; slow, frozen before the pass',
                 [{'ids': [c['cutter'], c['screener']], 't0': K[0][1], 't1': self.hook_end}], floor=fl,
                 calm=[self.calm([c['cutter'], c['chaser']], 0.0, sec, 0.45), self.calm([c['screener'], c['passer']], sec, d + 0.3, 0.55)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    def setup(self):
        d = self.d('setup')
        K = self.P('setup')
        self.add('setup', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'ten men in the Horns picture: two bigs at the elbows, shooters wide, the point guard with the ball',
                 [{'ids': ALL, 't0': 0.0, 't1': K[-1][1]}], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the rewind: the play from its first second')

    # ---- entry pass; the screener walks to his spot; the first cut starts (02: a thin progressive line under his feet)
    def pass_(self):
        b, c, d, M = self.b, self.c, self.d('pass'), self.M
        K = self.P('pass')
        cc = lambda t: clip_at(K, t)
        fl = [self.line(c['ball'], c['passer'], cc(M['entry.release']) - 0.05, cc(M['entry.catch']) + 0.45, WHITE, 0.04),
              {'painter': 'bodyRoute', 'args': {'id': c['cutter'], 'from': M['cut1.start'], 'to': M['cut1.end'], 'tail': 6.0, 'k': 0.7}, 'clip': [round(max(0.0, cc(M['cut1.start']) - 0.05), 3), round(d, 3)], 'in': 0.2, 'out': 0.0}]
        self.add('pass', K, T.moves(self.MAIN, [(cc(M['cut1.start']), d + 0.3, self.NEAR)], d, push=0.004), 'tacticalV21', 'tactical', 'the entry pass to the big at the elbow; the screener sets on the defender\'s way, the point guard starts his cut',
                 [{'ids': [c['ball'], c['passer'], c['screener'], c['chaser'], c['cutter']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['screener'], c['passer'], c['chaser']], cc(M['entry.catch']), d + 0.3, 0.4)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back')

    # ---- the screen, close (01: legal screen mark at the contact; the cutter's line goes on)
    def screen(self):
        b, c, d, M = self.b, self.c, self.d('screen'), self.M
        K = self.P('screen')
        cc = lambda t: clip_at(K, t)
        hit = M['contact.scr']
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['chaser'], 't': hit, 'held': 1.0}, 'clip': [round(max(0.0, cc(hit) - 0.02), 3), round(d, 3)], 'in': 0.05, 'out': 0.2},
              {'painter': 'bodyRoute', 'args': {'id': c['cutter'], 'from': M['cut1.start'], 'to': M['cut1.end'], 'tail': 6.0, 'k': 0.7}, 'clip': [0.0, round(d, 3)], 'in': 0.0, 'out': 0.0}]
        self.add('screen', K, T.moves(self.DETAIL, [], d, push=0.004), 'tacticalV21', 'detail', 'close at the screen: the screener set and still in the defender\'s way, the point guard brushes his shoulder, the defender is held',
                 [{'ids': [c['cutter'], c['screener'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['cutter'], c['screener'], c['chaser']], 0.0, d + 0.3)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='closer: the same second as the main camera, the time goes on')

    # ---- 03 the help: recognise, turn, first step, into the cutter's way (computed by the defence engine)
    def help(self):
        b, c, d, M = self.b, self.c, self.d('help'), self.M
        K = self.P('help')
        cc = lambda t: clip_at(K, t)
        sh = M['show.' + c['helper']]
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['cutter'], 'from': M['cut1.start'], 'to': M['cut1.end'], 'tail': 6.0, 'k': 0.7}, 'clip': [0.0, round(max(0.3, cc(M['show.' + c['helper']]) - 0.45), 3)], 'in': 0.0, 'out': 0.25},
              {'painter': 'helpPath', 'args': {'id': c['helper'], 'from': round(sh - 0.05, 3), 'to': M.get('recover.' + c['helper'], sh + 1.4)}, 'clip': [round(max(0.0, cc(sh) - 0.25), 3), round(d, 3)], 'in': 0.25, 'out': 0.0}]
        self.add('help', K, T.moves(self.HELP, [], d, push=0.003), 'tacticalV21', 'tactical', 'slow: the cutter is in the lane, the screener\'s defender recognises it and steps into his way',
                 [{'ids': [c['cutter'], c['chaser'], c['helper'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['cutter'], c['helper'], c['screener']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back')

    # ---- "But watch the screener": micro slow motion, 04 the gold space opens where the helper was, 07 his footprint
    def freeze(self):
        b, c, d, M = self.b, self.c, self.d('freeze'), self.M
        K = self.P('freeze')
        fl = [self.space(0.0, d, 0.35, 0.0),
              {'painter': 'ghostSpot', 'args': {'id': c['helper'], 't': round(M['show.' + c['helper']] - 0.1, 3)}, 'clip': [0.1, round(d, 3)], 'in': 0.2, 'out': 0.3}]
        self.add('freeze', K, T.moves(self.HELP, [(0.1, d + 0.2, self.REVEAL())], d, push=0.002), 'tacticalV21', 'tactical', 'slow: the light leaves the first cutter, the floor the helper left lights up, his old spot stays as a footprint',
                 [{'ids': [c['screener'], c['helper'], c['passer']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener']], 0.0, d + 0.3, 0.72)],
                 look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay'], again='after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back')

    # ---- 05 the second cut into that space; the zone follows the helper
    def dive(self):
        b, c, d, M = self.b, self.c, self.d('dive'), self.M
        K = self.P('dive')
        cc = lambda t: clip_at(K, t)
        fl = [self.space(0.0, d, 0.0, 0.3),
              {'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['dive.start'], 'to': M['feed.catch'], 'tail': 5.0}, 'clip': [round(max(0.0, cc(M['dive.start']) - 0.05), 3), round(d, 3)], 'in': 0.1, 'out': 0.0}]
        self.add('dive', K, T.moves(self.REVEAL(), [], d, push=0.003), 'tacticalV21', 'tactical', 'the screener cuts into the space the helper opened, behind him',
                 [{'ids': [c['screener'], c['helper'], c['passer']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener'], c['helper'], c['passer']], 0.0, d + 0.3, 0.55)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back')

    # ---- 06 the window: only while it exists, the ball leaves on "window"
    def window(self):
        b, c, d, M = self.b, self.c, self.d('window'), self.M
        w = self.w0('window')
        rel = M['feed.release']
        go = w('window.') + 0.05
        K0 = self.P('window')
        K = [[0, K0[0][1]], [round(go, 4), rel], [round(d, 4), K0[-1][1]]]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['dive.start'], 'to': M['feed.catch'], 'tail': 5.0}, 'clip': [0.0, round(max(0.3, w('big') - 0.2), 3)], 'in': 0.0, 'out': 0.25},
              {'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [round(max(0.0, w('passing') - 0.4), 3), round(d, 3)], 'in': 0.35, 'out': 0.0}]
        self.add('window', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'the big holds, looks, the corridor to the diving screener opens; the ball goes on "window"',
                 [{'ids': [c['passer'], c['screener'], c['helper'], c['on_passer']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['passer'], c['screener'], c['helper'], c['on_passer']], 0.0, d + 0.3, 0.55)],
                 fx=[{'fx': 'trail', 'args': {}, 'clip': [round(cc(rel), 3), round(d, 3)]}], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back')

    # ---- catch on the move, finish, the ball goes in (the result is shown)
    def payoff(self):
        b, c, d, a, M = self.b, self.c, self.d('payoff'), self.S['cams']['finish'], self.M
        K = self.P('payoff')
        cc = lambda t: clip_at(K, t)
        rel = b.shot['t0']
        need = [(0, {'ids': [c['screener'], c['helper'], c['passer']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}),
                (cc(M['feed.catch']), {'ids': [c['screener'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}),
                (cc(rel), {'ids': [c['screener'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.24, 0.26), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.25, calm=0.4)
        fl = [{'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'actual': True, 'hold': True}, 'clip': [0.0, round(cc(M['feed.catch']) + 0.05, 3)], 'in': 0.0, 'out': 0.12}]
        self.add('payoff', K, cam, 'socialV21', 'hero', 'the screener catches on the move with room, two steps, lays it up over the late helper; the ball goes in',
                 [{'ids': [c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, fx=[{'fx': 'trail', 'args': {}, 'clip': [0.0, round(cc(M['feed.catch']), 3)]}],
                 allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the same pass, now from the floor: the time goes on')

    def rewind2(self):
        d = self.d('rewind2')
        p0 = self.P('payoff')[-1][1]
        p1 = self.P('recap')[0][1]
        K = [[round(d * u, 4), round(p0 + (p1 - p0) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind2', K, T.moves(self.MAIN, [], d, push=0.003), 'tacticalV21', 'tactical', 'marked transition: time runs back for the recap', [], look='tactical', judge=False,
                 again='the way back for the recap', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    def recap(self):
        b, c, d, M = self.b, self.c, self.d('recap'), self.M
        K = self.P('recap')
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['recap']
        six = [c['cutter'], c['screener'], c['passer'], c['chaser'], c['helper'], c['on_passer']]
        at = dict(self.S['recap_at'])
        P = list(b.crowd(six, [1.8, 2.6, 3.4, 4.6], rim=True))
        for word, mk in self.S['recap_words']:
            x, y = at[word]
            P += [[x - 0.2 * len(word), y, 0.0], [x + 0.2 * len(word), y, 0.0]]
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.35), [], d, push=0.003)
        fl = [{'painter': 'floorWord', 'args': {'at': at[word], 'text': word, 'size': 0.5}, 'clip': [round(cc(M[mk]), 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'recap'} for word, mk in self.S['recap_words']]
        fl.append({'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['dive.start'], 'to': M['finish.release'], 'tail': 6.0}, 'clip': [round(cc(M['dive.start']), 3), round(d, 3)], 'in': 0.2, 'out': 0.0, 'beat': 'recap'})
        self.add('recap', K, cam, 'tacticalV21', 'aerial', 'from above once more: SCREEN, HELP, CUT, each written where it happened', [{'ids': six, 't0': K[0][1], 't1': K[-1][1]}],
                 floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'], again='recap after a marked rewind')

    def edit(self):
        self.hook(), self.rewind(), self.setup(), self.pass_(), self.screen(), self.help(), self.freeze(), self.dive(), self.window(), self.payoff(), self.rewind2(), self.recap(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M = [], self.b, self.M
        pk = self.shots[self.at['payoff']]['time']
        if max(y for _, y in pk) < b.make + 0.2:
            out.append('payoff: the result of the shot is not on screen (brief V002: show it before the recap)')
        wk = self.shots[self.at['window']]['time']
        if abs(self.t('window') + clip_at(wk, M['feed.release']) - self.say('window.')) > 0.25:
            out.append('window: the ball does not leave the hands on "window"')
        hk = self.shots[self.at['help']]['time']
        if abs(self.t('help') + clip_at(hk, M['show.' + self.c['helper']]) - self.say('help')) > 0.35:
            out.append('help: the helper\'s first step is not on "help"')
        # continuous timeline: from setup to payoff the play time never goes back
        last = -1.0
        for k in ORDER[2:10]:
            s = self.shots[self.at[k]]['time']
            if s[0][1] < last - 0.02:
                out.append(f'{k}: the play time goes back ({s[0][1]:.2f} < {last:.2f}) inside the explanation')
            last = s[-1][1]
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        f = super().facts()
        b, c, M = self.b, self.c, self.M
        f['helper_to_cutter_min_m'] = round(min(math.dist(b.at(c['helper'], t)[:2], b.at(c['cutter'], t)[:2]) for t in np.arange(M['contact.scr'], M['cut1.end'], 0.02)), 2)
        f['space_at'] = self.space_at()
        return f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/screenthreat2.json')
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
