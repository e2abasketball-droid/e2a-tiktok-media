#!/usr/bin/env python3
"""E2A LEARN 046 - Breaking the Run and Jump Press (E2AL-046). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Offense / Breaking the Press: the offence view of E2AL-018. The defenders run the E2AL-018 run-and-jump rules
(learn/lib/runjump.py, unchanged): push to the sideline, the jump, then a jump switch or a double-team trap with the
rotation behind it. Plays: plays.py (21 plays: validate, validate_rj, validate_pb, test-play and the ball audits clean).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al046.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Visual language: thin man-to-man assignment lines (white, gold after a switch),
red trap-warning areas, gold pass dashes and routes, 3 v 2 / 2 v 1 numbers bands. Chapter 9: MISTAKE #N, then THE RIGHT
WAY. Chapter 10: three possessions at game speed (1.0x) back to back, then a tactical replay of each.

  python3 learn/episodes/E2AL-046/_gen-e2al046.py --voice e2al046/mix.final.wav --out /tmp/e2al46/props.json [--meta M.json]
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
PL = {k.replace('e2al46-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the run and jump press', 'Initial offensive spacing', 'Recognizing a run and jump trigger', 'Passing before the trap',
            'Attacking defensive assignment changes', 'Escaping completed traps', 'Maintaining offensive composure', 'Exploiting numerical advantages',
            'Common mistakes', 'Complete game situations']
CH_LINE = [1, 6, 10, 14, 18, 25, 29, 35, 39, 47]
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
# side camera (fc_cam yaw 90): the inbound end (y=28) is screen-left, the attacked basket (y=0) screen-right (E2AL-018/026).
def panel(c, frac=0.31, k=1.1):
    """same shot with room for the point panel on the right (court slid to the left of the frame)"""
    d = c['dist'] * k
    w = 2 * d * math.tan(math.radians(c['fov'] / 2)) * 16 / 9
    tg = list(c['target'])
    tg[1] = r3(tg[1] - 0.5 * frac * w)
    return {**c, 'dist': r3(d), 'target': tg}


C_FULL = fc_cam((-7.6, 7.6, -0.3, 29.0))
C_BACK = fc_cam((-7.6, 7.6, 12.6, 29.2))                         # the backcourt: inbound, push, jump
C_MID = fc_cam((-7.6, 7.6, 5.0, 26.0))
C_FRONT = fc_cam((-7.6, 7.6, -0.3, 19.0))
C_FIN = fc_cam((-6.8, 6.8, -0.3, 13.0), pitch=50)                # the finish at the attacked basket
C_ACT = fc_cam((-2.0, 7.6, 11.0, 26.6), pitch=50)                # right side of the backcourt (run and jump side)
C_WIDE = fc_cam((-5.6, 7.6, 10.0, 26.6), pitch=50)               # both sides of the backcourt (reversal, flashes)
C_TRAPZ = fc_cam((2.8, 7.6, 15.8, 21.6), pitch=46, safe=(0.05, 0.05, 0.14, 0.15))   # the trap, close
C_TRAPW = fc_cam((-5.6, 7.6, 15.6, 24.4), pitch=46)            # V2 SYS-9: the trap AND the far-side outlet O3 (06-pivot)
C_FULL_P, C_BACK_P, C_ACT_P, C_MID_P = panel(C_FULL), panel(C_BACK), panel(C_ACT), panel(C_MID)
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
lane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': (E(*b) if isinstance(b, tuple) else b), 'color': color, 'w': 2.6, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=30: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi). Interceptions keep the red tone of a mistake clip."""
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball']
            if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def links(fr, to, pairs=None, color=WHITE):
    """defensive assignment indicator: thin line defender -> his man (E2AL-018)"""
    pairs = pairs or [(f'X{i}', f'O{i}') for i in range(1, 6)]
    return [{'type': 'passLane', 'src': x, 'dst': o, 'color': color, 'w': 0.7, 'from': fr, 'to': to} for x, o in pairs]


SWITCHED = [('X1', 'O2'), ('X2', 'O1'), ('X3', 'O3'), ('X4', 'O4'), ('X5', 'O5')]


