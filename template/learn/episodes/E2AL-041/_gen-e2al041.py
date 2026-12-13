#!/usr/bin/env python3
"""E2A LEARN 041 - The Iverson Cut (E2AL-041). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al041.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/iverson.py on stagger on offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-041/_gen-e2al041.py --voice e2al041/mix.final.wav --out /tmp/e2al41/props.json [--meta M.json]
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
PL = {k.replace('e2al41-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the Iverson cut', 'Initial positioning', 'Timing and execution', 'Reading defensive reactions',
            'Iverson into pick and roll', 'Iverson into handoff', 'The Iverson cut as a decoy', 'Common mistakes', 'Complete game situations']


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
        scr = list(scr) + [{k: v for k, v in o.items() if k != '_scr'} for o in ov if o.get('_scr')]
        ov = [o for o in ov if not o.get('_scr')]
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

    # ------------------------------------------------------------------------------------------------ helpers
    def B(k):
        return r3(S(k) - 0.25)

    def CH(k):
        return r3(Ee(k - 1) + 0.3)

    sep = lambda a, b, fr, to, color=GOLD: {'type': 'defSep', 'a': a, 'b': b, 'label': True, 'color': color, 'from': fr, 'to': to}
    glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
    blocked = lambda x, y, fr, to: {'type': 'blocked', 'at': E(x, y), 'color': RED, 'from': fr, 'to': to}
    plane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': 1.4, 'from': fr, 'to': to}
    proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                                 'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}
    path = lambda pts, fr, to, color=GOLD, p='O1', dashed=False: {'type': 'route', 'player': p, 't0': 0, 't1': 0, 'pts': [E(*q) for q in pts], 'color': color,
                                                                  'dashed': dashed, 'width': 0.42, 'noHead': False, 'from': fr, 'to': to}
    seg_line = lambda a, b, fr, to, color=GOLD: {'type': 'route', 'player': 'O1', 't0': 0, 't1': 0, 'pts': [E(*a), E(*b)], 'color': color,
                                                 'dashed': True, 'width': 0.3, 'noHead': True, 'from': fr, 'to': to}
    scr = lambda p, fr=None, to=None, **kw: {'type': 'screen', 'player': p, 'n': 1, 'flat': True, 'from': fr, 'to': to, **kw}

    def mv(play, p0, p1, t0, t1, cams, ov=(), scr_=(), sid=None, hold0=0.0):
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams, list(ov), list(scr_))

    FIRST = [0, 5, 10, 18, 24, 29, 33, 37, 51]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_L = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # the stagger side
    CAM_LP = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.36, 0.13, 0.15))       # stagger side + right panel
    CAM_TOP = cam((-6.9, 6.9, 3.2, 10.8), pitch=42, safe=(0.05, 0.05, 0.13, 0.15))       # the top of the floor: both screens, the lane, both wings
    CAM_GAME = {**CAM_MAIN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    # V2 (C-041-1, SYS-9): O1 brings the ball up from y 12.6, so the possession opens slightly higher and wider (O1's feet
    # 125 px above the bottom edge instead of 33 px, the whole backboard still in frame) and eases into CAM_GAME by 1.5 s.
    CAM_GAME0 = {**CAM_GAME, 'target': [CAM_GAME['target'][0], r3(CAM_GAME['target'][1] + 0.4), CAM_GAME['target'][2]], 'dist': r3(CAM_GAME['dist'] * 1.12)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)


    def ppos(play, pid, t):
        w = PL[play]['tracks'][pid]
        if t <= w[0][0]:
            return (-w[0][1], w[0][2])
        for a_, b_ in zip(w, w[1:]):
            if a_[0] <= t <= b_[0]:
                f = (t - a_[0]) / max(1e-9, b_[0] - a_[0])
                return (-(a_[1] + f * (b_[1] - a_[1])), a_[2] + f * (b_[2] - a_[2]))
        return (-w[-1][1], w[-1][2])


    def scrs(play, fr=None, to=None):
        """the two elbow screen indicators while each screen is set"""
        out = []
        for s_ in PL[play]['learnMeta']['screens']:
            if s_['kind'] == 'off-ball':
                out.append(scr(s_['screener'], pfrom=s_['t_set'], pto=s_['t_off']))
        return out

    def std(play, t0, t1):
        return markers(t0, t1) + scrs(play) + passes(play, 0, 99, t0, t1)

    def elbows(fr, to, color=GOLD, label='≈ 4.7 M'):
        return [seg_line((-2.35, 6.05), (2.35, 6.05), fr, to, color), ftext(label, 0.0, 5.35, fr, to, 0.5, color)]

    def td_pin(play, n, fr, to):
        s_ = PL[play]['learnMeta']['iverson']['screens'][n]
        return {**pin(s_['target'], f"{s_['td_at_set']:.1f} M · SET FIRST", fr, to, 'gold'), '_scr': True}

    LANE = [(4.45, 5.65), (3.4, 6.7), (2.35, 7.0), (0.0, 7.18), (-2.35, 7.0), (-3.95, 7.0), (-5.35, 7.05)]
    CATCH = (-5.35, 7.05)
    mt, mu, ma, msw, mf = (M[k] for k in ('trail', 'under', 'anticip', 'switch', 'flow'))
    mpd, mps, mdh, mdc, md2 = (M[k] for k in ('pnr-drop', 'pnr-show', 'dho', 'decoy', 'decoy2'))

    # =========================================================================================== 01 UNDERSTANDING
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE IVERSON', 'CUT'],
         sub='One cutter, two screens, across the top. An entry into the next action.', code='E2AL-041')
    chapter(1, 0, 'UNDERSTANDING THE IVERSON CUT', 'One cutter. Two screens.')
    t0, t1 = 0.0, B(2)
    clip('01-open', t0, t1, 'trail', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(0, 'runs') - 0.2, mt['go'] - 0.2), (t1, mt['past2'] + 0.5)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_TOP)],
         markers(S(0) - 0.4, t1) + scrs('trail') + [ring('O2', W(0, 'cutter') - 0.1, t1, GOLD, 1.0, True), ring('O4', W(0, 'screens'), t1, WHITE, 0.95),
                                                   ring('O5', W(0, 'screens'), t1, WHITE, 0.95), ring('X2', W(0, 'defender') - 0.1, t1, RED, 0.95),
                                                   proute('O2', mt['go'], mt['arrive'], mt['go'] - 0.2, mt['past2'] + 0.5)])
    item('caption', W(1, 'Iverson') - 0.2, t1, text='AN OFF-BALL ACTION: FROM ONE SIDE OF THE FLOOR TO THE OTHER')
    t0, t1 = seg(2)
    mv('trail', 0.3, 0.3001, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1) + [
        ring('O2', W(2, 'cutter'), t1, GOLD, 1.0, True), ring('O4', W(2, 'first'), t1, WHITE, 0.95), ring('O5', W(2, 'second'), t1, WHITE, 0.95),
        ring('O1', W(2, 'ball'), t1, GOLD, 0.95), ring('O3', W(2, 'spacing'), t1, GOLD, 0.95)],
       [pin('O2', 'CUTTER', W(2, 'cutter'), t1, 'gold'), pin('O4', 'SCREENER 1', W(2, 'first'), t1, 'white'),
        pin('O5', 'SCREENER 2', W(2, 'second'), t1, 'white'), pin('O1', 'BALL HANDLER', W(2, 'ball'), t1, 'gold'),
        pin('O3', 'SPACING', W(2, 'spacing'), t1, 'gold')], sid='01-roles')
    t0, t1 = seg(3)
    clip('01-full', t0, t1, 'trail', [(t0, 0.3), (t1 - 0.2, mt['layup_in'] + 0.3)], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.97), 'linear')],
         std('trail', t0, t1))
    item('badge', t0 + 0.1, t1, text='GAME SPEED', tone='white')
    t0, t1 = seg(4)
    clip('01-why', t0, t1, 'trail', [(t0, mt['past2'] - 0.4), (W(4, 'point') - 0.2, mt['p_wing_c'] + 0.1), (t1 - 0.2, mt['drive'] + 1.6)],
         same(CAM_L, t0, t1), std('trail', t0, t1) + [sep('O2', 'X2', W(4, 'separation') - 0.2, W(4, 'changes')),
                                                   proute('O2', mt['drive'], mt['layup'], mt['drive'] - 0.1, mt['drive'] + 1.6)])
    item('point', W(4, 'creates') - 0.3, t1 + 0.1, heading='What the cut creates', side='right', items=[
        {'text': 'Separation', 'at': r3(W(4, 'separation') - 0.05)}, {'text': 'A new point of attack', 'at': r3(W(4, 'point') - 0.05)},
        {'text': 'The next action', 'at': r3(W(4, 'next') - 0.05)}, {'text': 'An entry, not just a shot', 'at': r3(W(4, 'entry') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 02 INITIAL POSITIONING
    chapter(2, 5, 'INITIAL POSITIONING', 'Ten players. Every spot has a purpose.')
    t0, t1 = seg(5)
    mv('trail', 0.2, 0.45, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1) + [ring('O2', S(5), t1, GOLD, 1.0, True), ring('X2', W(5, 'defender'), t1, WHITE, 0.95),
                                                                         sep('O2', 'X2', W(5, 'defender'), t1)], sid='02-cutter')
    item('caption', S(5), t1, text='THE CUTTER STARTS ON THE WING')
    t0, t1 = seg(6)
    mv('trail', 0.45, 0.5, t0, t1, same(CAM_TOP, t0, t1),
       markers(t0, t1) + [ring('O4', S(6), t1, GOLD, 0.95), ring('O5', S(6), t1, GOLD, 0.95)] + elbows(W(6, 'almost') - 0.2, t1)
       + [path(LANE, W(6, 'cutting') - 0.2, t1, GOLD, 'O2', True)], [], sid='02-screens')
    item('caption', S(6), t1, text='SCREENERS AT THE ELBOWS · THE LANE RUNS JUST ABOVE THEM')
    t0, t1 = seg(7)
    mv('trail', 0.5, 0.5001, t0, t1, same(CAM_TOP, t0, t1),
       markers(t0, t1) + [ring('O1', S(7), t1, GOLD, 1.0, True), seg_line((0.6, 9.8), CATCH, W(7, 'window') - 0.3, t1, GOLD),
                          glow(CATCH[0], CATCH[1], W(7, 'far') - 0.2, t1, 0.9)], [pin('O1', 'ABOVE THE ARC', S(7), t1, 'gold')], sid='02-handler')
    item('caption', S(7), t1, text='THE BALL HANDLER HIGH · AN OPEN WINDOW TO THE FAR WING')
    t0, t1 = seg(8)
    mv('trail', 0.5001, 0.5002, t0, t1, same(CAM_MAIN, t0, t1),
       markers(t0, t1) + [ring('O3', S(8), t1, GOLD, 1.0, True), sep('O3', 'X3', W(8, 'Wide') - 0.2, t1),
                          space(0.0, 3.2, W(8, 'empty') - 0.2, t1, 1.8), ftext('EMPTY PAINT', 0.0, 3.2, W(8, 'empty') - 0.2, t1, 0.5, GOLD)],
       [pin('O3', 'CORNER', S(8), t1, 'gold')], sid='02-corner')
    item('caption', W(8, 'Wide') - 0.2, t1, text='WIDE ON THE PERIMETER · EMPTY IN THE PAINT · NO EASY HELP')
    t0, t1 = seg(9)
    mc = M['m-crowd']
    clip('02-wrong', t0, t1, 'm-crowd', [(t0, 0.2), (t1, mc['go'] + 0.2)], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + [seg_line((-1.1, 6.05), (1.1, 6.05), S(9), t1, RED), ftext('2.2 M', 0.0, 5.35, S(9), t1, 0.5, RED),
                            ring('O4', S(9), t1, RED, 0.95), ring('O5', S(9), t1, RED, 0.95), ring('O3', W(9, 'corner') - 0.2, t1, RED, 0.95, True),
                            ring('X3', W(9, 'guard') - 0.3, t1, RED, 0.95)])
    item('verdict', S(9) - 0.2, S(9) + 1.4, kind='mistake', label='OVERCROWDED', hold=1.2)
    item('caption', S(9) + 0.4, t1, text='SCREENERS TOO CLOSE · THE CORNER DRIFTS UP · ONE DEFENDER GUARDS TWO', tone='red')

    # =========================================================================================== 03 TIMING AND EXECUTION
    chapter(3, 10, 'TIMING AND EXECUTION', 'Six steps. One rhythm.')
    t0, t1 = seg(10)
    clip('03-1', t0, t1, 'trail', [(t0, 0.3), (t1, mt['go'] + 0.05)], same(CAM_TOP, t0, t1),
         markers(t0, t1) + scrs('trail') + [ring('O2', S(10), t1, GOLD, 1.0, True), proute('O2', 0.5, mt['go'], 0.4, mt['go'])],
         [pin('O2', 'SLOW STEP', W(10, 'slow') - 0.2, t1, 'white')])
    item('caption', S(10), t1, text='1 · PREPARE THE DEFENDER: A SLOW STEP TO THE BASELINE')
    t0, t1 = seg(11)
    clip('03-2', t0, t1, 'trail', [(t0, mt['go'] - 0.1), (t1, mt['past1'] - 0.5)], [key(t0, push(CAM_TOP, 0.9)), key(t1, push(CAM_TOP, 0.86), 'linear')],
         markers(t0, t1) + scrs('trail') + [ring('O4', S(11), t1, GOLD, 1.0, True)], [pin('O4', 'STILL · FEET DOWN', W(11, 'still') - 0.2, t1, 'gold'), td_pin('trail', 0, W(11, 'before') - 0.2, t1)])
    item('badge', S(11) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(11), t1, text='2 · THE FIRST SCREEN IS SET BEFORE THE DEFENDER ARRIVES')
    t0, t1 = seg(12)
    clip('03-3', t0, t1, 'trail', [(t0, mt['past1'] - 0.6), (t1, mt['past1'] + 0.35)], [key(t0, push(CAM_TOP, 0.86)), key(t1, push(CAM_TOP, 0.84), 'linear')],
         markers(t0, t1) + scrs('trail') + [proute('O2', mt['go'], mt['past2'], mt['past1'] - 0.6, mt['past1'] + 0.35), ring('X2', W(12, 'past') - 0.2, t1, RED, 0.95)],
         [pin('O2', 'CHANGE OF SPEED', W(12, 'changes') - 0.2, W(12, 'shoulder') - 0.1, 'gold'), pin('O2', 'SHOULDER TO SHOULDER', W(12, 'shoulder'), t1, 'gold')])
    item('badge', S(12) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(12), t1, text='3 · CHANGE SPEED · SHOULDER TO SHOULDER PAST THE SCREEN')
    t0, t1 = seg(13)
    clip('03-4', t0, t1, 'trail', [(t0, mt['past1'] + 0.35), (t1, mt['past2'] + 0.45)], same(CAM_TOP, t0, t1, 0.95),
         markers(t0, t1) + scrs('trail') + [ring('X2', S(13), t1, RED, 1.0, True), ring('O5', W(13, 'second'), t1, GOLD, 0.95)],
         [pin('X2', 'FIGHTS TWICE', W(13, 'twice') - 0.4, t1, 'red')])
    item('caption', S(13), t1, text='4 · THE SECOND SCREEN: ANOTHER OBSTACLE')
    t0, t1 = seg(14)
    clip('03-5', t0, t1, 'trail', [(t0, mt['past2'] + 0.4), (t1 - 0.2, mt['p_wing_c'] + 0.25)], same(CAM_L, t0, t1),
         std('trail', t0, t1) + [sep('O2', 'X2', W(14, 'advantage') - 0.4, t1)])
    item('caption', S(14), t1, text='5 · THE BALL ARRIVES ONLY WITH AN ADVANTAGE')
    t0, t1 = seg(15)
    clip('03-6', t0, t1, 'trail', [(t0, mt['p_wing_c'] + 0.1), (t1 - 0.2, mt['drive'] + 1.9)], same(CAM_L, t0, t1),
         std('trail', t0, t1) + [proute('O2', mt['drive'], mt['layup'], mt['drive'] - 0.1, mt['drive'] + 1.9)])
    item('caption', S(15), t1, text='6 · STRAIGHT INTO THE NEXT ACTION')
    t0, t1 = seg(16)
    mfar = M['m-far']
    clip('03-close', t0, t1, 'm-far', [(t0, mfar['go'] - 0.2), (t1 - 0.2, mfar['between'] + 0.9)], same(CAM_TOP, t0, t1),
         markers(t0, t1) + scrs('m-far') + [ring('X2', W(16, 'wide') - 0.2, t1, RED, 1.0, True), proute('O2', mfar['go'], mfar['arrive'], mfar['go'] - 0.2, mfar['between'] + 0.9, RED, True)],
         [{**pin('X2', 'SLIPS BETWEEN', None, None, 'red'), 'pfrom': mfar['between'] - 0.1, 'pto': 30}])
    item('caption', S(16), W(16, 'Run') - 0.1, text='STAY CLOSE TO SCREENS')   # V2 (SYS-7): 4 words fit the 1.9 s before the next caption
    item('caption', W(16, 'Run'), t1, text='RUN WIDE → THE DEFENDER SLIPS BETWEEN', tone='red')
    t0, t1 = seg(17)
    clip('03-legal', t0, t1, 'trail', [(t0, mt['screen1_hit'] - 0.7), (t1 - 0.3, mt['screen1_hit'] + 0.4)], [key(t0, push(CAM_TOP, 0.84)), key(t1, push(CAM_TOP, 0.82), 'linear')],
         markers(t0, t1) + scrs('trail') + [ring('O4', S(17), t1, GOLD, 1.0, True)], [pin('O4', 'LEGAL', S(17), t1, 'gold')])
    item('badge', S(17) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('point', W(17, 'legal') - 0.2, t1 + 0.1, heading='FIBA · a legal screen', side='left', items=[
        {'text': 'Stationary', 'at': r3(W(17, 'stationary') - 0.05)}, {'text': 'Inside his own space', 'at': r3(W(17, 'inside') - 0.05)},
        {'text': 'Set before the contact', 'at': r3(W(17, 'set') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 04 READING THE DEFENSE
    chapter(4, 18, 'READING DEFENSIVE REACTIONS', 'The defense chooses. The offense reads.')
    reads = [(18, 'trail', mt['go'] + 0.9, mt['layup_in'] + 0.3, 'HE TRAILS', '→ CATCH · ATTACK HIS MOMENTUM', 'X2', CAM_LEFT),
             (19, 'under', mu['go'] + 0.0, mu['shot_in'] + 0.3, 'HE GOES UNDER', '→ THE SPACE IS ABOVE · CATCH AND SHOOT', 'X2', CAM_LEFT),
             (20, 'anticip', ma['go'] + 0.0, ma['layup_in'] + 0.3, 'HE ANTICIPATES THE CATCH', '→ PLANT · BACKDOOR', 'X2', CAM_LEFT),
             (21, 'switch', msw['switch'] - 0.3, msw['layup_in'] + 0.3, 'THEY SWITCH', '→ SEAL THE SMALLER DEFENDER · PLAY INSIDE', 'X4', CAM_LEFT),
             (22, 'flow', mf['front'] - 0.4, mf['layup_in'] + 0.3, 'THE SEAL IS DENIED', '→ KEEP MOVING · CLEAR · ATTACK · DIVE', 'X4', CAM_LEFT)]
    for n, (k, play, p0, p1, txt, sub, who, cm) in enumerate(reads):
        t0, t1 = seg(k)
        clip(f'04-r{n + 1}', t0, t1, play, [(t0, p0), (t1 - 0.15, p1)], same(cm, t0, t1), std(play, t0, t1) + [ring(who, S(k), t1, RED, 1.0, True)])
        item('name', S(k), t1, text=txt, sub=sub, kicker=f'READ {n + 1}', tone='gold')
    t0, t1 = seg(23)
    mv('trail', DUR['trail'], DUR['trail'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='04-sum')
    # V2 (C-041-2, SYS-7): 3 + 2 panels instead of one row of 5 -> mini courts 506 px wide (were 328), player numbers 18 px
    item('diagram', t0, t1 + 0.3, heading='THE DEFENSE CHOOSES · THE OFFENSE READS', cols=3, panels=[
        {'play': 'trail', 't0': mt['p_wing_c'] - 0.3, 't1': mt['layup'], 'label': 'TRAIL', 'sub': 'drive', 'tone': 'gold', 'ring': ['O2'], 'trail': 1.2},
        {'play': 'under', 't0': mu['past2'], 't1': mu['shot'], 'label': 'UNDER', 'sub': 'shoot', 'tone': 'gold', 'ring': ['O2'], 'trail': 1.2},
        {'play': 'anticip', 't0': ma['plant'], 't1': ma['layup'], 'label': 'ANTICIPATE', 'sub': 'backdoor', 'tone': 'gold', 'ring': ['O2'], 'trail': 1.2},
        {'play': 'switch', 't0': msw['seal'], 't1': msw['layup'], 'label': 'SWITCH', 'sub': 'seal inside', 'tone': 'gold', 'ring': ['O4'], 'trail': 1.2},
        {'play': 'flow', 't0': mf['drive'], 't1': mf['layup'], 'label': 'DENIED', 'sub': 'keep moving', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2}])

    # =========================================================================================== 05 INTO PICK AND ROLL
    chapter(5, 24, 'IVERSON INTO PICK AND ROLL', 'The catch is only the start.')
    t0, t1 = seg(24)
    clip('05-catch', t0, t1, 'pnr-show', [(t0, mps['p_wing'] - 0.3), (t1 - 0.15, mps['bs'] + 0.3)], same(CAM_L, t0, t1),
         std('pnr-show', t0, t1) + [ring('O5', W(24, 'second'), t1, GOLD, 1.0, True), proute('O5', mps['p_wing_c'] + 0.4, mps['bs'], mps['p_wing_c'], mps['bs'] + 0.3, WHITE, True)],
         [{**pin('O5', 'BALL SCREEN', None, None, 'gold'), 'pfrom': mps['bs'] - 0.2, 'pto': 30}])
    item('caption', S(24), t1, text='THE SECOND SCREENER STEPS OUT · A BALL SCREEN')
    t0, t1 = seg(25)
    clip('05-late', t0, t1, 'pnr-show', [(t0, mps['x5help'] - 0.4), (t1 - 0.15, mps['bs'] + 0.1)], same(CAM_L, t0, t1),
         std('pnr-show', t0, t1) + [ring('X5', S(25), t1, RED, 1.0, True), proute('X5', mps['x5help'], mps['bs'], mps['x5help'] - 0.4, mps['bs'] + 0.1, RED, True)],
         [{**pin('X5', 'LATE', None, None, 'red'), 'pfrom': mps['bs'] - 0.6, 'pto': 30}])
    item('caption', S(25), t1, text='HIS DEFENDER HELPED ON THE CUT · LATE TO THE SCREEN')
    t0, t1 = seg(26)
    clip('05-drop', t0, t1, 'pnr-drop', [(t0, mpd['drive'] - 0.3), (t1 - 0.15, mpd['shot_in'] + 0.3)], same(CAM_LEFT, t0, t1),
         std('pnr-drop', t0, t1) + [ring('X5', S(26), t1, RED, 1.0, True), ring('O2', W(26, 'Pull'), t1, GOLD, 1.0, True)])
    item('name', S(26), t1, text='DROP', sub='→ PULL UP FROM THE MIDDLE', kicker='COVERAGE 1', tone='gold')
    t0, t1 = seg(27)
    clip('05-show', t0, t1, 'pnr-show', [(t0, mps['drive'] - 0.2), (t1 - 0.15, mps['layup_in'] + 0.3)], same(CAM_LEFT, t0, t1),
         std('pnr-show', t0, t1) + [ring('X5', S(27), W(27, 'screener'), RED, 1.0, True), ring('O5', W(27, 'screener'), t1, GOLD, 1.0, True),
                                    proute('O5', mps['roll'], mps['p_roll_c'], mps['roll'], mps['layup'])])
    item('name', S(27), t1, text='SHOW', sub='→ THE SCREENER ROLLS INTO AN OPEN PAINT', kicker='COVERAGE 2', tone='gold')
    t0, t1 = seg(28)
    mv('pnr-show', DUR['pnr-show'], DUR['pnr-show'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='05-sum')
    item('table', t0 + 0.05, t1 + 0.3, heading='IVERSON → PICK AND ROLL · TWO ACTIONS IN TWO SECONDS', cols=[{'text': 'THE READ', 'at': r3(t0 + 0.2)}],
         rows=[{'label': 'Big drops', 'at': r3(t0 + 0.4), 'cells': ['PULL UP FROM THE MIDDLE']},
               {'label': 'Big shows', 'at': r3(t0 + 0.8), 'cells': ['THE SCREENER ROLLS · BOUNCE PASS']},
               {'label': 'Help on the cut', 'at': r3(t0 + 1.2), 'cells': ['HIS SCREEN DEFENDER IS LATE']}])

    # =========================================================================================== 06 INTO HANDOFF
    chapter(6, 29, 'IVERSON INTO HANDOFF', 'Two screens, then the ball.')
    t0, t1 = seg(29)
    clip('06-dribble', t0, t1, 'dho', [(t0, mdh['go'] - 0.3), (t1 - 0.15, mdh['past2'] - 0.1)], same(CAM_TOP, t0, t1),
         std('dho', t0, t1) + [ring('O1', W(29, 'ball'), t1, GOLD, 1.0, True), proute('O1', mdh['go'] + 0.2, mdh['handoff'], mdh['go'], mdh['past2'] - 0.1, WHITE, True)])
    item('caption', S(29), t1, text='THE BALL HANDLER DRIBBLES TOWARD THE CUTTER')
    t0, t1 = seg(30)
    clip('06-handoff', t0, t1, 'dho', [(t0, mdh['past2'] - 0.1), (t1 - 0.15, mdh['drive'] + 0.2)], [key(t0, push(CAM_L, 0.92)), key(t1, push(CAM_L, 0.9), 'linear')],
         std('dho', t0, t1) + [ring('X2', W(30, 'defender') - 0.2, t1, RED, 1.0, True)], [{**pin('O1', 'HANDOFF', None, None, 'gold'), 'pfrom': mdh['handoff'] - 0.2, 'pto': mdh['drive']}])
    item('badge', S(30) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(30), t1, text='TWO SCREENS, THEN THE HANDOFF · HIS DEFENDER IS BEHIND AGAIN')
    t0, t1 = seg(31)
    clip('06-turn', t0, t1, 'dho', [(t0, mdh['drive'] - 0.1), (t1 - 0.15, mdh['p_kick'] + 0.05)], same(CAM_MAIN, t0, t1),
         std('dho', t0, t1) + [ring('O2', S(31), W(31, 'weak-side') - 0.1, GOLD, 1.0, True), ring('X3', W(31, 'weak-side') - 0.2, t1, RED, 1.0, True),
                               proute('O2', mdh['drive'], mdh['p_kick'], mdh['drive'] - 0.1, mdh['p_kick'])])
    item('caption', S(31), t1, text='DOWNHILL · THE WEAK-SIDE DEFENDER HAS TO HELP')
    t0, t1 = seg(32)
    clip('06-kick', t0, t1, 'dho', [(t0, mdh['p_kick'] - 0.2), (t1 - 0.15, mdh['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('dho', t0, t1) + [ring('O3', S(32), t1, GOLD, 1.0, True), space(6.65, 1.4, S(32), W(32, 'One'), 1.0)])
    item('caption', S(32), t1, text='THE CORNER IS FILLED · ONE PASS, AN OPEN THREE')

    # =========================================================================================== 07 DECOY
    chapter(7, 33, 'THE IVERSON CUT AS A DECOY', 'The cutter moves the defense.')
    t0, t1 = seg(33)
    clip('07-watch', t0, t1, 'decoy', [(t0, mdc['go'] - 0.2), (t1 - 0.15, mdc['help'] + 0.1)], same(CAM_TOP, t0, t1),
         markers(t0, t1) + scrs('decoy') + [ring('O2', S(33), t1, GOLD, 1.0, True), band(DEF, S(33), t1)], [pin('O2', 'DECOY', W(33, 'point') - 0.2, t1, 'gold')])
    item('caption', S(33), t1, text='EVERYONE WATCHES THE CUTTER: THAT IS THE POINT')
    t0, t1 = seg(34)
    clip('07-slip1', t0, t1, 'decoy', [(t0, mdc['help'] - 0.2), (t1 - 0.15, mdc['layup_in'] + 0.3)], same(CAM_LEFT, t0, t1),
         std('decoy', t0, t1) + [ring('X4', S(34), W(34, 'slips'), RED, 1.0, True), ring('O4', W(34, 'slips') - 0.2, t1, GOLD, 1.0, True),
                                 proute('O4', mdc['slip'], mdc['p_slip_c'], mdc['slip'] - 0.1, mdc['layup'])])
    item('name', S(34), t1, text='HIS DEFENDER HELPS', sub='→ THE FIRST SCREENER SLIPS TO THE RIM', kicker='DECOY 1', tone='gold')
    t0, t1 = seg(35)
    clip('07-slip2', t0, t1, 'decoy2', [(t0, md2['help'] - 0.4), (t1 - 0.15, md2['layup_in'] + 0.3)], same(CAM_LEFT, t0, t1),
         std('decoy2', t0, t1) + [ring('X5', S(35), W(35, 'dives'), RED, 1.0, True), ring('O5', W(35, 'dives') - 0.2, t1, GOLD, 1.0, True),
                                  proute('O5', md2['slip'], md2['p_slip_c'], md2['slip'] - 0.1, md2['layup'])])
    item('name', S(35), t1, text='HE JUMPS THE CUT', sub='→ THE SECOND SCREENER DIVES INSIDE', kicker='DECOY 2', tone='gold')
    t0, t1 = seg(36)
    mv('decoy', DUR['decoy'] - 0.3, DUR['decoy'], t0, t1, same(CAM_TOP, t0, t1), markers(t0, t1) + [ring('O2', S(36), t1, GOLD, 1.0, True)],
       [pin('O2', 'NO TOUCH · THE ADVANTAGE', S(36), t1, 'gold')], sid='07-sum')
    item('caption', S(36), t1, text='HE NEVER TOUCHED THE BALL · HE CREATED THE ADVANTAGE')

    # =========================================================================================== 08 COMMON MISTAKES
    chapter(8, 37, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(37, 'm-angle', 'trail', 'A POOR SCREENING ANGLE', 'SQUARE TO HIS PATH · HIGH ENOUGH', ['O4', 'X2'], ['O4']),
            (39, 'm-moving', 'trail', 'A MOVING SCREEN: OFFENSIVE FOUL', 'SET EARLY · THEN STAY STILL', ['O5'], ['O4', 'O5']),
            (41, 'm-speed', 'trail', 'ONE CONSTANT SPEED', 'SLOW TO SET UP · THEN EXPLODE', ['O2', 'X2'], ['O2']),
            (43, 'm-far', 'trail', 'TOO FAR FROM THE SCREENS', 'SHOULDER TO SHOULDER', ['O2', 'X2'], ['O2']),
            (45, 'm-late', 'trail', 'A LATE PASS', 'PASS AS HE COMES OFF THE SECOND SCREEN', ['O1'], ['O1']),
            (47, 'm-crowd', 'dho', 'POOR WEAK-SIDE SPACING', 'KEEP THE CORNER FILLED', ['O3', 'X3'], ['O3']),
            (49, 'm-force', 'anticip', 'FORCING THE FIRST OPTION', 'READ THE DEFENDER · CUT BACKDOOR', ['X2'], ['O2'])]
    starts = {'m-angle': M['m-angle']['go'] - 0.1, 'm-moving': M['m-moving']['past1'] - 0.2, 'm-speed': M['m-speed']['past1'] - 0.2, 'm-far': M['m-far']['go'],
              'm-late': M['m-late']['open'] - 0.7, 'm-crowd': M['m-crowd']['p_wing'] - 0.2, 'm-force': M['m-force']['p_wing'] - 0.6}
    goods = {37: mt['go'] - 0.1, 39: mt['past1'] - 0.6, 41: mt['sell'], 43: mt['go'], 45: mt['past2'] - 0.6, 47: mdh['p_kick'] - 1.2, 49: ma['plant'] - 0.6}
    for n, (k, bad, good, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            DG = DUR[play]
            p0 = starts[play] if kind == 'mistake' else goods[k]
            ov = std(play, t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            sc = []
            if bad == 'm-moving' and kind == 'mistake':
                sc = [{**pin('O5', 'OFFENSIVE FOUL', None, None, 'red'), 'pfrom': M['m-moving']['foul'] - 0.05, 'pto': DG}]
            if kind == 'correct' and k == 39:
                sc = [td_pin('trail', 0, S(kk), t1)]
            p_end = DG if kind == 'mistake' else min(DG, p0 + (t1 - t0) + 0.6)
            cm = CAM_TOP if (bad in ('m-angle', 'm-moving', 'm-speed', 'm-far') ) else (CAM_MAIN if bad == 'm-crowd' else CAM_L)
            anc = [(t0, p0), (t1 - 0.15, p_end)]
            if bad == 'm-moving' and kind == 'mistake':
                mm = M['m-moving']
                anc = [(t0, p0), (t0 + 1.6, mm['moving'] - 0.1), (t1 - 0.5, mm['foul'] + 0.45), (t1 - 0.15, mm['foul'] + 0.5)]
            if bad == 'm-angle' and kind == 'mistake':
                anc = [(t0, p0), (t1 - 0.15, M['m-angle']['p_wing_c'] + 0.3)]
            if bad == 'm-far' and kind == 'mistake':
                anc = [(t0, p0), (t1 - 0.15, M['m-far']['p_wing_c'] + 0.2)]
            if bad == 'm-speed' and kind == 'mistake':
                anc = [(t0, p0), (t1 - 0.15, M['m-speed']['p_wing_c'] + 0.2)]
            if bad == 'm-late' and kind == 'mistake':
                anc = [(t0, p0), (t1 - 0.15, M['m-late']['p_wing_c'] + 0.2)]
            if bad == 'm-force' and kind == 'mistake':
                anc = [(t0, p0), (t1 - 0.15, M['m-force']['rim'] + 0.3)]
            if bad == 'm-crowd' and kind == 'mistake':
                anc = [(t0, p0), (t1 - 0.15, M['m-crowd']['dead'] + 0.3)]
            clip(f'08-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, anc, same(cm, t0, t1), ov, sc)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.2)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.2)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 09 GAME SITUATIONS + SUMMARY
    chapter(9, 51, 'COMPLETE GAME SITUATIONS', 'Three possessions, five on five.')
    t0, t1 = seg(51)
    mv('game1', 0.0, 0.0001, t0, t1, same(CAM_GAME0, t0, t1, 0.99), markers(t0, t1), sid='09-in')
    mg1, mg2, mg3 = M['game1'], M['game2'], M['game3']
    games = [(52, 53, 'game1', mg1, mg1['go'] - 0.4, 'shot_in', 'POSSESSION 1', 'OPEN PERIMETER SHOT'),
             (54, 55, 'game2', mg2, mg2['p_wing_c'] - 0.6, 'layup_in', 'POSSESSION 2', 'IVERSON → PICK AND ROLL'),
             (56, 57, 'game3', mg3, mg3['go'] - 0.2, 'layup_in', 'POSSESSION 3', 'ANTICIPATION → SECONDARY SCORE')]
    for n, (ka, kb, play, mm_, a0, endk, kick_, title_) in enumerate(games):
        t0, t1 = seg(ka)
        clip(f'09-g{n + 1}', t0, t1, play, [(t0, 0.0), (t1 - 0.15, min(DUR[play], mm_[endk] + 0.5))], [key(t0, CAM_GAME0), key(t0 + 1.5, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
             markers(t0, t1) + passes(play, 0, 99, t0, t1))
        item('badge', t0 + 0.1, t1, text='GAME SPEED', tone='white')
        item('name', S(ka), S(ka) + 2.6, text=title_, sub='five on five · game speed', kicker=kick_, tone='gold')
        t0, t1 = seg(kb)
        ov = std(play, t0, t1)
        if play == 'game1':
            ov += [ring('X2', S(kb), W(kb, 'catches') - 0.1, RED, 1.0, True), ring('O2', W(kb, 'catches') - 0.2, t1, GOLD, 1.0, True)]
        if play == 'game2':
            ov += [ring('X5', S(kb), W(kb, 'shows') - 0.1, RED, 1.0, True), ring('O5', W(kb, 'rolls') - 0.3, t1, GOLD, 1.0, True),
                   proute('O5', mg2['roll'], mg2['p_roll_c'], mg2['roll'], mg2['layup'])]
        if play == 'game3':
            ov += [ring('X2', S(kb), W(kb, 'Backdoor'), RED, 1.0, True), ring('X5', W(kb, 'help') - 0.2, W(kb, 'screener'), RED, 1.0, True),
                   ring('O5', W(kb, 'screener') - 0.2, t1, GOLD, 1.0, True), proute('O2', mg3['bd'], mg3['p_bd_c'], a0, mg3['p_bd_c'])]
        clip(f'09-a{n + 1}', t0, t1, play, [(t0, a0), (t1 - 0.15, min(DUR[play], mm_[endk] + 0.3))], same(CAM_L if play != 'game3' else CAM_MAIN, t0, t1), ov)
        item('badge', t0 + 0.1, t1, text='ANALYSIS', tone='white')
    item('caption', S(53), seg(53)[1], text='UNDER BOTH SCREENS · CATCH ABOVE HIM · OPEN THREE')
    item('caption', S(55), seg(55)[1], text='THE CATCH → BALL SCREEN · THE BIG SHOWS · ROLL · LAYUP')
    item('caption', S(57), seg(57)[1], text='HE ANTICIPATES · BACKDOOR · THE HELP ROTATES · THE SCREENER FINISHES')
    t0 = seg(58)[0]
    cut['outro'] = r3(S(59) - 0.35)
    t1 = cut['outro']
    clip('09-sum', t0, t1, 'trail', [(t0, DUR['trail']), (t1, DUR['trail'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='THE IVERSON CUT', items=[
        {'text': 'LEGAL SCREENS', 'at': r3(W(58, 'Legal') - 0.1)}, {'text': 'A CHANGE OF SPEED', 'at': r3(W(58, 'change') - 0.1)},
        {'text': 'STAY CLOSE TO THE SCREENS', 'at': r3(W(58, 'Stay') - 0.1)}, {'text': 'READ THE DEFENSE', 'at': r3(W(58, 'Read') - 0.1)},
        {'text': 'TURN THE CUT INTO THE NEXT ACTION', 'at': r3(W(58, 'turn') - 0.1)}])
    clip('09-end', t1, END, 'trail', [(t1, DUR['trail']), (END, DUR['trail'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # V2 SYS-7 (13 Dec 2026, owner QA, as E2AL-017): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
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

    ep = {'id': 'e2al-041-iverson-cut', 'title': 'E2A LEARN 041 - The Iverson Cut', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 1, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'L': CAM_L, 'TOP': CAM_TOP, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al041.fit.words.json'))
    ap.add_argument('--voice', default='e2al041/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # V2 SYS-3 (13 Dec 2026, as E2AL-017): the shared caption strip now sits at bottom 112, so a caption never covers the ball
    # or the ball carrier: bottom -> top; when both places cover it only at the very start, the caption comes in after the
    # contact (its text stays readable: words / 3.3 + 0.6 s).
    sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
    from caption_cover import place_captions, covers  # noqa: E402
    for c in props['learn']:
        if c['type'] == 'caption' and c.get('pos') != 'top':
            h = covers(props, c)
            if h['bottom'] and h['top'] and max(h['bottom']) - c['from'] < 1.0:
                need = len(c['text'].split()) / 3.3 + 0.6
                nf = r3(max(h['bottom']) - 0.2)
                assert c['to'] - nf >= need, c
                print(f"SYS-3 caption {c['from']:.2f} -> {nf:.2f}: {c['text']}", file=sys.stderr)
                c['from'] = nf
    left = place_captions(props)
    assert not left, ('SYS-3: captions cover the action at the bottom and at the top: reframe', left)
    print('SYS-3 captions moved to the top at', [round(c['from'], 2) for c in props['learn'] if c.get('pos') == 'top'], file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
