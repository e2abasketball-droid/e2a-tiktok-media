#!/usr/bin/env python3
"""THE KANSAS HIGH-LOW REEL (E2A Zone Busters 02, owner brief 1 Jan 2027 "E2A_ZB_02_Kansas_High-Low"): one possession against a 2-3 zone, one voice take, Graphics Engine V3.

    python3 tools/gev2/pieces/kansas.py tools/gev2/pieces/stories/zb02-kansas.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/kansas.py <story> --anim DIR --check

Play tools/gev2/tactics/scenarios/zb02/gev2-zb02-kansas.json (coverage keys `highpost.eyes` and `keep` of defense.py, opt-in): 1 to 3, the center leaves the high post for the top and gets the
ball, swing 5-2-1 to the right corner (1 cut through to it), 5 flashes back to the right elbow, the middle man steps up as the pass travels, 4 already has his back: one pass over the top, lay-up
before the weak-side help.

SHOTS   hook (0-1.6 s, hero camera, no header: the lob is caught one step from the rim, cut before the finish; no clock, it is the future) - setup (elevated, the ten men; the 2-3 drawn faint,
        gone at the first pass; the center walks away from the rim and gets it at the top) - swing (main camera on the ball side: SWING, the corner, FLASH, the pass to the elbow; the picture
        stops on the decision of the middle man) - seal (closer, same side, still frozen: SEAL and the free floor behind him; then real time: the pass over the top and the lay-up) -
        replay (more from above, same side, it follows the middle man; it stops on the catch at the elbow: one short dashed line = the elbow jumper if he stays low, the question, the logo;
        the last picture is the moment the film opens on: the loop).
TIME    ONE forward play clock through setup, swing and seal (real speed; the only stop is the decision). The clock is anchored on the voice: the swing leaves the hands on "swings", the pass
        over the top on "One pass". Passes and shots always run at real speed.
RULES   gold = the attacker who matters, ice = defence; dashes = passes only, solid = runs; never more than two graphics at once (titles count); titles are `headline` layers placed by
        tools/gev2/pieces/placement.py (never over players, ball, rim or floor graphics); right 15 % of the picture kept free of players (brief).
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
ZONE = ['X1', 'X2', 'X3', 'X4', 'X5']
ORDER = ['hook', 'setup', 'swing', 'seal', 'replay', 'last']
CLOCKED = ('setup', 'swing', 'seal')
WHITE, GOLD, ICE = '#FFFFFF', '#C9A24D', '#8FD3FF'
SAFE = (0.05, 0.15, 0.2, 0.28)              # left, right (brief: right 15 % free), top (titles under the top 12 %), bottom (subtitles over the bottom 20 %)
CAST = {'point': 'O1', 'wing': 'O2', 'left': 'O3', 'post': 'O4', 'center': 'O5', 'middle': 'X5', 'helper': 'X3', 'corner_d': 'X4', 'top_r': 'X2', 'top_l': 'X1'}


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        self.order = [k for k in ORDER if k in self.cut]
        assert self.order == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        # ---- the play clock on the voice
        self.D1 = self.say(S.get('swing_word', 'swings')) - M['swing.release'] + S.get('nudge', 0.0)        # film - play before the stop
        self.f = round(M['elbow.catch'] + S.get('freeze_after_catch', 0.12), 4)                             # the decision of the middle man: he is up, 4 behind him, the ball in 5's hands
        self.F0 = self.f + self.D1                                                                           # film second of the stop
        self.U = self.say(S.get('lob_word', 'One')) - (M['lob.release'] - self.f) + S.get('lob_nudge', 0.0)   # film second the picture runs again: the lob leaves the hands on "One pass"
        assert self.U > self.F0 + 1.0, 'the stop is too short for the words of the read'
        b, c = self.b, self.c
        cam = S['cams']
        a = cam['setup']
        p0 = self.t('setup') - self.D1
        self.SET0 = T.fit(b.crowd(ALL, [p0, M['entry.release']], rim=True), a[0], a[1], a[2], SAFE, rest=0.12)
        self.SET1 = T.fit(b.crowd(ALL, [M['up.release'], M['up.catch'], M['up.catch'] + 0.6], rim=True), a[0], a[1], a[2], SAFE, rest=0.12)
        m = cam['main']
        self.MAIN = T.fit(b.crowd(ALL, [M['swing.release'], M['swing.catch'], M['corner.catch']], rim=True), m[0], m[1], m[2], SAFE, rest=0.1)
        self.FLASH = T.fit(b.crowd([c['point'], c['center'], c['post'], c['middle'], c['corner_d'], c['top_r'], c['helper']], [M['corner.catch'], M['flash.end'], M['elbow.catch']], rim=True),
                           m[0] + 4, m[1], m[2], SAFE, rest=0.12)
        r = cam['read']
        self.READ = T.fit(b.crowd([c['point'], c['center'], c['post'], c['middle'], c['helper'], c['corner_d']], [M['elbow.release'], self.f], rim=True), r[0], r[1], r[2], SAFE, rest=0.14)
        w = cam['seal']
        mk = b.make
        self.SEAL = T.fit(b.crowd([c['center'], c['post'], c['middle'], c['helper']], [self.f, M['lob.release'], M['lob.catch'], M['finish.release'], mk], rim=True,
                                  extra=b.arc(M['lob.release'], M['lob.catch']) + b.arc(M['finish.release'], mk)), w[0], w[1], w[2], SAFE, rest=0.16)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    RAMP = 0.12                                                                  # s: the renderer draws time with a monotone cubic (vfx/time.ts playAt); a key this close to a stop keeps the run before it linear

    def stop_at(self, p0, ts, ps, d):
        """real speed from play p0 (film 0) to play ps at film ts, then the picture stands until d"""
        r = min(self.RAMP, ts / 2)
        return self.seg([[0, p0], [ts - r, ps - r], [ts, ps], [d, ps + 0.003]])

    def go_at(self, p, tg, d):
        """standing on play p until film tg, then real speed until d"""
        r = min(self.RAMP, (d - tg) / 2)
        return self.seg([[0, p], [tg, p + 0.003], [tg + r, p + 0.003 + r], [d, p + 0.003 + (d - tg)]])

    def pas(self, a, b, z0, z1, color=WHITE, **k):
        """a pass on the floor: dashes from the passer to the spot of the catch"""
        return self.line(a, b, z0, z1, color, k.pop('w', 0.05), dash=[0.26, 0.2], draw=k.pop('draw', 0.3))

    # ---- 1 the hook: the lob is caught one step from the rim, cut before the finish; hero camera, no header, no clock
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        h1 = round(M['finish.release'] - self.S.get('hook_cut_before', 0.14), 4)
        K = self.seg([[0, h1 - d], [d, h1]])                                                       # real speed: passes and catches as they are
        self.hook_play = K
        a = self.S['cams']['hook']
        need = [(0, {'ids': [c['center'], c['middle'], c['post']], 'ball': True, 'rim': True, 'safe': (0.06, 0.15, 0.22, 0.27), 'rest': 0.3}),
                (clip_at(K, M['lob.catch']) - 0.25, {'ids': [c['post'], c['middle'], c['helper']], 'ball': True, 'rim': True, 'safe': (0.07, 0.15, 0.22, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.35, calm=0.4)
        fl = [self.ring([c['post']], 'open', clip_at(K, M['lob.catch']) - 0.12, d, 0.2, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the teaser: the center at the elbow lobs over the middle man, 4 catches one step from the rim; cut before the finish (no clock: it is the future)',
                 [{'ids': [c['center'], c['post'], c['middle']], 't0': K[0][1], 't1': h1}], floor=fl, allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 elevated, the ten men: the 2-3 drawn faint until the first pass; the center leaves the high post and gets it at the top
    def setup(self):
        b, c, d, t0, M = self.b, self.c, self.d('setup'), self.t('setup'), self.M
        p0 = t0 - self.D1
        assert p0 >= 0.0, f'setup: the play would start before its first second ({p0:.2f})'
        K = self.seg([[0, p0], [d, p0 + d]])
        self.setup_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        ent = cc(M['entry.release'])
        zone = [self.ring(ZONE, 'defender', 0.0, ent + 0.15, 0.0, 0.35),
                self.line(c['top_l'], c['top_r'], 0.0, ent + 0.15, ICE, 0.03, [], 0.01),
                self.line(c['helper'], c['middle'], 0.0, ent + 0.15, ICE, 0.03, [], 0.01),
                self.line(c['middle'], c['corner_d'], 0.0, ent + 0.15, ICE, 0.03, [], 0.01)]
        for q in zone:
            q['beat'] = 'zone'                                                                      # the shape of the zone is one idea
            q['in'] = 0.0
        fl = zone + [self.pas(c['point'], self.pos(c['left'], M['entry.catch']), ent - 0.05, cc(M['entry.catch']) + 0.3),
                     {'painter': 'route', 'args': {'id': c['center'], 'from': M['out.start'], 'to': M['out.catch'], 'color': GOLD}, 'clip': [round(cc(M['out.start']) - 0.1, 3), round(cc(M['up.catch']) + 0.5, 3)], 'in': 0.25, 'out': 0.3},
                     self.pas(c['left'], self.pos(c['center'], M['up.catch']), cc(M['up.release']) - 0.05, cc(M['up.catch']) + 0.3)]
        cam = T.moves(self.SET0, [(cc(M['entry.catch']), cc(M['up.catch']) + 0.3, self.SET1)], d, push=0.002)
        self.add('setup', K, cam, 'tacticalV21', 'tactical', 'from above, the ten men: the 2-3 drawn faint, gone with the first pass; the center walks away from the rim to the top and gets the ball',
                 [{'ids': ALL, 't0': p0, 't1': K[-1][1]}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the hook: the play from its formation, from above')

    # ---- 3 the main camera on the ball side: swing, corner, flash, the pass to the elbow; the picture stops on the decision of the middle man
    def swing(self):
        b, c, d, t0, M = self.b, self.c, self.d('swing'), self.t('swing'), self.M
        p0 = self.setup_end
        stop = self.F0 - t0
        K = self.stop_at(p0, stop, self.f, d)
        self.swing_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        step0 = M['elbow.release'] - self.S.get('step_seen_before', 0.5)
        fl = [self.pas(c['center'], self.pos(c['wing'], M['swing.catch']), cc(M['swing.release']) - 0.05, cc(M['swing.catch']) + 0.3),
              self.pas(c['wing'], self.pos(c['point'], M['corner.catch']), cc(M['corner.release']) - 0.05, cc(M['corner.catch']) + 0.3),
              {'painter': 'route', 'args': {'id': c['center'], 'from': M['flash.start'], 'to': M['meet.catch'], 'color': GOLD}, 'clip': [round(cc(M['flash.start']) - 0.1, 3), round(cc(M['elbow.release']), 3)], 'in': 0.2, 'out': 0.25},
              self.pas(c['point'], self.pos(c['center'], M['elbow.catch']), cc(M['elbow.release']) - 0.05, stop + 0.2),
              self.ring([c['middle']], 'helper', stop - 0.05, d, 0.25, 0.0),
              {'painter': 'bodyRoute', 'args': {'id': c['middle'], 'from': step0, 'to': self.f, 'color': ICE, 'k': 0.7, 'tail': 3.0}, 'clip': [round(stop + 0.3, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        cam = T.moves(self.MAIN, [(cc(M['corner.release']) - 0.2, cc(M['flash.end']), self.FLASH), (cc(M['elbow.release']) - 0.2, stop + 0.3, self.READ)], d, push=0.002)
        self.add('swing', K, cam, 'tacticalV21', 'tactical',
                 'the ball side: five swings it through two to the corner, one came through to it; five flashes back to the elbow, the pass, the middle man steps up: the picture stops on his decision',
                 [{'ids': ALL, 't0': p0, 't1': M['corner.catch']}, {'ids': [c['point'], c['center'], c['post'], c['middle'], c['helper']], 't0': M['corner.catch'], 't1': self.f}], floor=fl,
                 calm=[self.calm([c['center'], c['post'], c['middle'], c['point']], stop, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the swing from the ball side, same clock')

    # ---- 4 closer, same side, still frozen: the free floor behind the middle man; then real time: the pass over the top, the lay-up
    def seal(self):
        b, c, d, t0, M = self.b, self.c, self.d('seal'), self.t('seal'), self.M
        go = self.U - t0
        p = self.f + 0.003
        K = self.go_at(p, go, d)
        assert K[-1][1] <= b.play['duration'] - 0.02, f'seal: the play ends at {b.play["duration"]} s, the shot needs {K[-1][1]:.2f} s'
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'room', 'args': {'id': c['post'], 'ring': True, 'max': 2.0}, 'clip': [round(self.say('Four') - t0 - 0.1, 3), round(cc(M['lob.release']) + 0.05, 3)], 'in': 0.35, 'out': 0.2, 'beat': 'space'},
              self.pas(c['center'], self.pos(c['post'], M['lob.catch']), cc(M['lob.release']) - 0.05, cc(M['lob.catch']) + 0.25)]
        self.add('seal', K, T.moves(self.SEAL, [], d, push=0.0025), 'tacticalV21', 'tactical',
                 'closer: 4 already has inside position behind the middle man (free floor drawn); the pass over the top and the lay-up before the help, real time',
                 [{'ids': [c['center'], c['post'], c['middle'], c['helper']], 't0': p, 't1': b.make}], floor=fl,
                 calm=[self.calm([c['center'], c['post'], c['middle'], c['helper']], 0.0, go + 0.2, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same play second, closer: now the seal is the idea')

    # ---- 5 the replay, more from above, same side, following the middle man; it stops on the catch at the elbow: the other read and the question
    def replay(self):
        b, c, d, M = self.b, self.c, self.d('replay'), self.M
        r1 = round(M['elbow.catch'] + self.S.get('replay_stop_after_catch', 0.04), 4)
        r0 = round(r1 - self.S.get('replay_len', 2.7), 4)
        run = r1 - r0
        K = self.stop_at(r0, run, r1, d)
        self.replay_run = run
        a = self.S['cams']['replay']
        sf = tuple(self.S.get('replay_safe', (0.07, 0.15, 0.2, 0.27)))                                 # left, right, top, bottom: room for the question (top) and the mark (bottom)
        need = [(0, {'ids': [c['middle'], c['post'], c['center']], 'ball': False, 'rim': True, 'safe': sf, 'rest': self.S.get('replay_rest', 0.4)})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.5, calm=0.5)
        cen = self.pos(c['center'], r1)
        mid = self.pos(c['middle'], r1)
        self.jumper = {'center_to_rim_m': round(math.dist(cen, T.HOOP[:2]), 2), 'middle_to_center_m': round(math.dist(cen, mid), 2), 'drawn_share': self.S.get('jumper_frac', 0.7)}
        # the other read: ONE brief dashed gold arc from the ball in 5's hands towards the ring = the elbow jumper if the middle man stays low (in the air: a line on the floor would hide behind 5 from this camera)
        fl = [self.ring([c['middle']], 'helper', 0.1, run + 0.05, 0.25, 0.2)]
        fx = [{'fx': 'jumperArc', 'args': {'from': c['center'], 'frac': self.S.get('jumper_frac', 0.7), 'peak': self.S.get('jumper_peak', 1.3)}, 'clip': [round(run + 0.1, 3), round(d, 3)], 'in': 0.15, 'out': 0.0}]
        self.add('replay', K, cam, 'tacticalV21', 'aerial', 'the replay from higher, same side, following the middle man: the flash, the pass, he steps up, 4 gets his back; stopped on the catch, one short dashed line = the elbow jumper if he stays low',
                 [{'ids': [c['middle'], c['post'], c['center']], 't0': r0, 't1': r1}], floor=fl, fx=fx, calm=[self.calm([c['middle'], c['post'], c['center']], run, d + 0.3, 0.5)], look='tactical',
                 allow=['line', 'angle', 'replay', 'flight', 'contact', 'speed'], again='the replay, marked REPLAY, then the question')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, at=None, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': at or [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        R = S.get('title_right_px', 918)                                   # brief: the right 15 % stays free (apps' buttons), titles included
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center', 'right'], 'min_dur': 0.6, 'right': R, **k}
        M, c = self.M, self.c
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        sw = film('swing', M['swing.release'])
        L = [H(Ti['swing'], sw - 0.1, film('swing', M['corner.release']) - 0.15, A(size=92, min=60)),
             H(Ti['flash'], film('swing', M['flash.start']) - 0.05 + S.get('flash_delay', 0.0), film('swing', M['elbow.release']) - 0.1, A(size=92, min=60)),   # flash_delay: wait for the corner pass line to fade (title + pass + route = 3 graphics)
             H(Ti['seal'], s('Four') - 0.05, s(S.get('seal_off', 'One')) - 0.35, A(size=92, min=60))]
        rep = self.t('replay')
        L.append({'type': 'replay', 't0': round(rep + 0.08, 3), 't1': round(rep + self.replay_run - 0.05, 3), 'args': {'label': 'REPLAY'}})
        q0 = rep + self.replay_run + S.get('question_delay', 0.25)
        L.append(H(Ti['question'], q0, self.t('last'), {'size': 84, 'min': 56, 'prefer': 'top', 'align': ['center', 'left', 'right'], 'min_dur': 1.6, 'pad': 10, 'right': R}))
        e = S['end']
        L.append({'type': 'mark', 't0': round(q0 + e.get('mark_after_question', 0.35), 3), 't1': round(self.t('last'), 3), 'args': e.get('mark_args', {})})
        cues, a = [], 0.0
        for first, last, text in S['subs']:
            x = s(first, a=a)
            y = s(first, last, a=a)
            cues.append({'t0': round(x - 0.05, 3), 't1': round(y + 0.15, 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(self.t('last'), 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        self.hook(), self.setup(), self.swing(), self.seal(), self.replay()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def film(self, k, p):
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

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
        for k in [*CLOCKED, 'hook', 'replay']:                                       # real speed or a stop, nothing else (brief: passes and shots at real speed)
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.98 or v > 1.02:
                    out.append(f'{k}: time runs at {v:.2f} x ({x0:.2f}-{x1:.2f} s)')
        sync = [('the swing leaves the hands on "swings"', self.film('swing', M['swing.release']), s('swings'), 0.15),
                ('Two catches on "two"', self.film('swing', M['swing.catch']), s('two'), 0.3),
                ('the corner pass on "corner"', self.film('swing', M['corner.release']), s('corner,'), 0.35),
                ('the flash starts on "flashes"', self.film('swing', M['flash.start']), s('flashes'), 0.3),
                ('the pass over the top on "One"', self.film('seal', M['lob.release']), s('One'), 0.12)]
        out += [f'sync: {what} ({a:.2f} vs {w:.2f})' for what, a, w, tol in sync if abs(a - w) > tol]
        if self.film('setup', M['up.catch']) > s('rim.', 'rim.') + 0.1:
            out.append('setup: 5 gets the ball after "away from the rim"')
        if self.film('seal', b.make) > s(['layup', self.t('seal')]) + 0.35:
            out.append('seal: "it\'s a layup" before the ball goes in')
        if clip_at(self.shots[self.at['seal']]['time'], b.make) > self.d('seal') - 0.5:
            out.append('seal: the shot ends before the net has moved')
        stop = self.d('replay') - self.replay_run
        if stop < 1.6 + self.S.get('question_delay', 0.25):
            out.append(f'replay: the question is on the air {stop:.2f} s (brief: at least 1.6 s)')
        if self.hook_play[-1][1] > M['finish.release'] - 0.05:
            out.append('hook: it shows the finish')
        if self.say('Want') > 0.12:
            out.append('hook: the first word starts after 0.12 s')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            for line in q['text'].split('\n'):
                n = len(line.split())
                if not 3 <= n <= 6:
                    out.append(f'subtitle line of {n} words (brief: 3-6): {line!r}')
                if len(line) > 34:
                    out.append(f'subtitle line too long: {line!r}')
            if q['text'].count('\n') > 1:
                out.append(f"subtitle of more than two lines: {q['text']!r}")
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'middle_to_center_at_decision_m': dist(c['middle'], c['center'], self.f),
                'middle_to_post_at_decision_m': dist(c['middle'], c['post'], self.f),
                'post_to_rim_at_decision_m': round(math.dist(b.at(c['post'], self.f)[:2], T.HOOP[:2]), 2),
                'middle_to_rim_at_decision_m': round(math.dist(b.at(c['middle'], self.f)[:2], T.HOOP[:2]), 2),
                'helper_to_post_at_lob_catch_m': dist(c['helper'], c['post'], M['lob.catch']),
                'helper_to_post_at_finish_m': dist(c['helper'], c['post'], M['finish.release']),
                'center_catch_to_rim_m': round(math.dist(b.at(c['center'], M['elbow.catch'])[:2], T.HOOP[:2]), 2),
                'stop_s': round(self.U - self.F0, 2), 'film_minus_play_s': round(self.D1, 3),
                'if_middle_stays_low_center_open_by_m': min((dist(x, c['center'], M['elbow.catch']), x) for x in ('X1', 'X2', 'X3', 'X4')),
                'jumper_line': getattr(self, 'jumper', None)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/kansas.json')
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
