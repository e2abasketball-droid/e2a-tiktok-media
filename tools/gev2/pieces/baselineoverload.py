#!/usr/bin/env python3
"""ZONE BUSTERS 15 · BASELINE OVERLOAD vs the 1-3-1 (owner brief 1 Jan 2027, prompts/E2A_ZB_15_Baseline_Overload.txt of the Zone Busters HTML).
One play (tools/gev2/tactics/scenarios/zb15/gev2-zb15.json, the shared opt-in zone131 + the z131 reads of ZB-15), one Nathaniel take, Graphics Engine V3.
Reusable for any "three targets against two defenders" read: the cast is in the story (`cast`), the moments come from the play marks, the times from the REAL
speech-to-text of the take (story `words`).

    python3 tools/gev2/pieces/baselineoverload.py tools/gev2/pieces/stories/zb15-baseline-overload.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean]
    python3 tools/gev2/pieces/baselineoverload.py <story> --anim DIR --check

SHOTS (the story `cut`, in frames of 30 fps)
  hook       the future, in motion at real speed: two defenders deal with 5 while 2 races free along the baseline; cut BEFORE the pass, then to the start (no header)
  formation  elevated, ten men, a faint 1-3-1 drawn on the zone that fades at the first pass; the V-cut and the entry start while the hook line is still spoken;
             the entry pass at real speed, caught on "catches"
  build      ONE forward play clock from here to the finish (the shot clock is shown only there). Slow (about 0.31 x) so that every verb lands on its action:
             "flashes" (3 to the right elbow), "seals" (5 on the baseline runner), "races" (2 under the rim, behind 5); THREE TARGETS
  read       the collapse: the middle man drops on 5 while the baseline runner fronts him ("Both defenders collapse on Five"); TWO DEFENDERS
  finish     the decision of X4: the picture stops a beat and 2's free floor is lit ("Four sees it early"); FIND TWO; then REAL speed: the kick leaves the hands on
             "fires", catch, three, net, X4's late recovery in the picture
  replay     the decisive seconds again from above, same side, following X4: 2, 3 and 5 against X4 and X5 for an instant; on the decision frame ONE short dashed line
             to 3 at the elbow (the other read: X4 goes out, X5 stays on 5); pass and shot at real speed; REPLAY
  ask        "WHICH TARGET WOULD YOU TAKE AWAY?" on the screen (not voiced), the targets ringed, under the FIRST camera of the hook and running into its first
             frame: when the reel loops, the picture goes on
RULES   gold = attack, ice = defence, no red (nobody makes a defensive error: the zone is overloaded); continuous arrow = cut, dashes = pass; graphics anchored to
        the court and gone when the action is over; never more than two graphics at once (titles count); titles are `headline` layers placed by placement.py;
        right 15 % of the picture kept free by every camera (the buttons of the apps); passes and shots always at real speed.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import shortroll as V1  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, clock, follow, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'formation', 'build', 'read', 'finish', 'replay', 'ask', 'last']
CLOCKED = ('formation', 'build', 'read', 'finish')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
ICE_SOFT = 'rgba(143,211,255,0.6)'
SOFT = 0.12                              # tactical21.clock: the piece of its own a real-speed run gets where it meets another speed
RAMP_FILM, RAMP_PLAY = 2 * SOFT, SOFT * 1.5   # after a stop: 0.12 s at half speed + 0.12 s at real speed with the bend kept out of the run
SAFE = (0.05, 0.15, 0.2, 0.29)          # left, right (15 % for the buttons of the apps), top (titles under the 12 % of the interface), bottom (subtitles over the 20 %)
HEAD = [[x, 1.2, 3.95] for x in (-0.9, 0.9)] + [[x, 0.9, 4.67] for x in (-0.33, 0.33)]      # top of the backboard and of the shot clock over it: kept under the band of the titles
CAST = {'passer': 'O4', 'point': 'O1', 'shooter': 'O2', 'flash': 'O3', 'post': 'O5',
        'runner': 'X4', 'middle': 'X5', 'wing': 'X3', 'weak': 'X2', 'top': 'X1'}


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
        b, c, M, s = self.b, self.c, self.M, self.say
        self.targets = [c['shooter'], c['flash'], c['post']]
        self.two = [c['runner'], c['middle']]
        # the decision frame of X4 (he stays on 5): the picture stops on "Four" and stays while "Four sees it early" is said; it runs again so that the kick leaves the hands on "fires".
        # The renderer draws a smooth curve through the time keys: after a stop the play needs a short ramp (tactical21.clock: 0.12 s at half speed, then 0.12 s to reach real speed),
        # so the stop is at least RAMP play seconds before the release: the pass is at exactly 1.0 x
        self.freeze = round(S.get('freeze', M['kick.release'] - 0.2), 4)
        assert M['kick.release'] >= self.freeze + RAMP_PLAY + 0.005, 'the stop is too near the release: the pass would not be at real speed'
        self.stop_at = s('Four', a=s('five.')) + S.get('stop_after', 0.0)             # film second at which the picture stops
        self.go_at = s('fires') - (RAMP_FILM + M['kick.release'] - self.freeze - RAMP_PLAY)   # film second at which it runs again
        # ONE slope for the slow part: the catch on "catches" (end of the formation) ... the decision frame when the picture stops
        self.slope = (self.freeze - M['entry.catch']) / (self.stop_at - self.t('build'))
        A = S['cams']
        a = A['formation']
        self.FORM = T.fit(b.crowd(ALL, [0.0, 0.9, 1.8, M['entry.catch']], rim=True, extra=HEAD), a[0], a[1], a[2], SAFE, rest=S.get('form_rest', 0.3))
        side = [c['passer'], c['flash'], c['post'], c['wing'], c['runner'], c['middle']]
        a = A['build']
        self.BUILD_A = T.fit(b.crowd(side, [M['entry.catch'], M['flash.end'], M['seal.end']], rim=True, extra=HEAD), a[0], a[1], a[2], SAFE, rest=0.1)
        self.BUILD_B = T.fit(b.crowd(side + [c['shooter'], c['weak']], [M['base.under'] - 0.35, M['base.under'], M['base.under'] + 0.3], rim=True, extra=HEAD), a[0], a[1] + 2, a[2], SAFE, rest=0.1)
        a = A['read']
        self.READ = T.fit(b.crowd([c['post'], c['runner'], c['middle'], c['shooter']], [M['collapse.X5'] + 0.3, M['base.behind'] - 0.3, self.freeze], rim=True, extra=HEAD), a[0], a[1], a[2], SAFE, rest=0.2)   # nearer: the post and his two defenders
        a = A['finish']
        self.FIN = T.fit(b.crowd([c['passer'], c['shooter'], c['runner'], c['middle'], c['post']], [self.freeze, M['kick.catch'], M['three.release'], b.make], rim=True, extra=b.arc(M['three.release'], b.make) + HEAD),
                         a[0], a[1], a[2], SAFE, rest=0.12)

    # ---- helpers
    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        return s

    def seg(self, K):
        return [[round(x, 4), round(y, 4)] for x, y in K]

    def route(self, who, a, z, t0, t1, lead=0.35, **more):
        """continuous arrow of a cut, written by the body with the action (route painter)"""
        return {'painter': 'route', 'args': {'id': who, 'from': a, 'to': z, 'color': GOLD, 'lead': lead, **more}, 'clip': [round(t0, 3), round(t1, 3)], 'in': 0.25, 'out': 0.25}

    def beat(self, it, name):
        it['beat'] = name
        return it

    def zone(self, t0, t1, out=0.3):
        """the faint 1-3-1: thin ice lines between the five men of the zone (no arrowheads) and their open rings; ONE graphic (one beat)"""
        L = [self.beat({'painter': 'pass', 'args': {'a': p, 'b': q, 'color': ICE_SOFT, 'width': 0.032, 'dash': [], 'draw': 0.5, 'arrow': False}, 'clip': [round(t0 + 0.08 * i, 3), round(t1, 3)], 'in': 0.35, 'out': out}, 'zone')
             for i, (p, q) in enumerate(self.S.get('zone_lines', [['X1', 'X5'], ['X2', 'X5'], ['X5', 'X3'], ['X5', 'X4']]))]
        L.append(self.beat({**self.ring(['X1', 'X2', 'X3', 'X4', 'X5'], 'defender', t0, t1, 0.35, out)}, 'zone'))
        w = self.S.get('zone_word')
        if w:
            L.append(self.beat({'painter': 'floorWord', 'args': {'at': w['at'], 'text': w.get('text', '1-3-1'), 'size': w.get('size', 0.55), 'color': ICE}, 'clip': [round(t0 + 0.2, 3), round(t1, 3)], 'in': 0.35, 'out': out}, 'zone'))
        return L

    # ---- 1 the hook: the future, real speed; two defenders on 5, 2 free on the baseline; cut before the pass
    def hook(self):
        b, c, d, M = self.b, self.c, self.d('hook'), self.M
        h = self.S['hook']
        p1 = round(h.get('to', M['kick.release'] - 0.1), 4)
        K = self.seg([[0, p1 - d], [d, p1]])                                          # real speed: it opens in motion
        self.hook_K = K
        a = self.S['cams']['hook']
        five = [c['post'], c['runner'], c['middle'], c['shooter'], c['flash']]          # the flash is in the picture too: the question at the end rings the three targets under this camera
        sf, rest = tuple(a.get('safe', (0.06, 0.17, 0.235, 0.29))), a.get('rest', 0.3)
        v = self.S.get('ask_speed', 0.3)
        ask = [round(K[0][1] - v * self.d('ask') * u, 3) for u in self.S.get('ask_keep', (0.7, 0.35))]   # where they stand while the question is on (the same camera, the loop)
        need = [(0, {'ids': five, 'ball': False, 'rim': True, 'extra': HEAD + b.crowd(five, ask), 'safe': sf, 'rest': rest}),
                (0.35, {'ids': five, 'ball': False, 'rim': True, 'extra': HEAD, 'safe': sf, 'rest': rest})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.45, calm=0.45)
        self.hook_cam = cam
        self.add('hook', K, cam, 'socialV21', 'hero', 'the future in motion: the baseline runner fronts 5, the middle man drops on him, 2 races free along the baseline behind them; cut before the pass',
                 [{'ids': [c['post'], c['runner'], c['middle'], c['shooter']], 't0': K[0][1], 't1': p1}],
                 calm=[self.calm([c['post'], c['runner'], c['middle'], c['shooter']], 0.0, d + 0.3, 0.45)], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation: elevated, the 1-3-1 drawn faintly until the first pass; the movement starts during the hook line; the entry at real speed
    def formation(self):
        b, c, d, M = self.b, self.c, self.d('formation'), self.M
        rel, cat = M['entry.release'], M['entry.catch']
        q = rel - 2 * SOFT - 0.04                                                      # the real-speed run (its ramp of 2 x SOFT included) starts before the release: the pass at exactly 1.0 x, caught on the cut
        lo, hi = 0.3, 1.0
        for _ in range(50):
            v = (lo + hi) / 2
            lo, hi = (v, hi) if clock(0.0, [('run', q, v), ('run', cat, 1.0)])[-1][0] > d else (lo, v)
        K = clock(0.0, [('run', q, hi), ('run', cat, 1.0)])
        K[-1][0] = round(d, 4)
        self.form_speed = round(hi, 3)
        cc = lambda t: clip_at(K, t)
        fl = self.zone(0.12, cc(rel) + 0.3, out=0.3)                                   # fades from the first pass
        fl.append(self.line(c['point'], self.pos(c['passer'], cat), cc(rel) - 0.04, d, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3))
        self.add('formation', K, T.moves(self.FORM, [], d, push=0.004), 'tacticalV21', 'tactical',
                 'elevated: ten men, the 1-3-1 drawn faintly on the zone (point, three across, the baseline runner); the V-cut of 4 and the dribble of 1 start; the entry to the wing at real speed',
                 [{'ids': ALL, 't0': 0.0, 't1': cat}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='straight after the hook, no header: the start of the same possession from above')

    # ---- 3 the build: one slow play clock, every verb on its action
    def build(self):
        b, c, d, t0, M = self.b, self.c, self.d('build'), self.t('build'), self.M
        w = lambda q, *x, **k: self.say(q, *x, **k) - t0
        p0 = M['entry.catch']
        K = self.seg([[0, p0], [d, p0 + self.slope * d]])
        self.build_end = K[-1][1]
        cc = lambda t: clip_at(K, t)
        five = w('five')
        race = w('and', a=self.say('low,'))
        fl = [self.route(c['flash'], M['flash.start'], M['flash.end'], w('three') - 0.05, five - 0.02, lead=0.3),        # "Three flashes high": the cut to the elbow
              self.beat(self.ring([c['post']], 'attacker', five + 0.02, race - 0.05, 0.3, 0.2), 'seal'),                    # "Five seals low"
              self.beat(self.ring([c['runner']], 'defender', five + 0.12, race - 0.05, 0.3, 0.2), 'seal'),
              {'painter': 'ghostRoute', 'args': {'id': c['shooter'], 'from': round(p0 + self.slope * (race - 0.1), 3), 'to': M['base.catch'], 'color': GOLD, 'k': 0.9, 'draw': 0.5},          # "Two races along the baseline": to the corner
               'clip': [round(race - 0.02, 3), round(d, 3)], 'in': 0.3, 'out': 0.15}]
        leg = (race - 1.0, race + 0.6)
        cam = T.moves(self.BUILD_A, [(leg[0], leg[1], self.BUILD_B)], d, push=0.003)
        self.add('build', K, cam, 'tacticalV21', 'tactical',
                 'the ball side closer, slow: 3 flashes to the right elbow, 5 seals the baseline runner at the block, then the camera opens for 2 racing along the baseline behind 5',
                 [{'ids': [c['passer'], c['flash'], c['post'], c['runner'], c['middle']], 't0': p0, 't1': K[-1][1]}, {'ids': [c['shooter']], 't0': M['base.under'] - 0.3, 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['passer'], c['flash'], c['post'], c['runner'], c['middle'], c['shooter']], 0.0, d + 0.3, 0.5)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same possession goes on from the catch, closer: the targets one by one')

    # ---- 4 the read: both defenders collapse on 5
    def read(self):
        b, c, d, t0, M = self.b, self.c, self.d('read'), self.t('read'), self.M
        w = lambda q, *x, **k: self.say(q, *x, **k) - t0
        p0 = self.build_end
        K = self.seg([[0, p0], [d, p0 + self.slope * d]])
        self.read_end = K[-1][1]
        fl = [{'painter': 'doubleTeam', 'args': {'id': c['post'], 'd': self.two}, 'clip': [round(w('collapse') - 0.15, 3), round(d + 0.05, 3)], 'in': 0.3, 'out': 0.15}]
        last = self.shots[self.at['build']]['camera'][-1]['rig']                           # the same camera goes on (no visible cut): it comes nearer to the post while they collapse
        cam = T.moves(last, [(0.0, min(d, w('collapse') + 0.5), self.READ)], d, push=0.002)
        self.add('read', K, cam, 'tacticalV21', 'tactical',
                 'the collapse: the middle man leaves the elbow and drops on 5 while the baseline runner fronts him; two defenders on the same post player, 2 arriving in the corner',
                 [{'ids': [c['post'], c['runner'], c['middle'], c['shooter']], 't0': p0, 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['post'], c['runner'], c['middle'], c['shooter'], c['passer']], 0.0, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same camera goes on from the build (no visible cut) and comes nearer to the post: now the two defenders are the idea')

    # ---- 5 the decision of X4 (a beat of stillness, the free floor), then REAL speed: kick on "fires", catch, three, net
    def finish(self):
        b, c, d, t0, M = self.b, self.c, self.d('finish'), self.t('finish'), self.M
        p0 = self.read_end
        x1, x2 = self.stop_at - t0, self.go_at - t0
        f = self.freeze
        K = RD.exact(p0, [('run', f, round(self.slope, 6)), ('hold', round(x2 - x1, 4)), ('run', round(f + 0.4, 4), 1.0)], d)
        assert abs(K[1][0] - x1) < 0.01 and abs(K[1][1] - f) < 1e-3, (K, x1, f)
        self.finish_K = K
        cc = lambda t: clip_at(K, t)
        corner = 'right' if self.pos(c['shooter'], M['kick.catch'])[0] < 0 else 'left'
        fl = [{'painter': 'emptyCorner', 'args': {'corner': corner}, 'clip': [round(x1 - 0.05, 3), round(x2 + 0.05, 3)], 'in': 0.3, 'out': 0.15, 'beat': 'space'},
              self.line(c['passer'], self.pos(c['shooter'], M['kick.catch']), cc(M['kick.release']) - 0.04, cc(M['kick.catch']) + 0.3, WHITE, 0.05, dash=[0.26, 0.2], draw=0.3)]
        self.add('finish', K, T.moves(self.FIN, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'the decision of the baseline runner: he stays on the post, the picture stops a beat with 2\'s free floor lit; then real speed: the kick to the corner, the catch, the three, the net, X4 recovering too late',
                 [{'ids': [c['passer'], c['shooter'], c['runner']], 't0': p0, 't1': M['kick.catch']}, {'ids': [c['shooter'], c['runner']], 't0': M['kick.catch'], 't1': b.make}], floor=fl,
                 look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the decision and the finish in one picture: the corner three')

    # ---- 6 the replay from above, same side, following X4: the numbers for an instant, the other read on the decision frame, pass and shot at real speed
    def replay(self):
        b, c, d, M = self.b, self.c, self.d('replay'), self.M
        R = self.S['replay']
        f = self.freeze
        p0, slow, hold = R['from'], R.get('slow', 0.42), R.get('hold', 0.8)
        x1 = (f - p0) / slow
        x2 = x1 + hold
        K = RD.exact(p0, [('run', f, slow), ('hold', hold), ('run', round(f + 0.4, 4), 1.0)], d)
        assert K[-1][1] < b.make - 0.05, 'the replay ends with the ball in the air: the possession ends once'
        self.replay_K = K
        a = self.S['cams']['replay']
        need = [(0, {'ids': [c['runner'], c['post'], c['middle'], c['shooter'], c['flash'], c['passer']], 'ball': True, 'rim': True, 'extra': HEAD, 'safe': tuple(a.get('safe', (0.07, 0.17, 0.22, 0.29))), 'rest': a.get('rest', 0.2)})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.6, calm=0.5)
        fl = [self.beat({'painter': 'superiority', 'args': {'att': self.targets, 'def': self.two, 'all': True}, 'clip': [R.get('numbers_at', 0.25), round(x1 + 0.02, 3)], 'in': 0.3, 'out': 0.2}, 'read'),
              self.beat(self.line(c['passer'], c['flash'], x1 + 0.02, x2 + 0.05, WHITE, 0.05, dash=[0.22, 0.18], draw=0.3), 'read'),        # ONE short dashed line: the other read
              self.beat(self.ring([c['flash']], 'open', x1 + 0.08, x2 + 0.05, 0.25, 0.2), 'read')]
        lab = [{'text': 'X4', 'on': c['runner'], 'kind': 'stand', 'clip': [0.1, round(x1 + 0.02, 3)], 'beat': 'read', 'role': 'defence'}] if R.get('label', True) else []
        self.add('replay', K, cam, 'tacticalV21', 'aerial', 'the replay from above, same side, following the baseline runner: 2, 3 and 5 against X4 and X5; on the decision frame one short dashed line to 3 at the elbow (if X4 goes out and X5 stays on 5); then the kick and the shot at real speed',
                 [{'ids': [c['runner'], c['post'], c['middle'], c['shooter'], c['flash']], 't0': p0, 't1': K[-1][1]}], floor=fl, labels=lab, look='tactical', judge=False,
                 calm=[self.calm([c['runner'], c['post'], c['middle'], c['shooter'], c['flash'], c['passer']], 0.0, d + 0.3, 0.55)],
                 allow=['replay', 'line', 'angle', 'flight', 'speed', 'contact'], again='the replay, marked REPLAY')

    # ---- 7 the question: the first camera of the hook, the play running (slow) into the first frame of the hook: the loop
    def ask(self):
        b, d = self.b, self.d('ask')
        k = self.hook_cam[0]
        cam = [{'at': 0.0, 'rig': k['rig'], 'ease': 'linear'}, {'at': round(d, 4), 'rig': k['rig'], 'ease': 'linear'}]
        p1 = self.hook_K[0][1]
        v = self.S.get('ask_speed', 0.3)
        K = self.seg([[0, p1 - v * d], [d, p1]])
        fl = [self.beat(self.ring(self.targets, 'attacker', 0.25, d - 0.02, 0.35, 0.3), 'ask'), self.beat(self.ring(self.two, 'defender', 0.35, d - 0.02, 0.35, 0.3), 'ask')]
        self.add('ask', K, cam, 'socialV21', 'hero', 'the question on the screen, not spoken: the three targets and the two defenders, the camera of the first frame so that the loop goes on',
                 [{'ids': self.targets + self.two, 't0': K[0][1], 't1': p1}], floor=fl, calm=[self.calm(self.targets + self.two, 0.0, d + 0.3, 0.45)],
                 allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'], judge=False, again='the end card runs into the first frame of the hook')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': [0.0, 0.12][:len(lines)], 'plate': plate, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.9, 'pad': 10, **k}
        four2 = s('Four', a=s('five.'))
        L = [H(Ti['targets'], s('three') - 0.1, s('Both') - 0.3, A(size=78, min=52)),
             H(Ti['defenders'], s('Both') - 0.05, four2 - 0.12, A(size=78, min=52)),
             H(Ti['find'], four2 - 0.02, self.t('finish') + clip_at(self.finish_K, self.M['kick.catch']) + 0.2, A(size=84, min=56)),
             H(Ti['ask'], t('ask') + 0.08, t('last'), A(size=92, min=60, min_dur=1.6, prefer='top'))]
        L.append({'type': 'replay', 't0': round(t('replay') + 0.1, 3), 't1': round(t('ask') - 0.05, 3), 'args': {'label': 'REPLAY', 'speed': False}})      # no speed figure: it would read x0.0 on the decision frame
        e = S['end']
        L.append({'type': 'mark', 't0': round(t('ask') + e.get('mark_after', 0.35), 3), 't1': round(t('last'), 3), 'args': e.get('mark_args', {})})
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
        self.hook(), self.formation(), self.build(), self.read(), self.finish(), self.replay(), self.ask()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    # ---- what the brief asks, measured on the edit
    def check(self):
        out, b, M, s = [], self.b, self.M, self.say
        film = lambda k, p: self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)
        sh = lambda k: self.shots[self.at[k]]['time']
        last = None
        for k in CLOCKED:                                                                # ONE play clock: never back, never a jump over a cut
            K = sh(k)
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if self.words[0]['start'] > 0.12:
            out.append(f"the first word comes at {self.words[0]['start']:.2f} s (brief: within 0.12 s)")
        if abs(self.t('formation') - 1.6) > 0.05:
            out.append(f"the hook lasts {self.t('formation'):.2f} s (brief: 0-1.6 s)")
        if sh('hook')[-1][1] >= M['kick.release'] - 0.02:
            out.append('hook: the kick is seen before the cut (it must stop before the outcome)')
        if film('formation', M['vcut.start']) > s('corner?') :
            out.append('formation: the movement does not start while the hook line is spoken')
        if abs(film('formation', M['entry.catch']) - s('catches')) > 0.15:
            out.append(f"formation: the entry is caught at {film('formation', M['entry.catch']):.2f} s, \"catches\" at {s('catches'):.2f} s")
        verbs = [('flashes', 'build', M['flash.start'], M['flash.end']), ('seals', 'build', M['seal.start'], M['seal.end']),
                 ('races', 'build', M['base.under'] - 0.45, M['base.under'] + 0.45), ('collapse', 'read', M['collapse.X5'], M['collapse.X5'] + 1.0)]
        for word, k, a, z in verbs:
            K = sh(k)
            lo, hi = self.t(k) + clip_at(K, max(a, K[0][1])), self.t(k) + clip_at(K, min(z, K[-1][1]))
            if not lo - 0.15 <= s(word) <= hi + 0.15:
                out.append(f'{k}: "{word}" at {s(word):.2f} s, its action is on the screen {lo:.2f}-{hi:.2f} s')
        if abs(film('finish', M['kick.release']) - s('fires')) > 0.06:
            out.append(f"finish: the kick leaves the hands at {film('finish', M['kick.release']):.2f} s, \"fires\" at {s('fires'):.2f} s")
        if film('finish', b.make) > self.t('replay') - 0.35:
            out.append('finish: the net has no time after the make')
        hold = self.go_at - self.stop_at
        if not 0.5 <= hold <= 1.4:
            out.append(f'finish: the pause at the decision lasts {hold:.2f} s (brief: brief)')
        # passes and shots at real speed wherever they are seen
        acts = [(M['entry.release'], M['entry.catch'], 'entry pass'), (M['kick.release'], M['kick.catch'], 'kick pass'), (M['three.release'], b.make, 'shot')]
        for k in ORDER[:-1]:                                                             # measured on the curve the renderer draws (monotone cubic through the keys)
            K = sh(k)
            for a, z, what in acts:
                lo, hi = max(a, K[0][1]), min(z, K[-1][1])
                if hi - lo < 0.05:
                    continue
                c0, c1 = clip_at(K, lo), clip_at(K, hi)
                n = max(2, int((c1 - c0) * 120))
                v = [(play_at(K, c0 + (c1 - c0) * i / n + 1e-3) - play_at(K, c0 + (c1 - c0) * i / n - 1e-3)) / 2e-3 for i in range(1, n)]
                if v and max(abs(x - 1.0) for x in v) > 0.02:
                    out.append(f'{k}: the {what} runs at {min(v):.2f}-{max(v):.2f} x (real speed wanted)')
        for k in ORDER[:-1]:
            for (x0, y0), (x1, y1) in zip(sh(k), sh(k)[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.25:
                    out.append(f'{k}: slow motion {v:.2f} x under 0.25 x ({x0:.2f}-{x1:.2f} s)')
                if v > 1.1:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        if self.d('ask') < 1.6 + 0.3:
            out.append(f"ask: the question is on the screen {self.d('ask'):.2f} s (brief: at least 1.6 s)")
        if abs(sh('ask')[-1][1] - sh('hook')[0][1]) > 1e-3 or self.shots[self.at['ask']]['camera'][-1]['rig'] != self.shots[self.at['hook']]['camera'][0]['rig']:
            out.append('ask: the last frame is not the first frame of the hook (no loop)')
        total = self.cut['last'] / FPS
        if not 21.0 <= total <= 27.0:
            out.append(f'the reel lasts {total:.2f} s (brief: 21-27 s)')
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        for q in self.cues:
            lines = q['text'].split('\n')
            n = len(q['text'].split())
            if len(lines) > 2 or not 3 <= n <= 6:
                out.append(f"subtitle {q['text']!r}: {len(lines)} lines, {n} words (brief: two lines at most, 3-6 words)")
            if max(map(len, lines)) > 26:
                out.append(f"subtitle line too long for the 15 % free on the right: {q['text']!r}")
        for s_ in self.shots:
            if max(y for _, y in s_['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s_['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be said as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(float(((b.at(i, t)[0] - b.at(j, t)[0]) ** 2 + (b.at(i, t)[1] - b.at(j, t)[1]) ** 2) ** 0.5), 2)
        return {'runner_to_post_at_decision_m': dist(c['runner'], c['post'], self.freeze), 'middle_to_post_at_decision_m': dist(c['middle'], c['post'], self.freeze),
                'runner_to_shooter_at_catch_m': dist(c['runner'], c['shooter'], M['kick.catch']), 'weak_to_shooter_at_catch_m': dist(c['weak'], c['shooter'], M['kick.catch']),
                'flash_nearest_at_decision_m': round(min(dist(x, c['flash'], self.freeze) for x in ALL if x[0] == 'X'), 2), 'slow_motion': round(self.slope, 3), 'decision_pause_s': round(self.go_at - self.stop_at, 2)}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/baselineoverload.json')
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
