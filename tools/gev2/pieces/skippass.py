#!/usr/bin/env python3
"""E2A ZONE BUSTERS 16 · SKIP PASS VS 1-3-1 (owner brief 1 Jan 2027, E2A_Zone_Busters prompt 16). One play (tools/gev2/tactics/scenarios/zb16/gev2-zb16-skip.json),
one Nathaniel take, Graphics Engine V3, composition E2A-ZB-16-Skip-Pass.

    python3 tools/gev2/pieces/skippass.py tools/gev2/pieces/stories/zb16-skip-pass.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

SHOTS  hook   0-1.6 s, floor camera on the axis (basket up): the skip is already high in the air over the dropped help, One catches and shoots; cut with the ball in the air, before the result, no header.
       read   from 1.6 s to the catch, ONE elevated camera on the same axis: the formation under a faint 1-3-1 outline that goes out on the first pass; both passes at real speed;
              Four's cut on "cuts"; the far-wing defender on his way on "drops" (HELP DROPS); the picture stops on his way to the rim with One's free floor lit while "Three spots it
              before the trap closes" is said; it runs again and the ball leaves as his foot lands on the paint, just before "Skip" (SKIP NOW); the flight at real speed.
       finish floor camera, real speed: the catch, the three, the net on "side." (OPEN THREE).
       replay from above, same side, REPLAY: X2 followed to the paint; the picture stops as his foot lands: ONE short dashed line to Four (the pass if he stays up), the elevated route
              to One, the question (not spoken) for more than 1.6 s; the ball leaves and the film loops into the hook, which opens with the ball in the air.
RULES  gold = the attacker who matters, ice = defence, white = a pass that is only an option; whole line = a cut, dashes = a pass; never more than two graphics at once; titles are
       `headline` layers placed by tools/gev2/pieces/placement.py (never over players, ball, rim or floor graphics); the app's right 15 % stays free (edit key `ui`).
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
ORDER = ['hook', 'read', 'finish', 'replay', 'last']
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
SAFE = (0.04, 0.15, 0.215, 0.30)         # left, right, top, bottom of the picture kept free: titles above, subtitles + the app below, the app's buttons on the right (brief 12 / 20 / 15 %)
CAST = {'shooter': 'O1', 'wing': 'O2', 'passer': 'O3', 'cutter': 'O4', 'post': 'O5', 'top': 'X1', 'help': 'X2', 'wing_d': 'X3', 'runner': 'X4', 'middle': 'X5'}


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
        self.safe = tuple(S.get('safe', SAFE))
        b, M = self.b, self.M
        a = S['cams']['main']
        self.MAIN = T.fit(b.crowd(ALL, [0.0, 0.6, 1.2, 1.8, 2.4, 3.0, M['skip.release'], M['skip.catch']], rim=True), a[0], a[1], a[2], self.safe, rest=a[3] if len(a) > 3 else 0.12)

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k in ('hook', 'replay'):                                            # one forward shot clock (read + finish): the flash-forward and the replay have none
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    # ---- 1 the hook: the skip over the help, in the air from the first frame; the catch; cut as One rises (before the result)
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        p0 = self.S.get('hook_from', 3.55)
        K = self.seg([[0, p0], [d, p0 + d]])                                   # real time
        a = self.S['cams']['hook']
        sf = tuple(a.get('safe', (0.08, 0.16, 0.26, 0.32)))
        need = [(t, {'ids': [c[q] for q in who], 'ball': True, 'rim': a.get('rim', False), 'safe': sf, 'rest': a.get('rest', 0.35)})
                for t, who in a.get('need', [[0, ['help', 'middle']], [0.5, ['help', 'shooter']], [0.85, ['shooter', 'top']]])]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=a.get('look', 0.35), calm=a.get('calm', 0.35))
        cc = lambda t: clip_at(K, t)
        trail = [{'fx': 'trail', 'args': {'seconds': 0.26, 'width': 0.1, 'gain': a.get('trail', 0.45)}, 'clip': [0.0, round(cc(M['skip.catch']) + 0.1, 3)], 'in': 0.0, 'out': 0.1}]   # the ball's light while it flies
        self.add('hook', K, cam, 'socialV21', 'hero', 'the skip is already high in the air over the dropped help; One catches and shoots; cut with the ball in the air, before the result (no header)',
                 [{'ids': [c['help']], 't0': p0, 't1': M['skip.catch'] - 0.3}, {'ids': [c['shooter']], 't0': M['skip.catch'] - 0.3, 't1': K[-1][1]}], fx=trail,
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 THE READ, one elevated camera from the formation to the catch
    def read(self):
        b, c, d, t0, M, S = self.b, self.c, self.d('read'), self.t('read'), self.M, self.S
        w = lambda s, *q, **k: self.say(s, *q, **k) - t0
        first = S.get('first_pass', 0.8)                                       # the formation stands (slowly) under its outline until the first pass
        cut = w('cuts')                                                        # Four leaves on "cuts"
        drop = w('drops')                                                      # the far-wing defender is on his way on "drops"
        f0 = w('rim.', 'rim.')                                                 # the picture stops when "rim." ends ...
        rel = self.say('Skip') - S.get('skip_lead', 0.15) - t0                 # ... and the ball leaves just before "Skip"
        f1 = rel - S.get('resume', 0.25)
        F, Dp = S['freeze'], S['drop_at']
        p12, p23 = M['p12.catch'] - M['p12.release'], M['p23.catch'] - M['p23.release']
        s_ = S.get('pass_soft', 0.0)                                           # the renderer's time curve is a monotone cubic: between a slow and a real-speed key it
        g_ = S.get('cut_after_catch', 0.2)                                     # overshoots (a pass ran 0.44 -> 1.2 -> 0.76 x). s_ s of real speed on both sides of a pass
        k_ = S.get('skip_soft', 0.0)                                           # keep the ramp in the passer's hands; k_ = real speed already k_ s before the skip leaves
        pre = lambda x, y: [[x - s_, y - s_]] if s_ else []
        K = self.seg([[0, 0.0], *pre(first, M['p12.release']), [first, M['p12.release']], [first + p12, M['p12.catch']],                      # passes at real speed
                      *([[first + p12 + s_, M['p12.catch'] + s_]] if s_ else []),
                      *pre(cut - g_ - p23, M['p23.release']), [cut - g_ - p23, M['p23.release']], [cut - g_, M['p23.catch']], [cut, M['cut4.start']],
                      [drop, Dp], [f0, F], [f1, F + 0.0005], *([[rel - k_, M['skip.release'] - k_]] if k_ else []), [rel, M['skip.release']], [d, M['skip.release'] + d - rel]])
        self.read_K, self.rel, self.f0, self.f1 = K, rel, f0, f1
        cc = lambda t: clip_at(K, t)
        # the faint 1-3-1: the cross of the five defenders (point - middle - baseline, wing - middle - wing), out on the first pass
        zq = S.get('zone_line', {'color': 'rgba(143,211,255,0.6)', 'width': 0.035})
        z1 = round(first + zq.get('off', 0.45), 3)                             # the outline fades out as the first pass leaves (story zone_line.off, s after it)
        zone = [{'painter': 'pass', 'args': {'a': x, 'b': y, 'color': zq['color'], 'width': zq['width'], 'dash': [], 'arrow': False, 'draw': 0.3}, 'clip': [0.0, z1], 'in': 0.15, 'out': zq.get('fade', 0.45), 'beat': 'zone'}
                for x, y in ((c['top'], c['middle']), (c['middle'], c['runner']), (c['help'], c['middle']), (c['middle'], c['wing_d']))]
        spot = lambda i, t: self.pos(c[i], t)                                  # a pass line is drawn from where the ball left to where it was caught (it does not follow the passer afterwards)
        passes = [self.line(spot('shooter', M['p12.release']), spot('wing', M['p12.catch']), cc(M['p12.release']) - 0.05, cc(M['p12.catch']) + 0.3, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3),
                  self.line(spot('wing', M['p23.release']), spot('passer', M['p23.catch']), cc(M['p23.release']) - 0.05, cc(M['p23.catch']) + 0.05, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3)]
        p23_end = passes[1]['clip'][1]                                         # the cut's line comes when this pass line has gone (two graphics at most)
        far = {**self.ring([c['help']], 'helper', max(w('Watch') - 0.1, z1), w('that') + 0.1, 0.3, 0.2), 'beat': 'help'}   # "Watch the far wing": the helper's ring (the faint defender ring was lost at phone size), once the outline has gone (two graphics at most); the same idea as his drop
        four = {'painter': 'route', 'args': {'id': c['cutter'], 'from': M['cut4.start'], 'to': M['cut4.end'], 'color': GOLD, 'full': True}, 'clip': [round(max(w('As') + 0.05, p23_end), 3), round(w('that') - 0.1, 3)],
                'in': 0.35, 'out': 0.25, 'beat': 'cut'}                                                          # a cut = one whole line
        help_ = {'painter': 'helpCommit', 'args': {'d': c['help'], 'man': c['shooter'], 't0': Dp - 0.05, 't1': S.get('drop_to', 3.9), 'ball': c['passer']},
                 'clip': [round(w('that') - 0.05, 3), round(f1 - 0.1, 3)], 'in': 0.3, 'out': 0.2, 'beat': 'help'}   # his way (whole behind, hollow ahead), the room he leaves to One
        room = {'painter': 'room', 'args': {'id': c['shooter'], 'max': S.get('room_max', 1.8)}, 'clip': [round(f0 + 0.05, 3), round(f1 - 0.3, 3)], 'in': 0.4, 'out': 0.2, 'beat': 'space'}
        arc = S.get('skip_arc', {})
        skip = {'fx': 'passArc', 'args': {'from': c['passer'], 'to': c['shooter'], 'taken': True, **({'peak': arc['peak']} if 'peak' in arc else {})},
                'clip': [round(rel - 0.15, 3), round(d, 3)], 'in': 0.1, 'out': 0.1, 'beat': 'skip'}
        self.add('read', K, T.moves(self.MAIN, [], d, push=S.get('push', 0.003)), 'tacticalV21', 'tactical',
                 'ten men, basket up: the 1-3-1 outlined, the two passes at real speed, the cut behind the zone, the far-wing defender drops to the rim; the picture stops on his way with One alone; the skip',
                 [{'ids': ALL, 't0': 0.0, 't1': M['p23.catch']}, {'ids': [c['passer'], c['cutter'], c['help'], c['shooter'], c['runner'], c['wing_d']], 't0': M['p23.catch'], 't1': K[-1][1]}],
                 floor=zone + passes + [far, four, help_, room], fx=[skip],
                 calm=[self.calm([c['passer'], c['cutter'], c['help'], c['shooter'], c['runner'], c['wing_d']], cut - 0.3, rel + 0.3, S.get('calm_k', 0.6))],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='straight after the hook: the same play from its first picture, from above')

    # ---- 3 the finish at real speed from the floor: catch, three, net on "side."
    def finish(self):
        b, c, d, M = self.b, self.c, self.d('finish'), self.M
        p0 = round(self.read_K[-1][1], 4)
        K = self.seg([[0, p0], [d, min(p0 + d, b.play['duration'] - 0.05)]])
        a = self.S['cams']['finish']
        sf = tuple(a.get('safe', (0.06, 0.16, 0.23, 0.31)))
        cc = lambda t: clip_at(K, t)
        need = [(0, {'ids': [c['shooter'], c['top']], 'ball': True, 'rim': True, 'safe': sf, 'rest': 0.3}),
                (cc(M['three.release']), {'ids': [c['shooter'], c['top']], 'rim': True, 'extra': b.arc(M['three.release'], b.make), 'safe': sf, 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=a.get('look', 0.5), calm=a.get('calm', 0.45))
        self.add('finish', K, cam, 'socialV21', 'hero', 'One catches on the other side, the point recovers too late, the three goes in (real speed)',
                 [{'ids': [c['shooter']], 't0': p0, 't1': b.make}], allow=['flight', 'line', 'angle', 'replay', 'contact', 'speed'],
                 again='the catch of the skip, closer: the finish')

    # ---- 4 the replay from above, same side: X2 followed; the picture stops as his foot lands on the paint; the short pass to Four (if he stays up), the route over the help, the question
    def replay(self):
        b, c, d, M, S = self.b, self.c, self.d('replay'), self.M, self.S
        R = S['replay']
        p0, F = R['from'], R['freeze']
        run = R['run']                                                          # film s of the replay where the picture stops
        go = d - R.get('tail', 0.45)                                            # it runs again: the ball leaves (the loop cuts into the hook, where it is in the air)
        K = self.seg([[0, p0], [run, F], [go, F + 0.0005], [d, F + (d - go) * R.get('tail_speed', 0.35)]])
        self.rep_K, self.rep_run, self.rep_go = K, run, go
        a = S['cams']['replay']
        ids = [c['passer'], c['cutter'], c['help'], c['shooter'], c['runner'], c['wing_d'], c['top']]
        cam = T.moves(T.fit(b.crowd(ids, [p0, (p0 + F) / 2, F], rim=True), a[0], a[1], a[2], self.safe, rest=a[3] if len(a) > 3 else 0.15), [], d, push=a[4] if len(a) > 4 else 0.002)
        alt0 = run + R.get('alt_after', 0.12)
        alt1 = alt0 + R.get('alt', 1.0)
        fl = [{**self.ring([c['help']], 'helper', 0.15, alt1, 0.3, 0.25), 'beat': 'help'},                   # X2 followed (ring + his way = one idea) until the skip and the question take over
              {'painter': 'bodyRoute', 'args': {'id': c['help'], 'from': R.get('route_from', 2.8), 'to': F, 'color': ICE, 'k': 0.8}, 'clip': [0.3, round(alt0 - 0.05, 3)], 'in': 0.3, 'out': 0.25, 'beat': 'help'},
              {'painter': 'pass', 'args': {'a': c['passer'], 'b': c['cutter'], 'color': WHITE, 'width': 0.05, 'dash': [0.26, 0.2], 'draw': 0.3}, 'clip': [round(alt0, 3), round(alt1, 3)], 'in': 0.1, 'out': 0.25, 'beat': 'alt'}]
        arc = S.get('skip_arc', {})
        fx = [{'fx': 'passArc', 'args': {'from': c['passer'], 'to': c['shooter'], 'taken': True, **({'peak': arc['peak']} if 'peak' in arc else {})}, 'clip': [round(alt1 - 0.1, 3), round(d, 3)],
               'in': 0.1, 'out': 0.0, 'beat': 'skip'}]
        self.alt = (alt0, alt1)
        self.add('replay', K, cam, 'tacticalV21', 'aerial', 'REPLAY from above, same side: follow X2 to the paint; as his foot lands the ball leaves; the short pass to Four is the one he would leave open by staying up',
                 [{'ids': ids, 't0': p0, 't1': K[-1][1]}], floor=fl, fx=fx, calm=[self.calm([c['passer'], c['cutter'], c['help'], c['shooter']], 0.0, d + 0.3, 0.55)],
                 look='tactical', judge=False, allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the decision again from above, marked REPLAY')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center', 'right'], 'min_dur': 0.8, **k}
        r0 = t('read')
        L = [H(Ti['drops'], s('drops') - 0.05, r0 + self.f0, A(size=84, min=56)),
             H(Ti['skip'], r0 + self.rel - 0.1, t('finish') - 0.05, A(size=84, min=56)),
             H(Ti['three'], t('finish') + 0.15, S.get('three_off', s('side.', 'side.') - 0.2), A(size=84, min=56))]
        rp = t('replay')
        L.append({'type': 'replay', 't0': round(rp + 0.1, 3), 't1': round(rp + S['replay'].get('tag', 1.5), 3), 'args': {'label': 'REPLAY'}})
        q0 = rp + self.alt[1] + S['replay'].get('question_after', 0.25)
        L.append(H(Ti['question'], q0, t('last'), A(size=80, min=54, min_dur=1.6, prefer=S['replay'].get('question_at', 'top'))))
        e = S['end']
        if e.get('mark') is not None:
            L.append({'type': 'mark', 't0': round(e['mark'], 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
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
        self.hook(), self.read(), self.finish(), self.replay()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        e = {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}
        if self.S.get('comp'):
            e['comp'] = self.S['comp']                                          # the export renders this composition ID (entry.tsx)
        if self.S.get('ui'):
            e['ui'] = self.S['ui']                                              # placement.py keeps the app's right share free
        return e

    def check(self):
        out, b, M, S = [], self.b, self.M, self.S
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        if self.words[0]['start'] > 0.12:
            out.append(f"hook: the first word starts at {self.words[0]['start']:.2f} s (brief: before 0.12 s)")
        if abs(self.d('hook') - 1.6) > 0.05:
            out.append(f"hook: {self.d('hook'):.2f} s long (brief: 0-1.6 s)")
        if self.shots[self.at['hook']]['time'][-1][1] >= b.make - 0.3:
            out.append('hook: the ball goes in before the cut (the brief cuts before the result)')
        if abs(film('read', M['cut4.start']) - self.say('cuts')) > 0.15:
            out.append('read: Four does not leave on "cuts"')
        if abs(film('read', S['drop_at']) - self.say('drops')) > 0.15:
            out.append('read: the far-wing defender is not on his way on "drops"')
        if not (0 < self.say('Skip') - film('read', M['skip.release']) < 0.3):
            out.append('read: the skip does not leave just before "Skip"')
        if film('finish', b.make) > self.say('side.', 'side.') + 0.05:
            out.append('finish: "other side." ends before the ball goes in')
        if clip_at(self.shots[self.at['finish']]['time'], b.make) > self.d('finish') - 0.35:
            out.append('finish: the shot ends before the net has moved')
        for k in ('read', 'finish', 'replay'):                                 # passes and shots at real speed; slow motion never under 0.25 x; never faster than real
            K = self.shots[self.at[k]]['time']
            for j, ((x0, y0), (x1, y1)) in enumerate(zip(K, K[1:])):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                after_freeze = j > 0 and (K[j][1] - K[j - 1][1]) / max(1e-6, K[j][0] - K[j - 1][0]) < 0.01
                if 0.01 < v < 0.25 and not after_freeze:                        # the ramp out of a freeze is not slow motion (the curve eases it)
                    out.append(f'{k}: slow motion {v:.2f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.02:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
                for a0, a1, name in ((M['p12.release'], M['p12.catch'], 'first pass'), (M['p23.release'], M['p23.catch'], 'corner pass'), (M['skip.release'], M['skip.catch'], 'skip'),
                                     (M['three.release'], b.make, 'shot')):
                    if k != 'replay' and min(y1, a1) - max(y0, a0) > 0.02 and abs(v - 1) > 0.02:
                        out.append(f'{k}: the {name} runs at {v:.2f} x (brief: passes and shots at real speed)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            for line in q['text'].split('\n'):
                n = len(line.split())
                if len(line) > 28:
                    out.append(f'subtitle line over 28 characters (it would reach the app\'s right 15 %): {line!r}')
                if not 3 <= n <= 6:
                    out.append(f'subtitle line of {n} words (brief: 3-6): {line!r}')
            if q['text'].count('\n') > 1:
                out.append(f"subtitle of more than 2 lines: {q['text']!r}")
        for k in ('read', 'finish'):                                           # the curve the renderer draws (tactical21.play_at), not only its keys: every pass and the shot at 1.00 x
            K = self.shots[self.at[k]]['time']
            for a0, a1, name in ((M['p12.release'], M['p12.catch'], 'first pass'), (M['p23.release'], M['p23.catch'], 'corner pass'), (M['skip.release'], M['skip.catch'], 'skip'),
                                 (M['three.release'], b.make, 'shot')):
                c0, c1 = clip_at(K, a0), clip_at(K, a1)
                if c1 - c0 < 0.05 or c0 >= K[-1][0] - 1e-3:
                    continue
                n = max(2, int((c1 - c0) * FPS))
                v = [(play_at(K, c0 + (i + 1) * (c1 - c0) / n) - play_at(K, c0 + i * (c1 - c0) / n)) / ((c1 - c0) / n) for i in range(n)]
                if min(v) < 0.97 or max(v) > 1.03:
                    out.append(f'{k}: the {name} is drawn at {min(v):.2f}-{max(v):.2f} x (the renderer\'s curve; brief: real speed)')
        total = self.cut['last'] / FPS
        if not 21.0 <= total <= 27.0:
            out.append(f'length {total:.2f} s (brief: 21-27 s)')
        qs = [l for l in (self.layers() if not self.clean else []) if l['type'] == 'headline' and l['args']['lines'] == S['titles']['question']]
        if qs and qs[0]['t1'] - qs[0]['t0'] < 1.6:
            out.append('the closing question is on screen less than 1.6 s')
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what the picture may claim, measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        feet = b.anim.players[c['help']].feet
        land = next((k / b.anim.fps for k in range(int(M['X2.drop'] * b.anim.fps), int(M['skip.catch'] * b.anim.fps)) if any(f[3] > 0.5 and abs(f[0]) <= 2.45 and f[1] <= 5.8 for f in feet[k])), None)
        return {'help_foot_on_paint_s': land, 'skip_release_s': M['skip.release'],
                'help_to_shooter_at_release_m': dist(c['help'], c['shooter'], M['skip.release']),
                'help_to_cutter_at_release_m': dist(c['help'], c['cutter'], M['skip.release']),
                'top_to_shooter_at_catch_m': dist(c['top'], c['shooter'], M['skip.catch']),
                'nearest_defender_at_shot_m': round(min(math.dist(b.at(x, M['three.release'])[:2], b.at(c['shooter'], M['three.release'])[:2]) for x in ALL if x[0] == 'X'), 2),
                'trap_gap_at_release_m': dist(c['wing_d'], c['passer'], M['skip.release']),
                'skip_apex_m': round(max(float(b.ball(M['skip.release'] + k * 0.02)[2]) for k in range(int((M['skip.catch'] - M['skip.release']) / 0.02))), 2),
                'make_s': round(b.make, 3)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]]} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/skippass.json')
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
