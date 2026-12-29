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
CHAPTERS = ['Five-player responsibility', 'Ball, you, man', 'One pass away, two passes away', 'Stunt and help', 'The low man',
            'Baseline-drive rotation', 'Middle-drive rotation', 'The X-out', 'Closeouts', 'Ten common mistakes', 'Three possessions']
FIRST = ['iso', 'see', 'onball', 'beat', 'lmwho', 'b0', 'm1', 'x1', 'c1', 'e1', 'p1']   # first script line (key) of each chapter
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
def build(words, voice, music=None, script='script.json'):
    SC = json.load(open(os.path.join(D, script)))
    V9 = SC.get('version') in ('V9', 'V10')
    V10 = V9 and os.environ.get('E2AL009_V10') == '1'     # V10 (owner 29 Dec): possession 3 low man; same audio and script as V9
    KEYS = SC['keys']                                   # V6: every script line has a key (mk_script.py)
    L = {KEYS[k]: [w for w in words if w['line'] == k] for k in range(len(SC['lines']))}
    NEXT = {KEYS[k]: KEYS[k + 1] for k in range(len(KEYS) - 1)}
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
    gH = W('intro', 'How')
    # V9 (owner 28 Dec): the first example (0:00-0:35) is kept exactly as in V8: frozen V8 plays
    P_IN, P_UN = ('v8-pos1', 'v8-base-rot') if V9 else ('pos1', 'base-rot')
    clip('00-intro', t0, t1, P_IN, [(t0, 0.0), (t1, 7.2)], [key(0, CAM_INTRO), key(gH - 0.3, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(gH - 0.5, t1) + calls(P_IN), maxv=0.72)
    item('intro', 0, gH - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  MAN-TO-MAN DEFENSE', title=['HELP DEFENSE', '& DEFENSIVE ROTATIONS'],
         sub='How five defenders protect the basket, stop penetration and recover together.', code='E2AL-009')
    item('point', gH + 0.05, t1 + 0.2, heading='Five defenders, one defense', items=[
        {'text': 'Protect the basket', 'at': r3(W('intro', 'protect'))}, {'text': 'Stop penetration', 'at': r3(W('intro', 'stop'))},
        {'text': 'Recover, together', 'at': r3(W('intro', 'recover'))}])

    # =========================================================================================== CH1 FIVE-PLAYER RESPONSIBILITY
    card(1, 'Five players. One defense.')
    t0, t1 = cut['ch1'], r3(S('unit') - 0.2)
    gO = W('iso', 'One')
    clip('01-iso', t0, t1, 'iso', [(t0, 0.0), (gO - 0.4, 0.75), (W('iso', 'nobody') + 0.4, 3.0), (t1, 4.6)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
         markers(t0, t1) + [cov(x, o, S('iso'), gO, WHITE) for x, o in zip(DEF, OFF)] + [route('O2', 0.8, 3.8, gO - 0.2, t1, GOLD),
                                                                                       space(0.0, 1.575, W('iso', 'nobody'), t1, 1.25, RED)],
         [pin('X2', 'BEATEN', gO + 0.4, t1, 'red'), pin('X4', 'NO HELP', W('iso', 'nobody'), t1, 'red')])
    item('caption', S('iso'), gO - 0.1, text='FIVE DEFENDERS · FIVE SEPARATE GAMES', tone='white')
    item('badge', gO, t1, text='NO HELP', tone='red')
    item('caption', W('iso', 'nobody'), t1, text='NOBODY HELPS', tone='red')   # V4 C-009-5 S-READ: the narrated words

    t0, t1 = r3(S('unit') - 0.2), cut['ch2']
    gL = W('unit2', 'low')
    clip('01-unit', t0, t1, P_UN, [(t0, 0.0), (gL - 1.0, 0.0), (gL + 0.2, 1.05), (W('unit2', 'talk') + 0.4, 3.0), (W('unit2', 'Five'), 3.9), (t1, 5.2)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std(P_UN, t0, t1) + calls(P_UN) + [ring('X2', W('unit', 'Pressure') - 0.1, gL - 0.3, GOLD, 1.0, True),
                                                       ring('X1', W('unit', 'One') - 0.1, gL - 0.3, GOLD, 0.95), ring('X5', W('unit', 'One') - 0.1, gL - 0.3, GOLD, 0.95),
                                                       band(['X3', 'X4'], W('unit', 'help') - 0.1, gL - 0.3, WHITE, 0.2), space(0.0, 1.575, W('unit', 'protects'), gL - 0.3, 1.1),
                                                       ring('X4', gL - 0.1, W('unit2', 'others') - 0.1, GOLD, 1.0, True), band(DEF, W('unit2', 'Five'), t1, GOLD, 0.14)],
         [pin('X2', 'ON THE BALL', W('unit', 'Pressure'), gL - 0.3, 'gold'), pin('X1', 'GAP', W('unit', 'One') + 0.1, gL - 0.3, 'gold'),
          pin('X5', 'GAP', W('unit', 'One') + 0.25, gL - 0.3, 'gold'), pin('X3', 'HELP SIDE', W('unit', 'help'), gL - 0.3, 'white'),
          pin('X4', 'LOW MAN', gL, W('unit2', 'others') - 0.1, 'gold')])
    item('badge', S('unit') - 0.1, gL - 0.3, text='FREEZE')
    item('caption', S('unit'), gL - 0.3, text='NOW · A UNIT', sub='every defender has a job')   # V4 C-009-5 S-READ: headline = narrated words
    item('caption', W('unit2', 'others'), W('unit2', 'Five') - 0.1, text='ROTATE · AND TALK')
    item('caption', W('unit2', 'Five'), t1, text='FIVE PLAYERS · ONE DEFENSE', tone='white')

    # =========================================================================================== CH2 BALL, YOU, MAN
    card(2, 'See your man. See the ball.')
    t0, t1 = cut['ch2'], r3(W('pistols', 'Watch') - 0.2)
    clip('02-triangle', t0, t1, 'shell', [(t0, 1.95), (t1, 1.9501)], [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.95), 'linear')],
         markers(t0, t1) + [ring('X3', S('see'), t1, GOLD, 1.0, True), ring('O3', W('see', 'man') - 0.1, t1, WHITE, 0.9), ring('O2', W('see', 'ball', 1) - 0.1, t1, WHITE, 0.9),
                            space(0.0, 1.575, W('see', 'basket') - 0.1, t1, 1.0), cov('X3', 'O2', S('byu'), t1, GOLD), cov('X3', 'O3', W('byu', 'man') - 0.1, t1, GOLD),
                            ftext('BETWEEN MAN AND BASKET', -2.6, 3.75, W('byu', 'between'), W('pistols', 'One') - 0.1, 0.42, GOLD)],
         [pin('X3', 'BALL · YOU · MAN', S('byu'), W('pistols', 'One') - 0.1, 'gold'), pin('X3', 'PISTOLS: BALL + MAN', W('pistols', 'One'), t1, 'gold')])
    item('point', S('see') - 0.1, t1 + 0.2, heading='Off the ball: see three things', items=[
        {'text': 'Your man', 'at': r3(W('see', 'Your'))}, {'text': 'The ball', 'at': r3(W('see', 'ball', 1) - 0.1)}, {'text': 'The basket', 'at': r3(W('see', 'basket') - 0.1)},
        {'text': 'Closer to the ball than your man', 'at': r3(W('byu', 'Closer')), 'tone': 'white'},
        {'text': 'One hand to the ball, one to your man', 'at': r3(W('pistols', 'One')), 'tone': 'white'}])
    t0, t1 = r3(W('pistols', 'Watch') - 0.2), cut['ch3']
    clip('02-lanes', t0, t1, 'mid-low', [(t0, 0.2), (W('pistols', 'lanes') + 0.3, 0.8), (W('pistols', 'dribble') + 0.3, 1.5), (t1, 2.0)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [space(3.55, 5.75, W('pistols', 'driving') - 0.1, t1, 0.85), space(5.4, 3.95, W('pistols', 'driving'), W('pistols', 'dribble'), 0.75, WHITE),
                            ring('X1', W('pistols', 'dribble'), t1, GOLD, 0.95), route('O2', 0.8, 1.75, W('pistols', 'lanes'), t1)],
         [pin('X1', 'SEES THE LANE', W('pistols', 'dribble'), t1, 'gold')])
    item('caption', t0 + 0.1, t1, text='WATCH THE DRIVING LANES', sub='not only the dribble')

    # =========================================================================================== CH3 ONE PASS / TWO PASSES AWAY
    card(3, 'Your position depends on the ball.')
    t0, t1 = cut['ch3'], r3(W('gap', 'Some') - 0.2)
    gB = W('onball', 'On')
    clip('03-onball', t0, t1, 'shell', [(t0, 0.0), (W('gap', 'One') - 0.2, 0.95), (W('gap', 'gap') + 0.3, 1.95), (t1, 1.9501)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('shell', W('gap', 'One') - 0.3, W('gap', 'gap') + 0.4, t_hi=1.1) + [ring('X1', gB, W('gap', 'One') - 0.2, GOLD, 1.0, True),
                                                                                             space(1.25, 7.45, W('gap', 'gap') - 0.1, t1, 0.75), space(5.7, 2.3, W('gap', 'gap'), t1, 0.75)],
         [pin('X1', 'PRESSURE', gB + 0.2, W('gap', 'One') - 0.2, 'gold'), pin('X1', 'GAP', W('gap', 'gap'), t1, 'gold'), pin('X5', 'GAP', W('gap', 'gap') + 0.1, t1, 'gold')])
    item('caption', gB, W('gap', 'One') - 0.2, text='ON THE BALL: PRESSURE')
    item('caption', W('gap', 'One'), t1, text='ONE PASS AWAY: IN THE GAP', sub='ready to stunt at the drive')
    t0, t1 = r3(W('gap', 'Some') - 0.2), r3(S('helpside') - 0.2)
    clip('03-deny', t0, t1, 'deny', [(t0, 0.0), (t1, DUR['deny'])], [key(t0, CAM_LEFT), key(t1, CAM_LEFT)],
         markers(t0, t1) + [{'type': 'deny', 'player': 'X2', 'toward': E(5.25, 6.55), 'color': GOLD, 'from': W('gap', 'hand') - 0.1, 'to': t1},
                            {'type': 'deny', 'player': 'X3', 'toward': E(-5.25, 6.55), 'color': GOLD, 'from': W('gap', 'hand'), 'to': t1}],
         [pin('X2', 'DENY', W('gap', 'deny') - 0.1, t1, 'gold'), pin('X3', 'DENY', W('gap', 'deny'), t1, 'gold')])
    item('point', W('gap', 'deny') - 0.2, t1 + 0.2, side='left', heading='Gap or deny?', items=[
        {'text': 'Gap: stunt at the drive', 'at': r3(W('gap', 'deny') - 0.1), 'tone': 'white'}, {'text': 'Deny: a hand in the passing lane', 'at': r3(W('gap', 'hand') - 0.1)},
        {'text': 'Your philosophy', 'at': r3(W('gap', 'philosophy') - 0.05)}, {'text': 'The opponent', 'at': r3(W('gap', 'opponent') - 0.05)},
        {'text': 'The scouting report', 'at': r3(W('gap', 'scouting') - 0.05)}])
    t0, t1 = r3(S('helpside') - 0.2), r3(S('move') - 0.2)
    clip('03-help', t0, t1, 'shell', [(t0, 2.4), (t1, 2.4001)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + [band(['X3', 'X4'], W('helpside', 'help') - 0.1, t1, WHITE, 0.2), ftext('THIS SYSTEM: ONE FOOT IN THE PAINT', -1.2, 6.2, W('helpside', 'one'), t1, 0.36, GOLD),
                            ring('X4', W('helpside', 'lowest') - 0.1, t1, GOLD, 1.0, True), space(0.0, 1.575, W('helpside', 'low') - 0.1, t1, 0.9)],
         [pin('X3', 'HELP SIDE', W('helpside', 'help'), t1, 'white'), pin('X4', 'LOW MAN', W('helpside', 'low'), t1, 'gold')])
    item('caption', S('helpside'), t1, text='TWO PASSES AWAY: HELP SIDE')
    t0, t1 = r3(S('move') - 0.2), cut['ch4']
    clip('03-move', t0, t1, 'shell', [(t0, 3.3), (W('move', 'all') + 0.2, 3.9), (W('move', 'air') + 0.3, 4.6), (t1, 5.2)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('shell', t0, t1, t_lo=3.6, t_hi=3.7) + [band(DEF, W('move', 'all') - 0.1, t1, GOLD, 0.14)] +
         [route(x, 3.67, 4.9, W('move', 'all') - 0.1, t1, WHITE, True) for x in DEF], maxv=0.7)
    item('badge', S('move'), t1, text='SLOW MOTION')
    item('caption', S('move'), t1, text='THE BALL MOVES · ALL FIVE MOVE', sub='while the pass is in the air')

    # =========================================================================================== CH4 STUNT AND HELP (V6)
    # V6 owner rule: the nearest defender only STUNTS and recovers; the FULL help is the low man's, before the restricted area
    card(4, 'The stunt shows. The low man helps.')
    t0, t1 = cut['ch4'], r3(S('stunt') - 0.2)
    gN = W('beat', 'nearest')
    clip('04-beat', t0, t1, 'mid-stunt', [(t0, 0.3), (W('beat', 'beats') + 0.4, 0.98), (t1, 0.9801)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [route('O2', 0.8, 1.75, W('beat', 'beats') - 0.2, t1), ring('X1', gN - 0.1, t1, GOLD, 1.0, True),
                            ring('X4', W('beat', 'low') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X2', 'BEATEN', W('beat', 'beats') + 0.2, gN - 0.1, 'red'), pin('X1', 'NEAREST DEFENDER', gN, t1, 'gold'),
          pin('X4', 'LOW MAN', W('beat', 'low'), t1, 'gold')])
    item('badge', gN - 0.2, t1, text='FREEZE')
    item('caption', W('beat', 'Two'), t1, text='TWO DEFENDERS REACT', sub='the nearest defender · the low man')
    t0, t1 = r3(S('stunt') - 0.2), r3(S('help') - 0.2)
    clip('04-stunt', t0, t1, 'mid-stunt', [(t0, 0.98), (W('stunt', 'one') + 0.2, 1.1), (W('stunt', 'back') + 0.3, 1.9), (W('stunt', 'hesitates') + 0.2, 2.3),
                                           (W('stunt', 'recovers') + 0.3, 3.0), (t1, 4.2)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [route('X1', 1.0, 2.8, W('stunt', 'one') - 0.2, t1, GOLD, True)],
         [pin('X1', 'STUNT: ONE STEP IN', W('stunt', 'one'), W('stunt', 'back') + 0.1, 'gold'), pin('X1', 'STRAIGHT BACK', W('stunt', 'back') + 0.2, t1, 'gold'),
          pin('O2', 'HESITATES', W('stunt', 'hesitates') - 0.1, W('stunt', 'recovers') + 0.4, 'white'),
          pin('X2', 'RECOVERS', W('stunt', 'recovers') - 0.1, t1, 'gold')])
    item('name', S('stunt') - 0.2, W('stunt', 'driver') - 0.1, text='STUNT', sub='Show help. Then straight back.', kicker='TECHNIQUE')
    t0, t1 = r3(S('help') - 0.2), r3(S('early') - 0.2)
    gK, gL = W('help', 'keeps'), W('help', 'low')
    clip('04-help', t0, t1, 'mid-low', [(t0, 0.8), (W('help', 'full') + 0.2, 1.05), (gK, 1.2), (gL + 0.2, 1.55), (W('help', 'stops') + 0.2, 2.05),
                                        (W('help', 'restricted') + 0.3, 2.2), (W('help2', 'already') + 0.3, 2.3), (W('help2', 'rotate') + 0.3, 2.5), (t1, 2.55)],
         [key(t0, CAM_BALL), key(gL, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-low', skip=('GOT WING!',)) + [route('O2', 0.8, 2.15, t0, t1), ring('X1', t0 + 0.1, gL - 0.1, WHITE, 0.95),
                                                                   ring('X4', gL - 0.1, t1, GOLD, 1.05, True), route('X4', 0.9, 2.1, gL - 0.2, t1, GOLD, True),
                                                                   space(0.0, 1.575, W('help', 'restricted') - 0.2, W('help2', 'already'), 1.25, WHITE),
                                                                   cov('X1', 'O1', W('help2', 'closest') - 0.1, t1, GOLD), route('X3', 1.2, 2.2, W('help2', 'others') - 0.2, t1, WHITE, True)],
         [pin('X1', 'STUNT ONLY', S('help'), gL - 0.1, 'white'), pin('X4', 'FULL HELP: THE LOW MAN', gL, W('help2', 'already') - 0.1, 'gold'),
          pin('X1', 'BACK ON THE CLOSEST PASS', W('help2', 'already') - 0.1, t1, 'gold'), pin('X3', 'READY TO ROTATE', W('help2', 'others'), t1, 'white')])
    item('point', S('help') - 0.1, t1 + 0.2, heading='Stunt or full help?', items=[
        {'text': 'Stunt: the nearest defender', 'at': r3(S('help')), 'tone': 'white'}, {'text': 'One step in, straight back', 'at': r3(W('help', 'not') - 0.05), 'tone': 'white'},
        {'text': 'Full help: the low man', 'at': r3(gL - 0.1)}, {'text': 'Stops the ball before the restricted area', 'at': r3(W('help', 'stops') - 0.1)},
        {'text': 'The others rotate', 'at': r3(W('help2', 'others') - 0.1)}])
    t0, t1 = r3(S('early') - 0.2), r3(S('late') - 0.2)
    clip('04-early', t0, t1, 'mid-early', [(t0, 0.0), (W('early', 'pass', 1) + 0.1, 0.95), (W('early', 'open') + 0.2, 2.25), (t1, 3.8)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('mid-early', t0, t1, GOLD) + [ring('X1', t0 + 0.1, t1, RED, 1.0), ring('O1', W('early', 'open') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X1', 'LEAVES THE CLOSEST PASS', S('early'), W('early', 'open') - 0.2, 'red'), pin('O1', 'OPEN THREE', W('early', 'open'), t1, 'gold')])
    item('badge', S('early') - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S('early'), t1, text='LEAVE THE CLOSEST PASS EARLY → OPEN THREE', tone='red')
    t0, t1 = r3(S('late') - 0.2), r3(S('lateok') - 0.2)
    gWa = W('late', 'waits')
    clip('04-late', t0, t1, 'mid-late', [(t0, 0.6), (gWa + 0.2, 1.5), (W('late', 'already') + 0.1, 2.9), (W('late', 'rim') + 0.2, 3.6), (t1, 4.6)],
         [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [route('O2', 0.8, 3.4, t0, t1), ring('X4', gWa - 0.2, t1, RED, 1.0), space(0.0, 1.575, W('late', 'already'), t1, 1.25, RED)],
         [pin('X4', 'WAITS UNDER THE BASKET', gWa, W('late', 'already') - 0.1, 'red'), pin('X4', 'TOO LATE', W('late', 'already'), t1, 'red'),
          pin('X1', 'STUNT · BACK', S('late'), gWa - 0.1, 'white')])
    item('badge', S('late') - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S('late'), t1, text='LOW MAN TOO LATE → THE DRIVER IS AT THE RIM', tone='red')
    t0, t1 = r3(S('lateok') - 0.2), cut['ch5']
    clip('04-lateok', t0, t1, 'mid-low', [(t0, 0.6), (W('lateok', 'steps') + 0.1, 1.2), (W('lateok', 'restricted') + 0.3, 2.15), (W('lateok', 'drops') + 0.3, 2.4),
                                          (W('lateok', 'rotation') + 0.2, 3.6), (t1, 4.9 if V9 else 4.6)],
         [key(t0, CAM_BALL), key(W('lateok', 'drops') - 0.3, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-low') + passes('mid-low', t0, t1) + [ring('X4', W('lateok', 'low') - 0.1, t1, GOLD, 1.05, True),
                                                                            route('X4', 0.9, 2.1, W('lateok', 'low') - 0.2, t1, GOLD, True),
                                                                            space(0.0, 1.575, W('lateok', 'restricted') - 0.2, W('lateok', 'drops'), 1.25, WHITE),
                                                                            route('X3', 1.2, 2.2, W('lateok', 'drops') - 0.3, t1, GOLD, True)]
         + ([route('X2', 1.5, 4.6, W('lateok', 'drops'), t1, GOLD, True)] if V9 else []),
         [pin('X4', 'STEPS UP EARLY', W('lateok', 'steps') - 0.1, W('lateok', 'drops') - 0.1, 'gold'), pin('X3', 'DROPS BEHIND HIM', W('lateok', 'drops'), t1, 'gold')]
         + ([pin('X2', 'LEAVES THE DRIVER · READS THE PASS', W('lateok', 'drops') + 0.2, W('lateok', 'rotation') + 0.2, 'gold')] if V9 else []))
    item('badge', S('lateok') - 0.1, t1, text='CORRECT')
    item('caption', S('lateok'), t1, text='READ IT EARLY → MEET IT BEFORE THE RESTRICTED AREA')

    # =========================================================================================== CH5 THE LOW MAN
    card(5, 'The last layer of the defense.')
    t0, t1 = cut['ch5'], r3(S('lmbase') - 0.2)
    clip('05-who', t0, t1, 'shell', [(t0, 2.4), (t1, 2.4001)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
         markers(t0, t1) + [ring('X4', S('lmwho'), t1, GOLD, 1.05, True), space(0.0, 1.575, W('lmwho', 'last') - 0.2, t1, 1.15), band(['X3', 'X4'], W('lmwho', 'lowest'), W('lmwho', 'last'), WHITE, 0.2)],
         [pin('X4', 'LOW MAN', S('lmwho') + 0.1, t1, 'gold')])
    item('name', S('lmwho') - 0.2, t1, text='THE LOW MAN', sub='Lowest weak-side defender · the last layer', kicker='ROLE')
    t0, t1 = r3(S('lmbase') - 0.2), r3(S('lmmid') - 0.2)
    clip('05-baseline', t0, t1, 'base-rot', [(t0, 0.5), (W('lmbase', 'meets') + 0.2, 1.4), (t1, 2.4)], [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         std('base-rot', t0, t1) + calls('base-rot', skip=('GOT CORNER!', 'GOT WING!')) + [route('O2', 0.8, 2.6, t0, t1), route('X4', 1.05, 2.0, W('lmbase', 'he') - 0.2, t1, GOLD, True),
                                                                                          ring('X4', W('lmbase', 'he'), t1, GOLD, 1.0, True), space(0.0, 1.575, W('lmbase', 'restricted') - 0.1, t1, 1.25, WHITE)],
         [pin('X4', 'MEETS THE BALL', W('lmbase', 'meets') + 0.6, t1, 'gold')])
    item('caption', S('lmbase'), t1, text='BASELINE DRIVE: MEET IT BEFORE THE RESTRICTED AREA')
    t0, t1 = r3(S('lmmid') - 0.2), r3(S('lmtag') - 0.2)
    clip('05-middle', t0, t1, 'mid-low', [(t0, 0.5), (W('lmmid', 'steps') + 0.1, 1.05), (W('lmmid', 'meets') + 0.3, 1.9), (W('lmmid', 'paint') + 0.2, 2.15), (t1, 2.3)],
         [key(t0, CAM_BALL), key(t1, CAM_BALL)],
         markers(t0, t1) + [route('O2', 0.8, 2.15, t0, t1), ring('X4', W('lmmid', 'he') - 0.1, t1, GOLD, 1.0, True), route('X4', 0.9, 2.1, W('lmmid', 'steps') - 0.2, t1, GOLD, True),
                            space(0.0, 1.575, W('lmmid', 'never') - 0.1, t1, 1.25, RED)],
         [pin('X4', 'STEPS UP EARLY', W('lmmid', 'steps'), W('lmmid', 'meets') - 0.1, 'gold'), pin('X4', 'MEETS AT THE EDGE OF THE PAINT', W('lmmid', 'meets'), t1, 'gold')])
    item('caption', S('lmmid'), t1, text='MIDDLE DRIVE: STEP UP EARLY · MEET IT AT THE PAINT', sub='never wait under the rim')
    t0, t1 = r3(S('lmtag') - 0.2), r3(S('lmrot') - 0.2)
    clip('05-tag', t0, t1, 'pnr-tag', [(t0, 1.5), (W('lmtag', 'tags') + 0.2, 2.75), (W('lmtag', 'recover') + 0.3, 4.4), (t1, 5.0)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pnr-tag', t0, t1) + [route('O5', 2.7, 4.2, W('lmtag', 'tags') - 0.4, t1), ring('X3', W('lmtag', 'he') - 0.1, t1, GOLD, 1.0, True), cov('X3', 'O5', W('lmtag', 'tags'), W('lmtag', 'recover') + 0.3, GOLD)],
         [pin('X3', 'LOW MAN: TAG', W('lmtag', 'tags') - 0.1, t1, 'gold'), pin('X5', 'RECOVERS', W('lmtag', 'big'), t1, 'white')])
    item('caption', S('lmtag'), t1, text='PICK AND ROLL: TAG THE ROLLER', sub='so the big can recover', pos='top')  # V4 C-009-3: ball handler in the lower band
    t0, t1 = r3(S('lmrot') - 0.2), cut['ch6']
    clip('05-rotate', t0, t1, 'mid-low', [(t0, 1.1), (W('lmrot', 'open'), 1.4), (W('lmrot', 'drops') + 0.3, 2.0), (W('lmrot', 'early') + 0.3, 2.45), (t1, 2.55)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-low', skip=('GOT WING!',)) + [ring('O4', W('lmrot', 'open') - 0.3, W('lmrot', 'high'), RED, 0.95),
                                                                   route('X3', 1.2, 2.2, W('lmrot', 'drops') - 0.4, t1, GOLD, True), ring('X4', W('lmrot', 'calls') - 0.1, t1, GOLD, 1.0)],
         [pin('O4', 'OPEN', W('lmrot', 'open') - 0.2, W('lmrot', 'high'), 'red'), pin('X3', 'HIGH DEFENDER DROPS', W('lmrot', 'drops') - 0.1, W('lmrot', 'calls') - 0.1, 'gold')])
    item('caption', S('lmrot'), t1, text='HE HELPS → THE HIGH DEFENDER DROPS', sub='the low man calls it, early')

    # =========================================================================================== CH6 BASELINE-DRIVE ROTATION
    card(6, 'Five steps.')
    t0, t1 = cut['ch6'], cut['ch7']
    s1, s2, s3, s4, s5 = (W('b1', 'One'), W('b2', 'Two'), W('b3', 'Three'), W('b4', 'Four'), W('b5', 'Five'))
    gBt, gC = W('b5', 'beaten'), W('b5', 'ballside')
    clip('06-steps', t0, t1, 'base-rot', [(t0, 0.0), (s1 + 0.2, 0.0), (W('b1', 'baseline') + 0.3, 1.0), (s2, 1.02), (W('b2', 'outside') + 0.2, 1.3), (s3, 1.32),
                                          (W('b3', 'fills') + 0.3, 2.5), (s4, 2.6), (W('b4', 'corner') + 0.2, 4.3), (s5, 4.3), (W('b5', 'up') + 0.3, 4.9),
                                          (gBt + 0.6, 5.3), (W('b5', 'shooter') + 0.3, 6.3), (t1, DUR['base-rot'])],
         [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         std('base-rot', t0, t1) + calls('base-rot') + passes('base-rot', s4, t1) + [
             route('O2', 0.8, 2.6, s1, t1), ring('X2', W('b1', 'beats') - 0.1, s2, RED, 0.95),
             ring('X4', s2, s3, GOLD, 1.0, True), route('X4', 1.05, 2.0, s2, t1, GOLD, True), space(0.0, 1.575, W('b2', 'restricted') - 0.2, s3, 1.25, WHITE),
             route('X3', 1.2, 2.4, s3, t1, WHITE, True), route('X1', 1.2, 2.4, W('b3', 'top') - 0.2, t1, WHITE, True), ring('X3', s3, s4, GOLD, 0.95), ring('X1', W('b3', 'top'), s4, GOLD, 0.95),
             route('X3', 2.85, 4.6, s5 - 0.2, t1, GOLD, True), route('X1', 3.0, 4.8, s5 - 0.2, t1, GOLD, True), route('X2', 3.0, 5.2, gBt - 0.2, t1, GOLD, True),
             ring('X5', gC - 0.2, t1, GOLD, 1.0, True)],
         [pin('X2', 'BEATEN', W('b1', 'beats'), s2 - 0.1, 'red'), pin('X3', 'SINKS', W('b3', 'sinks') - 0.1, s4 - 0.1, 'white'), pin('X1', 'FILLS', W('b3', 'fills') - 0.1, s4 - 0.1, 'white'),
          pin('X2', 'SPRINTS TO THE TOP', gBt, gC - 0.1, 'gold'), pin('X5', 'STAYS ON HIS SHOOTER', gC, t1, 'gold'),
          pin('X4', 'STAYS WITH THE DRIVER', W('b5', 'stays'), W('b5', 'Everyone') + 0.6, 'gold')])
    item('point', s1 - 0.3, t1 + 0.2, heading='Baseline drive', items=[
        {'text': '1 · Beaten to the baseline', 'at': r3(s1)}, {'text': '2 · Low man meets the ball', 'at': r3(s2)},
        {'text': '3 · Weak side sinks, top fills', 'at': r3(s3)}, {'text': '4 · Kick-out to the corner', 'at': r3(s4)},
        {'text': '5 · Low man stays · rotate one up', 'at': r3(s5)}, {'text': 'Ball-side corner stays home', 'at': r3(gC), 'tone': 'white'}])

    # =========================================================================================== CH7 MIDDLE-DRIVE ROTATION (V6)
    # V6 owner rule: the gap defender (X1) only stunts and recovers; the low man stops the middle drive; the high defender
    # drops to the corner, the beaten defender recovers to the open wing, the helper stays with the driver (play mid-low)
    card(7, 'Stunt. Low man. Rotate.')
    t0, t1 = cut['ch7'], r3(S('m2') - 0.2)
    clip('07-gap', t0, t1, 'mid-low', [(t0, 0.0), (W('m1', 'middle') + 0.3, 0.6), (t1, 0.95)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [route('O2', 0.8, 2.15, W('m1', 'middle') - 0.2, t1), ring('X1', W('m1', 'nearest') - 0.1, t1, GOLD, 1.0, True),
                            cov('X1', 'O1', W('m1', 'gap') - 0.1, t1, GOLD)],
         [pin('X1', 'GAP · ONE PASS AWAY', W('m1', 'gap'), t1, 'gold')])
    item('caption', S('m1'), t1, text='MIDDLE DRIVE · THE NEAREST DEFENDER IS IN THE GAP')
    t0, t1 = r3(S('m2') - 0.2), r3(S('m3') - 0.2)
    gIf = W('m2', 'If')
    clip('07-stunt', t0, t1, 'mid-low', [(t0, 0.95), (W('m2', 'stunts') + 0.2, 1.25), (W('m2', 'recovers') + 0.3, 1.75), (gIf, 1.8), (t1, 1.8001)],
         [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + [route('X1', 1.0, 2.0, W('m2', 'stunts') - 0.2, gIf, GOLD, True), cov('O2', 'O1', gIf, t1, RED),
                            ring('O1', W('m2', 'closest') - 0.1, t1, RED, 0.95), cov('X1', 'O1', W('m2', 'closest'), t1, GOLD),
                            ftext('CLOSEST PASS · LEAST TIME TO RECOVER', 1.6, 7.9, W('m2', 'least') - 0.1, t1, 0.36, GOLD)],
         [pin('X1', 'STUNT · RECOVER', W('m2', 'stunts'), gIf - 0.1, 'gold'), pin('O1', 'CLOSEST PASS', W('m2', 'closest'), t1, 'red')])
    item('badge', gIf - 0.1, t1, text='FREEZE')
    item('caption', gIf, t1, text='FULL HELP FROM HERE → THE CLOSEST PASS IS OPEN', tone='red')
    t0, t1 = r3(S('m3') - 0.2), r3(S('m4') - 0.2)
    clip('07-low', t0, t1, 'mid-low', [(t0, 1.8), (W('m3', 'stops') + 0.2, 2.1), (W('m3', 'paint') + 0.2, 2.2), (W('m3', 'drops') + 0.3, 2.35), (t1, 2.45)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-low', skip=('GOT WING!',)) + [ring('X4', W('m3', 'low') - 0.1, W('m3', 'high'), GOLD, 1.05, True),
                                                                   route('X4', 0.9, 2.1, S('m3'), t1, GOLD, True), route('X3', 1.2, 2.2, W('m3', 'high') - 0.2, t1, GOLD, True),
                                                                   ring('X3', W('m3', 'high') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X4', 'LOW MAN STOPS THE BALL', W('m3', 'low'), W('m3', 'high') - 0.1, 'gold'), pin('X3', "DROPS TO THE LOW MAN'S MAN", W('m3', 'high'), t1, 'gold')])
    item('caption', S('m3'), W('m3', 'high') - 0.1, text='THE LOW MAN STOPS IT AT THE PAINT')
    t0, t1 = r3(S('m4') - 0.2), r3(S('msum') - 0.2)
    gB = W('m4', 'beaten')
    clip('07-rotate', t0, t1, 'mid-low', [(t0, 2.45), (W('m4', 'kickout') + 0.1, 2.6), (W('m4', 'corner') + 0.3, 3.9), (gB, 3.95), (W('m4', 'wing') + 0.3, 4.6),
                                          (W('m4', 'stays') + 0.3, 5.3), (t1, 6.1)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('mid-low', skip=('BALL!', 'GOT BOTTOM!')) + passes('mid-low', t0, t1) + [
             route('X3', 2.3, 4.0, W('m4', 'high') - 0.2, t1, GOLD, True), route('X2', 2.3, 4.6, gB - 0.2, t1, GOLD, True),
             ring('X4', W('m4', 'stays') - 0.2, t1, GOLD, 1.0, True), cov('X4', 'O2', W('m4', 'stays'), t1, GOLD)],
         [pin('X3', 'HIGH → CORNER', W('m4', 'high'), gB - 0.1, 'gold'), pin('X2', 'BEATEN → OPEN WING', gB, t1, 'gold'),
          pin('X4', 'STAYS WITH THE DRIVER', W('m4', 'stays'), t1, 'gold')])
    item('caption', S('m4'), t1, text='KICK-OUT: HIGH TO THE CORNER · BEATEN TO THE WING', sub='the low man stays with the driver')
    t0, t1 = r3(S('msum') - 0.2), cut['ch8']
    clip('07-compare', t0, t1, 'mid-low', [(t0, DUR['mid-low']), (t1, DUR['mid-low'])], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1))
    item('diagram', t0, t1 + 0.3, heading='BASELINE OR MIDDLE · SAME PRINCIPLE', panels=[
        {'play': 'base-rot', 't0': 0.6, 't1': 6.1, 'label': 'BASELINE DRIVE', 'sub': 'low man helps · the others rotate', 'tone': 'gold', 'ring': ['X4'], 'trail': 1.6},
        {'play': 'mid-low', 't0': 0.6, 't1': 5.8, 'label': 'MIDDLE DRIVE', 'sub': 'stunt and recover · low man helps · rotate', 'tone': 'gold', 'ring': ['X4'], 'trail': 1.6}])

    # =========================================================================================== CH8 THE X-OUT (V6 owner rotation)
    card(8, 'One defender, two shooters.')
    t0, t1 = cut['ch8'], r3(S('x2') - 0.2)
    clip('08-exposed', t0, t1, 'xout', [(t0, 0.6), (W('x1', 'helps') + 0.2, 1.4), (W('x1', 'two') + 0.3, 2.05), (t1, 2.1)], [key(t0, CAM_MAIN), key(t1, CAM_WEAK)],
         markers(t0, t1) + [ring('X4', W('x1', 'low') - 0.1, W('x1', 'two'), GOLD, 1.0), ring('O3', W('x1', 'two') - 0.1, t1, RED, 0.95), ring('O4', W('x1', 'two') - 0.1, t1, RED, 0.95),
                            ring('X3', W('x1', 'one'), t1, GOLD, 1.0, True)],
         [pin('O3', 'SHOOTER', W('x1', 'shooters'), t1, 'red'), pin('O4', 'SHOOTER', W('x1', 'shooters') + 0.1, t1, 'red'), pin('X3', 'BETWEEN TWO', W('x1', 'between'), t1, 'gold')])
    t0, t1 = r3(S('x2') - 0.2), r3(S('x3b' if V9 else 'x4') - 0.2)
    gX, gB = W('x2', 'Xout'), W('x3', 'beaten')
    clip('08-xout', t0, t1, 'xout', [(t0, 2.1), (gX + 0.3, 2.5), (W('x2', 'stays') + 0.2, 2.85), (W('x2', 'corner') + 0.3, 3.9), (gB, 3.95),
                                      (W('x3', 'wing') + 0.3, 5.0), (W('x3', 'home') + 0.2, 5.6), (t1, 6.3)], [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + calls('xout', skip=('BALL!',)) + passes('xout', gX, t1) + [ring('X4', gX, W('x2', 'high'), GOLD, 1.0, True), cov('X4', 'O2', W('x2', 'stays') - 0.1, t1, GOLD),
                                                                                       route('X3', 2.85, 4.4, W('x2', 'high') - 0.2, t1, GOLD, True),
                                                                                       route('X2', 2.95, 5.0, gB - 0.2, t1, GOLD, True),
                                                                                       ring('X1', W('x3', 'top'), t1, GOLD, 0.95)],
         [pin('X4', 'STOPS · STAYS', W('x2', 'low'), W('x2', 'high') - 0.1, 'gold'), pin('X3', 'HIGH → CORNER', W('x2', 'high'), gB - 0.1, 'gold'),
          pin('X2', 'BEATEN → WING', gB, t1, 'gold'), pin('X1', 'STAYS HOME', W('x3', 'top') + 0.1, t1, 'white')])
    item('name', S('x2') - 0.2, W('x2', 'low') - 0.1, text='X-OUT', sub='Low man stays · high to the corner · beaten to the wing', kicker='ROTATION')
    item('point', W('x2', 'low') - 0.1, t1 + 0.2, side='left', heading='The X-out', items=[
        {'text': 'Low man: stops the drive, stays', 'at': r3(W('x2', 'low') - 0.1)}, {'text': 'High defender: to the corner', 'at': r3(W('x2', 'high') - 0.1)},
        {'text': 'Beaten defender: to the open wing', 'at': r3(gB - 0.1)}, {'text': 'Top defender: stays home', 'at': r3(W('x3', 'top') - 0.1), 'tone': 'white'}])
    if V9:
        # V9 (owner 28 Dec): the two outside receptions. Read 1 = pass to the WING: the helper takes the wing, the beaten
        # defender sprints to the corner. Read 2 = pass to the CORNER: the helper takes the corner, the beaten defender the wing.
        t0, t1 = r3(S('x3b') - 0.2), r3(W('x3b', 'If', 1) - 0.25)
        gw, gc = W('x3b', 'wing'), W('x3b', 'corner')
        kb = M['xout-b']
        clip('08-read-wing', t0, t1, 'xout-b', [(t0, 2.2), (gw - 0.2, kb['kick'] - 0.1), (gc + 0.3, kb['kick_c'] + 0.9), (t1, DUR['xout-b'])],
             [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
             markers(t0, t1) + passes('xout-b', t0, t1, GOLD) + calls('xout-b', skip=('BALL!',)) +
             [ring('O3', gw - 0.3, t1, GOLD, 1.0, True), route('X3', kb['rotate'], kb['kick_c'] + 0.6, gw - 0.1, t1, GOLD, True),
              route('X2', 1.6, DUR['xout-b'] - 0.4, gw + 0.2, t1, GOLD, True), ring('X2', W('x3b', 'original') - 0.1, t1, GOLD, 1.0)],
             [pin('X3', 'HELPER → WING', gw, t1, 'gold'), pin('X2', 'BEATEN → CORNER', W('x3b', 'sprint') - 0.1, t1, 'gold')])
        item('name', t0 + 0.1, gw - 0.1, text='READ 1', sub='Pass to the wing', kicker='X-OUT')
        item('caption', gw - 0.1, t1, text='WING PASS → BEATEN DEFENDER TO THE CORNER', sub='helper takes the wing')
        t0, t1 = r3(W('x3b', 'If', 1) - 0.25), r3(S('x4') - 0.2)
        g2, gr = W('x3b', 'corner', 1), W('x3b', 'recovers')
        ka = M['xout']
        clip('08-read-corner', t0, t1, 'xout', [(t0, ka['kick'] - 0.5), (g2 + 0.2, ka['kick_c'] - 0.1), (gr + 0.4, ka['kick_c'] + 1.0), (t1, ka['swing'] - 0.05)],
             [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
             markers(t0, t1) + passes('xout', t0, t1, GOLD, t_hi=ka['kick'] + 0.1) + calls('xout', skip=('BALL!',)) +
             [ring('O4', g2 - 0.3, t1, GOLD, 1.0, True), route('X3', ka['rotate'], ka['kick_c'] + 0.5, g2 - 0.2, t1, GOLD, True),
              route('X2', 2.2, ka['swing'], g2, t1, GOLD, True), ring('X2', gr - 0.2, t1, GOLD, 1.0)],
             [pin('X3', 'HELPER → CORNER', g2 - 0.1, t1, 'gold'), pin('X2', 'BEATEN → WING', gr - 0.1, t1, 'gold')])
        item('name', t0 + 0.1, g2, text='READ 2', sub='Pass to the corner', kicker='X-OUT')
        item('caption', g2, t1, text='CORNER PASS → BEATEN DEFENDER TO THE WING', sub='helper takes the corner')
    t0, t1 = r3(S('x4') - 0.2), r3(S('xvar') - 0.2)
    clip('08-call', t0, t1, 'xout', [(t0, 2.0), (t1, 6.6)], [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + calls('xout', 1.6) + passes('xout', t0, t1) + [ring('X3', W('x4', 'call') - 0.1, t1, GOLD, 0.95), ring('X2', W('x4', 'controlled') - 0.1, t1, GOLD, 0.95)],
         [pin('X2', 'CONTROLLED', W('x4', 'controlled'), t1, 'gold')], maxv=1.0)
    item('caption', S('x4'), t1, text='CALL IT BEFORE THE PASS', sub='then controlled closeouts')
    t0, t1 = r3(S('xvar') - 0.2), r3(S('xwrong') - 0.2)
    clip('08-variant', t0, t1, 'base-rot', [(t0, 2.6), (W('xvar', 'top') + 0.2, 3.0), (W('xvar', 'wing') + 0.3, 4.6), (W('xvar', 'beaten') + 0.2, 4.7), (t1, 6.2)],
         [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + calls('base-rot', skip=('BALL!',)) + passes('base-rot', t0, t1) + [route('X1', 3.0, 4.8, W('xvar', 'top') - 0.2, t1, GOLD, True),
                                                                                           route('X2', 3.0, 5.2, W('xvar', 'beaten') - 0.2, t1, GOLD, True),
                                                                                           route('X3', 2.85, 4.6, t0, t1, WHITE, True), ring('X4', t0, t1, GOLD, 0.95)],
         [pin('X1', 'TOP → WING', W('xvar', 'top'), t1, 'gold'), pin('X2', 'BEATEN → TOP', W('xvar', 'beaten'), t1, 'gold'), pin('X4', 'STAYS', t0 + 0.2, t1, 'white')])
    item('name', S('xvar') - 0.2, W('xvar', 'top') - 0.1, text='VARIANT', sub='Three-player rotation with the top defender', kicker='ROTATION')
    t0, t1 = r3(S('xwrong') - 0.2), cut['ch9']
    clip('08-wrong', t0, t1, 'xout-double', [(t0, 2.4), (W('xwrong', 'helps') + 0.2, 2.9), (W('xwrong', 'runs') + 0.2, 4.35), (W('xwrong', 'watches') + 0.2, 5.0),
                                             (W('xwrong', 'open', 0) + 0.1, 5.9), (t1, 7.6)],
         [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('xout-double', t0, t1, GOLD) + [ring('X4', W('xwrong', 'runs') - 0.1, t1, RED, 0.95), ring('X2', W('xwrong', 'beaten') - 0.1, t1, RED, 0.95),
                                                                  ring('O3', W('xwrong', 'open') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X4', 'SECOND EFFORT', W('xwrong', 'runs'), t1, 'red'), pin('X2', 'WATCHES', W('xwrong', 'watches') - 0.1, t1, 'red'), pin('O3', 'OPEN', W('xwrong', 'open'), t1, 'gold')])
    item('badge', S('xwrong') - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', S('xwrong'), t1, text='HELPER RUNS TWICE · BEATEN DEFENDER WATCHES → OPEN WING', tone='red')

    # =========================================================================================== CH9 CLOSEOUTS
    card(9, 'Arrive under control.')
    t0, t1 = cut['ch9'], r3(S('c2') - 0.2)
    clip('09-arrive', t0, t1, 'close-good', [(t0, 0.0), (S('c1'), 0.3), (W('c1', 'Contest') + 0.2, 2.05), (t1, 2.5)], [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('close-good', t0, t1, t_hi=1.0) + [ring('X3', S('c1'), t1, GOLD, 1.0, True), route('X3', 0.65, 2.0, S('c1'), t1, GOLD, True)],
         [pin('X3', 'CONTEST · STOP THE DRIVE', W('c1', 'Contest'), t1, 'gold')])
    item('caption', S('c1'), t1, text='ARRIVING IS NOT ENOUGH')
    t0, t1 = r3(S('c2') - 0.2), r3(S('c3') - 0.2)
    clip('09-chop', t0, t1, 'close-good', [(t0, 0.6), (W('c2', 'chop') + 0.2, 1.4), (W('c2', 'Hand'), 1.85), (t1, 2.3)], [key(t0, CAM_WEAK_PANEL), key(t1, push(CAM_WEAK_PANEL, 0.93), 'linear')],
         markers(t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True)], [pin('X3', 'SPRINT', S('c2'), W('c2', 'chop') - 0.1, 'gold'), pin('X3', 'CHOP', W('c2', 'chop'), t1, 'gold')], maxv=0.62)
    item('badge', S('c2') - 0.1, t1, text='SLOW MOTION')
    item('point', S('c2') - 0.1, t1 + 0.1, heading='The closeout', items=[
        {'text': 'Sprint', 'at': r3(S('c2'))}, {'text': 'Chop your feet', 'at': r3(W('c2', 'chop') - 0.1)}, {'text': 'Hand high', 'at': r3(W('c2', 'Hand'))},
        {'text': 'Weight back', 'at': r3(W('c2', 'weight'))}, {'text': 'Wide stance', 'at': r3(W('c2', 'wide'))}])
    t0, t1 = r3(S('c3') - 0.2), r3(S('c4') - 0.2)
    clip('09-read', t0, t1, 'close-good', [(t0, 2.3), (t1, 2.3001)], [key(t0, CAM_WEAK_PANEL), key(t1, CAM_WEAK_PANEL)],
         markers(t0, t1) + [ring('O4', S('c3'), t1, WHITE, 0.95), ring('X3', S('c3'), t1, GOLD, 1.0)])
    item('point', S('c3') - 0.1, t1 + 0.1, heading='Read the player', items=[
        {'text': 'Shooter: tight, high hand', 'at': r3(S('c3'))}, {'text': 'Driver: give space', 'at': r3(W('c3', 'driver') - 0.1)},
        {'text': 'Take away his strong hand', 'at': r3(W('c3', 'take') - 0.1), 'tone': 'white'}])
    t0, t1 = r3(S('c4') - 0.2), r3(S('c5') - 0.2)
    if V9:      # V9 (owner 28 Dec): out of control -> beaten -> no help from the 45-degree defender -> free lane -> made layup
        kc = M['close-bad']
        gN, gE = W('c4', 'Nobody'), W('c4', 'Easy')
        clip('09-bad', t0, t1, 'close-bad', [(t0, 1.3), (W('c4', 'control') + 0.2, 2.1), (W('c4', 'drives') + 0.3, 3.0), (gN + 0.1, kc['gather'] - 0.2),
                                             (gE + 0.1, kc['layup']), (t1, min(DUR['close-bad'], kc['layup_in'] + 0.6))],
             [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
             markers(t0, t1) + passes('close-bad', t0, t1, GOLD) + [ring('X3', S('c4'), gN, RED, 1.0), ring('X1', gN - 0.1, t1, RED, 1.0),
                                                                    route('O4', kc['drive'], kc['layup'], W('c4', 'drives') - 0.1, t1, GOLD),
                                                                    space(0.0, 1.575, gE - 0.2, t1, 1.25, RED)],
             [pin('X3', 'OUT OF CONTROL', S('c4') + 0.1, gN - 0.1, 'red'), pin('X1', 'NO HELP', gN, t1, 'red'), pin('O4', 'LAYUP', gE, t1, 'gold')])
        item('badge', S('c4') - 0.1, t1, text='MISTAKE', tone='red')
        item('caption', S('c4'), t1, text='OUT OF CONTROL → BEATEN · NO HELP → LAYUP', tone='red')
    else:
        clip('09-bad', t0, t1, 'close-bad', [(t0, 1.3), (W('c4', 'control') + 0.2, 2.1), (W('c4', 'drives') + 0.3, 2.8), (W('c4', 'next'), 3.9), (t1, 6.6)],
             [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
             markers(t0, t1) + passes('close-bad', t0, t1, GOLD) + [ring('X3', S('c4'), W('c4', 'next'), RED, 1.0), ring('O3', W('c4', 'next'), t1, GOLD, 1.0, True)],
             [pin('X3', 'OUT OF CONTROL', S('c4') + 0.1, W('c4', 'next') - 0.1, 'red'), pin('O3', 'OPEN', W('c4', 'open') - 0.1, t1, 'gold')])
        item('badge', S('c4') - 0.1, t1, text='MISTAKE', tone='red')
        item('caption', S('c4'), t1, text='OUT OF CONTROL → BEATEN · NEXT PASS OPEN', tone='red')
    t0, t1 = r3(S('c5') - 0.2), cut['ch10']
    clip('09-good', t0, t1, 'close-good', [(t0, 1.0), (W('c5', 'easy') + 0.2, 2.3), (W('c5', 'passes') + 0.2, 3.35), (W('c5', 'jump') + 0.4, 4.3), (t1, 4.8)],
         [key(t0, CAM_WEAK), key(t1, CAM_WEAK)],
         markers(t0, t1) + passes('close-good', t0, t1) + [ring('X3', t0 + 0.1, t1, GOLD, 1.0, True)],
         [pin('X3', 'NO EASY SHOT · NO STRAIGHT DRIVE', W('c5', 'easy') - 0.1, W('c5', 'When') - 0.1, 'gold'), pin('X3', 'JUMP TO THE BALL', W('c5', 'jump') - 0.1, t1, 'gold')])
    item('badge', S('c5') - 0.1, t1, text='CORRECT')

    # =========================================================================================== CH10 TEN MISTAKES
    card(10, 'Incorrect → correct')
    #     line corr-word  bad            key  label                        good          pg   fix                          rings          cam
    MI = [('e1', 'nearest', 'm-norecover', 3.4, 'NO STUNT · HELPS AND STAYS', 'mid-low', 0.9, 'STUNT, RECOVER · THE LOW MAN HELPS', ['X1'], CAM_MAIN),
          ('e2', 'See', 'm-ballwatch', 4.8 if V9 else 3.2, 'WATCHING ONLY THE BALL', 'm-ballwatch-ok', 0.6, 'SEE BALL AND MAN', ['X4'], CAM_MAIN),
          ('e3', 'Keep', 'm-drift', 3.2, 'LOSING YOUR MAN', 'm-drift-ok', 0.9, 'KEEP HIM IN YOUR VISION', ['X3'], CAM_MAIN),
          ('e4', 'Stay', 'm-cornerhelp', 3.8, 'HELPING OFF A SHOOTER', 'base-rot', 0.9, 'STAY HOME', ['X5'], CAM_BALL),
          ('e5', 'low', 'mid-late', 3.45, 'LOW MAN HELPS TOO LATE', 'mid-low', 0.8, 'THE LOW MAN STOPS THE BALL EARLY', ['X4'], CAM_BALL),
          ('e6', 'Call', 'xout-both', 5.8, 'TWO DEFENDERS · ONE PLAYER', 'xout', 2.5, 'CALL IT · SPLIT THE WORK', ['X3', 'X4'], CAM_WEAK),
          ('e7', 'There', 'iso', 3.8, 'AN EMPTY RIM', 'base-rot', 0.8, 'ALWAYS A LOW MAN', ['X4'], CAM_MAIN),
          ('e8', 'Call', 'm-silent', 2.6, 'SILENCE · NOBODY HELPS', 'corner-call', 0.6, 'CALL BALL · TALK ON EVERY ROTATION', ['X4'], CAM_BALL),
          ('e9', 'Chop', 'close-bad', 2.9, 'CLOSING OUT WITHOUT BALANCE', 'close-good', 1.0, 'CHOP YOUR FEET', ['X3'], CAM_WEAK),
          ('e10', 'When', 'm-static', 6.6, 'A STATIC WEAK SIDE', 'shell', 3.4, 'THE BALL MOVES · YOU MOVE', [], CAM_MAIN)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch10'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(NEXT[k]) - 0.2) if k != 'e10' else cut['ch11']
        gv = r3(W(k, cw) - 0.2)                 # the correction word
        va = max(a, S(k) - 0.2)
        # V4 C-009-5 (S-READ): the red mistake card is readable for >= 1.5 s: it appears with the MISTAKE stamp and, when the
        # narration is quicker, the mistake clip runs on up to 0.85 s into the correction phrase
        gc = r3(max(gv, va + 0.02 + max(1.5, read_need(txt))))
        pb = max(0.0, kt - (gv - 0.25 - max(a, S(k) - 0.3)))
        anc = [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gv - 0.25, kt), (gc, min(DUR[bad], kt + 0.25 + (gc - gv)))]
        if V9 and k == 'e2':
            # V9 (owner 28 Dec, Mistake 2): the whole cut to the right block, the catch AND the made layup, at real speed:
            # the mistake clip runs 0.8 s into the correction phrase
            gc = r3(gc + 0.8)
            anc = [(a, 0.95), (gc, min(DUR[bad], 0.95 + (gc - a)))]
        clip(f'10-m{i + 1}-bad', a, gc, bad, anc, [key(a, cm), key(gc, cm)],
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
    POS = [('p1', 'pos1', 'POSSESSION 1', 'Middle drive · stunt · low man · rotation'), ('p2', 'pos2', 'POSSESSION 2', 'Baseline drive · low man · X-out'),
           ('p3', 'pos3', 'POSSESSION 3', 'Pick and roll · tag · extra pass')]
    for j, (k, play, head, sub) in enumerate(POS):
        a = cut['ch11'] if j == 0 else r3(S(k) - 0.2)
        b = r3(S(NEXT[k]) - 0.2)
        g0 = max(a + 0.2, Ee(k) - 0.4)
        clip(f'11-p{j + 1}-game', a, b, play, [(a, 0.0), (g0, 0.0), (b, DUR[play])], [key(a, CAM_MAIN), key(b, CAM_MAIN)], std(play, a, b), maxv=1.1)
        item('name', max(a + CARD, S(k) - 0.1), b - 0.2, text=head, sub=sub, kicker='5 ON 5')
        item('badge', g0, b, text='GAME SPEED')
    # possession 1 analysis + the incorrect version (V6: stunt, low man, drop, beaten defender to the wing, helper stays)
    t0, t1 = r3(S('p1slow') - 0.2), r3(S('p1wrong') - 0.2)
    P1 = 'p1slow'
    clip('11-p1-slow', t0, t1, 'pos1', [(t0, 2.2), (W(P1, 'gap') + 0.1, 2.75), (W(P1, 'recovers') + 0.3, 3.4), (W(P1, 'low') + 0.1, 3.55), (W(P1, 'drive') + 0.3, 4.05),
                                        (W(P1, 'high') + 0.1, 4.3), (W(P1, 'corner') + 0.3, 5.7), (W(P1, 'beaten') + 0.1, 5.75), (W(P1, 'wing') + 0.3, 6.4),
                                        (W(P1, 'stays') + 0.3, 7.2), (W(P1, 'No'), 7.6), (t1, 8.6)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pos1', t0, t1) + calls('pos1') + passes('pos1', t0, t1) + [ring('X1', W(P1, 'gap') - 0.1, W(P1, 'low') - 0.1, GOLD, 1.0, True),
                                                                          ring('X4', W(P1, 'low') - 0.1, W(P1, 'high') - 0.1, GOLD, 1.05, True),
                                                                          route('X3', 3.0, 5.9, W(P1, 'high') - 0.2, t1, GOLD, True), route('X2', 4.1, 6.4, W(P1, 'beaten') - 0.2, t1, GOLD, True),
                                                                          ring('X4', W(P1, 'stays') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X1', 'STUNT · RECOVER', W(P1, 'gap'), W(P1, 'low') - 0.1, 'gold'), pin('X4', 'LOW MAN STOPS THE DRIVE', W(P1, 'low'), W(P1, 'high') - 0.1, 'gold'),
          pin('X3', 'HIGH → CORNER', W(P1, 'high'), W(P1, 'beaten') - 0.1, 'gold'), pin('X2', 'BEATEN → WING', W(P1, 'beaten'), t1, 'gold'),
          pin('X4', 'STAYS WITH THE DRIVER', W(P1, 'stays'), t1, 'gold')])
    item('badge', S(P1) - 0.1, t1, text='REPLAY · ANALYSIS')
    item('caption', W(P1, 'No'), t1, text='NO GOOD SHOT')
    t0, t1 = r3(S('p1wrong') - 0.2), r3(S('p2') - 0.2)
    clip('11-p1-wrong', t0, t1, 'm-norecover', [(t0, 0.7), (W('p1wrong', 'stays') + 0.2, 2.3), (W('p1wrong', 'open'), 3.7), (t1, 5.6)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('m-norecover', t0, t1, GOLD) + [ring('X1', W('p1wrong', 'gap') - 0.1, t1, RED, 1.0), ring('O1', W('p1wrong', 'closest') - 0.1, t1, GOLD, 1.0, True)],
         [pin('X1', 'HELPS AND STAYS', W('p1wrong', 'stays'), t1, 'red'), pin('O1', 'OPEN', W('p1wrong', 'open'), t1, 'gold')])
    item('badge', S('p1wrong') - 0.1, t1, text='INCORRECT', tone='red')
    item('caption', S('p1wrong'), t1, text='THE GAP DEFENDER STAYS → THE CLOSEST PASS IS OPEN', tone='red')
    # possession 2 analysis (V6 owner X-out)
    t0, t1 = r3(S('p2slow') - 0.2), r3(S('p3') - 0.2)
    P2 = 'p2slow'
    clip('11-p2-slow', t0, t1, 'pos2', [(t0, 2.3), (W(P2, 'low') + 0.2, 2.9), (W(P2, 'meets') + 0.3, 3.9), (W(P2, 'stays') + 0.3, 4.4), (W(P2, 'Xout') + 0.1, 4.5),
                                        (W(P2, 'corner') + 0.3, 5.9), (W(P2, 'beaten') + 0.1, 5.95), (W(P2, 'wing') + 0.3, 6.9), (W(P2, 'covered') + 0.3, 7.8), (t1, 8.6)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pos2', t0, t1) + calls('pos2') + passes('pos2', t0, t1) + [ring('X4', W(P2, 'low') - 0.1, t1, GOLD, 1.0, True), cov('X4', 'O2', W(P2, 'stays') - 0.1, t1, GOLD),
                                                                         route('X3', 4.6, 6.2, W(P2, 'high') - 0.2, t1, GOLD, True), route('X2', 4.6, 6.8, W(P2, 'beaten') - 0.2, t1, GOLD, True),
                                                                         ring('O3', W(P2, 'Both') - 0.1, t1, WHITE, 0.95), ring('O4', W(P2, 'Both') - 0.1, t1, WHITE, 0.95)],
         [pin('X4', 'LOW MAN · STAYS', W(P2, 'low'), t1, 'gold'), pin('X3', 'HIGH → CORNER', W(P2, 'high'), t1, 'gold'), pin('X2', 'BEATEN → WING', W(P2, 'beaten'), t1, 'gold')])
    item('badge', S(P2) - 0.1, t1, text='REPLAY · ANALYSIS')
    item('caption', W(P2, 'Both'), t1, text='BOTH SHOOTERS COVERED')
    # possession 3 analysis
    t0, t1 = r3(S('p3slow') - 0.2), r3(S('sum') - 0.2)
    clip('11-p3-slow', t0, t1, 'pos3', [(t0, 1.7), (W('p3slow', 'tags') + 0.3, 2.95), (W('p3slow', 'recovers') + 0.3, 4.2), (W('p3slow', 'Kickout') + 0.3, 4.8), (W('p3slow', 'Extra') + 0.2, 6.4), (W('p3slow', 'controlled') + 0.3, 7.7), (t1, DUR['pos3'])],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         std('pos3', t0, t1) + passes('pos3', t0, t1) + [ring('X3', W('p3slow', 'low') - 0.1, W('p3slow', 'Extra') - 0.2, GOLD, 1.0, True), cov('X3', 'O5', W('p3slow', 'tags'), W('p3slow', 'Kickout') - 0.2, GOLD), ring('X5', W('p3slow', 'big') - 0.1, W('p3slow', 'Kickout'), GOLD, 0.95),
                                                         ring('X3', W('p3slow', 'controlled') - 0.1, t1, GOLD, 1.0, True)]
         + ([ring('X2', W('p3slow', 'Kickout') - 0.1, t1, GOLD, 1.0), ring('X1', W('p3slow', 'Extra') + 0.3, t1, WHITE, 0.95)] if V10 else []),
         [pin('X3', 'TAGS THE ROLLER', W('p3slow', 'tags') - 0.1, W('p3slow', 'big') - 0.1, 'gold'), pin('X5', 'RECOVERS', W('p3slow', 'big'), W('p3slow', 'Kickout'), 'white'), pin('O3', 'EXTRA PASS', W('p3slow', 'Extra'), W('p3slow', 'controlled') - 0.1, 'white'), pin('X3', 'CONTROLLED CLOSEOUT', W('p3slow', 'controlled'), t1, 'gold')]
         + ([pin('X2', 'NEW LOW MAN', W('p3slow', 'Kickout'), t1, 'gold')] if V10 else []))
    item('badge', S('p3slow') - 0.1, t1, text='REPLAY · ANALYSIS')
    # summary: seven principles
    cut['summary'] = r3(S('sum') - 0.2)
    cut['outro'] = r3(W('outro', 'E2A') - 0.06 - 0.40 + 0.07) if V9 else r3(W('outro', 'More') - 0.4)   # V9: card = voice onset - 0.40 s
    t0, t1 = cut['summary'], cut['outro']
    clip('11-summary', t0, t1, 'pos1', [(t0, 1.4), (t1, 7.6)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std('pos1', t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='SEVEN PRINCIPLES', items=[
        {'text': 'SEE THE BALL AND YOUR MAN', 'at': r3(W('sum', 'See') - 0.1)}, {'text': 'PROTECT THE BASKET', 'at': r3(W('sum', 'Protect') - 0.1)},
        {'text': 'STUNT, THEN RECOVER', 'at': r3(W('sum', 'Stunt') - 0.1)}, {'text': 'THE LOW MAN HELPS', 'at': r3(W('sum', 'low') - 0.1)},
        {'text': 'ROTATE TOGETHER', 'at': r3(W('sum', 'Rotate') - 0.1)}, {'text': 'COMMUNICATE', 'at': r3(W('sum', 'Communicate') - 0.1)},
        # V9 (owner 28 Dec): 'recover' is said twice ("Stunt, then recover" and "Recover under control"): the 7th principle
        # lights on its OWN phrase (2nd occurrence, followed by "under control"), never on the first one
        {'text': 'RECOVER UNDER CONTROL', 'at': r3(W('sum', 'Recover', 1) - 0.1)}])
    _at = [x['at'] for x in learn[-1]['items']]
    assert _at == sorted(_at) and len(set(_at)) == 7, ('seven principles must light one by one, in order', _at)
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
    ap.add_argument('--script', default='script.json')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music, a.script)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
