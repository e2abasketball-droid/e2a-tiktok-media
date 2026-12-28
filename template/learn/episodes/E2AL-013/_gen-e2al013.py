#!/usr/bin/env python3
"""E2A LEARN 013 - The 1-3-1 Zone Defense (E2AL-013). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps),
same architecture as E2AL-001/002/012: Tactical3D (court, players, ball, 3D telestration) + the E2A Learn graphic layer.
Defensive perspective: pins name each defender's job, prevMarks show the rotation, the dynamic TRAP ZONE (resp3d.tsx,
ported opt-in from the 8 Dec 1-3-1 reel) marks each trap on the real positions, LANE DENIAL shows the escape passes
taken away, red = mistakes, MISTAKE #N / CORRECT EXECUTION verdicts.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-013/e2al013.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-013/plays.py -> tactical/plays/e2al13-*.json (validate.py, rules.py, test-play.mts, audits).

  python3 learn/episodes/E2AL-013/_gen-e2al013.py --voice e2al013/mix.final.wav --out /tmp/e2al13/props.json [--meta M.json] [--words est]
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
IDS = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k[len('e2al13-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the 1-3-1', 'Roles and responsibilities', 'Defensive rotations', 'Trapping in the corners',
            'Trapping on the wings', 'Protecting the high post', 'Defending skip passes', 'Defensive rebounding', 'Common mistakes',
            'Key takeaways']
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
CAM_CLOSE = cam((-4.0, 7.3, 0.0, 9.0), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))      # right side (traps)
CAM_CLOSE_L = cam((-7.3, 4.0, 0.0, 9.0), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
CAM_HIGH = cam((-5.0, 5.0, 1.0, 9.6), pitch=40, safe=(0.04, 0.04, 0.13, 0.15))       # high post
# V3 (audit C-013-3, same fix as C-012-3 / C-002-3): the outlet runs to half court on the LEFT; the main camera (court
# box y <= 10.4) lost X1, X2 and the ball through the bottom-left corner and the pin sat on the legend. This framing
# holds the rebound, the outlet and the run (y up to 12.6) with a deep bottom margin (legend + caption)
CAM_OUTLET = cam((-7.3, 3.0, 1.0, 12.6), pitch=36, safe=(0.06, 0.04, 0.12, 0.22))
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
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X2', 'X3', 'X4']], 'links2': [['X1', 'X3'], ['X3', 'X5']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to, ids=('X5',): {'type': 'protect', 'ids': list(ids), 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
trapz = lambda ball, ds, on, fr, to, fade=None: {'type': 'trapZone', 'ball': ball, 'defenders': list(ds), 'on': r3(on), **({'fadeAt': r3(fade)} if fade else {}), 'from': fr, 'to': to}
lanes = lambda src, ls, fr, to: {'type': 'laneDeny', 'src': src, 'lanes': [{'to': a, 'by': b, 'reach': 1.3} for a, b in ls], 'stagger': 0.25, 'from': fr, 'to': to}
# responsibility map (engine meters): one area per role, the BASELINE band across both corners
RESP = {'type': 'respMap', 'zones': [
    {'id': 'X1', 'player': 'X1', 'follow': True, 'w': 3.4, 'h': 1.9, 'label': 'CHASER', 'labelOffset': [0, 1.3], 'at': 0.2},
    {'id': 'X2', 'player': 'X2', 'follow': True, 'w': 2.8, 'h': 2.4, 'label': 'LEFT WING', 'labelOffset': [0, 1.45], 'at': 0.5},
    {'id': 'X3', 'player': 'X3', 'follow': True, 'w': 2.8, 'h': 2.0, 'label': 'MIDDLE', 'labelOffset': [0, 1.3], 'at': 0.8},
    {'id': 'X4', 'player': 'X4', 'follow': True, 'w': 2.8, 'h': 2.4, 'label': 'RIGHT WING', 'labelOffset': [0, 1.45], 'at': 1.1},
    {'id': 'X5', 'rect': [0.0, 1.35, 13.6, 1.7], 'band': True, 'label': 'BASELINE · BOTH CORNERS', 'labelAt': [0.0, 0.55], 'at': 1.4}]}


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
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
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
    # chapter cut: in the pause before the chapter. V8 (28 Dec, MASTER PROMPT v2 §18): the card lands 0.7 s before the
    # spoken intro 'Chapter N. ...' (key '<k-1>+1') instead of ~2.7 s of silent card
    chc = lambda k: r3(max(Ee(k - 1) + 0.35, S('%d+1' % (k - 1)) - 0.7))
    FIRST = {1: 0, 2: 2, 3: 6, 4: 11, 5: 16, 6: 21, 7: 26, 8: 30, 9: 35, 10: 39, 11: 44}
    SUBS = {2: 'one, three, one · built to pressure', 3: 'five roles, one structure', 4: 'move on the pass, not on the catch',
            5: 'the sideline and the baseline help', 6: 'the chaser and the wing', 7: 'the heart of the zone',
            8: 'the natural answer to a 1-3-1', 9: 'the price of the 1-3-1', 10: 'wrong, then right', 11: 'what to remember'}

    CH_END = {}

    def chapter(n, t0, until=None):
        # V8 (owner 28 Dec): every chapter now has its spoken intro ('Chapter N. Title.', key '<first-1>+1'); the card
        # covers it and ends 0.3 s into the chapter's first content line (or `until`)
        CH_END[n] = r3(until if until is not None else S(FIRST[n]) + 0.3)
        item('chapter', t0, CH_END[n], n=n, total=NCH, title=CHAPTERS[n - 1].upper(), sub=SUBS[n])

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

    m = M['rot']
    mc, ms, mw = M['ctrap'], M['trapsoft'], M['wtrap']
    mhg, mhb, mhi = M['hpgood'], M['hpbad'], M['hpin']
    msw, msg, msl = M['skipw'], M['skipcgood'], M['skipclate']
    mr, mrb, mst = M['reb'], M['rebbad'], M['static']

    # ================================================================================================ CH1 INTRODUCTION
    t0 = 0.0
    cut['c1b'] = c(1)
    t1 = cut['c1b']
    add('01-intro', t0, 'rot', RM(t0, t1, [(t0, 0.0)]), [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(W(0, 'Pressure') - 0.4, t1) + [links(W(0, 'Pressure') - 0.2, t1, hull=True)])
    item('intro', 0, W(0, 'Pressure') - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE 1-3-1', 'ZONE DEFENSE'],
         sub='A coaching masterclass: roles, rotations, traps, the high post, skip passes and rebounding.', code='E2AL-013')
    # V3 (audit S-READ / SYS-7): no caption shorter than its reading time; 'pressure' + 'close the lanes' read as one
    item('caption', W(0, 'Pressure'), W(0, 'turn') - 0.1, text='PRESSURE · CLOSE THE LANES')
    item('caption', W(0, 'turn'), t1 + 0.1, text='TURN THE OFFENSE OVER')
    t0 = t1
    cut['ch2'] = chc(2)
    t1 = cut['ch2']
    still('01-plan', t0, t1, 'rot', 0.0, CAM_PANEL, [links(t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='In this lesson', items=[
        {'text': 'The formation', 'at': r3(W(1, 'formation') - 0.1)}, {'text': 'The five roles', 'at': r3(W(1, 'five') - 0.1)},
        {'text': 'The rotations', 'at': r3(W(1, 'rotations') - 0.1)}, {'text': 'The traps', 'at': r3(W(1, 'traps') - 0.1)},
        {'text': 'How offenses attack it', 'at': r3(W(1, 'how') - 0.1), 'tone': 'white'}])

    # ================================================================================== CH2 UNDERSTANDING THE 1-3-1
    t0 = cut['ch2']
    chapter(2, t0)
    cut['c2p'] = c(3)
    t1 = cut['c2p']
    still('02-shape', t0, t1, 'rot', 0.0, CAM_MAIN,
          [band(['X2', 'X3', 'X4'], W(2, 'Three'), t1, WHITE, 0.2), links(W(2, 'One', 1), t1)],
          pins([('X1', 'ONE ON TOP', S(2), t1, 'gold'), ('X3', 'THREE ACROSS', W(2, 'Three'), t1, 'gold'),
                ('X5', 'ONE ON THE BASELINE', W(2, 'One', 1), t1, 'gold')]))
    item('caption', W(2, 'Three'), t1 + 0.1, text='1 · 3 · 1', sub='top · free-throw line · baseline')
    t0 = cut['c2p']
    cut['c2w'] = c(4)
    t1 = cut['c2w']
    # V8 (owner 28 Dec, traps are optional): the BASE defense first (ball pushed wide, easy pass taken away, no trap),
    # then the trap as an option on top of it
    tm = r3(W(3, 'trap') - 0.25)
    seg('02-pressure', t0, tm, 'rot', m['p_wing'] - 0.35, m['p_wing_c'] + 1.4, CAM_MAIN,
        [links(t0, tm), lanes('O2', [('O1', 'X1'), ('O5', 'X3'), ('O4', 'X5')], W(3, 'take'), tm)] + passes('rot', m['p_wing'] - 0.05, m['p_wing'] + 0.1, t0, tm),
        pins([('X4', 'CONTAINS', W(3, 'push'), tm, 'gold')]))
    item('badge', t0 + 0.05, tm, text='BASE DEFENSE')
    still('02-option', tm, t1, 'wtrap', mw['trap'] + 0.4, CAM_MAIN, [trapz('O2', ['X1', 'X4'], 0, tm, t1)])
    item('badge', tm + 0.05, t1, text='OPTIONAL TRAP')
    item('caption', W(3, 'push'), W(3, 'take') - 0.1, text='PUSH IT WIDE')
    item('caption', W(3, 'take'), tm, text='NO EASY PASS')
    item('caption', tm + 0.1, t1 + 0.1, text='THE TRAP IS AN OPTION', tone='white')   # V8: no sub (reading time must end at the cut)
    t0 = cut['c2w']
    cut['c2s'] = c(5)
    t1 = cut['c2s']
    still('02-weak', t0, t1, 'rot', m['p_wing_c'] + 1.2, CAM_PANEL,
          [space(-6.6, 1.3, W(4, 'corners'), t1, 0.95, RED), space(6.6, 1.3, W(4, 'corners'), t1, 0.95, RED),
           space(-4.2, 1.0, W(4, 'short'), t1, 0.8, RED), space(4.2, 1.0, W(4, 'short'), t1, 0.8, RED),
           protect(W(4, 'glass'), t1, ('X5',)), ring('X5', W(4, 'One'), t1, GOLD, 1.0, True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='The weak spots', items=[
        {'text': 'The corners', 'at': r3(W(4, 'corners') - 0.1), 'tone': 'white'}, {'text': 'The short corners', 'at': r3(W(4, 'short') - 0.1), 'tone': 'white'},
        {'text': 'The glass', 'at': r3(W(4, 'glass') - 0.1), 'tone': 'white'}, {'text': 'One defender guards both corners', 'at': r3(W(4, 'One') - 0.1)}])
    t0 = cut['c2s']
    cut['ch3'] = chc(6)
    t1 = cut['ch3']
    seg('02-live', t0, t1, 'rot', m['p_back'] - 0.1, m['p_left_c'] + 0.4, CAM_MAIN,
        [links(t0, t1)] + passes('rot', 0, 99, t0, t1), rate=1.0, lead=0.15)
    item('caption', S(5), W(5, 'All') - 0.1, text='NEVER STATIC', tone='white')
    item('caption', W(5, 'All'), t1 + 0.1, text='ALL FIVE MOVE ON EVERY PASS', sub='while the ball is in the air')
    item('badge', t0 + 0.3, t1, text='GAME SPEED')

    # ============================================================================ CH3 ROLES AND RESPONSIBILITIES
    t0 = cut['ch3']
    chapter(3, t0)
    cut['c3w'] = c(7)
    t1 = cut['c3w']
    g = W(6, 'turns') - 0.3
    seg('03-chaser', t0, t1, 'rot', m['p_wing'] - 1.0, m['p_wing_c'] + 0.6, push(CAM_MAIN, 0.95),
        [ring('X1', S(6), t1, GOLD, 1.0, True), route('X1', m['p_wing'], m['p_wing_c'] + 0.6, g + 1.0, t1, WHITE, True)]
        + passes('rot', m['p_wing'] - 0.1, m['p_wing'] + 0.1, g, t1),
        pins([('X1', 'PRESSURES THE BALL', W(6, 'Pressures') - 0.1, W(6, 'turns') - 0.1, 'gold'), ('X1', 'TURNS IT TO ONE SIDE', W(6, 'turns'), W(6, 'cuts') - 0.1, 'gold'),
              ('X1', 'CUTS OFF THE PASS BACK', W(6, 'cuts'), t1, 'gold')]), rate=0.6, g=g)
    item('badge', S(6), t1, text='X1 · THE CHASER')
    t0 = cut['c3w']
    cut['c3m'] = c(8)
    t1 = cut['c3m']
    seg('03-wings', t0, t1, 'wtrap', mw['p_wing'] - 0.3, mw['skip'] - 0.3, CAM_MAIN,
        [ring('X4', S(7), t1, GOLD, 1.0, True), ring('X2', W(7, 'weak'), t1, WHITE, 0.95), trapz('O2', ['X1', 'X4'], mw['trap'] - 0.2, W(7, 'contain'), t1),
         space(-1.25, 3.45, W(7, 'sink'), t1, 0.8, GOLD)] + passes('wtrap', 0, mw['p_wing'] + 0.1, t0, t1),
        pins([('X4', 'CONTAIN OR TRAP', W(7, 'contain') - 0.1, t1, 'gold'), ('X2', 'SINK · READ THE SKIP', W(7, 'sink') - 0.1, t1, 'gold')]))
    item('badge', S(7), t1, text='X2 & X4 · THE WINGS')
    t0 = cut['c3m']
    cut['c3b'] = c(9)
    t1 = cut['c3b']
    seg('03-middle', t0, t1, 'hpgood', mhg['flash'] - 0.4, mhg['deny'] + 1.2, CAM_MAIN,
        [ring('X3', S(8), t1, GOLD, 1.0, True), lanes('O2', [('O5', 'X3')], W(8, 'stays'), t1), ftext('HIGH POST', 0.0, 4.55, W(8, 'Owns'), t1, 0.45)],
        pins([('X3', 'OWNS THE HIGH POST', W(8, 'Owns') - 0.1, W(8, 'stays') - 0.1, 'gold'), ('X3', 'BETWEEN BALL AND MIDDLE', W(8, 'stays'), t1, 'gold')]))
    item('badge', S(8), t1, text='X3 · THE MIDDLE')
    t0 = cut['c3b']
    cut['c3h'] = c(10)
    t1 = cut['c3h']
    g = W(9, 'covers') - 0.4
    seg('03-baseline', t0, t1, 'rot', m['p_corner'] - 0.3, m['p_corner_c'] + 1.0, CAM_MAIN,
        [ring('X5', S(9), t1, GOLD, 1.0, True), protect(W(9, 'Protects'), W(9, 'covers'), ('X5',)),
         {**RESP, 'zones': [RESP['zones'][4]], 'from': W(9, 'covers'), 'to': t1}] + passes('rot', m['p_corner'] - 0.1, m['p_corner'] + 0.1, g, t1),
        pins([('X5', 'PROTECTS THE RIM', W(9, 'Protects') - 0.1, W(9, 'covers') - 0.1, 'gold'), ('X5', 'BOTH CORNERS', W(9, 'covers'), t1, 'gold')]), rate=0.7, g=g)
    item('badge', S(9), t1, text='X5 · THE BASELINE DEFENDER')
    t0 = cut['c3h']
    cut['ch4'] = chc(11)
    t1 = cut['ch4']
    g = W(10, 'When') - 0.2
    seg('03-hardest', t0, t1, 'skipcgood', msg['windup'] - 0.4, msg['arrive'] + 0.5, CAM_MAIN,
        [ring('X5', S(10), t1, GOLD, 1.0, True), route('X5', msg['windup'], msg['arrive'] + 0.2, g + 0.5, t1, GOLD, True)] + passes('skipcgood', 0, msg['p_skip'] + 0.1, g, t1),
        pins([('X5', 'THE HARDEST JOB', S(10), W(10, 'goes') - 0.1, 'gold'), ('X5', 'GOES WITH THE BALL · BEFORE THE CATCH', W(10, 'goes'), t1, 'gold')]), rate=0.85, g=g)
    item('caption', W(10, 'before'), t1 + 0.1, text='BEFORE THE CATCH')

    # ============================================================================ CH4 DEFENSIVE ROTATIONS
    t0 = cut['ch4']
    chapter(4, t0)
    cut['c4w'] = c(12)
    t1 = cut['c4w']
    # areas pop with the words; no area labels here (the pins say each job, labels would collide with them)
    rz = [{k: v for k, v in z.items() if k not in ('label', 'labelAt', 'labelOffset')} for z in RESP['zones']]
    for z, wd in zip(rz, (W(11, 'chaser'), W(11, 'wings'), W(11, 'middle'), W(11, 'wings') + 0.1, W(11, 'baseline'))):
        z['at'] = r3(max(0.0, wd - S(11)))
    still('04-top', t0, t1, 'rot', 0.0, CAM_MAIN, [links(S(11), t1), {**RESP, 'zones': rz, 'from': S(11), 'to': t1}],
          seq([('X1', 'PRESSURES', W(11, 'chaser'), t1, 'gold'), ('X2', 'FREE-THROW LINE', W(11, 'wings'), t1, 'gold'), ('X4', 'FREE-THROW LINE', W(11, 'wings') + 0.1, t1, 'gold'),
               ('X3', 'HIGH POST', W(11, 'middle'), t1, 'gold'), ('X5', 'RIM · BOTH CORNERS', W(11, 'baseline'), t1, 'gold')], hold=2.5))
    item('badge', S(11), t1, text='BALL AT THE TOP')

    def situation(sid, k, t0_, t1_, p0, p1, rate, ov, pn, g=None, label=None):
        g = S(k) + 0.3 if g is None else g
        seg(sid, t0_, t1_, 'rot', p0, p1, CAM_MAIN, [links(t0_, t1_)] + ov + passes('rot', p0 - 0.05, p1, g - 0.2, t1_), pn, rate=rate, g=g)
        item('badge', t0_ + 0.05, t1_, text=label + ('  ·  SLOW MOTION' if rate < 0.8 else ''))

    cut['c4c'] = c(13)
    t1 = cut['c4c']
    situation('04-wing', 12, cut['c4w'], t1, m['p_wing'] - 0.35, m['p_wing_c'] + 1.4, 0.5,
              [prev(DEF, m['p_wing'] - 0.05, m['p_wing_c'] + 1.4, W(12, 'closes'), t1)],
              seq([('X4', 'CLOSES OUT', W(12, 'closes'), t1, 'gold'), ('X1', 'THE SLOT', W(12, 'drops'), t1, 'gold'), ('X3', 'SHADES', W(12, 'shades'), t1, 'gold'),
                   ('X5', 'THE BLOCK', W(12, 'slides'), t1, 'gold'), ('X2', 'SINKS', W(12, 'sinks'), t1, 'gold')], hold=2.0), label='RIGHT WING', g=S(12) + 0.2)
    cut['c4b'] = c(14)
    t1 = cut['c4b']
    situation('04-corner', 13, cut['c4c'], t1, m['p_corner'] - 0.35, m['p_corner_c'] + 1.3, 0.55,
              [prev(DEF, m['p_corner'] - 0.05, m['p_corner_c'] + 1.3, W(13, 'takes'), t1)],
              seq([('X5', 'TAKES THE CORNER', W(13, 'baseline'), t1, 'gold'), ('X4', 'CUTS OFF THE PASS BACK', W(13, 'cuts'), t1, 'gold'),
                   ('X3', 'THE POST', W(13, 'drops'), t1, 'gold')], hold=2.0), label='CORNER', g=S(13) + 0.1)
    cut['c4r'] = c(15)
    t1 = cut['c4r']
    situation('04-flip', 14, cut['c4b'], t1, m['p_top'] - 0.4, m['p_left_c'] + 0.8, 0.85,
              [prev(DEF, m['p_left'] - 0.05, m['p_left_c'] + 0.8, W(14, 'whole') - 0.2, t1)], [], label='BALL REVERSAL', g=S(14) - 0.1)
    item('caption', W(14, 'whole'), t1 + 0.1, text='THE WHOLE PICTURE FLIPS')
    t0 = cut['c4r']
    cut['ch5'] = chc(16)
    t1 = cut['ch5']
    still('04-rule', t0, t1, 'rot', m['p_left_c'] + 1.0, CAM_PANEL, [links(t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='The rotation rule', items=[
        {'text': 'Ball side or weak side', 'at': r3(S(15))}, {'text': 'Every defender changes job', 'at': r3(W(15, 'every') - 0.1)},
        {'text': 'Move on the pass, not on the catch', 'at': r3(W(15, 'Move') - 0.1)}])

    # ============================================================================ CH5 TRAPPING IN THE CORNERS
    t0 = cut['ch5']
    cut['c5r'] = c('15+2')
    chapter(5, t0, until=cut['c5r'] + 0.3)
    t1 = cut['c5r']
    still('05-intro', t0, t1, 'rot', m['p_corner_c'] + 1.3, CAM_MAIN, [links(t0, t1)])
    # V8 (owner 28 Dec 2026): trapping is an option, not a requirement
    t0 = t1
    cut['c5b'] = c('15+3')
    t1 = cut['c5b']
    still('05-rule', t0, t1, 'rot', m['p_corner_c'] + 1.3, CAM_PANEL, [links(t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Trapping', items=[
        {'text': 'An option', 'at': r3(W('15+2', 'Trapping') - 0.1)}, {'text': 'Not a requirement', 'at': r3(W('15+2', 'not') - 0.1), 'tone': 'white'}])
    t0 = t1
    cut['c5o'] = c('15+4')
    t1 = cut['c5o']
    seg('05-base', t0, t1, 'rot', m['p_corner'] - 0.35, m['p_corner_c'] + 1.3, CAM_MAIN,
        [links(t0, t1), prev(DEF, m['p_corner'] - 0.05, m['p_corner_c'] + 1.3, W('15+3', 'contain'), t1)] + passes('rot', m['p_corner'] - 0.05, m['p_corner'] + 0.1, t0, t1),
        seq([('X5', 'CONTAINS THE BALL', W('15+3', 'contain') - 0.1, W('15+3', 'keep') - 0.15, 'gold'), ('X3', 'PROTECTS THE GAP', W('15+3', 'protect') - 0.1, W('15+3', 'That') - 0.15, 'gold'),
             ('X4', 'KEEPS THE STRUCTURE', W('15+3', 'keep') - 0.1, t1, 'gold')], hold=2.5), rate=0.6, g=S('15+3') + 0.1)
    item('badge', t0 + 0.05, t1, text='BASE DEFENSE  ·  NO TRAP')
    item('caption', W('15+3', 'That'), t1 + 0.1, text='THE BASE DEFENSE')
    t0 = t1
    cut['c5a'] = c('15+5')
    t1 = cut['c5a']
    seg('05-option', t0, t1, 'ctrap', mc['p_corner'] - 0.4, mc['trap'] + 0.6, CAM_CLOSE,
        [trapz('O4', ['X5', 'X4'], mc['trap'] - 0.15, t0, t1), lanes('O4', [('O2', 'X1'), ('O5', 'X3')], W('15+4', 'whole'), t1)] + passes('ctrap', 0, mc['p_corner'] + 0.1, t0, t1),
        seq([('X5', 'THE TEAM DECIDES', W('15+4', 'whole') - 0.1, t1, 'gold'), ('X1', 'ROTATION READY', W('15+4', 'rotation') - 0.1, t1, 'gold')], hold=3.0))
    item('badge', t0 + 0.05, t1, text='OPTIONAL TRAP  ·  AGGRESSIVE ADJUSTMENT')
    item('caption', S('15+4'), W('15+4', 'whole') - 0.1, text='AN AGGRESSIVE ADJUSTMENT', sub='for specific situations')
    t0 = t1
    cut['c5y'] = c(16)
    t1 = cut['c5y']
    still('05-auto', t0, t1, 'trapsoft', ms['split'] - 0.2, CAM_CLOSE,
          [space(6.15, 2.6, W('15+5', 'open'), t1, 0.55, RED), ring('X4', W('15+5', 'open'), t1, RED, 0.9)])
    item('caption', S('15+5'), t1 + 0.1, text='TRAP ON AUTOPILOT', sub='open gaps · a broken structure', tone='red')
    t0 = t1
    cut['c5t'] = c(17)
    t1 = cut['c5t']
    still('05-why', t0, t1, 'ctrap', mc['trap'] + 0.3, CAM_CLOSE,
          [trapz('O4', ['X5', 'X4'], 0, S(16), t1), ftext('SIDELINE', 6.75, 4.6, W(16, 'sideline'), t1, 0.42, GOLD),
           ftext('BASELINE', 4.0, 0.5, W(16, 'baseline'), t1, 0.42, GOLD)])
    item('caption', S(16), W(16, 'sideline') - 0.1, text='IF YOU TRAP: THE CORNER')
    item('badge', t0 + 0.05, t1, text='OPTIONAL TRAP')
    item('caption', W(16, 'sideline'), t1 + 0.1, text='SIDELINE + BASELINE', sub='two extra defenders')
    t0 = cut['c5t']
    cut['c5e'] = c(18)
    t1 = cut['c5e']
    seg('05-trap', t0, t1, 'ctrap', mc['p_corner'] - 0.4, mc['trap'] + 0.6, CAM_CLOSE,
        [prev(DEF, mc['p_corner'] - 0.05, mc['trap'] + 0.6, t0 + 0.8, t1), trapz('O4', ['X5', 'X4'], mc['trap'] - 0.15, t0, t1)] + passes('ctrap', 0, mc['p_corner'] + 0.1, t0, t1),
        seq([('X5', 'FROM THE INSIDE · TAKES THE BASELINE', W(17, 'baseline') - 0.1, t1, 'gold'), ('X4', 'DOWN FROM THE TOP', W(17, 'wing'), t1, 'gold')], hold=3.0))
    item('badge', t0 + 0.05, t1, text='OPTIONAL TRAP  ·  CORNER  ·  SLOW MOTION')
    item('caption', W(17, 'No'), t1 + 0.1, text='NO GAP')
    t0 = cut['c5e']
    cut['c5s'] = c(19)
    t1 = cut['c5s']
    still('05-escape', t0, t1, 'ctrap', mc['lob'] - 0.3, CAM_CLOSE,
          [trapz('O4', ['X5', 'X4'], 0, t0, t1), lanes('O4', [('O2', 'X1'), ('O5', 'X3'), ('O1', None)], W(18, 'escape') - 0.1, t1),
           ring('X2', W(18, 'left'), t1, WHITE, 0.95)],
          seq([('X1', 'DENIES THE WING', W(18, 'chaser'), t1, 'gold'), ('X3', 'FRONTS THE POST', W(18, 'middle'), t1, 'gold'),
               ('X2', 'PROTECTS THE RIM', W(18, 'left'), t1, 'gold')], hold=3.0))
    item('caption', S(18), t1 + 0.1, text='TAKE AWAY THE ESCAPE PASSES')
    t0 = cut['c5s']
    cut['c5l'] = c(20)
    t1 = cut['c5l']
    seg('05-steal', t0, t1, 'ctrap', mc['lob'] - 1.0, min(PL['ctrap']['duration'], mc['steal_c'] + 1.6), CAM_CLOSE,
        [trapz('O4', ['X5', 'X4'], 0, t0, t1, fade=mc['lob'] + 0.2), ring('X1', W(19, 'chaser') - 0.3, t1, GOLD, 1.0, True)] + passes('ctrap', mc['lob'] - 0.1, 99, t0, t1),
        pins([('X5', 'HANDS HIGH', S(19), W(19, 'lob') - 0.1, 'gold'), ('X1', 'PICKS IT OFF', W(19, 'picks') - 0.2, t1, 'gold')]), g=S(19) + 0.2, rate=0.75)
    item('badge', W(19, 'picks'), t1, text='TURNOVER')
    t0 = cut['c5l']
    cut['ch6'] = chc(21)
    t1 = cut['ch6']
    seg('05-late', t0, t1, 'trapsoft', ms['p_corner'] + 0.1, ms['layup_in'] + 0.3, CAM_CLOSE,
        [ring('X4', W(20, 'late') - 0.2, t1, RED, 0.9), space(6.15, 2.6, W(20, 'late'), ms['split'] + 2.0 - ms['p_corner'] + t0, 0.55, RED)] + passes('trapsoft', 0, 99, t0, t1),
        pins([('X4', 'LATE', W(20, 'late'), t1, 'red')]))
    item('caption', S(20), W(20, 'late') - 0.15, text='LEAVE ON THE PASS', sub='the trap closes as the ball arrives')
    item('caption', W(20, 'late'), W(20, 'If') + 0.9, text='A LATE TRAP GETS SPLIT', tone='red')          # V3 S-READ: held longer
    item('caption', W(20, 'If') + 1.0, t1 + 0.1, text='CANNOT CLOSE IT? OUTLETS OPEN?', sub='contain instead', tone='white')

    # ============================================================================ CH6 TRAPPING ON THE WINGS
    t0 = cut['ch6']
    cut['c6b'] = c('20+2')
    chapter(6, t0, until=cut['c6b'] + 0.3)
    t1 = cut['c6b']
    still('06-intro', t0, t1, 'rot', m['p_wing'] - 0.35, CAM_MAIN, [links(t0, t1)])
    t0 = t1
    cut['c6t'] = c(21)
    t1 = cut['c6t']
    seg('06-base', t0, t1, 'rot', m['p_wing'] - 0.35, m['p_wing_c'] + 1.4, CAM_CLOSE,
        [links(t0, t1), prev(DEF, m['p_wing'] - 0.05, m['p_wing_c'] + 1.4, W('20+2', 'wing'), t1)] + passes('rot', m['p_wing'] - 0.05, m['p_wing'] + 0.1, t0, t1),
        seq([('X4', 'CONTAINS', W('20+2', 'contains') - 0.1, W('20+2', 'gaps') - 0.15, 'gold'), ('X1', 'THE SLOT', W('20+2', 'drops') - 0.1, t1, 'gold')], hold=3.0),
        rate=0.6, g=S('20+2') + 0.1)
    item('badge', t0 + 0.05, t1, text='BASE DEFENSE  ·  NO TRAP')
    item('caption', W('20+2', 'gaps'), t1 + 0.1, text='THE GAPS STAY CLOSED')
    t0 = t1
    cut['c6j'] = c(22)
    t1 = cut['c6j']
    seg('06-trap', t0, t1, 'wtrap', mw['p_wing'] - 0.4, mw['trap'] + 0.5, CAM_CLOSE,
        [prev(['X1', 'X4'], mw['p_wing'] - 0.05, mw['trap'] + 0.5, t0 + 1.0, t1), trapz('O2', ['X1', 'X4'], mw['trap'] - 0.15, t0, t1)] + passes('wtrap', 0, mw['p_wing'] + 0.1, t0, t1),
        pins([('X1', 'CHASER', W(21, 'chaser'), t1, 'gold'), ('X4', 'WING', W(21, 'wing', 1), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='OPTIONAL TRAP  ·  WING  ·  SLOW MOTION')
    t0 = cut['c6j']
    cut['c6o'] = c(23)
    t1 = cut['c6o']
    still('06-jobs', t0, t1, 'wtrap', mw['trap'] + 0.5, CAM_CLOSE,
          [trapz('O2', ['X1', 'X4'], 0, t0, t1), lanes('O2', [('O1', 'X1')], W(22, 'chaser'), t1)],
          pins([('X1', 'NO PASS BACK TO THE TOP', W(22, 'chaser'), t1, 'gold'), ('X4', 'NO BASELINE DRIVE', W(22, 'wing'), t1, 'gold')]))
    t0 = cut['c6o']
    cut['c6s'] = c(24)
    t1 = cut['c6s']
    seg('06-others', t0, t1, 'wtrap', mw['trap'] + 0.5, mw['skip'] - 0.1, CAM_MAIN,
        [trapz('O2', ['X1', 'X4'], 0, t0, t1), lanes('O2', [('O5', 'X3'), ('O4', 'X5'), ('O3', 'X2')], W(23, 'middle') - 0.1, t1)],
        seq([('X3', 'DENIES THE FLASH', W(23, 'middle'), t1, 'gold'), ('X5', 'DENIES THE CORNER', W(23, 'baseline'), t1, 'gold'),
             ('X2', 'THE INTERCEPTOR', W(23, 'left'), t1, 'gold')], hold=3.0))
    t0 = cut['c6s']
    cut['c6r'] = c(25)
    t1 = cut['c6r']
    seg('06-steal', t0, t1, 'wtrap', mw['skip'] - 0.7, mw['run'] + 1.1, CAM_MAIN,
        [trapz('O2', ['X1', 'X4'], 0, t0, t1, fade=mw['skip'] + 0.2), ring('X2', W(24, 'interceptor') - 0.2, t1, GOLD, 1.0, True),
         route('X2', mw['skip'], mw['steal_c'], t0 + 0.3, t1, GOLD, True)] + passes('wtrap', mw['skip'] - 0.1, 99, t0, t1),
        pins([('X2', 'READS THE EYES', W(24, 'reads') - 0.1, W(24, 'steals') - 0.1, 'gold'), ('X2', 'STEALS IT', W(24, 'steals') - 0.1, t1, 'gold')]), g=S(24) + 0.1, rate=0.9)
    item('badge', W(24, 'steals'), t1, text='TURNOVER')
    t0 = cut['c6r']
    cut['ch7'] = chc(26)
    t1 = cut['ch7']
    still('06-risk', t0, t1, 'wtrap', mw['skip'] - 0.3, CAM_PANEL,
          [space(-5.0, 7.0, S(25), t1, 1.0, RED), space(-6.6, 1.3, S(25) + 0.2, t1, 0.9, RED), trapz('O2', ['X1', 'X4'], 0, t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='The risk', items=[
        {'text': 'The weak side is thin', 'at': r3(W(25, 'weak') - 0.1), 'tone': 'white'},
        {'text': 'A quick, hard skip beats a slow trap', 'at': r3(W(25, 'quick') - 0.1)}])

    # ============================================================================ CH7 PROTECTING THE HIGH POST
    t0 = cut['ch7']
    chapter(7, t0)
    cut['c7d'] = c(27)
    t1 = cut['c7d']
    still('07-heart', t0, t1, 'hpgood', 0.0, CAM_HIGH, [ring('X3', S(26), t1, GOLD, 1.0, True), space(0.0, 5.3, S(26), t1, 1.1, GOLD), ftext('HIGH POST', 0.0, 4.4, S(26), t1, 0.45)],
          pins([('X3', 'OWNS IT', W(26, 'middle'), t1, 'gold')]))
    t0 = cut['c7d']
    cut['c7b'] = c(28)
    t1 = cut['c7b']
    seg('07-deny', t0, t1, 'hpgood', mhg['flash'] - 0.3, mhg['deny'] + 1.3, CAM_HIGH,
        [ring('X3', t0, t1, GOLD, 1.0, True), lanes('O2', [('O5', 'X3')], W(27, 'stands'), t1), route('O5', mhg['flash'], mhg['deny'] + 0.4, t0 + 0.4, t1, WHITE, True)],
        pins([('X3', 'BETWEEN BALL AND FLASH', W(27, 'stands'), t1, 'gold')]))
    item('caption', W(27, 'No'), t1 + 0.1, text='NO EASY PASS INTO THE MIDDLE')
    t0 = cut['c7b']
    cut['c7i'] = c(29)
    t1 = cut['c7i']
    seg('07-beaten', t0, t1, 'hpbad', mhb['p_wing'] - 0.2, mhb['shot_in'] + 0.3, CAM_MAIN,
        [ring('X3', W(28, 'watches') - 0.3, t1, RED, 0.9), trapz('O2', ['X1', 'X4'], mhb['p_wing_c'] + 0.6, t0, t1, fade=mhb['p_flash'] + 0.1)] + passes('hpbad', 0, 99, t0, t1),
        pins([('X3', 'WATCHES THE BALL', W(28, 'watches') - 0.1, W(28, 'trap') - 0.1, 'red'), ('O5', 'OPEN', W(28, 'flash') - 0.1, W(28, 'trap'), 'white')]))
    item('caption', W(28, 'trap'), t1 + 0.1, text='ONE PASS BEATS THE TRAP', sub='the defense is chasing', tone='red')
    t0 = cut['c7i']
    cut['ch8'] = chc(30)
    t1 = cut['ch8']
    seg('07-in', t0, t1, 'hpin', mhi['p_in'] - 0.5, mhi['p_out_c'] + 0.9, CAM_HIGH,
        [prev(DEF, mhi['p_in'] - 0.05, mhi['dig'] + 0.3, W(29, 'chaser'), t1)] + passes('hpin', 0, 99, t0, t1),
        seq([('X3', 'PLAYS IT', W(29, 'middle'), t1, 'gold'), ('X1', 'DIGS FROM BEHIND', W(29, 'chaser'), t1, 'gold'), ('X2', 'PINCH', W(29, 'wings'), t1, 'gold'),
             ('X4', 'PINCH', W(29, 'wings') + 0.1, t1, 'gold'), ('X5', 'HOLDS THE RIM', W(29, 'baseline'), t1, 'gold')], hold=3.0), g=W(29, 'in') - 0.4, rate=0.66)
    item('badge', S(29), t1, text='IF THE BALL GETS IN')

    # ============================================================================ CH8 DEFENDING SKIP PASSES
    t0 = cut['ch8']
    chapter(8, t0)
    cut['c8w'] = c(31)
    t1 = cut['c8w']
    still('08-skip', t0, t1, 'skipw', 0.0, CAM_MAIN, [lanes('O2', [('O3', None), ('O5', None)], S(30), t1)])
    item('caption', S(30), t1 + 0.1, text='THE NATURAL ANSWER', sub='skip passes over the zone')
    t0 = cut['c8w']
    cut['c8c'] = c(32)
    t1 = cut['c8c']
    seg('08-wing', t0, t1, 'skipw', msw['p_skip'] - 0.3, msw['p_back_c'] + 0.8, CAM_MAIN,
        [prev(DEF, msw['p_skip'] - 0.05, msw['p_skip_c'] + 0.8, W(31, 'everyone') - 0.3, t1), ring('X2', W(31, 'left'), t1, GOLD, 1.0, True)] + passes('skipw', 0, 99, t0, t1),
        pins([('X2', 'ALREADY INSIDE', W(31, 'already') - 0.1, W(31, 'closes') - 0.1, 'gold'), ('X2', 'CLOSES OUT SHORT', W(31, 'closes') - 0.1, t1, 'gold')]), g=W(31, 'left') - 0.2, rate=0.7)
    item('caption', W(31, 'everyone'), t1 + 0.1, text='EVERYONE SLIDES')
    t0 = cut['c8c']
    cut['c8s'] = c('32+1')
    t1 = cut['c8s']
    # V5: the corner read now ends on X5's arrival; the stunt of the near wing is explained in the slow replay that follows
    seg('08-corner', t0, t1, 'skipcgood', msg['windup'] - 0.4, msg['arrive'] + 0.8, CAM_MAIN,
        [ring('X5', W(32, 'baseline') - 0.2, t1, GOLD, 1.0, True), route('X5', msg['windup'], msg['arrive'], W(32, 'sprints') - 0.3, t1, GOLD, True)] + passes('skipcgood', 0, msg['p_skip'] + 0.1, t0, t1),
        pins([('X5', 'SPRINTS THE BASELINE', W(32, 'sprints') - 0.1, W(32, 'arrives') - 0.1, 'gold'), ('X5', 'HIGH HANDS', W(32, 'arrives'), t1, 'gold')]), g=W(32, 'baseline') - 0.5, rate=1.0)
    # ---- V5 (owner 20 Dec 2026): skip straight to the corner = the near (left) wing STUNTS (a short fake of help at the
    # catcher, hands up, the shooter hesitates), X5 makes the real CLOSEOUT, the wing recovers to his own area.
    # Indicators: STUNT = white dashed out-and-back path + white pin; CLOSEOUT = gold solid path + gold pin (the same
    # colour language as the rest of the lesson: gold = the defender doing the teaching point)
    A, B, Cc = '32+1', '32+2', '32+3'
    t0 = cut['c8s']
    cut['c8v'] = c(Cc)
    t1 = cut['c8v']
    cc = msg['p_skip_c']
    rm = [(t0, msg['p_skip'] - 0.35), (S(A) + 0.2, msg['p_skip'] - 0.3), (W(A, 'fakes'), cc - 0.4), (W(A, 'hands'), cc + 0.02),
          (W(B, 'baseline'), msg['arrive']), (W(B, 'goes') - 0.1, msg['arrive'] + 0.08), (W(B, 'area') + 0.5, msg['recover'] + 0.15),
          (t1, msg['recover'] + 0.3)]
    add('08-stunt', t0, 'skipcgood', RM(t0, t1, rm), [key(t0, CAM_CLOSE_L), key(t1, push(CAM_CLOSE_L, 0.97), 'linear')],
        markers(t0, t1) + passes('skipcgood', 0, msg['p_skip'] + 0.1, t0, W(A, 'shooter'))
        + [route('X2', msg['p_skip'] + 0.1, msg['recover'], S(A), t1, WHITE, True),
           {**route('X5', msg['windup'], msg['arrive'], W(A, 'hands'), t1, GOLD, False), 'consume': False},   # the whole closeout path, solid gold
           ring('O5', W(A, 'shooter'), W(B, 'there'), WHITE, 0.9)],
        pins([('X2', 'NEAR WING', S(A), W(A, 'fakes') - 0.15, 'white'), ('X2', 'STUNT · FAKE HELP', W(A, 'fakes') - 0.1, W(B, 'goes') - 0.15, 'white'),
              ('X5', 'CLOSEOUT', W(B, 'baseline') - 0.1, t1, 'gold'), ('X2', 'BACK TO HIS AREA', W(B, 'goes') - 0.1, t1, 'white')]))
    item('badge', t0 + 0.05, t1, text='SLOW MOTION')
    item('caption', W(A, 'shooter'), S(B) - 0.1, text='ONE STEP · HANDS UP')
    item('caption', S(B), W(B, 'goes') - 0.1, text='THE SHOOTER HESITATES', sub='time for the baseline defender')
    item('caption', W(B, 'goes'), t1 + 0.1, text='THE WING RECOVERS')
    t0 = cut['c8v']
    cut['c8l'] = c(33)
    t1 = cut['c8l']
    pv = msg['p_skip'] + 0.05
    still('08-stuntvs', t0, t1, 'skipcgood', pv, CAM_PANEL,
          [route('X2', pv, msg['recover'], t0, t1, WHITE, True), {**route('X5', msg['windup'], msg['arrive'], t0, t1, GOLD, False), 'consume': False}],
          pins([('X2', 'STUNT = FAKE', W(Cc, 'stunt') - 0.1, t1, 'white'), ('X5', 'CLOSEOUT = REAL', W(Cc, 'closeout') - 0.1, t1, 'gold')]))
    item('point', t0 + 0.1, t1 + 0.3, heading='Skip to the corner', items=[
        {'text': 'Stunt: near wing, one step, back', 'at': r3(W(Cc, 'stunt') - 0.1), 'tone': 'white'},
        {'text': 'Closeout: the baseline defender', 'at': r3(W(Cc, 'closeout') - 0.1)}])
    t0 = cut['c8l']
    cut['c8r'] = c(34)
    t1 = cut['c8r']
    seg('08-late', t0, t1, 'skipclate', msl['p_skip'] - 0.3, msl['shot_in'] + 0.3, CAM_MAIN,
        [ring('X5', S(33), t1, RED, 0.9)] + passes('skipclate', 0, 99, t0, t1), pins([('X5', 'LATE', S(33), t1, 'red')]))
    item('caption', W(33, 'open'), t1 + 0.1, text='AN OPEN THREE', sub='the weakness the offense is hunting', tone='red')
    t0 = cut['c8r']
    cut['ch9'] = chc(35)
    t1 = cut['ch9']
    still('08-rule', t0, t1, 'skipcgood', msg['p_skip'] + 0.7, CAM_PANEL, [ring('X5', t0, t1, GOLD, 1.0)] + passes('skipcgood', 0, msg['p_skip'] + 0.1, t0, t1))
    item('point', t0 + 0.1, t1 + 0.3, heading='Skip passes', items=[
        {'text': 'Move while the ball is in the air', 'at': r3(S(34))}, {'text': 'Read the passer', 'at': r3(W(34, 'Read') - 0.1)},
        {'text': 'Leave early', 'at': r3(W(34, 'leave') - 0.1)}])

    # ============================================================================ CH9 DEFENSIVE REBOUNDING
    t0 = cut['ch9']
    chapter(9, t0)
    cut['c9b'] = c(36)
    t1 = cut['c9b']
    seg('09-price', t0, t1, 'reb', 0.0, mr['p_out_c'] + 0.3, CAM_PANEL, [ring('X1', W(35, 'After'), t1, WHITE, 0.95), ring('X4', W(35, 'After'), t1, WHITE, 0.95)]
        + passes('reb', 0, 99, t0, t1), g=W(35, 'After'), rate=0.76)
    item('point', t0 + 0.1, t1 + 0.3, heading='The price', items=[
        {'text': 'Rebounding', 'at': r3(S(35))}, {'text': 'After a trap: out of position', 'at': r3(W(35, 'After') - 0.1), 'tone': 'white'}])
    t0 = cut['c9b']
    cut['c9l'] = c(37)
    t1 = cut['c9l']
    seg('09-box', t0, t1, 'reb', mr['miss'] - 0.2, mr['rim'] + 0.2, CAM_MAIN,
        [cov('X5', 'O5', W(36, 'baseline'), t1, GOLD), cov('X3', 'O2', W(36, 'middle'), t1, GOLD), cov('X4', 'O4', W(36, 'weakside'), t1, GOLD), cov('X2', 'O3', W(36, 'weakside') + 0.2, t1, GOLD)],
        pins([('X5', 'INSIDE', W(36, 'baseline'), t1, 'gold'), ('X3', 'INSIDE', W(36, 'middle'), t1, 'gold'), ('X4', 'WEAK SIDE · BOX OUT', W(36, 'weakside'), t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='SLOW MOTION')
    item('caption', S(36), W(36, 'In') - 0.1, text='FIND THE MOST DANGEROUS REBOUNDER', sub='make contact first')
    item('caption', W(36, 'In'), t1 + 0.1, text='IN THIS ROTATION', sub='baseline + middle inside · weak-side wing crashes')
    t0 = cut['c9l']
    cut['c9o'] = c(38)
    t1 = cut['c9o']
    seg('09-long', t0, t1, 'reb', mr['rim'] - 0.1, mr['reb'] + 0.4, CAM_MAIN, [ring('X1', S(37), t1, GOLD, 1.0, True)],
        pins([('X1', 'LONG REBOUND', S(37), t1, 'gold')]))
    t0 = cut['c9o']
    cut['ch10'] = chc(39)
    t1 = cut['ch10']
    seg('09-outlet', t0, t1, 'reb', mr['reb'] + 0.2, PL['reb']['duration'] - 1.0, CAM_MAIN, passes('reb', mr['reb'], 99, t0, t1),
        pins([('X1', 'SECURE IT', W(38, 'Secure') - 0.1, W(38, 'outlet') - 0.1, 'gold'), ('X2', 'OUTLET · RUN', W(38, 'outlet') - 0.1, t1, 'gold')]), rate=1.0, lead=0.3,
        cm1=CAM_OUTLET)      # V3 C-013-3: eases from the main framing to the outlet framing as the ball goes up the floor
    item('caption', S(38), W(38, 'Secure') - 0.1, text='THE STOP ENDS WITH THE BALL')
    item('caption', W(38, 'Secure'), t1 + 0.1, text='SECURE · OUTLET · RUN')

    # ============================================================================ CH10 COMMON MISTAKES
    t0 = cut['ch10']
    chapter(10, t0, W(39, 'A') - 0.1)
    # (line, word index ending the WRONG part, bad play, bad from, bad to, good play, good from, good to, bad label, good label, red ring, gold ring, cam)
    MIS = [
        (39, 10, 'static', mst['p_wing'] - 0.3, mst['shot_in'] + 0.2, 'rot', m['p_wing'] - 0.3, m['p_wing_c'] + 1.2, 'A STATIC ZONE', 'MOVE ON THE PASS', 'X4', 'X4', CAM_MAIN),
        (40, 14, 'trapsoft', ms['p_corner'] - 0.2, ms['layup_in'] + 0.2, 'ctrap', mc['p_corner'] - 0.2, mc['trap'] + 1.0, 'A SOFT TRAP', 'CLOSE THE GAP', 'X4', 'X4', CAM_CLOSE),
        (41, 11, 'hpbad', mhb['p_wing'] - 0.2, mhb['p_flash_c'] + 0.6, 'hpgood', mhg['flash'] - 0.2, mhg['deny'] + 1.0, 'THE MIDDLE WATCHES THE BALL', 'SEE BALL AND CUTTER', 'X3', 'X3', CAM_MAIN),
        (42, 11, 'skipclate', msl['p_skip'] - 0.2, msl['shot_in'] + 0.2, 'skipcgood', msg['windup'] - 0.2, msg['arrive'] + 0.6, 'THE BASELINE STAYS HOME', 'LEAVE ON THE PASS', 'X5', 'X5', CAM_MAIN),
        (43, 7, 'rebbad', mrb['miss'] - 0.2, mrb['second_in'] + 0.2, 'reb', mr['miss'] - 0.1, mr['reb'] + 0.15, 'NO BOX-OUT', 'FIND A BODY', 'O5', 'X5', CAM_MAIN),
    ]
    cut['m1'] = r3(W(39, 'A') - 0.15)
    for i, (k, wi, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg, cm) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(max(L[k][wi]['end'] + 0.6, L[k][wi + 1]['start'] - 0.4))
        b = c(k + 1) if k < 43 else chc(44)
        cut[f'm{i + 2}' if k < 43 else 'ch11'] = b
        seg(f'10-m{i + 1}-bad', a, split, pb, b0, b1, cm, passes(pb, b0 - 0.1, 99, a, split) + ([ring(rb, a + 0.4, split, RED, 0.9)] if rb else []), lead=0.1)
        seg(f'10-m{i + 1}-good', split, b, pg, g0, g1, cm, passes(pg, g0 - 0.1, 99, split, b) + ([ring(rg, split + 0.3, b, GOLD, 1.0, True)] if rg else []), lead=0.1)
        item('verdict', a + 0.05, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', a + 0.35, split, text=lb, tone='red')
        item('verdict', split + 0.05, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', split + 0.35, b, text=lg)

    # =========================================================================================== CH11 KEY TAKEAWAYS + END
    t0 = cut['ch11']
    chapter(11, t0)
    cut['outro'] = r3(S(45) - 0.35)
    t1 = cut['outro']
    p0s = m['p_wing'] - 0.4
    add('11-summary', t0, 'rot', RM(t0, t1, [(t0, p0s)] + play_at(t0 + 0.9, p0s, min(PL['rot']['duration'], p0s + (t1 - t0 - 0.9) * 0.5), 0.5)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links(t0, t1, hull=True)])
    item('summary', S(44) - 0.2, t1 + 0.4, heading='THE 1-3-1 ZONE DEFENSE', items=[
        {'text': 'PRESSURE THE BALL', 'at': r3(W(44, 'Pressure') - 0.1)}, {'text': 'CONTAIN FIRST · TRAP BY CHOICE', 'at': r3(W(44, 'Contain') - 0.1)},
        {'text': 'DENY THE MIDDLE', 'at': r3(W(44, 'Deny') - 0.1)}, {'text': 'COVER BOTH CORNERS FROM THE BASELINE', 'at': r3(W(44, 'Cover') - 0.1)},
        {'text': 'FLY ON THE SKIP', 'at': r3(W(44, 'Fly') - 0.1)}, {'text': 'FINISH WITH THE REBOUND', 'at': r3(W(44, 'Finish') - 0.1)}])
    add('12-end', t1, 'rot', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [0.0] + [cut[f'ch{n}'] for n in range(2, NCH + 1)] + [cut['outro']]
    for n in range(1, NCH + 1):
        item('tag', max(CH_END.get(n, S(FIRST[n])) - 0.2, 0.0 if n > 1 else W(0, 'Pressure')), chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', W(0, 'Pressure') + 0.3, cut['outro'])
    item('bug', W(0, 'Pressure') + 0.4, cut['outro'])
    item('progress', W(0, 'Pressure'), cut['outro'], marks=[r3(x) for x in chs[1:NCH]], end=r3(cut['outro']))
    # (V3, audit SYS-7) reading time: words / 3.3 + 0.6 s for every caption / point list; a short one is extended up to
    # the next item of the same type ('from' never moves: it is anchored to the voice); still short -> reported
    def _words(it):
        t = ' '.join([it.get('text', ''), it.get('sub', ''), it.get('heading', '')] + [x['text'] for x in it.get('items', [])])
        return len(t.split())
    READ_SHORT = []
    for typ in ('caption', 'point'):
        its = sorted([it for it in learn if it['type'] == typ], key=lambda it: it['from'])
        for k, it in enumerate(its):
            start = max([it['from']] + [x['at'] for x in it.get('items', [])][-1:])
            nw = _words(it) if typ == 'caption' else len(it['items'][-1]['text'].split()) + (len(it['heading'].split()) if len(it['items']) == 1 else 0)
            need = r3(nw / 3.3 + 0.6)
            lim = its[k + 1]['from'] - 0.1 if k + 1 < len(its) else END
            if it['to'] - start < need:
                it['to'] = r3(min(lim, start + need))
            if it['to'] - start < need - 1e-3:
                READ_SHORT.append((typ, r3(it['from']), r3(it['to'] - start), need, it.get('text') or it.get('heading')))
    shots.sort(key=lambda s: s['at'])
    for a_, b_ in zip(shots, shots[1:]):
        assert b_['at'] > a_['at'], ('shot order', a_['id'], b_['id'])

    ep = {'id': 'e2al-013-1-3-1-zone-defense', 'title': 'E2A LEARN 013 - The 1-3-1 Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'read_short': READ_SHORT, 'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'CLOSE': CAM_CLOSE, 'CLOSE_L': CAM_CLOSE_L, 'HIGH': CAM_HIGH, 'SUM': CAM_SUM, 'OUTLET': CAM_OUTLET}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al013.fit.words.json'))
    ap.add_argument('--voice', default='e2al013/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'lag': meta['lag'], 'chapters': meta['chapters']}, indent=0))
