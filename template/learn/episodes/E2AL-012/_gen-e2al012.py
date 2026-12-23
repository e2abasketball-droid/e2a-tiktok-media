#!/usr/bin/env python3
"""E2A LEARN 012 - The 3-2 Zone Defense (E2AL-012). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps),
same architecture as E2AL-001/002: Tactical3D (court, players, ball, 3D telestration) + the E2A Learn graphic layer.
Defensive perspective: subtle 3-2 coverage shading (coverage3d scheme '3-2', areas FOLLOW the defenders), pins name each
defender's job, prevMarks show the rotation, red = mistakes, side-by-side 2D diagrams for comparisons.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-012/e2al012.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-012/plays.py -> tactical/plays/e2al12-*.json (validated: learn/lib/validate.py, rules.py, test-play.mts).

  python3 learn/episodes/E2AL-012/_gen-e2al012.py --voice e2al012/mix.final.wav --out /tmp/e2al12/props.json [--meta M.json] [--words est]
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
PL = {k[len('e2al12-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 3-2 zone', 'Individual responsibilities', 'Positioning & ball movement', 'Defending the corners',
            'Baseline & short corner', 'Defending the high post', 'Defending overloads', 'Ball reversal & weak side',
            'Defensive rebounding', '3-2 vs 2-3', 'Common mistakes', 'Complete game situations']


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
CAM_OUTLET = cam((-7.3, 7.3, 1.0, 13.0), safe=(0.03, 0.03, 0.12, 0.12))   # 13 Dec C-012-3: rim -> half court, legend clear
# 13 Dec C-012-3: rebound clips: target 0.3 m higher + 5 % wider, the high ball (shot arc / rim bounce) stays in frame
CAM_CLOSE_SHOT = {**CAM_CLOSE, 'target': [CAM_CLOSE['target'][0], CAM_CLOSE['target'][1], round(CAM_CLOSE['target'][2] + 0.3, 3)], 'dist': round(CAM_CLOSE['dist'] * 1.05, 3)}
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

    # V4 (20 Dec 2026): the standard outro (E2AL-001 audio) is 0.24 s shorter than the V3 line; the end card keeps the V3
    # length so the frame count stays 13,985 (only the outro chunk changes)
    END = max(r3(words[-1]['end'] + 3.6), 466.16)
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
                b = min(b, specs[i + 1][2] + hold)
            out.append((p, txt, a, b, tone))
        return pins(out)
    c = lambda k, lead=0.25: r3(S(k) - lead)                  # cut inside a chapter: just before line k
    chc = lambda k: r3(Ee(k - 1) + 0.35)                      # chapter cut: in the pause before the chapter's first line
    FIRST = {1: 1, 2: 5, 3: 9, 4: 15, 5: 21, 6: 25, 7: 29, 8: 33, 9: 37, 10: 41, 11: 46, 12: 57}
    SUBS = {1: 'formation · objectives · an active structure', 2: 'one consistent model', 3: 'all five move on every pass',
            4: 'the hardest job in the 3-2', 5: 'behind the top line', 6: 'the space behind X1', 7: 'three threats on one side',
            8: 'move on the pass, not on the catch', 9: 'only two start near the rim', 10: 'same offense, two zones',
            11: 'wrong, then right', 12: 'game speed, then slow motion'}

    def chapter(n, t0, until=None):
        # 13 Dec S-READ: chapter 1 is on screen only ~1.7 s before the voice: title only (the sub made 8 words in 1.7 s)
        item('chapter', t0, until if until is not None else S(FIRST[n]) + 0.3, n=n, total=12, title=CHAPTERS[n - 1].upper(), **({} if n == 1 else {'sub': SUBS[n]}))

    def still(sid, t0, t1, play, p, cm=None, ov=(), scr=(), drift=True):
        cm = cm or CAM_MAIN
        add(sid, t0, play, RM(t0, t1, [(t0, p)]), [key(t0, cm), key(t1, push(cm, 0.97) if drift else cm, 'linear')], markers(t0, t1) + list(ov), scr)

    m = M['rot']
    # ================================================================================================ 00 INTRO
    cut['ch1'] = chc(1)
    t0, t1 = 0.0, cut['ch1']
    add('00-intro', t0, 'rot', RM(t0, t1, [(t0, 0.0)]), [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(W(0, 'Pressure') - 0.4, t1) + [links(W(0, 'Pressure') - 0.2, t1, hull=True), coverage(W(0, 'without'), t1, dim=0.55)])
    item('intro', 0, W(0, 'Pressure') - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE 3-2', 'ZONE DEFENSE'],
         sub='A coaching masterclass: responsibilities, rotations, corners, the high post and rebounding.', code='E2AL-012')
    # SYS-7 (13 Dec 2026): one caption with a sub-line instead of two short ones (each was under words/3.3 + 0.6 s)
    item('caption', W(0, 'Pressure'), t1 + 0.1, text='PRESSURE THE PERIMETER', sub='without giving up the basket')

    # ================================================================================== CH1 UNDERSTANDING THE 3-2
    t0 = cut['ch1']
    chapter(1, t0)
    cut['c1g'] = c(2)
    t1 = cut['c1g']
    ta, tb = W(1, 'Three'), W(1, 'Two')
    still('01-structure', t0, t1, 'rot', 0.0, CAM_MAIN,
          [band(['X2', 'X1', 'X3'], ta, t1, WHITE, 0.2), band(['X4', 'X5'], tb, t1, WHITE, 0.16), coverage(tb + 1.2, t1, dim=0.55)],
          pins([('X1', 'MIDDLE', W(1, 'middle') - 0.1, t1, 'gold'), ('X2', 'WING', W(1, 'wings') - 0.1, t1, 'gold'), ('X3', 'WING', W(1, 'wings'), t1, 'gold'),
                ('X4', 'LOW', tb + 0.2, t1, 'gold'), ('X5', 'LOW', tb + 0.35, t1, 'gold')]))
    item('caption', ta, tb - 0.15, text='3 UP TOP')   # SYS-7: sub-line spoken, no time to read it
    item('caption', tb, t1 + 0.1, text='2 LOW', sub='one each side of the lane')
    t0 = cut['c1g']
    cut['c1v'] = c(3)
    t1 = cut['c1v']
    still('01-goals', t0, t1, 'rot', 0.0, CAM_PANEL, [coverage(t0, t1, dim=0.5), protect(W(2, 'protect'), t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='The objectives', items=[
        {'text': 'Contest shooters', 'at': r3(W(2, 'Contest') - 0.1)}, {'text': 'Disrupt passing', 'at': r3(W(2, 'disrupt') - 0.1)},
        {'text': 'Control penetration', 'at': r3(W(2, 'control') - 0.1)}, {'text': 'Protect the paint by rotating', 'at': r3(W(2, 'protect') - 0.1)}])
    t0 = cut['c1v']
    cut['c1a'] = c(4)
    t1 = cut['c1a']
    still('01-vs', t0, t1, 'c10-32', 0.0)
    item('diagram', t0, t1 + 0.3, heading='THE 3-2 COMPARED WITH THE 2-3', panels=[
        {'play': 'c10-32', 't0': 0.0, 't1': 0.01, 'label': '3-2', 'sub': 'meets shooters earlier', 'tone': 'gold', 'ring': ['X2', 'X1', 'X3']},
        {'play': 'c10-23', 't0': 0.0, 't1': 0.01, 'label': '2-3', 'sub': 'more bodies near the rim', 'tone': 'white', 'ring': ['X3', 'X4', 'X5']}],
        note='DIFFERENT PRIORITIES', noteSub='perimeter pressure · rim protection', noteAge=r3(W(3, 'but') - t0))
    # line 4 + the long pause: a full possession at game speed
    t0 = cut['c1a']
    cut['ch2'] = r3(S(5) - 1.9)
    t1 = cut['ch2']
    mg1 = M['g1']
    add('01-live', t0, 'g1', RM(t0, t1, fit(t0, t1, 0.0, mg1['end'], rate=1.0, lead=0.5)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1)] + passes('g1', 0, 99, t0, t1))
    item('caption', S(4), W(4, 'It', 1) - 0.1, text='NOT FIVE PLAYERS GUARDING AREAS', tone='white')
    item('caption', W(4, 'It', 1), Ee(4) + 0.4, text='ONE STRUCTURE · MOVES ON EVERY PASS')
    item('badge', Ee(4) + 0.3, t1, text='FULL POSSESSION · GAME SPEED')

    # ============================================================================ CH2 INDIVIDUAL RESPONSIBILITIES
    t0 = cut['ch2']
    chapter(2, t0)
    cut['c2w'] = c(6)
    t1 = cut['c2w']
    gw = W(5, 'drops') - 0.7
    add('02-x1', t0, 'rot', RM(t0, t1, [(t0, 0.0)] + play_at(gw, m['p_wing'] - 0.3, m['p_wing_c'] + 1.0, 0.7)), [key(t0, push(CAM_MAIN, 0.94)), key(t1, push(CAM_MAIN, 0.94))],
        markers(t0, t1) + [ring('X1', S(5), t1, GOLD, 1.0, True), coverage(S(5), t1, active=['X1'], dim=0.55),
                           route('X1', m['p_wing'], m['p_wing_c'] + 1.0, gw, t1, WHITE, True)] + passes('rot', m['p_wing'] - 0.1, m['p_wing'] + 0.1, gw - 0.2, t1),
        pins([('X1', 'THE MIDDLE', S(5) + 0.2, W(5, 'Owns') - 0.1, 'gold'), ('X1', 'CENTRAL LANES', W(5, 'Owns'), W(5, 'drops') - 0.1, 'gold'),
              ('X1', 'DROPS TO THE HIGH POST', W(5, 'drops'), t1, 'gold')]))
    item('badge', S(5), t1, text='X1 · THE MIDDLE')
    t0 = cut['c2w']
    cut['c2l'] = c(7)
    t1 = cut['c2l']
    gs = W(6, 'sink') - 0.9
    add('02-wings', t0, 'rot', RM(t0, t1, [(t0, m['p_wing_c'] + 1.0)] + play_at(gs, m['p_corner'] - 0.3, m['p_corner_c'] + 1.0, 0.75)),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [ring('X2', S(6), t1, WHITE, 0.95), ring('X3', S(6), t1, GOLD, 1.0, True), coverage(S(6), t1, active=['X2', 'X3'], dim=0.55),
                           prev(['X2', 'X3'], m['p_corner'] - 0.05, m['p_corner_c'] + 1.0, gs + 0.6, t1)]
        + passes('rot', m['p_corner'] - 0.1, m['p_corner'] + 0.1, gs - 0.2, t1),
        pins([('X3', 'PRESSURE · CONTEST', W(6, 'Pressure') - 0.1, W(6, 'protect') - 0.1, 'gold'), ('X3', 'PROTECT THE DRIVE', W(6, 'protect'), gs + 0.3, 'gold'),
              ('X3', 'SINKS', W(6, 'sink') - 0.1, t1, 'gold'), ('X2', 'SINKS', W(6, 'sink'), t1, 'gold')]))
    item('badge', S(6), t1, text='X2 & X3 · THE WINGS')
    t0 = cut['c2l']
    cut['c2m'] = c(8)
    t1 = cut['c2m']
    pc = m['p_corner_c'] + 1.0
    still('02-lows', t0, t1, 'rot', pc, push(CAM_MAIN, 0.93),
          [ring('X4', S(7), t1, GOLD, 1.0, True), ring('X5', S(7), t1, GOLD, 1.0, True), coverage(S(7), t1, active=['X4', 'X5'], dim=0.55),
           protect(W(7, 'Protect'), W(7, 'baseline') - 0.1, ('X4',))],
          pins([('X4', 'THE RIM', W(7, 'Protect'), W(7, 'post') - 0.1, 'gold'), ('X5', 'BASELINE · CORNER', W(7, 'baseline'), W(7, 'glass') - 0.1, 'gold'),
                ('X4', 'THE POST', W(7, 'post'), W(7, 'glass') - 0.1, 'gold'), ('X4', 'OWN THE GLASS', W(7, 'glass') - 0.1, t1, 'gold'),
                ('X5', 'OWN THE GLASS', W(7, 'glass'), t1, 'gold')]))
    item('badge', S(7), t1, text='X4 & X5 · THE LOWS')
    t0 = cut['c2m']
    cut['ch3'] = chc(9)
    t1 = cut['ch3']
    still('02-model', t0, t1, 'rot', pc, CAM_PANEL, [ring('X5', W(8, 'low') - 0.2, t1, GOLD, 1.0, True), links(W(8, 'All'), t1, hull=True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Our model', items=[
        {'text': 'Coaches teach it differently', 'at': r3(S(8))}, {'text': 'The low defender takes the corner', 'at': r3(W(8, 'low') - 0.1)},
        {'text': 'All five share the same rules', 'at': r3(W(8, 'All') - 0.1)}])

    # ============================================================================ CH3 POSITIONING & BALL MOVEMENT
    t0 = cut['ch3']
    chapter(3, t0)
    cut['c3w'] = c(10)
    t1 = cut['c3w']
    still('03-top', t0, t1, 'rot', 0.0, CAM_MAIN, [coverage(S(9), t1, dim=0.5), links(S(9), t1)],
          pins([('X1', 'PRESSURES', W(9, 'X1'), t1, 'gold'), ('X2', 'WIDE OF THE ELBOW', W(9, 'wings'), t1, 'gold'), ('X3', 'WIDE OF THE ELBOW', W(9, 'wings') + 0.1, t1, 'gold'),
                ('X4', 'BLOCK', W(9, 'lows'), t1, 'gold'), ('X5', 'BLOCK', W(9, 'lows') + 0.1, t1, 'gold')]))
    item('badge', S(9), t1, text='BALL AT THE TOP')

    def situation(sid, k, t0_, t1_, p0, p1, rate, ov, pn, g=None, label=None):
        g = S(k) + 0.3 if g is None else g
        pts = [(t0_, p0)] + play_at(g, p0, p1, rate)
        add(sid, t0_, 'rot', RM(t0_, t1_, pts), [key(t0_, CAM_MAIN), key(t1_, CAM_MAIN)],
            markers(t0_, t1_) + [coverage(t0_, t1_, dim=0.5)] + ov + passes('rot', p0 - 0.05, p1, g - 0.2, t1_), pn)
        item('badge', t0_ + 0.05, t1_, text=label + ('  ·  SLOW MOTION' if rate < 0.8 else ''))

    cut['c3l'] = c(11)
    t1 = cut['c3l']
    situation('03-wing', 10, cut['c3w'], t1, m['p_wing'] - 0.35, m['p_wing_c'] + 1.3, 0.55,
              [prev(DEF, m['p_wing'] - 0.05, m['p_wing_c'] + 1.3, S(10) + 1.3, t1)],
              seq([('X3', 'CLOSES OUT', W(10, 'X3'), t1, 'gold'), ('X1', 'ELBOW', W(10, 'X1'), t1, 'gold'), ('X2', 'FREE-THROW LINE', W(10, 'X2'), t1, 'gold'),
                    ('X5', 'POST', W(10, 'X5'), t1, 'gold'), ('X4', 'RIM', W(10, 'X4'), t1, 'gold')]), label='RIGHT WING')
    cut['c3c'] = c(12)
    t1 = cut['c3c']
    situation('03-left', 11, cut['c3l'], t1, m['p_rev2'] - 0.3, m['p_rev2_c'] + 1.0, 0.8,
              [prev(DEF, m['p_rev2'] - 0.05, m['p_rev2_c'] + 1.0, S(11) + 1.0, t1)], [], g=S(11) + 0.1, label='LEFT WING')
    item('caption', W(11, 'same'), t1 + 0.1, text='THE SAME RULES · MIRRORED')
    cut['c3r'] = c(13)
    t1 = cut['c3r']
    situation('03-corner', 12, cut['c3c'], t1, m['p_corner'] - 0.35, m['p_corner_c'] + 1.3, 0.55,
              [prev(DEF, m['p_corner'] - 0.05, m['p_corner_c'] + 1.3, S(12) + 1.3, t1)],
              seq([('X5', 'CLOSES OUT', W(12, 'X5'), t1, 'gold'), ('X4', 'CROSSES TO THE POST', W(12, 'X4'), t1, 'gold'),
                    ('X3', 'CUTS OFF THE PASS BACK', W(12, 'X3'), t1, 'gold'), ('X1', 'HIGH POST', W(12, 'X1'), t1, 'gold'),
                    ('X2', 'TO THE RIM', W(12, 'X2'), t1, 'gold')]), label='CORNER')
    cut['c3s'] = c(14)
    t1 = cut['c3s']
    situation('03-rev', 13, cut['c3r'], t1, m['p_rev1'] - 0.3, m['p_rev2_c'] + 0.8, 0.75,
              [prev(DEF, m['p_rev2'] - 0.05, m['p_rev2_c'] + 0.8, W(13, 'Everybody') + 1.4, t1)], [], g=S(13) + 0.1, label='REVERSAL')
    item('caption', W(13, 'Everybody'), t1 + 0.1, text='EVERYBODY MOVES WHILE THE BALL IS IN THE AIR')
    cut['ch4'] = chc(15)
    t1 = cut['ch4']
    situation('03-skip', 14, cut['c3s'], t1, m['p_skip'] - 0.3, m['p_skip_c'] + 1.2, 0.6,
              [prev(DEF, m['p_skip'] - 0.05, m['p_skip_c'] + 1.2, W(14, 'everyone'), t1), ring('X3', W(14, 'wing') - 0.2, t1, GOLD, 1.0, True)],
              pins([('X3', 'CLOSES OUT SHORT', W(14, 'closes') - 0.1, t1, 'gold')]), label='SKIP PASS')
    item('caption', W(14, 'everyone'), t1 + 0.1, text='EVERYONE SLIDES ONE SPOT')

    # =================================================================================== CH4 DEFENDING THE CORNERS
    t0 = cut['ch4']
    chapter(4, t0)
    m4 = M['c4-good']
    cut['c4r'] = c(16)
    t1 = cut['c4r']
    g = W(15, 'When') - 0.3
    add('04-hard', t0, 'c4-good', RM(t0, t1, [(t0, 0.0)] + play_at(g, m4['p_corner'] - 0.3, m4['p_corner_c'] + 0.4, 0.8)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [ring('X5', S(15), t1, GOLD, 1.0, True), ring('X4', W(15, 'other'), t1, WHITE, 0.95), protect(W(15, 'other'), t1, ('X4',))]
        + passes('c4-good', 0, m4['p_corner'] + 0.1, g - 0.2, t1))
    item('caption', S(15), W(15, 'When') - 0.1, text='THE HARDEST JOB')
    item('caption', W(15, 'When'), t1 + 0.1, text='ONE LOW LEAVES · THE OTHER OWNS THE PAINT')
    t0 = cut['c4r']
    cut['c4c'] = c(17)
    t1 = cut['c4c']
    add('04-rot', t0, 'c4-good', RM(t0, t1, fit(t0, t1, m4['p_corner'] - 0.3, m4['closeout'] + 1.0, rate=0.5)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [prev(DEF, m4['p_corner'] - 0.05, m4['closeout'] + 1.0, t0 + 0.8, t1)] + passes('c4-good', 0, m4['p_corner'] + 0.1, t0, t1),
        seq([('X5', 'CLOSES OUT', W(16, 'X5'), t1, 'gold'), ('X4', 'TAKES THE POST', W(16, 'X4'), t1, 'gold'), ('X3', 'SINKS INTO THE GAP', W(16, 'X3'), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='CORNER ROTATION  ·  SLOW MOTION')
    t0 = cut['c4c']
    cut['c4w'] = c(18)
    t1 = cut['c4w']
    add('04-ctrl', t0, 'c4-good', RM(t0, t1, fit(t0, t1, m4['p_corner_c'] - 0.5, m4['p_back'] + 0.2)), [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95))],
        markers(t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), ftext('BASELINE', 5.0, 0.55, W(17, 'baseline'), t1, 0.45)],
        pins([('X5', 'SHORT STEPS', W(17, 'short') - 0.1, W(17, 'high') - 0.1, 'gold'), ('X5', 'HIGH HANDS', W(17, 'high') - 0.1, W(17, 'baseline') - 0.1, 'gold'),
              ('X5', 'BASELINE TAKEN AWAY', W(17, 'baseline') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='CONTROLLED CLOSEOUT')
    t0 = cut['c4w']
    cut['c4l'] = c(19)
    t1 = cut['c4l']
    mw = M['c4-wild']
    add('04-wild', t0, 'c4-wild', RM(t0, t1, fit(t0, t1, mw['p_corner'] - 0.2, mw['layup_in'] + 0.3)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [ring('X5', W(18, 'X5') - 0.1, t1, RED, 0.9)] + passes('c4-wild', 0, 99, t0, t1),
        pins([('X5', 'FLIES BY', W(18, 'X5'), t1, 'red')]))
    item('badge', t0 + 0.05, t1, text='UNCONTROLLED', tone='red')
    item('caption', W(18, 'baseline'), t1 + 0.1, text='THE BASELINE OPENS', tone='red')
    t0 = cut['c4l']
    cut['c4t'] = c(20)
    t1 = cut['c4t']
    ml = M['c4-late']
    add('04-late', t0, 'c4-late', RM(t0, t1, fit(t0, t1, ml['p_corner'] - 0.2, ml['shot_in'] + 0.3)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [ring('X5', W(19, 'X5') - 0.1, t1, RED, 0.9)] + passes('c4-late', 0, 99, t0, t1),
        pins([('X5', 'WAITS', W(19, 'X5'), t1, 'red')]))
    item('badge', t0 + 0.05, t1, text='DELAYED ROTATION', tone='red')
    item('caption', W(19, 'shooter'), t1 + 0.1, text='A CLEAN LOOK', tone='red')
    t0 = cut['c4t']
    cut['ch5'] = chc(21)
    t1 = cut['ch5']
    still('04-trade', t0, t1, 'c4-good', m4['closeout'] + 0.9, CAM_PANEL,
          [ring('X5', W(20, 'one') - 0.1, t1, GOLD, 1.0), protect(W(20, 'fewer') - 0.2, t1, ('X4',))])
    item('point', t0 + 0.1, t1 + 0.3, heading='The trade-off', items=[
        {'text': 'One low in the corner', 'at': r3(W(20, 'one') - 0.1)}, {'text': 'One fewer body at the rim', 'at': r3(W(20, 'fewer') - 0.3), 'tone': 'white'}])

    # ==================================================================================== CH5 BASELINE & SHORT CORNER
    t0 = cut['ch5']
    chapter(5, t0)
    mb = M['c5-base']
    cut['c5c'] = c(22)
    t1 = cut['c5c']
    still('05-behind', t0, t1, 'c5-base', 0.0, CAM_PANEL, [band(['X2', 'X1', 'X3'], S(21), W(21, 'Baseline') - 0.1, WHITE, 0.18),
                                                          space(0.0, 2.7, W(21, 'gap'), t1, 0.85, None, 0, RED)])
    item('point', W(21, 'Baseline') - 0.2, t1 + 0.3, heading='Behind the top line', items=[
        {'text': 'Baseline cuts', 'at': r3(W(21, 'Baseline') - 0.1)}, {'text': 'Short corners', 'at': r3(W(21, 'short') - 0.1)},
        {'text': 'Seals', 'at': r3(W(21, 'seals') - 0.1)}, {'text': 'The gap between the lows', 'at': r3(W(21, 'gap') - 0.1), 'tone': 'white'}])
    item('caption', S(21), W(21, 'Baseline') - 0.1, text='OFFENSES ATTACK BEHIND THE TOP LINE')
    t0 = cut['c5c']
    cut['c5s'] = c(23)
    t1 = cut['c5s']
    add('05-cut', t0, 'c5-base', RM(t0, t1, fit(t0, t1, mb['cut'] - 0.2, mb['handoff'] + 0.9)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [route('X4', mb['cut'], mb['handoff'] + 0.9, t0 + 0.3, t1, WHITE, True)],
        pins([('X4', 'TAKES THE CUTTER', W(22, 'near'), W(22, 'passes') - 0.1, 'gold'), ('X4', '"CUTTER!" · PASSES IT ON', W(22, 'passes') - 0.1, t1, 'gold'),
              ('X5', 'PICKS IT UP', W(22, 'call') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='BASELINE CUT')
    t0 = cut['c5s']
    cut['c5x'] = c(24)
    t1 = cut['c5x']
    add('05-sc', t0, 'c5-base', RM(t0, t1, [(t0, mb['handoff'] + 0.9)] + play_at(S(23) + 0.2, mb['p_sc'] - 0.3, mb['p_sc_c'] + 1.2, 0.55)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [prev(DEF, mb['p_sc'] - 0.05, mb['p_sc_c'] + 1.2, W(23, 'One'), t1)] + passes('c5-base', mb['p_sc'] - 0.1, mb['p_sc'] + 0.1, t0, t1),
        pins([('X5', 'PLAYS THE BALL', W(23, 'One'), t1, 'gold'), ('X4', 'FRONTS THE POST', W(23, 'other'), t1, 'gold'), ('X2', 'TO THE RIM', W(23, 'weakside'), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='SHORT CORNER  ·  SLOW MOTION')
    t0 = cut['c5x']
    cut['ch6'] = chc(25)
    t1 = cut['ch6']
    mc = M['c5-collapse']
    gi = W(24, 'If') - 0.5
    add('05-collapse', t0, 'c5-collapse', RM(t0, t1, [(t0, 0.0)] + play_at(gi, mc['drive'] - 0.3, mc['shot_in'] + 0.3, 0.9)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [protect(S(24), gi, ('X4', 'X5'))] + passes('c5-collapse', 0, 99, gi, t1)
        + [ring(x, W(24, 'sink') - 0.1, t1, RED, 0.9) for x in DEF])
    item('caption', S(24), W(24, 'If') - 0.1, text='PROTECT THE RIM · DO NOT COLLAPSE')
    item('caption', W(24, 'If'), t1 + 0.1, text='ALL FIVE SINK → OPEN SHOOTER', tone='red')

    # ======================================================================================= CH6 DEFENDING THE HIGH POST
    t0 = cut['ch6']
    chapter(6, t0)
    md = M['c6-deny']
    cut['c6i'] = c(26)
    t1 = cut['c6i']
    gd = W(25, 'Discourage') - 0.3
    add('06-deny', t0, 'c6-deny', RM(t0, t1, [(t0, 0.35)] + play_at(gd, 0.35, md['p_back_c'] + 0.6, 0.75)), [key(t0, CAM_CLOSE_L), key(t1, CAM_CLOSE_L)],
        markers(t0, t1) + [space(0.0, 5.2, S(25), gd - 0.1, 0.9), ftext('HIGH POST', 0.0, 5.2, S(25) + 0.15, gd - 0.1, 0.5)]
        + passes('c6-deny', 0, 99, gd, t1),
        pins([('X1', 'DROPS', W(25, 'drops') - 0.1, t1, 'gold'), ('X2', 'PINCHES', W(25, 'pinch') - 0.1, t1, 'gold')]))
    item('caption', S(25), gd - 0.1, text='THE SPACE BEHIND X1')
    item('badge', gd, t1, text='DISCOURAGE THE ENTRY')
    t0 = cut['c6i']
    cut['c6r'] = c(27)
    t1 = cut['c6r']
    mr6 = M['c6-rev']
    add('06-in', t0, 'c6-rev', RM(t0, t1, fit(t0, t1, mr6['p_hp'] - 0.3, mr6['catch'] + 1.1, rate=0.6)), [key(t0, CAM_CLOSE_L), key(t1, CAM_CLOSE_L)],
        markers(t0, t1) + [prev(DEF, mr6['p_hp'] - 0.05, mr6['catch'] + 1.1, W(26, 'X1') + 0.3, t1)] + passes('c6-rev', mr6['p_hp'] - 0.1, mr6['p_hp'] + 0.1, t0, t1),
        # V4 (owner 20 Dec, 3:10): X1 closes the passing line, then pressures from the RIM SIDE; the wings are ready to help
        seq([('X1', 'CLOSES THE LINE', t0 + 0.35, W(26, 'protects') - 0.1, 'gold'), ('X1', 'PRESSURES', W(26, 'protects') - 0.1, t1, 'gold')], hold=0.0)
        + pins([('X2', 'READY TO HELP', W(26, 'wings') - 0.1, t1, 'gold'), ('X3', 'READY TO HELP', W(26, 'wings'), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='HIGH POST CATCH  ·  SLOW MOTION')
    item('caption', W(26, 'If'), t1 + 0.1, text='X1 BETWEEN THE BALL AND THE RIM', sub='the wings are ready to help')
    # four reads (line 27)
    READS = [('shot', 'catch', 0.2, 'shot', 0.8, 'SHOT → CONTEST', 'X1', 'CONTEST'), ('base', 'p_base', -0.2, 'p_base_c', 0.7, 'BASELINE PASS → CLOSE OUT', 'X5', 'CLOSES OUT'),
             ('drive', 'drive', -0.2, 'p_out_c', 0.75, 'DRIVE → THE WING HELPS · X-OUT', 'X3', 'HELPS'), ('rev', 'p_rev', -0.2, 'p_rev_c', 0.7, 'REVERSAL → CLOSE OUT', 'X2', 'CLOSES OUT')]
    starts = [cut['c6r'], r3(W(27, 'Baseline') - 0.2), r3(W(27, 'Drive') - 0.2), r3(W(27, 'Reversal') - 0.2)]
    cut['c6a'] = c(28)
    ends = starts[1:] + [cut['c6a']]
    for (kind, a0, d0, a1, d1, lab, who, pl_), ta_, tb_ in zip(READS, starts, ends):
        mk = M['c6-' + kind]
        add('06-read-' + kind, ta_, 'c6-' + kind, RM(ta_, tb_, fit(ta_, tb_, mk[a0] + d0, mk[a1] + d1, lead=0.1)), [key(ta_, CAM_CLOSE_L), key(tb_, CAM_CLOSE_L)],
            markers(ta_, tb_) + [ring(who, ta_ + 0.3, tb_, GOLD, 1.0, True)] + passes('c6-' + kind, mk[a0] + d0 - 0.1, 99, ta_, tb_)
            + ([ring('X1', W(27, 'Ex-out') - 0.15, tb_, WHITE, 1.0, True)] if kind == 'drive' else []),
            pins([(who, pl_, ta_ + 0.5, tb_, 'gold')] + ([('X1', 'X-OUT', W(27, 'Ex-out') - 0.15, tb_, 'gold')] if kind == 'drive' else [])))
        item('badge', ta_ + 0.05, tb_, text=lab)
    t0 = cut['c6a']
    cut['ch7'] = chc(29)
    t1 = cut['ch7']
    ms6 = M['c6-step']
    add('06-step', t0, 'c6-step', RM(t0, t1, fit(t0, t1, ms6['p_hp'] - 0.3, ms6['step'] + 1.6, rate=0.6)), [key(t0, CAM_CLOSE_L), key(t1, CAM_CLOSE_L)],
        markers(t0, t1) + [prev(DEF, ms6['p_hp'] - 0.05, ms6['step'] + 1.6, t0 + 1.2, t1), protect(W(28, 'rim') - 0.2, t1, ('X2', 'X5'))]
        + passes('c6-step', ms6['p_hp'] - 0.1, ms6['p_hp'] + 0.1, t0, t1),
        pins([('X4', 'A LOW STEPS UP', W(28, 'low') - 0.1, t1, 'gold'), ('X2', 'COVERS THE RIM', W(28, 'rim') - 0.2, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='VARIATION', tone='white')
    item('caption', W(28, 'Fine'), t1 + 0.1, text='NOT ONE ONLY-CORRECT ROTATION')   # SYS-7: sub-line spoken, no time to read it

    # ========================================================================================= CH7 DEFENDING OVERLOADS
    t0 = cut['ch7']
    chapter(7, t0)
    m7g, m7b = M['c7-good'], M['c7-bad']
    cut['c7g'] = c(30)
    t1 = cut['c7g']
    still('07-setup', t0, t1, 'c7-good', 0.3, CAM_CLOSE, [band(['O2', 'O4', 'O5'], W(29, 'Wing'), t1, RED, 0.16),
                                                         ring('O2', W(29, 'Wing'), t1, RED, 0.9), ring('O4', W(29, 'corner'), t1, RED, 0.9), ring('O5', W(29, 'short'), t1, RED, 0.9)])
    item('caption', W(29, 'Wing'), t1 + 0.1, text='WING · CORNER · SHORT CORNER', sub='three threats on one side', tone='red')
    t0 = cut['c7g']
    cut['c7b'] = c(31)
    t1 = cut['c7b']
    add('07-good', t0, 'c7-good', RM(t0, t1, fit(t0, t1, m7g['p_corner'] - 0.3, m7g['front'] + 1.2, rate=0.5)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [prev(DEF, m7g['p_corner'] - 0.05, m7g['front'] + 1.2, t0 + 1.0, t1)] + passes('c7-good', 0, m7g['p_corner'] + 0.1, t0, t1),
        seq([('X3', 'WING', W(30, 'X3'), t1, 'gold'), ('X5', 'CORNER', W(30, 'X5'), t1, 'gold'), ('X4', 'FRONTS THE SHORT CORNER', W(30, 'X4'), t1, 'gold'),
              ('X2', 'WEAK SIDE SINKS', W(30, 'weak'), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='GOOD CONTAINMENT')
    t0 = cut['c7b']
    cut['c7l'] = c(32)
    t1 = cut['c7l']
    add('07-bad', t0, 'c7-bad', RM(t0, t1, fit(t0, t1, m7b['p_corner'] - 0.2, m7b['layup_in'] + 0.3)), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [ring('X4', S(31) + 0.3, t1, RED, 0.9)] + passes('c7-bad', 0, 99, t0, t1),
        pins([('X4', 'STAYS WEAK SIDE', W(31, 'X4'), t1, 'red')]))
    item('badge', t0 + 0.05, t1, text='WRONG ROTATION', tone='red')
    item('caption', W(31, 'One'), t1 + 0.1, text='ONE PASS · LAYUP', tone='red')
    t0 = cut['c7l']
    cut['ch8'] = chc(33)
    t1 = cut['ch8']
    still('07-limits', t0, t1, 'c7-good', m7g['p_back_c'] + 0.6, CAM_PANEL, [ring('O3', W(32, 'weak') - 0.1, t1, RED, 0.9)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Limitations', items=[
        {'text': 'No zone takes everything', 'at': r3(S(32))}, {'text': 'The weak side is thin', 'at': r3(W(32, 'weak') - 0.1), 'tone': 'white'},
        {'text': 'Make the skip late', 'at': r3(W(32, 'make') - 0.1)}])

    # ================================================================================ CH8 BALL REVERSAL & WEAK SIDE
    t0 = cut['ch8']
    chapter(8, t0)
    mf, msl = M['c8-fast'], M['c8-slow']
    cut['c8s'] = c(34)
    t1 = cut['c8s']
    add('08-test', t0, 'c8-fast', RM(t0, t1, fit(t0, t1, 0.0, mf['p_rev2_c'] + 0.5, rate=1.0, lead=0.6)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + passes('c8-fast', 0, 99, t0, t1))
    item('caption', S(33), t1 + 0.1, text='QUICK BALL MOVEMENT', sub='the biggest test')
    t0 = cut['c8s']
    cut['c8f'] = c(35)
    t1 = cut['c8f']
    add('08-slow', t0, 'c8-slow', RM(t0, t1, fit(t0, t1, msl['p_rev1'] - 0.2, msl['shot_in'] + 0.2)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [ring('X2', W(34, 'wait') - 0.1, t1, RED, 0.9)] + passes('c8-slow', 0, 99, t0, t1),
        pins([('X2', 'WAITS FOR THE CATCH', W(34, 'wait'), t1, 'red')]))
    item('badge', t0 + 0.05, t1, text='REACTIVE', tone='red')
    item('caption', W(34, 'Open'), t1 + 0.1, text='OPEN SHOT', tone='red')
    t0 = cut['c8f']
    cut['c8b'] = c(36)
    t1 = cut['c8b']
    add('08-fast', t0, 'c8-fast', RM(t0, t1, fit(t0, t1, mf['p_rev1'] - 0.2, mf['arrive'] + 0.6)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [prev(DEF, mf['p_rev2'] - 0.05, mf['arrive'] + 0.6, W(35, 'arrive') - 0.3, t1)] + passes('c8-fast', 0, 99, t0, t1),
        pins([('X2', 'LEAVES ON THE PASS', W(35, 'move'), W(35, 'arrive') - 0.1, 'gold'), ('X2', 'ARRIVES WITH THE CATCH', W(35, 'arrive') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='ANTICIPATING')
    t0 = cut['c8b']
    cut['ch9'] = chc(37)
    t1 = cut['ch9']
    still('08-balance', t0, t1, 'c8-fast', mf['arrive'] + 0.8, CAM_PANEL,
          [ring('X2', W(36, 'ball') - 0.1, t1, GOLD, 1.0, True), protect(W(36, 'rim') - 0.1, t1, ('X5',)), links(W(36, 'rest') - 0.1, t1, hull=True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Balance', items=[
        {'text': 'One on the ball', 'at': r3(W(36, 'One') - 0.1)}, {'text': 'One at the rim', 'at': r3(W(36, 'one', 1) - 0.1)},
        {'text': 'The rest in the lanes', 'at': r3(W(36, 'rest') - 0.1)}])

    # ===================================================================================== CH9 DEFENSIVE REBOUNDING
    t0 = cut['ch9']
    chapter(9, t0)
    mr = M['c9-reb']
    cut['c9b'] = c(38)
    t1 = cut['c9b']
    still('09-two', t0, t1, 'c9-reb', 0.0, CAM_CLOSE, [protect(S(37), t1, ('X4', 'X2'))])
    item('caption', S(37), t1 + 0.1, text='ONLY TWO START NEAR THE RIM', sub='rebounding takes work')
    t0 = cut['c9b']
    cut['c9c'] = c(39)
    t1 = cut['c9c']
    gs9 = W(38, 'shot') - 0.4
    ps9 = max(0.0, mr['shot'] - 0.4 - max(0.0, gs9 - t0 - 0.1))
    pts = [(t0, ps9)] + play_at(max(gs9, t0 + 0.1), mr['shot'] - 0.4, mr['rim'] + 0.15, 0.45)
    add('09-box', t0, 'c9-reb', RM(t0, t1, pts), [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95))],
        markers(t0, t1) + [cov('X2', 'O3', W(38, 'closest'), t1, GOLD), cov('X4', 'O5', W(38, 'closest') + 0.15, t1, GOLD), cov('X3', 'O2', W(38, 'closest') + 0.3, t1, GOLD),
                           ring('X1', W(38, 'top'), t1, WHITE, 0.95)],
        pins([('X4', 'FIND · CONTACT · BOX OUT', W(38, 'closest'), t1, 'gold'), ('X1', 'LONG REBOUND', W(38, 'top'), t1, 'gold')]))
    item('badge', gs9, t1, text='SLOW MOTION')
    t0 = cut['c9c']
    cut['c9o'] = c(40)
    t1 = cut['c9o']
    # (13 Dec, audit C-012-3) 3 % wider: the ball's shot arc no longer touches the top edge
    add('09-crash', t0, 'c9-reb', RM(t0, t1, fit(t0, t1, mr['shot'] - 0.1, mr['reb'] + 0.4, rate=0.55)), [key(t0, CAM_CLOSE_SHOT), key(t1, CAM_CLOSE_SHOT)],
        markers(t0, t1) + [ring('X5', S(39) + 0.2, W(39, 'weakside') - 0.1, WHITE, 0.95), ring('X2', W(39, 'weakside') - 0.1, t1, GOLD, 1.0, True)],
        pins([('X5', 'IN THE CORNER', S(39) + 0.3, W(39, 'weakside') - 0.1, 'gold'), ('X2', 'CRASHES THE GLASS', W(39, 'crashes') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='SLOW MOTION')
    t0 = cut['c9o']
    cut['ch10'] = chc(41)
    t1 = cut['ch10']
    # (13 Dec 2026, audit E2AL-012-V-OUTLET-OFFSCREEN, same pattern as E2AL-002 C-002-3) the outlet is released on the
    # word 'outlet' (was ~1.5 s before it) and the camera eases out from that word toward half court (0.9 s inOut), so the
    # pass, the receiver X1 and his first dribbles stay in frame; the pins sit above the heads, clear of the legend
    to_ = W(40, 'outlet') - 0.15                                   # release on the word
    p0o = mr['reb'] - 0.63                                         # X2 lands with the rebound (overlaps the crash shot)
    pts_o = [(t0, p0o), (t0 + 0.3, p0o), (to_, mr['p_outlet'])] + play_at(to_, mr['p_outlet'], mr['end'], 1.0)[1:]
    pts_o = [(g, min(p, mr['p_outlet'] + (t1 - 0.15 - to_))) for g, p in pts_o if g <= t1 - 0.1] + [(t1 - 0.15, mr['p_outlet'] + (t1 - 0.15 - to_))]
    add('09-outlet', t0, 'c9-reb', RM(t0, t1, pts_o), [key(t0, CAM_MAIN), key(to_, CAM_MAIN), key(to_ + 0.9, CAM_OUTLET)],
        markers(t0, t1) + passes('c9-reb', mr['reb'], 99, t0, t1),
        pins([('X2', 'SECURE IT', W(40, 'Secure') - 0.1, W(40, 'outlet') - 0.1, 'gold'), ('X1', 'OUTLET · RUN', W(40, 'outlet') - 0.1, t1, 'gold')]))
    item('caption', S(40), W(40, 'Secure') - 0.1, text='POSSESSION ENDS WITH OUR BALL')   # SYS-7: shorter (was 8 words in 2.35 s)
    item('caption', W(40, 'Secure'), t1 + 0.1, text='SECURE · OUTLET · RUN')

    # ============================================================================================= CH10 3-2 vs 2-3
    t0 = cut['ch10']
    chapter(10, t0)
    m10 = M['c10-32']
    cut['c10c'] = c(42)
    t1 = cut['c10c']
    still('10-same', t0, t1, 'c10-32', 0.0)
    item('diagram', S(41) - 0.2, t1 + 0.3, heading='SAME OFFENSE · TWO ZONES', panels=[
        {'play': 'c10-32', 't0': 0.0, 't1': m10['p_corner_c'] + 1.0, 'label': 'THE 3-2', 'sub': 'pressures the perimeter', 'tone': 'gold', 'ring': ['X2', 'X1', 'X3'], 'trail': 1.4},
        {'play': 'c10-23', 't0': 0.0, 't1': m10['p_corner_c'] + 1.0, 'label': 'THE 2-3', 'sub': 'protects the paint & the boards', 'tone': 'white', 'ring': ['X3', 'X4', 'X5'], 'trail': 1.4}])
    t0 = cut['c10c']
    cut['c10t'] = c(43)
    t1 = cut['c10t']
    add('10-corner', t0, 'c10-32', RM(t0, t1, fit(t0, t1, m10['p_corner'] - 0.3, m10['p_corner_c'] + 1.4, rate=0.55)), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [prev(DEF, m10['p_corner'] - 0.05, m10['p_corner_c'] + 1.4, W(42, 'But') - 0.2, t1), ring('X5', S(42) + 0.4, t1, WHITE, 0.95),
                           ring('X2', W(42, 'wing') - 0.1, t1, GOLD, 1.0, True)] + passes('c10-32', 0, 99, t0, t1),
        pins([('X5', 'A LOW TAKES THE CORNER', S(42) + 0.5, W(42, 'But') - 0.1, 'gold'), ('X2', 'ALL THE WAY TO THE RIM', W(42, 'drop') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='THE 3-2  ·  SLOW MOTION')
    t0 = cut['c10t']
    cut['ch11'] = chc(46)
    t1 = cut['ch11']
    tn = r3(W(45, 'Neither') - 0.15)
    still('10-table', t0, t1, 'c10-32', 0.0, CAM_MAIN, [coverage(tn, t1, dim=0.5)])
    item('table', t0 + 0.05, tn + 0.3, heading='THE 3-2 VERSUS THE 2-3', cols=[{'text': 'THE 3-2', 'at': r3(t0 + 0.1)}, {'text': 'THE 2-3', 'at': r3(t0 + 0.2)}],
         rows=[{'label': 'High post', 'at': r3(W(43, 'high') - 0.1), 'cells': ['Covered better (X1)', 'Gap in the middle']},
               {'label': 'Rotations', 'at': r3(W(43, 'rotation') - 0.1), 'cells': ['More, and longer', 'Fewer, shorter']},
               {'label': 'Defensive glass', 'at': r3(W(43, 'glass') - 0.1), 'cells': ['Gives it up', 'Stronger']},
               {'label': 'Use the 3-2', 'at': r3(W(44, 'Use') - 0.1), 'cells': ['Shooters · pressure the wings · hard rotators · change the rhythm', '']},
               {'label': 'Use the 2-3', 'at': r3(W(45, 'Use') - 0.1), 'cells': ['', 'Size · when rebounding decides the game']}], hi=[0])
    item('caption', tn, t1 + 0.1, text='NEITHER IS BETTER')   # 13 Dec S-READ: the unspoken sub (7 words in 1.5 s) removed

    # ========================================================================================= CH11 COMMON MISTAKES
    t0 = cut['ch11']
    chapter(11, t0, W(46, 'Standing') - 0.1)
    # (line, word index ending the WRONG sentence, bad play, bad from, bad to, good play, good from, good to, bad label, good label, red ring, gold ring)
    G = lambda k, a: M[k][a]
    MIS = [
        (46, 2, 'm-static', G('m-static', 'p_wing') - 0.2, G('m-static', 'shot_in'), 'rot', m['p_wing'] - 0.3, m['p_corner_c'] + 0.6, 'STANDING STILL', 'MOVE ON THE PASS', None, None),
        (47, 2, 'c4-late', G('c4-late', 'p_corner') - 0.2, G('c4-late', 'shot_in'), 'c4-good', m4['p_corner'] - 0.2, m4['closeout'] + 1.0, 'AN EMPTY CORNER', 'THE LOW DEFENDER TAKES IT', 'X5', 'X5'),
        (48, 3, 'm-base', G('m-base', 'drive') - 0.3, G('m-base', 'layup_in'), 'c4-good', m4['p_corner_c'] - 0.3, m4['p_back'], 'A FREE BASELINE DRIVE', 'TAKE THE BASELINE AWAY', None, 'X5'),
        (49, 4, 'm-double', G('m-double', 'p_dive') - 1.2, G('m-double', 'layup_in'), 'c5-base', mb['cut'] - 0.1, mb['handoff'] + 1.0, 'BOTH LOWS ON ONE PLAYER', 'ONE GOES · ONE STAYS', None, 'X4'),
        (50, 2, 'm-post', G('m-post', 'seal') - 0.6, G('m-post', 'layup_in'), 'c7-good', m7g['p_corner'] - 0.2, m7g['front'] + 0.8, 'LOSING THE POST', 'SEE BALL AND PLAYER', 'X5', 'X4'),
        (51, 3, 'm-hp', G('m-hp', 'p_hp') - 0.6, G('m-hp', 'shot_in'), 'c6-deny', md['flash'] - 0.2, md['drop'] + 1.0, 'AN OPEN HIGH POST', 'X1 DROPS', 'X1', 'X1'),
        (52, 1, 'c8-slow', msl['p_rev2'] - 0.3, msl['shot_in'], 'c8-fast', mf['p_rev2'] - 0.3, mf['arrive'] + 0.6, 'SLOW HELP', 'LEAVE ON THE PASS', 'X2', 'X2'),
        (53, 2, 'm-over', G('m-over', 'over') - 0.5, G('m-over', 'layup_in'), 'rot', m['p_wing'] - 0.3, m['p_wing_c'] + 1.0, 'OVERPLAYING THE PERIMETER', 'KEEP THE RIM COVERED', 'X5', 'X4'),
        (54, 1, 'c4-wild', mw['p_corner'] - 0.2, mw['layup_in'], 'c4-good', m4['p_corner'] - 0.2, m4['closeout'] + 1.0, 'WILD CLOSEOUTS', 'SHORT STEPS', 'X5', 'X5'),
        (55, 0, 'c7-bad', m7b['p_corner'] - 0.2, m7b['layup_in'], 'c7-good', m7g['p_corner'] - 0.2, m7g['front'] + 1.0, 'SILENCE', 'CALL EVERY ROTATION', 'X4', 'X4'),
        (56, 1, 'c9-nobox', G('c9-nobox', 'shot') - 0.2, G('c9-nobox', 'reb') + 0.6, 'c9-reb', mr['shot'] - 0.2, mr['reb'] + 0.4, 'NO BOX-OUT', 'FIND A BODY', 'O3', 'X2'),
    ]
    cut['m1'] = r3(W(46, 'Standing') - 0.15)
    for i, (k, wi, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(L[k][wi]['end'] + 0.85)
        b = c(k + 1) if k < 56 else chc(57)
        cut[f'm{i + 2}' if k < 56 else 'ch12'] = b
        cm = CAM_MAIN if pb in ('m-static', 'rot', 'c8-slow', 'm-over') else CAM_CLOSE
        add(f'11-m{i + 1:02d}-bad', a, pb, RM(a, split, fit(a, split, b0, b1, lead=0.1)), [key(a, cm), key(split, cm)],
            markers(a, split) + passes(pb, b0 - 0.1, 99, a, split) + ([ring(rb, a + 0.4, split, RED, 0.9)] if rb else []))
        cmg = CAM_MAIN if pg in ('m-static', 'rot', 'c8-fast') else CAM_CLOSE
        if pg == 'c9-reb':
            cmg = CAM_CLOSE_SHOT                             # 13 Dec C-012-3: the shot arc clears the top edge
        add(f'11-m{i + 1:02d}-good', split, pg, RM(split, b, fit(split, b, g0, g1, lead=0.1)), [key(split, cmg), key(b, cmg)],
            markers(split, b) + passes(pg, g0 - 0.1, 99, split, b) + ([ring(rg, split + 0.3, b, GOLD, 1.0, True)] if rg else [])
            + ([prev(DEF, g0 + 0.25, g1, split + 0.9, b)] if pg == 'rot' else []))
        item('verdict', a + 0.05, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', a + 0.35, split, text=lb, tone='red')
        item('verdict', split + 0.05, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', split + 0.35, b, text=lg)

    # ================================================================================ CH12 COMPLETE GAME SITUATIONS
    t0 = cut['ch12']
    chapter(12, t0, WE(57, 'possessions') + 0.3)
    mg2, mg3b, mg3g = M['g2'], M['g3-bad'], M['g3-good']

    def live(sid, play, t0_, t1_, label, lead=0.3):
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, 0.0, PL[play]['duration'], rate=1.0, lead=lead)), [key(t0_, CAM_MAIN), key(t1_, CAM_MAIN)],
            markers(t0_, t1_) + passes(play, 0, 99, t0_, t1_))
        item('badge', t0_ + 0.4, t1_, text=label + '  ·  GAME SPEED')

    def replay(sid, play, t0_, t1_, p0, p1, label, ov=(), pn=(), cm=None):
        cm = cm or CAM_CLOSE
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1)), [key(t0_, cm), key(t1_, cm)],
            markers(t0_, t1_) + [prev(DEF, p0 + 0.3, p1, t0_ + 1.2, t1_)] + passes(play, p0 - 0.1, 99, t0_, t1_) + list(ov), list(pn))
        item('badge', t0_ + 0.05, t1_, text=label + '  ·  REPLAY')

    cut['g1'] = r3(WE(57, 'possessions') + 0.2)
    cut['g1r'] = r3(W(57, 'First') - 0.3)
    live('12-g1-live', 'g1', cut['g1'], cut['g1r'], 'POSSESSION 1')
    cut['g2'] = r3(Ee(57) + 0.5)
    replay('12-g1-replay', 'g1', cut['g1r'], cut['g2'], mg1['p_skip'] - 0.3, mg1['shot'] + 0.7, 'POSSESSION 1', cm=CAM_MAIN,
           pn=pins([('X3', 'CONTROLLED CLOSEOUT', W(57, 'Controlled') - 0.1, cut['g2'], 'gold')]))
    item('caption', W(57, 'First'), cut['g2'] + 0.1, text='QUICK PASSING', sub='controlled closeouts take the shot away')
    cut['g2r'] = c(58)
    live('12-g2-live', 'g2', cut['g2'], cut['g2r'], 'POSSESSION 2')
    cut['g3'] = r3(Ee(58) + 0.5)
    replay('12-g2-replay', 'g2', cut['g2r'], cut['g3'], mg2['p_corner'] - 0.3, mg2['shot'] + 0.7, 'POSSESSION 2',
           # V4 (owner 20 Dec, 6:55): X4 out to the short corner, X3 protects the rim, X5 stays with the corner
           # (labels of X4 and X5 sit side by side on screen: X4's is shown first, then X5's replaces it)
           pn=pins([('X4', 'OUT TO THE SHORT CORNER', W(58, 'corner', 1) - 0.1, W(58, 'arrives'), 'gold'), ('X3', 'PROTECTS THE RIM', W(58, 'rotation'), cut['g3'], 'gold'),
                    ('X5', 'STAYS IN THE CORNER', W(58, 'arrives'), cut['g3'], 'gold')]))
    item('caption', S(58), cut['g3'] + 0.1, text='CORNER & SHORT CORNER', sub='the rotation arrives, the shot is contested')
    cut['g3r'] = c(59)
    live('12-g3-live', 'g3-bad', cut['g3'], cut['g3r'], 'POSSESSION 3')
    cut['g3g'] = r3(WE(59, 'scores') + 0.5)
    replay('12-g3-replay', 'g3-bad', cut['g3r'], cut['g3g'], mg3b['p_corner'] - 0.3, mg3b['layup_in'] + 0.2, 'POSSESSION 3',
           ov=[ring('X4', W(59, 'X4'), cut['g3g'], RED, 0.9)], pn=pins([('X4', 'LATE', W(59, 'X4'), cut['g3g'], 'red')]))
    item('caption', S(59), cut['g3g'] + 0.1, text='OVERLOAD · X4 IS LATE', sub='the short corner scores', tone='red')
    cut['g3c'] = r3(W(59, 'Corrected') - 0.3)
    live('12-g3-good-live', 'g3-good', cut['g3g'], cut['g3c'], 'CORRECTED')
    cut['summary'] = chc(60)
    replay('12-g3-good-replay', 'g3-good', cut['g3c'], cut['summary'], mg3g['p_corner'] - 0.3, mg3g['front'] + 1.0, 'CORRECTED',
           ov=[ring('X4', W(59, 'X4', 1) - 0.1, cut['summary'], GOLD, 1.0, True)], pn=pins([('X4', 'CROSSES ON THE PASS', W(59, 'X4', 1), cut['summary'], 'gold')]))

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    # V4 (owner 20 Dec, 7:42): standard outro voice (learn/tools/outro_standard.py) starts 30 ms after the end card cut
    cut['outro'] = r3(S(61) - 0.02)
    t1 = cut['outro']
    p0s = m['p_wing'] - 0.4
    add('13-summary', t0, 'rot', RM(t0, t1, [(t0, p0s)] + play_at(t0 + 0.3, p0s, min(pend('rot'), p0s + (t1 - t0 - 0.3) * 0.5), 0.5)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links(t0, t1, hull=True), coverage(t0, t1, dim=0.5)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='THE 3-2 ZONE DEFENSE', items=[
        {'text': 'PRESSURE THE PERIMETER', 'at': r3(W(60, 'Pressure') - 0.1)}, {'text': 'PROTECT THE BASKET', 'at': r3(W(60, 'Protect') - 0.1)},
        {'text': 'COMMUNICATE CONSTANTLY', 'at': r3(W(60, 'Communicate') - 0.1)}, {'text': 'COVER THE CORNERS COLLECTIVELY', 'at': r3(W(60, 'Cover') - 0.1)},
        {'text': 'ANTICIPATE BALL MOVEMENT', 'at': r3(W(60, 'Anticipate') - 0.1)}, {'text': 'ROTATE WITH DISCIPLINE', 'at': r3(W(60, 'Rotate') - 0.1)},
        {'text': 'FINISH WITH A REBOUND', 'at': r3(W(60, 'Finish') - 0.1)}])
    add('14-end', t1, 'rot', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, 13)] + [cut['summary']]
    for n in range(1, 13):
        item('tag', S(FIRST[n]) + 0.1, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', cut['ch1'] + 0.3, cut['summary'])
    item('bug', W(0, 'Pressure') + 0.4, cut['outro'])
    item('progress', W(0, 'Pressure'), cut['outro'], marks=[r3(x) for x in chs[1:12]], end=r3(cut['outro']))
    learn = [x for x in learn if x]
    shots.sort(key=lambda s: s['at'])
    for a_, b_ in zip(shots, shots[1:]):
        assert b_['at'] > a_['at'], ('shot order', a_['id'], b_['id'])

    ep = {'id': 'e2al-012-3-2-zone-defense', 'title': 'E2A LEARN 012 - The 3-2 Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 13)] \
        + [{'n': 13, 'title': 'Summary', 'start': r3(cut['summary'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'CLOSE_L': CAM_CLOSE_L, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al012.fit.words.json'))
    ap.add_argument('--voice', default='e2al012/voice.wav')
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
