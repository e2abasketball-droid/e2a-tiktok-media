#!/usr/bin/env python3
"""E2A LEARN 051 - How to Attack a 1-2-2 Zone (E2AL-051). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D on the FIBA half court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx). Same architecture as
E2AL-043 (helpers copied from _gen-e2al043.py). OFFENSE view: the defenders follow the E2AL-043 1-2-2 rules
(learn/lib/zone122.py); gold = gaps and the offensive read, red = mistakes. Two 043 plays (cmp-122, cmp-32) are reused
for the 3-2 comparison.

AUDIO SYSTEM V2: the take is continuous and untouched (no inserted pauses); every cut, freeze, slow motion and graphic
is anchored to the real Scribe word timings (e2al051.fit.words.json from _voice.py).

  python3 learn/episodes/E2AL-051/_gen-e2al051.py --voice e2al051/mix.final.wav --out /tmp/e2al51/props.json [--meta M.json]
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
PL = {k[len('e2al51-'):]: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDS}
for _k in ('cmp-122', 'cmp-32'):                       # reused from E2AL-043 (the 1-2-2 vs the E2A 3-2 corner rule)
    PL[_k] = json.load(open(os.path.join(T, 'tactical', 'plays', f'e2al43-{_k}.json')))
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Recognizing the 1-2-2', 'Offensive alignment', 'Manipulating the top defender', 'Attacking the intermediate gaps',
            'Corner and baseline occupation', 'High-post decision-making', 'Manipulating defensive rotations', 'Common mistakes',
            'Complete game situations']
CH_LINE = [1, 6, 10, 14, 20, 25, 31, 36, 44]       # the spoken 'Chapter N.' line of each chapter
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
    chc = lambda k: r3(min(Ee(k - 1) + 0.3, (Ee(k - 1) + S(k)) / 2))   # chapter cut: in the natural pause before the chapter line
    SUBS = {1: 'not the 3-2 · not the full-court press', 2: 'two guards against one top defender', 3: 'slide it · draw two · hit behind',
            4: 'catch in the gap, then read', 5: 'two problems for every low defender', 6: 'shot · bounce pass · kick · reverse',
            7: 'overload, then the weak side', 8: 'wrong, then right', 9: 'game speed, then the analysis'}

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

    def ix(k, word, n=0):
        return [i for i, w in enumerate(L[k]) if norm(w['text']) == norm(word)][n]

    def stars(specs, fr, to):
        """gold gap markers: (x, y, label, at_global)"""
        out = []
        for x, y, lab, at in specs:
            out.append(space(x, y, at, to, 0.85))
            if lab:
                out.append(ftext(lab, x, y - 1.05, at + 0.05, to, 0.4, GOLD))
        return out

    SC_SPOT, ELB_SPOT = (4.45, 0.85), (2.7, 5.05)    # plays.py: runner's short corner, post HIGH at the elbow (V3)

    def spacing_marks(t_sc, t_elb, to):
        """V3: the two spots of the right spacing (gold discs + labels) and the gold link that shows the distance between them"""
        return [space(*SC_SPOT, t_sc, to, 0.8), ftext('SHORT CORNER', SC_SPOT[0] - 0.3, SC_SPOT[1] + 1.3, t_sc + 0.05, to, 0.55, GOLD),
                space(*ELB_SPOT, t_elb, to, 0.8), ftext('ELBOW', ELB_SPOT[0] - 0.75, ELB_SPOT[1] + 1.2, t_elb + 0.05, to, 0.55, GOLD),
                cov('O4', 'O5', t_elb + 0.3, to, GOLD)]

    m = M
    CL = CAM_CLOSE

    # ================================================================================================ 00 INTRO
    cut['ch1'] = chc(1)
    t0, t1 = 0.0, cut['ch1']
    add('00-intro', t0, 'form', RM(t0, t1, [(t0, 0.0)] + play_at(W(0, 'One') - 0.3, 0.0, m['form']['p_l_c'] + 0.8, 0.8)),
        [key(0, CAM_INTRO_A), key(t1, CAM_MAIN)],
        markers(W(0, 'How') - 0.3, t1) + [LINKS(W(0, 'zone.') - 0.2, t1, True)] + passes('form', 0, m['form']['p_l'] + 0.1, t0, t1)
        + stars([(-2.3, 8.0, None, W(0, 'gaps')), (2.6, 7.2, None, W(0, 'gaps') + 0.15), (0.15, 6.05, None, W(0, 'gaps') + 0.3)], t0, t1),
        pins([('X1', 'ONE ON TOP', W(0, 'One') - 0.1, t1, 'gold')]))
    item('intro', 0, W(0, 'How') - 0.1, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK', 'A 1-2-2 ZONE'],
         sub='Recognize it, align against it, and exploit its gaps, high post and rotations.', code='E2AL-051')
    item('caption', W(0, 'half-court') + 0.02, W(0, 'One') - 0.1, text='HALF-COURT 1-2-2', sub='not the 3-2 zone · not the 1-2-2 full-court press')
    item('caption', W(0, 'One'), t1 + 0.1, text='ONE DEFENDER ON TOP · THE GAPS AROUND HIM')

    # ================================================================================== CH1 RECOGNIZING THE 1-2-2
    t0 = cut['ch1']
    chapter(1, t0)
    t1 = c(2)
    still('01-head', t0, t1, 'form', 0.0, CAM_MAIN, [LINKS(t0, t1, True)])
    t0, t1 = t1, c(3)
    still('01-shape', t0, t1, 'form', 0.0, CAM_MAIN,
          [LINKS(t0, t1, True), band(['X1'], W(2, 'One') - 0.2, t1, WHITE, 0.22), band(['X2', 'X3'], W(2, 'two') - 0.2, t1, WHITE, 0.18),
           band(['X4', 'X5'], W(2, 'two', 1) - 0.2, t1, WHITE, 0.16)],
          pins([('X1', 'TOP', W(2, 'One') - 0.1, t1, 'gold'), ('X2', 'ELBOW', W(2, 'two') - 0.1, t1, 'gold'), ('X3', 'ELBOW', W(2, 'two'), t1, 'gold'),
                ('X4', 'BLOCK', W(2, 'two', 1) - 0.1, t1, 'gold'), ('X5', 'BLOCK', W(2, 'two', 1), t1, 'gold')]))
    item('caption', W(2, 'One'), t1 + 0.1, text='1 · 2 · 2', sub='top · elbows · blocks')
    t0, t1 = t1, c(4)
    mc = M['cmp-122']
    PC = mc['p_corner_c'] + 1.0
    g = W(3, 'intermediate') - 0.3
    add('01-jobs', t0, 'cmp-122', RM(t0, t1, [(t0, 0.0)] + play_at(g, 0.0, PC, 0.75)), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + passes('cmp-122', 0, 99, g, t1) + [protect(W(3, 'lows') - 0.2, t1), prev(DEF, 0.0, PC, g + 1.2, t1)],
        seq([('X1', 'PRESSURE · HIGH POST', S(3) + 0.1, W(3, 'intermediate') - 0.1, 'gold'), ('X3', 'ELBOW · WING · CORNER', W(3, 'intermediate'), t1, 'gold'),
             ('X5', 'STAYS HOME', W(3, 'lows') - 0.1, t1, 'gold'), ('X4', 'STAYS HOME', W(3, 'lows'), t1, 'gold')]))
    badge(S(3) - 0.2, t1, 'THE DEFENSIVE JOBS')
    t0, t1 = t1, r3(W(4, 'So') - 0.2)
    still('01-vs32', t0, t1, 'cmp-122', PC)
    item('diagram', t0, t1 + 0.3, heading='WHO TAKES THE CORNER?', panels=[
        {'play': 'cmp-32', 't0': 0.0, 't1': PC, 'label': 'THE 3-2 ZONE', 'sub': 'a LOW defender runs out to the corner', 'tone': 'white', 'ring': ['X5']},
        {'play': 'cmp-122', 't0': 0.0, 't1': PC, 'label': 'THE 1-2-2', 'sub': 'the WING takes it · both lows stay home', 'tone': 'gold', 'ring': ['X3', 'X4', 'X5']}],
        note='SO THE SPACES MOVE UP', noteAge=r3(W(4, 'Here,') - t0))
    cut['c1g'] = t1
    t0, t1 = t1, c(5)
    still('01-gaps', t0, t1, 'form', 0.0, CAM_MAIN,
          [LINKS(t0, t1)] + stars([(-2.4, 8.1, 'SLOT', W(4, 'slots') - 0.1), (2.75, 6.95, 'SEAM', W(4, 'seam') - 0.1),
                                   (0.15, 6.05, 'HIGH POST', W(4, 'high') - 0.1)], t0, t1))
    item('caption', W(4, 'slots') - 0.1, t1 + 0.1, text='THE SPACES MOVE UP', sub='slots · seam between top and wing · high post')
    t0, t1 = t1, chc(6)
    mf = M['form']
    add('01-moment', t0, 'form', RM(t0, t1, fit(t0, t1, mf['p_l'] - 0.3, mf['p_l_c'] + 1.0, lead=0.2)), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.97), 'linear')],
        markers(t0, t1) + [LINKS(t0, t1)] + passes('form', mf['p_l'] - 0.1, mf['p_l'] + 0.1, t0, t1))
    item('caption', S(5), t1 + 0.1, text='NO GAP IS PERMANENTLY OPEN', sub='they open when the zone moves · only for a moment')
    cut['ch2'] = t1

    # ================================================================================== CH2 OFFENSIVE ALIGNMENT
    t0 = cut['ch2']
    chapter(2, t0)
    t1 = c(7)
    still('02-head', t0, t1, 'form', 0.0, CAM_MAIN)
    t0, t1 = t1, c(8)
    still('02-guards', t0, t1, 'form', 0.0, CAM_MAIN,
          [ring('X1', S(7), t1, WHITE, 1.0), cov('X1', 'O1', W(7, 'both.') - 0.4, t1, GOLD), cov('X1', 'O2', W(7, 'both.') - 0.3, t1, GOLD)],
          seq([('O1', 'GUARD · SLOT', W(7, 'two') - 0.1, t1, 'gold'), ('O2', 'GUARD · SLOT', W(7, 'guards') - 0.1, t1, 'gold'),
               ('X1', 'CANNOT GUARD BOTH', W(7, 'cannot') - 0.1, t1, 'white')], hold=3))
    item('caption', W(7, 'two'), t1 + 0.1, text='TWO GUARDS AGAINST ONE TOP DEFENDER')
    t0, t1 = t1, c(9)
    still('02-others', t0, t1, 'form', 0.0, CAM_MAIN,
          [space(0.15, 6.05, W(8, 'high') - 0.1, t1, 0.8), ftext('BASELINE', 0.0, 0.55, W(8, 'baseline.') - 0.4, t1, 0.42, GOLD)],
          seq([('O5', 'HIGH POST · BEHIND THE TOP', W(8, 'high') - 0.1, t1, 'gold'), ('O3', 'CORNER', W(8, 'corner') - 0.1, t1, 'gold'),
               ('O4', 'BASELINE RUNNER', W(8, 'fifth') - 0.1, t1, 'gold')], hold=3))
    item('caption', S(8), t1 + 0.1, text='HIGH POST · CORNER · BASELINE RUNNER')
    t0, t1 = t1, chc(10)
    mcw = M['crowd']
    mov('02-crowd', t0, t1, 'crowd', 0.0, mcw['p_back_c'] + 0.6, lead=0.4,
        ov=[ring('X3', W(9, 'One') - 0.1, t1, RED, 1.0, True)],
        scr=pins([('X3', 'GUARDS TWO', W(9, 'One') - 0.1, t1, 'red')]))
    badge(t0, t1, 'OVERCROWDED', 'red')
    item('caption', W(9, 'four') - 0.1, t1 + 0.1, text='BUNCHED ON ONE SIDE · EMPTY CORNERS', sub='the lows have nothing to do', tone='red')
    cut['ch3'] = t1

    # ================================================================================== CH3 MANIPULATING THE TOP DEFENDER
    t0 = cut['ch3']
    chapter(3, t0)
    mt = M['top']
    t1 = c(11)
    still('03-head', t0, t1, 'top', 0.0, CAM_MAIN)
    t0, t1 = t1, c(12)
    still('03-slot', t0, t1, 'top', 0.0, CAM_MAIN, [ring('O1', S(11), t1, GOLD, 1.0), ring('X1', W(11, 'top') - 0.1, t1, WHITE, 1.0, True)],
          pins([('X1', 'STEP UP · OR A FREE LOOK', W(11, 'step') - 0.2, t1, 'white')]))
    t0, t1 = t1, c(13)
    add('03-slide', t0, 'top', RM(t0, t1, fit(t0, t1, mt['p_l'] - 0.3, mt['slide'] + 0.9, lead=0.2)), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + passes('top', 0, mt['p_l'] + 0.1, t0, t1) + [route('X1', mt['p_l'], mt['slide'] + 0.9, t0 + 0.3, t1, WHITE, True),
                                                                  space(0.1, 5.6, W(12, 'middle') - 0.1, t1, 0.9)],
        pins([('X1', 'SLIDES ACROSS', W(12, 'slide') - 0.1, t1, 'white')]))
    item('caption', W(12, 'middle') - 0.1, t1 + 0.1, text='THE MIDDLE BEHIND HIM GETS THINNER')
    t0, t1 = t1, chc(14)
    add('03-draw', t0, 'top', RM(t0, t1, fit(t0, t1, mt['attack'] - 0.6, mt['p_hp_c'] + 1.0, lead=0.2)), [key(t0, CL), key(t1, push(CL, 0.95), 'linear')],
        markers(t0, t1) + passes('top', mt['attack'], 99, t0, t1) + [route('O1', mt['attack'], mt['two'], t0 + 0.2, t1, GOLD),
                                                                  ring('X1', W(13, 'draw') - 0.1, t1, WHITE, 0.95), ring('X3', W(13, 'draw') - 0.1, t1, WHITE, 0.95),
                                                                  ring('O5', W(13, 'behind') - 0.1, t1, GOLD, 1.05, True)],
        seq([('O1', 'DRIBBLE INTO THE GAP', W(13, 'Dribble') - 0.1, t1, 'gold'), ('X3', 'TWO ON THE BALL', W(13, 'draw') - 0.1, t1, 'white'),
             ('O5', 'BEHIND THE FIRST LINE', W(13, 'behind') - 0.1, t1, 'gold')]))
    badge(S(13) - 0.1, t1, 'CHANGE THE ANGLE')
    cut['ch4'] = t1

    # ================================================================================== CH4 ATTACKING THE INTERMEDIATE GAPS
    t0 = cut['ch4']
    chapter(4, t0)
    ms, mco, md = M['gap-shot'], M['gap-corner'], M['gap-drop']
    t1 = c(15)
    still('04-head', t0, t1, 'gap-shot', 0.0, CAM_MAIN)
    t0, t1 = t1, c(16)
    still('04-gap', t0, t1, 'gap-shot', 0.0, CAM_MAIN,
          stars([(2.6, 8.1, 'GAP', W(15, 'gap.') - 0.2)], t0, t1) + [ring('X1', W(15, 'top', 0) - 0.1, t1, WHITE, 0.95), ring('X3', W(15, 'weak') - 0.1, t1, WHITE, 0.95)],
          seq([('X1', 'FAR AWAY', W(15, 'far', 1) - 0.1, t1, 'white'), ('X3', 'SUNK TO THE ELBOW', W(15, 'sunk') - 0.1, t1, 'white')], hold=3))
    t0, t1 = t1, c(17)
    g = S(16) + 0.1
    add('04-catch', t0, 'gap-shot', RM(t0, t1, [(t0, 0.2)] + play_at(g, 0.2, ms['p_gap_c'] + 0.35, 0.55)), [key(t0, CL), key(t1, push(CL, 0.95), 'linear')],
        markers(t0, t1) + passes('gap-shot', 0, 99, g, t1) + [route('O1', 0.4, ms['p_gap_c'], g, t1, GOLD)],
        seq([('O1', 'ARRIVE AS THE PASS LEAVES', W(16, 'Arrive') - 0.1, t1, 'gold'), ('O1', 'CATCH ON THE MOVE · FACE THE RIM', W(16, 'Catch') - 0.1, t1, 'gold')]))
    badge(t0, t1, 'SLOW MOTION')
    t0, t1 = t1, c(18)
    mov('04-shot', t0, t1, 'gap-shot', ms['p_gap_c'] + 0.1, ms['shot_in'], CL, lead=0.1,
        scr=pins([('O1', 'NOBODY COMES · SHOOT', W(17, 'nobody') - 0.1, t1, 'gold')]))
    item('point', S(17) - 0.1, chc(20) - 0.1, heading='Read the defender who comes', items=[
        {'text': 'Nobody: shoot', 'at': r3(W(17, 'nobody') - 0.1)}, {'text': 'The wing: the corner', 'at': r3(S(18) - 0.1)},
        {'text': 'The low: drop it off', 'at': r3(S(19) - 0.1)}])
    t0, t1 = t1, c(19)
    mov('04-corner', t0, t1, 'gap-corner', mco['p_gap'] - 0.1, mco['shot_in'], CAM_PANEL, lead=0.1,
        ov=[ring('X3', W(18, 'wing') - 0.1, t1, WHITE, 1.0, True), ring('O3', W(18, 'corner') - 0.1, t1, GOLD, 1.05, True)])
    t0, t1 = t1, chc(20)
    mov('04-drop', t0, t1, 'gap-drop', md['p_gap'] - 0.1, md['layup_in'], CAM_PANEL, lead=0.1,
        ov=[ring('X5', W(19, 'low') - 0.1, t1, WHITE, 1.0, True), ring('O5', W(19, 'drop') - 0.1, t1, GOLD, 1.05, True)])
    cut['ch5'] = t1

    # ================================================================================== CH5 CORNER AND BASELINE
    t0 = cut['ch5']
    chapter(5, t0)
    mcs, mhl = M['cb-sc'], M['cb-hilo']
    t1 = c(21)
    still('05-head', t0, t1, 'cb-sc', 0.0, CAM_MAIN)
    t0, t1 = t1, c(22)
    add('05-trip', t0, 'cb-sc', RM(t0, t1, fit(t0, t1, mcs['to_wing'] - 0.2, mcs['trip'] + 0.6, lead=0.2)), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + passes('cb-sc', 0, mcs['p_corner'] + 0.1, t0, t1)
        + [route('X3', mcs['p_corner'], mcs['trip'] + 0.6, W(21, 'wing') - 0.2, t1, WHITE, True), route('X1', mcs['p_corner'], mcs['trip'] + 0.6, W(21, 'top') - 0.2, t1, WHITE, True)],
        seq([('X3', 'RUNS ALL THE WAY DOWN', W(21, 'wing') - 0.1, t1, 'white'), ('X1', 'FILLS THE WING', W(21, 'top') - 0.1, t1, 'white')], hold=3))
    item('caption', W(21, 'long') - 0.2, t1 + 0.1, text='A LONG TRIP FOR TWO DEFENDERS')
    t0, t1 = t1, c(23)
    add('05-problems', t0, 'cb-sc', RM(t0, t1, fit(t0, t1, mcs['trip'] + 0.3, mcs['choose'] + 0.1, lead=0.2)), [key(t0, CL), key(t1, push(CL, 0.95), 'linear')],
        markers(t0, t1) + [route('O4', mcs['p_corner'], mcs['choose'], t0 + 0.2, t1, GOLD), route('O5', mcs['p_corner'], mcs['choose'], t0 + 0.2, t1, GOLD),
                           ring('X5', S(22), t1, WHITE, 1.0, True)] + spacing_marks(W(22, 'runner') - 0.1, W(22, 'stays') - 0.1, t1),
        seq([('X5', 'TWO PROBLEMS', W(22, 'two') - 0.1, t1, 'white'), ('O4', 'SHORT CORNER', W(22, 'runner') - 0.1, t1, 'gold'),
             ('O5', 'HIGH, AT THE ELBOW', W(22, 'stays') - 0.2, t1, 'gold')], hold=3))
    t0, t1 = t1, c(24)
    mov('05-score', t0, t1, 'cb-sc', mcs['choose'], mcs['layup_in'] + 0.2, CL, lead=0.1,
        ov=[ring('O4', S(23), t1, GOLD, 1.05, True), route('X5', mcs['choose'] - 1.4, mcs['choose'] + 0.2, S(23), t1, WHITE, True),
            space(*SC_SPOT, W(23, 'short') - 0.2, t1, 0.95)], scr=pins([('X5', 'STAYS WITH THE POST', S(23), t1, 'white')]))
    t0, t1 = t1, chc(25)
    mov('05-hilo', t0, t1, 'cb-hilo', mhl['p_corner'] - 0.2, mhl['layup_in'] + 0.2, CAM_MAIN, lead=0.15,
        ov=[space(0.6, 6.0, W(24, 'empty.') - 0.3, W(24, 'Flash,') + 0.6, 0.9), route('O5', mhl['p_corner_c'], mhl['p_hp_c'], W(24, 'Flash,') - 0.4, t1, GOLD)],
        scr=seq([('X1', 'OUT ON THE WING', W(24, 'top') - 0.1, t1, 'white'), ('O5', 'FLASH', W(24, 'Flash,') - 0.1, t1, 'gold'),
                 ('O4', 'HIGH-LOW', W(24, 'high-low') - 0.1, t1, 'gold')]))
    item('caption', W(24, 'high') - 0.1, t1 + 0.1, text='THE HIGH POST IS EMPTY', sub='flash · catch · high-low to the weak-side block')
    cut['ch6'] = t1

    # ================================================================================== CH6 HIGH-POST DECISIONS
    t0 = cut['ch6']
    chapter(6, t0)
    hs, hl, hk, hr = M['hp-shot'], M['hp-low'], M['hp-kick'], M['hp-rev']
    t1 = c(26)
    still('06-head', t0, t1, 'hp-shot', 0.0, CAM_MAIN)
    t0, t1 = t1, c(27)
    mov('06-catch', t0, t1, 'hp-shot', 0.3, hs['catch'] + 0.7, CAM_MAIN, lead=0.1,
        scr=seq([('O5', 'CATCH · TURN · FACE', S(26), t1, 'gold')]))
    PR = chc(31) - 0.1
    item('point', S(27) - 0.2, PR, heading='High-post reads', items=[
        {'text': 'Top stays behind: shoot', 'at': r3(S(27) - 0.1)}, {'text': 'A low steps up: bounce pass', 'at': r3(S(28) - 0.1)},
        {'text': 'The wing pinches: corner', 'at': r3(S(29) - 0.1)}, {'text': 'Weak side sinks: far slot', 'at': r3(S(30) - 0.1)}])
    t0, t1 = t1, c(28)
    mov('06-shot', t0, t1, 'hp-shot', hs['catch'] + 0.1, hs['shot_in'], CAM_PANEL, lead=0.1, ov=[ring('X1', S(27), t1, WHITE, 0.95)])
    t0, t1 = t1, c(29)
    mov('06-low', t0, t1, 'hp-low', hl['catch'], hl['layup_in'], CAM_PANEL, lead=0.1,
        ov=[ring('X4', W(28, 'low') - 0.1, t1, WHITE, 1.0, True), ring('O4', W(28, 'bounce') - 0.1, t1, GOLD, 1.05, True)])
    t0, t1 = t1, c(30)
    mov('06-kick', t0, t1, 'hp-kick', hk['catch'], hk['shot_in'], CAM_PANEL, lead=0.1,
        ov=[ring('X3', W(29, 'wing') - 0.1, t1, WHITE, 1.0, True), ring('O3', W(29, 'kick') - 0.1, t1, GOLD, 1.05, True)])
    t0, t1 = t1, chc(31)
    mov('06-rev', t0, t1, 'hp-rev', hr['catch'], hr['shot_in'], CAM_PANEL, lead=0.1,
        ov=[ring('X2', W(30, 'weak') - 0.1, t1, WHITE, 1.0, True), ring('O2', W(30, 'reverse') - 0.1, t1, GOLD, 1.05, True)])
    cut['ch7'] = t1

    # ================================================================================== CH7 MANIPULATING ROTATIONS
    t0 = cut['ch7']
    chapter(7, t0)
    mo = M['ov-skip']
    t1 = c(32)
    still('07-head', t0, t1, 'ov-skip', 0.0, CAM_MAIN)
    t0, t1 = t1, c(33)
    add('07-overload', t0, 'ov-skip', RM(t0, t1, fit(t0, t1, 0.0, mo['shift'] + 0.3, lead=0.3)), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
        markers(t0, t1) + passes('ov-skip', 0, mo['p_corner'] + 0.1, t0, t1) + [band(['O1', 'O3', 'O4', 'O5'], W(32, 'Slot,') - 0.2, t1, GOLD, 0.14),
                                                                          prev(DEF, mo['p_wing'], mo['shift'] + 0.3, W(32, 'whole') - 0.2, t1)],
        seq([('O1', 'SLOT', W(32, 'Slot,') - 0.1, t1, 'gold'), ('O3', 'WING', W(32, 'wing,') - 0.1, t1, 'gold'),
             ('O4', 'CORNER', W(32, 'corner,') - 0.1, t1, 'gold'), ('O5', 'SHORT CORNER', W(32, 'short') - 0.1, t1, 'gold')], hold=4))
    t0, t1 = t1, c(34)
    still('07-sink', t0, t1, 'ov-skip', mo['shift'] + 0.3, CAM_MAIN,
          [ring('X2', S(33), t1, WHITE, 1.05, True), space(-4.9, 7.0, W(33, 'rotation') - 0.2, t1, 0.95)],
          pins([('X2', 'SINKS INTO THE PAINT', S(33) + 0.1, t1, 'white')]))
    item('caption', W(33, 'That') - 0.1, t1 + 0.1, text='THAT IS THE ROTATION YOU ATTACK')
    t0, t1 = t1, c(35)
    mov('07-skip', t0, t1, 'ov-skip', mo['p_back'] - 0.2, mo['shot_in'], CAM_MAIN, lead=0.1,
        ov=[route('X2', mo['p_skip'], mo['p_skip_c'] + 0.4, W(34, 'skip') + 0.2, t1, WHITE, True), ring('O2', W(34, 'skip') - 0.1, t1, GOLD, 1.05, True)],
        scr=seq([('X2', 'LONG CLOSEOUT', W(34, 'long') - 0.1, t1, 'white'), ('O2', 'SET', W(34, 'shooter') - 0.1, t1, 'gold')], hold=3))
    t0, t1 = t1, chc(36)
    still('07-space', t0, t1, 'ov-skip', mo['p_skip_c'] - 0.2, CAM_TOP, [space(-4.9, 7.0, t0, t1, 1.1)] + passes('ov-skip', mo['p_skip'] - 0.1, mo['p_skip'] + 0.1, t0, t1))
    item('caption', t0 + 0.05, t1 + 0.1, text='ATTACK THE SPACE THE ROTATION LEAVES', sub='passing around the outside only lets the zone recover')
    cut['ch8'] = t1

    # ================================================================================== CH8 COMMON MISTAKES
    t0 = cut['ch8']
    mg1, mcw2, mpe, mhf, mbs, mow, mea = M['g1'], M['crowd'], M['m-perim'], M['hp-force'], M['m-base'], M['ov-weak'], M['m-early']
    MIS = [  # (line, last word of the WRONG part, bad play, b0, b1, good play, g0, g1, bad label, good label, red ring, gold ring)
        (37, 'waits.', 'm-static', 0.2, M['m-static']['secured'], 'g1', mg1['p_gap'] - 0.4, mg1['layup_in'], 'STANDING STILL', 'MOVE ON EVERY PASS', 'O5', 'O1'),
        (38, 'players.', 'crowd', 0.0, mcw2['p_back'], 'cb-sc', mcs['p_corner'] - 0.2, mcs['trip'] + 0.8, 'EMPTY CORNERS · ONE WING GUARDS TWO', 'FILL THE CORNER: THE WING RUNS', 'X3', 'X3'),
        (39, 'time.', 'm-perim', 0.2, mpe['secured'], 'gap-drop', md['p_gap'] - 0.3, md['layup_in'], 'AROUND THE OUTSIDE', 'INTO A GAP', None, 'O1'),
        (40, 'collapse.', 'hp-force', mhf['sits'] - 0.3, mhf['collapse'] + 0.6, 'top', mt['p_r'] - 0.2, mt['p_hp_c'] + 0.6, 'FORCED HIGH-POST ENTRY', 'SWING FIRST · THE LANE OPENS', 'X1', 'O5'),
        (41, 'both.', 'm-base', mbs['p_corner'] - 0.2, mbs['both'] + 0.4, 'cb-sc', mcs['trip'], mcs['layup_in'], 'SAME BASELINE SPOT', 'SHORT CORNER + ELBOW', 'X5', 'O4'),
        (42, 'is.', 'ov-weak', mow['p_corner'] - 0.2, mow['secured'], 'ov-skip', mo['p_back'] - 0.2, mo['shot_in'], 'THE BALL STAYS ON THE CROWDED SIDE', 'LOOK OPPOSITE', 'X3', 'O2'),
        (43, 'face.', 'm-early', 0.3, mea['secured'], 'gap-corner', mco['p_gap'] - 0.1, mco['shot_in'], 'THE FIRST CONTESTED SHOT', 'ONE MORE PASS', 'X1', 'O3'),
    ]
    # V3 (owner 20 Dec): mistake #5 must read WITHOUT the narration: wrong = runner and post on the same baseline spot (red
    # band, one defender between them); right = the post HIGH at the elbow, ~4.5 m from the short corner, X5 dragged up.
    EXTRA = {41: (
        [lambda fr, to: band(['O4', 'O5'], max(fr + 0.9, to - 1.7), to, RED, 0.3), lambda fr, to: ftext('SAME SPOT', 3.7, 3.3, max(fr + 1.0, to - 1.6), to, 0.55, RED)],   # once the runner has arrived
        [lambda fr, to: spacing_marks(fr + 0.5, fr + 0.9, to), lambda fr, to: [route('X5', mcs['choose'] - 1.4, mcs['choose'] + 0.2, fr + 1.2, to, WHITE, True)]],
        [lambda fr, to: pin('X5', 'GUARDS BOTH', max(fr + 1.0, to - 1.6), to, 'red', 26)],
        [lambda fr, to: pin('O5', 'HIGH, AT THE ELBOW', fr + 0.6, to, 'gold', 26)])}
    cut['m1'] = c(37, 0.3)
    chapter(8, t0)
    still('08-head', t0, cut['m1'], 'm-static', 0.0, CAM_MAIN)
    for i, (k, wend, pb, b0, b1, pg, g0, g1, lb, lg, rb, rg) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        split = r3(L[k][ix(k, wend)]['end'] + 0.12)
        b = c(k + 1, 0.3) if k < 43 else chc(44)
        cut[f'm{i + 2}' if k < 43 else 'ch9'] = b
        xb, xg, sb, sg = EXTRA.get(k, ((), (), (), ()))
        add(f'08-m{i + 1:02d}-bad', a, pb, RM(a, split, fit(a, split, b0, b1, lead=0.1)), [key(a, CAM_MAIN), key(split, push(CAM_MAIN, 0.97), 'linear')],
            markers(a, split) + passes(pb, b0 - 0.1, 99, a, split) + ([ring(rb, a + 0.4, split, RED, 0.95)] if rb else []) + [f(a, split) for f in xb],
            [f(a, split) for f in sb])
        add(f'08-m{i + 1:02d}-good', split, pg, RM(split, b, fit(split, b, g0, g1, lead=0.1)), [key(split, CAM_MAIN), key(b, push(CAM_MAIN, 0.97), 'linear')],
            markers(split, b) + passes(pg, g0 - 0.1, 99, split, b) + ([ring(rg, split + 0.3, b, GOLD, 1.0, True)] if rg else []) + [x for f in xg for x in f(split, b)],
            [f(split, b) for f in sg])
        item('verdict', a + 0.05, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.2)
        item('caption', a + 0.35, split, text=lb, tone='red')
        item('verdict', split + 0.05, b, kind='correct', label='THE RIGHT WAY', hold=1.2)
        item('caption', split + 0.35, b, text=lg)

    # ================================================================================== CH9 COMPLETE GAME SITUATIONS
    t0 = cut['ch9']
    chapter(9, t0)
    G1, G2, G3 = M['g1'], M['g2'], M['g3']

    def live(sid, play, t0_, t1_, label, p0=0.0, p1=None, lead=0.3, badge_at=None):
        p1 = PL[play]['duration'] if p1 is None else p1
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1, rate=1.0, lead=lead)), [key(t0_, CAM_MAIN), key(t1_, push(CAM_MAIN, 0.97), 'linear')],
            markers(t0_, t1_) + passes(play, 0, 99, t0_, t1_))
        item('badge', (badge_at or t0_) + 0.3, t1_, text=label + '  ·  GAME SPEED')

    def replay(sid, play, t0_, t1_, p0, p1, label, ov=(), pn=(), cm=None):
        cm = cm or CL
        add(sid, t0_, play, RM(t0_, t1_, fit(t0_, t1_, p0, p1)), [key(t0_, cm), key(t1_, push(cm, 0.96), 'linear')],
            markers(t0_, t1_) + [prev(DEF, p0 + 0.3, p1, t0_ + 1.2, t1_)] + passes(play, p0 - 0.1, 99, t0_, t1_) + list(ov), list(pn))
        item('badge', t0_ + 0.05, t1_, text=label + '  ·  ANALYSIS')

    cut['g1r'] = r3(W(46, 'The', 1) - 0.15)
    cut['g1'] = c(45, 0.3)
    still('09-head', t0, cut['g1'], 'g1', 0.0, CAM_MAIN)
    live('09-g1-live', 'g1', cut['g1'], cut['g1r'], 'POSSESSION 1', p1=G1['layup_in'] + 0.4)
    cut['g2'] = c(47, 0.2)
    replay('09-g1-an', 'g1', cut['g1r'], cut['g2'], G1['p_l_c'], G1['layup_in'] + 0.3, 'POSSESSION 1', cm=CAM_MAIN,
           ov=stars([(2.6, 8.1, 'GAP', W(46, 'gap,') - 0.3)], cut['g1r'], cut['g2']),
           pn=seq([('X1', 'SLIDES TOO LATE', W(46, 'slides') - 0.2, cut['g2'], 'white'), ('O1', 'ATTACKS THE GAP', W(46, 'attacks') - 0.2, cut['g2'], 'gold'),
                   ('X5', 'STEPS UP', W(46, 'steps') - 0.2, cut['g2'], 'white'), ('O5', 'DROP-OFF', W(46, 'drop-off') - 0.2, cut['g2'], 'gold')]))
    cut['g2r'] = r3(W(48, 'The', 1) - 0.15)
    live('09-g2-live', 'g2', cut['g2'], cut['g2r'], 'POSSESSION 2', p1=G2['layup_in'] + 0.4)
    cut['g3'] = c(49, 0.2)
    replay('09-g2-an', 'g2', cut['g2r'], cut['g3'], G2['p_corner'] - 0.3, G2['layup_in'] + 0.3, 'POSSESSION 2',
           ov=spacing_marks(W(48, 'wing') + 0.6, W(48, 'wing') + 0.8, cut['g3']),
           pn=seq([('X3', 'ALL THE WAY DOWN', W(48, 'wing') - 0.2, cut['g3'], 'white'), ('O5', 'HIGH, AT THE ELBOW', W(48, 'wing') + 0.7, cut['g3'], 'gold'),
                   ('X5', 'STAYS WITH THE POST', W(48, 'low') - 0.2, cut['g3'], 'white'),
                   ('O4', 'SHORT CORNER SCORES', W(48, 'short') - 0.2, cut['g3'], 'gold')]))
    cut['g3r'] = r3(W(50, 'The', 1) - 0.15)
    live('09-g3-live', 'g3', cut['g3'], cut['g3r'], 'POSSESSION 3', p1=G3['shot_in'] + 0.4)
    cut['summary'] = chc(51)
    replay('09-g3-an', 'g3', cut['g3r'], cut['summary'], G3['p_corner'] - 0.2, G3['shot_in'] + 0.2, 'POSSESSION 3', cm=CAM_MAIN,
           ov=[space(-4.9, 7.0, W(50, 'skip') - 0.3, cut['summary'], 0.95)],
           pn=seq([('X2', 'SINKS INTO THE PAINT', W(50, 'weak') - 0.2, cut['summary'], 'white'), ('O2', 'THE SKIP BEATS THE CLOSEOUT', W(50, 'skip') - 0.2, cut['summary'], 'gold')], hold=3))

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(W(52, 'E2A') - 0.35)
    t1 = cut['outro']
    p0s = mf['p_l'] - 0.4
    add('10-summary', t0, 'form', RM(t0, t1, [(t0, p0s)] + play_at(t0 + 0.3, p0s, min(pend('form'), p0s + (t1 - t0 - 0.3) * 0.4), 0.4)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1))
    item('summary', t0 + 0.05, t1 + 0.4, heading='ATTACKING THE 1-2-2', items=[
        {'text': 'TWO GUARDS VS ONE TOP DEFENDER', 'at': r3(S(51) - 0.1)}, {'text': 'FILL THE CORNER AND THE BASELINE', 'at': r3(W(51, 'Fill') - 0.1)},
        {'text': 'CATCH IN THE GAPS', 'at': r3(W(51, 'Catch') - 0.1)}, {'text': 'READ THE HIGH POST', 'at': r3(W(51, 'Read') - 0.1)},
        {'text': 'ATTACK THE ROTATION', 'at': r3(W(51, 'Attack') - 0.1)}])
    add('11-end', t1, 'form', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, push(CAM_MAIN, 0.96), 'linear')])
    # V3 (owner 20 Dec): the E2AL-001 read of "E2A Learn. More than a game." (no gap E2A | Learn); each line of the end card
    # appears with its words (opt-in line1At / line2At)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME', line1At=r3(W(52, 'E2A') - t1 - 0.05), line2At=r3(W(52, 'More') - t1 - 0.05))

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)] + [cut['summary']]
    for n in range(1, NCH + 1):
        item('tag', Ee(CH_LINE[n - 1]) + 0.3, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', cut['ch1'] + 0.3, cut['summary'])
    item('bug', W(0, 'How') + 0.4, cut['outro'])
    item('progress', W(0, 'How'), cut['outro'], marks=[r3(x) for x in chs[1:NCH]], end=r3(cut['outro']))
    learn[:] = [x for x in learn if x]
    learn.sort(key=lambda x: x['from'])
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

    ep = {'id': 'e2al-051-attack-1-2-2-zone', 'title': 'E2A LEARN 051 - How to Attack a 1-2-2 Zone', 'fps': 30, 'voice': voice,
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al051.fit.words.json'))
    ap.add_argument('--voice', default='e2al051/voice.wav')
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
