#!/usr/bin/env python3
"""E2A LEARN 025 - The 1-2-2 Full-Court Press (E2AL-025). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D on the FULL FIBA court + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx, unchanged).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al025.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/press122.py).
Cameras: learn/lib/fullcourt.fc_cam (side view, the offense attacks to the RIGHT of the screen).

  python3 learn/episodes/E2AL-025/_gen-e2al025.py --voice e2al025/voice.wav --out /tmp/e2al18/props.json [--meta M.json]
"""
import argparse, json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam, FULL  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al25-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = json.load(open(os.path.join(D, 'script.json')))['chapters']
NCH = len(CHAPTERS)
TRAP = (6.15, 18.9)

# ------------------------------------------------------------------------------------------------------------ cameras
CAM_FULL = fc_cam(FULL)
CAM_BACK = fc_cam((-7.6, 7.6, 12.6, 29.2))
CAM_MID = fc_cam((-7.6, 7.6, 5.0, 26.0))
CAM_FRONT = fc_cam((-7.6, 7.6, -0.3, 19.0))


def panel(c, frac=0.31, k=1.1):
    """same shot with room for the point panel on the right: a little wider, the court slid to the LEFT of the frame
    (side camera: screen right = towards the attacked basket, y decreasing)"""
    import math as _m
    d = c['dist'] * k
    w = 2 * d * _m.tan(_m.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] - 0.5 * frac * w)
    return {**c, 'dist': r3(d), 'target': tg}


