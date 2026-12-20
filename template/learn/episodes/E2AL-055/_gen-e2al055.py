#!/usr/bin/env python3
"""E2A LEARN 055 - Press Break Using the Inbounder (E2AL-055). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Expands E2AL-006 (diamond 1-2-1-1), E2AL-011 (2-2-1) and E2AL-019 (full-court man) from ONE player's point of view: the
inbounder (always O4) as the fifth attacker after the throw-in. He carries a gold ring and an INBOUNDER pin in every clip
of the court. Defences run the kits of those episodes (press.py / press221.py / manpress.py through pressbreak.py,
pb221.py). Plays: plays.py (22 plays, all validators green incl. the new FIBA throw-in validator learn/lib/validate_inb.py).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al055.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 10 plays each possession at game speed from "Possession N" through the
long pause (gamespeed.json), then a tactical replay under the analysis line. Chapter 9: MISTAKE #N, then CORRECT
EXECUTION where the narration gives the fix.

  python3 learn/episodes/E2AL-055/_gen-e2al055.py --voice e2al055/mix.final.wav --out /tmp/e2al55/props.json [--meta M.json]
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
PL = {k.replace('e2al55-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['The forgotten offensive player', 'Initial inbound positioning', 'Returning the ball to the inbounder',
            'The inbounder as a reversal player', 'The inbounder as a middle receiver', 'Give-and-go actions',
            'Using the inbounder as a screener', 'Attacking different pressing systems', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 12, 17, 22, 26, 30, 34, 39, 47]
SYS = {k.replace('e2al55-', ''): v.get('system') for k, v in IDX.items()}
SYS_TXT = {'diamond': 'DEFENSE X1–X5 · DIAMOND 1-2-1-1 PRESS', '2-2-1': 'DEFENSE X1–X5 · 2-2-1 PRESS', 'man': 'DEFENSE X1–X5 · MAN-TO-MAN FULL-COURT PRESS'}
INB = 'O4'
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


# cameras: the throw-in end (y 22-29.6) is where this episode lives
C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_PB = fc_cam((-7.6, 7.6, 14.0, 29.4))                          # backcourt: throw-in, catch, outlet, reversal
C_PICK = fc_cam((-1.5, 7.6, 17.5, 29.4), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))   # right-side catch + the inbounder, close
C_PICKL = fc_cam((-7.6, 1.5, 17.5, 29.4), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))  # left-side catch (endline run)
C_END = fc_cam((-3.0, 5.0, 23.0, 29.6), pitch=46, safe=(0.05, 0.05, 0.16, 0.16))    # the endline and the throw-in spot
C_ENDW = fc_cam((-7.6, 7.6, 21.0, 29.6), pitch=48)              # the whole endline
C_REV = fc_cam((-7.6, 7.6, 13.0, 27.6), pitch=50)               # reversal across the backcourt
C_SCR = fc_cam((0.0, 7.6, 16.5, 26.5), pitch=50, safe=(0.05, 0.05, 0.14, 0.15))     # the on-ball screen
C_MID = fc_cam((-7.6, 7.6, 7.0, 25.0), pitch=50)                # past the press, the centre line
C_DEEP = fc_cam((-7.6, 7.6, 3.0, 22.0))                         # attacking forward
C_FIN = fc_cam((-6.8, 6.8, -0.3, 13.0), pitch=50)               # the finish: 3 v 2, 2 v 1, layup
C_BACK = C_PB
C_FULL_P = panel(C_FULL)
C_SUM = lpanel(C_PB)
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


cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
sep = lambda a, b, fr, to, color=GOLD: {'type': 'separation', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
vline = lambda x, y0, y1, fr, to, color=GOLD, w=0.12, op=0.95, draw=0.4: {'type': 'pressLine', 'a': E(x, y0), 'b': E(x, y1), 'color': color, 'width': w,
                                                                          'opacity': op, 'draw': draw, 'from': fr, 'to': to}
DSPOT = (1.35, 28.75)          # designated throw-in spot of c2-designated / m-illegal (plays.py)


def near(play, pid, t, ids=DEF, k=1):
    """the k players of `ids` nearest to `pid` at play time t"""
    px, py = pos(play, pid, t)
    return sorted(ids, key=lambda q: math.hypot(pos(play, q, t)[0] - px, pos(play, q, t)[1] - py))[:k]


def trapz(play, ball, on, off=None, color=RED):
    """dynamic trap zone (resp3d trapZone) around the ball handler and the two nearest defenders at the trap"""
    o = {'type': 'trapZone', 'ball': ball, 'defenders': near(play, ball, on + 0.3, DEF, 2), 'on': r3(on), 'color': color}
    if off is not None:
        o['fadeAt'] = r3(off)
    return o


def mover(play, t0, t1, ids=DEF, skip=()):
    """the defender who covers the most ground between play times t0 and t1"""
    d = lambda q: math.hypot(pos(play, q, t1)[0] - pos(play, q, t0)[0], pos(play, q, t1)[1] - pos(play, q, t0)[1])
    return max([q for q in ids if q not in skip], key=d)


def dia(fr, to, color=WHITE, op=0.15):
    """diamond 1-2-1-1 picture: X1 in front, the wings X2-X4-X3, X5 deep (E2AL-006 convention)"""
    return [ring('X1', fr, to, color, 1.0), band(['X2', 'X4', 'X3'], fr, to, color, op), ring('X5', fr, to, color, 1.0)]


def z221(fr, to, color=WHITE, op=0.16):
    """2-2-1 picture: front line X1-X2, second line X3-X4, X5 deep (E2AL-011 convention)"""
    return [band(['X1', 'X2'], fr, to, color, op), band(['X3', 'X4'], fr, to, color, op), ring('X5', fr, to, color, 1.0)]


def manl(fr, to, color=WHITE):
    """man-to-man: each defender linked to his man (E2AL-019)"""
    return [cov(f'X{i}', f'O{i}', fr, to, color) for i in range(1, 6)]


def dzone(fr, to, color=GOLD):
    """designated throw-in: 1 m either side of the spot, behind the endline"""
    x, y = DSPOT
    return [vline(x - 1.0, 28.05, 29.45, fr, to, color), vline(x + 1.0, 28.05, 29.45, fr, to, color),
            {'type': 'pressLine', 'a': E(x - 1.0, 29.25), 'b': E(x + 1.0, 29.25), 'color': color, 'width': 0.08, 'opacity': 0.8, 'draw': 0.5, 'from': fr, 'to': to}]


ENDLINE = lambda fr, to, color=GOLD, w=0.16: hline(28.0, fr, to, color, w, 0.95)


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

    END = r3(Ee(55) + 3.0)
    shots, learn, SPEEDS, SYSW = [], [], {}, []

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0, mk=True, inb=True):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Speed capped at maxv (<= 1.12): the play lags
        rather than speeds up; play time clamped to the play (freeze on the last frame). inb: gold ring + INBOUNDER pin on O4
        wherever no other O4 ring / pin is shown."""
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
        ov, scr = list(ov), list(scr)
        if inb and mk:
            if not any(o['type'] == 'ring' and o['player'] == INB for o in ov):
                ov.append(ring(INB, t0, t1, GOLD, 1.12))
            def g2p(g):
                for (a, pa), (b, pb) in zip(rm, rm[1:]):
                    if a - 1e-6 <= g <= b + 1e-6:
                        return pa + (pb - pa) * (g - a) / max(1e-6, b - a)
                return rm[-1][1]

            def close(o):     # another pin on a player within 2 m of the inbounder: the INBOUNDER label would collide
                if o.get('player') in (None, INB):
                    return False
                for g in (o['from'], (o['from'] + o['to']) / 2, o['to']):
                    g = min(max(g, t0), t1)
                    a, b = pos(play, INB, g2p(g)), pos(play, o['player'], g2p(g))
                    if math.hypot(a[0] - b[0], a[1] - b[1]) < 2.0:
                        return True
                return False
            busy = sorted((max(t0, o['from']), min(t1, o['to'])) for o in scr if o['type'] == 'pin' and (o.get('player') == INB or close(o)))
            g, free = t0, []
            for a, b in busy:
                if a - g >= 0.8:
                    free.append((g, a - 0.05))
                g = max(g, b + 0.05)
            if t1 - g >= 0.8:
                free.append((g, t1))
            scr += [pin(INB, 'INBOUNDER', a, b, 'gold', 24) for a, b in free]
        conv = []
        for o in (markers(t0, t1) if mk else []) + ov:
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
            o['from'], o['to'] = loc(max(t0, o['from'])), loc(min(t1, o['to']))
            if o['to'] > o['from']:
                sc.append(o)
        cams = cams or [key(t0, C_PB), key(t1, C_PB)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        if mk:
            SYSW.append((t0, t1, SYS[play]))
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    m1s, m1 = M['c1-static'], M['c1-active']
    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    clip('00-intro', t0, g0 - 0.2, 'c1-active', [(t0, 0.0), (g0 - 0.2, 1.2)], [key(0, C_INTRO), key(g0 - 0.2, C_PB)], [], [], maxv=0.9)
    gmost, gbest = W(0, 'Most'), W(0, 'best')
    clip('00-main', g0 - 0.2, t1, 'c1-active', [(g0 - 0.2, 1.2), (gmost, m1['inbound'] - 0.1), (gbest, m1['back'] - 0.3), (t1, m1['back_c'] + 0.6)],
         [key(g0 - 0.2, C_PB), key(gbest - 0.3, C_PICK), key(t1, push(C_PICK, 0.96), 'linear')],
         passes('c1-active', 0, 99, gmost, t1, GOLD),
         [pin(INB, 'FORGOTTEN AFTER THE FIRST PASS?', W(0, 'forget'), gbest - 0.1, 'white'), pin(INB, 'THE FIFTH ATTACKER', gbest, t1, 'gold')], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['PRESS BREAK', 'USING THE INBOUNDER'],
         sub='The fifth attacker after the throw-in.', code='E2AL-055')

    # =========================================================================================== CH1 FORGOTTEN PLAYER
    t0 = cut['ch1']
    chapter(1, t0, 'Static or active?')
    t1 = nxt(3)
    gtoday = W(2, 'Today')
    clip('01-series', t0, t1, 'c1-active', [(t0, 0.0), (t1, m1['inbound'] - 0.2)], hold(C_PB, t0, t1), dia(gtoday, t1, WHITE, 0.12),
         [pin(INB, 'TODAY: ONE PLAYER', gtoday, t1, 'gold', 30)], maxv=0.6)
    # V2 (audit C-055-2 / SYS-11): the episode numbers left the voice and the screen; the three lessons are named by their
    # titles. Three titles (31-38 characters each) do not fit one caption (<= 42 characters a line), so they stand in the
    # key-point panel, one per line, revealed on "We broke three presses" and kept until the clip ends.
    item('point', S(2) + 0.1, t1, heading='We broke three presses', items=[
        {'text': 'Breaking a 1-2-1-1 Diamond Press', 'at': r3(S(2) + 0.2)},
        {'text': 'Breaking a 2-2-1 Full-Court Press', 'at': r3(W(2, 'three') - 0.05)},
        {'text': 'Breaking Man-to-Man Full-Court Pressure', 'at': r3(W(2, 'presses') + 0.1)}])
    item('caption', gtoday, t1 + 0.1, text='TODAY: THE INBOUNDER')
    t0, t1 = t1, nxt(4)
    gfive = W(3, 'Five')
    clip('01-static', t0, t1, 'c1-static', [(t0, m1s['inbound'] - 0.2), (W(3, 'drift'), m1s['catch'] + 0.3), (gfive, m1s['trap'] + 0.2), (t1, m1s['nobody'] + 0.8)],
         [key(t0, C_PB), key(gfive, C_PICK), key(t1, C_PICK)], passes('c1-static', 0, 99, t0, t1, WHITE) +
         [ring(INB, t0, t1, RED, 1.12), trapz('c1-static', 'O1', m1s['trap'] - 0.1)],
         [pin(INB, 'STANDS STILL OUT OF BOUNDS', W(3, 'stand'), gfive - 0.1, 'red'), pin('O1', 'NO WAY BACK', gfive, t1, 'red')], maxv=1.0)
    item('caption', gfive, t1 + 0.1, text='FIVE ATTACKERS BECOME FOUR', tone='red')
    t0, t1 = t1, nxt(5)
    gang, grec = W(4, 'angle'), W(4, 'receiver')
    clip('01-active', t0, t1, 'c1-active', [(t0, m1['inbound'] - 0.3), (W(4, 'steps'), m1['inbound'] + 0.1), (grec, m1['back'] - 0.3), (t1, m1['back_c'] + 0.1)],
         hold(C_PICK, t0, t1), passes('c1-active', 0, 99, t0, t1, GOLD) + [route(INB, m1['inbound'], m1['back'], W(4, 'steps') - 0.1, t1, GOLD),
                                                                        lane('O1', INB, grec, W(4, 'back') + 0.4)],
         [pin(INB, 'STEPS IN AT ONCE', W(4, 'steps'), gang - 0.1, 'gold'), pin(INB, 'A NEW ANGLE', gang, t1, 'gold'),
          pin('O1', 'ALWAYS A WAY BACK', grec, t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(2)
    clip('01-sees', t0, t1, 'c1-active', [(t0, m1['back_c'] + 0.1), (t1, m1['sees'] + 1.0)], hold(C_PB, t0, t1), dia(S(5) + 0.3, t1, WHITE, 0.15),
         [pin(INB, 'THE WHOLE PRESS IN FRONT OF HIM', S(5) + 0.1, t1, 'gold')], maxv=0.8)

    # =========================================================================================== CH2 POSITIONING
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'FIBA throw-in rules')
    md, mr = M['c2-designated'], M['c2-run']
    t1 = nxt(8)
    gthr = W(7, 'thrower')
    clip('02-designated', t0, t1, 'c2-designated', [(t0, 0.0), (gthr, md['inbound'] - 1.1), (t1, md['inbound'] - 0.05)], hold(C_END, t0, t1),
         dzone(W(7, 'designates') - 0.3, t1) + [ftext('1 M', DSPOT[0] - 1.6, 28.9, gthr + 0.2, t1, 0.45, GOLD), ftext('1 M', DSPOT[0] + 1.6, 28.9, gthr + 0.2, t1, 0.45, GOLD)],
         [pin(INB, 'THE DESIGNATED SPOT', W(7, 'designates') - 0.2, gthr - 0.1, 'gold'), pin(INB, 'BACK: YES · SIDEWAYS: 1 M MAX', gthr, t1, 'gold')], maxv=1.0)
    item('caption', S(7) + 0.1, gthr - 0.1, text='AFTER A VIOLATION OR A FOUL: WHERE THE REFEREE DESIGNATES', sub='FIBA Art. 17')
    item('caption', gthr, t1 + 0.1, text='HE MAY STEP BACK · NOT MORE THAN 1 M SIDEWAYS', sub='FIBA Art. 17')
    t0, t1 = t1, nxt(9)
    gany, grun, gpas = W(8, 'anywhere'), W(8, 'run'), W(8, 'pass')
    clip('02-made', t0, t1, 'c2-run', [(t0, 0.0), (grun, mr['inbound'] - 1.2), (t1, mr['inbound_c'] + 0.2)], hold(C_ENDW, t0, t1),
         [ENDLINE(gany - 0.1, t1), route(INB, 0.0, mr['inbound'], grun - 0.1, t1, GOLD)] + passes('c2-run', 0, 99, gpas, t1, GOLD),
         [pin(INB, 'ANYWHERE BEHIND THE ENDLINE', gany, grun - 0.1, 'gold'), pin(INB, 'RUN ALONG IT', grun, t1, 'gold')], maxv=1.0)
    item('caption', S(8), gany - 0.1, text='AFTER A MADE BASKET IT IS DIFFERENT', sub='FIBA Art. 17')
    item('caption', gany, gpas - 0.1, text='ANYWHERE BEHIND THE ENDLINE · HE MAY RUN ALONG IT', sub='FIBA Art. 17')
    item('caption', gpas, t1 + 0.1, text='OR PASS TO A TEAMMATE ALSO BEHIND THE ENDLINE', sub='FIBA Art. 17')
    t0, t1 = t1, nxt(10)
    gno, gtou = W(9, 'no'), W(9, 'touching')
    clip('02-always', t0, t1, 'c2-designated', [(t0, md['inbound'] - 1.2), (gno, md['inbound'] - 0.15), (gtou, md['inbound'] + 0.3), (t1, md['inbound_c'] + 0.3)],
         hold(C_END, t0, t1), [ENDLINE(gno - 0.1, gtou, RED, 0.14)] + passes('c2-designated', 0, 99, gtou - 0.2, t1, GOLD),
         [pin(INB, '5 SECONDS', S(9) + 0.3, gno - 0.1, 'gold'), pin(INB, 'NO STEP ONTO THE COURT', gno, gtou - 0.1, 'red'),
          pin(INB, 'NO SECOND TOUCH', gtou, t1, 'red')], maxv=1.0)
    item('caption', S(9) + 0.3, gno - 0.1, text='FIVE SECONDS TO RELEASE THE BALL', sub='FIBA Art. 17')
    item('caption', gno, gtou - 0.1, text='NO STEP ONTO THE COURT WHILE RELEASING IT', sub='FIBA Art. 17')
    item('caption', gtou, t1 + 0.1, text='NO TOUCHING IT AGAIN UNTIL ANOTHER PLAYER HAS', sub='FIBA Art. 17')
    t0, t1 = t1, nxt(11)
    gdef, gang2 = W(10, 'defender'), W(10, 'angle')
    clip('02-run', t0, t1, 'c2-run', [(t0, 0.3), (gdef, mr['inbound'] - 0.9), (gang2, mr['inbound'] - 0.05), (t1, mr['inbound_c'] + 0.4)],
         [key(t0, C_ENDW), key(gang2, C_PICKL), key(t1, C_PICKL)],
         [route(INB, 0.3, mr['inbound'], t0 + 0.2, t1, GOLD), lane(INB, 'O2', gang2 - 0.2, W(10, 'first') + 0.4)] + passes('c2-run', 0, 99, gang2, t1, GOLD),
         [pin(INB, 'RUNS THE ENDLINE', W(10, 'runs'), gang2 - 0.1, 'gold'), pin('X1', 'AWAY FROM HIS DEFENDER', gdef, gang2 - 0.1, 'white'),
          pin('O2', 'A NEW ANGLE FOR THE FIRST PASS', gang2, t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(3)
    gent = W(11, 'enters')
    clip('02-in', t0, t1, 'c1-active', [(t0, m1['inbound'] - 0.3), (gent, m1['inbound'] + 0.4), (W(11, 'back'), m1['back'] - 0.1), (t1, m1['back_c'] + 0.3)],
         [key(t0, C_END), key(t1, C_PICK)], [ENDLINE(S(11), t1), route(INB, m1['inbound'], m1['back'], gent - 0.1, t1, GOLD)] + passes('c1-active', 0, 99, t0, t1, GOLD),
         [pin(INB, 'THE KEY STEP', S(11) + 0.2, gent - 0.1, 'gold'), pin(INB, 'IN THE COURT FIRST', gent, t1, 'gold')], maxv=1.0)
    item('caption', gent, t1 + 0.1, text='OUT OF BOUNDS HE CANNOT PLAY THE BALL: STEP IN FIRST', sub='FIBA Art. 23')

    # =========================================================================================== CH3 RETURNING
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'The safety outlet')
    m3, m4z = M['c3-return'], M['c4-rev-221']
    t1 = nxt(14)
    safe3 = pos('c3-return', INB, m3['trap_coming'])
    clip('03-behind', t0, t1, 'c3-return', [(t0, 0.3), (W(13, 'steps'), m3['inbound_c']), (t1, m3['trap_coming'] - 0.1)], hold(C_PICK, t0, t1),
         passes('c3-return', 0, 1, t0, t1, GOLD) + [route(INB, m3['inbound'], m3['trap_coming'], W(13, 'steps') - 0.1, t1, GOLD),
                                                    space(safe3[0], safe3[1], W(13, 'behind') - 0.1, t1, 0.85)] + z221(t0 + 0.3, t1, WHITE, 0.12),
         [pin(INB, 'A FEW METRES BEHIND THE BALL', W(13, 'behind') - 0.1, W(13, 'middle') - 0.1, 'gold'), pin(INB, 'TOWARD THE MIDDLE', W(13, 'middle'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, nxt(15)
    gwhen, gpas3 = W(14, 'When'), W(14, 'passes')
    clip('03-outlet', t0, t1, 'c3-return', [(t0, m3['trap_coming'] - 0.1), (gwhen, m3['trap_coming'] + 0.1), (gpas3, m3['back'] - 0.05), (t1, m3['back_c'] + 0.15)],
         hold(C_PICK, t0, t1), [trapz('c3-return', 'O1', m3['trap_coming'], m3['back'] + 0.25), lane('O1', INB, S(14), gpas3)] + passes('c3-return', 2, 99, gpas3 - 0.2, t1, GOLD),
         [pin(INB, 'THE SAFETY OUTLET', S(14), t1, 'gold'), pin('O1', 'PASS BACK BEFORE IT CLOSES', gpas3, t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(16)
    trp = near('c3-return', 'O1', m3['back'] - 0.1, DEF, 2)
    run3 = mover('c3-return', m3['back_c'], m3['open'] + 0.3)
    clip('03-moves', t0, t1, 'c3-return', [(t0, m3['back_c']), (W(15, 'trappers'), m3['back_c'] + 0.3), (t1, DUR['c3-return'] - 0.2)],
         [key(t0, C_PICK), key(t1, C_PB)], [route(q, m3['back_c'], DUR['c3-return'], W(15, 'trappers') - 0.1, t1, WHITE, True) for q in trp] +
         [route(run3, m3['back_c'], DUR['c3-return'], W(15, 'front') - 0.1, t1, WHITE, True)],
         [pin(trp[0], 'THE TRAPPERS TURN', W(15, 'trappers'), t1, 'white'), pin(run3, 'RUNS AGAIN', W(15, 'runs'), t1, 'white'),
          pin(INB, 'THE PRESSURE MOVES', S(15), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, chcut(4)
    g8 = W(16, 'Eight')
    clip('03-open', t0, t1, 'c4-rev-221', [(t0, m4z['back_c']), (W(16, 'weak'), m4z['across']), (g8, m4z['across_c'] + 0.2), (t1, m4z['forward_c'])],
         [key(t0, C_PB), key(g8, C_REV), key(t1, C_MID)], passes('c4-rev-221', 1, 99, W(16, 'weak') - 0.2, t1, GOLD) +
         [space(0.6, 19.6, W(16, 'middle'), g8, 1.0), space(-4.6, 21.0, W(16, 'weak'), g8, 1.2)],
         [pin(INB, 'FROM THE NEW ANGLE', S(16), g8 - 0.1, 'gold'), pin('O2', 'GO BACK TO GO FORWARD', g8 + 0.6, t1, 'gold')], maxv=1.1)
    item('caption', g8, t1 + 0.1, text='THE EIGHT SECONDS KEEP RUNNING · GO BACK TO GO FORWARD', sub='FIBA Art. 28')

    # =========================================================================================== CH4 REVERSAL
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Diamond and 2-2-1')
    m4d, m4n = M['c4-rev-dia'], M['c4-denied']
    t1 = nxt(19)
    geyes = W(18, 'Eyes')
    clip('04-reverse', t0, t1, 'c4-rev-dia', [(t0, m4d['back'] - 0.4), (W(18, 'catches'), m4d['back_c']), (W(18, 'weak'), m4d['across'] + 0.2), (t1, m4d['across_c'] + 0.3)],
         hold(C_REV, t0, t1), passes('c4-rev-dia', 1, 99, t0, t1, GOLD) + [lane(INB, 'O2', W(18, 'reverses') - 0.2, W(18, 'weak') + 0.3)],
         [pin(INB, 'CATCH · REVERSE RIGHT AWAY', W(18, 'catches'), geyes - 0.1, 'gold'), pin(INB, 'EYES UP BEFORE THE CATCH', geyes, t1, 'gold'),
          pin('O2', 'WEAK SIDE', W(18, 'weak'), t1, 'gold')], maxv=1.1)
    t0, t1 = t1, nxt(20)
    far = mover('c4-rev-dia', m4d['across'], m4d['across_c'] + 0.8, skip=('X1',))
    gw19 = W(19, 'weak')
    clip('04-dia', t0, t1, 'c4-rev-dia', [(t0, m4d['back_c'] - 0.2), (W(19, 'front'), m4d['across'] - 0.1), (W(19, 'far'), m4d['across_c']), (gw19, m4d['attack']), (t1, m4d['ahead_c'])],
         [key(t0, C_PB), key(gw19, C_MID), key(t1, C_MID)], dia(S(19), W(19, 'front') - 0.1, WHITE, 0.15) + passes('c4-rev-dia', 2, 99, t0, t1, GOLD) +
         [route('X1', m4d['across'], m4d['across_c'] + 0.8, W(19, 'chases') - 0.2, t1, WHITE, True), route(far, m4d['across'], m4d['across_c'] + 0.8, W(19, 'far') - 0.2, t1, WHITE, True)],
         [pin('X1', 'CHASES', W(19, 'chases'), t1, 'white'), pin(far, 'MUST SPRINT', W(19, 'sprint') - 0.1, t1, 'white'),
          pin('O2', 'ATTACK THE GAP', gw19, t1, 'gold')], maxv=1.12)
    t0, t1 = t1, nxt(21)
    grev = W(20, 'Reverse')
    clip('04-221', t0, t1, 'c4-rev-221', [(t0, m4z['back'] - 0.3), (W(20, 'slides'), m4z['across'] - 0.2), (grev, m4z['across']), (t1, m4z['forward'] + 0.3)],
         [key(t0, C_PB), key(t1, C_REV)], z221(S(20), t1, WHITE, 0.16) + passes('c4-rev-221', 1, 99, t0, t1, GOLD) + [band(['X1', 'X2'], W(20, 'front'), t1, RED, 0.2)],
         [pin('X1', 'THE FRONT LINE SLIDES TOGETHER', W(20, 'slides') - 0.1, grev - 0.1, 'white'), pin('O2', 'REVERSE BEFORE THE SLIDE ARRIVES', grev, t1, 'gold')], maxv=1.1)
    t0, t1 = t1, chcut(5)
    gden, gnev = W(21, 'denied'), W(21, 'Never')
    dnr = near('c4-denied', 'O2', m4n['denied'])[0]
    clip('04-denied', t0, t1, 'c4-denied', [(t0, m4n['back_c'] - 0.2), (gden, m4n['denied']), (W(21, 'pivot'), m4n['denied'] + 0.3), (gnev, m4n['middle_c']), (t1, DUR['c4-denied'] - 0.3)],
         hold(C_PB, t0, t1), [lane(INB, 'O2', gden - 0.1, W(21, 'pivot'), RED), ring(dnr, gden, gnev, WHITE, 1.0), lane(INB, 'O3', W(21, 'middle') - 0.2, gnev)] +
         passes('c4-denied', 2, 99, W(21, 'middle') - 0.2, t1, GOLD),
         [pin('O2', 'REVERSAL DENIED', gden, gnev - 0.1, 'red'), pin(INB, 'PIVOT · LOOK TO THE MIDDLE', W(21, 'pivot'), gnev - 0.1, 'gold'),
          pin(INB, 'NEVER FORCE IT', gnev, t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH5 MIDDLE RECEIVER
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'The gap behind the front line')
    m5 = M['c5-middle']
    t1 = nxt(24)
    gap5 = pos('c5-middle', INB, m5['middle_c'])
    clip('05-gap', t0, t1, 'c5-middle', [(t0, m5['catch'] - 0.6), (t1, m5['cut'] + 0.2)], hold(C_PB, t0, t1),
         [band(['X1', 'X2'], S(23), t1, WHITE, 0.2), space(gap5[0], gap5[1], W(23, 'gap') - 0.1, t1, 1.1)],
         [pin('X1', 'THE FRONT LINE', S(23) + 0.3, W(23, 'gap') - 0.1, 'white'), pin(INB, 'THE GAP BEHIND IT', W(23, 'gap'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(25)
    gcut5 = W(24, 'cuts')
    clip('05-cut', t0, t1, 'c5-middle', [(t0, m5['cut'] + 0.2), (gcut5, m5['cut'] + 0.5), (W(24, 'catches'), m5['middle_c']), (t1, m5['faces'] + 0.5)],
         [key(t0, C_PB), key(t1, push(C_PB, 0.92), 'linear')], [route(INB, m5['cut'], m5['middle_c'], gcut5 - 0.2, t1, GOLD)] + passes('c5-middle', 1, 99, t0, t1, GOLD),
         [pin(INB, 'NOBODY IN THE MIDDLE', S(24) + 0.2, gcut5 - 0.1, 'white'), pin(INB, 'CUT INTO THE GAP', gcut5, W(24, 'catches') - 0.1, 'gold'),
          pin(INB, 'CATCH FACING UP THE FLOOR', W(24, 'catches'), t1, 'gold')], maxv=1.1)
    t0, t1 = t1, chcut(6)
    gtm = W(25, 'teammate')
    clip('05-replace', t0, t1, 'c5-middle', [(t0, m5['cut']), (gtm, m5['middle'] - 0.3), (W(25, 'Never'), m5['middle_c'] + 0.3), (t1, DUR['c5-middle'] - 0.2)],
         hold(C_PB, t0, t1), [route('O2', m5['cut'], m5['middle_c'] + 0.5, gtm - 0.2, t1, GOLD), ring('O2', gtm, t1, GOLD, 1.0, True),
                              lane(INB, 'O2', W(25, 'Never'), t1)] + passes('c5-middle', 1, 99, t0, t1, GOLD),
         [pin(INB, 'SOMEONE MUST REPLACE HIM', S(25) + 0.1, gtm - 0.1, 'gold'), pin('O2', 'THE NEW SAFETY', gtm, t1, 'gold')], maxv=1.0)
    item('caption', W(25, 'Never'), t1 + 0.1, text='NEVER LEAVE THE BALL WITHOUT A PASS BEHIND IT')

    # =========================================================================================== CH6 GIVE-AND-GO
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Pass · cut behind the defender')
    m6, m6d = M['c6-gng'], M['c6-denied']
    t1 = nxt(28)
    d6 = near('c6-gng', INB, m6['cut'])[0]
    clip('06-cut', t0, t1, 'c6-gng', [(t0, m6['inbound'] - 0.5), (W(27, 'cuts'), m6['cut']), (t1, m6['go'] - 0.4)], [key(t0, C_PICK), key(t1, C_PB)],
         passes('c6-gng', 0, 0, t0, t1, GOLD) + [route(INB, m6['cut'], m6['go'] + 0.4, W(27, 'cuts') - 0.2, t1, GOLD)] + manl(t0 + 0.3, W(27, 'cuts')),
         [pin(INB, 'PASS · CUT HARD UP THE FLOOR', W(27, 'cuts') - 0.1, t1, 'gold'), pin(d6, 'HIS DEFENDER', W(27, 'behind'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(29)
    gret = W(28, 'return')
    clip('06-go', t0, t1, 'c6-gng', [(t0, m6['go'] - 0.6), (gret, m6['go']), (W(28, 'already'), m6['go_c'] + 0.3), (t1, DUR['c6-gng'] - 0.4)],
         [key(t0, C_PB), key(W(28, 'already'), C_MID), key(t1, C_MID)], passes('c6-gng', 1, 99, t0, t1, GOLD),
         [pin(d6, 'HEAD TURNS TO THE BALL', W(28, 'turns') - 0.1, gret - 0.1, 'white'), pin('O1', 'THE RETURN PASS IS OPEN', gret, W(28, 'already') - 0.1, 'gold'),
          pin(INB, 'ALREADY PAST THE PRESS', W(28, 'already'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, chcut(7)
    gd29 = W(29, 'denied')
    clip('06-denied', t0, t1, 'c6-denied', [(t0, m6d['cut']), (gd29, m6d['denied']), (W(29, 'ball'), m6d['window'] - 0.5), (t1, m6d['window_c'] + 0.5)],
         [key(t0, C_PB), key(t1, C_PB)], [route(INB, m6d['denied'], DUR['c6-denied'], W(29, 'keeps') - 0.2, t1, GOLD, True), lane('O1', 'O3', W(29, 'window') - 0.3, t1)] +
         passes('c6-denied', 1, 99, W(29, 'window') - 0.3, t1, GOLD),
         [pin(INB, 'CUT DENIED', gd29, W(29, 'clears') - 0.1, 'red'), pin(INB, 'CLEAR THE MIDDLE', W(29, 'clears'), t1, 'gold'),
          pin('O1', 'READ THE NEXT WINDOW', W(29, 'ball'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH7 SCREENER
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Legal screens · FIBA Art. 33')
    m7, m7r = M['c7-screen-ball'], M['c7-screen-rec']
    t1 = nxt(32)
    gleg = W(31, 'Legally')
    clip('07-legal', t0, t1, 'c7-screen-ball', [(t0, m7['catch'] + 0.4), (W(31, 'screen'), m7['screen'] - 0.8), (gleg, m7['screen']), (t1, m7['screen'] + 0.35)],
         [key(t0, C_PB), key(gleg - 0.4, C_SCR), key(t1, push(C_SCR, 0.94), 'linear')], [route(INB, m7['catch'], m7['screen'], t0 + 0.3, gleg, GOLD)],
         [pin(INB, 'ON THE COURT: HE CAN SCREEN', S(31) + 0.2, gleg - 0.1, 'gold'), pin(INB, 'STATIONARY · ARMS AND HIPS IN', gleg, t1, 'gold')], maxv=1.0)
    item('caption', gleg, t1 + 0.1, text='LEGAL SCREEN: STATIONARY, INSIDE HIS OWN CYLINDER', sub='FIBA Art. 33')
    t0, t1 = t1, nxt(33)
    gsep = W(32, 'separation')
    clip('07-ball', t0, t1, 'c7-screen-ball', [(t0, m7['screen'] + 0.2), (W(32, 'dribbler'), m7['off_screen']), (gsep, m7['separation']), (t1, DUR['c7-screen-ball'] - 0.3)],
         [key(t0, C_SCR), key(gsep, C_PB), key(t1, C_PB)], [ring('X1', S(32), gsep, WHITE, 1.0), sep('O1', 'X1', gsep - 0.1, t1),
                                                            # V3 (owner 20 Dec): the screener opens back to the free outside lane
                                                            route(INB, m7['pop'], DUR['c7-screen-ball'] - 0.3, gsep, t1, GOLD, True)],
         [pin('X1', 'THE DEFENDER ON THE BALL', W(32, 'defender'), W(32, 'dribbler') - 0.1, 'white'), pin('O1', 'USES IT · SEPARATION', W(32, 'dribbler'), t1, 'gold'),
          pin(INB, 'POPS BACK TO THE OPEN SIDE', gsep + 0.2, t1, 'gold')], maxv=1.12)
    t0, t1 = t1, chcut(8)
    gfree, gpop = W(33, 'free'), W(33, 'pops')
    clip('07-rec', t0, t1, 'c7-screen-rec', [(t0, m7r['screen'] - 0.6), (W(33, 'receiver'), m7r['screen_hit'] - 0.2), (gfree, m7r['free']), (gpop, m7r['free_c'] + 0.2), (t1, DUR['c7-screen-rec'] - 0.2)],
         hold(C_PB, t0, t1), passes('c7-screen-rec', 1, 99, gfree - 0.2, t1, GOLD) + [route('O3', m7r['screen_hit'], m7r['free'], W(33, 'cuts') - 0.2, t1, GOLD),
                                                                                    route(INB, m7r['pop'], DUR['c7-screen-rec'], gpop - 0.3, t1, GOLD, True)],
         [pin(INB, 'SCREENS FOR A RECEIVER', S(33) + 0.2, gpop - 0.1, 'gold'), pin('O3', 'FREE TO THE MIDDLE', gfree, t1, 'gold'),
          pin(INB, 'POPS BACK · THE SAFETY', gpop, t1, 'gold')], maxv=1.12)

    # =========================================================================================== CH8 DIFFERENT SYSTEMS
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Same player · different job')
    t1 = nxt(36)
    clip('08-dia', t0, t1, 'c4-rev-dia', [(t0, m4d['catch'] - 0.6), (W(35, 'trap'), m4d['catch'] + 0.5), (W(35, 'job'), m4d['back']), (W(35, 'reversal'), m4d['across']), (t1, m4d['across_c'] + 0.4)],
         hold(C_PB, t0, t1), dia(t0 + 0.4, W(35, 'trap') - 0.1, WHITE, 0.15) + [trapz('c4-rev-dia', 'O1', m4d['catch'] + 0.2, m4d['back'] + 0.3)] + passes('c4-rev-dia', 1, 99, W(35, 'job'), t1, GOLD),
         [pin(INB, 'FIRST: THE SAFETY OUTLET', W(35, 'job') - 0.2, W(35, 'reversal') - 0.1, 'gold'), pin(INB, 'THEN: THE REVERSAL', W(35, 'reversal'), t1, 'gold')], maxv=1.1)
    item('caption', S(35), t1 + 0.1, text='DIAMOND 1-2-1-1: THE TRAP COMES EARLY')
    t0, t1 = t1, nxt(37)
    gsom = W(36, 'sometimes')
    clip('08-221a', t0, gsom - 0.15, 'c4-rev-221', [(t0, m4z['back'] - 0.4), (gsom - 0.15, m4z['across_c'] + 0.2)], hold(C_REV, t0, gsom - 0.15),
         z221(t0 + 0.2, gsom, WHITE, 0.14) + passes('c4-rev-221', 1, 99, t0, gsom, GOLD), [pin(INB, 'THE REVERSAL PLAYER', W(36, 'reversal') - 0.2, gsom - 0.15, 'gold')], maxv=1.1)
    clip('08-221b', gsom - 0.15, t1, 'c5-middle', [(gsom - 0.15, m5['cut'] - 0.2), (t1, m5['middle_c'] + 0.4)], hold(C_PB, gsom - 0.15, t1),
         z221(gsom, t1, WHITE, 0.14) + passes('c5-middle', 1, 99, gsom, t1, GOLD) + [route(INB, m5['cut'], m5['middle_c'], gsom, t1, GOLD)],
         [pin(INB, 'SOMETIMES THE MIDDLE RECEIVER', gsom, t1, 'gold')], maxv=1.12)
    item('caption', S(36), t1 + 0.1, text='2-2-1: REVERSAL PLAYER · MIDDLE RECEIVER')
    t0, t1 = t1, nxt(38)
    ghe = W(37, 'He')
    hlp = near('c6-gng', INB, m6['catch'] + 0.6)[0]
    clip('08-mana', t0, ghe - 0.15, 'c6-gng', [(t0, m6['inbound'] - 0.3), (W(37, 'help'), m6['catch'] + 0.4), (ghe - 0.15, m6['cut'] + 0.3)], hold(C_PICK, t0, ghe - 0.15),
         manl(t0 + 0.2, ghe) + passes('c6-gng', 0, 0, t0, ghe, GOLD), [pin(hlp, 'LEAVES HIM TO HELP', W(37, 'leaves') - 0.1, ghe - 0.15, 'white')], maxv=1.0)
    clip('08-manb', ghe - 0.15, t1, 'c7-screen-ball', [(ghe - 0.15, m7['screen'] - 1.4), (W(37, 'screener'), m7['screen']), (t1, m7['separation'] + 0.3)],
         [key(ghe - 0.15, C_PB), key(t1, C_SCR)], [route(INB, m7['catch'], m7['screen'], ghe, t1, GOLD)],
         [pin(INB, 'THE CUTTER AND THE SCREENER', ghe, t1, 'gold')], maxv=1.12)
    item('caption', S(37), t1 + 0.1, text='MAN-TO-MAN: CUTTER · SCREENER')
    t0, t1 = t1, chcut(9)
    clip('08-same', t0, t1, 'c1-active', [(t0, m1['back_c']), (t1, m1['sees'] + 0.8)], hold(C_PB, t0, t1), maxv=0.5)
    item('table', t0 + 0.1, t1 + 0.1, heading='SAME PLAYER · DIFFERENT JOB', full=True,
         cols=[{'text': 'DIAMOND 1-2-1-1', 'at': r3(t0 + 0.2)}, {'text': '2-2-1', 'at': r3(t0 + 0.35)}, {'text': 'MAN-TO-MAN', 'at': r3(t0 + 0.5)}],
         rows=[{'label': 'FIRST JOB', 'at': r3(W(38, 'Read') - 0.2), 'cells': ['SAFETY OUTLET', 'REVERSAL PLAYER', 'CUTTER']},
               {'label': 'THEN', 'at': r3(W(38, 'choose') - 0.2), 'cells': ['REVERSAL', 'MIDDLE RECEIVER', 'SCREENER']}])

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → correct execution')
    MM = M
    #  line, fix word, bad play, bad end event, bad caption, red rings, good play, good start, fix caption, gold rings, camera
    MI = [(40, 'Step', 'c1-static', MM['c1-static']['nobody'] + 0.5, 'STAYING OUT OF BOUNDS AFTER THE PASS', [INB],
           'c1-active', MM['c1-active']['inbound'] + 0.1, 'STEP IN AT ONCE', [INB], C_PICK),
          (41, 'Give', 'm-follow', MM['m-follow']['shadow'] + 0.9, 'A SHADOW RIGHT BEHIND THE BALL', [INB],
           'c1-active', MM['c1-active']['catch'] - 0.2, 'AN ANGLE, NOT A SHADOW', [INB], C_PICK),
          (42, 'Move', 'm-lane', MM['m-lane']['fix'] - 0.1, 'STANDING IN THE PASSING LANE', [INB],
           'm-lane', MM['m-lane']['fix'] - 0.1, 'MOVE OUT OF THE LANE', [INB], C_PB),
          (43, 'Look', 'm-noscan', MM['m-noscan']['steal_c'] + 0.3, 'CATCHING WITHOUT A LOOK', [INB],
           'c4-rev-221', MM['c4-rev-221']['back'] - 0.4, 'SCAN BEFORE THE BALL ARRIVES', [INB], C_REV),
          (44, 'Find', 'm-force', MM['m-force']['steal_c'] + 0.4, 'FORCING A COVERED RETURN PASS', ['O1'],
           'c4-denied', MM['c4-denied']['denied'] - 0.4, 'FIND ANOTHER WINDOW', [INB], C_PICK),
          (45, 'When', 'm-nosafety', MM['m-nosafety']['nobody'] + 0.5, 'NO PASS BEHIND THE BALL', [INB],
           'c5-middle', MM['c5-middle']['cut'] + 0.2, 'SOMEBODY REPLACES HIM', ['O2'], C_PB),
          (46, None, 'm-illegal', MM['m-illegal']['inbound_c'] + 0.8, 'ILLEGAL THROW-IN · BALL TO THE OTHER TEAM', [INB], None, 0, '', [], C_END)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.4) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, 'c1-static', [(cut['ch9'], 0.0), (a, 0.6)], hold(C_PB, cut['ch9'], a), maxv=0.3)
        b = nxt(k + 1) if k < 46 else chcut(10)
        gc = r3(W(k, cw) - 0.15) if cw else b
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        extra = []
        if bad == 'm-lane':
            extra = [lane('O1', 'O3', a + 0.4, gc, RED)]
        if bad == 'm-illegal':
            extra = dzone(a + 0.3, gc, RED) + [route(INB, 0.0, MM['m-illegal']['inbound'], a + 0.3, gc, RED, True)]
            item('caption', W(46, 'Moving'), gc, text='MORE THAN 1 M SIDEWAYS FROM THE SPOT: VIOLATION', sub='FIBA Art. 17', tone='red')
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, cm), key(gc, cm)],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.12) for p in rb] + extra, maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        if bad != 'm-illegal':
            item('caption', va + 0.35, gc, text=txt, tone='red')
        else:
            item('caption', va + 0.35, W(46, 'Moving') - 0.1, text=txt, tone='red')
        if good:
            clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, cm), key(b, cm)],
                 passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.12, True) for p in rg], maxv=1.12)
            item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
            item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · then the tactical replay')
    pp = {k: M[k] for k in ('p1', 'p2', 'p3')}
    t1 = r3(S(48) - 0.2)
    clip('10-card', t0, t1, 'p1', [(t0, 0.0), (t1, 0.6)], hold(C_PB, t0, t1), maxv=0.3)
    GS0 = {'p1': pp['p1']['inbound'] - 0.6, 'p2': max(0.0, pp['p2']['inbound'] - 0.6), 'p3': pp['p3']['inbound'] - 0.6}
    GSEND = {'p1': pp['p1']['shot_in'] + 0.3, 'p2': pp['p2']['layup_in'] + 0.3, 'p3': pp['p3']['cross'] + 1.5}
    FOLLOW = {'p1': [(GS0['p1'], C_PB), (pp['p1']['across'], C_REV), (pp['p1']['attack'] + 0.6, C_DEEP), (pp['p1']['three_two'] - 0.4, C_FIN)],
              'p2': [(GS0['p2'], C_PB), (pp['p2']['ahead'], C_DEEP), (pp['p2']['two_one'] - 0.4, C_FIN)],
              'p3': [(GS0['p3'], C_PICK), (pp['p3']['screen'] - 0.6, C_SCR), (pp['p3']['separation'] + 0.4, C_PB), (pp['p3']['ahead'], C_MID)]}
    REPLAY = {}
    for n, (pk, kl, ka) in enumerate([('p1', 48, 49), ('p2', 50, 51), ('p3', 52, 53)]):
        st, gend = r3(S(kl) - 0.2), r3(S(ka) - 0.25)
        gs0 = GS0[pk]
        pe = min(GSEND[pk], gs0 + 1.12 * (gend - st))
        spd = (pe - gs0) / (gend - st)
        g_of = lambda pt, st=st, gs0=gs0, spd=spd: st + (pt - gs0) / spd
        clip(f'10-live{n + 1}', st, gend, pk, [(st, gs0), (gend, pe)], [key(max(st, g_of(pt)), c) for pt, c in FOLLOW[pk]] + [key(gend, FOLLOW[pk][-1][1])], [], [], maxv=1.12)
        item('badge', S(kl) + 0.4, gend, text=f'POSSESSION {n + 1} · GAME SPEED')
        REPLAY[pk] = (gend, nxt(ka + 1))
    # possession 1 replay: diamond, return to the inbounder on the court, across, 3 v 2
    a, b = REPLAY['p1']
    q = pp['p1']
    gth = r3(W(49, 'Three') - 0.15)
    ov = passes('p1', 0, 99, a, b, GOLD)
    pins = [pin(INB, 'BACK TO THE INBOUNDER · ON THE COURT', W(49, 'Back'), W(49, 'across') - 0.1, 'gold'), pin('O2', 'STRAIGHT ACROSS', W(49, 'across'), W(49, 'press') - 0.1, 'gold'),
            pin('X1', 'THE PRESS ARRIVES LATE', W(49, 'press'), gth - 0.1, 'white'), pin('O2', '3 v 2', gth, b, 'gold')]
    clip('10-replay1a', a, gth, 'p1', [(a, q['catch'] - 0.4), (W(49, 'Back'), q['back']), (W(49, 'now'), q['back_c']), (W(49, 'across'), q['across']), (W(49, 'press'), q['attack']), (gth, q['three_two'] - 1.2)],
         [key(a, C_PB), key(W(49, 'press'), C_DEEP), key(gth, C_DEEP)], ov + dia(a + 0.1, W(49, 'Back') - 0.1, WHITE, 0.14) + [trapz('p1', 'O1', q['catch'] + 0.2, q['back'] + 0.3)],
         pins, maxv=1.12)
    clip('10-replay1b', gth, b, 'p1', [(gth, q['three_two'] - 1.0), (b, q['extra_c'] + 0.3)], [key(gth, C_FIN), key(b, push(C_FIN, 0.95), 'linear')],
         ov + [band(['O2', 'O3', 'O5'], gth, b, GOLD, 0.16)], pins, maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # possession 2 replay: 2-2-1, the inbounder in the middle gap, replaced, pass ahead, layup
    a, b = REPLAY['p2']
    q = pp['p2']
    gpa = r3(W(51, 'Pass') - 0.15)
    ov = passes('p2', 0, 99, a, b, GOLD)
    pins = [pin(INB, 'INTO THE MIDDLE GAP · FACE UP', W(51, 'steps'), W(51, 'teammate') - 0.1, 'gold'), pin('O1', 'REPLACES HIM BEHIND THE BALL', W(51, 'teammate'), gpa - 0.1, 'gold'),
            pin('O3', 'PASS AHEAD', gpa, W(51, 'layup') - 0.1, 'gold'), pin('O5', 'LAYUP', W(51, 'layup'), b, 'gold')]
    rep2 = near('p2', 'O4', q['middle_c'] + 0.5, ['O1', 'O2', 'O3', 'O5'])[0]
    pins[1]['player'] = rep2
    clip('10-replay2a', a, gpa, 'p2', [(a, q['catch'] - 0.3), (W(51, 'steps'), q['middle'] - 0.9), (W(51, 'faces'), q['middle_c'] + 0.1), (gpa, q['ahead'] - 0.1)],
         [key(a, C_PB), key(gpa, C_PB)], ov + z221(a + 0.1, W(51, 'steps'), WHITE, 0.14) + [ring(rep2, W(51, 'teammate'), gpa, GOLD, 1.0, True)], pins, maxv=1.12)
    clip('10-replay2b', gpa, b, 'p2', [(gpa, q['ahead'] - 0.1), (W(51, 'layup'), q['two_one_c']), (b, q['layup_in'] + 0.4)], [key(gpa, C_DEEP), key(W(51, 'layup') - 0.3, C_FIN), key(b, C_FIN)],
         ov, pins, maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # possession 3 replay: man-to-man, on-ball screen, separation, the inbounder pops back
    a, b = REPLAY['p3']
    q = pp['p3']
    pins = [pin(INB, 'SCREENS FOR THE BALL HANDLER', W(53, 'screens'), W(53, 'Separation') - 0.1, 'gold'), pin('O1', 'SEPARATION · UP THE FLOOR', W(53, 'Separation'), W(53, 'pops') - 0.1, 'gold'),
            pin(INB, 'POPS BACK TO THE OPEN SIDE', W(53, 'pops'), b, 'gold')]
    clip('10-replay3', a, b, 'p3', [(a, q['catch'] - 0.2), (W(53, 'screens'), q['screen'] - 0.2), (W(53, 'Separation'), q['separation']), (W(53, 'pops'), q['separation'] + 1.2), (b, q['ahead_c'] + 0.6)],
         [key(a, C_PICK), key(W(53, 'screens'), C_SCR), key(W(53, 'pops'), C_PB), key(b, C_MID)],
         passes('p3', 0, 99, a, b, GOLD) + manl(a + 0.1, W(53, 'screens')) + [sep('O1', 'X1', W(53, 'Separation') - 0.1, W(53, 'pops')),
                                                                            route(INB, q['pop'], q['ahead_c'] + 0.6, W(53, 'pops') - 0.3, b, GOLD, True)], pins, maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')

    # =========================================================================================== SUMMARY + OUTRO
    t0 = b
    cut['summary'] = r3(S(54) - 0.1)
    t1 = nxt(55)
    clip('11-summary', t0, t1, 'c1-active', [(t0, 0.6), (t1, DUR['c1-active'])], [key(t0, C_SUM), key(t1, push(C_SUM, 0.97), 'linear')], maxv=1.0)
    item('summary', cut['summary'], t1 + 0.3, heading='THE INBOUNDER · THE FIFTH ATTACKER', items=[
        {'text': 'STEP IN LEGALLY', 'at': r3(W(54, 'Step') - 0.1)}, {'text': 'GIVE A SAFE PASS BACK', 'at': r3(W(54, 'Give') - 0.1)},
        {'text': 'REVERSE · FILL THE MIDDLE', 'at': r3(W(54, 'Reverse') - 0.1)}, {'text': 'CUT · SCREEN', 'at': r3(W(54, 'cut') - 0.1)},
        {'text': 'ALWAYS A PASS BEHIND THE BALL', 'at': r3(W(54, 'always') - 0.1)}])
    t0 = t1
    cut['outro'] = r3(W(55, 'E2A') - 0.4)
    t1 = cut['outro']
    clip('11-five', t0, t1, 'c4-rev-dia', [(t0, m4d['back'] - 0.3), (t1, m4d['across_c'] + 0.3)], [key(t0, C_REV), key(t1, push(C_REV, 0.95), 'linear')],
         passes('c4-rev-dia', 0, 9, t0, t1, GOLD), [pin(INB, 'USE ALL FIVE', S(55) + 0.1, t1, 'gold')], maxv=1.0)
    item('caption', S(55), t1 + 0.2, text='USE ALL FIVE PLAYERS')
    clip('11-end', t1, END, 'p1', [(t1, DUR['p1'] - 0.01), (END, DUR['p1'])], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    # legend: offence + the defence system of the clip on screen (merged windows; none over the table / summary)
    no_leg = [(S(38) - 0.3, chcut(9)), (cut['summary'] - 0.3, END)]
    segs = []
    for a, b, sy in sorted(SYSW):
        a = max(a, cut['ch1'] + 0.3)
        if b <= a or any(x <= a and b <= y for x, y in no_leg):
            continue
        for x, y in no_leg:
            if a < x < b:
                b = x
        if segs and segs[-1][2] == sy and a - segs[-1][1] < 0.3:
            segs[-1][1] = b
        else:
            segs.append([a, b, sy])
    # absorb flashes < 2.5 s into the previous window (no legend flicker)
    out = []
    for s_ in segs:
        if out and s_[1] - s_[0] < 2.5 and s_[0] - out[-1][1] < 0.3:
            out[-1][1] = s_[1]
        elif out and out[-1][2] == s_[2] and s_[0] - out[-1][1] < 0.3:
            out[-1][1] = s_[1]
        else:
            out.append(list(s_))
    for a, b, sy in out:
        item('legend2', a, b, off='OFFENSE 1–5 · GOLD RING = INBOUNDER (4)', **{'def': SYS_TXT[sy]})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    shots.sort(key=lambda x: x['at'])        # E2ALearn picks the shot by order: keep it sorted by start (E2AL-035 gotcha)
    ep = {'id': 'e2al-055-press-break-inbounder', 'title': 'E2A LEARN 055 - Press Break Using the Inbounder', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'legend': out,
            'cams': {'FULL': C_FULL, 'PB': C_PB, 'PICK': C_PICK, 'PICKL': C_PICKL, 'END': C_END, 'ENDW': C_ENDW, 'REV': C_REV, 'SCR': C_SCR, 'MID': C_MID, 'DEEP': C_DEEP, 'FIN': C_FIN}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al055.fit.words.json'))
    ap.add_argument('--voice', default='e2al055/voice.wav')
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
