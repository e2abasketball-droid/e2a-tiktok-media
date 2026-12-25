#!/usr/bin/env python3
"""E2A LEARN 049 - Breaking the 1-3-1 Three-Quarter Court Press (E2AL-049). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Offence view of E2AL-045 "The 1-3-1 Three-Quarter Press": the defenders run the E2AL-045 rules (learn/lib/press131.py,
through the offence kit learn/lib/pb131.py), labels X1-X5, the 1-3-1 shown as ring (X1) + band (X2-X3-X4) + ring (X5).
Plays: plays.py (22 plays, all validators green, _validate.sh).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al049.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 11 plays each possession at game speed from "Possession N" through the
long pause (gamespeed.json), then a tactical replay under the analysis line. Chapter 10: MISTAKE #N, then CORRECT
EXECUTION where the narration gives the fix.

  python3 learn/episodes/E2AL-049/_gen-e2al049.py --voice e2al049/mix.final.wav --out /tmp/e2al49/props.json [--meta M.json]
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
PL = {k.replace('e2al49-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Recognizing three-quarter pressure', 'Initial offensive organization', 'Manipulating the first defender',
            'Occupying spaces between the lines', 'Avoiding sideline traps', 'Attacking the weak side', 'Escaping a completed trap',
            'Attacking behind the middle line', 'Managing half-court entry', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 10, 15, 20, 25, 29, 34, 38, 42, 51]
NCH = len(CHAPTERS)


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
# side camera (fc_cam yaw 90): the inbound end (y=28) is screen-left, the attacked basket (y=0) screen-right.
def panel(c, frac=0.31, k=1.1):
    """same shot with room for the point panel on the right (court slid to the left of the frame)"""
    d = c['dist'] * k
    w = 2 * d * math.tan(math.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] - 0.5 * frac * w)
    return {**c, 'dist': r3(d), 'target': tg}


def lpanel(c, frac=0.5, k=1.12):
    """room for the summary list on the LEFT (court slid to the right of the frame)"""
    d = c['dist'] * k
    w = 2 * d * math.tan(math.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] + 0.5 * frac * w * 0.62)
    return {**c, 'dist': r3(d), 'target': tg}


# cameras of E2AL-045 (same press, same court areas)
C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_PRESS = fc_cam((-7.6, 7.6, 5.0, 29.2))                         # the press zone: inbound end to the safety
C_BACK = fc_cam((-7.6, 7.6, 12.0, 29.2))                         # backcourt: inbound, pick-up, steer
C_PICK = fc_cam((-1.5, 7.6, 17.5, 29.0), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))   # the catch and the pick-up, close
C_TRAP = fc_cam((0.5, 7.6, 12.0, 21.5), pitch=50, safe=(0.05, 0.05, 0.14, 0.15))    # the sideline trap before half court
C_TRAPW = fc_cam((-3.0, 7.6, 9.0, 22.0), pitch=50)               # the trap + the three behind it
C_SEAMW = fc_cam((-6.0, 7.6, 12.0, 26.0), pitch=50)              # V2 C-049-2 (SYS-9): trapped ball handler (x -4.6, y 24.4) + the seam behind
C_REV = fc_cam((-7.6, 7.6, 13.0, 27.4), pitch=50)                # reversal across the backcourt
C_DEEP = fc_cam((-7.6, 7.6, 3.0, 22.0))                          # long passes, the safety
C_MID = fc_cam((-7.6, 7.6, 6.0, 22.0), pitch=50)                 # half-court entry, the centre line
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 17.0))                        # transition into the half court
C_FIN = fc_cam((-6.8, 6.8, -0.3, 13.0), pitch=50)                # the finish: 3 v 2, 2 v 1, layup
C_FULL_P = panel(C_FULL)
C_SUM = lpanel(C_PRESS)
C_INTRO = {**C_FULL, 'yaw': 64, 'pitch': 40, 'dist': r3(C_FULL['dist'] * 0.92)}
C_OUT = {**C_FULL, 'yaw': 112, 'pitch': 46}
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
ftext = lambda text, x, y, fr, to, size=0.7, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 90, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
hline = lambda y, fr, to, color=GOLD, w=0.14, op=0.95, x0=-7.5, x1=7.5, draw=0.6: {'type': 'pressLine', 'a': E(x0, y), 'b': E(x1, y), 'color': color, 'width': w,
                                                                                      'opacity': op, 'draw': draw, 'from': fr, 'to': to}
lane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': (E(*b) if isinstance(b, tuple) else b), 'color': color, 'w': 1.4, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi). Interceptions keep the red tone of a mistake clip."""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def trap_area(play, t, fr, to, d1, d2, ball='O1', r=1.4):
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

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(Ee(59) + 3.0)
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
        cams = cams or [key(t0, C_BACK), key(t1, C_BACK)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    # chapter cut: 0.6 s before the chapter title, never before the previous line has ended
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)            # cut 0.2 s before a line

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))


    # 1-3-1 picture: X1 ring (front), the middle line X2-X3-X4 as a band, X5 ring (safety) - E2AL-045 convention
    def lines131(fr, to, op=0.18, color=WHITE):
        return [ring('X1', fr, to, color, 1.0), band(['X2', 'X3', 'X4'], fr, to, color, op), ring('X5', fr, to, color, 1.0)]

    def seams(play, t, fr, to, color=GOLD):
        """the two seams of the middle line (between each wing and X3), behind X1"""
        x2, x3, x4 = pos(play, 'X2', t), pos(play, 'X3', t), pos(play, 'X4', t)
        return [space((x4[0] + x3[0]) / 2, (x4[1] + x3[1]) / 2 + 1.4, fr, to, 0.9, color=color),
                space((x2[0] + x3[0]) / 2, (x2[1] + x3[1]) / 2 + 1.4, fr + 0.2, to, 0.9, color=color)]

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    m1 = M['c1-recog']
    gone, gthree, gdeep, gmove = W(0, 'One'), W(0, 'three'), W(0, 'deep'), W(0, 'Move')
    clip('00-intro', t0, g0 - 0.2, 'c2-align', [(t0, 0.0), (g0 - 0.2, 2.0)], [key(0, C_INTRO), key(g0 - 0.2, C_FULL_P)], [], [], maxv=0.9)
    clip('00-lines', g0 - 0.2, t1, 'c1-recog', [(g0 - 0.2, 0.0), (gmove, m1['inbound'] - 0.3), (t1, m1['catch'] + 0.6)],
         [key(g0 - 0.2, C_FULL_P), key(gmove, C_PRESS), key(t1, push(C_PRESS, 0.96), 'linear')],
         [ring('X1', gone, t1, GOLD, 1.0), band(['X2', 'X3', 'X4'], gthree - 0.1, t1, GOLD, 0.22), ring('X5', gdeep - 0.1, t1, GOLD, 1.0)],
         [pin('X1', '1', gone, gmove - 0.1, 'gold', 34), pin('X3', '3', gthree, gmove - 0.1, 'gold', 34), pin('X5', '1', gdeep, gmove - 0.1, 'gold', 34)], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING THE 1-3-1', 'THREE-QUARTER PRESS'],
         sub='Move the first defender. Live in the gaps.', code='E2AL-049')
    item('caption', gone, gmove - 0.1, text='ONE FRONT, THREE ACROSS, ONE DEEP')   # V2 SYS-7 reading time
    item('caption', gmove, t1 + 0.2, text='MOVE X1 · LIVE IN THE GAPS · AVOID THE SIDELINE')

    # =========================================================================================== CH1 RECOGNIZING
    t0 = cut['ch1']
    chapter(1, t0, 'The offense view of the 1-3-1 three-quarter press')   # V2 C-049-3/4
    t1 = nxt(3)
    clip('01-045', t0, t1, 'c1-recog', [(t0, 0.0), (t1, m1['inbound'] - 0.1)], hold(C_PRESS, t0, t1),
         lines131(t0 + 0.4, t1, 0.16), [pin('X1', 'THE 1-3-1 THREE-QUARTER PRESS', S(2) + 0.6, W(2, 'Now') - 0.1, 'white'),
                                         pin('O1', 'NOW WE BREAK IT', W(2, 'Now'), t1, 'gold')], maxv=0.4)
    item('caption', S(2), t1 + 0.1, text='THE 1-3-1 THREE-QUARTER COURT PRESS')   # V2 C-049-3: no episode number
    t0, t1 = t1, nxt(4)
    clip('01-allowed', t0, t1, 'c1-recog', [(t0, m1['inbound'] - 0.1), (W(3, 'pressure'), m1['catch'] + 0.1), (W(3, 'traps'), m1['catch'] + 1.0), (t1, m1['catch'] + 2.4)],
         [key(t0, C_PICK), key(W(3, 'pressure'), C_PICK), key(t1, C_TRAPW)], passes('c1-recog', 0, 1, t0, t1, GOLD) +
         [space(6.1, 16.8, W(3, 'traps'), t1, 1.5, color=RED), hline(14.0, W(3, 'half'), t1, WHITE, 0.12, 0.9, 3.0, 7.5)],
         [pin('O1', 'INBOUND ALLOWED', W(3, 'lets'), W(3, 'pressure') - 0.1, 'gold'), pin('X1', 'PRESSURE AFTER THE CATCH', W(3, 'pressure'), W(3, 'traps') - 0.1, 'white'),
          pin('X4', 'TRAPS WAIT NEAR HALF COURT', W(3, 'traps'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, nxt(5)
    clip('01-invite', t0, t1, 'c1-recog', [(t0, m1['catch'] + 0.6), (W(4, 'dribble'), m1['trap_coming'] - 0.6), (t1, m1['closely'] + 0.4)],
         hold(C_TRAPW, t0, t1), [route('O1', m1['sideline'], m1['trap'], W(4, 'relax'), t1, RED, True),
                                 trap_area('c1-recog', m1['trap'] + 0.3, W(4, 'trapping') - 0.3, t1, 'X1', 'X4')],
         [pin('O1', 'AN EASY FIRST PASS', S(4) + 0.2, W(4, 'dribble') - 0.1, 'white'), pin('O1', 'STRAIGHT INTO THE TRAP', W(4, 'dribble'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, chcut(2)
    clip('01-count', t0, t1, 'c2-align', [(t0, 1.0), (t1, 2.4)], hold(C_PRESS, t0, t1),
         lines131(W(5, 'Count'), t1, 0.2) + seams('c2-align', 2.0, W(5, 'gaps') - 0.1, t1),
         [pin('X1', 'LINE 1', W(5, 'lines'), t1, 'white'), pin('X3', 'LINE 2', W(5, 'lines') + 0.3, t1, 'white'), pin('X5', 'LINE 3', W(5, 'lines') + 0.6, t1, 'white')], maxv=0.3)
    item('caption', S(5), W(5, 'Count') - 0.1, text='RECOGNIZE IT BEFORE YOU ADVANCE')
    item('caption', W(5, 'Count'), t1 + 0.1, text='COUNT THE LINES · FIND THE GAPS')

    # =========================================================================================== CH2 ORGANIZATION
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Five players · five jobs')
    t1 = nxt(8)
    g7 = [W(7, w) for w in ('inbounder', 'receivers', 'middle', 'deep')]
    clip('02-jobs', t0, t1, 'c2-align', [(t0, 0.0), (t1, 4.8)], [key(t0, C_FULL), key(g7[0] - 0.4, C_PRESS), key(t1, C_PRESS)],
         [ring('O4', g7[0], t1, GOLD, 1.0), ring('O1', g7[1], t1, GOLD, 1.0), ring('O2', g7[1], t1, GOLD, 1.0),
          ring('O3', g7[2], t1, GOLD, 1.0, True), ring('O5', g7[3], t1, GOLD, 1.0), ring('X5', g7[3] + 0.3, t1, WHITE, 1.0)],
         [pin('O4', 'BACK SUPPORT', g7[0], t1, 'gold'), pin('O1', 'HIGH · WIDE', W(7, 'high'), t1, 'gold'), pin('O2', 'HIGH · WIDE', W(7, 'high') + 0.1, t1, 'gold'),
          pin('O3', 'MIDDLE · BEHIND X1', g7[2], t1, 'gold'), pin('O5', 'DEEP · OCCUPY THE SAFETY', g7[3], t1, 'gold')], maxv=0.5)
    item('caption', S(7), g7[0] - 0.1, text='FIVE PLAYERS · FIVE JOBS')
    t0, t1 = t1, nxt(9)
    clip('02-why', t0, t1, 'c2-align', [(t0, 4.8), (t1, 5.0)], hold(C_PRESS, t0, t1),
         [lane('O1', 'O2', S(8), W(8, 'middle', 1) - 0.1, WHITE), band(['X2', 'X3', 'X4'], S(8), W(8, 'middle', 1) - 0.1, WHITE, 0.16),
          ring('O3', W(8, 'middle', 1), W(8, 'Depth') - 0.1, GOLD, 1.0, True), lane('O4', 'O3', W(8, 'way'), W(8, 'Depth') - 0.1),
          ring('O5', W(8, 'Depth'), t1, GOLD, 1.0, True), ring('X5', W(8, 'Depth'), t1, WHITE, 1.0)],
         [pin('O1', 'WIDTH STRETCHES THE MIDDLE LINE', S(8) + 0.1, W(8, 'middle', 1) - 0.1, 'gold'), pin('O3', 'A WAY THROUGH', W(8, 'middle', 1), W(8, 'Depth') - 0.1, 'gold'),
          pin('X5', 'DEPTH: THE SAFETY STAYS HONEST', W(8, 'Depth'), t1, 'white')], maxv=0.1)
    t0, t1 = t1, chcut(3)
    m3 = M['c3-swing']
    clip('02-before', t0, t1, 'c3-swing', [(t0, 0.3), (t1, m3['catch'] + 0.4)], hold(C_PICK, t0, t1), passes('c3-swing', 0, 1, t0, t1, GOLD),
         [pin('O3', 'OPTIONS FIRST', S(9) + 0.3, t1, 'gold')], maxv=0.9)
    item('caption', S(9), t1 + 0.1, text='CREATE THE OPTIONS BEFORE THE BALL ENTERS THE PRESS')

    # =========================================================================================== CH3 FIRST DEFENDER
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Make him choose')
    t1 = nxt(12)
    clip('03-push', t0, t1, 'c3-swing', [(t0, m3['inbound'] - 0.2), (W(11, 'pushes'), m3['catch']), (t1, m3['back'] - 0.1)], hold(C_PICK, t0, t1),
         passes('c3-swing', 0, 0, t0, t1, GOLD) + [ring('X1', W(11, 'front'), t1, WHITE, 1.0)],
         [pin('X1', 'PUSHES TO THE SIDELINE', W(11, 'pushes'), W(11, 'protects') - 0.1, 'white'), pin('X1', 'PROTECTS THE MIDDLE', W(11, 'protects'), t1, 'white')], maxv=0.7)
    t0, t1 = t1, nxt(13)
    clip('03-swing', t0, t1, 'c3-swing', [(t0, m3['back'] - 0.1), (W(12, 'Swing'), m3['back']), (W(12, 'run'), m3['across'] + 0.1), (t1, m3['across_c'] + 0.4)],
         [key(t0, C_PICK), key(t1, C_REV)], passes('c3-swing', 1, 9, t0, t1, GOLD) + [route('X1', m3['back'], m3['across_c'] + 0.4, W(12, 'run') - 0.2, t1, WHITE, True)],
         [pin('O1', 'USE IT · SWING THE BALL', S(12), W(12, 'run') - 0.1, 'gold'), pin('X1', 'MAKE HIM RUN', W(12, 'run'), t1, 'white')], maxv=1.1)
    t0, t1 = t1, nxt(14)
    m3d = M['c3-drive']
    clip('03-drive', t0, t1, 'c3-drive', [(t0, m3d['catch'] - 0.1), (W(13, 'controlled'), m3d['drive'] + 0.1), (t1, m3d['commit'] + 0.1)], hold(C_PICK, t0, t1),
         [route('O1', m3d['drive'], m3d['other'], W(13, 'controlled') - 0.2, t1, GOLD)],
         [pin('O1', 'CONTROLLED DRIBBLE · TO THE MIDDLE', W(13, 'controlled'), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, chcut(4)
    clip('03-commit', t0, t1, 'c3-drive', [(t0, m3d['commit'] + 0.1), (W(14, 'other'), m3d['other']), (t1, DUR['c3-drive'] - 0.3)],
         [key(t0, C_PICK), key(W(14, 'other'), C_REV), key(t1, C_REV)], passes('c3-drive', 0, 9, W(14, 'other') - 0.3, t1, GOLD) +
         [ring('X1', S(14), t1, WHITE, 1.0), space(-4.4, 22.8, W(14, 'other'), t1, 1.2), space(1.0, 19.6, W(14, 'middle'), t1, 1.0)],
         [pin('X1', 'COMMITS', W(14, 'commits') - 0.1, W(14, 'other') - 0.1, 'white'), pin('O2', 'THE OTHER SIDE', W(14, 'other'), t1, 'gold'),
          pin('O3', 'OR THE MIDDLE BEHIND HIM', W(14, 'middle'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH4 BETWEEN THE LINES
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Behind X1 · in front of the middle line')
    t1 = nxt(17)
    m4 = M['c4-seam']
    clip('04-seams', t0, t1, 'c2-align', [(t0, 2.0), (t1, 3.0)], hold(C_PRESS, t0, t1),
         [band(['X2', 'X3', 'X4'], S(16), t1, WHITE, 0.18)] + seams('c2-align', 2.5, W(16, 'seams') - 0.1, t1),
         [pin('X3', 'THE MIDDLE LINE', S(16) + 0.2, W(16, 'seams') - 0.1, 'white'), pin('X4', 'SEAM', W(16, 'seams'), t1, 'gold'), pin('X2', 'SEAM', W(16, 'seams') + 0.2, t1, 'gold')], maxv=0.3)
    item('caption', W(16, 'Receivers'), t1 + 0.1, text='RECEIVERS LIVE IN THE SEAMS')
    t0, t1 = t1, nxt(18)
    gnv = W(17, 'Never')
    clip('04-where', t0, gnv - 0.15, 'c4-seam', [(t0, m4['seam'] + 0.4), (gnv - 0.15, m4['seam_pass'] - 0.2)], hold(C_SEAMW, t0, gnv - 0.15),
         [route('O3', m4['seam'], m4['seam_pass'], t0, gnv, GOLD), space(2.4, 19.4, W(17, 'inside') - 0.1, gnv, 0.9)],
         [pin('X1', 'BEHIND X1', S(17), W(17, 'front') - 0.1, 'white'), pin('X3', 'IN FRONT OF THE MIDDLE LINE', W(17, 'front'), W(17, 'inside') - 0.1, 'white'),
          pin('O3', 'INSIDE A SEAM', W(17, 'inside'), gnv - 0.15, 'gold')], maxv=0.7)
    mb = M['m-behind']
    clip('04-behind', gnv - 0.15, t1, 'm-behind', [(gnv - 0.15, mb['hidden']), (W(17, 'no'), mb['steal'] - 0.3), (t1, mb['steal_c'] + 0.2)], hold(C_SEAMW, gnv - 0.15, t1),
         passes('m-behind', 0, 99, W(17, 'no'), t1, RED) + [ring('O3', gnv, t1, RED, 1.05), ring('X3', gnv, t1, WHITE, 1.0)],
         [pin('O3', 'BEHIND A DEFENDER', gnv, W(17, 'no') - 0.1, 'red'), pin('O3', 'NO PASSING LANE', W(17, 'no'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, nxt(19)
    clip('04-scan', t0, t1, 'c4-seam', [(t0, m4['hidden']), (W(18, 'Scan'), m4['scan'] + 0.3), (W(18, 'show'), m4['hands']), (t1, m4['seam_pass_c'] - 0.1)],
         hold(C_SEAMW, t0, t1), passes('c4-seam', 1, 9, W(18, 'show'), t1, GOLD) + [route('O3', m4['seam'], m4['seam_pass'], W(18, 'Arrive') - 0.1, t1, GOLD)],
         [pin('O3', 'ARRIVE WITH THE PASSER', S(18), W(18, 'Scan') - 0.1, 'gold'), pin('O3', 'SCAN', W(18, 'Scan'), W(18, 'show') - 0.1, 'gold'),
          pin('O3', 'SHOW THE HANDS', W(18, 'show'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, chcut(5)
    clip('04-face', t0, t1, 'c4-seam', [(t0, m4['seam_pass_c'] - 0.1), (W(19, 'face'), m4['face']), (t1, DUR['c4-seam'] - 0.3)], [key(t0, C_SEAMW), key(t1, C_PRESS)],
         [ring('O3', S(19), t1, GOLD, 1.05, True), lane('O3', 'O2', W(19, 'Now'), t1), lane('O3', 'O1', W(19, 'Now') + 0.2, t1)],
         [pin('O3', 'CATCH · PIVOT · FACE', S(19), W(19, 'Now') - 0.1, 'gold'), pin('X3', 'NOW THEY REACT', W(19, 'Now'), t1, 'white')], maxv=0.8)

    # =========================================================================================== CH5 SIDELINE TRAPS
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'The sideline and the center line help them')   # V2 SYS-10 US spelling
    t1 = nxt(22)
    clip('05-wants', t0, t1, 'c1-recog', [(t0, m1['sideline']), (W(21, 'front'), m1['trap_coming']), (W(21, 'court'), m1['trap'] + 0.1), (t1, m1['closely'] + 0.6)],
         hold(C_TRAP, t0, t1), [route('O1', m1['sideline'], m1['trap'], W(21, 'sideline') - 0.1, t1, RED, True),
                                hline(14.0, W(21, 'court', 1) - 0.2, t1, RED, 0.12, 0.9, 3.5, 7.5), {'type': 'pressLine', 'a': E(7.45, 13.0), 'b': E(7.45, 21.0),
                                'color': RED, 'width': 0.12, 'opacity': 0.9, 'draw': 0.6, 'from': W(21, 'court', 1) - 0.2, 'to': t1},
                                trap_area('c1-recog', m1['trap'] + 0.3, W(21, 'close') - 0.2, t1, 'X1', 'X4')],
         [pin('O1', 'SIDELINE · NEAR HALF COURT', W(21, 'sideline'), W(21, 'front') - 0.1, 'white'), pin('X4', 'X1 + WING CLOSE', W(21, 'close') - 0.1, W(21, 'court', 1) - 0.1, 'red'),
          pin('O1', 'THE LINES HELP THEM', W(21, 'court', 1), t1, 'red')], maxv=1.0)
    t0, t1 = t1, nxt(23)
    m5 = M['c5-early']
    clip('05-early', t0, t1, 'c5-early', [(t0, m5['sideline'] + 0.3), (W(22, 'Pass'), m5['early']), (t1, m5['early_c'] + 0.4)], hold(C_TRAPW, t0, t1),
         passes('c5-early', 0, 4, W(22, 'Pass') - 0.2, t1, GOLD) + [route('O1', m5['sideline'], m5['early'], t0, W(22, 'Pass'), RED, True)],
         [pin('O1', 'DO NOT DRIBBLE THERE', S(22), W(22, 'Pass') - 0.1, 'red'), pin('O1', 'PASS EARLY', W(22, 'Pass'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(24)
    clip('05-central', t0, t1, 'c5-early', [(t0, m5['early_c'] + 0.1), (t1, m5['weak_c'] + 0.4)], hold(C_TRAPW, t0, t1),
         passes('c5-early', 4, 9, t0, t1, GOLD) + [ring('O3', t0, t1, GOLD, 1.05, True)],
         [pin('O3', 'CENTRAL SUPPORT', S(23) + 0.2, W(23, 'close') - 0.1, 'gold'), pin('O3', 'CLOSE · A SHORT PASS', W(23, 'close'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(6)
    m5b = M['c5-back']
    clip('05-back', t0, t1, 'c5-back', [(t0, m5b['sideline'] + 0.2), (W(24, 'Reverse'), m5b['back']), (W(24, 'change'), m5b['across'] + 0.2), (t1, DUR['c5-back'] - 0.3)],
         [key(t0, C_TRAPW), key(W(24, 'change'), C_REV), key(t1, C_REV)], passes('c5-back', 0, 99, W(24, 'Reverse') - 0.2, t1, GOLD) +
         [route('O1', m5b['retreat'], m5b['back'], S(24), W(24, 'change'), GOLD)],
         [pin('O1', 'KEEP A PASS BACK', S(24), W(24, 'Reverse') - 0.1, 'gold'), pin('O4', 'REVERSE THE BALL', W(24, 'Reverse'), W(24, 'change') - 0.1, 'gold'),
          pin('O1', 'CHANGE DIRECTION · UNDER CONTROL', W(24, 'change'), t1, 'gold')], maxv=1.1)

    # =========================================================================================== CH6 WEAK SIDE
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'The press shifts · the weak side opens')
    t1 = nxt(27)
    m6 = M['c6-weak']
    clip('06-shift', t0, t1, 'c6-weak', [(t0, m6['catch']), (W(26, 'weak'), m6['shift'] + 0.5), (t1, m6['back'])], hold(C_REV, t0, t1),
         [band(DEF, S(26), t1, WHITE, 0.14), space(-4.4, 20.0, W(26, 'weak'), t1, 1.6)],
         [pin('X3', 'THE PRESS SHIFTS TO THE BALL', S(26) + 0.2, W(26, 'weak') - 0.1, 'white'), pin('O2', 'WEAK SIDE OPENS', W(26, 'weak'), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, nxt(28)
    clip('06-reverse', t0, t1, 'c6-weak', [(t0, m6['back'] - 0.1), (W(27, 'attack'), m6['attack']), (t1, m6['ahead_c'] + 0.3)],
         [key(t0, C_REV), key(W(27, 'attack'), C_PRESS), key(t1, C_PRESS)], passes('c6-weak', 0, 99, t0, t1, GOLD),
         [pin('O4', 'THROUGH THE TRAILER', W(27, 'through'), W(27, 'attack') - 0.1, 'gold'), pin('O2', 'ATTACK FORWARD · RIGHT AWAY', W(27, 'attack'), t1, 'gold')], maxv=1.12)
    t0 = t1
    m6d, m6o = M['c6-diag'], M['c6-onemore']
    gif = W(28, 'If')
    clip('06-diag', t0, gif - 0.15, 'c6-diag', [(t0, m6d['up']), (W(28, 'only'), m6d['diagonal']), (gif - 0.15, m6d['diagonal_c'] + 0.2)],
         [key(t0, C_TRAPW), key(gif - 0.15, C_PRESS)], passes('c6-diag', 0, 99, W(28, 'only') - 0.3, gif, GOLD) + [ring('X3', W(28, 'lane'), gif, WHITE, 1.0)],
         [pin('O1', 'DIAGONAL', S(28) + 0.2, W(28, 'lane') - 0.1, 'gold'), pin('X3', 'SHADED TO THE BALL · LANE CLEAR', W(28, 'lane'), gif - 0.15, 'white')], maxv=1.12)
    t1 = chcut(7)
    clip('06-onemore', gif - 0.15, t1, 'c6-onemore', [(gif - 0.15, m6o['shift'] + 0.6), (W(28, 'one'), m6o['onemore']), (t1, m6o['weak_c'] + 0.4)],
         hold(C_TRAPW, gif - 0.15, t1), passes('c6-onemore', 0, 99, W(28, 'one') - 0.3, t1, GOLD) +
         [lane('O1', 'O2', gif, W(28, 'one') - 0.1, RED), ring('X3', gif, W(28, 'one'), WHITE, 1.0)],
         [pin('X3', 'CAN STEP IN', W(28, 'step') - 0.2, W(28, 'one') - 0.1, 'red'), pin('O3', 'ONE MORE PASS', W(28, 'one'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH7 COMPLETED TRAP
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Stay calm · three windows')
    t1 = nxt(31)
    m7 = M['c7-trapped']
    clip('07-closes', t0, t1, 'c7-trapped', [(t0, m7['trap_coming'] - 0.4), (W(30, 'Stay'), m7['closed']), (W(30, 'pivot'), m7['closed'] + 0.3), (t1, m7['windows'] - 0.05)],
         hold(C_TRAP, t0, t1), [trap_area('c7-trapped', m7['trap'] + 0.3, S(30) + 0.4, t1, 'X1', 'X4')],
         [pin('O1', 'THE TRAP CLOSES', S(30), W(30, 'Stay') - 0.1, 'red'), pin('O1', 'STAY CALM', W(30, 'Stay'), W(30, 'pivot') - 0.1, 'gold'),
          pin('O1', 'PIVOT FOOT · BALL HIGH · AWAY', W(30, 'pivot'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, nxt(32)
    clip('07-five', t0, t1, 'c7-trapped', [(t0, m7['windows'] - 0.05), (t1, m7['windows'] + 0.1)], hold(C_TRAP, t0, t1, 0.98),
         [trap_area('c7-trapped', m7['trap'] + 0.3, t0, t1, 'X1', 'X4')], [pin('O1', '5 SECONDS', S(31) + 0.3, t1, 'white')], maxv=0.1)
    item('caption', S(31), t1 + 0.1, text='CLOSELY GUARDED: FIVE SECONDS TO PASS, SHOOT OR DRIBBLE', sub='FIBA Art. 27')
    t0, t1 = t1, nxt(33)
    clip('07-windows', t0, t1, 'c7-trapped', [(t0, m7['windows'] - 0.9), (t1, m7['over'] - 0.05)], hold(C_TRAPW, t0, t1),
         [trap_area('c7-trapped', m7['trap'] + 0.3, t0, t1, 'X1', 'X4'), ring('O4', W(32, 'behind') - 0.2, t1, GOLD, 1.0, True),
          ring('O3', W(32, 'middle') - 0.2, t1, GOLD, 1.0, True), ring('O5', W(32, 'sideline') - 0.3, t1, GOLD, 1.0, True)],
         [pin('O4', 'SHORT OUTLET BEHIND', W(32, 'behind') - 0.2, t1, 'gold'), pin('O3', 'MIDDLE', W(32, 'middle') - 0.2, t1, 'gold'),
          pin('O5', 'UP THE SIDELINE', W(32, 'sideline') - 0.3, t1, 'gold')], maxv=0.8)
    t0, t1 = t1, chcut(8)
    clip('07-over', t0, t1, 'c7-trapped', [(t0, m7['over'] - 0.4), (W(33, 'pass'), m7['over']), (W(33, 'Never'), m7['over_c'] + 0.3), (t1, m7['forward_c'] + 0.4)],
         [key(t0, C_TRAPW), key(W(33, 'Never'), C_PRESS), key(t1, C_PRESS)], passes('c7-trapped', 0, 99, W(33, 'pass') - 0.2, t1, GOLD) +
         [trap_area('c7-trapped', m7['trap'] + 0.3, t0, W(33, 'Never'), 'X1', 'X4')],
         [pin('O1', 'PIVOT · OPEN THE ANGLE', S(33), W(33, 'pass') - 0.1, 'gold'), pin('O1', 'OVER THE TRAP', W(33, 'pass'), W(33, 'Never') - 0.1, 'gold'),
          pin('O1', 'NEVER THROUGH IT', W(33, 'Never'), t1, 'red')], maxv=1.12)

    # =========================================================================================== CH8 BEHIND THE MIDDLE LINE
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Read the numbers ahead of the ball')
    t1 = nxt(36)
    m8 = M['c8-numbers']
    clip('08-out', t0, t1, 'c8-numbers', [(t0, m8['middle'] - 0.3), (W(35, 'trappers'), m8['face']), (t1, m8['forward'] + 0.2)], hold(C_PRESS, t0, t1),
         passes('c8-numbers', 0, 5, t0, t1, GOLD) + [band(['X1', 'X4'], W(35, 'trappers'), t1, RED, 0.16)],
         [pin('O3', 'BEHIND THE MIDDLE LINE', S(35) + 0.3, W(35, 'trappers') - 0.1, 'gold'), pin('X1', 'OUT OF THE PLAY', W(35, 'trappers'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, nxt(37)
    g32 = W(36, 'Three')
    clip('08-forward', t0, g32 - 0.15, 'c8-numbers', [(t0, m8['forward'] - 0.6), (W(36, 'pass'), m8['forward']), (g32 - 0.15, m8['attack'] + 0.3)],
         [key(t0, C_PRESS), key(g32 - 0.15, C_DEEP)], passes('c8-numbers', 0, 99, t0, g32, GOLD),
         [pin('O3', 'CATCH · FACE UP', S(36), W(36, 'pass') - 0.1, 'gold'), pin('O3', 'PASS FORWARD', W(36, 'pass'), g32 - 0.15, 'gold')], maxv=1.0)
    clip('08-32', g32 - 0.15, t1, 'c8-numbers', [(g32 - 0.15, m8['three_two'] - 1.0), (W(36, 'Then'), m8['three_two_c']), (t1, m8['two_one'])],
         [key(g32 - 0.15, C_FIN), key(t1, push(C_FIN, 0.96), 'linear')], passes('c8-numbers', 6, 99, g32, t1, GOLD) +
         [band(['O2', 'O1', 'O5'], g32, W(36, 'Then') - 0.1, GOLD, 0.16), band(['X2', 'X5'], g32, W(36, 'Then') - 0.1, WHITE, 0.2)],
         [pin('O2', '3 v 2', g32, W(36, 'Then') - 0.1, 'gold'), pin('O1', '2 v 1', W(36, 'Then'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, chcut(9)
    gst = W(37, 'If')
    clip('08-commit', t0, gst - 0.15, 'c8-numbers', [(t0, m8['two_one'] - 1.4), (W(37, 'then'), m8['two_one']), (gst - 0.15, m8['layup'])],
         hold(C_FIN, t0, gst - 0.15), passes('c8-numbers', 7, 99, t0, gst, GOLD) + [ring('X5', S(37), W(37, 'then'), WHITE, 1.0, True)],
         [pin('X5', 'MAKE HIM COMMIT', S(37) + 0.1, W(37, 'then') - 0.1, 'white'), pin('O2', 'THEN PASS · LAYUP', W(37, 'then'), gst - 0.15, 'gold')], maxv=1.12)
    mr = M['m-rush']
    clip('08-home', gst - 0.15, t1, 'c9-entry', [(gst - 0.15, M['c9-entry']['cross'] + 1.0), (t1, M['c9-entry']['halfcourt'] + 0.6)], hold(C_FRONT, gst - 0.15, t1),
         [ring('X5', gst, t1, WHITE, 1.0)], [pin('X5', 'STAYS HOME', gst, W(37, 'keep') - 0.1, 'white'), pin('O2', 'KEEP ATTACKING · UNDER CONTROL', W(37, 'keep'), t1, 'gold')], maxv=1.12)

    # =========================================================================================== CH9 HALF-COURT ENTRY
    cut['ch9'] = t0 = chcut(9)
    chapter(9, t0, 'FIBA rules')
    t1 = nxt(40)
    m9 = M['c9-entry']
    gc9, gd9 = W(39, 'center'), W(39, 'dribbler')
    clip('09-rules', t0, t1, 'c9-entry', [(t0, m9['across_c']), (gd9, m9['centre'] - 0.8), (t1, m9['centre'] + 0.5)], [key(t0, C_PRESS), key(gc9 - 0.3, C_MID), key(t1, C_MID)],
         [hline(14.0, gc9, t1, GOLD, 0.16, 0.95), ftext('BACKCOURT', -6.0, 16.2, gc9, t1, 0.55), ftext('FRONTCOURT', -6.0, 11.8, gc9, t1, 0.55),
          ring('O2', gd9, t1, GOLD, 1.05, True)],
         [pin('O2', '8 SECONDS', W(39, 'Eight'), gc9 - 0.1, 'gold'), pin('O2', 'BOTH FEET AND THE BALL', W(39, 'both'), t1, 'gold')], maxv=1.0)
    item('caption', W(39, 'Eight'), gc9 - 0.1, text='8 SECONDS TO THE FRONTCOURT')   # V2 SYS-7: rule reference kept once (last caption)
    item('caption', gc9, gd9 - 0.1, text='THE CENTER LINE IS BACKCOURT')
    item('caption', gd9, t1 + 0.1, text='FRONTCOURT = BOTH FEET AND THE BALL', sub='FIBA Art. 28')
    t0, t1 = t1, nxt(41)
    gso = W(40, 'So')
    clip('09-back', t0, gso - 0.15, 'c9-entry', [(t0, m9['centre'] + 0.5), (gso - 0.15, m9['halfcourt'])], hold(C_MID, t0, gso - 0.15),
         [hline(14.0, t0, gso, GOLD, 0.16, 0.95)], [pin('O2', 'NO WAY BACK', S(40) + 0.6, gso - 0.15, 'white')], maxv=1.0)
    item('caption', S(40), gso - 0.1, text='THE BALL CANNOT GO BACK TO THE BACKCOURT', sub='FIBA Art. 30')
    clip('09-sideline', gso - 0.15, t1, 'c1-recog', [(gso - 0.15, m1['sideline'] + 0.8), (t1, m1['closely'] + 0.2)], hold(C_TRAP, gso - 0.15, t1),
         [hline(14.0, gso, t1, RED, 0.12, 0.9, 3.5, 7.5), route('O1', m1['sideline'], m1['trap'], gso, t1, RED, True),
          trap_area('c1-recog', m1['trap'] + 0.3, W(40, 'trap') - 0.3, t1, 'X1', 'X4')],
         [pin('O1', 'NOT ON THE SIDELINE · NOT INTO A TRAP', W(40, 'cross'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, chcut(10)
    gnoa, gdo = W(41, 'No'), W(41, 'Do')
    clip('09-adv', t0, gnoa - 0.15, 'c8-numbers', [(t0, m8['attack']), (gnoa - 0.15, m8['three_two'] + 0.2)], [key(t0, C_DEEP), key(gnoa - 0.15, C_FIN)],
         passes('c8-numbers', 6, 99, t0, gnoa, GOLD) + [band(['O2', 'O1', 'O5'], W(41, 'Advantage') - 0.1, gnoa, GOLD, 0.16)],
         [pin('O2', 'ADVANTAGE: ATTACK', W(41, 'Advantage'), gnoa - 0.15, 'gold')], maxv=1.12)
    clip('09-slow', gnoa - 0.15, gdo - 0.15, 'c9-entry', [(gnoa - 0.15, m9['halfcourt'] - 0.4), (gdo - 0.15, DUR['c9-entry'] - 0.2)], hold(C_FRONT, gnoa - 0.15, gdo - 0.15),
         [band(DEF, gnoa, gdo, WHITE, 0.14)], [pin('O2', 'NO ADVANTAGE: SLOW DOWN · RUN YOUR OFFENSE', W(41, 'Slow') - 0.2, gdo - 0.15, 'gold')], maxv=1.12)
    clip('09-rush', gdo - 0.15, t1, 'm-rush', [(gdo - 0.15, mr['shot'] - 0.8), (t1, mr['shot_in'] + 0.2)], hold(C_DEEP, gdo - 0.15, t1),
         [ring('O3', gdo, t1, RED, 1.05)], [pin('O3', 'DO NOT RUSH A SHOT', gdo, t1, 'red')], maxv=1.0)

    # =========================================================================================== CH10 COMMON MISTAKES
    cut['ch10'] = chcut(10)
    chapter(10, cut['ch10'], 'Mistake → correct execution')
    #  line, fix word (None = no fix sentence), bad play, bad event, bad caption, red rings, good play, good start, fix caption, gold rings, camera
    MI = [(43, None, 'c1-recog', M['c1-recog']['trap_coming'] + 0.4, 'ADVANCING WITHOUT READING THE PRESS', ['O1'], None, 0, '', [], C_PRESS),
          (44, 'Pass', 'c1-recog', M['c1-recog']['trap'] + 0.4, 'DRIBBLING INTO THE TRAPPING AREA', ['O1'],
           'c5-early', M['c5-early']['sideline'] + 0.6, 'PASS BEFORE IT CLOSES', ['O3'], C_TRAPW),
          (45, 'Put', 'm-outside', M['m-outside']['trap'] + 0.4, 'NOBODY IN THE MIDDLE', ['O1', 'O2'],
           'c8-numbers', M['c8-numbers']['sideline'] + 0.8, 'A PLAYER BEHIND THE FIRST DEFENDER', ['O3'], C_PRESS),
          (46, 'Move', 'm-passive', M['m-passive']['steal_c'] + 0.3, 'PASSIVE TEAMMATES · NO WINDOW', ['O3', 'O4'],
           'c7-trapped', M['c7-trapped']['closed'], 'MOVE · GIVE THE BALL A WINDOW', ['O3', 'O4', 'O5'], C_TRAPW),
          (47, 'Find', 'm-behind', M['m-behind']['steal_c'] + 0.2, 'STANDING RIGHT BEHIND A DEFENDER', ['O3'],
           'c4-seam', M['c4-seam']['seam'] + 0.2, 'FIND THE SEAM', ['O3'], C_TRAPW),
          (48, 'Take', 'm-diag', M['m-diag']['steal_c'] + 0.3, 'FORCING THE DIAGONAL PASS', ['O1'],
           'c6-onemore', M['c6-onemore']['onemore'] - 0.6, 'THE SAFE PASS FIRST', ['O3'], C_TRAPW),
          (49, None, 'm-long', M['m-long']['steal_c'] + 0.3, 'IGNORING THE DEEP SAFETY · HIS STEAL', ['X5'], None, 0, '', [], C_PRESS),
          (50, None, 'm-rush', M['m-rush']['shot_in'] + 0.3, 'RUSHING AFTER THE PRESS · CONTESTED SHOT', ['O3'], None, 0, '', [], C_DEEP)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = r3(cut['ch10'] + 2.4) if i == 0 else nxt(k)
        if i == 0:
            clip('10-card', cut['ch10'], a, 'c2-align', [(cut['ch10'], 0.0), (a, 0.6)], hold(C_PRESS, cut['ch10'], a), maxv=0.3)
        b = nxt(k + 1) if k < 50 else chcut(11)
        gc = r3(W(k, cw) - 0.15) if cw else b
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, cm), key(gc, cm)],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        if good:
            clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, cm), key(b, cm)],
                 passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
            item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
            item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH11 GAME SITUATIONS
    cut['ch11'] = t0 = chcut(11)
    chapter(11, t0, 'Game speed · then the tactical replay')
    pp = {k: M[k] for k in ('p1', 'p2', 'p3')}
    t1 = r3(S(52) - 0.2)
    clip('11-card', t0, t1, 'p1', [(t0, 0.0), (t1, 0.6)], hold(C_PRESS, t0, t1), lines131(t0 + 0.6, t1, 0.14), maxv=0.3)
    GSEND = {'p1': pp['p1']['layup_in'] + 0.3, 'p2': pp['p2']['halfcourt'] + 0.5, 'p3': pp['p3']['halfcourt'] + 0.45}
    FOLLOW = {'p1': [(0.85, C_BACK), (pp['p1']['seam'], C_PRESS), (pp['p1']['forward'], C_DEEP), (pp['p1']['three_two'] - 0.6, C_FIN)],
              'p2': [(0.85, C_BACK), (pp['p2']['across'], C_PRESS), (pp['p2']['late'] + 1.0, C_MID)],
              'p3': [(0.85, C_BACK), (pp['p3']['trap'] - 0.8, C_TRAPW), (pp['p3']['forward'], C_PRESS), (pp['p3']['broken'] + 1.4, C_MID)]}
    REPLAY = {}
    for n, (pk, kl, ka) in enumerate([('p1', 52, 53), ('p2', 54, 55), ('p3', 56, 57)]):
        st, gend = r3(S(kl) - 0.2), r3(S(ka) - 0.25)
        gs0 = 0.85
        pe = min(GSEND[pk], gs0 + 1.12 * (gend - st))
        spd = (pe - gs0) / (gend - st)
        g_of = lambda pt, st=st, gs0=gs0, spd=spd: st + (pt - gs0) / spd
        clip(f'11-live{n + 1}', st, gend, pk, [(st, gs0), (gend, pe)], [key(max(st, g_of(pt)), c) for pt, c in FOLLOW[pk]] + [key(gend, FOLLOW[pk][-1][1])], [], [], maxv=1.12)
        item('badge', S(kl) + 0.4, gend, text=f'POSSESSION {n + 1} · GAME SPEED')
        REPLAY[pk] = (gend, nxt(ka + 1) if ka < 57 else chcut(12) if NCH > 11 else r3(S(58) - 0.2))
    # possession 1 replay
    a, b = REPLAY['p1']
    q = pp['p1']
    gm = r3(W(53, 'Three') - 0.15)
    ov = passes('p1', 0, 99, a, b, GOLD)
    pins = [pin('X1', 'THE SWING MOVES X1', a + 0.1, W(53, 'middle') - 0.1, 'white'), pin('O3', 'SEAM CATCH', W(53, 'middle'), W(53, 'faces') - 0.1, 'gold'),
            pin('O3', 'FACE UP · FORWARD', W(53, 'faces'), gm - 0.1, 'gold'), pin('O5', '3 v 2', gm, W(53, 'Layup') - 0.1, 'gold'), pin('O5', 'LAYUP', W(53, 'Layup'), b, 'gold')]
    clip('11-replay1a', a, gm, 'p1', [(a, q['back'] - 0.3), (W(53, 'middle'), q['seam'] - 0.2), (W(53, 'faces'), q['seam_c'] + 0.2), (W(53, 'passes'), q['forward']), (gm, q['forward_c'] + 0.3)],
         [key(a, C_BACK), key(W(53, 'middle'), C_PRESS), key(gm, C_PRESS)], ov, pins, maxv=1.12)
    clip('11-replay1b', gm, b, 'p1', [(gm, q['three_two'] - 0.5), (W(53, 'Layup'), q['two_one_c']), (b, q['layup_in'] + 0.3)],
         [key(gm, C_FIN), key(b, push(C_FIN, 0.95), 'linear')], ov, pins, maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # possession 2 replay
    a, b = REPLAY['p2']
    q = pp['p2']
    ov = passes('p2', 0, 99, a, b, GOLD) + [trap_area('p2', q['back'] - 0.2, a, W(55, 'across') - 0.1, 'X1', 'X4')]
    pins = [pin('O1', 'BACK BEFORE THE TRAP CLOSES', a + 0.1, W(55, 'across') - 0.1, 'gold'), pin('O2', 'ACROSS · WEAK SIDE', W(55, 'across'), W(55, 'late') - 0.6, 'gold'),
            pin('X1', 'THE PRESS ARRIVES LATE', W(55, 'late') - 0.5, b, 'white')]
    clip('11-replay2', a, b, 'p2', [(a, q['sideline'] + 0.2), (W(55, 'back'), q['back'] - 0.1), (W(55, 'across'), q['across']), (W(55, 'late'), q['late']), (b, q['halfcourt'] - 0.4)],
         [key(a, C_TRAPW), key(W(55, 'across'), C_REV), key(W(55, 'late'), C_PRESS), key(b, C_PRESS)], ov, pins, maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # possession 3 replay
    a, b = REPLAY['p3']
    q = pp['p3']
    gno = r3(W(57, 'No') - 0.15)
    ov = passes('p3', 0, 99, a, b, GOLD) + [trap_area('p3', q['trap'] + 0.3, a, W(57, 'Pass') - 0.1, 'X1', 'X4')]
    pins = [pin('O1', 'THE TRAP CLOSES', a + 0.1, W(57, 'Pivot') - 0.1, 'red'), pin('O1', 'PIVOT · BALL HIGH', W(57, 'Pivot'), W(57, 'three') - 0.1, 'gold'),
            pin('O3', 'THREE WINDOWS', W(57, 'three'), W(57, 'Pass') - 0.1, 'gold'), pin('O3', 'MIDDLE · THEN FORWARD', W(57, 'Pass'), gno - 0.1, 'gold'),
            pin('O2', 'NO NUMBERS · SET UP', gno, b, 'gold')]
    clip('11-replay3a', a, gno, 'p3', [(a, q['trap'] - 0.4), (W(57, 'Pivot'), q['pivot']), (W(57, 'three'), q['pivot'] + 0.5), (W(57, 'Pass'), q['over']), (W(57, 'forward'), q['forward']),
                                       (gno, q['forward_c'] + 0.3)], [key(a, C_TRAP), key(W(57, 'Pass'), C_TRAPW), key(gno, C_PRESS)],
         ov + [ring('O4', W(57, 'three'), W(57, 'Pass'), GOLD, 1.0, True), ring('O3', W(57, 'three'), W(57, 'Pass'), GOLD, 1.0, True), ring('O5', W(57, 'three'), W(57, 'Pass'), GOLD, 1.0, True)],
         pins, maxv=1.12)
    clip('11-replay3b', gno, b, 'p3', [(gno, q['cross'] - 0.2), (W(57, 'sets'), q['setup'] - 0.4), (b, q['setup'] + 1.4)], [key(gno, C_MID), key(b, C_FRONT)],
         ov + [band(DEF, gno, b, WHITE, 0.14)], pins, maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')

    # =========================================================================================== SUMMARY + OUTRO
    t0 = b
    cut['summary'] = r3(S(58) - 0.1)
    t1 = nxt(59)
    clip('12-summary', t0, t1, 'p1', [(t0, 1.4), (t1, 15.0)], [key(t0, C_SUM), key(t1, push(C_SUM, 0.97), 'linear')], maxv=1.0)
    item('summary', cut['summary'], t1 + 0.3, heading='BREAK THE 1-3-1 · SEVEN KEYS', items=[
        {'text': 'RECOGNIZE THE PRESS', 'at': r3(W(58, 'Recognize') - 0.1)}, {'text': 'ORGANIZE BEFORE YOU ENTER', 'at': r3(W(58, 'Organize') - 0.1)},
        {'text': 'MOVE THE FIRST DEFENDER', 'at': r3(W(58, 'Move') - 0.1)}, {'text': 'LIVE IN THE GAPS', 'at': r3(W(58, 'Live') - 0.1)},
        {'text': 'AVOID THE SIDELINE · REVERSE', 'at': r3(W(58, 'Avoid') - 0.1)}, {'text': 'READ THE NUMBERS', 'at': r3(W(58, 'Read') - 0.1)},
        {'text': 'ENTER UNDER CONTROL', 'at': r3(W(58, 'enter', 1) - 0.1)}])
    t0 = t1
    cut['outro'] = r3(W(59, 'E2A') - 0.4)
    t1 = cut['outro']
    m3s = M['c3-swing']
    clip('12-passes', t0, t1, 'c3-swing', [(t0, m3s['back'] - 0.3), (t1, m3s['across_c'] + 0.4)], [key(t0, C_REV), key(t1, push(C_REV, 0.95), 'linear')],
         passes('c3-swing', 0, 9, t0, t1, GOLD), [pin('O2', 'PATIENCE AND PASSES', W(59, 'Beat'), t1, 'gold')], maxv=1.0)
    item('caption', S(59), t1 + 0.2, text='BEAT THE PRESS WITH PATIENCE AND PASSES')
    clip('12-end', t1, END, 'p1', [(t1, DUR['p1'] - 0.01), (END, DUR['p1'])], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch10'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 1-3-1 THREE-QUARTER PRESS'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # V2 SYS-7 (13 Dec 2026, owner QA; same block as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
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

    shots.sort(key=lambda x: x['at'])        # E2ALearn picks the shot by order: keep it sorted by start (E2AL-035 gotcha)
    ep = {'id': 'e2al-049-breaking-131-three-quarter-press', 'title': 'E2A LEARN 049 - Breaking the 1-3-1 Three-Quarter Court Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'PRESS': C_PRESS, 'BACK': C_BACK, 'PICK': C_PICK, 'TRAP': C_TRAP, 'TRAPW': C_TRAPW, 'SEAMW': C_SEAMW, 'REV': C_REV, 'DEEP': C_DEEP, 'MID': C_MID, 'FRONT': C_FRONT, 'FIN': C_FIN}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al049.fit.words.json'))
    ap.add_argument('--voice', default='e2al049/voice.wav')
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
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))

