#!/usr/bin/env python3
"""E2A LEARN 010 - The Run and Jump Press (E2AL-018). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D on the FULL FIBA court + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx, unchanged).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al018.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/runjump.py).
Cameras: learn/lib/fullcourt.fc_cam (side view, the offense attacks to the RIGHT of the screen).

  python3 learn/episodes/E2AL-018/_gen-e2al018.py --voice e2al018/voice.wav --out /tmp/e2al18/props.json [--meta M.json]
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
PL = {k.replace('e2al18-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
for _k, _p in PL.items():                       # run-and-jump events as marks (switch, rotate, trapset, ...)
    for _e in _p.get('learnMeta', {}).get('runjump', []):
        M[_k].setdefault(_e['type'], _e['t'])
        if _e['type'] == 'jump' and 'set' in _e:
            M[_k].setdefault('jset', _e['set'])
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = json.load(open(os.path.join(D, 'script.json')))['chapters']
NCH = len(CHAPTERS)
STOP = (6.1, 18.8)
JUMP = (5.5, 17.85)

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


CAM_FULL_P = panel(fc_cam((-7.6, 7.6, 1.0, 29.0)), frac=0.36, k=1.15)   # V2 S-PANEL: the deep players stay clear of the panel
CAM_REC_P = panel(fc_cam((-7.6, 7.6, -0.3, 23.0)), frac=0.42, k=1.12)   # V2 S-PANEL: 02-recover (the action ends at the attacked basket, screen right)
CAM_BACK_P = panel(CAM_BACK)
CAM_MID_P = panel(CAM_MID)
CAM_FRONT_P = panel(CAM_FRONT)
CAM_ACT = fc_cam((-2.0, 7.6, 11.0, 26.6), pitch=50)
CAM_ACT_P = panel(fc_cam((-2.0, 7.6, 8.0, 28.8), pitch=50), frac=0.34)   # V2 S-PANEL: safety D5 and the inbounder clear of the panel (framing_fc 10/10)
CAM_ALLOW = fc_cam((-4.4, 7.6, 11.0, 26.6), pitch=50, safe=(0.03, 0.03, 0.17, 0.09))   # both conceded passes + room under the header
CAM_TRAPZ = fc_cam((2.8, 7.6, 15.8, 21.6), pitch=46, safe=(0.05, 0.05, 0.14, 0.15))
CAM_CATCHZ = fc_cam((0.0, 6.8, 20.0, 28.9), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))
CAM_TRAP = CAM_ACT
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
    MT, MS, MR, MU = M['trap'], M['switch'], M['rotate'], M['turn']
    TJ, TS = MT['jump'], MT['stop']          # the jump leaves / the dribbler is stopped (same in every core play)
    JS = 4.04                                # the jumper is set (validator: set 4.04 in switch / trap)

    def jumpov(play, fr, to, sw=True):
        """standard telestration of a jump: gold ring + JUMP pin on D2, D1 RUN / TRAP pin"""
        return [ring('X2', fr, to, GOLD, 1.0, True)]

    # =========================================================================================== CH1 INTRODUCTION
    cut['ch1'] = 0.0
    t0, t1 = 0.0, r3(S(1) - 0.3)
    clip('00-hook', t0, t1, 'trap', [(0.0, 0.6), (S(0) + 0.4, 1.4), (W(0, 'switch,'), TJ - 0.1), (W(0, 'trap,'), TS + 0.4), (t1, TS + 1.6)],
         [key(0, CAM_INTRO), key(S(0) + 1.6, CAM_ACT), key(t1, push(CAM_ACT, 0.95))],
         std('trap', t0, t1) + passes('trap', 0, 2) + [ring('X2', W(0, 'switch,') - 0.3, t1, GOLD, 1.0, True), ring('X1', W(0, 'trap,'), t1, GOLD, 1.0)],
         [pin('X2', 'JUMP', W(0, 'jump,'), W(0, 'trap,'), 'gold'), pin('X1', 'TRAP', W(0, 'trap,'), t1, 'gold')], maxv=0.8)
    item('intro', 0, S(0) + 1.3, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE RUN AND JUMP', 'PRESS'],
         sub='Man-to-man pressure, surprise switches, traps and anticipation.', code='E2AL-018')
    item('caption', W(0, 'Man-to-man'), W(0, 'one') - 0.1, text='MAN-TO-MAN PRESSURE · A SURPRISE SWITCH')
    item('caption', W(0, 'one'), t1, text='JUMP · TRAP · OR RECOVER?')
    chapter(1, t1 - 0.1)
    t0, t1 = t1, r3(S(2) - 0.2)
    clip('01-man', t0, t1, 'switch', [(t0, 0.9), (t1, 1.9)], [key(t0, CAM_FULL_P), key(t1, CAM_FULL_P)],
         std('switch', t0, t1) + links(W(1, 'Here,'), t1), maxv=0.5)
    item('table', t0 + 2.2, t1, heading='ZONE PRESSES  ·  RUN AND JUMP', cols=[
        {'text': '1-2-1-1 · 2-2-1', 'at': r3(W(1, 'one-two-one-one'))}, {'text': 'RUN AND JUMP', 'at': r3(W(1, 'Here,'))}],
        rows=[{'label': 'Each defender guards', 'at': r3(W(1, 'guards')), 'cells': ['An area', 'A man']},
              {'label': 'The trap', 'at': r3(W(1, 'Here,') + 0.4), 'cells': ['Set trap zones', 'Wherever the dribbler cannot see it']},
              {'label': 'The weapon', 'at': r3(W(1, 'man.') + 0.1), 'cells': ['Position', 'Surprise + timing']}])
    t0, t1 = t1, r3(S(3) - 0.2)
    clip('01-blind', t0, t1, 'trap', [(t0, 2.4), (W(2, 'creates'), TJ), (t1, TS + 0.6)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('trap', t0, t1) + [ring('X2', W(2, 'run'), t1, GOLD, 1.0, True), route('O1', 2.2, TS, t0, t1, WHITE, True)],
         [pin('X2', 'BLIND SIDE', W(2, 'creates'), t1, 'gold')], maxv=0.6)
    item('caption', W(2, 'creates'), t1, text='THE TRAP COMES FROM WHERE THE DRIBBLER CANNOT SEE')
    t0, t1 = t1, r3(S(4) - 0.6)
    clip('01-goal', t0, t1, 'trap', [(t0, TS + 0.6), (t1, DUR['trap'])], [key(t0, CAM_ACT_P), key(t1, CAM_ACT_P)], std('trap', t0, t1), maxv=0.6)
    item('point', t0 + 0.1, t1, heading='The goal', items=[
        {'text': 'Not a steal every time', 'at': r3(W(3, 'not'))}, {'text': 'A rushed decision', 'at': r3(W(3, 'rushed'))},
        {'text': 'A lost second', 'at': r3(W(3, 'lost'))}, {'text': 'A defense that never breaks', 'at': r3(W(3, 'defense'))}])

    # =========================================================================================== CH2 PRINCIPLES
    cut['ch2'] = ch(2)
    t0 = cut['ch2']
    chapter(2, t0, sub='Four actions')
    t1 = r3(S(5) - 0.15)
    clip('02-four', t0, t1, 'switch', [(t0, 2.2), (t1, 2.8)], [key(t0, CAM_ACT_P), key(t1, CAM_ACT_P)], std('switch', t0, t1), maxv=0.5)
    actions = [(5, 'switch', 'JUMP SWITCH', 2.7, MS['jump'] + 3.4, [('X2', 'JUMP', 'jumps'), ('X1', 'RUN · TAKES 2', 'exchange')]),
               (6, 'trap', 'DOUBLE-TEAM TRAP', 2.7, TS + 1.4, [('X2', 'STOPS IT · D1 STAYS · TWO ON THE BALL', 'stops')]),
               (7, 'rotate', 'ROTATION', 2.8, MR['jump'] + 3.6, [('X3', 'UP ONE MAN', 'move'), ('X1', 'RUN · TAKES 3', 'each,')]),
               (8, 'recover', 'RECOVERY', M['recover']['quick'] - 0.6, M['recover']['settle'], [('X5', 'STOP THE BALL', 'sprints'), ('X3', 'BASKET FIRST', 'finds')])]
    for k, play, name, p0, p1, pins in actions:
        a, b = r3(S(k) - 0.15), r3(S(k + 1) - (0.6 if k == 8 else 0.15))
        cam = CAM_ACT_P
        cams = [key(a, CAM_FULL_P), key(b, CAM_REC_P)] if play == 'recover' else [key(a, cam), key(b, cam)]   # V2: recover follows the sprint back
        clip(f'02-{play}', a, b, play, [(a, p0), (b, p1)], cams,
             std(play, a, b) + passes(play, p0, 99, a, b, GOLD) + [ring(pins[0][0], a + 0.3, b, GOLD, 1.0, True)],
             [{**pin(p, txt, W(k, w), b, 'gold'), **({'side': -1} if play == 'recover' else {})} for p, txt, w in pins], maxv=0.85)   # V2 S-PANEL: recover pins left of the players (clear of the panel)
    item('point', S(4) + 0.3, r3(S(9) - 0.6), heading='Four actions', items=[
        {'text': 'Jump switch: exchange men', 'at': r3(W(5, 'jump'))}, {'text': 'Double-team trap: two on the ball', 'at': r3(W(6, 'double-team'))},
        {'text': 'Rotation: up one man each', 'at': r3(W(7, 'rotation:'))}, {'text': 'Recovery: sprint back, find a man', 'at': r3(W(8, 'recovery:'))}])
    item('caption', W(8, 'Not'), r3(S(9) - 0.6), text='NOT EVERY SWITCH ENDS IN A TRAP', tone='white')

    # =========================================================================================== CH3 INITIAL POSITIONING
    cut['ch3'] = ch(3)
    t0 = cut['ch3']
    chapter(3, t0)
    t1 = r3(S(10) - 0.2)
    clip('03-pickup', t0, t1, 'trap', [(t0, 0.0), (S(9) + 1.2, 0.0001), (t1, 1.0)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('trap', t0, t1) + links(W(9, 'pick'), t1), maxv=0.6)
    item('caption', W(9, 'pick'), t1, text='ALL FIVE PICK UP THEIR MEN · FULL COURT')   # SYS-7: 'from' = voice anchor; read time via read_pass()
    t0, t1 = t1, r3(S(11) - 0.2)
    clip('03-catch', t0, t1, 'trap', [(t0, 0.6), (W(10, 'catch'), MT['catch']), (t1, MT['catch'] + 0.4)], [key(t0, CAM_CATCHZ), key(t1, CAM_CATCHZ)],
         std('trap', t0, t1) + passes('trap', 0, 2) + [ring('X1', t0, t1, GOLD, 1.0), space(4.0, 24.5, W(10, 'catch'), t1, 1.0, 1.2, 0, GOLD),
                                                     space(1.2, 22.2, W(10, 'only'), t1, 1.0, 1.4, 0, RED)],
         [pin('X1', "ARM'S LENGTH · SHADED TO THE MIDDLE", W(10, "arm's"), t1, 'gold'), pin('O1', 'CATCH WIDE', W(10, 'wide.'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, r3(S(12) - 0.2)
    clip('03-jobs', t0, t1, 'trap', [(t0, MT['catch'] + 0.4), (t1, MT['catch'] + 0.6)], [key(t0, CAM_MID), key(t1, CAM_MID)],
         std('trap', t0, t1) + [ring('X2', W(11, 'two,'), t1, GOLD, 1.0, True), ring('X3', W(11, 'three'), t1, WHITE, 0.95), ring('X5', W(11, 'five'), t1, GOLD, 1.0),
                                lane('X2', 'O2', W(11, 'sits'), t1, WHITE)],
         [pin('X2', 'THE JUMPER · OFF HIS MAN', W(11, 'two,'), t1, 'gold'), pin('X3', 'HELP · MIDDLE', W(11, 'three'), t1, 'white'),
          pin('X5', 'SAFETY · DEEPEST', W(11, 'five'), t1, 'gold')], maxv=0.3)
    t0, t1 = t1, r3(S(13) - 0.6)
    clip('03-inbounder', t0, t1, 'trap', [(t0, 0.2), (W(12, 'drops'), MT['inbound'] + 0.4), (W(12, 'pass'), MT['catch'] + 0.6), (t1, MT['catch'] + 1.0)],
         [key(t0, CAM_CATCHZ), key(t1, CAM_CATCHZ)],
         std('trap', t0, t1) + passes('trap', 0, 2) + [ring('X4', t0, t1, GOLD, 1.0), lane('O1', 'O4', W(12, 'pass'), t1, GOLD)],
         [pin('X4', 'FACES THE INBOUNDER', W(12, 'faces'), W(12, 'drops'), 'gold'), pin('X4', 'DROPS TO THE MIDDLE', W(12, 'drops'), t1, 'gold'),
          pin('O4', 'PASS BACK ALLOWED', W(12, 'allowed:'), t1, 'white')], maxv=0.8)

    # =========================================================================================== CH4 INFLUENCING THE BALL HANDLER
    cut['ch4'] = ch(4)
    t0 = cut['ch4']
    chapter(4, t0)
    t1 = r3(S(14) - 0.2)
    clip('04-push', t0, t1, 'trap', [(t0, MT['catch'] + 0.2), (S(13) + 1.0, MT['push']), (t1, TJ - 0.2)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('trap', t0, t1) + [ring('X1', S(13), t1, GOLD, 1.0, True), route('O1', MT['push'], TS, W(13, 'pushes'), t1, GOLD, True)],
         [pin('X1', 'MIDDLE SHOULDER · PUSH', W(13, 'middle'), t1, 'tag')], maxv=0.5)   # V2 S-CONTRAST: navy tag (the gold plate read 1.29:1 on the floor)
    t0, t1 = t1, r3(S(15) - 0.2)
    clip('04-feet', t0, t1, 'turn', [(t0, MU['push']), (t1, MU['jump'] - 0.1)], [key(t0, CAM_ACT_P), key(t1, CAM_ACT_P)],
         std('turn', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0)], maxv=0.9)
    item('point', t0 + 0.1, t1, heading='On the ball · D1', items=[
        {'text': 'No reaching', 'at': r3(W(14, 'reaching.')), 'tone': 'red'}, {'text': 'No gambling', 'at': r3(W(14, 'gambling.')), 'tone': 'red'},
        {'text': 'Move your feet', 'at': r3(W(14, 'Move'))}, {'text': 'Turn him', 'at': r3(W(14, 'turn'))},
        {'text': 'Fast, in one direction', 'at': r3(W(14, 'fast'))}])
    t0, t1 = t1, r3(S(16) - 0.2)
    clip('04-into', t0, t1, 'trap', [(t0, MT['push'] + 0.2), (t1, TJ + 0.1)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('trap', t0, t1) + [ring('X2', t0, t1, GOLD, 1.0, True), route('O1', MT['push'], TS, t0, t1, GOLD, True)],
         [pin('X2', 'D2 WAITS', t0 + 0.3, t1, 'gold')], maxv=0.5)
    item('caption', W(15, 'step'), t1, text='EVERY HARD DRIBBLE IS A STEP INTO THE TRAP')   # SYS-7: read time via read_pass()
    t0, t1 = t1, r3(S(17) - 0.6)
    clip('04-ready', t0, t1, 'turn', [(t0, MU['cross'] - 0.3), (t1, MU['jump'] + 0.2)], [key(t0, CAM_TRAPZ), key(t1, CAM_TRAPZ)],
         std('turn', t0, t1) + [ring('O1', t0, W(16, 'jumper'), WHITE, 1.0), ring('X2', W(16, 'jumper'), t1, GOLD, 1.0, True)],
         [pin('O1', 'BACK TURNED · HEAD DOWN', W(16, 'turns'), W(16, 'jumper') + 0.6, 'white')], maxv=0.6)
    item('badge', t0, t1, text='SLOW MOTION')

    # =========================================================================================== CH5 WHEN TO JUMP
    cut['ch5'] = ch(5)
    t0 = cut['ch5']
    chapter(5, t0, sub='Five signals')
    t1 = r3(S(18) - 0.15)
    clip('05-intro', t0, t1, 'trap', [(t0, MT['push']), (t1, MT['push'] + 0.6)], [key(t0, CAM_ACT), key(t1, CAM_ACT)], std('trap', t0, t1), maxv=0.4)
    sig = [(18, 'trap', MT['push'] + 0.4, MT['push'] + 1.2, CAM_ACT, [ring('O1', 0, 99, WHITE, 1.0)], ('O1', 'FAST · UNCONTROLLED')),
           (19, 'turn', MU['cross'] - 0.4, MU['cross'] + 0.9, CAM_TRAPZ, [ring('O1', 0, 99, WHITE, 1.0)], ('O1', 'CHANGE OF DIRECTION')),
           (20, 'trap', TJ - 0.5, TJ, CAM_TRAPZ, [ring('O1', 0, 99, WHITE, 1.0)], ('O1', 'HEAD DOWN · NO VISION')),
           (21, 'trap', TJ - 0.1, TJ + 0.5, CAM_TRAPZ, [], ('O1', 'SIDELINE')),
           (22, 'trap', TJ - 0.05, TJ, CAM_TRAPZ, [ring('X2', 0, 99, GOLD, 1.0, True)], ('X2', 'AHEAD · BLIND SIDE · CLOSE'))]
    for i, (k, play, p0, p1, cam, ov, (pp, txt)) in enumerate(sig):
        a, b = r3(S(k) - 0.15), r3(S(k + 1) - 0.15)
        ovs = [{**o, 'from': a, 'to': b} for o in ov]
        if k == 21:
            ovs.append(ftext('SIDELINE', 6.9, 18.0, a + 0.3, b, 0.7, GOLD))
        clip(f'05-s{i + 1}', a, b, play, [(a, p0), (b, p1)], [key(a, cam), key(b, cam)], std(play, a, b) + ovs, [pin(pp, txt, a + 0.4, b, 'gold' if pp == 'X2' else 'white')], maxv=0.7)
        item('badge', a, b, text=f'SIGNAL {i + 1} / 5')
    # line 23: the jump switch, step by step, then at game speed
    a, b = r3(S(23) - 0.15), r3(S(24) - 0.6)
    ws = W(23, 'set:')
    clip('05-jump', a, b, 'switch', [(a, MS['jump'] - 0.6), (W(23, 'leaves'), MS['jump']), (ws, JS - 0.1), (W(23, 'no'), JS + 0.15),
                                       (W(23, 'runs'), MS['switch'] - 0.05), (W(23, 'That'), MS['switch'] + 1.6), (b, DUR['switch'])],
         [key(a, CAM_TRAPZ), key(W(23, 'runs'), CAM_TRAPZ), key(W(23, 'That') - 0.2, CAM_ACT), key(b, CAM_ACT)],
         std('switch', a, b) + [ring('X2', a, b, GOLD, 1.0, True), ring('X1', W(23, 'runs'), b, GOLD, 1.0),
                                route('X1', MS['switch'], MS['switch'] + 1.4, W(23, 'runs'), b, GOLD), space(*JUMP, W(23, 'arrives'), W(23, 'runs'), 0.7, 0.8, 0, GOLD)],
         [pin('X2', 'JUMP', W(23, 'leaves'), ws, 'gold'), pin('X2', 'SET · SQUARE · NO CONTACT', ws, W(23, 'runs'), 'gold'),
          pin('X1', 'RUN TO 2', W(23, 'runs'), b, 'gold')], maxv=0.9)
    item('badge', a, W(23, 'That') - 0.2, text='STEP BY STEP')
    item('caption', W(23, 'That'), b, text='THE JUMP SWITCH')

    # =========================================================================================== CH6 CREATING TRAPS
    cut['ch6'] = ch(6)
    t0 = cut['ch6']
    chapter(6, t0)
    t1 = r3(S(25) - 0.2)
    clip('06-trap', t0, t1, 'trap', [(t0, TJ - 0.4), (W(24, 'stops'), TS - 0.1), (t1, TS + 0.35)], [key(t0, CAM_TRAPZ), key(t1, CAM_TRAPZ)],
         std('trap', t0, t1) + [ring('X2', t0, t1, GOLD, 1.0, True), ring('X1', W(24, 'one'), t1, GOLD, 1.0)],
         [pin('X2', 'STOPS THE BALL', W(24, 'stops'), t1, 'gold'), pin('X1', 'DOES NOT LEAVE', W(24, 'leave.'), t1, 'gold')], maxv=0.7)
    t0, t1 = t1, r3(S(26) - 0.2)
    clip('06-close', t0, t1, 'trap', [(t0, TS + 0.35), (W(25, 'Knees'), TS + 0.75), (t1, TS + 0.8)], [key(t0, CAM_TRAPZ), key(t1, push(CAM_TRAPZ, 0.92))],
         std('trap', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0), ring('X2', t0, t1, GOLD, 1.0), ftext('SIDELINE = 3RD DEFENDER', 7.05, 18.6, W(25, 'sideline'), t1, 0.6, GOLD)],
         [pin('X1', 'BEHIND · MIDDLE SIDE', W(25, 'closes'), W(25, 'Knees'), 'gold'), pin('X1', 'KNEES CLOSE · HANDS UP', W(25, 'Knees'), t1, 'gold')], maxv=0.5)
    t0, t1 = t1, r3(S(27) - 0.2)
    clip('06-feet', t0, t1, 'trap', [(t0, TS + 0.8), (t1, TS + 1.1)], [key(t0, push(CAM_TRAPZ, 0.92)), key(t1, push(CAM_TRAPZ, 0.92))],
         std('trap', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0), ring('X2', t0, t1, GOLD, 1.0)], maxv=0.3)
    item('caption', S(26), W(26, 'Contact'), text='FEET, NOT HANDS · ~1 M · NO CONTACT')
    item('caption', W(26, 'Contact'), t1, text='CONTACT IS A FOUL, NOT A STEAL', tone='red')
    t0, t1 = t1, r3(S(28) - 0.2)
    clip('06-pass', t0, t1, 'trap', [(t0, TS + 1.1), (t1, TS + 1.9)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('trap', t0, t1) + [lane('O1', 'O2', W(27, 'pass,'), t1, WHITE), lane('O1', (1.4, 18.4), W(27, 'pass,'), t1, WHITE), lane('O1', 'O4', W(27, 'pass,'), t1, WHITE)],
         [pin('O1', 'DEAD BALL · NEEDS A PASS', W(27, 'must'), t1, 'white')], maxv=0.6)
    t0, t1 = t1, r3(S(29) - 0.6)
    clip('06-when', t0, t1, 'trap', [(t0, TJ - 0.6), (t1, TS + 1.0)], [key(t0, CAM_ACT_P), key(t1, CAM_ACT_P)], std('trap', t0, t1) + [ring('X2', t0, t1, GOLD, 1.0, True)], maxv=0.6)
    item('point', t0 + 0.1, t1, heading='Trap when', items=[
        {'text': 'The dribbler is turned', 'at': r3(W(28, 'turned,'))}, {'text': 'Near the line', 'at': r3(W(28, 'near'))},
        {'text': 'The help behind is ready', 'at': r3(W(28, 'help'))}, {'text': 'If not: switch', 'at': r3(W(28, 'switch.') - 0.3)}])

    # =========================================================================================== CH7 ROTATING BEHIND
    cut['ch7'] = ch(7)
    t0 = cut['ch7']
    chapter(7, t0)
    t1 = r3(S(30) - 0.15)
    clip('07-open', t0, t1, 'trap', [(t0, TJ), (t1, TS + 0.6)], [key(t0, CAM_MID), key(t1, CAM_MID)], std('trap', t0, t1), maxv=0.6)
    item('caption', S(29) + 0.3, t1, text='TWO ON THE BALL · FOUR ATTACKERS · THREE DEFENDERS')
    t0, t1 = t1, r3(S(31) - 0.15)
    clip('07-x5x4', t0, t1, 'trap', [(t0, TS + 0.6), (t1, TS + 1.6)], [key(t0, CAM_MID), key(t1, CAM_MID)],
         std('trap', t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), ring('X4', W(30, 'four'), t1, GOLD, 1.0), lane('O1', 'O2', t0, t1, GOLD)],
         [pin('X5', 'UP THE LINE · STILL DEEPEST', t0 + 0.3, t1, 'gold'), pin('X4', 'MIDDLE LANE', W(30, 'four'), t1, 'gold')], maxv=0.7)
    t0, t1 = t1, r3(S(32) - 0.15)
    clip('07-x3', t0, t1, 'trap', [(t0, TS + 1.6), (t1, TS + 1.9)], [key(t0, CAM_MID), key(t1, CAM_MID)],
         std('trap', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True), protect(W(31, 'basket.') - 0.6, t1)],
         [pin('X3', 'WEAK SIDE · BASKET SIDE', t0 + 0.3, t1, 'gold')], maxv=0.4)
    t0, t1 = t1, r3(S(33) - 0.15)
    clip('07-allowed', t0, t1, 'trap', [(t0, TS + 1.9), (t1, MT['back_c'] + 0.4)], [key(t0, CAM_ALLOW), key(t1, CAM_ALLOW)],
         std('trap', t0, t1) + passes('trap', MT['back'] - 0.2, 99, t0, t1, GOLD) + [space(3.0, 23.4, t0 + 0.2, t1, 1.0, 1.2, 0, GOLD), space(-3.3, 21.0, t0 + 0.2, t1, 1.0, 1.2, 0, GOLD)],
         [pin('O4', 'OPEN · ALLOWED', t0 + 0.3, t1, 'white'), pin('O3', 'OPEN · ALLOWED', t0 + 0.5, t1, 'white')], maxv=0.8)
    t0, t1 = t1, r3(S(34) - 0.6)
    clip('07-rotate', t0, t1, 'rotate', [(t0, MR['jump'] - 0.4), (W(33, 'picks'), MR['jump'] + 0.4), (t1, DUR['rotate'])], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('rotate', t0, t1) + [ring('X3', W(33, 'picks') - 0.2, t1, GOLD, 1.0, True), ring('X1', W(33, 'runs'), t1, GOLD, 1.0),
                                  route('X3', MR['jump'] + 0.3, MR['jump'] + 2.2, W(33, 'picks'), t1, GOLD), route('X1', MR['jump'] + 0.45, MR['jump'] + 3.0, W(33, 'runs'), t1, GOLD)],
         [pin('X3', 'PICKS UP 2', W(33, 'picks'), t1, 'gold'), pin('X1', 'RUNS TO 3', W(33, 'runs'), t1, 'gold')], maxv=0.7)
    item('badge', t0, W(33, 'picks'), text='ROTATION · NO TRAP')
    item('caption', W(33, 'Everyone'), t1, text='EVERYONE MOVES UP ONE MAN')

    # =========================================================================================== CH8 PASSING LANES
    cut['ch8'] = ch(8)
    t0 = cut['ch8']
    chapter(8, t0)
    ml = M['steal']
    t1 = r3(S(35) - 0.15)
    clip('08-three', t0, t1, 'steal', [(t0, TS + 0.3), (t1, TS + 0.9)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('steal', t0, t1) + [lane('O1', 'O2', W(34, 'up'), t1, WHITE), lane('O1', (1.4, 18.4), W(34, 'middle,'), t1, WHITE), lane('O1', 'O4', W(34, 'back.'), t1, WHITE)],
         [pin('O2', 'UP THE LINE', W(34, 'up'), t1, 'white'), pin('O4', 'BACK', W(34, 'back.'), t1, 'white')], maxv=0.5)
    t0, t1 = t1, r3(S(36) - 0.15)
    clip('08-eyes', t0, t1, 'steal', [(t0, TS + 0.9), (t1, ml['steal'] + 0.05)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('steal', t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), ring('O1', t0, W(35, 'Shoot'), WHITE, 1.0)],
         [pin('X5', 'READS THE EYES', W(35, 'eyes'), t1, 'gold')], maxv=0.5)
    t0, t1 = t1, r3(S(37) - 0.15)
    clip('08-steal', t0, t1, 'steal', [(t0, ml['steal'] - 0.4), (t1, DUR['steal'])], [key(t0, CAM_ACT), key(t1, push(CAM_ACT, 0.94))],
         std('steal', t0, t1) + passes('steal', ml['steal'] - 0.1, 99, t0, t1, GOLD) + [ring('X5', t0, t1, GOLD, 1.0, True)],
         [pin('X5', 'STEPS IN FRONT', t0 + 0.3, W(36, 'Turnover.'), 'gold'), pin('X5', 'TURNOVER', W(36, 'Turnover.'), t1, 'gold')], maxv=0.85)
    item('badge', t0, t1, text='GAME SPEED')
    t0, t1 = t1, r3(S(38) - 0.6)
    me = M['early-bad']
    clip('08-early', t0, t1, 'early-bad', [(t0, me['jump'] + 0.2), (t1, me['beat_c'] + 0.6)], [key(t0, CAM_ACT), key(t1, CAM_ACT)],
         std('early-bad', t0, t1) + passes('early-bad', 0, 99, t0, t1, RED) + [ring('X2', t0, t1, RED, 1.0), ring('O2', t0 + 0.4, t1, RED, 1.0)],
         [pin('O2', 'OPEN BEHIND YOU', t0 + 0.6, t1, 'red')], maxv=1.0)
    item('badge', t0, t1, text='TOO EARLY', tone='red')

    # =========================================================================================== CH9 BASKET
    cut['ch9'] = ch(9)
    t0 = cut['ch9']
    chapter(9, t0)
    mlg = M['long']
    t1 = r3(S(39) - 0.15)
    clip('09-owns', t0, t1, 'long', [(t0, TS), (t1, mlg['long'] - 0.1)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('long', t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), protect(W(38, 'somebody'), t1)], maxv=0.6)
    item('caption', W(38, 'somebody'), t1, text='SOMEBODY OWNS THE BASKET')
    t0, t1 = t1, r3(S(40) - 0.15)
    clip('09-long', t0, t1, 'long', [(t0, mlg['long'] - 0.1), (t1, DUR['long'])], [key(t0, CAM_FRONT), key(t1, CAM_FRONT)],
         std('long', t0, t1) + passes('long', mlg['long'] - 0.2, 99, t0, t1, GOLD) + [ring('X5', t0, t1, GOLD, 1.0, True), ring('X3', W(39, 'help'), t1, GOLD, 1.0)],
         [pin('X5', 'NEVER JUMPS · STOPS THE LONG PASS', t0 + 0.3, W(39, 'delays'), 'gold'), pin('X5', 'DELAYS', W(39, 'delays'), W(39, 'help'), 'gold'),
          pin('X5', 'DELAYS · HELP ARRIVES', W(39, 'help'), t1, 'gold')], maxv=0.8)   # one tag: X3 arrives next to X5
    t0, t1 = t1, r3(S(41) - 0.6)
    mb = M['basket-bad']
    clip('09-layup', t0, t1, 'basket-bad', [(t0, mb['long'] - 0.2), (t1, DUR['basket-bad'])], [key(t0, CAM_FRONT), key(t1, CAM_FRONT)],
         std('basket-bad', t0, t1) + passes('basket-bad', mb['long'] - 0.3, 99, t0, t1, RED) + [ring('O5', t0, t1, RED, 1.0)], maxv=1.0)
    item('caption', S(40), W(40, 'easy'), text='A TURNOVER = BONUS')   # SYS-7: shortened (next caption 2.0 s later; 'from' is the voice anchor)
    item('caption', W(40, 'easy'), t1, text='AN EASY LAYUP = THE WHOLE SYSTEM FAILED', tone='red')

    # =========================================================================================== CH10 RECOVER
    cut['ch10'] = ch(10)
    t0 = cut['ch10']
    chapter(10, t0)
    mr = M['recover']
    t1 = r3(S(42) - 0.15)
    clip('10-beat', t0, t1, 'recover', [(t0, mr['push']), (t1, mr['beat_c'] + 0.7)], [key(t0, CAM_ACT), key(t1, CAM_MID)],
         std('recover', t0, t1) + passes('recover', mr['quick'] - 0.1, 99, t0, t1, WHITE) + [ring('X2', t0, t1, WHITE, 1.0)], maxv=1.0)
    item('badge', t0 + 0.4, t1, text='THE OFFENSE WINS')
    t0, t1 = t1, r3(S(43) - 0.15)
    clip('10-sprint', t0, t1, 'recover', [(t0, mr['beat_c'] + 0.7), (t1, mr['beat_c'] + 2.2)], [key(t0, CAM_FRONT), key(t1, CAM_FRONT)],
         std('recover', t0, t1) + [ring('X3', W(42, 'Basket'), t1, GOLD, 1.0, True), protect(W(42, 'Basket'), t1)],
         [pin('X3', 'BASKET FIRST', W(42, 'Basket'), t1, 'gold'), pin('X1', 'SPRINT BACK', W(42, 'Sprint'), t1, 'gold')], maxv=0.8)
    item('caption', S(42), t1, text='RECOVER · BELOW THE BALL · BASKET FIRST')
    t0, t1 = t1, r3(S(44) - 0.15)
    clip('10-stop', t0, t1, 'recover', [(t0, mr['beat_c'] + 2.2), (t1, mr['beat_c'] + 3.6)], [key(t0, CAM_FRONT), key(t1, CAM_FRONT)],
         std('recover', t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True)],
         [pin('X5', 'STOPS THE BALL', t0 + 0.2, t1, 'gold'), pin('X3', 'TAKES THE POST', W(43, 'dangerous'), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, r3(S(45) - 0.15)
    clip('10-talk', t0, t1, 'recover', [(t0, mr['beat_c'] + 3.6), (t1, mr['settle'])], [key(t0, CAM_FRONT), key(t1, CAM_FRONT)],
         std('recover', t0, t1) + links(W(44, 'find'), t1, [('X5', 'O2'), ('X3', 'O5'), ('X1', 'O1'), ('X4', 'O3'), ('X2', 'O4')]), maxv=0.8)
    item('caption', S(44), t1, text='TALK · FIND A MAN · SWITCH BACK WHEN THE BALL IS STOPPED')
    t0, t1 = t1, r3(S(46) - 0.6)
    clip('10-half', t0, t1, 'recover', [(t0, mr['settle']), (t1, DUR['recover'])], [key(t0, CAM_FRONT), key(t1, push(CAM_FRONT, 0.94))],
         std('recover', t0, t1) + links(t0, t1, [('X5', 'O2'), ('X3', 'O5'), ('X1', 'O1'), ('X4', 'O3'), ('X2', 'O4')], GOLD), maxv=0.6)
    item('caption', S(45), t1, text='HALF-COURT MAN-TO-MAN')

    # =========================================================================================== CH11 MISTAKES
    cut['ch11'] = ch(11)
    chapter(11, cut['ch11'], sub='Incorrect → correct')
    M11 = [(46, 'early-bad', M['early-bad']['push'], 'JUMPING TOO EARLY', 'switch', MS['push'] + 0.3, 'LEAVE WHEN HIS HEAD IS DOWN · ARRIVE WITH THE DRIBBLE', ['X2'], CAM_ACT),
           (47, 'talk-bad', TJ - 0.4, 'POOR COMMUNICATION', 'trap', TJ - 0.4, 'CALL IT: JUMP · SWITCH · TRAP', ['X1'], CAM_ACT),
           (48, 'easypass-bad', TS - 0.2, 'LEAVING AN EASY PASS', 'trap', TS - 0.2, 'SOMEONE ALWAYS TAKES THE NEXT PASS', ['X4'], CAM_ACT),
           (49, 'norotate-bad', TJ - 0.3, 'FAILING TO ROTATE', 'rotate', MR['jump'] - 0.3, 'EVERYONE MOVES UP ONE MAN', ['X1', 'X3'], CAM_ACT),
           (50, 'basket-bad', TS - 0.2, 'FORGETTING THE BASKET', 'long', TS - 0.2, 'THE DEEPEST DEFENDER STAYS HOME', ['X5'], CAM_FULL)]
    for i, (k, bad, pb, txt, good, pg, fix, rg, cm) in enumerate(M11):
        a = cut['ch11'] if i == 0 else r3(S(k) - 0.15)
        b = r3(S(k + 1) - 0.15) if k < 50 else r3(S(51) - 0.6)
        gc = r3(W(k, 'Fix:') - 0.15)
        clip(f'11-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.1), pb + 0.001), (gc, DUR[bad])], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, pb - 0.5, 99, a, gc, RED) + [ring(p, S(k), gc, RED, 1.0) for p in rg], maxv=1.0)
        clip(f'11-m{i + 1}-good', gc, b, good, [(gc, pg), (b, DUR[good])], [key(gc, cm), key(b, cm)],
             std(good, gc, b) + passes(good, pg - 0.2, 99, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg])
        va = max(a + 2.0 if i == 0 else a, S(k) - 0.1)
        item('verdict', va, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', max(a, S(k) - 0.1, va + 0.35), gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH12 KEY TAKEAWAYS
    cut['ch12'] = ch(12)
    t0 = cut['ch12']
    chapter(12, t0)
    cut['sum'] = t0 + 2.3
    cut['outro'] = r3(W(54, 'More') - 0.4)
    t1 = cut['outro']
    clip('12-summary', t0, t1, 'trap', [(t0, MT['push']), (t1, DUR['trap'])], [key(t0, CAM_FULL), key(t1, push(CAM_FULL, 0.97), 'linear')], std('trap', t0, t1), maxv=0.7)
    item('summary', t0 + 2.4, t1 + 0.3, heading='THE RUN AND JUMP IN SIX RULES', items=[
        {'text': 'PRESSURE THE BALL', 'at': r3(W(51, 'Pressure') - 0.1)}, {'text': 'PUSH IT TOWARDS A TEAMMATE', 'at': r3(W(51, 'push') - 0.1)},
        {'text': 'JUMP ON A SIGNAL, NOT A GUESS', 'at': r3(W(52, 'Jump') - 0.1)}, {'text': 'SWITCH · TRAP · ROTATE · SAY IT', 'at': r3(W(52, 'Switch,') - 0.1)},
        {'text': 'PROTECT THE PASSES AND THE BASKET', 'at': r3(W(53, 'Protect', 0) - 0.1)}, {'text': 'RECOVER TOGETHER', 'at': r3(W(53, 'recover') - 0.1)}])
    clip('13-end', t1, END, 'trap', [(t1, DUR['trap'] - 0.01), (END, DUR['trap'])], [key(t1, CAM_FULL), key(END, CAM_FULL)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch1']] + [cut[f'ch{n}'] for n in range(2, NCH + 1)]
    for n in range(1, NCH + 1):
        a = chs[n - 1] + 2.3 if n > 1 else S(1) + 2.0
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1]['title'])
    item('legend2', S(1) + 2.2, cut['ch11'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · MAN-TO-MAN, FULL COURT'})
    item('bug', S(0) + 1.4, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (owner 13 Dec): words/3.3 + 0.6 s of read time. Never move 'from' (voice anchor): extend 'to' up to the
    # start of the next item of the same type; if that is not enough, report it (shorten the text by hand).
    def nwords(it):
        t = ' '.join([it.get('text', ''), it.get('sub', ''), it.get('heading', '')] + [str(x) for x in it.get('items', []) if isinstance(x, str)])
        return len([w for w in t.replace('·', ' ').split() if any(ch.isalnum() for ch in w)])
    for ty in ('caption', 'point'):
        its = sorted([i for i in learn if i['type'] == ty], key=lambda i: i['from'])
        for k, it in enumerate(its):
            need = nwords(it) / 3.3 + 0.6
            if it['to'] - it['from'] >= need:
                continue
            lim = its[k + 1]['from'] if k + 1 < len(its) else END
            new = r3(min(it['from'] + need, lim))
            print(f"SYS-7 {ty} {it['from']:.2f} '{(it.get('text') or it.get('heading'))[:34]}' {it['to'] - it['from']:.2f} -> {new - it['from']:.2f} (need {need:.2f})", file=sys.stderr)
            it['to'] = new
            if new - it['from'] < need - 1e-3:
                print('   SYS-7 SHORT: next item too close, shorten text', file=sys.stderr)
    ep = {'id': 'e2al-018-run-and-jump', 'title': 'E2A LEARN 018 - The Run and Jump Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'pinSideLock': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': n, 'title': CHAPTERS[n - 1]['title'], 'start': r3(chs[n - 1] if n > 1 else 0.0)} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': CAM_FULL, 'BACK': CAM_BACK, 'MID': CAM_MID, 'FRONT': CAM_FRONT, 'ACT': CAM_ACT, 'TRAPZ': CAM_TRAPZ}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al018.fit.words.json'))
    ap.add_argument('--voice', default='e2al018/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
