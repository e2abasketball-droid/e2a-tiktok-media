#!/usr/bin/env python3
"""E2A LEARN 052 - Defensive Rebounding and Box-Out Principles (E2AL-052). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-050 edit
system; shot release, ring contact and rebound flights are drawn with the engine's rebArc (E2A_ReboundTrajectory).

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al050.fit.words.json,
produced by _voice.py from the ONE Nathaniel take; e2al052.est.words.json until the take exists). Plays: plays.py (learn/lib/rebound.py).

  python3 learn/episodes/E2AL-052/_gen-e2al052.py --voice e2al052/mix.final.wav --out /tmp/e2al52/props.json [--meta M.json]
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
PL = {k.replace('e2al52-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Finishing the defensive possession', 'Recognizing the shot', 'Box-out fundamentals',
            'Rebounding against interior players', 'Weak-side rebounding', 'Long rebounds', 'Rebounding after defensive rotations',
            'Securing possession', 'Common mistakes', 'Complete game situations']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09), h=2.0):
    return {'type': 'orbit', **fit_orbit(box(*region, h=h), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.6)        # rebounding lives low (paint, wings, top): the whole half court to the top of the arc
CAM_MAIN = cam(COURT, safe=(0.03, 0.03, 0.10, 0.17))
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.10, 0.17))
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.10, 0.17))            # name card / panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.12))
CAM_CLOSE = cam((-3.8, 3.8, -0.2, 5.4), pitch=34, safe=(0.05, 0.05, 0.13, 0.15))      # the paint: box-outs, seals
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

    FIRST = [3, 7, 12, 20, 26, 32, 38, 45, 51, 65]          # chapters 1-10 (lines 0-2 = intro, no chapter card)
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_PAINT = cam((-4.6, 4.6, -0.2, 9.3), pitch=36, h=3.6, safe=(0.05, 0.05, 0.12, 0.20))        # the paint + short wings
    CAM_PAINTP = cam((-4.6, 4.6, -0.2, 9.3), pitch=36, h=3.6, safe=(0.05, 0.36, 0.12, 0.20))       # panel on the right
    CAM_PAINTL = cam((-4.6, 4.6, -0.2, 9.3), pitch=36, h=3.6, safe=(0.38, 0.05, 0.12, 0.20))       # name card / panel on the left
    CAM_HALF = cam((-7.2, 7.2, -0.1, 9.6), pitch=58, safe=(0.03, 0.03, 0.10, 0.17))          # high, near-overhead: the shape
    CAM_LOW = {**cam((-4.4, 4.4, -0.3, 6.6), pitch=22, safe=(0.05, 0.05, 0.12, 0.22)), 'yaw': 0}   # low, behind the play: the rim and the arc
    CAM_GAME = {**CAM_MAIN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    # V2 (2026-12-13, audit C-052-4 / SYS-9): outlets, leak-outs and the push go up the floor (toward the bottom of the frame):
    # these shots frame the court to y 12.4 with a taller bottom band, so the runners stay in frame and clear of the legend
    RUN = (-7.3, 7.3, -0.1, 12.4)
    CAM_RUN = cam(RUN, safe=(0.03, 0.03, 0.10, 0.23))
    CAM_RUNP = cam(RUN, safe=(0.03, 0.34, 0.10, 0.23))
    CAM_GAMER = {**CAM_RUN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_RUN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub, at=None):
        cut['ch%d' % n] = at if at is not None else (seg(k)[0] if k else r3(S(0) - 0.1))
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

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

    def name(k, text, sub, kicker, tone='gold', t1=None):
        item('name', S(k) - 0.1, t1 if t1 is not None else seg(k)[1], text=text, sub=sub, kicker=kicker, tone=tone)

    def cap(fr, to, text, tone=None):
        item('caption', fr, to, text=text, **({'tone': tone} if tone else {}))


    # ------------------------------------------------------------------------------------------------ rebound layer
    RB = {k: p.get('learnMeta', {}).get('rebound', {}) for k, p in PL.items()}

    def ev(k, typ):
        return next((e for e in PL[k]['ball'] if e['type'] == typ), None)

    def reber(k):
        r = RB[k].get('rebounds') or []
        return r[0]['player'] if r else None

    def pz(play, t0, t1):
        out = []
        for e in PL[play]['ball']:
            if e['type'] == 'pass':
                bad = e.get('intercept') or (e['from'][0] != e['to'][0])
                out.append(dash(e['from'], e['to'], e['t0'], e['t1'], t0, t1, RED if bad else WHITE))
        return out

    def rarc(play, fr, to, ahead=0.35, color=GOLD):
        s, r = ev(play, 'shot'), ev(play, 'reb')
        if not s:
            return []
        return [{'type': 'rebArc', 't0': r3(s['t0']), 't1': r3(r['t1'] if r else s['t1']), 'ahead': ahead, 'rim': True, 'color': color, 'size': 0.04,
                 'from': fr, 'to': to}]

    def boxl(play, color=GOLD, only=None):
        out = []
        for b in RB[play].get('boxouts', []):
            if only and b['x'] not in only:
                continue
            c = color if b.get('legal', True) else RED
            out.append({**cov(b['x'], b['o'], None, None, c), 'pfrom': (b.get('seal') or b['t0'] + 0.6) - 0.05, 'pto': b['t1'] + 0.7})
        return out

    def rr(play, fr, to, color=None):
        p = reber(play)
        if not p:
            return []
        return [ring(p, fr, to, color or (GOLD if p[0] == 'X' else RED), 1.05, True)]

    def calls(play):
        return [{**pin(c['player'], c['text'], None, None, 'gold', 26), 'pfrom': c['t'], 'pto': c['t'] + 1.4} for c in PL[play].get('learnMeta', {}).get('calls', [])]

    def std(play, t0, t1):
        return markers(t0, t1) + pz(play, t0, t1) + rarc(play, t0, t1)

    def frz(sid, k, play, p0, pf, p1, c, ov=(), sc=(), gf=None, hold=1.2, t0=None, t1=None):
        """play p0 -> pf, hold pf (freeze frame) for `hold` s, then pf -> p1"""
        a, b = seg(k)
        t0 = a if t0 is None else t0
        t1 = b if t1 is None else t1
        gf = gf if gf is not None else t0 + min(1.0, 0.4 * (t1 - t0))
        an = [(t0, p0), (gf, pf), (min(gf + hold, t1 - 0.2), pf + 0.0002), (t1 - 0.15, p1)]
        item('badge', gf + 0.05, min(gf + hold, t1 - 0.2), text='FREEZE', tone='white')
        return clip(sid, t0, t1, play, an, c if isinstance(c, list) else same(c, t0, t1), std(play, t0, t1) + list(ov), list(sc))

    m = M

    # =========================================================================================== INTRO (0-2)
    t0, t1 = seg(0)
    sh('00-miss', 0, 'second', 3.4, m['second']['rim'] + 0.05, [key(t0, CAM_INTRO), key(t1, CAM_MAIN)], [ring('O3', W(0, 'contested') - 0.3, t1, WHITE, 1.0)])
    item('badge', W(0, 'misses') - 0.1, t1, text='THE MISS', tone='white')
    t0, t1 = seg(1)
    sh('00-back', 1, 'second', m['second']['rim'] + 0.05, DUR['second'], CAM_MAIN, rr('second', S(1), t1))
    cap(S(1) + 0.2, t1, 'THE OFFENSE GETS THE BALL BACK', 'red')
    t0, t1 = seg(2)
    sh('00-five', 2, 'recog', 0.3, m['recog']['reb'] + 0.6, CAM_HALF, boxl('recog') + [ring(x, W(2, 'All') - 0.2, t1, GOLD, 0.95) for x in DEF])
    cap(S(2), W(2, 'All') - 0.1, 'NOT OVER UNTIL WE SECURE THE REBOUND')
    cap(W(2, 'All'), t1, 'ALL FIVE PLAYERS')

    # =========================================================================================== 01 FINISHING (3-6)
    chapter(1, 3, 'FINISHING THE DEFENSIVE POSSESSION', 'The stop is not a stop until we have the ball.')
    t0, t1 = seg(3)
    sh('01-def', 3, 'rot-help', 0.3, m['rot-help']['shot'] + 0.5, CAM_MAIN, [ring('X4', W(3, 'help') - 0.2, t1, GOLD, 1.0, True)], calls('rot-help')[:1])
    cap(W(3, 'help') - 0.1, t1, 'HELP · ROTATE · CONTEST')
    t0, t1 = seg(4)
    w = r3(W(4, 'walks') - 0.15)
    sg = m['second']
    clip('01-nobody', t0, w, 'second', [(t0, sg['shot'] - 0.3), (w - 0.1, sg['reb'] + 0.15)], same(CAM_MAIN, t0, w),
         std('second', t0, w) + rr('second', t0, w), [{**pin('O5', 'NOBODY FINDS A BODY', None, None, 'red'), 'pfrom': sg['shot'] + 0.5, 'pto': sg['reb'] + 0.2}])
    clip('01-scores', w, t1, 'second-pb', [(w, 0.0), (t1 - 0.15, DUR['second-pb'])], same(CAM_PAINT, w, t1), markers(w, t1) + [ring('O5', w, t1, RED, 1.05, True)],
         [{**pin('O5', 'SECOND CHANCE', None, None, 'red'), 'pfrom': m['second-pb']['score'] - 0.1, 'pto': DUR['second-pb']}])
    t0, t1 = seg(5)
    sh('01-erased', 5, 'second', 0.2, sg['shot'], CAM_HALF, [band(DEF, S(5), t1, RED, 0.12)])
    item('verdict', S(5) - 0.3, t1, kind='mistake', label='SECOND CHANCE', hold=1.4)
    cap(S(5) + 0.4, t1, 'ALL THE WORK BEFORE IT · ERASED', 'red')
    t0, t1 = seg(6)
    sh('01-finish', 6, 'recog', m['recog']['shot'] - 0.4, DUR['recog'], CAM_PANEL, boxl('recog') + rr('recog', W(6, 'rebound') - 0.3, t1))
    item('point', S(6) - 0.2, t1 + 0.1, heading='The defensive possession', items=[
        {'text': 'Force the miss', 'at': r3(W(6, 'Forcing') - 0.05)}, {'text': 'Finish with the rebound', 'at': r3(W(6, 'rebound') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 02 RECOGNIZING (7-11)
    chapter(2, 7, 'RECOGNIZING THE SHOT', 'Four things when the ball goes up.')
    rc = m['recog']
    item('point', S(7) + 0.4, seg(11)[1] + 0.1, heading='The shot goes up', items=[
        {'text': 'Identify the threat', 'at': r3(S(8) - 0.1)}, {'text': 'Basket in awareness', 'at': r3(S(9) - 0.1)},
        {'text': 'Legal position', 'at': r3(S(10) - 0.1)}, {'text': 'No ball-watching', 'at': r3(S(11) - 0.1), 'tone': 'white'}])
    t0, t1 = seg(7)
    sh('02-up', 7, 'recog', 0.5, rc['shot'] + 0.15, CAM_PANEL, [ring('O2', W(7, 'shot') - 0.3, t1, WHITE, 1.0)])
    t0, t1 = seg(8)
    th = [x['o'] for x in RB['recog'].get('threats', [])]
    clip('02-threat', t0, t1, 'recog', [(t0, rc['shot'] + 0.15), (t1 - 0.15, rc['shot'] + 0.3)], same(CAM_PANEL, t0, t1, 0.95),
         std('recog', t0, t1) + [ring(o, W(8, 'threat') - 0.2, t1, RED, 1.0, True) for o in th if o != 'O2'])
    item('badge', t0 + 0.1, t1, text='FREEZE', tone='white')
    cap(W(8, 'who') - 0.1, t1, 'WHO IS COMING TO THE GLASS?')
    t0, t1 = seg(9)
    sh('02-aware', 9, 'long', m['long']['shot'] - 0.2, m['long']['reb'] + 0.2, CAM_PANEL, rarc('long', t0, t1, ahead=1.0) + boxl('long'))
    cap(S(9) + 0.3, t1, 'FEEL THE BALL · DO NOT TURN TO WATCH IT')
    t0, t1 = seg(10)
    sh('02-legal', 10, 'box', m['box']['find'], m['box']['hold'] + 0.25, CAM_PANEL, boxl('box'))
    cap(W(10, 'between') - 0.1, t1, 'BETWEEN YOUR PLAYER AND THE RIM')
    t0, t1 = seg(11)
    sh('02-move', 11, 'recog', rc['hit'] + 0.25, DUR['recog'], CAM_PANEL, boxl('recog') + rr('recog', S(11), t1))
    cap(W(11, 'opponent') - 0.1, t1, 'THE OPPONENT IS ALREADY MOVING')

    # =========================================================================================== 03 BOX-OUT (12-19)
    chapter(3, 12, 'BOX-OUT FUNDAMENTALS', 'Locate. Contact. Hold. Pursue.')
    bx = m['box']
    item('point', S(12) + 0.2, seg(16)[1] + 0.1, heading='The box-out', items=[
        {'text': 'Locate', 'at': r3(S(13) - 0.1)}, {'text': 'Legal contact', 'at': r3(S(14) - 0.1)},
        {'text': 'Hold the space', 'at': r3(S(15) - 0.1)}, {'text': 'Pursue the ball', 'at': r3(S(16) - 0.1), 'tone': 'white'}])
    t0, t1 = seg(12)
    sh('03-seq', 12, 'box-hold', 0.3, m['box-hold']['shot'] + 0.1, CAM_PANEL)
    t0, t1 = seg(13)
    sh('03-locate', 13, 'box', 0.3, bx['find'] + 0.35, CAM_PAINTP, [cov(x, o, W(13, 'Locate') - 0.1, t1, WHITE) for x, o in
                                                                              (('X5', 'O5'), ('X4', 'O4'), ('X2', 'O2'))] + [ring('X5', S(13), t1, GOLD, 1.0, True)],
       [pin('X5', 'SEE HIM · STEP TO HIM', W(13, 'See') - 0.1, t1, 'gold')])
    t0, t1 = seg(14)
    sh('03-contact', 14, 'box', bx['find'] + 0.35, bx['hold'], CAM_PAINTP, boxl('box') + [ring('X5', S(14), t1, GOLD, 1.0, True)],
       [pin('X5', 'BACK + FOREARM · LEGAL', W(14, 'contact') - 0.1, t1, 'gold')])
    t0, t1 = seg(15)
    clip('03-hold', t0, t1, 'box', [(t0, bx['hold']), (t1 - 0.15, bx['hold'] + 0.1)], same(CAM_PAINTP, t0, t1, 0.93), std('box', t0, t1) + boxl('box'),
         [pin('X5', 'WIDE BASE · LOW HIPS · ARMS UP', S(15) - 0.1, t1, 'gold')])
    item('badge', t0 + 0.1, t1, text='FREEZE', tone='white')
    t0, t1 = seg(16)
    sh('03-pursue', 16, 'box', bx['hold'] + 0.1, DUR['box'], CAM_PANEL, boxl('box') + rr('box', W(16, 'pursue') - 0.2, t1))
    t0, t1 = seg(17)
    sh('03-rules', 17, 'box-hold', 0.5, m['box-hold']['hit'], CAM_MAIN, [ring('X2', S(17), t1, WHITE, 1.0)])
    cap(S(17) + 0.2, t1, 'NO HOLDING · NO PUSHING · NO DISPLACING', 'red')
    t0, t1 = seg(18)
    w = r3(W(18, 'Or') - 0.15)
    bh, bp = m['box-hold'], m['box-push']
    clip('03-holdfoul', t0, w, 'box-hold', [(t0, bh['hit'] - 0.3), (w - 0.1, bh['foul'] + 0.5)], same(CAM_PAINT, t0, w),
         std('box-hold', t0, w) + boxl('box-hold', only=['X2']) + [ring('X2', t0, w, RED, 1.05, True)],
         [{**pin('X2', 'HOLDING', None, None, 'red'), 'pfrom': bh['foul'] - 0.05, 'pto': DUR['box-hold']}])
    clip('03-pushfoul', w, t1, 'box-push', [(w, bp['hit'] - 0.3), (t1 - 0.15, bp['foul'] + 0.7)], same(CAM_PAINT, w, t1),
         std('box-push', w, t1) + boxl('box-push', only=['X2']) + [ring('X2', w, t1, RED, 1.05, True)],
         [{**pin('X2', 'PUSHING', None, None, 'red'), 'pfrom': bp['foul'] - 0.05, 'pto': DUR['box-push']}])
    item('verdict', S(18) - 0.3, t1, kind='mistake', label='FOUL', hold=1.4)
    t0, t1 = seg(19)
    sh('03-right', 19, 'box', bx['hit'] - 0.5, DUR['box'], CAM_PAINT, boxl('box', only=['X2', 'X5', 'X4']) + rr('box', S(19), t1))
    item('verdict', S(19) - 0.3, t1, kind='correct', label='LEGAL', hold=1.4)
    cap(S(19) + 0.4, t1, 'BODY CONTACT · FEET MOVING · HANDS FREE')

    # =========================================================================================== 04 INTERIOR (20-25)
    chapter(4, 20, 'REBOUNDING AGAINST INTERIOR PLAYERS', 'Win early. Get low. Seal.')
    po, pl_ = m['post'], m['post-late']
    t0, t1 = seg(20)
    sh('04-big', 20, 'post-late', 0.8, DUR['post-late'], CAM_PAINT, [ring('O5', S(20), t1, RED, 1.05, True)],
       [{**pin('O5', 'DEEP POSITION', None, None, 'red'), 'pfrom': pl_['deep'], 'pto': DUR['post-late']}])
    cap(S(20) + 0.3, t1, 'BIGGER · STRONGER · CLOSER TO THE RIM')
    t0, t1 = seg(21)
    sh('04-early', 21, 'post', 0.3, po['meet'] + 0.45, CAM_PAINT, [ring('X5', S(21), t1, GOLD, 1.05, True)],
       [{**pin('X5', 'MEET HIM EARLY', None, None, 'gold'), 'pfrom': po['meet'] - 0.1, 'pto': DUR['post']}])
    t0, t1 = seg(22)
    clip('04-low', t0, t1, 'post', [(t0, po['meet'] + 0.45), (t1 - 0.15, po['meet'] + 0.55)], same(CAM_LOW, t0, t1, 0.94),
         std('post', t0, t1) + [ring('X5', t0, t1, GOLD, 1.05, True)], [pin('X5', 'LOW = LEVERAGE', S(22), t1, 'gold')])
    item('badge', t0 + 0.1, t1, text='FREEZE', tone='white')
    cap(W(22, 'leverage') - 0.1, t1, 'LEVERAGE BEATS SIZE')
    t0, t1 = seg(23)
    sh('04-seal', 23, 'post', po['meet'] + 0.55, po['reb'] - 0.1, CAM_PAINT, boxl('post', only=['X5']) + [ring('X5', S(23), t1, GOLD, 1.05, True)],
       [pin('X5', 'SEAL WITH THE HIPS · FEET MOVING', W(23, 'Seal') - 0.1, t1, 'gold')])
    t0, t1 = seg(24)
    sh('04-dig', 24, 'post', po['reb'] - 0.1, DUR['post'], CAM_PAINT, boxl('post', only=['X5']) + rr('post', W(24, 'teammate') - 0.2, t1),
       [pin('X2', 'DIGS IN', W(24, 'digs') - 0.1, t1, 'gold')])
    t0, t1 = seg(25)
    sh('04-more', 25, 'post', po['shot'] - 0.2, DUR['post'], CAM_PANEL, boxl('post') + rr('post', S(25), t1))
    item('point', S(25) - 0.2, t1 + 0.1, heading='More than size', items=[
        {'text': 'Timing', 'at': r3(W(25, 'Timing') - 0.05)}, {'text': 'Position', 'at': r3(W(25, 'position') - 0.05)},
        {'text': 'Effort', 'at': r3(W(25, 'effort') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 05 WEAK SIDE (26-31)
    chapter(5, 26, 'WEAK-SIDE REBOUNDING', 'The miss goes away from the shot.')
    wc, wt = m['ws-corner'], m['ws-top']
    t0, t1 = seg(26)
    sh('05-ws', 26, 'ws-corner', 0.3, wc['shot'] + 0.1, CAM_HALF)
    t0, t1 = seg(27)
    ra = RB['ws-corner']['rebounds'][0]['at']
    sh('05-away', 27, 'ws-corner', wc['shot'] + 0.1, wc['reb'] + 0.3, CAM_HALF, rarc('ws-corner', t0, t1, ahead=0.8) + [glow(ra[0], ra[1], W(27, 'away') - 0.2, t1, 1.4)])
    cap(W(27, 'away') - 0.1, t1, 'MANY MISSES COME OFF THE WEAK SIDE')
    t0, t1 = seg(28)
    sh('05-jobs', 28, 'recog', 0.4, rc['shot'] + 0.4, CAM_HALF, [ring('X4', S(28), t1, GOLD, 1.0, True), ring('X3', S(28), t1, GOLD, 1.0, True)])
    cap(S(28) + 0.3, t1, 'WEAK-SIDE DEFENDERS: BIG JOBS')
    t0, t1 = seg(29)
    sh('05-low', 29, 'recog', rc['shot'] + 0.4, rc['reb'] + 0.4, CAM_HALF, boxl('recog') + rr('recog', S(29), t1),
       [pin('X4', 'LOW HELPER: NEAREST THREAT', S(29) + 0.2, t1, 'gold')])
    t0, t1 = seg(30)
    sh('05-angles', 30, 'ws-top', 0.0, DUR['ws-top'], CAM_HALF)
    item('diagram', t0 + 0.2, t1 + 0.3, heading='DIFFERENT SHOTS · DIFFERENT ANGLES', cols=3, panels=[
        {'play': 'ws-corner', 't0': wc['shot'] - 0.3, 't1': wc['reb'] + 0.2, 'label': 'CORNER', 'sub': 'comes off to the weak side', 'tone': 'gold', 'ring': [reber('ws-corner')], 'trail': 1.2},
        {'play': 'recog', 't0': rc['shot'] - 0.3, 't1': rc['reb'] + 0.2, 'label': 'WING', 'sub': 'long, across the lane', 'tone': 'gold', 'ring': [reber('recog')], 'trail': 1.2},
        {'play': 'ws-top', 't0': wt['shot'] - 0.3, 't1': wt['reb'] + 0.2, 'label': 'TOP', 'sub': 'short, middle', 'tone': 'white', 'ring': [reber('ws-top')], 'trail': 1.2}])
    t0, t1 = seg(31)
    sh('05-prob', 31, 'ws-top', wt['shot'], DUR['ws-top'], CAM_HALF, boxl('ws-top') + rr('ws-top', W(31, 'Box') - 0.2, t1))
    cap(S(31), W(31, 'Box') - 0.1, 'PROBABILITY, NOT CERTAINTY')
    cap(W(31, 'Box'), t1, 'BOX OUT FIRST · THEN READ THE BALL')

    # =========================================================================================== 06 LONG (32-37)
    chapter(6, 32, 'LONG REBOUNDS', 'Threes come off long.')
    lg, lk = m['long'], m['leak']
    t0, t1 = seg(32)
    sh('06-three', 32, 'long', 0.4, lg['shot'] + 0.1, CAM_MAIN)
    t0, t1 = seg(33)
    ra = RB['long']['rebounds'][0]['at']
    sh('06-arc', 33, 'long', lg['shot'] + 0.1, lg['reb'] + 0.1, CAM_MAIN, rarc('long', t0, t1, ahead=0.9) + [glow(ra[0], ra[1], W(33, 'long') - 0.2, t1, 1.5)])
    cap(W(33, 'toward') - 0.1, t1, 'LONG: FREE-THROW LINE OR WING')
    t0, t1 = seg(34)
    sh('06-perim', 34, 'long', lg['shot'] - 0.5, lg['rim'] + 0.7, CAM_MAIN, boxl('long', only=['X1']) + [ring('X1', S(34), t1, GOLD, 1.05, True)],
       [pin('X1', 'CONTEST · FIND · BOX', W(34, 'contests') - 0.1, t1, 'gold')])
    t0, t1 = seg(35)
    sh('06-guards', 35, 'long', lg['rim'] + 0.7, DUR['long'], CAM_MAIN, boxl('long') + rr('long', S(35), t1) + [space(0.0, 5.0, S(35), t1, 1.6, 2.8, 0.0)])
    cap(S(35) + 0.2, t1, 'GUARDS: ELBOWS + FREE-THROW LINE')
    t0, t1 = seg(36)
    sh('06-leak', 36, 'leak', lk['shot'] - 0.3, DUR['leak'], CAM_RUN, [ring('X3', S(36), t1, RED, 1.05, True)] + rr('leak', S(36) + 0.8, t1),
       [{**pin('X3', 'LEAKS OUT', None, None, 'red'), 'pfrom': lk['shot'] + 0.2, 'pto': DUR['leak']}])
    item('verdict', S(36) - 0.3, t1, kind='mistake', label='RELEASING EARLY', hold=1.4)
    t0, t1 = seg(37)
    sh('06-first', 37, 'long', lg['rim'] - 0.2, DUR['long'], CAM_MAIN, boxl('long') + rr('long', S(37), t1))
    item('verdict', S(37) - 0.3, t1, kind='correct', label='REBOUND · THEN RUN', hold=1.4)

    # =========================================================================================== 07 ROTATIONS (38-44)
    chapter(7, 38, 'REBOUNDING AFTER ROTATIONS', 'New positions. New assignments.')
    rh = m['rot-help']
    t0, t1 = seg(38)
    sh('07-rot', 38, 'rot-help', 0.3, rh['shot'] + 0.3, CAM_MAIN, [ring('X3', S(38), t1, WHITE, 1.0)])
    cap(S(38) + 0.3, t1, 'YOUR PLAYER MAY BE SOMEWHERE ELSE')
    ROT = [(39, 'rot-pnr', 'p1', 'AFTER A PICK AND ROLL', 'the guard boxes the roller', ['X1']),
           (40, 'rot-help', 'drive', 'AFTER HELP DEFENSE', 'the helper takes the nearest threat', ['X3']),
           (41, 'rot-switch', 'start', 'AFTER A SWITCH', 'fight early · a teammate helps', ['X1', 'X2']),
           (42, 'rot-close', 'p1', 'AFTER A CLOSEOUT', 'find the shooter · back to the glass', ['X3']),
           (43, 'rot-xout', 'start', 'AFTER AN X-OUT', 'the nearest body is yours', ['X4', 'X3'])]
    for n, (k, play, a_, title, sub, rg) in enumerate(ROT):
        t0, t1 = seg(k)
        mk = m[play]
        sh(f'07-{play}', k, play, max(0.0, mk[a_] - 0.2 if a_ != 'start' else 0.3), mk['reb'] + 0.35, CAM_LEFT,
           boxl(play) + [ring(x, S(k) + 0.3, t1, GOLD, 1.05, True) for x in rg], calls(play))
        name(k, title, sub, f'ROTATION {n + 1}', 'gold')
    t0, t1 = seg(44)
    sh('07-rule', 44, 'rot-help', rh['shot'] - 0.6, rh['reb'] + 0.5, CAM_MAIN, boxl('rot-help') + rr('rot-help', S(44), t1), calls('rot-help')[1:])
    cap(S(44), W(44, 'Talk') - 0.1, 'BOX OUT THE NEAREST THREAT TO THE RIM')
    cap(W(44, 'Talk'), t1, 'TALK · CLAIM HIM')

    # =========================================================================================== 08 SECURING (45-50)
    chapter(8, 45, 'SECURING POSSESSION', 'Secure. Balance. Protect. Outlet.')
    se = m['secure']
    item('point', S(46) - 0.3, seg(49)[1] + 0.1, heading='Secure the ball', items=[
        {'text': 'Two hands · chin it', 'at': r3(S(46) - 0.1)}, {'text': 'Land balanced', 'at': r3(S(47) - 0.1)},
        {'text': 'Pivot · look up', 'at': r3(S(48) - 0.1)}, {'text': 'Outlet', 'at': r3(S(49) - 0.1), 'tone': 'white'}])
    t0, t1 = seg(45)
    sh('08-hands', 45, 'secure', se['shot'] - 0.2, se['reb'], CAM_PAINTP, rr('secure', S(45), t1))
    cap(W(45, 'Not') - 0.1, t1, 'NOT DONE YET')
    t0, t1 = seg(46)
    frz('08-chin', 46, 'secure', se['reb'], se['chin'] + 0.15, se['chin'] + 0.25, CAM_PAINTP, rr('secure', t0, t1), [pin('X5', 'TWO HANDS · CHIN IT', S(46), t1, 'gold')])
    t0, t1 = seg(47)
    sh('08-land', 47, 'secure', se['chin'] + 0.25, se['pivot'] + 0.5, CAM_PAINTP, rr('secure', t0, t1), [pin('X5', 'LAND ON TWO FEET', S(47), t1, 'gold')])
    t0, t1 = seg(48)
    sh('08-pivot', 48, 'secure', se['pivot'] + 0.5, se['pivot'] + 1.5, CAM_PAINTP, rr('secure', t0, t1), [pin('X5', 'PIVOT · LOOK UP', S(48), t1, 'gold')])
    t0, t1 = seg(49)
    sh('08-outlet', 49, 'secure', se['pivot'] + 1.5, se['p_outlet_c'] + 0.2, CAM_RUNP, [ring('X1', W(49, 'outlet') - 0.2, t1, GOLD, 1.05, True)],
       [pin('X1', 'OUTLET · SIDELINE', W(49, 'guard') - 0.1, t1, 'gold')])
    t0, t1 = seg(50)
    sh('08-attack', 50, 'secure', se['p_outlet_c'] + 0.2, DUR['secure'], CAM_RUN)
    cap(S(50), t1, 'SECURE · OUTLET · ATTACK')

    # =========================================================================================== 09 MISTAKES (51-64)
    chapter(9, 51, 'COMMON MISTAKES', 'The mistake → the fix.')
    MIST = [(51, 'second', 'shot', -0.4, 'reb', 0.5, 'WATCHING THE SHOT · NO BODY FOUND', ['O5'], 'recog', 'shot', 0.0, 'reb', 0.3, 'FIND A BODY FIRST', None),
            (53, 'm-turn', 'shot', 0.0, 'reb', 0.4, 'TURNING TO THE RIM TOO EARLY', ['O2'], 'box', 'hit', -0.4, 'reb', 0.3, 'CONTACT FIRST · THEN TURN', None),
            (55, 'box-push', 'hit', -0.3, 'foul', 0.6, 'PUSHING OR HOLDING · FOUL', ['X2'], 'box', 'hit', -0.3, 'reb', 0.2, 'LEGAL BODY CONTACT · HANDS FREE', None),
            (57, 'm-assume', 'shot', 0.0, 'reb', 0.4, 'ASSUMING A TEAMMATE WILL GET IT', ['X2', 'X5'], 'post', 'shot', 0.0, 'reb', 0.3, 'EVERY PLAYER REBOUNDS', None),
            (59, 'm-weak', 'shot', 0.0, 'reb', 0.4, 'WEAK-SIDE THREAT LEFT OPEN', ['O4'], 'recog', 'shot', 0.0, 'reb', 0.3, 'THE LOW HELPER CLAIMS HIM', ['X4']),
            (61, 'leak', 'shot', -0.2, 'reb', 0.6, 'LEAKING OUT EARLY', ['X3'], 'long', 'shot', 0.0, 'reb', 0.4, 'REBOUND · THEN RUN', ['X3']),
            (63, 'outlet-bad', 'reb', -0.4, 'steal', 0.7, 'OUTLET BEFORE THE BALL IS SECURE · TURNOVER', ['X5'], 'secure', 'reb', -0.2, 'p_outlet_c', 0.2, 'CHIN IT · LAND · THEN PASS', ['X5'])]
    for n, (k, bad, ba, bo, bb, bo2, tbad, rb, good, ga, go, gb, go2, tgood, rg) in enumerate(MIST):
        for kk, play, a_, o1, b_, o2, kind in [(k, bad, ba, bo, bb, bo2, 'mistake'), (k + 1, good, ga, go, gb, go2, 'correct')]:
            t0, t1 = seg(kk)
            ov = boxl(play) if kind == 'correct' else boxl(play, only=['X2'] if bad == 'box-push' else [])
            ov += [ring(p, S(kk) - 0.1, t1, RED, 1.05, True) for p in rb] if kind == 'mistake' else (
                [ring(p, S(kk) - 0.1, t1, GOLD, 1.05, True) for p in rg] if rg else rr(play, S(kk) - 0.1, t1))
            sc = []
            if kind == 'mistake' and bad == 'outlet-bad':
                sc = [{**pin('X5', 'TURNOVER', None, None, 'red'), 'pfrom': m[bad]['steal'] - 0.05, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'box-push':
                sc = [{**pin('X2', 'FOUL', None, None, 'red'), 'pfrom': m[bad]['foul'] - 0.05, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'm-turn':
                sc = [{**pin('X2', 'TURNS EARLY', None, None, 'red'), 'pfrom': m[bad]['shot'] + 0.6, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'second':
                sc = [{**pin('O5', 'NOBODY FINDS HIM', None, None, 'red'), 'pfrom': m[bad]['shot'] + 0.5, 'pto': DUR[bad]}]
            sh(f'09-{n + 1}{"a" if kind == "mistake" else "b"}', kk, play, max(0.0, m[play][a_] + o1), min(DUR[play], m[play][b_] + o2), CAM_RUN if play in ('leak', 'long', 'outlet-bad', 'secure') else CAM_MAIN, ov, sc)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                cap(max(S(kk), va + 0.35), t1, tbad, 'red')
            else:
                item('verdict', va, t1, kind='correct', label='THE FIX', hold=1.4)
                cap(max(S(kk), va + 0.35), t1, tgood)

    # =========================================================================================== 10 GAMES + SUMMARY (65-75)
    chapter(10, 65, 'COMPLETE GAME SITUATIONS', 'Four possessions, 5 on 5.')

    def game(sid, play, t0, t1, mark, at, ov=(), sc=(), cam=None, badge=True):
        mk = m[play]
        p0 = max(0.0, mk[mark] - (at - t0))
        g1 = min(t1 - 0.15, t0 + (DUR[play] - p0))
        an = [(t0, p0), (g1, min(DUR[play], p0 + (g1 - t0)))]
        c = cam or CAM_GAMER
        clip(sid, t0, t1, play, an, [key(t0, c), key(t1, push(c, 0.95), 'linear')], std(play, t0, t1) + boxl(play) + list(ov), list(sc))
        if badge:
            item('badge', t0 + 0.1, t1, text='GAME SPEED', tone='white')

    t0, t1 = seg(65)[0], seg(66)[1]
    game('10-g1', 'g1', t0, t1, 'shot', S(66) - 0.2, rr('g1', S(66), t1))
    cap(W(65, 'First') - 0.1, t1, 'INTERIOR BOX-OUT · THE POST SEALS THE BIG')
    t0, t1 = seg(67)[0], seg(68)[1]
    game('10-g2', 'g2', t0, t1, 'shot', W(67, 'wing') + 0.4, rr('g2', S(68), t1))
    cap(S(67), t1, 'PERIMETER SHOT · LONG TO THE WEAK SIDE')
    t0, t1 = seg(69)[0], seg(70)[1]
    game('10-g3', 'g3', t0, t1, 'drive', S(70) - 0.1, rr('g3', S(70) + 1.5, t1), calls('g3'))
    cap(S(71), seg(72)[1], 'FAILED BOX-OUT · SECOND CHANCE', 'red')
    cap(S(69), t1, 'AFTER A ROTATION · EACH DEFENDER BOXES THE NEAREST THREAT')
    t0, t1 = seg(71)[0], seg(72)[1]
    w = r3(W(72, 'scores') - 0.6)
    gb = m['g4-bad']
    p0 = max(0.0, gb['reb'] - (W(72, 'rebounds') - t0))
    clip('10-g4bad', t0, w, 'g4-bad', [(t0, p0), (w - 0.1, min(DUR['g4-bad'], p0 + (w - 0.1 - t0)))], same(CAM_GAMER, t0, w),
         std('g4-bad', t0, w) + boxl('g4-bad') + [ring('X5', S(72) - 0.2, w, RED, 1.05, True)],
         [{**pin('X5', 'BALL-WATCHES', None, None, 'red'), 'pfrom': gb['shot'] + 0.3, 'pto': DUR['g4-bad']}])
    clip('10-g4bad-pb', w, t1, 'g4-bad-pb', [(w, 0.0), (t1 - 0.15, DUR['g4-bad-pb'])], same(CAM_PAINT, w, t1), markers(w, t1) + [ring('O5', w, t1, RED, 1.05, True)],
         [{**pin('O5', 'SECOND CHANCE', None, None, 'red'), 'pfrom': m['g4-bad-pb']['score'] - 0.1, 'pto': DUR['g4-bad-pb']}])
    item('verdict', S(72) - 0.3, t1, kind='mistake', label='FAILED BOX-OUT', hold=1.4)
    t0, t1 = seg(73)
    game('10-g4', 'g4', t0, t1, 'seal', W(73, 'hit'), [ring('X5', S(73), t1, GOLD, 1.05, True)], badge=False)
    item('verdict', S(73) - 0.3, t1, kind='correct', label='CORRECTED', hold=1.4)
    cap(W(73, 'Find') - 0.1, t1, 'FIND · HIT · HOLD · SECURE')

    cut['summary'] = r3(seg(74)[0])
    t0 = cut['summary']
    cut['outro'] = r3(S(75) - 0.35)
    t1 = cut['outro']
    clip('10-sum', t0, t1, 'box', [(t0, bx['shot'] - 0.6), (t1, DUR['box'])], same(CAM_SUM, t0, t1, 0.96), std('box', t0, t1) + boxl('box') + rr('box', t0, t1), maxv=0.6)
    item('summary', S(74) - 0.6, t1 + 0.4, heading='DEFENSIVE REBOUNDING', items=[
        {'text': 'FIND A BODY', 'at': r3(W(74, 'Find') - 0.1)}, {'text': 'LEGAL CONTACT', 'at': r3(W(74, 'Make') - 0.1)},
        {'text': 'HOLD THE SPACE', 'at': r3(W(74, 'Hold') - 0.1)}, {'text': 'PURSUE THE BALL', 'at': r3(W(74, 'Pursue') - 0.1)},
        {'text': 'SECURE IT', 'at': r3(W(74, 'Secure') - 0.1)}, {'text': 'OUTLET', 'at': r3(W(74, 'Outlet') - 0.1)},
        {'text': 'FIVE PLAYERS', 'at': r3(W(74, 'Five') - 0.1)}])
    clip('10-end', t1, END, 'box', [(t1, DUR['box'] - 0.1), (END, DUR['box'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['summary']) - 0.1, n=n, title=CHAPTERS[n])
    item('legend2', S(0) + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs], end=r3(cut['outro']))

    ep = {'id': 'e2al-052-defensive-rebounding', 'title': 'E2A LEARN 052 - Defensive Rebounding and Box-Out Principles', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'GAME': CAM_GAME, 'SUM': CAM_SUM, 'HALF': CAM_HALF, 'PAINT': CAM_PAINT}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al052.fit.words.json'))
    ap.add_argument('--voice', default='e2al052/voice.wav')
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
