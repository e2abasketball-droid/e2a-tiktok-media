#!/usr/bin/env python3
"""E2A LEARN 027 - The Floppy Action (E2AL-027). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps) =
Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components: screen tags (screenTag),
the double-screen wall (wall), routes, rings, pins, open space, pass dashes and the Learn items (chapter, point, name,
caption, badge, verdict, table, summary).

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (ONE Nathaniel take, _voice.py ->
e2al027.fit.words.json). No spoken chapter titles: each chapter card sits in a 2.6 s pause before the chapter's first line.

Plays: plays.py (learn/lib/floppy.py). One alignment; the shooter chooses his side and reads his defender.

  python3 learn/episodes/E2AL-027/_gen-e2al027.py --out learn/episodes/E2AL-027/e2al027.props.json \
      --meta learn/episodes/E2AL-027/e2al027.meta.json [--voice e2al027/mix.final.wav]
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
PL = {k.replace('e2al27-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the Floppy', 'Initial alignment', 'Single-screen side', 'Double-screen side',
            'Reading the defender', 'Straight cut', 'Curl cut', 'Fade cut', 'Backdoor counter', 'Secondary options',
            'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 7, 11, 15, 19, 23, 26, 30, 34, 38, 43, 49]   # first script line of each chapter
NCH = len(CHAPTERS)
CARD = 2.45                                                # chapter card starts this long before the first line


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.6)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))       # panel on the right
CAM_LPANEL = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))      # panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
LOW = (-7.3, 7.3, -0.1, 7.4)                                # the floppy lives under the free-throw line
CAM_LOW = cam(LOW, pitch=40)
CAM_LOW_P = cam(LOW, pitch=40, safe=(0.03, 0.34, 0.12, 0.09))
CAM_LOW_L = cam(LOW, pitch=40, safe=(0.36, 0.03, 0.12, 0.09))
LEFT = (-7.2, 1.4, -0.1, 7.6)                               # single-screen side (coach left)
CAM_L = cam(LEFT, pitch=38, yaw=-10, safe=(0.05, 0.05, 0.13, 0.12))
CAM_L_P = cam(LEFT, pitch=38, yaw=-10, safe=(0.05, 0.36, 0.13, 0.12))
RIGHT = (-1.4, 7.2, -0.1, 7.6)                              # double-screen side
CAM_R = cam(RIGHT, pitch=38, yaw=10, safe=(0.05, 0.05, 0.13, 0.12))
CAM_R_L = cam(RIGHT, pitch=38, yaw=10, safe=(0.38, 0.04, 0.13, 0.12))
CAM_LS = cam((-5.4, 0.8, -0.1, 4.9), pitch=32, yaw=-14, safe=(0.06, 0.06, 0.14, 0.12))   # the single screen, close
CAM_RS = cam((-0.8, 5.6, -0.1, 5.8), pitch=32, yaw=14, safe=(0.06, 0.06, 0.14, 0.12))    # the double screen, close
CAM_INTRO = {**CAM_LOW, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_LOW['dist'] * 0.95, 3)}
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
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.5, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}
proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                             'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}


def stag(play, scr, vs, n, label, fr=None, to=None, at=None):
    """screen tag at the screener (drawn from his plant): single / double; at = play time of the plant"""
    t = at if at is not None else (M[play].get('set') if 'set' in M[play] else 0.0)
    return {'type': 'screenTag', 'player': scr, 'vs': vs, 'n': n, 'label': label, 'plantAt': r3(t), 'size': 0.42, 'from': fr, 'to': to}


def wall(fr, to, color=GOLD):
    return {'type': 'wall', 'chain': ['O4', 'O5'], 'h': 1.1, 'color': color, 'draw': 0.4, 'rise': 0.3, 'opacity': 0.22, 'from': fr, 'to': to}


def screens(play, fr, to, single=True, double=True):
    out = []
    if single:
        out.append(stag(play, 'O3', 'X2', 1, 'SINGLE', fr, to, at=0.0))
    if double:
        out += [stag(play, 'O4', 'X2', 2, 'DOUBLE', fr, to, at=M[play].get('set', 0.0)), wall(fr, to)]
    return out


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def cutroute(k, fr, to, color=GOLD, pid='O2', t1=None):
    """the shooter's real route from his cut to the catch (or t1)"""
    m = M[k]
    t0 = m.get('cut', 0.5)
    end = t1 or m.get('p_catch_c') or m.get('p_curl_c') or m.get('p_bd_c') or m.get('covered') or m.get('stuck') or DUR[k]
    return route(pid, t0, end, fr, to, color)


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS, LAG = [], [], {}, {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Playback speed is capped at maxv (the play lags
        rather than speeds up; lag is reported), play time is clamped to the play (freeze on the last frame).
        Overlays may carry pfrom / pto (PLAY times) instead of from / to."""
        if anchors[0][0] > t0 + 1e-6:
            anchors = [(t0, anchors[0][1])] + list(anchors)
        rm, lag, lagd = [], 0.0, []
        for g, p in anchors:
            g = min(max(g, t0), t1)
            p = min(max(p, 0.0), DUR[play])
            if rm:
                if g <= rm[-1][0] + 1e-3:
                    continue
                want = p
                p = max(p, rm[-1][1])
                p = min(p, rm[-1][1] + maxv * (g - rm[-1][0]))
                if want - p > 0.15:
                    lagd.append((round(g - t0, 2), round(want, 2), round(p, 2)))
                lag = max(lag, want - p)
                if p <= rm[-1][1]:
                    p = rm[-1][1] + 0.0001 * (g - rm[-1][0])
            rm.append([g, p])
        if rm[-1][0] < t1 - 1e-3:
            rm.append([t1, min(DUR[play], rm[-1][1] + 0.0001)])
        if lag > 0.15:
            LAG[sid] = [round(lag, 2), round(t1 - t0, 2)] + lagd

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

        def conv(lst):
            out = []
            for o in lst:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                o['from'] = o['from'] if o.get('from') is not None else t0
                o['to'] = o['to'] if o.get('to') is not None else t1
                o['from'], o['to'] = max(o['from'], t0), min(o['to'], t1)
                if o['to'] - o['from'] < 0.2:
                    continue
                o['from'], o['to'] = loc(o['from']), loc(o['to'])
                out.append(o)
            return out

        cams = cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv(ov), 'screen': conv(scr), 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})


    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    B = lambda k: r3(S(k) - 0.25)
    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    std = lambda fr, to: markers(fr, to)

    def replay(sid, a, b, play, p0, p1, cm, single=True, double=True):
        """game-speed replay of the whole action (wide camera), then hold the last frame"""
        p0 = max(p0, p1 - (b - a) + 0.3)       # end on the ball going in, then a short hold
        p1 = min(p1, p0 + (b - a))
        clip(sid, a, b, play, [(a, p0), (a + (p1 - p0), p1), (b, p1 + 0.0001)], [key(a, cm), key(b, push(cm, 0.97), 'linear')],
             markers(a, b) + screens(play, a, b, single=single, double=double) + passes(play, a, b, GOLD), maxv=1.0)

    # =========================================================================================== 00 COLD OPEN
    c = M['curl']
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    clip('00-open', t0, t1, 'curl', [(t0, 0.0), (g0 - 1.4, 0.001), (W(0, 'decision') - 0.2, c['curl'] - 0.2), (t1, c['layup_in'] + 0.6)],
         [key(0, CAM_INTRO), key(W(0, 'shooter'), CAM_LOW_P), key(t1, push(CAM_LOW_P, 0.97), 'linear')],
         markers(W(0, 'shooter') - 0.3, t1) + screens('curl', W(0, 'three') - 0.1, t1, single=True) + [ring('O2', W(0, 'shooter') - 0.1, t1, GOLD, 1.0, True)]
         + passes('curl', W(0, 'decision'), t1, GOLD), maxv=1.0)
    item('intro', 0, g0 - 0.2, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE FLOPPY', 'ACTION'],
         sub='Free your shooter with off-ball screens. Read the defender. Take what he gives you.', code='E2AL-027')
    item('point', W(0, 'shooter') - 0.2, t1 + 0.2, heading='The Floppy', items=[
        {'text': 'One shooter', 'at': r3(W(0, 'shooter') - 0.05)}, {'text': 'Three screeners', 'at': r3(W(0, 'three') - 0.05)},
        {'text': 'A decision on the move', 'at': r3(W(0, 'decision') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'Offense against man-to-man')
    d, s = M['double'], M['single']
    t0, t1 = cut['ch1'], B(2)
    clip('01-double', t0, t1, 'double', [(t0, 0.0), (W(1, 'Somebody') - 0.2, d['cut'] + 0.2), (t1, d['shot'] + 0.5)],
         [key(t0, CAM_LOW), key(t1, push(CAM_LOW, 0.97), 'linear')],
         markers(t0, t1) + screens('double', W(1, 'Somebody') - 0.2, t1, single=False) + [cutroute('double', W(1, 'Somebody'), t1)] + passes('double', t0, t1), maxv=1.0)
    item('caption', S(1), W(1, 'Somebody') - 0.15, text='GREAT SHOOTERS ARE RARELY OPEN BY ACCIDENT')
    item('caption', W(1, 'Somebody'), t1, text='SOMEBODY SCREENS · HE KNOWS HOW TO USE IT')
    t0, t1 = B(2), B(3)
    gU = W(2, 'under')
    clip('01-start', t0, t1, 'single', [(t0, 0.0), (gU + 0.6, 0.0001), (W(2, 'chooses') - 0.1, s['sell'] + 0.3), (t1, s['cut'] + 1.2)],
         [key(t0, CAM_LOW_P), key(t1, CAM_LOW_P)],
         markers(t0, t1) + [ring('O2', gU - 0.2, t1, GOLD, 1.05, True)] + screens('single', W(2, 'chooses') - 0.2, t1),
         [pin('O2', 'STARTS UNDER THE BASKET', gU - 0.1, W(2, 'chooses') - 0.2, 'gold'), pin('O2', 'CHOOSES HIS SIDE', W(2, 'chooses'), t1, 'gold')], maxv=0.9)
    item('caption', S(2), gU - 0.2, text='YOUTH BASKETBALL → EUROLEAGUE', sub='a simple set')
    t0, t1 = B(3), cut['ch2']
    clip('01-plan', t0, t1, 'single', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_LOW_L), key(t1, push(CAM_LOW_L, 0.96), 'linear')],
         markers(t0, t1) + screens('single', t0, t1))
    item('point', S(3) - 0.1, t1 + 0.2, side='right', heading='In this lesson', items=[
        {'text': 'The alignment', 'at': r3(W(3, 'alignment') - 0.1)}, {'text': 'Both sides', 'at': r3(W(3, 'both') - 0.1)},
        {'text': 'Four cuts', 'at': r3(W(3, 'four') - 0.1)}, {'text': 'The counters', 'at': r3(W(3, 'counters') - 0.1)},
        {'text': 'The mistakes that kill it', 'at': r3(W(3, 'mistakes') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH2 UNDERSTANDING THE FLOPPY
    card(2, 'A crowd of bodies. Two choices.')
    t0, t1 = cut['ch2'], B(5)
    clip('02-crowd', t0, t1, 'single', [(t0, 0.0), (W(4, 'follow') - 0.2, s['cut'] + 0.5), (t1, s['single_hit'] + 0.4)],
         [key(t0, CAM_LOW), key(W(4, 'follow'), CAM_L), key(t1, CAM_L)],
         markers(t0, t1) + screens('single', W(4, 'follow') - 0.3, t1, double=False) + [ring('X2', S(4), t1, RED, 1.0, True), cov('X2', 'O2', W(4, 'follow') - 0.2, t1, RED)],
         [pin('X2', 'HAS TO FOLLOW HIM', W(4, 'follow') - 0.1, t1, 'red')], maxv=0.85)
    t0, t1 = B(5), B(6)
    clip('02-sides', t0, t1, 'double', [(t0, d['set'] + 0.05), (t1, d['set'] + 0.0501)], [key(t0, CAM_LOW), key(t1, push(CAM_LOW, 0.96), 'linear')],
         markers(t0, t1) + [stag('double', 'O3', 'X2', 1, 'SINGLE', W(5, 'single') - 0.2, t1, at=0.0)]
         + [stag('double', 'O4', 'X2', 2, 'DOUBLE', W(5, 'double') - 0.2, t1, at=d['set']), wall(W(5, 'double') - 0.2, t1)]
         + [ring('X2', W(5, 'defense') - 0.1, t1, WHITE, 1.0, True)],
         [pin('X2', 'WHICH SIDE?', W(5, 'defense'), t1, 'white')])
    item('caption', W(5, 'defense') - 0.1, t1, text='THE DEFENSE DOES NOT KNOW WHERE HE IS GOING')
    t0, t1 = B(6), cut['ch3']
    clip('02-read', t0, t1, 'curl', [(t0, c['cut'] - 0.4), (W(6, 'reads') - 0.1, c['cut'] + 0.6), (t1, c['curl'] + 0.2)],
         [key(t0, CAM_RS), key(t1, push(CAM_RS, 0.95), 'linear')],
         markers(t0, t1) + screens('curl', t0, t1, single=False) + [ring('X2', W(6, 'reads') - 0.1, t1, GOLD, 1.0, True), cov('O2', 'X2', W(6, 'reads') - 0.1, t1, GOLD)],
         [pin('O2', 'READS HIS DEFENDER', W(6, 'reads'), W(6, 'during') - 0.15, 'gold'), pin('O2', 'BEFORE · DURING THE SCREEN', W(6, 'during') - 0.1, t1, 'gold')], maxv=0.6)
    item('badge', S(6) - 0.1, t1, text='SLOW MOTION')
    item('caption', S(6), W(6, 'reads') - 0.2, text='HE DOES NOT DECIDE IN ADVANCE', tone='white')

    # =========================================================================================== CH3 INITIAL ALIGNMENT
    card(3, 'Every example starts here.')
    t0, t1 = cut['ch3'], cut['ch4']
    clip('03-align', t0, t1, 'single', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_LOW_L), key(W(9, 'Two') - 0.3, CAM_LOW_L), key(t1, push(CAM_LOW_L, 0.95), 'linear')],
         markers(t0, t1) + [ring('O1', W(7, 'point') - 0.1, W(8, 'shooter') - 0.15, GOLD, 1.0, True), ring('O2', W(8, 'shooter') - 0.1, W(8, 'One') - 0.15, GOLD, 1.0, True),
                            ring('O3', W(8, 'One') - 0.1, W(9, 'Two') - 0.15, GOLD, 1.0, True), ring('O4', W(9, 'Two') - 0.1, S(10) - 0.15, GOLD, 1.0, True),
                            ring('O5', W(9, 'Two') - 0.1, S(10) - 0.15, GOLD, 1.0, True),
                            stag('single', 'O3', 'X2', 1, 'SINGLE', W(8, 'One') - 0.1, t1, at=0.0), stag('single', 'O4', 'X2', 2, 'DOUBLE', W(9, 'Two') - 0.1, t1, at=0.0),
                            space(-5.2, 6.3, W(10, 'wings') - 0.1, t1, 1.0), space(5.2, 6.3, W(10, 'wings') - 0.1, t1, 1.0)],
         [pin('O1', 'POINT GUARD · BALL', W(7, 'point'), W(8, 'shooter') - 0.15, 'gold'), pin('O2', 'SHOOTER', W(8, 'shooter'), W(8, 'One') - 0.15, 'gold'),
          pin('O3', 'SINGLE SCREEN · LEFT BLOCK', W(8, 'One'), W(9, 'Two') - 0.15, 'gold'), pin('O5', 'DOUBLE · SIDE BY SIDE', W(9, 'Two'), S(10) - 0.15, 'gold')])
    item('caption', S(10), t1, text='THE WINGS ARE EMPTY', sub='that is where he wants to catch')
    item('point', S(7) - 0.1, S(10) - 0.2, side='left', heading='Alignment', items=[
        {'text': '1 · ball at the top', 'at': r3(W(7, 'point') - 0.05)}, {'text': '2 · shooter under the basket', 'at': r3(W(8, 'shooter') - 0.05)},
        {'text': '3 · single, left block', 'at': r3(W(8, 'One') - 0.05)}, {'text': '4 + 5 · double, right side', 'at': r3(W(9, 'Two') - 0.05)}])

    # =========================================================================================== CH4 SINGLE-SCREEN SIDE
    card(4, 'Example 1 · the single')
    t0, t1 = cut['ch4'], B(13)
    clip('04-single', t0, t1, 'single', [(t0, 0.0), (W(12, 'walks') - 0.1, s['sell'] - 0.1), (W(12, 'changes') - 0.1, s['plant'] - 0.15),
                                         (W(12, 'hard') + 0.2, s['cut'] + 0.9), (t1, s['single_hit'] - 0.1)],
         [key(t0, CAM_LOW), key(W(12, 'changes') - 0.3, CAM_L), key(t1, CAM_L)],
         markers(t0, t1) + screens('single', t0, t1, double=False) + [route('O2', s['sell'], s['plant'], W(12, 'walks') - 0.1, t1, WHITE, True),
                                                                     cutroute('single', W(12, 'changes'), t1)],
         [pin('O2', 'WALKS HIM TO THE DOUBLE', W(12, 'walks'), W(12, 'changes') - 0.15, 'white'), pin('O2', 'CHANGES DIRECTION', W(12, 'changes'), t1, 'gold')], maxv=0.9)
    item('name', S(11) - 0.2, S(12) + 1.0, text='EXAMPLE 1', sub='The single-screen side.', kicker='SET UP · COME BACK HARD')
    t0, t1 = B(13), B(14)
    clip('04-shoulder', t0, t1, 'single', [(t0, s['single_hit'] - 0.9), (W(13, 'stuck') - 0.1, s['single_hit'] + 0.05), (t1, s['single_hit'] + 0.25)],
         [key(t0, CAM_LS), key(t1, push(CAM_LS, 0.92), 'linear')],
         markers(t0, t1) + screens('single', t0, t1, double=False) + [ring('X2', W(13, 'defender') - 0.1, t1, RED, 1.0, True)],
         [pin('O2', 'SHOULDER TO SHOULDER', S(13), W(13, 'defender') - 0.15, 'gold'), pin('X2', 'STUCK BEHIND THE SCREEN', W(13, 'defender'), t1, 'red')], maxv=0.4)
    item('badge', S(13) - 0.1, t1, text='SLOW MOTION')
    t0, t1 = B(14), cut['ch5']
    rp = r3(Ee(14) + 0.8)
    replay('04-replay', rp, t1, 'single', s['cut'] + 0.3, s['shot_in'] + 0.3, CAM_LOW, double=False)
    clip('04-shot', t0, rp, 'single', [(t0, s['single_hit'] + 0.3), (W(14, 'arrives') + 0.2, s['p_catch_c'] - 0.05), (W(14, 'Catch') + 0.1, s['p_catch_c'] + 0.05),
                                       (W(14, 'shoot') + 0.4, s['shot'] + 0.35), (Ee(14) + 0.8, s['shot_in'] + 0.5)],
         [key(t0, CAM_L), key(Ee(14) + 0.8, CAM_L)],
         markers(t0, t1) + screens('single', t0, t1, double=False) + passes('single', t0, Ee(14) + 0.8) + [ring('O2', S(14), W(14, 'shoot') + 0.4, GOLD, 1.0, True)],
         [pin('O2', 'FEET SET BEFORE THE BALL', S(14), W(14, 'Catch') - 0.1, 'gold'), pin('O2', 'CATCH · SHOOT', W(14, 'Catch'), Ee(14) + 0.8, 'gold')], maxv=1.0)
    item('badge', rp + 0.05, t1, text='GAME SPEED')

    # =========================================================================================== CH5 DOUBLE-SCREEN SIDE
    card(5, 'Example 2 · the double')
    t0, t1 = cut['ch5'], B(17)
    clip('05-double', t0, t1, 'double', [(t0, 0.0), (W(16, 'Two') - 0.1, d['set'] - 0.2), (W(16, 'around') + 0.2, d['double_hit'] - 0.2), (t1, d['double_hit'] + 0.1)],
         [key(t0, CAM_LOW), key(W(16, 'Two') - 0.3, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + screens('double', W(16, 'Two') - 0.2, t1, single=False) + [route('X2', d['cut'], d['double_hit'] + 0.4, W(16, 'around') - 0.3, t1, RED, True)],
         [pin('O4', 'TWO BODIES · ONE WALL', W(16, 'Two'), W(16, 'defender') - 0.15, 'gold'), pin('X2', 'ALL THE WAY AROUND', W(16, 'defender'), t1, 'red')], maxv=0.9)
    item('name', S(15) - 0.2, S(16) + 0.6, text='EXAMPLE 2', sub='The double-screen side.', kicker='TWO SCREENERS · ONE WALL')
    t0, t1 = B(17), B(18)
    clip('05-wall', t0, t1, 'double', [(t0, d['set'] - 0.1), (W(17, 'shooter') - 0.1, d['cut'] + 0.2), (W(17, 'pops') + 0.3, d['p_catch_c'] - 0.3), (t1, d['p_catch_c'] - 0.1)],
         [key(t0, CAM_RS), key(t1, push(CAM_RS, 0.95), 'linear')],
         markers(t0, t1) + screens('double', t0, t1, single=False) + [cutroute('double', W(17, 'shooter') - 0.1, t1)],
         [pin('O4', 'STILL · WIDE BASE', S(17), W(17, 'shooter') - 0.15, 'gold'), pin('O2', 'TIGHT TO THE SCREEN', W(17, 'tight') - 0.1, W(17, 'pops') - 0.1, 'gold'),
          pin('O2', 'POPS TO THE WING', W(17, 'pops'), t1, 'gold')], maxv=0.75)
    item('badge', S(17) - 0.1, t1, text='SLOW MOTION')
    t0, t1 = B(18), cut['ch6']
    rp = r3(Ee(18) + 0.7)
    replay('05-replay', rp, t1, 'double', d['cut'], d['shot_in'] + 0.3, CAM_LOW, single=False)
    clip('05-shot', t0, rp, 'double', [(t0, d['p_catch_c'] - 0.1), (W(18, 'Open') + 0.4, d['shot_in'] + 0.2), (Ee(18) + 0.7, d['shot_in'] + 0.5)],
         [key(t0, CAM_R), key(Ee(18) + 0.7, CAM_R)],
         markers(t0, t1) + screens('double', t0, t1, single=False) + passes('double', t0, t1) + [ring('O2', S(18), Ee(18) + 0.6, GOLD, 1.0, True)],
         [pin('O2', 'CHEST TO THE RIM', S(18), Ee(18) + 0.6, 'gold')], maxv=1.0)
    item('badge', rp + 0.05, t1, text='GAME SPEED')

    # =========================================================================================== CH6 READING THE DEFENDER
    card(6, 'His defender decides the cut.')
    t0, t1 = cut['ch6'], B(21)
    clip('06-before', t0, t1, 'single', [(t0, 0.0), (S(20) - 0.1, s['sell'] + 0.1), (W(20, 'back') - 0.1, s['sell'] + 0.4), (t1, s['plant'] + 0.1)],
         [key(t0, CAM_LOW_P), key(S(20), CAM_LOW_P), key(t1, push(CAM_LOW_P, 0.93), 'linear')],
         markers(t0, t1) + screens('single', t0, t1) + [ring('O2', S(19), t1, GOLD, 1.0, True), cov('O2', 'X2', S(20), t1, GOLD)],
         [pin('O2', 'LOOKS AT HIM', S(20) + 0.2, W(20, 'Is') - 0.1, 'gold'), pin('X2', 'ON MY BACK?', W(20, 'back') - 0.1, W(20, 'below') - 0.1, 'white'),
          pin('X2', 'BELOW THE SCREEN?', W(20, 'below') - 0.1, W(20, 'above') - 0.1, 'white'), pin('X2', 'ABOVE IT?', W(20, 'above') - 0.1, t1, 'white')], maxv=0.7)
    item('point', S(19) - 0.1, t1 + 0.2, side='right', heading='The most important skill', items=[
        {'text': 'Before the screen: look', 'at': r3(S(20) - 0.05)}, {'text': 'On my back?', 'at': r3(W(20, 'back') - 0.1)},
        {'text': 'Below the screen?', 'at': r3(W(20, 'below') - 0.1)}, {'text': 'Above it?', 'at': r3(W(20, 'above') - 0.1)}])
    t0, t1 = B(21), B(22)
    clip('06-during', t0, t1, 'curl', [(t0, c['cut'] + 0.6), (W(21, 'feels') + 0.3, c['double_hit'] - 0.4), (t1, c['curl'] - 0.1)],
         [key(t0, CAM_RS), key(t1, push(CAM_RS, 0.93), 'linear')],
         markers(t0, t1) + screens('curl', t0, t1, single=False) + [ring('X2', W(21, 'feels') - 0.1, t1, WHITE, 1.0, True)],
         [pin('O2', 'FEELS WHERE HE IS', W(21, 'feels') - 0.1, W(21, 'choice') - 0.15, 'gold'), pin('X2', 'HIS CHOICE = YOUR CUT', W(21, 'choice') - 0.1, t1, 'white')], maxv=0.5)
    item('badge', S(21) - 0.1, t1, text='SLOW MOTION')
    # four reads in four quick shots
    g = [B(22), W(22, 'Chasing') - 0.2, W(22, 'Cheating') - 0.2, W(22, 'Locking') - 0.2, cut['ch7']]
    fd, bd = M['fade'], M['bd']
    for i, (play, p0, p1, cm, txt, cutw, who, col) in enumerate([
            ('double', d['double_hit'] - 0.5, d['p_catch_c'], CAM_R, 'STUCK → STRAIGHT', 'STRAIGHT', 'X2', RED),
            ('curl', c['double_hit'] - 0.3, c['p_curl_c'], CAM_RS, 'CHASING → CURL', 'CURL', 'X2', RED),
            ('fade', fd['cheat'] - 0.2, fd['p_catch_c'] - 0.4, CAM_LS, 'CHEATING UNDER → FADE', 'FADE', 'X2', RED),
            ('bd', bd['plant'] - 1.2, bd['p_bd_c'] + 0.2, CAM_LS, 'LOCKING THE TOP → BACKDOOR', 'BACKDOOR', 'X2', RED)]):
        a, b = r3(g[i]), r3(g[i + 1])
        clip(f'06-read{i + 1}', a, b, play, [(a, p0), (b, p1)], [key(a, cm), key(b, push(cm, 0.96), 'linear')],
             markers(a, b) + screens(play, a, b, single=(play in ('fade', 'bd')), double=(play in ('double', 'curl'))) + [ring(who, a + 0.1, b, col, 1.0, True), cutroute(play, a, b)],
             [pin('O2', cutw, a + 0.3, b, 'gold')], maxv=1.0)
        item('caption', a + 0.05, b, text=txt)

    # =========================================================================================== CH7 STRAIGHT CUT
    card(7, 'He is late: pop to the wing.')
    t0, t1 = cut['ch7'], B(25)
    clip('07-straight', t0, t1, 'double', [(t0, d['cut'] - 0.2), (W(23, 'late') + 0.2, d['double_hit'] + 0.1), (W(24, 'straight') - 0.1, d['double_hit'] + 0.5),
                                           (W(24, 'chest') + 0.3, d['p_catch_c'] + 0.15), (t1, d['shot_in'])],
         [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + screens('double', t0, t1, single=False) + [ring('X2', W(23, 'late') - 0.3, W(24, 'straight'), RED, 1.0, True), cutroute('double', W(24, 'straight') - 0.2, t1)]
         + passes('double', t0, t1),
         [pin('X2', 'LATE · TRAPPED', W(23, 'late') - 0.1, W(24, 'straight') - 0.15, 'red'), pin('O2', 'STRAIGHT LINE TO THE WING', W(24, 'straight'), W(24, 'chest') - 0.1, 'gold'),
          pin('O2', 'CHEST TO THE RIM', W(24, 'chest'), t1, 'gold')], maxv=0.8)
    t0, t1 = B(25), cut['ch8']
    clip('07-pace', t0, t1, 'single', [(t0, s['cut'] - 0.3), (W(25, 'Slow') - 0.1, s['cut'] + 0.4), (W(25, 'fast') - 0.1, s['single_hit'] - 0.1), (t1, s['p_catch_c'] + 0.1)],
         [key(t0, CAM_L), key(t1, CAM_L)],
         markers(t0, t1) + screens('single', t0, t1, double=False) + [route('O2', s['sell'], s['single_hit'], W(25, 'Slow') - 0.2, t1, WHITE, True),
                                                                     route('O2', s['single_hit'], s['p_catch_c'], W(25, 'fast') - 0.2, t1, GOLD)],
         [pin('O2', 'SLOW IN', W(25, 'Slow') - 0.1, W(25, 'fast') - 0.15, 'white'), pin('O2', 'FAST OUT', W(25, 'fast') - 0.1, t1, 'gold')], maxv=1.1)
    item('caption', S(25), t1, text='CHANGE OF PACE', sub='slow into the screen · fast out of it')

    # =========================================================================================== CH8 CURL CUT
    card(8, 'He chases: curl to the rim.')
    t0, t1 = cut['ch8'], B(27)
    clip('08-chase', t0, t1, 'curl', [(t0, 0.0), (W(26, 'chases') + 0.2, c['cut'] + 0.3), (t1, c['cut'] + 1.0)],
         [key(t0, CAM_LOW), key(t1, CAM_R)],
         markers(t0, t1) + screens('curl', t0, t1, single=False) + [ring('X2', W(26, 'chases') - 0.2, t1, RED, 1.0, True)],
         [pin('X2', 'ON HIS HIP', W(26, 'hip') - 0.2, t1, 'red')], maxv=1.0)
    t0, t1 = B(27), B(28)
    gSo = W(27, 'So')
    clip('08-curl', t0, t1, 'curl', [(t0, c['cut'] + 1.0), (gSo - 0.1, c['double_hit'] - 0.1), (W(27, 'basket') + 0.3, c['curl'] + 0.25), (t1, c['curl'] + 0.4)],
         [key(t0, CAM_RS), key(t1, push(CAM_RS, 0.92), 'linear')],
         markers(t0, t1) + screens('curl', t0, t1, single=False) + [ring('X2', t0 + 0.1, gSo, RED, 1.0, True), cov('X2', 'O2', t0 + 0.1, gSo, RED),
                                                                    proute('O2', c['double_hit'] - 0.2, c['p_curl_c'], c['double_hit'] - 0.2, c['curl'] + 0.5)],
         [pin('X2', 'POP TO THE WING = STILL WITH HIM', W(27, 'pops') - 0.1, gSo - 0.15, 'red'), pin('O2', 'CURLS TIGHT AROUND THE SCREENER', gSo, t1, 'gold')], maxv=0.45)
    item('badge', S(27) - 0.1, t1, text='SLOW MOTION · FRAME BY FRAME')
    t0, t1 = B(28), B(29)
    clip('08-stuck', t0, t1, 'curl', [(t0, c['curl'] + 0.4), (W(28, 'defender') - 0.1, c['p_curl_c'] - 0.25), (t1, c['p_curl_c'] - 0.05)],
         [key(t0, CAM_RS), key(t1, push(CAM_RS, 0.9), 'linear')],
         markers(t0, t1) + screens('curl', t0, t1, single=False) + [ring('X2', W(28, 'defender') - 0.1, t1, RED, 1.0), ring('O4', S(28), t1, GOLD, 0.9), ring('O5', S(28), t1, GOLD, 0.9)]
         + passes('curl', t0, t1),
         [pin('O5', 'THE SCREENERS HOLD', S(28), W(28, 'defender') - 0.15, 'gold'), pin('X2', 'BEHIND TWO BODIES', W(28, 'defender'), t1, 'red')], maxv=0.4)
    t0, t1 = B(29), cut['ch9']
    rp = r3(Ee(29) + 0.6)
    replay('08-replay', rp, t1, 'curl', c['cut'] + 0.6, c['layup_in'] + 0.3, CAM_LOW, single=False)
    clip('08-finish', t0, rp, 'curl', [(t0, c['p_curl_c'] - 0.05), (W(29, 'two') - 0.1, c['p_curl_c'] + 0.1), (W(29, 'finish') + 0.3, c['layup_in'] + 0.2),
                                       (Ee(29) + 0.6, c['layup_in'] + 0.6)],
         [key(t0, CAM_R), key(Ee(29) + 0.6, CAM_R)],
         markers(t0, t1) + screens('curl', t0, t1, single=False) + [ring('O2', S(29), Ee(29) + 0.5, GOLD, 1.0, True)],
         [pin('O2', 'CATCH ON THE MOVE', S(29), W(29, 'two') - 0.1, 'gold'), pin('O2', 'TWO STEPS · FINISH', W(29, 'two'), Ee(29) + 0.5, 'gold')], maxv=1.0)
    item('badge', rp + 0.05, t1, text='GAME SPEED')

    # =========================================================================================== CH9 FADE CUT
    card(9, 'He cheats under: fade.')
    t0, t1 = cut['ch9'], B(31)
    clip('09-cheat', t0, t1, 'fade', [(t0, 0.0), (W(30, 'anticipates') - 0.1, fd['cut'] + 0.1), (W(30, 'under') + 0.3, fd['cheat'] + 0.35), (t1, fd['cheat'] + 0.55)],
         [key(t0, CAM_LOW), key(W(30, 'anticipates') - 0.3, CAM_L), key(t1, CAM_LS)],
         markers(t0, t1) + screens('fade', t0, t1, double=False) + [ring('X2', W(30, 'anticipates') - 0.2, t1, RED, 1.0, True),
                                                                   route('X2', fd['cheat'] - 0.3, fd['cheat'] + 0.6, W(30, 'cuts') - 0.2, t1, RED, True)],
         [pin('X2', 'ANTICIPATES THE CURL', W(30, 'anticipates'), W(30, 'cuts') - 0.15, 'red'), pin('X2', 'CUTS UNDER', W(30, 'cuts'), t1, 'red')], maxv=0.8)
    t0, t1 = B(31), B(32)
    clip('09-space', t0, t1, 'fade', [(t0, fd['cheat'] + 0.55), (t1, fd['cheat'] + 0.75)], [key(t0, CAM_LS), key(t1, push(CAM_LS, 0.94), 'linear')],
         markers(t0, t1) + screens('fade', t0, t1, double=False) + [space(-5.6, 1.6, W(31, 'behind') - 0.1, t1, 1.1), space(-2.4, 3.6, W(31, 'front') - 0.1, t1, 0.8, RED)])
    item('badge', S(31) - 0.1, t1, text='FREEZE')
    item('caption', S(31), t1, text='THE SPACE IS BEHIND THE SCREEN', sub='not in front of it')
    t0, t1 = B(32), B(33)
    clip('09-fade', t0, t1, 'fade', [(t0, fd['cheat'] + 0.75), (W(32, 'corner') + 0.3, fd['fade'] + 0.5), (W(32, 'walls') + 0.3, fd['single_hit'] + 0.1), (t1, fd['p_catch_c'] - 0.25)],
         [key(t0, CAM_LS), key(W(32, 'corner'), CAM_L), key(t1, CAM_L)],
         markers(t0, t1) + screens('fade', t0, t1, double=False) + [cutroute('fade', t0, t1), ring('O3', W(32, 'screener') - 0.1, t1, GOLD, 1.0, True)] + passes('fade', t0, t1),
         [pin('O2', 'FADES TO THE CORNER', S(32), W(32, 'screener') - 0.15, 'gold'), pin('O3', 'TURNS · WALLS HIM OFF', W(32, 'screener'), t1, 'gold')], maxv=0.6)
    item('badge', S(32) - 0.1, t1, text='SLOW MOTION · FRAME BY FRAME')
    t0, t1 = B(33), cut['ch10']
    rp = r3(Ee(33) + 0.7)
    replay('09-replay', rp, t1, 'fade', fd['cut'], fd['shot_in'] + 0.3, CAM_LOW, double=False)
    clip('09-shot', t0, rp, 'fade', [(t0, fd['p_catch_c'] - 0.25), (W(33, 'Feet') - 0.1, fd['p_catch_c'] + 0.05), (W(33, 'three') + 0.4, fd['shot_in'] + 0.2),
                                     (Ee(33) + 0.7, fd['shot_in'] + 0.5)],
         [key(t0, CAM_L), key(Ee(33) + 0.7, CAM_L)],
         markers(t0, t1) + screens('fade', t0, t1, double=False) + passes('fade', t0, t1) + [ring('O2', S(33), Ee(33) + 0.6, GOLD, 1.0, True)],
         [pin('O2', 'FEET SET · OPEN THREE', W(33, 'Feet'), Ee(33) + 0.6, 'gold')], maxv=1.0)
    item('badge', rp + 0.05, t1, text='GAME SPEED')

    # =========================================================================================== CH10 BACKDOOR COUNTER
    card(10, 'He locks the top: back to the rim.')
    t0, t1 = cut['ch10'], B(35)
    clip('10-lock', t0, t1, 'bd', [(t0, 0.0), (W(34, 'locks') - 0.1, bd['cut'] + 0.8), (t1, bd['plant'] - 0.15)],
         [key(t0, CAM_LOW), key(W(34, 'locks') - 0.3, CAM_L), key(t1, CAM_LS)],
         markers(t0, t1) + screens('bd', t0, t1, double=False) + [ring('X2', W(34, 'locks') - 0.2, t1, RED, 1.0, True), cov('X2', 'O1', W(34, 'between') - 0.1, t1, RED)],
         [pin('X2', 'LOCKS THE TOP SIDE', W(34, 'locks'), W(34, 'between') - 0.15, 'red'), pin('X2', 'BETWEEN SHOOTER AND BALL', W(34, 'between'), t1, 'red')], maxv=0.8)
    t0, t1 = B(35), B(36)
    clip('10-gives', t0, t1, 'bd', [(t0, bd['plant'] - 0.15), (t1, bd['plant'] - 0.05)], [key(t0, CAM_LS), key(t1, push(CAM_LS, 0.94), 'linear')],
         markers(t0, t1) + screens('bd', t0, t1, double=False) + [space(-4.9, 5.4, S(35), W(35, 'But') - 0.1, 0.9, RED), space(-0.9, 1.4, W(35, 'basket') - 0.2, t1, 1.0)])
    item('badge', S(35) - 0.1, t1, text='FREEZE')
    item('caption', S(35), W(35, 'But') - 0.1, text='WING DENIED', tone='red')   # V2 SYS-7: was 'THE WING IS GONE' (1.48 s < 1.81 s)
    item('caption', W(35, 'But'), t1, text='…BUT THE BASKET IS OPEN')
    t0, t1 = B(36), B(37)
    clip('10-plant', t0, t1, 'bd', [(t0, bd['plant'] - 0.05), (W(36, 'cuts') - 0.1, bd['back'] + 0.1), (t1, bd['p_bd_c'] - 0.35)],
         [key(t0, CAM_LS), key(t1, push(CAM_LS, 0.96), 'linear')],
         markers(t0, t1) + screens('bd', t0, t1, double=False) + [proute('O2', bd['back'], bd['p_bd_c'] + 0.3, bd['plant'], bd['p_bd_c']), ring('O2', S(36), t1, GOLD, 1.0, True)]
         + passes('bd', t0, t1),
         [pin('O2', 'PLANTS THE OUTSIDE FOOT', S(36), W(36, 'cuts') - 0.15, 'gold'), pin('O2', 'BACK TO THE RIM', W(36, 'cuts'), t1, 'gold')], maxv=0.4)
    item('badge', S(36) - 0.1, t1, text='SLOW MOTION · FRAME BY FRAME')
    t0, t1 = B(37), cut['ch11']
    rp = r3(Ee(37) + 0.8)
    replay('10-replay', rp, t1, 'bd', bd['cut'] + 0.6, bd['layup_in'] + 0.3, CAM_LOW, double=False)
    clip('10-layup', t0, rp, 'bd', [(t0, bd['p_bd_c'] - 0.35), (W(37, 'Layup') + 0.5, bd['layup_in'] + 0.2), (Ee(37) + 0.8, bd['layup_in'] + 0.6)],
         [key(t0, CAM_L), key(Ee(37) + 0.8, CAM_L)],
         markers(t0, t1) + screens('bd', t0, t1, double=False) + passes('bd', t0, t1) + [ring('O2', S(37), Ee(37) + 0.7, GOLD, 1.0, True)],
         [pin('O2', 'OVER THE TOP · LAYUP', S(37), Ee(37) + 0.7, 'gold')], maxv=1.0)
    item('badge', rp + 0.05, t1, text='GAME SPEED')

    # =========================================================================================== CH11 SECONDARY OPTIONS
    card(11, 'The first option is gone. Keep playing.')
    sw, po = M['switch'], M['pop']
    t0, t1 = cut['ch11'], B(41)
    clip('11-switch', t0, t1, 'switch', [(t0, 0.3), (W(39, 'switches') + 0.2, sw['switch'] + 0.1), (W(39, 'big') + 0.2, sw['switch'] + 0.9),
                                         (W(40, 'catches') + 0.2, sw['p_catch_c'] + 0.05), (W(40, 'dribble') + 0.2, sw['drive'] + 0.2), (W(40, 'rim') + 0.4, sw['layup'] - 0.3),
                                         (t1, sw['layup_in'] + 0.6)],
         [key(t0, CAM_LOW), key(W(39, 'switches') - 0.3, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + screens('switch', t0, W(40, 'catches'), single=False) + [ring('X5', W(39, 'switches') - 0.2, t1, RED, 1.05, True),
                                                                                  route('O2', sw['drive'], sw['gather'] + 0.4, W(40, 'dribble') - 0.3, t1, GOLD)] + passes('switch', t0, t1),
         [pin('X5', 'SWITCH: THE BIG IS ON HIM', W(39, 'switches'), W(40, 'catches') - 0.1, 'red'), pin('O2', 'ATTACK THE SLOWER DEFENDER', W(40, 'catches'), t1, 'gold')], maxv=1.0)
    item('caption', S(38), W(39, 'switches') - 0.2, text='COVERED ≠ OVER')
    item('name', W(39, 'switches') - 0.2, W(40, 'catches') - 0.1, text='SWITCH', sub='Exploit the mismatch.', kicker='SECONDARY OPTION 1')
    t0, t1 = B(41), cut['ch12']
    clip('11-pop', t0, t1, 'pop', [(t0, po['cut'] + 0.4), (W(41, 'steps') + 0.2, po['help'] + 0.2), (W(42, 'pops') + 0.2, po['pop'] + 0.3),
                                   (W(42, 'pass') + 0.2, po['p_o5_c'] + 0.05), (W(42, 'shot') + 0.4, po['shot'] + 0.3), (t1, po['shot_in'] + 0.4)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + screens('pop', t0, W(42, 'pops'), single=False) + [ring('X5', W(41, 'steps') - 0.2, W(42, 'pops'), RED, 1.0, True),
                                                                            ring('O5', W(42, 'pops') - 0.1, t1, GOLD, 1.05, True)] + passes('pop', t0, t1),
         [pin('X5', 'STEPS IN · STOPS THE CURL', W(41, 'steps'), W(42, 'pops') - 0.15, 'red'), pin('O5', 'SCREENER POPS · OPEN', W(42, 'pops'), t1, 'gold')], maxv=0.85)
    item('name', S(41) - 0.2, W(42, 'pops') - 0.1, text='HELP ON THE CURL', sub='The screener is open.', kicker='SECONDARY OPTION 2')
    item('caption', W(42, 'first'), t1, text='FIRST OPTION GONE → SECOND ONE OPEN')

    # =========================================================================================== CH12 COMMON MISTAKES
    card(12, 'Mistake → solution')
    #     line corr-word  bad        kt (play t at the correction)          label                              good      pg (play t)               fix text                                  rings        cam
    MI = [(43, 'Wait', 'm-early', M['m-early']['covered'] + 0.4, 'LEAVING TOO EARLY', 'double', d['set'] - 0.2, 'WAIT FOR THE SCREENER · THEN GO', ['O2'], CAM_R),
          (44, 'Screen', 'm-angle', M['m-angle']['covered'] - 0.3, 'POOR SCREEN ANGLE', 'single', s['cut'] + 0.2, 'SCREEN HIS BODY · BACK TO WHERE THE SHOOTER GOES', ['O3'], CAM_L),
          (45, 'Run', 'm-far', M['m-far']['covered'] - 0.2, 'CUTTING TOO FAR FROM THE SCREENER', 'single', s['cut'] + 0.4, 'SHOULDER TO SHOULDER', ['O2'], CAM_L),
          (46, 'Read', 'm-predet', M['m-predet']['stuck'] + 0.4, 'PREDETERMINING THE CUT', 'fade', fd['cheat'] - 0.1, 'READ HIM · FADE', ['O2', 'O2'], CAM_L),
          (47, 'Feet', 'm-orient', M['m-orient']['closed'] + 0.3, 'POOR BODY ORIENTATION ON THE CATCH', 'double', d['double_hit'] + 0.1, 'FEET SET · CHEST TO THE RIM · BEFORE THE CATCH', ['O2'], CAM_R),
          (48, 'Do', 'm-force', M['m-force']['rim'] + 0.2, 'FORCING THE SHOT', 'extra', M['extra']['p_catch_c'] - 0.1, 'MAKE THE EXTRA PASS', ['O2', 'O5'], CAM_R)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch12'] if i == 0 else B(k)
        b = B(k + 1) if k < 48 else cut['ch13']
        # V2 (QA, same bug class as E2AL-017 C-017-2): norm() is case-insensitive, so W(44, 'Screen') matched "Poor screen
        # angles" (293.46) instead of "Screen his body" (299.40): mistake #2 showed its bad clip 0.3 s and the correction
        # 6 s early. The correction word is the sentence start: take its capitalized occurrence.
        gc = r3(W(k, cw, [w['text'][:1] for w in L[k] if norm(w['text']) == norm(cw)].index(cw[0])) - 0.2)
        pb = max(0.0, kt - (gc - max(a, S(k) - 0.3)) * 0.95)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc, kt)], [key(a, cm), key(gc, cm)],
             std(a, gc) + screens(bad, a, gc, single=cm is CAM_L, double=cm is CAM_R) + passes(bad, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg[:1]])
        gb = min(DUR[good], pg + (b - gc))
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cm), key(b, cm)],
             std(gc, b) + screens(good, gc, b, single=cm is CAM_L, double=cm is CAM_R) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg[-1:]])
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    card(13, 'Read. Cut. Take what he gives you.')
    t0 = cut['ch13']
    cut['summary'] = r3(S(50) - 0.25)
    cut['outro'] = r3(W(51, 'More') - 0.4)
    t1 = cut['summary']
    clip('13-table', t0, t1, 'single', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_LOW), key(t1, CAM_LOW)], std(t0, t1))
    gT = W(49, 'Two')
    cols = [{'text': x, 'at': r3(gT + 0.12 * n)} for n, x in enumerate(['STUCK', 'CHASING', 'UNDER', 'TOP-LOCK'], 1)]
    item('table', t0 + 0.05, t1 + 0.3, heading='ONE SHOOTER · FOUR READS', cols=cols, rows=[
        {'label': 'The defender', 'at': r3(W(49, 'four') - 0.1), 'cells': ['Trapped behind the screen', 'On his hip', 'Cheats under the screen', 'Between him and the ball']},
        {'label': 'The cut', 'at': r3(W(49, 'shooter') - 0.1), 'cells': ['Straight to the wing', 'Curl to the rim', 'Fade to the corner', 'Backdoor']}])
    t0, t1 = cut['summary'], cut['outro']
    clip('13-summary', t0, t1, 'curl', [(t0, 0.0), (t1, c['layup_in'] + 0.4)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std(t0, t1), maxv=0.75)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'WAIT FOR THE SCREEN', 'at': r3(W(50, 'Wait') - 0.1)}, {'text': 'SHOULDER TO SHOULDER', 'at': r3(W(50, 'Run') - 0.1)},
        {'text': 'CHANGE PACE', 'at': r3(W(50, 'Change') - 0.1)}, {'text': 'READ HIM · BEFORE AND DURING', 'at': r3(W(50, 'Read') - 0.1)},
        {'text': 'CATCH READY', 'at': r3(W(50, 'Catch') - 0.1)}, {'text': 'TAKE WHAT THE DEFENSE GIVES', 'at': r3(W(50, 'take') - 0.1)}])
    clip('14-end', t1, END, 'curl', [(t1, DUR['curl']), (END, DUR['curl'] + 0.0001)], [key(t1, CAM_LOW), key(END, CAM_LOW)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', W(0, 'shooter') + 0.4, cut['outro'])
    item('progress', W(0, 'shooter'), cut['outro'], marks=[r3(c_) for c_ in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
    # keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
    caps = sorted([o for o in learn if o['type'] == 'caption'], key=lambda o: o['from'])
    for c_, nx in zip(caps, caps[1:] + [None]):
        need = len((c_['text'] + ' ' + c_.get('sub', '')).split()) / 3.3 + 0.6
        if c_['to'] - c_['from'] < need - 1e-3:
            c_['to'] = r3(min(c_['from'] + need, nx['from'] if nx else c_['from'] + need))
            if c_['to'] - c_['from'] < need - 0.05:
                print(f"SYS-7 short caption {c_['from']:.2f} {c_['to'] - c_['from']:.2f}s < {need:.2f}s: {c_['text']}", file=sys.stderr)
    pts = sorted([o for o in learn if o['type'] == 'point'], key=lambda o: o['from'])
    for c_, nx in zip(pts, pts[1:] + [None]):
        need = max(it['at'] + len(it['text'].split()) / 3.3 + 0.6 for it in c_['items'])
        if c_['to'] < need - 1e-3:
            nxc = min([o['from'] + 0.2 for o in learn if o['type'] in ('chapter', 'diagram', 'summary', 'outro', 'table') and o['from'] > c_['from']] or [need])
            c_['to'] = r3(max(c_['to'], min(need, nx['from'] if nx else need, nxc)))
            if c_['to'] < need - 0.05:
                print(f"SYS-7 short point panel {c_['from']:.2f} '{c_['heading']}': last item {c_['to'] - max(i['at'] for i in c_['items']):.2f}s", file=sys.stderr)

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-027-floppy-action', 'title': 'E2A LEARN 027 - The Floppy Action', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'LOW': CAM_LOW, 'L': CAM_L, 'R': CAM_R, 'LS': CAM_LS, 'RS': CAM_RS, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al027.fit.words.json'))
    ap.add_argument('--voice', default='e2al027/voice.wav')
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
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
