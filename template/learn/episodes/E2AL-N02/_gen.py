#!/usr/bin/env python3
"""E2A LEARN N02 - Drive and Kick: Create and Use the Advantage (E2AL-N02, Level 1/2). 16:9 lesson, composition E2ALearn
(1920x1080, 30 fps). Edit system copied from E2AL-015 V3 (_gen-e2al015.py, branch claude/project-thread-co3t5b); the
lesson body follows the owner's educational standard (concept, problem, visual, execution, key details, reads, mistakes,
game, summary, check question). Audio-first: every cut and graphic is anchored to fit.words.json (learn/tools/
nlesson_voice.py, ONE Nathaniel take + the standard E2AL-001 outro).

  python3 learn/episodes/E2AL-N02/_gen.py --voice v005-lessons/n02/mix.final.wav --out learn/episodes/E2AL-N02/props.json --meta learn/episodes/E2AL-N02/meta.json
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
PREFIX = 'learn-n02-'
EP_ID, EP_TITLE = 'e2al-n02-drive-and-kick', 'E2A LEARN N02 - Drive and Kick: Create and Use the Advantage'
VOICE_DEFAULT = 'v005-lessons/n02/voice.wav'
PL = {k.replace(PREFIX, ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['The concept', 'The problem', 'What it looks like', 'Three reads', 'Key details', 'More reactions',
            'Common mistakes', 'In the game', 'Summary', 'Check yourself']
FIRST_LINES = [0, 3, 6, 9, 13, 17, 20, 26, 30, 32]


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

    OUT = r3(words[-6]['start'] - 0.35)            # end card cut (standard outro voice starts 30 ms + onset after it)
    _seg = seg

    def seg(k):
        a, b = _seg(k) if k < NL - 1 else (B(k), OUT)
        return a, b

    mfi, mc, mr, mm, mx, mh, ml, mbb, mg = (M[k] for k in ('finish', 'corner', 'rise', 'midcut', 'extra', 'hold', 'lane', 'blbad', 'game'))
    BLC = [(4.95, 6.9), (5.0, 5.4), (4.6, 3.6), (4.2, 2.75)]
    PAIRS = [('O1', 'X1'), ('O2', 'X2'), ('O3', 'X3'), ('O4', 'X4'), ('O5', 'X5')]

    # ============================================================================================ 1 THE CONCEPT
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  LEVEL 1–2  ·  TEAM OFFENSE', title=['DRIVE AND KICK', 'CREATE THE ADVANTAGE'],
         sub='Drive to make a defender choose. Pass to the player he left.', code='E2AL-N02')
    chapter(1, 0, 'THE CONCEPT', 'One defender, two attackers.')
    t0, t1 = 0.0, B(1)
    clip('01-open', t0, t1, 'corner', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, 0.3)], [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_R)],
         markers(S(0) - 0.4, t1))
    item('caption', S(0), t1, text='A GAME OF ADVANTAGES')
    t0, t1 = seg(1)
    clip('01-adv', t0, t1, 'corner', [(t0, 0.3), (W(1, 'two'), mc['help'] + 0.2), (t1, mc['help'] + 0.45)], same(CAM_R, t0, t1),
         markers(t0, t1) + [ring('X4', W(1, 'one') - 0.2, t1, RED, 1.0, True), ring('O2', W(1, 'two') - 0.1, t1, GOLD, 1.0), ring('O4', W(1, 'two') - 0.1, t1, GOLD, 1.0)])
    item('name', W(1, 'advantage'), t1, text='ADVANTAGE', sub='one defender · two attackers', kicker='THE IDEA', tone='gold')
    t0, t1 = seg(2)
    clip('01-dk', t0, t1, 'corner', [(t0, 0.0), (W(2, 'drive', 1), mc['drive']), (W(2, 'helps'), mc['help'] + 0.3), (W(2, 'pass'), mc['p_kick']),
                                     (t1 - 0.2, mc['shot_in'] + 0.3)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + passes('corner', 0, 99, t0, t1) + [ring('X4', W(2, 'helps') - 0.2, W(2, 'pass') + 0.6, RED, 1.0, True)])
    item('point', W(2, 'drive', 1) - 0.3, t1 + 0.1, heading='Drive and kick', side='left', items=[
        {'text': 'You drive', 'at': r3(W(2, 'drive', 1) - 0.05)}, {'text': 'A defender helps', 'at': r3(W(2, 'helps') - 0.05)},
        {'text': 'Pass to the player he left', 'at': r3(W(2, 'pass') - 0.05)}])

    # ============================================================================================ 2 THE PROBLEM
    chapter(2, 3, 'THE PROBLEM', 'Five on five: everyone matched up.')
    t0, t1 = seg(3)
    mv('finish', 0.0, 0.3, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1) + [cov(a, b, W(3, 'matched') - 0.4, t1) for a, b in PAIRS], sid='02-matched')
    item('caption', S(3), t1, text='FIVE ON FIVE · EVERYONE MATCHED UP', tone='white')
    t0, t1 = seg(4)
    clip('02-break', t0, t1, 'finish', [(t0, 0.3), (W(4, 'drive'), mfi['drive']), (t1, mfi['drive'] + 0.7)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('O1', W(4, 'drive') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(4), t1, text='BREAK THE BALANCE · A GOOD DRIVE')
    t0, t1 = seg(5)
    clip('02-help', t0, t1, 'corner', [(t0, 0.3), (W(5, 'someone'), mc['help'] + 0.1), (W(5, 'leaves'), mc['help'] + 0.5), (t1, mc['p_kick'] - 0.1)],
         same(CAM_R, t0, t1),
         markers(t0, t1) + [proute('O2', mc['drive'], mc['p_kick'], mc['drive'], mc['p_kick']), ring('X4', W(5, 'someone') - 0.2, t1, RED, 1.0, True),
                            ring('O4', W(5, 'leaves'), t1, GOLD, 1.0, True)])
    item('caption', S(5), W(5, 'And') - 0.1, text='PAST HIS DEFENDER → SOMEONE MUST HELP', tone='white')
    item('caption', W(5, 'And'), t1, text='THE HELPER LEAVES A TEAMMATE OPEN')

    # ============================================================================================ 3 WHAT IT LOOKS LIKE
    chapter(3, 6, 'WHAT IT LOOKS LIKE', 'The moment of the advantage.')
    t0, t1 = seg(6)
    clip('03-floor', t0, t1, 'corner', [(t0, 0.0), (W(6, 'driver'), 0.3), (t1, mc['drive'] + 0.35)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('O4', W(6, 'corners') - 0.1, t1, GOLD, 1.0), ring('O5', W(6, 'corners') - 0.1, t1, GOLD, 1.0),
                            path(BLC, W(6, 'driver'), t1, GOLD, 'O2')])
    item('caption', S(6), t1, text='FIVE OUT · CORNERS FILLED · BASELINE DRIVE')
    t0, t1 = seg(7)
    clip('03-moment', t0, t1, 'corner', [(t0, mc['drive'] + 0.35), (t1, mc['help'] + 0.45)], [key(t0, CAM_R), key(t1, push(CAM_R, 0.93), 'linear')],
         markers(t0, t1) + [ring('X4', W(7, 'help') - 0.1, t1, RED, 1.0, True)])
    item('badge', S(7) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(7), t1, text='WATCH THE HELP · THAT IS THE ADVANTAGE')
    t0, t1 = seg(8)
    clip('03-choose', t0, t1, 'corner', [(t0, mc['help'] + 0.45), (W(8, 'chooses'), mc['p_kick'] - 0.05), (W(8, 'free'), mc['p_kick_c']),
                                         (t1 - 0.2, mc['shot_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('corner', 0, 99, t0, t1) + [ring('X4', S(8), W(8, 'free'), RED, 1.0, True), ring('O4', W(8, 'free') - 0.1, t1, GOLD, 1.0, True)])
    item('adv', S(8), t1, big='1 v 2', label='ONE DEFENDER · TWO JOBS')
    item('caption', W(8, 'He'), t1, text='HE CHOOSES THE BALL → HIS MAN IS FREE')

    # ============================================================================================ 4 THREE READS
    chapter(4, 9, 'THREE READS', 'Who helps decides the pass.')
    t0, t1 = seg(9)
    clip('04-finish', t0, t1, 'finish', [(t0, 0.2), (W(9, 'Nobody'), mfi['drive'] + 0.2), (t1 - 0.3, mfi['layup_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [proute('O1', mfi['drive'], mfi['layup'], mfi['drive'], mfi['layup']), ring('X2', W(9, 'Nobody'), W(9, 'driver') + 0.5, WHITE, 0.9),
                            ring('X4', W(9, 'Nobody'), W(9, 'driver') + 0.5, WHITE, 0.9)])
    item('name', S(9), t1, text='NOBODY HELPS', sub='→ finish at the rim', kicker='READ 1', tone='gold')
    t0, t1 = seg(10)
    clip('04-corner', t0, t1, 'corner', [(t0, 0.0), (W(10, 'corner'), mc['help']), (t1 - 0.2, mc['shot_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('corner', 0, 99, t0, t1) + [ring('X4', W(10, 'corner') - 0.1, W(10, 'kicks') + 0.4, RED, 1.0, True),
                                                            proute('O2', mc['drive'], mc['p_kick'], mc['drive'], mc['p_kick'])],
         [pin('O4', 'OPEN THREE', W(10, 'Open'), t1, 'gold')])
    item('name', S(10), t1, text='THE CORNER HELPS', sub='→ kick to the corner', kicker='READ 2', tone='gold')
    t0, t1 = seg(11)
    clip('04-weak', t0, t1, 'rise', [(t0, 0.0), (t1, mr['help'] + 0.35)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('X5', W(11, 'weak-side') - 0.1, t1, RED, 1.0, True), path(BLC[:1] + [(5.0, 5.4), (4.55, 3.4), (3.4, 1.85)], S(11), t1, GOLD, 'O2')])
    item('name', S(11), seg(12)[1], text='WEAK-SIDE HELP', sub='→ the corner rises into the middle', kicker='READ 3', tone='gold')
    t0, t1 = seg(12)
    clip('04-rise', t0, t1, 'rise', [(t0, mr['help'] + 0.35), (W(12, 'never'), mr['cut'] + 0.4), (W(12, 'wing'), mr['fill'] + 0.5), (t1 - 0.2, mr['shot_in'] + 0.3)],
         same(CAM_BL, t0, t1),
         markers(t0, t1) + passes('rise', 0, 99, t0, t1) + [
             {**path([(-6.7, 1.3), (-3.4, 0.85), (0.8, 1.2)], None, None, RED, 'O5'), 'from': W(12, 'never'), 'to': W(12, 'stays')},
             {**blocked(-1.6, 1.0, None, None), 'from': W(12, 'baseline'), 'to': W(12, 'wing') - 0.1},
             proute('O5', mr['cut'], mr['p_cut_c'], mr['cut'] - 0.1, mr['p_cut'] + 0.3),
             proute('O3', mr['fill'], mr['p_cut'] + 0.6, mr['fill'], mr['p_cut'] + 0.6, WHITE), glow(-6.65, 1.45, W(12, 'corner', 1) - 0.3, t1, 1.0)])

    # ============================================================================================ 5 KEY DETAILS
    chapter(5, 13, 'KEY DETAILS', 'Eyes, timing, spacing.')
    t0, t1 = seg(13)
    clip('05-eyes', t0, t1, 'corner', [(t0, 0.3), (t1, mc['help'] - 0.1)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + [ring('O2', S(13), t1, GOLD, 1.0, True)], [pin('O2', 'EYES UP', W(13, 'eyes'), t1, 'gold')])
    item('point', S(13) - 0.2, seg(16)[1] + 0.1, heading='Key details', side='left', items=[
        {'text': 'Eyes up', 'at': r3(W(13, 'eyes') - 0.05)}, {'text': 'Attack the hip', 'at': r3(W(14, 'Attack') - 0.05)},
        {'text': 'Pass when he commits', 'at': r3(W(14, 'Pass') - 0.05)}, {'text': 'Top slides behind the drive', 'at': r3(W(15, 'top') - 0.05)},
        {'text': 'Corners stay filled', 'at': r3(W(16, 'corners') - 0.05)}])
    t0, t1 = seg(14)
    clip('05-commit', t0, t1, 'corner', [(t0, mc['help'] - 0.4), (W(14, 'commits'), mc['help'] + 0.3), (t1, mc['p_kick_c'] + 0.1)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + passes('corner', 0, 99, t0, t1) + [ring('X4', W(14, 'help') - 0.1, t1, RED, 1.0, True)])
    t0, t1 = seg(15)
    clip('05-slide', t0, t1, 'corner', [(t0, mc['drive']), (t1, mc['help'] + 0.6)], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + [proute('O1', mc['slide'], mc['help'] + 0.6, mc['slide'], mc['help'] + 0.6), ring('O1', W(15, 'top'), t1, GOLD, 1.0, True)])
    t0, t1 = seg(16)
    clip('05-corners', t0, t1, 'corner', [(t0, mc['p_kick'] - 0.2), (t1 - 0.2, DUR['corner'])], same(CAM_LEFT, t0, t1),
         markers(t0, t1) + passes('corner', 0, 99, t0, t1) + [ring('O4', S(16), t1, GOLD, 1.0, True), ring('O5', S(16), t1, GOLD, 1.0, True)])

    # ============================================================================================ 6 MORE REACTIONS
    chapter(6, 17, 'MORE REACTIONS', 'Middle drive · extra pass.')
    t0, t1 = seg(17)
    clip('06-mid', t0, t1, 'midcut', [(t0, 0.0), (W(17, 'Then'), mm['cut']), (t1 - 0.2, mm['layup_in'] + 0.3)], same(CAM_BL, t0, t1),
         markers(t0, t1) + passes('midcut', 0, 99, t0, t1) + [ring('X5', W(17, 'weak-side') - 0.1, W(17, 'Then') + 0.5, RED, 1.0, True),
                                                            proute('O5', mm['cut'], mm['gather'], mm['cut'] - 0.1, mm['p_cut'] + 0.3),
                                                            proute('O3', mm['fill'], mm['p_cut'] + 0.4, mm['fill'], mm['p_cut'] + 0.4, WHITE)])
    item('name', S(17), t1, text='MIDDLE DRIVE', sub='→ baseline cut behind the helper', kicker='READ 4', tone='gold')
    t0, t1 = seg(18)
    clip('06-close', t0, t1, 'extra', [(t0, 0.2), (W(18, 'closeout'), mx['p_kick_c']), (t1, mx['p_kick_c'] + 0.25)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('extra', 0, 1, t0, t1) + [ring('X4', W(18, 'closeout') - 0.3, t1, RED, 1.0, True)])
    item('caption', S(18), t1, text='HARD CLOSEOUT · THE DEFENSE ROTATED', tone='white')
    t0, t1 = seg(19)
    clip('06-extra', t0, t1, 'extra', [(t0, mx['p_kick_c'] + 0.25), (W(19, 'extra'), mx['p_extra'] + 0.1), (t1 - 0.2, mx['shot_in'] + 0.3)], same(CAM_R, t0, t1),
         markers(t0, t1) + passes('extra', 2, 99, t0, t1) + [ring('O4', W(19, 'extra') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(19), t1, text='EXTRA PASS · ONE PASS AHEAD OF THE DEFENSE')

    # ============================================================================================ 7 COMMON MISTAKES
    chapter(7, 20, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(20, 'lane', 'extra', 'CUTTING INTO THE DRIVING LANE', 'STAY WIDE · READY FOR THE KICK-OUT', ['O2', 'X2'], ['O2'], CAM_MAIN, CAM_MAIN),
            (22, 'blbad', 'rise', "BASELINE CUT INTO THE DRIVER'S PATH", 'RISE · THE WING FILLS THE CORNER', ['O5', 'X5'], ['O5', 'O3'], CAM_BL, CAM_BL),
            (24, 'hold', 'extra', 'CATCH AND HOLD · THE ADVANTAGE IS GONE', 'CATCH READY · EXTRA PASS', ['O2'], ['O2', 'O4'], CAM_R, CAM_R)]
    for n, (k, bad, good, tbad, tgood, rb, rg, cb, cg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            DG = DUR[play]
            if kind == 'mistake':
                p0 = 0.2 if bad != 'hold' else r3(max(0.0, M['hold']['p_kick'] - 1.2))
            else:
                p0 = 0.2 if good != 'extra' or n == 0 else r3(max(0.0, M['extra']['p_kick'] - 1.0))
            ov = markers(t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            ov += passes(play, 0, 99, t0, t1)
            clip(f'07-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.15, DG)], same(cb if kind == 'mistake' else cg, t0, t1), ov)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # ============================================================================================ 8 IN THE GAME
    chapter(8, 26, 'IN THE GAME', 'Game speed, then the replay.')
    t0, t1 = seg(26)
    DG = DUR['game']
    gs = max(Ee(26) + 0.3, t1 - 0.2 - DG)
    clip('08-speed', t0, t1, 'game', [(t0, 0.0), (gs, 0.0001), (t1 - 0.2, DG)], [key(t0, CAM_GAME), key(gs, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
         markers(t0, t1))
    item('badge', S(26), t1, text='GAME SPEED', tone='white')
    t0, t1 = seg(27)
    clip('08-r1', t0, t1, 'game', [(t0, mg['drive'] - 0.2), (W(27, 'rises'), mg['cut'] + 0.3), (t1, mg['p_cut_c'] + 0.15)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('game', 0, 0, t0, t1) + [ring('X5', W(27, 'helps') - 0.2, W(27, 'rises') + 0.4, RED, 1.0, True),
                                                         proute('O5', mg['cut'], mg['p_cut_c'], mg['cut'] - 0.1, mg['p_cut_c']),
                                                         proute('O3', mg['fill'], mg['p_cut_c'], mg['fill'], mg['p_cut_c'], WHITE)])
    item('badge', S(27) - 0.1, seg(29)[1] - 0.1, text='TACTICAL REPLAY')
    item('caption', S(27), t1, text='BASELINE DRIVE → RISE AND CATCH')
    t0, t1 = seg(28)
    clip('08-r2', t0, t1, 'game', [(t0, mg['p_cut_c'] + 0.15), (W(28, 'extra'), mg['p_extra'] + 0.05), (t1 - 0.2, mg['shot_in'] + 0.3)], same(CAM_BL, t0, t1),
         markers(t0, t1) + passes('game', 3, 99, t0, t1) + [ring('X3', S(28), W(28, 'extra'), RED, 1.0, True), ring('O3', W(28, 'extra') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(28), t1, text='CLOSEOUT → EXTRA PASS TO THE CORNER')
    t0, t1 = seg(29)
    mv('game', DUR['game'], DUR['game'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='08-sum')
    item('caption', S(29), t1, text='ONE DRIVE · TWO PASSES · A GREAT SHOT')

    # ============================================================================================ 9 SUMMARY
    chapter(9, 30, 'SUMMARY', 'Create. Keep. Finish.')
    t0, t1 = seg(30)[0], seg(31)[1]
    mv('corner', DUR['corner'], DUR['corner'], t0, t1, same(CAM_SUM, t0, t1, 0.96), markers(t0, t1), sid='09-sum')
    item('summary', t0 + 0.1, t1 + 0.2, heading='DRIVE AND KICK', items=[
        {'text': 'CREATE: MAKE A DEFENDER CHOOSE', 'at': r3(W(30, 'Create') - 0.1)},
        {'text': 'KEEP: PASS TO THE PLAYER HE LEFT', 'at': r3(W(30, 'Keep') - 0.1)},
        {'text': 'FINISH: SHOOT, OR ONE MORE PASS', 'at': r3(W(30, 'Finish') - 0.1)},
        {'text': 'OFF THE BALL: STAY VISIBLE', 'at': r3(W(31, 'off') - 0.1)},
        {'text': 'CORNERS FILLED', 'at': r3(W(31, 'keep') - 0.1)},
        {'text': "NEVER THE DRIVER'S PATH", 'at': r3(W(31, 'never') - 0.1)}])

    # ============================================================================================ 10 CHECK YOURSELF
    chapter(10, 32, 'CHECK YOURSELF', 'One question.')
    t0, t1 = seg(32)
    clip('10-q', t0, t1, 'rise', [(t0, 0.0), (W(32, 'helps'), mr['help'] + 0.3), (t1, mr['help'] + 0.3001)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [ring('X5', W(32, 'helps') - 0.3, t1, RED, 1.0, True), ring('O5', W(32, 'You', 1) - 0.1, t1, GOLD, 1.0, True)])
    # V2 (review R01): lower-left, 96 px: the top-left block covered O5, the weak-side corner the question is about.
    # Clearance checked per frame by projecting every player (min gap 109 px, name_clear.py in the V2 ENTREGA).
    item('name', W(32, 'Do'), t1, text='BASELINE OR MIDDLE?', sub='you are the weak-side corner', kicker='QUICK CHECK', tone='white',
         place='bl', size=96)
    t0, t1 = seg(33)
    clip('10-a', t0, t1, 'rise', [(t0, mr['help'] + 0.3), (t1 - 0.3, mr['shot_in'] + 0.3)], same(CAM_BL, t0, t1),
         markers(t0, t1) + passes('rise', 0, 99, t0, t1) + [proute('O5', mr['cut'], mr['p_cut_c'], mr['cut'], mr['p_cut_c']),
                                                          proute('O3', mr['fill'], mr['p_cut'] + 0.6, mr['fill'], mr['p_cut'] + 0.6, WHITE)])
    item('verdict', max(t0 + 0.1, S(33) - 0.3), t1, kind='correct', label='ANSWER', hold=1.2)
    item('caption', S(33), t1, text="RISE · STAY OUT OF THE DRIVER'S PATH")

    # ============================================================================================ OUTRO
    cut['outro'] = OUT
    clip('11-end', OUT, END, 'game', [(OUT, DUR['game']), (END, DUR['game'])], [key(OUT, CAM_MAIN), key(END, CAM_MAIN)])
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
