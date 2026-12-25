#!/usr/bin/env python3
"""E2A LEARN 031 - Attacking a Switching Defense (E2AL-031). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al031.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/switchkit.py on stagger / offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-031/_gen-e2al031.py --voice e2al031/mix.final.wav --out /tmp/e2al31/props.json [--meta M.json]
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
PL = {k.replace('e2al31-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding switching defense', 'Recognizing mismatches', 'Slipping the screen', 'Ghost screens',
            'Sealing after a switch', 'Re-screening and screening the mismatch', 'Punishing defensive help', 'Defensive counters',
            'Common mistakes', 'Complete game situations']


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

    FIRST = [3, 7, 13, 20, 25, 31, 36, 41, 46, 58]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_R = cam((-2.4, 7.3, -0.1, 11.2), pitch=38, safe=(0.05, 0.05, 0.13, 0.15))        # strong (right) side
    CAM_RP = cam((-2.4, 7.3, -0.1, 11.2), pitch=38, safe=(0.36, 0.05, 0.13, 0.15))       # right side + panel on the left
    CAM_TOP = cam((-3.2, 4.6, 5.0, 11.4), pitch=42, safe=(0.06, 0.06, 0.14, 0.16))       # the ball screen at the top
    CAM_BLK = cam((-0.8, 5.2, -0.1, 6.2), pitch=40, safe=(0.36, 0.06, 0.14, 0.16))       # right block, panel left
    CAM_BLKR = cam((-0.8, 7.3, -0.1, 6.4), pitch=40, safe=(0.05, 0.36, 0.14, 0.16))      # V2: right block + corner, panel RIGHT
    CAM_GAME = {**CAM_MAIN, 'yaw': -14, 'pitch': 32, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    CAM_GAMEM = {**CAM_MAIN, 'yaw': 14, 'pitch': 32, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0]
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def screens(play, fr, to):
        """the two screen indicators while each screen is set"""
        out = []
        for s in PL[play]['learnMeta']['screens']:
            out.append(scr(s['screener'], pfrom=s['t_set'], pto=s['t_off']))
        return out

    def std(play, t0, t1):
        return markers(t0, t1) + screens(play, t0, t1) + passes(play, 0, 99, t0, t1)

    sw, iso_, dr, sl, slb, gh, ghs, se, eb, fr_, rs, smm, kk, bl, sc, scl, db, fo, st, g1, g2, g3 = (M[k] for k in (
        'switch', 'iso', 'drive', 'slip', 'slip-bad', 'ghost', 'ghost-stay', 'seal', 'entry-bad', 'front', 'rescreen', 'screenmm',
        'kick', 'baseline', 'scram', 'scram-late', 'double', 'force', 'stand', 'g1', 'g2', 'g3'))
    mism = lambda fr, to, color=RED: [cov('X1', 'O5', fr, to, color), cov('X5', 'O1', fr, to, color)]
    sizes = lambda fr, to: [pin('O5', 'BIG', fr, to, 'gold', 26), pin('X1', 'SMALL', fr, to, 'red', 26),
                            pin('O1', 'QUICK', fr, to, 'gold', 26), pin('X5', 'SLOW BIG', fr, to, 'red', 26)]

    # =========================================================================================== INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['ATTACKING A', 'SWITCHING DEFENSE'],
         sub='Recognize, manipulate and punish the switch.', code='E2AL-031')
    t0, t1 = 0.0, B(1)
    clip('00-switch', t0, t1, 'switch', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(0, 'switches'), sw['switch'] - 0.2), (t1 - 0.2, sw['mismatch'] + 0.6)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_TOP)],
         markers(S(0) - 0.4, t1) + screens('switch', t0, t1) + [ring('X5', W(0, 'switches') - 0.2, t1, WHITE, 0.95), ring('X1', W(0, 'switches') - 0.2, t1, WHITE, 0.95)])
    item('caption', W(0, 'The') - 0.15, W(0, 'advantage') - 0.1, text='THE DEFENSE SWITCHES')   # V2 (SYS-7): starts on 'The'
    item('caption', W(0, 'advantage'), t1, text='THE ADVANTAGE IS GONE?', tone='white')
    t0, t1 = seg(1)
    mv('drive', dr['space'], dr['layup_in'] + 0.3, t0, t1, same(CAM_LEFT, t0, t1), std('drive', t0, t1) + [ring('O1', S(1), t1, GOLD, 1.0, True), ring('X5', S(1), t1, RED, 0.95)],   # V2 (SYS-3): panel left, nobody under it
       sid='00-drive')
    item('point', W(1, 'recognize') - 0.3, t1 + 0.1, heading='Attacking the switch', side='left', items=[
        {'text': 'Recognize', 'at': r3(W(1, 'recognize') - 0.05)}, {'text': 'Manipulate', 'at': r3(W(1, 'manipulate') - 0.05)},
        {'text': 'Punish', 'at': r3(W(1, 'punish') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(2)
    mv('seal', se['p_post'] - 0.6, se['layup_in'] + 0.3, t0, t1, same(CAM_R, t0, t1), std('seal', t0, t1) + [ring('O5', S(2), t1, GOLD, 1.0, True)], sid='00-seal')
    item('caption', S(2), t1, text='MUCH MORE THAN ISOLATING A MISMATCH')

    # =========================================================================================== 01 UNDERSTANDING
    chapter(1, 3, 'UNDERSTANDING THE SWITCH', 'Why defenses switch.')
    t0, t1 = seg(3)
    clip('01-exchange', t0, t1, 'switch', [(t0, sw['call'] - 0.5), (W(3, 'exchange'), sw['switch']), (t1, sw['roll'] + 0.4)], same(CAM_TOP, t0, t1),
         std('switch', t0, t1) + [ring('X5', S(3), t1, WHITE, 1.0, True), ring('X1', S(3), t1, WHITE, 1.0, True)] + mism(W(3, 'exchange'), t1, WHITE))
    item('caption', S(3), W(3, 'exchange') - 0.4, text='TAKE THE SCREEN AWAY')
    item('caption', W(3, 'exchange') - 0.3, t1, text='THE TWO DEFENDERS EXCHANGE PLAYERS')
    t0, t1 = seg(4)
    clip('01-contained', t0, t1, 'switch', [(t0, sw['roll'] + 0.2), (t1, sw['p_reset'] + 0.3)], same(CAM_TOP, t0, t1, 0.95),
         std('switch', t0, t1) + mism(S(4), t1, WHITE),
         [pin('O1', 'CONTAINED', W(4, 'contained') - 0.2, t1, 'white'), {**pin('O5', 'COVERED', W(4, 'covered') - 0.2, t1, 'white'), 'z': 0.0, 'dy': 78}])
    item('caption', W(4, "screen's"), t1, text="THE SCREEN'S ADVANTAGE DISAPPEARS", tone='white')
    t0, t1 = seg(5)
    mv('switch', sw['mismatch'], sw['mismatch'] + 0.5, t0, t1, same(CAM_MAIN, t0, t1, 0.95), std('switch', t0, t1) + mism(S(5), t1), sid='01-price')
    item('caption', S(5), t1, text='EVERY SWITCH HAS A PRICE')
    t0, t1 = seg(6)
    mv('seal', se['roll'], se['p_wing'] + 0.3, t0, t1, same(CAM_LEFT, t0, t1),   # V2 (SYS-3)
       std('seal', t0, t1) + mism(S(6), W(6, 'small') - 0.2)
       + [ring('X1', W(6, 'small') - 0.2, t1, RED, 1.0, True)], sid='01-opps')
    item('point', W(6, 'Size') - 0.3, t1 + 0.1, heading='What a switch gives you', side='left', items=[
        {'text': 'Size and speed mismatches', 'at': r3(W(6, 'Size') - 0.05)}, {'text': 'A missed call', 'at': r3(W(6, 'missed') - 0.05)},
        {'text': 'A moment of separation', 'at': r3(W(6, 'moment') - 0.05)},
        {'text': 'Small defender on the wrong side', 'at': r3(W(6, 'small') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 02 MISMATCHES
    chapter(2, 7, 'RECOGNIZING MISMATCHES', 'Is it a real advantage?')
    t0, t1 = seg(7)
    mv('switch', sw['switch'] + 0.2, sw['mismatch'] + 0.3, t0, t1, same(CAM_MAIN, t0, t1), std('switch', t0, t1) + mism(W(7, 'two') - 0.2, t1), sid='02-two')
    item('caption', S(7), t1, text='ONE SWITCH · TWO MISMATCHES')
    t0, t1 = seg(8)
    mv('switch', sw['mismatch'] - 0.6, sw['p_reset'] + 0.6, t0, t1, same(CAM_R, t0, t1, 0.94),
       std('switch', t0, t1) + [cov('X1', 'O5', S(8), t1, RED), ring('O5', S(8), t1, GOLD, 1.0, True), ring('X1', S(8), t1, RED, 0.95)],
       [pin('O5', 'BIG', S(8), t1, 'gold'), {**pin('X1', 'SMALL', W(8, 'smaller') - 0.2, t1, 'red'), 'z': 0.0, 'dy': 78}], sid='02-inside')
    item('caption', S(8), t1, text='INSIDE: A SMALL DEFENDER ON THE SCREENER')
    t0, t1 = seg(9)
    mv('drive', 0.0, dr['drive'] + 0.2, t0, t1, same(CAM_TOP, t0, t1, 0.94),
       std('drive', t0, t1) + [cov('X5', 'O1', S(9), t1, RED), ring('O1', S(9), t1, GOLD, 1.0, True), ring('X5', S(9), t1, RED, 0.95)],
       [pin('O1', 'QUICK GUARD', S(9), t1, 'gold'), {**pin('X5', 'SLOW BIG', W(9, 'slower') - 0.2, t1, 'red'), 'z': 0.0, 'dy': 78}], sid='02-outside')
    item('caption', S(9), t1, text='OUTSIDE: A SLOW BIG ON THE BALL HANDLER')
    t0, t1 = seg(10)
    mv('drive', 0.0, 0.4, t0, t1, same(CAM_MAIN, t0, t1), std('drive', t0, t1) + [ring(p, W(10, 'spaced') - 0.3, t1, GOLD, 0.9) for p in ('O2', 'O3', 'O4', 'O5')],
       sid='02-real')
    item('caption', S(10), t1, text='A MISMATCH IS ONLY AN ADVANTAGE IF THE FLOOR IS SPACED')
    t0, t1 = seg(11)
    mv('iso', 0.0, iso_['rim'] + 0.3, t0, t1, same(CAM_R, t0, t1),
       std('iso', t0, t1) + [ring(p, S(11), W(11, 'help'), RED, 0.9) for p in ('O2', 'O3', 'O4', 'O5')]
       + [ring(p, W(11, 'help') - 0.2, t1, RED, 1.0, True) for p in ('X2', 'X3')], sid='02-iso')
    item('name', S(11), t1, text='THE OTHER FOUR WATCH', sub='→ help loaded, contested shot', kicker='ISOLATION', tone='red')
    t0, t1 = seg(12)
    mv('drive', 0.0, dr['layup_in'] + 0.3, t0, t1, same(CAM_R, t0, t1),
       std('drive', t0, t1) + [ring('X2', W(12, 'helper') - 0.2, t1, WHITE, 0.95), ring('O1', W(12, 'big') - 0.3, t1, GOLD, 1.0, True)], sid='02-space')
    item('name', S(12), t1, text='THE FLOOR IS SPACED', sub='→ the helper stays home, the big is alone in space', kicker='SPACING', tone='gold')

    # =========================================================================================== 03 SLIP
    chapter(3, 13, 'SLIPPING THE SCREEN', 'Beat the switch before it happens.')
    t0, t1 = seg(13)
    mv('slip', 0.0, sl['jump'], t0, t1, same(CAM_TOP, t0, t1), std('slip', t0, t1), sid='03-in')
    item('caption', S(13), t1, text='SOME DEFENSES SWITCH BEFORE THE SCREEN')
    t0, t1 = seg(14)
    clip('03-read', t0, t1, 'slip', [(t0, sl['jump'] - 0.1), (t1, sl['slip'] - 0.05)], [key(t0, push(CAM_TOP, 0.95)), key(t1, push(CAM_TOP, 0.9), 'linear')],
         markers(t0, t1) + [ring('X5', S(14), t1, RED, 1.0, True), ring('O5', S(14), t1, GOLD, 0.95)],
         [{**pin('X5', 'JUMPS OUT EARLY', W(14, 'jumps') - 0.2, t1, 'red'), 'z': 0.0, 'dy': 78}])
    item('badge', S(14) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(14), t1, text='THE SCREENER READS IT')
    t0, t1 = seg(15)
    clip('03-slip', t0, t1, 'slip', [(t0, sl['slip'] - 0.1), (t1, sl['p_slip_c'] + 0.1)], same(CAM_R, t0, t1, 0.94),
         markers(t0, t1) + passes('slip', 0, 99, t0, t1) + [proute('O5', sl['slip'], sl['gather'], sl['slip'] - 0.1, sl['p_slip_c'] + 0.1),
                                                            glow(1.1, 4.4, W(15, 'space') - 0.3, t1, 1.3)],
         [pin('O5', 'SLIPS', W(15, 'slips') - 0.2, t1, 'gold')])
    item('badge', S(15) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(15), W(15, 'slips') - 0.1, text='HE NEVER SETS IT')
    item('caption', W(15, 'slips'), t1, text='HE SLIPS INTO THE SPACE THE SWITCH LEFT')
    t0, t1 = seg(16)
    clip('03-timing', t0, t1, 'slip', [(t0, sl['jump'] + 0.3), (W(16, 'pass'), sl['p_slip'] - 0.05), (t1 - 0.2, sl['layup_in'] + 0.3)], same(CAM_R, t0, t1),
         std('slip', t0, t1) + [ring('X5', S(16), W(16, 'pass'), RED, 1.0, True), ring('O5', W(16, 'pass'), t1, GOLD, 1.0, True)])
    item('caption', S(16), W(16, 'pass') - 0.1, text='LEAVE AS THE DEFENDER COMMITS · NOT BEFORE')
    item('caption', W(16, 'pass'), t1, text='THE PASS GOES OVER THE TOP · EARLY')
    t0, t1 = seg(17)
    mv('slip', sl['p_slip'] - 0.2, sl['layup_in'] + 0.4, t0, t1, same(CAM_MAIN, t0, t1),
       std('slip', t0, t1) + [ring('X3', S(17), t1, RED, 1.0, True), sep('O3', 'X3', W(17, 'low') - 0.2, t1), ring('O3', S(17), t1, GOLD, 0.9)], sid='03-weak')
    item('caption', S(17), t1, text='THE WEAK SIDE STAYS WIDE · THE LOW MAN IS TOO FAR')
    t0, t1 = seg(18)
    mv('slip-bad', 0.5, slb['nothing'] + 0.2, t0, t1, same(CAM_R, t0, t1),
       std('slip-bad', t0, t1) + [ring('X5', S(18), t1, RED, 1.0, True)], sid='03-bad')
    item('verdict', S(18) - 0.2, t1, kind='mistake', label='NO SWITCH', hold=1.4)
    item('caption', S(18) + 0.2, t1, text='HE IS NOT SWITCHING · THE SLIP RUNS INTO HIM', tone='red')
    t0, t1 = seg(19)
    mv('slip-bad', slb['nothing'], DUR['slip-bad'], t0, t1, same(CAM_MAIN, t0, t1), std('slip-bad', t0, t1), sid='03-read2')
    item('caption', S(19), W(19, 'Read') - 0.1, text='NO SCREEN · NO ADVANTAGE', tone='white')
    item('caption', W(19, 'Read'), t1, text='READ THE SWITCH FIRST · THEN SLIP')

    # =========================================================================================== 04 GHOST
    chapter(4, 20, 'GHOST SCREENS', 'Run in. Pop out.')
    t0, t1 = seg(20)
    mv('ghost', 0.0, gh['pop'] + 0.6, t0, t1, same(CAM_TOP, t0, t1),
       markers(t0, t1) + [proute('O2', gh['runin'], gh['pop'] + 1.2, 0.0, gh['pop'] + 0.6), ring('O2', S(20), t1, GOLD, 1.0, True)],
       [pin('O2', 'GHOST', W(20, 'ghost') - 0.2, t1, 'gold')], sid='04-ghost')
    item('caption', S(20), t1, text='RUNS IN · POPS OUT BEFORE CONTACT')
    t0, t1 = seg(21)
    clip('04-hesitate', t0, t1, 'ghost', [(t0, gh['pop'] - 0.2), (t1, gh['pop'] + 0.6)], [key(t0, push(CAM_TOP, 0.95)), key(t1, push(CAM_TOP, 0.9), 'linear')],
         markers(t0, t1) + [ring('X1', S(21), t1, WHITE, 1.0, True), ring('X2', S(21), t1, WHITE, 1.0, True)])
    item('badge', S(21) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(21), t1, text='TWO DEFENDERS · ONE DECISION · A MOMENT OF HESITATION')
    reads = [(22, 'ghost', gh['pop'] + 0.4, gh['shot_in'] + 0.3, 'BOTH GO TO THE BALL', '→ the ghost is open for the shot', ['X2'], 'O2'),
             (23, 'ghost-stay', ghs['cheat'] - 0.2, ghs['shot_in'] + 0.3, 'THEY STAY HOME', '→ attack the space · help comes · kick out', ['X4'], 'O4'),
             (24, 'switch', sw['call'] - 0.3, sw['p_reset_c'] + 0.4, 'A CLEAN SWITCH', '→ nothing lost · flow into the next action', [], 'O4')]
    for n, (k, play, p0, p1, txt, sub, red, gold) in enumerate(reads):
        t0, t1 = seg(k)
        mv(play, p0, p1, t0, t1, same(CAM_TOP if play == 'switch' else CAM_MAIN, t0, t1), std(play, t0, t1)
           + [ring(p, S(k), t1, RED, 1.0, True) for p in red] + [ring(gold, S(k) + 0.5, t1, GOLD, 0.95)], sid=f'04-r{n + 1}')
        item('name', S(k), t1, text=txt, sub=sub, kicker=f'READ {n + 1}', tone='gold' if n < 2 else 'white')

    # =========================================================================================== 05 SEAL
    chapter(5, 25, 'SEALING AFTER A SWITCH', 'Small defender on the roller.')
    t0, t1 = seg(25)
    mv('seal', se['switch'], se['seal'] - 0.4, t0, t1, same(CAM_R, t0, t1), std('seal', t0, t1) + [cov('X1', 'O5', W(25, 'small') - 0.2, t1, RED)],
       [pin('O5', 'BIG', W(25, 'small') - 0.2, t1, 'gold'), {**pin('X1', 'SMALL', W(25, 'small') - 0.2, t1, 'red'), 'z': 0.0, 'dy': 78}], sid='05-roll')
    item('caption', S(25), t1, text='THE SWITCH IS MADE · A SMALL DEFENDER ON THE ROLLER')
    t0, t1 = seg(26)
    clip('05-seal', t0, t1, 'seal', [(t0, se['seal'] - 0.6), (t1, se['seal'] + 0.7)], [key(t0, CAM_BLKR), key(t1, push(CAM_BLKR, 0.96), 'linear')],
         markers(t0, t1) + [ring('O5', S(26), t1, GOLD, 1.0, True), ring('X1', S(26), t1, RED, 0.9)])
    item('badge', S(26) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('point', W(26, 'Seal') - 0.3, t1 + 0.1, heading='Seal him early', side='right', items=[   # V2 (C-031-3): panel right, block left of it (was over O3/O4)
       
        {'text': 'Wide base', 'at': r3(W(26, 'Wide') - 0.05)}, {'text': 'Low hips', 'at': r3(W(26, 'Low') - 0.05)},
        {'text': 'Legal arms', 'at': r3(W(26, 'legal') - 0.05)}, {'text': 'No pushing', 'at': r3(W(26, 'No') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(27)
    mv('seal', se['seal'] + 0.5, se['p_wing'] + 0.4, t0, t1, same(CAM_BLK, t0, t1, 0.95),
       markers(t0, t1) + [ring('O5', S(27), t1, GOLD, 1.0, True), glow(2.25, 2.4, W(27, 'rim') - 0.4, t1, 1.0)],
       [pin('O5', 'DEEP', W(27, 'deep') - 0.2, t1, 'gold')], sid='05-deep')
    item('caption', S(27), t1, text='SIT DEEP · ONE STEP FROM A LAYUP')
    t0, t1 = seg(28)
    clip('05-angle', t0, t1, 'seal', [(t0, se['lift'] - 0.2), (W(28, 'entry'), se['p_post'] - 0.1), (t1 - 0.2, se['p_post_c'] + 0.3)], same(CAM_R, t0, t1),
         std('seal', t0, t1) + [proute('O2', se['lift'], se['p_wing_c'], se['lift'] - 0.2, se['p_wing_c']), ring('O2', S(28), t1, GOLD, 0.95),
                                plane('O2', 'O5', W(28, 'entry') - 0.3, t1)])
    item('caption', S(28), W(28, 'entry') - 0.1, text='BETTER ANGLE · CORNER LIFTS TO THE WING')
    item('caption', W(28, 'entry'), t1, text='THE ENTRY COMES FROM THE SIDE')
    t0, t1 = seg(29)
    mv('front', 0.0, fr_['p_swing'] + 0.1, t0, t1, same(CAM_R, t0, t1),
       std('front', t0, t1) + [ring('X1', S(29), t1, RED, 1.0, True), ring('X3', W(29, 'low') - 0.2, t1, WHITE, 1.0, True)],
       [{**pin('X1', 'FRONTS', S(29), t1, 'red'), 'z': 0.0, 'dy': 78}, pin('X3', 'LOW MAN BEHIND', W(29, 'low') - 0.2, t1, 'white')], sid='05-front')
    item('caption', S(29), W(29, 'low') - 0.1, text='HE FRONTS · CHECK THE WEAK SIDE', tone='white')
    item('caption', W(29, 'low'), t1, text='LOW MAN BEHIND HIM · THE LOB IS GONE', tone='red')
    t0, t1 = seg(30)
    clip('05-hilo', t0, t1, 'front', [(t0, fr_['p_swing']), (W(30, 'High'), fr_['p_hilo'] - 0.1), (t1 - 0.2, fr_['layup_in'] + 0.4)], same(CAM_R, t0, t1),
         std('front', t0, t1) + [ring('X1', S(30), W(30, 'High'), RED, 1.0, True), ring('O5', W(30, 'High'), t1, GOLD, 1.0, True)],
         [{**pin('X1', 'WRONG SIDE', W(30, 'wrong') - 0.3, W(30, 'High') + 0.6, 'red'), 'z': 0.0, 'dy': 78}])
    item('caption', S(30), W(30, 'High') - 0.1, text="SWING THE BALL · HE'S ON THE WRONG SIDE")
    item('caption', W(30, 'High'), t1, text='HIGH TO LOW · FINISH')

    # =========================================================================================== 06 RE-SCREEN
    chapter(6, 31, 'RE-SCREENING', 'Make them talk again.')
    t0, t1 = seg(31)
    mv('rescreen', 0.0, rs['rescreen'] - 0.4, t0, t1, same(CAM_TOP, t0, t1), std('rescreen', t0, t1) + mism(S(31), t1, WHITE), sid='06-in')
    item('caption', S(31), t1, text='COMFORTABLE SWITCHING? SCREEN AGAIN')
    t0, t1 = seg(32)
    clip('06-rescreen', t0, t1, 'rescreen', [(t0, rs['rescreen'] - 0.5), (t1, rs['late'] + 0.3)], same(CAM_TOP, t0, t1, 0.93),
         std('rescreen', t0, t1) + [ring('X1', W(32, 'same') - 0.2, t1, WHITE, 1.0, True), ring('X5', W(32, 'same') - 0.2, t1, WHITE, 1.0, True)],
         [pin('O5', 'NEW ANGLE', S(32), W(32, 'same') + 0.4, 'gold')])
    item('badge', S(32) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(32), t1, text='A RE-SCREEN · THE SAME TWO DEFENDERS MUST TALK AGAIN')
    t0, t1 = seg(33)
    clip('06-tag', t0, t1, 'rescreen', [(t0, rs['late'] + 0.2), (W(33, 'corner'), rs['p_skip']), (t1 - 0.2, rs['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('rescreen', t0, t1) + [ring('X1', S(33), W(33, 'low'), RED, 1.0, True), ring('X3', W(33, 'low') - 0.2, t1, RED, 0.95),
                                    ring('O3', W(33, 'corner') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(33), W(33, 'corner') - 0.1, text='ONE IS LATE · THE LOW MAN TAGS THE ROLLER')
    item('caption', W(33, 'corner'), t1, text='THE CORNER IS FREE')
    t0, t1 = seg(34)
    clip('06-smm', t0, t1, 'screenmm', [(t0, 0.0), (W(34, 'shooter'), smm['bs'] - 0.6), (t1, smm['bs_hit'] + 0.3)], same(CAM_TOP, t0, t1),
         std('screenmm', t0, t1) + [cov('X5', 'O1', S(34), W(34, 'shooter'), RED), ring('O4', W(34, 'shooter') - 0.2, t1, GOLD, 1.0, True)],
         [{**pin('X5', 'SLOW BIG', S(34), W(34, 'shooter') - 0.2, 'red'), 'z': 0.0, 'dy': 78}, pin('O4', 'SHOOTER', W(34, 'shooter'), t1, 'gold')])
    item('caption', S(34), W(34, 'shooter') - 0.1, text='OR SCREEN THE MISMATCH ITSELF')
    item('caption', W(34, 'shooter'), t1, text='A SHOOTER SCREENS THE SLOW BIG')
    t0, t1 = seg(35)
    mv('screenmm', smm['switch'], smm['shot_in'] + 0.3, t0, t1, same(CAM_MAIN, t0, t1),
       std('screenmm', t0, t1) + [ring('X5', S(35), t1, RED, 1.0, True), ring('O4', S(35), t1, GOLD, 0.95)], sid='06-pop')
    item('caption', S(35), t1, text='THE BIG SWITCHES ONTO A SHOOTER · THE CLOSEOUT IS LATE')

    # =========================================================================================== 07 HELP
    chapter(7, 36, 'PUNISHING DEFENSIVE HELP', 'Make help costly.')
    t0, t1 = seg(36)
    mv('kick', 0.0, kk['p_post_c'] - 0.3, t0, t1, same(CAM_R, t0, t1), std('kick', t0, t1) + [cov('X1', 'O5', S(36), t1, RED)], sid='07-in')
    item('caption', S(36), t1, text='SMART DEFENSES SEND HELP TO A MISMATCH')
    t0, t1 = seg(37)
    clip('07-dig', t0, t1, 'kick', [(t0, kk['p_post_c'] - 0.4), (W(37, 'post', 1), kk['p_out'] - 0.1), (t1, kk['p_out_c'] + 0.2)], same(CAM_R, t0, t1, 0.94),
         std('kick', t0, t1) + [ring('X5', S(37), t1, RED, 1.0, True)], [pin('X5', 'DIGS', S(37), W(37, 'post', 1), 'red')])
    item('caption', S(37), W(37, 'post', 1) - 0.1, text='HELP DIGS ON THE POST', tone='white')
    item('caption', W(37, 'post', 1), t1, text='THE POST PASSES OUT · EARLY')
    t0, t1 = seg(38)
    clip('07-extra', t0, t1, 'kick', [(t0, kk['p_out'] - 0.2), (W(38, 'more'), kk['p_extra']), (t1 - 0.2, kk['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('kick', t0, t1) + [ring('O1', S(38), W(38, 'more'), GOLD, 0.95), ring('X5', W(38, 'closeout') - 0.2, W(38, 'more'), RED, 0.95),
                                ring('O3', W(38, 'more'), t1, GOLD, 1.0, True)])
    item('caption', S(38), W(38, 'more') - 0.1, text='THE SHOOTER RELOCATED · HARD CLOSEOUT')
    item('caption', W(38, 'more'), t1, text='ONE MORE PASS · OPEN CORNER THREE')
    t0, t1 = seg(39)
    clip('07-baseline', t0, t1, 'baseline', [(t0, bl['attack'] - 0.4), (W(39, 'baseline'), bl['cut']), (t1 - 0.2, bl['layup_in'] + 0.4)], same(CAM_R, t0, t1),
         std('baseline', t0, t1) + [ring('X3', W(39, 'low') - 0.2, t1, RED, 1.0, True),
                                    proute('O3', bl['cut'], bl['gather'], bl['cut'], bl['layup'])])
    item('caption', S(39), W(39, 'baseline') - 0.1, text='BIG ATTACKED · LOW MAN HELPS AT THE RIM', tone='white')
    item('caption', W(39, 'baseline'), t1, text='BASELINE CUT BEHIND HIM')
    t0, t1 = seg(40)
    mv('kick', 0.3, kk['shot_in'] + 0.2, t0, t1, same(CAM_PANEL, t0, t1, 0.96),   # V2 (SYS-3)
      
       std('kick', t0, t1) + [ring('O5', S(40), t1, GOLD, 1.0, True)] + [ring(p, W(40, 'four') - 0.2, t1, GOLD, 0.9) for p in ('O1', 'O2', 'O3', 'O4')], sid='07-five')
    item('point', W(40, 'All') - 0.3, t1 + 0.1, heading='All five exploit the mismatch', items=[
        {'text': 'The one with the ball', 'at': r3(W(40, 'one') - 0.05)}, {'text': 'The four who make help costly', 'at': r3(W(40, 'four') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 08 COUNTERS
    chapter(8, 41, 'DEFENSIVE COUNTERS', 'The defense adjusts.')
    t0, t1 = seg(41)
    mv('scram', 0.0, sc['scram'] - 0.2, t0, t1, same(CAM_R, t0, t1), std('scram', t0, t1) + [cov('X1', 'O5', S(41), t1, RED)], sid='08-in')
    item('caption', S(41), t1, text='DEFENSES HAVE COUNTERS', tone='white')
    t0, t1 = seg(42)
    clip('08-scram', t0, t1, 'scram', [(t0, sc['scram'] - 0.3), (t1, sc['scram'] + 1.0)], same(CAM_R, t0, t1, 0.95),
         markers(t0, t1) + [ring('X4', W(42, 'helper') - 0.2, t1, RED, 1.0, True), ring('X1', W(42, 'small') - 0.2, t1, RED, 1.0, True),
                            proute('X4', sc['scram'], sc['scram'] + 1.0, sc['scram'] - 0.3, sc['scram'] + 1.0, RED, True),
                            proute('X1', sc['scram'] + 0.3, sc['scram'] + 1.6, sc['scram'] - 0.3, sc['scram'] + 1.0, RED, True)])
    item('badge', S(42) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('name', S(42), t1, text='THE SCRAM SWITCH', sub='a helper fronts the post · the small defender runs out', kicker='COUNTER 1', tone='white')
    t0, t1 = seg(43)
    clip('08-beat', t0, t1, 'scram', [(t0, sc['scram'] + 0.1), (W(43, 'pass'), sc['p_beat'] - 0.05), (t1 - 0.2, sc['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('scram', t0, t1) + [ring('O4', W(43, 'pass') - 0.2, t1, GOLD, 1.0, True), ring('X1', S(43), t1, RED, 0.9)])
    item('caption', S(43), t1, text='BEAT IT WITH SPEED · PASS TO HIS MAN BEFORE HE GETS THERE')
    t0, t1 = seg(44)
    ta = r3(W(44, 'Answer') - 0.15)
    mv('slip', sl['jump'] - 0.4, sl['slip'] + 0.3, t0, ta, same(CAM_TOP, t0, ta), std('slip', t0, ta) + [ring('X5', S(44), ta, RED, 1.0, True)], sid='08-pre')
    item('name', S(44), ta, text='PRE-SWITCH · EARLY HELP', sub='the mismatch is removed early', kicker='COUNTER 2', tone='white')
    mv('baseline', bl['help'] - 0.5, bl['layup_in'] + 0.3, ta, t1, same(CAM_R, ta, t1), std('baseline', ta, t1) + [ring('O3', ta, t1, GOLD, 1.0, True)], sid='08-answer')
    item('caption', ta + 0.15, t1, text='ANSWER: SLIPS · CUTTERS BEHIND THE HELP')
    t0, t1 = seg(45)
    mv('double', db['p_post'] - 0.3, db['shot_in'] + 0.3, t0, t1, same(CAM_R, t0, t1),
       std('double', t0, t1) + [ring('X2', S(45), W(45, 'Pass'), RED, 1.0, True), ring('O2', W(45, 'Pass'), t1, GOLD, 1.0, True)], sid='08-double')
    item('name', S(45), W(45, 'Pass') - 0.1, text='THE POST DOUBLE TEAM', sub='the trap comes on the catch', kicker='COUNTER 3', tone='white')
    item('caption', W(45, 'Pass'), t1, text='PASS OUT ON THE CATCH · BEFORE THE TRAP CLOSES')

    # =========================================================================================== 09 COMMON MISTAKES
    chapter(9, 46, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(46, 'iso', 'kick', 'ISOLATING EVERY MISMATCH: THE DEFENSE LOADS UP', 'DRAW HELP · THEN MOVE THE BALL', ['X2', 'X3'], ['O3']),
            (48, 'stand', 'baseline', 'STOPPING THE MOVEMENT: THE ENTRY IS STOLEN', 'KEEP MOVING: EVERY HELPER LEAVES SOMEBODY', ['X3', 'X4'], ['O3']),
            (50, 'slip-bad', 'slip', 'SLIPPING WITHOUT READING: NO SWITCH', 'SLIP WHEN THE SWITCH COMES EARLY', ['X5'], ['O5']),
            (52, 'entry-bad', 'seal', "POOR ANGLE: STRAIGHT INTO THE DEFENDER'S HANDS", 'LIFT TO THE WING · ENTER FROM THE SIDE', ['X1'], ['O2']),
            (54, 'scram-late', 'scram', 'TOO MANY DRIBBLES: THE SCRAM ERASES IT', 'ATTACK THE MOMENT THE SWITCH HAPPENS', ['O1'], ['O4']),
            (56, 'force', 'double', 'FORCING A CONTESTED SHOT INTO THE DOUBLE', 'KICK IT OUT FOR THE OPEN SHOT', ['O5'], ['O2'])]
    starts = {'iso': 0.0, 'stand': 0.0, 'slip-bad': 0.6, 'entry-bad': eb['seal'] - 1.0, 'scram-late': 0.0, 'force': fo['p_post'] - 0.3}
    goods = {46: kk['p_post'] + 0.2, 48: bl['attack'] - 0.3, 50: sl['jump'] - 0.2, 52: se['lift'] + 0.9, 54: sc['scram'] - 0.4, 56: db['p_post'] + 0.1}
    for n, (k, bad, good, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk_, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk_)
            DG = DUR[play]
            p0 = starts[play] if kind == 'mistake' else goods[k]
            ov = std(play, t0, t1) + [ring(p, S(kk_), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            p_end = DG if kind == 'mistake' else min(DG, p0 + (t1 - t0) + 0.6)
            camm = CAM_MAIN if play in ('kick', 'baseline', 'stand', 'iso') else CAM_R
            clip(f'09-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.15, p_end)], same(camm, t0, t1), ov)
            va = max(t0 + 0.1, S(kk_) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk_), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk_), va + 0.35), t1, text=tgood)

    # =========================================================================================== 10 GAME SITUATIONS
    chapter(10, 58, 'COMPLETE GAME SITUATIONS', 'Three possessions. Then the replays.')
    t0, t1 = seg(58)
    mv('g1', 0.0, 0.0001, t0, t1, same(CAM_GAMEM, t0, t1, 0.99), markers(t0, t1), sid='10-in')
    item('caption', S(58), t1, text='THREE POSSESSIONS · GAME SPEED')
    GAMES = [(59, 'g1', 'EARLY SWITCH → SLIP', 0.2, g1['layup_in'] + 0.2, CAM_GAMEM,
              lambda fr, to: [ring('X5', fr, to, RED, 1.0, True), proute('O5', g1['slip'], g1['gather'], g1['slip'] - 0.1, g1['layup'])],
              lambda fr, to: [{**pin('X5', 'EARLY SWITCH', None, None, 'red'), 'pfrom': g1['jump'], 'pto': g1['slip'] + 0.3, 'z': 0.0, 'dy': 78},
                              {**pin('O5', 'SLIP', None, None, 'gold'), 'pfrom': g1['slip'], 'pto': g1['layup']}],
              'EARLY SWITCH · THE SCREENER SLIPS'),
             (60, 'g2', 'LEGAL SEAL → DEEP CATCH', g2['seal'] - 0.3, g2['p_post_c'] + 0.6, CAM_GAMEM,
              lambda fr, to: [ring('O5', fr, to, GOLD, 1.0, True), ring('X1', fr, to, RED, 0.9),
                              proute('O2', g2['lift'], g2['p_wing_c'], g2['seal'] - 0.4, g2['p_wing_c'])],
              lambda fr, to: [{**pin('O5', 'LEGAL SEAL', None, None, 'gold'), 'pfrom': g2['seal'], 'pto': g2['p_wing']},
                              {**pin('O2', 'BETTER ANGLE', None, None, 'gold'), 'pfrom': g2['p_wing'], 'pto': g2['p_post_c']}],
              'SEAL · LIFT FOR THE ANGLE · ENTRY FROM THE SIDE'),
             (61, 'g3', 'HELP → KICK → SWING', g3['p_post'] - 0.3, g3['p_extra_c'] + 0.4, CAM_GAMEM,
              lambda fr, to: [ring('X5', fr, to, RED, 0.95), ring('O3', fr, to, GOLD, 1.0, True)],
              lambda fr, to: [{**pin('X5', 'DIGS', None, None, 'red'), 'pfrom': g3['dig'], 'pto': g3['p_out']},
                              {**pin('O3', 'OPEN', None, None, 'gold'), 'pfrom': g3['p_extra'], 'pto': g3['shot']}],
              'HELP ON THE MISMATCH · KICK OUT · SWING · OPEN SHOOTER')]
    for n, (k, play, label, r0, r1, camg, ovf, scf, cap) in enumerate(GAMES):
        t0, t1 = seg(k)
        DG = DUR[play]
        tg = r3(t0 + DG + 0.4)           # game speed, then a short hold on the finish
        clip(f'10-g{n + 1}', t0, tg, play, [(t0, 0.0), (t0 + DG, DG)], same(camg, t0, tg, 0.97), std(play, t0, tg))
        item('name', S(k), min(tg, Ee(k) + 0.6), text=label, sub='game speed', kicker=f'POSSESSION {n + 1}', tone='gold')
        item('badge', t0 + 0.1, tg, text='GAME SPEED', tone='white')
        clip(f'10-g{n + 1}r', tg, t1, play, [(tg, r0), (t1 - 0.4, r1)], [key(tg, push(camg, 0.9)), key(t1, push(camg, 0.84), 'linear')],
             std(play, tg, t1) + ovf(tg + 0.2, t1), scf(tg, t1))
        item('badge', tg + 0.1, t1, text='REPLAY · SLOW MOTION', tone='white')
        item('caption', tg + 0.4, min(t1 - 0.5, tg + 6.7), text=cap)   # V2 (SYS-3): ends before the finish (g1: the layup rises under the top strip)

    # summary + outro
    t0 = seg(62)[0]
    cut['outro'] = r3(S(63) - 0.35)
    t1 = cut['outro']
    clip('10-sum', t0, t1, 'g3', [(t0, DUR['g3']), (t1, DUR['g3'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='ATTACKING THE SWITCH', items=[
        {'text': 'RECOGNIZE THE SWITCH', 'at': r3(W(62, 'Recognize') - 0.1)}, {'text': "USE THE MISMATCH · DON'T JUST ISOLATE", 'at': r3(W(62, 'Use') - 0.1)},
        {'text': 'SLIP · GHOST · SEAL · RE-SCREEN', 'at': r3(W(62, 'Slip') - 0.1)},
        {'text': 'HELP COMES: MOVE THE BALL', 'at': r3(W(62, 'When') - 0.1)}, {'text': 'FIVE PLAYERS ATTACK THE SWITCH', 'at': r3(W(62, 'Five') - 0.1)}])
    clip('10-end', t1, END, 'g3', [(t1, DUR['g3']), (END, DUR['g3'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch10'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN, SWITCHING'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short
    # one keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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

    ep = {'id': 'e2al-031-attacking-switching-defense', 'title': 'E2A LEARN 031 - Attacking a Switching Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Introduction', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'R': CAM_R, 'TOP': CAM_TOP, 'BLK': CAM_BLK, 'SUM': CAM_SUM}}
    # V3 (25 Dec, gev2 remake): the wide gev2 cameras put the corner/wing players under the top-left name card; the card
    # goes to the right column (opt-in LearnLayer place 'right', over the crowd/sideline) on every name card.
    for x in learn:
        if x.get('type') == 'name':
            x['place'] = 'right'
    return {'episode': ep, 'learn': learn}, meta

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al031.fit.words.json'))
    ap.add_argument('--voice', default='e2al031/voice.wav')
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
