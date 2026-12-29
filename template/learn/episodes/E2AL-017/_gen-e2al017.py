#!/usr/bin/env python3
"""E2A LEARN 017 - The Read and React Offense (E2AL-017). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-004 / E2AL-007 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al017.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/spacing.py five-out + rule-based man-to-man defense).

  python3 learn/episodes/E2AL-017/_gen-e2al017.py --voice e2al017/mix.final.wav --out /tmp/e2al17/props.json [--meta M.json]
"""
import argparse, json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al17-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Principles versus set plays', 'Starting with correct spacing', 'Pass and cut', 'Filling empty spaces',
            'Reading defensive denial', 'Reacting to dribble penetration', 'Drive and kick', 'Extra pass', 'Combining multiple offensive reads',
            'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 10, 14, 18, 22, 26, 31, 35, 39, 45, 51]   # first script line of each chapter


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
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
scr_ind = lambda fr, to, p='O5': {'type': 'screen', 'player': p, 'n': 1, 'flat': True, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = {k: [w for w in words if w['line'] == k] for k in sorted({w['line'] for w in words})}   # V3: lines 100-106 = the insert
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

    # ------------------------------------------------------------------------------------------------ helpers (E2AL-017)
    def B(k):
        """cut point before line k: just before its first word"""
        return r3(S(k) - 0.25)

    def CH(k):
        """chapter cut: shortly after the previous line ends (the chapter card fills the pause)"""
        return r3(Ee(k - 1) + 0.3)

    lane = lambda pts, fr, to, color=GOLD: {'type': 'route', 'player': 'O1', 't0': 0, 't1': 0, 'pts': [E(*p) for p in pts], 'color': color,
                                           'dashed': False, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
    plane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': 1.4, 'from': fr, 'to': to}
    sep = lambda a, b, fr, to, color=GOLD, until=None: {'type': 'defSep', 'a': a, 'b': b, 'label': True, 'color': color, 'from': fr, 'to': to,
                                                       **({'until': until} if until is not None else {})}
    glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
    blocked = lambda x, y, fr, to: {'type': 'blocked', 'at': E(x, y), 'color': RED, 'from': fr, 'to': to}
    proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                                 'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}

    def lin(g0, p0, g1, p1):
        return [(g0, p0), (g1, p1)]

    def mv(play, p0, p1, t0, t1, cams, ov=(), scr=(), sid=None, hold0=0.0):
        """simple clip: play time p0 -> p1 across [t0 + hold0, t1] (freeze on p0 for hold0 seconds first)"""
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams, list(ov), list(scr))

    cut = {}
    deny = lambda p, toward, fr, to: {'type': 'deny', 'player': p, 'toward': E(*toward), 'color': RED, 'from': fr, 'to': to}
    CAM_R = cam((-1.6, 7.4, -0.1, 10.2), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))
    CAM_L = cam((-7.4, 1.6, -0.1, 10.2), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))
    CAM_TOP = cam((-3.2, 7.4, 0.4, 10.4), pitch=42, safe=(0.05, 0.05, 0.13, 0.15))
    CAM_GAME = {**CAM_MAIN, 'yaw': -18, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}

    def full(play, k0, k1, sid, cams=None, ov=None, p0=0.0, p1=None, lead=0.0):
        """the play from p0 to p1 (default its end) across [B(k0), B(k1)] at <= real speed (freeze on p0 for `lead` s)"""
        t0, t1 = B(k0), B(k1)
        p1 = DUR[play] if p1 is None else p1
        a = [(t0, p0)] + ([(t0 + lead, p0 + 0.0001)] if lead else []) + [(t1, p1)]
        return clip(sid, t0, t1, play, a, cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], (ov or []) + markers(t0, t1))

    # =========================================================================================== 00 INTRO
    cut['ch1'] = CH(1)
    t0, t1 = 0.0, cut['ch1']
    clip('00-intro', t0, t1, 'game', [(0.0, 0.0), (3.6, 0.0001), (t1, 8.4)], [key(0, CAM_INTRO), key(3.8, CAM_INTRO), key(t1, CAM_PANEL)],
         markers(3.8, t1) + passes('game', 0, 6, 3.8, t1))
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE READ AND', 'REACT OFFENSE'],
         sub='A coaching masterclass: principles, reads and reactions instead of memorized plays.', code='E2AL-017')
    item('point', S(0), t1 + 0.2, heading='This lesson', items=[
        {'text': 'No play predicts every defense', 'at': r3(W(0, 'No') - 0.05), 'tone': 'white'},
        {'text': 'Read the defense', 'at': r3(W(0, 'read', 1) - 0.05)},
        {'text': 'React together', 'at': r3(W(0, 'react', 1) - 0.25)}])

    # =========================================================================================== CH1 INTRODUCTION
    t0 = cut['ch1']
    item('chapter', t0, S(1) + 1.6, n=1, total=12, title='INTRODUCTION', sub='Basketball IQ is decision making.')
    g = M['game']
    t1 = B(2)
    clip('01-iq', t0, t1, 'game', [(t0, g['p_rev'] - 0.6), (t1, g['help'] + 0.5)], [key(t0, CAM_MAIN), key(t1, CAM_L)], markers(t0, t1))
    item('caption', W(1, 'European'), W(1, 'It') - 0.1, text='EUROPEAN BASKETBALL: BASKETBALL IQ')
    item('caption', W(1, 'It'), t1, text='NOT TALENT · DECISION MAKING')
    t0, t1 = B(2), B(3)
    clip('01-gives', t0, t1, 'game', [(t0, g['help'] + 0.5), (W(2, 'sees') - 0.2, g['p_kick_c'] + 0.2), (t1 - 0.3, g['shot_in'])], [key(t0, CAM_L), key(t1, CAM_L)],
         markers(t0, t1) + [ring('X5', S(2), W(2, 'sees'), RED, 1.0, True), ring('O1', W(2, 'sees'), t1, GOLD, 1.0, True)] + passes('game', 8, 99, t0, t1))
    item('caption', S(2), W(2, 'A') - 0.1, text='THE DEFENSE ALWAYS GIVES SOMETHING')
    item('caption', W(2, 'A'), t1, text='SEE IT FIRST · TAKE IT')
    t0 = B(3)
    cut['ch2'] = CH(4)
    t1 = cut['ch2']
    mv('al5', 0.0, 0.0001, t0, t1, [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
       markers(t0, t1) + [ring(p, W(3, 'five-out') - 0.1, t1, GOLD, 0.95) for p in OFF], sid='01-plan')
    item('point', t0 + 0.1, t1 + 0.2, heading='The plan', items=[
        {'text': 'A simple five-out start', 'at': r3(W(3, 'five-out') - 0.1)},
        {'text': 'A system of reads', 'at': r3(W(3, 'build') - 0.1), 'tone': 'white'}])   # V2 (SYS-7): 3rd bullet (0.4 s on screen) removed

    # =========================================================================================== CH2 PRINCIPLES VS SET PLAYS
    t0 = cut['ch2']
    item('chapter', t0, S(4) + 1.2, n=2, total=12, title='PRINCIPLES VERSUS SET PLAYS', sub='Same start, different answers.')
    t1 = B(5)
    mbd = M['bd']
    clip('02-set', t0, t1, 'bd', [(t0, 0.0), (W(4, 'until') - 0.2, 0.0001), (t1, 1.1)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [route('O1', 0, 0, W(4, 'tells'), W(4, 'until'), WHITE, True) | {'pts': [E(0, 9.05), E(4.6, 7.2)], 'player': 'O1'},
                            lane([(0.0, 9.05), (4.7, 7.1)], W(4, 'tells'), W(4, 'until') + 0.3, WHITE),
                            lane([(-4.95, 6.9), (-2.0, 7.6), (-0.2, 8.8)], W(4, 'tells') + 0.3, W(4, 'until') + 0.3, WHITE),
                            lane([(4.95, 6.9), (2.6, 3.6), (0.7, 2.2)], W(4, 'tells') + 0.6, W(4, 'until') + 0.3, WHITE),
                            deny('X2', (4.95, 6.9), W(4, 'until'), t1), ring('X2', W(4, 'until'), t1, RED, 1.0, True), blocked(2.7, 7.9, W(4, 'first'), t1)])
    item('badge', S(4), t1, text='SET PLAY', tone='white')
    item('caption', W(4, 'tells'), W(4, 'until') - 0.1, text='SET PLAY: EVERY PLAYER HAS A ROUTE')
    item('caption', W(4, 'until'), t1, text='THE DEFENSE TAKES THE FIRST OPTION AWAY', tone='red')
    t0, t1 = B(5), B(6)
    clip('02-principles', t0, t1, 'bd', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + [ring('O1', S(5), t1, GOLD, 1.0), ring('O2', S(5), t1, GOLD, 1.0), plane('O1', 'O2', W(5, 'Same'), t1)])
    item('badge', S(5), t1, text='PRINCIPLES')
    item('caption', S(5), W(5, 'Same') - 0.1, text='WHAT TO DO WHEN THE DEFENSE MOVES')
    item('caption', W(5, 'Same'), t1, text='SAME START · DIFFERENT ANSWERS')
    # the three answers from the same start (ball at the top, pass to the right wing)
    t0, t1 = B(6), B(7)
    clip('02-a', t0, t1, 'bd', [(t0, 0.0), (W(6, 'If') - 0.1, 0.4), (W(6, 'cuts') - 0.2, mbd['cut']), (t1 - 0.2, mbd['layup_in'] + 0.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_R)],
         markers(t0, t1) + [deny('X2', (4.6, 7.75), W(6, 'If') - 0.1, W(6, 'cuts')), ring('X2', W(6, 'denied') - 0.1, W(6, 'cuts') + 0.4, RED, 1.0, True),
                            proute('O2', mbd['cut'], mbd['layup'], mbd['cut'] - 0.1, mbd['layup'])] + passes('bd', 0, 99, t0, t1))
    item('verdict', S(6) - 0.1, t1, kind='correct', label='ANSWER A', hold=1.2)
    item('caption', W(6, 'If'), t1, text='WING DENIED → BACKDOOR CUT')
    t0, t1 = B(7), B(8)
    mg = M['gng']
    clip('02-b', t0, t1, 'gng', [(t0, 0.0), (W(7, 'relaxes') - 0.1, mg['head'] + 0.3), (W(7, 'cuts') - 0.1, mg['cut'] + 0.2), (t1 - 0.2, mg['layup_in'] + 0.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_R)],
         markers(t0, t1) + [ring('X1', W(7, 'relaxes') - 0.2, W(7, 'cuts') + 0.3, RED, 1.0, True), proute('O1', mg['cut'], mg['p_ret_c'], mg['cut'] - 0.1, mg['layup'])]
         + passes('gng', 0, 99, t0, t1))
    item('verdict', S(7) - 0.1, t1, kind='correct', label='ANSWER B', hold=1.2)
    item('caption', W(7, 'relaxes') - 0.1, t1, text='DEFENDER RELAXES → GIVE AND GO')
    t0, t1 = B(8), B(9)
    mf = M['fill']
    clip('02-c', t0, t1, 'fill', [(t0, 0.0), (W(8, 'jumps') - 0.1, mf['jump'] + 0.3), (W(8, 'cuts') - 0.1, mf['cut'] + 0.2), (t1 - 0.2, mf['p_rev_c'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X1', W(8, 'jumps') - 0.2, W(8, 'cuts') + 0.4, RED, 1.0, True), proute('O1', mf['cut'], mf['cut'] + 2.9, mf['cut'] - 0.1, mf['p_rev']),
                            proute('O3', mf['fill'], mf['fill'] + 2.2, mf['fill'], mf['p_rev']), proute('O5', mf['lift'], mf['lift'] + 2.4, mf['lift'], mf['p_rev'])]
         + passes('fill', 0, 99, t0, t1))
    item('verdict', S(8) - 0.1, t1, kind='correct', label='ANSWER C', hold=1.2)
    item('caption', W(8, 'jumps') - 0.1, t1, text='DEFENDER JUMPS TO THE BALL → CUT THROUGH · FILL')
    t0 = B(9)
    cut['ch3'] = CH(10)
    t1 = cut['ch3']
    mv('fill', mf['end'], mf['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='02-cmp')
    item('diagram', t0, t1 + 0.3, heading='SAME START · THREE DEFENSES · THREE ANSWERS', panels=[
        {'play': 'bd', 't0': 0.3, 't1': mbd['layup_in'], 'label': 'A · DENIED', 'sub': 'backdoor cut', 'tone': 'gold', 'ring': ['X2']},
        {'play': 'gng', 't0': 0.5, 't1': mg['layup_in'], 'label': 'B · RELAXES', 'sub': 'give and go', 'tone': 'gold', 'ring': ['X1']},
        {'play': 'fill', 't0': 0.5, 't1': mf['p_rev_c'], 'label': 'C · JUMPS TO THE BALL', 'sub': 'cut through and fill', 'tone': 'gold', 'ring': ['X1']}],
        note='Nothing is forced. The defense decides, and we react.', noteAge=2.0)

    # =========================================================================================== CH3 CORRECT SPACING
    t0 = cut['ch3']
    item('chapter', t0, S(10) + 1.0, n=3, total=12, title='STARTING WITH CORRECT SPACING', sub='Five-out: four to five meters apart.')
    t1 = B(11)
    mv('al5', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
       markers(t0, t1) + [sep('O1', 'O2', W(10, 'four'), t1), sep('O2', 'O4', W(10, 'four') + 0.2, t1), sep('O1', 'O3', W(10, 'four') + 0.4, t1),
                          sep('O3', 'O5', W(10, 'four') + 0.6, t1)], sid='03-5out')
    item('caption', W(10, 'Five'), t1, text='FIVE ON THE PERIMETER · 4–5 M APART', sub='teaching default: adjust to your players')
    t0, t1 = B(11), B(12)
    mv('al5', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
       markers(t0, t1) + [ring('O2', W(11, 'wings'), t1, GOLD, 0.95), ring('O3', W(11, 'wings'), t1, GOLD, 0.95), ring('O4', W(11, 'corners'), t1, GOLD, 0.95),
                          ring('O5', W(11, 'corners'), t1, GOLD, 0.95), ring('O1', W(11, 'ball'), t1, GOLD, 0.95), glow(0, 3.4, W(11, 'paint'), t1, 2.6)], sid='03-spots')
    item('caption', S(11), W(11, 'paint') - 0.1, text='TWO WINGS · TWO CORNERS · BALL ON TOP')
    item('caption', W(11, 'paint'), t1, text='AN EMPTY PAINT FOR DRIVES AND CUTS')
    t0, t1 = B(12), B(13)
    ma = M['al5']
    clip('03-moves', t0, t1, 'al5', [(t0, 0.5), (t1, ma['end'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('al5', 0, 99, t0, t1) + [plane('O2', 'O4', W(12, 'Each'), W(12, 'Each') + 2.0), plane('O2', 'O1', W(12, 'Each') + 0.1, W(12, 'Each') + 2.0)])
    item('caption', S(12), W(12, 'Each') - 0.1, text='THE BALL MOVES, THE SPACING FOLLOWS')
    item('caption', W(12, 'Each'), t1, text='KEEP A PASSING LINE')
    t0 = B(13)
    cut['ch4'] = CH(14)
    t1 = cut['ch4']
    mk = M['drv-kick']
    clip('03-help', t0, t1, 'drv-kick', [(t0, 0.3), (t1, mk['p_kick'] + 0.1)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [{**sep('X2', 'O2', None, None), 'pfrom': mk['help'], 'pto': mk['p_kick']}, ring('X2', W(13, 'help'), t1, RED, 1.0, True)])
    item('caption', S(13), t1, text='GOOD SPACING: EVERY HELPER TRAVELS FURTHER', sub='live distance from the play')

    # =========================================================================================== CH4 PASS AND CUT
    t0 = cut['ch4']
    item('chapter', t0, S(14) + 1.0, n=4, total=12, title='PASS AND CUT', sub='After a pass, you move.')
    t1 = B(15)
    clip('04-rule', t0, t1, 'gng', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_MAIN), key(t1, CAM_TOP)], markers(t0, t1) + [ring('O1', W(14, 'rule'), t1, GOLD, 1.0)])
    item('caption', W(14, 'rule'), t1, text='RULE 1: AFTER A PASS, YOU MOVE')
    t0, t1 = B(15), B(16)
    clip('04-head', t0, t1, 'gng', [(t0, 0.0), (W(15, 'His'), mg['p1_c']), (t1, mg['cut'] - 0.02)], [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1) + passes('gng', 0, 1, t0, t1) + [ring('X1', W(15, 'His'), t1, RED, 1.0, True)], [pin('X1', 'WATCHES THE BALL', W(15, 'turns'), t1, 'red')])
    item('caption', S(15), t1, text='HIS DEFENDER TURNS HIS HEAD TO THE BALL')
    t0, t1 = B(16), B(17)
    clip('04-cut', t0, t1, 'gng', [(t0, mg['cut'] - 0.02), (W(16, 'return') - 0.1, mg['p_ret']), (t1 - 0.2, mg['layup_in'] + 0.3)], [key(t0, CAM_TOP), key(t1, CAM_R)],
         markers(t0, t1) + [proute('O1', mg['cut'], mg['p_ret_c'], mg['cut'], mg['layup']), ring('O1', S(16), t1, GOLD, 1.0, True)] + passes('gng', 2, 99, t0, t1))
    item('caption', S(16), W(16, 'and') - 0.1, text='THAT IS THE MOMENT: CUT IN FRONT')
    item('caption', W(16, 'and'), t1, text='THE RETURN PASS ARRIVES ON TIME')
    t0 = B(17)
    cut['ch5'] = CH(18)
    t1 = cut['ch5']
    clip('04-replay', t0, t1, 'gng', [(t0, mg['p1'] - 0.2), (t1, mg['p_ret_c'] + 0.2)], [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1) + passes('gng', 0, 99, t0, t1) + [{**ring('O1', None, None, GOLD, 1.0, True), 'pfrom': mg['p1'], 'pto': mg['p_ret_c'] + 0.2}])
    item('badge', S(17) - 0.1, t1, text='REPLAY · TIMING', tone='white')
    item('caption', S(17), W(17, 'The', 2) - 0.1, text='CUT ON THE PASS, NOT BEFORE')
    item('caption', W(17, 'The', 2), t1, text='TIMING CREATES THE ADVANTAGE')

    # =========================================================================================== CH5 FILLING EMPTY SPACES
    t0 = cut['ch5']
    item('chapter', t0, S(18) + 1.0, n=5, total=12, title='FILLING EMPTY SPACES', sub='Every cut leaves a hole.')
    t1 = B(19)
    clip('05-hole', t0, t1, 'fill', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('caption', W(18, 'Every'), t1, text='EVERY CUT LEAVES A HOLE · A TEAMMATE FILLS IT')
    t0, t1 = B(19), B(20)
    clip('05-cut', t0, t1, 'fill', [(t0, 0.0), (W(19, 'jumps') - 0.1, mf['jump'] + 0.2), (t1, mf['cut'] + 2.4)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('fill', 0, 1, t0, t1) + [ring('X1', W(19, 'jumps') - 0.2, W(19, 'So'), RED, 1.0, True), proute('O1', mf['cut'], mf['cut'] + 3.0, mf['cut'] - 0.1, mf['cut'] + 3.0),
                                                       {**space(0.0, 9.05, None, None, 1.0), 'pfrom': mf['cut'] + 0.6, 'pto': mf['cut'] + 2.4}])
    item('caption', W(19, 'the') - 0.1, W(19, 'So') - 0.1, text='THE DEFENDER JUMPS', tone='red')
    item('caption', W(19, 'So'), t1, text='CUT THROUGH · CLEAR TO THE WEAK-SIDE CORNER')
    t0, t1 = B(20), B(21)
    clip('05-fill', t0, t1, 'fill', [(t0, mf['cut'] + 1.0), (t1, mf['p_rev'] - 0.1)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O5', mf['lift'], mf['lift'] + 2.4, mf['lift'] - 0.1, mf['p_rev']), proute('O3', mf['fill'], mf['fill'] + 2.2, mf['fill'], mf['p_rev']),
                            ring('O5', S(20), W(20, 'The', 2), GOLD, 1.0, True), ring('O3', W(20, 'The', 2), W(20, 'Five-out'), GOLD, 1.0, True)])
    item('caption', S(20), W(20, 'The', 2) - 0.1, text='CORNER → WING')
    item('caption', W(20, 'The', 2), W(20, 'Five-out') - 0.1, text='WING → TOP')
    item('caption', W(20, 'Five-out'), t1, text='FIVE-OUT AGAIN')
    t0 = B(21)
    cut['ch6'] = CH(22)
    t1 = cut['ch6']
    clip('05-rev', t0, t1, 'fill', [(t0, mf['p_rev'] - 0.1), (t1, mf['end'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('fill', 3, 99, t0, t1) + [plane('O3', 'O5', W(21, 'Fill'), t1), plane('O3', 'O2', W(21, 'Fill') + 0.15, t1)])
    item('caption', S(21), W(21, 'Fill') - 0.1, text='NOW REVERSE THE BALL')
    item('caption', W(21, 'Fill'), t1, text='FILL BEHIND THE CUTTER · NEVER WHERE HE IS GOING')

    # =========================================================================================== CH6 DENIAL
    t0 = cut['ch6']
    item('chapter', t0, S(22) + 1.0, n=6, total=12, title='READING DEFENSIVE DENIAL', sub='Denied? Go backdoor.')
    t1 = B(23)
    clip('06-deny', t0, t1, 'bd', [(t0, 0.0), (W(22, 'overplays') - 0.1, 0.0001), (t1, mbd['up'] + 0.7)], [key(t0, CAM_MAIN), key(t1, CAM_R)],
         markers(t0, t1) + [deny('X2', (4.95, 6.9), W(22, 'overplays') - 0.1, t1), ring('X2', W(22, 'overplays'), t1, RED, 1.0, True)])
    item('caption', W(22, 'defender'), t1, text='HAND IN THE PASSING LANE', tone='red')
    t0, t1 = B(23), B(24)
    clip('06-cut', t0, t1, 'bd', [(t0, mbd['up'] + 0.7), (W(23, 'then'), mbd['cut']), (t1, mbd['p_bd'] + 0.05)], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + [proute('O2', mbd['up'], mbd['cut'], mbd['up'], mbd['cut'] + 0.4, WHITE), proute('O2', mbd['cut'], mbd['p_bd_c'], mbd['cut'] - 0.05, mbd['p_bd'] + 0.1)])
    item('caption', S(23), W(23, 'then') - 0.1, text="DON'T FIGHT IT · ONE STEP UP")
    item('caption', W(23, 'then'), t1, text='THEN CUT HARD BEHIND HIM')
    t0, t1 = B(24), B(25)
    clip('06-pass', t0, t1, 'bd', [(t0, mbd['p_bd'] + 0.05), (W(24, 'bounce') - 0.1, mbd['p_bd'] + 0.25), (t1 - 0.2, mbd['layup_in'] + 0.2)], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + passes('bd', 0, 99, t0, t1) + [ring('O1', S(24), W(24, 'bounce'), GOLD, 1.0)])
    item('caption', S(24), W(24, 'A') - 0.1, text='PASSER READS IT')
    item('caption', W(24, 'A'), t1, text='BOUNCE PASS AWAY FROM THE DEFENDER')
    t0 = B(25)
    cut['ch7'] = CH(26)
    t1 = cut['ch7']
    clip('06-corner', t0, t1, 'bd', [(t0, mbd['cut']), (t1, mbd['layup_in'] + 0.3)], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + [ring('O4', S(25), t1, GOLD, 1.0, True), {**sep('X4', 'O4', None, None), 'pfrom': mbd['cut'], 'pto': mbd['layup_in'] + 0.3}])
    item('badge', S(25) - 0.1, t1, text='REPLAY', tone='white')
    item('caption', S(25), W(25, 'Denial') - 0.1, text='THE CORNER STAYS DEEP · HIS DEFENDER CANNOT HELP')
    item('caption', W(25, 'Denial'), t1, text='DENIAL BECOMES A LAYUP')

    # =========================================================================================== CH7 DRIBBLE PENETRATION
    t0 = cut['ch7']
    item('chapter', t0, S(26) + 1.0, n=7, total=12, title='REACTING TO DRIBBLE PENETRATION', sub='The ball goes to the rim: everybody moves.')
    mn = M['drv-none']
    t1 = B(27)
    clip('07-drive', t0, t1, 'drv-none', [(t0, 0.0), (W(26, 'When'), 0.5), (t1, mn['slide'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [lane([(0.0, 9.05), (0.7, 8.1), (1.4, 5.9), (1.0, 4.15)], W(26, 'When'), t1)])
    item('caption', W(26, 'When'), t1, text='THE BALL GOES TO THE RIM · EVERYBODY MOVES')
    t0, t1 = B(27), B(28)
    clip('07-slide', t0, t1, 'drv-kick', [(t0, mk['slide'] - 0.1), (t1, mk['help'] + 0.9)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O2', mk['slide'], mk['slide'] + 1.4, mk['slide'] - 0.1, mk['help'] + 0.9), ring('O2', S(27), t1, GOLD, 1.0, True),
                            ring('X2', W(27, "helper's"), t1, RED, 0.95)])
    item('caption', S(27), t1, text="BALL-SIDE WING: SLIDE DOWN INTO THE HELPER'S BLIND SPOT")
    t0, t1 = B(28), B(29)
    clip('07-safety', t0, t1, 'drv-none', [(t0, mn['safety'] - 0.3), (t1, mn['safety'] + 1.5)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O3', mn['safety'], mn['safety'] + 1.6, mn['safety'] - 0.3, mn['safety'] + 1.5), ring('O3', S(28), t1, GOLD, 1.0, True),
                            plane('O1', 'O3', W(28, 'safety') - 0.2, t1)])
    item('caption', S(28), t1, text='WEAK-SIDE WING: TO THE TOP · SAFETY OUTLET')
    t0, t1 = B(29), B(30)
    clip('07-corners', t0, t1, 'drv-none', [(t0, mn['safety'] + 0.3), (t1, mn['gather'] - 0.3)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('O4', S(29), t1, GOLD, 1.0, True), ring('O5', S(29), t1, GOLD, 1.0, True),
                            ring('X4', W(29, 'Their'), t1, WHITE, 0.9), ring('X5', W(29, 'Their'), t1, WHITE, 0.9)])
    item('caption', S(29), W(29, 'Their') - 0.1, text='CORNERS: WIDE AND DEEP')
    item('caption', W(29, 'Their'), t1, text='THEIR DEFENDERS MUST CHOOSE: HELP OR STAY HOME')
    t0 = B(30)
    cut['x7'] = B(100)                 # V3: the exchange option follows the original chapter 7, unchanged up to here
    cut['ch8'] = r3(Ee(106) + 0.3)
    t1 = cut['x7']
    clip('07-finish', t0, t1, 'drv-none', [(t0, mn['gather'] - 0.3), (W(30, 'Nothing') - 0.2, mn['layup_in'] + 0.2), (t1, mn['end'])], [key(t0, CAM_MAIN), key(t1, CAM_PANEL)],
         markers(t0, t1) + [glow(0.6, 2.4, S(30), W(30, 'Nothing'), 1.4)])
    item('caption', S(30), W(30, 'Nothing') - 0.1, text='NOBODY HELPS → THE DRIVER FINISHES')
    item('point', W(30, 'Nothing') - 0.1, t1 + 0.2, heading='Nothing is fixed', items=[
        {'text': 'Nobody helps → finish', 'at': r3(W(30, 'Nothing') - 0.05)},
        {'text': 'The wing helps → kick-out', 'at': r3(W(30, 'every') - 0.05)},
        {'text': 'A rotation → extra pass', 'at': r3(W(30, 'depends') - 0.05)},
        {'text': 'The defense decides', 'at': r3(W(30, 'the', 1) - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH7 OPTION (V3): WING-CORNER EXCHANGE
    # owner 20 Dec 2026: keep the slide, ADD an option: the ball-side wing and the corner exchange with an indirect screen
    mx = M['exch']
    t0, t1 = B(100), B(101)
    clip('07x-option', t0, t1, 'exch', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_MAIN), key(t1, CAM_R)],
         markers(t0, t1) + [ring('O2', W(100, 'wing'), t1, GOLD, 1.0, True), ring('O4', W(100, 'exchange'), t1, GOLD, 1.0, True)])
    item('badge', S(100) - 0.1, t1, text='OPTION · NOT A RULE', tone='white')
    item('caption', S(100), t1, text='ANOTHER OPTION: THE WING–CORNER EXCHANGE')
    t0, t1 = B(101), B(102)
    clip('07x-screen', t0, t1, 'exch', [(t0, 0.0), (W(101, 'The', 1) - 0.1, 0.9), (t1, mx['exscreen_hit'] - 0.75)], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + [proute('O2', mx['slide'], mx['cut'], 0.0, mx['exscreen_hit']), proute('O4', mx['up'], mx['exscreen'], 0.0, mx['exscreen_hit']),
                            {**scr_ind(None, None, 'O4'), 'pfrom': mx['exscreen'] - 0.1, 'pto': mx['exscreen_hit'] + 1.0},
                            {**ring('X2', None, t1, RED, 1.0, True), 'from': W(101, 'screen')}])
    item('caption', S(101), W(101, 'The', 1) - 0.1, text='THE WING SLIDES DOWN')
    item('caption', W(101, 'The', 1), t1, text="THE CORNER COMES UP: INDIRECT SCREEN ON THE WING'S DEFENDER")
    t0, t1 = B(102), B(103)
    clip('07x-swap', t0, t1, 'exch', [(t0, mx['exscreen_hit'] - 0.75), (W(102, 'screener') - 0.1, mx['p_kick_c'] + 0.1), (t1, mx['wing'] + 0.05)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + [proute('O2', mx['cut'], mx['corner'], mx['exscreen_hit'] - 0.75, mx['corner'] + 0.3),
                            proute('O4', mx['pop'], mx['wing'], mx['pop'] - 0.1, mx['wing'] + 0.05), ring('X2', S(102), W(102, 'screener'), RED, 1.0)]
         + passes('exch', 0, 99, t0, t1))
    item('caption', S(102), W(102, 'The', 2) - 0.1, text='WING: DOWN TO THE CORNER')
    item('caption', W(102, 'The', 2), t1, text='THE SCREENER OPENS TO THE WING')
    t0, t1 = B(103), B(104)
    mv('exch', mx['wing'] + 0.05, mx['wing'] + 0.06, t0, t1, [key(t0, CAM_R), key(t1, push(CAM_R, 0.96), 'linear')],
       markers(t0, t1) + [{**lane([(4.95, 6.9), (6.35, 5.0), (6.95, 3.0), (6.9, 1.75)], S(103), t1), 'width': 0.22},
                          {**lane([(6.45, 1.45), (5.0, 3.4), (4.55, 5.2), (4.7, 6.3)], S(103) + 0.25, t1, WHITE), 'width': 0.22},
                          ring('O2', W(103, 'corner'), t1, GOLD, 1.0), ring('O4', W(103, 'wing'), t1, GOLD, 1.0)], sid='07x-spots')
    item('caption', S(103), W(103, 'The', 1) - 0.1, text='THEY EXCHANGE SPOTS')
    item('caption', W(103, 'The', 1), t1, text='CORNER AND WING: STILL FILLED')
    t0, t1 = B(104), B(105)
    clip('07x-replay', t0, t1, 'exch', [(t0, mx['cut'] + 0.55), (t1 - 0.3, mx['p_kick_c'] + 0.05)], [key(t0, push(CAM_R, 0.94)), key(t1, push(CAM_R, 0.94))],
         markers(t0, t1) + [ring('X2', S(104), t1, RED, 1.0, True), {**sep('X2', 'O2', None, None), 'pfrom': mx['exscreen_hit'] - 0.5, 'pto': mx['p_kick_c'] + 0.05}],
         [pin('X2', 'CAUGHT ON THE SCREEN', W(104, 'fight') - 0.1, W(104, 'That') - 0.1, 'red')])
    item('badge', S(104) - 0.1, t1, text='REPLAY · SLOW MOTION', tone='white')
    item('caption', S(104), W(104, 'That') - 0.1, text='HIS DEFENDER MUST FIGHT THROUGH THE SCREEN')
    item('caption', W(104, 'That'), t1, text='THAT CREATES SEPARATION')
    t0, t1 = B(105), B(106)
    tk = mx['p_kick'] - 0.03
    mv('exch', tk, tk + 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
       markers(t0, t1) + [sep('O2', 'O4', S(105), W(105, 'and')), sep('O1', 'O3', S(105) + 0.15, W(105, 'and')),
                          plane('O1', 'O2', W(105, 'cutter') - 0.1, t1), lane([(1.0, 4.15), (4.75, 6.6)], W(105, 'screener') - 0.1, t1),
                          ring('O2', W(105, 'cutter') - 0.1, t1, GOLD, 1.0, True), ring('O4', W(105, 'screener') - 0.1, t1, GOLD, 1.0, True)], sid='07x-targets')
    item('caption', S(105), W(105, 'and') - 0.1, text='THE SAME SPACING')
    item('caption', W(105, 'and'), t1, text='NEW TARGETS: THE CUTTER IN THE CORNER · THE SCREENER ON THE WING')
    t0, t1 = B(106), cut['ch8']
    mv('exch', mx['end'] - 0.01, mx['end'], t0, t1, [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')], markers(t0, t1), sid='07x-sum')
    item('point', t0 + 0.1, t1 + 0.2, heading='Ball-side wing: two options', items=[
        {'text': 'Slide down → the blind spot', 'at': r3(W(106, 'simple') - 0.05)},
        {'text': 'Exchange → screen, separation', 'at': r3(W(106, 'works') - 0.05)},
        {'text': 'Read the defense, and choose', 'at': r3(W(106, 'Read') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH8 DRIVE AND KICK
    t0 = cut['ch8']
    item('chapter', t0, S(31) + 1.0, n=8, total=12, title='DRIVE AND KICK', sub='Penetration forces help. The help leaves a shooter.')
    t1 = B(32)
    clip('08-drive', t0, t1, 'drv-kick', [(t0, 0.0), (W(31, 'drive', 1) - 0.1, 0.5), (t1, mk['help'] + 0.3)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [lane([(0.0, 9.05), (0.7, 8.1), (1.4, 5.9), (1.3, 5.05)], W(31, 'drive', 1) - 0.1, t1)])
    item('caption', W(31, 'drive', 1), t1, text='THE DRIVE PULLS A DEFENDER OUT OF POSITION')
    t0, t1 = B(32), B(33)
    clip('08-kick', t0, t1, 'drv-kick', [(t0, mk['help'] + 0.3), (W(32, 'kicks') - 0.1, mk['p_kick']), (t1, mk['p_kick_c'] - 0.1)], [key(t0, CAM_MAIN), key(t1, CAM_R)],
         markers(t0, t1) + [ring('X2', S(32), t1, RED, 1.0, True)] + passes('drv-kick', 0, 99, t0, t1))
    item('caption', S(32), W(32, 'The', 1) - 0.1, text='WING DEFENDER HELPS', tone='red')
    item('caption', W(32, 'The', 1), t1, text='KICK IT OUT BEFORE YOU ARE STOPPED')
    t0, t1 = B(33), B(34)
    clip('08-set', t0, t1, 'drv-kick', [(t0, mk['p_kick_c'] - 0.1), (t1, mk['p_kick_c'] + 0.15)], [key(t0, CAM_R), key(t1, push(CAM_R, 0.95), 'linear')],
         markers(t0, t1) + [ring('O2', S(33), t1, GOLD, 1.0, True)], [pin('O2', 'SET · HANDS READY', W(33, 'hands') - 0.1, t1, 'gold')])
    item('badge', S(33) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(33), t1, text='THE SHOOTER IS ALREADY SET · FEET BEHIND THE LINE')
    t0 = B(34)
    t1 = B(110)                        # V5: the corner-help example follows (owner 29 Dec 2026)
    clip('08-shot', t0, t1, 'drv-kick', [(t0, mk['p_kick_c'] + 0.15), (W(34, 'Catch'), mk['shot']), (t1, mk['end'])], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + [{**sep('X2', 'O2', None, None, RED), 'pfrom': mk['p_kick_c'], 'pto': mk['shot'] + 0.3}])
    item('caption', S(34), t1, text='THE CLOSEOUT IS LATE · CATCH AND SHOOT')

    # ------------------------------------------------------------------------------------- CH8 V5: HELP FROM THE CORNER
    # owner 29 Dec 2026: a second example, the help comes from the ball-side corner -> kick to the corner, three; if the
    # wing's defender drops to cover the corner -> extra pass to the wing. Lines 110-113 (take-v5-patch, script-v5-patch.json)
    mc, mce = M['drv-corner'], M['drv-corner-extra']
    t0, t1 = B(110), B(111)
    clip('08c-drive', t0, t1, 'drv-corner', [(t0, 0.0), (W(110, 'help') - 0.1, 0.5), (t1, mc['help'] + 0.6)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [{**ring('X4', None, t1, RED, 1.0, True), 'from': W(110, 'corner')}])
    item('badge', S(110) - 0.1, t1, text='ANOTHER EXAMPLE', tone='white')
    item('caption', S(110), t1, text='THIS TIME, THE HELP COMES FROM THE CORNER', tone='red')
    t0, t1 = B(111), B(112)
    clip('08c-kick', t0, t1, 'drv-corner', [(t0, mc['help'] + 0.6), (W(111, 'kicks') - 0.1, mc['p_kick']), (t1, mc['p_kick_c'] - 0.05)], [key(t0, CAM_MAIN), key(t1, CAM_R)],
         markers(t0, t1) + [ring('X4', t0, W(111, 'The', 1), RED, 1.0, True)] + passes('drv-corner', 0, 99, t0, t1))
    item('caption', S(111), W(111, 'The', 1) - 0.1, text='THE CORNER DEFENDER STEPS UP · IN FRONT OF THE DRIVER', tone='red')
    item('caption', W(111, 'The', 1), t1, text='KICK IT TO THE CORNER')
    t0, t1 = B(112), B(113)
    clip('08c-shot', t0, t1, 'drv-corner', [(t0, mc['p_kick_c'] - 0.05), (W(112, 'Catch'), mc['shot']), (t1, mc['end'])], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + [ring('O4', S(112), t1, GOLD, 1.0, True), {**sep('X4', 'O4', None, None, RED), 'pfrom': mc['p_kick_c'], 'pto': mc['shot'] + 0.3}])
    item('caption', S(112), t1, text='NOBODY TO CLOSE OUT · CATCH AND SHOOT')
    t0 = B(113)
    cut['ch9'] = r3(Ee(113) + 0.3)
    t1 = cut['ch9']
    clip('08c-extra', t0, t1, 'drv-corner-extra', [(t0, mce['p_kick'] - 0.25), (W(113, 'drops'), mce['p_kick_c']), (W(113, 'Make'), mce['p_extra']), (t1, mce['shot_in'] + 0.2)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + passes('drv-corner-extra', 0, 99, t0, t1)
         + [{**ring('X2', None, W(113, 'wing'), RED, 1.0, True), 'from': W(113, 'drops') - 0.1}, ring('O2', W(113, 'wing') - 0.1, t1, GOLD, 1.0, True)])
    item('caption', S(113), W(113, 'the', 2) - 0.1, text="THE WING'S DEFENDER DROPS TO THE CORNER", tone='red')
    item('caption', W(113, 'the', 2), t1, text='THE WING IS OPEN · EXTRA PASS')

    # =========================================================================================== CH9 EXTRA PASS
    t0 = cut['ch9']
    item('chapter', t0, S(35) + 1.0, n=9, total=12, title='EXTRA PASS', sub='A good shot becomes a great shot.')
    me = M['drv-extra']
    t1 = B(36)
    clip('09-start', t0, t1, 'drv-extra', [(t0, 0.0), (t1, me['p_kick'])], [key(t0, CAM_MAIN), key(t1, CAM_R)], markers(t0, t1) + [ring('X2', W(35, 'good'), t1, RED, 0.95)])
    item('caption', W(35, 'good'), t1, text='A GOOD SHOT CAN BECOME A GREAT SHOT')
    t0, t1 = B(36), B(37)
    clip('09-rotate', t0, t1, 'drv-extra', [(t0, me['p_kick']), (t1, me['p_kick_c'] + 0.3)], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + passes('drv-extra', 0, 2.5, t0, t1) + [ring('X4', W(36, 'corner'), t1, RED, 1.0, True), cov('X4', 'O2', W(36, 'closes'), t1, RED)])
    item('caption', S(36), t1, text='THE CORNER DEFENDER CLOSES OUT TO THE WING', tone='red')
    t0, t1 = B(37), B(38)
    clip('09-extra', t0, t1, 'drv-extra', [(t0, me['p_kick_c'] + 0.3), (W(37, 'One'), me['p_extra']), (t1 - 0.2, me['shot_in'] + 0.2)], [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + passes('drv-extra', 3, 99, t0, t1) + [ring('O4', S(37), t1, GOLD, 1.0, True)])
    item('caption', S(37), W(37, 'One') - 0.1, text='CORNER LEFT OPEN')
    item('caption', W(37, 'One'), t1, text='ONE MORE PASS · OPEN SHOT')
    t0 = B(38)
    cut['ch10'] = CH(39)
    t1 = cut['ch10']
    mv('drv-extra', me['shot_in'], me['end'], t0, t1, [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')], markers(t0, t1), sid='09-point')
    item('point', t0 + 0.1, t1 + 0.2, heading='Shot quality', items=[
        {'text': 'Drive → help', 'at': r3(t0 + 0.15)}, {'text': 'Kick → rotation', 'at': r3(t0 + 0.45)},
        {'text': 'Extra pass → open shot', 'at': r3(t0 + 0.75)},
        {'text': 'Make the defense run one more time', 'at': r3(W(38, 'Make') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH10 COMBINING READS
    t0 = cut['ch10']
    item('chapter', t0, S(39) + 1.0, n=10, total=12, title='COMBINING MULTIPLE OFFENSIVE READS', sub='One possession, several decisions.')
    t1 = B(40)
    DG = DUR['game']
    p0 = max(0.0, DG - (t1 - t0) + 0.3)
    clip('10-game', t0, t1, 'game', [(t0, p0), (t1, DG)], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')], markers(t0, t1))
    item('badge', W(39, 'One'), t1, text='ONE POSSESSION · GAME SPEED', tone='white')
    t0, t1 = B(40), B(41)
    clip('10-r1', t0, t1, 'game', [(t0, 0.3), (W(40, 'jumps') - 0.1, g['jump'] + 0.2), (t1, g['cut'] + 1.6)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('game', 0, 1, t0, t1) + [ring('X1', W(40, 'jumps') - 0.2, t1, RED, 1.0, True), proute('O1', g['cut'], g['cut'] + 3.0, g['cut'] - 0.1, g['cut'] + 1.6)])
    item('badge', S(40) - 0.1, t1, text='TACTICAL REPLAY')
    item('name', S(40), t1, text='READ 1', sub='Jumps to the ball → cut through', kicker='THE POSSESSION')
    t0, t1 = B(41), B(42)
    clip('10-r2', t0, t1, 'game', [(t0, g['cut'] + 1.6), (t1, g['p_rev_c'] + 0.3)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('game', 3, 6, t0, t1) + [proute('O3', g['fill'], g['fill'] + 2.2, g['cut'] + 1.6, g['p_rev']), proute('O5', g['lift'], g['lift'] + 2.4, g['cut'] + 1.6, g['p_rev'])])
    item('name', S(41), t1, text='READ 2', sub='Fill the empty spots → reverse', kicker='THE POSSESSION')
    t0, t1 = B(42), B(43)
    clip('10-r3', t0, t1, 'game', [(t0, g['p_rev_c'] + 0.3), (W(42, 'help') - 0.1, g['help'] + 0.5), (t1, g['p_kick_c'] + 0.2)], [key(t0, CAM_MAIN), key(t1, CAM_L)],
         markers(t0, t1) + passes('game', 7, 9, t0, t1) + [ring('X5', W(42, 'help') - 0.2, t1, RED, 1.0, True),
                                                       lane([(-0.55, 9.05), (-1.25, 8.1), (-1.4, 5.9), (-1.3, 5.05)], t0, W(42, 'help'))])
    item('name', S(42), t1, text='READ 3', sub='Help from the wing → kick-out', kicker='THE POSSESSION')
    t0, t1 = B(43), B(44)
    clip('10-r4', t0, t1, 'game', [(t0, g['p_kick_c'] + 0.2), (W(43, 'Extra'), g['p_extra']), (t1 - 0.2, g['shot_in'] + 0.2)], [key(t0, CAM_L), key(t1, CAM_L)],
         markers(t0, t1) + passes('game', 9.5, 99, t0, t1) + [ring('X1', S(43), W(43, 'Extra'), RED, 1.0, True), ring('O1', W(43, 'Extra'), t1, GOLD, 1.0, True)])
    item('name', S(43), t1, text='READ 4', sub='Corner defender rotates → extra pass', kicker='THE POSSESSION')
    t0 = B(44)
    cut['ch11'] = CH(45)
    t1 = cut['ch11']
    mv('game', g['shot_in'], DG, t0, t1, [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')], markers(t0, t1), sid='10-sum')
    item('point', t0 + 0.1, t1 + 0.2, heading='Nobody called a play', items=[
        {'text': '1  Jumps to the ball → cut through', 'at': r3(t0 + 0.15)}, {'text': '2  Empty spots → fill', 'at': r3(t0 + 0.45)},
        {'text': '3  Help → kick-out', 'at': r3(t0 + 0.75)}, {'text': '4  Rotation → extra pass', 'at': r3(t0 + 1.05)},
        {'text': 'Five players, one read', 'at': r3(W(44, 'Five') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH11 COMMON MISTAKES
    t0 = cut['ch11']
    item('chapter', t0, S(45) + 1.6, n=11, total=12, title='COMMON MISTAKES', sub='The mistake, then the correct execution.')
    t1 = B(46)
    mv('al5', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='11-card')
    MIST = [(46, 'drv-purpose', 'Stay', 0, 'MOVING WITHOUT PURPOSE', 'STAY IN YOUR SPACE: THE KICK-OUT IS OPEN', 'drv-kick', 0.6, ['O3', 'X3'], ['O2']),
            (47, 'm-occupied', 'Cut', 0, 'CUTTING INTO AN OCCUPIED SPACE', 'CUT TO THE EMPTY SPACE · TEAMMATES FILL', 'fill', 1.2, ['O1', 'O4', 'X4'], ['O1', 'O3', 'O5']),
            (48, 'm-early', 'Cut', 1, 'POOR TIMING: THE CUT COMES TOO EARLY', 'CUT WHEN THE PASSER CAN SEE YOU', 'bd', 0.3, ['O2', 'X2'], ['O2']),
            (49, 'drv-force', 'Kick', 0, 'FORCING THE FIRST SHOT', 'KICK IT OUT: A BETTER SHOT', 'drv-kick', 0.9, ['O1', 'X2', 'X5'], ['O2']),
            (50, 'm-ignore', 'Read', 0, 'IGNORING THE DENIAL', 'READ IT: CUT BACKDOOR', 'bd', 0.6, ['O2', 'X2'], ['O2'])]
    for n, (k, bad, fw, fn, btxt, gtxt, good, gp0, rb, rg) in enumerate(MIST):
        t0 = B(k)
        t1 = B(k + 1) if k < 50 else CH(51)
        if k == 50:
            cut['ch12'] = t1
        tf = r3(W(k, fw, fn) - 0.35)            # the correct execution starts just before the fix sentence
        mb_ = M[bad]
        pend = mb_.get('stuck', mb_.get('late', mb_.get('steal', mb_.get('rim', DUR[bad] - 1.0))))
        clip(f'11-m{n + 1}', t0, tf, bad, [(t0, 0.0), (tf - 0.3, min(DUR[bad], pend + 0.9))], [key(t0, CAM_MAIN), key(tf, CAM_MAIN)],
             markers(t0, tf) + [ring(p, S(k) + 0.6, tf, RED, 1.0, True) for p in rb] + passes(bad, 0, 99, t0, tf, RED))
        item('verdict', max(t0 + 0.05, S(k) - 0.2), tf, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
        item('caption', S(k) + 0.2, tf, text=btxt, tone='red')
        gend = M[good].get('shot_in', M[good].get('layup_in', M[good].get('p_rev_c', DUR[good])))
        gp0_ = max(0.0, min(gp0, gend + 0.3 - (t1 - tf)))
        clip(f'11-c{n + 1}', tf, t1, good, [(tf, gp0_), (t1 - 0.2, gend + 0.3)], [key(tf, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
             markers(tf, t1) + [ring(p, tf + 0.3, t1, GOLD, 1.0, True) for p in rg] + passes(good, 0, 99, tf, t1))
        item('verdict', tf, t1, kind='correct', label='CORRECT EXECUTION', hold=1.3)
        item('caption', tf + 0.3, t1, text=gtxt)
        if bad == 'm-ignore':
            item('badge', W(k, 'stolen') - 0.3, tf, text='STOLEN', tone='red')

    # =========================================================================================== CH12 KEY TAKEAWAYS + OUTRO
    t0 = cut['ch12']
    item('chapter', t0, S(51) + 1.0, n=12, total=12, title='KEY TAKEAWAYS', sub='Read the defense. Let it decide.')
    cut['outro'] = r3(Ee(52) + 1.2)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'game', [(t0, DG), (t1, DG)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.96), 'linear')], markers(t0, t1))
    item('summary', S(51) - 0.2, t1 + 0.4, heading='READ AND REACT', items=[
        {'text': 'SPACE THE FLOOR', 'at': r3(W(51, 'Space') - 0.1)}, {'text': 'PASS AND CUT', 'at': r3(W(51, 'Pass') - 0.1)},
        {'text': 'FILL THE EMPTY SPOT', 'at': r3(W(51, 'Fill') - 0.1)}, {'text': 'READ THE DENIAL', 'at': r3(W(51, 'Read') - 0.1)},
        {'text': 'REACT TO EVERY DRIVE', 'at': r3(W(51, 'React') - 0.1)}, {'text': 'MAKE THE EXTRA PASS', 'at': r3(W(51, 'Make') - 0.1)},
        {'text': 'LET THE DEFENSE DECIDE', 'at': r3(W(52, 'Read') - 0.1)}])
    clip('12-end', t1, END, 'game', [(t1, DG), (END, DG)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch%d' % n] for n in range(1, 13)]
    for n in range(1, 13):
        item('tag', S(FIRST[n - 1]) + (1.6 if n in (1, 11) else 1.0) - 0.3, (chs[n] if n < 12 else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
    # anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported (shorten the text).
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

    ep = {'id': 'e2al-017-read-and-react', 'title': 'E2A LEARN 017 - The Read and React Offense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 13)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'SUM': CAM_SUM, 'R': CAM_R, 'L': CAM_L, 'TOP': CAM_TOP}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al017.fit.words.json'))
    ap.add_argument('--voice', default='e2al017/voice.wav')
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
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
