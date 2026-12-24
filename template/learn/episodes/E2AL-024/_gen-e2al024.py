#!/usr/bin/env python3
"""E2A LEARN 024 - The Matchup Zone Defense (E2AL-024). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components: matchup links
(covLink, one per man assignment from learnMeta.matchup.assign), the area grid (zoneGrid, static areas), groupBand,
protect (rim), passDash, rings, pins (the calls YOURS! / GOT HIM! / SWITCH!) and the Learn items.

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (ONE Nathaniel take,
_voice.py -> e2al024.fit.words.json, pauses.json). No spoken chapter titles: each chapter card sits in a >= 2.4 s
pause before the chapter's first line. Common Mistakes: the mistake plays under its line (MISTAKE #N), the correct
version in the 4 s pause after it (THE RIGHT WAY).

Plays: plays.py (learn/lib/matchup.py, shared with E2AL-023: the E2A 2-3 match-up).

  python3 learn/episodes/E2AL-024/_gen-e2al024.py --out /tmp/e2al24/props.json --meta /tmp/e2al24/meta.json \
      [--voice e2al024/mix.final.wav]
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
PL = {k.replace('e2al24-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
ASG = {k: ((p.get('learnMeta') or {}).get('matchup') or {}).get('assign') or {} for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'What is a matchup zone?', 'Initial defensive formation', 'Matching offensive players',
            'Individual and zonal responsibilities', 'Defending offensive cuts', 'Passing players between defenders',
            'Defending screens', 'Protecting the high post', 'Defending ball reversals', 'Defensive rebounding',
            'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 8, 11, 15, 19, 23, 27, 31, 34, 37, 40, 46]   # first script line of each chapter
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
# V2 (QA V-OUTLET-OFFSCREEN): the paint camera also keeps the point guard O1 (y 8.9) in frame (was y <= 6.6: O1 cut at the bottom)
CAM_PAINT = cam((-3.6, 3.6, 0.0, 9.4), pitch=36, yaw=8, safe=(0.06, 0.06, 0.14, 0.12))   # high post / rim / rebounds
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

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    gL, gP = W(0, 'looks'), W(0, 'plays')
    clip('00-open', t0, t1, 'cut-good', [(t0, 0.3), (gL - 0.2, 0.9), (gP - 0.1, cg['lane'] - 0.35), (W(0, 'hard') + 0.3, cg['lane'] + 0.6), (t1, cg['lane'] + 2.6)],
         [key(0, CAM_INTRO), key(gL - 0.3, CAM_CUT), key(t1, push(CAM_CUT, 0.97), 'linear')],
         markers(gL - 0.6, t1) + [areas(gL - 0.2, gP - 0.1, labels=False)] + mlinks('cut-good', gP - 0.1, t1) + calls('cut-good'), maxv=0.9)
    item('intro', 0, gL - 0.4, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE MATCHUP', 'ZONE DEFENSE'],
         sub='A man and an area for every defender.', code='E2AL-024')
    item('point', gL - 0.2, t1 + 0.2, side='left', heading='The matchup zone', items=[
        {'text': 'Looks like a zone', 'at': r3(gL - 0.1)}, {'text': 'Plays like man-to-man', 'at': r3(gP - 0.1)},
        {'text': 'Hard to read', 'at': r3(W(0, 'hard') - 0.2), 'tone': 'white'}])

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'Complements: How to Attack a Matchup Zone')      # V2 (SYS-11): cite the other video by its title
    t0, t1 = cut['ch1'], r3(S(2) - 0.2)
    clip('01-attack', t0, t1, 'cut-nocall', [(t0, 0.2), (t1, 0.2 + (t1 - t0) * 0.85)], [key(t0, CAM_MAIN), key(t1, CAM_CUT)],
         std(t0, t1) + passes('cut-nocall', t0, t1), maxv=0.9)
    # V2 (SYS-11): the voice line is now "We attacked it." (the "In lesson twenty-three," opening was cut from the take):
    # the cited video's title is on screen while it plays (from "it.": the ball crosses the bottom strip just before)
    item('caption', W(1, 'it.') - 0.05, W(1, 'Now') - 0.1, text='HOW TO ATTACK A MATCHUP ZONE', sub='Now: we build the defense')
    t0, t1 = r3(S(2) - 0.2), r3(S(3) - 0.2)
    clip('01-system', t0, t1, 'form', [(t0, 0.0), (t1, 1.4)], [key(t0, CAM_HIGH), key(t1, push(CAM_HIGH, 0.96), 'linear')],
         std(t0, t1) + [band(['X1', 'X2'], W(2, 'E2A') - 0.2, t1), band(['X3', 'X4', 'X5'], W(2, 'E2A'), t1)])
    item('name', S(2), t1, text='THE E2A 2-3 MATCHUP', sub='One system. One set of rules.', kicker='OUR VARIANT')
    t0, t1 = r3(S(3) - 0.2), cut['ch2']
    fm = M['form']['match']
    clip('01-rules', t0, t1, 'form', [(t0, 1.4), (W(3, 'man') - 0.1, fm), (W(3, 'area') + 0.3, fm + 1.2), (t1, fm + 2.8)],
         [key(t0, CAM_HIGH_P), key(t1, CAM_HIGH_P)],
         std(t0, t1) + mlinks('form', W(3, 'man') - 0.1, t1) + [areas(W(3, 'area') - 0.1, t1, labels=False)])
    item('point', S(3) - 0.1, t1 + 0.2, heading='Every defender has', items=[
        {'text': 'A man', 'at': r3(W(3, 'man') - 0.05)}, {'text': 'An area', 'at': r3(W(3, 'area') - 0.05)},
        {'text': 'The same rules', 'at': r3(W(3, 'same') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH2 WHAT IS A MATCHUP ZONE
    card(2, 'Zone, man-to-man, or both?')
    cz = M['cut-zone']
    t0, t1 = cut['ch2'], r3(S(5) - 0.2)
    clip('02-zone', t0, t1, 'cut-zone', [(t0, 0.3), (t1, min(DUR['cut-zone'], 0.3 + (t1 - t0) * 0.85))], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + passes('cut-zone', t0, t1) + [{'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X4', 'X5']], 'from': W(4, 'zone') - 0.1, 'to': t1}],
         [pin('O3', 'NOBODY FOLLOWS', W(4, 'moves') - 0.1, t1, 'white')], maxv=0.9)
    item('caption', S(4), t1, text='ZONE: GUARD SPACE', sub='The ball moves, the shape moves')
    t0, t1 = r3(S(5) - 0.2), r3(S(6) - 0.2)
    clip('02-man', t0, t1, 'cut-man', [(t0, 0.8), (t1, 0.8 + (t1 - t0) * 0.85)], [key(t0, CAM_CUT), key(t1, CAM_CUT)],
         std(t0, t1) + [cov(x, 'O' + x[1], t0, t1, WHITE) for x in DEF] + [ring('X3', t0 + 0.2, t1, WHITE, 1.0)],
         [pin('X3', 'FOLLOWS HIM EVERYWHERE', W(5, 'wherever') - 0.3, t1, 'white')], maxv=0.9)
    item('caption', S(5), t1, text='MAN-TO-MAN: GUARD ONE PLAYER')
    t0, t1 = r3(S(6) - 0.2), r3(S(7) - 0.2)
    clip('02-matchup', t0, t1, 'cut-good', [(t0, 0.5), (W(6, 'leaves') - 0.1, cg['lane'] - 0.3), (W(6, 'on') + 0.4, cg['lane'] + 0.5), (t1, min(DUR['cut-good'], cg['lane'] + 0.5 + (t1 - W(6, 'on') - 0.4) * 0.9))],
         [key(t0, CAM_CUT), key(t1, CAM_CUT)],
         std(t0, t1) + mlinks('cut-good', t0, t1) + calls('cut-good') + [areas(W(6, 'area') - 0.2, W(6, 'leaves') + 0.8, select=['X3', 'X4'], labels=False)], maxv=0.9)
    item('caption', S(6), t1, text='MATCHUP: BOTH', sub='Your player, in your area. He leaves: pass him on.')
    t0, t1 = r3(S(7) - 0.2), cut['ch3']
    st = M['rules']['settled']
    clip('02-freeze', t0, t1, 'rules', [(t0, st), (t1, st + 0.0005)], [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.95), 'linear')],
         std(t0, t1) + [ring('X2', S(7), t1, GOLD, 1.0, True), rim(W(7, 'Zone') - 0.1, t1)],
         [pin('X2', 'MAN ON THE BALL', S(7), t1, 'gold')])
    item('badge', S(7) - 0.1, t1, text='FREEZE')
    item('point', S(7) - 0.1, t1 + 0.2, heading='The matchup zone', items=[
        {'text': 'Man on the ball', 'at': r3(S(7))}, {'text': 'Zone behind it', 'at': r3(W(7, 'Zone') - 0.05)}])

    # =========================================================================================== CH3 INITIAL FORMATION
    card(3, 'Everyone starts in a 2-3')
    t0, t1 = cut['ch3'], cut['ch4']
    clip('03-form', t0, t1, 'form', [(t0, 0.0), (S(10), 1.0), (t1, 1.45)], [key(t0, CAM_HIGH), key(S(9) - 0.3, CAM_HIGH_P), key(t1, CAM_HIGH_P)],
         std(t0, t1) + [band(['X1', 'X2'], W(8, 'X1') - 0.1, S(9) - 0.2), band(['X3', 'X4', 'X5'], W(8, 'X3') - 0.1, S(9) - 0.2),
                        areas(S(9) - 0.2, S(10) - 0.2, stagger=0.35)] + [ring(o, S(10), t1, WHITE, 0.9) for o in OFF])
    item('point', S(9) - 0.1, S(10) - 0.2, heading='Every defender owns an area', items=[
        {'text': 'Guards: the top', 'at': r3(W(9, 'guards') - 0.05)}, {'text': 'Back line: the sides', 'at': r3(W(9, 'sides') - 0.1)},
        {'text': 'The paint and the baseline', 'at': r3(W(9, 'paint') - 0.1)}])
    item('caption', S(10), t1, text='READ THE OFFENSE BEFORE THE FIRST PASS')

    # =========================================================================================== CH4 MATCHING
    card(4, 'Copy the offense. Count. Talk.')
    tw_ = M['twog']
    t0, t1 = cut['ch4'], r3(S(12) - 0.2)
    clip('04-twog', t0, t1, 'twog', [(t0, 0.2), (t1, min(DUR['twog'], 0.2 + (t1 - t0) * 0.95))], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + mlinks('twog', W(11, 'X1') - 0.1, t1) + passes('twog', t0, t1) + [band(['X3', 'X4', 'X5'], W(11, 'back') - 0.2, t1)], maxv=1.0)
    item('name', S(11) - 0.1, S(12) - 0.3, text='TWO GUARDS', sub='Nothing changes: the back line stays a 2-3', kicker='READ THE SET')
    t0, t1 = r3(S(12) - 0.2), r3(S(14) - 0.2)
    clip('04-onegd', t0, t1, 'form', [(t0, 0.9), (W(12, 'copy') - 0.1, fm - 0.2), (W(12, 'point') + 0.2, fm + 0.3), (W(12, 'right') + 0.4, fm + 0.8),
                                      (W(12, 'steps') + 0.5, fm + 1.6), (S(13), fm + 1.9), (W(13, 'corner') + 0.3, fm + 2.6), (t1, fm + 3.4)],
         [key(t0, CAM_HIGH), key(t1, CAM_HIGH)],
         std(t0, t1) + calls('form') + [cov('X1', 'O1', W(12, 'point') - 0.2, t1, GOLD), cov('X2', 'O2', W(12, 'right') - 0.1, t1, GOLD),
                                         cov('X3', 'O3', W(12, 'left') - 0.1, t1, GOLD), cov('X4', 'O4', W(13, 'corner') - 0.4, t1, GOLD),
                                         cov('X5', 'O5', W(13, 'post') - 0.2, t1, GOLD), ring('X3', W(12, 'left') - 0.1, S(13), GOLD, 1.0, True)],
         [pin('X3', 'STEPS UP', W(12, 'steps') - 0.1, S(13) - 0.1, 'gold')], maxv=0.6)
    item('name', S(12) - 0.1, S(13) - 0.2, text='ONE GUARD', sub='We copy the offense', kicker='READ THE SET')
    t0, t1 = r3(S(14) - 0.2), cut['ch5']
    clip('04-count', t0, t1, 'form', [(t0, M['form']['p_wing_c'] + 0.5), (t1, M['form']['p_wing_c'] + 0.5005)], [key(t0, CAM_HIGH_P), key(t1, push(CAM_HIGH_P, 0.96), 'linear')],
         std(t0, t1) + mlinks('form', t0, t1) + [ring(x, W(14, 'five', 1) - 0.1 if False else S(14) + 0.3 * i, t1, GOLD, 0.95) for i, x in enumerate(DEF)])
    item('point', S(14) - 0.1, t1 + 0.2, heading='Before the first pass', items=[
        {'text': 'Five on five', 'at': r3(S(14))}, {'text': 'No one left over', 'at': r3(W(14, 'left') - 0.2)},
        {'text': 'We count · we talk', 'at': r3(W(14, 'count') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH5 INDIVIDUAL AND ZONAL
    card(5, 'Man-to-man on the ball. Zone behind it.')
    ru = M['rules']
    t0, t1 = cut['ch5'], r3(S(18) - 0.2)
    clip('05-rules', t0, t1, 'rules', [(t0, 0.3), (W(15, 'pressures') - 0.2, ru['p_wing_c'] + 0.1), (S(16), ru['settled'] - 0.3), (S(17), ru['settled']),
                                       (t1, ru['settled'] + 0.4)],
         [key(t0, CAM_MAIN), key(S(16) - 0.3, CAM_PANEL), key(t1, CAM_PANEL)],
         std(t0, t1) + passes('rules', t0, S(16)) + mlinks('rules', t0, t1, ids=['X2']) +
         [ring('X2', W(15, 'pressures') - 0.2, S(16), GOLD, 1.0, True), ring('X1', S(16), S(17) - 0.1, WHITE, 1.0, True), ring('X5', S(16), S(17) - 0.1, WHITE, 1.0, True),
          ring('X3', S(17), t1, GOLD, 1.0, True), ring('X4', S(17), t1, GOLD, 1.0, True), rim(W(17, 'paint') - 0.1, t1)],
         [pin('X2', 'ON THE BALL', W(15, 'pressures') - 0.1, S(16) - 0.1, 'gold'), pin('X1', 'ONE PASS AWAY', S(16) + 0.1, S(17) - 0.1, 'white'),
          pin('X4', 'TWO PASSES AWAY', S(17) + 0.1, t1, 'gold')], maxv=0.9)
    item('point', S(15) - 0.1, t1 + 0.2, heading='Every pass is a read', items=[
        {'text': 'On the ball: pressure, keep him in front', 'at': r3(W(15, 'pressures') - 0.1)},
        {'text': 'One pass away: on the line', 'at': r3(S(16) - 0.05)},
        {'text': 'Two passes away: in the paint', 'at': r3(S(17) - 0.05)},
        {'text': 'The weak side protects the rim', 'at': r3(W(17, 'weak') - 0.1), 'tone': 'white'}])
    t0, t1 = r3(S(18) - 0.2), cut['ch6']
    clip('05-drive', t0, t1, 'rules', [(t0, ru['drive'] - 0.2), (W(18, 'steps') + 0.2, ru['help'] - 0.1), (W(18, 'stops') + 0.4, ru['help'] + 0.6),
                                       (W(18, 'recovers') + 0.2, ru['p_kick_c']), (t1, DUR['rules'])],
         [key(t0, CAM_RIGHT), key(t1, CAM_RIGHT)],
         std(t0, t1) + calls('rules') + passes('rules', t0, t1) + [route('O2', ru['drive'], ru['help'], t0, W(18, 'stops') + 0.4, WHITE),
                                                                    ring('X5', W(18, 'nearest') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X5', 'STOPS THE BALL', W(18, 'stops') - 0.1, W(18, 'recovers') - 0.1, 'gold'), pin('X5', 'RECOVERS', W(18, 'recovers') - 0.1, t1, 'gold')], maxv=0.85)
    item('caption', S(18), t1, text='THE NEAREST AREA STEPS IN', sub='stop the ball, recover to your man')

    # =========================================================================================== CH6 CUTS
    card(6, 'The real test of every matchup zone')
    t0, t1 = cut['ch6'], r3(S(22) - 0.2)
    clip('06-cut', t0, t1, 'cut-good', [(t0, 0.2), (W(19, 'passes') + 0.2, cg['p_entry'] + 0.1), (W(19, 'cuts') + 0.3, cg['p_entry'] + 0.5),
                                        (S(20), cg['p_entry'] + 0.75), (W(20, 'middle') + 0.3, cg['lane'] - 0.15), (S(21), cg['lane'] - 0.1),
                                        (t1, cg['lane'] + 2.2)],
         [key(t0, CAM_CUT), key(S(20) - 0.2, CAM_LANE), key(S(21) - 0.2, CAM_LANE), key(t1, CAM_CUT)],
         std(t0, t1) + passes('cut-good', t0, S(20)) + [route('O3', cg['cut'], cg['lane'] + 2.0, W(19, 'cuts') - 0.2, t1, WHITE, True),
                                                       ring('X3', S(20) - 0.1, S(21), GOLD, 1.0, True), cov('X3', 'O3', S(20), S(21), GOLD)],
         [pin('X3', 'BODY BETWEEN CUTTER AND BALL', W(20, 'Body') - 0.1, S(21) - 0.1, 'gold'), pin('O3', 'TO THE OTHER SIDE', S(21), t1, 'white')], maxv=0.7)
    item('badge', S(20) - 0.1, S(21) - 0.1, text='SLOW MOTION')
    item('caption', W(20, 'No') - 0.1, S(21) - 0.1, text='NO FREE CUT THROUGH THE MIDDLE')
    t0, t1 = r3(S(22) - 0.2), cut['ch7']
    clip('06-q', t0, t1, 'cut-good', [(t0, cg['lane'] - 0.05), (t1, cg['lane'] - 0.0495)], [key(t0, CAM_LANE), key(t1, push(CAM_LANE, 0.95), 'linear')],
         std(t0, t1) + [ring('X3', t0, t1, WHITE, 1.0, True), ring('O3', t0, t1, WHITE, 0.9)])
    item('caption', S(22), t1, text='WHEN DO WE STOP FOLLOWING?')
    item('badge', S(22) - 0.1, t1, text='FREEZE')

    # =========================================================================================== CH7 PASSING PLAYERS
    card(7, 'Follow. Call it. Pass him on. Go back.')
    t0, t1 = cut['ch7'], r3(S(25) - 0.2)
    clip('07-handoff', t0, t1, 'cut-good', [(t0, cg['p_entry'] + 0.3), (W(23, 'line') + 0.3, cg['lane'] - 0.05), (S(24) - 0.3, cg['lane'] - 0.04),
                                            (W(24, 'Yours') + 0.1, cg['lane'] - 0.06 + 0.02), (W(24, 'Got') + 0.3, cg['lane'] + 0.2), (W(24, 'Only') - 0.1, cg['lane'] + 0.3),
                                            (t1, cg['lane'] + 0.8)],
         [key(t0, CAM_LANE), key(t1, push(CAM_LANE, 0.95))],
         std(t0, t1) + [ftext('LANE LINE', -2.45, 0.9, W(23, 'lane') - 0.2, S(24), 0.42, GOLD), route('O3', cg['cut'], cg['lane'] + 1.0, t0, t1, WHITE, True),
                        cov('X3', 'O3', t0, W(24, 'Got') + 0.2, GOLD), cov('X4', 'O3', W(24, 'Got'), t1, GOLD), ring('X4', W(23, 'back') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X3', 'YOURS!', W(24, 'Yours') - 0.05, W(24, 'Got') + 0.6, 'gold', 34), pin('X4', 'GOT HIM!', W(24, 'Got') - 0.05, t1, 'gold', 34)], maxv=0.6)
    item('badge', S(23) - 0.1, t1, text='SLOW MOTION')
    item('point', S(23) - 0.1, t1 + 0.2, heading='The exchange', items=[
        {'text': 'Follow to the lane line', 'at': r3(W(23, 'lane') - 0.1)}, {'text': 'Call it: YOURS!', 'at': r3(W(24, 'Yours') - 0.05)},
        {'text': 'Answer: GOT HIM!', 'at': r3(W(24, 'Got') - 0.05)}, {'text': 'Only then let him go', 'at': r3(W(24, 'Only') - 0.05), 'tone': 'white'}])
    t0, t1 = r3(S(25) - 0.2), r3(S(26) - 0.2)
    clip('07-back', t0, t1, 'cut-good', [(t0, cg['lane'] + 0.5), (t1, min(DUR['cut-good'], cg['lane'] + 0.5 + (t1 - t0) * 0.85))],
         [key(t0, CAM_CUT), key(t1, CAM_CUT)],
         std(t0, t1) + mlinks('cut-good', t0, t1) + passes('cut-good', t0, t1) + [route('X3', cg['lane'], cg['fill'] + 0.4, t0, t1, GOLD), ring('O4', W(25, 'fills') - 0.2, t1, WHITE, 0.9)],
         [pin('X3', 'BACK TO HIS AREA', W(25, 'back') - 0.1, W(25, 'fills') + 0.3, 'gold')], maxv=0.9)
    item('caption', W(25, 'exchange') - 0.4, t1, text='THAT IS THE EXCHANGE')
    t0, t1 = r3(S(26) - 0.2), cut['ch8']
    cn = M['cut-nocall']
    clip('07-nocall', t0, t1, 'cut-nocall', [(t0, 0.6), (W(26, 'Nobody') - 0.1, cn['p_entry_c']), (W(26, 'go') + 0.2, cn['p_layup']), (t1, DUR['cut-nocall'])],
         [key(t0, CAM_CUT), key(t1, CAM_CUT)],
         std(t0, t1) + passes('cut-nocall', t0, t1, RED) + [ring('O3', W(26, 'open') - 0.2, t1, RED, 1.0, True)],
         [pin('X3', 'SILENCE', W(26, 'Nobody') - 0.1, W(26, 'go'), 'red'), pin('O3', 'OPEN', W(26, 'open') - 0.2, t1, 'red')], maxv=1.0)
    item('verdict', S(26) - 0.1, t1, kind='mistake', label='THE WRONG EXCHANGE', hold=1.4)

    # =========================================================================================== CH8 SCREENS
    card(8, 'Switch by area. Fight over the ball screen.')
    sg = M['screen-good']
    t0, t1 = cut['ch8'], r3(S(30) - 0.2)
    clip('08-away', t0, t1, 'screen-good', [(t0, 0.3), (W(27, 'screen') - 0.1, sg['screen'] - 0.9), (W(27, 'corner') + 0.2, sg['screen'] - 0.2),
                                            (S(29), sg['screen'] + 0.6), (W(29, 'early') + 0.2, sg['p_corner']), (t1, DUR['screen-good'])],
         [key(t0, CAM_MAIN), key(W(27, 'screen'), CAM_RIGHT), key(t1, CAM_RIGHT)],
         std(t0, t1) + calls('screen-good') + passes('screen-good', t0, t1) + mlinks('screen-good', S(28), t1, ids=['X2', 'X5']) +
         [route('O2', sg['screen'], sg['screen'] + 2.4, W(27, 'shooter') - 0.2, S(29), WHITE, True), areas(W(28, 'area') - 0.2, S(29) - 0.1, select=['X5'], labels=False)],
         [pin('X5', 'HIS AREA: HE TAKES HIM', W(28, 'defender') - 0.3, S(29) - 0.1, 'gold'), pin('X2', 'STAYS ON THE SCREENER', W(29, 'stays') - 0.2, t1, 'gold')], maxv=0.7)
    item('caption', S(28), S(29) - 0.1, text='DO NOT CHASE THROUGH THE SCREEN')
    item('caption', S(29), t1, text='SWITCH BY AREA', sub='called early, before the screen arrives')
    bs = M['bscreen']
    t0, t1 = r3(S(30) - 0.2), cut['ch9']
    clip('08-ball', t0, t1, 'bscreen', [(t0, 0.9), (W(30, 'top') + 0.2, bs['bscreen_hit'] + 0.2), (W(30, 'shows') + 0.2, bs['recover'] - 0.1),
                                        (W(30, 'recovers') + 0.3, bs['recover'] + 0.8), (t1, DUR['bscreen'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + calls('bscreen') + passes('bscreen', t0, t1) + [route('X1', bs['use'], bs['p_wing'], W(30, 'guard') - 0.1, t1, GOLD)],
         [pin('X1', 'OVER THE TOP', W(30, 'over') - 0.2, W(30, 'shows') - 0.1, 'gold'), pin('X5', 'SHOW', W(30, 'shows') - 0.1, W(30, 'recovers') - 0.1, 'gold'),
          pin('X5', 'RECOVER', W(30, 'recovers') - 0.1, t1, 'gold')], maxv=1.0)
    item('name', S(30) - 0.1, t1, text='BALL SCREEN', sub='Over the top · show and recover · no switch', kicker='RULE')

    # =========================================================================================== CH9 HIGH POST
    card(9, 'The heart of every zone')
    hg = M['hp-good']
    t0, t1 = cut['ch9'], r3(S(32) - 0.2)
    clip('09-heart', t0, t1, 'hp-good', [(t0, 0.3), (t1, hg['flash'] - 0.1)], [key(t0, CAM_MAIN), key(t1, CAM_PAINT)],
         std(t0, t1) + passes('hp-good', t0, t1) + [space(0.0, 5.6, W(31, 'high') - 0.1, t1, 1.1), ring('X5', W(31, 'X5') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X5', 'THE HIGH POST IS HIS', W(31, 'belongs') - 0.2, t1, 'gold')], maxv=0.6)
    item('caption', S(31), W(31, 'ours') - 0.1, text='THE HIGH POST')
    t0, t1 = r3(S(32) - 0.2), r3(S(33) - 0.2)
    clip('09-flash', t0, t1, 'hp-good', [(t0, hg['flash'] - 0.1), (W(32, 'X5') + 0.3, hg['arrive'] - 0.4), (t1, hg['arrive'] + 0.8)],
         [key(t0, CAM_PAINT), key(t1, push(CAM_PAINT, 0.95))],
         std(t0, t1) + calls('hp-good', skip=('I GOT THE RIM!',)) + [route('O5', hg['flash'], hg['arrive'], t0, t1, WHITE, True), cov('X5', 'O5', W(32, 'X5') - 0.1, t1, GOLD),
                                                                       ring('X5', W(32, 'ball') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X5', 'BALL SIDE · HAND IN THE LANE', W(32, 'ball') - 0.1, t1, 'gold')], maxv=0.8)
    t0, t1 = r3(S(33) - 0.2), cut['ch10']
    clip('09-rim', t0, t1, 'hp-good', [(t0, hg['flash']), (W(33, 'rim') + 0.3, hg['arrive'] + 0.2), (t1, DUR['hp-good'])],
         [key(t0, CAM_PAINT), key(t1, CAM_MAIN)],
         std(t0, t1) + calls('hp-good') + passes('hp-good', t0, t1) + [ring('X4', S(33), t1, GOLD, 1.0, True), rim(W(33, 'protect') - 0.1, t1), ring('X5', S(33), t1, GOLD, 1.0)],
         [pin('X4', 'STEPS IN: THE RIM', W(33, 'steps') - 0.2, W(33, 'never') - 0.1, 'gold')], maxv=0.8)
    item('point', W(33, 'never') - 0.2, t1 + 0.2, heading='Never empty', items=[
        {'text': 'The high post: X5', 'at': r3(W(33, 'never') - 0.1)}, {'text': 'The rim: X4', 'at': r3(W(33, 'neither') - 0.1)}])

    # =========================================================================================== CH10 REVERSALS
    card(10, 'Move on the pass, not on the catch')
    rv = M['rev']
    t0, t1 = cut['ch10'], cut['ch11']
    clip('10-rev', t0, t1, 'rev', [(t0, 0.3), (S(34) + 0.5, rv['p_top'] - 0.1), (W(35, 'pass') + 0.2, rv['p_top'] + 0.3), (W(35, 'catch') + 0.3, rv['p_top_c']),
                                   (S(36) - 0.2, rv['p_left'] + 0.1), (W(36, 'paint') + 0.3, rv['p_left_c'] + 0.3), (W(36, 'matchups') - 0.2, rv['settled']),
                                   (t1, DUR['rev'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(t0, t1) + passes('rev', t0, t1, GOLD) + mlinks('rev', W(36, 'matchups') - 0.3, t1) +
         [ring('X1', W(35, 'new') - 0.2, S(36), GOLD, 1.0, True), ring('X2', S(36), W(36, 'One') - 0.1, GOLD, 1.0, True), rim(W(36, 'paint') - 0.2, W(36, 'One'))],
         [pin('X1', 'CLOSES OUT UNDER CONTROL', W(35, 'new') - 0.1, S(36) - 0.1, 'gold'), pin('X2', 'DROPS TO THE PAINT', W(36, 'drops') - 0.2, W(36, 'One') - 0.1, 'gold')], maxv=0.7)
    item('badge', W(35, 'pass') - 0.6, S(36) - 0.2, text='SLOW MOTION')
    item('caption', W(36, 'One') - 0.1, t1, text='ONE PASS: THE PICTURE CHANGES', sub='the matchups stay the same')

    # =========================================================================================== CH11 REBOUNDING
    card(11, 'Find your man. Hit. Hold. Go.')
    rg = M['reb-good']
    t0, t1 = cut['ch11'], cut['ch12']
    clip('11-reb', t0, t1, 'reb-good', [(t0, 0.6), (W(37, 'up') + 0.2, rg['shot'] + 0.1), (S(38), rg['shot'] + 0.5), (W(38, 'man') + 0.2, rg['boxout'] + 0.1),
                                        (S(39) - 0.2, rg['rim'] + 0.1), (W(39, 'go') + 0.3, rg['reb'] + 0.1), (t1, DUR['reb-good'])],
         [key(t0, CAM_MAIN), key(S(38) - 0.2, CAM_PAINT), key(t1, CAM_PAINT)],
         std(t0, t1) + [cov(x, 'O' + x[1], W(37, 'already') - 0.2, S(39), GOLD) for x in DEF] + [ring('X5', W(39, 'go') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X4', 'BACK LINE SEALS', W(38, 'seals') - 0.4, S(39) - 0.1, 'gold'), pin('X1', 'LONG REBOUND', W(38, 'long') - 0.3, S(39) - 0.1, 'white')], maxv=0.6)
    item('badge', S(38) - 0.2, S(39) - 0.2, text='SLOW MOTION')
    item('caption', W(37, 'already') - 0.2, S(38) - 0.2, text='YOU ALREADY HAVE A BODY', sub='box out your own man')
    item('caption', S(39) - 0.1, t1, text='HIT · HOLD · GO GET THE BALL')

    # =========================================================================================== CH12 COMMON MISTAKES
    card(12, 'Mistake → the right way')
    #     line bad          (pb0, pb1)                                       label                           good           (pg0, pg1)       fix text                                rings(bad,good)        cam
    MI = [(40, 'cut-double', (M['cut-double']['lane'] - 0.6, M['cut-double']['shot'] + 0.4), 'TWO DEFENDERS ON ONE CUTTER', 'cut-good', (cg['lane'] - 0.5, cg['lane'] + 3.0), 'ONE TAKES HIM · ONE GOES BACK', (['O4'], ['X3']), CAM_CUT),
          (41, 'hp-empty', (M['hp-empty']['flash'], M['hp-empty']['shot'] + 0.3), 'HIGH POST LEFT EMPTY', 'hp-good', (hg['flash'], hg['arrive'] + 1.3), 'X5 GOES WITH THE FLASH · X4 FILLS THE RIM', (['O5'], ['X5']), CAM_PAINT),
          (42, 'screen-late', (M['screen-late']['screen'] - 0.4, M['screen-late']['shot'] + 0.3), 'NO COMMUNICATION', 'screen-good', (sg['screen'] - 0.6, sg['screen'] + 2.6), 'CALL THE SWITCH EARLY', (['O2'], ['X5']), CAM_RIGHT),
          (43, 'cut-late', (M['cut-late']['p_entry'] + 0.2, M['cut-late']['layup'] + 0.5), 'EXCHANGE AT THE WRONG MOMENT', 'cut-good', (cg['lane'] - 0.6, cg['lane'] + 2.8), 'HAND HIM OFF AT THE LANE LINE', (['O3'], ['X4']), CAM_LANE),
          (44, 'weak-bad', (M['weak-bad']['p_top'] - 0.3, M['weak-bad']['layup'] + 0.5), 'LOSING THE WEAK SIDE', 'weak-good', (M['weak-good']['p_top'] - 0.3, M['weak-good']['p_top'] + 3.0), 'SEE MAN AND BALL · CALL THE BACK DOOR', (['O3'], ['X3']), CAM_MAIN),
          (45, 'reb-nobox', (M['reb-nobox']['shot'] - 0.3, M['reb-nobox']['putback'] + 1.0), 'NO BOX OUT', 'reb-good', (rg['shot'] + 0.3, DUR['reb-good']), 'HIT · HOLD · GO GET THE BALL', (['O5'], ['X5']), CAM_PAINT)]
    for i, (k, bad, (pb0, pb1), txt, good, (pg0, pg1), fix, (rb, rgd), cm) in enumerate(MI):
        a = cut['ch12'] if i == 0 else r3(S(k) - 0.2)
        gc = r3(Ee(k) + 0.45)
        b = r3(S(k + 1) - 0.2) if k < 45 else cut['ch13']
        sb = max(a + 0.1, S(k) - 0.2)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb0), (sb, pb0 + 0.001), (gc, min(pb1, pb0 + 0.001 + (gc - sb) * 0.95))], [key(a, cm), key(gc, cm)],
             std(a, gc) + passes(bad, a, gc, RED) + [ring(p, S(k), gc, RED, 1.0, True) for p in rb] + calls(bad), maxv=1.0)
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg0), (b, min(pg1, pg0 + (b - gc) * 0.95))], [key(gc, cm), key(b, cm)],
             std(gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0, True) for p in rgd] + calls(good) + mlinks(good, gc, b), maxv=1.0)
        item('verdict', sb + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', sb + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    card(13, 'A man and an area for every defender')
    t0 = cut['ch13']
    cut['summary'] = r3(S(47) - 0.2)
    cut['outro'] = r3(S(48) - 0.3)
    t1 = cut['summary']
    clip('13-system', t0, t1, 'form', [(t0, M['form']['p_wing_c'] + 0.5), (t1, M['form']['p_wing_c'] + 0.5005)], [key(t0, CAM_HIGH), key(t1, push(CAM_HIGH, 0.95), 'linear')],
         std(t0, t1) + mlinks('form', W(46, 'man') - 0.2, t1) + [areas(W(46, 'area') - 0.2, t1, labels=False)])
    item('caption', S(46), t1, text='ONE SYSTEM', sub='A man and an area for every defender')
    t0, t1 = cut['summary'], cut['outro']
    clip('13-summary', t0, t1, 'cut-good', [(t0, 0.4), (t1, min(DUR['cut-good'], 0.4 + (t1 - t0) * 0.85))], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')],
         std(t0, t1) + mlinks('cut-good', t0, t1) + calls('cut-good'), maxv=0.9)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'COPY THE SET', 'at': r3(W(47, 'Copy') - 0.1)}, {'text': 'PRESSURE THE BALL · SINK ON THE WEAK SIDE', 'at': r3(W(47, 'Pressure') - 0.1)},
        {'text': 'FOLLOW TO THE LINE · CALL IT', 'at': r3(W(47, 'Follow') - 0.1)}, {'text': 'PASS IT ON · GO BACK', 'at': r3(W(47, 'pass') - 0.1)},
        {'text': 'NEVER LEAVE THE HIGH POST', 'at': r3(W(47, 'Never') - 0.1)}, {'text': 'BOX OUT YOUR MAN', 'at': r3(W(47, 'Box') - 0.1)}])
    clip('14-end', t1, END, 'cut-good', [(t1, DUR['cut-good']), (END, DUR['cut-good'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MATCHUP ZONE'})
    item('bug', W(0, 'looks'), cut['outro'])
    item('progress', W(0, 'looks'), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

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

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-024-matchup-zone-defense', 'title': 'E2A LEARN 024 - The Matchup Zone Defense', 'fps': 30, 'voice': voice,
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
    _fit = os.path.join(D, 'e2al024.v2.words.json')        # V2: the SYS-11 cut (_v2_cut.py); V1 = e2al024.fit.words.json
    ap.add_argument('--words', default=_fit if os.path.exists(_fit) else os.path.join(D, 'e2al024.est.words.json'))
    ap.add_argument('--voice', default='e2al024/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # SYS-3 (13 Dec 2026): a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
    sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
    from caption_cover import place_captions  # noqa: E402
    left = place_captions(props)
    # V2: a caption that covers at the bottom early and at the top only near its end goes to the top and ends before the
    # first top hit, when it still keeps its reading time (SYS-7)
    from caption_cover import covers  # noqa: E402
    for fr, txt, _, _ in list(left):
        c = next(o for o in props['learn'] if o['type'] == 'caption' and o['from'] == fr and o['text'] == txt)
        h = covers(props, c)
        need = len((c['text'] + ' ' + c.get('sub', '')).split()) / 3.3 + 0.6
        end = r3(min(h['top']) - 0.25)                    # gone (incl. its fade) before the first top hit
        if end - c['from'] >= need:
            c['pos'], c['to'] = 'top', end
            if not covers(props, c)['top']:
                left = [x for x in left if x[0] != fr]
                print(f'SYS-3 caption {fr:.2f} {txt!r}: top, ends at {end:.2f}', file=sys.stderr)
    assert not left, ('SYS-3: captions cover the action at the bottom and at the top: reframe', left)
    tops = [round(c['from'], 2) for c in props['learn'] if c.get('pos') == 'top']
    if tops:
        print('SYS-3 captions moved to the top at', tops, file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
