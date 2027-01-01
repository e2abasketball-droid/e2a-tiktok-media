#!/usr/bin/env python3
"""ZONE BUSTER, ONE READ (format made for E2A_ZB_07_Corner_Overload_23, owner brief 1 Jan 2027 "E2A Zone Busters" 07): one play against a zone, one voice
take, Graphics Engine V3. The play (tools/gev2/tactics/scenarios/zb07/gev2-zb07.json): 1 passes to the wing and cuts to the same corner, the ball comes back
to the corner, the bottom man of the 2-3 steps out, 5 screens the middle man, 4 cuts across the paint behind the screen, 1 finds him for two.

    python3 tools/gev2/pieces/cornerov.py tools/gev2/pieces/stories/zb07-corner-overload.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

SHOTS   hook       1.6 s, real speed: the bait pass to the corner, the bottom man steps out, the screener comes, the cutter starts; cut before the outcome
        formation  elevated, the ten men, the 2-3 drawn faintly on the floor until the first pass (the wing pass lands on "passes")
        main       tactical camera, one forward play clock: the cut to the same corner, the return pass on "comes back"; PAUSE on the bottom defender's step
                   out with the empty block lit (DRAW HIM OUT); he steps out on "steps out"; the screener arrives on "screens": PAUSE with the bar
        cut        closer: the cutter crosses the paint behind the screen in slow motion (CUT, solid ribbon), then real speed: the feed, the lay-up, the net
                   on the last word
        replay     higher, same side: follow the bottom defender, pause on the decision: triangle 3-1-4 and ONE dashed diagonal to 2, drawn on the decision frame only (the answer
                   when the far low man comes early)
        ask        the hook's first picture, frozen: the question on screen, not voiced; the reel loops into the hook (same camera, same play second)
RULES   gold = attacker who matters, ice = defence, white dashes = passes, solid ribbon = cuts, bar = screen; never more than two graphics at once (titles
        count); titles are `headline` layers placed by placement.py; every camera is a real 3D camera (no digital zoom), cuts are motivated by the action.
TIMING  every anchor is a word of the voice (real STT, stretched take): shot lengths and pauses are computed from the words, never typed by hand.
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
ORDER = ['hook', 'formation', 'main', 'cut', 'replay', 'ask']
WHITE, GOLD, ICE = '#FFFFFF', '#C9A24D', '#8FD3FF'
SOFT = 0.12                              # tactical21.clock(): a run at real speed meets a pause through a 0.12 s piece of its own (mean speed half way), the rest stays exactly 1.0x
SAFE = (0.04, 0.15, 0.215, 0.3)          # left, right (the apps' buttons: 15 %), top (titles under the 12 % bar), bottom (subtitles, 20 % bar) kept free of the action
CAST = {'passer': 'O1', 'wing': 'O3', 'screener': 'O5', 'cutter': 'O4', 'weak': 'O2',
        'drawn': 'X3', 'screened': 'X5', 'late': 'X4', 'top': 'X1', 'top2': 'X2'}
#: action ids of the play (scenario) the edit reads its marks from
ACT = {'wing': 'wing', 'run': 'run', 'back': 'back', 'seal': 'seal', 'cut': 'cut4', 'feed': 'feed'}


class Reel(V1.Reel):
    def __init__(self, S, anim, words, clean=False):
        self.S, self.words, self.clean = S, words, clean
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.a = {**ACT, **S.get('actions', {})}
        self.M = M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.at, self.cues = [], {}, []
        self.order = list(ORDER)
        self.mk = lambda k, e: M[f"{self.a[k]}.{e}"]              # mark of an action: self.mk('feed', 'release')
        self.cut = self.table()

    # ---- the frame table, from the words
    def table(self):
        S, s, mk = self.S, self.say, self.mk
        L = S.get('len', {})
        fr = lambda t: int(round(t * FPS))
        cut = {'hook': 0}
        cut['formation'] = fr(L.get('hook', 1.6))
        cut['main'] = cut['formation'] + fr(L.get('formation', 2.4))
        cut['cut'] = fr(s(S['anchors']['screen_end'][0], S['anchors']['screen_end'][1]) + 0.03)          # the cut shot starts when "... the middle." is over
        # the make is at real speed after the feed: its film second follows from the feed anchor
        feed_at = self.feed_film()
        self.make_film = feed_at + (self.b.make - mk('feed', 'release'))
        cut['replay'] = fr(self.make_film + L.get('after_make', 0.42))
        cut['ask'] = cut['replay'] + fr(self.replay_len())
        cut['end'] = cut['ask'] + fr(L.get('ask', 1.8))
        return cut

    def feed_film(self):
        """film second at which the feed leaves the passer's hands: a little before "One finds him", so the catch lands on "finds" and the net on "two" """
        w = self.S['anchors']['feed']
        return self.say(w[0], a=self.say(w[1])) - self.S.get('feed_lead', 0.22)

    def replay_len(self):
        r = self.S.get('replay', {})
        dec = self.mk('feed', 'release') - 0.02
        return (dec - r.get('from', 5.75)) + r.get('hold', 0.8) + r.get('tail', 0.5) + SOFT

    # ---- helpers
    def d(self, k):
        i = self.order.index(k)
        nxt = self.order[i + 1] if i + 1 < len(self.order) else 'end'
        return (self.cut[nxt] - self.cut[k]) / FPS

    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        s.pop('shotClock', None)                                               # no clock: a zone lesson, not a possession count
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def cam_fit(self, key, ids, times, extra=(), safe=SAFE, rest=0.35):
        a = self.S['cams'][key]
        return T.fit(self.b.crowd(ids, times, rim=True, extra=extra), a[0], a[1], a[2], safe, rest=rest)

    def hook_pose(self):
        """the camera of the hook: it is also the last picture, so the reel loops without a jump"""
        b, c, mk = self.b, self.c, self.mk
        p0 = self.hook_from()
        a = self.S['cams']['hook']
        ids = [c['passer'], c['wing'], c['drawn'], c['screener'], c['screened'], c['cutter']]
        return T.fit(b.crowd(ids, [p0, p0 + 0.6, p0 + 1.2, p0 + self.d('hook')], rim=True), a[0], a[1], a[2], self.S.get('hook_safe', SAFE), rest=a[3] if len(a) > 3 else 0.35)

    def hook_from(self):
        return round(self.mk('back', 'release') - self.S.get('hook_lead', 0.12), 4)

    def zone23(self, t):
        """the 2-3 as the eye reads it, from where the five defenders stand at play second t: top two, bottom three"""
        c = self.c
        p = {k: self.pos(c[k], t) for k in ('top', 'top2', 'late', 'screened', 'drawn')}
        return [p['drawn'], p['top'], p['top2'], p['late'], p['screened']]

    # ---- 1 the hook: the bait pass to the corner, the bottom man goes, the screener comes, the cutter starts; cut before the outcome (real speed)
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        p0 = self.hook_from()
        K = self.seg([[0, p0], [d, p0 + d]])
        cc = lambda t: clip_at(K, t)
        cam = T.moves(self.hook_pose(), [], d, push=self.S.get('hook_push', 0.012))
        self.hook_cam = cam
        fl = [self.line(c['wing'], c['passer'], max(0.0, cc(self.mk('back', 'release')) - 0.05), cc(self.mk('back', 'catch')) + 0.2, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3),
              self.ring([c['drawn']], 'helper', cc(self.mk('back', 'catch')) - 0.1, d, 0.25, 0.0)]
        self.add('hook', K, cam, 'socialV21', 'hero', 'the bait: the return pass to the corner, the bottom man of the zone steps out, the screener comes, the cutter starts; cut before the outcome',
                 [{'ids': [c['passer'], c['drawn'], c['cutter']], 't0': p0, 't1': p0 + d}], floor=fl, calm=[self.calm([c['wing'], c['passer'], c['drawn']], 0.0, d + 0.3, 0.45)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation, elevated: the ten men, the faint 2-3 until the first pass (the wing pass on "passes")
    def formation(self):
        b, c, d, t0 = self.b, self.c, self.d('formation'), self.t('formation')
        f0 = self.S.get('formation_from', 0.0)
        K = self.seg([[0, f0], [d, f0 + d]])
        self.form_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        cam = T.moves(self.cam_fit('formation', ALL, [f0, f0 + 0.8, f0 + 1.6, f0 + d], rest=0.4), [], d, push=0.004)
        rel = self.mk('wing', 'release')
        off = cc(rel) + 0.2
        fl = [{'painter': 'zone', 'args': {'poly': self.zone23(f0 + 0.3), 'color': ICE, 'fill': 0.07, 'width': 0.028}, 'clip': [0.05, round(off, 3)], 'in': 0.35, 'out': 0.45},
              self.ring([c['top'], c['top2'], c['drawn'], c['screened'], c['late']], 'defender', 0.05, off, 0.3, 0.45),
              {'painter': 'route', 'args': {'id': c['passer'], 'from': f"{self.a['run']}.start", 'to': f"{self.a['run']}.corner", 'color': GOLD}, 'clip': [round(cc(self.mk('run', 'start')) + 0.05, 3), round(d, 3)], 'in': 0.3, 'out': 0.0}]
        self.add('formation', K, cam, 'tacticalV21', 'tactical', 'the formation from above: 1 top, 3 and 2 on the wings, 5 low in the middle, 4 on the right block against the 2-3 (drawn faintly until the first pass)',
                 [{'ids': ALL, 't0': f0, 't1': f0 + d}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the hook: the play from the first second, from above')

    # ---- 3 the main tactical camera: the cut to the corner, the return pass, PAUSE on the bottom defender, he steps out, the screen arrives, PAUSE
    def main(self):
        b, c, d, t0, M, s = self.b, self.c, self.d('main'), self.t('main'), self.M, self.say
        A = self.S['anchors']
        m0 = self.form_end
        f3 = self.mk('back', 'catch') + self.S.get('freeze3_after_catch', 0.07)      # the bottom man has left: the block behind him is empty
        xf = t0 + (f3 - m0) + SOFT * 0.5                                             # real speed up to the pause (the last 0.12 s brake into it)
        xr = s(A['steps'][0], a=s(A['steps'][1])) - 0.06                             # he moves again on "steps out"
        st = self.mk('seal', 'set')
        xs = s(A['screens'][0], a=xr)                                                # the screener arrives on "screens"
        K = RD.exact(m0, [('run', f3, 1.0), ('hold', round(xr - xf, 4)), ('run', st, (st - f3) / max(0.3, xs - xr)), ('hold', None)], d)
        self.main_end = K[-1][1]
        self.freeze3 = (xf, xr, f3)
        cc = lambda t: clip_at(K, t)
        ids = [c['passer'], c['wing'], c['screener'], c['cutter'], c['drawn'], c['screened'], c['top'], c['late']]
        # the overload side first (the cutter still waits on the far block: not yet in the story), then wider for the screen, the cutter and the corner together
        MAIN = self.cam_fit('main', [c['passer'], c['wing'], c['screener'], c['drawn'], c['screened'], c['top']], [m0, self.mk('run', 'corner'), f3], rest=0.35)
        NEAR = self.cam_fit('near', [c['passer'], c['screener'], c['cutter'], c['drawn'], c['screened'], c['late']], [f3 + 0.5, st, st + 0.3], rest=0.35)
        cam = T.moves(MAIN, [(xr - t0 - 0.1, xs - t0 + 0.2, NEAR)], d, push=0.002)
        free = self.S.get('free_spot', [2.55, 2.3])
        fl = [{'painter': 'route', 'args': {'id': c['passer'], 'from': f"{self.a['run']}.start", 'to': f"{self.a['run']}.corner", 'color': GOLD}, 'clip': [0.0, round(cc(self.mk('run', 'corner')) + 0.35, 3)], 'in': 0.0, 'out': 0.25},
              self.line(c['wing'], c['passer'], cc(self.mk('back', 'release')) - 0.05, cc(self.mk('back', 'catch')) + 0.1, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3),
              {'painter': 'zone', 'args': {'at': free, 'r': self.S.get('free_r', 1.05), 'color': GOLD, 'fill': 0.32, 'width': 0.05}, 'clip': [round(xf - t0 + 0.08, 3), round(xr - t0 + 0.75, 3)], 'in': 0.3, 'out': 0.3, 'beat': 'space'},
              {'painter': 'screen', 'args': {'id': c['screener'], 'on': c['screened']}, 'clip': [round(xs - t0 - 0.12, 3), round(d, 3)], 'in': 0.15, 'out': 0.0}]
        self.add('main', K, cam, 'tacticalV21', 'tactical',
                 'one forward clock: 1 cuts to the same corner, the ball comes back, the picture stops as the bottom man leaves the block (the empty block lit), he steps out, 5 arrives on the middle man and the picture stops on the screen',
                 [{'ids': [c['passer'], c['wing'], c['drawn'], c['screener'], c['screened']], 't0': m0, 't1': f3},
                  {'ids': [c['passer'], c['drawn'], c['screener'], c['screened'], c['cutter']], 't0': f3 + 0.3, 't1': st}], floor=fl, calm=[self.calm([c['drawn'], c['screener'], c['screened']], xf - t0 - 0.1, xs - t0 + 0.9, 0.5)],
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the same play, the clock goes on: the overload and the bait')

    # ---- 4 the cut: behind the screen across the paint (slow), then real speed: feed, lay-up, the net on the last word
    def cut_(self):
        b, c, d, t0, M = self.b, self.c, self.d('cut'), self.t('cut'), self.M
        c0 = self.main_end
        rel = self.mk('feed', 'release')
        xf = self.feed_film()
        knot = round(rel - 0.1, 4)                                                   # the slow motion ends 0.1 play s before the release: the feed flies at 1.0x
        lo, hi = 0.2, 1.0
        for _ in range(40):
            v = (lo + hi) / 2
            K = RD.exact(c0, [('run', knot, v), ('run', round(rel + 0.3, 4), 1.0)], d)
            lo, hi = (lo, v) if clip_at(K, rel) < xf - t0 else (v, hi)
        self.cut_slow = round(v, 3)
        cc = lambda t: clip_at(K, t)
        cut, catch = self.a['cut'], self.mk('feed', 'catch')
        # no jump cut: the camera goes on from the frozen screen of the main shot (same rig on both sides of the cut), then rides in with the cutter:
        # first the screen, the cutter and the ball in the corner, then the catch, the lay-up and the rim (a camera move, not a zoom)
        last = self.shots[self.at['main']]['camera'][-1]['rig']
        CA = self.cam_fit('cut', [c['cutter'], c['screener'], c['screened'], c['late'], c['passer'], c['drawn']], [c0, c0 + 0.8], rest=0.35)
        CB = self.cam_fit('cut', [c['cutter'], c['passer'], c['drawn'], c['screened'], c['screener']], [rel, catch, b.shot['t0']], extra=b.arc(b.shot['t0'], b.make), rest=0.35)
        cam = T.moves(last, [(0.25, 1.7, CA), (1.9, xf - t0 - 0.15, CB)], d, push=0.0)
        four = self.say(self.S['anchors']['cut'][0]) - t0
        fl = [{'painter': 'screen', 'args': {'id': c['screener'], 'on': c['screened']}, 'clip': [0.0, round(four - 0.08, 3)], 'in': 0.0, 'out': 0.18},
              {'painter': 'route', 'args': {'id': c['cutter'], 'from': f'{cut}.start', 'to': f'{cut}.catch', 'color': GOLD}, 'clip': [round(four - 0.02, 3), round(cc(catch) + 0.25, 3)], 'in': 0.3, 'out': 0.25},
              self.line(c['passer'], self.pos(c['cutter'], catch), cc(rel) - 0.05, cc(catch) + 0.28, WHITE, 0.05, dash=[0.26, 0.2], draw=0.28)]
        self.add('cut', K, cam, 'tacticalV21', 'tactical', 'the cut behind the screen across the paint into the space the bottom man left, slow; then real speed: the bounce feed from the corner, the lay-up, the net',
                 [{'ids': [c['cutter'], c['screener'], c['screened'], c['passer']], 't0': c0, 't1': rel}, {'ids': [c['cutter'], c['passer'], c['drawn']], 't0': rel, 't1': b.make}], floor=fl,
                 calm=[self.calm([c['cutter'], c['screener'], c['screened']], 0.0, xf - t0, 0.45)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='closer, the clock goes on: the cut and the basket')

    # ---- 5 the replay, higher and on the same side: follow the bottom defender, pause on the decision: triangle 3-1-4, the diagonal to 2 (decision frame only)
    def replay(self):
        b, c, d, t0 = self.b, self.c, self.d('replay'), self.t('replay')
        r = self.S.get('replay', {})
        r0, hold = r.get('from', 5.75), r.get('hold', 0.8)
        dec = round(self.mk('feed', 'release') - 0.02, 4)
        K = RD.exact(r0, [('run', dec, 1.0), ('hold', None), ('run', round(dec + r.get('tail', 0.5) - SOFT, 4), 1.0)], d)
        x1 = clip_at(K, dec)                                                         # the picture stops on the decision
        hold = max(k[0] for k in K if abs(k[1] - dec) < 1e-6) - x1                   # ... and stays for this long
        ids = [c['passer'], c['wing'], c['cutter'], c['screener'], c['drawn'], c['screened'], c['late']]
        cam = T.moves(self.cam_fit('replay', ids, [r0, dec, dec + 0.5], extra=[self.pos(c['weak'], dec) + [0.0]], rest=0.4), [], d, push=0.002)
        tri = [self.pos(c['wing'], dec), self.pos(c['passer'], dec), self.pos(c['cutter'], dec)]
        fl = [self.ring([c['drawn']], 'helper', 0.05, x1 - 0.12, 0.25, 0.2),
              {'painter': 'zone', 'args': {'poly': tri, 'color': GOLD, 'fill': 0.22, 'width': 0.07}, 'clip': [round(x1 - 0.02, 3), round(x1 + hold + 0.12, 3)], 'in': 0.25, 'out': 0.25, 'beat': 'read'},
              {'painter': 'pass', 'args': {'a': c['passer'], 'b': c['weak'], 'color': WHITE, 'width': 0.05, 'dash': [0.26, 0.2], 'draw': 0.3},
               'clip': [round(x1 + 0.3, 3), round(x1 + hold + 0.12, 3)], 'in': 0.15, 'out': 0.25, 'beat': 'read'}]
        if r.get('diagonal', 1.0) < 1.0:                                           # a share of the way only (a line that stops at the screen reads as a pass to 5)
            fl[-1]['args']['progress'] = r['diagonal']
        self.replay_t = (t0, t0 + x1)
        self.add('replay', K, cam, 'tacticalV21', 'aerial', 'the replay from higher on the same side: follow the bottom defender out to the corner; on the decision the triangle 3-1-4 and the one dashed diagonal to 2 if the far low man comes early',
                 [{'ids': ids, 't0': r0, 't1': K[-1][1]}], floor=fl, calm=[self.calm([c['drawn'], c['screener'], c['cutter']], 0.0, d + 0.3, 0.5)], look='tactical', judge=False,
                 allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the decisive seconds again, from above: the replay')

    # ---- 6 the question over the hook's first picture: the loop point
    def ask(self):
        c, d = self.c, self.d('ask')
        p0 = self.hook_from()
        K = self.seg([[0, p0], [d, p0 + 0.003]])
        rig0 = self.hook_cam[0]['rig']                                          # the hook's FIRST key, held: the loop has no jump
        cam = [{'at': round(i / FPS, 4), 'rig': dict(rig0), 'ease': 'linear'} for i in range(int(round(d * FPS)) + 1)]
        self.add('ask', K, cam, 'socialV21', 'hero', 'the question over the first picture of the hook, frozen: the reel loops into the hook without a jump',
                 [{'ids': [c['passer'], c['wing'], c['drawn']], 't0': p0, 't1': p0}], judge=False, allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti, A = S['titles'], S['anchors']
        H = lambda lines, t0, t1, auto: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0] * len(lines), 'plate': False, 'auto': auto}}
        au = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k}
        xf, xr, _ = self.freeze3
        L = [H(Ti['overload'], s(A['overload'][0]) - 0.05, s(A['overload'][1]) - 0.1, au(size=96, min=60)),
             H(Ti['draw'], xf + 0.2, s(A['draw_end'][0], A['draw_end'][1], a=s(A['steps'][1])), au(size=88, min=56)),
             H(Ti['cut'], s(A['cut'][0]) - 0.05, s(A['cut'][1], A['cut'][1]) + 0.3, au(size=120, min=70)),
             H(Ti['ask'], t('ask') + 0.04, self.cut['end'] / FPS, au(size=96, min=60, min_dur=1.6, align=['center', 'left']))]
        r0, r1 = self.replay_t
        at = self.S.get('replay', {}).get('label_at')                              # [x, y] shares: beside the corner mark (the default spot is under it)
        L.append({'type': 'replay', 't0': round(r0 + 0.05, 3), 't1': round(min(r0 + 1.3, r1 - 0.15), 3), 'args': dict({'label': 'REPLAY'}, **({'x': at[0], 'y': at[1]} if at else {}))})
        m = S.get('mark')
        if m:
            L.append({'type': 'mark', 't0': m.get('t0', -1.5), 'args': m.get('args', {})})
        cues, a = [], 0.0
        for first, last, text in S['subs']:
            x = s(first, a=a)
            y = s(first, last, a=a)
            cues.append({'t0': round(x - 0.05, 3), 't1': round(y + 0.2, 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(self.cut['end'] / FPS, 3), 'args': {'cues': cues}})
        return L

    def edit(self):
        self.hook(), self.formation(), self.main(), self.cut_(), self.replay(), self.ask()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['end'], (got, self.cut['end'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, s, A = [], self.b, self.say, self.S['anchors']
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        if self.say('That') > 0.12:
            out.append('the first word comes after 0.12 s')
        if abs(film('formation', self.mk('wing', 'release')) - s(A['pass'])) > 0.25:
            out.append(f"formation: the wing pass does not leave on \"{A['pass']}\" ({film('formation', self.mk('wing', 'release')):.2f} vs {s(A['pass']):.2f})")
        bc = film('main', self.mk('back', 'catch'))
        w0, w1 = s(A['back'][0], a=s(A['back'][1])), s(A['back'][0], A['back'][0], a=s(A['back'][1]))
        if not w0 - 0.35 <= bc <= w1 + 0.15:
            out.append(f'main: the return pass is caught at {bc:.2f}, not on "{A["back"][0]}" ({w0:.2f}-{w1:.2f})')
        xf, xr, _ = self.freeze3
        if xr - xf < 0.6:
            out.append(f'main: the pause on the bottom defender lasts only {xr - xf:.2f} s')
        if abs(film('main', self.mk('seal', 'set')) - s(A['screens'][0], a=xr)) > 0.2:
            out.append('main: the screener does not arrive on "screens"')
        if film('cut', self.mk('feed', 'catch')) > s(A['feed'][2], a=s(A['feed'][1])) + 0.2:
            out.append('cut: the catch is seen after "finds"')
        if film('cut', b.make) > s(A['make'], A['make']) + 0.08:
            out.append(f'cut: the ball goes in at {film("cut", b.make):.2f}, after "{A["make"]}" ends')
        if clip_at(self.shots[self.at['cut']]['time'], b.make) > self.d('cut') - 0.3:
            out.append('cut: the shot ends before the net has moved')
        for k in ('main', 'cut', 'replay'):                                          # one forward clock inside a shot, read on the curve the renderer draws (monotone cubic)
            K = self.shots[self.at[k]]['time']
            n = int(round(K[-1][0] * FPS))
            v = [(play_at(K, (i + 1) / FPS) - play_at(K, i / FPS)) * FPS for i in range(n)]
            slow = run = 0
            for x in v:
                run = run + 1 if 0.02 < x < 0.25 else 0
                slow = max(slow, run)
            if min(v) < -1e-4:
                out.append(f'{k}: play time runs backwards')
            if slow / FPS > 0.3:
                out.append(f'{k}: {slow / FPS:.2f} s of slow motion under 0.25 x')
            if max(v) > 1.12:
                out.append(f'{k}: time runs {max(v):.2f} x faster than real')
        for k, a_, b_ in (('main', self.mk('back', 'release'), self.mk('back', 'catch')), ('cut', self.mk('feed', 'release'), self.mk('feed', 'catch')), ('cut', b.shot['t0'], b.make)):
            K = self.shots[self.at[k]]['time']                                       # passes and the shot fly at real speed (brief: keep the real speed of passes and shots)
            c0_, c1_ = clip_at(K, a_), clip_at(K, b_)
            w = [(play_at(K, x + 1 / FPS) - play_at(K, x)) * FPS for x in [c0_ + i / FPS for i in range(int((c1_ - c0_) * FPS))]]
            if w and (min(w) < 0.93 or max(w) > 1.07):
                out.append(f'{k}: the flight {a_:.2f}-{b_:.2f} runs at {min(w):.2f}-{max(w):.2f} x, not real speed')
        for a_, b_ in (('formation', 'main'), ('main', 'cut')):                       # the clock goes on over these cuts
            if abs(self.shots[self.at[a_]]['time'][-1][1] - self.shots[self.at[b_]]['time'][0][1]) > 0.01:
                out.append(f'{a_} -> {b_}: the play clock jumps over the cut')
        for k in ('hook',):
            K = self.shots[self.at[k]]['time']
            if abs((K[-1][1] - K[0][1]) - (K[-1][0] - K[0][0])) > 1e-3:
                out.append('hook: not in real speed')
        a0, a1 = self.shots[self.at['hook']], self.shots[self.at['ask']]
        if abs(a0['time'][0][1] - a1['time'][0][1]) > 1e-3 or a0['camera'][0] != a1['camera'][0]:
            out.append('ask: the last picture is not the first picture of the hook (the loop jumps)')
        if self.d('ask') < 1.6:
            out.append(f'ask: the question is on screen {self.d("ask"):.2f} s (< 1.6 s)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            n = len(q['text'].replace('\n', ' ').split())
            if q['text'].count('\n') > 1 or not 3 <= n <= 6 or max(map(len, q['text'].split('\n'))) > 26:
                out.append(f"subtitle outside 1-2 lines of 3-6 words (26 chars): {q['text']!r}")
        total = self.cut['end'] / FPS
        lo, hi = self.S.get('target', [21.0, 27.0])
        if not lo <= total <= hi:
            out.append(f'length {total:.2f} s outside {lo}-{hi} s')
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be written as a number: measured on the drawn bodies"""
        b, c, mk = self.b, self.c, self.mk
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        catch = mk('feed', 'catch')
        return {'drawn_to_corner_at_back_catch_m': dist(c['drawn'], c['passer'], mk('back', 'catch')),
                'drawn_to_cutter_at_feed_catch_m': dist(c['drawn'], c['cutter'], catch),
                'screened_to_cutter_at_feed_catch_m': dist(c['screened'], c['cutter'], catch),
                'late_to_cutter_at_feed_catch_m': dist(c['late'], c['cutter'], catch),
                'nearest_defender_at_catch_m': round(min(math.dist(b.at(x, catch)[:2], b.at(c['cutter'], catch)[:2]) for x in ALL if x[0] == 'X'), 2),
                'catch_to_rim_m': round(math.dist(b.at(c['cutter'], catch)[:2], T.HOOP[:2]), 2)}

    def timeline(self):
        return [{'shot': sh['cam']['beat'], 'film': [round(self.t(sh['cam']['beat']), 2), round(self.t(sh['cam']['beat']) + sh['duration'], 2)],
                 'play': [sh['time'][0][1], sh['time'][-1][1]], 'keys': sh['time']} for sh in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/cornerov.json')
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
    print('CUT', json.dumps(r.cut))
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
