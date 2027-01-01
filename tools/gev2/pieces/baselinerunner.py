#!/usr/bin/env python3
"""ZONE BUSTERS 08, THE BASELINE RUNNER vs the 3-2 zone (owner brief 1 Jan 2027, prompts/E2A_ZB_08_Baseline_Runner.txt). One play (tools/gev2/tactics/scenarios/zb08/gev2-zb08.json:
1 fakes the pass to 3 so X4 sinks, reversal 1 -> 2, 3 sprints along the baseline behind both posts, 5 shows his hands on the right block and holds X5 a beat, 4 keeps X4 on the weak side,
2 passes outside to 3 in the right corner: three over the late recovery of X5), one Nathaniel take, Graphics Engine V3. Reusable for any baseline-runner / skip action against a zone.

    python3 tools/gev2/pieces/baselinerunner.py tools/gev2/pieces/stories/zb08-baseline-runner.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

SHOTS   teaser  0-1.6 s: in motion, the runner from the left corner toward the right one, cut before the pass, no header (the future: no clock)
        main    elevated, ten men, one forward play clock from here to the basket: a faint 3-2 shape that goes with the first pass; the fake on "Watch Three", the swing on
                "ball", the run drawn as a continuous line while "he sprints behind both posts" (RUN THE BASELINE)
        key     closer on the ball side, off-ball slow motion on the words: 5 shows his hands (HOLD THE POST), the low defender hesitates; a brief freeze at his decision with the
                empty corner lit on the floor
        finish  natural speed again: the pass leaves on "Three", caught with both feet behind the arc, the shot, the net just after "up" (CORNER THREE)
        replay  from higher, same side: follow X5; frozen on the decision frame with ONE short dashed line to 5 on the block (the other read), the catch behind the arc
        end     "How would you chase this runner?" on screen, not voiced; the camera lands on the first picture of the teaser and the play time meets it: the reel loops
RULES   gold = attack, ice = defence; continuous line = a cut, dashed = a pass; never more than two graphics at once (a title and the thing it names are one idea: same `beat`);
        titles are `headline` layers placed by placement.py, left or centre, never in the right 15 % (the buttons of the apps); what matters stays out of the top 12 %, the bottom
        20 % (and the subtitle band) and the right 15 %; passes and the shot at real speed, slow motion only off the ball.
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
ORDER = ['teaser', 'main', 'key', 'finish', 'replay', 'end', 'last']
CLOCKED = ('main', 'key', 'finish')
WHITE, GOLD = V1.WHITE, V1.GOLD
SAFE = (0.05, 0.16, 0.21, 0.31)           # left, right (app buttons: 15 %), top (titles), bottom (subtitles) kept free of what matters
CAST = {'handler': 'O1', 'wing': 'O2', 'runner': 'O3', 'weak': 'O4', 'post': 'O5', 'top_l': 'X1', 'top_m': 'X2', 'top_r': 'X3', 'low_l': 'X4', 'low_r': 'X5'}
#: the 3-2 as a shape: the three up top, the two low, the sides
LINKS = [['X1', 'X2'], ['X2', 'X3'], ['X1', 'X4'], ['X3', 'X5'], ['X4', 'X5']]
#: the backboard's top corners (m): kept inside the fit of the close shots, so the titles above it have room
BOARD = [[0.9, 1.2, 3.95], [-0.9, 1.2, 3.95]]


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
        a = C['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 0.7, 1.4, 2.0, 2.7, 3.2], rim=True), a[0], a[1], a[2], (0.04, 0.16, 0.2, 0.3), rest=0.1)
        a = C['main2']                                          # after the swing: the ball side and the run behind the posts, the weak side still in
        side = [c['wing'], c['runner'], c['weak'], c['post'], c['top_m'], c['top_r'], c['low_l'], c['low_r']]
        self.MAIN2 = T.fit(b.crowd(side, [2.7, 3.1, 3.45], rim=True), a[0], a[1], a[2], (0.04, 0.16, 0.2, 0.3), rest=0.1)
        a = C['key']
        five = [c['wing'], c['runner'], c['post'], c['top_r'], c['low_r']]
        # the board's top corners too: the titles live above it (HOLD THE POST had no room at the top when the board reached into the band)
        self.KEY = T.fit(b.crowd(five, [3.44, 3.8, 4.1, 4.4, 4.6], rim=True, extra=BOARD if S.get('key_board', True) else []), a[0], a[1], a[2], SAFE, rest=0.1)
        a = C['finish']
        four = [c['wing'], c['runner'], c['low_r'], c['top_r']]
        self.FIN = T.fit(b.crowd(four, [4.6, 4.9, M['corner.catch'], M['shot.release']], rim=True, extra=b.arc(M['shot.release'], b.make)), a[0], a[1], a[2], SAFE, rest=0.1)
        a = C['replay']
        self.REP = T.fit(b.crowd(five, [S.get('replay_from', 4.3), M['DECISION'], 5.0, M['corner.catch'], 6.0], rim=True), a[0], a[1], a[2], C.get('replay_safe', SAFE), rest=0.2)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def pas(self, a, b, z0, z1, beat, w=0.05):
        """a pass, dashed (white), from the passer's feet to the place of the catch"""
        it = self.line(a, b, z0, z1, WHITE, w, dash=[0.26, 0.2], draw=0.3)
        it['beat'] = beat
        return it

    def ring(self, ids, state, a, z, i=0.25, o=0.25, beat=None):
        it = super().ring(ids, state, a, z, i, o)
        if beat:
            it['beat'] = beat
        return it

    def plan(self):
        """ONE slow motion from the end of the swing ramp (main) to the brake into the freeze (key), the same speed over the cut; the freeze stands at play second
        `freeze_play` and begins while `freeze_on` is said"""
        S, M = self.S, self.M
        t_main, t_key = self.t('main'), self.t('key')
        fake = self.say(S.get('fake_after', 'Three.'), 'Three.') + S.get('fake_gap', 0.13) - t_main          # the fake right after "Watch Three."
        catch = fake + (M['swing.catch'] - M['fake.start'])                                                  # fake and swing at real time: the swing leaves on "ball"
        g2 = 0.12
        pg = M['swing.catch'] + g2
        r1, p1 = catch + g2 + 0.35, pg + 0.15 * 0.8 + 0.2 * 0.5                                            # a short ramp from real time into the slow motion (0.8 x, 0.5 x)
        stop = self.say(S.get('freeze_on', 'defender')) + S.get('freeze_late', 0.15) - t_key
        brake, pf = S.get('brake', 0.3), S.get('freeze_play', 4.585)
        span = (t_key + stop - brake) - (t_main + r1)
        sl = (pf - p1) / (span + brake * 0.45)
        self.P = dict(fake=fake, catch=catch, g2=g2, pg=pg, r1=r1, p1=p1, stop=stop, brake=brake, pf=pf, sl=sl, pa=pf - brake * sl * 0.45)

    # ---- 1 the teaser: the run along the baseline, cut before the pass (no header, no clock: it is the future)
    def teaser(self):
        b, c, d, S = self.b, self.c, self.d('teaser'), self.S
        p0 = S.get('teaser_from', 2.70)
        K = self.seg([[0, p0], [d, p0 + d]])                      # real time
        self.teaser_K = K
        a = S['cams']['teaser']
        sf = tuple(a.get('safe', (0.06, 0.17, 0.26, 0.31)))
        # who the camera keeps, by role, from which second on (story `need`): the runner and the low defender he passes behind
        roles = a.get('need', [[0, ['runner', 'weak', 'low_l']], [a.get('switch', 0.75), ['runner', 'post', 'low_r']]])
        need = [(t, {'ids': [c.get(r, r) for r in ids], 'ball': False, 'rim': a.get('rim', True), 'safe': sf, 'rest': a.get('rest', 0.3)}) for t, ids in roles]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=a.get('look', 0.4), calm=a.get('calm', 0.45))
        self.teaser_cam = cam
        fl = [self.ring([c['runner']], a['ring'], 0.0, d, 0.25, 0.0, beat='run')] if a.get('ring') else []          # "your shooter": a thin ring under the runner
        self.add('teaser', K, cam, 'socialV21', 'hero', 'in motion: the shooter sprints from the left corner along the baseline behind the posts toward the right corner; the cut comes before the pass',
                 [{'ids': [c['runner']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['runner'], c['post'], c['low_r'], c['weak'], c['low_l']], 0.0, d + 0.3, 0.35)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact', 'ball'])

    # ---- 2 the formation from above, ten men; the 3-2 named faint until the first pass; the fake, the swing and the run on their words
    def main(self):
        b, c, d, t0, M = self.b, self.c, self.d('main'), self.t('main'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        P, g = self.P, 0.25
        fake, catch, g2, pg, r1, p1, sl = P['fake'], P['catch'], P['g2'], P['pg'], P['r1'], P['p1'], P['sl']
        # the renderer reads the table as a monotone cubic (tactical21.play_at): a key between two runs of the same speed keeps that speed exactly, hence the guards
        K = self.seg([[0, 0.0], [fake - g, M['fake.start'] - g], [fake, M['fake.start']], [catch, M['swing.catch']], [catch + g2, pg], [catch + g2 + 0.15, pg + 0.12], [r1, p1],
                      [r1 + 0.3, p1 + 0.3 * sl], [d, p1 + (d - r1) * sl]])
        self.main_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        sw0, sw1 = cc(M['swing.release']), cc(M['swing.catch'])
        run0 = w('he') - 0.05
        # the 3-2 is gone before the first pass is drawn (one idea at a time: the zone, then the pass; the runner's ring and route are one idea)
        fl = [{'painter': 'zoneShape', 'args': {'ids': ['X1', 'X2', 'X3', 'X4', 'X5'], 'links': LINKS, 'a': self.S.get('zone_alpha', 0.62), 'word': '3-2', 'at': self.S.get('zone_word_at', [0.0, 4.35]), 'size': 0.6},
               'clip': [0.15, round(sw0 - 0.07, 3)], 'in': 0.5, 'out': 0.3, 'beat': 'zone'},
              self.pas(c['handler'], self.pos(c['wing'], M['swing.catch']), sw0 - 0.06, sw1 + 0.2, 'swing'),
              {'painter': 'ghostRoute', 'args': {'id': c['runner'], 'from': M['run.start'], 'to': M['corner.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(run0, 3), round(d, 3)], 'in': 0.3, 'out': 0.0, 'beat': 'run'}]
        if self.S.get('watch_ring'):                                                                  # "Watch Three.": his ring, until his route takes over
            fl.append(self.ring([c['runner']], self.S['watch_ring'], w('Watch') - 0.05, run0 + 0.4, 0.25, 0.3, beat='run'))
        cam = T.moves(self.MAIN, [(sw1 - 0.2, d if self.S.get('key_move') else d + 0.6, self.MAIN2)], d, push=0.002)      # with key_move the camera settles at the seam and the key moves on from there
        self.main_cam = cam
        self.add('main', K, cam, 'tacticalV21', self.S.get('main_role', 'tactical'),          # story main_role 'wide': the elevated shot of all ten (judged as a wide shot)
                 'from above, ten men: the 3-2 named faint until the first pass; 1 fakes to 3 and X4 sinks, the reversal 1 -> 2, 3 starts along the baseline behind the posts, 4 keeps X4 on the weak side',
                 [{'ids': ALL, 't0': 0.0, 't1': M['swing.catch']}, {'ids': [c['wing'], c['runner'], c['post'], c['weak'], c['low_l'], c['low_r']], 't0': M['swing.catch'], 't1': self.main_end}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the teaser: the play from its first second, from above')
        self.marks_film = {'fake': t0 + fake, 'swing': t0 + sw0, 'swing_catch': t0 + sw1}

    # ---- 3 THE KEY: closer on the ball side, slow: 5 shows his hands, X5 hesitates; a brief freeze at his decision, the empty corner lit
    def key(self):
        b, c, d, t0, M = self.b, self.c, self.d('key'), self.t('key'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        P = self.P
        p0, stop, brake, pa, pf = self.main_end, P['stop'], P['brake'], P['pa'], P['pf']           # slow motion, a short brake, the picture stops while "the low defender" is said
        K = self.seg([[0, p0], [stop - brake - 0.3, pa - 0.3 * P['sl']], [stop - brake, pa], [stop, pf], [d, pf + 0.003]])
        self.freeze = K[-1][1]
        cc = lambda t: clip_at(K, t)
        post0, post1 = w('Five') - 0.05, w('That') - 0.1
        x50 = w('That') - 0.05
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['runner'], 'from': M['run.start'], 'to': M['corner.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [0.0, round(w('inside.', 'inside.') + 0.1, 3)], 'in': 0.0, 'out': 0.3, 'beat': 'run'},
              self.ring([c['post']], 'attacker', post0, post1, 0.3, 0.25, beat='post'),
              self.ring([c['low_r']], 'helper', x50, d, 0.3, 0.0, beat='x5'),
              {'painter': 'emptyCorner', 'args': {'corner': 'right'}, 'clip': [round(stop - 0.05, 3), round(d, 3)], 'in': 0.3, 'out': 0.0, 'beat': 'space'}]
        # no cut on the screen: the camera of the formation goes on and moves in to the ball side (a cut between two framings of the same size and angle reads as a jump cut)
        cam = T.moves(self.main_cam[-1]['rig'], [(0.0, self.S.get('key_move', 1.0), self.KEY)], d, push=0.0) if self.S.get('key_move') else T.moves(self.KEY, [], d, push=0.0)
        self.key_cam = cam
        self.add('key', K, cam, 'tacticalV21', 'tactical',
                 'closer on the ball side, slow: 3 runs behind the right post, 5 shows his hands and holds X5, X3 is on 2; the picture stops at X5\'s decision with the right corner empty',
                 [{'ids': [c['wing'], c['runner'], c['post'], c['low_r']], 't0': p0, 't1': self.freeze}], floor=fl,
                 calm=[self.calm([c['wing'], c['runner'], c['post'], c['low_r'], c['top_r']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same play second, closer on the ball side: now the post and the low defender are the idea')
        self.marks_film.update({'freeze0': t0 + stop, 'freeze1': t0 + d})

    # ---- 4 THE FINISH: natural speed again; the pass leaves on "Three", the catch behind the arc, the shot, the net after "up"
    def finish(self):
        b, c, d, t0, M = self.b, self.c, self.d('finish'), self.t('finish'), self.M
        p0 = self.freeze
        a1, v1, v2, g = 0.16, 0.3, 0.7, 0.08                                                         # out of the freeze: 0.3 x, 0.7 x, then real time a little before the release
        pa, pg = p0 + a1 * v1, M['corner.release'] - g
        assert pg > pa, 'finish: the freeze ends too close to the pass'
        r0 = a1 + (pg - pa) / v2
        rel = r0 + g
        K = self.seg([[0, p0], [a1, pa], [r0, pg], [rel, M['corner.release']], [d, M['corner.release'] + d - rel]])
        self.finish_K = K
        cc = lambda t: clip_at(K, t)
        fl = [self.pas(c['wing'], self.pos(c['runner'], M['corner.catch']), rel - 0.05, cc(M['corner.catch']) + 0.3, 'corner')]
        # out of the freeze the same camera follows the ball to the corner (no jump cut on the frozen frame)
        cam = T.moves(self.key_cam[-1]['rig'], [(0.0, self.S.get('finish_move', 0.8), self.FIN)], d, push=0.0) if self.S.get('finish_move') else T.moves(self.FIN, [], d, push=0.002)
        self.add('finish', K, cam, 'tacticalV21', 'tactical',
                 'natural speed: 2 passes outside to 3 in the right corner, both feet behind the arc, the shot over X5\'s late closeout, the net',
                 [{'ids': [c['wing'], c['runner'], c['low_r']], 't0': p0, 't1': M['shot.release']}, {'ids': [c['runner']], 't0': M['shot.release'], 't1': b.make}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay'], again='the frozen moment goes on: the pass, the catch, the shot')
        self.marks_film.update({'release': t0 + rel, 'catch': t0 + cc(M['corner.catch']), 'shot': t0 + cc(M['shot.release']), 'make': t0 + cc(b.make)})

    # ---- 5 THE REPLAY from higher, same side: follow X5; frozen on the decision frame, ONE short dashed line to 5 (the other read); the catch behind the arc
    def replay(self):
        b, c, d, M, S = self.b, self.c, self.d('replay'), self.M, self.S
        p0, sp, hold = S.get('replay_from', 4.3), S.get('replay_speed', 0.6), S.get('replay_hold', 1.2)
        f, br = M['DECISION'], 0.35                                                                 # brake at half speed into the decision frame, ease out of it, then steady
        a = br + (f - p0 - br * sp / 2) / sp
        q = f + 0.0015
        K = self.seg([[0, p0], [a - br, f - br * sp / 2], [a, f], [a + hold, q], [a + hold + 0.3, q + 0.3 * sp / 2], [a + hold + 0.6, q + 0.3 * sp * 1.5], [d, q + 0.3 * sp * 1.5 + (d - a - hold - 0.6) * sp]])
        cc = lambda t: clip_at(K, t)
        alt = self.pas(c['wing'], c['post'], a + 0.05, a + hold - 0.05, 'x5', w=0.045)
        alt['in'], alt['out'] = 0.2, 0.15
        fl = [self.ring([c['low_r']], 'helper', 0.1, d, 0.25, 0.0, beat='x5'),
              self.ring([c['post']], 'attacker', a + 0.05, a + hold - 0.05, 0.2, 0.15, beat='x5'),
              alt,
              {'painter': 'bodyRoute', 'args': {'id': c['low_r'], 'from': f, 'to': K[-1][1], 'tail': 3.5, 'k': 0.7}, 'clip': [round(a + hold, 3), round(d, 3)], 'in': 0.2, 'out': 0.0, 'beat': 'x5'}]
        self.add('replay', K, T.moves(self.REP, [], d, push=0.0), 'tacticalV21', 'aerial',
                 'the replay from higher, same side: X5 held by 5, frozen at the decision with the other read (one dashed line to 5 on the block), then X5 too late to the corner; 3 lands behind the arc',
                 [{'ids': [c['wing'], c['runner'], c['post'], c['low_r']], 't0': p0, 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['wing'], c['runner'], c['post'], c['low_r'], c['top_r']], 0.0, d + 0.3, 0.5)], look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the replay, marked REPLAY')
        self.replay_K = K
        self.marks_film.update({'rep_freeze0': self.t('replay') + a, 'rep_freeze1': self.t('replay') + a + hold, 'rep_catch': self.t('replay') + cc(M['corner.catch'])})

    # ---- 6 THE END: the question on screen (not voiced); the camera lands on the first picture of the teaser, the play time meets it: the reel loops
    def end(self):
        b, c, d, S = self.b, self.c, self.d('end'), self.S
        p1 = self.teaser_K[0][1]
        K = self.seg([[0, p1 - d], [d, p1]])
        first = self.teaser_cam[0]['rig']
        a = S['cams'].get('end', {})
        if a.get('runner'):                                  # the teaser is close on the runner: here he waits deep in the corner, so the camera starts on him there and follows his start
            tz = S['cams']['teaser']
            r = T.fit(b.crowd([c['runner']], [p1 - d + 0.05, (p1 - d + self.M['run.start']) / 2, self.M['run.start']]), first['yaw'], first['pitch'] - a.get('up', 3.0), first['fov'],
                      tuple(a.get('safe', tz.get('safe', (0.16, 0.24, 0.3, 0.38)))), rest=a.get('rest', tz.get('rest', 0.45)))   # lower in the picture: the question stands over the dark stands, not over the baseline board
            start = {**r, 'dist': r['dist'] * a.get('back', 1.1)}
            cam = T.moves(start, [(a.get('move_from', 1.4), d, first)], d, push=0.0)
        else:
            start = {**first, 'dist': first['dist'] * a.get('back', 1.1), 'pitch': first['pitch'] - a.get('up', 3.0)}
            cam = T.moves(start, [(0.0, d, first)], d, push=0.0)
        self.add('end', K, cam, 'socialV21', 'hero', 'the question stands; the runner waits in the left corner and starts: the last picture is the first one of the reel',
                 [{'ids': [c['runner']], 't0': K[0][1], 't1': p1}], allow=['line', 'angle', 'replay', 'flight', 'contact', 'ball', 'speed'], again='back to the start: the loop')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k}
        H = lambda lines, t0, t1, beat: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'beat': beat, 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': A(size=70, min=48)}}
        L = [H(Ti['run'], s('he') - 0.02, t('key') - 0.06, 'run'),
             H(Ti['post'], s('Five') - 0.05, s('That') - 0.08, 'post'),
             H(Ti['corner'], t('finish') + 0.05, t('replay') - 0.08, 'corner'),
             {'type': 'replay', 't0': round(t('replay') + 0.08, 3), 't1': round(t('end') - 0.06, 3), 'args': {'label': 'REPLAY', 'speed': False}}]
        e = S['end']
        L.append({'type': 'statement', 't0': round(t('end') + e.get('question_at', 0.12), 3), 't1': round(t('last'), 3), 'args': {'lines': e['question'], 'align': 'left', 'w': e.get('w', 0.85), 'y': e.get('y', 0.2), 'size': e.get('size', 104), 'scrim': e.get('scrim', 0.85)}})
        L.append({'type': 'mark', 't0': round(t('end') + e.get('mark_at', 0.35), 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {'w': 0.16, 'y': 0.72})})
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
        self.marks_film = {}
        self.plan()
        self.teaser(), self.main(), self.key(), self.finish(), self.replay(), self.end()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        e = {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}
        if self.S.get('composition'):
            e['composition'] = self.S['composition']
        return e

    def check(self):
        out, b, M, F = [], self.b, self.M, self.marks_film
        s = self.say
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if self.words[0]['start'] > 0.12:
            out.append(f"the first word comes at {self.words[0]['start']:.2f} s (brief: within 0.12 s)")
        if not s('Three.') + 0.0 <= F['fake'] <= s('As') + 0.05:
            out.append(f"main: the fake ({F['fake']:.2f}) is not between \"Watch Three.\" and \"As\"")
        if not s('ball') - 0.15 <= F['swing'] <= s('changes') + 0.1:
            out.append(f"main: the swing leaves at {F['swing']:.2f}, not on \"ball changes\"")
        if not s('finds') - 0.05 <= F['release'] <= s('the', 'corner.', a=s('finds')) - 0.2:
            out.append(f"finish: the pass leaves at {F['release']:.2f}, not on \"finds Three\"")
        if F['make'] < s('up.', 'up.') - 0.02:
            out.append(f"finish: the net ({F['make']:.2f}) before \"Shot up\" is said")
        if F['make'] > self.t('replay') - 0.35:
            out.append('finish: the shot ends before the net has moved')
        if not (self.t('key') < F['freeze0'] < F['freeze1'] <= self.t('finish') + 1e-6):
            out.append('key: the freeze is not inside the key shot')
        if F['freeze1'] - F['freeze0'] > 2.4:
            out.append(f"key: freeze {F['freeze1'] - F['freeze0']:.2f} s is not brief")
        for kk in ('main', 'key', 'finish', 'replay', 'end', 'teaser'):                      # speed frame by frame on the curve the renderer draws
            K, d = self.shots[self.at[kk]]['time'], self.d(kk)
            n = int(round(d * FPS))
            v = [(play_at(K, (i + 1) / FPS) - play_at(K, i / FPS)) * FPS for i in range(n)]
            still = [i for i in range(n) if v[i] < 0.02]
            for i, x in enumerate(v):
                near = any(abs(i - j) <= 0.6 * FPS for j in still)                      # into and out of a freeze the picture may brake
                if 0.02 <= x < self.S.get('min_speed', 0.22) and not near:
                    out.append(f'{kk}: slow motion {x:.2f} x under {self.S.get("min_speed", 0.22)} x at {i / FPS:.2f} s')
                    break
            if max(v, default=0) > self.S.get('max_speed', 1.08):
                out.append(f'{kk}: time runs {max(v):.2f} x faster than real at {v.index(max(v)) / FPS:.2f} s')
        K = self.finish_K                                                              # pass and shot at real speed
        for t0, t1, what in ((M['corner.release'], M['corner.catch'], 'pass'), (M['shot.release'], b.make, 'shot')):
            a, z = clip_at(K, t0), clip_at(K, t1)
            if abs((z - a) - (t1 - t0)) > 0.02:
                out.append(f'finish: the {what} is not at real speed ({t1 - t0:.2f} s of play in {z - a:.2f} s)')
        M2 = self.shots[self.at['main']]['time']
        a, z = clip_at(M2, M['swing.release']), clip_at(M2, M['swing.catch'])
        if abs((z - a) - (M['swing.catch'] - M['swing.release'])) > 0.02:
            out.append('main: the swing pass is not at real speed')
        lp = self.shots[self.at['end']]['time'][-1][1]
        if abs(lp + 1 / FPS - self.teaser_K[0][1]) > 1 / FPS + 1e-3:
            out.append('end: the last picture does not lead into the first one (loop)')
        q = next(x for x in self.layers() if x['type'] == 'statement')
        if q['t1'] - q['t0'] < 1.6:
            out.append('end: the question stands less than 1.6 s')
        if any(w['start'] > q['t0'] for w in self.words):
            out.append('end: the question is voiced')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 28]
        out += [f"subtitle with more than two lines: {q['text']!r}" for q in self.cues if q['text'].count('\n') > 1]
        for s_ in self.shots:
            if max(y for _, y in s_['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s_['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be said as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        x3 = b.at(c['runner'], M['corner.catch'])
        feet = [p for p in b.body(c['runner'], M['corner.catch'] + 0.3) if p[2] < 0.15]
        return {'x5_to_shooter_at_catch_m': dist(c['low_r'], c['runner'], M['corner.catch']),
                'x5_to_shooter_at_release_m': dist(c['low_r'], c['runner'], M['shot.release']),
                'x5_to_post_at_decision_m': dist(c['low_r'], c['post'], M['DECISION']),
                'catch_x_m': round(float(x3[0]), 2), 'catch_to_rim_m': round(math.dist(x3[:2], T.HOOP[:2]), 2),
                'lowest_points_x_after_catch': sorted(round(float(p[0]), 2) for p in feet)[:4],
                'pass_s': round(M['corner.catch'] - M['corner.release'], 3), 'flight_s': round(b.make - M['shot.release'], 3)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/baselinerunner.json')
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
    print('FILM', json.dumps({k: round(v, 3) for k, v in r.marks_film.items()}), 'slow', round(r.P['sl'], 4))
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
