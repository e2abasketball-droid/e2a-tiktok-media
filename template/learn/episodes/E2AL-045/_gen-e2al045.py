#!/usr/bin/env python3
"""E2A LEARN 045 - The 1-3-1 Three-Quarter Court Press (E2AL-045). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Defence view. Different from E2AL-013 (1-3-1 zone, contain) and E2AL-035 (1-3-1 half-court trap, pick-up past the centre
line): here the same five spots pick the ball up at the far free-throw line, ALLOW the inbound, steer it up one sideline
and trap BEFORE half court (learn/lib/press131.py, rules checked by validate_press131.py; numbering = zone131: X1 front,
X2 left wing, X3 middle, X4 right wing, X5 safety). Plays: plays.py (13 plays e2al45-*, all validators green; the mistake
plays fail their rule by design).

Cameras: full-court side view (fullcourt.fc_cam, yaw 90): the inbound end (y = 28) is screen-LEFT, the attacked basket
(y = 0) screen-RIGHT. Audio-first: every cut and graphic is anchored to the fitted narration words
(e2al045.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Chapter 9: MISTAKE #N then CORRECT
EXECUTION, split on the pause between the error and its fix. Chapter 10: three possessions at game speed (through the
pause after "Situation N"), each followed by a tactical replay under its description line.

  python3 learn/episodes/E2AL-045/_gen-e2al045.py --voice e2al045/mix.final.wav --out /tmp/e2al45/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
from press131 import PICKUP_LINE as PU  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al45-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx right-positive, y from the attacked baseline) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding three-quarter pressure', 'The initial alignment', 'Influencing the ball', 'Creating the first trap',
            'Rotations behind the trap', 'Reacting to ball reversal', 'Protecting against long passes', 'Transition into half-court defense',
            'Common mistakes', 'Complete game situations']
CH_LINE = [1, 5, 10, 15, 21, 26, 31, 36, 41, 49]
NCH = len(CHAPTERS)


# ------------------------------------------------------------------------------------------------------------ cameras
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


C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_PRESS = fc_cam((-7.6, 7.6, 5.0, 29.2))                         # the press zone: inbound end to the safety
C_PRESS_IN = fc_cam((-7.6, 7.6, 5.0, 30.0))                      # V2 (SYS-9): same, with the inbounder behind the far baseline in frame
C_BACK = fc_cam((-7.6, 7.6, 12.0, 29.2))                         # backcourt: inbound, pick-up, steer
C_PICK = fc_cam((-1.5, 7.6, 17.5, 29.0), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))   # the catch and the pick-up, close
C_TRAP = fc_cam((0.5, 7.6, 12.0, 21.5), pitch=50, safe=(0.05, 0.05, 0.14, 0.15))    # the sideline trap before half court
C_TRAPW = fc_cam((-3.0, 7.6, 9.0, 22.0), pitch=50)               # the trap + the three behind it
C_TALK = fc_cam((-1.2, 7.6, 6.2, 21.5), pitch=50, safe=(0.05, 0.08, 0.14, 0.15))   # GEV3 remake: the trap + X2 dropping to the basket (its BASKET! call was cut off by C_TRAP)
C_REV = fc_cam((-7.6, 7.6, 13.0, 27.4), pitch=50)                # reversal across the backcourt
C_DEEP = fc_cam((-7.6, 7.6, 3.0, 22.0))                          # long passes, the safety
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 17.0))                        # transition into the half-court zone
C_FULL_P, C_PRESS_P, C_TRAPW_P, C_BACK_P = panel(C_FULL), panel(C_PRESS), panel(C_TRAPW), panel(C_BACK)
C_SUM = lpanel(C_PRESS)
C_INTRO = {**C_FULL, 'yaw': 64, 'pitch': 40, 'dist': r3(C_FULL['dist'] * 0.92)}
C_OUT = {**C_FULL, 'yaw': 112, 'pitch': 46}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.95):
    return {**c, 'dist': r3(c['dist'] * k)}


def orbit(c, d=8):
    return {**c, 'yaw': r3(c.get('yaw', 0) + d)}


def hold(c, t0, t1, k=0.96):
    return [key(t0, c), key(t1, push(c, k), 'linear')]


def drift(c, t0, t1, d=6, k=0.95):
    """slow orbit + push-in for held / slow-motion shots (no static frames for freezedetect)"""
    return [key(t0, c), key(t1, push(orbit(c, d), k), 'linear')]


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.2: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.7, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 90, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
lane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': (E(*b) if isinstance(b, tuple) else b), 'color': color, 'w': 1.4, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to, ids=('X5',): {'type': 'protect', 'ids': list(ids), 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
trapz = lambda ball, ds, on, fr, to, fade=None: {'type': 'trapZone', 'ball': ball, 'defenders': list(ds), 'on': r3(on), **({'fadeAt': r3(fade)} if fade else {}), 'from': fr, 'to': to}
lanes = lambda src, ls, fr, to: {'type': 'laneDeny', 'src': src, 'lanes': [{'to': a, 'by': b, 'reach': 1.3} for a, b in ls], 'stagger': 0.25, 'from': fr, 'to': to}


def hline(y, fr, to, color=GOLD, w=0.14, op=0.95, x0=-7.5, x1=7.5, draw=0.6):
    """a pressure line across the court at coach y (pressLine overlay, engine x = -sx)"""
    return {'type': 'pressLine', 'a': E(x0, y), 'b': E(x1, y), 'color': color, 'width': w, 'opacity': op, 'draw': draw, 'from': fr, 'to': to}


def zband(y0, y1, fr, to, color=GOLD, op=0.12):
    """a floor band between two coach y values (a wide, low-opacity pressLine)"""
    return {'type': 'pressLine', 'a': E(-7.5, (y0 + y1) / 2), 'b': E(7.5, (y0 + y1) / 2), 'color': color, 'width': abs(y1 - y0), 'opacity': op, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi). A steal by the defence is gold (the goal), unless the clip is a mistake (red)."""
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            c = color
            if str(e['to']).startswith('X') and color != RED:
                c = GOLD
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, c))
    return out

