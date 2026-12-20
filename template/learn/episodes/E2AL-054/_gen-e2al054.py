#!/usr/bin/env python3
"""E2A LEARN 054 - The Full-Court Man-to-Man Press (E2AL-054). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Defence view of controlled full-court man-to-man pressure (offence view = E2AL-019; same kit learn/lib/manpress.py,
labels D1-D5). New reusable layer learn/lib/contain.py: the role each defender really plays (BALL / DENY / HELP / DEEP /
TRAP, from the rules timeline written into every play), assignment tethers (defender -> his CURRENT man, coral when
stretched = lost or switched), the arm's-length cushion bar and the containment wedge (the middle he takes away).
Gold = correct defence, red only for errors.

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al054.fit.words.json, from _voice.py and
the ONE Nathaniel take). Chapter 10 plays possession 1 at game speed inside the long pause after "Possession one, at game
speed.", then the tactical replay. Chapter 9: MISTAKE #N, then CORRECT EXECUTION.

  python3 learn/episodes/E2AL-054/_gen-e2al054.py --voice e2al054/mix.final.wav --out /tmp/e2al54/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
import contain as CK  # noqa: E402  (E2AL-054 reusable roles / containment overlays)

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al54-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding full-court individual pressure', 'Initial defensive assignments', 'On-ball containment',
            'Turning the ball handler', 'Off-ball defensive responsibilities', 'Defending screens in the backcourt',
            'Selective trapping', 'Transition into half-court defense', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 10, 15, 20, 24, 29, 34, 38, 46]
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


line = lambda pts, fr, to, color=GOLD: {'type': 'route', 'player': 'X5', 't0': 0, 't1': 0.01, 'pts': [E(*p) for p in pts], 'noHead': True,
                                        'color': color, 'from': fr, 'to': to}


def CK_gap(play, t):
    """the gap helper's spot (D3 at play time t, coach frame)"""
    return pos_d(play, 'X3', t)


