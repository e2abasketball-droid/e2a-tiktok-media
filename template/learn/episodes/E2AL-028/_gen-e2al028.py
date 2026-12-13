#!/usr/bin/env python3
"""E2A LEARN 028 - Post Defense and Double Teams (E2AL-028). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components: rings, pins,
routes, pass dashes, open-space discs, the closeout route and the Learn items (chapter, point, name, caption, badge,
verdict, table, summary).

Audio-first: every cut, slow motion and graphic is anchored to narration words (one Nathaniel take, _voice.py ->
e2al028.fit.words.json). No spoken chapter titles: each chapter card sits in a >= 2.4 s pause before the chapter's first line.

Plays: plays.py (15 plays e2al28-*, one 4-out 1-in alignment, post on the right block).

  python3 learn/episodes/E2AL-028/_gen-e2al028.py --out /tmp/e2al28/props.json --meta /tmp/e2al28/meta.json \
      [--voice e2al028/mix.final.wav]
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
PL = {k.replace('e2al28-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Preventing deep post position', 'Defending behind the post', 'Three-quarter denial', 'Full-front denial',
            'Defending the post entry pass', 'Defending baseline and middle moves', 'Digging and recovering', 'Double-teaming from the baseline',
            'Double-teaming from the perimeter', 'Defensive rotations after the double team', 'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 45, 51]   # first script line of each chapter
NCH = len(CHAPTERS)
CARD = 2.35                                                # silent chapter card before the first line


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.6)
CAM_MAIN = cam(COURT)
CAM_LPANEL = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))      # panel on the left (the post is on the right of the screen)
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
POST = (-1.4, 7.0, -0.1, 7.4)                                # the strong side: post, wing, corner, top
CAM_POST = cam(POST, pitch=40, yaw=-12, safe=(0.05, 0.05, 0.13, 0.12))
CAM_POST_L = cam(POST, pitch=40, yaw=-12, safe=(0.38, 0.04, 0.13, 0.12))
CLOSE = (0.6, 5.0, 0.2, 5.2)                                 # the post duel O5 vs X5
CAM_CLOSE = cam(CLOSE, pitch=32, yaw=-14, safe=(0.06, 0.06, 0.14, 0.12))
CAM_CLOSE_L = cam(CLOSE, pitch=32, yaw=-14, safe=(0.38, 0.05, 0.14, 0.12))
LANE = (-3.2, 6.4, -0.1, 7.0)                                # the double team + the weak side behind it
CAM_LANE = cam(LANE, pitch=42, yaw=-6, safe=(0.05, 0.05, 0.13, 0.12))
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
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.5, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}
co = lambda pid, t0, t1, fr, to, label=False: {'type': 'closeout', 'id': pid, 't0': r3(t0), 't1': r3(t1), 'label': label, 'from': fr, 'to': to}
RIM = (0.0, 1.6)


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def calls(k, hold=1.2, skip=()):
    return [ppin(c['player'], c['text'], c['t'], c['t'] + hold) for c in CALLS[k] if c['text'] not in skip]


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

    std = lambda play, fr=None, to=None: markers(fr, to)

    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    def adv(k, wa, wr, adv_text, risk_text, end, heading='Advantage · risk'):
        item('point', S(k) - 0.1, end, side='left', heading=heading, items=[
            {'text': adv_text, 'at': r3(W(k, wa) - 0.05)}, {'text': risk_text, 'at': r3(W(k, wr) - 0.05), 'tone': 'red'}])

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    gS = W(0, 'Stop')
    db = M['dbl-base']
    clip('00-open', t0, t1, 'dbl-base', [(t0, 0.4), (gS - 0.2, db['catch']), (W(0, 'closest'), db['trigger'] + 0.1), (W(0, 'without'), db['trap']),
                                         (W(0, 'open') + 0.2, db['skip'] + 0.3), (t1, db['skip_c'] + 1.2)],
         [key(0, CAM_INTRO), key(gS - 0.4, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
         markers(gS - 0.6, t1) + passes('dbl-base', gS - 0.4, t1) + [ring('O5', gS - 0.1, W(0, 'without'), GOLD, 1.0, True),
                                                                      space(*RIM, W(0, 'rim') - 0.1, t1, 0.95)], maxv=0.9)
    item('intro', 0, gS - 0.5, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['POST DEFENSE', 'AND DOUBLE TEAMS'],
         sub='Stop the scorer closest to the rim, without giving up open shots.', code='E2AL-028')
    item('point', gS - 0.3, t1 + 0.2, side='left', heading='The post defense goal', items=[
        {'text': 'Stop the scorer', 'at': r3(gS)}, {'text': 'Closest to the rim', 'at': r3(W(0, 'closest') - 0.05)},
        {'text': 'No open shots', 'at': r3(W(0, 'open') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'Before the catch. After the catch. Two on one.')
    t0, t1 = cut['ch1'], cut['ch2']
    md = M['m-deep']
    a2, a3 = r3(S(2) - 0.2), r3(S(3) - 0.2)
    clip('01-catch', t0, a2, 'm-deep', [(t0, 0.5), (W(1, 'One'), md['catch'] - 0.1), (W(1, 'turn'), md['catch'] + 0.6), (W(1, 'points') + 0.3, md['layup_in']), (a2, md['layup_in'] + 0.5)],
         [key(t0, CAM_POST), key(a2, push(CAM_POST, 0.95), 'linear')],
         markers(t0, a2) + passes('m-deep', t0, a2) + [ring('O5', S(1), a2, RED, 1.0, True)],
         [pin('O5', 'CLOSEST TO THE BASKET', S(1), W(1, 'One') - 0.1, 'white'), pin('O5', 'ONE CATCH · ONE TURN', W(1, 'One'), W(1, 'points') - 0.1, 'red'),
          pin('O5', 'TWO POINTS', W(1, 'points') - 0.1, a2, 'red')], maxv=1.0)
    dp = M['deep']
    clip('01-good', a2, a3, 'deep', [(a2, 0.6), (W(2, 'Position'), dp['fight']), (W(2, 'help') + 0.3, dp['catch'] + 0.3), (a3, dp['out'])],
         [key(a2, CAM_POST_L), key(a3, CAM_POST_L)],
         markers(a2, a3) + passes('deep', a2, a3) + [ring('X5', a2 + 0.1, a3, GOLD, 1.0)], [], maxv=1.0)
    item('point', S(2) - 0.1, a3 + 0.1, side='left', heading='Good post defense', items=[
        {'text': 'Position', 'at': r3(W(2, 'Position') - 0.05)}, {'text': 'Anticipation', 'at': r3(W(2, 'anticipation') - 0.05)},
        {'text': 'Help', 'at': r3(W(2, 'help') - 0.05)}])
    item('caption', S(2), W(2, 'Position') - 0.1, text='IT STARTS BEFORE THE CATCH')
    dpe = M['dbl-perim']
    clip('01-double', a3, t1, 'dbl-perim', [(a3, 0.5), (W(3, 'second'), dpe['double'] + 0.1), (W(3, 'every'), dpe['catch'] + 0.5), (W(3, 'open') + 0.2, dpe['kick'] + 0.1),
                                             (t1, dpe['kick_c'] + 0.8)],
         [key(a3, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(a3, t1) + passes('dbl-perim', a3, t1) + [ring('X2', W(3, 'second') - 0.1, W(3, 'every'), GOLD, 1.0, True), ring('O2', W(3, 'every'), t1, RED, 1.05, True)],
         [pin('X2', 'SECOND DEFENDER', W(3, 'second') - 0.1, W(3, 'every') - 0.1, 'gold'), pin('O2', 'SOMEONE IS OPEN', W(3, 'open') - 0.2, t1, 'red')], maxv=1.0)

    # =========================================================================================== CH2 PREVENTING DEEP POSITION
    card(2, 'The fight starts before the ball arrives.')
    t0, t1 = cut['ch2'], cut['ch3']
    a6, a7 = r3(S(6) - 0.2), r3(S(7) - 0.2)
    clip('02-meet', t0, a6, 'deep', [(t0, 0.0), (W(4, 'seal'), 0.45), (W(4, 'rim') + 0.3, 0.8), (W(5, 'Meet'), dp['meet']), (W(5, 'Low'), dp['meet'] + 0.25),
                                    (W(5, 'Hold'), dp['fight']), (W(5, 'higher') + 0.4, dp['higher'] + 0.1), (a6, dp['higher'] + 0.3)],
         [key(t0, CAM_POST), key(W(5, 'Meet') - 0.3, CAM_CLOSE_L), key(a6, CAM_CLOSE_L)],
         markers(t0, a6) + [space(2.35, 2.0, S(4), W(5, 'higher') + 0.6, 0.75, RED), ring('X5', W(5, 'Meet') - 0.1, a6, GOLD, 1.0, True)],
         [pin('O5', 'WANTS THE BLOCK', S(4), W(5, 'Meet') - 0.2, 'red'), pin('X5', 'MEET HIM EARLY', W(5, 'Meet'), W(5, 'Hold') - 0.1, 'gold'),
          pin('X5', 'MOVE HIM HIGHER', W(5, 'higher') - 0.2, a6, 'gold')], maxv=0.8)
    item('badge', W(5, 'Meet') - 0.2, a6, text='SLOW MOTION')
    item('point', S(5) - 0.1, a6 + 0.1, side='left', heading='Win the position', items=[
        {'text': 'Meet him early', 'at': r3(W(5, 'Meet') - 0.05)}, {'text': 'Low hips · strong legs', 'at': r3(W(5, 'Low') - 0.05)},
        {'text': 'Hold your ground', 'at': r3(W(5, 'Hold') - 0.05)}, {'text': 'Move him higher', 'at': r3(W(5, 'higher') - 0.2)}])
    clip('02-contact', a6, a7, 'deep', [(a6, dp['fight'] + 0.1), (a7, dp['higher'] + 0.4)], [key(a6, CAM_CLOSE_L), key(a7, push(CAM_CLOSE_L, 0.92), 'linear')],
         markers(a6, a7) + [ring('X5', a6 + 0.1, a7, GOLD, 1.0)], [pin('X5', 'BODY · NOT HANDS', S(6), a7, 'gold')])
    item('point', S(6) - 0.1, a7 + 0.1, side='left', heading='Contact', items=[
        {'text': 'Use your body, not your hands', 'at': r3(W(6, 'body') - 0.1)}, {'text': 'Light touch to feel him: legal', 'at': r3(W(6, 'light') - 0.05), 'tone': 'white'},
        {'text': 'A push: foul', 'at': r3(W(6, 'push') - 0.1), 'tone': 'red'}])
    clip('02-higher', a7, t1, 'deep', [(a7, dp['higher'] + 0.4), (W(7, 'harder') + 0.2, dp['catch'] + 0.2), (t1, dp['out_c'] + 0.4)],
         [key(a7, CAM_POST), key(t1, CAM_POST)],
         markers(a7, t1) + passes('deep', a7, t1) + [space(2.35, 2.0, a7, t1, 0.75, GOLD), ring('O5', W(7, 'meter') - 0.1, t1, WHITE, 1.0)],
         [pin('O5', 'CATCHES HIGHER', W(7, 'harder') - 0.3, t1, 'white')])
    item('caption', S(7), t1, text='EVERY METER COUNTS', sub='a catch away from the block is a harder shot')

    # =========================================================================================== CH3 EXAMPLE 1: BEHIND
    card(3, 'Example 1 · the post is high')
    bh = M['behind']
    t0, t1 = cut['ch3'], cut['ch4']
    a10, a11 = r3(S(10) - 0.2), r3(S(11) - 0.2)
    clip('03-behind', t0, a10, 'behind', [(t0, 0.0), (W(8, 'high'), 0.3), (S(9), bh['entry'] - 0.4), (W(9, 'Chest'), bh['entry'] - 0.1), (W(9, 'hand') + 0.2, bh['entry'] + 0.25),
                                          (a10, bh['catch'] - 0.02)],
         [key(t0, CAM_POST), key(S(9) - 0.3, CAM_CLOSE), key(a10, push(CAM_CLOSE, 0.95), 'linear')],
         markers(t0, a10) + passes('behind', t0, a10) + [ring('X5', S(9) - 0.1, a10, GOLD, 1.0, True), space(3.2, 3.95, W(8, 'high') - 0.2, S(9), 0.75, WHITE)],
         [pin('O5', 'HIGH · OUTSIDE THE BLOCK', W(8, 'high') - 0.2, S(9) - 0.1, 'white'), pin('X5', 'CHEST CLOSE', W(9, 'Chest') - 0.1, W(9, 'hand') - 0.1, 'gold'),
          pin('X5', 'ONE HAND UP', W(9, 'hand') - 0.1, a10, 'gold')], maxv=0.9)
    item('name', S(8) - 0.2, S(9) - 0.1, text='EXAMPLE 1', sub='Defending behind the post.', kicker='POST HIGH · OUTSIDE THE BLOCK')
    item('badge', S(9) - 0.1, a10, text='SLOW MOTION')
    clip('03-risk', a10, a11, 'behind', [(a10, bh['catch'] - 0.02), (W(10, 'risk'), bh['catch'] + 0.05), (a11, bh['catch'] + 0.3)],
         [key(a10, CAM_LPANEL), key(a11, CAM_LPANEL)],
         markers(a10, a11) + [space(*RIM, W(10, 'help') - 0.2, W(10, 'risk'), 0.9), ring('X4', W(10, 'help') - 0.1, W(10, 'risk'), GOLD, 1.0)],
         [pin('X4', 'HELP STAYS HOME', W(10, 'help') - 0.1, W(10, 'risk') - 0.1, 'gold'), pin('O5', 'HE CATCHES IT', W(10, 'catches') - 0.2, a11, 'red')])
    adv(10, 'lob', 'catches', 'No lob · the help stays home', 'He catches the ball', a11 + 0.1)
    clip('03-tight', a11, t1, 'behind', [(a11, bh['catch'] + 0.3), (W(11, 'turn') + 0.2, bh['turn']), (W(11, 'rim') + 0.3, bh['out']), (t1, DUR['behind'])],
         [key(a11, CAM_CLOSE), key(t1, CAM_POST)],
         markers(a11, t1) + passes('behind', a11, t1) + [ring('X5', a11 + 0.1, W(11, 'rim') + 0.3, GOLD, 1.0)],
         [pin('X5', 'TAKE AWAY HIS TURN', W(11, 'Take') - 0.1, W(11, 'rim') - 0.1, 'gold'), pin('O5', 'BACK TO THE RIM', W(11, 'rim') - 0.3, t1, 'white')], maxv=1.0)

    # =========================================================================================== CH4 EXAMPLE 2: THREE-QUARTER
    card(4, 'Example 2 · ball on the wing')
    tq = M['threeq']
    t0, t1 = cut['ch4'], cut['ch5']
    a14, a15 = r3(S(14) - 0.2), r3(S(15) - 0.2)
    clip('04-threeq', t0, a14, 'threeq', [(t0, 0.2), (W(12, 'wing'), tq['swing_c']), (W(12, 'high') + 0.3, tq['swing_c'] + 0.25), (Ee(13) + 0.2, tq['down'] - 0.1)],
         [key(t0, CAM_POST), key(S(13) - 0.3, CAM_CLOSE_L), key(a14, CAM_CLOSE_L)],
         markers(t0, a14) + passes('threeq', t0, a14) + [ring('X5', W(12, 'high') - 0.2, a14, GOLD, 1.0, True)],
         [pin('X5', 'HIGH SIDE', W(12, 'high') - 0.2, S(13) - 0.1, 'gold'), pin('X5', 'ARM + LEG IN THE LANE', S(13), W(13, 'easy') - 0.1, 'gold'),
          pin('O2', 'NO EASY PASS', W(13, 'easy') - 0.1, a14, 'red')], maxv=0.9)
    item('name', S(12) - 0.2, S(13) - 0.1, text='EXAMPLE 2', sub='Three-quarter denial from the high side.', kicker='BALL ON THE WING')
    item('point', S(13) - 0.1, a14 + 0.1, side='left', heading='Three-quarter', items=[
        {'text': 'One arm in the lane', 'at': r3(W(13, 'arm') - 0.1)}, {'text': 'One leg in the lane', 'at': r3(W(13, 'leg') - 0.1)},
        {'text': 'The chest pass is gone', 'at': r3(W(13, 'easy') - 0.1), 'tone': 'white'}])
    clip('04-over', a14, a15, 'threeq', [(a14, tq['down'] - 0.1), (W(14, 'corner') + 0.2, tq['down'] + 0.15), (W(14, 'top'), tq['over']), (W(14, 'him') + 0.3, tq['over'] + 0.6),
                                         (W(14, 'behind') + 0.4, tq['up'] + 0.1), (a15, tq['up'] + 0.4)],
         [key(a14, CAM_POST), key(a15, CAM_POST)],
         markers(a14, a15) + passes('threeq', a14, a15) + [route('X5', tq['over'] - 0.1, tq['over'] + 0.9, W(14, 'top') - 0.3, W(14, 'behind'), GOLD)],
         [pin('X5', 'STEP OVER THE TOP', W(14, 'step') - 0.1, W(14, 'Never') - 0.1, 'gold'), pin('X5', 'NEVER BEHIND', W(14, 'Never') - 0.1, a15, 'red')], maxv=0.8)
    item('badge', W(14, 'step') - 0.2, W(14, 'him') + 0.3, text='SLOW MOTION')
    clip('04-risk', a15, t1, 'threeq', [(a15, tq['up'] + 0.4), (W(15, 'risk'), tq['reverse'] - 0.2), (t1, DUR['threeq'])], [key(a15, CAM_LPANEL), key(t1, CAM_LPANEL)],
         markers(a15, t1) + passes('threeq', a15, t1), [], maxv=1.0)
    adv(15, 'deny', 'lose', 'Deny the easy entry', 'Lose contact: he seals you', t1 + 0.1)

    # =========================================================================================== CH5 EXAMPLE 3: FRONT
    card(5, 'Example 3 · deep position')
    fr = M['front']
    mf = M['m-front']
    t0, t1 = cut['ch5'], cut['ch6']
    a18, a19 = r3(S(18) - 0.2), r3(S(19) - 0.2)
    gR = r3(W(19, 'risk') - 0.2)
    clip('05-front', t0, a18, 'front', [(t0, 0.0), (W(16, 'fronts') + 0.3, fr['front'] + 0.2), (a18, fr['lob'] - 0.45)],
         [key(t0, CAM_POST), key(S(17) - 0.3, CAM_CLOSE_L), key(a18, CAM_CLOSE_L)],
         markers(t0, a18) + [ring('X5', W(16, 'fronts') - 0.1, a18, GOLD, 1.0, True), space(2.35, 2.0, S(16), W(16, 'fronts'), 0.75, RED),
                             ftext('LOB', 2.6, 1.2, W(17, 'lob') - 0.1, a18, 0.5, RED)],
         [pin('O5', 'DEEP POSITION', W(16, 'deep') - 0.1, W(16, 'fronts') - 0.1, 'red'), pin('X5', 'FULL FRONT', W(16, 'fronts') - 0.1, S(17) - 0.1, 'gold'),
          pin('X5', 'DIRECT PASS GONE', S(17), a18, 'gold')], maxv=0.6)
    item('name', S(16) - 0.2, S(17) - 0.1, text='EXAMPLE 3', sub='Full front. The weak side must help.', kicker='DEEP POSITION')
    clip('05-help', a18, a19, 'front', [(a18, fr['lob'] - 0.45), (W(18, 'paint') + 0.3, fr['lob'] - 0.2), (W(18, 'Here'), fr['lob']), (W(18, 'away') + 0.3, fr['lob_c'] + 0.1),
                                        (a19, DUR['front'])],
         [key(a18, CAM_POST), key(a19, CAM_POST)],
         markers(a18, a19) + passes('front', a18, a19) + calls('front') + [ring('X4', S(18), a19, GOLD, 1.05, True), space(1.2, 1.6, S(18), W(18, 'Here'), 0.9)],
         [pin('X4', 'WEAK SIDE IN THE PAINT', S(18), W(18, 'Here') - 0.1, 'gold'), pin('X4', 'TAKES THE LOB', W(18, 'takes') - 0.2, a19, 'gold')], maxv=0.9)
    clip('05-good', a19, gR, 'front', [(a19, DUR['front'] - 0.5), (gR, DUR['front'])], [key(a19, CAM_POST), key(gR, CAM_POST)], markers(a19, gR), [])
    clip('05-risk', gR, t1, 'm-front', [(gR, mf['lob'] + 0.25), (W(19, 'lob') + 0.1, mf['lob_c']), (t1, DUR['m-front'])],
         [key(gR, CAM_POST), key(t1, CAM_POST)],
         markers(gR, t1) + passes('m-front', gR, t1) + [ring('X4', gR + 0.1, t1, RED, 1.0)], [pin('X4', 'NO HELP', gR + 0.1, t1, 'red')], maxv=1.0)
    adv(19, 'catch', 'risk', 'No catch at all', 'Without help: the lob is a layup', t1 + 0.1)

    # =========================================================================================== CH6 THE ENTRY PASS
    card(6, 'Make every entry hard.')
    st = M['steal']
    t0, t1 = cut['ch6'], cut['ch7']
    clip('06-entry', t0, t1, 'steal', [(t0, 0.0), (S(21), 0.3), (W(21, 'pressures') + 0.3, 0.8), (S(22) - 0.2, st['entry'] - 0.05), (W(22, 'reads') + 0.1, st['entry'] + 0.15),
                                       (W(22, 'ball') + 0.3, st['steal'] + 0.05), (S(23), st['steal'] + 0.4), (t1, DUR['steal'])],
         [key(t0, CAM_POST), key(S(22) - 0.3, CAM_CLOSE), key(S(23), CAM_POST), key(t1, CAM_POST)],
         markers(t0, t1) + passes('steal', t0, t1) + calls('steal') + [ring('X2', S(21) - 0.1, S(22) - 0.2, GOLD, 1.0, True), ring('X5', S(22) - 0.1, t1, GOLD, 1.0, True)],
         [pin('X2', 'PRESSURE THE PASSER', S(21), W(21, 'easy') - 0.1, 'gold'), pin('X2', 'NO EASY ANGLE', W(21, 'easy') - 0.1, S(22) - 0.2, 'gold'),
          pin('X5', 'READ THE PASS', W(22, 'reads') - 0.1, W(22, 'beats') - 0.1, 'gold'), pin('X5', 'BEAT HIM TO THE BALL', W(22, 'beats') - 0.1, S(23), 'gold')], maxv=0.9)
    item('caption', S(20), S(21) - 0.2, text='A TEAM JOB', sub='the passer and the post')
    item('badge', S(22) - 0.1, S(23) - 0.1, text='SLOW MOTION')
    item('caption', S(23), t1, text='SLOW ENTRY → TURNOVER', tone='gold')

    # =========================================================================================== CH7 BASELINE AND MIDDLE MOVES
    card(7, 'He caught it. Make the shot difficult.')
    bm = M['bmove']
    t0, t1 = cut['ch7'], cut['ch8']
    clip('07-moves', t0, t1, 'bmove', [(t0, 0.0), (W(24, 'catches') + 0.2, bm['catch']), (Ee(24), bm['catch'] + 0.2), (W(25, 'drops') + 0.2, bm['drop'] + 0.1),
                                       (W(25, 'Slide'), bm['drop'] + 0.35), (W(25, 'off') + 0.3, bm['cut'] - 0.1), (W(26, 'turns') + 0.3, bm['cut'] + 0.3),
                                       (W(26, 'fakes') + 0.2, bm['shot'] - 0.12), (W(27, 'up'), bm['shot'] + 0.05), (W(27, 'legal') + 0.2, bm['shot'] + 0.4),
                                       (W(27, 'foul') + 0.3, bm['rim']), (t1, DUR['bmove'])],
         [key(t0, CAM_POST), key(S(25) - 0.3, CAM_CLOSE_L), key(S(27) - 0.2, CAM_CLOSE_L), key(t1, push(CAM_CLOSE_L, 0.95), 'linear')],
         markers(t0, t1) + passes('bmove', t0, S(25)) + [ring('X5', S(24), t1, GOLD, 1.0)],
         [pin('X5', 'NO REACHING', W(24, 'reach') - 0.2, S(25) - 0.1, 'gold'), pin('O5', 'BASELINE MOVE', S(25), W(25, 'Slide') - 0.1, 'white'),
          pin('X5', 'SLIDE · CHEST IN FRONT', W(25, 'Slide') - 0.1, S(26) - 0.1, 'gold'), pin('O5', 'MIDDLE MOVE', S(26), W(26, 'Stay') - 0.1, 'white'),
          pin('X5', 'STAY DOWN', W(26, 'Stay') - 0.1, S(27) - 0.1, 'gold'), pin('X5', 'VERTICAL', W(27, 'Vertical') - 0.15, t1, 'gold')], maxv=0.8)
    item('badge', S(25) - 0.2, S(27) - 0.2, text='SLOW MOTION')
    item('point', S(27) - 0.1, t1 + 0.1, side='left', heading='The contest', items=[
        {'text': 'Arms straight up', 'at': r3(W(27, 'arms') - 0.1)}, {'text': 'Inside your cylinder', 'at': r3(W(27, 'cylinder') - 0.2)},
        {'text': 'Vertical: legal', 'at': r3(W(27, 'Vertical') - 0.1), 'tone': 'white'}, {'text': 'Jumping into him: foul', 'at': r3(W(27, 'Jumping') - 0.1), 'tone': 'red'}])

    # =========================================================================================== CH8 EXAMPLE 4: DIG
    card(8, 'Example 4 · a short help')
    dg = M['dig']
    t0, t1 = cut['ch8'], cut['ch9']
    a30, a31 = r3(S(30) - 0.2), r3(S(31) - 0.2)
    clip('08-dig', t0, a30, 'dig', [(t0, 0.0), (S(29), dg['catch']), (W(29, 'middle') + 0.2, dg['middle'] + 0.05), (W(29, 'steps') + 0.2, dg['dig'] + 0.25),
                                    (W(29, 'ball') + 0.3, dg['dig'] + 0.6), (a30, dg['dig'] + 0.7)],
         [key(t0, CAM_MAIN), key(S(29) - 0.3, CAM_LANE), key(a30, CAM_LANE)],
         markers(t0, a30) + passes('dig', t0, a30) + calls('dig', skip=('BACK!',)) + [ring('X1', W(29, 'guard') - 0.1, a30, GOLD, 1.0, True)],
         [pin('O5', 'DRIBBLES MIDDLE', W(29, 'dribbles') - 0.1, W(29, 'guard') - 0.1, 'white'), pin('X1', 'HAND AT THE BALL', W(29, 'hand') - 0.1, a30, 'gold')], maxv=0.9)
    item('name', S(28) - 0.2, S(29) - 0.1, text='EXAMPLE 4', sub='The dig: a short help from the top.', kicker='MIDDLE DRIBBLE')
    clip('08-where', a30, a31, 'dig', [(a30, dg['dig'] + 0.7), (a31, dg['dig'] + 0.9)], [key(a30, CAM_MAIN), key(a31, CAM_MAIN)],
         markers(a30, a31) + [cov('X1', 'O1', S(30), a31, GOLD), ring('O1', S(30), a31, GOLD, 1.0), ring('O4', W(30, 'corner') - 0.3, a31, RED, 1.0, True)],
         [pin('O1', 'ONE PASS AWAY', S(30) + 0.1, a31, 'gold'), pin('O4', 'NEVER FROM THE CORNER', W(30, 'never') - 0.1, a31, 'red')])
    item('badge', S(30) - 0.1, a31, text='FREEZE')
    clip('08-back', a31, t1, 'dig', [(a31, dg['dig'] + 0.9), (W(31, 'out') + 0.2, dg['kick'] + 0.1), (W(31, 'back') + 0.2, dg['kick_c'] + 0.1), (t1, DUR['dig'])],
         [key(a31, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(a31, t1) + passes('dig', a31, t1) + calls('dig', skip=('DIG!',)) + [ring('X1', a31 + 0.1, t1, GOLD, 1.0)],
         [pin('X1', 'BACK · UNDER CONTROL', W(31, 'back') - 0.1, t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH9 EXAMPLE 5: BASELINE DOUBLE
    card(9, 'Example 5 · the trigger is the dribble')
    t0, t1 = cut['ch9'], cut['ch10']
    a34, a35 = r3(S(34) - 0.2), r3(S(35) - 0.2)
    clip('09-trigger', t0, a34, 'dbl-base', [(t0, 0.0), (S(33), db['catch'] + 0.05), (W(33, 'floor') + 0.2, db['trigger']), (W(33, 'trigger') + 0.3, db['trigger'] + 0.15),
                                             (a34, db['trigger'] + 0.25)],
         [key(t0, CAM_MAIN), key(S(33) - 0.3, CAM_LANE), key(a34, CAM_LANE)],
         markers(t0, a34) + passes('dbl-base', t0, a34) + [ring('O5', S(33) - 0.1, a34, WHITE, 1.0, True)],
         [pin('O5', 'FIRST DRIBBLE = TRIGGER', W(33, 'trigger') - 0.4, a34, 'gold')], maxv=0.9)
    item('name', S(32) - 0.2, S(33) - 0.1, text='EXAMPLE 5', sub='The double from the baseline.', kicker='AFTER THE FIRST DRIBBLE')
    clip('09-trap', a34, a35, 'dbl-base', [(a34, db['trigger'] + 0.25), (W(34, 'across') + 0.3, db['trigger'] + 0.75), (W(34, 'side') + 0.3, db['trap']), (a35, db['trap'] + 0.3)],
         [key(a34, CAM_LANE), key(a35, CAM_LANE)],
         markers(a34, a35) + calls('dbl-base', skip=('I GOT THE RIM!', 'BALL!')) + [route('X4', db['trigger'], db['trap'], S(34) - 0.1, a35, GOLD), ring('X4', S(34), a35, GOLD, 1.0, True)],
         [pin('X4', 'FROM HIS BLIND SIDE', W(34, 'blind') - 0.2, W(34, 'High') - 0.1, 'gold'), pin('X4', 'HIGH HANDS · NO FOULS', W(34, 'High') - 0.1, a35, 'gold')], maxv=0.8)
    item('badge', S(34) - 0.1, a35, text='SLOW MOTION')
    clip('09-sink', a35, t1, 'dbl-base', [(a35, db['trap'] + 0.3), (W(35, 'rim') + 0.3, db['skip'] - 0.05), (t1, db['skip'] - 0.04)],
         [key(a35, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(a35, t1) + calls('dbl-base', skip=('TRAP!', 'BALL!')) + [ring('X3', S(35), t1, GOLD, 1.0, True), space(*RIM, W(35, 'Someone') - 0.2, t1, 0.95)],
         [pin('X3', 'WEAK SIDE SINKS', S(35) + 0.1, W(35, 'Someone') - 0.1, 'gold')], maxv=1.0)
    item('caption', W(35, 'Someone') - 0.1, t1, text='SOMEONE ALWAYS PROTECTS THE RIM')

    # =========================================================================================== CH10 EXAMPLE 6: PERIMETER DOUBLE
    card(10, 'Example 6 · on the catch')
    t0, t1 = cut['ch10'], cut['ch11']
    a38, a39 = r3(S(38) - 0.2), r3(S(39) - 0.2)
    clip('10-double', t0, a38, 'dbl-perim', [(t0, 0.0), (W(37, 'drops'), dpe['double'] - 0.15), (W(37, 'catch') + 0.2, dpe['catch']), (W(37, 'side') + 0.3, dpe['catch'] + 0.3),
                                             (W(37, 'turn') + 0.3, dpe['catch'] + 0.6), (a38, dpe['catch'] + 0.7)],
         [key(t0, CAM_MAIN), key(S(37) - 0.3, CAM_LANE), key(a38, CAM_LANE)],
         markers(t0, a38) + passes('dbl-perim', t0, a38) + calls('dbl-perim', skip=('BALL!',)) + [ring('X2', S(37) - 0.1, a38, GOLD, 1.0, True)],
         [pin('X2', 'DROPS ON THE CATCH', W(37, 'drops') - 0.1, W(37, 'post') - 0.1, 'gold'), pin('O5', 'NO TIME TO TURN', W(37, 'post') - 0.1, a38, 'white')], maxv=0.9)
    item('name', S(36) - 0.2, S(37) - 0.1, text='EXAMPLE 6', sub='The double from the perimeter.', kicker='RIGHT ON THE CATCH')
    clip('10-risk', a38, a39, 'dbl-perim', [(a38, dpe['catch'] + 0.7), (a39, dpe['catch'] + 0.9)], [key(a38, CAM_LPANEL), key(a39, CAM_LPANEL)],
         markers(a38, a39) + [ring('O2', W(38, 'risk') - 0.1, a39, RED, 1.05, True)], [pin('O2', 'OPEN', W(38, 'passer') - 0.1, a39, 'red')])
    adv(38, 'cannot', 'risk', 'He cannot read it', 'The passer is open', a39 + 0.1)
    clip('10-moving', a39, t1, 'dbl-perim', [(a39, dpe['catch'] + 0.9), (t1, dpe['kick'] - 0.02)], [key(a39, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(a39, t1) + [ring('X1', a39 + 0.1, t1, GOLD, 1.0), ring('X3', a39 + 0.1, t1, GOLD, 1.0)],
         [pin('X1', 'ALREADY MOVING', S(39), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH11 ROTATIONS
    card(11, 'The double team is only half the job.')
    t0, t1 = cut['ch11'], cut['ch12']
    a41, a42, a43, a44 = (r3(S(k) - 0.2) for k in (41, 42, 43, 44))
    clip('11-open', t0, a41, 'dbl-base', [(t0, db['trap'] - 0.2), (a41, db['skip'] - 0.05)], [key(t0, CAM_MAIN), key(a41, push(CAM_MAIN, 0.97), 'linear')],
         markers(t0, a41) + [ring('O4', W(40, 'open') - 0.2, a41, GOLD, 1.05, True), ring('O5', S(40), a41, RED, 1.0)],
         [pin('O4', 'ONE ATTACKER OPEN', W(40, 'open') - 0.1, W(40, 'rotation') - 0.1, 'gold'), pin('O4', 'WHAT KIND OF SHOT?', W(40, 'rotation') - 0.1, a41, 'white')], maxv=0.6)
    item('caption', S(40), W(40, 'rotation') - 0.2, text='2 ON 1 · SOMEONE IS ALWAYS OPEN')
    clip('11-ex7', a41, a42, 'dbl-perim', [(a41, dpe['kick'] - 0.3), (W(41, 'out') + 0.2, dpe['kick'] + 0.1), (W(41, 'closes') + 0.2, dpe['kick_c'] + 0.1),
                                           (W(41, 'rotates') + 0.3, dpe['kick_c'] + 0.9), (a42, dpe['kick_c'] + 1.1)],
         [key(a41, CAM_MAIN), key(a42, CAM_MAIN)],
         markers(a41, a42) + passes('dbl-perim', a41, a42) + calls('dbl-perim', skip=('DOUBLE!',)) +
         [ring('X1', W(41, 'nearest') - 0.1, a42, GOLD, 1.0, True), route('X3', dpe['kick'], dpe['kick_c'] + 1.0, W(41, 'everyone') - 0.2, a42, WHITE, True)],
         [pin('X1', 'NEAREST CLOSES OUT', W(41, 'nearest') - 0.1, W(41, 'everyone') - 0.1, 'gold'), pin('X3', 'ROTATES', W(41, 'everyone'), a42, 'white')], maxv=0.9)
    item('name', S(41) - 0.2, W(41, 'nearest') - 0.1, text='EXAMPLE 7', sub='The pass goes back out.', kicker='ROTATION')
    clip('11-trapper', a42, a43, 'dbl-perim', [(a42, dpe['kick'] - 0.1), (W(42, 'sprints') + 0.3, dpe['sprint'] + 0.9), (a43, dpe['sprint'] + 1.9)],
         [key(a42, CAM_MAIN), key(a43, CAM_MAIN)],
         markers(a42, a43) + [ring('X2', S(42), a43, GOLD, 1.05, True), route('X2', dpe['sprint'], dpe['sprint'] + 1.9, S(42), a43, GOLD)],
         [pin('X2', 'THE TRAPPER SPRINTS', W(42, 'sprints') - 0.2, a43, 'gold')], maxv=1.0)
    item('badge', S(42) - 0.1, a43, text='REPLAY')
    item('caption', S(42), W(42, 'sprints') - 0.2, text='DO NOT STAND AND WATCH', tone='red')
    # V2 (C-028-2): the skip is capped (lands ~0.5 s sooner): 'control' / fly-by / end anchors moved +0.3 s of play time so
    # the slow motion keeps the V1 profile (0.23-0.41x) and X3 is chopping at the catch on 'under control'
    clip('11-ex8', a43, a44, 'dbl-base', [(a43, db['skip'] - 0.4), (W(43, 'skip') + 0.2, db['skip'] + 0.05), (W(43, 'sank'), db['skip'] + 0.5), (W(43, 'control') + 0.2, db['skip_c'] + 0.2),
                                          (W(43, 'flyby') + 0.3, db['skip_c'] + 0.9), (a44, db['skip_c'] + 1.2)],
         [key(a43, CAM_MAIN), key(W(43, 'sank') - 0.2, CAM_MAIN), key(a44, CAM_MAIN)],
         markers(a43, a44) + passes('dbl-base', a43, a44) + calls('dbl-base', skip=('TRAP!', 'I GOT THE RIM!')) +
         [co('X3', db['skip'], db['skip_c'] + 0.4, W(43, 'sank') - 0.2, a44, True), ring('X3', W(43, 'sank') - 0.2, a44, GOLD, 1.0, True)],
         [pin('X3', 'CLOSES OUT UNDER CONTROL', W(43, 'closes') - 0.1, W(43, 'High') - 0.1, 'gold'), pin('X3', 'HIGH HAND · NO FLY-BY', W(43, 'High') - 0.1, a44, 'gold')], maxv=0.9)
    item('name', S(43) - 0.2, W(43, 'defender') - 0.1, text='EXAMPLE 8', sub='The skip pass.', kicker='RECOVERY')
    clip('11-rim', a44, t1, 'dbl-base', [(a44, db['skip_c'] + 1.2), (t1, DUR['dbl-base'])], [key(a44, CAM_LPANEL), key(t1, CAM_LPANEL)],
         markers(a44, t1) + [space(*RIM, a44, t1, 0.95)], [], maxv=1.0)
    item('point', S(44) - 0.1, t1 + 0.1, side='left', heading='Rotation order', items=[
        {'text': '1 · Protect the rim', 'at': r3(W(44, 'Protect') - 0.05)}, {'text': '2 · Then the open shot', 'at': r3(W(44, 'then') - 0.05)},
        {'text': 'Talk on every rotation', 'at': r3(W(44, 'Talk') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH12 COMMON MISTAKES
    card(12, 'Mistake → correct execution')
    #     line corr-word bad          kt (play t at the correction)        label                                good        pg (play t)        fix text                               rings  cam
    MI = [(45, 'Fight', 'm-deep', M['m-deep']['layup'] + 0.4, 'ALLOWING DEEP CATCHES', 'deep', 0.6, 'FIGHT EARLY · MOVE HIM HIGHER', ['X5'], CAM_POST),
          (46, 'Keep', 'm-contact', M['m-contact']['layup'] + 0.4, 'LOSING CONTACT BEFORE THE ENTRY', 'threeq', 0.5, 'KEEP CONTACT · SEE THE BALL', ['X5'], CAM_POST),
          (47, 'Front', 'm-front', M['m-front']['layup'] + 0.4, 'FRONTING WITHOUT WEAK-SIDE HELP', 'front', 0.0, 'FRONT ONLY WITH HELP IN THE PAINT', ['X4'], CAM_POST),
          (48, 'Wait', 'm-early', M['m-early']['shot'] + 0.6, 'DOUBLE-TEAMING TOO EARLY', 'dbl-perim', 0.5, 'WAIT FOR THE CATCH OR THE FIRST DRIBBLE', ['X2'], CAM_MAIN),
          (49, 'Rotate', 'm-rot', M['m-rot']['layup'] + 0.4, 'POOR ROTATION BEHIND THE TRAP', 'dbl-base', 1.6, 'ROTATE TO THE RIM · EVERY TIME', ['X3'], CAM_MAIN),
          (50, 'Help', 'm-open3', M['m-open3']['shot'] + 0.7, 'GIVING UP AN OPEN PERIMETER SHOT', 'dig', 1.8, 'HELP · THEN RECOVER', ['X1'], CAM_MAIN)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch12'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 50 else cut['ch13']
        gc = r3(W(k, cw) - 0.2)
        pb = max(0.0, kt - (gc - max(a, S(k) - 0.3)) * 0.95)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc, kt)], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg] + calls(bad))
        gb = min(DUR[good], pg + (b - gc))
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cm), key(b, cm)],
             std(good, gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg] + calls(good))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    card(13, 'Protect the rim. Recover to the shooters.')
    t0 = cut['ch13']
    cut['summary'] = r3(S(52) - 0.2)
    cut['outro'] = r3(W(53, 'More') - 0.4)
    t1 = cut['summary']
    clip('13-table', t0, t1, 'dbl-base', [(t0, db['trap'] - 0.1), (t1, db['trap'] - 0.0999)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std('dbl-base', t0, t1))
    gE8 = W(51, 'Eight')
    cols = [{'text': f'EX {n}', 'at': r3(gE8 + 0.12 * n)} for n in range(1, 9)]
    item('table', t0 + 0.05, t1 + 0.3, heading='EIGHT EXAMPLES · ONE IDEA', cols=cols, rows=[
        {'label': 'The defense', 'at': r3(W(51, 'One') - 0.1), 'cells': ['Behind', 'Three-quarter', 'Front + help', 'Dig', 'Baseline double', 'Perimeter double', 'Rotation', 'Closeout']},
        {'label': 'The key', 'at': r3(W(51, 'protect') - 0.1), 'cells': ['Stay tight', 'Step over the top', 'Help takes the lob', 'Back under control',
                                                                        'Trigger: 1st dribble', 'On the catch', 'Trapper sprints', 'High hand · no fly-by']}])
    t0, t1 = cut['summary'], cut['outro']
    clip('13-summary', t0, t1, 'dbl-base', [(t0, db['trap'] - 0.6), (t1, DUR['dbl-base'])], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std('dbl-base', t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'FIGHT FOR POSITION', 'at': r3(W(52, 'Fight') - 0.1)}, {'text': 'BEHIND · 3/4 · FRONT WITH HELP', 'at': r3(W(52, 'Behind') - 0.1)},
        {'text': 'MAKE EVERY ENTRY HARD', 'at': r3(W(52, 'Make') - 0.1)}, {'text': 'DIG AND RECOVER', 'at': r3(W(52, 'Dig') - 0.1)},
        {'text': 'DOUBLE ON THE TRIGGER', 'at': r3(W(52, 'Double') - 0.1)}, {'text': 'ROTATE BEHIND IT', 'at': r3(W(52, 'rotate') - 0.1)}])
    clip('14-end', t1, END, 'dbl-base', [(t1, DUR['dbl-base']), (END, DUR['dbl-base'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', gS + 0.4, cut['outro'])
    item('progress', gS, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-028-post-defense-double-teams', 'title': 'E2A LEARN 028 - Post Defense and Double Teams', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'POST': CAM_POST, 'CLOSE': CAM_CLOSE, 'LANE': CAM_LANE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al028.fit.words.json'))
    ap.add_argument('--voice', default='e2al028/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
