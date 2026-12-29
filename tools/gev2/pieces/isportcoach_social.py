#!/usr/bin/env python3
"""E2A x iSPORTCOACH BASKETBALL 001, V002 SOCIAL (owner brief 29 Dec 2026): the high-retention reel. Same universe as V001, another film.

    python3 tools/gev2/pieces/isportcoach_social.py tools/gev2/pieces/stories/isportcoach-001-social-v2.json --anim DIR --out edit.json --plan plan.json

Film seconds = voice seconds (the take starts at 0.06 s: the narrator speaks on the first frame). A new picture every 1-3 s, each with a reason:
  hookA     0.0   the screen hits, low at player height, slow (the title rides on it)                "El bloqueo crea la ventaja."
  hookB     1.75  flash-forward: the extra pass and the lay-up, the net on "canasta"                  "La siguiente decisión la convierte en canasta."
  setup     4.15  broadcast camera, back to the play: return pass, screen on "obliga", then slow: the screened defender goes over, the big drops
  roll      6.75  the short roll catch on "recibe", then over the roller's shoulder: the help (X3) leaves the cutter ("lee la ayuda"); the camera rises
  tactic    9.25  WORLD SHIFT into the analysis, from above (every player of the decision in the 9:16 frame): the help closes, the cutter's floor, the pass line
  mc        11.70 MATCH CUT (E2A signature): back in the game behind the roller, slow, the camera closes on him and the client's training zone grows out of his
                  feet WHILE he moves: same body, same ball, the play goes on; the other six leave with the house
  t1/t2/t3  14.78 the three ideas DONE, with the feeder, the help and the cutter on the floor: RECIBE (the real pass arrives, knees bend, base),
                  ORIENTA (pivot foot ring, chest arrow, eyes to the play), DECIDE (over the shoulder: the pass leaves before the help, a real target)
  back      19.25 WORLD SHIFT back while the ball flies: the house returns, catch, lay-up, net on "colectiva", the crowd gets up
  close     21.75 ENTIENDE EL JUEGO / MEJORA TU JUEGO over the celebration, logo, 3.5 s; the last frame leads back to the first
The 2D layer (titles, keyword subtitles, logo, signature) is isportcoach_overlay.py --plan (plan['style'] = 'social2').
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402
from isportcoach import ALL, FPS, ORANGE, PETROL, WHITE, Film, load  # noqa: E402

WAVE_MC = [(0.0, 0.0), (0.15, 0.6), (0.35, 1.8), (0.55, 4.2), (0.75, 9.0), (0.9, 17.0), (1.0, 40.0)]


class Social(Film):
    def add(self, *a, **k):
        s = super().add(*a, **k)
        s['brand'] = self.S.get('brand', 'isportcoachV2')
        s['overrides'] = json.loads(json.dumps(self.S.get('overrides', {'arena': {'people': 1}})))
        return s

    def front_at(self, xy, n, wave=WAVE_MC):
        return {'at': [round(float(xy[0]), 3), round(float(xy[1]), 3)], 'r': [[round(q * n / FPS, 3), r] for q, r in wave]}

    def cam(self, key, ids, times, safe=None, rest=0.2, rim=False, ball=False, extra=()):
        y, p, f = self.S['cams'][key]
        return self.fit(self.body(ids, times, rim=rim, ball=ball) + list(extra), y, p, f, safe, rest=rest)

    def edit(self):
        S, b, c, M, s = self.S, self.b, self.c, self.M, self._say
        O1, O3, O5, X1, X3, X5 = c['ball'], c['cutter'], c['screener'], c['on_ball'], c['helper'], c['big']
        hit, catch, rel, xcatch, make = M['contact.pnr'], M['feed.catch'], M['extra.release'], M['extra.catch'], b.make
        F = S.get('freeze', 5.62)
        six = [O1, O5, O3, X1, X5, X3]
        drill = [O1, O5, O3, X3]                                             # who stays on the floor in the training zone
        gone = [i for i in ALL if i not in drill]
        self.plan.update(style='social2', labels=[], titles=[], marks=[])

        t_b = 1.75                                                           # hook A -> hook B (after "ventaja.")
        t_setup = s('El', a=4.0) - 0.13                                      # "El bloqueo directo"
        t_roll = s('El bloqueador') - 0.05
        t_tac = s('Si la') - 0.15
        t_mc = s('Pero') - 0.08
        t_t1 = s('recibir') - 0.04
        t_t2 = s('orientarse') - 0.03
        t_t3 = s('decidir') - 0.06
        t_back = s('ayuda.', a=18.0) + 0.2
        t_close = s('Entiende') - 0.1
        t_end = round(s('mejora', 'juego') + S.get('tail', 1.3), 3)

        # ---- HOOK A: the screen, low, slow
        d = t_b
        K = [[0, 3.45], [d, 4.20]]
        A0 = self.cam('screen', [O1, O5, X1], [3.55, 3.83, 4.05], (0.1, 0.1, 0.3, 0.3), rest=0.15)
        A1 = self.cam('screen', [O1, O5, X1], [3.75, 3.95, 4.15], (0.14, 0.14, 0.32, 0.32), rest=0.12)
        fl = [{'painter': 'screenImpact', 'args': {'screener': O5, 'defender': X1, 't': hit, 'held': 0.6}, 'clip': [round(clip_at(K, hit) - 0.02, 3), round(d, 3)], 'in': 0.05, 'out': 0.15}]
        self.add('hookA', t_b, K, T.moves(A0, [(0.0, d, A1)], d, push=0.004), 'iscMatch', 'the first frame is the screen: at player height, slow, the contact on the word "bloqueo"',
                 [{'ids': [O1, O5, X1], 't0': 3.45, 't1': 4.2}], floor=fl, role='hero', allow=['speed', 'replay', 'line', 'angle', 'contact'])
        self.title('hook', 0.12, t_setup - 0.35)

        # ---- HOOK B: flash-forward to the decision that scores
        d = t_setup - t_b
        p0 = 6.02
        sp = (make - p0) / (s('canasta.') + 0.3 - t_b)
        K = [[0, p0], [d, round(p0 + d * sp, 4)]]
        fz = S['cams']['finish']
        need = [(0, {'ids': [O5, O3, X3, X5], 'rim': True, 'ball': True, 'safe': (0.08, 0.08, 0.26, 0.3), 'rest': 0.25}),
                (clip_at(K, b.shot['t0']), {'ids': [O3, X5], 'rim': True, 'extra': b.arc(b.shot['t0'], make), 'safe': (0.08, 0.08, 0.26, 0.3), 'rest': 0.25})]
        cam = follow(b, K, d, need, [(0, fz['yaw'][0]), (d, fz['yaw'][1])], [(0, fz['pitch'][0]), (d, fz['pitch'][1])], [(0, fz['fov'])], look=0.3, calm=0.4)
        fl = [{'painter': 'pass', 'args': {'a': O5, 'b': self.pos(O3, xcatch), 'color': ORANGE, 'width': 0.05, 'dash': [0.26, 0.2], 'draw': 0.3}, 'clip': [round(clip_at(K, rel) - 0.1, 3), round(clip_at(K, xcatch) + 0.4, 3)], 'in': 0.1, 'out': 0.2}]
        self.add('hookB', t_setup, K, cam, 'iscMatch', 'flash-forward: what the screen will be worth, the extra pass and the lay-up; the net on "canasta"',
                 [{'ids': [O5, O3], 't0': p0, 't1': make}], floor=fl, role='hero', allow=['speed', 'replay', 'line', 'angle', 'flight', 'contact'], again='the end first: the hook')

        # ---- SETUP: broadcast camera; the screen on "obliga", then slow: X1 over, X5 drops
        d = t_roll - t_setup
        hw = s('obliga') - t_setup
        p_s = round(hit - hw * 1.08, 3)
        p_r = 4.47
        K = [[0, p_s], [hw, hit], [d, p_r]]
        MAIN = self.cam('main', ALL, [p_s, hit, p_r], rim=True, rest=0.12)
        NEAR = self.cam('near', [O1, O5, X1, X5, X3], [hit, M['use.shoulder'], p_r], (0.08, 0.08, 0.24, 0.3), rim=True, rest=0.14)
        fl = [{'painter': 'screenImpact', 'args': {'screener': O5, 'defender': X1, 't': hit, 'held': 0.5}, 'clip': [round(hw - 0.03, 3), round(hw + 0.9, 3)], 'in': 0.05, 'out': 0.2},
              {'painter': 'bodyRoute', 'args': {'id': X5, 'from': hit, 'to': p_r, 'color': PETROL, 'k': 0.6, 'tail': 2.0}, 'clip': [round(hw + 0.4, 3), round(d, 3)], 'in': 0.25, 'out': 0.15}]
        self.add('setup', t_roll, K, T.moves(MAIN, [(max(0.3, hw - 0.2), hw + 0.9, NEAR)], d, push=0.003), 'iscMatch',
                 'back to the play under the broadcast camera; on "obliga" the screen hits; slow: the defender of the ball goes over, the big drops (petrol)',
                 [{'ids': ALL, 't0': p_s, 't1': p_r}], floor=fl, allow=['line', 'angle', 'flight', 'replay', 'speed'], again='the screen again, now the whole play')

        # ---- ROLL: catch on "recibe", then over the roller's shoulder: the help leaves the cutter; the camera rises (shift 1)
        n1 = S.get('shift1_frames', 0)                                        # hard cut on the crane (three transitions in 10 s are too many)
        d = t_tac - t_roll
        ck = s('recibe') + 0.04 - t_roll
        hold0 = d - 0.55
        K = [[0, p_r], [ck, catch], [hold0, F], [d + n1 / FPS, F + 0.003]]
        KEY = self.cam('key', [O1, O5, X5, X3, O3], [p_r, catch], (0.08, 0.08, 0.24, 0.3), rim=True, rest=0.1)
        SH = self.cam('shoulder', [O5, X3, O3], [catch + 0.1, F], (0.08, 0.08, 0.25, 0.3), rest=0.14)
        TOP = self.top(F)
        cam_roll = T.moves(KEY, [(ck + 0.15, ck + 0.85, SH)], d + n1 / FPS, push=0.002)
        fl = [{'painter': 'ghostRoute', 'args': {'id': O5, 'from': p_r, 'to': catch, 'color': ORANGE, 'k': 0.9}, 'clip': [0.05, round(ck + 0.2, 3)], 'in': 0.2, 'out': 0.2},
              {'painter': 'helpCommit', 'args': {'d': X3, 'man': O3, 't0': round(M['tag'] - 0.1, 3), 't1': F}, 'clip': [round(s('lee') - t_roll - 0.1, 3), round(d + n1 / FPS, 3)], 'in': 0.25, 'out': 0.1}]
        self.add('roll', t_tac, K, cam_roll, 'iscMatch', 'the short roll catch on "recibe", then over his shoulder the help leaving the cutter ("lee la ayuda"); the camera rises over the play',
                 [{'ids': [O5, X3, O3], 't0': p_r, 't1': F}], floor=fl, overlap=n1, calm=[self.calm([O1, O5, O3, X3, X5, X1], 0.2, d, 0.5)], allow=['line', 'angle', 'flight', 'replay', 'speed'])
        if n1:
            self.shift(self.at['roll'], n1)

        # ---- TACTIC: from above; the help closes on "se cierra", the cutter's floor and the pass line on "aparece el pase"
        d = t_mc - t_tac
        n1f = n1 / FPS
        K = [[0, F + 0.003], [d + n1f, F + 0.005]]
        cz = s('cierra,') - t_tac
        ap = s('aparece') - t_tac
        fl = [{'painter': 'helpCommit', 'args': {'d': X3, 'man': O3, 't0': round(M['tag'] - 0.1, 3), 't1': F}, 'clip': [0.0, round(ap - 0.05, 3)], 'in': 0.0, 'out': 0.2},
              {'painter': 'room', 'args': {'id': O3, 'ring': True, 'max': 2.4}, 'clip': [round(ap - 0.1, 3), round(d + n1f, 3)], 'in': 0.25, 'out': 0.1},
              {'painter': 'pass', 'args': {'a': O5, 'b': self.pos(O3, xcatch), 'color': WHITE, 'width': 0.055, 'dash': [0.26, 0.2], 'draw': 0.35}, 'clip': [round(ap + 0.05, 3), round(d + n1f, 3)], 'in': 0.15, 'out': 0.1}]
        tail = self.slice(cam_roll, t_tac - t_roll, t_tac - t_roll + n1f) if n1 else [dict(cam_roll[-1], at=0.0)]
        stay = T.moves(TOP, [(0.0, d, self.top(F, tight=True))], d, push=0.0)
        self.add('tactic', t_mc, K, (tail + [dict(k, at=round(k['at'] + n1f, 4)) for k in stay[1:]]) if n1 else stay, 'iscTactical',
                 'the analysis from above, every player of the decision in the vertical frame: the help closes on the roller, the cutter is free behind it, the pass line',
                 [{'ids': [O5, X3, O3, X5], 't0': F, 't1': F}], floor=[dict(g, clip=[g['clip'][0] + n1f, g['clip'][1] + n1f]) for g in fl], front=self.front(O5, F, n1) if n1 else None,
                 role='aerial', judge=False, allow=['replay', 'line', 'angle', 'flight', 'speed'], again='the same play second, the analysis')
        self.plan['marks'].append({'t': round(cz + t_tac, 3), 'what': 'help closes'})

        # ---- MATCH CUT: in the game behind the roller, slow; the training zone grows out of his feet while he moves (two shots, one camera, one clock)
        n2 = S.get('mc_frames', 45)
        n2f = n2 / FPS
        t_x = t_mc + S.get('mc_start', 0.85)                                   # the training zone starts to grow here
        p_a, p_b = 3.95, 4.97
        r = (p_b - p_a) / (t_t1 - t_mc)
        dur = t_t1 - t_mc
        C0 = self.cam('mc', [O5, O1, X5], [3.95, 4.3], (0.12, 0.12, 0.28, 0.3), rest=0.2)
        C1 = self.cam('mc2', [O5], [4.6, 4.97], (0.2, 0.2, 0.3, 0.28), ball=True, rest=0.3)
        mc_cam = T.moves(C0, [(0.2, dur, C1)], dur, push=0.0)
        dA = t_x - t_mc
        KA = [[0, p_a], [dA + n2f, round(p_a + (dA + n2f) * r, 4)]]
        self.add('mc', t_x, KA, self.slice(mc_cam, 0, dA + n2f), 'iscMatch', 'match cut, game side: behind the roller, slow, the camera closes on him',
                 [{'ids': [O5], 't0': p_a, 't1': KA[-1][1]}], overlap=n2, role='hero', judge=False, allow=['speed', 'replay', 'line', 'angle', 'contact'], again='the roll again, from behind: the match cut')
        self.shift(self.at['mc'], n2)
        dB = t_t1 - t_x
        KB = [[0, round(p_a + dA * r, 4)], [dB, p_b]]
        self.add('mc2', t_t1, KB, self.slice(mc_cam, dA, dur), 'iscTraining', 'match cut, training side: the zone grew out of his feet while he moved; feeder, help and cutter stay, the rest went with the house',
                 [{'ids': [O5], 't0': KB[0][1], 't1': p_b}], hide=gone, front=self.front(O5, KB[0][1], n2), role='hero', judge=False, allow=['speed', 'replay', 'line', 'angle', 'contact'], again='the roll again, the match cut into the training zone')
        self.title('tech', t_mc + 0.15, t_t1 - 0.1)

        # ---- t1 RECIBE: the real pass arrives (feeder in the picture), knees bend, base
        d = t_t2 - t_t1
        K = [[0, p_b], [d, 5.36]]
        T1 = self.cam('t1', [O5], [5.0, catch, 5.36], (0.16, 0.16, 0.3, 0.27), ball=True, rest=0.3)
        self.add('t1', t_t2, K, T.moves(T1, [], d, push=0.006), 'iscTraining', 'RECIBE: the feed arrives, the catch with bent knees and a wide base, side on',
                 [{'ids': [O5], 't0': p_b, 't1': 5.36}], hide=gone, role='hero', judge=False, allow=['replay', 'speed', 'contact', 'line', 'angle'], again='the catch, slow, in the training zone')
        self.label(t_t1, t_t2 - 0.03, 'RECIBE', None)

        # ---- t2 ORIENTA: pivot foot (measured: the one planted from the catch to after the pass), chest arrow, eyes to the play
        d = t_t3 - t_t2
        K = [[0, 5.36], [d, 5.95]]
        piv0, piv1 = S.get('pivot', [5.2, 6.2])
        face = self.facing(O5, 5.3, 6.3)
        T2 = self.cam('t2', [O5], [5.4, 5.8], (0.16, 0.16, 0.3, 0.28), rest=0.35)
        fl = [{'painter': 'pivotFoot', 'args': {'id': O5, 'from': piv0, 'to': piv1, 'limit': 0.12}, 'clip': [0.0, round(d, 3)], 'in': 0.2, 'out': 0.0},
              {'painter': 'facing', 'args': {'keys': face, 'len': 1.3, 'color': '#03465F', 'width': 0.05}, 'clip': [0.25, round(d, 3)], 'in': 0.25, 'out': 0.0}]
        self.add('t2', t_t3, K, T.moves(T2, [], d, push=0.004), 'iscTraining', 'ORIENTA: the pivot foot stays (orange ring), the free foot turns the chest to the play (arrow), the eyes find the cutter',
                 [{'ids': [O5], 't0': 5.36, 't1': 5.95}], hide=gone, floor=fl, role='hero', judge=False, allow=['replay', 'speed', 'contact', 'line', 'angle'], again='the footwork, close')
        self.label(t_t2, t_t3 - 0.03, 'ORIENTA', None)

        # ---- t3 DECIDE: over the roller's shoulder, the pass leaves before the help arrives, to a real target (shift back starts on the flight)
        n3 = S.get('shift3_frames', 12)
        n3f = n3 / FPS
        d = t_back - t_t3
        r3 = (6.70 - 5.95) / d
        K = [[0, 5.95], [d + n3f, round(5.95 + (d + n3f) * r3, 4)]]
        T3 = self.cam('t3', [O5, X3, O3], [6.0, rel, xcatch], (0.08, 0.08, 0.26, 0.3), ball=True, rest=0.15)
        fl = [{'painter': 'pivotFoot', 'args': {'id': O5, 'from': piv0, 'to': piv1, 'limit': 0.12}, 'clip': [0.0, round(clip_at(K, rel + 0.05), 3)], 'in': 0.0, 'out': 0.2},
              {'painter': 'pass', 'args': {'a': O5, 'b': self.pos(O3, xcatch), 'color': ORANGE, 'width': 0.055, 'dash': [0.26, 0.2], 'draw': 0.35}, 'clip': [round(clip_at(K, rel) - 0.25, 3), round(d + n3f, 3)], 'in': 0.15, 'out': 0.0}]
        cam3 = T.moves(T3, [], d + n3f, push=0.003)
        self.add('t3', t_back, K, cam3, 'iscTraining', 'DECIDE: over his shoulder the help comes, the pass leaves first and reaches the cutter',
                 [{'ids': [O5, O3, X3], 't0': 5.95, 't1': K[-1][1]}], hide=gone, floor=fl, overlap=n3, role='hero', judge=False, allow=['replay', 'speed', 'contact', 'line', 'angle'], again='the pass, over the shoulder')
        self.label(t_t3, t_back - 0.05, 'DECIDE', None)
        self.shift(self.at['t3'], n3)

        # ---- BACK: the house returns while the ball flies; lay-up, net on "colectiva"
        d = t_close - t_back
        pb = round(5.95 + (t_back - t_t3) * r3, 4)
        r4 = (make - pb) / max(0.5, (s('colectiva.') + 0.15 - t_back))
        KK = [[0, pb], [n3f, round(pb + n3f * r3, 4)], [d, round(min(pb + n3f * r3 + (d - n3f) * r4, b.play['duration'] - 0.05), 4)]]
        WIN = self.cam('win', [O5, O3, X5, X3], [xcatch, M['finish.release'], make], rim=True, rest=0.15)
        tail3 = self.slice(cam3, t_back - t_t3, t_back - t_t3 + n3f)
        go = T.moves(tail3[-1]['rig'], [(0.0, 1.2, WIN)], d - n3f, push=0.003)
        self.add('back', t_close, KK, tail3 + [dict(k, at=round(k['at'] + n3f, 4)) for k in go[1:]], 'iscMatch', 'world shift back while the ball flies: catch, lay-up, net, the crowd gets up',
                 [{'ids': [O3, X5], 't0': pb, 't1': make}], front=self.front(O5, pb, n3), judge=False, allow=['line', 'angle', 'flight', 'replay', 'contact', 'speed'], again='back in the game')
        if clip_at(KK, make) > d - 0.15:
            raise SystemExit(f'back: the ball goes in at {clip_at(KK, make):.2f}, the shot ends at {d:.2f}')

        # ---- CLOSE: the celebration from above, rising to the whole court (the first picture of the loop is a screen at the top of the key)
        d = t_end - t_close
        pe0 = KK[-1][1]
        pe = b.play['duration'] - 0.05
        cl = S['cams']['close']
        A = {'type': 'orbit', 'target': [0.0, 3.0, 0.0], 'dist': cl['dist'][0], 'pitch': cl['pitch'][0], 'yaw': cl['yaw'][0], 'fov': cl['fov']}
        Z = {'type': 'orbit', 'target': [0.0, 4.2, 0.0], 'dist': cl['dist'][1], 'pitch': cl['pitch'][1], 'yaw': cl['yaw'][1], 'fov': cl['fov']}
        self.add('close', t_end, [[0, pe0], [min(d, 1.2), min(pe, pe0 + 0.5)], [d, pe]], T.moves(A, [(0.0, d, Z)], d, push=0.0), 'iscMatch',
                 'the celebration, the camera rises over the whole court under the closing line', [], role='hero', judge=False, allow=['line', 'angle', 'replay', 'speed'])
        self.title('close', t_close, t_end)
        self.plan['worlds'] = [[0.0, 'PARTIDO'], [round(t_tac + n1f, 3), 'ANÁLISIS'], [round(t_x + n2f * 0.6, 3), 'TECNIFICACIÓN'], [round(t_back + n3f * 0.6, 3), 'PARTIDO'], [round(t_close, 3), None]]
        self.end = t_end
        self.moments = {'screen_a': clip_at(self.shots[0]['time'], hit), 'net_b': t_b + clip_at(self.shots[1]['time'], make), 'screen': t_setup + hw, 'catch': t_roll + ck,
                        'shift1': t_tac, 'mc': t_x, 'catch_t1': t_t1 + clip_at(self.shots[self.at['t1']]['time'], catch), 'release': t_t3 + clip_at(self.shots[self.at['t3']]['time'], rel),
                        'shift3': t_back, 'net': t_back + clip_at(KK, make), 'close': t_close, 'end': t_end}
        for x in self.shots:
            x.pop('_t0', None)
        return {'format': 'reel', 'fps': FPS, 'id': S['id'], 'shots': self.shots, 'cuts': self.cuts, 'layers': []}

    def top(self, t, tight=False):
        """from above, basket up: every player of the decision (ball, roller, help, cutter, the drop big) and the rim inside the 9:16 frame"""
        c = self.c
        ids = [c['ball'], c['screener'], c['cutter'], c['helper'], c['big']]
        P = self.body(ids, [t, self.M['extra.catch']], rim=True) + [[1.6, 1.7, 0], [-1.9, 1.3, 0]]
        y, p, f = self.S['cams']['top']
        return self.fit(P, y, p + (0 if not tight else -3), f - (0 if not tight else 2), (0.07, 0.07, 0.2, 0.28), rest=0.25)

    def check(self):
        out = []
        for k in ('hookB', 'setup', 'roll', 'back'):
            K = self.shots[self.at[k]]['time']
            for (x0, y0), (x1, y1) in zip(K, K[1:]):
                v = (y1 - y0) / max(1e-6, x1 - x0)
                if v > 1.15:
                    out.append(f'{k}: time runs {v:.2f} x faster than real ({x0:.2f}-{x1:.2f} s)')
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/isc2/edit.json')
    ap.add_argument('--plan')
    a = ap.parse_args()
    S, words = load(a.story)
    f = Social(S, a.anim, words)
    e = f.edit()
    print('\n'.join('CHECK ' + x for x in f.check()) or 'CHECK nothing found')
    print('SHOTS', json.dumps([[s['cam']['beat'], s['style'], s['duration'], s['time'][0][1], s['time'][-1][1]] for s in e['shots']]))
    print('MOMENTS', json.dumps({k: round(v, 2) for k, v in f.moments.items()}))
    print('LENGTH', round(f.end, 2))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(e, open(a.out, 'w'))
    if a.plan:
        f.plan.update(end=round(f.end, 3), landscape=False, words=words, subs=S['subs'], moments=f.moments)
        json.dump(f.plan, open(a.plan, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
