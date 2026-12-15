#!/usr/bin/env python3
"""E2A LEARN 003 - Spain Pick and Roll (E2AL-003). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps)
= Tactical3D (court, players, ball, 3D telestration, audio) + the reusable E2A Learn graphic layer (src/learn/).

Audio-first, same method as E2AL-001: every cut, freeze, slow motion and graphic is anchored to the fitted narration
words (e2al003.fit.words.json from _voice.py, ONE Nathaniel take). Plays: plays.py -> tactical/plays/e2al3-*.json,
validated by learn/lib/validate_man.py and scripts/test-play.mts.

  python3 learn/episodes/E2AL-003/_gen-e2al003.py --voice e2al003/voice.wav --out /tmp/e2al3/props.json [--meta M.json]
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
KEYS = ('r1', 'r2', 'r3', 'c2-bad', 'c3-early', 'c3-late', 'c5-drop', 'c5-switch', 'c5-slip', 'c5-hedge', 'c6-help',
        'm-angle', 'm-norelocate', 'm-rollstop', 'm-predetermine', 'm-moving', 'm-static', 'g1', 'g2', 'g3')
PIDS = {k: f'e2al3-{k}' for k in KEYS}
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in PIDS.items()}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the Spain pick and roll', 'Positioning & spacing', 'Timing & execution', 'The three main reads',
            'Attacking different coverages', 'The other two players', 'Common mistakes', 'Complete game situations']


def pos(k, pid, t):
    """engine floor position of a player at play time t (linear between the 1/24 s track samples)"""
    tr = PL[k]['tracks'][pid]
    if t <= tr[0][0]:
        return tr[0][1:]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / ((b[0] - a[0]) or 1)
            return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
    return tr[-1][1:]


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=34, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.08)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 10.6)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.08))           # key-point panel on the right
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))              # summary list on the left
CAM_TOP = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.03, 0.11, 0.07))
CAM_CLOSE = cam((-3.0, 4.4, 1.0, 10.6), pitch=38, safe=(0.04, 0.04, 0.13, 0.15))
CAM_CLOSE_LOW = cam((-3.2, 4.2, 0.0, 9.6), pitch=40, safe=(0.04, 0.04, 0.13, 0.15))
CAM_INTRO_A = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False, decay=None: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                                           'consume': decay is None, **({'decay': decay} if decay else {}), 'from': fr, 'to': to}
ghost = lambda p, pts, fr, to, color=GOLD, label=None: {'type': 'route', 'player': p, 't0': 0, 't1': 0.01, 'pts': [E(*q) for q in pts], 'color': color, 'dashed': True,
                                                        'consume': False, **({'label': label, 'labelYaw': 0} if label else {}), 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
glow = lambda p, fr, to, color=GOLD, r=1.1, strength=0.8: {'type': 'glow', 'player': p, 'r': r, 'color': color, 'strength': strength, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


# V3 (audit C-003-4 LABEL-COVER): per-shot pin placement overrides (slot: 0 above head, 1/2 beside, 3 under the feet)
PIN_OVR = {('07-m5', 'STOPS EARLY'): {'slot': 3}}


def scr(k, screener, target, t_play, fr, to):
    """screen indicator (flat floor T) under a screener, facing the defender he screens at play time t_play"""
    a, b = pos(k, screener, t_play), pos(k, target, t_play)
    return {'type': 'screen', 'player': screener, 'n': 1, 'flat': True, 'facing': r3(math.atan2(b[1] - a[1], b[0] - a[0])), 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None):
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to))
    return out


class RM:
    """remap builder [global t, play t]: hold / play at a speed / reach a play time at a global time"""

    def __init__(self, k, g, p):
        self.end = PL[k]['duration'] - 0.002
        self.r = [[r3(g), r3(min(p, self.end))]]

    def to(self, g, p):
        lg, lp = self.r[-1]
        assert g > lg + 1e-3, ('remap time', g, lg)
        p = min(p, self.end)
        if p <= lp + 1e-4:
            p = lp + 0.0001
        self.r.append([r3(g), round(p, 4)])
        return self

    def hold(self, g):
        return self.to(g, self.r[-1][1])

    def play(self, g, speed=1.0):
        lg, lp = self.r[-1]
        return self.to(g, lp + (g - lg) * speed)

    def reach(self, g, p, cap=1.0):
        """reach play time p at global g, but never faster than cap (then arrive later: play at cap)"""
        lg, lp = self.r[-1]
        return self.to(g, min(p, lp + (g - lg) * cap))

    @property
    def p(self):
        return self.r[-1][1]


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(S(57) + 2.75 + 3.6)
    shots, learn, SPEEDS = [], [], {}

    def add(sid, at, k, rm, cams, ov=(), sc=()):
        """everything in GLOBAL seconds; converted to shot-local here"""
        rm = rm.r if isinstance(rm, RM) else rm
        loc = lambda g: r3(g - at)
        rml = [[loc(a), round(b, 4)] for a, b in rm]
        assert abs(rml[0][0]) < 1e-6, (sid, 'remap must start at the cut')
        sp = []
        for (a, pa), (b, pb) in zip(rml, rml[1:]):
            assert b > a, (sid, 'remap not increasing', a, b)
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, 'playback speed', round(v, 3))
            sp.append(round(v, 2))
        SPEEDS[sid] = sp
        conv = []
        for o in list(ov):
            o = dict(o)
            if o.get('from') is not None:
                o['from'] = loc(o['from'])
            if o.get('to') is not None:
                o['to'] = loc(o['to'])
            conv.append(o)
        scl = []
        for o in sc:
            o = dict(o)
            o.update(PIN_OVR.get((sid, o.get('text')), {}))
            o['from'], o['to'] = loc(o['from']), loc(o['to'])
            scl.append(o)
        shots.append({'id': sid, 'name': sid, 'at': r3(at), 'play': PIDS[k], 'remap': rml,
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv, 'screen': scl, 'sfx': []})

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    still = lambda c, t0, t1: [key(t0, c), key(t1, c)]
    drift = lambda c, t0, t1, k=0.96: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    # =========================================================================================== 00 INTRO (0 -> ch1)
    cut['ch1'] = r3(S(1) - 0.6)
    t0, t1 = 0.0, cut['ch1']
    m = M['r1']
    rm = RM('r1', t0, 0.0).hold(W(0, 'How')).play(t1, 0.22)
    add('00-intro', t0, 'r1', rm, [key(0, CAM_INTRO_A), key(t1, CAM_PANEL)],
        markers(W(0, 'How') - 0.3, t1) + [scr('r1', 'O5', 'X1', 1.22, W(0, 'How'), t1)])
    item('intro', 0, W(0, 'How') - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST MAN-TO-MAN DEFENSE', title=['THE SPAIN', 'PICK AND ROLL'],
         sub='A coaching masterclass: roles, spacing, timing and reads.', code='E2AL-003')
    item('point', W(0, 'How') + 0.2, t1, heading='In this lesson', items=[
        {'text': 'How it works', 'at': r3(W(0, 'How') + 0.1)},
        {'text': 'How to space it and time it', 'at': r3(W(0, 'space') - 0.2)},
        {'text': 'How the ball handler reads the defense', 'at': r3(W(0, 'reads') - 0.2)},
        {'text': 'Reads, not one fixed play', 'at': r3(W(0, 'instead') - 0.1), 'tone': 'white'}])

    # ======================================================================================= CH1 UNDERSTANDING
    t0 = cut['ch1']
    item('chapter', t0, S(2) + 0.4, n=1, total=8, title='UNDERSTANDING THE SPAIN PICK AND ROLL')
    cut['c1-roles'] = r3(S(4) - 0.15)
    t1 = cut['c1-roles']
    # line 2: a normal pick and roll; line 3: the third player and the back screen, frozen on the contact
    rm = RM('r1', t0, 0.0).hold(S(2) + 0.4).reach(W(2, 'screen') + 0.2, m['ballscreen'] + 0.1).reach(W(2, 'rolls') + 0.3, m['roll'] + 0.1, 0.6) \
        .reach(W(3, 'back') + 0.1, m['backscreen'], 0.35).reach(W(3, 'stop') - 0.2, m['contact2'] + 0.04, 0.35).hold(t1)
    add('01-normal', t0, 'r1', rm, drift(CAM_MAIN, t0, t1, 0.95),
        markers(t0, t1) + [scr('r1', 'O5', 'X1', m['contact1'], W(2, 'sets'), t1), route('O1', 0.9, 2.2, W(2, 'one'), W(3, 'Then')),
                           route('O5', 1.4, 3.3, W(2, 'rolls') - 0.2, t1), route('O2', 0.2, 1.56, W(3, 'third') - 0.2, t1),
                           scr('r1', 'O2', 'X5', m['contact2'], W(3, 'back'), t1), ring('X5', W(3, 'player', 1) - 0.1, t1, WHITE, 0.9, True)],
        [pin('X5', 'MUST STOP THE ROLL', W(3, 'player', 1), t1, 'white')])
    item('caption', S(2), W(3, 'Then') - 0.1, text='A NORMAL PICK AND ROLL', sub='five screens for one, then rolls')
    item('caption', W(3, 'Then'), t1, text='+ A BACK SCREEN ON THE ROLL DEFENDER', sub="two screens five's defender")
    # line 4: three roles (frozen), line 5: three threats (slow)
    t0 = t1
    cut['c1-live'] = r3(S(6) - 0.15)
    t1 = cut['c1-live']
    p0 = m['contact2'] + 0.04
    rm = RM('r1', t0, p0).hold(S(5) + 0.2).play(t1, 0.18)
    add('01-roles', t0, 'r1', rm, drift(CAM_PANEL, t0, t1, 0.96),
        markers(t0, t1) + [scr('r1', 'O2', 'X5', m['contact2'], t0, S(5)), ring('O1', W(4, 'ball'), t1, GOLD, 1.0), ring('O5', W(4, 'rolling'), t1, GOLD, 1.0),
                           ring('O2', W(4, 'back'), t1, GOLD, 1.0), route('O5', p0, 3.4, S(5), t1), route('O2', 2.05, 3.7, S(5) + 0.2, t1),
                           space(2.6, 6.2, W(5, 'three'), t1, 0.85)],
        [pin('O1', 'BALL HANDLER', W(4, 'ball'), S(5), 'gold'), pin('O5', 'ROLLER', W(4, 'rolling'), S(5), 'gold'),
         pin('O2', 'BACK SCREENER', W(4, 'back'), S(5), 'gold')])
    item('point', t0 + 0.1, t1 + 0.2, heading='Three roles', items=[
        {'text': 'The ball handler', 'at': r3(W(4, 'ball') - 0.1)},
        {'text': 'The rolling big', 'at': r3(W(4, 'rolling') - 0.1)},
        {'text': 'The back screener, who relocates', 'at': r3(W(4, 'back') - 0.1)},
        {'text': 'Three threats at once', 'at': r3(W(5, 'three') - 0.1), 'tone': 'white'}])
    # line 6 + pause: the whole action at game speed
    t0 = t1
    cut['ch2'] = r3(S(7) - 0.6)
    t1 = cut['ch2']
    rm = RM('r1', t0, 0.0).hold(S(6) + 0.5).play(t1, 1.0)
    add('01-live', t0, 'r1', rm, still(CAM_MAIN, t0, t1), markers(t0, t1))
    item('badge', S(6) + 0.4, t1, text='GAME SPEED')

    # ============================================================================================ CH2 SPACING
    t0 = cut['ch2']
    item('chapter', t0, S(8) - 0.05, n=2, total=8, title='POSITIONING & SPACING')
    cut['c2-b'] = r3(S(9) - 0.15)
    t1 = cut['c2-b']
    rm = RM('r1', t0, 0.0).hold(W(8, 'Five') - 0.3).reach(W(8, 'angle'), m['ballscreen'] + 0.05, 0.6).hold(W(8, 'sends') + 0.1) \
        .reach(t1, m['contact1'] + 0.3, 0.3)
    add('02-top', t0, 'r1', rm, drift(CAM_TOP, t0, t1, 0.97),
        markers(t0, t1) + [ring('O1', W(8, 'top'), W(8, 'Five'), GOLD, 1.0, True), space(-3.2, 9.0, W(8, 'space'), W(8, 'Five'), 1.0),
                           space(3.2, 9.0, W(8, 'space') + 0.15, W(8, 'Five'), 1.0),
                           scr('r1', 'O5', 'X1', m['contact1'], W(8, 'Five') + 0.4, t1),
                           ghost('O1', [(0.0, 9.1), (1.0, 9.2), (2.1, 8.5), (2.6, 7.2), (2.5, 6.0)], W(8, 'angle') + 0.2, t1, GOLD),
                           ftext('ELBOW', 2.45, 5.75, W(8, 'elbow') - 0.1, t1, 0.5)],
        [pin('O5', 'SCREEN HIGH', W(8, 'Five'), W(8, 'angle'), 'gold'), pin('O1', 'DOWNHILL', W(8, 'downhill'), t1, 'gold')])
    item('caption', S(8), W(8, 'Five') - 0.1, text='1 AT THE TOP', sub='space on both sides')
    item('caption', W(8, 'Five'), t1 + 0.05, text='5 SCREENS HIGH, WITH AN ANGLE', sub='one goes downhill, toward the elbow')
    t0 = t1
    cut['c2-bad'] = r3(S(10) - 0.15)
    t1 = cut['c2-bad']
    rm = RM('r1', t0, 0.0).hold(t1)
    add('02-spots', t0, 'r1', rm, drift(CAM_TOP, t0, t1, 0.97),
        markers(t0, t1) + [ring('O2', W(9, 'Two') - 0.1, t1, GOLD, 1.0, True), ftext('WEAK SIDE', -2.6, 1.0, W(9, 'weak'), t1, 0.5),
                           ring('O3', W(9, 'Three'), t1, GOLD, 1.0), ring('O4', W(9, 'four'), t1, GOLD, 1.0),
                           space(0, 3.4, W(9, 'paint'), t1, 1.25, 2.6, 1.5708), ftext('EMPTY FOR THE ROLL', 0, 4.3, W(9, 'paint') + 0.2, t1, 0.45)],
        [pin('O3', 'CORNER', W(9, 'corners'), t1, 'gold'), pin('O4', 'CORNER', W(9, 'corners') + 0.1, t1, 'gold')])
    item('badge', S(8), t1, text='CORRECT SPACING')
    item('caption', S(9), W(9, 'Three') - 0.1, text='2 LOW, WEAK SIDE', sub='behind the play')
    item('caption', W(9, 'Three'), t1 + 0.05, text='3 AND 4 IN THE CORNERS', sub='the paint stays empty for the roll')
    # poor spacing (lines 10-11)
    t0 = t1
    cut['ch3'] = r3(S(12) - 0.6)
    t1 = cut['ch3']
    mb = M['c2-bad']
    rm = RM('c2-bad', t0, 0.0).hold(W(10, 'paint') + 0.5).reach(W(11, 'guards') + 0.2, mb['dead'], 0.9).play(t1, 0.35)
    add('02-bad', t0, 'c2-bad', rm, drift(CAM_TOP, t0, t1, 0.97),
        markers(t0, t1) + [ring('O3', W(10, 'corners'), W(11, 'One'), RED, 0.95), ring('O4', W(10, 'corners'), W(11, 'One'), RED, 0.95),
                           ring('O2', W(10, 'two'), W(11, 'One'), RED, 0.95), space(0, 3.6, W(10, 'paint'), W(11, 'One'), 1.25, 2.6, 1.5708, RED),
                           cov('X4', 'O4', W(11, 'guards'), t1, RED), cov('X4', 'O5', W(11, 'guards'), t1, RED),
                           cov('X3', 'O3', W(11, 'guards') + 0.2, t1, RED), cov('X3', 'O1', W(11, 'guards') + 0.2, t1, RED)],
        [pin('X4', 'GUARDS TWO', W(11, 'guards') + 0.3, t1, 'red')])
    item('badge', S(10), t1, text='MISTAKE · POOR SPACING', tone='red')
    item('caption', S(10) + 0.2, W(11, 'One') - 0.1, text='CORNERS UP · 2 TOO HIGH · PAINT CROWDED', tone='red')
    item('caption', W(11, 'One'), t1, text='ONE DEFENDER GUARDS TWO ATTACKERS', tone='red', sub='the action dies')

    # =========================================================================================== CH3 TIMING
    t0 = cut['ch3']
    item('chapter', t0, S(13) - 0.05, n=3, total=8, title='TIMING & EXECUTION', sub='step by step')
    cut['c3-pop'] = r3(S(16) - 0.15)
    t1 = cut['c3-pop']
    # step 1 ball screen + attack (line 13), step 2 roll + drop (14), step 3 back screen as X5 turns (15): slow, freeze on the hit
    rm = RM('r1', t0, 0.0).hold(W(13, 'Five')).reach(W(13, 'screen') + 0.15, m['ballscreen'] + 0.05, 0.55) \
        .reach(W(13, 'shoulder') + 0.1, m['contact1'] + 0.02, 0.3).hold(S(14) - 0.2).reach(W(14, 'drops') + 0.2, 1.5, 0.25) \
        .reach(W(15, 'back') + 0.1, m['backscreen'] + 0.03, 0.2).reach(W(15, 'turns'), m['contact2'] + 0.02, 0.12).hold(t1)
    add('03-steps', t0, 'r1', rm, [key(t0, CAM_CLOSE), key(S(15), push(CAM_CLOSE, 0.97)), key(t1, push(CAM_CLOSE, 0.93))],
        markers(t0, t1) + [scr('r1', 'O5', 'X1', m['contact1'], W(13, 'sets'), S(14) + 0.5), route('O1', 0.95, 1.7, W(13, 'One'), S(14)),
                           glow('X1', W(13, 'shoulder'), S(14) - 0.1, GOLD, 0.8),
                           route('O5', 1.4, 2.3, S(14), t1), route('X5', 1.35, 1.9, W(14, 'defender'), t1, WHITE, True),
                           route('O2', 0.2, 1.56, S(15) - 0.1, t1), scr('r1', 'O2', 'X5', m['contact2'], W(15, 'back'), t1),
                           glow('X5', W(15, 'turns') - 0.1, t1, GOLD, 1.0, 1.0)],
        [pin('O1', 'SHOULDER TO HIP', W(13, 'shoulder'), S(14) - 0.1, 'gold'), pin('X5', 'DROPS', W(14, 'drops'), S(15), 'white'),
         pin('O2', 'BLIND SIDE', W(15, 'blind'), W(15, 'turns'), 'gold'), pin('X5', 'HIT AS HE TURNS', W(15, 'turns') + 0.1, t1, 'gold')])
    item('badge', S(13), t1, text='SLOW MOTION')
    item('caption', W(13, 'Five'), S(14) - 0.1, text='STEP 1 · BALL SCREEN', sub='one attacks off it, shoulder to hip')
    item('caption', S(14), S(15) - 0.1, text='STEP 2 · ROLL', sub='his defender drops to stop him')
    item('caption', S(15), t1, text='STEP 3 · BACK SCREEN', sub='on the blind side, as he turns to the roll')
    # step 4 relocate + read (16), the rule (17): replay of the hit, slower
    t0 = t1
    cut['c3-early'] = r3(S(18) - 0.15)
    t1 = cut['c3-early']
    rm = RM('r1', t0, m['contact2'] + 0.02).play(S(17) - 0.2, 0.32).hold(S(17)).to(S(17) + 0.01, m['roll'])
    # (the jump back to the roll start is a new shot: split here)
    rm.r = rm.r[:-1]
    add('03-pop', t0, 'r1', rm, still(push(CAM_CLOSE, 0.93), t0, S(17)),
        markers(t0, S(17)) + [route('O2', 2.0, 3.65, t0, S(17)), ring('O1', W(16, 'one'), S(17), GOLD, 1.0, True)],
        [pin('O2', 'RELOCATES', S(16) + 0.2, W(16, 'one'), 'gold'), pin('O1', 'READS', W(16, 'reads'), S(17), 'gold')])
    item('caption', S(16), S(17) - 0.1, text='STEP 4 · TWO RELOCATES, ONE READS')  # V3 S-READ: the caption says what the voice says
    t0b = r3(S(17))
    rm = RM('r1', t0b, m['roll']).reach(W(17, 'hit') + 0.1, m['contact2'] - 0.2, 0.16).reach(W(17, 'moves') + 0.3, m['contact2'] + 0.05, 0.1).hold(t1)
    add('03-rule', t0b, 'r1', rm, still(push(CAM_CLOSE, 0.9), t0b, t1),
        markers(t0b, t1) + [route('X5', m['roll'], 1.95, t0b + 0.2, t1, WHITE, True), scr('r1', 'O2', 'X5', m['contact2'], W(17, 'hit') - 0.2, t1),
                            glow('X5', W(17, 'moves'), t1, GOLD, 1.0, 1.0)])
    item('badge', t0b, t1, text='THE KEY: TIMING')
    item('caption', t0b + 0.1, t1, text='HIT HIM WHILE HE MOVES TO THE ROLL')
    # too early (18), too late (19)
    t0 = t1
    cut['c3-late'] = r3(S(19) - 0.15)
    t1 = cut['c3-late']
    me = M['c3-early']
    rm = RM('c3-early', t0, 0.3).reach(W(18, 'Five') - 0.1, me['early'] + 0.05, 0.8).hold(W(18, 'sees') - 0.2).reach(W(18, 'nothing'), 2.9, 0.75).play(t1, 0.5)
    add('03-early', t0, 'c3-early', rm, still(CAM_CLOSE, t0, t1),
        markers(t0, t1) + [scr('c3-early', 'O2', 'X5', me['early'] + 0.1, t0 + 0.4, W(18, 'nothing')), ring('O5', W(18, 'Five'), W(18, 'sees'), RED, 0.95),
                           route('X5', 1.4, 2.9, W(18, 'sees'), t1, RED, True)],
        [pin('O5', 'HAS NOT ROLLED', W(18, 'Five') + 0.2, W(18, 'sees') - 0.1, 'red'), pin('X5', 'STEPS AROUND', W(18, 'steps'), t1, 'red')])
    item('badge', S(18), t1, text='MISTAKE · TOO EARLY', tone='red')
    item('caption', S(18) + 0.1, t1, text='TOO EARLY: THE DEFENDER SEES IT', tone='red', sub='he steps around it, nothing changes')
    t0 = t1
    cut['ch4'] = r3(S(20) - 0.6)
    t1 = cut['ch4']
    ml = M['c3-late']
    rm = RM('c3-late', t0, 1.2).reach(W(19, 'hits') - 0.1, ml['late'] + 0.15, 0.85).hold(t1)
    add('03-late', t0, 'c3-late', rm, still(CAM_CLOSE, t0, t1),
        markers(t0, t1) + [route('X5', 1.4, 3.3, W(19, 'already') - 0.3, t1, WHITE, True), route('O2', 1.2, 3.6, t0 + 0.3, t1, RED),
                           scr('c3-late', 'O2', 'X5', ml['late'] + 0.1, W(19, 'hits') - 0.1, t1), ring('O2', W(19, 'hits'), t1, RED, 0.95)],
        [pin('X5', 'ALREADY WITH THE ROLLER', W(19, 'already'), W(19, 'hits') - 0.1, 'white'), pin('O2', 'HITS NOBODY', W(19, 'hits'), t1, 'red')])
    item('badge', S(19), t1, text='MISTAKE · TOO LATE', tone='red')
    item('caption', S(19) + 0.1, t1, text='TOO LATE: THE SCREEN HITS NOBODY', tone='red')

    # ================================================================================ CH4 THE THREE READS
    t0 = cut['ch4']
    item('chapter', t0, S(20) + 2.6, n=4, total=8, title='THE THREE MAIN READS', sub='same action, three different defenses')
    cut['r1'] = r3(S(21) - 0.15)
    t1 = cut['r1']
    add('04-start', t0, 'r1', RM('r1', t0, m['contact2']).hold(t1), drift(CAM_PANEL, t0, t1, 0.97), markers(t0, t1))
    item('point', S(20) + 2.7, t1 + 0.2, heading='Three reads', items=[  # V3 S-READ: 13 -> 10 words in 3.3 s
        {'text': 'Open roll', 'at': r3(S(20) + 2.8)}, {'text': 'Two\'s defender helps', 'at': r3(S(20) + 3.1)},
        {'text': 'Five\'s defender escapes', 'at': r3(S(20) + 3.4)}])

    def read(sid, k, kl, kt, rm, ov, sc, title, sub, t_end):
        t0_ = cut[sid]
        add('04-' + sid, t0_, k, rm, [key(t0_, CAM_MAIN), key(t_end, push(CAM_MAIN, 0.96), 'linear')], markers(t0_, t_end) + ov, sc)
        item('caption', S(kl), t_end + 0.05, text=title, sub=sub)

    cut['r2'] = r3(S(23) - 0.15)
    rm = RM('r1', cut['r1'], 1.45).hold(S(22) - 0.1).reach(W(22, 'holds') + 0.2, m['contact2'] + 0.05, 0.5).reach(W(22, 'Nobody'), 2.35, 0.6) \
        .reach(W(22, 'hits') - 0.2, m['p_roll'], 0.6).play(cut['r2'], 1.0)
    read('r1', 'r1', 21, 22, rm,
         [scr('r1', 'O2', 'X5', m['contact2'], S(22), W(22, 'Nobody')), ring('X5', W(22, 'holds'), W(22, 'hits'), WHITE, 0.9), ring('X2', W(22, 'stays'), W(22, 'hits'), WHITE, 0.9),
          space(-0.4, 4.0, W(22, 'Nobody'), W(22, 'hits') + 0.6, 0.9), route('O5', 1.4, 3.3, S(22), cut['r2'])] + passes('r1', 0, 99, S(22), cut['r2']),
         [pin('X5', 'HELD', W(22, 'holds') + 0.2, W(22, 'stays') - 0.1, 'white'), pin('X2', 'STAYS HOME', W(22, 'stays'), W(22, 'Nobody') - 0.1, 'white'),
          pin('O5', 'OPEN ROLL', W(22, 'Nobody'), W(22, 'hits') + 0.8, 'gold')],
         'READ 1 · NOBODY TAKES THE ROLL', 'one hits five', cut['r2'])
    cut['r3'] = r3(S(25) - 0.15)
    m2 = M['r2']
    rm = RM('r2', cut['r2'], 1.45).hold(S(24) - 0.1).reach(W(24, 'leaves') + 0.3, m2['tag'] + 0.4, 0.5).reach(W(24, 'pops') + 0.6, m2['p_pop'], 0.85) \
        .reach(W(24, 'open'), m2['shot'], 0.9).play(cut['r3'], 0.9)
    read('r2', 'r2', 23, 24, rm,
         [route('X2', 1.9, 3.1, W(24, 'leaves') - 0.2, cut['r3'], RED, True), route('O2', 2.05, 3.62, W(24, 'pops') - 0.3, cut['r3']),
          ring('O2', W(24, 'catches'), cut['r3'], GOLD, 1.0, True)] + passes('r2', 0, 99, S(24), cut['r3']),
         [pin('X2', 'TAGS THE ROLL', W(24, 'leaves'), W(24, 'pops'), 'red'), pin('O2', 'OPEN THREE', W(24, 'catches'), cut['r3'], 'gold')],
         'READ 2 · TWO\'S DEFENDER LEAVES', 'two pops for the open three', cut['r3'])
    cut['recap4'] = r3(S(27) - 0.15)
    m3 = M['r3']
    rm = RM('r3', cut['r3'], 1.45).hold(S(26) - 0.1).reach(W(26, 'escapes') + 0.5, 2.1, 0.5).reach(W(26, 'Nobody') + 0.2, m3['read'], 0.6) \
        .hold(W(26, 'attacks') - 0.2).reach(W(26, 'scores') + 0.2, m3['shot'] + 0.1, 0.9).play(cut['recap4'], 0.9)
    read('r3', 'r3', 25, 26, rm,
         [route('X5', 1.6, 3.4, W(26, 'escapes') - 0.2, cut['recap4'], RED, True), ring('X2', W(26, 'stays'), W(26, 'Nobody'), WHITE, 0.9),
          space(2.35, 5.2, W(26, 'Nobody'), W(26, 'scores'), 0.95), route('O1', 2.3, 3.3, W(26, 'attacks') - 0.3, cut['recap4'])],
         [pin('X5', 'TAKES THE ROLL', W(26, 'escapes') + 0.2, W(26, 'stays') - 0.1, 'red'), pin('X2', 'STAYS HOME', W(26, 'stays'), W(26, 'Nobody') - 0.1, 'white'),
          pin('O1', 'NOBODY IN FRONT', W(26, 'Nobody'), W(26, 'scores'), 'gold')],
         'READ 3 · FIVE\'S DEFENDER ESCAPES', 'nobody in front: one attacks and scores', cut['recap4'])
    t0 = cut['recap4']
    cut['ch5'] = r3(S(28) - 0.6)
    t1 = cut['ch5']
    add('04-recap', t0, 'r1', RM('r1', t0, m['contact2'] + 0.1).play(t1, 0.1), drift(CAM_PANEL, t0, t1, 0.96),
        markers(t0, t1) + [ring('O1', t0, t1, GOLD, 1.0, True), ring('O5', t0 + 0.3, t1, GOLD, 0.95), ring('O2', t0 + 0.6, t1, GOLD, 0.95)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Three reactions', items=[  # V3 S-READ: 28 -> 15 words in 5.35 s
        {'text': 'No help → hit five', 'at': r3(t0 + 0.2)},
        {'text': 'Two\'s man leaves → pop', 'at': r3(t0 + 0.8)},
        {'text': 'Five\'s man escapes → attack', 'at': r3(t0 + 1.4)},
        {'text': 'Read first, then decide', 'at': r3(W(27, 'reads') - 0.1), 'tone': 'white'}])

    # ============================================================================ CH5 COVERAGES
    t0 = cut['ch5']
    item('chapter', t0, S(29) + 0.4, n=5, total=8, title='ATTACKING DIFFERENT COVERAGES')
    cut['c5-switch'] = r3(S(31) - 0.15)
    t1 = cut['c5-switch']
    md = M['c5-drop']
    rm = RM('c5-drop', t0, 0.0).hold(W(29, 'sits') - 0.3).reach(W(29, 'hits') + 0.1, md['backscreen_hit'], 0.75).reach(W(29, 'catches') + 0.3, md['p_roll_c'], 0.8) \
        .reach(S(30) - 0.1, md['layup_in'] + 0.15, 0.85).hold(t1)  # V2: the finish is shown (lob -> catch -> two steps -> layup)
    add('05-drop', t0, 'c5-drop', rm, still(CAM_MAIN, t0, t1),
        markers(t0, t1) + [ring('X5', W(29, 'defender') - 0.1, W(29, 'hits') + 0.6, WHITE, 0.95),   # V4 (owner 2:50): the ONLY white circle of the
                           # deep drop is X5's ring under his feet from 'Five's defender'; the white open-space disc at (-0.6, 2.9) (the lob
                           # target) sat under X2 while he crossed the lane and read as 'his' circle: removed
                           scr('c5-drop', 'O2', 'X5', md['backscreen_hit'], W(29, 'back') - 0.2, S(30)), route('O5', 1.4, 3.3, W(29, 'hits'), S(30))]
        + passes('c5-drop', 0, 99, W(29, 'hits'), S(30))
        + [space(2.6, 6.7, W(30, 'pulls') - 0.2, t1, 0.9), ghost('O2', [(0.62, 4.3), (0.3, 5.8), (-0.9, 7.4), (-1.6, 8.3)], W(30, 'pops') - 0.2, t1, GOLD)],
        [pin('X5', 'DEEP DROP', W(29, 'sits'), W(29, 'hits') - 0.1, 'white'), pin('X5', 'TRAPPED ON THE SCREEN', W(29, 'hits'), W(29, 'catches') - 0.1, 'red'),
         pin('O5', 'LOB BEHIND THE SCREEN', W(29, 'catches'), S(30), 'gold'),
         pin('O1', 'PULL-UP', W(30, 'pulls'), t1, 'gold'), pin('O2', 'OR POP', W(30, 'pops'), t1, 'gold')])
    item('badge', S(29), t1, text='VS DROP')
    item('caption', S(29) + 0.1, S(30) - 0.1, text='THE BACK SCREEN HITS HIM IN THE DROP', sub='the roller catches in front of the basket')
    item('caption', S(30), t1, text='IF HE STAYS DEEP', sub='one pulls up, or two pops')
    # switch (31-32)
    t0 = t1
    cut['c5-slip'] = r3(S(33) - 0.15)
    t1 = cut['c5-slip']
    msw = M['c5-switch']
    rm = RM('c5-switch', t0, 0.2).reach(W(31, 'exchange') + 0.2, msw['switch'] + 0.05, 0.75).hold(W(31, 'small') + 0.4) \
        .reach(W(32, 'small') + 0.2, msw['backscreen_hit'] + 0.05, 0.75).reach(W(32, 'seals') + 0.5, 3.4, 0.8).reach(W(32, 'delivers') + 0.3, msw['p_in'] + 0.2, 0.8) \
        .play(t1, 1.0)  # V2: through the make (V1 cut on the release)
    add('05-switch', t0, 'c5-switch', rm, [key(t0, CAM_MAIN), key(W(32, 'seals') - 0.5, CAM_MAIN), key(t1, CAM_CLOSE_LOW)],
        markers(t0, t1) + [cov('X5', 'O1', W(31, 'exchange') + 0.1, W(32, 'seals'), WHITE), cov('X1', 'O5', W(31, 'exchange') + 0.1, W(32, 'seals'), WHITE),
                           scr('c5-switch', 'O2', 'X1', msw['backscreen_hit'], S(32) - 0.1, W(32, 'seals')), ring('X1', W(31, 'small'), t1, RED, 0.85),
                           route('O5', 1.4, 3.7, W(32, 'small'), t1), glow('O5', W(32, 'seals') + 0.2, t1, GOLD, 1.1, 1.0)]
        + passes('c5-switch', 0, 99, W(32, 'delivers') - 0.4, t1),
        [pin('X1', 'SMALL ON FIVE', W(31, 'small'), S(32) - 0.1, 'red'), pin('O2', 'BACK-SCREENS THE SMALL', S(32), W(32, 'seals') - 0.1, 'gold'),
         pin('O5', 'SEALS', W(32, 'seals') + 0.2, t1, 'gold')])
    item('badge', S(31), t1, text='VS SWITCH')
    item('caption', S(31) + 0.1, S(32) - 0.1, text='THE DEFENDERS EXCHANGE', sub='a small defender now guards five', pos='top')  # V3 C-003-4: 'SMALL ON FIVE' was under it
    item('caption', S(32), t1, text='SCREEN THE SMALL · SEAL · DELIVER INSIDE')
    # slip (33)
    t0 = t1
    cut['c5-hedge'] = r3(S(34) - 0.15)
    t1 = cut['c5-hedge']
    ms = M['c5-slip']
    rm = RM('c5-slip', t0, 0.0).hold(S(33) + 0.4).reach(W(33, 'slips') + 0.15, ms['slip'] + 0.05, 0.7).reach(W(33, 'dives') + 0.5, ms['p_slip_c'], 0.8).play(t1, 0.85)
    add('05-slip', t0, 'c5-slip', rm, still(CAM_MAIN, t0, t1),
        markers(t0, t1) + [cov('X5', 'O1', S(33) + 0.6, W(33, 'slips'), RED), route('O5', 0.8, 2.3, W(33, 'slips') - 0.2, t1)] + passes('c5-slip', 0, 99, W(33, 'slips'), t1),
        [pin('X5', 'SWITCHES EARLY', S(33) + 0.5, W(33, 'slips') - 0.1, 'red'), pin('O5', 'SLIPS', W(33, 'slips'), t1, 'gold')])
    item('badge', S(33), t1, text='VS EARLY SWITCH')
    item('caption', S(33) + 0.1, t1, text='FIVE SLIPS THE SCREEN', sub='and dives before the switch is set')
    # hedge (34-35)
    t0 = t1
    cut['ch6'] = r3(S(36) - 0.6)
    t1 = cut['ch6']
    mh = M['c5-hedge']
    rm = RM('c5-hedge', t0, 0.2).reach(W(34, 'jumps') + 0.6, 1.75, 0.75).hold(S(35) - 0.2).reach(W(35, 'four') - 0.1, 2.0, 0.3).hold(W(35, 'hits') - 0.3) \
        .reach(W(35, 'hits') + 0.9, mh['p_short_c'] + 0.1, 0.7).reach(W(35, 'scores') + 0.6, mh['shot'] + 0.1, 0.9).play(t1, 0.9)
    add('05-hedge', t0, 'c5-hedge', rm, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [route('X5', 1.0, 1.8, W(34, 'jumps') - 0.3, S(35), RED, True), ring('X5', W(34, 'jumps'), S(35), RED, 0.9),
                           ring('O5', W(35, 'four'), W(35, 'scores'), GOLD, 1.0), ring('O2', W(35, 'four'), W(35, 'hits'), GOLD, 0.9),
                           ring('O3', W(35, 'four'), W(35, 'hits'), GOLD, 0.9), ring('O4', W(35, 'four'), W(35, 'hits'), GOLD, 0.9),
                           space(0.8, 5.0, W(35, 'hits'), W(35, 'scores') + 0.6, 0.95)] + passes('c5-hedge', 0, 99, W(35, 'hits') - 0.4, t1),
        [pin('X5', 'HEDGES HIGH', W(34, 'jumps'), S(35), 'red'), {**pin('O5', 'SHORT ROLL', W(35, 'hits'), W(35, 'scores') + 0.5, 'gold'), 'dy': -62}])
    item('badge', S(34), t1, text='VS HEDGE')
    item('caption', S(34) + 0.1, S(35) - 0.1, text='FIVE\'S DEFENDER JUMPS OUT HIGH', sub='to stop one', pos='top')  # V3 C-003-2: O1 + ball are in the lower band
    item('caption', S(35), t1, text='BEHIND THE HEDGE: 4 v 3', sub='short roll, five scores from the middle')

    # ============================================================================ CH6 THE OTHER TWO
    t0 = cut['ch6']
    item('chapter', t0, S(37) + 0.4, n=6, total=8, title='THE OTHER TWO PLAYERS')
    cut['c6-help'] = r3(S(38) - 0.15)
    t1 = cut['c6-help']
    mc = M['c6-help']
    add('06-wide', t0, 'c6-help', RM('c6-help', t0, 0.0).hold(S(37) + 0.3).play(t1, 0.3), drift(CAM_TOP, t0, t1, 0.97),
        markers(t0, t1) + [ring('O3', S(37), t1, GOLD, 1.0, True), ring('O4', S(37), t1, GOLD, 1.0, True),
                           cov('O3', 'X3', W(37, 'keep'), t1, WHITE), cov('O4', 'X4', W(37, 'keep'), t1, WHITE),
                           space(0, 3.4, W(37, 'keep') + 0.3, t1, 1.25, 2.6, 1.5708)],
        [pin('O3', 'WIDE', S(37) + 0.2, W(37, 'keep'), 'gold'), pin('O4', 'WIDE', S(37) + 0.3, W(37, 'keep'), 'gold')])
    item('caption', S(37), t1, text='3 AND 4 STAY WIDE', sub='defenders out of the paint · move with the ball')  # V3 S-READ
    t0 = t1
    cut['c6-five'] = r3(S(39) - 0.15)
    t1 = cut['c6-five']
    rm = RM('c6-help', t0, 1.5).hold(S(38) + 0.2).reach(W(38, 'helps') + 0.4, 2.6, 0.7).reach(W(38, 'kicks'), mc['p_kick'], 0.8) \
        .reach(W(38, 'punished') + 0.5, mc['shot'] + 0.3, 0.95).play(t1, 0.95)
    add('06-help', t0, 'c6-help', rm, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
        markers(t0, t1) + [route('X4', 2.0, 3.2, W(38, 'helps') - 0.3, t1, RED, True), route('O4', 2.0, 3.8, W(38, 'lifts') - 0.2, t1),
                           ring('O4', W(38, 'kicks'), t1, GOLD, 1.0, True)] + passes('c6-help', 0, 99, W(38, 'kicks') - 0.3, t1),
        [pin('X4', 'HELPS ON THE ROLL', W(38, 'helps'), W(38, 'lifts') - 0.1, 'red'), pin('O4', 'LIFTS', W(38, 'lifts'), W(38, 'kicks') - 0.1, 'gold'),
         pin('O4', 'OPEN THREE', W(38, 'punished'), t1, 'gold')])
    item('caption', S(38), t1, text='THE HELP IS PUNISHED', sub='four lifts, one kicks it out: open three')
    t0 = t1
    cut['ch7'] = r3(S(40) - 0.6)
    t1 = cut['ch7']
    mg1 = M['g1']
    add('06-five', t0, 'g1', RM('g1', t0, mg1['contact2']).play(t1, 0.12), drift(CAM_MAIN, t0, t1, 0.95),
        markers(t0, t1) + [ring(p, t0 + 0.1 + 0.18 * i, t1, GOLD, 1.0, True) for i, p in enumerate(['O1', 'O5', 'O2', 'O3', 'O4'])])
    item('caption', S(39), t1, text='FIVE PLAYERS RUN THIS ACTION, NOT THREE')

    # ============================================================================ CH7 MISTAKES (incorrect vs correct)
    t0 = cut['ch7']
    item('chapter', t0, S(41) + 0.3, n=7, total=8, title='COMMON MISTAKES', sub='incorrect vs correct')
    add('07-start', t0, 'm-angle', RM('m-angle', t0, 0.0).hold(r3(S(41) - 0.15)), still(CAM_MAIN, t0, S(41) - 0.15), markers(t0, S(41) - 0.15))
    # (line, fix word, n, mistake play, p0, p1, correct play, q0, q1, camera, mistake label, fix label, mistake ov(fr,to), correct ov(fr,to), pins)
    mm = M
    MIS = [
        (41, 'Set', 0, 'm-angle', 0.3, 2.4, 'r1', 0.5, 1.7, CAM_CLOSE, 'FLAT SCREEN ANGLE', 'SET THE ANGLE',
         lambda a, b: [scr('m-angle', 'O5', 'X1', 1.2, a + 0.3, b), route('X1', 0.9, 2.4, a + 0.5, b, RED, True)],
         lambda a, b: [scr('r1', 'O5', 'X1', 1.22, a, b), route('O1', 0.9, 2.2, a, b)],
         ('X1', 'GOES OVER IT', 'O1', 'TURNS THE CORNER')),
        (42, 'Keep', 0, 'c2-bad', 0.0, 2.7, 'r1', 0.0, 0.3, CAM_TOP, 'CORNERS TOO HIGH', 'KEEP THE FLOOR WIDE',
         lambda a, b: [ring('O3', a, b, RED, 0.95), ring('O4', a, b, RED, 0.95), space(0, 3.6, a + 0.4, b, 1.25, 2.6, 1.5708, RED)],
         lambda a, b: [ring('O3', a, b, GOLD, 1.0), ring('O4', a, b, GOLD, 1.0), space(0, 3.4, a, b, 1.25, 2.6, 1.5708)],
         ('X4', 'PAINT CROWDED', 'O4', 'CORNER')),
        (43, 'It', 0, 'c3-late', 1.6, 4.0, 'r1', 1.4, 1.95, CAM_CLOSE, 'BACK SCREEN TOO LATE', 'HIT HIM AS HE TURNS',
         lambda a, b: [scr('c3-late', 'O2', 'X5', 3.7, a + 1.0, b), ring('O2', a + 1.0, b, RED, 0.95)],
         lambda a, b: [scr('r1', 'O2', 'X5', 1.82, a, b), glow('X5', a + 0.3, b, GOLD, 1.0, 1.0)],
         ('O2', 'TOO LATE', 'X5', 'HIT ON THE TURN')),
        (44, 'Screen', 0, 'm-norelocate', 1.5, 3.4, 'r2', 2.0, 3.8, CAM_MAIN, 'BACK SCREENER STAYS IN THE PAINT', 'SCREEN, THEN RELOCATE',
         lambda a, b: [cov('X2', 'O2', a + 0.6, b, RED), cov('X2', 'O5', a + 0.6, b, RED), ring('O2', a, b, RED, 0.95)],
         lambda a, b: [route('O2', 2.05, 3.62, a, b), ring('O2', a, b, GOLD, 1.0)],
         ('X2', 'GUARDS TWO', 'O2', 'RELOCATES')),
        (45, 'Roll', 0, 'm-rollstop', 1.3, 3.2, 'r1', 1.4, 3.2, CAM_MAIN, 'THE ROLLER STOPS', 'ROLL ALL THE WAY',
         lambda a, b: [ring('O5', a + 0.6, b, RED, 0.95), route('X5', 1.8, 2.8, a + 0.6, b, RED, True)],
         lambda a, b: [route('O5', 1.4, 3.5, a, b)],
         ('O5', 'STOPS EARLY', 'O5', 'TO THE RIM')),
        (46, 'Read', 1, 'm-predetermine', 2.0, 3.6, 'r2', 2.2, 3.9, CAM_MAIN, 'DECIDES BEFORE THE READ', 'READ FIRST, THEN PASS',
         lambda a, b: passes('m-predetermine', 0, 99, a, b) + [ring('X2', a + 0.6, b, RED, 0.9)],
         lambda a, b: passes('r2', 0, 99, a, b) + [ring('X2', a, b, WHITE, 0.9)],
         ('X2', 'IN THE HELP', 'O1', 'READS X2')),
        (47, 'Arrive', 0, 'm-moving', 0.6, 1.8, 'r1', 0.55, 1.35, CAM_CLOSE, 'MOVING SCREEN = FOUL', 'ARRIVE, STOP, THEN SCREEN',
         lambda a, b: [route('O5', 0.7, 1.5, a, b, RED, True), ring('O5', a + 0.3, b, RED, 0.95)],
         lambda a, b: [scr('r1', 'O5', 'X1', 1.22, a + 0.3, b), ring('O5', a, b, GOLD, 1.0)],
         ('O5', 'STILL MOVING', 'O5', 'SET, STOPPED')),
        (48, 'Keep', 0, 'm-static', 1.4, 3.2, 'c6-help', 2.0, 4.3, CAM_MAIN, 'EVERYBODY STANDS STILL', 'KEEP MOVING',
         lambda a, b: [ring('X4', a + 0.5, b, RED, 0.9), route('X4', 1.9, 3.0, a + 0.5, b, RED, True)],
         lambda a, b: [route('O4', 2.0, 3.8, a, b)] + passes('c6-help', 0, 99, a, b),
         ('X4', 'FREE TO HELP', 'O4', 'LIFTS')),
    ]
    for i, (k, fixw, fn, mk, p0, p1, ck, q0, q1, cm, lab_m, lab_c, ovm, ovc, pins) in enumerate(MIS):
        a = r3(S(k) - 0.15)
        f = r3(W(k, fixw, fn) - 0.2)
        b = r3(S(k + 1) - (0.6 if k == 48 else 0.15))
        if k == 48:
            cut['ch8'] = b
        # mistake: hold the start briefly, then play the mistake at <= 0.9x, hold on its end
        span = f - a
        rm = RM(mk, a, p0).hold(a + 0.35).reach(f - 0.3, p1, 0.9).hold(f)
        add(f'07-m{i + 1}', a, mk, rm, still(cm, a, f), markers(a, f) + ovm(a, f), [pin(pins[0], pins[1], a + 0.8, f, 'red')])
        item('verdict', a + 0.02, f, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.1)  # V2 (owner review): numbered, readable without audio
        item('caption', a + 0.1, f, text=lab_m, tone='red')
        rm = RM(ck, f, q0).reach(b, q1, 0.9)
        add(f'07-c{i + 1}', f, ck, rm, still(cm, f, b), markers(f, b) + ovc(f, b), [pin(pins[2], pins[3], f + 0.3, b, 'gold')])
        item('verdict', f + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.0)
        item('caption', f + 0.1, b, text=lab_c)
        del span

    # ============================================================================ CH8 COMPLETE GAME SITUATIONS
    t0 = cut['ch8']
    item('chapter', t0, S(50) - 0.1, n=8, total=8, title='COMPLETE GAME SITUATIONS', sub='three possessions · game speed + replay')
    G = [('g1', 50, 51, 'POSSESSION 1 · VS DROP'), ('g2', 52, 53, 'POSSESSION 2 · VS SWITCH'), ('g3', 54, 55, 'POSSESSION 3 · VS HEDGE')]
    for gi, (gk, kl, kr, lab) in enumerate(G):
        mg = M[gk]
        a = t0 if gi == 0 else cut[f'g{gi + 1}']
        rp = r3(S(kr) - 0.15)
        b = r3(S(kr + 1) - (0.5 if gk == 'g3' else 0.15))
        if gi < 2:
            cut[f'g{gi + 2}'] = b
        else:
            cut['summary'] = b
        cut[f'{gk}-replay'] = rp
        fin = mg.get('shot_in', mg.get('layup_in'))
        start = max(0.0, fin + 0.35 - (rp - S(kl) - 0.25))
        rm = RM(gk, a, start).hold(S(kl) + 0.25).play(rp, 1.0)
        add(f'08-{gk}-live', a, gk, rm, still(CAM_MAIN, a, rp), markers(a, rp))
        item('badge', S(kl), rp, text='GAME SPEED')
        item('caption', S(kl) + 0.05, rp, text=lab)
        if gk == 'g1':
            rm = RM(gk, rp, mg['ballscreen'] - 0.4).hold(S(kr) + 0.9).reach(W(kr, 'leaves') + 0.2, mg['tag'] + 0.3, 0.5) \
                .reach(W(kr, 'pops') + 0.3, mg['pop'] + 0.6, 0.5).reach(W(kr, 'finds') + 0.2, mg['p_pop'] + 0.1, 0.6) \
                .reach(W(kr, 'three') + 0.1, mg['shot'] + 0.2, 0.9).reach(b, fin + 0.15, 1.1)  # V2: through the make
            ov = [route('X2', mg['tag'] - 0.1, mg['tag'] + 1.1, W(kr, 'leaves') - 0.2, b, RED, True), route('O2', mg['pop'], mg['pop'] + 1.6, W(kr, 'pops') - 0.3, b),
                  ring('O2', W(kr, 'finds'), b, GOLD, 1.0, True)] + passes(gk, mg['ballscreen'], 99, W(kr, 'finds') - 0.4, b)
            pins = [pin('X2', 'LEAVES', W(kr, 'leaves'), W(kr, 'pops'), 'red'), pin('O2', 'POP · THREE', W(kr, 'finds'), b, 'gold')]
        elif gk == 'g2':
            rm = RM(gk, rp, mg['ballscreen'] - 0.4).hold(S(kr) + 0.1).reach(W(kr, 'switches') + 0.4, mg['switch'] + 0.1, 0.5) \
                .reach(W(kr, 'screens') + 0.4, mg['backscreen_hit'] + 0.05, 0.6).reach(W(kr, 'seals') + 0.4, mg['p_in'] - 0.2, 0.75) \
                .reach(W(kr, 'finishes') + 0.2, mg['p_in_c'] + 0.3, 0.75).play(b, 0.8)
            ov = [cov('X1', 'O5', W(kr, 'switches') + 0.2, W(kr, 'seals'), WHITE), scr(gk, 'O2', 'X1', mg['backscreen_hit'], W(kr, 'screens') - 0.2, W(kr, 'seals')),
                  route('O5', mg['roll'], mg['p_in_c'], W(kr, 'screens'), b), glow('O5', W(kr, 'seals') + 0.2, b, GOLD, 1.1, 1.0)] + passes(gk, mg['ballscreen'], 99, W(kr, 'seals'), b)
            pins = [pin('X1', 'SMALL ON FIVE', W(kr, 'switches') + 0.3, W(kr, 'seals') - 0.1, 'red'), pin('O5', 'SEALS', W(kr, 'seals'), b, 'gold')]
        else:
            rm = RM(gk, rp, mg['ballscreen'] - 0.4).hold(S(kr) + 0.1).reach(W(kr, 'hedge') + 0.9, mg['hedge'] + 0.5, 0.5) \
                .reach(W(kr, 'finds') + 0.5, mg['p_short_c'], 0.6).reach(W(kr, 'steps') + 0.4, mg['stepup'] + 0.1, 0.6) \
                .reach(W(kr, 'finds', 1) + 0.6, mg['p_corner_c'], 0.75).play(b, 0.85)
            ov = [ring('X5', W(kr, 'hedge'), W(kr, 'finds'), RED, 0.9), route('X4', mg['stepup'] - 0.5, mg['stepup'] + 0.3, W(kr, 'steps') - 0.3, b, RED, True),
                  ring('O4', W(kr, 'finds', 1), b, GOLD, 1.0, True)] + passes(gk, mg['ballscreen'], 99, W(kr, 'finds') - 0.4, b)
            pins = [pin('X5', 'HEDGE', W(kr, 'hedge'), W(kr, 'finds') - 0.1, 'red'), pin('O5', 'SHORT ROLL', W(kr, 'finds'), W(kr, 'steps') - 0.1, 'gold'),
                    pin('X4', 'STEPS UP', W(kr, 'steps'), W(kr, 'finds', 1), 'red'), pin('O4', 'CORNER THREE', W(kr, 'finds', 1) + 0.3, b, 'gold')]
        add(f'08-{gk}-replay', rp, gk, rm, [key(rp, CAM_MAIN), key(b, push(CAM_MAIN, 0.95), 'linear')], markers(rp, b) + ov, pins)
        item('badge', rp + 0.05, b, text='REPLAY · SLOW MOTION')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(S(57) - 0.35)
    t1 = cut['outro']
    add('09-summary', t0, 'r1', RM('r1', t0, 0.3).play(t1, 0.45), [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')],
        markers(t0, t1) + [scr('r1', 'O5', 'X1', 1.22, t0 + 0.5, t1 - 1.0), scr('r1', 'O2', 'X5', 1.82, t0 + 2.0, t1)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='THE SPAIN PICK AND ROLL', items=[
        {'text': 'SPACING', 'at': r3(W(56, 'spacing') - 0.1)},
        {'text': 'TIMING', 'at': r3(W(56, 'timing') - 0.1)},
        {'text': 'SCREEN ANGLES', 'at': r3(W(56, 'screen') - 0.1)},
        {'text': 'DEFENSIVE READS', 'at': r3(W(56, 'defensive') - 0.1)},
        {'text': 'COLLECTIVE DECISIONS', 'at': r3(W(56, 'collective') - 0.1)}])
    add('10-end', t1, 'r1', RM('r1', t1, 0.0).hold(END), still(CAM_MAIN, t1, END))
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer: chapter tags, legend, brand bug, progress
    chs = [cut['ch1'], cut['ch2'], cut['ch3'], cut['ch4'], cut['ch5'], cut['ch6'], cut['ch7'], cut['ch8'], cut['summary']]
    card_end = {1: S(2) + 0.4, 2: S(8) - 0.05, 3: S(13) - 0.05, 4: S(20) + 2.6, 5: S(29) + 0.4, 6: S(37) + 0.4, 7: S(41) + 0.3, 8: S(50) - 0.1}
    for n in range(1, 9):
        item('tag', card_end[n] - 0.3, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', cut['ch1'] + 0.3, cut['summary'], labels=['OFFENSE 1–5', 'MAN-TO-MAN DEFENSE'])
    item('bug', W(0, 'How') + 0.4, cut['outro'])
    item('progress', W(0, 'How'), cut['outro'], marks=[r3(c) for c in chs[1:8]], end=r3(cut['outro']))

    ep = {'id': 'e2al-003-spain-pick-and-roll', 'title': 'E2A LEARN 003 - The Spain Pick and Roll', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'pinWide': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': {k: PL[k] for k in sorted({s['play'].replace('e2al3-', '') for s in shots})}}
    ep['plays'] = {PIDS[k]: v for k, v in ep['plays'].items()}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 9)] \
        + [{'n': 9, 'title': 'Summary: five principles', 'start': r3(cut['summary'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'TOP': CAM_TOP, 'CLOSE': CAM_CLOSE, 'SUM': CAM_SUM}}
    # continuity: shots tile the timeline
    sh = sorted(shots, key=lambda s: s['at'])
    for x, y in zip(sh, sh[1:]):
        xe = x['at'] + x['remap'][-1][0]
        assert abs(xe - y['at']) < 0.011, ('gap/overlap between shots', x['id'], r3(xe), y['id'], y['at'])
    read_time(learn)
    return {'episode': ep, 'learn': learn}, meta


def read_time(learn, wps=3.3, base=0.6):
    """SYS-7 (owner 2026-12-13): every caption / point is on screen >= words / 3.3 + 0.6 s. A short one is extended
    (its 'to' only, never its 'from' = voice anchor) up to the next item of the same type; what still does not fit is
    reported for a text cut"""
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al003.fit.words.json'))
    ap.add_argument('--voice', default='e2al003/voice.wav')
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
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
