#!/usr/bin/env python3
"""E2A LEARN 047 - The Dribble Handoff (E2AL-047). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030/034 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al034.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/dho.py on stagger / offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-047/_gen-e2al047.py --voice e2al047/voice.wav --out /tmp/e2al47/props.json [--meta M.json]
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
PL = {k.replace('e2al47-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the dribble handoff', 'Positioning and timing', 'Ball transfer mechanics', 'Reading the trailing defender',
            'When the defender goes under', 'Attacking switches', 'The fake handoff', 'The backdoor counter', 'Combinations', 'Common mistakes',
            'Four game possessions', 'Key principles']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 12.0)       # the ball screen and the trap live high (y 9-11): keep them clear of the captions
CAM_MAIN = cam(COURT, safe=(0.03, 0.03, 0.10, 0.17))
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.10, 0.17))
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.10, 0.17))            # name card / panel on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.12))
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

    FIRST = [0, 3, 8, 16, 22, 27, 31, 36, 40, 44, 50, 64, 72]
    NCH = 11                                   # numbered content chapters (intro and key principles carry no card)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    LEFT = (-6.9, 1.6, 0.6, 10.6)                                                         # the handoff side + the lane
    CAM_DHO = cam(LEFT, pitch=40, safe=(0.05, 0.05, 0.12, 0.20))
    CAM_DHOP = cam(LEFT, pitch=40, safe=(0.05, 0.36, 0.12, 0.20))                         # + right panel
    CAM_DHOL = cam(LEFT, pitch=40, safe=(0.40, 0.04, 0.12, 0.20))                         # + left name card
    CAM_CLOSE = cam((-4.7, -0.9, 6.6, 10.1), pitch=46, safe=(0.10, 0.10, 0.14, 0.22))       # the exchange itself
    CAM_GAME = {**CAM_MAIN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    CAM_GAMEM = {**CAM_MAIN, 'yaw': 16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}   # games: handoff on the right
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub, at=None):
        cut['ch%d' % n] = at if at is not None else seg(k)[0]
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def screens(play):
        out = []
        for s in PL[play].get('screens', []) or []:
            if 'player' in s or 'screener' in s:
                pass
        for s in PL[play]['learnMeta'].get('screens', []):
            out.append(scr(s['screener'], pfrom=s['t_set'] - 0.1, pto=s['t_off'] + 0.2,
                           **({'tone': 'red'} if not s.get('legal', True) else {})))
        return out

    def pz(play, t0, t1):
        out = []
        for e in PL[play]['ball']:
            if e['type'] == 'pass' and e.get('style') != 'handoff':
                bad = e.get('intercept') or e['to'].startswith('X')
                out.append(dash(e['from'], e['to'], e['t0'], e['t1'], t0, t1, RED if bad else WHITE))
        return out

    def hoind(play, color=GOLD):
        """the handoff indicator: a pulsing ring on the receiver + pin HANDOFF through the exchange (play times)"""
        out = []
        for h in PL[play]['learnMeta']['dho']['handoffs']:
            out.append({**ring(h['receiver'], None, None, color, 1.0, True), 'pfrom': h['t0'] - 0.45, 'pto': h['t1'] + 0.45})
        return out

    def hopin(play, text='HANDOFF', tone='gold'):
        return [{**pin(h['receiver'], text, None, None, tone), 'pfrom': h['t0'] - 0.4, 'pto': h['t1'] + 0.5} for h in PL[play]['learnMeta']['dho']['handoffs']]

    def std(play, t0, t1):
        return markers(t0, t1) + pz(play, t0, t1) + hoind(play)

    def sh(sid, k, play, p0, p1, c, ov=(), sc=(), anchors=None, t0=None, t1=None, base=True, pins=True):
        a, b = seg(k)
        t0 = a if t0 is None else t0
        t1 = b if t1 is None else t1
        an = anchors or [(t0, p0), (t1 - 0.15, p1)]
        sc = list(sc) + (screens(play) if base else []) + (hopin(play) if pins else [])
        return clip(sid, t0, t1, play, an, c if isinstance(c, list) else same(c, t0, t1), (std(play, t0, t1) if base else markers(t0, t1)) + list(ov), sc)

    m = M
    b_, el, pu, ro, ki = m['base'], m['early'], m['pullup'], m['roll'], m['kick']
    un, rs, sl, se, sd, sc2 = m['under'], m['rescreen'], m['slip'], m['seal'], m['sdrive'], m['second']
    fk, bd, pn, iv, db = m['fake'], m['backdoor'], m['pin'], m['iverson'], m['double']
    LANE = (0.0, 3.4)

    # =========================================================================================== INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE DRIBBLE', 'HANDOFF'],
         sub='Hand it on the move. The body becomes the screen.', code='E2AL-047')
    cut['intro'] = 0.0
    t0, t1 = 0.0, B(2)
    clip('00-base', t0, t1, 'base', [(0.0, 0.0), (S(0) - 0.4, 0.0001), (W(0, 'hands'), b_['ho'] - 0.5), (W(0, 'screen'), b_['dhoscreen_hit'] + 0.1),
                                     (t1 - 0.2, b_['layup_in'] + 0.3)],
         [key(0, {**CAM_DHO, 'yaw': -22, 'pitch': 48}), key(S(0) - 0.4, {**CAM_DHO, 'yaw': -22, 'pitch': 48}), key(t1, push(CAM_DHO, 0.97), 'linear')],
         markers(S(0) - 0.5, t1) + pz('base', S(0), t1) + hoind('base'), screens('base') + hopin('base'))
    item('caption', S(0), W(0, 'That') - 0.1, text='HAND IT ON THE MOVE · THE BODY BECOMES A SCREEN', tone='white')
    item('caption', W(0, 'That'), Ee(0) + 0.3, text='THE DRIBBLE HANDOFF')
    item('caption', S(1), t1, text='EVERYWHERE IN MODERN EUROPEAN BASKETBALL', tone='white')
    t0, t1 = seg(2)
    sh('00-g1', 2, 'g1', 1.0, m['g1']['layup_in'], same(CAM_GAMEM, t0, t1), [])
    item('point', W(2, 'How') - 0.2, t1 + 0.1, heading='The dribble handoff', items=[
        {'text': 'How to run it', 'at': r3(W(2, 'How') - 0.05)}, {'text': 'How to read it', 'at': r3(W(2, 'read') - 0.1), 'tone': 'white'},
        {'text': 'How to stay legal', 'at': r3(W(2, 'and') + 0.1)}])

    # =========================================================================================== 01 UNDERSTANDING
    chapter(1, 3, 'UNDERSTANDING THE HANDOFF', 'One action. Two defenders.')
    t0, t1 = seg(3)
    sh('01-giver', 3, 'base', 0.2, b_['ho_c'] + 0.1, CAM_DHO, [proute('O5', b_['bring'], b_['ho'] - 0.35, b_['bring'], b_['ho']), ring('O5', S(3), t1, GOLD, 1.0)],
       [pin('O5', 'GIVER', S(3), t1, 'gold')], pins=False)
    item('caption', S(3), t1, text='DRIBBLE · PLANT · HAND IT OVER')
    t0, t1 = seg(4)
    sh('01-recv', 4, 'base', b_['ho'] - 0.9, b_['ho_c'] + 0.7, [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95), 'linear')],
       [proute('O2', b_['up'], b_['ho_c'] + 0.5, b_['ho'] - 0.9, b_['ho_c'] + 0.7)], [pin('O2', 'RECEIVER', S(4), t1, 'gold')], pins=False)
    item('badge', S(4) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(4), t1, text='TAKE IT ON THE MOVE · SHOULDER TO SHOULDER')
    t0, t1 = seg(5)
    sh('01-screen', 5, 'base', b_['ho'] - 0.5, b_['roll'] + 0.6, [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.96), 'linear')],
       [ring('X2', S(5), t1, RED, 1.0, True), proute('X2', b_['ho'], b_['dhoscreen_hit'], b_['ho'], b_['dhoscreen_hit'] + 0.5, RED, True)],
       [pin('O5', 'LEGAL SCREEN', W(5, 'legal') - 0.2, t1, 'gold')], pins=False)
    item('badge', S(5) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(5), W(5, 'His') - 0.1, text='THE GIVER STAYS STILL', tone='white')
    item('caption', W(5, 'His'), t1, text="HIS BODY = A LEGAL SCREEN ON THE RECEIVER'S DEFENDER")
    t0, t1 = seg(6)
    sh('01-two', 6, 'base', b_['dhoscreen_hit'] - 0.3, b_['roll'] + 0.9, CAM_DHO,
       [band(['X2', 'X5'], S(6), t1, RED, 0.22), ring('X2', S(6), t1, RED, 1.0), ring('X5', S(6), t1, RED, 1.0)])
    item('caption', S(6), t1, text='LIKE A PICK AND ROLL · TWO DEFENDERS, ONE ACTION')
    t0, t1 = seg(7)
    gw = W(7, 'Watch')
    clip('01-speed', t0, t1, 'base', [(t0, b_['ho'] - 0.6), (gw - 0.3, b_['ho'] + 0.4), (gw, 0.0), (t1 - 0.2, b_['layup_in'] + 0.3)],
         [key(t0, CAM_CLOSE), key(gw - 0.3, push(CAM_CLOSE, 0.95), 'linear'), key(gw, CAM_DHO), key(t1, push(CAM_DHO, 0.97), 'linear')],
         std('base', t0, t1), screens('base') + hopin('base'))
    item('caption', S(7), gw - 0.1, text='THE BALL CHANGES HANDS · GUARD THE EXCHANGE TOO')
    item('badge', gw, t1, text='GAME SPEED', tone='white')

    # =========================================================================================== 02 POSITIONING + TIMING
    chapter(2, 8, 'POSITIONING AND TIMING', 'Timing decides everything.')
    t0, t1 = seg(8)
    sh('02-timing', 8, 'base', 0.0, b_['ho'] + 0.3, CAM_DHO, [ring('O2', S(8), t1, GOLD, 1.0), ring('O5', S(8), t1, GOLD, 1.0)])
    item('caption', S(8), t1, text='TIMING DECIDES EVERYTHING')
    t0, t1 = seg(9)
    sh('02-setup', 9, 'base', 0.05, b_['ho'] + 0.1, CAM_DHO, [proute('O2', 0.05, b_['ho'], 0.05, b_['ho'] + 0.1), ring('X2', S(9), t1, RED, 0.95)],
       anchors=[(t0, 0.05), (W(9, 'plants') + 0.2, b_['up']), (t1 - 0.15, b_['ho'] + 0.1)])
    item('caption', S(9), W(9, 'and') - 0.1, text='SET UP YOUR DEFENDER · PLANT', tone='white')
    item('caption', W(9, 'and'), t1, text='COME OFF WITH A CHANGE OF SPEED')
    t0, t1 = seg(10)
    fz = W(10, 'plants')
    sh('02-arrive', 10, 'base', b_['up'], b_['ho'], [key(t0, CAM_DHO), key(t1, push(CAM_CLOSE, 0.98))], [ring('O5', fz - 0.3, t1, GOLD, 1.0, True)],
       anchors=[(t0, b_['up']), (fz, b_['ho'] - 0.02), (t1 - 0.15, b_['ho'])])
    item('badge', fz, t1, text='FREEZE FRAME', tone='white')
    item('caption', S(10), t1, text='HE ARRIVES JUST AS THE GIVER PLANTS')
    t0, t1 = seg(11)
    sh('02-close', 11, 'base', b_['ho'] - 0.5, b_['ho_c'] + 0.2, same(CAM_CLOSE, t0, t1, 0.95), [sep('O2', 'O5', S(11), t1)])
    item('badge', S(11) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(11), t1, text='CLOSE ENOUGH TO TAKE IT · NEVER ON TOP')
    t0, t1 = seg(12)
    sh('02-protect', 12, 'base', b_['ho'] - 0.9, b_['ho_c'], same(CAM_CLOSE, t0, t1, 0.95), [ring('X5', S(12), t1, RED, 0.95), ring('O5', S(12), t1, GOLD, 1.0)])
    item('badge', S(12) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(12), t1, text='BALL PROTECTED BY THE BODY · AWAY FROM THE DEFENSE')
    t0, t1 = seg(13)
    sh('02-arc', 13, 'base', b_['ho'] - 0.6, b_['ho_c'] + 0.8, CAM_DHO, [glow(-3.0, 8.45, S(13), t1, 1.3), ftext('JUST OUTSIDE THE ARC', -3.1, 10.05, S(13), t1, 0.5)])
    item('caption', S(13), t1, text='HANDOFF JUST OUTSIDE THE ARC · SHOOT OR DRIVE')
    t0, t1 = seg(14)
    sh('02-weak', 14, 'base', b_['ho'] + 0.3, b_['layup_in'], CAM_MAIN,
       [ring(p, S(14), t1, GOLD, 1.0) for p in ('O1', 'O3', 'O4')] + [space(*LANE, W(14, 'lane') - 0.3, t1, 1.3)])
    item('caption', S(14), t1, text='WEAK SIDE WIDE · CORNERS FILLED · LANE EMPTY')
    t0, t1 = seg(15)
    sh('02-early', 15, 'early', 0.3, el['ho'] + 1.4, CAM_DHO, [ring('O2', S(15), t1, RED, 1.0, True), ring('X2', S(15), t1, RED, 1.0, True)], pins=False)
    item('verdict', S(15) - 0.3, t1, kind='mistake', label='THE WRONG WAY', hold=1.4)
    item('caption', S(15) + 0.1, t1, text='ARRIVES EARLY AND WAITS · HIS DEFENDER IS THERE · NO ADVANTAGE', tone='red')

    # =========================================================================================== 03 BALL TRANSFER
    chapter(3, 16, 'BALL TRANSFER MECHANICS', 'Hand to hand. Feet planted.')
    t0, t1 = seg(16)
    sh('03-slow', 16, 'base', b_['ho'] - 1.4, b_['ho'] - 0.5, same(CAM_CLOSE, t0, t1, 0.94), [ring('O5', S(16), t1, GOLD, 1.0)], pins=False)
    item('badge', S(16) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(16), t1, text='THE TRANSFER · SLOWLY')
    t0, t1 = seg(17)
    sh('03-pick', 17, 'base', b_['ho'] - 0.6, b_['ho'] - 0.2, same(push(CAM_CLOSE, 0.94), t0, t1, 0.95), [ring('O5', S(17), t1, GOLD, 1.0)], pins=False)
    item('badge', S(17) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(17), t1, text='DRIBBLE STOPPED · BALL IN BOTH HANDS')
    t0, t1 = seg(18)
    sh('03-offer', 18, 'base', b_['ho'] - 0.25, b_['ho'] + 0.06, same(push(CAM_CLOSE, 0.9), t0, t1, 0.95), [ring('O2', S(18), t1, GOLD, 1.0, True)], pins=False)
    item('badge', S(18) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(18), t1, text="OFFERED AT HIP HEIGHT · ON THE RECEIVER'S SIDE")
    t0, t1 = seg(19)
    hh = W(19, 'Hand')
    sh('03-hand', 19, 'base', b_['ho'] + 0.04, b_['ho_c'] + 0.25, same(push(CAM_CLOSE, 0.9), t0, t1, 0.94), [],
       [pin('O2', 'HAND TO HAND', hh - 0.2, t1, 'gold')], anchors=[(t0, b_['ho'] + 0.04), (hh, b_['ho'] + 0.11), (t1 - 0.15, b_['ho_c'] + 0.25)], pins=False)
    item('badge', hh, t1, text='FREEZE FRAME', tone='white')
    item('caption', S(19), hh - 0.1, text='BOTH HANDS ON IT · THEN LET GO', tone='white')
    item('caption', hh, t1, text='HAND TO HAND · NEVER THROWN')
    t0, t1 = seg(20)
    sh('03-base', 20, 'base', b_['ho_c'], b_['dhoscreen_hit'] + 0.5, same(CAM_CLOSE, t0, t1, 0.95), [ring('O5', S(20), t1, GOLD, 1.05, True)], pins=False)
    item('caption', S(20), t1, text='FEET PLANTED · WIDE, STABLE BASE · IN THE PATH')
    t0, t1 = seg(21)
    mm = m['mmoving']
    sh('03-moving', 21, 'mmoving', mm['ho'] - 0.4, DUR['mmoving'], same(CAM_CLOSE, t0, t1, 0.96), [ring('O5', S(21), t1, RED, 1.0, True)],
       [{**pin('O5', 'OFFENSIVE FOUL', None, None, 'red'), 'pfrom': mm['foul'], 'pto': DUR['mmoving']}], pins=False)
    item('verdict', S(21) - 0.3, t1, kind='mistake', label='ILLEGAL', hold=1.4)
    item('caption', S(21) + 0.1, t1, text='STEPPING INTO THE DEFENDER = MOVING SCREEN · OFFENSIVE FOUL', tone='red')

    # =========================================================================================== 04 TRAIL
    chapter(4, 22, 'THE TRAILING DEFENDER', 'Read one: over the top.')
    t0, t1 = seg(22)
    sh('04-trail', 22, 'base', b_['ho'] - 0.7, b_['dhoscreen_hit'] + 0.5, CAM_DHO,
       [ring('X2', S(22), t1, RED, 1.0, True), proute('X2', b_['ho'] - 0.7, b_['dhoscreen_hit'] + 0.4, b_['ho'] - 0.7, b_['dhoscreen_hit'] + 0.5, RED, True)])
    item('caption', S(22), t1, text='READ 1 · THE DEFENDER TRAILS OVER THE TOP')
    t0, t1 = seg(23)
    sh('04-downhill', 23, 'base', b_['dhoscreen_hit'] - 0.2, b_['layup_in'] + 0.2, CAM_DHO,
       [proute('O2', b_['ho_c'], b_['gather'], b_['dhoscreen_hit'] - 0.2, b_['layup'])])
    item('caption', S(23), t1, text='HE IS BEHIND THE PLAY · TURN THE CORNER · DOWNHILL')
    t0, t1 = seg(24)
    sh('04-pullup', 24, 'pullup', pu['ho'] - 0.2, pu['shot_in'] + 0.2, CAM_DHOL, [ring('X5', S(24), t1, RED, 1.0, True)])
    item('name', S(24) - 0.1, t1, text='PULL-UP', sub='the big drops deep to protect the rim', kicker='READ', tone='gold')
    t0, t1 = seg(25)
    sh('04-roll', 25, 'roll', ro['ho'] - 0.2, ro['layup_in'], CAM_DHOL, [ring('X5', S(25), W(25, 'giver') + 0.5, RED, 1.0, True),
                                                                        proute('O5', ro['roll'], ro['p_roll_c'], ro['roll'], ro['layup'])])
    item('name', S(25) - 0.1, t1, text='THE GIVER ROLLS', sub='the big steps up to stop the ball', kicker='READ', tone='gold')
    t0, t1 = seg(26)
    sh('04-kick', 26, 'kick', ki['ho_c'] + 0.3, ki['shot_in'], CAM_LEFT, [ring('X3', S(26), t1, RED, 1.0, True), ring('O3', W(26, 'kick') - 0.2, t1, GOLD, 1.0)])
    item('name', S(26) - 0.1, t1, text='KICK-OUT', sub='a weak-side helper comes: find the open shooter', kicker='READ', tone='gold')

    # =========================================================================================== 05 UNDER
    chapter(5, 27, 'THE DEFENDER GOES UNDER', 'Read two: space behind the handoff.')
    t0, t1 = seg(27)
    sh('05-under', 27, 'under', un['ho'] - 0.8, un['ho_c'] + 0.4, CAM_DHO,
       [ring('X2', S(27), t1, RED, 1.0, True), proute('X2', un['ho'] - 0.8, un['ho_c'] + 0.4, un['ho'] - 0.8, un['ho_c'] + 0.4, RED, True)])
    item('caption', S(27), t1, text='READ 2 · THE DEFENDER GOES UNDER THE SCREEN')
    t0, t1 = seg(28)
    sh('05-shoot', 28, 'under', un['ho_c'], un['shot_in'] + 0.2, CAM_DHO, [space(-2.35, 9.2, S(28), W(28, 'shooter') + 0.6, 0.95)])
    item('caption', S(28), t1, text='SPACE BEHIND THE HANDOFF · RISE UP RIGHT AWAY')
    t0, t1 = seg(29)
    sh('05-rescreen', 29, 'rescreen', rs['rescreen'] - 0.4, rs['shot_in'], CAM_DHO, [ring('O5', S(29), W(29, 'receiver') + 0.4, GOLD, 1.0, True)])
    item('caption', S(29), t1, text='THE GIVER SCREENS AGAIN · ATTACK THE OTHER WAY')
    t0, t1 = seg(30)
    sh('05-base', 30, 'under', un['ho'] - 0.3, un['shot_in'] + 0.3, CAM_DHOL, [ring('O2', S(30), t1, GOLD, 1.0)])
    item('name', S(30) - 0.1, t1, text='READ THE SPACE', sub='and know who your shooter is', kicker='UNDER', tone='gold')

    # =========================================================================================== 06 SWITCHES
    chapter(6, 31, 'ATTACKING SWITCHES', 'Read three: the defense switches.')
    t0, t1 = seg(31)
    sh('06-switch', 31, 'sdrive', sd['ho'] - 0.7, sd['switch'] + 0.9, CAM_DHO, [ring('X2', S(31), t1, RED, 1.0, True), ring('X5', S(31), t1, RED, 1.0, True),
                                                                             cov('X5', 'O2', W(31, 'switches') - 0.1, t1, RED), cov('X2', 'O5', W(31, 'switches') - 0.1, t1, RED)])
    item('caption', S(31), t1, text='READ 3 · THE DEFENSE SWITCHES')
    SW = [(32, 'slip', sl['ho'] - 0.3, sl['layup_in'], 'SLIP', 'to the rim before the switch is set', 'O5'),
          (33, 'seal', se['switch'] + 0.3, se['layup_in'], 'SEAL', 'a small defender on the big: seal him, feed the post', 'O5'),
          (34, 'sdrive', sd['switch'] + 0.2, sd['layup_in'], 'ATTACK', 'a big defender on the guard: go before he is set', 'O2'),
          (35, 'second', sc2['second'] - 0.5, sc2['shot_in'], 'SECOND SCREEN', 'force another decision', 'O5')]
    for k, play, p0, p1, txt, sub, rp in SW:
        t0, t1 = seg(k)
        sh(f'06-{play}', k, play, p0, p1, CAM_DHOL, [ring(rp, S(k), t1, GOLD, 1.0, True)])
        item('name', S(k) - 0.1, t1, text=txt, sub=sub, kicker='VS SWITCH', tone='gold')

    # =========================================================================================== 07 FAKE
    chapter(7, 36, 'THE FAKE HANDOFF', 'Read the defenders, not the receiver.')
    t0, t1 = seg(36)
    sh('07-anticip', 36, 'fake', 0.0, fk['lean'] + 0.4, CAM_DHO, [ring('X2', S(36), t1, RED, 1.0, True)])
    item('caption', S(36), t1, text='GOOD DEFENSES ANTICIPATE THE HANDOFF')
    t0, t1 = seg(37)
    sh('07-jump', 37, 'fake', fk['lean'] - 0.4, fk['fake'] + 0.05, same(CAM_CLOSE, t0, t1, 0.96),
       [ring('X2', S(37), t1, RED, 1.0, True), ring('X5', W(37, 'big') - 0.2, t1, RED, 1.0, True), band(['X2', 'X5'], W(37, 'big'), t1, RED, 0.2)])
    item('badge', S(37) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(37), W(37, 'big') - 0.1, text='THE DEFENDER JUMPS THE EXCHANGE', tone='white')
    item('caption', W(37, 'big'), t1, text='THE BIG LEANS → THE GIVER KEEPS IT')
    t0, t1 = seg(38)
    sh('07-keep', 38, 'fake', fk['fake'] - 0.35, fk['layup_in'], [key(t0, CAM_CLOSE), key(t1, CAM_DHO)],
       [proute('O5', fk['keep'], fk['gather'], fk['keep'], fk['layup'])], [{**pin('O5', 'FAKE', None, None, 'gold'), 'pfrom': fk['fake'] - 0.3, 'pto': fk['keep'] + 0.6}],
       anchors=[(t0, fk['fake'] - 0.35), (W(38, 'pulls') + 0.4, fk['fake'] + 0.25), (t1 - 0.15, fk['layup_in'])])
    item('caption', S(38), t1, text='SHOW IT · PULL IT BACK · ATTACK THE RIM')
    t0, t1 = seg(39)
    sh('07-timing', 39, 'g3', 0.6, m['g3']['layup_in'] + 0.2, same(CAM_GAMEM, t0, t1), [ring('X2', S(39), t1, RED, 1.0), ring('X5', S(39), t1, RED, 1.0)])
    item('caption', S(39), W(39, 'Read') - 0.1, text='ONLY WITH REAL TIMING', tone='white')
    item('caption', W(39, 'Read'), t1, text='READ THE DEFENDERS, NOT THE RECEIVER')

    # =========================================================================================== 08 BACKDOOR
    chapter(8, 40, 'THE BACKDOOR COUNTER', 'Beat the denial behind.')
    t0, t1 = seg(40)
    sh('08-deny', 40, 'backdoor', 0.0, bd['plant'], CAM_DHO, [ring('X2', S(40), t1, RED, 1.0, True)], [pin('X2', 'DENIAL', S(40) + 0.3, t1, 'red')])
    item('caption', S(40), t1, text='THE DEFENDER DENIES THE HANDOFF ROUTE')
    t0, t1 = seg(41)
    sh('08-cut', 41, 'backdoor', bd['plant'] - 0.5, bd['p_bd'] + 0.2, CAM_DHO, [proute('O2', bd['plant'], bd['p_bd_c'], bd['plant'] - 0.3, bd['p_bd'] + 0.2)],
       anchors=[(t0, bd['plant'] - 0.5), (W(41, 'cuts'), bd['plant'] + 0.05), (t1 - 0.15, bd['p_bd'] + 0.2)])
    item('caption', S(41), t1, text='PLANT · CUT BACKDOOR TO THE BASKET')
    t0, t1 = seg(42)
    sh('08-pass', 42, 'backdoor', bd['p_bd'] - 0.4, bd['p_bd_c'] + 0.2, same(CAM_DHO, t0, t1, 0.94), [ring('O5', S(42), t1, GOLD, 1.0)])
    item('badge', S(42) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(42), t1, text='BOUNCE PASS AS THE CUTTER PASSES HIS DEFENDER')
    t0, t1 = seg(43)
    sh('08-finish', 43, 'backdoor', bd['p_bd_c'] - 0.2, bd['layup_in'] + 0.3, CAM_DHO, [space(-1.3, 2.6, S(43), t1, 1.3)])
    item('caption', S(43), t1, text='KEEP THE LANE EMPTY · ROOM TO FINISH')

    # =========================================================================================== 09 COMBINATIONS
    chapter(9, 44, 'COMBINATIONS', 'The handoff connects to everything.')
    t0, t1 = seg(44)
    sh('09-intro', 44, 'double', db['ho'] - 0.3, db['ho2'] + 0.3, CAM_MAIN, [])
    item('caption', S(44), t1, text='THE HANDOFF CONNECTS TO EVERYTHING')
    CB = [(45, 'pin', 0.3, pn['layup_in'], 'PIN-DOWN', 'into the handoff: off one screen, straight into a second', 'O2'),
          (46, 'iverson', 0.4, iv['shot_in'], 'IVERSON CUT', 'across the top, into the handoff', 'O2'),
          (47, 'double', db['ho'] + 0.6, db['layup_in'], 'DOUBLE HANDOFF', 'one handoff into a second, on the other side', 'O1'),
          (48, 'roll', ro['ho'] - 0.3, ro['layup_in'], 'PICK AND ROLL', 'the same timing flows into a pick and roll or a stagger', 'O5')]
    for k, play, p0, p1, txt, sub, rp in CB:
        t0, t1 = seg(k)
        sh(f'09-{play}', k, play, p0, p1, CAM_DHOL if play != 'double' else CAM_LEFT, [ring(rp, S(k), t1, GOLD, 1.0, True)])
        item('name', S(k) - 0.1, t1, text=txt, sub=sub, kicker='COMBINATION', tone='gold')
    t0, t1 = seg(49)
    sh('09-bigger', 49, 'double', db['ho2'] - 0.9, db['layup_in'] + 0.2, CAM_MAIN, [ring('O1', S(49), t1, GOLD, 1.0, True)])
    item('caption', S(49), t1, text='EACH ACTION CREATES A SMALL ADVANTAGE · THE NEXT MAKES IT BIGGER')

    # =========================================================================================== 10 MISTAKES
    chapter(10, 50, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(50, 'mball', 'POOR BALL PROTECTION: THE BALL IS EXPOSED, THE DEFENDER TAKES IT', 'base', 'BALL TIGHT TO THE BODY · AWAY FROM THE DEFENSE', ['X5'], ['O5'],
             (m['mball']['ho' if 'ho' in m['mball'] else 'steal'] - 1.0, DUR['mball']), (b_['ho'] - 0.9, b_['ho_c'] + 0.6), CAM_CLOSE),
            (52, 'mangle', 'THE WRONG ANGLE: HE RUNS FLAT, HIS DEFENDER NEVER MEETS THE SCREEN', 'base', 'COME OFF SHOULDER TO SHOULDER', ['O2'], ['O2'],
             (0.6, DUR['mangle']), (b_['up'], b_['dhoscreen_hit'] + 0.6), CAM_DHO),
            (54, 'mmoving', 'A MOVING SCREEN: OFFENSIVE FOUL', 'base', 'PLANT · STAY STILL', ['O5'], ['O5'],
             (m['mmoving']['ho'] - 0.6, DUR['mmoving']), (b_['ho'] - 0.3, b_['dhoscreen_hit'] + 0.6), CAM_CLOSE),
            (56, 'early', 'PREDICTABLE TIMING: SAME SPEED · THE DEFENSE BEATS HIM TO THE SPOT', 'base', 'SET IT UP · CHANGE SPEED', ['X2'], ['O2'],
             (0.3, el['ho'] + 1.3), (0.05, b_['ho_c'] + 0.6), CAM_DHO),
            (58, 'mspacing', 'NO WEAK-SIDE SPACING: ONE HELPER GUARDS TWO', 'base', 'CORNERS FILLED · LANE EMPTY', ['X4'], ['O3', 'O4'],
             (m['mspacing']['ho'], DUR['mspacing']), (b_['ho'] + 0.3, b_['layup_in']), CAM_MAIN),
            (60, 'mforce', 'FORCING THE HANDOFF AGAINST A DENIAL: TURNOVER', 'backdoor', 'GO BACKDOOR', ['X2'], ['O2'],
             (0.5, DUR['mforce']), (bd['plant'] - 0.6, bd['layup_in']), CAM_DHO),
            (62, 'mpredet', 'PREDETERMINED: HE DRIVES INTO THE HELP · THE ROLLER IS OPEN', 'roll', 'READ THE BIG · THEN DECIDE', ['X5'], ['O5'],
             (m['mpredet']['ho'] - 0.3, DUR['mpredet']), (ro['ho'] - 0.3, ro['layup_in']), CAM_DHO)]
    for n, (k, bad, tbad, good, tgood, rb, rg, pb, pg, c) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            p0, p1 = pb if kind == 'mistake' else pg
            ov = [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            sc = []
            if kind == 'mistake' and bad in ('mball', 'mforce'):
                sc = [{**pin(rb[0], 'TURNOVER', None, None, 'red'), 'pfrom': M[bad]['steal_c'], 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'mmoving':
                sc = [{**pin('O5', 'OFFENSIVE FOUL', None, None, 'red'), 'pfrom': M[bad]['foul'], 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'mpredet':
                ov.append(ring('O5', S(kk) + 0.6, t1, GOLD, 1.0, True))
                sc = [{**pin('O5', 'OPEN', None, None, 'gold'), 'pfrom': M[bad]['error'] - 0.3, 'pto': DUR[bad]}]
            if kind == 'mistake' and bad == 'mspacing':
                ov.append(glow(-1.0, 4.6, S(kk), t1, 1.5, RED))
            if kind == 'correct' and k == 58:
                ov.append(space(*LANE, S(kk), t1, 1.3))
            sh(f'10-{n + 1}{"a" if kind == "mistake" else "b"}', kk, play, p0, p1, c if kind == 'mistake' or c is not CAM_CLOSE else CAM_CLOSE, ov, sc,
               pins=(kind == 'correct'))
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 11 GAMES
    chapter(11, 64, 'FOUR GAME POSSESSIONS', 'Five on five, game speed.')
    GAMES = [(64, 65, 'g1', 'ho', W(65, 'trails'), 'layup_in', 'ho', 'TRAIL → TURN THE CORNER → LAYUP', ['X2']),
             (66, 67, 'g2', 'switch', W(67, 'guard'), 'layup_in', 'switch', 'SWITCH → SEAL → POST FEED → SCORE', ['X2']),
             (68, 69, 'g3', 'fake', W(69, 'jumps'), 'layup_in', 'lean', 'DEFENDER JUMPS IT → FAKE → ATTACK THE LANE', ['X2', 'X5']),
             (70, 71, 'g4', 'p_bd', W(71, 'bounce'), 'layup_in', 'plant', 'DENIAL → PLANT → BACKDOOR → BOUNCE PASS', ['X2'])]
    END_GAMES = r3(S(72) - 1.7)
    for n, (ka, kb, play, amark, aword, emark, rmark, title, rr) in enumerate(GAMES):
        mg = M[play]
        t0 = seg(ka)[0]
        t1 = seg(kb)[1] if n < 3 else END_GAMES
        pstart = max(0.0, mg[amark] - (aword - t0))
        g_end = r3(aword + (mg[emark] + 0.4 - mg[amark]))
        clip(f'11-g{n + 1}', t0, g_end, play, [(t0, pstart), (aword, mg[amark]), (g_end, mg[emark] + 0.4)],
             [key(t0, CAM_GAMEM), key(g_end, push(CAM_GAMEM, 0.96), 'linear')], std(play, t0, g_end), screens(play))
        item('badge', S(ka) - 0.1, g_end, text='GAME SPEED', tone='white')
        item('caption', S(kb), g_end, text=title)
        r0 = g_end
        rp1 = mg[emark] + 0.3
        rp0 = max(mg[rmark] - 0.6, rp1 - 0.9 * (t1 - 0.15 - r0))
        clip(f'11-g{n + 1}-replay', r0, t1, play, [(r0, rp0), (t1 - 0.15, rp1)],
             [key(r0, push(CAM_GAMEM, 0.9)), key(t1, push(CAM_GAMEM, 0.84), 'linear')],
             std(play, r0, t1) + [ring(x, r0, t1, RED, 1.0, True) for x in rr], screens(play) + hopin(play), maxv=0.9)
        item('badge', r0 + 0.05, t1, text='TACTICAL REPLAY', tone='gold')
        item('caption', r0 + 0.05, t1, text=title)

    # =========================================================================================== KEY PRINCIPLES + OUTRO
    cut['ch12'] = END_GAMES
    t0 = END_GAMES
    cut['outro'] = r3(S(73) - 0.35)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'base', [(t0, b_['ho_c'] + 0.1), (t1, b_['ho_c'] + 0.1001)], same(CAM_DHOL, t0, t1, 0.96), markers(t0, t1) + hoind('base'))
    item('summary', S(72) - 0.6, t1 + 0.4, heading='THE DRIBBLE HANDOFF', items=[
        {'text': 'ARRIVE ON TIME', 'at': r3(W(72, 'Arrive') - 0.1)}, {'text': 'HAND TO HAND', 'at': r3(W(72, 'Hand') - 0.1)},
        {'text': 'STAY PLANTED: A LEGAL SCREEN', 'at': r3(W(72, 'Stay') - 0.1)}, {'text': 'READ THE DEFENDER, THEN DECIDE', 'at': r3(W(72, 'Read') - 0.1)},
        {'text': 'A DECISION, NOT A PLAY', 'at': r3(W(72, 'decision') - 0.5)}])
    clip('12-end', t1, END, 'base', [(t1, b_['ho_c'] + 0.1), (END, b_['ho_c'] + 0.1001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    bounds = chs + [cut['ch12']]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n]) + 1.0, bounds[n] - 0.1, n=n, title=CHAPTERS[n])
    item('legend2', S(0) + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]] + [r3(cut['ch12'])], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one keeps its
    # 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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

    ep = {'id': 'e2al-047-dribble-handoff', 'title': 'E2A LEARN 047 - The Dribble Handoff', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': {f'e2al47-{k}' if False else k: v for k, v in PL.items()}}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)] + \
               [{'n': 12, 'title': CHAPTERS[12], 'start': r3(cut['ch12'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'DHO': CAM_DHO, 'CLOSE': CAM_CLOSE, 'GAME': CAM_GAMEM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al047.fit.words.json'))
    ap.add_argument('--voice', default='e2al047/voice.wav')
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
