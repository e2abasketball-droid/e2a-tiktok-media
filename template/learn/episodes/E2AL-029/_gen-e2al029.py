#!/usr/bin/env python3
"""E2A LEARN 029 - Screening Against Zone Defense (E2AL-029). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps), same architecture as E2AL-001/008/013/014: Tactical3D (court, players, ball, 3D telestration) + the E2A Learn
graphic layer. Offensive perspective: a zone defender guards an AREA, so the screen goes on his PATH to his next area,
before the pass; pins name the defender who now has two jobs, flat floor screen markers show every legal screen,
red = mistakes, MISTAKE #N / CORRECT EXECUTION verdicts.

Audio-first: every cut, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-029/e2al029.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-029/plays.py -> tactical/plays/e2al29-*.json (validate.py, validate_zscreen.py, test-play.mts,
audits). The man-to-man comparison in chapter 2 reuses E2AL-004's drop coverage play (e2al4-drop-good), unchanged.

  python3 learn/episodes/E2AL-029/_gen-e2al029.py --voice e2al029/mix.final.wav --out /tmp/e2al29/props.json [--meta M.json]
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
PL = {k[len('e2al29-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
PL['man'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'e2al4-drop-good.json')))     # man-to-man reference (E2AL-004)
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Why screening works against zones', 'Screening defensive areas', 'Ball screens against a zone',
            'Screening the top defensive line', 'Screening the bottom defensive line', 'Baseline screening',
            'Screening for corner shooters', 'Screening defensive rotations', 'Combining screens with overloads',
            'Practical game situations', 'Common mistakes', 'Key takeaways']
NCH = len(CHAPTERS)


def pos(k, pid, t):
    """engine floor position of a player at play time t (linear between the track samples)"""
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


COURT = (-7.3, 7.3, -0.1, 10.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.08))           # key-point panel on the right
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))              # summary list on the left
CAM_CLOSE = cam((-3.0, 7.3, 0.0, 9.2), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))      # right side (wing, corner)
CAM_LOW = cam((-7.3, 7.3, -0.1, 6.0), pitch=38, safe=(0.04, 0.04, 0.13, 0.15))       # baseline (bottom line, 1-3-1 baseline)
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
LINKS = {'23': ([['X1', 'X2'], ['X3', 'X5', 'X4']], [['X1', 'X3'], ['X2', 'X4']]),
         '32': ([['X2', 'X1', 'X3'], ['X4', 'X5']], [['X2', 'X4'], ['X3', 'X5']]),
         '131': ([['X2', 'X3', 'X4']], [['X1', 'X3'], ['X3', 'X5']])}
links = lambda z, fr, to, hull=False: {'type': 'zoneLinks', 'chains': LINKS[z][0], 'links2': LINKS[z][1], 'color': WHITE,
                                       'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
RESP131_X5 = {'type': 'respMap', 'zones': [{'id': 'X5', 'rect': [0.0, 1.35, 13.6, 1.7], 'band': True, 'label': 'ONE DEFENDER · TWO CORNERS', 'labelAt': [0.0, 0.55], 'at': 0.2}]}


def scr(k, fr, to, n=0):
    """flat floor screen marker under the screener of play k's n-th screen, facing the defender he screens (at contact)"""
    s = PL[k]['learnMeta']['screens'][n]
    tc = s.get('contact') or s['t_set'] + 0.5
    a, b = pos(k, s['screener'], tc), pos(k, s['target'], tc)
    return {'type': 'screen', 'player': s['screener'], 'n': 1, 'flat': True, 'facing': r3(math.atan2(b[1] - a[1], b[0] - a[0])), 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None):
    """pass dashes for every pass of play k released in [t_lo, t_hi] (play time); fr/to = global visibility window"""
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, RED if e.get('intercept') else WHITE))
    return out


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS, LAG = [], [], {}, {}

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
        for i in range(1, len(out)):
            if out[i][1] <= out[i - 1][1]:
                out[i][1] = out[i - 1][1] + 0.0001
        # cut the remap at t1 (the shot ends there)
        res = []
        for i, (g, p) in enumerate(out):
            if g <= t1 + 1e-6:
                res.append([g, p])
            else:
                g0, p0 = res[-1]
                res.append([t1, p0 + (p - p0) * (t1 - g0) / (g - g0)])
                break
        return res

    def play_at(g, p0, p1, rate=1.0):
        return [(g, p0), (g + (p1 - p0) / rate, p1)]

    def fit(t0, t1, p0, p1, rate=None, lead=0.15, tail=0.15, sid=None):
        """play p0 -> p1 inside [t0 + lead, t1 - tail]. rate None: fill the window (never faster than real time; if the
        window is too short the START moves later in the play and the lag is reported). rate given: play at that rate."""
        avail = max(0.2, t1 - tail - (t0 + lead))
        if rate is None:
            if p1 - p0 > avail:
                LAG[sid or f'{t0:.1f}'] = r3(p1 - p0 - avail)
                p0 = p1 - avail
            rate = max(0.2, (p1 - p0) / avail)
            rate = min(1.0, rate)
        else:
            if p1 > p0 + avail * rate + 0.05:
                LAG[sid or f'{t0:.1f}'] = r3(p1 - (p0 + avail * rate))
            p1 = min(p1, p0 + avail * rate)
        return [(t0, p0)] + play_at(t0 + lead, p0, p1, rate)

    cut = {}
    pins = lambda specs: [pin(p, txt, a, b, tone, 26) for p, txt, a, b, tone in specs]

    def seq(specs, hold=0.9):
        out = []
        for i, (p, txt, a, b, tone) in enumerate(specs):
            if i + 1 < len(specs):
                b = min(b, specs[i + 1][2] + hold)
            out.append((p, txt, a, b, tone))
        return pins(out)
    c = lambda k, lead=0.25: r3(S(k) - lead)                  # cut inside a chapter: just before line k
    chc = lambda k: r3(Ee(k - 1) + 0.35)                      # chapter cut: in the pause before the chapter's first line
    FIRST = {1: 0, 2: 3, 3: 7, 4: 11, 5: 16, 6: 19, 7: 22, 8: 25, 9: 28, 10: 31, 11: 34, 12: 38, 13: 44}
    SUBS = {2: 'a zone defender guards an area', 3: 'screen the path, not the man', 4: 'the pass after the drive',
            5: 'screen the recovery', 6: 'screen inside, before the pass', 7: 'one defender, two corners',
            8: 'the pass arrives with the contact', 9: 'rotations can be screened too', 10: 'shift, screen, skip',
            11: 'it all happens in two seconds', 12: 'wrong, then right', 13: 'what to remember'}

    def chapter(n, t0, until=None):
        item('chapter', t0, until if until is not None else S(FIRST[n]) + 0.3, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), sub=SUBS[n])

    def still(sid, t0, t1, play, p, cm=None, ov=(), scr=(), drift=True):
        cm = cm or CAM_MAIN
        add(sid, t0, play, RM(t0, t1, [(t0, p)]), [key(t0, cm), key(t1, push(cm, 0.97) if drift else cm, 'linear')], markers(t0, t1) + list(ov), scr)

    def seg(sid, t0, t1, play, p0, p1, cm=None, ov=(), scr=(), rate=None, lead=0.15, g=None, cm1=None):
        """play p0 -> p1: from global g (default t0 + lead) at `rate`, or fitted to the window"""
        cm = cm or CAM_MAIN
        if g is not None:
            pts = [(t0, p0)] + play_at(g, p0, p1, rate or 1.0)
            avail = t1 - 0.1 - g
            if (p1 - p0) / (rate or 1.0) > avail + 0.05:
                LAG[sid] = r3((p1 - p0) / (rate or 1.0) - avail)
        else:
            pts = fit(t0, t1, p0, p1, rate=rate, lead=lead, sid=sid)
        add(sid, t0, play, RM(t0, t1, pts), [key(t0, cm), key(t1, cm1 or cm)], markers(t0, t1) + list(ov), scr)

    ma, mab, mb, mc, md = M['area'], M['areabad'], M['base131'], M['crowd'], M['delay32']
    mi, mib, ml, mmv, mo = M['inner23'], M['inner23b'], M['late'], M['moving'], M['ovl23']
    mp, ms, mt, mw, mm = M['pnr23'], M['stand'], M['top32'], M['wrong'], M['man']

    # ================================================================================================ CH1 INTRODUCTION
    t0 = 0.0
    cut['c1b'] = c(1)
    t1 = cut['c1b']
    hk = W(0, 'Most')
    add('01-intro', t0, 'area', RM(t0, t1, [(t0, 0.0)]), [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(hk - 0.4, t1) + [links('23', hk - 0.2, t1, hull=True)])
    item('intro', 0, hk - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['SCREENING AGAINST', 'ZONE DEFENSE'],
         sub='A coaching masterclass: ball screens, off-ball screens, baseline screens, rotations, overloads and skip passes.', code='E2AL-029')
    item('caption', hk, W(0, 'That') - 0.1, text='MOST TEAMS ONLY SCREEN MAN-TO-MAN')
    item('caption', W(0, 'That'), t1 + 0.1, text='THAT IS A MISTAKE', tone='red')
    t0 = t1
    cut['c1p'] = c(2)
    t1 = cut['c1p']
    g = W(1, 'holds') - 1.0
    seg('01-bend', t0, t1, 'area', ma['screen'] - 0.6, ma['x4_up'] + 0.4, CAM_MAIN,
        [links('23', t0, t1), scr('area', g, t1), ring('X4', W(1, 'forces'), t1, GOLD, 1.0, True)] + passes('area', 0, ma['p_wing'] + 0.1, t0, t1),
        pins([('O5', 'SCREEN', W(1, 'holds') - 0.6, W(1, 'forces') - 0.1, 'gold'), ('X2', 'HELD IN HIS AREA', W(1, 'holds'), t1, 'white'),
              ('X4', 'TWO JOBS', W(1, 'two'), t1, 'gold')]), g=g, rate=0.75)
    item('caption', S(1), W(1, 'holds') - 0.1, text='A GOOD SCREEN BENDS A ZONE')
    item('caption', W(1, 'forces'), t1 + 0.1, text='ONE DEFENDER · TWO JOBS')
    t0 = cut['c1p']
    cut['ch2'] = chc(3)
    t1 = cut['ch2']
    still('01-plan', t0, t1, 'ovl23', mo['p_corner_c'] + 0.3, CAM_PANEL, [links('23', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='In this lesson', items=[
        {'text': 'Ball screens', 'at': r3(S(2) - 0.1)}, {'text': 'Off-ball screens', 'at': r3(W(2, 'offball') - 0.1)},
        {'text': 'Baseline screens', 'at': r3(W(2, 'baseline') - 0.1)}, {'text': 'Overloads and skip passes', 'at': r3(W(2, 'overloads') - 0.1), 'tone': 'white'}])

    # ================================================================================ CH2 WHY SCREENING WORKS
    t0 = cut['ch2']
    chapter(2, t0)
    cut['c2z'] = c(4)
    t1 = cut['c2z']
    g = W(3, 'Screen') - 0.9
    seg('02-man', t0, t1, 'man', mm['screen'] - 1.0, mm['screen'] + 2.0, CAM_MAIN,
        [ring('X1', S(3), t1, WHITE, 0.95), route('X1', mm['screen'] - 0.2, mm['screen'] + 1.8, W(3, 'chases') - 0.4, t1, WHITE, True)],
        pins([('X1', 'FOLLOWS A PLAYER', W(3, 'follows') - 0.1, W(3, 'chases') - 0.1, 'white'), ('X1', 'CHASES HIS MAN', W(3, 'chases') - 0.1, t1, 'white')]),
        g=g, rate=0.8)
    item('badge', t0 + 0.3, t1, text='MAN-TO-MAN')
    t0 = cut['c2z']
    cut['c2p'] = c(5)
    t1 = cut['c2p']
    g = W(4, 'moves') - 0.3
    seg('02-zone', t0, t1, 'area', ma['p_wing'] - 0.5, ma['p_wing_c'] + 1.0, CAM_MAIN,
        [links('23', t0, t1), prev(['X1', 'X3', 'X5'], ma['p_wing'] - 0.05, ma['p_wing_c'] + 1.0, W(4, 'moves'), t1)] + passes('area', 0, ma['p_wing'] + 0.1, t0, t1),
        pins([('X1', 'GUARDS AN AREA', W(4, 'area') - 0.2, t1, 'gold'), ('X5', 'SAME SPOT · SAME TIME', W(4, 'same') - 0.1, t1, 'gold')]), g=g, rate=0.55)
    item('badge', t0 + 0.3, t1, text='ZONE')
    t0 = cut['c2p']
    cut['c2s'] = c(6)
    t1 = cut['c2s']
    still('02-predict', t0, t1, 'area', ma['p_wing'] - 0.2, CAM_MAIN,
          [links('23', t0, t1), route('X2', ma['p_wing'], ma['p_wing_c'] + 0.3, W(5, 'know'), t1, GOLD, True, decay=None),
           space(4.25, 7.05, W(5, 'know'), t1, 0.8, GOLD)],
          pins([('X2', 'PREDICTABLE', S(5), t1, 'gold')]))
    item('caption', W(5, 'know'), t1 + 0.1, text='WE KNOW WHERE HE IS GOING', sub='before he goes')
    t0 = cut['c2s']
    cut['ch3'] = chc(7)
    t1 = cut['ch3']
    still('02-rule', t0, t1, 'area', ma['screen'] + 0.2, CAM_MAIN, [links('23', t0, t1)])
    item('diagram', t0 + 0.05, t1 + 0.3, heading='SCREEN THE MAN  ·  SCREEN THE PATH', panels=[
        {'play': 'man', 't0': mm['screen'] - 0.6, 't1': mm['screen'] + 1.8, 'label': 'MAN-TO-MAN', 'sub': 'he chases his man', 'tone': 'white', 'ring': ['X1'], 'trail': 1.4},
        {'play': 'area', 't0': ma['p_wing'] - 0.2, 't1': ma['x4_up'] + 0.2, 'label': 'ZONE', 'sub': 'screen his path to the next area', 'tone': 'gold', 'ring': ['X2'], 'trail': 1.4}],
        note='SCREEN THE PATH', noteSub='not the man', noteAge=r3(W(6, 'screen', 1) - t0))

    # ============================================================================ CH3 SCREENING DEFENSIVE AREAS
    t0 = cut['ch3']
    chapter(3, t0)
    cut['c3s'] = c(8)
    t1 = cut['c3s']
    still('03-top', t0, t1, 'area', 0.3, CAM_CLOSE,
          [links('23', S(7), t1), dash('O1', 'O2', 0.3, 0.3, W(7, 'pass') - 0.1, t1), space(4.25, 7.05, W(7, 'close'), t1, 0.8, WHITE)],
          pins([('O1', 'BALL AT THE TOP', S(7), W(7, 'pass') - 0.1, 'white'), ('X2', 'HAS TO CLOSE OUT', W(7, 'top', 1) - 0.1, t1, 'gold')]))
    t0 = cut['c3s']
    cut['c3l'] = c(9)
    t1 = cut['c3l']
    g = S(8) + 0.1
    seg('03-screen', t0, t1, 'area', 0.4, ma['screen_hit'] + 0.25, CAM_CLOSE,
        [scr('area', ma['screen'] - 0.4 - 0.4 + g, t1), route('O5', 0.4, ma['screen'], g, t1, GOLD, True)] + passes('area', 0, ma['p_wing'] + 0.1, t0, t1),
        pins([('O5', 'INTO HIS PATH · BEFORE THE PASS', W(8, 'steps') - 0.1, W(8, 'Legal') - 0.1, 'gold'), ('O5', 'LEGAL · STILL · FEET SET', W(8, 'Legal') - 0.1, t1, 'gold')]),
        g=g, rate=0.5)
    item('badge', t0 + 0.05, t1, text='SLOW MOTION')
    t0 = cut['c3l']
    cut['c3c'] = c(10)
    t1 = cut['c3c']
    g = S(9) - 0.1
    seg('03-two', t0, t1, 'area', ma['screen_hit'] + 0.2, ma['p_corner'] + 0.05, CAM_CLOSE,
        [scr('area', t0, W(9, 'One')), ring('X4', S(9), t1, GOLD, 1.0, True), route('X4', ma['screen_hit'], ma['x4_up'], g, t1, WHITE, True),
         space(4.25, 7.05, W(9, 'wing', 1) - 0.1, t1, 0.75, WHITE), space(6.8, 1.2, W(9, 'corner'), t1, 0.75, GOLD)],
        pins([('X2', 'STILL BEHIND THE SCREEN', S(9), W(9, 'One') - 0.1, 'white'), ('X4', 'TWO AREAS', W(9, 'One'), t1, 'gold')]), g=g, rate=0.5)
    t0 = cut['c3c']
    cut['ch4'] = chc(11)
    t1 = cut['ch4']
    seg('03-corner', t0, t1, 'area', ma['p_corner'] - 0.3, ma['shot_in'] + 0.3, CAM_CLOSE,
        [space(6.8, 1.2, t0, S(10) + 1.0, 0.75, GOLD), ring('O4', W(10, 'Nobody') - 0.2, t1, GOLD, 1.0, True)] + passes('area', ma['p_corner'] - 0.1, 99, t0, t1),
        pins([('O4', 'NOBODY THERE', W(10, 'Nobody') - 0.1, t1, 'gold')]), g=t0 + 0.1, rate=1.0)

    # ============================================================================ CH4 BALL SCREENS AGAINST A ZONE
    t0 = cut['ch4']
    chapter(4, t0)
    cut['c4d'] = c(12)
    t1 = cut['c4d']
    g = S(11) + 0.2
    seg('04-screen', t0, t1, 'pnr23', 0.2, mp['screen_hit'] + 0.25, CAM_MAIN,
        [links('23', t0, t1), scr('pnr23', g + mp['screen'] - 0.6, t1), ring('X2', W(11, 'top') - 0.2, t1, WHITE, 0.95)],
        pins([('O5', 'BALL SCREEN', W(11, 'screen') - 0.1, t1, 'gold'), ('X2', 'TOP · BALL SIDE', W(11, 'top'), t1, 'white')]), g=g, rate=0.75)
    t0 = cut['c4d']
    cut['c4r'] = c(13)
    t1 = cut['c4r']
    g = S(12) + 0.1
    seg('04-gap', t0, t1, 'pnr23', mp['screen_hit'] + 0.2, mp['two_on_ball'] + 0.3, CAM_MAIN,
        [links('23', t0, t1), route('O1', mp['screen_hit'], mp['two_on_ball'], g, t1, GOLD, True), prev(['X1', 'X5'], mp['screen_hit'], mp['two_on_ball'] + 0.3, W(12, 'other'), t1)],
        pins([('O1', 'ATTACKS THE GAP', W(12, 'attacks') - 0.1, W(12, 'other') - 0.1, 'gold'), ('X1', 'TAKES HIM', W(12, 'take') - 0.2, t1, 'white'),
              ('X5', 'STEPS UP', W(12, 'middle') - 0.1, t1, 'white')]), g=g, rate=0.3)
    item('badge', t0 + 0.05, t1, text='SLOW MOTION')
    t0 = cut['c4r']
    cut['c4k'] = c(14)
    t1 = cut['c4k']
    g = S(13)
    seg('04-roll', t0, t1, 'pnr23', mp['two_on_ball'] + 0.15, mp['p_kick'] + 0.05, CAM_MAIN,
        [links('23', t0, t1), ring('X1', S(13), t1, RED, 0.9), ring('X5', S(13), t1, RED, 0.9), route('O5', mp['two_on_ball'], mp['p_kick'], W(13, 'rolls') - 0.3, t1, GOLD, True)],
        pins([('O1', 'TWO ON THE BALL', S(13), W(13, 'rolls') - 0.1, 'gold'), ('O5', 'ROLLS', W(13, 'rolls') - 0.1, t1, 'gold'), ('X4', 'SINKS', W(13, 'sinks') - 0.1, t1, 'white')]),
        g=g, rate=0.2)
    t0 = cut['c4k']
    cut['c4p'] = c(15)
    t1 = cut['c4p']
    seg('04-kick', t0, t1, 'pnr23', mp['p_kick'] - 0.1, mp['shot_in'] + 0.3, CAM_MAIN,
        [ring('O2', W(14, 'open') - 0.2, t1, GOLD, 1.0, True), ring('X2', W(14, 'defender') - 0.2, t1, RED, 0.9)] + passes('pnr23', mp['p_kick'] - 0.1, 99, t0, t1),
        pins([('O2', 'OPEN', W(14, 'open') - 0.1, t1, 'gold'), ('X2', 'STILL BEHIND THE SCREEN', W(14, 'still'), t1, 'red')]), g=S(14), rate=0.9)
    t0 = cut['c4p']
    cut['ch5'] = chc(16)
    t1 = cut['ch5']
    still('04-rule', t0, t1, 'pnr23', mp['p_kick_c'] + 0.1, CAM_PANEL, [ring('O2', t0, t1, GOLD, 1.0)] + passes('pnr23', 0, 99, t0, t1))
    item('point', t0 + 0.1, t1 + 0.3, heading='Ball screens vs a zone', items=[
        {'text': 'Not for the shot', 'at': r3(W(15, 'not') - 0.1), 'tone': 'white'},
        {'text': 'For the pass after the drive', 'at': r3(W(15, 'pass') - 0.3)}])

    # ============================================================================ CH5 SCREENING THE TOP LINE
    t0 = cut['ch5']
    chapter(5, t0)
    cut['c5b'] = c(17)
    t1 = cut['c5b']
    still('05-line', t0, t1, 'top32', 0.2, CAM_MAIN,
          [links('32', t0, t1), band(['X2', 'X1', 'X3'], W(16, 'three') - 0.1, t1, WHITE, 0.2)],
          pins([('X1', 'POINT · SINKS', W(16, 'sinks') - 0.1, t1, 'gold'), ('O2', 'BALL ON THE WING', W(16, 'wing') - 0.1, t1, 'white')]))
    item('caption', S(16), W(16, 'When') - 0.1, text='THE TOP LINE', sub='three defenders')
    t0 = cut['c5b']
    cut['c5o'] = c(18)
    t1 = cut['c5o']
    g = S(17) - 0.1
    seg('05-screen', t0, t1, 'top32', 0.4, mt['screen_hit'] + 0.3, CAM_MAIN,
        [links('32', t0, t1), scr('top32', W(17, 'screens') - 0.3, t1), route('X1', mt['p_top'], mt['screen_hit'] + 0.3, W(17, 'has') - 0.2, t1, WHITE, True)]
        + passes('top32', 0, 99, t0, t1),
        pins([('X1', 'HAS TO COME UP', W(17, 'has') - 0.1, W(17, 'screens') - 0.1, 'white'), ('O5', 'SCREENS HIS RECOVERY', W(17, 'screens') - 0.1, t1, 'gold')]), g=g, rate=0.5)
    t0 = cut['c5o']
    cut['ch6'] = chc(19)
    t1 = cut['ch6']
    seg('05-shot', t0, t1, 'top32', mt['screen_hit'] + 0.2, mt['shot_in'] + 0.5, CAM_MAIN,
        [ring('X1', S(18), t1, RED, 0.9), ring('O1', W(18, 'Open') - 0.2, t1, GOLD, 1.0, True)],
        pins([('X1', 'LATE', S(18), t1, 'red'), ('X2', 'TOO FAR', W(18, 'far') - 0.2, t1, 'red'), ('O1', 'OPEN SHOT', W(18, 'Open') - 0.1, t1, 'gold')]), g=S(18) - 0.1, rate=0.75)

    # ============================================================================ CH6 SCREENING THE BOTTOM LINE
    t0 = cut['ch6']
    chapter(6, t0)
    cut['c6s'] = c(20)
    t1 = cut['c6s']
    still('06-line', t0, t1, 'inner23', 0.3, CAM_MAIN,
          [links('23', t0, t1), band(['X3', 'X5', 'X4'], S(19), t1, WHITE, 0.2), space(-6.8, 1.2, W(19, 'corners'), t1, 0.8, WHITE),
           space(6.8, 1.2, W(19, 'corners'), t1, 0.8, WHITE)])
    item('caption', S(19), W(19, 'also') - 0.1, text='BOTTOM LINE PROTECTS THE PAINT')
    item('caption', W(19, 'also'), t1 + 0.1, text='AND GUARDS THE CORNERS')
    t0 = cut['c6s']
    cut['c6o'] = c(21)
    t1 = cut['c6o']
    g = S(20) + 0.2
    seg('06-screen', t0, t1, 'inner23', 0.4, mi['screen_hit'] + 0.2, CAM_CLOSE,
        [links('23', t0, t1), scr('inner23', W(20, 'screen') - 0.2, t1)] + passes('inner23', 0, 99, t0, t1),
        pins([('X4', 'TAKES THE CORNER PASS', W(20, 'low') - 0.1, W(20, 'screen') - 0.1, 'white'), ('O5', 'INSIDE HIM · BEFORE THE PASS', W(20, 'screen') - 0.1, t1, 'gold')]),
        g=g, rate=0.45)
    t0 = cut['c6o']
    cut['ch7'] = chc(22)
    t1 = cut['ch7']
    seg('06-shot', t0, t1, 'inner23', mi['screen_hit'] + 0.15, mi['shot_in'] + 0.6, CAM_CLOSE,
        [scr('inner23', t0, W(21, 'middle')), ring('X4', S(21), t1, RED, 0.9), ring('X5', W(21, 'middle') - 0.2, t1, RED, 0.9), ring('O4', W(21, 'Too') - 0.3, t1, GOLD, 1.0, True)],
        pins([('X4', 'CANNOT GET OUT', S(21), W(21, 'middle') - 0.1, 'red'), ('X5', 'FROM THE PAINT · TOO FAR', W(21, 'middle'), t1, 'red')]), g=S(21) + 0.3, rate=0.7)

    # ============================================================================ CH7 BASELINE SCREENING
    t0 = cut['ch7']
    chapter(7, t0)
    cut['c7s'] = c(23)
    t1 = cut['c7s']
    still('07-x5', t0, t1, 'base131', 0.3, CAM_MAIN,
          [links('131', t0, t1), {**RESP131_X5, 'from': W(22, 'one') - 0.1, 'to': t1}, ring('X5', S(22), t1, GOLD, 1.0, True)])
    item('caption', W(22, 'every') - 0.1, t1 + 0.1, text='ON EVERY SKIP, HE RUNS THE BASELINE')
    item('badge', t0 + 0.3, t1, text='1-3-1 ZONE')
    t0 = cut['c7s']
    cut['c7o'] = c(24)
    t1 = cut['c7o']
    g = S(23) + 0.1
    seg('07-screen', t0, t1, 'base131', 0.5, mb['p_skip'] + 0.7, CAM_MAIN,
        [links('131', t0, t1), scr('base131', W(23, 'big') - 0.2, t1), route('O5', 0.5, mb['screen'], g, t1, GOLD, True)] + passes('base131', 0, 99, t0, t1),
        pins([('O5', 'IN HIS LANE', W(23, 'big') - 0.1, t1, 'gold'), ('O2', 'SKIP OVER THE TOP', W(23, 'skip') - 0.1, t1, 'white')]), g=g, rate=0.5)
    t0 = cut['c7o']
    cut['ch8'] = chc(25)
    t1 = cut['ch8']
    seg('07-shot', t0, t1, 'base131', mb['p_skip'] + 0.6, mb['shot_in'] + 0.3, CAM_MAIN,
        [scr('base131', t0, t1), ring('X5', S(24), t1, RED, 0.9), route('X5', mb['p_skip'] + 0.6, mb['shot'], S(24), t1, RED, True), ring('O3', W(24, 'corner') - 0.2, t1, GOLD, 1.0, True)],
        pins([('X5', 'AROUND THE SCREEN', S(24), t1, 'red'), ('O3', 'OPEN', W(24, 'open') - 0.1, t1, 'gold')]), g=t0 + 0.12, rate=1.0)

    # ============================================================================ CH8 SCREENING FOR CORNER SHOOTERS
    t0 = cut['ch8']
    chapter(8, t0)
    cut['c8p'] = c(26)
    t1 = cut['c8p']
    g = S(25) + 0.2
    seg('08-set', t0, t1, 'inner23', 0.5, mi['p_corner'] - 0.05, CAM_CLOSE,
        [links('23', t0, t1), scr('inner23', W(25, 'shooter') - 0.3, t1), ring('O4', W(25, 'shooter') - 0.2, t1, GOLD, 1.0, True)],
        pins([('O4', 'SET · FEET READY · FACING THE RIM', W(25, 'waits') - 0.1, t1, 'gold')]), g=g, rate=0.3)
    t0 = cut['c8p']
    cut['c8r'] = c(27)
    t1 = cut['c8r']
    g = S(26) + 0.1
    seg('08-catch', t0, t1, 'inner23', mi['p_corner'] - 0.05, mi['shot_in'] + 0.3, CAM_CLOSE,
        [scr('inner23', t0, t1)] + passes('inner23', 0, 99, t0, t1),
        pins([('O5', 'CONTACT', W(26, 'contact') - 0.3, W(26, 'Catch') - 0.1, 'gold'), ('O4', 'CATCH AND SHOOT', W(26, 'Catch') - 0.1, t1, 'gold')]), g=g, rate=0.6)
    t0 = cut['c8r']
    cut['ch9'] = chc(28)
    t1 = cut['ch9']
    g = S(27) + 0.1
    seg('08-roll', t0, t1, 'inner23b', mib['p_corner'] + 0.1, mib['layup_in'] + 0.4, CAM_CLOSE,
        [scr('inner23b', t0, W(27, 'screener')), ring('X5', S(27), t1, RED, 0.9), route('O5', mib['p_roll'] - 0.7, mib['p_roll_c'], W(27, 'rolls') - 0.4, t1, GOLD, True)]
        + passes('inner23b', mib['p_roll'] - 0.1, 99, t0, t1),
        pins([('X5', 'RUNS TO THE CORNER', W(27, 'middle') - 0.1, W(27, 'rolls') - 0.1, 'red'), ('O5', 'ROLLS INTO THE SPACE', W(27, 'rolls') - 0.1, t1, 'gold')]), g=g, rate=0.85)
    item('caption', W(27, 'Layup'), t1 + 0.1, text='LAYUP')

    # ============================================================================ CH9 SCREENING ROTATIONS
    t0 = cut['ch9']
    chapter(9, t0)
    cut['c9c'] = c(29)
    t1 = cut['c9c']
    seg('09-rot', t0, t1, 'delay32', 0.6, md['p_corner'] + 0.3, CAM_MAIN, [links('32', t0, t1)] + passes('delay32', 0, md['p_corner'] + 0.1, t0, t1), g=S(28) + 0.2, rate=0.4)
    item('caption', S(28), W(28, 'rotations') - 0.1, text='EVERY ZONE ROTATES')
    item('caption', W(28, 'rotations'), t1 + 0.1, text='PREDICTABLE ROTATIONS', sub='can be screened too')
    t0 = cut['c9c']
    cut['c9s'] = c(30)
    t1 = cut['c9s']
    g = S(29) + 0.2
    seg('09-slide', t0, t1, 'delay32', md['p_corner'] + 0.2, md['screen_hit'] + 0.2, CAM_CLOSE,
        [links('32', t0, t1), prev(['X4', 'X5'], md['p_corner'], md['screen_hit'] + 0.2, W(29, 'slides') - 0.2, t1)] + passes('delay32', 0, md['p_corner'] + 0.1, t0, t1),
        pins([('X5', 'BALL-SIDE LOW · CORNER', W(29, 'corner') - 0.1, t1, 'white'), ('X4', 'SLIDES ACROSS', W(29, 'slides') - 0.1, t1, 'gold')]), g=g, rate=0.3)
    t0 = cut['c9s']
    cut['ch10'] = chc(31)
    t1 = cut['ch10']
    g = S(30) + 0.1
    seg('09-cut', t0, t1, 'delay32', md['screen_hit'] + 0.1, md['layup_in'] + 0.4, CAM_CLOSE,
        [scr('delay32', t0, t1), route('O2', md['p_corner_c'], md['p_cut'], g, t1, GOLD, True), ring('X4', W(30, 'rotation') - 0.2, t1, RED, 0.9)]
        + passes('delay32', md['p_cut'] - 0.1, 99, t0, t1),
        pins([('O2', 'CUTS TO THE RIM', W(30, 'cuts') - 0.1, W(30, 'screens') - 0.1, 'gold'), ('O5', 'SCREENS THE ROTATION', W(30, 'screens') - 0.1, W(30, 'One') - 0.1, 'gold'),
              ('X4', 'ONE SECOND LATE', W(30, 'One'), t1, 'red')]), g=g, rate=0.6)

    # ============================================================================ CH10 OVERLOADS
    t0 = cut['ch10']
    chapter(10, t0)
    cut['c10s'] = c(32)
    t1 = cut['c10s']
    seg('10-ovl', t0, t1, 'ovl23', 0.2, mo['p_corner_c'] + 0.3, CAM_MAIN,
        [links('23', t0, t1), band(['O1', 'O2', 'O4', 'O5'], W(31, 'Four') - 0.1, t1, GOLD, 0.16)] + passes('ovl23', 0, mo['p_corner'] + 0.1, t0, t1),
        pins([('O2', 'OVERLOAD', S(31), t1, 'gold')]), g=S(31) + 0.1, rate=0.8)
    item('caption', W(31, 'Four') - 0.1, t1 + 0.1, text='FOUR AGAINST THE STRONG SIDE')
    t0 = cut['c10s']
    cut['c10k'] = c(33)
    t1 = cut['c10k']
    seg('10-shift', t0, t1, 'ovl23', mo['p_corner_c'] + 0.2, mo['p_skip'] - 0.1, CAM_MAIN,
        [links('23', t0, t1), ring('X1', W(32, 'weak') - 0.2, t1, WHITE, 0.95), space(-5.0, 7.0, W(32, 'long') - 0.2, t1, 0.85, GOLD)] + passes('ovl23', mo['p_back'] - 0.1, mo['p_back'] + 0.1, t0, t1),
        pins([('X1', 'ONE DEFENDER LEFT', W(32, 'weak') - 0.1, t1, 'white')]), g=S(32), rate=1.0)
    item('caption', S(32), W(32, 'weak') - 0.1, text='THE ZONE SHIFTS WITH THE BALL')
    t0 = cut['c10k']
    cut['ch11'] = chc(34)
    t1 = cut['ch11']
    g = S(33) - 0.1
    seg('10-skip', t0, t1, 'ovl23', mo['p_skip'] - 0.25, mo['shot_in'] + 0.3, CAM_MAIN,
        [scr('ovl23', W(33, 'big'), t1), ring('O3', W(33, 'Open') - 0.2, t1, GOLD, 1.0, True), ring('X1', W(33, 'closeout') - 0.2, t1, RED, 0.9)] + passes('ovl23', mo['p_skip'] - 0.1, 99, t0, t1),
        pins([('O5', 'SCREENS THE CLOSEOUT', W(33, 'big') - 0.1, W(33, 'Open') - 0.1, 'gold'), ('O3', 'OPEN THREE', W(33, 'Open') - 0.1, t1, 'gold')]), g=t0 + 0.12, rate=1.0)

    # ============================================================================ CH11 PRACTICAL GAME SITUATIONS
    t0 = cut['ch11']
    chapter(11, t0)
    cut['c11l'] = c(35)
    t1 = cut['c11l']
    seg('11-speed', t0, t1, 'area', ma['p_wing'] - 0.2, ma['shot_in'], CAM_MAIN, passes('area', 0, 99, t0, t1), g=S(34) - 0.4, rate=1.0)
    item('badge', S(34), t1, text='GAME SPEED')
    t0 = cut['c11l']
    cut['c11t'] = c(36)
    t1 = cut['c11t']
    seg('11-late', t0, t1, 'pnr23', 0.3, mp['shot_in'] + 0.1, CAM_MAIN, [scr('pnr23', t0 + 1.2, t1)] + passes('pnr23', 0, 99, t0, t1), g=S(35) - 0.3, rate=1.0)
    item('badge', t0 + 0.2, t1, text='LATE CLOCK  ·  GAME SPEED')
    item('caption', S(35) + 0.3, t1 + 0.1, text='BALL SCREEN · GAP · KICK-OUT')
    t0 = cut['c11t']
    cut['c11r'] = c(37)
    t1 = cut['c11r']
    p0 = max(0.0, mo['shot_in'] - (t1 - t0 - 0.3))
    seg('11-ato', t0, t1, 'ovl23', p0, mo['shot_in'], CAM_MAIN, [scr('ovl23', t0, t1)] + passes('ovl23', p0, 99, t0, t1), g=t0 + 0.15, rate=1.0)
    item('badge', t0 + 0.2, t1, text='AFTER A TIMEOUT  ·  GAME SPEED')
    item('caption', S(36) + 0.6, t1 + 0.1, text='OVERLOAD · SCREEN · SKIP')
    t0 = cut['c11r']
    cut['ch12'] = chc(38)
    t1 = cut['ch12']
    still('11-rule', t0, t1, 'area', ma['x4_up'], CAM_PANEL, [links('23', t0, t1), scr('area', t0, t1), ring('X4', W(37, 'read'), t1, GOLD, 1.0, True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Every possession', items=[
        {'text': 'Screen the next area', 'at': r3(W(37, 'screen') - 0.1)},
        {'text': 'Read who leaves his own', 'at': r3(W(37, 'read') - 0.1), 'tone': 'white'}])

    # ============================================================================ CH12 COMMON MISTAKES
    t0 = cut['ch12']
    chapter(12, t0, W(38, 'A') - 0.1)
    # (line, word index ending the WRONG part, bad play, bad from, bad to, good play, good from, good to, bad label, good label, red ring, gold ring, cam)
    MIS = [
        (38, 12, 'areabad', 1.4, mab['stuck'] + 0.5, 'area', ma['screen'] - 0.1, ma['shot_in'] + 0.2, 'A SCREEN WITHOUT A PURPOSE', 'SCREEN HIS PATH TO THE NEXT AREA', 'O5', 'X4', CAM_MAIN),
        (39, 11, 'moving', 0.9, mmv['end'] - 0.1, 'area', ma['screen'] - 0.6, ma['screen_hit'] + 0.9, 'A MOVING SCREEN · OFFENSIVE FOUL', 'GET SET FIRST · FEET STILL', 'O5', 'O5', CAM_CLOSE),
        (40, 15, 'late', 1.0, ml['p_back_c'] + 0.4, 'inner23', 0.8, mi['shot_in'] + 0.3, 'THE SCREEN COMES AFTER THE PASS', 'SCREEN FIRST · PASS ON THE CONTACT', 'O5', 'O5', CAM_CLOSE),
        (41, 14, 'wrong', 1.2, mw['p_back_c'] + 0.4, 'inner23', 0.8, mi['shot_in'] + 0.3, 'THE WRONG DEFENDER', 'SCREEN THE DEFENDER WHO COVERS THE PASS', 'O5', 'X4', CAM_CLOSE),
        (42, 13, 'crowd', 0.8, mc['p_back_c'] + 0.4, 'inner23', 0.8, mi['shot_in'] + 0.3, "SCREENING NEXT TO THE SHOOTER", "SCREEN AWAY FROM THE RECEIVER'S SPOT", 'O5', 'O4', CAM_CLOSE),
        (43, 8, 'stand', 1.6, ms['p_back_c'] + 0.4, 'inner23b', 1.6, mib['layup_in'] + 0.3, 'SCREEN AND STAND', 'ROLL OR SEAL INTO THE OPEN SPACE', 'O5', 'O5', CAM_CLOSE),
    ]
    cut['m1'] = r3(W(38, 'A') - 0.15)
    for i, (k, wi, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg, cm) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(max(L[k][wi]['end'] + 0.6, L[k][wi + 1]['start'] - 0.4))
        b = c(k + 1) if k < 43 else chc(44)
        cut[f'm{i + 2}' if k < 43 else 'ch13'] = b
        sb = [scr(pb, a, split)] if pb != 'moving' else []
        seg(f'12-m{i + 1}-bad', a, split, pb, b0, b1, cm, sb + passes(pb, b0 - 0.1, 99, a, split) + [ring(rb, a + 0.4, split, RED, 0.9)], lead=0.1)
        seg(f'12-m{i + 1}-good', split, b, pg, g0, g1, cm, [scr(pg, split, b)] + passes(pg, g0 - 0.1, 99, split, b) + [ring(rg, split + 0.3, b, GOLD, 1.0, True)], lead=0.1)
        item('verdict', a + 0.05, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', a + 0.35, split, text=lb, tone='red')
        item('verdict', split + 0.05, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', split + 0.35, b, text=lg)

    # =========================================================================================== CH13 KEY TAKEAWAYS + END
    t0 = cut['ch13']
    chapter(13, t0)
    cut['outro'] = r3(S(45) - 0.35)
    t1 = cut['outro']
    p0s = ma['screen'] - 0.6
    add('13-summary', t0, 'area', RM(t0, t1, [(t0, p0s)] + play_at(t0 + 0.3, p0s, min(PL['area']['duration'] - 0.1, p0s + (t1 - t0 - 0.3) * 0.4), 0.4)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links('23', t0, t1, hull=True), scr('area', t0, t1)])
    item('summary', S(44) - 0.2, t1 + 0.4, heading='SCREENING AGAINST ZONE DEFENSE', items=[
        {'text': 'SCREEN AREAS, NOT PLAYERS', 'at': r3(S(44) - 0.1)}, {'text': 'SCREEN THE PATH, BEFORE THE PASS', 'at': r3(W(44, 'Screen', 1) - 0.1)},
        {'text': 'ONE DEFENDER, TWO JOBS', 'at': r3(W(44, 'Make') - 0.1)}, {'text': 'STAY LEGAL', 'at': r3(W(44, 'Stay') - 0.1)},
        {'text': 'THE SCREENER IS THE NEXT OPTION', 'at': r3(W(44, 'after') - 0.1)}])
    add('14-end', t1, 'area', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [0.0] + [cut[f'ch{n}'] for n in range(2, NCH + 1)] + [cut['outro']]
    for n in range(1, NCH + 1):
        item('tag', max(S(FIRST[n]) + 0.1, 0.0 if n > 1 else hk), chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', hk + 0.3, cut['outro'], labels=['OFFENSE 1–5', 'ZONE DEFENSE X1–X5'])
    item('bug', hk + 0.4, cut['outro'])
    item('progress', hk, cut['outro'], marks=[r3(x) for x in chs[1:NCH]], end=r3(cut['outro']))
    shots.sort(key=lambda s: s['at'])
    for a_, b_ in zip(shots, shots[1:]):
        assert b_['at'] > a_['at'], ('shot order', a_['id'], b_['id'])

    # SYS-7 (13 Dec 2026, owner QA): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
    # anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported (shorten the text).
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

    ep = {'id': 'e2al-029-screening-against-zone-defense', 'title': 'E2A LEARN 029 - Screening Against Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'LOW': CAM_LOW, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al029.fit.words.json'))
    ap.add_argument('--voice', default='e2al029/voice.wav')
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
    # V2: a top caption must not sit under the big MISTAKE / CORRECT EXECUTION stamp (E2ALearn Verdict, top 118, gone at
    # hold + 0.35 s): such a caption starts when the stamp has shrunk to the corner badge (its 'to' stays).
    for c in props['learn']:
        if c['type'] != 'caption' or c.get('pos') != 'top':
            continue
        for v in props['learn']:
            if v['type'] == 'verdict' and v['from'] - 0.05 <= c['from'] < v['from'] + v.get('hold', 1.5) + 0.35:
                c['from'] = r3(v['from'] + v.get('hold', 1.5) + 0.4)
                need = len((c['text'] + ' ' + c.get('sub', '')).split()) / 3.3 + 0.6
                assert c['to'] - c['from'] >= need - 0.05, ('verdict shift leaves too little reading time', c)
    tops = [round(c['from'], 2) for c in props['learn'] if c.get('pos') == 'top']
    if tops:
        print('SYS-3 captions moved to the top at', tops, file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'lag': meta['lag'], 'chapters': meta['chapters']}, indent=0))
