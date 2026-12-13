#!/usr/bin/env python3
"""E2A LEARN 023 - How to Attack a Matchup Zone (E2AL-023). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer. No new components: area discs (openSpace), coverage links,
zone links / group bands (the traditional 2-3), previous-position marks (the releaser returns), routes, rings, pins
(the defenders' calls "YOURS!" / "GOT HIM!"), and the Learn items.

ONE variant all the way: the 2-3 MATCH-UP that mirrors the set (vs 1-2-2: one on the point, one per wing, two back),
rules in learn/lib/matchup.py. Audio-first: every cut / freeze / slow motion / graphic is anchored to narration words
(one Nathaniel take, _voice.py -> e2al023.fit.words.json). Chapter cards sit in the >= 3 s pauses.

  python3 learn/episodes/E2AL-023/_gen-e2al023.py --out /tmp/e2al23/props.json --meta /tmp/e2al23/meta.json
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
PL = {k.replace('e2al23-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
AREA = {'X1': (0.0, 7.6), 'X2': (3.9, 6.2), 'X3': (-3.9, 6.2), 'X4': (-3.3, 2.2), 'X5': (2.6, 2.1)}
SPOTS = {'O1': (0, 8.9), 'O2': (5.0, 6.9), 'O3': (-5.0, 6.9), 'O4': (-6.85, 1.3), 'O5': (3.05, 1.95)}
CHAPTERS = ['Introduction', 'Recognizing a matchup zone', 'Traditional zone vs matchup zone', 'Defensive responsibilities',
            'Offensive spacing', 'Using cutters to create confusion', 'Screening defensive responsibilities', 'Attacking defensive exchanges',
            'Overloading one side', 'High post and short corner', 'Practical game situations', 'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 8, 12, 17, 20, 24, 28, 32, 36, 40, 43, 48]
NCH = len(CHAPTERS)
CARD = 2.35


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=38, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 9.8)
CAM_MAIN = cam(COURT)
CAM_HIGH = cam(COURT, pitch=58)                              # near-overhead: shapes, areas, spacing
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))       # panel on the right
CAM_LPANEL = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))      # panel on the left
CAM_HPANEL = cam(COURT, pitch=58, safe=(0.03, 0.34, 0.12, 0.09))
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
LEFT = (-7.3, 1.5, 0.3, 9.4)                                 # the cut side: point, left slot, wing, corner, lane
CAM_LEFT = cam(LEFT, pitch=40, yaw=-10, safe=(0.05, 0.05, 0.13, 0.12))
CAM_LEFT_P = cam(LEFT, pitch=40, yaw=-10, safe=(0.05, 0.36, 0.13, 0.12))
BASE = (-7.3, 7.3, 0.0, 5.6)                                 # the baseline: runner, screen, corners
CAM_BASE = cam(BASE, pitch=44, yaw=0, safe=(0.05, 0.05, 0.14, 0.12))
CAM_BASE_OUT = cam((-7.3, 7.3, 0.0, 9.4), pitch=44, yaw=0, safe=(0.05, 0.05, 0.14, 0.12))   # V2 (SYS-9): the outlet O1 at the top stays in frame
RIGHT = (-1.5, 7.3, 0.3, 9.4)
CAM_RIGHT = cam(RIGHT, pitch=40, yaw=10, safe=(0.05, 0.05, 0.13, 0.12))
POST = (-5.6, 3.2, 0.2, 7.2)                                 # high post + short corner
CAM_POST = cam(POST, pitch=42, yaw=-8, safe=(0.05, 0.05, 0.14, 0.12))
CAM_POST_P = cam(POST, pitch=42, yaw=-8, safe=(0.05, 0.36, 0.14, 0.12))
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
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.5, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
links = lambda fr, to: {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X4', 'X5']], 'links2': [['X1', 'X3'], ['X2', 'X5']], 'color': WHITE,
                        'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': False, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}


def areas(fr, to, ids=DEF, color=WHITE, r=1.55):
    """each match-up defender's area (where he lives and returns to)"""
    return [space(*AREA[x], fr, to, r, color) for x in ids]


def covs(fr, to, pairs=(('X1', 'O1'), ('X2', 'O2'), ('X3', 'O3'), ('X4', 'O4'), ('X5', 'O5')), color=WHITE):
    return [cov(a, b, fr, to, color) for a, b in pairs]


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def calls(k, hold=1.3, skip=(), tone='gold'):
    return [ppin(c['player'], f'"{c["text"]}"', c['t'], c['t'] + hold, tone) for c in CALLS[k] if c['text'] not in skip]


