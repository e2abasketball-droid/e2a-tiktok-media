#!/usr/bin/env python3
"""E2A LEARN 001 - How to Attack a 2-3 Zone Defense (E2AL-001). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D (court, players, ball, 3D telestration, audio) + the reusable E2A Learn graphic layer (src/learn/).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-001/e2al001.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-001/plays.py -> tactical/plays/e2al-*.json (validated, learn/lib/validate.py).

  python3 learn/episodes/E2AL-001/_gen-e2al001.py --voice e2al001/mix.final.wav --out /tmp/e2al/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys


D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), '..', 'tools'))
import v3map as _v3  # noqa: E402
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
PIDS = {k: f'e2al-{k}' for k in ('c1-shift', 'c3-bad', 'c3-good', 'c4-r1', 'c4-r2', 'c4-r3', 'c5-bad', 'c5-good', 'c5-skip',
                                  'c5-overload', 'c5-drive', 'c6-a-shoot', 'c6-b-drive', 'c6-c-highpost', 'c6-d-short',
                                  'c6-e-reverse', 'c6-f-skip', 'c7-full')}
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in PIDS.items()}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 2-3 zone', 'Identifying the weak spots', 'Offensive spacing', 'High post & short corner',
            'Ball reversal & overloading', 'Reading the defense', 'A complete possession']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=34, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.08)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 10.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.08))           # key-point panel on the right
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))              # summary list on the left
CAM_TOP = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.03, 0.11, 0.07))
CAM_TOP_PANEL = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.34, 0.11, 0.07))
CAM_CLOSE = cam((-4.6, 6.4, 0.2, 8.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
CAM_CLOSE_L = cam((-6.4, 4.6, 0.2, 8.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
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
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X5', 'X4']], 'links2': [['X1', 'X3'], ['X2', 'X4']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
def P(k, pid, t):
    """V6: coach-frame (x, y) of player pid in play k at play time t, read from the validated play track (engine frame x = -coach x).
    Use it for every floor spot that shows where a PLAYER goes: never type those coordinates by hand (V5 bug: two mirrored spots)."""
    tr = PL[k]['tracks'][pid]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
            return r3(-(a[1] + (b[1] - a[1]) * f)), r3(a[2] + (b[2] - a[2]) * f)
    a = tr[-1] if t > tr[-1][0] else tr[0]
    return r3(-a[1]), r3(a[2])


spot = lambda k, pid, t, fr, to, r=0.9: space(*P(k, pid, t), fr, to, r)     # V6: destination spot derived from the play
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to: {'type': 'protect', 'ids': ['X3', 'X4', 'X5'], 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None):
    """pass dashes for every pass of play k released in [t_lo, t_hi] (play time); fr/to = global visibility window"""
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to))
    return out


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS = [], [], {}

    def add(sid, at, play, rm, cams, ov=(), scr=()):
        """everything in GLOBAL seconds; converted to shot-local here. rm = [[global t, play t], ...]"""
        loc = lambda g: r3(g - at)
        rml = [[loc(a), r3(b)] for a, b in rm]
        sp = []
        for (a, pa), (b, pb) in zip(rml, rml[1:]):
            assert b > a, (sid, 'remap not increasing', a, b)
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, 'playback speed', round(v, 3))
            sp.append(round(v, 2))
        SPEEDS[sid] = sp
        conv = []
        for o in ov:
            o = dict(o)
            if o.get('from') is not None:
                o['from'] = loc(o['from'])
            if o.get('to') is not None:
                o['to'] = loc(o['to'])
            conv.append(o)
        sc = []
        for o in scr:
            o = dict(o)
            o['from'], o['to'] = loc(o['from']), loc(o['to'])
            sc.append(o)
        shots.append({'id': sid, 'name': sid, 'at': r3(at), 'play': play, 'remap': rml,
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})

    def item(type_, fr, to, **kw):
        if type_ == 'caption' and kw.get('pos') != 'top':
            kw.setdefault('bottom', 112)               # V4 F-006 / SYS-4: lower thirds clear the legend (bottom-left)
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    # =========================================================================================== 00 INTRO (0 -> ch1)
    cut['ch1'] = r3(S(1) - 0.7)
    t0, t1 = 0.0, cut['ch1']
    rm = [[t0, 0.0], [t1, 0.0]]
    add('00-intro', t0, 'c1-shift', rm, [key(0, CAM_INTRO_A), key(t1, CAM_PANEL)],
        markers(W(0, 'You') - 0.4, t1) + [links(W(0, 'works') - 0.2, t1)])
    item('intro', 0, W(0, 'You') - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK', 'A 2-3 ZONE DEFENSE'],
         sub='A coaching masterclass: structure, weak spots, spacing and reads.', code='E2AL-001')
    item('point', W(0, 'You') + 0.2, t1, heading='In this lesson', items=[
        {'text': 'How the 2-3 zone works', 'at': r3(W(0, 'works') - 0.1)},
        {'text': 'Where it is vulnerable', 'at': r3(W(0, 'vulnerable') - 0.1)},
        {'text': 'How five players read it together', 'at': r3(W(0, 'read') - 0.2)}])

    # ======================================================================================= CH1 UNDERSTANDING THE ZONE
    t0 = cut['ch1']
    item('chapter', t0, Ee(1) + 0.75, n=1, total=7, title='UNDERSTANDING THE 2-3 ZONE')
    cut['c1m'] = r3(S(5) - 0.3)
    t1 = cut['c1m']
    ta, tb = W(2, 'Two'), W(2, 'Three')
    add('01-structure', t0, 'c1-shift', [[t0, 0.0], [t1, 0.0]], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [band(['X1', 'X2'], ta, W(3, 'The') - 0.1, WHITE, 0.2), band(['X3', 'X5', 'X4'], tb, W(3, 'The') - 0.1, WHITE, 0.2),
                           links(W(3, 'The'), t1), protect(W(3, 'back'), t1)])
    item('caption', ta, tb - 0.15, text='2 DEFENDERS UP TOP')
    item('caption', tb, Ee(2) + 0.05, text='3 DEFENDERS NEAR THE BASKET', sub='two low, one in the middle')
    item('caption', S(3), W(3, 'back') - 0.15, text='TOP 2: PRESSURE THE BALL', sub='protect the middle')
    item('caption', W(3, 'back'), Ee(3) + 0.05, text='BACK 3: PAINT · RIM · BASELINE')
    item('caption', S(4), Ee(4) + 0.3, text='EVERY PASS MOVES ALL FIVE', tone='white')

    # ball to the wing (line 5), ball to the corner (line 6): real speed pass, then the shift is held and named
    t0 = cut['c1m']
    m = M['c1-shift']
    cut['c1g'] = r3(S(7) - 0.25)
    t1 = cut['c1g']
    g_w = max(t0 + 0.5, W(5, 'Ball') - 0.1)          # wing release (V3: after 'This is a common version...')
    hold_w = m['p_wing_c'] + 1.35                    # zone settled
    g_c = S(6) + 0.15                                # corner release (with "Ball to the corner")
    hold_c = m['p_corner_c'] + 1.3
    rm = [[t0, m['p_wing'] - 0.5], [g_w - 0.5, m['p_wing'] - 0.4999], [g_w + (hold_w - m['p_wing']) * 1.0 + 0.0, hold_w], [g_c - 0.45, hold_w + 0.0001],
          [g_c, m['p_corner']], [g_c + (hold_c - m['p_corner']), hold_c], [t1, hold_c + 0.0002]]
    gw_c = g_w + (m['p_wing_c'] - m['p_wing'])
    gc_c = g_c + (m['p_corner_c'] - m['p_corner'])
    add('01-shift', t0, 'c1-shift', rm, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), dash('O1', 'O2', m['p_wing'], m['p_wing_c'], t0, gw_c + 0.7),
                           prev(['X1', 'X2', 'X3', 'X4', 'X5'], m['p_wing'], hold_w, gw_c + 0.2, g_c - 0.5),
                           dash('O2', 'O4', m['p_corner'], m['p_corner_c'], g_c - 0.2, gc_c + 0.7),
                           prev(['X1', 'X4', 'X5'], m['p_corner'], hold_c, gc_c + 0.2, t1)],
        [pin('X2', 'CLOSES OUT', W(5, 'nearest'), W(5, 'other') - 0.1, 'gold'), pin('X1', 'DROPS', W(5, 'other'), W(5, 'middle') - 0.1, 'gold'),
         pin('X5', 'BALL-SIDE BLOCK', W(5, 'middle'), W(5, 'weakside') - 0.1, 'gold'), pin('X3', 'PROTECTS THE RIM', W(5, 'weakside'), g_c - 0.5, 'gold'),
         pin('X4', 'TAKES THE CORNER', W(6, 'low'), W(6, 'middle') - 0.1, 'gold'), pin('X5', 'FRONTS THE POST', W(6, 'middle'), W(6, 'top') - 0.1, 'gold'),
         pin('X2', 'SINKS TO THE ELBOW', W(6, 'top'), t1, 'gold')])
    item('caption', S(5), W(5, 'Ball') - 0.1, text='A COMMON VERSION', sub='coaches adjust the details', tone='white')
    item('caption', W(5, 'Ball'), W(5, 'Ball') + 1.6, text='BALL TO THE WING')
    item('caption', S(6), S(6) + 1.6, text='BALL TO THE CORNER')

    # the goal (line 7): the rest of the passes at real speed, panel with the three goals
    t0 = cut['c1g']
    cut['ch2'] = r3(S(8) - 0.7)
    t1 = cut['ch2']
    rm = [[t0, m['p_back'] - 0.5], [t1, min(m['end'], m['p_back'] - 0.5 + (t1 - t0) * 0.95)]]
    add('01-goal', t0, 'c1-shift', rm, [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
        markers(t0, t1) + [links(t0, t1, hull=True)] + passes('c1-shift', m['p_back'] - 0.1, 99, t0, t1))
    item('point', t0 + 0.1, t1 + 0.3, heading='The zone\'s goal', items=[
        {'text': 'Keep the ball outside', 'at': r3(W(7, 'keep') - 0.1)},
        {'text': 'Keep the middle closed', 'at': r3(W(7, 'keep', 1) - 0.1)},
        {'text': 'Force contested shots', 'at': r3(W(7, 'force') - 0.1)}])

    # ============================================================================================ CH2 WEAK SPOTS
    t0 = cut['ch2']
    item('chapter', t0, Ee(8) + 0.75, n=2, total=7, title='IDENTIFYING THE WEAK SPOTS')
    cut['c2b'] = r3(S(10) - 0.2)
    t1 = cut['c2b']
    hp, gp, ws, sc, bl = W(9, 'high'), W(9, 'gaps'), W(9, 'weak'), W(9, 'short'), W(9, 'baseline')
    # play: zone at the top (high post, gaps) -> ball to the wing (weak side) -> ball to the corner (short corner, baseline)
    rm = [[t0, m['p_wing'] - 0.6], [ws - 0.7, m['p_wing'] - 0.5999], [ws - 0.7 + 2.4, m['p_wing'] - 0.6 + 2.4], [sc - 0.9, m['p_wing'] + 1.8001]]
    # (wing shift settles 1.8 s after the release) then the corner pass
    rm += [[sc - 0.9 + 0.7, m['p_corner']], [sc - 0.9 + 0.7 + 1.9, m['p_corner'] + 1.9], [t1, m['p_corner'] + 1.9001]]
    add('02-spots', t0, 'c1-shift', rm, [key(t0, CAM_TOP), key(t1, CAM_TOP)],
        markers(t0, t1) + [links(t0 + 0.6, t1),
                           space(0, 6.0, hp, ws - 0.6, 0.95), ftext('HIGH POST', 0, 6.0, hp + 0.2, ws - 0.6),   # V4: high post on the FT line (3 s)
                           space(0, 8.6, gp, ws - 0.6, 0.8), space(3.85, 5.9, gp + 0.25, ws - 0.6, 0.8), space(-3.85, 5.9, gp + 0.4, ws - 0.6, 0.8),
                           ftext('GAP', 0, 8.6, gp + 0.3, ws - 0.6, 0.5), ftext('GAP', 3.85, 5.9, gp + 0.45, ws - 0.6, 0.5), ftext('GAP', -3.85, 5.9, gp + 0.6, ws - 0.6, 0.5),
                           space(-4.9, 3.4, ws + 0.4, sc - 0.9, 1.6, 2.4, 1.2), ftext('WEAK SIDE', -4.9, 3.4, ws + 0.6, sc - 0.9),
                           space(4.25, 0.95, sc + 0.2, t1, 0.9), ftext('SHORT CORNER', 4.25, 2.0, sc + 0.3, bl - 0.1, 0.5),
                           space(1.0, 0.45, bl, t1, 0.55, 3.2, 0.0), ftext('BASELINE', -1.2, 0.55, bl + 0.2, t1, 0.5)]
        + [dash('O1', 'O2', m['p_wing'], m['p_wing_c'], ws - 0.8, ws + 1.6), dash('O2', 'O4', m['p_corner'], m['p_corner_c'], sc - 0.6, sc + 1.4)])
    item('caption', hp, gp - 0.1, text='1 · THE HIGH POST', sub='between lines')
    item('caption', gp, ws - 0.1, text='2 · THE GAPS', sub='between defenders')
    item('caption', ws, sc - 0.1, text='3 · THE WEAK SIDE', sub='after the shift')
    item('caption', sc, bl - 0.1, text='4 · THE SHORT CORNER', sub='low defender steps out')
    item('caption', bl, Ee(9) + 0.1, text='5 · THE BASELINE', sub='behind ball-watchers')
    # line 10: not fixed holes: the ball keeps moving, the spaces open and close
    t0 = cut['c2b']
    cut['ch3'] = r3(S(11) - 0.7)
    t1 = cut['ch3']
    p0 = m['p_corner'] + 1.9
    rm = [[t0, p0], [t1, min(m['end'], p0 + (t1 - t0) * 0.85)]]
    add('02-moving', t0, 'c1-shift', rm, [key(t0, CAM_TOP), key(t1, push(CAM_TOP, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1, hull=True)] + passes('c1-shift', p0, 99, t0, t1))
    item('caption', W(10, 'They'), t1 + 0.2, text='THEY OPEN AND CLOSE', sub='depending on where the defenders stand')

    # =========================================================================================== CH3 SPACING
    t0 = cut['ch3']
    item('chapter', t0, Ee(11) + 0.75, n=3, total=7, title='OFFENSIVE SPACING')
    cut['c3g'] = r3(S(13) - 0.3)
    t1 = cut['c3g']
    mb = M['c3-bad']
    rm = [[t0, 0.0], [S(12) + 3.0, 0.0001], [t1, min(mb['end'], (t1 - S(12) - 3.0) * 0.95)]]
    pairs = [('X1', 'O1'), ('X2', 'O2'), ('X4', 'O3'), ('X3', 'O4'), ('X5', 'O5')]
    add('03-bad', t0, 'c3-bad', rm, [key(t0, CAM_TOP), key(t1, CAM_TOP)],
        markers(t0, t1) + [cov(a, b, W(12, 'One'), t1, RED) for a, b in pairs] + [space(0, 3.2, W(12, 'bigs'), W(12, 'One') + 0.2, 1.5, 2.4, 0.0, RED)]
        + passes('c3-bad', 0, 99, t0, t1))
    item('badge', S(12), t1, text='MISTAKE', tone='red')
    item('caption', S(12) + 0.2, W(12, 'One') - 0.1, text='IN FRONT OF THE DEFENDERS', tone='red', sub='and both bigs crowd the paint')
    item('caption', W(12, 'One'), t1, text='ONE DEFENDER COVERS ONE PLAYER', tone='red', sub='without moving')
    # good spacing (line 13) + shift into the next gap (line 14)
    t0 = cut['c3g']
    cut['ch4'] = r3(S(15) - 0.7)
    t1 = cut['ch4']
    mg = M['c3-good']
    g_sh = S(14) + 0.2
    rm = [[t0, 0.0], [g_sh - mg['p1'] + 0.0, 0.0001], [t1, min(mg['end'], 0.0001 + (t1 - g_sh + mg['p1']) * 0.9)]]
    rm = [[t0, 0.0], [g_sh, 0.0001], [t1, min(mg['end'], (t1 - g_sh) * 0.95 + 0.0001)]]
    tw = W(13, 'Each')
    add('03-good', t0, 'c3-good', rm, [key(t0, CAM_TOP), key(g_sh, push(CAM_TOP, 0.95), 'linear'), key(t1, push(CAM_TOP, 0.95))],   # V4 F-015
        markers(t0, t1) + [links(t0, g_sh)]
        + [cov(a, b, tw, g_sh - 0.2, GOLD) for a, b in (('O1', 'X1'), ('O1', 'X2'), ('O2', 'X2'), ('O2', 'X4'), ('O3', 'X1'), ('O3', 'X3'),
                                                          ('O4', 'X5'), ('O4', 'X1'), ('O5', 'X4'), ('O5', 'X5'))]
        + [route(p, mg['respace'] - 0.1, mg['end'], g_sh, t1) for p in ('O1', 'O3', 'O4', 'O5')] + passes('c3-good', 0, 99, g_sh - 0.3, t1)
        + [ring('O1', W(13, 'guard'), W(13, 'two') , GOLD), ring('O2', W(13, 'two'), W(13, 'one', 1), GOLD), ring('O3', W(13, 'two'), W(13, 'one', 1), GOLD),
           ring('O4', W(13, 'one', 1), W(13, 'one', 2), GOLD), ring('O5', W(13, 'one', 2), tw, GOLD)],
        [pin('O1', 'SPLITS THE TOP', W(13, 'guard'), tw - 0.1, 'gold'), pin('O2', 'GAP', W(13, 'two'), tw - 0.1, 'gold'), pin('O3', 'GAP', W(13, 'two') + 0.15, tw - 0.1, 'gold'),
         pin('O4', 'HIGH POST', W(13, 'one', 1), tw - 0.1, 'gold'), pin('O5', 'SHORT CORNER', W(13, 'one', 2), tw - 0.1, 'gold')])
    item('badge', t0, t1, text='CORRECT SPACING')                    # V4 F-012: on the cut frame (was S(13), +0.3 s)
    item('caption', tw, W(13, 'and', 1) - 0.1, text='EACH ATTACKER SITS BETWEEN TWO DEFENDERS', sub='the zone has to decide who takes him')
    item('caption', W(13, 'and', 1), g_sh - 0.1, text='THE PASSER HAS MORE THAN ONE OPTION', tone='white')
    item('caption', g_sh, t1 + 0.1, text='THE ZONE SHIFTS → SHIFT INTO THE NEXT GAP')

    # ================================================================================= CH4 HIGH POST & SHORT CORNER
    t0 = cut['ch4']
    item('chapter', t0, Ee(15) + 0.75, n=4, total=7, title='THE HIGH POST & THE SHORT CORNER')
    m1, m2, m3 = M['c4-r1'], M['c4-r2'], M['c4-r3']
    cut['r1'] = r3(S(17) - 0.25)
    t1 = cut['r1']
    gp_ = S(16) + 0.3                                  # wing release on "Ball to the wing"
    g_flash = W(16, 'flashes') - 0.35
    rm = [[t0, 0.0], [gp_, m1['p_wing']], [g_flash, m1['flash'] - 0.0 if g_flash - gp_ >= m1['flash'] - m1['p_wing'] else m1['p_wing'] + (g_flash - gp_)]]
    # from the flash to the catch at real speed, then hold on the catch
    rm[-1] = [g_flash, m1['flash']] if g_flash - gp_ >= (m1['flash'] - m1['p_wing']) else rm[-1]
    rm += [[g_flash + (m1['p_hp_c'] + 0.25 - m1['flash']), m1['p_hp_c'] + 0.25], [t1, m1['p_hp_c'] + 0.2501]]
    if not rm[2][1] > rm[1][1]:
        rm.pop(2)
    add('04-entry', t0, 'c4-r1', rm, [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95))],
        markers(t0, t1) + [links(t0, t1), route('O4', m1['flash'], m1['p_hp_c'], g_flash - 0.3, t1), spot('c4-r1', 'O4', m1['p_hp_c'], t0 + 0.5, g_flash + 0.6, 0.9)]
        + passes('c4-r1', 0, 99, t0, t1) + [ring('O4', g_flash + 1.0, t1, GOLD, 1.0, True)],
        [pin('O4', 'TWO-HAND CATCH', W(16, 'catches'), W(16, 'pivots') - 0.1, 'gold'), pin('O4', 'PIVOTS · FACES THE RIM', W(16, 'pivots'), t1, 'gold')])
    item('tag', Ee(15) + 0.6, END - 0.5, n=4, title='High post & short corner') if False else None

    def read(sid, k_label, k_line, play, mm, branch_from, extra_ov, title, sub, t_end_):
        t0_ = cut[sid]
        p0_ = mm['p_hp_c'] - 0.35
        g0 = Ee(k_label) + 0.1                       # after "Read N."
        rm_ = [[t0_, p0_], [g0, p0_ + 0.0001], [t_end_, min(mm['end'], p0_ + 0.0001 + (t_end_ - g0) * 0.85)]]
        add(sid, t0_, play, rm_, [key(t0_, CAM_CLOSE), key(t_end_, CAM_CLOSE)],
            markers(t0_, t_end_) + [links(t0_, t_end_)] + extra_ov(g0, t_end_) + passes(play, mm['p_hp_c'], 99, g0, t_end_))
        item('caption', S(k_label), t_end_ + 0.05, text=title, sub=sub)
        return g0

    cut['r2'] = r3(S(19) - 0.25)
    read('r1', 17, 18, 'c4-r1', m1, None,
         lambda g0, te: [ring('O4', g0, te, GOLD, 1.0), ring('X5', g0, te, WHITE, 0.9)],
         'READ 1 · NOBODY STEPS UP', 'four is square to the rim · shoots', cut['r2'])
    cut['r3'] = r3(S(21) - 0.25)
    # V6: O5's spot = his real short-corner catch (from the play), shown on 'the space behind him' once X5 has left it
    read('r2', 19, 20, 'c4-r2', m2, None,
         lambda g0, te: [ring('X5', g0, te, RED, 0.9), route('X5', m2['stepup'] - 0.1, m2['stepup'] + 0.9, g0, te, RED, True),
                         route('O5', m2['p_hp_c'] + 0.05, m2['p_sc_c'], g0, te),
                         spot('c4-r2', 'O5', m2['p_sc_c'], W(20, 'space') - 0.2, te, 0.9)],
         'READ 2 · THE MIDDLE STEPS UP', 'four finds five behind him', cut['r3'])
    cut['recap4'] = r3(S(23) - 0.25)
    read('r3', 21, 22, 'c4-r3', m3, None,
         lambda g0, te: [route('X1', m3['collapse'] - 0.1, m3['collapse'] + 1.0, g0, te, RED, True), route('X2', m3['collapse'] - 0.1, m3['collapse'] + 1.0, g0, te, RED, True),
                         ring('O2', g0 + 0.8, te, GOLD, 1.0)],
         'READ 3 · THE TOP COLLAPSES', 'four kicks out to the open shooter', cut['recap4'])
    # recap: same catch, three reactions
    t0 = cut['recap4']
    cut['ch5'] = r3(S(24) - 0.7)
    t1 = cut['ch5']
    add('04-recap', t0, 'c4-r1', [[t0, m1['p_hp_c'] + 0.05], [t1, m1['p_hp_c'] + 0.0501]], [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1), ring('O4', t0, t1, GOLD, 1.0, True), spot('c4-r1', 'O5', m1['p_hp_c'] + 0.05, t0 + 0.4, t1, 0.8), spot('c4-r1', 'O2', m1['p_hp_c'] + 0.05, t0 + 0.6, t1, 0.8)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Same catch · three reads', items=[
        {'text': 'Nobody steps up → shoot', 'at': r3(W(23, 'Three') - 0.05)},
        {'text': 'Middle steps up → five', 'at': r3(W(23, 'Three') + 0.45)},
        {'text': 'Top collapses → kick out', 'at': r3(W(23, 'Three') + 0.95)},
        {'text': 'Four reads, then decides', 'at': r3(W(23, 'reads') - 0.1), 'tone': 'white'}])

    # ============================================================================= CH5 BALL REVERSAL & OVERLOADING
    t0 = cut['ch5']
    item('chapter', t0, Ee(24) + 0.75, n=5, total=7, title='BALL REVERSAL & OVERLOADING')

    def run(sid, play, t0_, t1_, start_g, p_start=0.0, speed=1.0, cams=None, ov=(), scr=(), lead_hold=True):
        mm = M[play]
        rm_ = [[t0_, p_start]]
        if start_g > t0_ + 0.05:
            rm_.append([start_g, p_start + 0.0001])
        g = rm_[-1][0]
        pend = min(mm['end'], rm_[-1][1] + (t1_ - g) * speed)
        rm_.append([t1_, pend])
        add(sid, t0_, play, rm_, cams or [key(t0_, CAM_MAIN), key(t1_, CAM_MAIN)], markers(t0_, t1_) + list(ov) + passes(play, 0, 99, t0_, t1_), scr)

    cut['c5g'] = r3(S(26) - 0.25)
    run('05-bad', 'c5-bad', t0, cut['c5g'], S(25) + 0.2, 0.0, 0.95, ov=[links(t0, cut['c5g'], hull=True)])
    item('badge', S(25), cut['c5g'], text='MISTAKE', tone='red')
    item('caption', S(25) + 0.2, cut['c5g'], text='THE BALL MOVES, NOBODY THREATENS', tone='red', sub='moving without threatening is not enough', pos='top', top=150)   # V4 F-002: off the ball
    cut['c5s'] = r3(S(27) - 0.25)
    mg5 = M['c5-good']
    run('05-good', 'c5-good', cut['c5g'], cut['c5s'], S(26) + 0.6, 0.0, 0.95,
        ov=[links(cut['c5g'], cut['c5s'], hull=True), ring('O2', cut['c5g'] + 1.2, cut['c5g'] + 3.4, GOLD), ring('O3', cut['c5s'] - 2.6, cut['c5s'], GOLD)])
    item('badge', S(26), cut['c5s'], text='WITH INTENT')
    item('caption', S(26) + 0.2, cut['c5s'], text='CATCH READY TO SHOOT', sub='the zone moves further and faster')
    cut['c5o'] = r3(S(28) - 0.25)
    ms = M['c5-skip']
    g0 = S(27) + 0.1
    run('05-skip', 'c5-skip', cut['c5s'], cut['c5o'], g0, 0.0, 0.95, cams=[key(cut['c5s'], CAM_MAIN), key(cut['c5o'], CAM_MAIN)],
        ov=[links(cut['c5s'], cut['c5o']), route('O2', 2.0, ms['p_skip_c'], g0, cut['c5o']), route('O5', 2.2, ms['p_skip_c'], g0, cut['c5o']),
            space(6.85, 1.4, W(27, 'skip') - 0.3, cut['c5o'], 1.0)])
    item('caption', S(27) + 0.1, W(27, 'When') - 0.1, text='QUICK REVERSAL', sub='the whole zone travels')
    item('caption', W(27, 'When'), cut['c5o'], text='SKIP PASS TO THE WEAK SIDE', sub='the ball arrives before the defense')
    cut['c5d'] = r3(S(29) - 0.25)
    mo = M['c5-overload']
    # overload: the cutter runs the baseline from the start; the wing pass lands with "three attackers on one side"
    p_st = max(0.0, mo['p_wing'] - (W(28, 'three') - cut['c5o']) * 0.95 + 0.3)
    run('05-overload', 'c5-overload', cut['c5o'], cut['c5d'], cut['c5o'] + 0.05, p_st, 0.95,
        ov=[links(cut['c5o'], cut['c5d']), route('O3', 0.3, mo['p_wing'], cut['c5o'], cut['c5d']),
            band(['O2', 'O3', 'O5'], W(28, 'three'), cut['c5d'], GOLD, 0.16), ring('X2', W(28, 'Two'), cut['c5d'], RED, 0.9), ring('X4', W(28, 'Two'), cut['c5d'], RED, 0.9)])
    item('caption', S(28) + 0.1, cut['c5d'], text='OVERLOAD · 3 v 2', sub='move it quickly: two struggle to cover three')
    cut['ch6'] = r3(S(30) - 0.7)
    md = M['c5-drive']
    run('05-drive', 'c5-drive', cut['c5d'], cut['ch6'], S(29) + 0.1, 0.0, 0.85,
        ov=[links(cut['c5d'], cut['ch6']), route('O3', md['drive'] - 0.05, md['p_next'], S(29) + 0.5, cut['ch6']), ring('O5', W(29, 'next') - 0.2, cut['ch6'], GOLD)])
    item('caption', S(29) + 0.1, W(29, 'Two') - 0.1, text='ATTACK THE CLOSEOUT', sub='drive the gap')
    item('caption', W(29, 'Two'), cut['ch6'], text='TWO STOP THE BALL → NEXT PASS IS OPEN')

    # ===================================================================================== CH6 READING THE DEFENSE
    t0 = cut['ch6']
    item('chapter', t0, W(30, 'Same') - 0.2, n=6, total=7, title='READING THE DEFENSE')
    reads = [('a-shoot', 31, 'LATE CLOSEOUT', 'SHOOT'), ('b-drive', 32, 'CLOSEOUT OUT OF CONTROL', 'DRIVE THE GAP'),
             ('c-highpost', 33, 'EMPTY HIGH POST', 'HIT THE HIGH POST'), ('d-short', 34, 'LOW DEFENDER JUMPS OUT', 'HIT THE SHORT CORNER'),
             ('e-reverse', 35, 'ZONE OVERPLAYS THIS SIDE', 'REVERSE THE BALL'), ('f-skip', 36, 'WEAK SIDE SINKS', 'SKIP IT')]
    cut['c6-a-shoot'] = r3(S(31) - 0.15)
    mA = M['c6-a-shoot']
    run('06-start', 'c6-a-shoot', t0, cut['c6-a-shoot'], W(30, 'Same'), 0.0, 0.0, cams=[key(t0, CAM_PANEL), key(cut['c6-a-shoot'], CAM_PANEL)],
        ov=[links(t0, cut['c6-a-shoot'])])
    item('caption', W(30, 'Same'), cut['c6-a-shoot'], text='SAME START · BALL ON THE WING', tone='white')
    nxt = {r[0]: (reads[i + 1][0] if i + 1 < len(reads) else None) for i, r in enumerate(reads)}
    cut['c6-end'] = r3(S(37) - 0.2)
    panel_items = []
    for i, (rid, k, what, do) in enumerate(reads):
        play = f'c6-{rid}'
        mm = M[play]
        a = cut[f'c6-{rid}'] if i == 0 else r3(S(k) - 0.15)
        cut[f'c6-{rid}'] = a
        b = r3(S(reads[i + 1][1]) - 0.15) if i + 1 < len(reads) else cut['c6-end']
        p_st = mm['p_wing'] - 0.15
        run(f'06-{rid}', play, a, b, a + 0.05, p_st, 1.0, cams=[key(a, CAM_PANEL), key(b, CAM_PANEL)], ov=[links(a, b)])
        item('caption', a + 0.1, b, text=f'{what} → {do}', sub=f'read {i + 1}/6')
        panel_items.append({'text': do.capitalize() if do != 'SKIP IT' else 'Skip it', 'at': r3(a + 0.15)})
    item('point', cut['c6-a-shoot'] + 0.05, S(38) - 0.5, heading='Read → decide', items=panel_items)
    t0 = cut['c6-end']
    cut['ch7'] = r3(S(38) - 0.6)
    t1 = cut['ch7']
    run('06-end', 'c6-f-skip', t0, t1, t0 + 0.05, M['c6-f-skip']['end'] - 0.0001 - (t1 - t0 - 0.05) * 0.0, 0.0, cams=[key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
        ov=[links(t0, t1, hull=True)])
    item('caption', W(37, 'Recognize') - 0.1, t1 + 0.2, text='RECOGNIZE THE REACTION · DECIDE TOGETHER')

    # ===================================================================================== CH7 COMPLETE POSSESSION
    t0 = cut['ch7']
    m7 = M['c7-full']
    item('chapter', t0, S(38) + 2.6, n=7, total=7, title='A COMPLETE POSSESSION', sub='at game speed')
    cut['replay'] = r3(S(39) - 0.15)
    g_go = S(38) + 0.9
    add('07-live', t0, 'c7-full', [[t0, 0.0], [g_go, 0.0001], [cut['replay'], min(m7['end'], (cut['replay'] - g_go) * 1.0)]],
        [key(t0, CAM_MAIN), key(cut['replay'], CAM_MAIN)], markers(t0, cut['replay']))
    item('badge', S(38) + 2.7, cut['replay'], text='GAME SPEED')
    # slow replay with freezes (lines 40-42)
    t0 = cut['replay']
    cut['summary'] = r3(S(43) - 0.45)
    t1 = cut['summary']
    gA = S(40)                                   # "The entry moves the zone"
    gB = S(41)                                   # "The top defender closes out from far away"
    gC = S(42)                                   # "Four is open at the high post"
    gD = W(42, 'Five')                           # "Five is alone in the short corner"
    rm = [[t0, 0.0], [gA, 0.0001],
          [gB - 0.2, m7['p_rev2']],                                      # entry + reversal + baseline run (~0.7x)
          [gB + 1.2, m7['p_rev2_c'] + 0.02],                              # the long closeout (slow)
          [W(41, 'Three') + 0.1, m7['fake']],
          [W(41, 'two') - 0.1, m7['two'] + 0.1], [gC - 0.3, m7['two'] + 0.1001],           # freeze: two defenders on the ball
          [gC + 0.9, m7['p_hp_c']], [W(42, 'must') + 0.2, m7['stepup'] + 0.6], [gD - 0.2, m7['stepup'] + 0.6001],   # freeze: X5 steps up
          [gD + 1.2, m7['p_sc_c']], [W(42, 'late') + 0.2, m7['p_sc_c'] + 0.25], [W(42, 'finishes') - 0.1, m7['p_sc_c'] + 0.6],
          [t1, min(m7['end'], m7['p_sc_c'] + 0.6 + (t1 - W(42, 'finishes') + 0.1) * 0.55)]]
    add('07-replay', t0, 'c7-full', rm, [key(t0, CAM_MAIN), key(gB - 0.2, CAM_MAIN), key(gC - 0.4, CAM_CLOSE_L), key(t1, push(CAM_CLOSE_L, 0.96))],
        markers(t0, t1) + [links(t0, t1)]
        + passes('c7-full', 0, 99, t0, t1)
        + [route('O5', m7['baseline'], m7['p_rev2'] + 0.2, W(40, 'five') - 0.4, gB + 0.6),
           route('X1', m7['p_rev2'] - 0.05, m7['p_rev2_c'] + 0.6, gB, W(41, 'Three'), RED, True),
           route('O3', m7['drive'] - 0.05, m7['two'] + 0.4, W(41, 'Three'), gC + 0.4),
           ring('X1', W(41, 'two') - 0.1, gC, RED, 0.85), ring('X3', W(41, 'two') - 0.1, gC, RED, 0.85),
           ring('O4', gC, gD, GOLD, 1.0, True), spot('c7-full', 'O4', m7['p_hp_c'], gC - 0.2, gC + 1.0, 0.85),
           ring('X5', W(42, 'middle') - 0.1, gD + 0.4, RED, 0.85),
           spot('c7-full', 'O5', m7['p_sc_c'], gD - 0.2, t1, 0.95), ring('O5', gD, t1, GOLD, 1.0, True),
           route('X4', m7['late'] - 0.05, m7['late'] + 1.3, W(42, 'weakside') - 0.1, t1, RED, True)],
        [pin('X1', 'FAR CLOSEOUT', gB + 0.3, W(41, 'Three') + 0.2, 'red'), pin('O4', 'OPEN', gC + 0.3, gD - 0.3, 'gold'),
         pin('X5', 'MUST STEP UP', W(42, 'must') - 0.1, gD - 0.2, 'red'), pin('O5', 'ALONE', gD + 0.3, W(42, 'weakside') - 0.2, 'gold'),
         pin('X4', 'LATE', W(42, 'late') - 0.1, W(42, 'finishes') + 0.3, 'red')])
    item('badge', t0 + 0.05, t1, text='REPLAY · SLOW MOTION')
    item('caption', gA, gB - 0.15, text='ENTRY · REVERSAL · BASELINE RUN')
    item('caption', gB, gC - 0.15, text='ATTACK THE CLOSEOUT', sub='two defenders step in')
    item('caption', gC, gD - 0.15, text='HIGH POST', sub='the middle defender must step up')
    item('caption', gD, t1 + 0.1, text='SHORT CORNER → FINISH', sub='the weak-side help is late')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(S(44) - 0.35)
    t1 = cut['outro']
    run('08-summary', 'c5-good', t0, t1, t0 + 0.05, 0.0, 0.55, cams=[key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], ov=[links(t0, t1, hull=True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='HOW TO ATTACK A 2-3 ZONE', items=[
        {'text': 'OCCUPY THE GAPS', 'at': r3(W(43, 'occupy') - 0.1)},
        {'text': 'GET THE BALL TO THE HIGH POST', 'at': r3(W(43, 'Get') - 0.1)},
        {'text': 'USE THE SHORT CORNER & THE BASELINE', 'at': r3(W(43, 'Use') - 0.1)},
        {'text': 'REVERSE WITH PURPOSE', 'at': r3(W(43, 'Reverse') - 0.1)},
        {'text': 'MAKE THE DEFENSE CLOSE OUT', 'at': r3(W(43, 'make') - 0.1)},
        {'text': 'READ THE REACTION TOGETHER', 'at': r3(W(43, 'read') - 0.1)}])
    run('09-end', 'c5-good', t1, END, t1 + 0.05, 0.0, 0.0, cams=[key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer: chapter tags, legend, brand bug, progress
    chs = [cut['ch1'], cut['ch2'], cut['ch3'], cut['ch4'], cut['ch5'], cut['ch6'], cut['ch7'], cut['summary']]
    card_end = {1: Ee(1) + 0.75, 2: Ee(8) + 0.75, 3: Ee(11) + 0.75, 4: Ee(15) + 0.75, 5: Ee(24) + 0.75, 6: W(30, 'Same') - 0.2, 7: S(38) + 2.6}
    for n in range(1, 8):
        item('tag', card_end[n] - 0.3, chs[n] - 0.1 if n < 7 else chs[7] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', cut['ch1'] + 0.3, cut['summary'])
    item('bug', W(0, 'You') + 0.4, cut['outro'])
    item('progress', W(0, 'You'), cut['outro'], marks=[r3(c) for c in chs[1:7]], end=r3(cut['outro']))
    learn = [x for x in learn if x]

    ep = {'id': 'e2al-001-attack-2-3-zone', 'title': 'E2A LEARN 001 - How to Attack a 2-3 Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 8)] \
        + [{'n': 8, 'title': 'Summary', 'start': r3(cut['summary'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'TOP': CAM_TOP, 'CLOSE': CAM_CLOSE, 'SUM': CAM_SUM}}
    # SYS-7 (00_SISTEMICOS 13 Dec 2026): reading time = words/3.3 + 0.6 s. A short caption keeps its 'from' and extends its
    # 'to' up to the start of the next caption (and never over a chapter card or past the end).
    caps = sorted([i for i in learn if i['type'] == 'caption'], key=lambda i: i['from'])
    walls = sorted(i['from'] for i in learn if i['type'] == 'chapter')
    for k, c in enumerate(caps):
        need = len([w for w in (c['text'] + ' ' + c.get('sub', '')).split() if any(ch.isalnum() for ch in w)]) / 3.3 + 0.6
        if c['to'] - c['from'] < need:
            lim = min([caps[k + 1]['from'] if k + 1 < len(caps) else END] + [w for w in walls if w > c['from']])
            c['to'] = r3(max(c['to'], min(c['from'] + need, lim - 0.05)))
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al001.fit.words.json'))
    ap.add_argument('--voice', default='e2al001/voice.wav')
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
