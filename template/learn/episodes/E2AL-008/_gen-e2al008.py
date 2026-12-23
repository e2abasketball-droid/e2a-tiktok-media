#!/usr/bin/env python3
"""E2A LEARN 008 - How to Attack a 3-2 Zone Defense (E2AL-008). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps), same architecture as E2AL-001/002: Tactical3D (court, players, ball, 3D telestration) + the E2A
Learn graphic layer. Offensive perspective: gold = the offensive idea / open space, white = the zone's rotation,
red = mistakes and closed lanes only.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-008/e2al008.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-008/plays.py -> tactical/plays/e2al8-*.json (validated, learn/lib/validate.py + rules.py);
one 3-2 rotation system (learn/lib/zone32.py, shared with E2AL-012). E2AL-001's 2-3 shift play is reused only for the
2-3 vs 3-2 comparison diagram.

  python3 learn/episodes/E2AL-008/_gen-e2al008.py --voice e2al008/mix.final.wav --out /tmp/e2al8/props.json [--meta M.json]
"""
import argparse, json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
NEW = ('hp-stay', 'hp-out', 'scr-open', 'scr-drop', 'scr-stay', 'c1-shift', 'c3-bad', 'c3-good', 'c4-r1', 'c4-r2', 'c4-r3', 'c5-baseline', 'c6-a-short', 'c6-b-wing', 'c6-c-reverse',
       'c7-r1', 'c7-r2', 'c7-r3', 'c7-deny', 'c8-skip', 'c8-late', 'c9-congest', 'c9-forced', 'c9-nothreat', 'c9-early',
       'g1', 'g2', 'g3')
PIDS = {**{k: f'e2al8-{k}' for k in NEW}, 'z23': 'e2al-c1-shift'}
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in PIDS.items()}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 3-2 zone', 'Identifying potential weaknesses', 'Offensive alignment', 'Attacking through the corners',
            'Baseline and short-corner movement', 'Creating overloads', 'High-post occupation', 'Ball reversal and skip passes',
            'Common mistakes', 'Complete game situations']