CAM_FULL_P = panel(fc_cam((-7.6, 7.6, 3.0, 29.0)))
CAM_BACK_P = panel(CAM_BACK)
CAM_MID_P = panel(CAM_MID)
CAM_FRONT_P = panel(CAM_FRONT)
CAM_ACT = fc_cam((-2.0, 7.6, 11.0, 26.6), pitch=50)
CAM_ACT_P = panel(CAM_ACT)
CAM_ALLOW = fc_cam((-4.4, 7.6, 11.0, 26.6), pitch=50, safe=(0.03, 0.03, 0.17, 0.09))   # both conceded passes + room under the header
CAM_TRAPZ = fc_cam((2.8, 7.6, 15.8, 21.6), pitch=46, safe=(0.05, 0.05, 0.14, 0.15))
CAM_CATCHZ = fc_cam((0.0, 6.8, 20.0, 28.9), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))
CAM_TRAP = CAM_ACT
CAM_LEFT = fc_cam((-7.6, 1.6, 6.0, 26.6), pitch=50)
CAM_LEFT_P = panel(CAM_LEFT)
CAM_FORM = fc_cam((-7.6, 7.6, 7.5, 29.2), pitch=56)
CAM_FORM_P = panel(CAM_FORM)
CAM_INTRO = {**CAM_FULL, 'yaw': 64, 'pitch': 40, 'dist': r3(CAM_FULL['dist'] * 0.92)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.2: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.75, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 90, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
lane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': (E(*b) if isinstance(b, tuple) else b), 'color': color, 'w': 1.4, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
protect = lambda fr, to, color=GOLD: {'type': 'protect', 'rim': True, 'rimR': 1.6, 'color': color, 'opacity': 0.28, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def links(fr, to, pairs=None, color=WHITE):
    """man-to-man links (defender -> his man), thin lanes"""
    pairs = pairs or [(f'X{i}', f'O{i}') for i in range(1, 6)]
    return [{'type': 'passLane', 'src': x, 'dst': o, 'color': color, 'w': 0.7, 'from': fr, 'to': to} for x, o in pairs]


DRIFT = {'02-first': 0, '02-second': -5, '06-pair': 4, '08-close': 4, '08-help': -5, '12-m3-bad': 4, '12-m4-bad': -4,
         '12-m5-bad': 4, '11-over': 4}   # V2: 11-over read as a freeze (259.3-263.0 s)
DRIFTED = []


def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    def WE(k, word, n=0):
        hits = [w['end'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    END = r3(words[-1]['end'] + 3.4)
    shots, learn, SPEEDS = [], [], {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...] (first anchor at t0). Playback speed is capped
        at maxv (the play lags rather than speeds up), play time is clamped to the play (freeze on the last frame).
        Overlays may carry pfrom / pto (PLAY times) instead of from / to."""
        if anchors[0][0] > t0 + 1e-6:
            anchors = [(t0, anchors[0][1])] + list(anchors)
        rm = []
        for g, p in anchors:
            g = min(max(g, t0), t1)
            p = min(max(p, 0.0), DUR[play])
            if rm:
                if g <= rm[-1][0] + 1e-3:
                    continue
                p = max(p, rm[-1][1])
                p = min(p, rm[-1][1] + maxv * (g - rm[-1][0]))
                if p <= rm[-1][1]:
                    p = rm[-1][1] + 0.0001 * (g - rm[-1][0])
            rm.append([g, p])
        if rm[-1][0] < t1 - 1e-3:
            rm.append([t1, min(DUR[play], rm[-1][1] + 0.0001)])

        def p2g(pt):
            for (a, pa), (b, pb) in zip(rm, rm[1:]):
                if pa - 1e-6 <= pt <= pb + 1e-6 and pb - pa > 1e-4:
                    return a + (b - a) * (pt - pa) / (pb - pa)
            return t0 if pt <= rm[0][1] else t1

        loc = lambda g: r3(g - t0)
        sp = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, v)
            sp.append(round(v, 2))
        SPEEDS[sid] = sp
        conv = []
        for o in ov:
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'] = loc(o['from'] if o.get('from') is not None else t0)
            o['to'] = loc(o['to'] if o.get('to') is not None else t1)
            conv.append(o)
        sc = []
        for o in scr:
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'], o['to'] = loc(o['from']), loc(o['to'])
            sc.append(o)
        cams = cams or [key(t0, CAM_ACT), key(t1, CAM_ACT)]
        if sid in DRIFT and cams[-1]['rig'].get('type') == 'orbit':
            # QC freezedetect (master v1): static wide/held shots read as a frozen frame -> slow push-in + small orbit
            r = dict(cams[-1]['rig'])
            r['dist'] = round(r['dist'] * (1.06 if sid in ('02-first', '02-second') else 0.93), 3)   # V2 (V-OUTLET-OFFSCREEN): 02-second pulls out, the inbounder stays in frame
            r['yaw'] = r['yaw'] + DRIFT[sid]
            cams = cams[:-1] + [{**cams[-1], 'rig': r}]
            DRIFTED.append(sid)
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def std(play, fr, to):
        return markers(fr, to)

    def chapter(n, t0, sub=None):
        item('chapter', t0, t0 + 2.4, n=n, total=NCH, title=CHAPTERS[n - 1]['title'].upper(), **({'sub': sub} if sub else {}))
    cut = {}
    ch = lambda n: r3(S(CHAPTERS[n - 1]['line']) - 0.6)
    MC, MB, MV, MM, MF, ML = M['core'], M['back'], M['reverse'], M['middle'], M['forward'], M['long']
    TC, TT = MC['catch'], MC['trap']             # first catch / trap set (same in every core play)
    TB, TS = MC['inbound'], MC['dribble']        # inbound release / the push dribble starts

    # =========================================================================================== CH1 INTRODUCTION
    cut['ch1'] = 0.0
    t0, t1 = 0.0, r3(S(1) - 0.3)
    clip('00-hook', t0, t1, 'core', [(0.0, 0.2), (S(0) + 0.6, 0.6), (W(0, 'deep.'), TC + 0.6), (W(0, 'control.'), TT + 0.3), (t1, TT + 1.6)],
         [key(0, CAM_INTRO), key(S(0) + 1.8, CAM_BACK), key(t1, push(CAM_ACT, 0.97))],
         std('core', t0, t1) + passes('core', 0, 2) + [ring('X1', W(0, 'One'), W(0, 'two'), GOLD, 1.0), ring('X2', W(0, 'two'), t1, WHITE, 0.95),
                                                     ring('X3', W(0, 'two'), t1, WHITE, 0.95), ring('X4', W(0, 'deep.') - 0.5, t1, GOLD, 1.0), ring('X5', W(0, 'deep.') - 0.5, t1, GOLD, 1.0)],
         [pin('X1', 'ONE ON THE BALL', W(0, 'One'), W(0, 'two'), 'gold'), pin('X4', 'TWO DEEP', W(0, 'deep.') - 0.4, W(0, 'control.'), 'gold')], maxv=0.8)
    item('intro', 0, S(0) + 1.3, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 1-2-2', 'FULL-COURT PRESS'],
         sub='Control the tempo, push the ball to the sideline, trap with support.', code='E2AL-025')
    item('caption', W(0, 'goal'), t1, text='THE GOAL: CONTROL, NOT A STEAL')
    chapter(1, t1 - 0.1)
    t0 = t1
    tm = r3(W(1, 'Unlike', 1) - 0.15)
    clip('01-1211', t0, tm, 'cmp-1211', [(t0, 0.0), (tm, 2.0)], [key(t0, CAM_FORM), key(tm, CAM_FORM)],
         std('cmp-1211', t0, tm) + [ring('X4', W(1, 'middle'), tm, WHITE, 1.0), ring('X5', W(1, 'middle'), tm, WHITE, 1.0)],
         [pin('X4', 'MIDDLE INTERCEPTOR', W(1, 'middle'), tm, 'white'), pin('X5', 'ONE SAFETY', W(1, 'middle') + 0.3, tm, 'white')], maxv=0.5)
    item('caption', t0 + 0.4, tm, text='THE 1-2-1-1 DIAMOND PRESS')
    t1 = r3(S(2) - 0.15)
    clip('01-221', tm, t1, 'cmp-221', [(tm, 0.0), (t1, 2.0)], [key(tm, CAM_FORM), key(t1, CAM_FORM)],
         std('cmp-221', tm, t1) + [ring('X1', W(1, 'only'), t1, WHITE, 1.0), ring('X2', W(1, 'only'), t1, WHITE, 1.0)],
         [pin('X1', 'TWO IN FRONT', W(1, 'only'), t1, 'white')], maxv=0.5)
    item('caption', tm + 0.2, t1, text='THE 2-2-1 FULL-COURT PRESS')
    t2 = r3(S(4) - 0.6)
    clip('01-122', t1, t2, 'set', [(t1, 0.0), (t2, 3.0)], [key(t1, CAM_FORM), key(t2, CAM_FORM)],
         std('set', t1, t2) + [ring('X4', t1, t2, GOLD, 1.0, True), ring('X5', t1, t2, GOLD, 1.0, True), protect(W(2, 'basket'), t2)],
         [pin('X4', 'SAFETY · THE BASKET', W(2, 'long'), t2, 'gold'), pin('X5', 'UP THE LINE', W(2, 'long'), t2, 'gold')], maxv=0.5)
    item('caption', t1 + 0.2, r3(S(3) - 0.2), text='THE 1-2-2 · TWO DEEP: THE LONG PASS AND THE BASKET ARE COVERED')
    item('table', r3(S(3) - 0.1), t2 + 0.3, heading='THREE FULL-COURT ZONE PRESSES', hi=[2], cols=[
        {'text': '1-2-1-1', 'at': r3(S(3))}, {'text': '2-2-1', 'at': r3(S(3) + 0.15)}, {'text': '1-2-2', 'at': r3(S(3) + 0.3)}],
        rows=[{'label': 'In front', 'at': r3(S(3) + 0.4), 'cells': ['1', '2', '1']},
              {'label': 'The middle', 'at': r3(S(3) + 0.6), 'cells': ['D4 interceptor', 'Weak front-liner drops', 'Weak wing drops']},
              {'label': 'Deep', 'at': r3(S(3) + 0.8), 'cells': ['1 safety', '1 safety', '2: up the line + safety']},
              {'label': 'Main trap', 'at': r3(S(3) + 1.0), 'cells': ['Deep corner, first catch', 'Sideline near half court', 'Sideline, before half court']},
              {'label': 'Use it for', 'at': r3(W(3, 'slow')), 'cells': ['Early steals', 'Sideline traps', 'Tempo · 8 s · shot clock · safe turnovers']}])

    # =========================================================================================== CH2 THE FORMATION
    cut['ch2'] = ch(2)
    t0 = cut['ch2']
    chapter(2, t0, sub='Three lines')
    t1 = r3(S(5) - 0.15)
    clip('02-first', t0, t1, 'set', [(t0, 0.0), (t1, 2.0)], [key(t0, CAM_FORM_P), key(t1, CAM_FORM_P)],
         std('set', t0, t1) + [ring('X1', W(4, 'first'), t1, GOLD, 1.0, True)], [pin('X1', 'D1 · THE POINT', W(4, 'first'), t1, 'gold')], maxv=0.5)
    t2 = r3(S(6) - 0.15)
    clip('02-second', t1, t2, 'set', [(t1, 2.0), (t2, 4.0)], [key(t1, CAM_FORM_P), key(t2, CAM_FORM_P)],
         std('set', t1, t2) + [band(['X2', 'X3'], W(5, 'wings,'), t2, GOLD, 0.25), ring('X2', W(5, 'two', 1), t2, GOLD, 1.0), ring('X3', W(5, 'three.'), t2, GOLD, 1.0)],
         [pin('X2', 'D2 · LEFT WING', W(5, 'two', 1), t2, 'gold'), pin('X3', 'D3 · RIGHT WING', W(5, 'three.'), t2, 'gold')], maxv=0.5)
    t3 = r3(S(7) - 0.15)
    clip('02-back', t2, t3, 'core', [(t2, TC + 0.4), (t3, TC + 1.4)], [key(t2, CAM_FULL_P), key(t3, CAM_FULL_P)],
         std('core', t2, t3) + [band(['X4', 'X5'], W(6, 'back'), t3, GOLD, 0.25), ring('X5', W(6, 'One'), t3, GOLD, 1.0), ring('X4', W(6, 'other'), t3, GOLD, 1.0, True),
                                lane('X5', 'O5', W(6, 'One'), t3, WHITE), protect(W(6, 'protects'), t3)],
         [pin('X5', 'UP THE LINE', W(6, 'One'), t3, 'gold'), pin('X4', 'SAFETY', W(6, 'other'), t3, 'gold')], maxv=0.6)
    item('point', t0 + 2.4, t3 + 0.1, heading='Three lines', items=[
        {'text': 'First line: D1, the point', 'at': r3(W(4, 'first'))}, {'text': 'Second line: the wings, D2 + D3', 'at': r3(W(5, 'second'))},
        {'text': 'Back line: D4 + D5', 'at': r3(W(6, 'back'))}])
    t4 = r3(S(8) - 0.6)
    clip('02-jobs', t3, t4, 'core', [(t3, TS + 0.6), (W(7, 'ball,'), TT - 0.2), (t4, TT + 0.6)], [key(t3, CAM_FULL_P), key(t4, CAM_FULL_P)],
         std('core', t3, t4) + [ring('X1', W(7, 'ball,'), t4, GOLD, 1.0), ring('X3', W(7, 'ball,'), t4, GOLD, 1.0), ring('X2', W(7, 'middle,'), t4, GOLD, 1.0),
                                ring('X4', W(7, 'basket?'), t4, GOLD, 1.0, True), protect(W(7, 'basket?'), t4)],
         [pin('X2', 'THE MIDDLE', W(7, 'middle,'), t4, 'gold'), pin('X4', 'THE BASKET', W(7, 'basket?'), t4, 'gold')], maxv=0.7)
    item('point', t3 + 0.1, t4 + 0.1, heading='Every pass, three questions', items=[
        {'text': 'Who has the ball?', 'at': r3(W(7, 'ball,'))}, {'text': 'Who has the middle?', 'at': r3(W(7, 'middle,'))},
        {'text': 'Who has the basket?', 'at': r3(W(7, 'who', 2))}])

    # =========================================================================================== CH3 INITIAL POSITIONING
    cut['ch3'] = ch(3)
    t0 = cut['ch3']
    chapter(3, t0, sub='After a made basket')
    t1 = r3(S(9) - 0.15)
    clip('03-set', t0, t1, 'core', [(t0, 0.0), (t1, 0.3)], [key(t0, CAM_BACK), key(t1, CAM_BACK)], std('core', t0, t1), maxv=0.3)
    item('caption', S(8) + 0.2, t1, text='THE PRESS SETS BEFORE THE INBOUND')
    t2 = r3(S(10) - 0.15)
    clip('03-front', t1, t2, 'core', [(t1, 0.3), (t2, 0.85)], [key(t1, CAM_CATCHZ), key(t2, CAM_CATCHZ)],
         std('core', t1, t2) + [ring('X1', t1, t2, GOLD, 1.0, True), ring('X2', W(9, 'wings'), t2, GOLD, 1.0), ring('X3', W(9, 'wings'), t2, GOLD, 1.0),
                                ftext('FREE-THROW LINE EXTENDED', 0.0, 22.6, W(9, 'free-throw'), t2, 0.55, GOLD)],
         [pin('X1', 'IN FRONT · SHADED TO THE MIDDLE', W(9, 'stands'), W(9, 'wings'), 'gold'), pin('X3', 'INSIDE THE RECEIVER', W(9, 'inside'), t2, 'gold')], maxv=0.2)
    t3 = r3(S(11) - 0.15)
    clip('03-back', t2, t3, 'core', [(t2, 0.85), (t3, 1.0)], [key(t2, CAM_FULL), key(t3, CAM_FULL)],
         std('core', t2, t3) + [ring('X5', W(10, 'five'), t3, GOLD, 1.0), ring('X4', W(10, 'four'), t3, GOLD, 1.0, True), ring('O5', W(10, 'deepest'), t3, WHITE, 0.95)],
         [pin('X5', 'NEAR HALF COURT · BALL SIDE', W(10, 'five'), t3, 'gold'), pin('X4', 'DEEPER THAN THE DEEPEST ATTACKER', W(10, 'four'), t3, 'gold')], maxv=0.1)
    item('badge', t2 + 0.2, t3, text='STAGGERED BACK LINE')
    t4 = r3(S(12) - 0.6)
    clip('03-see', t3, t4, 'core', [(t3, 1.0), (t4, TC + 0.2)], [key(t3, CAM_BACK), key(t4, CAM_BACK)], std('core', t3, t4) + passes('core', 0, 2, t3, t4), maxv=0.5)
    item('caption', S(11), t4, text='EVERY DEFENDER SEES THE BALL AND HIS AREA')

    # =========================================================================================== CH4 THE FIRST DEFENDER
    cut['ch4'] = ch(4)
    t0 = cut['ch4']
    chapter(4, t0, sub='D1 · the point')
    t1 = r3(S(13) - 0.15)
    clip('04-inbound', t0, t1, 'core', [(t0, 0.3), (W(12, 'inbound.'), TB + 0.1), (t1, TC)], [key(t0, CAM_CATCHZ), key(t1, CAM_CATCHZ)],
         std('core', t0, t1) + passes('core', 0, 2, t0, t1, GOLD) + [ring('X1', t0, t1, GOLD, 1.0, True)], [pin('X1', 'JOB 1 · THE INBOUND', W(12, 'first'), t1, 'gold')], maxv=0.5)
    t2 = r3(S(14) - 0.15)
    clip('04-shoulder', t1, t2, 'core', [(t1, TC), (W(13, 'shoulder,'), TC + 0.75), (W(13, 'turns'), TS + 0.3), (t2, TS + 1.2)], [key(t1, CAM_CATCHZ), key(t2, CAM_ACT)],
         std('core', t1, t2) + [ring('X1', t1, t2, GOLD, 1.0, True), route('O1', TS, TT, W(13, 'turns'), t2, GOLD, True)],
         [pin('X1', "MIDDLE SHOULDER · ARM'S LENGTH", W(13, 'shoulder,'), W(13, 'turns'), 'gold'), pin('X1', 'TURNS HIM TO THE SIDELINE', W(13, 'turns'), t2, 'gold')], maxv=0.8)
    t3 = r3(S(15) - 0.15)
    clip('04-never', t2, t3, 'core', [(t2, TS + 1.2), (t3, TT)], [key(t2, CAM_ACT), key(t3, CAM_ACT)],
         std('core', t2, t3) + [ring('X1', t2, t3, GOLD, 1.0), space(3.0, 21.2, t2 + 0.3, t3, 1.0, 1.4, 0, RED), ftext('NO MIDDLE', 3.0, 21.2, t2 + 0.3, t3, 0.6, RED)], maxv=0.9)
    t4 = r3(S(16) - 0.6)
    clip('04-past', t3, t4, 'middle', [(t3, MM['middle'] - 0.3), (W(15, 'sprints'), MM['middle_c']), (t4, MM['middle_c'] + 1.6)], [key(t3, CAM_ACT), key(t4, CAM_ACT)],
         std('middle', t3, t4) + passes('middle', MM['middle'] - 0.1, MM['middle'] + 0.1, t3, t4) + [ring('X1', t3, t4, GOLD, 1.0, True),
                                                                                                   route('X1', MM['middle'] + 0.1, MM['middle_c'] + 1.6, W(15, 'sprints'), t4, GOLD)],
         [pin('X1', 'SPRINTS BACK · BELOW THE BALL', W(15, 'sprints'), t4, 'gold')], maxv=0.9)

    # =========================================================================================== CH5 THE SECOND LINE
    cut['ch5'] = ch(5)
    t0 = cut['ch5']
    chapter(5, t0, sub='The wings')
    t1 = r3(S(17) - 0.15)
    clip('05-wall', t0, t1, 'core', [(t0, TS + 0.4), (W(16, 'stops'), TT - 1.0), (t1, TT + 0.3)], [key(t0, CAM_ACT), key(t1, CAM_TRAPZ)],
         std('core', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True), route('O1', TS, TT, t0, t1, WHITE, True)],
         [pin('X3', 'THE WALL', W(16, 'wall.'), W(16, 'front'), 'gold'), pin('X3', 'IN FRONT · WITH HIS FEET', W(16, 'front'), t1, 'gold')], maxv=0.7)
    t2 = r3(S(18) - 0.15)
    clip('05-middle', t1, t2, 'core', [(t1, TS + 0.3), (t2, TT + 0.3)], [key(t1, CAM_MID), key(t2, CAM_MID)],
         std('core', t1, t2) + [ring('X2', t1, t2, GOLD, 1.0, True), space(1.2, 19.4, W(17, 'gap'), t2, 1.1, 1.6, 0, GOLD)],
         [pin('X2', 'MIDDLE LANE', W(17, 'drops'), W(17, 'reads'), 'gold'), pin('X2', "READS THE PASSER'S EYES", W(17, 'reads'), t2, 'gold')], maxv=0.6)
    t3 = r3(S(19) - 0.15)
    ms = M['steal']
    clip('05-steal', t2, t3, 'steal', [(t2, ms['steal'] - 0.6), (t3, ms['steal_c'] + 1.6)], [key(t2, CAM_ACT), key(t3, CAM_ACT)],
         std('steal', t2, t3) + passes('steal', ms['steal'] - 0.1, 99, t2, t3, GOLD) + [ring('X2', t2, t3, GOLD, 1.0, True)],
         [pin('X2', 'STEAL', W(18, 'steal.'), t3, 'gold')], maxv=1.0)
    item('badge', t2, t3, text='GAME SPEED')
    t4 = r3(S(20) - 0.6)
    clip('05-swap', t3, t4, 'reverse', [(t3, MV['rev'] - 0.3), (t4, MV['rev_c'] + 1.2)], [key(t3, CAM_FULL), key(t4, CAM_FULL)],
         std('reverse', t3, t4) + passes('reverse', MV['rev'] - 0.1, MV['rev'] + 0.1, t3, t4, GOLD) + [ring('X2', t3, t4, GOLD, 1.0), ring('X3', t3, t4, GOLD, 1.0)],
         [pin('X2', 'NOW THE WALL', W(19, 'swap'), t4, 'gold'), pin('X3', 'NOW THE MIDDLE', W(19, 'swap') + 0.2, t4, 'gold')], maxv=0.9)

    # =========================================================================================== CH6 THE BACK LINE
    cut['ch6'] = ch(6)
    t0 = cut['ch6']
    chapter(6, t0, sub='Up the line · safety')
    t1 = r3(S(21) - 0.15)
    clip('06-upline', t0, t1, 'core', [(t0, TS + 0.6), (t1, TT + 0.6)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('core', t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), lane('O1', 'O5', W(20, 'takes'), t1, RED)],
         [pin('X5', 'UP THE LINE', W(20, 'plays'), t1, 'gold'), pin('O5', 'PASS TAKEN AWAY', W(20, 'takes'), t1, 'white')], maxv=0.7)
    t2 = r3(S(22) - 0.15)
    clip('06-safety', t1, t2, 'core', [(t1, TT + 0.6), (t2, TT + 1.6)], [key(t1, CAM_FULL), key(t2, CAM_FULL)],
         std('core', t1, t2) + [ring('X4', t1, t2, GOLD, 1.0, True), protect(W(21, 'safety:'), t2)],
         [pin('X4', 'SAFETY · MIDDLE · DEEPEST', W(21, 'safety:'), t2, 'gold')], maxv=0.6)
    t3 = r3(S(23) - 0.15)
    clip('06-pair', t2, t3, 'reverse', [(t2, MV['back'] - 0.2), (W(22, 'slide'), MV['rev']), (t3, MV['rev_c'] + 1.6)], [key(t2, CAM_FULL), key(t3, CAM_FULL)],
         std('reverse', t2, t3) + passes('reverse', MV['back'] - 0.2, MV['rev'] + 0.2, t2, t3) + [ring('X4', t2, t3, GOLD, 1.0), ring('X5', t2, t3, GOLD, 1.0),
                                                                                             route('X4', MV['rev'], MV['rev_c'] + 1.6, W(22, 'slide'), t3, GOLD), route('X5', MV['rev'], MV['rev_c'] + 1.6, W(22, 'slide'), t3, GOLD)],
         [pin('X4', 'UP THE LINE', W(22, 'one'), t3, 'gold'), pin('X5', 'BACK TO THE BASKET', W(22, 'other'), t3, 'gold')], maxv=0.8)
    t4 = r3(S(24) - 0.6)
    mf = M['flat-bad']
    clip('06-flat', t3, t4, 'flat-bad', [(t3, 0.4), (W(23, 'flat', 1), mf['long'] - 0.3), (t4, mf['long_c'] + 0.6)], [key(t3, CAM_FULL), key(t4, CAM_FULL)],
         std('flat-bad', t3, t4) + passes('flat-bad', mf['long'] - 0.1, 99, t3, t4, RED) + [ring('X4', t3, t4, RED, 1.0), ring('X5', t3, t4, RED, 1.0), ring('O5', W(23, 'behind'), t4, RED, 1.0)],
         [pin('O5', 'BEHIND THEM', W(23, 'behind'), t4, 'red')], maxv=1.0)
    item('badge', t3, t4, text='FLAT · LEVEL', tone='red')

    # =========================================================================================== CH7 THE INBOUND
    cut['ch7'] = ch(7)
    t0 = cut['ch7']
    chapter(7, t0)
    t1 = r3(S(25) - 0.15)
    clip('07-before', t0, t1, 'core', [(t0, 0.0), (t1, 0.5)], [key(t0, CAM_CATCHZ), key(t1, CAM_CATCHZ)], std('core', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0)], maxv=0.3)
    t2 = r3(S(26) - 0.15)
    clip('07-shade', t1, t2, 'core', [(t1, 0.5), (W(25, 'corner'), TB - 0.05), (t2, TC + 0.3)], [key(t1, CAM_CATCHZ), key(t2, CAM_CATCHZ)],
         std('core', t1, t2) + passes('core', 0, 2, t1, t2, GOLD) + [ring('X1', t1, t2, GOLD, 1.0, True), space(0.0, 24.6, W(25, 'middle'), t2, 1.1, 1.6, 0, RED),
                                                                   ftext('GONE', 0.0, 24.6, W(25, 'gone.'), t2, 0.6, RED), space(4.7, 24.6, W(25, 'corner'), t2, 1.0, 1.2, 0, GOLD)],
         [pin('X1', 'ARMS HIGH · SHADES THE MIDDLE', W(25, 'shades'), W(25, 'corner'), 'gold'), pin('O1', 'CORNER · ALLOWED', W(25, 'allowed.'), t2, 'gold')], maxv=0.5)
    t3 = r3(S(27) - 0.6)
    clip('07-best', t2, t3, 'core', [(t2, TC + 0.3), (t3, TC + 0.9)], [key(t2, CAM_CATCHZ), key(t3, CAM_CATCHZ)],
         std('core', t2, t3) + [ftext('BASELINE', 4.8, 28.3, W(26, 'baseline'), t3, 0.55, GOLD), ftext('SIDELINE', 7.0, 24.0, W(26, 'sideline'), t3, 0.55, GOLD)],
         [pin('O1', 'TWO LINES HELP THE DEFENSE', W(26, 'best'), t3, 'gold')], maxv=0.4)

    # =========================================================================================== CH8 SIDELINE TRAPS
    cut['ch8'] = ch(8)
    t0 = cut['ch8']
    chapter(8, t0, sub='First line + second line')
    t1 = r3(S(28) - 0.15)
    clip('08-zone', t0, t1, 'core', [(t0, TS - 0.2), (W(27, 'pushed'), TS + 0.6), (W(27, 'stops'), TT - 0.2), (t1, TT + 0.2)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('core', t0, t1) + [space(5.8, 18.6, t0 + 0.4, t1, 1.3, 1.9, 0, GOLD), ftext('TRAP ZONE', 5.8, 18.6, t0 + 0.4, W(27, 'pushed'), 0.55, GOLD),
                                route('O1', TS, TT, W(27, 'pushed'), t1, WHITE, True), ring('X3', W(27, 'wing'), t1, GOLD, 1.0, True)],
         [pin('X1', 'PUSHES', W(27, 'pushed'), W(27, 'wing'), 'gold'), pin('X3', 'STOPS HIM', W(27, 'stops'), t1, 'gold')], maxv=0.7)
    t2 = r3(S(29) - 0.15)
    clip('08-close', t1, t2, 'core', [(t1, TT - 1.0), (W(28, 'closes'), TT - 0.2), (W(28, 'Knees'), TT + 0.4), (t2, TT + 0.8)], [key(t1, CAM_TRAPZ), key(t2, push(CAM_TRAPZ, 0.92))],
         std('core', t1, t2) + [ring('X3', t1, t2, GOLD, 1.0), ring('X1', W(28, 'one'), t2, GOLD, 1.0), ftext('SIDELINE = 3RD DEFENDER', 7.05, 19.4, W(28, 'Knees'), t2, 0.5, GOLD)],
         [pin('X3', 'CUTS OFF THE SIDELINE · IN FRONT', W(28, 'cuts'), W(28, 'one'), 'gold'), pin('X1', 'FROM BEHIND · MIDDLE SIDE', W(28, 'closes'), W(28, 'Knees'), 'gold'),
          pin('X1', 'KNEES CLOSE · HANDS UP · NO REACHING', W(28, 'Knees'), t2, 'gold')], maxv=0.6)
    item('badge', t1, t2, text='SLOW MOTION')
    t3 = r3(S(30) - 0.15)
    clip('08-help', t2, t3, 'core', [(t2, TT + 0.6), (t3, TT + 2.4)], [key(t2, CAM_MID), key(t3, CAM_MID)],
         std('core', t2, t3) + [ring('X2', W(29, 'two'), t3, GOLD, 1.0), ring('X5', W(29, 'five'), t3, GOLD, 1.0), ring('X4', W(29, 'four'), t3, GOLD, 1.0, True),
                                protect(W(29, 'basket.'), t3)],
         [pin('X2', 'MIDDLE', W(29, 'two'), t3, 'gold'), pin('X5', 'UP THE LINE', W(29, 'five'), t3, 'gold'), pin('X4', 'THE BASKET', W(29, 'four'), t3, 'gold')], maxv=0.5)
    t4 = r3(S(31) - 0.6)
    clip('08-back', t3, t4, 'back', [(t3, MB['back'] - 0.4), (t4, MB['back_c'] + 2.0)], [key(t3, CAM_ACT), key(t4, CAM_ACT)],
         std('back', t3, t4) + passes('back', MB['back'] - 0.1, 99, t3, t4, GOLD) + [ring('O4', t3, t4, WHITE, 1.0)],
         [pin('O4', 'PASS BACK · ALLOWED', t3 + 0.3, t4, 'white')], maxv=0.9)
    item('caption', W(30, 'goes'), t4, text='AWAY FROM THE BASKET · THE CLOCK KEEPS RUNNING')

    # =========================================================================================== CH9 REVERSALS
    cut['ch9'] = ch(9)
    t0 = cut['ch9']
    chapter(9, t0)
    t1 = r3(S(32) - 0.15)
    clip('09-weak', t0, t1, 'reverse', [(t0, TC + 0.6), (t1, MV['rev'] - 0.1)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('reverse', t0, t1) + passes('reverse', 2, MV['back'] + 0.1, t0, t1), maxv=0.8)
    item('caption', S(31), t1, text='ONE POINT: THE REVERSAL IS THE WEAKNESS · MOVE TOGETHER')
    t2 = r3(S(33) - 0.15)
    clip('09-cross', t1, t2, 'reverse', [(t1, MV['rev'] - 0.1), (t2, MV['rev_c'] + 0.9)], [key(t1, CAM_FULL), key(t2, CAM_FULL)],
         std('reverse', t1, t2) + passes('reverse', MV['rev'] - 0.1, MV['rev'] + 0.1, t1, t2, GOLD) + [ring('X1', t1, t2, GOLD, 1.0), ring('X2', W(32, 'two'), t2, GOLD, 1.0),
                                                                                               ring('X3', W(32, 'three'), t2, GOLD, 1.0), route('X1', MV['rev'], MV['rev_c'] + 0.9, t1, t2, GOLD)],
         [pin('X1', 'INSIDE THE BALL', W(32, 'crosses'), t2, 'gold'), pin('X2', 'STEPS UP', W(32, 'steps'), t2, 'gold'), pin('X3', 'MIDDLE', W(32, 'drops'), t2, 'gold')], maxv=0.5)
    item('badge', t1, t2, text='SLOW MOTION')
    t3 = r3(S(34) - 0.15)
    clip('09-backline', t2, t3, 'reverse', [(t2, MV['rev'] + 0.2), (t3, MV['rev_c'] + 1.4)], [key(t2, CAM_FULL), key(t3, CAM_FULL)],
         std('reverse', t2, t3) + [ring('X4', t2, t3, GOLD, 1.0), ring('X5', W(33, 'five'), t3, GOLD, 1.0, True), route('X4', MV['rev'], MV['rev_c'] + 1.4, t2, t3, GOLD),
                                   route('X5', MV['rev'], MV['rev_c'] + 1.4, W(33, 'five'), t3, GOLD), protect(W(33, 'safety.'), t3)],
         [pin('X4', 'UP THE LINE', W(33, 'four'), t3, 'gold'), pin('X5', 'NEW SAFETY', W(33, 'five'), t3, 'gold')], maxv=0.5)
    t4 = r3(S(35) - 0.6)
    clip('09-contain', t3, t4, 'reverse', [(t3, MV['contain'] - 0.3), (t4, MV['zone32'] + 0.2)], [key(t3, CAM_LEFT), key(t4, CAM_LEFT)],
         std('reverse', t3, t4) + [ring('X2', t3, t4, GOLD, 1.0, True), ring('X1', t3, t4, GOLD, 1.0), route('O2', MV['contain'], MV['zone32'], W(34, 'Contain,'), t4, WHITE, True)],
         [pin('X2', 'CONTAIN · NO TRAP', W(34, 'Contain,'), t4, 'gold')], maxv=1.0)
    item('caption', W(34, 'Contain,'), t4, text='CONTAIN · PUSH IT WIDE · LET THE 8-SECOND COUNT WORK')

    # =========================================================================================== CH10 THE MIDDLE
    cut['ch10'] = ch(10)
    t0 = cut['ch10']
    chapter(10, t0)
    mmb = M['middle-bad']
    t1 = r3(S(36) - 0.15)
    clip('10-breaks', t0, t1, 'middle-bad', [(t0, mmb['middle'] - 0.8), (t1, mmb['attack'] + 1.6)], [key(t0, CAM_MID), key(t1, CAM_MID)],
         std('middle-bad', t0, t1) + passes('middle-bad', mmb['middle'] - 0.2, 99, t0, t1, RED) + [ring('O3', t0, t1, RED, 1.0)], maxv=1.0)
    item('caption', S(35), t1, text='THE MIDDLE IS WHERE A PRESS BREAKS', tone='red')
    t2 = r3(S(37) - 0.15)
    clip('10-stop', t1, t2, 'middle', [(t1, MM['middle'] - 0.5), (W(36, 'steps'), MM['middle_c'] - 0.2), (t2, MM['middle_c'] + 0.6)], [key(t1, CAM_MID), key(t2, CAM_MID)],
         std('middle', t1, t2) + passes('middle', MM['middle'] - 0.1, MM['middle'] + 0.1, t1, t2, WHITE) + [ring('X5', W(36, 'nearest'), t2, GOLD, 1.0, True)],
         [pin('X5', 'STOPS IT · IN FRONT', W(36, 'stops'), W(36, 'No'), 'gold'), pin('X5', 'NO LUNGE', W(36, 'No'), t2, 'gold')], maxv=0.7)
    t3 = r3(S(38) - 0.15)
    clip('10-pinch', t2, t3, 'middle', [(t2, MM['middle_c'] + 0.4), (t3, MM['out'] + 0.1)], [key(t2, CAM_MID), key(t3, CAM_MID)],
         std('middle', t2, t3) + [ring('X2', t2, t3, GOLD, 1.0), ring('X3', t2, t3, GOLD, 1.0), ring('X1', W(37, 'sprints'), t3, GOLD, 1.0), protect(W(37, 'safety'), t3)],
         [pin('X3', 'PINCH FROM BEHIND', t2 + 0.2, t3, 'gold'), pin('X1', 'BELOW THE BALL', W(37, 'sprints'), t3, 'gold'), pin('X4', 'HOME', W(37, 'safety'), t3, 'gold')], maxv=0.5)
    t4 = r3(S(39) - 0.6)
    clip('10-back', t3, t4, 'middle', [(t3, MM['out'] - 0.1), (t4, DUR['middle'])], [key(t3, CAM_MID), key(t4, CAM_MID)],
         std('middle', t3, t4) + passes('middle', MM['out'] - 0.1, 99, t3, t4, GOLD), maxv=0.9)
    item('caption', S(38), t4, text='TURN IT BACK · OR TO THE SIDELINE · NEVER STRAIGHT AHEAD')

    # =========================================================================================== CH11 RECOVER
    cut['ch11'] = ch(11)
    t0 = cut['ch11']
    chapter(11, t0)
    t1 = r3(S(40) - 0.15)
    clip('11-forward', t0, t1, 'forward', [(t0, MF['forward'] - 0.6), (t1, MF['stopped'] + 0.6)], [key(t0, CAM_ACT), key(t1, CAM_FRONT)],
         std('forward', t0, t1) + passes('forward', MF['forward'] - 0.1, 99, t0, t1, WHITE) + [ring('X5', t0, t1, GOLD, 1.0, True), ring('X3', W(39, 'trapper'), t1, GOLD, 1.0)],
         [pin('X5', 'STOPS IT · IN FRONT', W(39, 'stops'), t1, 'gold'), pin('X3', 'SPRINTS BACK', W(39, 'trapper'), t1, 'gold')], maxv=0.8)
    t2 = r3(S(41) - 0.15)
    clip('11-jobs', t1, t2, 'forward', [(t1, MF['stopped'] + 0.6), (t2, MF['zone32'])], [key(t1, CAM_FRONT), key(t2, CAM_FRONT)],
         std('forward', t1, t2) + [ring('X4', t1, t2, GOLD, 1.0, True), protect(t1, t2), ring('X2', W(40, 'weak'), t2, GOLD, 1.0), ring('X1', W(40, 'one'), t2, GOLD, 1.0)],
         [pin('X4', 'THE BASKET', t1 + 0.2, t2, 'gold'), pin('X2', 'THE MIDDLE', W(40, 'weak'), t2, 'gold'), pin('X1', 'WEAK SIDE', W(40, 'one'), t2, 'gold')], maxv=0.5)
    t3 = r3(S(42) - 0.15)
    clip('11-over', t2, t3, 'forward', [(t2, MF['zone32']), (t3, MF['zone32'] + 0.9)], [key(t2, CAM_FULL), key(t3, CAM_FULL)],
         std('forward', t2, t3) + [ftext('HALF COURT', 0.0, 14.0, t2 + 0.2, t3, 0.6, GOLD)], maxv=0.4)
    item('caption', S(41), t3, text='BALL OVER HALF COURT UNDER CONTROL = PRESS OVER')
    t4 = r3(S(43) - 0.6)
    clip('11-zone', t3, t4, 'forward', [(t3, MF['zone32'] + 0.9), (t4, DUR['forward'])], [key(t3, CAM_FRONT), key(t4, CAM_FRONT)],
         std('forward', t3, t4) + [band(['X2', 'X3'], W(42, 'two', 1), t4, GOLD, 0.2), band(['X4', 'X5'], W(42, 'low.'), t4, GOLD, 0.2), ring('X1', W(42, 'top,'), t4, GOLD, 1.0)],
         [pin('X1', 'TOP', W(42, 'top,'), t4, 'gold'), pin('X3', 'WING', W(42, 'wings,'), t4, 'gold'), pin('X5', 'LOW', W(42, 'low.'), t4, 'gold')], maxv=0.7)
    item('caption', W(42, 'becomes'), t4, text='THE 1-2-2 HALF-COURT ZONE')

    # =========================================================================================== CH12 MISTAKES
    cut['ch12'] = ch(12)
    chapter(12, cut['ch12'], sub='Incorrect → correct')
    M12 = [(43, 'middle-bad', M['middle-bad']['catch'] + 0.2, 'AN EASY MIDDLE PASS', 'steal', M['steal']['trap'] + 0.3, 'THE WEAK WING OWNS THE MIDDLE LANE', ['X2'], CAM_ACT),
           (44, 'nosupport-bad', M['nosupport-bad']['trap'] - 0.6, 'TRAPPING WITHOUT SUPPORT', 'back', MB['trap'] - 0.4, 'MIDDLE · UP THE LINE · BASKET, THEN TRAP', ['X2', 'X5'], CAM_ACT),
           (45, 'flat-bad', 0.8, 'A FLAT BACK LINE', 'long', ML['trap'] + 0.6, 'STAGGER · THE SAFETY IS THE DEEPEST', ['X4', 'X5'], CAM_FULL),
           (46, 'overcommit-bad', M['overcommit-bad']['trap'] - 0.6, 'OVERCOMMITTING TO ONE SIDE', 'reverse', MV['back'] - 0.2, 'THE WEAK SIDE STAYS IN THE MIDDLE', ['X2', 'X4'], CAM_FULL),
           (47, 'basket-bad', M['basket-bad']['trap'] + 0.2, 'LEAVING THE BASKET UNPROTECTED', 'long', ML['trap'] + 1.2, 'THE DEEPEST DEFENDER NEVER GAMBLES', ['X4'], CAM_FULL)]
    for i, (k, bad, pb, txt, good, pg, fix, rg, cm) in enumerate(M12):
        a = cut['ch12'] if i == 0 else r3(S(k) - 0.15)
        b = r3(S(k + 1) - 0.15) if k < 47 else r3(S(48) - 0.6)
        gc = r3(W(k, 'Fix:') - 0.15)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.1), pb + 0.001), (gc, DUR[bad])], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, pb - 0.5, 99, a, gc, RED) + [ring(p, S(k), gc, RED, 1.0) for p in rg], maxv=1.0)
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, DUR[good])], [key(gc, cm), key(b, cm)],
             std(good, gc, b) + passes(good, pg - 0.2, 99, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg])
        va = max(a + 2.0 if i == 0 else a, S(k) - 0.1)
        item('verdict', va, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', max(a, S(k) - 0.1, va + 0.35), gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    cut['ch13'] = ch(13)
    t0 = cut['ch13']
    chapter(13, t0)
    cut['outro'] = r3(W(51, 'More') - 0.4)
    t1 = cut['outro']
    clip('13-summary', t0, t1, 'core', [(t0, 0.0), (t1, DUR['core'])], [key(t0, CAM_FULL), key(t1, push(CAM_FULL, 0.97), 'linear')], std('core', t0, t1), maxv=0.7)
    item('summary', t0 + 2.4, t1 + 0.3, heading='THE 1-2-2 PRESS IN SIX RULES', items=[
        {'text': 'INFLUENCE THE INBOUND', 'at': r3(W(48, 'Influence') - 0.1)}, {'text': 'PUSH THE BALL TO THE SIDELINE', 'at': r3(W(48, 'Push') - 0.1)},
        {'text': 'TRAP BEFORE HALF COURT, WITH SUPPORT', 'at': r3(W(48, 'Trap') - 0.1)}, {'text': 'OWN THE MIDDLE', 'at': r3(W(49, 'Own') - 0.1)},
        {'text': 'STAGGER THE BACK LINE · PROTECT THE BASKET', 'at': r3(W(49, 'stagger') - 0.1)}, {'text': 'CONTROL THE TEMPO AND THE CLOCK', 'at': r3(W(50, 'Control') - 0.1)}])
    clip('13-end', t1, END, 'core', [(t1, DUR['core'] - 0.01), (END, DUR['core'])], [key(t1, CAM_FULL), key(END, CAM_FULL)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch1']] + [cut[f'ch{n}'] for n in range(2, NCH + 1)]
    for n in range(1, NCH + 1):
        a = chs[n - 1] + 2.3 if n > 1 else S(1) + 2.0
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1]['title'])
    item('legend2', S(1) + 2.2, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · 1-2-2 ZONE PRESS, FULL COURT'})
    item('bug', S(0) + 1.4, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
    # keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
    caps = sorted([o for o in learn if o['type'] == 'caption'], key=lambda o: o['from'])
    for c, nx in zip(caps, caps[1:] + [None]):
        need = len((c['text'] + ' ' + c.get('sub', '')).split()) / 3.3 + 0.6
        if c['to'] - c['from'] < need - 1e-3:
            c['to'] = r3(min(c['from'] + need, nx['from'] if nx else c['from'] + need))
            if c['to'] - c['from'] < need - 0.05:
                print(f"SYS-7 short caption {c['from']:.2f} {c['to'] - c['from']:.2f}s < {need:.2f}s: {c['text']}", file=sys.stderr)
    pts = sorted([o for o in learn if o['type'] == 'point'], key=lambda o: o['from'])
    for c, nx in zip(pts, pts[1:] + [None]):
        need = max(it['at'] + len(it['text'].split()) / 3.3 + 0.6 for it in c['items'])
        if c['to'] < need - 1e-3:
            nxc = min([o['from'] + 0.2 for o in learn if o['type'] in ('chapter', 'diagram', 'summary', 'outro') and o['from'] > c['from']] or [need])
            c['to'] = r3(max(c['to'], min(need, nx['from'] if nx else need, nxc)))
            if c['to'] < need - 0.05:
                print(f"SYS-7 short point panel {c['from']:.2f} '{c['heading']}': last item {c['to'] - max(i['at'] for i in c['items']):.2f}s", file=sys.stderr)

    ep = {'id': 'e2al-025-122-press', 'title': 'E2A LEARN 025 - The 1-2-2 Full-Court Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': n, 'title': CHAPTERS[n - 1]['title'], 'start': r3(chs[n - 1] if n > 1 else 0.0)} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': CAM_FULL, 'BACK': CAM_BACK, 'MID': CAM_MID, 'FRONT': CAM_FRONT, 'ACT': CAM_ACT, 'TRAPZ': CAM_TRAPZ, 'LEFT': CAM_LEFT, 'FORM': CAM_FORM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al025.fit.words.json'))
    ap.add_argument('--voice', default='e2al025/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # SYS-3 (13 Dec 2026): a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
    sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
    from caption_cover import place_captions  # noqa: E402
    left = place_captions(props)
    assert not left, ('SYS-3: captions cover the action at the bottom and at the top: reframe', left)
    tops = [round(c['from'], 2) for c in props['learn'] if c.get('pos') == 'top']
    if tops:
        print('SYS-3 captions moved to the top at', tops, file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print('DRIFTED', DRIFTED, file=sys.stderr); print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
