#!/usr/bin/env python3
"""E2A LEARN 014 - How to Attack a 1-3-1 Zone (E2AL-014). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps), same architecture as E2AL-001/002/008: Tactical3D (court, players, ball, 3D telestration) + the E2A Learn graphic
layer. Offensive perspective: gold = the offensive idea / open space, white = the zone's rotation, red = mistakes only.

Audio-first: every cut, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-014/e2al014.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-014/plays.py -> tactical/plays/e2al14-*.json, on the shared 1-3-1 kit learn/lib/zone131.py
(owned by E2AL-013: the defenders follow the same rules as lesson 013).

  python3 learn/episodes/E2AL-014/_gen-e2al014.py --voice e2al014/mix.final.wav --out /tmp/e2al14/props.json [--meta M.json]
"""
import argparse, json, os, re, sys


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
NEW = ('c2-shift', 'c3-bad', 'c3-good', 'c4-wing', 'c4-hp', 'c5-middle', 'c5-skip', 'c5-wing', 'c5-wing-skip', 'c6-lay', 'c6-dump', 'c6-kick',
       'c7-stepup', 'c7-pinch', 'c7-shoot', 'c8-reversal', 'c8-skip', 'c9-wingtrap', 'c9-cornertrap', 'c9-retreat', 'c10-short', 'c10-fly',
       'c10-extra', 'm1-wrong', 'm1-right', 'm2-wrong', 'm3-wrong', 'm4-wrong', 'm5-wrong')
