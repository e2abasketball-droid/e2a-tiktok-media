#!/usr/bin/env python3
"""ZOOM RIP ACTION V002 (owner brief 27 Dec 2026 17:41Z, "ELITE BASKETBALL REALISM & CINEMATIC REBUILD"): the same set as zoomrip.py (pin down -> dribble
handoff = Zoom, rip screen on the first screener's defender, the first screener cuts and scores), rebuilt on play gev2-zr2 (strict motion gate PASS,
tools/gev2/qc/motion_gate.py) with a new edit: an ELEVATED ANALYST CAMERA from the sideline (the reference's view, all ten players and the rim) carries
the play, and three extra angles (handoff, rip, finish) cut in only between contacts, never on one. One new Nathaniel take.

    python3 tools/gev2/pieces/zoomrip2.py tools/gev2/pieces/stories/zoom-rip-v002.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]

SHOTS (brief section 16)  hook (cinema camera: the handoff pulls every eye, the light moves to the first screener) - rewind (marked) -
        main (analyst camera: WATCH THE FIRST SCREENER, PIN DOWN with the screen angle) - dho (handoff angle, slow: the 8-step exchange, HANDOFF) -
        attention (analyst camera: the defence looks at the ball, then the light goes away from it) - rip (rip angle: RIP SCREEN, impact, the defender recovers late) -
        cut (analyst camera, closer: open space to the rim, the defender behind, the passing window, OPEN LANE on "wide open") -
        payoff (finish angle: pass, catch, lay-up, the ball goes in) - rewind2 (marked) - recap (from above: the first screener's whole way, PIN / DHO / RIP on the floor,
        final reveal PIN DOWN -> HANDOFF -> RIP SCREEN -> OPEN FINISH) - end (the opening picture again, logo).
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
from gev2.pieces import zoomrip as Z1  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = ST.FPS
ALL = ST.ALL
ORDER = ['hook', 'rewind', 'main', 'dho', 'attention', 'rip', 'cut', 'payoff', 'rewind2', 'recap', 'end', 'last']
GOLD = ST.GOLD
SAFE = ST.SAFE
AGAIN = 'the analyst camera again: the time goes on, never back'
CONTACTS = ('contact.pin', 'dho.release', 'dho.catch', 'contact.rip')


class Reel(Z1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**Z1.CAST, **S.get('cast', {})}
        self.cut = S['cut']
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.mx = 1.0
        self.look = {'kits': S.get('kits', {'O': 'navy', 'X': 'white'})}
        self.shots, self.at, self.cues = [], {}, []
        R = S['rigs']
        self.MAIN, self.NEAR = R['main'], R['near']
        b, c = self.b, self.c                              # the two close angles are fitted on the players who matter (all of them in the picture)
        dh, rp = S['cams']['dho'], S['cams']['rip']
        self.DHO = T.fit(b.crowd([c['giver'], c['passer'], c['on_passer'], c['on_giver']], [2.05, 2.3, 2.6, 2.9], rim=False), dh[0], dh[1], dh[2], SAFE, rest=0.3)
        self.RIP = T.fit(b.crowd([c['screener'], c['ripper'], c['chaser']], [3.4, 3.7, 4.0, 4.3, 4.45], rim=True), rp[0], rp[1], rp[2], SAFE, rest=0.3)

    def d(self, k):
        return (self.cut[ORDER[ORDER.index(k) + 1]] - self.cut[k]) / FPS

    # ---- 1 hook: the handoff pulls every eye (Attention Shift), then the light moves to the first screener
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        w = self.w0('hook')
        K = self.P('hook')
        self.hook_end = K[-1][1]
        a = self.S['cams']['hook']
        sw = w('and') - 0.05
        need = [(0, {'ids': [c['passer'], c['giver'], c['on_passer'], c['on_giver'], c['chaser'], c['screener']], 'ball': True, 'rim': False, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3}),
                (sw, {'ids': [c['screener'], c['chaser'], c['passer'], c['ripper']], 'ball': True, 'rim': True, 'safe': (0.07, 0.07, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        fl = [{'painter': 'helpPath', 'args': {'id': c['chaser'], 'from': round(K[0][1], 3), 'to': round(K[-1][1], 3)}, 'clip': [0.2, round(sw + 0.4, 3)], 'in': 0.3, 'out': 0.3},
              self.ring([c['passer']], 'handler', 0.1, sw, 0.25, 0.25),
              self.ring([c['screener']], 'open', sw + 0.05, d, 0.3, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the handoff pulls the eyes of the defence (the first screener\'s defender steps to the ball), then the light moves to the first screener',
                 [{'ids': [c['passer'], c['screener']], 't0': K[0][1], 't1': self.hook_end}], floor=fl,
                 calm=[self.calm([c['passer'], c['giver'], c['chaser'], c['on_passer']], 0.0, sw, 0.45), self.calm([c['screener'], c['chaser']], sw, d + 0.3, 0.6)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    def rewind(self):
        d, p1 = self.d('rewind'), self.hook_end
        K = [[round(d * u, 4), round(p1 + (0.0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind', K, T.moves(self.MAIN, [], d, push=0.0), 'tacticalV21', 'tactical', 'marked rewind to the first second of the play', [], look='tactical', judge=False,
                 again='the way back to the start', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    # ---- 2 analyst camera: WATCH THE FIRST SCREENER (ring + label), then PIN DOWN with the screen angle and the wing's way
    def main_(self):
        b, c, d, M = self.b, self.c, self.d('main'), self.M
        w = self.w0('main')
        K = self.P('main')
        cc = lambda t: clip_at(K, t)
        fl = [self.ring([c['screener']], 'open', max(0.0, w('Watch') - 0.1), d, 0.3, 0.25),
              {'painter': 'screenImpact', 'args': {'screener': c['pinner'], 'defender': c['on_passer'], 't': M['contact.pin'], 'held': 0.7}, 'clip': [round(max(0.0, cc(M['pin.set']) - 0.1), 3), round(d, 3)], 'in': 0.12, 'out': 0.25},
              {'painter': 'chase', 'args': {'d': c['on_passer'], 'o': c['passer'], 'size': 0.45}, 'clip': [round(cc(M['contact.pin']) + 0.25, 3), round(d, 3)], 'in': 0.25, 'out': 0.2}]
        self.add('main', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'the analyst view from the stands: all ten players and the rim; the first screener is marked, then he sets a legal pin down and the wing comes off it',
                 [{'ids': ALL, 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener'], c['passer'], c['on_passer'], c['giver']], 0.0, d + 0.3, 0.5)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='after the marked rewind: the play from its first second, once, at its own pace')

    # ---- 3 handoff angle, slow: giver presents, both hands on the ball, the taker secures and goes (Handoff accent)
    def dho(self):
        b, c, d, M = self.b, self.c, self.d('dho'), self.M
        K = self.P('dho')
        cc = lambda t: clip_at(K, t)
        fl = [self.ring([c['giver']], 'handler', 0.0, round(cc(M['dho.release']), 3), 0.2, 0.15),
              self.ring([c['passer']], 'handler', round(cc(M['dho.catch']), 3), d, 0.15, 0.2)]
        self.add('dho', K, T.moves(self.DHO, [], d, push=0.006), 'socialV21', 'detail', 'close and slow on the dribble handoff: the giver presents the ball, both hands share it, the taker secures it and attacks; no player goes through another',
                 [{'ids': [c['giver'], c['passer'], c['on_passer'], c['on_giver']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 allow=['line', 'angle', 'flight', 'replay', 'contact'], again='closer on the same second: the handoff, the time goes on')

    # ---- 4 analyst camera: the defence looks at the ball (Attention Shift), then "away from it" the light goes to the rip screener and the first screener
    def attention(self):
        b, c, d, M = self.b, self.c, self.d('attention'), self.M
        w = self.w0('attention')
        K = self.P('attention')
        aw = w('watch', a=13.5) - 0.1
        fl = [self.ring([c['passer']], 'handler', 0.0, aw, 0.0, 0.3),
              {'painter': 'helpPath', 'args': {'id': c['chaser'], 'from': round(M['dho.release'], 3), 'to': round(K[-1][1], 3)}, 'clip': [0.2, round(aw + 0.3, 3)], 'in': 0.3, 'out': 0.3},
              self.ring([c['ripper']], 'open', aw + 0.1, d, 0.3, 0.0), self.ring([c['screener']], 'open', aw + 0.1, d, 0.3, 0.0)]
        self.add('attention', K, T.moves(self.MAIN, [(0.0, d, self.NEAR)], d, push=0.0), 'tacticalV21', 'tactical',
                 'slow: the ball handler attacks the top, every defender looks at the ball; then the light leaves it for the rip screener and the first screener',
                 [{'ids': [c['passer'], c['screener'], c['ripper'], c['chaser'], c['helper']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['passer'], c['on_passer'], c['chaser']], 0.0, aw, 0.55), self.calm([c['screener'], c['ripper'], c['chaser']], aw, d + 0.3, 0.6)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- 5 rip angle: the screen is set before the cutter uses it, impact, the defender meets it, changes path, recovers late
    def rip(self):
        b, c, d, M = self.b, self.c, self.d('rip'), self.M
        K = self.P('rip')
        cc = lambda t: clip_at(K, t)
        hit = M['contact.rip']
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['ripper'], 'defender': c['chaser'], 't': hit, 'held': 1.0}, 'clip': [round(max(0.0, cc(M['rip.set']) - 0.1), 3), round(d, 3)], 'in': 0.1, 'out': 0.2},
              {'painter': 'chase', 'args': {'d': c['chaser'], 'o': c['screener'], 'size': 0.5}, 'clip': [round(cc(hit) + 0.3, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('rip', K, T.moves(self.RIP, [], d, push=0.005), 'socialV21', 'detail', 'the rip screen from the other side: set and still before the cutter arrives, he goes past the screener\'s shoulder, the defender runs into it and is left behind',
                 [{'ids': [c['screener'], c['ripper'], c['chaser']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['screener'], c['ripper'], c['chaser']], 0.0, d + 0.3, 0.7)],
                 allow=['line', 'angle', 'flight', 'replay', 'contact'], again='the rip from its own angle, cut in before the screen is set')

    # ---- 6 analyst camera, closer: Open Space to the rim, the defender behind, Passing Window, the ball leaves after "wide open"
    def cut_(self):
        b, c, d, M = self.b, self.c, self.d('cut'), self.M
        w = self.w0('cut')
        K = self.P('cut')
        fl = [{'painter': 'laneReveal', 'args': {'id': c['screener']}, 'clip': [0.1, round(w('passing') - 0.1, 3)], 'in': 0.3, 'out': 0.25},
              {'painter': 'chase', 'args': {'d': c['chaser'], 'o': c['screener'], 'size': 0.5}, 'clip': [round(w('defender', a=20.5) - 0.2, 3), round(w('passing'), 3)], 'in': 0.25, 'out': 0.25},
              {'painter': 'passWindow', 'args': {'a': c['passer'], 'b': c['screener'], 'style': 'overhead', 'hold': True}, 'clip': [round(w('passing') - 0.2, 3), round(d, 3)], 'in': 0.25, 'out': 0.0}]
        self.add('cut', K, T.moves(self.NEAR, [], d, push=0.004), 'tacticalV21', 'tactical', 'slow at the biggest gap: the first screener runs into open space, his defender behind him, the passing lane opens',
                 [{'ids': [c['passer'], c['screener'], c['chaser'], c['helper'], c['ripper']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['passer'], c['screener'], c['chaser'], c['helper']], 0.0, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay'], again=AGAIN)

    # ---- 7 finish angle: the pass leaves, catch on the move, lay-up, the ball goes in
    def payoff(self):
        b, c, d, a, M = self.b, self.c, self.d('payoff'), self.S['cams']['finish'], self.M
        K = self.P('payoff')
        cc = lambda t: clip_at(K, t)
        need = [(0, {'ids': [c['passer'], c['screener'], c['helper'], c['chaser']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.26, 0.29), 'rest': 0.3}),
                (cc(M['feed.catch']), {'ids': [c['screener'], c['helper'], c['chaser']], 'ball': True, 'rim': True, 'safe': (0.08, 0.08, 0.24, 0.26), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.25, calm=0.4)
        self.add('payoff', K, cam, 'socialV21', 'hero', 'the overhead pass, the first screener catches on the move, two steps, lay-up over the late help; the ball goes in',
                 [{'ids': [c['screener'], c['passer']], 't0': K[0][1], 't1': K[-1][1]}], allow=['line', 'angle', 'replay', 'flight', 'contact'], again='the finish from the floor: the time goes on')

    def rewind2(self):
        d = self.d('rewind2')
        p0 = self.P('payoff')[-1][1]
        p1 = self.P('recap')[0][1]
        K = [[round(d * u, 4), round(p0 + (p1 - p0) * T.ease(u), 4)] for u in np.linspace(0, 1, 6)]
        self.add('rewind2', K, T.moves(self.MAIN, [], d, push=0.0), 'tacticalV21', 'tactical', 'marked rewind for the recap', [], look='tactical', judge=False,
                 again='the way back for the recap', allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'])

    # ---- 8 recap from the analyst view: the first screener's whole way, PIN / DHO / RIP written where they happened (final reveal in the layers)
    def recap(self):
        b, c, d, M = self.b, self.c, self.d('recap'), self.M
        K = self.P('recap')
        cc = lambda t: clip_at(K, t)
        at = dict(self.S['recap_at'])
        fl = [{'painter': 'floorWord', 'args': {'at': at[word], 'text': word, 'size': 0.55}, 'clip': [round(max(0.0, cc(M[mk])), 3), round(d, 3)], 'in': 0.25, 'out': 0.0, 'beat': 'recap'}
              for word, mk in self.S['recap_words']]
        fl.append({'painter': 'bodyRoute', 'args': {'id': c['screener'], 'from': M['pin.start'], 'to': M['finish.release'], 'tail': 8.0}, 'clip': [0.0, round(d, 3)], 'in': 0.2, 'out': 0.0, 'beat': 'recap'})
        self.add('recap', K, T.moves(self.MAIN, [], d, push=0.003), 'tacticalV21', 'aerial', 'Tactical Replay from the analyst view: the first screener pins down, his defender helps on the handoff, the rip screen holds him, the cut, the finish',
                 [{'ids': ALL, 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight'], again='recap after a marked rewind')

    def layers(self):
        return super().layers()                          # brief section 19: labels 70 px; the final reveal = final1..4, one step at a time, with the floor words

    def edit(self):
        self.hook(), self.rewind(), self.main_(), self.dho(), self.attention(), self.rip(), self.cut_(), self.payoff(), self.rewind2(), self.recap(), self.end()
        n = self.cut['last']
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == n, (got, n)
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        """brief sections 14-15: never cut on a contact, the exact syncs, the result shown, continuous time inside the explanation"""
        out, b, M = [], self.b, self.M
        for k in ORDER[2:8]:
            s = self.shots[self.at[k]]['time']
            for m in CONTACTS:
                for edge in (s[0][1], s[-1][1]):
                    if abs(edge - M[m]) < 0.08:
                        out.append(f'{k}: the shot starts or ends on {m}')
        pk = self.shots[self.at['payoff']]['time']
        if max(y for _, y in pk) < b.make + 0.15:
            out.append('payoff: the result of the shot is not on screen')
        mk = self.shots[self.at['main']]
        if not any(f['painter'] == 'playerRing' and c in f['args']['ids'] for f in mk.get('floor', []) for c in [self.c['screener']]):
            out.append('main: nothing points at the first screener on "Watch the first screener"')
        rk = self.shots[self.at['rip']]['time']
        if not (self.t('rip') + clip_at(rk, M['rip.set']) <= self.say('screen', a=15.8) + 0.25):
            out.append('rip: the screen is not set on "a second screen"')
        ck = self.shots[self.at['cut']]['time']
        yk = self.shots[self.at['payoff']]['time']
        rel = self.t('payoff') + clip_at(yk, M['feed.release'])
        if abs(rel - self.say('open.')) > 0.35:
            out.append(f'pass: the ball does not leave after "wide open" ({rel:.2f})')
        last = -1.0
        for k in ORDER[2:8]:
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zoomrip2.json')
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
