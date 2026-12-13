#!/usr/bin/env python3
"""E2A LEARN 009 - Help Defense & Defensive Rotations (E2AL-009). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components.

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words. Until the ONE Nathaniel take
exists the edit runs on ESTIMATED word times (e2al009.est.words.json from _estwords.py, same pauses.json); with the take,
_voice.py writes e2al009.fit.words.json and the same generator re-anchors everything. No spoken chapter titles: each
chapter card sits in a >= 2.4 s pause before the chapter's first line (pauses.json).

Plays: plays.py (learn/lib/helpkit.py, mankit, pnr).

  python3 learn/episodes/E2AL-009/_gen-e2al009.py --out /tmp/e2al9/props.json --meta /tmp/e2al9/meta.json \
      [--words learn/episodes/E2AL-009/e2al009.fit.words.json --voice e2al009/mix.final.wav]
"""
import argparse, json, os, re, sys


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
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k.replace('e2al9-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Five-player responsibility', 'Ball, you, man', 'One pass away, two passes away', 'Help and recover', 'The low man',
            'Baseline-drive rotation', 'Middle-drive rotation', 'The X-out', 'Closeouts', 'Ten common mistakes', 'Three possessions']
FIRST = [1, 4, 7, 11, 16, 21, 27, 31, 36, 41, 51]          # first script line of each chapter
CARD = 2.35                                                # silent chapter card before the first line


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.6)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
CAM_WEAK = cam((-7.3, 3.0, -0.1, 8.2), pitch=40, safe=(0.05, 0.05, 0.13, 0.13))      # weak side: X-out, closeouts
CAM_WEAK_PANEL = cam((-7.3, 3.0, -0.1, 8.2), pitch=40, safe=(0.05, 0.36, 0.13, 0.13))
CAM_BALL = cam((-1.6, 7.3, -0.1, 8.8), pitch=40, safe=(0.05, 0.05, 0.13, 0.13))       # ball side: drives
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
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.5, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}
scr_ind = lambda fr, to, p='O5': {'type': 'screen', 'player': p, 'n': 1, 'flat': True, 'from': fr, 'to': to}


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def calls(k, hold=1.25, skip=()):
    """communication: every call of the play as a gold pin over the caller, in PLAY time"""
    return [ppin(c['player'], c['text'], c['t'], c['t'] + hold) for c in CALLS[k] if c['text'] not in skip]


