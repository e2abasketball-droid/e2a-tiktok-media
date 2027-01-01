#!/usr/bin/env python3
"""ZONE BUSTERS 11, DOUBLE LOW POST vs the 3-2 zone (owner brief 1 Jan 2027, E2A_ZB_11_Double_Low_Post). One play, one Nathaniel take, Graphics Engine V3.

    python3 tools/gev2/pieces/zb11.py tools/gev2/pieces/stories/zb11-double-low-post.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

PLAY    tools/gev2/tactics/scenarios/zb11/gev2-zb11.json (coverage zone32dlp): 1 reverses to 2, 2 finds 3 in the right corner, X5 closes out, the middle man X2
        drops to the ball-side block, 4 seals him high (blind side, a long pin), 5 crosses under 4 from the opposite block with X4 a stride behind, 3 threads
        the bounce pass inside, 5 finishes off the glass while X2 still has to come round the screen.
SHOTS   hook (0-1.6 s, in motion: X2 drops from the free-throw line into 4's seal, cut before the outcome, no header) - formation (elevated, ten men, a faint 3-2
        shape that goes at the first pass, real time) - seal (closer: MIDDLE DROPS, the screen bar, SEAL on the contact) - cross (CROSS CUT: 5 under 4, X4 a stride
        behind) - read (X2's decision: a short stop, free floor at the block, his way round the screen drawn hollow) - play (the pass on "pass", catch, glass, net,
        real time) - replay (more from above, same side, follows X2; the screen height; on the decision frame ONE short dashed line: if X4 follows 5, 4 turns
        and goes to the opposite block) - close (the question on screen, not voiced; the picture runs into the first frame of the hook: loop).
CLOCK   one forward play clock over formation -> seal -> cross -> read -> play (never back, never faster than real time, slow motion never under 0.25 x, stops are
        stops). The hook (the future), the replay and the close have no clock.
RULES   gold = attacker who matters, ice = defence; hollow = not happened yet; continuous line = cut, dashes = pass (and the one alternative read), bar = screen;
        never more than two graphics at once (titles count); titles are `headline` layers placed by tools/gev2/pieces/placement.py; nothing in the top 12 %,
        the bottom 20 % or the right 15 % of the picture.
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
from gev2.pieces.tactical21 import clip_at, follow, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'formation', 'seal', 'cross', 'read', 'play', 'replay', 'close', 'last']
CLOCKED = ('formation', 'seal', 'cross', 'read', 'play')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.05, 0.15, 0.215, 0.30)          # left, right (the buttons of the app: 15 %), top (titles), bottom (subtitles and the app's 20 %) kept free of players
CAST = {'point': 'O1', 'wing': 'O2', 'passer': 'O3', 'screener': 'O4', 'cutter': 'O5', 'middle': 'X2', 'low': 'X4', 'corner': 'X5'}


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
        four = [c['screener'], c['middle'], c['cutter'], c['low']]
        a = C['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 0.8, 1.6, 2.4], rim=True), a[0], a[1], a[2], SAFE, rest=self.rest('main', 0.45))
        a = C['seal']
        self.SEAL = T.fit(b.crowd(four, [M['seal.set'] - 0.35, M['seal.set'], M['contact.seal'], M['contact.seal'] + 0.25], rim=True), a[0], a[1], a[2], SAFE, rest=self.rest('seal', 0.4))
        kb = set(S.get('keep_ball', []))                                    # opt-in (story keep_ball): these shots also keep the passer and the ball in the picture
        a = C['cross']
        self.CUT = T.fit(b.crowd(four + ([c['passer']] if 'cross' in kb else []), [M['contact.seal'] + 0.15, (M['contact.seal'] + M['inside.release']) / 2, M['inside.release'] - 0.2], rim=True, ball='cross' in kb), a[0], a[1], a[2], SAFE, rest=self.rest('cross', 0.4))
        a = C['read']
        self.READ = T.fit(b.crowd(four + ([c['passer']] if 'read' in kb else []), [M['inside.release'] - 0.7, M['inside.release'] - 0.2], rim=True, ball='read' in kb, extra=self.ring_pts()), a[0], a[1], a[2], SAFE, rest=self.rest('read', 0.45))      # X2, the screen, the free floor (without keep_ball the corner comes with the pass)
        a = C['win']
        self.WIN = T.fit(b.crowd([c['passer'], c['cutter'], c['middle'], c['low']], [M['inside.release'] - 0.2, M['inside.catch'], M['finish.release'], b.make], rim=True), a[0], a[1], a[2], SAFE, rest=self.rest('win', 0.4))
        self.FINISH = None
        if C.get('finish'):                                                  # after the pass the camera leans in on the finish, part of the way (story cams.finish = [yaw, pitch, fov, share])
            a = C['finish']
            F = T.fit(b.crowd([c['cutter'], c['middle'], c['low']], [M['inside.catch'], M['finish.release'], b.make], rim=True), a[0], a[1], a[2], SAFE, rest=self.rest('finish', 0.4))
            v = T.vec(self.WIN) + (T.vec(F) - T.vec(self.WIN)) * float(a[3])
            self.FINISH = T.rig(v)
        a = C['hook']
        self.p_hook = round(M['drop.X2'] + S.get('hook_from', 0.16), 4)          # the middle man still on the free-throw line
        self.HOOK = T.fit(b.crowd([c['screener'], c['middle'], c['cutter']], [self.p_hook, M['seal.set'], M['contact.seal'], M['contact.seal'] + 0.1], rim=True), a[0], a[1], a[2], SAFE, rest=self.rest('hook', 0.4))

    # ---- helpers
    def rest(self, k, default):
        """where the group sits in the free band of the picture when the width decides the distance (story `rest`: 0 low .. 1 high)"""
        return float(self.S.get('rest', {}).get(k, default))

    def ring_pts(self, n=12):
        """the free-floor ring of the read (centre = the catch, radius story free_r): all of it has to stay inside the safe area"""
        p, r = self.spot(), self.S.get('free_r', 1.05) + 0.06
        return [[p[0] + r * math.cos(2 * math.pi * k / n), p[1] + r * math.sin(2 * math.pi * k / n), 0.0] for k in range(n)]

    def spot(self):
        """where the cutter catches: the free floor at the ball-side block"""
        return self.pos(self.c['cutter'], self.M['inside.catch'])

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        role = self.S.get('roles', {}).get(k, role)                          # opt-in (story roles): the camera role a shot is judged by, e.g. the formation is a wide shot
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K, g=None):
        """time keys of a shot. The renderer draws its clock as a monotone cubic through the keys (vfx/time.ts playAt = tactical21.play_at): a stop or a change
        of speed bends the whole neighbouring run (a 1x run out of a stop overshoots to ~1.5x). Guard keys g s on each side of every inner key keep every
        run straight; the change happens inside +-g (story `guard`, default 0.1 s)"""
        g = self.S.get('guard', 0.1) if g is None else g
        K = [[float(x), float(y)] for x, y in K]
        out = [K[0]]
        for i in range(1, len(K)):
            (x0, y0), (x1, y1) = K[i - 1], K[i]
            v = (y1 - y0) / max(1e-9, x1 - x0)
            if g > 0 and x1 - x0 > 3 * g:
                if i > 1:
                    out.append([x0 + g, y0 + v * g])
                if i < len(K) - 1:
                    out.append([x1 - g, y1 - v * g])
            out.append(K[i])
        return [[round(x, 4), round(y, 4)] for x, y in out]

    def w(self, k):
        t0 = self.t(k)
        return lambda s, *q, **kw: self.say(s, *q, **kw) - t0

    def loop_cam(self):
        """ONE slow camera move over close + hook, cut in two: the close is its first part, the hook the rest, so the last frame of the reel is the pose of the first"""
        dc, dh = self.d('close'), self.d('hook')
        L = T.moves(self.HOOK, [], dc + dh, push=self.S.get('hook_push', 0.003))
        n = int(round(dc * FPS))
        return [dict(k) for k in L[:n + 1]], [{**k, 'at': round(k['at'] - dc, 4)} for k in L[n:]]

    def label(self, who, text, a, z, role='defence'):
        return {'text': text, 'on': who, 'clip': [round(a, 3), round(z, 3)], 'px': 56, 'role': role, 'in': 0.16, 'out': 0.16}

    # ---- 1 the hook: in motion from the first frame, the middle man drops from the free-throw line into Four's seal; cut on the contact, before any outcome
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        p1 = round(M['contact.seal'] + self.S.get('hook_past', 0.10), 4)
        K = self.seg([[0, self.p_hook], [d, p1]])
        assert (p1 - self.p_hook) / d <= 1.0
        fl = [self.ring([c['middle']], 'helper', 0.15, d - 0.3, 0.2, 0.2),
              {'painter': 'screen', 'args': {'id': c['screener'], 'on': c['middle'], 'color': GOLD}, 'clip': [round(clip_at(K, M['seal.set']) - 0.05, 3), round(d, 3)], 'in': 0.12, 'out': 0.0}]
        self.add('hook', K, self.loop_cam()[1], 'socialV21', 'hero',
                 'the teaser, in motion from frame one: the middle man leaves the free-throw line for the ball-side block and runs into Four, who is set and seals him; '
                 'cut on the contact, the pass and the basket are not shown (no clock: it is the future)',
                 [{'ids': [c['screener'], c['middle']], 't0': self.p_hook, 't1': p1}], floor=fl, calm=[self.calm([c['screener'], c['middle'], c['cutter']], 0.0, d + 0.3, 0.5)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation: ten men from above, real time; the 3-2 drawn faintly and gone at the first pass; the two passes as dashes
    def formation(self):
        b, c, d, M = self.b, self.c, self.d('formation'), self.M
        to = min(d, self.S.get('formation_to', d))                            # play time at the end of the formation: real time, or a touch slower (never a freeze)
        K = self.seg([[0, 0.0], [d, to]])
        self.formation_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        z = [self.pos(x, 0.0) for x in ('X1', 'X2', 'X3', 'X5', 'X4')]
        fade = cc(M['reverse.release'])
        fl = [{'painter': 'zone', 'args': {'poly': z, 'color': ICE, 'fill': 0.10, 'width': 0.035}, 'clip': [0.0, round(fade + 0.05, 3)], 'in': 0.0, 'out': 0.35},
              self.line(c['point'], self.pos(c['wing'], M['reverse.catch']), fade - 0.04, cc(M['reverse.catch']) + 0.25, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3),
              self.line(c['wing'], self.pos(c['passer'], M['corner.catch']), cc(M['corner.release']) - 0.04, d, WHITE, 0.05, dash=[0.26, 0.2], draw=0.35)]
        self.add('formation', K, T.moves(self.MAIN, [], d, push=0.002), 'tacticalV21', 'tactical',
                 'ten men from above, basket up: 1-2-3 against the 3-2 (faint shape, gone at the first pass); the reversal, X3 out to 2, the pass to the corner',
                 [{'ids': ALL, 't0': 0.0, 't1': d}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='after the hook: the possession from its first pass, under the main camera')

    # ---- 3 the seal: MIDDLE DROPS, then the screen bar and SEAL on the contact; "set" on the set, the contact on "arrives"
    def seal(self):
        b, c, d, M = self.b, self.c, self.d('seal'), self.M
        w = self.w('seal')
        p0 = self.formation_end
        s_at, h_at = w('set') + 0.08, w('arrives.') + 0.15
        k = (M['contact.seal'] - M['seal.set']) / (h_at - s_at)
        p1 = round(M['contact.seal'] + (d - h_at) * k, 4)
        K = self.seg([[0, p0], [s_at, M['seal.set']], [h_at, M['contact.seal']], [d, p1]])
        self.seal_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'screen', 'args': {'id': c['screener'], 'on': c['middle'], 'color': GOLD}, 'clip': [round(cc(M['seal.set']) - 0.02, 3), round(d, 3)], 'in': 0.12, 'out': 0.2}]
        self.add('seal', K, T.moves(self.SEAL, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'closer: the ball is in the corner, the middle man drops to protect the block, Four is set before he arrives and seals him high (legal, still, blind side)',
                 [{'ids': [c['screener'], c['middle'], c['cutter']], 't0': p0, 't1': p1}], floor=fl,
                 labels=[self.label(c['middle'], 'X2', 0.02, s_at - 0.06)],
                 calm=[self.calm([c['screener'], c['middle'], c['cutter'], c['low']], 0.0, d + 0.3, 0.45)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],
                 again='the possession goes on, closer: the corner, the drop and the seal')

    # ---- 4 the cross cut: Five leaves the opposite block under Four, X4 a stride behind
    def cross(self):
        b, c, d, M = self.b, self.c, self.d('cross'), self.M
        w = self.w('cross')
        p0 = self.seal_end
        p1 = round(p0 + d * self.rate(), 4)
        K = self.seg([[0, p0], [d, p1]])
        self.cut_end = K[-1][1]
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': p0, 'to': M['inside.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(max(0.05, w('Watch') - 0.1), 3), round(d, 3)], 'in': 0.3, 'out': 0.2}]
        self.add('cross', K, T.moves(self.CUT, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'the cross cut: Five runs from the opposite block along the baseline under Four, X4 follows a stride behind, X2 is still on Four\'s back',
                 [{'ids': [c['cutter'], c['screener'], c['middle'], c['low']], 't0': p0, 't1': p1}], floor=fl,
                 calm=[self.calm([c['screener'], c['middle'], c['cutter'], c['low']], 0.0, d + 0.3, 0.45)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],
                 again='the possession goes on: the cut under the screen')

    def rate(self):
        """slow motion of cut + read + the start of play: the same speed all the way, so that the pass leaves the hands on "pass" after one short stop"""
        M, stop = self.M, self.S.get('read_stop', 0.9)
        f0 = self.t('cross')
        go = self.say('pass') - f0                                          # film seconds from the start of `cross` to "pass"
        r = (M['inside.release'] - self.seal_end) / (go - stop)
        assert r >= 0.25, f'slow motion {r:.3f} x under 0.25 x: lengthen the play or shorten the stop'
        return r

    # ---- 5 X2's decision: a short stop, the free floor at the block and his way round the screen (hollow, not happened yet)
    def read(self):
        b, c, d, M = self.b, self.c, self.d('read'), self.M
        w = self.w('read')
        r, stop = self.rate(), self.S.get('read_stop', 0.9)
        p0 = self.cut_end
        a0 = max(0.3, w('has') - 0.1)                                       # the picture stops on "has to go around"
        f = round(p0 + a0 * r, 4)
        K = self.seg([[0, p0], [a0, f], [a0 + stop, f + 0.002], [d, f + 0.002 + (d - a0 - stop) * r]])
        self.read_end = K[-1][1]
        spot = self.spot()
        # the free floor at the block and the name of the man who has to decide (X2 stays on Four's hip: his way round is not in the play, so it is not drawn)
        fl = [{'painter': 'zone', 'args': {'at': spot, 'r': self.S.get('free_r', 1.05), 'fill': 0.28, 'width': 0.05}, 'clip': [round(a0 - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.2, 'beat': 'advantage'}]
        lab = [{**self.label(c['middle'], 'X2', a0 - 0.05, min(d - 0.05, a0 + stop + 0.6)), **self.S.get('read_label', {})}]
        kb = 'read' in self.S.get('keep_ball', [])                          # opt-in: the passer and the ball stay in the picture of the decision
        self.add('read', K, T.moves(self.READ, [], d, push=0.002), 'tacticalV21', 'tactical',
                 'X2 on Four\'s hip: to get to the block he has to go round the screen; a short stop on his decision, the free floor at the block, his name under him'
                 + ('; the passer with the ball in the corner, so the lane from him to the free floor is in the picture' if kb else ''),
                 [{'ids': [c['screener'], c['middle'], c['cutter'], c['low']] + ([c['passer']] if kb else []), 't0': p0, 't1': self.read_end}], floor=fl, labels=lab,
                 calm=[self.calm([c['screener'], c['middle'], c['cutter'], c['low']], 0.0, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],
                 again='the same play second, closer: X2 has to decide')

    # ---- 6 pass + finish, one shot: the pass leaves the hands on "pass", then real time: catch on "inside", off the glass, the net on "finishes"
    def play(self):
        b, c, d, M = self.b, self.c, self.d('play'), self.M
        w = self.w('play')
        p0 = self.read_end
        go = w('pass') + self.S.get('pass_late', 0.0)
        p1 = round(min(M['inside.release'] + (d - go), b.play['duration'] - 0.05), 4)
        K = self.seg([[0, p0], [go, M['inside.release']], [d, p1]])
        cc = lambda t: clip_at(K, t)
        fl = [self.line(c['passer'], self.spot(), go - 0.05, cc(M['inside.catch']) + 0.3, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3)]
        cam = T.moves(self.WIN, [(cc(M['inside.release']) + 0.1, cc(b.make), self.FINISH)] if self.FINISH else [], d, push=0.0 if self.FINISH else 0.004)
        self.add('play', K, cam, 'tacticalV21', 'tactical',
                 'one picture, real time from the pass: Three threads the bounce pass past X5, Five catches at the block, X2 comes round the screen too late, lay-up off the glass, the net',
                 [{'ids': [c['passer'], c['cutter'], c['middle']], 't0': M['inside.release'] - 0.2, 't1': b.make}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'contact'], again='the stop is over: pass and basket')

    # ---- 7 the replay: more from above, same side, it follows X2; the screen height; the decision frame with ONE short dashed line (the other read)
    def replay(self):
        b, c, d, M, S = self.b, self.c, self.d('replay'), self.M, self.S
        R = S['replay']
        p0, fz = R['from'], R['freeze']
        a1, a2 = R['slow_to'], R['freeze_at']
        K = self.seg([[0, p0], [a1, R['slow_play']], [a2, fz], [a2 + R['stop'], fz + 0.002], [d, R['to']]])
        a = S['cams']['replay']
        cam = T.moves(T.fit(b.crowd([c['screener'], c['middle'], c['cutter'], c['low']], [p0, fz, R['to']], rim=True, extra=[R['alt_to'] + [0.0]]), a[0], a[1], a[2], SAFE, rest=0.12), [], d, push=0.002)
        four = self.pos(c['screener'], fz)
        fl = [{'painter': 'screen', 'args': {'id': c['screener'], 'on': c['middle'], 'color': GOLD}, 'clip': [0.1, round(a2 - 0.05, 3)], 'in': 0.15, 'out': 0.2},
              self.line(four, R['alt_to'], a2 + 0.02, a2 + R['stop'] + 0.35, GOLD, 0.05, dash=[0.2, 0.16], draw=0.35)]
        self.add('replay', K, cam, 'tacticalV21', 'aerial',
                 'the replay, more from above and from the same side: it follows X2 on Four\'s back (the height of the screen), stops on the decision frame where ONE short '
                 'dashed line shows the other read (if X4 follows Five, Four turns and goes to the opposite block), then the pass is caught',
                 [{'ids': [c['screener'], c['middle'], c['cutter'], c['low']], 't0': p0, 't1': R['to']}], floor=fl,
                 labels=[{**self.label(c['middle'], 'X2', R['label_from'], a2 - 0.1), **R.get('label_place', {}).get('X2', {})}, {**self.label(c['low'], 'X4', a2 + 0.02, a2 + R['stop'] + 0.2), **R.get('label_place', {}).get('X4', {})}],
                 calm=[self.calm([c['screener'], c['middle'], c['cutter'], c['low']], 0.0, d + 0.3, 0.5)], look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed', 'contact'], again='the replay, marked REPLAY: the decisive seconds again from above')

    # ---- 8 the close: the question on screen (not voiced); the picture runs into the first frame of the hook, same camera: the loop
    def close(self):
        b, c, d = self.b, self.c, self.d('close')
        sp = self.S.get('close_speed', 0.5)
        K = self.seg([[0, self.p_hook - d * sp], [d, self.p_hook]])
        self.add('close', K, self.loop_cam()[0], 'socialV21', 'hero',
                 'the close: the question stands on the picture; the ball goes to the corner again and the picture ends on the first frame of the hook (loop)',
                 [{'ids': [c['middle'], c['screener']], 't0': K[0][1], 't1': K[-1][1]}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'],
                 again='the loop: the first picture of the reel comes again')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        P = S.get('plates', {})                                                # V3 broadcast plate (navy, gold edge) per title; default none
        H = lambda lines, t0, t1, auto, k=None: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': bool(P.get(k, False)), 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **({'xmax': S['title_xmax']} if 'title_xmax' in S else {}), **k}      # opt-in title_xmax: px no title may pass on the right
        sl = self.shots[self.at['seal']]['time']
        s_at = t('seal') + clip_at(sl, self.M['seal.set'])
        fm = self.shots[self.at['formation']]['time']
        d_at = t('formation') + clip_at(fm, self.M['drop.X2'] + S.get('drop_title', -0.12))        # MIDDLE DROPS comes with the drop itself (formation), stays to the set
        L = [H(Ti['drop'], d_at, s_at - 0.06, A(size=70, min=48), 'drop'),
             H(Ti['seal'], s_at + 0.02, t('cross') - 0.05, A(size=80, min=52), 'seal'),
             H(Ti['cut'], t('cross') + 0.12, s('block.', 'block.') + 0.05, A(size=70, min=48), 'cut'),
             H(Ti['question'], t('close') + S.get('question_in', 0.1), t('last') - 0.08, A(**{'size': 76, 'min': 46, 'min_dur': 1.6, 'fallback': {'lines': Ti['question'], 'size': 60, 'min': 44}, **S.get('question_auto', {})}), 'question')]
        L.append({'type': 'replay', 't0': round(t('replay') + 0.08, 3), 't1': round(t('replay') + S['replay'].get('label_for', 1.4), 3), 'args': {'label': 'REPLAY'}})
        e = S['end']
        L.append({'type': 'mark', 't0': round(t('close') + e.get('mark_in', 0.2), 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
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
        self.hook(), self.formation(), self.seal(), self.cross(), self.read(), self.play(), self.replay(), self.close()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M = [], self.b, self.M
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        last = None
        for k in CLOCKED:                                                   # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if abs(film('seal', M['seal.set']) - self.say('set')) > 0.25:
            out.append('seal: Four is not set on "set"')
        if abs(film('seal', M['contact.seal']) - self.say('arrives.')) > 0.45:
            out.append('seal: the contact is not on "arrives"')
        if abs(film('play', M['inside.release']) - self.say('pass')) > 0.2:
            out.append('play: the ball does not leave the hands on "pass"')
        if film('play', M['inside.catch']) > self.say('inside', 'inside') + 0.15:
            out.append('play: the catch comes after "inside"')
        if film('play', b.make) > self.say('finishes', 'finishes') + 0.2:
            out.append('play: the ball is not through the net by "finishes"')
        if clip_at(self.shots[self.at['play']]['time'], b.make) > self.d('play') - 0.3:
            out.append('play: the shot ends before the net has moved')
        g = self.S.get('guard', 0.1)
        for kk in ('hook',) + CLOCKED + ('replay', 'close'):              # speeds on the curve the renderer draws (monotone cubic), frame by frame
            K, slow, fast = self.shots[self.at[kk]]['time'], [], []
            sec = [(y1 - y0) / max(1e-9, x1 - x0) for (x0, y0), (x1, y1) in zip(K, K[1:])]
            ramps = [(K[i][0], sec[i - 1], sec[i]) for i in range(1, len(K) - 1) if abs(sec[i] - sec[i - 1]) > 0.02]
            for i in range(int(round(self.d(kk) * FPS))):
                x0, x1 = i / FPS, (i + 1) / FPS
                v = (play_at(K, x1) - play_at(K, x0)) * FPS
                near = [(a, b) for x, a, b in ramps if x0 < x + g + 1e-6 and x1 > x - g - 1e-6]
                lo, hi = (0.25, 1.1) if not near else (min([0.25] + [0.75 * u for a, b in near for u in (a, b) if u > 0.02]), max(1.1, 1.35 * max(max(a, b) for a, b in near)))
                if 0.02 < v < lo and not any(min(a, b) <= 0.02 for a, b in near):
                    slow.append((x0, v))
                if v > hi:
                    fast.append((x0, v))
            if slow:
                out.append(f'{kk}: slow motion under 0.25 x on {len(slow)} frames (min {min(v for _, v in slow):.2f} x at {slow[0][0]:.2f} s)')
            if fast:
                out.append(f'{kk}: faster than real on {len(fast)} frames (max {max(v for _, v in fast):.2f} x at {fast[0][0]:.2f} s)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            lines = q['text'].split('\n')
            if len(lines) > 2 or max(map(len, lines)) > 32:
                out.append(f"subtitle too long: {q['text']!r}")
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        q = next((x for x in self.layers() if x['type'] == 'headline' and x['args']['lines'] == self.S['titles']['question']), None)
        if q is None or q['t1'] - q['t0'] < 1.6:
            out.append('the closing question is on screen for less than 1.6 s')
        total = self.cut['last'] / FPS
        if not 21.0 <= total <= 27.0:
            out.append(f'the reel lasts {total:.2f} s (brief: 21-27 s)')
        if self.say('When') > 0.12:
            out.append('the first word comes after 0.12 s')
        h, cl = self.shots[self.at['hook']], self.shots[self.at['close']]
        if abs(h['time'][0][1] - cl['time'][-1][1]) > 0.02:
            out.append('close: the last picture is not the first one of the hook (loop)')
        return out

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'X2_to_cutter_at_catch_m': dist(c['middle'], c['cutter'], M['inside.catch']),
                'X4_to_cutter_at_catch_m': dist(c['low'], c['cutter'], M['inside.catch']),
                'X2_to_screener_at_pass_m': dist(c['middle'], c['screener'], M['inside.release']),
                'nearest_defender_at_catch_m': round(min(math.dist(b.at(x, M['inside.catch'])[:2], b.at(c['cutter'], M['inside.catch'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'catch_to_rim_m': round(math.dist(b.at(c['cutter'], M['inside.catch'])[:2], T.HOOP[:2]), 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zb11.json')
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
