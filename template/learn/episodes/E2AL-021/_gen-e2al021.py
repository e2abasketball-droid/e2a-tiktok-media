#!/usr/bin/env python3
"""E2A LEARN 021 - The Hammer Action (E2AL-021). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps) =
Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components: routes, ghost routes, the
flat screen marker ('screen'), pass dashes, shot window, rings, pins, floor text and the Learn items (chapter, point,
name, caption, badge, verdict, table, summary).

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words (one Nathaniel take,
_voice.py -> e2al021.fit.words.json). No spoken chapter titles: each chapter card sits in a >= 2.4 s pause before the
chapter's first line.

Plays: plays.py (ONE alignment; only the defense changes; every decision answers it).

  python3 learn/episodes/E2AL-021/_gen-e2al021.py --out /tmp/e2al21/props.json --meta /tmp/e2al21/meta.json \
      [--words learn/episodes/E2AL-021/e2al021.fit.words.json --voice e2al021/mix.final.wav]
"""
import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al21-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the Hammer Action', 'Initial offensive spacing', 'Baseline penetration',
            'The weak-side back screen', 'Shooter relocation', 'Executing the Hammer pass', 'Reading defensive reactions',
            'Alternative offensive solutions', 'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 8, 13, 17, 21, 25, 29, 36, 42, 48]           # first script line of each chapter
