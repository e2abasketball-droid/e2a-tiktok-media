#!/usr/bin/env python3
"""E2A Graphics Engine V2.1, MOTION AND BALL TEST: 35 s a coach can judge. Dribble, movement, changes of direction, defence, pass, catch, shot, dunk: long takes, real speed, low clean cameras.
No voice, no arrows: one small label at the top left and, where it says something, ONE number with its unit.

    python3 tools/gev2/pieces/motion21.py --out /tmp/gev2/w5/mot21/edit.json          # GEV2_ANIM = folder of the bodies (default /tmp/gev2/w5/anim); 10 s, no browser, no lock
    ... --figures 78                                                                  # + contact sheet with simple figures (<out>.fig.jpg)
    ... --sheet [--every 15] --serve <bundle>                                         # + real frames at half size (<out>.jpg), one hold of the lock

It prints the shot list with its numbers, the camera check, the continuity check and the lint of the edit. Everything comes out of the files again when the bodies are rebuilt: seconds from the marks
of the play (or from the drawn ball), cameras from the presets of `gev2-cam.mts` (who has to be in the picture, never a coordinate), every number from the baked bodies (`Bodies` below), and every
label leaves its corner before a face, the ball or the basket comes there (`quiet`). No number is typed by hand: when it gets worse, the film shows the worse number.

The pitch of every camera keeps the lettered LED ribbon of the hall (over the heads of the crowd) out of the corner of the label.
Music cine-10, 126 beats a minute, played from its first second: its hits fall on the beats 16, 32, 48 and 64. All cuts sit on beats; the ball falls through the net on 32, the dunk goes in on 64.

| #  | beats   | play              | speed | what a coach looks at                                        | camera                              | number                                        |
|----|---------|-------------------|-------|--------------------------------------------------------------|-------------------------------------|-----------------------------------------------|
| 1  | 0-4     | lab, standing     | 1.0   | hand, ball, floor, knees, eyes; the defender lives           | low, in front of the two            | seconds from bounce to bounce                 |
| 2  | 4-8     | the same, goes on | 0.3   | the ball lands, comes up, the palm takes it and pushes       | hand, ball and feet, a metre away   | bend of the wrist with the hand on the ball   |
| 3  | 8-16    | lab, walk, run    | 1.0   | walk becomes run, steps, trunk, ball beside the hip          | runs with him, on the side of the ball | his top speed                              |
| 4  | 16-22   | lab, stop, shield | 1.0   | he brakes, turns, body between ball and man                  | eye height, from half court         | nearest the hand of the defender ever comes to the ball |
| 5  | 22-26   | lab, crossovers   | 1.0   | three changes of hand, low, weight from foot to foot         | low, from the baseline              | changes and seconds                           |
| 6  | 26-33   | lab, drive, shot  | 1.0   | first step, gather with two feet, jump, one-hand release, net | low, from half court: man and basket | height of the jump                           |
| 7  | 33-41   | iso-b             | 1.0   | defender: stance, answer to the feint, slide, beaten hip     | court level, both bodies apart      | distance to his man until the crossover       |
| 8  | 41-48   | rotation-b        | 1.0   | the helper steps in, the pass goes over him, catch, close-out | along the pass                     | helper to the ball at the pass                |
| 9  | 48-54   | rotation-b        | 1.0   | extra pass, catch, shot, a late man, net                     | above the shoulder of the shooter   | nearest defender at the release               |
| 10 | 54-58.5 | spain-dunk-b      | 1.0   | the big man runs, stops, stands; the defender hits him       | near, the two bodies                | seconds of contact                            |
| 11 | 58.5-66 | spain-dunk-b      | 1.0   | roll, lob, catch, take-off, dunk, landing                    | low, beside him, the ring comes in  | height of the jump of the dunk                |
| 12 | 66-71   | spain-dunk-b      | 0.3   | REPLAY: hands, ring, net, he lets go                         | from the floor beside the basket    | -                                             |
| 13 | 71-74   | closing card      |       |                                                              |                                     |                                               |
"""
import argparse
import json
import math
import os
import pathlib
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parents[3]
BODIES = '/tmp/gev2/w5/anim'                                 # default folder of the baked bodies; GEV2_ANIM chooses another one
sys.path[:0] = [str(R / 'tools/gev2'), str(R / 'tools')]
import numpy as np  # noqa: E402

