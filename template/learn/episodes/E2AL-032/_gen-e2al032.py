#!/usr/bin/env python3
"""E2A LEARN 032 - The Box-and-One Defense (E2AL-032). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-032 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al032.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/boxone.py on stagger / offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-032/_gen-e2al032.py --voice e2al032/mix.final.wav --out /tmp/e2al32/props.json [--meta M.json]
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
PL = {k.replace('e2al32-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the Box-and-One', 'Individual Responsibilities', 'Defending the Targeted Player', 'Zone Rotations',
            'When the Target Receives the Ball', 'Defending Screening Actions', 'Defensive Vulnerabilities', 'Defensive Rebounding',
            'When to Use the Box-and-One', 'Complete Game Situations']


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
        # E2AL-032: no 'crawl' playback. A long segment slower than 0.42x (and not a labelled slow motion) plays at 0.62x
        # and then freezes on its key frame while the narration explains it
        if sid not in SLOWMO:
            out = [rm[0]]
            for (a, pa), (b, pb) in zip(rm, rm[1:]):
                v = (pb - pa) / (b - a)
                if 0.12 < v < 0.42 and b - a > 1.8:
                    m_ = a + (pb - pa) / 0.62
                    out += [[m_, pb], [b, pb + 0.0001]]
                else:
                    out.append([b, pb])
            rm = out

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

    SLOWMO = {'03-deny', '06-off', '08-box', '03-contest'}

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

    FIRST = [0, 4, 9, 14, 20, 25, 29, 36, 39, 41]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else (B(k + 1) if k + 1 < len(L) else END)
        return r3(a), r3(b)

    CAM_R = cam((-1.8, 7.3, -0.1, 10.2), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # the right side (the target's side)
    CAM_RP = cam((-1.8, 7.3, -0.1, 10.2), pitch=40, safe=(0.36, 0.05, 0.13, 0.15))       # right side + panel on the left
    CAM_LO = cam((-7.0, 7.0, -0.3, 8.8), pitch=46, safe=(0.05, 0.05, 0.13, 0.15))        # the low box / rebounding
    CAM_GAME = {**CAM_MAIN, 'yaw': -14, 'pitch': 32, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    # ------------------------------------------------------------------------------------------- box-and-one visuals
    BOXC = [['X2', 'X3'], ['X4', 'X5']]
    links = lambda fr, to, hull=True, op=0.5: {'type': 'zoneLinks', 'chains': BOXC, 'links2': [['X2', 'X4'], ['X3', 'X5']], 'color': WHITE,
                                               'opacity': op, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.06, 'from': fr, 'to': to}
    tether = lambda fr, to, a='X1', b='O2': {'type': 'tether', 'a': a, 'b': b, 'rest': 2.2, 'snap': 4.6, 'from': fr, 'to': to}
    chaser = lambda fr, to, p='X1': {'type': 'lockRing', 'player': p, 'color': GOLD, 'size': 0.95, 'from': fr, 'to': to}
    protect = lambda fr, to: {'type': 'protect', 'ids': ['X4', 'X5'], 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.14, 'from': fr, 'to': to}
    deny = lambda p, x, y, fr, to, color=GOLD: {'type': 'deny', 'player': p, 'toward': E(x, y), 'color': color, 'from': fr, 'to': to}

    def help_routes(play, color=WHITE):
        """the temporary help (bump / show / stunt): out and back, dashed"""
        out = []
        for h in PL[play]['learnMeta']['box']['help']:
            out.append(proute(h['x'], h['t0'] - 0.05, h['t_back'], h['t0'] - 0.1, h['t_back'] + 0.4, color, True))
        return out

    def std(play, t0, t1, box=True, teth=True, ps=True):
        out = markers(t0, t1)
        if box:
            out.append(links(t0, t1))
        if teth:
            out += [tether(t0, t1), chaser(t0, t1)]
        if ps:
            out += passes(play, 0, 99, t0, t1)
        return out

    m = M
    md, ma, mc, mg, mr, mh = m['deny'], m['attach'], m['contest'], m['gamble'], m['rot'], m['rothp']
    mdr, mpo, mo, msw, mbs = m['drive'], m['post'], m['offscreen'], m['switch'], m['ballscreen']
    mov, mbl, mcr, mcz, m1, m2, m3 = m['overload'], m['baseline'], m['creator'], m['crash'], m['g1'], m['g2'], m['g3']

    # =========================================================================================== 01 UNDERSTANDING
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE BOX-AND-ONE', 'DEFENSE'],
         sub='Four defenders guard space. One guards a player.', code='E2AL-032')
    chapter(1, 0, 'UNDERSTANDING THE BOX-AND-ONE', 'Four in a box. One attached.')
    t0, t1 = 0.0, B(1)
    clip('01-hook', t0, t1, 'deny', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, md['p_left_c'] + 0.6)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_MAIN)],
         markers(S(0) - 0.4, t1) + passes('deny', 0, 99, S(0), t1)
         + [ring('O2', S(0), t1, RED, 1.0, True), links(W(0, 'four') - 0.1, t1), tether(W(0, 'fifth') - 0.1, t1), chaser(W(0, 'fifth') - 0.1, t1)],
         [pin('O2', 'THE TARGET', S(0) + 0.2, t1, 'red')])
    t0, t1 = seg(1)
    mv('rot', 0.0, mr['p_wing_c'] + 0.4, t0, t1, same(CAM_MAIN, t0, t1),
       std('rot', t0, t1, box=False, teth=False) + [links(W(1, 'box') - 0.2, t1), chaser(W(1, 'chaser') - 0.2, t1), tether(W(1, 'chaser') - 0.2, t1)]
       + [ring(p, W(1, 'box') - 0.2, W(1, 'chaser') - 0.2, WHITE, 0.9) for p in ('X2', 'X3', 'X4', 'X5')],
       [pin('X1', 'CHASER', W(1, 'chaser') - 0.1, t1, 'gold')], sid='01-what')
    item('caption', S(1), W(1, 'One', 0) - 0.1, text='FOUR DEFENDERS IN A BOX · ZONE')
    item('caption', W(1, 'One', 0), t1, text='ONE CHASER · MAN-TO-MAN ON THE BEST PLAYER')
    t0, t1 = seg(2)
    mv('deny', md['p_left'] - 0.5, md['p_top_c'] + 0.4, t0, t1, same(CAM_PANEL, t0, t1), std('deny', t0, t1) + [ring('O2', S(2), t1, RED, 1.0)], sid='01-goal')
    item('point', W(2, 'take') - 0.3, t1 + 0.1, heading='The goal', items=[
        {'text': 'Take the ball out of his hands', 'at': r3(W(2, 'take') - 0.05)},
        {'text': 'Make the other four beat you', 'at': r3(W(2, 'other') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(3)
    mv('attach', 0.2, ma['p_left'] + 0.6, t0, t1, same(CAM_MAIN, t0, t1), std('attach', t0, t1), sid='01-when')
    item('caption', S(3), W(3, 'for') - 0.1, text='ONE SCORER CARRIES THE OFFENSE')
    item('caption', W(3, 'for'), t1, text='A WHOLE GAME · OR A FEW POSSESSIONS TO CHANGE THE RHYTHM', tone='white')

    # =========================================================================================== 02 RESPONSIBILITIES
    chapter(2, 4, 'INDIVIDUAL RESPONSIBILITIES', 'Every defender has one job.')
    TOPS = [space(-2.1, 6.7, None, None, 0.9, 1.6, 0.0, GOLD), space(2.1, 6.7, None, None, 0.9, 1.6, 0.0, GOLD)]
    LOWS = [space(-2.6, 2.2, None, None, 0.9, 1.6, 0.0, WHITE), space(2.6, 2.2, None, None, 0.9, 1.6, 0.0, WHITE)]
    t0, t1 = seg(4)
    mv('rot', 0.0, 0.3, t0, t1, same(CAM_MAIN, t0, t1), std('rot', t0, t1), sid='02-jobs')
    item('caption', S(4), t1, text='EVERY DEFENDER HAS ONE JOB')
    t0, t1 = seg(5)
    mv('rot', 0.3, mr['p_wing_c'] + 0.5, t0, t1, same(CAM_PANEL, t0, t1),
       std('rot', t0, t1) + [{**o, 'from': S(5) - 0.1, 'to': t1} for o in TOPS] + [ring('X2', S(5), t1, GOLD, 1.0), ring('X3', S(5), t1, GOLD, 1.0)],
       [pin('X2', 'TOP', S(5), t1, 'gold'), pin('X3', 'TOP', S(5), t1, 'gold')], sid='02-tops')
    item('point', W(5, 'stop') - 0.3, t1 + 0.1, heading='The two top defenders', items=[
        {'text': 'The top and the wings', 'at': r3(W(5, 'top', 0) - 0.05)}, {'text': 'Stop the drive', 'at': r3(W(5, 'stop') - 0.05)},
        {'text': 'Contest the shot', 'at': r3(W(5, 'contest') - 0.05)}])
    t0, t1 = seg(6)
    mv('rot', mr['p_corner'] - 0.4, mr['p_corner_c'] + 0.6, t0, t1, same(CAM_PANEL, t0, t1),
       std('rot', t0, t1) + [{**o, 'from': S(6) - 0.1, 'to': t1} for o in LOWS] + [protect(W(6, 'protect') - 0.2, t1),
                                                                                  ring('X4', S(6), t1, WHITE, 1.0), ring('X5', S(6), t1, WHITE, 1.0)],
       [pin('X4', 'LOW', S(6), t1, 'white'), pin('X5', 'LOW', S(6), t1, 'white')], sid='02-lows')
    item('point', W(6, 'protect') - 0.3, t1 + 0.1, heading='The two low defenders', items=[
        {'text': 'Blocks, short corners, corners', 'at': r3(W(6, 'blocks') - 0.05)}, {'text': 'Protect the rim', 'at': r3(W(6, 'protect') - 0.05)},
        {'text': 'Rebound', 'at': r3(W(6, 'rebound') - 0.05)}])
    t0, t1 = seg(7)
    clip('02-chaser', t0, t1, 'attach', [(t0, ma['cut'] - 0.5), (t1, ma['p_left'] + 0.3)], same(CAM_R, t0, t1),
         std('attach', t0, t1, box=False) + [proute('O2', ma['cut'], ma['under'] + 0.8, ma['cut'] - 0.5, ma['p_left'] + 0.3, WHITE, True)],
         [pin('X1', 'CHASER', S(7), t1, 'gold')])
    item('caption', S(7), W(7, 'He', 1) - 0.1, text='THE CHASER GUARDS THE TARGET EVERYWHERE')  # V2 SYS-7: shorter
    item('caption', W(7, 'He', 1), t1, text='HE NEVER JOINS THE ZONE', tone='white')
    t0, t1 = seg(8)
    mv('rot', mr['p_back_c'], mr['p_top'] + 0.2, t0, t1, same(CAM_MAIN, t0, t1),
       std('rot', t0, t1) + [{**o, 'from': S(8), 'to': t1} for o in TOPS + LOWS],
       [pin('X2', 'UP', W(8, 'up') - 0.2, t1, 'gold'), pin('X3', 'UP', W(8, 'up') - 0.2, t1, 'gold'),
        pin('X4', 'DOWN', W(8, 'down') - 0.2, t1, 'white'), pin('X5', 'DOWN', W(8, 'down') - 0.2, t1, 'white'),
        pin('X1', 'ATTACHED', W(8, 'attached') - 0.2, t1, 'gold')], sid='02-sum')
    item('caption', W(8, 'Every') - 0.1, t1, text='EVERY GAP BELONGS TO SOMEONE')

    # =========================================================================================== 03 THE TARGET
    chapter(3, 9, 'DEFENDING THE TARGETED PLAYER', 'Stop the catch.')
    t0, t1 = seg(9)
    mv('deny', 0.3, md['vcut'] - 0.2, t0, t1, same(CAM_R, t0, t1), std('deny', t0, t1, box=False), sid='03-first')
    item('caption', S(9), t1, text="THE CHASER'S FIRST JOB: STOP THE CATCH")
    t0, t1 = seg(10)
    clip('03-deny', t0, t1, 'deny', [(t0, md['vcut'] - 0.2), (t1, md['p_left_c'] + 0.3)], same(CAM_R, t0, t1),
         std('deny', t0, t1, box=False) + [deny('X1', 4.4, 8.6, W(10, 'hand') - 0.2, t1), plane('O1', 'O2', W(10, 'hand') - 0.2, W(10, 'eyes') + 0.6, RED)],
         [pin('X1', 'HAND IN THE LANE', W(10, 'hand') - 0.1, t1, 'gold')])
    item('badge', S(10) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(10), t1, text='ONE PASS AWAY: DENY · EYES ON HIS MAN AND THE BALL')
    t0, t1 = seg(11)
    clip('03-attach', t0, t1, 'attach', [(t0, ma['cut'] - 0.2), (t1, ma['p_left_c'] + 0.2)], same(CAM_R, t0, t1),
         std('attach', t0, t1, box=False) + [proute('O2', ma['cut'], ma['under'] + 1.0, ma['cut'] - 0.2, ma['p_left_c'], WHITE, True)],
         [pin('X1', 'ON HIS HIP', W(11, 'hip') - 0.3, t1, 'gold')])
    item('caption', S(11), t1, text='HE CUTS · THE CHASER STAYS ATTACHED, ALL THE WAY')
    t0, t1 = seg(12)
    clip('03-contest', t0, t1, 'contest', [(t0, mc['vcut'] + 0.1), (W(12, 'High'), mc['p_catch_c'] + 0.15), (t1, mc['shot'] + 0.75)], same(CAM_R, t0, t1, 0.92),
         std('contest', t0, t1, box=False) + [ring('X1', W(12, 'High') - 0.2, t1, GOLD, 1.0, True)])
    item('point', W(12, 'High') - 0.3, t1 + 0.1, heading='If he catches it', side='left', items=[
        {'text': 'Already there', 'at': r3(W(12, 'already') - 0.05)}, {'text': 'High hands', 'at': r3(W(12, 'High') - 0.05)},
        {'text': 'Contest the shot', 'at': r3(W(12, 'contest') - 0.05)}, {'text': 'No easy look', 'at': r3(W(12, 'easy') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(13)
    clip('03-gamble', t0, t1, 'gamble', [(t0, 0.0), (W(13, 'foul') - 0.3, mg['p_bd'] + 0.2), (t1 - 0.2, DUR['gamble'])], same(CAM_R, t0, t1),
         std('gamble', t0, t1, box=True, teth=False) + [ring('X1', S(13), t1, RED, 1.0, True), tether(t0, t1),
                                                         proute('O2', mg['bd'], mg['p_bd_c'], mg['bd'] - 0.1, mg['p_bd_c'] + 0.3, RED)])
    item('verdict', t0 + 0.1, t1, kind='mistake', label='MISTAKE', hold=1.4)
    item('caption', S(13) + 0.3, W(13, 'A', 0) - 0.1, text='NO GAMBLING · NO JUMPING THE LANE', tone='red')  # V2 SYS-7
    item('caption', W(13, 'A', 0), t1, text='A FOUL OR A BACK CUT: EXACTLY WHAT HE WANTS', tone='red')

    # =========================================================================================== 04 ROTATIONS
    chapter(4, 14, 'ZONE ROTATIONS', 'One system, every time.')
    t0, t1 = seg(14)
    mv('rot', 0.0, 0.4, t0, t1, same(CAM_MAIN, t0, t1), std('rot', t0, t1), sid='04-one')
    item('caption', S(14), t1, text='ONE ROTATION SYSTEM · EVERY TIME')
    rots = [(15, 0.4, mr['p_wing'] - 0.05, 'TOP', 'top', [('X2', 'SPLIT', 'gold'), ('X3', 'SPLIT', 'gold'), ('X4', 'LANE LINE', 'white'), ('X5', 'LANE LINE', 'white')]),
            (16, mr['p_wing'] - 0.3, mr['p_corner'] - 0.1, 'WING', 'wing', [('X3', 'CLOSES OUT', 'gold'), ('X2', 'FT LINE', 'white'), ('X5', 'BLOCK', 'white'), ('X4', 'RIM', 'white')]),
            (17, mr['p_corner'] - 0.3, mr['p_back'] - 0.1, 'CORNER', 'corner', [('X5', 'CLOSES OUT', 'gold'), ('X4', 'BLOCK', 'white'), ('X3', 'ELBOW', 'white'), ('X2', 'MIDDLE', 'white')])]
    for k, p0, p1, nm, wd, pins in rots:
        t0, t1 = seg(k)
        a = [(t0, p0), (t1, p1)]
        sc = []
        for n, (pl, txt, tone) in enumerate(pins):
            ws = {15: ['top', 'top', 'low', 'low'], 16: ['near', 'far', 'near', 'far'], 17: ['near', 'other', 'near', 'far']}[k]
            hit = [w['start'] for w in L[k] if norm(w['text']) == ws[n]]
            at = hit[min(len(hit) - 1, [0, 0, 1, 1][n] if k == 16 else ([0, 0, 1, 0][n] if k == 17 else [0, 0, 0, 0][n]))]
            sc.append(pin(pl, txt, max(t0, at - 0.2), t1, tone))
        clip(f'04-{wd}', t0, t1, 'rot', a, same(CAM_LEFT, t0, t1), std('rot', t0, t1) + help_routes('rot'), sc)
        item('name', S(k), t1, text=f'BALL {"AT THE" if k == 15 else "ON THE" if k == 16 else "IN THE"} {nm}', kicker='ROTATION', tone='gold')
    t0, t1 = seg(18)
    mv('rothp', mh['p_hp'] - 0.6, mh['p_hp_c'] + 1.0, t0, t1, same(CAM_LEFT, t0, t1),
       std('rothp', t0, t1) + [protect(W(18, 'hold') - 0.2, t1)],
       [pin('X2', 'PINCH', W(18, 'pinch') - 0.2, t1, 'gold'), pin('X3', 'PINCH', W(18, 'pinch') - 0.2, t1, 'gold'),
        pin('X4', 'HOLD THE RIM', W(18, 'hold') - 0.2, t1, 'white'), pin('X5', 'HOLD THE RIM', W(18, 'hold') - 0.2, t1, 'white')], sid='04-hp')
    item('name', S(18), t1, text='BALL INTO THE HIGH POST', kicker='ROTATION', tone='gold')
    t0, t1 = seg(19)
    mv('rot', mr['p_top'] + 0.5, DUR['rot'], t0, t1, same(CAM_MAIN, t0, t1), std('rot', t0, t1), sid='04-other')
    item('diagram', W(19, 'Everyone') - 0.4, t1 + 0.2, heading='ONE SYSTEM · SAME RULES, BOTH SIDES', cols=2, panels=[
        {'play': 'rot', 't0': 0.0, 't1': mr['p_wing'], 'label': 'TOP', 'tone': 'gold', 'ring': ['X1'], 'trail': 0.8},
        {'play': 'rot', 't0': mr['p_wing'], 't1': mr['p_corner'], 'label': 'WING', 'tone': 'gold', 'ring': ['X1'], 'trail': 0.8},
        {'play': 'rot', 't0': mr['p_corner'], 't1': mr['p_back'], 'label': 'CORNER', 'tone': 'gold', 'ring': ['X1'], 'trail': 0.8},
        {'play': 'rot', 't0': mr['p_left'] - 0.2, 't1': DUR['rot'], 'label': 'OTHER SIDE', 'sub': 'mirrored', 'tone': 'gold', 'ring': ['X1'], 'trail': 0.8}])
    item('caption', S(19), W(19, 'Everyone') - 0.5, text='BALL TO THE OTHER SIDE: THE SAME RULES, MIRRORED')

    # =========================================================================================== 05 TARGET RECEIVES
    chapter(5, 20, 'WHEN THE TARGET RECEIVES THE BALL', 'Help, then recover.')
    t0, t1 = seg(20)
    mv('drive', 0.8, mdr['p_catch'] - 0.2, t0, t1, same(CAM_R, t0, t1), std('drive', t0, t1), sid='05-gets')
    item('caption', S(20), t1, text='SOMETIMES THE TARGET STILL GETS THE BALL')
    t0, t1 = seg(21)
    clip('05-catch', t0, t1, 'drive', [(t0, mdr['p_catch'] - 0.2), (t1, mdr['drive'] - 0.1)], same(CAM_RP, t0, t1),
         std('drive', t0, t1) + [ring('X1', S(21), t1, GOLD, 1.0, True), ring('X3', W(21, 'nearest') - 0.2, t1, WHITE, 1.0)],
         [pin('X3', 'SHADES', W(21, 'shades') - 0.2, t1, 'white')])
    item('point', W(21, 'closes') - 0.3, t1 + 0.1, heading='On the perimeter', side='left', items=[
        {'text': 'The chaser closes out tight', 'at': r3(W(21, 'closes') - 0.05)},
        {'text': 'The nearest zone defender shades', 'at': r3(W(21, 'nearest') - 0.05)},
        {'text': 'Without leaving his area', 'at': r3(W(21, 'without') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(22)
    clip('05-drive', t0, t1, 'drive', [(t0, mdr['drive'] - 0.1), (W(22, 'Then'), mdr['p_kick'] - 0.1), (t1, mdr['p_kick_c'] + 1.0)], same(CAM_R, t0, t1),
         std('drive', t0, t1) + help_routes('drive') + [ring('X5', W(22, 'low') - 0.2, t1, WHITE, 1.0, True), protect(W(22, 'rim') - 0.3, W(22, 'Then'))])
    item('caption', S(22), W(22, 'Then') - 0.1, text='HELP FROM THE GAP · LOW MAN STEPS UP')  # V2 SYS-7
    item('caption', W(22, 'Then'), t1, text='THEN EVERYONE RECOVERS', tone='white')
    t0, t1 = seg(23)
    clip('05-post', t0, t1, 'post', [(t0, mpo['seal'] - 0.9), (t1, mpo['p_out'] - 0.1)], same(CAM_R, t0, t1, 0.92),
         std('post', t0, t1) + [ring('X5', W(23, 'digs') - 0.3, t1, WHITE, 1.0, True)],
         [pin('X5', 'DIGS', W(23, 'digs') - 0.2, t1, 'white'), pin('X1', 'BEHIND HIM', W(23, 'behind') - 0.2, t1, 'gold')])
    item('caption', S(23), t1, text='POST CATCH: THE NEAR LOW DEFENDER DIGS · THE CHASER STAYS BEHIND')
    t0, t1 = seg(24)
    clip('05-rule', t0, t1, 'post', [(t0, mpo['p_out'] - 0.2), (t1, DUR['post'])], same(CAM_LEFT, t0, t1),
         std('post', t0, t1) + [ring('O1', W(24, 'shooter') - 0.3, t1, GOLD, 1.0, True)])
    item('name', S(24), t1, text='HELP ON THE BALL', sub='NEVER LEAVE A SHOOTER ONE PASS AWAY', kicker='THE RULE', tone='gold')

    # =========================================================================================== 06 SCREENS
    chapter(6, 25, 'DEFENDING SCREENING ACTIONS', 'Temporary help, not a switch.')
    t0, t1 = seg(25)
    mv('offscreen', 0.2, mo['set'], t0, t1, same(CAM_R, t0, t1), std('offscreen', t0, t1), sid='06-in')
    item('caption', S(25), t1, text='THE OFFENSE WILL SCREEN TO FREE HIM')
    t0, t1 = seg(26)
    clip('06-off', t0, t1, 'offscreen', [(t0, mo['set'] - 0.1), (W(26, 'bumps') - 0.2, mo['by'] - 0.1), (t1, mo['p_wing_c'] + 0.3)], same(CAM_R, t0, t1, 0.94),
         std('offscreen', t0, t1) + help_routes('offscreen') + [scr('O5', pfrom=mo['set'], pto=mo['by'] + 0.4), ring('X3', W(26, 'zone') - 0.2, t1, WHITE, 1.0, True)],
         [pin('X1', 'OVER THE TOP', W(26, 'over') - 0.2, W(26, 'zone') - 0.1, 'gold'), pin('X3', 'BUMP · BACK TO HIS SPOT', W(26, 'bumps') - 0.2, t1, 'white')])
    item('badge', S(26) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(26), t1, text='OFF-BALL SCREEN: CHASER OVER THE TOP · ZONE DEFENDER BUMPS ONE STEP, RECOVERS')
    t0, t1 = seg(27)
    clip('06-ball', t0, t1, 'ballscreen', [(t0, 0.3), (t1, mbs['p_left_c'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('ballscreen', t0, t1) + help_routes('ballscreen') + [scr('O5', pfrom=mbs['set'], pto=mbs['by'] + 0.3), ring('X3', W(27, 'shows') - 0.3, t1, WHITE, 1.0, True)],
         [pin('X1', 'FIGHTS OVER', W(27, 'fights') - 0.2, W(27, 'shows') - 0.1, 'gold'), pin('X3', 'SHOW · RECOVER', W(27, 'shows') - 0.2, t1, 'white')])
    item('caption', S(27), t1, text="BALL SCREEN: CHASER FIGHTS OVER · THE SCREENER'S ZONE DEFENDER SHOWS, RECOVERS")
    t0, t1 = seg(28)
    clip('06-switch', t0, t1, 'switch', [(t0, msw['set'] - 0.2), (t1 - 0.2, DUR['switch'])], same(CAM_R, t0, t1),
         std('switch', t0, t1, teth=False) + [scr('O5', pfrom=msw['set'], pto=msw['by'] + 0.4), ring('X1', S(28), t1, RED, 1.0, True), ring('X3', S(28), t1, RED, 1.0, True),
                                              ring('O2', W(28, 'never') - 0.3, t1, RED, 1.0)])
    item('verdict', t0 + 0.1, t1, kind='mistake', label='MISTAKE', hold=1.4)
    item('caption', S(28) + 0.3, W(28, 'The', 0) - 0.1, text='TALK EARLY · TEMPORARY HELP, NOT A SWITCH', tone='red')
    item('caption', W(28, 'The', 0), t1, text='THE CHASER NEVER TRADES HIS MAN', tone='red')

    # =========================================================================================== 07 VULNERABILITIES
    chapter(7, 29, 'DEFENSIVE VULNERABILITIES', 'Every defense has weak spots.')
    t0, t1 = seg(29)
    mv('rothp', 0.2, mh['p_hp'] - 0.6, t0, t1, same(CAM_MAIN, t0, t1), std('rothp', t0, t1), sid='07-in')
    item('caption', S(29), t1, text='EVERY DEFENSE HAS WEAK SPOTS')
    VUL = [(30, 'rothp', mh['p_hp'] - 0.6, mh['p_out_c'] + 0.4, 'THE HIGH POST', 'A CATCH IN THE MIDDLE OF THE BOX', [glow(0.0, 5.6, None, None, 1.4)], 'O5'),
           (31, 'overload', 0.3, DUR['overload'], 'OVERLOADS', 'THREE ATTACKERS · TWO ZONE DEFENDERS', [], 'O4'),
           (32, 'baseline', 0.5, DUR['baseline'], 'BASELINE MOVEMENT', 'BEHIND THE LOW DEFENDERS', [], 'O4'),
           (33, 'creator', 0.0, DUR['creator'], 'A SECOND CREATOR', 'IF HE CAN SCORE, IT IS 4 v 4', [], 'O1'),
           (34, 'crash', 0.0, DUR['crash'], 'REBOUNDING', 'NO MAN: THE CRASHER FINDS THE GAP', [], 'O4'),
           (35, 'g3', m3['cut'] - 0.3, m3['p_hp'] + 0.2, 'TOO MUCH ATTENTION', 'WATCH HIM TOO LONG, THE CUTTER IS OPEN', [], 'O5')]
    for n, (k, play, p0, p1, txt, sub, ex, star) in enumerate(VUL):
        t0, t1 = seg(k)
        ov = std(play, t0, t1) + [ring(star, S(k) + 0.4, t1, GOLD, 1.0, True)] + [{**o, 'from': S(k), 'to': t1} for o in ex]
        if play == 'baseline':
            ov.append(proute('O4', mbl['run'], mbl['p_short_c'], mbl['run'] - 0.1, mbl['p_short_c'] + 0.3, GOLD))
        if play == 'overload':
            ov.append(band(['O1', 'O3', 'O4'], S(k), t1, GOLD, 0.16))
        if play == 'g3':
            ov += [ring('X4', S(k), t1, RED, 0.95), ring('X5', S(k), t1, RED, 0.95)]
        clip(f'07-{n + 1}', t0, t1, play, [(t0, p0), (t1 - 0.15, p1)], same(CAM_LEFT, t0, t1), ov)
        item('name', S(k), t1, text=txt, sub=sub, kicker=f'WEAK SPOT {n + 1}', tone='red' if n >= 4 else 'gold')

    # =========================================================================================== 08 REBOUNDING
    chapter(8, 36, 'DEFENSIVE REBOUNDING', 'The box becomes a rebounding unit.')
    t0, t1 = seg(36)
    mv('contest', mc['shot'] - 0.9, mc['shot'] + 0.25, t0, t1, same(CAM_LO, t0, t1), std('contest', t0, t1), sid='08-up')
    item('caption', S(36), t1, text='THE SHOT GOES UP · THE BOX BECOMES A REBOUNDING UNIT')
    t0, t1 = seg(37)
    clip('08-box', t0, t1, 'contest', [(t0, mc['shot'] + 0.25), (t1, mc['reb'])], same(CAM_LO, t0, t1, 0.94),
         std('contest', t0, t1, box=False, teth=False) + [ring(x, S(37), t1, WHITE, 1.0, True) for x in ('X2', 'X3', 'X4', 'X5')]
         + [cov(x, o, W(37, 'contact') - 0.3, t1) for x, o in (('X5', 'O4'), ('X4', 'O5'), ('X2', 'O3'), ('X3', 'O1'))])
    item('badge', S(37) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('point', W(37, 'finds') - 0.3, t1 + 0.1, heading='Each zone defender', side='left', items=[
        {'text': 'Finds the nearest attacker in his area', 'at': r3(W(37, 'finds') - 0.05)},
        {'text': 'Makes contact', 'at': r3(W(37, 'contact') - 0.05)}, {'text': 'Holds him off the glass', 'at': r3(W(37, 'holds') - 0.05)}])
    t0, t1 = seg(38)
    clip('08-chaser', t0, t1, 'contest', [(t0, mc['p_catch_c'] - 0.2), (W(38, 'then') - 0.1, mc['shot'] + 0.2), (t1 - 0.2, DUR['contest'])],
         same(CAM_R, t0, t1, 0.94), std('contest', t0, t1, box=True, teth=False) + [chaser(t0, t1), ring('O2', W(38, 'boxes') - 0.3, t1, WHITE, 1.0),
                                                                                   cov('X1', 'O2', W(38, 'boxes') - 0.3, t1, GOLD)],
         [pin('X1', 'CONTEST', S(38), W(38, 'then') - 0.1, 'gold'), pin('X1', 'BOX OUT', W(38, 'then'), t1, 'gold')])
    item('caption', S(38), t1, text="THE CHASER CONTESTS, THEN BOXES OUT THE TARGET · HE DOESN'T LEAK OUT")

    # =========================================================================================== 09 WHEN TO USE
    chapter(9, 39, 'WHEN TO USE THE BOX-AND-ONE', 'One creator? Take him away.')
    t0, t1 = seg(39)
    mv('deny', 0.0, md['p_top_c'] + 0.4, t0, t1, same(CAM_PANEL, t0, t1), std('deny', t0, t1) + [ring('O2', S(39), t1, RED, 1.0, True)],
       [pin('O2', 'CREATES MOST OF THE OFFENSE', W(39, 'creates') - 0.2, t1, 'red')], sid='09-yes')
    item('point', W(39, 'big') - 0.4, t1 + 0.1, heading='Use it when', items=[
        {'text': 'One player creates most of the offense', 'at': r3(W(39, 'one') - 0.05)},
        {'text': 'A big scorer', 'at': r3(W(39, 'big') - 0.05)}, {'text': 'A guard who runs everything', 'at': r3(W(39, 'guard') - 0.05)}])
    t0, t1 = seg(40)
    mv('creator', 0.0, DUR['creator'], t0, t1, same(CAM_PANEL, t0, t1),
       std('creator', t0, t1) + [ring(p, W(40, 'three') - 0.2, t1, RED, 0.95) for p in ('O1', 'O3', 'O4')], sid='09-risky')
    item('point', W(40, 'risky') - 0.4, t1 + 0.1, heading='Risky against', items=[
        {'text': 'A balanced team', 'at': r3(W(40, 'balanced') - 0.05), 'tone': 'white'},
        {'text': 'Three or four creators', 'at': r3(W(40, 'three') - 0.05), 'tone': 'white'},
        {'text': 'The box stops the rest', 'at': r3(W(40, 'and') - 0.05)}])  # V2 SYS-7: on 'and the box', not the last word

    # =========================================================================================== 10 GAME POSSESSIONS
    chapter(10, 41, 'COMPLETE GAME SITUATIONS', 'Three possessions.')
    t0 = seg(41)[0]
    t1 = seg(42)[1]
    clip('10-g1', t0, t1, 'g1', [(t0, 0.0), (S(42), 0.3), (W(42, 'tough'), m1['shot'] - 0.1), (t1 - 0.2, DUR['g1'])],
         [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')], std('g1', t0, t1) + [ring('O2', S(42), W(42, 'offense') - 0.1, RED, 1.0)])
    item('name', S(42) - 0.1, W(42, 'offense') - 0.1, text='THE TARGET FIGHTS FOR THE BALL', kicker='POSSESSION 1', tone='gold')
    item('caption', W(42, 'offense'), t1, text='HE NEVER CATCHES · A TOUGH, CONTESTED SHOT · DEFENSIVE REBOUND')
    t0, t1 = seg(43)
    clip('10-g2', t0, t1, 'g2', [(t0, 0.0), (S(43) + 1.6, 0.6), (t1 - 0.3, DUR['g2'])], [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
         std('g2', t0, t1) + help_routes('g2') + [scr('O5', pfrom=m2['set'], pto=m2['by'] + 0.4)])
    item('name', S(43) - 0.1, W(43, 'catch') - 0.1, text='A SCREEN TO FREE HIM', sub='OVER THE TOP · BUMP AND RECOVER', kicker='POSSESSION 2', tone='gold')
    item('caption', W(43, 'catch'), t1, text='A LATE CATCH · A CONTESTED SHOT')
    t0, t1 = seg(44)
    clip('10-g3', t0, t1, 'g3', [(t0, 0.0), (S(44) + 1.2, 0.5), (W(44, 'flash'), m3['p_hp'] - 0.3), (t1 - 0.3, DUR['g3'])],
         [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.96), 'linear')],
         std('g3', t0, t1) + [ring('X4', W(44, 'watched') - 0.3, t1, RED, 0.95), ring('X5', W(44, 'watched') - 0.3, t1, RED, 0.95),
                              ring('O4', W(44, 'short') - 0.2, t1, GOLD, 1.0, True)])
    item('name', S(44) - 0.1, W(44, 'box') - 0.1, text='THE OFFENSE FINDS THE WEAKNESS', sub='HIGH POST → SHORT CORNER', kicker='POSSESSION 3', tone='red')
    item('verdict', W(44, 'box') - 0.2, t1, kind='mistake', label='MISTAKE', hold=1.4)
    item('caption', W(44, 'box') + 0.2, t1, text='THE BOX WATCHED THE TARGET · A LAYUP', tone='red')

    # summary + outro
    t0 = seg(45)[0]
    cut['outro'] = r3(S(46) - 0.35)
    t1 = cut['outro']
    clip('10-sum', t0, t1, 'rot', [(t0, 0.3), (t1, 0.3001)], same(CAM_SUM, t0, t1, 0.96), std('rot', t0, t1, ps=False))
    item('summary', t0 + 0.1, t1 + 0.4, heading='THE BOX-AND-ONE', items=[
        {'text': 'FOUR GUARD SPACE · ONE GUARDS A PLAYER', 'at': r3(S(45) - 0.1)}, {'text': 'DENY THE TARGET', 'at': r3(W(45, 'Deny') - 0.1)},
        {'text': 'KEEP THE BOX BALANCED', 'at': r3(W(45, 'Keep') - 0.1)}, {'text': 'HELP, AND RECOVER', 'at': r3(W(45, 'Help') - 0.1)},
        {'text': 'BOX OUT ON EVERY SHOT', 'at': r3(W(45, 'box') - 0.1)}])
    clip('10-end', t1, END, 'rot', [(t1, 0.3), (END, 0.3001)], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, seg(45)[0], off='OFFENSE 1–5', **{'def': 'DEFENSE · X1 CHASER · X2–X5 BOX'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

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
            nxc = min([o['from'] + 0.2 for o in learn if o['type'] in ('chapter', 'diagram', 'summary', 'outro') and o['from'] > c['from']] or [need])
            c['to'] = r3(max(c['to'], min(need, nx['from'] if nx else need, nxc)))
            if c['to'] < need - 0.05:
                print(f"SYS-7 short point panel {c['from']:.2f} '{c['heading']}': last item {c['to'] - max(i['at'] for i in c['items']):.2f}s", file=sys.stderr)

    ep = {'id': 'e2al-032-box-and-one-defense', 'title': 'E2A LEARN 032 - The Box-and-One Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 1, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'R': CAM_R, 'RP': CAM_RP, 'LO': CAM_LO, 'SUM': CAM_SUM, 'GAME': CAM_GAME}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al032.fit.words.json'))
    ap.add_argument('--voice', default='e2al032/voice.wav')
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
