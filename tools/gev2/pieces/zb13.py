#!/usr/bin/env python3
"""E2A ZONE BUSTERS 13 - SLIDE vs THE 1-3-1 (owner brief 1 Jan 2027, prompts/E2A_ZB_13_Slide.txt). Composition E2A-ZB-13-Slide, Graphics Engine V3.
One play (tools/gev2/tactics/scenarios/zb13/gev2-zb13.json: 1 -> 2 -> 3 in the corner, Five holds the elbow, the baseline runner sprints out, Four waits for
his first step and slides behind the zone, the pass over the runner, bank layup), one Nathaniel take (slowed to ~180 wpm, never regenerated).

    python3 tools/gev2/pieces/zb13.py tools/gev2/pieces/stories/zb13-slide.json --anim DIR --plays DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

SHOTS   hook (0-1.6 s: Four already sliding behind the runner, cut before the pass, no header) - formation (elevated, the 1-3-1 drawn faint until the first pass) -
        swing (2 -> 3 leaves on "Swing", caught on "corner"; Five holds the elbow: KEEP FIVE HIGH) - read (frozen on the runner's decision: WAIT + the free floor
        behind the zone; the runner bursts on "sprint", Four slides on "slide": SLIDE + his route) - finish (the pass over the runner on "quick pass", catch,
        bank layup, real speed) - replay (same side, from above: the decision frame held with ONE dashed 3 -> 1 line = the other read if the weak wing sinks
        early) - ask ("When should Four start moving?" on screen, not voiced; same camera and play second as the first frame of the hook = loop).
RULES   one forward play clock from formation to finish; speeds 0.25-1.1 x (passes and shots at 1 x); <= 2 graphics at once (headlines count); gold = attacker
        who matters, ice = defence; solid = cut, dashed = pass; titles are headline layers placed by tools/gev2/pieces/placement.py.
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
from gev2.pieces.tactical21 import clip_at, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'formation', 'swing', 'read', 'finish', 'replay', 'ask', 'last']
CLOCKED = ('formation', 'swing', 'read', 'finish')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.04, 0.16, 0.2, 0.28)          # left, right (the app icons: brief 15 %), top (titles; brief 12 %), bottom (subtitles + the app caption; brief 20 %)
MOVE = ['line', 'angle', 'flight', 'replay', 'speed']
EASE = 0.1                              # film seconds on each side of a key in which the speed changes (the rest of a segment runs at its own speed)


def lin(K, eps=EASE):
    """the renderer draws the play clock as a monotone cubic through the keys (vfx/time.ts playAt): alone, a pass between a slow and a fast key
    swings from 0.4 x to 1.3 x. Guard keys on the straight lines keep every segment at its own speed; the change happens within eps of the key"""
    if len(K) < 3:
        return [list(k) for k in K]
    out = [list(K[0])]
    for (x0, y0), (x1, y1), (x2, y2) in zip(K, K[1:], K[2:]):
        e0, e1 = min(eps, 0.3 * (x1 - x0)), min(eps, 0.3 * (x2 - x1))
        if e0 > 1e-3:
            out.append([x1 - e0, y1 - (y1 - y0) / (x1 - x0) * e0])
        out.append([x1, y1])
        if e1 > 1e-3:
            out.append([x1 + e1, y1 + (y2 - y1) / (x2 - x1) * e1])
    out.append(list(K[-1]))
    return out


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.cut = S['cut']
        self.order = [k for k in ORDER if k in self.cut]
        assert self.order == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, M, C = self.b, self.M, S['cams']
        # cameras: basket up, pitch counted from the vertical (0 = straight down). In 9:16 the width of the group sets the size of the players,
        # so every shot frames only the players its idea needs (the formation and the replay need all of them)
        fit = lambda ids, times, c, rest=0.5, rim=False, extra=(): T.fit(b.crowd(ids, times, rim=rim, extra=extra), c[0], c[1], c[2], SAFE, rest=rest)
        hs, hr = M['slide.start'], M['feed.release'] - 0.1
        # Four sliding in behind the runner while he sprints out towards the ball in the corner. The ball and its passer stay IN the opening (story hook_ids;
        # without them the judge fails ball-out for the whole hook and the loop's last second): with the usual 16 % right margin that costs 150 -> 115 px,
        # so this shot alone keeps 6 % (story hook_right): the corner sits at 36-46 % of the height, above the apps' buttons (lower half), players 130 px
        hook_safe = (SAFE[0], S.get('hook_right', SAFE[1]), SAFE[2], SAFE[3])
        self.HOOK = T.fit(b.crowd(S.get('hook_ids', ['O4', 'X4', 'X5']), [hs, (hs + hr) / 2, hr], rim=True), *C['hook'], hook_safe, rest=0.5)
        self.ASK0 = fit(['O3', 'O4', 'X4', 'X5'], [M['corner.catch'] - 0.15, M['corner.catch'], M['X4.go']], C['hook'])
        self.FORM = fit(ALL, [0.6, 1.2, 1.8, 2.4, 3.0], C['formation'])
        self.SWING = fit(['O2', 'O3', 'O5', 'X1', 'X3', 'X4', 'X5'], [3.0, M['corner.release'], M['corner.catch'], M['X4.go']], C['swing'])
        self.READ = fit(['O3', 'O4', 'O5', 'X4', 'X5', 'X2'], [M['X4.go'], M['slide.start']], C['read'])
        self.REPLAY = fit(['O1', 'O3', 'O4', 'O5', 'X4', 'X2', 'X5'], [M['X4.go'] - 0.2, M['X4.go'], M['feed.release'], M['feed.catch'] + 0.2], C['replay'])
        self.fit = fit

    # ---- helpers
    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in lin(K)]

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        s.pop('shotClock', None)                                   # no clock, no header: the picture is the play
        return s

    def last(self, k):
        """the last camera of a shot: the next one starts there, so two framings of one possession never meet in a jump cut"""
        return self.shots[self.at[k]]['camera'][-1]['rig']

    def spot(self, i, t):
        return [round(float(x), 3) for x in self.b.at(i, t)[:2]]

    # ---- 1 the hook: Four is already sliding behind the runner; cut before the pass (the outcome) and go to the start
    def hook(self):
        M, d = self.M, self.d('hook')
        p0, p1 = M['slide.start'], round(M['feed.release'] - 0.1, 4)
        K = self.seg([[0, p0], [d, p1]])
        self.hook_speed = (p1 - p0) / d
        self.add('hook', K, T.moves(self.HOOK, [], d, push=0.0), 'socialV21', 'hero',
                 'open in motion: the runner has left the baseline and Four slides behind him; the picture cuts before the pass (no header, first word at 0.1 s)',
                 [{'ids': ['O4', 'X4', 'O3'], 't0': p0, 't1': p1}], allow=MOVE + ['contact'])

    # ---- 2 the formation from above, the 1-3-1 drawn faint until the first pass; the ball moves while the hook is said
    def formation(self):
        b, M, d = self.b, self.M, self.d('formation')
        p1 = self.S.get('form_to', 3.0)
        p0 = round(p1 - d * self.S.get('form_speed', 1.0), 4)
        K = self.seg([[0, p0], [d, p1]])
        self.form_end = p1
        first = clip_at(K, M['wing.release'])
        at = 1.0
        X = {i: self.spot(i, at) for i in ('X1', 'X2', 'X3', 'X4', 'X5')}
        kite = [X['X1'], X['X2'], X['X4'], X['X3']]                  # the point, the two wings and the runner: one shape
        row = [X['X2'], X['X5'], X['X3']]                            # the line of three: wing, middle, wing
        band = [[x, y + 0.42] for x, y in row] + [[x, y - 0.42] for x, y in reversed(row)]
        fl = [{'painter': 'zone', 'args': {'poly': kite, 'color': ICE, 'fill': 0.07, 'width': 0.035}, 'clip': [0.0, round(first + 0.12, 3)], 'in': 0.3, 'out': 0.35},
              {'painter': 'zone', 'args': {'poly': band, 'color': ICE, 'fill': 0.13, 'width': 0.0}, 'clip': [0.0, round(first + 0.12, 3)], 'in': 0.3, 'out': 0.35}]
        self.add('formation', K, T.moves(self.FORM, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'the formation from above: the 1-3-1 drawn faint (point, three across, one runner on the baseline) until the first pass, the ball already moving',
                 [{'ids': ALL, 't0': p0, 't1': p1}], floor=fl, look='tactical', allow=MOVE)

    # ---- 3 the swing: 2 -> 3 leaves on "Swing", is caught on "corner"; Five holds the elbow (KEEP FIVE HIGH); slow to the runner's decision
    def swing(self):
        M, d, t0 = self.M, self.d('swing'), self.t('swing')
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0, cat, go = self.form_end, M['corner.catch'], M['X4.go']
        c = cat + 0.1 - p0                                            # real time from the cut (the clock of the formation goes on) through the catch
        K = self.seg([[0, p0], [c, cat + 0.1], [d, go]])
        self.swing_end = go
        fl = [self.ring(['O5'], 'handler', w('keep') - 0.05, d, 0.3, 0.0)]
        cam = T.moves(self.last('formation'), [(0.0, 1.6, self.SWING)], d, push=0.0)      # no cut: the camera goes with the swing to the ball side
        self.add('swing', K, cam, 'tacticalV21', 'tactical',
                 'the swing to the corner in real time (the ball leaves on "Swing"), Five stays high at the elbow and holds the middle man; slow to the runner\'s decision',
                 [{'ids': ['O2', 'O3', 'O5', 'X5', 'X4'], 't0': p0, 't1': go}], floor=fl, look='tactical', allow=MOVE)

    # ---- 4 the read: frozen on the runner's decision (WAIT, the free floor behind the zone); he bursts on "sprint", Four slides on "slide"
    def read(self):
        M, d, t0 = self.M, self.d('read'), self.t('read')
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        go = self.swing_end
        run = w('sprint') + self.S.get('burst', 0.05)                 # the runner bursts while "sprint" is said
        sp = self.read_speed = self.S.get('read_speed', 0.25)
        p1 = round(go + 0.003 + (d - run) * sp, 4)
        K = self.seg([[0, go], [run, go + 0.003], [d, p1]])
        self.read_end = p1
        self.freeze = (t0, t0 + run)
        cc = lambda t: clip_at(K, t)
        room = self.S.get('room_at', [-1.15, 1.45])
        fl = [{'painter': 'room', 'args': {'at': room, 'max': 2.1}, 'clip': [0.05, round(w('slide') - 0.2, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'route', 'args': {'id': 'O4', 'from': M['slide.start'], 'to': M['slide.catch'], 'color': GOLD, 'lead': 0.2},
               'clip': [round(cc(M['slide.start']) - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.15}]
        near = self.fit(['O3', 'O4', 'X4', 'X5', 'X2'], [p1 - 0.25, p1], self.S['cams']['read'])
        cam = T.moves(self.last('swing'), [(0.0, 1.6, self.READ), (run + 0.2, d, near)], d, push=0.0)   # back inside the freeze to find Four and the free floor, then in on the slide
        self.add('read', K, cam, 'tacticalV21', 'tactical',
                 'frozen on the runner\'s decision: Four WAITS, the floor behind the zone is free; the runner sprints out on "sprint", Four slides behind X5 on "slide"',
                 [{'ids': ['X4', 'O3', 'X5'], 't0': go, 't1': p1}, {'ids': ['O4'], 't0': go + 0.01, 't1': p1}], floor=fl,
                 calm=[self.calm(['O3', 'O4', 'X4', 'X5', 'X2', 'O5'], 0.0, d + 0.3, 0.5)], look='tactical', allow=MOVE,
                 again='the hook flashed this moment forward (cold open, brief 0-1.6 s); here it plays in order, from the runner\'s decision')

    # ---- 5 the finish in real time: the pass over the runner on "quick pass", the catch next to the rim, the bank layup before the weak wing arrives
    def finish(self):
        b, M, d, t0 = self.b, self.M, self.d('finish'), self.t('finish')
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0, rel, cat, lay = self.read_end, M['feed.release'], M['feed.catch'], M['finish.release']
        r = 0.1                                                       # real speed from 0.1 s before the pass: the arm, the flight, the catch, the layup
        a = (rel - r - p0) / self.read_speed                          # the slow motion of the read goes on through the cut
        m = min(b.make + 0.3, b.play['duration'] - 0.1)
        z = a + r + (m - rel)
        end = min(b.play['duration'] - 0.05, m + (d - z) * self.S.get('tail_speed', 0.42))
        K = self.seg([[0, p0], [a, rel - r], [z, m], [d, end]])
        cc = lambda t: clip_at(K, t)
        fl = [self.line('O3', self.spot('O4', cat), a - 0.05, cc(cat) + 0.3, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3),
              {'painter': 'bodyRoute', 'args': {'id': 'X2', 'from': M['X2.help'] - 0.2, 'to': lay, 'color': ICE, 'k': 0.55, 'tail': 2.5},
               'clip': [round(w('beats') - 0.05, 3), round(cc(b.make) + 0.2, 3)], 'in': 0.2, 'out': 0.3}]
        near = self.fit(['O4', 'X2', 'X5', 'X4'], [cat, lay, b.make], self.S['cams']['finish'], rim=True,
                        extra=[list(p) for p in b.arc(lay, b.make)] + [[x * 1.25, y, z + 0.25] for x, y, z in T.BOARD])   # the whole board and a hand's width of air
        cam = T.moves(self.last('read'), [(cc(cat) - 0.3, cc(b.make) + 0.3, near)], d, push=0.0)   # the read's picture for the pass, then with the ball to the rim
        self.add('finish', K, cam, 'tacticalV21', 'tactical',
                 'one picture, real speed: the pass over the runner, the catch next to the rim, the bank layup; the weak-side wing rotates too late',
                 [{'ids': ['O3', 'O4', 'X4'], 't0': p0, 't1': cat}, {'ids': ['O4', 'X2', 'X4'], 't0': cat, 't1': b.make}], floor=fl, look='tactical', allow=MOVE + ['contact'])

    # ---- 6 the replay from above, same side: the decision frame held with ONE dashed 3 -> 1 line (the other read), then the finish again
    def replay(self):
        M, d = self.M, self.d('replay')
        g = M['X4.go']
        hold = self.S.get('replay_hold', 0.9)
        p0 = round(g - 0.2, 4)
        a = 0.2
        e = 0.3                                                       # out of the held frame at 0.6 x, then the slide, the pass and the catch in real time
        p1 = round(min(g + 0.003 + 0.6 * e + (d - a - hold - e), self.b.play['duration'] - 0.05), 4)
        K = self.seg([[0, p0], [a, g], [a + hold, g + 0.003], [a + hold + e, g + 0.003 + 0.6 * e], [d, p1]])
        self.replay_hold = (self.t('replay') + a, self.t('replay') + a + hold)
        fl = [self.line('O3', 'O1', a + 0.02, a + hold + 0.08, WHITE, 0.045, dash=[0.3, 0.22], draw=0.25)]
        self.add('replay', K, T.moves(self.REPLAY, [], d, push=0.002), 'tacticalV21', 'aerial',
                 'the decisive seconds again from above, same side: the runner\'s first step held, one dashed line = the other read (3 -> 1 if the weak wing sinks early), then the slide, the pass and the catch',
                 [{'ids': ['O3', 'O4', 'X4', 'X2', 'O1'], 't0': p0, 't1': p1}], floor=fl, look='tactical', allow=MOVE)

    # ---- 7 the question (not voiced) over the runner's first step, same camera as the hook, ending on the hook's first play second = loop
    def ask(self):
        M, d = self.M, self.d('ask')
        p1 = round(M['slide.start'] - self.hook_speed / FPS, 4)   # one frame before the hook's first picture: the loop has no double frame
        if 'ask_after_catch' in self.S:                          # start with the ball already in the corner (the pass is not drawn again in slow motion: brief,
            ta = self.S.get('ask_slow', 1.2)                     # passes at real speed), slower for the first ta s, then the hook's own speed into the loop
            p0, ya = round(M['corner.catch'] + self.S['ask_after_catch'], 4), round(p1 - self.hook_speed * (d - ta), 4)
            assert p0 < ya < p1, 'ask: no room after the corner catch'
            K = self.seg([[0, p0], [ta, ya], [d, p1]])
        else:
            p0 = round(p1 - d * self.hook_speed, 4)
            K = self.seg([[0, p0], [d, p1]])
        self.add('ask', K, T.moves(self.ASK0, [(0.25, d, self.HOOK)], d, push=0.0), 'socialV21', 'hero',
                 'the question on screen (not voiced) over the corner catch and the runner\'s first step; the last picture is the first picture of the hook (loop)',
                 [{'ids': ['O3', 'X4', 'O4'], 't0': p0, 't1': p1}], allow=MOVE + ['contact'],
                 again='the loop (brief): the corner catch and the runner\'s first step once more, ending one frame before the first picture of the hook')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        O = S.get('title_auto', {})                              # story title_auto {"five": {"prefer": 352, "align": [...]}}: where placement looks first for one title
        A = lambda key, **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k, **O.get(key, {})}   # no 'right': placement's right edge is 72 px, the brief keeps 15 % free; no plate (house rule)
        L = [H(Ti['five'], s('and') - 0.1, t('read') - 0.02, A('five', size=68, min=46)),
             H(Ti['wait'], t('read') + S.get('wait_at', 0.05), self.freeze[1] - 0.05, A('wait', size=96, min=60)),   # wait_at: after the pull-back has taken the arena's wall sign from under it
             H(Ti['slide'], s('slide') - 0.05, t('finish') - 0.05, A('slide', size=96, min=60)),
             H(Ti['ask'], t('ask') + 0.02, t('last'), A('ask', size=84, min=52, min_dur=1.6))]
        L.append({'type': 'replay', 't0': round(self.replay_hold[1] + 0.15, 3), 't1': round(t('ask') - 0.1, 3), 'args': {'label': 'REPLAY'}})   # the badge prints the speed (x0.0 on the held frame): it comes once the picture moves
        L.append({'type': 'mark', 't0': round(S['end']['mark'], 3), 't1': round(t('last'), 3), 'args': S['end'].get('mark_args', {})})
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
        self.hook(), self.formation(), self.swing(), self.read(), self.finish(), self.replay(), self.ask()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        L = [] if self.clean else self.layers()
        if self.clean:
            self.layers()
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': L}

    def check(self):
        out, b, M = [], self.b, self.M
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
            out.append(f'the first word starts at {self.words[0]["start"]:.2f} s (brief: within 0.12 s)')
        if abs(film('swing', M['corner.release']) - self.say('Swing')) > 0.2:
            out.append('swing: the ball does not leave the hands on "Swing"')
        if film('swing', M['corner.catch']) > self.say('corner') + 0.25:
            out.append('swing: the corner catch comes after "corner"')
        if not (self.freeze[0] <= self.say('Watch') <= self.freeze[1]):
            out.append('read: "Watch the last defender" is not said on the frozen decision')
        if film('read', M['slide.start']) > self.say('slide') + 0.2:
            out.append('read: Four slides after "slide" is said')
        if abs(film('finish', M['feed.release']) - self.say('quick')) > 0.35:
            out.append('finish: the pass does not leave on "quick pass"')
        if film('finish', b.make) > self.say('layup', 'layup') + 0.05:
            out.append('finish: "layup" ends before the ball goes in')
        if self.t('last') - self.t('ask') < 2.25:                                   # the lint reads 2.21 s for this question
            out.append('ask: the question is on screen less than 2.25 s (brief: 1.6 s; the lint wants 2.21 s to read it)')
        if not 21.0 <= self.t('last') <= 27.0:
            out.append(f'length {self.t("last"):.2f} s outside the brief (21-27 s)')
        for kk in ORDER[:-1]:
            K = self.shots[self.at[kk]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.25 - 1e-6:
                    out.append(f'{kk}: slow motion {v:.2f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.1 + 1e-6:
                    out.append(f'{kk}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        for e in b.play['ball']:                                                      # passes and shots at real speed on the curve the renderer draws
            if e['type'] not in ('pass', 'layup', 'shot'):
                continue
            t0, t1 = e['t0'], (e.get('t1') or e['t0'] + 0.5)
            for kk in ORDER[:-1]:
                if kk in ('hook', 'ask'):
                    continue
                K = self.shots[self.at[kk]]['time']
                n = int(self.shots[self.at[kk]]['duration'] * 120)
                v = []
                for j in range(n):
                    c0, c1 = j / 120, (j + 1) / 120
                    y0, y1 = play_at(K, c0), play_at(K, c1)
                    if t0 <= y0 <= t1:
                        v.append((y1 - y0) * 120)
                if v and (min(v) < 0.9 or max(v) > 1.15):
                    out.append(f'{kk}: the {e["type"]} {e.get("from", e.get("player"))} at {t0:.2f} runs at {min(v):.2f}-{max(v):.2f} x on the drawn curve (real speed wanted)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:                                                          # brief: at most 2 lines of 3-6 words
            L = q['text'].split('\n')
            if max(map(len, L)) > 32 or len(L) > 2 or not all(3 <= len(x.split()) <= 6 for x in L):
                out.append(f"subtitle outside 2 lines of 3-6 words: {q['text']!r}")
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        h, a = self.shots[self.at['hook']], self.shots[self.at['ask']]
        if abs(a['time'][-1][1] + self.hook_speed / FPS - h['time'][0][1]) > 1e-3 or a['camera'][-1]['rig'] != h['camera'][0]['rig']:
            out.append('ask: the last picture does not lead into the first one (loop)')
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, M = self.b, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'runner_to_corner_at_pass_m': dist('X4', 'O3', M['feed.release']), 'weak_wing_to_four_at_catch_m': dist('X2', 'O4', M['feed.catch']),
                'middle_to_five_at_pass_m': dist('X5', 'O5', M['feed.release']), 'four_waits_after_runner_s': round(M['slide.start'] - M['X4.go'], 2),
                'catch_to_rim_m': round(math.dist(b.at('O4', M['feed.catch'])[:2], T.HOOP[:2]), 2)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)],
                 'play': [s['time'][0][1], s['time'][-1][1]]} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zb13.json')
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