PIDS = {k: f'e2al14-{k}' for k in NEW}
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in PIDS.items()}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Weaknesses of the 1-3-1', 'Offensive positioning', 'The two-guard front', 'Attacking the corners',
            'Baseline movement & short corner', 'Using the high post', 'Skip passes & ball reversal', 'Escaping traps',
            'Attacking numerical advantages', 'Common mistakes', 'Key takeaways']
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
CAM_R = cam((-3.2, 7.3, -0.1, 9.4), pitch=36, safe=(0.04, 0.04, 0.13, 0.12))      # right (ball) side, closer
CAM_L = cam((-7.3, 3.2, -0.1, 9.4), pitch=36, safe=(0.04, 0.04, 0.13, 0.12))
CAM_BASE = cam((-5.4, 7.3, -0.1, 8.5), pitch=40, safe=(0.04, 0.04, 0.13, 0.12))   # baseline / short corner (V3 C-014-3: box to y 8.5, the guards up top stay in frame)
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
# the 1-3-1 as lesson 013 draws it: the middle line X2-X3-X4, the chaser and the baseline defender tied to the middle
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X2', 'X3', 'X4']], 'links2': [['X1', 'X3'], ['X3', 'X5']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.55, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to: {'type': 'protect', 'ids': ['X5'], 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes for every pass of play k released in [t_lo, t_hi] (play time); fr/to = global visibility window"""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, n)
        return hits[n]

    END = r3(words[-1]['end'] + 4.8)       # V5: end card 4.2 s (spoken sign-off 'E2A Learn. More than a game.', _outro.py)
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
        shots.append({'id': sid, 'name': sid, 'at': r3(at), 'play': PIDS[play], 'remap': rml, '_end': r3(rm[-1][0]),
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

    def seg(sid, play, t0, t1, p0, p1, cams, ov=(), pn=(), g=None, lo=0.3, hi=1.0, extra=()):
        """one shot: hold p0, then play p0 -> p1 from g (default t0 + 0.2) at the rate that fills the shot"""
        g = t0 + 0.2 if g is None else g
        rt = fit_rate(g, t1 - 0.3, p0, p1, lo, hi)
        add(sid, t0, play, RM(t0, t1, [(t0, p0)] + run(g, p0, p1, rt)), cams, markers(t0, t1) + list(ov), pn)

    cut = {}
    pins = lambda specs: [pin(p, txt, a, b, tone) for p, txt, a, b, tone in specs]
    m = M

    # ===================================================================================== CH1 INTRODUCTION
    cut['ch1'] = 0.0
    cut['c1b'] = r3(S(1) - 0.6)
    t0, t1 = 0.0, cut['c1b']
    c = m['c2-shift']
    add('01-intro', t0, 'c2-shift', RM(t0, t1, [(t0, 0.0)] + run(W(0, 'Not') - 0.2, 0.0, c['p_corner_c'] + 0.9, 0.85)),
        [key(0, CAM_INTRO), key(t1, CAM_PANEL)],
        markers(W(0, 'Not') - 0.3, t1) + [links(W(0, 'Not'), t1, hull=True)] + passes('c2-shift', 0, 3.0, W(0, 'Not'), t1))
    item('intro', 0, W(0, 'Not') - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK', 'A 1-3-1 ZONE'],
         sub='Read it, stretch it, punish its rotations.', code='E2AL-014')
    item('point', W(0, 'Not') + 0.2, S(1) - 0.1, heading='In this lesson', items=[
        {'text': 'Not one memorized play', 'at': r3(W(0, 'memorized') - 0.2)},
        {'text': 'The reads that beat it', 'at': r3(W(0, 'reads') - 0.1)},
        {'text': 'Every time the defense moves', 'at': r3(W(0, 'every') - 0.1)}])
    # line 1: the 1-3-1 was built in 'The 1-3-1 Zone Defense' (SYS-11: cited by TITLE, the 'In lesson thirteen' inciso
    # is cut from the voice), now we break it
    t0 = cut['c1b']
    cut['ch2'] = r3(S(2) - 1.0)
    t1 = cut['ch2']
    p0 = c['p_corner_c'] + 0.9
    add('01-break', t0, 'c2-shift', RM(t0, t1, [(t0, p0)] + run(t0 + 0.2, p0, min(c['p_lwing_c'] + 0.2, p0 + (t1 - t0 - 0.4)), 1.0)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1, hull=True)] + passes('c2-shift', c['p_back'] - 0.1, 99, t0, t1))
    item('caption', S(1) - 0.05, W(1, 'Now') - 0.05, text='THE 1-3-1 ZONE DEFENSE', tone='white')
    item('caption', W(1, 'Now'), t1 + 0.1, text='NOW WE BREAK IT')

    # ============================================================================== CH2 WEAKNESSES OF THE 1-3-1
    t0 = cut['ch2']
    item('chapter', t0, S(2) + 0.6, n=2, total=NCH, title='WEAKNESSES OF THE 1-3-1', sub='where the zone is thin')
    cut['c2trap'] = r3(S(3) - 0.25)
    t1 = cut['c2trap']
    tb = W(2, 'Three')
    add('02-structure', t0, 'c2-shift', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [links(W(2, 'Three'), t1), band(['X2', 'X3', 'X4'], tb, t1, WHITE, 0.2), protect(W(2, 'baseline') - 0.2, t1)],
        pins([('X1', 'CHASER', W(2, 'chaser') - 0.1, t1, 'gold'), ('X2', 'WING', W(2, 'wings') - 0.1, t1, 'gold'), ('X4', 'WING', W(2, 'wings'), t1, 'gold'),
              ('X3', 'MIDDLE', W(2, 'middle', 1) - 0.1, t1, 'gold'), ('X5', 'BASELINE', W(2, 'baseline') - 0.1, t1, 'gold')]))
    item('caption', W(2, 'One') - 0.1, tb - 0.15, text='1 · THE CHASER')
    item('caption', tb, W(2, 'And') - 0.1, text='3 · THE MIDDLE LINE')
    item('caption', W(2, 'And'), t1 + 0.1, text='1 · THE BASELINE DEFENDER', sub='behind them all')
    # line 3: built to trap (wing trap at game speed)
    t0 = cut['c2trap']
    cut['c2spots'] = r3(S(4) - 0.25)
    t1 = cut['c2spots']
    wt = m['c9-wingtrap']
    seg('02-trap', 'c9-wingtrap', t0, t1, 0.0, wt['p_out_c'] + 0.4, [key(t0, CAM_R), key(t1, push(CAM_R, 0.96), 'linear')],
        [links(t0, W(3, 'trap')), band(['X1', 'X4'], W(3, 'trap') - 0.1, t1, WHITE, 0.22)], hi=0.8)
    item('caption', S(3), W(3, 'long') - 0.1, text='BUILT TO TRAP', tone='white')
    item('caption', W(3, 'long'), W(3, 'But') - 0.1, text='LONG ARMS · PASSING LANES', tone='white')
    item('caption', W(3, 'But'), t1 + 0.1, text='BUT IT HAS CLEAR WEAK SPOTS')
    # line 4: the weak spots, frozen zone
    t0 = cut['c2spots']
    cut['c2dist'] = r3(S(5) - 0.25)
    t1 = cut['c2dist']
    tw = dict(base=W(4, 'baseline'), short=W(4, 'short'), gaps=W(4, 'gaps'), skip=W(4, 'skip'))
    add('02-spots', t0, 'c2-shift', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1), ring('X5', tw['base'] - 0.2, tw['short'], WHITE, 0.95, True),
                           space(0, 0.75, tw['base'] - 0.1, t1, 0.6, 4.6, 0), space(6.85, 1.25, tw['base'] + 0.5, t1, 0.8), space(-6.85, 1.25, tw['base'] + 0.6, t1, 0.8),
                           space(4.25, 0.95, tw['short'] - 0.1, t1, 0.7), space(-4.25, 0.95, tw['short'], t1, 0.7),
                           space(2.6, 7.3, tw['gaps'] - 0.1, t1, 0.75), space(-2.6, 7.3, tw['gaps'], t1, 0.75),
                           ring('X5', tw['skip'] - 0.1, t1, WHITE, 0.95, True)])
    item('caption', S(4), tw['short'] - 0.1, text='ONE DEFENDER · THE WHOLE BASELINE', sub='and both corners')
    item('caption', tw['short'], tw['gaps'] - 0.1, text='SHORT CORNERS', sub='behind the wings')
    item('caption', tw['gaps'], tw['skip'] - 0.1, text='WIDE GAPS BESIDE THE CHASER')
    item('caption', tw['skip'], t1 + 0.1, text='EVERY SKIP PASS', sub='forces a long rotation')
    # line 5: every weakness is a distance (the corner pass, the baseline defender runs)
    t0 = cut['c2dist']
    cut['ch3'] = r3(S(6) - 1.0)
    t1 = cut['ch3']
    seg('02-distance', 'c2-shift', t0, t1, c['p_wing'] - 0.3, c['p_corner_c'] + 1.0, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [links(t0, t1), prev(DEF, c['p_corner'] - 0.05, c['p_corner_c'] + 1.0, W(5, 'Make') - 0.2, t1), ring('X5', W(5, 'run') - 0.2, t1, WHITE, 0.95, True)]
        + passes('c2-shift', c['p_wing'] - 0.1, c['p_corner'] + 0.1, t0, t1), g=S(5) + 0.2, lo=0.4, hi=0.8)
    item('caption', S(5), W(5, 'Make') - 0.1, text='WEAKNESS = DISTANCE')
    item('caption', W(5, 'Make'), t1 + 0.1, text='MAKE THE DEFENSE RUN', sub='the distance becomes an open shot')

    # ===================================================================================== CH3 OFFENSIVE POSITIONING
    t0 = cut['ch3']
    item('chapter', t0, S(6) + 1.4, n=3, total=NCH, title='OFFENSIVE POSITIONING', sub='in the gaps, between the lines')
    cut['c3good'] = r3(W(6, 'line', 1) - 0.2)
    t1 = cut['c3good']
    add('03-bad', t0, 'c3-bad', RM(t0, t1, [(t0, 0.6)] + run(t0 + 0.3, 0.6, min(m['c3-bad']['end'] - 0.2, 0.6 + (t1 - t0 - 0.3)), 1.0)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1) + [links(t0, t1)],
        pins([('O2', 'IN FRONT', W(6, 'front') - 0.1, t1, 'red'), ('O4', 'IN FRONT', W(6, 'front'), t1, 'red'), ('O5', 'IN FRONT', W(6, 'front') + 0.1, t1, 'red')]))
    item('badge', t0 + 0.6, t1, text='IN FRONT OF THE DEFENDERS', tone='red')
    # balanced alignment (rest of line 6 + line 7): frozen, every spot named
    t0 = cut['c3good']
    cut['c3threats'] = r3(S(8) - 0.25)
    t1 = cut['c3threats']
    # V3 (C-014-1): O5 waits on the free-throw line and FLASHES into the gap behind the middle line on "One player in
    # the high post" (play 0 -> 1.1 s), then the picture holds (no offensive 3 seconds: he leaves in the next shot)
    add('03-good', t0, 'c3-good', RM(t0, t1, [(t0, 0.0)] + run(W(7, 'One') - 0.85, 0.0, 1.1, 1.0)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [links(t0, t1), space(2.3, 8.3, W(6, 'gaps') - 0.1, W(7, 'One') - 0.1, 0.8), space(-2.3, 8.3, W(6, 'gaps'), W(7, 'One') - 0.1, 0.8),
                           space(0.9, 4.4, W(6, 'between') - 0.1, W(7, 'One') - 0.1, 0.7)],
        pins([('O1', 'GAP', W(7, 'guards') - 0.1, t1, 'gold'), ('O2', 'GAP', W(7, 'guards'), t1, 'gold'), ('O5', 'HIGH POST', W(7, 'high') - 0.1, t1, 'gold'),
              ('O3', 'CORNER', W(7, 'baseline') - 0.1, t1, 'gold'), ('O4', 'CORNER', W(7, 'baseline'), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='BALANCED ALIGNMENT')
    item('caption', W(7, 'Two'), W(7, 'One') - 0.1, text='GUARDS BESIDE THE CHASER')
    item('caption', W(7, 'One'), W(7, 'And') - 0.1, text='HIGH POST', sub='flash behind the middle line')
    item('caption', W(7, 'And'), t1 + 0.1, text='TWO ON THE BASELINE', sub='corners or short corners')
    # line 8: two threats for every defender
    t0 = cut['c3threats']
    cut['ch4'] = r3(S(9) - 1.0)
    t1 = cut['ch4']
    g3 = m['c3-good']
    seg('03-threats', 'c3-good', t0, t1, 1.1, g3['two_corners'] + 0.5, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [links(t0, t1), cov('X1', 'O1', W(8, 'two') - 0.1, W(8, 'and') - 0.1, GOLD), cov('X1', 'O2', W(8, 'two'), W(8, 'and') - 0.1, GOLD),
         cov('X5', 'O3', W(8, 'corners') - 0.2, t1, GOLD), cov('X5', 'O4', W(8, 'corners') - 0.1, t1, GOLD), ring('X5', W(8, 'baseline') - 0.1, t1, WHITE, 0.95, True)]
        + passes('c3-good', 0, 9, t0, t1), lo=0.5)
    item('caption', S(8), W(8, 'and') - 0.1, text='EVERY DEFENDER · TWO THREATS')
    item('caption', W(8, 'and'), t1 + 0.1, text='THE BASELINE DEFENDER · TWO CORNERS')

    # ===================================================================================== CH4 THE TWO-GUARD FRONT
    t0 = cut['ch4']
    item('chapter', t0, S(9) + 1.4, n=4, total=NCH, title='THE TWO-GUARD FRONT', sub='one chaser, two guards')
    cut['c4step'] = r3(S(10) - 0.25)
    t1 = cut['c4step']
    w4 = m['c4-wing']
    seg('04-chaser', 'c4-wing', t0, t1, 0.3, w4['p_guard_c'] + 0.12, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95))],
        [links(t0, t1), cov('X1', 'O1', W(9, 'chaser') - 0.1, W(9, 'Whichever') - 0.1, GOLD), cov('X1', 'O2', W(9, 'chaser'), W(9, 'Whichever') - 0.1, GOLD)]
        + passes('c4-wing', 0, 1.5, t0, t1, GOLD), g=W(9, 'Whichever') - 0.4,
        pn=pins([('X1', 'ONE CHASER', W(9, 'chaser') - 0.2, W(9, 'Whichever') - 0.1, 'white'), ('O2', 'SPACE', W(9, 'space') - 0.2, t1, 'gold')]), lo=0.5)
    item('caption', S(9), W(9, 'Whichever') - 0.1, text='TWO ON ONE')
    item('caption', W(9, 'Whichever'), t1 + 0.1, text='WHICHEVER HE TAKES, THE OTHER HAS SPACE')
    # line 10: a wing steps up -> the gap behind him -> the wing (shot), then the high post
    t0 = cut['c4step']
    cut['c4hp'] = r3(W(10, 'or') - 0.15)
    t1 = cut['c4hp']
    p0 = w4['p_guard_c'] + 0.12
    add('04-stepup', t0, 'c4-wing', RM(t0, t1, [(t0, p0), (W(10, 'steps') + 0.2, w4['stepup'] + 0.15), (W(10, 'opens') - 0.1, w4['p_wing'] - 0.05)]
                                         + run(W(10, 'opens'), w4['p_wing'], w4['shot_in'] + 0.4, 0.9)),
        [key(t0, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [links(t0, W(10, 'steps')), space(5.05, 7.0, W(10, 'opens') - 0.2, t1, 0.85), dash('O2', 'O3', w4['p_wing'], w4['p_wing_c'], t0, t1, GOLD)],
        pins([('X4', 'STEPS UP', W(10, 'steps') - 0.1, W(10, 'opens') - 0.2, 'white'), ('O3', 'THE GAP BEHIND HIM', W(10, 'opens') - 0.1, t1, 'gold')]))
    item('caption', S(10), W(10, 'That') - 0.1, text='A WING OFTEN STEPS UP TO HELP', tone='white')
    item('caption', W(10, 'That'), t1 + 0.1, text='THE GAP BEHIND HIM OPENS')
    t0 = cut['c4hp']
    cut['c4move'] = r3(S(11) - 0.25)
    t1 = cut['c4move']
    h4 = m['c4-hp']
    seg('04-hp', 'c4-hp', t0, t1, h4['p_hp'] - 0.4, h4['p_hp_c'] + 0.4, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [ring('O5', h4['p_hp'], t1, GOLD, 0.95)] + passes('c4-hp', h4['p_hp'] - 0.1, h4['p_hp'] + 0.1, t0, t1, GOLD),
        pn=pins([('O5', 'OR THE HIGH POST', t0 + 0.1, t1, 'gold')]), lo=0.4)
    # line 11: do not dribble at the chaser, move the ball between the guards (the whole action at game speed)
    t0 = cut['c4move']
    cut['ch5'] = r3(S(12) - 1.0)
    t1 = cut['ch5']
    seg('04-move', 'c4-hp', t0, t1, 0.4, h4['shot_in'] + 0.4, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [links(t0, t1)] + passes('c4-hp', 0, 99, t0, t1, GOLD), g=W(11, 'Move') - 0.3, lo=0.6)
    item('caption', S(11), W(11, 'Move') - 0.1, text="DON'T DRIBBLE AT HIM", tone='red')
    item('caption', W(11, 'Move'), W(11, 'and') - 0.1, text='BALL BETWEEN THE GUARDS')
    item('caption', W(11, 'and'), t1 + 0.1, text='MAKE THE ZONE CHOOSE')

    # ===================================================================================== CH5 ATTACKING THE CORNERS
    t0 = cut['ch5']
    item('chapter', t0, S(12) + 1.4, n=5, total=NCH, title='ATTACKING THE CORNERS', sub='the hardest pass to guard')
    cut['c5rim'] = r3(S(13) - 0.25)
    t1 = cut['c5rim']
    cm = m['c5-middle']
    seg('05-corner', 'c5-middle', t0, t1, 0.2, cm['p_corner'] + 0.3, [key(t0, CAM_R), key(t1, CAM_R)],
        [links(t0, t1), ring('X5', W(12, 'baseline') - 0.1, t1, WHITE, 0.95, True)] + passes('c5-middle', 0, 1.0, t0, t1, GOLD),
        g=W(12, 'In') - 0.6, pn=pins([('O3', 'CORNER', W(12, 'corner') - 0.1, t1, 'gold'), ('X5', 'RUNS OUT · MOST VERSIONS', W(12, 'baseline') - 0.1, t1, 'white')]), lo=0.5)
    item('caption', S(12), W(12, 'In') - 0.1, text='THE CORNER · HARDEST PASS')
    item('caption', W(12, 'In'), t1 + 0.1, text='VERSION A · THE BASELINE DEFENDER RUNS OUT', tone='white')
    # line 13 (V5, owner 20 Dec, 2:02): he runs out, the rim is empty, the middle defender drops, the high post opens.
    # Two reads with the real defenders: read 1 = high post free -> pass inside; read 2 = the CHASER sinks to close that
    # pass -> the weak-side wing is wide open (X2 sits on the rim) -> skip over the top.
    t0 = cut['c5rim']
    cut['c5skip'] = r3(W(13, 'But') - 0.25)
    t1 = cut['c5skip']
    p0 = cm['p_corner'] + 0.3
    add('05-middle', t0, 'c5-middle', RM(t0, t1, [(t0, p0), (W(13, 'drop') + 0.1, cm['p_hp'] - 0.05)]
                                          + run(W(13, 'pass') - 0.3, cm['p_hp'] - 0.05, cm['p_hp_c'] + 0.7, fit_rate(W(13, 'pass') - 0.3, t1 - 0.4, cm['p_hp'] - 0.05, cm['p_hp_c'] + 0.7, 0.5, 1.0))),
        [key(t0, CAM_R), key(W(13, 'opens'), CAM_R), key(t1, CAM_MAIN)],
        markers(t0, t1) + [space(0, 1.7, W(13, 'rim') - 0.2, W(13, 'opens'), 0.85), ring('X3', W(13, 'drop') - 0.3, t1, WHITE, 0.95),
                           space(0.55, 5.0, W(13, 'opens') - 0.2, W(13, 'pass') - 0.1, 0.8),
                           dash('O3', 'O5', cm['p_hp'], cm['p_hp_c'], W(13, 'pass') - 0.3, t1, GOLD)],
        pins([('X5', 'RUNS OUT', S(13) + 0.1, W(13, 'rim') - 0.1, 'white'), ('X3', 'DROPS', W(13, 'drop') - 0.2, W(13, 'opens') - 0.1, 'white'),
              ('O5', 'HIGH POST OPENS', W(13, 'opens') - 0.1, t1, 'gold')]))
    item('caption', W(13, 'rim') - 0.2, W(13, 'the', 1) - 0.1, text='THE RIM IS EMPTY')
    item('caption', W(13, 'the', 1), W(13, 'If') - 0.1, text='MIDDLE DEFENDER DROPS · HIGH POST OPENS')
    item('caption', W(13, 'If'), t1 + 0.1, text='READ 1 · HIGH POST FREE · PASS INSIDE')
    t0 = cut['c5skip']
    cut['c5wing'] = r3(S(14) - 0.25)
    t1 = cut['c5wing']
    ck = m['c5-skip']
    q0 = ck['p_corner_c'] + 0.3
    add('05-skip', t0, 'c5-skip', RM(t0, t1, [(t0, q0)] + run(W(13, 'chaser') - 0.1, q0, ck['p_skip'] - 0.1, 0.6)
                                      + run(W(13, 'Skip') - 0.1, ck['p_skip'] - 0.1, ck['shot_in'] + 0.4, fit_rate(W(13, 'Skip') - 0.1, t1 - 0.3, ck['p_skip'] - 0.1, ck['shot_in'] + 0.4, 0.6, 1.0))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [ring('X1', W(13, 'chaser') - 0.2, t1, WHITE, 0.95), ring('X2', W(13, 'weakside') - 0.1, W(13, 'Skip'), WHITE, 0.95),
                           space(-5.05, 6.9, W(13, 'weakside') - 0.2, W(13, 'Skip') + 0.6, 0.95),
                           dash('O3', 'O1', ck['p_skip'], ck['p_skip_c'], W(13, 'Skip') - 0.2, t1, GOLD)],
        pins([('X1', 'CHASER SINKS', W(13, 'chaser') - 0.1, W(13, 'Skip') - 0.1, 'white'), ('X2', 'ON THE RIM', W(13, 'weakside') - 0.1, W(13, 'Skip') - 0.1, 'white'),
              ('O1', 'WEAK-SIDE WING · WIDE OPEN', W(13, 'weakside') - 0.1, t1, 'gold')]))
    item('caption', W(13, 'But') - 0.05, W(13, 'the', 5) - 0.1, text='READ 2 · THE CHASER SINKS', tone='white')
    item('caption', W(13, 'the', 5), W(13, 'Skip') - 0.1, text='WEAK-SIDE WING · WIDE OPEN')
    item('caption', W(13, 'Skip'), t1 + 0.1, text='SKIP IT OVER THE TOP')
    # line 14 (V5, owner 20 Dec, 2:15): version B, the wing defender takes the corner. The baseline defender STAYS HOME:
    # the short corner is covered (never drawn as open). Open spots = high post + weak-side wing; middle defender sinks ->
    # high post, steps up -> skip to the weak-side wing.
    t0 = cut['c5wing']
    cut['c5wskip'] = r3(W(14, 'If', 1) - 0.25)
    t1 = cut['c5wskip']
    cw = m['c5-wing']
    hold = cw['p_hp'] - 0.15
    add('05-wing', t0, 'c5-wing', RM(t0, t1, [(t0, 0.4)] + run(S(14) + 0.1, 0.4, hold, fit_rate(S(14) + 0.1, W(14, 'covered'), 0.4, hold, 0.5, 1.0))
                                      + run(W(14, 'pass') - 0.3, hold, cw['shot_in'] + 0.3, fit_rate(W(14, 'pass') - 0.3, t1 - 0.3, hold, cw['shot_in'] + 0.3, 0.6, 1.0))),
        [key(t0, CAM_R), key(W(14, 'Now'), CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, W(14, 'corner')), ring('X5', W(14, 'baseline') - 0.2, W(14, 'Now'), WHITE, 0.95, True),
                           space(0.4, 5.15, W(14, 'high') - 0.2, W(14, 'pass') + 0.4, 0.85), space(-5.05, 6.9, W(14, 'weakside') - 0.2, t1, 0.95),
                           ring('X3', W(14, 'middle') - 0.2, t1, WHITE, 0.95),
                           dash('O3', 'O5', cw['p_hp'], cw['p_hp_c'], W(14, 'pass') - 0.3, t1, GOLD)],
        pins([('X4', 'TAKES THE CORNER', W(14, 'corner') - 0.2, W(14, 'baseline') - 0.35, 'white'),
              ('X5', 'STAYS HOME · SHORT CORNER COVERED', W(14, 'baseline') - 0.1, W(14, 'Now') - 0.1, 'white'),
              ('O5', 'HIGH POST', W(14, 'high') - 0.1, t1, 'gold'), ('O1', 'WEAK-SIDE WING', W(14, 'weakside') - 0.1, t1, 'gold'),
              ('X3', 'SINKS', W(14, 'sinks') - 0.1, W(14, 'pass') + 0.5, 'white')]))
    item('caption', S(14), W(14, 'baseline') - 0.35, text='VERSION B · WING DEFENDER TO THE CORNER', tone='white')
    item('caption', W(14, 'baseline') - 0.25, W(14, 'Now') - 0.1, text='SHORT CORNER COVERED · BASELINE DEFENDER STAYS HOME', tone='white')
    item('caption', W(14, 'Now'), W(14, 'If') - 0.1, text='OPEN: HIGH POST · WEAK-SIDE WING')
    item('caption', W(14, 'If'), t1 + 0.1, text='MIDDLE DEFENDER SINKS · PASS TO THE HIGH POST')
    t0 = cut['c5wskip']
    cut['ch6'] = r3(S(15) - 1.0)
    t1 = cut['ch6']
    cs = m['c5-wing-skip']
    r0 = cs['wing_down'] + 0.1
    add('05-wing-skip', t0, 'c5-wing-skip', RM(t0, t1, [(t0, r0)] + run(W(14, 'steps') - 0.2, r0, cs['p_skip'] - 0.1, 0.7)
                                               + run(W(14, 'skip') - 0.1, cs['p_skip'] - 0.1, cs['shot_in'] + 0.4, fit_rate(W(14, 'skip') - 0.1, t1 - 0.3, cs['p_skip'] - 0.1, cs['shot_in'] + 0.4, 0.6, 1.0))),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [ring('X3', t0 + 0.1, t1, WHITE, 0.95), space(-5.05, 6.9, W(14, 'skip') - 0.3, W(14, 'skip') + 0.8, 0.95),
                           dash('O3', 'O1', cs['p_skip'], cs['p_skip_c'], W(14, 'skip') - 0.2, t1, GOLD)],
        pins([('X3', 'STEPS UP', W(14, 'steps') - 0.1, t1, 'white'), ('O1', 'SKIP · WEAK-SIDE WING', W(14, 'skip') - 0.1, t1, 'gold')]))
    item('caption', W(14, 'If', 1), t1 + 0.1, text='SKIP TO THE WEAK-SIDE WING', sub='the middle defender steps up')

    # ======================================================================= CH6 BASELINE MOVEMENT & SHORT CORNER
    t0 = cut['ch6']
    item('chapter', t0, S(15) + 1.4, n=6, total=NCH, title='BASELINE MOVEMENT & SHORT CORNER', sub='move behind the zone')
    cut['c6run'] = r3(S(16) - 0.25)
    t1 = cut['c6run']
    cl = m['c6-lay']
    seg('06-eyes', 'c6-lay', t0, t1, 0.2, cl['p_wing_c'], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [links(t0, t1), ring('X5', S(15), t1, WHITE, 0.95), space(0, 0.75, W(15, 'baseline', 1) - 0.2, t1, 0.6, 5.0, 0)] + passes('c6-lay', 0, 2.5, t0, t1),
        pn=pins([('X5', 'EYES ON THE BALL', W(15, 'watches') - 0.1, t1, 'white')]), lo=0.5)
    # line 16: the runner, corner to corner, under the defense
    t0 = cut['c6run']
    cut['c6sc'] = r3(S(17) - 0.25)
    t1 = cut['c6sc']
    seg('06-runner', 'c6-lay', t0, t1, cl['p_wing_c'], cl['p_sc_c'] + 0.3, [key(t0, CAM_MAIN), key(t1, CAM_BASE)],
        [links(t0, t1), route('O4', cl['run'], cl['p_sc'], t0, t1), ring('X5', W(16, 'before') - 0.2, t1, WHITE, 0.95)]
        + passes('c6-lay', cl['p_wing'], 99, t0, t1, GOLD), g=S(16) + 0.2,
        pn=pins([('O4', 'RUNNER', S(16) + 0.1, W(16, 'under') - 0.1, 'gold'), ('O4', 'UNDER THE DEFENSE', W(16, 'under') - 0.1, W(16, 'arrives') - 0.1, 'gold'),
                 ('O4', 'BALL SIDE FIRST', W(16, 'arrives') - 0.1, t1, 'gold')]), lo=0.4)
    item('caption', S(16), t1 + 0.1, text='CORNER TO CORNER, UNDER THE DEFENSE')
    # line 17: the short corner reads (layup / dump-off / kick)
    t0 = cut['c6sc']
    cut['c6dump'] = r3(W(17, 'dumpoff') - 0.25)
    t1 = cut['c6dump']
    add('06-sc-layup', t0, 'c6-lay', RM(t0, t1, [(t0, cl['p_sc_c'] + 0.3), (W(17, 'face') + 0.3, cl['p_sc_c'] + 0.9), (W(17, 'layup') - 0.3, cl['gather'] - 0.3)]
                                           + run(W(17, 'layup') - 0.3, cl['gather'] - 0.3, cl['layup_in'] + 0.4, 0.9)),
        [key(t0, CAM_BASE), key(t1, CAM_BASE)],
        markers(t0, t1) + [space(4.25, 0.95, t0, W(17, 'Catch'), 0.75), ring('O4', W(17, 'Catch') - 0.1, t1, GOLD, 0.95)],
        pins([('O4', 'BEHIND THE WING', S(17) + 0.2, W(17, 'Catch') - 0.1, 'gold'), ('O4', 'FACE THE RIM', W(17, 'face') - 0.1, W(17, 'layup') - 0.3, 'gold'),
              ('O4', 'LAYUP', W(17, 'layup') - 0.2, t1, 'gold')]))
    item('caption', S(17), W(17, 'Catch') - 0.1, text='THE SHORT CORNER', sub='behind the wing, beside the baseline defender')
    item('caption', W(17, 'layup') - 0.3, t1, text='READ 1 · THE LAYUP', sub='face the rim, then finish')
    t0 = cut['c6dump']
    cut['c6kick'] = r3(W(17, 'kick') - 0.25)
    t1 = cut['c6kick']
    cd = m['c6-dump']
    seg('06-sc-dump', 'c6-dump', t0, t1, cd['p_dump'] - 0.5, cd['shot_in'] + 0.3, [key(t0, CAM_BASE), key(t1, CAM_BASE)],
        [ring('X5', t0 + 0.1, t1, WHITE, 0.95), dash('O4', 'O5', cd['p_dump'], cd['p_dump_c'], t0, t1, GOLD)],
        pn=pins([('X5', 'STEPS TO THE BALL', t0 + 0.2, t0 + 1.3, 'white'), ('O5', 'DUMP-OFF', t0 + 1.3, t1, 'gold')]), hi=0.95)
    item('caption', t0 + 0.05, t1, text='READ 2 · THE DUMP-OFF')
    t0 = cut['c6kick']
    cut['ch7'] = r3(S(18) - 1.0)
    t1 = cut['ch7']
    ck = m['c6-kick']
    seg('06-sc-kick', 'c6-kick', t0, t1, ck['p_kick'] - 0.6, ck['shot_in'] + 0.4, [key(t0, CAM_BASE), key(t1, CAM_BASE)],
        [ring('X4', t0 + 0.1, t1, WHITE, 0.95), dash('O4', 'O3', ck['p_kick'], ck['p_kick_c'], t0, t1, GOLD)],
        pn=pins([('O3', 'KICK TO THE CORNER', t0 + 0.4, t1, 'gold')]), hi=0.95)
    item('caption', t0 + 0.05, t1, text='READ 3 · THE KICK TO THE CORNER')

    # ===================================================================================== CH7 USING THE HIGH POST
    t0 = cut['ch7']
    item('chapter', t0, S(18) + 1.4, n=7, total=NCH, title='USING THE HIGH POST', sub='the middle of the zone')
    cut['c7reads'] = r3(S(19) - 0.25)
    t1 = cut['c7reads']
    cs = m['c7-stepup']
    seg('07-hp', 'c7-stepup', t0, t1, 0.0, cs['p_hp_c'] + 0.35, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95))],
        [links(t0, W(18, 'One')), band(DEF, W(18, 'decide') - 0.2, t1, WHITE, 0.14), ring('O5', W(18, 'high') - 0.1, t1, GOLD, 1.0)]
        + passes('c7-stepup', 0, 3.0, t0, t1, GOLD), g=S(18) + 0.4,
        pn=pins([('O5', 'HIGH POST', W(18, 'high') - 0.1, t1, 'gold')]), lo=0.5)
    item('caption', S(18), W(18, 'One') - 0.1, text='THE MIDDLE OF THE ZONE')
    item('caption', W(18, 'One'), t1 + 0.1, text='ONE CATCH · THE DEFENSE HAS TO DECIDE', sub='step up · pinch · collapse', tone='white')
    # line 19: the three high-post reads
    t0 = cut['c7reads']
    cut['c7pinch'] = r3(W(19, 'if', 1) - 0.2)
    t1 = cut['c7pinch']
    add('07-read-stepup', t0, 'c7-stepup', RM(t0, t1, [(t0, cs['p_hp_c'] - 0.3), (W(19, 'if') - 0.1, cs['face'] + 0.2), (W(19, 'pass') - 0.2, cs['p_base'] + 0.05)]
                                                + run(W(19, 'pass') - 0.2, cs['p_base'] + 0.05, cs['layup_in'] + 0.4, 0.9)),
        [key(t0, CAM_MAIN), key(W(19, 'if'), CAM_MAIN), key(t1, push(CAM_MAIN, 0.93))],
        markers(t0, t1) + [ring('O5', t0, W(19, 'if'), GOLD, 1.0), ring('X5', W(19, 'baseline') - 0.2, t1, WHITE, 0.95, True),
                           dash('O5', 'O4', cs['p_base'], cs['p_base_c'], t0, t1, GOLD)],
        pins([('O5', 'CATCH · PIVOT · FACE', S(19), W(19, 'if') - 0.1, 'gold'), ('X5', 'STEPS UP', W(19, 'steps') - 0.2, W(19, 'pass') - 0.1, 'white'),
              ('O4', 'BEHIND HIM', W(19, 'behind') - 0.2, t1, 'gold')]))
    item('caption', W(19, 'if'), t1, text='PASS BEHIND HIM', sub='the baseline defender steps up')
    t0 = cut['c7pinch']
    cut['c7shoot'] = r3(W(19, 'if', 2) - 0.2)
    t1 = cut['c7shoot']
    cp = m['c7-pinch']
    seg('07-read-pinch', 'c7-pinch', t0, t1, cp['p_hp_c'] - 0.2, cp['shot_in'] + 0.3, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [ring('X2', W(19, 'pinches') - 0.2, t1, WHITE, 0.95), dash('O5', 'O1', cp['p_kick'], cp['p_kick_c'], t0, t1, GOLD)],
        pn=pins([('X2', 'PINCHES', W(19, 'pinches') - 0.2, W(19, 'hit') - 0.1, 'white'), ('O1', 'OPEN SHOOTER', W(19, 'hit') - 0.1, t1, 'gold')]), hi=0.95)
    item('caption', t0 + 0.05, t1, text='HIT THE OPEN SHOOTER', sub='a wing pinches')
    t0 = cut['c7shoot']
    cut['c7deny'] = r3(S(20) - 0.25)
    t1 = cut['c7deny']
    ch = m['c7-shoot']
    seg('07-read-shoot', 'c7-shoot', t0, t1, ch['p_hp_c'] - 0.2, ch['shot_in'] + 0.4, [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95))],
        [ring('O5', t0 + 0.1, t1, GOLD, 1.0)], pn=pins([('O5', 'SHOOT OR ATTACK', W(19, 'shoot') - 0.2, t1, 'gold')]), hi=0.95)
    item('caption', t0 + 0.05, t1, text='SHOOT OR ATTACK', sub='nobody comes')
    # line 20: the middle defender denies it, flash when his head turns
    t0 = cut['c7deny']
    cut['ch8'] = r3(S(21) - 1.0)
    t1 = cut['ch8']
    add('07-flash', t0, 'c7-stepup', RM(t0, t1, [(t0, 0.2), (W(20, 'head') + 0.3, cs['head'] + 0.05)] + run(W(20, 'flash') - 0.1, cs['flash'], cs['p_hp_c'] + 0.5, 0.45)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.92))],
        markers(t0, t1) + [ring('X3', S(20), t1, WHITE, 0.95), route('O5', cs['flash'], cs['p_hp_c'], W(20, 'flash') - 0.2, t1),
                           dash('O2', 'O5', cs['p_hp'], cs['p_hp_c'], t0, t1, GOLD)],
        pins([('X3', 'DENIES', S(20) + 0.2, W(20, 'head') - 0.2, 'white'), ('X3', 'HEAD TURNS', W(20, 'head') - 0.2, W(20, 'two') - 0.2, 'white'),
              ('O5', 'FLASH', W(20, 'flash') - 0.1, W(20, 'two') - 0.2, 'gold'), ('O5', 'TWO HANDS · READY TO TURN', W(20, 'two') - 0.2, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='THE FLASH · SLOW MOTION')

    # ===================================================================================== CH8 SKIP PASSES & REVERSAL
    t0 = cut['ch8']
    item('chapter', t0, S(21) + 1.4, n=8, total=NCH, title='SKIP PASSES & BALL REVERSAL', sub='faster than the zone can shift')
    cut['c8skip'] = r3(S(22) - 0.25)
    t1 = cut['c8skip']
    rv = m['c8-reversal']
    seg('08-reversal', 'c8-reversal', t0, t1, 0.3, rv['shot_in'] + 0.4, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [links(t0, t1)] + passes('c8-reversal', 0, 99, t0, t1, GOLD), g=S(21) + 0.3, lo=0.75)
    item('caption', S(21), t1 + 0.1, text='TWO QUICK PASSES', sub='before the zone can shift')
    t0 = cut['c8skip']
    cut['c8run'] = r3(S(23) - 0.25)
    t1 = cut['c8run']
    sk = m['c8-skip']
    add('08-skip', t0, 'c8-skip', RM(t0, t1, [(t0, 0.0), (W(22, 'over') - 0.3, sk['p_skip'] - 0.05)] + run(W(22, 'over') - 0.3, sk['p_skip'] - 0.05, sk['p_skip_c'] + 0.4, 0.4)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), dash('O2', 'O4', sk['p_skip'], sk['p_skip_c'], t0, t1, GOLD), ring('X3', W(22, 'blocks') - 0.2, t1, WHITE, 0.95),
                           ring('O4', W(22, 'receiver') - 0.2, t1, GOLD, 0.95)],
        pins([('O4', 'READY', W(22, 'ready') - 0.2, t1, 'gold')]))
    item('caption', S(22), W(22, 'Lob') - 0.1, text='OVER THE TOP', sub='one side straight to the other')
    item('caption', W(22, 'Lob'), t1 + 0.1, text='LOB ONLY IF A DEFENDER BLOCKS THE LANE', sub='and only to a ready receiver', tone='white')
    item('badge', W(22, 'over') - 0.3, t1, text='SKIP PASS · SLOW MOTION')
    t0 = cut['c8run']
    cut['ch9'] = r3(S(24) - 1.0)
    t1 = cut['ch9']
    seg('08-longrun', 'c8-skip', t0, t1, sk['p_skip'] - 0.2, sk['shot_in'] + 0.4, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [prev(['X5'], sk['p_skip'] - 0.1, sk['p_skip_c'] + 0.4, W(23, 'longest') - 0.3, t1), ring('X5', W(23, 'baseline') - 0.2, t1, WHITE, 0.95, True),
         dash('O2', 'O4', sk['p_skip'], sk['p_skip_c'], t0, t1, GOLD)], g=S(23) + 0.4,
        pn=pins([('X5', 'CORNER TO CORNER', W(23, 'longest') - 0.2, W(23, 'shooter') - 0.25, 'white'), ('O4', 'FEET SET · EYES ON THE RIM', W(23, 'shooter') - 0.25, t1, 'gold')]), lo=0.45)
    item('caption', S(23), W(23, 'shooter') - 0.25, text='THE LONGEST RUN IN THE ZONE', tone='white')

    # ===================================================================================== CH9 ESCAPING TRAPS
    t0 = cut['ch9']
    item('chapter', t0, S(24) + 1.4, n=9, total=NCH, title='ESCAPING TRAPS', sub='stay calm · spacing · footwork · outlets')
    cut['c9ctrap'] = r3(W(24, 'corner') - 0.3)
    t1 = cut['c9ctrap']
    seg('09-wingtrap', 'c9-wingtrap', t0, t1, 0.0, wt['trap'] + 0.6, [key(t0, CAM_R), key(t1, CAM_R)],
        [band(['X1', 'X4'], W(24, 'traps') - 0.1, t1, WHITE, 0.22)], g=S(24), lo=0.5, hi=0.9)

    t0 = cut['c9ctrap']
    cut['c9escape'] = r3(S(25) - 0.25)
    t1 = cut['c9escape']
    ct = m['c9-cornertrap']
    seg('09-cornertrap', 'c9-cornertrap', t0, t1, ct['trap'] - 0.9, ct['trap'] + 0.5, [key(t0, CAM_R), key(t1, CAM_R)],
        [band(['X4', 'X5'], t0 + 0.6, t1, WHITE, 0.22)], lo=0.5, hi=0.9)
    item('caption', S(24), W(24, 'Staying') - 0.2, text='WING-CORNER TRAPS', tone='white')
    item('caption', W(24, 'Staying') - 0.2, t1 + 0.1, text='STAY CALM', sub='and escape with spacing, footwork and ready outlets')
    # line 25 (V3, audit 014-04) part 1: BEFORE the trap closes: move it early / retreat dribble, new angle, pass out
    t0 = cut['c9escape']
    cut['c9closed'] = r3(W(25, 'Once') - 0.25)
    t1 = cut['c9closed']
    rt = m['c9-retreat']
    add('09-retreat', t0, 'c9-retreat', RM(t0, t1, [(t0, 0.2), (W(25, 'retreat') - 0.1, rt['retreat']), (W(25, 'angle') + 0.1, rt['angle']),
                                                     (W(25, 'angle') + 0.4, rt['p_out']), (t1 - 0.05, min(rt['p_out_c'] + 0.6, rt['end']))]),
        [key(t0, CAM_R), key(t1, CAM_R)],
        markers(t0, t1) + [band(['X1', 'X4'], W(25, 'closes') - 0.2, W(25, 'angle'), WHITE, 0.2), route('O2', rt['retreat'], rt['angle'] - 0.1, W(25, 'retreat') - 0.2, t1, GOLD, True),
                           space(6.45, 5.25, W(25, 'space') - 0.1, t1, 0.8), dash('O2', 'O3', rt['p_out'], rt['p_out_c'], t0, t1, GOLD)],
        pins([('O2', 'READS THE TRAP EARLY', W(25, 'closes') - 0.1, W(25, 'retreat') - 0.1, 'gold'), ('O2', 'RETREAT DRIBBLE', W(25, 'retreat') - 0.1, W(25, 'angle') - 0.1, 'gold'),
              ('O3', 'NEW ANGLE · OPEN', W(25, 'angle') - 0.1, t1, 'gold')]))
    item('caption', S(25), t1 + 0.1, text='BEFORE IT CLOSES', sub='move it early · retreat dribble · change the angle')
    # line 25 part 2: ONCE it closes: stop, ball high, pivot away, find the outlet (slow motion)
    t0 = cut['c9closed']
    cut['c9outlets'] = r3(S(26) - 0.25)
    t1 = cut['c9outlets']
    add('09-escape', t0, 'c9-wingtrap', RM(t0, t1, [(t0, 0.55), (W(25, 'outlet') - 0.15, wt['p_out'] - 0.02)] + run(W(25, 'outlet') - 0.15, wt['p_out'] - 0.02, wt['p_out_c'] + 0.5, 0.7)),
        [key(t0, CAM_R), key(t1, push(CAM_R, 0.95))],
        markers(t0, t1) + [band(['X1', 'X4'], t0, W(25, 'outlet'), WHITE, 0.2), ring('O1', W(25, 'outlet') - 0.3, t1, GOLD, 0.95),
                           dash('O2', 'O1', wt['p_out'], wt['p_out_c'], t0, t1, GOLD)],
        pins([('O2', 'STOP', W(25, 'stop') - 0.1, W(25, 'keep') - 0.1, 'gold'), ('O2', 'BALL HIGH', W(25, 'keep') - 0.1, W(25, 'pivot') - 0.1, 'gold'),
              ('O2', 'PIVOT AWAY', W(25, 'pivot') - 0.1, W(25, 'find') - 0.1, 'gold'), ('O1', 'OUTLET', W(25, 'find') - 0.1, t1, 'gold')]))
    item('caption', W(25, 'Once'), t1 + 0.1, text='ONCE IT CLOSES')
    item('badge', t0 + 0.05, t1, text='ESCAPE THE TRAP · SLOW MOTION')
    # line 26: every trap leaves someone free (corner trap, three outlets)
    t0 = cut['c9outlets']
    cut['ch10'] = r3(S(27) - 1.0)
    t1 = cut['ch10']
    add('09-outlets', t0, 'c9-cornertrap', RM(t0, t1, [(t0, ct['p_corner_c']), (W(26, 'Have') - 0.2, ct['trap'] + 0.3)]
                                               + run(W(26, 'arrives') + 0.2, ct['trap'] + 0.3, ct['layup_in'] + 0.4, 0.8)),
        [key(t0, CAM_R), key(W(26, 'arrives'), CAM_R), key(t1, CAM_MAIN)],
        markers(t0, t1) + [band(['X4', 'X5'], W(26, 'Every') - 0.2, W(26, 'arrives'), WHITE, 0.2),
                           ring('O2', W(26, 'guard') - 0.2, t1, GOLD, 0.95), ring('O5', W(26, 'high') - 0.2, t1, GOLD, 0.95), ring('O4', W(26, 'short') - 0.2, t1, GOLD, 0.95)]
        + passes('c9-cornertrap', ct['p_out'] - 0.1, 99, t0, t1, GOLD),
        pins([('O2', 'GUARD BEHIND', W(26, 'guard') - 0.2, W(26, 'Have') - 0.1, 'gold'), ('O5', 'HIGH POST', W(26, 'high') - 0.2, W(26, 'Have') - 0.1, 'gold'),
              ('O4', 'SHORT CORNER', W(26, 'short') - 0.2, W(26, 'Have') - 0.1, 'gold')]))
    item('caption', S(26), W(26, 'Have') - 0.1, text='EVERY TRAP LEAVES SPACE BEHIND IT')
    item('caption', W(26, 'Have'), t1 + 0.1, text='THREE OUTLETS IN PLACE', sub='before the trap arrives')

    # ============================================================================ CH10 ATTACKING NUMERICAL ADVANTAGES
    t0 = cut['ch10']
    item('chapter', t0, S(27) + 1.4, n=10, total=NCH, title='ATTACKING NUMERICAL ADVANTAGES', sub='four against three')
    cut['c10out'] = r3(S(28) - 0.25)
    t1 = cut['c10out']
    cs10 = m['c10-short']
    add('10-4v3', t0, 'c10-short', RM(t0, t1, [(t0, 0.0)] + run(S(27) - 0.2, 0.0, cs10['trap'] + 0.4, 0.6)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [band(['X1', 'X4'], W(27, 'two') - 0.1, t1, WHITE, 0.22), band(['X2', 'X3', 'X5'], W(27, 'three') - 0.1, t1, WHITE, 0.12),
                           ring('O1', W(27, 'four') - 0.1, t1, GOLD, 0.9), ring('O3', W(27, 'four') - 0.05, t1, GOLD, 0.9), ring('O4', W(27, 'four'), t1, GOLD, 0.9),
                           ring('O5', W(27, 'four') + 0.05, t1, GOLD, 0.9)])
    item('caption', S(27), W(27, 'only') - 0.1, text='TWO DEFENDERS ON THE BALL', tone='white')
    item('caption', W(27, 'only'), t1 + 0.1, text='3 DEFENDERS · 4 ATTACKERS')
    t0 = cut['c10out']
    cut['c10close'] = r3(S(29) - 0.25)
    t1 = cut['c10close']
    seg('10-pass-out', 'c10-short', t0, t1, cs10['trap'] + 0.4, cs10['p_corner_c'] + 0.3, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [ring('O1', W(28, 'advantage') - 0.3, t1, GOLD, 0.95)] + passes('c10-short', 0, 99, t0, t1, GOLD), g=S(28) + 0.2,
        pn=pins([('O1', 'THE ADVANTAGE', W(28, 'advantage') - 0.2, W(28, 'next') - 0.1, 'gold'), ('O4', 'NEXT PASS · FAST', W(28, 'next') - 0.1, t1, 'gold')]), lo=0.5)
    item('caption', S(28), W(28, 'next') - 0.25, text='THE PASS OUT CREATES THE ADVANTAGE')
    item('caption', W(28, 'next') - 0.15, t1 + 0.1, text='THE NEXT PASS, FAST, MAKES THE SHOT')
    # line 29: attack the long closeout: three reads
    t0 = cut['c10close']
    cut['c10short'] = r3(W(29, 'if', 1) - 0.2)
    t1 = cut['c10short']
    cf = m['c10-fly']
    add('10-fly', t0, 'c10-fly', RM(t0, t1, [(t0, cf['p_corner'] - 0.2)] + run(t0 + 0.2, cf['p_corner'] - 0.2, cf['p_corner_c'] + 0.1, 0.9)
                                     + [(W(29, 'fake') - 0.1, cf['fake'] + 0.1)] + run(W(29, 'drive'), cf['fake'] + 0.2, cf['shot_in'] + 0.3, 0.9)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [dash('O1', 'O4', cf['p_corner'], cf['p_corner_c'], t0, t1, GOLD), ring('X2', W(29, 'flies') - 0.2, t1, WHITE, 0.95)],
        pins([('X2', 'LONG CLOSEOUT', S(29) + 0.3, W(29, 'flies') - 0.1, 'white'), ('X2', 'FLIES AT YOU', W(29, 'flies') - 0.1, W(29, 'fake') - 0.2, 'white'),
              ('O4', 'SHOT FAKE', W(29, 'fake') - 0.2, W(29, 'drive') - 0.1, 'gold'), ('O4', 'DRIVE PAST HIM', W(29, 'drive') - 0.1, t1, 'gold')]))
    item('caption', S(29), W(29, 'if') - 0.1, text='ATTACK THE LONG CLOSEOUT')
    item('caption', W(29, 'if'), t1, text='SHOT FAKE AND DRIVE', sub='he flies at you')
    t0 = cut['c10short']
    cut['c10extra'] = r3(W(29, 'if', 2) - 0.2)
    t1 = cut['c10extra']
    seg('10-short', 'c10-short', t0, t1, cs10['p_corner_c'] - 0.3, cs10['shot_in'] + 0.4, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [ring('X2', t0 + 0.1, t1, WHITE, 0.95)], pn=pins([('X2', 'STOPS SHORT', W(29, 'stops') - 0.1, W(29, 'shoot') - 0.1, 'white'),
                                                          ('O4', 'SHOOT IT', W(29, 'shoot') - 0.1, t1, 'gold')]), hi=0.95)
    item('caption', t0 + 0.05, t1, text='SHOOT IT', sub='he stops short')
    t0 = cut['c10extra']
    cut['ch11'] = r3(S(30) - 1.0)
    t1 = cut['ch11']
    ce = m['c10-extra']
    seg('10-extra', 'c10-extra', t0, t1, ce['p_corner_c'] - 0.3, ce['shot_in'] + 0.4, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        [ring('X5', t0 + 0.1, t1, WHITE, 0.95), dash('O4', 'O1', ce['p_extra'], ce['p_extra_c'], t0, t1, GOLD)],
        pn=pins([('X5', 'HELP', W(29, 'help') - 0.1, W(29, 'make') - 0.1, 'white'), ('O1', 'ONE MORE PASS', W(29, 'make') - 0.1, t1, 'gold')]), hi=0.95)
    item('caption', t0 + 0.05, t1, text='ONE MORE PASS', sub='help comes')

    # ===================================================================================== CH11 COMMON MISTAKES
    t0 = cut['ch11']
    item('chapter', t0, S(30) + 1.3, n=11, total=NCH, title='COMMON MISTAKES', sub='the wrong way first, then the right way')

    def fix_word(k):
        """first word of the fix sentence (after the inserted pause)"""
        ws = L[k]
        gaps = [(ws[i + 1]['start'] - ws[i]['end'], i + 1) for i in range(len(ws) - 1)]
        return ws[max(gaps)[1]]['start']

    MIS = [
        # line, mistake label, (play, p0, p1), fix label, (play, p0, p1)
        (30, 'DRIBBLING INTO THE TRAP', ('m1-wrong', 0.4, m['m1-wrong']['steal'] + 0.9), 'PASS BEFORE THE TRAP ARRIVES', ('m1-right', 0.4, m['m1-right']['shot_in'] + 0.2)),
        (31, 'TOO CLOSE · ONE DEFENDER GUARDS TWO', ('m2-wrong', 0.1, m['m2-wrong']['covered'] + 0.9), 'SPREAD OUT · FILL THE GAPS', ('c3-good', 0.6, m['c3-good']['two_corners'] + 0.6)),
        (32, 'HOLDING THE BALL', ('m3-wrong', 0.5, m['m3-wrong']['set'] + 0.8), 'CATCH · LOOK · PASS', ('c8-reversal', 0.5, m['c8-reversal']['shot_in'] + 0.2)),
        (33, 'NOBODY BEHIND THE DEFENSE', ('m4-wrong', 0.4, m['m4-wrong']['sandwich'] + 0.9), 'FILL THE CORNER AND THE SHORT CORNER', ('c6-dump', m['c6-dump']['p_sc'] - 0.5, m['c6-dump']['shot_in'] + 0.2)),
        (34, 'FORCED PASS · CLOSED LANE', ('m5-wrong', 0.2, m['m5-wrong']['steal'] + 0.9), 'MOVE THE BALL · OR OVER THE TOP', ('c8-skip', 0.3, m['c8-skip']['p_skip_c'] + 0.6)),
    ]
    MIS_OV = {
        30: lambda a, b: [band(['X1', 'X4'], a + 1.2, b, WHITE, 0.2), dash('O2', 'X2', m['m1-wrong']['p_force'], m['m1-wrong']['p_force_c'], a, b, RED),
                          ring('O2', a + 0.6, b, RED, 0.95)],
        31: lambda a, b: [ring('O1', a + 0.2, b, RED, 0.95), ring('O2', a + 0.2, b, RED, 0.95), ring('O4', a + 0.3, b, RED, 0.95), ring('O5', a + 0.3, b, RED, 0.95)],
        32: lambda a, b: [ring('O1', a + 0.6, b, RED, 0.95, True), ring('O2', a + 0.6, b, RED, 0.95)] + passes('m3-wrong', 0, 99, a, b, RED),
        33: lambda a, b: [space(6.85, 1.25, a + 0.4, b, 0.8, None, 0, RED), space(-6.85, 1.25, a + 0.5, b, 0.8, None, 0, RED),
                          space(0, 0.75, a + 0.6, b, 0.6, 4.6, 0, RED)],
        34: lambda a, b: [dash('O2', 'X3', m['m5-wrong']['p_force'], m['m5-wrong']['p_force_c'], a, b, RED), ring('X3', a + 0.2, b, RED, 0.95)],
    }
    FIX_OV = {
        30: lambda a, b: passes('m1-right', 0, 99, a, b, GOLD),
        31: lambda a, b: [ring(p, a + 0.1, b, GOLD, 0.95) for p in OFF] + passes('c3-good', 0, 99, a, b, GOLD),
        32: lambda a, b: passes('c8-reversal', 0, 99, a, b, GOLD),
        33: lambda a, b: [ring('O3', a + 0.1, b, GOLD, 0.95), ring('O4', a + 0.1, b, GOLD, 0.95)] + passes('c6-dump', m['c6-dump']['p_sc'] - 0.1, 99, a, b, GOLD),
        34: lambda a, b: passes('c8-skip', 0, 99, a, b, GOLD),
    }
    nxt = {k: (S(k + 1) - 0.2 if k < 34 else S(35) - 0.35) for k in range(30, 35)}
    cc = cut['ch11']
    for k, mlabel, (mp, m0, m1), flabel, (fp, f0, f1) in MIS:
        gf = r3(fix_word(k) - 0.15)
        t1 = r3(nxt[k])
        a = cc
        rt = fit_rate(a + 0.1, gf - 0.05, m0, m1, 0.5, 1.05)
        add(f'11-m{k - 29}-wrong', a, mp, RM(a, gf, [(a, m0)] + run(a + 0.1, m0, m1, rt)), [key(a, CAM_MAIN), key(gf, CAM_MAIN)],
            markers(a, gf) + MIS_OV[k](a, gf))
        item('verdict', a + 0.05, gf, kind='mistake', label=f'MISTAKE #{k - 29}', hold=1.4)
        item('caption', a + 0.35, gf, text=mlabel, sub='incorrect', tone='red')
        rt = fit_rate(gf + 0.1, t1 - 0.05, f0, f1, 0.5, 1.05)
        add(f'11-m{k - 29}-right', gf, fp, RM(gf, t1, [(gf, f0)] + run(gf + 0.1, f0, f1, rt)), [key(gf, CAM_MAIN), key(t1, CAM_MAIN)],
            markers(gf, t1) + FIX_OV[k](gf, t1))
        item('verdict', gf + 0.05, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gf + 0.35, t1 + (0.1 if k < 34 else -0.1), text=flabel, sub='correct', tone='gold')
        cc = t1
    cut['ch12'] = r3(cc)

    # ===================================================================================== CH12 KEY TAKEAWAYS + END
    t0 = cut['ch12']
    cut['outro'] = r3(Ee(36) + 0.6)
    t1 = cut['outro']
    add('12-summary', t0, 'c3-good', RM(t0, t1, [(t0, 0.6)] + run(t0 + 0.3, 0.6, m['c3-good']['end'] - 0.1, 0.4)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links(t0, t1, hull=True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS · ATTACKING THE 1-3-1', items=[
        {'text': 'TWO GUARDS UP TOP', 'at': r3(W(35, 'Two') - 0.1)},
        {'text': 'FILL BOTH CORNERS', 'at': r3(W(35, 'Fill') - 0.1)},
        {'text': 'MOVE ALONG THE BASELINE', 'at': r3(W(35, 'Move') - 0.1)},
        {'text': 'USE THE HIGH POST', 'at': r3(W(35, 'Use') - 0.1)},
        {'text': 'REVERSE AND SKIP FAST', 'at': r3(W(35, 'Reverse') - 0.1)},
        {'text': 'ESCAPE TRAPS · EYES UP', 'at': r3(W(35, 'Escape') - 0.1)},
        {'text': 'ATTACK EVERY LONG CLOSEOUT', 'at': r3(W(35, 'attack') - 0.1)}])
    add('13-end', t1, 'c3-good', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer (chapter tag from chapter 2 on: the intro card names the lesson)
    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)] + [cut['outro']]
    for n in range(2, NCH):
        item('tag', chs[n - 1] + 2.0, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch2'] + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': '1-3-1 ZONE X1–X5'})
    item('bug', W(0, 'Not') + 0.4, cut['outro'])
    item('progress', W(0, 'Not'), cut['outro'], marks=[r3(x) for x in chs[1:NCH]], end=r3(cut['outro']))
    for s in shots:
        s.pop('_end', None)
    # V3 (C-014-3 S-CONTRAST): a caption never starts under the chapter card (the card dims the frame: 1.1-1.4:1); it
    # starts as the card leaves. Sub lines keep their color; E2ALearn.tsx writes them in bold 700 (SYS-5, owner 13-12)
    chap = [it for it in learn if it['type'] == 'chapter']
    for it in list(learn):
        if it['type'] != 'caption':
            continue
        for ch in chap:
            if ch['from'] - 0.05 <= it['from'] < ch['to']:
                it['from'] = r3(ch['to'] - 0.1)
        if it['to'] - it['from'] < 1.3:             # nothing readable left after the card: the card + narration carry it
            print('caption dropped (under the chapter card):', it['text'], file=sys.stderr)
            learn.remove(it)
            continue
    # SYS-7 (reading time, 3.3 words/s + 0.6 s): a short caption keeps its 'from' (voice anchor) and is extended up to
    # the next caption / chapter card (0.1 s gap); where there is no room the text was shortened (V3 SYS pass)
    caps = sorted([it for it in learn if it['type'] == 'caption'], key=lambda it: it['from'])
    for j, it in enumerate(caps):
        need = len((it['text'] + ' ' + it.get('sub', '')).replace('·', ' ').split()) / 3.3 + 0.6
        if it['to'] - it['from'] >= need:
            continue
        lim = min([c['from'] - 0.1 for c in caps[j + 1:j + 2]] + [ch['from'] - 0.1 for ch in chap if ch['from'] > it['from']] + [END])
        it['to'] = r3(max(it['to'], min(it['from'] + need, lim)))
        if it['to'] - it['from'] < need - 0.01:
            print('SYS-7 short caption (no room):', it['text'], round(it['to'] - it['from'], 2), file=sys.stderr)

    ep = {'id': 'e2al-014-attack-1-3-1-zone', 'title': 'E2A LEARN 014 - How to Attack a 1-3-1 Zone', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': {PIDS[k]: v for k, v in PL.items()}}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'R': CAM_R, 'L': CAM_L, 'BASE': CAM_BASE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al014.fit.words.json'))
    ap.add_argument('--voice', default='e2al014/voice.wav')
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
