#!/usr/bin/env python3
"""E2A LEARN 034 - The Short Roll (E2AL-034). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al034.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/shortroll.py on mankit / playkit).

  python3 learn/episodes/E2AL-030/_gen-e2al030.py --voice e2al034/mix.final.wav --out /tmp/e2al34/props.json [--meta M.json]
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
PL = {k.replace('e2al34-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the short roll', 'When to use it', 'The ball handler', 'Receiving the ball',
            'The four-on-three advantage', 'Short-roll reads', 'Off-ball spacing', 'The short roller as a playmaker', 'Common mistakes',
            'Game situations', 'Key principles']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 12.0)       # the ball screen and the trap live high (y 9-11): keep them clear of the captions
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

    FIRST = [0, 3, 8, 13, 19, 25, 29, 35, 41, 47, 59, 65]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    SPOT = (0.5, 6.35)
    CAM_TOP = cam((-3.6, 4.6, 2.4, 12.0), pitch=42, safe=(0.05, 0.05, 0.12, 0.22))          # screen + short-roll area
    CAM_TOPP = cam((-3.6, 4.6, 2.4, 12.0), pitch=42, safe=(0.05, 0.36, 0.12, 0.22))         # + right panel
    CAM_TOPL = cam((-3.6, 4.6, 2.4, 12.0), pitch=42, safe=(0.38, 0.05, 0.12, 0.22))         # + left name card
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

    trap_band = lambda fr, to, color=RED: band(['X1', 'X5'], fr, to, color, 0.22)
    four = lambda fr, to: band(['O2', 'O3', 'O4', 'O5'], fr, to, GOLD, 0.12)
    m = {k: M[k] for k in M}
    r1, r2, r3_, r4 = m['r1'], m['r2'], m['r3'], m['r4']

    # =========================================================================================== 01 INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE SHORT', 'ROLL'],
         sub='Two defenders on the ball. Stop in the space behind the pressure.', code='E2AL-034')
    chapter(1, 0, 'THE SHORT ROLL', 'Punish two on the ball.')
    t0, t1 = 0.0, B(2)
    g = clip('01-r2', t0, t1, 'r2', [(0.0, 1.5), (S(0) - 0.3, 1.5001), (W(0, 'jump') + 0.5, 2.9), (W(1, 'catches'), r2['catch']),
                                     (W(1, 'four') + 0.2, r2['p_dump']), (t1 - 0.3, r2['layup_in'] + 0.4)],
             [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(W(1, 'screener'), CAM_TOP), key(t1, push(CAM_MAIN, 0.98), 'linear')],
             markers(S(0) - 0.4, t1) + bscreen('r2') + pz('r2', S(0), t1)
             + [trap_band(W(0, 'jump') - 0.1, W(1, 'catches')), ring('O5', W(0, 'short', 0) - 0.1, t1, GOLD, 1.0, True),
                space(*SPOT, W(1, 'space') - 0.2, W(1, 'catches') + 0.4, 1.0)])
    adv(W(1, 'four') - 0.1, t1 - 0.2)
    item('caption', S(0), W(0, 'best') - 0.1, text='TWO DEFENDERS JUMP THE BALL', tone='white')
    item('caption', W(0, 'best'), Ee(0) + 0.4, text='THE ANSWER: THE SHORT ROLL')
    item('caption', S(1), Ee(1) + 0.3, text='STOP BEHIND THE PRESSURE · CATCH · PLAY 4 ON 3')
    t0, t1 = seg(2)
    sh('01-r3', 2, 'r3', r3_['catch'] - 0.6, r3_['shot_in'] + 0.3, CAM_PANEL)
    item('point', W(2, 'When') - 0.3, t1 + 0.1, heading='The short roll', items=[
        {'text': 'When to use it', 'at': r3(W(2, 'When') - 0.05)}, {'text': 'How to read the defense', 'at': r3(W(2, 'read') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 02 UNDERSTANDING
    chapter(2, 3, 'UNDERSTANDING THE SHORT ROLL', 'Three choices for the screener.')
    t0, t1 = seg(3)
    sh('02-screen', 3, 'r1', 1.75, 2.2, CAM_TOP, [ring('O5', S(3), t1, GOLD, 1.0, True)], [pin('O5', 'SCREENER', S(3), t1, 'gold')])
    item('caption', S(3), t1, text='AFTER THE BALL SCREEN · THREE CHOICES')
    mf, mp_ = m['full'], m['pop']
    t0, t1 = seg(4)
    sh('02-full', 4, 'full', mf['go'], mf['layup_in'], CAM_LEFT, [proute('O5', mf['roll'], mf['gather'], mf['roll'], mf['layup'])])
    item('name', S(4) - 0.1, t1, text='FULL ROLL', sub='all the way to the rim', kicker='OPTION 1', tone='white')
    t0, t1 = seg(5)
    sh('02-pop', 5, 'pop', mp_['go'], mp_['shot_in'], CAM_LEFT, [proute('O5', mp_['pop'], mp_['p_pop_c'], mp_['pop'], mp_['shot'])])
    item('name', S(5) - 0.1, t1, text='PICK AND POP', sub='out to the three-point line', kicker='OPTION 2', tone='white')
    t0, t1 = seg(6)
    sh('02-short', 6, 'r1', r1['go'] - 0.2, r1['shot_in'] + 0.3, CAM_LEFT,
       [proute('O5', r1['roll'], r1['catch'], r1['roll'], r1['shot']), space(*SPOT, W(6, 'open') - 0.2, t1, 1.0)])
    item('name', S(6) - 0.1, t1, text='SHORT ROLL', sub='stop in the open space between the screen and the basket', kicker='OPTION 3', tone='gold')
    t0, t1 = seg(7)
    sh('07-empty', 7, 'r1', r1['trap'] - 0.3, r1['p_short'] + 0.2, CAM_TOP,
       [trap_band(W(7, 'heavy') - 0.2, t1), space(*SPOT, W(7, 'empty') - 0.4, t1, 1.05)])
    item('caption', S(7), W(7, 'Against') - 0.1, text='WHY THERE?', tone='white')
    item('caption', W(7, 'Against'), t1, text='AGAINST HEAVY PRESSURE · THAT SPACE IS EMPTY')

    # =========================================================================================== 03 WHEN
    chapter(3, 8, 'WHEN TO USE IT', 'Two defenders on the ball.')
    t0, t1 = seg(8)
    sh('03-two', 8, 'r2', r2['attack'] - 0.4, r2['trap'] + 0.6, CAM_TOP, [trap_band(W(8, 'two') - 0.2, t1)])
    item('caption', W(8, 'two') - 0.2, t1, text='TWO DEFENDERS ON THE BALL')
    t0, t1 = seg(9)
    sh('03-blitz', 9, 'r2', r2['set'] - 0.3, r2['p_short'] - 0.2, CAM_LEFT, [ring('X1', S(9), t1, RED, 1.0, True), ring('X5', S(9), t1, RED, 1.0, True)])
    item('name', S(9) - 0.1, t1, text='BLITZ', sub='both defenders trap the ball, high above the screen', kicker='COVERAGE', tone='gold')
    mh = m['hedge']
    t0, t1 = seg(10)
    sh('03-hedge', 10, 'hedge', mh['hedge'] - 0.4, mh['p_kick'], CAM_LEFT,
       [ring('X5', S(10), t1, RED, 1.0, True), proute('X5', mh['recover'], mh['recover'] + 1.2, mh['recover'], mh['p_kick'], RED, True)])
    item('name', S(10) - 0.1, t1, text='HARD HEDGE', sub='the big jumps out to stop the ball, late getting back', kicker='COVERAGE', tone='gold')
    ml = m['level']
    t0, t1 = seg(11)
    sh('03-level', 11, 'level', 0.6, ml['shot_in'] + 0.3, CAM_LEFT, [ring('X5', S(11), t1, RED, 1.0, True)])
    item('name', S(11) - 0.1, t1, text='AT THE LEVEL', sub='high coverage: the big plays at the level of the screen', kicker='COVERAGE', tone='gold')
    t0, t1 = seg(12)
    sh('03-bridge', 12, 'r2', r2['trap'], r2['catch'] + 0.9, CAM_TOP,
       [trap_band(S(12), t1), four(W(12, 'four') - 0.1, t1), ring('O5', W(12, 'bridge') - 0.3, t1, GOLD, 1.05, True)],
       anchors=[(t0, r2['trap']), (W(12, 'bridge') - 0.3, r2['p_short_c'] - 0.1), (t1 - 0.15, r2['catch'] + 0.9)])
    adv(W(12, 'four') - 0.1, t1)
    item('caption', S(12), W(12, 'short') - 0.1, text='2 ON THE BALL = 4 v 3 BEHIND IT')
    item('caption', W(12, 'short'), t1, text='THE SHORT ROLLER IS THE BRIDGE')

    # =========================================================================================== 04 BALL HANDLER
    chapter(4, 13, 'THE BALL HANDLER', 'It starts with him.')
    t0, t1 = seg(13)
    sh('04-bh', 13, 'r2', 0.6, 2.0, CAM_TOP, [ring('O1', S(13), t1, GOLD, 1.0, True)], [pin('O1', 'BALL HANDLER', S(13), t1, 'gold')])
    t0, t1 = seg(14)
    sh('04-balance', 14, 'r2', r2['attack'], r2['trap'] + 0.3, CAM_TOP, [ring('O1', S(14), t1, GOLD, 1.0), trap_band(W(14, 'pressure') - 0.2, t1)])
    item('caption', S(14), t1, text='STAY BALANCED · KEEP YOUR DRIBBLE ALIVE')
    t0, t1 = seg(15)
    sh('04-retreat', 15, 'r2', r2['trap'] + 0.2, r2['p_short'], CAM_TOP,
       [proute('O1', r2['trap'] + 0.3, r2['p_short'], r2['trap'] + 0.2, r2['p_short']), trap_band(S(15), t1)])
    item('caption', S(15), W(15, 'find') - 0.1, text='RETREAT · STRETCH THE TRAP')
    item('caption', W(15, 'find'), t1, text='FIND THE ROLLER')
    t0, t1 = seg(16)
    sh('04-pocket', 16, 'r2', r2['p_short'] - 0.7, r2['catch'] + 0.25, [key(t0, push(CAM_TOP, 0.92)), key(t1, push(CAM_TOP, 0.86), 'linear')],
       [plane('O1', 'O5', S(16), W(16, 'pocket') + 0.3)],
       anchors=[(t0, r2['p_short'] - 0.7), (W(16, 'pocket'), r2['p_short'] - 0.05), (t1 - 0.15, r2['catch'] + 0.25)])
    item('badge', S(16) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(16), W(16, 'pocket') - 0.1, text='CREATE AN ANGLE')
    item('caption', W(16, 'pocket'), t1, text='POCKET PASS · LOW AND QUICK, PAST THE TRAP')
    mo = m['over']
    t0, t1 = seg(17)
    sh('04-over', 17, 'over', mo['p_short'] - 0.6, mo['catch'] + 0.3, [key(t0, push(CAM_TOP, 0.92)), key(t1, push(CAM_TOP, 0.88), 'linear')],
       [trap_band(S(17), t1)])
    item('badge', S(17) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(17), t1, text='HANDS LOW → PASS OVER THE TOP')
    m5 = m['m5']
    t0, t1 = seg(18)
    g = sh('04-late', 18, 'm5', m5['catch'] - 0.2, m5['gone'] + 0.5, CAM_TOP, [ring('O5', S(18), t1, RED, 1.0)],
           anchors=[(t0, m5['catch'] - 0.2), (WE(18, 'late') + 0.1, m5['gone']), (t1 - 0.15, m5['gone'] + 0.5)])
    adv(t0 + 0.2, t1, gone=g(m5['gone']))
    item('caption', S(18), W(18, 'One') - 0.1, text='TIMING IS EVERYTHING')
    item('caption', W(18, 'One'), t1, text='ONE SECOND LATE = THE DEFENSE HAS RECOVERED', tone='red')

    # =========================================================================================== 05 RECEIVING
    chapter(5, 19, 'RECEIVING THE BALL', 'Now the short roller.')
    t0, t1 = seg(19)
    sh('05-roller', 19, 'r1', r1['roll'] - 0.5, r1['roll'] + 0.4, CAM_TOP, [ring('O5', S(19), t1, GOLD, 1.0, True)], [pin('O5', 'SHORT ROLLER', S(19), t1, 'gold')])
    t0, t1 = seg(20)
    sh('05-space', 20, 'r1', r1['roll'] + 0.3, r1['p_short'] + 0.1, CAM_TOP,
       [proute('O5', r1['roll'], r1['catch'], r1['roll'] + 0.3, r1['p_short'] + 0.1), space(*SPOT, W(20, 'open') - 0.2, t1, 1.05),
        ring('X4', W(20, 'away') - 0.2, t1, WHITE, 0.95), ring('X3', W(20, 'away') - 0.2, t1, WHITE, 0.95)])
    item('caption', S(20), t1, text='FIND THE OPEN SPACE · AROUND THE FREE-THROW LINE · AWAY FROM THE HELP')
    t0, t1 = seg(21)
    sh('05-target', 21, 'r1', r1['p_short'] - 0.5, r1['p_short'] + 0.3, [key(t0, push(CAM_TOP, 0.88)), key(t1, push(CAM_TOP, 0.84), 'linear')],
       [ring('O5', S(21), t1, GOLD, 1.0)], [pin('O5', 'HANDS UP · LOW BASE', S(21), t1, 'gold')])
    item('badge', S(21) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(21), t1, text='SHOW YOUR HANDS AS A TARGET · LOW, BALANCED BASE')
    t0, t1 = seg(22)
    sh('05-scan', 22, 'r1', r1['p_short'] + 0.3, r1['catch'] + 0.55, [key(t0, push(CAM_TOP, 0.88)), key(t1, push(CAM_TOP, 0.84), 'linear')],
       [ring('X4', S(22), W(22, 'catch') - 0.1, WHITE, 0.95), ring('X3', S(22), W(22, 'catch') - 0.1, WHITE, 0.95)],
       [pin('O5', 'SCAN', S(22), W(22, 'catch') - 0.1, 'white'), pin('O5', 'OPEN TO THE BASKET', W(22, 'catch'), t1, 'gold')],
       anchors=[(t0, r1['p_short'] + 0.3), (W(22, 'catch'), r1['catch'] - 0.05), (t1 - 0.15, r1['catch'] + 0.55)])
    item('badge', S(22) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(22), W(22, 'catch') - 0.1, text='SCAN BEFORE THE BALL ARRIVES')
    item('caption', W(22, 'catch'), t1, text='CATCH WITH YOUR BODY OPEN TO THE BASKET')
    mlo = m['low']
    t0, t1 = seg(23)
    mid = r3(W(23, 'If', 1) - 0.2)
    clip('05-low', t0, mid, 'low', [(t0, mlo['trap']), (mid - 0.1, mlo['catch'] + 0.3)], same(CAM_TOP, t0, mid),
         std('low', t0, mid) + [ring('X4', S(23), mid, RED, 1.0, True), space(0.0, 4.6, W(23, 'lower') - 0.3, mid, 0.9)])
    clip('05-high', mid, t1, 'r1', [(mid, r1['trap'] + 0.2), (t1 - 0.15, r1['catch'] + 0.3)], same(CAM_TOP, mid, t1),
         std('r1', mid, t1) + [ring('X4', mid, t1, WHITE, 0.95), space(*SPOT, mid + 0.3, t1, 1.0)])
    item('caption', S(23), mid, text='HELP HIGH → RECEIVE LOWER')
    item('caption', mid + 0.05, t1, text='HELP SINKS → STOP HIGHER')
    t0, t1 = seg(24)
    sh('05-decide', 24, 'r1', r1['catch'] - 0.1, r1['shot_in'] + 0.3, CAM_TOPP, [ring('O5', S(24), t1, GOLD, 1.0, True)],
       anchors=[(t0, r1['catch'] - 0.1), (W(24, 'decide'), r1['catch'] + 0.5), (t1 - 0.15, r1['shot_in'] + 0.3)])
    item('point', S(24) - 0.2, t1 + 0.1, heading='On the catch', items=[
        {'text': 'Catch', 'at': r3(W(24, 'Catch') - 0.05)}, {'text': 'Face', 'at': r3(W(24, 'face') - 0.05)},
        {'text': 'Decide', 'at': r3(W(24, 'decide') - 0.05)}, {'text': 'Quickly, under control', 'at': r3(W(24, 'Quickly') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 06 4 ON 3
    chapter(6, 25, 'THE FOUR-ON-THREE', 'Here is the advantage.')
    t0, t1 = seg(25)
    sh('06-two', 25, 'r2', r2['attack'], r2['p_short'] - 0.1, CAM_MAIN, [trap_band(W(25, 'Two') - 0.2, t1)])
    item('caption', W(25, 'Two') - 0.2, t1, text='TWO DEFENDERS ON THE BALL', tone='white')
    t0, t1 = seg(26)
    sh('06-beat', 26, 'r2', r2['p_short'] - 0.1, r2['catch'] + 0.45, CAM_MAIN,
       [trap_band(S(26), t1), four(W(26, 'Behind') - 0.1, t1), ring('X2', W(26, 'three') - 0.1, t1, WHITE, 0.9),
        ring('X3', W(26, 'three') - 0.1, t1, WHITE, 0.9), ring('X4', W(26, 'three') - 0.1, t1, WHITE, 0.9)],
       anchors=[(t0, r2['p_short'] - 0.1), (W(26, 'Behind'), r2['catch']), (t1 - 0.15, r2['catch'] + 0.45)])
    adv(W(26, 'Behind') - 0.1, t1, label='BEHIND THE TRAP')
    item('caption', S(26), W(26, 'Behind') - 0.1, text='BEAT THE TRAP')
    item('caption', W(26, 'Behind'), t1, text='BEHIND IT: 4 ATTACKERS · 3 DEFENDERS')
    t0 = seg(27)[0]
    t1 = seg(28)[1]
    g = clip('06-recover', t0, t1, 'm5', [(t0, m5['catch'] - 0.1), (WE(28, 'seconds') - 0.3, m5['gone'] - 0.3), (WE(28, 'seconds') + 0.15, m5['gone']), (t1 - 0.15, m5['gone'] + 0.9)],
             [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
             std('m5', t0, t1) + [proute('X1', m5['recover'], m5['gone'], m5['catch'], m5['gone'], RED, True),
                                  proute('X5', m5['recover'], m5['gone'], m5['catch'], m5['gone'], RED, True),
                                  ring('X1', W(27, 'trappers') - 0.2, t1, RED, 0.95), ring('X5', W(27, 'trappers') - 0.2, t1, RED, 0.95),
                                  ring('X3', W(27, 'helpers') - 0.2, t1, WHITE, 0.9), ring('X4', W(27, 'helpers') - 0.2, t1, WHITE, 0.9)])
    adv(t0 + 0.1, t1, gone=g(m5['gone']), label='BEHIND THE TRAP')
    item('badge', S(27) - 0.1, WE(28, 'seconds') + 0.15, text='SLOW MOTION', tone='white')
    item('caption', S(27), W(27, 'helpers') - 0.1, text='THE RECOVERY: THE TRAPPERS SPRINT BACK', tone='white')
    item('caption', W(27, 'helpers'), Ee(27) + 0.4, text='… AND THE HELPERS ROTATE', tone='white')
    item('caption', S(28), W(28, 'See') - 0.1, text='THE ADVANTAGE LASTS ABOUT 2 SECONDS')
    item('caption', W(28, 'See'), t1, text='SEE IT ON THE CATCH, OR IT IS GONE', tone='red')

    # =========================================================================================== 07 READS
    chapter(7, 29, 'SHORT-ROLL READS', 'Four reactions. Four reads.')
    t0, t1 = seg(29)
    sh('07-in', 29, 'r2', r2['catch'], r2['catch'] + 0.001, CAM_MAIN)
    item('diagram', t0 + 0.2, t1 + 0.3, heading='FOUR DEFENSIVE REACTIONS · FOUR READS', cols=4, panels=[
        {'play': 'r1', 't0': r1['p_short'], 't1': r1['shot_in'], 'label': 'STAYS DEEP', 'sub': 'short shot', 'tone': 'gold', 'ring': ['O5', 'X4'], 'trail': 1.2},
        {'play': 'r2', 't0': r2['p_short'], 't1': r2['layup_in'], 'label': 'LOW MAN UP', 'sub': 'dump-off', 'tone': 'gold', 'ring': ['O4', 'X4'], 'trail': 1.2},
        {'play': 'r3', 't0': r3_['p_short'], 't1': r3_['shot_in'], 'label': 'WEAK SIDE IN', 'sub': 'kick-out', 'tone': 'gold', 'ring': ['O3', 'X3'], 'trail': 1.2},
        {'play': 'r4', 't0': r4['p_short'], 't1': r4['p_swing_c'], 'label': 'ALL CLOSED', 'sub': 'move it on', 'tone': 'white', 'ring': ['O5'], 'trail': 1.2}])
    READS = [(30, 'r1', r1['p_short'] - 0.2, r1['shot_in'] + 0.4, 'STAYS DEEP', '→ nobody steps up: take the short, open shot', ['X4', 'X3'], WHITE),
             (31, 'r2', r2['p_short'] - 0.2, r2['layup_in'] + 0.4, 'LOW MAN UP', '→ the low man steps up, the rim is empty: pass inside to the dunker spot', ['X4'], RED),
             (32, 'r3', r3_['p_short'] - 0.2, r3_['shot_in'] + 0.4, 'WEAK SIDE IN', '→ the weak side collapses: kick it to the open shooter', ['X3'], RED),
             (33, 'r4', r4['p_short'] - 0.2, r4['end'], 'ALL CLOSED', "→ don't force it: pivot, move the ball on", ['X4', 'X3'], WHITE)]
    for n, (k, play, p0, p1, txt, sub, rr, rc) in enumerate(READS):
        t0, t1 = seg(k)
        sh(f'07-r{n + 1}', k, play, p0, p1, CAM_LEFT, [ring(x, S(k) + 0.6, t1, rc, 1.0, True) for x in rr])
        item('name', S(k) - 0.1, t1, text=txt, sub=sub, kicker=f'READ {n + 1}', tone='gold')
    t0, t1 = seg(34)
    sh('07-eyes', 34, 'r2', r2['catch'] - 0.3, r2['p_dump'] + 0.3, CAM_TOP, [ring('X4', S(34), t1, RED, 1.0, True), ring('X3', W(34, 'then'), t1, WHITE, 1.0, True)],
       [pin('X4', '1 · LOW MAN', S(34), t1, 'gold'), {**pin('X3', '2 · WEAK-SIDE HELPER', W(34, 'then'), t1, 'white'), 'z': 0.0, 'dy': 78}],
       anchors=[(t0, r2['catch'] - 0.3), (W(34, 'They'), r2['p_dump'] - 0.4), (t1 - 0.15, r2['p_dump'] + 0.3)])
    item('caption', S(34), W(34, 'They') - 0.1, text='WATCH THE LOW MAN · THEN THE WEAK-SIDE HELPER')
    item('caption', W(34, 'They'), t1, text='THEY GIVE YOU THE ANSWER')

    # =========================================================================================== 08 SPACING
    chapter(8, 35, 'OFF-BALL SPACING', 'The other three make it work.')
    t0, t1 = seg(35)
    sh('08-three', 35, 'r2', 0.6, r2['trap'], CAM_MAIN, [ring(p, W(35, 'three') - 0.2, t1, GOLD, 1.0) for p in ('O2', 'O3', 'O4')])
    item('caption', W(35, 'three') - 0.2, t1, text='THE OTHER THREE MAKE THE SHORT ROLL WORK')
    t0, t1 = seg(36)
    sh('08-corners', 36, 'r3', r3_['catch'] - 0.4, r3_['p_kick'] + 0.4, CAM_MAIN,
       [ring('O2', S(36), t1, GOLD, 1.0), ring('O3', S(36), t1, GOLD, 1.0), sep('O3', 'X3', S(36) + 0.4, t1), sep('O2', 'X2', S(36) + 0.4, t1)],
       [{**pin('O3', 'CORNER', S(36), t1, 'gold'), 'z': 0.0, 'dy': 78}, {**pin('O2', 'CORNER', S(36), t1, 'gold'), 'z': 0.0, 'dy': 78}])
    item('caption', S(36), t1, text='SHOOTERS IN THE CORNERS KEEP THE HELPERS WIDE')
    t0, t1 = seg(37)
    sh('08-dunker', 37, 'r2', r2['stepup'] - 0.2, r2['layup_in'] + 0.3, CAM_TOP, [ring('X4', S(37), W(37, 'punishes') + 1.0, RED, 1.0, True),
                                                                             ring('O4', W(37, 'punishes'), t1, GOLD, 1.0, True)],
       [pin('O4', 'DUNKER SPOT', S(37), t1, 'gold')])
    item('caption', S(37), t1, text='THE DUNKER SPOT PUNISHES THE LOW MAN FOR STEPPING UP')
    mr = m['reloc']
    t0, t1 = seg(38)
    sh('08-reloc', 38, 'reloc', mr['p_short'] - 0.4, mr['layup_in'] + 0.3, CAM_MAIN,
       [ring('O3', S(38), W(38, 'cuts') - 0.1, GOLD, 1.0), ring('O4', W(38, 'cuts') - 0.2, t1, GOLD, 1.0, True), ring('X4', W(38, 'turns') - 0.3, t1, RED, 0.95),
        proute('O4', mr['p_cut'] - 0.7, mr['gather'], mr['p_cut'] - 0.7, mr['layup'])])
    item('caption', S(38), W(38, 'cuts') - 0.1, text='THE WEAK SIDE RELOCATES INTO VIEW')
    item('caption', W(38, 'cuts'), t1, text='CUT WHEN YOUR DEFENDER TURNS HIS HEAD')
    t0, t1 = seg(39)
    sh('08-outlet', 39, 'r4', r4['catch'] - 0.3, r4['p_out_c'] + 0.6, CAM_MAIN, [ring('O1', S(39), t1, GOLD, 1.0, True)], [pin('O1', 'OUTLET', W(39, 'out') - 0.2, t1, 'gold')])
    item('caption', S(39), t1, text='OUT OF THE TRAP · THE BALL HANDLER BECOMES AN OUTLET')
    mc = m['crowd']
    t0, t1 = seg(40)
    sh('08-crowd', 40, 'crowd', mc['go'] + 0.2, mc['p_back_c'] + 0.4, CAM_MAIN,
       [ring('O3', S(40) + 0.3, t1, RED, 1.0, True), ring('O4', S(40) + 0.3, t1, RED, 1.0, True), glow(-1.2, 3.3, W(40, 'space') - 0.3, t1, 1.5, RED)])
    item('verdict', S(40) - 0.3, t1, kind='mistake', label='THE WRONG WAY', hold=1.4)
    item('caption', S(40) + 0.1, t1, text='TWO PLAYERS DRIFT INTO THE LANE · NO SPACE · THE HELP IS ALREADY THERE', tone='red')

    # =========================================================================================== 09 PLAYMAKER
    chapter(9, 41, 'THE SHORT ROLLER AS A PLAYMAKER', 'A second playmaker.')
    md, mdh, mac, mg3 = m['dk'], m['dho'], m['acl'], m['g3']
    t0, t1 = seg(41)
    sh('09-pm', 41, 'dk', md['p_short'] - 0.3, md['catch'] + 0.3, CAM_TOP, [ring('O5', S(41), t1, GOLD, 1.0, True)], [pin('O5', 'SECOND PLAYMAKER', S(41), t1, 'gold')])
    PM = [(42, 'dk', md['catch'] + 0.2, md['shot_in'] + 0.3, 'DRIVE AND KICK', 'attack the gap, find the shooter', 'O5'),
          (43, 'r2', r2['catch'], r2['layup_in'] + 0.3, 'DUMP-OFF', 'the big inside', 'O4'),
          (44, 'g3', mg3['p_kick'] - 0.4, mg3['shot_in'] + 0.3, 'EXTRA PASS', 'good to great', 'O3'),
          (45, 'dho', mdh['cut'], mdh['p_dho_c'] + 1.4, 'HANDOFF', 'to a cutting guard', 'O2'),
          (46, 'acl', mac['catch'] + 0.1, mac['layup_in'] + 0.3, 'CLOSEOUT', 'attack it: one dribble past a flying defender', 'O5')]
    for k, play, p0, p1, txt, sub, rp in PM:
        t0, t1 = seg(k)
        sh(f'09-{play}', k, play, p0, p1, CAM_LEFT, [ring(rp, S(k), t1, GOLD, 1.0, True)])
        item('name', S(k) - 0.1, t1, text=txt, sub=sub, kicker='PLAYMAKING', tone='gold')

    # =========================================================================================== 10 MISTAKES
    chapter(10, 47, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(47, 'm1', 'ROLLING TOO DEEP: INTO THE HELP, THE SPACE IS WASTED', 'r1', 'STOP IN THE OPEN SPACE', ['O5'], ['O5']),
            (49, 'm2', 'BACK TO THE BASKET: HE CANNOT SEE THE DEFENSE', 'r1', 'CATCH OPEN TO THE RIM', ['O5'], ['O5']),
            (51, 'm3', 'PREDETERMINED PASS: STRAIGHT INTO THE ROTATION', 'r2', 'READ THE LOW MAN FIRST', ['X3'], ['X4']),
            (53, 'm4', 'POOR SPACING: ONE HELPER GUARDS TWO', 'r2', 'CORNER + DUNKER SPOT · WIDE AND DEEP', ['X3'], ['O3', 'O4']),
            (55, 'm5', 'HOLDING THE BALL: THE 4 v 3 IS GONE', 'r1', 'CATCH · FACE · DECIDE', ['O5'], ['O5']),
            (57, 'm6', 'FORCING A CLOSED LANE: TURNOVER', 'r4', 'CLOSED? MOVE IT ON', ['X4'], ['O5'])]
    starts = {'m1': 2.0, 'm2': m['m2']['p_short'] - 0.3, 'm3': m['m3']['p_short'] - 0.2, 'm4': m['m4']['p_short'] - 0.4,
              'm5': m['m5']['catch'] - 0.2, 'm6': m['m6']['p_short'] - 0.2}
    goods = {47: (r1['roll'], r1['shot_in'] + 0.3), 49: (r1['p_short'] - 0.2, r1['shot_in'] + 0.3), 51: (r2['catch'] - 0.3, r2['layup_in'] + 0.3),
             53: (r2['trap'] - 0.3, r2['layup_in']), 55: (r1['catch'] - 0.2, r1['shot_in'] + 0.3), 57: (r4['catch'] - 0.2, r4['p_swing_c'] + 0.4)}
    for n, (k, bad, tbad, good, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            if kind == 'mistake':
                p0, p1 = starts[bad], DUR[bad]
            else:
                p0, p1 = goods[k]
            ov = [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            sc = []
            if kind == 'mistake' and bad in ('m1', 'm3', 'm6'):
                sc = [{**pin('X3' if bad != 'm6' else 'X4', 'TURNOVER', None, None, 'red'), 'pfrom': M[bad]['steal'] - 0.05, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'm2':
                sc = [pin('O5', 'BACK TO THE BASKET', S(kk), t1, 'red')]
            if kind == 'mistake' and bad == 'm1':
                ov.append(space(*SPOT, S(kk), t1, 1.0, color=RED))
            if kind == 'correct' and k == 47:
                ov.append(space(*SPOT, S(kk), t1, 1.0))
            g = sh(f'10-{n + 1}{"a" if kind == "mistake" else "b"}', kk, play, p0, p1, CAM_MAIN, ov, sc)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
                if bad == 'm5':
                    adv(t0 + 0.2, t1, gone=g(M['m5']['gone']))
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 11 GAMES
    chapter(11, 59, 'GAME SITUATIONS', 'Three possessions, 5 on 5.')
    GAMES = [(59, 60, 'g1', 'trap', W(60, 'Two'), 'layup_in', 'p_short', 'BLITZ → POCKET PASS → DUMP-OFF', ['X4']),
             (61, 62, 'g2', 'hedge', W(62, 'hedge'), 'shot_in', 'collapse', 'HEDGE → SHORT ROLL → KICK-OUT', ['X3']),
             (63, 64, 'g3', 'recovered', W(64, 'recovers'), 'shot_in', 'drive', 'RECOVERY → DRIVE → KICK → EXTRA PASS', ['X4', 'X3'])]
    END_GAMES = r3(S(65) - 1.7)
    for n, (ka, kb, play, amark, aword, emark, rmark, title, rr) in enumerate(GAMES):
        mg = M[play]
        t0 = seg(ka)[0]
        t1 = seg(kb)[1] if n < 2 else END_GAMES
        pstart = max(0.0, mg[amark] - (aword - t0))
        g_end = r3(aword + (mg[emark] + 0.4 - mg[amark]))
        clip(f'11-g{n + 1}', t0, g_end, play, [(t0, pstart), (g_end, mg[emark] + 0.4)], [key(t0, CAM_GAME), key(g_end, push(CAM_GAME, 0.96), 'linear')],
             std(play, t0, g_end))
        item('badge', S(ka) - 0.1, g_end, text='GAME SPEED', tone='white')
        item('caption', S(kb), g_end, text=title)
        r0 = g_end
        rp1 = mg[emark] + 0.3
        rp0 = max(mg[rmark] - 0.4, rp1 - 0.9 * (t1 - 0.15 - r0))
        clip(f'11-g{n + 1}-replay', r0, t1, play, [(r0, rp0), (t1 - 0.15, rp1)], [key(r0, push(CAM_TOP if n == 0 else CAM_MAIN, 0.98)), key(t1, push(CAM_TOP if n == 0 else CAM_MAIN, 0.92), 'linear')],
             std(play, r0, t1) + [ring(x, r0, t1, RED, 1.0, True) for x in rr] + [four(r0, r0 + 2.0)], maxv=0.9)
        item('badge', r0 + 0.05, t1, text='TACTICAL REPLAY', tone='gold')
        item('caption', r0 + 0.05, t1, text=title)

    # =========================================================================================== 12 PRINCIPLES + OUTRO
    chapter(12, 65, 'KEY PRINCIPLES', 'Stop. Catch. Read. Decide.', at=END_GAMES)
    t0 = cut['ch12']
    cut['outro'] = r3(S(66) - 0.35)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'r1', [(t0, DUR['r1']), (t1, DUR['r1'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', S(65) - 0.6, t1 + 0.4, heading='THE SHORT ROLL', items=[
        {'text': 'STOP IN THE SPACE BEHIND THE PRESSURE', 'at': r3(W(65, 'Stop') - 0.1)}, {'text': 'CATCH OPEN TO THE RIM', 'at': r3(W(65, 'Catch') - 0.1)},
        {'text': 'READ THE LOW MAN, THEN THE WEAK SIDE', 'at': r3(W(65, 'Read') - 0.1)}, {'text': 'DECIDE FAST: THE ADVANTAGE IS TEMPORARY', 'at': r3(W(65, 'Decide') - 0.1)}])
    clip('12-end', t1, END, 'r1', [(t1, DUR['r1']), (END, DUR['r1'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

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

    ep = {'id': 'e2al-034-short-roll', 'title': 'E2A LEARN 034 - The Short Roll', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 1, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'TOP': CAM_TOP, 'GAME': CAM_GAME, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al034.fit.words.json'))
    ap.add_argument('--voice', default='e2al034/voice.wav')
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
