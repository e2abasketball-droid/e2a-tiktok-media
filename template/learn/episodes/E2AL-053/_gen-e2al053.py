#!/usr/bin/env python3
"""E2A LEARN 053 - The 2-3 Matchup Zone Defense (E2AL-053), advanced continuation of E2AL-024. Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components: matchup links
(covLink, one per man assignment from learnMeta.matchup.assign), the area grid (zoneGrid, static areas), groupBand,
protect (rim), passDash, rings, pins (the calls YOURS! / GOT HIM! / SWITCH!) and the Learn items.

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (ONE Nathaniel take,
_voice.py -> e2al053.fit.words.json, pauses.json). No spoken chapter titles: each chapter card sits in a >= 2.4 s
pause before the chapter's first line. Common Mistakes: the mistake plays under its line (MISTAKE #N), the correct
version in the 4 s pause after it (THE RIGHT WAY).

Plays: plays.py (learn/lib/matchup.py + E2AL-024 play functions; rules in RULES.md).

  python3 learn/episodes/E2AL-053/_gen-e2al053.py --out /tmp/e2al53/props.json --meta /tmp/e2al53/meta.json \
      [--voice e2al053/mix.final.wav]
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
PL = {k.replace('e2al53-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
ASG = {k: ((p.get('learnMeta') or {}).get('matchup') or {}).get('assign') or {} for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 2-3 matchup structure', 'Establishing the defensive rules', 'Matching the offensive alignment',
            'Defending cutters', 'Defending screening actions', 'High-post and interior protection', 'Recovering the defensive structure',
            'Defending offensive counters', 'Common mistakes', 'Complete game situations']
FIRST = [1, 5, 12, 17, 22, 27, 31, 35, 40, 47]   # first script line of each chapter
NCH = len(CHAPTERS)
CARD = 2.35
# the match-up areas (coach frame x0, x1, y0, y1): illustrative, they overlap at the edges
AREA_C = {'X1': (-2.3, 2.3, 6.7, 10.0), 'X2': (2.3, 7.2, 4.5, 9.6), 'X3': (-7.2, -2.3, 4.5, 9.6),
          'X4': (-7.2, -0.15, 0.05, 4.5), 'X5': (0.15, 7.2, 0.05, 4.5)}
AREAS = {x: [r3(-b), r3(-a), r3(c), r3(d)] for x, (a, b, c, d) in AREA_C.items()}
AREA_LBL = {'X1': 'X1 · TOP', 'X2': 'X2 · RIGHT WING', 'X3': 'X3 · LEFT WING', 'X4': 'X4 · LEFT LOW', 'X5': 'X5 · POST'}


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.9)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))       # point panel on the right
CAM_LPANEL = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))      # panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
CAM_HIGH = cam(COURT, pitch=58, safe=(0.04, 0.04, 0.12, 0.09))                         # near-overhead: the areas
CAM_HIGH_P = cam(COURT, pitch=58, safe=(0.04, 0.34, 0.12, 0.09))
CAM_CUT = cam((-7.0, 7.0, 0.2, 8.0), pitch=40, yaw=-8, safe=(0.05, 0.05, 0.13, 0.12))  # the cut through the lane
CAM_CUT_P = cam((-7.0, 7.0, 0.2, 8.0), pitch=40, yaw=-8, safe=(0.05, 0.34, 0.13, 0.12))
CAM_LANE = cam((-5.2, 1.6, 0.6, 7.2), pitch=34, yaw=-14, safe=(0.06, 0.06, 0.14, 0.12))  # the hand-off at the lane line
# V2 (C-053-4 / SYS-9): the region reaches the top (O1 at y 8.9 was cut at the bottom of the frame); bottom safe clears the legend
CAM_PAINT = cam((-3.6, 3.6, 0.0, 9.3), pitch=40, yaw=8, safe=(0.06, 0.06, 0.16, 0.12))   # high post / rim / rebounds
CAM_RIGHT = cam((-1.5, 7.3, 0.0, 9.4), pitch=38, yaw=10, safe=(0.05, 0.05, 0.13, 0.12))   # screen away / right corner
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
# matchup link: a thin translucent floor strip defender -> man that follows both bodies every frame (groupBand pair)
cov = lambda a, b, fr, to, color=WHITE: {'type': 'groupBand', 'ids': [a, b], 'color': color, 'w': 0.26, 'opacity': 0.5, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}
band = lambda ids, fr, to, color=GOLD: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 0.55, 'opacity': 0.22, 'from': fr, 'to': to}
rim = lambda fr, to, color=GOLD: {'type': 'protect', 'rim': True, 'rimR': 1.5, 'color': color, 'opacity': 0.3, 'from': fr, 'to': to}


def areas(fr, to, select=(), labels=True, stagger=0.0):
    o = {'type': 'zoneGrid', 'areas': AREAS, 'select': list(select), 'follow': 0.0, 'stagger': stagger, 'from': fr, 'to': to}
    if labels:
        o.update(labels=AREA_LBL, labelSize=0.42, labelsSelectedOnly=bool(select))
    return o


def mlinks(k, fr=None, to=None, color=GOLD, ids=DEF):
    """matchup links: one line defender -> his man for every 'man' assignment of play k (PLAY times pfrom / pto)"""
    out = []
    for x in ids:
        a = ASG[k].get(x) or []
        for i, (t, kind, tgt) in enumerate(a):
            if kind != 'man':
                continue
            te = a[i + 1][0] if i + 1 < len(a) else 99.0
            o = {'type': 'groupBand', 'ids': [x, tgt], 'color': color, 'w': 0.26, 'opacity': 0.5, 'pfrom': t + 0.05, 'pto': te}
            out.append(o)
    # window in global time (applied after conv): keep only inside [fr, to]
    for o in out:
        o['_gfr'], o['_gto'] = fr, to
    return out


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def calls(k, hold=1.3, skip=(), tone='gold'):
    return [ppin(c['player'], c['text'], c['t'], c['t'] + hold, tone) for c in CALLS[k] if c['text'] not in skip]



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
                gf, gt = o.pop('_gfr', None), o.pop('_gto', None)
                if gf is not None:
                    o['from'] = max(o.get('from') if o.get('from') is not None else t0, gf)
                if gt is not None:
                    o['to'] = min(o.get('to') if o.get('to') is not None else t1, gt)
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


    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    std = lambda fr=None, to=None: markers(fr, to)
    cg = M['cut-good']

    cg = M['cut-good']
    CAM_LEFT = cam((-7.3, 1.5, 0.0, 9.4), pitch=38, yaw=-10, safe=(0.05, 0.05, 0.13, 0.12))
    CAM_LEFT_P = cam((-7.3, 1.5, 0.0, 9.4), pitch=38, yaw=-10, safe=(0.05, 0.34, 0.13, 0.12))
    CAM_BASE = cam((-7.2, 7.2, 0.0, 9.3), pitch=44, yaw=0, safe=(0.05, 0.05, 0.16, 0.12))   # V2 (C-053-4): O1 / X1 in frame, nobody under the legend

    def lin(sid, t0, t1, play, p0, rate=0.9, cams=None, ov=(), scr=(), p1=None):
        """linear time map from play time p0 (rate <= 1, or ending at p1); clamps to the play's end (freeze)"""
        if p1 is not None:
            rate = min(1.0, max(0.0005, (p1 - p0) / max(0.05, t1 - t0)))
        pe = min(DUR[play], p0 + (t1 - t0) * rate)
        return clip(sid, t0, t1, play, [(t0, p0), (t1, max(pe, p0 + 0.0005))], cams, list(ov), list(scr), maxv=1.0)

    def frz(sid, t0, t1, play, pt, c, ov=(), scr=()):
        return clip(sid, t0, t1, play, [(t0, pt), (t1, pt + 0.0005)], [key(t0, c), key(t1, push(c, 0.96), 'linear')], list(ov), list(scr))

    allp = lambda k, fr, to, color=WHITE: passes(k, fr, to, color)
    end_of = lambda k: r3(S(k + 1) - 0.2)

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    g1 = M['g1']
    lin('00-open', t0, t1, 'g1', 0.2, 0.95, [key(0, CAM_INTRO), key(W(0, 'Now') - 0.3, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
        markers(W(0, 'Now') - 0.6, t1) + mlinks('g1', W(0, 'Now') - 0.2, t1) + calls('g1') + allp('g1', W(0, 'Now'), t1))
    item('intro', 0, W(0, 'Now') - 0.3, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE 2-3 MATCHUP', 'ZONE DEFENSE'],
         sub='Assignments. Exchanges. Screens.', code='E2AL-053')
    item('point', W(0, 'Every') - 0.2, t1 + 0.2, side='left', heading='The playbook', items=[
        {'text': 'Every assignment', 'at': r3(W(0, 'assignment') - 0.1)}, {'text': 'Every exchange', 'at': r3(W(0, 'exchange') - 0.1)},
        {'text': 'Every screen', 'at': r3(W(0, 'screen') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH1 STRUCTURE
    card(1, 'One 2-3 matchup, exact rules')   # V2 (SYS-11): no cross-reference
    t0, t1 = cut['ch1'], end_of(1)
    lin('01-playbook', t0, t1, 'cut-good', 0.3, 0.8, [key(t0, CAM_MAIN), key(t1, CAM_CUT)], std(t0, t1) + mlinks('cut-good', t0, t1) + calls('cut-good'))
    item('name', S(1), t1, text='THE MATCHUP ZONE DEFENSE', sub='The playbook: one 2-3 matchup, exact rules', kicker='ADVANCED')   # V2 (C-053-3)
    t0, t1 = end_of(1), end_of(2)
    lin('01-base', t0, t1, 'form', 0.0, p1=1.4, cams=[key(t0, CAM_HIGH), key(t1, push(CAM_HIGH, 0.96), 'linear')],
        ov=std(t0, t1) + [band(['X1', 'X2'], W(2, 'Two') - 0.1, t1), band(['X3', 'X4', 'X5'], W(2, 'three') - 0.1, t1)])
    item('caption', S(2), t1, text='THE BASE: A 2-3', sub='Two up top · three on the back line')
    t0, t1 = end_of(2), end_of(3)
    lin('01-zone', t0, t1, 'cut-zone', 0.3, 0.85, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        std(t0, t1) + allp('cut-zone', t0, t1) + [{'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X4', 'X5']], 'from': S(3), 'to': t1}])
    item('caption', S(3), t1, text='TRADITIONAL 2-3: GUARD SPACE', sub='The shape slides with the ball')
    t0, t1 = end_of(3), cut['ch2']
    fm = M['form']['match']
    lin('01-match', t0, t1, 'form', 1.2, p1=fm + 2.4, cams=[key(t0, CAM_HIGH_P), key(t1, CAM_HIGH_P)],
        ov=std(t0, t1) + mlinks('form', S(4), t1) + calls('form') + [areas(W(4, 'area') - 0.2, t1, labels=False)])
    item('point', S(4) - 0.1, t1 + 0.2, heading='The matchup', items=[
        {'text': 'Copies the offense', 'at': r3(W(4, 'copies') - 0.1)}, {'text': 'A man in your area', 'at': r3(W(4, 'man') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH2 RULES
    card(2, 'One coherent system, defined before we animate')
    t0, t1 = cut['ch2'], end_of(5)
    frz('02-system', t0, t1, 'form', M['form']['p_wing_c'] + 0.6, CAM_HIGH_P, std(t0, t1) + mlinks('form', t0, t1) + [areas(S(5), t1, labels=True)])
    item('caption', S(5), t1, text='THE E2A RULES', sub='One good answer, not the only one')
    RULES_ITEMS = []
    item('point', S(6) - 0.1, cut['ch3'] + 0.2, heading='The E2A 2-3 matchup', items=[
        {'text': '1 · Match the top', 'at': r3(S(6))}, {'text': '2 · Back line: inside out', 'at': r3(S(7))},
        {'text': '3 · Ball · line · paint', 'at': r3(S(8))}, {'text': '4 · Follow, then hand off', 'at': r3(S(9))},
        {'text': '5 · Switch off-ball screens by area', 'at': r3(W(9, 'five') - 0.1)}, {'text': '6 · Own the rim and the high post', 'at': r3(S(10))},
        {'text': '7 · Talk', 'at': r3(S(11)), 'tone': 'white'}])
    tw_ = M['twog']
    t0, tm, t1 = end_of(5), r3(W(6, 'Against', 1) - 0.2), end_of(6)
    lin('02-r1-two', t0, tm, 'twog', 0.2, 0.9, [key(t0, CAM_PANEL), key(tm, CAM_PANEL)], std(t0, tm) + mlinks('twog', S(6), tm, ids=['X1', 'X2']) + allp('twog', t0, tm))
    lin('02-r1-one', tm, t1, 'form', fm - 0.2, p1=fm + 2.0, cams=[key(tm, CAM_PANEL), key(t1, CAM_PANEL)],
        ov=std(tm, t1) + mlinks('form', tm, t1, ids=['X1', 'X2', 'X3']) + [ring('X3', W(6, 'steps') - 0.2, t1, GOLD, 1.0, True)],
        scr=[pin('X3', 'STEPS UP', W(6, 'steps') - 0.1, t1, 'gold')])
    t0, t1 = end_of(6), end_of(7)
    lin('02-r2', t0, t1, 'm3o2i', 0.2, 0.6, [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
        std(t0, t1) + mlinks('m3o2i', S(7), t1, ids=['X4', 'X5']) + [ring('X4', W(7, 'nearest') - 0.1, t1, GOLD, 1.0, True), ring('X5', W(7, 'nearest') - 0.1, t1, GOLD, 1.0, True)])
    ru = M['rules']
    t0, t1 = end_of(7), end_of(8)
    clip('02-r3', t0, t1, 'rules', [(t0, 0.4), (W(8, 'pressure') - 0.1, ru['p_wing_c'] + 0.1), (t1, ru['settled'] + 0.3)], [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         std(t0, t1) + allp('rules', t0, t1) + [ring('X2', W(8, 'pressure') - 0.1, t1, GOLD, 1.0, True), ring('X1', W(8, 'One') - 0.1, t1, WHITE, 1.0), ring('X4', W(8, 'Two') - 0.1, t1, GOLD, 1.0), rim(W(8, 'paint') - 0.2, t1)],
         [pin('X2', 'BALL', W(8, 'pressure'), t1, 'gold'), pin('X1', 'LINE', W(8, 'One'), t1, 'white'), pin('X4', 'PAINT', W(8, 'Two'), t1, 'gold')], maxv=0.9)
    sg = M['screen-good']
    t0, tm, t1 = end_of(8), r3(W(9, 'Rule', 1) - 0.15), end_of(9)
    clip('02-r4', t0, tm, 'cut-good', [(t0, cg['p_entry']), (tm, cg['lane'] + 0.6)], [key(t0, CAM_PANEL), key(tm, CAM_PANEL)],
         std(t0, tm) + mlinks('cut-good', t0, tm) + calls('cut-good'), maxv=0.9)
    clip('02-r5', tm, t1, 'screen-good', [(tm, sg['switch'] - 1.0), (t1, sg['screen'] + 1.6)], [key(tm, CAM_PANEL), key(t1, CAM_PANEL)],
         std(tm, t1) + mlinks('screen-good', tm, t1) + calls('screen-good'), maxv=1.0)
    hg = M['hp-good']
    t0, t1 = end_of(9), end_of(10)
    clip('02-r6', t0, t1, 'hp-good', [(t0, hg['flash'] - 0.3), (t1, hg['arrive'] + 0.6)], [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         std(t0, t1) + calls('hp-good') + [rim(W(10, 'rim') - 0.2, t1), ring('X5', W(10, 'high') - 0.2, t1, GOLD, 1.0, True)], maxv=0.9)
    t0, t1 = end_of(10), cut['ch3']
    frz('02-r7', t0, t1, 'form', fm + 0.6, CAM_PANEL, std(t0, t1) + mlinks('form', t0, t1),
        [pin('X1', 'BALL!', S(11), t1, 'gold'), pin('X3', 'GOT THREE!', W(11, 'match') - 0.1, t1, 'gold'), pin('X4', 'CORNER!', W(11, 'exchange') - 0.1, t1, 'gold')])

    # =========================================================================================== CH3 ALIGNMENTS
    card(3, 'Same rules, different sets')
    m5 = M['m5out']
    t0, t1 = cut['ch3'], end_of(12)
    lin('03-5out', t0, t1, 'm5out', 0.1, p1=m5['p_wing_c'] + 0.6, cams=[key(t0, CAM_HIGH), key(t1, CAM_HIGH)], ov=std(t0, t1) + mlinks('m5out', S(12), t1) + allp('m5out', t0, t1))
    item('name', S(12) - 0.1, t1, text='FIVE-OUT', sub='No post: X4 and X5 take the corners', kicker='ALIGNMENT 1')
    t0, t1 = end_of(12), end_of(13)
    clip('03-5out-skip', t0, t1, 'm5out', [(t0, m5['p_wing_c'] + 0.6), (W(13, 'skip') - 0.3, m5['p_skip'] - 0.05), (t1, m5['p_skip_c'] + 0.9)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + allp('m5out', t0, t1, GOLD) + [ring('X4', S(13), t1, GOLD, 1.0, True), rim(S(13), W(13, 'skip'))],
         [pin('X4', 'SINKS TO THE RIM', S(13) + 0.1, W(13, 'skip') - 0.1, 'gold'), pin('X4', 'CLOSES OUT SHORT', W(13, 'skip') + 0.4, t1, 'gold')], maxv=0.9)
    t0, t1 = end_of(13), end_of(14)
    lin('03-4o1i', t0, t1, 'm4o1i', 0.2, 0.85, [key(t0, CAM_HIGH), key(t1, CAM_HIGH)],
        std(t0, t1) + mlinks('m4o1i', S(14), t1) + allp('m4o1i', t0, t1) + [ring('X4', W(14, 'post') - 0.2, t1, GOLD, 1.0, True)])
    item('name', S(14) - 0.1, t1, text='FOUR-OUT, ONE-IN', sub='X4 the post · X3 and X5 the wings', kicker='ALIGNMENT 2')
    t0, t1 = end_of(14), end_of(15)
    lin('03-3o2i', t0, t1, 'm3o2i', 0.2, 0.85, [key(t0, CAM_HIGH), key(t1, CAM_HIGH)],
        std(t0, t1) + mlinks('m3o2i', S(15), t1) + allp('m3o2i', t0, t1) + [ring('X4', W(15, 'post') - 0.2, t1, GOLD, 1.0, True), ring('X5', W(15, 'post') - 0.2, t1, GOLD, 1.0, True)])
    item('name', S(15) - 0.1, t1, text='THREE-OUT, TWO-IN', sub='X4 and X5: one post each', kicker='ALIGNMENT 3')
    t0, t1 = end_of(15), cut['ch4']
    frz('03-balance', t0, t1, 'm3o2i', M['m3o2i']['p_left_c'] + 0.8, CAM_PANEL, std(t0, t1) + mlinks('m3o2i', t0, t1) + [rim(W(16, 'rim') - 0.2, t1)])
    item('point', S(16) - 0.1, t1 + 0.2, heading='One balance', items=[
        {'text': 'Five matched', 'at': r3(W(16, 'five') - 0.1)}, {'text': 'The rim protected', 'at': r3(W(16, 'rim') - 0.2)},
        {'text': 'Weak side in the paint', 'at': r3(W(16, 'weak') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH4 CUTTERS
    card(4, 'Follow, or transfer?')
    t0, t1 = cut['ch4'], end_of(18)
    clip('04-cut', t0, t1, 'cut-good', [(t0, 0.3), (W(17, 'passes') + 0.1, cg['p_entry'] + 0.1), (W(17, 'follows') + 0.1, cg['lane'] - 0.7), (S(18) - 0.1, cg['lane'] - 0.1),
                                        (W(18, 'Yours') + 0.3, cg['lane'] + 0.05), (W(18, 'Got') + 0.4, cg['lane'] + 0.4), (W(18, 'picks') + 0.2, cg['lane'] + 1.6), (t1, min(DUR['cut-good'], cg['fill'] + 0.3))],
         [key(t0, CAM_CUT), key(S(18) - 0.3, CAM_LANE), key(t1, CAM_CUT)],
         std(t0, t1) + allp('cut-good', t0, t1) + mlinks('cut-good', t0, t1) + calls('cut-good') + [areas(W(17, 'lane') - 0.3, W(18, 'Got') + 0.5, select=['X3', 'X4'], labels=False)],
         [pin('X3', 'FILLER', W(18, 'fills') - 0.2, t1, 'white')], maxv=0.9)
    item('badge', S(18) - 0.2, W(18, 'Got') + 0.6, text='SLOW MOTION')
    item('caption', W(18, 'back') - 0.2, t1, text='GO BACK · PICK UP THE FILLER')
    bc = M['basecut']
    t0, t1 = end_of(18), end_of(19)
    clip('04-base', t0, t1, 'basecut', [(t0, bc['run'] - 0.4), (W(19, 'follows') - 0.1, bc['lane'] - 1.0), (W(19, 'hands') + 0.2, bc['lane'] + 0.3), (t1, bc['lane'] + 2.0)],
         [key(t0, CAM_BASE), key(t1, CAM_BASE)], std(t0, t1) + mlinks('basecut', t0, t1) + calls('basecut') + [route('O4', bc['run'], bc['lane'] + 2.0, t0, t1, WHITE, True)], maxv=0.9)
    item('caption', S(19), t1, text='BASELINE CUT: THE BACK LINE OWNS THE BASELINE', sub='X4 follows across · X5 takes him · X4 takes the post')
    fl = M['flash']
    t0, t1 = end_of(19), end_of(20)
    clip('04-flash', t0, t1, 'flash', [(t0, fl['flash'] - 0.6), (W(20, 'defender') - 0.2, fl['arrive'] - 0.2), (t1, fl['arrive'] + 1.4)],
         [key(t0, CAM_MAIN), key(t1, CAM_PAINT)], std(t0, t1) + calls('flash') + mlinks('flash', t0, t1, ids=['X3']) + [ring('X3', S(20), t1, GOLD, 1.0, True), rim(S(20), t1)],
         [pin('X3', 'NO HAND-OFF: GOES WITH HIM', W(20, 'No') - 0.1, t1, 'gold')], maxv=0.9)
    t0, t1 = end_of(20), cut['ch5']
    frz('04-rule', t0, t1, 'cut-good', cg['lane'] + 0.05, CAM_LANE, std(t0, t1) + [areas(S(21), t1, select=['X3', 'X4'], labels=True)] + mlinks('cut-good', t0, t1))
    item('point', S(21) - 0.1, t1 + 0.2, heading='The cutter rule', items=[
        {'text': 'FOLLOW: he stays in your area', 'at': r3(W(21, 'Follow') - 0.05)}, {'text': 'FOLLOW: he cuts toward the ball', 'at': r3(W(21, 'toward') - 0.2)},
        {'text': "HAND OFF: he enters a teammate's area", 'at': r3(W(21, 'Hand') - 0.1)}, {'text': 'Only after the call', 'at': r3(W(21, 'after') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH5 SCREENS
    card(5, 'Off the ball: switch by area. On the ball: over the top.')
    bsc = M['bscreen']
    t0, t1 = cut['ch5'], end_of(22)
    clip('05-ball', t0, t1, 'bscreen', [(t0, 0.5), (W(22, 'top') + 0.1, bsc['bscreen_hit'] + 0.2), (W(22, 'shows') + 0.2, bsc['show'] + 0.4), (t1, bsc['p_wing_c'] + 0.5)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + calls('bscreen') + allp('bscreen', t0, t1) + [ring('X5', W(22, 'shows') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X1', 'OVER THE TOP', W(22, 'fights') - 0.1, W(22, 'shows') - 0.1, 'gold'), pin('X5', 'SHOW · RECOVER', W(22, 'shows') - 0.1, t1, 'gold')], maxv=0.85)
    pg = M['pin-good']
    t0, t1 = end_of(22), end_of(23)
    clip('05-pin', t0, t1, 'pin-good', [(t0, 0.4), (W(23, 'cutter') - 0.1, pg['switch'] - 0.2), (W(23, 'takes') + 0.3, pg['screen'] + 1.0), (t1, pg['p_wing_c'] + 0.4)],
         [key(t0, CAM_LEFT), key(t1, CAM_LEFT)], std(t0, t1) + calls('pin-good') + mlinks('pin-good', t0, t1) + allp('pin-good', t0, t1) + [route('O4', pg['screen'], pg['arrive'], t0, t1, WHITE, True)], maxv=0.9)
    item('caption', S(23), t1, text='PIN-DOWN: SWITCH BY AREA', sub='The wing takes the cutter · the corner stays with the screener')
    bl = M['bline']
    t0, t1 = end_of(23), end_of(24)
    # V3 (owner review 20 Dec, 2:56): X5 reads the cut early and beats the runner to the corner (line 24 re-recorded)
    clip('05-bline', t0, t1, 'bline', [(t0, bl['screen'] - 1.6), (W(24, 'reads') - 0.1, bl['read'] - 0.1), (W(24, 'beats') - 0.1, bl['corner'] - 0.4),
                                       (W(24, 'corner') + 0.2, bl['corner'] + 0.3), (t1, bl['p_corner_c'] + 0.4)],
         [key(t0, CAM_BASE), key(t1, CAM_BASE)], std(t0, t1) + calls('bline') + mlinks('bline', t0, t1) + [route('O4', bl['screen'] - 0.3, bl['switch'] + 3.4, t0, t1, WHITE, True),
                                                                                         ring('X5', W(24, 'reads') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X5', 'READS IT EARLY · BEATS HIM TO THE CORNER', W(24, 'reads'), W(24, 'X4', 0) - 0.1, 'gold'), pin('X4', 'STAYS HOME', W(24, 'X4', 0), t1, 'gold')], maxv=0.9)
    item('caption', S(24), t1, text='BASELINE SCREEN: READ IT EARLY', sub='X5 beats the runner to the corner · X4 stays home')
    t0, t1 = end_of(24), end_of(25)
    frz('05-read', t0, t1, 'pin-good', pg['screen'] + 0.8, CAM_LEFT_P, std(t0, t1) + mlinks('pin-good', t0, t1) + [ring('X3', S(25), t1, GOLD, 1.0, True), ring('X4', W(25, 'screened') - 0.1, t1, GOLD, 1.0, True)],
        [pin('X3', 'TAKES THE CUTTER', W(25, 'takes') - 0.1, W(25, 'screened') - 0.15, 'gold'), pin('X4', 'TAKES THE SCREENER', W(25, 'screened') - 0.1, t1, 'gold')])
    item('point', S(25) - 0.1, t1 + 0.2, heading='Every off-ball screen', items=[
        {'text': "Screener's defender: the cutter", 'at': r3(W(25, 'takes') - 0.1)}, {'text': 'Screened defender: the screener', 'at': r3(W(25, 'screened') - 0.1)},
        {'text': 'Nobody chases', 'at': r3(W(25, 'Nobody') - 0.1), 'tone': 'white'}])
    t0, t1 = end_of(25), cut['ch6']
    lin('05-early', t0, t1, 'screen-good', sg['switch'] - 0.9, 0.8, [key(t0, CAM_RIGHT), key(t1, CAM_RIGHT)], std(t0, t1) + calls('screen-good') + mlinks('screen-good', t0, t1))
    item('caption', S(26), t1, text='THE CALL COMES BEFORE THE SCREEN')

    # =========================================================================================== CH6 HIGH POST / INTERIOR
    card(6, 'The high post and the rim are always owned')
    hl = M['hilo-good']
    t0, t1 = cut['ch6'], end_of(27)
    clip('06-catch', t0, t1, 'hilo-good', [(t0, 0.6), (W(27, 'catches') + 0.1, hl['p_hp_c']), (t1, hl['p_hp_c'] + 0.35)], [key(t0, CAM_MAIN), key(t1, CAM_PAINT)],
         std(t0, t1) + allp('hilo-good', t0, t1) + calls('hilo-good') + [ring('X5', W(27, 'defender') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X5', 'TIGHT · BETWEEN BALL AND RIM', W(27, 'tight') - 0.1, t1, 'gold')], maxv=0.9)
    t0, t1 = end_of(27), end_of(28)
    clip('06-drop', t0, t1, 'hilo-good', [(t0, hl['p_hp_c'] + 0.35), (t1, hl['drop'] + 0.5)], [key(t0, CAM_PAINT), key(t1, CAM_PAINT)],
         std(t0, t1) + [ring('X1', S(28), t1, GOLD, 1.0, True), ring('X3', S(28), t1, GOLD, 1.0, True), ring('X4', W(28, 'back') - 0.1, t1, GOLD, 1.0)],
         [pin('X1', 'IN THE LANE', S(28) + 0.1, t1, 'gold')], maxv=0.5)
    t0, t1 = end_of(28), end_of(29)
    # V3 (owner review 20 Dec, 3:30): the high-low without giving up a three. X4 closes the passing line on the high side,
    # X3 (top defender on X4's side) sits in the gap ready to hit the catch, X2 stays home on his shooter (line 29 re-recorded)
    clip('06-hilo', t0, t1, 'hilo-good', [(t0, hl['drop'] + 0.5), (W(29, 'X4') - 0.1, hl['set'] + 0.1), (t1, hl['p_out'] - 0.1)], [key(t0, CAM_PAINT), key(t1, CAM_PAINT)],
         std(t0, t1) + calls('hilo-good') + [ring('O4', W(29, 'seals') - 0.3, W(29, 'X4') - 0.1, WHITE, 1.0),
                                              ring('X4', W(29, 'X4') - 0.1, t1, GOLD, 1.0, True), ring('X3', W(29, 'X3') - 0.1, t1, GOLD, 1.0, True),
                                              ring('X2', W(29, 'X2') - 0.1, t1, GOLD, 1.0, True), cov('X2', 'O2', W(29, 'X2') - 0.1, t1, GOLD)],
         [pin('X4', 'HIGH SIDE · CLOSES THE LINE', W(29, 'X4') - 0.1, t1, 'gold'), pin('X3', 'READY TO HIT THE CATCH', W(29, 'X3') - 0.1, t1, 'gold'),
          pin('X2', 'STAYS HOME · NO OPEN THREE', W(29, 'X2') - 0.1, t1, 'gold')], maxv=0.5)
    item('badge', S(29) - 0.1, t1, text='SLOW MOTION')
    t0, t1 = end_of(29), cut['ch7']
    lin('06-jobs', t0, t1, 'hilo-good', hl['p_out'] - 0.1, p1=DUR['hilo-good'], cams=[key(t0, CAM_PANEL), key(t1, CAM_PANEL)], ov=std(t0, t1) + allp('hilo-good', t0, t1))
    item('point', S(30) - 0.1, t1 + 0.2, heading='Five jobs', items=[
        {'text': 'Pressure the ball', 'at': r3(W(30, 'ball') - 0.1)}, {'text': 'Deny the high post', 'at': r3(W(30, 'post') - 0.3)},
        {'text': 'Deny the high-low', 'at': r3(W(30, 'highlow') - 0.1)}, {'text': 'Cover the rim', 'at': r3(W(30, 'rim') - 0.1)},
        {'text': 'Guard the skip', 'at': r3(W(30, 'skip') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH7 RECOVERY
    card(7, 'Stop the ball. Rotate. Recover. Re-match.')
    pn = M['pen-good']
    t0, t1 = cut['ch7'], end_of(31)
    clip('07-drive', t0, t1, 'pen-good', [(t0, pn['drive'] - 1.2), (W(31, 'steps') - 0.1, pn['help'] - 0.4), (t1, pn['help'] + 0.3)], [key(t0, CAM_RIGHT), key(t1, CAM_RIGHT)],
         std(t0, t1) + calls('pen-good') + [route('O2', pn['drive'], pn['help'], t0, t1, WHITE), ring('X5', W(31, 'nearest') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X5', 'STOPS THE BALL', W(31, 'stops') - 0.1, t1, 'gold')], maxv=0.9)
    t0, t1 = end_of(31), end_of(32)
    clip('07-rotate', t0, t1, 'pen-good', [(t0, pn['help'] + 0.3), (W(32, 'kickout') - 0.2, pn['p_kick']), (t1, pn['p_rev_c'] + 0.5)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + calls('pen-good') + allp('pen-good', t0, t1) + mlinks('pen-good', W(32, 'match') - 0.2, t1) + [ring('X4', S(32), W(32, 'kickout'), GOLD, 1.0, True), ring('X3', S(32), W(32, 'kickout'), GOLD, 1.0, True)],
         [pin('X4', 'ROTATES TO THE POST', S(32) + 0.1, W(32, 'kickout') - 0.1, 'gold')], maxv=0.9)
    item('caption', W(32, 'kickout') - 0.2, t1, text='ON THE KICK-OUT: RECOVER AND MATCH AGAIN')
    t0, t1 = end_of(32), end_of(33)
    lin('07-man', t0, t1, 'g1', g1['fill1'] - 0.5, 0.85, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + mlinks('g1', t0, t1, color=WHITE))
    item('caption', S(33), t1, text='IT LOOKS LIKE MAN-TO-MAN')
    t0, t1 = end_of(33), cut['ch8']
    frz('07-zone', t0, t1, 'g1', g1['p3_c'] + 0.3, CAM_HIGH_P, std(t0, t1) + mlinks('g1', t0, t1) + [areas(W(34, 'Areas') - 0.2, t1, labels=False), rim(W(34, 'rim') - 0.2, t1)])
    item('point', S(34) - 0.1, t1 + 0.2, heading='The zone never leaves', items=[
        {'text': 'Areas are filled', 'at': r3(W(34, 'Areas') - 0.1)}, {'text': 'The weak side sinks', 'at': r3(W(34, 'weak') - 0.1)},
        {'text': 'The rim is protected', 'at': r3(W(34, 'rim') - 0.2)}, {'text': 'In doubt: find your man, call him', 'at': r3(W(34, 'doubt') - 0.2), 'tone': 'white'}])

    # =========================================================================================== CH8 COUNTERS
    card(8, 'The offense adjusts. So do we.')
    ov_ = M['ovl']
    t0, t1 = cut['ch8'], end_of(35)
    lin('08-ovl', t0, t1, 'ovl', 0.3, p1=ov_['sink'] + 1.2, cams=[key(t0, CAM_HIGH), key(t1, CAM_HIGH)],
        ov=std(t0, t1) + mlinks('ovl', S(35), t1) + allp('ovl', t0, t1) + [ring('X1', W(35, 'slides') - 0.2, t1, GOLD, 1.0), ring('X3', W(35, 'holds') - 0.2, t1, GOLD, 1.0, True)],
        scr=[pin('X3', 'HOLDS THE WEAK SIDE', W(35, 'holds') - 0.1, t1, 'gold')])
    item('name', S(35) - 0.1, W(35, 'slides') - 0.2, text='OVERLOAD', sub='Four on one side', kicker='COUNTER 1')
    t0, t1 = end_of(35), end_of(36)
    clip('08-skip', t0, t1, 'ovl', [(t0, ov_['sink'] + 1.2), (W(36, 'skip') - 0.1, ov_['p_skip'] - 0.1), (t1, ov_['p_skip_c'] + 1.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + allp('ovl', t0, t1, GOLD) + calls('ovl') + [ring('X3', S(36), t1, GOLD, 1.0, True)], [pin('X3', 'SHORT · UNDER CONTROL', W(36, 'short') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', W(36, 'everyone') - 0.2, t1, text='EVERYONE MOVES ON THE AIR')
    qk = M['quick']
    t0, t1 = end_of(36), end_of(37)
    clip('08-quick', t0, t1, 'quick', [(t0, 0.4), (W(37, 'jumps') - 0.1, qk['p1'] + 0.3), (t1, qk['lane1'] + 1.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + calls('quick') + allp('quick', t0, t1) + mlinks('quick', t0, t1, ids=['X1', 'X4']) + [route('O1', qk['p1'], qk['lane1'] + 0.8, t0, t1, WHITE, True), ring('X1', S(37), t1, GOLD, 1.0, True)],
         [pin('X1', 'JUMP TO THE BALL', W(37, 'jumps') - 0.1, t1, 'gold')], maxv=0.7)
    item('caption', W(37, 'behind') - 0.3, t1, text='CUT BEHIND HIM')   # V2 (SYS-7): readable in 1.5 s
    st_ = M['stag-good']
    t0, t1 = end_of(37), end_of(38)
    clip('08-stag', t0, t1, 'stag-good', [(t0, st_['s1'] - 0.5), (t1, st_['p_top_c'] + 0.2)], [key(t0, CAM_LEFT), key(t1, CAM_LEFT)],
         std(t0, t1) + calls('stag-good') + mlinks('stag-good', t0, t1) + [route('O4', st_['s1'] + 0.3, st_['arrive'], t0, t1, WHITE, True)], maxv=1.0)
    item('caption', S(38), t1, text='CONSECUTIVE SCREENS', sub='One call and one switch per screen')
    sb = M['stag-bad']
    t0, t1 = end_of(38), cut['ch9']
    clip('08-stag-bad', t0, t1, 'stag-bad', [(t0, sb['s2_hit'] - 1.0), (t1, min(DUR['stag-bad'], sb['shot'] + 1.0))], [key(t0, CAM_LEFT), key(t1, CAM_LEFT)],
         std(t0, t1) + calls('stag-bad') + allp('stag-bad', t0, t1, RED) + [ring('O4', W(39, 'shooter') - 0.2, t1, RED, 1.0, True), ring('X3', S(39), t1, RED, 1.0)], maxv=1.0)
    item('caption', S(39), t1, text='ONE MISSED CALL = AN OPEN SHOOTER', tone='red')

    # =========================================================================================== CH9 COMMON MISTAKES
    card(9, 'Mistake → the right way')
    pg_ = M['pin-good']
    MI = [(40, 'formbad', (M['formbad']['match'] - 0.2, M['formbad']['shot'] + 0.4), 'UNCLEAR ASSIGNMENTS', 'form', (fm - 0.2, fm + 3.4), 'COUNT · CALL · INSIDE OUT', (['O4'], ['X4']), CAM_HIGH),
          (41, 'cut-double', (M['cut-double']['lane'] - 0.6, M['cut-double']['shot'] + 0.4), 'TWO DEFENDERS ON ONE CUTTER', 'cut-good', (cg['lane'] - 0.5, cg['lane'] + 3.0), 'ONE TAKES HIM · ONE GOES BACK', (['O4'], ['X3']), CAM_CUT),
          (42, 'hilo-bad', (M['hilo-bad']['p_hp'] - 0.2, M['hilo-bad']['layup'] + 0.5), 'LOSING THE HIGH-LOW', 'hilo-good', (hl['p_hp'] - 0.2, hl['p_out_c'] + 0.4), 'X4 CLOSES THE LINE · X3 READY · X2 HOME', (['O4', 'X4'], ['X4', 'X3', 'X2']), CAM_PAINT),   # V3
          (43, 'pin-nocall', (M['pin-nocall']['screen'] - 0.6, M['pin-nocall']['shot'] + 0.4), 'NO CALL ON THE SCREEN', 'pin-good', (pg_['switch'] - 0.8, pg_['p_wing_c'] + 0.4), 'CALL IT EARLY · SWITCH BY AREA', (['O4'], ['X3']), CAM_LEFT),
          (44, 'chase', (M['chase']['lane'] - 0.5, M['chase']['shot'] + 0.4), 'EXCESSIVE CHASING', 'cut-good', (cg['lane'] - 0.5, cg['fill'] + 0.3), 'HAND HIM OFF · GO BACK TO YOUR AREA', (['O4'], ['X3']), CAM_CUT),
          (45, 'pen-bad', (M['pen-bad']['drive'] - 0.2, M['pen-bad']['shot'] + 0.4), 'NO RECOVERY AFTER THE DRIVE', 'pen-good', (pn['p_kick'] - 0.6, pn['rematch'] + 0.3), 'RECOVER · MATCH AGAIN', (['O4'], ['X4']), CAM_MAIN),
          (46, 'rebwrong', (M['rebwrong']['shot'] - 0.3, M['rebwrong']['putback'] + 0.9), 'WRONG REBOUNDING ASSIGNMENTS', 'reb-good', (M['reb-good']['shot'] + 0.3, DUR['reb-good']), 'BOX OUT YOUR OWN MAN', (['O4'], ['X4']), CAM_PAINT)]
    for i, (k, bad, (pb0, pb1), txt, good, (pg0, pg1), fix, (rb, rgd), cm) in enumerate(MI):
        a = cut['ch9'] if i == 0 else r3(S(k) - 0.2)
        gc = r3(Ee(k) + 0.6)          # V3: the spoken fix (line 54 + i) starts 0.6 s later, under THE RIGHT WAY
        b = r3(S(k + 1) - 0.2) if k < 46 else cut['ch10']
        sb_ = max(a + 0.1, S(k) - 0.2)
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, pb0), (sb_, pb0 + 0.001), (gc, min(pb1, pb0 + 0.001 + (gc - sb_) * 0.95))], [key(a, cm), key(gc, cm)],
             std(a, gc) + passes(bad, a, gc, RED) + [ring(p, S(k), gc, RED, 1.0, True) for p in rb] + calls(bad), maxv=1.0)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg0), (b, min(pg1, pg0 + (b - gc) * 0.95))], [key(gc, cm), key(b, cm)],
             std(gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0, True) for p in rgd] + calls(good) + mlinks(good, gc, b), maxv=1.0)
        item('verdict', sb_ + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', sb_ + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    card(10, 'Three possessions: game speed, then the replay')
    # possession 1: game speed under line 47 + its pause, replay (slow) under line 48
    t0, t1 = cut['ch10'], r3(S(48) - 0.2)
    lin('10-g1-speed', t0, t1, 'g1', 0.0, 1.0, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + allp('g1', t0, t1))
    item('badge', S(47), t1, text='GAME SPEED')
    item('name', S(47) - 0.1, S(47) + 3.2, text='POSSESSION 1', sub='Continuous cutting', kicker='GAME SITUATION')
    t0, t1 = r3(S(48) - 0.2), r3(Ee(48) + 0.4)
    # V3 (owner review 20 Dec, chapter 10): line 48 re-recorded; the top defender hands off and goes straight back up
    clip('10-g1-replay', t0, t1, 'g1', [(t0, g1['p1'] - 0.2), (W(48, 'followed') + 0.1, g1['lane1'] - 0.2), (W(48, 'handed') + 0.3, g1['lane1'] + 0.9),
                                        (W(48, 'top') - 0.1, g1['lane1'] + 1.6), (W(48, 'rim') - 0.4, g1['lane2'] + 0.6), (t1, g1['lane2'] + 1.4)],
         [key(t0, CAM_CUT), key(t1, CAM_CUT)], std(t0, t1) + mlinks('g1', t0, t1) + calls('g1') + [rim(W(48, 'rim') - 0.3, t1),
         ring('X1', W(48, 'top') - 0.1, W(48, 'rim') - 0.4, GOLD, 1.0, True)],
         [pin('X1', 'HANDS OFF · BACK UP TOP', W(48, 'top') - 0.1, W(48, 'rim') - 0.4, 'gold')], maxv=0.9)
    item('badge', S(48) - 0.1, t1, text='REPLAY')
    # possession 2: game speed in the pause after 48, replay under 49
    g2 = M['g2']
    t0, t1 = r3(Ee(48) + 0.4), r3(S(49) - 0.2)
    lin('10-g2-speed', t0, t1, 'g2', max(0.0, DUR['g2'] - (t1 - t0) - 0.3), 1.0, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + allp('g2', t0, t1))
    item('badge', t0 + 0.1, t1, text='GAME SPEED')
    item('name', t0 + 0.1, t0 + 3.2, text='POSSESSION 2', sub='Screening actions', kicker='GAME SITUATION')
    t0, t1 = r3(S(49) - 0.2), r3(Ee(49) + 0.4)
    clip('10-g2-replay', t0, t1, 'g2', [(t0, g2['switch'] - 0.8), (W(49, 'area') + 0.2, g2['pin'] + 1.4), (W(49, 'ball') - 0.2, g2['use'] - 0.2), (W(49, 'show') + 0.2, g2['show'] + 0.3), (t1, g2['recover'] + 1.0)],
         [key(t0, CAM_LEFT), key(W(49, 'ball') - 0.3, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + mlinks('g2', t0, t1) + calls('g2'), maxv=0.9)
    item('badge', S(49) - 0.1, t1, text='REPLAY')
    # possession 3: game speed in the pause after 49, replay under 50
    g3 = M['g3']
    t0, t1 = r3(Ee(49) + 0.4), r3(S(50) - 0.2)
    lin('10-g3-speed', t0, t1, 'g3', max(0.0, DUR['g3'] - (t1 - t0) - 0.2), 1.0, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + allp('g3', t0, t1))
    item('badge', t0 + 0.1, t1, text='GAME SPEED')
    item('name', t0 + 0.1, t0 + 3.2, text='POSSESSION 3', sub='Penetration and reversal', kicker='GAME SITUATION')
    t0, t1 = r3(S(50) - 0.2), end_of(50)
    clip('10-g3-replay', t0, t1, 'g3', [(t0, g3['drive'] - 0.2), (W(50, 'rotate') - 0.1, g3['help']), (W(50, 'recover') + 0.1, g3['p_kick_c']), (t1, g3['rematch'] + 0.4)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std(t0, t1) + mlinks('g3', W(50, 'match') - 0.3, t1) + calls('g3') + allp('g3', t0, t1), maxv=0.9)
    item('badge', S(50) - 0.1, t1, text='REPLAY')
    # comparison table + closing
    cut['summary'] = end_of(50)
    cut['outro'] = r3(S(53) - 0.3)
    t0, t1 = cut['summary'], end_of(51)
    frz('10-compare', t0, t1, 'form', fm + 2.0, CAM_MAIN)
    item('table', t0 + 0.05, t1 + 0.1, heading='TRADITIONAL 2-3  ·  E2A 2-3 MATCHUP', cols=[{'text': 'TRADITIONAL 2-3', 'at': r3(W(51, 'traditional') - 0.1)}, {'text': '2-3 MATCHUP', 'at': r3(W(51, 'matchup') - 0.1)}],
         rows=[{'label': 'You guard', 'at': r3(W(51, 'guards') - 0.1), 'cells': ['Space', 'A man in your area']},
               {'label': 'The shape', 'at': r3(W(51, 'slides') - 0.3), 'cells': ['Fixed 2-3, slides', 'Copies the set']},
               {'label': 'Cutters', 'at': r3(W(51, 'hands') - 0.1), 'cells': ['Pass through areas', 'Followed, then handed off']},
               {'label': 'Off-ball screens', 'at': r3(W(51, 'call') - 0.2), 'cells': ['Zone spots', 'Switch by area, called early']},
               {'label': 'Rebounding', 'at': r3(W(51, 'call') + 0.1), 'cells': ['Find a body', 'Box out your man']}], hi=[1])
    t0, t1 = end_of(51), cut['outro']
    lin('10-close', t0, t1, 'g1', g1['lane1'] - 0.6, 0.85, [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std(t0, t1) + mlinks('g1', t0, t1) + calls('g1'))
    item('summary', t0 + 0.05, t1 + 0.4, heading='ONE SYSTEM AMONG MANY', items=[
        {'text': 'MATCH THE TOP · BACK LINE INSIDE OUT', 'at': r3(S(52))}, {'text': 'FOLLOW · CALL · HAND OFF', 'at': r3(W(52, 'Choose') - 0.1)},
        {'text': 'SWITCH OFF-BALL SCREENS BY AREA', 'at': r3(W(52, 'rules') - 0.1)}, {'text': 'OWN THE RIM AND THE HIGH POST', 'at': r3(W(52, 'Make') - 0.1)},
        {'text': 'SAY IT OUT LOUD', 'at': r3(W(52, 'say') - 0.1)}])
    clip('11-end', t1, END, 'g1', [(t1, DUR['g1']), (END, DUR['g1'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 2-3 MATCHUP'})
    item('bug', W(0, 'Now'), cut['outro'])
    item('progress', W(0, 'Now'), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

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
    ep = {'id': 'e2al-053-2-3-matchup-zone-defense', 'title': 'E2A LEARN 053 - The 2-3 Matchup Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'CUT': CAM_CUT, 'LANE': CAM_LANE, 'PAINT': CAM_PAINT, 'RIGHT': CAM_RIGHT, 'HIGH': CAM_HIGH, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    _fit = os.path.join(D, 'e2al053.fit.words.json')
    ap.add_argument('--words', default=_fit if os.path.exists(_fit) else os.path.join(D, 'e2al053.est.words.json'))
    ap.add_argument('--voice', default='e2al053/voice.wav')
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
