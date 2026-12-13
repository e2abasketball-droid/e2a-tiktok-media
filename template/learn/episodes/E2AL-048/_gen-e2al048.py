#!/usr/bin/env python3
"""E2A LEARN 048 - Defensive Denial and Top Lock (E2AL-048). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new render components: denial
wedges ('deny'), eyes on ball and man ('vision'), passing lanes ('passLane'), backdoor corridors ('openLane'), the paint
('lane'), help spots ('glow'), screen markers, real routes from the play tracks, rings, pins (defensive calls come from the
play: learnMeta.calls), and the Learn items (chapter, point, name, caption, badge, verdict, summary).
Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (ONE Nathaniel take, _voice.py ->
e2al048.fit.words.json). No spoken chapter titles: each chapter card sits in a >= 2.4 s pause before the chapter's first
line. Plays: plays.py (learn/lib/denial.py on screenkit / offball / spacing / mankit / playkit + E2AL-022 top-lock plays).
  python3 learn/episodes/E2AL-048/_gen-e2al048.py --out /tmp/e2al48/props.json --meta /tmp/e2al48/meta.json \
      [--voice e2al048/mix.final.wav]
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
PL = {k.replace('e2al48-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
SCREENS = {k: (p.get('learnMeta') or {}).get('offScreens') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding defensive denial', 'Defensive body positioning', 'Understanding top lock', 'Top lock against pin-down screens',
            'Top lock against stagger screens', 'Protecting against backdoor cuts', 'Combining denial with help defense',
            'When to use aggressive denial', 'Common mistakes', 'Complete game situations']
FIRST = [1, 6, 12, 16, 21, 27, 33, 37, 42, 49]   # first script line of each chapter
NCH = len(CHAPTERS)
CARD = 2.35


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.6)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))        # panel (point list) on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
RIGHT = (-1.2, 7.3, 0.2, 9.4)                                 # the screen side (right of the basket line)
CAM_R = cam(RIGHT, pitch=38, yaw=8, safe=(0.05, 0.05, 0.13, 0.12))
CAM_RP = cam(RIGHT, pitch=38, yaw=8, safe=(0.38, 0.04, 0.13, 0.12))
CLOSE = (0.9, 6.4, 1.2, 7.4)                                  # the pindown screen itself
CAM_C = cam(CLOSE, pitch=32, yaw=14, safe=(0.06, 0.06, 0.14, 0.12))
CAM_CP = cam(CLOSE, pitch=32, yaw=14, safe=(0.38, 0.05, 0.14, 0.12))
BASE = (-4.8, 4.8, -0.1, 6.2)                                 # baseline screen
CAM_B = cam(BASE, pitch=40, yaw=0, safe=(0.05, 0.05, 0.13, 0.12))
CAM_BP = cam(BASE, pitch=40, yaw=0, safe=(0.38, 0.04, 0.13, 0.12))
TOPL = (-0.4, 7.0, 0.4, 9.2)                                  # top-lock / back screen side
CAM_T = cam(TOPL, pitch=40, yaw=10, safe=(0.05, 0.05, 0.13, 0.12))
CAM_TP = cam(TOPL, pitch=40, yaw=10, safe=(0.38, 0.04, 0.13, 0.12))
DCL = (-1.6, 7.2, 3.4, 9.6)                                   # wing denial close (passer, scorer, denier)
CAM_D = cam(DCL, pitch=36, yaw=10, safe=(0.06, 0.06, 0.14, 0.12))
CAM_DP = cam(DCL, pitch=36, yaw=10, safe=(0.38, 0.05, 0.14, 0.12))
CAM_DM = cam((-7.2, 1.6, 3.4, 9.6), pitch=36, yaw=-10, safe=(0.06, 0.06, 0.16, 0.12))   # mirrored wing denial (game 1)
BD = (-3.6, 7.3, 0.2, 9.4)                                     # backdoor: wing to the rim + the big's help
CAM_BD = cam(BD, pitch=40, yaw=6, safe=(0.05, 0.05, 0.13, 0.12))
CAM_BDP = cam(BD, pitch=40, yaw=6, safe=(0.38, 0.04, 0.13, 0.12))
CAM_GAME = {**CAM_MAIN, 'yaw': -14, 'pitch': 32, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
CAM_INTRO = {**CAM_MAIN, 'yaw': 22, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
path = lambda pts, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': 'O1', 't0': 0, 't1': 0, 'pts': [E(*q) for q in pts], 'color': color,
                                                      'dashed': dashed, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}


def scr(k, fr=None, to=None):
    """the screen marker on every screener of play k, from the moment he is set until he leaves (play times)"""
    return [{'type': 'screen', 'player': s['screener'], 'n': 1, 'flat': True, 'pfrom': s['t_set'], 'pto': s['t_off'] + 0.3}
            for s in SCREENS[k]]


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def calls(k, hold=1.3, skip=()):
    return [ppin(c['player'], c['text'], c['t'], c['t'] + hold, 'gold') for c in CALLS[k] if c['text'] not in skip]


# ---------------------------------------------------------------------------------------------------------- the edit
TOP, RW, BDH = (-0.45, 8.85), (5.25, 6.35), (1.25, 2.25)
TL_SLOT, T_LOW, S_T = (1.35, 8.35), (4.75, 2.35), (3.55, 4.45)
dny = lambda p, at, fr, to: {'type': 'deny', 'player': p, 'toward': E(*at), 'from': fr, 'to': to}
pdny = lambda p, at, pf, pt: {'type': 'deny', 'player': p, 'toward': E(*at), 'pfrom': pf, 'pto': pt}
vis = lambda p, m, fr, to: {'type': 'vision', 'player': p, 'man': m, 'from': fr, 'to': to}
plane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'from': fr, 'to': to}
olane = lambda anc, tgt, fr, to, color=RED: {'type': 'openLane', 'anchor': anc, 'target': E(*tgt), 'color': color, 'width': 1.1, 'tip': 0.5, 'gap': 0.4, 'draw': 0.6, 'from': fr, 'to': to}
paint = lambda fr, to, color=WHITE, op=0.16: {'type': 'lane', 'color': color, 'opacity': op, 'from': fr, 'to': to}
glow = lambda x, y, fr, to, r=1.3, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
blocked = lambda x, y, fr, to: {'type': 'blocked', 'at': E(x, y), 'color': RED, 'from': fr, 'to': to}
sep = lambda a, b, fr, to, color=GOLD: {'type': 'defSep', 'a': a, 'b': b, 'label': True, 'color': color, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
lock = lambda p, fr, to, color=GOLD: {'type': 'lockRing', 'player': p, 'color': color, 'size': 1.0, 'from': fr, 'to': to}
mx = lambda q: (-q[0], q[1])          # a coach point in a mirrored play


def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS, LAG = [], [], {}, {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr_=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]; speed capped at maxv (the play lags rather
        than speeds up; lag is reported); overlays may carry pfrom / pto (PLAY times)."""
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
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv(list(ov) + scr(play)), 'screen': conv(scr_), 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    def beg(k):
        if k in FIRST:
            return cut[f'ch{FIRST.index(k) + 1}']
        return r3(S(k) - 0.2)

    def end(k):
        return beg(k + 1)

    def lin(sid, k0, k1, play, p0, p1, cams, ov=(), scr_=(), maxv=1.0, t0=None, t1=None):
        a, b = (beg(k0) if t0 is None else t0), (end(k1) if t1 is None else t1)
        cs = cams if isinstance(cams, list) else [key(a, cams), key(b, push(cams, 0.97), 'linear')]
        return clip(sid, a, b, play, [(a, p0), (b, p1)], cs, list(ov), list(scr_), maxv)

    ALLM = lambda a, b: markers(a, b)
    md, ms_, mg, mb = M['deny'], M['stances'], M['gap'], M['bd']
    mt, mst = M['tl-pd'], M['stag']

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    gT = W(0, 'Take')
    clip('00-open', t0, t1, 'deny', [(t0, 0.3), (S(0) - 0.2, 1.2), (gT, md['vcut'] + 0.1), (t1, md['reverse_c'] + 0.05)],
         [key(0, CAM_INTRO), key(gT - 0.6, CAM_D), key(t1, push(CAM_D, 0.95), 'linear')],
         markers(S(0) - 0.6, t1) + [ring('X2', gT - 0.2, t1, GOLD, 1.0, True), dny('X2', TOP, gT - 0.1, t1)], maxv=0.8)
    item('intro', 0, S(0) - 0.4, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['DEFENSIVE DENIAL', 'AND TOP LOCK'],
         sub='Take away the catch. Take away the route.', code='E2AL-048')
    item('caption', gT - 0.1, t1, text='TAKE AWAY THE CATCH', sub='and you take away the scorer')

    # =========================================================================================== CH1 UNDERSTANDING DENIAL
    card(1, 'Deny the catch.')
    lin('01-goal', 1, 1, 'deny', 0.6, md['reverse'] - 0.2, CAM_D,
        markers(beg(1), end(1)) + [ring('O2', W(1, 'scorer') - 0.2, end(1), WHITE, 1.0), dny('X2', TOP, S(1), end(1))], maxv=0.6)
    item('caption', W(1, 'scorer') - 0.1, end(1), text='NO COMFORTABLE CATCH')
    a, b = beg(2), end(2)
    clip('01-standard', a, b, 'stances', [(a, 0.2), (b, ms_['gap'] - 0.3)], [key(a, CAM_RP), key(b, push(CAM_RP, 0.96), 'linear')],
         markers(a, b) + [ring('X2', S(2), b, GOLD, 1.0, True), vis('X2', 'O2', W(2, 'see') - 0.2, b)],
         [pin('X2', 'STANDARD · ONE STEP OFF', S(2), b, 'gold')], maxv=0.6)
    item('point', S(2) - 0.1, b + 0.1, side='left', heading='Three off-ball positions', items=[
        {'text': 'Standard', 'at': r3(S(2))}, {'text': 'Gap', 'at': r3(S(3))}, {'text': 'Aggressive denial', 'at': r3(S(4))}])
    a, b = beg(3), end(3)
    gp = r3(W(3, 'pass') - 0.2)
    clip('01-gap-pos', a, gp, 'stances', [(a, ms_['gap'] - 0.3), (gp, ms_['gap'] + 1.6)], [key(a, CAM_RP), key(gp, CAM_RP)],
         markers(a, gp) + [ring('X2', a, gp, GOLD, 1.0, True), glow(3.0, 5.85, W(3, 'gap') - 0.3, gp, 1.2)], [pin('X2', 'GAP · FURTHER OFF', a + 0.2, gp, 'gold')], maxv=0.7)
    clip('01-gap-play', gp, b, 'gap', [(gp, mg['entry'] - 0.3), (W(3, 'drive') - 0.1, mg['catch'] + 0.5), (b, mg['stopped'] + 0.4)], [key(gp, CAM_R), key(b, push(CAM_R, 0.96), 'linear')],
         markers(gp, b) + passes('gap', gp, b) + [ring('X2', gp, b, GOLD, 1.0)],
         [ppin('O2', 'CATCH: ALLOWED', mg['catch'] - 0.1, mg['drive']), ppin('X2', 'DRIVE: NO', mg['drive'] + 0.1, mg['stopped'] + 0.5)], maxv=0.9)
    a, b = beg(4), end(4)
    gc = r3(W(4, 'catch') - 0.2)
    clip('01-deny-pos', a, gc, 'stances', [(a, ms_['deny'] - 0.4), (gc, ms_['deny'] + 1.8)], [key(a, CAM_D), key(gc, push(CAM_D, 0.93), 'linear')],
         markers(a, gc) + [ring('X2', a, gc, GOLD, 1.0, True), dny('X2', TOP, W(4, 'hand') - 0.2, gc), plane('O1', 'O2', W(4, 'passing') - 0.2, gc, RED)],
         [pin('X2', 'HAND AND FOOT IN THE LANE', W(4, 'hand') - 0.2, gc, 'gold')], maxv=0.7)
    clip('01-deny-play', gc, b, 'deny', [(gc, md['vcut'] - 0.6), (b, md['denied'] + 0.3)], [key(gc, CAM_D), key(b, push(CAM_D, 0.96), 'linear')],
         markers(gc, b) + [dny('X2', TOP, gc, b), ring('O2', gc, b, RED, 1.0)], maxv=0.9)
    item('caption', gc, b, text='THE CATCH BECOMES HARD · OR IMPOSSIBLE')
    a, b = beg(5), end(5)
    clip('01-choose', a, b, 'stances', [(a, ms_['standard'] + 0.5), (b, ms_['standard'] + 0.5001)], [key(a, CAM_RP), key(b, push(CAM_RP, 0.97), 'linear')],
         markers(a, b) + [ring('O2', W(5, 'opponent') - 0.2, b, WHITE, 1.0, True)])
    item('point', S(5) - 0.1, b + 0.1, side='left', heading='Which one?', items=[
        {'text': 'The opponent', 'at': r3(W(5, 'opponent') - 0.1)}, {'text': 'Your team philosophy', 'at': r3(W(5, 'philosophy') - 0.2)}])

    # =========================================================================================== CH2 BODY POSITION
    card(2, 'See both. Stay legal.')
    a, b = beg(6), end(6)
    clip('02-see', a, b, 'deny', [(a, 0.0), (b, md['vcut'] - 0.5)], [key(a, CAM_D), key(b, push(CAM_D, 0.95), 'linear')],
         markers(a, b) + [vis('X2', 'O2', S(6), b), ring('X2', S(6), b, GOLD, 1.0)], maxv=0.5)
    item('caption', W(6, 'See'), b, text='SEE THE BALL AND YOUR MAN')
    a, b = beg(7), end(7)
    clip('02-hand', a, b, 'deny', [(a, md['vcut'] - 0.5), (b, md['vcut'] - 0.1)], [key(a, push(CAM_D, 0.92)), key(b, push(CAM_D, 0.86), 'linear')],
         markers(a, b) + [dny('X2', TOP, S(7), b), plane('O1', 'O2', W(7, 'passing') - 0.2, b, RED)], [pin('X2', 'THUMB DOWN · PALM TO THE BALL', W(7, 'thumb') - 0.2, b, 'gold')], maxv=0.4)
    item('badge', S(7) - 0.1, b, text='SLOW MOTION')
    a, b = beg(8), end(8)
    clip('02-legal', a, b, 'deny', [(a, md['vcut'] - 0.1), (b, md['denied'])], [key(a, CAM_D), key(b, push(CAM_D, 0.95), 'linear')],
         markers(a, b) + [ring('X2', S(8), b, GOLD, 1.0)], maxv=0.6)
    item('point', S(8) - 0.1, b + 0.1, side='left', heading='Stay legal', items=[
        {'text': 'Hands never hold', 'at': r3(W(8, 'hands') - 0.1)}, {'text': 'Body never pushes', 'at': r3(W(8, 'body') - 0.1)}])
    a, b = beg(9), end(9)
    clip('02-arm', a, b, 'deny', [(a, md['denied']), (b, md['denied'] + 0.0001)], [key(a, push(CAM_D, 0.9)), key(b, push(CAM_D, 0.86), 'linear')],
         markers(a, b) + [sep('X2', 'O2', S(9), b)], [pin('X2', 'ONE ARM AWAY', S(9), b, 'gold')])
    item('badge', S(9) - 0.1, b, text='FREEZE')
    item('caption', W(9, 'Close'), b, text='CLOSE TO TOUCH THE PASS · FAR TO REACT TO THE CUT')
    a, b = beg(10), end(10)
    clip('02-feet', a, b, 'deny', [(a, md['start'] + 1.2), (b, md['denied'] + 0.2)], [key(a, CAM_D), key(b, push(CAM_D, 0.95), 'linear')],
         markers(a, b) + [route('X2', 1.2, md['denied'] + 0.2, S(10), b, GOLD), route('O2', 1.2, md['denied'] + 0.2, S(10), b, WHITE, True)], maxv=0.5)
    item('badge', S(10) - 0.1, b, text='SLOW MOTION')
    item('caption', S(10), W(10, 'React') - 0.1, text='QUICK STEPS · NEVER CROSS YOUR FEET')
    item('caption', W(10, 'React'), b, text='REACT TO HIS FIRST STEP, NOT HIS FAKE')
    a, b = beg(11), end(11)
    ml8 = M['bd-late']
    clip('02-risk', a, b, 'bd-late', [(a, 0.4), (W(11, 'One') - 0.1, ml8['backdoor'] + 0.1), (b, ml8['layup'] + 0.1)], [key(a, CAM_BD), key(b, push(CAM_BD, 0.96), 'linear')],
         markers(a, b) + passes('bd-late', a, b, GOLD) + [ring('X2', S(11), W(11, 'cut') - 0.2, RED, 1.0), olane('X2', BDH, W(11, 'cut') - 0.3, b),
                                                         route('O2', ml8['backdoor'], ml8['layup'], W(11, 'One') - 0.2, b, RED, True)],
         [pin('X2', 'STARES AT THE LANE', S(11) + 0.3, W(11, 'One') - 0.2, 'red')], maxv=1.05)
    item('caption', W(11, 'cut') - 0.1, b, text='ONE HARD CUT · HE IS BEHIND YOU', tone='red')

    # =========================================================================================== CH3 UNDERSTANDING TOP LOCK
    card(3, 'Above your man.')
    a, b = beg(12), end(12)
    clip('03-what', a, b, 'tl-pd', [(a, 0.0), (W(12, 'above') - 0.2, mt['lock'] - 0.2), (b, mt['lock'] + 0.3)],
         [key(a, CAM_T), key(b, push(CAM_T, 0.92), 'linear')],
         markers(a, b) + calls('tl-pd', 1.4, skip=('BACKDOOR!',)) + [lock('X2', W(12, 'above') - 0.2, b)],
         [pin('X2', 'NOT IN THE LANE', W(12, 'not') - 0.2, W(12, 'above') - 0.3, 'white'), pin('X2', 'HIGH SIDE', W(12, 'above') - 0.2, b, 'gold')], maxv=0.5)
    a, b = beg(13), end(13)
    clip('03-between', a, b, 'tl-pd', [(a, mt['set'] - 0.1), (b, mt['set'] + 0.0001)], [key(a, push(CAM_T, 0.92)), key(b, push(CAM_T, 0.88), 'linear')],
         markers(a, b) + scr('tl-pd') + [lock('X2', a, b), dny('X2', S_T, S(13), b)],
         [pin('X2', 'BETWEEN HIM AND THE SCREEN', S(13), b, 'gold')])
    item('badge', S(13) - 0.1, b, text='FREEZE')
    a, b = beg(14), end(14)
    clip('03-gone', a, b, 'tl-pd', [(a, mt['set']), (b, mt['backdoor'] - 0.02)], [key(a, CAM_T), key(b, push(CAM_T, 0.96), 'linear')],
         markers(a, b) + [lock('X2', a, b), blocked(5.0, 6.1, W(14, 'gone') - 0.3, b)], maxv=0.4)
    item('caption', S(14), b, text='NO ROUTE TO THE PERIMETER')
    a, b = beg(15), end(15)
    clip('03-compare', a, b, 'stances', [(a, ms_['deny'] + 1.5), (b, ms_['deny'] + 1.5001)], [key(a, CAM_RP), key(b, CAM_RP)],
         markers(a, b) + [dny('X2', TOP, a, b), plane('O1', 'O2', a, b, RED)])
    item('table', a + 0.05, b + 0.2, heading='DENIAL VS TOP LOCK', cols=[{'text': 'DENIAL', 'at': r3(S(15) - 0.1)}, {'text': 'TOP LOCK', 'at': r3(W(15, 'Top') - 0.1)}],
         rows=[{'label': 'Takes away', 'at': r3(S(15)), 'cells': ['A pass', 'A route']},
               {'label': 'Where', 'at': r3(W(15, 'Top') - 0.05), 'cells': ['In the passing lane', 'Above his man']}])

    # =========================================================================================== CH4 TOP LOCK VS PIN-DOWN
    card(4, 'Example 1 · the pin-down')
    a, b = beg(16), end(16)
    clip('04-set', a, b, 'tl-pd', [(a, 0.0), (b, mt['lock'] - 0.3)], CAM_TP and [key(a, CAM_TP), key(b, CAM_T)], markers(a, b) + scr('tl-pd'), maxv=0.5)
    item('name', S(16) - 0.2, b, text='EXAMPLE 1', sub='A pin-down for a dangerous shooter', kicker='RESPONSE: TOP LOCK')
    a, b = beg(17), end(17)
    clip('04-lock', a, b, 'tl-pd', [(a, mt['lock'] - 0.3), (b, mt['set'] + 0.2)], [key(a, CAM_T), key(b, push(CAM_T, 0.92), 'linear')],
         markers(a, b) + calls('tl-pd', 1.4, skip=('BACKDOOR!',)) + [lock('X2', W(17, 'jumps') - 0.2, b), ring('O4', S(17), W(17, 'jumps'), WHITE, 1.0)],
         [pin('X2', 'BEFORE THE SCREEN ARRIVES', W(17, 'before') - 0.3, b, 'gold')], maxv=0.5)
    item('badge', S(17) - 0.1, b, text='SLOW MOTION')
    a, b = beg(18), end(18)
    clip('04-only', a, b, 'tl-pd', [(a, mt['set'] + 0.2), (W(18, 'only'), mt['backdoor'] - 0.05), (b, mt['backdoor'] + 0.35)], [key(a, CAM_T), key(b, CAM_T)],
         markers(a, b) + [lock('X2', a, W(18, 'only')), blocked(5.0, 6.1, S(18), W(18, 'only')), route('O2', mt['backdoor'], mt['help'] + 0.6, W(18, 'backdoor') - 0.2, b, RED, True)], maxv=0.5)
    item('caption', S(18), W(18, 'only') - 0.1, text='HE CANNOT COME UP')
    item('caption', W(18, 'only'), b, text='HIS ONLY ANSWER: THE BACKDOOR', tone='red')
    a, b = beg(19), end(19)
    clip('04-help', a, b, 'tl-pd', [(a, mt['backdoor'] + 0.35), (b, mt['help'] + 0.6)], [key(a, CAM_T), key(b, push(CAM_T, 0.94), 'linear')],
         markers(a, b) + calls('tl-pd', 1.4, skip=('TOP!',)) + [ring('X4', S(19), b, GOLD, 1.0, True), glow(1.4, 2.6, W(19, 'home') - 0.2, b, 1.1)],
         [pin('X4', 'STAYS HOME', W(19, 'home') - 0.2, W(19, 'calls') - 0.1, 'gold')], maxv=0.35)
    item('badge', S(19) - 0.1, b, text='SLOW MOTION')
    a, b = beg(20), end(20)
    clip('04-recover', a, b, 'tl-pd', [(a, mt['help'] + 0.6), (b, DUR['tl-pd'] - 0.3)], [key(a, CAM_T), key(b, push(CAM_T, 0.96), 'linear')],
         markers(a, b) + [route('X2', mt['backdoor'], mt['recover'] + 1.5, W(20, 'turns') - 0.3, b, GOLD), ring('X4', a, W(20, 'nothing'), GOLD, 1.0)],
         [pin('O2', 'NOTHING', W(20, 'nothing') - 0.2, W(20, 'turns') - 0.3, 'white'), pin('X2', 'TURNS · RECOVERS', W(20, 'turns') - 0.2, b, 'gold')], maxv=0.7)
    item('caption', S(20), W(20, 'nothing') + 0.3, text='THE LANE IS CLOSED')

    # =========================================================================================== CH5 TOP LOCK VS STAGGER
    card(5, 'Example 2 · the stagger')
    S1, S2 = (1.93, 3.09), (3.22, 4.50)
    a, b = beg(21), end(21)
    clip('05-set', a, b, 'stag', [(a, 0.0), (b, mst['stagger2'] + 0.1)], [key(a, CAM_RP), key(b, CAM_R)], markers(a, b), maxv=0.6)
    item('name', S(21) - 0.2, b, text='EXAMPLE 2', sub='Two screens for the same shooter', kicker='RESPONSE: TOP LOCK')
    a, b = beg(22), end(22)
    clip('05-lock', a, b, 'stag', [(a, mst['lock'] - 0.4), (b, mst['stagger1'] + 0.1)], [key(a, push(CAM_R, 0.9)), key(b, push(CAM_R, 0.86), 'linear')],
         markers(a, b) + [lock('X2', W(22, 'locks') - 0.2, b), dny('X2', S1, W(22, 'top') - 0.2, b), {'type': 'pin', 'player': 'X2', 'text': 'TOP! TOP!', 'tone': 'gold', 'size': 30,
                                                                                                           'from': W(22, 'Top') - 0.15, 'to': b}],
         [pin('X2', 'TOP SIDE OF SCREEN 1', W(22, 'locks') - 0.2, W(22, 'Top') - 0.2, 'gold')], maxv=0.5)
    item('badge', S(22) - 0.1, b, text='SLOW MOTION')
    a, b = beg(23), end(23)
    clip('05-low', a, b, 'stag', [(a, mst['stagger1'] + 0.1), (b, mst['curl'])], [key(a, CAM_R), key(b, push(CAM_R, 0.95), 'linear')],
         markers(a, b) + [ring('X5', S(23), b, GOLD, 1.0, True), ring('X4', W(23, 'high') - 0.2, b, WHITE, 1.0, True)],
         [pin('X5', 'STAYS LOW · THE CURL', S(23), b, 'gold'), pin('X4', 'READY TO SHOW', W(23, 'high') - 0.2, b, 'white')], maxv=0.4)
    a, b = beg(24), end(24)
    clip('05-sink', a, b, 'stag', [(a, mst['curl']), (b, mst['curl'] + 0.0001)], [key(a, CAM_MAIN), key(b, push(CAM_MAIN, 0.97), 'linear')],
         markers(a, b) + [paint(S(24), b), ring('X3', S(24), b, GOLD, 1.0, True)], [pin('X3', 'SINKS', S(24), b, 'gold')])
    item('badge', S(24) - 0.1, b, text='FREEZE')
    a, b = beg(25), end(25)
    clip('05-counters', a, b, 'stag', [(a, mst['curl']), (b, mst['curl'] + 0.0001)], [key(a, CAM_RP), key(b, CAM_RP)],
         markers(a, b) + [path([(0.75, 1.8), (0.4, 2.9), (-0.4, 3.7)], W(25, 'curl') - 0.2, b, WHITE, True), ring('X5', W(25, 'curl') - 0.1, b, GOLD, 1.0),
                          path([(0.75, 1.8), (0.1, 1.2), (-0.9, 1.3)], W(25, 'backdoor') - 0.2, b, RED, True),
                          path([(1.93, 3.09), (1.0, 2.2)], W(25, 'slip') - 0.2, b, WHITE, True)])
    item('point', S(25) - 0.1, b + 0.1, side='left', heading='The counters', items=[
        {'text': 'Curl → the low defender', 'at': r3(W(25, 'curl') - 0.1)}, {'text': 'Backdoor → help at the rim', 'at': r3(W(25, 'backdoor') - 0.1)},
        {'text': "Slip → the screener's defender", 'at': r3(W(25, 'slip') - 0.1)}, {'text': 'Each one meets a helper', 'at': r3(W(25, 'Each') - 0.1), 'tone': 'white'}])
    a, b = beg(26), end(26)
    clip('05-curl', a, b, 'stag', [(a, mst['curl'] - 0.1), (W(26, 'waiting'), mst['met'] + 0.1), (b, mst['catch'] + 0.6)], [key(a, CAM_R), key(W(26, 'offense') - 0.3, CAM_MAIN), key(b, CAM_MAIN)],
         markers(a, b) + passes('stag', a, b) + [route('O2', mst['curl'], mst['catch'], S(26), b, WHITE, True), ring('X5', W(26, 'low') - 0.2, W(26, 'offense'), GOLD, 1.0, True)],
         [pin('X5', 'WAITING', W(26, 'low') - 0.2, W(26, 'offense') - 0.2, 'gold'), ppin('O2', 'RESET · FAR OUT', mst['reset'] + 1.0, mst['catch'] + 0.6, 'white')], maxv=0.8)

    # =========================================================================================== CH6 BACKDOOR
    card(6, 'The one weakness.')
    a, b = beg(27), end(27)
    clip('06-weak', a, b, 'bd', [(a, 0.0), (b, mb['backdoor'] + 0.35)], [key(a, CAM_BDP), key(b, CAM_BD)],
         markers(a, b) + [dny('X2', TOP, a, W(27, 'backdoor') - 0.2), olane('X2', BDH, W(27, 'backdoor') - 0.2, b)], maxv=0.6)
    item('caption', W(27, 'weakness'), b, text='THE WEAKNESS: THE BACKDOOR CUT', tone='red')
    a, b = beg(28), end(28)
    clip('06-hips', a, b, 'bd', [(a, mb['hips'] - 0.9), (W(28, 'hips') - 0.1, mb['hips'] - 0.1), (W(28, 'going') + 0.2, mb['backdoor'] + 0.15), (b, mb['backdoor'] + 0.25)],
         [key(a, push(CAM_BD, 0.92)), key(b, push(CAM_BD, 0.86), 'linear')],
         markers(a, b) + [ring('O2', W(28, 'hips') - 0.2, b, RED, 1.0, True)], [pin('O2', 'HIPS TURN TO THE RIM', W(28, 'hips') - 0.2, b, 'red')], maxv=0.5)
    item('badge', S(28) - 0.1, b, text='SLOW MOTION')
    item('caption', S(28), W(28, 'hips') - 0.1, text='RECOGNIZE IT EARLY')
    a, b = beg(29), end(29)
    clip('06-help', a, b, 'bd', [(a, mb['backdoor'] + 0.25), (b, mb['help'] + 0.9)], [key(a, CAM_BD), key(b, push(CAM_BD, 0.94), 'linear')],
         markers(a, b) + calls('bd', 1.6) + [ring('X5', S(29), b, GOLD, 1.0, True), ring('X3', W(29, 'weak') - 0.2, W(29, 'big') - 0.1, WHITE, 1.0),
                                             glow(BDH[0], BDH[1], W(29, 'big') - 0.2, b, 1.1)],
         [pin('X5', 'THE BIG AT THE RIM', W(29, 'big') - 0.2, W(29, 'Call') - 0.1, 'gold')], maxv=0.4)
    item('badge', S(29) - 0.1, b, text='SLOW MOTION')
    a, b = beg(30), end(30)
    clip('06-passer', a, b, 'bd', [(a, mb['help'] + 0.9), (b, mb['help'] + 0.9001)], [key(a, CAM_BD), key(b, push(CAM_BD, 0.96), 'linear')],
         markers(a, b) + [ring('O1', S(30), b, WHITE, 1.0, True), plane('O1', 'O2', W(30, 'lob') - 0.2, b, RED), blocked(1.9, 2.9, W(30, 'windows') - 0.2, b)])
    item('badge', S(30) - 0.1, b, text='FREEZE')
    item('point', S(30) - 0.1, b + 0.1, side='left', heading='Watch the passer', items=[
        {'text': 'The lob', 'at': r3(W(30, 'lob') - 0.1)}, {'text': 'The bounce pass', 'at': r3(W(30, 'bounce') - 0.1)},
        {'text': 'Close both windows', 'at': r3(W(30, 'close') - 0.3), 'tone': 'white'}])
    a, b = beg(31), end(31)
    clip('06-recover', a, b, 'bd', [(a, mb['help'] + 0.9), (b, mb['clear'] + 1.5)], [key(a, CAM_BD), key(b, push(CAM_BD, 0.96), 'linear')],
         markers(a, b) + [route('X2', mb['backdoor'], mb['clear'] + 1.5, S(31), b, GOLD), route('O2', mb['backdoor'], mb['clear'] + 1.5, S(31), b, WHITE, True)],
         [pin('X2', 'TURNS · SPRINTS · RECOVERS', W(31, 'turns') - 0.2, b, 'gold')], maxv=0.8)
    a, b = beg(32), end(32)
    mnh = M['tl-nohelp']
    clip('06-nohelp', a, b, 'tl-nohelp', [(a, mnh['backdoor'] - 0.3), (b, mnh['layup_in'] + 0.3)], [key(a, CAM_T), key(b, push(CAM_T, 0.96), 'linear')],
         markers(a, b) + passes('tl-nohelp', a, b, GOLD) + [ring('O2', a, b, RED, 1.0, True), olane('X2', (0.4, 1.6), a + 0.2, b)], maxv=1.0)
    item('caption', S(32), b, text='TOP LOCK WITHOUT TEAM DEFENSE = A LAYUP', tone='red')

    # =========================================================================================== CH7 DENIAL + HELP
    card(7, 'One denies. Four adjust.')
    a, b = beg(33), end(33)
    clip('07-four', a, b, 'deny', [(a, 0.3), (b, md['vcut'] - 0.2)], [key(a, CAM_MAIN), key(b, push(CAM_MAIN, 0.97), 'linear')],
         markers(a, b) + [dny('X2', TOP, a, b), ring('X3', W(33, 'four') - 0.2, b, WHITE, 0.95), ring('X4', W(33, 'four') - 0.1, b, WHITE, 0.95),
                          ring('X5', W(33, 'four'), b, WHITE, 0.95), ring('X1', W(33, 'four') + 0.1, b, WHITE, 0.95)], maxv=0.6)
    a, b = beg(34), end(34)
    clip('07-sink', a, b, 'deny', [(a, md['vcut'] - 0.2), (b, md['vcut'] + 0.6)], [key(a, CAM_MAIN), key(b, push(CAM_MAIN, 0.96), 'linear')],
         markers(a, b) + [dny('X2', TOP, a, b), paint(W(34, 'paint') - 0.3, b), glow(-1.6, 2.5, W(34, 'big') - 0.2, b, 1.2),
                          ring('X3', S(34), b, GOLD, 0.95), ring('X4', S(34), b, GOLD, 0.95)],
         [pin('X5', 'PROTECTS THE RIM', W(34, 'big') - 0.2, b, 'gold'), pin('X3', 'GAP', W(34, 'gaps') - 0.2, W(34, 'big') - 0.3, 'white')], maxv=0.5)
    a, b = beg(35), end(35)
    clip('07-crowd', a, b, 'deny', [(a, md['vcut'] + 0.6), (b, md['denied'] + 0.2)], [key(a, CAM_MAIN), key(b, push(CAM_MAIN, 0.95), 'linear')],
         markers(a, b) + [ring('X2', S(35), b, GOLD, 1.0, True), band(['X3', 'X5', 'X4'], W(35, 'crowd') - 0.4, b, WHITE, 0.2)],
         [pin('X2', 'ONE IN FRONT', W(35, 'one') - 0.2, b, 'gold')], maxv=0.5)
    a, b = beg(36), end(36)
    clip('07-first', a, b, 'deny', [(a, md['denied'] + 0.2), (b, md['reverse_c'] + 0.8)], [key(a, CAM_MAIN), key(b, push(CAM_MAIN, 0.96), 'linear')],
         markers(a, b) + passes('deny', a, b) + [paint(a, b, GOLD, 0.14)], maxv=0.7)
    item('caption', S(36), W(36, 'Then') - 0.1, text='1 · BASKET FIRST')
    item('caption', W(36, 'Then'), b, text='2 · THEN THE DANGEROUS SCORER')

    # =========================================================================================== CH8 WHEN TO DENY
    card(8, 'Choose who you deny.')
    a, b = beg(37), end(39)
    mg1 = M['g1']
    clip('08-when', a, b, 'g1', [(a, mg1['vcut'] - 1.0), (b, mg1['denied2'])], [key(a, CAM_PANEL), key(b, push(CAM_PANEL, 0.97), 'linear')],
         markers(a, b) + [ring('X2', a, b, GOLD, 1.0)], maxv=0.6)
    item('point', S(37) - 0.1, b + 0.1, side='left', heading='Deny when', items=[
        {'text': 'An elite perimeter shooter', 'at': r3(W(37, 'elite') - 0.1)}, {'text': 'A scorer who needs the ball', 'at': r3(W(38, 'dangerous') - 0.1)},
        {'text': 'A predictable entry', 'at': r3(W(39, 'predictable') - 0.1)}, {'text': 'Late in the clock', 'at': r3(W(39, 'late') - 0.1)}])
    a, b = beg(40), end(40)
    clip('08-gap', a, b, 'gap', [(a, 0.0), (b, mg['stopped'] + 0.5)], [key(a, CAM_R), key(b, push(CAM_R, 0.96), 'linear')],
         markers(a, b) + passes('gap', a, b) + [ring('X2', S(40), b, GOLD, 1.0), glow(3.0, 5.85, S(40), W(40, 'Help'), 1.2)],
         [pin('X2', 'GAP · HELP · SOLID', W(40, 'gap') - 0.2, b, 'gold')], maxv=0.9)
    item('caption', S(40), b, text='LESS DANGEROUS PLAYER → PLAY THE GAP')
    a, b = beg(41), end(41)
    mo = M['overdeny']
    clip('08-all', a, b, 'overdeny', [(a, max(mo['drive'] - 0.4, mo['layup_in'] + 0.2 - (b - a))), (b, mo['layup_in'] + 0.2)], [key(a, CAM_MAIN), key(b, push(CAM_MAIN, 0.96), 'linear')],
         markers(a, b) + [ring('X3', a, b, RED, 1.0), ring('X2', a, W(41, 'rim') - 0.2, RED, 1.0), olane('X1', (-0.4, 1.7), W(41, 'rim') - 0.3, b)], maxv=1.0)
    item('caption', S(41) + 0.05, b, text='DENY ALL → OPEN RIM', tone='red')   # V2 SYS-7/SYS-3: shorter, from the phrase start

    # =========================================================================================== CH9 COMMON MISTAKES
    card(9, 'Mistake → the right way')
    mbw, mf, mnc, mbo = M['ballwatch'], M['foul'], M['nocomm'], M['bd-bigout']
    #     line corr    bad play     kt (bad play t at the correction)  label                       good       pg (good t)   fix text                               rings        cam
    MI = [(42, 'See', 'ballwatch', mbw['layup_in'] + 0.2, 'LOSING THE BALL', 'stances', 0.6, 'SEE BOTH · BALL AND MAN', ['X2', 'X2'], CAM_MAIN, CAM_RP),
          (43, 'Stay', 'bd-late', ml8['layup_in'] + 0.2, 'OVERPLAYING THE LANE', 'deny', md['vcut'] - 0.3, 'STAY ONE ARM AWAY', ['X2', 'X2'], CAM_BD, CAM_D),
          (44, 'Move', 'foul', mf['foul'] + 1.0, 'ILLEGAL CONTACT · FOUL', 'deny', md['vcut'] + 0.1, 'MOVE YOUR FEET, NOT YOUR HANDS', ['X2', 'X2'], CAM_D, CAM_D),
          (45, 'Keep', 'tl-nohelp', mnh['layup_in'] + 0.2, 'AN UNCONTESTED BACKDOOR', 'tl-pd', mt['backdoor'] - 0.1, 'KEEP THE HELP HOME', ['O2', 'X4'], CAM_T, CAM_T),
          (46, 'Talk', 'nocomm', mnc['shot'] + 0.5, 'NO COMMUNICATION', 'tl-pd', 0.35, 'TALK EARLY · CALL IT', ['X2', 'X2'], CAM_R, CAM_T),
          (47, 'Play', 'overdeny', mo['layup_in'] + 0.2, 'DENYING THE WRONG PLAYER', 'gap', 0.4, 'PLAY THE GAP', ['X3', 'X2'], CAM_MAIN, CAM_R),
          (48, 'Protect', 'bd-bigout', mbo['layup_in'] + 0.2, 'POOR INTERIOR HELP', 'bd', mb['backdoor'] - 0.1, 'PROTECT THE BASKET FIRST', ['X5', 'X5'], CAM_BD, CAM_BD)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm, cg) in enumerate(MI):
        a = beg(k)
        b = end(k)
        gc = r3(W(k, cw) - 0.2)
        pb = max(0.0, kt - (gc - a) * 0.95)
        ovb = markers(a, gc) + passes(bad, a, gc, GOLD) + [ring(rg[0], S(k), gc, RED, 1.0)]
        if bad == 'foul':
            ovb += [blocked(5.1, 5.9, W(k, 'Foul') - 0.2, gc)]
        if bad in ('bd-late', 'tl-nohelp', 'bd-bigout'):
            ovb += [olane('X2', BDH if bad != 'tl-nohelp' else (0.4, 1.6), S(k) + 0.6, gc)]
        if bad == 'ballwatch':
            ovb += [vis('X2', 'O2', S(k), gc)]
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, pb), (gc, kt)], [key(a, cm), key(gc, cm)], ovb)
        gb = min(DUR[good], pg + (b - gc) * 0.6)
        ovg = markers(gc, b) + passes(good, gc, b) + [ring(rg[1], gc + 0.1, b, GOLD, 1.0)]
        if good == 'stances':
            ovg += [vis('X2', 'O2', gc, b)]
        if good == 'deny':
            ovg += [sep('X2', 'O2', gc + 0.2, b)] if i == 1 else [dny('X2', TOP, gc, b)]
        if good == 'tl-pd':
            ovg += calls('tl-pd', 1.4) + ([lock('X2', gc, b)] if i == 4 else [glow(1.4, 2.6, gc, b, 1.1)])
        if good == 'bd':
            ovg += calls('bd', 1.4) + [paint(gc, b, GOLD, 0.14)]
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cg), key(b, push(cg, 0.97), 'linear')], ovg, maxv=0.7)
        item('verdict', a + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        # V2 SYS-3: drive mistakes. #6: the bottom strip would cover the drive for its first half-second, so it starts later.
        # #1: the drive runs under the bottom strip, so the caption goes to the top and ends before the layup reaches it.
        if i == 0:
            item('caption', a + 0.35, gc - 0.8, text=txt, tone='red', pos='top')
        else:
            item('caption', a + (0.8 if i == 5 else 0.35), gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    card(10, 'Three possessions')
    # possession 1: game speed, then the analysis
    a, b = beg(49), end(50)
    ga = r3(W(50, 'clock') + 0.6)
    clip('10-p1', a, ga, 'g1', [(a, 1.0), (ga, min(DUR['g1'] - 0.2, 1.0 + (ga - a)))], [key(a, CAM_GAME), key(ga, push(CAM_GAME, 0.97), 'linear')],
         markers(a, ga) + passes('g1', a, ga), maxv=1.0)
    item('name', S(49) - 0.2, S(49) + 3.0, text='POSSESSION 1', sub='Aggressive denial on the entry', kicker='GAME SPEED')
    item('badge', S(49) + 3.1, ga, text='GAME SPEED')
    clip('10-p1-a', ga, b, 'g1', [(ga, mg1['denied2'] - 0.1), (b, mg1['denied2'] + 0.0001)], [key(ga, CAM_DM), key(b, push(CAM_DM, 0.96), 'linear')],
         markers(ga, b) + [ring('X2', ga, b, GOLD, 1.0, True), dny('X2', mx(TOP), ga, b), plane('O1', 'O2', ga, b, RED), vis('X2', 'O2', ga, b)])
    item('badge', ga, b, text='REPLAY · FREEZE')
    item('caption', ga + 0.1, b, text='HAND IN THE LANE · SEES BOTH · NO EASY CATCH')
    # possession 2
    mg2 = M['g2']
    a, b = beg(51), end(52)
    ga = r3(W(52, 'action') - 0.3)
    clip('10-p2', a, ga, 'g2', [(a, 0.0), (ga, min(DUR['g2'] - 0.3, ga - a))], [key(a, CAM_GAME), key(ga, push(CAM_GAME, 0.97), 'linear')],
         markers(a, ga) + passes('g2', a, ga), maxv=1.0)
    item('name', S(51) - 0.2, S(51) + 2.6, text='POSSESSION 2', sub='Top lock against the stagger', kicker='GAME SPEED')
    item('badge', S(51) + 2.7, ga, text='GAME SPEED')
    clip('10-p2-a', ga, b, 'g2', [(ga, max(mg2['lock'] + 0.4, mg2['shot'] + 0.45 - (b - ga))), (b, mg2['shot'] + 0.45)],
         [key(ga, push(CAM_GAME, 0.92)), key(b, CAM_GAME)],
         markers(ga, b) + [lock('X2', ga, W(52, 'late') - 0.3), ring('X5', W(52, 'late') - 0.4, b, GOLD, 1.0), ring('O2', W(52, 'late'), b, WHITE, 1.0)],
         [ppin('O2', 'CONTESTED', mg2['shot'] - 0.3, mg2['shot'] + 0.6, 'white')], maxv=1.0)
    item('badge', ga, b, text='REPLAY')
    item('caption', ga + 0.1, W(52, 'late') - 0.2, text='NO ROUTE')   # V2 SYS-7 (was 'NO ROUTE · THE STAGGER IS DEAD', 1.3 s)
    item('caption', W(52, 'late') - 0.1, b, text='LATE CLOCK · CONTESTED SHOT')
    # possession 3: the wrong way, then the right way
    mgb, mg3 = M['g3-bad'], M['g3']
    a = beg(53)
    ga = r3(S(54) - 0.2)
    clip('10-p3-bad', a, ga, 'g3-bad', [(a, 0.6), (ga, min(DUR['g3-bad'], 0.6 + (ga - a)))], [key(a, CAM_GAME), key(ga, CAM_GAME)],
         markers(a, ga) + passes('g3-bad', a, ga, GOLD), maxv=1.0)
    item('name', S(53) - 0.2, S(53) + 2.8, text='POSSESSION 3', sub='The offense attacks the top lock', kicker='GAME SPEED')
    b = end(54)
    clip('10-p3-bad-a', ga, b, 'g3-bad', [(ga, mgb['backdoor'] - 0.2), (W(54, 'late') + 0.2, mgb['help'] + 0.2), (b, mgb['layup_in'] + 0.2)],
         [key(ga, push(CAM_GAME, 0.9)), key(b, push(CAM_GAME, 0.88), 'linear')],
         markers(ga, b) + passes('g3-bad', ga, b, GOLD) + [ring('X5', W(54, 'help') - 0.2, b, RED, 1.0, True), olane('X2', mx(BDH), W(54, 'help') - 0.2, b)],
         [pin('X5', 'LATE', W(54, 'late') - 0.2, b, 'red')], maxv=0.6)
    item('verdict', S(54) - 0.18, b, kind='mistake', label='THE WRONG WAY', hold=1.4)
    a, b = beg(55), end(55)
    gr = r3(W(55, 'everyone') + 0.9)
    clip('10-p3', a, gr, 'g3', [(a, 1.4), (gr, min(DUR['g3'], 1.4 + (gr - a)))], [key(a, CAM_GAME), key(gr, CAM_GAME)],
         markers(a, gr) + calls('g3', 1.4), maxv=1.0)
    item('verdict', S(55) - 0.18, gr, kind='correct', label='THE RIGHT WAY', hold=1.4)
    clip('10-p3-a', gr, b, 'g3', [(gr, mg3['help'] + 0.3), (b, mg3['steal'] + 0.1)], [key(gr, push(CAM_GAME, 0.9)), key(b, push(CAM_GAME, 0.88), 'linear')],
         markers(gr, b) + [ring('X5', gr, b, GOLD, 1.0, True), glow(*mx(BDH), gr, b, 1.1), route('X2', mg3['backdoor'], mg3['steal'] + 0.5, gr, b, GOLD)],
         [ppin('X5', 'STEPS IN · DEFLECTS', mg3['help'] + 0.3, mg3['steal'] + 0.2, 'gold')], maxv=0.5)
    item('badge', gr, b, text='REPLAY · SLOW MOTION')

    # =========================================================================================== SUMMARY + END
    cut['summary'] = beg(56)
    cut['outro'] = r3(W(57, 'More') - 0.4)
    t0, t1 = cut['summary'], cut['outro']
    clip('11-summary', t0, t1, 'tl-pd', [(t0, mt['lock']), (t1, mt['set'] + 0.4)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')],
         markers(t0, t1) + [lock('X2', t0, t1)], maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'DENY THE CATCH', 'at': r3(W(56, 'Deny') - 0.1)}, {'text': 'LOCK THE ROUTE', 'at': r3(W(56, 'Lock') - 0.1)},
        {'text': 'PROTECT THE BACKDOOR', 'at': r3(W(56, 'Protect') - 0.1)}, {'text': 'TOGETHER', 'at': r3(W(56, 'together') - 0.1)}])
    clip('12-end', t1, END, 'tl-pd', [(t1, mt['set'] + 0.4), (END, mt['set'] + 0.4001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    gS = S(0)
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['summary']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', gS + 0.4, cut['outro'])
    item('progress', gS, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA, as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its
    # 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-048-defensive-denial-top-lock', 'title': 'E2A LEARN 048 - Defensive Denial and Top Lock', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'D': CAM_D, 'BD': CAM_BD, 'T': CAM_T, 'R': CAM_R, 'GAME': CAM_GAME, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al048.fit.words.json'))
    ap.add_argument('--voice', default='e2al048/voice.wav')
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