NCH = len(CHAPTERS)
CARD = 2.35
B = M['base']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.6)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))
CAM_LPANEL = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
LOW = (-7.4, 7.2, -0.2, 6.2)                                 # the baseline half: drive, help, screen, corner
CAM_LOW = cam(LOW, pitch=44, safe=(0.04, 0.04, 0.13, 0.11))
CAM_LOW_P = cam(LOW, pitch=44, safe=(0.04, 0.34, 0.13, 0.11))
WEAK = (-7.4, 0.8, -0.1, 6.6)                                # weak side: sink, screen, fade, corner
CAM_WEAK = cam(WEAK, pitch=40, yaw=8, safe=(0.05, 0.05, 0.13, 0.12))
CAM_WEAK_P = cam(WEAK, pitch=40, yaw=8, safe=(0.05, 0.36, 0.13, 0.12))
SCREEN = (-3.9, 0.3, 1.4, 5.4)                               # the back screen, close
CAM_SCREEN = cam(SCREEN, pitch=30, yaw=12, safe=(0.06, 0.06, 0.14, 0.12))
CORNER = (-7.6, -4.2, -0.1, 3.6)
CAM_CORNER = cam(CORNER, pitch=30, yaw=18, safe=(0.06, 0.06, 0.14, 0.12))
DRIVE = (0.2, 7.2, -0.1, 7.2)
CAM_DRIVE = cam(DRIVE, pitch=38, yaw=-10, safe=(0.05, 0.05, 0.13, 0.12))
# '_N' cameras leave the top band free for the READ/ENTRY name block (title over the backboard otherwise)
CAM_MAIN_N = cam(COURT, safe=(0.03, 0.03, 0.36, 0.09))
CAM_LOW_N = cam(LOW, pitch=44, safe=(0.04, 0.04, 0.36, 0.11))
CAM_DRIVE_N = cam(DRIVE, pitch=38, yaw=-10, safe=(0.05, 0.05, 0.36, 0.12))
CAM_INTRO = {**CAM_MAIN, 'yaw': -22, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
ghost = lambda p, pts, fr, to, color=GOLD, label=None: {'type': 'route', 'player': p, 't0': 0, 't1': 0.01, 'pts': [E(*q) for q in pts], 'color': color, 'dashed': True,
                                                        'consume': False, **({'label': label, 'labelYaw': 0} if label else {}), 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.5, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}


def window(shooter, t0, t1, fr, to, d='X2'):
    return {'type': 'shotWindow', 'shooter': shooter, 't0': r3(t0), 't1': r3(t1), 'defender': d, 'from': fr, 'to': to}


def ppos(k, pid, t):
    tr = PL[k]['tracks'][pid]
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return tr[-1][1], tr[-1][2]


def scr(k, fr, to, screener='O4', target='X2', t_play=None):
    """flat floor T under the screener, facing the defender he screens (engine frame)"""
    tp = t_play if t_play is not None else M[k].get('hscreen_hit') or M[k].get('hscreen', 3.0)
    a, b = ppos(k, screener, tp), ppos(k, target, tp)
    return {'type': 'screen', 'player': screener, 'n': 1, 'flat': True, 'facing': r3(math.atan2(b[1] - a[1], b[0] - a[0])), 'from': fr, 'to': to}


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

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr_=(), maxv=1.0):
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
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv(ov), 'screen': conv(scr_), 'sfx': []})
        return p2g

    def freeze(sid, t0, t1, play, pt, cams, ov=(), scr_=()):
        return clip(sid, t0, t1, play, [(t0, pt), (t1, pt + 0.0001)], cams, ov, scr_)

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    g1 = W(0, 'One')
    clip('00-open', t0, t1, 'base', [(t0, 0.0), (g1 - 0.2, 0.5), (W(0, 'screen') + 0.2, 2.75), (W(0, 'pass') + 0.2, 3.55),
                                     (W(0, 'corner') - 0.1, 4.4), (W(0, 'watching') + 0.2, 4.8), (t1, 6.4)],
         [key(0, CAM_INTRO), key(g1 - 0.4, CAM_LOW), key(t1, push(CAM_LOW, 0.97), 'linear')],
         markers(g1 - 0.5, t1) + [scr('base', W(0, 'screen') - 0.1, t1), route('O1', 0.55, 3.05, W(0, 'drive') - 0.1, t1, GOLD),
                                  route('O2', B['fade'], B['fade_end'], W(0, 'screen'), t1, GOLD), ring('O2', W(0, 'corner') - 0.2, t1, GOLD, 1.0, True)]
         + passes('base', W(0, 'pass') - 0.3, t1, GOLD),
         [pin('O1', 'ONE DRIVE', W(0, 'drive') - 0.1, W(0, 'screen') - 0.1, 'gold'), pin('O4', 'ONE SCREEN', W(0, 'screen') - 0.1, W(0, 'pass') - 0.1, 'gold'),
          pin('O2', 'OPEN CORNER', W(0, 'corner') - 0.1, t1, 'gold')], maxv=1.0)
    item('intro', 0, g1 - 0.5, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE HAMMER', 'ACTION'],
         sub='Baseline drive. Weak-side back screen. The pass to the corner.', code='E2AL-021')

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'A drive, a screen and a pass nobody sees coming')
    t0, t1 = cut['ch1'], cut['ch2']
    clip('01-intro', t0, t1, 'deep', [(t0, 0.2), (W(1, 'simple') - 0.1, 0.55), (Ee(1), 1.6), (W(2, 'collapses') + 0.3, 2.3), (W(2, 'screen'), 2.8),
                                      (W(2, 'shooter') + 0.2, 3.35), (W(3, 'ball') - 0.2, 3.95), (W(3, 'air') + 0.3, 4.05), (t1, 4.12)],
         [key(t0, CAM_MAIN), key(S(2), CAM_LOW_P), key(t1, push(CAM_LOW_P, 0.96), 'linear')],
         markers(t0, t1) + [route('O1', 0.55, 3.05, W(1, 'baseline') - 0.2, t1, GOLD), ring('X5', W(2, 'collapses') - 0.1, W(2, 'screen'), RED, 1.0),
                            ring('X2', W(2, 'collapses') - 0.1, W(2, 'screen'), RED, 1.0), scr('deep', W(2, 'screen') - 0.1, t1),
                            route('O2', M['deep']['fade'], M['deep']['fade_end'], W(2, 'hides') - 0.2, t1, GOLD)] + passes('deep', W(3, 'ball') - 0.4, t1, GOLD),
         [pin('X5', 'COLLAPSES ON THE BALL', W(2, 'collapses') - 0.1, W(2, 'screen') - 0.1, 'red'), pin('O2', 'HIDDEN', W(2, 'hides'), W(3, 'ball') - 0.2, 'gold'),
          pin('O2', 'BALL ALREADY IN THE AIR', W(3, 'ball') - 0.2, t1, 'gold')], maxv=0.8)
    item('point', S(1) - 0.1, t1 + 0.2, heading='The Hammer Action', items=[
        {'text': 'A baseline drive', 'at': r3(W(1, 'baseline') - 0.1)}, {'text': 'The defense collapses', 'at': r3(W(2, 'collapses') - 0.1)},
        {'text': 'A weak-side screen hides the shooter', 'at': r3(W(2, 'screen') - 0.1)}, {'text': 'The pass is already in the air', 'at': r3(W(3, 'ball') - 0.1), 'tone': 'white'}])
    item('badge', W(3, 'ball') - 0.3, t1, text='SLOW MOTION')

    # =========================================================================================== CH2 UNDERSTANDING
    card(2, 'Four parts. One rhythm.')
    t0, t1 = cut['ch2'], cut['ch3']
    clip('02-whole', t0, t1, 'base', [(t0, 0.0), (S(4), 0.2), (W(4, 'drives') - 0.1, 0.55), (Ee(4), 1.55), (W(5, 'comes'), 1.75), (W(5, 'paint') + 0.1, 2.45),
                                      (W(6, 'screener'), 2.6), (W(6, 'helper') + 0.1, 3.1), (W(6, 'corner') + 0.2, 3.5), (W(7, 'Hammer'), 3.55),
                                      (W(7, 'defense') + 0.1, 4.45), (W(7, 'shoot'), 4.8), (t1, 6.6)],
         [key(t0, CAM_MAIN), key(S(4), CAM_LOW), key(t1, CAM_LOW)],
         markers(t0, t1) + calls('base') +
         [route('O1', 0.55, 3.05, W(4, 'drives') - 0.2, t1, GOLD), ring('X5', W(5, 'help') - 0.1, W(6, 'screener'), RED, 1.0, True),
          route('X2', 1.5, 2.4, W(5, 'shooters') - 0.1, W(6, 'helper') + 0.5, RED), ring('X2', W(5, 'sinks') - 0.1, t1, RED, 1.0),
          scr('base', W(6, 'back') - 0.1, t1), route('O2', B['fade'], B['fade_end'], W(6, 'fades') - 0.2, t1, GOLD),
          window('O2', B['hammer_c'], B['shot'], W(7, 'Catch') - 0.2, t1)] + passes('base', W(7, 'Hammer') - 0.3, t1, GOLD),
         [pin('O1', 'BASELINE DRIVE', W(4, 'drives') - 0.1, W(5, 'help') - 0.1, 'gold'), pin('X5', 'THE HELP', W(5, 'help') - 0.1, W(5, 'shooters') - 0.1, 'red'),
          pin('X2', 'SINKS INTO THE PAINT', W(5, 'shooters'), W(6, 'screener') - 0.1, 'red'), pin('O4', 'BACK SCREEN ON THE HELPER', W(6, 'screener'), W(6, 'shooter') - 0.1, 'gold'),
          pin('O2', 'FADES TO THE CORNER', W(6, 'shooter'), W(7, 'Hammer') - 0.1, 'gold'), pin('O2', 'OPEN THREE', W(7, 'Catch'), t1, 'gold')], maxv=1.0)
    item('point', S(4) - 0.1, t1 + 0.2, heading='The whole action', items=[
        {'text': '1 · Baseline drive', 'at': r3(W(4, 'drives') - 0.1)}, {'text': '2 · The help sinks into the paint', 'at': r3(W(5, 'help') - 0.1)},
        {'text': '3 · Back screen on the helper · fade', 'at': r3(W(6, 'back') - 0.1)}, {'text': '4 · The Hammer pass', 'at': r3(W(7, 'Hammer') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH3 INITIAL SPACING
    card(3, 'Five players. Five jobs.')
    t0, t1 = cut['ch3'], cut['ch4']
    freeze('03-spacing', t0, t1, 'base', 0.3, [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.95), 'linear')],
           markers(t0, t1) +
           [ring('O1', W(9, 'One') - 0.1, W(10, 'Two') - 0.1, GOLD, 1.05, True), ghost('O1', [(5.3, 5.5), (5.75, 4.25), (5.15, 2.6), (3.85, 1.6), (2.6, 1.3)], W(9, 'attack') - 0.1, t1, GOLD),
            ring('O2', W(10, 'Two') - 0.1, W(11, 'Four') - 0.1, GOLD, 1.05, True), ghost('O2', [(-5.6, 5.05), (-6.5, 3.35), (-6.85, 1.05)], W(10, 'fades') - 0.1, t1, GOLD),
            ring('O4', W(11, 'Four') - 0.1, W(12, 'Five') - 0.1, GOLD, 1.05, True), ghost('O4', [(-3.25, 1.95), (-2.15, 3.4)], W(11, 'screens') - 0.1, t1, GOLD),
            ring('O5', W(12, 'Five') - 0.1, W(12, 'three') - 0.1, GOLD, 1.05, True), ring('O3', W(12, 'three') - 0.1, t1, GOLD, 1.05, True),
            ftext('CORNER', -6.7, 0.55, W(10, 'corner') - 0.1, t1, 0.42, GOLD)],
           [pin('O1', '1 · DRIVER', W(9, 'One') - 0.1, t1, 'gold'), pin('O2', '2 · SHOOTER', W(10, 'Two') - 0.1, t1, 'gold'),
            pin('O4', '4 · SCREENER', W(11, 'Four') - 0.1, t1, 'gold'), pin('O5', '5 · HIGH POST', W(12, 'Five') - 0.1, t1, 'white'),
            pin('O3', '3 · SAFETY', W(12, 'three') - 0.1, t1, 'white')])
    item('point', S(8) - 0.1, t1 + 0.2, heading='Five players · five jobs', items=[
        {'text': '1 · Attack the baseline, draw help', 'at': r3(W(9, 'One') - 0.1)}, {'text': '2 · Wait, then fade to the corner', 'at': r3(W(10, 'Two') - 0.1)},
        {'text': '4 · Screen the helper on time', 'at': r3(W(11, 'Four') - 0.1)}, {'text': '5 · Hold the high post', 'at': r3(W(12, 'Five') - 0.1), 'tone': 'white'},
        {'text': '3 · Safety at the top · outlet', 'at': r3(W(12, 'three') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH4 BASELINE PENETRATION
    card(4, 'No help, no Hammer.')
    t0, t1 = cut['ch4'], r3(S(15) - 0.2)
    clip('04-drive', t0, t1, 'base', [(t0, 0.0), (S(13), 0.3), (W(14, 'Attack'), 0.55), (W(14, 'rim') + 0.2, 3.05), (t1, 3.1)],
         [key(t0, CAM_MAIN), key(W(14, 'Attack') - 0.3, CAM_DRIVE), key(t1, CAM_DRIVE)],
         markers(t0, t1) + [route('O1', 0.55, 3.05, W(14, 'Attack') - 0.2, t1, GOLD), space(1.7, 1.35, W(14, 'front') - 0.1, t1, 0.7)],
         [pin('O1', 'SPEED', W(14, 'speed') - 0.15, W(14, 'Get') - 0.1, 'gold'), pin('O1', 'FRONT OF THE RIM', W(14, 'front') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(13), W(14, 'Attack') - 0.2, text='THE DRIVE MUST CREATE HELP')
    t0, t1 = r3(S(15) - 0.2), r3(S(16) - 0.2)
    clip('04-help', t0, t1, 'base', [(t0, 1.25), (W(15, 'big') - 0.1, 1.55), (W(15, 'ball') + 0.2, 2.2), (W(15, 'weak'), 2.25), (W(15, 'rim') + 0.2, 2.6), (t1, 2.75)],
         [key(t0, CAM_LOW), key(t1, push(CAM_LOW, 0.95), 'linear')],
         markers(t0, t1) + [ring('X5', W(15, 'big') - 0.15, t1, RED, 1.0, True), route('X5', 1.6, 2.6, W(15, 'big') - 0.1, t1, RED),
                            ring('X2', W(15, 'weak') - 0.15, t1, RED, 1.0, True), route('X2', 1.5, 2.4, W(15, 'weak') - 0.1, t1, RED)] + calls('base'),
         [pin('X5', 'STOPS THE BALL', W(15, 'steps') - 0.1, t1, 'red'), pin('X2', 'PROTECTS THE RIM', W(15, 'sinks') - 0.1, t1, 'red')], maxv=0.8)
    item('badge', S(15) - 0.1, t1, text='SLOW MOTION')
    t0, t1 = r3(S(16) - 0.2), cut['ch5']
    clip('04-eyes', t0, t1, 'base', [(t0, 2.6), (W(16, 'score') + 0.3, 3.3), (t1, 3.35)], [key(t0, CAM_DRIVE), key(t1, push(CAM_DRIVE, 0.9), 'linear')],
         markers(t0, t1) + [ring('O1', t0 + 0.1, t1, GOLD, 1.0, True)], [pin('O1', 'EYES ON THE RIM', W(16, 'Eyes') - 0.1, t1, 'gold')], maxv=0.6)
    item('caption', S(16), t1, text='THREATEN THE SCORE', sub='make them believe you are going to score')

    # =========================================================================================== CH5 THE WEAK-SIDE BACK SCREEN
    card(5, 'The screen decides the Hammer.')
    st, hit = B['hscreen'], B['hscreen_hit']
    t0, t1 = cut['ch5'], r3(S(19) - 0.2)
    clip('05-screen', t0, t1, 'base', [(t0, 1.0), (S(18), 1.3), (W(18, 'sinks') + 0.3, 2.3), (W(18, 'Then') - 0.1, 2.35), (W(18, 'back') + 0.1, st - 0.02),
                                       (t1, st + 0.05)],
         [key(t0, CAM_LOW), key(S(18) - 0.1, CAM_LOW), key(S(18) + 1.1, CAM_SCREEN), key(t1, CAM_SCREEN)],   # V2 (C-021-3): drive + shooter in frame during 'THE KEY: TIMING'
         markers(t0, t1) + [ring('X2', W(18, 'helper') - 0.15, t1, RED, 1.0, True), route('X2', 1.5, 2.4, W(18, 'helper') - 0.1, t1, RED),
                            route('O4', 1.6, st, W(18, 'Then') - 0.2, t1, GOLD), scr('base', W(18, 'sets') - 0.05, t1),
                            ghost('X2', [(-1.25, 3.85), (-4.5, 2.3), (-6.6, 1.3)], W(18, 'corner') - 0.2, t1, RED)],
         [pin('O4', 'WAITS', W(18, 'waits') - 0.1, W(18, 'Then') - 0.1, 'white'), pin('X2', 'SINKS', W(18, 'sinks') - 0.1, W(18, 'Then') - 0.1, 'red'),
          pin('O4', 'ON HIS BACK', W(18, 'back') - 0.15, t1, 'gold')], maxv=0.6)
    item('caption', S(17), S(18) - 0.2, text='THE KEY: TIMING')
    item('caption', W(18, 'between') - 0.1, t1, text='BETWEEN THE HELPER AND THE CORNER')
    t0, t1 = r3(S(19) - 0.2), r3(S(20) - 0.2)
    freeze('05-legal', t0, t1, 'base', st + 0.12, [key(t0, CAM_SCREEN), key(t1, push(CAM_SCREEN, 0.9), 'linear')],
           markers(t0, t1) + [scr('base', t0, t1), ring('O4', t0 + 0.1, t1, GOLD, 1.0, True)],
           [pin('O4', 'SET · STILL', W(19, 'Set') - 0.1, t1, 'gold')])
    item('badge', S(19) - 0.1, t1, text='FREEZE')
    item('point', S(19) - 0.1, t1 + 0.2, heading='A legal screen', items=[
        {'text': 'Set and still', 'at': r3(W(19, 'Set') - 0.05)}, {'text': 'Feet wide', 'at': r3(W(19, 'feet') - 0.05)}, {'text': 'Arms in', 'at': r3(W(19, 'arms') - 0.05)}])
    t0, gOn, t1 = r3(S(20) - 0.2), r3(W(20, 'On') - 0.15), cut['ch6']
    me = M['m-early']
    clip('05-early', t0, gOn, 'm-early', [(t0, 1.3), (gOn, 3.2)], [key(t0, CAM_WEAK), key(gOn, CAM_WEAK)],
         markers(t0, gOn) + [scr('m-early', t0, gOn, t_play=2.4), ring('X2', t0 + 0.2, gOn, RED, 1.0), route('X2', 1.6, 3.4, t0 + 0.2, gOn, RED)] + calls('m-early'),
         [pin('X2', 'SEES IT · AVOIDS IT', W(20, 'sees') - 0.1, gOn, 'red')], maxv=1.0)
    clip('05-ontime', gOn, t1, 'base', [(gOn, hit - 0.4), (W(20, 'cannot') + 0.2, hit + 0.15), (t1, hit + 1.6)], [key(gOn, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(gOn, t1) + [scr('base', gOn, t1), ring('X2', gOn + 0.1, t1, RED, 1.0), route('X2', hit, hit + 1.6, W(20, 'cannot'), t1, RED)],
         [pin('X2', 'CANNOT GET BACK', W(20, 'cannot') - 0.1, t1, 'red')], maxv=0.9)
    item('caption', S(20), gOn, text='TOO EARLY', tone='red')
    item('caption', gOn + 0.1, t1, text='ON TIME')

    # =========================================================================================== CH6 SHOOTER RELOCATION
    card(6, 'Wait. Then fade.')
    fd, fe, hc = B['fade'], B['fade_end'], B['hammer_c']
    t0, t1 = cut['ch6'], r3(S(23) - 0.2)
    clip('06-fade', t0, t1, 'base', [(t0, 1.2), (W(22, 'waits'), 1.7), (W(22, 'helps') + 0.2, 2.45), (W(22, 'set') + 0.1, fd + 0.05), (W(22, 'fades'), fd + 0.15),
                                     (W(22, 'corner') + 0.3, fe - 0.15), (t1, fe)],
         [key(t0, CAM_LOW), key(t1, CAM_LOW)],   # V2 (C-021-3): the baseline drive and the fading shooter in one frame
         markers(t0, t1) + [ring('O2', W(22, 'waits') - 0.1, W(22, 'fades'), GOLD, 1.0), ring('X2', W(22, 'defender') - 0.1, W(22, 'When'), RED, 1.0),
                            scr('base', W(22, 'screen') - 0.1, t1), route('O2', fd, fe, W(22, 'fades') - 0.15, t1, GOLD)],
         [pin('O2', 'WAITS', W(22, 'waits') - 0.1, W(22, 'When') - 0.1, 'white'), pin('O2', 'FADES BEHIND THE SCREEN', W(22, 'fades') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(21), W(22, 'waits') - 0.2, text='THE SHOOTER\'S TIMING')
    t0, t1 = r3(S(23) - 0.2), r3(S(24) - 0.2)
    freeze('06-corner', t0, t1, 'base', fe + 0.05, [key(t0, CAM_CORNER), key(t1, push(CAM_CORNER, 0.92), 'linear')],
           markers(t0, t1) + [ring('O2', t0 + 0.1, t1, GOLD, 1.05, True), ftext('DEEP CORNER', -6.4, 0.35, W(23, 'Deep') - 0.1, t1, 0.4, GOLD)],
           [pin('O2', 'FEET BEHIND THE LINE', W(23, 'feet') - 0.1, t1, 'gold')])
    item('badge', S(23) - 0.1, t1, text='FREEZE')
    item('point', S(23) - 0.1, t1 + 0.2, heading='In the corner', items=[
        {'text': 'Deep in the corner', 'at': r3(W(23, 'Deep') - 0.05)}, {'text': 'Feet behind the line', 'at': r3(W(23, 'feet') - 0.05)},
        {'text': 'Shoulders square to the rim', 'at': r3(W(23, 'shoulders') - 0.05)}])
    t0, t1 = r3(S(24) - 0.2), cut['ch7']
    clip('06-before', t0, t1, 'base', [(t0, fe - 0.3), (W(24, 'ball') + 0.2, hc - 0.1), (W(24, 'shoot') + 0.2, hc + 0.05), (t1, hc + 0.1)],
         [key(t0, CAM_CORNER), key(t1, CAM_CORNER)],
         markers(t0, t1) + passes('base', t0, t1, GOLD) + [ring('O2', t0, t1, GOLD, 1.0)],
         [pin('O2', 'SET BEFORE THE BALL', W(24, 'arrives') - 0.1, t1, 'gold')], maxv=0.6)
    item('badge', S(24) - 0.1, t1, text='SLOW MOTION')

    # =========================================================================================== CH7 THE HAMMER PASS
    card(7, 'Over the help. On target.')
    hp, sh = B['hammer'], B['shot']
    t0, t1 = cut['ch7'], r3(S(27) - 0.2)
    clip('07-pass', t0, t1, 'base', [(t0, 2.4), (W(25, 'picks') - 0.1, 3.05), (W(25, 'throws'), hp), (W(25, 'help') + 0.3, hp + 0.3), (W(26, 'defender') + 0.2, hp + 0.6),
                                     (W(26, 'recovery') + 0.2, hc - 0.05), (t1, hc)],
         [key(t0, CAM_LOW), key(t1, CAM_LOW)],
         markers(t0, t1) + passes('base', W(25, 'throws') - 0.2, t1, GOLD) + [ring('X5', W(25, 'over') - 0.15, W(26, 'fast'), RED, 1.0),
                                                                              route('X2', hit, hc, W(26, 'recovery') - 0.3, t1, RED)],
         [pin('O1', 'JUMP STOP · PICK UP', W(25, 'picks') - 0.1, W(25, 'throws') - 0.1, 'gold'), pin('X5', 'OVER THE HELP', W(25, 'over') - 0.1, W(26, 'fast') - 0.1, 'red'),
          pin('X2', 'TOO LATE', W(26, 'recovery') - 0.2, t1, 'red')], maxv=0.7)
    item('badge', S(25) - 0.1, t1, text='SLOW MOTION')
    item('point', S(26) - 0.1, t1 + 0.2, heading='The Hammer pass', items=[
        {'text': 'High enough to clear every defender', 'at': r3(W(26, 'High') - 0.05)}, {'text': 'Fast enough to beat the recovery', 'at': r3(W(26, 'fast') - 0.05)}])
    t0, t1 = r3(S(27) - 0.2), r3(S(28) - 0.2)
    clip('07-catch', t0, t1, 'base', [(t0, hc - 0.1), (W(27, 'pocket') + 0.2, hc + 0.05), (W(27, 'Catch'), hc + 0.08), (W(27, 'shoot') + 0.4, sh + 0.35), (t1, B['shot_in'] + 0.3)],
         [key(t0, CAM_CORNER), key(t1, CAM_CORNER)],
         markers(t0, t1) + [window('O2', hc, sh, W(27, 'Catch') - 0.2, t1)],
         [pin('O2', 'CATCH · RISE · SHOOT', W(27, 'Catch') - 0.1, t1, 'gold')], maxv=1.0)
    t0, t1 = r3(S(28) - 0.2), cut['ch8']
    clip('07-game', t0, t1, 'base', [(t0, 0.25), (t1, DUR['base'])], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + passes('base', t0, t1, GOLD) + [scr('base', t0, t1)], maxv=1.0)
    item('badge', S(28) - 0.1, t1, text='GAME SPEED')
    item('caption', W(28, 'Drive') - 0.1, t1, text='DRIVE · SCREEN · FADE · PASS', sub='one rhythm')

    # =========================================================================================== CH8 READING DEFENSIVE REACTIONS
    card(8, 'Not a set play. A read.')
    dp = M['deep']
    t0, t1 = cut['ch8'], r3(S(30) - 0.2)
    freeze('08-read', t0, t1, 'deep', 0.4, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')], markers(t0, t1))
    item('caption', S(29), t1, text='THE DEFENSE DECIDES THE ANSWER')
    t0, t1 = r3(S(30) - 0.2), r3(S(32) - 0.2)
    clip('08-deep', t0, t1, 'deep', [(t0, 0.5), (W(30, 'sinks') + 0.3, 2.3), (W(30, 'deeper'), 2.6), (W(30, 'recover') + 0.3, dp['hscreen']), (S(31), dp['hscreen_hit'] - 0.1),
                                     (W(31, 'buries') + 0.3, dp['hscreen_hit'] + 0.4), (W(31, 'open') + 0.3, dp['shot']), (t1, dp['shot_in'] + 0.2)],
         [key(t0, CAM_LOW_N), key(t1, CAM_LOW_N)],
         markers(t0, t1) + [ring('X2', W(30, 'sinks') - 0.1, t1, RED, 1.0, True), route('X2', 1.5, 2.5, W(30, 'sinks') - 0.1, W(31, 'buries'), RED),
                            ghost('X2', [(-0.75, 2.75), (-3.4, 3.7), (-6.0, 1.5)], W(30, 'further') - 0.1, W(31, 'buries'), RED, None),
                            scr('deep', W(31, 'screen') - 0.2, t1), route('O2', dp['fade'], dp['fade_end'], W(30, 'recover'), t1, GOLD),
                            window('O2', dp['hammer_c'], dp['shot'], W(31, 'corner') - 0.1, t1)] + passes('deep', W(31, 'screen'), t1, GOLD),
         [pin('X2', 'ALL THE WAY TO THE RIM', W(30, 'sinks') - 0.1, W(30, 'deeper') - 0.1, 'red'), pin('X2', 'FURTHER TO RECOVER', W(30, 'deeper'), W(31, 'buries') - 0.1, 'red'),
          pin('X2', 'BURIED', W(31, 'buries') - 0.1, W(31, 'corner') - 0.1, 'red'), pin('O2', 'WIDE OPEN', W(31, 'corner') - 0.1, t1, 'gold')], maxv=0.9)
    item('name', S(30) - 0.2, S(31) - 0.1, text='READ 1 · DEEP HELP', sub='The deeper he helps, the further he recovers.', kicker='ANSWER: THE HAMMER PASS')
    fn = M['finish']
    t0, t1 = r3(S(32) - 0.2), r3(S(33) - 0.2)
    clip('08-finish', t0, t1, 'finish', [(t0, 0.5), (W(32, 'comes') + 0.2, 1.9), (W(32, 'open') + 0.2, fn['gather'] - 0.3), (W(32, 'Finish') + 0.4, fn['layup_in']), (t1, fn['layup_in'] + 0.4)],
         [key(t0, CAM_MAIN_N), key(t1, CAM_MAIN_N)],
         markers(t0, t1) + [route('O1', 0.55, fn['layup'], t0 + 0.1, t1, GOLD), ring('X5', W(32, 'help') - 0.1, W(32, 'open'), WHITE, 0.95), space(0.9, 1.6, W(32, 'rim') - 0.1, t1, 0.7)],
         [pin('X5', 'STAYS HOME', W(32, 'help') - 0.1, W(32, 'rim') - 0.1, 'white'), pin('O1', 'FINISH', W(32, 'Finish') - 0.2, t1, 'gold')], maxv=1.0)
    item('name', S(32) - 0.2, W(32, 'rim') - 0.2, text='READ 2 · NO HELP', sub='Nobody comes. Do not pass.', kicker='ANSWER: FINISH AT THE RIM')
    sw = M['switch']
    t0, t1 = r3(S(33) - 0.2), r3(S(35) - 0.2)
    clip('08-switch', t0, t1, 'switch', [(t0, 2.2), (W(33, 'switches'), 2.85), (W(33, 'jumps') + 0.1, 3.3), (W(33, 'corner') + 0.2, 3.7), (S(34), 3.75),
                                         (W(34, 'back') + 0.2, sw['seal'] + 0.1), (W(34, 'seals') + 0.3, sw['drop'] - 0.1), (W(34, 'hits') + 0.1, sw['drop'] + 0.1),
                                         (W(34, 'rim') + 0.3, sw['layup']), (t1, sw['layup_in'] + 0.4)],
         [key(t0, CAM_LOW_N), key(t1, CAM_LOW_N)],
         markers(t0, t1) + calls('switch') + [scr('switch', t0, W(34, 'seals')), route('X4', 2.95, 4.3, W(33, 'screeners') - 0.2, t1, RED),
                                              ring('X2', W(34, 'other') - 0.15, t1, RED, 1.0), route('O4', sw['seal'], sw['drop_c'], W(34, 'seals') - 0.2, t1, GOLD)]
         + passes('switch', W(34, 'hits') - 0.3, t1, GOLD),
         [pin('X4', 'SWITCH: JUMPS OUT', W(33, 'screeners') - 0.1, S(34) - 0.1, 'red'), pin('O4', 'SEALS', W(34, 'seals') - 0.1, W(34, 'hits') - 0.1, 'gold'),
          pin('O4', 'LAYUP', W(34, 'rim') - 0.1, t1, 'gold')], maxv=0.9)
    item('name', S(33) - 0.2, S(34) - 0.1, text='READ 3 · THE SWITCH', sub='The screener\'s defender jumps out to the corner.', kicker='ANSWER: HIT THE SCREENER')
    t0, t1 = r3(S(35) - 0.2), cut['ch9']
    freeze('08-table', t0, t1, 'base', 0.3, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    cols = [{'text': c, 'at': r3(S(35) + 0.15 * i)} for i, c in enumerate(['DEEP HELP', 'NO HELP', 'SWITCH'])]
    item('table', t0 + 0.05, t1 + 0.3, heading='SAME ACTION · THREE ANSWERS', cols=cols, rows=[
        {'label': 'The defense', 'at': r3(W(35, 'action') - 0.1), 'cells': ['Sinks to the rim', 'Nobody helps', 'Switches the screen']},
        {'label': 'The answer', 'at': r3(W(35, 'answers') - 0.1), 'cells': ['Hammer pass, corner three', 'Finish at the rim', 'Hit the screener']}])

    # =========================================================================================== CH9 ALTERNATIVE SOLUTIONS
    card(9, 'Other entries. Other answers.')
    pn = M['pnr']
    t0, t1 = cut['ch9'], r3(S(39) - 0.2)
    clip('09-pnr', t0, t1, 'pnr', [(t0, 0.0), (S(36), 0.3), (W(36, 'pick') - 0.1, pn['bscreen'] - 0.1), (W(36, 'roll') + 0.3, pn['bscreen_hit'] + 0.1), (S(37), pn['drive']),
                                   (W(37, 'pops') + 0.2, pn['drive'] + 0.6), (W(37, 'baseline') + 0.4, pn['help'] - 0.2), (W(38, 'drops') + 0.2, pn['help'] + 0.9),
                                   (W(38, 'Screen'), pn['hscreen'] - 0.4), (W(38, 'fade') + 0.2, pn['fade'] + 0.9), (W(38, 'pass') + 0.4, pn['shot']), (t1, pn['shot_in'] + 0.3)],
         [key(t0, CAM_MAIN_N), key(t1, CAM_MAIN_N)],
         markers(t0, t1) + [route('O1', pn['drive'], pn['hammer'] - 0.4, W(37, 'ball') - 0.2, W(38, 'Screen'), GOLD), route('O5', 0.5, pn['bscreen_hit'] + 1.5, S(36), W(38, 'big'), WHITE, True),
                            ring('X5', W(38, 'big') - 0.1, W(38, 'Screen'), RED, 1.0), scr('pnr', W(38, 'Screen') - 0.1, t1), route('O2', pn['fade'], pn['fade_end'], W(38, 'fade') - 0.1, t1, GOLD)]
         + passes('pnr', W(38, 'Hammer') - 0.4, t1, GOLD) + [scr('pnr', W(36, 'pick') - 0.1, W(37, 'pops'), 'O5', 'X1', pn['bscreen_hit'])],
         [pin('O5', 'BALL SCREEN', W(36, 'pick') - 0.1, W(37, 'pops') - 0.1, 'gold'), pin('O5', 'POPS', W(37, 'pops') - 0.1, W(37, 'baseline'), 'white'),
          pin('O1', 'TURNS THE CORNER', W(37, 'turns') - 0.1, W(38, 'big') - 0.1, 'gold'), pin('X5', 'DROPS', W(38, 'drops') - 0.1, W(38, 'Screen') - 0.1, 'red'),
          pin('O2', 'HAMMER', W(38, 'Hammer') - 0.1, t1, 'gold')], maxv=1.0)
    item('name', S(36) - 0.2, S(37) - 0.1, text='ENTRY · PICK AND ROLL', sub='The Hammer can start from many actions.', kicker='ALTERNATIVE ENTRY')
    fl = M['flash']
    t0, t1 = r3(S(39) - 0.2), cut['ch10']
    clip('09-flash', t0, t1, 'flash', [(t0, 1.0), (W(39, 'anticipates') + 0.1, 1.7), (Ee(39), 2.35), (W(40, 'jumps') + 0.2, fl['jump'] + 0.25), (W(40, 'force'), fl['jump'] + 0.45),
                                       (S(41), fl['flash'] + 0.05), (W(41, 'help') + 0.2, fl['middle'] - 0.15), (W(41, 'Hit'), fl['middle'] + 0.05),
                                       (W(41, 'middle') + 0.3, fl['middle_c'] + 0.1), (t1, fl['shot_in'] + 0.3)],
         [key(t0, CAM_LOW_N), key(t1, CAM_LOW_N)],
         markers(t0, t1) + calls('flash') + [ring('X2', W(40, 'jumps') - 0.15, W(41, 'big'), RED, 1.0, True), route('X2', fl['jump'], fl['jump'] + 1.0, W(40, 'jumps') - 0.1, W(41, 'big'), RED),
                                             ring('X5', W(41, 'defender') - 0.15, W(41, 'Hit'), RED, 1.0), route('O5', fl['flash'], fl['middle'], W(41, 'big') - 0.1, t1, GOLD)]
         + passes('flash', W(41, 'Hit') - 0.2, t1, GOLD),
         [pin('X2', 'JUMPS THE CORNER', W(40, 'jumps') - 0.1, W(40, 'Do') - 0.1, 'red'), pin('O1', 'DO NOT FORCE IT', W(40, 'Do') - 0.1, S(41) - 0.1, 'gold'),
          pin('X5', 'HELPED', W(41, 'defender') - 0.1, W(41, 'Hit') - 0.1, 'red'), pin('O5', 'OPEN IN THE MIDDLE', W(41, 'Hit') - 0.1, t1, 'gold')], maxv=0.9)
    item('name', S(39) - 0.2, S(40) - 0.1, text='READ 4 · HE ANTICIPATES', sub='The corner is closed. The middle is open.', kicker='ANSWER: HIGH-POST FLASH')

    # =========================================================================================== CH10 COMMON MISTAKES
    card(10, 'Mistake → correct execution')
    CAM_M = CAM_LOW
    MI = [(42, 'Wait', 'm-early', M['m-early']['shot'] + 0.3, 'SCREENING TOO EARLY', 'base', 1.9, 'WAIT FOR THE HELP · THEN SCREEN', ['O4']),
          (43, 'Get', 'm-short', M['m-short']['shot'] + 0.4, 'POOR CORNER SPACING', 'base', 3.0, 'DEEP IN THE CORNER', ['O2']),
          (44, 'Attack', 'm-nohelp', M['m-nohelp']['shot'] + 0.3, 'DRIVING WITHOUT CREATING HELP', 'deep', 0.9, 'ATTACK THE RIM · MAKE THEM REACT', ['O1']),
          (45, 'Eyes', 'm-telegraph', M['m-telegraph']['hammer_c'] + 0.3, 'TELEGRAPHING THE PASS', 'base', 2.2, 'EYES ON THE RIM · THEN PASS', ['O1']),
          (46, 'Wait', 'm-timing', M['m-timing']['shot'] + 0.3, 'INCORRECT SHOOTER TIMING', 'base', 1.9, 'WAIT FOR THE SCREEN · THEN FADE', ['O2']),
          (47, 'Read', 'm-force', M['m-force']['hammer_c'] + 0.3, 'FORCING THE HAMMER PASS', 'switch', 2.7, 'READ IT · TAKE THE OPEN OPTION', ['O1', 'O4'])]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg) in enumerate(MI):
        a = cut['ch10'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 47 else cut['ch11']
        gc = r3(W(k, cw) - 0.2)
        pb = max(0.0, kt - (gc - max(a, S(k) - 0.3)) * 0.95)
        extra = []
        if bad == 'm-early':
            extra = [scr('m-early', a, gc, t_play=2.4)]
        elif bad == 'm-short':
            extra = [ring('X4', S(k) + 0.6, gc, RED, 1.0), space(-6.6, 1.0, S(k) + 0.8, gc, 0.6, RED)]
        elif bad == 'm-telegraph':
            extra = [ring('X2', S(k) + 0.5, gc, RED, 1.0)]
        elif bad == 'm-force':
            extra = [ring('X4', S(k) + 0.3, gc, RED, 1.0)]
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc, kt)], [key(a, CAM_M), key(gc, CAM_M)],
             markers(a, gc) + passes(bad, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg[:1]] + extra + calls(bad))
        gb = min(DUR[good], pg + (b - gc))
        gx = [scr(good, gc, b)] if good in ('base', 'deep') else []
        clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, CAM_M), key(b, CAM_M)],
             markers(gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg[-1:]] + gx + calls(good))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH11 KEY TAKEAWAYS
    card(11, 'Drive. Screen. Fade. Read.')
    t0 = cut['ch11']
    cut['summary'] = r3(S(49) - 0.2)
    cut['outro'] = r3(W(50, 'More') - 0.4)
    t1 = cut['summary']
    clip('11-recap', t0, t1, 'base', [(t0, 0.3), (t1, 5.0)], [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         markers(t0, t1) + [route('O1', 0.55, 3.05, W(48, 'baseline') - 0.1, t1, GOLD), scr('base', W(48, 'back') - 0.1, t1),
                            route('O2', fd, fe, W(48, 'fade') - 0.1, t1, GOLD)] + passes('base', W(48, 'pass') - 0.2, t1, GOLD), maxv=0.75)
    item('point', t0 + 0.05, t1 + 0.3, heading='The Hammer Action', items=[
        {'text': 'A baseline drive', 'at': r3(W(48, 'baseline') - 0.1)}, {'text': 'A back screen on the helper', 'at': r3(W(48, 'back') - 0.1)},
        {'text': 'A fade to the corner', 'at': r3(W(48, 'fade') - 0.1)}, {'text': 'A pass over the top', 'at': r3(W(48, 'pass') - 0.1), 'tone': 'white'}])
    t0, t1 = cut['summary'], cut['outro']
    clip('11-summary', t0, t1, 'deep', [(t0, 2.4), (t1, DUR['deep'])], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'DRIVE TO CREATE HELP', 'at': r3(W(49, 'Drive') - 0.1)}, {'text': 'SCREEN ON TIME', 'at': r3(W(49, 'Screen') - 0.1)},
        {'text': 'FADE BEHIND THE SCREEN', 'at': r3(W(49, 'Fade') - 0.1)}, {'text': 'EYES ON THE RIM', 'at': r3(W(49, 'Eyes') - 0.1)},
        {'text': 'READ IT: SHOOT · FINISH · FIND THE OPEN MAN', 'at': r3(W(49, 'read') - 0.1)}])
    clip('12-end', t1, END, 'deep', [(t1, DUR['deep']), (END, DUR['deep'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', g1, cut['outro'])
    item('progress', g1, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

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

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-021-hammer-action', 'title': 'E2A LEARN 021 - The Hammer Action', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'LOW': CAM_LOW, 'WEAK': CAM_WEAK, 'SCREEN': CAM_SCREEN, 'CORNER': CAM_CORNER, 'DRIVE': CAM_DRIVE}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al021.fit.words.json'))
    ap.add_argument('--voice', default='e2al021/voice.wav')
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