def fix_words(words):
    """Scribe placed line 45's last word ('him.') after the 2.4 s pause (the audio says it before the pause): put it back
    right after 'behind' so the line ends where the voice ends."""
    for i in range(1, len(words) - 1):
        w, p = words[i], words[i - 1]
        if w['line'] == p['line'] and w['start'] - p['end'] > 1.5 and words[i + 1]['line'] != w['line']:
            w['start'], w['end'] = r3(p['end'] + 0.01), r3(p['end'] + 0.1)
    return words


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    words = fix_words(words)
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS, LAG = [], [], {}, {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Playback speed capped at maxv (the play lags
        rather than speeds up), play time clamped to the play (freeze on the last frame). Overlays may carry pfrom/pto
        (PLAY times) instead of from/to."""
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

        def conv(lst):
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

    std = lambda fr=None, to=None: markers(fr, to)
    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    mu = M['id-mu']
    H = mu['handoff']                                       # the exchange: X1 hands the cutter O1 to X4
    CUT0 = mu['cut']

    # =========================================================================================== 00 COLD OPEN
    t0, t1 = 0.0, cut['ch1']
    gI = W(0, 'It')
    clip('00-open', t0, t1, 'id-mu', [(t0, 0.2), (gI - 0.1, CUT0 + 0.3), (W(0, 'guards') + 0.1, H - 0.2), (W(0, 'like', 1) + 0.3, H + 0.6), (t1, H + 2.2)],
         [key(0, CAM_INTRO), key(gI - 0.4, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(gI - 0.6, t1) + calls('id-mu', skip=('SWITCH!',)) + [route('O1', CUT0, H + 1.4, gI - 0.3, t1, GOLD), ring('X1', gI - 0.2, t1, GOLD, 1.0, True)],
         maxv=0.85)
    item('intro', 0, gI - 0.5, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK', 'A MATCHUP ZONE'],
         sub='It looks like a zone. It guards you like man-to-man.', code='E2AL-023')
    item('point', gI - 0.3, t1 + 0.2, heading='A matchup zone', items=[
        {'text': 'Looks like a zone', 'at': r3(W(0, 'zone', 1) - 0.1)}, {'text': 'Guards like man-to-man', 'at': r3(W(0, 'guards') - 0.05)}])

    # =========================================================================================== CH1 INTRODUCTION
    card(1, 'Two defenses in one')
    t0, t1 = cut['ch1'], r3(S(2) - 0.2)
    gO = W(1, 'only')
    clip('01-areas', t0, t1, 'base', [(t0, 0.0), (t1, 0.4)], [key(t0, CAM_HIGH), key(t1, push(CAM_HPANEL, 0.98), 'linear')],
         markers(t0, t1) + covs(W(1, 'Every') - 0.1, t1) + areas(gO - 0.1, t1))
    item('point', W(1, 'mixes') - 0.2, t1 + 0.2, heading='Two defenses in one', items=[
        {'text': 'Every defender guards a player', 'at': r3(W(1, 'Every') - 0.05)},
        {'text': '…only inside his own area', 'at': r3(gO - 0.05), 'tone': 'white'}])
    t0, t1 = r3(S(2) - 0.2), r3(S(3) - 0.2)
    gH = W(2, 'handoff')
    clip('01-handoff', t0, t1, 'id-mu', [(t0, CUT0 - 0.2), (W(2, 'leave') + 0.2, CUT0 + 0.6), (W(2, 'hands') + 0.1, H - 0.1), (gH - 0.1, H + 0.3),
                                         (W(2, 'weakest') + 0.3, H + 0.6), (t1, H + 1.2)],
         [key(t0, CAM_LEFT), key(t1, push(CAM_LEFT, 0.95), 'linear')],
         markers(t0, t1) + areas(t0, t1, ('X1', 'X4')) + calls('id-mu', skip=('SWITCH!',)) +
         [route('O1', CUT0, H + 1.2, t0, t1, GOLD), ring('O1', gH - 0.2, t1, GOLD, 1.0, True)],
         [pin('X1', 'HIS AREA ENDS', W(2, 'leave') + 0.1, W(2, 'hands') - 0.1, 'white')], maxv=0.7)
    item('caption', gH - 0.2, t1, text='THE HANDOFF', sub='the weakest moment of the defense')
    t0, t1 = r3(S(3) - 0.2), cut['ch2']
    clip('01-version', t0, t1, 'base', [(t0, 0.3), (t1, 0.5)], [key(t0, CAM_HPANEL), key(t1, push(CAM_HPANEL, 0.97), 'linear')],
         markers(t0, t1) + covs(W(3, 'matches') - 0.2, t1, color=GOLD))
    item('point', S(3) - 0.1, t1 + 0.2, heading='One version, not all of them', items=[
        {'text': 'Matchup zones are not all the same', 'at': r3(W(3, 'not') - 0.1)},
        {'text': 'This lesson: the 2-3 matchup', 'at': r3(W(3, 'twothree') - 0.1)},
        {'text': 'It matches your set', 'at': r3(W(3, 'matches') - 0.1), 'tone': 'white'}])

    # =========================================================================================== CH2 RECOGNIZING
    card(2, 'One test: watch the cutter\'s defender')
    t0, t1 = cut['ch2'], r3(S(6) - 0.2)
    gF = W(5, 'Five')
    clip('02-set', t0, t1, 'base', [(t0, 0.0), (t1, 0.35)], [key(t0, CAM_HIGH), key(gF, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + [ftext('POINT', 1.9, 9.35, W(4, 'onetwotwo') - 0.1, gF, 0.42), ftext('WING', 5.0, 8.15, W(4, 'onetwotwo'), gF, 0.42),
                            ftext('WING', -5.0, 8.15, W(4, 'onetwotwo'), gF, 0.42), ftext('CORNER', -6.0, 0.35, W(4, 'onetwotwo') + 0.1, gF, 0.42),
                            ftext('POST', 3.05, 0.55, W(4, 'onetwotwo') + 0.1, gF, 0.42)] + covs(gF + 0.1, t1))
    item('caption', S(4), gF - 0.2, text='1-2-2 SET', sub='point · two wings · corner · post')
    item('caption', gF, t1, text='ONE ON ONE', sub='it looks like man-to-man')
    t0, t1 = r3(S(6) - 0.2), cut['ch3']
    gL = W(7, 'lane')
    gT = W(7, 'Then')
    gR = W(7, 'returns')
    clip('02-test', t0, t1, 'id-mu', [(t0, 0.5), (W(6, 'cutter') + 0.1, CUT0 + 0.1), (W(6, 'watch') + 0.2, CUT0 + 0.5), (gL - 0.1, H - 0.35), (gT, H - 0.05),
                                      (W(7, 'go') + 0.2, H + 0.4), (gR + 0.3, H + 1.25), (W(7, 'matchup') + 0.3, H + 2.0), (t1, DUR['id-mu'])],
         [key(t0, CAM_MAIN), key(W(6, 'watch') - 0.2, CAM_LEFT_P), key(t1, CAM_LEFT_P)],
         markers(t0, t1) + passes('id-mu', t0, t1) + [route('O1', CUT0, H + 1.5, W(6, 'cutter') - 0.2, t1, GOLD), ring('X1', W(6, 'watch') - 0.1, t1, GOLD, 1.05, True),
                                                      ftext('LANE LINE', -2.45, 5.25, gL - 0.3, gR, 0.5, GOLD)] + areas(gR - 0.2, t1, ('X1',)) +
         [prev(['X1'], H, H + 1.6, gR - 0.2, t1)] + calls('id-mu', skip=('SWITCH!',)),
         [pin('X1', 'FOLLOWS', W(7, 'follows') - 0.1, gT - 0.1, 'gold'), pin('X1', 'LETS GO', gT, gR - 0.1, 'gold'), pin('X1', 'RETURNS TO HIS AREA', gR, t1, 'gold')],
         maxv=0.85)
    item('badge', W(6, 'watch') - 0.2, W(7, 'matchup') - 0.3, text='SLOW MOTION')
    item('caption', W(7, 'That'), t1, text='FOLLOWS · LETS GO · RETURNS', sub='that is a matchup zone')

    # =========================================================================================== CH3 TRADITIONAL VS MATCHUP
    card(3, 'Same five players, different shape')
    t0, t1 = cut['ch3'], r3(S(10) - 0.2)
    gS = W(9, 'split')
    clip('03-zone', t0, t1, 'trad', [(t0, 0.0), (W(8, 'shape') + 0.1, 0.5), (gS, 0.6), (t1, 1.4)], [key(t0, CAM_HIGH), key(t1, CAM_HIGH)],
         markers(t0, t1) + [links(W(8, 'shape') - 0.2, t1), band(['X1', 'X2'], W(8, 'two') - 0.1, gS - 0.2), band(['X3', 'X4', 'X5'], W(8, 'three') - 0.1, gS - 0.2),
                            space(4.6, 7.0, W(9, 'wings') - 0.1, t1, 1.0), space(-4.6, 7.0, W(9, 'wings') - 0.1, t1, 1.0)],
         [pin('X1', 'SPLIT THE POINT', gS, t1, 'white')])
    item('caption', S(8), gS - 0.2, text='TRADITIONAL 2-3 ZONE', sub='two up · three down')
    item('caption', W(9, 'wings') - 0.2, t1, text='OPEN GAPS ON THE WINGS', tone='red')   # V2 SYS-7: shorter (2.4 s on screen)
    t0, t1 = r3(S(10) - 0.2), r3(S(11) - 0.2)
    clip('03-mu', t0, t1, 'base', [(t0, 0.0), (t1, 0.6)], [key(t0, CAM_HIGH), key(t1, CAM_HIGH)],
         markers(t0, t1) + [ring('X1', W(10, 'point') - 0.2, t1, GOLD, 1.0), ring('X2', W(10, 'each') - 0.1, t1, GOLD, 1.0), ring('X3', W(10, 'each') - 0.1, t1, GOLD, 1.0)] +
         covs(W(10, 'point') - 0.2, t1, (('X1', 'O1'),), GOLD) + covs(W(10, 'each') - 0.1, t1, (('X2', 'O2'), ('X3', 'O3')), GOLD))
    item('caption', S(10), t1, text='THE MATCHUP CHANGES ITS SHAPE', sub='one on the point · one on each wing · no easy gaps')
    t0, t1 = r3(S(11) - 0.2), cut['ch4']
    gM = W(11, 'mantoman')
    gU = W(11, 'matchup')
    clip('03-a-zone', t0, gM - 0.2, 'id-zone', [(t0, CUT0 - 0.1), (gM - 0.2, H + 0.2)], [key(t0, CAM_LEFT), key(gM - 0.2, CAM_LEFT)],
         markers(t0, gM - 0.2) + [route('O1', CUT0, H + 1.0, t0, gM - 0.2, GOLD), ring('X1', t0, gM - 0.2, WHITE, 1.0)], maxv=1.0)
    clip('03-b-man', gM - 0.2, gU - 0.2, 'id-man', [(gM - 0.2, CUT0 - 0.1), (gU - 0.2, H + 0.4)], [key(gM - 0.2, CAM_LEFT), key(gU - 0.2, CAM_LEFT)],
         markers(gM - 0.2, gU - 0.2) + [route('O1', CUT0, H + 1.2, gM - 0.2, gU - 0.2, GOLD), cov('X1', 'O1', gM - 0.2, gU - 0.2, WHITE)], maxv=1.0)
    clip('03-c-mu', gU - 0.2, t1, 'id-mu', [(gU - 0.2, CUT0 - 0.1), (W(11, 'space') + 0.4, H + 0.6), (t1, H + 1.8)], [key(gU - 0.2, CAM_LEFT), key(t1, CAM_LEFT)],
         markers(gU - 0.2, t1) + [route('O1', CUT0, H + 1.4, gU - 0.2, t1, GOLD), ring('X1', gU, t1, GOLD, 1.0, True)] + areas(W(11, 'space') - 0.2, t1, ('X1', 'X4')) +
         calls('id-mu', skip=('SWITCH!',)), maxv=1.0)
    item('caption', t0 + 0.1, gM - 0.25, text='ZONE: GUARDS SPACE')   # V2 SYS-7: sub-line dropped (1.8 s on screen)
    item('caption', gM - 0.15, gU - 0.25, text='MAN-TO-MAN: GUARDS PLAYERS', sub='he follows')   # V2 SYS-7
    item('caption', gU - 0.15, t1, text='MATCHUP: PLAYERS, INSIDE A SPACE', sub='he follows, then lets go', tone='gold')

    # =========================================================================================== CH4 RESPONSIBILITIES
    card(4, 'Know the rules of this version')
    t0, t1 = cut['ch4'], r3(S(14) - 0.2)
    gB = W(13, 'Off')
    clip('04-rules', t0, t1, 'base', [(t0, 0.0), (W(13, 'pressure') + 0.2, 0.68), (gB, 0.75), (W(13, 'gaps') + 0.3, 1.6), (t1, 2.0)],
         [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
         markers(t0, t1) + [ring('X1', W(13, 'ball') - 0.1, gB - 0.1, GOLD, 1.05, True), ring('X2', W(13, 'pressure') - 0.05, gB - 0.1, GOLD, 1.05, True)] +
         [ring(x, gB, t1, WHITE, 0.95) for x in ('X1', 'X3', 'X4', 'X5')],
         [pin('X2', 'PRESSURE', W(13, 'pressure') - 0.1, gB - 0.1, 'gold'), pin('X3', 'SINKS', W(13, 'sink') - 0.05, t1, 'white'),
          pin('X1', 'SINKS', W(13, 'sink') + 0.1, t1, 'white')], maxv=0.9)
    item('point', S(12) - 0.1, t1 + 0.2, heading='The rules of this version', items=[
        {'text': 'On the ball: pressure', 'at': r3(W(13, 'On') - 0.05)}, {'text': 'Off the ball: sink to the gaps', 'at': r3(gB - 0.05)}])
    t0, t1 = r3(S(14) - 0.2), r3(S(15) - 0.2)
    gHd = W(14, 'handed')
    clip('04-handoff', t0, t1, 'id-mu', [(t0, CUT0 - 0.1), (W(14, 'lane') + 0.2, H - 0.3), (gHd + 0.1, H + 0.2), (W(14, 'returns') + 0.3, H + 1.1), (t1, H + 1.8)],
         [key(t0, CAM_LEFT_P), key(t1, CAM_LEFT_P)],
         markers(t0, t1) + [route('O1', CUT0, H + 1.4, t0, t1, GOLD), ftext('LANE LINE', -2.45, 5.25, t0, gHd, 0.5, GOLD)] + areas(W(14, 'returns') - 0.2, t1, ('X1',)) +
         [prev(['X1'], H, H + 1.6, W(14, 'returns') - 0.2, t1)] + calls('id-mu', skip=('SWITCH!',)), maxv=0.8)
    item('point', S(14) - 0.1, t1 + 0.2, heading='A cutter', items=[
        {'text': 'Followed to the lane line', 'at': r3(W(14, 'followed') - 0.05)}, {'text': 'Handed to the back line', 'at': r3(gHd - 0.05)},
        {'text': 'The defender returns to his area', 'at': r3(W(14, 'returns') - 0.1)}])
    t0, t1 = r3(S(15) - 0.2), r3(S(16) - 0.2)
    clip('04-ask', t0, t1, 'id-mu', [(t0, CUT0 + 0.5), (t1, CUT0 + 0.5001)], [key(t0, CAM_LEFT), key(t1, push(CAM_LEFT, 0.93), 'linear')],
         markers(t0, t1) + [ring('X1', W(15, 'following') - 0.1, t1, GOLD, 1.05, True), cov('X1', 'O1', W(15, 'following') - 0.1, t1, GOLD)] +
         areas(W(15, 'area') - 0.1, t1, ('X1',), GOLD))
    item('badge', S(15) - 0.1, t1, text='FREEZE')
    item('caption', W(15, 'Is') - 0.1, t1, text='FOLLOWING HIM · OR PROTECTING AN AREA?')
    t0, t1 = r3(S(16) - 0.2), cut['ch5']
    gN = W(16, 'Never')
    gFo = W(16, 'Follows', 2)
    clip('04-test-man', t0, gN - 0.15, 'id-man', [(t0, CUT0 + 0.2), (gN - 0.15, H + 0.6)], [key(t0, CAM_LEFT), key(gN - 0.15, CAM_LEFT)],
         markers(t0, gN - 0.15) + [route('O1', CUT0, H + 1.0, t0, gN - 0.15, GOLD), cov('X1', 'O1', t0, gN - 0.15, WHITE)], maxv=1.1)
    clip('04-test-zone', gN - 0.15, gFo - 0.15, 'id-zone', [(gN - 0.15, CUT0 + 0.2), (gFo - 0.15, H + 0.4)], [key(gN - 0.15, CAM_LEFT), key(gFo - 0.15, CAM_LEFT)],
         markers(gN - 0.15, gFo - 0.15) + [route('O1', CUT0, H + 1.0, gN - 0.15, gFo - 0.15, GOLD), ring('X1', gN, gFo - 0.15, WHITE, 1.0)], maxv=1.1)
    clip('04-test-mu', gFo - 0.15, t1, 'id-mu', [(gFo - 0.15, CUT0 + 0.2), (W(16, 'go') + 0.3, H + 0.5), (t1, H + 1.6)], [key(gFo - 0.15, CAM_LEFT), key(t1, CAM_LEFT)],
         markers(gFo - 0.15, t1) + [route('O1', CUT0, H + 1.2, gFo - 0.15, t1, GOLD), ring('X1', gFo, t1, GOLD, 1.0, True)] + calls('id-mu', skip=('SWITCH!',)), maxv=1.0)
    item('caption', S(16), gN - 0.2, text='ALWAYS FOLLOWS', sub='man-to-man')   # V2 SYS-7: shorter (pairs with NEVER FOLLOWS)
    item('caption', gN - 0.1, gFo - 0.2, text='NEVER FOLLOWS', sub='a zone')
    item('caption', gFo - 0.1, t1, text='FOLLOWS, THEN LETS GO', sub='a matchup', tone='gold')

    # =========================================================================================== CH5 SPACING
    card(5, 'One attacker in each area')
    t0, t1 = cut['ch5'], cut['ch6']
    clip('05-spacing', t0, t1, 'base', [(t0, 0.0), (t1, 0.3)], [key(t0, CAM_HIGH), key(S(18), CAM_HIGH), key(t1, push(CAM_HIGH, 0.97), 'linear')],
         markers(t0, t1) + [space(*SPOTS[o], W(17, 'each') - 0.1 + 0.08 * i, t1, 0.85, GOLD) for i, o in enumerate(OFF)] +
         [ftext('4–5 M', 2.6, 8.55, W(17, 'four') - 0.1, S(18) - 0.1, 0.42, GOLD), ftext('4–5 M', -2.6, 8.55, W(17, 'four') - 0.1, S(18) - 0.1, 0.42, GOLD)] +
         covs(W(18, 'one') - 0.1, S(19) - 0.2) + [ring('X4', W(18, 'handoff') - 0.1, S(19) - 0.2, WHITE, 1.0, True)])
    item('caption', S(17), S(18) - 0.2, text='SPACING FIRST', sub='4–5 meters apart')
    item('caption', S(18), S(19) - 0.2, text='ONE DEFENDER CANNOT GUARD TWO', sub='every handoff is a long way')
    item('point', S(19) - 0.1, t1 + 0.2, side='left', heading='Fill the spots', items=[
        {'text': 'The top', 'at': r3(W(19, 'top') - 0.05)}, {'text': 'Both wings', 'at': r3(W(19, 'wings') - 0.05)},
        {'text': 'The corner', 'at': r3(W(19, 'corner') - 0.05)}, {'text': 'One on the block', 'at': r3(W(19, 'block') - 0.2)}])

    # =========================================================================================== CH6 CUTTERS
    card(6, 'Every cut forces a decision')
    c = M['cut']
    t0, t1 = cut['ch6'], cut['ch7']
    gX = W(23, 'Three')
    clip('06-cut', t0, t1, 'cut', [(t0, 0.0), (W(21, 'passes') + 0.1, c['entry'] - 0.05), (W(21, 'cuts') + 0.1, c['cut'] + 0.3), (W(21, 'corner') + 0.3, c['cut'] + 1.0),
                                   (W(22, 'lane') + 0.1, c['handoff'] - 0.3), (W(22, 'hands') + 0.2, c['handoff'] + 0.1), (W(22, 'fill') + 0.2, c['handoff'] + 0.9),
                                   (gX, c['handoff'] + 1.2), (W(23, 'moment') + 0.2, c['handoff'] + 1.6), (t1, c['handoff'] + 2.4)],
         [key(t0, CAM_MAIN), key(W(21, 'cuts') - 0.2, CAM_LEFT_P), key(gX - 0.2, CAM_LEFT_P), key(gX + 0.2, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('cut', t0, gX) + [route('O1', c['cut'], c['handoff'] + 1.2, W(21, 'cuts') - 0.2, t1, GOLD),
                                                   route('O3', c['cut'] + 0.5, c['handoff'] + 1.0, W(22, 'fill') - 0.2, t1, WHITE, True),
                                                   route('O4', c['cut'] + 0.9, c['handoff'] + 1.4, W(22, 'fill') - 0.2, t1, WHITE, True)] +
         [ring(x, gX - 0.1, t1, GOLD, 1.05, True) for x in ('X1', 'X3', 'X4')] + calls('cut'),
         [pin('X1', 'FOLLOWS', W(22, 'follows') - 0.1, W(22, 'hands') - 0.1, 'gold')], maxv=0.8)
    item('caption', S(20), W(21, 'passes') - 0.2, text='CUTTING: YOUR BEST WEAPON')
    item('badge', W(22, 'follows') - 0.2, gX - 0.2, text='SLOW MOTION')
    item('caption', gX, t1, text='THREE EXCHANGES AT ONCE', sub='for a moment, nobody is sure who guards whom')

    # =========================================================================================== CH7 SCREEN THE RESPONSIBILITY
    card(7, 'Screen the defender who has to follow')
    s = M['screen']
    t0, t1 = cut['ch7'], cut['ch8']
    gSc = W(26, 'screens')
    gSt = W(27, 'stays')
    clip('07-screen', t0, t1, 'screen', [(t0, 0.3), (S(25), s['run'] - 0.2), (W(25, 'follows') + 0.2, s['run'] + 1.3), (gSc - 0.1, s['contact'] - 0.5),
                                         (gSc + 0.4, s['contact'] + 0.05), (W(26, 'leave') + 0.1, s['contact'] + 0.2), (S(27) - 0.2, s['contact'] + 0.4),
                                         (W(27, 'corner') + 0.2, s['corner_c'] + 0.05), (W(27, 'shot') + 0.3, s['shot'] + 0.2), (t1, DUR['screen'])],
         [key(t0, CAM_MAIN), key(S(25) - 0.2, CAM_BASE_OUT), key(t1, CAM_BASE_OUT)],
         markers(t0, t1) + [route('O4', s['run'], s['corner'], S(25) - 0.1, t1, GOLD), route('X4', s['run'], s['contact'], W(25, 'follows') - 0.1, gSt, WHITE, True),
                            ring('O5', gSc - 0.2, gSt, GOLD, 1.0), ring('X5', W(26, 'next') - 0.1, t1, WHITE, 1.05, True)] + passes('screen', S(27), t1, GOLD) + calls('screen'),
         [pin('X4', 'FOLLOWS', W(25, 'follows') - 0.1, gSc - 0.1, 'white'), pin('O5', 'SCREENS THE FOLLOWER', gSc, W(26, 'next') - 0.1, 'gold'),
          pin('X5', 'LEAVE THE POST · OR GIVE UP THE CORNER', W(26, 'next'), gSt - 0.1, 'white'), pin('X5', 'STAYS HOME', gSt, W(27, 'Open') - 0.1, 'white'),
          pin('O4', 'OPEN', W(27, 'Open') - 0.1, W(27, 'Screen') - 0.1, 'gold')], maxv=0.85)
    item('caption', S(24) - 0.1, S(25) - 0.2, text='SCREEN THE DEFENDER WHO FOLLOWS')
    item('caption', W(27, 'Screen'), t1, text='SCREEN THE RESPONSIBILITY', sub='not the nearest man', tone='gold')

    # =========================================================================================== CH8 ATTACK THE EXCHANGE
    card(8, 'An exchange is a moment')
    t0, t1 = cut['ch8'], r3(S(31) - 0.2)
    gTop = W(29, 'top')
    clip('08-exchange', t0, t1, 'cut', [(t0, c['cut'] + 0.3), (W(28, 'moment') + 0.2, c['handoff'] - 0.1), (S(29) - 0.1, c['handoff'] + 0.4),
                                        (W(29, 'exchange') + 0.2, c['handoff'] + 1.0), (gTop + 0.1, c['rev1'] + 0.3), (W(29, 'wing') + 0.3, c['rev2'] + 0.3),
                                        (S(30) - 0.1, c['rev2_c'] - 0.1), (W(30, 'lane') + 0.2, c['rev2_c'] + 0.1), (W(30, 'Catch') + 0.1, c['rev2_c'] + 0.25),
                                        (W(30, 'shoot') + 0.4, c['shot'] + 0.3), (t1, DUR['cut'])],
         [key(t0, CAM_MAIN), key(S(30) - 0.3, CAM_MAIN), key(S(30), CAM_LEFT), key(t1, CAM_LEFT)],
         markers(t0, t1) + calls('cut') + passes('cut', t0, t1, GOLD, c['rev1'] - 0.1) + [ring('X3', S(30) - 0.2, t1, RED, 1.05, True),
                                                                                       route('X3', c['rev2'] - 0.3, c['shot'] + 0.2, S(30) - 0.2, t1, RED)],
         [pin('X3', 'STILL COMING BACK', W(30, 'still') - 0.1, W(30, 'Catch') - 0.1, 'red'), pin('O4', 'CATCH · SHOOT', W(30, 'Catch') - 0.05, t1, 'gold')], maxv=1.0)
    item('caption', S(28), S(29) - 0.2, text='AN EXCHANGE IS A MOMENT', sub='attack it while it happens')
    item('caption', gTop - 0.2, S(30) - 0.2, text='BALL MOVES FAST', sub='to the top · to the wing')
    t0, t1 = r3(S(31) - 0.2), cut['ch9']
    cd = M['cut-drive']
    clip('08-drive', t0, t1, 'cut-drive', [(t0, cd['rev2_c'] - 0.4), (W(31, 'drive') + 0.1, cd['drive'] + 0.2), (W(31, 'help') + 0.2, cd['drive'] + 1.3),
                                           (W(31, 'corner') + 0.1, cd['kick'] + 0.3), (W(31, 'open') + 0.3, cd['shot'] + 0.2), (t1, cd['shot'] + 1.0)],
         [key(t0, CAM_LEFT), key(t1, CAM_LEFT)],
         markers(t0, t1) + passes('cut-drive', t0, t1, GOLD, cd['drive']) + calls('cut-drive', skip=('YOURS!', 'GOT HIM!', 'SWITCH!')) +
         [route('O4', cd['drive'], cd['kick'], t0, t1, GOLD), ring('X4', W(31, 'back') - 0.1, t1, RED, 1.0), ring('O1', W(31, 'corner') - 0.2, t1, GOLD, 1.0, True)],
         [pin('O4', 'DRIVES THE CLOSEOUT', W(31, 'drive') - 0.1, W(31, 'back') - 0.1, 'gold')], maxv=1.05)
    item('caption', S(31), t1, text='HE RECOVERS? DRIVE THE CLOSEOUT', sub='the back line helps · the corner is open')

    # =========================================================================================== CH9 OVERLOAD
    card(9, 'Four on the ball side, one on the weak side')
    o = M['overload']
    t0, t1 = cut['ch9'], cut['ch10']
    gLo = W(35, 'Long')
    clip('09-overload', t0, t1, 'overload', [(t0, 0.3), (W(32, 'Four') + 0.1, o['handoff'] + 0.5), (W(32, 'weak') + 0.3, o['overload'] - 0.2),
                                             (S(33), o['overload'] + 0.1), (W(33, 'lane') + 0.3, o['corner'] + 0.4), (S(34), o['corner_c']),
                                             (W(34, 'corner') + 0.2, o['back'] - 0.1), (W(34, 'wing') + 0.3, o['back_c'] + 0.1), (W(34, 'skip') + 0.2, o['skip'] + 0.25),
                                             (S(35) - 0.1, o['skip_c'] - 0.25), (gLo, o['skip_c'] + 0.1), (W(35, 'shot') + 0.4, o['shot'] + 0.35), (t1, DUR['overload'])],
         [key(t0, CAM_HIGH), key(S(34) - 0.4, CAM_HIGH), key(S(34), CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('overload') + passes('overload', S(34) - 0.2, t1, GOLD, o['corner'] - 0.1) +
         [route('O3', 0.8, o['overload'], W(32, 'Overload') - 0.2, S(34), GOLD), band(['O1', 'O2', 'O3', 'O5'], W(32, 'Four') - 0.1, S(34) - 0.2, GOLD, 0.14),
          ring('O4', W(32, 'one') - 0.1, t1, GOLD, 1.0), ring('X3', W(33, 'One') - 0.1, t1, RED, 1.05, True)],
         [pin('X3', 'ALONE ON THE WEAK SIDE', W(33, 'One') - 0.1, S(34) - 0.2, 'red'), pin('X3', 'RIM OR SHOOTER?', S(35), W(35, 'Long') - 0.1, 'red'),
          pin('O4', 'LONG CLOSEOUT · OPEN SHOT', gLo, t1, 'gold')], maxv=1.05)
    item('caption', S(32), S(33) - 0.2, text='OVERLOAD ONE SIDE', sub='4 on the ball side · 1 on the weak side')
    item('caption', S(34), S(35) - 0.2, text='CORNER · BACK · SKIP')

    # =========================================================================================== CH10 HIGH POST
    card(10, 'The soft spot between the lines')
    hp = M['hipost']
    t0, t1 = cut['ch10'], cut['ch11']
    gSl = W(38, 'slides')
    clip('10-hipost', t0, t1, 'hipost', [(t0, 0.2), (W(36, 'soft') + 0.3, 0.9), (S(37), hp['flash'] - 0.1), (W(37, 'line') + 0.2, hp['hp'] + 0.3),
                                         (W(37, 'facing') + 0.3, hp['hp_c'] + 0.15), (W(38, 'steps') + 0.2, hp['hp_c'] + 0.3), (gSl + 0.3, hp['slide'] + 0.4),
                                         (S(39) - 0.2, hp['slide'] + 0.75), (W(39, 'open') + 0.1, hp['low'] - 0.05), (W(39, 'corner', 1) + 0.2, hp['low_c'] + 0.1),
                                         (W(39, 'finish') + 0.4, hp['gather']), (t1, DUR['hipost'])],
         [key(t0, CAM_POST_P), key(S(39) - 0.3, CAM_POST_P), key(t1, CAM_POST)],
         markers(t0, t1) + [space(0.2, 6.05, W(36, 'soft') - 0.2, W(37, 'line') + 0.3, 1.1, GOLD), route('O5', hp['flash'], hp['hp_c'], S(37) - 0.1, t1, GOLD),
                            ring('X4', gSl - 0.15, t1, RED, 1.0), space(-4.35, 0.95, W(39, 'short') - 0.2, W(39, 'corner', 1) + 0.4, 0.9, GOLD)] +
         passes('hipost', t0, t1, GOLD, hp['hp'] - 0.1) + calls('hipost'),
         [pin('O5', 'FACES THE RIM', W(37, 'facing') - 0.1, W(38, 'steps') - 0.1, 'gold'), pin('X5', 'STEPS UP', W(38, 'steps') - 0.1, gSl - 0.1, 'white'),
          pin('O4', 'SHORT CORNER', W(39, 'short') - 0.1, t1, 'gold')], maxv=1.05)
    item('point', S(36) - 0.1, S(37) + 1.0, heading='The high post', items=[
        {'text': 'Between the top and the back line', 'at': r3(W(36, 'between') - 0.05)}])
    item('caption', S(39), t1, text='HIGH POST → SHORT CORNER', sub='an easy finish')

    # =========================================================================================== CH11 GAME SPEED
    card(11, 'Put it together')
    t0, t1 = cut['ch11'], cut['ch12']
    clip('11-game', t0, t1, 'cut-drive', [(t0, 0.0), (S(41), 0.6), (t1, DUR['cut-drive'])], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + passes('cut-drive', t0, t1, GOLD) + calls('cut-drive') + [ring('O1', W(42, 'Kick') - 0.2, t1, GOLD, 1.05, True)], maxv=1.0)
    item('badge', S(40) - 0.1, t1, text='GAME SPEED')
    item('point', S(41) - 0.1, t1 + 0.2, side='left', heading='At game speed', items=[
        {'text': 'Pass · cut · fill', 'at': r3(W(41, 'Pass') - 0.05)}, {'text': 'The defense exchanges', 'at': r3(W(41, 'defense') - 0.05)},
        {'text': 'Quick reversal · drive', 'at': r3(W(41, 'Quick') - 0.05)}, {'text': 'Kick to the corner', 'at': r3(W(42, 'Kick') - 0.05), 'tone': 'white'}])

    # =========================================================================================== CH12 COMMON MISTAKES
    card(12, 'Mistake → correct execution')
    ms, mt, mp, mg, mi = M['m-static'], M['m-stand'], M['m-purpose'], M['m-spacing'], M['m-ignore']
    #     line corr  bad         kt (play t at the correction)  label                            good       pg (play t)            fix text                                  rings          cam
    MI = [(43, 'Cut', 'm-static', ms['contested'] + 0.3, 'TREATING IT LIKE A STATIC ZONE', 'cut', c['cut'] - 0.4, 'CUT · MAKE THEM EXCHANGE', ['O2', 'O1'], CAM_MAIN),
          (44, 'Pass', 'm-stand', mt['back'] - 0.2, 'STANDING STILL AFTER PASSING', 'id-mu', CUT0 - 0.5, 'PASS · CUT · MAKE HIM DECIDE', ['O1'], CAM_LEFT),
          (45, 'Cut', 'm-purpose', mp['stuck'] + 0.2, 'CUTTING WITHOUT PURPOSE', 'overload', 0.4, 'CUT TO EMPTY SPACE · FILL BEHIND', ['O3'], CAM_MAIN),
          (46, 'Keep', 'm-spacing', mg['stuck'] + 0.3, 'POOR SPACING', 'base', 0.2, 'KEEP 4–5 METERS APART', ['O3', 'O1'], CAM_HIGH),
          (47, 'Move', 'm-ignore', mi['stuck'] + 0.2, 'IGNORING DEFENSIVE EXCHANGES', 'cut', c['handoff'] + 0.6, 'MOVE THE BALL DURING THE EXCHANGE', ['O4'], CAM_MAIN)]
    for i, (k, cw, bad, kt, txt, good, pg, fix, rg, cm) in enumerate(MI):
        a = cut['ch12'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 47 else cut['ch13']
        gc = r3(W(k, cw) - 0.2)
        pb = max(0.0, kt - (gc - max(a, S(k) - 0.3)) * 0.95)
        clip(f'12-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc, kt)], [key(a, cm), key(gc, cm)],
             std(a, gc) + passes(bad, a, gc, GOLD) + [ring(p, S(k), gc, RED, 1.0) for p in rg[:1]] + calls(bad, tone='white'))
        gb = min(DUR[good], pg + (b - gc))
        clip(f'12-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, cm), key(b, cm)],
             std(gc, b) + passes(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.0) for p in rg[-1:]] + calls(good))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH13 KEY TAKEAWAYS
    card(13, 'Make the matchup decide')
    t0 = cut['ch13']
    cut['summary'] = r3(S(49) - 0.2)
    cut['outro'] = r3(W(50, 'More') - 0.4)
    t1 = cut['summary']
    clip('13-test', t0, t1, 'id-mu', [(t0, CUT0 - 0.2), (W(48, 'follows') + 0.2, H - 0.2), (W(48, 'go') + 0.4, H + 0.6), (t1, H + 1.8)],
         [key(t0, CAM_LEFT_P), key(t1, CAM_LEFT_P)],
         std(t0, t1) + [route('O1', CUT0, H + 1.4, t0, t1, GOLD), ring('X1', W(48, 'Watch') - 0.1, t1, GOLD, 1.05, True)] + calls('id-mu', skip=('SWITCH!',)), maxv=0.8)
    item('point', S(48) - 0.1, t1 + 0.2, heading='Recognize it first', items=[
        {'text': 'Watch the cutter\'s defender', 'at': r3(W(48, 'Watch') - 0.05)}, {'text': 'Follows, then lets go', 'at': r3(W(48, 'follows') - 0.05)},
        {'text': 'That is a matchup', 'at': r3(W(48, 'That') - 0.05), 'tone': 'white'}])
    t0, t1 = cut['summary'], cut['outro']
    clip('13-summary', t0, t1, 'overload', [(t0, o['back'] - 0.4), (t1, DUR['overload'])], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], std(t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'SPACE THE FLOOR', 'at': r3(W(49, 'Space') - 0.1)}, {'text': 'CUT WITH PURPOSE · FILL BEHIND', 'at': r3(W(49, 'Cut') - 0.1)},
        {'text': 'SCREEN THE RESPONSIBILITY', 'at': r3(W(49, 'Screen') - 0.1)}, {'text': 'ATTACK THE EXCHANGE', 'at': r3(W(49, 'Attack') - 0.1)},
        {'text': 'OVERLOAD AND SKIP', 'at': r3(W(49, 'Overload') - 0.1)}, {'text': 'USE THE HIGH POST', 'at': r3(W(49, 'Use') - 0.1)}])
    clip('14-end', t1, END, 'overload', [(t1, DUR['overload']), (END, DUR['overload'] + 0.0001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 2-3 MATCH-UP'})
    item('bug', gI + 0.4, cut['outro'])
    item('progress', gI, cut['outro'], marks=[r3(c_) for c_ in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
    # keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
    caps = sorted([o for o in learn if o['type'] == 'caption'], key=lambda o: o['from'])
    for c_, nx in zip(caps, caps[1:] + [None]):
        need = len((c_['text'] + ' ' + c_.get('sub', '')).replace('·', ' ').split()) / 3.3 + 0.6
        if c_['to'] - c_['from'] < need - 1e-3:
            c_['to'] = r3(min(c_['from'] + need, nx['from'] if nx else c_['from'] + need))
            if c_['to'] - c_['from'] < need - 0.05:
                print(f"SYS-7 short caption {c_['from']:.2f} {c_['to'] - c_['from']:.2f}s < {need:.2f}s: {c_['text']}", file=sys.stderr)
    pts = sorted([o for o in learn if o['type'] == 'point'], key=lambda o: o['from'])
    for c_, nx in zip(pts, pts[1:] + [None]):
        need = max(it['at'] + len(it['text'].replace('·', ' ').split()) / 3.3 + 0.6 for it in c_['items'])
        if c_['to'] < need - 1e-3:
            nxc = min([o['from'] + 0.2 for o in learn if o['type'] in ('chapter', 'card', 'diagram', 'summary', 'outro') and o['from'] > c_['from']] or [need])
            c_['to'] = r3(max(c_['to'], min(need, nx['from'] if nx else need, nxc)))
            if c_['to'] < need - 0.05:
                print(f"SYS-7 short point panel {c_['from']:.2f} '{c_['heading']}': last item {c_['to'] - max(i['at'] for i in c_['items']):.2f}s", file=sys.stderr)

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-023-attack-matchup-zone', 'title': 'E2A LEARN 023 - How to Attack a Matchup Zone', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'HIGH': CAM_HIGH, 'LEFT': CAM_LEFT, 'BASE': CAM_BASE, 'POST': CAM_POST, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al023.fit.words.json'))
    ap.add_argument('--voice', default='e2al023/mix.final.wav')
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
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters'], 'lag': meta['lag']}, indent=0))
