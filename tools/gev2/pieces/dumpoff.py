#!/usr/bin/env python3
"""ZONE BUSTERS 10, WEAKSIDE DUMP-OFF vs 3-2 (owner brief 1 Jan 2027, E2A_ZB_10_Weakside_Dump-Off). One play (gev2-zb10, coverage zone32dump), one voice take, Graphics Engine V3.
Reusable for any post feed read against a zone whose low man crosses: the moments come from the play marks, the time tables and cameras from the story.

    python3 tools/gev2/pieces/dumpoff.py tools/gev2/pieces/stories/zb10-weakside-dump-off.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

SHOTS  hook   0-1.6 s in motion: X4 steps up to Five, Four slips behind him, the short pass between the bigs under the rim is caught; cut before the finish, no header.
       form   elevated formation, ten men: a faint 3-2 drawn on the five defenders (rings and thin links, one idea) fades at the first pass; 1 -> 2 -> 3 at real speed.
       feed   the ball side: the corner feeds Five on "feed" (FEED FIVE); the picture slows into the freeze as X4 leaves his man.
       read   frozen 1.4 s on X4's decision (threat, X4 and his way across the lane, the man he leaves; HELP COMES), then 0.4x: X4 crosses on "crossing the lane", Four's free
              floor grows, X4 commits, Four leaves on "commits".
       finish real speed: the quick pass across the rim on "pass" (EXTRA PASS), the two-hand finish on "Four finishes", X4 turning to recover.
       replay more from above, same side, REPLAY: X4 followed, Four WAITS until X4 is turned to Five, the decision frame frozen with the alternative (X1 dropping early,
              One lit open on the left, ONE dashed line), then the finish at half speed.
       card   the hook's camera, "Who has the next rotation?" (2 s, not voiced); its last frame runs into the first frame of the hook: the reel loops.
RULES  as shortroll.py / shortroll2.py: gold = attack, ice = defence, hollow = not yet happened, dashes = passes only, two graphics at most (a title counts), titles placed by
       tools/gev2/pieces/placement.py (never over players, ball, rim, trajectories); one forward play clock in the main action; no shot clock on screen.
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
ORDER = ['hook', 'form', 'feed', 'read', 'finish', 'replay', 'card', 'last']
CLOCKED = ('form', 'feed', 'read', 'finish')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.05, 0.15, 0.2, 0.28)          # left, right, top, bottom kept free by the camera: titles above, subtitles below, the app's buttons on the right (brief: 12 / 20 / 15 %)
ZONE_LINKS = [('X1', 'X2'), ('X2', 'X3'), ('X4', 'X5')]
DASH = [0.26, 0.2]


def soft(K, w=0.15, step=1 / 15):
    """dense keys for the renderer's monotone curve (vfx/time.ts playAt): the designed piecewise-linear map, every corner rounded by a running mean over +-w seconds
    (C1: a freeze eases out, a slow motion eases into real speed), exact wherever a key is more than w away from a corner. Two keys (one speed) stay two keys"""
    if len(K) <= 2 or w <= 0:
        return [[round(x, 4), round(y, 4)] for x, y in K]
    xs, ys = np.array([k[0] for k in K], float), np.array([k[1] for k in K], float)
    s0, s1 = (ys[1] - ys[0]) / (xs[1] - xs[0]), (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    lin = lambda c: np.where(c < xs[0], ys[0] + s0 * (c - xs[0]), np.where(c > xs[-1], ys[-1] + s1 * (c - xs[-1]), np.interp(c, xs, ys)))
    n = int(round(xs[-1] / step))
    C = sorted(set([round(i * xs[-1] / n, 4) for i in range(n + 1)]))
    u = np.linspace(-w, w, 121)
    out = [[c, float(np.trapezoid(lin(c + u), u) / (2 * w))] for c in C]
    for i in range(1, len(out)):                                                       # never backwards (rounding)
        out[i][1] = max(out[i][1], out[i - 1][1])
    return [[round(c, 4), round(p, 4)] for c, p in out]


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.late = self.say('commits.')                                           # the words of the finish come after this one ("One", "pass", "Four", "and")
        self.b = RD.Branch(S['play'], anim)
        self.cut = S['cut']
        self.order = [k for k in ORDER if k in self.cut]
        assert self.order == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        self.Kd = {k: [[round(x, 4), round(y, 4)] for x, y in v] for k, v in S['time'].items()}          # the designed maps (film s of the shot, play s)
        for k in ORDER[:-1]:
            assert abs(self.Kd[k][-1][0] - self.d(k)) < 0.02, f'time table of {k} ends at {self.Kd[k][-1][0]} s, the shot lasts {self.d(k):.3f} s'
            self.Kd[k][-1][0] = round(self.d(k), 4)
        self.K = {k: soft(v, S.get('soft', 0.15)) for k, v in self.Kd.items()}                              # what the renderer gets
        b, M, C = self.b, self.M, S['cams']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 0.9, 1.8, self.K['form'][-1][1]], rim=True), *C['main'], SAFE, rest=S.get('main_rest', 0.35))
        self.FEED = T.fit(b.crowd(['O3', 'O5', 'X5', 'X3', 'X2', 'X4'], [self.K['feed'][0][1], M['feed.release'], M['feed.catch'], self.K['feed'][-1][1]], rim=True), *C['feed'], SAFE, rest=0.12)
        self.READ = T.fit(b.crowd(['O5', 'O4', 'X4', 'X1'], [self.K['read'][0][1], 4.1, 4.5, M['step.start'], self.K['read'][-1][1]], rim=True, ball=True), *C['read'], SAFE, rest=0.12)
        self.WIN = T.fit(b.crowd(['O5', 'O4', 'X4', 'X1', 'X2'], [self.K['finish'][0][1], M['dump.catch'], M['finish.takeoff'], b.make, M['finish.land']], rim=True), *C['finish'], SAFE, rest=0.12)
        self.TOP = T.fit(b.crowd(['O5', 'O4', 'X4', 'X1', 'O1'], [self.K['replay'][0][1], M['step.start'], M['dump.release'], b.make, self.K['replay'][-1][1]], rim=True), *C['replay'], SAFE, rest=0.15)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        s.pop('shotClock', None)
        s['play'] = {q: v for q, v in s['play'].items() if q != 'shotClock'}      # the clock stays dark (World.ts clockAt) ...
        if k in CLOCKED:                                                          # ... except in the main action: ONE forward play clock, never back (as V002)
            s['shotClock'] = self.S.get('shot_clock', 17)
        return s

    def film(self, k, p):
        """film second at which shot k shows play second p"""
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    def holds(self, K):
        """the frozen stretches of a time table: [(film s from, to)] of the shot"""
        return [(x0, x1) for (x0, y0), (x1, y1) in zip(K, K[1:]) if x1 - x0 > 0.05 and (y1 - y0) / (x1 - x0) < 0.02]

    # ---- 1 the hook: in motion, the short pass between the bigs, cut on the catch (the future: no clock, no header)
    def hook(self):
        b, d, M = self.b, self.d('hook'), self.M
        K = self.K['hook']
        a = self.S['cams']['hook']
        cc = lambda t: clip_at(K, t)
        sf = (0.06, 0.15, 0.2, 0.27)
        need = [(0, {'ids': ['O5', 'X4', 'O4'], 'ball': True, 'rim': True, 'safe': sf, 'rest': 0.25}),
                (cc(M['dump.catch']), {'ids': ['O5', 'O4', 'X4'], 'ball': True, 'rim': True, 'safe': sf, 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        self.hook_cam = cam
        self.add('hook', K, cam, 'socialV21', 'tactical', 'in motion from the first frame: X4 steps up to Five, Four slips in behind him, the short pass between the bigs under the rim is caught; '
                 'cut before the finish (the future: no clock, no header)', [{'ids': ['O5', 'X4', 'O4'], 't0': K[0][1], 't1': K[-1][1]}],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation from above: the 3-2 drawn faint, gone at the first pass; 1 -> 2 -> 3 at real speed
    def form(self):
        d, M = self.d('form'), self.M
        K = self.K['form']
        cc = lambda t: clip_at(K, t)
        r1 = cc(M['first.release'])
        fl = [self.ring(['X1', 'X2', 'X3', 'X4', 'X5'], 'defender', 0.05, r1 + 0.05, 0.3, 0.4)]
        fl += [self.line(p, q, 0.12 + 0.08 * i, r1 + 0.05, ICE, 0.028, [], 0.45) for i, (p, q) in enumerate(ZONE_LINKS)]     # thin whole links: the shape of the zone
        for q in fl:
            q['beat'] = 'zone'                                                                                          # the five rings and links are ONE idea
        fl += [self.line('O1', 'O2', r1 - 0.05, cc(M['first.catch']) + 0.3, WHITE, 0.04, DASH, 0.3),
               self.line('O2', 'O3', cc(M['corner.release']) - 0.05, min(d, cc(M['corner.catch']) + 0.3), WHITE, 0.04, DASH, 0.3)]
        self.add('form', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'wide',
                 'elevated, ten men: the 3-2 drawn faint on the five defenders until the first pass; one to two, two to the corner at real speed; X3 chases, X2 sinks, X5 goes out to the corner',
                 [{'ids': ALL, 't0': K[0][1], 't1': K[-1][1]}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'size'])       # size: the brief's formation shot, all ten in 9:16, about 5 % of the height each

    # ---- 3 the feed: the ball side, the pass to Five on "feed"; the picture slows into the freeze as X4 leaves his man
    def feed(self):
        d, M = self.d('feed'), self.M
        K = self.K['feed']
        cc = lambda t: clip_at(K, t)
        fl = [self.line('O3', self.pos('O5', M['feed.catch']), cc(M['feed.release']) - 0.05, cc(M['feed.catch']) + 0.3, WHITE, 0.045, DASH, 0.3)]
        self.add('feed', K, T.moves(self.FEED, [], d, push=0.004), 'tacticalV21', 'wide',
                 'the ball side: the corner feeds Five on the block as "feed" is said; the low defender of the other side starts to cross; the picture slows into the freeze',
                 [{'ids': ['O3', 'O5', 'X5', 'X4'], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm(['O3', 'O5', 'X4', 'O4', 'X5', 'X2'], 0.0, d + 0.3, 0.4)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'])

    # ---- 4 the read: frozen on X4's decision, then 0.4x: he crosses, commits, Four waits and leaves
    def read(self):
        d, M = self.d('read'), self.M
        K = self.K['read']
        go = self.holds(self.Kd['read'])[0][1]                                                                          # the picture runs again
        off = min(d, self.say('One', a=self.late) - self.t('read') - 0.08)                                                  # gone before EXTRA PASS comes: two graphics at most
        fl = [{'painter': 'helpCommit', 'args': {'d': 'X4', 'man': 'O4', 't0': M['feed.catch'], 't1': 4.95, 'ball': 'O5'}, 'clip': [0.08, round(off, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'room', 'args': {'id': 'O4', 'max': 3.0}, 'clip': [round(go + 0.02, 3), round(off, 3)], 'in': 0.3, 'out': 0.15}]
        self.add('read', K, T.moves(self.READ, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'frozen on X4\'s decision: the threat (Five with the ball), X4 and his way across the lane drawn hollow, the man he leaves; then slow: he crosses, commits to Five, '
                 'Four\'s free floor grows and Four leaves as X4 commits', [{'ids': ['O5', 'X4', 'O4'], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm(['O5', 'X4', 'O4', 'X1'], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the moment the hook came from, now with the play clock, slow, to see the read')

    # ---- 5 the finish: real speed, the pass across the rim on "pass", two hands, X4 turns to recover
    def finish(self):
        b, d, M = self.b, self.d('finish'), self.M
        K = self.K['finish']
        cc = lambda t: clip_at(K, t)
        fl = [self.line('O5', self.pos('O4', M['dump.catch']), cc(M['dump.release']) - 0.05, cc(M['dump.catch']) + 0.3, WHITE, 0.045, DASH, 0.25)]
        self.add('finish', K, T.moves(self.WIN, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'one picture at real speed: the quick pass across the rim, Four catches behind X4 and finishes with two hands before X1 gets there; X4 turns to recover',
                 [{'ids': ['O5', 'O4', 'X4'], 't0': K[0][1], 't1': b.make}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the pass the hook stopped on, now it goes on to the basket')

    # ---- 6 the replay: from above, X4 followed, Four waits, the decision frame with the alternative, the finish at half speed
    def replay(self):
        b, d, M = self.b, self.d('replay'), self.M
        K = self.K['replay']
        cc = lambda t: clip_at(K, t)
        dec0, dec1 = self.holds(self.Kd['replay'])[0]                                                                  # the decision frame
        lab = self.S.get('replay_label', 1.0)                                                                           # REPLAY stands until here
        left = cc(M['step.start'])                                                                                      # Four leaves
        o4 = self.pos('O4', M['step.start'])
        # the other read: ONE dashed line, in the air (fx passArc = an option pass over the top, from the ball in Five's hands to One's hands, thin drop line at One).
        # On the floor the 5 -> 1 line ran through X1 and past X2 as the replay camera sees them (a standing body covers ~0.95 m of floor toward the basket: 0.02 / 0.19 m),
        # and a bow only traded one defender for the other. lock 99: an option that is not taken fades to 22 % once `lock` has passed; this one stays white all its life.
        alt = {'fx': 'passArc', 'args': {'from': 'O5', 'to': 'O1', 'taken': False, 'lock': 99}, 'clip': [round(dec0 + 0.05, 3), round(dec1, 3)], 'in': 0.15, 'out': 0.25, 'beat': 'alt'}
        fl = [dict(self.ring(['X4'], 'helper', 0.05, min(d, cc(b.make) + 0.2), 0.3, 0.3), beat='x4'),
              {'painter': 'floorWord', 'args': {'at': [round(o4[0] + 1.35, 2), round(o4[1] - 0.75, 2)], 'text': 'WAIT', 'size': 0.5}, 'clip': [round(lab + 0.02, 3), round(left + 0.05, 3)], 'in': 0.2, 'out': 0.2, 'beat': 'o4'},
              dict(self.ring(['O1'], 'open', dec0 + 0.15, dec1, 0.3, 0.2), beat='alt'),
              {'painter': 'ghostRoute', 'args': {'id': 'X1', 'from': play_at(self.Kd['replay'], dec0), 'to': 6.4, 'color': ICE, 'k': 0.6}, 'clip': [round(dec0, 3), round(dec1, 3)], 'in': 0.3, 'out': 0.2, 'beat': 'alt'}]
        self.add('replay', K, T.moves(self.TOP, [], d, push=0.002), 'tacticalV21', 'aerial',
                 'the replay from higher up, same side: X4 followed; Four waits until X4 is turned to Five; the decision frame stops: if X1 drops early, One is open on the left (one dashed line); '
                 'then pass and finish at half speed', [{'ids': ['O5', 'X4', 'O4', 'X1'], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, fx=[alt],
                 calm=[self.calm(['O5', 'X4', 'O4', 'X1', 'O1'], 0.0, d + 0.3, 0.45)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],
                 again='the replay of the read, marked REPLAY')

    # ---- 7 the card: the question over the hook's camera; the last frame runs into the first one
    def card(self):
        d = self.d('card')
        K = self.K['card']
        k0 = self.hook_cam[0]['rig']
        cam = [{'at': 0.0, 'rig': k0, 'ease': 'linear'}, {'at': round(d, 4), 'rig': k0, 'ease': 'linear'}]
        self.add('card', K, cam, 'socialV21', 'tactical', 'the question on the screen, not voiced, over the hook\'s camera: the picture runs into the first frame of the reel (loop)',
                 [{'ids': ['O5', 'X4', 'O4'], 't0': K[0][1], 't1': K[-1][1]}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'],
                 again='the feed again under the question: it runs into the first frame of the reel, the loop')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k}                  # never right: the app's buttons (brief: right 15 % free)
        go = self.t('read') + self.holds(self.Kd['read'])[0][1]
        L = [H(Ti['feed'], s('then') - 0.02, s('block.', 'block.') + 0.1, A(size=66, min=46)),
             H(Ti['help'], t('read') + 0.06, go - 0.08, A(size=66, min=46)),                                 # on the freeze; the free floor comes when it goes
             H(Ti['pass'], s('One', a=self.late) - 0.05, s('and', a=s('One', a=self.late)) - 0.05, A(size=66, min=46)),            # off before the finish: the rim stays free
             {'type': 'replay', 't0': round(t('replay') + 0.05, 3), 't1': round(t('replay') + S.get('replay_label', 1.0), 3), 'args': {'label': 'REPLAY', 'speed': False}},          # no live speed figure (opt-in of the Replay layer)
             H(Ti['card'], t('card') + 0.05, t('last'), A(size=92, min=60, min_dur=1.6, align=['center', 'left'])),
             {'type': 'mark', 't0': round(S['end'].get('mark_from', t('card')), 3), 't1': round(t('last'), 3), 'args': S['end'].get('mark_args', {})}]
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
        for k in ORDER[:-1]:
            getattr(self, k)()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M, s = [], self.b, self.M, self.say
        last = None
        for k in CLOCKED:                                                                  # ONE play clock in the main action: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if self.words[0]['start'] > 0.12:
            out.append(f"hook: the first word comes at {self.words[0]['start']:.2f} s (brief: within 0.12 s)")
        if self.K['hook'][-1][1] >= M['finish.plant']:
            out.append('hook: it shows the finish (brief: cut before the outcome)')
        if self.film('hook', M['dump.catch']) > self.d('hook') - 0.03:
            out.append('hook: the catch of the short pass is not seen')
        if not 0.8 <= self.film('form', M['first.release']) - self.t('form') <= 1.6:
            out.append('form: the first pass does not leave 0.8-1.6 s into the formation (the 3-2 is read first, then fades on it)')
        if abs(self.film('feed', M['feed.release']) - s('feed')) > 0.15:
            out.append('feed: the ball does not leave the hands on "feed"')
        if abs(self.film('form', M['corner.catch']) - s('corner,')) > 0.25:
            out.append('form: the corner catch is not on "corner"')
        fz = self.t('read') + self.holds(self.Kd['read'])[0][0]
        if abs(fz - s('Freeze')) > 0.15:
            out.append(f'read: the picture does not stop on "Freeze" ({fz:.2f} vs {s("Freeze"):.2f})')
        arrive = self.film('read', 4.1)                                                    # X4 is across the lane (help spot) at 4.1 s of the play
        if not s('crossing') - 0.3 <= arrive <= s('crossing', 'lane?') + 0.2:
            out.append(f'read: X4 is across the lane at {arrive:.2f} s, not on "crossing the lane" ({s("crossing"):.2f}-{s("crossing", "lane?"):.2f})')
        leave = self.film('read', M['step.start'])
        if not s('commits.') - 0.2 <= leave <= s('commits.', 'commits.') + 0.15:
            out.append(f'read: Four leaves at {leave:.2f} s, not on "commits" ({s("commits."):.2f}-{s("commits.", "commits."):.2f})')
        if abs(self.film('finish', M['dump.release']) - s('pass', a=self.late)) > 0.15:
            out.append('finish: the pass across the rim does not leave on "pass"')
        mk = self.film('finish', b.make)
        if not s('Four', a=self.late) - 0.25 <= mk <= s('finishes.', 'finishes.'):
            out.append(f'finish: the ball goes in at {mk:.2f} s, not on "Four finishes"')
        for k in ('form', 'feed', 'finish'):                                              # real speed of passes and shots
            K = self.shots[self.at[k]]['time']
            for ev in ('first', 'corner', 'feed', 'dump'):
                r0, r1 = M[f'{ev}.release'], M[f'{ev}.catch']
                if K[0][1] <= r0 and r1 <= K[-1][1]:
                    v = (r1 - r0) / max(1e-6, clip_at(K, r1) - clip_at(K, r0))
                    if abs(v - 1) > 0.04:
                        out.append(f'{k}: the pass {ev} flies at {v:.2f} x real speed')
        K = self.shots[self.at['finish']]['time']
        v = (b.make - M['finish.takeoff']) / max(1e-6, clip_at(K, b.make) - clip_at(K, M['finish.takeoff']))
        if abs(v - 1) > 0.04:
            out.append(f'finish: the dunk runs at {v:.2f} x real speed')
        for k in ('read', 'replay'):
            K = self.Kd[k]                                                                  # the designed speeds (the renderer eases their corners)
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.3 and x1 - x0 > 0.6:                                      # a short settle (<= 0.6 s) into a cut is allowed
                    out.append(f'{k}: slow motion {v:.2f} x under 0.3 x ({x0:.2f}-{x1:.2f} s)')
                if k == 'replay' and v > 0.56:
                    out.append(f'replay: {v:.2f} x, faster than half speed ({x0:.2f}-{x1:.2f} s)')
            for h0, h1 in self.holds(self.Kd[k]):
                if h1 - h0 > 1.45:
                    out.append(f'{k}: the picture stands {h1 - h0:.2f} s (at most 1.4)')
        if self.d('card') < 1.6:
            out.append('card: the question stands less than 1.6 s')
        end = self.cut['last'] / FPS
        if not 21.0 <= end <= 27.0:
            out.append(f'the reel lasts {end:.2f} s (brief: 21-27)')
        last = play_at(self.K['card'], self.d('card') - 1 / FPS)                                                  # the play in the card's last frame
        if abs(last + 1 / FPS - self.K['hook'][0][1]) > 0.012:
            out.append(f"card: its last frame ({last:.3f}) does not run into the first frame of the hook ({self.K['hook'][0][1]:.3f}) at real speed (loop)")
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            L = q['text'].split('\n')
            if len(L) > 2 or max(map(len, L)) > 32:
                out.append(f"subtitle too long: {q['text']!r}")
            if any(len(x.split()) > 6 for x in L):
                out.append(f"subtitle line over six words: {q['text']!r}")
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be said as a number: measured on the drawn bodies"""
        b, M = self.b, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        near = lambda i, t: round(min(math.dist(b.at(x, t)[:2], b.at(i, t)[:2]) for x in ALL if x[0] == 'X'), 2)
        return {'x4_to_five_at_dump_release_m': dist('X4', 'O5', M['dump.release']), 'x4_to_four_at_dump_release_m': dist('X4', 'O4', M['dump.release']),
                'nearest_defender_to_four_at_catch_m': near('O4', M['dump.catch']), 'x1_to_four_at_takeoff_m': dist('X1', 'O4', M['finish.takeoff']),
                'four_catch_to_rim_m': round(math.dist(b.at('O4', M['dump.catch'])[:2], T.HOOP[:2]), 2)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]]} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/dumpoff.json')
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
