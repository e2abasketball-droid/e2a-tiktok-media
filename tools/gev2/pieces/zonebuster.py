#!/usr/bin/env python3
"""THE ZONE BUSTER REEL: one play that beats a zone, told on ONE decision frame (format made for "E2A_ZB_04_Michigan_State_Special", owner brief 1 Jan 2027,
prompt tactical-studio/E2A_ZONE_BUSTERS/prompts/E2A_ZB_04_Michigan_State_Special.txt). One play (tools/gev2/tactics/scenarios/zb04/gev2-zb04.json), one voice take,
Graphics Engine V3, 1080x1920, 21-27 s. The cast and every moment come from the story and the play marks, so another zone play can reuse it.

    python3 tools/gev2/pieces/zonebuster.py tools/gev2/pieces/stories/zb04-msu-special.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--plays DIR]
    python3 tools/gev2/pieces/zonebuster.py <story> --anim DIR --check

SHOTS   hook     (0-1.6 s) from the decision frame F on: the cutter runs alone behind the zone to the short corner; cut at the catch, before the shot (no title card)
        main     the play from its first second under one elevated camera, real time: formation with a faint 2-3 overlay that fades at the first pass, the dive, the shift,
                 the reversal; every verb on its action (the entry pass is placed on the voice, the rest follows at real speed); ends on F
        decide   frozen on F (the image pause on the last defender's decision): the screen, then the free floor; slow to the feed, then real speed: catch, shot, basket
        replay   from above on the same side: the decisive seconds again at real speed, REPLAY, the last defender followed; frozen on F with the alternative read:
                 ONE short dashed line passer -> screener. The possession ends once (no second basket)
        question frozen on F, the camera glides back to the first picture of the hook: the question on screen, not spoken; the loop closes on the hook
ONE PLAY CLOCK in main + decide (the arena shot clock shows only there). F is the same play second in main/decide, replay, question and the first frame of the hook.
RULES   gold = attack, ice = defence; solid arrow = cut, dashed line = pass, bar = screen; graphics lie on the court and go when their action ends; two graphics at most
        at a time; the three titles are `headline` layers placed by tools/gev2/pieces/placement.py, one at a time, never over players, ball, rim or floor graphics.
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
from gev2.pieces.tactical21 import clip_at, clock, follow, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
LOGO_ASPECT = 873 / 759                 # width / height of the 2026 logo (template/src/brand.ts)
ORDER = ['hook', 'main', 'decide', 'replay', 'question', 'last']
CLOCKED = ('main', 'decide')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.05, 0.15, 0.2, 0.3)          # left, right (the apps' buttons: 15 % kept free), top (titles), bottom (subtitles): where the players who matter may not stand
CAST = {'point': 'O1', 'wing': 'O2', 'passer': 'O3', 'cutter': 'O4', 'screener': 'O5',
        'top_l': 'X1', 'top_r': 'X2', 'last': 'X3', 'chaser': 'X4', 'middle': 'X5'}


def bisect(f, lo, hi, n=50):
    """x in [lo, hi] with f(x) = 0 for a rising f"""
    for _ in range(n):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return (lo + hi) / 2


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = c = {**CAST, **S.get('cast', {})}
        self.cut = S['cut']
        self.order = [k for k in ORDER if k in self.cut]
        assert self.order == ORDER, f'the table `cut` needs these shots in this order: {ORDER}'
        self.M = M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        b = self.b
        # the clock of the main shot: the entry pass leaves the hands at `entry_film`; real speed from there both ways; the shot ends on the decision frame F
        self.p0 = round(M['entry.release'] - (S['entry_film'] - self.t('main')), 4)
        self.F = round(self.p0 + self.d('main'), 4)
        want = M['swing.catch'] + S.get('decide_after_catch', 0.02)
        assert abs(self.F - want) < 0.04, f'the cut of `decide` puts F at {self.F:.3f}, the story wants {want:.3f}: move cut.decide'
        assert self.p0 >= 0.0, 'main: the entry pass is too early for this cut'
        self.spot = [float(x) for x in S['spot']]                      # where the cutter catches: the free floor
        a = S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [self.p0, 1.9, 3.0, 3.9, 4.8, 5.8, 6.8], rim=True), a[0], a[1], a[2], SAFE, rest=0.15)
        left = [c['point'], c['passer'], c['cutter'], c['screener'], c['top_l'], c['last'], c['chaser'], c['middle']]
        a = S['cams']['left']
        self.LEFT = T.fit(b.crowd(left, [M['back.catch'], M['swing.release'], self.F], rim=True), a[0], a[1], a[2], SAFE, rest=0.15)
        # the image pause: who decides and who is free on the decision frame F (the chaser trailing on the far side included), the free floor and the rim
        a = S['cams']['decide']
        dec = [c['passer'], c['cutter'], c['screener'], c['last'], c['middle'], c['chaser']]
        self.DECIDE = T.fit(b.crowd(dec, [self.F], rim=True, extra=[[*self.spot, 0.0]]), a[0], a[1], a[2], SAFE, rest=0.15)
        # the finish (first sheet, 1 Jan: one camera for F and the shot kept the whole group in the left 40 % of the picture at the catch): the same angle and lens,
        # nearer, for the feed, the catch, the shot and the basket; the camera comes in during the slow motion and stands still before the catch
        a = S['cams'].get('finish', S['cams']['decide'])
        fin = [c['passer'], c['cutter'], c['screener'], c['last'], c['middle'], c['chaser'], c['top_l']]
        self.FINISH = T.fit(b.crowd(fin, [M['feed.release'], M['feed.catch'], M['shot.release'], b.make], rim=True,
                                    extra=[[*self.spot, 0.0]] + b.arc(M['shot.release'], b.make)), a[0], a[1], a[2], SAFE, rest=0.15)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def film(self, k, p):
        """film second at which shot k shows play second p"""
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    def route(self, who, a, z, p0, p1, color=GOLD, full=False, beat=None, i=0.25, o=0.25):
        x = {'painter': 'route', 'args': {'id': who, 'from': round(p0, 4), 'to': round(p1, 4), 'color': color, 'full': full}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}
        if beat:
            x['beat'] = beat
        return x

    def beat(self, x, name):
        x['beat'] = name
        return x

    # ---- 1 the hook: from the decision frame on, the cutter alone to the short corner; cut at the catch, before the shot
    def hook(self):
        b, c, d, M, F = self.b, self.c, self.d('hook'), self.M, self.F
        K = self.seg([[0, F], [d, F + d]])
        assert F + d < M['shot.release'] - 0.1 and M['feed.catch'] < F + d - 0.05, 'hook: it must end after the catch and before the shot'
        h = self.S['cams']['hook']
        run = [c['cutter'], c['last'], c['screener'], c['middle']]
        fr = clip_at(K, M['feed.release'])
        need = [(0, {'ids': run, 'ball': False, 'rim': True, 'safe': (0.07, 0.16, 0.22, 0.31), 'rest': 0.3}),
                (fr + 0.2, {'ids': run, 'ball': True, 'rim': True, 'safe': (0.07, 0.16, 0.22, 0.31), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, h['yaw'][0]), (d, h['yaw'][1])], [(0, h['pitch'][0]), (d, h['pitch'][1])], [(0, h['fov'])], look=0.45, calm=0.45)
        self.hook_pose = cam[0]['rig']
        fl = [self.ring([c['cutter']], 'open', 0.1, d, 0.25, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'from the decision frame on: Four runs alone behind the zone to the short corner; cut at the catch, before the shot',
                 [{'ids': [c['cutter']], 't0': F, 't1': F + d}], floor=fl, allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the play from its first second, one elevated camera, real time; ends on F
    def main(self):
        b, c, d, t0, M, F, p0 = self.b, self.c, self.d('main'), self.t('main'), self.M, self.F, self.p0
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        K = self.seg([[0, p0], [d, F]])
        cc = lambda p: clip_at(K, p)
        zone = [[c['top_l'], c['top_r']], [c['last'], c['middle'], c['chaser']]]
        e = cc(M['entry.release'])
        fl = [self.beat({'painter': 'zoneShape', 'args': {'rows': zone, 'a': 0.9, 'w': 0.07}, 'clip': [0.2, round(e + 0.05, 3)], 'in': 0.5, 'out': 0.3}, 'zone'),
              self.beat(self.ring([c['last'], c['middle'], c['chaser']], 'defender', w('bottom') - 0.1, e + 0.05, 0.3, 0.3), 'zone'),
              self.route(c['cutter'], e, cc(M['dive.end']) + 0.2, M['dive.start'], M['dive.end'], GOLD, beat='dive'),
              self.beat(self.ring([c['chaser'], c['middle']], 'defender', w('takes') + 0.15, cc(M['back.release']) - 0.05, 0.25, 0.25), 'shift'),
              self.beat(self.line(c['wing'], c['point'], cc(M['back.release']) - 0.05, cc(M['back.catch']) + 0.3), 'reverse'),
              self.beat(self.line(c['point'], c['passer'], cc(M['swing.release']) - 0.05, d), 'reverse')]
        move = [(cc(M['back.release']), d, self.LEFT)]
        self.add('main', K, T.moves(self.MAIN, move, d, push=0.002), 'tacticalV21', 'tactical',
                 'the 2-3 from the first second: the point guard probes, four flashes, entry to the right wing with the dive, the bottom of the zone shifts right, the ball comes back and goes to the left wing; the baseline cut starts on the return pass',
                 [{'ids': ALL, 't0': p0, 't1': M['back.release']}, {'ids': [c['point'], c['passer'], c['cutter'], c['screener'], c['last'], c['middle'], c['chaser']], 't0': M['back.release'], 't1': F}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the hook (a look at the future): the play from its first second, under the elevated camera')

    # ---- 3 frozen on F: the screen on the last defender, the free floor; slow to the feed, then real speed: catch, shot, basket
    def decide(self):
        b, c, d, t0, M, F, S = self.b, self.c, self.d('decide'), self.t('decide'), self.M, self.F, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        slow, fr, fc, mk = S.get('slow', 0.45), M['feed.release'], M['feed.catch'], b.make
        end = b.play['duration'] - 0.02
        catch_at = w('catches') + S.get('catch_lead', 0.0)          # the ball reaches his hands on "catches"

        def keys(hold, v_end):
            return clock(F, [('hold', hold), ('run', fr, slow), ('run', mk + 0.3, 1.0), ('run', end, v_end)])

        hold = bisect(lambda h: clip_at(keys(h, 0.7), fc) - catch_at, 0.2, 4.0)
        v_end = bisect(lambda v: -(keys(hold, v)[-1][0] - d), 0.2, 1.0)          # the last piece fills the shot: slower after the basket, the voice ends on it
        K = self.seg(keys(hold, v_end))
        K[-1][0] = round(d, 4)
        self.freeze = (round(t0, 3), round(t0 + hold, 3))
        cc = lambda p: clip_at(K, p)
        a, z = cc(fr), cc(fc)
        fl = [self.beat({'painter': 'screen', 'args': {'id': c['screener'], 'on': c['last']}, 'clip': [round(w('screens') - 0.05, 3), round(a - 0.05, 3)], 'in': 0.15, 'out': 0.2}, 'screen'),
              self.beat(self.ring([c['last']], 'defender', w('last') - 0.05, a - 0.05, 0.25, 0.2), 'screen'),
              self.route(c['cutter'], w('on', a=self.say('defender')) - 0.05, z + 0.1, F, fc, GOLD, full=True, beat='room', i=0.35, o=0.2),
              self.beat({'painter': 'room', 'args': {'at': self.spot, 'max': 2.2}, 'clip': [round(w('on', a=self.say('defender')), 3), round(z + 0.1, 3)], 'in': 0.35, 'out': 0.2}, 'room'),
              self.line(c['passer'], c['cutter'], a - 0.05, z + 0.15),
              self.ring([c['cutter']], 'open', z + 0.02, cc(M['shot.release']) + 0.1, 0.15, 0.2)]
        first = self._pose(self.shots[self.at['main']]['camera'][-1]['rig'])           # no cut: the picture stops where the main camera stands, then the camera comes nearer
        cam = T.moves(first, [(0.1, min(1.6, hold), self.DECIDE), (hold + 0.05, z - 0.15, self.FINISH)], d, push=0.0015)
        spot = [c['passer'], c['cutter'], c['screener'], c['last'], c['middle'], c['chaser']]
        self.add('decide', K, cam, 'tacticalV21', 'tactical',
                 'the image pause on the decision of the last defender: five screens him, the floor behind the middle man is free; then slow to the feed and real speed for the catch, the shot and the basket',
                 [{'ids': spot, 't0': F, 't1': fc}, {'ids': [c['cutter'], c['chaser'], c['last']], 't0': fc, 't1': mk}],
                 floor=fl, calm=[self.calm(spot, 0.15, hold + 0.4, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the hook showed the cutter running to the corner from this frame: now the reason, then the basket')

    def _pose(self, rig):
        return {'type': 'orbit', 'target': list(rig['target']), 'dist': rig['dist'], 'pitch': rig['pitch'], 'yaw': rig['yaw'], 'fov': rig['fov']}

    # ---- 4 from above, same side: the decisive seconds again, real speed; frozen on F with ONE dashed line passer -> screener
    def replay(self):
        b, c, d, t0, M, F, S = self.b, self.c, self.d('replay'), self.t('replay'), self.M, self.F, self.S
        rf = S['replay_from']
        K = self.seg(RD.exact(rf, [('run', F, 1.0), ('hold', None)], d))
        cc = lambda p: clip_at(K, p)
        stop = cc(F)
        # from above, steady: first the return pass to the point guard and the cutter leaving (the pass comes into the picture from the right), then with the swing the camera
        # comes in on the left side, where the last defender decides, and stands still on the decision frame (first sheet, 1 Jan: one wide camera made the players small)
        a = S['cams']['over']
        back = [c['point'], c['cutter'], c['chaser'], c['middle'], c['last'], c['screener']]
        side = [c['passer'], c['screener'], c['last'], c['cutter'], c['middle']]
        R1 = T.fit(b.crowd(back, [rf, M['back.catch'], M['swing.release']], rim=True), a[0], a[1], a[2], SAFE, rest=0.2)
        R2 = T.fit(b.crowd(side, [F], rim=True, ball=True), a[0], a[1], a[2], SAFE, rest=0.2)
        cam = T.moves(R1, [(cc(M['back.catch']) + 0.15, min(d - 0.3, stop + 0.35), R2)], d, push=0.0)       # in before the passer catches the swing
        fl = [self.beat(self.ring([c['last']], 'defender', 0.1, d, 0.25, 0.0), 'follow'),
              self.beat(self.ring([c['cutter']], 'attacker', cc(M['back.catch']) - 0.12, cc(M['back.catch']) + 0.85, 0.15, 0.25), 'follow'),
              self.beat(self.other_read(stop + 0.05, d), 'follow')]
        self.add('replay', K, cam, 'tacticalV21', 'aerial',
                 'replay from above on the same side: four leaves as the ball comes back to the point guard, five screens the last defender; frozen on the decision frame, the other read: if the last defender goes round the screen on the outside, the pass goes to five',
                 [{'ids': back, 't0': rf, 't1': M['swing.release']}, {'ids': side, 't0': F, 't1': F}],
                 floor=fl, calm=[self.calm([c['passer'], c['cutter'], c['screener'], c['last'], c['middle']], stop, d + 0.3, 0.5)], look='tactical',
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the replay, marked REPLAY: the decisive seconds from above, ending on the decision frame')

    def other_read(self, z0, z1):
        """the other read on the decision frame: ONE short dashed line from the passer to the screener. The last defender still stands in that lane on F (first sheet, 1 Jan: the
        straight line ran under his feet and half of it was hidden), and when he goes round the screen on the outside the screener seals inside: the line ends beside the screener on
        the side of the rim and bows just enough to pass the last defender's feet (pass painter, opt-in `bend`)"""
        b, c, F = self.b, self.c, self.F
        P, Q, X = (np.array(b.at(c[k], F)[:2], float) for k in ('passer', 'screener', 'last'))
        u = np.array(T.HOOP[:2]) - Q
        end = Q + u / np.linalg.norm(u) * self.S.get('seal', 1.0)

        def clear(bend):
            m = (P + end) / 2 + np.array([-(end[1] - P[1]), end[0] - P[0]]) * bend
            pts = [(1 - t) ** 2 * P + 2 * t * (1 - t) * m + t * t * end for t in np.linspace(0, 1, 41)]
            return min(float(np.linalg.norm(x - X)) for x in pts)

        ks = [k / 100 for j in range(0, 29, 2) for k in sorted({j, -j})]
        ok = [k for k in ks if clear(k) >= 0.62]
        bend = min(ok, key=abs) if ok else max(ks, key=clear)
        self.alt = {'end': [round(float(x), 3) for x in end], 'bend': bend, 'clear_m': round(clear(bend), 2)}
        x = self.line(c['passer'], self.alt['end'], z0, z1, WHITE, 0.045, dash=[0.22, 0.18], draw=0.3)
        if bend:
            x['args']['bend'] = bend
        return x

    # ---- 5 the question: frozen on F, the camera goes back to the first picture of the hook
    def question(self):
        d, F = self.d('question'), self.F
        K = self.seg([[0, F], [d, F + 0.002]])
        first = self._pose(self.shots[self.at['replay']]['camera'][-1]['rig'])
        cam = T.moves(first, [(0.0, d, self._pose(self.hook_pose))], d, push=0.0)
        cam[-1]['rig'] = dict(self.hook_pose)                       # the last picture IS the first picture of the hook: the loop has no seam
        c = self.c
        self.add('question', K, cam, 'socialV21', 'hero', 'the decision frame again while the camera goes back to the first picture of the hook: would you feed Four or Five? (on screen, not spoken)',
                 [{'ids': [c['passer'], c['cutter'], c['screener']], 't0': F, 't1': F}], look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the decision frame of the question, the loop back to the hook')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, 'pad': 14, **k}
        L = [H(Ti['dive'], s('dives') - 0.05, s('takes') + 0.1, A(size=104, min=70)),
             H(Ti['reverse'], s('reverse') - 0.05, t('decide') - 0.03, A(size=104, min=70)),
             H(Ti['corner'], s('short') - 0.1, t('replay') - 0.25, A(size=96, min=64)),
             H(Ti['question'], t('question') + 0.05, t('last'), A(size=92, min=60, min_dur=1.6))]
        # speed: False = the label never reads "x0.0" on the decision frame the replay ends on (opt-in of the REPLAY layer)
        L.append({'type': 'replay', 't0': round(t('replay') + 0.05, 3), 't1': round(t('question') - 0.05, 3), 'args': {'label': 'REPLAY', 'speed': False}})
        ma = S['end'].get('mark_args', {})
        m0, m1 = t('question') + 0.1, min(t('last'), self.mark_clear(ma.get('y', 0.8), ma.get('w', 0.2)) - 0.1)
        self.mark = (round(m0, 3), round(m1, 3))
        if m1 - m0 >= 1.0:
            L.append({'type': 'mark', 't0': round(m0, 3), 't1': round(m1, 3), 'args': ma})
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

    def mark_clear(self, y, w):
        """film second up to which the small E2A mark of the question (the logo, centred, its middle at y, its width w of the picture) covers nobody and not the rim: the camera
        glides back to the first picture of the hook, where players stand low in the picture (first sheet, 1 Jan: the mark sat on the paint next to a defender)"""
        q, F = self.shots[self.at['question']], self.F
        hw, hh = w / 2 + 0.02, w * (9 / 16) / LOGO_ASPECT / 2 + 0.015           # shares of the picture, with a margin
        box = (0.5 - hw, y - hh, 0.5 + hw, y + hh)
        P = [self.b.body(i, F) for i in ALL] + [T.RIM]
        for k in q['camera']:
            for pts in P:
                x0, y0, x1, y1 = T.bounds(k['rig'], pts)
                if x0 < box[2] and x1 > box[0] and y0 < box[3] and y1 > box[1]:
                    return self.t('question') + k['at']
        return self.t('question') + q['duration']

    def edit(self):
        self.hook(), self.main(), self.decide(), self.replay(), self.question()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, M, S = [], self.b, self.M, self.S
        film = self.film
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if self.shots[self.at['hook']]['time'][0][1] != self.F or self.shots[self.at['question']]['time'][0][1] != self.F:
            out.append('the hook and the question do not stand on the decision frame')
        if self.shots[self.at['question']]['camera'][-1]['rig'] != self.hook_pose:
            out.append('question: the last picture is not the first picture of the hook (the loop has a seam)')
        checks = [('the entry pass', film('main', M['entry.release']), S['entry_film'], 0.05),
                  ('the dive ("dives")', film('main', M['dive.start']), self.say('dives'), 0.3),
                  ('the return pass ("Now")', film('main', M['back.release']), self.say('Now'), 0.2),
                  ('the cut on the return ("reverse")', film('main', M['back.catch']), self.say('reverse'), 0.25),
                  ('the screen is set ("Five")', film('main', M['pin.set']), self.say('Five'), 0.3),
                  ('the catch ("catches")', film('decide', M['feed.catch']), self.say('catches'), 0.08)]
        for what, got, want, tol in checks:
            if abs(got - want) > tol:
                out.append(f'{what} at {got:.2f} s, the voice at {want:.2f} s')
        if film('decide', b.make) > self.say('knocks') + 0.05:
            out.append('decide: "knocks it down" before the ball goes in')
        if film('decide', b.make) > self.t('replay') - 0.5:
            out.append('decide: the basket too close to the cut')
        if self.t('replay') < self.say('down.', 'down.'):
            out.append('replay: the cut comes before the voice ends')
        fz = self.freeze[1] - self.freeze[0]
        if not 1.0 <= fz <= 2.3:
            out.append(f'decide: the image pause lasts {fz:.2f} s (brief: brief)')
        for k in self.order[:-1]:
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.25:
                    out.append(f'{k}: slow motion {v:.2f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.1:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        K = self.shots[self.at['decide']]['time']
        for p0, p1 in ((M['feed.release'], M['feed.catch']), (M['shot.release'], b.make)):     # real pass and shot speed
            a, z = clip_at(K, p0), clip_at(K, p1)
            if abs((z - a) - (p1 - p0)) > 0.06:
                out.append(f'decide: {p0:.2f}-{p1:.2f} is not at real speed ({(p1 - p0) / max(1e-6, z - a):.2f} x)')
        rk = self.shots[self.at['replay']]['time']
        if clip_at(rk, self.F) - clip_at(rk, S['replay_from']) < 1.9:
            out.append('replay: fewer than 2 s of the decisive play')
        ly = self.layers()
        q = next(x for x in ly if x['type'] == 'headline' and x['args']['lines'] == S['titles']['question'])
        if self.mark[1] - self.mark[0] < 1.0:
            out.append(f'question: the E2A mark would cover a player after {self.mark[1] - self.mark[0]:.2f} s (no mark): lower it or make it smaller')
        if q['t1'] - q['t0'] < 1.6:
            out.append('question: on screen for less than 1.6 s')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for x in self.cues:
            lines = x['text'].split('\n')
            if len(lines) > 2 or max(map(len, lines)) > 32:
                out.append(f"subtitle too long: {x['text']!r}")
            if any(not 3 <= len(li.split()) <= 6 for li in lines):
                out.append(f"subtitle line outside 3-6 words: {x['text']!r}")
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        n = self.cut['last'] / FPS
        if not 21.0 <= n <= 27.0:
            out.append(f'the reel lasts {n:.2f} s (brief: 21-27 s)')
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        near = lambda i, t: min(((round(math.dist(b.at(x, t)[:2], b.at(i, t)[:2]), 2), x) for x in ALL if x[0] == 'X'))
        return {'F': self.F, 'freeze_s': round(self.freeze[1] - self.freeze[0], 2),
                'nearest_defender_at_catch': near(c['cutter'], M['feed.catch']),
                'nearest_defender_at_release': near(c['cutter'], M['shot.release']),
                'last_defender_to_cutter_at_catch_m': dist(c['last'], c['cutter'], M['feed.catch']),
                'chaser_to_cutter_at_release_m': dist(c['chaser'], c['cutter'], M['shot.release']),
                'cutter_to_spot_at_catch_m': round(math.dist(b.at(c['cutter'], M['feed.catch'])[:2], self.spot), 2),
                'catch_to_rim_m': round(math.dist(b.at(c['cutter'], M['feed.catch'])[:2], T.HOOP[:2]), 2),
                'screener_to_passer_at_F_m': dist(c['screener'], c['passer'], self.F), 'other_read_line': self.alt}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zonebuster.json')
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
