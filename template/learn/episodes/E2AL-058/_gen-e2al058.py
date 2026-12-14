#!/usr/bin/env python3
"""E2A LEARN 058 - The 2-1-2 Three-Quarter Court Press (E2AL-058). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Defence view. ONE specific E2A version of the 2-1-2 3/4 press (learn/lib/press212.py, rules checked by
validate_press212.py): X1 front right, X2 front left, X3 central interceptor, X4 deep right, X5 deep left. Front pair picks
up at the far free-throw line and allows the inbound; X3 guards the lanes between the lines and traps from the FRONT on the
trigger with the ball-side front defender; the weak front defender replaces him in the middle; the deep pair never traps.
Different from E2AL-010 (2-2-1: second-liner traps, one safety) and from a 2-1-2 half-court zone (no traps). Plays:
plays.py (12 plays e2al58-*, all validators green; the mistake plays fail their rule by design) + e2al10-core (2-2-1, read
only) for the comparison in chapter 10.

Cameras: full-court side view (fullcourt.fc_cam, yaw 90): the inbound end (y = 28) is screen-LEFT, the attacked basket
(y = 0) screen-RIGHT. Audio-first: every cut and graphic is anchored to the fitted narration words
(e2al058.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Chapter 9: MISTAKE #N then THE RIGHT WAY,
split on the pause between the error and its fix. Chapter 10: three possessions at game speed (through the pause after
"Situation N"), each followed by a tactical replay under its description line.

  python3 learn/episodes/E2AL-058/_gen-e2al058.py --voice e2al058/mix.final.wav --out /tmp/e2al58/props.json [--meta M.json]
"""

import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
from press212 import PICKUP_LINE212 as PU  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al58-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
PL['cmp221'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'e2al10-core.json')))      # E2AL-010 2-2-1, read only
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx right-positive, y from the attacked baseline) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the pressing structure', 'Front-line responsibilities', 'The central interceptor', 'The two deep defenders',
            'Creating selective traps', 'Responding to ball reversal', 'Defending central progression', 'Transition into half-court defense',
            'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 11, 16, 21, 28, 33, 38, 43, 50]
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
C_BACK = fc_cam((-7.6, 7.6, 12.0, 29.2))                         # backcourt: inbound, pick-up, steer
C_PICK = fc_cam((-1.5, 7.6, 17.5, 29.0), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))   # the catch and the pick-up, close
C_TRAP = fc_cam((0.5, 7.6, 12.0, 21.5), pitch=50, safe=(0.05, 0.05, 0.14, 0.15))    # the sideline trap before half court
C_TRAPW = fc_cam((-3.0, 7.6, 9.0, 22.0), pitch=50)               # the trap + the three behind it
C_REV = fc_cam((-7.6, 7.6, 13.0, 27.4), pitch=50)                # reversal across the backcourt
C_DEEP = fc_cam((-7.6, 7.6, 3.0, 22.0))                          # long passes, the safety
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 17.0))                        # transition into the half-court zone
# V2 (audit C-058-4 / SYS-9): the same shots widened to the ball handler at the far end (O1 near y 25 after the inbound),
# held for the first beat so the ball and O1 do not walk in from the left edge; then the shot moves on to its own framing
C_TRAPW_IN = fc_cam((-5.2, 7.6, 9.0, 26.4), pitch=50)
C_TRAP_IN = fc_cam((-5.2, 7.6, 12.0, 26.4), pitch=50)
C_DEEP_IN = fc_cam((-7.6, 7.6, 3.0, 26.4))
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


def entry(cin, keys, h):
    """V2 SYS-9: open on the widened camera cin, hold it h s, then continue to the shot's own keys"""
    t0 = keys[0]['at']
    return [key(t0, cin), key(t0 + h, cin)] + keys[1:]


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

links = lambda fr, to: {'type': 'zoneLinks', 'chains': [['X2', 'X1'], ['X5', 'X4']], 'links2': [['X1', 'X3'], ['X2', 'X3'], ['X3', 'X4'], ['X3', 'X5']], 'color': WHITE,
                        'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': False, 'hullOpacity': 0.07, 'from': fr, 'to': to}


