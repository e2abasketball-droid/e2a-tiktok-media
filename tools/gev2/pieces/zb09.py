#!/usr/bin/env python3
"""E2A ZONE BUSTERS 09 · CORNER HIGH-LOW vs 3-2 (owner brief 1 Jan 2027, E2A_Zone_Busters prompt 09). One reel, edit id E2A-ZB-09-Corner-High-Low.

    python3 tools/gev2/pieces/zb09.py tools/gev2/pieces/stories/zb09-corner-high-low.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

Play: tools/gev2/tactics/scenarios/zb09/gev2-zb09.json (3-2 zone, opt-in `zone32` coverage: the low man runs out to the corner and bites twice on the shot fake,
the middle man rotates down late). One Nathaniel take (template/public/zb09/take-nathaniel.mp3), Graphics Engine V3. Every cut and every speed comes from the
real voice marks (story `words`) and the play marks: nothing is placed by hand in film seconds.

SHOTS   hook       cinematic, basket up, in motion: 3 sells the second fake and bounces it in, 5 catches behind the low defender who ran out; cut before the lay-up,
                   no header; first word within 0.12 s
        formation  elevated, ten men, the 3-2 drawn faint on the floor (it goes at the first pass); the pass to the corner is in the air on "to the corner"
        read       strong side, slow: a brief pause at X5's decision (ice ring, his way out hollow, the floor he leaves lit), he runs out on "run out",
                   SHOT FAKE on "contest", DROP BEHIND on "drops", the second fake on "sells", the bounce pass on "bounces" (FEED THE POST) at real speed
        finish     real speed: 5 catches on the move, lays it off the glass, the middle man arrives one step late (his way drawn in ice)
        replay     more overhead, same side, half speed: REPLAY · CORNER ENTRY, X5 followed by his ring, the decision frame stops with the short dashed shot line
                   (the read if X5 stays), ends frozen (3 holds the ball, 5 shows the hand) under SHOOT IT OR BOUNCE IT INSIDE? (not voiced) and loops to the hook
RULES   gold = attack, ice = defence; solid line = cut, dashes = pass (and the one short shot line the brief asks for), bar = screen; graphics anchored to the court and
        gone when their action ends; titles are `headline` layers placed by placement.py; never more than two graphics at once; story `safe` keeps the right 15 % clear.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'formation', 'read', 'finish', 'replay', 'last']
CLOCKED = ('formation', 'read', 'finish')                    # one forward play clock; the hook (the future) and the replay have none
GOLD, ICE = V1.GOLD, '#8FD3FF'
CAST = {'top': 'O1', 'wing': 'O2', 'ball': 'O3', 'weak': 'O4', 'post': 'O5', 'axis': 'X1', 'middle': 'X2', 'slide': 'X3', 'weaklow': 'X4', 'low': 'X5'}
SAFE = (0.05, 0.16, 0.21, 0.3)                               # left, right, top, bottom of the picture kept free for the essential action (titles above, subtitles below, IG buttons right)


def unit(v):
    n = math.hypot(*v) or 1.0
    return [v[0] / n, v[1] / n]


def _S(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def speedmap(A, R, step=1 / 60):
    """time table with real plateaus of speed: the renderer interpolates `time` with a monotone cubic (vfx/time.ts playAt), so a table of a few keys
    bends every change of speed into its neighbours (a pass next to a slow-motion gets faster than real). Here the speed is a plateau between two anchors
    A = [(clip s, play s)] and changes only inside the ramps R = {i: (r, alpha)} of the inner anchors (smoothstep over r seconds, alpha = share of the ramp
    before the anchor: 1 = it ends on the anchor, 0 = it starts there). The plateaus are solved so that every anchor is met exactly; the table is dense
    (one key per half frame), so the cubic of the renderer follows it. Returns (keys, plateaus)"""
    import numpy as np
    n = len(A) - 1
    L = [A[k + 1][0] - A[k][0] for k in range(n)]
    Ia = lambda a: (1 - a) - 0.5 + a ** 3 - a ** 4 / 2                    # integral of 1 - S from a to 1
    Ib = lambda a: a ** 3 - a ** 4 / 2                                    # integral of S from 0 to a
    M, y = np.zeros((n, n)), np.array([A[k + 1][1] - A[k][1] for k in range(n)], float)
    for k in range(n):
        M[k, k] += L[k]
        if k in R:                                                         # the ramp of anchor k reaches into segment k
            r, al = R[k]
            M[k, k - 1] += r * Ia(al)
            M[k, k] -= r * Ia(al)
        if k + 1 in R:                                                     # the ramp of anchor k + 1 starts inside segment k
            r, al = R[k + 1]
            M[k, k + 1] += r * Ib(al)
            M[k, k] -= r * Ib(al)
    p = np.linalg.solve(M, y)
    for i, (r, al) in R.items():
        assert 0 < i < n and r * al <= L[i - 1] + 1e-9 and r * (1 - al) <= L[i] + 1e-9, f'ramp {i} is longer than its segments'

    def v(x):
        k = max(0, min(n - 1, next((j for j in range(n) if x < A[j + 1][0]), n - 1)))
        out = p[k]
        for i, (r, al) in R.items():
            a0 = A[i][0] - al * r
            if a0 <= x <= a0 + r:
                out = p[i - 1] + (p[i] - p[i - 1]) * _S((x - a0) / r)
        return out
    grid = sorted({round(A[0][0] + i * step, 6) for i in range(int((A[-1][0] - A[0][0]) / step) + 1)} | {a[0] for a in A})
    grid = [x for i, x in enumerate(grid) if i == 0 or x - grid[i - 1] > 1e-4 or x in [a[0] for a in A]]
    keys, yy = [[A[0][0], A[0][1]]], A[0][1]
    for x0, x1 in zip(grid, grid[1:]):
        m = max(1, int(math.ceil((x1 - x0) * 960)))
        for j in range(m):                                                   # Simpson, 1/960 s
            a, b_ = x0 + (x1 - x0) * j / m, x0 + (x1 - x0) * (j + 1) / m
            yy += (v(a) + 4 * v((a + b_) / 2) + v(b_)) / 6 * (b_ - a)
        keys.append([round(x1, 4), round(yy, 4)])
    err = max(abs(next(k[1] for k in keys if abs(k[0] - round(a[0], 4)) < 1e-6) - a[1]) for a in A)
    assert err < 0.002, f'speedmap misses an anchor by {err:.4f} s'
    keys[-1] = [round(A[-1][0], 4), round(A[-1][1], 4)]
    return keys, [round(float(q), 4) for q in p]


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

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def pline(self, a, b, z0, z1, dash=None, draw=0.3, w=0.07, color=None):
        """a pass (or the one short shot line of the replay): dashes from the hands of `a` to a point or a player; colour of the palette unless named"""
        args = {'a': a, 'b': b, 'width': w, 'draw': draw, **({'dash': dash} if dash else {}), **({'color': color} if color else {})}
        return {'painter': 'pass', 'args': args, 'clip': [round(z0, 3), round(z1, 3)], 'in': 0.12, 'out': 0.22}

    # ---- 1 THE HOOK: in motion, the second fake, the bounce pass, 5 catches behind the low defender; cut before the lay-up (no clock: it is the future)
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        p0 = self.S.get('hook_from', round(M['hands.start'] + 0.05, 3))            # where the replay's last picture stands: the loop goes on without a jump; the fake lands on
                                                                                    # "This shot fake", the bounce pass on "gets your center"
        K = self.seg([[0, p0], [d, p0 + d]])                                      # real time, passes at their real speed
        assert K[-1][1] < M['finish.release'] - 0.3, 'the hook must cut before the lay-up'
        a = self.S['cams']['hook']
        hs = tuple(self.S.get('hook_safe', (0.06, 0.17, 0.22, 0.3)))               # tight on the three who make the hook while the ball is in the corner, then the rim comes in
        turn = round(clip_at(K, M['feed.release']) + self.S.get('hook_turn', 0.2), 3)   # with the bounce pass: the camera goes with the ball to 5 and the basket
        block = [round(x, 3) for x in self.S.get('hook_block', [-1.6, 1.4])] + [0.0]
        need = [(0, {'ids': [c['ball'], c['low'], c['post']], 'ball': True, 'rim': False, 'extra': [block], 'safe': hs, 'rest': 0.3}),
                (turn, {'ids': [c['low'], c['post'], c['middle']], 'ball': True, 'rim': True, 'safe': hs, 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        cc = lambda t: clip_at(K, t)
        fl = [self.ring([c['post']], 'open', max(0.0, cc(M['feed.catch']) - 0.35), d, 0.25, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the teaser: 3 sells the shot, bounces it inside, 5 catches behind the low defender who ran out; cut before the lay-up',
                 [{'ids': [c['ball'], c['low'], c['post']], 't0': p0, 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['ball'], c['low'], c['post'], c['middle']], 0.2, d + 0.3, 0.45)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 THE FORMATION: elevated, ten men, the 3-2 faint on the floor; entry, then the pass to the corner on "the corner"
    def formation(self):
        b, c, d, t0, M = self.b, self.c, self.d('formation'), self.t('formation'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        rel = w('corner') - 0.07                                                  # the ball leaves for the corner as "corner" is said; with a slower voice (story voice_tempo)
        p0 = round(max(0.0, M['corner.release'] - rel), 4)                          # the shot starts at play 0 and the ball is in the air on "to the corner"
        K = self.seg([[0, p0], [d, p0 + d]])                                      # real time
        self.form_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['formation']
        cam = T.moves(T.fit(b.crowd(ALL, [p0, p0 + 0.8, p0 + 1.6, self.form_end], rim=True), a[0], a[1], a[2], SAFE, rest=0.14), [], d, push=0.003)
        zf = self.S.get('zone_fade', 0.5)                                         # the 3-2 stays until the first pass leaves the hands, then fades while the ball flies
        fl = [{'painter': 'zoneShape', 'args': {'rows': [[c['axis'], c['middle'], c['slide']], [c['weaklow'], c['low']]], 'a': self.S.get('zone_alpha', 0.5), 'w': self.S.get('zone_w', 0.05)},
               'clip': [0.0, round(max(0.5, cc(M['entry.release']) + 0.1 + zf), 3)], 'in': 0.1, 'out': zf},
              self.pline(c['top'], self.pos(c['wing'], M['entry.catch']), cc(M['entry.release']) - 0.04, cc(M['entry.catch']) + 0.25),
              self.pline(c['wing'], self.pos(c['ball'], M['corner.catch']), cc(M['corner.release']) - 0.04, min(d, cc(M['corner.catch']) + 0.25)),
              self.ring([c['low']], 'helper', cc(M['corner.release']), d, 0.25, 0.0)]
        fl = [x for x in fl if x['clip'][0] >= 0 and x['clip'][1] > x['clip'][0] + 0.2]
        self.add('formation', K, cam, 'tacticalV21', 'tactical', 'ten men from above: the 3-2 (three on top, two low) drawn faint until the first pass; 1 to 2, 2 to the corner; the low man X5 turns to go out',
                 [{'ids': ALL, 't0': p0, 't1': self.form_end}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'])

    # ---- 3 THE READ: pause at X5's decision, he runs out, the first fake, 5 drops behind him, the second fake, the bounce pass (real speed from there)
    def read(self):
        b, c, d, t0, M = self.b, self.c, self.d('read'), self.t('read'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.form_end
        stop = self.S.get('read_stop', 0.30)                                      # clip second at which the picture stops
        fz = round(p0 + stop * 0.5, 4)                                            # from real speed to the pause in `stop` seconds
        go = w('Watch') + self.S.get('read_go', 0.2)                              # it runs again on "Watch the low defender"
        top = M['fake1.start'] + self.S.get('fake_top', 0.21)                    # the ball at the top of the first fake on "contest"
        lead = self.S.get('real_lead', 0.1)                                      # real speed from a beat before the bounce pass leaves the hands
        A, R = [(0, p0), (stop, fz), (go, fz + 0.003), (w('contest.'), top)], {1: (stop, 1.0), 2: (0.5, 0.0), 3: (0.4, 0.5)}
        if self.S.get('anchor_sells', True):                                     # the second fake starts on "sells"; story anchor_sells false = one plateau from "contest" to the
            A.append((w('sells'), M['fake2.start']))                             # pass (a slower voice already lands the fake on "sells": check() keeps it within 0.2 s)
            R[len(A) - 1] = (0.3, 0.5)
        A += [(w('bounces') - lead, M['feed.release'] - lead), (d, M['feed.release'] + d - w('bounces'))]
        R[len(A) - 2] = (0.3, 1.0)
        K, self.read_speeds = speedmap(A, R)
        self.read_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['read']
        six = [c['ball'], c['low'], c['post'], c['middle'], c['slide']]
        cam = T.moves(T.fit(b.crowd(six, [p0, M['fake1.start'], M['drop.end'], M['feed.release'], M['feed.catch'], self.read_end], rim=True), a[0], a[1], a[2], SAFE, rest=0.16), [], d, push=0.002)
        spot = self.S.get('free_floor', [-2.75, 2.45])                            # the block the low man leaves (5 will catch there)
        arrive = M['fake1.start']
        fl = [self.ring([c['low']], 'helper', 0.0, round(w('contest.') + 0.3, 3), 0.25, 0.25),
              {'painter': 'ghostRoute', 'args': {'id': c['low'], 'from': fz, 'to': arrive, 'color': ICE, 'k': 0.7}, 'clip': [round(stop - 0.02, 3), round(cc(arrive) - 0.1, 3)], 'in': 0.3, 'out': 0.2, 'beat': 'decision'},
              {'painter': 'room', 'args': {'at': spot, 'max': 1.8, 'draw': 0.45}, 'clip': [round(max(0.0, stop - 0.15), 3), round(cc(arrive), 3)], 'in': 0.3, 'out': 0.3, 'beat': 'decision'},
              {'painter': 'route', 'args': {'id': c['post'], 'from': M['drop.start'], 'to': M['drop.end'], 'color': GOLD}, 'clip': [round(w('drops') - 0.35, 3), round(cc(M['drop.end']) + 0.7, 3)], 'in': 0.25, 'out': 0.3},
              self.ring([c['post']], 'open', round(cc(M['hands.start']), 3), round(cc(M['feed.release']), 3), 0.3, 0.2),
              self.pline(c['ball'], self.pos(c['post'], M['feed.catch']), cc(M['feed.release']) - 0.04, d)]
        self.add('read', K, cam, 'tacticalV21', 'tactical',
                 'the read from the strong side: the picture stops as the low man leaves his block (his way out hollow, the floor he leaves lit), he runs out and bites on the fake, '
                 '5 drops behind him and shows a hand, 3 sells the shot again and bounces it in at real speed',
                 [{'ids': [c['ball'], c['low'], c['post']], 't0': p0, 't1': self.read_end}], floor=fl,
                 calm=[self.calm([c['ball'], c['low'], c['post'], c['middle']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the hook was the future: now the same seconds come in order, slower, from the strong side')

    # ---- 4 THE FINISH: real speed, 5 lays it off the glass, the middle man one step late
    def finish(self):
        b, c, d, t0, M = self.b, self.c, self.d('finish'), self.t('finish'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.read_end
        net = b.make - p0                                                         # real time until the ball is through the ring and a beat after it
        ease = self.S.get('finish_ease', 0.3)                                     # then it comes to rest: the last picture holds on "one step late"
        after = self.S.get('after_make', 0.1)
        y1 = b.make + after + ease * 0.5 + 0.003
        assert y1 < self.S.get('finish_limit', 7.26), f'the finish would show play {y1:.2f} s (bodies meet after 7.28 s)'
        K, self.finish_speeds = speedmap([(0, p0), (net + after, b.make + after), (d, y1)], {1: (ease, 0.0)})
        cc = lambda t: clip_at(K, t)
        a = self.S['cams']['finish']
        need = [(0, {'ids': [c['post'], c['middle'], c['low']], 'ball': True, 'rim': True, 'safe': (0.07, 0.17, 0.23, 0.3), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.35, calm=0.45)
        rot = M.get('rotate.X2', M['feed.release'])
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['middle'], 'from': rot, 'to': M['finish.release'], 'color': ICE, 'k': 0.55, 'tail': 2.5}, 'clip': [round(max(0.0, w('help') - 0.05), 3), round(min(d, cc(b.make) + 0.35), 3)], 'in': 0.2, 'out': 0.3},
              self.ring([c['middle']], 'beaten', round(max(0.0, w('arrives')), 3), round(d, 3), 0.25, 0.0)]
        self.add('finish', K, cam, 'socialV21', 'hero', 'real speed: 5 catches on the move, lays it off the glass; the middle man rotates and arrives one step late',
                 [{'ids': [c['post'], c['middle']], 't0': p0, 't1': b.make}], floor=fl, allow=['line', 'angle', 'flight', 'replay', 'contact'],
                 again='the catch of the hook goes on: the lay-up')

    # ---- 5 THE REPLAY: more overhead, same side, half speed; decision frame with the short shot line; ends frozen under the question
    def replay(self):
        b, c, d, M = self.b, self.c, self.d('replay'), self.M
        sp = self.S.get('replay_speed', 0.5)
        p0 = self.S.get('replay_from', round(M['corner.release'] + 0.45, 3))
        dec = self.S.get('replay_decision', round(M['corner.catch'] + 0.04, 3))     # the ball in the corner, X5 on his way: shoot if he stays
        hold = self.S.get('replay_hold', 0.8)
        p1 = self.S.get('replay_to', round(M['hands.start'] + 0.05, 3))          # 3 holds the ball, 5 shows the hand: where the loop goes back to the hook
        q = self.S.get('question_s', 2.3)
        r1, r2, r3 = self.S.get('replay_ramps', (0.35, 0.4, 0.4))                # into the decision frame, out of it, into the last picture
        x1 = (dec - p0 + sp * r1 * 0.5) / sp                                      # a plateau of `sp` with smoothstep ramps (a ramp from sp to 0 covers sp * r / 2)
        x2 = x1 + hold
        x3 = x2 + (p1 - dec + sp * (r2 + r3) * 0.5) / sp
        assert abs(x3 + q - d) < 1 / FPS + 1e-6, f'replay: the story cut gives {d:.3f} s, the replay needs {x3 + q:.3f} s: set cut.last to {self.cut["replay"] + round((x3 + q) * FPS)}'
        K, self.replay_speeds = speedmap([(0, p0), (x1, dec), (x2, dec + 0.003), (x3, p1), (d, p1 + 0.003)], {1: (r1, 1.0), 2: (r2, 0.0), 3: (r3, 1.0)})
        self.q_at = self.t('replay') + x3
        a = self.S['cams']['replay']
        P = b.crowd([c['ball'], c['low'], c['post'], c['middle'], c['slide']], [p0, dec, M['fake1.start'] + 0.2, M['drop.end'], p1], rim=True)
        cam = T.moves(T.fit(P, a[0], a[1], a[2], SAFE, rest=0.2), [], d, push=0.0015)
        O = self.pos(c['ball'], dec)
        u = unit([T.HOOP[0] - O[0], T.HOOP[1] - O[1]])
        L = self.S.get('shot_line_m', 2.2)
        if L == 'rim':                                                            # opt-in: from the ball to the floor under the rim. A 2.2 m stub ended on X5, who closes out
            L = round(math.dist(O[:2], T.HOOP[:2]) - self.S.get('shot_line_stop', 0.3), 2)   # ON that line, and read as a pass to him (same finding as ZB-07)
        tip = [round(O[0] + u[0] * L, 2), round(O[1] + u[1] * L, 2)]
        fl = [self.ring([c['low']], 'helper', 0.0, d, 0.25, 0.0)]
        fx = []
        if self.S.get('shot_line') == 'arc':                                      # opt-in: the shot as a dashed arc in the air from the ball to the rim (engine passArc, to 'rim').
            # On the floor the line ends under the rim, which this camera shows a metre lower than the ring: it read as a pass into the lane. Not taken = white, the
            # engine's colour of an option (gold would sink into the gold BASKETBALL letters); lock far away = it never dims to the 22 % of a passed-over option.
            fx = [{'fx': 'passArc', 'args': {'from': c['ball'], 'to': 'rim', 'lock': 99}, 'clip': [round(x1 - 0.02, 3), round(x2 + 0.06, 3)], 'in': 0.12, 'out': 0.22, 'beat': 'replay'}]
        else:
            fl.append(self.pline(c['ball'], tip, x1 - 0.02, x2 + 0.06, dash=[0.22, 0.16], draw=0.22, w=self.S.get('shot_line_w', 0.08), color=GOLD))
        self.add('replay', K, cam, 'tacticalV21', 'aerial', 'the replay from above, half speed, X5 ringed: the decision frame (the short dashed line = the shot if he stays), he runs out, 5 drops, '
                 'frozen with 3 holding the ball and 5 showing the hand under the question; loops to the hook',
                 [{'ids': [c['ball'], c['low'], c['post']], 't0': p0, 't1': p1}], floor=fl, **({'fx': fx} if fx else {}), look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the replay, marked REPLAY')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.9, **k}
        L = [H(Ti['fake'], s('to', a=s('out')) - 0.05, s('drops') - 0.2, A(size=70, min=48)),
             H(Ti['drop'], s('drops') - 0.08, s('Three') - 0.15, A(size=70, min=48)),
             H(Ti['feed'], s('bounces') - 0.1, s('help') - 0.15, A(size=70, min=48)),
             H(Ti['question'], self.q_at + 0.04, t('last'), A(size=104, min=60, min_dur=1.8, prefer='top', align=['center', 'left', 'right'],
                                                             fallback={'lines': Ti.get('question_short', Ti['question']), 'size': 80, 'min': 56}))]
        L.append({'type': 'replay', 't0': round(t('replay') + 0.1, 3), 't1': round(self.q_at - 0.1, 3), 'args': {'label': Ti.get('replay', 'REPLAY'), 'speed': False}})   # no x0.0 on the held frames (ZB-12 opt-in)
        e = S['end']
        L.append({'type': 'mark', 't0': round(self.q_at + e.get('mark_after', 0.35), 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
        cues, a = [], 0.0
        for first, last, text in S['subs']:
            x = s(first, a=a)
            y = s(first, last, a=a)
            cues.append({'t0': round(max(0.0, x - 0.05), 3), 't1': round(y + 0.15, 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(t('last'), 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        self.hook(), self.formation(), self.read(), self.finish(), self.replay()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        e = {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}
        if self.S.get('safe'):
            e['safe'] = self.S['safe']
        return e

    def check(self):
        out, b, M, s = [], self.b, self.M, self.say
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if self.words[0]['start'] > 0.12:
            out.append(f"hook: the first word starts at {self.words[0]['start']:.2f} s (brief: within 0.12 s)")
        if self.shots[self.at['hook']]['time'][-1][1] >= M['finish.release'] - 0.2:
            out.append('hook: it shows the lay-up (the brief cuts before the outcome)')
        if not film('formation', M['corner.release']) - 0.35 <= s('corner') <= film('formation', M['corner.catch']) + 0.1:
            out.append('formation: the ball is not on its way to the corner while "corner" is said')
        k = self.shots[self.at['read']]['time']
        run = [clip_at_inv(k, x - self.t('read')) for x in (s('run'), s('out'))]
        if not all(M['out.X5'] <= y <= M['fake1.start'] + 0.05 for y in run):
            out.append('read: X5 is not running out while "run out" is said')
        if abs(film('read', M['fake1.start'] + self.S.get('fake_top', 0.21)) - s('contest.')) > 0.25:
            out.append('read: the first fake is not at its top on "contest"')
        if not M['drop.start'] - 0.05 <= clip_at_inv(k, s('drops') - self.t('read')) <= M['drop.end']:
            out.append('read: 5 is not dropping while "drops" is said')
        if abs(film('read', M['fake2.start']) - s('sells')) > 0.2:
            out.append('read: the second fake does not start on "sells"')
        if abs(film('read', M['feed.release']) - s('bounces')) > 0.15:
            out.append('read: the bounce pass does not leave on "bounces"')
        if film('finish', b.make) > s('one') + 0.1:
            out.append('finish: the ball is not in before "one step late"')
        if clip_at(self.shots[self.at['finish']]['time'], b.make) > self.d('finish') - 0.3:
            out.append('finish: the shot ends before the net has moved')
        V = {k: speeds(self.shots[self.at[k]]['time'], self.d(k)) for k in ORDER[:-1]}     # speed of every frame, on the curve of the renderer
        for kk, v in V.items():
            for lo, hi, what in ((0.02, 0.25, 'slow motion under 0.25 x'), (1.02, 99, 'faster than real'), *(((0.52, 99, 'replay not clearly slower than the play'),) if kk == 'replay' else ())):
                for i0, i1 in runs([lo < q < hi for q in v]):
                    if (i1 - i0) / FPS > (0.0 if lo >= 1 else 0.25 if lo < 0.1 else 0.1):
                        out.append(f'{kk}: {what} from {i0 / FPS:.2f} to {i1 / FPS:.2f} s ({min(v[i0:i1]):.2f}-{max(v[i0:i1]):.2f} x)')
        for kk in ('hook', 'formation'):
            if max(abs(q - 1) for q in V[kk]) > 0.02:
                out.append(f'{kk}: not real time')
        K = self.shots[self.at['read']]['time']                                     # passes and the lay-up at their real speed
        f0, f1 = int(clip_at(K, M['feed.release']) * FPS), int(self.d('read') * FPS) - 1
        if max(abs(q - 1) for q in V['read'][f0:f1]) > 0.02:
            out.append('read: the bounce pass is not at real speed')
        Kf = self.shots[self.at['finish']]['time']
        if max(abs(q - 1) for q in V['finish'][:int(clip_at(Kf, b.make) * FPS)]) > 0.02:
            out.append('finish: the lay-up is not at real speed')
        fr = [(i1 - i0) / FPS for i0, i1 in runs([q < 0.02 for q in V['read']])]
        if not fr or not 0.6 <= max(fr) <= 1.6:
            out.append(f'read: the pause at X5\'s decision lasts {max(fr) if fr else 0:.2f} s (brief: a brief pause)')
        if self.t('last') - self.q_at < 1.6:
            out.append('replay: the question is on screen for less than 1.6 s')
        if not 21.0 <= self.t('last') <= 27.0:
            out.append(f"the reel lasts {self.t('last'):.2f} s (brief: 21-27 s)")
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            L = q['text'].split('\n')
            if len(L) > 2 or any(not 3 <= len(x.split()) <= 6 for x in L) or max(map(len, L)) > 32:
                out.append(f"subtitle {q['text']!r}: at most two lines of 3-6 words (32 letters)")
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be said as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'X5_to_O3_at_corner_catch_m': dist(c['low'], c['ball'], M['corner.catch']),
                'X5_to_O5_at_feed_release_m': dist(c['low'], c['post'], M['feed.release']),
                'nearest_defender_to_O5_at_feed_catch_m': round(min(math.dist(b.at(x, M['feed.catch'])[:2], b.at(c['post'], M['feed.catch'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'X2_to_O5_at_layup_release_m': dist(c['middle'], c['post'], M['finish.release']),
                'feed_catch_to_rim_m': round(math.dist(b.at(c['post'], M['feed.catch'])[:2], T.HOOP[:2]), 2)}

    def timeline(self):
        return [{'shot': sh['cam']['beat'], 'film': [round(self.t(sh['cam']['beat']), 2), round(self.t(sh['cam']['beat']) + sh['duration'], 2)], 'play': [sh['time'][0][1], sh['time'][-1][1]],
                 'clock': 'shotClock' in sh} for sh in self.shots]


def speeds(K, d):
    """play seconds per film second, frame by frame, on the curve of the renderer"""
    from gev2.pieces.tactical21 import play_at
    n = int(round(d * FPS))
    return [(play_at(K, (i + 1) / FPS) - play_at(K, i / FPS)) * FPS for i in range(n)]


def runs(flags):
    """[from, to) of every run of True"""
    out, a = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and a is None:
            a = i
        elif not f and a is not None:
            out.append((a, i))
            a = None
    return out


def clip_at_inv(K, x):
    """play second at clip second x of a time table"""
    for (x0, y0), (x1, y1) in zip(K, K[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(1e-9, x1 - x0)
    return K[-1][1] if x > K[-1][0] else K[0][1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zb09.json')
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
