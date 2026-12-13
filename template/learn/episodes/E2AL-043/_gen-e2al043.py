#!/usr/bin/env python3
"""E2A LEARN 043 - The 1-2-2 Half-Court Zone Defense (E2AL-043). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA half court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).
Same architecture as E2AL-012 (3-2 zone). Defence view; the 1-2-2 rules live in learn/lib/zone122.py (the ball-side WING
takes the corner, both lows stay home); side-by-side 2D diagrams compare it with the 2-3 (E2AL-002) and the E2A 3-2
(E2AL-012). Pins name each defender's job, prevMarks show the rotation, red = mistakes.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al043.fit.words.json, produced by _voice.py from the ONE Nathaniel take). Plays: plays.py -> tactical/plays/e2al43-*.json.

  python3 learn/episodes/E2AL-043/_gen-e2al043.py --voice e2al043/mix.final.wav --out /tmp/e2al43/props.json [--meta M.json]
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
IDS = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k[len('e2al43-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 1-2-2', 'Individual responsibilities', 'Defending the top and wings', 'Corner coverage',
            'Protecting the high post', 'Defending ball reversal', 'Defending overloads', 'Defensive rebounding',
            'When to use the 1-2-2', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 11, 15, 20, 24, 28, 32, 36, 41, 48]       # the spoken 'Chapter N.' line of each chapter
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
CAM_TOP = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.03, 0.11, 0.07))
CAM_TOP_PANEL = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.34, 0.11, 0.07))
CAM_CLOSE = cam((-4.0, 7.4, 0.0, 8.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
CAM_CLOSE_L = cam((-7.4, 4.0, 0.0, 8.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
# V2 C-043-4 (SYS-9): the close camera cut the outlet receiver (08-secure) and the shot arc (10-m06-bad)
CAM_CLOSE_OUT = cam((-4.0, 7.4, 0.0, 10.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
CAM_CLOSE_TALL = {'type': 'orbit', **fit_orbit(box(-4.0, 7.4, 0.0, 8.6, h=5.0), 0, 36, 38, A, safe=(0.04, 0.04, 0.13, 0.15), dmax=40)}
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
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X2', 'X1', 'X3'], ['X4', 'X5']], 'links2': [['X2', 'X4'], ['X3', 'X5']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to, ids=('X4', 'X5'): {'type': 'protect', 'ids': list(ids), 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
coverage = lambda fr, to, active=None, labels='none', dim=0.5: {'type': 'coverage', 'scheme': '3-2', 'mode': 'active' if active else 'full',
                                                            **({'active': active} if active else {}), 'labels': labels, 'dim': dim, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None):
    """pass dashes for every pass of play k released in [t_lo, t_hi] (play time); fr/to = global visibility window"""
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to))
    return out


# ---------------------------------------------------------------------------------------------------------- the edit
def pend(k):
    return M[k]['end']


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    def WE(k, word, n=0):
        hits = [w['end'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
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
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def RM(t0, t1, pts):
        """remap from anchor points [(global, play)], holding the first play time before and the last after"""
        out = [[t0, pts[0][1]]] if pts[0][0] > t0 + 0.02 else []
        for g, p in pts:
            if out and g <= out[-1][0] + 1e-3:
                continue
            out.append([g, p])
        if out[0][0] > t0 + 1e-6:
            out.insert(0, [t0, out[0][1]])
        out[0][0] = t0
        if t1 > out[-1][0] + 0.02:
            out.append([t1, out[-1][1] + 0.0001])
        # tiny holds: a key equal to the previous play time keeps 0 speed (freeze); bump to keep the engine strictly monotonic
        for i in range(1, len(out)):
            if out[i][1] <= out[i - 1][1]:
                out[i][1] = out[i - 1][1] + 0.0001
        return out

    def play_at(g, p0, p1, rate=1.0):
        """anchors: play time p0 at global g, then p1 reached at the given rate"""
        return [(g, p0), (g + (p1 - p0) / rate, p1)]


    def fit(t0, t1, p0, p1, rate=None, lead=0.15, tail=0.15):
        """play p0 -> p1 inside [t0 + lead, t1 - tail]. rate None: fill the window (never faster than real time; if the
        window is too short the start moves later in the play). rate given: play at that rate, cut short if needed."""
        avail = max(0.2, t1 - tail - (t0 + lead))
        if rate is None:
            if p1 - p0 > avail:
                p0 = p1 - avail
            rate = max(0.2, (p1 - p0) / avail)
            rate = min(1.0, rate)
        else:
            p1 = min(p1, p0 + avail * rate)
        return [(t0, p0)] + play_at(t0 + lead, p0, p1, rate)

    cut = {}
    pins = lambda specs: [pin(p, txt, a, b, tone, 26) for p, txt, a, b, tone in specs]

    def seq(specs, hold=0.9):
        """pins called one after another: each stays until shortly after the next one appears (fewer labels on screen)"""
        out = []
        for i, (p, txt, a, b, tone) in enumerate(specs):
            if i + 1 < len(specs):
                h = 0.0 if specs[i + 1][0] == p else hold   # same player: the old pin leaves as the new one arrives
                b = min(b, specs[i + 1][2] + h)
            out.append((p, txt, a, b, tone))
        return pins(out)
    c = lambda k, lead=0.25: r3(S(k) - lead)                  # cut inside a chapter: just before line k
    chc = lambda k: r3(Ee(k - 1) + 0.35)                      # chapter cut: in the pause before the chapter's first line
    SUBS = {1: 'formation · objectives · not the 3-2, not the press', 2: 'one consistent rotation model', 3: 'all five move on every pass',
            4: 'the wing takes it · the lows stay home', 5: 'the space behind the top defender', 6: 'move while the ball is in the air',
            7: 'three on one side', 8: 'find a body, then the ball', 9: 'personnel · strengths · weaknesses',
            10: 'wrong, then right', 11: 'game speed, then the replay'}

    def chapter(n, t0):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.3, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), sub=SUBS[n])

    def still(sid, t0, t1, play, p, cm=None, ov=(), scr=(), drift=True):
        cm = cm or CAM_MAIN
        add(sid, t0, play, RM(t0, t1, [(t0, p)]), [key(t0, cm), key(t1, push(cm, 0.96) if drift else cm, 'linear')], markers(t0, t1) + list(ov), scr)

    def mov(sid, t0, t1, play, p0, p1, cm=None, rate=None, lead=0.15, ov=(), scr=(), cm1=None):
        cm = cm or CAM_MAIN
        add(sid, t0, play, RM(t0, t1, fit(t0, t1, p0, p1, rate=rate, lead=lead)), [key(t0, cm), key(t1, cm1 or push(cm, 0.97), 'linear')],
            markers(t0, t1) + passes(play, p0 - 0.1, p1, t0, t1) + list(ov), scr)

    def badge(t0, t1, text, tone=None):
        item('badge', t0 + 0.05, t1, text=text, **({'tone': tone} if tone else {}))

    LINKS = lambda fr, to, hull=False: links(fr, to, hull)
    mf = M['form']
    mc = M['cmp-122']
    PW = mc['p_wing_c'] + 0.8                       # diagrams move with one wing pass (no frozen panels)
    PC = mc['p_corner_c'] + 1.0                     # the settled corner picture of the 1-2-2

    # ================================================================================================ 00 INTRO
    cut['ch1'] = chc(1)
    t0, t1 = 0.0, cut['ch1']
    add('00-intro', t0, 'form', RM(t0, t1, [(t0, 0.0)]), [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(W(0, 'One') - 0.4, t1) + [LINKS(W(0, 'One') - 0.2, t1, True)],
        pins([('X1', '1', W(0, 'One'), t1, 'gold'), ('X2', '2', W(0, 'two'), t1, 'gold'), ('X3', '2', W(0, 'two') + 0.1, t1, 'gold'),
              ('X4', '2', W(0, 'two', 1), t1, 'gold'), ('X5', '2', W(0, 'two', 1) + 0.1, t1, 'gold')]))
    item('intro', 0, W(0, 'One') - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE 1-2-2', 'HALF-COURT ZONE'],
         sub='A coaching masterclass: alignment, rotations, corners, the high post, overloads and rebounding.', code='E2AL-043')
    item('caption', W(0, 'One'), t1 + 0.1, text='ONE ON THE BALL · TWO AT THE ELBOWS · TWO ON THE BLOCKS')

    # ================================================================================== CH1 UNDERSTANDING THE 1-2-2
    t0 = cut['ch1']
    chapter(1, t0)
    cut['c1s'] = c(2)
    still('01-head', t0, cut['c1s'], 'form', 0.0, CAM_MAIN, [LINKS(t0, cut['c1s'], True)])
    t0, t1 = cut['c1s'], c(3)
    still('01-structure', t0, t1, 'form', 0.0, CAM_MAIN,
          [band(['X1'], W(2, 'top') - 0.2, t1, WHITE, 0.22), band(['X2', 'X3'], W(2, 'wings') - 0.2, t1, WHITE, 0.18),
           band(['X4', 'X5'], W(2, 'lows') - 0.2, t1, WHITE, 0.16), ftext('FREE-THROW LINE', 0.0, 5.8, W(2, 'free-throw') - 0.1, t1, 0.42)],
          pins([('X1', 'TOP', W(2, 'top') - 0.1, t1, 'gold'), ('X2', 'WING', W(2, 'wings') - 0.1, t1, 'gold'), ('X3', 'WING', W(2, 'wings'), t1, 'gold'),
                ('X4', 'LOW', W(2, 'lows') - 0.1, t1, 'gold'), ('X5', 'LOW', W(2, 'lows'), t1, 'gold')]))
    item('caption', W(2, 'top'), W(2, 'wings') - 0.1, text='1 · TOP', sub='above the line')  # V2 SYS-7: shorter
    item('caption', W(2, 'wings'), W(2, 'lows') - 0.1, text='2 · WINGS')  # V2 SYS-7: 1.56 s on screen, sub dropped (narrated)
    item('caption', W(2, 'lows'), t1 + 0.1, text='2 · LOWS', sub='on the blocks')
    t0, t1 = t1, c(4)
    still('01-goals', t0, t1, 'form', 0.0, CAM_PANEL, [protect(W(3, 'keep') - 0.1, t1), ring('X1', W(3, 'pressure') - 0.1, t1, GOLD, 1.0, True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='The objectives', items=[
        {'text': 'Pressure the top', 'at': r3(W(3, 'pressure') - 0.1)}, {'text': 'Protect the high post', 'at': r3(W(3, 'protect') - 0.1)},
        {'text': 'Keep two at the rim', 'at': r3(W(3, 'keep') - 0.1)}])
    t0, t1 = t1, c(5)
    still('01-vs23', t0, t1, 'cmp-122', 0.0)
    item('diagram', t0, t1 + 0.3, heading='THE 1-2-2 COMPARED WITH THE 2-3', panels=[
        {'play': 'cmp-122', 't0': 0.0, 't1': PW, 'label': '1-2-2', 'sub': 'one on top · higher wings', 'tone': 'gold', 'ring': ['X1', 'X2', 'X3']},
        {'play': 'cmp-23', 't0': 0.0, 't1': PW, 'label': '2-3', 'sub': 'two on top · three low', 'tone': 'white', 'ring': ['X1', 'X2']}],
        note='THE MIDDLE IS GUARDED FROM ABOVE', noteAge=r3(W(4, 'higher') - t0))
    # line 5: the 3-2 comparison: same shape, different corner rule
    t0, t1 = t1, r3(W(5, 'In') - 0.2)
    still('01-vs32a', t0, t1, 'cmp-122', 0.0)
    item('diagram', t0, t1 + 0.2, heading='THE 1-2-2 AND THE 3-2: THE SAME SHAPE ON PAPER', panels=[
        {'play': 'cmp-122', 't0': 0.0, 't1': PW, 'label': '1-2-2', 'sub': 'The 1-2-2 Half-Court Zone Defense', 'tone': 'gold'},
        {'play': 'cmp-32', 't0': 0.0, 't1': PW, 'label': '3-2', 'sub': 'The 3-2 Zone Defense', 'tone': 'white'}])  # V2 C-043-2 (SYS-11): titles, not codes
    t0, t1 = t1, r3(W(5, 'The', 2) - 0.2)
    still('01-vs32b', t0, t1, 'cmp-122', PC)
    item('diagram', t0, t1 + 0.3, heading='THE DIFFERENCE: WHO TAKES THE CORNER', panels=[
        {'play': 'cmp-32', 't0': 0.0, 't1': PC, 'label': 'OUR 3-2', 'sub': 'the LOW defender takes the corner', 'tone': 'white', 'ring': ['X5']},
        {'play': 'cmp-122', 't0': 0.0, 't1': PC, 'label': 'OUR 1-2-2', 'sub': 'the WING takes it · both lows stay home', 'tone': 'gold', 'ring': ['X3', 'X4', 'X5']}])
    cut['c1p'] = t1
    t0, t1 = t1, chc(6)
    still('01-press', t0, t1, 'cmp-122', PC, CAM_MAIN, [ring('X3', t0, t1, GOLD, 1.0, True), protect(t0, t1)])
    item('caption', t0 + 0.05, t1 + 0.1, text='THE RULES MAKE THE ZONE, NOT THE NAME', sub='half court · not our 1-2-2 full-court press')  # V2 C-043-2
    cut['ch2'] = t1

    # ============================================================================ CH2 INDIVIDUAL RESPONSIBILITIES
    t0 = cut['ch2']
    chapter(2, t0)
    t1 = c(8)
    g = W(7, 'drops') - 0.6
    add('02-top', t0, 'form', RM(t0, t1, [(t0, 0.0)] + play_at(g, mf['p_wing'] - 0.3, mf['p_wing_c'] + 1.0, 0.6)),
        [key(t0, push(CAM_MAIN, 0.94)), key(t1, push(CAM_MAIN, 0.92), 'linear')],
        markers(t0, t1) + [ring('X1', S(7), t1, GOLD, 1.0, True), route('X1', mf['p_wing'], mf['p_wing_c'] + 1.0, g, t1, WHITE, True)]
        + passes('form', mf['p_wing'] - 0.1, mf['p_wing'] + 0.1, g - 0.2, t1),
        pins([('X1', 'PRESSURE · NO CHASING', S(7) + 0.2, W(7, 'drops') - 0.1, 'gold'), ('X1', 'DROPS TO THE HIGH POST', W(7, 'drops'), t1, 'gold')]))
    badge(S(7) - 0.2, t1, 'THE TOP DEFENDER')
    t0, t1 = t1, c(9)
    g = W(8, 'close') - 0.5
    add('02-wings', t0, 'cmp-122', RM(t0, t1, [(t0, 0.0)] + play_at(g, mc['p_wing'] - 0.3, PC, 0.8)), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + [ring('X3', S(8), t1, GOLD, 1.0, True), ring('X2', S(8), W(8, 'close'), WHITE, 0.95),
                           route('X3', mc['p_wing'], PC, g + 0.3, t1, GOLD, True)] + passes('cmp-122', 0, 99, g - 0.2, t1),
        seq([('X3', 'GUARDS THE ELBOW', S(8) + 0.1, W(8, 'close') - 0.1, 'gold'), ('X3', 'CLOSES OUT ON THE WING', W(8, 'close'), t1, 'gold'),
             ('X3', 'FOLLOWS THE BALL TO THE CORNER', W(8, 'follow'), t1, 'gold')]))
    badge(S(8) - 0.2, t1, 'THE WINGS')
    t0, t1 = t1, c(10)
    still('02-lows', t0, t1, 'cmp-122', PC, push(CAM_MAIN, 0.93),
          [ring('X4', S(9), t1, GOLD, 1.0, True), ring('X5', S(9), t1, GOLD, 1.0, True), protect(W(9, 'baseline') - 0.2, t1),
           ftext('BASELINE', 4.2, 0.55, W(9, 'baseline') - 0.1, t1, 0.45)],
          seq([('X5', 'THE BLOCK', W(9, 'blocks') - 0.1, t1, 'gold'), ('X5', 'THE POST', W(9, 'post') - 0.1, t1, 'gold'),
               ('X4', 'THE RIM', W(9, 'post'), t1, 'gold'), ('X5', 'THE BASELINE', W(9, 'baseline') - 0.1, t1, 'gold')]))
    badge(S(9) - 0.2, t1, 'THE LOWS')
    t0, t1 = t1, chc(11)
    mr = M['rot']
    add('02-model', t0, 'rot', RM(t0, t1, fit(t0, t1, mr['p_wing'] - 0.3, mr['p_back_c'] + 0.6, rate=0.9, lead=0.4)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [LINKS(t0, t1, True), prev(DEF, mr['p_wing'] - 0.05, mr['p_wing_c'] + 0.8, t0 + 1.2, t1)] + passes('rot', 0, mr['p_back'] + 0.1, t0, t1))
    item('caption', W(10, 'the'), t1 + 0.1, text='THE BALL MOVES · EVERYONE MOVES')
    cut['ch3'] = t1

    # ============================================================================ CH3 DEFENDING THE TOP AND WINGS
    t0 = cut['ch3']
    chapter(3, t0)
    t1 = c(12)
    still('03-head', t0, t1, 'rot', 0.0, CAM_MAIN, [LINKS(t0, t1)])
    t0, t1 = t1, c(13)
    still('03-top', t0, t1, 'rot', 0.0, CAM_MAIN, [LINKS(t0, t1), space(1.6, 6.6, W(12, 'gaps') - 0.1, t1, 0.75), space(-1.6, 6.6, W(12, 'gaps'), t1, 0.75)],
          seq([('X1', 'PRESSURE ON THE BALL', W(12, 'pressure') - 0.1, t1, 'gold'), ('X3', 'IN THE GAP', W(12, 'wings') - 0.1, t1, 'gold'),
               ('X2', 'IN THE GAP', W(12, 'gaps') - 0.1, t1, 'gold'), ('X5', 'BLOCK', W(12, 'lows') - 0.1, t1, 'gold'), ('X4', 'BLOCK', W(12, 'blocks') - 0.1, t1, 'gold')]))
    badge(S(12) - 0.2, t1, 'BALL AT THE TOP')
    t0, t1 = t1, c(14)
    g = S(13) + 0.2
    add('03-wing', t0, 'rot', RM(t0, t1, [(t0, mr['p_wing'] - 0.35)] + play_at(g, mr['p_wing'] - 0.35, mr['p_wing_c'] + 1.3, 0.5)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [prev(DEF, mr['p_wing'] - 0.05, mr['p_wing_c'] + 1.3, S(13) + 1.6, t1)] + passes('rot', mr['p_wing'] - 0.1, mr['p_wing'] + 0.1, g - 0.2, t1),
        seq([('X3', 'CLOSES OUT', W(13, 'closes') - 0.2, t1, 'gold'), ('X1', 'SINKS TO THE ELBOW', W(13, 'sinks') - 0.2, t1, 'gold'),
             ('X2', 'FREE-THROW LINE', W(13, 'drops') - 0.2, t1, 'gold'), ('X5', 'TAKES THE POST', W(13, 'takes') - 0.2, t1, 'gold'),
             ('X4', 'THE RIM', W(13, 'rim.') - 0.3, t1, 'gold')]))
    badge(t0, t1, 'BALL ON THE WING  ·  SLOW MOTION')
    t0, t1 = t1, chc(15)
    mov('03-back', t0, t1, 'rot', mr['p_back'] - 0.3, mr['p_lwing_c'] + 0.6, rate=0.9, lead=0.2,
        ov=[prev(DEF, mr['p_back'] - 0.05, mr['p_back_c'] + 0.6, t0 + 1.2, t1)])
    item('caption', W(14, 'everyone'), t1 + 0.1, text='EVERYONE RETURNS', sub='the same rules on the other side')
    cut['ch4'] = t1

    # =================================================================================== CH4 CORNER COVERAGE
    t0 = cut['ch4']
    chapter(4, t0)
    m4 = M['c4-good']
    t1 = c(16)
    still('04-head', t0, t1, 'c4-good', 0.0, CAM_CLOSE)
    t0, t1 = t1, c(17)
    g = W(16, 'follows') - 0.4
    add('04-follow', t0, 'c4-good', RM(t0, t1, [(t0, 0.0)] + play_at(g, m4['p_corner'] - 0.3, m4['closeout'] + 1.2, 0.45)), [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.94), 'linear')],
        markers(t0, t1) + [ring('X3', S(16), t1, GOLD, 1.0, True), route('X3', m4['p_corner'], m4['closeout'] + 1.0, g + 0.3, t1, GOLD, True),
                           ftext('BASELINE', 5.2, 0.55, W(16, 'baseline') - 0.2, t1, 0.45)] + passes('c4-good', 0, m4['p_corner'] + 0.1, g - 0.2, t1),
        seq([('X3', 'FOLLOWS THE BALL DOWN', W(16, 'follows') - 0.1, t1, 'gold'), ('X3', 'SHORT STEPS', W(16, 'short') - 0.1, t1, 'gold'),
             ('X3', 'HIGH HAND', W(16, 'high') - 0.1, t1, 'gold'), ('X3', 'BASELINE TAKEN AWAY', W(16, 'baseline') - 0.2, t1, 'gold')]))
    badge(t0, t1, 'THE WING TAKES THE CORNER  ·  SLOW MOTION')
    t0, t1 = t1, c(18)
    still('04-home', t0, t1, 'c4-good', m4['closeout'] + 1.2, CAM_CLOSE,
          [ring('X5', S(17), t1, GOLD, 1.0, True), protect(W(17, 'rim.') - 0.3, t1), prev(['X1', 'X2', 'X4', 'X5'], m4['p_corner'], m4['closeout'] + 1.2, S(17), t1),
           {**dash('O4', 'O2', 0, 0.01, W(17, 'cut') - 0.1, t1, RED), 'hold': 99}],
          seq([('X5', 'STAYS HOME', S(17) + 0.1, t1, 'gold'), ('X1', 'NO PASS BACK', W(17, 'top') - 0.1, t1, 'gold'),
               ('X2', 'SINKS INTO THE PAINT', W(17, 'sinks') - 0.2, t1, 'gold'), ('X4', 'OWNS THE RIM', W(17, 'owns') - 0.2, t1, 'gold')]))
    mw = M['c4-wild']
    t0, t1 = t1, c(19)
    mov('04-wild', t0, t1, 'c4-wild', mw['p_corner'] - 0.2, mw['layup_in'] + 0.3, CAM_CLOSE,
        ov=[ring('X3', S(18), t1, RED, 0.9), ring('X5', W(18, 'low') - 0.1, t1, RED, 0.9)],
        scr=pins([('X3', 'FLIES PAST', S(18) + 0.2, t1, 'red'), ('X5', 'MUST LEAVE THE POST', W(18, 'low'), t1, 'red')]))
    badge(t0, t1, 'WILD CLOSEOUT', 'red')
    ml = M['c4-late']
    t0, t1 = t1, chc(20)
    mov('04-late', t0, t1, 'c4-late', ml['p_corner'] - 0.2, ml['shot_in'] + 0.3, CAM_CLOSE,
        ov=[ring('X3', S(19), t1, RED, 0.9)], scr=pins([('X3', 'LATE', S(19) + 0.2, t1, 'red')]))
    badge(t0, t1, 'LATE WING', 'red')
    cut['ch5'] = t1

    # ==================================================================================== CH5 PROTECTING THE HIGH POST
    t0 = cut['ch5']
    chapter(5, t0)
    md = M['c5-deny']
    t1 = c(21)
    still('05-head', t0, t1, 'c5-deny', 0.0, CAM_MAIN, [space(0.0, 5.2, t0 + 0.3, t1, 0.9, None, 0, GOLD)])
    t0, t1 = t1, c(22)
    mov('05-deny', t0, t1, 'c5-deny', md['flash'] - 0.3, md['p_back_c'] + 0.4, CAM_MAIN, lead=0.3,
        ov=[ring('X1', W(21, 'top'), t1, GOLD, 1.0, True), route('O5', md['flash'], md['drop'] + 0.3, t0 + 0.3, t1, WHITE, True)],
        scr=seq([('X1', 'DROPS ONTO THE HIGH POST', W(21, 'drops') - 0.1, t1, 'gold'), ('X2', 'PINCHES', W(21, 'pinch') - 0.2, t1, 'gold'),
                 ('X3', 'PINCHES', W(21, 'pinch'), t1, 'gold'), ('X4', 'HOME', W(21, 'home') - 0.4, t1, 'gold'), ('X5', 'HOME', W(21, 'home') - 0.3, t1, 'gold')]))
    badge(t0, t1, 'THE FLASH')
    mh = M['c5-hilo']
    t0, t1 = t1, c(23)
    mov('05-in', t0, t1, 'c5-hilo', mh['p_hp'] - 0.3, mh['catch'] + 1.0, CAM_MAIN, rate=0.6, lead=0.2,
        ov=[ring('X1', W(22, 'top') - 0.2, t1, GOLD, 1.0, True), protect(W(22, 'wall') - 0.2, t1)],
        scr=seq([('X1', 'PRESSURES', W(22, 'pressures') - 0.2, t1, 'gold'), ('X4', 'WALL UP', W(22, 'wall') - 0.1, t1, 'gold'),
                 ('X5', 'WALL UP', W(22, 'wall'), t1, 'gold')]))
    badge(t0, t1, 'HIGH-POST CATCH')
    t0, t1 = t1, r3(W(23, 'Kick-out') - 0.25)
    mov('05-hilo', t0, t1, 'c5-hilo', mh['p_hilo'] - 0.4, mh['meet'] + 0.7, CAM_CLOSE, rate=0.6, lead=0.1,
        ov=[ring('X5', W(23, 'low') - 0.2, t1, GOLD, 1.0, True)], scr=pins([('X5', 'MEETS IT', W(23, 'meets') - 0.2, t1, 'gold')]))
    badge(t0, t1, 'HIGH-LOW')
    mk = M['c5-kick']
    t0, t1 = t1, chc(24)
    mov('05-kick', t0, t1, 'c5-kick', mk['p_kick'] - 0.3, mk['closeout'] + 0.9, CAM_MAIN, rate=0.6, lead=0.1,
        ov=[ring('X3', W(23, 'nearest') - 0.2, t1, GOLD, 1.0, True)], scr=pins([('X3', 'CLOSES OUT SHORT', W(23, 'closes') - 0.2, t1, 'gold')]))
    badge(t0, t1, 'KICK-OUT')
    cut['ch6'] = t1

    # ==================================================================================== CH6 DEFENDING BALL REVERSAL
    t0 = cut['ch6']
    chapter(6, t0)
    m6 = M['c6-fast']
    t1 = c(25)
    still('06-head', t0, t1, 'c6-fast', 0.0, CAM_MAIN, [LINKS(t0, t1)])
    t0, t1 = t1, c(26)
    mov('06-fast', t0, t1, 'c6-fast', m6['p_rev1'] - 0.3, m6['arrive'] + 0.6, CAM_MAIN, rate=0.75, lead=0.2,
        ov=[prev(DEF, m6['p_rev2'] - 0.05, m6['arrive'] + 0.6, W(25, 'Arrive') - 0.2, t1), LINKS(t0, t1)])
    item('caption', S(25), W(25, 'Arrive') - 0.1, text='MOVE ON THE PASS')
    item('caption', W(25, 'Arrive'), t1 + 0.1, text='ARRIVE WITH THE CATCH')
    ms = M['c6-skip']
    t0, t1 = t1, c(27)
    mov('06-skip', t0, t1, 'c6-skip', ms['p_skip'] - 0.3, ms['closeout'] + 1.0, CAM_MAIN, rate=0.7, lead=0.2,
        ov=[ring('X3', W(26, 'weak-side') - 0.1, t1, GOLD, 1.0, True), prev(DEF, ms['p_skip'] - 0.05, ms['closeout'] + 1.0, W(26, 'everyone'), t1)],
        scr=pins([('X3', 'CLOSES OUT SHORT', W(26, 'closes') - 0.1, t1, 'gold')]))
    badge(t0, t1, 'SKIP PASS')
    msl = M['c6-slow']
    t0, t1 = t1, chc(28)
    mov('06-slow', t0, t1, 'c6-slow', msl['p_rev1'] - 0.2, msl['shot_in'] + 0.2, CAM_MAIN, lead=0.1,
        ov=[ring('X2', W(27, 'waits') - 0.1, t1, RED, 0.9)], scr=pins([('X2', 'WAITS FOR THE CATCH', W(27, 'waits'), t1, 'red')]))
    badge(t0, t1, 'DELAYED', 'red')
    cut['ch7'] = t1

    # ==================================================================================== CH7 DEFENDING OVERLOADS
    t0 = cut['ch7']
    chapter(7, t0)
    m7 = M['c7-good']
    t1 = c(29)
    still('07-head', t0, t1, 'c7-good', 0.0, CAM_CLOSE)
    t0, t1 = t1, c(30)
    still('07-three', t0, t1, 'c7-good', 0.0, CAM_CLOSE, [band(['O2', 'O4', 'O5'], S(29), t1, GOLD, 0.2)],
          seq([('O2', 'WING', W(29, 'wing') - 0.1, t1, 'white'), ('O4', 'CORNER', W(29, 'corner') - 0.1, t1, 'white'),
               ('O5', 'SHORT CORNER', W(29, 'short') - 0.1, t1, 'white')]))
    badge(t0, t1, 'OVERLOAD')
    t0, t1 = t1, c(31)
    g = S(30) + 0.1
    add('07-good', t0, 'c7-good', RM(t0, t1, [(t0, m7['p_corner'] - 0.3)] + play_at(g, m7['p_corner'] - 0.3, m7['front'] + 1.0, 0.45)),
        [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95), 'linear')],
        markers(t0, t1) + [prev(DEF, m7['p_corner'] - 0.05, m7['front'] + 1.0, S(30) + 1.4, t1)] + passes('c7-good', 0, m7['p_corner'] + 0.1, g - 0.2, t1),
        seq([('X3', 'TAKES THE CORNER', S(30) + 0.1, t1, 'gold'), ('X5', 'MEETS THE SHORT CORNER', W(30, 'meets') - 0.3, t1, 'gold'),
             ('X4', 'CROSSES TO THE POST', W(30, 'crosses') - 0.3, t1, 'gold'), ('X1', 'COVERS THE WING', W(30, 'covers') - 0.3, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'THE OVERLOAD, DEFENDED  ·  SLOW MOTION')
    t0, t1 = t1, r3(W(31, 'And') - 0.2)
    still('07-price', t0, t1, 'c7-good', m7['front'] + 1.0, CAM_MAIN, [space(-4.6, 6.0, S(31) + 0.3, t1, 1.2, None, 0, RED), ring('O3', S(31) + 0.3, t1, RED, 0.9)])
    item('caption', S(31), t1 + 0.1, text='THE PRICE: A THIN WEAK SIDE', tone='red')
    mb7 = M['c7-bad']
    t0, t1 = t1, chc(32)
    mov('07-bad', t0, t1, 'c7-bad', mb7['p_corner'] - 0.2, mb7['layup_in'] + 0.2, CAM_CLOSE, lead=0.1,
        ov=[ring('X4', t0 + 0.2, t1, RED, 0.9)], scr=pins([('X4', 'LATE', W(31, 'late') - 0.2, t1, 'red')]))
    badge(t0, t1, 'WEAK-SIDE LOW LATE', 'red')
    cut['ch8'] = t1

    # ==================================================================================== CH8 DEFENSIVE REBOUNDING
    t0 = cut['ch8']
    chapter(8, t0)
    m8 = M['c8-reb']
    t1 = c(33)
    still('08-head', t0, t1, 'c8-reb', 0.0, CAM_CLOSE)
    t0, t1 = t1, c(34)
    mov('08-find', t0, t1, 'c8-reb', m8['shot'] - 0.3, m8['find'] + 0.8, CAM_CLOSE, rate=0.45, lead=0.2)
    item('caption', S(33), t1 + 0.1, text='FIND A BODY · CONTACT · THEN THE BALL')
    t0, t1 = t1, c(35)
    still('08-jobs', t0, t1, 'c8-reb', m8['rim'] + 0.1, CAM_CLOSE, [],
          seq([('X3', 'THE SHOOTER', S(34) + 0.1, t1, 'gold'), ('X5', 'THE BIG', W(34, 'lows') - 0.1, t1, 'gold'),
               ('X2', 'THE CRASHER', W(34, 'crasher,') - 0.4, t1, 'gold'), ('X1', 'LONG REBOUND', W(34, 'long') - 0.4, t1, 'gold')]))
    badge(t0, t1, 'EVERYONE HAS A BODY')
    t0, t1 = t1, chc(36)
    mov('08-secure', t0, t1, 'c8-reb', m8['rim'] - 0.2, m8['p_outlet_c'] + 0.8, CAM_CLOSE, lead=0.1, cm1=CAM_CLOSE_OUT,
        ov=[ring('X4', t0 + 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(35), W(35, 'Secure') - 0.1, text='LEGAL CONTACT', sub='no holding · no pushing')
    item('caption', W(35, 'Secure'), t1 + 0.1, text='SECURE · OUTLET')
    cut['ch9'] = t1

    # ==================================================================================== CH9 WHEN TO USE THE 1-2-2
    t0 = cut['ch9']
    chapter(9, t0)
    t1 = c(37)
    still('09-head', t0, t1, 'form', 0.0, CAM_MAIN)
    t0, t1 = t1, c(38)
    still('09-people', t0, t1, 'form', 0.0, CAM_PANEL, [ring('X1', W(37, 'long') - 0.1, t1, GOLD, 1.0), ring('X2', W(37, 'quick') - 0.1, t1, GOLD, 1.0),
                                                       ring('X3', W(37, 'quick') - 0.1, t1, GOLD, 1.0), protect(W(37, 'lows') - 0.1, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Personnel', items=[
        {'text': 'A long top defender', 'at': r3(W(37, 'long') - 0.1)}, {'text': 'Two quick wings', 'at': r3(W(37, 'quick') - 0.1)},
        {'text': 'Two lows who rebound', 'at': r3(W(37, 'lows') - 0.1)}])
    t0, t1 = t1, c(39)
    still('09-plus', t0, t1, 'form', mf['p_wing_c'] + 1.0, CAM_PANEL, [LINKS(t0, t1, True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Strengths', items=[
        {'text': 'Pressure at the top', 'at': r3(W(38, 'pressure') - 0.1)}, {'text': 'A protected high post', 'at': r3(W(38, 'protected') - 0.2)},
        {'text': 'Two at the rim', 'at': r3(W(38, 'rim,') - 0.4)}, {'text': 'Fallback from the 1-2-2 press', 'at': r3(W(38, 'natural') - 0.1)}])
    t0, t1 = t1, c(40)
    still('09-minus', t0, t1, 'cmp-122', PC, CAM_PANEL, [space(6.2, 1.4, W(39, 'corners') - 0.1, t1, 0.9, None, 0, RED),
                                                       space(-6.2, 1.4, W(39, 'corners') - 0.1, t1, 0.9, None, 0, RED),
                                                       space(-4.4, 1.0, W(39, 'short') - 0.1, t1, 0.8, None, 0, RED)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Weaknesses', items=[
        {'text': 'Corners stretch the wings', 'at': r3(W(39, 'corners') - 0.1), 'tone': 'white'},
        {'text': 'Short corners', 'at': r3(W(39, 'short') - 0.1), 'tone': 'white'}, {'text': 'Skip passes tire them', 'at': r3(W(39, 'skip') - 0.1), 'tone': 'white'}])
    t0, t1 = t1, chc(41)
    still('09-compare', t0, t1, 'cmp-122', PC)
    item('table', t0 + 0.05, r3(W(40, 'No') - 0.1), heading='THREE HALF-COURT ZONES', cols=[{'text': '1-2-2', 'at': r3(t0 + 0.1)}, {'text': '2-3', 'at': r3(t0 + 0.2)}, {'text': '3-2 (E2A)', 'at': r3(t0 + 0.3)}],
         rows=[{'label': 'Top', 'at': r3(t0 + 0.4), 'cells': ['Pressure on the ball', 'Two guards, softer', 'Three up']},
               {'label': 'Corner', 'at': r3(W(40, 'trades') - 0.1), 'cells': ['The wing runs it', 'The forward', 'The low defender']},
               {'label': 'Baseline / rim', 'at': r3(W(40, 'coverage') - 0.1), 'cells': ['Two at home', 'Three low · strongest', 'One at the rim']},
               {'label': 'Best when', 'at': r3(W(40, 'pressure') - 0.1), 'cells': ['Quick wings, guards who drive', 'Size, rebounding', 'Shooters on the wings']}], hi=[0])
    item('caption', W(40, 'No'), t1 + 0.1, text='NO ZONE IS BETTER EVERYWHERE', sub='choose for your players and this opponent')
    cut['ch10'] = t1

    # ========================================================================================= CH10 COMMON MISTAKES
    t0 = cut['ch10']
    chapter(10, t0)
    ix = lambda k, word: [norm(w['text']) for w in L[k]].index(norm(word))
    mt, mg, mbs, mwk, mnb = M['m-top'], M['m-gap'], M['m-base'], M['m-weak'], M['c8-nobox']
    MIS = [  # (line, last word of the WRONG part, bad play, b0, b1, good play, g0, g1, bad label, good label, red ring, gold ring)
        (42, 'opens.', 'm-top', mt['retreat'] - 0.2, mt['shot_in'], 'form', mf['p_wing'] - 0.3, mf['p_wing_c'] + 1.0, 'TOP DEFENDER CHASES', 'PRESSURE, DO NOT CHASE', 'X1', 'X1'),
        (43, 'middle.', 'm-gap', mg['wide'] - 0.2, mg['layup_in'], 'rot', 0.0, mr['p_wing_c'] + 0.6, 'WINGS TOO WIDE', 'STAY IN THE GAPS', 'X3', 'X3'),
        (44, 'coverage.', 'c4-late', ml['p_corner'] - 0.2, ml['shot_in'], 'c4-good', m4['p_corner'] - 0.2, m4['closeout'] + 1.0, 'THE WING WAITS', 'LEAVE ON THE PASS', 'X3', 'X3'),
        (45, 'free.', 'm-base', mbs['p_corner'] - 0.2, mbs['layup_in'], 'c4-good', m4['p_corner'] - 0.2, m4['closeout'] + 1.0, 'THE LOW DRIFTS', 'STAY ON THE BLOCK', 'X5', 'X5'),
        (46, 'open.', 'm-weak', mwk['high'] - 0.2, mwk['shot_in'], 'rot', mr['p_wing'] - 0.3, mr['p_wing_c'] + 1.0, 'WEAK-SIDE WING STAYS HIGH', 'SINK INSIDE', 'X2', 'X2'),
        (47, 'shot.', 'c8-nobox', mnb['shot'] - 0.2, mnb['reb'] + 0.6, 'c8-reb', m8['shot'] - 0.2, m8['reb'] + 0.4, 'NOBODY BOXES OUT', 'FIND A BODY', 'O3', 'X2'),
    ]
    cut['m1'] = c(42, 0.3)
    item('chapter', t0, cut['m1'], n=10, total=NCH, title=CHAPTERS[9].upper(), sub=SUBS[10])
    learn[:] = [x for x in learn if not (x['type'] == 'chapter' and x.get('n') == 10 and x['to'] != r3(cut['m1']))]
    still('10-head', t0, cut['m1'], 'form', 0.0, CAM_MAIN)
    CLOSEPL = ('c4-late', 'c4-good', 'm-base', 'c8-nobox', 'c8-reb')
    for i, (k, wend, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(L[k][ix(k, wend)]['end'] + 0.3)
        b = c(k + 1) if k < 47 else chc(48)
        cut[f'm{i + 2}' if k < 47 else 'ch11'] = b
        cm = CAM_CLOSE if pb in CLOSEPL else CAM_MAIN
        cm = CAM_CLOSE_TALL if pb == 'c8-nobox' else cm   # V2 SYS-9: the shot arc stays in frame
        add(f'10-m{i + 1:02d}-bad', a, pb, RM(a, split, fit(a, split, b0, b1, lead=0.1)), [key(a, cm), key(split, push(cm, 0.97), 'linear')],
            markers(a, split) + passes(pb, b0 - 0.1, 99, a, split) + ([ring(rb, a + 0.4, split, RED, 0.9)] if rb else []))
        cmg = CAM_CLOSE if pg in CLOSEPL else CAM_MAIN
        add(f'10-m{i + 1:02d}-good', split, pg, RM(split, b, fit(split, b, g0, g1, lead=0.1)), [key(split, cmg), key(b, push(cmg, 0.97), 'linear')],
            markers(split, b) + passes(pg, g0 - 0.1, 99, split, b) + ([ring(rg, split + 0.3, b, GOLD, 1.0, True)] if rg else []))
        item('verdict', a + 0.05, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', a + 0.35, split, text=lb, tone='red')
        item('verdict', split + 0.05, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', split + 0.35, b, text=lg)

    # ================================================================================ CH11 COMPLETE GAME SITUATIONS
    t0 = cut['ch11']
    chapter(11, t0)
    mg1, mg2, mg3b, mg3g = M['g1'], M['g2'], M['g3-bad'], M['g3-good']

    def live(sid, play, t0_, t1_, label, p0=0.0, p1=None, lead=0.3):
        p1 = PL[play]['duration'] if p1 is None else p1
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1, rate=1.0, lead=lead)), [key(t0_, CAM_MAIN), key(t1_, push(CAM_MAIN, 0.97), 'linear')],
            markers(t0_, t1_) + passes(play, 0, 99, t0_, t1_))
        item('badge', t0_ + 0.4, t1_, text=label + '  ·  GAME SPEED', **({'tone': 'red'} if 'WRONG' in label else {}))

    def replay(sid, play, t0_, t1_, p0, p1, label, ov=(), pn=(), cm=None):
        cm = cm or CAM_CLOSE
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1)), [key(t0_, cm), key(t1_, push(cm, 0.96), 'linear')],
            markers(t0_, t1_) + [prev(DEF, p0 + 0.3, p1, t0_ + 1.2, t1_)] + passes(play, p0 - 0.1, 99, t0_, t1_) + list(ov), list(pn))
        item('badge', t0_ + 0.05, t1_, text=label + '  ·  TACTICAL REPLAY')

    cut['g1'] = c(49, 0.3)
    still('11-head', t0, cut['g1'], 'g1', 0.0, CAM_MAIN)
    cut['g1r'] = c(50)
    live('11-g1-live', 'g1', cut['g1'], cut['g1r'], 'POSSESSION 1', p1=mg1['secured'] + 0.6)
    cut['g2'] = c(51, 0.3)
    replay('11-g1-replay', 'g1', cut['g1r'], cut['g2'], mg1['p_skip'] - 0.3, mg1['secured'] + 0.8, 'POSSESSION 1', cm=CAM_MAIN,
           pn=seq([('X3', 'CONTROLLED CLOSEOUT', W(50, 'controlled') - 0.2, cut['g2'], 'gold'), ('X4', 'BOX OUT', W(50, 'Box') - 0.2, cut['g2'], 'gold'),
                   ('X5', 'REBOUND', W(50, 'rebound,') - 0.2, cut['g2'], 'gold')]))
    cut['g2r'] = c(52)
    live('11-g2-live', 'g2', cut['g2'], cut['g2r'], 'POSSESSION 2', p1=mg2['secured'] + 0.6)
    cut['g3'] = c(53, 0.3)
    replay('11-g2-replay', 'g2', cut['g2r'], cut['g3'], mg2['p_corner'] - 0.3, mg2['secured'] + 0.6, 'POSSESSION 2',
           pn=seq([('X5', 'HOME · WALLS THE DRIVE', W(52, 'low') - 0.2, cut['g3'], 'gold'), ('X1', 'CLOSES OUT', W(52, 'Kick') - 0.2, cut['g3'], 'gold'),
                   ('X4', 'REBOUND', W(52, 'rebound.') - 0.3, cut['g3'], 'gold')]))
    cut['g3g'] = r3(Ee(54) + 0.45)
    live('11-g3-bad', 'g3-bad', cut['g3'], cut['g3g'], 'POSSESSION 3 · THE WRONG WAY', p0=0.3, p1=mg3b['layup_in'] + 0.4, lead=0.2)
    item('caption', S(54), cut['g3g'] + 0.1, text='THE WEAK-SIDE LOW IS LATE', sub='the short corner scores', tone='red')
    learn.append({'type': 'ring_dummy'}) if False else None
    cut['summary'] = chc(56)
    live('11-g3-good', 'g3-good', cut['g3g'], cut['summary'], 'POSSESSION 3 · CORRECTED', p0=0.3, p1=mg3g['secured'] + 0.6, lead=0.1)
    item('caption', S(55) + 0.7, cut['summary'] + 0.1, text='CORRECTED: THE LOW CROSSES ON THE PASS', sub='contested shot · defensive rebound')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(W(56, 'E2A') - 0.35)
    t1 = cut['outro']
    p0s = mf['p_wing'] - 0.4
    add('12-summary', t0, 'form', RM(t0, t1, [(t0, p0s)] + play_at(t0 + 0.3, p0s, min(pend('form'), p0s + (t1 - t0 - 0.3) * 0.5), 0.5)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [LINKS(t0, t1, True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='THE 1-2-2 HALF-COURT ZONE', items=[
        {'text': 'ONE ON THE BALL', 'at': r3(S(56) - 0.1)}, {'text': 'TWO AT THE ELBOWS', 'at': r3(W(56, 'Two') - 0.1)},
        {'text': 'TWO AT HOME', 'at': r3(W(56, 'Two', 1) - 0.1)}, {'text': 'THE WING TAKES THE CORNER', 'at': r3(W(56, 'Two', 1) + 0.6)},
        {'text': 'MOVE ON EVERY PASS', 'at': r3(W(56, 'Move') - 0.1)}, {'text': 'FINISH WITH THE REBOUND', 'at': r3(W(56, 'finish') - 0.1)}])
    add('13-end', t1, 'form', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, push(CAM_MAIN, 0.96), 'linear')])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)] + [cut['summary']]
    for n in range(1, NCH + 1):
        item('tag', Ee(CH_LINE[n - 1]) + 0.3, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', cut['ch1'] + 0.3, cut['summary'])
    item('bug', W(0, 'One') + 0.4, cut['outro'])
    item('progress', W(0, 'One'), cut['outro'], marks=[r3(x) for x in chs[1:NCH]], end=r3(cut['outro']))
    learn[:] = [x for x in learn if x]
    learn.sort(key=lambda x: x['from'])
    shots.sort(key=lambda s: s['at'])
    for a_, b_ in zip(shots, shots[1:]):
        assert b_['at'] > a_['at'], ('shot order', a_['id'], b_['id'])

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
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

    ep = {'id': 'e2al-043-1-2-2-half-court-zone', 'title': 'E2A LEARN 043 - The 1-2-2 Half-Court Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)] \
        + [{'n': NCH + 1, 'title': 'Summary', 'start': r3(cut['summary'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al043.fit.words.json'))
    ap.add_argument('--voice', default='e2al043/voice.wav')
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
