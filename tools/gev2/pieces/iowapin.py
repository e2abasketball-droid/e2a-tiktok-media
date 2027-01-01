#!/usr/bin/env python3
"""THE DOUBLE PIN REEL (E2A Zone Busters 03, "Iowa Double Pin vs 2-3", owner brief 1 Jan 2027): a shooter gets open against a zone without anybody screening HIS man.
One play (tools/gev2/tactics/scenarios/zb03/gev2-zb03.json: 1 -> 3, the 2-3 shifts left, 4 pins the top defender, 5 pins the bottom one, 3 skips over the top to 2, catch and shoot),
one Nathaniel take, Graphics Engine V3. Reusable for any skip against a zone that is won by screens on the help (the cast is in the story, the moments come from the play marks).

    python3 tools/gev2/pieces/iowapin.py tools/gev2/pieces/stories/zb03-iowa-double-pin.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/iowapin.py <story> --anim DIR --check

SHOTS   hook (in motion: 2 armed to shoot, both right-side defenders held; cut before the release) - setup (raised, all ten, the 2-3 drawn faint, rings on the two defenders
        on the right; the pass goes left, the zone shifts, the drawing fades at the pass) - pins (the right side only, twice as big: 4 pins the top defender on "pins", 5 the
        bottom one on "pins"; the picture stops a beat on the decision of the two pinned men, the free floor of 2 lit, the camera pulls back to show the ball) - finish (real speed: skip on "skip", catch, set, shot, net) - replay (from above, same
        side, slower: the two pins at different heights before the skip, X2 and X4 followed, frozen on the catch with ONE short dashed line = the other read: 5 seals inside)
        - close (the decision frame again with the question, time frozen while the camera goes down to the first camera of the hook; the skip leaves the hands: the loop).
CLOCK   one forward play clock in setup -> pins -> finish (the stadium clock only there); hook, replay and close show no clock.
RULES   gold = the attackers who matter and the screens, ice = defence; dashes = passes only; bars = screens; never more than two graphics at once (title + the thing it names
        share a beat); titles are `headline` layers placed by tools/gev2/pieces/placement.py (never over players, ball, rim or floor graphics).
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
ORDER = ['hook', 'setup', 'pins', 'finish', 'catch', 'replay', 'close', 'last']
CLOCKED = ('setup', 'pins', 'finish', 'catch')
WHITE, GOLD, ICE = '#FFFFFF', '#C9A24D', '#9FC3E6'
SAFE = (0.04, 0.15, 0.215, 0.30)          # left, right, top, bottom kept free: titles above, subtitles below, the apps' buttons on the right (brief: right 15 %)
CAST = {'point': 'O1', 'shooter': 'O2', 'passer': 'O3', 'top_pin': 'O4', 'low_pin': 'O5', 'top': 'X2', 'low': 'X4', 'ball_d': 'X1', 'wing_d': 'X3', 'mid': 'X5'}
STEP = 1 / 60                             # dense time keys: the renderer's curve (monotone cubic, vfx/time.ts playAt = tactical21.play_at) follows them


def keys_of(t, p, C):
    """dense keys (every STEP s and every anchor clip second C) of the play curve sampled on the fine grid t -> p"""
    K = sorted({round(c, 4) for c in C} | {round(k * STEP, 4) for k in range(int(C[-1] / STEP) + 1)})
    return [[c, round(float(np.interp(c, t, p)), 5)] for c in K if c <= C[-1] + 1e-9]


def speedmap(A, ramps=None, fine=1 / 1200):
    """[[clip s, play s]] anchors -> (dense keys, run speeds): the play runs at a TRUE constant speed between two anchors and changes speed only on a linear ramp
    ramps[j] = (a, z): from a s before anchor j to z s after it (z = 0: the ramp ends on the anchor, e.g. a brake into a freeze). Every anchor is met exactly
    (one linear system for the run speeds). Through a few sparse keys the renderer's cubic bulged: 0.78-1.23x in the pins and 1.32x coming out of the last
    freeze (LEEME_HILOS ZB-07 / ZB-09); with dense keys it draws these runs and ramps."""
    ramps = ramps or {}
    n = len(A)
    C, P = [a[0] for a in A], [a[1] for a in A]
    az = [(0.0, 0.0)] + [tuple(ramps.get(j, (0.0, 0.0))) for j in range(1, n - 1)] + [(0.0, 0.0)]
    M, y = np.zeros((n - 1, n - 1)), np.zeros(n - 1)
    for i in range(n - 1):                                                          # run i between anchors i and i + 1
        a0, z0 = az[i]
        a1, z1 = az[i + 1]
        if z0 > 0:                                                                  # the end of the ramp on anchor i: from v(c_i) to v_i
            f = a0 / (a0 + z0)
            M[i, i - 1] += z0 / 2 * (1 - f)
            M[i, i] += z0 / 2 * (1 + f)
        M[i, i] += (C[i + 1] - a1) - (C[i] + z0)
        if a1 > 0:                                                                  # the start of the ramp on anchor i + 1: from v_i to v(c_i+1)
            g = a1 / (a1 + z1)
            M[i, i] += a1 / 2 * (2 - g)
            M[i, i + 1] += a1 / 2 * g
        y[i] = P[i + 1] - P[i]
    v = np.linalg.solve(M, y)
    t = np.arange(0, C[-1] + fine / 2, fine)
    i = np.clip(np.searchsorted(C, t, side='right') - 1, 0, n - 2)
    sp = v[i].astype(float)
    for j in range(1, n - 1):
        a, z = az[j]
        if a + z > 0:
            w = (t >= C[j] - a) & (t <= C[j] + z)
            sp[w] = v[j - 1] + (v[j] - v[j - 1]) * (t[w] - (C[j] - a)) / (a + z)
    p = P[0] + np.concatenate([[0.0], np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(t))])
    return keys_of(t, p, C), [round(float(x), 4) for x in v]


def launch(p0, c1, p1, v, creep=0.003, hold=0.0):
    """a held picture from clip 0 (play p0, creeping `creep` s of play) that ends at clip c1 on play p1 moving at v x real time: the speed rises as a smoothstep
    over the last 2 (p1 - p0 - creep) / v seconds, so it never goes over v (the reel loops into a shot that runs at v). Returns (dense keys, start of the rise)"""
    r = 2 * (p1 - p0 - creep) / v
    r0 = c1 - r
    assert r0 >= hold, f'no room to start the play again: {r:.2f} s needed, {c1 - hold:.2f} s left'
    t = np.arange(0, c1 + 1 / 2400, 1 / 1200)
    u = np.clip((t - r0) / r, 0, 1)
    p = p0 + creep * np.clip(t / r0, 0, 1) + v * r * (u ** 3 - u ** 4 / 2)          # integral of v * (3u^2 - 2u^3)
    return keys_of(t, p, [0.0, r0, c1]), r0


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
        b, c, M, C = self.b, self.c, self.M, S['cams']
        self.p_dec = round(M['skip.release'] - S.get('decision_lead', 0.19), 4)          # the decision frame: both pins hold, 3 is about to throw
        right = [c['shooter'], c['top_pin'], c['low_pin'], c['top'], c['low']]
        self.right = right
        rim = T.RIM
        a = C['main']                                                               # the formation, all ten, basket at the top (house Mobile-First C2: elevated, closer)
        self.MAIN = T.fit(b.crowd(ALL, [0.1, 1.0, 2.0, 2.8], rim=True), a[0], a[1], a[2], SAFE, rest=0.15)
        a = C.get('main2', C['main'])                                               # the same ten when the ball has gone left: the crane comes down a little
        self.MAIN2 = T.fit(b.crowd(ALL, [M['swing.release'] - 0.3, M['swing.catch'], M['swing.catch'] + 0.45], rim=True), a[0], a[1], a[2], SAFE, rest=0.15)
        a = C['pins']                                                               # the right side only: the two pins and the shooter, twice as big
        self.PT = T.fit(b.crowd(right, [M['pin4.set'] - 0.6, M['pin4.set'], (M['pin4.set'] + M['pin5.set']) / 2, M['pin5.set'], self.p_dec], rim=True), a[0], a[1], a[2], SAFE, rest=0.2)
        self.PW = T.fit(b.crowd(right + [c['passer'], c['wing_d'], c['mid'], c['ball_d']], [self.p_dec], rim=True), a[0], a[1], a[2], SAFE, rest=0.15)
        a = C['finish']                                                             # the skip leaves: passer to shooter; then in on the shooter during the flight
        self.FW = T.fit(b.crowd(right + [c['passer']], [self.p_dec, M['skip.release'] + 0.25], rim=True, extra=b.arc(M['skip.release'], M['skip.catch'], 7)), a[0], a[1], a[2], SAFE, rest=0.15)
        self.FT = T.fit(b.crowd(right, [M['skip.catch'], M['shot.release'], b.make], rim=True, extra=b.arc(M['shot.release'], b.make, 7)), a[0], a[1], a[2], SAFE, rest=0.2)
        a = C['replay']                                                             # from above, same side: wide on the skip, in on the catch and the other read
        self.RW = T.fit(b.crowd(right + [c['passer']], [M['skip.release'] - 0.14, M['skip.release'] + 0.2], rim=True), a[0], a[1], a[2], (0.06, 0.15, 0.2, 0.3), rest=0.2)
        self.RT = T.fit(b.crowd(right, [M['skip.catch']], rim=True), a[0], a[1], a[2], (0.08, 0.17, 0.22, 0.3), rest=0.2)
        a = C['question']                                                           # the decision frame for the question: the two screens and the shooter
        self.QUESTION = T.fit(b.crowd(right, [self.p_dec], rim=True), a[0], a[1], a[2], (0.06, 0.15, 0.3, 0.3), rest=0.25)

    # ---- helpers
    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def beat(self, item, name):
        item['beat'] = name
        return item

    def bars(self, a, z, pins=('top', 'low'), beat='screens', i=0.2, o=0.25):
        """the screens as a coach draws them: ONE bar between the screener and the man he holds, anchored to the floor"""
        c, out = self.c, []
        for p, d in (('top_pin', 'top'), ('low_pin', 'low')):
            if d in pins:
                out.append({'painter': 'screen', 'args': {'id': c[p], 'on': c[d]}, 'clip': [round(a[d] if isinstance(a, dict) else a, 3), round(z, 3)], 'in': i, 'out': o, 'beat': beat})
        return out

    def zone(self, a, z, i=0.45, o=0.3):
        """the 2-3 drawn faint: the top pair, the bottom line (the lines follow the men)"""
        c = self.c
        return [{'painter': 'pass', 'args': {'a': p, 'b': q, 'color': ICE, 'width': 0.035, 'dash': [], 'draw': 0.45, 'arrow': False}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o, 'beat': 'zone'}
                for p, q in ((c['ball_d'], c['top']), (c['wing_d'], c['mid']), (c['mid'], c['low']))]

    # ---- 1 the hook: 2 armed to shoot, both defenders on the right held by the pins; cut before the ball leaves his hands (no clock: it is the future)
    def hook(self):
        b, c, d, M, S = self.b, self.c, self.d('hook'), self.M, self.S
        p0 = round(M['skip.catch'] - S.get('hook_lead', 0.95), 4)
        p1 = round(M['shot.release'] - S.get('hook_stop', 0.2), 4)
        K = self.seg([[0, p0], [d, p1]])
        self.hook_start = p0
        a = S['cams']['hook']
        ids = [c['shooter'], c['top'], c['top_pin'], c['low'], c['low_pin']]
        need = [(0, {'ids': ids, 'ball': True, 'rim': True, 'safe': (0.06, 0.16, 0.2, 0.3), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        self.hook_cam = cam
        fl = [self.beat(self.ring([c['top'], c['low']], 'defender', 0.35, d, 0.3, 0.0), 'held')]
        self.add('hook', K, cam, 'socialV21', 'hero', 'in motion: 2 catches the skip and rises to shoot, the two defenders on the right are still held by the two pins; cut before the release',
                 [{'ids': ids, 't0': p0, 't1': p1}], floor=fl, calm=[self.calm(ids, 0.2, d + 0.3, 0.5)], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation: raised, ten men, the 2-3 drawn faint; "watch both defenders on the right" rings them
    def setup(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('setup'), self.t('setup'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        pas = self.say('pass') + S.get('pass_vowel', 0.08)                         # the ball leaves the hands on "pass"
        p0 = round(M['swing.release'] - (pas - t0), 4)                             # real time from the first picture to the pass
        assert p0 >= 0, f'setup: the pass on "pass" needs play time before 0 ({p0})'
        K = self.seg([[0, p0], [d, p0 + d]])
        self.setup_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        rel, cat = cc(M['swing.release']), cc(M['swing.catch'])
        fl = self.zone(0.15, rel + 0.05, 0.45, 0.3) + [self.beat(self.ring([c['top'], c['low']], 'defender', w('Watch') - 0.05, w('The') - 0.05, 0.3, 0.2), 'watch'),
                                                        self.beat(self.line(c['point'], c['passer'], rel - 0.05, cat + 0.3, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3), 'pass')]
        cam = T.moves(self.MAIN, [(w('Watch') - 0.3, rel + 0.6, self.MAIN2)], d, push=0.002)
        self.add('setup', K, cam, 'tacticalV21', 'tactical', 'raised, all ten: the 2-3 against the set (1 top, 3 left wing, 2 right wing, 4 right elbow, 5 right block), the two defenders on the right ringed; the pass goes left and the zone shifts (the drawing fades at the pass)',
                 [{'ids': ALL, 't0': p0, 't1': self.setup_end}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the hook: the play from its formation, under the raised camera')

    # ---- 4 the two pins, each on its "pins"; the picture stops a beat on the decision of the pinned men, the free floor of 2 lit
    def pins(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('pins'), self.t('pins'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.setup_end
        v = S.get('pins_vowel', 0.06)
        k4 = w('pins') + v
        k5 = w('pins', a=self.say('Five')) + v
        stop = w('one.') - S.get('stop_before_one', 0.08)                         # the picture stops as "one" is said
        R = S.get('pins_ramps', {'1': [0.2, 0.2], '2': [0.12, 0.12], '3': [0.1, 0.0]})  # soft speed changes on the two pins, a 0.1 s brake into the decision frame
        K, self.pins_runs = speedmap([[0, p0], [k4, M['pin4.set']], [k5, M['pin5.set']], [stop, self.p_dec], [d, self.p_dec + 0.003]], {int(j): r for j, r in R.items()})
        self.pins_stop = stop
        self.pins_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        fl = self.bars({'top': cc(M['pin4.set']) - 0.05, 'low': cc(M['pin5.set']) - 0.05}, d) + \
            [self.beat(self.ring([c['top']], 'defender', w('top') - 0.1, d, 0.3, 0.0), 'screens'),
             self.beat(self.ring([c['low']], 'defender', w('bottom') - 0.1, d, 0.3, 0.0), 'screens'),
             {'painter': 'room', 'args': {'id': c['shooter'], 'ring': True, 'max': S.get('room_max', 2.6)}, 'clip': [round(stop + 0.05, 3), round(d, 3)], 'in': 0.3, 'out': 0.0, 'beat': 'space'}]
        focus = [c['passer'], c['shooter'], c['top_pin'], c['low_pin'], c['top'], c['low']]
        cam = T.moves(self.PT, [(w('bottom') - 0.25, min(d - 0.12, stop + 0.5), self.PW)], d, push=0.002)
        self.add('pins', K, cam, 'tacticalV21', 'tactical',
                 'four pins the top defender, five pins the bottom one (two screens at two heights); frozen a beat before the skip: both pinned men have to choose, the floor of 2 is free',
                 [{'ids': self.right, 't0': p0, 't1': self.p_dec}], floor=fl, calm=[self.calm(focus, w('Four') - 0.3, d + 0.3, 0.55)], look='tactical',
                 allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the play goes on, closer to the right side: the two pins')

    # ---- 5 the skip at real speed, wide: it leaves on "skip", the whole flight over the top of the zone, the two pins still hold (a steady camera: no push-in)
    def finish(self):
        b, c, d, M = self.b, self.c, self.d('finish'), self.M
        p0 = self.pins_end
        K = self.seg([[0, p0], [d, p0 + d]])
        self.finish_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        rel = cc(M['skip.release'])
        catch_at = self.pos(c['shooter'], M['skip.catch'])
        fl = self.bars({'top': 0.0, 'low': 0.0}, max(cc(M.get('contact.pin5', M['skip.release'] + 0.4)), cc(M.get('contact.pin4', M['skip.release'] + 0.4))) + 0.1, i=0.0) + \
            [self.beat(self.line(c['passer'], catch_at, rel - 0.05, d, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3), 'skip')]
        cam = T.moves(self.FW, [], d, push=0.002)
        self.add('finish', K, cam, 'tacticalV21', 'tactical', 'real speed, wide: the skip over the top of the zone from 3 to 2, the two pins hold X2 and X4',
                 [{'ids': [c['passer'], c['shooter'], c['top'], c['low']], 't0': p0, 't1': K[-1][1]}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='the moment the hook showed, now in its place: the skip')

    # ---- 5b cut in on the catch (same side, motivated by the ball and by "Two"): catch outside the arc with the feet ready, shot, follow-through, net; the bigs crash
    def catch(self):
        b, c, d, M = self.b, self.c, self.d('catch'), self.M
        p0 = self.finish_end
        K = self.seg([[0, p0], [d, p0 + d]])
        self.catch_end = K[-1][1]
        cam = T.moves(self.FT, [], d, push=0.002)
        self.add('catch', K, cam, 'tacticalV21', 'tactical', 'cut in on the catch: 2 catches outside the arc with his feet ready and shoots before X2 and X4 get there, follow-through held, net; the bigs crash',
                 [{'ids': [c['shooter'], c['top'], c['low']], 't0': p0, 't1': M['shot.release']}, {'ids': [c['shooter']], 't0': M['shot.release'], 't1': b.make}], floor=[],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='the moment the hook showed, now in its place: catch and shot')

    # ---- 6 the replay from above, same side, slower: X2 and X4 followed, frozen on the catch with the other read (5 seals inside)
    def replay(self):
        b, c, d, M, S = self.b, self.c, self.d('replay'), self.M, self.S
        sp = S.get('replay_speed', 0.5)                                            # a replay runs at half speed or slower (vfx/lines.ts LIMIT.replay)
        hold = S.get('replay_hold', 0.75)
        p0 = round(M['skip.release'] - S.get('replay_lead', 0.14), 4)              # the two pins stand, the skip is about to leave
        pc = round(M['skip.catch'] + 0.02, 4)
        run = d - hold
        x1 = run - 0.45                                                             # half speed up to the catch, then it slows into the frozen catch
        p1 = round(p0 + x1 * sp, 4)
        assert p1 < pc - 0.05, f'replay: too long for its play ({p1} >= {pc})'
        K = self.seg([[0, p0], [x1, p1], [run, pc], [d, pc + 0.003]])
        self.replay_hold_at = run
        o5, x4 = self.pos(c['low_pin'], K[-1][1]), self.pos(c['low'], K[-1][1])
        u = math.dist(o5, x4) or 1.0
        seal = S.get('seal_spot') or [round(o5[0] + (o5[0] - x4[0]) / u * 0.6, 2), round(o5[1] + (o5[1] - x4[1]) / u * 0.6, 2)]   # 5 holds his man on his back and shows the ball the other side
        fl = self.bars({'top': 0.0, 'low': 0.0}, clip_at(K, max(M.get('contact.pin4', 8.1), M.get('contact.pin5', 8.2))) + 0.1, beat='pins', i=0.2) + \
            [self.beat(self.ring([c['top'], c['low']], 'defender', 0.15, d, 0.3, 0.0), 'pins'),
             {'painter': 'pass', 'args': {'a': c['shooter'], 'b': seal, 'color': WHITE, 'width': 0.05, 'dash': [0.26, 0.2], 'draw': 0.3}, 'clip': [round(run + 0.02, 3), round(d, 3)], 'in': 0.15, 'out': 0.0, 'beat': 'alt'}]
        self.seal = seal
        focus = [c['passer'], c['shooter'], c['top_pin'], c['low_pin'], c['top'], c['low']]
        cam = T.moves(self.RW, [(clip_at(K, M['skip.release']) + 0.15, run - 0.05, self.RT)], d, push=0.0)
        self.add('replay', K, cam, 'tacticalV21', 'aerial',
                 'the replay from above, same side: the two pins at two heights before the skip, X2 and X4 followed, frozen on the catch: if the bottom man jumps the skip, 5 seals him inside (one short dashed line)',
                 [{'ids': focus, 't0': p0, 't1': K[-1][1]}], floor=fl, calm=[self.calm(focus, 0.0, d + 0.3, 0.55)], look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'])

    # ---- 7 the close: the decision frame again with the question (no voice), time frozen while the camera goes down to the first camera of the hook, then the skip leaves: the loop
    def close(self):
        b, c, d, M, S = self.b, self.c, self.d('close'), self.M, self.S
        tail = round(self.hook_start - 1 / FPS - self.p_dec, 4)                     # real time from the decision frame to the picture before the first one of the hook
        assert tail > 0.15, tail
        glide = S.get('close_glide', 1.2)
        g0 = d - tail - glide
        H = self.shots[self.at['hook']]['time']
        self.hook_speed = (H[-1][1] - H[0][1]) / (H[-1][0] - H[0][0])
        K, self.close_rise = launch(self.p_dec, d, self.hook_start - 1 / FPS, self.hook_speed, hold=g0)   # held under the question, then up to the hook's speed (the loop)
        h0 = {k: self.hook_cam[0]['rig'][k] for k in ('type', 'target', 'dist', 'pitch', 'yaw', 'fov')}
        cam = T.moves(self.QUESTION, [(g0, g0 + glide, h0)], d, push=0)
        self.close_cam = cam
        self.q_window = (0.15, g0 - 0.05)
        fl = self.bars({'top': 0.05, 'low': 0.05}, g0 + 0.1, beat='question', i=0.25, o=0.3)
        self.add('close', K, cam, 'socialV21', 'hero', 'the decision frame again, no voice: which screen matters more? Time stays frozen while the camera goes down to the first camera of the hook; the skip leaves: the reel starts again',
                 [{'ids': [c['shooter'], c['top_pin'], c['low_pin'], c['top'], c['low']], 't0': self.p_dec, 't1': K[-1][1]}], floor=fl, judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed', 'contact'], again='the decision frame again for the question, then into the first picture (loop)')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, beat=None: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto},
                                                   **({'beat': beat} if beat else {})}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.9, **k}                # never in the right 15 % (brief)
        pins_stop = t('pins') + self.pins_stop
        catch = self.film('catch', self.M['skip.catch'])
        skip = self.film('finish', self.M['skip.release'])
        L = [H(Ti['shift'], s('goes') + 0.08, s('Four') + 0.4, A(size=84, min=56)),
             H(Ti['screens'], s('pins') - 0.05, pins_stop - 0.05, A(size=84, min=56), 'screens'),
             H(Ti['skip'], max(skip - 0.2, t('finish') + 0.02), min(catch - S.get('skip_title_before_catch', 0.28), t('catch') - 0.05), A(size=84, min=56, min_dur=1.0), 'skip')]   # on "skip it across", with the dashes (one idea), off before the camera brings the basket up
        q0, q1 = self.q_window
        L.append(H(Ti['question'], t('close') + q0, t('close') + q1, {'size': 96, 'min': 60, 'prefer': 'top', 'align': ['center', 'left'], 'min_dur': 1.6, 'pad': 8}, 'question'))
        L.append({'type': 'replay', 't0': round(t('replay') + 0.08, 3), 't1': round(t('replay') + self.replay_hold_at, 3), 'args': {'label': 'REPLAY'}, 'beat': 'replay'})
        e = S['end']
        L.append({'type': 'mark', 't0': round(t('close') + e.get('mark_from', 1.0), 3), 't1': round(t('close') + q1 + 0.1, 3), 'args': e.get('mark_args', {'w': 0.13, 'y': 0.74})})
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
        self.hook(), self.setup(), self.pins(), self.finish(), self.catch(), self.replay(), self.close()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def film(self, k, p):
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    def speeds(self, k):
        """[(clip s of the shot, x real time)] of every frame of shot k, on the renderer's curve"""
        K = self.shots[self.at[k]]['time']
        return [(i / FPS, (play_at(K, (i + 1) / FPS) - play_at(K, i / FPS)) * FPS) for i in range(int(round(self.d(k) * FPS)))]

    def check(self):
        out, b, M, s = [], self.b, self.M, self.say
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        sync = [('setup', M['swing.release'], s('pass') + 0.08, 0.2, 'the pass does not leave the hands on "pass"'),
                ('pins', M['pin4.set'], s('pins') + 0.06, 0.2, 'four is not set on the first "pins"'),
                ('pins', M['pin5.set'], s('pins', a=s('Five')) + 0.06, 0.2, 'five is not set on the second "pins"'),
                ('finish', M['skip.release'], s('skip') + 0.2, 0.2, 'the skip does not leave the hands on "skip"')]
        for k, p, want, tol, text in sync:
            got = self.film(k, p)
            if abs(got - want) > tol:
                out.append(f'{text} ({got:.2f} s against {want:.2f} s)')
        catch = self.film('catch', M['skip.catch'])
        if not s('Two') - 0.1 <= catch <= s('Two', 'catch,'):
            out.append(f'the catch ({catch:.2f} s) is not between "Two" and "catch"')
        if not 0.05 <= catch - self.t('catch') <= 0.3:
            out.append(f"the cut in comes {catch - self.t('catch'):.2f} s before the catch (0.05-0.3: on the action)")
        if self.t('catch') - self.film('finish', M['skip.release']) < 0.8:
            out.append('the wide shot shows less than 0.8 s of the skip flight')
        if clip_at(self.shots[self.at['catch']]['time'], b.make) > self.d('catch') - 0.3:
            out.append('catch: the shot ends before the net has moved')
        if self.shots[self.at['hook']]['time'][-1][1] > M['shot.release'] - 0.1:
            out.append('hook: the ball leaves the hands inside the hook (the outcome must not be seen)')
        V = {kk: self.speeds(kk) for kk in ('hook', 'setup', 'pins', 'finish', 'catch', 'replay', 'close')}   # what the renderer draws, frame by frame (not the chords between keys)
        for kk in ('hook', 'setup', 'pins', 'finish', 'catch', 'close'):             # main action: real speed, a little slower at most, or a freeze; the loop rises from the freeze
            fast = [(t, v) for t, v in V[kk] if v > 1.05]
            if fast:
                out.append(f'{kk}: time runs {max(v for _, v in fast):.2f} x faster than real ({fast[0][0]:.2f}-{fast[-1][0]:.2f} s of the shot)')
            slow = 0.0
            for t, v in V[kk] if kk != 'close' else ():
                slow = slow + 1 / FPS if 0.02 < v < 0.7 else 0.0
                if slow > 0.2 + 1e-6:
                    out.append(f'{kk}: slow motion {v:.2f} x ({t - slow:.2f}-{t:.2f} s of the shot)')
                    break
        top = max(v for _, v in V['replay'])
        if top > 0.56:
            out.append(f'replay: {top:.2f} x, a replay runs at half speed or slower')
        if abs(V['close'][-1][1] - self.hook_speed) > 0.08:
            out.append(f"close: it runs {V['close'][-1][1]:.2f} x into the hook that runs {self.hook_speed:.2f} x (the loop jumps)")
        if self.close_rise < self.q_window[1]:
            out.append('close: the play starts again under the question')
        K = self.shots[self.at['close']]['time']
        if abs(K[-1][1] + 1 / FPS - self.hook_start) > 0.02:
            out.append(f'close: the last picture ({K[-1][1]:.3f}) does not lead into the first one ({self.hook_start:.3f})')
        e, h = self.close_cam[-1]['rig'], self.hook_cam[0]['rig']
        if math.dist(e['target'], h['target']) > 0.05 or abs(e['dist'] - h['dist']) > 0.05 or abs(e['yaw'] - h['yaw']) > 0.3 or abs(e['pitch'] - h['pitch']) > 0.3:
            out.append('close: the last camera is not the first camera of the hook (no loop)')
        q0, q1 = self.q_window
        if q1 - q0 < 1.6:
            out.append(f'close: the question stands {q1 - q0:.2f} s (1.6 at least)')
        n = self.cut['last'] / FPS
        if not 21 <= n <= 27:
            out.append(f'length {n:.2f} s outside 21-27 s')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        out += [f"subtitle of {len(q['text'].split())} words (3-6): {q['text']!r}" for q in self.cues if not 3 <= len(q['text'].split()) <= 6]
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def moments(self):
        """film seconds of what the eye must catch (for the sound, the stills and the report)"""
        M, b = self.M, self.b
        frz = lambda k: round(self.t(k) + self.pins_stop, 3)
        return {'swing_release': round(self.film('setup', M['swing.release']), 3), 'swing_catch': round(self.film('setup', M['swing.catch']), 3),
                'pin4_set': round(self.film('pins', M['pin4.set']), 3), 'pin5_set': round(self.film('pins', M['pin5.set']), 3), 'decision_freeze': frz('pins'),
                'skip_release': round(self.film('finish', M['skip.release']), 3), 'contact_pin4': round(self.film('finish', M['contact.pin4']), 3),
                'contact_pin5': round(self.film('finish', M['contact.pin5']), 3), 'catch': round(self.film('catch', M['skip.catch']), 3),
                'shot_release': round(self.film('catch', M['shot.release']), 3), 'net': round(self.film('catch', b.make), 3), 'replay': self.t('replay'),
                'replay_hold': round(self.t('replay') + self.replay_hold_at, 3), 'close': self.t('close'), 'question': [round(self.t('close') + x, 3) for x in self.q_window],
                'loop': round(self.cut['last'] / FPS, 3)}

    def timeline(self):
        return [{'shot': sh['cam']['beat'], 'film': [round(self.t(sh['cam']['beat']), 2), round(self.t(sh['cam']['beat']) + sh['duration'], 2)], 'play': [sh['time'][0][1], sh['time'][-1][1]],
                 'clock': 'shotClock' in sh} for sh in self.shots]

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        near = lambda t: min((round(math.dist(b.at(x, t)[:2], b.at(c['shooter'], t)[:2]), 2), x) for x in ALL if x[0] == 'X')
        return {'nearest_defender_to_2_at_skip_release': near(M['skip.release']), 'nearest_defender_to_2_at_catch': near(M['skip.catch']),
                'nearest_defender_to_2_at_shot_release': near(M['shot.release']),
                'catch_to_rim_m': round(math.dist(b.at(c['shooter'], M['skip.catch'])[:2], T.HOOP[:2]), 2),
                'catch_outside_arc': round(math.dist(b.at(c['shooter'], M['skip.catch'])[:2], T.HOOP[:2]), 2) > 6.75,
                'pin_heights_y_m': {c['top_pin']: round(float(b.at(c['top_pin'], M['pin4.set'])[1]), 2), c['low_pin']: round(float(b.at(c['low_pin'], M['pin5.set'])[1]), 2)},
                'skip_m': round(math.dist(b.at(c['passer'], M['skip.release'])[:2], b.at(c['shooter'], M['skip.catch'])[:2]), 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/iowapin.json')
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