from anim import Anim  # noqa: E402
from gev2.ball.common import R as BALL  # noqa: E402   radius of the ball (m)
from gev2.ball.common import hands  # noqa: E402
from gev2.ball.states import expand  # noqa: E402
from gev2.pieces.common import PLAYS, node, seen, write  # noqa: E402

FPS, BPM = 30, 126
BEAT = 60 / BPM
MUSIC = 'music/cinematic/cine-10.mp3'
STYLE = 'socialV21'
SLOW = 0.3
SIZE = 66                                                   # Anton: its capitals are 0.859 em tall = 56.7 px
RING = (0.0, 1.575, 3.05)
LAB, ISO, ROT, DUNK = 'gev2-lab-ball', 'gev2-iso-b', 'gev2-rotation-b', 'gev2-spain-dunk-b'
cut = lambda beat: round(beat * BEAT * FPS)  # noqa: E731   frame of the film on which a beat falls


def where(pid):
    """file with the baked bodies of a play: first folder of GEV2_ANIM (several with ':') that has it"""
    files = [pathlib.Path(d) / f'{pid}.anim.json' for d in os.environ.get('GEV2_ANIM', BODIES).split(':')]
    return next((f for f in files if f.exists()), files[0])


class Bodies:
    """one play with its baked bodies: marks, events of the drawn ball and every figure the film shows, measured on the skeleton that is drawn (metres, seconds, play space)"""

    def __init__(self, pid):
        self.id, self.play = pid, json.loads((PLAYS / f'{pid}.json').read_text())
        self.A = Anim.load(str(where(pid)))
        self.J = {w: self.A.joints(w) for w in self.A.players}
        self.fps, self.marks, self.X = self.A.fps, self.play['marks'], np.asarray(self.A.ball.pos)
        ball = self.A.extra.get('ball') or {}
        self.events, self.touch = ball.get('events', []), expand(ball.get('touch') or [[0, '']], self.A.n)
        self.hands = {w: hands(self.A, w) for w in self.A.players}

    def i(self, t):
        return max(0, min(self.A.n - 1, int(round(t * self.fps))))

    def touch_man(self, f):
        """who has a hand on the ball in frame f of the play (None: nobody)"""
        return min(self.hands, key=lambda w: min(float(np.linalg.norm(H.palm[f] - self.X[f])) for H in self.hands[w].values())) if self.touch[f] else None

    def span(self, a, b):
        return slice(self.i(a), self.i(b) + 1)

    def when(self, kind, after=-1.0, who=None):
        """play second of an event of the DRAWN ball (bounce, release, catch, make)"""
        return next((e['t'] for e in self.events if e['k'] == kind and e['t'] > after and (who is None or e.get('who') == who)), None)

    def bounces(self, a, b):
        return [e['t'] for e in self.events if e['k'] == 'bounce' and a <= e['t'] <= b]

    # ---------------------------------------------------------------- figures
    def rhythm(self, a, b):
        """mean seconds from bounce to bounce"""
        q = self.bounces(a, b)
        return (q[-1] - q[0]) / (len(q) - 1)

    def wrist(self, who, a, b):
        """largest angle between forearm and hand (degrees) while that hand is on the ball"""
        s, out = self.span(a, b), [0.0]
        for h, H in self.hands[who].items():
            u, v = (H.wr - H.el)[s], H.ax[s]
            c = (u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1)
            out += [x for x, t in zip(np.degrees(np.arccos(np.clip(c, -1, 1))), self.touch[s]) if h in (t or '')]
        return max(out)

    def speed(self, who, a, b):
        """highest speed of the pelvis on the floor (m/s), mean of a quarter of a second"""
        p = self.J[who]['pelvis'][:, :2]
        w = max(1, int(round(0.25 * self.fps)))
        return max(float(np.linalg.norm(p[k + w] - p[k]) / w * self.fps) for k in range(self.i(a), self.i(b) - w))

    def hand_to_ball(self, who, a, b):
        """how near a hand of this man comes to the SURFACE of the ball (m)"""
        s = self.span(a, b)
        return min(float((np.linalg.norm(H.palm[s] - self.X[s], axis=1) - BALL).min()) for H in self.hands[who].values())

    def gap(self, p, q, a, b):
        """distance between two pelvises on the floor, median (m)"""
        s = self.span(a, b)
        return float(np.median(np.linalg.norm(self.J[p]['pelvis'][s, :2] - self.J[q]['pelvis'][s, :2], axis=1)))

    def to_ball(self, who, t):
        return float(np.linalg.norm(self.J[who]['pelvis'][self.i(t), :2] - self.X[self.i(t), :2]))

    def nearest(self, who, t):
        """nearest opponent of this man (id, metres between the pelvises) at one moment"""
        k, team = self.i(t), self.A.players[who].team
        d = {x: float(np.linalg.norm(self.J[x]['pelvis'][k, :2] - self.J[who]['pelvis'][k, :2])) for x in self.J if self.A.players[x].team != team}
        x = min(d, key=d.get)
        return x, d[x]

    def jump(self, who, a, b):
        """metres between the floor and the LOWER foot at the highest moment, over what the same sole shows while it stands"""
        J = self.J[who]
        low = np.min([J[k + h][:, 2] for h in 'LR' for k in ('toe', 'heel')], axis=0)
        return float(low[self.span(a, b)].max() - np.percentile(low[self.span(a - 1.0, a)], 10))

    def contact(self, p, q, a, b, near=0.02):
        """seconds in which the drawn bodies touch: skin to skin of trunk, upper arm and thigh (capsules) under `near` metres"""
        cap = [('pelvis', 'chest', 0.15), ('shL', 'elL', 0.05), ('shR', 'elR', 0.05), ('hipL', 'knL', 0.08), ('hipR', 'knR', 0.08), ('shL', 'shR', 0.10)]
        s = self.span(a, b)
        n = np.zeros(s.stop - s.start, bool)
        for a0, a1, ra in cap:
            for b0, b1, rb in cap:
                P, Q = self.J[p], self.J[q]
                n |= seg_seg(P[a0][s], P[a1][s], Q[b0][s], Q[b1][s]) - ra * self.A.players[p].sc / 0.95 - rb * self.A.players[q].sc / 0.95 < near
        return float(n.sum() / self.fps)


