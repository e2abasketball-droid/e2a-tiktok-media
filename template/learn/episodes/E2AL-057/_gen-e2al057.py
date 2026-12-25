#!/usr/bin/env python3
"""E2A LEARN 057 - The 2-1-2 Zone Defense (E2AL-057). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps) =
Tactical3D on the FIBA half court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx). Same architecture as E2AL-043
(1-2-2) and E2AL-002 (2-3). Defence view; the 2-1-2 rules live in learn/lib/zone212.py (the central defender starts under
the free-throw line, the low takes the corner, X5 recovers to the ball-side block); side-by-side 2D diagrams compare it
with the 2-3 (E2AL-002). Pins name each defender's job, prevMarks show the rotation, red = mistakes.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(e2al057.fit.words.json, produced by _voice.py from the ONE Nathaniel take; e2al057.est.words.json before the take).
Plays: plays.py -> tactical/plays/e2al57-*.json.

  python3 learn/episodes/E2AL-057/_gen-e2al057.py --voice e2al057/mix.final.wav --out /tmp/e2al57/props.json [--meta M.json]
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
PL = {k[len('e2al57-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the formation', 'Individual responsibilities', 'The central defender', 'Perimeter coverage',
            'Corner and baseline defense', 'High post and high-low', 'Defending ball reversal', 'Defensive rebounding',
            'Strengths and vulnerabilities', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 11, 17, 21, 25, 30, 34, 38, 43, 50]       # the spoken 'Chapter N.' line of each chapter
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
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X4']], 'links2': [['X1', 'X5'], ['X2', 'X5'], ['X3', 'X5'], ['X4', 'X5']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
# GEV3 remake (25 Dec 2026): the FREE-THROW LINE floor label moved inside the lane (5.6 m, size 0.27) and the 03-top X5 ring to 0.7: the tops covered it at 6.35.
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to, ids=('X3', 'X4'): {'type': 'protect', 'ids': list(ids), 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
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
    SUBS = {1: 'two · one · two · compared with the 2-3', 2: 'one consistent rotation model', 3: 'high post · passing lanes · help · recovery',
            4: 'top and wing · the triangle', 5: 'the low takes it · the middle drops', 6: 'front the flash · meet the high-low',
            7: 'move while the ball is in the air', 8: 'find a body · the middle to the rim', 9: 'personnel · strengths · weaknesses',
            10: 'wrong, then right', 11: 'game speed'}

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
    mc = M['cmp-212']
    PW = mc['p_wing_c'] + 0.8                       # diagrams move with one wing pass (no frozen panels)
    PC = mc['p_corner_c'] + 1.0                     # the settled corner picture
    mm = M['mid']

    # ================================================================================================ 00 INTRO
    cut['ch1'] = chc(1)
    t0, t1 = 0.0, cut['ch1']
    add('00-intro', t0, 'form', RM(t0, t1, [(t0, 0.0)]), [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(W(0, 'Two') - 0.4, t1) + [LINKS(W(0, 'Two') - 0.2, t1, True)],
        pins([('X1', '2', W(0, 'Two'), t1, 'gold'), ('X2', '2', W(0, 'Two') + 0.1, t1, 'gold'), ('X5', '1', W(0, 'one'), t1, 'gold'),
              ('X3', '2', W(0, 'two', 1), t1, 'gold'), ('X4', '2', W(0, 'two', 1) + 0.1, t1, 'gold')]))
    item('intro', 0, W(0, 'Two') - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE 2-1-2', 'ZONE DEFENSE'],
         sub='A coaching masterclass: the central defender, rotations, corners, the high post, reversal and rebounding.', code='E2AL-057')
    item('caption', W(0, 'Two'), t1 + 0.1, text='TWO ON TOP · ONE IN THE MIDDLE · TWO ON THE BLOCKS')

    # ================================================================================== CH1 UNDERSTANDING THE FORMATION
    t0 = cut['ch1']
    chapter(1, t0)
    cut['c1s'] = c(2)
    still('01-head', t0, cut['c1s'], 'form', 0.0, CAM_MAIN, [LINKS(t0, cut['c1s'], True)])
    t0, t1 = cut['c1s'], c(3)
    still('01-structure', t0, t1, 'form', 0.0, CAM_MAIN,
          [band(['X1', 'X2'], W(2, 'tops') - 0.2, t1, WHITE, 0.2), band(['X5'], W(2, 'central') - 0.2, t1, GOLD, 0.24),
           band(['X3', 'X4'], W(2, 'lows') - 0.2, t1, WHITE, 0.16), ftext('FREE-THROW LINE', 0.0, 5.6, W(2, 'free-throw') - 0.1, t1, 0.27)],
          pins([('X1', 'TOP', W(2, 'tops') - 0.1, t1, 'gold'), ('X2', 'TOP', W(2, 'tops'), t1, 'gold'), ('X5', 'CENTRAL DEFENDER', W(2, 'central') - 0.1, t1, 'gold'),
                ('X3', 'LOW', W(2, 'lows') - 0.1, t1, 'gold'), ('X4', 'LOW', W(2, 'lows'), t1, 'gold')]))
    item('caption', W(2, 'tops'), W(2, 'central') - 0.1, text='2 · TOPS')  # V2 SYS-7: 1.92 s on screen, the sub 'above the elbows' could not be read (the pins name them)
    item('caption', W(2, 'central'), W(2, 'lows') - 0.1, text='1 · CENTRAL DEFENDER', sub='under the free-throw line')  # V2 SYS-7: shorter sub
    item('caption', W(2, 'lows'), t1 + 0.1, text='2 · LOWS', sub='on the blocks')
    t0, t1 = t1, c(4)
    still('01-goals', t0, t1, 'form', 0.0, CAM_PANEL, [ring('X5', S(3), t1, GOLD, 1.05, True), space(0.0, 5.3, W(3, 'own') - 0.1, t1, 0.8),
                                                    protect(W(3, 'help') - 0.1, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Why the middle?', items=[
        {'text': 'Own the high post', 'at': r3(W(3, 'own') - 0.1)}, {'text': 'Cut the passes inside', 'at': r3(W(3, 'cut') - 0.1)},
        {'text': 'Help on every drive', 'at': r3(W(3, 'help') - 0.1)}])
    t0, t1 = t1, c(5)
    still('01-vs23', t0, t1, 'cmp-212', 0.0)
    item('diagram', t0, t1 + 0.3, heading='THE 2-1-2 COMPARED WITH THE 2-3', panels=[
        {'play': 'cmp-212', 't0': 0.0, 't1': PW, 'label': '2-1-2', 'sub': 'the middle stands higher', 'tone': 'gold', 'ring': ['X5']},
        {'play': 'cmp-23', 't0': 0.0, 't1': PW, 'label': '2-3', 'sub': 'the middle lives at the rim', 'tone': 'white', 'ring': ['X5']}],
        note='TWO LOWS GUARD THE RIM TOGETHER', noteAge=r3(W(4, 'guard') - t0))
    t0, t1 = t1, r3(W(5, 'Our') - 0.2)
    still('01-overlap', t0, t1, 'cmp-212', PW)
    item('diagram', t0, t1 + 0.2, heading='ON PAPER, THE TWO OVERLAP', panels=[
        {'play': 'cmp-212', 't0': PW - 1.6, 't1': PC, 'label': '2-1-2', 'sub': 'THE 2-1-2 ZONE', 'tone': 'gold'},
        {'play': 'cmp-23', 't0': PW - 1.6, 't1': PC, 'label': '2-3', 'sub': 'THE 2-3 ZONE DEFENSE', 'tone': 'white'}])
    t0, t1 = t1, chc(6)
    g = W(5, 'drops') - 0.5
    add('01-rule', t0, 'cmp-212', RM(t0, t1, [(t0, mc['p_corner'] - 0.3)] + play_at(g, mc['p_corner'] - 0.3, PC, 0.7)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X5', t0 + 0.1, t1, GOLD, 1.05, True), route('X5', mc['p_corner'], PC, g + 0.2, t1, GOLD, True)]
        + passes('cmp-212', mc['p_corner'] - 0.1, mc['p_corner'] + 0.1, g - 0.2, t1),
        pins([('X5', 'STARTS HIGH', t0 + 0.2, W(5, 'drops') - 0.1, 'gold'), ('X5', 'DROPS WHEN THE BALL GOES LOW', W(5, 'drops'), t1, 'gold')]))
    item('caption', S(5) + 0.05, t1 + 0.1, text='OUR RULE: THE MIDDLE STARTS HIGH', sub='and drops only when the ball goes low')
    cut['ch2'] = t1

    # ============================================================================ CH2 INDIVIDUAL RESPONSIBILITIES
    t0 = cut['ch2']
    chapter(2, t0)
    t1 = c(8)
    g = W(7, 'close') - 0.5
    add('02-tops', t0, 'form', RM(t0, t1, [(t0, 0.0)] + play_at(g, mf['p_wing'] - 0.3, mf['p_wing_c'] + 1.0, 0.6)),
        [key(t0, push(CAM_MAIN, 0.94)), key(t1, push(CAM_MAIN, 0.92), 'linear')],
        markers(t0, t1) + [ring('X2', S(7), t1, GOLD, 1.0, True), ring('X1', W(7, 'sink') - 0.1, t1, GOLD, 1.0),
                           route('X1', mf['p_wing'], mf['p_wing_c'] + 1.0, g + 0.2, t1, WHITE, True)]
        + passes('form', mf['p_wing'] - 0.1, mf['p_wing'] + 0.1, g - 0.2, t1),
        seq([('X2', 'PRESSURE THE BALL', S(7) + 0.2, W(7, 'close') - 0.1, 'gold'), ('X2', 'CLOSE OUT ON THE WING', W(7, 'close'), t1, 'gold'),
             ('X1', 'WEAK SIDE: FREE-THROW LINE', W(7, 'sink') - 0.1, t1, 'gold')]))
    badge(S(7) - 0.2, t1, 'THE TOPS')
    t0, t1 = t1, c(9)
    still('02-lows', t0, t1, 'cmp-212', PC, push(CAM_MAIN, 0.93),
          [ring('X4', S(8), t1, GOLD, 1.0, True), ring('X3', W(8, 'weak-side') - 0.1, t1, GOLD, 1.0, True), protect(W(8, 'weak-side') - 0.2, t1, ('X3',)),
           ftext('BASELINE', 4.2, 0.55, W(8, 'baseline.') - 0.1, t1, 0.45)],
          seq([('X4', 'THE BLOCK', W(8, 'blocks,') - 0.1, t1, 'gold'), ('X4', 'THE CORNER', W(8, 'corners') - 0.1, t1, 'gold'),
               ('X4', 'THE BASELINE', W(8, 'baseline.') - 0.1, t1, 'gold'), ('X3', 'THE RIM', W(8, 'weak-side') - 0.1, t1, 'gold')]))
    badge(S(8) - 0.2, t1, 'THE LOWS')
    t0, t1 = t1, c(10)
    still('02-mid', t0, t1, 'form', 0.0, push(CAM_MAIN, 0.93),
          [ring('X5', S(9), t1, GOLD, 1.05, True), space(0.0, 5.3, W(9, 'high') - 0.1, t1, 0.8)],
          seq([('X5', 'THE HIGH POST', W(9, 'high') - 0.1, t1, 'gold'), ('X5', 'THE INTERIOR PASSES', W(9, 'interior') - 0.1, t1, 'gold'),
               ('X5', 'THE HELP', W(9, 'help.') - 0.1, t1, 'gold')]))
    badge(S(9) - 0.2, t1, 'THE CENTRAL DEFENDER')
    t0, t1 = t1, chc(11)
    mr = M['rot']
    add('02-model', t0, 'rot', RM(t0, t1, fit(t0, t1, mr['p_wing'] - 0.3, mr['p_back_c'] + 0.6, rate=0.9, lead=0.4)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [LINKS(t0, t1, True), prev(DEF, mr['p_wing'] - 0.05, mr['p_wing_c'] + 0.8, t0 + 1.2, t1)] + passes('rot', 0, mr['p_back'] + 0.1, t0, t1))
    item('caption', W(10, 'ball'), t1 + 0.1, text='THE BALL MOVES · ALL FIVE MOVE · ON THE PASS')
    cut['ch3'] = t1

    # ==================================================================================== CH3 THE CENTRAL DEFENDER
    t0 = cut['ch3']
    chapter(3, t0)
    t1 = c(12)
    still('03-head', t0, t1, 'mid', 0.0, CAM_MAIN, [ring('X5', t0 + 0.3, t1, GOLD, 1.05, True)])
    t0, t1 = t1, c(13)
    still('03-top', t0, t1, 'mid', 0.0, push(CAM_MAIN, 0.93), [ring('X5', t0, t1, GOLD, 0.7, True), ftext('FREE-THROW LINE', 0.0, 5.6, t0 + 0.2, t1, 0.27)],
          pins([('X5', 'UNDER THE FREE-THROW LINE', S(12) + 0.3, t1, 'gold')]))
    badge(t0, t1, 'BALL AT THE TOP')
    t0, t1 = t1, c(14)
    g = S(13) + 0.2
    add('03-wing', t0, 'mid', RM(t0, t1, [(t0, mm['p_wing'] - 0.35)] + play_at(g, mm['p_wing'] - 0.35, mm['wing'] + 0.4, 0.55)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X5', t0, t1, GOLD, 1.05, True), route('X5', mm['p_wing'], mm['wing'], g + 0.3, t1, GOLD, True),
                           space(0.0, 5.3, W(13, 'between') - 0.1, t1, 0.7)] + passes('mid', mm['p_wing'] - 0.1, mm['p_wing'] + 0.1, g - 0.2, t1),
        seq([('X5', 'BALL-SIDE MID-POST', W(13, 'slides') - 0.1, t1, 'gold'), ('X5', 'HIGH POST + THE PASS INSIDE', W(13, 'between') - 0.1, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'BALL ON THE WING')
    t0, t1 = t1, c(15)
    g = S(14) + 0.2
    add('03-corner', t0, 'mid', RM(t0, t1, [(t0, mm['p_corner'] - 0.35)] + play_at(g, mm['p_corner'] - 0.35, mm['front'] + 1.0, 0.5)),
        [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95), 'linear')],
        markers(t0, t1) + [ring('X5', t0, t1, GOLD, 1.05, True), route('X5', mm['p_corner'], mm['front'] + 1.0, g + 0.3, t1, GOLD, True),
                           route('X1', mm['p_corner'], mm['front'] + 1.0, W(14, 'fills') - 0.3, t1, WHITE, True)]
        + passes('mid', mm['p_corner'] - 0.1, mm['p_corner'] + 0.1, g - 0.2, t1),
        seq([('X5', 'RECOVERS TO THE BLOCK', W(14, 'recovers') - 0.1, t1, 'gold'), ('X5', 'FRONTS THE POST', W(14, 'fronts') - 0.1, t1, 'gold'),
             ('X1', 'FILLS THE HIGH POST', W(14, 'fills') - 0.2, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'BALL IN THE CORNER  ·  SLOW MOTION')
    mp = M['pen']
    t0, t1 = t1, c(16)
    g = S(15)
    add('03-pen', t0, 'pen', RM(t0, t1, [(t0, mp['drive'] - 0.3)] + play_at(g, mp['drive'] - 0.3, mp['recover'] + 1.0, 0.6)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X5', t0, t1, GOLD, 1.05, True), protect(W(15, 'steps') - 0.1, t1)] + passes('pen', 0, 99, g, t1),
        seq([('X5', 'STEPS UP · STOPS THE BALL', W(15, 'steps') - 0.1, t1, 'gold'), ('X5', 'RECOVERS', W(15, 'recovers.') - 0.2, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'PENETRATION SUPPORT')
    t0, t1 = t1, chc(17)
    still('03-talk', t0, t1, 'mid', mm['wing'], CAM_MAIN, [ring('X5', t0, t1, GOLD, 1.05, True), LINKS(t0, t1)],
          seq([('X5', 'BALL!', W(16, 'ball,') - 0.1, t1, 'gold'), ('X5', 'HELP!', W(16, 'help,') - 0.1, t1, 'gold'),
               ('X5', 'CUTTER!', W(16, 'cutter,') - 0.1, t1, 'gold'), ('X5', 'SHOT!', W(16, 'shot.') - 0.1, t1, 'gold')], hold=0.0))
    item('caption', W(16, 'sees'), t1 + 0.1, text='HE SEES THE WHOLE FLOOR', sub='communication: ball · help · cutter · shot')
    cut['ch4'] = t1

    # ===================================================================================== CH4 PERIMETER COVERAGE
    t0 = cut['ch4']
    chapter(4, t0)
    t1 = c(18)
    still('04-head', t0, t1, 'rot', 0.0, CAM_MAIN, [LINKS(t0, t1)])
    t0, t1 = t1, c(19)
    g = S(18) + 0.3
    add('04-wing', t0, 'rot', RM(t0, t1, [(t0, mr['p_wing'] - 0.35)] + play_at(g, mr['p_wing'] - 0.35, mr['p_wing_c'] + 1.3, 0.45)),
        [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [prev(DEF, mr['p_wing'] - 0.05, mr['p_wing_c'] + 1.3, W(18, 'closes') + 0.8, t1)] + passes('rot', mr['p_wing'] - 0.1, mr['p_wing'] + 0.1, g - 0.2, t1),
        seq([('X2', 'CLOSES OUT', W(18, 'closes') - 0.2, t1, 'gold'), ('X1', 'FREE-THROW LINE', W(18, 'sinks') - 0.2, t1, 'gold'),
             ('X5', 'SLIDES', W(18, 'slides,') - 0.2, t1, 'gold'), ('X4', 'THE POST', W(18, 'lows') - 0.1, t1, 'gold'),
             ('X3', 'THE RIM', W(18, 'rim.') - 0.3, t1, 'gold')]))
    badge(t0, t1, 'TOP TO WING  ·  SLOW MOTION')
    t0, t1 = t1, c(20)
    mov('04-back', t0, t1, 'rot', mr['p_back'] - 0.3, mr['p_lwing_c'] + 0.6, rate=0.9, lead=0.2,
        ov=[prev(DEF, mr['p_back'] - 0.05, mr['p_back_c'] + 0.6, t0 + 1.0, t1)])
    item('caption', W(19, 'everyone'), t1 + 0.1, text='EVERYONE RETURNS')  # V2 SYS-7: 1.65 s on screen, the sub could not be read
    t0, t1 = t1, chc(21)
    still('04-triangle', t0, t1, 'rot', mr['p_wing_c'] + 1.3, push(CAM_MAIN, 0.93),
          [band(['X1', 'X2', 'X5'], W(20, 'triangle:') - 0.3, t1, GOLD, 0.2), space(2.6, 5.2, W(20, 'covers') - 0.1, t1, 0.7)],
          seq([('X2', 'CLOSES OUT', W(20, 'closes') - 0.2, t1, 'gold'), ('X5', 'COVERS THE GAP BEHIND', W(20, 'covers') - 0.1, t1, 'gold')], hold=0.0))
    item('caption', S(20), W(20, 'closes') - 0.2, text='THE TOPS AND THE MIDDLE: A TRIANGLE')
    cut['ch5'] = t1

    # =========================================================================== CH5 CORNER AND BASELINE DEFENSE
    t0 = cut['ch5']
    chapter(5, t0)
    m5 = M['c5-good']
    t1 = c(22)
    still('05-head', t0, t1, 'c5-good', 0.0, CAM_CLOSE)
    t0, t1 = t1, c(23)
    g = W(22, 'takes') - 0.4
    add('05-corner', t0, 'c5-good', RM(t0, t1, [(t0, 0.0)] + play_at(g, m5['p_corner'] - 0.3, m5['closeout'] + 1.2, 0.45)),
        [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.94), 'linear')],
        markers(t0, t1) + [ring('X4', S(22), t1, GOLD, 1.0, True), route('X4', m5['p_corner'], m5['closeout'] + 1.0, g + 0.3, t1, GOLD, True),
                           ftext('BASELINE', 5.2, 0.55, W(22, 'no') - 0.2, t1, 0.45)] + passes('c5-good', 0, m5['p_corner'] + 0.1, g - 0.2, t1),
        seq([('X4', 'THE LOW TAKES THE CORNER', W(22, 'takes') - 0.1, t1, 'gold'), ('X4', 'SHORT STEPS', W(22, 'short') - 0.1, t1, 'gold'),
             ('X4', 'HIGH HAND', W(22, 'high') - 0.1, t1, 'gold'), ('X4', 'NO BASELINE', W(22, 'no') - 0.2, t1, 'gold')]))
    badge(t0, t1, 'WING TO CORNER  ·  SLOW MOTION')
    t0, t1 = t1, c(24)
    still('05-drop', t0, t1, 'c5-good', m5['closeout'] + 1.2, CAM_CLOSE,
          [ring('X5', S(23), t1, GOLD, 1.05, True), protect(W(23, 'weak-side') - 0.3, t1, ('X3',)), prev(['X1', 'X2', 'X3', 'X5'], m5['p_corner'], m5['closeout'] + 1.2, S(23), t1),
           {**dash('O4', 'O2', 0, 0.01, W(23, 'cuts') - 0.1, t1, RED), 'hold': 99}],
          seq([('X5', 'DROPS · FRONTS THE POST', S(23) + 0.1, t1, 'gold'), ('X3', 'OWNS THE RIM', W(23, 'owns') - 0.2, t1, 'gold'),
               ('X2', 'NO PASS BACK', W(23, 'cuts') - 0.1, t1, 'gold'), ('X1', 'HIGH POST', W(23, 'cuts') + 0.4, t1, 'gold')]))
    ms5 = M['c5-short']
    t0, t1 = t1, chc(25)
    mov('05-short', t0, t1, 'c5-short', ms5['p_short'] - 0.9, ms5['behind'] + 0.8, CAM_CLOSE, rate=0.7, lead=0.1,
        # V3 (owner review 20 Dec 2026): the MIDDLE plays the short corner, the low stays with the corner shooter
        ov=[ring('X5', W(24, 'middle') - 0.1, t1, GOLD, 1.05, True), route('X5', ms5['p_short'], ms5['behind'], W(24, 'middle'), t1, GOLD, True),
            protect(W(24, 'rim') - 0.2, t1, ('X3',))],
        scr=seq([('X5', 'THE MIDDLE PLAYS THE BALL', W(24, 'plays') - 0.1, t1, 'gold'), ('X4', 'STAYS IN THE CORNER', W(24, 'stays') - 0.1, t1, 'gold'),
                 ('X3', 'THE RIM', W(24, 'rim') - 0.1, t1, 'gold')]))
    badge(t0, t1, 'SHORT CORNER')
    cut['ch6'] = t1

    # ==================================================================================== CH6 HIGH POST AND HIGH-LOW
    t0 = cut['ch6']
    chapter(6, t0)
    md = M['c6-deny']
    t1 = c(26)
    still('06-head', t0, t1, 'c6-deny', 0.0, CAM_MAIN, [space(0.0, 5.3, t0 + 0.3, t1, 0.9, None, 0, GOLD)])
    t0, t1 = t1, c(27)
    mov('06-deny', t0, t1, 'c6-deny', md['flash'] - 0.3, md['p_back_c'] + 0.4, CAM_MAIN, rate=0.7, lead=0.3,
        ov=[ring('X5', W(26, 'fronts') - 0.3, t1, GOLD, 1.05, True), route('O5', md['flash'], md['front'], t0 + 0.3, t1, WHITE, True)],
        scr=seq([('X5', 'FRONTS FROM THE BALL SIDE', W(26, 'fronts') - 0.1, t1, 'gold'), ('O5', 'NO EASY ENTRY', W(26, 'No') - 0.1, t1, 'white')], hold=0.0))
    badge(t0, t1, 'THE FLASH')
    mh = M['c6-hilo']
    t0, t1 = t1, c(28)
    mov('06-in', t0, t1, 'c6-hilo', mh['p_hp'] - 0.3, mh['catch'] + 1.0, CAM_MAIN, rate=0.6, lead=0.2,
        ov=[ring('X5', S(27), t1, GOLD, 1.05, True), protect(W(27, 'home.') - 0.4, t1)],
        scr=seq([('X5', 'PRESSURES', W(27, 'pressures,') - 0.2, t1, 'gold'), ('X1', 'DIGS', W(27, 'dig,') - 0.2, t1, 'gold'),
                 ('X2', 'DIGS', W(27, 'dig,') - 0.1, t1, 'gold'), ('X3', 'HOME', W(27, 'home.') - 0.3, t1, 'gold'), ('X4', 'HOME', W(27, 'home.') - 0.2, t1, 'gold')]))
    badge(t0, t1, 'HIGH-POST CATCH')
    t0, t1 = t1, c(29)
    mov('06-hilo', t0, t1, 'c6-hilo', mh['p_hilo'] - 0.4, mh['meet'] + 0.7, CAM_CLOSE, rate=0.6, lead=0.1,
        ov=[ring('X4', S(28), t1, GOLD, 1.0, True)], scr=pins([('X4', 'MEETS IT EARLY', W(28, 'meets') - 0.2, t1, 'gold')]))
    badge(t0, t1, 'HIGH-LOW')
    mct = M['c6-cut']
    t0, t1 = t1, chc(30)
    mov('06-cut', t0, t1, 'c6-cut', mct['cut'] - 0.3, mct['body'] + 0.8, CAM_MAIN, rate=0.75, lead=0.1,
        ov=[ring('X3', W(29, 'bodies') - 0.2, t1, GOLD, 1.0, True), route('O5', mct['cut'], mct['body'] + 0.6, t0 + 0.2, t1, WHITE, True), protect(W(29, 'covers') - 0.2, t1, ('X5',))],
        scr=seq([('X3', 'BODIES THE CUTTER', W(29, 'bodies') - 0.1, t1, 'gold'), ('X5', 'COVERS THE RIM', W(29, 'covers') - 0.1, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'BASELINE CUT')
    cut['ch7'] = t1

    # ==================================================================================== CH7 DEFENDING BALL REVERSAL
    t0 = cut['ch7']
    chapter(7, t0)
    m7 = M['c7-fast']
    t1 = c(31)
    still('07-head', t0, t1, 'c7-fast', 0.0, CAM_MAIN, [LINKS(t0, t1)])
    t0, t1 = t1, c(32)
    mov('07-fast', t0, t1, 'c7-fast', m7['p_rev1'] - 0.3, m7['arrive'] + 0.6, CAM_MAIN, rate=0.75, lead=0.2,
        ov=[prev(DEF, m7['p_rev2'] - 0.05, m7['arrive'] + 0.6, W(31, 'Arrive') - 0.2, t1), LINKS(t0, t1)])
    item('caption', S(31), W(31, 'Arrive') - 0.1, text='MOVE ON THE PASS')
    item('caption', W(31, 'Arrive'), t1 + 0.1, text='ARRIVE WITH THE CATCH')
    msk = M['c7-skip']
    t0, t1 = t1, c(33)
    mov('07-skip', t0, t1, 'c7-skip', msk['p_skip'] - 0.3, msk['closeout'] + 1.0, CAM_MAIN, rate=0.7, lead=0.2,
        ov=[ring('X2', W(32, 'weak-side') - 0.1, t1, GOLD, 1.0, True), ring('X5', W(32, 'crosses') - 0.2, t1, GOLD, 1.05, True),
            prev(DEF, msk['p_skip'] - 0.05, msk['closeout'] + 1.0, W(32, 'crosses'), t1)],
        scr=seq([('X2', 'CLOSES OUT SHORT', W(32, 'closes') - 0.1, t1, 'gold'), ('X5', 'CROSSES THE LANE', W(32, 'crosses') - 0.1, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'SKIP PASS')
    t0, t1 = t1, chc(34)
    still('07-shape', t0, t1, 'c7-skip', msk['p_back_c'] + 1.0, CAM_MAIN, [LINKS(t0, t1, True)],
          pins([('X1', '2', S(33) + 0.3, t1, 'gold'), ('X2', '2', S(33) + 0.4, t1, 'gold'), ('X5', '1', S(33) + 0.6, t1, 'gold'),
                ('X3', '2', S(33) + 0.8, t1, 'gold'), ('X4', '2', S(33) + 0.9, t1, 'gold')]))
    item('caption', S(33), t1 + 0.1, text='AFTER EVERY SWING, THE SHAPE COMES BACK', sub='collective balance: 2 · 1 · 2')
    cut['ch8'] = t1

    # ==================================================================================== CH8 DEFENSIVE REBOUNDING
    t0 = cut['ch8']
    chapter(8, t0)
    m8 = M['c8-reb']
    t1 = c(35)
    still('08-head', t0, t1, 'c8-reb', 0.0, CAM_MAIN)
    t0, t1 = t1, c(36)
    mov('08-find', t0, t1, 'c8-reb', m8['shot'] - 0.3, m8['find'] + 0.8, CAM_MAIN, rate=0.45, lead=0.2)
    item('caption', S(35), t1 + 0.1, text='FIND A BODY · CONTACT · THEN THE BALL')
    t0, t1 = t1, c(37)
    still('08-jobs', t0, t1, 'c8-reb', m8['rim'] + 0.1, CAM_MAIN, [],
          seq([('X2', 'THE SHOOTER', S(36) + 0.1, t1, 'gold'), ('X4', 'THE BLOCK', W(36, 'lows') - 0.1, t1, 'gold'),
               ('X3', 'THE BLOCK', W(36, 'lows'), t1, 'gold'), ('X1', 'LONG REBOUND', W(36, 'long') - 0.4, t1, 'gold')]))
    badge(t0, t1, 'EVERYONE HAS A BODY')
    t0, t1 = t1, chc(38)
    mov('08-mid', t0, t1, 'c8-reb', m8['shot'] - 0.2, m8['p_outlet_c'] + 0.6, CAM_CLOSE_L if False else CAM_MAIN, rate=0.55, lead=0.1,
        ov=[ring('X5', t0 + 0.2, t1, GOLD, 1.05, True), route('X5', m8['shot'], m8['reb'], W(37, 'drops') - 0.3, t1, GOLD, True)],
        scr=seq([('X5', 'DROPS TO THE RIM', W(37, 'drops') - 0.1, t1, 'gold'), ('X5', 'TAKES THE NEAREST CRASHER', W(37, 'nearest') - 0.2, t1, 'gold')], hold=0.0))
    badge(t0, t1, 'THE CENTRAL DEFENDER ON THE RELEASE')
    cut['ch9'] = t1

    # ============================================================================== CH9 STRENGTHS AND VULNERABILITIES
    t0 = cut['ch9']
    chapter(9, t0)
    t1 = c(39)
    still('09-head', t0, t1, 'form', 0.0, CAM_MAIN)
    t0, t1 = t1, c(40)
    still('09-people', t0, t1, 'form', 0.0, CAM_PANEL, [ring('X5', W(39, 'smart,') - 0.1, t1, GOLD, 1.05), ring('X1', W(39, 'active') - 0.1, t1, GOLD, 1.0),
                                                       ring('X2', W(39, 'active') - 0.1, t1, GOLD, 1.0), protect(W(39, 'lows') - 0.1, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Personnel', items=[
        {'text': 'A smart, mobile central defender', 'at': r3(W(39, 'smart,') - 0.1)}, {'text': 'Two active tops', 'at': r3(W(39, 'active') - 0.1)},
        {'text': 'Two lows who rebound', 'at': r3(W(39, 'lows') - 0.1)}])
    t0, t1 = t1, c(41)
    still('09-plus', t0, t1, 'form', mf['p_wing_c'] + 1.0, CAM_PANEL, [LINKS(t0, t1, True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Strengths', items=[
        {'text': 'A protected high post', 'at': r3(W(40, 'protected') - 0.2)}, {'text': 'Help on every drive', 'at': r3(W(40, 'help') - 0.1)},
        {'text': 'Two defenders at the rim', 'at': r3(W(40, 'two') - 0.1)}])
    t0, t1 = t1, c(42)
    still('09-minus', t0, t1, 'cmp-212', PC, CAM_PANEL, [space(-6.2, 1.4, W(41, 'corners') - 0.1, t1, 0.9, None, 0, RED),
                                                       space(-5.0, 7.0, W(41, 'skip') - 0.1, t1, 0.9, None, 0, RED),
                                                       space(2.6, 2.4, W(41, 'slow') - 0.1, t1, 0.8, None, 0, RED)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Weaknesses', items=[
        {'text': 'Corners stretch the lows', 'at': r3(W(41, 'corners') - 0.1), 'tone': 'white'},
        {'text': 'Skip passes', 'at': r3(W(41, 'skip') - 0.1), 'tone': 'white'}, {'text': 'A slow middle: empty block', 'at': r3(W(41, 'slow') - 0.1), 'tone': 'white'}])
    t0, t1 = t1, chc(43)
    still('09-compare', t0, t1, 'cmp-212', PW)
    item('table', t0 + 0.05, r3(W(42, 'Choose') - 0.1), heading='HALF-COURT ZONES COMPARED',
         cols=[{'text': '2-1-2', 'at': r3(t0 + 0.1)}, {'text': '2-3', 'at': r3(t0 + 0.2)}, {'text': '1-2-2', 'at': r3(t0 + 0.3)}, {'text': '3-2', 'at': r3(t0 + 0.4)}],
         rows=[{'label': 'Baseline size', 'at': r3(W(42, 'baseline') - 0.1), 'cells': ['Two low', 'Three low', 'Two low', 'Two low']},
               {'label': 'High post', 'at': r3(W(42, 'high-post') - 0.1), 'cells': ['Owned by the middle', 'Open area', 'Top drops onto it', 'Top drops onto it']},
               {'label': 'Corner', 'at': r3(W(42, 'one-two-two') - 0.1), 'cells': ['The low', 'The forward', 'The wing', 'The low']},
               {'label': 'Rim', 'at': r3(W(42, 'keeps') - 0.1), 'cells': ['Two at the rim', 'Centre at the rim', 'Two at home', 'Low takes the corner']}], hi=[0])
    item('caption', W(42, 'Choose'), t1 + 0.1, text='CHOOSE IT FOR YOUR PLAYERS', sub='and for this opponent')
    cut['ch10'] = t1

    # ========================================================================================= CH10 COMMON MISTAKES
    t0 = cut['ch10']
    chapter(10, t0)
    ix = lambda k, word: [norm(w['text']) for w in L[k]].index(norm(word))
    mst, mlt, msl, mcu, mco, mbd = M['c5-static'], M['c5-late'], M['c7-slow'], M['m-cut'], M['m-collapse'], M['c8-bad']
    mgc = M['c6-cut']
    MIS = [  # (line, last word of the WRONG part, bad play, b0, b1, good play, g0, g1, bad label, good label, red ring, gold ring)
        (44, 'catches.', 'c5-static', mst['p_corner'] - 0.2, mst['layup_in'], 'c5-good', m5['p_corner'] - 0.2, m5['front'] + 1.0, 'THE MIDDLE STAYS HIGH', 'RECOVER ON THE PASS', 'X5', 'X5'),
        (45, 'three.', 'c5-late', mlt['p_corner'] - 0.2, mlt['shot_in'], 'c5-good', m5['p_corner'] - 0.2, m5['closeout'] + 1.0, 'THE LOW WAITS', 'LEAVE ON THE PASS', 'X4', 'X4'),
        (46, 'shot.', 'c7-slow', msl['p_rev1'] - 0.2, msl['shot_in'], 'c7-fast', m7['p_rev1'] - 0.2, m7['arrive'] + 0.6, 'THEY WAIT FOR THE CATCH', 'MOVE WITH THE BALL', 'X1', 'X1'),
        (47, 'layup.', 'm-cut', mcu['cut'] - 0.2, mcu['layup_in'], 'c6-cut', mgc['cut'] - 0.2, mgc['body'] + 0.8, 'THE LOW WATCHES THE BALL', 'BODY THE CUTTER', 'X3', 'X3'),
        (48, 'three.', 'm-collapse', mco['drive'] - 0.2, mco['shot_in'], 'pen', mp['drive'] - 0.2, mp['recover'] + 0.8, 'EVERYONE HELPS', 'ONE HELPER · THE REST STAY HOME', 'X1', 'X5'),
        (49, 'putback.', 'c8-bad', mbd['shot'] - 0.3, mbd['reb'] + 0.6, 'c8-reb', m8['shot'] - 0.2, m8['reb'] + 0.4, 'THE MIDDLE RUNS OUT', 'MIDDLE TO THE RIM · FIND A BODY', 'X5', 'X5'),
    ]
    cut['m1'] = c(44, 0.3)
    item('chapter', t0, cut['m1'], n=10, total=NCH, title=CHAPTERS[9].upper(), sub=SUBS[10])
    learn[:] = [x for x in learn if not (x['type'] == 'chapter' and x.get('n') == 10 and x['to'] != r3(cut['m1']))]
    still('10-head', t0, cut['m1'], 'form', 0.0, CAM_MAIN)
    CLOSEPL = ('c5-static', 'c5-late', 'c5-good')
    for i, (k, wend, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(L[k][ix(k, wend)]['end'] + 0.3)
        b = c(k + 1) if k < 49 else chc(50)
        cut[f'm{i + 2}' if k < 49 else 'ch11'] = b
        cm = CAM_CLOSE if pb in CLOSEPL else CAM_MAIN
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

    def live(sid, play, t0_, t1_, label, p0=0.0, p1=None, lead=0.3, cm=None):
        p1 = PL[play]['duration'] if p1 is None else p1
        cm = cm or CAM_MAIN
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1, rate=1.0, lead=lead)), [key(t0_, cm), key(t1_, push(cm, 0.97), 'linear')],
            markers(t0_, t1_) + passes(play, 0, 99, t0_, t1_))
        item('badge', t0_ + 0.4, t1_, text=label + '  ·  GAME SPEED', **({'tone': 'red'} if 'WRONG' in label else {}))

    def replay(sid, play, t0_, t1_, p0, p1, label, ov=(), pn=(), cm=None):
        cm = cm or CAM_CLOSE
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1)), [key(t0_, cm), key(t1_, push(cm, 0.96), 'linear')],
            markers(t0_, t1_) + [prev(DEF, p0 + 0.3, p1, t0_ + 1.2, t1_)] + passes(play, p0 - 0.1, 99, t0_, t1_) + list(ov), list(pn))
        item('badge', t0_ + 0.05, t1_, text=label + '  ·  TACTICAL REPLAY')

    cut['g1'] = c(51, 0.3)
    still('11-head', t0, cut['g1'], 'g1', 0.0, CAM_MAIN)
    cut['g1r'] = c(52)
    live('11-g1-live', 'g1', cut['g1'], cut['g1r'], 'POSSESSION 1', p1=mg1['secured'] + 0.6)
    cut['g2'] = c(53, 0.3)
    replay('11-g1-replay', 'g1', cut['g1r'], cut['g2'], mg1['p_wing'] + 0.3, mg1['secured'] + 0.6, 'POSSESSION 1', cm=CAM_MAIN,
           pn=seq([('X5', 'FRONTS THE FLASH', W(52, 'fronted.') - 0.4, cut['g2'], 'gold'), ('X5', 'PRESSURES THE CATCH', W(52, 'pressure,') - 0.2, cut['g2'], 'gold'),
                   ('X2', 'CLOSES OUT', W(52, 'Kick-out,') - 0.1, cut['g2'], 'gold'), ('X5', 'REBOUND', W(52, 'rebound.') - 0.3, cut['g2'], 'gold')], hold=0.0))
    cut['g2r'] = c(54)
    live('11-g2-live', 'g2', cut['g2'], cut['g2r'], 'POSSESSION 2', p1=mg2['secured'] + 0.6)
    cut['g3'] = c(55, 0.3)
    replay('11-g2-replay', 'g2', cut['g2r'], cut['g3'], mg2['p_corner'] - 0.3, mg2['secured'] + 0.6, 'POSSESSION 2',
           pn=seq([('X4', 'CUTS OFF THE BASELINE', W(54, 'low') - 0.2, cut['g3'], 'gold'), ('X5', 'HOME ON THE BLOCK', W(54, 'middle') - 0.2, cut['g3'], 'gold'),
                   ('X2', 'CLOSES OUT', W(54, 'Kick') - 0.2, cut['g3'], 'gold'), ('X5', 'REBOUND', W(54, 'rebound.') - 0.3, cut['g3'], 'gold')], hold=0.0))
    cut['g3g'] = r3(Ee(56) + 0.45)
    live('11-g3-bad', 'g3-bad', cut['g3'], cut['g3g'], 'POSSESSION 3 · THE WRONG WAY', p0=0.3, p1=mg3b['layup_in'] + 0.4, lead=0.2)
    item('caption', S(56), cut['g3g'] + 0.1, text='THE MIDDLE STAYS ON THE OLD SIDE', sub='the post scores', tone='red')
    cut['summary'] = chc(58)
    live('11-g3-good', 'g3-good', cut['g3g'], cut['summary'], 'POSSESSION 3 · CORRECTED', p0=0.3, p1=mg3g['secured'] + 0.6, lead=0.1)
    item('caption', S(57), min(cut['summary'] + 0.1, S(57) + 7.5), text='CORRECTED: THE MIDDLE CROSSES WITH THE PASS'  # V2 SYS-3: ends before the shot reaches the top strip
         , sub='closeout short · contested shot · rebound')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(W(58, 'E2A') - 0.35)
    t1 = cut['outro']
    p0s = mf['p_wing'] - 0.4
    add('12-summary', t0, 'form', RM(t0, t1, [(t0, p0s)] + play_at(t0 + 0.3, p0s, min(pend('form'), p0s + (t1 - t0 - 0.3) * 0.5), 0.5)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [LINKS(t0, t1, True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='THE 2-1-2 ZONE DEFENSE', items=[
        {'text': 'TWO ON TOP', 'at': r3(S(58) - 0.1)}, {'text': 'ONE IN THE MIDDLE · STARTS HIGH', 'at': r3(W(58, 'One') - 0.1)},
        {'text': 'TWO AT HOME', 'at': r3(W(58, 'Two', 1) - 0.1)}, {'text': 'THE LOW TAKES THE CORNER · THE MIDDLE DROPS', 'at': r3(W(58, 'Two', 1) + 0.6)},
        {'text': 'MOVE ON EVERY PASS', 'at': r3(W(58, 'Move') - 0.1)}, {'text': 'FINISH WITH THE REBOUND', 'at': r3(W(58, 'finish') - 0.1)}])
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

    # SYS-7 (V2, 13 Dec 2026, owner QA; same rule as E2AL-017 / 032 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short
    # one keeps its 'from' (voice anchor) and is held longer, up to the next caption. What still cannot be read is reported.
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
    shots.sort(key=lambda s: s['at'])
    for a_, b_ in zip(shots, shots[1:]):
        assert b_['at'] > a_['at'], ('shot order', a_['id'], b_['id'])

    ep = {'id': 'e2al-057-2-1-2-zone-defense', 'title': 'E2A LEARN 057 - The 2-1-2 Zone Defense', 'fps': 30, 'voice': voice,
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
    _fit = os.path.join(D, 'e2al057.fit.words.json')
    ap.add_argument('--words', default=_fit if os.path.exists(_fit) else os.path.join(D, 'e2al057.est.words.json'))
    ap.add_argument('--voice', default='e2al057/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # SYS-3 (V2, 13 Dec 2026): a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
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
