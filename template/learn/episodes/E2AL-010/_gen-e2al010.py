#!/usr/bin/env python3
"""E2A LEARN 010 - The 2-2-1 Full-Court Press (E2AL-010). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D on the FULL FIBA court + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx, unchanged).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al010.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/press221.py).
Cameras: learn/lib/fullcourt.fc_cam (side view, the offense attacks to the RIGHT of the screen).

  python3 learn/episodes/E2AL-010/_gen-e2al010.py --voice e2al010/voice.wav --out /tmp/e2al10/props.json [--meta M.json]
"""
import argparse, json, os, re, sys


D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), '..', 'tools'))
import v3map as _v3  # noqa: E402
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam, FULL  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al10-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = json.load(open(os.path.join(D, 'script.json')))['chapters']
NCH = len(CHAPTERS)
TRAP_PT = (6.1, 17.7)

# ------------------------------------------------------------------------------------------------------------ cameras
CAM_FULL = fc_cam(FULL)
CAM_BACK = fc_cam((-7.6, 7.6, 12.6, 29.2))
CAM_MID = fc_cam((-7.6, 7.6, 5.0, 26.0))
CAM_FRONT = fc_cam((-7.6, 7.6, -0.3, 19.0))


READ_LOG = []   # V4: S-READ extensions (from, type, text, old dur, new dur, need)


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
CAM_TRAP = fc_cam((-1.0, 7.6, 13.4, 24.6), pitch=50)
CAM_TRAPZ = fc_cam((3.2, 7.6, 15.6, 19.9), pitch=46, safe=(0.05, 0.05, 0.14, 0.15))
CAM_CATCHZ = fc_cam((1.6, 6.8, 20.4, 25.0), pitch=46, safe=(0.05, 0.05, 0.14, 0.15))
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


def lines221(fr, to, op=0.2):
    """the three defensive lines: front (gold band), second (white band), safety (ring)"""
    return [band(['X1', 'X2'], fr, to, GOLD, op), band(['X3', 'X4'], fr, to, WHITE, op), ring('X5', fr, to, WHITE, 0.9)]


