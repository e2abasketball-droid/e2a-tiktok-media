#!/usr/bin/env python3
"""E2A LEARN 022 - Defending Off-Ball Screens (E2AL-022). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new render components: the
screen marker ('screen'), real defender routes ('route' from the play tracks), rings, pins (defensive calls come from
the play: learnMeta.calls), cover links, open spaces, and the Learn items (chapter, point, name, caption, badge,
verdict, table, summary).

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (ONE Nathaniel take,
_voice.py -> e2al022.fit.words.json, pauses.json). No spoken chapter titles: each chapter card sits in a >= 2.4 s
pause before the chapter's first line.

Plays: plays.py (learn/lib/screenkit.py: physical defender routes around legal screens, curvature-limited cuts),
validated by validate_man.py, test-play.mts, ball_contact / ballgrip / ballhandling / spacing audits.

  python3 learn/episodes/E2AL-022/_gen-e2al022.py --out /tmp/e2al22/props.json --meta /tmp/e2al22/meta.json \
      [--voice e2al022/mix.final.wav]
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
PL = {k.replace('e2al22-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
SCREENS = {k: (p.get('learnMeta') or {}).get('offScreens') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Recognizing off-ball screens', 'Positioning before the screen', 'Chasing the shooter',
            'Going under the screen', 'Switching', 'Top-locking', 'Defending curl cuts', 'Defending fade cuts',
            'Defending stagger screens', 'Help and recovery', 'Common mistakes', 'Key takeaways']
FIRST = [1, 3, 8, 12, 17, 22, 26, 31, 35, 39, 43, 47, 53]   # first script line of each chapter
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
BASE = (-4.8, 4.8, -0.1, 7.6)                                 # baseline screen (V2, SYS-9: up to 7.6 so the top O1 stays in frame)
CAM_B = cam(BASE, pitch=40, yaw=0, safe=(0.05, 0.05, 0.13, 0.12))
CAM_BP = cam(BASE, pitch=40, yaw=0, safe=(0.38, 0.04, 0.13, 0.12))
TOPL = (-0.4, 7.0, 0.4, 9.2)                                  # top-lock / back screen side
CAM_T = cam(TOPL, pitch=40, yaw=10, safe=(0.05, 0.05, 0.13, 0.12))
CAM_TP = cam(TOPL, pitch=40, yaw=10, safe=(0.38, 0.04, 0.13, 0.12))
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

    mk = M['chase']

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    gS = W(0, 'shooter')
    clip('00-open', t0, t1, 'chase', [(t0, 0.4), (gS - 0.2, mk['cut'] + 0.2), (t1, mk['catch'] + 0.5)],
         [key(0, CAM_INTRO), key(gS - 0.4, CAM_RP), key(t1, push(CAM_RP, 0.96), 'linear')],
         markers(gS - 0.6, t1) + [ring('O2', gS - 0.2, t1, GOLD, 1.0, True), route('X2', mk['cut'], mk['catch'], gS, t1, GOLD)], maxv=0.85)
    item('intro', 0, gS - 0.5, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['DEFENDING', 'OFF-BALL SCREENS'],
         sub='Talk. See both. Choose the right route.', code='E2AL-022')
    item('caption', gS - 0.2, t1, text='THE BALL IS SAFE', sub='The shooter is the danger')

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'Two defenders. One screen.')
    t0, t1 = cut['ch1'], cut['ch2']
    clip('01-intro', t0, t1, 'chase', [(t0, 0.2), (S(2) - 0.3, mk['set'] + 0.1), (W(2, 'route') + 0.2, mk['catch'] - 0.3), (t1, mk['catch'] + 0.4)],
         [key(t0, CAM_RP), key(t1, push(CAM_RP, 0.95), 'linear')],
         markers(t0, t1) + calls('chase') + [ring('X2', W(1, 'shooters') - 0.1, t1, GOLD, 1.0), ring('X4', W(1, 'screeners') - 0.1, t1, WHITE, 1.0),
                                              route('X2', mk['cut'], mk['catch'], W(2, 'route') - 0.4, t1, GOLD)],
         [pin('X2', "SHOOTER'S DEFENDER", W(1, 'shooters') - 0.1, S(2) - 0.1, 'gold'), pin('X4', "SCREENER'S DEFENDER", W(1, 'screeners') - 0.1, S(2) - 0.1, 'white')],
         maxv=0.8)
    item('point', S(2) - 0.2, t1 + 0.2, side='left', heading='The three keys', items=[
        {'text': 'Talk early', 'at': r3(W(2, 'Talk') - 0.05)}, {'text': 'See the ball and your man', 'at': r3(W(2, 'see') - 0.05)},
        {'text': 'Choose the right route', 'at': r3(W(2, 'choose') - 0.05)}])

    # =========================================================================================== CH2 RECOGNIZING
    card(2, 'Four screens you will see every game.')
    t0, t1 = cut['ch2'], r3(S(4) - 0.2)
    clip('02-pindown', t0, t1, 'chase', [(t0, 0.2), (W(3, 'screener') - 0.1, mk['sell'] + 0.6), (W(3, 'shooter') + 0.2, mk['cut'] + 0.4), (t1, mk['catch'] + 0.2)],
         [key(t0, CAM_RP), key(t1, CAM_RP)], markers(t0, t1) + [route('O4', 0.0, mk['set'], W(3, 'screener') - 0.2, t1, WHITE, True), route('O2', mk['cut'], mk['catch'], W(3, 'shooter'), t1, GOLD)])
    item('name', S(3) - 0.2, t1, text='PINDOWN', sub='The screener comes down. The shooter comes up.', kicker='SCREEN 1')
    t0, t1 = r3(S(4) - 0.2), r3(S(5) - 0.2)
    ms = M['switch']
    clip('02-baseline', t0, t1, 'switch', [(t0, 0.6), (W(4, 'baseline') + 0.2, ms['cut'] + 1.0), (t1, ms['cut'] + 2.2)],
         [key(t0, CAM_BP), key(t1, CAM_BP)], markers(t0, t1) + [route('O4', ms['cut'], ms['cut'] + 2.0, t0 + 0.4, t1, GOLD)])
    item('name', S(4) - 0.2, t1, text='HORIZONTAL SCREEN', sub='Across the floor · here on the baseline', kicker='SCREEN 2')
    t0, t1 = r3(S(5) - 0.2), r3(S(6) - 0.2)
    mb = M['back']
    clip('02-back', t0, t1, 'back', [(t0, 0.8), (W(5, 'behind') + 0.2, mb['set'] + 0.3), (W(5, 'rim') + 0.3, mb['cut'] + 1.2), (t1, mb['cut'] + 1.6)],
         [key(t0, CAM_TP), key(t1, CAM_TP)], markers(t0, t1) + [route('O2', mb['cut'], mb['cut'] + 1.6, W(5, 'cutter') - 0.2, t1, GOLD)])
    item('name', S(5) - 0.2, t1, text='BACK SCREEN', sub='From behind · the cutter goes to the rim', kicker='SCREEN 3')
    t0, t1 = r3(S(6) - 0.2), r3(S(7) - 0.2)
    mt = M['stagger']
    clip('02-stagger', t0, t1, 'stagger', [(t0, 0.9), (W(6, 'Two') + 0.2, mt['cut'] + 0.3), (t1, mt['catch'] + 0.1)],
         [key(t0, CAM_RP), key(t1, CAM_RP)], markers(t0, t1) + [route('O2', mt['cut'], mt['catch'], W(6, 'Two') - 0.1, t1, GOLD)])
    item('name', S(6) - 0.2, t1, text='STAGGER', sub='Two screens in a row · same shooter', kicker='SCREEN 4')
    t0, t1 = r3(S(7) - 0.2), cut['ch3']
    c0 = CALLS['chase'][0]['t']
    clip('02-call', t0, t1, 'chase', [(t0, 0.3), (W(7, 'Screen') - 0.1, c0), (t1, mk['set'] + 0.9)],
         [key(t0, CAM_CP), key(t1, push(CAM_CP, 0.94), 'linear')],
         markers(t0, t1) + [ring('X4', S(7), t1, GOLD, 1.0, True), ring('O4', W(7, 'sees') - 0.1, W(7, 'Screen'), WHITE, 0.95)] + calls('chase', 2.0, skip=("I'M OVER!",)),
         [pin('X4', 'SEES IT FIRST', W(7, 'sees') - 0.1, W(7, 'Screen') - 0.2, 'white')], maxv=0.6)
    item('point', S(7) - 0.1, t1 + 0.2, side='left', heading="The screener's defender", items=[
        {'text': 'Sees it first', 'at': r3(W(7, 'sees') - 0.05)}, {'text': 'Calls it: "SCREEN LEFT!"', 'at': r3(W(7, 'Screen') - 0.1)}])

    # =========================================================================================== CH3 POSITIONING
    card(3, 'Win the screen before it arrives.')
    t0, t1 = cut['ch3'], r3(S(11) - 0.2)
    clip('03-pistol', t0, t1, 'chase', [(t0, 0.0), (S(9), 0.7), (S(10), 1.2), (t1, mk['set'] - 0.05)],
         [key(t0, CAM_CP), key(S(9), push(CAM_CP, 0.9)), key(S(10), CAM_CP), key(t1, CAM_CP)],
         markers(t0, t1) + [ring('X2', S(8) - 0.1, S(10) - 0.1, GOLD, 1.0, True), cov('X2', 'O1', W(9, 'ball') - 0.1, S(10) - 0.1, GOLD),
                            cov('X2', 'O2', W(9, 'man') - 0.1, S(10) - 0.1, GOLD), ring('X4', S(10) - 0.1, t1, WHITE, 1.0, True)],
         [pin('X2', 'ONE STEP OFF', W(8, 'step') - 0.1, S(9) - 0.1, 'gold'), pin('X2', 'PISTOL STANCE', S(9), S(10) - 0.2, 'gold'),
          pin('X4', 'CLOSE · READY TO HELP', S(10), t1, 'white')], maxv=0.5)
    item('badge', S(8) - 0.1, S(10) - 0.2, text='SLOW MOTION')
    item('point', S(8) - 0.1, S(10) - 0.2, side='left', heading="Shooter's defender", items=[
        {'text': 'One step off', 'at': r3(W(8, 'step') - 0.05)}, {'text': 'Between his man and the ball', 'at': r3(W(8, 'between') - 0.05)},
        {'text': 'One hand to the ball · one to your man', 'at': r3(W(9, 'hand') - 0.05)}, {'text': 'See both', 'at': r3(W(9, 'see') - 0.05), 'tone': 'white'}])
    t0, t1 = r3(S(11) - 0.2), cut['ch4']
    clip('03-factors', t0, t1, 'chase', [(t0, mk['set'] - 0.05), (t1, mk['set'] - 0.0499)], [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(t0, t1))
    item('point', S(11) - 0.1, t1 + 0.2, side='left', heading='The response depends on', items=[
        {'text': 'Who the shooter is', 'at': r3(W(11, 'who') - 0.05)}, {'text': 'Where the screen is', 'at': r3(W(11, 'where') - 0.05)},
        {'text': 'The team plan', 'at': r3(W(11, 'team') - 0.05)}])

    # =========================================================================================== CH4 CHASE
    card(4, 'Example 1 · pindown for a good shooter')
    t0, t1 = cut['ch4'], r3(S(14) - 0.2)
    clip('04-chase', t0, t1, 'chase', [(t0, 0.3), (S(13), mk['set'] + 0.1), (W(13, 'hip') + 0.1, mk['cut'] + 0.5), (W(13, 'top') + 0.4, mk['pindown_hit'] + 0.2),
                                        (t1, mk['catch'] - 0.2)],
         [key(t0, CAM_RP), key(S(13), CAM_C), key(t1, CAM_C)],
         markers(t0, t1) + calls('chase') + [route('X2', mk['cut'], mk['catch'], W(13, 'chases') - 0.1, t1, GOLD), ring('X2', S(13), t1, GOLD, 1.0)],
         [pin('X2', 'ON HIS HIP', W(13, 'hip') - 0.1, W(13, 'top') - 0.1, 'gold'), pin('X2', 'OVER THE TOP', W(13, 'top') - 0.1, t1, 'gold')], maxv=0.7)
    item('name', S(12) - 0.2, S(13) - 0.1, text='EXAMPLE 1', sub='A pindown for a good shooter', kicker='RESPONSE: CHASE')
    item('badge', W(13, 'hip') - 0.2, t1, text='SLOW MOTION')
    t0, t1 = r3(S(14) - 0.2), r3(S(15) - 0.2)
    hit = mk['pindown_hit']
    clip('04-small', t0, t1, 'chase', [(t0, hit - 0.7), (t1, hit + 0.3)], [key(t0, push(CAM_C, 0.85)), key(t1, push(CAM_C, 0.8), 'linear')],
         markers(t0, t1) + [ring('X2', t0, t1, GOLD, 0.9, True)], [pin('X2', 'SHOULDER TO SHOULDER', t0 + 0.2, t1, 'gold')], maxv=0.4)
    item('badge', S(14) - 0.1, t1, text='REPLAY · SLOW MOTION')
    t0, t1 = r3(S(15) - 0.2), cut['ch5']
    clip('04-show', t0, t1, 'chase', [(t0, mk['cut'] + 0.1), (W(15, 'slow') + 0.2, mk['show'] + 0.3), (W(15, 'back') + 0.3, mk['catch'] - 0.5),
                                       (W(16, 'contested') + 0.2, mk['catch'] + 0.1), (t1, mk['catch'] + 1.8)],
         [key(t0, CAM_R), key(t1, push(CAM_R, 0.95), 'linear')],
         markers(t0, t1) + passes('chase', t0, t1) + [route('X4', mk['cut'], mk['catch'], t0 + 0.2, t1, WHITE, True), ring('X4', t0, W(16, 'contested'), WHITE, 1.0),
                                                       ring('X2', W(16, 'contested') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X4', 'SHOWS · THEN BACK', W(15, 'shows') - 0.1, S(16) - 0.1, 'white'), pin('X2', 'CONTESTED CATCH', W(16, 'contested') - 0.1, t1, 'gold')], maxv=0.7)
    item('caption', S(16), t1, text='A CHASED SHOOTER', sub='never gets a free look')

    # =========================================================================================== CH5 UNDER
    card(5, 'The short way · only against the right player')
    mu = M['under']
    t0, t1 = cut['ch5'], r3(S(20) - 0.2)
    clip('05-under', t0, t1, 'under', [(t0, 0.4), (W(17, 'behind') - 0.2, mu['cut'] + 0.1), (W(17, 'basket') + 0.3, mu['under'] + 0.6),
                                       (W(18, 'first') + 0.2, mu['catch'] - 0.4), (W(18, 'catch') + 0.3, mu['catch'] + 0.15), (t1, DUR['under'] - 0.3)],
         [key(t0, CAM_RP), key(W(17, 'behind') - 0.3, CAM_C), key(W(18, 'catch'), CAM_RP), key(t1, CAM_RP)],
         markers(t0, t1) + calls('under') + passes('under', t0, t1) + [route('X2', mu['cut'], mu['catch'], W(17, 'Going') - 0.1, t1, GOLD),
                                                                         ring('X2', W(18, 'catch') - 0.2, S(19), GOLD, 1.0, True)],
         [pin('X2', 'UNDER: BEHIND THE SCREENER', W(17, 'behind') - 0.1, S(18) - 0.1, 'gold'), pin('X2', 'MEETS HIM AT THE CATCH', W(18, 'Meet') - 0.1, S(19) - 0.1, 'gold'),
          pin('O2', 'NON-SHOOTER', S(19), t1, 'white')], maxv=0.75)
    item('point', S(19) - 0.1, t1 + 0.2, side='left', heading='Go under when', items=[
        {'text': 'He is a non-shooter', 'at': r3(W(19, 'nonshooter') - 0.05)},
        {'text': 'The screen is far inside the arc', 'at': r3(W(19, 'far') - 0.05)}])
    mub = M['under-bad']
    t0, t1 = r3(S(20) - 0.2), cut['ch6']
    clip('05-under-bad', t0, t1, 'under-bad', [(t0, 0.9), (S(21), mub['cut'] + 0.5), (W(21, 'under') + 0.3, mub['under'] + 0.5), (W(21, 'stops') + 0.1, mub['catch'] - 0.3),
                                               (W(21, 'shoots') + 0.1, mub['shot'] - 0.05), (t1, mub['shot_in'] + 0.4)],
         [key(t0, CAM_R), key(t1, push(CAM_R, 0.94), 'linear')],
         markers(t0, t1) + passes('under-bad', t0, t1, GOLD) + [route('X2', mub['cut'], mub['catch'], S(21), t1, RED), ring('O2', W(21, 'stops') - 0.1, t1, RED, 1.0, True),
                                                                 ring('X2', W(21, 'under'), W(21, 'stops'), RED, 0.95)],
         [pin('O2', 'GREAT SHOOTER', S(20), W(21, 'stops') - 0.2, 'white'), pin('O2', 'OPEN THREE', W(21, 'open') - 0.2, t1, 'red')], maxv=1.0)
    item('caption', S(20), t1, text='UNDER VS A GREAT SHOOTER', sub='the wrong decision', tone='red')

    # =========================================================================================== CH6 SWITCH
    card(6, 'Example 2 · baseline screen, same size')
    t0, t1 = cut['ch6'], r3(S(25) - 0.2)
    clip('06-switch', t0, t1, 'switch', [(t0, 0.2), (W(23, 'early') - 0.2, ms['call'] - 0.2), (W(23, 'Switch') + 0.3, ms['call'] + 0.5),
                                         (W(23, 'cutter') + 0.2, ms['cut'] + 0.8), (W(24, 'screener') + 0.2, ms['cut'] + 1.6), (t1, ms['reverse'] + 0.2)],
         [key(t0, CAM_BP), key(S(23), CAM_B), key(t1, CAM_B)],
         markers(t0, t1) + calls('switch', 1.6) + [ring('X5', W(23, 'calls') - 0.1, S(24), GOLD, 1.0, True), ring('X4', S(24), t1, GOLD, 1.0, True),
                                                   cov('X5', 'O4', W(23, 'cutter') - 0.1, t1, GOLD), cov('X4', 'O5', W(24, 'screener') - 0.1, t1, GOLD)],
         [pin('X5', 'TAKES THE CUTTER', W(23, 'takes') - 0.1, S(24) - 0.1, 'gold'), pin('X4', 'TAKES THE SCREENER', S(24), W(24, 'No') - 0.1, 'gold')], maxv=0.6)
    item('name', S(22) - 0.2, S(23) - 0.1, text='EXAMPLE 2', sub='Baseline screen · two players of the same size', kicker='RESPONSE: SWITCH')
    item('caption', W(24, 'No'), t1, text='NO GAP · NOBODY OPEN')
    t0, t1 = r3(S(25) - 0.2), cut['ch7']
    clip('06-switch-gs', t0, t1, 'switch', [(t0, 0.4), (t1, DUR['switch'])], [key(t0, CAM_BP), key(t1, push(CAM_BP, 0.96), 'linear')],
         markers(t0, t1) + calls('switch', 1.4) + passes('switch', t0, t1), maxv=1.0)
    item('badge', S(25) - 0.1, W(25, 'called') - 0.2, text='GAME SPEED')
    item('point', S(25) - 0.1, t1 + 0.2, side='left', heading='Switch when', items=[
        {'text': 'The players are similar', 'at': r3(W(25, 'similar') - 0.05)}, {'text': 'The plan says so', 'at': r3(W(25, 'plan') - 0.05)},
        {'text': 'Called · never guessed', 'at': r3(W(25, 'called') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH7 TOP-LOCK
    card(7, 'Example 3 · the dangerous shooter')
    ml = M['toplock']
    t0, t1 = cut['ch7'], r3(S(29) - 0.2)
    clip('07-lock', t0, t1, 'toplock', [(t0, 0.0), (W(27, 'high') + 0.2, ml['lock'] + 0.1), (W(27, 'Now') - 0.1, ml['set'] - 0.1), (S(28), ml['set'] + 0.05),
                                        (t1, ml['backdoor'] - 0.05)],
         [key(t0, CAM_TP), key(W(27, 'high') - 0.3, push(CAM_T, 0.86)), key(S(28), CAM_T), key(t1, CAM_T)],
         markers(t0, t1) + calls('toplock', 1.4, skip=('BACKDOOR!',)) + [ring('X2', W(27, 'high') - 0.2, S(28), GOLD, 1.0, True), ring('X4', W(28, 'home') - 0.3, t1, WHITE, 1.0, True),
                                                                          space(1.75, 2.6, W(28, 'home') - 0.1, t1, 0.8, WHITE)],
         [pin('X2', 'HIGH SIDE', W(27, 'high') - 0.1, W(27, 'Now') - 0.1, 'gold'), pin('O2', 'CANNOT USE IT', W(27, 'Now'), S(28) - 0.1, 'white'),
          pin('X4', 'STAYS HOME', W(28, 'home') - 0.1, t1, 'white')], maxv=0.5)
    item('name', S(26) - 0.2, S(27) - 0.1, text='EXAMPLE 3', sub='Against a dangerous shooter', kicker='RESPONSE: TOP-LOCK')
    item('caption', W(28, 'danger') - 0.1, t1, text='ONE DANGER: THE BACKDOOR', tone='red')
    t0, t1 = r3(S(29) - 0.2), cut['ch8']
    clip('07-backdoor', t0, t1, 'toplock', [(t0, ml['backdoor'] - 0.1), (W(29, 'help') + 0.2, ml['help'] + 0.3), (W(29, 'closed') + 0.3, ml['recover'] - 0.3),
                                            (W(30, 'recovers') + 0.4, ml['recover'] + 1.2), (t1, DUR['toplock'] - 0.4)],
         [key(t0, CAM_T), key(t1, push(CAM_T, 0.95), 'linear')],
         markers(t0, t1) + calls('toplock', 1.4, skip=('TOP!',)) + [route('O2', ml['backdoor'], ml['recover'] + 1.0, t0, t1, RED, True),
                                                                   ring('X4', t0, W(29, 'closed') + 0.4, GOLD, 1.0, True), route('X2', ml['backdoor'], ml['recover'] + 1.5, S(30) - 0.2, t1, GOLD)],
         [pin('X4', 'HELP ALREADY THERE', W(29, 'help') - 0.1, S(30) - 0.2, 'gold'), pin('X2', 'TURNS · RECOVERS', S(30), t1, 'gold')], maxv=0.6)
    item('badge', S(29) - 0.1, S(30) - 0.2, text='SLOW MOTION')

    # =========================================================================================== CH8 CURL
    card(8, 'Example 4 · the shooter curls')
    mc = M['curl']
    t0, t1 = cut['ch8'], r3(S(33) - 0.2)
    clip('08-curl', t0, t1, 'curl', [(t0, 0.3), (W(31, 'curls') + 0.2, mc['cut'] + 0.5), (S(32), mc['cut'] + 0.7), (W(32, 'screen') + 0.3, mc['bump'] + 0.1),
                                     (W(32, 'bumps') + 0.3, mc['bump'] + 0.6), (W(32, 'recovers') + 0.3, mc['pindown_hit'] + 1.0), (t1, DUR['curl'] - 0.3)],
         [key(t0, CAM_RP), key(S(32) - 0.2, CAM_C), key(t1, CAM_C)],
         markers(t0, t1) + calls('curl', 1.3) + [route('O2', mc['cut'], mc['cut'] + 2.6, W(31, 'curls') - 0.1, t1, WHITE, True),
                                                 route('X2', mc['cut'], mc['cut'] + 2.6, S(32), t1, GOLD), ring('X4', W(32, 'screeners') - 0.1, t1, WHITE, 1.0, True)],
         [pin('X2', 'TIGHT ON THE HIP', S(32), W(32, 'screeners') - 0.1, 'gold'), pin('X4', 'BUMPS THE CURL', W(32, 'bumps') - 0.1, t1, 'gold')], maxv=0.6)
    item('name', S(31) - 0.2, S(32) - 0.1, text='EXAMPLE 4', sub='He reads the chase and curls to the paint', kicker='RESPONSE: TRAIL + BUMP')
    item('badge', S(32) - 0.1, t1, text='SLOW MOTION')
    mcb = M['curl-bad']
    t0, t1 = r3(S(33) - 0.2), cut['ch9']
    clip('08-curl-bad', t0, t1, 'curl-bad', [(t0, 0.9), (W(33, 'under') + 0.2, mcb['lost'] + 0.1), (W(33, 'loses') + 0.3, mcb['lost'] + 0.9),
                                             (S(34), mcb['p_curl'] - 0.3), (W(34, 'layup') + 0.2, mcb['layup']), (t1, mcb['layup_in'] + 0.6)],
         [key(t0, CAM_R), key(t1, push(CAM_R, 0.95), 'linear')],
         markers(t0, t1) + passes('curl-bad', t0, t1, GOLD) + [route('X2', mcb['cut'], mcb['lost'] + 2.0, W(33, 'under') - 0.2, t1, RED),
                                                                ring('O2', S(34) - 0.1, t1, RED, 1.0, True)],
         [pin('X2', 'CUTS UNDER', W(33, 'under') - 0.1, S(34) - 0.2, 'red'), pin('O2', 'OPEN CURL', S(34), t1, 'red')], maxv=0.9)
    item('caption', S(33) - 0.1, t1, text='THE WRONG ROUTE', sub='under on a curl: layup', tone='red')

    # =========================================================================================== CH9 FADE
    card(9, 'Example 5 · the shooter fades')
    mf = M['fade']
    S_PT = PL['fade']['learnMeta']['offScreens'][0]['at']
    sx, sy = -S_PT[0], S_PT[1]
    t0, t1 = cut['ch9'], r3(S(36) - 0.2)
    clip('09-fade', t0, t1, 'fade', [(t0, 0.3), (W(35, 'high') + 0.2, mf['high'] - 0.2), (W(35, 'fades') + 0.2, mf['fade'] + 0.1), (t1, mf['gap'] - 0.05)],
         [key(t0, CAM_RP), key(t1, CAM_RP)],
         markers(t0, t1) + calls('fade', 1.3, skip=('FADE!',)) + [route('X2', mf['cut'], mf['high'], W(35, 'chases') - 0.2, t1, WHITE), route('O2', mf['cut'], mf['fade'] + 1.0, W(35, 'fades') - 0.2, t1, GOLD)],
         [pin('X2', 'EXPECTS THE CURL', W(35, 'expects') - 0.1, W(35, 'fades') - 0.2, 'white'), pin('O2', 'FADES', W(35, 'fades') - 0.1, t1, 'gold')], maxv=0.7)
    item('name', S(35) - 0.2, W(35, 'fades') - 0.2, text='EXAMPLE 5', sub='He chases high · the shooter fades', kicker='RESPONSE: THROUGH THE GAP')
    t0, t1 = r3(S(36) - 0.2), r3(S(38) - 0.2)
    clip('09-gap', t0, t1, 'fade', [(t0, mf['gap'] - 0.05), (S(37), mf['gap'] - 0.04), (W(37, 'gap') + 0.2, mf['gap'] + 0.1), (t1, mf['gap'] + 0.9)],
         [key(t0, CAM_CP), key(t1, CAM_CP)],
         markers(t0, t1) + [path([(sx + 0.3, sy + 1.4), (sx + 1.6, sy + 0.6), (sx + 2.3, sy - 0.9), (5.6, 1.95)], S(36), S(37) - 0.1, RED, True),
                            ring('O4', S(36), t1, WHITE, 0.95), route('X2', mf['gap'] - 0.1, mf['gap'] + 1.2, W(37, 'gap') - 0.2, t1, GOLD)],
         [pin('X2', 'NOT THE LONG WAY', S(36), S(37) - 0.1, 'red'), pin('X2', 'THROUGH THE GAP', W(37, 'gap') - 0.1, t1, 'gold')], maxv=0.6)
    item('badge', S(36) - 0.1, t1, text='FREEZE · SLOW MOTION')
    item('caption', S(37) - 0.1, t1, text='THE SHORTEST WAY TO THE CORNER')
    t0, t1 = r3(S(38) - 0.2), cut['ch10']
    clip('09-closeout', t0, t1, 'fade', [(t0, mf['stunt'] - 0.2), (W(38, 'recovers') + 0.2, mf['p_corner'] + 0.4), (W(38, 'closeout') + 0.2, mf['catch'] - 0.1), (t1, mf['catch'] + 1.6)],
         [key(t0, CAM_R), key(t1, push(CAM_R, 0.95), 'linear')],
         markers(t0, t1) + calls('fade', 1.3) + passes('fade', t0, t1) + [ring('X4', t0, W(38, 'closeout') - 0.1, WHITE, 1.0, True), ring('X2', W(38, 'closeout') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X4', 'STUNTS · RECOVERS', S(38), W(38, 'closeout') - 0.2, 'white'), pin('X2', 'UNDER CONTROL', W(38, 'closeout') - 0.1, t1, 'gold')], maxv=0.8)

    # =========================================================================================== CH10 STAGGER
    card(10, 'Example 6 · two screens, one shooter')
    t0, t1 = cut['ch10'], r3(S(41) - 0.2)
    clip('10-stagger', t0, t1, 'stagger', [(t0, 0.5), (W(39, 'Two') + 0.2, mt['stagger2'] + 0.2), (S(40), mt['cut'] + 0.1), (W(40, 'both') + 0.3, mt['stagger1_hit'] + 0.2),
                                           (W(40, 'every') + 0.3, mt['stagger2_hit'] + 0.3), (t1, mt['catch'] + 0.3)],
         [key(t0, CAM_RP), key(S(40), CAM_C), key(t1, CAM_C)],
         markers(t0, t1) + calls('stagger', 1.3) + passes('stagger', t0, t1) + [route('X2', mt['cut'], mt['catch'], S(40), t1, GOLD), ring('X2', S(40), t1, GOLD, 1.0)],
         [pin('X2', 'THROUGH BOTH · ON THE HIP', W(40, 'both') - 0.2, t1, 'gold')], maxv=0.6)
    item('name', S(39) - 0.2, S(40) - 0.1, text='EXAMPLE 6', sub='Two screens in a row', kicker='RESPONSE: CHASE THROUGH BOTH')
    t0, t1 = r3(S(41) - 0.2), cut['ch11']
    clip('10-roles', t0, t1, 'stagger', [(t0, mt['cut'] - 0.2), (W(41, 'curl') + 0.2, mt['low'] + 0.6), (W(41, 'exit') + 0.3, mt['show'] + 0.4),
                                         (S(42), mt['catch'] - 0.3), (t1, mt['catch'] + 1.4)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         markers(t0, t1) + calls('stagger', 1.3) + [ring('X5', S(41), W(41, 'high') - 0.1, WHITE, 1.0, True), ring('X4', W(41, 'high') - 0.1, S(42), WHITE, 1.0, True),
                                                    ring('X2', S(42), t1, GOLD, 1.0)],
         [pin('X5', 'STAYS LOW · STOPS THE CURL', S(41) + 0.1, W(41, 'high') - 0.2, 'white'), pin('X4', 'SHOWS AT THE EXIT', W(41, 'high'), S(42) - 0.1, 'white')], maxv=0.7)
    item('caption', S(42), t1, text='TWO SCREENS · THREE DEFENDERS', sub='one call for each screen')

    # =========================================================================================== CH11 BACK SCREEN, HELP & RECOVER
    card(11, 'Example 7 · back screen: help, then recover')
    t0, t1 = cut['ch11'], r3(S(46) - 0.2)
    clip('11-back', t0, t1, 'back', [(t0, 0.3), (W(43, 'back') + 0.2, mb['set'] - 0.2), (S(44), mb['call'] + 0.1), (W(44, 'opens') + 0.2, mb['cut'] + 0.2),
                                     (W(44, 'stops') + 0.3, mb['help'] + 0.5), (S(45), mb['help'] + 0.7), (W(45, 'man') + 0.3, mb['pop'] - 0.2), (t1, mb['pop'] + 0.1)],
         [key(t0, CAM_TP), key(S(44) - 0.2, push(CAM_T, 0.9)), key(t1, CAM_T)],
         markers(t0, t1) + calls('back', 1.4) + [ring('X5', S(44) - 0.1, S(45), GOLD, 1.0, True), route('O2', mb['cut'], mb['help'] + 1.2, W(44, 'opens') - 0.2, t1, WHITE, True),
                                                 ring('X2', S(45), t1, GOLD, 1.0)],
         [pin('X5', 'CALLS · OPENS · STEPS IN', W(44, 'opens') - 0.1, S(45) - 0.1, 'gold'), pin('X2', 'FIGHTS OVER', S(45), t1, 'gold')], maxv=0.6)
    item('name', S(43) - 0.2, S(44) - 0.1, text='EXAMPLE 7', sub='A back screen · the cutter goes to the rim', kicker='RESPONSE: HELP AND RECOVER')
    t0, t1 = r3(S(46) - 0.2), cut['ch12']
    clip('11-recover', t0, t1, 'back', [(t0, mb['pop'] - 0.1), (W(46, 'pops') + 0.2, mb['recover'] + 0.3), (W(46, 'Help') - 0.1, mb['catch'] + 0.2), (t1, mb['catch'] + 2.0)],
         [key(t0, CAM_T), key(t1, push(CAM_T, 0.95), 'linear')],
         markers(t0, t1) + passes('back', t0, t1) + [route('X5', mb['recover'] - 0.4, mb['catch'] + 0.6, t0 + 0.2, t1, GOLD), ring('O5', t0, W(46, 'Help'), WHITE, 1.0)],
         [pin('X5', 'RECOVERS TO THE SCREENER', W(46, 'recovers') - 0.1, t1, 'gold')], maxv=0.7)
    item('caption', W(46, 'Help') - 0.1, t1, text='HELP FIRST · THEN RECOVER')

    # =========================================================================================== CH12 COMMON MISTAKES
    card(12, 'Mistake → the right way')
    #     line corr  bad play     kt (play t at the correction)        label                         good       pg (play t)       fix text                          rings      cam
    MI = [(47, 'Call', 'back-bad', M['back-bad']['layup_in'] + 0.3, 'LACK OF COMMUNICATION', 'back', mb['call'] - 0.4, 'CALL EVERY SCREEN · EARLY AND LOUD', ['O2', 'X5'], CAM_T),
          (48, 'Stay', 'blind', M['blind']['shot'] + 0.6, 'LOSING SIGHT OF THE SHOOTER', 'chase', 0.2, 'PISTOL STANCE · SEE BOTH', ['X2', 'X2'], CAM_R),
          (49, 'Chase', 'under-bad', M['under-bad']['shot'] + 0.6, 'TAKING THE WRONG ROUTE', 'chase', mk['cut'] - 0.1, 'CHASE THE SHOOTER', ['O2', 'X2'], CAM_R),
          (50, 'Call', 'noswitch', M['noswitch']['shot'] + 0.5, 'SWITCHING WITHOUT COMMUNICATION', 'switch', ms['call'] - 0.3, 'CALL IT · ONE MAN EACH', ['O5', 'X5'], CAM_B),
          (51, 'Show', 'overhelp', M['overhelp']['shot'] + 0.5, 'OVERHELPING', 'chase', mk['cut'] + 0.2, 'SHOW · THEN RECOVER', ['O4', 'X4'], CAM_R),
          (52, 'Keep', 'toplock-bad', M['toplock-bad']['layup_in'] + 0.3, 'GIVING UP AN EASY BACKDOOR', 'toplock', ml['backdoor'] - 0.5, 'KEEP THE HELP HOME', ['O2', 'X4'], CAM_T)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch12'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 52 else cut['ch13']
        gc = r3(W(k, cw) - 0.2)
        pb = max(0.0, kt - (gc - max(a, S(k) - 0.3)) * 0.95)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc, kt)], [key(a, cm), key(gc, cm)],
             markers(a, gc) + passes(bad, a, gc, GOLD) + [ring(rg[0], S(k), gc, RED, 1.0)])
        gb = min(DUR[good], pg + (b - gc))
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cm), key(b, cm)],
             markers(gc, b) + passes(good, gc, b) + [ring(rg[1], gc + 0.1, b, GOLD, 1.0)] + calls(good))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    card(13, 'Two defenders. Two jobs.')
    t0 = cut['ch13']
    cut['summary'] = r3(S(54) - 0.2)
    cut['outro'] = r3(W(55, 'More') - 0.4)
    t1 = cut['summary']
    clip('13-table', t0, t1, 'chase', [(t0, mk['set'] - 0.05), (t1, mk['set'] - 0.0499)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    gT = W(53, 'Two')
    cols = [{'text': c, 'at': r3(gT + 0.15 * n)} for n, c in enumerate(['CHASE', 'UNDER', 'SWITCH', 'TOP-LOCK'], 1)]
    item('table', t0 + 0.05, t1 + 0.3, heading='TWO DEFENDERS · TWO JOBS', cols=cols, rows=[
        {'label': 'Use it vs', 'at': r3(W(53, 'route') - 0.3), 'cells': ['Good shooter', 'Non-shooter · deep screen', 'Similar players', 'Dangerous shooter']},
        {'label': "Shooter's defender", 'at': r3(W(53, 'route') - 0.1), 'cells': ['On the hip, over the top', 'Behind the screener', 'Takes the screener', 'High side']},
        {'label': "Screener's defender", 'at': r3(W(53, 'calls') - 0.1), 'cells': ['Calls · shows · recovers', 'Calls · gives room', 'Calls SWITCH', 'Calls · stays home']}])
    t0, t1 = cut['summary'], cut['outro']
    clip('13-summary', t0, t1, 'stagger', [(t0, mt['cut'] - 0.3), (t1, DUR['stagger'])], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')],
         markers(t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'TALK EARLY', 'at': r3(W(54, 'Talk') - 0.1)}, {'text': 'SEE BOTH', 'at': r3(W(54, 'See') - 0.1)},
        {'text': 'CHASE SHOOTERS', 'at': r3(W(54, 'Chase') - 0.1)}, {'text': 'UNDER VS NON-SHOOTERS', 'at': r3(W(54, 'go') - 0.1)},
        {'text': 'SWITCH ONLY WHEN CALLED', 'at': r3(W(54, 'switch') - 0.1)}, {'text': 'HELP, THEN RECOVER', 'at': r3(W(54, 'Help') - 0.1)}])
    clip('14-end', t1, END, 'stagger', [(t1, DUR['stagger']), (END, DUR['stagger'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', gS + 0.4, cut['outro'])
    item('progress', gS, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short
    # one keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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
    ep = {'id': 'e2al-022-defending-off-ball-screens', 'title': 'E2A LEARN 022 - Defending Off-Ball Screens', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'R': CAM_R, 'C': CAM_C, 'B': CAM_B, 'T': CAM_T, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al022.fit.words.json'))
    ap.add_argument('--voice', default='e2al022/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    # SYS-3 (13 Dec 2026): a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
    sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
    from caption_cover import place_captions  # noqa: E402
    left = place_captions(props)
    assert not left, ('SYS-3: captions cover the action at the bottom and at the top: reframe', left)
    tops = [round(c['from'], 2) for c in props['learn'] if c.get('pos') == 'top']
    if tops:
        print('SYS-3 captions moved to the top at', tops, file=sys.stderr)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
