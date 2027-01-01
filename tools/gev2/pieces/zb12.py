#!/usr/bin/env python3
"""ZONE BUSTERS 12 · CORNER OVERLOAD 32 vs the 3-2 zone (owner brief 1 Jan 2027, prompt E2A_ZB_12_Corner_Overload_32.txt). One play, one voice take, Graphics Engine V3.

    python3 tools/gev2/pieces/zb12.py tools/gev2/pieces/stories/zb12-corner-overload.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

Play tools/gev2/tactics/scenarios/zb12/gev2-zb12.json (opt-in 3-2 zone `zone32co` of defense.py): 1 swings to 2, 2 finds the corner, X5 (low, ball side) closes out, X4 (low, weak side)
slides across and runs into 4's screen, 5 cuts under the rim to the right block, 3 feeds him, lay-up. The possession ends once; the replay stops before its basket.
SHOTS   hook       1.6 s, real time: the early screen on the weak-side low man, cut on the contact (before the outcome), no title; the first word at 0.12 s
        formation  elevated, ten men, real time; a faint "3-2" written on the floor goes with the first pass (the movement starts during the hook line)
        low        the two low defenders (rings, TWO LOW DEFENDERS), the corner pass in real time: it lands on "out"
        screen     slow (>= 0.25 x): X5 closes out, X4 slides across (his way drawn hollow) into 4; the picture STOPS at his decision (bar of the screen, SCREEN THE HELP,
                   then the free floor at the block) while "Four is already there with a screen" is said; then the contact
        finish     5 under the rim, slow; the feed leaves on "corner", catch, lay-up and net in REAL time (FINISH)
        replay     from above, the same side, half speed, REPLAY: the two low men first, the bar of the screen, then at the decision frame ONE dashed line: the skip to 1 (X1 dropped)
        last       the question on the picture, which runs slowly into the first picture of the hook (same camera, same play second): loop
RULES   one forward play clock from formation to finish; passes, the lay-up and the ball in the air at real speed; slow motion never under 0.25 x; one freeze in the action; never more
        than two graphics at once (titles count); whole line = run, dashes = passes only, bar = screen; titles placed by placement.py; basket up, every camera on the same side of the court (yaw 4-24, offence's right: the corner side).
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
from gev2.pieces.tactical21 import clip_at, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'formation', 'low', 'screen', 'finish', 'replay', 'last']
CLOCKED = ('formation', 'low', 'screen', 'finish')
WHITE, GOLD, ICE = '#FFFFFF', '#C9A24D', '#8FD3FF'
SAFE = (0.05, 0.15, 0.2, 0.3)               # left, right (15 % kept free for the apps' buttons), top (titles), bottom (subtitles) of the picture
HOOK_SAFE = (0.06, 0.15, 0.33, 0.36)        # the last picture carries the question above the players and the mark under them: the hook shares its camera
CAST = {'swing': 'O1', 'wing': 'O2', 'corner': 'O3', 'screener': 'O4', 'cutter': 'O5', 'top': 'X1', 'weak_low': 'X4', 'ball_low': 'X5'}
LEAD_OUT, LEAD_IN = 0.05, 0.08               # play seconds of real time kept after the corner catch and before the feed leaves the hands


def rail(cam, d, z0, z1):
    """a still camera that only comes nearer: log-distance z0 -> z1 over d seconds (added to the one of cam), one key per frame"""
    v, K = T.vec(cam), []
    n = int(round(d * FPS))
    for i in range(n + 1):
        w = v.copy()
        w[3] += z0 + (z1 - z0) * i / n
        K.append({'at': round(i / FPS, 4), 'rig': T.rig(w), 'ease': 'linear'})
    return K


def lerp(G, x):
    return float(np.interp(x, [g[0] for g in G], [g[1] for g in G]))


def ramp_keys(p_a, segs, step=1 / 60):
    """dense time keys (one every `step` clip s) for a run of speeds joined by smoothstep ramps. The renderer's monotone cubic overshoots through sparse keys
    next to a change of speed (it ran 1.17 x just before the feed and 1.11 x after the corner catch); through these keys it follows the run.
    segs = [(clip seconds, v0, v1)]: the speed goes from v0 to v1 along the segment (v0 == v1: constant)"""
    S = lambda u: u ** 3 - u ** 4 / 2                                          # integral of the smoothstep 3u^2 - 2u^3
    keys, t, p = [[0.0, round(p_a, 6)]], 0.0, p_a
    for dur, v0, v1 in segs:
        n = max(1, int(round(dur / step)))
        for j in range(1, n + 1):
            u0, u1 = (j - 1) / n, j / n
            p += dur * (v0 * (u1 - u0) + (v1 - v0) * (S(u1) - S(u0)))
            t += dur / n
            keys.append([round(t, 5), round(p, 6)])
    return keys


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        self.order = ORDER + ['end']
        assert list(self.cut) == self.order, f'the table `cut` needs these shots in this order: {self.order}'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        self.clock()
        b, c, M, C = self.b, self.c, self.M, S['cams']
        fit = lambda ids, times, cam, safe=SAFE, rest=0.2, ball=False, extra=(): T.fit(b.crowd(ids, times, rim=True, ball=ball, extra=extra), cam[0], cam[1], cam[2], safe, rest=rest)
        span = lambda k, n=5: [round(x, 3) for x in np.linspace(self.p0(k), self.p1(k), n)]
        h0, lt = S.get('hook_from', 3.6), self.S.get('last_speed', 0.27) * self.d('last')
        room = [[S['room_at'][0] + dx, S['room_at'][1] + dy, 0.0] for dx, dy in ((-0.9, 0), (0.9, 0), (0, -0.7), (0, 0.9))]       # the free floor has to be in the picture
        self.HOOK = fit([c['screener'], c['cutter'], c['weak_low']], [h0 - lt, h0 - lt / 2, h0, h0 + 0.4, h0 + 0.8, h0 + 1.2, h0 + 1.6], C['hook'], HOOK_SAFE, 0.45)      # tight: the screen is the hook
        self.MAIN = fit(ALL, span('formation'), C['main'], rest=0.15)
        self.LOW = fit([c['wing'], c['corner'], c['screener'], 'X3', c['weak_low'], c['ball_low']], span('low'), C['low'], ball=True)
        self.SCREEN = fit([c['screener'], c['cutter'], c['weak_low']], span('screen'), C['screen'], extra=room)                                    # tight on X4, 4 and 5
        self.FINISH = fit([c['corner'], c['screener'], c['cutter'], c['weak_low']], span('finish') + [b.make], C['finish'], ball=True)
        p0, p1 = self.replay_knots()[0][0][1], self.replay_to()
        self.REPLAY = fit([c['swing'], c['corner'], c['screener'], c['cutter'], c['top'], c['weak_low'], c['ball_low']], [round(x, 3) for x in np.linspace(p0, p1, 5)], C['replay'], rest=0.25)

    # ---- the one play clock of the action (film seconds -> play seconds), anchored on the words of the take
    def clock(self):
        s, M, b, S = self.say, self.M, self.b, self.S
        A = self.A = {}
        A['corner.catch'] = s('out,')                                                    # the ball reaches the corner on "out"; X5 leaves on "close"
        A['corner.release'] = A['corner.catch'] - (M['corner.catch'] - M['corner.release'])
        A['freeze'] = s('Four') + S.get('freeze_at', 0.05)                               # the picture stops while "Four is already there with a screen" is said (early enough that
                                                                                         # the cut at the restart stays 0.12 s before the contact: cam/rules.ts badCut)
        A['feed.release'] = s('corner', a=12.0) + S.get('feed_late', 0.0)                # the feed leaves the hands on "corner"
        F = S.get('freeze', 2.0)
        f0, q0 = A['corner.catch'] + LEAD_OUT, M['corner.catch'] + LEAD_OUT
        f1, q1 = A['feed.release'] - LEAD_IN, M['feed.release'] - LEAD_IN
        self.v = (q1 - q0) / (f1 - f0 - F)                                               # ONE slow-motion speed on both sides of the freeze
        self.pf = q0 + (A['freeze'] - f0) * self.v
        A['resume'] = A['freeze'] + F
        A['make'] = A['feed.release'] + (b.make - M['feed.release'])
        t_form, t_low, t_end = self.t('formation'), self.t('low'), self.t('replay')
        p_low = t_low - t_form                                                           # the formation runs in real time from the first second of the play
        cr = A['corner.release']
        fc = A['feed.release'] + (M['feed.catch'] - M['feed.release'])
        G = [(t_form, 0.0), (t_low, p_low), (cr - 0.15, M['corner.release'] - 0.15), (cr, M['corner.release']), (A['corner.catch'], M['corner.catch']), (f0, q0),
             (A['freeze'], self.pf), (A['resume'], self.pf + 0.003), (f1, q1), (A['feed.release'], M['feed.release']), (fc, M['feed.catch']), (A['make'], b.make), (A['make'] + 0.2, b.make + 0.2)]
        G.append((t_end, min(b.make + 0.2 + (t_end - A['make'] - 0.2) * 0.6, b.play['duration'] - 0.05)))     # after the net the picture breathes at 0.6 x (knots inside the real time keep the renderer's curve at 1 x)
        assert all(y1 >= y0 and x1 > x0 for (x0, y0), (x1, y1) in zip(G, G[1:])), G
        self.G = G

    def slice(self, k):
        """the part of the play clock that shot k shows, in clip seconds"""
        a, z = self.t(k), self.t(k) + self.d(k)
        P = [(a, lerp(self.G, a))] + [g for g in self.G if a + 1e-4 < g[0] < z - 1e-4] + [(z, lerp(self.G, z))]
        return [[round(x - a, 4), round(y, 4)] for x, y in P]

    def smooth(self, k):
        """time keys of shot k ('low', 'finish') that meet the anchors of the play clock exactly, with smooth ramps in and out of real time (story `ramps`):
        low     slow -> ramp -> real time from `low_gap` s before the corner pass leaves until its catch -> ramp of `low_out` s -> the slow motion of the screen shot
        finish  slow (the restart) -> ramp of `finish_in` s that reaches real time as the feed leaves -> real time through the catch, the lay-up and the net
                -> `make_hold` s later a ramp of `make_out` s into the breath after the net"""
        R = {'low_in': 0.3, 'low_gap': 0.1, 'low_out': 0.1, 'finish_in': 0.18, 'finish_gap': 0.0, 'make_hold': 0.1, 'make_out': 0.2, **self.S.get('ramps', {})}
        a, d, A, M = self.t(k), self.d(k), self.A, self.M
        pa, pe = lerp(self.G, a), lerp(self.G, a + d)
        if k == 'low':
            tr, pr = A['corner.release'] - a, M['corner.release']
            tc, pc = A['corner.catch'] - a, M['corner.catch']
            g, r1, r2 = R['low_gap'], R['low_in'], R['low_out']
            s1 = tr - g - r1
            v1 = (pr - pa - r1 / 2 - g) / (s1 + r1 / 2)
            v2 = (pe - pc - r2 / 2) / (d - tc - r2 / 2)
            segs = [(s1, v1, v1), (r1, v1, 1.0), (g + tc - tr, 1.0, 1.0), (r2, 1.0, v2), (d - tc - r2, v2, v2)]
        elif k == 'finish':
            tr, pr = A['feed.release'] - a, M['feed.release']
            tm, pm = A['make'] - a, self.b.make
            g, r1, h, r3 = R['finish_gap'], R['finish_in'], R['make_hold'], R['make_out']
            s1 = tr - g - r1
            v1 = (pr - pa - r1 / 2 - g) / (s1 + r1 / 2)
            v3 = (pe - (pm + h) - r3 / 2) / (d - tm - h - r3 / 2)
            segs = [(s1, v1, v1), (r1, v1, 1.0), (g + tm + h - tr, 1.0, 1.0), (r3, 1.0, v3), (d - tm - h - r3, v3, v3)]
        else:
            return self.slice(k)
        assert all(x[0] > 0 for x in segs) and min(v for x in segs for v in x[1:]) >= 0.2, (k, segs)
        K = ramp_keys(pa, segs)
        assert abs(K[-1][0] - d) < 2e-3 and abs(K[-1][1] - pe) < 2e-3, (k, K[-1], d, pe)
        K[-1] = [round(d, 4), round(pe, 4)]
        self.ramps = {**getattr(self, 'ramps', {}), k: [[round(x[0], 3), round(x[1], 3), round(x[2], 3)] for x in segs]}
        return K

    def p0(self, k):
        return lerp(self.G, self.t(k)) if k in CLOCKED else None

    def p1(self, k):
        return lerp(self.G, self.t(k) + self.d(k)) if k in CLOCKED else None

    def replay_knots(self):
        """the time map of the replay: cruise under half speed, a short slow approach, the hold at the decision frame (pd), then on at `replay_after` until the shot's end.
        The renderer's cubic overshoots next to a hold: with these knots the replay never runs faster than ~0.49 x (lint: half speed)"""
        S, M, D = self.S, self.M, self.d('replay')
        p0, sp, hold = S.get('replay_from', 4.6), S.get('replay_speed', 0.45), S.get('replay_hold', 0.65)
        ease, es, after = S.get('replay_ease', 0.3), S.get('replay_ease_speed', 0.25), S.get('replay_after', 0.3)
        pd = round(M['feed.release'] - 0.12, 4)
        a = (pd - p0 - ease * es) / sp
        h0 = a + ease
        return [[0, p0], [a, pd - ease * es], [h0, pd], [h0 + hold, pd + 0.003], [D, pd + 0.003 + (D - h0 - hold) * after]], pd, h0, hold

    def replay_to(self):
        return self.replay_knots()[0][-1][1]

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def within(self, k):
        """film second -> clip second of shot k"""
        return lambda f: f - self.t(k)

    # ---- 1 the hook: the early screen on the weak-side low man, real time, cut on the contact
    def hook(self):
        c, d = self.c, self.d('hook')
        h0 = self.S.get('hook_from', 3.6)
        K = self.seg([[0, h0], [d, h0 + d]])
        assert K[-1][1] < self.M['feed.release'] - 0.2, 'hook: it would show the feed (the outcome)'
        self.add('hook', K, rail(self.HOOK, d, 0.03, -0.02), 'socialV21', 'hero',
                 'in motion from the first frame: 4 leaves the post for the middle as 2 throws to the corner, X5 runs out, X4 slides across into 4; cut on the contact, before the outcome (no clock: it is the future)',
                 [{'ids': [c['screener'], c['weak_low']], 't0': K[0][1], 't1': K[-1][1]}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation from above, ten men, real time; the faint 3-2 goes with the first pass
    def formation(self):
        M, d = self.M, self.d('formation')
        K = self.slice('formation')
        cc = lambda t: clip_at(K, t)
        z = self.S['zone_word']
        fl = [{'painter': 'floorWord', 'args': {'at': z['at'], 'text': z['text'], 'size': z.get('size', 1.0), 'color': z.get('color', WHITE)}, 'clip': [0.12, round(cc(M['swing.release']) + 0.08, 3)], 'in': 0.45, 'out': 0.4, 'beat': 'zone'},
              self.line('O1', self.pos('O2', M['swing.catch']), cc(M['swing.release']) - 0.05, min(d, cc(M['swing.catch']) + 0.3), WHITE, 0.045, dash=[0.26, 0.2], draw=0.3)]
        self.add('formation', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'the 3-2 and the five attackers from above; the first pass starts during the hook line',
                 [{'ids': ALL, 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='after the hook (the future): the play from its first second, under the main camera')

    # ---- 3 the two low defenders; the corner pass in real time, it lands on "out"
    def low(self):
        c, M, d = self.c, self.M, self.d('low')
        w = self.within('low')
        K = self.smooth('low')
        cc = lambda t: clip_at(K, t)
        fl = [self.ring([c['weak_low'], c['ball_low']], 'defender', max(0.0, w(self.say('two')) - 0.04), d, 0.3, 0.0),
              self.line(c['wing'], self.pos(c['corner'], M['corner.catch']), cc(M['corner.release']) - 0.05, min(d, cc(M['corner.catch']) + 0.2), WHITE, 0.045, dash=[0.26, 0.2], draw=0.3)]
        self.add('low', K, T.moves(self.LOW, [], d, push=0.004), 'tacticalV21', 'tactical', 'closer on the right side: the two low defenders lit, 2 dribbles to the wing and throws to the corner in real time',
                 [{'ids': [c['wing'], c['corner'], c['weak_low'], c['ball_low']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the play goes on (the hook showed these seconds as a teaser)')

    # ---- 4 slow: X5 closes out, X4 slides across into 4; the picture stops at his decision, the bar of the screen, then the free floor at the block
    def screen(self):
        c, M, A, d = self.c, self.M, self.A, self.d('screen')
        w = self.within('screen')
        K = self.slice('screen')
        fz, rs = w(A['freeze']), w(A['resume'])
        go = w(self.say('the', a=6.9))                                                   # "The other wants to slide across"
        title_off = self.say('with') + 0.02
        fl = [self.ring([c['weak_low']], 'defender', 0.0, fz - 0.22, 0.0, 0.2),
              {'painter': 'ghostRoute', 'args': {'id': c['weak_low'], 'from': round(play_at(K, max(0.0, go - 0.3)), 3), 'to': M['contact.pin'], 'color': ICE, 'k': 0.75}, 'clip': [round(go - 0.05, 3), round(fz - 0.22, 3)], 'in': 0.35, 'out': 0.2},
              {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['weak_low'], 't': M['contact.pin'], 'clock': 'clip', 'held': 99}, 'clip': [round(fz - 0.03, 3), round(d, 3)], 'in': 0.05, 'out': 0.25},
              {'painter': 'room', 'args': {'at': self.S['room_at'], 'max': 2.0}, 'clip': [round(w(title_off) + 0.03, 3), round(d, 3)], 'in': 0.35, 'out': 0.0, 'beat': 'space'}]
        self.add('screen', K, T.moves(self.SCREEN, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'slow: X5 closes out to the corner, X4 slides across; 4 is already planted in his way; the picture stops at X4\'s decision with the bar of the screen and the free floor at the block, then the contact',
                 [{'ids': [c['screener'], c['weak_low'], c['cutter']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['screener'], c['weak_low'], c['cutter'], c['corner']], fz - 0.3, min(rs + 0.6, d), 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same seconds the hook teased, now slow and explained')

    # ---- 5 the cut under the rim (slow), then the feed, the catch, the lay-up and the net in real time
    def finish(self):
        c, M, A, d, S = self.c, self.M, self.A, self.d('finish'), self.S
        w = self.within('finish')
        K = self.smooth('finish')
        cc = lambda t: clip_at(K, t)
        fr, fc = cc(M['feed.release']), cc(M['feed.catch'])
        hit = cc(M['contact.pin'] + S.get('finish_bar_held', 0.25))
        fl = [# the shot opens as the picture runs again: X4 runs into 4 here (never a cut inside the contact). The bar of the freeze goes on through the cut at full length (clip clock,
              # delay -0.2 = already drawn; it stands at the place of the hit in both shots), stays through the contact and goes before the feed line: no off-and-on across the cut
              {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['weak_low'], 't': M['contact.pin'], 'clock': 'clip', 'held': 99, 'delay': -0.2}, 'clip': [0.0, round(min(hit + 0.2, fr - 0.1), 3)], 'in': 0.0, 'out': 0.25, 'beat': 'screen'},
              # the cut of 5 as a continuous arrow (brief: continuous = cut, dashed = pass, bar = screen), written by his body from the start of the cut, gone after the catch
              {'painter': 'bodyRoute', 'args': {'id': c['cutter'], 'from': M['cut.start'], 'to': M['feed.catch']}, 'clip': [0.0, round(fc + 0.2, 3)], 'in': 0.2, 'out': 0.2, 'beat': 'cut'},
              self.line(c['corner'], self.pos(c['cutter'], M['feed.catch']), fr - 0.05, fc + 0.25, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3)]
        self.add('finish', K, T.moves(self.FINISH, [], d, push=0.004), 'tacticalV21', 'tactical', 'the picture runs again in a wider angle: X4 runs into the screen, 5 comes out under the rim into the free floor; the feed, the catch on the move, the lay-up and the net in real time',
                 [{'ids': [c['corner'], c['cutter']], 't0': K[0][1], 't1': M['feed.catch']}, {'ids': [c['cutter']], 't0': M['feed.catch'], 't1': self.b.make}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the play goes on after the stop: the cut and the finish')

    # ---- 6 the replay from above, same side, half speed: the low men, the screen, at the decision ONE dashed line to the alternative (the skip to 1)
    def replay(self):
        c, M, S, d = self.c, self.M, self.S, self.d('replay')
        K0, pd, h0, hold = self.replay_knots()                                            # pd = the decision frame: 5 is coming free, X1 has dropped
        p0 = K0[0][1]
        K = self.seg(K0)
        cc = lambda t: clip_at(K, t)
        self.alt = {'at': pd, 'open_m': round(min(math.dist(self.b.at('O1', pd)[:2], self.b.at(x, pd)[:2]) for x in ALL if x[0] == 'X'), 2)}
        fl = [self.ring([c['weak_low'], c['ball_low']], 'defender', 0.08, min(cc(M['contact.pin']) - 0.2, h0 - 0.3), 0.25, 0.2),
              {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['weak_low'], 't': M['contact.pin'], 'held': 0.5}, 'clip': [round(cc(M['contact.pin']) - 0.12, 3), round(h0 - 0.08, 3)], 'in': 0.05, 'out': 0.15},
              self.line(c['corner'], self.pos(c['swing'], pd), h0 - 0.02, h0 + hold + 0.15, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3)]
        self.add('replay', K, T.moves(self.REPLAY, [], d, push=0.002), 'tacticalV21', 'aerial',
                 'REPLAY from above, the same side, half speed: the two low men, the screen stops the help; at the decision frame one dashed line: X1 dropped, the skip to 1 is there too',
                 [{'ids': [c['corner'], c['screener'], c['cutter'], c['weak_low'], c['top'], c['swing']], 't0': p0, 't1': K[-1][1]}], floor=fl, look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the replay, marked REPLAY, stops before the basket: the possession ends once')

    # ---- 7 the question over the picture that runs into the first picture of the hook
    def last(self):
        d, h0 = self.d('last'), self.S.get('hook_from', 3.6)
        K = self.seg([[0, h0 - d * self.S.get('last_speed', 0.27)], [d, h0]])
        self.add('last', K, rail(self.HOOK, d, 0.12, 0.03), 'socialV21', 'hero', 'the question, not spoken, over the picture that runs into the first frame of the hook: the loop',
                 [], judge=False, allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'], again='the loop: the last picture runs slowly into the first one')

    # ---- words over the picture
    def layers(self):
        t, s, S, A = self.t, self.say, self.S, self.A
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        a = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, 'size': 66, 'min': 46, **k}
        L = [H(Ti['low'], max(s('two') - 0.05, t('low') + 0.02), s('One') - 0.04, a()),
             H(Ti['screen'], A['freeze'] - 0.18, s('with') + 0.02, a()),                  # in as the ring and the ghost route of X4 leave (reading time 1.39 s)
             H(Ti['finish'], self.film('finish', self.M['feed.catch']) + 0.3, t('replay') - 0.1, a(size=72))]       # after the cut arrow and the feed line: one idea at a time
        L.append({'type': 'replay', 't0': round(t('replay') + 0.1, 3), 't1': round(t('last') - 0.12, 3), 'args': {'label': 'REPLAY', 'speed': False}})             # no speed readout: the replay holds the decision frame (it would read x0.0)
        L.append({'type': 'statement', 't0': round(t('last') + 0.1, 3), 't1': round(t('end'), 3), 'args': {'lines': S['question'], 'at': [0, 0.12, 0.24], 'size': S.get('question_size', 104), 'y': S.get('question_y', 0.12), 'align': 'center', 'rule': False}})   # ends above the backboard of the loop camera
        e = S['end']
        L.append({'type': 'mark', 't0': round(e['mark'], 3), 't1': round(t('end'), 3), 'args': e.get('mark_args', {})})
        cues, q = [], 0.0
        for first, last, text in S['subs']:
            x = s(first, a=q)
            y = s(first, last, a=q)
            cues.append({'t0': round(x - 0.05, 3), 't1': round(y + 0.15, 3), 'text': text})
            q = y - 0.01
        for p, r in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], r['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(t('end'), 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        for k in ORDER:
            getattr(self, k)()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['end'], (got, self.cut['end'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    # ---- what the brief asks, measured on this edit
    def film(self, k, p):
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    def speed(self, k, p0, p1):
        """slowest and fastest play speed (play s per film s) of shot k while the play goes from p0 to p1, on the curve of the renderer"""
        K = self.shots[self.at[k]]['time']
        a, z = clip_at(K, p0), clip_at(K, p1)
        c = np.linspace(a, z, max(3, int((z - a) * FPS) + 1))
        v = np.diff([play_at(K, x) for x in c]) / np.diff(c)
        return float(v.min()), float(v.max())

    def check(self):
        out, b, M, A, s = [], self.b, self.M, self.A, self.say
        last = None
        for k in CLOCKED:                                                                  # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        real = [('formation', M['swing.release'], M['swing.catch'], 'the swing pass'), ('low', M['corner.release'], M['corner.catch'], 'the corner pass'),
                ('finish', M['feed.release'], M['feed.catch'], 'the feed'), ('finish', M['finish.release'], b.make, 'the lay-up'), ('hook', M['corner.release'], M['corner.catch'], 'the corner pass in the hook')]
        for k, p0, p1, what in real:                                                       # passes and the shot at real speed
            lo, hi = self.speed(k, p0, p1)
            if lo < 0.94 or hi > 1.06:
                out.append(f'{k}: {what} runs at {lo:.2f}-{hi:.2f} x, not real time')
        for k in ('hook', 'formation', 'low', 'screen', 'finish', 'replay', 'last'):       # per frame on the renderer's curve: never faster than real (no overshoot)
            K = self.shots[self.at[k]]['time']
            c = np.arange(0, self.d(k) + 1e-9, 1 / FPS)
            v = np.diff([play_at(K, x) for x in c]) * FPS
            if v.max() > 1.03:
                out.append(f'{k}: the picture runs {v.max():.2f} x at {self.t(k) + c[int(v.argmax())]:.2f} s (faster than real)')
        for k in ('low', 'screen', 'finish', 'replay', 'last'):                            # slow motion never under 0.25 x, never faster than real
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.245:                                                      # (dense keys of a ramp carry a little rounding)
                    out.append(f'{k}: slow motion {v:.3f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.01:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        rp = self.shots[self.at['replay']]['time']
        if any((y1 - y0) / max(1e-6, x1 - x0) > 0.5 + 1e-3 for (x0, y0), (x1, y1) in zip(rp, rp[1:])):
            out.append('replay: faster than half speed')
        freezes = [(k, x0, x1) for k in ORDER if k != 'replay' for (x0, y0), (x1, y1) in zip(self.shots[self.at[k]]['time'], self.shots[self.at[k]]['time'][1:]) if (y1 - y0) / max(1e-6, x1 - x0) <= 0.02]
        if len(freezes) != 1:
            out.append(f'one picture stop in the action wanted, found {len(freezes)}: {freezes}')
        # the words and the actions
        if abs(self.film('low', M['corner.catch']) - s('out,')) > 0.15:
            out.append('low: the corner pass does not land on "out"')
        x5 = self.film('low', M.get('X5.closes', M['corner.release'] + 0.2))
        if not s('One') - 0.2 <= x5 <= s('out,', 'out,'):
            out.append(f'low: X5 does not leave for the corner during "One has to close out" ({x5:.2f})')
        sl0, sl1 = s('slide'), s('slide', 'across.')
        if not (self.film('screen', self.pf) >= sl1 - 0.05 and self.t('screen') <= sl0):
            out.append('screen: X4\'s slide is not on screen while "slide across" is said')
        if not (A['freeze'] <= s('screen.') and A['resume'] >= s('screen.', 'screen.') - 0.05):
            out.append('screen: the picture does not stand still through "Four is already there with a screen"')
        if self.pf > M['contact.pin'] + 0.05:
            out.append(f'screen: the picture stops after the contact ({self.pf:.3f} > {M["contact.pin"]})')
        hit = next(k for k in ('screen', 'finish') if self.p0(k) <= M['contact.pin'] <= self.p1(k))   # the shot that shows X4 running into 4
        ct = self.film(hit, M['contact.pin'])
        if not A['resume'] <= ct <= s('cuts') + 0.1:
            out.append(f'screen: the contact ({ct:.2f}) is not between the stop and "cuts"')
        if abs(self.film('finish', M['feed.release']) - s('corner', a=12.0)) > 0.2:
            out.append('finish: the feed does not leave on "corner"')
        mk = self.film('finish', b.make)
        if not s('pass', a=13.5) <= mk <= s('rim', 'rim') + 0.1:
            out.append(f'finish: the ball goes in at {mk:.2f}, not on "pass to the rim"')
        if self.d('finish') - clip_at(self.shots[self.at['finish']]['time'], b.make) < 0.3:
            out.append('finish: the shot ends before the net has moved')
        if s('The') > 0.121:
            out.append('hook: the first word comes after 0.12 s')
        sw = self.film('formation', M['swing.release'])
        if not self.t('formation') < sw < s('side.', 'side.') + 0.2:
            out.append('formation: the movement does not start during the hook line')
        rp = self.shots[self.at['replay']]['time']
        if rp[-1][1] >= b.shot['t0']:
            out.append('replay: it shows the finish again (the possession ends once)')
        q = next(l for l in self.layers() if l['type'] == 'statement')
        if q['t1'] - q['t0'] < 1.6:
            out.append('last: the question stands less than 1.6 s')
        hk, ls = self.shots[self.at['hook']], self.shots[self.at['last']]
        if abs(hk['time'][0][1] - ls['time'][-1][1]) > 1e-3 or hk['camera'][0]['rig'] != ls['camera'][-1]['rig']:
            out.append('last: the last picture is not the first one (no loop)')
        tot = self.cut['end'] / FPS
        if not 21.0 <= tot <= 27.0:
            out.append(f'duration {tot:.2f} s outside 21-27 s')
        for p, r in zip(self.cues, self.cues[1:]):
            if r['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {r['t0']:.1f} s")
        for qq in self.cues:
            n = len(qq['text'].split())
            ls = qq['text'].split('\n')                                                        # brief: at most two lines of 3-6 words (read strictly: every line 3-6 words)
            if not 3 <= n <= 6 or len(ls) > 2 or max(map(len, ls)) > 32 or any(not 3 <= len(l.split()) <= 6 for l in ls):
                out.append(f"subtitle outside 3-6 words a line / 2 lines / 32 letters: {qq['text']!r}")
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        near = lambda i, t: round(min(math.dist(b.at(x, t)[:2], b.at(i, t)[:2]) for x in ALL if x[0] == 'X'), 2)
        return {'slow_motion_x': round(self.v, 3), 'picture_stops_at_play_s': round(self.pf, 3), 'X4_to_4_at_the_stop_m': dist('X4', 'O4', self.pf),
                'X5_to_3_at_corner_catch_m': dist('X5', 'O3', M['corner.catch']), 'nearest_defender_to_5_at_feed_catch_m': near('O5', M['feed.catch']),
                'X4_to_5_at_feed_catch_m': dist('X4', 'O5', M['feed.catch']), 'nearest_defender_to_1_at_decision_m': near('O1', M['feed.release'] - 0.12),
                'X1_drop_at_decision': [round(float(x), 2) for x in b.at('X1', M['feed.release'] - 0.12)[:2]], 'catch_to_rim_m': round(math.dist(b.at('O5', M['feed.catch'])[:2], T.HOOP[:2]), 2),
                'anchors_film_s': {k: round(v, 3) for k, v in self.A.items()}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zb12.json')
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
    print('\n'.join('CHECK ' + b for b in bad) or 'CHECK nothing found')
    print('FACTS', json.dumps(r.facts()))
    print('TIMELINE', json.dumps(r.timeline()))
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
