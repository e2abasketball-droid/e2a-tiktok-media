#!/usr/bin/env python3
"""E2A LEARN 015 - The Art of Off-Ball Movement (E2AL-015). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-015 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al015.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/offball.py on spacing / mankit / playkit).

  python3 learn/episodes/E2AL-015/_gen-e2al015.py --voice e2al015/mix.final.wav --out /tmp/e2al7/props.json [--meta M.json]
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
PL = {k.replace('e2al15-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['You don\'t need the ball', 'Reading your defender', 'The V-cut', 'The backdoor cut', 'The L-cut', 'The 45-degree cut',
            'Baseline cuts', 'Relocating after a pass', 'Moving during penetration', 'Combining cuts and spacing', 'Common mistakes',
            'Key takeaways']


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

    # ------------------------------------------------------------------------------------------------ helpers (E2AL-015)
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

    path = lambda pts, fr, to, color=GOLD, p='O1': {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [E(*q) for q in pts], 'color': color,
                                                     'dashed': False, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
    FIRST = [0, 3, 8, 13, 18, 22, 26, 30, 34, 40, 47, 57]
    NL = len(lines)

    def seg(k):
        """[t0, t1] of the clip that carries line k: chapter openings start right after the previous line, the next
        chapter opening ends it"""
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_R = cam((-1.2, 7.3, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # right side: wing / corner / block
    CAM_BL = cam((-7.3, 7.3, -0.1, 8.4), pitch=42, safe=(0.04, 0.04, 0.13, 0.15))        # baseline cuts
    CAM_GAME = {**CAM_MAIN, 'yaw': -18, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=12, title=title, sub=sub)

    # =========================================================================================== 01 INTRO
    g1, g2 = M['g1'], M['g2']
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE ART OF', 'OFF-BALL MOVEMENT'],
         sub='Create advantages without the ball: timing, spacing and reading your defender.', code='E2AL-015')
    chapter(1, 0, 'YOU DON\'T NEED THE BALL', 'to create an advantage.')
    t0, t1 = 0.0, B(2)
    clip('01-g1', t0, t1, 'g1', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1 - 0.3, g1['shot_in'] + 0.3)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_PANEL)],
         markers(S(0) - 0.4, t1) + [{**ring('O1', None, None, GOLD, 1.0), 'pfrom': g1['p1_c'], 'pto': g1['p_swing']},
                                    {**ring('O5', None, None, GOLD, 1.0), 'pfrom': g1['p_swing'], 'pto': g1['p_kick']},
                                    {**ring('O1', None, None, GOLD, 1.0, True), 'pfrom': g1['p_kick'], 'pto': g1['end']}]
         + passes('g1', 0, 99, S(0) - 0.4, t1))
    item('point', W(1, 'timing') - 0.35, t1 + 0.2, heading='Without the ball', items=[
        {'text': 'Timing', 'at': r3(W(1, 'timing') - 0.05)}, {'text': 'Spacing', 'at': r3(W(1, 'spacing') - 0.05)},
        {'text': 'Reading your defender', 'at': r3(W(1, 'reading') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(2)
    # V3 (owner 20 Dec, item 3): the only player who keeps his spot during a drive is the corner, when staying is right
    mcn = M['pencorner']
    clip('01-hold', t0, t1, 'pencorner', [(t0, mcn['drive'] - 0.3), (t1 - 0.2, mcn['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('O4', W(2, 'Sometimes') - 0.1, t1, GOLD, 1.0, True), ring('X4', W(2, 'Sometimes') - 0.1, t1, WHITE, 0.9)]
         + passes('pencorner', 0, 99, t0, t1),
         [pin('O4', 'STAYS IN THE CORNER', W(2, 'Sometimes'), t1, 'gold')])
    item('caption', S(2), W(2, 'Sometimes') - 0.1, text='MOVING ALL THE TIME ≠ MOVING WELL', tone='white')
    item('caption', W(2, 'Sometimes'), t1, text='SOMETIMES THE BEST MOVE IS TO STAY STILL')

    # =========================================================================================== 02 READING YOUR DEFENDER
    chapter(2, 3, 'READING YOUR DEFENDER', 'Your defender tells you where to go.')
    mv_, mb, ms = M['vcut'], M['bd'], M['sag']
    t0, t1 = seg(3)
    mv('vcut', 0.0, 0.4, t0, t1, same(CAM_R, t0, t1),
       markers(t0, t1) + [ring('X2', W(3, 'defender'), t1, WHITE, 1.0, True), sep('O2', 'X2', W(3, 'pressure'), t1),
                          ring('O1', W(3, 'ball') - 0.1, t1, GOLD, 0.9)], sid='02-read')
    item('point', W(3, 'three'), t1 + 0.1, heading='Before you move, read', side='left', items=[
        {'text': 'Your defender', 'at': r3(W(3, 'defender') - 0.05)}, {'text': 'The pressure', 'at': r3(W(3, 'pressure') - 0.05)},
        {'text': 'The ball', 'at': r3(W(3, 'ball') - 0.05)}])
    t0, t1 = seg(4)
    clip('02-deny', t0, t1, 'bd', [(t0, 0.0), (W(4, 'Go'), mb['plant']), (t1 - 0.2, mb['layup_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + [ring('X2', S(4), W(4, 'Go'), RED, 1.0, True), plane('O1', 'O2', S(4), W(4, 'Go'), RED),
                            proute('O2', mb['cut'], mb['gather'], mb['plant'], mb['layup'])] + passes('bd', 0, 99, t0, t1))
    item('name', S(4), t1, text='HE DENIES', sub='→ go behind him: BACKDOOR', kicker='READ 1', tone='gold')
    t0, t1 = seg(5)
    clip('02-straight', t0, t1, 'vcut', [(t0, 0.0), (W(5, 'come'), mv_['plant']), (t1 - 0.2, mv_['p_wing_c'] + 0.8)], same(CAM_R, t0, t1),
         markers(t0, t1) + [sep('O2', 'X2', S(5), W(5, 'Walk')), proute('O2', 0.5, mv_['p_wing_c'], 0.5, mv_['p_wing_c'] + 0.6)] + passes('vcut', 0, 99, t0, t1))
    item('name', S(5), t1, text='STRAIGHT UP', sub='→ walk him in, come back out: V-CUT', kicker='READ 2')
    t0, t1 = seg(6)
    clip('02-sag', t0, t1, 'sag', [(t0, 0.0), (W(6, 'Stay'), 0.5), (t1 - 0.2, ms['shot_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + [sep('O2', 'X2', S(6), W(6, 'catch') + 0.2), space(5.1, 7.0, W(6, 'Stay'), W(6, 'catch') + 0.4)] + passes('sag', 0, 99, t0, t1))
    item('name', S(6), t1, text='HE SAGS OFF', sub='→ stay wide: the catch is already there', kicker='READ 3')
    t0, t1 = seg(7)
    mv('sag', DUR['sag'], DUR['sag'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='02-cmp')
    item('diagram', t0, t1 + 0.3, heading='SAME PLAYER · SAME SPOT · THREE DECISIONS', panels=[
        {'play': 'bd', 't0': 0.0, 't1': mb['layup'], 'label': 'DENIES', 'sub': 'backdoor', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2},
        {'play': 'vcut', 't0': 0.3, 't1': mv_['p_wing_c'] + 0.3, 'label': 'STRAIGHT UP', 'sub': 'V-cut', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2},
        {'play': 'sag', 't0': 0.0, 't1': ms['shot'], 'label': 'SAGS', 'sub': 'stay wide and catch', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2}],
        note='Your defender tells you which one.', labelPx=19)

    # =========================================================================================== 03 V-CUT
    chapter(3, 8, 'THE V-CUT', 'Walk him in. Explode out.')
    t0, t1 = seg(8)
    mv('vcut', 0.0, 0.5, t0, t1, same(CAM_R, t0, t1), markers(t0, t1) + [sep('O2', 'X2', W(8, 'close'), t1), ring('O1', W(8, 'passer'), t1, GOLD, 0.9)], sid='03-when')
    item('caption', W(8, 'Use'), t1, text='DEFENDER CLOSE · THE PASSER NEEDS A TARGET')
    t0, t1 = seg(9)
    clip('03-walk', t0, t1, 'vcut', [(t0, 0.5), (t1, mv_['plant'] - 0.15)], same(CAM_R, t0, t1, 0.95),
         markers(t0, t1) + [proute('O2', 0.5, mv_['plant'], 0.5, mv_['plant']), ring('X2', W(9, 'follows') - 0.2, t1, WHITE, 0.95)], maxv=1.0)
    item('caption', S(9), t1, text='WALK HIM TOWARD THE BASKET · SLOW', sub='so he follows')
    t0, t1 = seg(10)
    clip('03-plant', t0, t1, 'vcut', [(t0, mv_['plant'] - 0.15), (W(10, 'explode'), mv_['plant'] + 0.05), (W(10, 'Change'), mv_['out'] + 0.35), (t1, mv_['p_wing'] + 0.05)],
         [key(t0, push(CAM_R, 0.95)), key(t1, push(CAM_R, 0.92), 'linear')],
         markers(t0, t1) + [proute('O2', mv_['out'], mv_['p_wing_c'], mv_['plant'], mv_['p_wing'] + 0.05), ring('O2', S(10), W(10, 'Change'), GOLD, 0.9, True)])
    item('badge', S(10) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(10), W(10, 'Change') - 0.1, text='PLANT THE INSIDE FOOT · EXPLODE OUT')
    item('caption', W(10, 'Change'), t1, text='CHANGE OF SPEED · CHANGE OF DIRECTION')
    t0, t1 = seg(11)
    clip('03-pass', t0, t1, 'vcut', [(t0, mv_['p_wing'] - 0.35), (t1 - 0.3, mv_['p_wing_c'] + 0.25)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('vcut', 0, 99, t0, t1) + [glow(5.15, 6.75, S(11), t1, 1.0)])
    item('caption', S(11), t1, text='THE PASS LEAVES AS HE PUSHES OFF · MEETS HIM AT THE SPOT')
    t0, t1 = seg(12)
    clip('03-catch', t0, t1, 'vcut', [(t0, mv_['p_wing_c'] + 0.25), (t1 - 0.2, DUR['vcut'])], [key(t0, CAM_R), key(t1, push(CAM_R, 0.9), 'linear')],
         markers(t0, t1) + [ring('O2', S(12), t1, GOLD, 1.0, True)], [pin('O2', 'CHEST TO THE RIM', W(12, 'chest'), t1, 'gold')])
    item('caption', S(12), t1, text='FEET SET · CHEST TO THE RIM · A THREAT')

    # =========================================================================================== 04 BACKDOOR
    chapter(4, 13, 'THE BACKDOOR CUT', 'The answer to denial.')
    t0, t1 = seg(13)
    mv('bd', 0.0, 0.3, t0, t1, same(CAM_R, t0, t1), markers(t0, t1) + [ring('X2', S(13), t1, RED, 1.0, True), plane('O1', 'O2', W(13, 'answer'), t1, RED)], sid='04-deny')
    item('caption', S(13), t1, text='DENIAL: A HAND IN THE PASSING LANE', tone='red')
    t0, t1 = seg(14)
    clip('04-step', t0, t1, 'bd', [(t0, 0.3), (W(14, 'step'), 0.5), (t1, mb['plant'])], same(CAM_R, t0, t1),
         markers(t0, t1) + [proute('O2', 0.5, mb['plant'], 0.4, mb['plant']), ring('X2', W(14, 'commits') - 0.2, t1, RED, 1.0, True)])
    item('caption', S(14), W(14, 'Take') - 0.1, text='HE JUMPS INTO THE LANE', tone='white')
    item('caption', W(14, 'Take'), t1, text='A STEP UP · SO HE COMMITS')
    t0, t1 = seg(15)
    clip('04-cut', t0, t1, 'bd', [(t0, mb['plant'] - 0.05), (t1, mb['p_bd'] + 0.25)], [key(t0, push(CAM_R, 0.95)), key(t1, push(CAM_R, 0.92), 'linear')],
         markers(t0, t1) + [proute('O2', mb['cut'], mb['gather'], mb['plant'], mb['p_bd'] + 0.3)])
    item('badge', S(15) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(15), t1, text='PLANT · CUT HARD BEHIND HIM TO THE RIM')
    t0, t1 = seg(16)
    clip('04-pass', t0, t1, 'bd', [(t0, mb['p_bd'] - 0.3), (t1, mb['gather'] + 0.15)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('bd', 0, 99, t0, t1) + [ring('O1', S(16), W(16, 'bounce'), GOLD, 0.9), ring('X2', S(16), t1, RED, 0.95)])
    item('caption', S(16), t1, text='THE PASSER READS THE SAME DENIAL', sub='bounce pass, away from the defender')
    t0, t1 = seg(17)
    clip('04-space', t0, t1, 'bd', [(t0, mb['gather']), (t1 - 0.2, DUR['bd'])], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [glow(0.4, 2.8, S(17), t1, 2.2), ring('X4', W(17, 'Spacing'), t1, WHITE, 0.9), ring('X5', W(17, 'Spacing'), t1, WHITE, 0.9)])
    item('caption', S(17), t1, text='EMPTY PAINT · SPACING KEEPS THE LANE OPEN')

    # =========================================================================================== 05 L-CUT
    chapter(5, 18, 'THE L-CUT', 'Up the lane line, out to the wing.')
    ml, mlb = M['lcut'], M['lcut-bd']
    t0, t1 = seg(18)
    mv('lcut', 0.0, 0.5, t0, t1, same(CAM_R, t0, t1), markers(t0, t1) + [ring('O2', W(18, 'block'), t1, GOLD, 1.0, True)], sid='05-block')
    item('caption', W(18, 'start'), t1, text='START NEAR THE BLOCK')
    t0, t1 = seg(19)
    clip('05-up', t0, t1, 'lcut', [(t0, 0.5), (t1, ml['elbow'] - 0.1)], same(CAM_R, t0, t1),
         markers(t0, t1) + [proute('O2', 0.5, ml['elbow'], 0.5, ml['elbow']), ring('X2', W(19, 'follows') - 0.2, t1, WHITE, 0.95)])
    item('caption', S(19), t1, text='UP THE LANE LINE TO THE ELBOW', sub='his defender follows, on his back')
    t0, t1 = seg(20)
    clip('05-out', t0, t1, 'lcut', [(t0, ml['elbow'] - 0.15), (W(20, 'right') , ml['p_wing'] + 0.1), (t1 - 0.2, DUR['lcut'])], same(CAM_R, t0, t1),
         markers(t0, t1) + [proute('O2', ml['out'], ml['p_wing_c'], ml['elbow'] - 0.1, ml['p_wing_c'] + 0.5)] + passes('lcut', 0, 99, t0, t1))
    item('caption', S(20), t1, text='SHARP CUT OUT TO THE WING', sub='the right angle creates the space')
    t0, t1 = seg(21)
    clip('05-over', t0, t1, 'lcut-bd', [(t0, mlb['elbow'] - 0.8), (W(21, 'plant'), mlb['cut']), (t1 - 0.2, mlb['layup_in'] + 0.4)], same(CAM_R, t0, t1),
         markers(t0, t1) + [ring('X2', S(21), W(21, 'plant'), RED, 1.0, True), proute('O2', mlb['cut'], mlb['gather'], mlb['cut'] - 0.1, mlb['layup'])]
         + passes('lcut-bd', 0, 99, t0, t1))
    item('name', S(21), t1, text='OVER THE TOP', sub='→ plant, back to the rim', kicker='THE READ')

    # =========================================================================================== 06 45-DEGREE CUT
    chapter(6, 22, 'THE 45-DEGREE CUT', 'In front of your defender.')
    m4 = M['cut45']
    t0, t1 = seg(22)
    mv('cut45', 0.0, 0.3, t0, t1, same(CAM_R, t0, t1),
       markers(t0, t1) + [path([(5.35, 7.45), (4.0, 6.65), (2.35, 4.65), (0.9, 2.6)], W(22, 'angle') - 0.2, t1, GOLD, 'O2'), ring('X2', W(22, 'front'), t1, WHITE, 0.95)], sid='06-what')
    item('caption', S(22), t1, text='FROM THE WING · AT AN ANGLE TO THE RIM · IN FRONT')
    t0, t1 = seg(23)
    mv('cut45', 0.3, 0.4, t0, t1, same(CAM_R, t0, t1), markers(t0, t1) + [sep('O2', 'X2', S(23), t1), ring('X2', S(23), t1, RED, 1.0, True)], sid='06-when')
    item('caption', S(23), t1, text='HE PLAYS BEHIND YOU · OR RELAXES OFF THE BALL', tone='white')
    t0, t1 = seg(24)
    clip('06-cut', t0, t1, 'cut45', [(t0, 0.4), (W(24, 'cut'), m4['cut']), (t1, m4['p_45'] + 0.15)], same(CAM_R, t0, t1),
         markers(t0, t1) + [proute('O2', 0.4, m4['p_45_c'], 0.4, m4['p_45'] + 0.2)], [pin('O2', 'BETWEEN HIM AND THE BALL', W(24, 'between'), t1, 'gold')])
    item('caption', S(24), t1, text='STEP OUT · CUT AT 45° · BETWEEN HIM AND THE BALL')
    t0, t1 = seg(25)
    clip('06-finish', t0, t1, 'cut45', [(t0, m4['p_45'] - 0.2), (W(25, 'leads'), m4['p_45'] + 0.4), (t1 - 0.2, DUR['cut45'])], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('cut45', 0, 99, t0, t1))
    item('caption', S(25), W(25, 'finish') - 0.1, text='A TARGET HAND · THE PASS LEADS HIM')
    item('caption', W(25, 'finish'), t1, text='TWO STEPS · FINISH')

    # =========================================================================================== 07 BASELINE CUTS
    chapter(7, 26, 'BASELINE CUTS', 'Behind the helper\'s back.')
    mc = M['blcut']
    t0, t1 = seg(26)
    mv('blcut', 0.0, 0.3, t0, t1, same(CAM_BL, t0, t1), markers(t0, t1) + [ring('O5', W(26, 'weak-side'), t1, GOLD, 1.0, True)], sid='07-corner')
    item('caption', W(26, 'weak-side'), t1, text='THE WEAK-SIDE CORNER · THE HARDEST PLAYER TO GUARD')
    t0, t1 = seg(27)
    clip('07-head', t0, t1, 'blcut', [(t0, 0.3), (W(27, 'steps'), mc['headturn']), (t1, mc['cut'] - 0.1)], same(CAM_BL, t0, t1),
         markers(t0, t1) + [ring('X5', W(27, 'steps') - 0.1, t1, RED, 1.0, True), path([(4.95, 6.9), (4.15, 6.15), (2.75, 5.05), (1.35, 4.05)], S(27), t1, GOLD, 'O2')])
    item('caption', S(27), t1, text='MIDDLE DRIVE FROM THE 45 · HIS DEFENDER STEPS UP TO STOP IT')
    t0, t1 = seg(28)
    clip('07-cut', t0, t1, 'blcut', [(t0, mc['cut'] - 0.1), (W(28, 'wing'), mc['fill'] + 0.2), (t1, mc['p_cut'] + 0.1)], [key(t0, CAM_BL), key(t1, push(CAM_BL, 0.96), 'linear')],
         markers(t0, t1) + [proute('O5', mc['cut'], mc['gather'], mc['cut'] - 0.1, mc['p_cut'] + 0.3),
                            proute('O3', mc['fill'], mc['p_cut'] + 0.4, mc['fill'], mc['p_cut'] + 0.4, WHITE),
                            glow(-6.65, 1.5, W(28, 'corner') - 0.3, t1, 1.0)])
    item('caption', S(28), W(28, 'and') - 0.1, text='THAT IS THE MOMENT · CUT BEHIND HIS BACK')
    item('caption', W(28, 'and'), t1, text='THE WING DROPS · THE CORNER STAYS FILLED')
    t0, t1 = seg(29)
    clip('07-arrive', t0, t1, 'blcut', [(t0, mc['p_cut'] - 0.1), (t1 - 0.2, DUR['blcut'])], same(CAM_BL, t0, t1),
         markers(t0, t1) + passes('blcut', 0, 99, t0, t1) + [ring('O1', S(29), W(29, 'Too'), GOLD, 0.9)])
    item('caption', S(29), W(29, 'Too') - 0.1, text='ARRIVE IN THE DRIVER\'S VIEW')
    item('caption', W(29, 'Too'), t1, text='TOO EARLY → THE HELP IS STILL THERE', tone='white')

    # =========================================================================================== 08 RELOCATION
    chapter(8, 30, 'RELOCATING AFTER A PASS', 'The pass is not the end of your job.')
    mg, mt = M['rel-gng'], M['rel-thru']
    t0, t1 = seg(30)
    clip('08-pass', t0, t1, 'rel-gng', [(t0, 0.0), (t1, mg['p1_c'] - 0.1)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('rel-gng', 0, 1, t0, t1) + [ring('O1', W(30, 'pass', 1), t1, GOLD, 1.0, True)])
    item('caption', W(30, 'pass', 1), t1, text='THE PASS IS NOT THE END OF YOUR JOB')
    t0, t1 = seg(31)
    clip('08-gng', t0, t1, 'rel-gng', [(t0, mg['p1_c'] - 0.1), (W(31, 'cut'), mg['cut']), (t1 - 0.2, mg['layup_in'] + 0.4)], same(CAM_R, t0, t1),
         markers(t0, t1) + [ring('X1', S(31), W(31, 'cut'), RED, 1.0, True), proute('O1', mg['cut'], mg['gather'], mg['cut'] - 0.1, mg['layup'])]
         + passes('rel-gng', 2, 99, t0, t1))
    item('name', S(31), t1, text='HE TURNS TO THE BALL', sub='→ cut in front: GIVE AND GO', kicker='READ 1')
    t0, t1 = seg(32)
    clip('08-thru', t0, t1, 'rel-thru', [(t0, mt['p1_c'] - 0.1), (t1 - 0.2, DUR['rel-thru'])], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('X1', S(32), W(32, 'cut'), WHITE, 1.0, True), proute('O1', mt['cut'], mt['end'], mt['cut'] - 0.1, mt['end']),
                            proute('O3', mt['fill'], mt['end'], mt['fill'], mt['end'], WHITE), proute('O5', mt['fill'] + 0.4, mt['end'], mt['fill'] + 0.4, mt['end'], WHITE),
                            glow(-6.65, 1.25, W(32, 'empty') - 0.6, t1, 1.1)])
    item('name', S(32), t1, text='HE STAYS BETWEEN', sub='→ cut through, fill the empty corner', kicker='READ 2')
    t0, t1 = seg(33)
    mv('rel-thru', DUR['rel-thru'], DUR['rel-thru'], t0, t1, same(CAM_PANEL, t0, t1), markers(t0, t1), sid='08-sum')
    item('point', S(33) - 0.1, t1 + 0.2, heading='After every pass', items=[
        {'text': 'Pass', 'at': r3(W(33, 'Pass') - 0.05)}, {'text': 'Read', 'at': r3(W(33, 'read') - 0.05)}, {'text': 'Move', 'at': r3(W(33, 'move') - 0.05)},
        {'text': 'Never pass and watch', 'at': r3(W(33, 'Never') - 0.05), 'tone': 'red'}])

    # =========================================================================================== 09 PENETRATION
    chapter(9, 34, 'MOVING DURING PENETRATION', 'The drive changes every spot.')
    mp, md, mk = M['penbl'], M['drift'], M['pencorner']
    BLC = [(5.0, 5.4), (4.6, 3.6), (4.2, 2.75)]
    t0, t1 = seg(34)
    mv('pencorner', 0.0, 0.45, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1) + [path([(4.95, 6.9)] + BLC, W(34, 'drive'), t1, GOLD, 'O2')], sid='09-intro')
    item('caption', W(34, 'drive'), t1, text='THE DRIVE CHANGES EVERY SPOT')
    t0, t1 = seg(35)
    # V3 (owner 20 Dec, item 6): the strong-side corner does NOT lift; his defender helps -> pass back to the corner, open three
    clip('09-lift', t0, t1, 'pencorner', [(t0, 0.45), (W(35, 'helps'), mk['help'] + 0.15), (t1 - 0.2, mk['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('O4', W(35, 'corner'), t1, GOLD, 1.0, True), ring('X4', W(35, 'helps') - 0.2, W(35, 'pass') + 0.3, RED, 1.0, True)]
         + passes('pencorner', 0, 99, t0, t1),
         [pin('O4', 'STAYS IN THE CORNER', W(35, 'corner'), W(35, 'helps') - 0.1, 'gold'), pin('O4', 'OPEN THREE', W(35, 'open'), t1, 'gold')])
    item('caption', S(35), W(35, 'If') - 0.1, text='BASELINE DRIVE · THE CORNER STAYS IN THE CORNER')
    item('caption', W(35, 'If'), t1, text='HIS DEFENDER HELPS → PASS BACK TO THE CORNER', sub='open three')
    t0, t1 = seg(36)
    clip('09-slide', t0, t1, 'pencorner', [(t0, 0.45), (t1, mk['help'] + 0.6)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [proute('O1', mk['slide'], mk['slide'] + 1.6, mk['slide'], mk['help'] + 0.7), ring('O1', W(36, 'top'), t1, GOLD, 1.0, True)])
    item('badge', S(36) - 0.1, t1, text='REPLAY', tone='white')
    item('caption', S(36), t1, text='THE TOP SLIDES BEHIND THE DRIVE · SAFETY OUTLET')
    t0, t1 = seg(37)
    # V3 (owner 20 Dec, items 3 and 7): weak-side help on a baseline drive -> the corner rises into the middle (between the
    # restricted-area arc and the free-throw line), never along the baseline into the driver's path; O3 fills the corner
    clip('09-cut', t0, t1, 'penbl', [(t0, mp['help'] - 0.6), (W(37, 'never'), mp['help'] + 0.05), (W(37, 'rises'), mp['cut'] + 0.1),
                                     (W(37, 'wing'), mp['fill'] + 0.5), (t1 - 0.2, mp['shot_in'] + 0.3)], same(CAM_BL, t0, t1),
         markers(t0, t1) + [ring('X5', S(37), W(37, 'rises'), RED, 1.0, True),
                            {**path([(-6.7, 1.3), (-3.4, 0.85), (0.8, 1.2)], None, None, RED, 'O5'), 'from': W(37, 'never'), 'to': W(37, 'He') - 0.1},
                            {**blocked(-1.6, 1.0, None, None), 'from': W(37, 'baseline'), 'to': W(37, 'He') - 0.1},
                            proute('O5', mp['cut'], mp['p_cut_c'], mp['cut'] - 0.1, mp['p_cut'] + 0.3),
                            space(-1.0, 4.1, W(37, 'middle') - 0.2, W(37, 'wing'), 1.1),
                            ftext('ARC → FREE-THROW LINE', -1.0, 5.2, W(37, 'middle') - 0.2, W(37, 'wing') + 0.4, 0.42, GOLD),
                            proute('O3', mp['fill'], mp['p_cut'] + 0.6, mp['fill'], mp['p_cut'] + 0.6, WHITE),
                            glow(-6.65, 1.45, W(37, 'corner', 1) - 0.4, t1, 1.0)] + passes('penbl', 0, 99, t0, t1))
    item('caption', S(37), W(37, 'He') - 0.1, text='WEAK-SIDE HELP · NO BASELINE CUT INTO THE DRIVER\'S PATH', tone='red')
    item('caption', W(37, 'He'), t1, text='RISE INTO THE MIDDLE · BEHIND THE HELPER', sub='the wing drops and fills the corner')
    t0, t1 = seg(38)
    clip('09-drift', t0, t1, 'drift', [(t0, 0.0), (t1 - 0.2, md['shot_in'] + 0.4)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [path([(0.0, 9.05), (1.2, 7.8), (1.85, 5.9), (1.9, 4.5)], S(38), W(38, 'drifts'), GOLD),
                            proute('O2', md['drift'], md['p_kick'], md['drift'], md['p_kick']), ring('O2', W(38, 'wing'), t1, GOLD, 1.0, True)]
         + passes('drift', 0, 99, t0, t1))
    item('caption', S(38), t1, text='MIDDLE DRIVE · THE WING DRIFTS AWAY', sub='and stays in the driver\'s vision')
    t0, t1 = seg(39)
    ma = M['lane']
    clip('09-lane', t0, t1, 'lane', [(t0, 0.0), (t1 - 0.2, DUR['lane'])], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [proute('O2', ma['cut'], ma['stuck'], ma['cut'], ma['end'], RED), ring('X2', W(39, 'driving'), t1, RED, 1.0, True),
                            {**blocked(1.25, 5.6, None, None), 'pfrom': ma['stuck'] - 0.3, 'pto': ma['end']}])
    item('badge', S(39) - 0.1, t1, text='NEVER', tone='red')
    item('caption', S(39), t1, text='NEVER INTO THE DRIVING LANE · CLEAR IT', tone='red')

    # =========================================================================================== 10 COMBINING
    chapter(10, 40, 'COMBINING CUTS AND SPACING', 'Game speed, then the tactical replay.')
    for n, (k, play) in enumerate([(40, 'g1'), (44, 'g2')]):
        t0, t1 = seg(k)
        DG = DUR[play]
        gs = max(Ee(k) + 0.3, t1 - 0.2 - DG)
        clip(f'10-g{n + 1}', t0, t1, play, [(t0, 0.0), (gs, 0.0001), (t1 - 0.2, DG)], [key(t0, CAM_GAME), key(gs, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
             markers(t0, t1))
        item('badge', S(k), t1, text=f'POSSESSION {n + 1} · GAME SPEED', tone='white')
    t0, t1 = seg(41)
    clip('10-r1a', t0, t1, 'g1', [(t0, 0.4), (t1, g1['p_swing'] - 0.1)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('g1', 0, 1, t0, t1) + [ring('X1', W(41, 'between') - 0.3, W(41, 'keeps') + 0.5, WHITE, 1.0, True),
                                                       proute('O1', g1['cut'], g1['p_swing'], g1['cut'] - 0.1, g1['p_swing']),
                                                       proute('O3', g1['fill'], g1['p_swing'], g1['fill'], g1['p_swing'], WHITE),
                                                       proute('O5', g1['fill'] + 0.4, g1['p_swing'], g1['fill'] + 0.4, g1['p_swing'], WHITE)])
    item('badge', S(41) - 0.1, B(44) - 0.1, text='TACTICAL REPLAY')
    item('caption', S(41), t1, text='PASS AND CUT · STAYS BETWEEN → KEEP GOING · REFILL')
    t0, t1 = seg(42)
    clip('10-r1b', t0, t1, 'g1', [(t0, g1['p_swing'] - 0.1), (W(42, 'denied'), g1['deny'] + 0.1), (t1, g1['p_bd'] + 0.4)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('g1', 4, 99, t0, t1) + [ring('X5', W(42, 'denied') - 0.1, t1, RED, 1.0, True),
                                                        proute('O5', g1['bd'], g1['p_bd_c'], g1['bd'] - 0.1, g1['p_bd'] + 0.5)])
    item('caption', S(42), t1, text='THE BALL SWINGS · THE WING IS DENIED → BACKDOOR')
    t0, t1 = seg(43)
    clip('10-r1c', t0, t1, 'g1', [(t0, g1['p_bd'] + 0.3), (W(43, 'kick-out'), g1['p_kick'] + 0.1), (t1 - 0.2, g1['shot_in'] + 0.4)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('g1', 7, 99, t0, t1) + [ring('X1', S(43), W(43, 'corner', 1), RED, 1.0, True), ring('O1', W(43, 'corner', 1), t1, GOLD, 1.0, True)])
    item('caption', S(43), t1, text='THE CORNER DEFENDER HELPS · THE CORNER STAYED DEEP → OPEN')
    t0, t1 = seg(45)
    clip('10-r2a', t0, t1, 'g2', [(t0, g2['drive'] - 0.2), (W(45, 'weak-side'), g2['cut'] + 0.2), (t1, g2['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('g2', 1, 99, t0, t1) + [
             ring('O4', W(45, 'stays'), W(45, 'slides') + 0.6, GOLD, 1.0), proute('O1', g2['slide'], g2['slide'] + 1.6, g2['slide'], g2['help'] + 1.0),
             proute('O5', g2['cut'], g2['p_cut_c'], g2['cut'] - 0.1, g2['p_cut'] + 0.3), ring('X5', W(45, 'helper.') - 0.6, t1, RED, 1.0),
             space(-1.0, 4.1, W(45, 'middle') - 0.3, t1, 1.1)])
    item('badge', S(45) - 0.1, seg(46)[1] - 0.1, text='TACTICAL REPLAY')
    item('caption', S(45), t1, text='BASELINE DRIVE · CORNER STAYS · SLIDE BEHIND · RISE INTO THE MIDDLE')
    t0, t1 = seg(46)
    # V3 (owner 20 Dec, item 8): the left wing does NOT hold his spot: he drops into the corner the weak-side corner left
    clip('10-r2b', t0, t1, 'g2', [(t0, g2['cut'] - 0.3), (W(46, 'drops'), g2['fill'] + 0.3), (t1 - 0.2, DUR['g2'])], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('O3', S(46), t1, GOLD, 1.0, True), proute('O3', g2['fill'], DUR['g2'], g2['fill'] - 0.1, DUR['g2']),
                            glow(-6.65, 1.45, W(46, 'fills') - 0.2, t1, 1.0)],
         [pin('O3', 'FILLS THE CORNER', W(46, 'fills'), t1, 'gold')])
    item('caption', S(46), W(46, 'A') - 0.1, text='THE CORNER LEAVES → THE WING DROPS AND FILLS IT')
    item('caption', W(46, 'A'), t1, text='A CORNER NEVER STAYS EMPTY')

    # =========================================================================================== 11 COMMON MISTAKES
    chapter(11, 47, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(47, 'blind', 'sag', 'CUTTING WITHOUT READING THE DEFENDER', 'HE SAGS → STAY WIDE AND CATCH', ['X2'], ['O2']),
            (49, 'blearly', 'blcut', 'TOO EARLY: NO HELP YET · CORNER LEFT EMPTY', 'WAIT FOR THE HELP · CUT BEHIND IT · REFILL THE CORNER', ['X5', 'O3'], ['O5', 'O3']),
            (51, 'rel-occ', 'rel-thru', 'CUTTING INTO OCCUPIED SPACE', 'FILL THE EMPTY SPACE', ['X4'], ['O1']),
            (53, 'rel-stand', 'rel-gng', 'STANDING STILL AFTER PASSING', 'PASS, THEN CUT OR RELOCATE', ['X1'], ['O1']),
            (55, 'lane', 'drift', "MOVING INTO A TEAMMATE'S DRIVING LANE", 'CLEAR THE LANE · READY FOR THE KICK-OUT', ['X2'], ['O2'])]
    camf = {'blearly': CAM_BL, 'blcut': CAM_BL}
    for n, (k, bad, good, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            DG = DUR[play]
            p0 = 0.0 if kind == 'mistake' else r3(max(0.0, min(DG - (t1 - t0) + 0.4, M[play].get('cut', 1.0) - 0.6)))
            c = camf.get(play, CAM_MAIN)
            ov = markers(t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            ov += passes(play, 0, 99, t0, t1)
            clip(f'11-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.15, DG)], same(c, t0, t1), ov)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 12 TAKEAWAYS + OUTRO
    chapter(12, 57, 'KEY TAKEAWAYS', 'Move with intent.')
    t0 = cut['ch12']
    cut['outro'] = r3(S(58) - 0.35)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'g2', [(t0, DUR['g2']), (t1, DUR['g2'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='OFF-BALL MOVEMENT', items=[
        {'text': 'READ YOUR DEFENDER', 'at': r3(W(57, 'Read') - 0.1)}, {'text': 'TIME YOUR CUT WITH THE PASS', 'at': r3(W(57, 'Time') - 0.1)},
        {'text': 'FILL EMPTY SPACES', 'at': r3(W(57, 'Fill') - 0.1)}, {'text': 'MOVE AFTER EVERY PASS', 'at': r3(W(57, 'Move') - 0.1)},
        {'text': 'STAY OUT OF THE DRIVING LANE', 'at': r3(W(57, 'Stay') - 0.1)}, {'text': 'ADVANTAGE THERE? HOLD YOUR SPOT', 'at': r3(W(57, 'hold') - 0.1)}])
    clip('12-end', t1, END, 'g2', [(t1, DUR['g2']), (END, DUR['g2'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch%d' % n] for n in range(1, 13)]
    for n in range(1, 13):
        first = FIRST[n - 1]
        if n == 12:
            continue    # V2 (C-015-2 S-CONTRAST): the chapter-12 tag sat entirely under the summary card (ghost at 1.06:1)
        item('tag', S(first) + 1.0, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-015-off-ball-movement', 'title': 'E2A LEARN 015 - The Art of Off-Ball Movement', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, 13)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'R': CAM_R, 'BL': CAM_BL, 'SUM': CAM_SUM}}
    # SYS-7 (V2, 2026-12-13): reading time. A caption / point stays up at least words / 3.3 + 0.6 s: its 'to' is extended
    # up to the next item of the same type ('from' = voice anchor never moves); anything still short fails the build
    for typ in ('caption', 'point'):
        its = sorted([x for x in learn if x['type'] == typ], key=lambda x: x['from'])
        for i, x in enumerate(its):
            need = len((x.get('text', '') + ' ' + x.get('sub', '')).split()) / 3.3 + 0.6
            if x['to'] - x['from'] < need:
                nxt = its[i + 1]['from'] - 0.05 if i + 1 < len(its) else END
                x['to'] = r3(min(x['from'] + need, max(x['to'], nxt)))
            assert x['to'] - x['from'] >= need - 0.02, ('SYS-7 reading time', typ, x['from'], x.get('text'))
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al015.fit.words.json'))
    ap.add_argument('--voice', default='e2al015/voice.wav')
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