links = lambda fr, to: {'type': 'zoneLinks', 'chains': [['X2', 'X3', 'X4']], 'links2': [['X1', 'X3'], ['X3', 'X5']], 'color': WHITE,
                        'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': False, 'hullOpacity': 0.07, 'from': fr, 'to': to}


def resp(fr, to, ats):
    """the five jobs of the press (respMap, every zone follows its player); ats = global pop-in time per zone"""
    z = [{'id': 'X1', 'player': 'X1', 'follow': True, 'w': 3.0, 'h': 2.0, 'label': 'FRONT · TURNS THE BALL', 'labelOffset': [0, 1.35]},
         {'id': 'X2', 'player': 'X2', 'follow': True, 'w': 2.8, 'h': 2.4, 'label': 'WING · TRAPS', 'labelOffset': [0, 1.45]},
         {'id': 'X4', 'player': 'X4', 'follow': True, 'w': 2.8, 'h': 2.4, 'label': 'WING · TRAPS', 'labelOffset': [0, 1.45]},
         {'id': 'X3', 'player': 'X3', 'follow': True, 'w': 2.8, 'h': 2.0, 'label': 'MIDDLE · THE CENTER', 'labelOffset': [0, 1.3]},
         {'id': 'X5', 'player': 'X5', 'follow': True, 'w': 3.4, 'h': 3.0, 'label': 'SAFETY · BASKET + LONG PASS', 'labelOffset': [0, 1.7]}]
    for zz, a in zip(z, ats):
        zz['at'] = r3(max(0.0, a - fr))
    # GEV3 remake (25 Dec): the long floor labels overlapped each other and the bodies once the press rotates (0:52-0:57);
    # the job is already in the caption, so the floor only names the spot, placed away from the crowd (X1 toward the ball
    # side along the court, X3 above, the rest below)
    short = {'X1': 'FRONT', 'X2': 'WING', 'X4': 'WING', 'X3': 'MIDDLE', 'X5': 'SAFETY'}
    for zz in z:
        zz['label'] = short[zz['id']]
        zz['labelOffset'] = [0.0, 2.0] if zz['id'] == 'X1' else [r3((1 if zz['id'] == 'X3' else -1) * (zz['w'] / 2 + 0.45)), 0.0]
        zz['labelSize'] = 0.7
    return {'type': 'respMap', 'zones': z, 'yaw': 90, 'from': fr, 'to': to}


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

    END = r3(Ee(57) + 3.6)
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

        def conv(objs):
            out = []
            for o in objs:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                o['from'] = loc(max(t0, o['from']) if o.get('from') is not None else t0)
                o['to'] = loc(min(t1, o['to']) if o.get('to') is not None else t1)
                if o['to'] > o['from']:
                    out.append(o)
            return out
        cams = cams or [key(t0, C_PRESS), key(t1, C_PRESS)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams],
                      'ov3': conv((markers(t0, t1) if mk else []) + list(ov)), 'screen': conv(scr), 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))


    mt, mb, mr, ml, mk_ = M['trap'], M['behind'], M['reverse'], M['longpick'], M['broken']
    TR = ['X1', 'X4']                     # the first trap (right sideline, before half court): front defender + ball-side wing
    CL = lambda fr, to, color=RED: hline(14.0, fr, to, color, 0.2, 0.9)          # the centre line

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t1 = cut['ch1']
    g0 = S(0)
    clip('00-intro', 0.0, g0 - 0.1, 'align', [(0.0, 0.0), (g0 - 0.1, 0.9)], drift(C_INTRO, 0.0, g0 - 0.1, 6, 0.97), [links(0.3, g0 - 0.1)], maxv=0.5)
    gl, gth = W(0, 'Let'), W(0, 'Then')
    clip('00-press', g0 - 0.1, t1, 'trap', [(g0 - 0.1, 0.5), (gl, mt['inbound'] - 0.1), (gth, mt['steer'] + 1.4), (t1, mt['p_lob_c'] + 0.3)],
         [key(g0 - 0.1, C_PRESS_IN), key(gl + 0.7, C_PRESS_IN), key(gth, C_TRAPW), key(t1, push(C_TRAPW, 0.95), 'linear')],   # V2 SYS-9: hold until the inbound is caught
         [trapz('O1', TR, mt['trap'], gth, t1, fade=mt['lob'] + 0.2)] + passes('trap', 0, 99, g0, t1),
         [pin('O1', 'INBOUND ALLOWED', gl + 0.3, gth - 0.1, 'white'), pin('X3', 'PICKED OFF', W(0, 'away') + 0.2, t1, 'gold')], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 1-3-1', 'THREE-QUARTER PRESS'],
         sub='Let them inbound. Then take the court away.', code='E2AL-045')
    item('caption', gl, t1 + 0.2, text='LET THEM INBOUND · THEN TAKE THE COURT AWAY')

    # =========================================================================================== CH1 UNDERSTANDING
    t0 = cut['ch1']
    chapter(1, t0, 'Full · three-quarter · half')
    t1 = nxt(3)
    gf, gh, gq, ga = W(2, 'Full-court'), W(2, 'Half-court'), W(2, 'Three-quarter'), W(2, 'attacks')
    clip('01-levels', t0, t1, 'align', [(t0, 0.0), (gq, 0.6), (t1, mt['inbound'] + 0.3)], drift(C_FULL, t0, t1, 6, 0.95),
         [hline(26.6, gf, t1, WHITE, 0.24, 0.9), ftext('FULL', 5.6, 25.6, gf, t1, 1.0),
          hline(14.0, gh, t1, RED, 0.24, 0.9), ftext('HALF', 5.6, 13.0, gh, t1, 1.0, RED),
          hline(21.3, gq, t1, GOLD, 0.28, 0.95), ftext('3/4', 5.6, 20.3, gq, t1, 1.0, GOLD),
          zband(14.0, 21.3, ga, t1, GOLD, 0.14)], maxv=0.3)
    item('caption', gf, gh - 0.1, text='FULL COURT · FROM THE INBOUND', tone='white')
    item('caption', gh, gq - 0.1, text='HALF COURT: WAITS AT MIDCOURT', tone='white')
    item('caption', gq, t1 + 0.1, text='THREE-QUARTER · PICKS UP AT THE FREE-THROW LINE · ATTACKS BEFORE HALF COURT')
    t0, t1 = t1, nxt(4)
    gn2 = W(3, 'Not', 1)
    clip('01-not-zone', t0, gn2 - 0.1, 'broken', [(t0, mk_['zone'] - 0.5), (gn2 - 0.1, mk_['contested'] - 0.2)], drift(C_FRONT, t0, gn2 - 0.1, 6, 0.95),
         [links(t0 + 0.2, gn2 - 0.1)], maxv=0.8)
    item('caption', t0 + 0.1, gn2 - 0.1, text='NOT THE ZONE', sub='The 1-3-1 Zone Defense', tone='white')
    clip('01-not-trap', gn2 - 0.1, t1, 'align', [(gn2 - 0.1, 0.2), (t1, 0.9)], drift(C_FULL, gn2 - 0.1, t1, -6, 0.95),
         [CL(gn2, t1), zband(0.0, 14.0, gn2 + 0.3, t1, WHITE, 0.1), ftext('CENTER LINE', 5.4, 13.0, gn2, t1, 0.9, RED)], maxv=0.3)
    item('caption', gn2, t1 + 0.1, text='NOT THE TRAP', sub='The 1-3-1 Half-Court Trap', tone='white')
    t0, t1 = t1, chcut(2)
    gi = W(4, 'inbound')
    clip('01-allow', t0, t1, 'align', [(t0, 0.6), (gi, 1.8), (W(4, 'gives'), DUR['align'] - 1.8), (t1, DUR['align'])], drift(C_PICK, t0, t1, 5, 0.96),
         passes('align', 0, 99, t0, t1) + [ring('O1', gi - 0.1, t1, WHITE, 1.0)],
         [pin('X1', 'NO DENIAL', gi, W(4, 'gives') - 0.1, 'gold'), pin('X3', 'ORGANIZED', W(4, 'organized') - 0.3, t1, 'gold')], maxv=0.7)
    item('caption', S(4), t1 + 0.1, text='WE ALLOW THE INBOUND · TIME TO GET ORGANIZED')

    # =========================================================================================== CH2 ALIGNMENT
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'One · three · one')
    t1 = nxt(7)
    g1, g3, gs = W(6, 'One'), W(6, 'Three'), W(6, 'safety')
    clip('02-align', t0, t1, 'align', [(t0, 0.0), (t1, 1.4)], drift(C_PRESS, t0, t1, 7, 0.95),
         [hline(PU, g1, t1, GOLD, 0.22, 0.9), CL(g3, t1), band(['X2', 'X3', 'X4'], g3, t1, GOLD, 0.2), protect(gs, t1)],
         [pin('X1', 'FRONT', g1, t1, 'gold'), pin('X3', 'THREE ACROSS', g3 + 0.2, t1, 'gold'), pin('X5', 'SAFETY', gs, t1, 'gold')], maxv=0.25)
    item('caption', g1, t1 + 0.1, text='1 FRONT · 3 ACROSS BEFORE HALF COURT · 1 SAFETY')
    t0, t1 = t1, nxt(9)
    ats = [S(7), W(7, 'wings'), W(7, 'wings') + 0.15, W(7, 'middle'), S(8)]
    clip('02-jobs', t0, t1, 'trap', [(t0, 1.4), (t1, mt['trigger'] - 0.2)], drift(C_PRESS, t0, t1, -7, 0.95), [resp(t0, t1, ats)], maxv=0.5)
    item('caption', S(7), W(7, 'wings') - 0.1, text='FRONT: TURNS THE BALL')
    item('caption', W(7, 'wings'), W(7, 'middle') - 0.1, text='WINGS: WAIT ON THE SIDELINES · TRAP')
    item('caption', W(7, 'middle'), S(8) - 0.1, text='MIDDLE: OWNS THE CENTER')
    item('caption', S(8), t1 + 0.1, text='SAFETY: THE BASKET + EVERY LONG PASS')
    t0, t1 = t1, chcut(3)
    clip('02-philosophy', t0, t1, 'trap', [(t0, mt['trap'] - 0.9), (W(9, 'trap'), mt['trap'] + 0.1), (t1, mt['lob'] - 0.15)], hold(C_TRAPW_P, t0, t1),
         [trapz('O1', TR, mt['trap'], W(9, 'trap'), t1), protect(W(9, 'protect'), t1)], maxv=0.6)
    item('point', S(9) + 0.3, t1 + 0.2, heading='One philosophy', items=[
        {'text': 'Show the sideline', 'at': r3(W(9, 'show') - 0.05)}, {'text': 'Take the middle', 'at': r3(W(9, 'take') - 0.05)},
        {'text': 'Trap before half court', 'at': r3(W(9, 'trap') - 0.05)}, {'text': 'Protect the basket first', 'at': r3(W(9, 'protect') - 0.05)}])

    # =========================================================================================== CH3 INFLUENCING THE BALL
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Turn it up the sideline')
    t1 = nxt(12)
    gin = W(11, 'inside')
    clip('03-meet', t0, t1, 'trap', [(t0, mt['inbound'] - 0.3), (gin, mt['pickup'] + 0.05), (t1, mt['steer'] + 0.2)], drift(C_PICK, t0, t1, 5, 0.96),
         passes('trap', 0, 2, t0, t1) + [ring('X1', S(11), t1, GOLD, 1.0, True), cov('X1', 'O1', gin, t1, GOLD)],
         [pin('X1', 'INSIDE SHOULDER', gin, W(11, 'length') - 0.2, 'gold'), pin('X1', 'ARM’S LENGTH', W(11, 'length') - 0.1, t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(13)
    gtk, gtu = W(12, 'takes'), W(12, 'turns')
    clip('03-turn', t0, t1, 'trap', [(t0, mt['steer'] - 0.1), (gtu, mt['steer'] + 0.6), (t1, mt['steer'] + 2.0)], drift(C_BACK, t0, t1, 6, 0.95),
         [route('O1', mt['steer'], mt['trigger'], gtu, t1, WHITE, True), ring('X1', t0, t1, GOLD, 1.0)],
         [pin('X1', 'NO REACH', S(12), gtk - 0.1, 'white'), pin('X1', 'MIDDLE CLOSED', gtk, t1, 'gold'), pin('O1', 'UP THE SIDELINE', gtu, t1, 'white')], maxv=0.8)
    item('caption', gtk, t1 + 0.1, text='TAKE THE MIDDLE · TURN HIM UP THE SIDELINE')
    t0, t1 = t1, nxt(14)
    clip('03-control', t0, t1, 'trap', [(t0, mt['steer'] + 1.4), (t1, mt['trigger'] - 0.9)], drift(C_TRAPW, t0, t1, -6, 0.95),
         [cov('X1', 'O1', t0 + 0.2, t1, GOLD), ring('X1', t0, t1, GOLD, 1.0)], maxv=0.6)
    item('caption', S(13), t1 + 0.1, text='CONTROLLED PRESSURE · FAST ENOUGH TO PUSH · SLOW ENOUGH TO STAY IN FRONT')
    t0, t1 = t1, chcut(4)
    clip('03-ahead', t0, t1, 'trap', [(t0, mt['trigger'] - 0.9), (t1, mt['trigger'] - 0.05)], drift(C_TRAPW, t0, t1, 6, 0.95),
         [CL(S(14), t1, WHITE), ring('X4', S(14), t1, GOLD, 1.0, True), ring('X3', W(14, 'middle'), t1, WHITE, 1.0)],
         [pin('X4', 'WAITS AHEAD · NEAR HALF COURT', S(14) + 0.2, t1, 'gold'), pin('X3', 'SLIDES TO THE BALL SIDE', W(14, 'middle'), t1, 'white')], maxv=0.4)

    # =========================================================================================== CH4 THE FIRST TRAP
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Trigger · angles · the lines')
    t1 = nxt(17)
    gnow = W(16, 'Now')
    clip('04-trigger', t0, t1, 'trap', [(t0, mt['trigger'] - 1.4), (gnow, mt['trigger']), (t1, mt['trigger'] + 0.35)], drift(C_TRAP, t0, t1, 5, 0.96),
         [CL(S(16), t1), ring('O1', W(16, 'dribbler') - 0.2, gnow, RED, 1.0), ring('X4', gnow, t1, GOLD, 1.0, True)],
         [pin('O1', 'TRIGGER', W(16, 'dribbler'), gnow - 0.1, 'red'), pin('X4', 'NOW THE WING COMES', gnow, t1, 'gold')], maxv=0.5)
    item('caption', W(16, 'dribbler') - 0.1, gnow - 0.1, text='ON THE SIDELINE · HEAD DOWN · NEAR THE CENTER LINE', sub='The trigger')
    t0, t1 = t1, nxt(18)
    gfr, gk = W(17, 'front', 1), W(17, 'Knee')
    clip('04-angles', t0, t1, 'trap', [(t0, mt['trigger'] + 0.35), (gk, mt['trap'] + 0.05), (t1, mt['trap'] + 0.3)], drift(C_TRAP, t0, t1, -5, 0.95),
         [route('X4', mt['trigger'], mt['trap'], t0, gk, GOLD), route('X1', mt['trigger'], mt['trap'], gfr, gk, GOLD), trapz('O1', TR, mt['trap'], gk - 0.3, t1)],
         [pin('X4', 'FROM THE FRONT', S(17), gfr - 0.1, 'gold'), pin('X1', 'FROM BEHIND · SEALS THE MIDDLE', gfr, gk - 0.1, 'gold')], maxv=0.5)
    item('caption', S(17), gfr - 0.1, text='LOW AND UNDER CONTROL')
    item('caption', gk, t1 + 0.1, text='KNEE TO KNEE · NO GAP')
    t0, t1 = t1, nxt(19)
    clip('04-legal', t0, t1, 'trap', [(t0, mt['trap'] + 0.3), (t1, mt['trap'] + 0.8)], drift(C_TRAP, t0, t1, 6, 0.94),
         [trapz('O1', TR, mt['trap'], t0, t1)], [pin('X4', 'HANDS UP', S(18), t1, 'gold')], maxv=0.3)
    item('caption', S(18), W(18, 'Reaching') - 0.1, text='HANDS VERTICAL · OWN YOUR CYLINDER', sub='FIBA Art. 33')
    item('caption', W(18, 'Reaching'), t1 + 0.1, text='REACHING OR PUSHING = FOUL', tone='red')
    t0, t1 = t1, nxt(20)
    gfv, gsl = W(19, 'five'), W(19, 'sideline')
    clip('04-clock', t0, t1, 'trap', [(t0, mt['trap'] + 0.8), (t1, mt['trap'] + 1.25)], drift(C_TRAPW, t0, t1, -6, 0.95),
         [trapz('O1', TR, mt['trap'], t0, t1), CL(S(19), t1), ftext('CENTER LINE', -1.6, 13.0, gsl, t1, 0.75, RED),
          {'type': 'pressLine', 'a': E(7.45, 10.5), 'b': E(7.45, 21.0), 'color': RED, 'width': 0.12, 'opacity': 0.9, 'draw': 0.6, 'from': gsl, 'to': t1}], [], maxv=0.3)
    item('caption', S(19), gfv - 0.1, text='8 SECONDS TO THE FRONTCOURT', sub='FIBA Art. 28')
    item('caption', gfv, gsl - 0.1, text='CLOSELY GUARDED, HOLDING: 5 SECONDS', sub='FIBA Art. 27')
    item('caption', gsl, t1 + 0.1, text='SIDELINE + CENTER LINE TRAP WITH US')
    t0, t1 = t1, chcut(5)
    clip('04-talk', t0, t1, 'trap', [(t0, mt['trap'] + 1.25), (t1, mt['lob'] - 0.12)], drift(C_TALK, t0, t1, -7, 0.95),
         [trapz('O1', TR, mt['trap'], t0, t1)],
         [pin('X4', 'TRAP!', W(20, 'wing'), t1, 'red'), pin('X3', 'MIDDLE!', W(20, 'others'), t1, 'white'), pin('X5', 'LINE!', W(20, 'others') + 0.3, t1, 'white'),
          pin('X2', 'BASKET!', W(20, 'jobs') - 0.2, t1, 'white')], maxv=0.5)
    item('caption', S(20), t1 + 0.1, text='TALK · THE WING CALLS IT · THE OTHERS ANSWER WITH THEIR JOBS')

    # =========================================================================================== CH5 ROTATIONS BEHIND THE TRAP
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Two trap · three guard')
    t1 = nxt(23)
    clip('05-numbers', t0, t1, 'behind', [(t0, mb['trap'] - 0.9), (W(22, 'Three'), mb['trap'] + 0.05), (t1, mb['flash'] - 0.05)], drift(C_TRAPW, t0, t1, 6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), band(['X3', 'X5', 'X2'], W(22, 'Three'), t1, GOLD, 0.2)],
         [pin('X4', 'TWO TRAP', W(22, 'Two'), t1, 'red'), pin('X3', 'THREE GUARD THE CLOSEST PASSES', W(22, 'Three'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(24)
    gsf = W(23, 'safety')
    clip('05-middle-line', t0, t1, 'behind', [(t0, mb['flash'] - 0.1), (gsf, mb['line'] + 0.1), (t1, mb['diagonal'] - 0.05)], drift(C_TRAPW, t0, t1, -6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), lanes('O1', [('O3', 'X3')], S(23), t1), lanes('O1', [('O5', 'X5')], gsf, t1)],
         [pin('X3', 'TAKES THE CENTER', S(23) + 0.3, t1, 'gold'), pin('X5', 'UP THE LINE', gsf, t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(25)
    clip('05-diagonal', t0, t1, 'behind', [(t0, mb['diagonal'] - 0.1), (t1, mb['diagonal'] + 1.3)], drift(C_TRAPW, t0, t1, 6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), protect(S(24), t1, ('X2',)), lanes('O1', [('O2', 'X2')], W(24, 'diagonal') - 0.2, t1)],
         [pin('X2', 'DROPS TO THE BASKET', S(24) + 0.3, W(24, 'diagonal') - 0.1, 'gold'), pin('X2', 'READS THE DIAGONAL', W(24, 'diagonal'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, chcut(6)
    clip('05-back', t0, t1, 'behind', [(t0, mb['p_back'] - 0.7), (t1, DUR['behind'] - 0.1)], drift(C_PRESS, t0, t1, -6, 0.95),
         passes('behind', mb['p_back'] - 0.1, 99, t0, t1) + [trapz('O1', TR, mb['trap'], t0, t1, fade=mb['p_back'] + 0.2), protect(W(25, 'basket') - 0.2, t1)],
         [pin('O4', 'FREE', S(25) + 0.6, t1, 'white'), pin('X3', 'NEVER THE MIDDLE', W(25, 'never') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', W(25, 'never') - 0.1, t1 + 0.1, text='WE GIVE THE PASS BACK · NEVER THE MIDDLE · NEVER THE BASKET')

    # =========================================================================================== CH6 BALL REVERSAL
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Same shape · other side')
    t1 = nxt(28)
    clip('06-back-across', t0, t1, 'reverse', [(t0, mr['trigger'] - 0.6), (W(27, 'across'), mr['p_across']), (t1, mr['p_across'] + 0.5)], drift(C_REV, t0, t1, 5, 0.96),
         passes('reverse', 0, 99, t0, t1), [pin('X1', 'NOBODY CHASES', W(27, 'Nobody'), t1, 'gold')], maxv=1.0)
    item('caption', S(27), t1 + 0.1, text='BACK · THEN ACROSS · NOBODY CHASES IT')
    t0, t1 = t1, nxt(29)
    gw2, gw1 = W(28, 'other'), W(28, 'first')
    clip('06-shift', t0, t1, 'reverse', [(t0, mr['p_across'] + 0.1), (t1, mr['contain'] + 0.1)], drift(C_REV, t0, t1, -6, 0.95),
         passes('reverse', mr['p_across'] - 0.1, 99, t0, t1) + [prev(['X1', 'X2', 'X4'], mr['p_across'], mr['contain'], S(28), t1)],
         [pin('X1', 'ACROSS · INSIDE THE BALL', S(28), t1, 'gold'), pin('X2', 'STEPS UP', gw2, t1, 'gold'), pin('X4', 'DROPS TO THE MIDDLE', gw1, t1, 'gold')], maxv=0.3)
    t0, t1 = t1, nxt(30)
    clip('06-same', t0, t1, 'reverse', [(t0, mr['contain'] + 0.1), (t1, mr['contain'] + 1.3)], drift(C_REV, t0, t1, 6, 0.95),
         [links(t0 + 0.2, t1), ring('X3', S(29), t1, WHITE, 1.0), ring('X5', S(29) + 0.15, t1, WHITE, 1.0)], maxv=0.4)
    item('caption', S(29), W(29, 'Same') - 0.1, text='MIDDLE + SAFETY SLIDE WITH THE BALL')
    item('caption', W(29, 'Same'), t1 + 0.1, text='SAME SHAPE · OTHER SIDE')
    t0, t1 = t1, chcut(7)
    clip('06-fast', t0, t1, 'reverse', [(t0, mr['p_across'] - 0.4), (t1, mr['eight'] + 0.4)], [key(t0, C_REV), key(t1, push(C_REV, 0.95), 'linear')],
         passes('reverse', mr['p_across'] - 0.5, 99, t0, t1), [pin('X1', 'CONTAIN · NO TRAP', W(30, 'contain'), t1, 'gold')], maxv=1.0)
    item('caption', S(30), W(30, 'Shift') - 0.1, text='FAST REVERSAL: CONTAIN · NO TRAP')
    item('caption', W(30, 'Shift'), t1 + 0.1, text='SHIFT WHILE THE BALL IS IN THE AIR')

    # =========================================================================================== CH7 LONG PASSES
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'The last line')
    t1 = nxt(33)
    clip('07-last', t0, t1, 'longpick', [(t0, ml['inbound']), (t1, ml['lob'] - 0.25)],
         [key(t0, C_PRESS_IN), key(r3(t0 + 1.6), C_PRESS_IN)] + drift(C_DEEP, r3(t0 + 3.0), t1, 6, 0.95),   # V2 SYS-9: inbounder in frame first
         [ring('X5', S(32), t1, GOLD, 1.0, True), cov('X5', 'O5', W(32, 'deeper') - 0.2, t1, GOLD), protect(W(32, 'between'), t1)],
         [pin('X5', 'THE LAST LINE', S(32) + 0.3, t1, 'gold')], maxv=0.8)
    item('caption', W(32, 'deeper') - 0.1, t1 + 0.1, text='DEEPER THAN THE DEEPEST ATTACKER · BETWEEN BALL AND BASKET')
    t0, t1 = t1, nxt(34)
    gtk = W(33, 'takes')
    clip('07-pick', t0, t1, 'longpick', [(t0, ml['lob'] - 0.6), (W(33, 'lob'), ml['lob'] + 0.1), (gtk, ml['p_long_c']), (t1, ml['run'] + 0.6)], drift(C_DEEP, t0, t1, -6, 0.95),
         passes('longpick', 0, 99, t0, t1), [pin('X5', 'READS THE EYES', S(33), gtk - 0.1, 'gold'), pin('X5', 'PICKED OFF', gtk, t1, 'gold')], maxv=0.8)
    t0, t1 = t1, nxt(35)
    clip('07-delay', t0, t1, 'broken', [(t0, mk_['p_line'] - 0.3), (W(34, 'delays'), mk_['delay'] + 0.2), (t1, mk_['delay'] + 1.4)], drift(C_DEEP, t0, t1, 6, 0.95),
         passes('broken', mk_['p_line'] - 0.1, mk_['p_line'] + 0.1, t0, t1),
         [pin('X5', 'STOPS IT IN FRONT', W(34, 'stops') - 0.1, W(34, 'Help') - 0.1, 'gold'), pin('X1', 'SPRINT BACK', W(34, 'Help'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, chcut(8)
    ms_ = M['m_safety']
    clip('07-high', t0, t1, 'm_safety', [(t0, ms_['p_long'] - 0.9), (W(35, 'One'), ms_['p_long'] + 0.1), (t1, ms_['layup_in'] + 0.3)], [key(t0, C_DEEP), key(t1, push(C_DEEP, 0.95), 'linear')],
         passes('m_safety', 0, 99, t0, t1, RED) + [ring('X5', t0 + 0.2, t1, RED, 1.05)], [pin('O5', 'LAYUP', W(35, 'layup') - 0.2, t1, 'red')], maxv=1.12)
    item('caption', S(35), t1 + 0.1, text='SAFETY TOO HIGH · ONE PASS OVER HIS HEAD · LAYUP', tone='red')

    # =========================================================================================== CH8 TRANSITION
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Basket first')
    t1 = nxt(38)
    clip('08-over', t0, t1, 'broken', [(t0, mk_['p_line'] - 0.5), (t1, mk_['delay'] + 0.6)], drift(C_DEEP, t0, t1, 5, 0.95),
         passes('broken', mk_['p_line'] - 0.1, mk_['p_line'] + 0.1, t0, t1) + [CL(S(37), t1, WHITE)], [pin('O5', 'UNDER CONTROL', S(37) + 0.6, t1, 'white')], maxv=0.9)
    item('caption', W(37, 'press'), t1 + 0.1, text='PRESS OVER')
    t0, t1 = t1, nxt(39)
    clip('08-call', t0, t1, 'broken', [(t0, mk_['delay'] + 0.6), (t1, mk_['p_top'] - 0.1)], drift(C_FRONT, t0, t1, -6, 0.95),
         [protect(W(38, 'Basket'), t1)],
         [pin('X4', 'BACK!', S(38), W(38, 'Basket') - 0.1, 'white'), pin('X5', 'BASKET FIRST', W(38, 'Basket'), t1, 'gold'),
          pin('X1', 'BALL', W(38, 'ball'), t1, 'gold'), pin('X2', 'SHOOTERS', W(38, 'shooters'), t1, 'gold')], maxv=0.9)
    item('caption', S(38), t1 + 0.1, text='CALL IT · SPRINT BACK · BASKET, BALL, SHOOTERS')
    t0, t1 = t1, nxt(40)
    clip('08-zone', t0, t1, 'broken', [(t0, mk_['p_top'] - 0.1), (t1, mk_['zone'] + 0.6)], drift(C_FRONT, t0, t1, 6, 0.95),
         passes('broken', mk_['p_top'] - 0.2, mk_['p_top'] + 0.1, t0, t1) + [route(p, mk_['p_top'], mk_['zone'], t0, t1, GOLD) for p in DEF] + [links(W(39, 'safety') - 0.2, t1)],
         [pin('X1', 'TOP', W(39, 'top'), t1, 'gold'), pin('X4', 'WING', W(39, 'wings'), t1, 'gold'), pin('X2', 'WING', W(39, 'wings') + 0.1, t1, 'gold'),
          pin('X3', 'HIGH POST', W(39, 'high'), t1, 'gold'), pin('X5', 'BASELINE', W(39, 'baseline'), t1, 'gold')], maxv=0.5)
    item('caption', S(39), t1 + 0.1, text='THE SAME FIVE SLIDE INTO THE 1-3-1 ZONE', sub='The 1-3-1 Zone Defense')
    t0, t1 = t1, chcut(9)
    clip('08-system', t0, t1, 'broken', [(t0, mk_['zone'] + 0.6), (t1, mk_['contested'] + 0.4)], drift(C_FRONT, t0, t1, -6, 0.95),
         passes('broken', mk_['p_wing'] - 0.1, 99, t0, t1) + [links(t0 + 0.1, t1)], [pin('X4', 'CONTEST', W(40, 'match') - 0.3, t1, 'gold')], maxv=0.9)
    item('caption', S(40), t1 + 0.1, text='OR YOUR HALF-COURT SYSTEM · SAME PRIORITIES · THEN MATCH UP')

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → correct execution')
    mx = lambda k: M[k]
    #  line, fix word (n), bad play, bad event end, bad caption, red rings, good play, good start, fix caption, gold rings, bad cam, good cam
    MI = [(42, ('Get', 0), 'm_early', mx('m_early')['layup_in'] + 0.3, 'PRESSING BEFORE EVERYONE IS ORGANIZED · SAFETY NOT HOME', ['X5'],
           'align', 0.2, 'GET SET FIRST', ['X5', 'X1'], C_FULL, C_PRESS),
          (43, ('The', 3), 'm_middle', mx('m_middle')['shot_in'] + 0.3, 'MIDDLE OPEN · ONE PASS BREAKS THE PRESS', ['O3'],
           'behind', mb['flash'] - 0.4, 'NEVER LEAVE THE MIDDLE', ['X3'], C_PRESS, C_TRAPW),
          (44, ('Trap', 0), 'm_support', mx('m_support')['attack'] + 2.6, 'UNSUPPORTED TRAP · NOBODY COVERS THE SIDELINE PASS', ['O5'],
           'behind', mb['trap'] - 0.5, 'TRAP ONLY WHEN THE THREE BEHIND ARE READY', ['X3', 'X5', 'X2'], C_DEEP, C_TRAPW),
          (45, ('Stay', 0), 'm_safety', mx('m_safety')['layup_in'] + 0.3, 'SAFETY TOO HIGH · THE LONG PASS IS FREE', ['X5'],
           'longpick', ml['lob'] - 1.0, 'STAY DEEPER THAN THE DEEPEST ATTACKER', ['X5'], C_DEEP, C_DEEP),
          (46, ('Shift', 0), 'm_reverse', mx('m_reverse')['crossed'] + 0.5, 'SLOW REACTION TO REVERSAL · WEAK SIDE OPEN', ['O2'],
           'reverse', mr['p_across'] - 0.3, 'SHIFT ON PASSES', ['X1', 'X2', 'X4'], C_REV, C_REV),
          (47, ('Hands', 0), 'm_foul', mx('m_foul')['foul'] + 0.9, 'REACHING FROM BEHIND · FOUL', ['X1'],
           'trap', mt['trap'] - 0.5, 'HANDS UP · FEET FIRST', ['X1', 'X4'], C_TRAP, C_TRAP),
          (48, ('Sprint', 0), 'm_recover', mx('m_recover')['layup_in'] + 0.3, 'PRESS BROKEN · EVERYONE JOGS · LAYUP', ['O1'],
           'broken', mk_['delay'] - 0.3, 'SPRINT BACK · PROTECT THE BASKET', ['X5', 'X1'], C_FULL, C_FRONT)]

    def tzone(k, fr, to):
        """the first trap zone of a mistake / fix clip (fades when the ball leaves the trap)"""
        if 'trap' not in M[k]:
            return []
        ps = [e['t0'] for e in PL[k]['ball'] if e['type'] == 'pass' and e['t0'] > M[k]['trap']]
        fade = ps[0] if ps else None
        return [trapz('O1', TR, M[k]['trap'], fr, to, fade=(fade + 0.2) if fade else None)]
    for i, (k, (cw, cn), bad, ev, txt, rb, good, pg, fix, rg, bc, cm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.6) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, 'align', [(cut['ch9'], 0.0), (a, 0.4)], drift(C_PRESS, cut['ch9'], a, 5, 0.97), maxv=0.3)
        b = nxt(k + 1) if k < 48 else chcut(10)
        gc = r3(W(k, cw, cn) - 0.15)
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, push(bc, 0.96), 'linear')],
             passes(bad, 0, 99, a, gc, RED) + tzone(bad, a, gc) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, cm), key(b, push(cm, 0.96), 'linear')],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + tzone(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · then the replay')
    t1 = nxt(50)
    clip('10-card', t0, t1, 'align', [(t0, 0.0), (t1, 0.8)], drift(C_PRESS, t0, t1, -5, 0.97), [links(t0 + 0.3, t1)], maxv=0.4)
    FOLLOW = {'trap': [(0.0, C_PRESS_IN), (mt['inbound'] + 0.8, C_PRESS_IN), (mt['steer'] + 1.0, C_TRAPW)],   # V2 SYS-9
              'reverse': [(0.0, C_PRESS), (mr['p_back'], C_REV)],
              'broken': [(0.0, C_PRESS), (mk_['p_line'] + 0.2, C_DEEP), (mk_['p_top'], C_FRONT)]}
    SIT = [(50, 'trap', 0.3, mt['run'] + 0.6), (52, 'reverse', 0.3, mr['eight'] + 0.9), (54, 'broken', 1.0, mk_['rim'] + 0.3)]
    for j, (k, pk, p0, p1) in enumerate(SIT):
        st, ge = nxt(k), nxt(k + 1)
        spd = (p1 - p0) / (ge - st)
        if spd > 1.12:
            p0 = p1 - 1.12 * (ge - st)
            spd = 1.12
        g_of = lambda pt: st + (pt - p0) / spd
        cams = [key(max(st, g_of(pt)), c) for pt, c in FOLLOW[pk]] + [key(ge, push(FOLLOW[pk][-1][1], 0.97), 'linear')]
        clip(f'10-live{j + 1}', st, ge, pk, [(st, p0), (ge, p1)], cams, [], [], maxv=1.12)
        item('caption', S(k), Ee(k) + 0.6, text=f'SITUATION {j + 1}', tone='white')
        item('badge', Ee(k) + 0.3, ge, text='GAME SPEED')
        cut[f'live{j + 1}'] = st
    # replay 1: the sideline trap, the lob picked off
    a, b = nxt(51), nxt(52)
    gtu, gtr, glb, gpk = W(51, 'Turned'), W(51, 'trapped'), W(51, 'lob'), W(51, 'picked')
    # the replay is tighter than the play: 1.07-1.1x, labels anchored to PLAY time (pfrom/pto) so they sit on the action
    clip('10-replay1', a, b, 'trap', [(a, mt['steer'] - 0.05), (gtr, mt['trap'] - 0.95), (glb, mt['lob'] - 0.6), (gpk, mt['p_lob_c'] - 0.35),
                                      (b, mt['run'] + 0.85)], [key(a, C_PRESS), key(gtu, C_TRAPW), key(b, push(C_TRAPW, 0.95), 'linear')],
         passes('trap', 0, 99, a, b) + [{**trapz('O1', TR, mt['trap'], None, None, fade=mt['lob'] + 0.2), 'pfrom': mt['trap'] - 0.3}],
         [pin('O1', 'INBOUND ALLOWED', S(51), S(51) + 1.0, 'white'), {**pin('X1', 'TURNS IT', None, None, 'gold'), 'pfrom': mt['steer'] + 1.3, 'pto': mt['trigger']},
          {**pin('X4', 'TRAP', None, None, 'gold'), 'pfrom': mt['trigger'] + 0.1, 'pto': mt['lob'] - 0.2},
          {**pin('X3', 'READS THE LOB', None, None, 'gold'), 'pfrom': mt['lob'] - 0.15, 'pto': mt['p_lob_c'] - 0.05},
          {**pin('X3', 'PICKED OFF', None, None, 'gold'), 'pfrom': mt['p_lob_c']}], maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # replay 2: back, across, contain, 8 seconds
    a, b = nxt(53), nxt(54)
    gac, gsh, gco, gei = W(53, 'across'), W(53, 'shifts'), W(53, 'contain'), W(53, 'Eight')
    clip('10-replay2', a, b, 'reverse', [(a, mr['p_back'] - 0.3), (gac, mr['p_across']), (gsh, mr['p_across'] + 0.3), (gco, mr['contain']), (gei, mr['eight']),
                                         (b, mr['eight'] + 0.9)], [key(a, C_REV), key(b, push(C_REV, 0.95), 'linear')],
         passes('reverse', 0, 99, a, b) + [prev(['X1', 'X2', 'X4'], mr['p_across'], mr['contain'], gsh, gco)],
         [pin('X1', 'SPRINTS ACROSS', gsh, gco - 0.1, 'gold'), pin('X1', 'CONTAIN', gco, gei - 0.1, 'gold'), pin('X2', 'IN FRONT', gco + 0.2, gei - 0.1, 'gold'),
          pin('O2', '8 SECONDS', gei, b, 'red')], maxv=1.0)
    item('caption', gei, b + 0.1, text='8-SECOND VIOLATION')
    item('badge', a, b, text='TACTICAL REPLAY')
    # replay 3: press broken, delay, back into the zone, contested shot
    a, b = nxt(55), nxt(56)
    gbt, gdl, gsp, gzn, gct = W(55, 'beats'), W(55, 'delays'), W(55, 'sprints'), W(55, 'zone'), W(55, 'Contested')
    clip('10-replay3', a, b, 'broken', [(a, mk_['p_line'] - 0.4), (gbt, mk_['p_line_c']), (gdl, mk_['delay'] + 0.1), (gsp, mk_['delay'] + 0.9), (gzn, mk_['zone']),
                                        (gct, mk_['contested']), (b, mk_['rim'] + 0.5)],
         [key(a, C_DEEP), key(gsp, C_FRONT), key(b, push(C_FRONT, 0.95), 'linear')],
         passes('broken', 0, 99, a, b),
         [pin('O5', 'BEATS THE TRAP', gbt, gdl - 0.1, 'white'), pin('X5', 'DELAYS', gdl, gsp - 0.1, 'gold'), pin('X1', 'SPRINTS BACK', gsp, gzn - 0.1, 'gold'),
          pin('X3', 'ZONE SET', gzn, gct - 0.1, 'gold'), pin('X4', 'CONTESTED', gct, b, 'gold')], maxv=1.0)
    item('badge', a, b, text='TACTICAL REPLAY')
    # when to use it / weaknesses
    t0, t1 = nxt(56), nxt(57)
    clip('10-limits', t0, t1, 'trap', [(t0, mt['steer']), (t1, DUR['trap'] - 0.2)], hold(C_PRESS_P, t0, t1),
         [trapz('O1', TR, mt['trap'], t0, t1, fade=mt['lob'] + 0.2)] + passes('trap', 2, 99, t0, t1), maxv=1.0)
    item('point', S(56) + 0.2, t1 + 0.2, heading='Use it · Its weaknesses', items=[
        {'text': 'Change the tempo', 'at': r3(W(56, 'change') - 0.05)}, {'text': 'After a made basket', 'at': r3(W(56, 'after') - 0.05)},
        {'text': 'Against a weak ball handler', 'at': r3(W(56, 'against') - 0.05)},
        {'text': 'Weak: the middle', 'at': r3(W(56, 'middle') - 0.05), 'tone': 'white'},
        {'text': 'Weak: the long pass', 'at': r3(W(56, 'long') - 0.05), 'tone': 'white'},
        {'text': 'Weak: tired legs', 'at': r3(W(56, 'tired') - 0.05), 'tone': 'white'}])
    # summary + outro
    t0 = t1
    cut['summary'] = t0
    cut['outro'] = t1 = r3(W(57, 'E2A') - 0.4)
    clip('10-summary', t0, t1, 'trap', [(t0, mt['steer']), (t1, mt['p_lob_c'] + 0.2)], hold(C_SUM, t0, t1, 0.97),
         [trapz('O1', TR, mt['trap'], t0, t1, fade=mt['lob'] + 0.2)], maxv=1.0)
    item('summary', t0 + 0.2, t1 + 0.3, heading='THE 1-3-1 THREE-QUARTER PRESS · FOUR KEYS', items=[
        {'text': 'SHOW THE SIDELINE', 'at': r3(W(57, 'Show') - 0.1)}, {'text': 'TAKE THE MIDDLE', 'at': r3(W(57, 'Take') - 0.1)},
        {'text': 'TRAP WITH SUPPORT', 'at': r3(W(57, 'Trap') - 0.1)}, {'text': 'PROTECT THE BASKET', 'at': r3(W(57, 'Protect') - 0.1)}])
    clip('10-end', t1, END, 'align', [(t1, DUR['align'] - 0.01), (END, DUR['align'])], [key(t1, C_OUT), key(END, push(C_OUT, 0.96), 'linear')], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    shots.sort(key=lambda s: s['at'])           # the renderer walks the shots in time order (chapter 10 adds live clips first)
    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 1-3-1 THREE-QUARTER PRESS'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2; applied in E2AL-045 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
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

    ep = {'id': 'e2al-045-131-three-quarter-press', 'title': 'E2A LEARN 045 - The 1-3-1 Three-Quarter Court Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'PRESS': C_PRESS, 'TRAP': C_TRAP, 'TRAPW': C_TRAPW, 'REV': C_REV, 'DEEP': C_DEEP, 'FRONT': C_FRONT}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al045.fit.words.json'))
    ap.add_argument('--voice', default='e2al045/voice.wav')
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
