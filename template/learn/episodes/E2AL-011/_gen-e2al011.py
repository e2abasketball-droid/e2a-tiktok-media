#!/usr/bin/env python3
"""E2A LEARN 011 - Breaking a 2-2-1 Full-Court Press (E2AL-011). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Offence view of E2AL-010: the defence is the SAME 2-2-1 rule set (learn/lib/press221.py, validate_press221.py), the
offence kit is learn/lib/pb221.py (on E2AL-006 pressbreak.py). Plays: plays.py (27 plays, all validators green).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al011.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Chapter 11 plays each possession at game
speed inside the long pause after its title, then a tactical replay under the description line.

  python3 learn/episodes/E2AL-011/_gen-e2al011.py --voice e2al011/mix.final.wav --out /tmp/e2al11/props.json [--meta M.json]
"""
import argparse, json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
sys.path.insert(0, os.path.join(T, 'scripts'))
from fullcourt import fc_cam  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al11-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['The structure', 'Alignment', 'Breaking the first line', 'Between the lines', 'Ball reversal', 'Sideline traps',
            'The second line', 'Attacking the safety', 'Time and organization', 'Common mistakes', 'Three possessions']


def pos(play, pid, t):
    """coach-frame (sx, y) of a player at play time t (tracks are [t, engine x, y])"""
    a = PL[play]['tracks'][pid]
    if t <= a[0][0]:
        return -a[0][1], a[0][2]
    for p, q in zip(a, a[1:]):
        if p[0] <= t <= q[0]:
            u = (t - p[0]) / max(1e-6, q[0] - p[0])
            return -(p[1] + u * (q[1] - p[1])), p[2] + u * (q[2] - p[2])
    return -a[-1][1], a[-1][2]


def mid(play, a, b, t, k=0.5):
    (x0, y0), (x1, y1) = pos(play, a, t), pos(play, b, t)
    return x0 + k * (x1 - x0), y0 + k * (y1 - y0)


# ------------------------------------------------------------------------------------------------------------ cameras
# side camera on the viewer's LEFT sideline (coach frame): the inbound end (y=28) is screen-left, the attacked basket
# (y=0) screen-right, the sx>0 sideline is the near one. Verified with stills (camtest, 8 Dec).
PANEL = (0.03, 0.34, 0.12, 0.09)        # room for a 'point' panel on the right
LEFTP = (0.36, 0.03, 0.12, 0.09)
SUMP = (0.52, 0.03, 0.14, 0.10)
C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_FULL_P = fc_cam((-7.6, 7.6, -0.3, 29.0), safe=PANEL)
C_FULL_L = fc_cam((-7.6, 7.6, -0.3, 29.0), safe=LEFTP)
C_SUM = fc_cam((-7.6, 7.6, -0.3, 29.0), safe=SUMP)
C_BACK = fc_cam((-7.6, 7.6, 10.0, 29.3))                       # inbound end + both press lines
C_BACK_P = fc_cam((-7.6, 7.6, 10.0, 29.3), safe=PANEL)
C_TIGHT = fc_cam((-7.6, 7.6, 14.0, 29.3))                      # the first line
C_MID = fc_cam((-7.6, 7.6, 4.0, 23.5))                         # between the lines -> the safety
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 15.5))                      # attacking the safety
C_INTRO = {**C_FULL, 'yaw': 64, 'pitch': 40, 'dist': r3(C_FULL['dist'] * 0.95)}
C_OUT = {**C_FULL, 'yaw': 112, 'pitch': 46}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


def hold(c, t0, t1, k=0.97):
    return [key(t0, c), key(t1, push(c, k), 'linear')]


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.2: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.4, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=1.1, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.75, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
FRONT, SECOND = ['X1', 'X2'], ['X3', 'X4']


def lines_ov(fr, to, op=0.2, safety=True):
    """the 2-2-1 read: front line, second line (white bands), the safety (ring)"""
    out = [band(FRONT, fr, to, WHITE, op), band(SECOND, fr, to, WHITE, op)]
    if safety:
        out.append(ring('X5', fr, to, WHITE, 1.0))
    return out


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6 and str(e['to']).startswith('O')]


