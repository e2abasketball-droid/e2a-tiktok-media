#!/usr/bin/env python3
"""E2A LEARN 007 - European Spacing Principles (E2AL-007). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-004 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al007.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/spacing.py + learn/lib/pnr.py).

  python3 learn/episodes/E2AL-007/_gen-e2al007.py --voice e2al007/mix.final.wav --out /tmp/e2al7/props.json [--meta M.json]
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
PL = {k.replace('e2al7-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Why spacing matters', 'Fundamental offensive alignments', 'Dynamic spacing', 'Spacing during middle penetration',
            'Spacing during baseline penetration', 'Drive, kick and extra pass', 'Weak-side spacing', 'Spacing during pick and roll',
            'Common mistakes', 'Complete game situations']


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
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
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

    # ------------------------------------------------------------------------------------------------ helpers (E2AL-007)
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
    # =========================================================================================== 00 INTRO
    cut['ch1'] = CH(1)
    t0, t1 = 0.0, cut['ch1']
    clip('00-intro', t0, t1, 'dyn', [(0.0, 0.0), (3.6, 0.0001), (t1, 6.0)], [key(0, CAM_INTRO), key(3.8, CAM_INTRO), key(t1, CAM_PANEL)],
         markers(3.8, t1) + passes('dyn', 0, 6, 3.8, t1))
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST MAN-TO-MAN DEFENSE', title=['EUROPEAN', 'SPACING PRINCIPLES'],
         sub='A coaching masterclass: how spacing creates and keeps advantages.', code='E2AL-007')
    item('point', S(0), t1 + 0.2, heading='This lesson', items=[
        {'text': 'Not where to stand', 'at': r3(W(0, 'Not') - 0.05), 'tone': 'white'},
        {'text': 'Why players move', 'at': r3(W(0, 'why') - 0.05)},
        {'text': 'Five players share the floor', 'at': r3(W(0, 'five') - 0.05)}])

    # =========================================================================================== CH1 WHY SPACING MATTERS
    t0 = cut['ch1']
    item('chapter', t0, S(1) + 1.6, n=1, total=10, title='WHY SPACING MATTERS', sub='Make the defense choose.')
    t1 = B(2)
    mv('al5', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
       markers(t0, t1) + [band(DEF, W(1, 'Five'), t1, WHITE, 0.16), glow(0, 4.5, W(1, 'Spacing'), t1, 5.5)], sid='01-court')
    item('caption', W(1, 'Five'), W(1, 'Spacing') - 0.1, text='FIVE DEFENDERS · ONE WHOLE HALF COURT')
    item('caption', W(1, 'Spacing'), t1, text='SPACING MAKES THE DEFENSE CHOOSE')
    # crowded
    t0, t1 = B(2), B(3)
    mc = M['crowd']
    wt = W(2, 'Two') - 0.1
    clip('01-crowd', t0, t1, 'crowd', [(t0, 0.0), (wt, 0.0001), (W(2, 'both') + 0.3, 0.3), (t1 - 0.2, mc['p_out'])],
         [key(t0, CAM_MAIN), key(wt, CAM_CLOSE), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [cov('X2', 'O2', W(2, 'one') - 0.1, t1, RED), cov('X2', 'O3', W(2, 'one') - 0.1, t1, RED),
                            ring('X2', W(2, 'one') - 0.1, t1, RED, 0.95, True), sep('O2', 'O3', wt, W(2, 'one') - 0.1, RED),
                            ring('X3', W(2, 'both') + 0.3, t1, RED, 0.9)],
         [pin('X2', 'GUARDS TWO', W(2, 'guards'), t1, 'red')])
    item('badge', S(2), t1, text='CROWDED', tone='red')
    item('caption', wt, t1, text='TWO PLAYERS · ONE DEFENDER', tone='red', sub='one defender guards both')  # V3 S-READ: as narrated
    # spaced
    t0, t1 = B(3), B(4)
    mx = M['mid-x2']
    clip('01-spaced', t0, t1, 'mid-x2', [(t0, 0.0), (W(3, 'driving') - 0.2, 0.5), (W(3, 'passing') - 0.1, 1.3), (W(3, 'every'), 2.0), (t1 - 0.3, mx['shot'] + 0.4)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [lane([(2.45, 8.45), (1.3, 7.55), (0.9, 5.55), (0.7, 3.75)], W(3, 'driving') - 0.1, W(3, 'passing') + 0.5),
                            plane('O1', 'O2', W(3, 'passing'), W(3, 'every') + 1.2), plane('O1', 'O3', W(3, 'passing') + 0.2, W(3, 'every') - 0.1),
                            {**sep('X2', 'O2', None, None, GOLD), 'pfrom': mx['help'], 'pto': mx['shot'] + 0.3}])
    item('badge', S(3), t1, text='SPACED')
    item('caption', S(3), W(3, 'driving') - 0.1, text='SAME DEFENSIVE RULES · SPACED FLOOR')
    item('caption', W(3, 'driving'), W(3, 'every') - 0.1, text='DRIVING LANE · CLEAN PASSING ANGLES')
    item('caption', W(3, 'every'), t1, text='THE HELPER MUST TRAVEL FURTHER', sub='live distance from the play')
    t0 = B(4)
    cut['ch2'] = CH(5)
    t1 = cut['ch2']
    mv('mid-x2', mx['shot'] + 0.4, mx['end'], t0, t1, [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')], markers(t0, t1), sid='01-why')
    item('point', t0 + 0.1, t1 + 0.2, heading='What spacing creates', items=[
        {'text': 'Driving lanes', 'at': r3(t0 + 0.15)}, {'text': 'Passing angles', 'at': r3(t0 + 0.45)},
        {'text': 'Longer help distances', 'at': r3(t0 + 0.75)}, {'text': 'Open shots', 'at': r3(t0 + 1.05)},
        {'text': 'Time to decide', 'at': r3(W(4, 'time') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH2 ALIGNMENTS
    t0 = cut['ch2']
    item('chapter', t0, S(5) + 1.2, n=2, total=10, title='FUNDAMENTAL OFFENSIVE ALIGNMENTS', sub='Five-out · four-out, one-in · three-out, two-in')
    t1 = B(6)
    mv('al5', 0.0, M['al5']['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
       markers(t0, t1) + [glow(0, 3.2, W(5, 'paint'), W(5, 'limit') - 0.1, 2.6), ring('O5', W(5, 'limit'), t1, WHITE, 0.9), ring('O4', W(5, 'limit'), t1, WHITE, 0.9)], sid='02-5out')
    item('name', S(5) + 1.0, t1, text='FIVE-OUT', sub='Everyone on the perimeter', kicker='ALIGNMENT')
    item('caption', W(5, 'paint'), W(5, 'limit') - 0.1, text='+ EMPTY PAINT · DRIVES AND CUTS')  # V3 SYS-7
    item('caption', W(5, 'limit'), t1, text='− NO INSIDE PRESENCE', tone='white')  # V3: unspoken sub removed
    t0, t1 = B(6), B(7)
    mv('al41', 0.0, M['al41']['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
       markers(t0, t1) + [ring('O5', W(6, 'big'), t1, GOLD, 1.0, True), cov('O5', 'X5', W(6, 'occupies'), W(6, 'must') - 0.1, GOLD),
                          lane([(2.45, 8.45), (1.2, 6.0), (0.6, 3.4)], W(6, 'driving') - 0.2, t1, WHITE)], sid='02-41')
    item('name', S(6) + 0.2, t1, text='FOUR-OUT, ONE-IN', sub='One big at the dunker spot', kicker='ALIGNMENT')
    item('caption', W(6, 'occupies'), W(6, 'must') - 0.1, text='+ OCCUPIES THE RIM PROTECTOR')  # V3 SYS-7
    item('caption', W(6, 'must'), t1, text='STAY OUT OF THE DRIVING LANE', tone='white')
    t0, t1 = B(7), B(8)
    mv('al32', 0.0, M['al32']['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
       markers(t0, t1) + [ring('O4', W(7, 'high'), t1, GOLD, 1.0), ring('O5', W(7, 'low'), t1, GOLD, 1.0),
                          glow(0.5, 3.6, W(7, 'paint'), t1, 2.4, RED)], sid='02-32')
    item('name', S(7) + 0.2, t1, text='THREE-OUT, TWO-IN', sub='A high post and a low post', kicker='ALIGNMENT')
    item('caption', W(7, 'Strong'), W(7, 'paint') - 0.22, text='+ STRONG INSIDE')  # V3 SYS-7 (was 7 words in 1.19 s)
    item('caption', W(7, 'paint') - 0.2, t1, text='− A BUSIER PAINT', tone='white')  # V3: as narrated
    t0 = B(8)
    cut['ch3'] = CH(9)
    t1 = cut['ch3']
    mv('al32', M['al32']['end'], M['al32']['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='02-cmp')
    item('diagram', t0, t1 + 0.3, heading='THREE ALIGNMENTS · NO UNIVERSAL ANSWER', panels=[
        {'play': 'al5', 't0': 0.0, 't1': 4.5, 'label': 'FIVE-OUT', 'sub': 'open paint · drives and cuts', 'tone': 'gold'},
        {'play': 'al41', 't0': 0.0, 't1': 4.5, 'label': 'FOUR-OUT, ONE-IN', 'sub': 'one interior target', 'tone': 'gold', 'ring': ['O5']},
        {'play': 'al32', 't0': 0.0, 't1': 4.5, 'label': 'THREE-OUT, TWO-IN', 'sub': 'inside strength', 'tone': 'gold', 'ring': ['O4', 'O5']}],
        note='Choose by your players and by what you want to create.')

    # =========================================================================================== CH3 DYNAMIC SPACING
    t0 = cut['ch3']
    item('chapter', t0, S(9) + 1.0, n=3, total=10, title='DYNAMIC SPACING', sub='Spacing is a reaction, not a picture.')
    md = M['dyn']
    t1 = B(10)
    clip('03-static', t0, t1, 'dyn', [(t0, 0.0), (W(9, 'Dynamic') - 0.1, 0.0001), (t1, 0.7)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('badge', W(9, 'Static'), W(9, 'Dynamic') - 0.1, text='STATIC = A PICTURE', tone='white')
    item('badge', W(9, 'Dynamic'), t1, text='DYNAMIC = A REACTION')
    t0, t1 = B(11), B(11)
    t0, t1 = B(10), B(11)
    clip('03-ball', t0, t1, 'dyn', [(t0, 0.7), (W(10, 'spots') , 1.55), (t1, 2.4)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('dyn', 0, 1, t0, t1) + [plane('O2', 'O1', W(10, 'Each'), t1), plane('O2', 'O4', W(10, 'Each') + 0.15, t1)])
    item('caption', S(10), W(10, 'Each') - 0.1, text='THE BALL MOVES · THE SPOTS MOVE')  # V3 SYS-7
    item('caption', W(10, 'Each'), t1, text='KEEP A PASSING LINE')
    t0, t1 = B(11), B(12)
    clip('03-cut', t0, t1, 'dyn', [(t0, 2.4), (W(11, 'screen') - 0.3, 6.2), (t1, md['bscreen'] + 0.3)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O1', md['cut'], md['cut'] + 2.6, 1.9, 5.6), proute('O3', md['fill'], md['fill'] + 2.2, 2.6, 6.0),
                            proute('O5', md['fill'] + 0.5, md['fill'] + 3.0, 3.0, 6.4),
                            {**scr_ind(None, None, 'O3'), 'pfrom': md['bscreen'] - 0.4, 'pto': md['bscreen'] + 1.0},
                            ring('O1', W(11, 'screen'), t1, WHITE, 0.9), ring('O4', W(11, 'screen'), t1, WHITE, 0.9), ring('O5', W(11, 'screen'), t1, WHITE, 0.9)])
    item('caption', S(11), W(11, 'screen') - 0.3, text='A CUT · SOMEONE FILLS THE SPACE')
    item('caption', W(11, 'screen') - 0.25, t1, text='A SCREEN · THE OTHERS HOLD WIDE')
    t0 = B(12)
    cut['ch4'] = CH(13)
    t1 = cut['ch4']
    clip('03-help', t0, t1, 'dyn', [(t0, md['bscreen'] + 0.3), (W(12, 'window') + 0.3, md['p_kick'] + 0.1), (t1, md['shot_in'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X5', W(12, 'helps') - 0.2, W(12, 'Move'), RED, 0.95, True), proute('O5', md['help'], md['p_kick'], md['help'] + 0.1, md['p_kick_c']),
                            {**plane('O2', 'O5', None, None), 'pfrom': md['help'] + 0.6, 'pto': md['p_kick_c']},
                            {**glow(-3.05, 8.85, None, None, 1.2), 'pfrom': md['help'] + 0.6, 'pto': md['shot_in']}])
    item('caption', S(12), W(12, 'Move') - 0.1, text='THE HELP COMES · FIND THE OPEN WINDOW')
    item('caption', W(12, 'Move'), t1, text='MOVE WITH PURPOSE · STAY BALANCED')

    # =========================================================================================== CH4 MIDDLE PENETRATION
    t0 = cut['ch4']
    item('chapter', t0, S(13) + 1.0, n=4, total=10, title='SPACING DURING MIDDLE PENETRATION', sub='Four players, four jobs.')
    m5 = M['mid-x5']
    t1 = B(14)
    clip('04-drive', t0, t1, 'mid-x5', [(t0, 0.0), (W(13, 'attacks') - 0.2, 0.5), (t1, 1.45)], [key(t0, CAM_MAIN), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [lane([(2.45, 8.45), (1.3, 7.55), (0.9, 5.55), (0.7, 3.75)], W(13, 'attacks') - 0.2, t1), ring('O1', W(13, 'ball'), t1, GOLD, 1.0)])
    item('caption', S(13), t1, text='ATTACK THE GAP')
    t0, t1 = B(14), B(15)
    clip('04-corners', t0, t1, 'mid-x5', [(t0, 0.4), (t1, 1.6)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('O3', S(14), t1, GOLD, 1.0, True), ring('O4', S(14), t1, GOLD, 1.0, True),
                            sep('O3', 'X3', W(14, 'keeping'), t1), sep('O4', 'X4', W(14, 'keeping'), t1)])
    item('badge', S(14) - 0.1, t1, text='REPLAY', tone='white')
    item('caption', S(14), t1, text='CORNERS: WIDE AND DEEP', sub='their defenders stay out of the paint')
    t0, t1 = B(15), B(16)
    clip('04-outlet', t0, t1, 'mid-x5', [(t0, 0.6), (t1, 2.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O2', 0.85, 2.3, 0.6, 2.2), ring('O2', S(15), t1, GOLD, 1.0, True), plane('O1', 'O2', W(15, 'outlet') - 0.4, t1)])
    item('caption', S(15), t1, text='FAR WING: BEHIND THE DRIVE · OUTLET')
    t0, t1 = B(16), B(17)
    clip('04-big', t0, t1, 'mid-x5', [(t0, 1.0), (t1, 2.3)], [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [proute('O5', 1.4, 2.3, 1.0, 2.3), ring('X5', S(16), t1, WHITE, 0.95), glow(-1.85, 0.95, W(16, 'space'), t1, 1.0)])
    item('caption', S(16), t1, text='THE BIG FILLS THE SPACE HIS DEFENDER LEAVES')
    t0, t1 = B(17), B(18)
    clip('04-drop', t0, t1, 'mid-x5', [(t0, 1.1), (W(17, 'drop-off') - 0.1, m5['p_drop']), (t1 - 0.2, m5['layup_in'] + 0.2)], [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [ring('X5', S(17), W(17, 'drop-off'), RED, 1.0, True)] + passes('mid-x5', 0, 99, W(17, 'drop-off') - 0.2, t1))
    item('name', S(17), t1, text='READ 1', sub='The big\'s defender steps up → drop-off', kicker='THE READ')
    t0, t1 = B(18), B(19)
    clip('04-kick', t0, t1, 'mid-x2', [(t0, 0.6), (W(18, 'kick-out') - 0.1, mx['p_kick']), (t1 - 0.2, mx['shot_in'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X2', S(18), W(18, 'kick-out'), RED, 1.0, True)] + passes('mid-x2', 0, 99, W(18, 'kick-out') - 0.2, t1))
    item('name', S(18), t1, text='READ 2', sub='The wing\'s defender helps → kick-out', kicker='THE READ')
    t0, t1 = B(19), B(20)
    mn = M['mid-none']
    clip('04-finish', t0, t1, 'mid-none', [(t0, 0.7), (W(19, 'finishes'), mn['gather']), (t1 - 0.2, mn['layup_in'] + 0.3)], [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [glow(0.4, 2.6, S(19), t1, 1.4)])
    item('name', S(19), t1, text='READ 3', sub='Nobody helps → finish', kicker='THE READ')
    t0 = B(20)
    cut['ch5'] = CH(21)
    t1 = cut['ch5']
    mb = M['mid-bad']
    clip('04-bad', t0, t1, 'mid-bad', [(t0, 0.3), (W(20, 'That') , mb['stuck']), (t1, mb['end'])], [key(t0, CAM_MAIN), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [proute('O2', 0.8, 2.0, 0.6, 2.2, RED), ring('X2', W(20, 'brings'), t1, RED, 1.0, True), blocked(0.75, 5.0, W(20, 'brings') + 0.3, t1)])
    item('badge', S(20) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(20), t1, text='NOBODY RUNS TO THE BALL', tone='red', sub='it only brings another defender')  # V3: as narrated

    # =========================================================================================== CH5 BASELINE PENETRATION
    t0 = cut['ch5']
    item('chapter', t0, S(21) + 1.0, n=5, total=10, title='SPACING DURING BASELINE PENETRATION', sub='Lift · far side · stay deep.')
    mc_ = M['bl-corner']
    CAM_BL = cam((-7.3, 7.3, -0.1, 8.6), pitch=40)
    t1 = B(22)
    clip('05-drive', t0, t1, 'bl-corner', [(t0, 0.0), (W(21, 'beats') - 0.2, 0.5), (t1, 1.9)], [key(t0, CAM_MAIN), key(t1, CAM_BL)],
         markers(t0, t1) + [lane([(5.05, 7.05), (5.25, 5.55), (4.85, 3.45), (3.65, 1.6)], W(21, 'beats') - 0.2, t1)])
    item('caption', S(21), t1, text='BEAT YOUR MAN ALONG THE BASELINE')
    t0, t1 = B(22), B(23)
    clip('05-lift', t0, t1, 'bl-corner', [(t0, 0.3), (W(22, 'pass'), 2.0), (t1, 2.4)], [key(t0, CAM_BL), key(t1, CAM_BL)],
         markers(t0, t1) + [proute('O2', 0.6, 2.3, 0.3, 2.4), ring('O2', S(22), t1, GOLD, 1.0, True), plane('O1', 'O2', W(22, 'pass') - 0.1, t1)])
    item('badge', S(22) - 0.1, t1, text='REPLAY', tone='white')
    item('caption', S(22), W(22, 'pass') - 0.1, text='THE CORNER IN THE PATH LIFTS')
    item('caption', W(22, 'pass'), t1, text='A PASS BACK BEHIND THE DRIVE')
    t0, t1 = B(23), B(24)
    md_ = M['bl-drop']
    clip('05-drop', t0, t1, 'bl-drop', [(t0, 0.5), (W(23, 'If') - 0.1, 1.9), (W(23, 'drop-off') - 0.1, md_['p_drop']), (t1 - 0.2, md_['layup_in'] + 0.2)],
         [key(t0, CAM_BL), key(t1, CAM_BL)],
         markers(t0, t1) + [proute('O5', 0.8, 2.4, 0.5, 2.4), ring('X5', W(23, 'If'), W(23, 'drop-off'), RED, 1.0, True)] + passes('bl-drop', 0, 99, W(23, 'drop-off') - 0.2, t1))
    item('caption', S(23), W(23, 'If') - 0.1, text='BIG: FAR SIDE')  # V3 SYS-7
    item('caption', W(23, 'If'), t1, text='HIS DEFENDER STEPS UP → DROP-OFF')  # V3: as narrated
    t0, t1 = B(24), B(25)
    clip('05-corner', t0, t1, 'bl-corner', [(t0, 0.9), (W(24, 'rotates'), 1.6), (W(24, 'pass') - 0.1, mc_['p_corner']), (t1 - 0.2, mc_['shot_in'] + 0.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('O4', S(24), t1, GOLD, 1.0, True), ring('X4', W(24, 'rotates') - 0.2, W(24, 'pass'), RED, 1.0),
                            plane('O1', 'O4', W(24, 'pass') - 0.2, W(24, 'open') + 0.6)] + passes('bl-corner', 0, 99, W(24, 'pass'), t1))
    item('caption', S(24), W(24, 'His') - 0.1, text='CORNER STAYS DEEP')
    item('caption', W(24, 'His'), t1, text='THE HELP ROTATES → THE PASS ACROSS IS OPEN')
    t0, t1 = B(25), B(26)
    mbb = M['bl-bad']
    clip('05-bad', t0, t1, 'bl-bad', [(t0, 0.5), (W(25, 'ball.') + 0.4, 2.0), (W(25, 'pass', 0) - 0.1, 2.4), (t1 - 0.3, mbb['p_back_c'] + 0.4)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O4', 1.15, 2.6, 0.5, 2.4, RED), cov('X4', 'O4', W(25, 'One'), t1, RED), cov('X4', 'O5', W(25, 'One'), t1, RED),
                            ring('X4', W(25, 'One'), t1, RED, 1.0, True), blocked(-2.0, 2.2, W(25, 'pass', 0), t1)])
    item('badge', S(25) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(25), t1, text='THE CORNER COMES UP · ONE DEFENDER, TWO ATTACKERS', tone='red', sub='the pass across is gone')
    t0 = B(26)
    cut['ch6'] = CH(27)
    t1 = cut['ch6']
    mv('bl-corner', mc_['shot_in'], mc_['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='05-cmp')
    item('diagram', t0, t1 + 0.3, heading='SAME HELP · TWO WEAK-SIDE CORNERS', panels=[
        {'play': 'bl-bad', 't0': 0.6, 't1': 2.6, 'label': 'COMES UP', 'sub': 'one defender guards two', 'tone': 'red', 'ring': ['X4', 'O4']},
        {'play': 'bl-corner', 't0': 0.6, 't1': 4.4, 'label': 'STAYS DEEP', 'sub': 'open three', 'tone': 'gold', 'ring': ['O4']}])

    # =========================================================================================== CH6 DRIVE, KICK, EXTRA PASS
    t0 = cut['ch6']
    item('chapter', t0, S(27) + 1.0, n=6, total=10, title='DRIVE, KICK AND EXTRA PASS', sub='Keep the advantage. Make it bigger.')
    ms = M['mid-short']
    t1 = B(28)
    clip('06-kick', t0, t1, 'mid-short', [(t0, 0.0), (W(27, 'Penetration') - 0.1, 0.55), (W(27, 'help', 1) - 0.1, ms['help'] + 0.6), (t1, ms['p_kick_c'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X2', W(27, 'help', 0), t1, RED, 1.0, True)] + passes('mid-short', 0, 99, W(27, 'leaves'), t1))
    item('point', W(27, 'Penetration') - 0.1, t1 + 2 * 0, heading='The sequence', items=[
        {'text': '1  Penetration', 'at': r3(W(27, 'Penetration') - 0.1)}, {'text': '2  Help', 'at': r3(W(27, 'help', 0) - 0.05)},
        {'text': '3  Kick-out', 'at': r3(W(27, 'leaves') - 0.05)}])
    t0, t1 = B(28), B(29)
    clip('06-short', t0, t1, 'mid-short', [(t0, ms['p_kick_c'] - 0.4), (W(28, 'short') + 0.2, ms['shot']), (t1, ms['shot_in'] + 0.3)], [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [{**sep('X2', 'O2', None, None), 'pfrom': ms['p_kick_c'] - 0.4, 'pto': ms['shot']}])
    item('name', S(28), t1, text='4  CLOSEOUT', sub='Late or short → shoot', kicker='DRIVE · KICK · EXTRA')
    t0, t1 = B(29), B(30)
    mf = M['mid-fly']
    clip('06-fly', t0, t1, 'mid-fly', [(t0, mf['p_kick_c'] - 0.3), (W(29, 'attack'), mf['attack']), (t1 - 0.2, mf['shot_in'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X2', S(29), W(29, 'attack'), RED, 1.0, True), proute('O2', mf['attack'], mf['p_corner'], mf['attack'] - 0.1, mf['p_corner'])]
         + passes('mid-fly', 4, 99, W(29, 'attack'), t1))
    item('name', S(29), t1, text='4  CLOSEOUT', sub='Flies at you → attack it', kicker='DRIVE · KICK · EXTRA')
    t0, t1 = B(30), B(31)
    me = M['mid-extra']
    clip('06-extra', t0, t1, 'mid-extra', [(t0, me['p_kick_c'] - 0.5), (W(30, 'extra') - 0.1, me['p_extra']), (t1 - 0.2, me['shot_in'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X4', S(30), W(30, 'extra'), RED, 1.0, True)] + passes('mid-extra', 3.5, 99, W(30, 'extra') - 0.2, t1))
    item('name', S(30), t1, text='5  EXTRA PASS', sub='Another defender rotates → move it again', kicker='DRIVE · KICK · EXTRA')
    t0 = B(31)
    cut['ch7'] = CH(32)
    t1 = cut['ch7']
    mv('mid-extra', me['shot_in'], me['end'], t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='06-cmp')
    item('diagram', t0, t1 + 0.3, heading='SAME KICK-OUT · THREE READS', panels=[
        {'play': 'mid-short', 't0': 2.3, 't1': 4.6, 'label': 'SHORT CLOSEOUT', 'sub': 'shoot', 'tone': 'gold', 'ring': ['O2']},
        {'play': 'mid-fly', 't0': 2.3, 't1': 6.5, 'label': 'FLYING CLOSEOUT', 'sub': 'attack it', 'tone': 'gold', 'ring': ['O2']},
        {'play': 'mid-extra', 't0': 2.3, 't1': 5.6, 'label': 'ROTATION', 'sub': 'extra pass', 'tone': 'gold', 'ring': ['O4']}],
        note='Each pass keeps the advantage, or makes it bigger.')

    # =========================================================================================== CH7 WEAK SIDE
    t0 = cut['ch7']
    item('chapter', t0, S(32) + 1.0, n=7, total=10, title='WEAK-SIDE SPACING', sub='The players away from the ball.')
    t1 = B(33)
    clip('07-weak', t0, t1, 'bl-corner', [(t0, 0.0), (t1, 1.5)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [band(['O3', 'O4'], S(32), t1, GOLD, 0.2), ring('X3', W(32, 'help'), t1, WHITE, 0.95), ring('X4', W(32, 'help'), t1, WHITE, 0.95)])
    item('caption', S(32), t1, text='THE WEAK SIDE KEEPS THE HELP BUSY')
    t0, t1 = B(33), B(34)
    mv('ws-close', 1.6, 1.6001, t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='07-dist')
    item('diagram', t0 + 0.1, t1 + 0.2, heading='A USEFUL DISTANCE', panels=[
        {'play': 'ws-close', 't0': 0.4, 't1': 2.6, 'label': 'TOO CLOSE', 'sub': 'one helper guards two', 'tone': 'red', 'ring': ['O3', 'O4']},
        {'play': 'bl-corner', 't0': 0.4, 't1': 4.4, 'label': 'SPACED', 'sub': 'the help leaves a shooter', 'tone': 'gold', 'ring': ['O3', 'O4']}],
        note='Close enough for a pass · far enough that one defender cannot guard two.')
    t0, t1 = B(34), B(35)
    mr = M['mid-reloc']
    clip('07-reloc', t0, t1, 'mid-reloc', [(t0, 0.5), (W(34, 'relocate'), 1.4), (W(34, 'Punish') - 0.1, mr['p_kick']), (t1 - 0.2, mr['shot_in'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X2', S(34), W(34, 'relocate'), RED, 1.0, True), proute('O2', 1.1, 2.6, 1.0, 2.6),
                            glow(-5.25, 6.25, W(34, 'blind') - 0.1, t1, 1.2)] + passes('mid-reloc', 0, 99, W(34, 'Punish') - 0.2, t1))
    item('caption', S(34), W(34, 'Punish') - 0.1, text='HE TURNS TO THE BALL → RELOCATE TO HIS BLIND SIDE')
    item('caption', W(34, 'Punish'), t1, text='PUNISH TOO MUCH HELP')
    t0, t1 = B(35), B(36)
    mw = M['ws-cut']
    clip('07-cut', t0, t1, 'ws-cut', [(t0, 0.5), (W(35, 'turns') + 0.1, mw['headturn'] + 0.1), (W(35, 'arrive'), mw['cut'] + 0.8), (t1 - 0.2, mw['layup_in'] + 0.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_CLOSE)],
         markers(t0, t1) + [ring('X5', W(35, 'when') - 0.1, W(35, 'arrive'), RED, 1.0, True), proute('O5', mw['cut'], mw['p_cut_c'], mw['cut'] - 0.1, mw['p_cut_c'])]
         + passes('ws-cut', 0, 99, W(35, 'arrive'), t1))
    item('caption', S(35), t1, text='BASELINE CUT: WHEN HIS HEAD TURNS', sub='arrive when the driver can see you')
    t0 = B(36)
    cut['ch8'] = CH(37)
    t1 = cut['ch8']
    clip('07-stay', t0, t1, 'bl-corner', [(t0, 1.0), (t1, mc_['shot_in'] + 0.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('O4', S(36), t1, GOLD, 1.0, True), glow(-6.85, 1.05, S(36), t1, 1.3)] + passes('bl-corner', 0, 99, t0, t1))
    item('caption', S(36), W(36, 'Unnecessary') - 0.1, text='THE ADVANTAGE IS THERE? STAY')
    item('caption', W(36, 'Unnecessary'), t1, text='EXTRA MOVEMENT BRINGS YOUR DEFENDER BACK', tone='white')

    # =========================================================================================== CH8 PICK AND ROLL
    t0 = cut['ch8']
    item('chapter', t0, S(37) + 1.0, n=8, total=10, title='SPACING DURING PICK AND ROLL', sub='Two players run it. Five decide it.')
    pg = M['pr-good']
    t1 = B(38)
    clip('08-intro', t0, t1, 'pr-good', [(t0, 0.3), (t1, 2.7)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pr-good', t0, t1) + [band(['O2', 'O3', 'O4'], W(37, 'five') - 0.1, t1, GOLD, 0.18)])
    item('caption', S(37), W(37, 'five') - 0.1, text='TWO PLAYERS RUN IT')
    item('caption', W(37, 'five'), t1, text='TWO RUN IT · FIVE DECIDE IT')  # V3: as narrated
    t0, t1 = B(38), B(39)
    mp = M['pr-poor']
    clip('08-poor', t0, t1, 'pr-poor', [(t0, 1.8), (W(38, 'low') , mp['tag'] + 0.3), (t1 - 0.2, mp['end'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pr-poor', t0, t1) + [ring('O3', S(38), t1, RED, 1.0), cov('X3', 'O3', W(38, 'still'), t1, RED), cov('X3', 'O5', W(38, 'still'), t1, RED),
                                   ring('X3', W(38, 'low'), t1, RED, 1.0, True)])
    item('badge', S(38) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(38), t1, text='CORNER TOO CLOSE · THE LOW MAN DOES TWO JOBS', tone='red')
    t0, t1 = B(39), B(40)
    clip('08-good', t0, t1, 'pr-good', [(t0, 1.8), (W(39, 'roller') - 0.1, pg['p_roll']), (t1 - 0.2, pg['layup_in'] + 0.1)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pr-good', t0, t1) + [ring('O3', S(39), t1, GOLD, 1.0, True), {**sep('X3', 'O5', None, None, GOLD), 'pfrom': 2.6, 'pto': pg['p_roll_c']}]
         + passes('pr-good', 0, 99, W(39, 'roller') - 0.2, t1))
    item('badge', S(39) - 0.1, t1, text='CORRECT')
    item('caption', S(39), t1, text='WIDE AND DEEP · THE HELP IS TOO FAR · ROLLER FREE')
    t0, t1 = B(40), B(41)
    mcl = M['pr-clog']
    clip('08-clog', t0, t1, 'pr-clog', [(t0, 1.9), (W(40, 'Here'), 3.3), (t1 - 0.2, mcl['end'])], [key(t0, CAM_MAIN), key(t1, CAM_CLOSE)],  # V3: O4 steps into the lane at 2.5
         std('pr-clog', t0, t1) + [ring('O4', W(40, 'Here') - 0.1, t1, RED, 1.0, True), blocked(0.0, 4.6, W(40, 'blocks'), t1)])
    item('badge', S(40) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(40), t1, text='INTERIOR PLAYER IN THE ROLL LANE', tone='red')
    t0, t1 = B(41), B(42)
    mdk = M['pr-dunker']
    clip('08-dunker', t0, t1, 'pr-dunker', [(t0, 1.8), (W(41, 'lane') - 0.1, mdk['p_roll']), (t1 - 0.2, mdk['layup_in'] + 0.1)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pr-dunker', t0, t1) + [ring('O4', S(41), t1, GOLD, 1.0, True), lane([(0.35, 7.3), (0.2, 5.2), (0.05, 3.35)], W(41, 'lane') - 0.3, t1)]
         + passes('pr-dunker', 0, 99, W(41, 'lane') - 0.2, t1))
    item('badge', S(41) - 0.1, t1, text='CORRECT')
    item('caption', S(41), t1, text='DUNKER SPOT · PIN YOUR DEFENDER · THE LANE STAYS OPEN')
    t0, t1 = B(42), B(43)
    mrl = M['pr-reloc']
    clip('08-reloc', t0, t1, 'pr-reloc', [(t0, 1.9), (W(42, 'relocates'), mrl['help'] + 0.6), (t1 - 0.2, mrl['shot_in'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pr-reloc', t0, t1) + [ring('X4', S(42), W(42, 'relocates'), RED, 1.0, True), proute('O4', 2.9, 4.0, 2.8, 4.1)]
         + passes('pr-reloc', 0, 99, W(42, 'kick-out') - 0.3, t1))
    item('caption', S(42), t1, text='THE HELP COMES · THE WING RELOCATES · OPEN SHOT')
    t0 = B(43)
    cut['ch9'] = CH(44)
    t1 = cut['ch9']
    mv('pr-reloc', mrl['shot_in'], mrl['end'], t0, t1, [key(t0, CAM_PANEL), key(t1, CAM_PANEL)], markers(t0, t1), sid='08-sum')
    item('point', t0 + 0.05, t1 + 0.2, heading='A five-player action', items=[
        {'text': 'Corners: wide and deep', 'at': r3(t0 + 0.1)}, {'text': 'Interior: out of the roll lane', 'at': r3(t0 + 0.4)},
        {'text': 'Wing: relocate after the help', 'at': r3(t0 + 0.7)}])

    # =========================================================================================== CH9 COMMON MISTAKES
    t0 = cut['ch9']
    item('chapter', t0, S(44) + 0.9, n=9, total=10, title='COMMON MISTAKES', sub='Incorrect → correct.')
    MIST = [(44, 'crowd', 0.3, None, 'TWO PLAYERS IN ONE SPACE', 'MAKE HIM GUARD ONE', ['X2']),
            (45, 'm-close', 0.2, None, 'TOO CLOSE TO THE BALL HANDLER', 'GIVE THE DRIVER ROOM', ['X2']),
            (46, 'm-cutlane', 0.3, 'Clear', 'CUTTING INTO THE DRIVING LANE', 'CLEAR THE LANE', ['O2']),
            (47, 'mid-bad', 0.3, None, 'MOVING TO THE BALL WITHOUT PURPOSE', 'CREATE SPACE', ['X2']),
            (48, 'mid-static', 0.4, 'Relocate', 'STANDING STILL AFTER A ROTATION', 'RELOCATE', ['O2']),
            (49, 'ws-close', 0.4, 'Stay', 'WEAK SIDE TOO CLOSE', 'STAY WIDE', ['X3', 'X4']),
            (50, 'pr-clog', 2.4, 'Clear', 'TOO MANY INSIDE', 'CLEAR IT', ['O4']),
            (51, 'm-swing', 0.3, 'Pass', 'PASSING WITHOUT PURPOSE', 'PASS TO CREATE AN ADVANTAGE', [])]
    # V3 (audit S-READ 2): the 'FIX' card appears when the voice says the fix (4th field = its first word) or as the
    # sentence ends, and stays to the next mistake (>= 2.4 s; was 1.6 s, unspoken)
    for n, (k, play, p0, fw, bad, fix, rr) in enumerate(MIST):
        t0 = cut['ch9'] if n == 0 else B(k)
        t1 = B(k + 1) if k < 51 else CH(52)
        if k == 51:
            cut['ch10'] = t1
        bs = max(S(k), max(t0 + 0.1, S(k) - 0.3) + 0.35)
        fx = r3(min(t1 - 2.0, max(bs + 1.9, W(k, fw) - 0.15 if fw else Ee(k) - 0.35)))
        ov = (std(play, t0, t1) if play.startswith('pr') else markers(t0, t1)) + [ring(p, S(k), t1, RED, 1.0, True) for p in rr]
        if play == 'm-swing':
            ov += passes('m-swing', 0, 99, t0, t1)
        clip(f'09-{n + 1}', t0, t1, play, [(t0, p0), (t1, DUR[play])], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')], ov)
        va = max(t0 + 0.1, S(k) - 0.3)
        item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
        item('caption', max(S(k), va + 0.35), fx, text=bad, tone='red')
        item('caption', fx, t1, text='FIX: ' + fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    t0 = cut['ch10']
    item('chapter', t0, S(52) + 1.2, n=10, total=10, title='COMPLETE GAME SITUATIONS', sub='Game speed, then the tactical replay.')
    CAM_GAME = {**CAM_MAIN, 'yaw': -18, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    for n, (k, play) in enumerate([(52, 'g1'), (54, 'g2'), (56, 'g3')]):
        t0 = cut['ch10'] if n == 0 else B(k)
        t1 = B(k + 1)
        DG = DUR[play]
        p0 = max(0.0, DG - (t1 - t0) + 0.2)
        clip(f'10-g{n + 1}', t0, t1, play, [(t0, p0), (t1, DG)], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')], markers(t0, t1))
        item('badge', S(k), t1, text=f'POSSESSION {n + 1} · GAME SPEED', tone='white')
    g = M['g1']
    t0, t1 = B(53), B(54)
    clip('10-r1', t0, t1, 'g1', [(t0, g['drive']), (W(53, 'kick-out'), g['p_kick']), (W(53, 'extra'), g['p_extra']), (t1 - 0.2, g['shot_in'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ring('X2', W(53, 'help'), W(53, 'kick-out'), RED, 1.0, True), ring('X4', W(53, 'extra') - 0.3, t1, RED, 1.0)] + passes('g1', 2, 99, t0, t1)
         + [lane([(2.45, 8.45), (1.3, 7.55), (0.9, 5.55), (0.7, 3.75)], t0, W(53, 'help'))])
    item('badge', S(53) - 0.1, t1, text='TACTICAL REPLAY')
    item('caption', S(53), t1, text='DRIVE · HELP · KICK · EXTRA PASS')
    g = M['g2']
    t0, t1 = B(55), B(56)
    clip('10-r2', t0, t1, 'g2', [(t0, g['drive'] - 0.2), (W(55, 'big'), g['help'] + 0.2), (W(55, 'weak-side'), g['p_corner']), (t1 - 0.2, g['shot_in'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [proute('O2', g['lift'], g['lift'] + 1.8, g['drive'] - 0.2, g['help'] + 1.2), proute('O5', g['bigaway'], g['bigaway'] + 1.6, g['drive'], g['help'] + 1.2),
                            ring('O4', W(55, 'weak-side'), t1, GOLD, 1.0, True)] + passes('g2', 3, 99, t0, t1))
    item('badge', S(55) - 0.1, t1, text='TACTICAL REPLAY')
    item('caption', S(55), t1, text='LIFT · FAR SIDE · STAY DEEP')
    g = M['g3']
    t0 = B(57)
    cut['sum'] = CH(58)
    t1 = cut['sum']
    clip('10-r3', t0, t1, 'g3', [(t0, 2.0), (W(57, 'tags'), g['tag'] + 0.5), (W(57, 'kick'), g['p_corner']), (W(57, 'more'), g['p_extra']), (t1 - 0.2, g['shot_in'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('g3', t0, t1) + [ring('X3', W(57, 'low'), W(57, 'kick'), RED, 1.0, True), ring('O4', W(57, 'more'), t1, GOLD, 1.0, True)] + passes('g3', 3, 99, t0, t1))
    item('badge', S(57) - 0.1, t1, text='TACTICAL REPLAY')
    item('caption', S(57), t1, text='TAG · KICK · CLOSEOUT · ONE MORE PASS')

    # =========================================================================================== SUMMARY + OUTRO
    t0 = cut['sum']
    cut['outro'] = r3(Ee(58) + 1.2)
    t1 = cut['outro']
    clip('11-sum', t0, t1, 'g3', [(t0, DUR['g3']), (t1, DUR['g3'] + 0.0)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.96), 'linear')], markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='EUROPEAN SPACING', items=[
        {'text': 'OCCUPY USEFUL SPACES', 'at': r3(W(58, 'Occupy') - 0.1)}, {'text': 'MAINTAIN PASSING ANGLES', 'at': r3(W(58, 'Keep') - 0.1)},
        {'text': 'REACT TO PENETRATION', 'at': r3(W(58, 'React') - 0.1)}, {'text': 'READ DEFENSIVE HELP', 'at': r3(W(58, 'Read') - 0.1)},
        {'text': 'MAINTAIN OFFENSIVE BALANCE', 'at': r3(W(58, 'Stay') - 0.1)}, {'text': 'CREATE AND PRESERVE ADVANTAGES', 'at': r3(W(58, 'Create') - 0.1)}])
    clip('11-end', t1, END, 'g3', [(t1, DUR['g3']), (END, DUR['g3'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch%d' % n] for n in range(1, 11)]
    for n in range(1, 11):
        first = [1, 5, 9, 13, 21, 27, 32, 37, 44, 52][n - 1]
        item('tag', S(first) + (1.6 if n == 1 else 1.0) - 0.3, (chs[n] if n < 10 else cut['sum']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['sum'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # V3 (audit S-CONTRAST, 2026-12-13): the full-screen comparison diagrams dim the court to 94 %, and the chapter tag,
    # legend, logo bug and progress bar showed through as ghost text (1.1-1.3:1). They are hidden under every diagram.
    dwin = [(i['from'], i['to']) for i in learn if i['type'] == 'diagram']
    keep = []
    for i in learn:
        if i['type'] not in ('tag', 'legend2', 'bug', 'progress'):
            keep.append(i)
            continue
        segs = [(i['from'], i['to'])]
        for a0, a1 in dwin:
            nxt = []
            for b0, b1 in segs:
                if a1 <= b0 or a0 >= b1:
                    nxt.append((b0, b1))
                    continue
                if a0 - b0 > 0.5:
                    nxt.append((b0, a0 + 0.35))      # fades out while the diagram fades in
                if b1 - a1 > 0.5:
                    nxt.append((a1 - 0.35, b1))
            segs = nxt
        keep += [{**i, 'from': r3(b0), 'to': r3(b1)} for b0, b1 in segs]
    learn[:] = keep
    # SYS-7 (13-12): a caption needs words / 3.3 + 0.6 s; if short, its 'to' is extended up to the next caption ('from' =
    # voice anchor, never moved)
    caps = sorted([i for i in learn if i['type'] == 'caption'], key=lambda i: i['from'])
    for a_, b_ in zip(caps, caps[1:] + [None]):
        need = len([w for w in re.split(r'[\s·:+\-–—→]+', a_['text'] + ' ' + a_.get('sub', '')) if norm(w)]) / 3.3 + 0.6
        if a_['to'] - a_['from'] < need:
            lim = b_['from'] - 0.05 if b_ else a_['to'] + need
            a_['to'] = r3(max(a_['to'], min(a_['from'] + need, lim)))

    ep = {'id': 'e2al-007-european-spacing', 'title': 'E2A LEARN 007 - European Spacing Principles', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 11)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al007.fit.words.json'))
    ap.add_argument('--voice', default='e2al007/voice.wav')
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