CHAPTERS.insert(7, 'Screening the low defender')     # V4 (owner review 20 Dec): new chapter 8
NCH = len(CHAPTERS)


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=34, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.08)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 10.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.08))           # key-point panel on the right
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))              # summary list on the left
CAM_R = cam((-3.2, 7.3, -0.1, 8.9), pitch=36, safe=(0.04, 0.04, 0.13, 0.12))      # right (ball) side, closer
CAM_L = cam((-7.3, 3.2, -0.1, 8.9), pitch=36, safe=(0.04, 0.04, 0.13, 0.12))
CAM_BASE = cam((-5.4, 7.3, -0.1, 8.6), pitch=40, safe=(0.04, 0.04, 0.13, 0.19))   # baseline / short corner; V3 (C-008-3): up to the top of the zone (y 8.6, was 6.2), bottom margin clears the caption
CAM_INTRO = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X2', 'X1', 'X3'], ['X4', 'X5']], 'links2': [['X2', 'X4'], ['X3', 'X5']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.55, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to: {'type': 'protect', 'ids': ['X4', 'X5'], 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes for every pass of play k released in [t_lo, t_hi] (play time); fr/to = global visibility window"""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    # V4: line ids 0-42 = the 8 Dec take (script.json), 43-55 = the V4 patch (patch_v4.json), 56 = the E2AL-001 closing line
    L = [[w for w in words if w['line'] == k] for k in range(max(w['line'] for w in words) + 1)]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, n)
        return hits[n]

    END = r3(words[-1]['end'] + 2.4)     # V4: the last word is the E2AL-001 closing line on the end card
    shots, learn, SPEEDS = [], [], {}

    def add(sid, at, play, rm, cams, ov=(), scr=()):
        loc = lambda g: r3(g - at)
        rml = [[loc(a), r3(b)] for a, b in rm]
        sp = []
        for (a, pa), (b, pb) in zip(rml, rml[1:]):
            assert b > a, (sid, 'remap not increasing', a, b)
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, 'playback speed', round(v, 3), a, b)
            sp.append(round(v, 2))
        assert rml[-1][1] <= PL[play]['duration'] + 1e-3, (sid, 'remap past the play end', rml[-1][1], PL[play]['duration'])
        assert not shots or abs(shots[-1]['_end'] - at) < 1e-3, (sid, 'gap or overlap with the previous shot', shots[-1]['_end'], at)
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
        shots.append({'id': sid, 'name': sid, 'at': r3(at), 'play': play, 'remap': rml, '_end': r3(rm[-1][0]),
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def RM(t0, t1, pts):
        """remap from anchor points [(global, play)], holding the first play time before and the last after"""
        out = []
        for g, p in pts:
            if out and g <= out[-1][0] + 1e-3:
                continue
            out.append([g, p])
        if out[0][0] > t0 + 1e-6:
            out.insert(0, [t0, out[0][1]])
        out[0][0] = t0
        # anchors past the shot end: cut the segment at t1 by interpolation (the play keeps its speed up to the cut)
        clip = []
        for o in out:
            if o[0] <= t1 - 0.02:
                clip.append(o)
            else:
                if clip:
                    a = clip[-1]
                    f = (t1 - a[0]) / max(1e-9, o[0] - a[0])
                    clip.append([t1, a[1] + (o[1] - a[1]) * f])
                break
        out = clip or [[t0, pts[0][1]]]
        if t1 > out[-1][0] + 0.02:
            out.append([t1, out[-1][1] + 0.0001])
        for i in range(1, len(out)):
            if out[i][1] <= out[i - 1][1]:
                out[i][1] = out[i - 1][1] + 0.0001
        return out

    def run(g, p0, p1, rate=1.0):
        """anchors: play time p0 at global g, then p1 reached at the given rate"""
        return [(g, p0), (g + (p1 - p0) / rate, p1)]

    def fit_rate(g0, g1, p0, p1, lo=0.3, hi=1.0):
        """rate that plays p0 -> p1 between g0 and g1, clamped"""
        return max(lo, min(hi, (p1 - p0) / max(0.1, g1 - g0)))

    cut = {}
    pins = lambda specs: [pin(p, txt, a, b, tone) for p, txt, a, b, tone in specs]
    m = {k: M[k] for k in M}

    # ================================================================================================ 00 INTRO
    cut['ch1'] = r3(S(1) - 1.1)
    t0, t1 = 0.0, cut['ch1']
    add('00-intro', t0, 'c1-shift', RM(t0, t1, [(t0, 0.0)] + run(W(0, 'read') - 0.2, 0.0, 4.6, 0.9)),
        [key(0, CAM_INTRO), key(t1, CAM_PANEL)],
        markers(W(0, 'Not') - 0.3, t1) + [links(W(0, 'Not'), t1, hull=True)] + passes('c1-shift', 0, 4.0, W(0, 'read'), t1))
    item('intro', 0, W(0, 'Not') - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK', 'A 3-2 ZONE'],
         sub='Recognize it, manipulate it, attack its rotations.', code='E2AL-008')
    item('point', W(0, 'Not') + 0.2, t1, heading='In this lesson', items=[
        {'text': 'Read the zone', 'at': r3(W(0, 'read') - 0.1)},
        {'text': 'Stretch the low defenders', 'at': r3(W(0, 'stretch') - 0.1)},
        {'text': 'Punish the rotations', 'at': r3(W(0, 'punish') - 0.1)}])

    # ================================================================================== CH1 UNDERSTANDING THE 3-2
    t0 = cut['ch1']
    item('chapter', t0, S(1) + 1.6, n=1, total=NCH, title='UNDERSTANDING THE 3-2 ZONE', sub='three high, two low')
    cut['c1cmp'] = r3(S(3) - 0.25)
    t1 = cut['c1cmp']
    ta, tb = W(1, 'Three'), W(1, 'Two', 1)
    add('01-structure', t0, 'c1-shift', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [band(['X2', 'X1', 'X3'], ta, t1, WHITE, 0.2), band(['X4', 'X5'], tb, t1, WHITE, 0.14),
                           links(W(2, 'The'), t1), protect(W(2, 'low') - 0.2, t1),
                           ftext('PERIMETER', 0, 9.6, W(2, 'perimeter') - 0.2, t1, 0.5),
                           space(6.85, 1.25, W(2, 'corners') - 0.2, t1, 0.75, None, 0, WHITE), space(-6.85, 1.25, W(2, 'corners') - 0.1, t1, 0.75, None, 0, WHITE)],
        pins([('X1', 'TOP', ta + 0.3, t1, 'gold'), ('X2', 'WING', W(1, 'wings') - 0.1, t1, 'gold'), ('X3', 'WING', W(1, 'wings'), t1, 'gold'),
              ('X4', 'LOW', tb + 0.3, t1, 'gold'), ('X5', 'LOW', tb + 0.45, t1, 'gold')]))
    item('caption', ta, tb - 0.15, text='3 HIGH DEFENDERS', sub='one top · two wings')
    item('caption', tb, Ee(1) + 0.1, text='2 LOW DEFENDERS', sub='the paint and the baseline')
    item('caption', S(2), W(2, 'The', 3) - 0.1, text='TOP THREE', sub='pressure the ball · guard the perimeter', tone='white')   # V3: was W(2,'The',1) = 'pressure the' (1.06 s on screen)
    item('caption', W(2, 'The', 3), t1 + 0.1, text='LOW TWO', sub='the rim · the post · both corners', tone='white')
    # 2-3 vs 3-2 (line 3): two diagrams from the real plays
    t0 = cut['c1cmp']
    cut['c1rot'] = r3(S(4) - 0.25)
    t1 = cut['c1rot']
    add('01-compare', t0, 'c1-shift', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('diagram', t0 + 0.05, t1 + 0.2, heading='2-3 ZONE VERSUS 3-2 ZONE', dim=True, panels=[
        {'play': 'z23', 't0': 0.6, 't1': 4.6, 'label': '2-3 ZONE', 'sub': 'attack the middle · high post', 'tone': 'white', 'ring': ['X5'], 'trail': 1.2},
        {'play': 'c1-shift', 't0': 1.0, 't1': 5.6, 'label': '3-2 ZONE', 'sub': 'two defenders · the whole baseline', 'tone': 'gold', 'ring': ['X4', 'X5'], 'trail': 1.2}])
    # every pass moves all five (line 4): top -> wing -> corner at real speed
    t0 = cut['c1rot']
    cut['c1wing'] = r3(S(5) - 0.25)
    t1 = cut['c1wing']
    c = m['c1-shift']
    add('01-every', t0, 'c1-shift', RM(t0, t1, [(t0, 0.5)] + run(t0 + 0.2, 0.5, min(c['p_corner_c'] + 1.0, 0.5 + (t1 - t0 - 0.2)), 1.0)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1) + [links(t0, t1)] + passes('c1-shift', 1.0, 4.0, t0, t1))
    item('caption', S(4), W(4, 'Here') - 0.1, text='EVERY PASS MOVES ALL FIVE')
    item('caption', W(4, 'Here'), t1 + 0.1, text='ONE ROTATION SYSTEM', sub='same rules in every example', tone='white')
    # ball to the wing (line 5): slow motion, each defender named as the narrator says it
    t0 = cut['c1wing']
    cut['c1corner'] = r3(S(6) - 0.25)
    t1 = cut['c1corner']
    g = S(5) + 0.4
    add('01-wing', t0, 'c1-shift', RM(t0, t1, [(t0, c['p_wing'] - 0.3)] + run(g, c['p_wing'] - 0.3, c['p_wing_c'] + 1.3, fit_rate(g, W(5, 'other') + 0.8, c['p_wing'] - 0.3, c['p_wing_c'] + 1.3))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), prev(DEF, c['p_wing'] - 0.05, c['p_wing_c'] + 1.3, W(5, 'wing', 1) - 0.2, t1)] + passes('c1-shift', c['p_wing'] - 0.1, c['p_wing'] + 0.1, t0, t1)
        + [ring(x, a, b, GOLD, 0.95) for x, a, b in (('X3', W(5, 'wing', 1) - 0.1, W(5, 'top')), ('X1', W(5, 'top') - 0.1, W(5, 'weakside')),
                                                     ('X2', W(5, 'weakside') - 0.1, W(5, 'ballside', 1)), ('X5', W(5, 'ballside', 1) - 0.1, W(5, 'other')),
                                                     ('X4', W(5, 'other') - 0.1, t1))],
        # one pin at a time (the five jobs sit close together around the free-throw line)
        pins([('X3', 'CLOSES OUT', W(5, 'wing', 1) - 0.1, W(5, 'top') - 0.05, 'gold'), ('X1', 'BALL-SIDE ELBOW', W(5, 'top') - 0.1, W(5, 'weakside') - 0.05, 'gold'),
              ('X2', 'FREE-THROW LINE', W(5, 'weakside') - 0.1, W(5, 'ballside', 1) - 0.05, 'gold'), ('X5', 'BLOCK', W(5, 'ballside', 1) - 0.1, W(5, 'other') - 0.05, 'gold'),
              ('X4', 'RIM', W(5, 'other') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='BALL TO THE WING · SLOW MOTION')
    # ball to the corner (line 6)
    t0 = cut['c1corner']
    cut['c1goal'] = r3(S(7) - 0.25)
    t1 = cut['c1goal']
    g = S(6) + 0.4
    add('01-corner', t0, 'c1-shift', RM(t0, t1, [(t0, c['p_corner'] - 0.3)] + run(g, c['p_corner'] - 0.3, c['p_corner_c'] + 1.3, fit_rate(g, W(6, 'weakside') + 0.8, c['p_corner'] - 0.3, c['p_corner_c'] + 1.3))),
        [key(t0, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [links(t0, t1), prev(DEF, c['p_corner'] - 0.05, c['p_corner_c'] + 1.3, W(6, 'low') - 0.2, t1)] + passes('c1-shift', c['p_corner'] - 0.1, c['p_corner'] + 0.1, t0, t1),
        pins([('X5', 'CLOSES OUT', W(6, 'low') - 0.1, t1, 'gold'), ('X4', 'FRONTS THE POST', W(6, 'other') - 0.1, t1, 'gold'),
              ('X2', 'TO THE RIM', W(6, 'weakside') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='BALL TO THE CORNER · SLOW MOTION')
    # the goal (line 7)
    t0 = cut['c1goal']
    cut['ch2'] = r3(S(8) - 1.0)
    t1 = cut['ch2']
    add('01-goal', t0, 'c1-shift', RM(t0, t1, [(t0, c['p_corner_c'] + 1.3)]), [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1, hull=True), protect(W(7, 'deny') - 0.2, t1)])
    item('point', t0 + 0.1, t1 + 0.2, heading="The zone's goal", items=[
        {'text': 'Keep the ball outside', 'at': r3(W(7, 'keep') - 0.1)},
        {'text': 'Deny the post', 'at': r3(W(7, 'deny') - 0.1)},
        {'text': 'Contest every shot', 'at': r3(W(7, 'contest') - 0.1)}])

    # ============================================================================== CH2 POTENTIAL WEAKNESSES
    t0 = cut['ch2']
    item('chapter', t0, S(8) + 1.5, n=2, total=NCH, title='IDENTIFYING POTENTIAL WEAKNESSES', sub='spaces that open when the zone rotates')
    cut['c2b'] = r3(S(9) - 0.2)
    t1 = cut['c2b']
    sp = [('deep', W(8, 'deep')), ('short', W(8, 'short')), ('base', W(8, 'baseline')), ('gaps', W(8, 'gaps')), ('in', W(8, 'space'))]
    T_ = dict(sp)
    add('02-spots', t0, 'c1-shift', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1),
                           space(6.85, 1.25, T_['deep'] - 0.1, t1, 0.85), space(-6.85, 1.25, T_['deep'], t1, 0.85),
                           space(4.3, 0.95, T_['short'] - 0.1, t1, 0.75), space(-4.3, 0.95, T_['short'], t1, 0.75),
                           space(0, 0.75, T_['base'] - 0.1, t1, 0.6, 3.2, 0),
                           ftext('BASELINE', 0, 0.75, T_['base'], t1, 0.42, GOLD),
                           space(1.85, 5.3, T_['gaps'] - 0.1, t1, 0.75), space(-1.85, 5.3, T_['gaps'], t1, 0.75),
                           space(0.0, 3.6, T_['in'] - 0.1, t1, 0.8),
                           ring('X4', W(8, 'low') - 0.1, t1, WHITE, 0.95, True), ring('X5', W(8, 'low'), t1, WHITE, 0.95, True)])
    item('caption', T_['deep'], T_['short'] - 0.1, text='DEEP CORNERS')
    item('caption', T_['short'], T_['base'] - 0.1, text='SHORT CORNERS')
    item('caption', T_['base'], T_['gaps'] - 0.1, text='BASELINE')
    item('caption', T_['gaps'], T_['in'] - 0.1, text='GAPS BEHIND THE TOP THREE')
    item('caption', T_['in'], t1 + 0.1, text='INSIDE', sub='when a low defender steps out')
    # line 9: they open only when the defense rotates: the wing -> corner shift, spaces appear / disappear
    t0 = cut['c2b']
    cut['ch3'] = r3(S(10) - 1.0)
    t1 = cut['ch3']
    g = W(9, 'They') - 0.3
    add('02-rotate', t0, 'c1-shift', RM(t0, t1, [(t0, c['p_wing'] - 0.2)] + run(g, c['p_wing'] - 0.2, c['p_corner_c'] + 1.0, 0.75)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), space(-6.85, 1.25, g + 3.4, t1, 0.85), space(-1.85, 5.3, g + 3.4, t1, 0.75)]
        + passes('c1-shift', c['p_wing'] - 0.1, c['p_corner'] + 0.1, g, t1))
    item('caption', S(9), W(9, 'They') - 0.1, text='NOT AUTOMATICALLY OPEN', tone='white')
    item('caption', W(9, 'They'), t1 + 0.1, text='THEY OPEN WHEN THE ZONE ROTATES', sub='and only for a moment')

    # ================================================================================== CH3 OFFENSIVE ALIGNMENT
    t0 = cut['ch3']
    item('chapter', t0, S(10) + 1.4, n=3, total=NCH, title='OFFENSIVE ALIGNMENT')
    cut['c3good'] = r3(S(11) - 0.3)
    t1 = cut['c3good']
    b = m['c3-bad']
    add('03-bad', t0, 'c3-bad', RM(t0, t1, [(t0, 0.6)] + run(t0 + 0.4, 0.6, min(b['end'] - 0.2, 0.6 + (t1 - t0 - 0.4)), 1.0)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), ring('O5', W(10, 'still') - 0.2, t1, RED, 0.95),
                           ring('X4', W(10, 'Nobody') - 0.1, t1, RED, 0.95), ring('X5', W(10, 'Nobody'), t1, RED, 0.95),
                           space(6.85, 1.25, W(10, 'Nobody'), t1, 0.75, None, 0, RED), space(-6.85, 1.25, W(10, 'Nobody'), t1, 0.75, None, 0, RED)]
        + passes('c3-bad', 0, 9, t0, t1),
        pins([('O5', 'STATIC', W(10, 'still') - 0.1, t1, 'red'), ('X4', 'NO WORK', W(10, 'Nobody') + 0.2, t1, 'red'), ('X5', 'NO WORK', W(10, 'Nobody') + 0.3, t1, 'red')]))
    item('badge', t0 + 0.6, t1, text='INEFFECTIVE ALIGNMENT', tone='red')
    # good alignment (line 11): frozen, every spot named
    t0 = cut['c3good']
    cut['c3threats'] = r3(S(12) - 0.2)
    t1 = cut['c3threats']
    add('03-good', t0, 'c3-good', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1)],
        pins([('O1', 'GAP', W(11, 'gaps') - 0.1, t1, 'gold'), ('O2', 'GAP', W(11, 'gaps'), t1, 'gold'), ('O3', 'CORNER', W(11, 'corner') - 0.1, t1, 'gold'),
              ('O4', 'SHORT CORNER', W(11, 'short') - 0.1, t1, 'gold'), ('O5', 'MIDDLE', W(11, 'middle') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='BALANCED ALIGNMENT')
    # two low defenders, three threats (line 12): the corner pass, the attackers re-space behind the shift
    t0 = cut['c3threats']
    cut['ch4'] = r3(S(43) - 1.0)
    t1 = cut['ch4']
    g3 = m['c3-good']
    add('03-threats', t0, 'c3-good', RM(t0, t1, [(t0, 0.7)] + run(t0 + 0.2, 0.7, g3['p_corner_c'] + 1.3, fit_rate(t0 + 0.2, W(12, 'Two') - 0.1, 0.7, g3['p_corner_c'] + 1.3, 0.4, 0.85))),
        [key(t0, CAM_MAIN), key(W(12, 'Two') - 0.3, CAM_MAIN), key(W(12, 'Two') + 0.4, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [links(t0, t1), ring('X4', W(12, 'two') - 0.1, t1, WHITE, 0.95, True), ring('X5', W(12, 'two'), t1, WHITE, 0.95, True),
                           cov('X5', 'O3', W(12, 'corner') - 0.1, t1, GOLD), cov('X5', 'O5', W(12, 'short') - 0.1, t1, GOLD),
                           cov('X4', 'O4', W(12, 'middle') - 0.1, t1, GOLD), cov('X4', 'O5', W(12, 'middle'), t1, GOLD),
                           route('O5', g3['p_corner_c'] - 0.3, g3['p_corner_c'] + 0.6, W(12, 'Two') - 0.2, t1),
                           route('O4', g3['p_corner_c'] - 0.2, g3['p_corner_c'] + 0.9, W(12, 'Two') - 0.2, t1)]
        + passes('c3-good', 0, 9, t0, t1))
    item('caption', W(12, 'Two'), t1 + 0.1, text='2 DEFENDERS · 3 THREATS', sub='every cutter moves behind the defense')

    # ============================================================================= CH4 ATTACKING THROUGH THE CORNERS
    t0 = cut['ch4']
    item('chapter', t0, S(43) + 1.4, n=4, total=NCH, title='ATTACKING THROUGH THE CORNERS', sub='the biggest weakness of the 3-2')
    # V4 (owner review 20 Dec): the corners = the main weakness. High-post catch, the two outside players on the sides drop to
    # the corners (width, clear lanes); the low two protect the paint and cannot also cover both corners -> the defense chooses.
    hs, ho = m['hp-stay'], m['hp-out']
    cut['hp-drift'] = r3(S(44) - 0.25)
    t1 = cut['hp-drift']
    add('04-why', t0, 'hp-stay', RM(t0, t1, [(t0, 0.0), (S(43) + 2.3, 0.0), (t1, 1.1)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1), space(6.85, 1.25, S(43) + 1.5, t1, 0.95), space(-6.85, 1.25, S(43) + 1.6, t1, 0.95),
                           ftext('CORNER', 6.0, 2.7, S(43) + 1.6, t1, 0.42, GOLD), ftext('CORNER', -6.0, 2.7, S(43) + 1.7, t1, 0.42, GOLD)])
    item('caption', S(43) + 1.5, t1 + 0.1, text='THE CORNERS', sub='the biggest weakness of a 3-2 zone')
    t0 = cut['hp-drift']
    cut['hp-lanes'] = r3(S(45) - 0.2)
    t1 = cut['hp-lanes']
    g_in = W(44, 'goes') - 0.15
    g_c = W(44, 'corners') + 0.25
    add('04-hp-drift', t0, 'hp-stay', RM(t0, t1, [(t0, 1.1), (g_in, hs['p_hp'] - 0.05), (W(44, 'Watch') - 0.1, hs['p_hp_c'] + 0.15),
                                                   (g_c, hs['corners'] + 0.05)]),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), dash('O1', 'O5', hs['p_hp'], hs['p_hp_c'], g_in - 0.1, t1, GOLD),
                           ring('O5', W(44, 'high') - 0.1, t1, GOLD, 1.0),
                           route('O2', hs['drift'], hs['corners'], W(44, 'Watch') - 0.1, t1), route('O3', hs['drift'], hs['corners'], W(44, 'Watch') - 0.1, t1)],
        pins([('O5', 'HIGH POST', W(44, 'high') - 0.1, W(44, 'Watch') - 0.1, 'gold'),
              ('O2', 'TO THE CORNER', W(44, 'drop') - 0.1, t1, 'gold'), ('O3', 'TO THE CORNER', W(44, 'drop'), t1, 'gold')]))
    item('caption', S(44), W(44, 'Watch') - 0.1, text='BALL INTO THE HIGH POST')
    item('caption', W(44, 'Watch'), t1 + 0.1, text='SIDE PLAYERS DROP TO THE CORNERS')
    t0 = cut['hp-lanes']
    cut['hp-far'] = r3(S(46) - 0.2)
    t1 = cut['hp-far']
    hold_c = hs['corners'] + 0.05
    add('04-hp-lanes', t0, 'hp-stay', RM(t0, t1, [(t0, hold_c)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1), band(['O3', 'O1', 'O4', 'O2'], W(45, 'wide') - 0.2, t1, GOLD, 0.16),
                           cov('O5', 'O2', W(45, 'lane') - 0.3, t1, GOLD), cov('O5', 'O3', W(45, 'lane') - 0.2, t1, GOLD)],
        pins([('O2', 'OPEN LANE', W(45, 'each') - 0.1, t1, 'gold'), ('O3', 'OPEN LANE', W(45, 'each'), t1, 'gold')]))
    item('caption', S(45), t1 + 0.1, text='WIDTH · CLEAR PASSING LANES', sub='one lane to each corner')
    t0 = cut['hp-far']
    cut['hp-choose'] = r3(S(47) - 0.2)
    t1 = cut['hp-choose']
    add('04-hp-far', t0, 'hp-stay', RM(t0, t1, [(t0, hold_c)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [links(t0, t1), protect(W(46, 'protect') - 0.2, t1),
                           cov('X5', 'O2', W(46, 'five') - 0.4, t1, WHITE), cov('X4', 'O3', W(46, 'five') - 0.3, t1, WHITE),
                           ftext('5+ m', 4.2, 2.75, W(46, 'five') - 0.2, t1, 0.62, WHITE), ftext('5+ m', -4.2, 2.75, W(46, 'five') - 0.1, t1, 0.62, WHITE),
                           ring('X4', W(46, 'low') - 0.1, t1, WHITE, 0.95, True), ring('X5', W(46, 'low'), t1, WHITE, 0.95, True)],
        pins([('X5', 'PAINT', W(46, 'protect') - 0.1, W(46, 'Two', 1) - 0.1, 'white')]))
    item('caption', S(46), W(46, 'Each') - 0.1, text='THE LOW TWO PROTECT THE PAINT', tone='white')
    item('caption', W(46, 'Each'), W(46, 'Two', 1) - 0.1, text='EACH CORNER: 5+ M AWAY', tone='white')
    item('caption', W(46, 'Two', 1), t1 + 0.1, text='2 DEFENDERS · PAINT + 2 CORNERS', sub='they cannot cover all three')
    t0 = cut['hp-choose']
    g2 = W(47, 'If', 1) - 0.15
    cut['c4catch'] = r3(S(13) - 0.25)
    t1 = cut['c4catch']
    add('04-hp-out', t0, 'hp-out', RM(t0, g2, [(t0, ho['choose'] - 0.1), (W(47, 'runs') - 0.25, ho['out'] + 0.1)]
                                         + run(W(47, 'paint') - 0.6, ho['out'] + 0.1, ho['layup_in'] + 0.3, 0.9)),
        [key(t0, CAM_MAIN), key(g2, CAM_MAIN)],
        markers(t0, g2) + [route('X5', ho['out'], ho['out'] + 1.0, W(47, 'runs') - 0.2, g2, WHITE, True),
                           space(0.4, 2.9, W(47, 'paint') - 0.2, g2, 1.0), route('O5', ho['drive'], ho['layup'], W(47, 'paint') - 0.1, g2)],
        pins([('X5', 'RUNS OUT', W(47, 'runs') - 0.1, W(47, 'paint') - 0.1, 'white'), ('O5', 'PAINT OPEN', W(47, 'paint') - 0.1, g2, 'gold')]))
    add('04-hp-stay', g2, 'hp-stay', RM(g2, t1, [(g2, hs['choose'])] + run(g2 + 0.15, hs['choose'], hs['shot_in'] + 0.2,
                                                                          fit_rate(g2 + 0.15, t1 - 0.2, hs['choose'], hs['shot_in'] + 0.2, 0.5, 1.0))),
        [key(g2, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(g2, t1) + [space(6.85, 1.25, W(47, 'corner', 1) - 0.2, t1, 0.95)] + passes('hp-stay', hs['p_corner'] - 0.1, 99, g2, t1, GOLD),
        pins([('X5', 'STAYS INSIDE', g2 + 0.1, W(47, 'corner', 1) - 0.1, 'white'), ('O2', 'CORNER OPEN', W(47, 'corner', 1) - 0.1, t1, 'gold')]))
    item('caption', S(47), W(47, 'If') - 0.1, text='THE DEFENSE MUST CHOOSE')
    item('caption', W(47, 'If'), g2 - 0.05, text='LOW DEFENDER RUNS OUT', sub='the paint opens behind him', tone='white')
    item('caption', g2, t1 + 0.1, text='HE STAYS INSIDE', sub='the corner is open')

    # the corner catch (line 13): one catch, three defensive answers
    t0 = cut['c4catch']
    cut['c4r1'] = r3(S(14) - 0.25)
    t1 = cut['c4r1']
    r1 = m['c4-r1']
    add('04-catch', t0, 'c4-r1', RM(t0, t1, [(t0, 0.3)] + run(W(13, 'corner') - 0.2, 0.3, r1['p_corner_c'] + 0.05, 0.6)),
        [key(t0, CAM_PANEL), key(t1, CAM_PANEL)], markers(t0, t1) + [links(t0, t1), ring('O3', W(13, 'decision') - 0.2, t1, GOLD, 1.0, True)]
        + passes('c4-r1', 0, 1.0, t0, t1))
    p0_ = S(13) + 0.2      # V4: no chapter card here any more (V3 S-READ: after the chapter card); three short items (each read is named in full in its own shot)
    item('point', p0_, t1 + 0.2, heading='Three answers', items=[
        {'text': '1 · Closeout', 'at': r3(p0_ + 0.3)},
        {'text': '2 · Rotation', 'at': r3(p0_ + 0.75)},
        {'text': '3 · Too late', 'at': r3(p0_ + 1.2)}])

    def corner_read(sid, k, play, t0, t1, p0, p1, cams, ov, pn, label, gstart=None, rate=None):
        g = gstart if gstart is not None else S(k) + 0.3
        rt = rate or fit_rate(g, t1 - 0.5, p0, p1, 0.4, 0.9)
        add(sid, t0, play, RM(t0, t1, [(t0, p0)] + run(g, p0, p1, rt)), cams, markers(t0, t1) + ov, pn)
        item('name', t0 + 0.05, min(t1, t0 + 3.2), text=label, tone='gold')

    cut['c4r2'] = r3(S(15) - 0.25)
    t1 = cut['c4r2']
    corner_read('04-r1', 14, 'c4-r1', cut['c4r1'], t1, 0.45, r1['layup_in'] + 0.4, [key(cut['c4r1'], CAM_R), key(t1, CAM_BASE)],
                [links(cut['c4r1'], W(14, 'Shoot')), cov('X4', 'O5', W(14, 'post') - 0.1, W(14, 'drive') - 0.1, GOLD),
                 route('O3', r1['drive'], r1['p_in'], W(14, 'drive') - 0.1, t1), dash('O3', 'O5', r1['p_in'], r1['p_in_c'], W(14, 'inside') - 0.3, t1, GOLD)]
                + passes('c4-r1', 0, 1.0, cut['c4r1'], t1),
                pins([('X5', 'CLOSES OUT', W(14, 'low') - 0.1, W(14, 'post') - 0.1, 'white'), ('O5', 'ALONE WITH ONE', W(14, 'post') - 0.1, W(14, 'Shoot') - 0.1, 'gold'),
                      ('O3', 'LATE? SHOOT', W(14, 'Shoot') - 0.1, W(14, 'drive') - 0.1, 'gold'), ('O3', 'TOO HARD? DRIVE', W(14, 'drive') - 0.1, W(14, 'inside') - 0.3, 'gold'),
                      ('O5', 'INSIDE', W(14, 'inside') - 0.2, t1, 'gold')]), '1 · LOW DEFENDER CLOSES OUT')
    r2 = m['c4-r2']
    cut['c4r3'] = r3(S(16) - 0.25)
    t1 = cut['c4r3']
    corner_read('04-r2', 15, 'c4-r2', cut['c4r2'], t1, 0.45, r2['p_rev_c'] + 0.6, [key(cut['c4r2'], CAM_R), key(t1, CAM_MAIN)],
                [links(cut['c4r2'], t1), space(5.05, 7.0, W(15, 'wing', 1) - 0.1, W(15, 'extra') + 0.6, 0.85),
                 band(['X4', 'X5'], W(15, 'low') - 0.1, W(15, 'wing', 1), WHITE, 0.2)] + passes('c4-r2', 0, 9, cut['c4r2'], t1, GOLD),
                pins([('X3', 'ROTATES DOWN', W(15, 'wing') - 0.1, W(15, 'low') - 0.1, 'white'), ('X5', 'STAYS HOME', W(15, 'low') - 0.1, W(15, 'wing', 1) - 0.1, 'white'),
                      ('O2', 'EXTRA PASS', W(15, 'wing', 1) - 0.1, W(15, 'ball') - 0.1, 'gold'), ('O1', 'REVERSAL', W(15, 'ball') - 0.1, t1, 'gold')]),
                '2 · WING DEFENDER ROTATES DOWN')
    r3_ = m['c4-r3']
    cut['c4move'] = r3(S(17) - 0.25)
    t1 = cut['c4move']
    corner_read('04-r3', 16, 'c4-r3', cut['c4r3'], t1, 0.45, r3_['shot_in'] + 0.4, [key(cut['c4r3'], CAM_R), key(t1, push(CAM_R, 0.95))],
                [links(cut['c4r3'], W(16, 'Catch')), space(6.85, 1.25, W(16, 'open') - 0.2, W(16, 'Catch') + 0.4, 0.9), ring('O5', S(16) + 0.4, W(16, 'open'), GOLD, 0.95)]
                + passes('c4-r3', 0, 1.0, cut['c4r3'], t1),
                pins([('O5', 'SEALS X5', S(16) + 0.4, W(16, 'open') - 0.1, 'gold'), ('X3', 'LATE', W(16, 'time') - 0.2, W(16, 'Catch'), 'white'),
                      ('O3', 'CATCH READY · SHOOT', W(16, 'Catch') - 0.1, t1, 'gold')]), '3 · NOBODY ARRIVES IN TIME')
    # line 17: the others move on the corner catch (read 1 again, slow, routes)
    t0 = cut['c4move']
    cut['ch5'] = r3(S(18) - 1.0)
    t1 = cut['ch5']
    add('04-others', t0, 'c4-r1', RM(t0, t1, [(t0, 0.55)] + run(W(17, 'move') - 0.4, 0.55, r1['p_corner_c'] + 0.9, fit_rate(W(17, 'move') - 0.4, t1 - 0.4, 0.55, r1['p_corner_c'] + 0.9, 0.3, 0.8))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), route('O2', 0.9, 2.3, W(17, 'passer') - 0.2, t1), route('O1', 0.9, 2.3, W(17, 'weak') - 0.2, t1),
                           route('O4', 0.9, 2.3, W(17, 'weak') - 0.1, t1), ring('O5', W(17, 'post') - 0.1, t1, GOLD, 0.95)]
        + passes('c4-r1', 0, 1.0, t0, t1),
        pins([('O2', 'SPACES', W(17, 'passer') - 0.1, t1, 'gold'), ('O5', 'SEALS', W(17, 'post') - 0.1, t1, 'gold'),
              ('O1', 'FILLS', W(17, 'weak') - 0.1, t1, 'gold'), ('O4', 'BEHIND THE DEFENSE', W(17, 'fills') - 0.1, t1, 'gold')]))
    item('caption', S(17), W(17, 'passer') - 0.15, text='ON EVERY CORNER CATCH, THE OTHERS MOVE')   # V3 (S-PANEL): pins take over

    # ================================================================================ CH5 BASELINE AND SHORT CORNER
    t0 = cut['ch5']
    item('chapter', t0, S(18) + 1.4, n=5, total=NCH, title='BASELINE AND SHORT-CORNER MOVEMENT', sub='move behind the zone')
    bl = m['c5-baseline']
    cut['c5cut'] = r3(S(19) - 0.2)
    t1 = cut['c5cut']
    add('05-eyes', t0, 'c5-baseline', RM(t0, t1, [(t0, 0.2)] + run(t0 + 0.3, 0.2, bl['p_wing_c'] - 0.25, 0.7)), [key(t0, CAM_BASE), key(t1, CAM_BASE)],
        markers(t0, t1) + [links(t0, t1), cov('X4', 'O2', W(18, 'watch') - 0.1, t1, WHITE), cov('X5', 'O2', W(18, 'watch'), t1, WHITE),
                           space(0, 0.75, W(18, 'baseline') - 0.2, t1, 0.6, 4.2, 0), ftext('BASELINE', 0, 0.75, W(18, 'baseline'), t1, 0.42, GOLD)]
        + passes('c5-baseline', 0, 1.0, t0, t1),
        pins([('X4', 'EYES ON THE BALL', W(18, 'watch') - 0.1, t1, 'white'), ('X5', 'EYES ON THE BALL', W(18, 'watch'), t1, 'white')]))
    t0 = cut['c5cut']
    cut['c5seal'] = r3(S(20) - 0.2)
    t1 = cut['c5seal']
    p0 = bl['p_wing_c'] - 0.25
    add('05-cut', t0, 'c5-baseline', RM(t0, t1, [(t0, p0)] + run(t0 + 0.2, p0, bl['choose'] + 0.6, fit_rate(t0 + 0.2, W(19, 'choose'), p0, bl['choose'] + 0.6, 0.3, 0.8))),
        [key(t0, CAM_BASE), key(t1, CAM_BASE)],
        markers(t0, t1) + [links(t0, t1), route('O4', bl['cut'], bl['choose'] + 0.8, S(19), t1), space(4.3, 0.95, W(19, 'short') - 0.2, t1, 0.75),
                           ring('X5', W(19, 'choose') - 0.3, t1, WHITE, 0.95, True)],
        pins([('O4', 'BASELINE CUT', S(19) + 0.2, W(19, 'Now') - 0.1, 'gold'), ('X5', 'SHORT CORNER OR POST?', W(19, 'choose') - 0.1, t1, 'white')]))
    t0 = cut['c5seal']
    cut['c5time'] = r3(S(21) - 0.2)
    t1 = cut['c5time']
    p0 = bl['choose'] + 0.6
    add('05-seal', t0, 'c5-baseline', RM(t0, t1, [(t0, p0)] + run(t0 + 0.2, p0, bl['layup_in'] + 0.3, fit_rate(t0 + 0.2, t1 - 0.4, p0, bl['layup_in'] + 0.3, 0.35, 0.8))),
        [key(t0, CAM_BASE), key(t1, push(CAM_BASE, 0.95))],
        markers(t0, t1) + [ring('O5', S(20), t1, GOLD, 1.0), dash('O2', 'O5', bl['p_post'], bl['p_post_c'], W(20, 'catches') - 0.4, t1, GOLD),
                           band(['X4', 'X5'], W(20, 'between') - 0.1, t1, WHITE, 0.16)],
        pins([('O5', 'SEAL', W(20, 'seals') - 0.1, W(20, 'shows') - 0.1, 'gold'), ('O5', 'TARGET', W(20, 'shows') - 0.1, W(20, 'catches') - 0.1, 'gold'),
              ('O5', 'BETWEEN THE LOWS', W(20, 'catches') - 0.1, t1, 'gold')]))
    item('caption', W(20, 'seals') - 0.1, t1 + 0.1, text='SEAL · TARGET · CATCH', sub='between the two low defenders', tone='white')   # V3 (S-READ): the narrated words
    # timing (line 21 first sentence) then spacing (second sentence: the congested version)
    t0 = cut['c5time']
    g2 = W(21, 'And') - 0.15
    cut['ch6'] = r3(S(22) - 1.0)
    t1 = cut['ch6']
    add('05-timing', t0, 'c5-baseline', RM(t0, g2, [(t0, bl['p_wing'] - 0.3)] + run(t0 + 0.3, bl['p_wing'] - 0.3, bl['cut'] + 1.2, fit_rate(t0 + 0.3, g2 - 0.3, bl['p_wing'] - 0.3, bl['cut'] + 1.2, 0.3, 0.7))),
        [key(t0, CAM_BASE), key(g2, CAM_BASE)],
        markers(t0, g2) + [dash('O1', 'O2', bl['p_wing'], bl['p_wing_c'], t0, g2, GOLD), route('O4', bl['cut'], bl['cut'] + 1.6, t0 + 0.4, g2)],
        pins([('O4', 'GO ON THE PASS', W(21, 'Cut') - 0.1, g2, 'gold'), ('X4', 'HEAD TURNS', W(21, 'head') - 0.2, g2, 'white')]))
    cg = m['c9-congest']
    add('05-onebase', g2, 'c9-congest', RM(g2, t1, [(g2, cg['crowd'] - 1.6)] + run(g2 + 0.1, cg['crowd'] - 1.6, cg['crowd'] + 0.3, 0.9)),
        [key(g2, CAM_BASE), key(t1, CAM_BASE)],
        markers(g2, t1) + [ring('O4', W(21, 'space') - 0.4, t1, RED, 0.95), ring('O5', W(21, 'space') - 0.3, t1, RED, 0.95), space(4.2, 1.2, W(21, 'disappears') - 0.2, t1, 1.0, None, 0, RED)],
        pins([('X5', 'GUARDS BOTH', W(21, 'disappears') - 0.1, t1, 'red')]))
    item('caption', g2, t1 + 0.1, text='ONE PLAYER ON THE BASELINE AT A TIME', tone='red')

    # ===================================================================================== CH6 CREATING OVERLOADS
    t0 = cut['ch6']
    item('chapter', t0, S(22) + 1.4, n=6, total=NCH, title='CREATING OVERLOADS', sub='more threats than defenders')
    oa = m['c6-a-short']
    cut['c6a'] = r3(S(23) - 0.2)
    t1 = cut['c6a']
    add('06-overload', t0, 'c6-a-short', RM(t0, t1, [(t0, 0.2)] + run(t0 + 0.3, 0.2, oa['p_wing_c'] + 0.8, 0.9)), [key(t0, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [links(t0, t1), band(['O2', 'O3', 'O4'], W(22, 'Wing') - 0.1, t1, GOLD, 0.22),
                           ring('X3', W(22, 'two') - 0.1, t1, WHITE, 0.95, True), ring('X5', W(22, 'two'), t1, WHITE, 0.95, True)]
        + passes('c6-a-short', 0, 1.0, t0, t1),
        pins([('O2', 'WING', W(22, 'Wing') - 0.1, t1, 'gold'), ('O3', 'CORNER', W(22, 'corner') - 0.1, t1, 'gold'), ('O4', 'SHORT CORNER', W(22, 'short') - 0.1, t1, 'gold')]))
    item('caption', W(22, 'Three'), t1 + 0.1, text='3 THREATS · 2 DEFENDERS')
    t0 = cut['c6a']
    gb = W(23, 'If', 1) - 0.2
    p0 = oa['p_corner'] - 0.2
    add('06-short', t0, 'c6-a-short', RM(t0, gb, [(t0, p0)] + run(t0 + 0.15, p0, oa['shot_in'] - 0.3, fit_rate(t0 + 0.15, gb - 0.1, p0, oa['shot_in'] - 0.3, 0.6, 1.0))),
        [key(t0, CAM_R), key(gb, CAM_R)],
        markers(t0, gb) + [space(4.3, 0.95, W(23, 'short') - 0.3, gb, 0.8)] + passes('c6-a-short', p0, 9, t0, gb, GOLD),
        pins([('X5', 'TAKES THE CORNER', S(23) + 0.2, W(23, 'short') - 0.1, 'white'), ('O4', 'OPEN', W(23, 'short') - 0.1, gb, 'gold')]))
    ob = m['c6-b-wing']
    cut['c6c'] = r3(S(24) - 0.2)
    t1 = cut['c6c']
    add('06-wing', gb, 'c6-b-wing', RM(gb, t1, [(gb, p0)] + run(gb + 0.1, p0, ob['shot_in'] - 0.2, fit_rate(gb + 0.1, t1 - 0.1, p0, ob['shot_in'] - 0.2, 0.6, 1.0))),
        [key(gb, CAM_R), key(t1, CAM_R)],
        markers(gb, t1) + [space(5.05, 7.0, W(23, 'wing', 1) - 0.2, t1, 0.85)] + passes('c6-b-wing', p0, 9, gb, t1, GOLD),
        pins([('X3', 'HELPS DOWN', W(23, 'helps') - 0.2, W(23, 'wing', 1) - 0.1, 'white'), ('O2', 'OPEN', W(23, 'wing', 1) - 0.1, t1, 'gold')]))
    t0 = cut['c6c']
    cut['ch7'] = r3(S(25) - 1.0)
    t1 = cut['ch7']
    oc = m['c6-c-reverse']
    p0 = oc['p_corner'] - 0.2
    add('06-reverse', t0, 'c6-c-reverse', RM(t0, t1, [(t0, p0)] + run(t0 + 0.2, p0, oc['p_rev2_c'] + 0.9, fit_rate(t0 + 0.2, t1 - 0.2, p0, oc['p_rev2_c'] + 0.9, 0.5, 1.0))),
        [key(t0, CAM_R), key(W(24, 'weak') - 0.4, CAM_R), key(W(24, 'weak') + 0.4, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), space(-5.0, 6.9, W(24, 'weak') - 0.2, W(24, 'Reverse') + 1.2, 1.2), ftext('EMPTY', -5.0, 5.4, W(24, 'empty') - 0.2, W(24, 'Reverse') + 1.2, 0.45, GOLD)]
        + passes('c6-c-reverse', p0, 99, t0, t1, GOLD),
        pins([('X5', 'CORNER', W(24, 'adjusts') - 0.2, W(24, 'weak') - 0.1, 'white'), ('X4', 'SHORT CORNER', W(24, 'adjusts'), W(24, 'weak') - 0.1, 'white'),
              ('X1', 'WING', W(24, 'adjusts') + 0.2, W(24, 'weak') - 0.1, 'white'), ('O5', 'REVERSE', W(24, 'Reverse') - 0.1, t1, 'gold')]))
    item('caption', S(24), W(24, 'Reverse') - 0.1, text='THE DEFENSE ADJUSTS WELL', sub='the overload still did its job', tone='white')
    item('caption', W(24, 'Reverse'), t1 + 0.1, text='REVERSE THE BALL')

    # ===================================================================================== CH7 HIGH-POST OCCUPATION
    t0 = cut['ch7']
    item('chapter', t0, S(25) + 1.4, n=7, total=NCH, title='HIGH-POST OCCUPATION', sub='behind the top three')
    h1 = m['c7-r1']
    cut['c7reads'] = r3(S(26) - 0.2)
    t1 = cut['c7reads']
    add('07-flash', t0, 'c7-r1', RM(t0, t1, [(t0, 0.15)] + run(S(25) + 0.1, 0.15, h1['face'] + 0.15, fit_rate(S(25) + 0.1, W(25, 'Catch'), 0.15, h1['face'] + 0.15, 0.4, 0.8))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), band(['X2', 'X1', 'X3'], S(25), W(25, 'lines'), WHITE, 0.2), route('O5', h1['flash'], h1['p_hp'] + 0.5, S(25), t1),
                           space(0.15, 5.2, W(25, 'between') - 0.2, t1, 0.8)] + passes('c7-r1', 0, 1.6, t0, t1, GOLD),
        pins([('O5', 'BETWEEN THE LINES', W(25, 'between') - 0.1, W(25, 'Catch') - 0.1, 'gold'), ('O5', 'FACE THE RIM', W(25, 'Catch'), t1, 'gold')]))
    # three reads
    t0 = cut['c7reads']
    ga, gb_, gc = W(26, 'If') - 0.15, W(26, 'If', 1) - 0.15, W(26, 'If', 2) - 0.15
    add('07-read0', t0, 'c7-r1', RM(t0, ga, [(t0, h1['face'] + 0.15)]), [key(t0, CAM_MAIN), key(ga, CAM_MAIN)],
        markers(t0, ga) + [ring('X4', t0 + 0.2, ga, WHITE, 0.95, True), ring('X5', t0 + 0.3, ga, WHITE, 0.95, True)])
    item('caption', S(26), ga, text='READ THE LOW DEFENDERS')
    add('07-r1', ga, 'c7-r1', RM(ga, gb_, [(ga, h1['p_hp'] - 0.1)] + run(ga + 0.05, h1['p_hp'] - 0.1, h1['layup_in'] + 0.2, fit_rate(ga + 0.05, gb_ - 0.05, h1['p_hp'] - 0.1, h1['layup_in'] + 0.2, 0.8, 1.1))),
        [key(ga, CAM_MAIN), key(gb_, CAM_MAIN)],
        markers(ga, gb_) + [route('O3', h1['p_hp'], h1['p_base_c'] + 0.3, ga + 0.3, gb_)] + passes('c7-r1', h1['p_base'] - 0.1, 99, ga, gb_, GOLD),
        pins([('X5', 'STEPS UP', ga + 0.1, gb_, 'white'), ('O3', 'BASELINE', W(26, 'baseline') - 0.1, gb_, 'gold')]))
    h2 = m['c7-r2']
    add('07-r2', gb_, 'c7-r2', RM(gb_, gc, [(gb_, h2['p_hp_c'] - 0.2)] + run(gb_ + 0.05, h2['p_hp_c'] - 0.2, h2['shot_in'] - 0.2, fit_rate(gb_ + 0.05, gc - 0.05, h2['p_hp_c'] - 0.2, h2['shot_in'] - 0.2, 0.8, 1.1))),
        [key(gb_, CAM_MAIN), key(gc, CAM_MAIN)],
        markers(gb_, gc) + passes('c7-r2', h2['p_kick'] - 0.1, 99, gb_, gc, GOLD),
        pins([('X3', 'SINKS', gb_ + 0.1, gc, 'white'), ('O2', 'SHOOTER', W(26, 'shooter') - 0.2, gc, 'gold')]))
    h3 = m['c7-r3']
    cut['c7deny'] = r3(S(27) - 0.2)
    t1 = cut['c7deny']
    add('07-r3', gc, 'c7-r3', RM(gc, t1, [(gc, h3['p_hp_c'] - 0.1)] + run(gc + 0.05, h3['p_hp_c'] - 0.1, h3['shot_in'] + 0.3, fit_rate(gc + 0.05, t1 - 0.1, h3['p_hp_c'] - 0.1, h3['shot_in'] + 0.3, 0.7, 1.05))),
        [key(gc, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(gc, t1) + [space(0.25, 4.0, gc + 0.2, W(26, 'space') + 0.8, 0.8), route('O5', h3['attack'], h3['shot'], gc + 0.3, t1)],
        pins([('O5', 'ATTACK THE SPACE', W(26, 'nobody') - 0.1, t1, 'gold'), ('X4', 'STAYS HOME', gc + 0.1, W(26, 'attack') - 0.1, 'white')]))
    item('caption', ga, gb_ - 0.05, text='LOW DEFENDER STEPS UP', sub='baseline behind him')
    item('caption', gb_, gc - 0.05, text='WEAK SIDE SINKS', sub='find the shooter')
    item('caption', gc, t1 + 0.1, text='NOBODY COMES', sub='attack the space')
    t0 = cut['c7deny']
    cut['ch8'] = r3(S(48) - 1.0)
    t1 = cut['ch8']
    dn = m['c7-deny']
    add('07-deny', t0, 'c7-deny', RM(t0, t1, [(t0, 0.2)] + run(t0 + 0.3, 0.2, dn['shot_in'] + 0.3, fit_rate(t0 + 0.3, t1 - 0.2, 0.2, dn['shot_in'] + 0.3, 0.5, 0.9))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [route('X1', dn['drop'], dn['drop'] + 1.0, W(27, 'drops') - 0.3, t1, WHITE, True), ring('X1', W(27, 'top') - 0.1, t1, WHITE, 0.95, True),
                           space(-2.3, 8.55, W(27, 'perimeter') - 0.3, t1, 0.85)],
        pins([('X1', 'DROPS', W(27, 'drops') - 0.1, t1, 'white'), ('O5', 'FLASH GONE', W(27, 'flash') - 0.1, t1, 'red'), ('O1', 'OPEN', W(27, 'perimeter') - 0.1, t1, 'gold')]))
    item('caption', S(27), t1 + 0.1, text='WATCH THE TOP DEFENDER', sub='his position decides the high post', tone='white')

    # ======================================================================= CH8 SCREENING THE LOW DEFENDER (V4, new)
    # owner review 20 Dec: screen the low defender who owns the corner. No rotation -> corner three. A top-line defender
    # drops to the corner -> the wing is empty, the other inside player flashes to the high post, X1 must choose (2 reads).
    t0 = cut['ch8']
    item('chapter', t0, S(48) + 1.4, n=8, total=NCH, title='SCREENING THE LOW DEFENDER', sub='make the zone choose')
    so, sd, st = m['scr-open'], m['scr-drop'], m['scr-stay']
    cut['sc-screen'] = r3(S(49) - 0.2)
    t1 = cut['sc-screen']
    add('08-setup', t0, 'scr-open', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_R), key(t1, push(CAM_R, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1), ring('X5', W(48, 'low') - 0.1, t1, WHITE, 0.95, True), space(6.85, 1.25, W(48, 'corner') - 0.3, t1, 0.9),
                           cov('X5', 'O3', W(48, 'owns') - 0.2, t1, WHITE)],
        pins([('O2', 'BALL ON THE WING', W(48, 'ball') - 0.1, W(48, 'low') - 0.1, 'gold'), ('X5', 'OWNS THE CORNER', W(48, 'owns') - 0.1, t1, 'white')]))
    item('caption', S(48) + 1.5, t1 + 0.1, text='THE LOW DEFENDER OWNS THE CORNER', tone='white')
    t0 = cut['sc-screen']
    cut['sc-open'] = r3(S(50) - 0.2)
    t1 = cut['sc-open']
    add('08-screen', t0, 'scr-open', RM(t0, t1, [(t0, 0.1), (W(49, 'screens') + 0.2, so['screen'] + 0.1), (W(49, 'corner') + 0.15, so['p_corner_c'] - 0.2)]),
        [key(t0, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [route('O4', 0.2, so['screen'], W(49, 'inside') - 0.2, t1), ring('O4', W(49, 'screens') - 0.1, t1, GOLD, 0.95),
                           ring('X5', W(49, 'screens'), t1, WHITE, 0.95, True)] + passes('scr-open', 0, 9, t0, t1, GOLD),
        pins([('O4', 'SCREEN', W(49, 'screens') - 0.1, W(49, 'just') - 0.15, 'gold'), ('X5', 'HELD BY THE SCREEN', W(49, 'just') - 0.1, t1, 'white')]))
    item('caption', S(49), t1 + 0.1, text='SCREEN THE CORNER DEFENDER', sub='just before the pass to the corner')
    t0 = cut['sc-open']
    cut['sc-rot'] = r3(S(51) - 0.2)
    t1 = cut['sc-rot']
    add('08-open', t0, 'scr-open', RM(t0, t1, [(t0, so['p_corner_c'] - 0.2)] + run(t0 + 0.2, so['p_corner_c'] - 0.2, so['shot_in'] + 0.3,
                                                                                  fit_rate(t0 + 0.2, t1 - 0.3, so['p_corner_c'] - 0.2, so['shot_in'] + 0.3, 0.5, 1.0))),
        [key(t0, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [space(6.85, 1.25, t0 + 0.1, W(50, 'Catch') + 0.3, 0.95)],
        pins([('X5', 'STUCK', t0 + 0.1, t1, 'white'), ('O3', 'WIDE OPEN', W(50, 'wide') - 0.1, t1, 'gold')]))
    item('caption', S(50), t1 + 0.1, text='NOBODY ROTATES', sub='open corner three')
    t0 = cut['sc-rot']
    cut['sc-choose'] = r3(S(52) - 0.2)
    t1 = cut['sc-choose']
    add('08-rotate', t0, 'scr-drop', RM(t0, t1, [(t0, sd['p_corner'] - 0.3), (S(51) + 0.3, sd['p_corner'] - 0.1), (W(51, 'corner') + 0.3, sd['rotate'] + 0.85),
                                                (W(51, 'other') - 0.2, sd['rotate'] + 0.95), (W(51, 'post') + 0.25, sd['choose'])]),
        [key(t0, CAM_R), key(W(51, 'other') - 0.3, CAM_R), key(W(51, 'other') + 0.5, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + passes('scr-drop', 0, sd['p_corner'] + 0.1, t0, t1)
        + [route('X3', sd['rotate'], sd['rotate'] + 1.0, W(51, 'drop') - 0.2, t1, WHITE, True), space(5.05, 7.0, W(51, 'empty') - 0.3, t1, 0.9),
           route('O5', sd['flash'], sd['choose'] + 0.1, W(51, 'flashes') - 0.3, t1)],
        pins([('X3', 'DROPS TO THE CORNER', W(51, 'drop') - 0.1, W(51, 'empty') - 0.1, 'white'), ('O2', 'WING EMPTY', W(51, 'empty') - 0.1, t1, 'gold'),
              ('O5', 'HIGH POST', W(51, 'post') - 0.2, t1, 'gold')]))
    item('caption', S(51), W(51, 'Then') - 0.1, text='A TOP DEFENDER DROPS TO THE CORNER', tone='white')
    item('caption', W(51, 'Then'), t1 + 0.1, text='WING EMPTY · FLASH TO THE HIGH POST')
    t0 = cut['sc-choose']
    cut['sc-drop'] = r3(S(53) - 0.2)
    t1 = cut['sc-drop']
    add('08-choose', t0, 'scr-drop', RM(t0, t1, [(t0, sd['choose'])]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X1', W(52, 'middle') - 0.1, t1, WHITE, 1.0, True),
                           cov('X1', 'O5', W(52, 'high') - 0.2, t1, GOLD), cov('X1', 'O2', W(52, 'shooter') - 0.3, t1, GOLD)],
        pins([('X1', 'TWO THREATS', W(52, 'middle') - 0.1, W(52, 'high') - 0.2, 'white'), ('O5', 'HIGH POST', W(52, 'high') - 0.1, t1, 'gold'),
              ('O2', 'SHOOTER', W(52, 'shooter') - 0.2, t1, 'gold')]))
    item('caption', S(52), t1 + 0.1, text='ONE DEFENDER · TWO THREATS', sub='he cannot guard both')
    t0 = cut['sc-drop']
    cut['sc-stay'] = r3(S(54) - 0.2)
    t1 = cut['sc-stay']
    add('08-drop', t0, 'scr-drop', RM(t0, t1, [(t0, sd['choose'])] + run(t0 + 0.2, sd['choose'], sd['shot_in'] + 0.2,
                                                                        fit_rate(t0 + 0.2, t1 - 0.2, sd['choose'], sd['shot_in'] + 0.2, 0.5, 1.0))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [route('X1', sd['choose'], sd['choose'] + 0.6, t0 + 0.1, t1, WHITE, True)] + passes('scr-drop', sd['p_back'] - 0.1, 99, t0, t1, GOLD),
        pins([('X1', 'PROTECTS THE HIGH POST', t0 + 0.1, W(53, 'pass') - 0.1, 'white'), ('O2', 'OPEN SHOT', W(53, 'pass') - 0.1, t1, 'gold')]))
    item('caption', S(53), t1 + 0.1, text='READ 1 · HE DROPS', sub='back to the wing: open shot')
    t0 = cut['sc-stay']
    cut['sc-sum'] = r3(S(55) - 0.2)
    t1 = cut['sc-sum']
    add('08-stay', t0, 'scr-stay', RM(t0, t1, [(t0, st['choose'])] + run(t0 + 0.2, st['choose'], st['shot_in'] + 0.2,
                                                                        fit_rate(t0 + 0.2, t1 - 0.2, st['choose'], st['shot_in'] + 0.2, 0.5, 1.0))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [route('X1', st['choose'], st['choose'] + 0.7, t0 + 0.1, t1, WHITE, True)] + passes('scr-stay', st['p_hp2'] - 0.1, 99, t0, t1, GOLD),
        pins([('X1', 'STAYS WITH THE SHOOTER', t0 + 0.1, W(54, 'hit') - 0.1, 'white'), ('O5', 'CATCH · FACE · SCORE', W(54, 'hit') - 0.1, t1, 'gold')]))
    item('caption', S(54), t1 + 0.1, text='READ 2 · HE STAYS', sub='hit the high post')
    t0 = cut['sc-sum']
    cut['ch9'] = r3(S(28) - 1.0)
    t1 = cut['ch9']
    add('08-sum', t0, 'scr-drop', RM(t0, t1, [(t0, sd['choose'])]), [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1), cov('X1', 'O5', t0 + 0.1, t1, GOLD), cov('X1', 'O2', t0 + 0.1, t1, GOLD), ring('X1', t0 + 0.1, t1, WHITE, 1.0)])
    item('point', t0 + 0.1, t1 + 0.2, heading='Screen the low defender', items=[
        {'text': 'Nobody rotates · corner three', 'at': r3(t0 + 0.3)},
        {'text': 'He drops · the wing shoots', 'at': r3(W(55, 'choose') - 0.1)},
        {'text': 'He stays · the high post scores', 'at': r3(W(55, 'Every') - 0.1)}])

    # =============================================================================== CH9 BALL REVERSAL AND SKIP PASSES
    t0 = cut['ch9']
    item('chapter', t0, S(28) + 1.4, n=9, total=NCH, title='BALL REVERSAL AND SKIP PASSES', sub='the weak side is the thinnest')
    sk = m['c8-skip']
    cut['c8late'] = r3(S(29) - 0.2)
    t1 = cut['c8late']
    p0 = 0.3
    add('08-skip', t0, 'c8-skip', RM(t0, t1, [(t0, p0)] + run(S(28) - 0.1, p0, sk['shot_in'] + 0.2, fit_rate(S(28) - 0.1, t1 - 0.2, p0, sk['shot_in'] + 0.2, 0.6, 1.0))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, W(28, 'skip') + 0.5), band(['O2', 'O3', 'O4'], S(28), W(28, 'shift') + 0.4, GOLD, 0.2),
                           prev(DEF, sk['p_corner'], sk['shift'] + 0.3, W(28, 'shift') - 0.2, W(28, 'reversal') - 0.2),
                           space(-5.05, 7.0, W(28, 'reversal') - 0.3, W(28, 'way') + 0.4, 1.1), route('X2', sk['p_skip'], sk['p_skip_c'] + 0.4, W(28, 'close') - 0.4, t1, WHITE, True),
                           route('O5', sk['drive'], sk['p_kick'], W(28, 'Attack') - 0.2, t1)] + passes('c8-skip', 0, 99, t0, t1, GOLD),
        pins([('X2', 'LONG CLOSEOUT', W(28, 'close') - 0.1, W(28, 'Attack') - 0.1, 'white'), ('O5', 'ATTACK IT', W(28, 'Attack') - 0.1, W(28, 'move') - 0.1, 'gold'),
              ('O1', 'MOVE IT AGAIN', W(28, 'move') - 0.1, t1, 'gold')]))
    item('caption', S(28), W(28, 'reversal') - 0.1, text='OVERLOAD · SHIFT', tone='white')
    item('caption', W(28, 'reversal'), W(28, 'Attack') - 0.1, text='REVERSAL OR SKIP', sub='the weak-side wing closes out a long way')
    item('caption', W(28, 'Attack'), t1 + 0.1, text='SHOOT · DRIVE · MOVE IT AGAIN')
    t0 = cut['c8late']
    cut['ch10'] = r3(S(30) - 1.0)
    t1 = cut['ch10']
    lt = m['c8-late']
    p0 = lt['p_back_c'] + 0.2
    add('08-late', t0, 'c8-late', RM(t0, t1, [(t0, p0)] + run(t0 + 0.3, p0, lt['steal'] + 1.2, fit_rate(t0 + 0.3, t1 - 0.3, p0, lt['steal'] + 1.2, 0.5, 1.0))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), route('X2', lt['p_back_c'] + 0.6, lt['p_skip'], t0 + 0.4, t1, WHITE, True),
                           dash('O2', 'X2', lt['p_skip'], lt['p_skip_c'], W(29, 'late') - 0.6, t1, RED)],
        pins([('O2', 'HOLDS TOO LONG', W(29, 'only') - 0.3, W(29, 'late') - 0.2, 'red'), ('X2', 'RECOVERED', W(29, 'receiver') - 0.1, W(29, 'turnover') - 0.2, 'white'),
              ('X2', 'STEAL', W(29, 'turnover') - 0.2, t1, 'red')]))
    item('caption', S(29), W(29, 'late') - 0.1, text='LANE CLEAR · RECEIVER READY', sub='not every skip is a good pass', tone='white')
    item('badge', W(29, 'late') - 0.1, t1, text='LATE SKIP · TURNOVER', tone='red')

    # ===================================================================================== CH10 COMMON MISTAKES
    t0 = cut['ch10']
    item('chapter', t0, S(30) + 1.3, n=10, total=NCH, title='COMMON MISTAKES', sub='incorrect versus correct')

    def fix_word(k):
        """first word of the fix sentence (after the inserted pause)"""
        ws = L[k]
        gaps = [(ws[i + 1]['start'] - ws[i]['end'], i + 1) for i in range(len(ws) - 1)]
        return ws[max(gaps)[1]]['start']

    MIS = [
        # line, mistake label, (play, p0, p1, ov-fn), fix label, (play, p0, p1)
        (30, 'PASSING ONLY AROUND THE OUTSIDE', ('c3-bad', 1.0, 7.8), 'INSIDE OR BEHIND THE ZONE', ('c4-r1', m['c4-r1']['p_in'] - 0.9, m['c4-r1']['layup_in'] + 0.2)),
        (31, 'EMPTY CORNERS', ('c3-bad', 3.0, 6.0), 'FILL THE CORNERS', ('c3-good', 1.8, m['c3-good']['p_corner_c'] + 1.0)),
        (32, 'STANDING STILL INSIDE', ('c3-bad', 4.0, 7.0), 'SEAL · FLASH · DUCK IN', ('c5-baseline', m['c5-baseline']['choose'] + 0.4, m['c5-baseline']['p_post_c'] + 0.4)),
        (33, 'SAME BASELINE SPOT', ('c9-congest', 1.2, m['c9-congest']['crowd'] + 0.5), 'ONE AT A TIME', ('c5-baseline', 1.0, m['c5-baseline']['choose'] + 0.6)),
        (34, 'FORCING PASSES · CLOSED LANES', ('c9-forced', 0.4, m['c9-forced']['steal'] + 0.9), 'MOVE THE BALL · THE LANE OPENS', ('c6-c-reverse', m['c6-c-reverse']['p_back'] - 0.2, m['c6-c-reverse']['p_rev2_c'] + 0.4)),
        (35, 'MOVING WITHOUT A THREAT', ('c9-nothreat', 0.4, 3.6), 'EVERY CUT MAKES A DEFENDER DECIDE', ('g3', 0.3, m['g3']['p_hp_c'] + 0.3)),
        (36, 'IGNORING THE WEAK SIDE', ('c8-late', m['c8-late']['p_back_c'] - 0.2, m['c8-late']['p_back_c'] + 2.3), 'LOOK THERE AFTER EVERY SHIFT', ('c8-skip', m['c8-skip']['p_back'] + 0.4, m['c8-skip']['p_skip_c'] + 0.6)),
        (37, 'THE FIRST CONTESTED SHOT', ('c9-early', 0.3, m['c9-early']['rim'] + 0.3), 'ONE MORE PASS', ('c6-b-wing', m['c6-b-wing']['p_corner'] - 0.1, m['c6-b-wing']['shot_in'] - 0.1)),
    ]
    MIS_OV = {
        30: lambda a, b: passes('c3-bad', 0, 9, a, b, RED) + [ring('X4', a + 0.3, b, RED, 0.95), ring('X5', a + 0.3, b, RED, 0.95)],
        31: lambda a, b: [space(6.85, 1.25, a + 0.2, b, 0.85, None, 0, RED), space(-6.85, 1.25, a + 0.3, b, 0.85, None, 0, RED)],
        32: lambda a, b: [ring('O5', a + 0.2, b, RED, 0.95, True)],
        33: lambda a, b: [ring('O4', a + 0.6, b, RED, 0.95), ring('O5', a + 0.6, b, RED, 0.95)],
        34: lambda a, b: [dash('O2', 'X5', m['c9-forced']['p_force'], m['c9-forced']['p_force_c'], a, b, RED), ring('X5', a + 0.2, b, RED, 0.95)],
        35: lambda a, b: [route('O4', 0.4, 3.0, a + 0.1, b, RED), route('O5', 0.6, 2.6, a + 0.1, b, RED)],
        36: lambda a, b: [space(-5.05, 7.0, a + 0.2, b, 1.1, None, 0, RED)],
        37: lambda a, b: [ring('X3', a + 0.2, b, RED, 0.95)],
    }
    FIX_OV = {
        30: lambda a, b: [dash('O3', 'O5', m['c4-r1']['p_in'], m['c4-r1']['p_in_c'], a, b, GOLD)],
        31: lambda a, b: [ring('O3', a + 0.1, b, GOLD, 0.95), ring('O4', a + 0.1, b, GOLD, 0.95)],
        32: lambda a, b: [ring('O5', a + 0.1, b, GOLD, 0.95)],
        33: lambda a, b: [route('O4', m['c5-baseline']['cut'], m['c5-baseline']['choose'] + 0.6, a + 0.1, b)],
        34: lambda a, b: passes('c6-c-reverse', m['c6-c-reverse']['p_back'] - 0.3, 99, a, b, GOLD),
        35: lambda a, b: [route('O4', m['g3']['cut'], m['g3']['p_hp_c'] + 0.3, a + 0.1, b), route('O5', m['g3']['flash'], m['g3']['p_hp'], a + 0.1, b)],
        36: lambda a, b: passes('c8-skip', m['c8-skip']['p_skip'] - 0.1, m['c8-skip']['p_skip'] + 0.1, a, b, GOLD),
        37: lambda a, b: passes('c6-b-wing', m['c6-b-wing']['p_extra'] - 0.1, 99, a, b, GOLD),
    }
    nxt = {k: (S(k + 1) - 0.2 if k < 37 else Ee(37) + 0.35) for k in range(30, 38)}
    ct = cut['ch10']
    for k, mlabel, (mp, m0, m1), flabel, (fp, f0, f1) in MIS:
        gf = r3(fix_word(k) - 0.15)
        t1 = r3(nxt[k])
        a = ct
        rt = fit_rate(a + 0.1, gf - 0.05, m0, m1, 0.5, 1.05)
        add(f'09-m{k}', a, mp, RM(a, gf, [(a, m0)] + run(a + 0.1, m0, m1, rt)), [key(a, CAM_MAIN), key(gf, CAM_MAIN)],
            markers(a, gf) + MIS_OV[k](a, gf))
        item('verdict', a + 0.05, gf, kind='mistake', label=f'MISTAKE #{k - 29}', hold=1.4)
        item('caption', a + 0.35, gf, text=mlabel, sub='incorrect', tone='red')   # V3: sub line kept (SYS-5: bold 700, same red)
        rt = fit_rate(gf + 0.1, t1 - 0.05, f0, f1, 0.5, 1.05)
        add(f'09-f{k}', gf, fp, RM(gf, t1, [(gf, f0)] + run(gf + 0.1, f0, f1, rt)), [key(gf, CAM_MAIN), key(t1, CAM_MAIN)],
            markers(gf, t1) + FIX_OV[k](gf, t1))
        item('verdict', gf + 0.05, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gf + 0.35, t1 + (0.1 if k < 37 else -0.1), text=flabel, sub='correct', tone='gold')
        ct = t1
    cut['ch11'] = r3(ct)

    # ============================================================================= CH11 COMPLETE GAME SITUATIONS
    t0 = cut['ch11']
    item('chapter', t0, t0 + 2.0, n=11, total=NCH, title='COMPLETE GAME SITUATIONS', sub='game speed, then the key decisions')
    G = [('g1', 38, 'POSSESSION 1', 'corner catch → interior finish'), ('g2', 39, 'POSSESSION 2', 'overload → weak-side reversal'),
         ('g3', 40, 'POSSESSION 3', 'baseline cut + high-post flash')]
    REPLAY = {
        'g1': (m['g1']['p_corner'] - 0.3, m['g1']['layup_in'] + 0.3),
        'g2': (m['g2']['p_back'] - 0.2, m['g2']['shot_in'] + 0.1),
        'g3': (m['g3']['flash'] - 0.1, m['g3']['layup_in'] + 0.3),
    }
    LIVE = {'g1': m['g1']['p2'] - 0.4, 'g2': 1.0, 'g3': 0.0}
    REP_OV = {
        'g1': lambda a, b: [ring('X5', a + 0.4, b, WHITE, 0.95), ring('O5', a + 0.8, b, GOLD, 0.95), dash('O3', 'O5', m['g1']['p_in'], m['g1']['p_in_c'], a, b, GOLD)],
        'g2': lambda a, b: [band(['O2', 'O3', 'O4'], a, a + 2.0, GOLD, 0.2), space(-5.05, 7.0, a + 1.5, b, 1.0)] + passes('g2', m['g2']['p_back'] - 0.1, 99, a, b, GOLD),
        'g3': lambda a, b: [route('O4', m['g3']['cut'], m['g3']['p_base_c'], a + 0.2, b), route('O5', m['g3']['flash'], m['g3']['p_hp'] + 0.4, a + 0.2, b),
                            ring('X5', a + 1.0, b, WHITE, 0.95, True), dash('O5', 'O4', m['g3']['p_base'], m['g3']['p_base_c'], a, b, GOLD)],
    }
    REP_PIN = {
        'g1': lambda k, b: [('X5', 'PULLED OUT', W(k, 'pulls') - 0.1, b, 'white'), ('O5', 'INSIDE · LAYUP', W(k, 'inside') - 0.2, b, 'gold')],
        'g2': lambda k, b: [('O1', 'REVERSAL', W(k, 'reversal') - 0.2, b, 'gold'), ('O5', 'OPEN SHOOTER', W(k, 'open') - 0.1, b, 'gold')],
        'g3': lambda k, b: [('X5', 'STEPS UP', W(k, 'steps') - 0.2, b, 'white'), ('O4', 'SCORES BEHIND HIM', W(k, 'scores') - 0.2, b, 'gold')],
    }
    prev_end = Ee(37) + 0.35
    for gid, k, lab, sub in G:
        live0 = r3(prev_end)
        rep0 = r3(S(k) - 0.35)
        rep1 = r3(Ee(k) + 0.3) if gid != 'g3' else r3(S(41) - 0.35)
        pl0 = LIVE[gid]
        pl1 = min(PL[gid]['duration'] - 0.05, pl0 + (rep0 - live0 - 0.25))
        add(f'10-{gid}-live', live0, gid, RM(live0, rep0, [(live0, pl0)] + run(live0 + 0.25, pl0, pl1, 1.0)), [key(live0, CAM_MAIN), key(rep0, CAM_MAIN)],
            markers(live0, rep0) + [links(live0, rep0)])
        item('badge', live0 + (2.1 if gid == 'g1' else 0.1), rep0, text=lab + ' · GAME SPEED', tone='white')
        r0, r1 = REPLAY[gid]
        rt = fit_rate(rep0 + 0.25, rep1 - 0.3, r0, r1, 0.4, 1.0)
        cams = [key(rep0, CAM_R if gid == 'g1' else (CAM_MAIN if gid == 'g2' else CAM_BASE)), key(rep1, CAM_R if gid == 'g1' else (CAM_MAIN if gid == 'g2' else CAM_BASE))]
        add(f'10-{gid}-replay', rep0, gid, RM(rep0, rep1, [(rep0, r0)] + run(rep0 + 0.25, r0, r1, rt)), cams,
            markers(rep0, rep1) + [links(rep0, rep1)] + REP_OV[gid](rep0, rep1), pins(REP_PIN[gid](k, rep1)))
        item('badge', rep0 + 0.05, rep1, text=lab + ' · REPLAY', tone='gold')
        item('caption', rep0 + 0.3, rep1, text=lab, sub=sub)
        prev_end = rep1
    cut['summary'] = r3(S(41) - 0.35)

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(Ee(42) + 0.6)
    t1 = cut['outro']
    add('11-summary', t0, 'c1-shift', RM(t0, t1, [(t0, 0.6)] + run(t0 + 0.3, 0.6, min(c['end'] - 0.1, 0.6 + (t1 - t0 - 0.3) * 0.55), 0.55)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links(t0, t1, hull=True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='ATTACKING THE 3-2 ZONE', items=[
        {'text': 'STRETCH THE LOW DEFENDERS', 'at': r3(W(41, 'Stretch') - 0.1)},
        {'text': 'OCCUPY CORNERS AND BASELINE', 'at': r3(W(41, 'Occupy') - 0.1)},
        {'text': 'CREATE MULTIPLE THREATS', 'at': r3(W(41, 'Create') - 0.1)},
        {'text': 'MOVE BEHIND THE DEFENSE', 'at': r3(W(41, 'Move') - 0.1)},
        {'text': 'READ THE ROTATIONS', 'at': r3(W(41, 'Read') - 0.1)},
        {'text': 'ATTACK THE ADVANTAGE', 'at': r3(W(41, 'attack') - 0.1)}])
    add('12-end', t1, 'c1-shift', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)] + [cut['summary']]
    for n in range(1, NCH + 1):
        item('tag', chs[n - 1] + 2.0, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': '3-2 ZONE X1–X5'})
    item('bug', W(0, 'Not') + 0.4, cut['outro'])
    item('progress', W(0, 'Not'), cut['outro'], marks=[r3(x) for x in chs[1:NCH]], end=r3(cut['outro']))
    for s in shots:
        s.pop('_end', None)
    # V3 (S-CONTRAST): no player pins under a chapter card (dimmed pins at 1.5-1.9:1); they appear when the card has gone
    for ch in [x for x in learn if x['type'] == 'chapter']:
        for s in shots:
            for o in s['screen']:
                if o.get('type') == 'pin' and s['at'] + o['from'] < ch['to'] and s['at'] + o['to'] > ch['from']:
                    o['from'] = r3(max(o['from'], ch['to'] + 0.1 - s['at']))
            s['screen'] = [o for o in s['screen'] if o.get('type') != 'pin' or o['to'] - o['from'] >= 0.6]
    # V3 (S-CONTRAST 01-compare): the chapter tag hides while a full-screen diagram is up (the heading sat on top of it)
    for dg in [x for x in learn if x['type'] == 'diagram']:
        for tg in [x for x in learn if x['type'] == 'tag' and x['from'] < dg['to'] and x['to'] > dg['from']]:
            learn.remove(tg)
            if dg['from'] - tg['from'] >= 1.0:
                learn.append({**tg, 'to': r3(dg['from'])})
            if tg['to'] - dg['to'] >= 1.0:
                learn.append({**tg, 'from': r3(dg['to'])})

    # SYS-7 (owner audit 13 Dec): a caption stays up at least words / 3.3 + 0.6 s. Only the 'to' moves (the 'from' is the
    # voice anchor), never past the next caption or a chapter card.
    def nwords(x):
        return len([w for w in re.split(r'[\s·/]+', ' '.join(str(x.get(k) or '') for k in ('text', 'sub'))) if re.search(r'[A-Za-z0-9]', w)])
    caps = sorted([x for x in learn if x['type'] == 'caption'], key=lambda x: x['from'])
    walls = sorted(x['from'] for x in learn if x['type'] in ('caption', 'chapter', 'outro'))
    for c in caps:
        need = nwords(c) / 3.3 + 0.6
        if c['to'] - c['from'] < need:
            nxt = min([w for w in walls if w > c['from'] + 1e-3] or [END])
            c['to'] = r3(max(c['to'], min(c['from'] + need, nxt - 0.05)))
            if c['to'] - c['from'] < need - 1e-3 and c.get('sub') in ('correct', 'incorrect'):
                c.pop('sub')   # same meaning as the verdict stamp on screen
                need = nwords(c) / 3.3 + 0.6
            if c['to'] - c['from'] < need - 1e-3:
                print(f"SYS-7 short caption {c['from']:.2f} {c['to'] - c['from']:.2f}/{need:.2f} s: {c.get('text')}", file=sys.stderr)

    ep = {'id': 'e2al-008-attack-3-2-zone', 'title': 'E2A LEARN 008 - How to Attack a 3-2 Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)] \
        + [{'n': NCH + 1, 'title': 'Summary', 'start': r3(cut['summary'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'R': CAM_R, 'L': CAM_L, 'BASE': CAM_BASE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al008.fit.words.json'))
    ap.add_argument('--voice', default='e2al008/voice.wav')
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