def seg_seg(a0, a1, b0, b1, n=9):
    """distance between two segments per frame, sampled (a few millimetres are enough here)"""
    u = np.linspace(0, 1, n)[:, None, None]
    A, B = a0 + (a1 - a0) * u, b0 + (b1 - b0) * u
    return np.min(np.linalg.norm(A[:, None] - B[None], axis=-1), axis=(0, 1))


def plan(P):
    """the shot list: every second from a mark or from the drawn ball, every figure from the bodies"""
    lab, iso, rot, dunk = (P[k] for k in (LAB, ISO, ROT, DUNK))
    m, I, r, d = lab.marks, iso.marks, rot.marks, dunk.marks
    made, slam = lab.when('make') or m['shot.make'], dunk.when('make') or d['finish.make']      # the drawn ball first, the plan of the play if it has no such event
    a1 = m['WALK'] - 0.45                                      # the standing dribble ends here, slow motion goes on from the same moment
    run = lambda n: n * BEAT  # noqa: E731
    a2 = a1 + SLOW * run(4)
    a3 = a2 + run(8)
    a5 = made - run(6)                                         # the ball falls through the net on beat 32
    k4 = 0.5 * (r['kick.catch'] + r['extra.release'])          # he has the ball in both hands: nothing in the air at this cut
    s0 = slam - run(10)                                        # the dunk goes in on beat 64
    h, w = rot.nearest('O3', r['shot.release'])
    cross = [b for b in lab.bounces(m['CROSSOVER'], m['DRIVE']) if any(abs(b - c) < 0.08 for c in lab.play['ball'][0]['cross'])]
    jump = lab.jump('O1', m['shot.release'] - 0.3, m['shot.release'] + 0.5)
    S = []

    def shot(name, play, beats, t0, preset, params, label, figure='', speed=1.0, focus=None, why='', **more):
        S.append({'name': name, 'play': play, 'beats': beats, 't0': round(t0, 4), 'speed': speed, 'preset': preset, 'params': params, 'label': label, 'figure': figure, 'focus': focus, 'why': why, **more})
    shot('standing', LAB, (0, 4), a1 - run(4), 'socialLow', {'ids': ['O1', 'X1'], 'yaw': [118, 158], 'pitch': [84, 84.5]}, 'Dribble', f'bounce {lab.rhythm(0, a1 + 0.2):.2f} s', focus='O1', why='hand, ball, floor, eyes')
    shot('palm', LAB, (4, 8), a1, 'socialDribble', {'ids': ['O1']}, 'Hand on ball', f"wrist {lab.wrist('O1', a1, a2):.0f}°", speed=SLOW, focus='ball', why='the ball lands, the palm takes it')
    shot('run', LAB, (8, 16), a2, 'socialTrack', {'ids': ['O1'], 'yaw': [-102, -98]}, 'Walk, then run', f"top speed {lab.speed('O1', a2, a3):.1f} m/s", focus='O1', why='steps, trunk, ball in front of the hip')
    shot('shield', LAB, (16, 22), a3, 'socialLow', {'ids': ['O1', 'X1'], 'yaw': [4, 28], 'pitch': [82.5, 83.2], 'goal': 0.36, 'max': 0.44}, 'Protect the ball', f"never closer than {lab.hand_to_ball('X1', a3, a3 + run(6)):.1f} m", focus='O1', why='he brakes, his body stands between ball and man')
    shot('hands', LAB, (22, 26), a5 - run(4), 'socialLow', {'ids': ['O1', 'X1'], 'yaw': [-150, -120], 'pitch': [92, 93]}, 'Crossover', f'{len(cross)} in {cross[-1] - cross[0]:.1f} s' if len(cross) > 1 else '', focus='O1', why='low ball, weight from foot to foot')
    shot('drive', LAB, (26, 33), a5, 'socialRim', {'ids': ['O1'], 'key': made, 'yaw': [-30, -14], 'pitch': [91, 92], 'goal': 0.4, 'max': 0.5, 'drift': 0, 'safe': {'t': 0.08, 'b': 0.2, 'l': 0.06, 'r': 0.1}}, 'Drive, shot', f'jump {100 * jump:.0f} cm', focus='O1', why='first step, gather, jump, one hand, net')
    shot('duel', ISO, (33, 41), I['size.start'], 'socialLow', {'ids': ['O2', 'X2'], 'yaw': [-60, -30], 'pitch': [83.5, 84]}, 'On-ball defence', f"{iso.gap('O2', 'X2', I['size.start'], I['CROSSOVER']):.1f} m from his man", focus='O2', why='stance, answer to the feint, slide', until=I['CROSSOVER'], after=False)
    shot('help', ROT, (41, 48), k4 - run(7), 'alongPass', {'key': r['KICK'], 'yaw': [60, 66], 'pitch': [75, 77], 'fov': [28], 'safe': {'t': 0.22, 'b': 0.13}}, 'Help, pass, catch', f"helper {rot.to_ball('X4', r['KICK']):.1f} m away", why='he steps in, the pass goes over him, the next one runs', after=False)
    shot('open', ROT, (48, 54), k4, 'socialShoulder', {'ids': ['O3'], 'yaw': [-18, -6], 'pitch': [76, 76.8], 'goal': 0.36}, 'Late close-out', f'{w:.1f} m of space', focus='O3', why='extra pass, catch, shot, net')
    shot('screen', DUNK, (54, 58.5), s0, 'screenDetail', {'ids': ['O5', 'X1', 'O1'], 'key': d['contact.pnr'], 'yaw': [84, 104], 'pitch': [79, 80]}, 'Screen', f"contact {dunk.contact('O5', 'X1', d['BALL_SCREEN'], d['BACK_SCREEN']):.1f} s", focus='O5', why='he runs, stops and stands; the defender hits him', after=False)
    shot('dunk', DUNK, (58.5, 66), s0 + run(4.5), 'socialRim', {'ids': ['O5'], 'key': slam, 'yaw': [-52, -48], 'drift': -6, 'pitch': [91, 92]}, 'Dunk', f"jump {100 * dunk.jump('O5', d['finish.takeoff'], d['finish.hang']):.0f} cm", focus='O5', why='roll, catch in the air, take-off, dunk, landing')
    shot('ring', DUNK, (66, 71), slam - 0.24, 'under', {'ids': ['O5'], 'key': slam, 'yaw': [104, 116], 'pitch': [92, 97], 'goal': 0.48, 'safe': {'t': 0.12, 'b': 0.12, 'l': 0.3, 'r': 0.02}}, '', speed=SLOW, focus='O5', why='hands, ring, net, he lets go', replay=True)
    return S


