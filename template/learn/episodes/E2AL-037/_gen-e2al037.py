#!/usr/bin/env python3
"""E2A LEARN 037 - The Elevator Screen (E2AL-037). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al037.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/elevator.py on stagger on offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-037/_gen-e2al037.py --voice e2al037/mix.final.wav --out /tmp/e2al37/props.json [--meta M.json]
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
PL = {k.replace('e2al37-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the elevator screen', 'Initial positioning', 'Timing and screening legality', "The shooter's responsibilities",
            'Reading the defense', 'Secondary offensive options', 'Elevator screen variations', 'Common mistakes', 'Complete game situations']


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

    FIRST = [0, 5, 10, 15, 19, 23, 29, 32, 46]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_L = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # the stagger side
    CAM_LP = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.36, 0.13, 0.15))       # stagger side + right panel
    CAM_LT = cam((-5.4, 0.6, 0.6, 9.4), pitch=44, safe=(0.06, 0.06, 0.14, 0.16))         # tight on the doors
    CAM_GAME = {**CAM_MAIN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def screens(play, fr, to):
        """the two screen indicators while each screen is set"""
        out = []
        for s in PL[play]['learnMeta']['screens']:
            if s['kind'] == 'off-ball':
                out.append(scr(s['screener'], pfrom=s['t_set'], pto=s['t_off']))
        return out

    def std(play, t0, t1):
        return markers(t0, t1) + screens(play, t0, t1) + passes(play, 0, 99, t0, t1)

    def ppos(play, pid, t):
        w = PL[play]['tracks'][pid]
        if t <= w[0][0]:
            return (-w[0][1], w[0][2])
        for a_, b_ in zip(w, w[1:]):
            if a_[0] <= t <= b_[0]:
                f = (t - a_[0]) / max(1e-9, b_[0] - a_[0])
                return (-(a_[1] + f * (b_[1] - a_[1])), a_[2] + f * (b_[2] - a_[2]))
        return (-w[-1][1], w[-1][2])

    def doors_scr(play, fr=None, to=None):
        """screen indicators ONLY while the doors are set (stationary)"""
        out = []
        for s_ in PL[play]['learnMeta']['screens']:
            if s_['kind'] == 'off-ball' and s_['legal']:
                out.append(scr(s_['screener'], pfrom=s_['t_set'], pto=s_['t_off']))
        return out

    def std(play, t0, t1):
        return markers(t0, t1) + doors_scr(play) + passes(play, 0, 99, t0, t1)

    def gapline(fr, to, color=GOLD, label='GAP'):
        return [seg_line((-2.15, 6.55), (-3.85, 6.55), fr, to, color), ftext(label, -3.0, 5.85, fr, to, 0.5, color)]

    def tdline(play, fr, to):
        """time and distance: the chaser's distance to the wall when the doors are set"""
        c = PL[play]['learnMeta']['elevator']['closings'][0]
        px = ppos(play, c['chaser'], c['t_set'])
        wall = (-3.0, 6.55)
        txt = f"{c['dist']:.1f} M · 2 STEPS" if c['legal'] else f"{c['dist']:.1f} M · TOO LATE"
        col = GOLD if c['legal'] else RED
        return [seg_line(px, wall, fr, to, col), {**pin(c['chaser'], txt, fr, to, 'gold' if c['legal'] else 'red'), '_scr': True}]

    mt, ma, msw, mh, mk, mp = (M[k] for k in ('trail', 'anticip', 'switch', 'help', 'kick', 'pnr'))
    md, mhr, mg3 = M['decoy'], M['horns'], M['game3']

    # =========================================================================================== 01 UNDERSTANDING
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE ELEVATOR', 'SCREEN'],
         sub='Two screeners, one gap, one shooter. The doors close legally.', code='E2AL-037')
    chapter(1, 0, 'UNDERSTANDING THE ELEVATOR', 'Two screeners. One gap.')
    t0, t1 = 0.0, B(2)
    clip('01-open', t0, t1, 'trail', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, mt['go'] - 0.1)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_L)],
         markers(S(0) - 0.4, t1) + [ring('O4', W(0, 'screeners'), t1, GOLD, 0.95), ring('O5', W(0, 'screeners'), t1, GOLD, 0.95)]
         + gapline(W(0, 'gap'), t1) + [ring('O2', W(0, 'shooter') - 0.1, t1, GOLD, 1.0, True)])
    item('caption', W(1, 'elevator') - 0.2, t1, text='AN OFF-BALL ACTION TO FREE A PERIMETER SHOOTER')
    t0, t1 = seg(2)
    mv('trail', mt['go'] - 0.1, mt['go'], t0, t1, same(CAM_L, t0, t1), markers(t0, t1) + [
        ring('O2', W(2, 'shooter'), t1, GOLD, 1.0, True), ring('O4', W(2, 'Two'), t1, WHITE, 0.95), ring('O5', W(2, 'Two'), t1, WHITE, 0.95),
        ring('O1', W(2, 'passer'), t1, GOLD, 0.95), ring('O3', W(2, 'player'), t1, GOLD, 0.95)],
       [pin('O2', 'SHOOTER', W(2, 'shooter'), t1, 'gold'), pin('O4', 'SCREENER', W(2, 'Two'), t1, 'white'),
        {**pin('O5', 'SCREENER', W(2, 'Two'), t1, 'white'), 'z': 0.0, 'dy': 78}, pin('O1', 'PASSER', W(2, 'passer'), t1, 'gold'),
        pin('O3', 'SPACING', W(2, 'player'), t1, 'gold')], sid='01-roles')
    t0, t1 = seg(3)
    clip('01-full', t0, t1, 'trail', [(t0, 0.0), (t1 - 0.2, mt['shot_in'] + 0.4)], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.97), 'linear')],
         std('trail', t0, t1))
    item('badge', t0 + 0.1, t1, text='GAME SPEED', tone='white')
    t0, t1 = seg(4)
    clip('01-legal', t0, t1, 'trail', [(t0, mt['through'] - 0.6), (W(4, 'still') + 0.2, mt['doors_set'] + 0.05), (t1, mt['door_out_hit'] + 0.6)],
         [key(t0, push(CAM_LT, 0.92)), key(t1, push(CAM_LT, 0.86), 'linear')],
         markers(t0, t1) + doors_scr('trail') + [ring('X2', W(4, 'defender') - 0.2, t1, RED, 1.0, True)] + tdline('trail', W(4, 'still'), t1)
         + [proute('X2', mt['door_out_hit'] - 0.2, mt['door_out_hit'] + 1.2, mt['doors_set'], mt['door_out_hit'] + 0.6, RED, True)])
    item('badge', S(4) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('point', W(4, 'legally') - 0.3, t1 + 0.1, heading='The doors close legally', side='left', items=[
        {'text': 'One short step', 'at': r3(W(4, 'short') - 0.05)}, {'text': 'Completely still', 'at': r3(W(4, 'completely') - 0.05)},
        {'text': 'Before the defender arrives', 'at': r3(W(4, 'before') - 0.05)}, {'text': 'All the way around', 'at': r3(W(4, 'has') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 02 INITIAL POSITIONING
    chapter(2, 5, 'INITIAL POSITIONING', 'Ten players. Every spot has a purpose.')
    t0, t1 = seg(5)
    mv('trail', 0.0, 0.4, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1) + [ring('O2', S(5), t1, GOLD, 1.0, True), ring('X2', W(5, 'defender'), t1, WHITE, 0.95),
                                                                       sep('O2', 'X2', W(5, 'defender'), t1)], sid='02-shooter')
    item('caption', S(5), t1, text='THE SHOOTER STARTS LOW, OUTSIDE THE LANE')   # V2 S-3SEC: he waits on the block, steps under the rim only to sell
    t0, t1 = seg(6)
    mv('trail', mt['doors_open'], mt['doors_open'] + 0.2, t0, t1, same(CAM_LT, t0, t1),
       markers(t0, t1) + [ring('O4', S(6), t1, GOLD, 0.95), ring('O5', S(6), t1, GOLD, 0.95)] + gapline(W(6, 'about') - 0.2, t1, GOLD, '≈ 1 M GAP'),
       sid='02-doors')
    item('caption', S(6), t1, text='SIDE BY SIDE, INSIDE THE ARC · A GAP OF ABOUT ONE METRE')
    t0, t1 = seg(7)
    mv('trail', mt['doors_open'] + 0.2, mt['doors_open'] + 0.4, t0, t1, same(CAM_LP, t0, t1),
       markers(t0, t1) + [ring('O1', S(7), t1, GOLD, 1.0, True), path([(1.35, 8.85), (-0.9, 8.75), (-3.0, 8.45)], W(7, 'angle') - 0.4, t1, GOLD, 'O1', True),
                          glow(-3.2, 8.4, W(7, 'exit') - 0.2, t1, 0.9)], [pin('O1', 'PASSER', S(7), t1, 'gold')], sid='02-passer')
    item('caption', S(7), t1, text='OPPOSITE SLOT · A CLEAR ANGLE TO THE EXIT')
    t0, t1 = seg(8)
    mv('trail', mt['doors_open'] + 0.4, mt['sell'] + 0.6, t0, t1, same(CAM_MAIN, t0, t1),
       markers(t0, t1) + [ring('O3', S(8), t1, GOLD, 1.0, True), ring('X3', W(8, 'help') - 0.2, t1, WHITE, 0.95), sep('O3', 'X3', W(8, 'help') - 0.2, t1)],
       [pin('O3', 'WEAK-SIDE CORNER', S(8), t1, 'gold')], sid='02-fifth')
    item('caption', W(8, 'help') - 0.3, t1, text='DEFENDER CANNOT HELP')
    t0, t1 = seg(9)
    mw = M['m-wide']
    mv('m-wide', mw['doors_open'], mw['doors_open'] + 0.3, t0, t1, same(CAM_L, t0, t1),
       markers(t0, t1) + [seg_line((-1.4, 6.55), (-4.6, 6.55), S(9), t1, RED), ftext('3.2 M', -3.0, 5.85, S(9), t1, 0.5, RED),
                          ring('O4', S(9), t1, RED, 0.95), ring('O5', S(9), t1, RED, 0.95)], sid='02-wrong')
    item('caption', S(9), t1, text='TOO FAR APART · A CROWDED SLOT = PREDICTABLE', tone='red')

    # =========================================================================================== 03 TIMING AND LEGALITY
    chapter(3, 10, 'TIMING AND SCREENING LEGALITY', 'One movement at a time.')
    t0, t1 = seg(10)
    clip('03-set', t0, t1, 'trail', [(t0, 0.15), (t1, mt['doors_open'] + 0.3)], same(CAM_LT, t0, t1),
         markers(t0, t1) + [proute('O4', 0.2, mt['doors_open'], 0.15, mt['doors_open'], WHITE, True), proute('O5', 0.2, mt['doors_open'], 0.15, mt['doors_open'], WHITE, True),
                            {**scr('O4'), 'pfrom': mt['doors_open'], 'pto': 30}, {**scr('O5'), 'pfrom': mt['doors_open'], 'pto': 30}, ring('O2', W(10, 'shooter'), t1, GOLD, 1.0, True)],
         [pin('O2', 'WAITS', W(10, 'shooter'), t1, 'white')])
    item('caption', S(10), t1, text='1 · SCREEN FIRST · SHOOTER WAITS')   # V2 SYS-7: was 2 captions, the 1st on screen 1.7 s
    t0, t1 = seg(11)
    clip('03-go', t0, t1, 'trail', [(t0, mt['sell'] - 0.1), (W(11, 'plants'), mt['go'] - 0.1), (t1, mt['through'] - 0.15)], same(CAM_LT, t0, t1),
         markers(t0, t1) + [proute('O2', mt['sell'], mt['through'], mt['sell'], mt['through'])],
         [pin('O2', 'SELL', S(11), W(11, 'plants'), 'white'), pin('O2', 'PLANT · GO', W(11, 'plants'), t1, 'gold')])
    item('caption', S(11), t1, text='2 · SELL · PLANT · THROUGH THE GAP')
    t0, t1 = seg(12)
    clip('03-close', t0, t1, 'trail', [(t0, mt['through'] - 0.25), (t1, mt['doors_set'] + 0.12)], [key(t0, push(CAM_LT, 0.9)), key(t1, push(CAM_LT, 0.86), 'linear')],
         markers(t0, t1) + [ring('O4', W(12, 'both'), t1, GOLD, 0.95), ring('O5', W(12, 'both'), t1, GOLD, 0.95)] + gapline(S(12), W(12, 'both'), WHITE, 'HIPS THROUGH'),
         [pin('O4', 'ONE STEP', W(12, 'step') - 0.3, t1, 'gold')])
    item('badge', S(12) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(12), t1, text='3 · HIPS THROUGH → ONE SHORT STEP TOGETHER')
    t0, t1 = seg(13)
    clip('03-td', t0, t1, 'trail', [(t0, mt['doors_set']), (t1 - 0.4, mt['door_out_hit'] + 0.25)], [key(t0, push(CAM_LT, 0.86)), key(t1, push(CAM_LT, 0.84), 'linear')],
         markers(t0, t1) + doors_scr('trail') + tdline('trail', S(13), t1) + [ring('X2', S(13), t1, RED, 1.0, True)])
    item('badge', S(13) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('point', W(13, 'Still') - 0.2, t1 + 0.1, heading='FIBA · time and distance', side='left', items=[
        {'text': 'Stationary before contact', 'at': r3(W(13, 'Still'))}, {'text': '≥ 2 normal steps away', 'at': r3(W(13, 'two') - 0.05)},
        {'text': 'Against a moving opponent', 'at': r3(W(13, 'moving') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(14)
    mm = M['m-moving']
    clip('03-never', t0, t1, 'm-moving', [(t0, mm['doors'] - 0.5), (t1 - 0.3, mm['foul'] + 0.5)], [key(t0, push(CAM_LT, 0.88)), key(t1, push(CAM_LT, 0.84), 'linear')],
         markers(t0, t1) + [ring('X2', S(14), t1, RED, 1.0, True)], [{**pin('O5', 'MOVING SCREEN', None, None, 'red'), 'pfrom': mm['foul'] - 0.05, 'pto': 30}])
    item('verdict', S(14) - 0.2, t1, kind='mistake', label='ILLEGAL', hold=1.2)
    item('caption', S(14) + 0.3, t1, text='NEVER STEP INTO HIS PATH AT THE LAST MOMENT', tone='red')

    # =========================================================================================== 04 SHOOTER
    chapter(4, 15, "THE SHOOTER'S RESPONSIBILITIES", 'He makes the doors work.')
    t0, t1 = seg(15)
    clip('04-speed', t0, t1, 'trail', [(t0, mt['sell'] - 0.2), (W(15, 'explode'), mt['go']), (t1, mt['through'] - 0.3)], same(CAM_LT, t0, t1),
         markers(t0, t1) + [ring('O2', S(15), t1, GOLD, 1.0, True)], [pin('O2', 'SLOW', S(15), W(15, 'explode') - 0.1, 'white'), pin('O2', 'EXPLODE', W(15, 'explode'), t1, 'gold')])
    item('caption', S(15), t1, text='CHANGE SPEED: SLOW TO SET UP, THEN EXPLODE')
    t0, t1 = seg(16)
    clip('04-angle', t0, t1, 'trail', [(t0, mt['go'] - 0.3), (t1, mt['through'] + 0.1)], same(CAM_LT, t0, t1),
         markers(t0, t1) + [proute('O2', mt['go'], mt['p_slot_c'], mt['go'] - 0.3, mt['through'] + 0.1)] + gapline(W(16, 'tight') - 0.2, t1))
    item('caption', S(16), t1, text='SELL · TIGHT ANGLE THROUGH THE GAP')
    t0, t1 = seg(17)
    clip('04-ready', t0, t1, 'trail', [(t0, mt['p_slot'] - 0.2), (t1 - 0.2, mt['shot'] + 0.25)], [key(t0, CAM_L), key(t1, push(CAM_L, 0.86), 'linear')],
         markers(t0, t1) + passes('trail', 0, 99, t0, t1) + [ring('O2', S(17), t1, GOLD, 1.0, True)],
         [pin('O2', 'HANDS READY', S(17), W(17, 'Feet') - 0.1, 'gold'), pin('O2', 'CHEST TO THE RIM', W(17, 'Feet'), t1, 'gold')])
    item('badge', S(17) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(17), t1, text='HANDS READY · FEET UNDER YOU · BALANCED')
    t0, t1 = seg(18)
    clip('04-jump', t0, t1, 'anticip', [(t0, ma['go'] + 0.1), (t1, ma['plant'] + 0.2)], same(CAM_L, t0, t1),
         markers(t0, t1) + [ring('X2', S(18), t1, RED, 1.0, True), proute('X2', ma['jump'], ma['plant'] + 0.6, ma['go'] + 0.1, ma['plant'] + 0.2, RED, True)])
    item('caption', S(18), t1, text="HE JUMPS THE EXIT: DON'T FORCE IT", tone='white')

    # =========================================================================================== 05 READING THE DEFENSE
    chapter(5, 19, 'READING THE DEFENSE', 'Four reactions. Four answers.')
    reads = [(19, 'trail', mt['go'] + 0.6, mt['shot_in'] + 0.3, 'HE TRAILS', '→ THE DOORS CLOSE · CATCH AND SHOOT', 'X2'),
             (20, 'anticip', ma['go'] + 0.2, ma['layup_in'] + 0.3, 'HE ANTICIPATES THE EXIT', '→ PLANT · BACKDOOR', 'X2'),
             (21, 'switch', msw['switch'] - 0.3, msw['layup_in'] + 0.3, 'THE DEFENSE SWITCHES', '→ SEAL THE SMALLER DEFENDER · SCORE INSIDE', 'X4'),
             (22, 'help', mh['help'] - 0.4, mh['layup_in'] + 0.3, 'AGGRESSIVE HELP', '→ THE SCREENER SLIPS TO THE RIM', 'X5')]
    for n, (k, play, p0, p1, txt, sub, who) in enumerate(reads):
        t0, t1 = seg(k)
        clip(f'05-r{n + 1}', t0, t1, play, [(t0, p0), (t1 - 0.15, p1)], same(CAM_L, t0, t1), std(play, t0, t1) + [ring(who, S(k), t1, RED, 1.0, True)])
        item('name', S(k), t1, text=txt, sub=sub, kicker=f'READ {n + 1}', tone='gold')

    # =========================================================================================== 06 SECONDARY OPTIONS
    chapter(6, 23, 'SECONDARY OFFENSIVE OPTIONS', 'More than one shot.')
    t0, t1 = seg(23)
    clip('06-slip', t0, t1, 'help', [(t0, mh['slip'] - 0.2), (t1 - 0.15, mh['layup_in'] + 0.3)], same(CAM_L, t0, t1),
         std('help', t0, t1) + [ring('O5', S(23), t1, GOLD, 1.0, True), proute('O5', mh['slip'], mh['p_slip_c'], mh['slip'] - 0.2, mh['layup'])])
    item('caption', S(23), t1, text='THE SCREENER SLIPS TO THE BASKET')
    t0, t1 = seg(24)
    clip('06-bd', t0, t1, 'anticip', [(t0, ma['plant'] - 0.2), (t1 - 0.15, ma['layup_in'] + 0.3)], same(CAM_L, t0, t1),
         std('anticip', t0, t1) + [ring('O2', S(24), t1, GOLD, 1.0, True), proute('O2', ma['bd'], ma['p_bd_c'], ma['plant'], ma['layup'])])
    item('caption', S(24), t1, text='THE SHOOTER CUTS BACKDOOR')
    t0, t1 = seg(25)
    clip('06-kick', t0, t1, 'kick', [(t0, mk['help'] + 0.2), (t1 - 0.15, mk['shot_in'] + 0.3)], same(CAM_LP, t0, t1),
         std('kick', t0, t1) + [ring('X1', S(25), W(25, 'extra'), RED, 1.0, True), ring('O1', W(25, 'extra'), t1, GOLD, 1.0, True)])
    item('caption', S(25), t1, text='A SECONDARY PERIMETER PASS · OPEN THREE')
    t0, t1 = seg(26)
    clip('06-mm', t0, t1, 'switch', [(t0, msw['seal'] - 0.4), (t1 - 0.15, msw['layup_in'] + 0.3)], same(CAM_L, t0, t1),
         std('switch', t0, t1) + [ring('O4', S(26), t1, GOLD, 1.0, True), ring('X2', S(26), t1, RED, 0.95)], [pin('O4', 'MISMATCH', S(26), t1, 'gold')])
    item('caption', S(26), t1, text='AN INTERIOR MISMATCH AFTER THE SWITCH')
    t0, t1 = seg(27)
    clip('06-pnr', t0, t1, 'pnr', [(t0, mp['recover'] - 0.4), (t1 - 0.15, mp['layup_in'] + 0.3)], same(CAM_L, t0, t1),
         std('pnr', t0, t1) + [ring('O5', W(27, 'screener'), t1, GOLD, 1.0, True),
                               proute('O5', mp['roll'], mp['p_roll_c'], mp['roll'], mp['layup'])])
    item('caption', S(27), W(27, 'Pick') - 0.1, text='NO SHOT? SCREENER FOLLOWS THE BALL', tone='white')
    item('caption', W(27, 'Pick'), t1, text='PICK AND ROLL AGAINST A MOVING DEFENSE')
    t0, t1 = seg(28)
    mv('trail', DUR['trail'], DUR['trail'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='06-sum')
    item('diagram', t0, t1 + 0.3, heading='IT FINISHES WITH THE BEST SHOT', cols=4, panels=[
        {'play': 'help', 't0': mh['slip'], 't1': mh['layup'], 'label': 'SLIP', 'sub': 'the screener', 'tone': 'gold', 'ring': ['O5'], 'trail': 1.2},
        {'play': 'anticip', 't0': ma['plant'], 't1': ma['layup'], 'label': 'BACKDOOR', 'sub': 'the shooter', 'tone': 'gold', 'ring': ['O2'], 'trail': 1.2},
        {'play': 'kick', 't0': mk['p_kick'] - 0.6, 't1': mk['shot'], 'label': 'EXTRA PASS', 'sub': 'the passer', 'tone': 'gold', 'ring': ['O1'], 'trail': 1.2},
        {'play': 'switch', 't0': msw['seal'], 't1': msw['layup'], 'label': 'MISMATCH', 'sub': 'the screener', 'tone': 'gold', 'ring': ['O4'], 'trail': 1.2}])

    # =========================================================================================== 07 VARIATIONS
    chapter(7, 29, 'ELEVATOR SCREEN VARIATIONS', 'Same action. Different starts.')
    t0, t1 = seg(29)
    clip('07-decoy', t0, t1, 'decoy', [(t0, 0.2), (t1, md['through'] + 0.6)], same(CAM_L, t0, t1),
         markers(t0, t1) + doors_scr('decoy') + [proute('O2', md['decoy'], md['p_slot_c'], 0.3, md['through'] + 0.6)], [pin('O2', 'DECOY CUT', S(29), W(29, 'then'), 'gold')])
    item('name', S(29), t1, text='DECOY CUT', sub='baseline, then back up through the doors', kicker='VARIATION 1', tone='gold')
    t0, t1 = seg(30)
    clip('07-horns', t0, t1, 'horns', [(t0, 0.0), (t1, mhr['go'])], same(CAM_MAIN, t0, t1),
         markers(t0, t1) + passes('horns', 0, 99, t0, t1) + [proute('O4', 0.4, mhr['go'], 0.0, mhr['go'], WHITE, True), proute('O5', 0.3, mhr['go'], 0.0, mhr['go'], WHITE, True),
                            proute('O1', 0.4, 1.9, 0.0, mhr['go'], GOLD, True)], [pin('O4', 'HORNS', S(30), W(30, 'ball'), 'white')])
    item('name', S(30), t1, text='HORNS + BALL MOVEMENT', sub='elbows → the ball to the slot → the doors', kicker='VARIATION 2', tone='gold')
    t0, t1 = seg(31)
    mv('trail', mt['doors_open'] + 0.3, mt['go'], t0, t1, same(CAM_MAIN, t0, t1),
       markers(t0, t1) + gapline(W(31, 'gap'), t1) + [glow(-3.2, 8.4, W(31, 'exit'), t1, 0.9), space(6.4, 1.6, W(31, 'corner') - 0.2, t1, 1.1)], sid='07-keep')
    item('caption', S(31), t1, text='DISGUISE IT · KEEP THE GAP, THE EXIT AND THE CORNER OPEN')

    # =========================================================================================== 08 COMMON MISTAKES
    chapter(8, 32, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(32, 'm-moving', 'trail', 'CLOSING THE DOORS INTO HIM: OFFENSIVE FOUL', 'CLOSE EARLY · THEN STAY STILL', ['O5'], ['O4', 'O5']),
            (34, 'm-wide', 'trail', 'TOO FAR APART: NO DOOR', 'SHOULDER TO SHOULDER', ['O4', 'O5'], ['O4', 'O5']),
            (36, 'm-early', 'trail', 'LEAVING BEFORE THE SCREEN IS SET', 'WAIT · THEN GO', ['O2'], ['O2']),
            (38, 'm-speed', 'trail', 'ONE PREDICTABLE SPEED', 'SLOW · THEN EXPLODE', ['X2'], ['O2']),
            (40, 'm-late', 'trail', 'A LATE PASS', 'PASS AS HE COMES THROUGH', ['O1'], ['O1']),
            (42, 'm-crowd', 'trail', 'CONGESTION AROUND THE EXIT', 'HOLD YOUR SPACING', ['O3', 'X3'], ['O3']),
            (44, 'm-force', 'anticip', 'A CONTESTED SHOT AGAINST ANTICIPATION', 'READ IT · GO BACKDOOR', ['X2'], ['O2'])]
    starts = {'m-moving': M['m-moving']['go'] + 0.6, 'm-wide': M['m-wide']['go'] - 0.1, 'm-early': 0.3, 'm-speed': M['m-speed']['go'] + 0.2,
              'm-late': M['m-late']['open'] - 0.6, 'm-crowd': M['m-crowd']['go'] - 0.6, 'm-force': M['m-force']['go'] + 0.1}
    goods = {32: mt['through'] - 0.6, 34: mt['go'] + 0.5, 36: mt['doors_open'] - 0.3, 38: mt['sell'], 40: mt['p_slot'] - 0.6, 42: mt['go'] - 0.3, 44: ma['plant'] - 0.5}
    for n, (k, bad, good, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            DG = DUR[play]
            p0 = starts[play] if kind == 'mistake' else goods[k]
            ov = std(play, t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            if kind == 'correct' and k == 32:
                ov += tdline('trail', S(kk), t1)
            if kind == 'mistake' and bad == 'm-moving':
                ov += tdline('m-moving', S(kk), t1)
            sc = []
            if bad == 'm-moving' and kind == 'mistake':
                sc = [{**pin('O5', 'OFFENSIVE FOUL', None, None, 'red'), 'pfrom': M['m-moving']['foul'] - 0.05, 'pto': DG}]
            p_end = DG if kind == 'mistake' else min(DG, p0 + (t1 - t0) + 0.6)
            cm = CAM_LT if play in ('m-moving', 'm-wide') or (kind == 'correct' and k in (32, 34)) else CAM_L
            anc = [(t0, p0), (t1 - 0.15, p_end)]
            if bad == 'm-moving' and kind == 'mistake':
                # slow motion through the illegal closing (doors moving into his path, contact), then hold on the foul
                mm = M['m-moving']
                anc = [(t0, p0), (t0 + 2.0, mm['doors'] - 0.2), (t1 - 0.5, mm['foul'] + 0.45), (t1 - 0.15, mm['foul'] + 0.5)]
            clip(f'08-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, anc, same(cm, t0, t1), ov, sc)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.2)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.2)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 09 GAME SITUATIONS + SUMMARY
    chapter(9, 46, 'COMPLETE GAME SITUATIONS', 'Three possessions, five on five.')
    t0, t1 = seg(46)
    mv('decoy', 0.0, 0.0001, t0, t1, same(CAM_GAME, t0, t1), markers(t0, t1), sid='09-in')
    games = [(47, 48, 'decoy', md, 'p_slot', 'shot_in', 'POSSESSION 1', 'OPEN PERIMETER SHOT'),
             (49, 50, 'horns', mhr, 'plant', 'layup_in', 'POSSESSION 2', 'ANTICIPATION → BACKDOOR'),
             (51, 52, 'game3', mg3, 'switch', 'layup_in', 'POSSESSION 3', 'SWITCH → INSIDE')]
    for n, (ka, kb, play, mm_, key_, endk, kick_, title_) in enumerate(games):
        t0, t1 = seg(ka)
        clip(f'09-g{n + 1}', t0, t1, play, [(t0, 0.0), (t1 - 0.15, min(DUR[play], mm_[endk] + 0.5))], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
             markers(t0, t1) + passes(play, 0, 99, t0, t1))
        item('badge', t0 + 0.1, t1, text='GAME SPEED', tone='white')
        item('name', S(ka), S(ka) + 2.6, text=title_, sub='five on five · game speed', kicker=kick_, tone='gold')
        t0, t1 = seg(kb)
        a0 = max(0.0, mm_[key_] - 1.6)
        clip(f'09-a{n + 1}', t0, t1, play, [(t0, a0), (t1 - 0.15, min(DUR[play], mm_[endk] + 0.3))], same(CAM_L, t0, t1),
             std(play, t0, t1) + ([proute('O2', md['decoy'], md['p_slot_c'], a0, md['p_slot_c'])] if play == 'decoy' else [])
             + (tdline('decoy', S(kb), t1) if play == 'decoy' else [])
             + ([ring('X2', S(kb), t1, RED, 1.0, True), proute('O2', mhr['bd'], mhr['p_bd_c'], a0, mhr['layup'])] if play == 'horns' else [])
             + ([ring('O4', S(kb), t1, GOLD, 1.0, True), ring('X2', S(kb), t1, RED, 0.95)] if play == 'game3' else []))
        item('badge', t0 + 0.1, t1, text='ANALYSIS', tone='white')
    item('caption', S(48), seg(48)[1], text='THE DECOY MOVES HIM · LEGAL DOORS, TWO STEPS AHEAD · OPEN THREE')
    item('caption', S(50), seg(50)[1], text='HE RUNS OVER THE TOP · PLANT · BACKDOOR · FINISH')
    item('caption', S(52), seg(52)[1], text='A SMALLER DEFENDER ON THE SCREENER · SEAL · SCORE INSIDE')
    t0 = seg(53)[0]
    cut['outro'] = r3(S(54) - 0.35)
    t1 = cut['outro']
    clip('09-sum', t0, t1, 'trail', [(t0, DUR['trail']), (t1, DUR['trail'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='THE ELEVATOR SCREEN', items=[
        {'text': 'TIMING FIRST', 'at': r3(W(53, 'Timing') - 0.1)}, {'text': 'LEGAL SCREENS · STILL BEFORE CONTACT', 'at': r3(W(53, 'Legal') - 0.1)},
        {'text': 'READ THE DEFENSE', 'at': r3(W(53, 'read') - 0.1)}, {'text': 'TAKE WHAT IT GIVES YOU', 'at': r3(W(53, 'take') - 0.1)}])
    clip('09-end', t1, END, 'trail', [(t1, DUR['trail']), (END, DUR['trail'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its 'from' (voice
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

    ep = {'id': 'e2al-037-elevator-screen', 'title': 'E2A LEARN 037 - The Elevator Screen', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 1, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'L': CAM_L, 'LT': CAM_LT, 'LP': CAM_LP, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al037.fit.words.json'))
    ap.add_argument('--voice', default='e2al037/voice.wav')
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
