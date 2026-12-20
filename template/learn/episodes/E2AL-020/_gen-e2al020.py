#!/usr/bin/env python3
"""E2A LEARN 020 - Attacking Defensive Closeouts (E2AL-020). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components: the closeout
route with its length in meters (coverage 'closeout'), the shot window ('shotWindow'), routes, rings, pins and the Learn
items (chapter, point, name, caption, badge, verdict, table, summary).

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (one Nathaniel take,
_voice.py -> e2al020.fit.words.json; before the take: e2al020.est.words.json from _estwords.py, same pauses.json).
No spoken chapter titles: each chapter card sits in a >= 2.4 s pause before the chapter's first line.

Plays: plays.py (ONE starting situation; only the defense changes; every decision answers it).

  python3 learn/episodes/E2AL-020/_gen-e2al020.py --out /tmp/e2al20/props.json --meta /tmp/e2al20/meta.json \
      [--words learn/episodes/E2AL-020/e2al020.fit.words.json --voice e2al020/mix.final.wav]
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
PL = {k.replace('e2al20-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'The closeout advantage', 'Read before you receive', 'Catch-and-shoot decisions',
            'Attacking an aggressive closeout', "Attacking the defender's momentum", 'Shot fake and drive', 'Strong-side help: kick to the corner',
            'Reading the help defender', 'Drive and kick', 'Making the extra pass', 'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 8, 12, 16, 20, 23, 27, 31, 34, 38, 42, 47]   # first script line of each chapter
NCH = len(CHAPTERS)
CARD = 2.35                                                # silent chapter card before the first line
CATCH = M['base']['catch']                                 # every play: the kick-out is caught at the same play time
KICK = M['base']['kick']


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
CAM_MAIN_CAP = cam(COURT, safe=(0.03, 0.03, 0.12, 0.24))   # V2 (SYS-3): the top of the key stays above the caption band
WING = (-7.2, 0.9, 0.4, 9.4)                                 # the closeout side: wing, slot, corner, lane
CAM_WING = cam(WING, pitch=38, yaw=-10, safe=(0.05, 0.05, 0.13, 0.12))
CAM_WING_P = cam(WING, pitch=38, yaw=-10, safe=(0.05, 0.36, 0.13, 0.12))
CAM_WING_L = cam(WING, pitch=38, yaw=-10, safe=(0.38, 0.04, 0.13, 0.12))
CAM_CLOSE = cam((-6.6, -2.6, 3.6, 8.2), pitch=30, yaw=-16, safe=(0.06, 0.06, 0.14, 0.12))   # the duel O3 vs X3
CAM_CLOSE_P = cam((-6.6, -2.6, 3.6, 8.2), pitch=30, yaw=-16, safe=(0.06, 0.36, 0.14, 0.12))
CAM_DRIVE = cam((-6.4, 2.2, 0.3, 8.6), pitch=40, yaw=-6, safe=(0.05, 0.05, 0.13, 0.12))       # wing drive to the rim / middle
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


def co(play, fr, to, late=None, label=True, pid='X3'):
    """the closeout: X3's real route from the kick-out release to where he stops, length in meters; LATE when the ball
    leaves before he arrives"""
    mv = [m for m in PL[play]['learnMeta']['moves'][pid] if m['t0'] >= KICK - 0.05]
    t1 = mv[0]['t1'] if mv else CATCH + 1.0
    for m in mv[1:]:
        if m['t0'] <= t1 + 0.05 and 'closeout' in (m['tag'] or ''):
            t1 = m['t1']
    o = {'type': 'closeout', 'id': pid, 't0': r3(KICK), 't1': r3(t1), 'label': label, 'from': fr, 'to': to}
    if late is not None:
        o['late'] = r3(late)
    return o


def window(play, shooter, t0, t1, fr, to, d='X3'):
    return {'type': 'shotWindow', 'shooter': shooter, 't0': r3(t0), 't1': r3(t1), 'defender': d, 'from': fr, 'to': to}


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

    def nxt(n):
        return cut[f'ch{n + 1}'] if n < NCH else None

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    gR = W(0, 'recovering')
    clip('00-open', t0, t1, 'ex2', [(t0, 0.6), (gR - 0.2, KICK - 0.2), (W(0, 'pay') + 0.2, 4.6), (t1, 6.9)],
         [key(0, CAM_INTRO), key(gR - 0.4, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(gR - 0.6, t1) + [co('ex2', gR - 0.3, t1, late=None)], maxv=0.85)
    item('intro', 0, gR - 0.5, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['ATTACKING', 'DEFENSIVE CLOSEOUTS'],
         sub='Read the defender. Decide fast. Turn a small advantage into a good shot.', code='E2AL-020')
    item('point', gR - 0.3, t1 + 0.2, heading='The defense is recovering', items=[
        {'text': 'Read the closeout', 'at': r3(gR)}, {'text': 'Decide before the catch', 'at': r3(W(0, 'Your'))},
        {'text': 'Make it pay', 'at': r3(W(0, 'pay') - 0.1)}])

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'Complements: Closeouts and Defensive Footwork')  # SYS-11: cited by title
    t0, t1 = cut['ch1'], cut['ch2']
    gE = W(2, 'Every')
    gR3 = W(3, 'Read')
    clip('01-intro', t0, t1, 'ex1', [(t0, 0.3), (gE - 0.3, KICK - 0.1), (W(2, 'moment') + 0.2, CATCH + 0.05), (gR3 - 0.2, CATCH + 0.06),
                                     (W(3, 'good') + 0.2, M['ex1']['shot']), (t1, DUR['ex1'])],
         [key(t0, CAM_MAIN), key(gE, CAM_WING_P), key(t1, CAM_WING_P)],
         markers(t0, t1) + [co('ex1', gE - 0.2, t1, late=M['ex1']['shot']), ring('O3', W(3, 'small') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X3', 'RECOVERING', gE + 0.3, gR3 - 0.2, 'red'), pin('O3', 'SMALL ADVANTAGE', W(3, 'small'), W(3, 'good') - 0.1, 'gold')])
    # SYS-11 (owner 13-12): the other video is cited by its TITLE while the (cut) line plays; 'In lesson sixteen' is cut from the voice
    item('caption', S(1) - 0.05, W(1, 'Now') - 0.1, text='CLOSEOUTS AND DEFENSIVE FOOTWORK', tone='white')
    item('caption', W(1, 'Now'), gE - 0.2, text='NOW: THE OFFENSE')
    item('point', gR3 - 0.2, t1 + 0.2, heading='A small advantage becomes', items=[
        {'text': 'A good shot', 'at': r3(W(3, 'good') - 0.05)}, {'text': 'A drive', 'at': r3(W(3, 'drive') - 0.05)},
        {'text': 'The right pass', 'at': r3(W(3, 'right') - 0.05)}])

    # =========================================================================================== CH2 THE CLOSEOUT ADVANTAGE
    card(2, 'One situation. Every example starts here.')
    t0, t1 = cut['ch2'], r3(S(6) - 0.2)
    gP = W(4, 'point')
    gK = W(5, 'kickout')
    clip('02-start', t0, t1, 'base', [(t0, 0.0), (gP - 0.2, 0.6), (W(4, 'helps') + 0.3, 1.95), (gK, KICK - 0.05), (W(5, 'Now') + 0.1, CATCH + 0.05),
                                       (W(5, 'recover') + 0.4, CATCH + 1.3), (t1, CATCH + 1.5)],
         [key(t0, CAM_MAIN), key(gK - 0.3, CAM_MAIN), key(t1, push(CAM_WING_P, 0.98), 'linear')],
         markers(t0, t1) + calls('base') + [route('O1', 0.7, 2.25, gP - 0.2, gK, GOLD), ring('X3', W(4, 'wing') - 0.1, gK, GOLD, 1.0, True),
                                            co('base', W(5, 'defender') - 0.2, t1, label=True)] + passes('base', gK - 0.2, t1),
         [pin('O1', 'DRIVES THE GAP', gP + 0.2, W(4, 'wing') - 0.1, 'white'), pin('X3', 'HELPS', W(4, 'helps') - 0.1, gK - 0.1, 'gold'),
          pin('X3', '3–4 M TO RECOVER', W(5, 'three') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(4) - 0.1, gK - 0.2, text='THE START OF EVERY EXAMPLE', sub='Gap drive · help · kick-out to the wing')
    t0, t1 = r3(S(6) - 0.2), r3(S(7) - 0.2)
    clip('02-freeze', t0, t1, 'base', [(t0, CATCH - 0.15), (t1, CATCH - 0.1499)], [key(t0, CAM_CLOSE_P), key(t1, push(CAM_CLOSE_P, 0.95), 'linear')],
         markers(t0, t1) + [co('base', t0, t1, label=False), space(-4.6, 7.4, W(6, 'shot') - 0.1, t1, 0.7), space(-4.55, 5.0, W(6, 'drive') - 0.1, t1, 0.7)],
         [pin('X3', 'STILL RUNNING', S(6), t1, 'red')])
    item('badge', S(6) - 0.1, t1, text='FREEZE')
    item('point', S(6) - 0.1, t1 + 0.2, heading='While he runs, he cannot', items=[
        {'text': 'Take away the shot', 'at': r3(W(6, 'shot') - 0.05)}, {'text': '…and the drive', 'at': r3(W(6, 'drive') - 0.05)},
        {'text': 'That is the advantage', 'at': r3(W(6, 'advantage') - 0.1), 'tone': 'white'}])
    t0, t1 = r3(S(7) - 0.2), cut['ch3']
    clip('02-gone', t0, t1, 'm-hold', [(t0, CATCH + 0.1), (W(7, 'Wait') + 0.1, CATCH + 0.4), (W(7, 'set') + 0.4, CATCH + 1.6), (t1, CATCH + 1.9)],
         [key(t0, CAM_WING), key(t1, CAM_WING)],
         markers(t0, t1) + [ring('X3', W(7, 'set') - 0.2, t1, RED, 1.0)],
         [pin('O3', 'HOLDS', W(7, 'Wait'), t1, 'red'), pin('X3', 'SET', W(7, 'set'), t1, 'red')])
    item('caption', S(7), t1, text='ONE SECOND LATE · THE ADVANTAGE IS GONE', tone='red')

    # =========================================================================================== CH3 READ BEFORE YOU RECEIVE
    card(3, 'The decision starts before the catch.')
    t0, t1 = cut['ch3'], cut['ch4']
    gAir = W(8, 'air')
    clip('03-read', t0, t1, 'ex3', [(t0, KICK - 0.6), (gAir - 0.3, KICK + 0.02), (W(9, 'far') - 0.1, KICK + 0.2), (W(9, 'fast') - 0.1, KICK + 0.3),
                                    (W(9, 'hands') - 0.1, KICK + 0.4), (W(9, 'feet') + 0.4, KICK + 0.5), (W(10, 'Far') - 0.2, KICK + 0.52),
                                    (S(11) - 0.2, KICK + 0.56), (W(11, 'eyes') + 0.6, CATCH + 0.12), (t1, CATCH + 0.14)],
         [key(t0, CAM_WING_P), key(gAir, CAM_CLOSE_P), key(S(11) - 0.3, CAM_CLOSE_P), key(t1, push(CAM_CLOSE_P, 0.9), 'linear')],
         markers(t0, t1) + passes('ex3', t0, t1) + [cov('O3', 'X3', gAir, S(11) - 0.3, GOLD), ring('X3', W(9, 'far') - 0.1, S(11) - 0.3, GOLD, 1.0, True),
                                                    co('ex3', W(9, 'fast') - 0.1, S(11) - 0.3, label=True), ring('O3', S(11) - 0.1, t1, WHITE, 0.9, True)],
         [pin('O3', 'EYES ON HIS DEFENDER', gAir - 0.2, W(9, 'far') - 0.1, 'gold'), pin('X3', 'DISTANCE', W(9, 'far') - 0.1, W(9, 'fast') - 0.1, 'gold'),
          pin('X3', 'SPEED', W(9, 'fast') - 0.1, W(9, 'hands') - 0.15, 'gold'), pin('X3', 'HANDS', W(9, 'hands') - 0.1, W(9, 'feet') - 0.15, 'gold'),
          pin('X3', 'FEET', W(9, 'feet') - 0.1, W(10, 'Far') - 0.2, 'gold'), pin('O3', 'CATCH READY', S(11), t1, 'gold')])
    item('badge', gAir - 0.3, S(11) - 0.3, text='SLOW MOTION · BALL IN THE AIR')
    item('point', S(9) - 0.1, S(11) - 0.2, heading='Read him before the catch', items=[
        {'text': 'How far?', 'at': r3(W(9, 'far') - 0.1)}, {'text': 'How fast?', 'at': r3(W(9, 'fast') - 0.1)},
        {'text': 'His hands · his feet', 'at': r3(W(9, 'hands') - 0.1)},
        {'text': 'Far and late → SHOOT', 'at': r3(W(10, 'Far') - 0.05), 'tone': 'white'},
        {'text': 'Fast, out of control → DRIVE', 'at': r3(W(10, 'Fast') - 0.05), 'tone': 'white'},
        {'text': 'Under control → attack his side', 'at': r3(W(10, 'Under') - 0.05), 'tone': 'white'}])
    item('point', S(11) - 0.1, t1 + 0.2, heading='Catch ready', items=[
        {'text': 'Feet set', 'at': r3(W(11, 'Feet') - 0.05)}, {'text': 'Knees bent', 'at': r3(W(11, 'knees') - 0.05)},
        {'text': 'Hands ready', 'at': r3(W(11, 'hands') - 0.05)}, {'text': 'Eyes on the defender', 'at': r3(W(11, 'eyes') - 0.05)}])

    # =========================================================================================== CH4 EXAMPLE 1: CATCH AND SHOOT
    card(4, 'Example 1 · the late closeout')
    s1 = M['ex1']['shot']
    t0, t1 = cut['ch4'], r3(S(14) - 0.2)
    clip('04-ex1', t0, t1, 'ex1', [(t0, 0.5), (W(12, 'deep') + 0.2, KICK), (W(12, 'late') + 0.3, CATCH - 0.25), (S(13), CATCH - 0.1),
                                   (W(13, 'Catch') + 0.1, CATCH + 0.02), (W(13, 'shoot') + 0.3, s1 + 0.25), (t1, DUR['ex1'])],
         [key(t0, CAM_MAIN), key(W(12, 'deep') - 0.2, CAM_WING), key(t1, CAM_WING)],
         markers(t0, t1) + [co('ex1', W(12, 'deep') - 0.1, t1, late=s1), window('ex1', 'O3', CATCH, s1, W(13, 'Catch') - 0.2, W(13, 'shoot') + 0.6)],
         [pin('X3', 'HELPED DEEP', W(12, 'deep') - 0.1, W(12, 'late') - 0.1, 'gold'), pin('X3', 'LATE', W(12, 'late'), W(13, 'Catch') - 0.1, 'red'),
          pin('O3', 'ALREADY SET', S(13), W(13, 'Catch') - 0.1, 'gold'), pin('O3', 'CATCH · RISE · SHOOT', W(13, 'Catch'), t1, 'gold')], maxv=1.0)
    item('name', S(12) - 0.2, S(13) - 0.1, text='EXAMPLE 1', sub='The defender helped deep. He is late.', kicker='READ: LATE CLOSEOUT')
    item('badge', S(13), t1, text='GAME SPEED')
    item('caption', W(13, 'Catch'), t1, text='CATCH-AND-SHOOT', sub='one motion')
    t0, t1 = r3(S(14) - 0.2), cut['ch5']
    clip('04-ex1-slow', t0, t1, 'ex1', [(t0, KICK + 0.1), (W(14, 'Feet') - 0.1, CATCH - 0.35), (W(14, 'arrives') + 0.3, CATCH + 0.02),
                                        (W(14, 'straight') - 0.1, CATCH + 0.12), (W(14, 'shot') + 0.4, s1 + 0.2), (S(15), s1 + 0.6), (t1, DUR['ex1'])],
         [key(t0, CAM_CLOSE), key(W(14, 'straight'), push(CAM_CLOSE, 0.9)), key(S(15), CAM_WING), key(t1, CAM_WING)],
         markers(t0, t1) + [co('ex1', t0, t1, late=s1, label=False), ring('O3', W(14, 'Feet') - 0.1, W(14, 'shot') + 0.3, GOLD, 1.0, True)],
         [pin('O3', 'FEET READY BEFORE THE BALL', W(14, 'Feet') - 0.1, W(14, 'straight') - 0.2, 'gold'), pin('O3', 'CATCH → SHOT', W(14, 'straight') - 0.1, S(15) - 0.1, 'gold')],
         maxv=1.0)
    item('badge', S(14) - 0.1, S(15) - 0.15, text='REPLAY · SLOW MOTION')
    item('caption', S(15), t1, text='NO DRIBBLE · NO HESITATION', sub='If you have the shot, take it')

    # =========================================================================================== CH5 EXAMPLE 2: AGGRESSIVE CLOSEOUT
    card(5, 'Example 2 · the flying closeout')
    dr2 = M['ex2']['drive']
    t0, t1 = cut['ch5'], cut['ch6']
    clip('05-ex2', t0, t1, 'ex2', [(t0, 0.5), (W(16, 'flies') + 0.1, KICK + 0.05), (S(17), CATCH - 0.2), (W(17, 'High') + 0.2, CATCH + 0.05),
                                   (W(18, 'Catch') + 0.1, CATCH + 0.15), (W(18, 'shoulder') + 0.3, dr2 + 0.55), (S(19) - 0.2, M['ex2']['gather'] - 0.3),
                                   (W(19, 'Finish') + 0.3, M['ex2']['layup']), (t1, DUR['ex2'])],
         [key(t0, CAM_MAIN), key(W(16, 'flies') - 0.3, CAM_WING), key(W(18, 'shoulder'), CAM_DRIVE), key(t1, CAM_DRIVE)],
         markers(t0, t1) + [co('ex2', W(16, 'flies') - 0.1, W(18, 'shoulder') + 0.4, label=False), route('O3', dr2, M['ex2']['gather'] + 0.6, W(18, 'Catch'), t1, GOLD),
                            ring('X5', S(19) - 0.1, t1, WHITE, 0.95)],
         [pin('X3', 'FLIES OUT', W(16, 'flies') + 0.1, W(17, 'High') - 0.1, 'red'), pin('X3', 'HIGH HANDS · WEIGHT FORWARD', W(17, 'High'), W(18, 'Catch') - 0.1, 'red'),
          pin('O3', 'PAST HIS SHOULDER', W(18, 'shoulder') - 0.2, S(19) - 0.2, 'gold'), pin('X5', 'LATE HELP', W(19, 'late') - 0.2, t1, 'white')])
    item('name', S(16) - 0.2, S(17) - 0.1, text='EXAMPLE 2', sub='He flies out to take away the shot.', kicker='READ: OUT OF CONTROL')
    item('caption', W(18, 'Catch'), S(19) - 0.2, text='CATCH AND DRIVE', sub='into the space he just left')
    item('caption', S(19), t1, text='LATE HELP → FINISH AT THE RIM')

    # =========================================================================================== CH6 MOMENTUM
    card(6, 'Attack where his weight cannot go.')
    t0, t1 = cut['ch6'], cut['ch7']
    clip('06-momentum', t0, t1, 'ex2', [(t0, CATCH - 0.35), (W(20, 'sideline') + 0.3, CATCH + 0.2), (W(20, 'cannot') - 0.1, CATCH + 0.3),
                                        (S(21), CATCH + 0.32), (W(21, 'hip') + 0.3, dr2 + 0.45), (W(21, 'plant') + 0.3, dr2 + 0.9),
                                        (W(22, 'Not') - 0.1, dr2 + 1.05), (t1, dr2 + 1.9)],
         [key(t0, CAM_CLOSE), key(S(21), push(CAM_CLOSE, 0.95)), key(W(22, 'Not'), CAM_DRIVE), key(t1, CAM_DRIVE)],
         markers(t0, t1) + [route('X3', KICK, M['ex2']['catch'] + 1.0, t0, W(21, 'hip'), RED), ring('X3', t0 + 0.1, W(21, 'hip'), RED, 1.0, True),
                            route('O3', dr2, dr2 + 1.2, S(21) - 0.1, t1, GOLD), space(-4.6, 5.6, S(21), W(21, 'plant') + 0.2, 0.7)],
         [pin('X3', 'MOMENTUM → SIDELINE', W(20, 'momentum') - 0.1, S(21) - 0.1, 'red'), dict(pin('O3', 'THE OPPOSITE WAY', S(21) + 0.1, W(22, 'Not') - 0.2, 'gold'), dy=185),
          # V2 (audit C-020-2): dy=185 puts 'THE OPPOSITE WAY' under O3's feet, clear of the left point panel
          pin('O3', 'CLOSE TO HIS BODY', W(22, 'close') - 0.1, t1, 'gold')], maxv=0.9)
    item('badge', S(20) - 0.1, S(21) - 0.1, text='SLOW MOTION')
    # V2 (audit C-020-2 S-READ): the panel opens with its first line (was W(22, 'Drive'): 21 words in 4.9 s, three lines
    # already on); the lines still appear on the voice -> ~9 s of reading time
    item('point', W(21, 'opposite') - 0.3, t1 + 0.2, side='left', heading='Attack his momentum', items=[
        {'text': 'The opposite way', 'at': r3(W(21, 'opposite') - 0.1)}, {'text': 'Past his hip', 'at': r3(W(21, 'hip') - 0.1)},
        {'text': 'Before he plants his feet', 'at': r3(W(21, 'plant') - 0.1)}, {'text': 'Not around him · not into him', 'at': r3(W(22, 'Not') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH7 SHOT FAKE AND DRIVE
    card(7, 'Sell the shot. Then go.')
    fk = M['fake']['fake']
    drf = M['fake']['drive']
    t0, t1 = cut['ch7'], cut['ch8']
    clip('07-fake', t0, t1, 'fake', [(t0, KICK - 0.3), (W(23, 'early') + 0.2, CATCH - 0.05), (S(24) - 0.1, CATCH + 0.1), (W(24, 'Ball') + 0.1, fk + 0.02),
                                     (W(24, 'shot') + 0.2, fk + 0.32), (S(25), fk + 0.4), (W(25, 'up') + 0.2, drf - 0.02), (W(25, 'past') + 0.3, drf + 0.6),
                                     (S(26) - 0.1, drf + 1.1), (W(26, 'bite') + 0.2, M['fake']['shot'] + 0.8), (t1, DUR['fake'])],
         [key(t0, CAM_WING), key(S(24) - 0.3, CAM_CLOSE), key(W(25, 'past') - 0.2, CAM_CLOSE), key(S(26) - 0.1, CAM_DRIVE), key(t1, CAM_DRIVE)],
         markers(t0, t1) + [co('fake', t0, W(24, 'Ball'), label=False), ring('O3', W(24, 'Ball') - 0.1, W(25, 'past'), GOLD, 1.0, True),
                            route('O3', drf, M['fake']['shot'], W(25, 'Now') - 0.2, t1, GOLD)],
         [pin('X3', 'ARRIVES EARLY · HARD', W(23, 'early') - 0.3, W(24, 'Ball') - 0.1, 'red'), pin('O3', 'BALL UP · EYES ON THE RIM', W(24, 'Ball'), S(25) - 0.1, 'gold'),
          pin('X3', 'BITES', S(25), W(25, 'Now') - 0.1, 'red'), pin('O3', 'GO PAST HIM', W(25, 'Now'), S(26) - 0.2, 'gold')], maxv=1.0)
    item('badge', W(24, 'Ball') - 0.2, S(26) - 0.2, text='SLOW MOTION')
    item('name', S(23) - 0.2, W(24, 'Ball') - 0.2, text='SHOT FAKE', sub='Make it look like a real shot.', kicker='TECHNIQUE',
         top=720)  # V2 (audit C-020-2 V-LABEL-COVER): the stack sat on the left-corner player; lower-left court is empty
    item('caption', S(26), t1, text='FAKE ONLY WHEN HE COMES HARD', sub='a defender in balance will not bite')

    # =========================================================================================== CH8 EXAMPLE 3: STRONG-SIDE HELP
    # V3 (owner 20 Dec): no side step. O3 sees the strong-side helper (X4) ready on the baseline, drives anyway, X4 commits
    # to the ball, O4 stays in the corner, kick-out to the corner, open catch-and-shoot three.
    card(8, 'Example 3 · strong-side help')
    e3 = M['ex3']
    dr3, cm3, k3, k3c, sh3 = e3['drive'], e3['commit'], e3['kick2'], e3['kick2_c'], e3['shot']
    t0, t1 = cut['ch8'], cut['ch9']
    clip('08-ex3', t0, t1, 'ex3', [(t0, 0.6), (W(27, 'control') + 0.2, CATCH - 0.1), (W(27, 'middle') + 0.4, CATCH + 0.6),
                                   (W(28, 'baseline'), CATCH + 1.0), (W(28, 'there') + 0.2, dr3 - 0.05), (W(29, 'helper') + 0.3, dr3),
                                   (W(29, 'drive'), dr3 + 0.05), (W(29, 'commit'), cm3 + 0.05), (W(29, 'His'), k3 - 0.2), (W(29, 'open'), k3 - 0.05),
                                   (W(30, 'Pass'), k3 + 0.02), (W(30, 'corner') + 0.4, k3c), (W(30, 'Open'), sh3), (W(30, 'three') + 0.6, sh3 + 1.0),
                                   (t1, DUR['ex3'])],
         [key(t0, CAM_MAIN), key(W(27, 'control') - 0.3, CAM_WING), key(t1, CAM_WING)],
         markers(t0, t1) + [co('ex3', W(27, 'control') - 0.2, W(28, 'there'), label=False), space(-4.0, 7.0, W(27, 'middle') - 0.1, W(28, 'baseline'), 0.8, RED),
                            ring('X4', W(28, 'help') - 0.15, W(29, 'commit') - 0.05, WHITE, 0.95, True), ring('X4', W(29, 'commit'), W(30, 'Pass'), RED, 0.95),
                            route('O3', dr3, k3, W(29, 'drive') - 0.2, t1, GOLD),
                            space(-6.85, 1.3, W(29, 'His') - 0.1, W(30, 'Open') + 0.4, 0.8), ring('O4', W(29, 'His'), t1, GOLD, 0.95, True)]
         + passes('ex3', W(30, 'Pass') - 0.2, t1, GOLD, t_lo=k3 - 0.01),
         [pin('X3', 'TAKES AWAY THE MIDDLE', W(27, 'middle') - 0.3, W(28, 'help') - 0.1, 'red'),
          pin('X4', 'STRONG-SIDE HELP · READY', W(28, 'help') - 0.1, W(29, 'drive') - 0.15, 'white'),
          pin('O3', 'DRIVE ANYWAY', W(29, 'drive') - 0.1, W(29, 'commit') - 0.1, 'gold'),
          pin('X4', 'COMMITS TO THE BALL', W(29, 'commit') - 0.05, W(30, 'Pass') - 0.1, 'red'),
          pin('O4', 'OPEN', W(29, 'His'), W(30, 'Open') - 0.15, 'gold'), pin('O4', 'OPEN THREE', W(30, 'Open') - 0.1, t1, 'gold')], maxv=0.85)
    item('name', S(27) - 0.2, S(28) - 0.1, text='EXAMPLE 3', sub='Under control. He takes away the middle.', kicker='READ: STRONG-SIDE HELP IS READY')
    item('badge', W(29, 'drive') - 0.2, W(30, 'three') + 0.2, text='SLOW MOTION')
    item('caption', W(30, 'drive') - 0.2, t1, text='THE DRIVE CREATES THE HELP', sub='the pass creates the open shot')

    # =========================================================================================== CH9 READING THE HELP
    card(9, 'Beat one defender. Then read the next.')
    hp, kc = M['ex4']['help'], M['ex4']['kick2']
    t0, t1 = cut['ch9'], r3(S(33) - 0.2)
    clip('09-help', t0, t1, 'ex4', [(t0, CATCH + 0.2), (W(31, 'changes') + 0.2, M['ex4']['drive'] + 0.5), (W(31, 'help') + 0.2, hp + 0.3),
                                    (S(32), hp + 0.6), (W(32, 'home') + 0.3, kc - 0.2), (t1, kc - 0.15)],
         [key(t0, CAM_WING), key(S(32) - 0.3, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [route('O3', M['ex4']['drive'], kc, t0, t1, GOLD), ring('X1', S(32) - 0.1, t1, GOLD, 1.05, True), cov('X1', 'O1', W(32, 'coming') - 0.1, t1, WHITE)],
         [pin('X1', 'NEAREST HELPER', S(32), W(32, 'coming') - 0.1, 'gold'), pin('X1', 'COMING TO THE BALL', W(32, 'coming'), t1, 'red')], maxv=0.7)
    item('badge', S(32) - 0.1, t1, text='SLOW MOTION')
    t0, t1 = r3(S(33) - 0.2), cut['ch10']
    gIf = W(33, 'If', 1)
    clip('09-two', t0, gIf - 0.15, 'ex2', [(t0, M['ex2']['gather'] - 0.6), (gIf - 0.15, M['ex2']['layup'] + 0.3)], [key(t0, CAM_DRIVE), key(gIf - 0.15, CAM_DRIVE)],
         markers(t0, gIf - 0.15) + [ring('O3', t0 + 0.1, gIf - 0.15, GOLD, 1.0)], [pin('O3', 'NOBODY COMES: FINISH', t0 + 0.1, gIf - 0.15, 'gold')])
    clip('09-two-b', gIf - 0.15, t1, 'ex4', [(gIf - 0.15, hp + 0.9), (W(33, 'open') + 0.2, kc - 0.15), (t1, kc - 0.1499)], [key(gIf - 0.15, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(gIf - 0.15, t1) + [ring('X1', gIf, t1, RED, 1.0), ring('O1', W(33, 'man') - 0.1, t1, GOLD, 1.05, True), cov('X1', 'O1', gIf, t1, RED)],
         [pin('O1', 'HIS MAN IS OPEN', W(33, 'man') - 0.1, t1, 'gold')])
    item('caption', t0 + 0.1, gIf - 0.2, text='NO HELP → FINISH')
    item('caption', gIf, t1, text='HELP COMES → HIS MAN IS OPEN')

    # =========================================================================================== CH10 EXAMPLE 4: DRIVE AND KICK
    card(10, 'Example 4 · the top defender helps')
    sh4, kc4 = M['ex4']['shot'], M['ex4']['kick2_c']
    t0, t1 = cut['ch10'], cut['ch11']
    clip('10-ex4', t0, t1, 'ex4', [(t0, 0.6), (W(34, 'beats') + 0.2, M['ex4']['drive'] + 0.3), (S(35), hp - 0.05), (W(35, 'stop') + 0.3, hp + 0.9),
                                   (W(36, 'stops') + 0.2, kc - 0.2), (W(36, 'kicks') + 0.1, kc + 0.05), (W(36, 'open') + 0.3, kc4 + 0.05),
                                   (W(37, 'vision') + 0.1, kc4 + 0.25), (W(37, 'shoot') + 0.3, sh4 + 0.4), (t1, DUR['ex4'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('ex4', W(36, 'kicks') - 0.3, t1) + calls('ex4') +
         [route('O3', M['ex4']['drive'], kc, W(34, 'beats') - 0.2, W(36, 'kicks'), GOLD), ring('X1', S(35) - 0.1, W(36, 'kicks'), RED, 1.0),
          route('O1', hp, kc4, W(37, 'moved') - 0.4, t1, WHITE, True), window('ex4', 'O1', kc4, sh4, W(36, 'open'), W(37, 'shoot') + 0.6, d='X1')],
         [pin('X1', 'LEAVES HIS MAN', S(35) + 0.1, W(36, 'stops') - 0.1, 'red'), pin('O3', 'STOPS UNDER CONTROL', W(36, 'stops') - 0.1, W(36, 'open'), 'gold'),
          pin('O1', 'IN THE DRIVER\'S VISION', W(37, 'moved') - 0.1, t1, 'gold')], maxv=0.85)
    item('name', S(34) - 0.2, S(35) - 0.1, text='EXAMPLE 4', sub='Beat him to the middle. Read the help.', kicker='READ: HELP FROM THE TOP')
    item('caption', W(36, 'kicks'), t1, text='DRIVE AND KICK', sub='the helper\'s man is open')

    # =========================================================================================== CH11 EXAMPLE 5: THE EXTRA PASS
    card(11, 'Example 5 · the second rotation')
    ex5 = M['ex5']
    t0, t1 = cut['ch11'], r3(S(41) - 0.2)
    clip('11-ex5', t0, t1, 'ex5', [(t0, ex5['drive'] - 0.6), (W(38, 'first') + 0.1, ex5['help'] + 0.1), (W(38, 'second') + 0.2, ex5['kick2'] - 0.3),
                                   (W(39, 'kickout') + 0.1, ex5['kick2'] + 0.1), (W(39, 'Another') + 0.1, ex5['kick2_c'] - 0.05), (W(39, 'close') + 0.3, ex5['kick2_c'] + 0.6),
                                   (W(40, 'open') + 0.1, ex5['extra'] - 0.05), (W(40, 'pass') + 0.3, ex5['extra_c'] + 0.1), (t1, ex5['shot'] + 1.1)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('ex5', t0, t1) + calls('ex5') +
         [ring('X1', W(38, 'first') - 0.1, W(39, 'kickout'), RED, 1.0), ring('X2', W(39, 'Another') - 0.15, W(40, 'pass'), RED, 1.0, True),
          ring('O2', W(40, 'own') - 0.1, t1, GOLD, 1.05, True), cov('X2', 'O2', W(40, 'own') - 0.1, W(40, 'pass') + 0.4, RED)],
         [pin('X1', '1ST ROTATION', W(38, 'first'), W(39, 'kickout') - 0.1, 'red'), pin('X2', '2ND ROTATION', W(39, 'Another'), W(40, 'open') - 0.1, 'red'),
          pin('O2', 'OPEN', W(40, 'open') - 0.05, t1, 'gold')], maxv=0.92)
    item('name', S(38) - 0.2, S(39) - 0.1, text='EXAMPLE 5', sub='The first advantage creates a second rotation.', kicker='READ: ROTATION UP')
    item('caption', W(40, 'One'), t1, text='ONE MORE PASS')
    t0, t1 = r3(S(41) - 0.2), cut['ch12']
    clip('11-ex5-game', t0, t1, 'ex5', [(t0, ex5['kick2'] - 0.4), (t1, DUR['ex5'])], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + passes('ex5', t0, t1, GOLD), maxv=1.0)
    item('badge', S(41) - 0.1, t1, text='GAME SPEED')
    item('caption', S(41), t1, text='GOOD SHOT → GREAT SHOT', sub='the extra pass beats rotations')  # V2: SYS-3/7 fit (top, ends before the rim)

    # =========================================================================================== CH12 COMMON MISTAKES
    card(12, 'Mistake → better decision')
    #     line corr-word bad          kt (play t at the correction)  label                              good   pg (play t)         verdict             fix text                         rings  cam
    MI = [(42, 'Read', 'm-predet', M['m-predet']['shot'] + 0.5, 'PREDETERMINING THE DECISION', 'fake', fk - 0.6, 'BETTER DECISION', 'READ THE CLOSEOUT · THEN DECIDE', ['O3'], CAM_WING),
          (43, 'Shoot', 'm-hold', M['m-hold']['reset'] - 0.2, 'HOLDING THE BALL TOO LONG', 'ex1', CATCH - 0.4, 'BETTER DECISION', 'DECIDE IN LESS THAN A SECOND', ['O3'], CAM_WING),
          (44, 'Attack', 'm-into', M['m-into']['stuck'] + 0.2, 'DRIVING INTO THE DEFENDER', 'ex2', dr2 - 0.3, 'CORRECT EXECUTION', 'ATTACK HIS HIP · NOT HIS CHEST', ['O3'], CAM_DRIVE),
          (45, 'See', 'm-nohelp', M['m-nohelp']['shot'] + 0.4, 'ATTACKING WITHOUT READING THE HELP', 'ex4', hp + 0.4, 'BETTER DECISION', 'SEE THE HELPER · PASS TO HIS MAN', ['O3', 'X1'], CAM_MAIN_CAP),
          (46, 'Make', 'm-noextra', M['m-noextra']['shot'] + 0.5, 'MISSING THE EXTRA PASS', 'ex5', ex5['kick2_c'] - 0.2, 'BETTER DECISION', 'MAKE ONE MORE PASS', ['O1', 'O2'], CAM_MAIN_CAP)]
    for i, (k, cw, bad, kt, txt, good, pg, vlab, fix, rg, cm) in enumerate(MI):
        a = cut['ch12'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 46 else cut['ch13']
        gc = r3(W(k, cw) - 0.2)
        pb = max(0.0, kt - (gc - max(a, S(k) - 0.3)) * 0.95)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc, kt)], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg[:1]])
        gb = min(DUR[good], pg + (b - gc))
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cm), key(b, cm)],
             std(good, gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg[-1:]] + calls(good))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label=vlab, hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    card(13, 'Read. Decide. Make it pay.')
    t0 = cut['ch13']
    cut['summary'] = r3(S(48) - 0.2)
    cut['outro'] = r3(S(49) - 0.35)   # V3: the E2AL-001 outro voice, timed as in 001 (screen 0.35 s before the aligned 'E2A')
    t1 = cut['summary']
    clip('13-table', t0, t1, 'base', [(t0, CATCH - 0.15), (t1, CATCH - 0.1499)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], std('base', t0, t1))
    gF = W(47, 'Five')
    cols = [{'text': f'EX {n}', 'at': r3(gF + 0.15 * n)} for n in range(1, 6)]
    item('table', t0 + 0.05, t1 + 0.3, heading='ONE START · FIVE ANSWERS', cols=cols, rows=[
        {'label': 'The defense', 'at': r3(W(47, 'defense') - 0.1), 'cells': ['Late closeout', 'Flies out', 'Strong-side help', 'Top defender helps', 'Second rotation']},
        {'label': 'The answer', 'at': r3(W(47, 'answer') - 0.1), 'cells': ['Catch and shoot', 'Drive past him', 'Kick to the corner', 'Drive and kick', 'Extra pass']}])
    t0, t1 = cut['summary'], cut['outro']
    clip('13-summary', t0, t1, 'ex5', [(t0, ex5['kick2'] - 0.5), (t1, DUR['ex5'])], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std('ex5', t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'READ BEFORE THE CATCH', 'at': r3(W(48, 'Read') - 0.1)}, {'text': 'CATCH READY', 'at': r3(W(48, 'Catch') - 0.1)},
        {'text': 'LATE CLOSEOUT: SHOOT', 'at': r3(W(48, 'late') - 0.15)}, {'text': 'FLYING CLOSEOUT: DRIVE', 'at': r3(W(48, 'flying') - 0.15)},
        {'text': 'READ THE HELP · KICK IT OUT', 'at': r3(W(48, 'Read', 1) - 0.1)}, {'text': 'MAKE THE EXTRA PASS', 'at': r3(W(48, 'Make') - 0.1)}])
    clip('14-end', t1, END, 'ex5', [(t1, DUR['ex5']), (END, DUR['ex5'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', gR + 0.4, cut['outro'])
    item('progress', gR, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-020-attacking-closeouts', 'title': 'E2A LEARN 020 - Attacking Defensive Closeouts', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'WING': CAM_WING, 'CLOSE': CAM_CLOSE, 'DRIVE': CAM_DRIVE, 'SUM': CAM_SUM}}
    read_time(learn)
    return {'episode': ep, 'learn': learn}, meta


def read_time(learn, wps=3.3, base=0.6):
    """SYS-7 (owner 2026-12-13, same as E2AL-003 V3 834cb64b): every caption / point is on screen >= words / 3.3 + 0.6 s.
    A short one is extended (its 'to' only, never its 'from' = voice anchor) up to the next item of the same type"""
    nw = lambda t: len(str(t).replace('·', ' ').replace('→', ' ').split())
    short = []
    for typ in ('caption', 'point'):
        its = sorted([x for x in learn if x['type'] == typ], key=lambda x: x['from'])
        for k, x in enumerate(its):
            lim = its[k + 1]['from'] - 0.05 if k + 1 < len(its) else x['to'] + 3.0
            if typ == 'caption':
                need = x['from'] + nw(x['text'] + ' ' + x.get('sub', '')) / wps + base
            else:
                at = lambda p: p['at'] if p['at'] >= x['from'] - 1e-6 else x['from'] + p['at']
                need = max([x['from'] + nw(x['heading']) / wps + base] + [at(p) + nw(p['text']) / wps + base for p in x['items']])
            if need > x['to'] + 1e-6:
                x['to'] = r3(max(x['to'], min(need, lim)))
                if need > x['to'] + 0.05:
                    short.append((typ, x.get('text') or x.get('heading'), r3(need - x['to'])))
    for typ, t, miss in short:
        print(f'SYS-7 reading time: {typ} {t!r} still {miss} s short', file=sys.stderr)
    return short


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    _fit = os.path.join(D, 'e2al020.fit.words.json')
    ap.add_argument('--words', default=_fit if os.path.exists(_fit) else os.path.join(D, 'e2al020.est.words.json'))
    ap.add_argument('--voice', default='e2al020/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # SYS-3 (owner 2026-12-13): no caption over the ball / the ball handler: moved to the top, else the build fails
    sys.path.insert(0, os.path.join(D, '..', '..', 'tools'))
    from caption_cover import check as caption_check
    left = caption_check(props, fix=True)
    assert not left, ('SYS-3: captions still cover the ball / the ball handler', left)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
