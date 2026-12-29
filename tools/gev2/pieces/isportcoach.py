#!/usr/bin/env python3
"""E2A SPORTS x iSPORTCOACH, BASKETBALL 3D EDUCATIONAL STUDIO, PROTOTYPE 001 "EL ARTE DE CREAR VENTAJAS" (owner brief 28 Dec 2026). Private collaboration
prototype, not a commission. One action, three teaching experiences: PARTIDO 3D -> ANALISIS TACTICO -> TECNIFICACION INDIVIDUAL -> REGRESO AL PARTIDO.

    python3 tools/gev2/pieces/isportcoach.py tools/gev2/pieces/stories/isportcoach-001.json --anim DIR --out edit.json [--plan plan.json] [--landscape]

The 3D picture only (layers = []): titles, subtitles, labels and the closing card are drawn by isportcoach_overlay.py from --plan, in the client's typography
(Barlow Condensed 800 + Inter), and laid over the plate by ffmpeg. The house is the client's: spec.brand = 'isportcoach' + styles iscMatch / iscTactical /
iscTraining (template/src/gev2/brandTheme.ts, styles.ts): orange attack, petrol defence, the client's logo on the floor, LED, boards and banners.

SHOTS (every border is a word of the voice, from the story's words file)
  hook      cinematic, low and slow: the possession starts in a full house (the title)
  setup     elevated broadcast camera: return pass, the big leaves the corner and screens; the screen hits on the verb
  roll      the key picture: off the screen, the short roll catch (on "recibe"), the baseline cut drawn as it is said; camera cranes up at the end
  tactic    WORLD SHIFT 1 (house -> analysis): the same frozen camera, the tactical court spreads out of the ball; then from above: the help commits to the ball,
            the drop big must protect the rim, the cutter's free floor. The question DETENER EL BALON O PROTEGER EL ARO
  enter     WORLD SHIFT 2 (analysis -> training zone): the play stands still, the camera comes down to the roller, the client's training zone grows out of his feet
            and everybody else disappears with the arena: same body, same kit, same pose
  t1/t2/t3  technique of the roller, slow: RECIBE (side camera: the catch in balance), ORIENTA (feet close: the pivot foot in an orange ring, chest arrow),
            DECIDE (front camera: the pass leaves before the help arrives). Legal footwork measured on the bodies (zero step, 1-2, pivot, pass before the pivot
            foot lands again: ball/validate.py says LEGAL)
  back      WORLD SHIFT 3 (training zone -> game): the house grows back out of the roller, the pass flies, the cutter scores, one uncut shot
  replay    cinematic replay of pass and finish, marked
  close     the camera over the client's logo in the centre circle; the card
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = 30
ALL = RD.ALL
CAST = {'ball': 'O1', 'wing': 'O2', 'screener': 'O5', 'cutter': 'O3', 'corner': 'O4', 'on_ball': 'X1', 'big': 'X5', 'helper': 'X3'}
BRAND = 'isportcoach'
ORANGE, PETROL, WHITE = '#FF7A1A', '#4FC3E8', '#FFFFFF'
#: free part of the picture (left, right, top, bottom): titles above, subtitles below
SAFE = (0.05, 0.05, 0.2, 0.27)
#: the landscape course version: other aspect, other free part (titles left above, subtitles below)
LAND = {'asp': 16 / 9, 'safe': (0.05, 0.05, 0.16, 0.2)}
#: the football of the world shift: radius (m) of the new world over the share of the shift; it leaves the player slowly, then takes the room
WAVE = [(0.0, 0.0), (0.12, 0.5), (0.32, 1.6), (0.52, 3.8), (0.72, 8.5), (0.88, 16.0), (1.0, 40.0)]


def norm(word):
    """a word without its punctuation and case: the STT and the script do not always agree on commas"""
    return re.sub(r'[^\w]', '', word).lower()


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


class Film:
    def __init__(self, S, anim, words, landscape=False):
        self.S, self.words, self.land = S, words, landscape
        if landscape:
            T.fit.__defaults__ = T.fit.__defaults__[:-1] + (LAND['asp'],)
        self.safe = LAND['safe'] if landscape else SAFE
        self.b = RD.Branch(S['play'], anim)
        self.c = {**CAST, **S.get('cast', {})}
        self.M = self.b.M
        self.shots, self.cuts, self.at, self.plan = [], [], {}, {'labels': [], 'titles': [], 'marks': []}
        self.t = 0.0
        self.t0s = {}

    # ---------------------------------------------------------------- helpers
    def _say(self, first, last=None, a=0.0):
        w, f = self.words, [norm(x) for x in first.split()]
        i = next((i for i, x in enumerate(w) if x['start'] >= a and norm(x['word']) == f[0] and (len(f) == 1 or (i + 1 < len(w) and norm(w[i + 1]['word']) == f[1]))), None)
        if i is None:
            raise SystemExit(f'the voice does not say "{first}" after second {a}')
        return w[i]['start'] if last is None else next(x['end'] for x in w[i:] if norm(x['word']) == norm(last))

    def body(self, ids, times, rim=False, ball=False):
        return self.b.crowd(ids, times, rim=rim, ball=ball)

    def fit(self, P, yaw, pitch, fov, safe=None, rest=0.2):
        return T.fit(P, yaw, pitch, fov, safe or self.safe, rest=rest)

    def pos(self, i, t):
        return [round(float(x), 3) for x in self.b.at(i, t)[:2]]

    def ring(self, ids, state, a, z, i=0.25, o=0.25):
        return {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [round(a, 3), round(z, 3)], 'in': i, 'out': o}

    def calm(self, players, a, z, k=0.55):
        return {'clip': [round(a, 3), round(z, 3)], 'players': players, 'k': k, 'in': 0.5, 'out': 0.5}

    def add(self, name, t1, K, cam, style, why, ess=(), hide=(), front=None, overlap=0, **more):
        """a shot from film second self.t to t1 (film seconds); K = [[clip s, play s]]; overlap = frames the shot lasts longer (its next shot starts that much earlier: a transition)"""
        d = round(t1 - self.t, 4)
        s = {'anim': f'gev2/anim/{self.b.name}.anim.json', 'play': self.b.play, 'intel': self.b.intel, 'style': style, 'brand': self.S.get('brand', BRAND), 'fps': FPS,
             'overrides': json.loads(json.dumps(self.S.get('overrides', {'arena': {'people': 1}}))), 'shotClock': self.b.play.get('shotClock', 14), 'duration': round(d + overlap / FPS, 4),
             'time': [[round(x, 4), round(y, 4)] for x, y in K], 'camera': cam,
             'cam': {'role': more.pop('role', 'tactical'), 'beat': name, 'why': why, 'essential': list(ess), **({'allow': more.pop('allow')} if 'allow' in more else {})}, **more}
        s['players'] = {pid: {'num': str(n)} for pid, n in self.S['numbers'].items()}
        for h in hide:
            s['players'][h] = {'hide': True}
        if front:
            s['front'] = front
        if self.S.get('tier'):
            s['tier'] = self.S['tier']
        self.at[name] = len(self.shots)
        self.t0s[name] = self.t
        self.shots.append(s)
        s['_t0'] = self.t
        self.t = t1
        return s

    def shift(self, after, frames):
        self.cuts.append({'after': after, 'type': 'worldShift', 'frames': int(frames)})

    def front(self, pid, t, n):
        at = self.pos(pid, t)
        return {'at': [round(float(at[0]), 3), round(float(at[1]), 3)], 'r': [[round(q * n / FPS, 3), r] for q, r in WAVE]}

    @staticmethod
    def slice(keys, a, b):
        """camera keys of film-relative seconds a..b, restarted at 0"""
        out = [dict(k, at=round(k['at'] - a, 4)) for k in keys if a - 1e-6 <= k['at'] <= b + 1e-6]
        return out

    def label(self, t0, t1, text, sub=None, at='top', tone='orange'):
        self.plan['labels'].append({'t0': round(t0, 3), 't1': round(t1, 3), 'text': text, **({'sub': sub} if sub else {}), 'at': at, 'tone': tone})

    def title(self, kind, t0, t1, **a):
        self.plan['titles'].append({'kind': kind, 't0': round(t0, 3), 't1': round(t1, 3), **a})

    # ---------------------------------------------------------------- the film
    def edit(self):
        S, b, c, M, s = self.S, self.b, self.c, self.M, self._say
        hit = M['contact.pnr']
        catch, rel, xcatch = M['feed.catch'], M['extra.release'], M['extra.catch']
        F = S.get('freeze', 5.62)                                            # the analysis stands here (the help on the ball, 15 still in the drop)
        P1 = S.get('pivot_release', 6.125)                                   # the frozen pass: the ball has just left the roller's hands
        six = [c['ball'], c['screener'], c['cutter'], c['on_ball'], c['big'], c['helper']]

        # ---- borders (film seconds) from the voice
        t_setup = s('El bloqueo') - 0.25
        t_roll = s('El bloqueador') - 0.35
        t_tac = s('Ahora,') - 0.2
        t_enter = s('Pero') - 0.25
        t_t1 = s('Recibe', a=t_enter) - 0.15
        t_t2 = s('utiliza') - 0.1
        t_t3 = s('encuentra') - 0.1
        t_back = s('Un bloqueo') - 0.35
        t_replay = s('Así') + S.get('replay_late', 0.3)
        end_voice = s('Así', 'colectiva.')
        t_close = end_voice + 0.45
        t_end = t_close + S.get('close', 5.0)

        # ---- 1 HOOK: the house, low and slow; the possession starts (entry pass, return pass)
        p_set0 = max(1.80, hit - (s('obliga') - t_setup) * 1.0)               # setup never faster than real time
        a = S['cams']['hook']
        d = t_setup
        K = [[0, 0.0], [d, p_set0]]
        need = [(0, {'ids': [c['ball'], c['wing'], c['screener'], c['on_ball']], 'ball': True, 'rim': False, 'safe': (0.08, 0.08, 0.34, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, a['yaw'][0]), (d, a['yaw'][1])], [(0, a['pitch'][0]), (d, a['pitch'][1])], [(0, a['fov'])], look=0.6, calm=0.7)
        self.add('hook', t_setup, K, cam, 'iscMatch', 'the house and the possession, low and slow: whose arena it is, who has the ball', [{'ids': [c['ball'], c['wing']], 't0': 0, 't1': p_set0}],
                 role='hero', allow=['flight', 'line', 'angle', 'speed', 'replay', 'contact'])
        self.title('hook', 0.35, t_setup - 0.15)

        # ---- 2 SETUP: elevated broadcast camera; the screen hits on "obliga"
        d = t_roll - t_setup
        hw = s('obliga') - t_setup
        p_roll0 = S.get('roll_from', 4.30)
        K = [[0, p_set0], [hw, hit], [d, p_roll0]]
        m = S['cams']['main']
        MAIN = self.fit(self.body(ALL, [p_set0, 2.6, 3.3, hit, p_roll0], rim=True), m[0], m[1], m[2], rest=0.12)
        NEAR = self.fit(self.body(six, [hit, M['use.shoulder'], p_roll0], rim=True), m[0] + 3, m[1] + 2, m[2], rest=0.14)
        cc = lambda t: clip_at(K, t)
        fl = [{'painter': 'route', 'args': {'id': c['screener'], 'from': max(M['pnr.start'], p_set0), 'to': M['pnr.set'], 'color': ORANGE}, 'clip': [round(max(0.0, cc(max(M['pnr.start'], p_set0)) + 0.05), 3), round(cc(hit) + 0.1, 3)], 'in': 0.3, 'out': 0.25},
              {'painter': 'screenImpact', 'args': {'screener': c['screener'], 'defender': c['on_ball'], 't': hit, 'held': 0.6}, 'clip': [round(cc(hit) - 0.02, 3), round(d, 3)], 'in': 0.05, 'out': 0.2}]
        self.add('setup', t_roll, K, T.moves(MAIN, [(max(0.2, cc(M['pnr.set']) - 0.6), d, NEAR)], d, push=0.004), 'iscMatch',
                 'ten men under the broadcast camera: the return pass, the big leaves the corner through the lane and screens the ball defender', [{'ids': ALL, 't0': p_set0, 't1': p_roll0}],
                 floor=fl, allow=['line', 'angle', 'flight', 'replay', 'speed'])

        # ---- 3 ROLL: the key picture; the catch on "recibe", the cut drawn as it is said; at the end the camera cranes up (shift 1 starts on that camera)
        n1 = S.get('shift1_frames', 30)
        d = t_tac - t_roll
        ck = s('recibe') + 0.06 - t_roll
        p_hold = F                                                            # after the catch the play goes on slowly to the decision, then stands
        hold0 = min(d - S.get('crane', 1.1) - 0.3, ck + (F - catch) / S.get('after_catch', 0.32))
        K = [[0, p_roll0], [ck, catch], [hold0, p_hold], [d + n1 / FPS, p_hold + 0.004]]
        k = S['cams']['key']
        KEY = self.fit(self.body(six, [p_roll0, catch, p_hold], rim=True), k[0], k[1], k[2], rest=0.08)
        TOP = self.fit(self.body([c['screener'], c['cutter'], c['helper'], c['big'], c['ball']], [p_hold, F, rel], rim=True), S['cams']['top'][0], S['cams']['top'][1], S['cams']['top'][2],
                       (0.06, 0.06, 0.24, 0.27), rest=0.3)
        up0 = d - S.get('crane', 1.1)
        cam_roll = T.moves(KEY, [(up0, d + n1 / FPS, TOP)], d + n1 / FPS, push=0.002)
        fl = [{'painter': 'ghostRoute', 'args': {'id': c['screener'], 'from': p_roll0, 'to': catch, 'color': ORANGE, 'k': 0.9}, 'clip': [0.15, round(ck + 0.25, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'ghostRoute', 'args': {'id': c['cutter'], 'from': p_hold, 'to': xcatch, 'color': ORANGE, 'k': 0.9}, 'clip': [round(s('corta') - t_roll - 0.15, 3), round(up0 + 0.2, 3)], 'in': 0.3, 'out': 0.25}]
        self.add('roll', t_tac, K, cam_roll, 'iscMatch', 'the key picture: off the screen, the short roll catch, the baseline cut drawn while it is said; then the camera rises over the play',
                 [{'ids': [c['ball'], c['screener'], c['cutter'], c['helper'], c['big']], 't0': p_roll0, 't1': p_hold}], floor=fl, overlap=n1,
                 calm=[self.calm([c['ball'], c['screener'], c['cutter'], c['helper'], c['big'], c['on_ball']], 0.2, d, 0.5)], allow=['line', 'angle', 'flight', 'replay', 'speed'])
        self.shift(self.at['roll'], n1)
        self.plan['marks'].append({'t': round(t_tac, 3), 'what': 'shift house->analysis'})

        # ---- 4 TACTIC: from above, the play runs on a little and stops on the decision
        d = t_enter - t_tac
        n2 = S.get('shift2_frames', 75)
        q0 = s('decisión:') - t_tac
        mv2 = S.get('moving_shift', {}).get('enter', 0.0)                    # V002 opt-in: the play runs on (this rate) through the world shift
        K = [[0, F + 0.004], [d + n2 / FPS, F + 0.006]] if not mv2 else [[0, F + 0.004], [d, F + 0.006], [d + n2 / FPS, round(F + 0.006 + mv2 * n2 / FPS, 4)]]
        TOP2 = self.fit(self.body([c['screener'], c['cutter'], c['helper'], c['big']], [F, rel], rim=True) + [[-1.9, 1.45, 0], [self.pos(c['screener'], F)[0] + 1.6, self.pos(c['screener'], F)[1], 0]],
                        S['cams']['top'][0], S['cams']['top'][1] - 4, S['cams']['top'][2], (0.06, 0.06, 0.26, 0.28), rest=0.3)
        side = S['cams']['side']
        SIDE = self.fit(self.body([c['screener']], [F], ball=True), side[0], side[1], side[2], (0.25, 0.25, 0.3, 0.24), rest=0.35)
        down0 = d - S.get('descend', 0.6)
        cam_tac = T.moves(TOP, [(0.0, 1.4, TOP2), (down0, d + n2 / FPS, SIDE)], d + n2 / FPS, push=0.0)
        bw, rw = s('detener') - t_tac, s('proteger') - t_tac
        ballw = [round(self.pos(c['screener'], F)[0] + 1.7, 2), round(self.pos(c['screener'], F)[1] + 0.1, 2)]
        rimw = [-2.0, 1.2]
        t_q1 = rw + S.get('question_hold', 1.3)                             # the question leaves, the answer comes: the free floor and the extra pass
        fl = [{'painter': 'helpCommit', 'args': {'d': c['helper'], 'man': c['cutter'], 't0': round(M['tag'] - 0.1, 3), 't1': F}, 'clip': [0.35, round(q0 - 0.05, 3)], 'in': 0.3, 'out': 0.2},
              {'painter': 'floorWord', 'args': {'at': ballw, 'text': 'BALÓN', 'size': 0.6, 'color': PETROL}, 'clip': [round(bw, 3), round(rw - 0.05, 3)], 'in': 0.2, 'out': 0.2},
              {'painter': 'floorWord', 'args': {'at': rimw, 'text': 'ARO', 'size': 0.6, 'color': PETROL}, 'clip': [round(rw, 3), round(t_q1, 3)], 'in': 0.2, 'out': 0.25},
              {'painter': 'room', 'args': {'id': c['cutter'], 'ring': True, 'max': 2.4}, 'clip': [round(t_q1 + 0.1, 3), round(down0, 3)], 'in': 0.3, 'out': 0.3},
              {'painter': 'pass', 'args': {'a': c['screener'], 'b': self.pos(c['cutter'], xcatch), 'color': WHITE, 'width': 0.05, 'dash': [0.26, 0.2], 'draw': 0.4}, 'clip': [round(t_q1 + 0.5, 3), round(down0, 3)], 'in': 0.2, 'out': 0.25}]
        n1f = n1 / FPS
        self.add('tactic', t_enter, K, self.slice(cam_roll, d_prev := (t_tac - t_roll), d_prev + n1f) + [dict(k, at=round(k['at'] + n1f, 4)) for k in cam_tac[1:]], 'iscTactical',
                 'the analysis: the tactical court spreads out of the ball under the same camera, then from above: the help on the ball, the big between cutter and rim, the free floor of the cutter, the extra pass',
                 [{'ids': [c['screener'], c['helper'], c['cutter'], c['big']], 't0': p_hold, 't1': F}], floor=[dict(g, clip=[g['clip'][0] + n1f, g['clip'][1] + n1f]) for g in fl],
                 front=self.front(c['screener'], p_hold, n1), overlap=n2, role='aerial', judge=False,
                 calm=[self.calm([c['screener'], c['helper'], c['cutter'], c['big']], n1f, d + n1f, 0.55)], allow=['replay', 'line', 'angle', 'flight', 'speed'],
                 again='the same play second, now the analysis')
        self.shift(self.at['tactic'], n2)
        self.title('decision', t_tac + q0 - 0.1, t_tac + t_q1)

        # ---- 5 ENTER the training zone: frozen at F, the camera comes down to the roller, the zone grows out of his feet; everybody else goes with the house
        d = t_t1 - t_enter
        n2f = n2 / FPS
        others = [i for i in ALL if i not in S.get('drill', [c['screener']])]     # V002 opt-in: the drill keeps the passer, the cutter and his defender
        t1cam = S['cams']['t1']
        T1 = self.fit(self.body([c['screener']], [5.0, catch, 5.48], ball=True), t1cam[0], t1cam[1], t1cam[2], (0.22, 0.22, 0.3, 0.26), rest=0.35)
        tail = self.slice(cam_tac, t_enter - t_tac, t_enter - t_tac + n2f)
        last = tail[-1]['rig']
        stay = T.moves(last, [(0.2, d - n2f, T1)], d - n2f, push=0.0)
        K = [[0, F], [d + n2f, F + 0.003]] if not mv2 else [[0, F + 0.006], [d, round(F + 0.006 + mv2 * d, 4)]]
        self.add('enter', t_t1, K, tail + [dict(k, at=round(k['at'] + n2f, 4)) for k in stay[1:]], 'iscTraining', 'world shift: the training zone grows out of the roller\'s feet, the arena and the other nine go with it; same body, same kit, same pose',
                 [{'ids': [c['screener']], 't0': F, 't1': F}], hide=others, front=self.front(c['screener'], F, n2), role='hero', judge=False, allow=['replay', 'line', 'angle', 'flight', 'speed', 'contact'],
                 again='the frozen moment of the analysis, in the training zone')
        self.title('tech', t_enter + n2f + 0.1, t_t1 - 0.05)

        # ---- 6 TECHNIQUE (training zone, only the roller and the ball)
        PV = {'from': 5.52, 'to': 5.9, 'end': 5.94, **S.get('pivot', {})}    # pivot-foot painter marks (both feet planted at from/to; the clip ends before the pivot lifts)
        R_foot, L_foot = self.feet_at(c['screener'], 5.52, 'R'), self.feet_at(c['screener'], 5.9, 'L')
        face = self.facing(c['screener'], 5.25, 6.2)
        tgt = self.pos(c['cutter'], xcatch)
        # t1 RECIBE, side camera: the catch in balance (0.3x)
        d = t_t2 - t_t1
        K = [[0, 5.02], [s('Recibe', a=t_enter) - t_t1 + 0.35, catch], [d, 5.50]]
        cam = T.moves(T1, [], d, push=0.006)
        self.add('t1', t_t2, K, cam, 'iscTraining', 'RECIBE: the catch on the short roll, from the side, slow: hands ready, the zero step', [{'ids': [c['screener']], 't0': 5.02, 't1': 5.50}], hide=others, role='hero', judge=False,
                 allow=['replay', 'speed', 'contact', 'line', 'angle'], again='the catch again, slow, in the training zone')
        self.label(t_t1 + 0.15, t_t2 - 0.05, 'RECIBE', 'en equilibrio')
        # t2 ORIENTA, feet close: the pivot foot (R) lands, the free foot opens the body to the cutter (0.25x)
        d = t_t3 - t_t2
        K = [[0, 5.28], [d, round(5.28 + d * S.get('feet_speed', 0.26), 4)]]
        f2 = S['cams']['t2']
        T2 = self.fit([[*R_foot, 0.0], [*L_foot, 0.0], [R_foot[0], R_foot[1], 0.7], [L_foot[0], L_foot[1], 0.7]] + self.body([c['screener']], [5.6])[:4], f2[0], f2[1], f2[2], (0.16, 0.16, 0.3, 0.28), rest=0.4)
        fl = [{'painter': 'pivotFoot', 'args': {'id': c['screener'], 'from': PV['from'], 'to': PV['to'], 'limit': 0.12}, 'clip': [round(clip_at(K, max(PV['from'], K[0][1])), 3), round(d, 3)], 'in': 0.2, 'out': 0.2},
              {'painter': 'facing', 'args': {'keys': face, 'len': 1.3, 'color': '#03465F', 'width': 0.05}, 'clip': [round(clip_at(K, 5.62), 3), round(d, 3)], 'in': 0.25, 'out': 0.2}]
        self.add('t2', t_t3, K, T.moves(T2, [], d, push=0.004), 'iscTraining', 'ORIENTA: the right foot lands and is the pivot (orange ring); the left foot steps and turns the chest to the cutter (arrow)',
                 [{'ids': [c['screener']], 't0': 5.28, 't1': K[-1][1]}], hide=others, floor=fl, role='hero', judge=False, allow=['replay', 'speed', 'contact', 'line', 'angle'], again='the footwork after the catch, close')
        self.label(t_t2 + 0.1, t_t3 - 0.05, 'ORIENTA', 'pie de pivote')
        # t3 DECIDE, front camera: the pass leaves before the help arrives; frozen on the release (shift 3 starts here)
        n3 = S.get('shift3_frames', 36)
        d = t_back - t_t3
        f3 = S['cams']['t3']
        T3 = self.fit(self.body([c['screener']], [5.85, 6.0, P1], ball=True), f3[0], f3[1], f3[2], (0.12, 0.12, 0.3, 0.27), rest=0.35)
        mv3 = S.get('moving_shift', {}).get('back', 0.0)                    # V002 opt-in: the ball flies on (this rate) while the house returns
        xr = min(d - 0.4, (P1 - 5.82) / 0.3)
        K = [[0, 5.82], [xr, P1], [d + n3 / FPS, P1 + 0.002]] if not mv3 else [[0, 5.82], [xr, P1], [d + n3 / FPS, round(P1 + mv3 * (d + n3 / FPS - xr), 4)]]
        fl = [{'painter': 'pivotFoot', 'args': {'id': c['screener'], 'from': PV['from'], 'to': PV['to'], 'limit': 0.12}, 'clip': [0.0, round(clip_at(K, PV['end']), 3)], 'in': 0.0, 'out': 0.25},
              {'painter': 'facing', 'args': {'keys': face, 'len': 1.3, 'color': '#03465F', 'width': 0.05}, 'clip': [0.0, round(clip_at(K, 6.05), 3)], 'in': 0.0, 'out': 0.25},
              {'painter': 'pass', 'args': {'a': c['screener'], 'b': tgt, 'color': '#E25E00', 'width': 0.05, 'dash': [0.26, 0.2], 'draw': 0.45}, 'clip': [round(clip_at(K, 6.0), 3), round(d + n3 / FPS, 3)], 'in': 0.2, 'out': 0.0}]
        cam3 = T.moves(T3, [], d + n3 / FPS, push=0.003)
        self.add('t3', t_back, K, cam3, 'iscTraining', 'DECIDE: the pass to the cutter leaves before the help arrives (the pivot foot may lift to pass: the ball is gone before it lands)',
                 [{'ids': [c['screener']], 't0': 5.82, 't1': P1}], hide=others, floor=fl, overlap=n3, role='hero', judge=False, allow=['replay', 'speed', 'contact', 'line', 'angle'], again='the pass, from the front')
        self.label(t_t3 + 0.1, t_back - 0.1, 'DECIDE', 'pase antes de la ayuda')
        self.shift(self.at['t3'], n3)

        # ---- 7 BACK to the game: the house grows out of the roller, the pass flies, lay-up, net; one shot
        d = t_replay - t_back
        n3f = n3 / FPS
        w = S['cams']['win']
        WIN = self.fit(self.body([c['screener'], c['cutter'], c['helper'], c['big']], [P1, xcatch, M['finish.release'], b.make], rim=True), w[0], w[1], w[2], rest=0.15)
        run0 = n3f + S.get('back_hold', 0.25)
        K = [[0, P1 + 0.002], [run0, P1 + 0.004], [d, min(P1 + 0.004 + (d - run0), b.play['duration'] - 0.05)]]
        if mv3:
            pb = round(P1 + mv3 * ((t_back - t_t3) - xr), 4)
            K = [[0, pb], [n3f, round(pb + mv3 * n3f, 4)], [d, min(round(pb + mv3 * n3f + (d - n3f), 4), b.play['duration'] - 0.05)]]
        tail3 = self.slice(cam3, t_back - t_t3, t_back - t_t3 + n3f)
        go = T.moves(tail3[-1]['rig'], [(0.0, 1.3, WIN)], d - n3f, push=0.003)
        fl = [{'painter': 'bodyRoute', 'args': {'id': c['big'], 'from': F, 'to': M['finish.release'], 'color': PETROL, 'k': 0.55, 'tail': 2.5}, 'clip': [round(run0 + 0.2, 3), round(clip_at(K, b.make), 3)], 'in': 0.2, 'out': 0.3}]
        self.add('back', t_replay, K, tail3 + [dict(k, at=round(k['at'] + n3f, 4)) for k in go[1:]], 'iscMatch', 'world shift back: the house grows out of the roller, the pass beats the rotation, lay-up, net: one uncut shot',
                 [{'ids': [c['screener'], c['cutter'], c['big']], 't0': P1, 't1': b.make}], front=self.front(c['screener'], P1, n3), floor=fl, judge=False,
                 allow=['line', 'angle', 'flight', 'replay', 'contact'], again='back in the game, from the frozen pass on')
        if clip_at(K, b.make) > d - 0.3:
            raise SystemExit(f'back: the ball goes in at clip {clip_at(K, b.make):.2f}, the shot ends at {d:.2f}')

        # ---- 8 REPLAY, cinematic, slow
        d = t_close - t_replay
        r = S['cams']['replay']
        sp = S.get('replay_speed', 0.6)
        p0 = round(max(rel - 0.2, b.make + 0.15 - d * sp), 4)                  # slow, and it always reaches the net
        K = [[0, p0], [d, min(p0 + d * sp, b.play['duration'] - 0.05)]]
        need = [(0, {'ids': [c['screener'], c['cutter'], c['big']], 'rim': True, 'ball': True, 'safe': (0.09, 0.09, 0.27, 0.29), 'rest': 0.3}),
                (clip_at(K, b.shot['t0']), {'ids': [b.finisher, c['big']], 'rim': True, 'extra': b.arc(b.shot['t0'], b.make), 'safe': (0.08, 0.08, 0.25, 0.27), 'rest': 0.3})]
        cam = follow(b, K, d, need, [(0, r['yaw'][0]), (d, r['yaw'][1])], [(0, r['pitch'][0]), (d, r['pitch'][1])], [(0, r['fov'])], look=0.25, calm=0.4)
        self.add('replay', t_close, K, cam, 'iscMatch', 'the cinematic replay of the extra pass and the finish, slow', [{'ids': [c['screener'], c['cutter']], 't0': p0, 't1': b.make}], role='hero',
                 allow=['line', 'angle', 'replay', 'flight', 'contact', 'speed'], again='the replay, marked')
        self.plan['marks'].append({'t0': round(t_replay + 0.1, 3), 't1': round(t_close - 0.2, 3), 'what': 'replay'})

        # ---- 9 CLOSE: over the client's logo in the centre circle (players at the end of the play, the house cheering)
        d = t_end - t_close
        pe = b.play['duration'] - 0.05
        cl = S['cams']['close']
        A = {'type': 'orbit', 'target': [0.0, 14.0, 0.0], 'dist': cl['dist'][0], 'pitch': cl['pitch'][0], 'yaw': cl['yaw'][0], 'fov': cl['fov']}
        Z = {'type': 'orbit', 'target': [0.0, 14.0, 0.0], 'dist': cl['dist'][1], 'pitch': cl['pitch'][1], 'yaw': cl['yaw'][1], 'fov': cl['fov']}
        self.add('close', t_end, [[0, pe], [d, pe]], T.moves(A, [(0.0, d, Z)], d, push=0.0), 'iscMatch', 'the client\'s house: the camera over the logo in the centre circle, under the card',
                 [], role='hero', judge=False, allow=['line', 'angle', 'replay', 'speed'], cube=False)
        self.title('close', t_close + 0.2, t_end)
        self.plan['worlds'] = [[0.0, 'PARTIDO 3D'], [round(t_tac + 0.5, 3), 'ANÁLISIS TÁCTICO'], [round(t_enter + n2f, 3), 'TECNIFICACIÓN'],
                               [round(t_back + n3f, 3), 'REGRESO AL PARTIDO'], [round(t_replay, 3), 'REPETICIÓN'], [round(t_close, 3), None]]
        self.end = t_end
        self.moments = {'screen': t_setup + clip_at(self.shots[self.at['setup']]['time'], hit), 'shift1': t_tac, 'question': t_tac + q0, 'shift2': t_enter,
                        'release': t_t3 + clip_at(self.shots[self.at['t3']]['time'], P1), 'shift3': t_back, 'net': t_back + clip_at(self.shots[self.at['back']]['time'], b.make),
                        'replay': t_replay, 'replay_net': t_replay + clip_at(self.shots[self.at['replay']]['time'], b.make), 'card': t_end - 2.4, 'end': t_end,
                        'catch': t_roll + clip_at(self.shots[self.at['roll']]['time'], catch), 'catch_t1': t_t1 + clip_at(self.shots[self.at['t1']]['time'], catch)}
        for x in self.shots:
            x.pop('_t0', None)
        return {'format': 'learn' if self.land else 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': self.cuts, 'layers': []}

    # ---------------------------------------------------------------- measured on the bodies
    def feet_at(self, pid, t, side):
        """floor point under the ball of a foot (side 'R' or 'L') at play second t"""
        J, f = self.b.J[pid], self.b.frame(t)
        return [round(float(x), 3) for x in (J['toejoint' + side][f][:2] + J['heel' + side][f][:2]) / 2]

    def facing(self, pid, t0, t1, step=0.05):
        """[[t, x, y, yaw]]: where the chest looks (yaw in the floor plane, radians, atan2 of the floor direction), square to the shoulders"""
        J, out = self.b.J[pid], []
        for t in np.arange(t0, t1 + 1e-6, step):
            f = self.b.frame(t)
            d = J['shR'][f][:2] - J['shL'][f][:2]
            n = np.array([-d[1], d[0]])                                      # 90 degrees from the shoulder line
            fw = J['toeL'][f][:2] + J['toeR'][f][:2] - J['heelL'][f][:2] - J['heelR'][f][:2]
            if n @ fw < 0:
                n = -n                                                      # the side the toes point to is the front
            h = J['pelvis'][f]
            out.append([round(float(t), 3), round(float(h[0]), 3), round(float(h[1]), 3), round(math.atan2(n[1], n[0]), 4)])
        return out

    def check(self):
        out, b, M = [], self.b, self.M
        for k in ('setup', 'roll', 'back'):
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if v > 1.12:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        for k in ('t1', 't2', 't3', 'replay', 'hook', 'roll', 'tactic'):
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if 0.02 < v < 0.2:
                    out.append(f'{k}: slow motion {v:.2f} x ({x0:.2f}-{x1:.2f} s)')
        return out


def load(path):
    here = os.path.dirname(os.path.abspath(path))
    s = json.load(open(path))
    w = json.load(open(os.path.join(here, s['words'])))
    w = w['words'] if isinstance(w, dict) else w
    return s, [{'word': x.get('word', x.get('text')), 'start': x['start'], 'end': x['end']} for x in w if x.get('type', 'word') == 'word']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/isc/edit.json')
    ap.add_argument('--plan', help='titles, labels and marks for isportcoach_overlay.py')
    ap.add_argument('--landscape', action='store_true', help='1920x1080 course version: same story, cameras fitted to 16:9')
    a = ap.parse_args()
    S, words = load(a.story)
    f = Film(S, a.anim, words, a.landscape)
    e = f.edit()
    bad = f.check()
    print('\n'.join('CHECK ' + x for x in bad) or 'CHECK nothing found')
    print('SHOTS', json.dumps([[s['cam']['beat'], s['style'], s['duration'], s['time'][0][1], s['time'][-1][1]] for s in e['shots']]))
    print('LENGTH', round(f.end, 2))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(e, open(a.out, 'w'))
    if a.plan:
        f.plan.update(end=round(f.end, 3), landscape=a.landscape, words=words, subs=S['subs'])
        json.dump(f.plan, open(a.plan, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
