#!/usr/bin/env python3
"""E2A LEARN 056 - Defending the Dribble Handoff (E2AL-056). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030/034 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al056.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/dho.py + learn/lib/dhodef.py on stagger / offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-056/_gen-e2al056.py --voice e2al056/voice.wav --out /tmp/e2al56/props.json [--meta M.json]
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
PL = {k.replace('e2al56-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'The defensive problem', 'Early recognition', 'Chasing over the handoff', 'Going under', 'Switching the handoff',
            'Show or hedge', 'Denying the handoff', 'Defending the fake handoff', 'Consecutive actions', 'Choosing the coverage', 'Common mistakes',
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

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0, calls=True):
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
        if calls:   # defensive communication: every call of the play = a talk pin on that defender (shown while the clip plays it)
            for cl in PL[play]['learnMeta'].get('dho', {}).get('calls', []):
                tc = cl['t']
                if rm[0][1] - 0.25 <= tc <= rm[-1][1] - 0.15:
                    a_, b_ = max(t0, p2g(tc)), min(t1, p2g(max(cl['to'], tc + 1.0)))
                    if b_ - a_ > 0.5:
                        low = {} if cl['player'] in ('X5', 'X4', 'X3') else {'z': 0.0, 'dy': 78}
                        sc.append({**pin(cl['player'], cl['text'], None, None, 'white', 26), 'from': loc(a_), 'to': loc(b_), **low})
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

    def mv(play, p0, p1, t0, t1, cams, ov=(), scr_=(), sid=None, hold0=0.0, calls=True):
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams, list(ov), list(scr_), calls=calls)


    FIRST = [0, 2, 7, 12, 17, 22, 27, 32, 37, 42, 47, 54, 68, 73]
    NCH = 12                                   # numbered content chapters (intro and key principles carry no card)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    LEFT = (-6.9, 1.6, 0.6, 10.6)                                                         # the handoff side + the lane
    CAM_DHO = cam(LEFT, pitch=40, safe=(0.05, 0.05, 0.12, 0.20))
    CAM_DHOL = cam(LEFT, pitch=40, safe=(0.40, 0.04, 0.12, 0.20))                         # + left name card
    CAM_TOP = cam((-6.9, 3.2, 0.6, 11.2), pitch=58, safe=(0.05, 0.05, 0.12, 0.20))        # higher: the five defenders
    CAM_CLOSE = cam((-4.7, -0.6, 6.4, 10.9), pitch=46, safe=(0.10, 0.10, 0.14, 0.22))     # the exchange itself
    CAM_GAMEM = {**CAM_MAIN, 'yaw': 16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}   # games: handoff on the right
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub, at=None):
        cut['ch%d' % n] = at if at is not None else seg(k)[0]
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def screens(play):
        out = []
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
        """ball-transfer indicator: a pulsing ring on the receiver through the exchange (play times)"""
        return [{**ring(h['receiver'], None, None, color, 1.0, True), 'pfrom': h['t0'] - 0.45, 'pto': h['t1'] + 0.45}
                for h in PL[play]['learnMeta']['dho']['handoffs']]

    def hopin(play, text='BALL TRANSFER', tone='gold'):
        return [{**pin(h['receiver'], text, None, None, tone), 'pfrom': h['t0'] - 0.4, 'pto': h['t1'] + 0.5} for h in PL[play]['learnMeta']['dho']['handoffs']]

    def std(play, t0, t1):
        return markers(t0, t1) + pz(play, t0, t1) + hoind(play)

    def sh(sid, k, play, p0, p1, c, ov=(), sc=(), anchors=None, t0=None, t1=None, base=True, pins=True, calls=True):
        a, b = seg(k)
        t0 = a if t0 is None else t0
        t1 = b if t1 is None else t1
        an = anchors or [(t0, p0), (t1 - 0.15, p1)]
        sc = list(sc) + (screens(play) if base else []) + (hopin(play) if pins else [])
        return clip(sid, t0, t1, play, an, c if isinstance(c, list) else same(c, t0, t1), (std(play, t0, t1) if base else markers(t0, t1)) + list(ov), sc,
                    calls=calls)

    m = M
    pr, ov_, un, us, sw, sp = m['problem'], m['over'], m['under'], m['ushoot'], m['switch'], m['spost']
    hd, dn, fb, fg, cr, cb, cd = m['hedge'], m['deny'], m['fakebad'], m['fakegood'], m['crescreen'], m['cbackdoor'], m['cdouble']
    LANE = (0.0, 3.4)
    SLOW = lambda k, t1: item('badge', S(k) - 0.1, t1, text='SLOW MOTION', tone='white')

    # =========================================================================================== INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['DEFENDING THE', 'DRIBBLE HANDOFF'],
         sub='Recognize it. Talk. Choose a coverage.', code='E2AL-056')
    cut['intro'] = 0.0
    t0, t1 = 0.0, B(2)
    clip('00-problem', t0, t1, 'problem', [(0.0, 0.0), (S(0) - 0.4, 0.0001), (W(0, 'hands'), pr['ho'] - 0.5), (W(0, 'screen'), pr['dhoscreen_hit'] + 0.1),
                                           (W(1, 'dribble'), pr['roll'] + 0.6), (t1 - 0.2, pr['layup_in'] + 0.3)],
         [key(0, {**CAM_DHO, 'yaw': -22, 'pitch': 48}), key(S(0) - 0.4, {**CAM_DHO, 'yaw': -22, 'pitch': 48}), key(t1, push(CAM_DHO, 0.97), 'linear')],
         markers(S(0) - 0.5, t1) + pz('problem', S(0), t1) + hoind('problem') + [ring('X2', W(0, 'Two'), Ee(0) + 0.3, RED, 1.0, True),
                                                                                  ring('X5', W(0, 'Two'), Ee(0) + 0.3, RED, 1.0, True)],
         screens('problem') + hopin('problem'))
    item('caption', S(0), W(0, 'Two') - 0.1, text='THE BALL CHANGES HANDS · THE GIVER BECOMES A SCREEN', tone='white')
    item('caption', W(0, 'Two'), Ee(0) + 0.3, text='TWO THREATS IN ONE SECOND', tone='red')
    item('point', W(1, 'recognize') - 0.2, t1 + 0.1, heading="From the defense's side", items=[
        {'text': 'Recognize', 'at': r3(W(1, 'recognize') - 0.05)}, {'text': 'Talk', 'at': r3(W(1, 'talk') - 0.05), 'tone': 'white'},
        {'text': 'Choose', 'at': r3(W(1, 'choose') - 0.05)}])

    # =========================================================================================== 01 THE DEFENSIVE PROBLEM
    chapter(1, 2, 'UNDERSTANDING THE DEFENSIVE PROBLEM', 'One action. Two defenders. Three helpers.')
    t0, t1 = seg(2)
    sh('01-speed', 2, 'problem', 0.0, pr['layup_in'] + 0.3, same(CAM_DHO, t0, t1), [], calls=False)
    item('badge', S(2) - 0.1, t1, text='GAME SPEED', tone='white')
    item('caption', S(2), t1, text='THE DEFENSE DID NOTHING WRONG · AND STILL GAVE UP A LAYUP', tone='white')
    t0, t1 = seg(3)
    sh('01-x2', 3, 'problem', pr['ho'] - 0.9, pr['dhoscreen_hit'] + 0.5, same(CAM_CLOSE, t0, t1, 0.95),
       [ring('X2', S(3), t1, RED, 1.0, True), proute('X2', pr['ho'] - 0.9, pr['dhoscreen_hit'] + 0.4, pr['ho'] - 0.9, pr['dhoscreen_hit'] + 0.5, RED, True)],
       [pin('X2', "RECEIVER'S DEFENDER", S(3), t1, 'red')], calls=False)
    SLOW(3, t1)
    item('caption', S(3), t1, text="JOB 1 · GET PAST THE GIVER'S BODY")
    t0, t1 = seg(4)
    sh('01-x5', 4, 'problem', pr['ho_c'], pr['roll'] + 1.4, same(CAM_DHO, t0, t1, 0.95),
       [ring('X5', S(4), t1, RED, 1.0, True), ring('O2', S(4), t1, GOLD, 1.0), ring('O5', W(4, 'roll') - 0.3, t1, GOLD, 1.0, True)],
       [pin('X5', "GIVER'S DEFENDER", S(4), t1, 'red')], calls=False)
    item('caption', S(4), t1, text='JOB 2 · STOP THE BALL · WITHOUT GIVING UP THE ROLL')
    t0, t1 = seg(5)
    sh('01-three', 5, 'problem', pr['ho_c'] + 0.3, pr['layup'], same(CAM_TOP, t0, t1, 0.97),
       [ring(p, S(5), t1, WHITE, 1.0) for p in ('X1', 'X3', 'X4')] + [space(*LANE, S(5), t1, 1.3)] +
       [cov(x, o, W(5, 'connected') - 0.3, t1) for x, o in (('X1', 'O1'), ('X3', 'O3'), ('X4', 'O4'))], calls=False)
    item('caption', S(5), t1, text='THE OTHER THREE · PROTECT THE LANE · STAY CONNECTED')
    t0, t1 = seg(6)
    fw = W(6, 'ball')
    sh('01-faster', 6, 'problem', pr['ho'] - 0.8, pr['dhoscreen_hit'] + 0.3, same(CAM_CLOSE, t0, t1, 0.94), [band(['X2', 'X5'], S(6), t1, RED, 0.22)],
       anchors=[(t0, pr['ho'] - 0.8), (fw, pr['ho'] + 0.02), (W(6, 'screen'), pr['ho_c'] + 0.05), (t1 - 0.15, pr['dhoscreen_hit'] + 0.3)], calls=False)
    item('badge', fw, W(6, 'screen'), text='FREEZE FRAME', tone='white')
    item('caption', S(6), fw - 0.1, text='LIKE A PICK AND ROLL · BUT FASTER', tone='white')
    item('caption', fw, t1, text='THE BALL CHANGES HANDS · THE SCREEN IS ALREADY THERE')

    # =========================================================================================== 02 EARLY RECOGNITION
    chapter(2, 7, 'EARLY RECOGNITION', 'Talk before the exchange.')
    t0, t1 = seg(7)
    sh('02-big', 7, 'over', 0.0, ov_['bring'] + 1.1, same(CAM_DHO, t0, t1), [ring('O5', S(7), t1, GOLD, 1.0, True),
                                                                             proute('O5', ov_['bring'], ov_['ho'] - 0.35, 0.0, ov_['ho'])],
       [pin('O5', 'DRIBBLING AT A WING', S(7) + 0.3, t1, 'gold')], pins=False, calls=False)
    item('caption', S(7), t1, text='A BIG DRIBBLING AT A WING · NOT AT THE RIM = HANDOFF COMING')
    t0, t1 = seg(8)
    sh('02-sell', 8, 'over', 0.05, ov_['ho'] - 0.1, same(CAM_DHO, t0, t1), [proute('O2', 0.05, ov_['ho'], 0.05, ov_['ho']), ring('O2', S(8), t1, GOLD, 1.0)],
       anchors=[(t0, 0.05), (W(8, 'plants') + 0.2, ov_['up']), (t1 - 0.15, ov_['ho'] - 0.1)], pins=False, calls=False)
    item('caption', S(8), t1, text='SELLS DOWN · PLANTS · COMES UP TOWARD THE BALL')
    t0, t1 = seg(9)
    hw = W(9, 'handoff')
    sh('02-call', 9, 'over', 0.45, ov_['ho'] - 0.55, same(CAM_DHO, t0, t1, 0.95), [ring('X2', S(9), t1, GOLD, 1.0, True)],
       [{**pin('X2', 'HANDOFF!', hw - 0.25, t1, 'gold', 30), 'z': 0.0, 'dy': 78}],
       anchors=[(t0, 0.45), (hw, 0.7), (t1 - 0.15, ov_['ho'] - 0.55)], pins=False, calls=False)
    item('caption', S(9), hw - 0.1, text='TALK BEFORE THE EXCHANGE', tone='white')
    item('caption', hw, t1, text="THE RECEIVER'S DEFENDER CALLS IT")
    t0, t1 = seg(10)
    sh('02-cov', 10, 'over', ov_['ho'] - 0.6, ov_['ho'] - 0.2, same(CAM_CLOSE, t0, t1, 0.95), [ring('X5', S(10), t1, GOLD, 1.0, True)],
       [pin('X5', 'OVER · UNDER · SWITCH · SHOW', W(10, 'over') - 0.2, t1, 'gold', 26)], pins=False, calls=False)
    SLOW(10, t1)
    item('caption', S(10), t1, text="THE GIVER'S DEFENDER CALLS THE COVERAGE")
    t0, t1 = seg(11)
    sh('02-all', 11, 'over', ov_['ho'] - 0.3, ov_['ho_c'] + 0.4, same(CAM_TOP, t0, t1, 0.96), [ring(x, S(11), t1, GOLD, 0.95) for x in DEF])
    item('caption', S(11), t1, text='ALL FIVE HEAR IT · BEFORE THE BALL CHANGES HANDS')

    # =========================================================================================== 03 CHASE OVER
    chapter(3, 12, 'CHASING OVER THE HANDOFF', 'Coverage one: over the top.')
    t0, t1 = seg(12)
    sh('03-over', 12, 'over', ov_['ho'] - 0.9, ov_['front'] + 0.6, same(CAM_DHOL, t0, t1), [ring('X2', S(12), t1, GOLD, 1.0, True)])
    item('name', S(12) - 0.1, t1, text='CHASE OVER', sub='stay attached over the top', kicker='COVERAGE 1', tone='gold')
    t0, t1 = seg(13)
    sh('03-squeeze', 13, 'over', ov_['ho'] - 0.5, ov_['dhoscreen_hit'] + 0.3, same(CAM_CLOSE, t0, t1, 0.94),
       [ring('X2', S(13), t1, GOLD, 1.0, True), proute('X2', ov_['ho'] - 0.5, ov_['dhoscreen_hit'] + 0.3, ov_['ho'] - 0.5, ov_['dhoscreen_hit'] + 0.3, GOLD)],
       anchors=[(t0, ov_['ho'] - 0.5), (W(13, 'squeezes'), ov_['ho'] + 0.1), (t1 - 0.15, ov_['dhoscreen_hit'] + 0.3)], calls=False)
    SLOW(13, t1)
    item('caption', S(13), t1, text='STAY HIGH · SQUEEZE BETWEEN THE GIVER AND THE RECEIVER')
    t0, t1 = seg(14)
    hz = W(14, 'attached')
    sh('03-attach', 14, 'over', ov_['ho_c'], ov_['dhoscreen_hit'] + 0.25, same(push(CAM_CLOSE, 0.92), t0, t1, 0.95), [sep('X2', 'O2', S(14), t1)],
       anchors=[(t0, ov_['ho_c']), (hz, ov_['dhoscreen_hit'] + 0.05), (t1 - 0.15, ov_['dhoscreen_hit'] + 0.25)], calls=False)
    item('badge', hz, t1, text='FREEZE FRAME', tone='white')
    item('caption', S(14), t1, text='SHRINK THE BODY · STAY ATTACHED · NO HOLDING')
    t0, t1 = seg(15)
    sh('03-stepup', 15, 'over', ov_['stepup'] - 0.3, ov_['recover'] + 0.9, same(CAM_DHO, t0, t1, 0.95),
       [ring('X5', S(15), t1, GOLD, 1.0, True), proute('X5', ov_['stepup'], ov_['recover'] + 0.8, ov_['stepup'] - 0.3, ov_['recover'] + 0.9)],
       [pin('X5', 'STEP UP', S(15) + 0.2, W(15, 'back') - 0.1, 'gold'), pin('X5', 'BACK TO THE GIVER', W(15, 'back'), t1, 'gold')], calls=False)
    item('caption', S(15), t1, text='THE BIG STEPS UP INTO THE DRIVING LANE · THEN BACK TO THE GIVER')
    t0, t1 = seg(16)
    sh('03-front', 16, 'over', ov_['ho_c'] + 0.2, ov_['p_back_c'] + 0.3, same(CAM_DHO, t0, t1), [ring('X2', W(16, 'chaser') - 0.2, t1, GOLD, 1.0, True)],
       [{**pin('X2', 'BACK IN FRONT', None, None, 'gold'), 'pfrom': ov_['front'], 'pto': ov_['p_back_c'] + 0.3}])
    item('caption', S(16), t1, text='ONE SECOND OF CONTAINMENT · THE CHASER IS BACK IN FRONT')

    # =========================================================================================== 04 UNDER
    chapter(4, 17, 'GOING UNDER', 'Coverage two: the conservative route.')
    t0, t1 = seg(17)
    sh('04-under', 17, 'under', un['ho'] - 0.9, un['meet'] + 0.6, same(CAM_DHOL, t0, t1), [ring('X2', S(17), t1, GOLD, 1.0, True)])
    item('name', S(17) - 0.1, t1, text='GO UNDER', sub='below the giver, meet him on the other side', kicker='COVERAGE 2', tone='gold')
    t0, t1 = seg(18)
    sh('04-route', 18, 'under', un['ho'] - 0.6, un['meet'] + 0.3, same(CAM_CLOSE, t0, t1, 0.95),
       [ring('X2', S(18), t1, GOLD, 1.0, True), proute('X2', un['ho'] - 0.6, un['meet'] + 0.2, un['ho'] - 0.6, un['meet'] + 0.3, GOLD, True)], calls=False)
    SLOW(18, t1)
    item('caption', S(18), t1, text='BELOW THE GIVER · MEET THE RECEIVER ON THE OTHER SIDE')
    t0, t1 = seg(19)
    sh('04-open', 19, 'under', un['open'] - 0.3, un['ho'] + 0.5, same(push(CAM_CLOSE, 0.94), t0, t1, 0.95), [ring('X5', S(19), t1, GOLD, 1.0, True)],
       [pin('X5', 'OPENS THE PATH', S(19) + 0.2, t1, 'gold')], pins=False, calls=False)
    SLOW(19, t1)
    item('caption', S(19), t1, text="THE GIVER'S DEFENDER OPENS A PATH")
    t0, t1 = seg(20)
    sh('04-safe', 20, 'under', un['meet'] - 0.2, DUR['under'] - 0.2, same(CAM_DHO, t0, t1), [ring('X2', S(20), t1, GOLD, 1.0), space(*LANE, S(20), t1, 1.2)],
       [pin('O2', 'WEAK SHOOTER', W(20, 'Fine') - 0.2, t1, 'white')], calls=False)
    item('caption', S(20), W(20, 'Fine') - 0.1, text='IT TAKES AWAY THE DRIVE', tone='white')
    item('caption', W(20, 'Fine'), t1, text='FINE AGAINST A WEAK SHOOTER')
    t0, t1 = seg(21)
    sh('04-shoot', 21, 'ushoot', us['ho'] - 0.3, us['shot_in'] + 0.3, same(CAM_DHO, t0, t1), [ring('O2', S(21), t1, RED, 1.0, True),
                                                                                           space(-2.35, 9.2, S(21), us['shot'], 0.95, color=RED)],
       [{**pin('O2', 'OPEN THREE', None, None, 'red'), 'pfrom': us['shot'] - 0.4, 'pto': us['shot_in'] + 0.3}])
    item('verdict', S(21) - 0.3, t1, kind='mistake', label='THE RISK', hold=1.4)
    item('caption', S(21) + 0.1, t1, text='VS A DANGEROUS SHOOTER · UNDER = AN OPEN THREE', tone='red')

    # =========================================================================================== 05 SWITCH
    chapter(5, 22, 'SWITCHING THE HANDOFF', 'Coverage three: exchange assignments.')
    t0, t1 = seg(22)
    sh('05-switch', 22, 'switch', sw['ho'] - 1.0, sw['contain'] + 0.6, same(CAM_DHOL, t0, t1), [ring('X5', S(22), t1, GOLD, 1.0, True), ring('X2', S(22), t1, GOLD, 1.0, True)])
    item('name', S(22) - 0.1, t1, text='SWITCH', sub='the two defenders exchange assignments', kicker='COVERAGE 3', tone='gold')
    t0, t1 = seg(23)
    xw = W(23, 'exchange')
    # V3 (owner review 20 Dec): X2 anticipates the switch, his step back to the giver's rim side is drawn (route + pin)
    sh('05-call', 23, 'switch', sw['call_x5'] - 0.3, sw['switch'] + 0.5, same(CAM_CLOSE, t0, t1, 0.95),
       [cov('X5', 'O2', xw - 0.1, t1, GOLD), cov('X2', 'O5', xw - 0.1, t1, GOLD),
        proute('X2', sw['drop'], sw['dropped'], sw['drop'] - 0.1, sw['dropped'] + 0.4, GOLD, True)],
       [{**pin('X2', 'STEPS BACK', None, None, 'gold'), 'pfrom': max(sw['drop'], sw['call_x2'] + 1.02), 'pto': sw['dropped'] + 0.45}],
       anchors=[(t0, sw['call_x5'] - 0.3), (xw, sw['switch']), (t1 - 0.15, sw['switch'] + 0.5)])
    item('caption', S(23), xw - 0.1, text='THE CALL COMES EARLY', tone='white')
    item('caption', xw, t1, text='X5 → THE RECEIVER · X2 → THE GIVER')
    t0, t1 = seg(24)
    sh('05-contain', 24, 'switch', sw['switch'], sw['contain'] + 1.4, same(CAM_DHO, t0, t1, 0.95), [ring('X5', S(24), t1, GOLD, 1.0, True)],
       [{**pin('X5', 'CONTAIN', None, None, 'gold'), 'pfrom': sw['contain'] - 0.2, 'pto': sw['contain'] + 1.4}], calls=False)
    item('caption', S(24), t1, text='THE NEW BALL DEFENDER JUMPS OUT · CONTAINS THE FIRST STEP')
    t0, t1 = seg(25)
    sh('05-giver', 25, 'switch', sw['contain'], sw['contain'] + 2.0, same(CAM_DHO, t0, t1, 0.95), [ring('X2', S(25), t1, GOLD, 1.0, True), seg_line((-2.6, 5.1), (0, 1.575), S(25), t1)],
       calls=False)
    item('caption', S(25), t1, text='HIS TEAMMATE STAYS BETWEEN THE GIVER AND THE RIM')
    t0, t1 = seg(26)
    sh('05-post', 26, 'spost', sp['switch'] + 0.5, sp['post'] + 1.4, same(CAM_DHO, t0, t1, 0.95),
       [ring('X2', S(26), t1, RED, 1.0, True), ring('X3', W(26, 'weak') - 0.3, t1, GOLD, 1.0, True)],
       [{**pin('X2', 'FRONT', None, None, 'gold'), 'pfrom': sp['front'], 'pto': sp['post'] + 1.4},
        {**pin('X3', 'HELP BEHIND', None, None, 'gold'), 'pfrom': sp['help'] + 0.2, 'pto': sp['post'] + 1.4}], calls=False)
    item('verdict', S(26) - 0.3, t1, kind='mistake', label='THE RISK', hold=1.2)
    item('caption', S(26) + 0.1, t1, text='MISMATCH · THE SMALL DEFENDER FRONTS THE POST · THE WEAK SIDE HELPS')

    # =========================================================================================== 06 SHOW / HEDGE
    chapter(6, 27, 'AGGRESSIVE SHOW OR HEDGE', 'Coverage four: pressure, then recover.')
    t0, t1 = seg(27)
    sh('06-hedge', 27, 'hedge', hd['ho'] - 0.9, hd['recover'] + 0.7, same(CAM_DHOL, t0, t1), [ring('X5', S(27), t1, GOLD, 1.0, True)])
    item('name', S(27) - 0.1, t1, text='SHOW / HEDGE', sub='jump out hard, then recover', kicker='COVERAGE 4', tone='gold')
    t0, t1 = seg(28)
    sh('06-show', 28, 'hedge', hd['hedge'] - 0.5, hd['ho_c'] + 0.9, same(CAM_CLOSE, t0, t1, 0.95),
       [ring('X5', S(28), t1, GOLD, 1.0, True), proute('O2', hd['ho_c'], hd['ho_c'] + 1.0, hd['ho_c'], hd['ho_c'] + 0.9, RED, True)],
       [pin('X5', 'SHOW', S(28) + 0.2, t1, 'gold')], calls=False)
    SLOW(28, t1)
    item('caption', S(28), t1, text="JUMP OUT IN THE RECEIVER'S PATH · PUSH HIM WIDE")
    t0, t1 = seg(29)
    sh('06-x2', 29, 'hedge', hd['ho'], hd['front'] + 0.5, same(CAM_CLOSE, t0, t1, 0.95), [ring('X2', S(29), t1, GOLD, 1.0, True)],
       [{**pin('X2', 'BACK IN FRONT', None, None, 'gold'), 'pfrom': hd['front'], 'pto': hd['front'] + 0.5}], calls=False)
    item('caption', S(29), t1, text="THE RECEIVER'S DEFENDER FIGHTS OVER · BACK IN FRONT")
    t0, t1 = seg(30)
    sh('06-recover', 30, 'hedge', hd['recover'] - 0.2, hd['recover'] + 1.3, same(CAM_DHO, t0, t1, 0.96),
       [ring('X5', S(30), t1, GOLD, 1.0, True), proute('X5', hd['recover'], hd['recover'] + 1.3, hd['recover'] - 0.2, hd['recover'] + 1.3)],
       [pin('X5', 'RECOVER', S(30) + 0.2, t1, 'gold')], calls=False)
    item('caption', S(30), t1, text='THEN THE HEDGE RECOVERS TO THE GIVER · FAST')
    t0, t1 = seg(31)
    sh('06-tag', 31, 'hedge', hd['roll'], hd['home'] + 0.6, same(CAM_TOP, t0, t1, 0.96),
       [ring('X3', S(31), t1, GOLD, 1.0, True), ring('O5', S(31), W(31, 'until'), RED, 1.0)],
       [{**pin('X3', 'TAG', None, None, 'gold'), 'pfrom': hd['tag'] - 0.3, 'pto': hd['home'] - 0.2},
        {**pin('X3', 'HOME', None, None, 'gold'), 'pfrom': hd['home'], 'pto': hd['home'] + 0.6}], calls=False)
    item('caption', S(31), t1, text='THE LOW MAN TAGS THE ROLLER · UNTIL EVERYONE IS HOME')

    # =========================================================================================== 07 DENY
    chapter(7, 32, 'DENYING THE HANDOFF', 'Coverage five: take the action away.')
    t0, t1 = seg(32)
    sh('07-deny', 32, 'deny', 0.2, dn['backdoor'], same(CAM_DHOL, t0, t1), [ring('X2', S(32), t1, GOLD, 1.0, True)])
    item('name', S(32) - 0.1, t1, text='DENY', sub='no exchange', kicker='COVERAGE 5', tone='gold')
    t0, t1 = seg(33)
    sh('07-route', 33, 'deny', 0.6, dn['backdoor'] - 0.1, same(CAM_CLOSE, t0, t1, 0.95), [ring('X2', S(33), t1, GOLD, 1.0, True), plane('O5', 'O2', S(33), t1, RED)],
       [pin('X2', 'NO EXCHANGE', W(33, 'No') - 0.2, t1, 'gold')], calls=False)
    item('caption', S(33), t1, text='JUMP THE ROUTE · BETWEEN THE RECEIVER AND THE BALL')
    t0, t1 = seg(34)
    sh('07-risk', 34, 'deny', dn['backdoor'] - 0.4, dn['backdoor'] + 0.8, same(CAM_DHO, t0, t1, 0.95),
       [ring('O2', S(34), t1, RED, 1.0, True), proute('O2', dn['backdoor'], dn['backdoor'] + 1.3, dn['backdoor'] - 0.4, dn['backdoor'] + 0.8, RED, True)], calls=False)
    item('verdict', S(34) - 0.3, t1, kind='mistake', label='THE RISK', hold=1.2)
    item('caption', S(34) + 0.1, t1, text='THE BACKDOOR CUT', tone='red')
    t0, t1 = seg(35)
    sh('07-lowman', 35, 'deny', dn['backdoor'] - 0.3, dn['stepin'] + 0.4, same(CAM_DHO, t0, t1, 0.96), [ring('X4', S(35), t1, GOLD, 1.0, True)],
       # C-056-1 (V2, SYS-3): the X4 call and the X4 pin share one anchor, so they play one after the other: 'BACKDOOR!' from the
       # call until just before the step-in, then 'STEPS IN FRONT' (calls=False here: the call is drawn by hand)
       [{**pin('X4', 'BACKDOOR!', None, None, 'white', 26), 'pfrom': dn['call_x4'], 'pto': dn['stepin'] - 0.35},
        {**pin('X4', 'STEPS IN FRONT', None, None, 'gold'), 'pfrom': dn['stepin'] - 0.3, 'pto': dn['stepin'] + 0.4}], calls=False)
    item('caption', S(35), t1, text='THE LOW MAN WAITS IN THE LANE · STEPS IN FRONT OF THE CUTTER')
    t0, t1 = seg(36)
    sh('07-pressure', 36, 'deny', dn['stepin'] - 0.6, DUR['deny'] - 0.3, same(CAM_DHO, t0, t1), [ring('X5', S(36), t1, GOLD, 1.0, True), plane('O5', 'O2', S(36), t1, RED)],
       [pin('X5', 'PRESSURE', S(36) + 0.2, t1, 'gold')], calls=False)
    item('caption', S(36), t1, text='PRESSURE ON THE BALL · THE PASS IS HARD TO MAKE')

    # =========================================================================================== 08 FAKE
    chapter(8, 37, 'DEFENDING THE FAKE HANDOFF', 'React to the ball, not the fake.')
    t0, t1 = seg(37)
    sh('08-guess', 37, 'fakebad', 0.2, fb['fake'] - 0.1, same(CAM_DHO, t0, t1), [ring('X2', S(37), t1, RED, 1.0, True)])
    item('caption', S(37), t1, text='GOOD OFFENSES PUNISH DEFENDERS WHO GUESS')
    t0, t1 = seg(38)
    sh('08-keep', 38, 'fakebad', fb['jump'] - 0.2, fb['layup_in'], [key(t0, CAM_CLOSE), key(t1, CAM_DHO)],
       [ring('X2', S(38), t1, RED, 1.0, True), ring('X5', S(38), t1, RED, 1.0, True), proute('O5', fb['keep'], fb['gather'], fb['keep'], fb['layup'])],
       [{**pin('O5', 'FAKE', None, None, 'red'), 'pfrom': fb['fake'] - 0.3, 'pto': fb['keep'] + 0.6}],
       anchors=[(t0, fb['jump'] - 0.2), (W(38, 'giver'), fb['fake'] + 0.05), (t1 - 0.15, fb['layup_in'])])
    item('verdict', S(38) - 0.3, t1, kind='mistake', label='THE GUESS', hold=1.2)
    item('caption', S(38) + 0.1, t1, text='THE DEFENDER JUMPS THE EXCHANGE · THE GIVER KEEPS IT', tone='red')
    t0, t1 = seg(39)
    sh('08-stepoff', 39, 'fakegood', fg['stepoff'] - 0.6, fg['fake'] + 0.2, same(CAM_CLOSE, t0, t1, 0.95), [ring('X2', S(39), t1, GOLD, 1.0, True)],
       [pin('X2', 'ONE STEP OFF', S(39) + 0.4, t1, 'gold')], calls=False)
    item('verdict', S(39) - 0.3, t1, kind='correct', label='THE RIGHT WAY', hold=1.2)
    item('caption', S(39) + 0.1, t1, text='ONE STEP OFF · UNTIL THE BALL CHANGES HANDS')
    t0, t1 = seg(40)
    sh('08-contain', 40, 'fakegood', fg['fake'] - 0.2, fg['p_out_c'] + 0.3, same(CAM_DHO, t0, t1, 0.96), [ring('X5', S(40), t1, GOLD, 1.0, True)],
       [{**pin('X5', 'READY FOR THE DRIVE', None, None, 'gold'), 'pfrom': fg['keep'], 'pto': fg['p_out']}])
    item('caption', S(40), t1, text="THE GIVER'S DEFENDER · BETWEEN THE GIVER AND THE RIM")
    t0, t1 = seg(41)
    rw = W(41, 'React')
    sh('08-hands', 41, 'fakegood', fg['fake'] - 0.5, fg['keep'] + 0.3, same(push(CAM_CLOSE, 0.9), t0, t1, 0.95), [ring('O5', S(41), t1, GOLD, 1.05, True)],
       anchors=[(t0, fg['fake'] - 0.5), (rw, fg['fake'] + 0.02), (t1 - 0.15, fg['keep'] + 0.3)], calls=False)
    item('badge', rw, t1, text='FREEZE FRAME', tone='white')
    item('caption', S(41), rw - 0.1, text='READ THE HANDS', tone='white')
    item('caption', rw, t1, text='REACT WHEN THE BALL MOVES · NOT BEFORE')

    # =========================================================================================== 09 CONSECUTIVE ACTIONS
    chapter(9, 42, 'DEFENDING CONSECUTIVE ACTIONS', 'Call it again.')
    t0, t1 = seg(42)
    sh('09-chain', 42, 'cdouble', cd['ho'] - 0.3, cd['ho2'] + 0.3, same(CAM_MAIN, t0, t1), [])
    item('caption', S(42), t1, text='OFFENSES CHAIN ACTIONS')
    CB = [(43, 'crescreen', cr['rescreen'] - 0.6, cr['level'] + 0.4, 'PICK AND ROLL', 'call it again · use the coverage again', 'X5'),
          (44, 'crescreen', cr['level'] - 1.0, DUR['crescreen'] - 0.3, 'RE-SCREEN', 'the chaser stays high · the big stays level', 'X2'),
          (45, 'cbackdoor', cb['cut'] - 0.5, cb['stepin'] + 0.8, 'BACKDOOR', 'keep vision · the helper steps in', 'X4'),
          (46, 'cdouble', cd['ho2'] - 1.3, cd['ho2_c'] + 1.6, 'SECOND HANDOFF', 'talk · one action at a time', 'X1')]
    for k, play, p0, p1, txt, sub, rp in CB:
        t0, t1 = seg(k)
        sh(f'09-{k}', k, play, p0, p1, CAM_DHOL if play != 'cdouble' else CAM_LEFT, [ring(rp, S(k), t1, GOLD, 1.0, True)])
        item('name', S(k) - 0.1, t1, text=txt, sub=sub, kicker='CONSECUTIVE ACTION', tone='gold')

    # =========================================================================================== 10 CHOOSING
    chapter(10, 47, 'CHOOSING THE DEFENSIVE COVERAGE', 'No coverage is always right.')
    t0 = seg(47)[0]
    cut['c10b'] = r3(S(53) - 0.25)
    t1 = cut['c10b']
    clip('10-table', t0, t1, 'over', [(t0, ov_['ho'] - 0.2), (t1, ov_['ho'] - 0.1999)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), calls=False)
    ts = r3(Ee(47) + 0.15)
    item('table', ts, t1 + 0.3, heading='WHICH COVERAGE?', cols=[{'text': 'USE IT AGAINST', 'at': ts}, {'text': 'IT NEEDS', 'at': ts},
                                                              {'text': 'THE RISK', 'at': ts}],
         rows=[{'label': 'CHASE OVER', 'at': r3(W(48, 'Chase') - 0.1), 'cells': ['A great shooter', 'A big who steps up', 'The roll behind the step-up']},
               {'label': 'GO UNDER', 'at': r3(W(49, 'Go') - 0.1), 'cells': ['A non-shooter', 'A protected lane', 'The three behind the handoff']},
               {'label': 'SWITCH', 'at': r3(W(50, 'Switch') - 0.1), 'cells': ['Similar sizes', 'Versatile defenders who talk', 'Mismatches · the seal']},
               {'label': 'SHOW / HEDGE', 'at': r3(W(51, 'Show') - 0.1), 'cells': ['A dangerous driver', 'Sharp rotations', 'The slip · late recovery']},
               {'label': 'DENY', 'at': r3(W(52, 'Deny') - 0.1), 'cells': ['A handoff near the arc', 'Early help in the lane', 'The backdoor cut']}])
    t0, t1 = t1, seg(53)[1]
    mv('over', ov_['ho'] - 0.3, ov_['front'] + 0.8, t0, t1, same(CAM_DHOL, t0, t1, 0.96), std('over', t0, t1), sid='10-weigh', calls=False)
    item('point', S(53) - 0.1, t1 + 0.1, heading='Weigh', side='left', items=[
        {'text': 'The shooters', 'at': r3(W(53, 'shooters') - 0.05)}, {'text': 'Your defenders', 'at': r3(W(53, 'defenders') - 0.05)},
        {'text': 'The spot on the floor', 'at': r3(W(53, 'spot') - 0.05)}, {'text': 'No coverage is always right', 'at': r3(W(53, 'No') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 11 MISTAKES
    chapter(11, 54, 'COMMON MISTAKES', 'The mistake → the right way.')
    mn, me, mw, mh, mr = m['mnocall'], m['mearly'], m['mweak'], m['mhold'], m['mnorecover']
    MIST = [(54, 'mnocall', 'SWITCHING WITHOUT A CALL: BOTH DEFENDERS GO TO THE BALL', 'switch', 'CALL IT EARLY · ONE OUT, ONE IN', ['X2', 'X5'], ['X5', 'X2'],
             (mn['ho'] - 0.8, mn['layup_in'] + 0.3), (sw['call_x5'] - 0.2, sw['contain'] + 0.8), CAM_DHO, ('O5', 'OPEN', mn['error'])),
            (56, 'mearly', 'REACTING BEFORE THE TRANSFER: HE JUMPS, THE GIVER KEEPS IT', 'fakegood', 'WAIT FOR THE BALL TO CHANGE HANDS', ['X2'], ['X2'],
             (0.6, me['layup_in'] + 0.3), (fg['stepoff'] - 0.6, fg['keep'] + 0.6), CAM_DHO, ('X2', 'TOO EARLY', me['error'])),
            (58, 'problem', 'DIRECT PENETRATION: HE TURNS THE CORNER INTO THE LANE', 'over', "THE GIVER'S DEFENDER STEPS UP AND CONTAINS", ['X5'], ['X5'],
             (pr['ho'] - 0.3, pr['layup_in'] + 0.2), (ov_['ho'] - 0.2, ov_['front'] + 0.8), CAM_DHO, None),
            (60, 'fakebad', 'IGNORING THE FAKE: EVERYONE FLIES TO THE RECEIVER', 'fakegood', 'ONE DEFENDER ALWAYS GUARDS THE BALL', ['X2', 'X5'], ['X5'],
             (fb['jump'] - 0.4, fb['layup_in'] + 0.2), (fg['fake'] - 0.3, fg['p_out_c']), CAM_DHO, ('O5', 'FAKE', fb['fake'] - 0.2)),
            (62, 'mweak', 'LOSING THE WEAK SIDE: HIS MAN CUTS BEHIND HIM', 'cbackdoor', 'SEE YOUR MAN AND THE BALL', ['X3'], ['X4'],
             (mw['ho_c'] + 0.4, mw['layup_in'] + 0.2), (cb['cut'] - 0.6, cb['stepin'] + 0.8), CAM_TOP, ('O3', 'CUTS BEHIND', mw['error'])),
            (64, 'mhold', 'ILLEGAL CONTACT: THE CHASER GRABS THE RECEIVER', 'over', 'MOVE YOUR FEET · HANDS OFF', ['X2'], ['X2'],
             (mh['ho'] - 0.5, DUR['mhold']), (ov_['ho'] - 0.5, ov_['front'] + 0.5), CAM_CLOSE, ('X2', 'FOUL', mh['foul'])),
            (66, 'mnorecover', 'NO RECOVERY AFTER THE HEDGE: THE ROLLER IS FREE', 'hedge', 'HEDGE · THEN SPRINT BACK TO YOUR MAN', ['X5'], ['X5', 'X3'],
             (mr['hedge'] - 0.3, mr['layup_in'] + 0.2), (hd['hedge'] - 0.3, hd['home'] + 0.3), CAM_DHO, ('O5', 'FREE', mr['error']))]
    for n, (k, bad, tbad, good, tgood, rb, rg, pb, pg, c, bpin) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            p0, p1 = pb if kind == 'mistake' else pg
            ov = [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            sc = []
            if kind == 'mistake' and bpin:
                sc = [{**pin(bpin[0], bpin[1], None, None, 'red'), 'pfrom': bpin[2], 'pto': p1}]
            if kind == 'mistake' and bad == 'mweak':
                ov.append(glow(4.0, 1.2, S(kk), t1, 1.4, RED))
            if kind == 'mistake' and bad == 'mhold':
                ov.append(sep('X2', 'O2', S(kk) + 0.4, t1, RED))
            sh(f'11-{n + 1}{"a" if kind == "mistake" else "b"}', kk, play, p0, p1, c, ov, sc, pins=(kind == 'correct'), calls=(kind == 'correct'))
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 12 GAMES
    chapter(12, 68, 'COMPLETE GAME SITUATIONS', 'Five on five: game speed, then the replay.')
    t0, t1 = seg(68)
    clip('12-intro', t0, t1, 'g1', [(t0, 0.0), (t1, 0.0001)], [key(t0, CAM_GAMEM), key(t1, push(CAM_GAMEM, 0.97), 'linear')], markers(t0, t1), calls=False)
    item('caption', S(68), t1, text='FOUR POSSESSIONS · GAME SPEED · THEN THE REPLAY', tone='white')
    g1, g2, g3, g4 = m['g1'], m['g2'], m['g3'], m['g4']
    GAMES = [(69, 'g1', 'ho', W(69, 'chase'), 'rim', 'ho', 'CHASE OVER → CONTAINED → CONTESTED PULL-UP', ['X2', 'X5'], GOLD),
             (70, 'g2', 'switch', W(70, 'switch'), 'rim', 'switch', 'SWITCH → EVERY CALL MADE → TOUGH JUMPER', ['X5', 'X2'], GOLD),
             (71, 'g3', 'show', W(71, 'hedge'), 'layup_in', 'show', 'HEDGE → THE GIVER SLIPS → THE LOW MAN IS LATE', ['X3'], RED),
             (72, 'g4', 'backdoor', W(72, 'backdoor'), 'stepin', 'deny', 'DENY → BACKDOOR → THE LOW MAN STEPS IN FRONT', ['X4'], GOLD)]
    END_GAMES = r3(S(73) - 1.7)
    for n, (k, play, amark, aword, emark, rmark, title, rr, tone) in enumerate(GAMES):
        mg = M[play]
        t0 = seg(k)[0]
        t1 = seg(k)[1] if n < 3 else END_GAMES
        pstart = max(0.0, mg[amark] - (aword - t0))
        g_end = r3(aword + (mg[emark] + 0.5 - mg[amark]))
        clip(f'12-g{n + 1}', t0, g_end, play, [(t0, pstart), (aword, mg[amark]), (g_end, mg[emark] + 0.5)],
             [key(t0, CAM_GAMEM), key(g_end, push(CAM_GAMEM, 0.96), 'linear')], std(play, t0, g_end), screens(play))
        item('badge', S(k) - 0.1, g_end, text='GAME SPEED', tone='white')
        r0 = g_end
        rp1 = mg[emark] + 0.4
        rp0 = max(mg[rmark] - 0.8, rp1 - 0.85 * (t1 - 0.15 - r0))
        clip(f'12-g{n + 1}-replay', r0, t1, play, [(r0, rp0), (t1 - 0.15, rp1)],
             [key(r0, push(CAM_GAMEM, 0.9)), key(t1, push(CAM_GAMEM, 0.84), 'linear')],
             std(play, r0, t1) + [ring(x, r0, t1, tone, 1.0, True) for x in rr], screens(play) + hopin(play), maxv=0.9)
        item('badge', r0 + 0.05, t1, text='TACTICAL REPLAY', tone='gold')
        item('caption', r0 + 0.05, t1, text=title, **({'tone': 'red'} if tone == RED else {}))

    # =========================================================================================== KEY PRINCIPLES + OUTRO
    cut['ch13'] = END_GAMES
    t0 = END_GAMES
    cut['outro'] = r3(S(74) - 0.35)
    t1 = cut['outro']
    clip('13-sum', t0, t1, 'over', [(t0, ov_['ho_c'] + 0.1), (t1, ov_['ho_c'] + 0.1001)], same(CAM_DHOL, t0, t1, 0.96), markers(t0, t1) + hoind('over'), calls=False)
    item('summary', S(73) - 0.6, t1 + 0.4, heading='DEFENDING THE HANDOFF', items=[
        {'text': 'RECOGNIZE IT EARLY', 'at': r3(W(73, 'Recognize') - 0.1)}, {'text': 'TALK BEFORE THE EXCHANGE', 'at': r3(W(73, 'Talk') - 0.1)},
        {'text': 'REACT TO THE BALL, NOT THE FAKE', 'at': r3(W(73, 'React') - 0.1)}, {'text': 'DEFEND IT TOGETHER', 'at': r3(W(73, 'Defend') - 0.1)}])
    clip('13-end', t1, END, 'over', [(t1, ov_['ho_c'] + 0.1), (END, ov_['ho_c'] + 0.1001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)], calls=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    bounds = chs + [cut['ch13']]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n]) + 1.0, bounds[n] - 0.1, n=n, title=CHAPTERS[n])
    item('legend2', S(0) + 0.3, cut['ch13'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]] + [r3(cut['ch13'])], end=r3(cut['outro']))

    ep = {'id': 'e2al-056-defending-dribble-handoff', 'title': 'E2A LEARN 056 - Defending the Dribble Handoff', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': dict(PL)}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)] + \
               [{'n': 13, 'title': CHAPTERS[13], 'start': r3(cut['ch13'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'DHO': CAM_DHO, 'CLOSE': CAM_CLOSE, 'GAME': CAM_GAMEM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al056.fit.words.json'))
    ap.add_argument('--voice', default='e2al056/voice.wav')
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
