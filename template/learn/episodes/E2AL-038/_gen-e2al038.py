#!/usr/bin/env python3
"""E2A LEARN 038 - Transition Defense (E2AL-038). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps) =
Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Defense / Individual Defense. The defenders run the transition rules of learn/lib/transition.py (TRPlay on manpress.py):
recognize the change, the first back takes the rim, the next stops the ball, the others sprint their lanes to the paint and
match up with the nearest threat. Every possession starts AT the change (rebound in hands, steal, quick inbound) because
the engine only finishes at the y=0 basket. Plays: plays.py (21 plays, all validators green, validate_tr.py).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al038.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 10: MISTAKE #N, then THE RIGHT WAY, split on the pause inside each line.
Chapter 11: three possessions, each at game speed through the long pause after "Possession N", then a tactical replay
(with a freeze on the half-court defense in possession 1).

  python3 learn/episodes/E2AL-038/_gen-e2al038.py --voice e2al038/mix.final.wav --out /tmp/e2al38/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al38-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Transition defense starts on offense', 'Recognizing the change of possession', 'First defensive priorities',
            'Defending the 2-on-1', 'Defending the 3-on-2', 'Recovering from numerical disadvantages', 'Protecting against transition threes',
            'Cross-matching and early offense', 'Transition into organized defense', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 7, 13, 19, 25, 31, 36, 42, 46, 50, 59]
NCH = len(CHAPTERS)


def pos(play, pid, t):
    """coach-frame (sx, y) of a player at play time t (tracks are [t, engine x, y])"""
    a = PL[play]['tracks'][pid]
    if t <= a[0][0]:
        return -a[0][1], a[0][2]
    for p, q in zip(a, a[1:]):
        if p[0] <= t <= q[0]:
            u = (t - p[0]) / max(1e-6, q[0] - p[0])
            return -(p[1] + u * (q[1] - p[1])), p[2] + u * (q[2] - p[2])
    return -a[-1][1], a[-1][2]


# ------------------------------------------------------------------------------------------------------------ cameras
# side camera (fc_cam yaw 90): the far basket (y=28, where the change happens) is screen-left, the attacked basket (y=0)
# screen-right: every transition runs left to right.
def panel(c, frac=0.31, k=1.1):
    """same shot with room for the point panel on the right (court slid to the left of the frame)"""
    d = c['dist'] * k
    w = 2 * d * math.tan(math.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] - 0.5 * frac * w)
    return {**c, 'dist': r3(d), 'target': tg}


C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_FAR = fc_cam((-7.6, 7.6, 11.0, 29.2))                         # the change of possession (far end)
C_MID = fc_cam((-7.6, 7.6, 3.0, 24.0))
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 17.5))                       # the attacked half, wide
C_HALF = fc_cam((-7.6, 7.6, -0.3, 14.6), pitch=50)              # half-court defense
C_FIN = fc_cam((-6.8, 6.8, -0.3, 11.0), pitch=50)               # the finish at the basket
C_FULL_P, C_MID_P, C_HALF_P = panel(C_FULL), panel(C_MID), panel(C_HALF)
C_INTRO = {**C_FULL, 'yaw': 64, 'pitch': 40, 'dist': r3(C_FULL['dist'] * 0.92)}
C_OUT = {**C_FULL, 'yaw': 112, 'pitch': 46}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.95):
    return {**c, 'dist': r3(c['dist'] * k)}


def hold(c, t0, t1, k=0.97):
    return [key(t0, c), key(t1, push(c, k), 'linear')]


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.2: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.7, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 90, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
lane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': (E(*b) if isinstance(b, tuple) else b), 'color': color, 'w': 1.4, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi). Interceptions keep the red tone of a mistake clip."""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def run(play, pid, t0, t1, fr, to, color=GOLD):
    """sprint-back arrow: the player's own route (PLAY times), consumed as he runs"""
    return route(pid, t0, t1, fr, to, color, False)


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']

    def Ee(k):   # real end of a line (clamp the last word across an inserted pause)
        w = L[k][-1]
        return min(w['end'], w['start'] + 0.9)

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(Ee(67) + 3.6)
    shots, learn, SPEEDS = [], [], {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0, mk=True):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Speed capped at maxv (<= 1.12): the play lags
        rather than speeds up; play time clamped to the play (freeze on the last frame)."""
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
            assert -1e-6 <= v <= 1.12 + 1e-6, (sid, v)
            sp.append(round(v, 2))
        SPEEDS[sid] = sp
        conv = []
        for o in (markers(t0, t1) if mk else []) + list(ov):
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'] = loc(max(t0, o['from']) if o.get('from') is not None else t0)
            o['to'] = loc(min(t1, o['to']) if o.get('to') is not None else t1)
            if o['to'] > o['from']:
                conv.append(o)
        sc = []
        for o in scr:
            o = dict(o)
            if 'pfrom' in o:
                o['from'] = max(t0, p2g(o.pop('pfrom')))
            if 'pto' in o:
                o['to'] = min(t1, p2g(o.pop('pto')))
            o['from'], o['to'] = loc(max(t0, o['from'])), loc(min(t1, o['to']))
            if o['to'] > o['from']:
                sc.append(o)
        cams = cams or [key(t0, C_BACK), key(t1, C_BACK)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    # chapter cut: 0.6 s before the chapter title, never before the previous line has ended
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)            # cut 0.2 s before a line

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))
    def drift(c, t0, t1, k=0.94, dyaw=4.0):
        """slow push-in + small orbit: a held / slow shot never reads as a frozen picture (freezedetect lesson, E2AL-025)"""
        return [key(t0, c), key(t1, {**c, 'dist': r3(c['dist'] * k), 'yaw': r3(c.get('yaw', 90) + dyaw)}, 'linear')]

    def numbers(play, t, att, dfn, fr, to, label, who):
        """numbers indicator: gold band on the attackers ahead of the ball line, white band on the defenders back, pin"""
        return ([band(att, fr, to, GOLD, 0.16), band(dfn, fr, to, WHITE, 0.2)], [pin(who, label, fr, to, 'gold', 34)])

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    m1 = M['p1']
    gw = W(0, 'Win')
    clip('00-intro', t0, g0 - 0.2, 'p1', [(t0, 0.0), (g0 - 0.2, 0.3)], [key(0, C_INTRO), key(g0 - 0.2, C_FULL)], [], [], maxv=0.3)
    clip('00-change', g0 - 0.2, t1, 'p1', [(g0 - 0.2, 0.3), (W(0, 'changes'), m1['steal']), (W(0, 'nobody'), m1['change'] + 0.9), (gw, m1['change'] + 2.2),
                                          (t1, m1['change'] + 3.4)],
         [key(g0 - 0.2, C_FULL), key(W(0, 'nobody'), C_MID), key(t1, push(C_MID, 0.96), 'linear')],
         [space(*pos('p1', 'O5', m1['change'] + 1.4), W(0, 'nobody'), gw, 1.0, color=RED), space(*pos('p1', 'O2', m1['change'] + 1.4), W(0, 'nobody') + 0.15, gw, 1.0, color=RED)] +
         [run('p1', x, m1['change'], m1['change'] + 3.4, gw, t1) for x in ('X4', 'X2', 'X3', 'X5')],
         [pin('O1', 'THE BALL CHANGES HANDS', W(0, 'changes'), W(0, 'nobody') - 0.1, 'gold'), pin('O5', 'NOBODY GUARDED', W(0, 'nobody'), gw - 0.1, 'red')], maxv=0.9)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['TRANSITION', 'DEFENSE'],
         sub='Win the first two seconds.', code='E2AL-038')
    item('caption', gw, t1 + 0.2, text='WIN THE FIRST TWO SECONDS')

    # =========================================================================================== CH1 STARTS ON OFFENSE
    t0 = cut['ch1']
    chapter(1, t0, 'Floor balance')
    mb, mc = M['c1-balance'], M['c1-crash']
    t1 = nxt(5)
    BK, GL = ['X1', 'X2'], ['X3', 'X4', 'X5']
    clip('01-balance', t0, t1, 'c1-balance', [(t0, 0.0), (t1, 0.25)], drift(C_FAR, t0, t1),
         [ring('X1', S(3) + 1.4, t1, GOLD, 1.0), ring('X2', S(3) + 1.4, t1, GOLD, 1.0)] + [ring(x, S(3), t1, WHITE, 0.95) for x in GL] +
         [ftext('THE GLASS', -0.3, 26.0, S(3), W(4, 'It'), 0.5), ftext('ABOVE THE BALL', 2.4, 16.6, S(3) + 1.4, W(4, 'It'), 0.5, GOLD)],
         [pin('X1', 'BACK', S(3) + 1.4, t1, 'gold'), pin('X2', 'HALF BACK', S(3) + 1.6, t1, 'gold')], maxv=0.05)
    item('caption', S(2), S(3) - 0.1, text='WHERE YOU STAND ON THE SHOT = HOW FAST YOU GET BACK')
    item('point', W(4, 'It') - 0.1, t1 + 0.1, heading='The trade-off', items=[
        {'text': '2–3 to the glass', 'at': r3(W(4, 'It') - 0.05)}, {'text': '1–2 back, above the ball', 'at': r3(W(4, 'It') + 0.4)},
        {'text': 'More rebounders = more second chances', 'at': r3(W(4, 'More') - 0.05)}, {'text': '… and more risk the other way', 'at': r3(W(4, 'risk') - 0.1), 'tone': 'red'}])
    t0, t1 = t1, nxt(6)
    clip('01-two', t0, t1, 'c1-balance', [(t0, 0.5), (t1, mb['stopped'] - 0.2)],
         [key(t0, C_FAR), key(W(5, 'outlet') + 0.4, C_MID), key(t1, C_MID)], passes('c1-balance', 0, 9, t0, t1, WHITE) +
         [run('c1-balance', 'X2', 0.25, 4.0, t0, t1), ring('X1', W(5, 'outlet'), t1, GOLD, 1.0)],
         [pin('X1', 'BACK · ABOVE THE BALL', S(5) + 0.1, W(5, 'outlet') - 0.1, 'gold'), pin('X1', 'STOPS THE OUTLET', W(5, 'outlet'), W(5, 'No') - 0.1, 'gold'),
          pin('O1', 'NO ADVANTAGE', W(5, 'No'), t1, 'white')], maxv=1.12)
    t0, t1 = t1, chcut(2)
    clip('01-crash', t0, t1, 'c1-crash', [(t0, 0.0), (W(6, 'Layup'), mc['layup']), (t1, min(DUR['c1-crash'], mc['layup_in'] + 0.6))],
         [key(t0, C_FAR), key(W(6, 'long'), C_FULL), key(W(6, 'Layup') - 0.3, C_FRONT), key(t1, C_FRONT)],
         passes('c1-crash', 0, 9, t0, t1, RED) + [ring(x, S(6), W(6, 'outlet'), RED, 0.95) for x in DEF] + [ring('O2', W(6, 'long'), t1, RED, 1.05, True)],
         [pin('X3', 'ALL FIVE ON THE GLASS', S(6) + 0.3, W(6, 'outlet') - 0.1, 'red'), pin('O2', 'NOBODY BACK', W(6, 'nobody'), t1, 'red')], maxv=1.12)

    # =========================================================================================== CH2 RECOGNIZING
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Four triggers')
    ml, md, mm = M['c2-long'], M['c2-dreb'], M['c2-made']
    t1 = nxt(8)
    clip('02-card', t0, t1, 'c2-long', [(t0, 0.0), (t1, 0.02)], drift(C_FAR, t0, t1, 0.97, 2), maxv=0.05)
    t0, t1 = t1, nxt(9)
    clip('02-long', t0, t1, 'c2-long', [(t0, 0.0), (W(8, 'break'), ml['push'] + 0.6), (t1, DUR['c2-long'])],
         [key(t0, C_FAR), key(W(8, 'break'), C_MID), key(t1, C_MID)],
         [space(*pos('c2-long', 'O1', 0.0), S(8) + 0.4, W(8, 'break'), 1.0, color=RED), ring('X1', W(8, 'break'), t1, GOLD, 1.0)] +
         [run('c2-long', x, 0.2, DUR['c2-long'], W(8, 'break'), t1) for x in ('X2', 'X3', 'X4', 'X5')],
         [pin('O1', 'LONG REBOUND · AT THE THREE-POINT LINE', S(8) + 0.4, W(8, 'break') - 0.1, 'red'), pin('X1', 'THE BREAK STARTS NOW', W(8, 'break'), t1, 'gold')], maxv=1.0)
    item('caption', S(8), t1, text='1 · MISSED SHOT')
    t0, t1 = t1, nxt(10)
    clip('02-steal', t0, t1, 'p1', [(t0, 0.2), (W(9, 'most'), m1['change'] + 0.3), (t1, m1['change'] + 2.4)], [key(t0, C_FAR), key(t1, C_MID)],
         [ring('O1', W(9, 'turnover') - 0.2, t1, RED, 1.05, True)] + [run('p1', x, m1['change'], m1['change'] + 2.4, W(9, 'most'), t1) for x in ('X4', 'X2', 'X3', 'X5')],
         [pin('O1', 'STEAL · ALREADY RUNNING', W(9, 'turnover'), W(9, 'most') - 0.1, 'red'), pin('O1', 'THE MOST DANGEROUS', W(9, 'most'), t1, 'red')], maxv=1.0)
    item('caption', S(9), t1, text='2 · LIVE-BALL TURNOVER')
    t0, t1 = t1, nxt(11)
    clip('02-dreb', t0, t1, 'c2-dreb', [(t0, 0.0), (W(10, 'Sprint'), 0.25), (W(10, 'not'), md['outlet'] + 0.3), (t1, DUR['c2-dreb'])],
         [key(t0, C_FAR), key(t1, C_MID)], passes('c2-dreb', 0, 9, t0, t1, WHITE) +
         [run('c2-dreb', x, 0.2, DUR['c2-dreb'], W(10, 'Sprint'), t1) for x in ('X1', 'X2', 'X3', 'X4', 'X5')],
         [pin('O5', 'REBOUND', S(10), W(10, 'Sprint') - 0.1, 'white'), pin('X1', 'RUN BEFORE THE OUTLET', W(10, 'Sprint'), t1, 'gold')], maxv=1.0)
    item('caption', S(10), t1, text='3 · DEFENSIVE REBOUND')
    t0, t1 = t1, nxt(12)
    clip('02-made', t0, t1, 'c2-made', [(t0, 0.0), (W(11, 'quick'), mm['inbound']), (W(11, 'not'), mm['inbound_c'] + 0.2), (t1, DUR['c2-made'])],
         [key(t0, C_FAR), key(t1, C_MID)], passes('c2-made', 0, 9, t0, t1, WHITE) + [ring('O5', S(11), W(11, 'quick') + 0.3, WHITE, 1.0)],
         [pin('O5', 'QUICK INBOUND', W(11, 'quick'), W(11, 'not') - 0.1, 'white')], maxv=1.0)
    item('caption', S(11), t1, text='4 · MADE BASKET + QUICK INBOUND')
    t0, t1 = t1, chcut(3)
    mw = M['m-watch']
    clip('02-watch', t0, t1, 'm-watch', [(t0, mw['steal']), (W(12, 'Recognize'), mw['change'] + 1.4), (t1, mw['change'] + 2.6)], [key(t0, C_FAR), key(t1, C_MID)],
         [ring('X1', S(12), t1, RED, 1.05)], [pin('X1', 'WATCHING', S(12) + 0.3, W(12, 'Recognize') - 0.1, 'red'), pin('X1', 'RECOGNIZE · THEN RUN', W(12, 'Recognize'), t1, 'gold')], maxv=1.0)
    item('caption', W(12, 'Recognize'), t1 + 0.1, text='RECOGNIZE, THEN RUN')

    # =========================================================================================== CH3 PRIORITIES
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Basket · ball · threats')
    t1 = nxt(15)
    clip('03-list', t0, t1, 'p1', [(t0, 0.0), (S(14), 0.3), (t1, m1['change'] + 0.4)], drift(C_FULL_P, t0, t1, 0.96, 3), [], [], maxv=0.2)
    item('point', S(14) - 0.1, t1 + 0.1, heading='First priorities', items=[
        {'text': '1  Sprint back', 'at': r3(W(14, 'Sprint') - 0.05)}, {'text': '2  Protect the basket', 'at': r3(W(14, 'Protect') - 0.05)},
        {'text': '3  Stop or delay the ball', 'at': r3(W(14, 'Stop') - 0.05)}, {'text': '4  Find the immediate threats', 'at': r3(W(14, 'Find') - 0.05)},
        {'text': '5  Communicate and recover', 'at': r3(W(14, 'Communicate') - 0.05)}])
    t0, t1 = t1, nxt(16)
    clip('03-rim', t0, t1, 'p1', [(t0, m1['change'] + 0.1), (t1, m1['change'] + 2.2)],
         [key(t0, C_FULL), key(t1, C_MID)],
         [run('p1', 'X4', m1['change'], m1['change'] + 3.2, t0, t1), ring('X4', t0 + 0.2, t1, GOLD, 1.05, True), space(0.0, 3.2, W(15, 'paint'), t1, 1.4)],
         [pin('X4', 'FIRST BACK · TO THE PAINT', S(15) + 0.2, t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(17)
    clip('03-ball', t0, t1, 'p1', [(t0, m1['change'] + 2.2), (t1, m1['slow'] + 1.2)], hold(C_MID, t0, t1),
         [ring('X1', S(16), t1, GOLD, 1.05, True), ring('O1', S(16), t1, WHITE, 1.0)],
         [pin('X1', 'PICKS UP THE BALL EARLY', S(16) + 0.2, W(16, 'slow') - 0.1, 'gold'), pin('O1', 'SLOWS DOWN', W(16, 'slow'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(18)
    clip('03-threats', t0, t1, 'p1', [(t0, m1['slow'] + 1.2), (W(17, 'shooters'), m1['stopped'] - 0.4), (t1, m1['stopped'] + 0.3)],
         [key(t0, C_MID), key(t1, C_FRONT)],
         [run('p1', x, m1['change'], m1['stopped'], t0, t1) for x in ('X2', 'X3', 'X5')] +
         [ring('O5', W(17, 'runner'), t1, RED, 1.05, True), ring('O3', W(17, 'shooters'), t1, RED, 1.0), ring('O2', W(17, 'shooters') + 0.15, t1, RED, 1.0)],
         [pin('O5', 'CLOSEST TO THE BASKET', W(17, 'runner'), t1, 'red'), pin('O3', 'SHOOTER', W(17, 'shooters'), t1, 'red'), pin('O2', 'SHOOTER', W(17, 'shooters') + 0.15, t1, 'red')], maxv=1.0)
    t0, t1 = t1, chcut(4)
    mx = M['c8-cross']
    clip('03-position', t0, t1, 'c8-cross', [(t0, 0.0), (W(18, 'If'), 0.3), (t1, mx['cross'] - 0.4)], [key(t0, C_FULL), key(t1, C_MID)],
         [ring('X1', W(18, 'If'), t1, GOLD, 1.05, True), run('c8-cross', 'X1', 0.2, mx['cross'], W(18, 'If'), t1)],
         [pin('X1', 'GUARD · DEEPEST', W(18, 'If') + 0.1, W(18, 'takes') - 0.1, 'gold'), pin('X1', 'TAKES THE RIM', W(18, 'takes'), t1, 'gold')], maxv=1.0)
    item('caption', S(18), W(18, 'If') - 0.1, text='JOBS BY POSITION, NOT BY NUMBER')

    # =========================================================================================== CH4 2 ON 1
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Protect the basket · buy time')
    mh, mk_, mcm = M['c4-hold'], M['c4-keep'], M['c4-commit']
    t1 = nxt(21)
    nb, nl = numbers('c4-hold', 0.8, ['O1', 'O2'], ['X1'], W(20, 'One'), t1, '2 v 1', 'O1')
    clip('04-job', t0, t1, 'c4-hold', [(t0, 0.0), (t1, 1.3)], drift(C_FRONT, t0, t1, 0.95, 3), nb + [ring('X1', W(20, 'job'), t1, GOLD, 1.05, True),
                                                                                                    space(0.0, 2.6, W(20, 'basket'), t1, 1.3)],
         nl + [pin('X1', 'PROTECT THE BASKET · BUY TIME', W(20, 'job'), t1, 'gold')], maxv=0.3)
    t0, t1 = t1, nxt(22)
    clip('04-read', t0, t1, 'c4-keep', [(t0, 0.2), (W(21, 'Read'), mk_['n_2v1'] + 1.4), (t1, mk_['n_2v1'] + 2.6)], hold(C_FRONT, t0, t1),
         [ring('X1', t0, t1, GOLD, 1.05), ring('O1', W(21, 'Read'), t1, WHITE, 1.0)],
         [pin('X1', 'IN THE PAINT · BALANCED', S(21) + 0.1, W(21, 'Read') - 0.1, 'gold'), pin('X1', 'READ THE BALL HANDLER', W(21, 'Read'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(23)
    clip('04-fake', t0, t1, 'c4-hold', [(t0, mh['fake'] - 0.9), (W(22, 'Fake'), mh['fake'] - 0.2), (W(22, 'Make'), mh['pass'] - 0.2), (t1, mh['pass_c'] + 0.3)],
         hold(C_FRONT, t0, t1), passes('c4-hold', 0, 9, t0, t1, WHITE) + [ring('X1', t0, t1, GOLD, 1.05, True)],
         [pin('X1', 'FAKE AT THE BALL', W(22, 'Fake'), W(22, 'drop') - 0.1, 'gold'), pin('X1', 'THEN DROP', W(22, 'drop'), t1, 'gold'),
          pin('O1', 'DECIDES EARLY', W(22, 'Make') + 0.3, t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(24)
    clip('04-commit', t0, t1, 'c4-commit', [(t0, 0.0), (W(23, 'one'), mcm['pass'] - 0.3), (t1, min(DUR['c4-commit'], mcm['layup_in'] + 0.3))],
         [key(t0, C_FRONT), key(t1, C_FIN)], passes('c4-commit', 0, 9, t0, t1, RED) + [ring('X1', t0, t1, RED, 1.05), space(0.0, 2.0, W(23, 'layup') - 0.3, t1, 1.2, color=RED)],
         [pin('X1', 'COMMITS TOO SOON', S(23) + 0.2, W(23, 'one') - 0.1, 'red'), pin('O2', 'OPEN LAYUP', W(23, 'layup'), t1, 'red')], maxv=1.12)
    t0, t1 = t1, chcut(5)
    clip('04-contest', t0, t1, 'c4-hold', [(t0, mh['pass_c'] - 0.5), (W(24, 'Sometimes'), mh['layup']), (W(24, 'Make'), mh['layup_in'] + 0.2), (t1, DUR['c4-hold'])],
         [key(t0, C_FRONT), key(W(24, 'Contest') + 0.5, C_FIN), key(t1, C_FIN)],
         [ring('X1', t0, W(24, 'Make'), GOLD, 1.05), ring('X2', W(24, 'trailer') - 0.3, t1, GOLD, 1.05, True)] + [run('c4-hold', 'X2', 0.4, DUR['c4-hold'], W(24, 'trailer') - 0.3, t1)],
         [pin('X1', 'CONTEST · NO FOUL', S(24) + 0.1, W(24, 'Sometimes') - 0.1, 'gold'), pin('O2', 'THEY STILL SCORE', W(24, 'Sometimes'), W(24, 'Make') - 0.1, 'white'),
          pin('X2', 'THE TRAILER ARRIVES', W(24, 'trailer'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH5 3 ON 2
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Tandem · talk · delay')
    mt, mp2 = M['c5-tandem'], M['p2']
    t1 = nxt(27)
    clip('05-tandem', t0, t1, 'c5-tandem', [(t0, 0.0), (t1, 1.0)], drift(C_FRONT, t0, t1, 0.95, 3),
         [band(['O1', 'O2', 'O3'], S(26) - 0.2, t1, GOLD, 0.16), ring('X1', W(26, 'top'), t1, GOLD, 1.05), ring('X2', W(26, 'basket'), t1, GOLD, 1.05)],
         [pin('O1', '3 v 2', t0 + 0.4, S(26) + 1.0, 'gold', 34), pin('X1', 'TOP', W(26, 'top'), t1, 'gold'), pin('X2', 'BOTTOM · THE BASKET', W(26, 'basket'), t1, 'gold')], maxv=0.3)
    t0, t1 = t1, nxt(28)
    clip('05-stop', t0, t1, 'c5-tandem', [(t0, 1.0), (t1, mt['wing'] - 0.1)], hold(C_FRONT, t0, t1),
         [ring('X1', t0, t1, GOLD, 1.05, True), ring('X2', W(27, 'bottom'), t1, GOLD, 1.05), ftext('FREE-THROW LINE', 0.0, 6.0, W(27, 'free-throw'), W(27, 'bottom'), 0.45)],
         [pin('X1', 'STOPS THE BALL', S(27) + 0.3, t1, 'gold'), pin('X2', 'PROTECTS THE RIM', W(27, 'bottom'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(29)
    clip('05-rotate', t0, t1, 'c5-tandem', [(t0, mt['wing'] - 0.1), (W(28, 'bottom'), mt['wing_c'] + 0.1), (t1, mt['wing_c'] + 0.9)], hold(C_FRONT, t0, t1),
         passes('c5-tandem', 0, 9, t0, t1, WHITE) + [run('c5-tandem', 'X2', mt['wing'], mt['wing_c'] + 1.2, W(28, 'bottom'), t1),
                                                     run('c5-tandem', 'X1', mt['wing'], mt['wing_c'] + 1.2, W(28, 'top'), t1)],
         [pin('X2', 'BOTTOM TAKES THE BALL', W(28, 'bottom'), W(28, 'top') - 0.1, 'gold'), pin('X1', 'TOP DROPS TO THE BASKET', W(28, 'top'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(30)
    clip('05-talk', t0, t1, 'c5-tandem', [(t0, mt['wing_c'] + 0.9), (t1, DUR['c5-tandem'])], [key(t0, C_FRONT), key(t1, C_MID)],
         passes('c5-tandem', 4, 9, t0, t1, WHITE) + [ring(x, W(29, 'trailers') - 0.3, t1, GOLD, 1.0, True) for x in ('X3', 'X4', 'X5')],
         [pin('X2', '"BALL!"', W(29, 'Ball'), W(29, 'Delay') - 0.1, 'gold'), pin('X1', '"BASKET!"', W(29, 'Basket'), W(29, 'Delay') - 0.1, 'gold'),
          pin('X4', 'THE TRAILERS ARRIVE', W(29, 'trailers'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(6)
    clip('05-extra', t0, t1, 'p2', [(t0, mp2['wing'] - 0.4), (t1, min(DUR['p2'], mp2['layup_in'] + 0.5))],
         [key(t0, C_FRONT), key(W(30, 'Two'), C_FIN), key(t1, C_FIN)], passes('p2', 0, 9, t0, t1, WHITE) + [ring('X1', W(30, 'Make'), t1, GOLD, 1.05)],
         [pin('O3', 'EXTRA PASS', W(30, 'extra'), W(30, 'Make') - 0.1, 'white'), pin('X1', 'CONTEST · MAKE IT HARD', W(30, 'Make'), t1, 'gold')], maxv=1.12)
    item('caption', W(30, 'Two'), W(30, 'Make') - 0.1, text='TWO CANNOT GUARD EVERYTHING')

    # =========================================================================================== CH6 RECOVERING
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Paint first · then match up')
    mo = M['c6-own']
    t1 = nxt(33)
    clip('06-lanes', t0, t1, 'p1', [(t0, m1['change'] - 0.1), (S(32), m1['change'] + 0.2), (t1, m1['change'] + 2.6)], drift(C_FULL, t0, t1, 0.93, 5),
         [run('p1', x, m1['change'], m1['change'] + 3.4, S(32), t1) for x in ('X2', 'X3', 'X4', 'X5')] + [space(0.0, 3.2, W(32, 'paint'), t1, 1.4)],
         [pin('X3', 'STRAIGHT LANES', W(32, 'straight'), W(32, 'not') - 0.1, 'gold'), pin('O1', 'NOT TO THE BALL', W(32, 'not'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(34)
    clip('06-look', t0, t1, 'p1', [(t0, m1['change'] + 2.6), (t1, m1['change'] + 4.0)], hold(C_MID, t0, t1),
         [ring('X3', S(33), t1, GOLD, 1.0), ring('X2', S(33), t1, GOLD, 1.0), ring('O5', W(33, 'closest'), t1, RED, 1.05, True)],
         [pin('X3', 'OVER THE SHOULDER', S(33) + 0.2, W(33, 'Who') - 0.1, 'gold'), pin('O3', 'NO DEFENDER?', W(33, 'Who'), W(33, 'closest') - 0.1, 'red'),
          pin('O5', 'CLOSEST TO THE BASKET?', W(33, 'closest'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, nxt(35)
    clip('06-match', t0, t1, 'p1', [(t0, m1['change'] + 4.0), (t1, m1['stopped'] + 0.6)], hold(C_FRONT, t0, t1),
         [ring(x, W(34, 'Match'), t1, GOLD, 0.95) for x in DEF],
         [pin('X4', 'STOP THE THREAT', S(34) + 0.1, W(34, 'Match') - 0.1, 'gold'), pin('X5', 'MATCH UP · TALK', W(34, 'Match'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(7)
    clip('06-own', t0, t1, 'c6-own', [(t0, 0.0), (W(35, 'You'), mo['skip'] - 0.2), (t1, min(DUR['c6-own'], mo['shot_in'] + 0.3))],
         [key(t0, C_FULL), key(W(35, 'You'), C_FRONT), key(t1, C_FRONT)], passes('c6-own', 0, 9, t0, t1, RED) +
         [run('c6-own', 'X4', 0.2, mo['skip'], S(35), t1, RED), ring('O3', W(35, 'open') - 0.3, t1, RED, 1.05, True)],
         [pin('X4', 'ACROSS THE COURT FOR HIS OWN MAN', S(35) + 0.3, W(35, 'You') - 0.1, 'red'), pin('O3', 'LEFT OPEN', W(35, 'open'), t1, 'red')], maxv=1.12)
    item('verdict', S(35) - 0.1, W(35, 'You') + 0.6, kind='mistake', label='MISTAKE', hold=1.4)

    # =========================================================================================== CH7 TRANSITION THREES
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Paint first · then out')
    m3 = M['p3']
    t1 = nxt(38)
    clip('07-runners', t0, t1, 'p3', [(t0, 0.0), (S(37), 0.2), (t1, m3['corner'] - 0.9)], [key(t0, C_FULL), key(t1, C_MID)],
         [route('O2', 0.2, m3['corner_c'], W(37, 'Corner') - 0.1, t1, RED, True), route('O4', 0.4, m3['trailer'], W(37, 'trailers') - 0.1, t1, RED, True),
          route('O3', 0.3, m3['swing'], W(37, 'wing') - 0.1, t1, RED, True), space(5.9, 1.0, W(37, 'Corner'), t1, 0.9, color=RED)],
         [pin('O2', 'CORNER RUNNER', W(37, 'Corner'), t1, 'red'), pin('O4', 'TRAILER', W(37, 'trailers'), t1, 'red'), pin('O3', 'EARLY WING PASS', W(37, 'wing'), t1, 'red')], maxv=1.0)
    t0, t1 = t1, nxt(39)
    clip('07-paint', t0, t1, 'p3', [(t0, m3['corner'] - 0.9), (t1, m3['corner'] + 0.1)], hold(C_MID, t0, t1),
         [run('p3', x, 0.2, m3['corner'] + 0.5, t0, t1) for x in ('X2', 'X3', 'X5')] + [space(0.0, 3.2, S(38), W(38, 'then'), 1.4)],
         [pin('X5', 'THE BASKET FIRST', S(38) + 0.2, W(38, 'then') - 0.1, 'gold'), pin('X2', 'THEN THE SHOOTER', W(38, 'then'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(40)
    clip('07-corner', t0, t1, 'p3', [(t0, m3['corner'] + 0.1), (t1, m3['swing'])], hold(C_FRONT, t0, t1),
         passes('p3', 0, m3['corner'] + 0.2, t0, t1, WHITE) + [ring('X2', S(39), t1, GOLD, 1.05, True), lane('O1', 'O2', S(39) + 0.4, t1, RED)],
         [pin('X2', 'ONE PASS AWAY', W(39, 'one') - 0.2, t1, 'gold'), pin('O2', 'CORNER', S(39) + 0.2, t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(41)
    clip('07-trailer', t0, t1, 'p3', [(t0, m3['swing']), (W(40, 'last'), m3['trailer'] - 0.3), (t1, m3['trailer_c'] + 0.3)], hold(C_FRONT, t0, t1),
         passes('p3', m3['swing'] - 0.1, m3['trailer'] + 0.1, t0, t1, WHITE) + [ring('O4', S(40), t1, RED, 1.05), ring('X5', W(40, 'last'), t1, GOLD, 1.05, True)],
         [pin('O4', 'TRAILER · LATE AT THE TOP', S(40) + 0.2, W(40, 'last') - 0.1, 'red'), pin('X5', 'LAST BACK FINDS HIM', W(40, 'last'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(8)
    clip('07-kick', t0, t1, 'p3', [(t0, m3['trailer_c'] + 0.3), (W(41, 'help'), m3['help'] + 0.3), (W(41, 'next'), m3['kick']), (W(41, 'Short'), m3['closeout'] + 0.2),
                                   (t1, m3['swing2'] + 0.3)], [key(t0, C_FRONT), key(W(41, 'next'), C_HALF), key(t1, C_HALF)],
         passes('p3', m3['drive'] - 0.5, 99, t0, t1, WHITE) + [ring('X3', W(41, 'next'), t1, GOLD, 1.05, True)],
         [pin('O4', 'DRIVE', S(41) + 0.2, W(41, 'help') - 0.1, 'white'), pin('X5', 'THE HELP STOPS IT', W(41, 'help'), W(41, 'next') - 0.1, 'gold'),
          pin('X3', 'CLOSES OUT', W(41, 'next'), W(41, 'Short') - 0.1, 'gold'), pin('X3', 'SHORT STEPS · HIGH HAND', W(41, 'Short'), t1, 'gold')], maxv=1.0)
    item('caption', W(41, 'Short'), t1 + 0.1, text='CLOSEOUT UNDER CONTROL')

    # =========================================================================================== CH8 CROSS-MATCHING
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Nearest threat first')
    t1 = nxt(44)
    clip('08-mis', t0, t1, 'c8-cross', [(t0, 0.0), (S(43), 0.3), (t1, mx['cross'] - 0.4)], [key(t0, C_FULL), key(t1, C_MID)],
         [ring('X1', W(43, 'guard'), t1, GOLD, 1.0), ring('X5', W(43, 'big'), t1, GOLD, 1.0)],
         [pin('X1', 'GUARD → ON THE CENTER', W(43, 'guard'), t1, 'gold'), pin('X5', 'BIG → ON THE POINT GUARD', W(43, 'big'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(45)
    clip('08-keep', t0, t1, 'c8-cross', [(t0, mx['cross'] - 0.4), (t1, mx['wing'] + 0.2)], hold(C_FRONT, t0, t1),
         [ring('X1', t0, t1, GOLD, 1.0), ring('X5', t0, t1, GOLD, 1.0)],
         [pin('X5', 'NEAREST THREAT', S(44) + 0.1, W(44, 'Keep') - 0.1, 'gold'), pin('X1', 'KEEP THE CROSS-MATCH', W(44, 'Keep'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(9)
    clip('08-switch', t0, t1, 'c8-cross', [(t0, mx['wing'] + 0.2), (W(45, 'call'), mx['switch'] - 0.2), (t1, DUR['c8-cross'])], [key(t0, C_FRONT), key(t1, C_HALF)],
         passes('c8-cross', 0, 9, t0, t1, WHITE) + [ring('X1', W(45, 'switch'), t1, GOLD, 1.05, True), ring('X5', W(45, 'switch'), t1, GOLD, 1.05, True)],
         [pin('O2', 'THE BALL STOPS', S(45) + 0.1, W(45, 'call') - 0.1, 'white'), pin('X5', '"SWITCH!"', W(45, 'call'), W(45, 'Never') - 0.1, 'gold'),
          pin('X1', 'BACK TO HIS MAN', W(45, 'back'), t1, 'gold')], maxv=1.0)
    item('caption', W(45, 'Never'), t1 + 0.1, text='NEVER WHILE THE BALL IS ATTACKING')

    # =========================================================================================== CH9 ORGANIZED DEFENSE
    cut['ch9'] = t0 = chcut(9)
    chapter(9, t0, 'From emergency to half court')
    mdg = M['c9-drag']
    t1 = nxt(48)
    clip('09-ends', t0, t1, 'p1', [(t0, m1['slow'] + 0.6), (W(47, 'stopped'), m1['stopped']), (t1, m1['stopped'] + 1.0)], [key(t0, C_FRONT), key(t1, C_HALF)],
         [ring('X1', W(47, 'stopped') - 0.2, t1, GOLD, 1.05)] + [ring(x, W(47, 'everyone'), t1, GOLD, 0.95) for x in ('X2', 'X3', 'X4', 'X5')],
         [pin('O1', 'BALL STOPPED', W(47, 'stopped'), t1, 'white'), pin('X4', 'EVERYONE GUARDED', W(47, 'everyone'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(49)
    clip('09-talk', t0, t1, 'c9-drag', [(t0, 0.0), (t1, mdg['screen'] - 0.9)], hold(C_HALF, t0, t1),
         [ring(x, W(48, 'Find'), t1, GOLD, 0.95) for x in DEF],
         [pin('X1', '"I HAVE THE BALL!"', S(48), W(48, 'Find') - 0.1, 'gold'), pin('X4', 'POINT · TALK', W(48, 'Point'), W(48, 'Find') - 0.1, 'gold'),
          pin('X3', 'HELP POSITION', W(48, 'help'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(10)
    clip('09-drag', t0, t1, 'c9-drag', [(t0, mdg['screen'] - 0.9), (W(49, 'big'), mdg['screen']), (W(49, 'normal'), mdg['use'] + 0.4), (t1, DUR['c9-drag'])],
         hold(C_HALF, t0, t1), passes('c9-drag', 0, 9, t0, t1, WHITE) + [ring('O5', S(49), W(49, 'big'), WHITE, 1.05), ring('X5', W(49, 'big'), t1, GOLD, 1.05, True)],
         [pin('O5', 'EARLY BALL SCREEN', S(49) + 0.2, W(49, 'big') - 0.1, 'white'), pin('X5', '"SCREEN!" · DROP', W(49, 'big'), W(49, 'normal') - 0.1, 'gold'),   # V2 C-038-3 (V-LABEL-COVER): one label at a time
          pin('X1', 'OVER THE SCREEN', W(49, 'normal'), t1, 'gold')], maxv=1.0)
    item('caption', W(49, 'normal'), t1 + 0.1, text='NORMAL COVERAGE · NO MORE EMERGENCY')

    # =========================================================================================== CH10 COMMON MISTAKES
    cut['ch10'] = chcut(10)
    chapter(10, cut['ch10'], 'Mistake → the right way')
    #  line, fix word, bad play, bad event, bad caption, red rings, good play, good start, fix caption, gold rings, bad cam, good cam
    MI = [(51, 'Sprint', 'm-complain', M['m-complain']['kick_c'] + 0.4, 'COMPLAINING · 5 ON 4', ['X3'],
           'c2-made', 0.0, 'SPRINT FIRST', ['X3'], C_MID, C_FAR),
          (52, 'Turn', 'm-watch', M['m-watch']['pass_c'] + 0.3, 'WATCHING THE TURNOVER', ['X1'],
           'p1', M['p1']['steal'] + 0.1, 'TURN AND RUN TO THE PAINT', ['X1', 'X4'], C_MID, C_MID),
          (53, 'One', 'm-chase', M['m-chase']['pass_c'] + 0.3, 'TWO ON THE BALL · RUNNER OPEN', ['X1', 'X2'],
           'c5-tandem', 0.6, 'ONE ON BALL · ONE ON RUNNER', ['X1', 'X2'], C_FRONT, C_FRONT),
          (54, ('The', 1), 'm-norim', M['m-norim']['pass_c'] + 0.3, 'NOBODY AT THE RIM', ['O5'],
           'c1-balance', 0.3, 'FIRST BACK TAKES THE RIM', ['X2'], C_FRONT, C_MID),
          (55, 'Take', 'c6-own', M['c6-own']['skip'] + 0.3, 'SEARCHING FOR HIS OWN MAN', ['X4'],
           'c8-cross', 0.6, 'TAKE THE NEAREST ATTACKER', ['X1', 'X5'], C_FRONT, C_MID),
          (56, ('The', 1), 'm-trailer', M['m-trailer']['shot'] + 0.3, 'TRAILER IGNORED · OPEN THREE', ['O4'],
           'p3', M['p3']['swing'] + 0.2, 'THE LAST BACK FINDS HIM', ['X5'], C_FRONT, C_FRONT),
          (57, 'Sprint', 'm-closeout', M['m-closeout']['blowby'] + 0.5, 'FLYING CLOSEOUT · BLOW-BY', ['X3'],
           'p3', M['p3']['kick'] - 0.4, 'CHOP THE FEET · HIGH HAND', ['X3'], C_HALF, C_HALF),
          (58, 'Keep', 'c1-crash', M['c1-crash']['long_c'] + 0.4, 'ALL FIVE CRASH · NOBODY BACK', ['O2'],
           'c1-balance', 0.2, 'KEEP PLAYERS BACK', ['X1', 'X2'], C_FULL, C_FAR)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, bc, gcm) in enumerate(MI):
        a = r3(cut['ch10'] + 2.4) if i == 0 else nxt(k)
        if i == 0:
            clip('10-card', cut['ch10'], a, bad, [(cut['ch10'], 0.0), (a, 0.2)], drift(bc, cut['ch10'], a, 0.97, 2), maxv=0.2)
        b = nxt(k + 1) if k < 58 else chcut(11)
        # V2 (C-038-3 S-READ): 'The' matched the lowercase 'the' of the mistake sentence (norm() ignores case), so mistakes
        # #4 and #6 lasted 1.0 / 0.65 s; ('The', 1) = the real start of the right-way sentence
        gc = r3((W(k, *cw) if isinstance(cw, tuple) else W(k, cw)) - 0.15)
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.05 * (gc - a))
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, push(bc, 0.97), 'linear')],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, gcm), key(b, push(gcm, 0.97), 'linear')],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH11 GAME SITUATIONS
    cut['ch11'] = t0 = chcut(11)
    chapter(11, t0, 'Game speed · then the replay')
    t1 = nxt(60)
    clip('11-card', t0, t1, 'p1', [(t0, 0.0), (t1, 0.05)], drift(C_FULL, t0, t1, 0.97, 2), maxv=0.1)

    def game(n, k, play, p0, p1_, follow, fin_cam, rk, anchors, pins, ov, freeze=None):
        """possession n: line k starts the game-speed run (through the long pause), the replay plays under line rk"""
        st = nxt(k)
        gend = r3(S(rk) - 0.25)
        p1_ = min(DUR[play], p0 + (gend - st))           # GAME SPEED = real time (1.0x), from the first word of line k
        g_of = lambda pt: st + (pt - p0)
        clip(f'11-p{n}-live', st, gend, play, [(st, p0), (gend, p1_)],
             [key(st, follow[0][1])] + [key(g_of(pt), c) for pt, c in follow[1:] if g_of(pt) < gend - 0.5] + [key(gend, fin_cam)], [], [], maxv=1.0)
        item('badge', st + 0.3, gend, text=f'POSSESSION {n} · GAME SPEED')
        b = nxt(rk + 1)
        anchors = [(gend, anchors[0][1])] + anchors[1:] + [(b, min(DUR[play], anchors[-1][1] + 0.6))]
        cams = [key(gend, follow[0][1])] + [key(g, c) for g, c in ((g, c) for g, c in rcams(anchors, follow))] + [key(b, push(fin_cam, 0.97), 'linear')]
        scr = list(pins)
        if freeze:
            # V2 (C-038-3 S-CONTRAST, SYS-5): navy plate + white text (the gold plate read ~1.4:1 on the light floor), under the badge
            scr.append({'type': 'freeze', 'label': freeze[1], 'tone': 'navy', 'labelTop': 128, 'from': freeze[0][0], 'to': freeze[0][1]})
        clip(f'11-p{n}-replay', gend, b, play, anchors, cams, ov, scr, maxv=1.12)
        item('badge', gend, b, text=f'POSSESSION {n} · TACTICAL REPLAY')
        return gend, b

    def rcams(anchors, follow):
        """replay cameras: the same follow shots, at the global times the replay reaches their play times"""
        out = []
        for pt, c in follow[1:]:
            for (g0_, p0_), (g1_, p1x) in zip(anchors, anchors[1:]):
                if p0_ <= pt <= p1x and p1x > p0_:
                    out.append((r3(g0_ + (g1_ - g0_) * (pt - p0_) / (p1x - p0_)), c))
                    break
        return out

    # possession 1: live-ball turnover (p1) -> half-court defense (freeze on the stopped ball)
    FOL1 = [(0.2, C_FAR), (m1['change'] + 0.6, C_FULL), (m1['change'] + 2.6, C_MID), (m1['stopped'] - 0.6, C_FRONT)]
    gfz = W(61, 'Half-court') - 0.05
    A1 = [(None, 0.2), (W(61, 'steal'), m1['steal']), (W(61, 'nearest'), m1['change'] + 0.3), (W(61, 'next'), m1['change'] + 2.2),
          (W(61, 'others'), m1['slow'] + 0.4), (gfz, m1['stopped']), (r3(Ee(61) + 0.6), m1['stopped'] + 0.0002)]
    pins1 = [pin('O1', 'THE STEAL', W(61, 'steal'), W(61, 'nearest') - 0.1, 'red'), pin('X4', 'TO THE PAINT', W(61, 'nearest'), gfz, 'gold'),
             pin('X1', 'STOPS THE BALL', W(61, 'next'), gfz, 'gold'), pin('X5', 'MATCH UP', W(61, 'others'), gfz, 'gold'),
             pin('X3', 'MATCH UP', W(61, 'others') + 0.15, gfz, 'gold')]
    ov1 = [run('p1', x, m1['change'], m1['stopped'], W(61, 'nearest'), gfz) for x in ('X4', 'X2', 'X3', 'X5')] + [ring(x, gfz, 999, GOLD, 0.95) for x in DEF]
    g1, b1 = game(1, 60, 'p1', 0.2, min(DUR['p1'], m1['reverse_c'] + 0.6), FOL1, C_HALF, 61, A1, pins1, ov1, ((gfz, r3(Ee(61) + 0.6)), 'HALF-COURT DEFENSE'))
    # possession 2: 3 v 2 conceded (p2)
    FOL2 = [(0.0, C_FULL), (1.6, C_FRONT), (mp2['extra'], C_FIN)]
    A2 = [(None, 0.9), (W(63, 'Top'), 1.2), (W(63, 'Bottom'), mp2['wing'] - 0.5), (W(63, 'top', 1), mp2['wing_c'] + 0.2), (W(63, 'extra'), mp2['extra']),
          (W(63, 'score'), mp2['layup']), (W(63, 'earn'), mp2['layup_in'] + 0.3)]
    nb2, nl2 = numbers('p2', 1.2, ['O1', 'O2', 'O3'], ['X1', 'X2'], None, None, '3 v 2', 'O1')
    pins2 = [pin('O1', '3 v 2', W(62, 'Three') - 0.2, W(63, 'Top') - 0.1, 'gold', 34), pin('X1', 'TOP STOPS THE BALL', W(63, 'Top'), W(63, 'Bottom') - 0.1, 'gold'),
             pin('X2', 'BOTTOM TAKES THE WING', W(63, 'Bottom'), W(63, 'extra') - 0.1, 'gold'), pin('X1', 'TOP DROPS', W(63, 'top', 1), W(63, 'extra') - 0.1, 'gold'),
             pin('O3', 'EXTRA PASS · TOO QUICK', W(63, 'extra'), W(63, 'score') - 0.1, 'red'), pin('X1', 'CONTESTED', W(63, 'score'), 999, 'gold')]
    g2, b2 = game(2, 62, 'p2', 0.0, min(DUR['p2'], mp2['layup_in'] + 0.4), FOL2, C_FIN, 63, A2, pins2,
                  passes('p2', 0, 99, None, None, WHITE) + [band(['O1', 'O2', 'O3'], None, W(63, 'Top'), GOLD, 0.16)])
    item('caption', W(63, 'score'), b2, text='THEY SCORE · THEY HAD TO EARN IT')
    # possession 3: early perimeter spacing (p3)
    FOL3 = [(0.0, C_FULL), (m3['corner'] - 0.4, C_FRONT), (m3['drive'], C_HALF)]
    A3 = [(None, m3['swing'] + 0.2), (W(65, 'Paint'), m3['drive'] - 0.2),
          (W(65, 'Both'), m3['kick']), (W(65, 'closeout'), m3['closeout'] + 0.3), (W(65, 'No'), m3['swing2']), (r3(Ee(65) + 0.5), m3['swing2_c'] + 0.4)]
    pins3 = [pin('O2', 'CORNER RUNNER', W(65, 'Corner'), W(65, 'Paint') - 0.1, 'red'), pin('O4', 'TRAILER', W(65, 'trailer'), W(65, 'Paint') - 0.1, 'red'),
             pin('X5', 'PAINT FIRST · THEN OUT', W(65, 'Paint'), W(65, 'Both') - 0.1, 'gold'), pin('X2', 'FOUND', W(65, 'Both'), 999, 'gold'),
             pin('X3', 'UNDER CONTROL', W(65, 'closeout'), 999, 'gold')]
    g3, b3 = game(3, 64, 'p3', 0.0, min(DUR['p3'], m3['swing2_c'] + 0.6), FOL3, C_HALF, 65, A3, pins3,
                  passes('p3', 0, 99, None, None, WHITE) + [ring('X3', W(65, 'closeout') - 0.3, 999, GOLD, 1.05, True)])
    item('caption', W(65, 'No'), b3, text='NO EASY THREE')
    # summary + outro
    t0 = b3
    cut['summary'] = r3(S(66) - 0.2)
    cut['outro'] = r3(W(67, 'E2A') - 0.4)
    t1 = r3(S(67) - 0.15)
    clip('11-summary', t0, t1, 'p1', [(t0, m1['stopped'] - 2.0), (t1, DUR['p1'])], [key(t0, C_HALF_P), key(t1, push(C_HALF_P, 0.97), 'linear')], maxv=1.0)
    item('summary', cut['summary'], t1 + 0.3, heading='TRANSITION DEFENSE · SIX PRIORITIES', items=[
        {'text': 'BALANCE THE FLOOR', 'at': r3(W(66, 'Balance') - 0.1)}, {'text': 'RECOGNIZE THE CHANGE', 'at': r3(W(66, 'Recognize') - 0.1)},
        {'text': 'SPRINT TO THE PAINT', 'at': r3(W(66, 'Sprint') - 0.1)}, {'text': 'STOP THE BALL', 'at': r3(W(66, 'Stop') - 0.1)},
        {'text': 'FIND THE SHOOTERS', 'at': r3(W(66, 'Find') - 0.1)}, {'text': 'MATCH UP, THEN ORGANIZE', 'at': r3(W(66, 'Match') - 0.1)}])
    clip('11-two', t1, cut['outro'], 'p1', [(t1, m1['steal'] - 0.2), (cut['outro'], m1['change'] + 1.0)], [key(t1, C_FULL), key(cut['outro'], push(C_FULL, 0.96), 'linear')],
         [run('p1', x, m1['change'], m1['change'] + 1.6, t1 + 0.3, cut['outro']) for x in ('X4', 'X1')], [], maxv=1.0)
    item('caption', S(67), cut['outro'] + 0.2, text='WIN THE FIRST TWO SECONDS')
    clip('11-end', cut['outro'], END, 'p1', [(cut['outro'], DUR['p1'] - 0.01), (END, DUR['p1'])], [key(cut['outro'], C_OUT), key(END, C_OUT)], mk=False)
    item('outro', cut['outro'], END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch10'], off='OFFENSE 1–5 · ATTACKS LEFT TO RIGHT', **{'def': 'DEFENSE D1–D5 · TRANSITION DEFENSE, FULL COURT'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-038-transition-defense', 'title': 'E2A LEARN 038 - Transition Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'FAR': C_FAR, 'MID': C_MID, 'FRONT': C_FRONT, 'HALF': C_HALF, 'FIN': C_FIN}}
    props = {'episode': ep, 'learn': learn}

    # V2 (13 Dec 2026, owner QA) SYS-7 reading time: a caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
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

    # SYS-3: a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
    sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
    from caption_cover import place_captions  # noqa: E402
    left = place_captions(props)
    assert not left, ('SYS-3: captions cover the action at the bottom and at the top: reframe', left)
    tops = [round(c['from'], 2) for c in learn if c.get('pos') == 'top']
    if tops:
        print('SYS-3 captions moved to the top at', tops, file=sys.stderr)
    return props, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al038.fit.words.json'))
    ap.add_argument('--voice', default='e2al038/voice.wav')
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
