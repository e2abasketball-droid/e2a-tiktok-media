#!/usr/bin/env python3
"""E2A LEARN N01 - Give and Go: Pass and Cut (E2AL-N01, Level 1 Foundation). 16:9 lesson, composition E2ALearn
(1920x1080, 30 fps). Edit system copied from E2AL-015 V3 (_gen-e2al015.py, branch claude/project-thread-co3t5b); the
lesson body follows the owner's educational standard (concept, problem, visual, execution, key details, reads, mistakes,
game, summary, check question). Audio-first: every cut and graphic is anchored to fit.words.json (learn/tools/
nlesson_voice.py, ONE Nathaniel take + the standard E2AL-001 outro).

  python3 learn/episodes/E2AL-N01/_gen.py --voice v005-lessons/n01/mix.final.wav --out learn/episodes/E2AL-N01/props.json --meta learn/episodes/E2AL-N01/meta.json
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
PREFIX = 'learn-n01-'
EP_ID, EP_TITLE = 'e2al-n01-give-and-go', 'E2A LEARN N01 - Give and Go: Pass and Cut'
VOICE_DEFAULT = 'v005-lessons/n01/voice.wav'
PL = {k.replace(PREFIX, ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['The concept', 'The problem', 'What it looks like', 'How to do it', 'Key details', 'Read your defender',
            'Common mistakes', 'In the game', 'Summary', 'Check yourself']
FIRST_LINES = [0, 3, 5, 8, 12, 15, 19, 25, 28, 29]


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 11.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))            # name card / panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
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

    # ------------------------------------------------------------------------------------------------ helpers (E2AL-015)
    def B(k):
        """cut point before line k: just before its first word"""
        return r3(S(k) - 0.25)

    def CH(k):
        """chapter cut: shortly after the previous line ends (the chapter card fills the pause)"""
        return r3(Ee(k - 1) + 0.3)

    lane = lambda pts, fr, to, color=GOLD: {'type': 'route', 'player': 'O1', 't0': 0, 't1': 0, 'pts': [E(*p) for p in pts], 'color': color,
                                           'dashed': False, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
    plane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': 1.4, 'from': fr, 'to': to}
    sep = lambda a, b, fr, to, color=GOLD, until=None: {'type': 'defSep', 'a': a, 'b': b, 'label': True, 'color': color, 'from': fr, 'to': to,
                                                       **({'until': until} if until is not None else {})}
    glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
    blocked = lambda x, y, fr, to: {'type': 'blocked', 'at': E(x, y), 'color': RED, 'from': fr, 'to': to}
    proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                                 'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}

    def lin(g0, p0, g1, p1):
        return [(g0, p0), (g1, p1)]

    def mv(play, p0, p1, t0, t1, cams, ov=(), scr=(), sid=None, hold0=0.0):
        """simple clip: play time p0 -> p1 across [t0 + hold0, t1] (freeze on p0 for hold0 seconds first)"""
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams, list(ov), list(scr))

    path = lambda pts, fr, to, color=GOLD, p='O1': {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [E(*q) for q in pts], 'color': color,
                                                     'dashed': False, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
    FIRST = FIRST_LINES
    NL = len(lines)

    def seg(k):
        """[t0, t1] of the clip that carries line k: chapter openings start right after the previous line, the next
        chapter opening ends it"""
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_R = cam((-1.2, 7.3, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # right side: wing / corner / block
    CAM_BL = cam((-7.3, 7.3, -0.1, 8.4), pitch=42, safe=(0.04, 0.04, 0.13, 0.15))        # baseline cuts
    CAM_GAME = {**CAM_MAIN, 'yaw': -18, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=len(CHAPTERS), title=title, sub=sub)

    CAM_L = cam((-7.3, 1.2, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # left side (game, 2nd give and go)
    OUT = r3(words[-6]['start'] - 0.35)            # end card cut (standard outro voice starts 30 ms + onset after it)
    _seg = seg

    def seg(k):
        a, b = _seg(k) if k < NL - 1 else (B(k), OUT)
        return a, b

    mf, mb, mt, ms, mw, mg = M['front'], M['back'], M['thru'], M['stand'], M['wrong'], M['game']

    # ============================================================================================ 1 THE CONCEPT
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  LEVEL 1 FOUNDATION  ·  TEAM OFFENSE', title=['GIVE AND GO', 'PASS AND CUT'],
         sub='The simplest two-player action in basketball: pass, cut, get the ball back.', code='E2AL-N01')
    chapter(1, 0, 'THE CONCEPT', 'Pass. Cut. Get it back.')
    t0, t1 = 0.0, B(1)
    clip('01-hook', t0, t1, 'front', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(0, 'passed'), mf['p1']), (W(0, 'Good'), mf['jab']),
                                       (W(0, 'cut'), mf['plant']), (t1, mf['plant'] + 0.25)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_R)],
         markers(S(0) - 0.4, t1) + passes('front', 0, 1, S(0) - 0.4, t1) + [ring('O1', W(0, 'passed'), t1, GOLD, 1.0, True)])
    item('caption', W(0, 'Most'), W(0, 'Good') - 0.1, text='MOST PLAYERS WATCH', tone='white')
    item('caption', W(0, 'Good'), t1, text='GOOD PLAYERS CUT')
    t0, t1 = seg(1)
    clip('01-gng', t0, t1, 'front', [(t0, mf['plant'] + 0.25), (t1 - 0.3, mf['layup_in'] + 0.3)], [key(t0, CAM_R), key(W(1, 'Pass') - 0.3, CAM_LEFT), key(t1, push(CAM_LEFT, 0.97), 'linear')],
         markers(t0, t1) + passes('front', 2, 99, t0, t1) + [proute('O1', mf['cut'], mf['gather'], mf['plant'], mf['layup'])])
    item('point', W(1, 'Pass') - 0.3, t1 + 0.1, heading='The give and go', side='left', items=[
        {'text': 'Pass', 'at': r3(W(1, 'Pass') - 0.05)}, {'text': 'Cut to the basket', 'at': r3(W(1, 'cut') - 0.05)},
        {'text': 'Get the ball back', 'at': r3(W(1, 'get') - 0.05)}])
    t0, t1 = seg(2)
    mv('front', mf['p1'] - 0.2, mf['layup_in'] + 0.3, t0, t1, same(CAM_MAIN, t0, t1),
       markers(t0, t1) + passes('front', 0, 99, t0, t1) + [ring('O1', S(2), t1, GOLD, 1.0), ring('O2', S(2), t1, GOLD, 1.0)], sid='01-two')
    item('caption', S(2), t1, text='TWO PLAYERS · ONE SIMPLE ACTION', sub='it works at every level')

    # ============================================================================================ 2 THE PROBLEM
    chapter(2, 3, 'THE PROBLEM', 'Pass and watch = no threat.')
    t0, t1 = seg(3)
    clip('02-relax', t0, t1, 'stand', [(t0, 0.3), (W(3, 'pass'), ms['p1']), (t1, ms['stand'] + 0.35)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('stand', 0, 1, t0, t1) + [ring('X1', W(3, 'relaxes') - 0.2, t1, RED, 1.0, True)],
         [pin('X1', 'WATCHES THE BALL', W(3, 'turns'), t1, 'red')])
    item('caption', W(3, 'After'), t1, text='AFTER THE PASS YOUR DEFENDER RELAXES', tone='white')
    t0, t1 = seg(4)
    clip('02-stand', t0, t1, 'stand', [(t0, ms['stand'] + 0.35), (W(4, 'drive'), ms['drive'] + 0.15), (t1 - 0.2, DUR['stand'])], same(CAM_R, t0, t1),
         markers(t0, t1) + [ring('O1', S(4), W(4, 'Your') - 0.1, RED, 1.0, True), ring('X1', W(4, 'help') - 0.3, t1, RED, 1.0, True),
                            proute('O2', ms['drive'], ms['stuck'], ms['drive'], ms['stuck'] + 0.2, RED),
                            {**blocked(2.4, 5.6, None, None), 'pfrom': ms['stuck'] - 0.2, 'pto': DUR['stand']}])
    item('caption', S(4), t1, text='YOU STAND → HE HELPS · THE LANE IS CLOSED', tone='red')

    # ============================================================================================ 3 WHAT IT LOOKS LIKE
    chapter(3, 5, 'WHAT IT LOOKS LIKE', 'Two players, two passes.')
    t0, t1 = seg(5)
    clip('03-entry', t0, t1, 'front', [(t0, 0.2), (W(5, 'passes'), mf['p1']), (t1, mf['p1_c'] + 0.2)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('front', 0, 1, t0, t1) + [ring('O1', W(5, 'point'), t1, GOLD, 1.0)])
    item('caption', S(5), t1, text='POINT PASSES TO THE WING')
    t0, t1 = seg(6)
    clip('03-gng', t0, t1, 'front', [(t0, mf['p1_c'] + 0.2), (W(6, 'cuts'), mf['plant']), (W(6, 'back'), mf['p_back_c']), (t1 - 0.3, mf['layup_in'] + 0.4)],
         same(CAM_R, t0, t1),
         markers(t0, t1) + passes('front', 2, 99, t0, t1) + [ring('X1', S(6), W(6, 'cuts'), WHITE, 1.0, True),
                                                           proute('O1', mf['jab'], mf['gather'], mf['jab'], mf['layup'])])
    item('caption', S(6), W(6, 'cuts') - 0.1, text='HIS DEFENDER TURNS TO THE BALL', tone='white')
    item('caption', W(6, 'cuts'), t1, text='CUT IN FRONT · BALL BACK · FINISH')
    t0, t1 = seg(7)
    mv('front', DUR['front'], DUR['front'], t0, t1, same(CAM_PANEL, t0, t1), markers(t0, t1), sid='03-sum')
    item('point', S(7) - 0.1, t1 + 0.1, heading='Give and go', items=[
        {'text': 'Two players', 'at': r3(W(7, 'Two') - 0.05)}, {'text': 'Two passes', 'at': r3(W(7, 'two', 1) - 0.05)},
        {'text': 'One easy basket', 'at': r3(W(7, 'one') - 0.05)}])

    # ============================================================================================ 4 HOW TO DO IT
    chapter(4, 8, 'HOW TO DO IT', 'Four steps.')
    t0, t1 = seg(8)
    clip('04-s1', t0, t1, 'front', [(t0, mf['p1'] - 0.2), (W(8, 'step', 1), mf['jab']), (t1, mf['plant'])], same(CAM_R, t0, t1, 0.95),
         markers(t0, t1) + passes('front', 0, 1, t0, t1) + [proute('O1', mf['jab'], mf['plant'], mf['jab'], mf['plant']),
                                                          ring('X1', W(8, 'sells'), t1, WHITE, 0.95)])
    item('caption', S(8), t1, text='PASS · ONE STEP AWAY', sub='step 1 · it sells your defender')
    t0, t1 = seg(9)
    clip('04-s2', t0, t1, 'front', [(t0, mf['plant'] - 0.1), (W(9, 'cut'), mf['plant'] + 0.05), (t1, mf['p_back'] - 0.1)],
         [key(t0, push(CAM_R, 0.95)), key(t1, push(CAM_R, 0.92), 'linear')],
         markers(t0, t1) + [proute('O1', mf['cut'], mf['p_back'], mf['plant'], mf['p_back']), ring('O1', S(9), W(9, 'Change'), GOLD, 0.9, True)])
    item('badge', S(9) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(9), t1, text='PLANT · CUT HARD · CHANGE SPEED', sub='step 2')
    t0, t1 = seg(10)
    clip('04-s3', t0, t1, 'front', [(t0, mf['p_back'] - 0.45), (t1, mf['p_back'] + 0.1)], same(CAM_R, t0, t1),
         markers(t0, t1) + [sep('O1', 'X1', S(10), t1), plane('O2', 'O1', W(10, 'target'), t1)],
         [pin('O1', 'BETWEEN HIM AND THE BALL', W(10, 'between'), t1, 'gold')])
    item('caption', S(10), t1, text='IN FRONT OF HIM · SHOW A TARGET HAND', sub='step 3')
    t0, t1 = seg(11)
    clip('04-s4', t0, t1, 'front', [(t0, mf['p_back'] - 0.2), (W(11, 'meets'), mf['p_back_c']), (t1 - 0.3, mf['layup_in'] + 0.4)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('front', 2, 99, t0, t1) + [ring('O2', S(11), W(11, 'meets'), GOLD, 0.95)])
    item('caption', S(11), t1, text='PASS ON TIME · CATCH IN STRIDE · TWO STEPS', sub='step 4')

    # ============================================================================================ 5 KEY DETAILS
    chapter(5, 12, 'KEY DETAILS', 'Timing, speed, spacing.')
    t0, t1 = seg(12)
    clip('05-timing', t0, t1, 'front', [(t0, 0.5), (W(12, 'moment'), mf['headturn'] + 0.2), (t1, mf['plant'] + 0.2)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + passes('front', 0, 1, t0, t1) + [ring('X1', W(12, 'eyes') - 0.3, t1, WHITE, 1.0, True)],
         [pin('X1', 'EYES ON THE BALL', W(12, 'eyes'), t1, 'white')])
    item('point', W(12, 'Timing') - 0.3, seg(14)[1] + 0.1, heading='Key details', side='left', items=[
        {'text': 'Timing: when his eyes leave you', 'at': r3(W(12, 'Timing') - 0.05)},
        {'text': 'Speed: slow, then fast', 'at': r3(W(13, 'Speed') - 0.05)},
        {'text': 'Spacing: empty paint, refill', 'at': r3(W(14, 'Spacing') - 0.05)}])
    t0, t1 = seg(13)
    clip('05-speed', t0, t1, 'front', [(t0, mf['jab']), (W(13, 'fast'), mf['plant']), (t1, mf['p_back_c'])], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + [proute('O1', mf['jab'], mf['plant'], mf['jab'], mf['plant'], WHITE),
                            proute('O1', mf['plant'], mf['p_back_c'], mf['plant'], mf['p_back_c'])])
    t0, t1 = seg(14)
    clip('05-space', t0, t1, 'front', [(t0, mf['p_back_c'] - 0.3), (t1 - 0.2, DUR['front'])], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + [glow(0.3, 2.9, W(14, 'paint'), t1, 2.0), ring('O3', W(14, 'teammate'), t1, GOLD, 1.0, True),
                            proute('O3', mf['fill'], DUR['front'], mf['fill'], DUR['front'], WHITE)])

    # ============================================================================================ 6 READ YOUR DEFENDER
    chapter(6, 15, 'READ YOUR DEFENDER', 'He decides which cut.')
    t0, t1 = seg(15)
    mv('back', 0.0, mb['p1_c'], t0, t1, same(CAM_R, t0, t1), markers(t0, t1) + passes('back', 0, 1, t0, t1) + [ring('X1', S(15), t1, WHITE, 1.0, True)], sid='06-who')
    item('caption', S(15), t1, text='YOUR DEFENDER DECIDES THE CUT')
    t0, t1 = seg(16)
    clip('06-front', t0, t1, 'front', [(t0, mf['p1_c'] - 0.2), (W(16, 'cut'), mf['plant']), (t1 - 0.3, mf['layup_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('front', 2, 99, t0, t1) + [ring('X1', S(16), W(16, 'cut'), WHITE, 1.0, True),
                                                           proute('O1', mf['cut'], mf['gather'], mf['plant'], mf['layup'])])
    item('name', S(16), t1, text='HE TURNS HIS HEAD', sub='→ cut in front of him', kicker='READ 1', tone='gold')
    t0, t1 = seg(17)
    clip('06-back', t0, t1, 'back', [(t0, mb['p1_c'] - 0.3), (W(17, 'cut'), mb['plant']), (t1 - 0.3, mb['layup_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('back', 2, 99, t0, t1) + [ring('X1', S(17), W(17, 'cut'), RED, 1.0, True),
                                                          proute('O1', mb['cut'], mb['gather'], mb['plant'], mb['layup'])])
    item('name', S(17), t1, text='HE JUMPS TO THE BALL', sub='→ cut behind him: BACKDOOR', kicker='READ 2', tone='gold')
    t0, t1 = seg(18)
    clip('06-thru', t0, t1, 'thru', [(t0, mt['p1_c'] - 0.3), (W(18, 'Keep'), mt['cut'] + 0.4), (t1 - 0.2, DUR['thru'])], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('X1', S(18), W(18, 'Keep'), WHITE, 1.0, True), proute('O1', mt['cut'], mt['end'], mt['cut'] - 0.1, mt['end']),
                            proute('O3', mt['fill'], mt['end'], mt['fill'], mt['end'], WHITE),
                            proute('O5', mt['fill'] + 0.4, mt['end'], mt['fill'] + 0.4, mt['end'], WHITE),
                            glow(-6.65, 1.25, W(18, 'corner') - 0.4, t1, 1.1)])
    item('name', S(18), t1, text='HE STAYS BETWEEN', sub='→ keep going · fill the empty corner', kicker='READ 3', tone='gold')

    # ============================================================================================ 7 COMMON MISTAKES
    chapter(7, 19, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(19, 'stand', 'front', 'PASS AND STAND', 'PASS, THEN CUT', ['X1', 'O1'], ['O1']),
            (21, 'slow', 'front', 'SAME SPEED ALL THE WAY', 'WALK HIM AWAY · THEN EXPLODE', ['X1'], ['O1']),
            (23, 'wrong', 'back', 'HE JUMPED TO THE BALL · YOU CUT INTO HIM', 'HE JUMPED TO THE BALL → GO BEHIND HIM', ['X1'], ['O1'])]
    for n, (k, bad, good, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            DG = DUR[play]
            if kind == 'mistake':
                p0 = 0.4
            else:
                p0 = r3(max(0.0, min(DG - (t1 - t0) + 0.4, M[play].get('jab', M[play].get('plant', 1.0)) - 0.4)))
            ov = markers(t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            ov += passes(play, 0, 99, t0, t1)
            clip(f'07-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.15, DG)], same(CAM_R, t0, t1), ov)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # ============================================================================================ 8 IN THE GAME
    chapter(8, 25, 'IN THE GAME', 'Game speed, then the replay.')
    t0, t1 = seg(25)
    DG = DUR['game']
    gs = max(Ee(25) + 0.3, t1 - 0.2 - DG)
    clip('08-speed', t0, t1, 'game', [(t0, 0.0), (gs, 0.0001), (t1 - 0.2, DG)], [key(t0, CAM_GAME), key(gs, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
         markers(t0, t1))
    item('badge', S(25), t1, text='GAME SPEED', tone='white')
    t0, t1 = seg(26)
    clip('08-r1', t0, t1, 'game', [(t0, 0.4), (t1, mg['p_swing'] - 0.1)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('game', 0, 1, t0, t1) + [ring('X1', S(26), W(26, 'keeps') + 0.4, WHITE, 1.0, True),
                                                         proute('O1', mg['cut'], mg['p_swing'], mg['cut'] - 0.1, mg['p_swing']),
                                                         proute('O3', mg['fill'], mg['p_swing'], mg['fill'], mg['p_swing'], WHITE),
                                                         proute('O5', mg['fill'] + 0.4, mg['p_swing'], mg['fill'] + 0.4, mg['p_swing'], WHITE)])
    item('badge', S(26) - 0.1, seg(27)[1] - 0.1, text='TACTICAL REPLAY')
    item('caption', S(26), t1, text='FIRST CUT TAKEN AWAY → KEEP GOING · REFILL')
    t0, t1 = seg(27)
    clip('08-r2', t0, t1, 'game', [(t0, mg['p_swing'] - 0.1), (W(27, 'wing'), mg['p_wing_c']), (W(27, 'give'), mg['plant']), (t1 - 0.3, mg['layup_in'] + 0.3)],
         [key(t0, CAM_MAIN), key(W(27, 'wing'), CAM_L), key(t1, push(CAM_L, 0.97), 'linear')],
         markers(t0, t1) + passes('game', 4, 99, t0, t1) + [ring('X3', W(27, 'turns') - 0.3, W(27, 'give'), WHITE, 1.0, True),
                                                          proute('O3', mg['cut2'], mg['gather'], mg['plant'], mg['layup'])])
    item('caption', S(27), W(27, 'His') - 0.1, text='SWING · PASS TO THE WING', tone='white')
    item('caption', W(27, 'His'), t1, text='HE TURNS HIS HEAD → GIVE AND GO')

    # ============================================================================================ 9 SUMMARY
    chapter(9, 28, 'SUMMARY', 'Pass and cut. Read your defender.')
    t0, t1 = seg(28)
    mv('front', DUR['front'], DUR['front'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='09-sum')
    item('diagram', t0 + 0.2, t1 + 0.2, heading='PASS AND CUT · READ YOUR DEFENDER', panels=[
        {'play': 'front', 't0': mf['p1'], 't1': mf['layup'], 'label': 'IN FRONT', 'sub': 'he relaxes', 'tone': 'gold', 'ring': ['O1', 'X1'], 'trail': 1.4},
        {'play': 'back', 't0': mb['p1'], 't1': mb['layup'], 'label': 'BEHIND', 'sub': 'he jumps to the ball', 'tone': 'gold', 'ring': ['O1', 'X1'], 'trail': 1.4},
        {'play': 'thru', 't0': mt['p1'], 't1': mt['end'] - 0.5, 'label': 'THROUGH', 'sub': 'he stays between', 'tone': 'gold', 'ring': ['O1', 'X1'], 'trail': 1.4}],
        note='Change your speed · keep the floor spaced', noteAge=r3(W(28, 'Change') - t0 - 0.2), labelPx=19)

    # ============================================================================================ 10 CHECK YOURSELF
    chapter(10, 29, 'CHECK YOURSELF', 'One question.')
    t0, t1 = seg(29)
    clip('10-q', t0, t1, 'back', [(t0, 0.3), (W(29, 'jumps'), mb['headturn'] + 0.25), (W(29, 'Where'), mb['headturn'] + 0.5), (t1, mb['headturn'] + 0.5001)],
         same(CAM_R, t0, t1), markers(t0, t1) + passes('back', 0, 1, t0, t1) + [ring('X1', W(29, 'jumps') - 0.2, t1, RED, 1.0, True)])
    item('name', W(29, 'You'), t1, text='WHERE DO YOU CUT?', sub='he jumps to the ball side', kicker='QUICK CHECK', tone='white')
    t0, t1 = seg(30)
    clip('10-a', t0, t1, 'back', [(t0, mb['headturn'] + 0.5), (t1 - 0.3, mb['layup_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('back', 2, 99, t0, t1) + [proute('O1', mb['cut'], mb['gather'], mb['plant'], mb['layup'])])
    item('verdict', max(t0 + 0.1, S(30) - 0.3), t1, kind='correct', label='ANSWER', hold=1.2)
    item('caption', S(30), t1, text='BEHIND HIM · BACKDOOR')

    # ============================================================================================ OUTRO
    cut['outro'] = OUT
    clip('11-end', OUT, END, 'back', [(OUT, DUR['back']), (END, DUR['back'])], [key(OUT, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', OUT, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    NCH = len(CHAPTERS)
    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH):
        item('tag', S(FIRST[n - 1]) + 1.0, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch%d' % (NCH - 1)], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), OUT)
    item('progress', S(0), OUT, marks=[r3(c) for c in chs[1:]], end=r3(OUT))

    ep = {'id': EP_ID, 'title': EP_TITLE, 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words],
          # white minimal subtitles (owner V005 brief): sentence units, no plate, no key-word colour, below the captions
          'noSubtitles': False, 'subtitleBlock': True, 'subtitleCase': 'sentence', 'subtitleSize': 34, 'subtitleY': 1006,
          'keywords': [], 'subtitleHide': [[0.0, S(0) - 0.1], [OUT, END]],
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(0.0 if n == 1 else chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS}
    fails = []
    for typ in ('caption', 'point'):
        its = sorted([x for x in learn if x['type'] == typ], key=lambda x: x['from'])
        for i, x in enumerate(its):
            need = len((x.get('text', '') + ' ' + x.get('sub', '')).split()) / 3.3 + 0.6
            if x['to'] - x['from'] < need:
                nxt = its[i + 1]['from'] - 0.05 if i + 1 < len(its) else END
                x['to'] = r3(min(x['from'] + need, max(x['to'], nxt)))
            if x['to'] - x['from'] < need - 0.02:
                fails.append((typ, x['from'], round(x['to'] - x['from'], 2), round(need, 2), x.get('text')))
    assert not fails, ('SYS-7 reading time', fails)
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'fit.words.json'))
    ap.add_argument('--voice', default=VOICE_DEFAULT)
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
