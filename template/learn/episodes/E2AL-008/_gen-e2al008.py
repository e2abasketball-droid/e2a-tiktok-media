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
NEW = ('c1-shift', 'c3-bad', 'c7-r2', 'c7-r3', 'c7-deny', 'c8-skip', 'c8-late', 'c9-congest', 'c9-forced', 'c9-nothreat', 'c9-early', 'g1',
       # V7 (owner brief 28 Dec): overload structure, corner examples, high-low, screen on the bottom defender, possessions 2-3
       'ov-base', 'ov-flip', 'ex1', 'ex2', 'hl-high', 'hl-low', 'scr2-open', 'scr2-drop', 'scr2-stay', 'c7v7-r1', 'g3v7',
       # V8 (owner review 29 Dec): corner drift / fast closeout from the high post, reversal rise, possession 2 rebuilt
       'hl-corner', 'hl-drive', 'c8-rev', 'g2v8')
PIDS = {**{k: f'e2al8-{k}' for k in NEW}, 'z23': 'e2al-c1-shift'}
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in PIDS.items()}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 3-2 zone', 'Identifying potential weaknesses', 'The overload', 'The high-low game',
            'Attacking through the corners', 'Screening the bottom defender', 'High-post occupation', 'Ball reversal and skip passes',
            'Common mistakes', 'Complete game situations']   # V7 (owner brief 28 Dec)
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

    def FA(pts, vmax=1.08):
        """V7: anchors [(global, play)] with the global times pushed later where the playback would exceed vmax"""
        res = []
        for g, p in pts:
            if res:
                g0, p0 = res[-1]
                g = max(g, g0 + max(0.03, (p - p0) / vmax))
            res.append((g, p))
        return res

    def shot(sid, t0, t1, play, pts, cams, ov=(), pn=()):
        a = FA(pts)
        if a[-1][0] > t1 + 0.05:
            print(f'FA {sid}: last anchor {a[-1][0]:.2f} past the cut {t1:.2f} (play {a[-1][1]:.2f} not reached)', file=sys.stderr)
        add(sid, t0, play, RM(t0, t1, a), cams, markers(t0, t1) + list(ov), pins(list(pn)) if pn else ())

    cut = {}
    pins = lambda specs: [pin(p, txt, a, b, tone) for p, txt, a, b, tone in specs]
    m = {k: M[k] for k in M}

    # ================================================================================================ 00 INTRO
    cut['ch1'] = r3(S(79) - 0.6)   # V7 §18: the card comes up just before the spoken title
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
    item('chapter', t0, Ee(79) + 0.7, n=1, total=NCH, title='UNDERSTANDING THE 3-2 ZONE', sub='three high, two low')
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
    cut['ch2'] = r3(S(80) - 0.6)   # V7 §18: the card comes up just before the spoken title
    t1 = cut['ch2']
    add('01-goal', t0, 'c1-shift', RM(t0, t1, [(t0, c['p_corner_c'] + 1.3)]), [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1, hull=True), protect(W(7, 'deny') - 0.2, t1)])
    item('point', t0 + 0.1, t1 + 0.2, heading="The zone's goal", items=[
        {'text': 'Keep the ball outside', 'at': r3(W(7, 'keep') - 0.1)},
        {'text': 'Deny the post', 'at': r3(W(7, 'deny') - 0.1)},
        {'text': 'Contest every shot', 'at': r3(W(7, 'contest') - 0.1)}])

    # ============================================================================== CH2 POTENTIAL WEAKNESSES
    t0 = cut['ch2']
    item('chapter', t0, Ee(80) + 0.7, n=2, total=NCH, title='IDENTIFYING POTENTIAL WEAKNESSES', sub='spaces that open when the zone rotates')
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
    cut['c2key'] = r3(S(57) - 0.2)
    t1 = cut['c2key']
    g = W(9, 'They') - 0.3
    add('02-rotate', t0, 'c1-shift', RM(t0, t1, [(t0, c['p_wing'] - 0.2)] + run(g, c['p_wing'] - 0.2, c['p_corner_c'] + 1.0, 0.75)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), space(-6.85, 1.25, g + 3.4, t1, 0.85), space(-1.85, 5.3, g + 3.4, t1, 0.85)]
        + passes('c1-shift', c['p_wing'] - 0.1, c['p_corner'] + 0.1, g, t1))
    item('caption', S(9), W(9, 'They') - 0.1, text='NOT AUTOMATICALLY OPEN', tone='white')
    item('caption', W(9, 'They'), t1 + 0.1, text='THEY OPEN WHEN THE ZONE ROTATES', sub='and only for a moment')
    # V7 (owner brief 28 Dec): the key = the two low defenders and everything they must guard (line 57)
    t0 = cut['c2key']
    cut['ch3'] = r3(S(81) - 0.6)   # V7 §18: the card comes up just before the spoken title
    t1 = cut['ch3']
    hold = c['p_corner_c'] + 1.0
    add('02-key', t0, 'c1-shift', RM(t0, t1, [(t0, hold)]), [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1), ring('X4', W(57, 'low') - 0.1, t1, WHITE, 0.95, True), ring('X5', W(57, 'low'), t1, WHITE, 0.95, True),
                           protect(W(57, 'rim') - 0.2, t1),
                           space(6.85, 1.25, W(57, 'corners') - 0.2, t1, 0.8), space(-6.85, 1.25, W(57, 'corners') - 0.1, t1, 0.8)])
    item('point', S(57) + 0.2, t1 + 0.2, heading='The two low defenders', items=[
        {'text': 'Guard both corners', 'at': r3(W(57, 'corners') - 0.1)},
        {'text': 'The low post and the rim', 'at': r3(W(57, 'post') - 0.1)},
        {'text': 'Help on every drive', 'at': r3(W(57, 'help') - 0.1)},
        {'text': 'Stop every cut inside', 'at': r3(W(57, 'stop') - 0.1)},
        {'text': 'Give them more than they can guard', 'at': r3(W(57, 'Our') - 0.1), 'tone': 'gold'}])

    # ======================================================================================= CH3 THE OVERLOAD (V7)
    t0 = cut['ch3']
    item('chapter', t0, Ee(81) + 0.7, n=3, total=NCH, title='THE OVERLOAD', sub='more threats than the low two can guard')
    cut['c3ov'] = r3(S(90) - 0.3)
    t1 = cut['c3ov']
    b = m['c3-bad']
    add('03-bad', t0, 'c3-bad', RM(t0, t1, [(t0, 0.6)] + run(t0 + 0.4, 0.6, min(b['end'] - 0.2, 0.6 + (t1 - t0 - 0.4)), 1.0)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), ring('O5', W(10, 'still') - 0.2, t1, RED, 0.95),
                           ring('X4', W(10, 'Nobody') - 0.1, t1, RED, 0.95), ring('X5', W(10, 'Nobody'), t1, RED, 0.95),
                           space(6.85, 1.25, W(10, 'Nobody'), t1, 0.75, None, 0, RED), space(-6.85, 1.25, W(10, 'Nobody'), t1, 0.75, None, 0, RED)]
        + passes('c3-bad', 0, 9, t0, t1),
        pins([('O5', 'STATIC', W(10, 'still') - 0.1, t1, 'red'), ('X4', 'NO WORK', W(10, 'Nobody') + 0.2, t1, 'red'), ('X5', 'NO WORK', W(10, 'Nobody') + 0.3, t1, 'red')]))
    item('badge', t0 + 0.6, t1, text='NO THREAT FOR THE LOW TWO', tone='red')
    ob = m['ov-base']
    # V8 (owner review 29 Dec): the ball on the strong-side wing, the high post at the elbow of that side (line 90)
    t0 = cut['c3ov']
    cut['c3corner'] = r3(S(91) - 0.2)
    t1 = cut['c3corner']
    add('03-overload', t0, 'ov-base', RM(t0, t1, [(t0, 0.25)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1), band(['O4', 'O3', 'O2', 'O5'], W(90, 'elbow') + 0.2, t1, GOLD, 0.16), space(2.6, 5.95, W(90, 'elbow') - 0.2, t1, 0.7)],
        pins([('O2', 'BALL · STRONG WING', W(90, 'ball') - 0.1, t1, 'gold'), ('O4', 'LOW POST', W(90, 'low') - 0.1, t1, 'gold'),
              ('O3', 'CORNER', W(90, 'corner') - 0.1, t1, 'gold'), ('O5', 'ELBOW', W(90, 'elbow') - 0.1, t1, 'gold'),
              ('O1', 'WEAK WING', W(90, 'wing', 1) - 0.1, t1, 'gold')]))
    item('caption', S(90), W(90, 'player') - 0.1, text='OVERLOAD ONE SIDE', sub='the ball on the strong-side wing')
    item('caption', W(90, 'player'), t1 + 0.1, text='LOW POST · CORNER · ELBOW · WEAK WING', tone='white')
    # the corner catch has three passes: inside low, inside high, back out (line 91)
    t0 = cut['c3corner']
    cut['c3threats'] = r3(S(92) - 0.2)
    t1 = cut['c3threats']
    shot('03-corner', t0, t1, 'ov-base', [(t0, 0.25), (W(91, 'pass') - 0.1, ob['p_corner'] - 0.05), (W(91, 'corner', 1) + 0.2, ob['p_corner_c'] + 0.2), (t1, ob['p_corner_c'] + 0.45)],
         [key(t0, CAM_MAIN), key(W(91, 'corner') - 0.2, CAM_MAIN), key(W(91, 'corner') + 0.6, CAM_R), key(t1, CAM_R)],
         [links(t0, t1), cov('O3', 'O4', W(91, 'low') - 0.2, t1, GOLD), cov('O3', 'O5', W(91, 'high') - 0.2, t1, GOLD), cov('O3', 'O2', W(91, 'back') - 0.2, t1, GOLD)]
         + passes('ov-base', ob['p_corner'] - 0.1, ob['p_corner'] + 0.1, t0, t1, GOLD),
         [('O3', 'THREE PASSES', W(91, 'three') - 0.1, W(91, 'low') - 0.1, 'gold'), ('O4', 'INSIDE LOW', W(91, 'low') - 0.1, t1, 'gold'),
          ('O5', 'INSIDE HIGH', W(91, 'high') - 0.1, t1, 'gold'), ('O2', 'BACK OUT', W(91, 'back') - 0.1, t1, 'gold')])
    item('caption', W(91, 'three') - 0.2, t1 + 0.1, text='THE CORNER HAS THREE PASSES', sub='inside low · inside high · back out')
    # the two low defenders against the corner, the low post and the elbow (line 92)
    t0 = cut['c3threats']
    cut['c3cut'] = r3(S(93) - 0.2)
    t1 = cut['c3cut']
    add('03-threats', t0, 'ov-base', RM(t0, t1, [(t0, ob['p_corner_c'] + 0.45)] + run(t0 + 0.3, ob['p_corner_c'] + 0.45, ob['threats'], 0.4)),
        [key(t0, CAM_R), key(t1, push(CAM_R, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1), ring('X4', W(92, 'low') - 0.1, t1, WHITE, 0.95, True), ring('X5', W(92, 'low'), t1, WHITE, 0.95, True),
                           cov('X5', 'O3', W(92, 'corner') - 0.1, t1, GOLD), cov('X4', 'O4', W(92, 'low', 1) - 0.1, t1, GOLD), cov('X4', 'O5', W(92, 'elbow') - 0.1, t1, GOLD)],
        pins([('O3', 'CORNER', W(92, 'corner') - 0.1, t1, 'gold'), ('O4', 'LOW POST', W(92, 'low', 1) - 0.1, t1, 'gold'), ('O5', 'ELBOW', W(92, 'elbow') - 0.1, t1, 'gold')]))
    item('caption', W(92, 'Too'), t1 + 0.1, text='3 THREATS · 2 LOW DEFENDERS', sub='all on one side')
    # one inside player catches, the other cuts right away (line 93)
    t0 = cut['c3cut']
    cut['c3flip'] = r3(S(94) - 0.2)
    t1 = cut['c3flip']
    shot('03-cut', t0, t1, 'ov-base', [(t0, ob['p_high'] - 0.45), (W(93, 'catches') + 0.15, ob['p_high_c'] - 0.05), (W(93, 'cuts') + 0.5, ob['cut'] + 0.7), (t1 - 0.1, ob['end'] - 0.05)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [ring('O5', W(93, 'catches') - 0.2, t1, GOLD, 0.95), route('O4', ob['cut'], ob['end'] - 0.1, W(93, 'cuts') - 0.3, t1)] + passes('ov-base', ob['p_high'] - 0.1, ob['p_high'] + 0.1, t0, t1, GOLD),
         [('O5', 'CATCHES', W(93, 'catches') - 0.2, W(93, 'cuts') - 0.1, 'gold'), ('O4', 'CUTS RIGHT AWAY', W(93, 'cuts') - 0.1, t1, 'gold')])
    item('caption', S(93), t1 + 0.1, text='ONE CATCHES · THE OTHER CUTS', sub='right away')
    # skip to the weak-side wing: nobody moves until he attacks the closeout, then rebuild on the new side (line 94)
    of = m['ov-flip']
    t0 = cut['c3flip']
    cut['ch4'] = r3(S(97) - 0.6)   # V8: the high-low game comes right after the overload
    t1 = cut['ch4']
    shot('03-skip', t0, t1, 'ov-flip', [(t0, 0.2), (W(94, 'skipped') + 0.1, of['p_skip'] + 0.1), (W(94, 'nobody') + 0.1, of['p_skip_c'] + 0.05),
                                       (W(94, 'attacks') + 0.2, of['attack'] + 0.05), (W(94, 'crosses') + 0.2, of['rebuild'] + 1.0),
                                       (W(94, 'runs') + 0.3, of['p_corner'] - 0.3), (Ee(94) + 0.3, of['p_corner_c'] + 0.1), (t1 - 0.2, of['rebuilt'] + 0.5)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [links(t0, t1), ring('O3', W(94, 'nobody') - 0.1, W(94, 'Then'), GOLD, 0.95), ring('O4', W(94, 'nobody') - 0.1, W(94, 'Then'), GOLD, 0.95),
          route('O1', of['attack'], of['rebuild'] + 1.2, W(94, 'attacks') - 0.2, t1), route('O4', of['rebuild'], of['rebuilt'], W(94, 'crosses') - 0.3, t1),
          route('O5', of['rebuild'], of['rebuilt'], W(94, 'elbow') - 0.3, t1), route('O3', of['rebuild'], of['p_corner_c'], W(94, 'runs') - 0.3, t1),
          space(-6.85, 1.25, W(94, 'new', 2) - 0.2, t1, 0.85)] + passes('ov-flip', 0, 99, t0, t1, GOLD),
         [('O1', 'SKIP', W(94, 'skipped') - 0.1, W(94, 'attacks') - 0.1, 'gold'), ('O3', 'WAITS', W(94, 'nobody') - 0.1, W(94, 'Then') - 0.1, 'gold'),
          ('O4', 'WAITS', W(94, 'nobody') - 0.1, W(94, 'Then') - 0.1, 'gold'), ('O1', 'ATTACKS THE CLOSEOUT', W(94, 'attacks') - 0.1, W(94, 'crosses') - 0.1, 'gold'),
          ('O4', 'CROSSES THE LANE', W(94, 'crosses') - 0.1, t1, 'gold'), ('O5', 'NEW ELBOW', W(94, 'elbow') - 0.1, t1, 'gold'),
          ('O3', 'RUNS THE BASELINE', W(94, 'runs') - 0.1, t1, 'gold')])
    item('caption', S(94), W(94, 'Then') - 0.1, text='SKIP · NOBODY MOVES YET', sub='wait until he attacks the closeout', tone='white')
    item('caption', W(94, 'Then'), t1 + 0.1, text='THEN REBUILD ON THE NEW SIDE')

    # ===================================================================================== CH4 THE HIGH-LOW GAME (V8)
    # owner review 29 Dec: right after the overload. High post catch (seal or cut behind), low post catch (the high post cuts),
    # and the high post catch with the wing drifting into the open corner: catch and shoot, or drive a fast closeout.
    t0 = cut['ch4']
    item('chapter', t0, Ee(97) + 0.7, n=4, total=NCH, title='THE HIGH-LOW GAME', sub='connect the two inside players')
    hh, hl, hc, hd = m['hl-high'], m['hl-low'], m['hl-corner'], m['hl-drive']
    cut['c5low'] = r3(S(70) - 0.2)
    t1 = cut['c5low']
    shot('05-high', t0, t1, 'hl-high', [(t0, 0.2), (S(69) - 0.2, 0.2), (W(69, 'catches') + 0.3, hh['p_hp_c']), (W(69, 'Here') - 0.1, hh['face'] + 0.1),
                                        (W(69, 'steps') + 0.4, hh['stepup'] + 0.45), (W(69, 'behind') + 0.1, hh['p_hl'] + 0.1), (t1 - 0.1, hh['layup_in'] + 0.05)],
         [key(t0, CAM_MAIN), key(W(69, 'Here') - 0.3, CAM_MAIN), key(W(69, 'Here') + 0.4, CAM_BASE), key(t1, CAM_BASE)],
         [links(S(69), W(69, 'Here')), ring('O5', W(69, 'catches') - 0.2, W(69, 'Here'), GOLD, 0.95),
          cov('O5', 'O4', W(69, 'pass') - 0.2, W(69, 'Here'), GOLD), space(1.3, 1.3, W(69, 'open') - 0.2, W(69, 'Here'), 0.8),
          route('X5', hh['stepup'], hh['stepup'] + 0.9, W(69, 'steps') - 0.2, t1, WHITE, True), route('O4', hh['stepup'], hh['p_hl_c'], W(69, 'behind') - 0.3, t1)]
         + passes('hl-high', 0, 99, t0, t1, GOLD),
         [('O5', 'SHOT OR INSIDE PASS', W(69, 'threat') - 0.1, W(69, 'seals') - 0.1, 'gold'), ('O4', 'SEAL OR CUT', W(69, 'seals') - 0.1, W(69, 'Here') - 0.1, 'gold'),
          ('X5', 'STEPS UP', W(69, 'steps') - 0.2, t1, 'white'), ('O4', 'BEHIND HIM', W(69, 'behind') - 0.2, t1, 'gold')])
    item('caption', S(69), W(69, 'The') - 0.1, text='HIGH POST CATCH', sub='a threat to shoot, a threat to pass inside')
    item('caption', W(69, 'Here'), t1 + 0.1, text='LOW DEFENDER STEPS UP · GO BEHIND HIM')
    t0 = cut['c5low']
    cut['c5corner'] = r3(S(95) - 0.2)
    t1 = cut['c5corner']
    shot('05-low', t0, t1, 'hl-low', [(t0, 0.2), (W(70, 'catches') + 0.3, hl['p_post_c']), (W(70, 'cuts') + 0.4, hl['cut'] + 0.4),
                                      (W(70, 'shooters') + 0.2, hl['p_dump'] - 0.05), (t1 - 0.1, hl['layup_in'] + 0.3)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [route('X4', hl['help'], hl['help'] + 0.8, W(70, 'catches') - 0.1, t1, WHITE, True), route('O5', hl['cut'], hl['p_dump_c'], W(70, 'cuts') - 0.2, t1),
          band(['O1', 'O2', 'O3'], W(70, 'shooters') - 0.2, t1, GOLD, 0.14)] + passes('hl-low', 0, 99, t0, t1, GOLD),
         [('O4', 'POST CATCH', W(70, 'catches') - 0.2, W(70, 'cuts') - 0.1, 'gold'), ('O5', 'CUTS TO THE SPACE', W(70, 'cuts') - 0.1, t1, 'gold')])
    item('caption', S(70), W(70, 'shooters') - 0.1, text='LOW POST CATCH · HIGH POST CUTS', sub="away from his teammate's path")
    item('caption', W(70, 'shooters'), t1 + 0.1, text='SHOOTERS HOLD THEIR LANES', tone='white')
    # owner review 29 Dec: on the high post catch the wing on the side of the open corner drifts into it -> skip, catch and shoot (line 95)
    t0 = cut['c5corner']
    cut['c5drive'] = r3(S(96) - 0.2)
    t1 = cut['c5drive']
    shot('05-corner', t0, t1, 'hl-corner', [(t0, 0.2), (W(95, 'catches') + 0.1, hc['p_hp_c']), (W(95, 'drifts') + 0.2, hc['drift'] + 0.45),
                                            (W(95, 'Skip') + 0.1, hc['p_skip'] + 0.05), (W(95, 'Catch') + 0.1, hc['p_skip_c'] + 0.05), (t1 - 0.1, hc['shot_in'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [links(t0, W(95, 'Skip')), route('O4', hc['cut'], hc['collapse'] + 0.3, W(95, 'catches') - 0.1, t1), band(['X4', 'X5'], W(95, 'catches'), W(95, 'Skip') + 0.4, WHITE, 0.16),
          space(-6.85, 1.25, W(95, 'open') - 0.2, W(95, 'Catch') + 0.4, 0.9), route('O1', hc['drift'], hc['p_skip_c'], W(95, 'drifts') - 0.3, t1)]
         + passes('hl-corner', 0, 99, t0, t1, GOLD),
         [('O5', 'HIGH POST CATCH', W(95, 'catches') - 0.2, W(95, 'wing') - 0.1, 'gold'), ('O1', 'DRIFTS TO THE OPEN CORNER', W(95, 'wing') - 0.1, W(95, 'Skip') - 0.1, 'gold'),
          ('O1', 'SKIP · CATCH AND SHOOT', W(95, 'Skip') - 0.1, t1, 'gold')])
    item('caption', S(95), W(95, 'Skip') - 0.1, text='HIGH POST CATCH', sub='the wing drifts into the open corner')
    item('caption', W(95, 'Skip'), t1 + 0.1, text='SKIP IT TO THE CORNER', sub='catch and shoot')
    # ... or the closeout comes fast: shot fake and drive past it (line 96)
    t0 = cut['c5drive']
    cut['ch5'] = r3(S(98) - 0.6)
    t1 = cut['ch5']
    shot('05-drive', t0, t1, 'hl-drive', [(t0, hd['p_skip'] - 0.1), (W(96, 'closeout') + 0.2, hd['p_skip_c']), (W(96, 'shot') + 0.1, hd['fake'] + 0.05),
                                          (W(96, 'drive') + 0.1, hd['attack'] + 0.05), (t1 - 0.2, hd['shot_in'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [route('X4', hd['p_skip_c'] - 0.3, hd['fake'] + 0.3, W(96, 'closeout') - 0.2, t1, WHITE, True), route('O1', hd['attack'], hd['shot'], W(96, 'drive') - 0.2, t1)]
         + passes('hl-drive', hd['p_skip'] - 0.1, 99, t0, t1, GOLD),
         [('X4', 'FAST CLOSEOUT', W(96, 'closeout') - 0.1, W(96, 'drive') - 0.1, 'white'), ('O1', 'SHOT FAKE · DRIVE PAST IT', W(96, 'shot') - 0.1, t1, 'gold')])
    item('caption', S(96), t1 + 0.1, text='FAST CLOSEOUT', sub='shot fake, drive right past it')

    # ============================================================================= CH5 ATTACKING THROUGH THE CORNERS (V8: after the high-low game)
    t0 = cut['ch5']
    item('chapter', t0, Ee(98) + 0.7, n=5, total=NCH, title='ATTACKING THROUGH THE CORNERS', sub='where a 3-2 zone breaks')
    cut['c4ex1'] = r3(S(62) - 0.25)
    t1 = cut['c4ex1']
    shot('04-why', t0, t1, 'ov-base', [(t0, ob['p_wing_c']), (W(61, 'pass') - 0.2, ob['p_corner'] - 0.1), (W(61, 'pulls') + 0.6, ob['p_corner_c'] + 0.5)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [links(t0, t1), space(6.85, 1.25, S(61) + 1.5, W(61, 'pass'), 0.95), route('X5', ob['p_corner'], ob['p_corner_c'] + 0.5, W(61, 'pulls') - 0.2, t1, WHITE, True),
          cov('X4', 'O4', W(61, 'post') - 0.2, t1, GOLD), protect(W(61, 'rim') - 0.2, t1)] + passes('ov-base', ob['p_corner'] - 0.1, ob['p_corner'] + 0.1, t0, t1, GOLD),
         [('X5', 'PULLED OUT', W(61, 'pulls') - 0.1, t1, 'white'), ('X4', 'POST + RIM ALONE', W(61, 'alone') - 0.4, t1, 'white')])
    item('caption', S(61) + 1.4, W(61, 'Now') - 0.1, text='THE CORNER', sub='pulls a low defender out of the paint')
    item('caption', W(61, 'Now'), t1 + 0.1, text='ONE LOW DEFENDER · POST AND RIM', tone='white')
    # example 1 (owner point 4): baseline drive, the post HOLDS his spot (clear lane), help, pass, pivot, collapse, weak-side three
    e1 = m['ex1']
    t0 = cut['c4ex1']
    cut['c4ex1b'] = r3(S(63) - 0.2)
    t1 = cut['c4ex1b']
    shot('04-ex1a', t0, t1, 'ex1', [(t0, 0.2), (W(62, 'drives') - 0.2, e1['drive'] - 0.05), (t1, e1['drive'] + 0.3)],
         [key(t0, CAM_R), key(t1, push(CAM_R, 0.96), 'linear')],
         [links(t0, W(62, 'post')), route('O3', e1['drive'], e1['p_post'], W(62, 'drives') - 0.1, t1), ring('O4', W(62, 'post') - 0.1, t1, GOLD, 0.95),
          cov('O3', 'O4', W(62, 'lane') - 0.2, t1, GOLD)] + passes('ex1', 0, e1['p_corner'] + 0.1, t0, t1, GOLD),
         [('O3', 'BASELINE DRIVE', W(62, 'drives') - 0.1, t1, 'gold'), ('O4', 'HOLDS HIS SPOT', W(62, 'holds') - 0.1, t1, 'gold')])
    item('name', t0 + 0.05, t0 + 3.2, text='EXAMPLE 1 · DRIVE THE BASELINE', tone='gold')
    item('caption', W(62, 'passing') - 0.1, t1 + 0.1, text='THE POST HOLDS · THE LANE STAYS CLEAR')
    t0 = cut['c4ex1b']
    cut['c4ex1c'] = r3(S(64) - 0.2)
    t1 = cut['c4ex1c']
    shot('04-ex1b', t0, t1, 'ex1', [(t0, e1['drive'] + 0.3), (W(63, 'help') + 0.2, e1['help'] + 0.6), (W(63, 'Hit') - 0.05, e1['p_post'] - 0.05), (t1, e1['p_post_c'] + 0.05)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [route('X4', e1['help'], e1['help'] + 0.9, W(63, 'forces') - 0.2, t1, WHITE, True)] + passes('ex1', e1['p_post'] - 0.1, e1['p_post'] + 0.1, t0, t1, GOLD),
         [('X4', 'HAS TO HELP', W(63, 'forces') - 0.1, t1, 'white'), ('O4', 'OPEN', W(63, 'Hit') - 0.1, t1, 'gold')])
    item('caption', S(63), t1 + 0.1, text='THE DRIVE FORCES THE HELP', sub='hit the post')
    t0 = cut['c4ex1c']
    cut['c4ex2'] = r3(S(65) - 0.25)
    t1 = cut['c4ex2']
    shot('04-ex1c', t0, t1, 'ex1', [(t0, e1['p_post_c']), (W(64, 'pivots') + 0.4, e1['pivot'] + 0.25), (W(64, 'alone') - 0.1, e1['collapse'] + 0.3),
                                    (W(64, 'Pass') - 0.1, e1['p_weak'] - 0.05), (W(64, 'Open') + 0.2, e1['p_weak_c'] + 0.1), (t1 - 0.1, e1['shot_in'] + 0.3)],
         [key(t0, CAM_R), key(W(64, 'whole') - 0.3, CAM_R), key(W(64, 'whole') + 0.6, CAM_MAIN), key(t1, CAM_MAIN)],
         [band(DEF, W(64, 'collapses') - 0.2, W(64, 'Pass'), WHITE, 0.14), space(-5.05, 7.0, W(64, 'weak') - 0.2, W(64, 'Open') + 0.5, 1.0)]
         + passes('ex1', e1['p_weak'] - 0.1, 99, t0, t1, GOLD),
         [('O4', 'CATCH · PIVOT', S(64) + 0.1, W(64, 'whole') - 0.1, 'gold'), ('O1', 'ALONE', W(64, 'alone') - 0.2, W(64, 'Open') - 0.1, 'gold'),
          ('O1', 'OPEN THREE', W(64, 'Open') - 0.1, t1, 'gold')])
    item('caption', W(64, 'whole') - 0.1, W(64, 'Pass') - 0.1, text='THE DEFENSE COLLAPSES', tone='white')
    item('caption', W(64, 'Pass'), t1 + 0.1, text='PASS TO THE WEAK SIDE', sub='open three')
    # example 2 (owner point 5): the wing defender runs to the corner -> the post fills the empty high post -> high-low ->
    # the top defender chooses -> he sinks -> kick out, three
    e2 = m['ex2']
    t0 = cut['c4ex2']
    cut['c4ex2b'] = r3(S(66) - 0.2)
    t1 = cut['c4ex2b']
    shot('04-ex2a', t0, t1, 'ex2', [(t0, 0.2), (W(65, 'wing') - 0.4, e2['p_corner'] - 0.05), (W(65, 'corner') + 0.3, e2['p_corner_c'] + 0.1),
                                    (W(65, 'fills') + 0.5, e2['p_hp'] - 0.1)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [links(t0, t1), route('X3', e2['rotate'], e2['p_corner_c'] + 0.4, W(65, 'runs') - 0.2, t1, WHITE, True), space(0.6, 6.1, W(65, 'empty') - 0.2, W(65, 'fills') + 0.4, 0.85),
          route('O5', e2['fill'] - 0.5, e2['p_hp'], W(65, 'fills') - 0.2, t1)] + passes('ex2', 0, e2['p_corner'] + 0.1, t0, t1, GOLD),
         [('X3', 'RUNS TO THE CORNER', W(65, 'runs') - 0.1, W(65, 'empty') - 0.1, 'white'), ('O5', 'FILLS THE HIGH POST', W(65, 'fills') - 0.1, t1, 'gold')])
    item('name', t0 + 0.05, t0 + 3.2, text='EXAMPLE 2 · THE WING DEFENDER RUNS DOWN', tone='gold')
    item('caption', W(65, 'top'), t1 + 0.1, text='TOP LINE STRETCHED · HIGH POST EMPTY')
    t0 = cut['c4ex2b']
    cut['c4ex2c'] = r3(S(67) - 0.2)
    t1 = cut['c4ex2c']
    shot('04-ex2b', t0, t1, 'ex2', [(t0, e2['p_hp'] - 0.1), (W(66, 'high') + 0.4, e2['p_hp_c']), (W(66, 'seals') + 0.4, e2['choose'])],
         [key(t0, CAM_R), key(t1, push(CAM_R, 0.96), 'linear')],
         [ring('O4', W(66, 'seals') - 0.1, t1, GOLD, 0.95), ring('X1', W(66, 'top') - 0.1, t1, WHITE, 1.0, True),
          cov('X1', 'O5', W(66, 'high', 1) - 0.2, t1, GOLD), cov('X1', 'O2', W(66, 'wing') - 0.2, t1, GOLD)] + passes('ex2', e2['p_hp'] - 0.1, e2['p_hp'] + 0.1, t0, t1, GOLD),
         [('O4', 'SEALS', W(66, 'seals') - 0.1, W(66, 'Now') - 0.1, 'gold'), ('X1', 'TWO THREATS', W(66, 'top') - 0.1, t1, 'white')])
    item('caption', S(66), W(66, 'Now') - 0.1, text='HIGH POST CATCH · LOW POST SEALS')
    item('caption', W(66, 'Now'), t1 + 0.1, text='ONE DEFENDER · TWO THREATS', sub='the high post or the wing', tone='white')
    t0 = cut['c4ex2c']
    cut['ch6'] = r3(S(84) - 0.6)   # V7 §18: the card comes up just before the spoken title
    t1 = cut['ch6']
    shot('04-ex2c', t0, t1, 'ex2', [(t0, e2['choose']), (W(67, 'sinks') + 0.5, e2['p_out'] - 0.05), (W(67, 'Kick') + 0.4, e2['p_out_c']), (t1 - 0.1, e2['shot_in'] + 0.3)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [route('X1', e2['choose'], e2['p_out'] + 0.3, S(67), t1, WHITE, True)] + passes('ex2', e2['p_out'] - 0.1, 99, t0, t1, GOLD),
         [('X1', 'SINKS INSIDE', S(67) + 0.1, W(67, 'Kick') - 0.1, 'white'), ('O2', 'OPEN THREE', W(67, 'Kick') - 0.1, t1, 'gold')])
    item('caption', S(67), t1 + 0.1, text='HE SINKS · KICK IT BACK OUT', sub='open three')

    # ======================================================================= CH6 SCREENING THE BOTTOM DEFENDER (V7)
    # owner brief 28 Dec point 6 + 8: ch8 of V6 is the reference. The screen sets up on the right side: the inside player sets a
    # legal, still screen on the right low defender while the corner runs the baseline into the right corner.
    t0 = cut['ch6']
    item('chapter', t0, Ee(84) + 0.7, n=6, total=NCH, title='SCREENING THE BOTTOM DEFENDER', sub='make the zone choose')
    so, sd, st = m['scr2-open'], m['scr2-drop'], m['scr2-stay']
    cut['sc-screen'] = r3(S(72) - 0.2)
    t1 = cut['sc-screen']
    shot('06-setup', t0, t1, 'scr2-open', [(t0, 0.3), (W(48, 'ball') + 0.6, so['p_wing_c']), (t1, so['p_wing_c'] + 0.45)],
         [key(t0, CAM_MAIN), key(W(48, 'ball') - 0.2, CAM_MAIN), key(W(48, 'ball') + 0.7, CAM_R), key(t1, CAM_R)],
         [links(t0, t1), ring('X5', W(48, 'low') - 0.1, t1, WHITE, 0.95, True), space(6.85, 1.25, W(48, 'corner') - 0.3, t1, 0.9)] + passes('scr2-open', 0, so['p_wing'] + 0.1, t0, t1, GOLD),
         [('O2', 'BALL ON THE WING', W(48, 'ball') - 0.1, W(48, 'low') - 0.1, 'gold'), ('X5', 'OWNS THE CORNER', W(48, 'owns') - 0.1, t1, 'white')])
    item('caption', S(48) + 1.5, t1 + 0.1, text='THE LOW DEFENDER OWNS THE CORNER', tone='white')
    t0 = cut['sc-screen']
    cut['sc-open'] = r3(S(50) - 0.2)
    t1 = cut['sc-open']
    shot('06-screen', t0, t1, 'scr2-open', [(t0, so['p_wing_c'] + 0.45), (W(72, 'screen') + 0.3, so['screen'] + 0.1), (W(72, 'ball') + 0.3, so['p_corner'] + 0.05),
                                            (t1 - 0.1, so['p_corner_c'] - 0.2)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [route('O4', so['p_hp_c'] - 0.5, so['screen'], W(72, 'inside') - 0.2, t1), ring('O4', W(72, 'screen') - 0.1, t1, GOLD, 0.95),
          ring('X5', W(72, 'screen'), t1, WHITE, 0.95, True), route('O3', so['run'], so['p_corner_c'], W(72, 'teammate') - 0.2, t1)]
         + passes('scr2-open', so['p_corner'] - 0.1, so['p_corner'] + 0.1, t0, t1, GOLD),
         [('O4', 'LEGAL SCREEN', W(72, 'screen') - 0.1, W(72, 'still') - 0.1, 'gold'), ('O4', 'STANDS STILL', W(72, 'still') - 0.1, W(72, 'ball') - 0.1, 'gold'),
          ('X5', 'HELD BY THE SCREEN', W(72, 'ball') - 0.1, t1, 'white'), ('O3', 'RUNS THE BASELINE', W(72, 'runs') - 0.1, t1, 'gold')])
    item('caption', S(72), W(72, 'while') - 0.1, text='SCREEN THE BOTTOM DEFENDER', sub='legal and still')
    item('caption', W(72, 'while'), t1 + 0.1, text='A TEAMMATE RUNS INTO THE CORNER', sub='the ball arrives with him')
    t0 = cut['sc-open']
    cut['sc-rot'] = r3(S(51) - 0.2)
    t1 = cut['sc-rot']
    shot('06-open', t0, t1, 'scr2-open', [(t0, so['p_corner_c'] - 0.2), (t0 + 0.2, so['p_corner_c'] - 0.2), (t1 - 0.3, so['shot_in'] + 0.3)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [space(6.85, 1.25, t0 + 0.1, W(50, 'Catch') + 0.3, 0.95)],
         [('X5', 'STUCK ON THE SCREEN', t0 + 0.1, t1, 'white'), ('O3', 'WIDE OPEN', W(50, 'wide') - 0.1, t1, 'gold')])
    item('caption', S(50), t1 + 0.1, text='NOBODY ROTATES', sub='open corner three')
    t0 = cut['sc-rot']
    cut['sc-choose'] = r3(S(52) - 0.2)
    t1 = cut['sc-choose']
    add('06-rotate', t0, 'scr2-drop', RM(t0, t1, FA([(t0, sd['p_corner'] - 0.3), (S(51) + 0.3, sd['p_corner'] - 0.1), (W(51, 'corner') + 0.3, sd['rotate'] + 0.85),
                                                    (W(51, 'other') - 0.2, sd['rotate'] + 0.95), (W(51, 'post') + 0.25, sd['choose'])])),
        [key(t0, CAM_R), key(W(51, 'other') - 0.3, CAM_R), key(W(51, 'other') + 0.5, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + passes('scr2-drop', 0, sd['p_corner'] + 0.1, t0, t1)
        + [route('X3', sd['rotate'], sd['rotate'] + 1.0, W(51, 'drop') - 0.2, t1, WHITE, True), space(5.05, 7.0, W(51, 'empty') - 0.3, t1, 0.9),
           route('O5', sd['flash'], sd['choose'] + 0.1, W(51, 'flashes') - 0.3, t1)],
        pins([('X3', 'DROPS TO THE CORNER', W(51, 'drop') - 0.1, W(51, 'empty') - 0.1, 'white'), ('O2', 'WING EMPTY', W(51, 'empty') - 0.1, t1, 'gold'),
              ('O5', 'HIGH POST', W(51, 'post') - 0.2, t1, 'gold')]))
    item('caption', S(51), W(51, 'Then') - 0.1, text='A TOP DEFENDER DROPS TO THE CORNER', tone='white')
    item('caption', W(51, 'Then'), t1 + 0.1, text='WING EMPTY · FLASH TO THE HIGH POST')
    t0 = cut['sc-choose']
    cut['sc-drop'] = r3(S(53) - 0.2)
    t1 = cut['sc-drop']
    add('06-choose', t0, 'scr2-drop', RM(t0, t1, [(t0, sd['choose'])]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X1', W(52, 'middle') - 0.1, t1, WHITE, 1.0, True),
                           cov('X1', 'O5', W(52, 'high') - 0.2, t1, GOLD), cov('X1', 'O2', W(52, 'shooter') - 0.3, t1, GOLD)],
        pins([('X1', 'TWO THREATS', W(52, 'middle') - 0.1, W(52, 'high') - 0.2, 'white'), ('O5', 'HIGH POST', W(52, 'high') - 0.1, t1, 'gold'),
              ('O2', 'SHOOTER', W(52, 'shooter') - 0.2, t1, 'gold')]))
    item('caption', S(52), t1 + 0.1, text='ONE DEFENDER · TWO THREATS', sub='he cannot guard both')
    t0 = cut['sc-drop']
    cut['sc-stay'] = r3(S(54) - 0.2)
    t1 = cut['sc-stay']
    shot('06-drop', t0, t1, 'scr2-drop', [(t0, sd['choose']), (t0 + 0.2, sd['choose']), (t1 - 0.2, sd['shot_in'] + 0.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [route('X1', sd['choose'], sd['choose'] + 0.6, t0 + 0.1, t1, WHITE, True)] + passes('scr2-drop', sd['p_back'] - 0.1, 99, t0, t1, GOLD),
         [('X1', 'PROTECTS THE HIGH POST', t0 + 0.1, W(53, 'pass') - 0.1, 'white'), ('O2', 'OPEN SHOT', W(53, 'pass') - 0.1, t1, 'gold')])
    item('caption', S(53), t1 + 0.1, text='READ 1 · HE DROPS', sub='back to the wing: open shot')
    t0 = cut['sc-stay']
    cut['sc-sum'] = r3(S(55) - 0.2)
    t1 = cut['sc-sum']
    shot('06-stay', t0, t1, 'scr2-stay', [(t0, st['choose']), (t0 + 0.2, st['choose']), (t1 - 0.2, st['shot_in'] + 0.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [route('X1', st['choose'], st['choose'] + 0.7, t0 + 0.1, t1, WHITE, True)] + passes('scr2-stay', st['p_hp2'] - 0.1, 99, t0, t1, GOLD),
         [('X1', 'STAYS WITH THE SHOOTER', t0 + 0.1, W(54, 'hit') - 0.1, 'white'), ('O5', 'CATCH · FACE · SCORE', W(54, 'hit') - 0.1, t1, 'gold')])
    item('caption', S(54), t1 + 0.1, text='READ 2 · HE STAYS', sub='hit the high post')
    t0 = cut['sc-sum']
    cut['ch7'] = r3(S(85) - 0.6)   # V7 §18: the card comes up just before the spoken title
    t1 = cut['ch7']
    add('06-sum', t0, 'scr2-drop', RM(t0, t1, [(t0, sd['choose'])]), [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
        markers(t0, t1) + [links(t0, t1), cov('X1', 'O5', t0 + 0.1, t1, GOLD), cov('X1', 'O2', t0 + 0.1, t1, GOLD), ring('X1', t0 + 0.1, t1, WHITE, 1.0)])
    item('point', t0 + 0.1, t1 + 0.2, heading='Screen the bottom defender', items=[
        {'text': 'Nobody rotates · corner three', 'at': r3(t0 + 0.3)},
        {'text': 'He drops · the wing shoots', 'at': r3(W(55, 'choose') - 0.1)},
        {'text': 'He stays · the high post scores', 'at': r3(W(55, 'Every') - 0.1)}])

    # ===================================================================================== CH7 HIGH-POST OCCUPATION
    t0 = cut['ch7']
    item('chapter', t0, Ee(85) + 0.7, n=7, total=NCH, title='HIGH-POST OCCUPATION', sub='behind the top three')
    h1 = m['c7v7-r1']
    cut['c7reads'] = r3(S(73) - 0.2)
    t1 = cut['c7reads']
    add('07-flash', t0, 'c7v7-r1', RM(t0, t1, FA([(t0, 0.15)] + run(S(25) + 0.1, 0.15, h1['face'] + 0.15, fit_rate(S(25) + 0.1, W(25, 'Catch'), 0.15, h1['face'] + 0.15, 0.4, 0.8)))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), band(['X2', 'X1', 'X3'], S(25), W(25, 'lines'), WHITE, 0.2), route('O5', h1['flash'], h1['p_hp'] + 0.5, S(25), t1),
                           space(0.15, 5.2, W(25, 'between') - 0.2, t1, 0.8)] + passes('c7v7-r1', 0, 1.6, t0, t1, GOLD),
        pins([('O5', 'BETWEEN THE LINES', W(25, 'between') - 0.1, W(25, 'Catch') - 0.1, 'gold'), ('O5', 'FACE THE RIM', W(25, 'Catch'), t1, 'gold')]))
    t0 = cut['c7reads']
    ga, gb_, gc = W(73, 'If') - 0.15, W(73, 'If', 1) - 0.15, W(73, 'If', 2) - 0.15
    add('07-read0', t0, 'c7v7-r1', RM(t0, ga, [(t0, h1['face'] + 0.15)]), [key(t0, CAM_MAIN), key(ga, CAM_MAIN)],
        markers(t0, ga) + [ring('X4', t0 + 0.2, ga, WHITE, 0.95, True), ring('X5', t0 + 0.3, ga, WHITE, 0.95, True)])
    item('caption', S(73), ga, text='READ THE LOW DEFENDERS')
    # owner point 7: the short corner is already occupied -> nobody else cuts there; the short corner holds, straight to the corner
    shot('07-r1', ga, gb_, 'c7v7-r1', [(ga, h1['face'] + 0.15), (W(73, 'pass') - 0.1, h1['p_corner'] - 0.05), (gb_ - 0.1, h1['shot'] + 0.3)],
         [key(ga, CAM_MAIN), key(W(73, 'pass') - 0.3, CAM_MAIN), key(W(73, 'pass') + 0.5, CAM_R), key(gb_, CAM_R)],
         [ring('O4', W(73, 'short', 1) - 0.1, gb_, GOLD, 0.95)] + passes('c7v7-r1', h1['p_corner'] - 0.1, 99, ga, gb_, GOLD),
         [('X5', 'STEPS UP', ga + 0.1, W(73, 'other') - 0.1, 'white'), ('X4', 'GUARDS THE SHORT CORNER', W(73, 'other') - 0.1, W(73, 'pass') - 0.1, 'white'),
          ('O4', 'STAYS', W(73, 'stays') - 0.1, gb_, 'gold'), ('O3', 'OPEN CORNER', W(73, 'open') - 0.1, gb_, 'gold')])
    h2 = m['c7-r2']
    shot('07-r2', gb_, gc, 'c7-r2', [(gb_, h2['p_hp_c'] - 0.2), (gb_ + 0.05, h2['p_hp_c'] - 0.2), (gc - 0.05, h2['shot'] + 0.5)],
         [key(gb_, CAM_MAIN), key(gc, CAM_MAIN)],
         passes('c7-r2', h2['p_kick'] - 0.1, 99, gb_, gc, GOLD),
         [('X3', 'SINKS', gb_ + 0.1, gc, 'white'), ('O2', 'SHOOTER', W(73, 'shooter') - 0.2, gc, 'gold')])
    h3 = m['c7-r3']
    cut['c7deny'] = r3(S(27) - 0.2)
    t1 = cut['c7deny']
    shot('07-r3', gc, t1, 'c7-r3', [(gc, h3['p_hp_c'] - 0.1), (gc + 0.05, h3['p_hp_c'] - 0.1), (t1 - 0.1, h3['shot_in'] + 0.3)],
         [key(gc, CAM_MAIN), key(t1, CAM_MAIN)],
         [space(0.25, 4.0, gc + 0.2, W(73, 'space') + 0.8, 0.8), route('O5', h3['attack'], h3['shot'], gc + 0.3, t1)],
         [('O5', 'ATTACK THE SPACE', W(73, 'nobody') - 0.1, t1, 'gold'), ('X4', 'STAYS HOME', gc + 0.1, W(73, 'attack') - 0.1, 'white')])
    item('caption', ga, gb_ - 0.05, text='ONE STEPS UP · THE SHORT CORNER STAYS', sub='straight to the open corner')
    item('caption', gb_, gc - 0.05, text='WEAK SIDE SINKS', sub='find the shooter')
    item('caption', gc, t1 + 0.1, text='NOBODY COMES', sub='attack the space')
    t0 = cut['c7deny']
    cut['ch8'] = r3(S(86) - 0.6)   # V7 §18: the card comes up just before the spoken title
    t1 = cut['ch8']
    dn = m['c7-deny']
    shot('07-deny', t0, t1, 'c7-deny', [(t0, 0.2), (t0 + 0.3, 0.2), (t1 - 0.2, dn['shot_in'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [route('X1', dn['drop'], dn['drop'] + 1.0, W(27, 'drops') - 0.3, t1, WHITE, True), ring('X1', W(27, 'top') - 0.1, t1, WHITE, 0.95, True),
          space(-2.3, 8.55, W(27, 'perimeter') - 0.3, t1, 0.85)],
         [('X1', 'DROPS', W(27, 'drops') - 0.1, t1, 'white'), ('O5', 'FLASH GONE', W(27, 'flash') - 0.1, t1, 'red'), ('O1', 'OPEN', W(27, 'perimeter') - 0.1, t1, 'gold')])
    item('caption', S(27), t1 + 0.1, text='WATCH THE TOP DEFENDER', sub='his position decides the high post', tone='white')

    # =============================================================================== CH8 BALL REVERSAL AND SKIP PASSES
    t0 = cut['ch8']
    item('chapter', t0, Ee(86) + 0.7, n=8, total=NCH, title='BALL REVERSAL AND SKIP PASSES', sub='the weak side is the thinnest')
    sk = m['c8-skip']
    cut['c8rev'] = r3(S(99) - 0.2)
    t1 = cut['c8rev']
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
    # V8 (owner review 29 Dec): after the reversal he drives, the short corner rises into the middle of the paint, the low
    # defender steps up to him, the help never arrives, open corner three (line 99)
    rv = m['c8-rev']
    t0 = cut['c8rev']
    cut['c8late'] = r3(S(29) - 0.2)
    t1 = cut['c8late']
    shot('08-rev', t0, t1, 'c8-rev', [(t0, rv['p_rev2'] - 0.3), (W(99, 'reversal') + 0.3, rv['p_rev2_c']), (W(99, 'drives') + 0.2, rv['drive'] + 0.3),
                                      (W(99, 'rises') + 0.3, rv['rise'] + 0.6), (W(99, 'step') + 0.2, rv['stepup'] + 0.5), (W(99, 'help') + 0.3, rv['p_corner2']),
                                      (W(99, 'open') + 0.2, rv['p_corner2_c']), (W(99, 'Catch') + 0.2, rv['shot']), (t1 - 0.2, rv['shot_in'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [links(t0, t1), route('O5', rv['drive'], rv['p_corner2'], W(99, 'drives') - 0.3, t1), route('O4', rv['rise'], rv['p_corner2'], W(99, 'rises') - 0.3, t1),
          space(0.6, 3.35, W(99, 'open') - 0.2, W(99, 'step'), 0.8), route('X5', rv['stepup'], rv['p_corner2'] + 0.3, W(99, 'step') - 0.2, t1, WHITE, True),
          space(6.85, 1.25, W(99, 'corner', 1) - 0.2, W(99, 'Catch') + 0.5, 0.9)] + passes('c8-rev', rv['p_rev2'] - 0.1, 99, t0, t1, GOLD),
         [('O5', 'DRIVES', W(99, 'drives') - 0.1, W(99, 'short') - 0.1, 'gold'), ('O4', 'RISES INTO THE PAINT', W(99, 'rises') - 0.2, W(99, 'help') - 0.1, 'gold'),
          ('X5', 'STEPS UP TO HIM', W(99, 'step') - 0.2, t1, 'white'), ('X3', 'HELP TOO LATE', W(99, 'help') - 0.1, t1, 'white'),
          ('O3', 'OPEN CORNER · CATCH AND SHOOT', W(99, 'corner', 1) - 0.1, t1, 'gold')])
    item('caption', S(99), (W(99, 'short') - 0.25) - 0.1, text='AFTER THE REVERSAL · DRIVE', tone='white')
    item('caption', (W(99, 'short') - 0.25), W(99, 'help') - 0.1, text='THE SHORT CORNER RISES', sub='into the open space in the middle of the paint')
    item('caption', W(99, 'help'), t1 + 0.1, text='THE HELP NEVER ARRIVES', sub='open corner, catch and shoot')
    t0 = cut['c8late']
    cut['ch9'] = r3(S(87) - 0.6)   # V7 §18: the card comes up just before the spoken title
    t1 = cut['ch9']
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

    # ===================================================================================== CH9 COMMON MISTAKES
    t0 = cut['ch9']
    item('chapter', t0, Ee(87) + 0.7, n=9, total=NCH, title='COMMON MISTAKES', sub='incorrect versus correct')

    def fix_word(k):
        """first word of the fix sentence (after the inserted pause)"""
        ws = L[k]
        gaps = [(ws[i + 1]['start'] - ws[i]['end'], i + 1) for i in range(len(ws) - 1)]
        return ws[max(gaps)[1]]['start']

    MIS = [
        # line, mistake label, (play, p0, p1), fix label, (play, p0, p1)   -- V7: every fix is a V7 play
        (30, 'PASSING ONLY AROUND THE OUTSIDE', ('c3-bad', 1.0, 7.8), 'INSIDE OR BEHIND THE ZONE', ('hl-high', m['hl-high']['p_hp'] - 0.3, m['hl-high']['layup_in'] + 0.2)),
        (31, 'EMPTY CORNERS', ('c3-bad', 3.0, 6.0), 'FILL THE CORNERS', ('ov-base', 0.0, m['ov-base']['p_corner_c'] + 0.7)),
        (32, 'STANDING STILL INSIDE', ('c3-bad', 4.0, 7.0), 'SEAL · FLASH · DUCK IN', ('hl-low', 0.4, m['hl-low']['layup_in'] + 0.2)),
        (33, 'SAME BASELINE SPOT', ('c9-congest', 1.2, m['c9-congest']['crowd'] + 0.5), 'ONE AT A TIME', ('c7v7-r1', m['c7v7-r1']['p_hp'], m['c7v7-r1']['p_corner_c'] + 0.4)),
        (34, 'FORCING PASSES · CLOSED LANES', ('c9-forced', 0.4, m['c9-forced']['steal'] + 0.9), 'MOVE THE BALL · THE LANE OPENS', ('ov-flip', m['ov-flip']['p_skip'] - 0.2, m['ov-flip']['p_corner_c'] + 0.4)),
        (35, 'MOVING WITHOUT A THREAT', ('c9-nothreat', 0.4, 3.6), 'EVERY CUT MAKES A DEFENDER DECIDE', ('g2v8', m['g2v8']['p_hp'] - 0.2, m['g2v8']['p_skip_c'] + 0.3)),
        (36, 'IGNORING THE WEAK SIDE', ('c8-late', m['c8-late']['p_back_c'] - 0.2, m['c8-late']['p_back_c'] + 2.3), 'LOOK THERE AFTER EVERY SHIFT', ('c8-skip', m['c8-skip']['p_back'] + 0.4, m['c8-skip']['p_skip_c'] + 0.6)),
        (37, 'THE FIRST CONTESTED SHOT', ('c9-early', 0.3, m['c9-early']['rim'] + 0.3), 'ONE MORE PASS', ('ex2', m['ex2']['p_hp'] - 0.1, m['ex2']['shot_in'] - 0.1)),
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
        30: lambda a, b: passes('hl-high', 0, 99, a, b, GOLD),
        31: lambda a, b: [ring('O3', a + 0.1, b, GOLD, 0.95), space(6.85, 1.25, a + 0.1, b, 0.85)] + passes('ov-base', m['ov-base']['p_corner'] - 0.1, m['ov-base']['p_corner'] + 0.1, a, b, GOLD),
        32: lambda a, b: [ring('O5', a + 0.1, b, GOLD, 0.95), route('O5', m['hl-low']['cut'], m['hl-low']['p_dump_c'], a + 0.1, b)],
        33: lambda a, b: [ring('O4', a + 0.1, b, GOLD, 0.95)] + passes('c7v7-r1', m['c7v7-r1']['p_corner'] - 0.1, 99, a, b, GOLD),
        34: lambda a, b: passes('ov-flip', 0, 99, a, b, GOLD),
        35: lambda a, b: [route('O4', m['g2v8']['cut'], m['g2v8']['advantage'], a + 0.1, b)] + passes('g2v8', m['g2v8']['p_skip'] - 0.1, 99, a, b, GOLD),
        36: lambda a, b: passes('c8-skip', m['c8-skip']['p_skip'] - 0.1, m['c8-skip']['p_skip'] + 0.1, a, b, GOLD),
        37: lambda a, b: passes('ex2', m['ex2']['p_hp'] - 0.1, 99, a, b, GOLD),
    }
    nxt = {k: (S(k + 1) - 0.2 if k < 37 else Ee(37) + 0.35) for k in range(30, 38)}
    ct = cut['ch9']
    for k, mlabel, (mp, m0, m1), flabel, (fp, f0, f1) in MIS:
        gf = r3(fix_word(k) - 0.15)
        t1 = r3(nxt[k])
        a = ct
        rt = fit_rate(a + 0.1, gf - 0.05, m0, m1, 0.5, 1.05)
        add(f'09-m{k}', a, mp, RM(a, gf, [(a, m0)] + run(a + 0.1, m0, m1, rt)), [key(a, CAM_MAIN), key(gf, CAM_MAIN)],
            markers(a, gf) + MIS_OV[k](a, gf))
        item('verdict', a + 0.05, gf, kind='mistake', label=f'MISTAKE #{k - 29}', hold=1.4)
        item('caption', a + 0.35, gf, text=mlabel, sub='incorrect', tone='red')
        rt = fit_rate(gf + 0.1, t1 - 0.05, f0, f1, 0.5, 1.05)
        add(f'09-f{k}', gf, fp, RM(gf, t1, [(gf, f0)] + run(gf + 0.1, f0, f1, rt)), [key(gf, CAM_MAIN), key(t1, CAM_MAIN)],
            markers(gf, t1) + FIX_OV[k](gf, t1))
        item('verdict', gf + 0.05, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gf + 0.35, t1 + (0.1 if k < 37 else -0.1), text=flabel, sub='correct', tone='gold')
        ct = t1
    cut['ch10'] = r3(ct)

    # ============================================================================= CH10 COMPLETE GAME SITUATIONS (V7)
    t0 = cut['ch10']
    item('chapter', t0, Ee(88) + 0.7, n=10, total=NCH, title='COMPLETE GAME SITUATIONS', sub='game speed, then the key decisions')
    g1m, g2m, g3m = m['g1'], m['g2v8'], m['g3v7']
    # possession 1 (kept): the corner catch pulls the low defender out, inside for the layup
    cut['g2live'] = r3(Ee(38) + 0.3)
    t1 = cut['g2live']
    shot('10-g1', t0, t1, 'g1', [(t0, g1m['p_corner'] - 1.0), (W(38, 'pulls') + 0.3, g1m['p_corner_c'] + 0.2), (t1 - 0.1, g1m['layup_in'] + 0.2)],
         [key(t0, CAM_R), key(t1, CAM_R)],
         [links(t0, t1), ring('X5', W(38, 'pulls') - 0.1, t1, WHITE, 0.95), ring('O5', W(38, 'inside') - 0.2, t1, GOLD, 0.95)]
         + passes('g1', g1m['p_corner'] - 0.1, 99, t0, t1, GOLD),
         [('X5', 'PULLED OUT', W(38, 'pulls') - 0.1, t1, 'white'), ('O5', 'INSIDE · LAYUP', W(38, 'inside') - 0.2, t1, 'gold')])
    item('badge', t0 + 2.1, t1, text='POSSESSION 1', tone='gold')
    item('caption', S(38) + 0.8, t1, text='POSSESSION 1', sub='corner catch → inside finish')
    # possession 2 (owner point 9): live at game speed, then the replay names the exact moment of the advantage
    t0 = cut['g2live']
    cut['g2rep'] = r3(S(74) - 0.35)
    t1 = cut['g2rep']
    add('10-g2-live', t0, 'g2v8', RM(t0, t1, [(t0, 0.0)] + run(t0 + 0.25, 0.0, min(g2m['end'] - 0.05, t1 - t0 - 0.25), 1.0)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1)])
    item('badge', t0 + 0.1, t1, text='POSSESSION 2 · GAME SPEED', tone='white')
    t0 = cut['g2rep']
    cut['g3live'] = r3(S(101) - 0.3)   # V8: possession 3 at full game speed (it was cut after 3 s)
    t1 = cut['g3live']
    shot('10-g2-replay', t0, t1, 'g2v8', [(t0, 0.2), (W(74, 'goes') + 0.7, g2m['p_hp_c']), (W(74, 'cuts') + 0.5, g2m['cut'] + 0.45),
                                         (W(74, 'close') + 0.5, g2m['collapse'] + 0.4), (S(100) + 0.4, g2m['advantage'] - 0.3), (W(100, 'drifts') + 0.3, g2m['advantage']), (W(100, 'skips') + 0.4, g2m['p_skip'] + 0.25),
                                         (W(100, 'late') + 0.3, g2m['p_skip_c'] + 0.2), (W(100, 'scores') + 0.3, g2m['shot_in']), (t1, g2m['shot_in'] + 0.25)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [links(t0, S(100) + 0.6), route('O4', g2m['cut'], g2m['collapse'] + 0.3, W(74, 'cuts') - 0.2, t1), band(['X3', 'X4', 'X5'], W(74, 'close') - 0.3, W(100, 'late'), WHITE, 0.16),
          space(6.85, 1.25, W(100, 'open') - 0.2, W(100, 'late') + 0.4, 0.95), route('O2', g2m['drift'], g2m['p_skip_c'], W(100, 'drifts') - 0.3, t1)] + passes('g2v8', 0, 99, t0, t1, GOLD),
         [('O5', 'HIGH POST', W(74, 'high') - 0.1, W(74, 'cuts') - 0.1, 'gold'), ('O4', 'CUTS TO THE RIM', W(74, 'cuts') - 0.1, W(74, 'Both') - 0.1, 'gold'),
          ('X3', 'CLOSES IN', W(74, 'close') - 0.2, W(100, 'skips') - 0.1, 'white'), ('O2', 'DRIFTS TO THE OPEN CORNER', W(100, 'wing') - 0.1, W(100, 'skips') - 0.1, 'gold'), ('O2', 'SKIP · LATE CLOSEOUT', W(100, 'skips') - 0.1, W(100, 'scores') - 0.1, 'gold'),
          ('O2', 'SCORES', W(100, 'scores') - 0.1, t1, 'gold')])
    item('badge', t0 + 0.05, t1, text='POSSESSION 2 · REPLAY', tone='gold')
    item('caption', S(74) + 0.3, S(100) - 0.1, text='HIGH POST CATCH · LOW POST CUTS', sub='the bottom of the zone closes in')
    item('caption', S(100), t1, text='THE ADVANTAGE', sub='the wing drifts into the open corner')
    # possession 3 (owner point 10): corners always filled, reversal, the low post crosses and screens the bottom defender,
    # the corner runs the baseline into the new corner, the other inside player dives
    t0 = cut['g3live']
    cut['g3rep'] = r3(S(102) - 0.35)
    t1 = cut['g3rep']
    add('10-g3-live', t0, 'g3v7', RM(t0, t1, [(t0, 0.0)] + run(t0 + 0.2, 0.0, min(g3m['end'] - 0.05, t1 - t0 - 0.2), 1.0)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1)])
    item('badge', t0 + 0.1, t1, text='POSSESSION 3 · GAME SPEED', tone='white')
    item('caption', S(101), Ee(101) + 0.6, text='POSSESSION 3', sub='game speed first')
    t0 = cut['g3rep']
    cut['summary'] = r3(S(89) - 0.35)
    t1 = cut['summary']
    shot('10-g3-replay', t0, t1, 'g3v7', [(t0, 0.2), (W(102, 'filled') + 0.3, g3m['p_back_c'] - 0.3), (W(102, 'reverses') + 0.5, g3m['p_rev'] + 0.2),
                                         (W(102, 'screens') + 0.4, g3m['screen'] - 0.1), (W(102, 'runs') + 0.4, g3m['p_corner'] - 0.05),
                                         (W(77, 'Nobody') + 0.3, g3m['p_corner_c'] + 0.1), (W(77, 'Catch') + 0.2, g3m['shot'] - 0.1), (W(77, 'score') + 0.4, g3m['shot_in']),
                                         (t1, g3m['shot_in'] + 0.5)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         [space(6.85, 1.25, W(102, 'corners') - 0.2, W(102, 'reverses'), 0.85), space(-6.85, 1.25, W(102, 'reverses') - 0.2, W(77, 'Catch'), 0.9),
          route('O4', g3m['p_rev'], g3m['screen'], W(102, 'crosses') - 0.2, t1), ring('X4', W(102, 'bottom') - 0.1, t1, WHITE, 0.95, True),
          route('O3', g3m['p_rev'], g3m['p_corner_c'], W(102, 'runs') - 0.2, t1), route('O5', g3m['dive'], g3m['screen'], S(77) - 0.1, t1),
          ring('X5', W(77, 'second') - 0.1, t1, WHITE, 0.95)] + passes('g3v7', 0, 99, t0, t1, GOLD),
         [('O3', 'CORNER FILLED', W(102, 'corners') - 0.1, W(102, 'reverses') - 0.1, 'gold'), ('O4', 'CROSSES · SCREENS', W(102, 'crosses') - 0.1, W(77, 'Nobody') - 0.1, 'gold'),
          ('O3', 'NEW CORNER', W(102, 'runs') - 0.1, W(77, 'Catch') - 0.1, 'gold'), ('O5', 'DIVES', S(77) + 0.1, W(77, 'Nobody') - 0.1, 'gold'),
          ('O3', 'CATCH · SHOOT · SCORE', W(77, 'Catch') - 0.1, t1, 'gold')])
    item('badge', t0 + 0.05, t1, text='POSSESSION 3 · REPLAY', tone='gold')
    item('caption', S(102) + 0.3, W(102, 'ball') - 0.1, text='THE CORNERS STAY FILLED')
    item('caption', W(102, 'ball'), S(77) - 0.1, text='REVERSE · CROSS · SCREEN · REFILL THE CORNER', tone='white')
    item('caption', S(77), t1, text='NOBODY CAN REACH THE CORNER', sub='catch, shoot, score')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(Ee(42) + 0.6)
    t1 = cut['outro']
    add('11-summary', t0, 'ov-base', RM(t0, t1, [(t0, 0.0)] + run(t0 + 0.3, 0.0, min(ob['end'] - 0.1, (t1 - t0 - 0.3) * 0.5), 0.5)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links(t0, t1, hull=True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='ATTACKING THE 3-2 ZONE', items=[
        {'text': 'OVERLOAD ONE SIDE', 'at': r3(W(78, 'Overload') - 0.1)},
        {'text': 'ATTACK THE CORNERS', 'at': r3(W(78, 'Attack') - 0.1)},
        {'text': 'OCCUPY THE HIGH AND LOW POST', 'at': r3(W(78, 'Occupy') - 0.1)},
        {'text': 'CONNECT THE INSIDE PLAYERS', 'at': r3(W(78, 'connect') - 0.1)},
        {'text': 'SCREEN THE BOTTOM DEFENDER', 'at': r3(W(78, 'Screen') - 0.1)},
        {'text': 'SKIP WHEN THE ZONE COLLAPSES', 'at': r3(W(78, 'Skip') - 0.1)},
        {'text': 'PUNISH EVERY ROTATION', 'at': r3(W(78, 'punish') - 0.1)}])
    add('12-end', t1, 'ov-base', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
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
