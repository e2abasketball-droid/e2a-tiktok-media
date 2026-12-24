#!/usr/bin/env python3
"""E2A LEARN 026 - Breaking a 1-2-2 Full-Court Press (E2AL-026). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Offence view of E2AL-025 "The 1-2-2 Full-Court Press": the defenders run the E2AL-025 rules (learn/lib/press122.py,
through the offence kit learn/lib/pb122.py), labels D1-D5, the three lines shown as ring (D1) + two bands (wings, deep).
Plays: plays.py (22 plays, all validators green).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al026.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 11 plays the possession at game speed from "Watch it at game speed."
through the long pause, then a tactical replay under the description line. Chapter 12: MISTAKE #N, then CORRECT
EXECUTION, split on the pause between the error and its fix.

  python3 learn/episodes/E2AL-026/_gen-e2al026.py --voice e2al026/mix.final.wav --out /tmp/e2al26/props.json [--meta M.json]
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
PL = {k.replace('e2al26-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Recognizing the 1-2-2 press', 'Initial offensive alignment', 'Creating multiple inbound options',
            'Attacking the first defensive line', 'Using the middle of the court', 'Passing between defensive lines', 'Ball reversal',
            'Avoiding sideline traps', 'Attacking the back line', 'Creating numerical advantages', 'Common mistakes', 'Key takeaways']
CH_LINE = [1, 4, 8, 11, 14, 17, 20, 24, 27, 30, 33, 40, 47]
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


C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_BACK = fc_cam((-7.6, 7.6, 12.6, 29.2))                       # inbound end, first catch, first dribbles
C_MID = fc_cam((-7.6, 7.6, 5.0, 26.0))
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 19.0))
C_FIN = fc_cam((-6.8, 6.8, -0.3, 13.0), pitch=50)              # the finish: tighter on the attacked basket
C_ACT = fc_cam((-2.0, 7.6, 11.0, 26.6), pitch=50)               # right side of the backcourt (run and jump side)
C_CATCH = fc_cam((0.0, 6.8, 17.5, 28.9), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))   # the catch zone, close
C_INB = fc_cam((-3.0, 7.0, 19.0, 29.2), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))    # inbounder + receivers
C_FULL_P, C_BACK_P, C_ACT_P, C_MID_P = panel(C_FULL), panel(C_BACK), panel(C_ACT), panel(C_MID)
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

    END = r3(Ee(49) + 3.6)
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


    # 1-2-2 picture: X1 ring + the two bands of the second and the back line (E2AL-025 convention)
    def lines3(fr, to, op=0.18, color=WHITE):
        return [ring('X1', fr, to, color, 1.0), band(['X2', 'X3'], fr, to, color, op), band(['X4', 'X5'], fr, to, color, op)]

    def gaps(play, t, fr, to, color=GOLD):
        """open spaces behind the first and the second line at play time t (the gaps the offence wants)"""
        y1 = (pos(play, 'X1', t)[1] + (pos(play, 'X2', t)[1] + pos(play, 'X3', t)[1]) / 2) / 2
        y2 = ((pos(play, 'X2', t)[1] + pos(play, 'X3', t)[1]) / 2 + max(pos(play, 'X4', t)[1], pos(play, 'X5', t)[1])) / 2
        return [space(0.3, y1, fr, to, 1.1, color=color), space(0.3, y2, fr + 0.25, to, 1.1, color=color)]

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    m2 = M['c2-shape']
    clip('00-intro', t0, g0 - 0.2, 'c3-align', [(t0, 0.0), (g0 - 0.2, 2.6)], [key(0, C_INTRO), key(g0 - 0.2, C_FULL_P)], [], [], maxv=0.9)
    clip('00-lines', g0 - 0.2, t1, 'c2-shape', [(g0 - 0.2, 0.0), (W(0, 'Beat'), m2['inbound'] - 0.2), (t1, m2['catch'] + 0.6)],
         [key(g0 - 0.2, C_FULL_P), key(W(0, 'Beat'), C_BACK), key(t1, push(C_BACK, 0.96), 'linear')],
         [ring('X1', W(0, 'One'), t1, GOLD, 1.0), band(['X2', 'X3'], W(0, 'two') - 0.1, t1, GOLD, 0.22), band(['X4', 'X5'], W(0, 'two', 1) - 0.1, t1, GOLD, 0.22)],
         [pin('X1', '1', W(0, 'One'), W(0, 'Beat') - 0.1, 'gold', 34), pin('X3', '2', W(0, 'two'), W(0, 'Beat') - 0.1, 'gold', 34),
          pin('X5', '2', W(0, 'two', 1), W(0, 'Beat') - 0.1, 'gold', 34)], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING A 1-2-2', 'FULL-COURT PRESS'],
         sub='Beat the lines, not the players.', code='E2AL-026')
    item('caption', W(0, 'One'), W(0, 'Beat') - 0.1, text='ONE FRONT, TWO MIDDLE, TWO DEEP')  # V2 SYS-7 reading time (was 8 words in 3.2 s)
    item('caption', W(0, 'Beat'), t1 + 0.2, text='BEAT THE LINES, NOT THE PLAYERS')

    # =========================================================================================== CH1 INTRODUCTION
    t0 = cut['ch1']
    chapter(1, t0, 'The offense view')  # V2 C-026-2: no episode number, US spelling
    t1 = nxt(3)
    clip('01-025', t0, t1, 'c2-shape', [(t0, 0.0), (W(2, 'Now'), m2['catch']), (t1, m2['trap'] + 0.6)], hold(C_BACK, t0, t1),
         lines3(t0 + 0.4, W(2, 'Now')) + [trap_area('c2-shape', m2['trap'] + 0.2, W(2, 'Now'), t1, 'X1', 'X3')],
         [pin('O1', 'NOW WE ATTACK IT', W(2, 'Now') + 0.2, t1, 'gold')], maxv=0.9)
    item('caption', S(2), W(2, 'Now') - 0.1, text='THE 1-2-2 FULL-COURT PRESS')  # V2 C-026-2 (SYS-11): title, not the episode number
    t0, t1 = t1, chcut(2)
    pp = M['p1']
    clip('01-principles', t0, t1, 'p1', [(t0, 1.0), (t1, pp['diagonal_c'] + 0.4)], hold(C_MID_P, t0, t1),
         passes('p1', 0, 9, t0, t1, GOLD), [], maxv=0.9)
    item('caption', S(3), W(3, 'Use') - 0.1, text='NO SINGLE PLAY TO MEMORIZE')
    item('point', W(3, 'Use') - 0.1, t1 + 0.2, heading='Principles', items=[
        {'text': 'Spacing', 'at': r3(W(3, 'spacing') - 0.05)}, {'text': 'The middle', 'at': r3(W(3, 'middle') - 0.05)},
        {'text': 'Ball reversal', 'at': r3(W(3, 'ball') - 0.05)}, {'text': 'Passes between the lines', 'at': r3(W(3, 'passes') - 0.05)},
        {'text': 'Read, then choose', 'at': r3(W(3, 'Read') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH2 RECOGNIZING
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Count the lines')
    t1 = nxt(6)
    clip('02-shape', t0, t1, 'c3-align', [(t0, 0.0), (t1, 4.6)], [key(t0, C_BACK), key(W(5, 'Two', 1) - 0.4, C_MID), key(t1, C_MID)],
         [ring('X1', W(5, 'One'), t1, GOLD, 1.0), band(['X2', 'X3'], W(5, 'Two') - 0.1, t1, GOLD, 0.22), band(['X4', 'X5'], W(5, 'Two', 1) - 0.1, t1, GOLD, 0.22)],
         [pin('X1', 'D1 · THE POINT', W(5, 'One'), t1, 'gold'), pin('X2', 'D2 · WING', W(5, 'wings'), t1, 'gold'), pin('X3', 'D3 · WING', W(5, 'wings') + 0.1, t1, 'gold'),
          pin('X4', 'D4 · DEEP', W(5, 'deep'), t1, 'gold'), pin('X5', 'D5 · DEEP', W(5, 'deep') + 0.1, t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(7)
    clip('02-plan', t0, t1, 'c2-shape', [(t0, m2['inbound'] - 0.3), (W(6, 'push'), m2['sideline']), (W(6, 'trap'), m2['trap'] - 0.4), (t1, m2['trap'] + 1.0)],
         hold(C_BACK, t0, t1), passes('c2-shape', 0, 3, t0, t1, WHITE) + [route('O1', m2['sideline'], m2['trap'], W(6, 'push') - 0.1, t1, RED, True),
                                                                       trap_area('c2-shape', m2['trap'] + 0.3, W(6, 'trap'), t1, 'X1', 'X3')],
         [pin('O1', 'FIRST PASS ALLOWED', W(6, 'allow'), W(6, 'push') - 0.1, 'white'), pin('O1', 'TO THE SIDELINE', W(6, 'push'), W(6, 'trap') - 0.1, 'white'),
          pin('X3', 'TRAP · D1 + WING', W(6, 'trap'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, chcut(3)
    clip('02-count', t0, t1, 'c3-align', [(t0, 4.6), (t1, 5.0)], hold(C_MID, t0, t1),
         lines3(t0, t1, 0.2) + gaps('c3-align', 4.8, W(7, 'space') - 0.1, t1),
         [pin('X1', 'LINE 1', S(7), t1, 'white'), pin('X3', 'LINE 2', S(7) + 0.3, t1, 'white'), pin('X5', 'LINE 3', S(7) + 0.6, t1, 'white')], maxv=0.2)
    item('caption', W(7, 'space'), t1 + 0.1, text='THE BALL GOES BEHIND EACH LINE')

    # =========================================================================================== CH3 ALIGNMENT
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Five players · five spaces')
    t1 = nxt(10)
    clip('03-align', t0, t1, 'c3-align', [(t0, 0.0), (t1, 5.0)], [key(t0, C_FULL), key(W(9, 'inbounder') - 0.4, C_MID), key(t1, C_MID)],
         [ring('O4', W(9, 'inbounder'), t1, GOLD, 1.0), ring('O1', W(9, 'receivers'), t1, GOLD, 1.0), ring('O2', W(9, 'receivers'), t1, GOLD, 1.0),
          ring('O3', W(9, 'middle'), t1, GOLD, 1.0, True), ring('O5', W(9, 'deep'), t1, GOLD, 1.0)],
         [pin('O4', 'INBOUNDER', W(9, 'inbounder'), t1, 'gold'), pin('O1', 'HIGH · WIDE', W(9, 'high'), t1, 'gold'), pin('O2', 'HIGH · WIDE', W(9, 'high') + 0.1, t1, 'gold'),
          pin('O3', 'BETWEEN LINES 1 AND 2', W(9, 'between'), t1, 'gold'), pin('O5', 'DEEP · STRETCH', W(9, 'stretch') - 0.3, t1, 'gold')], maxv=0.5)
    item('caption', S(9), W(9, 'inbounder') - 0.1, text='FIVE PLAYERS · FIVE SPACES')
    t0, t1 = t1, chcut(4)
    clip('03-why', t0, t1, 'c3-align', [(t0, 5.0), (t1, 5.0)], hold(C_MID, t0, t1),
         [lane('O1', 'O2', W(10, 'Width'), W(10, 'Depth') - 0.1, WHITE), ring('O5', W(10, 'Depth'), W(10, 'middle') - 0.1, GOLD, 1.0, True),
          ring('X4', W(10, 'Depth'), W(10, 'middle') - 0.1, WHITE, 1.0), ring('O3', W(10, 'middle'), t1, GOLD, 1.0, True),
          lane('O4', 'O3', W(10, 'way'), t1)],
         [pin('O1', 'WIDTH: TRAPPERS APART', W(10, 'Width'), W(10, 'Depth') - 0.1, 'gold'), pin('O5', 'DEPTH: THE DEEP STAY HOME', W(10, 'Depth'), W(10, 'middle') - 0.1, 'gold'),
          pin('O3', 'A WAY THROUGH', W(10, 'middle'), t1, 'gold')], maxv=0.1)

    # =========================================================================================== CH4 INBOUND OPTIONS
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'FIBA Art. 17 · five seconds')
    t1 = nxt(13)
    m4 = M['c4-two']
    clip('04-two', t0, t1, 'c4-two', [(t0, 0.0), (W(12, 'Two'), m4['read'] - 0.3), (W(12, 'He'), m4['inbound'] - 0.1), (t1, DUR['c4-two'] - 0.2)],
         hold(C_INB, t0, t1), passes('c4-two', 0, 9, W(12, 'He'), t1, GOLD) + [ring('X1', S(12), W(12, 'Two'), WHITE, 1.0)],
         [pin('X1', 'ONE SIDE ONLY', S(12) + 0.3, W(12, 'He') - 0.1, 'white'), pin('O1', 'OPTION 1', W(12, 'Two'), W(12, 'He') - 0.1, 'gold'),
          pin('O2', 'OPTION 2', W(12, 'two', 1), W(12, 'open') - 0.25, 'gold'), pin('O2', 'OPTION 2 · OPEN', W(12, 'open') - 0.2, t1, 'gold')], maxv=0.8)  # V2 C-026-3: one after the other (two pins on O2 read 'C OPEN 2')
    t0, t1 = t1, chcut(5)
    m4o = M['c4-options']
    gf = W(13, 'Five')
    clip('04-options', t0, t1, 'c4-options', [(t0, 0.0), (W(13, 'inbounder'), m4o['flash'] - 0.2), (W(13, 'hands'), m4o['inbound']), (gf, m4o['catch'] + 0.3),
                                              (t1, DUR['c4-options'])], hold(C_INB, t0, t1),
         passes('c4-options', 0, 9, W(13, 'passes'), t1, GOLD) + [ring('O3', S(13), W(13, 'long') - 0.1, GOLD, 1.0, True), ring('O5', W(13, 'long'), W(13, 'inbounder'), GOLD, 1.0, True),
                                                               route('O4', 0.4, m4o['inbound'] - 0.3, W(13, 'After'), t1, GOLD)],
         [pin('O3', 'MIDDLE FLASH', W(13, 'middle'), W(13, 'long') - 0.1, 'gold'), pin('O5', 'LONG OPTION', W(13, 'long'), W(13, 'inbounder') - 0.1, 'gold'),
          pin('O4', 'FAKE · AWAY FROM THE HANDS', W(13, 'fakes'), gf - 0.1, 'gold'), pin('O4', 'RUN THE BASELINE', W(13, 'After'), t1, 'white')], maxv=0.6)
    item('caption', gf - 0.15, W(13, 'After') - 0.1, text='FIVE SECONDS')  # V2 SYS-7: 1.1 s on screen, now 2 words (Art. 17 stays on the next caption)
    item('caption', W(13, 'After'), t1 + 0.1, text='AFTER A MADE BASKET HE MAY RUN THE BASELINE', sub='FIBA Art. 17')

    # =========================================================================================== CH5 FIRST LINE
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Back · then across')
    t1 = nxt(16)
    m5 = M['c5-swing']
    clip('05-come', t0, t1, 'c5-swing', [(t0, 0.3), (W(15, 'point'), m5['catch'] + 0.1), (W(15, 'Do'), m5['back'] - 0.2), (t1, m5['back'] + 0.1)],
         hold(C_BACK, t0, t1), passes('c5-swing', 0, 1, t0, t1, WHITE) + [ring('X1', W(15, 'point'), t1, WHITE, 1.0), ring('X3', W(15, 'wing'), t1, WHITE, 1.0)],
         [pin('X1', 'COMING', W(15, 'come') - 0.1, t1, 'white'), pin('O1', 'DO NOT WAIT', W(15, 'Do'), t1, 'gold')], maxv=0.7)
    t0, t1 = t1, chcut(6)
    clip('05-swing', t0, t1, 'c5-swing', [(t0, m5['back'] + 0.1), (W(16, 'swing'), m5['across'] - 0.1), (W(16, 'The', 1), m5['across_c'] + 0.3), (t1, DUR['c5-swing'] - 0.4)],
         [key(t0, C_BACK), key(W(16, 'The', 1), C_BACK), key(t1, C_MID)], passes('c5-swing', 2, 9, t0, t1, GOLD) + [ring('X1', W(16, 'point'), W(16, 'first') - 0.1, WHITE, 1.0)],
         [pin('O4', 'BACK · NOW ON THE COURT', S(16) + 0.1, W(16, 'swing') - 0.1, 'gold'), pin('O2', 'SWING IT', W(16, 'swing'), W(16, 'first') - 0.1, 'gold'),
          pin('X1', 'CANNOT COVER BOTH', W(16, 'cannot') - 0.1, W(16, 'first') - 0.1, 'white'), pin('O2', 'LINE 1 BEATEN', W(16, 'first'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH6 THE MIDDLE
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'The weak spot of the press')
    t1 = nxt(19)
    m6 = M['c6-middle']
    clip('06-weak', t0, t1, 'c6-middle', [(t0, m6['middle_c'] - 0.3), (W(18, 'From'), m6['face']), (t1, m6['weak'] - 0.1)], hold(C_BACK, t0, t1),
         [ring('O3', S(18), t1, GOLD, 1.05, True), lane('O3', 'O2', W(18, 'both'), t1), lane('O3', 'O1', W(18, 'both') + 0.2, t1), lane('O3', 'O5', W(18, 'forward') - 0.1, t1)],
         [pin('O3', 'THE MIDDLE', S(18) + 0.2, W(18, 'From') - 0.1, 'gold'), pin('O3', 'BOTH SIDES · AND FORWARD', W(18, 'both'), t1, 'gold')], maxv=0.5)
    t0, t1 = t1, chcut(7)
    clip('06-flash', t0, t1, 'c6-middle', [(t0, m6['catch']), (W(19, 'commit'), m6['flash'] + 0.1), (W(19, 'Catch'), m6['middle_c']), (W(19, 'face'), m6['face']),
                                           (t1, m6['weak_c'] + 0.4)], hold(C_BACK, t0, t1),
         passes('c6-middle', 0, 9, W(19, 'Catch') - 0.6, t1, GOLD) + [route('O3', m6['flash'], m6['middle_c'], W(19, 'Flash') - 0.1, t1, GOLD), ring('X1', W(19, 'commit') - 0.2, W(19, 'Catch'), WHITE, 1.0)],
         [pin('X1', 'COMMITS TO THE BALL', W(19, 'commit') - 0.1, W(19, 'Catch') - 0.1, 'white'), pin('O3', 'CATCH', W(19, 'Catch'), W(19, 'pivot') - 0.1, 'gold'),
          pin('O3', 'PIVOT · FACE THE COURT', W(19, 'pivot'), t1, 'gold')], maxv=0.9)

    # =========================================================================================== CH7 BETWEEN THE LINES
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Behind one line · in front of the next')
    t1 = nxt(22)
    m7 = M['c7-gap']
    gn7 = W(21, 'Not')
    clip('07-gap', t0, t1, 'c7-gap', [(t0, 0.6), (gn7, m7['scan'] - 0.05), (W(21, 'passing'), m7['scan'] + 0.4), (t1, m7['scan'] + 0.8)], hold(C_ACT, t0, t1),
         lines3(t0, gn7, 0.16) + gaps('c7-gap', m7['gap'], W(21, 'gap') - 0.1, gn7) + [ring('O3', gn7, t1, RED, 1.0), ring('X2', gn7, t1, WHITE, 1.0)],
         [pin('O3', 'BEHIND A DEFENDER = NO LANE', gn7, W(21, 'passing') - 0.1, 'red'), pin('O3', 'FIND A PASSING LANE', W(21, 'passing'), t1, 'gold')], maxv=0.5)
    t0, t1 = t1, nxt(23)
    clip('07-scan', t0, t1, 'c7-gap', [(t0, m7['scan'] + 0.8), (W(22, 'show'), m7['hands']), (t1, m7['gap_c'] + 0.6)], hold(C_ACT, t0, t1),
         passes('c7-gap', 3, 4, W(22, 'show'), t1, GOLD) + [ring('X4', W(22, 'deep') - 0.2, W(22, 'show'), WHITE, 1.0), ring('X5', W(22, 'deep') - 0.2, W(22, 'show'), WHITE, 1.0),
                                                       route('O3', m7['scan'] + 0.8, m7['gap_c'], W(22, 'Look'), t1, GOLD)],
         [pin('O3', 'SCAN', S(22) + 0.2, W(22, 'Look') - 0.1, 'gold'), pin('O3', 'OVER THE SHOULDER', W(22, 'Look'), W(22, 'show') - 0.1, 'gold'),
          pin('O3', 'SHOW THE HANDS', W(22, 'show'), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, chcut(8)
    m7d = M['c7-diag']
    gdg = W(23, 'diagonal')
    clip('07-diag', t0, t1, 'c7-diag', [(t0, m7d['up']), (W(23, 'far'), m7d['shift'] + 0.6), (gdg, m7d['diagonal']), (W(23, 'teammate'), m7d['diagonal_c']), (t1, DUR['c7-diag'] - 0.6)],
         [key(t0, C_BACK), key(gdg - 0.3, C_MID), key(t1, C_MID)], passes('c7-diag', 0, 9, gdg - 0.2, t1, GOLD) +
         [band(['X4', 'X5'], W(23, 'back'), W(23, 'far'), WHITE, 0.22), space(-5.0, 13.4, W(23, 'far'), gdg, 1.3), ring('O2', W(23, 'far'), t1, GOLD, 1.0, True)],
         [pin('X5', 'BACK LINE SHIFTS', W(23, 'shifts') - 0.1, W(23, 'far') - 0.1, 'white'), pin('O2', 'FAR LANE OPENS', W(23, 'far'), gdg - 0.1, 'gold'),
          pin('O1', 'DIAGONAL · AHEAD OF HIM', gdg, t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH8 BALL REVERSAL
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Make them run the width')
    t1 = nxt(26)
    m8 = M['c8-reverse']
    clip('08-shift', t0, t1, 'c8-reverse', [(t0, m8['catch']), (W(25, 'Change'), m8['back'] - 0.2), (W(25, 'defense'), m8['across'] + 0.1), (t1, m8['across_c'] + 0.9)],
         [key(t0, C_BACK), key(t1, C_BACK)], passes('c8-reverse', 0, 9, W(25, 'Change'), t1, GOLD) +
         [band(DEF, S(25), W(25, 'Change'), WHITE, 0.14), space(-4.0, 21.6, W(25, 'defense'), t1, 1.4)],
         [pin('X3', 'SHIFTS TO THE BALL', S(25) + 0.2, W(25, 'Change') - 0.1, 'white'), pin('O2', 'WEAK SIDE', W(25, 'Change'), t1, 'gold'),
          pin('X1', 'RUNS THE WIDTH', W(25, 'run') - 0.1, t1, 'white')], maxv=0.9)
    t0, t1 = t1, chcut(9)
    clip('08-attack', t0, t1, 'c8-reverse', [(t0, m8['back'] - 0.4), (W(26, 'Quick'), m8['across_c']), (W(26, 'Attack'), m8['attack'] + 0.2), (t1, DUR['c8-reverse'] - 0.3)],
         [key(t0, C_BACK), key(W(26, 'Attack'), C_MID), key(t1, C_MID)], passes('c8-reverse', 0, 99, t0, t1, GOLD),
         [pin('O4', 'BACK', S(26), W(26, 'across') - 0.1, 'gold'), pin('O2', 'ACROSS', W(26, 'across'), W(26, 'Attack') - 0.1, 'gold'),
          pin('O2', 'ATTACK RIGHT AWAY', W(26, 'Attack'), t1, 'gold')], maxv=1.12)

    # =========================================================================================== CH9 SIDELINE TRAPS
    cut['ch9'] = t0 = chcut(9)
    chapter(9, t0, 'The sideline is a sixth defender')
    t1 = nxt(29)
    m9d = M['c9-dribble']
    clip('09-sixth', t0, t1, 'c9-dribble', [(t0, m9d['catch']), (W(28, 'Do'), m9d['trap_coming'] + 0.4), (t1, m9d['closely'] + 0.4)], hold(C_ACT, t0, t1),
         [ftext('SIDELINE', 6.9, 20.0, S(28), t1, 0.5, RED), route('O1', m9d['sideline'], m9d['trap'], W(28, 'Do'), t1, RED, True),
          trap_area('c9-dribble', m9d['trap'] + 0.3, W(28, 'corner'), t1, 'X1', 'X3')],
         [pin('O1', 'THE SIXTH DEFENDER', W(28, 'sixth'), W(28, 'Do') - 0.1, 'red'), pin('O1', 'NO DRIBBLE INTO THE CORNER', W(28, 'Do'), t1, 'red')], maxv=1.0)
    t0 = t1
    m9e, m9t = M['c9-early'], M['c9-trapped']
    t1 = r3(W(29, 'If') - 0.15)
    clip('09-early', t0, t1, 'c9-early', [(t0, m9e['sideline'] + 0.4), (W(29, 'Pass') + 0.2, m9e['early']), (t1, m9e['early_c'] + 0.6)], hold(C_ACT, t0, t1),
         passes('c9-early', 0, 9, t0, t1, GOLD) + [ring('O3', t0, t1, GOLD, 1.0, True)], [pin('O1', 'PASS BEFORE IT CLOSES', W(29, 'Pass'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, chcut(10)
    clip('09-trapped', t0, t1, 'c9-trapped', [(t0, m9t['trap'] - 0.3), (W(29, 'Pivot'), m9t['pivot']), (W(29, 'outlet'), m9t['outlet'] + 0.2), (t1, m9t['weak_c'] + 0.5)],
         [key(t0, C_ACT), key(W(29, 'outlet') + 0.6, C_BACK), key(t1, C_BACK)],
         passes('c9-trapped', 3, 9, W(29, 'outlet') - 0.3, t1, GOLD) + [trap_area('c9-trapped', m9t['trap'] + 0.3, t0, W(29, 'outlet'), 'X1', 'X3')],
         [pin('O1', 'STAY CALM', W(29, 'stay'), W(29, 'Pivot') - 0.1, 'gold'), pin('O1', 'PIVOT AWAY · BALL HIGH', W(29, 'Pivot'), W(29, 'outlet') - 0.1, 'gold'),
          pin('O4', 'OUTLET', W(29, 'outlet'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH10 BACK LINE
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Make the deep defenders decide')
    t1 = nxt(32)
    ms = M['c10-step']
    clip('10-decide', t0, t1, 'c10-step', [(t0, ms['catch']), (W(31, 'Catch'), ms['gap']), (W(31, 'both'), ms['gap_c'] + 0.1), (t1, ms['decide'])], hold(C_MID, t0, t1),
         passes('c10-step', 0, 1, W(31, 'Catch') - 0.3, t1, GOLD) + [band(['X4', 'X5'], S(31), t1, WHITE, 0.22), ring('O3', W(31, 'Catch'), t1, GOLD, 1.0, True)],
         [pin('X5', 'GUARD HALF COURT', S(31) + 0.3, W(31, 'Catch') - 0.1, 'white'), pin('O3', 'PAST THE SECOND LINE', W(31, 'past'), W(31, 'both') - 0.1, 'gold'),
          pin('X5', 'DECIDE?', W(31, 'both'), t1, 'white')], maxv=0.8)
    t0, t1 = t1, r3(W(32, 'If', 1) - 0.15)
    clip('10-step', t0, t1, 'c10-step', [(t0, ms['decide'] - 0.4), (W(32, 'pass'), ms['behind']), (t1, ms['behind_c'] + 0.5)], hold(C_MID, t0, t1),
         passes('c10-step', 2, 9, t0, t1, GOLD) + [ring('X5', S(32), W(32, 'pass'), WHITE, 1.0)],
         [pin('X5', 'STEPS UP', W(32, 'steps') - 0.1, W(32, 'pass') - 0.1, 'white'), pin('O1', 'BEHIND HIM', W(32, 'pass'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(11)
    mt = M['c10-stay']
    clip('10-stay', t0, t1, 'c10-stay', [(t0, mt['decide']), (W(32, 'dribble'), mt['advance']), (W(32, 'commit'), mt['commit']), (t1, mt['pass_c'] + 0.4)], hold(C_MID, t0, t1),
         passes('c10-stay', 2, 9, W(32, 'commit'), t1, GOLD) + [band(['X4', 'X5'], t0, W(32, 'dribble'), WHITE, 0.22), ring('X4', W(32, 'commit') - 0.2, t1, WHITE, 1.0)],
         [pin('X4', 'STAY DEEP', W(32, 'stay'), W(32, 'dribble') - 0.1, 'white'), pin('O3', 'UNDER CONTROL', W(32, 'dribble'), W(32, 'commit') - 0.1, 'gold'),
          pin('X4', 'COMMITS', W(32, 'commit'), t1, 'white'), pin('O5', 'OPEN', W(32, 'commit') + 0.8, t1, 'gold')], maxv=1.12)

    # =========================================================================================== CH11 NUMBERS
    cut['ch11'] = t0 = chcut(11)
    chapter(11, t0, 'Read the numbers')
    t1 = nxt(35)
    m11 = M['c11-3v2']
    g32 = W(34, 'Three')
    clip('11-lines', t0, t1, 'c11-3v2', [(t0, m11['gap'] - 0.3), (W(34, 'leaves'), m11['behind_c'] + 0.3), (g32, m11['attack'] + 0.5), (t1, m11['three_two'] - 0.1)],
         [key(t0, C_MID), key(g32, C_FRONT), key(t1, C_FRONT)],
         passes('c11-3v2', 0, 9, t0, W(34, 'leaves'), GOLD) + [band(['X1', 'X2', 'X3'], W(34, 'leaves'), g32, RED, 0.14),
                                                             band(['O1', 'O2', 'O5'], g32 - 0.1, t1, GOLD, 0.16), band(['X4', 'X5'], g32 - 0.1, t1, WHITE, 0.2)],
         [pin('X2', 'BEHIND THE BALL', W(34, 'behind') - 0.1, g32 - 0.1, 'red'), pin('O1', '3 v 2', g32, W(34, 'Fill') - 0.1, 'gold'),
          pin('O2', 'FILL THE LANES', W(34, 'Fill'), t1, 'gold')], maxv=1.1)
    t0, t1 = t1, nxt(36)
    clip('11-3v2', t0, t1, 'c11-3v2', [(t0, m11['three_two'] - 0.1), (W(35, 'pass'), m11['three_two'] + 0.3), (W(35, 'two', 1), m11['two_one']), (W(35, 'Layup'), m11['layup'] - 0.2), (t1, DUR['c11-3v2'] - 0.4)],
         [key(t0, C_FIN), key(t1, push(C_FIN, 0.95), 'linear')], passes('c11-3v2', 7, 99, t0, t1, GOLD) + [ring('X4', W(35, 'commit') - 0.2, W(35, 'two', 1), WHITE, 1.0, True)],
         [pin('X4', 'COMMITS', W(35, 'commit') - 0.1, W(35, 'Three') - 0.1, 'white'), pin('O1', '3 v 2', W(35, 'Three'), W(35, 'two', 1) - 0.1, 'gold'),
          pin('O1', '2 v 1', W(35, 'two', 1), W(35, 'Layup') - 0.1, 'gold'), pin('O1', 'LAYUP', W(35, 'Layup'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, r3(S(37) - 0.15)
    msl = M['c11-slow']
    gwo = W(36, 'Without')
    clip('11-read', t0, gwo - 0.15, 'c11-3v2', [(t0, m11['behind_c'] + 0.4), (gwo - 0.15, m11['three_two'] - 0.3)], [key(t0, C_MID), key(gwo - 0.15, C_FRONT)],
         [band(['O1', 'O2', 'O5'], W(36, 'advantage') - 0.2, gwo - 0.15, GOLD, 0.16)], [pin('O1', 'ADVANTAGE: ACCELERATE', W(36, 'advantage'), gwo - 0.15, 'gold')], maxv=1.12)
    clip('11-slow', gwo - 0.15, t1, 'c11-slow', [(gwo - 0.15, msl['cross'] + 0.6), (W(36, 'set'), msl['halfcourt'] - 0.3), (t1, DUR['c11-slow'] - 0.4)],
         [key(gwo - 0.15, C_MID), key(W(36, 'set'), C_FRONT), key(t1, C_FRONT)],
         [band(DEF, gwo, t1, WHITE, 0.14), space(0.0, 3.0, gwo, W(36, 'set'), 1.6, color=WHITE)],
         [pin('X1', 'THE DEFENSE IS BACK', gwo, W(36, 'slow') - 0.1, 'white'), pin('O3', 'SLOW DOWN · KEEP THE BALL', W(36, 'slow'), W(36, 'set') - 0.1, 'gold'),
          pin('O3', 'SET UP THE OFFENSE', W(36, 'set'), t1, 'gold')], maxv=1.12)
    item('caption', S(36), gwo - 0.1, text='WITH AN ADVANTAGE: ACCELERATE')
    item('caption', gwo, t1 + 0.1, text='WITHOUT IT: SLOW DOWN, KEEP THE BALL')
    # game speed: the whole possession from "Watch it at game speed" through the 14 s pause, then the tactical replay
    st = t1
    gs0 = pp['inbound'] - 0.2
    gend = r3(S(38) - 0.25)
    spd = (pp['layup_in'] + 0.3 - gs0) / (gend - st)
    assert spd <= 1.12, spd
    g_of = lambda pt: st + (pt - gs0) / spd
    FOLLOW = [(gs0, C_BACK), (pp['gap'], C_BACK), (pp['diagonal'], C_MID), (pp['attack'] + 0.6, C_FIN)]
    clip('11-live', st, gend, 'p1', [(st, gs0), (gend, pp['layup_in'] + 0.3)], [key(g_of(pt), c) for pt, c in FOLLOW] + [key(gend, C_FIN)], [], [], maxv=1.12)
    item('badge', S(37) + 0.6, gend, text='GAME SPEED')
    cut['replay'] = gend
    b = nxt(39)
    g3 = W(38, 'Three')
    ov = passes('p1', 0, 99, gend, b, GOLD)
    pins = [pin('O2', 'TWO OPTIONS', gend + 0.1, W(38, 'Back') - 0.1, 'gold'), pin('O4', 'BACK', W(38, 'Back'), W(38, 'across') - 0.1, 'gold'),
            pin('O1', 'ACROSS', W(38, 'across'), W(38, 'Middle') - 0.1, 'gold'), pin('O3', 'MIDDLE FLASH', W(38, 'Middle'), W(38, 'Diagonal') - 0.1, 'gold'),
            pin('O3', 'DIAGONAL AHEAD', W(38, 'Diagonal'), g3 - 0.1, 'gold'), pin('O2', '3 v 2', g3, W(38, 'one') - 0.1, 'gold'),
            pin('O2', 'ONE MORE PASS', W(38, 'one'), W(38, 'layup') - 0.1, 'gold'), pin('O1', 'LAYUP', W(38, 'layup'), b, 'gold')]
    gm = r3(W(38, 'Diagonal') - 0.2)
    segs = [(gend, gm, [(gend, pp['inbound'] - 0.3), (W(38, 'in') + 0.2, pp['catch']), (W(38, 'Back') + 0.3, pp['back'] + 0.3),
                        (W(38, 'across') + 0.3, pp['across'] + 0.4), (W(38, 'Middle') + 0.3, pp['gap'] + 0.3), (gm, pp['gap_c'] + 0.5)],
             [key(gend, C_BACK), key(gm, C_BACK)]),
            (gm, b, [(gm, pp['diagonal'] - 0.4), (W(38, 'ahead') + 0.2, pp['diagonal_c']), (W(38, 'one') + 0.2, pp['two_one']),
                     (W(38, 'layup') + 0.2, pp['layup'] - 0.2), (b, pp['layup_in'] + 0.3)],
             [key(gm, C_MID), key(W(38, 'Three') - 0.4, C_FIN), key(b, push(C_FIN, 0.95), 'linear')])]
    for j, (sa, sb, anchors, cams) in enumerate(segs):
        clip(f'11-replay{j + 1}', sa, sb, 'p1', anchors, cams, ov, pins, maxv=1.12)
    item('badge', gend, b, text='TACTICAL REPLAY')
    # adapt to the press: aggressive (pass early, go deep) / passive (patience, the middle) / deep defenders step up
    t0 = b
    gp, gif = W(39, 'Against', 1), W(39, 'If')
    clip('11-aggr', t0, gp - 0.15, 'c7-diag', [(t0, m7d['up'] + 0.6), (W(39, 'pass') + 0.2, m7d['diagonal']), (gp - 0.15, m7d['diagonal_c'] + 0.5)],
         [key(t0, C_BACK), key(gp - 0.15, C_MID)], passes('c7-diag', 0, 9, t0, gp, GOLD),
         [pin('X1', 'AGGRESSIVE PRESS', S(39) + 0.2, W(39, 'pass') - 0.1, 'white'), pin('O2', 'PASS EARLY · GO DEEP', W(39, 'pass'), gp - 0.15, 'gold')], maxv=1.0)
    clip('11-passive', gp - 0.15, gif - 0.15, 'c6-middle', [(gp - 0.15, m6['catch'] + 0.2), (W(39, 'use'), m6['middle']), (gif - 0.15, m6['face'] + 0.2)], hold(C_BACK, gp - 0.15, gif - 0.15),
         passes('c6-middle', 0, 9, gp, gif, GOLD), [pin('X1', 'PASSIVE PRESS', gp, W(39, 'use') - 0.1, 'white'), pin('O3', 'PATIENCE · THE MIDDLE', W(39, 'use'), gif - 0.15, 'gold')], maxv=0.9)
    t1 = chcut(12)
    clip('11-behind', gif - 0.15, t1, 'c10-step', [(gif - 0.15, ms['gap_c'] + 0.1), (W(39, 'space'), ms['behind']), (t1, ms['behind_c'] + 0.8)], hold(C_MID, gif - 0.15, t1),
         passes('c10-step', 2, 9, gif, t1, GOLD) + [space(*pos('c10-step', 'O1', ms['behind_c']), W(39, 'space') - 0.2, t1, 1.1)],
         [pin('X5', 'STEPS UP', W(39, 'step') - 0.1, W(39, 'space') - 0.1, 'white'), pin('O1', 'THE SPACE IS BEHIND HIM', W(39, 'space'), t1, 'gold')], maxv=1.0)
    item('caption', gif, t1 + 0.1, text='READ THE PRESS · NO MEMORIZED SEQUENCE')

    # =========================================================================================== CH12 COMMON MISTAKES
    cut['ch12'] = chcut(12)
    chapter(12, cut['ch12'], 'Mistake → correct execution')
    #  line, fix word, bad play, bad event, bad caption, red rings, good play, good start, fix caption, gold rings, camera
    MI = [(41, 'Pass', 'c9-dribble', M['c9-dribble']['trap'] + 0.3, 'DRIBBLING INTO THE TRAP', ['O1'],
           'c9-early', M['c9-early']['sideline'] + 0.5, 'PASS BEFORE IT CLOSES · OR REVERSE', ['O3'], C_ACT),
          (42, 'Spread', 'm2-crowd', DUR['m2-crowd'] - 0.6, 'POOR SPACING · ONE DEFENDER GUARDS TWO', ['O2', 'O3'],
           'c3-align', 0.4, 'SPREAD THE FLOOR', ['O1', 'O2', 'O3', 'O5'], C_MID),
          (43, 'Put', 'm3-outside', M['m3-outside']['trap'] + 0.3, 'NOBODY BETWEEN THE LINES', ['O3'],
           'c6-middle', M['c6-middle']['flash'] - 0.4, 'PUT A PLAYER IN THE GAP', ['O3'], C_BACK),
          (44, 'Take', 'm4-long', M['m4-long']['steal_c'] + 0.75, 'FORCING THE LONG PASS · STEAL', ['O1'],  # V2: the steal now lands 0.38 s earlier (SYS-2), show the turnover (freezedetect)
           'c5-swing', M['c5-swing']['back'] - 0.4, 'THE SHORT PASS FIRST', ['O4'], C_BACK),
          (45, 'Look', 'm5-noscan', M['m5-noscan']['trap'] + 0.4, 'NO SCAN · THE TRAP IS THERE', ['O3'],
           'c7-gap', M['c7-gap']['scan'] - 0.2, 'LOOK BEFORE THE BALL ARRIVES', ['O3'], C_ACT),
          (46, 'No', 'm6-rush', M['m6-rush']['shot'] + 0.6, 'RUSHED CONTESTED SHOT', ['O3'],
           'c11-slow', M['c11-slow']['cross'] + 1.2, 'NO NUMBERS? SET UP THE OFFENSE', ['O3'], C_FRONT)]
    BADCAM = {'m4-long': C_FULL, 'm6-rush': C_MID}
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = r3(cut['ch12'] + 2.6) if i == 0 else nxt(k)
        if i == 0:
            clip('12-card', cut['ch12'], a, bad, [(cut['ch12'], 0.0), (a, 0.4)], hold(cm, cut['ch12'], a), maxv=0.3)
        b = nxt(k + 1) if k < 46 else chcut(13)
        gc = r3(W(k, cw) - 0.15)
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        bc = BADCAM.get(bad, cm)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, bc)],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, cm), key(b, cm)],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    cut['ch13'] = t0 = chcut(13)
    chapter(13, t0)
    cut['summary'] = r3(Ee(47) + 0.2)
    t1 = nxt(49)
    clip('13-summary', t0, t1, 'p1', [(t0, 1.4), (t1, 15.0)], [key(t0, panel(C_FULL)), key(t1, push(panel(C_FULL), 0.97), 'linear')], maxv=1.0)
    item('summary', cut['summary'], t1 + 0.3, heading='BREAK THE 1-2-2 · SEVEN KEYS', items=[
        {'text': 'SPREAD THE FLOOR', 'at': r3(W(48, 'Spread') - 0.1)}, {'text': 'TWO OPTIONS ON THE INBOUND', 'at': r3(W(48, 'Give') - 0.1)},
        {'text': 'USE THE MIDDLE', 'at': r3(W(48, 'Use') - 0.1)}, {'text': 'PASS BETWEEN THE LINES', 'at': r3(W(48, 'Pass') - 0.1)},
        {'text': 'REVERSE BEFORE THE TRAP CLOSES', 'at': r3(W(48, 'Reverse') - 0.1)}, {'text': 'ATTACK THE BACK LINE WITH NUMBERS', 'at': r3(W(48, 'Attack') - 0.1)},
        {'text': 'KNOW WHEN TO SLOW DOWN', 'at': r3(W(48, 'know') - 0.1)}])
    t0 = t1
    cut['outro'] = r3(W(49, 'E2A') - 0.4)
    t1 = cut['outro']
    clip('13-passes', t0, t1, 'c5-swing', [(t0, m5['back'] - 0.3), (t1, m5['across_c'] + 0.4)], [key(t0, C_BACK), key(t1, push(C_BACK, 0.95), 'linear')],
         passes('c5-swing', 0, 9, t0, t1, GOLD), [pin('O2', 'PASSES, NOT DRIBBLES', W(49, 'Beat'), t1, 'gold')], maxv=1.0)
    item('caption', S(49), t1 + 0.2, text='BEAT THE PRESS WITH PASSES, NOT DRIBBLES')
    clip('13-end', t1, END, 'p1', [(t1, DUR['p1'] - 0.01), (END, DUR['p1'])], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · 1-2-2 ZONE PRESS, FULL COURT'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-026-breaking-122-press', 'title': 'E2A LEARN 026 - Breaking a 1-2-2 Full-Court Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'BACK': C_BACK, 'MID': C_MID, 'FRONT': C_FRONT, 'ACT': C_ACT, 'CATCH': C_CATCH, 'INB': C_INB}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al026.fit.words.json'))
    ap.add_argument('--voice', default='e2al026/voice.wav')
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