def trap_area(play, t, fr, to, d1='X1', d2='X3', ball='O1', r=1.5):
    bx, by = pos(play, ball, t)
    a, b = pos(play, d1, t), pos(play, d2, t)
    x, y = (bx * 2 + a[0] + b[0]) / 4, (by * 2 + a[1] + b[1]) / 4
    return space(x, y, fr, to, r, color=RED)


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']

    def Ee(k):   # real end of a line (the fit maps a word end across an inserted pause: clamp the last word)
        w = L[k][-1]
        return min(w['end'], w['start'] + 0.9)

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(Ee(64) + 3.6)
    shots, learn, SPEEDS = [], [], {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0, mk=True):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Playback speed capped at maxv (<= 1.12).
        Overlays may carry pfrom / pto (PLAY times). mk: player markers for the whole shot."""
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
            assert -1e-6 <= v <= 1.12 + 1e-6, (sid, v)
            sp.append(round(v, 2))
        SPEEDS[sid] = sp
        conv = []
        for o in (markers(t0, t1) if mk else []) + list(ov):
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'] = loc(max(t0, o['from']) if o.get('from') is not None else t0)
            o['to'] = loc(min(t1, o['to']) if o.get('to') is not None else t1)
            if o['to'] > o['from']:
                conv.append(o)
        sc = []
        for o in scr:
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'], o['to'] = loc(max(t0, o['from'])), loc(min(t1, o['to']))
            if o['to'] > o['from']:
                sc.append(o)
        cams = cams or [key(t0, C_FULL), key(t1, C_FULL)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    # =========================================================================================== 00 INTRO
    cut['ch1'] = r3(S(1) - 0.6)
    t0, t1 = 0.0, cut['ch1']
    gl, gs, gp = W(0, 'lines'), W(0, 'safety'), W(0, 'spaces')
    g_two = W(0, 'Two', 2)
    clip('00-intro', t0, t1, 'c2-align', [(t0, 0.0), (t1, 4.0)], [key(0, C_INTRO), key(g_two - 0.4, C_FULL), key(t1, push(C_FULL, 0.97), 'linear')],
         [band(FRONT, gl - 0.6, t1), band(SECOND, gl - 0.3, t1), ring('X5', gs - 0.1, t1, WHITE, 1.0, True),
          space(0.3, 19.0, gp, t1, 1.0, 2.2, color=GOLD), space(4.0, 19.2, gp + 0.15, t1, 1.0, 1.6), space(-4.0, 19.2, gp + 0.3, t1, 1.0, 1.6)],
         [pin('X1', 'FRONT LINE', gl - 0.6, gs - 0.1, 'white'), pin('X3', 'SECOND LINE', gl - 0.3, gs - 0.1, 'white'), pin('X5', 'SAFETY', gs, t1, 'white')], maxv=0.9)
    item('intro', 0, g_two - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING A 2-2-1', 'FULL-COURT PRESS'],
         sub='Two lines and a safety. Play in the spaces between them.', code='E2AL-011')
    item('caption', gp - 0.1, t1 + 0.2, text='PLAY IN THE GAPS')   # V3 (S-READ): sub dropped (14 words in 1.96 s)

    # =========================================================================================== CH1 THE STRUCTURE
    t0 = cut['ch1']
    item('chapter', t0, Ee(1) + 0.7, n=1, total=11, title='THE STRUCTURE', sub='Two lines and a safety')
    cut['c1b'] = r3(S(3) - 0.2)
    t1 = cut['c1b']
    g0 = Ee(1) + 0.4
    clip('01-front', t0, t1, 'c1-shape', [(g0, 0.3), (W(2, 'allow') + 0.4, 1.4), (W(2, 'push') + 0.2, 2.26), (t1, 3.4)],
         [key(t0, C_BACK), key(t1, push(C_BACK, 0.96), 'linear')],
         [band(FRONT, S(2) - 0.1, t1), pin('X1', 'FRONT LINE', S(2), t1, 'white'), route('O1', 2.0, 4.8, W(2, 'push') - 0.2, t1, RED, True),
          ftext('SIDELINE', 6.9, 18.2, W(2, 'sideline') - 0.3, t1, 0.6, RED)] + passes('c1-shape', 0, 1, W(2, 'inbound') - 0.4, W(2, 'push')))
    item('caption', S(2), W(2, 'push') - 0.15, text='FRONT LINE: ALLOW THE INBOUND')
    item('caption', W(2, 'push'), t1, text='…THEN FORCE THE SIDELINE')
    t0 = cut['c1b']
    cut['c1c'] = r3(S(4) - 0.2)
    t1 = cut['c1c']
    gsf = W(3, 'safety')
    clip('01-second', t0, t1, 'c1-shape', [(t0, 3.4), (t1, 4.3)], [key(t0, C_FULL), key(t1, push(C_FULL, 0.97), 'linear')],
         [band(FRONT, t0, t1, WHITE, 0.12), band(SECOND, S(3) - 0.1, t1), ring('X3', W(3, 'waits'), gsf - 0.1, GOLD, 1.0, True),
          ring('X5', gsf - 0.1, t1, WHITE, 1.05, True), space(0.0, 3.0, W(3, 'protecting') - 0.1, t1, 1.5, color=WHITE)],
         [pin('X4', 'SECOND LINE: THE LANES', S(3), gsf - 0.1, 'white'), pin('X3', 'WAITS TO TRAP', W(3, 'waits'), gsf - 0.1, 'gold'),
          pin('X5', 'SAFETY: DEEP', gsf, t1, 'white')], maxv=0.6)
    item('caption', S(3), gsf - 0.15, text='SECOND LINE: GUARDS THE LANES NEAR HALF COURT')
    item('caption', gsf, t1, text='THE SAFETY PROTECTS THE BASKET', tone='white')
    t0 = cut['c1c']
    cut['c1d'] = r3(S(5) - 0.2)
    t1 = cut['c1d']
    gtr = W(4, 'trap')
    clip('01-trap', t0, t1, 'c1-shape', [(t0, 4.3), (gtr + 0.4, 4.95), (t1, 5.9)], [key(t0, C_BACK), key(t1, push(C_BACK, 0.95), 'linear')],
         [space(0.2, 19.6, S(4), gtr - 0.1, 1.2, 2.6, color=RED), ftext('CLOSED', 0.2, 19.6, S(4) + 0.2, gtr - 0.1, 0.7, RED),
          trap_area('c1-shape', 5.0, gtr - 0.1, t1), ring('X1', W(4, 'two') - 0.1, t1, RED, 1.0), ring('X3', W(4, 'two') - 0.1, t1, RED, 1.0),
          cov('X1', 'X3', W(4, 'lines') - 0.3, t1, RED)],
         [pin('X1', 'FRONT LINE', W(4, 'two'), t1, 'red'), pin('X3', 'SECOND LINE', W(4, 'two') + 0.1, t1, 'red')])
    item('caption', S(4), gtr - 0.15, text='THE MIDDLE IS CLOSED', tone='red')
    item('caption', gtr, t1, text='THE SIDELINE IS THE TRAP', tone='red', sub='two defenders from two different lines')
    t0 = cut['c1d']
    cut['ch2'] = r3(S(6) - 0.6)
    t1 = cut['ch2']
    gg = W(5, 'gaps')
    clip('01-adapt', t0, t1, 'c1-shape', [(t0, 1.2), (t1, 2.6)], hold(C_FULL_P, t0, t1),   # V3 (V-FROZEN): faster remap
         lines_ov(t0, t1, 0.16) + [space(0.4, 19.4, gg, t1, 1.0, 2.2), space(4.3, 19.6, gg + 0.15, t1, 0.9, 1.5), space(-4.0, 19.6, gg + 0.3, t1, 0.9, 1.5)],
         [pin('O1', 'FIRST CATCH: NO TRAP', S(5) + 0.4, gg - 0.1, 'gold')], maxv=0.4)
    item('point', t0 + 0.1, t1 + 0.2, heading='2-2-1 vs diamond', items=[
        {'text': 'Rarely traps the first catch', 'at': r3(W(5, 'rarely') - 0.05)}, {'text': 'It waits', 'at': r3(W(5, 'waits') - 0.05)},
        {'text': 'Gaps between its lines', 'at': r3(gg - 0.1)}, {'text': 'Adapt to that shape', 'at': r3(W(5, 'Adapt') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH2 ALIGNMENT
    t0 = cut['ch2']
    item('chapter', t0, Ee(6) + 0.7, n=2, total=11, title='ALIGNMENT', sub='Width · depth · someone between the lines')
    cut['c2b'] = r3(S(8) - 0.2)
    t1 = cut['c2b']
    g0 = Ee(6) + 0.4
    gr, gm, gd = W(7, 'receivers'), W(7, 'middle'), W(7, 'deep')
    clip('02-align', t0, t1, 'c2-align', [(g0, 0.0), (t1, 4.6)], [key(t0, C_FULL), key(t1, push(C_FULL, 0.97), 'linear')],
         lines_ov(t0, t1, 0.12) + [ring('O4', W(7, 'inbounder') - 0.1, t1, GOLD, 1.0), ring('O1', gr - 0.3, t1, GOLD, 1.0), ring('O2', gr - 0.3, t1, GOLD, 1.0),
                                   ring('O3', gm - 0.1, t1, GOLD, 1.0, True), ring('O5', gd - 0.1, t1, GOLD, 1.0, True)],
         [pin('O4', 'BACKWARD SUPPORT', W(7, 'inbounder'), t1, 'gold'), pin('O1', 'WIDE', gr - 0.2, t1, 'gold'), pin('O2', 'WIDE', gr - 0.2, t1, 'gold'),
          pin('O3', 'BETWEEN THE LINES', gm, t1, 'gold'), pin('O5', 'DEEP', gd, t1, 'gold')], maxv=0.6)
    item('name', S(7) - 0.2, gr - 0.1, kicker='OFFENSE', text='ALIGNMENT', sub='Five jobs against two lines and a safety')
    t0 = cut['c2b']
    cut['c2c'] = r3(S(9) - 0.2)
    t1 = cut['c2c']
    ox, oy = pos('c2-align', 'O3', 4.6)
    clip('02-gap', t0, t1, 'c2-align', [(t0, 4.6), (t1, 4.6001)], hold(C_BACK, t0, t1, 0.95),
         lines_ov(t0, t1, 0.12) + [space(ox, oy, S(8), t1, 1.0, 1.8), ring('O3', S(8), t1, GOLD, 1.0, True),
                                   cov('X1', 'O3', W(8, 'two') - 0.1, t1, GOLD), cov('X4', 'O3', W(8, 'two') - 0.1, t1, GOLD), cov('X2', 'O3', W(8, 'two'), t1, GOLD)],
         [pin('O3', 'IN THE GAP', S(8), W(8, 'two') - 0.1, 'gold'), pin('O3', 'WHO TAKES HIM?', W(8, 'decide') - 0.2, t1, 'gold')])
    item('caption', S(8), W(8, 'In', 1) - 0.1, text='IN THE GAPS, NOT BEHIND DEFENDERS')
    item('caption', W(8, 'In', 1), t1, text='TWO DEFENDERS MUST DECIDE')
    t0 = cut['c2c']
    cut['ch3'] = r3(S(10) - 0.6)
    t1 = cut['ch3']
    gR = W(9, 'Right') - 0.15
    clip('02-wrong', t0, gR, 'c2-behind', [(t0, 2.4), (gR, 4.6)], [key(t0, C_FULL), key(gR, C_FULL)],
         lines_ov(t0, gR, 0.12) + [ring(p, S(9), gR, RED, 1.0) for p in ['O2', 'O3', 'O5']] + [ftext('NO ANGLES', 0.0, 13.2, W(9, 'no'), gR, 0.75, RED)])
    item('badge', t0, gR, text='INCORRECT', tone='red')
    item('caption', S(9), gR, text='THREE PLAYERS BEHIND THE SECOND LINE', tone='red')
    clip('02-right', gR, t1, 'c2-align', [(gR, 3.0), (t1, 4.6)], [key(gR, C_FULL), key(t1, push(C_FULL, 0.97), 'linear')],
         lines_ov(gR, t1, 0.12) + [ring('O1', W(9, 'width'), t1, GOLD, 1.0), ring('O2', W(9, 'width'), t1, GOLD, 1.0), ring('O5', W(9, 'depth'), t1, GOLD, 1.0),
                                   ring('O3', W(9, 'someone'), t1, GOLD, 1.0, True)], maxv=0.8)
    item('badge', gR, t1, text='CORRECT')
    item('caption', gR + 0.05, t1, text='WIDTH · DEPTH · BETWEEN THE LINES')

    # =========================================================================================== CH3 BREAKING THE FIRST LINE
    t0 = cut['ch3']
    item('chapter', t0, Ee(10) + 0.7, n=3, total=11, title='BREAKING THE FIRST LINE', sub='Move the ball before the press settles')
    cut['c3b'] = r3(S(12) - 0.2)
    t1 = cut['c3b']
    g0 = Ee(10) + 0.4
    clip('03-catch', t0, t1, 'c3-reverse', [(g0, 0.4), (W(11, 'catches') + 0.3, 1.76), (W(11, 'sideline') + 0.3, 2.6), (t1, 2.76)],
         [key(t0, C_TIGHT), key(t1, C_TIGHT)],
         [band(FRONT, W(11, 'front') - 0.2, t1), route('O1', 1.76, 3.0, W(11, 'funnels') - 0.3, t1, RED, True)] + passes('c3-reverse', 0, 1, t0, W(11, 'funnels')),
         [pin('X1', 'FUNNEL TO THE SIDELINE', W(11, 'funnels'), W(11, 'Move') - 0.1, 'red'), pin('O1', 'MOVE IT NOW', W(11, 'Move'), t1, 'gold')], maxv=0.9)
    item('caption', W(11, 'Move'), t1, text='MOVE THE BALL BEFORE IT SETTLES')
    t0 = cut['c3b']
    cut['c3c'] = r3(S(13) - 0.2)
    t1 = cut['c3c']
    gx, gy = mid('c3-reverse', 'X1', 'X2', 5.6)
    # V7 (owner 28 Dec): the inbounder takes the back pass in the MIDDLE, the far front defender has to step out, then a
    # QUICK reversal. Once at real speed (the passes are fast), then the tactical replay of the two keys.
    ga, gb = r3(W(12, 'far') - 0.2), r3(W(12, 'Then') - 0.15)
    clip('03-reverse', t0, ga, 'c3-reverse', [(t0, 2.0), (ga, 4.6)], [key(t0, C_TIGHT), key(ga, C_BACK)],
         passes('c3-reverse', 2, 5, t0, ga), [pin('O4', 'IN THE MIDDLE', W(12, 'middle') - 0.2, ga, 'gold')])
    item('badge', t0, ga, text='GAME SPEED')
    clip('03-reverse-b', ga, gb, 'c3-reverse', [(ga, 2.4), (gb, 3.44)], [key(ga, C_TIGHT), key(gb, C_TIGHT)],
         passes('c3-reverse', 2, 3, ga, gb) + [ring('X2', W(12, 'step') - 0.3, gb, RED, 1.0, True)],
         [pin('X2', 'HAS TO STEP OUT', W(12, 'step') - 0.3, gb, 'red')], maxv=0.6)
    clip('03-reverse-c', gb, t1, 'c3-reverse', [(gb, 3.3), (W(12, 'gap') + 0.3, 5.9), (t1, 7.0)], [key(gb, C_TIGHT), key(t1, C_BACK)],
         passes('c3-reverse', 3, 5, gb, t1) + [route('X1', 3.3, 5.8, W(12, 'sideways') - 0.4, t1, WHITE, True), route('X2', 3.3, 5.8, W(12, 'sideways') - 0.4, t1, WHITE, True),
                                              space(gx, gy, W(12, 'gap') - 0.1, t1, 1.0, 1.8)],
         [pin('X1', 'RUNS SIDEWAYS', W(12, 'sideways') - 0.1, W(12, 'gap') - 0.1, 'white'), pin('O3', 'GAP', W(12, 'gap'), t1, 'gold')])
    item('badge', ga, t1, text='TACTICAL REPLAY')
    item('caption', S(12), ga - 0.05, text='BACK TO THE INBOUNDER · IN THE MIDDLE')
    item('caption', ga, gb - 0.05, text='THE FAR FRONT DEFENDER STEPS OUT')
    item('caption', gb, t1, text='QUICKLY ACROSS · A GAP OPENS')
    t0 = cut['c3c']
    cut['c3d'] = r3(S(14) - 0.2)
    t1 = cut['c3d']
    clip('03-flash', t0, t1, 'c3-flash', [(t0, 1.5), (W(13, 'flashes') + 0.3, 2.76), (W(13, 'behind', 1) + 0.4, 3.38), (W(13, 'two') - 0.1, 3.9), (t1, DUR['c3-flash'])],
         [key(t0, C_BACK), key(t1, push(C_BACK, 0.96), 'linear')],
         passes('c3-flash', 2, 9, t0, t1) + [route('O3', 1.6, 3.38, W(13, 'flashes') - 0.4, t1, GOLD), band(FRONT, W(13, 'two'), t1, RED, 0.18)],
         [pin('O3', 'FLASH', W(13, 'flashes'), W(13, 'two') - 0.1, 'gold'), pin('X1', 'OUT OF THE PLAY', W(13, 'two'), t1, 'red'),
          pin('X2', 'OUT OF THE PLAY', W(13, 'two') + 0.1, t1, 'red')])
    item('caption', S(13), W(13, 'two') - 0.1, text='OR THE MIDDLE PLAYER FLASHES BEHIND THEM')
    item('caption', W(13, 'two'), t1, text='ONE PASS · TWO DEFENDERS BEATEN')
    t0 = cut['c3d']
    cut['ch4'] = r3(S(15) - 0.6)
    t1 = cut['ch4']
    clip('03-dribble', t0, t1, 'c3-dribble', [(t0, 1.5), (W(14, 'controlled') + 0.2, 2.1), (W(14, 'middle') + 0.3, 3.6), (W(14, 'eyes') + 0.3, 4.51), (t1, DUR['c3-dribble'])],
         [key(t0, C_TIGHT), key(W(14, 'middle'), C_BACK), key(t1, C_BACK)],
         passes('c3-dribble', 4, 9, t0, t1) + [route('O1', 2.0, 4.5, W(14, 'change') - 0.4, t1, GOLD), ring('O1', W(14, 'controlled') - 0.2, W(14, 'eyes') + 0.6, GOLD, 1.0, True)],
         [pin('O1', 'CHANGE DIRECTION', W(14, 'change'), W(14, 'eyes') - 0.1, 'gold'), pin('O1', 'EYES UP', W(14, 'eyes'), t1, 'gold')])
    item('caption', S(14), t1, text='OVERPLAYED? A CONTROLLED DRIBBLE TO THE MIDDLE')

    # =========================================================================================== CH4 BETWEEN THE LINES
    t0 = cut['ch4']
    item('chapter', t0, Ee(15) + 0.7, n=4, total=11, title='BETWEEN THE LINES', sub='Three choices on one catch')
    cut['c4b'] = r3(S(17) - 0.2)
    t1 = cut['c4b']
    g0 = Ee(15) + 0.4
    gc = W(16, 'three')
    clip('04-choices', t0, t1, 'c4-gap', [(g0, 1.6), (W(16, 'catch') + 0.5, 3.79), (gc, 4.39), (t1, 4.3901)],
         [key(t0, C_BACK), key(gc - 0.3, C_MID), key(t1, C_MID)],
         lines_ov(t0, gc, 0.14) + passes('c4-gap', 2, 4, t0, t1) +
         [ring('O3', W(16, 'catch'), t1, GOLD, 1.0, True), cov('O3', 'O5', W(16, 'ahead') - 0.1, t1, GOLD), cov('O3', 'O2', W(16, 'weak') - 0.1, t1, GOLD),
          space(*pos('c4-gap', 'O3', 4.39), W(16, 'drive') - 0.1, t1, 1.0, 2.0)],
         [pin('O5', 'PASS AHEAD', W(16, 'ahead'), t1, 'gold'), pin('O3', 'DRIVE THE MIDDLE', W(16, 'drive'), t1, 'gold'),
          pin('O2', 'WEAK SIDE', W(16, 'weak'), t1, 'gold')])
    item('badge', gc, t1, text='FREEZE · THREE CHOICES')
    t0 = cut['c4b']
    gT = W(17, 'Too')
    cut['c4c'] = r3(S(18) - 0.2)
    t1 = cut['c4c']
    clip('04-timing', t0, gT - 0.15, 'c4-gap', [(t0, 1.5), (W(17, 'commits') + 0.2, 2.6), (gT - 0.15, 3.8)], [key(t0, C_BACK), key(gT - 0.15, C_BACK)],
         passes('c4-gap', 2, 4, t0, gT) + [ring('X1', W(17, 'front') - 0.2, gT, WHITE, 1.0), ring('X2', W(17, 'front') - 0.2, gT, WHITE, 1.0),
                                           route('O3', 2.0, 3.8, W(17, 'Flash') - 0.2, gT, GOLD)],
         [pin('O3', 'FLASH NOW', W(17, 'Flash'), gT - 0.2, 'gold')])
    item('badge', t0, gT - 0.15, text='CORRECT TIMING')
    clip('04-early', gT - 0.15, t1, 'c4-early', [(gT - 0.15, 0.9), (t1, DUR['c4-early'])], [key(gT - 0.15, C_BACK), key(t1, C_BACK)],
         [ring('O3', gT, t1, RED, 1.0, True), space(*pos('c4-early', 'O3', 2.4), W(17, 'closes') - 0.3, t1, 1.0, 1.6, color=RED)],
         [pin('O3', 'TOO EARLY', gT, t1, 'red')])
    item('badge', gT - 0.15, t1, text='INCORRECT', tone='red')
    item('caption', gT, t1, text='TOO EARLY: THE SPACE CLOSES', tone='red')
    t0 = cut['c4c']
    cut['ch5'] = r3(S(19) - 0.6)
    t1 = cut['ch5']
    gO = W(18, 'One')
    clip('04-hidden', t0, t1, 'c4-behind', [(t0, 1.8), (gO - 0.1, 3.8), (W(18, 'gap') + 0.2, 4.87), (W(18, 'lane') + 0.3, 5.55), (t1, DUR['c4-behind'])],
         [key(t0, C_BACK), key(t1, push(C_BACK, 0.96), 'linear')],
         passes('c4-behind', 4, 9, gO, t1) + [ring('O3', S(18), gO - 0.1, WHITE, 1.0), ring('O3', gO, t1, GOLD, 1.0, True),
                                              space(*pos('c4-behind', 'O3', 4.87), W(18, 'gap') - 0.1, t1, 1.0, 1.7)],
         [pin('O3', 'HIDDEN', S(18) + 0.3, gO - 0.1, 'white'), pin('O3', 'STEP INTO THE GAP', gO, t1, 'gold')])
    # V4 (owner review 20 Dec): starting behind a defender is the first step of this move, not an error: neutral white
    item('caption', S(18), gO - 0.1, text='BEHIND A DEFENDER: NOBODY CAN FIND YOU', tone='white')
    item('caption', gO, t1, text='ONE STEP INTO THE GAP · THE LANE OPENS')

    # =========================================================================================== CH5 BALL REVERSAL
    t0 = cut['ch5']
    item('chapter', t0, Ee(19) + 0.7, n=5, total=11, title='BALL REVERSAL', sub='Move the defense, then attack')
    cut['c5b'] = r3(S(21) - 0.2)
    t1 = cut['c5b']
    g0 = Ee(19) + 0.4
    clip('05-side', t0, t1, 'c5-reverse', [(g0, 0.6), (W(20, 'side') + 0.3, 1.9), (t1, 3.4)], [key(t0, C_BACK), key(t1, C_BACK)],
         lines_ov(W(20, 'whole') - 0.2, t1, 0.18) + [ftext('BALL SIDE', 4.0, 25.6, W(20, 'side') - 0.2, t1, 0.65, WHITE)],
         [pin('X2', 'THE PRESS SHIFTS', W(20, 'shifts') - 0.2, t1, 'white')], maxv=0.9)
    t0 = cut['c5b']
    cut['c5c'] = r3(S(22) - 0.2)
    t1 = cut['c5c']
    # V7: back pass to the inbounder in the middle (the other front defender steps out), then a quick pass across
    ga, gb = r3(W(21, 'pulls') - 0.2), r3(W(21, 'Then') - 0.15)
    clip('05-reverse', t0, ga, 'c5-reverse', [(t0, 3.2), (ga, 5.6)], [key(t0, C_BACK), key(ga, C_BACK)],
         passes('c5-reverse', 3, 6, t0, ga), [pin('O4', 'IN THE MIDDLE', W(21, 'middle') - 0.3, ga, 'gold')])
    item('badge', t0, ga, text='GAME SPEED')
    clip('05-reverse-b', ga, gb, 'c5-reverse', [(ga, 3.6), (gb, 4.53)], [key(ga, C_BACK), key(gb, C_BACK)],
         passes('c5-reverse', 3, 4, ga, gb) + [ring('X2', W(21, 'other') - 0.2, gb, RED, 1.0, True)],
         [pin('X2', 'STEPS OUT', W(21, 'other') - 0.2, gb, 'red')], maxv=0.6)
    clip('05-reverse-c', gb, t1, 'c5-reverse', [(gb, 4.0), (W(21, 'catches') + 0.2, 5.2), (t1, 7.6)], [key(gb, C_BACK), key(t1, C_BACK)],
         passes('c5-reverse', 4, 6, gb, t1) + [space(-5.4, 14.5, W(21, 'far') - 0.1, t1, 1.0, 2.6, 90, GOLD), ftext('OPEN LANE', -5.4, 14.5, W(21, 'far'), t1, 0.6, GOLD)],
         [pin('O2', 'WEAK SIDE', W(21, 'weak') - 0.1, t1, 'gold')])
    item('badge', ga, t1, text='TACTICAL REPLAY')
    item('caption', S(21), ga - 0.05, text='BACK TO THE MIDDLE')
    item('caption', ga, gb - 0.05, text='THE OTHER FRONT DEFENDER STEPS OUT')
    item('caption', gb, t1, text='QUICK PASS ACROSS · FAR LANE OPEN')
    t0 = cut['c5c']
    cut['c5d'] = r3(S(23) - 0.2)
    t1 = cut['c5d']
    clip('05-moved', t0, t1, 'c5-reverse', [(t0, 6.16), (t1, 6.1601)], hold(C_BACK, t0, t1, 0.95),
         [route('X1', 1.8, 6.16, t0, t1, WHITE, True), route('X2', 1.8, 6.16, t0, t1, WHITE, True), route('X3', 1.8, 6.16, t0, t1, WHITE, True),
          ring('O2', W(22, 'Look') - 0.1, t1, GOLD, 1.0, True), route('O5', 6.16, 8.4, W(22, 'Look') - 0.1, t1, GOLD, True)],
         [pin('O2', 'LOOK FORWARD', W(22, 'Look'), t1, 'gold')])
    item('badge', t0, t1, text='FREEZE · THE DEFENSE MOVED TWICE')
    t0 = cut['c5d']
    cut['ch6'] = r3(S(24) - 0.6)
    t1 = cut['ch6']
    gP = W(23, 'Passing') - 0.15
    clip('05-attack', t0, gP, 'c5-reverse', [(t0, 6.16), (W(23, 'attack') + 0.3, 8.99), (gP, DUR['c5-reverse'])], [key(t0, C_BACK), key(gP, C_MID)],
         passes('c5-reverse', 8, 9, t0, gP, GOLD) + [route('O5', 6.2, 9.0, t0, gP, GOLD, True)], [pin('O5', 'ATTACK', W(23, 'attack') - 0.2, gP, 'gold')])
    item('caption', S(23), gP, text='REVERSAL HAS A PURPOSE', sub='move the defense, then attack')
    clip('05-passive', gP, t1, 'c5-passive', [(gP, 7.4), (t1, DUR['c5-passive'])], [key(gP, C_BACK), key(t1, C_BACK)],
         passes('c5-passive', 7, 12, gP, t1, RED) + [ring('O4', gP + 0.1, t1, RED, 1.0)], [pin('O1', '8 SECONDS RUNNING', W(23, 'eight') - 0.4, t1, 'red')], maxv=1.12)
    item('badge', gP, t1, text='INCORRECT', tone='red')
    item('caption', gP + 0.05, t1, text='PASSING JUST TO PASS BURNS YOUR 8 SECONDS', tone='red')

    # =========================================================================================== CH6 SIDELINE TRAPS
    t0 = cut['ch6']
    item('chapter', t0, Ee(24) + 0.7, n=6, total=11, title='SIDELINE TRAPS', sub='See it early · three responses')
    cut['c6b'] = r3(S(26) - 0.2)
    t1 = cut['c6b']
    g0 = Ee(24) + 0.4
    gco = W(25, 'coming')
    clip('06-see', t0, t1, 'c6-early', [(g0, 1.2), (W(25, 'stepping') + 0.3, 2.7), (gco + 0.2, 2.96), (t1, 3.0)],
         [key(t0, C_TIGHT), key(t1, push(C_TIGHT, 0.96), 'linear')],
         [ring('X3', W(25, 'second-line') - 0.1, t1, RED, 1.0, True), route('X3', 2.0, 3.2, W(25, 'stepping') - 0.3, t1, RED, True),
          ftext('SIDELINE', 7.0, 20.0, S(25), W(25, 'second-line'), 0.6, RED), trap_area('c6-early', 3.4, gco - 0.1, t1)],
         [pin('X3', 'STEPPING UP', W(25, 'stepping'), t1, 'red'), pin('O1', 'SEE IT EARLY', W(25, 'See') - 0.1, t1, 'gold')], maxv=0.8)
    item('caption', S(25), t1, text='BALL NEAR THE SIDELINE + A SECOND-LINER STEPPING UP', tone='red', sub='the trap is coming')
    t0 = cut['c6b']
    cut['c6c'] = r3(S(27) - 0.2)
    t1 = cut['c6c']
    clip('06-r1', t0, t1, 'c6-early', [(t0, 3.0), (W(26, 'pass') + 0.2, 3.3), (t1, DUR['c6-early'])], [key(t0, C_TIGHT), key(t1, C_BACK)],
         passes('c6-early', 3, 4, t0, t1, GOLD) + [ring('O5', W(26, 'pass'), t1, GOLD, 1.0, True)], [pin('O5', 'BEHIND THE TRAP', W(26, 'closes'), t1, 'gold')])
    item('name', S(26) - 0.2, t1, kicker='SIDELINE TRAP', text='RESPONSE 1', sub='Pass before the trap closes')
    t0 = cut['c6c']
    cut['c6d'] = r3(S(28) - 0.2)
    t1 = cut['c6d']
    clip('06-r2', t0, t1, 'c6-outlet', [(t0, 3.4), (W(27, 'trapped') + 0.3, 3.95), (W(27, 'outlet') + 0.2, 5.6), (t1, 6.9)],
         [key(t0, C_TIGHT), key(t1, push(C_TIGHT, 0.97), 'linear')],
         passes('c6-outlet', 5, 6, t0, t1, GOLD) + [trap_area('c6-outlet', 4.0, W(27, 'trapped') - 0.2, W(27, 'outlet') + 0.6), ring('O4', W(27, 'outlet') - 0.4, t1, GOLD, 1.0, True)],
         [pin('O1', 'PIVOT · BALL HIGH', W(27, 'Pivot'), W(27, 'outlet') - 0.1, 'gold'), pin('O4', 'OUTLET BEHIND', W(27, 'outlet') - 0.2, t1, 'gold')], maxv=0.9)
    item('name', S(27) - 0.2, t1, kicker='SIDELINE TRAP', text='RESPONSE 2', sub='Trapped: pivot, ball high, outlet behind')
    t0 = cut['c6d']
    cut['c6e'] = r3(S(29) - 0.2)
    t1 = cut['c6e']
    clip('06-r3', t0, t1, 'c6-gap', [(t0, 3.6), (W(28, 'gap') + 0.2, 4.95), (W(28, 'space') + 0.2, 5.87), (t1, 7.4)],
         [key(t0, C_TIGHT), key(t1, C_BACK)],
         passes('c6-gap', 5, 6, t0, t1, GOLD) + [trap_area('c6-gap', 4.0, t0, W(28, 'gap') + 0.3), space(*pos('c6-gap', 'O3', 5.87), W(28, 'gap') - 0.1, t1, 1.0, 1.7)],
         [pin('X3', 'TRAPPER LEFT A GAP', W(28, 'trapper') - 0.1, W(28, 'Pass') - 0.1, 'red'), pin('O3', 'BETWEEN THE LINES', W(28, 'Pass'), t1, 'gold')])
    item('name', S(28) - 0.2, t1, kicker='SIDELINE TRAP', text='RESPONSE 3', sub='Pass into the gap the trapper left')
    t0 = cut['c6e']
    cut['ch7'] = r3(S(30) - 0.6)
    t1 = cut['ch7']
    clip('06-dribble', t0, t1, 'c6-dribble', [(t0, 1.9), (W(29, 'trap') + 0.3, 3.9), (W(29, 'closely') + 0.2, 4.6), (t1, DUR['c6-dribble'])],
         [key(t0, C_TIGHT), key(t1, push(C_TIGHT, 0.94), 'linear')],
         [route('O1', 1.8, 3.9, t0, W(29, 'Pick'), RED, True), trap_area('c6-dribble', 4.2, W(29, 'trap') - 0.1, t1),
          ring('O1', W(29, 'closely') - 0.2, t1, RED, 1.1, True)],
         [pin('O1', 'CLOSELY GUARDED · 5 S', W(29, 'closely'), t1, 'red')])
    item('badge', t0, t1, text='INCORRECT', tone='red')
    item('caption', S(29), W(29, 'Pick') - 0.1, text='SIDELINE DRIBBLING INVITES THE TRAP', tone='red')
    item('caption', W(29, 'Pick'), t1, text='CLOSELY GUARDED: 5 SECONDS', tone='red', sub='FIBA Art. 27 · within 1 m, active guarding')

    # =========================================================================================== CH7 THE SECOND LINE
    t0 = cut['ch7']
    item('chapter', t0, Ee(30) + 0.7, n=7, total=11, title='THE SECOND LINE', sub='Three reads')
    cut['c7b'] = r3(S(32) - 0.2)
    t1 = cut['c7b']
    g0 = Ee(30) + 0.4
    clip('07-react', t0, t1, 'c7-r1', [(g0, 1.6), (W(31, 'catch') + 0.5, 3.73), (W(31, 'react') + 0.2, 4.2), (t1, 4.21)],
         [key(t0, C_BACK), key(t1, C_MID)],
         passes('c7-r1', 2, 4, t0, t1) + [band(SECOND, W(31, 'second') - 0.2, t1, GOLD, 0.24), ring('O3', W(31, 'catch'), t1, GOLD, 1.0, True)],
         [pin('X3', 'MUST REACT', W(31, 'react') - 0.1, t1, 'white')])
    item('badge', W(31, 'Three') - 0.1, t1, text='THREE READS')
    RD = [(32, 'c7-r1', 4.21, 'READ 1', 'Steps up → pass behind him', 'X3', 'STEPS UP', 'O1', 'BEHIND HIM'),
          (33, 'c7-r2', 4.21, 'READ 2', 'Stays deep → turn, face, advance', 'X3', 'STAYS DEEP', 'O3', 'TURN · FACE · ADVANCE'),
          (34, 'c7-r3', 4.21, 'READ 3', 'Collapses → find the weak side', 'X1', 'COLLAPSE', 'O2', 'WEAK SIDE')]
    for i, (k, play, ps, nm, sub, dx, dtxt, ox_, otxt) in enumerate(RD):
        a = cut['c7b'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2)
        gx_ = W(k, 'Pass' if k == 32 else ('Turn' if k == 33 else 'Find'))
        clip(f'07-read{i + 1}', a, b, play, [(a, ps - 1.1), (S(k) + 0.5, ps), (gx_ + 0.3, ps + 0.9), (b, DUR[play])], [key(a, C_MID), key(b, push(C_MID, 0.97), 'linear')],
             passes(play, 4, 9, a, b, GOLD) + [ring(dx, S(k) + 0.6, gx_, RED, 1.0), ring(ox_, gx_ - 0.1, b, GOLD, 1.0, True)] +
             ([band(['X1', 'X2', 'X3', 'X4'], S(k) + 0.8, b, RED, 0.16)] if k == 34 else []),
             [pin(dx, dtxt, S(k) + 0.6, gx_ - 0.1, 'red'), pin(ox_, otxt, gx_, b, 'gold')])
        item('name', S(k) - 0.2, b, kicker='SECOND LINE', text=nm, sub=sub)
    t0 = r3(S(35) - 0.2)
    cut['ch8'] = r3(S(36) - 0.6)
    t1 = cut['ch8']
    clip('07-open', t0, t1, 'c7-r3', [(t0, DUR['c7-r3'] - 2.6), (t1, DUR['c7-r3'] - 0.2)], hold(C_FULL_P, t0, t1))   # V3 (V-FROZEN): faster remap, no identical frames
    # V3 (S-READ): 24 -> 16 words, items spread out (was 24 words in 4.04 s)
    item('point', t0 + 0.1, t1 + 0.2, heading='Read the reaction', items=[
        {'text': 'Steps up → behind him', 'at': r3(t0 + 0.3)}, {'text': 'Stays deep → face, advance', 'at': r3(t0 + 1.0)},
        {'text': 'Collapses → weak side', 'at': r3(t0 + 1.7)}, {'text': 'See which one', 'at': r3(max(t0 + 2.3, W(35, 'See') - 0.05)), 'tone': 'white'}])

    # =========================================================================================== CH8 ATTACKING THE SAFETY
    t0 = cut['ch8']
    item('chapter', t0, Ee(36) + 0.7, n=8, total=11, title='ATTACKING THE SAFETY', sub='Numbers · width · finish')
    cut['c8b'] = r3(S(38) - 0.2)
    t1 = cut['c8b']
    g0 = Ee(36) + 0.4
    g32 = W(37, 'three')
    # V4 (owner review 20 Dec, item 1): the five stays near the rim (low post) and gets the pass when the safety commits;
    # number one attacks to the arc, number two keeps the width (no cut). play marks: attack 5.9, three_two 7.63,
    # pass inside (two_one) 8.89, catch 9.5, layup 11.29
    mk8 = M['c8-safety']
    clip('08-numbers', t0, t1, 'c8-safety', [(g0, 3.4), (W(37, 'Beat') + 0.3, 5.0), (g32, 5.9), (t1, 6.6)], [key(t0, C_MID), key(g32 - 0.3, C_FRONT), key(t1, C_FRONT)],
         passes('c8-safety', 3, 6, t0, t1) + [band(['O1', 'O2', 'O5'], g32 - 0.1, t1, GOLD, 0.16), band(['X4', 'X5'], g32 - 0.1, t1, WHITE, 0.2),
                                              ring('X5', W(37, 'safety') - 0.2, t1, WHITE, 1.05, True)],
         [pin('O1', '3 v 2', g32, W(37, 'two', 1) - 0.1, 'gold'), pin('O5', 'NEAR THE RIM', W(37, 'two', 1), t1, 'gold')], maxv=1.05)
    t0 = cut['c8b']
    cut['c8c'] = r3(S(39) - 0.2)
    t1 = cut['c8c']
    f5 = W(38, 'five', 1)
    clip('08-finish', t0, t1, 'c8-safety', [(t0, 6.6), (W(38, 'rim'), 7.45), (W(38, 'Attack'), 7.65), (W(38, 'commits') + 0.2, 8.45),
                                            (W(38, 'pass') + 0.2, mk8['two_one'] + 0.05), (f5 + 0.2, mk8['two_one_c']), (W(38, 'score') + 0.3, mk8['layup'] + 0.3), (t1, DUR['c8-safety'])],
         [key(t0, C_FRONT), key(t1, push(C_FRONT, 0.95), 'linear')],
         passes('c8-safety', 6, 11, t0, t1, GOLD) + [ftext('WIDTH', 5.8, 8.0, S(38), W(38, 'Attack'), 0.6, GOLD), ftext('WIDTH', -5.8, 8.0, S(38), W(38, 'Attack'), 0.6, GOLD),
                                                     ring('O5', W(38, 'five') - 0.1, t1, GOLD, 1.0, True),
                                                     ring('X5', W(38, 'safety') - 0.2, W(38, 'pass') + 0.4, RED, 1.0, True)],
         [pin('O5', 'FIVE NEAR THE RIM', W(38, 'five') - 0.1, W(38, 'safety') - 0.1, 'gold'), pin('X5', 'COMMITS TO THE BALL', W(38, 'safety'), W(38, 'pass') + 0.3, 'red'),
          pin('O5', 'PASS INSIDE · FINISH', W(38, 'pass') + 0.4, t1, 'gold')])
    item('caption', S(38), W(38, 'Attack') - 0.1, text='KEEP YOUR WIDTH · FIVE NEAR THE RIM')
    item('caption', W(38, 'Attack'), W(38, 'If') - 0.1, text='SAFETY COMMITS → PASS INSIDE TO THE FIVE')
    item('caption', W(38, 'If'), t1, text='IF HE STAYS HOME, SCORE')
    t0 = cut['c8c']
    cut['ch9'] = r3(S(40) - 0.6)
    t1 = cut['ch9']
    clip('08-halfcourt', t0, t1, 'p3', [(t0, 5.0), (t1, DUR['p3'])], [key(t0, C_FRONT), key(t1, push(C_FRONT, 0.95), 'linear')],
         [space(0.0, 3.0, W(39, 'No') - 0.1, t1, 1.6, color=WHITE), band(DEF, W(39, 'Run') - 0.2, t1, WHITE, 0.14)],
         [pin('O1', 'SET THE OFFENSE', W(39, 'Run'), t1, 'gold')])
    item('caption', S(39), W(39, 'Breaking') - 0.1, text='NO CLEAR ADVANTAGE? RUN YOUR HALF-COURT OFFENSE', tone='white')
    item('caption', W(39, 'Breaking'), t1, text='BREAKING THE PRESS IS NO REASON TO RUSH A SHOT')

    # =========================================================================================== CH9 TIME AND ORGANIZATION
    t0 = cut['ch9']
    item('chapter', t0, Ee(40) + 0.7, n=9, total=11, title='TIME AND ORGANIZATION', sub='FIBA Official Basketball Rules 2026')
    cut['c9b'] = r3(S(42) - 0.2)
    t1 = cut['c9b']
    g0 = Ee(40) + 0.4
    clip('09-eight', t0, t1, 'p1', [(g0, 0.6), (W(41, 'touch') + 0.3, 1.76), (t1, 7.6)], [key(t0, C_FULL_L), key(t1, C_FULL_L)],
         passes('p1', 0, 7, t0, t1) + [ftext('8 S', 0.0, 15.4, W(41, 'Eight'), t1, 0.8, GOLD), ring('O1', W(41, 'touch') - 0.2, W(41, 'touch') + 1.2, GOLD, 1.1, True)],
         [pin('O1', 'THE COUNT STARTS', W(41, 'touch'), W(41, 'shot') - 0.1, 'gold')], maxv=1.0)
    item('point', t0 + 0.3, t1 + 0.15, side='left', heading='The clock', items=[
        {'text': 'Throw-in: 5 seconds (Art. 17)', 'at': r3(t0 + 0.6), 'tone': 'white'},
        {'text': '8 seconds to the frontcourt (Art. 28)', 'at': r3(W(41, 'Eight') - 0.05)},
        {'text': 'Counted from the touch of the inbound', 'at': r3(W(41, 'touch') - 0.05)},
        {'text': 'Shot clock keeps running (Art. 29)', 'at': r3(W(41, 'shot') - 0.05)}])
    t0 = cut['c9b']
    cut['c9c'] = r3(S(43) - 0.2)
    t1 = cut['c9c']
    gA = W(42, 'And')
    clip('09-back', t0, gA - 0.15, 'c5-reverse', [(t0, 5.0), (gA - 0.15, 9.0)], [key(t0, C_BACK), key(gA - 0.15, C_MID)],
         passes('c5-reverse', 3, 9, t0, gA, GOLD), [pin('O4', 'BACKWARD...', W(42, 'backward') - 0.1, W(42, 'better') - 0.1, 'white'),
                                                     pin('O5', '...BUYS A BETTER FORWARD PASS', W(42, 'better'), gA - 0.15, 'gold')], maxv=1.12)
    clip('09-line', gA - 0.15, t1, 'p1', [(gA - 0.15, 8.9), (t1, 9.6)], hold(C_MID, gA - 0.15, t1, 0.95),
         [ftext('HALF LINE · NO WAY BACK', 0.0, 14.0, gA, t1, 0.7, RED), ring('O1', gA, t1, GOLD, 1.0)], maxv=0.4)
    item('caption', gA, t1, text='FRONTCOURT: NO RETURN TO THE BACKCOURT', tone='red', sub='FIBA Art. 30')
    t0 = cut['c9c']
    cut['ch10'] = r3(S(44) - 0.6)
    t1 = cut['ch10']
    clip('09-composed', t0, t1, 'p3', [(t0, 6.2), (t1, DUR['p3'])], [key(t0, C_FRONT), key(t1, push(C_FRONT, 0.95), 'linear')], [], [], maxv=1.0)
    item('caption', S(43), t1, text='STAY COMPOSED · ENTER YOUR OFFENSE WITH TIME ON THE CLOCK')

    # =========================================================================================== CH10 MISTAKES
    t0 = cut['ch10']
    item('chapter', t0, Ee(44) + 0.6, n=10, total=11, title='COMMON MISTAKES', sub='Incorrect → correct')
    # V4 (owner review 20 Dec): mistake #1 belongs to number FOUR (the five opening wide is a valid option, marked as such);
    # the old mistake #5 (hiding behind a defender: the first step of a move taught as correct in ch.4) is REMOVED.
    MI = [(45, 'Step', 'c10-outside', 1.6, 'NUMBER 4 STAYS OUTSIDE THE PRESS', ['O4'], 'c6-outlet', 4.6, 'STEP IN BEHIND THE BALL', ['O4'], C_FULL),
          (46, 'Fill', 'c2-behind', 1.6, 'EMPTY GAP BETWEEN THE LINES', ['O3'], 'c4-gap', 2.4, 'FILL IT', ['O3'], C_BACK),
          (47, 'Pass', 'c6-dribble', 2.0, 'DRIBBLING DOWN THE SIDELINE', ['O1'], 'c6-early', 2.5, 'PASS EARLY', ['O1'], C_TIGHT),
          (48, 'Look', 'c1-shape', 2.6, 'CATCHING WITHOUT A NEXT PASS', ['O1'], 'c3-reverse', 2.2, 'LOOK FIRST', ['O1'], C_TIGHT),
          (50, 'Spread', 'c10-crowd', 1.6, 'TWO PLAYERS IN ONE SPACE', ['O2', 'O3'], 'c2-align', 2.0, 'SPREAD OUT', ['O2', 'O3'], C_BACK),
          (51, 'Reverse', 'c10-force', 1.8, 'FORCING THE MIDDLE', ['O1'], 'c5-reverse', 3.3, 'REVERSE IT', ['O4'], C_TIGHT),
          (52, 'Stretch', 'c10-nodeep', 1.7, 'NOBODY DEEP', ['O5'], 'c2-align', 2.0, 'STRETCH THE SAFETY', ['O5'], C_FULL),
          (53, 'Pass', 'c5-passive', 7.6, 'LAZY REVERSAL', ['O4'], 'c5-reverse', 7.6, 'PASS WITH PURPOSE', ['O2'], C_BACK),
          (54, 'Take', 'c10-rush', 6.2, 'A RUSHED SHOT', ['O3'], 'p3', 6.4, 'TAKE THE GOOD ONE', ['O1'], C_FRONT)]
    for i, (k, cw, bad, pb, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch10'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(MI[i + 1][0]) - 0.2) if i + 1 < len(MI) else r3(S(55) - 0.6)
        gc = r3(W(k, cw) - 0.15)
        m1 = [pin('O4', 'OUTSIDE · NO OUTLET', W(45, 'outside') - 0.1, gc, 'red'),
              pin('O5', 'VALID · PULLS THE SAFETY', W(45, 'press') + 0.2, gc, 'gold')] if k == 45 else []
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, pb - 0.6), (max(a + 0.1, S(k) - 0.1), pb), (gc, DUR[bad])], [key(a, cm), key(gc, cm)],
             passes(bad, pb - 1, 99, a, gc, RED) + [ring(p, S(k), gc, RED, 1.05) for p in rb], m1, maxv=1.12)
        clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, DUR[good])], [key(gc, cm), key(b, cm)],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH11 THREE POSSESSIONS
    t0 = cut['ch11'] = r3(S(55) - 0.6)
    item('chapter', t0, Ee(55) + 0.6, n=11, total=11, title='THREE POSSESSIONS', sub='Game speed · then the replay')
    # possession 1: game speed under the title + pause, replay under line 57
    P = [(56, 57, 'p1', 'POSSESSION 1', 'Reverse and find the gap', 1.2, 15.6, 'back', 'ahead_c'),
         (58, 59, 'p2', 'POSSESSION 2', 'Beat the trap', 1.2, 13.3, 'sideline', 'set'),
         (60, 61, 'p3', 'POSSESSION 3', 'Broken, but no advantage', 1.2, 11.0, 'catch', 'halfcourt')]
    for i, (kt, kd, play, nm, sub, gs0, gs1, r0, r1) in enumerate(P):
        a = cut['ch11'] + 0.0 if i == 0 else r3(S(kt) - 0.3)
        gend = r3(S(kd) + (1.6 if i == 0 else 0.4))        # game speed runs until the replay starts
        b = r3(S(kd + 1) - 0.3) if kd < 61 else r3(S(62) - 0.3)
        st = max(a, S(kt) - 0.3)
        if i == 0:   # chapter card over the formation
            clip('11-p1-set', a, st, play, [(a, 0.0), (st, 0.3)], [key(a, C_FULL), key(st, C_FULL)], lines_ov(a, st, 0.14))
        spd = (gs1 - gs0) / (gend - st)
        assert spd <= 1.12, (play, spd)
        mk = M[play]
        g_of = lambda pt: st + (pt - gs0) / spd           # follow camera keyed to the play's own marks
        FOLLOW = {'p1': [(1.2, C_BACK), (6.9, C_BACK), (9.0, C_MID), (11.4, C_FRONT)],
                  'p2': [(1.2, C_BACK), (4.2, C_BACK), (6.6, C_MID), (9.4, C_FRONT)],
                  'p3': [(1.2, C_BACK), (4.0, C_BACK), (6.6, C_MID), (8.6, C_FRONT)]}[play]
        clip(f'11-{play}-live', st, gend, play, [(st, gs0), (gend, gs1)], [key(g_of(pt), c) for pt, c in FOLLOW] + [key(gend, FOLLOW[-1][1])],
             [], [], maxv=1.12)
        item('badge', st, gend, text='GAME SPEED')
        item('name', S(kt) - 0.2, Ee(kt) + 1.6, kicker='THREE POSSESSIONS', text=nm, sub=sub)
        ra, rb_ = mk[r0] - 0.2, mk[r1] + 0.3
        ov = passes(play, ra, rb_, gend, b, GOLD) + lines_ov(gend, b, 0.12)
        pins = []
        if play == 'p1':
            gx, gy = mid('p1', 'X1', 'X2', mk['gap'])
            ov += [space(gx, gy, gend, b, 1.0, 1.7), route('O3', mk['across'], mk['gap_c'], gend, b, GOLD)]
            pins += [pin('O4', 'BACK', gend + 0.2, W(57, 'across') + 0.4, 'gold'), pin('O3', 'BETWEEN THE LINES', W(57, 'flashes') - 0.2, W(57, 'Three') - 0.1, 'gold'),
                     pin('O2', '3 v 2', W(57, 'Three'), W(57, 'safety') - 0.1, 'gold'), pin('X5', 'STEPS UP', W(57, 'safety'), W(57, 'five') - 0.1, 'red'),
                     pin('O5', 'FIVE FINISHES AT THE RIM', W(57, 'five'), b, 'gold')]
            ov += [ring('O5', W(57, 'Three'), b, GOLD, 1.0, True)]
            g = r3(W(57, 'turns') + 0.2)       # replay = two segments: the break, then the finish
            # V4 (owner review 20 Dec, item 5): the five stays near the rim and gets the pass; number two does not cut
            segs = [(gend, g, [(gend, 3.9), (g, 7.6)], [key(gend, C_BACK), key(g, C_MID, 'linear')]),
                    (g, b, [(g, 8.6), (W(57, 'Three'), mk['attack'] + 0.4), (W(57, 'safety'), mk['three_two'] + 0.2), (W(57, 'five'), mk['two_one_c']), (b, DUR['p1'] - 0.3)],
                     [key(g, C_FRONT), key(b, push(C_FRONT, 0.95), 'linear')])]
        elif play == 'p2':
            ov += [trap_area('p2', 3.1, gend, W(59, 'Pass')), ring('X3', gend, W(59, 'Pass'), RED, 1.0, True), route('O5', 2.0, mk['early_c'], W(59, 'Pass') - 0.2, b, GOLD)]
            # V7 (owner 28 Dec): no 2 v 1. Press broken, the defense is back: keep the ball, slow down, organize a 5 v 5
            ov += [band(DEF, W(59, 'back') - 0.2, b, WHITE, 0.16)]
            pins += [pin('X3', 'STEPS UP', gend + 0.1, W(59, 'Pass') - 0.1, 'red'), pin('O5', 'BEHIND HIM', W(59, 'behind'), W(59, 'Once') - 0.1, 'gold'),
                     pin('O2', 'PRESS BROKEN', W(59, 'Once'), W(59, 'If') - 0.1, 'gold'), pin('X5', 'DEFENSE BACK', W(59, 'If'), W(59, 'slow') - 0.1, 'white'),
                     pin('O2', 'SLOW IT DOWN', W(59, 'slow'), W(59, 'organize') - 0.1, 'gold'), pin('O2', 'ORGANIZE · 5 v 5', W(59, 'organize'), b, 'gold')]
            g = r3(W(59, 'Once') - 0.2)
            segs = [(gend, g, [(gend, 2.0), (W(59, 'Pass') + 0.1, 3.2), (g, 5.4)], [key(gend, C_TIGHT), key(g, C_MID, 'linear')]),
                    (g, b, [(g, 5.4), (b, 13.4)], [key(g, C_MID), key(W(59, 'If'), C_FRONT), key(b, push(C_FRONT, 0.95), 'linear')])]
        else:
            ov += [space(0.0, 3.0, W(61, 'defense') - 0.1, b, 1.6, color=WHITE), band(DEF, W(61, 'back') - 0.2, b, WHITE, 0.16)]
            pins += [pin('O3', 'PRESS BEATEN', gend + 0.1, W(61, 'defense') - 0.1, 'gold'), pin('X5', 'BACK IN THE PAINT', W(61, 'defense'), W(61, 'No') - 0.1, 'white'),
                     pin('O1', 'NO RUSH · SET UP', W(61, 'No'), b, 'gold')]
            segs = [(gend, b, [(gend, 4.6), (b, 11.2)],
                     [key(gend, C_BACK), key(W(61, 'press') + 0.5, C_MID), key(W(61, 'defense'), C_FRONT), key(b, C_FRONT)])]
        for j, (sa, sb, anchors, cams) in enumerate(segs):
            clip(f'11-{play}-replay{j + 1}', sa, sb, play, anchors, cams, ov, pins, maxv=1.12)
        item('badge', gend, b, text='TACTICAL REPLAY')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary'] = r3(S(62) - 0.3)
    cut['outro'] = r3(W(64, 'E2A') - 0.4)
    t1 = r3(S(64) - 0.2)
    clip('12-summary', t0, t1, 'p1', [(t0, 4.0), (t1, 12.0)], [key(t0, C_SUM), key(t1, push(C_SUM, 0.97), 'linear')], lines_ov(t0, t1, 0.12), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.3, heading='THE SEVEN PRINCIPLES', items=[
        {'text': 'STRETCH THE FORMATION', 'at': r3(W(63, 'Stretch') - 0.1)}, {'text': 'OCCUPY THE GAPS', 'at': r3(W(63, 'Occupy') - 0.1)},
        {'text': 'KEEP SEVERAL PASSING OPTIONS', 'at': r3(W(63, 'Keep') - 0.1)}, {'text': 'ANTICIPATE THE TRAP', 'at': r3(W(63, 'Anticipate') - 0.1)},
        {'text': 'MAKE THE SECOND LINE CHOOSE', 'at': r3(W(63, 'Make') - 0.1)}, {'text': 'RECOGNIZE THE NUMBERS', 'at': r3(W(63, 'Recognize') - 0.1)},
        {'text': 'STAY ORGANIZED', 'at': r3(W(63, 'Stay') - 0.1)}])
    t0 = t1
    t1 = cut['outro']
    clip('12-read', t0, t1, 'c4-gap', [(t0, 3.0), (t1, 4.39)], [key(t0, C_BACK), key(t1, push(C_BACK, 0.95), 'linear')],
         lines_ov(t0, t1, 0.18) + [space(*pos('c4-gap', 'O3', 4.0), W(64, 'gaps') - 0.2, t1, 1.0, 1.8)], maxv=0.6)
    item('caption', S(64), t1 + 0.2, text='READ THE TWO LINES · PLAY IN THE GAPS')
    clip('13-end', t1, END, 'p1', [(t1, 15.6), (END, 15.6001)], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch1'], cut['ch2'], cut['ch3'], cut['ch4'], cut['ch5'], cut['ch6'], cut['ch7'], cut['ch8'], cut['ch9'], cut['ch10'], cut['ch11']]
    cards = {1: 1, 2: 6, 3: 10, 4: 15, 5: 19, 6: 24, 7: 30, 8: 36, 9: 40, 10: 44, 11: 55}
    nxt = chs[1:] + [cut['summary']]
    for n in range(1, 12):
        item('tag', Ee(cards[n]) + 0.4, nxt[n - 1] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch11'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 2-2-1 PRESS'})
    item('bug', g_two + 0.4, cut['outro'])
    item('progress', g_two, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec): reading time. A caption / point needs words / 3.3 + 0.6 s on screen; when it is shorter, its 'to'
    # is extended up to the next item of the same type (the 'from' is a voice anchor and never moves).
    def nwords(it):
        if it['type'] == 'caption':
            return len((it['text'] + ' ' + it.get('sub', '')).split())
        return len(it.get('heading', '').split()) + sum(len(x['text'].replace('→', ' ').split()) for x in it['items'])
    READ_SHORT = []
    for typ in ('caption', 'point'):
        its = sorted([it for it in learn if it['type'] == typ], key=lambda it: it['from'])
        for k, it in enumerate(its):
            need = nwords(it) / 3.3 + 0.6
            if it['to'] - it['from'] >= need:
                continue
            lim = its[k + 1]['from'] - 0.05 if k + 1 < len(its) else END
            it['to'] = r3(max(it['to'], min(it['from'] + need, lim)))
            if it['to'] - it['from'] < need - 1e-3:
                READ_SHORT.append((typ, it['from'], round(it['to'] - it['from'], 2), round(need, 2), it.get('text') or it.get('heading')))
    ep = {'id': 'e2al-011-breaking-221-press', 'title': 'E2A LEARN 011 - Breaking a 2-2-1 Full-Court Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 12)] + \
               [{'n': 12, 'title': 'The seven principles', 'start': r3(cut['summary'])}]
    meta = {'read_short': READ_SHORT, 'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'BACK': C_BACK, 'TIGHT': C_TIGHT, 'MID': C_MID, 'FRONT': C_FRONT, 'SUM': C_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al011.fit.words.json'))
    ap.add_argument('--voice', default='e2al011/voice.wav')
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
