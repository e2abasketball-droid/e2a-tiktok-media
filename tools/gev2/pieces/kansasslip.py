#!/usr/bin/env python3
"""E2A ZONE BUSTERS 06: KANSAS SLIP vs the 2-3 zone (owner brief E2A_ZB_06_Kansas_Slip.txt, 1 Jan 2027). Edit ID E2A-ZB-06-Kansas-Slip.
One play (tools/gev2/tactics/scenarios/kslip/gev2-kslip.json: 1 to 3, 1 slides right, 4 presents a screen on X2, 5 pins the middle man X5, 3 one dribble and back, 4 slips down the right
lane line, X4 hesitates between the slipper and the corner, 1 leads 4 to the lay-up), ONE Nathaniel take, Graphics Engine V3 (upgrade.py --look v3), format built on shortroll.py.

    python3 tools/gev2/pieces/kansasslip.py tools/gev2/pieces/stories/kansas-slip.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/kansasslip.py <story> --anim DIR --check

SHOTS (every moment comes from the play marks and the REAL voice: Scribe word times of the take, tools/gev2/pieces/stories/kansas-slip.words.json)
  hook    0-1.6 s, cinematic, real time: 4 leaves the screen and catches on the run; cut before the lay-up, no title (the first word is under 0.12 s).
  setup   elevated formation shot, real time, the whole possession from the top: the faint 2-3 shape fades on the first pass; 4 presents the screen on X2
          (bar + FAKE THE SCREEN) and leaves before the contact; 3's dribble lands on "dribble", the pass back on "gives".
  pin     closer, slow (about 0.3 x, no pass in it): 5's screen hits the middle man on "screens"; the picture stops on the bar and X5.
  slip    the key picture (ball, 4, X4, the corner, 5 and the rim): 4's way drawn (continuous = cut) on "Four", real time from "slips" (the feed at real speed),
          slow to the decision, a short stop on X4's choice (4's free floor, X4, READ THE CORNER), then real time: X4 stays home, the lay-up falls on "give up the layup".
  replay  after the basket, more from above, same side, REPLAY, follow X4: slow into the decision, stop with ONE short dashed line 4 -> 2 (the other read) on "corner open",
          then slow to the basket under "HELP OR STAY HOME?" (not voiced, >= 1.6 s).
  back    time runs back and the camera flies to the first picture of the hook: the last frame is the first frame (loop).
RULES  gold = attacker who matters, ice = defence; continuous line = cut, dashed = pass, bar = screen; graphics on the floor, gone when their action is over; never more than two graphics
       at once; titles are `headline` layers placed by tools/gev2/pieces/placement.py (never over players, ball, rim or trajectories); passes and shots at real speed in the main action.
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
ORDER = ['hook', 'setup', 'pin', 'slip', 'replay', 'back', 'last']
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.05, 0.15, 0.2, 0.28)          # left, right, top, bottom kept free of players (brief: top 12 %, bottom 20 %, right 15 %; titles above, subtitles below)
CAST = {'ball': 'O1', 'wing': 'O3', 'corner': 'O2', 'slipper': 'O4', 'screener': 'O5', 'middle': 'X5', 'low': 'X4', 'top': 'X2', 'on_ball': 'X1', 'weak': 'X3'}
ZONE23 = [[1.65, 7.05], [-1.65, 7.05], [-3.25, 2.55], [0.0, 2.75], [3.25, 2.55]]     # the five spots of the 2-3 (X1, X2 up; X4, X5, X3 down), engine metres
BOARD = [[0.9, 1.2, 2.9], [-0.9, 1.2, 2.9], [0.9, 1.2, 3.95], [-0.9, 1.2, 3.95]]       # the backboard: a lay-up is seen with its board, never on the edge of the picture


def fr(x):
    return round(x * FPS) / FPS


def speed(K, c, h=1 / 240):
    """speed of the play on the screen at clip second c, on the renderer's curve (monotone cubic through the keys)"""
    return (play_at(K, c + h) - play_at(K, c - h)) / (2 * h)


