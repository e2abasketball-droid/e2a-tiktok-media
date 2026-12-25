#!/usr/bin/env python3
"""E2A LEARN 036 - Breaking Half-Court Traps (E2AL-036). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D on the FIBA court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Offence / breaking the press. The defenders run the half-court trap rules of learn/lib/hctrap.py (sideline near half
court, wing, deep corner, after a ball screen; rotation = interceptor / middle / goalie) and, in chapter 8, the E2AL-035
1-3-1 half-court trap rules unchanged (learn/lib/trap131.py). Plays: plays.py (26 plays, all validators green).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al036.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 9: MISTAKE #N, then CORRECT EXECUTION, split on the pause between the
error and its fix (#6 and #7 have no spoken fix: mistake only). Chapter 10: three possessions, each at game speed (the
line plays over the live run), then a tactical replay.

  python3 learn/episodes/E2AL-036/_gen-e2al036.py --voice e2al036/mix.final.wav --out /tmp/e2al36/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al36-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding half-court traps', 'Recognizing the trap', 'Maintaining a live dribble', 'Ball protection and pivoting',
            'Creating support triangles', 'Passing out of a trap', 'Exploiting the 4-on-3', 'Breaking a 1-3-1 half-court trap',
            'Common mistakes', 'Complete game situations']
CH_LINE = [1, 7, 11, 16, 21, 25, 30, 35, 40, 49]
NCH = len(CHAPTERS)
SL = 7.5                                   # right sideline (coach sx), the trap side
CL = 14.0                                  # centre line (part of the backcourt, FIBA Art. 30)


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


# ------------------------------------------------------------------------------------------------------------ cameras
# side camera (fc_cam yaw 90): the centre line / backcourt is screen-left, the attacked basket (y=0) screen-right.
def panel(c, frac=0.31, k=1.1):
    """same shot with room for the point panel on the right (court slid to the left of the frame)"""
    d = c['dist'] * k
    w = 2 * d * math.tan(math.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] - 0.5 * frac * w)
    return {**c, 'dist': r3(d), 'target': tg}


C_HALF = fc_cam((-7.6, 7.6, -0.3, 15.6))                           # the whole frontcourt + the centre line
C_TOP = fc_cam((-1.0, 7.6, 5.6, 16.0), pitch=50)                   # sideline trap near half court (right)
C_SIDE = fc_cam((-2.6, 7.6, 3.2, 15.4), pitch=50)                  # the trap + its support (middle, ahead, safety)
C_CORNER = fc_cam((-0.5, 7.6, -0.3, 9.6), pitch=50)                # wing / deep corner
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 11.6), pitch=57)                # the 4-on-3 attack, the finish
C_WING = fc_cam((-6.0, 7.6, -0.3, 11.0), pitch=57)                 # 1-3-1 wing trap and its diagonals
C_HALF_P, C_SIDE_P = panel(C_HALF), panel(C_SIDE)
C_INTRO = {**C_HALF, 'yaw': 64, 'pitch': 40, 'dist': r3(C_HALF['dist'] * 0.92)}
C_OUT = {**C_HALF, 'yaw': 112, 'pitch': 46}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.95):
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
band = lambda ids, fr, to, color=WHITE, op=0.2: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.7, color=WHITE, yaw=90: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': yaw, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
lane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': (E(*b) if isinstance(b, tuple) else b), 'color': color, 'w': 1.4, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
fline = lambda a, b, fr, to, color=RED, draw=0.5: {'type': 'floorLine', 'a': E(*a), 'b': E(*b), 'color': color, 'draw': draw, 'from': fr, 'to': to}
SIDELINE = lambda fr, to, color=RED, y0=0.0, y1=CL: fline((SL, y0), (SL, y1), fr, to, color)
CENTER = lambda fr, to, color=RED: fline((-SL, CL), (SL, CL), fr, to, color)
BASELINE = lambda fr, to, color=RED, x0=0.0: fline((x0, 0.0), (SL, 0.0), fr, to, color)


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi)"""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def trap_area(play, t, fr, to, d1, d2, ball='O1', r=1.35):
    bx, by = pos(play, ball, t)
    a, b = pos(play, d1, t), pos(play, d2, t)
    return space((bx * 2 + a[0] + b[0]) / 4, (by * 2 + a[1] + b[1]) / 4, fr, to, r, color=RED)


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']

    def Ee(k):   # real end of a line (clamp the last word across an inserted pause)
        w = L[k][-1]
        return min(w['end'], w['start'] + 0.9)

    def W(k, word, n=0):    # n counts case-INSENSITIVE hits: 'The' n=0 can be a lowercase 'the' (V2 fixed 6/9/23/29)
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(Ee(55) + 2.7)
    shots, learn, SPEEDS = [], [], {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0, mk=True):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Speed capped at maxv (<= 1.12): the play lags
        rather than speeds up; play time clamped to the play (freeze on the last frame)."""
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
        cams = cams or [key(t0, C_HALF), key(t1, C_HALF)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)            # cut 0.2 s before a line

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    mh, mw, mc, mp = M['c1-half'], M['c1-wing'], M['c1-corner'], M['c1-pnr']

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    m2s = M['g2-sideline']
    clip('00-intro', t0, g0 - 0.2, 'g2-sideline', [(t0, 0.0), (g0 - 0.2, 1.6)], [key(0, C_INTRO), key(g0 - 0.2, C_HALF)], [], [], maxv=0.9)
    clip('00-trap', g0 - 0.2, t1, 'g2-sideline', [(g0 - 0.2, 1.6), (W(0, 'Two'), m2s['trap'] - 0.3), (W(0, 'See'), m2s['trap'] + 1.0),
                                                   (W(0, 'make'), m2s['out']), (t1, m2s['reverse_c'] + 0.2)],
         [key(g0 - 0.2, C_HALF), key(W(0, 'Two') - 0.3, C_TOP), key(W(0, 'make') - 0.2, C_TOP), key(t1, C_HALF)],
         [trap_area('g2-sideline', m2s['trap'] + 0.4, W(0, 'Two') + 0.2, W(0, 'make'), 'X1', 'X2'), SIDELINE(W(0, 'sideline'), W(0, 'make')),
          ring('X1', W(0, 'Two'), W(0, 'one'), RED, 1.0), ring('X2', W(0, 'Two') + 0.1, W(0, 'one'), RED, 1.0)] +
         passes('g2-sideline', 4, 9, W(0, 'make'), t1, GOLD),
         [pin('X2', 'TWO DEFENDERS', W(0, 'Two'), W(0, 'one') - 0.1, 'red'), pin('O1', 'ONE BALL', W(0, 'one'), W(0, 'sideline') - 0.1, 'white'),
          pin('O1', 'A SIDELINE', W(0, 'sideline'), W(0, 'See') - 0.1, 'red')], maxv=1.12)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING', 'HALF-COURT TRAPS'],
         sub='See it early. Stay calm. Make them pay.', code='E2AL-036')
    item('caption', W(0, 'See'), t1 + 0.2, text='SEE IT EARLY · STAY CALM · MAKE THEM PAY')

    # =========================================================================================== CH1 UNDERSTANDING
    t0 = cut['ch1']
    chapter(1, t0, 'Where the floor is small')
    t1 = nxt(3)
    clip('01-cross', t0, t1, 'c1-half', [(t0, 0.0), (W(2, 'cross'), mh['cross'] - 0.2), (W(2, 'Then'), mh['trap'] - 0.6), (t1, mh['trap'] + 0.9)],
         [key(t0, C_HALF), key(W(2, 'Then'), C_TOP), key(t1, C_TOP)],
         [CENTER(W(2, 'cross') - 0.2, W(2, 'Then'), GOLD), trap_area('c1-half', mh['trap'] + 0.4, W(2, 'trap'), t1, 'X1', 'X2')],
         [pin('O1', 'CROSSES HALF COURT', W(2, 'cross'), W(2, 'Then') - 0.1, 'gold'), pin('X2', 'THEN THE TRAP', W(2, 'trap'), t1, 'red')], maxv=1.0)
    # the four places: one shot each, the list on the panel
    t0 = t1
    a1, a2, a3, a4 = r3(W(3, 'The') - 0.15), r3(W(3, 'The', 1) - 0.15), r3(W(3, 'The', 2) - 0.15), r3(W(3, 'And') - 0.15)
    t1 = nxt(4)
    clip('01-sites', t0, a2, 'c1-half', [(t0, mh['trap'] - 1.2), (a2, mh['trap'] + 1.0)], hold(C_SIDE_P, t0, a2),
         [trap_area('c1-half', mh['trap'] + 0.4, a1, a2, 'X1', 'X2')], [pin('O1', 'SIDELINE · NEAR HALF COURT', a1 + 0.2, a2, 'red')], maxv=1.12)
    clip('01-wing', a2, a3, 'c1-wing', [(a2, mw['trap'] - 0.4), (a3, mw['trap'] + 0.6)], hold(panel(C_CORNER), a2, a3),
         [ring('X2', a2, a3, RED, 1.0), ring('X5', a2, a3, RED, 1.0)], [pin('X5', 'THE WING', a2 + 0.1, a3, 'red')], maxv=1.12)
    clip('01-corner', a3, a4, 'c1-corner', [(a3, mc['trap'] - 0.5), (a4, mc['trap'] + 0.7)], hold(panel(C_CORNER), a3, a4),
         [SIDELINE(a3, a4, RED, 0.0, 6.0), BASELINE(a3, a4, RED, 3.0)], [pin('X5', 'THE DEEP CORNER', a3 + 0.1, a4, 'red')], maxv=1.12)
    clip('01-pnr', a4, t1, 'c1-pnr', [(a4, mp['use screen'] - 0.3), (W(3, 'both'), mp['trap'] - 0.6), (t1, mp['trap'] + 1.0)], hold(C_SIDE_P, a4, t1),
         [ring('O4', a4, W(3, 'both'), GOLD, 1.0), ring('X1', W(3, 'both'), t1, RED, 1.0), ring('X4', W(3, 'both'), t1, RED, 1.0)],
         [pin('O4', 'BALL SCREEN', a4 + 0.2, W(3, 'both') - 0.1, 'gold'), pin('X4', 'BOTH JUMP THE BALL', W(3, 'both'), t1, 'red')], maxv=1.0)
    item('point', a1, t1 + 0.2, heading='Four trap spots', items=[
        {'text': 'Sideline near half court', 'at': r3(W(3, 'sideline') - 0.1)}, {'text': 'The wing', 'at': r3(W(3, 'wing') - 0.1)},
        {'text': 'The deep corner', 'at': r3(W(3, 'deep') - 0.1)}, {'text': 'After a ball screen', 'at': r3(W(3, 'after') - 0.1)}])
    t0, t1 = t1, nxt(5)
    clip('01-lines', t0, t1, 'c1-corner', [(t0, mc['trap'] - 1.2), (W(4, 'Touch'), mc['trap'] + 0.4), (t1, DUR['c1-corner'] - 0.1)], hold(C_CORNER, t0, t1),
         [SIDELINE(W(4, 'sideline'), t1, RED, 0.0, 8.0), BASELINE(W(4, 'baseline'), t1, RED, 1.0),
          ftext('OUT OF BOUNDS', SL + 0.9, 4.0, W(4, 'out'), t1, 0.5, RED)],
         [pin('O2', 'LINE + BALL = TURNOVER', W(4, 'Touch'), t1, 'red')], maxv=1.0)
    item('caption', W(4, 'Touch'), t1 + 0.1, text='THE LINES ARE OUT OF BOUNDS', sub='FIBA Art. 23')
    t0, t1 = t1, nxt(6)
    m7 = M['m7-center']
    gst = r3(W(5, 'Step') - 0.15)
    clip('01-center', t0, gst, 'c1-half', [(t0, mh['cross'] + 0.4), (gst, mh['trap'] - 0.3)], [key(t0, C_HALF), key(W(5, 'center'), C_TOP), key(gst, C_TOP)],
         [CENTER(W(5, 'center'), gst), ftext('BACKCOURT', 0.0, CL + 1.4, W(5, 'backcourt') - 0.2, gst, 0.6, RED),
          ftext('FRONTCOURT', 0.0, CL - 1.6, W(5, 'frontcourt'), gst, 0.6, GOLD)],
         [pin('O1', 'FRONTCOURT CONTROL', W(5, 'controls'), W(5, 'center') - 0.1, 'gold')], maxv=1.0)
    clip('01-violation', gst, t1, 'm7-center', [(gst, m7['back'] - 0.4), (W(5, 'violation'), m7['violation']), (t1, m7['violation'] + 0.6)], hold(C_TOP, gst, t1),
         [CENTER(gst, t1), ring('O1', W(5, 'violation') - 0.2, t1, RED, 1.05)], [pin('O1', 'VIOLATION', W(5, 'violation'), t1, 'red')], maxv=1.0)
    item('caption', W(5, 'center'), t1 + 0.1, text='THE CENTER LINE BELONGS TO THE BACKCOURT', sub='FIBA Art. 30')
    t0, t1 = t1, chcut(2)
    clip('01-half', t0, t1, 'c1-half', [(t0, mh['trap'] - 1.0), (W(6, 'defense'), mh['trap'] + 0.3), (t1, DUR['c1-half'] - 0.2)],
         [key(t0, C_SIDE), key(t1, push(C_TOP, 0.98), 'linear')],
         [SIDELINE(W(6, 'lines'), t1), CENTER(W(6, 'lines') + 0.15, t1), space(4.2, 10.0, W(6, 'only'), W(6, 'The', 2), 2.2, color=GOLD),
          trap_area('c1-half', mh['trap'] + 0.4, W(6, 'defense'), t1, 'X1', 'X2')],
         [pin('O1', 'HALF THE FLOOR', W(6, 'only'), W(6, 'The', 2) - 0.1, 'gold'), pin('X1', 'LINES = EXTRA DEFENDERS', W(6, 'lines'), t1, 'red')], maxv=1.0)

    # =========================================================================================== CH2 RECOGNIZING
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Watch the second defender')
    m2 = M['c2-read']
    t1 = nxt(9)
    clip('02-visible', t0, t1, 'c2-read', [(t0, 0.0), (t1, m2['creep'] + 0.2)], [key(t0, C_HALF), key(t1, C_TOP)],
         [ring('X2', W(8, 'second') - 0.2, t1, RED, 1.05, True)], [pin('X2', 'THE SECOND DEFENDER', W(8, 'second'), t1, 'red')], maxv=0.6)
    t0, t1 = t1, nxt(10)
    clip('02-creep', t0, t1, 'c2-read', [(t0, m2['creep'] + 0.2), (W(9, 'His', 1), m2['read'] - 0.7), (W(9, 'You', 1), m2['read'] - 0.2), (t1, m2['early'] - 0.15)],
         hold(C_TOP, t0, t1), [route('X2', m2['creep'], m2['early'], S(9), t1, RED, True), ring('X2', t0, t1, RED, 1.05),
                               SIDELINE(W(9, 'sideline'), t1), space(*pos('c2-read', 'O1', m2['early']), W(9, 'Your'), t1, 1.6, color=RED)],
         [pin('X2', 'LEAVES HIS MAN', S(9), W(9, 'creeps') - 0.1, 'red'), pin('X2', 'CREEPS TO THE BALL', W(9, 'creeps'), W(9, 'His', 1) - 0.1, 'red'),
          pin('X2', 'PUSHES TO THE SIDELINE', W(9, 'His', 1), W(9, 'You', 1) - 0.1, 'red'), pin('X2', '"TRAP!"', W(9, 'You', 1), W(9, 'Your') - 0.1, 'red'),
          pin('O1', 'LESS SPACE', W(9, 'Your'), t1, 'white')], maxv=0.5)
    t0, t1 = t1, chcut(3)
    clip('02-early', t0, t1, 'c2-read', [(t0, m2['early'] - 0.15), (W(10, 'pass'), m2['early']), (W(10, 'A'), m2['attack']), (t1, DUR['c2-read'] - 0.1)],
         [key(t0, C_TOP), key(W(10, 'A'), C_SIDE), key(t1, C_SIDE)],
         passes('c2-read', 0, 9, t0, t1, GOLD) + [lane('O1', 'O2', S(10), W(10, 'pass') + 0.3)],
         [pin('O1', 'READ IT EARLY', S(10), W(10, 'pass') - 0.1, 'gold'), pin('O2', 'PASS BEFORE IT CLOSES', W(10, 'pass'), W(10, 'A') - 0.1, 'gold'),
          pin('O2', 'ATTACK', W(10, 'A'), t1, 'gold')], maxv=1.0)
    item('caption', W(10, 'A'), t1 + 0.1, text='A TRAP YOU AVOID IS EASIER THAN A TRAP YOU ESCAPE')

    # =========================================================================================== CH3 LIVE DRIBBLE
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Retreat · change direction · release')
    m3 = M['c3-retreat']
    t1 = nxt(13)
    clip('03-live', t0, t1, 'c3-retreat', [(t0, 0.4), (t1, m3['retreat'] - 0.5)], [key(t0, C_HALF), key(t1, C_TOP)],
         [ring('O1', S(12), t1, GOLD, 1.0, True)], [pin('O1', 'LIVE DRIBBLE = OPTIONS', S(12), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, nxt(14)
    clip('03-retreat', t0, t1, 'c3-retreat', [(t0, m3['retreat'] - 0.5), (W(13, 'two'), m3['retreat']), (W(13, 'Stay'), m3['change'] - 0.1), (t1, m3['change'] + 0.1)],
         hold(C_TOP, t0, t1), [route('O1', m3['retreat'], m3['change'], W(13, 'two'), t1, GOLD), trap_area('c3-retreat', m3['trap'], W(13, 'away'), W(13, 'Stay'), 'X1', 'X2'),
                               SIDELINE(W(13, 'inside'), t1, RED, 6.0, CL), CENTER(W(13, 'center'), t1)],
         [pin('O1', 'RETREAT DRIBBLE', W(13, 'two'), W(13, 'Stay') - 0.1, 'gold'), pin('O1', 'STAY OFF THE LINES', W(13, 'Stay'), t1, 'red')], maxv=0.7)
    t0, t1 = t1, nxt(15)
    clip('03-change', t0, t1, 'c3-retreat', [(t0, m3['change'] + 0.1), (W(14, 'Every'), m3['release'] - 0.4), (t1, m3['release'] - 0.05)], hold(C_TOP, t0, t1),
         [route('O1', m3['change'], m3['release'], t0, t1, GOLD), lane('O1', 'O2', W(14, 'opens'), t1)],
         [pin('O1', 'CHANGE DIRECTION', S(14), W(14, 'eyes') - 0.1, 'gold'), pin('O1', 'EYES UP', W(14, 'eyes'), W(14, 'Every') - 0.1, 'gold'),
          pin('O2', 'THE ANGLE OPENS', W(14, 'opens'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, chcut(4)
    clip('03-release', t0, t1, 'c3-retreat', [(t0, m3['release'] - 0.3), (W(15, 'release'), m3['release']), (t1, DUR['c3-retreat'] - 0.1)],
         [key(t0, C_TOP), key(t1, C_SIDE)], passes('c3-retreat', 0, 9, W(15, 'release') - 0.3, t1, GOLD) + [lane('O1', 'O2', W(15, 'When'), W(15, 'release'))],
         [pin('O1', 'NOT ALWAYS THE DRIBBLE', S(15), W(15, 'When') - 0.1, 'white'), pin('O2', 'RELEASE IT', W(15, 'release'), t1, 'gold')], maxv=0.9)

    # =========================================================================================== CH4 PROTECTION
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'FIBA Art. 25 · Art. 27')
    m4 = M['c4-pivot']
    st4 = m4['trap'] + 0.6
    t1 = nxt(18)
    clip('04-protect', t0, t1, 'c4-pivot', [(t0, m4['trap'] - 1.2), (W(17, 'protect'), st4), (t1, m4['pivot'] - 0.3)], [key(t0, C_SIDE), key(W(17, 'protect'), C_TOP), key(t1, C_TOP)],
         [trap_area('c4-pivot', st4, W(17, 'closes'), t1, 'X1', 'X2'), ring('O1', W(17, 'protect'), t1, GOLD, 1.0)],
         [pin('O1', 'PROTECT THE BALL', W(17, 'protect'), W(17, 'High') - 0.1, 'gold'), pin('O1', 'HIGH AND TIGHT', W(17, 'High'), W(17, 'or') - 0.1, 'gold'),
          pin('O1', 'OR LOW · AWAY FROM THE HANDS', W(17, 'or'), t1, 'gold')], maxv=0.5)
    t0, t1 = t1, nxt(19)
    clip('04-pivot', t0, t1, 'c4-pivot', [(t0, m4['pivot'] - 0.3), (W(18, 'Step'), m4['pivot']), (W(18, 'turn'), m4['pivot'] + 0.5), (t1, m4['fake'] - 0.2)],
         hold(C_TOP, t0, t1), [ring('O1', t0, t1, GOLD, 1.0)],
         [pin('O1', 'PIVOT FOOT DOWN', S(18), W(18, 'Step') - 0.1, 'gold'), pin('O1', 'STEP THROUGH · STEP BACK', W(18, 'Step'), W(18, 'turn') - 0.1, 'gold'),
          pin('O1', 'FACE THE COURT', W(18, 'turn'), W(18, 'Lift') - 0.1, 'gold'), pin('O1', 'PIVOT FOOT UP = TRAVEL', W(18, 'Lift'), t1, 'red')], maxv=0.4)
    item('caption', W(18, 'Lift'), t1 + 0.1, text='LIFT THE PIVOT FOOT BEFORE THE RELEASE: TRAVELING', sub='FIBA Art. 25', tone='red')
    t0, t1 = t1, nxt(20)
    clip('04-pass', t0, t1, 'c4-pivot', [(t0, m4['fake'] - 0.2), (W(19, 'Fake'), m4['fake']), (W(19, 'pass'), m4['out']), (W(19, 'Holding'), m4['out_c'] + 0.3),
                                         (t1, DUR['c4-pivot'] - 0.1)], [key(t0, C_TOP), key(W(19, 'pass'), C_SIDE), key(t1, C_SIDE)],
         passes('c4-pivot', 0, 9, W(19, 'pass') - 0.2, t1, GOLD) + [ring('O4', W(19, 'Find'), W(19, 'pass'), GOLD, 1.0, True)],
         [pin('O1', 'EYES UP', S(19), W(19, 'Find') - 0.1, 'gold'), pin('O4', 'THE OPEN TEAMMATE', W(19, 'Find'), W(19, 'Fake') - 0.1, 'gold'),
          pin('O1', 'FAKE · MOVE THE HANDS', W(19, 'Fake'), W(19, 'pass') - 0.1, 'gold')], maxv=0.9)
    item('caption', W(19, 'Holding'), t1 + 0.1, text='CLOSELY GUARDED: FIVE SECONDS TO PASS, SHOOT OR DRIBBLE', sub='FIBA Art. 27')
    t0, t1 = t1, chcut(5)
    mj = M['m3-jump']
    clip('04-jump', t0, t1, 'm3-jump', [(t0, mj['trap'] + 0.1), (W(20, 'no', 1), mj['steal'] - 0.4), (W(20, 'Jump'), mj['steal_c'] + 0.2), (t1, DUR['m3-jump'] - 0.1)],
         hold(C_TOP, t0, t1), passes('m3-jump', 0, 9, t0, t1, RED) + [ring('O1', W(20, 'no', 1), t1, RED, 1.05)],
         [pin('O1', 'NO PANIC PASSES', S(20), W(20, 'no', 1) - 0.1, 'red'), pin('X4', 'FORCED PASS · STOLEN', W(20, 'no', 1) + 0.6, t1, 'red')], maxv=0.9)
    item('caption', W(20, 'Jump'), t1 + 0.1, text='JUMP AND LAND WITH THE BALL: TRAVELING', sub='FIBA Art. 25', tone='red')

    # =========================================================================================== CH5 TRIANGLES
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Somebody is open')
    m5 = M['c5-triangle']
    t1 = nxt(23)
    clip('05-open', t0, t1, 'c5-triangle', [(t0, m5['trap'] - 1.4), (S(22), m5['trap'] - 0.6), (t1, m5['trap'] + 0.2)], hold(C_SIDE, t0, t1),
         [band(['X1', 'X2'], S(22), t1, RED, 0.2), space(-1.0, 7.5, W(22, 'somebody'), t1, 2.4, color=GOLD)],
         [pin('X2', 'TWO ON THE BALL', S(22) + 0.2, W(22, 'somebody') - 0.1, 'red'), pin('O4', 'SOMEBODY IS OPEN', W(22, 'somebody'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(24)
    ts = m5['trap'] + 0.2
    clip('05-triangle', t0, t1, 'c5-triangle', [(t0, ts), (W(23, 'One', 2), ts + 1.2), (W(23, 'The', 5), m5['triangle'] - 0.3), (t1, m5['triangle'] + 0.8)],
         hold(C_SIDE_P, t0, t1),
         [lane('O1', 'O4', W(23, 'middle'), t1), lane('O1', 'O2', W(23, 'ahead'), t1), lane('O1', 'O3', W(23, 'safety'), t1), ring('O5', W(23, 'weak'), t1, GOLD, 1.0, True)],
         [pin('O4', 'MIDDLE', W(23, 'flashes'), t1, 'gold'), pin('O2', 'AHEAD', W(23, 'ahead') - 0.1, t1, 'gold'),
          pin('O3', 'SAFETY · FRONTCOURT', W(23, 'safety') - 0.1, t1, 'gold'), pin('O5', 'WEAK SIDE', W(23, 'weak'), t1, 'gold')], maxv=0.55)
    item('point', S(23), t1 + 0.2, heading='The support triangle', items=[
        {'text': 'Middle flash', 'at': r3(W(23, 'flashes') - 0.1)}, {'text': 'Sideline, ahead of the ball', 'at': r3(W(23, 'sideline') - 0.1)},
        {'text': 'Safety behind, in the frontcourt', 'at': r3(W(23, 'safety') - 0.1)}, {'text': 'Weak side spaced', 'at': r3(W(23, 'weak') - 0.1), 'tone': 'white'}])
    t0, t1 = t1, chcut(6)
    gmv = r3(W(24, 'Moving') - 0.15)
    ms = M['c5-static']
    clip('05-static', t0, gmv, 'c5-static', [(t0, ms['trap'] + 0.6), (gmv, ms['trap'] + 2.6)], hold(C_SIDE, t0, gmv),
         [ring(p, t0 + 0.2, gmv, RED, 1.0) for p in ['O2', 'O3', 'O4', 'O5']], [pin('X3', '3 DEFENDERS GUARD 4', W(24, 'three'), gmv, 'red')], maxv=1.0)
    clip('05-moving', gmv, t1, 'c5-triangle', [(gmv, ts + 0.4), (t1, m5['triangle'] + 1.0)], hold(C_SIDE, gmv, t1),
         [lane('O1', 'O4', gmv + 0.2, t1), lane('O1', 'O2', gmv + 0.3, t1), lane('O1', 'O3', gmv + 0.4, t1)],
         [pin('O4', 'THE TRAP IS A GAMBLE', W(24, 'trap'), t1, 'gold')], maxv=1.0)
    item('caption', S(24) + 0.2, gmv, text='STATIC TEAMMATES', tone='red')
    item('caption', gmv + 0.1, t1 + 0.1, text='MOVING TEAMMATES')

    # =========================================================================================== CH6 PASSING OUT
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'The defense decides the pass')
    m6 = M['c6-middle']
    t1 = nxt(27)
    clip('06-middle', t0, t1, 'c6-middle', [(t0, m6['trap'] - 1.5), (W(26, 'If'), m6['trap'] - 0.4), (W(26, 'pass', 1), m6['out']), (t1, DUR['c6-middle'] - 0.1)],
         hold(C_SIDE, t0, t1), passes('c6-middle', 0, 9, W(26, 'pass', 1) - 0.2, t1, GOLD) + [space(*pos('c6-middle', 'O1', m6['out']), W(26, 'gap'), W(26, 'pass', 1), 0.6, color=GOLD)],
         [pin('X2', 'GAP OPEN', W(26, 'gap'), W(26, 'pass', 1) - 0.1, 'white'), pin('O4', 'THROUGH THE MIDDLE', W(26, 'pass', 1), t1, 'gold')], maxv=0.9)
    item('caption', S(26), W(26, 'If') - 0.1, text='THE DEFENSE DECIDES THE PASS')
    t0, t1 = t1, nxt(28)
    m6s = M['c6-safety']
    clip('06-safety', t0, t1, 'c6-safety', [(t0, m6s['trap'] + 0.6), (W(27, 'use'), m6s['out'] - 0.3), (t1, m6s['out_c'] + 0.8)], hold(C_SIDE, t0, t1),
         passes('c6-safety', 0, 9, W(27, 'use') - 0.2, t1, GOLD) + [ring('X4', S(27), W(27, 'use'), WHITE, 1.0)],
         [pin('X4', 'MIDDLE CLOSED', S(27) + 0.2, W(27, 'use') - 0.1, 'white'), pin('O3', 'THE SAFETY', W(27, 'use'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, nxt(29)
    m6b = M['c6-beyond']
    clip('06-beyond', t0, t1, 'c6-beyond', [(t0, m6b['trap'] + 0.2), (W(28, 'pass'), m6b['out'] - 0.1), (W(28, 'Then'), m6b['rev1'] - 0.2), (t1, m6b['rev2_c'] + 0.3)],
         [key(t0, C_SIDE), key(W(28, 'Then'), C_HALF), key(t1, C_HALF)], passes('c6-beyond', 0, 99, W(28, 'pass') - 0.2, t1, GOLD),
         [pin('X4', 'LATE ROTATION', S(28) + 0.2, W(28, 'pass') - 0.1, 'white'), pin('O2', 'BEYOND THE TRAP', W(28, 'pass'), W(28, 'Then') - 0.1, 'gold'),
          pin('O5', 'REVERSE · WEAK SIDE', W(28, 'reverse'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, chcut(7)
    m6c = M['c6-cross']
    clip('06-cross', t0, t1, 'c6-cross', [(t0, m6c['trap'] + 0.3), (W(29, 'pass'), m6c['steal']), (W(29, 'The', 1), m6c['steal_c'] - 0.2), (t1, DUR['c6-cross'] - 0.1)],
         [key(t0, C_SIDE), key(t1, C_HALF)], passes('c6-cross', 0, 9, t0, t1, RED) + [ring('X3', W(29, 'The', 1) - 0.4, t1, RED, 1.05)],
         [pin('O1', 'LONG CROSS-COURT PASS', S(29), W(29, 'It') - 0.1, 'red'), pin('X3', 'THE INTERCEPTOR', W(29, 'The', 1), t1, 'red')], maxv=1.0)
    item('caption', S(29), t1 + 0.1, text='AVOID THE LONG CROSS-COURT PASS', tone='red')

    # =========================================================================================== CH7 4 ON 3
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Two defenders behind the ball')
    m7a = M['c7-attack']
    t1 = nxt(32)
    clip('07-left', t0, t1, 'c7-attack', [(t0, m7a['trap'] - 0.6), (W(31, 'leaves'), m7a['out']), (W(31, 'two'), m7a['out_c'] + 0.2), (t1, m7a['drive'] - 0.2)],
         [key(t0, C_SIDE), key(W(31, 'Four'), C_FRONT), key(t1, C_FRONT)],
         passes('c7-attack', 0, 4.5, W(31, 'leaves') - 0.2, t1, GOLD) + [band(['X1', 'X2'], W(31, 'two'), t1, RED, 0.18),
                                                                       band(['O4', 'O3', 'O5', 'O2'], W(31, 'Four'), t1, GOLD, 0.12)],
         [pin('X1', 'LEFT BEHIND', W(31, 'left') - 0.1, t1, 'red'), pin('O4', '4 v 3', W(31, 'Four'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(34)
    clip('07-attack', t0, t1, 'c7-attack', [(t0, m7a['drive'] - 0.2), (W(32, 'Catch'), m7a['drive'] - 0.1), (W(32, 'Drive'), m7a['drive'] + 0.4),
                                            (W(32, 'One'), m7a['kick_c'] + 0.1), (S(33), m7a['extra']), (t1, m7a['shot_in'] + 0.4)],
         hold(C_FRONT, t0, t1), passes('c7-attack', 5, 99, t0, t1, GOLD) + [ring('X5', W(32, 'Drive'), W(32, 'One'), WHITE, 1.0), ring('X3', W(32, 'help'), S(33) + 0.6, WHITE, 1.0)],
         [pin('O4', 'ATTACK RIGHT AWAY', S(32), W(32, 'Catch') - 0.1, 'gold'), pin('O4', 'CATCH · TURN TO THE RIM', W(32, 'Catch'), W(32, 'Drive') - 0.1, 'gold'),
          pin('O4', 'DRIVE AND KICK', W(32, 'Drive'), W(32, 'One') - 0.1, 'gold'), pin('O5', 'ONE MORE PASS', W(32, 'One'), S(33) - 0.1, 'gold'),
          pin('O3', 'WEAK SIDE: OPEN', S(33), t1, 'gold')], maxv=0.9)
    item('caption', W(33, 'The'), t1 + 0.1, text='THE LAST DEFENDER CANNOT GUARD TWO')
    t0, t1 = t1, chcut(8)
    m7r = M['c7-reset']
    clip('07-reset', t0, t1, 'c7-reset', [(t0, m7r['out']), (W(34, 'Reset'), m7r['swing']), (t1, DUR['c7-reset'] - 0.1)], [key(t0, C_SIDE), key(t1, C_HALF)],
         passes('c7-reset', 0, 99, t0, t1, GOLD) + [band(DEF, W(34, 'recovers'), W(34, 'Reset'), WHITE, 0.14)],
         [pin('X1', 'THE DEFENSE RECOVERS', W(34, 'recovers') - 0.1, W(34, 'Reset') - 0.1, 'white'), pin('O3', 'RESET · RUN THE OFFENSE', W(34, 'Reset'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH8 1-3-1
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'The 1-3-1 Half-Court Trap, from the offense')   # V2 SYS-11: cite by title
    m8 = M['c8-short']
    t1 = nxt(37)
    clip('08-131', t0, t1, 'c8-short', [(t0, 0.0), (W(36, 'traps'), m8['trap'] - 0.3), (t1, m8['middle'] - 0.15)], [key(t0, C_HALF), key(W(36, 'traps'), C_WING), key(t1, C_WING)],
         [band(['X2', 'X3', 'X4'], S(36) + 0.4, W(36, 'traps'), WHITE, 0.16), trap_area('c8-short', m8['trap'] + 0.5, W(36, 'traps') + 0.3, t1, 'X1', 'X4')],
         [pin('X1', 'THE CHASER', W(36, 'chaser'), t1, 'red'), pin('X4', 'THE WING DEFENDER', W(36, 'wing', 1), t1, 'red')], maxv=0.9)
    item('caption', S(36) + 0.2, W(36, 'traps') - 0.1, text='1-3-1 HALF-COURT TRAP', sub='The 1-3-1 Half-Court Trap')
    t0, t1 = t1, nxt(38)
    clip('08-spots', t0, t1, 'c8-short', [(t0, m8['middle'] - 0.15), (t1, m8['middle'] - 0.05)], hold(C_WING, t0, t1),
         [ring('O4', S(37), t1, GOLD, 1.05, True), ring('O5', W(37, 'short'), t1, GOLD, 1.0, True), ring('O3', W(37, 'opposite'), t1, GOLD, 1.0, True),
          lane('O1', 'O4', S(37) + 0.3, t1), lane('O4', 'O5', W(37, 'short') + 0.1, t1, WHITE), lane('O4', 'O3', W(37, 'opposite') + 0.1, t1, WHITE)],
         [pin('O4', 'MIDDLE · BEHIND THE CHASER', S(37) + 0.2, t1, 'gold'), pin('O5', 'SHORT CORNER', W(37, 'short'), t1, 'gold'),
          pin('O3', 'OPPOSITE SLOT', W(37, 'opposite'), t1, 'gold')], maxv=0.05)
    t0 = t1
    grv = r3(W(38, 'or') - 0.15)
    clip('08-short', t0, grv, 'c8-short', [(t0, m8['trap'] + 0.1), (W(38, 'Pass'), m8['middle'] - 0.1), (W(38, 'Now'), m8['middle_c'] + 0.4),
                                            (W(38, 'Hit'), m8['short'] - 0.1), (grv, m8['short_c'] + 0.4)],
         [key(t0, C_WING), key(grv, push(C_WING, 0.96), 'linear')], passes('c8-short', 0, 99, W(38, 'Pass') - 0.2, grv, GOLD) +
         [trap_area('c8-short', m8['trap'] + 0.5, t0, W(38, 'Pass') + 0.2, 'X1', 'X4'), ring('X5', W(38, 'baseline'), grv, WHITE, 1.05, True)],
         [pin('O4', 'MIDDLE · TURN', W(38, 'Pass'), W(38, 'Now') - 0.1, 'gold'), pin('X5', 'MUST CHOOSE', W(38, 'baseline'), W(38, 'Hit') - 0.1, 'white'),
          pin('O5', 'SHORT CORNER', W(38, 'Hit'), grv, 'gold')], maxv=1.0)
    t1 = nxt(39)
    m8r = M['c8-reverse']
    clip('08-reverse', grv, t1, 'c8-reverse', [(grv, m8r['middle_c'] + 0.3), (W(38, 'reverse'), m8r['reverse'] - 0.1), (t1, m8r['reverse_c'] + 0.3)],
         hold(C_WING, grv, t1), passes('c8-reverse', 3, 4.5, grv, t1, GOLD) + [ring('X5', grv, t1, WHITE, 1.0)],
         [pin('X5', 'STAYS HOME', grv + 0.1, W(38, 'reverse') - 0.1, 'white'), pin('O3', 'REVERSE · WEAK SIDE', W(38, 'reverse'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(9)
    clip('08-recover', t0, t1, 'c8-reverse', [(t0, m8r['reverse_c'] + 0.3), (W(39, 'No'), m8r['swing'] - 0.3), (t1, DUR['c8-reverse'] - 0.1)],
         [key(t0, C_WING), key(t1, C_HALF)], passes('c8-reverse', 5, 99, W(39, 'Swing') - 0.4, t1, GOLD) + [band(['X2', 'X3', 'X5'], S(39), W(39, 'Swing'), WHITE, 0.16)],
         [pin('X2', 'THE ZONE RECOVERS', S(39) + 0.2, W(39, 'No') - 0.1, 'white'), pin('O3', 'NO SHOT? SWING IT AGAIN', W(39, 'No'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → correct execution')
    #  line, fix word (None = no spoken fix), bad play, bad event, bad caption, red rings, good play, good start, fix caption, gold rings, camera
    MI = [(41, 'Pass', 'm1-corner', M['m1-corner']['trap'] + 0.6, 'DRIBBLING INTO THE CORNER', ['O2'],
           'c2-read', M['c2-read']['read'] - 0.3, 'PASS BEFORE THE CORNER', ['O2'], C_CORNER, C_TOP),
          (42, 'Keep', 'm2-early', M['m2-early']['trap'] + 0.9, 'ENDING THE DRIBBLE TOO EARLY', ['O1'],
           'c3-retreat', M['c3-retreat']['retreat'] - 0.2, 'KEEP IT ALIVE FOR AN ANGLE', ['O1'], C_TOP, C_TOP),
          (43, 'Stay', 'm3-jump', M['m3-jump']['steal_c'] + 0.3, 'LEAVING THE FLOOR · STEAL', ['O1'],
           'c4-pivot', M['c4-pivot']['pivot'] - 0.3, 'FEET DOWN · PIVOT', ['O1'], C_TOP, C_TOP),
          (44, 'Move', 'c5-static', M['c5-static']['trap'] + 2.0, 'STATIC TEAMMATES', ['O2', 'O3', 'O4'],
           'c5-triangle', M['c5-triangle']['trap'] - 0.2, 'MOVE TO GIVE A TARGET', ['O4', 'O2', 'O3'], C_SIDE, C_SIDE),
          (45, 'Spread', 'm5-outlet', M['m5-outlet']['trap'] + 2.2, 'TWO IN THE SAME OUTLET', ['O2', 'O4'],
           'c5-triangle', M['c5-triangle']['trap'] + 0.4, 'SPREAD OUT', ['O2', 'O4'], C_SIDE, C_SIDE),
          (46, None, 'c6-cross', M['c6-cross']['steal_c'] + 0.4, 'FORCING THE LOB · STEAL', ['O1', 'X3'], None, 0, '', [], C_SIDE, None),
          (47, None, 'm7-center', M['m7-center']['violation'] + 0.5, 'BACKCOURT VIOLATION · FIBA Art. 30', ['O1'], None, 0, '', [], C_TOP, None),
          (48, 'Now', 'm8-rush', M['m8-rush']['rim'] + 0.3, 'RUSHING THE SHOT', ['O4'],
           'c7-attack', M['c7-attack']['drive'] - 0.3, 'FIND THE BEST SHOT', ['O4'], C_FRONT, C_FRONT)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, bc, gcam) in enumerate(MI):
        a = r3(cut['ch9'] + 2.4) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, bad, [(cut['ch9'], 0.0), (a, 0.4)], hold(bc, cut['ch9'], a), maxv=0.3)
        b = nxt(k + 1) if k < 48 else chcut(10)
        gc = r3(W(k, cw) - 0.15) if cw else b
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        extra = [CENTER(a, gc)] if bad == 'm7-center' else ([SIDELINE(a, gc, RED, 0.0, 7.0), BASELINE(a, gc, RED, 3.0)] if bad == 'm1-corner' else [])
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, bc)],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb] + extra, maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.25, gc, text=txt, tone='red')     # V2 SYS-7: 0.1 s earlier
        if cw:
            clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, gcam), key(b, gcam)],
                 passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
            item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
            item('caption', gc + 0.15, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · tactical replay')
    st = r3(S(50) - 0.15)
    clip('10-card', t0, st, 'g1-avoid', [(t0, 0.0), (st, 0.15)], hold(C_HALF, t0, st), maxv=0.3)
    # (play, live from, live to, replay from, replay to, follow cams, replay pins, replay cams, line)
    g1, g2, g3 = M['g1-avoid'], M['g2-sideline'], M['g3-corner']
    POS = [('g1-avoid', 0.2, g1['layup_in'] + 0.3, g1['creep'], g1['dump_c'] + 0.4,
            [(0.2, C_HALF), (g1['creep'] + 0.6, C_TOP), (g1['drive'], C_FRONT)], 51,
            lambda a, b: [pin('X2', 'THE SECOND DEFENDER', a + 0.1, a + 1.6, 'red'), pin('O2', 'EARLY PASS', a + 1.7, a + 3.2, 'gold'),
                          pin('O4', 'DUMP OFF · LAYUP', a + 3.3, b, 'gold')],
            lambda a, b: [ring('X2', a, a + 1.6, RED, 1.05), route('X2', g1['creep'], g1['early'], a, a + 1.8, RED, True)],
            [(g1['creep'], C_TOP), (g1['drive'] - 0.3, C_FRONT)]),
           ('g2-sideline', g2['cross'] - 0.1, g2['shot_in'] + 0.3, g2['trap'] - 0.4, g2['shot'] + 0.4,
            [(g2['cross'] - 0.1, C_HALF), (g2['creep'], C_TOP), (g2['out_c'], C_FRONT)], 52,
            lambda a, b: [pin('O1', 'TRAPPED · PIVOT', a + 0.2, a + 1.9, 'red'), pin('O4', 'MIDDLE FLASH', a + 2.0, a + 3.3, 'gold'),
                          pin('O5', 'REVERSE · OPEN SHOT', a + 3.4, b, 'gold')],
            lambda a, b: [trap_area('g2-sideline', g2['trap'] + 0.4, a, a + 1.9, 'X1', 'X2'), band(['X1', 'X2'], a + 2.4, b, RED, 0.16)],
            [(g2['trap'] - 0.4, C_TOP), (g2['out_c'], C_FRONT)]),
           ('g3-corner', 0.2, g3['shot_in'] + 0.3, g3['trap'] - 0.3, g3['shot'] + 0.3,
            [(0.2, C_HALF), (g3['baseline'] + 0.8, C_CORNER), (g3['out_c'], C_FRONT)], 53,
            lambda a, b: [pin('O2', 'CORNER TRAP', a + 0.1, a + 1.3, 'red'), pin('O4', 'PASS OUT · 4 v 3', a + 1.4, a + 3.2, 'gold'),
                          pin('O3', 'KICK', a + 3.3, a + 4.6, 'gold'), pin('O5', 'ONE MORE PASS · OPEN SHOT', a + 4.7, b, 'gold')],
            lambda a, b: [trap_area('g3-corner', g3['trap'] + 0.3, a, a + 1.4, 'X2', 'X5', ball='O2'), band(['X2', 'X5'], a + 1.6, a + 4.0, RED, 0.16)],
            [(g3['trap'] - 0.3, C_CORNER), (g3['out_c'], C_FRONT)])]
    live_tot = sum(p[2] - p[1] for p in POS)
    rep_tot = sum(p[4] - p[3] for p in POS)
    span = r3(S(54) - 0.3 - st)
    rk = (span - live_tot) / rep_tot                     # replay speed factor (<1 = slower than real time)
    assert 0.7 <= rk <= 1.12, (rk, span, live_tot, rep_tot)
    g = st
    for j, (pl, l0, l1, r0, r1, follow, ln, pinsf, ovf, rcams) in enumerate(POS):
        ge = r3(g + (l1 - l0))
        of = lambda pt, g=g, l0=l0: g + (pt - l0)
        clip(f'10-p{j + 1}-live', g, ge, pl, [(g, l0), (ge, l1)], [key(max(g, of(pt)), c) for pt, c in follow] + [key(ge, follow[-1][1])], [], [], maxv=1.0)
        item('badge', g + 0.2, ge, text=f'POSSESSION {j + 1}  ·  GAME SPEED')
        re = r3(ge + (r1 - r0) * rk)
        sp = min(1.12, 1 / rk)
        clip(f'10-p{j + 1}-replay', ge, re, pl, [(ge, r0), (re, r1)], [key(ge, rcams[0][1])] + [key(ge + (pt - r0) * rk, c) for pt, c in rcams[1:]] + [key(re, rcams[-1][1])],
             passes(pl, r0, r1, ge, re, GOLD) + ovf(ge, re), pinsf(ge, re), maxv=sp)
        item('badge', ge, re, text=f'POSSESSION {j + 1}  ·  TACTICAL REPLAY')
        cut[f'p{j + 1}'] = g
        g = re
    item('caption', S(51) + 0.2, Ee(51) + 0.3, text='READ THE SECOND DEFENDER · PASS BEFORE THE TRAP CLOSES')
    item('caption', S(52) + 0.2, Ee(52) + 0.4, text='PIVOT · MIDDLE FLASH · REVERSE')
    item('caption', S(53) + 0.85, Ee(53) - 0.1, text='CORNER TRAP · 4 v 3 · ONE MORE PASS')   # V2 SYS-3: shorter strip clears the action
    # key takeaways
    cut['summary'] = t0 = r3(g)
    t1 = r3(W(55, 'E2A') - 0.4)
    m7a = M['c7-attack']
    clip('10-summary', t0, t1, 'c7-attack', [(t0, 0.2), (t1, m7a['shot_in'] + 0.4)], [key(t0, C_HALF_P), key(t1, push(C_HALF_P, 0.97), 'linear')],
         passes('c7-attack', 0, 99, t0, t1, GOLD), [], maxv=0.9)
    item('summary', S(54) - 0.2, Ee(54) + 0.4, heading='BREAK THE HALF-COURT TRAP · SIX KEYS', items=[
        {'text': 'SEE THE TRAP EARLY', 'at': r3(W(54, 'See') - 0.1)}, {'text': 'KEEP YOUR DRIBBLE WHILE IT HELPS', 'at': r3(W(54, 'Keep') - 0.1)},
        {'text': 'PIVOT AND PROTECT THE BALL', 'at': r3(W(54, 'Pivot') - 0.1)}, {'text': 'GIVE THE PASSER A TRIANGLE', 'at': r3(W(54, 'Give') - 0.1)},
        {'text': 'PASS, THEN ATTACK THE NUMBERS', 'at': r3(W(54, 'Pass') - 0.1)}, {'text': 'RESPECT THE LINES', 'at': r3(W(54, 'respect') - 0.1)}])
    item('caption', S(55), t1 + 0.2, text='YOUR EYES · YOUR FEET · YOUR TEAMMATES')
    cut['outro'] = t1
    clip('10-end', t1, END, 'c7-attack', [(t1, DUR['c7-attack'] - 0.01), (END, DUR['c7-attack'])], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch8'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · HALF-COURT TRAP'})
    item('legend2', cut['ch8'] + 0.1, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · 1-3-1 HALF-COURT TRAP'})
    item('legend2', cut['ch9'] + 0.1, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · HALF-COURT TRAP'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA, same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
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
    for c in [o for o in learn if o['type'] == 'summary']:
        last = max(i['at'] for i in c['items'])
        need = max(i['at'] + len(i['text'].split()) / 3.3 + 0.6 for i in c['items'])
        if c['to'] < need - 0.05:
            print(f"SYS-7 short summary: last item {c['to'] - last:.2f}s < {need - last:.2f}s", file=sys.stderr)

    ep = {'id': 'e2al-036-breaking-half-court-traps', 'title': 'E2A LEARN 036 - Breaking Half-Court Traps', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'replay_k': r3(rk),
            'cams': {'HALF': C_HALF, 'TOP': C_TOP, 'SIDE': C_SIDE, 'CORNER': C_CORNER, 'FRONT': C_FRONT, 'WING': C_WING}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al036.fit.words.json'))
    ap.add_argument('--voice', default='e2al036/voice.wav')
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
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'replay_k': meta['replay_k']}, indent=0))
