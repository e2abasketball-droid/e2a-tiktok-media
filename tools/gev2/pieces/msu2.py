#!/usr/bin/env python3
"""E2A ZONE BUSTERS 05 · MICHIGAN STATE SPECIAL 2 vs 2-3 (owner brief 1 Jan 2027): a zone play whose danger is the point guard who gives the ball up and disappears.

    python3 tools/gev2/pieces/msu2.py tools/gev2/pieces/stories/zb05-michigan-state-special-2.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/msu2.py <story> --anim DIR --check

One play (tools/gev2/tactics/scenarios/zb05/gev2-msu2.json), one Nathaniel take (the film starts at 0 s of the take named by the story's `words`), Graphics Engine V3.
The montage of the brief (times of the 178.8 wpm take, story zb05-michigan-state-special-2.json; the table `cut` decides them):
  hookA   0-0.8 s   the point guard cuts into the paint and disappears among the zone (low, cinematic, no title)
  hookB   0.8-1.6   he reappears off the blind screen in the corner, the skip in the air: cut before the catch (the outcome is kept for later)
  setup   1.6-9.6   elevated picture of the formation, a faint 2-3 shell that fades at the first pass; ONE forward play clock from here to the basket (clock()):
                    the pass on "gives", GIVE IT UP, his cut drawn as a continuous arrow, 4 replaces him and catches at the top on "top" (REPLACE, his arrow)
  screen  9.6-14.3  the weak side: Five on "five", the blind screen hits X3 on "screen" (a bar), the picture pauses on X3's decision with the free floor of the corner lit
  finish  14.3-17.5 natural speed: the skip on "corner.", the catch on "Catch", the shot on "shoot", the net (CORNER THREE)
  replay  17.5-21.7 the decisive seconds again from higher, same side, marked REPLAY: 1 and 4 have swapped places (both ways drawn), X3 followed (his run and the metres
                    still missing), a pause on the decision frame with ONE short dashed line for the other read, the pass inside to 5 if X3 closes out
  close   21.7-25.3 "DID YOU FOLLOW THE BALL OR THE GUARD?" on the screen (not voiced), the pass to 2 and the cut again, the camera lands on the first picture: the reel loops
SPEED   passes and the shot always at real speed; between the passes the running of the play is slowed evenly (story `run`: None = the one speed that puts the catch of 4
        on "top" and the screen on "screen"; 0.82 with this take), a still formation first (`setup_hold`), a short slow impact (`impact_speed`) and the pause on X3.
RULES   gold = the attacker who matters, ice = defence, no red (nobody makes an error here: the play beats the zone); continuous arrow = a cut, dashes = a pass, bar = a screen;
        graphics anchored to the court and gone when the action is done; never more than two graphics at once (titles count); titles placed by placement.py.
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
ORDER = ['hookA', 'hookB', 'setup', 'screen', 'finish', 'replay', 'close', 'last']
CLOCKED = ('setup', 'screen', 'finish')                 # one forward play clock: the possession
WHITE, GOLD = V1.WHITE, V1.GOLD
SAFE = (0.05, 0.16, 0.215, 0.3)          # left, right, top, bottom kept free: the brief leaves the top 12 %, the bottom 20 % and the right 15 % to the app (titles above, subtitles below)
HOOK_SAFE = (0.06, 0.16, 0.2, 0.26)
PASSES = (('give.release', 'give.catch'), ('reverse.release', 'reverse.catch'), ('skip.release', 'skip.catch'))
ZONE = ['X1', 'X2', 'X4', 'X5', 'X3']                  # round the 2-3: top left, top right, low right, middle, low left (basket up, +x = the attack's left)


def fr(x):
    """to the nearest frame: keys on frames keep the written speeds exact where the renderer samples them"""
    return round(x * FPS) / FPS


def dense(K, step=0.1):
    """the renderer bends a time table into a monotone cubic (vfx/time.ts playAt): with sparse keys a real-time stretch next to a pause eases in and out and runs up to 1.5x.
    A key every `step` s inside every moving stretch (and one frame from its ends) keeps it straight: the bend is left to the one frame next to a pause"""
    out = [list(K[0])]
    e = 1 / FPS
    for (x0, y0), (x1, y1) in zip(K, K[1:]):
        if y1 - y0 > 0.02 and x1 - x0 > 3 * e:
            v = (y1 - y0) / (x1 - x0)
            xs = sorted({round(x, 6) for x in [x0 + e, x1 - e] + [x0 + step * i for i in range(1, int((x1 - x0) / step) + 1)] if x0 + e - 1e-9 <= x <= x1 - e + 1e-9})
            out += [[x, y0 + v * (x - x0)] for x in xs]
        out.append([x1, y1])
    return out


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.cut = S['cut']
        self.order = list(ORDER)
        assert list(self.cut) == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b, M = self.b, self.M
        a = S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 1.6, 3.0, 4.5, 5.4], rim=True), a[0], a[1], a[2], SAFE, rest=0.1)
        w = S['cams']['screen']
        self.CORNER = [[7.75, 0.45, 0.0], [7.75, 2.3, 0.0]]                  # the floor beyond the left corner: the guard runs into the picture, never out of its edge
        sc = S.get('screen_fit', {})
        self.SCREEN = T.fit(list(b.crowd(sc.get('ids', ['O5', 'X3', 'O1']), [5.41, 5.8, M['pin.set'], M['corner.start'] + 0.3, M['contact.pin'], S['screen_freeze']], rim=sc.get('rim', False)))
                            + [[6.85 + dx, 1.2 + dy, 0.0] for dx in (-1.0, 0.85) for dy in (-0.9, 1.1)], w[0], w[1], w[2], SAFE, rest=sc.get('rest', 0.2))   # the free floor of the corner is in the picture

    # ---- helpers
    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in dense(K)]

    def film(self, k, p):
        """film second at which the play second p is first seen in shot k (on the renderer's curve)"""
        K = self.shots[self.at[k]]['time']
        ys = [y for _, y in K]
        if not min(ys) - 1e-6 <= p <= max(ys) + 1e-6:
            raise ValueError(f'{k}: play second {p} is not in the shot ({ys[0]}-{ys[-1]})')
        return self.t(k) + clip_at(K, p)

    def clock(self):
        """ONE forward play clock, film seconds -> play seconds, from the first picture of the setup to the pause on X3 (setup + screen).
        The passes are seen at real speed (1x from a frame before the release to a frame after the catch); the running between them is slowed evenly so that 4 catches
        at the top on "top" and the screen hits X3 on "screen" (the take reads at the brief's 165-180 wpm: at real speed the play would run ahead of it). The formation
        stands still first (`setup_hold`), the hit on X3 runs at `impact_speed` into the decision frame, then the picture pauses until the finish"""
        if getattr(self, '_clock', None):
            return self._clock
        S, M, e = self.S, self.M, 1 / FPS
        up = lambda x: math.ceil(round(x * FPS, 6)) / FPS
        t0 = self.t('setup')
        g0 = fr(self.say('gives') + 0.05)                                   # the ball leaves the hands on "gives"
        g1 = g0 + up(M['give.catch'] - M['give.release'] + e)               # real speed until a frame after the catch
        y1 = M['give.release'] + (g1 - g0)
        y2 = M['reverse.release'] - e
        rr = up(M['reverse.catch'] - y2 + e)                                # the reversal at real speed, a frame before the release to a frame after the catch
        hit = fr(self.say('screen') + S.get('pin_at', 0.15))                # the screen hits X3 on "screen"
        run = S.get('run') or ((y2 - y1) + (M['contact.pin'] - (y2 + rr))) / (hit - g1 - rr)
        r0 = fr(g1 + (y2 - y1) / run)
        if S.get('run'):                                                    # a written speed: the hit lands where it lands
            hit = fr(r0 + rr + (M['contact.pin'] - (y2 + rr)) / run)
        fz = fr(hit + (S['screen_freeze'] - M['contact.pin']) / S.get('impact_speed', run))
        G = [(t0, 0.0), (t0 + fr(S['setup_hold']), 0.003), (g0, M['give.release']), (g1, y1), (r0, y2), (r0 + rr, y2 + rr), (hit, M['contact.pin']),
             (fz, S['screen_freeze']), (self.t('finish'), S['screen_freeze'] + 0.0035)]
        assert all(q[0] > p[0] + 1e-6 and q[1] > p[1] for p, q in zip(G, G[1:])), f'clock: keys out of order {G}'
        self._clock = G
        return G

    def sliced(self, k):
        """the keys of the clock seen in shot k, in clip seconds (both ends read on the clock: no jump over a cut)"""
        G, a = self.clock(), self.t(k)
        z = a + self.d(k)

        def at(x):
            for (x0, y0), (x1, y1) in zip(G, G[1:]):
                if x0 - 1e-9 <= x <= x1 + 1e-9:
                    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            raise ValueError(f'{k}: film second {x} is not on the clock')
        return [(0.0, at(a))] + [(x - a, y) for x, y in G if a + 1e-6 < x < z - 1e-6] + [(z - a, at(z))]

    def speeds(self):
        """what the clock does, for the report: seconds of stills, speeds of the running"""
        G = self.clock()
        v = lambda i: round((G[i + 1][1] - G[i][1]) / (G[i + 1][0] - G[i][0]), 3)
        return {'formation_still_s': round(G[1][0] - G[0][0], 3), 'before_the_pass': v(1), 'give_pass': v(2), 'run_cut_replace': v(3), 'reversal': v(4), 'run_screen': v(5),
                'impact': v(6), 'pause_on_X3_s': round(G[8][0] - G[7][0], 3)}

    def route(self, pid, t0, t1, a, z, full=False, beat=None, i=0.3, o=0.25):
        r = {'painter': 'route', 'args': {'id': pid, 'from': round(t0, 3), 'to': round(t1, 3), 'color': GOLD, **({'full': True} if full else {})}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}
        if beat:
            r['beat'] = beat
        return r

    # ---- 1 the point guard disappears into the paint
    def hookA(self):
        b, d, a = self.b, self.d('hookA'), self.S['cams']['hookA']
        p0 = self.S['hookA_from']
        K = self.seg([[0, p0], [d, p0 + d]])                                 # real time
        need = [(0, {'ids': ['O1', 'X5', 'X1'], 'ball': False, 'rim': True, 'safe': HOOK_SAFE, 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.35, calm=0.4)
        fl = [self.ring(['O1'], 'open', 0.04, d, 0.2, 0.0)]
        self.add('hookA', K, cam, 'socialV21', 'hero', 'the teaser: the point guard cuts through the middle of the zone and disappears among the bodies in the paint (no clock: it is the future)',
                 [{'ids': ['O1'], 't0': p0, 't1': p0 + d}], floor=fl, calm=[self.calm(['O1', 'X5', 'X1', 'X3'], 0.0, d + 0.3, 0.45)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 he reappears in the corner, the skip in the air: cut before the catch
    def hookB(self):
        b, d, a, M = self.b, self.d('hookB'), self.S['cams']['hookB'], self.M
        p0 = self.S['hookB_from']
        K = self.seg([[0, p0], [d, p0 + d]])
        assert K[-1][1] < M['skip.catch'] - 0.08, 'hookB: the catch would be seen (the outcome is kept for later)'
        ids, balls = self.S.get('hookB_ids', ['O1', 'O5', 'X3']), self.S.get('hookB_ball', [d - 0.3, d])   # who the teaser is framed on, and when the ball must be in it (clip seconds)
        P = list(b.crowd(ids, [p0, p0 + d / 2, p0 + d], rim=self.S.get('hookB_rim', True))) + [list(b.ball(p0 + t)) for t in balls] + self.CORNER
        cam = T.moves(T.fit(P, a[0], a[1], a[2], HOOK_SAFE, rest=0.3), [], d, push=0.012)
        fl = [self.ring(['O1'], 'open', 0.0, d, 0.15, 0.0)]
        self.add('hookB', K, cam, 'socialV21', 'hero', 'the teaser goes on: the same guard comes out of the screen in the corner, the ball is already in the air; the picture stops before he catches it',
                 [{'ids': ['O1', 'O5', 'X3'], 't0': p0, 't1': p0 + d}], floor=fl, calm=[self.calm(['O1', 'O5', 'X3'], 0.0, d + 0.3, 0.45)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'], again='the teaser cuts from the paint to the corner: the guard reappears')

    # ---- 3 the formation and the first half of the play, one elevated picture, real time from the first pass
    def setup(self):
        b, d, t0, M = self.b, self.d('setup'), self.t('setup'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        K = self.seg(self.sliced('setup'))                                   # still formation, the pass on "gives", the running slowed evenly, 4 catches on "top"
        self.setup_end = K[-1][1]
        cc = lambda p: clip_at(K, p)
        give = self.say('gives') - 0.05 - t0
        fl = [{'painter': 'zoneShell', 'args': {'ids': ZONE, 'fill': 0.1}, 'clip': [0.15, round(give - 0.02, 3)], 'in': 0.5, 'out': 0.3, 'beat': 'zone'},
              {'painter': 'floorWord', 'args': {'at': [0.0, 4.2], 'text': '2-3 ZONE', 'size': 0.5}, 'clip': [0.35, round(give - 0.02, 3)], 'in': 0.3, 'out': 0.3, 'beat': 'zone'},
              self.ring(['O1'], 'attacker', 0.15, give - 0.02, 0.3, 0.25),
              self.line('O1', self.pos('O2', M['give.catch']), give, cc(M['give.catch']) + 0.05, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3),
              self.route('O1', M['cut.start'], M['cut.under'], cc(M['give.catch']) + 0.06, w('Four') + 0.1),
              self.route('O4', M['replace.start'], M['reverse.catch'], cc(M['replace.start']) - 0.05, d - 0.05)]
        self.add('setup', K, T.moves(self.MAIN, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'ten men, the 1-3-1 against the 2-3 named by its shell; the pass to the wing, the point guard cuts through the zone to the far baseline while the middle man runs with him, four replaces him at the top and gets the ball back',
                 [{'ids': ALL, 't0': 0.0, 't1': M['give.catch']}, {'ids': ['O1', 'O4', 'O2', 'X5', 'X1'], 't0': M['give.catch'], 't1': self.setup_end}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the teaser: the play from its first second, under the elevated camera')

    # ---- 4 the weak side: Five, the blind screen on X3, the pause on X3's decision with the free floor of the corner
    def screen(self):
        b, d, t0, M = self.b, self.d('screen'), self.t('screen'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0, f = self.setup_end, self.S['screen_freeze']
        K = self.seg(self.sliced('screen'))                                       # the running on the same clock, the hit on "screen", then the picture pauses
        x1 = next(x for x, y in self.clock() if abs(y - f) < 1e-9) - t0             # clip second of the decision frame
        cc = lambda p: clip_at(K, p)
        hit = cc(M['contact.pin'])
        fl = [self.ring(['O5'], 'attacker', w('five') - 0.1, hit - 0.05, 0.25, 0.2),
              {'painter': 'screenImpact', 'args': {'screener': 'O5', 'defender': 'X3', 't': M['contact.pin'], 'held': 2.2}, 'clip': [round(hit - 0.02, 3), round(d, 3)], 'in': 0.05, 'out': 0.0, 'beat': 'screen'},
              {'painter': 'room', 'args': {'at': [6.85, 1.2], 'max': 2.2}, 'clip': [round(x1 + 0.05, 3), round(d, 3)], 'in': 0.35, 'out': 0.0, 'beat': 'screen'},
              {**self.ring(['X3'], 'defender', x1 + 0.05, d, 0.3, 0.0), 'beat': 'screen'}]
        self.add('screen', K, T.moves(self.SCREEN, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'the weak side: five leaves the block and sets a blind screen on the low man of the zone; the point guard runs off it; the picture pauses on X3 behind the screen, the corner empty',
                 [{'ids': ['O5', 'X3', 'O1'], 't0': p0, 't1': f}], floor=fl, calm=[self.calm(['O5', 'X3', 'O1', 'X5'], x1 - 0.1, d + 0.3, 0.5)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the same play second, closer on the weak side: now the screen is the idea')

    # ---- 5 natural speed: the skip, the catch, the shot, the net
    def finish(self):
        b, d, t0, M, a = self.b, self.d('finish'), self.t('finish'), self.M, self.S['cams']['finish']
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.shots[self.at['screen']]['time'][-1][1]
        rel = fr(w('corner.') + self.S.get('skip_at', 0.09))                 # the skip leaves the hands as "corner" is said (inside the word)
        mk = fr(rel + (b.make - M['skip.release']))                          # real time from the pass to the net
        y_mk = M['skip.release'] + (mk - rel)
        end = min(b.play['duration'] - 0.05, y_mk + 0.2)
        K = self.seg([[0, p0], [rel, M['skip.release']], [mk, y_mk], [d, end]])
        cc = lambda p: clip_at(K, p)
        fn = self.S.get('finish_need', {})
        need = [(0, {'ids': fn.get('wide', ['O1', 'X3', 'O5', 'O4']), 'ball': True, 'rim': True, 'extra': self.CORNER, 'safe': SAFE, 'rest': 0.18}),
                (cc(M['skip.catch']) - fn.get('lead', 0.25), {'ids': fn.get('close', ['O1', 'X3']), 'rim': True, 'extra': list(b.arc(b.shot['t0'], b.make)) + self.CORNER, 'safe': SAFE, 'rest': 0.2})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.35, calm=0.45)
        fl = [self.line('O4', self.pos('O1', M['skip.catch']), rel - 0.05, cc(M['skip.catch']) + 0.3, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3)]
        self.add('finish', K, cam, 'tacticalV21', 'tactical', 'natural speed: the diagonal skip from four, the point guard catches beyond the arc in the corner, X3 arrives late, the three goes in',
                 [{'ids': ['O1', 'X3'], 't0': M['skip.release'], 't1': b.make}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay'],
                 again='the moment the teaser stopped on, now it goes on: the catch and the shot')

    # ---- 6 the decisive seconds from higher, same side: roles swapped, X3 followed, the other read on the decision frame
    def replay(self):
        b, d, M, a = self.b, self.d('replay'), self.M, self.S['cams']['replay']
        p0, hold, dec, frz = self.S['replay_from'], self.S['replay_hold'], self.S['replay_decision'], self.S['replay_freeze']
        hold = fr(hold)
        r1 = fr(hold + (dec - p0))
        dec = p0 + 0.0035 + (r1 - hold)                                      # the decision frame, on a frame
        r2 = r1 + fr(frz)
        K = self.seg([[0, p0], [hold, p0 + 0.0035], [r1, dec], [r2, dec + 0.0035], [d, dec + 0.0035 + (d - r2)]])
        assert K[-1][1] > M['shot.release'] and K[-1][1] < b.make, 'replay: it ends with the ball in the air (the possession ends once)'
        cc = lambda p: clip_at(K, p)
        rs = (0.05, 0.16, 0.2, 0.22)                                          # no subtitles in the replay: only the app's bottom 20 % stays free
        need = [(0, {'ids': ['O1', 'O4', 'O5', 'X3'], 'rim': True, 'ball': False, 'extra': self.CORNER, 'safe': rs, 'rest': 0.3}),          # both ways of the swap 1 <-> 4
                (hold + 0.55, {'ids': ['O1', 'O5', 'X3'], 'rim': False, 'ball': False, 'extra': self.CORNER, 'safe': rs, 'rest': 0.3})]     # then nearer: X3 behind the screen, the guard and the pass inside (the replay ends before the rim matters)
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.5)
        fl = [self.route('O1', M['cut.start'], M['skip.catch'], 0.08, hold + 0.55, full=True, beat='roles'),
              self.route('O4', M['replace.start'], M['reverse.catch'], 0.08, hold + 0.55, full=True, beat='roles'),
              {'painter': 'chase', 'args': {'d': 'X3', 'o': 'O1', 'from': round(M['corner.start'] + 0.35, 3), 'tail': 3.5}, 'clip': [round(hold + 0.62, 3), round(d, 3)], 'in': 0.3, 'out': 0.0, 'beat': 'read'},
              {'painter': 'passOption', 'args': {'a': 'O1', 'b': 'O5', 'bend': self.S.get('option_bend', 0.2)}, 'clip': [round(r1 + 0.05, 3), round(r2, 3)], 'in': 0.1, 'out': 0.15, 'beat': 'read'}]
        self.add('replay', K, cam, 'tacticalV21', 'aerial',
                 'the decisive seconds again from higher on the same side: one and four have swapped places (both ways), X3 is followed round the screen to the corner, the picture pauses on the decision with the other read dashed (the pass inside to five if X3 closes out)',
                 [{'ids': ['O1', 'X3', 'O5'], 't0': p0, 't1': K[-1][1]}], floor=fl, calm=[self.calm(['O1', 'X3', 'O5'], r1 - 0.1, r2 + 0.2, 0.5)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'], again='the replay, marked REPLAY: X3 followed and the other read')

    # ---- 7 the question over the pass and the cut again; the camera lands on the first picture of the reel
    def close(self):
        b, d, a = self.b, self.d('close'), self.S['cams']['close']
        first = self.shots[self.at['hookA']]
        p1 = first['time'][0][1]
        K = self.seg([[0, 0.0], [max(0.0, d - p1), 0.0005], [d, p1]])       # real time into the first frame of the reel: it loops (a short still first when the shot is longer)
        P = list(b.crowd(['O1', 'O2', 'X1', 'X2', 'O4'], [0.0, 1.0, 1.6, 2.2], rim=True))
        start = T.fit(P, a[0], a[1], a[2], (0.06, 0.16, 0.3, 0.3), rest=0.25)
        go = max(0.25, d - self.S.get('close_move', 2.95))                  # the camera waits under the question (its room must stay free), then lands on the first picture
        cam = T.moves(start, [(go, d, first['camera'][0]['rig'])], d, push=0.004)
        self.add('close', K, cam, 'socialV21', 'hero', 'the question stands over the first pass and the cut of the guard again; the camera comes down to the first picture of the reel, so that it loops',
                 [{'ids': ['O1', 'O2'], 't0': 0.0, 't1': p1}], allow=['line', 'angle', 'replay', 'flight', 'contact', 'speed'],
                 again='the loop: the first pass and the cut again under the question, landing on the first picture')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center', 'right'], 'min_dur': 0.9, **k}
        L = [H(Ti['give'], s('gives') - 0.05, s('cuts') + 0.5, A(size=92, min=60)),
             H(Ti['replace'], s('replaces') - 0.1, s('top.', 'top.') + 0.05, A(size=92, min=60)),
             H(Ti['corner'], s('corner.') - 0.05, self.film('finish', self.b.make) + 0.3, A(size=92, min=60)),
             H(Ti['question'], t('close') + 0.2, min(t('last') - 0.05, t('close') + 0.2 + S.get('question_for', 9.0)), A(size=104, min=70, min_dur=2.5, align=['center', 'left', 'right']))]
        L.append({'type': 'replay', 't0': round(t('replay') + 0.05, 3), 't1': round(t('close') - 0.1, 3), 'args': {'label': 'REPLAY', 'speed': False}})   # it pauses twice: no x0.0
        e = S['end']
        if e.get('mark'):                                                    # the 2026 logo over the close (left out when the close has no free room for it)
            L.append({'type': 'mark', 't0': round(e['mark'], 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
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
        out, b, M = [], self.b, self.M
        film, say = self.film, self.say
        total = self.cut['last'] / FPS
        if not 21.0 <= total <= 27.0:
            out.append(f'length {total:.2f} s outside 21-27 s')
        if self.words[0]['start'] > 0.12:
            out.append(f"the first word starts at {self.words[0]['start']:.2f} s (brief: within 0.12 s)")
        if abs(self.t('setup') - 1.6) > 0.02:
            out.append('the teaser does not end at 1.6 s')
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            last = K[-1][1]
        for k in self.at:                                                            # speeds as the renderer draws them: its curve sampled on the frames
            s = self.shots[self.at[k]]
            K = s['time']
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            ys = [play_at(K, i / FPS) for i in range(round(s['duration'] * FPS) + 1)]
            vs = [(y1 - y0) * FPS for y0, y1 in zip(ys, ys[1:])]
            slow = [i for i, v in enumerate(vs) if 0.02 < v < 0.25]
            if slow:
                out.append(f'{k}: slow motion under 0.25 x on {len(slow)} frames (from {slow[0] / FPS:.2f} s)')
            if max(vs) > 1.02:
                out.append(f'{k}: time runs {max(vs):.3f} x faster than real (at {vs.index(max(vs)) / FPS:.2f} s)')
            for r, c in PASSES + (('shot.release', None),):                 # passes and the shot at real speed wherever they are seen
                p, q = M[r], (M[c] if c else b.make)
                w = [v for (y0, y1), v in zip(zip(ys, ys[1:]), vs) if y0 >= p - 1e-6 and y1 <= q + 1e-6]
                if w and (max(w) > 1.02 or min(w) < 0.98):
                    out.append(f'{k}: {r.split(".")[0]} seen at {min(w):.2f}-{max(w):.2f} x (passes and shots keep their real speed)')
        sync = [('setup', M['give.release'], say('gives'), 0.15, 'the pass to the wing does not leave on "gives"'),
                ('setup', M['reverse.catch'], say('top.'), 0.3, 'four does not catch at the top on "top"'),
                ('screen', M['contact.pin'], say('screen'), 0.3, 'the screen does not hit X3 on "screen"'),
                ('finish', M['shot.release'], say('shoot'), 0.15, 'the shot does not leave on "shoot"')]
        for k, p, at, tol, msg in sync:
            if abs(film(k, p) - at) > tol:
                out.append(f'{msg} ({film(k, p):.2f} vs {at:.2f} s)')
        k0, k1 = say('corner.'), say('corner.', 'corner.')                       # the skip leaves while "corner" is said
        if not k0 - 0.1 <= film('finish', M['skip.release']) <= k1:
            out.append(f"the skip ({film('finish', M['skip.release']):.2f} s) does not leave on \"corner\" ({k0:.2f}-{k1:.2f} s)")
        c0, c1 = say('Catch,'), say('Catch,', 'Catch,')
        if not c0 - 0.12 <= film('finish', M['skip.catch']) <= c1 + 0.05:
            out.append(f"the catch ({film('finish', M['skip.catch']):.2f} s) is not on \"Catch\" ({c0:.2f}-{c1:.2f} s)")
        if film('finish', b.make) > self.t('replay') - 0.3:
            out.append('finish: the shot ends before the net has moved')
        q = next(x for x in self.layers() if x['type'] == 'headline' and 'GUARD' in ' '.join(x['args']['lines']).upper())
        if q['t1'] - q['t0'] < 2.5:
            out.append(f"the final question stands {q['t1'] - q['t0']:.2f} s (brief 1.6 s; reading time 2.5 s)")
        cl, first = self.shots[self.at['close']], self.shots[self.at['hookA']]
        if abs(cl['time'][-1][1] - first['time'][0][1]) > 1e-3 or any(abs(x - y) > 0.02 for x, y in zip(T.vec(cl['camera'][-1]['rig']), T.vec(first['camera'][0]['rig']))):
            out.append('close: the last picture does not lead into the first one (no loop)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for c in self.cues:
            lines = c['text'].split('\n')
            if len(lines) > 2 or max(map(len, lines)) > 30:
                out.append(f"subtitle too long: {c['text']!r}")
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]

    def facts(self):
        """what may be said or drawn as a number: measured on the drawn bodies"""
        b, M = self.b, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        o1 = b.at('O1', M['skip.catch'])[:2]
        x3, o5 = b.at('X3', self.S['replay_decision'])[:2], b.at('O5', self.S['replay_decision'])[:2]
        p = b.at('O1', self.S['replay_decision'])[:2]
        ux, uy = o5[0] - p[0], o5[1] - p[1]
        L = math.hypot(ux, uy)
        off = abs((x3[0] - p[0]) * uy - (x3[1] - p[1]) * ux) / L
        return {'X3_to_O1_at_catch_m': dist('X3', 'O1', M['skip.catch']), 'X3_to_O1_at_release_m': dist('X3', 'O1', M['shot.release']),
                'O1_catch_xy': [round(float(x), 2) for x in o1], 'O1_catch_to_rim_m': round(math.dist(o1, T.HOOP[:2]), 2),
                'X3_off_the_O1_O5_lane_at_decision_m': round(off, 2), 'O1_to_O5_at_decision_m': round(L, 2),
                'X5_to_O5_at_decision_m': dist('X5', 'O5', self.S['replay_decision']), 'O4_to_X1_at_reverse_catch_m': dist('O4', 'X1', M['reverse.catch'])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/msu2.json')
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
    print('SPEEDS', json.dumps(r.speeds()))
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
