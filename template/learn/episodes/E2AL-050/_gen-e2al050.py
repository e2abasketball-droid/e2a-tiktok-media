#!/usr/bin/env python3
"""E2A LEARN 050 - The Horns Offense (E2AL-050). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al050.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/horns.py on dho / stagger / offball / mankit).

  python3 learn/episodes/E2AL-050/_gen-e2al050.py --voice e2al050/mix.final.wav --out /tmp/e2al50/props.json [--meta M.json]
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
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al50-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the Horns alignment', 'Initial spacing and roles', 'Horns pick and roll', 'Horns pick and pop',
            'The elbow entry', 'Horns into Spain pick and roll', 'Horns into the dribble handoff', 'The Horns flare', 'Reading the coverages',
            'Consecutive actions', 'Common mistakes', 'Game possessions and summary']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 11.4)       # Horns lives high (top + elbows, y 6-10.5): keep it clear of the captions
CAM_MAIN = cam(COURT, safe=(0.03, 0.03, 0.10, 0.17))
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.10, 0.17))
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.10, 0.17))            # name card / panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.12))
CAM_CLOSE = cam((-3.6, 4.4, 2.6, 11.6), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))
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
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.55, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
scr_ind = lambda fr, to, p='O5': {'type': 'screen', 'player': p, 'n': 1, 'flat': True, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    def WE(k, word, n=0):
        hits = [w['end'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    END = r3(words[-1]['end'] + 4.0)
    shots, learn, SPEEDS = [], [], {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...] (first anchor at t0). Playback speed is capped
        at maxv (the play lags rather than speeds up), play time is clamped to the play (freeze on the last frame).
        Overlays may carry pfrom / pto (PLAY times) instead of from / to."""
        if anchors[0][0] > t0 + 1e-6:
            anchors = [(t0, anchors[0][1])] + list(anchors)
        rm = []
        for g, p in anchors:
            g = min(max(g, t0), t1)
            p = min(max(p, 0.0), DUR[play])
            if rm:
                if g <= rm[-1][0] + 1e-3:
                    continue
                p = max(p, rm[-1][1])
                p = min(p, rm[-1][1] + maxv * (g - rm[-1][0]))
                if p <= rm[-1][1]:
                    p = rm[-1][1] + 0.0001 * (g - rm[-1][0])
            rm.append([g, p])
        if rm[-1][0] < t1 - 1e-3:
            rm.append([t1, min(DUR[play], rm[-1][1] + 0.0001)])

        def p2g(pt):
            for (a, pa), (b, pb) in zip(rm, rm[1:]):
                if pa - 1e-6 <= pt <= pb + 1e-6 and pb - pa > 1e-4:
                    return a + (b - a) * (pt - pa) / (pb - pa)
            return t0 if pt <= rm[0][1] else t1

        loc = lambda g: r3(g - t0)
        sp = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, v)
            sp.append(round(v, 2))
        SPEEDS[sid] = sp
        conv = []
        for o in ov:
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'] = loc(o['from'] if o.get('from') is not None else t0)
            o['to'] = loc(o['to'] if o.get('to') is not None else t1)
            conv.append(o)
        sc = []
        for o in scr:
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'], o['to'] = loc(o['from']), loc(o['to'])
            sc.append(o)
        cams = cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def std(play, fr, to, roll='O5'):
        """markers + the screen indicator while the screen is on"""
        out = markers(fr, to)
        sm = M[play].get('screen')
        if sm is not None:
            out.append({**scr_ind(None, None), 'pfrom': sm - 0.2, 'pto': sm + 0.9})
        return out

    # ------------------------------------------------------------------------------------------------ helpers
    def B(k):
        return r3(S(k) - 0.25)

    def CH(k):
        return r3(Ee(k - 1) + 0.3)

    sep = lambda a, b, fr, to, color=GOLD: {'type': 'defSep', 'a': a, 'b': b, 'label': True, 'color': color, 'from': fr, 'to': to}
    glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
    blocked = lambda x, y, fr, to: {'type': 'blocked', 'at': E(x, y), 'color': RED, 'from': fr, 'to': to}
    plane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': 1.4, 'from': fr, 'to': to}
    proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                                 'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}
    path = lambda pts, fr, to, color=GOLD, p='O1', dashed=False: {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [E(*q) for q in pts], 'color': color,
                                                                  'dashed': dashed, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
    seg_line = lambda a, b, fr, to, color=GOLD: {'type': 'route', 'player': 'O1', 't0': 0, 't1': 0, 'pts': [E(*a), E(*b)], 'color': color,
                                                 'dashed': True, 'width': 0.3, 'noHead': True, 'from': fr, 'to': to}
    scr = lambda p, fr=None, to=None, **kw: {'type': 'screen', 'player': p, 'n': 1, 'flat': True, 'from': fr, 'to': to, **kw}

    def mv(play, p0, p1, t0, t1, cams, ov=(), scr_=(), sid=None, hold0=0.0):
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams, list(ov), list(scr_))

    FIRST = [3, 9, 16, 23, 28, 35, 41, 48, 54, 61, 67, 83]          # chapters 1-12 (lines 0-2 = intro, no chapter card)
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_TOP = cam((-4.2, 4.2, 3.6, 11.4), pitch=42, safe=(0.05, 0.05, 0.12, 0.22))          # top + elbows (ball screen area)
    CAM_TOPP = cam((-4.2, 4.2, 3.6, 11.4), pitch=42, safe=(0.05, 0.36, 0.12, 0.22))
    CAM_TOPL = cam((-4.2, 4.2, 3.6, 11.4), pitch=42, safe=(0.38, 0.05, 0.12, 0.22))
    CAM_HALF = cam((-7.2, 7.2, -0.1, 11.4), pitch=58, safe=(0.03, 0.03, 0.10, 0.17))         # high, near-overhead: the shape
    CAM_GAME = {**CAM_MAIN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub, at=None):
        cut['ch%d' % n] = at if at is not None else (seg(k)[0] if k else r3(S(0) - 0.1))
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def bscreen(play):
        return [scr(s['screener'], pfrom=s['t_set'] - 0.1, pto=s['t_off'] + 0.3) for s in PL[play]['learnMeta']['screens'] if s['kind'] == 'ball']

    def pz(play, t0, t1):
        out = []
        for e in PL[play]['ball']:
            if e['type'] == 'pass':
                bad = e.get('intercept') or e['to'].startswith('X')
                out.append(dash(e['from'], e['to'], e['t0'], e['t1'], t0, t1, RED if bad else WHITE))
        return out

    def std(play, t0, t1):
        return markers(t0, t1) + bscreen(play) + pz(play, t0, t1)

    def sh(sid, k, play, p0, p1, c, ov=(), sc=(), anchors=None, t0=None, t1=None):
        a, b = seg(k)
        t0 = a if t0 is None else t0
        t1 = b if t1 is None else t1
        an = anchors or [(t0, p0), (t1 - 0.15, p1)]
        return clip(sid, t0, t1, play, an, c if isinstance(c, list) else same(c, t0, t1), std(play, t0, t1) + list(ov), list(sc))

    def adv(fr, to, gone=None, big='4 v 3', label='BEHIND THE BALL'):
        kw = {'big': big, 'label': label}
        if gone is not None:
            kw['gone'] = r3(gone)
        item('adv', fr, to, **kw)

    # ------------------------------------------------------------------------------------------------ Horns helpers
    TOPc, ELL, ELR, COL, COR = (0.0, 9.45), (-2.45, 5.95), (2.45, 5.95), (-6.7, 1.35), (6.7, 1.35)

    def horns_shape(fr, to, color=GOLD):
        """the formation indicator: the two horns (top -> each elbow) + the corner spots"""
        return [seg_line(TOPc, ELL, fr, to, color), seg_line(TOPc, ELR, fr, to, color),
                space(*COL, fr, to, 0.75, color=color), space(*COR, fr, to, 0.75, color=color)]

    def scr_all(play, kinds=('ball', 'back', 'flare', 'off-ball')):
        return [scr(s['screener'], pfrom=s['t_set'] - 0.1, pto=s['t_off'] + 0.3) for s in PL[play]['learnMeta']['screens'] if s['kind'] in kinds]

    def std(play, t0, t1):
        return markers(t0, t1) + scr_all(play) + pz(play, t0, t1)

    def name(k, text, sub, kicker, tone='gold', t1=None):
        item('name', S(k) - 0.1, t1 if t1 is not None else seg(k)[1], text=text, sub=sub, kicker=kicker, tone=tone)

    def cap(fr, to, text, tone=None):
        item('caption', fr, to, text=text, **({'tone': tone} if tone else {}))

    m = M
    al, bs, pr, tg = m['align'], m['badspace'], m['pnr'], m['tag']
    rp, rp2, bd, dh = m['rollpop'], m['rollpop2'], m['bd'], m['dho']
    sp, spp, fl, fls = m['spain'], m['spainpop'], m['flare'], m['flareslip']

    # =========================================================================================== INTRO (lines 0-2)
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE HORNS', 'OFFENSE'],
         sub='One start. Many actions. Read the defense.', code='E2AL-050')
    cut['intro'] = 0.0
    t0, t1 = 0.0, B(2)
    clip('00-align', t0, t1, 'align', [(0.0, 0.0), (max(0.3, S(0) - 2.7), 0.0001), (S(0) - 0.1, al['horns'] - 0.05), (t1 - 0.15, al['horns'] + (t1 - S(0)) * 0.6)],
         [key(0, CAM_INTRO), key(S(0) - 0.4, CAM_INTRO), key(W(0, 'One'), CAM_HALF), key(t1, push(CAM_HALF, 0.97), 'linear')],
         markers(S(0) - 0.5, t1) + horns_shape(W(0, 'One') - 0.2, t1)
         + [ring('O4', W(0, 'elbows') - 0.4, t1, GOLD, 1.0, True), ring('O5', W(0, 'elbows') - 0.4, t1, GOLD, 1.0, True),
            ring('O2', W(0, 'corners') - 0.4, t1, WHITE, 0.95), ring('O3', W(0, 'corners') - 0.4, t1, WHITE, 0.95),
            ring('O1', W(0, 'ball') - 0.3, t1, GOLD, 1.0, True)])
    cap(S(0), Ee(0) + 0.3, 'TWO AT THE ELBOWS · TWO IN THE CORNERS · ONE AT THE TOP')
    cap(S(1), t1, 'HORNS: NOT ONE PLAY · A START FOR MANY')
    t0, t1 = seg(2)
    sh('00-preview', 2, 'tag', tg['go'] - 0.4, tg['shot_in'] + 0.3, CAM_PANEL, [ring('O3', W(2, 'keep') - 0.2, t1, GOLD, 1.0, True)])
    item('point', W(2, 'How') - 0.3, t1 + 0.1, heading='The Horns offense', items=[
        {'text': 'Run it', 'at': r3(W(2, 'run') - 0.05)}, {'text': 'Read it', 'at': r3(W(2, 'read') - 0.05)},
        {'text': 'Keep the advantage', 'at': r3(W(2, 'keep') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 01 ALIGNMENT (3-8)
    chapter(1, 3, 'UNDERSTANDING THE HORNS ALIGNMENT', 'Five spots. One start.')
    A0 = al['horns']
    t0, t1 = seg(3)
    sh('01-bh', 3, 'align', A0, A0 + 1.0, CAM_TOP, [ring('O1', S(3), t1, GOLD, 1.0, True)], [pin('O1', 'BALL HANDLER · TOP OF THE KEY', S(3), t1, 'gold')])
    t0, t1 = seg(4)
    sh('01-elbows', 4, 'align', A0 + 1.0, A0 + 2.0, CAM_TOP, [ring('O4', S(4), t1, GOLD, 1.0, True), ring('O5', S(4), t1, GOLD, 1.0, True),
                                                          seg_line(TOPc, ELL, S(4), t1), seg_line(TOPc, ELR, S(4), t1)],
       [pin('O4', 'ELBOW', S(4), t1, 'gold'), pin('O5', 'ELBOW', S(4), t1, 'gold')])
    t0, t1 = seg(5)
    sh('01-corners', 5, 'align', A0 + 2.0, A0 + 3.0, CAM_MAIN, [ring('O2', S(5), t1, GOLD, 1.0, True), ring('O3', S(5), t1, GOLD, 1.0, True)],
       [{**pin('O3', 'CORNER SHOOTER', S(5), t1, 'gold'), 'z': 0.0, 'dy': 78}, {**pin('O2', 'CORNER SHOOTER', S(5), t1, 'gold'), 'z': 0.0, 'dy': 78}])
    t0, t1 = seg(6)
    sh('01-sym', 6, 'align', A0 + 3.0, A0 + 4.0, CAM_HALF, horns_shape(S(6), t1) + [seg_line((0.0, 0.6), (0.0, 11.2), W(6, 'symmetrical') - 0.2, t1, WHITE)])
    cap(S(6), W(6, 'defense') - 0.1, 'SYMMETRICAL SHAPE')
    cap(W(6, 'defense'), t1, 'THE DEFENSE CANNOT LOAD ONE SIDE')
    t0, t1 = seg(7)
    sh('01-menu', 7, 'align', A0 + 4.0, A0 + 4.6, CAM_MAIN)
    item('diagram', t0 + 0.2, t1 + 0.3, heading='ONE START · THREE DIRECTIONS', cols=3, panels=[
        {'play': 'pnr', 't0': pr['set'] - 0.2, 't1': pr['p_roll_c'], 'label': 'GO RIGHT', 'sub': 'right-elbow ball screen', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2},
        {'play': 'pnr-l', 't0': pr['set'] - 0.2, 't1': pr['p_roll_c'], 'label': 'GO LEFT', 'sub': 'left-elbow ball screen', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2},
        {'play': 'dho', 't0': dh['p_entry'] - 0.2, 't1': dh['ho_c'] + 0.6, 'label': 'ELBOW ENTRY', 'sub': 'play through the elbow', 'tone': 'white', 'ring': ['O4'], 'trail': 1.2}])
    t0, t1 = seg(8)
    sh('01-hidden', 8, 'align', A0 + 4.6, DUR['align'], CAM_HALF, horns_shape(S(8), t1) + [ring(x, W(8, 'not') - 0.2, t1, WHITE, 0.9) for x in DEF])
    cap(S(8), W(8, 'not') - 0.1, 'THE DEFENSE SEES THE FORMATION…')
    cap(W(8, 'not'), t1, '…BUT NOT THE ACTION')

    # =========================================================================================== 02 SPACING & ROLES (9-15)
    chapter(2, 9, 'INITIAL SPACING AND ROLES', 'Every player has a job.')
    t0, t1 = seg(9)
    sh('02-jobs', 9, 'align', A0, A0 + 1.2, CAM_MAIN, [ring(x, S(9), t1, GOLD, 0.95) for x in OFF])
    cap(S(9), t1, 'EVERY PLAYER HAS A JOB')
    t0, t1 = seg(10)
    sh('02-bh', 10, 'pnr', 0.4, pr['go'] + 0.2, CAM_TOPL, [ring('O1', S(10), t1, GOLD, 1.0, True)])
    name(10, 'BALL HANDLER', 'reads the defense, picks the side', 'ROLE 1', 'gold')
    t0, t1 = seg(11)
    sh('02-conn', 11, 'rollpop2', rp2['set'] - 0.3, rp2['p_roll_c'] + 0.3, CAM_LEFT, [ring('O4', S(11), t1, GOLD, 1.0, True), ring('O5', S(11), t1, GOLD, 1.0, True)])
    name(11, 'ELBOWS', 'screen · roll · pop · receive: the connectors', 'ROLE 2', 'gold')
    t0, t1 = seg(12)
    sh('02-corners', 12, 'tag', tg['tag'] - 0.4, tg['shot_in'] + 0.3, CAM_LEFT, [ring('O2', S(12), t1, GOLD, 1.0), ring('O3', S(12), t1, GOLD, 1.0, True)])
    name(12, 'CORNERS', 'space the floor · punish the help with the three', 'ROLE 3', 'gold')
    t0, t1 = seg(13)
    clip('02-pop', t0, W(13, 'rolling') - 0.25, 'rollpop', [(t0, rp['go']), (W(13, 'rolling') - 0.4, rp['shot_in'] + 0.2)], same(CAM_LEFT, t0, W(13, 'rolling') - 0.25),
         std('rollpop', t0, W(13, 'rolling') - 0.25) + [ring('O4', W(13, 'shooting') - 0.2, W(13, 'rolling') - 0.25, GOLD, 1.0, True)])
    clip('02-dive', W(13, 'rolling') - 0.25, t1, 'rollpop2', [(W(13, 'rolling') - 0.25, rp2['roll'] - 0.2), (t1 - 0.15, rp2['layup_in'] + 0.2)], same(CAM_LEFT, W(13, 'rolling') - 0.25, t1),
         std('rollpop2', W(13, 'rolling') - 0.25, t1) + [ring('O5', W(13, 'rolling') - 0.25, t1, GOLD, 1.0, True)])
    item('name', S(13) - 0.1, W(13, 'rolling') - 0.3, text='PERSONNEL', sub='a shooting big pops', kicker='THE MENU', tone='gold')
    item('name', W(13, 'rolling') - 0.25, t1, text='PERSONNEL', sub='a rolling big dives', kicker='THE MENU', tone='gold')
    t0, t1 = seg(14)
    sh('02-bad', 14, 'badspace', 0.5, bs['horns'] + 2.5, CAM_HALF,
       [ring('X2', W(14, 'One') - 0.3, t1, RED, 1.0, True), ring('X3', W(14, 'One') - 0.3, t1, RED, 1.0, True),
        band(['O3', 'X3', 'O4'], W(14, 'One') - 0.3, t1, RED, 0.2), band(['O2', 'X2', 'O5'], W(14, 'One') - 0.3, t1, RED, 0.2)])
    item('verdict', S(14) - 0.3, t1, kind='mistake', label='POOR SPACING', hold=1.4)
    cap(S(14) + 0.1, t1, 'CORNERS DRIFT UP · ELBOWS TOO CLOSE · ONE DEFENDER GUARDS TWO', 'red')
    t0, t1 = seg(15)
    sh('02-good', 15, 'align', A0 + 0.2, A0 + 2.4, CAM_HALF, horns_shape(S(15), t1) + [sep('O3', 'X3', W(15, 'Every') - 0.2, t1), sep('O2', 'X2', W(15, 'Every') - 0.2, t1),
                                                                                  sep('O4', 'X4', W(15, 'Every') - 0.2, t1, WHITE), sep('O5', 'X5', W(15, 'Every') - 0.2, t1, WHITE)])
    item('verdict', S(15) - 0.3, t1, kind='correct', label='GOOD SPACING', hold=1.4)
    cap(S(15) + 0.1, t1, 'CORNERS DEEP · ELBOWS WIDE · EVERY HELPER HAS A LONG WAY TO GO')

    # =========================================================================================== 03 PICK AND ROLL (16-22)
    chapter(3, 16, 'HORNS PICK AND ROLL', 'Use either elbow.')
    t0, t1 = seg(16)
    sh('03-in', 16, 'pnr', 0.6, pr['set'], CAM_TOP, horns_shape(S(16), t1) + [ring('O5', S(16), t1, GOLD, 1.0, True)])
    t0, t1 = seg(17)
    sh('03-left', 17, 'pnr-l', 0.5, pr['roll'] + 0.4, CAM_TOP, [ring('O5', S(17), t1, GOLD, 1.0, True)])
    cap(S(17), t1, 'EITHER ELBOW · PICK THE BETTER MATCHUP')
    t0, t1 = seg(18)
    sh('03-hip', 18, 'pnr', pr['set'] - 0.5, pr['go'] + 0.9, [key(t0, push(CAM_TOP, 0.9)), key(t1, push(CAM_TOP, 0.84), 'linear')],
       [ring('X1', S(18), t1, RED, 0.95)], [pin('O5', 'ON THE HIP', S(18), W(18, 'turns') - 0.1, 'gold'), pin('O1', 'TURN THE CORNER', W(18, 'turns'), t1, 'gold')],
       anchors=[(t0, pr['set'] - 0.5), (W(18, 'turns'), pr['go'] + 0.1), (t1 - 0.15, pr['go'] + 0.9)])
    item('badge', S(18) - 0.1, t1, text='SLOW MOTION', tone='white')
    t0, t1 = seg(19)
    sh('03-roll', 19, 'pnr', pr['go'] + 0.2, pr['p_roll'] + 0.1, CAM_TOP, [proute('O5', pr['roll'], pr['p_roll_c'], pr['roll'], pr['p_roll'] + 0.1), ring('O5', S(19), t1, GOLD, 1.0, True)])
    cap(S(19), t1, 'THE SCREENER ROLLS HARD TO THE RIM')
    t0, t1 = seg(20)
    sh('03-space', 20, 'pnr', pr['go'], pr['p_roll'], CAM_MAIN, [proute('O4', pr['o4top'], pr['o4top'] + 1.2, pr['go'], pr['p_roll'], WHITE),
                                                            ring('O4', S(20), t1, WHITE, 1.0), ring('O2', W(20, 'corners') - 0.2, t1, GOLD, 1.0), ring('O3', W(20, 'corners') - 0.2, t1, GOLD, 1.0)])
    cap(S(20), t1, 'THE OTHER ELBOW SPACES TO THE TOP · CORNERS STAY WIDE')
    t0, t1 = seg(21)
    sh('03-home', 21, 'pnr', pr['p_roll'] - 0.5, pr['layup_in'] + 0.3, CAM_MAIN, [ring('X3', S(21), t1, WHITE, 1.0), ring('O5', W(21, 'hit') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(21), t1, 'THE HELPER STAYS HOME → HIT THE ROLLER')
    t0, t1 = seg(22)
    sh('03-tag', 22, 'tag', tg['tag'] - 0.3, tg['shot_in'] + 0.3, CAM_MAIN, [ring('X3', S(22), t1, RED, 1.0, True), ring('O3', W(22, 'skip') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(22), t1, 'THE WEAK-SIDE CORNER TAGS → SKIP PASS')

    # =========================================================================================== 04 PICK AND POP (23-27)
    chapter(4, 23, 'HORNS PICK AND POP', 'Roll and pop together.')
    t0, t1 = seg(23)
    sh('04-in', 23, 'rollpop', 0.6, rp['set'], CAM_MAIN, [ring('O4', S(23), t1, GOLD, 1.0), ring('O5', S(23), t1, GOLD, 1.0)])
    t0, t1 = seg(24)
    sh('04-two', 24, 'rollpop', rp['set'] - 0.2, rp['p_pop'], CAM_MAIN,
       [proute('O5', rp['roll'], rp['p_pop'], rp['roll'], rp['p_pop']), proute('O4', rp['pop'], rp['p_pop'], rp['pop'], rp['p_pop'], WHITE)],
       [pin('O5', 'ROLL', W(24, 'rolls') - 0.2, t1, 'gold'), pin('O4', 'POP', W(24, 'pops') - 0.2, t1, 'white')])
    t0, t1 = seg(25)
    sh('04-threats', 25, 'rollpop2', rp2['roll'], rp2['p_roll'] - 0.1, CAM_MAIN,
       [ring('O4', S(25), t1, GOLD, 1.0, True), ring('O5', S(25), t1, GOLD, 1.0, True), ring('X4', W(25, 'defenders') - 0.2, t1, WHITE, 0.95),
        ring('X5', W(25, 'defenders') - 0.2, t1, WHITE, 0.95)])
    cap(S(25) - 0.2, W(25, 'defenders') - 0.25, 'TWO THREATS')   # V2 SYS-7: 0.2 s earlier (reading time)
    cap(W(25, 'defenders') - 0.2, t1, 'TWO DEFENDERS · DIFFERENT JOBS')
    t0, t1 = seg(26)
    sh('04-help', 26, 'rollpop', rp['help'] - 0.3, rp['shot_in'] + 0.3, CAM_MAIN, [ring('X4', S(26), t1, RED, 1.0, True), ring('O4', W(26, 'shooter') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(26), t1, 'THE POP DEFENDER HELPS → THE SHOOTER IS OPEN')
    t0, t1 = seg(27)
    sh('04-home', 27, 'rollpop2', rp2['roll'], rp2['layup_in'] + 0.3, CAM_MAIN, [ring('X4', S(27), t1, WHITE, 1.0), ring('O5', W(27, 'roller') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(27), W(27, 'Spacing') - 0.1, 'HE STAYS HOME → ROLLER OPEN')
    cap(W(27, 'Spacing'), t1, 'SPACING MAKES BOTH WORK')

    # =========================================================================================== 05 ELBOW ENTRY (28-34)
    chapter(5, 28, 'THE ELBOW ENTRY', 'Play through the elbow.')
    sl, hl, dp = m['split'], m['hilo'], m['dhopnr']
    t0, t1 = seg(28)
    sh('05-in', 28, 'bd', 0.5, bd['p_entry_c'] + 0.5, CAM_TOP, [ring('O4', S(28), t1, GOLD, 1.0, True)])
    cap(S(28), t1, 'THE OFFENSE PLAYS THROUGH THE ELBOW')
    t0, t1 = seg(29)
    sh('05-sees', 29, 'bd', bd['p_entry_c'] + 0.3, bd['p_entry_c'] + 1.3, CAM_MAIN,
       [plane('O4', 'O3', W(29, 'wing') - 0.2, t1), plane('O4', 'O2', W(29, 'corner') - 0.2, t1, WHITE), glow(0.0, 1.575, W(29, 'rim') - 0.2, t1, 1.3)])
    cap(S(29), t1, 'THE ELBOW SEES THE WING · THE CORNER · THE RIM')
    t0, t1 = seg(30)
    sh('05-bd', 30, 'bd', bd['cut'] - 0.6, bd['layup_in'] + 0.3, CAM_LEFT, [ring('X3', S(30), t1, RED, 1.0), proute('O3', bd['cut'], bd['gather'], bd['cut'], bd['layup'])])
    name(30, 'BACKDOOR', 'the wing is denied: cut behind', 'ELBOW ENTRY', 'gold')
    t0, t1 = seg(31)
    sh('05-dho', 31, 'dho', dh['p_entry_c'], dh['ho_c'] + 1.0, CAM_LEFT, [ring('O4', S(31), t1, GOLD, 1.0, True)])
    name(31, 'HANDOFF', 'the elbow dribbles into a handoff', 'ELBOW ENTRY', 'gold')
    t0, t1 = seg(32)
    sh('05-split', 32, 'split', sl['p_entry_c'] - 0.2, sl['shot_in'] + 0.2, CAM_LEFT, [ring('O1', S(32), t1, GOLD, 1.0, True), ring('O4', W(32, 'cut') - 0.2, t1, GOLD, 1.0)])
    name(32, 'SPLIT', 'the passer screens away, then cuts', 'ELBOW ENTRY', 'gold')
    t0, t1 = seg(33)
    sh('05-hilo', 33, 'hilo', hl['p_entry_c'] - 0.3, hl['layup_in'] + 0.3, CAM_LEFT, [ring('O5', S(33), t1, GOLD, 1.0, True)])
    name(33, 'HIGH-LOW', 'the other big seals: pass over the top', 'ELBOW ENTRY', 'gold')
    t0, t1 = seg(34)
    sh('05-next', 34, 'dhopnr', dp['contained'], dp['p_roll2_c'] + 0.4, CAM_LEFT, [ring('O5', S(34), t1, GOLD, 1.0, True)])
    name(34, 'SECOND SCREEN', 'flow into the next action', 'ELBOW ENTRY', 'white')

    # =========================================================================================== 06 SPAIN (35-40)
    chapter(6, 35, 'HORNS INTO SPAIN PICK AND ROLL', 'Three players, one action.')
    t0, t1 = seg(35)
    sh('06-in', 35, 'spain', 0.6, sp['set'] + 0.2, CAM_TOP, horns_shape(S(35), t1))
    t0, t1 = seg(36)
    sh('06-drop', 36, 'spain', sp['set'] - 0.3, sp['spain'] + 0.1, CAM_TOP, [ring('O5', S(36), t1, GOLD, 1.0), ring('O4', W(36, 'drops') - 0.2, t1, GOLD, 1.0, True),
                                                                        proute('O4', 1.0, sp['spain'], sp['set'] - 0.3, sp['spain'] + 0.1, WHITE)])
    cap(S(36), W(36, 'drops') - 0.1, 'ONE ELBOW: THE BALL SCREEN')
    cap(W(36, 'drops') - 0.1, t1, 'THE OTHER DROPS BEHIND IT')
    t0, t1 = seg(37)
    sh('06-back', 37, 'spain', sp['spain'] - 0.2, sp['pop'] + 0.7, [key(t0, push(CAM_TOP, 0.9)), key(t1, push(CAM_TOP, 0.86), 'linear')],
       [ring('X5', S(37), t1, RED, 1.0, True)], [pin('O4', 'BACK SCREEN', S(37), W(37, 'pops') - 0.1, 'gold'), pin('O4', 'POP', W(37, 'pops'), t1, 'white')],
       anchors=[(t0, sp['spain'] - 0.2), (W(37, 'pops'), sp['pop']), (t1 - 0.15, sp['pop'] + 0.7)])
    item('badge', S(37) - 0.1, t1, text='SLOW MOTION', tone='white')
    t0, t1 = seg(38)
    sh('06-three', 38, 'spain', sp['spain_hit'], sp['p_roll'], CAM_MAIN, [band(['O1', 'O5', 'O4'], S(38), t1, GOLD, 0.16)])
    cap(S(38), W(38, 'The') - 0.1, 'THREE PLAYERS, ONE ACTION')
    cap(W(38, 'The'), t1, 'THE DEFENSE MUST CHOOSE')
    t0, t1 = seg(39)
    sh('06-roller', 39, 'spain', sp['spain_hit'] - 0.2, sp['layup_in'] + 0.3, CAM_MAIN, [ring('X5', S(39), t1, RED, 1.0, True), ring('O5', W(39, 'roller') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(39), t1, 'THE BIG IS CAUGHT → THE ROLLER IS FREE')
    t0, t1 = seg(40)
    sh('06-pop', 40, 'spainpop', spp['help'] - 0.3, spp['shot_in'] + 0.3, CAM_MAIN, [ring('X4', S(40), t1, RED, 1.0, True), ring('O4', W(40, 'pop') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(40), t1, 'THE HELP COMES TO THE ROLL → THE POP IS OPEN')

    # =========================================================================================== 07 DHO (41-47)
    chapter(7, 41, 'HORNS INTO THE DRIBBLE HANDOFF', 'Entry, dribble, handoff.')
    kp, db_, sl_ = m['keep'], m['dhobd'], m['slip']
    t0, t1 = seg(41)
    sh('07-in', 41, 'dho', 0.6, dh['p_entry_c'] + 0.3, CAM_TOP, [ring('O4', S(41), t1, GOLD, 1.0, True)])
    t0, t1 = seg(42)
    sh('07-ho', 42, 'dho', dh['p_entry'] - 0.2, dh['ho_c'] + 0.7, CAM_TOP, [proute('O4', dh['bring'], dh['ho'], dh['p_entry'], dh['ho']), ring('O3', W(42, 'hands') - 0.3, t1, GOLD, 1.0, True)],
       anchors=[(t0, dh['p_entry'] - 0.2), (W(42, 'dribbles'), dh['bring']), (W(42, 'hands'), dh['ho'] - 0.1), (t1 - 0.15, dh['ho_c'] + 0.7)])
    t0, t1 = seg(43)
    sh('07-jump', 43, 'keep', kp['jump'] - 0.7, kp['fake'] + 0.1, CAM_TOP, [ring('X3', S(43), t1, RED, 1.0, True), ring('X4', S(43), t1, RED, 1.0, True)])
    cap(S(43), t1, 'THE DEFENSE JUMPS THE HANDOFF → COUNTER IT', 'red')
    t0, t1 = seg(44)
    sh('07-keep', 44, 'keep', kp['fake'] - 0.4, kp['layup_in'] + 0.3, CAM_LEFT, [ring('O4', S(44), t1, GOLD, 1.0, True)])
    name(44, 'FAKE HANDOFF', 'keep it, drive the gap', 'COUNTER 1', 'gold')
    t0, t1 = seg(45)
    sh('07-bd', 45, 'dhobd', db_['overplay'], db_['layup_in'] + 0.3, CAM_LEFT, [ring('X3', S(45), t1, RED, 1.0), ring('O3', W(45, 'cut') - 0.2, t1, GOLD, 1.0, True)])
    name(45, 'BACKDOOR', 'he overplays: cut behind him', 'COUNTER 2', 'gold')
    t0, t1 = seg(46)
    sh('07-slip', 46, 'slip', sl_['jump'] - 0.3, sl_['layup_in'] + 0.3, CAM_LEFT, [ring('X4', S(46), t1, RED, 1.0), ring('O4', W(46, 'slip') - 0.2, t1, GOLD, 1.0, True)])
    name(46, 'SLIP', 'the big defender jumps out: slip to the rim', 'COUNTER 3', 'gold')
    t0, t1 = seg(47)
    sh('07-pnr', 47, 'dhopnr', dp['contained'] - 0.2, dp['layup_in'] + 0.3, CAM_LEFT, [ring('O5', S(47), t1, GOLD, 1.0, True)])
    name(47, 'NEXT SCREEN', 'a second pick and roll', 'COUNTER 4', 'white')

    # =========================================================================================== 08 FLARE (48-53)
    chapter(8, 48, 'THE HORNS FLARE', 'Away from the ball.')
    t0, t1 = seg(48)
    sh('08-in', 48, 'flare', 0.5, fl['p_entry_c'] + 0.2, CAM_TOP, horns_shape(S(48), t1))
    t0, t1 = seg(49)
    sh('08-screen', 49, 'flare', fl['p_entry'] - 0.2, fl['flare_hit'] + 0.2, CAM_TOP, [ring('O5', S(49), t1, GOLD, 1.0), ring('O4', W(49, 'other') - 0.2, t1, GOLD, 1.0, True)],
       [pin('O4', 'FLARE SCREEN', W(49, 'flare') - 0.2, t1, 'gold')])
    t0, t1 = seg(50)
    sh('08-angle', 50, 'flare', fl['flare'] - 0.1, fl['p_skip'] + 0.3, CAM_MAIN,
       [proute('O1', fl['flare'], fl['p_skip_c'], fl['flare'] - 0.1, fl['p_skip'] + 0.3), space(-4.85, 7.65, W(50, 'open') - 0.2, t1, 1.0)])
    cap(S(50), t1, 'THE ANGLE: AWAY FROM THE BALL, TO THE OPEN WING')
    t0, t1 = seg(51)
    sh('08-skip', 51, 'flare', fl['flare_hit'] - 0.4, fl['shot_in'] + 0.3, CAM_MAIN, [ring('O1', W(51, 'skip') - 0.2, t1, GOLD, 1.0, True)],
       anchors=[(t0, fl['flare_hit'] - 0.4), (W(51, 'skip'), fl['p_skip']), (t1 - 0.15, fl['shot_in'] + 0.3)])
    cap(S(51), W(51, 'skip') - 0.1, 'SCREEN ON THE PASS')
    cap(W(51, 'skip'), t1, 'THE SKIP PASS LEADS HIM INTO THE SHOT')
    t0, t1 = seg(52)
    sh('08-low', 52, 'flare', fl['p_skip'] - 0.2, fl['p_skip_c'] + 0.2, CAM_MAIN, [ring('X3', S(52), t1, WHITE, 1.0), ring('X2', S(52), t1, WHITE, 1.0),
                                                                               space(-4.85, 7.65, W(52, 'window') - 0.2, t1, 1.0)])
    cap(S(52), t1, 'THE WEAK SIDE STAYS LOW · THE WINDOW STAYS OPEN')
    t0, t1 = seg(53)
    sh('08-slip', 53, 'flareslip', fls['jump'] - 0.3, fls['layup_in'] + 0.3, CAM_MAIN, [ring('X4', S(53), t1, RED, 1.0, True), ring('O4', W(53, 'slips') - 0.2, t1, GOLD, 1.0, True)])
    cap(S(53), t1, 'FLARE TAKEN AWAY → THE SCREENER SLIPS')

    # =========================================================================================== 09 COVERAGES (54-60)
    chapter(9, 54, 'READING THE COVERAGES', 'Read first. Then act.')
    dr, swt, hg, blz = m['drop'], m['switch'], m['hedge'], m['blitz']
    t0, t1 = seg(54)
    sh('09-in', 54, 'pnr', pr['set'] - 0.6, pr['go'] + 0.4, CAM_TOP, [ring('X5', S(54), t1, WHITE, 1.0, True)], [pin('X5', 'COVERAGE?', W(54, 'adapts') - 0.2, t1, 'white')])
    cap(S(54), W(54, 'It') - 0.1, 'HORNS DOES NOT WIN BY ITSELF')
    cap(W(54, 'It'), t1, 'IT ADAPTS TO THE COVERAGE')
    COVS = [(55, 'drop', dr['set'] - 0.2, dr['shot_in'] + 0.3, 'DROP', 'the big stays back: pull up, or use the pop', ['X5'], 'O1'),
            (56, 'switch', swt['set'] - 0.2, swt['layup_in'] + 0.3, 'SWITCH', 'seal the smaller defender inside', ['X1'], 'O5'),
            (57, 'hedge', hg['set'] - 0.2, hg['layup_in'] + 0.3, 'HEDGE', 'hit the roller early, behind it', ['X5'], 'O5'),
            (58, 'blitz', blz['set'] - 0.2, blz['layup_in'] + 0.3, 'BLITZ', 'short roll: four on three', ['X1', 'X5'], 'O5'),
            (59, 'bd', bd['p_entry'] - 0.1, bd['layup_in'] + 0.3, 'DENIAL', 'aggressive denial: cut backdoor', ['X3'], 'O3')]
    for k, play, p0, p1, txt, sub, rr, rg in COVS:
        t0, t1 = seg(k)
        ov = [ring(x, S(k), t1, RED, 1.0, True) for x in rr] + [ring(rg, S(k) + 1.0, t1, GOLD, 1.0)]
        if play == 'blitz':
            ov.append(band(['O2', 'O3', 'O4', 'O5'], W(58, 'four') - 0.2, t1, GOLD, 0.12))
        sc = []
        if play == 'drop':   # V3 (owner 20 Dec, 3:52): the big stays back on the roll, the window is O1's pull-up
            sc = [{**pin('X5', 'PROTECTS THE ROLL', None, None, 'white'), 'pfrom': dr['roll'] + 0.4, 'pto': dr['shot'] - 0.35},
                  {**pin('O1', 'PULL-UP', None, None, 'gold'), 'pfrom': dr['shot'] - 0.3, 'pto': dr['shot_in'] + 0.3}]
        sh(f'09-{play}', k, play, p0, p1, CAM_LEFT, ov, sc)
        name(k, txt, sub, 'COVERAGE', 'gold')
    t0, t1 = seg(60)
    sh('09-read', 60, 'pnr', pr['go'] - 0.2, pr['go'] + 0.4, CAM_MAIN)
    item('diagram', t0 + 0.15, t1 + 0.3, heading='READ THE COVERAGE FIRST · THEN CHOOSE THE ACTION', cols=5, panels=[
        {'play': 'drop', 't0': dr['go'], 't1': dr['shot_in'], 'label': 'DROP', 'sub': 'pull-up · pop', 'tone': 'gold', 'ring': ['O1'], 'trail': 1.2},
        {'play': 'switch', 't0': swt['go'], 't1': swt['p_post_c'] + 0.3, 'label': 'SWITCH', 'sub': 'seal inside', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2},
        {'play': 'hedge', 't0': hg['go'], 't1': hg['p_roll_c'] + 0.3, 'label': 'HEDGE', 'sub': 'early roll pass', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2},
        {'play': 'blitz', 't0': blz['trap'], 't1': blz['p_dump_c'] + 0.3, 'label': 'BLITZ', 'sub': 'short roll 4 v 3', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2},
        {'play': 'bd', 't0': bd['cut'] - 0.3, 't1': bd['p_bd_c'] + 0.3, 'label': 'DENIAL', 'sub': 'backdoor', 'tone': 'gold', 'ring': ['O3'], 'trail': 1.2}])

    # =========================================================================================== 10 CONSECUTIVE (61-66)
    chapter(10, 61, 'CONSECUTIVE ACTIONS', 'One advantage leads to the next.')
    bh, rv, dn = m['bsdho'], m['rev'], m['deny2']
    bh2 = m['bsdho2']
    t0, t1 = seg(61)
    # V3 (owner 20 Dec, 4:18): lines 61-62 are ONE continuous possession at game speed (bsdho2): ball screen, the drop
    # big stays with the roller (O5 covered), O1 reverses to O4, O4 dribbles into the handoff with O3 (the 5:28 action).
    # V1/V2 showed only the first 2.7 s of bsdho in line 62: O5 rolled open and the handoff was never on screen.
    t62a, t62b = seg(62)
    wh = W(62, 'handoff') + 0.05
    p_start = r3(bh2['ho'] - 1.08 * (wh - t0))
    clip('10-bsdho', t0, t62b, 'bsdho2', [(t0, p_start), (wh, bh2['ho']), (t62b - 0.15, r3(bh2['ho'] + (t62b - 0.15 - wh)))],
         [key(t0, CAM_MAIN), key(S(62) - 0.7, CAM_MAIN), key(S(62) + 0.2, CAM_LEFT)],
         std('bsdho2', t0, t62b) + [
             {**dash('O1', 'O4', bh2['p_rev'], bh2['p_rev_c'], None, None), 'pfrom': bh2['p_rev'] - 0.1, 'pto': bh2['p_rev_c'] + 0.5},
             proute('O4', bh2['bring'], bh2['ho'], bh2['bring'] - 0.15, bh2['ho'] + 0.3),
             ring('O3', S(62) + 0.8, t62b, GOLD, 1.0, True)],
         [{**pin('X5', 'ROLL COVERED', None, None, 'white'), 'pfrom': bh2['roll'] + 0.5, 'pto': bh2['p_rev_c']}], maxv=1.08)
    cap(S(61), t1, 'THE FIRST ACTION IS RARELY THE LAST')
    CONS = [(62, 'bsdho', bh['set'] - 0.2, bh['shot_in'] + 0.3, 'BALL SCREEN → HANDOFF', 'roll covered: reverse it, hand it off', 'O3'),
            (63, 'flare', fl['p_entry'] - 0.2, fl['shot_in'] + 0.3, 'ELBOW ENTRY → FLARE', 'the entry sets up the flare', 'O1'),
            (64, 'rev', rv['set'] - 0.2, rv['shot_in'] + 0.3, 'PICK AND ROLL → REVERSAL', 'the tag comes: swing it to the weak side', 'O3'),
            (65, 'deny2', dn['denied'] - 0.4, dn['shot_in'] + 0.3, 'DENIED → SECOND SCREEN', 'no entry: the next screen', 'O4')]
    for n, (k, play, p0, p1, txt, sub, rg) in enumerate(CONS):
        t0, t1 = seg(k)
        if k != 62:          # V3: line 62 is the second half of the continuous 10-bsdho clip above
            sh(f'10-{play}', k, play, p0, p1, CAM_LEFT, [ring(rg, S(k) + 0.8, t1, GOLD, 1.0, True)])
        name(k, txt, sub, f'SEQUENCE {n + 1}', 'gold')
    t0, t1 = seg(66)
    sh('10-next', 66, 'dho', dh['p_kick'] - 0.4, dh['shot_in'] + 0.3, CAM_MAIN, [ring('O2', W(66, 'next') - 0.3, t1, GOLD, 1.0, True)])
    cap(S(66), W(66, 'One') - 0.1, 'STAY ORGANIZED')
    cap(W(66, 'One'), t1, 'ONE ADVANTAGE LEADS TO THE NEXT')

    # =========================================================================================== 11 MISTAKES (67-82)
    chapter(11, 67, 'COMMON MISTAKES', 'The mistake → the fix.')
    MIST = [(67, 'm-static', 'STATIC ELBOWS: NOBODY MOVES · THE HELP IS FREE', 'pnr', 'SCREEN · ROLL · OR POP', ['X4', 'X5'], ['O5']),
            (69, 'badspace', 'POOR CORNER SPACING: ONE DEFENDER GUARDS TWO', 'align', 'CORNERS DEEP AND WIDE', ['X2', 'X3'], ['O2', 'O3']),
            (71, 'm-bigs', 'BOTH BIGS ROLL INTO THE SAME SPACE', 'rollpop2', 'ONE ROLLS · ONE POPS', ['O4', 'O5'], ['O4', 'O5']),
            (73, 'm-predet', 'PREDETERMINED READ: THE PASS GOES INTO THE HELP', 'tag', 'READ THE HELP · THEN PASS', ['X3'], ['O3']),
            (75, 'm-angle', 'BAD SCREEN ANGLE: THE DEFENDER GOES OVER THE TOP', 'pnr', 'ON HIS HIP · TOWARD THE DRIVE', ['X1'], ['O5']),
            (77, 'm-moving', 'MOVING SCREEN: OFFENSIVE FOUL', 'pnr', 'FEET SET · STILL BEFORE THE CONTACT', ['O5'], ['O5']),
            (79, 'm-stop', 'STOPPING AFTER ONE ACTION: THE POSSESSION DIES', 'bsdho', 'FLOW INTO THE NEXT ACTION', ['O1'], ['O3']),
            (81, 'm-force', 'FORCING A PASS INTO A CLOSED WINDOW: TURNOVER', 'rev', 'CLOSED? REVERSE THE BALL', ['X4'], ['O4'])]
    starts = {'m-static': 0.4, 'badspace': 0.6, 'm-bigs': m['m-bigs']['go'] - 0.3, 'm-predet': m['m-predet']['roll'] - 0.2, 'm-angle': m['m-angle']['set'] - 0.5,
              'm-moving': 1.2, 'm-stop': m['m-stop']['go'] - 0.2, 'm-force': 0.2}
    goods = {67: (pr['set'] - 0.3, pr['layup_in'] + 0.2), 69: (A0, A0 + 2.0), 71: (rp2['set'] - 0.2, rp2['layup_in']), 73: (tg['tag'] - 0.4, tg['shot_in'] + 0.2),
             75: (pr['set'] - 0.6, pr['go'] + 1.0), 77: (pr['set'] - 0.8, pr['go'] + 0.8), 79: (bh['contained'] - 0.5, bh['shot_in'] + 0.2), 81: (rv['p_rev'] - 0.5, rv['shot_in'] + 0.2)}
    for n, (k, bad, tbad, good, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            p0, p1 = (starts[bad], DUR[bad]) if kind == 'mistake' else goods[k]
            ov = [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            sc = []
            if kind == 'mistake' and bad in ('m-predet', 'm-force'):
                sc = [{**pin(rb[0], 'TURNOVER', None, None, 'red'), 'pfrom': M[bad]['steal'] - 0.05, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'm-moving':
                sc = [{**pin('O5', 'OFFENSIVE FOUL', None, None, 'red'), 'pfrom': M[bad]['foul'], 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'm-stop':
                sc = [{**pin('O1', 'NO NEXT ACTION', None, None, 'red'), 'pfrom': M[bad]['dead'] - 0.4, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'm-angle':
                sc = [{**pin('X1', 'OVER THE TOP', None, None, 'red'), 'pfrom': M[bad]['go'], 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'badspace':
                ov += [band(['O3', 'X3', 'O4'], S(kk), t1, RED, 0.2), band(['O2', 'X2', 'O5'], S(kk), t1, RED, 0.2)]
            if kind == 'correct' and k == 69:
                ov += horns_shape(S(kk), t1)
            sh(f'11-{n + 1}{"a" if kind == "mistake" else "b"}', kk, play, p0, p1, CAM_MAIN, ov, sc)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                cap(max(S(kk), va + 0.35), t1, tbad, 'red')
            else:
                item('verdict', va, t1, kind='correct', label='THE FIX', hold=1.4)
                cap(max(S(kk), va + 0.35), t1, tgood)

    # =========================================================================================== 12 GAMES + SUMMARY (83-92)
    chapter(12, 83, 'GAME POSSESSIONS', 'Four possessions, 5 on 5.')
    # V2 (C-050-4, SYS-7): shorter titles, the replays are not narrated (the caption is read in silence)
    GAMES = [(83, 84, 'g1', 'go', W(84, 'Screen'), 'layup_in', 'roll', 'PICK AND ROLL → LOW MAN LATE', ['X3', 'X5']),
             (85, 86, 'g2', 'help', W(86, 'help'), 'shot_in', 'p_kick', 'HANDOFF → KICK → EXTRA PASS', ['X1', 'X2']),
             (87, 88, 'g3', 'spain', W(88, 'back'), 'layup_in', 'spain', 'SPAIN → THE ROLLER FINISHES', ['X5']),
             (89, 90, 'g4', 'denied', W(89, 'denies'), 'shot_in', 'help', 'DENIED → SECOND SCREEN → OPEN THREE', ['X4'])]
    END_GAMES = r3(S(91) - 1.2)
    for n, (ka, kb, play, amark, aword, emark, rmark, title, rr) in enumerate(GAMES):
        mg = M[play]
        t0 = seg(ka)[0]
        t1 = seg(kb)[1] if n < 3 else END_GAMES
        pstart = max(0.0, mg[amark] - (aword - t0))
        # V2 (C-050-4, SYS-9): the game shot ends on a slow pull-out (V1 pushed in to 0.96: the corner three left the top)
        g_end = r3(aword + (mg[emark] + 0.4 - mg[amark]))
        clip(f'12-g{n + 1}', t0, g_end, play, [(t0, pstart), (g_end, mg[emark] + 0.4)], [key(t0, CAM_GAME), key(g_end, push(CAM_GAME, 1.03), 'linear')],
             std(play, t0, g_end))
        item('badge', max(t0 + 0.1, S(ka) - 0.1), g_end, text='GAME SPEED', tone='white')
        item('caption', S(kb), g_end, text=title)
        r0 = g_end
        rp1 = mg[emark] + 0.3
        rp0 = max(mg[rmark] - 0.6, rp1 - 0.9 * (t1 - 0.15 - r0))
        rc = CAM_MAIN          # V2 (C-050-4, SYS-9): V1 used CAM_TOP for g1/g3, whose region stops above the rim (layup arc out the top)
        clip(f'12-g{n + 1}-replay', r0, t1, play, [(r0, rp0), (t1 - 0.15, rp1)], [key(r0, push(rc, 0.98)), key(t1, push(rc, 0.92), 'linear')],
             std(play, r0, t1) + [ring(x, r0, t1, RED, 1.0, True) for x in rr], maxv=0.9)
        item('badge', r0 + 0.05, t1, text='TACTICAL REPLAY', tone='gold')
        item('caption', r0 + 0.05, t1, text=title)
    cut['summary'] = END_GAMES
    t0 = END_GAMES
    cut['outro'] = r3(S(92) - 0.35)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'align', [(t0, A0 + 0.5), (t1, A0 + 4.5)], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1) + horns_shape(t0 + 0.3, t1))
    item('summary', S(91) - 0.6, t1 + 0.4, heading='THE HORNS OFFENSE', items=[
        {'text': 'VERSATILE STARTS', 'at': r3(W(91, 'Versatile') - 0.1)}, {'text': 'REAL SPACING', 'at': r3(W(91, 'Real') - 0.1)},
        {'text': 'QUALITY SCREENS', 'at': r3(W(91, 'Quality') - 0.1)}, {'text': 'READ THE DEFENSE', 'at': r3(W(91, 'Read') - 0.1)},
        {'text': 'CONNECT THE ACTIONS', 'at': r3(W(91, 'Connect') - 0.1)}, {'text': 'DECIDE TOGETHER', 'at': r3(W(91, 'Decide') - 0.1)}])
    clip('12-end', t1, END, 'align', [(t1, A0 + 4.5), (END, A0 + 4.6)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n])
    item('legend2', S(0) + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs], end=r3(cut['outro']))

    # V2 (C-050-4) SYS-7 (13 Dec 2026, owner QA): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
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

    ep = {'id': 'e2al-050-horns-offense', 'title': 'E2A LEARN 050 - The Horns Offense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'TOP': CAM_TOP, 'GAME': CAM_GAME, 'SUM': CAM_SUM, 'HALF': CAM_HALF}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al050.fit.words.json'))
    ap.add_argument('--voice', default='e2al050/voice.wav')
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
