#!/usr/bin/env python3
"""E2A LEARN 019 - Breaking Man-to-Man Full-Court Pressure (E2AL-019). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Offence view of the man-to-man press and of the E2AL-018 run and jump (same alignment, same jump rules, labels D1-D5,
gold ring on the jumper, JUMP / RUN / SWITCH / TRAP pins, red only for errors). Defenders are computed by rule
(learn/lib/manpress.py). Plays: plays.py (22 plays, all validators green).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al019.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 11 plays the possession at game speed inside the long pause after
"Watch it at game speed.", then a tactical replay under the description line. Chapter 12: MISTAKE #N, then CORRECT
EXECUTION, split on the 1.3 s pause between the error and its fix.

  python3 learn/episodes/E2AL-019/_gen-e2al019.py --voice e2al019/mix.final.wav --out /tmp/e2al19/props.json [--meta M.json]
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
PL = {k.replace('e2al19-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Recognizing man-to-man pressure', 'Creating separation before receiving', 'Inbound positioning',
            'Using screens to receive the ball', 'Protecting the ball under pressure', 'Changing pace and direction',
            'Passing ahead', 'Recognizing jump switches', 'Escaping double teams', 'Attacking the resulting advantage',
            'Common mistakes', 'Key takeaways']
CH_LINE = [1, 4, 7, 11, 15, 19, 23, 26, 29, 33, 37, 43, 49]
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
# side camera (fc_cam yaw 90): the inbound end (y=28) is screen-left, the attacked basket (y=0) screen-right.
def panel(c, frac=0.31, k=1.1):
    """same shot with room for the point panel on the right (court slid to the left of the frame)"""
    d = c['dist'] * k
    w = 2 * d * math.tan(math.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] - 0.5 * frac * w)
    return {**c, 'dist': r3(d), 'target': tg}


C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_BACK = fc_cam((-7.6, 7.6, 12.6, 29.2))                       # inbound end, first catch, first dribbles
C_MID = fc_cam((-7.6, 7.6, 5.0, 26.0))
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 19.0))
C_FIN = fc_cam((-6.8, 6.8, -0.3, 13.0), pitch=50)              # the finish: tighter on the attacked basket
C_FIN3 = fc_cam((-8.0, 7.8, -0.9, 12.6), pitch=52)            # V3 3 v 2: the whole half court, corner and block clear of the edges
C_ACT = fc_cam((-2.0, 7.6, 11.0, 26.6), pitch=50)               # right side of the backcourt (run and jump side)
C_CATCH = fc_cam((0.0, 6.8, 17.5, 28.9), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))   # the catch zone, close
C_INB = fc_cam((-3.0, 7.0, 19.0, 29.2), pitch=48, safe=(0.05, 0.05, 0.14, 0.15))    # inbounder + receivers
C_FULL_P, C_BACK_P, C_ACT_P, C_MID_P = panel(C_FULL), panel(C_BACK), panel(C_ACT), panel(C_MID)
C_FULL_PW = panel(fc_cam((-7.6, 7.6, -0.3, 31.2)), k=1.16)   # V2 (C-019-3): panel shot that keeps the inbounder (y 28.75+) in frame
C_ACT_PW = panel(C_ACT, frac=0.5, k=1.45)                    # V2 (S-PANEL): 01-habits players clear of the point panel
STAMP_TOP = 772                                               # V2 (S-PANEL): ch 12 verdict stamp between the players and the caption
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


def links(fr, to, pairs=None, color=WHITE):
    """man-to-man links (defender -> his man)"""
    pairs = pairs or [(f'X{i}', f'O{i}') for i in range(1, 6)]
    return [{'type': 'passLane', 'src': x, 'dst': o, 'color': color, 'w': 0.7, 'from': fr, 'to': to} for x, o in pairs]


def trap_area(play, t, fr, to, d1, d2, ball='O1', r=1.4):
    bx, by = pos(play, ball, t)
    a, b = pos(play, d1, t), pos(play, d2, t)
    return space((bx * 2 + a[0] + b[0]) / 4, (by * 2 + a[1] + b[1]) / 4, fr, to, r, color=RED)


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

    END = r3(Ee(51) + 3.6)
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

    jring = lambda fr, to: ring('X2', fr, to, GOLD, 1.0, True)      # the jumper (E2AL-018 convention)

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    gy = W(0, 'You')
    clip('00-intro', t0, gy - 0.2, 'c2-align', [(t0, 0.0), (gy - 0.2, 4.0)], [key(0, C_INTRO), key(gy - 0.2, C_FULL)],
         links(1.2, gy - 0.2), [], maxv=0.9)
    clip('00-calm', gy - 0.2, t1, 'c7-pace', [(gy - 0.2, 2.6), (W(0, 'calmer') , 3.6), (t1, 7.4)], [key(gy - 0.2, C_ACT), key(t1, push(C_ACT, 0.96), 'linear')],
         [ring('O1', W(0, 'calmer'), t1, GOLD, 1.0, True)], [pin('X1', 'D1', gy, W(0, 'calmer') - 0.1, 'white'), pin('O1', 'CALM · SMART', W(0, 'calmer'), t1, 'gold')], maxv=1.0)
    item('intro', 0, gy - 0.25, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING MAN-TO-MAN', 'FULL-COURT PRESSURE'],
         sub='Calmer. Smarter. Not just faster.', code='E2AL-019')
    item('caption', gy, W(0, 'calmer') - 0.1, text='NOT FASTER THAN YOUR DEFENDER...')
    item('caption', W(0, 'calmer'), t1 + 0.2, text='...CALMER AND SMARTER')

    # =========================================================================================== CH1 INTRODUCTION
    t0 = cut['ch1']
    chapter(1, t0, 'Four habits beat pressure')
    t1 = nxt(3)
    ge = W(2, 'every')
    clip('01-every', t0, t1, 'c3-vcut', [(t0, 0.0), (t1, 2.5)], hold(C_BACK, t0, t1),
         links(ge - 0.1, t1) + [band(DEF, W(2, 'They'), t1, RED, 0.12)],
         [pin('X1', 'D1', ge, t1, 'white'), pin('X2', 'D2', ge + 0.1, t1, 'white'), pin('X3', 'D3', ge + 0.2, t1, 'white')], maxv=0.4)
    item('caption', ge - 0.1, W(2, 'They') - 0.1, text='EVERY ATTACKER HAS A DEFENDER · ALL OVER THE FLOOR')
    item('caption', W(2, 'They'), t1 + 0.1, text='DON\'T BE RUSHED', tone='red')
    t0, t1 = t1, chcut(2)
    clip('01-habits', t0, t1, 'c7-pace', [(t0, 1.0), (W(3, 'dribble') , 2.4), (W(3, 'decide'), 4.5), (t1, 7.6)], hold(C_ACT_PW, t0, t1),
         [ring('O1', W(3, 'calm') - 0.1, t1, GOLD, 1.0)], [pin('O1', 'CALM', W(3, 'calm'), W(3, 'dribble') - 0.1, 'gold'),
                                                          pin('O1', 'DRIBBLE ALIVE', W(3, 'dribble'), W(3, 'read') - 0.1, 'gold'),
                                                          pin('O1', 'READ THE SPACE', W(3, 'read'), W(3, 'decide') - 0.1, 'gold'),
                                                          pin('O1', 'DECIDE EARLY', W(3, 'decide'), t1, 'gold')], maxv=1.0)
    item('point', t0 + 0.1, t1 + 0.2, heading='Four habits', items=[
        {'text': 'Stay calm', 'at': r3(W(3, 'calm') - 0.05)}, {'text': 'Keep your dribble alive', 'at': r3(W(3, 'dribble') - 0.2)},
        {'text': 'Read the space', 'at': r3(W(3, 'read') - 0.05)}, {'text': 'Decide before the ball arrives', 'at': r3(W(3, 'decide') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH2 RECOGNIZING
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Read it before the throw-in')
    t1 = nxt(6)
    gt = W(5, 'touching')
    clip('02-read', t0, t1, 'c2-align', [(t0, 0.0), (t1, 5.0)], hold(C_BACK, t0, t1),
         links(gt - 0.1, t1) + [band(DEF, W(5, 'Nobody') - 0.1, t1, WHITE, 0.12)],
         [pin('X1', 'DENIES', W(5, 'denying') - 0.1, t1, 'white'), pin('X2', 'DENIES', W(5, 'denying'), t1, 'white'),
          pin('X5', 'D5 · HIS MAN, NOT AN AREA', W(5, 'Nobody'), t1, 'white')], maxv=0.6)
    item('caption', S(5), gt - 0.1, text='READ THE DEFENSE BEFORE THE THROW-IN')
    item('caption', gt, W(5, 'Nobody') - 0.1, text='ON HIS MAN · DENYING')
    item('caption', W(5, 'Nobody'), t1 + 0.1, text='NOBODY GUARDS AN AREA')
    t0, t1 = t1, chcut(3)
    gi, gd = W(6, 'inbounder'), W(6, 'deep')
    gif = W(6, 'If')
    clip('02-deep', t0, t1, 'c2-long', [(t0, 0.3), (gif - 0.3, 2.0), (t1, 7.2)], [key(t0, C_FULL_PW), key(gif, C_FULL), key(t1 - 1.6, C_FULL), key(t1, C_FIN)],
         [ring('X4', gi - 0.2, gd - 0.3, WHITE, 1.0), ring('X5', gd - 0.2, t1, RED, 1.05, True), ring('O5', gif, t1, GOLD, 1.0, True)] +
         passes('c2-long', 0, 3, gif, t1, GOLD),
         [pin('X4', 'INBOUNDER GUARDED?', gi - 0.1, gd - 0.3, 'white'), pin('X5', 'ANYONE DEEP?', gd - 0.2, gif - 0.1, 'white'),
          pin('X5', 'NOBODY DEEP', gif, t1, 'red'), pin('O5', 'ONE PASS', W(6, 'pass') - 0.1, t1, 'gold')], maxv=1.08)
    item('point', t0 + 0.1, gif - 0.05, heading='Two questions', items=[
        {'text': 'Is the inbounder guarded?', 'at': r3(gi - 0.4)}, {'text': 'Anyone deep behind?', 'at': r3(gd - 0.6)}])
    item('caption', gif + 0.1, t1 + 0.1, text='NOBODY DEEP: ONE GOOD PASS BEATS EVERYONE')

    # =========================================================================================== CH3 SEPARATION
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Change of direction, not speed')
    t1 = nxt(9)
    vc, p7 = M['c3-vcut'], M['c7-pace']
    gw = r3(W(8, 'Walk') - 0.2)
    clip('03-sep', t0, gw, 'c7-pace', [(t0, p7['hesitate'] - 1.2), (gw, DUR['c7-pace'] - 0.3)], hold(C_ACT, t0, gw),
         [route('O1', p7['burst'], DUR['c7-pace'], S(8), gw, GOLD)], [pin('O1', 'CHANGE OF DIRECTION', S(8) + 0.2, gw, 'gold')], maxv=0.8)
    t0 = gw
    clip('03-vcut', t0, t1, 'c3-vcut', [(t0, 0.0), (W(8, 'Walk'), 0.3), (W(8, 'plant'), vc['plant']), (W(8, 'explode') + 0.4, vc['plant'] + 0.55),
                                         (t1, vc['inbound'] + 0.2)], hold(C_CATCH, t0, t1),
         [route('O1', 0.3, vc['catch'], W(8, 'Walk'), t1, GOLD), ring('X1', S(8), W(8, 'plant'), WHITE, 1.0)],
         [pin('O1', 'WALK HIM DOWN', W(8, 'Walk'), W(8, 'plant') - 0.1, 'gold'), pin('O1', 'PLANT', W(8, 'plant'), W(8, 'explode') - 0.1, 'gold'),
          pin('O1', 'EXPLODE BACK', W(8, 'explode'), W(8, 'That') - 0.1, 'gold'), pin('O1', 'V-CUT', W(8, 'That'), t1, 'gold')], maxv=0.9)
    item('caption', S(8), W(8, 'Walk') - 0.1, text='SEPARATION = CHANGE OF DIRECTION, NOT SPEED')
    item('caption', W(8, 'That'), t1 + 0.1, text='THE V-CUT')
    t0, t1 = t1, nxt(10)
    clip('03-catch', t0, t1, 'c3-vcut', [(t0, vc['inbound'] + 0.2), (W(9, 'Catch') + 0.3, vc['catch'] + 0.05), (W(9, 'pivot'), vc['catch'] + 0.5),
                                         (t1, DUR['c3-vcut'] - 0.4)], hold(C_CATCH, t0, t1),
         passes('c3-vcut', 0, 4, t0, t1, GOLD) + [ring('O1', S(9), t1, GOLD, 1.0)],
         [pin('O1', 'TARGET HAND', S(9), W(9, 'Catch') - 0.1, 'gold'), pin('O1', 'TWO HANDS · BOTH FEET', W(9, 'Catch'), W(9, 'pivot') - 0.1, 'gold'),
          pin('O1', 'PIVOT · FACE THE COURT', W(9, 'pivot'), W(9, 'dribble') + 0.2, 'gold'), pin('O1', 'THEN DRIBBLE', W(9, 'dribble') + 0.2, t1, 'gold')], maxv=0.9)
    t0, t1 = t1, chcut(4)
    bd = M['c3-backdoor']
    clip('03-backdoor', t0, t1, 'c3-backdoor', [(t0, 0.5), (W(10, 'jumps'), bd['plant'] - 0.2), (W(10, 'behind'), bd['plant'] + 0.35), (t1, bd['catch'] + 1.4)],
         hold(C_ACT, t0, t1, 0.95), passes('c3-backdoor', 0, 4, W(10, 'behind'), t1, GOLD) + [ring('X1', W(10, 'jumps') - 0.1, W(10, 'behind'), WHITE, 1.0)],
         [pin('X1', 'JUMPS THE V-CUT', W(10, 'jumps'), W(10, 'behind') - 0.1, 'white'), pin('O1', 'BACKDOOR', W(10, 'behind'), W(10, 'long') - 0.1, 'gold'),
          pin('O1', 'LONG PASS', W(10, 'long'), t1, 'gold')], maxv=1.05)

    # =========================================================================================== CH4 INBOUND POSITIONING
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'FIBA Art. 17 · five seconds')
    t1 = nxt(13)
    ga = W(12, 'After')
    clip('04-spot', t0, t1, 'c4-inbound', [(t0, 0.0), (ga, 1.2), (t1, 1.8)], hold(C_INB, t0, t1),
         [ring('O4', S(12), t1, GOLD, 1.0), ftext('BASELINE', 0.0, 28.6, S(12), ga, 0.55, WHITE)],
         [pin('O4', 'A STEP BEHIND THE LINE', S(12) + 0.3, W(12, 'beside') - 0.1, 'gold'), pin('O4', 'BESIDE THE BACKBOARD · NOT BEHIND IT', W(12, 'beside'), ga - 0.1, 'gold'),
          pin('O4', 'AFTER A MADE BASKET: MAY RUN THE BASELINE', ga, t1, 'white')], maxv=0.5)
    item('caption', ga, t1 + 0.1, text='THROWER MAY RUN THE ENDLINE', sub='FIBA Art. 17')
    t0, t1 = t1, nxt(14)
    ib4 = M['c4-inbound']
    gp2 = W(13, 'pass', 1)
    clip('04-five', t0, t1, 'c4-inbound', [(t0, 1.8), (gp2, ib4['inbound'] - 0.05), (t1, DUR['c4-inbound'])], hold(C_INB, t0, t1),
         passes('c4-inbound', 0, 9, gp2 - 0.2, t1, GOLD) + [ftext('5 SECONDS', 0.0, 26.2, S(13), W(13, 'Ball') - 0.1, 0.7, GOLD)],
         [pin('O4', 'BALL HIGH', W(13, 'Ball'), W(13, 'fake') - 0.1, 'gold'), pin('O4', 'PASS FAKE', W(13, 'fake'), gp2 - 0.1, 'gold'),
          pin('X4', 'HANDS MOVE', W(13, 'hands') - 0.1, gp2 - 0.1, 'white'), pin('O4', 'AWAY FROM THE HANDS', gp2, t1, 'gold')], maxv=0.9)
    item('caption', S(13), W(13, 'Ball') - 0.1, text='FIVE-SECOND THROW-IN')
    t0, t1 = t1, chcut(5)
    gn = W(14, 'Never')
    clip('04-high', t0, gn - 0.15, 'c3-vcut', [(t0, 0.0), (gn - 0.15, 1.2)], hold(C_INB, t0, gn - 0.15),
         [ring('O1', t0, gn, GOLD, 1.0), ring('O2', t0, gn, GOLD, 1.0), ftext('FREE-THROW LINE EXTENDED', 0.0, 22.6, S(14) + 0.2, gn - 0.15, 0.55, GOLD)],
         [pin('O1', 'START HIGH', S(14) + 0.3, gn - 0.15, 'gold')], maxv=0.4)
    c4c = M['c4-corner']
    clip('04-corner', gn - 0.15, t1, 'c4-corner', [(gn - 0.15, 0.2), (W(14, 'trap'), c4c['trap']), (t1, DUR['c4-corner'] - 0.4)], hold(C_BACK, gn - 0.15, t1),
         passes('c4-corner', 0, 9, gn, t1, RED) + [ring('O1', gn, t1, RED, 1.0), trap_area('c4-corner', c4c['trap'] + 0.4, W(14, 'trap'), t1, 'X1', 'X4')],
         [pin('X4', 'TRAP', W(14, 'trap'), t1, 'red')], maxv=1.0)
    item('caption', gn, t1 + 0.1, text='NEVER CATCH IN THE CORNER · THE TRAP WAITS THERE', tone='red')

    # =========================================================================================== CH5 SCREENS
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Legal · stationary · shoulder to shoulder')
    t1 = nxt(17)
    sc = M['c5-screen']
    clip('05-denied', t0, t1, 'c5-screen', [(t0, 0.0), (W(16, 'teammate'), 0.6), (t1, sc['screen'] + 0.1)], hold(C_CATCH, t0, t1),
         [ring('X1', S(16), W(16, 'teammate') - 0.1, WHITE, 1.0), ring('O3', W(16, 'teammate'), t1, GOLD, 1.0)],
         [pin('X1', 'DENIES THE POINT GUARD', S(16) + 0.3, W(16, 'teammate') - 0.1, 'white'), pin('O3', 'LEGAL SCREEN · STATIONARY', W(16, 'legal') - 0.1, t1, 'gold')], maxv=0.9)
    t0, t1 = t1, nxt(18)
    clip('05-free', t0, t1, 'c5-screen', [(t0, sc['screen'] + 0.1), (W(17, 'cuts'), sc['screen_hit'] - 0.1), (W(17, 'free'), sc['catch']), (t1, sc['catch'] + 1.0)],
         hold(C_CATCH, t0, t1), passes('c5-screen', 0, 9, t0, t1, GOLD) + [route('O1', sc['screen'], sc['catch'], W(17, 'cuts') - 0.2, t1, GOLD)],
         [pin('O1', 'WAITS FOR THE SCREEN', S(17), W(17, 'cuts') - 0.1, 'gold'), pin('O1', 'SHOULDER TO SHOULDER', W(17, 'cuts'), W(17, 'free') - 0.1, 'gold'),
          pin('O1', 'FREE', W(17, 'free'), t1, 'gold'), pin('X1', 'ON THE SCREEN', W(17, 'shoulder') + 0.2, W(17, 'free'), 'white')], maxv=1.0)
    t0, t1 = t1, chcut(6)
    sw = M['c5-switch']
    clip('05-switch', t0, t1, 'c5-switch', [(t0, 1.4), (W(18, 'switches'), 2.5), (W(18, 'slips'), 3.3), (t1, sw['catch'] + 1.2)], hold(C_CATCH, t0, t1),
         passes('c5-switch', 0, 9, W(18, 'slips'), t1, GOLD) + [ring('O3', W(18, 'seals') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X3', 'SWITCH', W(18, 'switches') - 0.1, W(18, 'seals') - 0.1, 'white'), pin('O3', 'SEAL · SLIP', W(18, 'seals'), W(18, 'Someone') - 0.1, 'gold'),
          pin('O3', 'OPEN', W(18, 'Someone'), t1, 'gold')], maxv=1.0)
    item('caption', W(18, 'Someone'), t1 + 0.1, text='SOMEONE IS ALWAYS OPEN')

    # =========================================================================================== CH6 PROTECTING THE BALL
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Strong · low · far hand')
    t1 = nxt(21)
    cp = M['c6-protect']
    clip('06-chin', t0, t1, 'c6-protect', [(t0, 0.2), (W(20, 'chin'), cp['catch'] + 0.05), (W(20, 'Rip'), cp['catch'] + 0.5), (t1, cp['catch'] + 1.3)],
         hold(C_CATCH, t0, t1), passes('c6-protect', 0, 9, t0, t1, GOLD) + [ring('O1', W(20, 'chin') - 0.1, t1, GOLD, 1.0)],
         [pin('O1', 'CHIN IT · STRONG', W(20, 'chin'), W(20, 'Rip') - 0.1, 'gold'), pin('O1', 'RIP LOW · AWAY FROM THE HANDS', W(20, 'Rip'), t1, 'gold')], maxv=0.6)
    t0, t1 = t1, nxt(22)
    clip('06-side', t0, t1, 'c6-protect', [(t0, cp['catch'] + 1.3), (t1, DUR['c6-protect'] - 0.3)], hold(C_ACT, t0, t1),
         [ring('O1', t0, t1, GOLD, 1.0)], [pin('X1', 'PRESSURE FROM THE SIDE', S(21) + 0.3, W(21, 'Dribble') - 0.1, 'white'),
                                          pin('O1', 'FAR HAND', W(21, 'Dribble'), W(21, 'body') - 0.1, 'gold'),
                                          pin('O1', 'BODY BETWEEN · ARM AS A SHIELD', W(21, 'body'), t1, 'gold')], maxv=0.9)
    item('caption', W(21, 'off'), t1 + 0.1, text='THE OFF ARM SHIELDS · NEVER PUSHES')
    t0, t1 = t1, chcut(7)
    p7 = M['c7-pace']
    clip('06-change', t0, t1, 'c7-pace', [(t0, p7['catch'] + 0.6), (W(22, 'Change'), p7['burst'] + 0.6), (t1, p7['burst'] + 2.4)], hold(C_ACT, t0, t1),
         [ring('O1', t0, t1, GOLD, 1.0)], [pin('O1', 'LOW · MOVING', S(22) + 0.2, W(22, 'Change') - 0.1, 'gold'),
                                          pin('O1', 'CHANGE HANDS WHEN HE CHANGES SIDES', W(22, 'Change'), t1, 'gold')], maxv=0.9)
    item('caption', W(22, 'in'), t1 + 0.1, text='IN FRONT OF YOUR BODY · AWAY FROM HIM')

    # =========================================================================================== CH7 PACE AND DIRECTION
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Slow · settle · go')
    t1 = nxt(25)
    clip('07-pace', t0, t1, 'c7-pace', [(t0, p7['catch'] + 0.4), (W(24, 'Slow'), p7['hesitate'] - 0.6), (W(24, 'hesitation'), p7['hesitate'] + 0.6),
                                        (W(24, 'burst'), p7['burst'] + 0.5), (t1, DUR['c7-pace'])], hold(C_ACT, t0, t1),
         [route('O1', p7['burst'], DUR['c7-pace'], W(24, 'crossover'), t1, GOLD)],
         [pin('O1', 'FULL SPEED = EASY TO GUARD', S(24) + 0.2, W(24, 'Slow') - 0.1, 'white'), pin('O1', 'SLOW DOWN', W(24, 'Slow'), W(24, 'settle') - 0.1, 'gold'),
          pin('X1', 'HE SETTLES', W(24, 'settle') - 0.1, W(24, 'go') + 0.3, 'white'), pin('O1', 'HESITATION · CROSSOVER · BURST', W(24, 'hesitation'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(8)
    rt = M['c7-retreat']
    clip('07-retreat', t0, t1, 'c7-retreat', [(t0, rt['catch'] + 0.6), (W(25, 'Retreat'), rt['retreat'] - 0.1), (W(25, 'attack'), rt['retreat'] + 2.0), (t1, DUR['c7-retreat'] - 0.3)],
         hold(C_ACT, t0, t1), [ftext('SIDELINE', 6.9, 20.5, S(25), W(25, 'Retreat'), 0.5, RED)],
         [pin('O1', 'FORCED TO THE SIDELINE', S(25) + 0.2, W(25, 'Retreat') - 0.1, 'white'), pin('O1', 'RETREAT DRIBBLE', W(25, 'Retreat'), W(25, 'see') - 0.1, 'gold'),
          pin('O1', 'SEE THE FLOOR', W(25, 'see'), W(25, 'attack') - 0.1, 'gold'), pin('O1', 'ATTACK AGAIN', W(25, 'attack'), t1, 'gold')], maxv=1.0)
    item('caption', W(25, 'Two'), t1 + 0.1, text='TWO DRIBBLES BACK · REGAIN YOUR SPACE')

    # =========================================================================================== CH8 PASSING AHEAD
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'The pass is faster than any dribble')
    t1 = nxt(28)
    ah = M['c8-ahead']
    clip('08-beat', t0, t1, 'c8-ahead', [(t0, ah['catch'] + 0.3), (t1, ah['ahead'] - 1.0)], hold(C_ACT, t0, t1),
         [ring('O1', W(27, 'beat') - 0.2, t1, GOLD, 1.0)], [pin('O1', 'BEAT YOUR MAN', W(27, 'beat'), W(27, 'look') - 0.1, 'gold'),
                                                           pin('O1', 'LOOK AHEAD FIRST', W(27, 'look'), t1, 'gold')], maxv=1.05)
    t0, t1 = t1, chcut(9)
    gth = W(28, 'throw')
    clip('08-ahead', t0, t1, 'c8-ahead', [(t0, ah['ahead'] - 1.0), (gth, ah['ahead'] + 0.25), (t1, ah['ahead_c'] + 2.2)], [key(t0, C_MID), key(t1, push(C_MID, 0.96), 'linear')],
         passes('c8-ahead', 4, 9, t0, t1, GOLD) + [ring('X4', S(28) + 1.5, t1, WHITE, 1.0), ring('O2', S(28), t1, GOLD, 1.0, True)],
         [pin('O2', 'AHEAD · AWAY FROM HIS DEFENDER', S(28) + 0.2, gth - 0.1, 'gold'), pin('X4', 'IN THE LANE', W(28, 'stands'), t1, 'white'),
          pin('O1', 'OVER HIM, NEVER THROUGH', gth, t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH9 JUMP SWITCHES
    cut['ch9'] = t0 = chcut(9)
    chapter(9, t0, 'The Run and Jump Press')   # SYS-11: cite by title
    t1 = nxt(31)
    j9 = M['c9-jump']
    gj = W(30, 'jumps')
    clip('09-run', t0, t1, 'c9-jump', [(t0, j9['catch'] + 0.2), (W(30, 'second'), j9['jump'] - 0.3), (gj, j9['jump'] + 0.25), (t1, j9['jump'] + 0.45)],
         hold(C_ACT, t0, t1), [jring(W(30, 'second') - 0.1, t1)],
         [pin('X1', 'RUN · LETS YOU BEAT HIM', W(30, 'beat') - 0.1, W(30, 'second') - 0.1, 'white'), pin('X2', 'D2 LEAVES HIS MAN', W(30, 'second'), gj - 0.1, 'gold'),
          pin('X2', 'JUMP', gj, t1, 'gold')], maxv=0.9)
    item('caption', S(30), W(30, 'Then') - 0.1, text='RUN AND JUMP LETS YOU BEAT HIM')
    t0, t1 = t1, nxt(32)
    clip('09-see', t0, t1, 'c9-jump', [(t0, j9['jump'] - 0.6), (t1, j9['ahead'] - 0.02)], hold(C_MID, t0, t1),
         [jring(t0, t1), ring('O2', W(31, 'open') - 0.3, t1, GOLD, 1.0, True), space(*pos('c9-jump', 'O2', j9['ahead']), W(31, 'open') - 0.2, t1, 0.9)],
         [pin('O1', 'EYES UP', S(31) + 0.3, W(31, 'When') - 0.1, 'gold'), pin('X2', 'JUMP', t0, t1, 'gold'), pin('O2', 'HIS MAN IS OPEN', W(31, 'open') - 0.2, t1, 'gold')], maxv=0.35)
    t0, t1 = t1, chcut(10)
    clip('09-pass', t0, t1, 'c9-jump', [(t0, j9['ahead'] - 0.02), (W(32, 'Do'), j9['ahead_c'] + 0.4), (t1, DUR['c9-jump'] - 0.4)],
         [key(t0, C_ACT), key(W(32, 'Do'), C_MID), key(t1, C_MID)],
         passes('c9-jump', 3, 9, t0, t1, GOLD) + [jring(t0, t1)],
         [pin('O1', 'PASS BEFORE HE ARRIVES', S(32), W(32, 'Do') - 0.1, 'gold'), pin('X1', 'SWITCH', W(32, 'Do') - 0.3, t1, 'white'),
          pin('O1', 'NEVER STOP IN FRONT OF HIM', W(32, 'Do'), t1, 'gold')], maxv=1.0)
    item('caption', W(32, 'Do'), t1 + 0.1, text='DO NOT STOP · DO NOT PICK UP THE DRIBBLE')

    # =========================================================================================== CH10 DOUBLE TEAMS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Pivot away · ball high · outlet')
    t1 = nxt(35)
    pv = M['c10-pivot']
    gpv = W(34, 'Pivot')
    clip('10-pivot', t0, t1, 'c10-pivot', [(t0, 0.3), (S(34) + 0.3, pv['trap'] - 0.1), (gpv, pv['catch'] + 0.9 if 'catch' in pv else pv['inbound_c'] + 0.9),
                                           (W(34, 'outlet'), pv['outlet']), (t1, pv['outlet_c'] + 0.8)], hold(C_CATCH, t0, t1),
         passes('c10-pivot', 3, 9, W(34, 'outlet') - 0.2, t1, GOLD) + [trap_area('c10-pivot', pv['trap'] + 0.6, S(34) + 0.2, W(34, 'outlet'), 'X1', 'X4')],
         [pin('X4', 'TRAP', S(34) + 0.3, gpv - 0.1, 'red'), pin('O1', 'NO TURNING · NO JUMPING', W(34, 'Do'), gpv - 0.1, 'gold'),
          pin('O1', 'PIVOT AWAY · BALL HIGH', gpv, W(34, 'outlet') - 0.1, 'gold'), pin('O4', 'OUTLET', W(34, 'outlet'), t1, 'gold')], maxv=0.9)
    t0, t1 = t1, nxt(36)
    rr = M['c10-retreat']
    clip('10-retreat', t0, t1, 'c10-retreat', [(t0, rr['jump']), (W(35, 'stretches'), rr['retreat'] + 0.3), (W(35, 'over'), rr['over'] + 0.05),
                                               (W(35, 'Holding'), rr['over_c'] + 0.2), (t1, rr['over_c'] + 2.0)], hold(C_ACT, t0, t1),
         passes('c10-retreat', 4, 9, W(35, 'over') - 0.2, t1, GOLD) + [trap_area('c10-retreat', rr['trap'] + 0.3, W(35, 'retreat') - 0.1, W(35, 'over'), 'X1', 'X2')],
         [pin('O1', 'RETREAT · STRETCH IT', W(35, 'retreat'), W(35, 'over') - 0.1, 'gold'), pin('O1', 'OVER IT', W(35, 'over'), W(35, 'Holding') - 0.1, 'gold')], maxv=1.0)
    item('caption', W(35, 'Holding'), t1 + 0.1, text='CLOSELY GUARDED: FIVE SECONDS', sub='FIBA Art. 27')
    t0, t1 = t1, chcut(11)
    clip('10-help', t0, t1, 'c10-pivot', [(t0, pv['trap'] + 0.2), (t1, pv['outlet'] + 0.1)], hold(C_BACK, t0, t1),
         [ring('O3', W(36, 'flash') - 0.2, t1, GOLD, 1.0, True), ring('O4', W(36, 'outlet') - 0.2, t1, GOLD, 1.0, True)],
         [pin('O3', 'FLASH TO THE MIDDLE', W(36, 'flash'), t1, 'gold'), pin('O4', 'OUTLET BEHIND THE BALL', W(36, 'outlet'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH11 THE ADVANTAGE
    # V3 (owner 20 Dec 2026 14:32Z): the 3 v 2 is taught as SPACING. The ball attacks the middle and makes a defender stop
    # him, one teammate runs WIDE to the corner, the other stays CLOSE TO THE BASKET: one outside threat, one inside threat,
    # two defenders for three problems. Then the three reads of the back defender (c11-game corner / c11-inside / c11-drive),
    # the game-speed possession (read 1) and its tactical replay. Line 39 and line 41 come from the V3 patch take.
    cut['ch11'] = t0 = chcut(11)
    chapter(11, t0, 'Space the 3 v 2 · read the back defender')
    g = M['c11-game']
    t1 = nxt(39)
    g32 = W(38, 'three')
    clip('11-open', t0, t1, 'c11-game', [(t0, g['jump'] - 1.4), (W(38, 'open'), g['ahead'] - 0.3), (g32, g['ahead'] + 0.1), (t1, g['ahead'] + 0.3)],
         [key(t0, C_ACT), key(g32 - 0.6, C_MID), key(t1, C_MID)], passes('c11-game', 6, 8, t0, t1, GOLD) + [jring(t0, W(38, 'open'))] +
         [band(['O2', 'O3', 'O5'], g32 - 0.1, t1, GOLD, 0.16), band(['X3', 'X5'], g32 - 0.1, t1, WHITE, 0.2)],
         [pin('O2', 'FIND HIM', W(38, 'Find'), g32 - 0.1, 'gold'), pin('O2', '3 v 2', g32, t1, 'gold')], maxv=1.0)
    item('caption', max(S(38), Ee(37) + 0.7), W(38, 'press') - 0.1, text='EVERY JUMP LEAVES SOMEONE OPEN')
    item('caption', W(38, 'press'), t1 + 0.1, text='4 v 3 · OR 3 v 2')
    # --- the spacing: ball attacks, one wide (corner), one close to the basket
    t0 = t1
    t1 = r3(W(39, 'Read') - 0.2)
    wo, wc, wi = W(39, 'One', 0), W(39, 'other'), W(39, 'One', 1)
    clip('11-space', t0, t1, 'c11-game', [(t0, g['ahead'] + 0.3), (wo, 8.4), (wc, 8.95), (wi, g['threes'] + 0.02), (t1, g['threes'] + 0.3)],
         [key(t0, C_MID), key(W(39, 'ball') + 0.6, C_FIN3), key(t1, push(C_FIN3, 0.96), 'linear')],
         [ring('O2', W(39, 'ball') - 0.1, t1, GOLD, 1.0), ring('X3', W(39, 'stop') - 0.2, wo, WHITE, 1.0, True),
          route('O3', 5.7, g['threes'], wo - 0.1, wi, GOLD, True), route('O5', 6.9, g['threes'], wc - 0.1, wi, GOLD, True),
          ring('O3', wo, t1, GOLD, 1.05, True), ring('O5', wc, t1, GOLD, 1.05, True),
          band(['O2', 'O3', 'O5'], W(39, 'Two', 1) - 0.1, t1, GOLD, 0.16), band(['X3', 'X5'], W(39, 'Two', 1) - 0.1, t1, WHITE, 0.2)],
         [pin('O2', 'BALL ATTACKS THE MIDDLE', W(39, 'ball'), W(39, 'stop') - 0.1, 'gold'), pin('X3', 'MUST STOP HIM', W(39, 'stop'), wo - 0.1, 'white'),
          pin('O3', 'WIDE · CORNER', wo, W(39, 'outside') - 0.1, 'gold'), pin('O5', 'CLOSE TO THE BASKET', wc, W(39, 'inside', 0) - 0.1, 'gold'),
          pin('O3', 'OUTSIDE THREAT', W(39, 'outside'), t1, 'gold'), pin('O5', 'INSIDE THREAT', W(39, 'inside', 0), t1, 'gold'),
          pin('O2', 'BALL THREAT', W(39, 'Two', 1), t1, 'gold')], maxv=1.0)
    item('caption', t0 + 0.1, wo - 0.1, text='THE BALL ATTACKS · A DEFENDER MUST STOP HIM')
    item('caption', wo, wi - 0.1, text='ONE WIDE IN THE CORNER · ONE CLOSE TO THE BASKET')
    item('caption', wi - 0.15, W(39, 'Two', 1) - 0.05, text='ONE OUTSIDE THREAT · ONE INSIDE THREAT')
    item('caption', W(39, 'Two', 1), t1 + 0.1, text='TWO DEFENDERS · THREE PROBLEMS')
    # --- read 1: the back defender protects the basket and the inside man -> kick to the corner
    t0 = t1
    t1 = r3(W(39, 'If', 1) - 0.2)
    clip('11-read1', t0, t1, 'c11-game', [(t0, g['threes'] + 0.05), (W(39, 'If', 0), g['read'] - 0.35), (W(39, 'kick'), g['read'] + 0.05), (t1, g['shot_in'] + 0.25)],
         [key(t0, C_FIN3), key(t1, push(C_FIN3, 0.95), 'linear')],
         [ring('X5', W(39, 'back') - 0.1, W(39, 'kick'), WHITE, 1.05, True), ring('O3', W(39, 'kick') - 0.1, t1, GOLD, 1.05, True)] + passes('c11-game', 9.5, 12, t0, t1, GOLD),
         [pin('X5', 'BACK DEFENDER', W(39, 'back'), W(39, 'protects') - 0.1, 'white'), pin('X5', 'PROTECTS THE RIM', W(39, 'protects'), W(39, 'kick') + 0.6, 'white'),
          pin('O3', 'KICK · OPEN CORNER', W(39, 'kick'), t1, 'gold')], maxv=1.12)
    item('caption', t0 + 0.1, t1 + 0.1, text='READ 1 · HE PROTECTS THE RIM → KICK TO THE CORNER')
    # --- read 2: he runs out to the corner -> pass inside
    gi = M['c11-inside']
    t0 = t1
    t1 = r3(W(39, 'And', 2) - 0.2)
    clip('11-read2', t0, t1, 'c11-inside', [(t0, gi['threes'] + 0.1), (W(39, 'pass', 0), gi['read'] + 0.05), (t1, gi['layup_in'] + 0.25)],
         [key(t0, C_FIN3), key(t1, push(C_FIN3, 0.95), 'linear')],
         [ring('X5', t0 + 0.1, W(39, 'pass', 0), WHITE, 1.05, True), ring('O5', W(39, 'pass', 0) - 0.1, t1, GOLD, 1.05, True)] + passes('c11-inside', 9.5, 12, t0, t1, GOLD),
         [pin('X5', 'RUNS OUT TO THE CORNER', W(39, 'runs', 1), W(39, 'pass', 0) + 0.4, 'white'), pin('O5', 'PASS INSIDE · LAYUP', W(39, 'pass', 0), t1, 'gold')], maxv=1.12)
    item('caption', t0 + 0.1, t1 + 0.1, text='READ 2 · HE RUNS OUT → PASS INSIDE')
    # --- read 3: nobody stops the ball -> keep attacking the rim
    gd = M['c11-drive']
    t0 = t1
    t1 = nxt(40)
    clip('11-read3', t0, t1, 'c11-drive', [(t0, gd['read'] - 1.1), (W(39, 'keep'), gd['read'] + 0.2), (t1, gd['layup_in'] + 0.3)],
         [key(t0, C_FIN3), key(t1, push(C_FIN3, 0.95), 'linear')],
         [ring('O2', W(39, 'nobody') - 0.1, t1, GOLD, 1.05, True), band(['X3', 'X5'], W(39, 'nobody') - 0.1, W(39, 'keep'), WHITE, 0.18)],
         [pin('X3', 'STAYS OUT', W(39, 'nobody'), W(39, 'keep') + 0.4, 'white'), pin('O2', 'NOBODY STOPS HIM', W(39, 'nobody') + 0.1, W(39, 'keep') - 0.1, 'gold'),
          pin('O2', 'KEEP ATTACKING · LAYUP', W(39, 'keep'), t1, 'gold')], maxv=1.12)
    item('caption', t0 + 0.1, t1 + 0.1, text='READ 3 · NOBODY STOPS THE BALL → ATTACK THE RIM')
    # game speed: the whole possession inside the 9 s pause after line 40, then the tactical replay under line 41
    gs0 = 1.5
    st = t1
    gend = r3(S(41) - 0.25)
    gfin = g['shot_in'] + 0.3
    spd = (gfin - gs0) / (gend - st)
    assert spd <= 1.12, spd
    g_of = lambda pt: st + (pt - gs0) / spd
    FOLLOW = [(gs0, C_BACK), (g['hesitate'], C_ACT), (g['ahead_c'], C_MID), (g['threes'] - 0.6, C_FIN3)]
    clip('11-live', st, gend, 'c11-game', [(st, gs0), (gend, gfin)], [key(g_of(pt), c) for pt, c in FOLLOW] + [key(gend, C_FIN3)], [], [], maxv=1.12)
    item('badge', st, gend, text='GAME SPEED')
    cut['replay'] = gend
    b = nxt(42)
    gt2 = W(41, 'Three')
    ov = passes('c11-game', 0, 12, gend, b, GOLD)
    pins = [pin('O1', 'V-CUT', gend + 0.1, W(41, 'catch') - 0.1, 'gold'), pin('O1', 'CATCH', W(41, 'catch'), W(41, 'change') - 0.1, 'gold'),
            pin('O1', 'CHANGE OF PACE', W(41, 'change'), W(41, 'second') - 0.1, 'gold'), pin('X2', 'JUMP', W(41, 'second'), W(41, 'Pass') - 0.1, 'gold'),
            pin('O1', 'PASS AHEAD', W(41, 'Pass'), gt2 - 0.1, 'gold'), pin('O2', '3 v 2', gt2, W(41, 'attacks') - 0.1, 'gold'),
            pin('O2', 'BALL ATTACKS', W(41, 'attacks'), W(41, 'back') - 0.1, 'gold'), pin('O3', 'WIDE · CORNER', W(41, 'corner', 0), W(41, 'kick') - 0.1, 'gold'),
            pin('O5', 'NEAR THE RIM', W(41, 'inside'), W(41, 'kick') - 0.1, 'gold'), pin('X5', 'STAYS HOME', W(41, 'back'), W(41, 'kick') + 0.4, 'white'),
            pin('O3', 'KICK TO THE CORNER', W(41, 'kick'), W(41, 'Open') - 0.1, 'gold'), pin('O3', 'OPEN SHOT', W(41, 'Open'), b, 'gold')]
    gm = r3(gt2 - 0.2)
    segs = [(gend, gm, [(gend, 2.3), (W(41, 'catch') + 0.2, g['catch']), (W(41, 'change') + 0.3, g['hesitate']), (W(41, 'second') + 0.3, g['jump'] + 0.3),
                        (W(41, 'Pass') + 0.3, g['ahead'] + 0.1), (gm, g['ahead_c'] + 0.3)], [key(gend, C_BACK), key(W(41, 'change'), C_ACT), key(W(41, 'Pass'), C_ACT), key(gm, C_MID)]),
            (gm, b, [(gm, g['ahead_c'] + 0.4), (W(41, 'attacks'), g['ahead_c'] + 1.2), (W(41, 'back'), g['threes'] + 0.3), (W(41, 'kick'), g['read'] + 0.05),
                     (W(41, 'Open'), g['extra_c'] + 0.2), (b, gfin)],
             [key(gm, C_MID), key(W(41, 'attacks') + 0.4, C_FIN3), key(b, push(C_FIN3, 0.95), 'linear')])]
    for j, (sa, sb, anchors, cams) in enumerate(segs):
        ext = [jring(sa, W(41, 'Pass'))] if j == 0 else [ring('X5', W(41, 'back') - 0.1, W(41, 'kick') + 0.3, WHITE, 1.05, True),
                                                         band(['O2', 'O3', 'O5'], sa + 0.1, W(41, 'back') - 0.1, GOLD, 0.16)]
        clip(f'11-replay{j + 1}', sa, sb, 'c11-game', anchors, cams, ov + ext, pins, maxv=1.12)
    item('badge', gend, b, text='TACTICAL REPLAY')
    t0, t1 = b, chcut(12)
    rc = M['c11-recover']
    clip('11-recover', t0, t1, 'c11-recover', [(t0, rc['catch'] + 1.0), (W(42, 'Breaking'), rc['set'] - 0.6), (t1, DUR['c11-recover'])],
         [key(t0, C_MID), key(t1, C_FIN)], passes('c11-recover', 5, 12, t0, t1, GOLD) + [band(DEF, W(42, 'recovers') - 0.2, t1, WHITE, 0.14)],
         [pin('X5', 'THE DEFENSE RECOVERED', W(42, 'recovers'), W(42, 'set') - 0.1, 'white'), pin('O1', 'SET UP · HALF-COURT OFFENSE', W(42, 'set'), t1, 'gold')], maxv=1.12)
    item('caption', W(42, 'Breaking'), t1 + 0.1, text='BEATING THE PRESS IS NOT FORCING A SHOT')

    # =========================================================================================== CH12 COMMON MISTAKES
    cut['ch12'] = chcut(12)
    chapter(12, cut['ch12'], 'Incorrect → correct')
    MI = [(44, 'Keep', 'm1-pickup', M['m1-pickup']['trap'], 'PICKING UP THE DRIBBLE TOO EARLY', ['O1'],
           'c10-retreat', M['c10-retreat']['retreat'] - 0.3, 'KEEP THE DRIBBLE UNTIL THE PASS', ['O1'], C_ACT),
          (45, 'Retreat', 'm2-sideline', M['m2-sideline']['trap'], 'DRIBBLING TO THE SIDELINE · NO ESCAPE', ['O1'],
           'c7-retreat', M['c7-retreat']['retreat'] - 0.2, 'RETREAT · BACK TO THE MIDDLE', ['O1'], C_ACT),
          (46, 'Eyes', 'c9-ignore', M['c9-ignore']['trap'], 'IGNORING THE APPROACHING DEFENDER', ['O1'],
           'c9-jump', M['c9-jump']['jump'] + 0.1, 'EYES UP · PASS BEFORE HE ARRIVES', ['O1'], C_ACT),
          (47, 'Come', 'm4-angle', M['m4-angle']['steal'], 'POOR RECEIVING ANGLE', ['O1'],
           'c3-vcut', M['c3-vcut']['inbound'] - 0.2, 'COME BACK · OPEN TO THE COURT', ['O1'], C_INB),
          (48, 'Pivot', 'm5-force', M['m5-force']['steal'], 'FORCING A PASS UNDER PRESSURE', ['O1'],
           'c10-pivot', M['c10-pivot']['outlet'] - 0.6, 'PIVOT · PROTECT · FIND THE OUTLET', ['O1'], C_CATCH)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = r3(cut['ch12'] + 2.2) if i == 0 else nxt(k)
        if i == 0:
            clip('12-card', cut['ch12'], a, bad, [(cut['ch12'], 0.0), (a, 0.4)], hold(C_ACT, cut['ch12'], a), maxv=0.3)
        b = nxt(k + 1) if k < 48 else chcut(13)
        gc = r3(W(k, cw) - 0.15)
        # the error happens ~0.5 s before the fix words start (inside the 1.3 s pause after the error line)
        p_end = min(DUR[bad], ev + 0.9)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, cm), key(gc, cm)],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.05 * (b - gc)))], [key(gc, cm), key(b, cm)],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4, stampTop=STAMP_TOP)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4, stampTop=STAMP_TOP)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    cut['ch13'] = t0 = chcut(13)
    chapter(13, t0)
    cut['summary'] = r3(Ee(49) + 0.3)
    t1 = nxt(51)
    clip('13-summary', t0, t1, 'c11-game', [(t0, 1.5), (t1, 13.0)], [key(t0, panel(C_FULL)), key(t1, push(panel(C_FULL), 0.97), 'linear')], maxv=0.85)
    item('summary', cut['summary'], t1 + 0.3, heading='BEAT THE PRESSURE · SEVEN HABITS', items=[
        {'text': 'STAY CALM', 'at': r3(W(50, 'Stay') - 0.1)}, {'text': 'GET OPEN BEFORE THE CATCH', 'at': r3(W(50, 'Get') - 0.1)},
        {'text': 'PROTECT THE BALL', 'at': r3(W(50, 'Protect') - 0.1)}, {'text': 'CHANGE PACE, NOT JUST SPEED', 'at': r3(W(50, 'Change') - 0.1)},
        {'text': 'LOOK AHEAD', 'at': r3(W(50, 'Look') - 0.1)}, {'text': 'SEE THE SECOND DEFENDER COMING', 'at': r3(W(50, 'See') - 0.1)},
        {'text': 'PUNISH THE ADVANTAGE', 'at': r3(W(50, 'Punish') - 0.1)}])
    t0 = t1
    cut['outro'] = r3(W(51, 'E2A') - 0.4)
    t1 = cut['outro']
    clip('13-decide', t0, t1, 'c7-pace', [(t0, p7['hesitate'] - 0.4), (t1, p7['burst'] + 1.6)], [key(t0, C_ACT), key(t1, push(C_ACT, 0.95), 'linear')],
         [ring('O1', t0, t1, GOLD, 1.0, True)], [pin('O1', 'READ IT · DECIDE', W(51, 'Read') - 0.1, t1, 'gold')], maxv=0.9)
    item('caption', S(51), W(51, 'Read') - 0.1, text='PRESSURE NEEDS YOU TO HURRY', tone='white')
    item('caption', W(51, 'Read'), t1 + 0.2, text='READ IT · DECIDE')
    clip('13-end', t1, END, 'c11-game', [(t1, DUR['c11-game'] - 0.01), (END, DUR['c11-game'])], [key(t1, C_OUT), key(END, C_OUT)], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 2.2, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE D1–D5 · MAN-TO-MAN, FULL COURT'})
    item('bug', gy + 0.4, cut['outro'])
    item('progress', gy, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    ep = {'id': 'e2al-019-breaking-man-press', 'title': 'E2A LEARN 019 - Breaking Man-to-Man Full-Court Pressure', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'BACK': C_BACK, 'MID': C_MID, 'FRONT': C_FRONT, 'ACT': C_ACT, 'CATCH': C_CATCH, 'INB': C_INB}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al019.fit.words.json'))
    ap.add_argument('--voice', default='e2al019/voice.wav')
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