def speeds(K, p0, p1, n=60):
    """lowest and highest screen speed while the play runs from p0 to p1"""
    a, b = clip_at(K, p0), clip_at(K, p1)
    v = [speed(K, a + (b - a) * i / n) for i in range(n + 1)]
    return min(v), max(v)


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.order = ORDER
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        self.plan()
        b, c, M = self.b, self.c, self.M
        fit = lambda k, ids, times, rest, ball=False, extra=(): T.fit(b.crowd(ids, times, rim=True, ball=ball, extra=extra), *S['cams'][k], SAFE, rest=rest)
        # portrait: a formation is wider than it is deep, so the tactical cameras stand on the attack's left side and look across to the right, where the read happens
        self.MAIN = fit('main', ALL, [self.p_setup, 0.6, 1.2, M['entry.release']], 0.12)                                     # the formation and the 2-3 until the first pass
        self.STRONG = [c['ball'], c['wing'], c['slipper'], c['on_ball'], c['top'], c['screener'], c['middle'], c['weak'], c['low']]
        self.MAIN2 = fit('main2', self.STRONG, [M['entry.catch'], 2.6, 3.0, 3.5, M['back.catch']], 0.12)                      # it follows the ball to 3: dribble, pass back, the screen he shows
        self.PIN = fit('pin', [c['screener'], c['middle'], c['slipper']], [M['back.catch'], M['contact.pin'], self.f_pin], 0.2)
        self.KEY = fit('key', [c['ball'], c['slipper'], c['low'], c['corner'], c['screener'], c['middle']], [self.f_pin, M['feed.release'], M['feed.catch']], 0.16, ball=True)
        self.KEY2 = fit('key2', [c['slipper'], c['low'], c['corner']], [M['feed.catch'], self.D, self.D + 0.35, M['finish.release'], b.make], 0.16, ball=True, extra=BOARD)   # leans into the read
        self.REPLAY = fit('replay', [c['slipper'], c['low'], c['corner']], [self.p_replay, M['feed.catch'], self.D, M['finish.release'], b.make, self.p_end], 0.18, ball=True, extra=BOARD)

    # ---- the film plan: every cut from the marks and the real voice
    def plan(self):
        M, s, b = self.M, self.say, self.b
        self.C = M['back.catch']                                                    # the return pass is caught: the possession turns to the slip
        self.D = self.S.get('decision', 5.1)                                        # X4 nearest to the slipper: the frame of his choice
        push = M['bounce.start'] + self.S.get('push_after_start', 0.07)             # the ball leaves 3's hand for the one dribble (ball report of bodies.py)
        self.OFF = s('dribble') - push                                              # formation shot: film = play + OFF ("dribble" on the dribble)
        self.p_hook = self.S.get('hook_from', 3.45)
        self.f_pin = round(M['contact.pin'], 4)                                     # the pin picture stops on the hit
        cut = {'hook': 0, 'setup': round(1.6 * FPS)}
        cut['pin'] = round((self.C + self.OFF) * FPS)                               # the return pass is caught: cut to the screen
        self.p_setup = round(self.C - (cut['pin'] - cut['setup']) / FPS, 4)
        cut['slip'] = round(s('Four', a=s('defender.')) * FPS)                     # "Four slips": the key picture
        cut['replay'] = round(s('layup,', 'layup,') * FPS - self.S.get('replay_early', 1))
        cut['back'] = round(self.S.get('back_at', 20.1) * FPS)
        cut['last'] = round(self.S.get('length', 21.0) * FPS)
        self.cut = cut
        dec = s('corner') - 0.04 - cut['replay'] / FPS                              # the replay runs slow into the choice (v1, the last 0.3 s at a quarter), stopped on "corner"
        self.p_replay = round(self.D - 0.3 * 0.27 - (dec - 0.3) * self.S.get('replay_speed', 0.44), 4)
        self.p_end = self.S.get('replay_end', 6.76)                                # the replay stops before the bodies of 5 and X5 touch again after the make

    # ---- 1 the hook: 4 leaves the screen, catches on the run; cut before the lay-up (it is the future: no title, no clock)
    def hook(self):
        b, c, d = self.b, self.c, self.d('hook')
        p0 = self.p_hook
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        assert K[-1][1] < self.M['slip.jump'] - 0.15, 'hook: the cut must come before the lay-up'
        self.hook_K = K
        a = self.S['cams']['hook']
        need = [(0, {'ids': [c['slipper'], c['ball'], c['screener']], 'ball': True, 'rim': True, 'safe': (0.06, 0.16, 0.22, 0.27), 'rest': 0.25}),
                (0.9, {'ids': [c['slipper'], c['screener'], c['middle']], 'ball': True, 'rim': True, 'safe': (0.06, 0.16, 0.22, 0.27), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.4, calm=0.45)
        self.hook_rig = cam[0]['rig']
        self.add('hook', K, cam, 'socialV21', 'hero', 'the teaser in motion: 4 leaves the screen before the contact and catches on the run in the lane; cut before the lay-up (no title, no clock)',
                 [{'ids': [c['slipper'], c['ball']], 't0': p0, 't1': K[-1][1]}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])
        self.shots[-1].pop('shotClock', None)

    # ---- 2 the formation: the whole possession from the top, real time
    def setup(self):
        b, c, d, t0, M = self.b, self.c, self.d('setup'), self.t('setup'), self.M
        p0 = self.p_setup
        K = [[0, p0], [round(d, 4), round(p0 + d, 4)]]
        cc = lambda t: clip_at(K, t)
        e0 = cc(M['entry.release'])
        fake_in, fake_out = cc(M['fake.start'] + 0.85), cc(M['slip.start'])
        self.fake_title = (round(t0 + cc(M['fake.start']) + 0.1, 3), round(t0 + fake_out + 0.2, 3))
        fl = [{'painter': 'zone', 'args': {'poly': ZONE23, 'color': ICE, 'fill': 0.07, 'width': 0.03}, 'clip': [0.1, round(e0 + 0.15, 3)], 'in': 0.45, 'out': 0.45},      # faint 2-3, gone at the first pass
              {'painter': 'screen', 'args': {'id': c['slipper'], 'on': c['top'], 'color': GOLD}, 'clip': [round(fake_in, 3), round(fake_out + 0.02, 3)], 'in': 0.2, 'out': 0.18}]   # the screen he shows, gone when he slips
        cam = T.moves(self.MAIN, [(round(e0, 3), round(cc(M['entry.catch']) + 0.45, 3), self.MAIN2)], d, push=0.002)      # it follows the first pass to 3
        self.add('setup', K, cam, 'tacticalV21', 'wide',
                 'the formation from high on the left side, real time: 2-3 zone, 1 to 3 and the slide (the camera follows the pass), 4 shows the screen on X2, 5 walks into the middle man, 3 one dribble and back',
                 [{'ids': ALL, 't0': p0, 't1': M['entry.catch']}, {'ids': self.STRONG[:7], 't0': M['entry.catch'], 't1': K[-1][1]}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the hook: the possession from its start, under the formation camera')

    # ---- 3 the pin: 5's screen hits the middle man on "screens"; slow, no pass in it; the picture stops on the bar and X5
    def pin(self):
        b, c, d, t0, M = self.b, self.c, self.d('pin'), self.t('pin'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        hit = M['contact.pin']
        hw = w('screens')
        K = [[0, self.C], [round(hw, 4), hit], [round(d, 4), round(hit + 0.003, 4)]]      # slow into the hit, stopped on it (no pass in this shot)
        assert M['feed.release'] > self.f_pin + 0.02, 'pin: a pass would run slow'
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['middle'], 't': 'contact.pin', 'held': 0.6}, 'clip': [round(cc(hit) - 0.02, 3), round(d, 3)], 'in': 0.05, 'out': 0.2},
              self.ring([c['middle']], 'defender', w('middle') - 0.08, d, 0.25, 0.15)]
        self.add('pin', K, T.moves(self.PIN, [], d, push=0.004), 'tacticalV21', 'tactical',
                 '5 screens the middle man: the hit lands on "screens", the picture stops on the bar and on X5 while "the middle defender" is said',
                 [{'ids': [c['screener'], c['middle']], 't0': self.C, 't1': self.f_pin}], floor=fl, calm=[self.calm([c['screener'], c['middle'], c['slipper']], 0.2, d + 0.3, 0.5)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],
                 again='the same play second, closer: now the screen of 5 is the idea; the picture stops ON the hit for the whole phrase, so the cut out of it comes after the contact was seen')

    # ---- 4 the slip, the choice and the basket: one picture
    def slip(self):
        b, c, d, t0, M = self.b, self.c, self.d('slip'), self.t('slip'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        f, D = round(self.f_pin + 0.003, 4), self.D                                # where the pin picture stopped: one forward clock
        go = w('slips') - 0.02                                                      # the bodies run again on "slips"
        slow = self.S.get('decision_speed', 0.26)
        mid = self.S.get('stay_from', 5.3)                                          # X4 turns back to the corner: half speed up to here, then real time
        net = w('give')                                                             # the ball drops through the ring on "give up the layup"
        r1 = go + 0.1                                                               # 0.1 s ramp out of the stop (half speed), then real time through the pass and the catch
        c0 = M['feed.catch'] + 0.06
        x_c = r1 + 0.03 + (c0 - (f + 0.08))
        dec = x_c + 0.13 + (D - (c0 + 0.082)) / slow                                 # after the catch 0.9 x, 0.55 x, then slow into the choice of X4
        x_h = net - 0.3 - (b.make - (mid + 0.26))                                   # from mid: 0.2 s at 0.8 x, then real time: release and make on a straight part of the curve
        resume = x_h - (mid - D) / 0.49
        assert resume > dec + 1.0, (resume, dec)
        K = [[0, f], [round(go, 4), round(f + 0.0015, 4)], [round(r1, 4), round(f + 0.05, 4)], [round(r1 + 0.03, 4), round(f + 0.08, 4)], [round(x_c, 4), round(c0, 4)],
             [round(x_c + 0.03, 4), round(c0 + 0.027, 4)], [round(x_c + 0.13, 4), round(c0 + 0.082, 4)], [round(dec, 4), D], [round(resume, 4), round(D + 0.003, 4)], [round(x_h, 4), mid], [round(x_h + 0.2, 4), round(mid + 0.16, 4)],
             [round(x_h + 0.3, 4), round(mid + 0.26, 4)], [round(x_h + 1.0, 4), round(mid + 0.96, 4)], [round(d, 4), round(mid + 0.96 + (d - x_h - 1.0), 4)]]
        catch = clip_at(K, M['feed.catch'])
        self.slip_K, self.dec_film, self.resume_film = K, t0 + dec, t0 + resume
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['slipper'], 'from': f, 'to': M['feed.catch'], 'color': GOLD, 'k': 0.9}, 'clip': [round(w('Four') + 0.02, 3), round(catch + 0.12, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'room', 'args': {'id': c['slipper'], 'ring': True, 'max': 2.4}, 'clip': [round(dec - 0.02, 3), round(resume + 0.05, 3)], 'in': 0.3, 'out': 0.2, 'beat': 'advantage'},
              self.ring([c['low']], 'helper', w('low') - 0.08, w('has') - 0.12, 0.25, 0.15),
              {'painter': 'bodyRoute', 'args': {'id': c['low'], 'from': D, 'to': round(b.make - 0.1, 3), 'color': ICE, 'k': 0.55, 'tail': 2.5}, 'clip': [round(w('with', a=self.say('Stay')) - 0.02, 3), round(net + 0.1, 3)], 'in': 0.2, 'out': 0.3}]
        self.titles_slip = {'slip': (round(t0 + go - 0.05, 3), round(t0 + catch + 0.72, 3)), 'read': (round(self.say('has') - 0.04, 3), round(self.say('with', a=self.say('Stay')) + 0.02, 3))}
        cam = T.moves(self.KEY, [(round(cc(M['feed.release']) + 0.12, 3), round(dec, 3), self.KEY2)], d, push=0.002)      # the pass is away: the camera leans into the read
        self.add('slip', K, cam, 'tacticalV21', 'tactical',
                 'the key picture: 4 slips (his way drawn), the lead pass at real speed, slow into X4\'s choice, a short stop on it (4\'s free floor, X4), then real time: X4 stays home, lay-up, net',
                 [{'ids': [c['ball'], c['slipper'], c['low'], c['corner']], 't0': f, 't1': M['feed.release'] + 0.1}, {'ids': [c['slipper'], c['low'], c['corner']], 't0': M['feed.release'] + 0.1, 't1': D},
                  {'ids': [c['slipper'], c['low']], 't0': D, 't1': b.make}], floor=fl,
                 calm=[self.calm([c['slipper'], c['low'], c['corner'], c['ball'], c['screener'], c['middle']], 0.2, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],
                 again='the play goes on from the stopped screen (the same frame, held on the hit): the slip, the pass, the choice and the basket')

    # ---- 5 the replay: more from above, same side, follow X4; the other read as ONE short dashed line; the question
    def replay(self):
        b, c, d, t0, M = self.b, self.c, self.d('replay'), self.t('replay'), self.M
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        D = self.D
        dec = w('corner') - 0.04                                                    # stopped on the choice as "corner" is said
        p0 = self.p_replay
        hold = w('open.', 'open.') + 0.06                                           # the other read stays while "corner open" is said
        end = self.p_end
        v1, v2 = self.S.get('replay_speed', 0.44), 0.27                             # a replay runs at half speed or slower (the curve of the renderer is checked)
        a1 = dec - 0.3                                                              # the last 0.3 s into the stop at a quarter speed
        mk = hold + 0.3 + (b.make - (D + 0.003 + 0.3 * v2)) / v1
        K = [[0, p0], [round(a1, 4), round(D - 0.3 * v2, 4)], [round(dec, 4), D], [round(hold, 4), round(D + 0.003, 4)], [round(hold + 0.3, 4), round(D + 0.003 + 0.3 * v2, 4)],
             [round(mk, 4), round(b.make, 4)], [round(d, 4), end]]
        assert abs((K[1][1] - p0) / a1 - v1) < 0.06, f'replay: the run into the stop is {(K[1][1] - p0) / a1:.2f} x'
        self.replay_K = K
        cc = lambda t: clip_at(K, t)
        o4, o2 = np.array(self.pos(c['slipper'], D)), np.array(self.pos(c['corner'], D))
        tip = [round(float(x), 2) for x in o4 + (o2 - o4) * self.S.get('kick_share', 0.86)]     # ONE short dashed line 4 -> 2, it stops before 2's ring
        self.kick_tip = tip
        self.q_time = (round(t0 + hold + 0.1, 3), round(t0 + d - 0.12, 3))
        fl = [self.ring([c['low']], 'helper', 0.12, round(hold + 2.6, 3), 0.25, 0.2),
              self.line(c['slipper'], tip, dec - 0.02, hold - 0.1, WHITE, 0.05, dash=[0.26, 0.2], draw=0.35)]
        r = self.REPLAY
        cam = T.moves(r, [(hold, d, {**r, 'dist': r['dist'] * 0.96, 'yaw': r['yaw'] + self.S.get('replay_drift', 3)})], d, push=0.0)
        self.add('replay', K, cam, 'tacticalV21', 'wide', 'REPLAY, more from above, same side, following X4: slow into his choice, stopped with the other read (4 -> 2 dashed) on "corner open", then slow to the basket under the question',
                 [{'ids': [c['slipper'], c['low'], c['corner']], 't0': p0, 't1': b.make}], floor=fl, look='tactical', allow=['replay', 'line', 'angle', 'flight', 'speed'],
                 again='the replay, marked REPLAY')

    # ---- 6 the loop: time runs back, the camera flies to the first picture of the hook
    def back(self):
        d = self.d('back')
        p1, p0 = self.p_end, self.hook_K[0][1]
        K = [[round(d * u, 4), round(p1 + (p0 - p1) * T.ease(u), 4)] for u in np.linspace(0, 1, 7)]
        r = self.shots[self.at['replay']]['camera'][-1]['rig']
        cam = T.moves(r, [(0.0, d, self.hook_rig)], d, push=0.0)
        self.add('back', K, cam, 'socialV21', 'hero', 'time runs back to the first picture of the hook: the last frame is the first one (loop)', [], judge=False,
                 allow=['flight', 'line', 'angle', 'replay', 'speed', 'contact'], again='the way back to the first picture (loop)')
        self.shots[-1].pop('shotClock', None)

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k}      # never on the right: the brief keeps the right 15 % free
        L = [H(Ti['fake'], *self.fake_title, A(size=70, min=48)),
             H(Ti['slip'], *self.titles_slip['slip'], A(size=84, min=56)),
             H(Ti['read'], *self.titles_slip['read'], A(size=70, min=48)),
             H(Ti['question'], *self.q_time, A(size=96, min=60, min_dur=1.6))]
        L.append({'type': 'replay', 't0': round(t('replay') + 0.08, 3), 't1': round(self.say('corner') - 0.25, 3), 'args': {'label': 'REPLAY', 'speed': False}})     # no live speed figure (it eases into the stop)
        e = S['end']
        L.append({'type': 'mark', 't0': round(self.q_time[0] + 0.25, 3), 't1': round(t('back') - 0.05, 3), 'args': e.get('mark_args', {})})     # over the stands, gone before time runs back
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
        self.hook(), self.setup(), self.pin(), self.slip(), self.replay(), self.back()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def film(self, k, p):
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    def check(self):
        out, b, M, s = [], self.b, self.M, self.say
        if s('This') > 0.12:
            out.append(f'the first word starts at {s("This"):.2f} s (brief: <= 0.12 s)')
        if abs(self.film('setup', M['bounce.start'] + 0.07) - s('dribble')) > 0.15:
            out.append('setup: the dribble is not on "dribble"')
        if abs(self.film('setup', M['back.release']) - s('gives')) > 0.3:
            out.append('setup: the pass back does not leave on "gives it back"')
        if abs(self.film('pin', M['contact.pin']) - s('screens')) > 0.1:
            out.append('pin: the screen does not hit on "screens"')
        if abs(self.film('slip', M['feed.release']) - s('slips')) > 0.25:
            out.append('slip: the lead pass does not leave on "slips"')
        if self.film('slip', b.make) > s('layup,') + 0.05:
            out.append('slip: the lay-up falls after "layup"')
        q0, q1 = self.q_time
        if q1 - q0 < 1.6:
            out.append(f'the question stands {q1 - q0:.2f} s (brief: >= 1.6 s)')
        if q0 < s('open.', 'open.'):
            out.append('the question comes while the voice still speaks')
        tot = self.cut['last'] / FPS
        if not 21.0 - 1e-6 <= tot <= 27.0:
            out.append(f'length {tot:.2f} s (brief 21-27 s)')
        for k in ('hook', 'setup'):                                                   # real time where the brief wants it
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                if abs((y1 - y0) / max(1e-6, x1 - x0) - 1) > 0.02:
                    out.append(f'{k}: not real time ({x0:.2f}-{x1:.2f} s)')
        K = self.shots[self.at['slip']]['time']                                       # the feed and the lay-up at real speed
        for e in (M['feed.release'], M['finish.release']):
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                if y0 <= e <= y1 and y1 - y0 > 0.01 and abs((y1 - y0) / (x1 - x0) - 1) > 0.02:
                    out.append(f'slip: play second {e} runs at {(y1 - y0) / (x1 - x0):.2f} x (passes and shots at real speed)')
        for kk in ('pin', 'slip', 'replay'):
            K = self.shots[self.at[kk]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.25:
                    out.append(f'{kk}: slow motion {v:.2f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.02:
                    out.append(f'{kk}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        last = None
        for k in ('setup', 'pin', 'slip'):                                           # ONE forward clock in the main action
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            last = K[-1][1]
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            n = len(q['text'].split())
            if not 3 <= n <= 6:
                out.append(f"subtitle of {n} words (brief 3-6): {q['text']!r}")
            if max(map(len, q['text'].split('\n'))) > 32:
                out.append(f"subtitle line too long: {q['text']!r}")
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]]} for s in self.shots]

    def facts(self):
        """what may be said as a number: measured on the drawn bodies"""
        b, c, M, D = self.b, self.c, self.M, self.D
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'X4_to_O4_at_catch_m': dist(c['low'], c['slipper'], M['feed.catch']), 'X4_to_O4_at_decision_m': dist(c['low'], c['slipper'], D),
                'X4_to_O2_at_decision_m': dist(c['low'], c['corner'], D), 'X5_to_O5_at_feed_m': dist(c['middle'], c['screener'], M['feed.release']),
                'O4_catch_to_rim_m': round(math.dist(b.at(c['slipper'], M['feed.catch'])[:2], T.HOOP[:2]), 2), 'make_s': round(b.make, 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/kansasslip.json')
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
    print('CUTS', json.dumps(r.cut))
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
