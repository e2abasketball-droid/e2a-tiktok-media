#!/usr/bin/env python3
"""THE ZONE BALL SCREEN REEL (format made for E2A-ZB-14 "Zone Ball Screen vs 1-3-1", owner brief 1 Jan 2027, E2A Zone Busters 14/17):
a guard screens the top defender of a 1-3-1, the ball handler turns the corner, the wing stays wide, the middle drops and the pocket is enough for a
pull-up. One play (tools/gev2/tactics/scenarios/zb14/gev2-zb14.json), one voice take, Graphics Engine V3.
Reusable for any ball screen against a zone whose answer is a shot in a gap: the cast is in the story (`cast`), the moments come from the play marks,
the time maps and cameras from the story.

    python3 tools/gev2/pieces/zoneball.py tools/gev2/pieces/stories/zb14-zone-ball-screen.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/zoneball.py <story> --anim DIR --check

SHOTS  hook (1.6 s, low and moving: the two guards split the top of the zone; cut before the ending, no card) -
       setup (elevated, ten men, basket up: the 1-3-1 drawn faintly until the first pass; the ball goes left, SHIFT, the screen is set, the return pass) -
       key (closer, one camera: GUARD SCREEN, the corner turn, the wing stays wide, the middle drops, a short pause on the decision of the middle with the
       free floor lit, PULL-UP at real speed, the net) -
       replay (more from above, same side: the decisive seconds again, the pocket between the top, the wing and the middle, follow the middle; frozen on the
       decision: ONE short dashed line toward the other outlet, the question on screen, not spoken) - then the film loops to the hook.
RULES  one play clock in setup -> key (never back, never a jump over the cut); passes and the shot at real speed; gold = attack, ice = defence;
       continuous line = a run, dashes = a pass, bar = a screen; never more than two graphics at once (titles count); a graphic goes when its action is
       over; titles are `headline` layers placed by tools/gev2/pieces/placement.py; free picture (story `safe`): top, bottom and the right side.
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
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'setup', 'key', 'replay', 'last']
CLOCKED = ('setup', 'key')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.04, 0.15, 0.2, 0.28)          # left, right, top, bottom of the picture kept free: titles above, subtitles below, the buttons of the apps on the right
CAST = {'ball': 'O1', 'screener': 'O2', 'wing': 'O3', 'corner': 'O4', 'post': 'O5', 'top': 'X1', 'wing_d': 'X2', 'middle': 'X5', 'far': 'X3', 'runner': 'X4'}
DASH = [0.26, 0.2]


def freeze(K):
    """shot seconds of the (first) still picture of a time map, or None"""
    for (x0, y0), (x1, y1) in zip(K, K[1:]):
        if x1 - x0 > 0.05 and abs(y1 - y0) < 0.01:
            return x0, x1
    return None


def rates(K, a=None, z=None, step=1 / 240):
    """speeds of the drawn time curve (play seconds per film second) between two shot seconds"""
    a, z = K[0][0] if a is None else a, K[-1][0] if z is None else z
    c = np.arange(a, z, step)
    if len(c) < 2:
        return np.array([1.0])
    p = np.array([play_at(K, x) for x in c])
    return np.diff(p) / step


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        self.order = [k for k in ORDER if k in self.cut]
        assert self.order == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        self.safe = tuple(S.get('safe', SAFE))
        self.decision = S['decision']
        b, c, M = self.b, self.c, self.M
        a = S['cams']['main']                                  # [yaw, pitch, fov, rest]: ten men, basket up; in a 9:16 picture a yaw toward the ball side keeps them larger
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.35, M['entry.release'], M['gs.set'], M['ret.catch']], rim=True), a[0], a[1], a[2], tuple(S.get('main_safe', self.safe)), rest=a[3] if len(a) > 3 else 0.5)
        r = S['cams']['replay']                                # from above: the four of the read while it runs, the corner man on the decision (the other outlet of the question)
        p0 = S['time']['replay']['from']
        P = b.crowd([c['ball'], c['top'], c['far'], c['middle']], list(np.linspace(p0, self.decision, 6))) + b.crowd([c['corner']], [self.decision])
        self.ABOVE = T.fit(P, r[0], r[1], r[2], tuple(S.get('replay_safe', (0.05, 0.15, 0.26, 0.31))), rest=r[3] if len(r) > 3 else 0.5)

    # ---- helpers
    def w(self, i):
        """film second at which word i begins"""
        return self.words[i]['start']

    def we(self, i):
        return self.words[i]['end']

    def find(self, text, a=0.0):
        """index of the first word that is `text` (first words of a phrase: 'the middle') after film second a"""
        f = text.split()
        for i, x in enumerate(self.words):
            if x['start'] >= a and x['word'] == f[0] and all(i + j < len(self.words) and self.words[i + j]['word'] == q for j, q in enumerate(f)):
                return i
        raise SystemExit(f'the voice does not say "{text}" after second {a}')

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)                            # the hook is the future, the replay goes back: the clock of the arena stays dark
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    # ---- 1 the hook: the two guards split the top of the zone, real time, cut before the ending
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        p0 = self.S['time']['hook']['from']
        K = self.seg([[0, p0], [d, p0 + d]])
        a = self.S['cams']['hook']
        sf = tuple(a.get('safe', (0.06, self.safe[1], 0.24, 0.27)))
        rim, rest = a.get('rim', False), a.get('rest', 0.35)      # the split of the top line fills the picture: the basket is not needed to read it
        need = [(0, {'ids': [c['ball'], c['screener'], c['top']], 'ball': True, 'rim': rim, 'safe': sf, 'rest': rest}),
                (clip_at(K, M['free']), {'ids': [c['ball'], c['top'], c['middle']], 'ball': True, 'rim': rim, 'safe': sf, 'rest': rest})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        self.add('hook', K, cam, 'socialV21', 'hero', 'the two guards split the top of the 1-3-1: the screen, the corner turn, the gap; cut before the ending (no card)',
                 [{'ids': [c['ball'], c['screener'], c['top']], 't0': p0, 't1': min(p0 + d, M['free'] + 0.3)}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 cut to the start: ten men from above, the 1-3-1 drawn until the first pass, the ball left and back, the screen is set
    def setup(self):
        b, c, d, M = self.b, self.c, self.d('setup'), self.M
        K = self.seg(RD.exact(0.0, [tuple(x) for x in self.S['time']['setup']], d))
        self.setup_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        z1 = cc(M['entry.release'])
        X = [c['top'], c['wing_d'], c['runner'], c['far']]                    # the outline of the zone: point, wing, baseline, wing; the middle stands inside
        fl = [{'painter': 'zone', 'args': {'poly': X, 'color': ICE, 'fill': 0.07, 'width': 0.03}, 'clip': [0.15, round(z1, 3)], 'in': 0.5, 'out': 0.45, 'beat': 'zone'},
              {'painter': 'floorWord', 'args': {'at': self.S['zone_word_at'], 'text': '1-3-1', 'size': 0.5, 'role': 'space'}, 'clip': [0.35, round(z1, 3)], 'in': 0.4, 'out': 0.45, 'beat': 'zone'},
              self.line(c['ball'], c['wing'], z1 - 0.05, cc(M['entry.catch']) + 0.35, WHITE, 0.045, dash=DASH),
              {'painter': 'screen', 'args': {'id': c['screener'], 'on': c['top']}, 'clip': [round(cc(M['gs.set']) - 0.05, 3), round(d, 3)], 'in': 0.2, 'out': 0.0, 'beat': 'screen'},
              self.line(c['wing'], c['ball'], cc(M['ret.release']) - 0.05, cc(M['ret.catch']) + 0.3, WHITE, 0.045, dash=DASH)]
        a = self.S['cams'].get('setup')
        if a:                                                  # the formation of the ten, then (the ball goes left) the camera comes nearer to the ball side: six men, larger in a 9:16 picture
            side = [c['ball'], c['wing'], c['wing_d'], c['top'], c['screener'], c['middle']]
            need = [(0, {'ids': ALL, 'rim': True, 'safe': tuple(self.S.get('main_safe', self.safe)), 'rest': a.get('rest', 0.75)}),
                    (z1 + a.get('push_after', 0.15), {'ids': side, 'ball': True, 'safe': tuple(a.get('side_safe', (0.05, 0.15, 0.24, 0.28))), 'rest': a.get('side_rest', 0.5)})]
            cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=a.get('look', 0.4), calm=a.get('calm', 0.55))
        else:
            cam = T.moves(self.MAIN, [], d, push=0.004)
        ess = [{'ids': ALL, 't0': K[0][1], 't1': M['ret.catch']}]
        if a:                                                  # what matters per window (the camera moves before the switch: it looks `look` s ahead)
            sw = M['entry.release'] + a.get('push_after', 0.15) - a.get('ess_lead', 0.6)
            ess = [{'ids': ALL, 't0': K[0][1], 't1': round(sw, 3)}, {'ids': side, 't0': round(sw, 3), 't1': M['ret.catch']}]
        self.add('setup', K, cam, 'tacticalV21', (a or {}).get('role', 'tactical'),
                 'cut to the start, ten men from above, basket up: the 1-3-1 drawn until the first pass; the ball goes left (the zone shifts) and the camera comes nearer to the ball side, the guard screen is set, the ball comes back',
                 ess, floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='after the hook: the play from its first second, under the main camera')

    # ---- 3 the key shot: the screen, the corner, the wing, the middle, the pause on the decision, the pull-up at real speed
    def key(self):
        b, c, d, t0, M = self.b, self.c, self.d('key'), self.t('key'), self.M
        K = self.seg(RD.exact(self.setup_end, [tuple(x) for x in self.S['time']['key']], d))
        self.key_K = K
        cc = lambda t: clip_at(K, t)
        w = lambda i: self.w(i) - t0
        f = self.decision
        fr = freeze(K)
        assert fr, 'key: the time map has no pause on the decision'
        self.key_freeze = fr
        one, wing, mid, fo = self.find('One turns'), self.find('The wing'), self.find('the middle'), self.find('for a pull-up.')
        rel, make = b.shot['t0'], b.make
        fl = [{'painter': 'screen', 'args': {'id': c['screener'], 'on': c['top']}, 'clip': [0.0, round(cc(M['free']) + 0.3, 3)], 'in': 0.0, 'out': 0.25, 'beat': 'screen'},
              {'painter': 'bodyRoute', 'args': {'id': c['ball'], 'from': M['use.start'], 'to': M['use.end'], 'color': GOLD, 'k': 0.8, 'tail': 3.2}, 'clip': [round(w(one) - 0.1, 3), round(w(wing) - 0.12, 3)], 'in': 0.25, 'out': 0.3, 'beat': 'turn'},
              {**self.ring([c['far']], 'defender', w(wing) - 0.05, w(mid) - 0.1, 0.3, 0.25), 'beat': 'wing'},
              {**self.ring([c['middle']], 'defender', w(mid) - 0.1, cc(rel) + 0.5, 0.3, 0.3), 'beat': 'middle'},
              {'painter': 'bodyRoute', 'args': {'id': c['middle'], 'from': self.S.get('drop_from', 6.9), 'to': f, 'color': ICE, 'k': 0.7, 'tail': 2.5}, 'clip': [round(w(mid) - 0.1, 3), round(fr[1] + 0.1, 3)], 'in': 0.3, 'out': 0.3, 'beat': 'middle'},
              {'painter': 'room', 'args': {'id': c['ball'], 'max': self.S.get('room_max', 2.4)}, 'clip': [round(fr[0] - 0.05, 3), round(fr[1] + 0.05, 3)], 'in': 0.35, 'out': 0.25, 'beat': 'pocket'}]
        a = self.S['cams']['key']
        sf = tuple(a.get('safe', (0.05, self.safe[1], 0.22, 0.28)))
        rest = a.get('rest', 0.45)                             # the basket joins the picture only for the shot: until then the screen and the gap fill it
        need = [(0, {'ids': [c['ball'], c['screener'], c['top'], c['middle']], 'ball': True, 'safe': tuple(a.get('safe1', sf)), 'rest': a.get('rest1', rest)}),   # room above them for GUARD SCREEN
                (cc(M['free']), {'ids': [c['ball'], c['top'], c['middle'], c['far']], 'ball': True, 'safe': sf, 'rest': rest}),
                (fr[1] + a.get('shot_after', 0.35), {'ids': [c['ball'], c['middle'], c['top']], 'rim': True, 'extra': b.arc(rel, make), 'safe': sf, 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.5, calm=0.5)
        keep = [c['ball'], c['top'], c['far'], c['middle'], c['corner']]
        self.add('key', K, cam, 'tacticalV21', 'tactical',
                 'one camera on the screen and the gap: the top defender is screened, the ball handler turns the corner, the wing stays wide, the middle drops; a short pause on the decision of the middle with the free floor lit; the pull-up and the net at real speed',
                 [{'ids': [c['ball'], c['screener'], c['top']], 't0': K[0][1], 't1': M['free']}, {'ids': [c['ball'], c['middle'], c['far']], 't0': M['free'], 't1': make}], floor=fl,
                 calm=[self.calm(keep, w(wing) - 0.2, cc(rel) + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the return pass was caught: now the ball screen, closer, until the basket')

    # ---- 4 the replay from above: the decisive seconds again, the pocket, follow the middle; frozen on the decision, the other outlet, the question
    def replay(self):
        b, c, d, M = self.b, self.c, self.d('replay'), self.M
        R = self.S['time']['replay']
        f, v, p0 = self.decision, R.get('speed', 0.75), R['from']
        L = (f - p0) / v
        K = self.seg([[0, p0], [L - 0.08, f - 0.08 * v], [L, f], [d, f]])      # one speed, then the picture stops at once on the decision (no slowing down before it)
        self.replay_K = K
        cc = lambda t: clip_at(K, t)
        fr = freeze(K)
        assert fr, 'replay: no still picture on the decision'
        self.replay_freeze = fr
        g0, g1 = cc(R.get('gap_from', M['contact.gs'])), cc(R.get('gap_to', M['free'] + 0.5))
        o = np.array(self.pos(c['ball'], f))
        q = np.array(self.pos(c['corner'], f))
        u = (q - o) / np.linalg.norm(q - o)
        stub = [round(float(x), 2) for x in o + u * R.get('alt_len', 2.2)]       # ONE short dashed line: where the other pass would go, not through the wing who stands in it
        v = np.array(self.pos(c['far'], f)) - o
        self.alt = {'to': c['corner'], 'stub': stub, 'wing_off_line_m': round(float(abs(u[0] * v[1] - u[1] * v[0])), 2), 'wing_along_m': round(float(u @ v), 2),
                    'corner_m': round(float(np.linalg.norm(q - o)), 2)}
        fl = [{'painter': 'zone', 'args': {'poly': [c['top'], c['far'], c['middle']], 'color': GOLD, 'fill': 0.13, 'width': 0.035}, 'clip': [round(g0, 3), round(g1, 3)], 'in': 0.35, 'out': 0.3, 'beat': 'gap'},
              {**self.ring([c['middle']], 'defender', g1 - 0.1, fr[0] + 0.12, 0.3, 0.2), 'beat': 'follow'},
              {'painter': 'bodyRoute', 'args': {'id': c['middle'], 'from': self.S.get('drop_from', 6.9), 'to': f, 'color': ICE, 'k': 0.7, 'tail': 2.5}, 'clip': [round(g1 - 0.1, 3), round(fr[0] + 0.12, 3)], 'in': 0.3, 'out': 0.2, 'beat': 'follow'},
              {**self.line(c['ball'], stub, fr[0] + 0.1, d, WHITE, 0.05, dash=DASH, draw=0.45), 'beat': 'alt'},
              {**self.ring([c['corner']], 'attacker', fr[0] + 0.3, d, 0.3, 0.0), 'beat': 'alt'}]
        self.add('replay', K, T.moves(self.ABOVE, [], d, push=0.0015), 'tacticalV21', 'aerial',
                 'the replay from above, same side: the screen, the pocket between the top, the wing and the middle, the middle followed; frozen on the decision with ONE short dashed line toward the corner and the question (not spoken)',
                 [{'ids': [c['ball'], c['top'], c['far'], c['middle']], 't0': R['from'], 't1': f}], floor=fl, look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the replay, marked REPLAY, ends frozen on the decision')

    # ---- words over the picture
    def layers(self):
        t, S, M = self.t, self.S, self.M
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, at=None: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': at or [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.9, **k}
        sk, kk = self.shots[self.at['setup']]['time'], self.key_K
        film = lambda k, K, p: t(k) + clip_at(K, p)
        rel = self.b.shot['t0']
        ask0 = t('replay') + self.replay_freeze[0] + S.get('ask_after', 0.15)
        L = [H(Ti['shift'], film('setup', sk, M['entry.release']) + 0.02, film('setup', sk, M['gs.set']) - 0.06, A(size=80, min=54)),
             H(Ti['screen'], self.w(self.find('Two')) - 0.05, self.w(self.find('One turns')) - 0.12, A(size=80, min=54)),
             H(Ti['pullup'], self.w(self.find('for a pull-up.')) - 0.05, film('key', kk, self.b.make) + 0.1, A(size=84, min=56)),
             {'type': 'replay', 't0': round(t('replay') + 0.1, 3), 't1': round(t('replay') + self.replay_freeze[0] - 0.12, 3), 'args': {'label': 'REPLAY'}},
             H(Ti['ask'], ask0, t('last'), {'size': 100, 'min': 60, 'prefer': 'top', 'align': ['center', 'left'], 'min_dur': 2.45, 'pad': 10})]
        e = S['end']
        L.append({'type': 'mark', 't0': round(ask0 + e.get('after', 0.3), 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
        cues = []
        for i0, i1, text in S['subs']:
            cues.append({'t0': round(self.w(i0) - 0.05, 3), 't1': round(self.we(i1) + 0.15, 3), 'text': text})
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(t('last'), 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        self.hook(), self.setup(), self.key(), self.replay()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M, S = [], self.b, self.M, self.S
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        sk, kk = self.shots[self.at['setup']]['time'], self.shots[self.at['key']]['time']
        if abs(kk[0][1] - sk[-1][1]) > 1e-3:                                          # ONE play clock
            out.append(f'key: play time jumps from {sk[-1][1]:.3f} to {kk[0][1]:.3f} over the cut')
        for k in CLOCKED:
            K = self.shots[self.at[k]]['time']
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
        near = lambda what, p, word, lo=-0.25, hi=0.25: out.append(f'{what}: {p:.2f} s, the voice says "{word}" at {self.w(self.find(word)):.2f} s') if not lo <= p - self.w(self.find(word)) <= hi else None
        near('the entry pass leaves the hands', film('setup', M['entry.release']), 'left')
        near('the return pass leaves the hands', film('setup', M['ret.release']), 'return')
        c0 = film('key', M['contact.gs'])
        dfd = self.find('defender.')
        if not self.w(dfd) - 0.2 <= c0 <= self.we(dfd) + 0.1:
            out.append(f'key: the screen hits at {c0:.2f} s, "defender." is {self.w(dfd):.2f}-{self.we(dfd):.2f} s')
        fr = film('key', M['free'])
        if not self.w(self.find('One turns')) - 0.3 <= fr <= self.we(self.find('turns')) + 0.1:
            out.append(f'key: the ball handler is free of the screen at {fr:.2f} s, not on "One turns"')
        a, z = film('key', S.get('drop_from', 6.9) + 0.35), film('key', S.get('drop_to', 7.6))
        m0, m1 = self.w(self.find('the middle')), self.we(self.find('drops,'))
        if not (m0 - 0.6 <= a <= m1 and m0 <= z <= m1 + 0.4):
            out.append(f'key: the middle drops {a:.2f}-{z:.2f} s, the voice says it {m0:.2f}-{m1:.2f} s')
        near('the pull-up leaves the hands', film('key', b.shot['t0']), 'pull-up.', -0.2, 0.2)
        if clip_at(kk, b.make) > self.d('key') - 0.3:
            out.append('key: the shot ends before the net has moved')
        for k, marks in (('setup', [('entry.release', 'entry.catch'), ('ret.release', 'ret.catch')]), ('key', [(b.shot['t0'], b.make)])):   # passes and the shot at real speed
            K = self.shots[self.at[k]]['time']
            for p0, p1 in marks:
                p0, p1 = (M[p0] if isinstance(p0, str) else p0), (M[p1] if isinstance(p1, str) else p1)
                v = rates(K, clip_at(K, p0), clip_at(K, p1))
                if v.min() < 0.95 or v.max() > 1.08:
                    out.append(f'{k}: the ball {p0:.2f}-{p1:.2f} does not fly at real speed ({v.min():.2f}-{v.max():.2f} x)')
        for k in ('hook', 'setup', 'key', 'replay'):
            K = self.shots[self.at[k]]['time']
            fz = freeze(K)
            v = rates(K)
            c = np.arange(K[0][0], K[-1][0], 1 / 240)[:len(v)]
            live = v[[not (fz and fz[0] - 0.35 <= x <= fz[1] + 0.35) for x in c]]
            if len(live) and live.min() < 0.25:
                out.append(f'{k}: slow motion {live.min():.2f} x under 0.25 x')
            if v.max() > 1.15:
                out.append(f'{k}: time runs {v.max():.2f} x faster than real')
        fz = self.key_freeze[1] - self.key_freeze[0]
        if not 0.7 <= fz <= 1.8:
            out.append(f'key: the pause on the decision lasts {fz:.2f} s (a short pause: 0.7-1.8 s)')
        ask = [x for x in self.layers() if x['type'] == 'headline'][-1]
        if ask['t1'] - ask['t0'] < 2.45:
            out.append(f"the question stands {ask['t1'] - ask['t0']:.2f} s (it needs 2.45 s to be read, the brief 1.6 s)")
        if self.w(0) > 0.12:
            out.append(f'the first word comes at {self.w(0):.2f} s (brief: before 0.12 s)')
        total = self.cut['last'] / FPS
        if not 21 <= total <= 27:
            out.append(f'the reel lasts {total:.2f} s (brief: 21-27 s)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        out += [f"subtitle with {len(q['text'].split())} words (brief: 3-6): {q['text']!r}" for q in self.cues if not 3 <= len(q['text'].split()) <= 6]
        out += [f"subtitle with more than two lines: {q['text']!r}" for q in self.cues if q['text'].count('\n') > 1]
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]

    def moments(self):
        """film seconds of what the sound and the QC need"""
        M, b = self.M, self.b
        film = lambda k, p: round(self.t(k) + clip_at(self.shots[self.at[k]]['time'], p), 3)
        return {'hook_contact': film('hook', M['contact.gs']), 'setup': self.t('setup'), 'entry_release': film('setup', M['entry.release']), 'entry_catch': film('setup', M['entry.catch']),
                'screen_set': film('setup', M['gs.set']), 'return_release': film('setup', M['ret.release']), 'return_catch': film('setup', M['ret.catch']), 'key': self.t('key'),
                'contact': film('key', M['contact.gs']), 'free': film('key', M['free']), 'freeze': [round(self.t('key') + x, 3) for x in self.key_freeze],
                'release': film('key', b.shot['t0']), 'net': film('key', b.make), 'replay': self.t('replay'), 'replay_freeze': round(self.t('replay') + self.replay_freeze[0], 3),
                'end': round(self.cut['last'] / FPS, 3)}

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M, f = self.b, self.c, self.M, self.decision
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        rel = b.shot['t0']
        return {'decision_play_s': f, 'middle_to_ball_at_decision_m': dist(c['middle'], c['ball'], f), 'wing_to_ball_at_decision_m': dist(c['far'], c['ball'], f),
                'top_to_ball_at_decision_m': dist(c['top'], c['ball'], f), 'middle_to_ball_at_release_m': dist(c['middle'], c['ball'], rel),
                'nearest_defender_at_release_m': round(min(math.dist(b.at(x, rel)[:2], b.at(c['ball'], rel)[:2]) for x in ALL if x[0] == 'X'), 2),
                'shot_to_rim_m': round(math.dist(b.at(c['ball'], rel)[:2], T.HOOP[:2]), 2), 'alternative': getattr(self, 'alt', None)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zoneball.json')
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
    print('\n'.join('CHECK ' + x for x in bad) or 'CHECK nothing found')
    print('FACTS', json.dumps(r.facts()))
    print('TIMELINE', json.dumps(r.timeline()))
    print('MOMENTS', json.dumps(r.moments()))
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
