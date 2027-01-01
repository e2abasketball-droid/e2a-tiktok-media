#!/usr/bin/env python3
"""THE KANSAS ZONE LOB REEL (E2A Zone Busters 01, owner brief 1 Jan 2027): a set that dunks on a 2-3 zone. One play (tools/gev2/tactics/scenarios/zb01/gev2-zb01.json:
1 dribbles right, 2 drops to the corner and pulls the low man out, skip to 3, 4 flashes to the left elbow and draws the middle, 5 pins the low man's recovery, 2 cuts
baseline behind the zone, lob, two-hand dunk), one Nathaniel take, Graphics Engine V3. Composition id E2A-ZB-01-Kansas-Zone-Lob.

    python3 tools/gev2/pieces/zonelob.py tools/gev2/pieces/stories/zb01-kansas-zone-lob.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/zonelob.py <story> --anim DIR --check

SHOTS   hook (cinematic, the future: 2 in the air as the lob arrives, then rising to the rim; cut before the ball goes in; no title) -
        main (elevated, ten men: faint 2-3 shell until the first pass, the corner pass and the skip at real speed, the skip leaves the hands on "skips": SKIP IT) -
        middle (closer, the same seconds again: 4 flashes to the left elbow and the middle defender follows him up) -
        pin ("Now watch Five": the same seconds from the right block, 5 stops the low man's recovery on "screen": PIN THE LOW MAN) -
        lob (2 cuts behind the zone; ONE brief pause at X5's decision with the open floor lit; the lob leaves on "puts" while 2 accelerates; catch, two-hand dunk on "down";
        real speed from the release: LOB) - replay (from higher, same side: follow X5; a pause on the decision frame with ONE short dashed line to 4 free at the elbow; the question
        "Who should have stopped the lob?" on screen, not voiced; the replay ends on the play second where the hook begins, so the reel loops).
RULES   why the same seconds are seen three times: the voice names three things that happen at once (the skip, 4's flash, 5's pin); every verb lands on its action,
        so the middle and the pin shots look again at the seconds the main shot ran through, each from its own camera on its own pair. The play clock never jumps
        inside a shot; after the pin it only goes forward to the dunk. Passes and the finish at real speed. Gold = attack, ice = defence; dashed = pass,
        continuous = cut, bar = screen; never more than two graphics at once; every graphic stands on the drawn bodies and goes when its action is over.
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
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'main', 'middle', 'pin', 'lob', 'replay', 'last']
WHITE, GOLD = '#FFFFFF', '#C9A24D'
GUARD = 0.12                              # s of real speed kept on each side of a pass: the renderer's time curve is a monotone cubic, a key between two speeds blends them
SAFE = (0.05, 0.15, 0.2, 0.3)             # left, right, top, bottom of the picture kept free: titles above, subtitles below, the right 15 % for the app buttons (brief)
CAST = {'ball': 'O1', 'cutter': 'O2', 'lobber': 'O3', 'flash': 'O4', 'screener': 'O5', 'top_l': 'X1', 'top_r': 'X2', 'low_l': 'X3', 'low_r': 'X4', 'middle': 'X5'}
ROWS = [['X1', 'X2'], ['X3', 'X5', 'X4']]     # the 2 and the 3 of the zone, left to right as the offence sees them


def made(b):
    """second at which the DRAWN ball goes down through the ring. Branch looks from 0.15 s after the release on, which is after the ball is through on a dunk
    (the release is at the ring): here the search starts at the release"""
    P = np.asarray(b.anim.ball.pos)
    f0, f1 = b.frame(b.shot['t0'] - 0.05), b.frame(b.shot['t1'] + 0.6)
    down = [i for i in range(f0 + 1, f1) if P[i - 1][2] >= 3.05 > P[i][2] and math.dist(P[i][:2], T.HOOP[:2]) < 0.3]
    if not down:
        return b.make
    i = down[0]
    u = (P[i - 1][2] - 3.05) / max(1e-9, P[i - 1][2] - P[i][2])
    return round((i - 1 + u) / b.anim.fps, 4)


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
        self.freezes = []                    # (film s, film s, play s) of every pause, for the check
        self.b.make = made(self.b)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        s.pop('shotClock', None)             # the same seconds are seen more than once: a clock would run back
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def cam(self, key, ids, times, safe=SAFE, rest=0.2, ball=False, extra=(), rim=True):
        a = self.S['cams'][key]
        return T.fit(self.b.crowd(ids, times, rim=rim, ball=ball, extra=extra), a[0], a[1], a[2], safe, rest=rest)

    # ---- 1 the hook: the future. 2 is in the air as the lob arrives, lands, rises to the rim; the picture cuts before the ball goes in
    def hook(self):
        b, c, d, M, S = self.b, self.c, self.d('hook'), self.M, self.S
        h0, h1 = S['hook_play']
        assert h1 < b.make - 0.05, 'hook: the ball would go in before the cut (the outcome is for later)'
        K = self.seg([[0, h0], [d, h1]])
        self.hook_from = h0
        a = S['cams']['hook']
        cut = c['cutter']
        need = [(0, {'ids': [cut], 'ball': True, 'rim': True, 'safe': (0.08, 0.15, 0.24, 0.3), 'rest': 0.3}),
                (d, {'ids': [cut], 'ball': True, 'rim': True, 'extra': b.arc(M['finish.takeoff'], h1, 5), 'safe': (0.08, 0.15, 0.24, 0.3), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.35, calm=0.45)
        self.add('hook', K, cam, 'socialV21', 'hero', 'the teaser: 2 in the air as the lob arrives, then rising to the rim with the ball; cut before it goes in (no title: the voice opens)',
                 [{'ids': [cut], 't0': h0, 't1': h1}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 ten men from above: the zone is drawn faintly until the first pass; corner pass and skip at real speed, the skip on "skips"
    def main(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('main'), self.t('main'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        r0, c0, s0, s1 = M['corner.release'], M['corner.catch'], M['skip.release'], M['skip.catch']
        wc = w('Two') + S.get('corner_lead', -0.1)                    # the corner pass leaves as the voice starts "Two pulls..."
        ws = w('skips')
        g = GUARD
        K = self.seg([[0, S.get('main_from', 0.0)], [wc - g, r0 - g], [wc, r0], [wc + c0 - r0, c0], [wc + c0 - r0 + g, c0 + g],
                      [ws - g, s0 - g], [ws, s0], [ws + s1 - s0, s1], [ws + s1 - s0 + g, s1 + g], [d, s1 + g + (d - ws - (s1 - s0) - g) * S.get('main_tail', 0.8)]])
        self.main_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        FORM = self.cam('main', ALL, [K[0][1], 0.6, 1.2, r0])
        WIDE = self.cam('main2', ALL, [r0, c0, s0, s1 - 0.3, s1])
        cam = T.moves(FORM, [(cc(r0) - 0.9, cc(c0) + 0.6, WIDE)], d, push=0.003)
        fl = [{'painter': 'zoneShell', 'args': {'rows': ROWS, 'a': 0.75, 'fill': 0.1}, 'clip': [0.12, round(cc(r0) + 0.05, 3)], 'in': 0.35, 'out': 0.35},
              self.line(c['ball'], c['cutter'], cc(r0) - 0.05, cc(c0) + 0.3, WHITE, 0.045),
              self.ring([c['low_r']], 'helper', cc(c0) - 0.1, ws - 0.1, 0.25, 0.25),
              {**self.line(c['cutter'], c['lobber'], ws - 0.05, ws + s1 - s0 + 0.3, WHITE, 0.045), 'beat': 'skip'}]
        # role 'wide' = the engine's halfCourt shot (ten players, both corners): with basket up and the formation ~12 m across, a portrait picture cannot make them tactical size
        self.add('main', K, cam, 'tacticalV21', 'wide',
                 'ten men from above, basket up: the 2-3 drawn faintly until the first pass; 2 in the corner pulls the low man out; the skip across on "skips"',
                 [{'ids': ALL, 't0': K[0][1], 't1': r0}, {'ids': [c['ball'], c['cutter'], c['low_r']], 't0': r0, 't1': s0}, {'ids': [c['cutter'], c['lobber'], c['top_l'], c['low_l']], 't0': s0, 't1': s1}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the play from its first second, after the teaser')

    # ---- 3 the same seconds again, closer: 4 flashes to the left elbow, the middle of the zone follows him up
    def middle(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('middle'), self.t('middle'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        m0, v = S['middle_from'], S.get('middle_speed', 0.78)
        K = self.seg([[0, m0], [d, m0 + d * v]])
        cc = lambda t: clip_at(K, t)
        pair = [c['flash'], c['middle']]
        cam = T.moves(self.cam('middle', pair, [m0, m0 + 0.5, M['flash.end'], K[-1][1]], rest=0.3), [], d, push=0.004)
        fl = [{'painter': 'route', 'args': {'id': c['flash'], 'from': M['flash.start'], 'to': M['flash.end'], 'color': GOLD}, 'clip': [0.05, round(d, 3)], 'in': 0.25, 'out': 0.2},
              self.ring([c['middle']], 'helper', w('draws') - 0.15, d, 0.25, 0.2)]
        self.add('middle', K, cam, 'tacticalV21', 'tactical', 'closer, the same seconds again: 4 flashes to the left elbow and the middle defender follows him up, away from the rim',
                 [{'ids': [c['flash'], c['middle']], 't0': m0, 't1': K[-1][1]}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='"Four draws the middle up": the seconds of the skip again, now on 4 and the middle defender')

    # ---- 4 "Now watch Five": the same seconds from the right block; the low man comes back from the corner and runs into 5 on "screen"
    def pin(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('pin'), self.t('pin'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        hit = M['contact.pin']
        p0 = S['pin_from']
        p1 = S.get('pin_to', 4.7)
        K = self.seg([[0, p0], [d, p1]])
        assert abs(clip_at(K, hit) - w('screen')) < 0.2, f'pin: the low man hits the screen at {clip_at(K, hit) + t0:.2f}, "screen" at {w("screen") + t0:.2f}'
        self.pin_end = p1
        cc = lambda t: clip_at(K, t)
        two = [c['screener'], c['low_r']]
        corner = [list(q) for q in b.body(c['cutter'], p0)]                  # 2 in the corner at the first picture: where the low man comes back from
        paint = [list(q) for q in S.get('pin_paint', [])]                      # a strip of the lane instead of the rim: closer on the pin, the paint still says where he wants to go
        cam = T.moves(self.cam('pin', two, [p0, hit, p1], rest=0.35, extra=corner + paint, rim=S.get('pin_rim', False)), [], d, push=0.004)
        fl = [{'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['low_r'], 't': hit, 'held': 0.8}, 'clip': [round(cc(hit) - 0.05, 3), round(d, 3)], 'in': 0.05, 'out': 0.2, 'beat': 'pin'}]
        self.add('pin', K, cam, 'tacticalV21', 'tactical', '"Now watch Five": the low man comes back from the corner and runs into 5, who stops his recovery (bar on the floor on "screen")',
                 [{'ids': [c['screener'], c['low_r']], 't0': p0, 't1': p1}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed', 'contact'],   # the middle shot leaves on the contact on purpose: this shot shows it whole
                 again='"Now watch Five": the same seconds again, on 5 and the low man')

    # ---- 5 the lob: 2 cuts behind the zone; ONE pause on X5's decision (open floor lit); the lob on "puts" while 2 accelerates; catch and dunk at real speed on "down"
    def lob(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('lob'), self.t('lob'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        p0 = self.pin_end
        F = S['decision']                                               # play second of the pause: the middle is going up to 4, 2 has started behind the zone
        v = S.get('lob_speed', 0.35)
        rel, cat = M['lob.release'], M['lob.catch']
        f0 = (F - p0) / v                                              # film second (in the shot) where the picture stops
        wp = w('puts')
        pre, ramp = S.get('pre_release', 0.1), S.get('ramp', 0.5)      # real speed from `pre` s before the release; `ramp` = mean speed out of the pause
        f1 = wp - pre - (rel - pre - F) / ramp
        end = rel + d - wp
        assert end <= b.play['duration'] - 0.02, f'lob: the shot runs {end - b.play["duration"]:.2f} s past the end of the play'
        # keys on the real-speed line at the release, the catch and the ball through the ring: the renderer's monotone cubic keeps exactly 1.0 x between them
        K = self.seg([[0, p0], [f0, F], [f1, F + 0.0005], [wp - pre, rel - pre], [wp, rel], [wp + cat - rel, cat], [wp + b.make - rel, b.make], [d, end]])
        self.freezes.append((t0 + f0, t0 + f1, F))
        cc = lambda t: clip_at(K, t)
        spot = self.pos(c['cutter'], cat)
        wide = [c['cutter'], c['lobber'], c['flash'], c['middle'], c['screener'], c['low_r']]
        need = [(0, {'ids': wide, 'rim': True, 'safe': SAFE, 'rest': 0.25}),
                (f1, {'ids': wide, 'rim': True, 'safe': SAFE, 'rest': 0.25}),
                (wp + 0.45, {'ids': [c['cutter'], c['low_r'], c['screener']], 'rim': True, 'ball': True, 'extra': b.arc(rel + 0.3, cat), 'safe': SAFE, 'rest': 0.3}),
                (cc(b.make), {'ids': [c['cutter'], c['low_r'], c['screener'], c['middle'], c['top_r']], 'rim': True, 'ball': True, 'safe': SAFE, 'rest': 0.3})]
        a = S['cams']['lob']
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (wp, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.3, calm=0.5)
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': M['cut.start'], 'to': cat, 'color': GOLD, 'k': 0.9}, 'clip': [round(w('cuts') - 0.15, 3), round(f0 + 0.05, 3)], 'in': 0.3, 'out': 0.2},
              self.ring([c['middle']], 'helper', f0 - 0.05, wp + 0.1, 0.2, 0.25),
              {'painter': 'room', 'args': {'at': spot, 'max': S.get('room_max', 2.2)}, 'clip': [round(f0 + 0.05, 3), round(wp + 0.1, 3)], 'in': 0.3, 'out': 0.25},
              {**self.line(c['lobber'], c['cutter'], wp - 0.05, cc(cat) + 0.3, WHITE, 0.05), 'beat': 'lob'}]
        self.add('lob', K, cam, 'tacticalV21', 'tactical',
                 '2 cuts behind the zone; the picture stops once on the middle defender\'s decision with the open floor lit; the lob leaves on "puts" while 2 still accelerates; catch, two-hand dunk',
                 [{'ids': [c['cutter'], c['lobber'], c['middle']], 't0': p0, 't1': rel}, {'ids': [c['cutter']], 't0': rel, 't1': b.make}], floor=fl, look='tactical',
                 calm=[self.calm([c['cutter'], c['lobber'], c['middle'], c['flash']], f0 - 0.1, wp + 0.2, 0.55)], allow=['line', 'angle', 'flight', 'replay', 'contact', 'speed'],
                 again='from the pin on, forward only: the cut, the decision, the lob and the dunk')

    # ---- 6 the replay, from higher on the same side: follow X5; pause on the decision frame, one dashed line to 4; the question; ends where the hook begins
    def replay(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('replay'), self.t('replay'), self.M, self.S
        r = S['replay']
        F, rel, end = r.get('decision', S['decision']), M['lob.release'], self.hook_from
        a0 = r['from']
        v = r.get('speed', 0.5)
        k0 = (F - a0) / v
        k1 = k0 + r.get('pause', 1.2)
        k2 = k1 + (rel - F) / r.get('ramp', 0.5)
        e = 0.2                                                          # the last 0.2 s before the stop ease in at half the stretch speed
        K = self.seg([[0, a0], [k0 - e, F - e * v * 0.5], [k0, F], [k1, F + 0.0005], [k2, rel], [d, end]])
        self.freezes.append((t0 + k0, t0 + k1, F))
        self.q_from = t0 + k1 - 0.05                                   # the question comes as the decision frame lets go (the dashed line is gone)
        cc = lambda t: clip_at(K, t)
        six = [c['cutter'], c['lobber'], c['flash'], c['middle'], c['screener'], c['low_r']]
        cam = T.moves(self.cam('replay', six, [a0, F, rel, end], rest=0.25), [], d, push=0.002)
        fl = [self.ring([c['middle']], 'helper', 0.1, k2 + 0.3, 0.25, 0.25),
              self.line(c['lobber'], c['flash'], k0 + 0.05, k1, WHITE, 0.05)]
        self.add('replay', K, cam, 'tacticalV21', 'aerial', 'the replay from higher, same side: follow X5; the decision frame holds with one dashed line to 4 free at the elbow; the lob again; the question stays on',
                 [{'ids': six, 't0': a0, 't1': end}], floor=fl, look='tactical', allow=['replay', 'line', 'angle', 'flight', 'speed', 'contact'],   # the replay starts on the screen contact on purpose (labelled REPLAY)
                 again='the replay, marked REPLAY: the read')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, plate=False, beat=None: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), **({'beat': beat} if beat else {}),
                                                              'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k}      # never right-aligned: the right 15 % stays free
        L = [H(Ti['skip'], s('skips') - 0.05, t('middle') - 0.05, A(size=92, min=60), beat='skip'),
             H(Ti['pin'], s('five', a=t('pin')) - 0.1, t('lob') - 0.05, A(size=80, min=52), beat='pin'),
             H(Ti['lob'], s('puts') - 0.08, s('down') + 0.55, A(size=110, min=70), beat='lob'),
             H(Ti['question'], self.q_from, t('last'), A(size=74, min=50, min_dur=1.6, fallback={'lines': Ti.get('question_short', Ti['question']), 'size': 64, 'min': 46}))]
        L.append({'type': 'replay', 't0': round(t('replay') + 0.05, 3), 't1': round(t('replay') + S['replay'].get('label', 1.0), 3), 'args': {'label': 'REPLAY', 'speed': False}})   # no speed figure: the replay eases into a stop (it read x0.36)
        e = S['end']
        L.append({'type': 'mark', 't0': round(t('replay') + e.get('mark_after', 1.1), 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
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
        self.hook(), self.main(), self.middle(), self.pin(), self.lob(), self.replay()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def film(self, k, p):
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    def check(self):
        out, b, M, S = [], self.b, self.M, self.S
        s = self.say
        two2 = s('Two', a=12.0)
        sync = [('main', M['skip.release'], s('skips'), 0.12, 'the skip does not leave the hands on "skips"'),
                ('pin', M['contact.pin'], s('screen'), 0.2, 'the low man does not hit the screen on "screen"'),
                ('lob', M['cut.start'], s('cuts', a=two2), 0.25, '2 does not start his cut on "cuts"'),
                ('lob', M['lob.release'], s('puts'), 0.1, 'the lob does not leave on "puts"'),
                ('lob', b.make, s('down'), 0.25, 'the ball does not go in on "down"')]
        for k, p, word, tol, msg in sync:
            if abs(self.film(k, p) - word) > tol:
                out.append(f'{k}: {msg} ({self.film(k, p):.2f} s vs {word:.2f} s)')
        if self.film('main', M['corner.release']) > s('pulls') + 0.1:
            out.append('main: the corner pass leaves after "pulls"')
        if self.words[0]['start'] > 0.12:
            out.append(f'the first word starts at {self.words[0]["start"]:.2f} s (brief: within 0.12 s)')
        if self.shots[self.at['hook']]['time'][-1][1] >= b.make - 0.05:
            out.append('hook: the ball goes in before the cut')
        if abs(self.shots[self.at['replay']]['time'][-1][1] - self.hook_from) > 0.02:
            out.append('replay: does not end where the hook begins (no loop)')
        for k, a0, a1 in (('main', M['corner.release'], M['corner.catch']), ('main', M['skip.release'], M['skip.catch']), ('lob', M['lob.release'], M['lob.catch']), ('lob', M['lob.catch'], b.make)):
            v = (a1 - a0) / max(1e-6, self.film(k, a1) - self.film(k, a0))
            if abs(v - 1) > 0.03:
                out.append(f'{k}: the ball moves at {v:.2f} x real speed between {a0:.2f} and {a1:.2f}')
        for sh in self.shots:
            k, K = sh['cam']['beat'], sh['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.22 and k != 'hook':
                    out.append(f'{k}: slow motion {v:.2f} x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.1:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
                if y1 < y0 - 1e-6:
                    out.append(f'{k}: play time runs backwards inside the shot')
            if max(y for _, y in K) > b.play['duration'] + 1e-6:
                out.append(f'{k}: play time beyond the end of the play')
        main_pause = [f for f in self.freezes if f[0] < self.t('replay')]
        if len(main_pause) != 1 or not 0.3 <= main_pause[0][1] - main_pause[0][0] <= 0.9:
            out.append(f'one brief pause on the decision in the main action, got {[(round(a, 2), round(z, 2)) for a, z, _ in main_pause]}')
        q = self.t('last') - self.q_from
        if q < 1.6:
            out.append(f'the question is on screen {q:.2f} s (brief: at least 1.6 s)')
        if any(c['t1'] > self.q_from + 0.05 for c in self.cues):
            out.append('the voice is still speaking when the question comes (it must stay unvoiced)')
        total = self.t('last')
        if not 21.0 <= total <= 27.0:
            out.append(f'length {total:.2f} s outside 21-27 s')
        for p, q2 in zip(self.cues, self.cues[1:]):
            if q2['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q2['t0']:.1f} s")
        for c in self.cues:
            lines = c['text'].split('\n')
            if len(lines) > 2 or any(not 3 <= len(x.split()) <= 6 for x in lines if len(lines) > 1) or max(map(len, lines)) > 32:
                out.append(f"subtitle outside 2 lines of 3-6 words / 32 characters: {c['text']!r}")
        return out

    def facts(self):
        """what may be said or written as a number: measured on the play"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        rel, cat = M['lob.release'], M['lob.catch']
        sp = lambda i, t: round(math.dist(b.at(i, t + 0.15)[:2], b.at(i, t - 0.15)[:2]) / 0.3, 2)
        return {'middle_to_4_at_lob_release_m': dist(c['middle'], c['flash'], rel),
                'middle_to_rim_at_lob_release_m': round(math.dist(b.at(c['middle'], rel)[:2], T.HOOP[:2]), 2),
                'low_man_to_cutter_at_catch_m': dist(c['low_r'], c['cutter'], cat),
                'nearest_defender_to_cutter_at_catch_m': round(min(math.dist(b.at(x, cat)[:2], b.at(c['cutter'], cat)[:2]) for x in ALL if x[0] == 'X'), 2),
                'cutter_speed_at_lob_release_mps': sp(c['cutter'], rel),
                'cutter_speed_before_release_mps': sp(c['cutter'], rel - 0.2), 'cutter_speed_after_release_mps': sp(c['cutter'], rel + 0.2),
                'nearest_defender_to_4_at_decision_m': round(min(math.dist(b.at(x, self.S['decision'])[:2], b.at(c['flash'], self.S['decision'])[:2]) for x in ALL if x[0] == 'X'), 2)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]]} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zonelob.json')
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