def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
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
    V6 = json.load(open(os.path.join(D, 'e2al010.v6.json')))   # V6: the 001 outro voice moved later; length + card stay V5
    if os.path.exists(os.path.join(D, 'e2al010.v9.json')):     # V9: card / end measured on the V9 voice (v9_outro.py)
        V6 = json.load(open(os.path.join(D, 'e2al010.v9.json')))
    END = r3(V6['end'])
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
        cams = cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)]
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
    KEYS = _v3._keys(json.load(open(os.path.join(D, 'script.json'))))     # V9: chapter 'line' = V9 index -> V2 key
    ch = lambda n: r3(S(KEYS[CHAPTERS[n - 1]['line']]) - 0.6)
    TP = M['core']['trap']            # the trap is set (core)
    # =========================================================================================== 00 INTRO + CH1
    cut['ch1'] = 0.0
    t0, t1 = 0.0, r3(S(1) - 0.3)
    clip('00-hook', t0, t1, 'core', [(0.0, 0.0), (S(0) + 0.4, 0.3), (W(0, 'sideline,'), 3.2), (W(0, 'trap', 0) + 0.2, TP + 0.2), (t1, TP + 1.6)],
         [key(0, CAM_INTRO), key(S(0) + 1.5, CAM_MID), key(t1, CAM_MID)],
         std('core', t0, t1) + lines221(S(0) + 1.0, W(0, 'job:') + 0.3, 0.16) + passes('core', 0, 2, None, None) +
         [space(*TRAP_PT, W(0, 'trap', 0), t1, 1.3, 1.6, 0, GOLD), ring('O1', W(0, 'sideline,') - 0.3, W(0, 'trap', 0), GOLD, 1.0)])
    item('intro', 0, S(0) + 1.3, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 2-2-1', 'FULL-COURT PRESS'],
         sub='Control the ball, protect the middle, trap with purpose.', code='E2AL-010')
    item('caption', W(0, 'Three'), W(0, 'slow') - 0.1, text='THREE LINES · ONE JOB')
    item('caption', W(0, 'slow'), t1, text='SLOW IT · PUSH IT WIDE · TRAP WHEN IT IS RIGHT')
    # line 1: the formation
    t0, t1 = t1, r3(S(2) - 0.2)
    chapter(1, t0 - 0.3)
    c1 = t0 - 0.3 + 2.4   # V4 (S-CONTRAST): no pin under the chapter card (it was dimmed to 1.14:1)
    clip('01-set', t0, t1, 'core', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_MID), key(t1, push(CAM_MID, 0.96), 'linear')],
         std('core', t0, t1) + [band(['X1', 'X2'], W(1, 'front-line'), t1, GOLD, 0.24), band(['X3', 'X4'], W(1, 'second-line'), t1, WHITE, 0.22),
                                ring('X5', W(1, 'safety,'), t1, GOLD, 1.0, True)],
         [pin('X1', 'D1 · FRONT', max(c1, W(1, 'front-line')), t1, 'gold'), pin('X2', 'D2 · FRONT', max(c1, W(1, 'front-line')) + 0.2, t1, 'gold'),
          pin('X3', 'D3 · SECOND', max(c1, W(1, 'second-line')), t1, 'white'), pin('X4', 'D4 · SECOND', max(c1, W(1, 'second-line')) + 0.2, t1, 'white'),
          pin('X5', 'D5 · SAFETY', max(c1, W(1, 'safety,')), t1, 'gold')])
    # line 2: the goals
    t0, t1 = t1, r3(S(3) - 0.2)
    clip('01-goals', t0, t1, 'core', [(t0, 0.3), (t1, TP + 0.8)], [key(t0, CAM_FULL_P), key(t1, CAM_FULL_P)],
         std('core', t0, t1) + lines221(t0, t1, 0.14) + [space(*TRAP_PT, W(2, 'trap'), t1, 1.3, 1.6, 0, GOLD)], maxv=0.75)
    item('point', t0 + 0.1, t1 + 0.1, heading='The goals', items=[
        {'text': 'Control the ball', 'at': r3(W(2, 'control'))}, {'text': 'Force it wide', 'at': r3(W(2, 'force'))},
        {'text': 'Protect the middle', 'at': r3(W(2, 'protect'))}, {'text': 'Take time off the clock', 'at': r3(W(2, 'take'))},
        {'text': 'Trap selectively', 'at': r3(W(2, 'trap'))}, {'text': 'Stay balanced', 'at': r3(W(2, 'stay'))}])
    # line 3-4: versus the diamond
    t0, t1 = t1, r3(S(5) - 0.6)
    clip('01-vs', t0, t1, 'core', [(t0, TP + 0.8), (S(4), TP + 0.81), (t1, DUR['core'])], [key(t0, CAM_FULL), key(t1, CAM_FULL)], std('core', t0, t1))
    ts = t0 + 0.2
    item('table', ts, r3(S(4) + 0.1), heading='1-2-1-1 DIAMOND  ·  2-2-1  ·  THE VERSIONS WE TEACH', cols=[
        {'text': '1-2-1-1 DIAMOND', 'at': r3(W(3, 'diamond'))}, {'text': '2-2-1', 'at': r3(W(3, 'two-two-one'))}],
        rows=[{'label': 'The inbound', 'at': r3(W(3, 'attacks')), 'cells': ['Pressured', 'Allowed']},
              {'label': 'First trap', 'at': r3(W(3, 'traps')), 'cells': ['Deep corner', 'Sideline, near half court']},
              {'label': 'Shape', 'at': r3(W(3, 'stays')), 'cells': ['One deep defender', 'Two lines + a safety, deeper']}])
    item('caption', S(4), t1, text='NEITHER IS SAFER BY DEFINITION', sub='both can trap in other spots · they ask different questions', tone='white')

    # =========================================================================================== CH2 ROLES
    cut['ch2'] = ch(2)
    t0 = cut['ch2']
    chapter(2, t0)
    t1 = r3(S(6) - 0.2)
    clip('02-front', t0, t1, 'core', [(t0, 0.0), (S(5) + 1.6, 0.6), (W(5, 'contain'), M['core']['catch'] + 0.2), (t1, 3.2)],
         [key(t0, CAM_BACK_P), key(t1, CAM_BACK_P)],
         std('core', t0, t1) + [ring('X1', S(5) + 1.4, t1, GOLD, 1.0), ring('X2', S(5) + 1.4, t1, GOLD, 1.0), band(['X1', 'X2'], S(5) + 1.4, t1, GOLD, 0.22),
                                space(0.4, 20.6, W(5, 'protect'), t1, 1.0, 1.4, 0, GOLD)] + passes('core', 0, 2, None, None))
    item('point', S(5) + 1.5, t1 + 0.1, heading='Front line · D1 D2', items=[
        {'text': 'Influence the first pass', 'at': r3(W(5, 'influence'))}, {'text': 'Contain the ball', 'at': r3(W(5, 'contain'))},
        {'text': 'Protect the middle', 'at': r3(W(5, 'protect'))}, {'text': 'Call the trap', 'at': r3(W(5, 'call'))}])
    t0, t1 = t1, r3(S(7) - 0.2)
    clip('02-second', t0, t1, 'core', [(t0, 3.2), (W(6, 'sideline'), TP + 0.1), (t1, TP + 0.6)], [key(t0, CAM_BACK_P), key(t1, CAM_BACK_P)],
         std('core', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0), ring('X4', t0, t1, GOLD, 1.0), band(['X3', 'X4'], t0, W(6, 'set'), WHITE, 0.22),
                                space(*TRAP_PT, W(6, 'set'), t1, 1.3, 1.6, 0, GOLD)])
    item('point', t0 + 0.1, t1 + 0.1, heading='Second line · D3 D4', items=[
        {'text': 'Guard the lanes in between', 'at': r3(W(6, 'guard'))}, {'text': 'Set the sideline trap', 'at': r3(W(6, 'set'))},
        {'text': 'Shift on reversals', 'at': r3(W(6, 'shift'))}, {'text': 'Close the middle', 'at': r3(W(6, 'close'))}])
    t0, t1 = t1, r3(S(8) - 0.2)
    clip('02-safety', t0, t1, 'core', [(t0, TP + 0.6), (t1, DUR['core'])], [key(t0, CAM_FULL_P), key(t1, CAM_FULL_P)],
         std('core', t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), lane('O1', 'O5', W(7, 'long'), W(7, 'easy'), RED), protect(W(7, 'easy'), t1)], maxv=0.6)
    item('point', t0 + 0.1, t1 + 0.1, heading='Safety · D5', items=[
        {'text': 'No long passes', 'at': r3(W(7, 'long'))}, {'text': 'No easy baskets', 'at': r3(W(7, 'easy'))},
        {'text': 'Read · talk', 'at': r3(W(7, 'Read,'))}, {'text': 'Move up only with the ball', 'at': r3(W(7, 'move'))}])
    t0, t1 = t1, r3(S(9) - 0.6)
    clip('02-both', t0, t1, 'core-left', [(t0, 1.4), (t1, M['core-left']['trap'] + 0.6)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('core-left', t0, t1) + passes('core-left', 0, 99, t0, t1))
    item('caption', S(8), t1, text='ONE SYSTEM · FIVE JOBS', sub='the same rules on both sides of the floor')

    # =========================================================================================== CH3 FIRST LINE
    cut['ch3'] = ch(3)
    t0 = cut['ch3']
    chapter(3, t0)
    t1 = r3(S(10) - 0.2)
    mc = M['core']
    clip('03-set', t0, t1, 'core', [(t0, 0.0), (S(9) + 1.8, 0.0001), (W(9, 'catch'), mc['inbound'] + 0.1), (t1, mc['catch'] + 0.5)],
         [key(t0, CAM_BACK), key(t1, CAM_BACK)],
         std('core', t0, t1) + [band(['X1', 'X2'], S(9) + 1.2, t1, GOLD, 0.24), space(0.3, 21.2, W(9, 'middle'), t1, 1.1, 1.5, 0, RED),
                                space(4.6, 23.6, W(9, 'catch'), W(9, 'middle'), 1.0, 1.2, 0, GOLD)] + passes('core', 0, 2, None, None),
         [pin('O1', 'CATCH ALLOWED', W(9, 'catch'), W(9, 'middle') + 0.3, 'gold')])
    item('caption', W(9, 'catch'), t1, text='THE CATCH IS ALLOWED · THE MIDDLE IS NOT')
    t0, t1 = t1, r3(S(11) - 0.2)
    clip('03-stance', t0, t1, 'core', [(t0, mc['catch'] + 0.5), (t1, mc['dribble'] + 0.9)], [key(t0, CAM_CATCHZ), key(t1, CAM_CATCHZ)],
         std('core', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0)], [pin('X1', "ARM'S LENGTH · INSIDE FOOT FORWARD", W(10, 'arm\'s'), t1, 'gold')], maxv=0.45)
    item('badge', t0, t1, text='SLOW MOTION')
    item('caption', W(10, 'Pressure,'), t1, text='PRESSURE WITHOUT REACHING')
    t0, t1 = t1, r3(S(12) - 0.2)
    mr = M['reverse']
    clip('03-reverse', t0, t1, 'reverse', [(t0, mr['back'] - 0.4), (W(11, 'One'), mr['rev'] + 0.1), (t1, mr['rev_c'] + 1.2)],
         [key(t0, CAM_BACK), key(t1, CAM_BACK)],
         std('reverse', t0, t1) + passes('reverse', 2, 99, t0, t1) + [band(['X1', 'X2'], t0, t1, GOLD, 0.26)],
         [pin('X2', 'TAKES THE BALL', W(11, 'takes'), t1, 'gold'), pin('X1', 'DROPS TO THE MIDDLE', min(W(11, 'drops'), W(11, 'takes') + 0.5), t1, 'gold')])
    item('caption', S(11), t1, text='THE FRONT LINE MOVES TOGETHER')
    t0, t1 = t1, r3(S(13) - 0.6)
    mx = M['chase-bad']
    clip('03-chase', t0, t1, 'chase-bad', [(t0, mx['catch'] - 0.2), (W(12, 'jumps'), mx['catch'] + 0.3), (W(12, 'pass'), mx['middle'] + 0.1), (t1, DUR['chase-bad'])],
         [key(t0, CAM_BACK), key(t1, CAM_BACK)],
         std('chase-bad', t0, t1) + [ring('X1', W(12, 'jumps') - 0.2, t1, RED, 1.0), ring('X2', W(12, 'gap') - 0.2, t1, RED, 1.0),
                                     space(0.8, 20.6, W(12, 'gap'), t1, 1.1, 1.4, 0, RED)] + passes('chase-bad', 2, 99, t0, t1, GOLD))
    item('badge', S(12), t1, text='WRONG · CHASING', tone='red')
    item('caption', W(12, 'gap'), t1, text='ONE PASS BEATS TWO DEFENDERS', tone='red')

    # =========================================================================================== CH4 SIDELINE TRAP
    cut['ch4'] = ch(4)
    t0 = cut['ch4']
    chapter(4, t0)
    t1 = r3(S(14) - 0.2)
    clip('04-hip', t0, t1, 'core', [(t0, mc['catch']), (S(13) + 1.4, mc['dribble']), (t1, 3.5)], [key(t0, CAM_TRAP), key(t1, CAM_TRAP)],
         std('core', t0, t1) + [ring('X1', S(13), t1, GOLD, 1.0), route('O1', mc['dribble'], TP, S(13) + 1.2, t1, GOLD, True)],
         [pin('X1', 'INSIDE HIP', min(W(13, 'inside'), max(W(13, 'D'), t1 - 1.6)), t1, 'gold')])
    t0, t1 = t1, r3(S(15) - 0.2)
    clip('04-trap', t0, t1, 'core', [(t0, 3.5), (W(14, 'steps'), 3.7), (W(14, 'behind.'), TP), (t1, TP + 0.5)], [key(t0, CAM_TRAP), key(t1, push(CAM_TRAP, 0.9))],
         std('core', t0, t1) + [ring('X3', S(14), t1, GOLD, 1.0, True), route('X3', 3.0, TP + 0.3, W(14, 'steps') - 0.3, t1, GOLD), ring('X1', W(14, 'closes'), t1, GOLD, 1.0),
                                space(*TRAP_PT, W(14, 'trap'), t1, 1.2, 1.5, 0, GOLD)], maxv=0.6)
    item('caption', W(14, 'trap'), t1, text='THE TRAP ARRIVES WITH THE DRIBBLE')
    t0, t1 = t1, r3(S(16) - 0.2)
    clip('04-freeze', t0, t1, 'core', [(t0, TP + 0.8), (t1, TP + 0.8001)], [key(t0, CAM_TRAPZ), key(t1, CAM_TRAPZ)],
         std('core', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0), ring('X1', t0, t1, GOLD, 1.0), {'type': 'deny', 'player': 'X1', 'toward': E(3.0, 18.4), 'color': GOLD, 'from': W(15, 'middle'), 'to': t1}],
         [pin('X3', 'IN FRONT · SIDELINE', W(15, 'front,'), t1, 'gold'), pin('X1', 'MIDDLE SIDE', W(15, 'middle'), t1, 'gold')])
    item('badge', t0, t1, text='FREEZE')
    item('caption', W(15, 'knees'), t1, text='KNEES CLOSE · NO SPLIT · NO MIDDLE')
    t0, t1 = t1, r3(S(17) - 0.2)
    clip('04-legal', t0, t1, 'core', [(t0, TP + 0.8), (t1, DUR['core'])], [key(t0, CAM_TRAPZ), key(t1, CAM_TRAP)],
         std('core', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0), ring('X1', t0, t1, GOLD, 1.0)], maxv=0.6)
    item('caption', S(16), W(16, 'sideline') - 0.1, text='HANDS UP · NO REACHING · NO CONTACT')
    item('caption', W(16, 'sideline'), W(17, 'Trap.') - 0.1, text='8 SECONDS TO REACH THE FRONTCOURT', sub='Source: FIBA OBR 2026 · Art. 28')
    t0, t1 = t1, r3(S(18) - 0.2)
    clip('04-talk', t0, t1, 'core', [(t0, TP + 0.8), (t1, TP + 0.8001)], [key(t0, CAM_TRAP), key(t1, CAM_TRAP)],
         std('core', t0, t1) + [ring('X3', W(17, 'Trap.'), t1, GOLD, 1.0), ring('X1', W(17, 'Ball.'), t1, GOLD, 1.0), ring('X2', W(17, 'Rotate.'), t1, WHITE, 1.0)],
         [pin('X3', 'TRAP!', W(17, 'Trap.'), t1, 'gold', 34), pin('X1', 'BALL!', W(17, 'Ball.'), t1, 'gold', 34), pin('X2', 'ROTATE!', W(17, 'Rotate.'), t1, 'white', 34)])
    t0, t1 = t1, r3(S(19) - 0.6)
    me = M['early-bad']
    clip('04-early', t0, t1, 'early-bad', [(t0, mc['catch']), (W(18, 'leaves'), mc['catch'] + 0.6), (W(18, 'pass'), me['upline']), (t1, DUR['early-bad'])],
         [key(t0, CAM_TRAP), key(W(18, 'pass'), CAM_MID), key(t1, CAM_MID)],
         std('early-bad', t0, t1) + [ring('X3', W(18, 'leaves') - 0.2, t1, RED, 1.0), lane('O1', 'O5', W(18, 'pass') - 0.3, W(18, 'pass') + 1.2, RED),
                                     space(5.4, 14.6, W(18, 'wide'), t1, 1.3, 1.6, 0, RED)] + passes('early-bad', 3, 99, t0, t1, GOLD))
    item('badge', S(18), t1, text='UNSUPPORTED TRAP', tone='red')
    item('caption', W(18, 'pass'), t1, text='UP THE LINE: WIDE OPEN', tone='red')

    # =========================================================================================== CH5 BEHIND THE TRAP
    cut['ch5'] = ch(5)
    t0 = cut['ch5']
    chapter(5, t0)
    t1 = r3(S(23) - 0.2)
    TF = TP + 0.9
    clip('05-behind', t0, t1, 'core', [(t0, TP - 0.4), (S(19) + 0.8, TF), (t1, TF + 0.001)], [key(t0, CAM_FULL), key(S(20) - 0.3, CAM_MID), key(t1, CAM_MID)],
         std('core', t0, t1) + [band(['X2', 'X4', 'X5'], S(19) + 1.2, S(20) - 0.1, WHITE, 0.2),
                                ring('X2', S(20), t1, GOLD, 1.0), lane('O1', 'O3', S(20), S(21) - 0.1, RED),
                                ring('X4', S(21), t1, GOLD, 1.0), lane('O1', (-1.8, 11.2), S(21), S(22) - 0.1, RED),
                                ring('X5', S(22), t1, GOLD, 1.0), lane('O1', 'O5', S(22), t1, RED), protect(W(22, 'basket.'), t1)],
         [pin('X2', 'MIDDLE LANE', S(20) + 0.2, t1, 'gold'), pin('X4', 'DIAGONAL · WEAK SIDE', S(21) + 0.2, t1, 'gold'), pin('X5', 'UP THE LINE · BASKET', S(22) + 0.2, t1, 'gold')])
    item('badge', S(19) + 0.6, t1, text='FREEZE')
    t0, t1 = t1, r3(S(24) - 0.2)
    clip('05-back', t0, t1, 'core', [(t0, TF), (t1, TF + 0.001)], [key(t0, CAM_BACK), key(t1, CAM_BACK)],
         std('core', t0, t1) + [lane('O1', 'O4', t0 + 0.2, t1, WHITE), lane('O4', 'O2', W(23, 'reverse') - 0.1, t1, GOLD)],
         [pin('O4', 'BACK PASS: ALLOWED', W(23, 'allowed:'), t1, 'white'), pin('O2', 'REVERSAL', W(23, 'reverse'), t1, 'gold')])
    item('caption', S(23), W(23, 'but') - 0.1, text='THE PASS BACK GOES AWAY FROM THE BASKET', tone='white')
    item('caption', W(23, 'but'), t1, text='BUT IT CAN REVERSE THE BALL', sub='the whole press shifts with it')
    t0, t1 = t1, r3(S(25) - 0.6)
    ml = M['core-left']
    clip('05-every', t0, t1, 'core-left', [(t0, ml['inbound']), (t1, ml['trap'] + 1.0)], [key(t0, CAM_FULL_P), key(t1, CAM_FULL_P)],
         std('core-left', t0, t1) + passes('core-left', 0, 99, t0, t1))
    item('point', t0 + 0.1, t1 + 0.1, heading='Every pass, every job', items=[
        {'text': 'Ball', 'at': r3(W(24, 'ball,'))}, {'text': 'Middle', 'at': r3(W(24, 'middle,'))},
        {'text': 'Next pass', 'at': r3(W(24, 'next'))}, {'text': 'Basket', 'at': r3(W(24, 'basket.'))}])

    # =========================================================================================== CH6 FIVE SITUATIONS
    cut['ch6'] = ch(6)
    t0 = cut['ch6']
    chapter(6, t0, sub='Shift · recover · reorganize')
    t1 = r3(S(26) - 0.2)
    m1 = M['s1-back']
    # V9 (owner 28 Dec) PHASE A: the lob back is released on "D one stays", then each job lights up on its own words
    D0, D1_, D2_ = W(25, 'D', 0), W(25, 'D', 1), W(25, 'D', 2)
    clip('06-s1', t0, t1, 's1-back', [(t0, TP), (S(25) + 0.4, m1['back'] - 0.5), (D0 - 0.1, m1['back'] + 0.05),
                                      (D1_, m1['back'] + 0.55), (D2_, m1['back_c'] + 0.2), (t1, DUR['s1-back'])],
         [key(t0, CAM_BACK), key(t1, CAM_BACK)],
         std('s1-back', t0, t1) + passes('s1-back', 5, 99, t0, t1) + [ring('X1', D0, t1, GOLD, 1.0), ring('X2', D1_, t1, GOLD, 1.0),
                                                                     ring('X4', D2_, t1, GOLD, 1.0)],
         [pin('X1', 'STAYS WITH THE PASSER', D0 + 0.1, t1, 'gold'), pin('X2', 'TAKES THE INBOUNDER', D1_ + 0.1, t1, 'gold'),
          pin('X4', 'PROTECTS THE MIDDLE', D2_ + 0.1, t1, 'gold')], maxv=0.8)
    item('badge', t0 + 2.2, t1, text='SITUATION 1 / 5')
    item('caption', S(25), t1, text='THE PASS BACK · NO TRAP · THE MIDDLE STAYS COVERED')
    t0, t1 = t1, r3(S(27) - 0.2)
    m2 = M['s2-reverse']
    # V9 PHASE B -> C: reversal on "reversal.", each defender's job on its own words; the new trap (D2 + D4) is set, D3 takes
    # the weak diagonal as D1 arrives in the middle lane, D5 inside close to the 5
    E0, E1, E2, E3 = W(26, 'D', 0), W(26, 'D', 1), W(26, 'D', 2), W(26, 'D', 3)
    clip('06-s2', t0, t1, 's2-reverse', [(t0, m2['back_c'] - 0.2), (W(26, 'reversal.'), m2['rev'] + 0.05), (E0, m2['rev'] + 0.35),
                                         (E1, m2['rev_c'] + 0.1), (E2, m2['rev_c'] + 0.6), (W(26, 'weak'), m2['x3_diag'] + 0.2),
                                         (E3, m2['trap2'] + 0.2), (t1, DUR['s2-reverse'])], [key(t0, CAM_BACK), key(t1, CAM_BACK)],
         std('s2-reverse', t0, t1) + passes('s2-reverse', 7, 99, t0, t1) + [ring('X2', E0, t1, GOLD, 1.0), ring('X4', E1, t1, GOLD, 1.0),
                                                                           ring('X3', E2, t1, WHITE, 1.0), ring('X5', E3, t1, WHITE, 1.0)],
         [pin('X4', 'NEW TRAP WITH D2', E1 + 0.1, t1, 'gold'), pin('X3', 'MIDDLE → WEAK DIAGONAL', E2 + 0.1, t1, 'white')], maxv=0.8)
    item('badge', t0, t1, text='SITUATION 2 / 5')
    item('caption', S(26), t1, text='THE REVERSAL · NEW TRAP: D2 + D4')
    t0, t1 = t1, r3(S(28) - 0.2)
    m3 = M['s3-middle']
    clip('06-s3', t0, t1, 's3-middle', [(t0, m3['catch']), (W(27, 'middle.'), m3['middle']), (W(27, 'stops'), m3['middle_c'] + 0.3), (t1, DUR['s3-middle'])],
         [key(t0, CAM_BACK), key(t1, CAM_MID)],
         std('s3-middle', t0, t1) + passes('s3-middle', 2, 99, t0, t1, GOLD) + [ring('X3', W(27, 'nearest'), t1, GOLD, 1.0, True),
                                                                               route('X1', m3['middle'], DUR['s3-middle'], W(27, 'front'), t1, GOLD, True),
                                                                               route('X2', m3['middle'], DUR['s3-middle'], W(27, 'front'), t1, GOLD, True)],
         [pin('X3', 'STOPS THE BALL', W(27, 'stops'), t1, 'gold')])
    item('badge', t0, t1, text='SITUATION 3 / 5')
    item('caption', W(27, 'front'), t1, text='FRONT LINE SPRINTS BACK BELOW THE BALL')
    t0 = t1
    gt = r3(W(28, 'If', 0) - 0.15)
    m4 = M['s4-forward']
    clip('06-s4', t0, gt, 's4-forward', [(t0, m4['forward'] - 0.6), (W(28, 'D', 0), m4['forward_c'] + 0.1), (gt, m4['forward_c'] + 1.2)], [key(t0, CAM_MID), key(gt, CAM_MID)],
         std('s4-forward', t0, gt) + passes('s4-forward', 5, 99, t0, gt, GOLD) + [ring('X5', W(28, 'D', 0), gt, GOLD, 1.0, True)],
         [pin('X5', 'STOPS THE BALL', W(28, 'D', 0), gt, 'gold')])
    t1 = r3(S(29) - 0.2)
    m4b = M['s4-trap']
    clip('06-s4b', gt, t1, 's4-trap', [(gt, m4b['forward'] - 0.3), (W(28, 'trap'), m4b['forward_c'] + 0.6), (t1, DUR['s4-trap'])], [key(gt, CAM_MID), key(t1, CAM_MID)],
         std('s4-trap', gt, t1) + passes('s4-trap', 5, 99, gt, t1, GOLD) + [ring('X4', gt, t1, GOLD, 1.0, True), protect(gt, t1), ring('X3', W(28, 'three'), t1, GOLD, 1.0),
                                                                            ring('X5', W(28, 'trap'), t1, GOLD, 1.0)],
         [pin('X4', 'HAS THE BASKET', W(28, 'four', 1) - 0.1, t1, 'gold'), pin('X3', 'CLOSE', W(28, 'close,'), t1, 'gold')])
    item('badge', t0, t1, text='SITUATION 4 / 5')
    item('caption', gt, t1, text='SUPPORT → SECOND TRAP  ·  NO SUPPORT → CONTAIN')
    t0, t1 = t1, r3(S(30) - 0.2)
    m5 = M['s5-long']
    clip('06-s5', t0, t1, 's5-long', [(t0, m5['long'] - 0.6), (W(29, 'D'), m5['long_c']), (t1, DUR['s5-long'])], [key(t0, CAM_FULL), key(t1, CAM_FRONT)],
         std('s5-long', t0, t1) + passes('s5-long', 4, 99, t0, t1, GOLD) + [ring('X5', W(29, 'D'), t1, GOLD, 1.0, True), protect(W(29, 'basket'), t1)],
         [pin('X5', 'BETWEEN BALL AND BASKET · DELAY', W(29, 'between'), t1, 'gold')])
    item('badge', t0, t1, text='SITUATION 5 / 5')
    item('caption', W(29, 'everyone'), t1, text='SPRINT BACK')
    t0, t1 = t1, r3(S(31) - 0.6)
    clip('06-support', t0, t1, 's4-trap', [(t0, m4b['forward_c'] + 0.9), (t1, m4b['forward_c'] + 0.901)], [key(t0, CAM_MID), key(t1, push(CAM_MID, 0.96), 'linear')],
         std('s4-trap', t0, t1) + [ring('X4', t0, t1, GOLD, 1.0), protect(t0, t1)])
    item('caption', S(30), t1, text='A SECOND TRAP NEEDS SUPPORT', sub='without it, balance wins')

    # =========================================================================================== CH7 SELECTIVE VS CONSTANT
    cut['ch7'] = ch(7)
    t0 = cut['ch7']
    chapter(7, t0)
    t1 = r3(S(33) - 0.2)
    mn = M['contain']
    clip('07-contain', t0, t1, 'contain', [(t0, mn['inbound']), (t1, mn['cross'] + 1.0)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('contain', t0, t1) + passes('contain', 0, 3, t0, t1) + [ring('X1', S(32), t1, GOLD, 1.0)])
    item('name', S(32) - 0.1, t1, text='CONTAINMENT', sub='slow it · push it wide · burn the clock')
    t0, t1 = t1, r3(S(34) - 0.2)
    clip('07-aggr', t0, t1, 'core', [(t0, mc['catch']), (t1, TP + 1.2)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('core', t0, t1) + [space(*TRAP_PT, W(33, 'trap'), t1, 1.3, 1.6, 0, GOLD)])
    item('name', S(33) - 0.1, t1, text='AGGRESSIVE', sub='trap every sideline catch · more risk', tone='gold')
    t0, t1 = t1, r3(S(35) - 0.2)
    clip('07-decide', t0, t1, 'core-left', [(t0, 1.0), (t1, ml['trap'])], [key(t0, CAM_FULL_P), key(t1, CAM_FULL_P)], std('core-left', t0, t1), maxv=0.8)
    item('point', t0 + 0.1, t1 + 0.1, heading='How aggressive?', items=[
        {'text': 'Your coaching goals', 'at': r3(W(34, 'goals,'))}, {'text': 'Your personnel', 'at': r3(W(34, 'personnel,'))},
        {'text': 'The opponent', 'at': r3(W(34, 'opponent'))}, {'text': 'The game situation', 'at': r3(W(34, 'game'))}])
    t0, t1 = t1, r3(S(36) - 0.6)
    mo = M['openmid-bad']
    # V9 (owner 28 Dec, 3:54): game speed after the pass (O3 catches running, dribbles on the catch); THREE attackers v TWO
    clip('07-risk', t0, t1, 'openmid-bad', [(t0, TP - 0.6), (W(35, 'unnecessary'), TP), (W(35, 'leaves'), mo['middle'] - 0.1), (t1, DUR['openmid-bad'])],
         [key(t0, CAM_MID), key(t1, CAM_FRONT)],
         std('openmid-bad', t0, t1) + passes('openmid-bad', 4, 99, t0, t1, GOLD) + [ring('X2', W(35, 'unnecessary'), t1, RED, 1.0),
                                                                                  ring('X4', W(35, 'two'), t1, RED, 1.0), ring('X5', W(35, 'two'), t1, RED, 1.0)],
         [pin('O3', '3 v 2', W(35, 'two'), t1, 'red', 34)])
    item('badge', S(35), t1, text='THE RISK', tone='red')
    item('caption', W(35, 'two'), t1, text='TWO DEFENDERS AGAINST THREE', tone='red')

    # =========================================================================================== CH8 TRANSITION
    cut['ch8'] = ch(8)
    t0 = cut['ch8']
    chapter(8, t0)
    t1 = r3(S(37) - 0.2)
    mb = M['broken']
    clip('08-broken', t0, t1, 'broken', [(t0, mb['catch'] - 0.3), (S(36) + 0.6, mb['middle']), (t1, mb['broken'] + 1.0)], [key(t0, CAM_MID), key(t1, CAM_MID)],
         std('broken', t0, t1) + passes('broken', 2, 99, t0, t1, GOLD) + [route('O3', mb['broken'], mb['broken'] + 2.7, W(36, 'moving'), t1, GOLD)])
    item('badge', W(36, 'press'), t1, text='PRESS BROKEN', tone='red')
    t0, t1 = t1, r3(S(38) - 0.2)
    clip('08-priority', t0, t1, 'broken', [(t0, mb['broken'] + 1.0), (t1, mb['zone23'] - 0.3)], [key(t0, CAM_FRONT_P), key(t1, CAM_FRONT_P)],
         std('broken', t0, t1) + [protect(W(37, 'Basket'), t1), ring('X3', W(37, 'stop'), t1, GOLD, 1.0, True), ring('O2', W(37, 'dangerous'), t1, RED, 1.0)], maxv=0.8)
    item('point', t0 + 0.1, t1 + 0.1, heading='Recover', items=[
        {'text': '1 · Basket', 'at': r3(W(37, 'Basket'))}, {'text': '2 · Stop the ball', 'at': r3(W(37, 'stop'))},
        {'text': '3 · Most dangerous player', 'at': r3(W(37, 'dangerous'))}])
    t0, t1 = t1, r3(S(39) - 0.2)
    clip('08-zone', t0, t1, 'broken', [(t0, mb['zone23'] - 0.3), (t1, DUR['broken'])], [key(t0, CAM_FRONT), key(t1, push(CAM_FRONT, 0.92))],
         std('broken', t0, t1) + [band(['X1', 'X2'], W(38, 'front'), t1, GOLD, 0.26), band(['X3', 'X5', 'X4'], W(38, 'second'), t1, WHITE, 0.24)],
         [pin('X1', 'TOP OF THE 2-3', W(38, 'top'), W(38, 'Other') - 0.1, 'gold'), pin('X5', 'BACK THREE', W(38, 'back'), min(t1, W(38, 'Other') + 0.5), 'white')], maxv=0.8)
    item('caption', S(38), W(38, 'Other') - 0.1, text='THIS EXAMPLE: 2-2-1 → 2-3 ZONE', sub='talk: ball · help · matched up')
    item('caption', W(38, 'Other'), t1, text='OTHER TEAMS RECOVER TO MAN-TO-MAN', tone='white')
    t0, t1 = t1, r3(S(40) - 0.6)
    clip('08-stop', t0, t1, 'contain', [(t0, mn['zone_set']), (t1, DUR['contain'])], [key(t0, CAM_FRONT_P), key(t1, CAM_FRONT_P)], std('contain', t0, t1))
    item('point', t0 + 0.1, t1 + 0.1, heading='Stop pressing when', items=[
        {'text': 'Foul trouble', 'at': r3(W(39, 'foul'))}, {'text': 'Tired legs', 'at': r3(W(39, 'tired'))},
        {'text': 'The offense has solved it', 'at': r3(W(39, 'offense'))}], side='right')

    # =========================================================================================== CH9 MISTAKES
    cut['ch9'] = ch(9)
    chapter(9, cut['ch9'], sub='Incorrect → correct')
    M9 = [(40, 'wide-bad', 0.6, 'TOO WIDE', 'core', 0.0, 'STAY CONNECTED', ['X1', 'X2'], CAM_BACK, None),
          (41, 'openmid-bad', TP - 0.4, 'AN OPEN MIDDLE', 'core', TP, 'SOMEONE ALWAYS OWNS IT', ['X2'], CAM_MID, None),
          (42, 'early-bad', 2.2, 'THE SECOND LINE TRAPS TOO EARLY', 'core', 3.2, 'ARRIVE WITH THE DRIBBLE', ['X3'], CAM_TRAP, None),
          (43, 'nocall-bad', TP - 0.2, 'NOBODY ROTATES', 'core', TP, 'CALL TRAP · BALL · ROTATE', ['X4'], CAM_MID, None),
          (44, 'safetyhigh-bad', 6.4, 'SAFETY TOO HIGH', 's5-long', M['s5-long']['long'] - 0.3, 'DEEPER THAN THE DEEPEST ATTACKER', ['X5'], CAM_FULL, None),
          (45, 'chase-bad', 1.9, 'CHASING THE BALL', 'core', 1.9, 'PROTECT SPACE FIRST', ['X1', 'X2'], CAM_BACK, None),
          (46, 'slowrev-bad', M['slowrev-bad']['rev'] - 0.3, 'A SLOW REVERSAL', 's2-reverse', m2['rev'] - 0.3, 'ON THE PASS, NOT THE CATCH', ['X2'], CAM_BACK, None),
          (47, 'keeppress-bad', 3.6, 'PRESSING A BROKEN PRESS', 'broken', 3.6, 'SPRINT BACK', ['X1', 'X2', 'X3'], CAM_MID, None),
          (48, 'reach-bad', TP + 0.3, 'REACHING FOUL', 'core', TP + 0.3, 'MOVE YOUR FEET', ['X1'], CAM_TRAPZ, None)]
    # V9 (owner 28 Dec): no repeated 'FIXED' / 'Fix': each correction has its own words (voice) and label (screen)
    CORR = {40: ('The', 0, 'THE CORRECTION'), 41: ('What', 0, 'WHAT SHOULD HAPPEN'), 42: ('A', 0, 'A BETTER SOLUTION'),
            43: ('The', 0, 'THE RIGHT APPROACH'), 44: ('Correct', 0, 'CORRECT POSITIONING'), 45: ('The', 1, 'THE CORRECTION'),
            46: ('The', 0, 'THE RIGHT ROTATION'), 47: ('How', 0, 'HOW TO RECOVER'), 48: ('A', 0, 'A BETTER SOLUTION')}
    for i, (k, bad, pb, txt, good, pg, fix, rg, cm, _) in enumerate(M9):
        a = cut['ch9'] if i == 0 else r3(S(k) - 0.15)
        b = r3(S(k + 1) - 0.15) if k < 48 else r3(S(49) - 0.6)
        gc = r3(W(k, CORR[k][0], CORR[k][1]) - 0.15)
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.1), pb + 0.001), (gc, DUR[bad])], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, pb - 0.5, 99, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg], maxv=1.0)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, DUR[good])], [key(gc, cm), key(b, cm)],
             std(good, gc, b) + passes(good, pg - 0.2, 99, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg])
        va = max(a + 2.0 if i == 0 else a, S(k) - 0.1)
        item('verdict', va, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', max(a, S(k) - 0.1, va + 0.35), gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label=CORR[k][2], hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 WHEN TO USE IT
    cut['ch10'] = ch(10)
    t0 = cut['ch10']
    chapter(10, t0)
    t1 = r3(S(51) - 0.2)
    clip('10-use', t0, t1, 'contain', [(t0, mn['inbound']), (t1, mn['zone_set'])], [key(t0, CAM_FULL_P), key(t1, CAM_FULL_P)],
         std('contain', t0, t1) + passes('contain', 0, 3, t0, t1), maxv=0.9)
    item('point', S(49) + 1.6, t1 + 0.1, heading='Use it to', items=[
        {'text': 'Control the tempo', 'at': r3(W(49, 'control'))}, {'text': 'Disrupt the offense', 'at': r3(W(49, 'disrupt'))},
        {'text': 'Burn shot clock', 'at': r3(W(49, 'burn'))}, {'text': 'Pressure, staying balanced', 'at': r3(W(49, 'pressure'))},
        {'text': 'Punish poor decisions', 'at': r3(W(50, 'punishes'))}, {'text': 'Change the rhythm', 'at': r3(W(50, 'changes'))}])
    t0, t1 = t1, r3(S(52) - 0.2)
    clip('10-price', t0, t1, 'broken', [(t0, mb['catch'] - 0.3), (t1, mb['broken'] + 2.6)], [key(t0, CAM_MID_P), key(t1, CAM_MID_P)],
         std('broken', t0, t1) + passes('broken', 2, 99, t0, t1, GOLD), maxv=0.9)
    item('point', t0 + 0.1, t1 + 0.1, heading='The price', items=[
        {'text': 'A player in the middle', 'at': r3(W(51, 'middle,')), 'tone': 'red'}, {'text': 'Quick reversals', 'at': r3(W(51, 'quick')), 'tone': 'red'},
        {'text': 'Long passes', 'at': r3(W(51, 'long')), 'tone': 'red'}, {'text': 'Fatigue', 'at': r3(W(51, 'tiring.')), 'tone': 'red'},
        {'text': 'Broken = outnumbered', 'at': r3(W(51, 'broken,')), 'tone': 'red'}])
    t0, t1 = t1, r3(S(53) - 0.6)
    clip('10-tool', t0, t1, 'core-left', [(t0, 1.0), (t1, ml['trap'] + 0.4)], [key(t0, CAM_FULL), key(t1, CAM_FULL)], std('core-left', t0, t1))
    item('caption', S(52), t1, text='NOT SAFER · NOT BETTER', sub='a tool for the right moment', tone='white')

    # =========================================================================================== CH11 GAME SITUATIONS
    cut['ch11'] = ch(11)
    t0 = cut['ch11']
    chapter(11, t0, sub='Game speed, then the replay')
    mp = M['p1']
    t1 = r3(S(54) - 0.15)
    clip('11-p1', t0, t1, 'p1', [(t0, 0.0), (t0 + 2.0, 0.0001), (t1, mp['steal_c'] + 0.6)], [key(t0, CAM_FULL), key(t1, CAM_FULL)],
         std('p1', t0, t1) + passes('p1', 0, 99, t0, t1))
    item('badge', t0 + 2.2, t1, text='POSSESSION 1 · GAME SPEED')
    t0, t1 = t1, r3(S(55) - 0.15)
    clip('11-p1r', t0, t1, 'p1', [(t0, mp['dribble'] + 0.6), (W(54, 'trap,'), TP + 0.1), (W(54, 'reads'), mp['steal'] - 0.2), (W(54, 'Turnover.'), mp['steal_c']), (t1, DUR['p1'])],
         [key(t0, CAM_TRAP), key(t1, CAM_TRAP)],
         std('p1', t0, t1) + passes('p1', 3, 99, t0, t1, GOLD) + [ring('X1', S(54), t1, GOLD, 1.0), ring('X3', S(54), t1, GOLD, 1.0), ring('X2', W(54, 'reads'), t1, GOLD, 1.0, True),
                                                                  space(*TRAP_PT, W(54, 'trap,'), t1, 1.2, 1.5, 0, GOLD)],
         [pin('X2', 'READS THE PASS', W(54, 'reads'), t1, 'gold')])
    item('badge', t0, t1, text='REPLAY · SLOW MOTION')
    item('caption', W(54, 'Turnover.'), t1, text='TURNOVER')
    mn2 = M['contain']
    t0, t1 = t1, r3(S(56) - 0.15)
    clip('11-p2', t0, t1, 'contain', [(t0, 0.3), (t1, mn2['cross'] + 1.5)], [key(t0, CAM_FULL), key(t1, CAM_FULL)], std('contain', t0, t1) + passes('contain', 0, 99, t0, t1))
    item('badge', t0, t1, text='POSSESSION 2 · GAME SPEED')
    t0, t1 = t1, r3(S(57) - 0.15)
    clip('11-p2r', t0, t1, 'contain', [(t0, mn2['cross'] + 1.5), (t1, DUR['contain'])], [key(t0, CAM_FRONT), key(t1, CAM_FRONT)],
         std('contain', t0, t1) + [band(['X1', 'X2'], W(56, 'two-three.') - 0.6, t1, GOLD, 0.24), band(['X3', 'X5', 'X4'], W(56, 'two-three.') - 0.6, t1, WHITE, 0.22)])
    item('badge', t0, t1, text='REPLAY')
    item('caption', W(56, 'crosses'), t1, text='THE BALL CROSSES LATE · THE 2-3 IS SET')
    t0, t1 = t1, r3(S(58) - 0.15)
    mq = M['p3-man']
    clip('11-p3', t0, t1, 'p3-man', [(t0, 0.4), (t1, mq['broken'] + 2.4)], [key(t0, CAM_FULL), key(t1, CAM_FULL)], std('p3-man', t0, t1) + passes('p3-man', 0, 99, t0, t1))
    item('badge', t0, t1, text='POSSESSION 3 · GAME SPEED')
    t0, t1 = t1, r3(S(59) - 0.5)
    # V9 (owner 28 Dec): the press is beaten -> MAN-TO-MAN: D3 stays with the ball, D5 rim first, the others find a man and
    # call it out, 5 v 5 man (was: recover into the 2-3)
    F0, F1 = W(58, 'D', 0), W(58, 'D', 1)
    clip('11-p3r', t0, t1, 'p3-man', [(t0, mq['middle'] - 0.3), (F0, mq['broken'] + 0.4), (F1, mq['broken'] + 1.0), (W(58, 'others'), mq['man']),
                                      (W(58, 'Five'), mq['man_set']), (t1, DUR['p3-man'])], [key(t0, CAM_MID), key(t1, CAM_FRONT)],
         std('p3-man', t0, t1) + passes('p3-man', 2, 99, t0, t1, GOLD) + [ring('X3', F0, t1, GOLD, 1.0, True), ring('X5', F1, t1, GOLD, 1.0),
                                                                         protect(W(58, 'rim'), W(58, 'others'))],
         [pin('X3', 'STAYS WITH THE BALL', F0 + 0.1, W(58, 'call') - 0.05, 'gold'), pin('X5', 'RIM FIRST', F1 + 0.1, W(58, 'Five'), 'gold'),
          pin('X1', "I'VE GOT 1", W(58, 'call'), t1, 'white', 26), pin('X4', "I'VE GOT 2", W(58, 'call') + 0.25, t1, 'white', 26),
          pin('X2', "I'VE GOT 4", W(58, 'call') + 0.5, t1, 'white', 26)], maxv=0.8)
    item('badge', t0, t1, text='REPLAY · SLOW MOTION')
    item('caption', F0, W(58, 'Five') - 0.1, text='STAY WITH THE BALL · RIM FIRST · FIND A MAN')
    item('caption', W(58, 'Five'), t1, text='MAN-TO-MAN · EVERYONE MATCHED')
    # summary + outro
    cut['sum'] = t1
    t0 = t1
    cut['outro'] = r3(V6['outro_card'])   # V6: = V5 W(60, 'More') - 0.4; the outro voice now starts at card + 0.6 s (v6_patch.py)
    t1 = cut['outro']
    clip('12-summary', t0, t1, 'core', [(t0, 0.5), (t1, TP + 1.0)], [key(t0, CAM_FULL), key(t1, push(CAM_FULL, 0.97), 'linear')], std('core', t0, t1) + lines221(t0, t1, 0.14), maxv=0.7)
    item('summary', t0 + 0.1, t1 + 0.3, heading='THE 2-2-1 IN SIX RULES', items=[
        {'text': 'PROTECT THE MIDDLE', 'at': r3(W(59, 'Protect', 0) - 0.1)}, {'text': 'KEEP YOUR LINES', 'at': r3(W(59, 'Keep') - 0.1)},
        {'text': 'PUSH THE BALL TO THE SIDELINE', 'at': r3(W(59, 'Push') - 0.1)}, {'text': 'TRAP SELECTIVELY', 'at': r3(W(59, 'Trap') - 0.1)},
        {'text': 'ROTATE TOGETHER', 'at': r3(W(59, 'Rotate') - 0.1)}, {'text': 'PROTECT THE BASKET', 'at': r3(W(59, 'Protect', 1) - 0.1)}])
    clip('13-end', t1, END, 'core', [(t1, TP + 1.0), (END, TP + 1.0001)], [key(t1, CAM_FULL), key(END, CAM_FULL)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # V4 pins (S-READ): CATCH ALLOWED / DROPS TO THE MIDDLE / INSIDE HIP (from 'D one stays') / STOPS THE BALL / BACK THREE held >= 1.5 s
    # V4 (audit S-READ / SYS-7): every caption / badge / verdict / name stays on screen long enough to read it
    # (>= 0.4 s per word incl. its sub line, >= 1.5 s): extend its end, never over the next item of the same type nor
    # into a full-screen card (chapter / diagram / table / summary / outro) or past the end of the edit
    import re as _re
    full = sorted(x['from'] for x in learn if x['type'] in ('chapter', 'diagram', 'table', 'summary', 'outro', 'intro'))
    READ_LOG.clear()
    nw = lambda x: len(_re.findall(r"[A-Za-z0-9#'’]+", str(x or '')))
    for it in learn:
        if it['type'] in ('caption', 'badge', 'verdict', 'name'):
            n = nw(it.get('text')) + nw(it.get('sub'))
            need = n / 3.3 + 0.6                              # SYS-7 (owner): words / 3.3 + 0.6 s
            end = it['from'] + need
        elif it['type'] == 'point':                         # SYS-7: each bullet readable from its own 'at'
            end = max([x['at'] + nw(x['text']) / 3.3 + 0.6 for x in it['items']] + [it['to']])
            need = end - it['from']
        else:
            continue
        if it['to'] >= end - 1e-3:
            continue
        lim = min([x['from'] for x in learn if x['type'] == it['type'] and x['from'] > it['from'] + 1e-3]
                  + [c for c in full if c > it['from'] + 1e-3] + [END - 0.5])
        new = r3(min(end, max(it['to'], lim - 0.1)))
        READ_LOG.append((it['from'], it['type'], it.get('text') or it.get('heading'), r3(it['to'] - it['from']), r3(new - it['from']), r3(need), r3(lim)))
        it['to'] = new

    # persistent layer
    chs = [cut['ch1']] + [cut[f'ch{n}'] for n in range(2, NCH + 1)]
    for n in range(1, NCH + 1):
        a = chs[n - 1] + 2.3 if n > 1 else S(1) + 2.0
        b = (chs[n] if n < NCH else cut['sum']) - 0.1   # V4: ch11 tag ends before the summary card (S-CONTRAST)
        item('tag', a, b, n=n, title=CHAPTERS[n - 1]['title'])
    item('legend2', S(1) + 2.2, cut['ch11'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · 2-2-1 PRESS'})
    item('bug', S(0) + 1.4, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-010-221-press', 'title': 'E2A LEARN 010 - The 2-2-1 Full-Court Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1]['title'], 'start': r3(chs[n - 1] if n > 1 else S(1) - 0.3)} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': CAM_FULL, 'BACK': CAM_BACK, 'MID': CAM_MID, 'FRONT': CAM_FRONT, 'TRAP': CAM_TRAP, 'TRAPZ': CAM_TRAPZ}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al010.fit.words.json'))
    ap.add_argument('--voice', default='e2al010/voice.wav')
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