def warn(x, y, fr, to, r=1.25):
    """trap-warning highlight: red area where the trap closes"""
    return space(x, y, fr, to, r, color=RED)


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

    END = r3(Ee(53) + 3.6)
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

    # standard play times (identical in every core play: catch 1.71, push 2.15, jump 3.33, stop 4.61, trap 4.66 / switch 3.69)
    ms, mt, me = M['switch'], M['trap'], M['early']
    TJ, TS = mt['jump'], mt['stop']
    TRAPXY = (5.6, 18.6)                     # where the trap closes (coach frame)

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, g0 = 0.0, S(0)
    t1 = cut['ch1']
    gp, gb = W(0, 'Pressure'), W(0, 'Beat')
    clip('00-intro', t0, g0 - 0.2, 'trap', [(t0, 0.6), (g0 - 0.2, 1.4)], [key(0, C_INTRO), key(g0 - 0.2, C_MID)], [], [], maxv=0.4)
    clip('00-press', g0 - 0.2, gb - 0.15, 'trap', [(g0 - 0.2, 1.4), (gp, mt['push']), (W(0, 'Sudden'), TJ + 0.2), (W(0, 'New'), TS + 0.3), (gb - 0.15, TS + 0.9)],
         [key(g0 - 0.2, C_MID), key(W(0, 'Sudden') - 0.4, C_ACT), key(gb - 0.15, push(C_ACT, 0.95), 'linear')],
         [ring('X2', W(0, 'Sudden') - 0.3, gb, RED, 1.05, True), ring('X1', W(0, 'Sudden'), gb, RED, 1.05), warn(*TRAPXY, W(0, 'Sudden'), gb)],
         [pin('X2', 'THE JUMP', W(0, 'Sudden') - 0.2, W(0, 'New') - 0.1, 'red'), pin('O1', 'DOUBLE TEAM', W(0, 'New'), gb - 0.15, 'red')], maxv=1.0)
    clip('00-beat', gb - 0.15, t1, 'early', [(gb - 0.15, me['jump'] + 0.4), (W(0, 'passes.'), me['beat']), (t1, me['beat_c'] + 0.8)],
         [key(gb - 0.15, C_ACT), key(t1, C_MID)], passes('early', 3, 9, gb, t1, GOLD) + [ring('O2', W(0, 'eyes'), t1, GOLD, 1.05, True)],
         [pin('O1', 'EYES UP', W(0, 'eyes'), W(0, 'passes.') - 0.1, 'gold'), pin('O2', 'FREE', W(0, 'passes.'), t1, 'gold')], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  OFFENSE  ·  BREAKING THE PRESS', title=['BREAKING THE', 'RUN AND JUMP'],
         sub='Beat it with your eyes and your passes.', code='E2AL-046')
    item('caption', gb, t1 + 0.2, text='BEAT IT TOGETHER')

    # =========================================================================================== CH1 UNDERSTANDING
    t0 = cut['ch1']
    chapter(1, t0, 'Man-to-man that changes')
    t1 = nxt(3)
    clip('01-card', t0, t1, 'advance', [(t0, 0.0), (S(2), 0.5), (t1, 4.6)], drift(C_FULL, t0, t1, 0.96, 3), links(S(2) + 0.6, t1), [], maxv=0.6)
    item('caption', W(2, 'Now'), t1 + 0.1, text='THE RUN AND JUMP PRESS · NOW WE ATTACK IT')   # V2 C-046-1 (SYS-11): no episode number
    t0, t1 = t1, nxt(4)
    clip('01-start', t0, t1, 'trap', [(t0, 1.0), (W(3, 'One'), mt['push']), (W(3, 'Then'), TJ - 0.6), (W(3, 'jumps'), TJ + 0.35), (t1, TJ + 0.9)],
         [key(t0, C_MID), key(W(3, 'One') - 0.2, C_ACT), key(t1, C_ACT)],
         links(t0, W(3, 'leaves') + 0.2) + [route('O1', mt['push'], TS, W(3, 'pushes'), t1, WHITE, True), ring('X2', W(3, 'second'), t1, GOLD, 1.05, True)],
         [pin('X1', 'MAN-TO-MAN · FULL COURT', S(3) + 0.2, W(3, 'One') - 0.1, 'white'), pin('X1', 'PUSHES TO THE SIDELINE', W(3, 'pushes'), W(3, 'Then') - 0.1, 'gold'),
          pin('X2', 'LEAVES HIS MAN · JUMPS', W(3, 'leaves'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(5)
    gsw = W(4, 'switch:')
    clip('01-trap', t0, gsw - 0.15, 'trap', [(t0, TJ + 0.4), (W(4, 'trap:'), TS - 0.1), (gsw - 0.15, mt['trapset'] + 0.4)], [key(t0, C_ACT), key(gsw - 0.15, C_TRAPZ)],
         [ring('X1', W(4, 'trap:'), gsw, RED, 1.05), ring('X2', W(4, 'trap:'), gsw, RED, 1.05), warn(*TRAPXY, W(4, 'trap:'), gsw)],
         [pin('O1', 'TRAP · TWO ON THE BALL', W(4, 'two', 1), gsw - 0.15, 'red')], maxv=1.0)
    clip('01-switch', gsw - 0.15, t1, 'switch', [(gsw - 0.15, TJ + 0.1), (W(4, 'runs'), ms['switch'] + 0.3), (t1, TS + 0.4)], [key(gsw - 0.15, C_ACT), key(t1, C_ACT)],
         [route('X1', ms['switch'] - 0.2, TS + 0.4, W(4, 'runs'), t1, GOLD), ring('O2', W(4, 'left.'), t1, GOLD, 1.05, True)] + links(W(4, 'left.'), t1, SWITCHED[:2], GOLD),
         [pin('X1', 'SWITCH · RUNS TO 2', W(4, 'runs'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(2)
    gr = W(5, 'So')
    clip('01-compare', t0, gr - 0.15, 'switch', [(t0, 1.7), (gr - 0.15, 2.6)], drift(C_ACT_P, t0, gr - 0.15, 0.97, 2), links(t0, gr), [], maxv=0.3)
    item('point', S(5) - 0.1, gr, heading='Zone press vs run and jump', items=[
        {'text': 'Zone press: a visible structure', 'at': r3(W(5, 'zone') - 0.05)}, {'text': 'Its lines show before the inbound', 'at': r3(W(5, 'lines') - 0.1)},
        {'text': 'Run and jump: man-to-man first', 'at': r3(W(5, 'run') - 0.05)}, {'text': 'The plan stays hidden until the jump', 'at': r3(W(5, 'hides') - 0.1)}])
    clip('01-recog', gr - 0.15, t1, 'switch', [(gr - 0.15, TJ - 0.3), (W(5, 'left,'), TJ + 0.3), (W(5, 'free'), TJ + 0.7), (t1, ms['switch'] + 0.5)],
         [key(gr - 0.15, C_ACT), key(t1, push(C_ACT, 0.95), 'linear')],
         [ring('X2', W(5, 'who'), t1, RED, 1.05), ring('O2', W(5, 'free'), t1, GOLD, 1.1, True)],
         [pin('X2', 'WHO LEFT?', W(5, 'who'), t1, 'red'), pin('O2', 'WHO IS FREE?', W(5, 'free'), t1, 'gold')], maxv=1.0)
    item('caption', gr, t1 + 0.2, text='THE KEY SKILL: RECOGNITION')

    # =========================================================================================== CH2 SPACING
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Width · depth · safety')
    mp = M['spacing']
    t1 = nxt(8)
    clip('02-width', t0, t1, 'spacing', [(t0, 0.6), (S(7), mp['inbound_c']), (t1, mp['options'] + 0.6)], [key(t0, C_FULL), key(S(7), C_MID), key(t1, C_MID)],
         [ftext('SIDELINE', 7.0, 21.0, W(7, 'sideline'), W(7, 'Then'), 0.5, GOLD), ftext('SIDELINE', -7.0, 21.0, W(7, 'sideline', 1), W(7, 'Then'), 0.5, GOLD),
          ring('O2', W(7, 'ahead'), t1, GOLD, 1.0), ring('O5', W(7, 'deep,'), t1, GOLD, 1.0), ring('O4', W(7, 'behind'), t1, GOLD, 1.0), ring('O3', S(7), t1, WHITE, 0.95)],
         [pin('O3', 'WIDE', W(7, 'Width'), t1, 'white'), pin('O2', 'AHEAD OF THE BALL', W(7, 'ahead'), t1, 'gold'), pin('O5', 'DEEP', W(7, 'deep,'), t1, 'gold'),
          pin('O4', 'SAFETY · BEHIND', W(7, 'behind'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(9)
    clip('02-options', t0, t1, 'spacing', [(t0, mp['options'] + 0.6), (t1, mp['options'] + 2.2)], drift(C_MID, t0, t1, 0.96, 2),
         [lane('O1', 'O4', W(8, 'back,'), t1, GOLD), lane('O1', 'O2', W(8, 'up'), t1, GOLD), lane('O1', (0.8, 19.4), W(8, 'middle,'), t1, GOLD),
          space(0.8, 19.4, W(8, 'middle,'), t1, 1.0), lane('O1', 'O5', W(8, 'deep.'), t1, GOLD)],
         [pin('O1', 'OPTIONS IN EVERY DIRECTION', S(8) + 0.4, t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(3)
    mc = M['cluster']
    gs = W(9, 'Spread')
    clip('02-cluster', t0, gs - 0.15, 'cluster', [(t0, 1.2), (W(9, 'one'), mc['push'] + 0.2), (W(9, 'jump'), mc['jump'] + 0.2), (gs - 0.15, mc['trapset'] + 0.6)],
         [key(t0, C_ACT), key(gs - 0.15, push(C_ACT, 0.94), 'linear')],
         [band(['O1', 'O2', 'O3', 'O4'], S(9) + 0.3, gs, RED, 0.18), ring('X2', W(9, 'one'), gs, RED, 1.05), warn(5.6, 22.0, W(9, 'trap'), gs)],
         [pin('X2', 'ONE DEFENDER · TWO ATTACKERS', W(9, 'one'), W(9, 'trap') - 0.1, 'red'), pin('O1', 'EASY TRAP', W(9, 'trap'), gs - 0.15, 'red')], maxv=1.0)
    item('verdict', S(9) - 0.1, gs - 0.15, kind='mistake', label='CLUSTERED', hold=1.4)
    clip('02-spread', gs - 0.15, t1, 'early', [(gs - 0.15, me['jump'] - 0.3), (W(9, 'open.'), me['beat'] - 0.4), (t1, me['beat'] + 0.2)], [key(gs - 0.15, C_ACT), key(t1, C_ACT)],
         [ring('O2', W(9, 'open.') - 0.3, t1, GOLD, 1.1, True), ring('X2', W(9, 'every'), t1, WHITE, 1.0)],
         [pin('O2', 'SOMEONE IS OPEN', W(9, 'open.') - 0.2, t1, 'gold')], maxv=1.0)
    item('verdict', gs, t1, kind='correct', label='SPREAD OUT', hold=1.4)

    # =========================================================================================== CH3 TRIGGERS
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'The signal before the jump')
    mu = M['turn']
    t1 = nxt(12)
    clip('03-signal', t0, t1, 'switch', [(t0, 1.0), (S(11), mt['push'] - 0.3), (t1, mt['push'] + 0.6)], drift(C_ACT, t0, t1, 0.95, 3), links(S(11), t1), [], maxv=0.6)
    item('caption', S(11), t1 + 0.1, text='THE DRIBBLER GIVES THE SIGNAL')
    t0 = t1
    g2, g3, g4 = W(12, 'The', 1), W(12, 'A'), W(12, 'Teammates')
    t1 = r3(g2 - 0.15)
    clip('03-t1', t0, t1, 'switch', [(t0, mt['push']), (t1, TJ)], [key(t0, C_ACT), key(t1, C_ACT)],
         [route('O1', mt['push'], TS, t0, t1, RED, True), ring('O1', t0 + 0.2, t1, RED, 1.05)], [pin('O1', 'UNCONTROLLED · UP THE SIDELINE', t0 + 0.2, t1, 'red')], maxv=1.0)
    item('caption', t0 + 0.1, t1, text='TRIGGER 1 · UNCONTROLLED DRIBBLE', tone='red')
    t0, t1 = t1, r3(g3 - 0.15)
    clip('03-t2', t0, t1, 'turn', [(t0, mu['cross'] - 0.6), (t1, mu['jump'] + 0.5)], [key(t0, C_ACT), key(t1, C_ACT)],
         [ring('O1', t0 + 0.2, t1, RED, 1.05)], [pin('O1', 'BACK TO THE COURT', t0 + 0.4, t1, 'red')], maxv=1.0)
    item('caption', t0 + 0.1, t1, text='TRIGGER 2 · BACK TURNED', tone='red')
    t0, t1 = t1, r3(g4 - 0.15)
    clip('03-t3', t0, t1, 'switch', [(t0, TJ - 0.5), (t1, TJ + 0.8)], [key(t0, C_ACT), key(t1, C_ACT)],
         [ring('X2', t0 + 0.1, t1, RED, 1.05, True), route('X2', TJ - 0.5, TJ + 0.9, t0, t1, RED)], [pin('X2', 'SPRINTS TO THE BALL', t0 + 0.3, t1, 'red')], maxv=1.0)
    item('caption', t0 + 0.1, t1, text='TRIGGER 3 · HELP SPRINTS', tone='red')
    t0, t1 = t1, nxt(13)
    clip('03-t4', t0, t1, 'cluster', [(t0, mc['push']), (t1, mc['trap'])], [key(t0, C_ACT), key(t1, C_ACT)],
         [band(['O1', 'O2', 'O3', 'O4'], t0 + 0.3, t1, RED, 0.18)], [pin('O3', 'COLLAPSING', t0 + 0.4, t1, 'red')], maxv=1.0)
    item('caption', t0 + 0.1, t1, text='TRIGGER 4 · THE SPACING DISAPPEARS', tone='red')
    t0, t1 = t1, chcut(4)
    gw = W(13, 'Watch')
    clip('03-watch', t0, t1, 'early', [(t0, me['push'] - 0.2), (gw, me['jump'] - 0.4), (t1, me['jump'] + 0.6)], [key(t0, C_ACT), key(t1, push(C_ACT, 0.95), 'linear')],
         links(t0, gw + 0.6) + [ring('X2', gw, t1, GOLD, 1.1, True)], [pin('X2', 'THE DEFENDER WHO LEAVES HIS MAN', W(13, 'leaves'), t1, 'gold')], maxv=1.0)
    item('caption', W(13, 'Do'), gw - 0.1, text='DO NOT MEMORIZE A LIST')

    # =========================================================================================== CH4 PASS BEFORE THE TRAP
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'The moment of the jump')
    t1 = nxt(16)
    clip('04-moment', t0, t1, 'early', [(t0, me['push']), (S(15), me['jump'] - 0.2), (W(15, 'One'), me['jump'] + 0.4), (t1, me['jump'] + 0.9)],
         [key(t0, C_ACT), key(t1, push(C_ACT, 0.94), 'linear')],
         [ring('X2', W(15, 'One'), t1, RED, 1.05), ring('O2', W(15, 'left'), t1, GOLD, 1.1, True), warn(5.6, 20.4, W(15, 'trap'), t1, 1.0)],
         [pin('X2', 'HAS LEFT HIS MAN', W(15, 'One'), t1, 'red'), pin('O2', 'FREE', W(15, 'left') + 0.3, t1, 'gold'), pin('X1', 'TRAP NOT CLOSED YET', W(15, 'trap'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, nxt(17)
    gpn = W(16, 'Pass')
    clip('04-pass', t0, t1, 'early', [(t0, me['jump'] + 0.6), (gpn, me['beat']), (t1, me['beat_c'] + 0.7)], [key(t0, C_ACT), key(t1, C_MID)],
         passes('early', 3, 9, gpn - 0.4, t1, GOLD) + [ring('O1', S(16), gpn, GOLD, 1.0), lane('O1', 'O2', W(16, 'free.'), gpn + 0.3, GOLD), ring('X2', W(16, 'second'), t1, WHITE, 1.0)],
         [pin('O1', 'HEAD UP', S(16) + 0.1, W(16, 'When') - 0.1, 'gold'), pin('O2', 'HIS MAN IS FREE', W(16, 'free.') - 0.3, gpn - 0.1, 'gold'),
          pin('O1', 'PASS NOW', gpn, t1, 'gold'), pin('X2', 'TOO LATE', W(16, 'arrives.'), t1, 'white')], maxv=1.0)
    t0, t1 = t1, chcut(5)
    clip('04-adjust', t0, t1, 'early', [(t0, me['jump'] - 0.3), (W(17, 'Everyone'), me['beat'] - 0.2), (t1, me['beat_c'] + 0.2)], [key(t0, C_WIDE), key(t1, C_WIDE)],
         passes('early', 3, 9, t0, t1, GOLD) + [ring('O2', W(17, 'free'), t1, GOLD, 1.05), route('O3', me['jump'] - 0.4, me['beat'], W(17, 'Everyone'), t1, GOLD, True)],
         [pin('O2', 'SHOWS HIS HANDS', W(17, 'free'), t1, 'gold'), pin('O3', 'NEW PASSING LANE', W(17, 'new'), t1, 'gold')], maxv=1.0)
    item('caption', S(17), W(17, 'free') - 0.1, text='ADJUST BEFORE THE TRAP IS COMPLETE')

    # =========================================================================================== CH5 ASSIGNMENT CHANGES
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Attack while they change')
    md, mb_, mm, mr = M['sw-diag'], M['sw-back'], M['sw-mid'], M['sw-rev']
    t1 = nxt(20)
    clip('05-switch', t0, t1, 'switch', [(t0, TJ - 0.6), (S(19), TJ), (W(19, 'runs'), ms['switch'] + 0.1), (W(19, 'While'), ms['switch'] + 0.5), (t1, TS + 0.2)],
         [key(t0, C_ACT), key(t1, C_ACT)],
         links(t0, W(19, 'runs'), color=WHITE) + links(W(19, 'runs'), t1, SWITCHED[:2], GOLD) +
         [route('X1', ms['switch'] - 0.2, TS + 0.4, W(19, 'runs'), t1, GOLD), ring('O2', W(19, 'someone'), t1, GOLD, 1.1, True)],
         [pin('X1', 'RUNS TO A NEW MAN', W(19, 'runs'), W(19, 'someone') - 0.1, 'gold'), pin('O2', 'OPEN WHILE HE RUNS', W(19, 'someone'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(21)
    clip('05-diag', t0, t1, 'sw-diag', [(t0, md['diag'] - 0.5), (W(20, 'forward,'), md['diag'] + 0.4), (t1, md['diag_c'] + 0.6)], [key(t0, C_WIDE), key(t1, C_MID)],
         passes('sw-diag', 4, 9, t0, t1, GOLD) + [ring('X1', S(20), t1, WHITE, 1.0), ring('O3', W(20, 'diagonal'), t1, GOLD, 1.05, True)],
         [pin('X1', 'RUNNING', S(20) + 0.1, t1, 'white'), pin('O3', 'DIAGONAL · FORWARD', W(20, 'diagonal'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(22)
    clip('05-back', t0, t1, 'sw-back', [(t0, mb_['backdoor'] - 0.3), (W(21, 'cut'), mb_['backdoor'] + 0.3), (t1, mb_['bd_c'] + 0.4)], [key(t0, C_ACT), key(t1, C_MID)],
         passes('sw-back', 5, 6.5, t0, t1, GOLD) + [route('O2', mb_['backdoor'], mb_['bd_c'], W(21, 'cut'), t1, GOLD, True), ring('X1', S(21), t1, RED, 1.0)],
         [pin('X1', 'OVERPLAYS', S(21) + 0.2, W(21, 'cut') - 0.1, 'red'), pin('O2', 'BACKDOOR', W(21, 'cut'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(23)
    clip('05-mid', t0, t1, 'sw-mid', [(t0, mm['middle'] - 0.7), (W(22, 'receive'), mm['middle_c']), (W(22, 'turn'), mm['turn']), (t1, mm['attack'] + 0.3)],
         [key(t0, C_ACT), key(t1, C_ACT)],
         passes('sw-mid', 4, 6, t0, t1, GOLD) + [route('O5', mm['middle'] - 0.9, mm['middle_c'], S(22), t1, GOLD, True), space(1.3, 17.6, S(22), W(22, 'turn'), 0.9)],
         [pin('O5', 'FLASH TO THE MIDDLE', S(22) + 0.1, W(22, 'turn') - 0.1, 'gold'), pin('O5', 'TURN · FACE FORWARD', W(22, 'turn'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(24)
    clip('05-rev', t0, t1, 'sw-rev', [(t0, mr['back'] - 0.5), (W(23, 'reverse'), mr['reverse']), (t1, mr['reverse_c'] + 0.4)], [key(t0, C_WIDE), key(t1, C_WIDE)],
         passes('sw-rev', 6, 9, t0, t1, GOLD) + [ring('O4', W(23, 'outlet,'), t1, GOLD, 1.05)],
         [pin('O4', 'OUTLET · BEHIND THE BALL', W(23, 'outlet,'), W(23, 'reverse') - 0.1, 'gold'), pin('O3', 'REVERSE', W(23, 'reverse'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(6)
    clip('05-behind', t0, t1, 'sw-diag', [(t0, md['diag_c'] - 0.2), (t1, md['diag_c'] + 1.6)], [key(t0, C_MID), key(t1, push(C_MID, 0.96), 'linear')],
         [ring('X1', W(24, 'defender'), t1, WHITE, 1.0), ring('X2', W(24, 'defender'), t1, WHITE, 1.0), ring('O3', S(24), t1, GOLD, 1.05)],
         [pin('X2', 'BEHIND THE BALL', W(24, 'behind'), t1, 'white')], maxv=1.0)
    item('caption', S(24), t1 + 0.1, text='EVERY FORWARD PASS BEATS A DEFENDER')

    # =========================================================================================== CH6 ESCAPING TRAPS
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Stop · pivot · ball high')
    mk_, mx_ = M['esc-back'], M['esc-mid']
    t1 = nxt(27)
    clip('06-pivot', t0, t1, 'esc-back', [(t0, mk_['stop'] - 1.2), (W(26, 'stop.'), mk_['stop']), (W(26, 'Pivot'), mk_['pivot']), (W(26, 'high'), mk_['back'] - 0.25),
                                          (t1, mk_['back_c'] + 0.2)],
         [key(t0, C_ACT), key(W(26, 'stop.') - 0.2, C_TRAPW), key(W(26, 'high'), push(C_TRAPW, 0.97), 'linear'), key(t1, C_ACT)],
         [warn(*TRAPXY, S(26), W(26, 'away')), ring('X1', S(26), W(26, 'away'), RED, 1.0), ring('X2', S(26), W(26, 'away'), RED, 1.0), ring('O1', W(26, 'Pivot'), t1, GOLD, 1.0)],
         [pin('O1', 'STOP · NO DRIBBLE', W(26, 'stop.'), W(26, 'Pivot') - 0.1, 'gold'), pin('O1', 'PIVOT FOOT DOWN', W(26, 'Pivot'), W(26, 'high') - 0.1, 'gold'),
          pin('O1', 'BALL HIGH · AWAY FROM THE HANDS', W(26, 'high'), t1, 'gold')], maxv=1.0)
    item('caption', W(26, 'Pivot'), t1 + 0.1, text='LEGAL PIVOT · NO TRAVEL')
    t0, t1 = t1, nxt(28)
    o = [W(27, 'One', k) for k in range(4)]
    clip('06-help', t0, t1, 'esc-mid', [(t0, mx_['pivot'] - 0.2), (t1, mx_['middle'] - 0.05)], drift(C_WIDE, t0, t1, 0.96, 2),
         [warn(*TRAPXY, t0, t1), ring('O4', o[0], t1, GOLD, 1.0), ring('O3', o[1], t1, GOLD, 1.0), ring('O2', o[2], t1, GOLD, 1.0), ring('O5', o[3], t1, GOLD, 1.0),
          lane('O1', 'O4', o[0], t1, GOLD), lane('O1', 'O3', o[1], t1, GOLD), lane('O1', 'O2', o[2], t1, GOLD)],
         [pin('O4', 'SHORT OUTLET', o[0], t1, 'gold'), pin('O3', 'MIDDLE', o[1], t1, 'gold'), pin('O2', 'UP THE LINE', o[2], t1, 'gold'), pin('O5', 'DEEP', o[3], t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(7)
    clip('06-read', t0, t1, 'esc-back', [(t0, mk_['pivot'] - 0.2), (W(28, 'Pass'), mk_['back'] - 0.2), (t1, mk_['back_c'] + 0.5)], [key(t0, C_ACT), key(t1, C_WIDE)],
         passes('esc-back', 5, 6, t0, t1, GOLD) + [warn(*TRAPXY, t0, W(28, 'Pass')), ring('O4', W(28, 'open,'), t1, GOLD, 1.05, True)],
         [pin('O1', 'READ THE DEFENDERS', S(28) + 0.1, W(28, 'Pass') - 0.1, 'gold'), pin('O4', 'THE OPEN SIDE', W(28, 'open,'), t1, 'gold')], maxv=1.0)
    item('caption', W(28, 'not'), t1 + 0.1, text='NOT THE PASS YOU PLANNED')

    # =========================================================================================== CH7 COMPOSURE
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Calm · but aggressive')
    ma, mre = M['advance'], M['retreat']
    t1 = nxt(31)
    clip('07-pace', t0, t1, 'advance', [(t0, 1.0), (t1, ma['push'] + 0.6)], drift(C_BACK, t0, t1, 0.95, 3), [], [], maxv=0.8)
    item('caption', S(30), t1 + 0.1, text='CONTROL THE PACE · STAY AGGRESSIVE')
    t0, t1 = t1, nxt(32)
    clip('07-advance', t0, t1, 'advance', [(t0, ma['push'] + 0.4), (W(31, 'advance'), ma['push'] + 1.6), (t1, ma['half'] + 0.6)], [key(t0, C_BACK), key(t1, C_MID)],
         links(t0, W(31, 'advance')) + [route('O1', ma['push'] + 0.4, ma['half'] + 0.6, W(31, 'advance'), t1, GOLD, True), space(4.2, 12.6, W(31, 'Take'), t1, 1.2)],
         [pin('O1', 'NOBODY COMMITS', S(31) + 0.3, W(31, 'advance') - 0.1, 'white'), pin('O1', 'ADVANCE · TAKE THE SPACE', W(31, 'advance'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(33)
    clip('07-early', t0, t1, 'early', [(t0, me['jump'] - 0.1), (W(32, 'pass'), me['beat']), (t1, me['beat_c'] + 0.2)], [key(t0, C_ACT), key(t1, C_ACT)],
         passes('early', 3, 9, t0, t1, GOLD) + [ring('X2', S(32), t1, RED, 1.05, True)],
         [pin('X2', 'THE JUMPER IS COMING', S(32) + 0.1, W(32, 'pass') - 0.1, 'red'), pin('O1', 'PASS EARLY', W(32, 'pass'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(34)
    clip('07-retreat', t0, t1, 'retreat', [(t0, TS - 0.4), (W(33, 'retreat'), mre['retreat']), (t1, mre['newlane'] - 0.1)], [key(t0, C_ACT), key(t1, C_WIDE)],
         [route('O1', mre['retreat'], mre['newlane'] - 0.2, W(33, 'retreat'), t1, GOLD, True), lane('O1', 'O3', W(33, 'new'), t1, GOLD), ring('X1', S(33), W(33, 'retreat'), RED, 1.0)],
         [pin('O1', 'ANGLE CLOSED', S(33) + 0.2, W(33, 'retreat') - 0.1, 'red'), pin('O1', 'RETREAT DRIBBLE', W(33, 'retreat'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(8)
    clip('07-flash', t0, t1, 'retreat', [(t0, mre['flash'] - 0.1), (W(34, 'flash'), mre['flash'] + 0.7), (t1, mre['newlane_c'] + 0.6)], [key(t0, C_WIDE), key(t1, C_WIDE)],
         passes('retreat', 6, 7, t0, t1, GOLD) + [route('O3', mre['flash'], mre['newlane_c'], W(34, 'flash') - 0.2, t1, GOLD, True), space(2.0, 21.0, W(34, 'open'), t1, 1.0)],
         [pin('O3', 'FLASH INTO THE OPEN SPACE', W(34, 'flash'), t1, 'gold')], maxv=1.0)

    # =========================================================================================== CH8 NUMBERS
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Count · fill · finish')
    mo_ = M['organize']
    t1 = nxt(37)
    clip('08-behind', t0, t1, 'esc-mid', [(t0, mx_['middle'] - 0.6), (S(36), mx_['middle']), (W(36, 'Ahead'), mx_['middle_c'] + 0.3), (t1, mx_['attack'] + 0.6)],
         [key(t0, C_ACT), key(W(36, 'Ahead'), C_MID), key(t1, C_MID)],
         passes('esc-mid', 5, 6, t0, t1, GOLD) + [band(['X1', 'X2'], W(36, 'two'), t1, WHITE, 0.2), band(['O3', 'O2', 'O5'], W(36, 'Ahead'), t1, GOLD, 0.16)],
         [pin('X1', 'TWO DEFENDERS BEHIND THE BALL', W(36, 'two'), W(36, 'Ahead') - 0.1, 'white'), pin('O3', 'THE NUMBERS', W(36, 'numbers.') - 0.3, t1, 'gold', 34)], maxv=1.0)
    t0, t1 = t1, nxt(38)
    g21 = W(37, 'Two', 1)
    clip('08-attack', t0, t1, 'esc-mid', [(t0, mx_['attack'] + 0.6), (W(37, 'Fill'), mx_['three_two'] - 0.3), (W(37, 'Make'), mx_['commit'] - 0.6), (W(37, 'pass.'), mx_['commit']),
                                          (g21, mx_['two_on_one']), (W(37, 'Layup.'), mx_['layup']), (t1, mx_['layup_in'] + 0.4)],
         [key(t0, C_MID), key(W(37, 'Fill'), C_FRONT), key(W(37, 'Make'), C_FIN), key(t1, C_FIN)],
         passes('esc-mid', 10, 13, t0, t1, GOLD) + [band(['O3', 'O2', 'O5'], t0, W(37, 'Make'), GOLD, 0.16), band(['X3', 'X5'], t0, W(37, 'Make'), WHITE, 0.2),
                                                    route('O2', mx_['middle'] + 0.2, mx_['commit'], W(37, 'Fill'), W(37, 'Make'), GOLD, True),
                                                    route('O5', mx_['middle'] + 0.2, mx_['commit'], W(37, 'Fill'), W(37, 'Make'), GOLD, True),
                                                    ring('X3', W(37, 'commit,'), g21, WHITE, 1.05)],
         [pin('O3', '3 v 2', S(37), W(37, 'Make') - 0.1, 'gold', 34), pin('X3', 'COMMITS', W(37, 'commit,'), g21 - 0.1, 'white'),
          pin('O2', '2 v 1', g21, W(37, 'Layup.') - 0.1, 'gold', 34), pin('O5', 'LAYUP', W(37, 'Layup.'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, chcut(9)
    clip('08-organize', t0, t1, 'organize', [(t0, mo_['beat_c']), (W(38, 'Pull'), mo_['pullout'] + 0.6), (t1, mo_['settle'] + 1.4)], [key(t0, C_MID), key(t1, C_FRONT)],
         [route('O2', mo_['pullout'], mo_['settle'], W(38, 'Pull'), t1, GOLD, True)] + [ring(x, W(38, 'set'), t1, GOLD, 0.95) for x in OFF],
         [pin('O2', 'NO ADVANTAGE', S(38) + 0.1, W(38, 'Pull') - 0.1, 'white'), pin('O2', 'PULL IT OUT', W(38, 'Pull'), W(38, 'set') - 0.1, 'gold'),
          pin('O4', 'HALF-COURT OFFENSE', W(38, 'set'), t1, 'gold')], maxv=1.0)
    item('caption', W(38, 'Do'), W(38, 'Pull') - 0.1, text='DO NOT RUSH')

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → the right way')
    #  line, fix word, bad play, bad event, bad caption, red rings, good play, good start, fix caption, gold rings, bad cam, good cam
    MI = [(40, 'Pass', 'm-dribble', M['m-dribble']['trapset'] + 0.5, 'DRIBBLE · DRIBBLE · TRAPPED', ['O1'],
           'early', me['jump'] - 0.2, 'PASS FIRST', ['O2'], C_ACT, C_ACT),
          (41, 'Keep', 'm-ignore', M['m-ignore']['trapset'] + 0.5, 'HEAD DOWN · INTO THE TRAP', ['O1', 'X2'],
           'early', me['push'] + 0.3, 'EYES UP · SEE THE JUMP', ['O1'], C_ACT, C_ACT),
          (42, 'Move', 'm-static', M['m-static']['trapset'] + 1.0, 'NOBODY MOVES · NO OUTLET', ['O2', 'O3', 'O4'],
           'esc-mid', mx_['pivot'] - 0.3, 'MOVE TO SPACE', ['O3', 'O4'], C_WIDE, C_WIDE),
          (43, None, 'm-turn', M['m-turn']['trapset'] + 0.8, 'BACK TO THE COURT · NO OPTIONS', ['O1'],
           None, 0, 'FACE THE COURT', [], C_ACT, None),
          (44, 'Take', 'm-force', M['m-force']['steal_c'] + 0.5, 'LOB INTO TRAFFIC · STEAL', ['X5'],
           'esc-back', mk_['back'] - 0.4, 'THE OPEN PASS', ['O4'], C_ACT, C_ACT),
          (45, 'Stay', 'cluster', mc['trapset'] + 0.6, 'TOO CLOSE · EASY TRAP', ['O2', 'O3'],
           'spacing', mp['options'], 'STAY WIDE', ['O2', 'O3', 'O5'], C_ACT, C_MID),
          (46, None, 'm-rush', M['m-rush']['rim'] + 0.3, 'QUICK · CONTESTED · ADVANTAGE WASTED', ['O2'],
           None, 0, 'ATTACK THE NUMBERS · OR ORGANIZE', [], C_FRONT, None)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, bc, gcm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.4) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, bad, [(cut['ch9'], 0.0), (a, 0.2)], drift(C_MID, cut['ch9'], a, 0.97, 2), maxv=0.2)
        b = nxt(k + 1) if k < 46 else chcut(10)
        gc = r3(W(k, cw) - 0.15) if cw else b
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        bkeys = [key(a, bc), key(gc, push(bc, 0.96), 'linear')]
        if bad == 'm-rush':      # V2 SYS-9: start on the backcourt (the dribbler is in frame), follow him to the front court
            ta = a + max(0.4, M['m-rush']['attack'] - p_start)
            bkeys = [key(a, C_MID), key(ta, C_FRONT), key(gc, push(C_FRONT, 0.96), 'linear')]
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], bkeys,
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, min(gc, va + 3.2), kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        # no spoken fix: the right way is a caption from the 2nd sentence on (V2 SYS-7: was the last 3 words, too short to read)
        split = gc if cw else r3(L[k][[j for j, w in enumerate(L[k]) if w['text'].endswith('.')][0] + 1]['start'] - 0.1)
        item('caption', va + 0.35, split, text=txt, tone='red')
        if cw:
            clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, gcm), key(b, push(gcm, 0.97), 'linear')],
                 passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
            item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
            item('caption', gc + 0.25, b, text=fix)
        else:
            item('caption', split, b, text='THE RIGHT WAY: ' + fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · then the replay')
    st = nxt(48)
    clip('10-card', t0, st, 'early', [(t0, 0.0), (st, 1.6)], drift(C_FULL, t0, st, 0.97, 2), maxv=0.5)
    gend = r3(S(49) - 0.25)
    # three possessions back to back at GAME SPEED (1.0x) through the long pause after line 48
    LIVE = [('early', 2.2, [(2.0, C_BACK), (me['beat'] - 0.3, C_MID)]),
            ('sw-diag', 2.8, [(2.8, C_BACK), (md['diag'], C_MID), (md['attack'] + 0.6, C_FRONT)]),
            ('esc-mid', 3.3, [(3.3, C_ACT), (mx_['middle'] + 0.3, C_MID), (mx_['three_two'], C_FRONT), (mx_['commit'], C_FIN)])]
    lens = [5.4, 5.6]
    lens.append(r3(gend - st - sum(lens)))
    g = st
    for n, ((play, p0, fol), ln) in enumerate(zip(LIVE, lens), 1):
        e_ = r3(g + ln)
        p1_ = min(DUR[play], p0 + ln)
        cams = [key(g, fol[0][1])] + [key(g + (pt - p0), c) for pt, c in fol[1:] if g + (pt - p0) < e_ - 0.5] + [key(e_, push(fol[-1][1], 0.97), 'linear')]
        clip(f'10-p{n}-live', g, e_, play, [(g, p0), (e_, p1_)], cams, [], [], maxv=1.0)
        item('badge', g + 0.3, e_, text=f'POSSESSION {n} · GAME SPEED')
        g = e_
    # tactical replays under lines 49 / 50 / 51
    t0, t1 = gend, nxt(50)
    clip('10-p1-replay', t0, t1, 'early', [(t0, me['push'] - 0.2), (W(49, 'jumper'), me['jump'] + 0.2), (W(49, 'Head'), me['jump'] + 0.7), (W(49, 'early'), me['beat']),
                                         (W(49, 'free'), me['beat_c']), (t1, me['beat_c'] + 0.9)],
         [key(t0, C_ACT), key(W(49, 'early'), C_ACT), key(t1, C_MID)],
         passes('early', 3, 9, t0, t1, GOLD) + [route('O1', me['push'], me['beat'], W(49, 'fast'), W(49, 'Head'), RED, True), ring('X2', W(49, 'jumper'), t1, RED, 1.05, True),
                                                 ring('O2', W(49, 'free') - 0.3, t1, GOLD, 1.1, True)],
         [pin('O1', 'FAST DRIBBLE · SIDELINE', W(49, 'fast'), W(49, 'jumper') - 0.1, 'red'), pin('X2', 'THE JUMPER LEAVES', W(49, 'jumper'), W(49, 'early') - 0.1, 'red'),
          pin('O1', 'HEAD UP · EARLY PASS', W(49, 'Head'), t1, 'gold'), pin('O2', 'THE FREE MAN', W(49, 'free') - 0.2, t1, 'gold')], maxv=1.12)
    item('badge', t0, t1, text='POSSESSION 1 · TACTICAL REPLAY')
    t0, t1 = t1, nxt(51)
    clip('10-p2-replay', t0, t1, 'sw-diag', [(t0, TJ - 0.3), (W(50, 'While'), md['switch'] + 0.2), (W(50, 'diagonal'), md['diag']), (t1, md['diag_c'] + 0.5)],
         [key(t0, C_ACT), key(W(50, 'diagonal'), C_WIDE), key(t1, C_MID)],
         passes('sw-diag', 4, 9, t0, t1, GOLD) + links(W(50, 'switch.') - 0.3, t1, SWITCHED[:2], GOLD) +
         [route('X1', md['switch'] - 0.2, md['diag'] + 0.6, W(50, 'While'), t1, WHITE)],
         [pin('X2', 'THE JUMP', W(50, 'jump'), W(50, 'While') - 0.1, 'red'), pin('X1', 'RUNNING', W(50, 'While'), t1, 'white'),
          pin('O3', 'DIAGONAL · FORWARD', W(50, 'diagonal'), t1, 'gold')], maxv=1.12)
    item('badge', t0, t1, text='POSSESSION 2 · TACTICAL REPLAY')
    t0, t1 = t1, nxt(52)
    clip('10-p3-replay', t0, t1, 'esc-mid', [(t0, TS - 0.6), (W(51, 'trap'), TS), (W(51, 'Pivot,'), mx_['pivot']), (W(51, 'middle'), mx_['middle'] - 0.4),
                                            (W(51, 'pass,'), mx_['middle']), (W(51, 'three', 1), mx_['attack'] + 0.3), (t1, mx_['three_two'] + 0.3)],
         [key(t0, C_ACT), key(W(51, 'Pivot,'), C_TRAPZ), key(W(51, 'middle') - 0.2, C_WIDE), key(W(51, 'three', 1), C_MID), key(t1, C_MID)],
         passes('esc-mid', 5, 6, t0, t1, GOLD) + [warn(*TRAPXY, W(51, 'trap'), W(51, 'pass,')), route('O3', mx_['pivot'], mx_['middle_c'], W(51, 'middle') - 0.2, W(51, 'three', 1)),
                                                  band(['O3', 'O2', 'O5'], W(51, 'three', 1), t1, GOLD, 0.16)],
         [pin('O1', 'TRAPPED', W(51, 'trap'), W(51, 'Pivot,') - 0.1, 'red'), pin('O1', 'PIVOT · BALL HIGH', W(51, 'Pivot,'), W(51, 'middle') - 0.1, 'gold'),
          pin('O3', 'MIDDLE FLASH', W(51, 'middle'), W(51, 'three', 1) - 0.1, 'gold'), pin('O3', '3 v 2', W(51, 'three', 1), t1, 'gold', 34)], maxv=1.12)
    item('badge', t0, t1, text='POSSESSION 3 · TACTICAL REPLAY')
    # summary + outro
    t0 = t1
    cut['summary'] = r3(S(52) - 0.2)
    cut['outro'] = r3(W(53, 'E2A') - 0.4)
    t1 = r3(S(53) - 0.15)
    clip('10-summary', t0, t1, 'esc-mid', [(t0, mx_['three_two'] + 0.3), (t1, DUR['esc-mid'])], [key(t0, C_FULL_P), key(t1, push(C_FULL_P, 0.97), 'linear')], maxv=1.0)
    item('summary', cut['summary'], t1 + 0.3, heading='BREAKING THE RUN AND JUMP · SIX KEYS', items=[
        {'text': 'RECOGNIZE THE TRIGGER', 'at': r3(W(52, 'Recognize') - 0.1)}, {'text': 'SPREAD THE FLOOR', 'at': r3(W(52, 'Spread') - 0.1)},
        {'text': 'PASS BEFORE THE TRAP', 'at': r3(W(52, 'Pass') - 0.1)}, {'text': 'ATTACK THE SWITCH', 'at': r3(W(52, 'Attack') - 0.1)},
        {'text': 'PIVOT OUT OF THE TRAP', 'at': r3(W(52, 'Pivot') - 0.1)}, {'text': 'READ THE NUMBERS', 'at': r3(W(52, 'Read') - 0.1)}])
    clip('10-eyes', t1, cut['outro'], 'early', [(t1, me['jump'] - 0.2), (cut['outro'], me['beat_c'] + 0.4)], [key(t1, C_ACT), key(cut['outro'], push(C_ACT, 0.95), 'linear')],
         passes('early', 3, 9, t1, cut['outro'], GOLD), [], maxv=1.0)
    item('caption', S(53), cut['outro'] + 0.2, text='YOUR EYES, NOT YOUR DRIBBLE')
    clip('10-end', cut['outro'], END, 'early', [(cut['outro'], DUR['early'] - 0.01), (END, DUR['early'])], [key(cut['outro'], C_OUT), key(END, C_OUT)], mk=False)
    item('outro', cut['outro'], END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch10'], off='OFFENSE 1–5 · ATTACKS LEFT TO RIGHT', **{'def': 'DEFENSE D1–D5 · RUN AND JUMP, FULL COURT'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA, as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its
    # 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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

    ep = {'id': 'e2al-046-breaking-run-and-jump', 'title': 'E2A LEARN 046 - Breaking the Run and Jump Press', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'BACK': C_BACK, 'MID': C_MID, 'FRONT': C_FRONT, 'ACT': C_ACT, 'TRAPZ': C_TRAPZ, 'FIN': C_FIN}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al046.fit.words.json'))
    ap.add_argument('--voice', default='e2al046/voice.wav')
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
