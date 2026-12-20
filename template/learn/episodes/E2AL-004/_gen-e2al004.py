#!/usr/bin/env python3
"""E2A LEARN 004 - Pick and Roll Defensive Coverages (E2AL-004). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx; new additive items:
name, table, diagram, legend2).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al004.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/pnr.py).

  python3 learn/episodes/E2AL-004/_gen-e2al004.py --voice e2al004/mix.final.wav --out /tmp/e2al4/props.json [--meta M.json]
"""
import argparse, json, os, re, sys


D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), '..', 'tools'))
import v3map as _v3  # noqa: E402
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al4-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding pick and roll defense', 'Drop coverage', 'Hedge and at the level', 'Switch coverage', 'Blitz coverage',
            'ICE coverage', 'Comparing the coverages', 'Choosing the right coverage', 'Common defensive mistakes', 'Final summary']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 11.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))            # name card / panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
CAM_CLOSE = cam((-3.6, 4.4, 2.6, 11.6), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))
CAM_CLOSE_UP = {**CAM_CLOSE, 'dist': r3(CAM_CLOSE['dist'] * 1.03), 'target': [CAM_CLOSE['target'][0], CAM_CLOSE['target'][1], r3(CAM_CLOSE['target'][2] + 0.3)]}   # V4: pull-up arc stays in frame
CAM_ICE = cam((-3.2, 7.3, 0.2, 10.2), pitch=38, safe=(0.04, 0.04, 0.12, 0.12))
CAM_ICE_PANEL = cam((-3.2, 7.3, 0.2, 10.2), pitch=38, safe=(0.36, 0.03, 0.12, 0.12))
CAM_INTRO = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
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
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.55, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28, **kw: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to, **kw}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}
scr_ind = lambda fr, to, p='O5': {'type': 'screen', 'player': p, 'n': 1, 'flat': True, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


# ---------------------------------------------------------------------------------------------------------- the edit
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

    END = r3(words[-1]['end'] + 4.0)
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

    def std(play, fr, to, roll='O5'):
        """markers + the screen indicator while the screen is on"""
        out = markers(fr, to)
        sm = M[play].get('screen')
        if sm is not None:
            out.append({**scr_ind(None, None), 'pfrom': sm - 0.2, 'pto': sm + 0.9})
        return out

    cut = {}
    # =========================================================================================== 00 INTRO
    cut['ch1'] = r3(S(1) - 0.6)
    t0, t1 = 0.0, cut['ch1']
    clip('00-intro', t0, t1, 'drop-good', [(t0, 0.0)], [key(0, CAM_INTRO), key(W(0, 'Drop') - 0.3, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(W(0, 'Drop') - 0.5, t1))
    item('intro', 0, W(0, 'Drop') - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  MAN-TO-MAN DEFENSE', title=['PICK AND ROLL', 'DEFENSIVE COVERAGES'],
         sub='A coaching masterclass: drop, hedge, at the level, switch, blitz and ICE.', code='E2AL-004')
    item('point', W(0, 'Drop') + 0.05, t1 + 0.2, heading='The coverages', items=[
        {'text': 'Drop', 'at': r3(W(0, 'Drop'))}, {'text': 'Hedge', 'at': r3(W(0, 'hedge'))},
        {'text': 'At the level', 'at': r3(W(0, 'at'))}, {'text': 'Switch', 'at': r3(W(0, 'switch'))},
        {'text': 'Blitz', 'at': r3(W(0, 'blitz'))}, {'text': 'ICE', 'at': r3(W(0, 'Ice'))},
        {'text': 'How · why · what it gives up', 'at': r3(W(0, 'how')), 'tone': 'white'}])

    # =========================================================================================== CH1
    t0 = cut['ch1']
    item('chapter', t0, Ee(1) + 0.7, n=1, total=10, title='UNDERSTANDING PICK AND ROLL DEFENSE')
    cut['c1b'] = r3(S(3) - 0.2)
    t1 = cut['c1b']
    m = M['drop-good']
    g_go = Ee(1) + 0.4
    clip('01-screen', t0, t1, 'drop-good', [(g_go, 0.3), (W(2, 'screen', 0) + 0.2, 1.6), (W(2, 'through') + 0.4, 2.05), (W(2, 'roller'), 2.06)],
         [key(t0, CAM_MAIN), key(W(2, 'ball') - 0.3, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('drop-good', t0, t1) + [ring('X1', W(2, 'ball'), W(2, 'screeners') - 0.1, WHITE, 0.9), ring('X5', W(2, 'screeners'), t1, WHITE, 0.9),
                                     route('O5', 0.25, 2.05, g_go, W(2, 'through') + 0.6)],
         [pin('X1', "BALL HANDLER'S DEFENDER", W(2, 'ball'), W(2, 'screeners') - 0.1, 'gold'), pin('X5', "SCREENER'S DEFENDER", W(2, 'screeners'), t1, 'gold'),
          pin('O5', 'SCREEN', W(2, 'screen', 0), W(2, 'ball') - 0.1, 'white')])
    item('caption', W(2, 'One'), W(2, 'ball') - 0.15, text='ONE SCREEN · TWO DEFENDERS IN TROUBLE')
    item('caption', W(2, 'ball'), W(2, 'screeners') - 0.15, text='GET THROUGH THE SCREEN')
    item('caption', W(2, 'screeners'), t1, text='STOP THE BALL · FIND THE ROLLER')
    t0 = cut['c1b']
    cut['c1c'] = r3(S(4) - 0.2)
    t1 = cut['c1c']
    clip('01-five', t0, t1, 'drop-good', [(t0, 2.06), (W(3, 'tags') + 0.2, 2.06), (t1, 3.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('drop-good', t0, t1) + [ring('X3', W(3, 'low') - 0.1, W(3, 'other') - 0.1, GOLD, 1.0, True), space(-0.3, 2.6, W(3, 'protects'), W(3, 'other') - 0.1, 1.1),
                                     ring('X4', W(3, 'other'), W(3, 'It') - 0.1, GOLD, 0.9), ring('X2', W(3, 'other'), W(3, 'It') - 0.1, GOLD, 0.9),
                                     band(DEF, W(3, 'It'), t1, WHITE, 0.16)],
         [pin('X3', 'LOW MAN', W(3, 'low'), W(3, 'other') - 0.1, 'gold'), pin('X4', 'HELP', W(3, 'other'), W(3, 'It') - 0.1, 'gold'),
          pin('X2', 'HELP', W(3, 'other') + 0.15, W(3, 'It') - 0.1, 'gold')])
    item('caption', W(3, 'low'), W(3, 'other') - 0.15, text='LOW MAN: PROTECT THE RIM · TAG THE ROLLER')
    item('caption', W(3, 'other'), W(3, 'It') - 0.15, text='WEAK SIDE: HELP · READY TO CLOSE OUT')
    item('caption', W(3, 'It'), t1, text='A FIVE-PLAYER JOB', tone='white')
    t0 = cut['c1c']
    cut['ch2'] = r3(S(5) - 0.6)
    t1 = cut['ch2']
    clip('01-factors', t0, t1, 'drop-good', [(t0, 3.2), (t1, 3.2001)], [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')], markers(t0, t1))
    item('point', t0 + 0.1, t1 + 0.2, heading='What decides the coverage', items=[
        {'text': 'Ball handler: shooter or driver?', 'at': r3(W(4, 'ball') - 0.05)},
        {'text': 'Screener: finisher or shooter?', 'at': r3(W(4, 'screener') - 0.05)},
        {'text': 'Your personnel', 'at': r3(W(4, 'personnel') - 0.05)},
        {'text': 'Screen location', 'at': r3(W(4, 'screen') - 0.05)},
        {'text': 'Offensive spacing', 'at': r3(W(4, 'spacing') - 0.05)},
        {'text': 'Game situation', 'at': r3(W(4, 'game') - 0.05)}])

    # =========================================================================================== CH2 DROP
    t0 = cut['ch2']
    item('chapter', t0, Ee(5) + 0.7, n=2, total=10, title='DROP COVERAGE', sub='Protect the rim. Concede space.')
    cut['c2b'] = r3(S(7) - 0.2)
    t1 = cut['c2b']
    g0 = Ee(5) + 0.4
    clip('02-drop', t0, t1, 'drop-good', [(g0, 0.3), (W(6, 'below') + 0.3, 1.9), (W(6, 'fights') - 0.2, 2.2), (W(6, 'behind') + 0.3, 3.05), (t1, 3.25)],
         [key(t0, CAM_MAIN), key(W(6, 'fights') - 0.6, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('drop-good', t0, t1) + [route('X5', 0.45, 2.15, g0, W(6, 'ball') + 0.6, WHITE, True), ring('X5', W(6, 'stays'), W(6, 'ball') - 0.1, GOLD),
                                     route('X1', 2.5, 4.0, W(6, 'fights') - 0.2, t1, WHITE, True), route('O1', 2.2, 4.1, W(6, 'fights') - 0.3, t1)],
         [pin('X5', 'BELOW THE SCREEN', W(6, 'stays'), W(6, 'ball') - 0.1, 'gold'), pin('X1', 'OVER THE TOP', W(6, 'fights'), t1, 'gold')])
    item('name', S(6) - 0.2, W(6, 'ball') - 0.1, text='DROP', sub='The big stays below the screen')
    item('caption', W(6, 'ball'), t1, text='OVER THE TOP · CHASE FROM BEHIND')
    t0 = cut['c2b']
    cut['c2c'] = r3(S(8) - 0.2)
    t1 = cut['c2c']
    clip('02-2v2', t0, t1, 'drop-good', [(t0, 3.25), (W(7, 'between') + 0.3, 3.85), (W(7, 'until'), 3.9), (t1, 4.3)],
         [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.96), 'linear')],
         std('drop-good', t0, t1) + [cov('X5', 'O1', W(7, 'two') - 0.1, W(7, 'until')), cov('X5', 'O5', W(7, 'two') - 0.1, W(7, 'until')),
                                     ring('X5', W(7, 'big') - 0.1, t1, GOLD, 1.0, True), route('X1', 3.25, 4.3, W(7, 'until'), t1, WHITE, True)],
         [pin('X5', '2 v 2: BALL + ROLLER', W(7, 'two'), W(7, 'until') - 0.1, 'gold'), pin('X1', 'RECOVERS', W(7, 'until'), t1, 'gold')])
    item('badge', W(7, 'between') - 0.2, W(7, 'until'), text='FREEZE')
    item('caption', S(7), t1, text='THE BIG BUYS TIME', sub='between the ball and the roller')
    t0 = cut['c2c']
    cut['c2d'] = r3(S(9) - 0.2)
    t1 = cut['c2d']
    gh = W(8, 'Here')
    clip('02-wins', t0, t1, 'drop-good', [(t0, 4.0), (gh - 0.2, 4.0001), (t1, 6.7)], [key(t0, CAM_PANEL), key(gh - 0.3, CAM_PANEL), key(gh + 0.2, CAM_MAIN), key(t1, CAM_MAIN)],
         std('drop-good', t0, t1) + passes('drop-good', 4.0, 99, gh, t1) + [route('X4', 4.4, 5.4, gh, t1, WHITE, True)])
    item('point', t0 + 0.1, gh - 0.2, heading='Drop: the goal', items=[
        {'text': 'Protect the rim', 'at': r3(W(8, 'protect') - 0.05)}, {'text': 'Limit the roll', 'at': r3(W(8, 'limit') - 0.05)},
        {'text': 'Keep the big near the paint', 'at': r3(W(8, 'keep') - 0.05)}])
    item('badge', gh - 0.1, t1, text='CORRECT')
    item('caption', gh, t1, text='NO LANE · NO ROLLER · BALL BACK OUT')
    t0 = cut['c2d']
    cut['c2e'] = r3(S(10) - 0.2)
    t1 = cut['c2e']
    mp = M['drop-pullup']
    clip('02-pullup', t0, t1, 'drop-pullup', [(t0, 1.2), (W(9, 'pulls') + 0.1, mp['shot'] - 0.05), (t1, DUR['drop-pullup'])],
         [key(t0, CAM_CLOSE_UP), key(t1, CAM_CLOSE_UP)],  # V4 V-BALLFRAME: no push-in, raised + 3 % wider
         std('drop-pullup', t0, t1) + [space(1.9, 6.6, W(9, 'space') - 0.2, t1, 1.25, color=RED), ring('X5', W(9, 'front') - 0.2, t1, RED, 0.9),
                                       ring('O1', W(9, 'shooter') - 0.1, t1, GOLD, 1.0, True)],
         [pin('O1', 'PULL-UP', W(9, 'pulls'), W(9, 'front') - 0.1, 'red'),  # V4: no stacking with TOO DEEP
           pin('X5', 'TOO DEEP', W(9, 'front'), t1, 'red')])
    item('badge', S(9), t1, text='THE COUNTER', tone='red')
    item('caption', S(9), W(9, 'Floaters') - 0.1, text='SPACE IN FRONT OF THE BIG', tone='red', sub='the pull-up jumper')
    item('caption', W(9, 'Floaters'), t1, text='FLOATERS LIVE THERE TOO', tone='red')
    t0 = cut['c2e']
    cut['c2f'] = r3(S(11) - 0.2)
    t1 = cut['c2f']
    mo = M['drop-pop']
    clip('02-pop', t0, t1, 'drop-pop', [(t0, 2.6), (W(10, 'pops') + 0.2, mo['p_pop'] + 0.1), (t1, DUR['drop-pop'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('drop-pop', t0, t1) + [route('O5', 3.2, 4.9, t0, t1), ring('O5', W(10, 'pops') - 0.2, t1, GOLD, 1.0, True),
                                    route('X5', mo['p_pop'] + 0.2, mo['shot'] + 0.4, W(10, 'big') - 0.2, t1, RED, True)] + passes('drop-pop', 0, 99, t0, t1),
         [pin('X5', 'TOO DEEP TO CLOSE OUT', W(10, 'big'), t1, 'red')])
    item('badge', S(10), t1, text='THE COUNTER', tone='red')
    item('caption', S(10), t1, text='PICK AND POP', tone='red', sub='the big cannot close out')
    t0 = cut['c2f']
    cut['ch3'] = r3(S(12) - 0.6)
    t1 = cut['ch3']
    # V3 (audit 004-01): two separate decisions: the big's depth, then the guard's path (over the top / under the screen)
    tA, tU = r3(W(11, 'And') - 0.15), r3(W(11, 'or') - 0.1)
    clip('02-depth', t0, tA, 'drop-good', [(t0, 1.95), (tA, 1.9501)], [key(t0, CAM_CLOSE), key(tA, push(CAM_CLOSE, 0.96), 'linear')],
         markers(t0, tA) + [scr_ind(t0, tA), space(0.55, 5.1, W(11, 'deeper'), tA, 0.75, color=WHITE), ftext('DEEP DROP', 0.55, 4.15, W(11, 'deeper') + 0.1, tA, 0.5),
                            space(0.95, 7.55, W(11, 'higher'), tA, 0.75), ftext('HIGHER · AT THE LEVEL', 2.95, 7.55, W(11, 'higher') + 0.1, tA, 0.5, GOLD)])
    item('point', S(11) - 0.1, tA, heading='Two separate decisions', items=[
        {'text': "1 · The big's depth", 'at': r3(W(11, 'depth') - 0.3)}, {'text': 'Non-shooter → deeper', 'at': r3(W(11, 'deeper') - 0.1), 'tone': 'white'},
        {'text': 'Shooter → higher', 'at': r3(W(11, 'higher') - 0.1), 'tone': 'white'}])
    clip('02-over', tA, tU, 'drop-good', [(tA, 1.9), (W(11, 'over') + 0.2, 2.5), (tU, 3.3)], [key(tA, CAM_CLOSE), key(tU, CAM_CLOSE)],
         std('drop-good', tA, tU) + [route('X1', 2.5, 3.6, W(11, 'over') - 0.2, tU, GOLD, True), ring('X1', W(11, 'over') - 0.1, tU, GOLD, 1.0, True)],
         [pin('X1', 'OVER THE TOP · VS A SHOOTER', W(11, 'over'), tU, 'gold')])
    item('caption', tA + 0.1, tU, text="2 · THE GUARD'S PATH", sub='over the top against a shooter')
    clip('02-under', tU, t1, 'drop-under', [(tU, 2.0), (W(11, 'under') + 0.2, 2.6), (t1, 4.4)], [key(tU, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('drop-under', tU, t1) + [route('X1', 2.25, 3.6, W(11, 'under') - 0.2, t1, WHITE, True), ring('X1', W(11, 'under') - 0.1, t1, WHITE, 1.0, True)],
         [pin('X1', 'UNDER THE SCREEN · VS A NON-SHOOTER', W(11, 'under'), t1, 'white')])
    item('caption', tU, t1, text="2 · THE GUARD'S PATH", sub='under the screen against a player who will not shoot')

    # =========================================================================================== CH3 HEDGE
    t0 = cut['ch3']
    item('chapter', t0, Ee(12) + 0.7, n=3, total=10, title='HEDGE AND AT THE LEVEL', sub='Show. Force it wide. Recover.')
    cut['c3b'] = r3(S(14) - 0.2)
    t1 = cut['c3b']
    mh = M['hedge-good']
    g0 = Ee(12) + 0.4
    clip('03-hedge', t0, t1, 'hedge-good', [(g0, 0.9), (W(13, 'jumps') + 0.1, 1.95), (W(13, 'force') + 0.2, 2.75), (t1, 3.25)],
         [key(t0, CAM_MAIN), key(W(13, 'jumps') - 0.5, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('hedge-good', t0, t1) + [route('X5', 1.9, 2.7, W(13, 'jumps') - 0.1, t1, GOLD, True), ring('X5', W(13, 'jumps'), t1, GOLD, 1.0, True),
                                      route('O1', 2.2, 3.9, W(13, 'force') - 0.2, t1)],
         [pin('X5', 'HEDGE: ABOVE THE SCREEN', W(13, 'jumps'), W(13, 'force') - 0.1, 'gold'), pin('O1', 'FORCED WIDE', W(13, 'force'), t1, 'gold')])
    item('name', S(13) - 0.2, W(13, 'force') - 0.1, text='HEDGE', sub='The big jumps out above the screen')
    t0 = cut['c3b']
    cut['c3c'] = r3(S(15) - 0.2)
    t1 = cut['c3c']
    gt = W(14, 'Timing')
    clip('03-recover', t0, t1, 'hedge-good', [(t0, 3.25), (W(14, 'recovers') + 0.3, 3.4), (W(14, 'goes') + 0.2, 3.7), (W(14, 'tags') + 0.3, 4.45), (gt, 4.55), (t1, 4.56)],
         [key(t0, CAM_CLOSE), key(gt - 0.3, CAM_MAIN), key(gt, CAM_PANEL), key(t1, CAM_PANEL)],
         std('hedge-good', t0, t1) + [route('X1', 2.6, 3.6, t0, W(14, 'hedge')), route('X5', 3.25, 4.7, W(14, 'goes') - 0.2, gt, GOLD, True),
                                      ring('X3', W(14, 'low') - 0.1, gt, GOLD, 1.0, True), cov('X3', 'O5', W(14, 'tags'), gt, GOLD)],
         [pin('X1', 'RECOVERS', W(14, 'recovers') - 0.2, W(14, 'hedge') - 0.1, 'gold'), pin('X5', 'BACK TO THE ROLLER', W(14, 'hedge'), W(14, 'low') - 0.1, 'gold'),
          pin('X3', 'TAG', W(14, 'tags'), gt - 0.1, 'gold')])
    item('point', gt - 0.1, t1 + 0.2, heading='What decides it', items=[
        {'text': 'Timing', 'at': r3(gt)}, {'text': 'Communication', 'at': r3(W(14, 'communication'))}, {'text': 'Recovery speed', 'at': r3(W(14, 'recovery'))},
        {'text': 'Body position · help-side rotation', 'at': r3(W(14, 'decide')), 'tone': 'white'}])
    t0 = cut['c3c']
    cut['c3d'] = r3(S(16) - 0.2)
    t1 = cut['c3d']
    gh = W(15, 'Here')
    clip('03-works', t0, t1, 'hedge-good', [(t0, 1.6), (gh - 0.1, 1.6001), (t1, 5.6)],
         [key(t0, CAM_PANEL), key(gh - 0.2, CAM_PANEL), key(gh + 0.1, CAM_MAIN), key(t1, CAM_MAIN)],
         std('hedge-good', t0, t1) + [ring('X1', W(15, 'Two') - 0.1, W(15, 'one') - 0.1, GOLD, 0.95), ring('X5', W(15, 'Two') - 0.1, W(15, 'one') - 0.1, GOLD, 0.95),
                                      ring('X3', W(15, 'one') - 0.1, t1, GOLD, 0.95, True)], maxv=0.65)
    item('point', t0 + 0.1, gh - 0.2, heading='Hedge: the goal', items=[
        {'text': 'Break the rhythm', 'at': r3(W(15, 'break') - 0.05)}, {'text': 'Stop penetration', 'at': r3(W(15, 'stop') - 0.05)}])
    item('badge', gh - 0.1, t1, text='REPLAY · SLOW MOTION')
    item('caption', gh, t1, text='TWO RECOVERIES · ONE TAG')
    t0 = cut['c3d']
    cut['c3lv'] = r3(S('16+1') - 0.6)
    t1 = cut['c3lv']
    ml = M['hedge-late']
    clip('03-late', t0, t1, 'hedge-late', [(t0, 1.7), (W(16, 'quick'), ml['p_roll'] - 0.1), (W(16, 'Short') - 0.2, ml['layup_in'] + 0.3), (t1, DUR['hedge-late'])],
         [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('hedge-late', t0, t1) + [ring('X5', W(16, 'recovery') - 0.2, W(16, 'quick'), RED, 0.95), space(0.5, 6.4, W(16, 'recovery'), W(16, 'Short') - 0.3, 1.0, color=RED),
                                      route('O5', 2.65, ml['p_roll_c'], W(16, 'recovery') - 0.4, t1)] + passes('hedge-late', 0, 99, t0, t1, GOLD),
         [pin('X5', 'LATE', W(16, 'recovery'), W(16, 'finds') - 0.3, 'red'), pin('O5', 'BEHIND THE HEDGE', W(16, 'finds') - 0.2, t1, 'gold')])  # V4 C-004-2
    item('badge', S(16), t1, text='THE COUNTER', tone='red')
    item('caption', S(16), W(16, 'Short') - 0.1, text='LATE RECOVERY → PASS BEHIND THE HEDGE', tone='red')
    item('caption', W(16, 'Short'), t1, text='SHORT ROLLS · SLIPS · QUICK PASSES', tone='red', sub='all attack the recovery time')

    # ---------------------------------------------------------------- V3 (audit 004-04): AT THE LEVEL (4 new lines)
    a1, a2, a3, a4 = '16+1', '16+2', '16+3', '16+4'
    mv = M['level-good']
    t0 = cut['c3lv']
    cut['c3lv2'] = r3(S(a2) - 0.2)
    t1 = cut['c3lv2']
    clip('03-level', t0, t1, 'level-good', [(t0, 0.6), (W(a1, 'steps') + 0.1, 1.6), (W(a1, 'not') + 0.1, 2.0), (W(a1, 'slows') + 0.2, 2.6), (W(a1, 'close') + 0.2, 3.05), (t1, 3.2)],
         [key(t0, CAM_MAIN), key(W(a1, 'steps') - 0.3, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('level-good', t0, t1) + [ring('X5', W(a1, 'steps') - 0.1, t1, GOLD, 1.0, True),
                                      ftext('HEDGE SPOT', 1.9, 10.5, W(a1, 'not') - 0.1, W(a1, 'shows'), 0.55, WHITE), ftext('DROP SPOT', 0.85, 5.6, W(a1, 'not') - 0.1, W(a1, 'shows'), 0.55, WHITE),
                                      cov('X5', 'O5', W(a1, 'close') - 0.1, t1, GOLD)],
         [pin('X5', 'AT THE LEVEL · NOT ABOVE', W(a1, 'steps'), W(a1, 'shows') - 0.1, 'gold'), pin('X5', 'SHOWS · SLOWS THE BALL', W(a1, 'shows'), W(a1, 'close') - 0.1, 'gold'),
          pin('X5', 'CLOSE TO THE ROLLER', W(a1, 'close'), t1, 'gold')])
    item('name', S(a1) - 0.2, W(a1, 'shows') - 0.1, text='AT THE LEVEL', sub='The big meets the screen at its level')
    t0 = cut['c3lv2']
    cut['c3lv3'] = r3(S(a3) - 0.2)
    t1 = cut['c3lv3']
    clip('03-level-back', t0, t1, 'level-good', [(t0, 2.4), (W(a2, 'fast') + 0.1, 3.3), (W(a2, 'retreats') + 0.3, 3.9), (W(a2, 'tags') + 0.3, 4.4), (t1, 4.6)],
         [key(t0, CAM_CLOSE), key(t1, CAM_MAIN)],
         std('level-good', t0, t1) + [route('X1', 2.5, 3.4, t0, W(a2, 'As')), ring('X1', S(a2), W(a2, 'As'), GOLD, 1.0, True),
                                      route('X5', mv['back'], mv['back'] + 1.2, W(a2, 'retreats') - 0.3, t1, GOLD, True), ring('X3', W(a2, 'low') - 0.1, t1, GOLD, 1.0, True),
                                      cov('X3', 'O5', W(a2, 'tags'), t1, GOLD)],
         [pin('X1', 'OVER THE TOP · FAST', S(a2) + 0.1, W(a2, 'As') - 0.1, 'gold'), pin('X5', 'BACK TO THE ROLLER', W(a2, 'retreats') - 0.2, W(a2, 'low') - 0.1, 'gold'),
          pin('X3', 'TAG', W(a2, 'tags') - 0.1, t1, 'gold')])
    t0 = cut['c3lv3']
    cut['c3lv4'] = r3(S(a4) - 0.2)
    t1 = cut['c3lv4']
    clip('03-level-why', t0, t1, 'level-good', [(t0, 4.6), (t1, DUR['level-good'])], [key(t0, CAM_MAIN), key(t0 + 0.6, CAM_PANEL), key(t1, CAM_PANEL)],
         std('level-good', t0, t1) + passes('level-good', 0, 99, t0, t1), maxv=0.6)
    item('point', t0 + 0.2, t1 + 0.2, heading='At the level', items=[
        {'text': 'Between drop and hedge', 'at': r3(W(a3, 'between') - 0.1)}, {'text': 'More pressure than drop', 'at': r3(W(a3, 'more') - 0.1)},
        {'text': 'Less risk than a hedge', 'at': r3(W(a3, 'less') - 0.1)}, {'text': 'Use it: pull-up shooter · mobile big', 'at': r3(W(a3, 'Use') - 0.1), 'tone': 'white'}])
    t0 = cut['c3lv4']
    cut['ch4'] = r3(S(17) - 0.6)
    t1 = cut['ch4']
    mk = M['level-late']
    clip('03-level-late', t0, t1, 'level-late', [(t0, 2.0), (W(a4, 'slow') + 0.1, 2.9), (W(a4, 'pocket'), mk['p_roll'] - 0.05), (W(a4, 'behind') + 0.2, mk['p_roll_c'] + 0.3),
                                                 (t1, DUR['level-late'] - 0.3)],
         [key(t0, CAM_CLOSE), key(W(a4, 'behind'), CAM_CLOSE), key(t1, CAM_MAIN)],
         std('level-late', t0, t1) + passes('level-late', 0, 99, t0, t1, GOLD) + [ring('X1', W(a4, 'guard') - 0.1, W(a4, 'pocket'), RED, 0.95),
                                                                                 ring('O5', W(a4, 'short') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X1', 'SLOW OVER THE TOP', W(a4, 'guard'), W(a4, 'pocket') - 0.1, 'red'), pin('O5', 'SHORT ROLL · BEHIND THE BIG', W(a4, 'short') - 0.1, t1, 'gold'),
          ppin('O3', '4 V 3', mk['p_kick_c'] - 0.2, mk['shot_in'], 'gold')])
    item('badge', S(a4), t1, text='THE COUNTER', tone='red')
    item('caption', S(a4), t1, text='SLOW GUARD → POCKET PASS · SHORT ROLL', tone='red', sub='they get behind the big')

    # =========================================================================================== CH4 SWITCH
    t0 = cut['ch4']
    item('chapter', t0, Ee(17) + 0.7, n=4, total=10, title='SWITCH COVERAGE', sub='Exchange assignments. Keep the pressure.')
    cut['c4b'] = r3(S(19) - 0.2)
    t1 = cut['c4b']
    ms = M['switch-good']
    g0 = Ee(17) + 0.4
    clip('04-switch', t0, t1, 'switch-good', [(g0, 0.5), (W(18, 'call') + 0.2, 1.25), (W(18, 'steps') + 0.1, 2.15), (W(18, 'stays') + 0.2, 2.95), (t1, 3.9)],
         [key(t0, CAM_MAIN), key(W(18, 'call') - 0.3, CAM_CLOSE), key(t1, CAM_CLOSE)],
         std('switch-good', t0, t1) + [ring('X5', W(18, 'steps') - 0.1, W(18, 'stays'), GOLD, 1.0), ring('X1', W(18, 'stays') - 0.1, t1, GOLD, 1.0),
                                       route('X1', 2.4, 4.6, W(18, 'stays') - 0.3, t1, WHITE, True), cov('X1', 'O5', W(18, 'attached'), t1, GOLD)],
         [pin('X5', '"SWITCH!"', W(18, 'call') - 0.1, W(18, 'steps') - 0.1, 'gold'), pin('X5', 'STEPS UP FLAT · TAKES THE BALL', W(18, 'steps'), W(18, 'stays') - 0.1, 'gold'),
          pin('X1', 'ATTACHED TO THE ROLLER', W(18, 'stays'), t1, 'gold')])
    item('name', S(18) - 0.2, W(18, 'steps') - 0.1, text='SWITCH', sub='The call comes before the screen')
    t0 = cut['c4b']
    cut['c4c'] = r3(S(20) - 0.2)
    t1 = cut['c4c']
    clip('04-goal', t0, t1, 'switch-good', [(t0, 3.9), (t1, DUR['switch-good'])], [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         std('switch-good', t0, t1) + passes('switch-good', 0, 99, t0, t1))
    item('point', t0 + 0.1, t1 + 0.2, heading='Switch: the goal', items=[
        {'text': 'Continuous ball pressure', 'at': r3(W(19, 'continuous') - 0.05)}, {'text': 'No advantage from the screen', 'at': r3(W(19, 'no') - 0.05)},
        {'text': 'Simpler rotations', 'at': r3(W(19, 'simpler') - 0.05)}])
    t0 = cut['c4c']
    cut['c4d'] = r3(S(21) - 0.2)
    t1 = cut['c4d']
    clip('04-mismatch', t0, t1, 'switch-good', [(t0, 3.3), (t1, 3.3001)], [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95), 'linear')],
         markers(t0, t1) + [ring('X5', W(20, 'big') - 0.1, t1, RED, 1.0, True), ring('X1', W(20, 'small') - 0.1, t1, RED, 1.0, True)],
         [pin('X5', 'BIG ON A QUICK GUARD', W(20, 'big'), t1, 'red', place=3), pin('X1', 'SMALL ON A POST PLAYER', W(20, 'small'), t1, 'red', place=0)])  # V4 C-004-2
    item('badge', S(20), t1, text='THE RISK', tone='red')
    item('caption', S(20), t1, text='MISMATCHES', tone='red', sub='isolations · post-ups · early slips')
    t0 = cut['c4d']
    cut['c4e'] = r3(S(22) - 0.2)
    t1 = cut['c4e']
    mb = M['switch-bad']
    clip('04-bad', t0, t1, 'switch-bad', [(t0, 1.4), (W(21, 'late') + 0.1, 2.55), (W(21, 'drives') + 0.1, 3.9), (t1, DUR['switch-bad'])],
         [key(t0, CAM_CLOSE), key(W(21, 'drives') - 0.3, CAM_CLOSE), key(t1, CAM_MAIN)],
         std('switch-bad', t0, t1) + [cov('X1', 'X5', W(21, 'separation') - 0.2, W(21, 'gap') + 0.8, RED), route('O1', 2.2, 4.0, W(21, 'drives') - 0.4, t1, GOLD),
                                      # V6 (owner 16 Dec, Error 03): the gap disc sits on the REAL opening between X1 and X5
                                      # (midpoint of the new, wider separation; was (0.95, 7.6)) and lands with the link
                                      space(0.85, 7.95, W(21, 'separation') - 0.2, W(21, 'gap') + 1.0, 0.85, color=RED)],
         [pin('X5', 'LATE CALL', W(21, 'late') - 0.1, W(21, 'separation') - 0.1, 'red'), pin('X1', 'GAP', W(21, 'separation'), W(21, 'gap') + 0.5, 'red')])
    item('badge', S(21), t1, text='MISTAKE', tone='red')
    item('caption', S(21), t1, text='A POOR SWITCH', tone='red', sub='late call · separation · drive through the gap')
    t0 = cut['c4e']
    cut['ch5'] = r3(S(23) - 0.6)
    t1 = cut['ch5']
    clip('04-scram', t0, t1, 'scram', [(t0, 0.0), (W(22, 'scram') - 0.2, 0.4), (W(22, 'small') + 0.4, 2.6), (t1, 4.6)],
         [key(t0, CAM_LEFT), key(t1, CAM_LEFT)],
         markers(t0, t1) + [ring('X1', t0 + 0.2, W(22, 'scram') - 0.1, RED, 1.0), route('X4', 0.7, 1.8, W(22, 'scram') - 0.3, t1, GOLD, True),
                            route('X1', 1.15, 3.3, W(22, 'small') - 0.3, t1, GOLD, True)],
         [pin('X1', 'MISMATCH INSIDE', t0 + 0.3, W(22, 'scram') - 0.1, 'red'), pin('X4', 'SCRAM: FRONTS THE POST', W(22, 'weakside') - 0.1, W(22, 'small') - 0.1, 'gold'),
          pin('X1', 'RUNS OUT', W(22, 'small'), t1, 'gold')])
    item('name', S(22) - 0.1, t1, text='SCRAM SWITCH', sub='Fix the mismatch before the entry pass', tone='gold')

    # =========================================================================================== CH5 BLITZ
    t0 = cut['ch5']
    item('chapter', t0, Ee(23) + 0.7, n=5, total=10, title='BLITZ COVERAGE', sub='Two on the ball. Three behind.')
    cut['c5b'] = r3(S(25) - 0.2)
    t1 = cut['c5b']
    mz = M['blitz-good']
    g0 = Ee(23) + 0.4
    g3 = W(24, 'Three')
    clip('05-trap', t0, t1, 'blitz-good', [(g0, 0.9), (W(24, 'trap') + 0.2, 2.3), (W(24, 'shoulder') + 0.3, 3.05), (g3, 3.1), (t1, 3.1001)],
         [key(t0, CAM_MAIN), key(W(24, 'trap') - 0.4, CAM_CLOSE), key(g3 - 0.3, CAM_CLOSE), key(g3 + 0.2, CAM_MAIN), key(t1, CAM_MAIN)],
         std('blitz-good', t0, t1) + [ring('X1', W(24, 'trap'), g3, GOLD, 0.95, True), ring('X5', W(24, 'trap'), g3, GOLD, 0.95, True), cov('X1', 'X5', W(24, 'shoulder'), g3, GOLD),
                                      band(['X2', 'X3', 'X4'], g3, t1, WHITE, 0.2), band(['O2', 'O3', 'O4', 'O5'], W(24, 'four') - 0.1, t1, GOLD, 0.14),
                                      ring('X3', W(24, 'low') - 0.1, t1, GOLD, 1.0, True), cov('X3', 'O5', W(24, 'takes'), t1, GOLD)],
         [pin('X5', 'TRAP', W(24, 'trap'), g3 - 0.1, 'gold'), pin('X1', 'SHOULDER TO SHOULDER', W(24, 'shoulder'), g3 - 0.1, 'gold'),
          pin('X3', 'LOW MAN TAKES THE ROLLER', W(24, 'low'), t1, 'gold')])
    item('name', S(24) - 0.2, g3 - 0.1, text='BLITZ', sub='Both defenders trap the ball')
    item('badge', g3, t1, text='FREEZE · 3 v 4')
    item('caption', g3, t1, text='THREE DEFENDERS · FOUR ATTACKERS')
    t0 = cut['c5b']
    cut['c5c'] = r3(S(26) - 0.2)
    t1 = cut['c5c']
    gh = W(25, 'Here')
    clip('05-wins', t0, t1, 'blitz-good', [(t0, 3.1), (gh - 0.2, 3.1001), (t1, DUR['blitz-good'])], [key(t0, CAM_PANEL), key(gh - 0.3, CAM_PANEL), key(gh + 0.1, CAM_MAIN), key(t1, CAM_MAIN)],
         std('blitz-good', t0, t1) + passes('blitz-good', 0, 99, gh, t1) + [route('O1', 3.1, 4.1, gh, t1)])
    item('point', t0 + 0.1, gh - 0.2, heading='Blitz: the goal', items=[
        {'text': "Ball out of the best player's hands", 'at': r3(W(25, 'take') - 0.05)}, {'text': 'Force rushed decisions', 'at': r3(W(25, 'force') - 0.05)},
        {'text': 'Create turnovers', 'at': r3(W(25, 'decisions') + 0.2), 'tone': 'white'}])
    item('badge', gh - 0.1, t1, text='CORRECT')
    item('caption', gh, t1, text='THE BALL GOES BACK · THE CLOCK RUNS')
    t0 = cut['c5c']
    cut['c5d'] = r3(S(27) - 0.2)
    t1 = cut['c5d']
    mk = M['blitz-short']
    clip('05-short', t0, t1, 'blitz-short', [(t0, 2.3), (W(26, 'short') + 0.2, mk['p_short_c']), (W(26, 'steps') + 0.1, mk['p_corner'] - 0.15), (r3(W(26, 'steps') + 0.1 + (mk['p_corner_c'] - mk['p_corner'] + 0.15) / 0.95), mk['p_corner_c']), (t1, DUR['blitz-short'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('blitz-short', t0, t1) + passes('blitz-short', 0, 99, t0, t1, GOLD) + [band(['O2', 'O3', 'O4', 'O5'], W(26, 'four') - 0.1, W(26, 'short') - 0.1, GOLD, 0.16),
                                                                                    ring('O5', W(26, 'short') - 0.1, W(26, 'steps'), GOLD, 1.0, True), ring('X3', W(26, 'steps') - 0.1, W(26, 'corner'), RED, 0.95),
                                                                                    space(-6.4, 1.5, W(26, 'weakside') - 0.1, t1, 1.0), route('X4', mk['p_corner'] + 0.2, mk['shot'] + 0.3, W(26, 'corner'), t1, RED, True)],
         [pin('O5', 'SHORT ROLL', W(26, 'short'), W(26, 'steps') - 0.1, 'gold'), pin('X3', 'STEPS UP', W(26, 'steps'), W(26, 'corner') - 0.1, 'red'),
          pin('O3', 'OPEN CORNER', W(26, 'corner'), t1, 'gold')])
    item('badge', S(26), t1, text='THE COUNTER', tone='red')
    item('caption', S(26), t1, text='4 v 3 BEHIND THE TRAP', tone='red', sub='short roll → weak-side corner')
    t0 = cut['c5d']
    cut['ch6'] = r3(S(28) - 0.6)
    t1 = cut['ch6']
    clip('05-vs', t0, t1, 'blitz-good', [(t0, 3.0), (t1, 3.0001)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('diagram', t0, t1 + 0.3, heading='HEDGE VERSUS BLITZ', panels=[
        {'play': 'hedge-good', 't0': 1.5, 't1': 5.3, 'label': 'HEDGE', 'sub': 'stops the ball · goes back', 'tone': 'gold', 'ring': ['X5']},
        {'play': 'blitz-good', 't0': 1.5, 't1': 5.3, 'label': 'BLITZ', 'sub': 'stays · forces the ball out · 4 v 3 behind', 'tone': 'white', 'ring': ['X5', 'X1']}])

    # =========================================================================================== CH6 ICE
    t0 = cut['ch6']
    item('chapter', t0, Ee(28) + 0.7, n=6, total=10, title='ICE COVERAGE', sub='Side pick and roll. No middle.')
    cut['c6b'] = r3(S(30) - 0.2)
    t1 = cut['c6b']
    mi = M['ice-good']
    g0 = Ee(28) + 0.3
    clip('06-ice', t0, t1, 'ice-good', [(g0, 0.0), (W(29, 'Before') + 0.2, 0.55), (W(29, 'top') + 0.3, 1.55), (W(29, 'middle') + 0.3, 2.0), (t1, 2.1)],
         [key(t0, CAM_ICE_PANEL), key(t1, CAM_ICE_PANEL)],
         std('ice-good', t0, t1) + [route('X1', 0.7, 1.7, W(29, 'jumps') - 0.4, t1, GOLD, True), ring('X1', W(29, 'jumps') - 0.1, t1, GOLD, 1.0, True),
                                    {'type': 'deny', 'player': 'X1', 'toward': E(2.6, 9.0), 'color': GOLD, 'from': W(29, 'middle') - 0.2, 'to': t1},
                                    space(2.4, 8.4, W(29, 'middle') - 0.1, t1, 1.0, color=RED)],
         [pin('X1', 'TOP SIDE · NO MIDDLE', W(29, 'top'), t1, 'gold')])
    item('name', S(29) - 0.2, W(29, 'Before') - 0.1, text='ICE', sub='For side pick and rolls')
    item('caption', W(29, 'Before'), t1, text='SET THE ANGLE BEFORE THE SCREEN')
    t0 = cut['c6b']
    cut['c6c'] = r3(S(31) - 0.2)
    t1 = cut['c6c']
    clip('06-contain', t0, t1, 'ice-good', [(t0, 2.1), (W(30, 'baseline') + 0.2, 2.9), (W(30, 'contain') + 0.2, 3.7), (t1, DUR['ice-good'])],
         [key(t0, CAM_ICE), key(t1, CAM_ICE)],
         std('ice-good', t0, t1) + [route('O1', 2.2, 3.7, t0, W(30, 'contain') + 0.5), ring('X5', W(30, 'screeners') - 0.1, W(30, 'weak') - 0.1, GOLD, 1.0, True),
                                    band(['X2', 'X3', 'X4'], W(30, 'weak') - 0.1, t1, WHITE, 0.18)] + passes('ice-good', 0, 99, t0, t1),
         [pin('O1', 'TO THE BASELINE', W(30, 'baseline') - 0.2, W(30, 'screeners') - 0.1, 'gold'), pin('X5', 'DROPS BASELINE SIDE · CONTAINS', W(30, 'screeners'), W(30, 'weak') - 0.1, 'gold')])
    item('caption', S(30), t1, text='SIDELINE · BASELINE · CONTAIN', sub='the weak side stays in help')
    t0 = cut['c6c']
    gA = W(31, 'Also')
    cut['c6d'] = r3(gA - 0.25)
    t1 = cut['c6d']
    mx = M['ice-bad']
    clip('06-bad', t0, t1, 'ice-bad', [(t0, 1.1), (W(31, 'late') + 0.2, 2.15), (W(31, 'middle') + 0.2, 3.5), (t1, DUR['ice-bad'])],
         [key(t0, CAM_ICE), key(t1, CAM_ICE)],
         std('ice-bad', t0, t1) + [ring('X1', W(31, 'angle') - 0.2, W(31, 'turns'), RED, 1.0), route('O1', 2.2, 4.3, W(31, 'turns') - 0.3, t1, GOLD), space(1.6, 6.4, W(31, 'middle') - 0.1, t1, 1.1, color=RED)],
         [pin('X1', 'SQUARE · ANGLE TOO LATE', W(31, 'angle') - 0.1, W(31, 'turns') - 0.1, 'red'), pin('O1', 'INTO THE MIDDLE', W(31, 'turns'), t1, 'red', dy=-150)])  # V4 V-LABEL-COVER
    item('badge', S(31), t1, text='MISTAKE', tone='red')
    item('caption', S(31), t1, text='ANGLE SET LATE → MIDDLE DRIVE', tone='red', sub='the defense collapses')
    t0 = cut['c6d']
    cut['ch7'] = r3(S(32) - 0.6)
    t1 = cut['ch7']
    mq = M['ice-pop']
    clip('06-pop', t0, t1, 'ice-pop', [(t0, 2.9), (W(31, 'pop') + 0.2, mq['p_pop']), (t1, DUR['ice-pop'])], [key(t0, CAM_ICE), key(t1, CAM_ICE)],
         std('ice-pop', t0, t1) + passes('ice-pop', 0, 99, t0, t1) + [ring('O5', W(31, 'pop') - 0.2, t1, GOLD, 1.0, True), route('X5', mq['p_pop'] + 0.2, mq['shot'] + 0.3, t0, t1, RED, True)],
         [pin('O5', 'THE POP', W(31, 'pop'), t1, 'gold')])
    item('caption', gA, t1, text='PREPARE FOR: THE POP · RE-SCREENS · BASELINE DRIVES', tone='white')

    # =========================================================================================== CH7 COMPARISON
    t0 = cut['ch7']
    item('chapter', t0, Ee(32) + 0.6, n=7, total=10, title='COMPARING THE COVERAGES')
    cut['c7b'] = r3(S(34) - 0.2)
    t1 = cut['c7b']
    clip('07-table', t0, t1, 'drop-good', [(t0, 2.1), (t1, 2.1001)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    ts = Ee(32) + 0.4
    item('table', ts, t1 + 0.3, heading='THE COVERAGES · SAME ACTION', cols=[
        {'text': 'DROP', 'at': r3(W(33, 'Drop') - 0.1)}, {'text': 'AT THE LEVEL', 'at': r3(W(33, 'At') - 0.1)}, {'text': 'HEDGE', 'at': r3(W(33, 'Hedge') - 0.1)}, {'text': 'SWITCH', 'at': r3(W(33, 'Switch') - 0.1)},
        {'text': 'BLITZ', 'at': r3(W(33, 'Blitz') - 0.1)}, {'text': 'ICE', 'at': r3(W(33, 'Ice') - 0.1)}],
        rows=[{'label': 'Primary objective', 'at': ts, 'cells': ['Protect the rim', 'Slow the ball, stay near the roller', 'Disrupt, then recover', 'Constant pressure', 'Take the ball away', 'Keep the ball out of the middle']},
              {'label': 'Ball pressure', 'at': ts + 0.15, 'cells': ['Low', 'Medium', 'High, briefly', 'High', 'Maximum', 'Medium, directional']},
              {'label': 'Rim protection', 'at': ts + 0.3, 'cells': ['High', 'Medium-high', 'Medium', 'Depends on matchups', 'Low: 3 v 4 behind', 'High: big on the baseline side']},
              {'label': 'Rotations', 'at': ts + 0.45, 'cells': ['Few', 'Tag + one recovery', 'Tag + two recoveries', 'Few (scram if needed)', 'Many', 'Few: weak side in help']},
              {'label': 'Threat neutralized', 'at': ts + 0.6, 'cells': ['Drives, rolls to the rim', 'The pull-up jumper', 'Rhythm, first penetration', 'The screen advantage', 'An elite creator', 'Middle penetration']},
              {'label': 'Offensive counters', 'at': ts + 0.75, 'cells': ['Pull-up, floater, pop', 'Pocket pass, short roll', 'Short roll, slip, pass behind', 'Mismatch, post-up, slip', 'Short roll 4 v 3, corner', 'Pop, re-screen, baseline']},
              {'label': 'Personnel', 'at': ts + 0.9, 'cells': ['Rim-protecting big', 'Mobile big', 'Mobile big, quick feet', 'Interchangeable defenders', 'Long trappers, sharp rotators', 'Disciplined on-ball defender']}])
    t0 = cut['c7b']
    cut['ch8'] = r3(S(35) - 0.6)
    t1 = cut['ch8']
    clip('07-diag', t0, t1, 'drop-good', [(t0, 2.1), (t1, 2.1001)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('diagram', t0, t1 + 0.3, heading='SAME OFFENSE · DIFFERENT ANSWERS', panels=[
        {'play': 'drop-good', 't0': 1.4, 't1': 4.4, 'label': 'DROP', 'tone': 'gold', 'ring': ['X5'], 'trail': 1.4},
        {'play': 'hedge-good', 't0': 1.4, 't1': 4.4, 'label': 'HEDGE', 'tone': 'gold', 'ring': ['X5'], 'trail': 1.4},
        {'play': 'level-good', 't0': 1.4, 't1': 4.4, 'label': 'AT THE LEVEL', 'tone': 'gold', 'ring': ['X5'], 'trail': 1.4},
        {'play': 'switch-good', 't0': 1.4, 't1': 4.4, 'label': 'SWITCH', 'tone': 'gold', 'ring': ['X5'], 'trail': 1.4},
        {'play': 'blitz-good', 't0': 1.4, 't1': 4.4, 'label': 'BLITZ', 'tone': 'gold', 'ring': ['X5'], 'trail': 1.4},
        {'play': 'ice-good', 't0': 0.4, 't1': 3.6, 'label': 'ICE · SIDE', 'tone': 'white', 'ring': ['X1'], 'trail': 1.4}],
        cols=3, note='NO PERFECT COVERAGE', noteSub='opponent · personnel · situation', noteAge=r3(S(34) - t0))

    # =========================================================================================== CH8 SCENARIOS
    t0 = cut['ch8']
    item('chapter', t0, Ee(35) + 0.6, n=8, total=10, title='CHOOSING THE RIGHT COVERAGE', sub='Five coaching scenarios')
    SC = [(36, 'drop-good', 1.2, 'Scenario 1', 'Driver · limited pull-up', 'DROP', 'Keep the paint full', 'A hot shooting night'),
          (37, 'hedge-good', 1.2, 'Scenario 2', 'Elite pick and roll shooter', 'HEDGE / AT THE LEVEL', 'Takes away the pull-up', 'The roller behind it'),
          (38, 'switch-good', 1.0, 'Scenario 3', 'Versatile, interchangeable lineup', 'SWITCH', 'Simple, no screen advantage', 'The weakest defender is targeted'),
          (39, 'blitz-good', 1.2, 'Scenario 4', 'One dominant creator', 'BLITZ', 'Make the others decide', 'Four against three'),
          (40, 'ice-good', 0.3, 'Scenario 5', 'Side PnR · no middle', 'ICE', 'Ball to the baseline', 'The pop · the re-screen')]
    for i, (k, play, ps, head, sit, covn, why, risk) in enumerate(SC):
        a = cut['ch8'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2)
        cams = [key(a, CAM_ICE_PANEL if play == 'ice-good' else CAM_LEFT), key(b, CAM_ICE_PANEL if play == 'ice-good' else CAM_LEFT)]
        clip(f'08-s{i + 1}', a, b, play, [(a, ps), (max(a + 0.1, S(k) - 0.1), ps + 0.001), (b, DUR[play])], cams, std(play, a, b) + passes(play, 0, 99, a, b))
        item('point', max(a, S(k) - 0.3), b + 0.1, side='left', heading=head, items=[
            {'text': sit, 'at': r3(S(k)), 'tone': 'white'}, {'text': covn, 'at': r3(S(k) + 1.4)},
            {'text': 'Why: ' + why, 'at': r3(S(k) + 2.2)}, {'text': 'Risk: ' + risk, 'at': r3(S(k) + 3.0), 'tone': 'red'}])
    t0 = r3(S(41) - 0.2)
    cut['ch9'] = r3(S(42) - 0.6)
    t1 = cut['ch9']
    clip('08-end', t0, t1, 'ice-good', [(t0, DUR['ice-good']), (t1, DUR['ice-good'])], [key(t0, CAM_ICE), key(t1, CAM_ICE)], markers(t0, t1))
    item('caption', S(41), t1 + 0.2, text='STARTING POINTS, NOT RULES', tone='white')

    # =========================================================================================== CH9 MISTAKES
    t0 = cut['ch9']
    item('chapter', t0, Ee(42) + 0.6, n=9, total=10, title='COMMON DEFENSIVE MISTAKES', sub='Incorrect → correct')
    MI = [(43, 'Call', 'nocall', 1.7, 'NO COMMUNICATION', 'switch-good', 0.9, 'CALL IT EARLY', ['X1'], CAM_CLOSE),
          (44, 'Set', 'ice-bad', 1.5, 'SQUARE ICE ANGLE', 'ice-good', 0.4, 'SET THE ANGLE FIRST', ['X1'], CAM_ICE),
          (45, 'Get', 'hedge-late', 2.0, 'SLOW HEDGE RECOVERY', 'hedge-good', 2.6, 'RECOVER ON TIME', ['X5'], CAM_CLOSE),
          (46, 'Stay', 'switch-bad', 2.0, 'SEPARATION IN THE SWITCH', 'switch-good', 1.8, 'STAY CONNECTED', ['X1', 'X5'], CAM_CLOSE),
          (47, 'Show', 'hedge-over', 1.6, 'OVERCOMMITTED HEDGE', 'hedge-good', 1.7, 'SHOW, THEN RECOVER', ['X5'], CAM_CLOSE),
          (48, 'Close', 'blitz-split', 2.1, 'SPLIT BLITZ', 'blitz-good', 2.0, 'CLOSE THE GAP', ['X1', 'X5'], CAM_CLOSE),
          (49, 'The', 'hedge-notag', 2.3, 'NOBODY TAGS THE ROLLER', 'hedge-good', 2.2, 'THE LOW MAN TAGS', ['X3'], CAM_MAIN),
          (50, 'Rotate', 'blitz-short', 3.2, 'LATE WEAK-SIDE ROTATION', 'blitz-good', 2.4, 'ROTATE WITH THE BALL', ['X4'], CAM_MAIN),
          (51, 'One', 'mixed', 1.8, 'TWO DEFENDERS, TWO COVERAGES', 'switch-good', 1.0, 'ONE CALL, FIVE PLAYERS', ['X1', 'X5'], CAM_CLOSE)]
    # V6 (owner 16 Dec, Errors 03/04): the gap between the two defenders is marked where it really opens, while it is open
    GAPS = {'switch-bad': [{**space(0.85, 7.95, None, None, 0.85, color=RED), 'pfrom': 2.7, 'pto': 3.75}],
            'blitz-split': [{**space(1.2, 9.65, None, None, 0.75, color=RED), 'pfrom': 2.8, 'pto': 3.75}]}
    for i, (k, cw, bad, pb, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch9'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 51 else r3(S(52) - 0.6)
        gc = r3(W(k, cw, 1 if (k == 49) else 0) - 0.2)
        cm2 = CAM_ICE if good == 'ice-good' else cm
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.1), pb + 0.001), (gc, DUR[bad])], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, 0, 99, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg] + GAPS.get(bad, []), maxv=1.0)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, DUR[good])], [key(gc, cm2), key(b, cm2)],
             std(good, gc, b) + passes(good, 0, 99, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg])
        # 9 Dec owner review (E2AL-002/003 rule): a 2-3 word verdict stamp opens every wrong and every right clip
        # (reusable 'verdict' item, red X / gold tick); the description caption lands with the stamp
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 SUMMARY + END
    t0 = r3(S(52) - 0.6)
    cut['ch10'] = t0
    item('chapter', t0, Ee(52) + 0.6, n=10, total=10, title='FINAL SUMMARY')
    # V6 (owner 16 Dec, Error 09): the principles card now has a spoken intro ("Five principles make every coverage
    # work.", inserted V3 line '53+1'): the principles shot and THE PRINCIPLES heading start with it
    cut['c10b'] = r3(S('53+1') - 0.3) if '53+1' in L else r3(S(54) - 0.3)
    t1 = cut['c10b']
    clip('10-summary', t0, t1, 'drop-good', [(t0, 0.0), (t1, 6.0)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std('drop-good', t0, t1), maxv=0.55)
    item('summary', Ee(52) + 0.3, t1 + 0.3, heading='THE COVERAGES', items=[
        {'text': 'DROP · PROTECTS THE RIM', 'at': r3(W(53, 'Drop') - 0.1)}, {'text': 'AT THE LEVEL · HEDGE · DISRUPT AND RECOVER', 'at': r3(W(53, 'At') - 0.1)},
        {'text': 'SWITCH · KEEPS THE PRESSURE', 'at': r3(W(53, 'Switch') - 0.1)}, {'text': 'BLITZ · FORCES THE BALL OUT', 'at': r3(W(53, 'Blitz') - 0.1)},
        {'text': 'ICE · KEEPS IT OUT OF THE MIDDLE', 'at': r3(W(53, 'Ice') - 0.1)}])
    # V6 (owner 16 Dec, Error 10): the close says "E two A Learn. More than a game.": the logo end card lands on "E2A"
    # (E2A LEARN fades in at age 0.6 s) and MORE THAN A GAME waits for "More" (opt-in line2At)
    V6_CLOSE = any(norm(w['text']) == 'learn' for w in L[54])
    cut['outro'] = r3(W(54, 'E') - 0.75) if V6_CLOSE else r3(W(54, 'More') - 0.4)
    t0 = cut['c10b']
    t1 = cut['outro']
    clip('10-principles', t0, t1, 'switch-good', [(t0, 0.0), (t1, 5.0)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std('switch-good', t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='THE PRINCIPLES', items=[
        {'text': 'COMMUNICATE EARLY', 'at': r3(W(54, 'Communicate') - 0.1)}, {'text': 'HOLD YOUR POSITION', 'at': r3(W(54, 'Hold') - 0.1)},
        {'text': 'DEFEND AS FIVE', 'at': r3(W(54, 'Defend') - 0.1)}, {'text': 'KNOW THE PERSONNEL', 'at': r3(W(54, 'Know') - 0.1)},
        {'text': 'ADAPT', 'at': r3(W(54, 'adapt') - 0.1)}])
    clip('11-end', t1, END, 'switch-good', [(t1, 5.0), (END, 5.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME', **({'line2At': r3(W(54, 'More') - 0.25 - t1)} if V6_CLOSE else {}))

    # V4 (audit S-CONTRAST 04-switch 03:06.7): a coverage name card never shares the screen with the chapter card
    # that is still fading out (both were on for 0.4-0.9 s): it starts when the chapter card ends
    for it in learn:
        if it['type'] == 'name':
            for ch in learn:
                if ch['type'] == 'chapter' and ch['from'] < it['from'] < ch['to']:
                    it['from'] = r3(ch['to'] - 0.05)

    # V4 SYS-7 (reading time, 3.3 words/s + 0.6 s): a caption or point list that is too short keeps its 'from' (voice
    # anchor) and is extended up to the start of the next item of the same type or the next cut (never past them)
    nw = lambda t: len(re.findall(r"[A-Za-z0-9'’]+", t or ''))
    for it in learn:
        if it['type'] == 'caption':
            need = (nw(it['text']) + nw(it.get('sub'))) / 3.3 + 0.6
            start = it['from']
        elif it['type'] == 'point':
            last = it['items'][-1]
            need, start = nw(last['text']) / 3.3 + 0.6, last['at']
        else:
            continue
        if start + need > it['to'] + 1e-3:
            nxt = min([o['from'] for o in learn if o['type'] == it['type'] and o['from'] >= it['to'] - 1e-3 and o is not it] + [9999])
            nxt = min([nxt] + [c for c in cut.values() if c > it['to'] - 1e-3])   # and never across a cut (new shot)
            it['to'] = r3(max(it['to'], min(start + need, nxt - 0.05)))

    # persistent layer
    chs = [cut['ch1'], cut['ch2'], cut['ch3'], cut['ch4'], cut['ch5'], cut['ch6'], cut['ch7'], cut['ch8'], cut['ch9'], cut['ch10']]
    card_end = {1: Ee(1) + 0.7, 2: Ee(5) + 0.7, 3: Ee(12) + 0.7, 4: Ee(17) + 0.7, 5: Ee(23) + 0.7, 6: Ee(28) + 0.7, 7: Ee(32) + 0.6, 8: Ee(35) + 0.6, 9: Ee(42) + 0.6, 10: Ee(52) + 0.6}
    for n in range(1, 11):
        item('tag', card_end[n] - 0.3, (chs[n] if n < 10 else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch10'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', W(0, 'Drop') + 0.4, cut['outro'])
    item('progress', W(0, 'Drop'), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-004-pnr-defensive-coverages', 'title': 'E2A LEARN 004 - Pick and Roll Defensive Coverages', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 11)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'ICE': CAM_ICE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al004.fit.words.json'))
    ap.add_argument('--voice', default='e2al004/voice.wav')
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
