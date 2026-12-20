#!/usr/bin/env python3
"""E2A LEARN 059 - The 1-2-1-1 Press Into Half-Court Defense (E2AL-059). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA full court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Defense / Press Defense, advanced continuation of E2AL-005 (the 1-2-1-1 diamond press). The press is authored with press.py
states; when it ends (learn/lib/recover.py trigger(): penetration, beyond, spot, support, call) the defenders run the
recovery rules of transition.py and organize into a 2-3 zone (recover.zone23, fill from the basket out) or man-to-man
(manpress modes, cross-match then switch). Plays: plays.py (15 plays e2al59-*, all validators green) + three E2AL-038
plays reused unchanged (c9-drag, p3, m-trailer).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al059.fit.words.json, produced by _voice.py
from the ONE Nathaniel take). Chapter 9: MISTAKE #N, then THE RIGHT WAY, split on "Fix:". Chapter 10: four possessions,
1-3 at game speed (1.0x) through the pause after "Possession N", then a tactical replay; possession 4 wrong then right.

  python3 learn/episodes/E2AL-059/_gen-e2al059.py --voice e2al059/mix.final.wav --out /tmp/e2al59/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
# V3 (owner review 20 Dec): p3 / m-trailer are 059 copies with D2 in help (_v3plays.py); c9-drag reused unchanged
IDX = list(json.load(open(os.path.join(D, 'plays-index.json')))) + ['e2al38-c9-drag', 'e2al59-p3', 'e2al59-m-trailer']
PL = {k.replace('e2al59-', '').replace('e2al38-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
for _p in PL.values():
    _p['v33legs'] = True     # V3 (owner 3:19 legs): E2AL-006 V4 opt-in leg fix (braking cadence, reach, defender shuffles) on every play
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx, y) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Connecting two defensive systems', 'Recognizing when the press ends', 'Recovery priorities',
            'From the diamond into a 2-3 zone', 'From the diamond into man-to-man', 'Recovering against numerical advantages',
            'Defending early offense', 'Communication during recovery', 'Common mistakes', 'Complete game situations']
CH_LINE = [1, 5, 12, 18, 25, 30, 34, 40, 44, 52]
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

    END = r3(Ee(62) + 3.0)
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

    def call(p, text, fr, to):
        return pin(p, text, fr, to, 'gold', 30)

    def bad_on(ids, fr, to):
        return [ring(p, fr, to, RED, 1.05) for p in ids]

    mz, mm, mb, ms, mt2 = M['zone'], M['mid'], M['mid-bad'], M['mid-slow'], M['mid-trap2']
    mn, mo, ml, mlb, m21, m32 = M['man'], M['man-own'], M['long'], M['long-bad'], M['2v1'], M['3v2']
    mcu, mse, mtk, mtb = M['cut'], M['seal'], M['talk'], M['talk-bad']
    mdg, m3, mtr = M['c9-drag'], M['p3'], M['m-trailer']
    PRESS = ['X1', 'X2', 'X3', 'X4', 'X5']

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t0, t1 = 0.0, cut['ch1']
    g0 = S(0)
    gnow = W(0, 'Now')
    clip('00-intro', t0, g0 - 0.2, 'mid-bad', [(t0, 0.0), (g0 - 0.2, 0.6)], [key(0, C_INTRO), key(g0 - 0.2, C_FAR)], [], [], maxv=0.3)
    clip('00-broken', g0 - 0.2, t1, 'mid-bad', [(g0 - 0.2, 0.6), (W(0, 'broken.'), mb['middle']), (gnow, mb['middle_c'] - 0.1), (W(0, 'decide'), mb['push'] + 0.6),
                                               (t1, mb['push'] + 2.4)],
         [key(g0 - 0.2, C_FAR), key(gnow, C_MID), key(t1, push(C_MID, 0.96), 'linear')],
         passes('mid-bad', 2.5, 5, g0 - 0.2, t1, WHITE) + [ring('X1', g0, W(0, 'broken.'), GOLD, 1.0), ring('X2', g0, W(0, 'broken.'), GOLD, 1.0),
                                                         space(*pos('mid-bad', 'O2', mb['middle_c']), W(0, 'broken.') + 0.2, W(0, 'decide'), 1.1, color=RED)],
         [pin('O1', 'THE TRAP', g0 + 0.1, W(0, 'broken.') - 0.1, 'white'), pin('O2', 'THE PRESS IS BROKEN', W(0, 'broken.'), W(0, 'decide') - 0.1, 'red')], maxv=1.0)
    item('intro', 0, g0 + 0.7, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 1-2-1-1 PRESS', 'INTO HALF-COURT DEFENSE'],
         sub='Two systems, one defense.', code='E2AL-059')
    item('caption', W(0, 'next'), t1 + 0.2, text='THE NEXT FOUR SECONDS')

    # =========================================================================================== CH1 CONNECTING TWO SYSTEMS
    t0 = cut['ch1']
    chapter(1, t0, 'Press → half court')
    t1 = nxt(2)
    clip('01-card', t0, t1, 'zone', [(t0, 0.0), (t1, 0.5)], drift(C_FAR, t0, t1, 0.97, 2), [], [], maxv=0.3)
    t0, t1 = t1, nxt(3)
    clip('01-judged', t0, t1, 'mid', [(t0, 0.0), (W(2, 'steals.'), mm['trap'] - 0.1), (W(2, 'after'), mm['middle_c'] - 0.3), (t1, mm['middle_c'] + 1.4)],
         [key(t0, C_FAR), key(t1, push(C_FAR, 0.95), 'linear')], passes('mid', 0, 4, t0, t1, WHITE) + [ring('X1', S(2), W(2, 'It'), GOLD, 1.0), ring('X2', S(2), W(2, 'It'), GOLD, 1.0)],
         [pin('X1', 'STEALS?', W(2, 'steals.') - 0.3, W(2, 'It') - 0.1, 'gold'), pin('O2', 'AFTER THE BREAK', W(2, 'after'), t1, 'white')], maxv=1.0)
    item('caption', W(2, 'It'), t1 + 0.1, text='JUDGED BY WHAT HAPPENS AFTER')
    t0, t1 = t1, nxt(4)
    clip('01-bad', t0, t1, 'mid-bad', [(t0, mb['middle'] - 0.3), (W(3, 'Three'), mb['push'] + 0.3), (W(3, 'easy'), mb['layup'] - 0.2), (t1, mb['layup_in'] + 0.5)],
         [key(t0, C_FAR), key(W(3, 'Three'), C_MID), key(W(3, 'basket,'), C_FRONT), key(t1, C_FIN)],
         passes('mid-bad', 2.5, 99, t0, t1, RED) + bad_on(['X1', 'X2', 'X3'], W(3, 'Three'), W(3, 'nobody')) + [space(0.0, 2.6, W(3, 'nobody'), t1, 1.3, color=RED)],
         [pin('X2', 'STILL CHASING', W(3, 'Three') + 0.1, W(3, 'nobody') - 0.1, 'red'), pin('O5', 'EASY LAYUP', W(3, 'easy'), t1, 'red')], maxv=1.12)
    item('verdict', S(3) - 0.1, S(3) + 1.2, kind='mistake', label='NO RECOVERY', hold=1.0)
    t0, t1 = t1, chcut(2)
    clip('01-good', t0, t1, 'mid', [(t0, mm['middle'] - 0.3), (W(4, 'ball'), mm['push'] + 0.5), (W(4, 'paint'), mm['slow']), (W(4, 'offense'), mm['stopped'] - 0.2),
                                    (t1, mm['stopped'] + 0.6)],
         [key(t0, C_FAR), key(W(4, 'ball'), C_MID), key(W(4, 'offense'), C_FRONT), key(t1, C_FRONT)],
         passes('mid', 2.5, 5, t0, t1, WHITE) + [ring('X4', W(4, 'stopped,'), t1, GOLD, 1.05, True), ring('X5', W(4, 'paint'), t1, GOLD, 1.05), space(0.0, 3.0, W(4, 'paint'), t1, 1.3)],
         [pin('X4', 'BALL STOPPED', W(4, 'stopped,'), t1, 'gold'), pin('X5', 'PAINT FULL', W(4, 'paint'), t1, 'gold')], maxv=1.12)
    item('verdict', S(4) - 0.1, S(4) + 1.2, kind='correct', label='ORGANIZED RECOVERY', hold=1.0)

    # =========================================================================================== CH2 RECOGNIZING THE END
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'Five triggers')
    t1 = nxt(6)
    clip('02-card', t0, t1, 'long', [(t0, 0.0), (t1, 0.4)], drift(C_FAR, t0, t1, 0.97, 2), [], [], maxv=0.2)
    t0, t1 = t1, nxt(7)
    clip('02-past', t0, t1, 'mid', [(t0, mm['middle'] - 0.4), (W(6, 'past'), mm['middle_c'] - 0.2), (t1, mm['push'] + 1.0)], [key(t0, C_FAR), key(t1, C_MID)],
         passes('mid', 2.5, 5, t0, t1, WHITE) + [ring('O2', W(6, 'past'), t1, GOLD, 1.05, True), route('O2', mm['middle_c'], mm['push'] + 1.6, W(6, 'keeps'), t1, GOLD, True)], [], maxv=1.12)
    item('caption', S(6), t1, text='1 · PAST THE TRAP, MOVING FORWARD')
    t0, t1 = t1, nxt(8)
    clip('02-beyond', t0, t1, 'long', [(t0, ml['long'] - 0.3), (t1, ml['long_c'] + 0.2)], [key(t0, C_FAR), key(t1, C_MID)],
         passes('long', 2.5, 6, t0, t1, WHITE) + [ftext('LAST LINE', 0.0, 14.6, W(7, 'beyond'), t1, 0.5, GOLD)], [pin('O5', 'BEYOND THE PRESS', W(7, 'last'), t1, 'gold')], maxv=1.12)
    item('caption', S(7), t1, text='2 · PASS BEYOND THE LAST LINE')
    t0, t1 = t1, nxt(9)
    clip('02-spot', t0, t1, 'zone', [(t0, mz['change'] - 2.6), (W(8, 'half'), mz['change'] - 0.2), (t1, mz['change'] + 0.4)], [key(t0, C_MID), key(t1, C_MID)],
         [ftext('HALF COURT', 3.4, 14.0, W(8, 'set'), t1, 0.55, GOLD)], [pin('O4', 'THE SPOT WE CHOSE', W(8, 'half'), t1, 'gold')], maxv=1.12)
    item('caption', S(8), t1, text='3 · THE BALL REACHES A SET SPOT')
    t0, t1 = t1, nxt(10)
    clip('02-support', t0, t1, 'mid-trap2', [(t0, mt2['trap2'] - 1.2), (W(9, 'no'), mt2['over']), (t1, mt2['over_c'])], [key(t0, C_MID), key(t1, C_MID)],
         passes('mid-trap2', 6, 8.5, t0, t1, RED) + bad_on(['X4', 'X3'], S(9), W(9, 'no')) + [space(*pos('mid-trap2', 'O3', mt2['over_c']), W(9, 'no'), t1, 1.0, color=RED)],
         [pin('O3', 'NO ONE BEHIND THE TRAP', W(9, 'no'), t1, 'red')], maxv=1.12)
    item('caption', S(9), t1, text='4 · THE TRAP LOSES ITS SUPPORT')
    t0, t1 = t1, nxt(11)
    clip('02-call', t0, t1, 'zone', [(t0, mz['change'] - 0.3), (t1, mz['fill'] + 0.6)], [key(t0, C_MID), key(t1, push(C_MID, 0.97), 'linear')],
         [], [call('X5', 'BENCH: "ZONE!"', S(10), t1)], maxv=1.12)
    item('caption', S(10), t1, text='5 · COACH\'S CALL')
    t0, t1 = t1, W(11, 'An')
    t1 = r3(t1 - 0.15)
    clip('02-planned', t0, t1, 'zone', [(t0, mz['change'] - 1.2), (t1, mz['set'] + 0.2)], [key(t0, C_MID), key(t1, C_FRONT)],
         [ring(x, W(11, 'spot'), t1, GOLD, 0.95) for x in PRESS], [], maxv=1.12)
    item('caption', S(11), t1, text='PLANNED · AT A SPOT YOU CHOSE')
    t0, t1 = t1, chcut(3)
    clip('02-emergency', t0, t1, '2v1', [(t0, m21['middle'] - 0.3), (W(11, 'Same'), m21['push'] + 1.6), (t1, m21['push'] + 4.4)], [key(t0, C_FAR), key(t1, C_MID)],
         passes('2v1', 2.5, 5, t0, t1, RED) + [band(['O2', 'O3'], W(11, 'beaten'), t1, GOLD, 0.16), ring('X5', W(11, 'Same'), t1, GOLD, 1.05)],
         [pin('O2', 'BEATEN EARLY', W(11, 'beaten'), W(11, 'Same') - 0.1, 'red')], maxv=1.12)
    item('caption', W(11, 'An'), W(11, 'Same') - 0.1, text='EMERGENCY · THE PRESS IS BEATEN EARLY', tone='red')
    item('caption', W(11, 'Same'), t1 + 0.1, text='SAME PRIORITIES · LESS TIME')

    # =========================================================================================== CH3 PRIORITIES
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Basket · ball · threats · spots · talk')
    t1 = nxt(13)
    clip('03-card', t0, t1, 'mid', [(t0, mm['middle'] - 0.6), (t1, mm['middle'] - 0.4)], drift(C_FULL, t0, t1, 0.97, 2), [], [], maxv=0.2)
    t0, t1 = t1, nxt(14)
    clip('03-rim', t0, t1, 'mid', [(t0, mm['middle'] - 0.2), (t1, mm['push'] + 1.2)], [key(t0, C_FULL), key(t1, C_MID)],
         passes('mid', 2.5, 5, t0, t1, WHITE) + [run('mid', 'X5', mm['change'], mm['push'] + 2.0, W(13, 'deepest'), t1), ring('X5', W(13, 'deepest'), t1, GOLD, 1.05, True),
                                                space(0.0, 2.8, W(13, 'paint.'), t1, 1.3)],
         [pin('X5', 'DEEPEST · SPRINTS TO THE PAINT', W(13, 'deepest'), t1, 'gold')], maxv=1.12)
    item('caption', S(13), t1, text='1 · PROTECT THE BASKET')
    t0, t1 = t1, nxt(15)
    clip('03-ball', t0, t1, 'mid', [(t0, mm['push'] + 1.2), (t1, mm['stopped'])], [key(t0, C_MID), key(t1, C_FRONT)],
         [ring('X4', S(14), t1, GOLD, 1.05, True), ring('O2', S(14), t1, WHITE, 1.0)],
         [pin('X4', 'IN FRONT', W(14, 'One'), W(14, 'slow') - 0.1, 'gold'), pin('O2', 'SLOWS DOWN', W(14, 'slow'), t1, 'white')], maxv=1.12)
    item('caption', S(14), t1, text='2 · STOP THE BALL')
    t0, t1 = t1, nxt(16)
    clip('03-threats', t0, t1, 'long', [(t0, ml['long'] - 1.0), (W(15, 'runner'), ml['long'] + 1.0), (t1, ml['long_c'] + 0.6)], [key(t0, C_FAR), key(t1, C_MID)],
         passes('long', 2.5, 6, t0, t1, WHITE) + [ring('O5', W(15, 'runner'), t1, RED, 1.05, True), ring('O3', W(15, 'shooters.'), t1, RED, 1.0)],
         [pin('O5', 'RUNNER · CLOSEST TO THE RIM', W(15, 'runner'), t1, 'red'), pin('O3', 'SHOOTER', W(15, 'shooters.'), t1, 'red')], maxv=1.12)
    item('caption', S(15), t1, text='3 · FIND THE IMMEDIATE THREATS')
    t0, t1 = t1, nxt(17)
    clip('03-lanes', t0, t1, 'zone', [(t0, mz['push'] + 0.6), (t1, mz['change'] + 0.9)], [key(t0, C_FULL), key(t1, C_MID)],
         [run('zone', x, mz['push'] + 0.6, mz['change'] + 1.4, S(16), t1) for x in ('X1', 'X2', 'X4', 'X5')],
         [pin('X2', 'STRAIGHT LINES', W(16, 'straight'), W(16, 'Not') - 0.1, 'gold'), pin('O4', 'NOT TO THE BALL', W(16, 'Not'), t1, 'white')], maxv=1.12)
    item('caption', S(16), t1, text='4 · SPRINT TO USEFUL SPOTS')
    t0, t1 = t1, chcut(4)
    clip('03-talk', t0, t1, 'mid', [(t0, mm['push'] - 0.2), (t1, mm['slow'] + 0.4)], [key(t0, C_MID), key(t1, push(C_MID, 0.96), 'linear')],
         [ring('X4', W(17, 'Ball.'), t1, GOLD, 1.0), ring('X5', W(17, 'Basket.'), t1, GOLD, 1.0), ring('X3', W(17, 'I'), t1, GOLD, 1.0)],
         [call('X4', '"BALL!"', W(17, 'Ball.'), t1), call('X5', '"BASKET!"', W(17, 'Basket.'), t1), call('X3', '"I HAVE THE SHOOTER!"', W(17, 'I'), t1)], maxv=1.12)
    item('caption', S(17), t1, text='5 · TALK')

    # =========================================================================================== CH4 INTO THE 2-3 ZONE
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Fill from the basket out')
    t1 = nxt(19)
    clip('04-card', t0, t1, 'zone', [(t0, mz['push']), (t1, mz['push'] + 1.0)], drift(C_FULL, t0, t1, 0.96, 3), [], [], maxv=0.4)
    t0, t1 = t1, nxt(20)
    clip('04-rule', t0, t1, 'zone', [(t0, mz['push'] + 1.0), (t1, mz['change'] + 0.1)], [key(t0, C_FULL), key(t1, C_HALF)],
         [space(0.0, 2.6, W(19, 'basket'), t1, 1.2), ftext('FILL FROM THE BASKET OUT', 0.0, 5.2, W(19, 'fill'), t1, 0.9, GOLD)], [], maxv=1.12)
    item('caption', S(19), t1, text='OUR RULE')
    t0, t1 = t1, nxt(21)
    zs = {z['key']: z['spots'] for z in PL['zone']['recovery']['zone']}['L_SLOT']
    clip('04-d5', t0, t1, 'zone', [(t0, mz['change'] - 0.6), (t1, mz['change'] - 0.6 + (t1 - t0))], hold(C_HALF, t0, t1),
         [ring('X5', S(20), t1, GOLD, 1.05, True), space(*zs['X5'], W(20, 'middle'), t1, 0.8)],
         [pin('X5', 'D5 · MIDDLE OF THE BACK LINE', W(20, 'takes'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(22)
    lf = r3(t0 + (mz['set'] - mz['change'] + 0.4))
    clip('04-low', t0, t1, 'zone', [(t0, mz['change'] - 0.4), (lf, mz['set']), (t1, mz['set'] + 0.0002)], drift(C_FRONT, t0, t1, 0.96, 3),
         [ring('X4', S(21), t1, GOLD, 1.05, True), space(*zs['X4'], W(21, 'ball-side'), t1, 0.8), ring('X2', W(21, 'last'), t1, GOLD, 1.05), space(*zs['X2'], W(21, 'weak'), t1, 0.8)],
         [pin('X4', 'NEXT BACK · BALL-SIDE LOW', W(21, 'ball-side'), t1, 'gold'), pin('X2', 'LAST BACK · WEAK SIDE', W(21, 'weak'), t1, 'gold'),
          {'type': 'freeze', 'label': 'FREEZE · THE BACK LINE', 'from': lf, 'to': t1}], maxv=1.0)
    t0, t1 = t1, nxt(23)
    clip('04-top', t0, t1, 'zone', [(t0, mz['change'] + 0.4), (t1, min(DUR['zone'], mz['change'] + 0.4 + (t1 - t0)))], hold(C_HALF, t0, t1),
         [ring('X3', W(22, 'first'), t1, GOLD, 1.05, True), ring('X1', W(22, 'second'), t1, GOLD, 1.05)],
         [pin('X3', 'STOPS THE BALL', W(22, 'first'), t1, 'gold'), pin('X1', 'OTHER GUARD SPOT', W(22, 'second'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(24)
    clip('04-d4', t0, t1, 'zone', [(t0, mz['trap'] - 0.4), (W(23, 'Now'), mz['change'] - 0.6), (W(23, 'Spots'), mz['set'] - 0.3), (t1, mz['set'] + 1.0)],
         [key(t0, C_FAR), key(W(23, 'Now'), C_MID), key(W(23, 'Spots'), C_HALF), key(t1, C_HALF)],
         passes('zone', 0, 4, t0, t1, WHITE) + [ring('X4', W(23, 'D'), t1, GOLD, 1.05, True), run('zone', 'X4', mz['back'], mz['set'], W(23, 'Now'), t1)],
         [pin('X4', 'D4 · MIDDLE OF THE PRESS', W(23, 'D'), W(23, 'Now') - 0.1, 'gold'), pin('X4', 'NEXT ONE BACK → LOW SPOT', W(23, 'Now'), t1, 'gold')], maxv=1.12)
    item('caption', W(23, 'Spots'), t1 + 0.1, text='SPOTS ARE FILLED, NOT OWNED')
    t0, t1 = t1, chcut(5)
    pg = mz['change'] - 1.6
    clip('04-live', t0, t1, 'zone', [(t0, pg), (t1, min(DUR['zone'], pg + (t1 - t0)))], [key(t0, C_MID), key(t0 + 2.0, C_HALF), key(t1, C_HALF)],
         [], [pin('X3', 'BALL STOPPED', W(24, 'Ball'), t1, 'gold'), pin('X5', 'PAINT FULL', W(24, 'paint'), t1, 'gold'), pin('X1', 'ZONE SET', W(24, 'zone'), t1, 'gold')], maxv=1.0)
    item('badge', t0 + 0.2, t1, text='GAME SPEED')

    # =========================================================================================== CH5 INTO MAN-TO-MAN
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Inside out · cross-match · switch')
    t1 = nxt(26)
    clip('05-card', t0, t1, 'man', [(t0, mn['middle'] - 0.8), (t1, mn['middle'] - 0.6)], drift(C_FAR, t0, t1, 0.97, 2), [], [], maxv=0.2)
    t0, t1 = t1, nxt(27)
    clip('05-inside', t0, t1, 'man', [(t0, mn['middle'] - 0.4), (W(26, 'Basket'), mn['push']), (W(26, 'nearest'), mn['cross'] - 0.4), (t1, mn['cross'] + 0.3)],
         [key(t0, C_FAR), key(W(26, 'Basket'), C_MID), key(t1, C_MID)], passes('man', 2.5, 5, t0, t1, WHITE) +
         [ring('X5', W(26, 'Basket'), t1, GOLD, 1.0), ring('X4', W(26, 'ball,'), t1, GOLD, 1.0), ring('X2', W(26, 'nearest'), t1, GOLD, 1.05, True)],
         [call('X5', '"I HAVE 5!" · BASKET', W(26, 'Basket'), t1), pin('X4', 'THE BALL', W(26, 'ball,'), t1, 'gold'), call('X2', '"I HAVE 4!"', W(26, 'nearest'), t1)], maxv=1.12)
    item('caption', S(26), t1, text='MATCH FROM THE INSIDE OUT')
    t0, t1 = t1, nxt(28)
    clip('05-cross', t0, t1, 'man', [(t0, mn['middle_c'] - 0.6), (t1, mn['middle_c'] - 0.6 + (t1 - t0))], hold(C_MID, t0, t1),
         [ring('X2', t0, t1, GOLD, 1.05, True), ring('O4', t0, t1, WHITE, 1.05)], [pin('X2', 'GUARD ON A BIG · CROSS-MATCH', W(27, 'A'), t1, 'gold')], maxv=1.0)
    item('caption', S(27), t1, text='CROSS-MATCHES')
    t0, t1 = t1, nxt(29)
    clip('05-keep', t0, t1, 'man', [(t0, mn['middle_c'] - 0.6 + (t0 - nxt(27))), (t1, mn['wing'] - 0.05)], hold(C_FRONT, t0, t1),
         [ring('X2', t0, t1, GOLD, 1.05), ring('O2', t0, t1, WHITE, 1.0)], [pin('O2', 'BALL STILL ATTACKING', S(28), W(28, 'ball') - 0.1, 'white'), pin('X2', 'KEEP THE CROSS-MATCH', W(28, 'ball'), t1, 'gold')], maxv=1.0)
    t0, t1 = t1, chcut(6)
    clip('05-switch', t0, t1, 'man', [(t0, mn['wing'] - 0.05), (W(29, 'call'), mn['wing_c'] + 0.2), (W(29, 'trade'), mn['switch'] + 0.3), (W(29, 'Both'), mn['home'] - 0.4),
                                      (t1, DUR['man'])],
         [key(t0, C_FRONT), key(t1, C_HALF)], passes('man', 8, 99, t0, t1, WHITE) + [ring('X4', W(29, 'call'), t1, GOLD, 1.05, True), ring('X2', W(29, 'call'), t1, GOLD, 1.05, True)],
         [pin('O2', 'THE BALL STOPS', S(29), W(29, 'call') - 0.1, 'white'), call('X4', '"SWITCH!"', W(29, 'call'), W(29, 'trade') - 0.1), pin('X2', 'TRADE BACK', W(29, 'trade'), t1, 'gold')], maxv=1.12)
    item('caption', W(29, 'Both'), t1 + 0.1, text='BOTH TALK BEFORE EITHER LEAVES')

    # =========================================================================================== CH6 NUMBERS
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Angles buy time')
    t1 = nxt(31)
    clip('06-card', t0, t1, '2v1', [(t0, m21['middle'] - 0.6), (t1, m21['middle'] - 0.4)], drift(C_FAR, t0, t1, 0.97, 2), [], [], maxv=0.2)
    t0, t1 = t1, nxt(32)
    nb, nl = numbers('2v1', 5.0, ['O2', 'O3'], ['X5'], S(31), W(31, 'fakes'), '2 v 1', 'O2')
    clip('06-2v1', t0, t1, '2v1', [(t0, m21['middle'] - 0.2), (W(31, 'deep'), m21['push'] + 0.6), (W(31, 'fakes'), m21['fake'] - 0.2), (W(31, 'drops.'), m21['pass']),
                                   (t1, m21['layup_in'] + 0.4)],
         [key(t0, C_FAR), key(W(31, 'deep'), C_MID), key(W(31, 'fakes'), C_FRONT), key(W(31, 'drops.') + 0.3, C_FIN), key(t1, C_FIN)],
         nb + passes('2v1', 2.5, 99, t0, t1, WHITE) + [ring('X5', W(31, 'deep'), t1, GOLD, 1.05, True)],
         nl + [pin('X5', 'IN THE PAINT', W(31, 'deep'), W(31, 'fakes') - 0.1, 'gold'), pin('X5', 'FAKE AT THE BALL', W(31, 'fakes'), W(31, 'drops.') - 0.1, 'gold'),
               pin('X5', 'DROP · BUYS TIME', W(31, 'drops.'), t1, 'gold')], maxv=1.12)
    t0, t1 = t1, nxt(33)
    nb, nl = numbers('3v2', 5.0, ['O2', 'O3', 'O5'], ['X4', 'X5'], S(32), W(32, 'Top'), '3 v 2', 'O2')
    clip('06-3v2', t0, t1, '3v2', [(t0, m32['middle'] - 0.2), (W(32, 'Top'), m32['push'] + 1.6), (W(32, 'On'), m32['wing']), (W(32, 'drops.'), m32['wing_c'] + 0.6),
                                   (t1, m32['back_c'])],
         [key(t0, C_FAR), key(W(32, 'Top'), C_MID), key(W(32, 'On'), C_FRONT), key(t1, C_FRONT)], nb + passes('3v2', 2.5, 99, t0, t1, WHITE) +
         [ring('X4', W(32, 'Top'), t1, GOLD, 1.05), ring('X5', W(32, 'bottom'), t1, GOLD, 1.05)],
         nl + [pin('X4', 'TOP STOPS THE BALL', W(32, 'Top'), W(32, 'On') - 0.1, 'gold'), pin('X5', 'BOTTOM · THE RIM', W(32, 'bottom'), W(32, 'On') - 0.1, 'gold'),
               call('X5', '"BALL!"', W(32, 'bottom', 1), t1), call('X4', '"BASKET!" · DROPS', W(32, 'top', 1), t1)], maxv=1.12)
    t0, t1 = t1, chcut(7)
    clip('06-speed', t0, t1, '3v2', [(t0, m32['push'] + 0.4), (t1, min(DUR['3v2'], m32['push'] + 0.4 + (t1 - t0)))], [key(t0, C_MID), key(t1, C_FRONT)],
         [band(['O2', 'O3', 'O5'], t0, W(33, 'defense'), GOLD, 0.16)], [], maxv=1.0)
    item('badge', t0 + 0.2, t1, text='GAME SPEED')
    item('caption', W(33, 'defense'), t1 + 0.1, text='ANGLES, NOT LUCK')

    # =========================================================================================== CH7 EARLY OFFENSE
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Five early actions')
    t1 = nxt(35)
    clip('07-card', t0, t1, 'c9-drag', [(t0, 0.0), (t1, 0.3)], drift(C_HALF, t0, t1, 0.97, 2), [], [], maxv=0.2)
    t0, t1 = t1, nxt(36)
    clip('07-screen', t0, t1, 'c9-drag', [(t0, mdg['screen'] - 1.6), (W(35, 'big'), mdg['screen']), (W(35, 'normal'), mdg['use'] + 1.2), (t1, DUR['c9-drag'])],
         hold(C_HALF, t0, t1), passes('c9-drag', 0, 9, t0, t1, WHITE) + [ring('O5', S(35), W(35, 'big'), WHITE, 1.05), ring('X5', W(35, 'big'), t1, GOLD, 1.05, True)],
         [pin('O5', 'EARLY BALL SCREEN', S(35) + 0.2, W(35, 'big') - 0.1, 'white'), call('X5', '"SCREEN!"', W(35, 'big'), t1), pin('X1', 'NORMAL COVERAGE', W(35, 'normal'), t1, 'gold')], maxv=1.12)
    item('caption', S(35), t1, text='1 · EARLY BALL SCREEN')
    t0, t1 = t1, nxt(37)
    clip('07-three', t0, t1, 'p3', [(t0, m3['corner']), (W(36, 'trailer'), m3['swing_c'] + 0.3), (W(36, 'Somebody'), m3['trailer'] + 0.3), (t1, m3['trailer_c'] + 1.0)],
         [key(t0, C_FRONT), key(t1, C_FRONT)], passes('p3', 3, 8, t0, t1, WHITE) + [ring('O4', W(36, 'trailer'), t1, RED, 1.05), ring('X5', W(36, 'Somebody'), t1, GOLD, 1.05, True)],
         [pin('O4', 'TRAILER · LAST MAN FOUND', W(36, 'trailer'), W(36, 'Somebody') - 0.1, 'red'), call('X5', '"TRAILER!"', W(36, 'Somebody'), t1)], maxv=1.12)
    item('caption', S(36), t1, text='2 · TRANSITION THREE')
    t0, t1 = t1, nxt(38)
    clip('07-cut', t0, t1, 'cut', [(t0, 0.3), (W(37, 'low'), mcu['cut'] + 0.5), (W(37, 'passes'), mcu['pass_on'] - 0.2), (t1, mcu['back'] + 0.3)],
         hold(C_HALF, t0, t1), passes('cut', 0, 9, t0, t1, WHITE) + [route('O4', mcu['cut'], mcu['pass_on'] + 0.6, W(37, 'baseline'), t1, RED, True),
                                                                 ring('X4', W(37, 'low'), t1, GOLD, 1.05, True), ring('X5', W(37, 'passes'), t1, GOLD, 1.05)],
         [pin('O4', 'BASELINE CUT', W(37, 'baseline'), W(37, 'low') - 0.1, 'red'), call('X4', '"CUTTER!" · BUMP', W(37, 'low'), t1), pin('X5', 'PASSED ON', W(37, 'passes'), t1, 'gold')], maxv=1.12)
    item('caption', S(37), t1, text='3 · BASELINE CUT BEHIND THE ZONE')
    t0, t1 = t1, nxt(39)
    clip('07-seal', t0, t1, 'seal', [(t0, 0.4), (W(38, 'Get'), mse['seal']), (t1, mse['back_c'] + 0.2)], hold(C_HALF, t0, t1),
         passes('seal', 0, 9, t0, t1, WHITE) + [ring('X5', W(38, 'Get'), t1, GOLD, 1.05, True), ring('X4', W(38, 'help'), t1, GOLD, 1.05)],
         [pin('O5', 'SEAL', S(38) + 0.3, W(38, 'Get') - 0.1, 'red'), pin('X5', 'IN FRONT', W(38, 'Get'), t1, 'gold'), call('X4', '"HELP BEHIND!"', W(38, 'help'), t1)], maxv=1.12)
    item('caption', S(38), t1, text='4 · INTERIOR SEAL')
    t0, t1 = t1, chcut(8)
    clip('07-kick', t0, t1, 'p3', [(t0, m3['drive'] - 1.0), (W(39, 'help'), m3['help'] + 0.4), (W(39, 'next'), m3['kick']), (t1, m3['swing2'] + 0.4)],
         [key(t0, C_FRONT), key(W(39, 'next'), C_HALF), key(t1, C_HALF)], passes('p3', m3['drive'] - 0.5, 99, t0, t1, WHITE) +
         [ring('X2', t0 + 0.2, W(39, 'next'), GOLD, 1.0), ring('X4', W(39, 'help'), W(39, 'next'), GOLD, 1.05, True), ring('X3', W(39, 'next'), t1, GOLD, 1.05, True)],
         # V3 (owner 3:30): the helper is D4 (the big), not D5; D2 starts in HELP and rotates to protect the pass to O5
         [pin('X2', 'D2 · HELP POSITION', t0 + 0.2, W(39, 'help') - 0.1, 'gold'), pin('X4', 'THE HELP STOPS IT', W(39, 'help'), W(39, 'next') - 0.1, 'gold'),
          pin('X2', 'D2 ROTATES · PROTECTS 5', W(39, 'help') + 0.5, W(39, 'next') - 0.1, 'gold'), pin('X3', 'CLOSEOUT UNDER CONTROL', W(39, 'next'), t1, 'gold')], maxv=1.12)
    item('caption', S(39), t1, text='5 · DRIVE AND KICK')

    # =========================================================================================== CH8 COMMUNICATION
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'One defender, one threat')
    t1 = nxt(41)
    clip('08-card', t0, t1, 'talk-bad', [(t0, 0.0), (t1, 0.2)], drift(C_MID, t0, t1, 0.97, 2), [], [], maxv=0.2)
    t0, t1 = t1, nxt(42)
    clip('08-silent', t0, t1, 'talk-bad', [(t0, 0.0), (W(41, 'Two'), 1.4), (W(41, 'corner'), mtb['kick']), (t1, min(DUR['talk-bad'], mtb['shot_in'] + 0.5))],
         [key(t0, C_MID), key(t1, C_HALF)], passes('talk-bad', 0, 9, t0, t1, RED) + bad_on(['X4', 'X2'], W(41, 'Two'), t1) + [ring('O3', W(41, 'corner'), t1, RED, 1.05, True)],
         [pin('X2', 'TWO ON THE DRIVER', W(41, 'Two'), W(41, 'corner') - 0.1, 'red'), pin('O3', 'WIDE OPEN', W(41, 'corner'), t1, 'red')], maxv=1.12)
    item('verdict', S(41) - 0.1, S(41) + 1.4, kind='mistake', label='SILENT RECOVERY', hold=1.0)
    t0, t1 = t1, nxt(43)
    clip('08-call', t0, t1, 'talk', [(t0, 0.0), (W(42, 'I'), 1.4), (W(42, 'One'), mtk['out'] - 0.2), (t1, DUR['talk'])], [key(t0, C_MID), key(t1, C_HALF)],
         passes('talk', 0, 9, t0, t1, WHITE) + [ring('X4', W(42, 'I'), t1, GOLD, 1.05, True), ring('X2', W(42, 'You'), t1, GOLD, 1.05, True)],
         [call('X4', '"I HAVE BALL!"', W(42, 'I'), t1), call('X2', '"YOU HAVE CORNER!"', W(42, 'You'), t1)], maxv=1.12)
    item('verdict', S(42) - 0.1, S(42) + 1.4, kind='correct', label='ONE CALL', hold=1.0)
    item('caption', W(42, 'One'), t1 + 0.1, text='ONE DEFENDER, ONE THREAT')
    t0, t1 = t1, chcut(9)
    C_HALF_P2 = panel(C_HALF)
    clip('08-words', t0, t1, 'zone', [(t0, mz['p_wing']), (t1, DUR['zone'])], drift(C_HALF_P2, t0, t1, 0.97, 2), [], [], maxv=0.6)
    item('point', S(43) - 0.1, t1 + 0.1, heading='Agree on the words', items=[
        {'text': '"Ball!"', 'at': r3(W(43, 'ball,') - 0.05)}, {'text': '"Basket!"', 'at': r3(W(43, 'basket,') - 0.05)},
        {'text': '"Help!"', 'at': r3(W(43, 'help,') - 0.05)}, {'text': '"Switch!"', 'at': r3(W(43, 'switch,') - 0.05)}, {'text': '"Zone!"', 'at': r3(W(43, 'zone.') - 0.05)}])

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → the fix')
    #  line, bad play, bad event, bad caption, red rings, good play, good start, fix caption, gold rings, bad cam, good cam
    MI = [(45, 'mid-bad', mb['kick_c'] + 0.4, 'CHASING THE BROKEN PRESS', ['X1', 'X2'], 'mid', mm['push'] + 0.2, 'SPRINT TO THE PAINT', ['X5', 'X3'], C_MID, C_MID),
          (46, 'mid-slow', ms['kick_c'] + 0.4, 'TOO SLOW · RUNNER BEATS YOU', ['X3', 'X5'], 'mid', mm['middle_c'], 'RUN FIRST, LOOK SECOND', ['X5', 'X1'], C_FRONT, C_MID),
          (47, 'long-bad', mlb['layup_in'], 'NOBODY AT THE RIM', ['O5'], 'long', ml['long_c'] - 0.6, 'THE DEEPEST TAKES THE RIM', ['X4'], C_FRONT, C_FRONT),
          (48, 'man-own', mo['shot'] + 0.4, 'RUNNING TO HIS OWN MAN', ['X2'], 'man', mn['cross'] - 0.6, 'NEAREST OPEN MAN FIRST', ['X2'], C_FRONT, C_MID),
          (49, 'm-trailer', mtr['shot'] + 0.4, 'TRAILER IGNORED: OPEN THREE', ['O4'], 'p3', m3['swing'] + 0.4, 'LOOK OVER THE SHOULDER · CALL HIM', ['X5'], C_FRONT, C_FRONT),
          (50, 'mid-trap2', mt2['over_c'] + 0.2, 'SECOND TRAP, NO SUPPORT', ['X4', 'X3'], 'mid', mm['push'] + 0.6, 'NO SUPPORT, NO TRAP · CONTAIN', ['X4'], C_MID, C_MID),
          (51, 'talk-bad', mtb['shot'] + 0.4, 'SILENT · TWO ON ONE THREAT', ['X4', 'X2'], 'talk', 0.3, 'TALK ON EVERY CHANGE', ['X4', 'X2'], C_HALF, C_HALF)]
    for i, (k, bad, ev, txt, rb, good, pg, fix, rg, bc, gcm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.4) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, bad, [(cut['ch9'], 0.0), (a, 0.2)], drift(bc, cut['ch9'], a, 0.97, 2), maxv=0.2)
        b = nxt(k + 1) if k < 51 else chcut(10)
        gc = r3(W(k, 'Fix:') - 0.15)
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.05 * (gc - a))
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, push(bc, 0.97), 'linear')],
             passes(bad, 0, 99, a, gc, RED) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, gcm), key(b, push(gcm, 0.97), 'linear')],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE FIX', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · then the replay')
    t1 = nxt(53)
    clip('10-card', t0, t1, 'zone', [(t0, 0.0), (t1, 0.05)], drift(C_FULL, t0, t1, 0.97, 2), maxv=0.1)
    def game(n, k, play, p0, p1_, follow, fin_cam, rk, anchors, pins, ov, freeze=None):
        """possession n: line k starts the game-speed run (through the long pause), the replay plays under line rk"""
        st = nxt(k)
        gend = r3(S(rk) - 0.25)
        p1_ = min(DUR[play], p0 + (gend - st))           # GAME SPEED = real time (1.0x), from the first word of line k
        g_of = lambda pt: st + (pt - p0)
        clip(f'10-p{n}-live', st, gend, play, [(st, p0), (gend, p1_)],
             [key(st, follow[0][1])] + [key(g_of(pt), c) for pt, c in follow[1:] if g_of(pt) < gend - 0.5] + [key(gend, fin_cam)], [], [], maxv=1.0)
        item('badge', st + 0.3, gend, text=f'POSSESSION {n} · GAME SPEED')
        b = nxt(rk + 1)
        anchors = [(gend, anchors[0][1])] + anchors[1:] + [(b, min(DUR[play], anchors[-1][1] + 0.6))]
        cams = [key(gend, follow[0][1])] + [key(g, c) for g, c in ((g, c) for g, c in rcams(anchors, follow))] + [key(b, push(fin_cam, 0.97), 'linear')]
        scr = list(pins)
        if freeze:
            scr.append({'type': 'freeze', 'label': freeze[1], 'from': freeze[0][0], 'to': freeze[0][1]})
        clip(f'10-p{n}-replay', gend, b, play, anchors, cams, ov, scr, maxv=1.12)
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

    # possession 1: planned recovery into the 2-3 zone (freeze on the set zone)
    FOL1 = [(mz['push'], C_FULL), (mz['change'] - 1.0, C_MID), (mz['change'] + 1.2, C_HALF)]
    gfz = r3(W(54, 'offense') - 0.05)
    A1 = [(None, mz['change'] - 1.2), (W(54, 'crosses'), mz['change'] - 0.4), (W(54, 'Basket,'), mz['change'] + 0.3), (W(54, 'fill'), mz['change'] + 1.4),
          (gfz, mz['set'] + 0.2)]
    pins1 = [pin('O4', 'HALF COURT · PLANNED', W(54, 'crosses'), W(54, 'Basket,') - 0.1, 'gold'), pin('X5', 'BASKET', W(54, 'Basket,'), gfz, 'gold'),
             pin('X3', 'BALL', W(54, 'ball,'), gfz, 'gold'), pin('X4', 'FILL FROM THE BOTTOM UP', W(54, 'fill'), gfz, 'gold')]
    ov1 = [run('zone', x, mz['change'], mz['set'], W(54, 'fill'), gfz) for x in ('X4', 'X2', 'X1')] + [ring(x, gfz, 999, GOLD, 0.95) for x in DEF]
    game(1, 53, 'zone', mz['push'], 0, FOL1, C_HALF, 54, A1, pins1, ov1, ((gfz, r3(Ee(54) + 0.5)), 'SET 2-3 ZONE'))
    # possession 2: recovery into man-to-man (cross-match, switch)
    FOL2 = [(mn['middle'] - 0.5, C_FAR), (mn['push'] + 0.4, C_MID), (mn['slow'], C_FRONT)]
    A2 = [(None, mn['push']), (W(56, 'One'), mn['cross']), (W(56, 'stops.'), mn['stopped']), (W(56, 'switch'), mn['switch']), (W(56, 'home.'), mn['home'])]
    pins2 = [pin('X5', 'INSIDE OUT', S(56), W(56, 'One') - 0.1, 'gold'), pin('X2', 'CROSS-MATCH · HELD', W(56, 'One'), W(56, 'switch') - 0.1, 'gold'),
             call('X4', '"SWITCH!"', W(56, 'switch'), W(56, 'home.') - 0.1), pin('X2', 'HOME', W(56, 'home.'), 999, 'gold')]
    game(2, 55, 'man', mn['middle'] - 0.5, 0, FOL2, C_HALF, 56, A2, pins2, passes('man', 2.5, 99, None, None, WHITE) + [ring('X2', W(56, 'One'), 999, GOLD, 1.05, True)])
    # possession 3: emergency recovery against 3 on 2
    FOL3 = [(m32['middle'] - 0.3, C_FAR), (m32['push'] + 0.6, C_MID), (m32['push'] + 2.4, C_FRONT)]
    nb3, nl3 = numbers('3v2', 5.0, ['O2', 'O3', 'O5'], ['X4', 'X5'], S(57), W(58, 'Top'), '3 v 2', 'O2')
    A3 = [(None, m32['push'] + 1.6), (W(58, 'Top'), m32['push'] + 2.4), (W(58, 'bottom'), m32['wing']), (W(58, 'top', 1), m32['wing_c'] + 0.4), (W(58, 'trailers'), m32['trailers']),
          (W(58, 'Easy'), m32['back_c'])]
    pins3 = nl3 + [pin('X4', 'TOP STOPS', W(58, 'Top'), W(58, 'bottom') - 0.1, 'gold'), pin('X5', 'BOTTOM TAKES THE PASS', W(58, 'bottom'), 999, 'gold'),
                   pin('X4', 'TOP DROPS', W(58, 'top', 1), 999, 'gold'), pin('X3', 'TRAILERS ARRIVE', W(58, 'trailers'), 999, 'gold')]
    game(3, 57, '3v2', m32['middle'] - 0.3, 0, FOL3, C_FRONT, 58, A3, pins3, nb3 + passes('3v2', 2.5, 99, None, None, WHITE))
    item('caption', W(58, 'Easy'), nxt(59), text='EASY BASKET TAKEN AWAY')
    # possession 4: wrong, then right
    a, gr = nxt(59), r3(W(60, 'Right:') - 0.15)
    clip('10-p4-wrong', a, gr, 'mid-bad', [(a, mb['middle'] - 0.6), (W(60, 'two'), mb['push'] + 0.6), (W(60, 'empty.'), mb['kick_c']), (gr, mb['layup_in'] + 0.4)],
         [key(a, C_FAR), key(W(60, 'two'), C_MID), key(W(60, 'empty.'), C_FRONT), key(gr, C_FIN)],
         passes('mid-bad', 2.5, 99, a, gr, RED) + bad_on(['X1', 'X2'], W(60, 'two'), gr) + [space(0.0, 2.6, W(60, 'rim'), gr, 1.3, color=RED)],
         [pin('X2', 'CHASING THE BALL', W(60, 'two'), W(60, 'rim') - 0.1, 'red'), pin('O5', 'EMPTY RIM', W(60, 'rim'), gr, 'red')], maxv=1.12)
    item('badge', a + 0.2, gr, text='POSSESSION 4 · WRONG')
    item('verdict', W(60, 'Wrong:') - 0.1, W(60, 'Wrong:') + 1.3, kind='mistake', label='WRONG', hold=1.0)
    b = chcut_s = r3(S(61) - 0.2)
    clip('10-p4-right', gr, b, 'mid', [(gr, mm['middle'] - 0.3), (W(60, 'one', 1), mm['push'] + 0.8), (W(60, 'others'), mm['slow'] - 0.2), (b, mm['stopped'] + 0.6)],
         [key(gr, C_FAR), key(W(60, 'one', 1), C_MID), key(W(60, 'others'), C_FRONT), key(b, C_FRONT)],
         passes('mid', 2.5, 99, gr, b, GOLD) + [ring('X4', W(60, 'one'), b, GOLD, 1.05, True), ring('X5', W(60, 'one', 1), b, GOLD, 1.05, True)] +
         [run('mid', x, mm['change'], mm['stopped'], W(60, 'others'), b) for x in ('X1', 'X2', 'X3')],
         [pin('X4', 'STOPS THE BALL', W(60, 'one'), b, 'gold'), pin('X5', 'TAKES THE RIM', W(60, 'one', 1), b, 'gold'), call('X3', 'SPRINT · TALK', W(60, 'others'), b)], maxv=1.12)
    item('badge', gr + 0.2, b, text='POSSESSION 4 · RIGHT')
    item('verdict', gr + 0.02, gr + 1.3, kind='correct', label='RIGHT', hold=1.0)
    # summary + outro
    t0 = b
    cut['summary'] = t0
    cut['outro'] = r3(W(62, 'E2A') - 0.4)
    t1 = r3(S(62) - 0.15)
    C_HALF_P = panel(C_HALF)
    clip('10-summary', t0, t1, 'zone', [(t0, mz['set'] - 0.4), (t1, DUR['zone'])], [key(t0, C_HALF_P), key(t1, push(C_HALF_P, 0.97), 'linear')], maxv=1.0)
    item('summary', t0 + 0.1, t1 + 0.3, heading='FROM THE PRESS INTO HALF-COURT DEFENSE', items=[
        {'text': 'KNOW WHEN THE PRESS ENDS', 'at': r3(W(61, 'Know') - 0.1)}, {'text': 'PROTECT THE BASKET', 'at': r3(W(61, 'Protect') - 0.1)},
        {'text': 'STOP THE BALL', 'at': r3(W(61, 'Stop') - 0.1)}, {'text': 'FIND THE THREATS', 'at': r3(W(61, 'Find') - 0.1)},
        {'text': 'FILL SPOTS · TALK · ORGANIZE', 'at': r3(W(61, 'Fill') - 0.1)}])
    clip('10-two', t1, cut['outro'], 'mid', [(t1, mm['trap'] - 0.4), (cut['outro'], mm['middle_c'] + 0.4)], [key(t1, C_FAR), key(cut['outro'], C_MID, 'linear')], [], [], maxv=1.12)
    item('caption', S(62), cut['outro'] + 0.2, text='TWO SYSTEMS, ONE DEFENSE')
    clip('10-end', cut['outro'], END, 'zone', [(cut['outro'], DUR['zone'] - 0.01), (END, DUR['zone'])], [key(cut['outro'], C_OUT), key(END, C_OUT)], mk=False)
    item('outro', cut['outro'], END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch9'], off='OFFENSE 1–5 · ATTACKS LEFT TO RIGHT', **{'def': 'DEFENSE D1–D5 · 1-2-1-1 PRESS → HALF COURT'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (V2, as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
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

    ep = {'id': 'e2al-059-press-into-halfcourt', 'title': 'E2A LEARN 059 - The 1-2-1-1 Press Into Half-Court Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'FULL': C_FULL, 'FAR': C_FAR, 'MID': C_MID, 'FRONT': C_FRONT, 'HALF': C_HALF, 'FIN': C_FIN}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al059.fit.words.json'))
    ap.add_argument('--voice', default='e2al059/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # SYS-3 (V2, as E2AL-017 V2): a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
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
