#!/usr/bin/env python3
"""E2A LEARN 033 - How to Attack a Box-and-One Defense (E2AL-033). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-033 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al033.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/boxone.py, the shared E2AL-032 box-and-one kit).

  python3 learn/episodes/E2AL-033/_gen-e2al033.py --voice e2al033/mix.final.wav --out /tmp/e2al33/props.json [--meta M.json]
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
PL = {k.replace('e2al33-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Recognizing the defensive system', 'Attacking the four-player zone', 'The targeted player as a decoy',
            'The targeted player as a screener', 'High-post and high-low actions', 'Strong-side overloads', 'Freeing the targeted scorer',
            'Secondary offensive creators', 'Common mistakes', 'Complete game situations', 'Summary']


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


    FIRST = [0, 3, 7, 14, 19, 24, 30, 34, 40, 44, 56, 63]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    CAM_R = cam((-1.6, 7.3, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))
    CAM_RL = cam((-1.6, 7.3, -0.1, 10.0), pitch=40, safe=(0.36, 0.05, 0.13, 0.15))      # right side + left panel
    CAM_L = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))
    CAM_LP = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.36, 0.13, 0.15))
    CAM_MID = cam((-4.6, 4.6, 0.2, 9.6), pitch=42, safe=(0.05, 0.05, 0.13, 0.15))
    CAM_GAME = {**CAM_MAIN, 'yaw': -16, 'pitch': 30, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def screens(play, fr, to):
        out = []
        for s in PL[play]['learnMeta']['screens']:
            if s['kind'] == 'off-ball':
                out.append(scr(s['screener'], pfrom=s['t_set'], pto=s['t_off']))
        return out

    BOXL = [('X2', 'X3'), ('X3', 'X5'), ('X5', 'X4'), ('X4', 'X2')]

    def boxl(fr, to):
        return [cov(a, b, fr, to, WHITE) for a, b in BOXL]

    def tgt(fr, to):
        return [ring('O2', fr, to, GOLD, 0.95)]

    def std(play, t0, t1, box=True, target=True):
        return (markers(t0, t1) + screens(play, t0, t1) + passes(play, 0, 99, t0, t1) + (boxl(t0, t1) if box else [])
                + (tgt(t0, t1) if target else []))

    def sh(k, play, p0, p1, cam_=None, ov=(), sc=(), k1=None, sid=None, box=True, target=True, base=True):
        """lines k..k1 show `play` from p0 to p1 (capped at real speed: the play lags, never speeds up)"""
        t0 = seg(k)[0]
        t1 = seg(k1 if k1 is not None else k)[1]
        c = cam_ or CAM_MAIN
        o = (std(play, t0, t1, box, target) if base else []) + list(ov)
        return clip(sid or f'{k:02d}-{play}', t0, t1, play, [(t0, p0), (t1, p1)], same(c, t0, t1), o, list(sc))

    def cap(k, text, tone=None, fr=None, to=None):
        item('caption', fr if fr is not None else S(k), to if to is not None else seg(k)[1], text=text, **({'tone': tone} if tone else {}))

    mm = {k.replace('e2al33-', ''): v for k, v in M.items()} if False else M

    # =========================================================================================== 01 INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK', 'A BOX-AND-ONE'],
         sub='Four in a box, one chaser: make the defense pay for every player it ignores.', code='E2AL-033')
    chapter(1, 0, 'HOW TO ATTACK A BOX-AND-ONE', 'One chaser. Four in a box.')
    t0, t1 = 0.0, seg(1)[1]
    clip('01-recog', t0, t1, 'recog', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, M['recog']['through'])],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_MAIN)],
         std('recog', S(0) - 0.4, t1) + [proute('X1', 0.0, M['recog']['through'], 1.0, M['recog']['through'], WHITE, True)],
         [pin('O2', 'YOUR BEST SCORER', W(0, 'scorer') - 0.1, W(0, 'other') - 0.1, 'gold'), pin('X1', 'CHASER', W(0, 'follows'), t1, 'white')])
    item('caption', W(0, 'other'), seg(0)[1], text='THE OTHER FOUR PLAY ZONE')
    item('point', W(1, 'take') - 0.3, t1 + 0.1, heading='The box-and-one', items=[
        {'text': 'Take one player away', 'at': r3(W(1, 'take') - 0.05)}, {'text': 'Make the other four beat it', 'at': r3(W(1, 'other') - 0.05), 'tone': 'white'}])
    sh(2, 'decoy-weak', 6.9, M['decoy-weak']['shot_in'] + 0.4, CAM_MAIN)
    cap(2, "DON'T FORCE IT TO YOUR STAR", None, S(2), W(2, 'Make') - 0.1)
    cap(2, 'MAKE THE DEFENSE PAY FOR EVERY PLAYER IT IGNORES', None, W(2, 'Make'))

    # =========================================================================================== 02 RECOGNIZE
    chapter(2, 3, 'RECOGNIZING THE DEFENSE', 'Watch the scorer and his defender.')
    mr = M['recog']
    sh(3, 'recog', 0.0, 0.9, CAM_MAIN, [ring('X1', S(3), seg(3)[1], WHITE, 1.0, True)], [pin('O2', 'TARGET', S(3), seg(3)[1], 'gold'), pin('X1', 'HIS DEFENDER', W(3, 'defender') - 0.3, seg(3)[1], 'white')])
    t0, t1 = seg(4)
    clip('02-test', t0, t1, 'recog', [(t0, 0.9), (t1, mr['through'] + 0.2)], same(CAM_MAIN, t0, t1),
         std('recog', t0, t1) + [proute('O2', 1.0, mr['through'], 0.9, mr['through'], GOLD), proute('X1', 1.0, mr['through'], 0.9, mr['through'], WHITE, True)],
         [pin('X1', 'FOLLOWS HIM ALL THE WAY', W(4, 'follows') - 0.2, t1, 'white')])
    item('caption', S(4), W(4, 'If') - 0.1, text='THE THROUGH-CUT TEST')   # V2 SYS-7: shorter (1.55 s on screen)
    item('caption', W(4, 'If'), t1, text='ONLY HIS MAN FOLLOWS · THE OTHER FOUR STAY = BOX-AND-ONE')
    sh(5, 'gaps', 0.0, 0.6, CAM_PANEL, [band(['X2', 'X3', 'X4', 'X5'], S(5), seg(5)[1], WHITE, 0.16)],
       [pin('X1', 'CHASER', W(5, 'chaser') - 0.2, seg(5)[1], 'white')])
    item('point', S(5) - 0.2, seg(5)[1] + 0.1, heading='Two defenses in one', items=[
        {'text': 'Four in a box: two up, two low', 'at': r3(S(5))}, {'text': 'One chaser: denies every catch', 'at': r3(W(5, 'chaser') - 0.05), 'tone': 'white'}])
    sh(6, 'gaps', 0.6, 3.0, CAM_MAIN, [band(['O1', 'O3', 'O4', 'O5'], W(6, 'four') - 0.2, seg(6)[1], GOLD, 0.16),
                                        band(['X2', 'X3', 'X4', 'X5'], W(6, 'four') - 0.2, seg(6)[1], WHITE, 0.14)])
    cap(6, "DON'T FORCE IT TO HIM", None, S(6), W(6, 'It') - 0.1)
    cap(6, 'IT HAS BECOME 4 V 4 · INSIDE A ZONE', None, W(6, 'It'))

    # =========================================================================================== 03 FOUR-PLAYER ZONE
    chapter(3, 7, 'ATTACKING THE FOUR-PLAYER ZONE', 'Stand in the gaps.')
    gp = lambda fr, to: [space(0.0, 5.0, fr, to, 0.85), space(4.25, 0.95, fr, to, 0.8), space(-6.6, 1.3, fr, to, 0.85), space(0.0, 8.9, fr, to, 0.8)]
    sh(7, 'gaps', 0.0, 0.3, CAM_MAIN, gp(W(7, 'gaps') - 0.2, seg(7)[1]))
    cap(7, 'A BOX HAS GAPS · STAND IN THEM')
    sh(8, 'gaps', 0.3, 0.5, CAM_MAIN, [ring('O4', S(8), seg(8)[1], GOLD, 1.0, True), space(0.0, 5.0, S(8), seg(8)[1], 0.85)], [pin('O4', 'HIGH POST', S(8), seg(8)[1], 'gold')])
    sh(9, 'gaps', 0.5, 0.7, CAM_MAIN, [ring('O5', S(9), seg(9)[1], GOLD, 1.0, True), ring('X5', S(9), seg(9)[1], WHITE, 0.9)], [pin('O5', 'SHORT CORNER', S(9), seg(9)[1], 'gold')])
    sh(10, 'gaps', 0.7, 0.9, CAM_MAIN, [ring('O3', S(10), seg(10)[1], GOLD, 1.0, True)], [pin('O3', 'CORNER', S(10), seg(10)[1], 'gold')])
    sh(11, 'gaps', 0.9, 1.1, CAM_MAIN, [], [pin('O4', 'ONE HIGH', S(11), seg(11)[1], 'gold'), pin('O5', 'ONE LOW', W(11, 'low') - 0.1, seg(11)[1], 'gold')])
    cap(11, 'NEVER TWO PLAYERS IN THE SAME GAP', None, W(11, 'never') - 0.1)
    mg = M['gaps']
    sh(12, 'gaps', 1.1, mg['p_hp_c'] - 0.2, CAM_MAIN)
    cap(12, 'REVERSE THE BALL · EVERY PASS MOVES THE BOX')
    sh(13, 'gaps', mg['p_hp_c'] - 0.2, DUR['gaps'], CAM_MAIN, [space(0.0, 5.15, S(13), seg(13)[1], 0.9)])
    cap(13, 'UNTIL THE SCORER IS INVOLVED: 4 ON 4 VS A ZONE')

    # =========================================================================================== 04 DECOY
    chapter(4, 14, 'THE TARGETED PLAYER AS A DECOY', 'Hurt the defense without the ball.')
    md = M['decoy-weak']
    sh(14, 'decoy-weak', 0.0, 0.8, CAM_MAIN, [ring('X1', S(14), seg(14)[1], WHITE, 0.95)])
    sh(15, 'decoy-weak', 0.8, md['cleared'], CAM_MAIN, [proute('O2', 0.8, md['cleared'], 0.8, md['cleared'], GOLD), proute('X1', 0.8, md['cleared'], 0.8, md['cleared'], WHITE, True)],
       [pin('X1', 'HAS TO GO WITH HIM', W(15, 'chaser') - 0.2, seg(15)[1], 'white')])
    cap(15, 'WEAK-SIDE RELOCATION · THE CHASER GOES TOO')
    mb = M['decoy-base']
    sh(16, 'decoy-base', 0.6, mb['ran'] + 0.2, CAM_MAIN, [proute('O2', 0.9, mb['ran'], 0.9, mb['ran'], GOLD), proute('X1', 0.9, mb['ran'], 0.9, mb['ran'], WHITE, True)])
    cap(16, 'BASELINE RUN · THE CHASER RUNS THROUGH THE LOW DEFENDERS')
    sh(17, 'decoy-weak', md['cleared'] - 0.9, md['shot_in'] + 0.3, CAM_R, [band(['O1', 'O3', 'O4', 'O5'], S(17), seg(17)[1], GOLD, 0.14)])
    cap(17, 'THE BALL SIDE HAS MORE ROOM')
    sh(18, 'decoy-base', mb['ran'] - 0.3, mb['shot_in'] + 0.4, CAM_MAIN)
    cap(18, 'PURPOSEFUL MOVEMENT > DEMANDING THE BALL', None, S(18), W(18, 'Every') - 0.1)
    cap(18, 'EVERY CUT DRAGS A DEFENDER AWAY', None, W(18, 'Every'))

    # =========================================================================================== 05 SCREENER
    chapter(5, 19, 'THE TARGETED PLAYER AS A SCREENER', 'Make the chaser decide.')
    ms_ = M['scr-stay']
    sh(19, 'scr-stay', 0.0, 1.2, CAM_R)
    sh(20, 'scr-stay', 1.2, ms_['hit'] + 0.3, push(CAM_R, 0.86), [ring('X3', W(20, 'still') - 0.3, seg(20)[1], WHITE, 0.95)])
    item('badge', S(20) - 0.1, seg(20)[1], text='SLOW MOTION', tone='white')
    item('point', S(20) - 0.3, seg(20)[1] + 0.1, heading='A legal screen', side='left', items=[
        {'text': 'Feet wide', 'at': r3(W(20, 'feet') - 0.05)}, {'text': 'Arms in', 'at': r3(W(20, 'arms') - 0.05)},
        {'text': 'Still before contact', 'at': r3(W(20, 'still') - 0.05)}])
    mh = M['scr-help']
    sh(21, 'scr-help', 1.6, mh['shot_in'] + 0.3, CAM_R, [ring('X1', W(21, 'helps') - 0.2, seg(21)[1], RED, 1.0, True)],
       [pin('O2', 'POPS OPEN', W(21, 'pops') - 0.2, seg(21)[1], 'gold')])
    item('verdict', S(21) - 0.2, seg(21)[1], kind='correct', label='READ 1: THE CHASER HELPS', hold=1.3)
    sh(22, 'scr-stay', 1.6, ms_['shot_in'] + 0.3, CAM_R, [ring('X3', W(22, 'zone') - 0.2, seg(22)[1], RED, 1.0, True)],
       [pin('O3', 'THE GAP OPENS', W(22, 'gap') - 0.2, seg(22)[1], 'gold')])
    item('verdict', S(22) - 0.2, seg(22)[1], kind='correct', label='READ 2: HE STAYS ATTACHED', hold=1.3)
    mw = M['scr-swap']
    sh(23, 'scr-swap', 1.2, mw['layup_in'] + 0.3, CAM_R, [proute('O2', mw['slip'], mw['p_slip_c'], mw['slip'], mw['layup'], GOLD)],
       [pin('O2', 'SLIP', W(23, 'slips') - 0.2, seg(23)[1], 'gold')])
    item('verdict', S(23) - 0.2, seg(23)[1], kind='correct', label='READ 3: THEY EXCHANGE', hold=1.3)

    # =========================================================================================== 06 HIGH POST
    chapter(6, 24, 'HIGH-POST AND HIGH-LOW ACTIONS', 'The softest spot in the box.')
    mp_ = M['hp-shot']
    sh(24, 'hp-shot', 0.0, mp_['p_hp'], CAM_MID, [space(0.0, 5.0, S(24), seg(24)[1], 0.9)])
    sh(25, 'hp-shot', mp_['p_hp'], mp_['p_hp_c'] + 0.6, CAM_MID, [ring('X2', W(25, 'pinch') - 0.3, seg(25)[1], WHITE, 0.95), ring('X3', W(25, 'pinch') - 0.3, seg(25)[1], WHITE, 0.95)],
       [pin('O4', 'FACE UP', W(25, 'face') - 0.2, seg(25)[1], 'gold')])
    sh(26, 'hp-shot', mp_['p_hp_c'] + 0.6, DUR['hp-shot'], CAM_MID)
    item('verdict', S(26) - 0.2, seg(26)[1], kind='correct', label='NOBODY STEPS UP → SHOOT', hold=1.3)
    mq = M['hp-short']
    sh(27, 'hp-short', mq['p_hp_c'] - 0.2, mq['shot_in'] + 0.3, CAM_MID, [ring('X5', S(27), seg(27)[1], RED, 1.0, True)])
    item('verdict', S(27) - 0.2, seg(27)[1], kind='correct', label='LOW STEPS UP → SHORT CORNER', hold=1.3)
    ml = M['hp-highlow']
    sh(28, 'hp-highlow', ml['p_hp_c'] - 0.2, ml['layup_in'] + 0.3, CAM_MID, [ring('X4', S(28), seg(28)[1], RED, 1.0, True), proute('O3', ml['dive'], ml['p_hl_c'], ml['dive'], ml['layup'], GOLD)])
    item('verdict', S(28) - 0.2, seg(28)[1], kind='correct', label='OTHER LOW SLIDES → HIGH-LOW', hold=1.3)
    mk = M['hp-kick']
    sh(29, 'hp-kick', mk['p_hp_c'] - 0.2, mk['shot_in'] + 0.3, CAM_MID, [ring('X2', S(29), seg(29)[1], RED, 1.0, True)])
    item('verdict', S(29) - 0.2, seg(29)[1], kind='correct', label='TOP SINKS → KICK OUT', hold=1.3)

    # =========================================================================================== 07 OVERLOAD
    chapter(7, 30, 'STRONG-SIDE OVERLOADS', 'Wing, corner, short corner.')
    mo = M['overload']
    sh(30, 'overload', 0.0, 0.8, CAM_R, [band(['O3', 'O2', 'O5'], S(30), seg(30)[1], GOLD, 0.16)],
       [pin('O3', 'WING', S(30), seg(30)[1], 'gold'), pin('O2', 'CORNER + CHASER', W(30, 'corner') - 0.1, seg(30)[1], 'gold'), {**pin('O5', 'SHORT CORNER', W(30, 'short') - 0.1, seg(30)[1], 'gold'), 'z': 0.0, 'dy': 78}])
    sh(31, 'overload', 0.8, mo['p_short'], CAM_R, [ring('X5', S(31), seg(31)[1], RED, 1.0, True)])
    cap(31, 'ONE LOW DEFENDER · TWO JOBS · HE HAS TO CHOOSE')
    sh(32, 'overload', mo['p_short'], mo['shot_in'] + 0.4, CAM_R, [ring('X1', S(32), seg(32)[1], WHITE, 0.95)])
    cap(32, 'THE CHASER IS BUSY · THE GAP OPENS FOR A TEAMMATE')
    mv_ = M['overload-rev']
    sh(33, 'overload-rev', mv_['p_wing_c'] - 0.2, mv_['shot_in'] + 0.3, CAM_MAIN)
    cap(33, 'TAKEN AWAY? DON\'T FORCE IT · REVERSE THE BALL')

    # =========================================================================================== 08 FREEING THE SCORER
    chapter(8, 34, 'FREEING THE TARGETED SCORER', 'Earn the touch. Never force it.')
    mt = M['stagger']
    sh(34, 'stagger', 0.0, 1.6, CAM_L)
    sh(35, 'stagger', 1.6, mt['p_stag_c'] + 0.4, CAM_L, [ring('X2', W(35, 'bumps') - 0.4, seg(35)[1], WHITE, 0.95)],
       [pin('X2', 'BUMP + RECOVER', W(35, 'bumps') - 0.2, seg(35)[1], 'white')])
    item('verdict', S(35) - 0.2, seg(35)[1], kind='correct', label='STAGGER SCREENS', hold=1.2)
    mbd = M['backdoor']
    sh(36, 'backdoor', 0.4, mbd['layup_in'] + 0.3, CAM_L, [ring('X4', W(36, 'chaser') , seg(36)[1], RED, 1.0, True)])
    item('verdict', S(36) - 0.2, seg(36)[1], kind='correct', label='BACKDOOR', hold=1.2)
    mc = M['scr-chaser']
    sh(37, 'scr-chaser', 0.8, mc['shot_in'] + 0.3, CAM_R, [ring('X3', W(37, 'decide') - 0.3, seg(37)[1], RED, 1.0, True)])
    item('verdict', S(37) - 0.2, seg(37)[1], kind='correct', label='SCREEN THE CHASER', hold=1.2)
    mre = M['relocate']
    sh(38, 'relocate', 0.5, mre['shot_in'] + 0.3, CAM_R, [proute('O2', mre['reloc'], mre['p_kick_c'], mre['reloc'], mre['p_kick_c'], GOLD)])
    item('verdict', S(38) - 0.2, seg(38)[1], kind='correct', label='RELOCATE AFTER HELP', hold=1.2)
    sh(39, 'stagger', mt['p_stag_c'] - 0.3, DUR['stagger'], CAM_L, [ring('X1', S(39), seg(39)[1], WHITE, 1.0, True)])
    cap(39, 'NOT AUTOMATIC · THE CHASER FIGHTS · READ IT', 'white')

    # =========================================================================================== 09 SECONDARY CREATORS
    chapter(9, 40, 'SECONDARY OFFENSIVE CREATORS', 'The other four must create.')
    mcd = M['creator-drive']
    sh(40, 'creator-drive', 0.0, 0.9, CAM_MAIN, [ring('X1', S(40), seg(40)[1], WHITE, 0.95)])
    sh(41, 'creator-drive', 0.9, mcd['shot_in'] + 0.4, CAM_MAIN, [ring('O1', S(41), W(41, 'kicks'), GOLD, 1.0, True)])
    cap(41, 'DRIVE THE GAP · DRAW TWO · KICK')
    mce = M['creator-elbow']
    sh(42, 'creator-elbow', 0.3, mce['layup_in'] + 0.3, CAM_MID, [proute('O5', mce['bcut'], mce['p_base_c'], mce['bcut'], mce['layup'], GOLD)])
    cap(42, 'THE BIG AT THE ELBOW · BASELINE CUTTER')
    sh(43, 'creator-drive', mcd['p_kick'] - 0.8, DUR['creator-drive'], CAM_MAIN)
    cap(43, 'THREE CREATORS > A DEFENSE BUILT FOR ONE')

    # =========================================================================================== 10 COMMON MISTAKES
    chapter(10, 44, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(44, 'm-force', 0.6, 'FORCING PASSES TO THE SCORER', 'decoy-weak', 3.0, 'MOVE THE BALL · LET HIM MOVE WITHOUT IT'),
            (46, 'm-stand', 1.2, 'FOUR PLAYERS STANDING AND WATCHING', 'gaps', 1.0, 'CUT · SCREEN · FILL THE GAPS'),
            (48, 'm-nohp', 0.3, 'NOBODY IN THE HIGH POST', 'hp-shot', 0.3, 'A PASSER AT THE FREE-THROW LINE'),
            (50, 'm-dribble', 0.4, 'TOO MUCH DRIBBLING', 'creator-drive', 0.6, 'CATCH · LOOK · PASS · DRIBBLE WITH A PURPOSE'),
            (52, 'm-crowd', 0.3, 'THREE PLAYERS INSIDE', 'gaps', 5.5, 'ONE HIGH · ONE LOW · EVERYONE ELSE SPACED'),
            (54, 'm-rush', 0.3, 'A RUSHED SHOT AFTER ONE PASS', 'overload-rev', 0.6, 'REVERSE IT · TAKE THE OPEN SHOT')]
    for n, (k, bad, pb, tbad, good, pg, tgood) in enumerate(MIST):
        for kk, play, p0, kind, text in [(k, bad, pb, 'mistake', tbad), (k + 1, good, pg, 'correct', tgood)]:
            t0, t1 = seg(kk)
            p_end = DUR[play] if kind == 'mistake' else min(DUR[play], p0 + (t1 - t0) + 0.4)
            clip(f'10-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.1, p_end)], same(CAM_MAIN, t0, t1), std(play, t0, t1))
            va = max(t0 + 0.1, S(kk) - 0.3)
            item('verdict', va, t1, kind=kind, label=f'MISTAKE #{n + 1}' if kind == 'mistake' else 'THE RIGHT WAY', hold=1.2)
            item('caption', max(S(kk), va + 0.35), t1, text=text, **({'tone': 'red'} if kind == 'mistake' else {}))

    # =========================================================================================== 11 GAME SITUATIONS
    chapter(11, 56, 'COMPLETE GAME SITUATIONS', 'Game speed, then the analysis.')
    G = [(56, 57, 58, 'game1', 'POSSESSION 1 · THE DECOY'), (59, 59, 60, 'game2', 'POSSESSION 2 · THE SCORER SCREENS'),
         (61, 61, 62, 'game3', 'POSSESSION 3 · PATIENCE')]
    for g, (ka, kb, kr, play, title) in enumerate(G):
        t0, t1 = seg(ka)[0], seg(kb)[1]
        pe = min(DUR[play], M[play].get('shot_in', M[play].get('layup_in', DUR[play])) + 0.5)
        clip(f'11-g{g + 1}', t0, t1, play, [(t0, 0.0), (t1, pe)], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.97), 'linear')], markers(t0, t1))
        item('badge', t0 + 0.1, t1, text='GAME SPEED', tone='white')
        item('caption', t0 + 0.3, t1, text=title)
    m1, m2, m3 = M['game1'], M['game2'], M['game3']
    t0, t1 = seg(58)
    clip('11-r1', t0, t1, 'game1', [(t0, m1['p_hp'] - 2.2), (W(58, 'High-post') - 0.2, m1['p_hp'] - 0.3), (t1, m1['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('game1', t0, t1) + [ring('X5', W(58, 'low') - 0.2, t1, RED, 1.0, True)], [pin('X1', 'FOLLOWS', S(58), W(58, 'High-post'), 'white')])
    item('badge', t0 + 0.1, t1, text='REPLAY', tone='white')
    t0, t1 = seg(60)
    clip('11-r2', t0, t1, 'game2', [(t0, m2['lift'] - 1.0), (t1, m2['shot_in'] + 0.3)], same(CAM_R, t0, t1),
         std('game2', t0, t1) + [ring('X3', W(60, 'bump') - 0.2, t1, RED, 1.0, True)], [pin('X1', 'STAYS ATTACHED', W(60, 'chaser') - 0.1, W(60, 'bump') + 0.4, 'white')])
    item('badge', t0 + 0.1, t1, text='REPLAY', tone='white')
    t0, t1 = seg(62)
    clip('11-r3', t0, t1, 'game3', [(t0, 0.5), (W(62, 'until') - 0.2, m3['go'] - 0.3), (t1, m3['shot_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('game3', t0, t1) + [ring('X1', W(62, 'caught') - 0.3, t1, RED, 1.0, True)])
    item('badge', t0 + 0.1, t1, text='REPLAY', tone='white')
    item('caption', S(62), W(62, 'until') - 0.1, text='REVERSAL · DRIVE · KICK · THE BOX SHIFTS EVERY TIME')
    item('caption', W(62, 'until'), t1, text='THE CHASER IS CAUGHT ON A SCREEN · THE SCORER IS OPEN')

    # =========================================================================================== 12 SUMMARY + OUTRO
    chapter(12, 63, 'SUMMARY', 'Attack the four. Use the one.')
    t0 = cut['ch12']
    cut['outro'] = r3(S(64) - 0.35)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'gaps', [(t0, DUR['gaps']), (t1, DUR['gaps'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1) + boxl(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='ATTACKING THE BOX-AND-ONE', items=[
        {'text': 'RECOGNIZE IT', 'at': r3(W(63, 'Recognize') - 0.1)}, {'text': 'ATTACK THE FOUR-MAN ZONE', 'at': r3(W(63, 'Attack') - 0.1)},
        {'text': 'THE SCORER MOVES AND SCREENS', 'at': r3(W(63, 'Use') - 0.1)}, {'text': 'OWN THE HIGH POST', 'at': r3(W(63, 'Own') - 0.1)},
        {'text': 'LET EVERYONE CREATE', 'at': r3(W(63, 'let') - 0.1)}])
    clip('12-end', t1, END, 'gaps', [(t1, DUR['gaps']), (END, DUR['gaps'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch12'], off='OFFENSE 1–5 · 2 = TARGET', **{'def': 'X1 CHASER · X2–X5 BOX'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same rule as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short one
    # keeps its 'from' (voice anchor) and is held longer, up to the next caption. Whatever still cannot be read is reported.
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

    ep = {'id': 'e2al-033-attack-box-and-one', 'title': 'E2A LEARN 033 - How to Attack a Box-and-One Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 1, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'R': CAM_R, 'L': CAM_L, 'MID': CAM_MID, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al033.fit.words.json'))
    ap.add_argument('--voice', default='e2al033/voice.wav')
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
