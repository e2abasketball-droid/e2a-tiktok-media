#!/usr/bin/env python3
"""ZONE BUSTERS 17 · SEAN MILLER MISMATCH vs 1-3-1 (owner brief 1 Jan 2027, E2A_ZB_17_Sean_Miller_Mismatch.txt). One possession, one voice take, Graphics Engine V3.
Play tools/gev2/tactics/scenarios/zb17/gev2-zb17.json (scheme zone131 + opt-in postup read): the shooter at the high post holds the middle defender, four catches on the
wing, two clears to the corner, five seals the smaller baseline runner and finishes before the weak-side help.

    python3 tools/gev2/pieces/zb17.py tools/gev2/pieces/stories/zb17-sean-miller.json --anim DIR --out edit.json [--srt subs.srt] [--mix mix.wav] [--clean] [--check]

SHOTS   hook (low, real speed: five sealed deep on the smaller baseline runner catches; cut before the finish) - setup (elevated, the 1-3-1 drawn faint until the first pass;
        four catches on "catches", two clears, five crosses) - read (the middle defender stays with three: frozen on "stays", five's free floor measured to X5) - rim (closer,
        lower, slow: five sealed on the smaller X4, SIZE ADVANTAGE) - finish (real speed: the feed on "Feed", the shot on "finish", in before the help) - replay (from above,
        same side: the catch again, the other read = the pass to the elbow if X5 drops, ONE dashed line) - end (the camera of the first picture, the question on screen,
        real speed into the first picture: the film loops).
RULES   ONE play clock in setup -> read -> rim -> finish (never back); gold = attack, ice = defence; dashed = pass, solid = run; never more than two graphics at once;
        titles are placed by placement.py; the right 15 % of the picture stays free (edit key `safeRight`, opt-in in placement.py and Edit.tsx); the voice is the one take,
        stretched as a whole (story `voice_tempo`) with `voice_lead` seconds of silence taken from its head: the word times of the words file are mapped the same way.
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
from gev2.pieces.tactical21 import clip_at, clock, follow, play_at  # noqa: E402

FPS = V1.FPS
ALL = RD.ALL
ORDER = ['hook', 'setup', 'read', 'rim', 'finish', 'replay', 'end', 'last']
CLOCKED = ('setup', 'read', 'rim', 'finish')
WHITE, GOLD, ICE = V1.WHITE, V1.GOLD, '#8FD3FF'
CSAFE = (0.04, 0.15, 0.215, 0.3)          # camera: left, right, top, bottom kept free of the bodies that matter (brief: right 15 %, titles above, subtitles below)
CAST = {'point': 'O1', 'left': 'O2', 'shooter': 'O3', 'wing': 'O4', 'big': 'O5', 'top': 'X1', 'lwing': 'X2', 'rwing': 'X3', 'runner': 'X4', 'middle': 'X5'}


def a4(profile):
    """an A4 body by profile (src/gev2/cast.ts a4): the shot spec `players.<id>.model` wins over the profile of the id"""
    d = 'gev2/athletes/'
    return {'glb': f'{d}a4_{profile}.glb', 'rig': f'{d}a4-{profile}.rig.json', 'extras': f'{d}a4_{profile}_extras.glb', 'kind': 'a4', 'frontU': 0.25}


def load(path):
    """the story and its words, the word times mapped onto the stretched and trimmed take"""
    S, words = V1.load(path)
    k, lead = S.get('voice_tempo', 1.0), S.get('voice_lead', 0.0)
    return S, [{**w, 'start': round(w['start'] / k - lead, 3), 'end': round(w['end'] / k - lead, 3)} for w in words]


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
        self.TK = {}
        for k in ORDER[:-1]:
            self.TK[k] = self.K(k)
        p0, p1 = (lambda k: self.TK[k][0][1]), (lambda k: self.TK[k][-1][1])
        a = C['main']
        self.MAIN = T.fit(b.crowd(ALL, [p0('setup'), 1.5, 2.8, M['entry.catch']], rim=True), a[0], a[1], a[2], CSAFE, rest=0.1)
        strong = [c[r] for r in S.get('near_roles', ['point', 'wing', 'shooter', 'big', 'left', 'top', 'rwing', 'runner', 'middle'])]      # after the entry: the ball side (story near_roles)
        a = C.get('near', [a[0], a[1] + 2, a[2]])
        self.NEAR = T.fit(b.crowd(strong, [M['entry.catch'] + 0.5, 5.5, p1('setup')], rim=True), a[0], a[1], a[2], CSAFE, rest=0.12)
        o5 = b.at(c['big'], p1('read'))
        rr = S.get('read_disc', 2.2)
        disc = [[o5[0] + rr * math.cos(u * math.pi / 4), o5[1] + rr * math.sin(u * math.pi / 4), 0.0] for u in range(8)] if rr else ()      # the free-floor disc must fit
        a = C['read']
        self.READ = T.fit(b.crowd([c[r] for r in S.get('read_roles', ['shooter', 'middle', 'big', 'runner', 'wing', 'rwing'])], [p0('read'), p1('read')], rim=S.get('read_rim', True), extra=disc), a[0], a[1], a[2], CSAFE, rest=0.14)
        a = C['rim']
        self.RIM = T.fit(b.crowd([c['big'], c['runner'], c['middle'], c['shooter']], [p0('rim'), p1('rim')], rim=True), a[0], a[1], a[2], CSAFE, rest=0.2)
        a = C['finish']
        self.FIN = T.fit(b.crowd([c['wing'], c['big'], c['runner'], c['lwing'], c['middle']], [p0('finish'), M['feed.release'], M['feed.catch'], M['finish.release'], b.make], rim=True, ball=True), a[0], a[1], a[2], CSAFE, rest=0.15)
        a = C['replay']
        self.OVER = T.fit(b.crowd([c['wing'], c['big'], c['runner'], c['middle'], c['shooter'], c['lwing']], [p0('replay'), M['feed.catch'], b.make, p1('replay')], rim=True), a[0], a[1], a[2], CSAFE, rest=0.2)

    # ---- helpers
    def add(self, k, K, cam, style, role, why, ess=(), **more):
        s = super().add(k, K, cam, style, role, why, ess, **more)
        if k not in CLOCKED:
            s.pop('shotClock', None)
        for pid, prof in self.S.get('models', {}).items():                 # X4 is the smaller man of this possession (the bake used the same body: play flag `bodies`)
            s.setdefault('players', {}).setdefault(pid, {})['model'] = a4(prof)
        return s

    def K(self, k):
        """the time table of shot k from the story's clock parts (tactical21.clock: a run at real speed stays exactly 1.0 x, the speed only falls or rises where it meets
        another speed): [p0, [['run', play s, speed], ['hold', s], ...]]; the LAST part is fitted to the length of the shot (a hold: its seconds; a run: its end, or its
        speed when the speed is 'fit')"""
        p0, parts = self.S['time'][k]
        if p0 == 'prev':                                                   # one play clock: the play second where the shot before ended
            p0 = self.TK[ORDER[ORDER.index(k) - 1]][-1][1]
        d = self.d(k) if k in self.cut else None
        P = [list(x) for x in parts]
        if d is not None:
            last = P[-1]
            length = lambda Q: clock(p0, Q)[-1][0]
            if last[0] == 'hold':
                last[1] = 0.0
                last[1] = max(0.0, d - length(P))
            elif last[2] == 'fit':
                lo = P[-2][1] if len(P) > 1 and P[-2][0] == 'run' else p0
                last[2] = (last[1] - lo) / max(1e-6, d - (length(P[:-1]) if len(P) > 1 else 0.0))
            else:
                a, b = P[-2][1] if len(P) > 1 and P[-2][0] == 'run' else p0, self.b.play['duration'] - 0.05
                for _ in range(60):
                    m = (a + b) / 2
                    last[1] = m
                    a, b = (m, b) if length(P) < d else (a, m)
                last[1] = (a + b) / 2
        K = clock(p0, [tuple(x) for x in P])
        if d is not None:
            K[-1][0] = round(d, 4)
        return K

    def film(self, k, p):
        """film second at which shot k reaches play second p"""
        return self.t(k) + clip_at(self.shots[self.at[k]]['time'], p)

    # ---- 1 the hook: five sealed deep on the smaller man catches the feed, real speed, cut before the finish (the outcome comes later)
    def hook(self):
        b, c, d = self.b, self.c, self.d('hook')
        K = self.TK['hook']
        h = self.S['cams']['hook']
        M = self.M
        late = b.arc(M['feed.release'] + h.get('ball_from', 0.3) * (M['feed.catch'] - M['feed.release']), M['feed.catch'], 7)     # the end of the feed stays above the subtitles
        need = [(0, {'ids': [c['big'], c['runner']], 'ball': False, 'rim': h.get('rim', False), 'extra': late, 'safe': tuple(h.get('safe', (0.1, 0.2, 0.3, 0.35))), 'rest': h.get('rest', 0.5)})]
        cam = follow(b, K, d, need, [(0, h['yaw'][0]), (d, h['yaw'][1])], [(0, h['pitch'][0]), (d, h['pitch'][1])], [(0, h['fov'])], look=0.4, calm=0.45)
        self.first_rig = cam[0]['rig']
        self.add('hook', K, cam, 'socialV21', 'hero', 'the open: five sealed deep on the smaller baseline runner, the feed comes in, he turns; cut before the finish',
                 [{'ids': [c['big'], c['runner']], 't0': K[0][1], 't1': K[-1][1]}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])

    # ---- 2 the formation from above: the 1-3-1 drawn faint until the first pass, four catches on "catches", two clears, five crosses; real speed to the catch, then 0.9 x
    def setup(self):
        b, c, d, M = self.b, self.c, self.d('setup'), self.M
        K = self.TK['setup']
        cc = lambda p: clip_at(K, p)
        w = lambda s, *q, **k: self.say(s, *q, **k) - self.t('setup')
        fl = [{'painter': 'zoneShape', 'args': {'ids': [c['top'], c['rwing'], c['runner'], c['lwing']], 'mid': c['middle'], 'a': 0.5}, 'clip': [0.0, round(cc(M['entry.release']), 3)], 'in': 0.5, 'out': 0.45, 'beat': 'zone'},
              self.line(c['point'], c['wing'], cc(M['entry.release']) - 0.05, cc(M['entry.catch']) + 0.35, WHITE, 0.045, dash=[0.26, 0.2], draw=0.3),
              {'painter': 'route', 'args': {'id': c['big'], 'from': 'cross.start', 'to': 'cross.end', 'color': GOLD}, 'clip': [round(cc(M['cross.start']) - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.25},
              {'painter': 'route', 'args': {'id': c['left'], 'from': 'clear.start', 'to': 'clear.end', 'color': GOLD}, 'clip': [round(w('Two') - 0.1, 3), round(d, 3)], 'in': 0.3, 'out': 0.25}]
        cam = T.moves(self.MAIN, [(cc(M['entry.catch']) - 0.2, d + 0.4, self.NEAR)], d, push=0.003)
        self.add('setup', K, cam, 'tacticalV21', self.S.get('setup_role', 'tactical'), 'ten men from above: the 1-3-1 faint until the first pass, four V-cuts and catches, two clears to the corner, five crosses under',
                 [{'ids': ALL, 't0': K[0][1], 't1': M['entry.catch']}, {'ids': [c['wing'], c['left'], c['big'], c['shooter'], c['middle'], c['runner']], 't0': M['entry.catch'], 't1': K[-1][1]}],
                 floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'], again='cut back to the start of the possession after the open (the brief: no header)')

    # ---- 3 the read: the middle defender stays with the shooter; frozen on "stays", five's free floor measured to X5
    def read(self):
        b, c, d, M = self.b, self.c, self.d('read'), self.M
        K = self.TK['read']
        cc = lambda p: clip_at(K, p)
        stop = next(x for (x, y), (_, y1) in zip(K, K[1:]) if y1 - y < 0.01)
        fl = [{'painter': 'route', 'args': {'id': c['big'], 'from': 'cross.start', 'to': 'cross.end', 'color': GOLD}, 'clip': [0.0, round(cc(M['cross.end']) + 0.15, 3)], 'in': 0.0, 'out': 0.25},
              {'painter': 'route', 'args': {'id': c['left'], 'from': 'clear.start', 'to': 'clear.end', 'color': GOLD}, 'clip': [0.0, round(cc(M['clear.end']) + 0.15, 3)], 'in': 0.0, 'out': 0.25},
              self.ring([c['middle']], 'defender', stop - 0.05, d, 0.25, 0.0) | {'beat': 'decision'},
              {'painter': 'room', 'args': {'id': c['big'], 'by': c['middle'], 'max': 2.6, 'draw': 0.5}, 'clip': [round(stop - 0.05, 3), round(d, 3)], 'in': 0.3, 'out': 0.0, 'beat': 'decision'}]
        self.add('read', K, T.moves(self.READ, [], d, push=0.003), 'tacticalV21', 'tactical',
                 'the middle defender stays with the shooter at the elbow: frozen on "stays", the floor five owns because X5 is away, measured to X5',
                 [{'ids': [c['shooter'], c['middle'], c['big'], c['runner']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['shooter'], c['middle'], c['big'], c['runner'], c['wing']], stop, d + 0.3, 0.55)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the same play second, closer: the middle defender is the idea')

    # ---- 4 under the rim, slow: five has the smaller defender sealed
    def rim(self):
        b, c, d = self.b, self.c, self.d('rim')
        K = self.TK['rim']
        w = lambda s, *q, **k: self.say(s, *q, **k) - self.t('rim')
        fl = [{'painter': 'mismatch', 'args': {'small': c['runner'], 'big': c['big']}, 'clip': [round(w('Now') + 0.3, 3), round(d, 3)], 'in': 0.35, 'out': 0.25, 'beat': 'size'}]
        self.add('rim', K, T.moves(self.RIM, [], d, push=0.004), 'tacticalV21', 'tactical', 'closer and lower, slow: five has the smaller baseline runner on his back, the middle defender still with three',
                 [{'ids': [c['big'], c['runner']], 't0': K[0][1], 't1': K[-1][1]}], floor=fl,
                 calm=[self.calm([c['big'], c['runner'], c['middle'], c['shooter']], 0.0, d + 0.3, 0.45)], look='tactical', allow=['line', 'angle', 'flight', 'replay', 'speed'],
                 again='the open showed these seconds as a teaser and was cut before the outcome; here the possession reaches them in order, on its one clock')

    # ---- 5 the feed and the finish, real speed: the pass leaves on "Feed", the shot on "finish", in before the help
    def finish(self):
        b, c, d, M = self.b, self.c, self.d('finish'), self.M
        K = self.TK['finish']
        cc = lambda p: clip_at(K, p)
        w = lambda s, *q, **k: self.say(s, *q, **k) - self.t('finish')
        fl = [self.line(c['wing'], c['big'], cc(M['feed.release']) - 0.05, cc(M['feed.catch']) + 0.3, WHITE, 0.05, dash=[0.26, 0.2], draw=0.25),
              self.ring([c['lwing']], 'helper', w('help'), d, 0.25, 0.0) | {'beat': 'help'}]
        self.add('finish', K, T.moves(self.FIN, [], d, push=0.004), 'tacticalV21', 'tactical', 'one picture, real speed: the feed from the wing, the turn, the finish before the weak-side help, the net',
                 [{'ids': [c['wing'], c['big'], c['runner'], c['lwing']], 't0': K[0][1], 't1': b.make}], floor=fl, look='tactical', allow=['line', 'angle', 'flight', 'replay'],
                 again='the open stopped before the outcome; the possession goes on in order on its one clock, now to the basket')

    # ---- 6 the replay from above, same side: the catch again, the other read (X5 drops -> the pass to the elbow), then the finish
    def replay(self):
        b, c, d = self.b, self.c, self.d('replay')
        K = self.TK['replay']
        stop = next(x for (x, y), (_, y1) in zip(K, K[1:]) if y1 - y < 0.01)
        go = next(x1 for (x, y), (x1, y1) in zip(K, K[1:]) if y1 - y < 0.01)          # the play runs again
        alt = self.line(c['big'], c['shooter'], stop - 0.03, go + 0.05, WHITE, 0.06, dash=[0.26, 0.2], draw=0.3) | {'beat': 'alternative'}
        alt['args']['bend'] = self.S.get('alt_bend', 0.18)                                  # block -> elbow runs ON the lane line: a gentle curve outside it, away from X5 (opt-in painter arg)
        fl = [alt,
              self.ring([c['middle']], 'defender', stop - 0.03, go + 0.05, 0.25, 0.2) | {'beat': 'alternative'}]
        self.add('replay', K, T.moves(self.OVER, [], d, push=0.002), 'tacticalV21', 'aerial',
                 'the decisive seconds again from above, same side: the catch (held: if X5 drops to double, the pass to three at the elbow, one dashed line), then the finish',
                 [{'ids': [c['big'], c['runner'], c['middle'], c['shooter']], 't0': K[0][1], 't1': b.make}], floor=fl,
                 calm=[self.calm([c['big'], c['runner'], c['middle'], c['shooter'], c['wing']], stop, go + 0.2, 0.5)], look='tactical',
                 allow=['line', 'angle', 'flight', 'replay', 'contact', 'speed'], again='the replay, marked REPLAY')

    # ---- 7 the question over the camera of the first picture: real speed into the hook, the film loops
    def end(self):
        c, d = self.c, self.d('end')
        K = self.TK['end']
        cam = [{'at': 0.0, 'rig': dict(self.first_rig), 'ease': 'linear'}, {'at': round(d, 4), 'rig': dict(self.first_rig), 'ease': 'linear'}]
        self.add('end', K, cam, 'socialV21', 'hero', 'the camera of the first picture: five comes across and seals, the question stays on screen, the last frame runs into the first',
                 [{'ids': [c['big'], c['runner']], 't0': K[-1][1] - 0.6, 't1': K[-1][1]}], allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'],
                 again='the loop: the seconds just before the open, under its camera')

    # ---- words over the picture
    def layers(self):
        t, s, S = self.t, self.say, self.S
        Ti = S['titles']
        H = lambda lines, t0, t1, auto, at=None, plate=False: {'type': 'headline', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'at': at or [0.0] * len(lines), 'plate': plate, 'auto': auto}}
        A = lambda **k: {'prefer': 'top', 'align': ['left', 'center'], 'min_dur': 0.6, **k}
        fin = self.film('finish', self.M['finish.release'])
        L = [H(Ti['shooter'], s('Put') - 0.1, s('Put', 'post.') + 0.08, A(size=72, min=50)),
             H(Ti['size'], s('Five') - 0.1, s('Five', 'sealed.'), A(size=72, min=50)),
             H(Ti['feed'], max(t('finish') + 0.03, s('Feed') - 0.25), fin - 0.12, A(size=72, min=50)),
             {'type': 'replay', 't0': round(t('replay') + 0.1, 3), 't1': round(t('end') - 0.1, 3), 'args': {'label': 'REPLAY', 'speed': False}},      # no x0.0 while the decision frame is held
             H(Ti['question'], t('end') + 0.1, t('last'), A(size=80, min=54, min_dur=1.6, align=['center', 'left'], fallback={'lines': Ti['question'], 'size': 60, 'min': 46}))]
        L.append({'type': 'mark', 't0': round(t('end') + S.get('end', {}).get('mark_at', 0.6), 3), 't1': round(t('last'), 3), 'args': S.get('end', {}).get('mark_args', {})})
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
        self.hook(), self.setup(), self.read(), self.rim(), self.finish(), self.replay(), self.end()
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cut['last'], (got, self.cut['last'])
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'comp': self.S['id'], 'safeRight': 0.15, 'shots': self.shots, 'cuts': [], 'layers': [] if self.clean else self.layers()}

    def check(self):
        out, b, c, M, s = [], self.b, self.c, self.M, self.say
        last = None
        for k in CLOCKED:                                                            # ONE play clock: never back, never a jump over a cut
            K = self.shots[self.at[k]]['time']
            if last is not None and abs(K[0][1] - last) > 1e-3:
                out.append(f'{k}: play time jumps from {last:.3f} to {K[0][1]:.3f} over the cut')
            if any(y1 < y0 - 1e-6 for (_, y0), (_, y1) in zip(K, K[1:])):
                out.append(f'{k}: play time runs backwards')
            last = K[-1][1]
        if abs(self.film('setup', M['entry.catch']) - s('catches')) > 0.15:
            out.append(f"setup: the wing catch ({self.film('setup', M['entry.catch']):.2f} s) is not on \"catches\" ({s('catches'):.2f} s)")
        K = self.shots[self.at['setup']]['time']
        p = play_at(K, s('clears') - self.t('setup'))
        v = math.dist(b.at(c['left'], p)[:2], b.at(c['left'], p + 0.1)[:2]) / 0.1
        if v < 1.0:
            out.append(f'setup: two is not moving on "clears" ({v:.2f} m/s)')
        K = self.shots[self.at['read']]['time']
        stop = self.t('read') + next(x for (x, y), (_, y1) in zip(K, K[1:]) if y1 - y < 0.01)
        if abs(stop - s('stays')) > 0.15:
            out.append(f'read: the picture does not stop on "stays" ({stop:.2f} vs {s("stays"):.2f} s)')
        if abs(self.film('finish', M['feed.release']) - s('Feed')) > 0.1:
            out.append(f"finish: the feed does not leave on \"Feed\" ({self.film('finish', M['feed.release']):.2f} vs {s('Feed'):.2f} s)")
        if abs(self.film('finish', M['finish.release']) - s('finish')) > 0.15:
            out.append(f"finish: the shot does not leave on \"finish\" ({self.film('finish', M['finish.release']):.2f} vs {s('finish'):.2f} s)")
        if self.film('finish', b.make) > s('Feed', 'arrives.'):
            out.append('finish: the ball goes in after "arrives"')
        if clip_at(self.shots[self.at['finish']]['time'], b.make) > self.d('finish') - 0.3:
            out.append('finish: the shot ends before the net has moved')
        if clip_at(self.shots[self.at['replay']]['time'], b.make) > self.d('replay') - 0.2:
            out.append('replay: the make is not seen')
        hk = self.shots[self.at['hook']]['time']
        if hk[-1][1] >= min(M['finish.release'], M.get('turn.jump', 99.0)) - 0.02:
            out.append('hook: it shows the outcome (the brief: cut before it)')
        for kk in ORDER[:-1]:                                                          # the speed of the RENDERER's curve (monotone cubic through the keys), 120 samples a second
            K = self.shots[self.at[kk]]['time']
            holds = [(x0, x1) for (x0, y0), (x1, y1) in zip(K, K[1:]) if y1 - y0 < 0.01]
            n, d = int(self.d(kk) * 120), self.d(kk)
            fast = slow = 0.0
            for i in range(n):
                c0, c1 = i / 120, (i + 1) / 120
                v = (play_at(K, c1) - play_at(K, c0)) * 120
                if v > 1.15:                                                          # the ramp of clock() out of a freeze peaks at ~1.11 x for a few frames
                    fast = max(fast, v)
                if 0.02 < v < 0.25 and not any(a - 0.5 <= c0 <= z + 0.2 for a, z in holds):     # easing into / out of a freeze is not slow motion
                    slow = min(slow or 9.0, v)
            if fast:
                out.append(f'{kk}: time runs up to {fast:.2f} x faster than real')
            if slow:
                out.append(f'{kk}: slow motion down to {slow:.2f} x (under 0.25 x) outside a freeze')
        e, h = self.shots[self.at['end']], self.shots[self.at['hook']]
        if abs(e['time'][-1][1] - h['time'][0][1]) > 1e-3 or e['camera'][-1]['rig'] != h['camera'][0]['rig'] or e['style'] != h['style']:
            out.append('end: the last picture does not run into the first (loop)')
        if self.words[0]['start'] > 0.12:
            out.append(f"the first word starts at {self.words[0]['start']:.2f} s (brief: within 0.12 s)")
        q = next(x for x in self.layers() if x['type'] == 'headline' and x['args']['lines'] == self.S['titles']['question'])
        if q['t1'] - q['t0'] < 1.6:
            out.append('the question is on screen less than 1.6 s')
        tt = [x for x in self.layers() if x['type'] == 'headline'][:3]
        if any(p['t1'] > q_['t0'] for p, q_ in zip(tt, tt[1:])):
            out.append('the three titles overlap')
        n = self.cut['last'] / FPS
        if not 21.0 <= n <= 27.0:
            out.append(f'length {n:.2f} s outside 21-27 s')
        for p, q_ in zip(self.cues, self.cues[1:]):
            if q_['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q_['t0']:.1f} s")
        for q_ in self.cues:
            lines = q_['text'].split('\n')
            if len(lines) > 2 or any(not 3 <= len(x.split()) <= 6 for x in lines) or max(map(len, lines)) > 32:
                out.append(f"subtitle outside two lines of 3-6 words / 32 characters: {q_['text']!r}")
        for sh in self.shots:
            if max(y for _, y in sh['time']) > b.play['duration'] + 1e-6:
                out.append(f"{sh['cam']['beat']}: play time beyond the end of the play")
        return out

    def facts(self):
        """what may be said as a number: measured on the drawn bodies"""
        b, c, M = self.b, self.c, self.M
        dist = lambda i, j, t: round(math.dist(b.at(i, t)[:2], b.at(j, t)[:2]), 2)
        return {'X5_to_shooter_at_feed_release_m': dist(c['middle'], c['shooter'], M['feed.release']),
                'X5_to_five_at_feed_catch_m': dist(c['middle'], c['big'], M['feed.catch']),
                'X4_to_five_at_feed_release_m': dist(c['runner'], c['big'], M['feed.release']),
                'X2_to_five_at_shot_release_m': dist(c['lwing'], c['big'], M['finish.release']),
                'five_catch_to_rim_m': round(math.dist(b.at(c['big'], M['feed.catch'])[:2], T.HOOP[:2]), 2),
                'heights_m': {k: v for k, v in (b.play.get('bodies') or {}).items()}}

    def timeline(self):
        return [{'shot': s['cam']['beat'], 'film': [round(self.t(s['cam']['beat']), 2), round(self.t(s['cam']['beat']) + s['duration'], 2)], 'play': [s['time'][0][1], s['time'][-1][1]],
                 'clock': 'shotClock' in s} for s in self.shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/zb17.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--mix')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays')
    a = ap.parse_args()
    RD.FIRST = a.plays
    S, words = load(a.story)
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
