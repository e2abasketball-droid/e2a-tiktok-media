#!/usr/bin/env python3
"""ZOOM RIP ACTION (owner brief "E2A BASKETBALL - ZOOM RIP ACTION", 27 Dec 2026): pindown into a dribble handoff (Zoom Action), then a rip back screen on the
first screener's defender; the first screener cuts to the rim, catches and scores. Play tools/gev2/tactics/scenarios/zr/gev2-zr.json, one Nathaniel take, Graphics Engine V3.
Same family as screenthreat2.py (the screener becomes the threat, continuous timeline), new shot list for a set with TWO screens and a handoff.

    python3 tools/gev2/pieces/zoomrip.py tools/gev2/pieces/stories/zoom-rip.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]

SHOTS   hook (cinema camera: the handoff, the two defenders turn to the ball - WATCH THE DEFENSE -, the light moves to the first screener - THE REAL THREAT -, his lane to the rim
        lights up, the pass starts, cut before the catch) - rewind (marked) - pin (main camera: PIN DOWN, legal screen mark, the wing's way) - handoff (HANDOFF, then ZOOM ACTION) -
        attention (slow: the first screener's defender steps to the ball, Defensive Attention as a reaction path; the rest calms down) - freeze ("But watch the first screener":
        near stop, Player Spotlight on him, label FIRST SCREENER) - rip (detail camera: RIP SCREEN, the set screen, contact mark, the separation measured live) -
        cut (Cinematic Freeze at the biggest gap, Dynamic Advantage Space = the measured runway to the rim, the passing lane only while it is open, THE ADVANTAGE) -
        payoff (second angle: catch, gather, lay-up, the ball goes in, ZOOM RIP) - rewind2 (marked) - recap (Tactical Replay from above: RIP and CUT on the floor) -
        end (the opening picture again, slow, logo, ZOOM RIP ACTION: the last frame leads into the first).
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
from gev2.pieces import screenthreat2 as ST2  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = ST.FPS
ALL = ST.ALL
ORDER = ['hook', 'rewind', 'pin', 'handoff', 'attention', 'freeze', 'rip', 'cut', 'payoff', 'rewind2', 'recap', 'end', 'last']
WHITE, GOLD, ICE = ST.WHITE, ST.GOLD, ST.ICE
SAFE = ST.SAFE
CAST = {'ball': 'O1', 'giver': 'O1', 'passer': 'O2', 'pinner': 'O5', 'screener': 'O5', 'cutter': 'O5', 'ripper': 'O4', 'chaser': 'X5', 'helper': 'X4',
        'on_passer': 'X2', 'on_giver': 'X1'}
BIG = ('hook1', 'hook2', 'zoomrip', 'final')
AGAIN = 'after the marked rewind: the explanation runs the play once at its own pace (the hook before it was a teaser), the time never goes back'


class Reel(ST2.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.mx = 1.0
        self.look = {'kits': S.get('kits', {'O': 'navy', 'X': 'white'})}
        self.shots, self.at, self.cues = [], {}, []
        b, c, a, M = self.b, self.c, S['cams']['main'], self.M
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.0, 2.0, 3.0, 4.0, 5.0], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        left = [c['passer'], c['giver'], c['pinner'], c['on_passer'], c['on_giver'], c['chaser']]
        self.LEFT = T.fit(b.crowd(left + [c['ripper'], c['helper']], [0.0, 0.8, 1.4, 2.0, 2.6, 3.0], rim=True), a[0], a[1] + 2, a[2], SAFE, rest=0.12)
        core = [c['passer'], c['screener'], c['ripper'], c['chaser'], c['helper'], c['on_passer']]
        self.NEAR = T.fit(b.crowd(core, [3.0, 3.4, 3.8, 4.2], rim=True), a[0], a[1] + 3, a[2], SAFE, rest=0.12)
        self.WIN = T.fit(b.crowd(core, [4.5, 4.8, 5.1, 5.3], rim=True), S['cams'].get('win', a[0]), a[1] + 4, a[2], SAFE, rest=0.12)
        d = S['cams']['detail']
        self.DETAIL = T.fit(b.crowd([c['screener'], c['ripper'], c['chaser']], [3.6, 4.0, 4.32, 4.6], rim=True), d[0], d[1], d[2], SAFE, rest=0.18)

    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

    def say(self, first, last=None, a=0.0):
        return RD.Film.say(self, first, last, a)

    # ---- 1 the hook: the handoff draws the eyes, then the light moves to the first screener; the pass starts, cut before the catch
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        w = self.w0('hook')
        K = self.P('hook')
        self.hook_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['hook']
        sw = w('and') - 0.05                                                   # "And that's exactly why...": the light moves
        need = [(0, {'ids': [c['passer'], c['giver'], c['chaser'], c['on_passer'], c['screener']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3}),
                (sw, {'ids': [c['screener'], c['ripper'], c['chaser'], c['passer']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        lane = cc(M['contact.rip']) + 0.1
        fl = [{'painter': 'helpPath', 'args': {'id': c['chaser'], 'from': round(K[0][1], 3), 'to': round(M['rip.set'], 3)}, 'clip': [0.15, round(sw, 3)], 'in': 0.3, 'out': 0.3},
              self.ring([c['screener']], 'open', sw + 0.05, lane, 0.3, 0.25),
              {'painter': 'laneReveal', 'args': {'id': c['screener']}, 'clip': [round(lane, 3), round(d, 3)], 'in': 0.35, 'out': 0.0}]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the handoff pulls the eyes of the defence, then the light moves to the first screener; his lane to the rim lights up, the pass starts, the shot ends before the catch',
                 [{'ids': [c['passer'], c['screener']], 't0': K[0][1], 't1': self.hook_end}], floor=fl,
                 calm=[self.calm([c['passer'], c['giver'], c['chaser'], c['on_passer']], 0.0, sw, 0.45), self.calm([c['screener'], c['ripper'], c['chaser']], sw, d + 0.3, 0.6)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 3 PIN DOWN: the first screener screens down for the wing; the legal screen mark, the wing's way written by his feet
    def pin(self):
        b, c, d, M = self.b, self.c, self.d('pin'), self.M
        K = self.P('pin')
        cc = lambda t: clip_at(K, t)
        hit = M['contact.pin']
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['pinner'], 'defender': c['on_passer'], 't': hit, 'held': 0.6}, 'clip': [round(max(0.0, cc(M['pin.set']) - 0.05), 3), round(d, 3)], 'in': 0.08, 'out': 0.2}]
        self.add('pin', K, T.moves(self.LEFT, [], d, push=0.004), 'tacticalV21', 'tactical', 'ten men from above; the first screener sets a legal pindown, the wing comes off it, his defender has to go round',
                 [{'ids': ALL, 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['passer'], c['pinner'], c['on_passer'], c['giver']], 0.0, d + 0.3, 0.45)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='after the rewind: the play from its first second')

    # ---- 4 HANDOFF -> ZOOM ACTION: the guard hands the ball off, the wing takes it on the move and attacks
    def handoff(self):
        b, c, d, M = self.b, self.c, self.d('handoff'), self.M
        K = self.P('handoff')
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['passer'], 'from': M['pinuse.start'], 'to': M['dho.catch'], 'tail': 6.0, 'k': 0.7}, 'clip': [0.0, round(cc(M['dho.catch']), 3)], 'in': 0.2, 'out': 0.2},
              self.ring([c['passer']], 'handler', round(cc(M['dho.catch']), 3), d, 0.2, 0.2)]
        self.add('handoff', K, T.moves(self.LEFT, [(cc(M['dho.catch']) + 0.2, d + 0.3, self.NEAR)], d, push=0.004), 'tacticalV21', 'tactical',
                 'the guard dribbles at the wing and hands the ball off; the wing takes it on the move and attacks the top: Zoom Action',
                 [{'ids': [c['passer'], c['giver'], c['on_passer'], c['on_giver'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['passer'], c['giver'], c['on_passer'], c['on_giver'], c['chaser'], c['screener']], 0.0, d + 0.3, 0.45)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again=AGAIN)

    # ---- 5 Defensive Attention: the first screener's defender steps to the ball (his way drawn as a reaction), the defenders who matter keep their light
    def attention(self):
        b, c, d, M = self.b, self.c, self.d('attention'), self.M
        K = self.P('attention')
        fl = [{'painter': 'helpPath', 'args': {'id': c['chaser'], 'from': round(M['dho.release'], 3), 'to': round(K[-1][1], 3)}, 'clip': [0.0, round(d, 3)], 'in': 0.3, 'out': 0.0},
              self.ring([c['passer']], 'handler', 0.0, d, 0.0, 0.3)]
        self.add('attention', K, T.moves(self.NEAR, [], d, push=0.003), 'tacticalV21', 'tactical', 'slow: the ball handler attacks, his defender and the first screener\'s defender both look at the ball; nobody watches the screener',
                 [{'ids': [c['passer'], c['on_passer'], c['chaser'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['passer'], c['on_passer'], c['chaser']], 0.0, d + 0.3, 0.6)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- 6 "But watch the first screener": near stop, Player Spotlight on him (the rest calm), the helper's path stays as a trace
    def freeze(self):
        b, c, d, M = self.b, self.c, self.d('freeze'), self.M
        K = self.P('freeze')
        fl = [self.ring([c['screener']], 'open', 0.15, d, 0.3, 0.0)]
        self.add('freeze', K, T.moves(self.NEAR, [], d, push=0.002), 'tacticalV21', 'tactical', 'near stop: the light leaves the ball and finds the first screener at the elbow; his teammate is on the way to screen his defender',
                 [{'ids': [c['screener'], c['chaser'], c['ripper']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener']], 0.1, d + 0.3, 0.72)],
                 look='tactical', judge=False, allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- 7 RIP SCREEN, close: the screen set before the contact, the contact mark, the defender held behind it, the gap measured live
    def rip(self):
        b, c, d, M = self.b, self.c, self.d('rip'), self.M
        K = self.P('rip')
        cc = lambda t: clip_at(K, t)
        hit = M['contact.rip']
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['ripper'], 'defender': c['chaser'], 't': hit, 'held': 1.0}, 'clip': [round(max(0.0, cc(M['rip.set']) - 0.05), 3), round(d, 3)], 'in': 0.08, 'out': 0.2},
              {'painter': 'chase', 'args': {'d': c['chaser'], 'o': c['screener'], 'size': 0.5}, 'clip': [round(cc(hit) + 0.35, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('rip', K, T.moves(self.DETAIL, [], d, push=0.004), 'tacticalV21', 'tactical', 'close at the rip screen: the screener is set and still, the first screener goes past his shoulder, the defender runs into the screen and is left behind',
                 [{'ids': [c['screener'], c['ripper'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener'], c['ripper'], c['chaser']], 0.0, d + 0.3, 0.75)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='closer: the same second as the main camera, the time goes on')

    # ---- 8 THE ADVANTAGE: cinematic freeze at the biggest gap, the measured runway to the rim, then the passing lane only while it is open; the ball leaves on "rim,"
    def cut_(self):
        b, c, d, M = self.b, self.c, self.d('cut'), self.M
        K = self.P('cut')
        cc = lambda t: clip_at(K, t)
        rel = cc(M['feed.release'])
        cat = cc(M['feed.catch'])
        fl = [{'painter': 'laneReveal', 'args': {'id': c['screener']}, 'clip': [0.0, round(rel - 0.2, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'hold': True}, 'clip': [round(rel - 0.25, 3), round(cat + 0.05, 3)], 'in': 0.2, 'out': 0.12},
              self.line(c['passer'], c['screener'], rel - 0.02, min(d, cat + 0.3), GOLD, 0.05)]
        self.add('cut', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'a short hold at the biggest gap, the runway to the rim measured against the defenders, the passing lane opens; the ball goes over the top',
                 [{'ids': [c['passer'], c['screener'], c['chaser'], c['helper']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['passer'], c['screener'], c['chaser'], c['helper']], 0.0, d + 0.3, 0.55)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- 9 payoff: second angle, catch on the move, two steps, lay-up over the late help; the ball goes in
    def payoff(self):
        b, c, d, a, M = self.b, self.c, self.d('payoff'), self.S['cams']['finish'], self.M
        K = self.P('payoff')
        cc = lambda t: clip_at(K, t)
        rel = b.shot['t0']
        need = [(0, {'ids': [c['screener'], c['helper'], c['chaser']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}),
                (cc(rel), {'ids': [c['screener'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.24, 0.26), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.25, calm=0.4)
        self.add('payoff', K, cam, 'socialV21', 'hero', 'the first screener catches on the move with room, gathers, lays it up over the late help; the ball goes in',
                 [{'ids': [c['screener']], 't0': K[0][1], 't1': K[-1][1]}], allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the finish from a second angle: the time goes on')

    # ---- 11 Tactical Replay: from above once more, RIP and CUT written where they happened, the first screener's way
    def recap(self):
        b, c, d, M = self.b, self.c, self.d('recap'), self.M
        K = self.P('recap')
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['recap']
        six = [c['passer'], c['screener'], c['ripper'], c['chaser'], c['helper'], c['on_passer']]
        at = dict(self.S['recap_at'])
        P = list(b.crowd(six, [3.6, 4.2, 4.8, 5.4], rim=True))
        for word, mk in self.S['recap_words']:
            x, y = at[word]
            P += [[x - 0.2 * len(word), y, 0.0], [x + 0.2 * len(word), y, 0.0]]
        cam = T.moves(T.fit(P, a[0], a[1], a[2], (0.06, 0.06, 0.24, 0.3), rest=0.35), [], d, push=0.003)
        fl = [{'painter': 'floorWord', 'args': {'at': at[word], 'text': word, 'size': 0.5}, 'clip': [round(cc(M[mk]), 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'recap'} for word, mk in self.S['recap_words']]
        fl.append({'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['ripuse.start'], 'to': M['finish.release'], 'tail': 6.0}, 'clip': [round(cc(M['ripuse.start']), 3), round(d, 3)], 'in': 0.2, 'out': 0.0, 'beat': 'recap'})
        self.add('recap', K, cam, 'tacticalV21', 'aerial', 'Tactical Replay from above: the rip screen holds the defender, the first screener cuts, both written where they happened',
                 [{'ids': six, 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'], again='recap after a marked rewind')

    # ---- 12 end: the opening picture again (the cinema camera of the hook, a beat earlier), slow, clean; the logo; it leads into the first frame
    def end(self):
        b, c, d, a = self.b, self.c, self.d('end'), self.S['cams']['hook']
        K = self.P('end')
        need = [(0, {'ids': [c['passer'], c['giver'], c['chaser'], c['on_passer'], c['screener']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][0])], [(0, a['pitch'][0]), (d, a['pitch'][0])], [(0, a['fov'])], look=0.4, calm=0.45)
        self.add('end', K, cam, 'socialV21', 'hero', 'the opening picture, a beat before the hook starts: the loop closes', [{'ids': [c['passer'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}],
                 allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the first picture again, so the reel loops')

    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda size, mn, dur=0.6: {'size': size, 'min': mn, 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': dur}
        L = []
        for key, (w0, w1) in S['title_at'].items():
            x0 = s(w0[0], a=w0[1]) if isinstance(w0, list) else (t(w0) if w0 in self.cut else float(w0) if isinstance(w0, (int, float)) else s(w0))
            x1 = s(w1[0], a=w1[1]) if isinstance(w1, list) else (t(w1) if w1 in self.cut else float(w1) if isinstance(w1, (int, float)) else s(w1, a=x0))
            big = key in BIG
            L.append(H(Ti[key], x0 - 0.08, x1 - 0.05, A(104 if big else 70, 70 if big else 48, 0.5)))
        for who, text, w0, w1, *off in S['labels']:
            x0 = s(w0[0], a=w0[1]) if isinstance(w0, list) else s(w0)
            x1 = s(w1[0], a=w1[1]) if isinstance(w1, list) else s(w1, a=x0)
            L.append({'type': 'callout', 't0': round(x0 - 0.1, 3), 't1': round(x1 - 0.1, 3), 'args': {'on': who, 'text': text, **({k: v for k, v in off[0].items() if k != 'auto'} if off and off[0].get('auto') else {'dx': 0.06, 'dy': -0.07, **(off[0] if off else {})})}})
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
        self.hook(), self.rewind(), self.pin(), self.handoff(), self.attention(), self.freeze(), self.rip(), self.cut_(), self.payoff(), self.rewind2(), self.recap(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M = [], self.b, self.M
        pk = self.shots[self.at['payoff']]['time']
        if max(y for _, y in pk) < b.make + 0.2:
            out.append('payoff: the result of the shot is not on screen')
        hk = self.shots[self.at['hook']]['time']
        if max(y for _, y in hk) >= M['feed.catch'] - 0.05:
            out.append('hook: the catch is shown (the hook must stop before the result)')
        ck = self.shots[self.at['cut']]['time']
        if abs(self.t('cut') + clip_at(ck, M['feed.release']) - self.say('rim,')) > 0.3:
            out.append('cut: the ball does not leave the hands on "rim,"')
        rk = self.shots[self.at['rip']]['time']
        if abs(self.t('rip') + clip_at(rk, M['contact.rip']) - self.say('stuck')) > 0.4:
            out.append('rip: the contact is not on "stuck"')
        last = -1.0
        for k in ORDER[2:9]:
            s = self.shots[self.at[k]]['time']
            if s[0][1] < last - 0.02:
                out.append(f'{k}: the play time goes back ({s[0][1]:.2f} < {last:.2f}) inside the explanation')
            last = s[-1][1]
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].replace('*', '').split('\n'))) > 32]
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        ts = np.arange(M['contact.rip'], M['feed.catch'], 0.02)
        gap = [dist(c['screener'], c['chaser'], t) for t in ts]
        k = int(np.argmax(gap))
        return {                'cutter_to_his_defender_at_rip_contact_m': dist(c['screener'], c['chaser'], M['contact.rip']),
                'cutter_to_his_defender_max_m': gap[k], 'max_gap_at_s': round(float(ts[k]), 2),
                'cutter_to_his_defender_at_release_m': dist(c['screener'], c['chaser'], M['feed.release']),
                'cutter_to_his_defender_at_catch_m': dist(c['screener'], c['chaser'], M['feed.catch']),
                'nearest_defender_at_catch_m': round(min(math.dist(b.at(x, M['feed.catch'])[:2], b.at(c['screener'], M['feed.catch'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'helper_to_cutter_at_catch_m': dist(c['helper'], c['screener'], M['feed.catch']),
                'catch_to_rim_m': round(math.dist(b.at(c['screener'], M['feed.catch'])[:2], T.HOOP[:2]), 2),
                'X5_to_ball_at_dho_m': dist(c['chaser'], c['passer'], M['dho.catch'])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zoomrip.json')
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
        open(a.srt, 'w').write(RD.srt([{**q, 'text': q['text'].replace('*', '')} for q in r.cues]))
    print(f"{a.out}: {sum(s['duration'] for s in e['shots']):.2f} s, {len(e['shots'])} shots")


if __name__ == '__main__':
    main()