def build(P=None):
    """the edit with presets instead of cameras (`common.write` solves them)"""
    P = P or {k: Bodies(k) for k in (LAB, ISO, ROT, DUNK)}
    S, shots, layers = plan(P), [], []
    for s in S:
        f0, f1 = cut(s['beats'][0]), cut(s['beats'][1])
        sec, a, b = (f1 - f0) / FPS, f0 / FPS, f1 / FPS
        t1 = min(s['t0'] + sec * s['speed'], P[s['play']].play['duration'] - 0.02)
        shots.append({'anim': f"gev2/anim/{s['play']}.anim.json", 'play': f"{PLAYS}/{s['play']}.json", 'style': STYLE, 'fps': FPS, 'shotClock': 18, 'duration': round(sec, 4), 'time': [[0, s['t0']], [round(sec, 4), round(t1, 4)]],
                      'preset': s['preset'], 'params': {**s['params'], **({'after': False} if s.get('after') is False or s.get('replay') else {})}, 'cam': {'beat': s['name'], 'why': s['why'], 'allow': ['line', 'contact', 'angle']},
                      **({'focus': [{'at': 0, 'on': s['focus'], 'aperture': 0.045, 'range': 5}]} if s['focus'] else {})})
        end = b - 0.06 if s.get('until') is None else min(b - 0.06, a + (s['until'] - s['t0']) / s['speed'])      # `until`: the figure is measured up to here
        if s.get('replay'):
            layers.append({'type': 'replay', 't0': round(a + 0.03, 3), 't1': round(b - 0.32, 3), 'args': {'text': 'REPLAY'}})
        else:
            layers.append({'type': 'hook', 't0': round(a + 0.03, 3), 't1': round(end, 3), 'args': {'lines': [x for x in (s['label'], s['figure']) if x], 'size': SIZE, 'accent': 1, 'scrim': 0}})
    c0, c1 = cut(71), cut(74)
    shots.append({'anim': f'gev2/anim/{DUNK}.anim.json', 'duration': round((c1 - c0) / FPS, 4), 'still': 'navy', 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 12, 'pitch': 60, 'yaw': 0, 'fov': 40}}]})
    layers.append({'type': 'closing', 't0': round(c0 / FPS - 0.3, 3), 'args': {'line': 'Motion and ball test', 'pace': 2.0, 'cover': 0.6, 'logoAt': -0.6}})
    return {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': 'motion21', 'shots': shots, 'cuts': [], 'layers': layers, 'audio': [{'src': MUSIC, 'from': 0, 'fadeIn': 0.03, 'fadeOut': 0.8}]}, S


WIDE = {'I': 0.245, ' ': 0.21, '.': 0.21, ',': 0.21, ':': 0.21, "'": 0.18, '!': 0.23, '1': 0.33, 'J': 0.33, 'M': 0.63, 'W': 0.71, '&': 0.52, '-': 0.29, 'E': 0.36, 'F': 0.35, 'L': 0.35, 'T': 0.39}   # as in template/src/gev2/edit/titles.tsx
wide = lambda text: sum(WIDE.get(c, 0.47) for c in text.upper())  # noqa: E731   length of an Anton line in em


def box(layer):
    """where a label stands: left, top, right, bottom as shares of the picture"""
    if layer['type'] == 'replay':
        return 0.06, 0.12, (72 + 62 + 20 + (wide('REPLAY') + 0.25 + wide('x0.3')) * SIZE) / 1080 + 0.01, 0.17
    n = layer['args']['lines']
    return 0.06, 0.12, (72 + max(map(wide, n)) * SIZE) / 1080 + 0.01, (290 + 68 * len(n)) / 1920


def touched(E, i, layer, body):
    """frames of shot i (0, 1, 2 ..) and what lies under the box of its label then: a face, the ball, the basket, a hand of the man with the ball"""
    s, (x0, y0, x1, y1), out = E['shots'][i], box(layer), {}
    ring = [(x, 1.2, z) for x in (-0.9, 0.9) for z in (2.9, 3.95)] + [(RING[0] + 0.225 * math.cos(q), RING[1] + 0.225 * math.sin(q), z) for q in np.linspace(0, 2 * math.pi, 9)[:-1] for z in (RING[2], RING[2] - 0.4)]
    for k, key in enumerate(s['camera']):
        t = s['time'][0][1] + (s['time'][1][1] - s['time'][0][1]) * min(1.0, key['at'] / s['duration'])
        f = body.i(t)
        things = [('ball', body.X[f], BALL)] + [('basket', q, 0.02) for q in ring] + [(f'face {w}', J['head'][f], 0.13) for w, J in body.J.items()]
        things += [(f'hand {w}', H.palm[f], 0.08) for w, Hs in body.hands.items() if w == body.touch_man(f) for H in Hs.values()]
        for name, q, r in things:
            a, b = seen(key['rig'], q), seen(key['rig'], (q[0], q[1], q[2] + r))
            if a is None or b is None or name.startswith('face') and math.dist(a, b) < 0.008:      # a face in the far background is no face
                continue
            ry = math.dist(a, b)
            if x0 < a[0] + ry * 16 / 9 and a[0] - ry * 16 / 9 < x1 and y0 < a[1] + ry and a[1] - ry < y1:
                out.setdefault(k, name)
    return out


def quiet(E, S, P):
    """every label leaves before a face, the ball or the basket comes to its corner: the longest clear piece of its shot, or the first one that is long enough to be read. Says what it did"""
    said, clip = [], 0.0
    for i, s in enumerate(S):
        L = next(x for x in E['layers'] if x['type'] in ('hook', 'replay') and clip - 1e-6 <= x['t0'] < clip + E['shots'][i]['duration'])
        bad, a, b = touched(E, i, L, P[s['play']]), round((L['t0'] - clip) * FPS), round((L['t1'] - clip) * FPS)
        need = max(0.9, 0.45 + 0.055 * (len(' '.join(L['args'].get('lines', ['REPLAY'])))))
        free, k = [], a
        while k <= b:
            e = k
            while e <= b and e not in bad:
                e += 1
            free.append((k, e - 1))
            k = e + 1
        good = next((q for q in free if (q[1] - q[0]) / FPS >= need), max(free, key=lambda q: q[1] - q[0]))
        what = sorted({bad[k] for k in bad if a <= k <= b})
        if (good[1] - good[0]) / FPS < 0.6:                                             # never free long enough to be seen: no label is better than one on a face; a replay always keeps its mark
            said.append(f"label {s['name']}: {'its corner is COVERED' if L['type'] == 'replay' else 'LEFT OUT, its corner is never free'} ({', '.join(what)})")
            if L['type'] != 'replay':
                E['layers'].remove(L)
        elif good != (a, b):
            L['t0'], L['t1'] = round(clip + good[0] / FPS + (0.0 if good[0] == a else 0.1), 3), round(clip + good[1] / FPS - (0.0 if good[1] == b else 0.1), 3)
            said.append(f"label {s['name']}: {L['t1'] - L['t0']:.2f} s instead of {(b - a) / FPS:.2f} s ({', '.join(what)} comes to its corner){'' if L['t1'] - L['t0'] >= need else f', SHORT, needs {need:.2f} s'}")
        clip += E['shots'][i]['duration']
    return said


def tool(*args):
    """a node script of the template, its text and its exit code (a finding is no crash)"""
    r = subprocess.run(['node', *map(str, args)], cwd=R / 'template', capture_output=True, text=True)
    return (r.stdout + (r.stderr if r.returncode and not r.stdout else '')).rstrip()


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('--out', default='/tmp/gev2/w5/mot21/edit.json'), q.add_argument('--sheet', action='store_true'), q.add_argument('--every', type=int, default=15), q.add_argument('--serve', default='/tmp/gev2/bundle/v21')
    q.add_argument('--figures', type=int, default=0, help='contact sheet with simple figures, this many pictures')
    o = q.parse_args()
    os.environ.setdefault('GEV2_ANIM', BODIES)
    P = {k: Bodies(k) for k in (LAB, ISO, ROT, DUNK)}
    piece, S = build(P)
    out = write(piece, o.out)
    E = json.loads(out.read_text())
    said = quiet(E, S, P)
    out.write_text(json.dumps(E))
    for s in S:
        print(f"{s['beats'][0]:>5}-{s['beats'][1]:<5} {s['name']:9} {s['label']} | {s['figure']}")
    print('\n'.join(said))
    print(node('check', out).rstrip())
    print(tool('--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts', 'continuity', out))
    print(tool('scripts/gev2-export.mjs', out, out.with_suffix('.mp4'), '--lint'))
    if o.figures:
        print(node('previs', out, out.with_suffix('.fig.jpg'), o.figures, 12))
    if o.sheet:
        subprocess.run([sys.executable, str(R / 'tools/gev2/edit_frames.py'), str(out), str(out.with_suffix('.jpg')), '--every', str(o.every), '--serve', o.serve], check=True)


if __name__ == '__main__':
    main()
