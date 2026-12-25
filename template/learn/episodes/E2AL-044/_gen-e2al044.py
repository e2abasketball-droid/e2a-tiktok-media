#!/usr/bin/env python3
"""E2A LEARN 044 - Defending the Spain Pick and Roll (E2AL-044). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-031 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al044.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/spaindef.py on mankit / playkit).
Defensive communication: every 'call' mark of a play (call_X2 ...) is shown as a talk pin on that defender (CALLS).

  python3 learn/episodes/E2AL-044/_gen-e2al044.py --voice e2al044/mix.final.wav --out /tmp/e2al44/props.json [--meta M.json]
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
PL = {k.replace('e2al44-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the defensive problem', 'Early recognition and communication', 'Defending with drop coverage',
            'Switching the back screen', 'Switching the entire action', 'Aggressive ball pressure', 'Low-man responsibilities',
            'Defending secondary actions', 'Common defensive mistakes', 'Choosing a defensive strategy', 'Complete game situations']
# what each defender says at the play's call_Xn mark (plays.py call(..., text=...))
CALLS = {'drop': {'X2': 'BACK SCREEN!', 'X1': 'SCREEN!', 'X5': 'DROP!'}, 'swback': {'X2': 'SWITCH!'}, 'swback-mm': {'X2': 'SWITCH!'},
         'swall': {'X5': 'SWITCH!', 'X2': 'SWITCH BACK!'}, 'blitz': {'X5': 'BLITZ!', 'X2': 'I GOT ROLL!'}, 'blitz-sr': {'X5': 'BLITZ!'},
         'lowman': {'X4': 'I GOT ROLL!'}, 'fly': {'X4': 'I GOT ROLL!'}, 'slip': {'X5': 'DROP!'}, 'delay': {'X2': 'BACK SCREEN!'},
         'front': {'X2': 'SWITCH!'}, 'badswitch': {'X2': 'SWITCH!'}}
CALLS.update({'g1': CALLS['drop'], 'g2': CALLS['swall'], 'g3': CALLS['blitz-sr'], 'g4': CALLS['swback-mm']})


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09), h=2.0):
    return {'type': 'orbit', **fit_orbit(box(*region, h=h), yaw, pitch, fov, A, safe=safe, dmax=40)}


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
        if calls:
            for x, txt in CALLS.get(play, {}).items():
                tc = M[play].get('call_' + x)
                if tc is not None and rm[0][1] - 0.25 <= tc <= rm[-1][1] - 0.15:
                    a_, b_ = max(t0, p2g(tc)), min(t1, p2g(tc + 1.1))
                    if b_ - a_ > 0.5:
                        low = {} if x in ('X5', 'X4') else {'z': 0.0, 'dy': 78}      # X5 / X4 above the head, the others below the feet
                        sc.append({**pin(x, txt, None, None, 'white', 26), 'from': loc(a_), 'to': loc(b_), **low})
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

    FIRST = [2, 8, 13, 19, 24, 29, 34, 39, 45, 59, 65]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_R = cam((-2.4, 7.3, -0.1, 11.2), pitch=38, safe=(0.05, 0.05, 0.13, 0.15))        # ball side (right)
    CAM_L = cam((-7.3, 2.4, -0.1, 11.2), pitch=38, safe=(0.05, 0.05, 0.13, 0.15))        # weak side (left): low man, pop
    CAM_LP = cam((-7.3, 2.4, -0.1, 11.2), pitch=38, safe=(0.05, 0.36, 0.13, 0.15))       # weak side + panel on the right
    CAM_TOP = cam((-3.2, 4.6, 5.0, 11.4), pitch=42, safe=(0.06, 0.06, 0.14, 0.16))       # the ball screen at the top
    CAM_PAINT = cam((-4.2, 4.2, -0.1, 9.4), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))     # back screen, roll, low man
    # V2 (C-044-4, SYS-9): after the back-screen switch X2 stands right under O5 in the straight view: a few degrees of yaw
    # separate the two so the taught defender is seen
    CAM_MAIN_Y = cam(COURT, yaw=14)
    CAM_PAINT_Y = cam((-4.2, 4.2, -0.1, 9.4), pitch=40, yaw=14, safe=(0.05, 0.05, 0.13, 0.15))
    # V2 (C-044-4): 03-limit pull-up: the frame includes the rim and the shot arc (box 4.8 m high, lower pitch)
    CAM_SHOT = cam((-2.8, 4.4, 0.6, 10.6), pitch=34, safe=(0.30, 0.05, 0.20, 0.12), h=4.8)   # left: name card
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


    def pos(play, pid, t):
        """coach-frame (x, y) of a player at play time t (tracks are engine x = -coach x)"""
        tr = PL[play]['tracks'][pid]
        w = min(tr, key=lambda w: abs(w[0] - t))
        return (-w[1], w[2])

    calls_txt = lambda play, x: CALLS[play][x]
    pr, dp, sb, sm, sa, bz, bs, nt, lm, fl, lt, sl, dl, fr_, tr, fg, bw, g1, g2, g3, g4 = (M[k] for k in (
        'problem', 'drop', 'swback', 'swback-mm', 'swall', 'blitz', 'blitz-sr', 'notag', 'lowman', 'fly', 'late', 'slip', 'delay', 'front',
        'tworoll', 'forget', 'badswitch', 'g1', 'g2', 'g3', 'g4'))
    sizes = lambda big, small, fr, to: [pin(big, 'BIG', fr, to, 'gold', 26), {**pin(small, 'SMALL', fr, to, 'red', 26), 'z': 0.0, 'dy': 78}]

    # =========================================================================================== INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['DEFENDING THE', 'SPAIN PICK AND ROLL'],
         sub='Recognize it. Talk. Choose a coverage.', code='E2AL-044')
    t0, t1 = 0.0, B(1)
    clip('00-spain', t0, t1, 'problem', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(0, 'ball'), 0.6), (W(0, 'back'), pr['backscreen'] + 0.05),
                                          (t1, pr['pop'] + 0.3)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_MAIN)],
         markers(S(0) - 0.4, t1) + screens('problem', t0, t1)
         + [ring('O1', W(0, 'Three') - 0.2, t1, RED, 1.0, True), ring('O5', W(0, 'Three') - 0.2, t1, RED, 1.0, True),
            ring('O2', W(0, 'Three') - 0.2, t1, RED, 1.0, True)])
    item('caption', W(0, 'ball') - 0.15, W(0, 'back') - 0.1, text='BALL SCREEN ON TOP')  # V2 SYS-7
    item('caption', W(0, 'back'), W(0, 'Three') - 0.1, text='BACK SCREEN BEHIND')  # V2 SYS-7
    item('caption', W(0, 'Three'), t1, text='THREE THREATS AT ONCE', tone='red')
    t0, t1 = seg(1)
    mv('drop', 0.0, dp['pop'] + 0.4, t0, t1, same(CAM_LEFT, t0, t1), std('drop', t0, t1), calls=False, sid='00-defside')
    item('point', W(1, 'recognize') - 0.3, t1 + 0.1, heading="The defense's side", side='left', items=[
        {'text': 'Recognize', 'at': r3(W(1, 'recognize') - 0.05)}, {'text': 'Talk', 'at': r3(W(1, 'talk') - 0.05)},
        {'text': 'Choose', 'at': r3(W(1, 'choose') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 01 THE PROBLEM
    chapter(1, 2, 'THE DEFENSIVE PROBLEM', 'Three threats at once.')
    t0, t1 = seg(2)
    gs = r3(S(2) + 0.9)
    clip('01-game', t0, t1, 'problem', [(t0, 0.0), (gs, 0.0001), (t1, DUR['problem'])], same(CAM_MAIN, t0, t1, 0.98), std('problem', t0, t1))
    item('badge', gs, t1, text='GAME SPEED', tone='white')
    item('caption', S(2) + 1.3, gs + 1.6, text='FIRST · AT GAME SPEED', tone='white')
    THREATS = [(3, 0.3, 1.75, 'O1', 'THREAT 1', 'THE BALL HANDLER', CAM_TOP),
               (4, 1.3, 2.9, 'O5', 'THREAT 2', 'THE ROLLING BIG', CAM_PAINT),
               (5, 1.35, 2.75, 'O2', 'THREAT 3', 'THE BACK SCREENER', CAM_PAINT)]
    for k, p0, p1, who, kick, txt, cm in THREATS:
        t0, t1 = seg(k)
        mv('problem', p0, p1, t0, t1, same(cm, t0, t1, 0.95), std('problem', t0, t1) + [ring(who, S(k) - 0.1, t1, RED, 1.05, True),
           proute(who, p0, p1 + 0.6, p0, p1)], sid=f'01-{who}')
        item('name', S(k), t1, text=txt, kicker=kick, tone='red')
        item('badge', t0 + 0.1, t1, text='SLOW MOTION', tone='white')
    t0, t1 = seg(6)
    tc = r3(W(6, 'choose') - 0.2)
    clip('01-choose', t0, t1, 'problem', [(t0, pr['backscreen'] - 0.1), (tc, pr['backscreen_hit'] + 0.25), (t1, pr['backscreen_hit'] + 0.3)],
         [key(t0, CAM_PAINT), key(t1, push(CAM_PAINT, 0.9), 'linear')],
         markers(t0, t1) + screens('problem', t0, t1) + [ring('X5', S(6), t1, RED, 1.0, True), ring('X2', tc, t1, WHITE, 1.0, True)],
         [{**pin('O5', 'ROLLER?', W(6, 'roller') - 0.15, t1, 'gold'), 'z': 0.0, 'dy': 78}, pin('O2', 'SHOOTER?', W(6, 'shooter') - 0.15, t1, 'gold')])
    item('badge', t0 + 0.1, t1, text='FREEZE', tone='white')
    item('caption', S(6), tc - 0.1, text="THE BACK SCREEN HITS THE ROLLER'S DEFENDER", tone='red')
    item('caption', tc, t1, text='HIS TEAMMATE MUST CHOOSE')
    t0, t1 = seg(7)
    mv('problem', pr['backscreen_hit'] + 0.2, pr['layup_in'] + 0.4, t0, t1, same(CAM_PAINT, t0, t1, 0.96),
       std('problem', t0, t1) + [ring('X2', S(7), t1, RED, 1.0, True), ring('X5', S(7), t1, RED, 1.0, True)], sid='01-collective')
    item('caption', S(7), W(7, 'answer') - 0.1, text='ONE DEFENDER CANNOT GUARD TWO ACTIONS', tone='red')
    item('caption', W(7, 'answer'), t1, text='THE ANSWER MUST BE COLLECTIVE')

    # =========================================================================================== 02 RECOGNITION
    chapter(2, 8, 'EARLY RECOGNITION', 'See it. Say it.')
    t0, t1 = seg(8)
    mv('drop', 0.0, 0.25, t0, t1, same(CAM_MAIN, t0, t1, 0.95), markers(t0, t1) + [ring('O5', W(8, 'big') - 0.2, t1, GOLD, 1.0, True),
       ring('O2', W(8, 'player') - 0.2, t1, GOLD, 1.0, True)], calls=False, sid='02-see')
    item('point', W(8, 'big') - 0.3, t1 + 0.1, heading='Read the clues', items=[
        {'text': 'A big walks up to screen', 'at': r3(W(8, 'big') - 0.05)},
        {'text': 'A player waits on the weak-side block', 'at': r3(W(8, 'player') - 0.05)}])
    t0, t1 = seg(9)
    mv('drop', 0.15, 1.2, t0, t1, same(CAM_PAINT, t0, t1, 0.95), markers(t0, t1) + [ring('O2', S(9), t1, GOLD, 1.0, True),
       proute('O2', 0.2, 1.55, 0.15, 1.2)], calls=False, sid='02-lift')
    item('caption', S(9) - 0.4, W(9, 'back') - 0.1, text='HE LIFTS TOWARD THE LANE')  # V2 SYS-7: 0.4 s earlier
    item('caption', W(9, 'back'), t1, text='BACK SCREEN COMING', tone='red')  # V2 SYS-7
    t0, t1 = seg(10)
    clip('02-talk', t0, t1, 'drop', [(t0, 0.25), (W(10, 'ball'), 0.5), (W(10, 'coverage') + 0.4, 0.95), (t1, 1.05)], same(CAM_TOP, t0, t1, 0.93),
         markers(t0, t1) + [ring('X1', W(10, 'ball') - 0.2, t1, GOLD, 1.0, True), ring('X5', W(10, "big's") - 0.2, t1, GOLD, 1.0, True)], calls=False,
         scr=[{**pin('X1', 'SCREEN!', W(10, 'calls') - 0.1, t1, 'white', 26), 'z': 0.0, 'dy': 78},
              {**pin('X5', 'DROP!', W(10, 'coverage') - 0.2, t1, 'white', 26), 'z': 0.0, 'dy': 78}])
    item('badge', t0 + 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(10), W(10, 'ball') - 0.1, text='THREE DEFENDERS TALK')
    item('caption', W(10, 'ball'), t1, text='BALL DEFENDER: THE SCREEN · BIG: THE COVERAGE')
    t0, t1 = seg(11)
    clip('02-bscall', t0, t1, 'drop', [(t0, 0.9), (t1, 1.6)], same(CAM_PAINT, t0, t1, 0.94),
         markers(t0, t1) + screens('drop', t0, t1) + [ring('X2', S(11), t1, GOLD, 1.0, True)], calls=False,
         scr=[{**pin('X2', 'BACK SCREEN!', W(11, 'calls') - 0.1, t1, 'white', 26), 'z': 0.0, 'dy': 78}])
    item('caption', S(11), t1, text="THE BACK SCREENER'S DEFENDER: LOUD AND EARLY")
    t0, t1 = seg(12)
    mv('drop', 1.5, 2.6, t0, t1, same(CAM_L, t0, t1, 0.95), std('drop', t0, t1) + [ring('X4', S(12), t1, GOLD, 1.0, True),
       glow(0.0, 2.2, W(12, 'protect') - 0.3, t1, 1.5)], calls=False, sid='02-low')
    item('caption', S(12), t1, text='THE LOW MAN LISTENS TOO: HE MAY PROTECT THE RIM')

    # =========================================================================================== 03 DROP
    chapter(3, 13, 'DROP COVERAGE', 'Option one.')
    t0, t1 = seg(13)
    mv('drop', 0.0, 0.9, t0, t1, same(CAM_MAIN, t0, t1), std('drop', t0, t1), sid='03-in')
    item('name', S(13) + 0.4, t1, text='DROP', sub='with clear rules', kicker='OPTION 1', tone='gold')
    t0, t1 = seg(14)
    mv('drop', 0.7, 2.2, t0, t1, same(CAM_PAINT, t0, t1, 0.94), std('drop', t0, t1) + [ring('X5', S(14), t1, GOLD, 1.0, True),
       proute('X5', 0.6, 2.2, 0.7, 2.2)], [{**pin('X5', 'BELOW THE SCREEN', W(14, 'below') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='03-x5')
    item('caption', S(14), W(14, 'below') - 0.1, text="BIG'S DEFENDER DROPS EARLY")  # V2 SYS-7
    item('caption', W(14, 'below'), t1, text='BELOW THE BACK SCREEN · IT HITS NOTHING')
    t0, t1 = seg(15)
    mv('drop', 0.9, 2.5, t0, t1, same(CAM_TOP, t0, t1, 0.94), std('drop', t0, t1) + [ring('X1', S(15), t1, GOLD, 1.0, True),
       proute('X1', 0.9, 2.6, 0.9, 2.5)], [{**pin('X1', 'OVER THE TOP', W(15, 'over') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='03-x1')
    item('caption', S(15), t1, text='THE BALL DEFENDER FIGHTS OVER · PRESSURE FROM BEHIND')
    t0, t1 = seg(16)
    mv('drop', 1.4, 2.8, t0, t1, same(CAM_L, t0, t1, 0.95), std('drop', t0, t1) + [ring('X2', S(16), t1, GOLD, 1.0, True),
       cov('X2', 'O2', W(16, 'attached') - 0.2, t1, GOLD)], [{**pin('X2', 'ATTACHED', W(16, 'attached') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}],
       sid='03-x2')
    item('caption', S(16), t1, text="THE BACK SCREENER'S DEFENDER STAYS ATTACHED")
    t0, t1 = seg(17)
    mv('drop', 2.4, 3.2, t0, t1, same(CAM_MAIN, t0, t1, 0.96), std('drop', t0, t1) + [cov('X5', 'O5', S(17), t1, GOLD), cov('X2', 'O2', W(17, 'pop') - 0.2, t1, GOLD)],
       [pin('O5', 'ROLL COVERED', S(17), t1, 'gold', 26), pin('O2', 'POP COVERED', W(17, 'pop') - 0.2, t1, 'gold', 26)], sid='03-covered')
    item('caption', S(17), t1, text='THE ROLL IS COVERED · THE POP IS COVERED')
    t0, t1 = seg(18)
    mv('drop', 2.9, dp['shot_in'] + 0.3, t0, t1, same(CAM_SHOT, t0, t1, 0.97), std('drop', t0, t1) + [ring('O1', S(18), t1, RED, 1.0, True),
       sep('O1', 'X1', W(18, 'pull-up') - 0.2, t1, RED)], [pin('O1', 'PULL-UP', W(18, 'pull-up') - 0.2, t1, 'red', 26)], sid='03-limit')
    item('name', S(18), t1, text='THE PULL-UP JUMPER', sub='the price of the drop', kicker='LIMITATION', tone='red')

    # =========================================================================================== 04 SWITCH THE BACK SCREEN
    chapter(4, 19, 'SWITCH THE BACK SCREEN', 'Option two.')
    t0, t1 = seg(19)
    mv('swback', 0.0, 1.3, t0, t1, same(CAM_MAIN, t0, t1), std('swback', t0, t1), sid='04-in')
    item('name', S(19) + 0.4, t1, text='SWITCH THE BACK SCREEN', kicker='OPTION 2', tone='gold')
    t0, t1 = seg(20)
    mv('swback', 1.1, 3.0, t0, t1, same(CAM_PAINT, t0, t1, 0.94), std('swback', t0, t1) + [cov('X2', 'O5', W(20, 'takes') - 0.2, t1, GOLD),
       cov('X5', 'O2', W(20, 'steps') - 0.2, t1, GOLD), ring('X2', S(20), t1, GOLD, 1.0, True), ring('X5', W(20, 'big') - 0.2, t1, GOLD, 1.0, True)],
       sid='04-switch')
    item('caption', S(20), W(20, 'big') - 0.1, text="BACK SCREENER'S DEFENDER TAKES THE ROLLER")  # V2 SYS-7
    item('caption', W(20, 'big'), t1, text='THE BIG STEPS OUT TO THE SHOOTER')
    t0, t1 = seg(21)
    mv('swback', 1.5, 3.2, t0, t1, same(CAM_PAINT, t0, t1, 0.92), std('swback', t0, t1) + [ring('X2', S(21), t1, GOLD, 1.0, True),
       cov('X2', 'O5', S(21), t1, GOLD), glow(0.2, 2.4, W(21, 'between') - 0.3, t1, 1.3)], sid='04-between')
    item('caption', S(21), t1, text='CALLED EARLY: BETWEEN THE ROLLER AND THE RIM')
    t0, t1 = seg(22)
    mv('swback', 2.5, 4.6, t0, t1, same(CAM_L, t0, t1, 0.94), std('swback', t0, t1) + [ring('X5', S(22), t1, GOLD, 1.0, True), cov('X5', 'O2', S(22), t1, GOLD)],
       [{**pin('X5', 'HIGH HANDS', W(22, 'high') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='04-recover')
    item('caption', S(22), t1, text='THE BIG RECOVERS · NO OPEN THREE')
    t0, t1 = seg(23)
    mv('swback-mm', 2.6, sm['seal'] + 0.7, t0, t1, same(CAM_PAINT, t0, t1, 0.93), std('swback-mm', t0, t1) + [cov('X2', 'O5', S(23), t1, RED),
       ring('X2', S(23), t1, RED, 1.0, True)], sizes('O5', 'X2', W(23, 'smaller') - 0.2, t1), sid='04-price')
    item('caption', S(23) - 0.2, W(23, 'Help') - 0.1, text='PRICE: A SMALLER DEFENDER ON THE ROLLER', tone='red')  # V2 SYS-7
    item('caption', W(23, 'Help'), t1, text='HELP MUST COME EARLY')

    # =========================================================================================== 05 SWITCH EVERYTHING
    chapter(5, 24, 'SWITCH EVERYTHING', 'Option three.')
    t0, t1 = seg(24)
    mv('swall', 0.0, 0.9, t0, t1, same(CAM_MAIN, t0, t1), std('swall', t0, t1), calls=False, sid='05-in')
    item('name', S(24) + 0.4, t1, text='SWITCH THE ENTIRE ACTION', kicker='OPTION 3', tone='gold')
    t0, t1 = seg(25)
    tn = r3(W(25, 'Three') - 0.1)
    clip('05-switch', t0, t1, 'swall', [(t0, 0.45), (W(25, 'back'), 1.6), (tn, sa['switch2'] + 0.3), (t1, sa['switch2'] + 0.9)], same(CAM_PAINT, t0, t1, 0.95),
         std('swall', t0, t1) + [cov('X5', 'O1', tn, t1, GOLD), cov('X2', 'O5', tn, t1, GOLD), cov('X1', 'O2', tn, t1, GOLD)])
    item('caption', S(25) - 0.4, tn - 0.1, text='SWITCH BALL SCREEN · THEN BACK SCREEN')  # V2 SYS-7
    item('caption', tn, t1, text='THREE DEFENDERS · THREE NEW ASSIGNMENTS')
    t0, t1 = seg(26)
    mv('swall', sa['switch2'] + 0.6, sa['p_pop'] - 0.1, t0, t1, same(CAM_MAIN_Y, t0, t1, 0.95), std('swall', t0, t1)
       + [cov('X5', 'O1', t0, t1, GOLD), cov('X2', 'O5', t0, t1, GOLD), cov('X1', 'O2', t0, t1, GOLD)], sid='05-front')
    item('caption', S(26), t1, text='EVERY SWITCH IS CALLED · STAY IN FRONT OF YOUR NEW MAN')
    t0, t1 = seg(27)
    mv('swall', sa['p_pop'] - 0.2, sa['p_pop_c'] + 0.6, t0, t1, same(CAM_LP, t0, t1, 0.96), std('swall', t0, t1), sid='05-needs')
    item('point', W(27, 'similar') - 0.3, t1 + 0.1, heading='Switching everything needs', items=[
        {'text': 'Similar sizes', 'at': r3(W(27, 'similar') - 0.05)}, {'text': 'Quick feet', 'at': r3(W(27, 'quick') - 0.05)},
        {'text': 'Constant talk', 'at': r3(W(27, 'constant') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(28)
    mv('swall', 2.3, 4.4, t0, t1, same(CAM_MAIN, t0, t1, 0.95), std('swall', t0, t1) + [cov('X2', 'O5', S(28), t1, RED), cov('X5', 'O1', S(28), t1, RED)],
       [{**pin('X2', 'MISMATCH', W(28, 'mismatches') - 0.2, t1, 'red', 26), 'z': 0.0, 'dy': 78},
        {**pin('X5', 'MISMATCH', W(28, 'mismatches') - 0.2, t1, 'red', 26), 'z': 0.0, 'dy': 78}], calls=False, sid='05-risk')
    item('caption', S(28), W(28, 'one') - 0.1, text='THE RISK: MISMATCHES EVERYWHERE', tone='red')
    item('caption', W(28, 'one'), t1, text='ONE MISSED CALL = AN OPEN PLAYER', tone='red')

    # =========================================================================================== 06 HEDGE / BLITZ
    chapter(6, 29, 'HEDGE OR BLITZ', 'Option four.')
    t0, t1 = seg(29)
    mv('blitz', 0.0, 1.05, t0, t1, same(CAM_TOP, t0, t1), std('blitz', t0, t1), calls=False, sid='06-in')
    item('name', S(29) + 0.4, t1, text='PRESSURE THE BALL', sub='hedge or blitz the screen', kicker='OPTION 4', tone='gold')
    t0, t1 = seg(30)
    mv('blitz', 0.6, 2.0, t0, t1, same(CAM_TOP, t0, t1, 0.93), std('blitz', t0, t1) + [ring('X1', W(30, 'trap') - 0.2, t1, GOLD, 1.0, True),
       ring('X5', W(30, 'trap') - 0.2, t1, GOLD, 1.0, True)],
       [{**pin('O2', 'HITS NOBODY', W(30, 'nobody') - 0.3, t1, 'white', 26), 'z': 0.0, 'dy': 78}], sid='06-trap')
    item('caption', S(30) - 0.3, W(30, 'back') - 0.1, text='TWO DEFENDERS TRAP THE BALL')  # V2 SYS-7: 0.3 s earlier
    item('caption', W(30, 'back'), t1, text='THE BACK SCREEN HITS NOBODY')
    t0, t1 = seg(31)
    mv('blitz', 1.2, 2.55, t0, t1, same(CAM_MAIN, t0, t1, 0.95), std('blitz', t0, t1) + [band(['X2', 'X3', 'X4'], S(31), t1, WHITE, 0.16),
       ring('X2', W(31, 'sinks') - 0.2, t1, GOLD, 1.0, True), proute('X2', 1.2, 2.6, 1.2, 2.55)],
       [{**pin('X2', 'SINKS', W(31, 'sinks') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='06-behind')
    item('adv', S(31) - 0.1, t1, big='4 v 3', label='BEHIND THE TRAP')
    item('caption', S(31), t1, text="THE BACK SCREENER'S DEFENDER SINKS TO THE SHORT ROLL")
    t0, t1 = seg(32)
    mv('blitz', 2.4, 4.6, t0, t1, same(CAM_MAIN, t0, t1, 0.96), std('blitz', t0, t1) + [ring('X2', W(32, 'recovers') - 0.2, t1, GOLD, 1.0, True),
       ring('X5', W(32, 'recovers') - 0.2, t1, GOLD, 1.0, True)], sid='06-recover')
    item('caption', S(32) - 0.2, W(32, 'and') - 0.1, text='PASS OVER THE TOP')  # V2 SYS-7
    item('caption', W(32, 'and'), t1, text='THE DEFENSE RECOVERS')
    t0, t1 = seg(33)
    tl = r3(W(33, 'low') - 0.2)
    clip('06-beaten', t0, t1, 'blitz-sr', [(t0, 1.5), (tl, bs['p_short_c'] + 0.4), (t1 - 0.2, bs['shot_in'] + 0.2)], same(CAM_MAIN, t0, t1, 0.96),
         std('blitz-sr', t0, t1) + [ring('O5', S(33), tl, RED, 1.0, True), ring('X4', tl, t1, RED, 1.0, True), ring('O4', W(33, 'corner') - 0.2, t1, RED, 1.0, True)],
         [pin('O5', 'SHORT ROLL', S(33), tl + 0.5, 'red', 26), {**pin('X4', 'STEPS UP', tl, t1, 'red', 26), 'z': 0.0, 'dy': 78}])
    item('caption', S(33) - 0.15, tl - 0.1, text='A QUICK SHORT-ROLL PASS BEATS IT', tone='red')  # V2 SYS-7
    item('caption', tl, t1, text='THE LOW MAN STEPS UP · THE CORNER OPENS', tone='red')

    # =========================================================================================== 07 LOW MAN
    chapter(7, 34, 'THE LOW MAN', 'Protect the rim. Recover.')
    t0, t1 = seg(34)
    mv('lowman', 0.7, 1.9, t0, t1, same(CAM_MAIN, t0, t1, 0.95), std('lowman', t0, t1) + [ring('X1', S(34), t1, WHITE, 0.95), ring('X5', S(34), t1, WHITE, 0.95),
       ring('X4', W(34, 'low') - 0.2, t1, GOLD, 1.05, True)], calls=False, sid='07-in')
    item('caption', S(34), W(34, 'low') - 0.1, text='FIRST DEFENDERS ARE OCCUPIED', tone='white')  # V2 SYS-7
    item('caption', W(34, 'low'), t1, text='LOW MAN PROTECTS THE BASKET')  # V2 SYS-7
    t0, t1 = seg(35)
    clip('07-leave', t0, t1, 'lowman', [(t0, 1.55), (t1, 2.35)], same(CAM_PAINT, t0, t1, 0.93),
         std('lowman', t0, t1) + [ring('X4', S(35), t1, GOLD, 1.05, True), proute('X4', 1.7, 3.0, 1.55, 2.35), ring('O5', S(35), t1, WHITE, 0.95)])
    item('badge', t0 + 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(35), W(35, 'not') - 0.1, text='HE LEAVES AS THE ROLLER TURNS')  # V2 SYS-7
    item('caption', W(35, 'not'), t1, text='NOT AFTER THE CATCH', tone='white')
    t0, t1 = seg(36)
    mv('lowman', 2.1, 3.3, t0, t1, same(CAM_PAINT, t0, t1, 0.9), std('lowman', t0, t1) + [ring('X4', S(36), t1, GOLD, 1.05, True),
       glow(-0.6, 3.5, W(36, 'outside') - 0.3, t1, 1.0)],
       [{**pin('X4', 'OUTSIDE THE RESTRICTED AREA', W(36, 'outside') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='07-meet')
    item('caption', S(36), t1, text='HE MEETS THE ROLLER EARLY')
    t0, t1 = seg(37)
    mv('lowman', 3.2, lm['closeout'] + 1.1, t0, t1, same(CAM_L, t0, t1, 0.94), std('lowman', t0, t1) + [ring('X4', S(37), t1, GOLD, 1.05, True),
       proute('X4', 3.35, lm['closeout'] + 1.1, 3.2, lm['closeout'] + 1.1)],
       [{**pin('X4', 'CONTROLLED CLOSEOUT', W(37, 'controlled') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='07-recover')
    item('caption', S(37), t1, text='THEN HE RECOVERS TO HIS SHOOTER')
    t0, t1 = seg(38)
    fx = 3.2
    x2, x4, o4, o2 = pos('lowman', 'X2', fx), pos('lowman', 'X4', fx), pos('lowman', 'O4', fx), pos('lowman', 'O2', fx)
    tc = r3(W(38, 'corner') - 0.3)
    tn = r3(W(38, 'next') - 0.3)
    clip('07-xout', t0, t1, 'lowman', [(t0, fx - 0.3), (t0 + 0.6, fx), (t1, fx + 0.0002)], [key(t0, CAM_LP), key(t1, push(CAM_LP, 0.95), 'linear')],
         markers(t0, t1) + [ring('X2', tc - 0.2, t1, GOLD, 1.0, True), ring('X4', tn - 0.2, t1, GOLD, 1.0, True),
                            path([x2, ((x2[0] + o4[0]) / 2 + 0.6, (x2[1] + o4[1]) / 2), (o4[0] + 0.7, o4[1] + 0.5)], tc, t1, GOLD, 'X2', True),
                            path([x4, ((x4[0] + o2[0]) / 2 - 0.5, (x4[1] + o2[1]) / 2), (o2[0] + 0.3, o2[1] - 0.7)], tn, t1, GOLD, 'X4', True)], calls=False)
    item('badge', t0 + 0.1, t1, text='FREEZE', tone='white')
    item('point', W(38, 'X-out') - 0.3, t1 + 0.1, heading='X-out', items=[
        {'text': 'The high helper takes the corner', 'at': r3(tc)}, {'text': 'The low man: next pass', 'at': r3(W(38, 'low') - 0.3), 'tone': 'white'}])  # V2 SYS-7

    # =========================================================================================== 08 SECONDARY ACTIONS
    chapter(8, 39, 'SECONDARY ACTIONS', 'The offense adjusts.')
    t0, t1 = seg(39)
    mv('slip', 0.0, 0.5, t0, t1, same(CAM_TOP, t0, t1), markers(t0, t1), calls=False, sid='08-in')
    item('caption', S(39), t1, text='A GOOD OFFENSE ADJUSTS', tone='white')
    t0, t1 = seg(40)
    mv('slip', 0.4, 3.4, t0, t1, same(CAM_PAINT, t0, t1, 0.94), markers(t0, t1) + passes('slip', 0, 99, t0, t1)
       + [ring('O5', S(40), t1, RED, 1.0, True), ring('X5', W(40, "big's") - 0.2, t1, GOLD, 1.0, True), cov('X5', 'O5', W(40, 'stays') - 0.2, t1, GOLD)],
       [pin('O5', 'SLIP', W(40, 'slip') - 0.2, t1, 'red', 26)], sid='08-slip')
    item('name', S(40), t1, text='THE SLIP', sub="the big's defender, already low, stays with him", kicker='SECONDARY 1', tone='white')
    t0, t1 = seg(41)
    mv('delay', 2.3, 4.6, t0, t1, same(CAM_PAINT, t0, t1, 0.94), std('delay', t0, t1) + [ring('X5', W(41, 'step') - 0.2, t1, GOLD, 1.0, True),
       ring('O2', S(41), W(41, 'talk'), RED, 1.0, True)], [{**pin('X5', 'STEPS AROUND', W(41, 'step') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}],
       sid='08-late')
    item('name', S(41), t1, text='A LATE BACK SCREEN', sub='talk · step around it · no contact, no advantage', kicker='SECONDARY 2', tone='white')
    t0, t1 = seg(42)
    mv('blitz', 1.3, 2.75, t0, t1, same(CAM_TOP, t0, t1, 0.94), std('blitz', t0, t1) + [ring('X2', S(42), t1, GOLD, 1.0, True),
       ftext('FREE-THROW LINE', 0.0, 5.3, W(42, 'free-throw') - 0.2, t1, 0.5, GOLD)], calls=False, sid='08-short')
    item('name', S(42), t1, text='THE SHORT ROLL', sub='meet him at the free-throw line, before he turns', kicker='SECONDARY 3', tone='white')
    t0, t1 = seg(43)
    mv('front', 2.4, 4.6, t0, t1, same(CAM_PAINT, t0, t1, 0.94), std('front', t0, t1) + [cov('X2', 'O5', S(43), t1, RED),
       ring('X2', W(43, 'front') - 0.2, t1, GOLD, 1.0, True), ring('X5', W(43, 'help') - 0.2, t1, GOLD, 1.0, True)],
       [{**pin('X2', 'FRONT', W(43, 'front') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}, pin('X5', 'HELP FROM THE TOP', W(43, 'help') - 0.2, t1, 'gold', 26)],
       calls=False, sid='08-post')
    item('name', S(43), t1, text='A MISMATCH POST-UP', sub='front it · help from the top', kicker='SECONDARY 4', tone='white')
    t0, t1 = seg(44)
    mv('lowman', lm['p_skip'] - 0.2, lm['closeout'] + 1.1, t0, t1, same(CAM_L, t0, t1, 0.94), std('lowman', t0, t1) + [ring('X4', S(44), t1, GOLD, 1.05, True)],
       [{**pin('X4', 'UNDER CONTROL', W(44, 'close') - 0.2, t1, 'gold', 26), 'z': 0.0, 'dy': 78}], sid='08-extra')
    item('name', S(44), t1, text='THE EXTRA PASS', sub='sprint · close out under control', kicker='SECONDARY 5', tone='white')

    # =========================================================================================== 09 COMMON MISTAKES
    chapter(9, 45, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(45, 'problem', 0.3, 'drop', 0.2, 'NO COMMUNICATION: THE BACK SCREEN SURPRISES THE BIG', 'CALL IT EARLY · THE DROP IS ALREADY LOW', ['X5'], ['X2', 'X5'], CAM_PAINT),
            (47, 'tworoll', 1.0, 'swback', 1.0, 'TWO DEFENDERS ON THE ROLLER · THE SHOOTER IS ALONE', 'ONE TAKES THE ROLL · ONE STAYS WITH THE POP', ['X2', 'X5'], ['X2', 'X5'], CAM_MAIN),
            (49, 'notag', 1.0, 'blitz', 1.0, 'AFTER THE HEDGE, NOBODY TAGS THE ROLLER', 'TAG UNTIL THE BIG RECOVERS', ['X2'], ['X2'], CAM_MAIN),
            (51, 'forget', 1.3, 'drop', 1.6, 'THE CORNER DEFENDER HELPS TOO FAR', 'ONE STEP TO HELP · THEN BACK TO THE CORNER', ['X3'], ['X3'], CAM_R),
            (53, 'badswitch', 0.6, 'swback', 0.8, 'BOTH DEFENDERS JUMP TO THE SHOOTER', 'THE CALL DECIDES · ONE OUT, ONE IN', ['X2', 'X5'], ['X2', 'X5'], CAM_PAINT),
            (55, 'late', 0.4, 'lowman', 1.2, 'LATE WEAK-SIDE HELP · THE ROLLER IS AT THE RIM', 'THE LOW MAN LEAVES EARLY', ['X4'], ['X4'], CAM_MAIN),  # V2 SYS-3: wider frame (caption cover)
            (57, 'fly', 3.3, 'lowman', 3.3, 'UNCONTROLLED CLOSEOUT · ONE FAKE, HE DRIVES PAST', 'SHORT STEPS · HIGH HANDS · STAY IN FRONT', ['X4'], ['X4'], CAM_L)]
    for n, (k, bad, pb, good, pg, tbad, tgood, rb, rg, camm) in enumerate(MIST):
        for kk_, play, p0, kind in [(k, bad, pb, 'mistake'), (k + 1, good, pg, 'correct')]:
            t0, t1 = seg(kk_)
            DG = DUR[play]
            red = kind == 'mistake'
            ov = std(play, t0, t1) + [ring(p, S(kk_), t1, RED if red else GOLD, 1.0, True) for p in (rb if red else rg)]
            cm = camm if red or play != 'swback' else {id(CAM_MAIN): CAM_MAIN_Y, id(CAM_PAINT): CAM_PAINT_Y}.get(id(camm), camm)  # V2 SYS-9
            clip(f'09-{n + 1}{"a" if red else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.15, DG)], same(cm, t0, t1), ov)
            va = max(t0 + 0.1, S(kk_) - 0.3)
            if red:
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk_), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk_), va + 0.35), t1, text=tgood)

    # =========================================================================================== 10 CHOOSING
    chapter(10, 59, 'CHOOSING A COVERAGE', 'No coverage is always right.')
    t0 = seg(59)[0]
    cut['c10b'] = r3(S(64) - 0.25)
    t1 = cut['c10b']
    clip('10-table', t0, t1, 'swall', [(t0, 0.3), (t1, 0.3001)], [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), calls=False)
    ts = r3(Ee(59) + 0.2)
    item('table', ts, t1 + 0.3, heading='WHICH COVERAGE?', cols=[{'text': 'USE IT WITH', 'at': ts}, {'text': 'AGAINST', 'at': ts},
                                                              {'text': 'THE RISK', 'at': ts}],
         rows=[{'label': 'DROP', 'at': r3(W(60, 'Drop') - 0.1), 'cells': ['A rim protector', 'A weak pull-up shooter', 'The pull-up jumper']},
               {'label': 'SWITCH THE BACK SCREEN', 'at': r3(W(61, 'Switch') - 0.1), 'cells': ['Similar sizes', 'A roll-and-pop pair', 'A small defender on the roller']},
               {'label': 'SWITCH EVERYTHING', 'at': r3(W(62, 'Switch') - 0.1), 'cells': ['Versatile defenders who talk', 'Spacing and screening', 'Mismatches · one missed call']},
               {'label': 'HEDGE / BLITZ', 'at': r3(W(63, 'Hedge') - 0.1), 'cells': ['Sharp rotations', 'A dangerous ball handler', 'The short roll · 4 v 3']}])
    t0, t1 = t1, seg(64)[1]
    mv('drop', 0.3, 2.4, t0, t1, same(CAM_LEFT, t0, t1, 0.96), std('drop', t0, t1), calls=False, sid='10-weigh')
    item('point', S(64) - 0.1, t1 + 0.1, heading='Weigh', side='left', items=[
        {'text': 'The shooters', 'at': r3(W(64, 'shooters') - 0.05)}, {'text': 'The roller', 'at': r3(W(64, 'roller') - 0.05)},
        {'text': 'The spacing', 'at': r3(W(64, 'spacing') - 0.05)}, {'text': 'Your communication', 'at': r3(W(64, 'communication') - 0.05)}])
    item('caption', W(64, 'No') - 0.1, t1, text='NO COVERAGE IS ALWAYS RIGHT')

    # =========================================================================================== 11 GAME SITUATIONS
    chapter(11, 65, 'COMPLETE GAME SITUATIONS', 'Four possessions. Then the replays.')
    t0, t1 = seg(65)
    mv('g1', 0.0, 0.0001, t0, t1, same(CAM_GAMEM, t0, t1, 0.99), markers(t0, t1), calls=False, sid='11-in')
    item('caption', S(65), t1, text='FOUR POSSESSIONS · GAME SPEED')
    GAMES = [(66, 'g1', 'DROP', 'roll and pop covered · a contested pull-up', 0.6, g1['shot_in'] + 0.2, 'gold',
              lambda fr, to: [ring('X5', fr, to, GOLD, 1.0, True), cov('X2', 'O2', fr, to, GOLD), ring('O1', fr, to, WHITE, 0.95)],
              lambda fr, to: [{**pin('O1', 'CONTESTED', None, None, 'white', 26), 'pfrom': g1['pullup'] - 0.2, 'pto': g1['shot_in']}],
              'THE DROP IS LOW · THE SHOOTER IS ATTACHED · ONLY A CONTESTED PULL-UP'),
             (67, 'g2', 'SWITCH EVERYTHING', 'every call made · no advantage', 0.4, g2['p_pop_c'] + 0.6, 'gold',
              lambda fr, to: [cov('X5', 'O1', fr, to, GOLD), cov('X2', 'O5', fr, to, GOLD), cov('X1', 'O2', fr, to, GOLD)],
              lambda fr, to: [],
              'TWO SWITCHES · BOTH CALLED · NOBODY IS OPEN'),
             (68, 'g3', 'BLITZ', 'a quick short roll · the corner three is open', 1.0, g3['shot_in'] + 0.2, 'red',
              lambda fr, to: [ring('X1', fr, to, WHITE, 0.95), ring('X5', fr, to, WHITE, 0.95), ring('O4', fr, to, RED, 1.0, True)],
              lambda fr, to: [{**pin('O5', 'SHORT ROLL', None, None, 'red', 26), 'pfrom': g3['p_short'], 'pto': g3['p_corner']},
                              {**pin('X4', 'STEPS UP', None, None, 'red', 26), 'pfrom': g3['stepup'], 'pto': g3['p_corner_c'], 'z': 0.0, 'dy': 78},
                              {**pin('O4', 'OPEN', None, None, 'red', 26), 'pfrom': g3['p_corner_c'], 'pto': g3['shot_in']}],
              'THE OFFENSE BEATS THE BLITZ: SHORT ROLL · STEP UP · CORNER THREE'),
             (69, 'g4', 'BACK-SCREEN SWITCH', 'the roller seals the smaller defender · help is late', 1.3, g4['layup_in'] + 0.2, 'red',
              lambda fr, to: [cov('X2', 'O5', fr, to, RED), ring('X4', fr, to, RED, 1.0, True)],
              lambda fr, to: [{**pin('O5', 'SEAL', None, None, 'red', 26), 'pfrom': g4['seal'] - 0.1, 'pto': g4['p_seal_c']},
                              {**pin('X4', 'LATE', None, None, 'red', 26), 'pfrom': g4['help_late'], 'pto': g4['layup_in'], 'z': 0.0, 'dy': 78}],
              'THE SMALL DEFENDER IS SEALED · THE HELP IS LATE · LAYUP')]
    for n, (k, play, label, sub, r0, r1, tone, ovf, scf, cap) in enumerate(GAMES):
        t0, t1 = seg(k)
        DG = DUR[play]
        tg = r3(t0 + DG + 0.4)           # game speed, then a short hold on the finish
        clip(f'11-g{n + 1}', t0, tg, play, [(t0, 0.0), (t0 + DG, DG)], same(CAM_GAMEM, t0, tg, 0.97), std(play, t0, tg))
        item('name', max(t0 + 0.2, S(k) - 0.2), min(tg, Ee(k) + 0.6), text=label, sub=sub, kicker=f'POSSESSION {n + 1}', tone=tone)
        item('badge', t0 + 0.1, tg, text='GAME SPEED', tone='white')
        clip(f'11-g{n + 1}r', tg, t1, play, [(tg, r0), (t1 - 0.4, r1)], [key(tg, push(CAM_GAMEM, 0.9)), key(t1, push(CAM_GAMEM, 0.84), 'linear')],
             std(play, tg, t1) + ovf(tg + 0.2, t1), scf(tg, t1))
        item('badge', tg + 0.1, t1, text='REPLAY · SLOW MOTION', tone='white')
        item('caption', tg + 0.4, t1, text=cap, tone='red' if tone == 'red' else 'gold')

    # summary + outro
    t0 = seg(70)[0]
    cut['outro'] = r3(S(71) - 0.35)
    t1 = cut['outro']
    clip('11-sum', t0, t1, 'g2', [(t0, DUR['g2']), (t1, DUR['g2'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1), calls=False)
    item('summary', t0 + 0.1, t1 + 0.4, heading='DEFENDING THE SPAIN PICK AND ROLL', items=[
        {'text': 'RECOGNIZE IT EARLY', 'at': r3(W(70, 'Recognize') - 0.1)}, {'text': 'TALK · EVERY SCREEN CALLED', 'at': r3(W(70, 'Talk') - 0.1)},
        {'text': 'ONE COVERAGE ALL FIVE KNOW', 'at': r3(W(70, 'Choose') - 0.1)}, {'text': 'PROTECT THE RIM', 'at': r3(W(70, 'Protect') - 0.1)},
        {'text': 'RECOVER TO SHOOTERS', 'at': r3(W(70, 'recover') - 0.1)}, {'text': 'DEFEND IT TOGETHER', 'at': r3(W(70, 'defend') - 0.1)}])
    clip('11-end', t1, END, 'g2', [(t1, DUR['g2']), (END, DUR['g2'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)], calls=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch11'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs], end=r3(cut['outro']))

    # SYS-7 (V2, 13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short
    # one keeps its 'from' (voice anchor) and is held longer, up to the next caption. What still cannot be read is reported.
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
            nxc = min([o['from'] + 0.2 for o in learn if o['type'] in ('chapter', 'diagram', 'summary', 'outro', 'table') and o['from'] > c['from']] or [need])
            c['to'] = r3(max(c['to'], min(need, nx['from'] if nx else need, nxc)))
            if c['to'] < need - 0.05:
                print(f"SYS-7 short point panel {c['from']:.2f} '{c['heading']}': last item {c['to'] - max(i['at'] for i in c['items']):.2f}s", file=sys.stderr)

    ep = {'id': 'e2al-044-defending-spain-pick-and-roll', 'title': 'E2A LEARN 044 - Defending the Spain Pick and Roll', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Introduction', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'R': CAM_R, 'L': CAM_L, 'TOP': CAM_TOP, 'PAINT': CAM_PAINT, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al044.fit.words.json'))
    ap.add_argument('--voice', default='e2al044/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    # SYS-3 (V2, 13 Dec 2026): a caption never covers the ball or the ball carrier (bottom strip -> top, else fail)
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