def read_need(txt):
    """SYS-7 reading time: 3.3 words/s + 0.6 s"""
    return len(txt.replace('·', ' ').replace('→', ' ').split()) / 3.3 + 0.6


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS, LAG = [], [], {}, {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Playback speed is capped at maxv (the play lags
        rather than speeds up; lag is reported), play time is clamped to the play (freeze on the last frame).
        Overlays may carry pfrom / pto (PLAY times) instead of from / to."""
        if anchors[0][0] > t0 + 1e-6:
            anchors = [(t0, anchors[0][1])] + list(anchors)
        rm, lag, lagd = [], 0.0, []
        for g, p in anchors:
            g = min(max(g, t0), t1)
            p = min(max(p, 0.0), DUR[play])
            if rm:
                if g <= rm[-1][0] + 1e-3:
                    continue
                want = p
                p = max(p, rm[-1][1])
                p = min(p, rm[-1][1] + maxv * (g - rm[-1][0]))
                if want - p > 0.15:
                    lagd.append((round(g - t0, 2), round(want, 2), round(p, 2)))
                lag = max(lag, want - p)
                if p <= rm[-1][1]:
                    p = rm[-1][1] + 0.0001 * (g - rm[-1][0])
            rm.append([g, p])
        if rm[-1][0] < t1 - 1e-3:
            rm.append([t1, min(DUR[play], rm[-1][1] + 0.0001)])
        if lag > 0.15:
            LAG[sid] = [round(lag, 2), round(t1 - t0, 2)] + lagd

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

        def conv(lst, defaults=True):
            out = []
            for o in lst:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                o['from'] = o['from'] if o.get('from') is not None else t0
                o['to'] = o['to'] if o.get('to') is not None else t1
                o['from'], o['to'] = max(o['from'], t0), min(o['to'], t1)
                if o['to'] - o['from'] < 0.2:
                    continue
                o['from'], o['to'] = loc(o['from']), loc(o['to'])
                out.append(o)
            return out

        cams = cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv(ov), 'screen': conv(scr), 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def std(play, fr=None, to=None):
        out = markers(fr, to)
        sm = M[play].get('screen')
        if sm is not None:
            out.append({**scr_ind(None, None), 'pfrom': sm - 0.2, 'pto': sm + 0.9})
        return out

    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=11, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    # =========================================================================================== 00 INTRO
    t0, t1 = 0.0, cut['ch1']
    gH = W(0, 'How')
    clip('00-intro', t0, t1, 'pos1', [(t0, 0.0), (t1, 7.2)], [key(0, CAM_INTRO), key(gH - 0.3, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(gH - 0.5, t1) + calls('pos1'), maxv=0.72)
    item('intro', 0, gH - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  MAN-TO-MAN DEFENSE', title=['HELP DEFENSE', '& DEFENSIVE ROTATIONS'],
         sub='How five defenders protect the basket, stop penetration and recover together.', code='E2AL-009')
    item('point', gH + 0.05, t1 + 0.2, heading='Five defenders, one defense', items=[
        {'text': 'Protect the basket', 'at': r3(W(0, 'protect'))}, {'text': 'Stop penetration', 'at': r3(W(0, 'stop'))},
        {'text': 'Recover, together', 'at': r3(W(0, 'recover'))}])

    # =========================================================================================== CH1 FIVE-PLAYER RESPONSIBILITY
    card(1, 'Five players. One defense.')
    t0, t1 = cut['ch1'], r3(S(2) - 0.2)
    gO = W(1, 'One')
    clip('01-iso', t0, t1, 'iso', [(t0, 0.0), (gO - 0.4, 0.75), (W(1, 'nobody') + 0.4, 3.0), (t1, 4.6)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
         markers(t0, t1) + [cov(x, o, S(1), gO, WHITE) for x, o in zip(DEF, OFF)] + [route('O2', 0.8, 3.8, gO - 0.2, t1, GOLD),
                                                                                       space(0.0, 1.575, W(1, 'nobody'), t1, 1.25, RED)],
         [pin('X2', 'BEATEN', gO + 0.4, t1, 'red'), pin('X4', 'NO HELP', W(1, 'nobody'), t1, 'red')])
    item('caption', S(1), gO - 0.1, text='FIVE DEFENDERS · FIVE SEPARATE GAMES', tone='white')
    item('badge', gO, t1, text='NO HELP', tone='red')
    item('caption', W(1, 'nobody'), t1, text='NOBODY HELPS', tone='red')   # V4 C-009-5 S-READ: the narrated words

    t0, t1 = r3(S(2) - 0.2), cut['ch2']
    gL = W(3, 'low')
    clip('01-unit', t0, t1, 'base-rot', [(t0, 0.0), (gL - 1.0, 0.0), (gL + 0.2, 1.05), (W(3, 'talk') + 0.4, 3.0), (W(3, 'Five'), 3.9), (t1, 5.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('base-rot', t0, t1) + calls('base-rot') + [ring('X2', W(2, 'Pressure') - 0.1, gL - 0.3, GOLD, 1.0, True),
                                                       ring('X1', W(2, 'One') - 0.1, gL - 0.3, GOLD, 0.95), ring('X5', W(2, 'One') - 0.1, gL - 0.3, GOLD, 0.95),
                                                       band(['X3', 'X4'], W(2, 'help') - 0.1, gL - 0.3, WHITE, 0.2), space(0.0, 1.575, W(2, 'protects'), gL - 0.3, 1.1),
                                                       ring('X4', gL - 0.1, W(3, 'others') - 0.1, GOLD, 1.0, True), band(DEF, W(3, 'Five'), t1, GOLD, 0.14)],
         [pin('X2', 'ON THE BALL', W(2, 'Pressure'), gL - 0.3, 'gold'), pin('X1', 'GAP', W(2, 'One') + 0.1, gL - 0.3, 'gold'),
          pin('X5', 'GAP', W(2, 'One') + 0.25, gL - 0.3, 'gold'), pin('X3', 'HELP SIDE', W(2, 'help'), gL - 0.3, 'white'),
          pin('X4', 'LOW MAN', gL, W(3, 'others') - 0.1, 'gold')])
    item('badge', S(2) - 0.1, gL - 0.3, text='FREEZE')
    item('caption', S(2), gL - 0.3, text='NOW · A UNIT', sub='every defender has a job')   # V4 C-009-5 S-READ: headline = narrated words
    item('caption', W(3, 'others'), W(3, 'Five') - 0.1, text='ROTATE · AND TALK')
    item('caption', W(3, 'Five'), t1, text='FIVE PLAYERS · ONE DEFENSE', tone='white')

    # =========================================================================================== CH2 BALL, YOU, MAN
    card(2, 'See your man. See the ball.')
    t0, t1 = cut['ch2'], r3(W(6, 'Watch') - 0.2)
    clip('02-triangle', t0, t1, 'shell', [(t0, 1.95), (t1, 1.9501)], [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.95), 'linear')],
         markers(t0, t1) + [ring('X3', S(4), t1, GOLD, 1.0, True), ring('O3', W(4, 'man') - 0.1, t1, WHITE, 0.9), ring('O2', W(4, 'ball', 1) - 0.1, t1, WHITE, 0.9),
                            space(0.0, 1.575, W(4, 'basket') - 0.1, t1, 1.0), cov('X3', 'O2', S(5), t1, GOLD), cov('X3', 'O3', W(5, 'man') - 0.1, t1, GOLD),
                            ftext('BETWEEN MAN AND BASKET', -2.6, 3.75, W(5, 'between'), W(6, 'One') - 0.1, 0.42, GOLD)],
         [pin('X3', 'BALL · YOU · MAN', S(5), W(6, 'One') - 0.1, 'gold'), pin('X3', 'PISTOLS: BALL + MAN', W(6, 'One'), t1, 'gold')])
    item('point', S(4) - 0.1, t1 + 0.2, heading='Off the ball: see three things', items=[
        {'text': 'Your man', 'at': r3(W(4, 'Your'))}, {'text': 'The ball', 'at': r3(W(4, 'ball', 1) - 0.1)}, {'text': 'The basket', 'at': r3(W(4, 'basket') - 0.1)},
        {'text': 'Closer to the ball than your man', 'at': r3(W(5, 'Closer')), 'tone': 'white'},
        {'text': 'One hand to the ball, one to your man', 'at': r3(W(6, 'One')), 'tone': 'white'}])
    t0, t1 = r3(W(6, 'Watch') - 0.2), cut['ch3']
    clip('02-lanes', t0, t1, 'mid-commit', [(t0, 0.2), (W(6, 'lanes') + 0.3, 0.8), (W(6, 'dribble') + 0.3, 1.5), (t1, 2.0)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [space(3.55, 5.75, W(6, 'driving') - 0.1, t1, 0.85), space(5.4, 3.95, W(6, 'driving'), W(6, 'dribble'), 0.75, WHITE),
                            ring('X1', W(6, 'dribble'), t1, GOLD, 0.95), route('O2', 0.8, 1.75, W(6, 'lanes'), t1)],
         [pin('X1', 'SEES THE LANE', W(6, 'dribble'), t1, 'gold')])
    item('caption', t0 + 0.1, t1, text='WATCH THE DRIVING LANES', sub='not only the dribble')

    # =========================================================================================== CH3 ONE PASS / TWO PASSES AWAY
    card(3, 'Your position depends on the ball.')
    t0, t1 = cut['ch3'], r3(W(8, 'Some') - 0.2)
    gB = W(7, 'On')
    clip('03-onball', t0, t1, 'shell', [(t0, 0.0), (W(8, 'One') - 0.2, 0.95), (W(8, 'gap') + 0.3, 1.95), (t1, 1.9501)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('shell', W(8, 'One') - 0.3, W(8, 'gap') + 0.4, t_hi=1.1) + [ring('X1', gB, W(8, 'One') - 0.2, GOLD, 1.0, True),
                                                                                             space(1.25, 7.45, W(8, 'gap') - 0.1, t1, 0.75), space(5.7, 2.3, W(8, 'gap'), t1, 0.75)],
         [pin('X1', 'PRESSURE', gB + 0.2, W(8, 'One') - 0.2, 'gold'), pin('X1', 'GAP', W(8, 'gap'), t1, 'gold'), pin('X5', 'GAP', W(8, 'gap') + 0.1, t1, 'gold')])
    item('caption', gB, W(8, 'One') - 0.2, text='ON THE BALL: PRESSURE')
    item('caption', W(8, 'One'), t1, text='ONE PASS AWAY: IN THE GAP', sub='ready to stop the drive')
    t0, t1 = r3(W(8, 'Some') - 0.2), r3(S(9) - 0.2)
    clip('03-deny', t0, t1, 'deny', [(t0, 0.0), (t1, DUR['deny'])], [key(t0, CAM_LEFT), key(t1, CAM_LEFT)],
         markers(t0, t1) + [{'type': 'deny', 'player': 'X2', 'toward': E(5.25, 6.55), 'color': GOLD, 'from': W(8, 'hand') - 0.1, 'to': t1},
                            {'type': 'deny', 'player': 'X3', 'toward': E(-5.25, 6.55), 'color': GOLD, 'from': W(8, 'hand'), 'to': t1}],
         [pin('X2', 'DENY', W(8, 'deny') - 0.1, t1, 'gold'), pin('X3', 'DENY', W(8, 'deny'), t1, 'gold')])
    item('point', W(8, 'deny') - 0.2, t1 + 0.2, side='left', heading='Gap or deny?', items=[
        {'text': 'Gap: stop the drive', 'at': r3(W(8, 'deny') - 0.1), 'tone': 'white'}, {'text': 'Deny: a hand in the passing lane', 'at': r3(W(8, 'hand') - 0.1)},
        {'text': 'Your philosophy', 'at': r3(W(8, 'philosophy') - 0.05)}, {'text': 'The opponent', 'at': r3(W(8, 'opponent') - 0.05)},
        {'text': 'The scouting report', 'at': r3(W(8, 'scouting') - 0.05)}])
    t0, t1 = r3(S(9) - 0.2), r3(S(10) - 0.2)
    clip('03-help', t0, t1, 'shell', [(t0, 2.4), (t1, 2.4001)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + [band(['X3', 'X4'], W(9, 'help') - 0.1, t1, WHITE, 0.2), ftext('THIS SYSTEM: ONE FOOT IN THE PAINT', -1.2, 6.2, W(9, 'one'), t1, 0.36, GOLD),
                            ring('X4', W(9, 'lowest') - 0.1, t1, GOLD, 1.0, True), space(0.0, 1.575, W(9, 'low') - 0.1, t1, 0.9)],
         [pin('X3', 'HELP SIDE', W(9, 'help'), t1, 'white'), pin('X4', 'LOW MAN', W(9, 'low'), t1, 'gold')])
    item('caption', S(9), t1, text='TWO PASSES AWAY: HELP SIDE')
    t0, t1 = r3(S(10) - 0.2), cut['ch4']
    clip('03-move', t0, t1, 'shell', [(t0, 3.3), (W(10, 'all') + 0.2, 3.9), (W(10, 'air') + 0.3, 4.6), (t1, 5.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('shell', t0, t1, t_lo=3.6, t_hi=3.7) + [band(DEF, W(10, 'all') - 0.1, t1, GOLD, 0.14)] +
         [route(x, 3.67, 4.9, W(10, 'all') - 0.1, t1, WHITE, True) for x in DEF], maxv=0.7)
    item('badge', S(10), t1, text='SLOW MOTION')
    item('caption', S(10), t1, text='THE BALL MOVES · ALL FIVE MOVE', sub='while the pass is in the air')

    # =========================================================================================== CH4 HELP AND RECOVER
    card(4, 'Stunt or commit. Then recover.')
    t0, t1 = cut['ch4'], r3(S(12) - 0.2)
    gN = W(11, 'nearest')
    clip('04-beat', t0, t1, 'mid-stunt', [(t0, 0.3), (W(11, 'beats') + 0.4, 0.98), (t1, 0.9801)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [route('O2', 0.8, 1.75, W(11, 'beats') - 0.2, t1), ring('X1', gN - 0.1, t1, GOLD, 1.0, True)],
         [pin('X2', 'BEATEN', W(11, 'beats') + 0.2, gN - 0.1, 'red'), pin('X1', 'NEAREST HELPER', gN, t1, 'gold')])
    item('badge', gN - 0.2, t1, text='FREEZE')
    t0, t1 = r3(S(12) - 0.2), r3(S(13) - 0.2)
    clip('04-stunt', t0, t1, 'mid-stunt', [(t0, 0.98), (W(12, 'one') + 0.2, 1.1), (W(12, 'back') + 0.3, 1.9), (W(12, 'hesitates') + 0.2, 2.3),
                                           (W(12, 'returns') + 0.3, 3.3), (t1, 5.1)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + passes('mid-stunt', W(12, 'returns'), t1) + [route('X1', 1.0, 2.8, W(12, 'one') - 0.2, t1, GOLD, True)],
         [pin('X1', 'STUNT: ONE STEP IN', W(12, 'one'), W(12, 'driver') - 0.1, 'gold'), pin('O2', 'HESITATES', W(12, 'hesitates') - 0.1, W(12, 'recovers'), 'white'),
          pin('X2', 'RECOVERS', W(12, 'recovers') - 0.1, W(12, 'helper'), 'gold'), pin('X1', 'BACK TO HIS MAN', W(12, 'returns') - 0.1, t1, 'gold')])
    item('name', S(12) - 0.2, W(12, 'driver') - 0.1, text='STUNT', sub='Show help. Then get back.', kicker='TECHNIQUE')
    t0, t1 = r3(S(13) - 0.2), r3(S(14) - 0.2)
    clip('04-commit', t0, t1, 'mid-commit', [(t0, 0.6), (W(13, 'commits') + 0.1, 1.05), (W(13, 'stops') + 0.3, 2.0), (W(13, 'kickout') + 0.1, 2.55),
                                             (W(13, 'closes') + 0.4, 3.5), (t1, DUR['mid-commit'])], [key(t0, CAM_BALL), key(W(13, 'kickout') - 0.3, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-commit') + passes('mid-commit', W(13, 'kickout') - 0.3, t1) + [ring('X1', W(13, 'commits') - 0.1, t1, GOLD, 1.0, True),
                                                                                                    route('X1', 2.5, 3.9, W(13, 'kickout') - 0.2, t1, GOLD, True)],
         [pin('X1', 'STOPS THE BALL', W(13, 'stops') - 0.1, W(13, 'kickout') - 0.1, 'gold'), pin('X1', 'CLOSES OUT TO HIS MAN', W(13, 'closes') - 0.1, t1, 'gold')])
    item('name', S(13) - 0.2, W(13, 'stops') - 0.1, text='COMMIT', sub='Stop the ball. Recover on the pass.', kicker='TECHNIQUE')
    t0, t1 = r3(S(14) - 0.2), r3(S(15) - 0.2)
    clip('04-early', t0, t1, 'mid-early', [(t0, 0.0), (W(14, 'pass') + 0.1, 0.95), (W(14, 'open') + 0.2, 2.25), (t1, 3.8)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('mid-early', t0, t1, GOLD) + [ring('X1', t0 + 0.1, t1, RED, 1.0), ring('O1', W(14, 'open') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X1', 'TOO EARLY', S(14), W(14, 'open') - 0.2, 'red'), pin('O1', 'OPEN THREE', W(14, 'open'), t1, 'gold')])
    item('badge', S(14) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(14), t1, text='HELP TOO EARLY → THE PASS BEATS YOU', tone='red')
    t0, t1 = r3(S(15) - 0.2), cut['ch5']
    clip('04-late', t0, t1, 'mid-late', [(t0, 0.5), (W(15, 'late') + 0.2, 1.6), (W(15, 'lane') + 0.2, 2.6), (t1, 3.9)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [ring('X1', W(15, 'late') - 0.2, t1, RED, 1.0), space(2.0, 3.8, W(15, 'already'), t1, 0.95, RED), route('O2', 0.8, 2.6, t0, t1)],
         [pin('X1', 'TOO LATE', W(15, 'late'), t1, 'red')])
    item('badge', S(15) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(15), t1, text='HELP TOO LATE → ALREADY IN THE LANE', tone='red')

    # =========================================================================================== CH5 THE LOW MAN
    card(5, 'The last layer of the defense.')
    t0, t1 = cut['ch5'], r3(S(17) - 0.2)
    clip('05-who', t0, t1, 'shell', [(t0, 2.4), (t1, 2.4001)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
         markers(t0, t1) + [ring('X4', S(16), t1, GOLD, 1.05, True), space(0.0, 1.575, W(16, 'last') - 0.2, t1, 1.15), band(['X3', 'X4'], W(16, 'lowest'), W(16, 'last'), WHITE, 0.2)],
         [pin('X4', 'LOW MAN', S(16) + 0.1, t1, 'gold')])
    item('name', S(16) - 0.2, t1, text='THE LOW MAN', sub='Lowest weak-side defender · the last layer', kicker='ROLE')
    t0, t1 = r3(S(17) - 0.2), r3(S(18) - 0.2)
    clip('05-baseline', t0, t1, 'base-rot', [(t0, 0.5), (W(17, 'meets') + 0.2, 1.3), (t1, 2.2)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         std('base-rot', t0, t1) + calls('base-rot', skip=('GOT CORNER!', 'GOT WING!')) + [route('O2', 0.8, 2.6, t0, t1), route('X4', 1.05, 2.0, W(17, 'he') - 0.2, t1, GOLD, True),
                                                                                          ring('X4', W(17, 'he'), t1, GOLD, 1.0, True), space(0.0, 1.575, W(17, 'restricted') - 0.1, t1, 1.25, WHITE)],
         [pin('X4', 'MEETS THE BALL', W(17, 'meets') + 0.6, t1, 'gold')])
    item('caption', S(17), t1, text='BASELINE DRIVE: MEET IT BEFORE THE RESTRICTED AREA')
    t0, t1 = r3(S(18) - 0.2), r3(S(19) - 0.2)
    clip('05-middle', t0, t1, 'mid-deep', [(t0, 0.5), (W(18, 'holds') + 0.2, 1.15), (W(18, 'meets') + 0.3, 1.9), (t1, 2.6)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [route('O2', 0.8, 2.5, t0, t1), ring('X4', W(18, 'he') - 0.1, t1, GOLD, 1.0, True), space(0.0, 1.575, W(18, 'rim') - 0.2, W(18, 'meets'), 1.1)],
         [pin('X4', 'HOLDS THE RIM', W(18, 'holds'), W(18, 'meets') - 0.1, 'gold'), pin('X4', 'MEETS AT THE PAINT', W(18, 'meets'), t1, 'gold')])
    item('caption', S(18), t1, text='MIDDLE DRIVE: HOLD THE RIM · MEET AT THE PAINT')
    t0, t1 = r3(S(19) - 0.2), r3(S(20) - 0.2)
    clip('05-tag', t0, t1, 'pnr-tag', [(t0, 1.5), (W(19, 'tags') + 0.2, 2.75), (W(19, 'recover') + 0.3, 4.4), (t1, 5.0)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pnr-tag', t0, t1) + [route('O5', 2.7, 4.2, W(19, 'tags') - 0.4, t1), ring('X3', W(19, 'he') - 0.1, t1, GOLD, 1.0, True), cov('X3', 'O5', W(19, 'tags'), W(19, 'recover') + 0.3, GOLD)],
         [pin('X3', 'LOW MAN: TAG', W(19, 'tags') - 0.1, t1, 'gold'), pin('X5', 'RECOVERS', W(19, 'big'), t1, 'white')])
    item('caption', S(19), t1, text='PICK AND ROLL: TAG THE ROLLER', sub='so the big can recover', pos='top')  # V4 C-009-3: ball handler in the lower band
    t0, t1 = r3(S(20) - 0.2), cut['ch6']
    clip('05-rotate', t0, t1, 'mid-deep', [(t0, 1.2), (W(20, 'open'), 1.3), (W(20, 'rotates') + 0.3, 1.75), (W(20, 'early') + 0.3, 2.6), (t1, 2.9)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-deep') + [ring('O4', W(20, 'open') - 0.3, W(20, 'Another'), RED, 0.95),
                                                                                         route('X3', 1.35, 2.2, W(20, 'rotates') - 0.4, t1, GOLD, True)],
         [pin('O4', 'OPEN', W(20, 'open') - 0.2, W(20, 'Another'), 'red'), pin('X3', 'ROTATES DOWN', W(20, 'rotates'), W(20, 'calls') - 0.1, 'gold')])
    item('caption', S(20), t1, text='HE HELPS → ANOTHER DEFENDER ROTATES DOWN', sub='the low man calls it, early')

    # =========================================================================================== CH6 BASELINE-DRIVE ROTATION
    card(6, 'Five steps.')
    t0, t1 = cut['ch6'], cut['ch7']
    s1, s2, s3, s4, s5 = (W(22, 'One'), W(23, 'Two'), W(24, 'Three'), W(25, 'Four'), W(26, 'Five'))
    gBt, gC = W(26, 'beaten'), W(26, 'ballside')
    clip('06-steps', t0, t1, 'base-rot', [(t0, 0.0), (s1 + 0.2, 0.0), (W(22, 'baseline') + 0.3, 1.0), (s2, 1.02), (W(23, 'outside') + 0.2, 1.3), (s3, 1.32),
                                          (W(24, 'fills') + 0.3, 2.5), (s4, 2.6), (W(25, 'corner') + 0.2, 4.3), (s5, 4.3), (W(26, 'up') + 0.3, 4.9),
                                          (gBt + 0.6, 5.3), (W(26, 'shooter') + 0.3, 6.3), (t1, DUR['base-rot'])],
         [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         std('base-rot', t0, t1) + calls('base-rot') + passes('base-rot', s4, t1) + [
             route('O2', 0.8, 2.6, s1, t1), ring('X2', W(22, 'beats') - 0.1, s2, RED, 0.95),
             ring('X4', s2, s3, GOLD, 1.0, True), route('X4', 1.05, 2.0, s2, t1, GOLD, True), space(0.0, 1.575, W(23, 'restricted') - 0.2, s3, 1.25, WHITE),
             route('X3', 1.2, 2.4, s3, t1, WHITE, True), route('X1', 1.2, 2.4, W(24, 'top') - 0.2, t1, WHITE, True), ring('X3', s3, s4, GOLD, 0.95), ring('X1', W(24, 'top'), s4, GOLD, 0.95),
             route('X3', 2.85, 4.6, s5 - 0.2, t1, GOLD, True), route('X1', 3.0, 4.8, s5 - 0.2, t1, GOLD, True), route('X2', 3.0, 5.2, gBt - 0.2, t1, GOLD, True),
             ring('X5', gC - 0.2, t1, GOLD, 1.0, True)],
         [pin('X2', 'BEATEN', W(22, 'beats'), s2 - 0.1, 'red'), pin('X3', 'SINKS', W(24, 'sinks') - 0.1, s4 - 0.1, 'white'), pin('X1', 'FILLS', W(24, 'fills') - 0.1, s4 - 0.1, 'white'),
          pin('X2', 'SPRINTS TO THE TOP', gBt, gC - 0.1, 'gold'), pin('X5', 'STAYS ON HIS SHOOTER', gC, t1, 'gold')])
    item('point', s1 - 0.3, t1 + 0.2, heading='Baseline drive', items=[
        {'text': '1 · Beaten to the baseline', 'at': r3(s1)}, {'text': '2 · Low man meets the ball', 'at': r3(s2)},
        {'text': '3 · Weak side sinks, top fills', 'at': r3(s3)}, {'text': '4 · Kick-out to the corner', 'at': r3(s4)},
        {'text': '5 · Everyone rotates one up', 'at': r3(s5)}, {'text': 'Ball-side corner stays home', 'at': r3(gC), 'tone': 'white'}])

    # =========================================================================================== CH7 MIDDLE-DRIVE ROTATION
    card(7, 'Gap help, recover, rotate when deep.')
    t0, t1 = cut['ch7'], r3(S('29+1') - 0.2)
    clip('07-middle', t0, t1, 'mid-commit', [(t0, 0.0), (W(27, 'gap') + 0.3, 0.0), (W(28, 'steps') + 0.2, 1.05), (W(28, 'holds') + 0.2, 1.4), (W(28, 'sinks') + 0.3, 2.0),
                                             (W(29, 'kickout') + 0.1, 2.55), (W(29, 'short') + 0.4, 3.6), (W(29, 'Nobody'), 3.9), (t1, DUR['mid-commit'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-commit') + passes('mid-commit', W(29, 'kickout') - 0.3, t1) + [
             space(2.3, 6.4, W(27, 'help') - 0.1, W(28, 'steps'), 0.8), ring('X1', W(28, 'gap') - 0.1, t1, GOLD, 1.0, True), ring('X4', W(28, 'low') - 0.1, W(28, 'weak'), GOLD, 0.95),
             band(['X3', 'X4', 'X5'], W(28, 'weak') - 0.1, W(29, 'kickout'), WHITE, 0.18), route('X1', 2.5, 3.9, W(29, 'kickout') - 0.2, t1, GOLD, True),
             band(['X2', 'X3', 'X4', 'X5'], W(29, 'Nobody') - 0.1, t1, WHITE, 0.14)],
         [pin('X1', 'ALREADY IN THE GAP', W(27, 'help'), W(28, 'steps') - 0.1, 'gold'), pin('X4', 'HOLDS THE RIM', W(28, 'low'), W(28, 'weak') - 0.1, 'gold'),
          pin('X1', 'SHORT CLOSEOUT', W(29, 'short') - 0.1, W(29, 'Nobody') - 0.1, 'gold'), pin('X3', 'NO ROTATION', W(29, 'Nobody'), t1, 'white')])
    item('caption', S(27), W(28, 'steps') - 0.1, text='THE HELP IS ALREADY IN THE GAP')
    # V3 (audit 009-03): the drive beats the gap help and gets deep -> low man up, weak side rotates down, kick-out to the
    # weak side, controlled closeout, the next defender takes the next pass (play e2al9-mid-deep2)
    a, b = '29+1', '29+2'
    t0, t1 = r3(S(a) - 0.2), r3(S(30) - 0.2)
    clip('07-deep', t0, t1, 'mid-deep2', [(t0, 0.6), (W(a, 'beats') + 0.1, 1.15), (W(a, 'deep') + 0.1, 1.55), (W(a, 'steps') + 0.25, 1.95),
                                          (W(a, 'rotates') + 0.3, 2.45), (W(b, 'Now'), 2.75), (W(b, 'weak') + 0.25, 4.1), (W(b, 'nearest'), 4.35),
                                          (W(b, 'control') + 0.2, 5.15), (W(b, 'next', 1), 5.45), (t1, 6.9)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-deep2') + passes('mid-deep2', W(b, 'Now') - 0.3, t1) + [
             ring('X1', W(a, 'gap') - 0.1, W(a, 'deep') + 0.4, WHITE, 0.95), ring('X4', W(a, 'low') - 0.1, W(b, 'Now'), GOLD, 1.0, True),
             space(0.0, 1.575, W(a, 'protects') - 0.1, W(b, 'Now'), 1.1), route('X3', 1.45, 2.6, W(a, 'weak') - 0.2, W(b, 'nearest'), GOLD, True),
             ring('X3', W(b, 'nearest') - 0.1, W(b, 'next') - 0.1, GOLD, 1.0, True), route('X4', 3.05, 6.2, W(b, 'next') - 0.2, t1, GOLD, True),
             ring('X4', W(b, 'next') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X1', 'GAP HELP BEATEN', W(a, 'beats') + 0.1, W(a, 'low') - 0.1, 'white'), pin('X4', 'STEPS UP · PROTECTS THE RIM', W(a, 'low'), W(a, 'weak') - 0.1, 'gold'),
          pin('X3', 'ROTATES DOWN', W(a, 'weak'), W(b, 'nearest') - 0.1, 'gold'), pin('X3', 'CLOSEOUT UNDER CONTROL', W(b, 'nearest'), W(b, 'next') - 0.1, 'gold'),
          pin('X4', 'TAKES THE NEXT PASS', W(b, 'next'), t1, 'gold')])
    item('caption', S(a), W(b, 'Now') - 0.1, text='DEEP MIDDLE DRIVE: LOW MAN UP · WEAK SIDE ROTATES DOWN')
    item('caption', S(b), t1, text='KICK-OUT TO THE WEAK SIDE', sub='nearest closes out · next one takes the next pass')
    t0, t1 = r3(S(30) - 0.2), cut['ch8']
    clip('07-compare', t0, t1, 'mid-commit', [(t0, DUR['mid-commit']), (t1, DUR['mid-commit'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('diagram', t0, t1 + 0.3, heading='BASELINE VERSUS MIDDLE', panels=[
        {'play': 'base-rot', 't0': 0.6, 't1': 6.1, 'label': 'BASELINE DRIVE', 'sub': 'low man + a rotation', 'tone': 'gold', 'ring': ['X4'], 'trail': 1.6},
        {'play': 'mid-commit', 't0': 0.6, 't1': 4.4, 'label': 'MIDDLE DRIVE', 'sub': 'gap help + recovery · rotate if deep', 'tone': 'white', 'ring': ['X1'], 'trail': 1.6}])

    # =========================================================================================== CH8 THE X-OUT
    card(8, 'One defender, two shooters.')
    t0, t1 = cut['ch8'], r3(S(32) - 0.2)
    clip('08-exposed', t0, t1, 'xout', [(t0, 0.6), (W(31, 'exposed') + 0.2, 2.0), (t1, 2.05)], [key(t0, CAM_MAIN), key(t1, CAM_WEAK)],
         markers(t0, t1) + [ring('O3', W(31, 'two') - 0.1, t1, RED, 0.95), ring('O4', W(31, 'two') - 0.1, t1, RED, 0.95), ring('X3', W(31, 'one'), t1, GOLD, 1.0, True)],
         [pin('O3', 'EXPOSED', W(31, 'exposed'), t1, 'red'), pin('O4', 'EXPOSED', W(31, 'exposed') + 0.1, t1, 'red'), pin('X3', 'BETWEEN TWO', W(31, 'between'), t1, 'gold')])
    t0, t1 = r3(S(32) - 0.2), r3(S(34) - 0.2)
    gX = W(32, 'Xout')
    clip('08-xout', t0, t1, 'xout', [(t0, 2.05), (gX + 0.3, 2.55), (W(32, 'corner') + 0.3, 3.7), (W(32, 'wing') + 0.3, 4.45), (W(32, 'cross') + 0.2, 4.5),
                                      (W(33, 'top'), 4.55), (W(33, 'driver') + 0.3, 5.7), (t1, 6.2)], [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + calls('xout', skip=('BALL!',)) + passes('xout', gX, t1) + [route('X3', 2.85, 4.4, W(32, 'high') - 0.2, t1, GOLD, True),
                                                                                       route('X4', 3.15, 4.6, W(32, 'low') - 0.2, t1, GOLD, True),
                                                                                       ring('X1', W(33, 'top'), W(33, 'beaten'), GOLD, 0.95), ring('X2', W(33, 'beaten'), t1, GOLD, 0.95)],
         [pin('X3', 'HIGH → CORNER', W(32, 'high'), W(33, 'top') - 0.1, 'gold'), pin('X4', 'LOW → WING', W(32, 'low'), W(33, 'top') - 0.1, 'gold'),
          pin('X1', 'STAYS HOME', W(33, 'top') + 0.1, t1, 'white'), pin('X2', 'TAKES THE DRIVER', W(33, 'beaten'), t1, 'white')])
    item('name', S(32) - 0.2, W(32, 'high') - 0.1, text='X-OUT', sub='Two closeouts. Paths cross.', kicker='ROTATION')
    item('caption', W(32, 'Their'), W(33, 'top') - 0.1, text='THEIR PATHS CROSS')
    t0, t1 = r3(S(34) - 0.2), r3(S(35) - 0.2)
    clip('08-call', t0, t1, 'xout', [(t0, 2.1), (t1, 6.3)], [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + calls('xout', 1.6) + passes('xout', t0, t1) + [ring('X4', W(34, 'call') - 0.1, W(34, 'controlled'), GOLD, 1.0, True),
                                                                          ring('X3', W(34, 'controlled') - 0.1, t1, GOLD, 0.95)],
         [pin('X3', 'CONTROLLED', W(34, 'controlled'), t1, 'gold')], maxv=1.0)
    item('caption', S(34), t1, text='CALL IT BEFORE THE PASS', sub='then controlled closeouts')
    t0, t1 = r3(S(35) - 0.2), cut['ch9']
    clip('08-wrong', t0, t1, 'xout-wrong', [(t0, 2.4), (W(35, 'Both') + 0.2, 3.0), (W(35, 'corner') + 0.3, 4.6), (W(35, 'open'), 5.9), (t1, 7.4)],
         [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('xout-wrong', t0, t1, GOLD) + [ring('X3', W(35, 'Both') - 0.1, t1, RED, 0.95), ring('X4', W(35, 'Both') - 0.1, t1, RED, 0.95),
                                                                 cov('X3', 'X4', W(35, 'corner') - 0.2, W(35, 'open'), RED), ring('O3', W(35, 'wing') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X4', 'SAME PLAYER', W(35, 'Both'), W(35, 'wing') - 0.1, 'red'), pin('O3', 'OPEN', W(35, 'wing'), t1, 'gold')])
    item('badge', S(35) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(35), t1, text='BOTH TAKE THE CORNER → THE WING IS OPEN', tone='red')

    # =========================================================================================== CH9 CLOSEOUTS
    card(9, 'Arrive under control.')
    t0, t1 = cut['ch9'], r3(S(37) - 0.2)
    clip('09-arrive', t0, t1, 'close-good', [(t0, 0.0), (S(36), 0.3), (W(36, 'Contest') + 0.2, 2.05), (t1, 2.5)], [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('close-good', t0, t1, t_hi=1.0) + [ring('X3', S(36), t1, GOLD, 1.0, True), route('X3', 0.65, 2.0, S(36), t1, GOLD, True)],
         [pin('X3', 'CONTEST · STOP THE DRIVE', W(36, 'Contest'), t1, 'gold')])
    item('caption', S(36), t1, text='ARRIVING IS NOT ENOUGH')
    t0, t1 = r3(S(37) - 0.2), r3(S(38) - 0.2)
    clip('09-chop', t0, t1, 'close-good', [(t0, 0.6), (W(37, 'chop') + 0.2, 1.4), (W(37, 'Hand'), 1.85), (t1, 2.3)], [key(t0, CAM_WEAK_PANEL), key(t1, push(CAM_WEAK_PANEL, 0.93), 'linear')],
         markers(t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True)], [pin('X3', 'SPRINT', S(37), W(37, 'chop') - 0.1, 'gold'), pin('X3', 'CHOP', W(37, 'chop'), t1, 'gold')], maxv=0.62)
    item('badge', S(37) - 0.1, t1, text='SLOW MOTION')
    item('point', S(37) - 0.1, t1 + 0.1, heading='The closeout', items=[
        {'text': 'Sprint', 'at': r3(S(37))}, {'text': 'Chop your feet', 'at': r3(W(37, 'chop') - 0.1)}, {'text': 'Hand high', 'at': r3(W(37, 'Hand'))},
        {'text': 'Weight back', 'at': r3(W(37, 'weight'))}, {'text': 'Wide stance', 'at': r3(W(37, 'wide'))}])
    t0, t1 = r3(S(38) - 0.2), r3(S(39) - 0.2)
    clip('09-read', t0, t1, 'close-good', [(t0, 2.3), (t1, 2.3001)], [key(t0, CAM_WEAK_PANEL), key(t1, CAM_WEAK_PANEL)],
         markers(t0, t1) + [ring('O4', S(38), t1, WHITE, 0.95), ring('X3', S(38), t1, GOLD, 1.0)])
    item('point', S(38) - 0.1, t1 + 0.1, heading='Read the player', items=[
        {'text': 'Shooter: tight, high hand', 'at': r3(S(38))}, {'text': 'Driver: give space', 'at': r3(W(38, 'driver') - 0.1)},
        {'text': 'Take away his strong hand', 'at': r3(W(38, 'take') - 0.1), 'tone': 'white'}])
    t0, t1 = r3(S(39) - 0.2), r3(S(40) - 0.2)
    clip('09-bad', t0, t1, 'close-bad', [(t0, 1.3), (W(39, 'control') + 0.2, 2.1), (W(39, 'drives') + 0.3, 2.8), (W(39, 'next'), 3.9), (t1, 6.6)],
         [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('close-bad', t0, t1, GOLD) + [ring('X3', S(39), W(39, 'next'), RED, 1.0), ring('O3', W(39, 'next'), t1, GOLD, 1.0, True)],
         [pin('X3', 'OUT OF CONTROL', S(39) + 0.1, W(39, 'next') - 0.1, 'red'), pin('O3', 'OPEN', W(39, 'open') - 0.1, t1, 'gold')])
    item('badge', S(39) - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S(39), t1, text='OUT OF CONTROL → BEATEN · NEXT PASS OPEN', tone='red')
    t0, t1 = r3(S(40) - 0.2), cut['ch10']
    clip('09-good', t0, t1, 'close-good', [(t0, 1.0), (W(40, 'easy') + 0.2, 2.3), (W(40, 'passes') + 0.2, 3.35), (W(40, 'jump') + 0.4, 4.3), (t1, 4.8)],
         [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('close-good', t0, t1) + [ring('X3', t0 + 0.1, t1, GOLD, 1.0, True)],
         [pin('X3', 'NO EASY SHOT · NO STRAIGHT DRIVE', W(40, 'easy') - 0.1, W(40, 'When') - 0.1, 'gold'), pin('X3', 'JUMP TO THE BALL', W(40, 'jump') - 0.1, t1, 'gold')])
    item('badge', S(40) - 0.1, t1, text='CORRECT')

    # =========================================================================================== CH10 TEN MISTAKES
    card(10, 'Incorrect → correct')
    #     line corr-word  bad            key  label                        good          pg   fix                          rings          cam
    MI = [(41, 'See', 'm-ballwatch', 3.7, 'WATCHING ONLY THE BALL', 'm-ballwatch-ok', 0.3, 'SEE BALL AND MAN', ['X4'], CAM_MAIN),
          (42, 'Keep', 'm-drift', 3.9, 'LOSING YOUR MAN', 'mid-commit', 0.9, 'KEEP HIM IN YOUR VISION', ['X3'], CAM_MAIN),
          (43, 'Stay', 'm-cornerhelp', 3.8, 'HELPING OFF A SHOOTER', 'base-rot', 0.9, 'STAY HOME', ['X5'], CAM_BALL),
          (44, 'Stop', 'mid-late', 2.6, 'HELPING TOO LATE', 'mid-commit', 0.8, 'STOP THE BALL EARLY', ['X1'], CAM_BALL),
          (45, 'Call', 'xout-wrong', 5.8, 'TWO DEFENDERS · ONE PLAYER', 'xout', 2.5, 'CALL IT · SPLIT THE WORK', ['X3', 'X4'], CAM_WEAK),
          (46, 'There', 'iso', 3.8, 'AN EMPTY RIM', 'base-rot', 0.8, 'ALWAYS A LOW MAN', ['X4'], CAM_MAIN),
          (47, 'Talk', 'xout-wrong', 4.4, 'SILENCE', 'base-rot', 2.6, 'TALK ON EVERY ROTATION', ['X3', 'X1'], CAM_MAIN),
          (48, 'Chop', 'close-bad', 2.9, 'CLOSING OUT WITHOUT BALANCE', 'close-good', 1.0, 'CHOP YOUR FEET', ['X3'], CAM_WEAK),
          (49, 'When', 'm-static', 6.6, 'A STATIC WEAK SIDE', 'shell', 3.4, 'THE BALL MOVES · YOU MOVE', [], CAM_MAIN),
          (50, 'Help', 'm-norecover', 3.8, 'HELPING AND STAYING THERE', 'mid-commit', 2.1, 'HELP, THEN RECOVER', ['X1'], CAM_MAIN)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch10'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 50 else cut['ch11']
        gv = r3(W(k, cw) - 0.2)                 # the correction word
        va = max(a, S(k) - 0.2)
        # V4 C-009-5 (S-READ): the red mistake card is readable for >= 1.5 s: it appears with the MISTAKE stamp and, when the
        # narration is quicker, the mistake clip runs on up to 0.85 s into the correction phrase
        gc = r3(max(gv, va + 0.02 + max(1.5, read_need(txt))))
        pb = max(0.0, kt - (gv - 0.25 - max(a, S(k) - 0.3)))
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gv - 0.25, kt), (gc, min(DUR[bad], kt + 0.25 + (gc - gv)))], [key(a, cm), key(gc, cm)],
             std(bad, a, gc) + passes(bad, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg])
        gb = min(DUR[good], pg + (b - gc))
        good_ov = std(good, gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg] + calls(good)
        if good == 'shell':
            good_ov += [band(DEF, gc + 0.1, b, GOLD, 0.14)] + [route(x, 3.67, 4.9, gc, b, WHITE, True) for x in DEF]
        clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cm), key(b, cm)], good_ov)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.02, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH11 THREE POSSESSIONS + SUMMARY
    card(11, 'Game speed. Then slowly.')
    POS = [(51, 'pos1', 'POSSESSION 1', 'Middle drive · help and recover'), (54, 'pos2', 'POSSESSION 2', 'Baseline drive · low man · X-out'),
           (56, 'pos3', 'POSSESSION 3', 'Pick and roll · tag · extra pass')]
    for j, (k, play, head, sub) in enumerate(POS):
        a = cut['ch11'] if j == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2)
        g0 = max(a + 0.2, Ee(k) - 0.4)
        clip(f'11-p{j + 1}-game', a, b, play, [(a, 0.0), (g0, 0.0), (b, DUR[play])], [key(a, CAM_MAIN), key(b, CAM_MAIN)], std(play, a, b), maxv=1.1)
        item('name', max(a + CARD, S(k) - 0.1), b - 0.2, text=head, sub=sub, kicker='5 ON 5')
        item('badge', g0, b, text='GAME SPEED')
    # possession 1 analysis + the incorrect version
    t0, t1 = r3(S(52) - 0.2), r3(S(53) - 0.2)
    clip('11-p1-slow', t0, t1, 'pos1', [(t0, 1.9), (W(52, 'gap') + 0.1, 2.6), (W(52, 'stops') + 0.3, 3.5), (W(52, 'recovers') + 0.3, 4.6),
                                        (W(52, 'controlled') + 0.3, 6.5), (W(52, 'No'), 7.0), (t1, 8.3)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pos1', t0, t1) + calls('pos1') + passes('pos1', t0, t1) + [ring('X1', W(52, 'gap') - 0.1, W(52, 'controlled') - 0.1, GOLD, 1.0, True),
                                                                          ring('X3', W(52, 'controlled') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X1', 'STOPS THE DRIVE', W(52, 'stops') - 0.1, W(52, 'recovers') - 0.1, 'gold'), pin('X1', 'RECOVERS', W(52, 'recovers'), W(52, 'controlled') - 0.2, 'gold'),
          pin('X3', 'CONTROLLED CLOSEOUT', W(52, 'controlled'), t1, 'gold')])
    item('badge', S(52) - 0.1, t1, text='REPLAY · ANALYSIS')
    item('caption', W(52, 'No'), t1, text='NO GOOD SHOT')
    t0, t1 = r3(S(53) - 0.2), r3(S(54) - 0.2)
    clip('11-p1-wrong', t0, t1, 'm-norecover', [(t0, 0.7), (W(53, 'stays') + 0.2, 2.2), (W(53, 'open'), 3.7), (t1, 5.6)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('m-norecover', t0, t1, GOLD) + [ring('X1', W(53, 'helper') - 0.1, t1, RED, 1.0), ring('O1', W(53, 'shooter') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X1', 'STAYS IN THE PAINT', W(53, 'stays'), t1, 'red'), pin('O1', 'OPEN', W(53, 'open'), t1, 'gold')])
    item('badge', S(53) - 0.1, t1, text='INCORRECT', tone='red')
    item('caption', S(53), t1, text='THE HELPER STAYS → THE SHOOTER IS OPEN', tone='red')
    # possession 2 analysis
    t0, t1 = r3(S(55) - 0.2), r3(S(56) - 0.2)
    clip('11-p2-slow', t0, t1, 'pos2', [(t0, 2.4), (W(55, 'low') + 0.2, 2.9), (W(55, 'meets') + 0.3, 3.4), (W(55, 'Xouts') + 0.4, 5.3), (W(55, 'covered') + 0.3, 7.0),
                                        (t1, 8.0)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pos2', t0, t1) + calls('pos2') + passes('pos2', t0, t1) + [ring('X4', W(55, 'low') - 0.1, W(55, 'Xouts') - 0.2, GOLD, 1.0, True),
                                                                         route('X3', 4.55, 6.1, W(55, 'defense') - 0.2, t1, GOLD, True), route('X4', 4.85, 6.3, W(55, 'defense') - 0.2, t1, GOLD, True),
                                                                         ring('O3', W(55, 'Both') - 0.1, t1, WHITE, 0.95), ring('O4', W(55, 'Both') - 0.1, t1, WHITE, 0.95)],
         [pin('X4', 'LOW MAN', W(55, 'low'), W(55, 'Xouts') - 0.2, 'gold'), pin('X3', 'X-OUT', W(55, 'Xouts'), W(55, 'Both') - 0.1, 'gold')])
    item('badge', S(55) - 0.1, t1, text='REPLAY · ANALYSIS')
    item('caption', W(55, 'Both'), t1, text='BOTH SHOOTERS COVERED')
    # possession 3 analysis
    t0, t1 = r3(S(57) - 0.2), r3(S(58) - 0.2)
    clip('11-p3-slow', t0, t1, 'pos3', [(t0, 1.7), (W(57, 'tags') + 0.3, 2.95), (W(57, 'recovers') + 0.3, 4.2), (W(57, 'Kickout') + 0.3, 4.8), (W(57, 'Extra') + 0.2, 6.4), (W(57, 'controlled') + 0.3, 7.7), (t1, DUR['pos3'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pos3', t0, t1) + passes('pos3', t0, t1) + [ring('X3', W(57, 'low') - 0.1, W(57, 'Extra') - 0.2, GOLD, 1.0, True), cov('X3', 'O5', W(57, 'tags'), W(57, 'Kickout') - 0.2, GOLD), ring('X5', W(57, 'big') - 0.1, W(57, 'Kickout'), GOLD, 0.95),
                                                         ring('X3', W(57, 'controlled') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X3', 'TAGS THE ROLLER', W(57, 'tags') - 0.1, W(57, 'big') - 0.1, 'gold'), pin('X5', 'RECOVERS', W(57, 'big'), W(57, 'Kickout'), 'white'), pin('O3', 'EXTRA PASS', W(57, 'Extra'), W(57, 'controlled') - 0.1, 'white'), pin('X3', 'CONTROLLED CLOSEOUT', W(57, 'controlled'), t1, 'gold')])
    item('badge', S(57) - 0.1, t1, text='REPLAY · ANALYSIS')
    # summary: seven principles
    cut['summary'] = r3(S(58) - 0.2)
    cut['outro'] = r3(W(59, 'More') - 0.4)
    t0, t1 = cut['summary'], cut['outro']
    clip('11-summary', t0, t1, 'pos1', [(t0, 1.4), (t1, 7.6)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std('pos1', t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='SEVEN PRINCIPLES', items=[
        {'text': 'SEE THE BALL AND YOUR MAN', 'at': r3(W(58, 'See') - 0.1)}, {'text': 'PROTECT THE BASKET', 'at': r3(W(58, 'Protect') - 0.1)},
        {'text': 'HELP WITH PURPOSE', 'at': r3(W(58, 'Help') - 0.1)}, {'text': 'ROTATE TOGETHER', 'at': r3(W(58, 'Rotate') - 0.1)},
        {'text': 'COMMUNICATE', 'at': r3(W(58, 'Communicate') - 0.1)}, {'text': 'RECOVER UNDER CONTROL', 'at': r3(W(58, 'Recover') - 0.1)},
        {'text': 'FINISH THE POSSESSION', 'at': r3(W(58, 'Finish') - 0.1)}])
    clip('12-end', t1, END, 'pos1', [(t1, 7.6), (END, 7.6001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, 12)]
    for n in range(1, 12):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < 11 else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', gH + 0.4, cut['outro'])
    item('progress', gH, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # V4 SYS-7 (13 Dec): captions / key-point panels stay up words/3.3 + 0.6 s; 'from' (voice anchor) never moves, 'to' grows
    # up to the next item of the same type. SYS-4 (project-wide choice): bottom captions sit at bottom 112 (legend box ends at ~102 px).
    for it in learn:
        if it['type'] not in ('caption', 'point'):
            continue
        txt = (it.get('text', '') + ' ' + it.get('sub', '')) if it['type'] == 'caption' else it['heading'] + ' ' + ' '.join(x['text'] for x in it['items'])
        nxt = min([o['from'] for o in learn if o['type'] == it['type'] and o['from'] > it['from'] + 1e-6] + [END])
        if it['to'] - it['from'] < read_need(txt):
            it['to'] = r3(min(it['from'] + read_need(txt), max(it['to'], nxt - 0.02)))
        if it['type'] == 'caption' and it.get('pos') != 'top':
            it['bottom'] = 112
    shots.sort(key=lambda sh: sh['at'])        # the engine expects shots in time order (possession loop adds game clips first)
    ep = {'id': 'e2al-009-help-defense-rotations', 'title': 'E2A LEARN 009 - Help Defense & Defensive Rotations', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 12)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'WEAK': CAM_WEAK, 'BALL': CAM_BALL, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    _fit = os.path.join(D, 'e2al009.fit.words.json')
    ap.add_argument('--words', default=_fit if os.path.exists(_fit) else os.path.join(D, 'e2al009.est.words.json'))
    ap.add_argument('--voice', default='e2al009/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
