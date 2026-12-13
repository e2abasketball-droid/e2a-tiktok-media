#!/usr/bin/env python3
"""E2A LEARN 039 - Zone Overload Offense (E2AL-039). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps), same
architecture as E2AL-001/008/013/014/029: Tactical3D (court, players, ball, 3D telestration) + the E2A Learn graphic layer.
Offensive perspective: an overload is valuable only when every player is a separate, credible threat; the floor shows the
overloaded area (respMap), the defender who has two jobs (pins / rings), the job he left (open spaces), traps (trapZone),
passing lanes, red = mistakes, MISTAKE #N / CORRECT EXECUTION verdicts. Local numbers ("2 THREATS · 1 DEFENDER") only
where they are true at that moment on the floor.

Audio-first: every cut, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-039/e2al039.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-039/plays.py -> tactical/plays/e2al39-*.json (validate.py, validate_zscreen.py, test-play.mts,
ball audits).

  python3 learn/episodes/E2AL-039/_gen-e2al039.py --voice e2al039/mix.final.wav --out /tmp/e2al39/props.json [--meta M.json]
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
PL = {k[len('e2al39-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding offensive overloads', 'Creating multiple simultaneous threats', 'Overloading a 2-3 zone',
            'Overloading a 3-2 zone', 'Overloading a 1-3-1 zone', 'Dynamic overloads', 'Using the overload as a decoy',
            'Reading defensive adjustments', 'Common mistakes', 'Complete game situations']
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


def area(x0, x1, y0, y1, label, fr, to, color=GOLD, at=0.15, op=None, lab=None):
    """highlighted floor area (coach frame box) with a plated label: the overloaded side, the weak side, the bottom line"""
    z = {'id': label or 'A', 'rect': [r3(-(x0 + x1) / 2), r3((y0 + y1) / 2), r3(abs(x1 - x0)), r3(abs(y1 - y0))], 'color': color, 'at': at}
    if label:
        z['label'] = label
        z['labelAt'] = list(lab) if lab else [r3(-(x0 + x1) / 2), r3(max(y0, y1) - 0.55)]
    if op is not None:
        z['opacity'] = op
    return {'type': 'respMap', 'zones': [z], 'from': fr, 'to': to}


OVL_AREA = lambda fr, to, label='OVERLOAD', color=GOLD: area(2.2, 7.4, 0.15, 7.9, label, fr, to, color)
WEAK_AREA = lambda fr, to, label='WEAK SIDE': area(-7.4, -2.2, 0.15, 7.9, label, fr, to, WHITE)
trapz = lambda ball, ds, on, fr, to, fade=None: {'type': 'trapZone', 'ball': ball, 'defenders': ds, 'on': r3(on), **({'fadeAt': r3(fade)} if fade else {}), 'from': fr, 'to': to}
deny = lambda src, lanes, fr, to: {'type': 'laneDeny', 'src': src, 'lanes': lanes, 'from': fr, 'to': to}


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
                nb = min(b, specs[i + 1][2] + hold)
                if hold < 0:     # V2: end before the next pin, but keep each pin readable for >= 1.2 s (or to its own end)
                    nb = max(nb, min(b, a + 1.2))
                b = nb
            out.append((p, txt, a, b, tone))
        return pins(out)
    c = lambda k, lead=0.25: r3(S(k) - lead)                  # cut inside a chapter: just before line k
    chc = lambda k: r3(Ee(k - 1) + 0.35)                      # chapter cut: in the pause before the chapter's first line
    FIRST = {1: 0, 2: 5, 3: 9, 4: 16, 5: 20, 6: 25, 7: 30, 8: 34, 9: 40, 10: 47}
    SUBS = {1: 'separate, credible threats', 2: 'make one defender choose', 3: 'read who moved', 4: 'attack the bottom line',
            5: 'the baseline defender is the target', 6: 'change the picture', 7: 'load one side, score on the other',
            8: 'every adjustment opens a door', 9: 'wrong, then right', 10: 'game speed, then analysis'}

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

    mp1, mco, mhl, mpe, mrv, mdr = M['p1'], M['corner'], M['hilo'], M['pen'], M['rev'], M['drive']
    m32, m131, mtr, mdy = M['o32'], M['o131'], M['trap'], M['dyn']
    SET = mp1['set']
    ps = lambda specs, hold=-0.15: seq(specs, hold)        # V2 (C-039-3, V-LABEL-COVER): a pin ends before the next one starts (was +0.3 s overlap)

    # ===================================================================================== CH1 UNDERSTANDING OVERLOADS
    t0 = 0.0
    cut['c1b'] = c(1)
    t1 = cut['c1b']
    hk = W(0, 'More')
    add('01-intro', t0, 'p1', RM(t0, t1, [(t0, SET)]), [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(hk - 0.4, t1) + [links('23', hk - 0.2, t1), OVL_AREA(hk, t1, 'MORE THREATS THAN DEFENDERS CAN GUARD')])
    item('intro', 0, hk - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['ZONE OVERLOAD', 'OFFENSE'],
         sub='A coaching masterclass: create, recognize and keep local advantages against 2-3, 3-2 and 1-3-1 zones.', code='E2AL-039')
    t0 = cut['c1b']
    cut['c1c'] = c(2)
    t1 = cut['c1c']
    g = W(1, 'Put') - 0.2
    seg('01-choose', t0, t1, 'p1', mp1['p_corner'] - 0.5, mp1['p_corner_c'] + 0.35, CAM_CLOSE,
        [links('23', t0, t1), ring('X4', W(1, 'two'), t1, GOLD, 1.0, True), space(6.85, 1.25, W(1, 'real'), t1, 0.75, GOLD),
         space(4.0, 0.9, W(1, 'real'), t1, 0.75, GOLD)] + passes('p1', mp1['p_corner'] - 0.1, mp1['p_corner'] + 0.1, t0, t1),
        ps([('X4', 'TWO THREATS · ONE DEFENDER', W(1, 'threats'), t1, 'gold'), ('X4', 'HE HAS TO CHOOSE', W(1, 'choose') - 0.2, t1, 'gold')]), g=g, rate=0.55)
    item('caption', S(1), W(1, 'Put') - 0.1, text='A ZONE GUARDS AREAS')
    item('caption', W(1, 'Put'), t1 + 0.1, text='TWO REAL THREATS IN ONE AREA')
    t0 = cut['c1c']
    cut['c1d'] = c(3)
    t1 = cut['c1d']
    mcg = M['cong']
    seg('01-cong', t0, t1, 'cong', 0.2, mcg['stuck'] + 0.6, CAM_CLOSE,
        [band(['O3', 'O4', 'O5'], W(2, 'Three'), t1, RED, 0.22), ring('X4', W(2, 'One', 0), t1, RED, 1.0)] + passes('cong', 0, 99, t0, t1),
        ps([('X4', 'GUARDS ALL THREE', W(2, 'guards'), t1, 'red')]))
    item('caption', S(2), W(2, 'Three') - 0.1, text='MORE PLAYERS IS NOT AN OVERLOAD')
    item('caption', W(2, 'Three'), t1 + 0.1, text='THREE IN ONE CORNER = CONGESTION', tone='red')
    t0 = cut['c1d']
    cut['c1e'] = c(4)
    t1 = cut['c1e']
    mti = M['tight']
    seg('01-tight', t0, t1, 'tight', mti['p_wing'] - 0.2, mti['stuck'] + 0.3, CAM_CLOSE,
        [band(['O2', 'O4'], S(3) + 0.3, t1, RED, 0.22), ring('X4', W(3, 'One'), t1, RED, 1.0)] + passes('tight', 0, 99, t0, t1),
        ps([('X4', 'ONE CLOSEOUT · BOTH COVERED', W(3, 'One'), t1, 'red')]))
    item('caption', S(3), t1 + 0.1, text='WING AND CORNER TOO CLOSE = BAD SPACING', tone='red')
    t0 = cut['c1e']
    cut['ch2'] = chc(5)
    t1 = cut['ch2']
    still('01-rule', t0, t1, 'p1', SET, CAM_MAIN, [links('23', t0, t1)])
    item('diagram', t0 + 0.05, t1 + 0.3, heading='OVERLOAD  ·  POOR SPACING  ·  CONGESTION', panels=[
        {'play': 'p1', 't0': 0.5, 't1': mp1['p_short_c'] + 0.3, 'label': 'EFFECTIVE OVERLOAD', 'sub': 'separate, credible threats', 'tone': 'gold', 'ring': ['X4'], 'trail': 1.2},
        {'play': 'tight', 't0': 0.5, 't1': mti['stuck'], 'label': 'POOR SPACING', 'sub': 'one closeout covers two', 'tone': 'red', 'ring': ['X4'], 'trail': 1.2},
        {'play': 'cong', 't0': 0.5, 't1': mcg['stuck'], 'label': 'CONGESTION', 'sub': 'one defender guards three', 'tone': 'red', 'ring': ['X4'], 'trail': 1.2}],
        note='A SHOOTER · A PASSER · A FINISHER', noteSub='if he is not a threat, he is not part of the overload', noteAge=r3(W(4, 'shooter') - 0.1 - t0))

    # ===================================================================================== CH2 SIMULTANEOUS THREATS
    t0 = cut['ch2']
    chapter(2, t0)
    cut['c2b'] = c(6)
    t1 = cut['c2b']
    g = W(5, 'Ball') - 0.6
    seg('02-struct', t0, t1, 'p1', mp1['p_wing'] - 0.4, SET + 0.4, CAM_MAIN,
        [links('23', t0, t1)] + passes('p1', 0, mp1['p_wing'] + 0.1, t0, t1),
        ps([('O2', 'BALL · WING', W(5, 'Ball'), t1, 'gold'), ('O4', 'CORNER SHOOTER', W(5, 'shooter'), t1, 'gold'),
            ('O5', 'SHORT CORNER', W(5, 'big'), t1, 'gold'), ('O3', 'HIGH POST', W(5, 'Support'), t1, 'gold'),
            ('O1', 'WEAK-SIDE SHOOTER', W(5, 'shooter', 1), t1, 'white')]), g=g, rate=0.6)
    t0 = cut['c2b']
    cut['c2c'] = c(7)
    t1 = cut['c2c']
    still('02-four', t0, t1, 'p1', SET, CAM_MAIN,
          [links('23', t0, t1), OVL_AREA(S(6), t1, 'FOUR THREATS')] + [ring(o, S(6) + 0.1 * i, W(6, 'Each'), GOLD, 0.9) for i, o in enumerate(['O2', 'O4', 'O5', 'O3'])] +
          [ring(x, W(6, 'two'), t1, WHITE, 1.0, True) for x in ('X4', 'X5')],
          ps([('X4', 'TWO JOBS', W(6, 'two'), t1, 'gold'), ('X5', 'TWO JOBS', W(6, 'two'), t1, 'gold')], hold=99))
    item('caption', S(6), t1 + 0.1, text='FOUR THREATS ON ONE SIDE', sub='each defender in that area has two jobs')
    t0 = cut['c2c']
    cut['c2d'] = c(8)
    t1 = cut['c2d']
    still('02-jobs', t0, t1, 'p1', SET, CAM_CLOSE,
          [links('23', t0, t1), space(6.85, 1.25, W(7, 'corner'), W(7, 'middle'), 0.75, GOLD), space(4.0, 0.9, W(7, 'short'), t1, 0.75, GOLD),
           space(1.45, 6.05, W(7, 'high'), t1, 0.75, GOLD), ring('X4', S(7), W(7, 'middle'), GOLD, 1.0, True), ring('X5', W(7, 'middle'), t1, GOLD, 1.0, True)],
          ps([('X4', 'CORNER OR SHORT CORNER?', S(7) + 0.1, W(7, 'middle') - 0.1, 'gold'), ('X5', 'SHORT CORNER OR HIGH POST?', W(7, 'middle'), t1, 'gold')]))
    t0 = cut['c2d']
    cut['ch3'] = chc(9)
    t1 = cut['ch3']
    g = t0 + 0.15
    seg('02-left', t0, t1, 'p1', mp1['p_corner_c'] - 0.3, mp1['layup_in'] + 0.2, CAM_CLOSE,
        [links('23', t0, W(8, 'Then')), ring('X4', S(8), t1, GOLD, 1.0), space(4.0, 0.9, W(8, 'job'), t1, 0.8, GOLD)] + passes('p1', mp1['p_corner'] - 0.1, 99, t0, t1),
        ps([('X4', 'HE CHOSE THE CORNER', W(8, 'choose') - 0.1, W(8, 'job') - 0.1, 'white'), ('O5', 'THE JOB HE LEFT', W(8, 'job'), t1, 'gold')]), g=g, rate=0.85)
    item('caption', S(8), W(8, 'Then') - 0.1, text='MAKE HIM CHOOSE')
    item('caption', W(8, 'Then'), t1 + 0.1, text='THE PASS GOES TO THE JOB HE LEFT')

    # ===================================================================================== CH3 OVERLOADING A 2-3
    t0 = cut['ch3']
    chapter(3, t0)
    cut['c3b'] = c(10)
    t1 = cut['c3b']
    g = W(9, 'Ball') - 0.5
    seg('03-wing', t0, t1, 'p1', mp1['p_wing'] - 0.3, SET + 0.2, CAM_MAIN,
        [links('23', t0, t1)] + passes('p1', 0, mp1['p_wing'] + 0.1, t0, t1),
        ps([('X2', 'TOP DEFENDER CLOSES OUT', W(9, 'top') - 0.1, t1, 'white')]), g=g, rate=0.7)
    item('caption', S(9), t1 + 0.1, text='2-3 ZONE · STRONG-SIDE OVERLOAD')
    READS = [
        (10, 'p1', mp1['p_corner'] - 0.2, mp1['layup_in'] + 0.1, 'READ 1 · SHORT CORNER', CAM_CLOSE,
         [('X4', 'RUNS OUT', 'runs', 'white'), ('O5', 'OPEN BEHIND HIM', 'short', 'gold')]),
        (11, 'corner', 0.55, mco['shot_in'] + 0.05, 'READ 2 · CORNER SHOT', CAM_CLOSE,
         [('X4', 'STAYS HOME', 'stays', 'white'), ('O4', 'CORNER SHOT', 'corner', 'gold')]),
        (12, 'hilo', 0.15, mhl['layup_in'] + 0.1, 'READ 3 · HIGH-LOW', CAM_CLOSE,
         [('X5', 'MIDDLE DROPS', 'drops', 'white'), ('O3', 'HIGH', 'paint', 'gold'), ('O5', 'LOW', 'highlow', 'gold')]),
        (13, 'pen', 0.2, mpe['shot_in'] + 0.05, 'READ 4 · PENETRATION', CAM_MAIN,
         [('X2', 'OVERPLAYS', 'overplays', 'white'), ('O2', 'THE GAP', 'gap', 'gold'), ('X1', 'COMMITS', 'commit', 'white'), ('O3', 'OPEN', 'commit', 'gold')]),
        (14, 'rev', 0.2, mrv['shot_in'] + 0.05, 'READ 5 · WEAK-SIDE REVERSAL', CAM_MAIN,
         [('X5', 'THE ZONE SLIDES', 'slides', 'white'), ('X3', 'ONE WEAK-SIDE DEFENDER', 'One', 'gold'), ('O1', 'A LONG WAY TO GO', 'long', 'gold')]),
    ]
    for k, play, p0, p1_, badge_, cm, specs in READS:
        a = cut[f'c3{"bcdef"[k - 10]}']
        nk = f'c3{"bcdefg"[k - 9]}'
        cut[nk] = c(k + 1)
        b = cut[nk]
        ov = [links('23', a, b)] + passes(play, p0 - 0.1, 99, a, b)
        if play == 'rev':
            ov += [route('X3', mrv['p_skip'], mrv['shot'], W(14, 'One'), b, WHITE, True), WEAK_AREA(W(14, 'reverse'), b, 'ONE DEFENDER')]
        if play == 'hilo':
            ov += [space(1.0, 2.2, W(12, 'paint'), b, 0.9, GOLD)]
        if play == 'pen':
            ov += [route('O2', mpe['drive'], mpe['p_kick'], W(13, 'gap'), b, GOLD, False)]
        if play == 'p1':
            ov += [ring('X4', W(10, 'runs') - 0.1, b, WHITE, 1.0)]
        sp = [(p, txt, W(k, w), b, tone) for p, txt, w, tone in specs]
        seg(f'03-r{k - 9}', a, b, play, p0, p1_, cm, ov, ps(sp))
        item('badge', a + 0.2, b, text=badge_)
    t0 = cut['c3g']
    cut['ch4'] = chc(16)
    t1 = cut['ch4']
    still('03-rule', t0, t1, 'p1', SET, CAM_PANEL, [links('23', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Five options vs a 2-3', items=[
        {'text': 'Short corner', 'at': r3(S(15))}, {'text': 'Corner shot', 'at': r3(S(15) + 0.3)}, {'text': 'High-low pass', 'at': r3(S(15) + 0.6)},
        {'text': 'Penetration', 'at': r3(S(15) + 0.9)}, {'text': 'Weak-side reversal', 'at': r3(S(15) + 1.2)},
        {'text': 'Read who moved · find the job he left', 'at': r3(W(15, 'Read') - 0.1), 'tone': 'white'}])

    # ===================================================================================== CH4 OVERLOADING A 3-2
    t0 = cut['ch4']
    chapter(4, t0)
    cut['c4b'] = c(17)
    t1 = cut['c4b']
    g = S(16) - 0.3
    seg('04-bottom', t0, t1, 'o32', m32['p_wing'] - 0.3, m32['set'] + 0.2, CAM_MAIN,
        [links('32', t0, t1), area(-7.4, 7.4, 0.15, 3.0, 'THE BOTTOM LINE', W(16, 'bottom') - 0.1, t1, WHITE)] + passes('o32', 0, m32['p_wing'] + 0.1, t0, t1),
        ps([('X4', 'PAINT', W(16, 'paint'), t1, 'white'), ('X5', 'BOTH CORNERS', W(16, 'corners'), t1, 'white')], hold=99), g=g, rate=0.7)
    item('caption', S(16), t1 + 0.1, text='3-2 ZONE · TWO DEFENDERS ON THE BOTTOM LINE')
    t0 = cut['c4b']
    cut['c4c'] = c(18)
    t1 = cut['c4c']
    still('04-fill', t0, t1, 'o32', m32['set'] + 0.3, CAM_CLOSE,
          [links('32', t0, t1), ring('O4', S(17), t1, GOLD, 0.9), ring('O5', W(17, 'short'), t1, GOLD, 0.9), ring('X5', W(17, 'ballside'), t1, WHITE, 1.0, True)],
          ps([('X5', '2 THREATS · 1 DEFENDER', W(17, 'cannot') - 0.1, t1, 'gold')]))
    t0 = cut['c4c']
    cut['c4d'] = c(19)
    t1 = cut['c4d']
    g = S(18) - 0.4
    seg('04-dive', t0, t1, 'o32', m32['p_corner'] - 0.25, m32['layup_in'] + 0.1, CAM_CLOSE,
        [links('32', t0, W(18, 'dives')), route('X4', m32['p_corner'], m32['p_corner_c'] + 0.6, W(18, 'slides'), t1, WHITE, True),
         route('O3', m32['p_corner'], m32['p_dive_c'], W(18, 'dives') - 0.2, t1, GOLD, False)] + passes('o32', m32['p_corner'] - 0.1, 99, t0, t1),
        ps([('X5', 'TO THE CORNER', W(18, 'goes'), t1, 'white'), ('X4', 'SLIDES ACROSS', W(18, 'slides'), t1, 'white'),
            ('O3', 'DIVES BEHIND HIM', W(18, 'dives'), t1, 'gold')]), g=g, rate=0.85)
    t0 = cut['c4d']
    cut['ch5'] = chc(20)
    t1 = cut['ch5']
    still('04-rule', t0, t1, 'o32', m32['gather'], CAM_PANEL, [links('32', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Adapt to the rotation', items=[
        {'text': 'Overload where the rotation is longest', 'at': r3(S(19))},
        {'text': 'Not where the defender already is', 'at': r3(W(19, 'not') - 0.1), 'tone': 'white'}])

    # ===================================================================================== CH5 OVERLOADING A 1-3-1
    t0 = cut['ch5']
    chapter(5, t0)
    cut['c5b'] = c(21)
    t1 = cut['c5b']
    still('05-target', t0, t1, 'o131', 0.3, CAM_MAIN, [links('131', t0, t1), {**RESP131_X5, 'from': W(20, 'baseline') - 0.2, 'to': t1}],
          ps([('X5', 'THE TARGET', W(20, 'target') - 0.1, t1, 'gold')]))
    item('caption', S(20), t1 + 0.1, text='1-3-1 ZONE · THE BASELINE DEFENDER OWNS BOTH CORNERS')
    t0 = cut['c5b']
    cut['c5c'] = c(22)
    t1 = cut['c5c']
    g = t0 + 0.15
    seg('05-short', t0, t1, 'o131', m131['p_corner'] - 0.3, m131['layup_in'] + 0.1, CAM_CLOSE,
        [links('131', t0, W(21, 'behind')), ring('X5', W(21, 'He'), t1, WHITE, 1.0), space(4.0, 0.9, W(21, 'behind'), t1, 0.8, GOLD)] + passes('o131', 0, 99, t0, t1),
        ps([('O2', 'WING', S(21), W(21, 'He'), 'gold'), ('O4', 'CORNER', W(21, 'corner'), W(21, 'He'), 'gold'), ('O5', 'SHORT CORNER', W(21, 'short'), W(21, 'He'), 'gold'),
            ('X5', 'TAKES THE CORNER', W(21, 'takes') - 0.1, t1, 'white'), ('O5', 'BEHIND HIM', W(21, 'behind') - 0.1, t1, 'gold')]), g=g, rate=0.8)
    t0 = cut['c5c']
    cut['c5d'] = c(23)
    t1 = cut['c5d']
    g = S(22) - 0.6
    seg('05-trap', t0, t1, 'trap', mtr['p_wing'] - 0.3, mtr['trap'] + 0.55, CAM_CLOSE,
        [links('131', t0, W(22, 'wing')), trapz('O2', ['X1', 'X4'], mtr['p_wing_c'] + 0.2, W(22, 'wing') - 0.2, t1)] + passes('trap', 0, mtr['p_wing'] + 0.1, t0, t1),
        ps([('X4', 'WING', W(22, 'wing'), t1, 'white'), ('X1', 'CHASER', W(22, 'chaser'), t1, 'white')], hold=99), g=g, rate=0.6)
    item('caption', S(22), t1 + 0.1, text='THE 1-3-1 TRAPS NEAR THE SIDELINE')
    t0 = cut['c5d']
    cut['c5e'] = c(24)
    t1 = cut['c5e']
    g = W(23, 'safe') - 0.4
    seg('05-out', t0, t1, 'trap', mtr['trap'] + 0.2, mtr['p_out_c'] + 0.4, CAM_CLOSE,
        [trapz('O2', ['X1', 'X4'], mtr['p_wing_c'] + 0.2, t0, t1, fade=mtr['p_out'] + 0.3), dash('O2', 'O5', mtr['trap'], mtr['trap'] + 0.01, W(23, 'short', 1) - 0.1, t1, GOLD)] +
        passes('trap', mtr['p_out'] - 0.1, mtr['p_out'] + 0.1, t0, t1),
        ps([('O2', 'KEEP IT ALIVE · NO LOB', S(23), W(23, 'safe') - 0.1, 'white'), ('O3', 'HIGH POST', W(23, 'high') - 0.1, t1, 'gold'),
            ('O5', 'SHORT CORNER', W(23, 'short', 1) - 0.1, t1, 'gold')]), g=g, rate=0.5)
    item('caption', S(23), W(23, 'safe') - 0.1, text='KEEP THE DRIBBLE · NO LOB', tone='red')
    item('caption', W(23, 'safe'), t1 + 0.1, text='THE SAFE PASS IS SHORT')
    t0 = cut['c5e']
    cut['ch6'] = chc(25)
    t1 = cut['ch6']
    still('05-rule', t0, t1, 'trap', mtr['p_out_c'] + 0.2, CAM_PANEL, [links('131', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Overload vs a 1-3-1', items=[
        {'text': 'A safe outlet first', 'at': r3(W(24, 'safe') - 0.1)}, {'text': 'Then the shot', 'at': r3(W(24, 'before') - 0.1), 'tone': 'white'}])

    # ===================================================================================== CH6 DYNAMIC OVERLOADS
    t0 = cut['ch6']
    chapter(6, t0)
    cut['c6b'] = c(26)
    t1 = cut['c6b']
    g = W(25, 'created') - 0.3
    seg('06-intro', t0, t1, 'dyn', mdy['p_wing'] - 0.4, mdy['p_wing_c'] + 0.3, CAM_MAIN, [links('23', t0, t1)] + passes('dyn', 0, mdy['p_wing'] + 0.1, t0, t1),
        g=g, rate=0.8)
    item('caption', S(25), t1 + 0.1, text='CREATED BY MOVEMENT', sub='after the zone has moved')
    t0 = cut['c6b']
    cut['c6c'] = c(27)
    t1 = cut['c6c']
    g = S(26) + 0.2
    seg('06-cut', t0, t1, 'dyn', mdy['cut'] - 0.15, mdy['cut'] + 3.0, CAM_MAIN,
        [links('23', t0, t1), route('O4', mdy['cut'], mdy['cut'] + 3.0, S(26) + 0.2, t1, GOLD, False), OVL_AREA(W(26, 'One'), t1, 'ONE MORE THREAT')],
        ps([('O4', 'BASELINE CUT', S(26) + 0.1, t1, 'gold')]), g=g, rate=1.0)
    t0 = cut['c6c']
    cut['c6d'] = c(28)
    t1 = cut['c6d']
    still('06-reloc', t0, t1, 'dyn', mdy['reloc'] + 1.6, CAM_MAIN,
          [links('23', t0, t1), route('O1', mdy['reloc'], mdy['reloc'] + 1.5, S(27), t1, GOLD, False), route('X1', mdy['flash'], mdy['flash'] + 1.4, W(27, 'helps') - 0.2, t1, WHITE, True),
           space(-2.7, 8.35, W(27, 'gap'), t1, 0.8, GOLD)],
          ps([('O1', 'RELOCATES INTO THE GAP', S(27) + 0.1, t1, 'gold'), ('X1', 'HELPS', W(27, 'helps') - 0.1, t1, 'white')]))
    t0 = cut['c6d']
    cut['c6e'] = c(29)
    t1 = cut['c6e']
    g = S(28) - 0.1
    seg('06-screen', t0, t1, 'dyn', mdy['flash'] - 0.1, mdy['shot_in'] + 0.1, CAM_MAIN,
        [links('23', t0, W(28, 'screen')), route('O3', mdy['flash'], mdy['flash'] + 1.3, S(28), t1, GOLD, False), scr('dyn', W(28, 'screen') - 0.1, t1)] +
        passes('dyn', mdy['p_corner'] - 0.1, 99, t0, t1),
        ps([('O3', 'HIGH-POST FLASH', S(28), W(28, 'ballside') - 0.1, 'gold'), ('O5', 'BALL-SIDE EXCHANGE', W(28, 'ballside') - 0.1, W(28, 'screen') - 0.1, 'gold'),
            ('O5', 'SCREEN THE LOW DEFENDER', W(28, 'screen') - 0.1, t1, 'gold'), ('O4', 'OPEN', W(28, 'shifts'), t1, 'gold')]), g=g, rate=0.85)
    t0 = cut['c6e']
    cut['ch7'] = chc(30)
    t1 = cut['ch7']
    still('06-rule', t0, t1, 'dyn', mdy['shot'], CAM_PANEL, [links('23', t0, t1), scr('dyn', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Change the picture', items=[
        {'text': 'The zone sets for what it sees', 'at': r3(S(29))}, {'text': 'Move after it settles', 'at': r3(W(29, 'Change') - 0.1), 'tone': 'white'}])

    # ===================================================================================== CH7 THE OVERLOAD AS A DECOY
    t0 = cut['ch7']
    chapter(7, t0)
    cut['c7b'] = c(31)
    t1 = cut['c7b']
    g = W(30, 'Load') - 0.3
    seg('07-load', t0, t1, 'rev', 0.0, mrv['shifted'] + 0.2, CAM_MAIN,
        [links('23', t0, t1), OVL_AREA(W(30, 'Load'), t1, 'LOAD ONE SIDE'), band(['X1', 'X2', 'X4', 'X5'], W(30, 'zone', 0) - 0.1, t1, WHITE, 0.16)],
        ps([('X5', 'THE ZONE LOADS WITH YOU', W(30, 'zone') - 0.1, t1, 'white')]), g=g, rate=0.7)
    item('caption', S(30), t1 + 0.1, text='THE OVERLOAD AS A DECOY')
    t0 = cut['c7b']
    cut['c7c'] = c(32)
    t1 = cut['c7c']
    g = W(31, 'Skip') - 0.2
    seg('07-skip', t0, t1, 'rev', mrv['shifted'], mrv['shot_in'], CAM_MAIN,
        [links('23', t0, W(31, 'Skip')), WEAK_AREA(S(31), t1, 'ONE DEFENDER · WHOLE WEAK SIDE')] + passes('rev', mrv['p_skip'] - 0.1, 99, t0, t1),
        ps([('X3', 'ALONE ON THE WEAK SIDE', S(31) + 0.2, t1, 'white')]))
    t0 = cut['c7c']
    cut['c7d'] = c(33)
    t1 = cut['c7d']
    g = S(32) - 0.3
    seg('07-attack', t0, t1, 'drive', mdr['p_skip_c'] - 0.2, mdr['shot_in'], CAM_MAIN,
        [route('X3', mdr['p_skip'], mdr['p_skip_c'] + 0.6, S(32), t1, WHITE, True), route('O1', mdr['drive'], mdr['shot'], W(32, 'drive') - 0.2, t1, GOLD, False)],
        ps([('X3', 'LONG CLOSEOUT', S(32) + 0.1, t1, 'white'), ('O1', 'DRIVE PAST IT', W(32, 'drive') - 0.1, t1, 'gold')]), g=g, rate=0.85)
    t0 = cut['c7d']
    cut['ch8'] = chc(34)
    t1 = cut['ch8']
    still('07-rule', t0, t1, 'rev', mrv['p_skip_c'], CAM_PANEL, [links('23', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Reverse the ball', items=[
        {'text': 'The zone loads your side', 'at': r3(S(33))}, {'text': 'The best shot is on the other side', 'at': r3(W(33, 'best') - 0.1)},
        {'text': 'Reverse before it recovers', 'at': r3(W(33, 'Reverse') - 0.1), 'tone': 'white'}])

    # ===================================================================================== CH8 READING ADJUSTMENTS
    t0 = cut['ch8']
    chapter(8, t0)
    mst = M['static']
    cut['c8b'] = c(35)
    t1 = cut['c8b']
    seg('08-intro', t0, t1, 'static', 0.2, mst['adjusted'] + 0.4, CAM_MAIN, [links('23', t0, t1)])
    item('caption', S(34), t1 + 0.1, text='GOOD ZONES ADJUST', sub='an overload is not automatic')
    ADJ = [
        (35, 'rev', mrv['shifted'] - 0.4, mrv['shot_in'], 'WEAK-SIDE ROTATION', [('X3', 'ROTATED OVER', 'rotates', 'white'), ('O1', 'THE SKIP', 'skip', 'gold')]),
        (36, 'dyn', mdy['screen'] - 0.5, mdy['shot_in'], 'STRONG-SIDE MATCHUP', [('X4', 'TOOK THE MATCHUP', 'match', 'white'), ('O5', 'SCREEN HIM', 'screen', 'gold')]),
        (37, 'hilo', 0.2, mhl['layup_in'], 'INTERIOR HELP', [('X5', 'HELPS LOW', 'helps', 'white'), ('O5', 'HIGH-LOW', 'highlow', 'gold')]),
        (38, 'trap', mtr['p_wing'] - 0.1, mtr['p_skip_c'] + 0.2, 'TRAP', [('X1', 'TRAP', 'trap', 'white'), ('O3', 'RELEASE', 'release', 'gold'), ('O1', 'WEAK SIDE', 'weak', 'gold')]),
    ]
    for i, (k, play, p0, p1_, name_, specs) in enumerate(ADJ):
        a = cut[f'c8{"bcde"[i]}']
        nk = f'c8{"cdef"[i]}' if k < 38 else 'c8f'
        cut[nk] = c(k + 1)
        b = cut[nk]
        ov = passes(play, p0 - 0.1, 99, a, b)
        ov += [links('131' if play == 'trap' else '23', a, b)]
        if play == 'dyn':
            ov += [scr('dyn', W(36, 'screen') - 0.1, b)]
        if play == 'trap':
            ov += [trapz('O2', ['X1', 'X4'], mtr['p_wing_c'] + 0.2, a, b, fade=mtr['p_out'] + 0.3)]
        sp = [(p, txt, W(k, w) - 0.1, b, tone) for p, txt, w, tone in specs]
        seg(f'08-a{i + 1}', a, b, play, p0, p1_, CAM_MAIN, ov, ps(sp))
        item('badge', a + 0.2, b, text=f'ADJUSTMENT {i + 1} · {name_}')
    t0 = cut['c8f']
    cut['ch9'] = chc(40)
    t1 = cut['ch9']
    still('08-rule', t0, t1, 'static', mst['adjusted'] + 0.3, CAM_PANEL, [links('23', t0, t1)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Every adjustment', items=[
        {'text': 'Closes one door', 'at': r3(W(39, 'closes') - 0.1)}, {'text': 'Opens another', 'at': r3(W(39, 'opens') - 0.1), 'tone': 'white'}])

    # ===================================================================================== CH9 COMMON MISTAKES
    t0 = cut['ch9']
    chapter(9, t0, W(40, 'one') - 0.1)
    ml_, mtg, mde, mnt, mfo, mnr = M['lane'], M['tight'], M['dead'], M['nothreat'], M['force'], M['norev']
    # (line, word index ending the WRONG part, bad play, bad from, bad to, good play, good from, good to, bad label, good label, red ring, gold ring)
    MIS = [
        (40, 12, 'lane', 0.1, ml_['end'] - 0.1, 'p1', SET - 0.4, SET + 0.9, 'SAME PASSING LANE · ONE DEFENDER TAKES BOTH', 'DIFFERENT ANGLES TO THE BALL', 'X5', 'O2'),
        (41, 10, 'tight', 0.6, mtg['end'] - 0.1, 'p1', mp1['p_wing'] - 0.2, mp1['p_corner_c'] + 0.4, 'WING AND CORNER TOO CLOSE', 'REAL DISTANCE BETWEEN THEM', 'X4', 'O4'),
        (42, 9, 'dead', 0.1, mde['end'] - 0.1, 'rev', mrv['shifted'] - 0.2, mrv['shot_in'], 'A DEAD WEAK SIDE · THE ZONE IGNORES HIM', 'A READY SHOOTER ON THE WEAK SIDE', 'O1', 'O1'),
        (43, 14, 'nothreat', 0.1, mnt['end'] - 0.1, 'hilo', 1.0, mhl['layup_in'], 'NO THREAT · HIS DEFENDER LEAVES HIM', 'ONLY THREATS IN THE OVERLOAD', 'O3', 'O3'),
        (44, 9, 'force', 0.6, mfo['end'] - 0.1, 'rev', 1.5, mrv['shot_in'], 'FORCING THE PASS INSIDE', 'POST COVERED? SWING IT', 'X5', 'O1'),
        (45, 7, 'static', 0.2, mst['end'] - 0.1, 'dyn', 1.0, mdy['shot_in'], 'STANDING STILL AFTER THE ADJUSTMENT', 'MOVE AGAIN · CHANGE THE PICTURE', 'O3', 'O4'),
        (46, 9, 'norev', 1.5, mnr['end'] - 0.1, 'rev', 1.5, mrv['shot_in'], 'THE REVERSAL IS OPEN · NOBODY MAKES IT', 'MOVE THE BALL', 'O1', 'O1'),
    ]
    cut['m1'] = r3(W(40, 'Mistake') - 0.15)
    for i, (k, wi, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(max(L[k][wi]['end'] + 0.6, L[k][wi + 1]['start'] - 0.4))
        b = c(k + 1) if k < 46 else chc(47)
        cut[f'm{i + 2}' if k < 46 else 'ch10'] = b
        bad_ov = passes(pb, b0 - 0.1, 99, a, split) + [ring(rb, a + 0.4, split, RED, 0.95), links('23', a, split)]
        if pb == 'lane':
            bad_ov += [deny('O2', [{'to': 'O3', 'by': 'X5', 'reach': 1.0}, {'to': 'O5', 'by': 'X5', 'reach': 1.0}], a + 0.6, split)]
        if pb == 'tight':
            bad_ov += [band(['O2', 'O4'], a + 0.4, split, RED, 0.2)]
        if pb == 'dead':
            bad_ov += [WEAK_AREA(a + 0.6, split, 'NO THREAT HERE')]
        good_ov = passes(pg, g0 - 0.1, 99, split, b) + [ring(rg, split + 0.3, b, GOLD, 1.0, True), links('23', split, b)]
        if pg == 'dyn':
            good_ov += [scr('dyn', split, b)]
        seg(f'09-m{i + 1}-bad', a, split, pb, b0, b1, CAM_MAIN, bad_ov, lead=0.1)
        seg(f'09-m{i + 1}-good', split, b, pg, g0, g1, CAM_MAIN, good_ov, lead=0.1)
        item('verdict', a + 0.05, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', a + 0.35, split, text=lb, tone='red')
        item('verdict', split + 0.05, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', split + 0.35, b, text=lg)

    # ===================================================================================== CH10 COMPLETE GAME SITUATIONS
    t0 = cut['ch10']
    chapter(10, t0, S(47) + 0.3)
    POS = [
        (47, 'p1', 0.0, mp1['layup_in'] + 0.1, '23', 'POSSESSION 1 · STRONG-SIDE OVERLOAD VS 2-3', mp1['p_corner'] - 0.3, mp1['layup_in'] + 0.1, CAM_CLOSE,
         [('X4', 'RUNS TO THE CORNER', 'runs', 'white'), ('O5', 'BEHIND HIM', 'behind', 'gold')]),   # V2: no 'LAYUP' pin over the rim (covered the finish)
        (49, 'o32', 0.0, m32['layup_in'] + 0.1, '32', 'POSSESSION 2 · BASELINE OVERLOAD VS 3-2', m32['p_corner'] - 0.3, m32['layup_in'] + 0.1, CAM_CLOSE,
         [('X5', 'PULLED TO THE CORNER', 'pull', 'white'), ('X4', 'THE SLIDE', 'bottom', 'white'), ('O3', 'DIVES BEHIND THE SLIDE', 'dives', 'gold')]),
        (51, 'trap', 0.0, mtr['shot_in'] + 0.1, '131', 'POSSESSION 3 · OVERLOAD AND REVERSAL VS 1-3-1', mtr['trap'] - 0.6, mtr['shot_in'] + 0.05, CAM_MAIN,
         [('X1', 'TRAP', 'trap', 'white'), ('O3', 'HIGH POST', 'high', 'gold'), ('O1', 'OPEN THREE', 'Open', 'gold')]),
    ]
    for i, (k, play, l0, l1, z, title, a0, a1, cm, specs) in enumerate(POS):
        a = t0 if i == 0 else cut[f'p{i + 1}']
        mid = c(k + 1)
        b = c(k + 2) if k < 51 else c(53)
        cut[f'p{i + 1}a'] = mid
        if k < 51:
            cut[f'p{i + 2}'] = b
        else:
            cut['sum'] = b
        seg(f'10-p{i + 1}-live', a, mid, play, l0, l1, CAM_MAIN, [links(z, a, mid)] + passes(play, 0, 99, a, mid), rate=1.0, lead=0.15 if i else 0.6)
        item('badge', a + 0.2, mid, text='GAME SPEED')
        item('caption', S(k), mid + 0.1, text=title)
        ov = [links(z, mid, b)] + passes(play, a0 - 0.1, 99, mid, b)
        if play == 'trap':
            ov += [trapz('O2', ['X1', 'X4'], mtr['p_wing_c'] + 0.2, mid, b, fade=mtr['p_out'] + 0.3), WEAK_AREA(W(52, 'weak') - 0.2, b, 'WEAK SIDE')]
        if play == 'o32':
            ov += [route('O3', m32['p_corner'], m32['p_dive_c'], W(50, 'dives') - 0.2, b, GOLD, False)]
        if play == 'p1':
            ov += [space(4.0, 0.9, W(48, 'behind') - 0.2, b, 0.8, GOLD)]
        sp = [(p, txt, W(k + 1, w) - 0.1, b, tone) for p, txt, w, tone in specs]
        seg(f'10-p{i + 1}-ana', mid, b, play, a0, a1, cm, ov, ps(sp))
        item('badge', mid + 0.2, b, text='ANALYSIS')
    t0 = cut['sum']
    cut['outro'] = r3(S(54) - 0.35)
    t1 = cut['outro']
    add('10-summary', t0, 'p1', RM(t0, t1, [(t0, SET)]), [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')],
        markers(t0, t1) + [links('23', t0, t1), OVL_AREA(t0 + 0.3, t1, 'OVERLOAD')])
    item('summary', S(53) - 0.2, t1 + 0.4, heading='ZONE OVERLOAD OFFENSE', items=[
        {'text': 'CREATE SEPARATE THREATS ON ONE SIDE', 'at': r3(S(53) - 0.1)}, {'text': 'RECOGNIZE WHO HAS TO CHOOSE', 'at': r3(W(53, 'Recognize') - 0.1)},
        {'text': 'KEEP THE ADVANTAGE: MOVE AGAIN', 'at': r3(W(53, 'Keep') - 0.1)}, {'text': 'REVERSE WHEN THE ZONE FOLLOWS YOU', 'at': r3(W(53, 'reverse') - 0.1)}])
    add('11-end', t1, 'p1', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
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
    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
    # keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
    caps = sorted([o for o in learn if o['type'] == 'caption'], key=lambda o: o['from'])
    for c_, nx in zip(caps, caps[1:] + [None]):
        need = len((c_['text'] + ' ' + c_.get('sub', '')).split()) / 3.3 + 0.6
        if c_['to'] - c_['from'] < need - 1e-3:
            c_['to'] = r3(min(c_['from'] + need, nx['from'] if nx else c_['from'] + need))
            if c_['to'] - c_['from'] < need - 0.05:
                print(f"SYS-7 short caption {c_['from']:.2f} {c_['to'] - c_['from']:.2f}s < {need:.2f}s: {c_['text']}", file=sys.stderr)
    pts = sorted([o for o in learn if o['type'] == 'point'], key=lambda o: o['from'])
    for c_, nx in zip(pts, pts[1:] + [None]):
        need = max(it['at'] + len(it['text'].split()) / 3.3 + 0.6 for it in c_['items'])
        if c_['to'] < need - 1e-3:
            nxc = min([o['from'] + 0.2 for o in learn if o['type'] in ('chapter', 'diagram', 'summary', 'outro') and o['from'] > c_['from']] or [need])
            c_['to'] = r3(max(c_['to'], min(need, nx['from'] if nx else need, nxc)))
            if c_['to'] < need - 0.05:
                print(f"SYS-7 short point panel {c_['from']:.2f} '{c_['heading']}': last item {c_['to'] - max(i['at'] for i in c_['items']):.2f}s", file=sys.stderr)

    ep = {'id': 'e2al-039-zone-overload-offense', 'title': 'E2A LEARN 039 - Zone Overload Offense', 'fps': 30, 'voice': voice,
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al039.fit.words.json'))
    ap.add_argument('--voice', default='e2al039/voice.wav')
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
    print(json.dumps({'duration': meta['duration'], 'lag': meta['lag'], 'chapters': meta['chapters']}, indent=0))
