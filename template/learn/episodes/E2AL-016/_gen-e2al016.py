#!/usr/bin/env python3
"""E2A LEARN 016 - Closeouts and Defensive Footwork (E2AL-016). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). No new components.

Audio-first: every cut, freeze, slow motion and graphic is anchored to narration words of the ONE Nathaniel take
(e2al016.fit.words.json, written by _voice.py from the take + pauses.json). No spoken chapter titles: each chapter card
sits in a >= 2.4 s pause before the chapter's first line. Mistakes: MISTAKE #N on the error, THE RIGHT WAY on the
correction word (a 1.2-1.3 s pause inside each mistake line separates the two).

Plays: plays.py (learn/lib/closeout.py + helpkit.py), validated by validate_closeout.py, validate_man.py, test-play.

  python3 learn/episodes/E2AL-016/_gen-e2al016.py --out /tmp/e2al16/props.json --meta /tmp/e2al16/meta.json \
      [--voice e2al016/mix.final.wav]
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
PL = {k.replace('e2al16-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
CALLS = {k: (p.get('learnMeta') or {}).get('calls') or [] for k, p in PL.items()}
CO = {k: (p.get('learnMeta') or {}).get('closeouts') or [] for k, p in PL.items()}
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Intro', 'The stance', 'Footwork', 'The controlled closeout', 'Against a shooter', 'Against a driver',
            'Influencing direction', 'Recovering after helping', 'The long rotation', 'Common mistakes', 'Key takeaways']
FIRST = [1, 4, 8, 13, 18, 22, 27, 31, 35, 39, 44]           # first script line of each chapter
CARD = 2.35                                                # silent chapter card before the first line


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09), dmin=6.0):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmin=dmin, dmax=40)}


PANEL = (0.03, 0.34, 0.12, 0.09)                           # right 34 % kept free for the point panel
COURT = (-7.3, 7.3, -0.1, 9.6)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=PANEL)
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
LW = (-7.0, 0.6, 1.0, 8.4)                                 # left wing: the shooter-side closeouts (X3 on O3)
CAM_LW = cam(LW, pitch=34)
CAM_LW_PANEL = cam(LW, pitch=34, safe=PANEL)
RW = (-0.6, 7.0, 1.0, 8.4)                                 # right wing: driver-side closeouts (X2 on O2)
CAM_RW = cam(RW, pitch=34)
CAM_RW_PANEL = cam(RW, pitch=34, safe=(0.36, 0.03, 0.12, 0.09))
TOP = (-3.4, 3.4, 4.6, 9.8)                                # 1 v 1 at the top: stance, slides, triple threat
CAM_TOP = cam(TOP, pitch=46, fov=34)
CAM_TOP_PANEL = cam(TOP, pitch=46, fov=34, safe=PANEL)
CAM_STANCE = cam((-1.4, 1.4, 7.2, 9.5), pitch=60, yaw=-75, fov=30, safe=PANEL, dmin=3.5)   # close-up of the stance (low, 3/4)
CAM_LONG = cam((-7.3, 3.2, -0.1, 8.0), pitch=40)
CAM_INTRO = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
pring = lambda p, pf, pt, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'pfrom': pf, 'pto': pt}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': [r3(-x), r3(y)], 'r': r, 'color': color, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='gold', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt}


def passes(k, fr=None, to=None, color=WHITE, t_lo=0, t_hi=99):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def calls(k, hold=1.25, skip=()):
    return [ppin(c['player'], c['text'], c['t'], c['t'] + hold) for c in CALLS[k] if c['text'] not in skip]


def co_route(k, i=0, fr=None, to=None, color=GOLD):
    """the dashed path of closeout i of play k (closing defender, from the start of the run to the arrival)"""
    c = CO[k][i]
    return route(c['x'], c['t0'], c['arrive'], fr, to, color, True)


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    n_lines = max(w['line'] for w in words) + 1
    L = [[w for w in words if w['line'] == k] for k in range(n_lines)]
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
            assert -1e-6 <= v <= 1.2, (sid, v)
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
        if type_ == 'caption':
            kw.setdefault('bottom', 112)     # V2 (SYS-4): the caption clears the legend (bottom 56, ~46 px high): 0 px overlap
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    for n, k in enumerate(FIRST, 1):
        cut[f'ch{n}'] = r3(S(k) - CARD)

    def card(n, sub=None):
        k = FIRST[n - 1]
        item('chapter', cut[f'ch{n}'], S(k) + 0.15, n=n, total=11, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    sl = lambda fr, to: item('badge', fr, to, text='SLOW MOTION')

    # =========================================================================================== 00 TITLE
    t0, t1 = 0.0, cut['ch1']
    gH = W(0, 'How')
    clip('00-intro', t0, t1, 'pos', [(t0, 0.0), (t1, 8.6)], [key(0, CAM_INTRO), key(gH - 0.3, CAM_PANEL), key(t1, push(CAM_PANEL, 0.97), 'linear')],
         markers(gH - 0.5, t1) + calls('pos'), maxv=0.75)
    item('intro', 0, gH - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['CLOSEOUTS', '& DEFENSIVE FOOTWORK'],
         sub='Close out under control, keep the ball in front, recover after you help.', code='E2AL-016')
    item('point', gH + 0.05, t1 + 0.2, heading='In this lesson', items=[
        {'text': 'Close out under control', 'at': r3(W(0, 'close'))}, {'text': 'Keep the ball in front of you', 'at': r3(W(0, 'keep'))},
        {'text': 'Recover after you help', 'at': r3(W(0, 'recover'))}])

    # =========================================================================================== CH1 INTRO
    card(1, 'One second to get there.')
    t0, t1 = cut['ch1'], r3(S(2) - 0.2)
    clip('01-second', t0, t1, 'ctrl', [(t0, 0.3), (S(1), 0.75), (W(1, 'one') - 0.1, 2.35), (t1, 3.1)], [key(t0, CAM_LW), key(t1, push(CAM_LW, 0.95), 'linear')],
         markers(t0, t1) + passes('ctrl', S(1) - 0.3, t1, t_hi=1.6) + [ring('X3', W(1, 'defender') - 0.1, t1, GOLD, 1.0, True), co_route('ctrl', 0, W(1, 'defender'), t1)],
         [pin('X3', 'ONE SECOND', W(1, 'one'), t1, 'gold')], maxv=0.9)
    item('caption', S(1), t1, text='THE KICK-OUT · ONE SECOND TO GET THERE')
    gA = W(2, 'Arrive', 1)
    t0, t1 = r3(S(2) - 0.2), r3(gA - 0.2)
    clip('01-fast', t0, t1, 'm-overrun', [(t0, 1.6), (W(2, 'shooter'), 2.9), (t1, 4.6)], [key(t0, CAM_LW), key(t1, CAM_LW)],
         markers(t0, t1) + [ring('X3', t0, t1, RED, 1.0), route('O3', 2.72, 4.7, W(2, 'drives') - 0.2, t1, GOLD)],
         [pin('X3', 'TOO FAST', S(2) + 0.2, t1, 'red')], maxv=1.1)
    t0, t1 = r3(gA - 0.2), r3(S(3) - 0.2)
    clip('01-slow', t0, t1, 'late', [(t0, 1.9), (W(2, 'shoots') - 0.2, 2.7), (t1, 4.6)], [key(t0, CAM_LW), key(t1, CAM_LW)],
         markers(t0, t1) + [ring('X3', t0, t1, RED, 1.0), ring('O3', W(2, 'open') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X3', 'TOO SLOW', gA, t1, 'red'), pin('O3', 'OPEN THREE', W(2, 'open'), t1, 'gold')])
    item('caption', S(2), r3(S(3) - 0.2), text='TOO FAST → BEATEN · TOO SLOW → OPEN THREE', tone='red')
    t0, t1 = r3(S(3) - 0.2), cut['ch2']
    clip('01-europe', t0, t1, 'help', [(t0, 0.4), (t1, 7.4)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.96), 'linear')],
         markers(t0, t1) + calls('help') + passes('help', t0, t1) + [pring('X1', 0.9, 4.4, GOLD, 1.0, True), pring('X3', 5.2, 7.4, GOLD, 1.0, True)],
         [ppin('X1', 'HELPS', 1.0, 2.6), ppin('X1', 'RECOVERS', 2.6, 4.6), ppin('X3', 'CLOSES OUT', 5.4, 7.3)])
    item('caption', S(3), W(3, 'Good') - 0.1, text='THE BALL MOVES UNTIL SOMEBODY IS LATE', tone='white')
    item('caption', W(3, 'Good'), t1, text='GOOD FOOTWORK · HELP AND STILL RECOVER')

    # =========================================================================================== CH2 THE STANCE
    card(2, 'Everything starts here.')
    t0, t1 = cut['ch2'], r3(S(7) - 0.2)
    clip('02-stance', t0, t1, 'stance', [(t0, 0.2), (t1, 2.45)], [key(t0, CAM_STANCE), key(t1, push(CAM_STANCE, 0.93), 'linear')],
         markers(t0, t1, ['O1', 'X1']) + [ring('X1', S(4), t1, GOLD, 1.0, True)],
         [pin('X1', 'LOW · WIDE · BALANCED', S(4) + 0.2, W(5, 'center') - 0.1, 'gold'), pin('X1', 'CENTER OF GRAVITY BETWEEN THE FEET', W(5, 'center'), S(6) - 0.1, 'gold'),
          pin('X1', 'ON THE BALLS OF THE FEET', W(6, 'weight'), t1, 'gold')], maxv=0.3)
    item('point', S(4) - 0.1, t1 + 0.1, heading='The defensive stance', items=[
        {'text': 'Feet wider than your shoulders', 'at': r3(W(4, 'Feet'))}, {'text': 'Knees bent', 'at': r3(W(4, 'Knees'))},
        {'text': 'Hips low', 'at': r3(W(4, 'Hips'))}, {'text': 'Center of gravity between your feet', 'at': r3(W(5, 'center') - 0.1), 'tone': 'white'},
        {'text': 'Back straight, head over your waist', 'at': r3(W(6, 'Back'))}, {'text': 'Weight on the balls of your feet', 'at': r3(W(6, 'weight') - 0.1)}])
    gS = W(7, 'Stand')
    t0, t1 = r3(S(7) - 0.2), r3(gS - 0.2)
    clip('02-hands', t0, t1, 'stance', [(t0, 2.3), (t1, 5.4)], [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1) + [ring('X1', t0, t1, GOLD, 1.0, True), ring('O1', t0, W(7, 'passing') - 0.1, WHITE, 0.9)],
         [pin('X1', 'ACTIVE HANDS', S(7), W(7, 'passing') - 0.1, 'gold'), pin('X1', 'BALL · PASSING LANE', W(7, 'passing'), t1, 'gold')], maxv=0.8)
    t0, t1 = r3(gS - 0.2), cut['ch3']
    clip('02-upright', t0, t1, 'm-upright', [(t0, 3.2), (W(7, 'step') - 0.2, 3.95), (t1, 6.4)], [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1) + [ring('X1', t0, t1, RED, 1.0), route('O1', 3.9, 5.5, W(7, 'step') - 0.2, t1, GOLD)],
         [pin('X1', 'STANDING UP', gS, t1, 'red')], maxv=1.05)
    item('badge', gS - 0.1, t1, text='MISTAKE', tone='red')
    item('caption', gS, t1, text='STAND UP STRAIGHT → ONE STEP BEATS YOU', tone='red')

    # =========================================================================================== CH3 FOOTWORK
    card(3, 'Slide. Run. Slide again.')
    t0, t1 = cut['ch3'], r3(S(9) - 0.2)
    clip('03-slide', t0, t1, 'footwork', [(t0, 0.2), (S(8), 0.6), (t1, 2.5)], [key(t0, CAM_TOP_PANEL), key(t1, push(CAM_TOP_PANEL, 0.94), 'linear')],
         markers(t0, t1, ['O1', 'X1']) + [ring('X1', S(8), t1, GOLD, 1.0, True), route('X1', 0.9, 2.6, S(8), t1, GOLD, True)],
         [pin('X1', 'SLIDE', S(8), W(8, 'never') - 0.1, 'gold'), pin('X1', 'NEVER CROSS YOUR FEET', W(8, 'never'), t1, 'gold')], maxv=0.35)
    sl(S(8) - 0.1, t1)
    t0, t1 = r3(S(9) - 0.2), r3(S(10) - 0.2)
    clip('03-low', t0, t1, 'stance', [(t0, 3.8), (t1, 5.9)], [key(t0, CAM_TOP_PANEL), key(t1, CAM_TOP_PANEL)],
         markers(t0, t1, ['O1', 'X1']) + [ring('X1', t0, t1, GOLD, 1.0, True)],
         [pin('X1', 'CHEST IN FRONT OF THE BALL', W(9, 'chest') - 0.1, t1, 'gold')], maxv=0.6)
    sl(S(9) - 0.1, t1)
    item('point', S(8) - 0.1, t1 + 0.1, heading='The defensive slide', items=[
        {'text': 'Push off the trail foot', 'at': r3(W(8, 'Push'))}, {'text': 'Step with the lead foot', 'at': r3(W(8, 'step') - 0.1)},
        {'text': 'Never cross your feet', 'at': r3(W(8, 'never') - 0.1), 'tone': 'white'}, {'text': 'Stay low, head level', 'at': r3(W(9, 'Stay'))},
        {'text': 'Chest in front of the ball', 'at': r3(W(9, 'chest') - 0.1)}])
    t0, t1 = r3(S(10) - 0.2), r3(S(11) - 0.2)
    clip('03-explode', t0, t1, 'footwork', [(t0, 2.3), (t1, 4.1)], [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1, ['O1', 'X1', 'O3', 'X3']) + [ring('O1', t0, t1, WHITE, 0.95, True)],
         [pin('O1', 'EXPLODES', W(10, 'explodes') - 0.1, t1, 'white'), pin('X1', 'SLIDING IS TOO SLOW', W(10, 'sliding'), t1, 'red')], maxv=0.7)
    t0, t1 = r3(S(11) - 0.2), r3(S(12) - 0.2)
    clip('03-run', t0, t1, 'footwork', [(t0, 2.45), (W(11, 'run'), 2.75), (W(11, 'sit') - 0.1, 3.6), (t1, 4.6)], [key(t0, CAM_TOP_PANEL), key(t1, push(CAM_TOP_PANEL, 0.95), 'linear')],
         markers(t0, t1, ['O1', 'X1', 'O3', 'X3']) + [ring('X1', t0, t1, GOLD, 1.0, True), route('X1', 2.7, 4.3, W(11, 'run'), t1, GOLD, True)],
         [pin('X1', 'TURN THE HIPS · RUN', W(11, 'Turn'), W(11, 'sit') - 0.1, 'gold'), pin('X1', 'SIT BACK DOWN', W(11, 'sit'), t1, 'gold')], maxv=0.5)
    sl(S(11) - 0.1, t1)
    item('point', S(10) - 0.1, t1 + 0.1, heading='When he explodes', items=[
        {'text': 'Turn your hips', 'at': r3(W(11, 'Turn'))}, {'text': 'Run to cut him off', 'at': r3(W(11, 'run'))},
        {'text': 'Sit back down in your stance', 'at': r3(W(11, 'sit'))}])
    t0, t1 = r3(S(12) - 0.2), cut['ch4']
    clip('03-all', t0, t1, 'footwork', [(t0, 0.5), (t1, 6.9)], [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1) + passes('footwork', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0)],
         [ppin('X1', 'SLIDE', 0.8, 2.6), ppin('X1', 'TURN AND RUN', 2.7, 4.1), ppin('X1', 'SLIDE', 4.2, 6.0)], maxv=1.15)
    item('caption', S(12), t1, text='SLIDE · TURN AND RUN · SLIDE AGAIN')

    # =========================================================================================== CH4 THE CONTROLLED CLOSEOUT
    card(4, 'From the help back to your man.')
    t0, t1 = cut['ch4'], r3(S(14) - 0.2)
    clip('04-what', t0, t1, 'help', [(t0, 0.6), (S(13), 1.6), (t1, 4.3)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('help') + passes('help', t0, t1, t_hi=3.0) + [pring('X1', 0.9, 4.4, GOLD, 1.0, True), co_route('help', 0, W(13, 'back') - 0.2, t1)],
         [pin('X1', 'HELP → BACK TO HIS MAN', W(13, 'help'), t1, 'gold')], maxv=0.9)
    c = CO['ctrl'][0]
    t0, t1 = r3(S(14) - 0.2), r3(S(16) - 0.2)
    clip('04-chop', t0, t1, 'ctrl', [(t0, c['t0'] - 0.05), (W(14, 'Then') - 0.1, c['t_chop']), (W(14, 'hips') + 0.3, c['arrive']), (W(15, 'balanced'), c['arrive'] + 0.15),
                                     (t1, c['arrive'] + 0.75)],
         [key(t0, CAM_LW_PANEL), key(t1, push(CAM_LW_PANEL, 0.9), 'linear')],
         markers(t0, t1) + passes('ctrl', t0, t1, t_hi=1.6) + [ring('X3', t0, t1, GOLD, 1.0, True), co_route('ctrl', 0, t0, t1), ring('O3', S(15), t1, WHITE, 0.9)],
         [pin('X3', 'SPRINT', S(14), W(14, 'Then') - 0.1, 'gold'), pin('X3', 'CHOP · HIPS DOWN', W(14, 'Then'), S(15) - 0.1, 'gold'),
          pin('X3', "AN ARM'S LENGTH", S(15), t1, 'gold')], maxv=0.6)
    sl(S(14) - 0.1, t1)
    item('point', S(14) - 0.1, t1 + 0.1, heading='The controlled closeout', items=[
        {'text': 'Sprint the first two thirds', 'at': r3(S(14))}, {'text': 'Chop: short, quick steps', 'at': r3(W(14, 'chop') - 0.1)},
        {'text': 'Lower your hips', 'at': r3(W(14, 'lower'))}, {'text': "About an arm's length away", 'at': r3(S(15))},
        {'text': 'Balanced: ready for the shot or the drive', 'at': r3(W(15, 'balanced')), 'tone': 'white'}])
    c = CO['influence'][0]
    t0, t1 = r3(S(16) - 0.2), r3(S(17) - 0.2)
    clip('04-angle', t0, t1, 'influence', [(t0, c['t0']), (W(16, 'straight') + 0.2, c['arrive']), (t1, 4.6)], [key(t0, CAM_RW), key(t1, CAM_RW)],
         markers(t0, t1) + [ring('X2', t0, t1, GOLD, 1.0, True), co_route('influence', 0, t0, t1), route('O2', 3.46, 5.0, W(16, 'side'), t1, WHITE)],
         [pin('X2', 'ON AN ANGLE', S(16), W(16, 'side') - 0.1, 'gold'), pin('X2', 'MIDDLE TAKEN AWAY', W(16, 'side'), t1, 'gold')], maxv=0.7)
    item('caption', S(16), t1, text='ON AN ANGLE · ONE SIDE ALREADY TAKEN AWAY')
    t0, t1 = r3(S(17) - 0.2), cut['ch5']
    clip('04-control', t0, t1, 'ctrl', [(t0, 1.1), (t1, 6.2)], [key(t0, CAM_LW), key(t1, CAM_LW)],
         markers(t0, t1) + passes('ctrl', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0)],
         [ppin('X3', 'HANDS UP · ON BALANCE', 2.3, 4.0), ppin('X3', 'JUMP TO THE BALL', 4.2, 6.2)], maxv=1.1)
    item('caption', W(17, 'Control'), t1, text='CONTROL YOUR SPEED · CONTROL THE ATTACKER')

    # =========================================================================================== CH5 AGAINST A SHOOTER
    card(5, 'The shot is the danger.')
    c = CO['shooter'][0]
    t0, t1 = cut['ch5'], r3(S(20) - 0.2)
    clip('05-tight', t0, t1, 'shooter', [(t0, 0.5), (S(18), 1.0), (S(19), c['t_chop']), (W(19, 'pocket'), c['arrive'] + 0.1), (t1, c['arrive'] + 0.6)],
         [key(t0, CAM_LW_PANEL), key(t1, push(CAM_LW_PANEL, 0.88), 'linear')],
         markers(t0, t1) + passes('shooter', t0, t1, t_hi=1.6) + [ring('X3', S(19), t1, GOLD, 1.0, True), co_route('shooter', 0, S(18), t1), ring('O3', S(18), t1, WHITE, 0.95)],
         [pin('X3', 'TIGHT', S(19), W(19, 'high') - 0.1, 'gold'), pin('X3', 'HIGH HAND', W(19, 'high'), t1, 'gold')], maxv=0.6)
    item('name', S(18) - 0.1, S(19) + 1.2, text='EXCELLENT SHOOTER', sub='The shot is the danger', kicker='ATTACKER PROFILE', kickerPill=True)
    item('point', S(19) - 0.1, t1 + 0.1, heading='Excellent shooter', items=[
        {'text': 'Close out tight', 'at': r3(S(19))}, {'text': 'High hand at the pocket', 'at': r3(W(19, 'high') - 0.1)},
        {'text': 'Take away his view', 'at': r3(W(19, 'Take'))}])
    sl(S(19) - 0.1, t1)
    t0, t1 = r3(S(20) - 0.2), r3(S(21) - 0.2)
    clip('05-drive', t0, t1, 'shooter', [(t0, 3.3), (t1, 5.6)], [key(t0, CAM_LW), key(t1, CAM_LW)],
         markers(t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True), route('O3', 3.71, 5.1, W(20, 'puts') - 0.2, t1, WHITE)],
         [pin('X3', 'WEIGHT BACK', S(20), W(20, 'If') - 0.1, 'gold'), pin('X3', 'SLIDES', W(20, 'slide') - 0.3, t1, 'gold')], maxv=0.75)
    t0, t1 = r3(S(21) - 0.2), cut['ch6']
    clip('05-moves', t0, t1, 'shooter', [(t0, 5.4), (t1, 7.6)], [key(t0, CAM_LW), key(t1, CAM_LW)],
         markers(t0, t1) + passes('shooter', t0, t1) + [ring('X3', t0, t1, GOLD, 1.0)])
    item('caption', S(21), t1, text='NO CLEAN SHOT · THE BALL MOVES ON')

    # =========================================================================================== CH6 AGAINST A DRIVER
    card(6, 'Read the attacker.')
    t0, t1 = cut['ch6'], r3(S(24) - 0.2)
    gS2 = W(22, 'Give')
    clip('06-nonshooter', t0, t1, 'nonshooter', [(t0, 0.4), (W(22, 'Against') - 0.2, 1.3), (gS2, 2.75), (W(22, 'lane') + 0.3, 3.3), (S(23) + 0.3, 3.7), (t1, 6.7)],
         [key(t0, CAM_LW), key(t1, CAM_LW)],
         markers(t0, t1) + passes('nonshooter', t0, t1, t_hi=1.6) + [ring('X3', W(22, 'short') - 0.1, S(23), GOLD, 1.0, True), co_route('nonshooter', 0, W(22, 'Against'), gS2 + 1.5),
                                                                      space(-3.2, 3.9, gS2, S(23), 0.95, GOLD), ring('O3', S(23), t1, WHITE, 0.95)],
         [pin('X3', 'SHORT CLOSEOUT', W(22, 'short') - 0.1, W(22, 'protect') - 0.1, 'gold'), pin('X3', 'PROTECTS THE LANE', W(22, 'protect'), S(23), 'gold'),
          pin('O3', 'THE SHOT YOU WANT', S(23) + 0.2, t1, 'white')], maxv=0.8)
    item('name', S(22) - 0.1, gS2 + 0.4, text='NON-SHOOTER', sub='Close out short', kicker='ATTACKER PROFILE', kickerPill=True)
    item('caption', gS2, t1, text='GIVE HIM SPACE · PROTECT THE LANE')
    t0, t1 = r3(S(24) - 0.2), r3(S(26) - 0.2)
    c = CO['driver'][0]
    clip('06-driver', t0, t1, 'driver', [(t0, 1.0), (W(24, 'stop') - 0.1, c['t_chop']), (W(24, 'strong') + 0.2, c['arrive'] + 0.2), (S(25) - 0.1, 3.4), (W(25, 'pick') + 0.3, 6.0), (t1, 6.9)],
         [key(t0, CAM_RW), key(t1, CAM_RW)],
         markers(t0, t1) + passes('driver', t0, t1, t_hi=1.6) + [ring('X2', S(24), t1, GOLD, 1.0, True), co_route('driver', 0, S(24), S(25)), route('O2', 3.39, 5.99, S(25), t1, WHITE)],
         [pin('X2', 'STOPS EARLIER', W(24, 'stop') - 0.1, W(24, 'take') - 0.1, 'gold'), pin('X2', 'TAKES AWAY THE STRONG HAND', W(24, 'take'), S(25), 'gold'),
          pin('X2', 'SLIDES', W(25, 'slide') - 0.2, W(25, 'pick') - 0.2, 'gold'), pin('O2', 'PICKS UP THE BALL', W(25, 'pick'), t1, 'white')], maxv=0.85)
    item('name', S(24) - 0.1, W(24, 'take'), text='QUICK DRIVER', sub='Stop earlier, a step further away', kicker='ATTACKER PROFILE', kickerPill=True)
    t0, t1 = r3(S(26) - 0.2), cut['ch7']
    clip('06-triple', t0, t1, 'triple', [(t0, 0.3), (W(26, 'balanced') + 0.2, 2.1), (W(26, 'jab') - 0.5, 2.55), (W(26, 'jab') + 0.6, 3.3), (t1, 4.5)],
         [key(t0, CAM_TOP), key(t1, CAM_TOP)],
         markers(t0, t1) + passes('triple', t0, t1) + [ring('X1', t0, t1, GOLD, 1.0, True), ring('O1', W(26, 'jab') - 0.6, W(26, 'jab') + 0.8, WHITE, 0.95)],
         [pin('X1', "BALANCED · ARM'S LENGTH", W(26, 'balanced') - 0.2, W(26, 'Respect') - 0.1, 'gold'), pin('X1', 'SHOT AND DRIVE', W(26, 'Respect'), W(26, 'Dont') - 0.1, 'gold'),
          pin('X1', 'NO BITE ON THE JAB', W(26, 'Dont'), t1, 'gold')], maxv=0.8)
    item('name', S(26) - 0.1, W(26, 'Respect'), text='TRIPLE THREAT', sub='Shot, drive or pass', kicker='ATTACKER PROFILE', kickerPill=True)

    # =========================================================================================== CH7 INFLUENCING DIRECTION
    card(7, 'Choose where the drive goes.')
    c = CO['influence'][0]
    t0, t1 = cut['ch7'], r3(S(30) - 0.2)
    clip('07-baseline', t0, t1, 'influence', [(t0, 0.5), (S(27), 1.0), (W(28, 'middle') + 0.2, c['arrive']), (W(28, 'baseline'), 4.0), (S(29) + 0.2, 4.6), (W(29, 'ends') + 0.3, 5.05),
                                             (t1, 6.3)],
         [key(t0, CAM_RW), key(t1, CAM_RW)],
         markers(t0, t1) + calls('influence') + passes('influence', t0, t1) + [ring('X2', S(28), W(29, 'ends'), GOLD, 1.0, True), co_route('influence', 0, S(28), W(28, 'pushed')),
                                                                                route('O2', 3.46, 5.01, W(28, 'pushed'), t1, WHITE), ring('X4', S(29), t1, GOLD, 1.0, True)],
         [pin('X2', 'FROM THE MIDDLE SIDE', W(28, 'middle') - 0.2, W(28, 'pushed') - 0.1, 'gold'), pin('X2', 'BASELINE', W(28, 'pushed'), S(29), 'white'),
          pin('X4', 'LOW MAN', S(29), t1, 'gold')], maxv=0.9)
    item('caption', S(27), W(28, 'pushed') - 0.1, text='A GOOD CLOSEOUT CHOOSES THE DRIVE')
    item('caption', W(29, 'drive'), t1 + 0.5, text='THE DRIVE ENDS IN THE HELP')   # V2 (SYS-7): 6 words need 2.42 s
    t0, t1 = r3(S(30) - 0.2), cut['ch8']
    clip('07-rule', t0, t1, 'influence', [(t0, c['arrive'] + 0.1), (t1, c['arrive'] + 0.1001)], [key(t0, CAM_RW_PANEL), key(t1, push(CAM_RW_PANEL, 0.95), 'linear')],
         markers(t0, t1) + [ring('X2', t0, t1, GOLD, 1.0, True)])
    item('point', S(30) - 0.1, t1 + 0.1, side='left', heading="Your team's rule", items=[
        {'text': 'Force baseline: low man', 'at': r3(S(30))}, {'text': 'Force middle: the help', 'at': r3(W(30, 'others'))},
        {'text': 'Close out to your rule', 'at': r3(W(30, 'Know')), 'tone': 'white'}])

    # =========================================================================================== CH8 RECOVERING AFTER HELPING
    card(8, 'Help with your feet. Then recover.')
    t0, t1 = cut['ch8'], r3(S(33) - 0.2)
    clip('08-help', t0, t1, 'help', [(t0, 0.3), (S(31), 0.8), (W(31, 'Now'), 2.0), (S(32) + 0.3, 2.35), (t1, 2.5)], [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.93), 'linear')],
         markers(t0, t1) + calls('help') + [ring('X1', S(31), t1, GOLD, 1.0, True), ring('O1', W(31, 'Now'), t1, WHITE, 0.95, True), cov('X1', 'O1', S(32), t1, GOLD)],
         [pin('O1', 'OPEN', W(31, 'open') - 0.1, S(32), 'white'), pin('X1', 'SEES HIS MAN', W(32, 'vision') - 0.3, t1, 'gold')], maxv=0.8)
    c = CO['help'][0]
    t0, t1 = r3(S(33) - 0.2), r3(S(34) - 0.2)
    clip('08-recover', t0, t1, 'help', [(t0, 2.45), (W(33, 'chop') - 0.1, c['t_chop']), (W(33, 'short') + 0.2, c['arrive']), (t1, c['arrive'] + 0.3)],
         [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('help', t0, t1, t_hi=3.0) + [ring('X1', t0, t1, GOLD, 1.0, True), co_route('help', 0, t0, t1)],
         [pin('X1', 'SPRINT BACK', S(33) + 0.3, W(33, 'chop') - 0.1, 'gold'), pin('X1', 'CHOP · SHORT CLOSEOUT', W(33, 'chop'), t1, 'gold')], maxv=0.8)
    t0, t1 = r3(S(34) - 0.2), cut['ch9']
    clip('08-swing', t0, t1, 'help', [(t0, c['arrive'] + 0.3), (t1, 7.4)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + passes('help', t0, t1) + [pring('X3', 5.4, 7.4, GOLD, 1.0, True), co_route('help', 1, t0, t1)],
         [ppin('X3', 'CONTROLLED CLOSEOUT', 5.6, 7.4)])
    item('caption', S(34), t1, text='HELP · RECOVER · NO CLEAN LOOK')

    # =========================================================================================== CH9 THE LONG ROTATION
    card(9, 'The longest closeout.')
    c = CO['long'][0]
    t0, t1 = cut['ch9'], r3(S(36) - 0.2)
    clip('09-rot', t0, t1, 'long', [(t0, 0.2), (S(35), 0.6), (W(35, 'ball') - 0.1, 3.2), (t1, c['t0'] + 0.15)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('long', 1.5) + passes('long', t0, t1) + [ring('X4', W(35, 'low') - 0.1, W(35, 'ball') - 0.1, GOLD, 1.0, True), ring('O4', W(35, 'far'), t1, WHITE, 0.95, True)],
         [pin('X4', 'LOW MAN STOPS THE DRIVE', W(35, 'low'), W(35, 'ball') - 0.1, 'gold'), pin('O4', 'FAR CORNER', W(35, 'far'), t1, 'white')], maxv=0.9)
    t0, t1 = r3(S(36) - 0.2), r3(S(37) - 0.2)
    clip('09-run', t0, t1, 'long', [(t0, c['t0'] + 0.15), (t1, c['t_chop'] + 0.05)], [key(t0, CAM_LONG), key(t1, push(CAM_LONG, 0.94), 'linear')],
         markers(t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True), co_route('long', 0, t0, t1)],
         [pin('X3', "DON'T SLIDE · TURN AND RUN", W(36, 'Turn') - 0.6, t1, 'gold')], maxv=0.5)
    sl(S(36) - 0.1, t1)
    t0, t1 = r3(S(37) - 0.2), r3(S(38) - 0.2)
    clip('09-chop', t0, t1, 'long', [(t0, c['t_chop'] + 0.05), (W(37, 'arrive') + 0.2, c['arrive']), (t1, c['arrive'] + 0.35)], [key(t0, CAM_LONG), key(t1, push(CAM_LONG, 0.9), 'linear')],
         markers(t0, t1) + [ring('X3', t0, t1, GOLD, 1.0, True)],
         [pin('X3', 'CHOP EARLIER', S(37), W(37, 'arrive') - 0.1, 'gold'), pin('X3', 'A LITTLE SHORT · HIGH HAND', W(37, 'arrive'), t1, 'gold')], maxv=0.45)
    sl(S(37) - 0.1, t1)
    t0, t1 = r3(S(38) - 0.2), cut['ch10']
    clip('09-three', t0, t1, 'long', [(t0, c['arrive'] + 0.35), (t1, r3(DUR['long'] - 0.009))], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('long', 1.5, skip=('BALL!', 'GOT CORNER!')) + passes('long', t0, t1) + [ring('X3', S(38), W(38, 'If') - 0.1, GOLD, 1.0, True),
                                                                                                         ring('X4', W(38, 'help'), t1, GOLD, 1.0, True)],
         [pin('X3', 'NO THREE', S(38), W(38, 'If') - 0.1, 'gold'), pin('X4', 'HELP BEHIND', W(38, 'help'), t1, 'gold')])
    item('caption', S(35), r3(S(36) - 0.2), text='BASELINE DRIVE · LOW MAN · FAR CORNER')

    # =========================================================================================== CH10 COMMON MISTAKES
    card(10, 'The mistake, then the right way.')
    #     line corr-word  bad          key   label                         good       pg    fix                                   defender cam
    MI = [(39, 'Chop', 'm-overrun', 4.75, 'OVERRUNNING THE SHOOTER', 'shooter', 1.6, 'CHOP YOUR FEET · STOP IN FRONT', 'X3', CAM_LW),
          (40, 'Arrive', 'm-nobal', 4.6, 'CLOSING OUT WITHOUT BALANCE', 'ctrl', 1.6, 'ARRIVE LOW · WEIGHT BACK', 'X3', None),
          (41, 'Close', 'm-straight', 5.2, 'A STRAIGHT-LINE DRIVE', 'driver', 1.5, 'ON AN ANGLE · TAKE A SIDE', 'X2', CAM_RW),
          (42, 'Feet', 'm-upright', 5.6, 'AN UPRIGHT STANCE', 'stance', 2.4, 'FEET WIDE · HIPS LOW', 'X1', CAM_TOP),
          (43, 'Close', 'm-angle', 4.6, 'A POOR CLOSEOUT ANGLE', 'influence', 1.3, 'FROM THE MIDDLE · PUSH HIM TO HELP', 'X2', CAM_RW)]
    GOOD_CAM = {'triple': CAM_TOP}
    for i, (k, cw, bad, kt, txt, good, pg, fix, dx, cm) in enumerate(MI):
        a = cut['ch10'] if i == 0 else r3(S(k) - 0.2)
        b = r3(S(k + 1) - 0.2) if k < 43 else cut['ch11']
        gc = r3(W(k, cw) - 0.2)
        cb = cm or CAM_LW
        pb = max(0.0, kt - (gc - 0.25 - max(a, S(k) - 0.3)))
        clip(f'10-m{i + 1}-bad', a, gc, bad, [(a, pb), (max(a + 0.1, S(k) - 0.3), pb + 0.001), (gc - 0.25, kt), (gc, min(DUR[bad], kt + 0.25))], [key(a, cb), key(gc, cb)],
             markers(a, gc) + passes(bad, a, gc, GOLD) + [ring(dx, S(k), gc, RED, 1.0)])
        gb = min(DUR[good], pg + (b - gc) * 0.9)
        gx = 'X1' if good == 'triple' else dx
        gcam = GOOD_CAM.get(good, cb)
        clip(f'10-m{i + 1}-good', gc, b, good, [(gc, pg), (b, gb)], [key(gc, gcam), key(b, gcam)],
             markers(gc, b) + passes(good, gc, b) + [ring(gx, gc + 0.1, b, GOLD, 1.0, True)] + calls(good))
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH11 KEY TAKEAWAYS
    card(11, 'Game speed. Then the replay.')
    a, b = cut['ch11'], r3(S(45) - 0.2)
    clip('11-game', a, b, 'pos', [(a, 0.0), (S(44) - 0.3, 0.0), (b, DUR['pos'])], [key(a, CAM_MAIN), key(b, CAM_MAIN)],
         markers(a, b) + calls('pos'), maxv=1.18)
    item('name', S(44) - 0.1, Ee(44) + 0.3, text='ONE FULL POSSESSION', sub='Help · recover · close out · rotate', kicker='5 ON 5', kickerPill=True)
    item('badge', Ee(44) + 0.3, b, text='GAME SPEED')
    t0, t1 = r3(S(45) - 0.2), r3(S(46) - 0.2)
    clip('11-replay', t0, t1, 'pos', [(t0, 10.2), (W(45, 'No') - 0.1, 12.28), (W(45, 'No', 1), 13.28), (t1, 15.18)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
         markers(t0, t1) + calls('pos') + passes('pos', t0, t1) + [pring('X2', 10.9, 13.28, GOLD, 1.0, True), pring('X1', 13.78, 15.18, GOLD, 1.0, True)],
         [ppin('X2', 'LONG CLOSEOUT', 11.0, 13.4), ppin('X1', 'CONTROLLED', 14.0, 15.3)], maxv=0.9)
    item('badge', S(45) - 0.1, t1, text='REPLAY')
    item('caption', S(45), W(45, 'No') - 0.1, text='EVERY CLOSEOUT UNDER CONTROL')
    item('caption', W(45, 'No'), t1, text='NO OPEN SHOT · NO STRAIGHT DRIVE')
    cut['summary'] = r3(S(46) - 0.2)
    cut['outro'] = r3(S(47) - 0.3)
    t0, t1 = cut['summary'], cut['outro']
    clip('11-summary', t0, t1, 'help', [(t0, 0.0), (t1, 7.4)], [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1), maxv=0.6)
    item('summary', t0 + 0.05, t1 + 0.4, heading='KEY TAKEAWAYS', items=[
        {'text': 'A LOW, BALANCED STANCE', 'at': r3(S(46) - 0.1)}, {'text': 'SLIDE TO STAY IN FRONT', 'at': r3(W(46, 'Slide') - 0.1)},
        {'text': 'TURN AND RUN TO RECOVER', 'at': r3(W(46, 'Turn') - 0.1)}, {'text': 'SPRINT, THEN CHOP', 'at': r3(W(46, 'Sprint') - 0.1)},
        {'text': 'THE RIGHT DISTANCE, THE RIGHT ANGLE', 'at': r3(W(46, 'Arrive') - 0.1)}, {'text': 'READ THE ATTACKER', 'at': r3(W(46, 'Read') - 0.1)},
        {'text': 'HELP, AND RECOVER', 'at': r3(W(46, 'Help') - 0.1)}])
    clip('12-end', t1, END, 'help', [(t1, 7.4), (END, 7.4001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, 12)]
    for n in range(1, 12):
        item('tag', S(FIRST[n - 1]) + 0.1, (chs[n] if n < 11 else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['summary'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', gH + 0.4, cut['outro'])
    item('progress', gH, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    shots.sort(key=lambda sh: sh['at'])
    ep = {'id': 'e2al-016-closeouts-defensive-footwork', 'title': 'E2A LEARN 016 - Closeouts and Defensive Footwork', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 12)]
    chapters = [chapters[0]] + chapters[2:]          # YouTube: the title sequence and chapter 1 (Intro) are one 0:00 chapter
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS, 'lag': LAG,
            'cams': {'MAIN': CAM_MAIN, 'LW': CAM_LW, 'RW': CAM_RW, 'TOP': CAM_TOP, 'STANCE': CAM_STANCE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al016.fit.words.json'))
    ap.add_argument('--voice', default='e2al016/voice.wav')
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