def resp(fr, to, ats):
    """the five jobs of the press (respMap, every zone follows its player); ats = global pop-in time per zone"""
    z = [{'id': 'X1', 'player': 'X1', 'follow': True, 'w': 2.8, 'h': 2.2, 'label': 'FRONT · CONTAIN', 'labelOffset': [0, 1.35]},
         {'id': 'X2', 'player': 'X2', 'follow': True, 'w': 2.8, 'h': 2.2, 'label': 'FRONT · CONTAIN', 'labelOffset': [0, 1.35]},
         {'id': 'X3', 'player': 'X3', 'follow': True, 'w': 3.0, 'h': 2.4, 'label': 'INTERCEPTOR · THE MIDDLE', 'labelOffset': [0, 1.45]},
         {'id': 'X4', 'player': 'X4', 'follow': True, 'w': 3.0, 'h': 2.8, 'label': 'DEEP · BASKET', 'labelOffset': [0, 1.6]},
         {'id': 'X5', 'player': 'X5', 'follow': True, 'w': 3.0, 'h': 2.8, 'label': 'DEEP · BASKET', 'labelOffset': [0, 1.6]}]
    for zz, a in zip(z, ats):
        zz['at'] = r3(max(0.0, a - fr))
    for zz in z:
        zz['labelOffset'] = [r3(-(zz['w'] / 2 + 0.45)), 0.0]
        zz['labelSize'] = 0.62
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

    END = r3(Ee(59) + 3.6)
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



    mt, mb, mi, mr, mm = M['trap'], M['behind'], M['intercept'], M['reverse'], M['middle']
    TR = ['X1', 'X3']                     # the selective trap (right sideline, before half court): front right + interceptor
    CL = lambda fr, to, color=RED: hline(14.0, fr, to, color, 0.2, 0.9)          # the centre line
    FRONT, DEEP = lambda fr, to, c=GOLD: band(['X1', 'X2'], fr, to, c, 0.22), lambda fr, to, c=GOLD: band(['X4', 'X5'], fr, to, c, 0.22)

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t1 = cut['ch1']
    g0 = S(0)
    clip('00-intro', 0.0, g0 - 0.1, 'align', [(0.0, 0.0), (g0 - 0.1, 0.9)], drift(C_INTRO, 0.0, g0 - 0.1, 6, 0.97), [links(0.3, g0 - 0.1)], maxv=0.5)
    gf, gm, gh = W(0, 'Two', 0), W(0, 'One'), W(0, 'Two', 1)
    clip('00-press', g0 - 0.1, t1, 'trap', [(g0 - 0.1, 0.5), (gf, mt['inbound'] - 0.1), (gh, mt['steer'] + 1.4), (t1, mt['trap'] + 0.6)],
         [key(g0 - 0.1, C_PRESS), key(gh, C_TRAPW), key(t1, push(C_TRAPW, 0.95), 'linear')],
         [FRONT(gf, gm), ring('X3', gm, t1, GOLD, 1.0, True), DEEP(gh, t1), protect(gh, t1, ('X4', 'X5'))] + passes('trap', 0, 2, g0, t1),
         [pin('X1', 'TWO IN FRONT', gf + 0.1, gm - 0.1, 'gold'), pin('X3', 'ONE IN THE MIDDLE', gm, gh - 0.1, 'gold'), pin('X5', 'TWO AT HOME', gh, t1, 'gold')], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 2-1-2', 'THREE-QUARTER PRESS'],
         sub='Two in front. One in the middle. Two at home.', code='E2AL-058')
    item('caption', gf, t1 + 0.2, text='TWO IN FRONT · ONE IN THE MIDDLE · TWO AT HOME')

    # =========================================================================================== CH1 THE STRUCTURE
    t0 = cut['ch1']
    chapter(1, t0, 'Two · one · two')
    t1 = nxt(3)
    g2, g1, gd = W(2, 'Two', 0), W(2, 'One'), W(2, 'Two', 1)
    clip('01-shape', t0, t1, 'align', [(t0, 0.0), (t1, 1.3)], drift(C_PRESS, t0, t1, 7, 0.95),
         [hline(PU, g2, t1, GOLD, 0.22, 0.9), FRONT(g2, t1), ring('X3', g1, t1, GOLD, 1.0, True), DEEP(gd, t1), protect(gd, t1, ('X4', 'X5')),
          ftext('3/4 PICK-UP', 5.6, PU + 1.0, g2, t1, 0.85, GOLD)],
         [pin('X1', 'FRONT LINE', g2 + 0.2, t1, 'gold'), pin('X3', 'CENTRAL INTERCEPTOR', g1, t1, 'gold'), pin('X4', 'DEEP PAIR', gd, t1, 'gold')], maxv=0.3)
    item('caption', g2, t1 + 0.1, text='2 FRONT · 1 CENTRAL INTERCEPTOR · 2 DEEP')
    t0, t1 = t1, nxt(4)
    clip('01-goals', t0, t1, 'trap', [(t0, 0.2), (W(3, 'inbound'), mt['inbound'] + 0.2), (W(3, 'trap'), mt['trigger'] - 0.2), (t1, mt['trap'] + 0.5)],
         hold(C_PRESS_P, t0, t1), passes('trap', 0, 2, t0, t1) + [trapz('O1', TR, mt['trap'], W(3, 'trap'), t1)], maxv=1.0)
    item('point', S(3) + 0.2, t1 + 0.2, heading='Controlled pressure', items=[
        {'text': 'Allow the inbound', 'at': r3(W(3, 'allow') - 0.05)}, {'text': 'Never chase', 'at': r3(W(3, 'never') - 0.05)},
        {'text': 'Take the middle away', 'at': r3(W(3, 'take') - 0.05)}, {'text': 'Trap only on the trigger', 'at': r3(W(3, 'trap') - 0.05)}])
    t0, t1 = t1, nxt(5)
    gn2 = W(4, 'Not', 1)
    clip('01-not-221', t0, gn2 - 0.1, 'cmp221', [(t0, 3.4), (gn2 - 0.1, 4.6)], drift(C_PRESS, t0, gn2 - 0.1, 6, 0.95),
         [ring('X5', t0 + 0.2, gn2 - 0.1, WHITE, 1.05), protect(t0 + 0.3, gn2 - 0.1, ('X5',))], [pin('X5', 'ONE SAFETY', W(4, 'safety') - 0.4, gn2 - 0.1, 'white')], maxv=0.6)
    item('caption', t0 + 0.1, gn2 - 0.1, text='NOT THE 2-2-1 PRESS · IT KEEPS ONE SAFETY', sub='The 2-2-1 Full-Court Press', tone='white')
    clip('01-not-zone', gn2 - 0.1, t1, 'reverse', [(gn2 - 0.1, mr['zone'] - 0.6), (t1, DUR['reverse'])], drift(C_FRONT, gn2 - 0.1, t1, -6, 0.95),
         [links(gn2, t1), CL(gn2, t1, WHITE)], maxv=0.5)
    item('caption', gn2, t1 + 0.1, text='NOT THE 2-1-2 ZONE · IT WAITS IN THE HALF COURT', tone='white')
    t0, t1 = t1, chcut(2)
    clip('01-version', t0, t1, 'align', [(t0, 0.3), (t1, 1.6)], drift(C_FULL, t0, t1, 6, 0.95), [links(t0 + 0.2, t1)], maxv=0.3)
    item('caption', S(5), t1 + 0.1, text='ONE E2A VERSION · NOT A UNIVERSAL STANDARD', sub='All five play the same rules')

    # =========================================================================================== CH2 FRONT LINE
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Contain · influence · protect')
    t1 = nxt(8)
    clip('02-pair', t0, t1, 'align', [(t0, 0.2), (t1, 1.2)], drift(C_BACK, t0, t1, 6, 0.95),
         [FRONT(S(7), t1), cov('X1', 'X2', W(7, 'close') - 0.1, t1, GOLD), ring('O1', S(7), t1, WHITE, 1.0), ring('O2', S(7), t1, WHITE, 1.0)],
         [pin('X1', 'INSIDE THE RECEIVERS', S(7) + 0.3, W(7, 'close') - 0.1, 'gold'), pin('X2', 'NO GAP', W(7, 'nobody'), t1, 'gold')], maxv=0.3)
    item('caption', W(7, 'close') - 0.1, t1 + 0.1, text='CLOSE ENOUGH THAT NOBODY DRIBBLES BETWEEN THEM')
    t0, t1 = t1, nxt(9)
    gin, gtu = W(8, 'inside'), W(8, 'turns')
    clip('02-meet', t0, t1, 'trap', [(t0, mt['inbound'] - 0.3), (gin, mt['pickup'] + 0.05), (gtu, mt['steer'] + 0.3), (t1, mt['steer'] + 1.6)], drift(C_PICK, t0, t1, 5, 0.96),
         passes('trap', 0, 2, t0, t1) + [ring('X1', S(8), t1, GOLD, 1.0, True), cov('X1', 'O1', gin, t1, GOLD), route('O1', mt['steer'], mt['trigger'], gtu, t1, WHITE, True)],
         [pin('X1', 'INSIDE SHOULDER', gin, W(8, 'length') - 0.1, 'gold'), pin('X1', 'ARM’S LENGTH · NO REACH', W(8, 'length'), gtu - 0.1, 'gold'),
          pin('O1', 'TO THE SIDELINE', gtu, t1, 'white')], maxv=0.7)
    t0, t1 = t1, nxt(10)
    clip('02-sink', t0, t1, 'trap', [(t0, mt['steer'] + 0.6), (t1, mt['trigger'] - 0.3)], entry(C_TRAPW_IN, drift(C_TRAPW, t0, t1, -6, 0.95), 1.1),
         [ring('X2', S(9), t1, GOLD, 1.0, True), space(1.6, 19.4, W(9, 'closes'), t1, 1.1)], [pin('X2', 'SINKS · CLOSES THE MIDDLE', S(9) + 0.3, t1, 'gold')], maxv=0.6)
    item('caption', W(9, 'closes'), t1 + 0.1, text='THE PARTNER CLOSES THE CENTRAL DRIVING LANE')
    t0, t1 = t1, chcut(3)
    clip('02-talk', t0, t1, 'trap', [(t0, mt['trigger'] - 0.6), (t1, mt['trigger'] - 0.1)], drift(C_TRAPW, t0, t1, 6, 0.96), [],
         [pin('X1', 'BALL!', W(10, 'Ball'), t1, 'gold'), pin('X2', 'HELP!', W(10, 'Help'), t1, 'white'), pin('X3', 'MIDDLE!', W(10, 'Middle'), t1, 'white')], maxv=0.3)
    item('caption', S(10), t1 + 0.1, text='TALK · BALL · HELP · MIDDLE')

    # =========================================================================================== CH3 THE INTERCEPTOR
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Between the lines')
    t1 = nxt(13)
    clip('03-between', t0, t1, 'align', [(t0, 0.4), (t1, 1.6)], drift(C_PRESS, t0, t1, 6, 0.95),
         [zband(14.0, 21.0, S(12), t1, GOLD, 0.12), FRONT(S(12), t1, WHITE), DEEP(S(12), t1, WHITE), ring('X3', S(12), t1, GOLD, 1.05, True)],
         [pin('X3', 'BETWEEN THE LINES', S(12) + 0.3, t1, 'gold')], maxv=0.4)
    item('caption', W(12, 'Every'), t1 + 0.1, text='EVERY FORWARD PASS MUST GET PAST HIM')
    t0, t1 = t1, nxt(14)
    gfl, gju = W(13, 'floats'), W(13, 'jumps')
    clip('03-jump', t0, t1, 'intercept', [(t0, mi['steer'] + 0.3), (gfl, mi['lob']), (gju, mi['p_float_c'] - 0.2), (t1, mi['run'] + 0.6)], entry(C_TRAPW_IN, drift(C_TRAPW, t0, t1, 5, 0.95), 0.9),
         passes('intercept', 2, 99, t0, t1) + [ring('X3', S(13), t1, GOLD, 1.0, True), lane('O1', 'O3', S(13) + 0.2, gfl, WHITE)],
         [pin('X3', 'READS THE EYES', S(13) + 0.2, gju - 0.1, 'gold'), pin('X3', 'INTERCEPTED', W(13, 'it') + 0.1, t1, 'gold')], maxv=0.9)
    t0, t1 = t1, nxt(15)
    clip('03-control', t0, t1, 'middle', [(t0, mm['p_mid'] - 0.4), (W(14, 'stops'), mm['p_mid_c'] + 0.05), (t1, mm['dig'] + 0.7)], entry(C_TRAPW_IN, drift(C_TRAPW, t0, t1, -6, 0.95), 1.2),
         passes('middle', 0, mm['p_mid'] + 0.1, t0, t1) + [ring('X3', t0 + 0.2, t1, GOLD, 1.0)],
         [pin('X3', 'ONLY WHEN SURE', S(14) + 0.3, W(14, 'If') - 0.1, 'gold'), pin('X3', 'STOPS IT IN FRONT', W(14, 'stops'), t1, 'gold')], maxv=0.7)
    item('caption', S(14), W(14, 'If') - 0.1, text='CONTROLLED INTERCEPTIONS · ONLY WHEN HE IS SURE')
    item('caption', W(14, 'If'), t1 + 0.1, text='IF NOT · STOP THE BALL IN FRONT')
    t0, t1 = t1, chcut(4)
    clip('03-recover', t0, t1, 'behind', [(t0, mb['p_back'] - 0.4), (t1, mb['free'] + 1.0)], drift(C_PRESS, t0, t1, 6, 0.95),
         passes('behind', mb['p_back'] - 0.1, 99, t0, t1) + [route('X3', mb['p_back'], mb['free'] + 0.9, t0 + 0.3, t1, GOLD), ring('X3', t0, t1, GOLD, 1.0)],
         [pin('X3', 'BACK TO THE MIDDLE FIRST', W(15, 'recovers'), t1, 'gold')], maxv=0.9)

    # =========================================================================================== CH4 THE DEEP PAIR
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Two at home')
    t1 = nxt(18)
    clip('04-home', t0, t1, 'trap', [(t0, mt['catch']), (t1, mt['steer'] + 1.4)], entry(C_DEEP_IN, drift(C_DEEP, t0, t1, 6, 0.95), 1.8),
         [DEEP(S(17), t1), protect(S(17), t1, ('X4', 'X5')), cov('X5', 'O5', W(17, 'deeper') - 0.2, t1, GOLD)],
         [pin('X4', 'DEEP PAIR', S(17) + 0.3, t1, 'gold')], maxv=0.8)
    item('caption', W(17, 'Always'), t1 + 0.1, text='ALWAYS DEEPER THAN THE DEEPEST ATTACKER')
    t0, t1 = t1, nxt(19)
    gws = W(18, 'Weak')
    clip('04-reads', t0, t1, 'behind', [(t0, mb['trap'] + 0.2), (gws, mb['line'] + 0.4), (t1, mb['diagonal'] + 1.2)], drift(C_DEEP, t0, t1, -6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), lanes('O1', [('O5', 'X4')], S(18), t1), lanes('O1', [('O2', 'X5')], gws, t1)],
         [pin('X4', 'BALL SIDE · UP THE LINE', S(18) + 0.2, t1, 'gold'), pin('X5', 'WEAK SIDE · BASKET + DIAGONAL', gws, t1, 'gold')], maxv=0.8)
    t0, t1 = t1, nxt(20)
    clip('04-never', t0, t1, 'behind', [(t0, mb['line'] - 0.2), (t1, mb['line'] + 1.4)], drift(C_DEEP, t0, t1, 6, 0.95),
         [prev(['X4', 'X5'], mb['line'], mb['line'] + 1.3, W(19, 'If'), t1), protect(W(19, 'other'), t1, ('X5',))],
         [pin('X4', 'STEPS UP', W(19, 'steps'), t1, 'gold'), pin('X5', 'DROPS TO THE RIM', W(19, 'drops'), t1, 'gold')], maxv=0.4)
    item('caption', S(19), t1 + 0.1, text='THEY NEVER BOTH LEAVE · ONE UP, ONE TO THE RIM')
    t0, t1 = t1, chcut(5)
    clip('04-call', t0, t1, 'behind', [(t0, mb['diagonal'] - 0.1), (t1, mb['diagonal'] + 1.0)], drift(C_PRESS, t0, t1, -6, 0.95),
         [ring('O2', t0 + 0.2, t1, WHITE, 1.0), route('O2', mb['diagonal'] - 0.6, mb['diagonal'] + 1.0, t0, t1, WHITE, True)],
         [pin('X5', 'CUTTER!', W(20, 'call'), t1, 'gold')], maxv=0.8)
    item('caption', W(20, 'call'), t1 + 0.1, text='THEY SEE EVERYTHING · CALL THE CUTTERS EARLY')

    # =========================================================================================== CH5 SELECTIVE TRAPS
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Trigger · angles · support')
    t1 = nxt(23)
    gnow = W(22, 'Now')
    clip('05-trigger', t0, t1, 'trap', [(t0, mt['trigger'] - 1.4), (gnow, mt['trigger']), (t1, mt['trigger'] + 0.35)], drift(C_TRAP, t0, t1, 5, 0.96),
         [CL(S(22), t1), ring('O1', W(22, 'sideline') - 0.2, gnow, RED, 1.0), ring('X3', gnow, t1, GOLD, 1.0, True)],
         [pin('O1', 'TRIGGER', W(22, 'sideline'), gnow - 0.1, 'red'), pin('X3', 'NOW THE MIDDLE DEFENDER COMES', gnow, t1, 'gold')], maxv=0.5)
    item('caption', W(22, 'sideline') - 0.1, gnow - 0.1, text='SIDELINE · HEAD DOWN · NEAR THE CENTRE LINE', sub='The trigger')
    t0, t1 = t1, nxt(24)
    gfr, gk = W(23, 'front', 1), W(23, 'Knee')
    clip('05-angles', t0, t1, 'trap', [(t0, mt['trigger'] + 0.35), (gk, mt['trap'] + 0.05), (t1, mt['trap'] + 0.3)], drift(C_TRAP, t0, t1, -5, 0.95),
         [route('X3', mt['trigger'], mt['trap'], t0, gk, GOLD), route('X1', mt['trigger'], mt['trap'], gfr, gk, GOLD), trapz('O1', TR, mt['trap'], gk - 0.3, t1)],
         [pin('X3', 'FROM THE FRONT', S(23), gfr - 0.1, 'gold'), pin('X1', 'FROM BEHIND · SEALS THE MIDDLE', gfr, gk - 0.1, 'gold')], maxv=0.5)
    item('caption', S(23), gfr - 0.1, text='LOW AND UNDER CONTROL')
    item('caption', gk, t1 + 0.1, text='KNEE TO KNEE · NO GAP')
    t0, t1 = t1, nxt(25)
    gsl = W(24, 'sideline')
    clip('05-legal', t0, t1, 'trap', [(t0, mt['trap'] + 0.3), (t1, mt['trap'] + 1.1)], drift(C_TRAPW, t0, t1, 6, 0.94),
         [trapz('O1', TR, mt['trap'], t0, t1), CL(gsl, t1), ftext('CENTRE LINE', 2.0, 13.0, gsl, t1, 0.75, RED),
          {'type': 'pressLine', 'a': E(7.45, 10.5), 'b': E(7.45, 21.0), 'color': RED, 'width': 0.12, 'opacity': 0.9, 'draw': 0.6, 'from': gsl, 'to': t1}],
         [pin('X3', 'HANDS UP', S(24), gsl - 0.1, 'gold')], maxv=0.4)
    item('caption', S(24), W(24, 'Reaching') - 0.1, text='HANDS UP · VERTICAL · EACH DEFENDER OWNS HIS CYLINDER', sub='FIBA Art. 33')
    item('caption', W(24, 'Reaching'), gsl - 0.1, text='REACHING = FOUL', tone='red')
    item('caption', gsl, t1 + 0.1, text='THE SIDELINE, THE CENTRE LINE AND 8 SECONDS TRAP WITH US', sub='FIBA Art. 28')
    t0, t1 = t1, nxt(26)
    clip('05-middle', t0, t1, 'behind', [(t0, mb['trap'] - 0.3), (t1, mb['flash'] + 0.4)], drift(C_TRAPW, t0, t1, -6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), band(['X2', 'X4', 'X5'], S(25) + 0.3, t1, GOLD, 0.2), lanes('O1', [('O3', 'X2')], W(25, 'weak'), t1)],
         [pin('X1', 'TWO TRAP', S(25), W(25, 'weak') - 0.1, 'red'), pin('X2', 'WEAK FRONT · TAKES THE MIDDLE', W(25, 'weak'), t1, 'gold')], maxv=0.6)
    item('caption', S(25), W(25, 'weak') - 0.1, text='TWO TRAP · THREE ADJUST')
    t0, t1 = t1, nxt(27)
    gwk = W(26, 'Weakside')
    clip('05-deep', t0, t1, 'behind', [(t0, mb['flash'] + 0.3), (gwk, mb['line'] + 0.6), (t1, mb['diagonal'] + 1.0)], drift(C_TRAPW, t0, t1, 6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), lanes('O1', [('O5', 'X4')], S(26), t1), protect(gwk, t1, ('X5',))],
         [pin('X4', 'UP THE LINE', S(26) + 0.2, t1, 'gold'), pin('X5', 'THE BASKET', gwk, t1, 'gold')], maxv=0.7)
    item('caption', S(26), t1 + 0.1, text='THE DEEP PAIR NEVER JOINS THE TRAP')
    t0, t1 = t1, chcut(6)
    clip('05-back', t0, t1, 'behind', [(t0, mb['p_back'] - 0.7), (t1, DUR['behind'] - 0.1)], drift(C_PRESS, t0, t1, -6, 0.95),
         passes('behind', mb['p_back'] - 0.1, 99, t0, t1) + [trapz('O1', TR, mb['trap'], t0, t1, fade=mb['p_back'] + 0.2), protect(W(27, 'basket') - 0.2, t1, ('X4', 'X5'))],
         [pin('O4', 'FREE', S(27) + 0.6, t1, 'white'), pin('X3', 'NEVER THE MIDDLE', W(27, 'middle') - 0.3, t1, 'gold')], maxv=0.9)
    item('caption', W(27, 'Never') - 0.1, t1 + 0.1, text='WE GIVE THE PASS BACK · NEVER THE MIDDLE · NEVER THE BASKET')

    # =========================================================================================== CH6 BALL REVERSAL
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Same shape · other side')
    t1 = nxt(30)
    clip('06-back-across', t0, t1, 'reverse', [(t0, mr['p_back'] - 0.8), (W(29, 'across'), mr['p_across']), (t1, mr['p_across'] + 0.5)], drift(C_REV, t0, t1, 5, 0.96),
         passes('reverse', 0, 99, t0, t1), [pin('X1', 'NOBODY CHASES', W(29, 'Nobody'), t1, 'gold')], maxv=1.0)
    item('caption', S(29), t1 + 0.1, text='BACK · THEN ACROSS · NOBODY CHASES')
    t0, t1 = t1, nxt(31)
    gmt, gsk = W(30, 'meets'), W(30, 'sinks')
    clip('06-shift', t0, t1, 'reverse', [(t0, mr['p_across'] + 0.05), (t1, mr['contain'] + 0.2)], drift(C_REV, t0, t1, -6, 0.95),
         passes('reverse', mr['p_across'] - 0.1, mr['p_across'] + 0.1, t0, t1) + [prev(['X1', 'X2', 'X3'], mr['p_across'], mr['contain'], S(30), t1)],
         [pin('X2', 'MEETS IT', gmt - 0.2, t1, 'gold'), pin('X1', 'SINKS', gsk, t1, 'gold')], maxv=0.35)
    item('caption', S(30), t1 + 0.1, text='THE SHAPE SLIDES WHILE THE BALL IS IN THE AIR')
    t0, t1 = t1, nxt(32)
    clip('06-same', t0, t1, 'reverse', [(t0, mr['contain'] + 0.2), (t1, mr['contain'] + 1.3)], drift(C_REV, t0, t1, 6, 0.95),
         [links(t0 + 0.2, t1), ring('X3', S(31), t1, WHITE, 1.0), ring('X5', S(31) + 0.15, t1, WHITE, 1.0), ring('X4', S(31) + 0.3, t1, WHITE, 1.0)], maxv=0.4)
    item('caption', W(31, 'Same'), t1 + 0.1, text='SAME SHAPE · OTHER SIDE')
    t0, t1 = t1, chcut(7)
    mrv = M['m_gap']
    clip('06-chase', t0, t1, 'm_gap', [(t0, mrv['split'] - 0.5), (t1, mrv['split'] + 1.4)], drift(C_BACK, t0, t1, -6, 0.95),
         [ring('X1', t0 + 0.2, t1, RED, 1.05), ring('X2', t0 + 0.2, t1, RED, 1.05), space(0.8, 20.4, W(32, 'gaps'), t1, 1.1, RED)],
         [pin('O1', 'THE GAP OPENS', W(32, 'gaps'), t1, 'red')], maxv=0.8)
    item('caption', S(32), t1 + 0.1, text='CHASING DESTROYS THE SPACING · ONE DEFENDER OUT OF LINE, THE GAPS OPEN', tone='red')

    # =========================================================================================== CH7 CENTRAL PROGRESSION
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Behind the front line')
    t1 = nxt(35)
    clip('07-flash', t0, t1, 'middle', [(t0, mm['catch']), (t1, mm['p_mid'] + 0.1)], drift(C_BACK, t0, t1, 6, 0.95),
         [ring('O3', S(34), t1, WHITE, 1.0), space(1.4, 20.0, S(34) + 0.3, t1, 1.0, WHITE)], [pin('O3', 'BEHIND THE FRONT LINE', S(34) + 0.3, t1, 'white')], maxv=0.8)
    t0, t1 = t1, nxt(36)
    clip('07-stop', t0, t1, 'middle', [(t0, mm['p_mid'] + 0.1), (W(35, 'stops'), mm['p_mid_c']), (t1, mm['dig'] + 0.5)], entry(C_TRAP_IN, drift(C_TRAP, t0, t1, -5, 0.95), 0.9),
         passes('middle', 0, mm['p_mid'] + 0.1, t0, t1) + [ring('X3', S(35), t1, GOLD, 1.0, True)],
         [pin('X3', 'STOPS IT IN FRONT · NO LUNGE', W(35, 'stops'), t1, 'gold')], maxv=0.7)
    t0, t1 = t1, nxt(37)
    gdp = W(36, 'deep')
    clip('07-recover', t0, t1, 'middle', [(t0, mm['dig'] + 0.4), (gdp, mm['sprint'] + 0.6), (t1, mm['delay'] + 0.6)], drift(C_PRESS, t0, t1, 6, 0.95),
         passes('middle', mm['p_wing'] - 0.1, mm['p_wing'] + 0.1, t0, t1) + [route(p, mm['sprint'] - 0.3, mm['delay'] + 0.6, gdp - 0.4, t1, GOLD) for p in ('X1', 'X2')] + [protect(gdp, t1, ('X4', 'X5'))],
         [pin('X1', 'DIG · SPRINT BACK', S(36) + 0.2, t1, 'gold'), pin('X5', 'HOLDS THE BASKET', gdp, t1, 'gold')], maxv=0.9)
    t0, t1 = t1, chcut(8)
    clip('07-weak', t0, t1, 'trap', [(t0, mt['trap'] - 0.2), (t1, mt['lob'] - 0.1)], drift(C_TRAPW, t0, t1, -6, 0.95),
         [trapz('O1', TR, mt['trap'], t0, t1), space(2.2, 17.6, W(37, 'middle'), t1, 1.2, RED), ring('X2', W(37, 'teammate'), t1, WHITE, 1.0)],
         [pin('X2', 'STILL ARRIVING', W(37, 'arriving') - 0.2, t1, 'white')], maxv=0.6)
    item('caption', S(37), t1 + 0.1, text='THE WEAK SPOT · DURING A TRAP THE MIDDLE IS STILL BEING FILLED', tone='red')

    # =========================================================================================== CH8 TRANSITION
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Basket first')
    t1 = nxt(40)
    clip('08-over', t0, t1, 'reverse', [(t0, mr['crossed'] - 1.3), (t1, mr['crossed'] + 0.3)], drift(C_DEEP, t0, t1, 5, 0.95),
         [CL(S(39), t1, WHITE)], [pin('O2', 'UNDER CONTROL', S(39) + 0.4, t1, 'white')], maxv=0.9)
    item('caption', W(39, 'press'), t1 + 0.1, text='THE PRESS IS OVER')
    t0, t1 = t1, nxt(41)
    clip('08-call', t0, t1, 'middle', [(t0, mm['sprint']), (t1, mm['delay'] + 1.6)], drift(C_FRONT, t0, t1, -6, 0.95),
         [protect(W(40, 'Basket'), t1, ('X4', 'X5'))],
         [pin('X1', 'BACK!', S(40), W(40, 'Basket') - 0.1, 'white'), pin('X4', 'BASKET FIRST', W(40, 'Basket'), t1, 'gold'),
          pin('X5', 'BALL', W(40, 'ball'), t1, 'gold'), pin('X3', 'SHOOTERS', W(40, 'shooters'), t1, 'gold')], maxv=0.9)
    item('caption', S(40), t1 + 0.1, text='CALL IT · SPRINT BACK · BASKET, BALL, SHOOTERS')
    t0, t1 = t1, nxt(42)
    clip('08-zone', t0, t1, 'reverse', [(t0, mr['crossed'] - 0.1), (t1, mr['zone'] + 0.6)], drift(C_FRONT, t0, t1, 6, 0.95),
         [route(p, mr['crossed'], mr['zone'], t0, t1, GOLD) for p in DEF] + [links(W(41, 'low') - 0.4, t1)],
         [pin('X1', 'TOP', W(41, 'top'), t1, 'gold'), pin('X2', 'TOP', W(41, 'top') + 0.1, t1, 'gold'),
          pin('X3', 'MIDDLE', W(41, 'middle'), t1, 'gold'), pin('X4', 'LOW', W(41, 'low'), t1, 'gold'), pin('X5', 'LOW', W(41, 'low') + 0.1, t1, 'gold')], maxv=0.5)
    item('caption', S(41), t1 + 0.1, text='THE SAME FIVE SHRINK INTO THE 2-1-2 ZONE')
    t0, t1 = t1, chcut(9)
    clip('08-paint', t0, t1, 'middle', [(t0, mm['zone'] - 0.2), (t1, mm['contested'] + 0.4)], drift(C_FRONT, t0, t1, -6, 0.95),
         passes('middle', mm['p_top'] - 0.1, 99, t0, t1) + [links(t0 + 0.1, t1), zband(0.0, 5.8, t0 + 0.2, t1, GOLD, 0.1)], [pin('X1', 'CONTEST', W(42, 'Protect') - 0.2, t1, 'gold')], maxv=0.9)
    item('caption', S(42), t1 + 0.1, text='THE PRESS IS FINISHED · PROTECT THE PAINT')

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → the right way')
    mx = lambda k: M[k]
    #  line, fix word (n), bad play, bad event end, bad caption, red rings, good play, good start, fix caption, gold rings, bad cam, good cam
    MI = [(44, ('Stay', 0), 'm_gap', mx('m_gap')['p_kick_c'] + 0.6, 'FRONT DEFENDERS TOO FAR APART · SPLIT', ['X1', 'X2'],
           'align', 0.4, 'STAY CLOSE ENOUGH TO HELP', ['X1', 'X2'], C_BACK, C_BACK),
          (45, ('He', 0), 'm_lane', mx('m_lane')['shot_in'] + 0.3, 'OPEN MIDDLE · ONE PASS BREAKS THE PRESS', ['X3'],
           'trap', mt['steer'] + 0.8, 'THE INTERCEPTOR NEVER LEAVES THE MIDDLE', ['X3', 'X2'], C_PRESS, C_TRAPW),
          (46, ('Trap', 0), 'm_support', mx('m_support')['attack'] + 2.4, 'UNSUPPORTED TRAP · NOBODY COVERS THE LINE', ['O5'],
           'behind', mb['trap'] - 0.5, 'TRAP ONLY WHEN THE THREE BEHIND ARE READY', ['X2', 'X4', 'X5'], C_DEEP, C_TRAPW),
          (47, ('One', 1), 'm_depth', mx('m_depth')['layup_in'] + 0.3, 'POOR DEPTH · BOTH DEEP DEFENDERS HIGH', ['X4', 'X5'],
           'trap', mt['catch'], 'ONE ALWAYS STAYS HOME', ['X4', 'X5'], C_DEEP, C_DEEP),
          (48, ('Go', 0), 'm_gamble', mx('m_gamble')['shot_in'] + 0.3, 'GAMBLING · THE INTERCEPTOR MISSES · NUMBERS', ['X3'],
           'intercept', mi['steer'] + 0.6, 'GO ONLY WHEN SURE', ['X3'], C_PRESS, C_TRAPW),
          (49, ('Sprint', 0), 'm_recover', mx('m_recover')['layup_in'] + 0.3, 'PRESS BROKEN · EVERYONE JOGS · LAYUP', ['O3'],
           'middle', mm['p_wing'] - 0.3, 'SPRINT BACK · PROTECT THE BASKET', ['X1', 'X2', 'X3'], C_FULL, C_FRONT)]

    def tzone(k, fr, to):
        """the first trap zone of a mistake / fix clip (fades when the ball leaves the trap)"""
        if 'trap' not in M[k]:
            return []
        ps = [e['t0'] for e in PL[k]['ball'] if e['type'] == 'pass' and e['t0'] > M[k]['trap']]
        fade = ps[0] if ps else None
        return [trapz('O1', TR, M[k]['trap'], fr, to, fade=(fade + 0.2) if fade else None)]
    GOOD_IN = {1: C_TRAPW_IN, 3: C_DEEP_IN, 4: C_TRAPW_IN}   # V2 SYS-9: fixes #2, #4, #5 open with O1 + the ball in frame
    for i, (k, (cw, cn), bad, ev, txt, rb, good, pg, fix, rg, bc, cm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.6) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, 'align', [(cut['ch9'], 0.0), (a, 0.4)], drift(C_PRESS, cut['ch9'], a, 5, 0.97), maxv=0.3)
        b = nxt(k + 1) if k < 49 else chcut(10)
        gc = r3(W(k, cw, cn) - 0.15)
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, push(bc, 0.96), 'linear')],
             passes(bad, 0, 99, a, gc, RED) + tzone(bad, a, gc) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], entry(GOOD_IN[i], [key(gc, cm), key(b, push(cm, 0.96), 'linear')], 1.0) if i in GOOD_IN else [key(gc, cm), key(b, push(cm, 0.96), 'linear')],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + tzone(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · then the replay')
    t1 = nxt(51)
    clip('10-card', t0, t1, 'align', [(t0, 0.0), (t1, 0.8)], drift(C_PRESS, t0, t1, -5, 0.97), [links(t0 + 0.3, t1)], maxv=0.4)
    FOLLOW = {'reverse': [(0.0, C_PRESS), (mr['p_back'], C_REV), (mr['crossed'] - 0.6, C_FRONT)],
              'trap': [(0.0, C_PRESS), (mt['steer'] + 1.0, C_TRAPW)],
              'middle': [(0.0, C_PRESS), (mm['p_wing'] + 0.2, C_DEEP), (mm['broken'], C_FRONT)]}
    SIT = [(51, 'reverse', 0.3, mr['zone'] + 0.9), (53, 'trap', 0.3, mt['run'] + 0.6), (55, 'middle', 1.0, mm['rim'] + 0.3)]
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
    # replay 1: controlled pressure, reversal, delayed entry
    a, b = nxt(52), nxt(53)
    gtc, grv, gno, gcr, gzw = W(52, 'Turned'), W(52, 'reversed'), W(52, 'nobody'), W(52, 'crosses'), W(52, 'zone')
    clip('10-replay1', a, b, 'reverse', [(a, mr['catch'] - 0.2), (gtc, mr['steer'] + 0.2), (grv, mr['p_across']), (gcr, mr['crossed'] - 0.3), (gzw, mr['zone']),
                                         (b, DUR['reverse'] - 0.05)], [key(a, C_PRESS), key(grv, C_REV), key(gcr, C_FRONT), key(b, push(C_FRONT, 0.95), 'linear')],
         passes('reverse', 0, 99, a, b) + [prev(['X1', 'X2', 'X3'], mr['p_across'], mr['contain'], grv + 0.2, gcr)],
         [pin('O1', 'INBOUND ALLOWED', S(52), gtc - 0.1, 'white'), pin('X1', 'CONTAINED', gtc, grv - 0.1, 'gold'), pin('X2', 'NO CHASE', gno, gcr - 0.1, 'gold'),
          pin('O2', 'LATE ENTRY', gcr, gzw - 0.1, 'white'), pin('X3', 'ZONE WAITING', gzw, b, 'gold')], maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # replay 2: the sideline trap, the pass to the middle picked off
    a, b = nxt(54), nxt(55)
    gtr, gpm, gpk = W(54, 'trapped'), W(54, 'pass'), W(54, 'picked')
    clip('10-replay2', a, b, 'trap', [(a, mt['steer'] + 0.2), (gtr, mt['trap'] - 0.5), (gpm, mt['lob'] - 0.4), (gpk, mt['p_lob_c'] - 0.1), (b, mt['run'] + 0.9)],
         entry(C_TRAPW_IN, [key(a, C_TRAPW), key(b, push(C_TRAPW, 0.95), 'linear')], 1.0),   # V2 SYS-9
         passes('trap', 0, 99, a, b) + [{**trapz('O1', TR, mt['trap'], None, None, fade=mt['lob'] + 0.2), 'pfrom': mt['trap'] - 0.3}],
         [{**pin('X1', 'TURNS IT', None, None, 'gold'), 'pfrom': mt['steer'] + 0.2, 'pto': mt['trigger']},
          {**pin('X3', 'TRAP FROM THE FRONT', None, None, 'gold'), 'pfrom': mt['trigger'] + 0.1, 'pto': mt['lob'] - 0.2},
          {**pin('X2', 'READS IT', None, None, 'gold'), 'pfrom': mt['lob'] - 0.15, 'pto': mt['p_lob_c'] - 0.05},
          {**pin('X2', 'PICKED OFF', None, None, 'gold'), 'pfrom': mt['p_lob_c']}], maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # replay 3: central attack, stop in front, recover, contested
    a, b = nxt(56), nxt(57)
    gfl, gst, gdh, gfs, gct = W(56, 'flash'), W(56, 'stops'), W(56, 'holds'), W(56, 'sprints'), W(56, 'Contested')
    clip('10-replay3', a, b, 'middle', [(a, mm['p_mid'] - 0.4), (gst, mm['p_mid_c'] + 0.1), (gdh, mm['p_wing']), (gfs, mm['sprint'] + 0.6), (gct, mm['contested']),
                                        (b, mm['rim'] + 0.5)],
         [key(a, C_BACK), key(gdh, C_PRESS), key(gfs + 0.6, C_FRONT), key(b, push(C_FRONT, 0.95), 'linear')],
         passes('middle', 0, 99, a, b),
         [pin('O3', 'FLASH', gfl, gst - 0.1, 'white'), pin('X3', 'STOPS IT', gst, gdh - 0.1, 'gold'), pin('X5', 'DEEP PAIR HOLDS', gdh, gfs - 0.1, 'gold'),
          pin('X1', 'SPRINTS BACK', gfs, gct - 0.1, 'gold'), pin('X1', 'CONTESTED', gct, b, 'gold')], maxv=1.12)
    item('badge', a, b, text='TACTICAL REPLAY')
    # 2-2-1 vs 2-1-2
    t0, t1 = nxt(57), nxt(58)
    gsf, gtw = W(57, 'safety'), W(57, 'twoonetwo')
    clip('10-cmp221', t0, gtw - 0.15, 'cmp221', [(t0, 3.0), (gtw - 0.15, 5.6)], hold(C_PRESS_P, t0, gtw - 0.15),
         [trapz('O1', ['X1', 'X3'], 4.279, t0, gtw - 0.15), ring('X5', W(57, 'leaves') - 0.2, gtw - 0.15, WHITE, 1.05)],
         [pin('X5', 'ONE SAFETY', gsf - 0.2, gtw - 0.15, 'white')], maxv=1.12)
    clip('10-cmp212', gtw - 0.15, t1, 'trap', [(gtw - 0.15, mt['trap'] - 0.6), (t1, mt['lob'] - 0.1)], hold(C_PRESS_P, gtw - 0.15, t1),
         [trapz('O1', TR, mt['trap'], gtw, t1), protect(W(57, 'keeps'), t1, ('X4', 'X5'))],
         [pin('X3', 'TRAPS WITH THE INTERCEPTOR', W(57, 'traps', 1), t1, 'gold'), pin('X5', 'TWO AT HOME', W(57, 'keeps'), t1, 'gold')], maxv=1.12)
    item('table', t0 + 0.1, t1 + 0.1, heading='2-2-1 PRESS  ·  2-1-2 THREE-QUARTER PRESS', cols=[
        {'text': '2-2-1', 'at': r3(t0 + 0.2)}, {'text': '2-1-2 · 3/4', 'at': r3(gtw - 0.1)}],
        rows=[{'label': 'Who traps', 'at': r3(W(57, 'traps') - 0.1), 'cells': ['Front + second line', 'Front + interceptor']},
              {'label': 'Behind the trap', 'at': r3(gsf - 0.2), 'cells': ['One safety', 'Two deep at home']},
              {'label': 'Pick-up', 'at': r3(W(57, 'keeps') - 0.1), 'cells': ['Full court', 'Free-throw line (3/4)']}], hi=[1])
    # weaknesses
    t0, t1 = t1, nxt(59)
    clip('10-limits', t0, t1, 'trap', [(t0, mt['trap'] - 0.2), (t1, mt['lob'] - 0.05)], hold(C_TRAPW_P, t0, t1),
         [trapz('O1', TR, mt['trap'], t0, t1), space(2.2, 17.6, W(58, 'gaps'), t1, 1.2, RED)], maxv=0.6)
    item('point', S(58) + 0.2, t1 + 0.2, heading='Strengths · weakness', items=[
        {'text': 'Less risk', 'at': r3(W(58, 'Less') - 0.05)}, {'text': 'More control', 'at': r3(W(58, 'more') - 0.05)},
        {'text': 'Weak: gaps behind the front line', 'at': r3(W(58, 'gaps') - 0.05), 'tone': 'white'}])
    # summary + outro
    t0 = t1
    cut['summary'] = t0
    cut['outro'] = t1 = r3(W(59, 'E2A') - 0.4)
    clip('10-summary', t0, t1, 'trap', [(t0, mt['steer']), (t1, mt['trap'] + 0.8)], hold(C_SUM, t0, t1, 0.97),
         [trapz('O1', TR, mt['trap'], t0, t1, fade=mt['lob'] + 0.2), DEEP(t0, t1)], maxv=1.0)
    item('summary', t0 + 0.2, t1 + 0.3, heading='THE 2-1-2 THREE-QUARTER PRESS · FOUR KEYS', items=[
        {'text': 'TWO IN FRONT', 'at': r3(W(59, 'Two', 0) - 0.1)}, {'text': 'ONE IN THE MIDDLE', 'at': r3(W(59, 'One') - 0.1)},
        {'text': 'TWO AT HOME', 'at': r3(W(59, 'Two', 1) - 0.1)}, {'text': 'TRAP WITH SUPPORT', 'at': r3(W(59, 'Trap') - 0.1)}])
    clip('10-end', t1, END, 'align', [(t1, DUR['align'] - 0.01), (END, DUR['align'])], [key(t1, C_OUT), key(END, push(C_OUT, 0.96), 'linear')], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    shots.sort(key=lambda s: s['at'])           # the renderer walks the shots in time order (chapter 10 adds live clips first)
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 2-1-2 THREE-QUARTER PRESS'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-058-212-three-quarter-press', 'title': 'E2A LEARN 058 - The 2-1-2 Three-Quarter Court Press', 'fps': 30, 'voice': voice,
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al058.fit.words.json'))
    ap.add_argument('--voice', default='e2al058/voice.wav')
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