def pos_d(play, pid, t):
    a = play['tracks'][pid]
    for p, q in zip(a, a[1:]):
        if p[0] <= t <= q[0]:
            u = (t - p[0]) / max(1e-6, q[0] - p[0])
            return -(p[1] + u * (q[1] - p[1])), p[2] + u * (q[2] - p[2])
    return -a[-1][1], a[-1][2]


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi). Interceptions keep the red tone of a mistake clip."""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def links(fr, to, pairs=None, color=WHITE):
    """man-to-man links (defender -> his man)"""
    pairs = pairs or [(f'X{i}', f'O{i}') for i in range(1, 6)]
    return [{'type': 'passLane', 'src': x, 'dst': o, 'color': color, 'w': 0.7, 'from': fr, 'to': to} for x, o in pairs]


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

    END = r3(max(Ee(54) + 3.6, 359.984))            # V3: the 001 closing line is 0.66 s shorter; the end card keeps the V2 length (same music bed and mix)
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
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)            # cut 0.2 s before a line

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    def teth(play, fr, to, ids=DEF, pfrom=None, pto=None):
        return CK.assignment_tethers(PL[play], fr, to, ids, pfrom, pto)

    def roles(play, pt, fr, to, ids=DEF):
        return CK.role_pins(PL[play], pt, fr, to, pin, ids)

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    gn = W(0, 'Not')
    gf = W(0, 'Five')
    g1 = M['g1-control']
    clip('00-intro', t0, gn - 0.2, 'c2-align', [(t0, 0.0), (gn - 0.2, 4.6)], [key(0, C_INTRO), key(gn - 0.2, C_FULL)], teth('c2-align', 1.2, gn - 0.2), [], maxv=0.9)
    clip('00-hook', gn - 0.2, t1, 'g1-control', [(gn - 0.2, g1['catch'] + 0.4), (t1, g1['turn2'] + 0.8)], [key(gn - 0.2, C_ACT), key(t1, push(C_ACT, 0.95), 'linear')],
         teth('g1-control', gf - 0.1, t1) + [CK.cushion('X1', 'O1', W(0, 'total') - 0.1, t1)],
         [pin('X1', 'NO GAMBLING', gn, gf - 0.1, 'white'), pin('X1', 'CONTROL', W(0, 'total'), t1, 'gold')], maxv=1.0)
    item('intro', 0, gn - 0.25, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE FULL-COURT', 'MAN-TO-MAN PRESS'],
         sub='Controlled pressure. Not a gamble.', code='E2AL-054')
    item('caption', gn, gf - 0.1, text='NOT GAMBLING FOR STEALS')
    item('caption', gf, t1 + 0.2, text='FIVE MATCHUPS · 28 METRES · TOTAL DISCIPLINE')

    # =========================================================================================== CH1 UNDERSTANDING
    t0 = cut['ch1']
    chapter(1, t0, 'Control, not steals')
    t1 = nxt(3)
    ge = W(2, 'Every')
    clip('01-every', t0, t1, 'c2-align', [(t0, 0.3), (t1, 5.2)], hold(C_BACK, t0, t1), teth('c2-align', ge - 0.1, t1),
         [pin('X1', 'D1 → 1', ge, t1), pin('X2', 'D2 → 2', ge + 0.1, t1), pin('X3', 'D3 → 3', ge + 0.2, t1), pin('X4', 'D4 → 4', ge + 0.3, t1),
          pin('X5', 'D5 → 5', ge + 0.4, t1)], maxv=0.6)
    item('caption', ge, W(2, 'The') - 0.1, text='EVERY DEFENDER PICKS UP HIS OWN MAN · BEFORE THE THROW-IN')
    item('caption', W(2, 'It', 0), t1 + 0.1, text='THE GOAL IS CONTROL, NOT THE STEAL')
    t0, t1 = t1, nxt(4)
    tb = M['c4-turn']
    clip('01-goals', t0, t1, 'c4-turn', [(t0, tb['catch'] + 0.3), (t1, tb['cross'] + 0.4)], hold(C_ACT_P, t0, t1),
         [CK.cushion('X1', 'O1', t0 + 0.4, t1), ring('O1', W(3, 'take') - 0.1, t1, WHITE, 1.0)],
         [pin('X1', 'D1 · BALL', t0 + 0.3, t1, 'gold')], maxv=0.9)
    item('point', t0 + 0.1, t1 + 0.2, heading='The objectives', items=[
        {'text': 'Disrupt their organization', 'at': r3(W(3, 'Disrupt') - 0.05)}, {'text': 'Physical and mental pressure', 'at': r3(W(3, 'physical') - 0.1)},
        {'text': 'Take time off the clock', 'at': r3(W(3, 'take') - 0.05)}, {'text': '8 seconds to cross half court · FIBA Art. 28', 'at': r3(W(3, 'Eight') - 0.05), 'tone': 'white'}])
    t0, t1 = t1, nxt(5)
    c3m = M['c3-contain']
    clip('01-balance', t0, t1, 'c3-contain', [(t0, c3m['zig1']), (t1, c3m['slow'] + 0.6)], hold(C_MID, t0, t1),
         [CK.cushion('X1', 'O1', t0 + 0.2, t1), band(['X2', 'X3', 'X5'], W(4, 'while') - 0.1, t1, WHITE, 0.14)],
         [pin('X1', 'EVERY DRIBBLE HARD', S(4) + 0.1, W(4, 'while') - 0.1, 'gold'), pin('X5', 'BALANCED · BEHIND THE BALL', W(4, 'while'), t1, 'white')], maxv=0.9)
    item('caption', W(4, 'while'), t1 + 0.1, text='THE DEFENSE STAYS BALANCED BEHIND THE BALL')
    t0, t1 = t1, chcut(2)
    clip('01-vs', t0, t1, 'c2-align', [(t0, 1.0), (t1, 5.0)], hold(C_FULL, t0, t1), teth('c2-align', t0, t1), maxv=0.5)
    gz, gh = W(5, 'zone'), W(5, 'Here')
    item('table', t0 + 0.05, t1 + 0.3, heading='THREE WAYS TO PRESS FULL COURT', cols=[
        {'text': 'MAN-TO-MAN', 'at': r3(gh - 0.1)}, {'text': 'RUN AND JUMP', 'at': r3(W(5, 'run') - 0.1)}, {'text': 'ZONE PRESS', 'at': r3(gz - 0.1)}],
         rows=[{'label': 'You guard', 'at': r3(t0 + 0.2), 'cells': ['Your man', 'Your man, then a switch', 'An area']},
               {'label': 'Leaving your man', 'at': r3(W(5, 'leave') - 0.1), 'cells': ['Never on purpose', 'On purpose (the jump)', 'By design']},
               {'label': 'Traps', 'at': r3(W(5, 'trapping') - 0.1), 'cells': ['Selective, a choice', 'Built into the jump', 'Fixed spots']}], hi=[0])

    # =========================================================================================== CH2 ASSIGNMENTS
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'All ten, before the throw-in')
    t1 = nxt(8)
    gd4 = W(7, 'D4')
    clip('02-ten', t0, gd4 - 0.15, 'c2-align', [(t0, 0.0), (gd4 - 0.15, 1.6)], hold(C_FULL, t0, gd4 - 0.15), teth('c2-align', S(7), gd4), maxv=0.6)
    clip('02-inb', gd4 - 0.15, t1, 'c2-align', [(gd4 - 0.15, 1.6), (t1, 3.6)], hold(C_INB, gd4 - 0.15, t1),
         [ring('X4', gd4, t1, GOLD, 1.0, True), CK.contain_wedge(PL['c2-align'], 'X4', 2.0, W(7, 'taking'), t1)],
         [pin('X4', 'D4 · ARMS UP', gd4, W(7, 'step') - 0.1, 'gold'), pin('X4', 'A STEP INSIDE THE LINE', W(7, 'step'), W(7, 'taking') - 0.1, 'gold'),
          pin('X4', 'TAKES AWAY THE MIDDLE', W(7, 'taking'), t1, 'gold')], maxv=0.8)
    item('caption', S(7), gd4 - 0.1, text='ALL TEN PLAYERS BEFORE THE THROW-IN')
    t0, t1 = t1, nxt(9)
    clip('02-deny', t0, t1, 'c2-align', [(t0, 2.0), (t1, 4.6)], hold(C_CATCH, t0, t1),
         [lane('O4', 'O1', S(8), t1, RED), lane('O4', 'O2', S(8) + 0.1, t1, RED), ring('X1', S(8), t1, GOLD, 1.0), ring('X2', S(8), t1, GOLD, 1.0)],
         [pin('X1', 'D1 · DENY', S(8) + 0.1, t1, 'gold'), pin('X2', 'D2 · DENY', S(8) + 0.2, t1, 'gold')], maxv=0.6)
    item('caption', S(8), W(8, 'always') - 0.1, text='A HAND AND A FOOT IN THE PASSING LANE')
    item('caption', W(8, 'always'), t1 + 0.1, text='ALWAYS SEE MAN AND BALL')
    t0, t1 = t1, chcut(3)
    gd5 = W(9, 'D5')
    clip('02-deep', t0, t1, 'c2-align', [(t0, 2.4), (t1, 5.4)], hold(C_FULL, t0, t1),
         [ring('X3', S(9), gd5, GOLD, 1.0), ring('X5', gd5 - 0.1, t1, GOLD, 1.05, True), line([(-7.4, 11.0), (7.4, 11.0)], gd5 + 0.3, t1, GOLD)],
         [pin('X3', 'D3 · THE MIDDLE', S(9) + 0.1, gd5 - 0.1, 'gold'), pin('X5', 'D5 · DEEP', gd5, t1, 'gold')], maxv=0.8)
    item('caption', gd5, t1 + 0.1, text='D5 STAYS DEEPER THAN THE DEEPEST ATTACKER')

    # =========================================================================================== CH3 CONTAINMENT
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Stay in front · stay legal')
    t1 = nxt(12)
    clip('03-in', t0, t1, 'c3-contain', [(t0, c3m['inbound'] - 0.4), (t1, c3m['zig1'] + 0.4)], hold(C_CATCH, t0, t1),
         passes('c3-contain', 0, 3, t0, t1, WHITE) + [ring('X1', W(11, 'D1'), t1, GOLD, 1.0)],
         [pin('X1', 'LOW STANCE', W(11, 'stance') - 0.1, W(11, 'feet') - 0.1, 'gold'), pin('X1', 'FEET WIDER THAN SHOULDERS', W(11, 'feet'), t1, 'gold')], maxv=0.7)
    t0, t1 = t1, nxt(13)
    clip('03-dist', t0, t1, 'c3-contain', [(t0, c3m['zig1'] + 0.4), (t1, c3m['zig2'] + 0.3)], hold(push(C_CATCH, 0.9), t0, t1),
         [CK.cushion('X1', 'O1', S(12) + 0.2, t1)],
         [pin('X1', "AN ARM'S LENGTH", W(12, 'about'), W(12, 'Close') - 0.1, 'gold'), pin('X1', 'PRESSURE THE BALL', W(12, 'Close'), W(12, 'far') - 0.1, 'gold'),
          pin('X1', 'REACT TO THE FIRST STEP', W(12, 'far'), t1, 'gold')], maxv=0.6)
    item('caption', S(12), t1 + 0.1, text="DISTANCE: ABOUT AN ARM'S LENGTH")
    t0, t1 = t1, nxt(14)
    gs, gw = W(13, 'Slide', 0), W(13, 'When')
    clip('03-feet', t0, t1, 'c3-contain', [(t0, c3m['zig2'] + 0.3), (gw, c3m['slow'] + 0.3), (W(13, 'open'), c3m['burst'] + 0.2), (t1, c3m['cross'] + 0.6)],
         [key(t0, C_ACT), key(gw, C_ACT), key(t1, C_MID)],
         [CK.contain_wedge(PL['c3-contain'], 'X1', c3m['zig2'] + 0.5, S(13), gs), CK.cushion('X1', 'O1', gs, t1), ring('O1', gw, t1, WHITE, 1.0)],
         [pin('X1', 'INSIDE SHOULDER · HIPS LOW', S(13) + 0.1, gs - 0.1, 'gold'), pin('X1', 'SLIDE · NO CROSSING', gs, gw - 0.1, 'gold'),
          pin('O1', 'CHANGE OF SPEED', gw, W(13, 'open') - 0.1, 'white'), pin('X1', 'OPEN THE HIP · RUN', W(13, 'open'), W(13, 'slide', 1) - 0.1, 'gold'),
          pin('X1', 'SLIDE AGAIN', W(13, 'slide', 1), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(4)
    m3 = M['m3-reach']
    gr = W(14, 'A')
    clip('03-hands', t0, gr - 0.15, 'c3-contain', [(t0, c3m['burst'] - 1.2), (gr - 0.15, c3m['burst'] + 0.6)], hold(C_ACT, t0, gr - 0.15),
         [CK.cushion('X1', 'O1', t0, gr - 0.15)], [pin('X1', 'HANDS ACTIVE · LEGAL', S(14) + 0.1, gr - 0.15, 'gold')], maxv=0.9)
    clip('03-reach', gr - 0.15, t1, 'm3-reach', [(gr - 0.15, m3['foul'] - 1.0), (t1, m3['foul'] + 1.2)], hold(C_ACT, gr - 0.15, t1),
         [ring('X1', gr, t1, RED, 1.05)], [pin('X1', 'FOUL', W(14, 'free') - 0.2, t1, 'red')], maxv=0.9)
    item('caption', S(14), W(14, 'No') - 0.1, text='HANDS ACTIVE, BUT LEGAL')
    item('caption', W(14, 'No'), gr - 0.1, text='NO HAND-CHECKING')
    item('caption', gr, t1 + 0.1, text='A REACH-IN = FREE THROWS OR A FREE LANE', tone='red')

    # =========================================================================================== CH4 TURNING
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Beat him to the spot')
    t1 = nxt(17)
    clip('04-turn', t0, t1, 'c4-turn', [(t0, tb['catch'] + 0.6), (W(16, 'middle') + 0.2, tb['turn1'] - 0.2), (W(16, 'beat'), tb['to_side'] + 1.2),
                                       (W(16, 'change'), tb['turn2']), (t1, tb['turn2'] + 0.8)], hold(C_ACT, t0, t1),
         [CK.contain_wedge(PL['c4-turn'], 'X1', tb['turn1'] - 0.2, S(16), W(16, 'When') - 0.1), route('O1', tb['catch'], tb['turn3'], W(16, 'When'), t1, WHITE)],
         [pin('X1', 'TAKE AWAY THE MIDDLE', S(16) + 0.1, W(16, 'When') - 0.1, 'gold'), pin('X1', 'BEAT HIM TO THE SPOT', W(16, 'beat'), W(16, 'change') - 0.1, 'gold'),
          pin('O1', 'TURN', W(16, 'change'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(18)
    clip('04-time', t0, t1, 'c4-turn', [(t0, tb['turn2'] + 0.8), (t1, tb['cross'] + 0.3)], hold(C_MID, t0, t1),
         [route('O1', tb['catch'], tb['cross'], t0, t1, WHITE)],
         [pin('O1', 'TURN 1 · 2 · 3', t0 + 0.1, W(17, 'eight-second') - 0.1, 'white'), pin('O1', '8-SECOND COUNT', W(17, 'eight-second'), t1, 'gold')], maxv=1.0)
    item('caption', S(17), t1 + 0.1, text='EVERY TURN COSTS TIME · THE 8-SECOND COUNT WORKS FOR YOU', sub='FIBA Art. 28')
    t0, t1 = t1, nxt(19)
    clip('04-side', t0, t1, 'c4-turn', [(t0, tb['to_side'] + 0.2), (t1, tb['turn2'] + 0.4)], hold(C_ACT, t0, t1),
         [line([(7.5, 21.0), (7.5, 14.0)], W(18, 'sideline', 1) - 0.1, t1, GOLD), ring('X3', W(18, 'help') - 0.1, W(18, 'sideline', 1), WHITE, 1.0)],
         [pin('X3', 'HELP READY', W(18, 'help'), W(18, 'sideline', 1) - 0.1, 'white'), pin('X1', 'SIDELINE = EXTRA DEFENDER', W(18, 'sideline', 1), t1, 'gold')], maxv=0.8)
    t0, t1 = t1, chcut(5)
    clip('04-gap', t0, t1, 'c4-turn', [(t0, tb['try_mid'] - 0.2), (t1, tb['turn1'] + 0.6)], hold(C_MID, t0, t1),
         [ring('X3', S(19), t1, GOLD, 1.0, True), space(*CK_gap(PL['c4-turn'], tb['turn1'] - 0.4), S(19) + 0.3, t1, r=1.1)],
         [pin('X3', 'D3 · IN THE GAP', S(19) + 0.1, t1, 'gold')], maxv=0.8)
    item('caption', S(19), t1 + 0.1, text='THE NEAREST TEAMMATE SITS IN THE GAP')

    # =========================================================================================== CH5 OFF-BALL
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Deny · help · protect the deep pass')
    t1 = nxt(22)
    sh = M['c5-shift']
    gt = W(21, 'Two')
    gev = W(21, 'Every')
    clip('05-shift', t0, t1, 'c5-shift', [(t0, sh['catch'] + 0.4), (gev, sh['reverse'] - 0.1), (t1, sh['reverse_c'] + 1.6)], hold(C_BACK, t0, t1),
         passes('c5-shift', 4, 9, gev, t1, WHITE) + teth('c5-shift', gev, t1, ['X1', 'X2', 'X3', 'X4']),
         roles('c5-shift', sh['catch'] + 0.9, S(21) + 0.1, gev - 0.05, ['X2', 'X3']) + roles('c5-shift', sh['reverse_c'] + 0.5, gev + 0.6, t1), maxv=1.0)
    item('caption', S(21), gt - 0.1, text='ONE PASS AWAY: DENY')
    item('caption', gt, gev - 0.1, text='TWO PASSES AWAY: SINK TO THE MIDDLE')
    item('caption', gev, t1 + 0.1, text='EVERY PASS MOVES ALL FOUR DEFENDERS')
    t0, t1 = t1, nxt(23)
    clip('05-deep', t0, t1, 'c5-backdoor', [(t0, 4.6), (t1, 7.4)], hold(C_FULL, t0, t1),
         [ring('X5', S(22), t1, GOLD, 1.05, True), line([(-7.4, 9.0), (7.4, 9.0)], W(22, 'deepest') - 0.1, t1, GOLD)],
         [pin('X5', 'D5 · BEHIND THE BALL', W(22, 'deepest'), t1, 'gold')], maxv=0.9)
    item('caption', S(22), t1 + 0.1, text='PROTECT THE LONG PASS FIRST')
    t0, t1 = t1, chcut(6)
    bd = M['c5-backdoor']
    clip('05-backdoor', t0, t1, 'c5-backdoor', [(t0, bd['backdoor'] - 0.6), (W(23, 'turn'), bd['backdoor'] + 0.2), (t1, DUR['c5-backdoor'] - 0.2)], hold(C_BACK, t0, t1),
         [route('O2', bd['backdoor'], DUR['c5-backdoor'], S(23), t1, WHITE), ring('X2', W(23, 'turn') - 0.1, t1, GOLD, 1.0, True)] + teth('c5-backdoor', S(23), t1, ['X2']),
         [pin('O2', 'BACKDOOR', S(23) + 0.3, W(23, 'turn') - 0.1, 'white'), pin('X2', 'HEAD TURNS WITH HIM', W(23, 'turn'), W(23, 'run') - 0.1, 'gold'),
          pin('X2', 'RUNS HIS CUT', W(23, 'run'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH6 SCREENS
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Talk · over the top · show and recover')
    t1 = nxt(26)
    ov = M['c6-over']
    gbs = W(25, 'Ball')
    clip('06-call', t0, t1, 'c6-over', [(t0, ov['catch'] + 0.3), (gbs, ov['screen'] + 0.1), (t1, ov['use'] - 0.1)], hold(C_CATCH, t0, t1),
         [route('O3', ov['catch'], ov['screen'], S(25), t1, WHITE), ring('X3', W(25, 'calls') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X3', '"BALL SCREEN!"', W(25, 'calls'), t1, 'gold'), pin('O3', 'SCREEN', S(25) + 0.2, t1, 'white')], maxv=0.9)
    item('caption', W(25, 'calls'), t1 + 0.1, text='THE SCREENER’S DEFENDER CALLS IT · EARLY AND LOUD')
    t0, t1 = t1, nxt(27)
    gsh = W(26, 'shows')
    clip('06-over', t0, t1, 'c6-over', [(t0, ov['use'] - 0.1), (W(26, 'over') + 0.2, ov['use'] + 0.4), (gsh, ov['show'] + 0.4), (W(26, 'recovers'), ov['recover'] + 0.2),
                                         (t1, ov['recover'] + 1.6)], hold(C_CATCH, t0, t1),
         [route('X1', ov['use'] - 0.1, ov['use'] + 0.8, S(26), gsh, GOLD), ring('X3', gsh - 0.1, t1, GOLD, 1.0),
          route('O3', ov['recover'] + 0.1, ov['recover'] + 1.6, gsh, t1, WHITE)] + teth('c6-over', W(26, 'recovers'), t1, ['X1', 'X3']),   # V3: the screener opens AWAY from the drive
         [pin('X1', 'OVER THE TOP · ATTACHED', W(26, 'over'), gsh - 0.1, 'gold'), pin('X3', 'SHOWS', gsh, W(26, 'recovers') - 0.1, 'gold'),
          pin('X3', 'RECOVERS', W(26, 'recovers'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, nxt(28)
    sw = M['c6-switch']
    clip('06-switch', t0, t1, 'c6-switch', [(t0, sw['use'] - 0.6), (W(27, 'switch'), sw['switch'] - 0.1), (t1, sw['switch'] + 2.0)], hold(C_CATCH, t0, t1),
         teth('c6-switch', W(27, 'Both') - 0.2, t1, ['X1', 'X3']),
         [pin('X1', '"SWITCH!"', W(27, 'Both'), W(27, 'new') - 0.1, 'gold'), pin('X3', '"SWITCH!"', W(27, 'Both') + 0.1, W(27, 'new') - 0.1, 'gold'),
          pin('X3', 'D3 → 1', W(27, 'new'), t1, 'gold'), pin('X1', 'D1 → 3', W(27, 'new') + 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(27), W(27, 'Both') - 0.1, text='TOO TIGHT? SWITCH')
    item('caption', W(27, 'Both'), t1 + 0.1, text='BOTH CALL IT · NEW MATCHUPS AT ONCE')
    t0, t1 = t1, chcut(7)
    clip('06-rules', t0, t1, 'c6-over', [(t0, ov['recover'] + 0.3), (t1, DUR['c6-over'] - 0.2)], hold(C_MID, t0, t1),
         teth('c6-over', t0, t1) + [CK.cushion('X1', 'O1', t0, t1)], maxv=0.9)
    item('caption', S(28), t1 + 0.1, text='THE SCREEN CHANGES THE PATH, NOT THE RULES')

    # =========================================================================================== CH7 SELECTIVE TRAPPING
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'A choice, not the system')
    t1 = nxt(31)
    tr = M['c7-trap']
    gtw = W(30, 'Trap')
    clip('07-when', t0, t1, 'c7-trap', [(t0, tr['catch'] + 0.6), (W(30, 'turns'), tr['back'] - 0.2), (t1, tr['back'] + 0.7)], hold(C_ACT, t0, t1),
         [ring('O1', W(30, 'turns') - 0.1, t1, WHITE, 1.0), line([(7.5, 22.0), (7.5, 15.0)], W(30, 'sideline') - 0.2, t1, GOLD)],
         [pin('O1', 'TURNS HIS BACK', W(30, 'turns'), W(30, 'picks') - 0.1, 'white'), pin('O1', 'NEAR THE SIDELINE', W(30, 'picks'), t1, 'white')], maxv=0.8)
    item('caption', S(30), gtw - 0.1, text='TRAPS ARE A CHOICE, NOT THE SYSTEM')
    item('caption', gtw, t1 + 0.1, text='TRAP WHEN HE TURNS HIS BACK · OR PICKS UP NEAR THE SIDELINE')
    t0, t1 = t1, nxt(32)
    gcl = W(31, 'Closely')
    clip('07-commit', t0, t1, 'c7-trap', [(t0, tr['commit'] - 0.3), (W(31, 'arrives'), tr['back'] + 0.3), (gcl, tr['trap'] + 0.2), (t1, tr['trap'] + 1.2)],
         [key(t0, C_ACT), key(t1, push(C_ACT, 0.92), 'linear')],
         [ring('X2', S(31), gcl, GOLD, 1.0, True), trap_area('c7-trap', tr['trap'] + 0.3, W(31, 'Hands') - 0.1, t1, 'X1', 'X2')] + [{**CK.cushion('X2', 'O1', gcl, t1, WHITE)}],
         [pin('X2', 'COMMITS · ARRIVES BEFORE THE PASS', S(31) + 0.2, W(31, 'Hands') - 0.1, 'gold'), pin('X1', 'HANDS HIGH · NO REACHING', W(31, 'Hands'), gcl - 0.1, 'gold'),
          pin('O1', '5 SECONDS · CLOSELY GUARDED', gcl, t1, 'white')], maxv=0.9)
    item('caption', gcl, t1 + 0.1, text='HOLDING THE BALL WITHIN 1 M OF A DEFENDER: 5 SECONDS', sub='FIBA Art. 27')
    t0, t1 = t1, nxt(33)
    clip('07-rotate', t0, t1, 'c7-trap', [(t0, tr['rotate'] - 0.1), (W(32, 'Leave'), tr['trap'] + 0.4), (t1, tr['steal_c'] + 0.6)], hold(C_BACK, t0, t1),
         [route('X3', tr['rotate'], tr['trap'] + 0.6, S(32), t1, GOLD), route('X4', tr['rotate'], tr['trap'] + 0.6, S(32), t1, GOLD), ring('O3', W(32, 'Leave'), t1, WHITE, 1.0)] +
         passes('c7-trap', 8, 10, W(32, 'Leave'), t1, GOLD),
         [pin('X3', 'D3 · UP THE LINE', S(32) + 0.2, t1, 'gold'), pin('X4', 'D4 · THE MIDDLE', S(32) + 0.3, t1, 'gold'), pin('X5', 'D5 · DEEPEST', S(32) + 0.4, t1, 'gold'),
          pin('O3', 'FARTHEST · LEFT OPEN', W(32, 'Leave'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, chcut(8)
    es = M['c7-escape']
    clip('07-escape', t0, t1, 'c7-escape', [(t0, es['escape'] - 0.4), (W(33, 'sprints'), es['sprint'] + 0.2), (t1, DUR['c7-escape'])], hold(C_BACK, t0, t1),
         passes('c7-escape', 8, 9, t0, t1, WHITE) + teth('c7-escape', W(33, 'sprints'), t1),
         [pin('X2', 'SPRINT BACK', W(33, 'sprints'), W(33, 'Then') - 0.1, 'gold'), pin('X1', 'FIND A MAN', W(33, 'finds') - 0.1, W(33, 'Then') - 0.1, 'gold'),
          pin('X4', '"I GOT 4!"', W(33, 'Then'), t1, 'gold')], maxv=1.0)
    item('caption', S(33), t1 + 0.1, text='THE BALL ESCAPES: SPRINT BACK · FIND A MAN · TALK')

    # =========================================================================================== CH8 HALF COURT
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Same matchups · no reset')
    hf = M['c8-half']
    t1 = nxt(36)
    clip('08-cross', t0, t1, 'c8-half', [(t0, 0.0), (W(35, 'Same'), 2.6), (t1, 3.6)], [key(t0, C_MID), key(t1, C_FRONT)],
         teth('c8-half', W(35, 'Same') - 0.1, t1) + [line([(-7.5, 14.0), (7.5, 14.0)], S(35), W(35, 'Same'), GOLD)],
         [pin('X3', 'D3 → 1', W(35, 'Same'), t1, 'gold'), pin('X1', 'D1 → 3', W(35, 'Same') + 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(35), W(35, 'Same') - 0.1, text='PRESSURE BECOMES HALF-COURT MAN-TO-MAN')
    item('caption', W(35, 'Same'), t1 + 0.1, text='SAME MATCHUPS · NO RESET')
    t0, t1 = t1, nxt(37)
    clip('08-call', t0, t1, 'c8-half', [(t0, 3.0), (t1, 4.7)], hold(C_FRONT, t0, t1), teth('c8-half', t0, t1, ['X1', 'X3']),
         [pin('X3', '"KEEP IT!"', W(36, 'call') - 0.1, W(36, 'never') - 0.1, 'gold'), pin('O1', 'NEVER DURING A DRIVE', W(36, 'never'), t1, 'white')], maxv=0.6)
    item('caption', S(36), W(36, 'Keep') - 0.1, text='A SWITCH CHANGED THE MATCHUPS? CALL IT')
    item('caption', W(36, 'Keep'), t1 + 0.1, text='KEEP IT · OR SWITCH BACK ON A DEAD MOMENT')
    t0, t1 = t1, chcut(9)
    clip('08-finish', t0, t1, 'c8-half', [(t0, hf['wing'] - 0.2), (t1, DUR['c8-half'])], hold(C_FRONT, t0, t1),
         passes('c8-half', 4, 5, t0, t1, WHITE) + roles('c8-half', hf['settle'] + 0.6, t0 + 0.6, t1), [], maxv=0.9)
    item('caption', S(37), t1 + 0.1, text='THE PRESS BOUGHT TIME · THE HALF-COURT DEFENSE FINISHES IT')

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Incorrect → correct')
    MI = [(39, 'Give', 'm1-close', M['m1-close']['blowby'] + 0.6, 'PRESSURE WITHOUT CONTAINMENT', ['X1'], 'c3-contain', c3m['burst'] - 0.6, 'GIVE A STEP, STAY IN FRONT', ['X1'], C_ACT),
          (40, 'Shade', 'm2-lane', M['m2-lane']['middle'] + 1.6, 'OPENING THE DRIVING LANE', ['X1'], 'c4-turn', tb['try_mid'] + 0.2, 'SHADE THE INSIDE SHOULDER', ['X1'], C_ACT),
          (41, 'Move', 'm3-reach', M['m3-reach']['foul'] + 0.3, 'REACH-IN FOUL FROM BEHIND', ['X1'], 'c3-contain', c3m['slow'], 'MOVE YOUR FEET', ['X1'], C_ACT),
          (42, 'See', 'm4-lost', M['m4-lost']['long'] + 0.4, 'LOSING YOUR MAN · BALL WATCHING', ['X2'], 'c5-backdoor', bd['backdoor'] - 0.2, 'SEE MAN AND BALL', ['X2'], C_BACK),
          (43, None, 'm5-gamble', M['m5-gamble']['4v3'] + 0.4, 'GAMBLING FOR THE INTERCEPTION · 4 v 3', ['X2'], 'c5-shift', sh['catch'] + 0.6, 'NO BLIND JUMPS', ['X2'], C_BACK),
          (44, None, 'm6-nodeep', M['m6-nodeep']['long_c'] + 0.3, 'NO DEEP PROTECTION', ['X5'], 'c2-align', 2.2, 'STAY BEHIND THE BALL', ['X5'], C_FULL),
          (45, 'Talk', 'm7-silent', M['m7-silent']['open_c'] + 0.3, 'SILENCE AFTER A SCREEN', ['X1', 'X3'], 'c6-switch', sw['switch'] - 0.5, 'TALK EARLY · AND LOUD', ['X1', 'X3'], C_CATCH)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.2) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, bad, [(cut['ch9'], 0.0), (a, 0.4)], hold(cm, cut['ch9'], a), maxv=0.3)
        b = nxt(k + 1) if k < 45 else chcut(10)
        gc = r3(W(k, cw) - 0.15) if cw else r3(Ee(k) + 0.15)
        p_end = min(DUR[bad], ev + 0.9)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        bcam = C_FULL if bad in ('m4-lost', 'm6-nodeep') else cm
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bcam), key(gc, bcam)],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.05 * (b - gc)))], [key(gc, cm), key(b, cm)],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Three possessions · right and wrong')
    st = r3(Ee(47) + 0.1)
    clip('10-card', t0, st, 'g1-control', [(t0, 0.0), (st, 1.9)], hold(C_FULL, t0, st), teth('g1-control', S(47), st), maxv=0.6)
    # possession 1 at game speed inside the pause after line 47, then the tactical replay under line 48
    gs0, gs1 = 1.9, DUR['g1-control'] - 0.2
    gend = r3(S(48) - 0.25)
    spd = (gs1 - gs0) / (gend - st)
    assert spd <= 1.12, spd
    g_of = lambda pt: st + (pt - gs0) / spd
    FOLLOW = [(gs0, C_BACK), (g1['catch'] + 0.6, C_ACT), (g1['turn2'] + 0.4, C_MID)]
    clip('10-live1', st, gend, 'g1-control', [(st, gs0), (gend, gs1)], [key(g_of(pt), c) for pt, c in FOLLOW] + [key(gend, C_MID)], [], [], maxv=1.12)
    item('badge', st, gend, text='POSSESSION 1 · GAME SPEED')
    t0, t1 = gend, nxt(49)
    clip('10-replay1', t0, t1, 'g1-control', [(t0, g1['catch'] - 0.2), (W(48, 'Two') + 0.2, g1['turn1']), (W(48, 'denial'), g1['denied']), (W(48, 'crosses'), g1['cross'] - 0.3),
                                              (t1, g1['cross'] + 0.9)], [key(t0, C_ACT), key(W(48, 'crosses') - 0.4, C_MID), key(t1, C_MID)],
         [CK.cushion('X1', 'O1', t0, W(48, 'denial')), ring('X2', W(48, 'denial') - 0.1, W(48, 'crosses'), GOLD, 1.0),
          line([(-7.5, 14.0), (7.5, 14.0)], W(48, 'crosses') - 0.2, t1, GOLD)],
         [pin('X1', 'TURN 1', W(48, 'Two'), W(48, 'turns') + 0.4, 'gold'), pin('X1', 'TURN 2', W(48, 'turns') + 0.4, W(48, 'denial') - 0.1, 'gold'),
          pin('X2', 'DENIED', W(48, 'denial'), W(48, 'crosses') - 0.1, 'gold'), pin('O1', f"CROSSES AT {g1['cross'] - g1['catch']:.1f} S", W(48, 'crosses'), t1, 'white')], maxv=1.12)
    item('badge', t0, t1, text='TACTICAL REPLAY')
    t0, t1 = t1, nxt(50)
    g2 = M['g2-screen']
    clip('10-pos2', t0, t1, 'g2-screen', [(t0, g2['catch'] + 0.2), (W(49, 'Called'), g2['screen'] + 0.2), (W(49, 'D1'), g2['use'] + 0.2), (W(49, 'D3'), g2['show'] + 0.3),
                                          (W(49, 'recovers'), g2['recover'] + 0.2), (W(49, 'downhill'), g2['side'] + 1.0), (t1, g2['cross'] + 0.6)],
         [key(t0, C_CATCH), key(W(49, 'recovers'), C_CATCH), key(t1, C_MID)],
         [ring('X3', W(49, 'Called') - 0.2, W(49, 'recovers') + 0.3, GOLD, 1.0), route('O3', g2['recover'] + 0.1, g2['recover'] + 1.6, W(49, 'D3'), t1, WHITE)]
         + teth('g2-screen', W(49, 'recovers'), t1, ['X1', 'X3']),   # V3: the screener opens AWAY from the drive
         [pin('X3', '"BALL SCREEN!"', W(49, 'Called'), W(49, 'D1') - 0.1, 'gold'), pin('X1', 'OVER THE TOP', W(49, 'D1'), W(49, 'D3') - 0.1, 'gold'),
          pin('X3', 'SHOW · RECOVER', W(49, 'D3'), W(49, 'The', 1) - 0.1, 'gold'), pin('O1', 'NEVER DOWNHILL', W(49, 'The', 1), t1, 'white')], maxv=1.12)
    item('badge', t0, W(49, 'A') - 0.1, text='POSSESSION 2')
    t0, t1 = t1, nxt(51)
    g3 = M['g3-help']
    clip('10-pos3', t0, t1, 'g3-help', [(t0, g3['cross'] - 1.0), (W(50, 'beaten'), g3['cross'] + 0.3), (W(50, 'stops'), g3['stop'] + 0.2), (W(50, 'rotates'), g3['rotate'] + 0.4),
                                         (W(50, 'sprints'), g3['rotate'] + 1.0), (t1, DUR['g3-help'])], [key(t0, C_ACT), key(W(50, 'stops'), C_MID), key(t1, C_MID)],
         [ring('X1', W(50, 'beaten') - 0.1, W(50, 'stops'), WHITE, 1.0), ring('X3', W(50, 'stops') - 0.1, t1, GOLD, 1.0, True)] + teth('g3-help', W(50, 'rotates'), t1),
         [pin('X1', 'BEATEN', W(50, 'beaten'), W(50, 'stops') - 0.1, 'white'), pin('X3', 'STOPS THE BALL', W(50, 'stops'), t1, 'gold'),
          pin('X2', 'ROTATES', W(50, 'rotates'), t1, 'gold'), pin('X1', 'SPRINTS BACK', W(50, 'sprints'), t1, 'gold')], maxv=1.12)
    item('badge', t0, W(50, 'D1') - 0.1, text='POSSESSION 3')
    item('verdict', W(50, 'stops') - 0.1, t1, kind='correct', label='CORRECT EXECUTION', hold=1.4)
    t0 = t1
    gw3 = M['g3-wrong']
    gdr = r3(W(51, 'A', 0) - 0.15)
    t1 = r3(Ee(51) + 0.6)
    clip('10-wrong1', t0, gdr, 'g3-wrong', [(t0, gw3['cross'] - 0.6), (gdr, gw3['cross'] - 0.6 + 1.1 * (gdr - t0))], [key(t0, C_ACT), key(gdr, C_MID)],
         [ring('X3', W(51, 'Nobody') - 0.1, gdr, RED, 1.05), ring('X2', W(51, 'Nobody') - 0.1, gdr, RED, 1.05), CK.lane_open('O1', (1.0, 3.0), W(51, 'Nobody'), gdr)],
         [pin('X3', 'NO HELP', W(51, 'Nobody'), gdr, 'red'), pin('X2', 'NO TALK', W(51, 'nobody', 0) if False else W(51, 'Nobody') + 0.6, gdr, 'red')], maxv=1.12)
    clip('10-wrong2', gdr, t1, 'g3-wrong', [(gdr, gw3['layup'] - 1.1 * (t1 - gdr) + 0.4), (t1, gw3['layup_in'] + 0.4)], [key(gdr, C_FIN), key(t1, push(C_FIN, 0.95), 'linear')],
         [ring('O1', gdr, t1, RED, 1.05)], [pin('O1', 'LAYUP', W(51, 'layup'), t1, 'red')], maxv=1.12)
    item('verdict', S(51) - 0.1, gdr, kind='mistake', label='DONE WRONG', hold=1.4)
    item('caption', W(51, 'Nobody'), t1, text='NOBODY HELPS · NOBODY TALKS', tone='red')

    # =========================================================================================== SUMMARY + OUTRO
    t0 = t1
    cut['summary'] = r3(S(52) - 0.2)
    t1 = nxt(54)
    clip('10-summary', t0, t1, 'g1-control', [(t0, 2.0), (t1, 12.0)], [key(t0, panel(C_FULL)), key(t1, push(panel(C_FULL), 0.97), 'linear')],
         teth('g1-control', t0, t1), maxv=0.9)
    item('summary', cut['summary'], t1 + 0.3, heading='CONTROLLED PRESSURE · SEVEN PRINCIPLES', items=[
        {'text': 'CONTAIN THE BALL', 'at': r3(W(53, 'Contain') - 0.1)}, {'text': 'TAKE AWAY THE MIDDLE', 'at': r3(W(53, 'Take') - 0.1)},
        {'text': 'DENY ONE PASS AWAY', 'at': r3(W(53, 'Deny') - 0.1)}, {'text': 'PROTECT THE DEEP PASS', 'at': r3(W(53, 'Protect') - 0.1)},
        {'text': 'TALK THROUGH SCREENS', 'at': r3(W(53, 'Talk') - 0.1)}, {'text': 'TRAP BY CHOICE', 'at': r3(W(53, 'Trap') - 0.1)},
        {'text': 'ARRIVE IN THE HALF COURT ORGANIZED', 'at': r3(W(53, 'Arrive') - 0.1)}])
    t0 = t1
    cut['outro'] = r3(W(54, 'E2A') - 0.175)          # V3: the E2AL-001 closing line starts 0.175 s after the card (as in E2AL-001)
    t1 = cut['outro']
    clip('10-discipline', t0, t1, 'c3-contain', [(t0, c3m['zig2']), (t1, c3m['slow'] + 0.6)], [key(t0, C_ACT), key(t1, push(C_ACT, 0.95), 'linear')],
         [CK.cushion('X1', 'O1', t0, t1)], [pin('X1', 'DISCIPLINE', W(54, 'discipline') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(54), t1 + 0.2, text='PRESSURE IS DISCIPLINE, NOT GAMBLING')
    clip('10-end', t1, END, 'g1-control', [(t1, DUR['g1-control'] - 0.01), (END, DUR['g1-control'])], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['summary']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 2.2, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · MAN-TO-MAN, FULL COURT'})
    item('bug', gn + 0.4, cut['outro'])
    item('progress', gn, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its
    # 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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
                print(f"SYS-7 short point panel {c['from']:.2f} '{c.get('heading')}': last item {c['to'] - max(i['at'] for i in c['items']):.2f}s", file=sys.stderr)

    ep = {'id': 'e2al-054-full-court-man-press', 'title': 'E2A LEARN 054 - The Full-Court Man-to-Man Press', 'fps': 30, 'voice': voice,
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al054.fit.words.json'))
    ap.add_argument('--voice', default='e2al054/voice.wav')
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
