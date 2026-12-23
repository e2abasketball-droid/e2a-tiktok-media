#!/usr/bin/env python3
"""E2A LEARN 030 - The Stagger Screen (E2AL-030). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-030 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al030.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/stagger.py on offball / spacing / mankit / playkit).

  python3 learn/episodes/E2AL-030/_gen-e2al030.py --voice e2al030/mix.final.wav --out /tmp/e2al30/props.json [--meta M.json]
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
PL = {k.replace('e2al30-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Introduction', 'Understanding the stagger screen', 'Initial offensive spacing', 'First screener responsibilities',
            'Second screener responsibilities', 'Timing and screen angles', 'Reading the defender', 'The straight cut', 'The curl cut',
            'The fade cut', 'Rejecting the screens', 'Counters against switching', 'Secondary actions', 'Common mistakes', 'Key takeaways']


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

    FIRST = [0, 3, 6, 10, 13, 16, 20, 26, 29, 33, 36, 39, 43, 47, 59]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    S1, S2, WING, CORNER = (-2.6, 2.45), (-3.55, 6.15), (-4.55, 7.85), (-6.65, 1.45)
    CAM_L = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))        # the stagger side
    CAM_LP = cam((-7.3, 1.6, -0.1, 10.0), pitch=40, safe=(0.05, 0.36, 0.13, 0.15))       # stagger side + right panel
    CAM_LT = cam((-5.6, -0.4, 0.4, 8.8), pitch=44, safe=(0.06, 0.06, 0.14, 0.16))        # tight on the screens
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

    ms, mc2, mc1, mf, mt, msl, mmm, mp = (M[k] for k in ('straight', 'curl2', 'curl1', 'fade', 'toplock', 'slip', 'mismatch', 'pnr'))

    # =========================================================================================== 01 INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST INDIVIDUAL DEFENSE', title=['THE STAGGER', 'SCREEN'],
         sub='Two screens in a row: free the shooter, force the defense to decide.', code='E2AL-030')
    chapter(1, 0, 'THE STAGGER SCREEN', 'Two screens. One shooter.')
    t0, t1 = 0.0, B(2)
    clip('01-straight', t0, t1, 'straight', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1 - 0.3, ms['shot_in'] + 0.4)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_LP)],
         markers(S(0) - 0.4, t1) + screens('straight', t0, t1) + passes('straight', 0, 99, S(0), t1)
         + [ring('O4', W(0, 'screens'), W(0, 'shooter'), GOLD, 0.95), ring('O5', W(0, 'screens'), W(0, 'shooter'), GOLD, 0.95),
            ring('O2', W(0, 'shooter') - 0.1, t1, GOLD, 1.0, True), ring('X2', W(0, 'defender') - 0.1, t1, WHITE, 0.95)])
    item('point', W(1, 'free') - 0.35, t1 + 0.2, heading='The stagger screen', items=[
        {'text': 'Free a shooter', 'at': r3(W(1, 'free') - 0.05)}, {'text': 'Force a decision', 'at': r3(W(1, 'force') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(2)
    clip('01-curl', t0, t1, 'curl2', [(t0, mc2['go'] - 0.2), (t1 - 0.2, mc2['layup_in'] + 0.3)], same(CAM_L, t0, t1), std('curl2', t0, t1))
    item('caption', S(2), W(2, 'read') - 0.1, text='THE SCREENS CREATE THE ADVANTAGE')
    item('caption', W(2, 'read'), t1, text='THE READ DECIDES THE SHOT', tone='white')

    # =========================================================================================== 02 UNDERSTANDING
    chapter(2, 3, 'UNDERSTANDING THE STAGGER', 'Two off-ball screens in a row.')
    t0, t1 = seg(3)
    mv('straight', ms['set2'] + 0.1, ms['go'] - 0.05, t0, t1, same(CAM_L, t0, t1),
       markers(t0, t1) + [scr('O4', t0, t1), scr('O5', t0, t1), ftext('1', -1.75, 1.55, W(3, 'two') - 0.2, t1, 0.8, GOLD),
                          ftext('2', -2.55, 6.75, W(3, 'two') + 0.2, t1, 0.8, GOLD), ring('O2', W(3, 'same'), t1, GOLD, 1.0, True)], sid='02-what')
    item('caption', S(3), t1, text='TWO OFF-BALL SCREENS IN A ROW · SAME CUTTER')
    t0, t1 = seg(4)
    clip('02-jobs', t0, t1, 'straight', [(t0, ms['go'] - 0.1), (W(4, 'second'), ms['off1'] + 0.2), (t1, ms['off2'] + 0.25)], same(CAM_LT, t0, t1),
         markers(t0, t1) + screens('straight', t0, t1) + [ring('X2', S(4), t1, RED, 1.0, True), proute('O2', ms['go'], ms['p_wing_c'], ms['go'], ms['off2'] + 0.3)])
    item('caption', S(4), W(4, 'second') - 0.1, text='SCREEN 1 SLOWS HIM DOWN')
    item('caption', W(4, 'second'), t1, text='SCREEN 2 FINISHES THE JOB')
    t0, t1 = seg(5)
    mv('straight', ms['off2'] + 0.25, ms['shot_in'] + 0.3, t0, t1, same(CAM_LP, t0, t1),
       markers(t0, t1) + passes('straight', 0, 99, t0, t1) + [ring('X2', S(5), t1, WHITE, 0.95)], sid='02-choose')
    item('point', W(5, 'choose') - 0.3, t1 + 0.1, heading='The defender has to choose', items=[
        {'text': 'Chase', 'at': r3(W(5, 'chase') - 0.05)}, {'text': 'Cut under', 'at': r3(W(5, 'cut') - 0.05)},
        {'text': 'Switch', 'at': r3(W(5, 'switch') - 0.05)}, {'text': 'Every choice leaves something open', 'at': r3(W(5, 'Every') - 0.05), 'tone': 'white'}])

    # =========================================================================================== 03 SPACING
    chapter(3, 6, 'INITIAL OFFENSIVE SPACING', 'Five players, five jobs.')
    t0, t1 = seg(6)
    mv('straight', 0.0, 0.3, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='03-five')
    item('caption', W(6, 'Five'), t1, text='FIVE PLAYERS · FIVE JOBS')
    t0, t1 = seg(7)
    mv('straight', 0.3, 0.8, t0, t1, same(CAM_MAIN, t0, t1),
       markers(t0, t1) + [ring('O1', S(7), t1, GOLD, 1.0, True), path([(-0.3, 8.9), (-2.6, 8.65), (-4.3, 7.95)], W(7, 'lane') - 0.4, t1, GOLD, 'O1', True)],
       [pin('O1', 'PASSER', S(7), t1, 'gold')], sid='03-passer')
    item('caption', S(7), t1, text='THE PASSER AT THE TOP · A CLEAR LANE TO THE WING')
    t0, t1 = seg(8)
    mv('straight', ms['set2'], ms['set2'] + 0.15, t0, t1, same(CAM_L, t0, t1),
       markers(t0, t1) + [ring('O2', S(8), t1, GOLD, 1.0, True), ring('O4', W(8, 'first'), t1, GOLD, 0.95), ring('O5', W(8, 'second'), t1, GOLD, 0.95)],
       [pin('O2', 'SHOOTER', S(8), t1, 'gold'), pin('O4', 'SCREENER 1', W(8, 'first'), t1, 'white'), {**pin('O5', 'SCREENER 2', W(8, 'second'), t1, 'white'), 'z': 0.0, 'dy': 78}], sid='03-low')
    item('caption', W(8, 'lane') - 0.2, t1, text='SCREENER 1 ON THE LANE LINE · SCREENER 2 OUTSIDE THE ELBOW')
    t0, t1 = seg(9)
    mv('straight', ms['set2'] + 0.15, ms['go'] - 0.1, t0, t1, same(CAM_MAIN, t0, t1),
       markers(t0, t1) + [ring('O3', S(9), t1, GOLD, 1.0, True), ring('X3', W(9, 'help') - 0.2, t1, WHITE, 0.95), sep('O3', 'X3', W(9, 'help') - 0.2, t1)],
       [pin('O3', '5TH PLAYER · WEAK CORNER', S(9), t1, 'gold')], sid='03-fifth')
    item('caption', W(9, 'help') - 0.3, t1, text='HIS DEFENDER CANNOT HELP')

    # =========================================================================================== 04 FIRST SCREENER
    chapter(4, 10, 'THE FIRST SCREENER', 'He sets the tone.')
    t0, t1 = seg(10)
    mv('straight', 0.6, ms['set1'] + 0.1, t0, t1, same(CAM_LT, t0, t1), markers(t0, t1) + [ring('O4', S(10), t1, GOLD, 1.0, True)], sid='04-tone')
    t0, t1 = seg(11)
    hit1 = ms['screen1_hit']
    clip('04-legal', t0, t1, 'straight', [(t0, hit1 - 0.9), (W(11, 'completely'), hit1 - 0.25), (t1, hit1 + 0.15)],
         [key(t0, push(CAM_LT, 0.92)), key(t1, push(CAM_LT, 0.86), 'linear')], markers(t0, t1) + [scr('O4', t0, t1), ring('X2', W(11, 'contact') - 0.4, t1, RED, 0.95)])
    item('badge', S(11) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('point', W(11, 'legal') - 0.3, t1 + 0.1, heading='A legal screen', side='left', items=[
        {'text': 'Feet wide', 'at': r3(W(11, 'feet') - 0.05)}, {'text': 'Arms in', 'at': r3(W(11, 'arms') - 0.05)},
        {'text': 'Still before the contact', 'at': r3(W(11, 'completely') - 0.05)}])
    t0, t1 = seg(12)
    clip('04-man', t0, t1, 'straight', [(t0, hit1 + 0.1), (t1, ms['off2'])], same(CAM_LT, t0, t1),
         markers(t0, t1) + [scr('O4', t0, t1), ring('X2', S(12), W(12, 'Then'), RED, 1.0, True), ring('O4', W(12, 'Then'), t1, GOLD, 0.95)])
    item('caption', S(12), W(12, 'Then') - 0.1, text='SCREEN THE MAN, NOT A SPOT')
    item('caption', W(12, 'Then'), t1, text='THEN OPEN TO THE BALL · THE NEXT OPTION')

    # =========================================================================================== 05 SECOND SCREENER
    chapter(5, 13, 'THE SECOND SCREENER', 'He reads the first one.')
    hit2 = ms['screen2_hit']
    t0, t1 = seg(13)
    mv('straight', hit1 - 0.2, hit1 + 0.5, t0, t1, same(CAM_LT, t0, t1), markers(t0, t1) + [scr('O4', t0, t1), ring('O5', S(13), t1, GOLD, 1.0, True),
                                                                                          ring('X2', S(13), t1, WHITE, 0.9)], sid='05-reads')
    t0, t1 = seg(14)
    clip('05-angle', t0, t1, 'straight', [(t0, hit2 - 1.0), (t1, hit2 + 0.1)], [key(t0, push(CAM_LT, 0.9)), key(t1, push(CAM_LT, 0.86), 'linear')],
         markers(t0, t1) + [scr('O5', t0, t1), proute('X2', ms['off1'], hit2, hit2 - 1.0, hit2 + 0.1, WHITE, True)],
         [pin('O5', 'SQUARE TO HIS PATH', W(14, 'angle') - 0.2, t1, 'gold')])
    item('badge', S(14) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(14), t1, text='THE ANGLE THE DEFENDER IS COMING FROM')
    t0, t1 = seg(15)
    clip('05-hold', t0, t1, 'straight', [(t0, hit2 + 0.1), (t1 - 0.2, ms['shot_in'])], same(CAM_L, t0, t1),
         markers(t0, t1) + [scr('O5', t0, W(15, 'Leaving')), ring('O5', S(15), t1, GOLD, 1.0, True)] + passes('straight', 0, 99, t0, t1))
    item('caption', S(15), W(15, 'Leaving') - 0.1, text='HOLD IT UNTIL THE SHOOTER IS PAST')
    item('caption', W(15, 'Leaving'), t1, text='LEAVE EARLY = THE ACTION IS WASTED', tone='red')

    # =========================================================================================== 06 TIMING AND ANGLES
    chapter(6, 16, 'TIMING AND SCREEN ANGLES', 'Distance, timing, angle.')
    t0, t1 = seg(16)
    mv('straight', ms['set2'] + 0.2, ms['set2'] + 0.25, t0, t1, same(CAM_LP, t0, t1),
       markers(t0, t1) + [scr('O4', t0, t1), scr('O5', t0, t1), seg_line((-2.6, 2.45), (-3.55, 6.15), W(16, 'four') - 0.3, t1),
                          ftext('≈ 4 M', -2.25, 4.3, W(16, 'four') - 0.2, t1, 0.6, GOLD)], sid='06-dist')
    item('point', W(16, 'close') - 0.3, t1 + 0.1, heading='About 4 metres', items=[
        {'text': 'Close enough: he stays trapped', 'at': r3(W(16, 'close') - 0.05)},
        {'text': 'Far enough: one man cannot guard both', 'at': r3(W(16, 'far') - 0.05)}])
    t0, t1 = seg(17)
    clip('06-wait', t0, t1, 'straight', [(t0, ms['set1'] - 0.4), (W(17, 'step'), ms['step'] + 0.05), (t1, ms['go'] + 0.35)], same(CAM_LT, t0, t1),
         markers(t0, t1) + [scr('O4', W(17, 'set') - 0.2, t1), ring('O2', S(17), t1, GOLD, 1.0, True)],
         [pin('O2', 'WAIT', S(17), W(17, 'step') - 0.1, 'white'), pin('O2', 'A STEP · GO', W(17, 'step'), t1, 'gold')])
    item('caption', S(17), t1, text='WAIT FOR THE SCREEN · A STEP TO THE BASELINE · GO')
    t0, t1 = seg(18)
    clip('06-tight', t0, t1, 'straight', [(t0, ms['go'] + 0.3), (t1, ms['off2'] + 0.15)], same(CAM_LT, t0, t1),
         markers(t0, t1) + screens('straight', t0, t1) + [proute('O2', ms['go'], ms['p_wing_c'], ms['go'] + 0.3, ms['off2'] + 0.2)])
    item('caption', S(18), t1, text='SHOULDER TO SHOULDER · TIGHT TO EACH SCREENER')
    t0, t1 = seg(19)
    clip('06-pass', t0, t1, 'straight', [(t0, ms['p_wing'] - 0.3), (t1 - 0.2, ms['p_wing_c'] + 0.5)], same(CAM_L, t0, t1),
         markers(t0, t1) + passes('straight', 0, 99, t0, t1) + [glow(-4.55, 7.85, W(19, 'meets') - 0.2, t1, 1.0)])
    item('caption', S(19), t1, text='THE PASS LEAVES OFF THE 2ND SCREEN · MEETS HIM AT THE SPOT')

    # =========================================================================================== 07 READING THE DEFENDER
    chapter(7, 20, 'READING THE DEFENDER', 'The most important part.')
    t0, t1 = seg(20)
    mv('straight', ms['go'] - 0.2, ms['go'], t0, t1, same(CAM_LT, t0, t1), markers(t0, t1) + [ring('X2', S(20), t1, WHITE, 1.0, True), sep('O2', 'X2', S(20), t1)], sid='07-read')
    item('caption', S(20), t1, text='READ YOUR DEFENDER')
    reads = [(21, 'curl2', mc2['curl'] - 1.2, mc2['curl'] + 0.6, 'ON YOUR HIP', '→ CURL'),
             (22, 'straight', ms['off1'] - 0.3, ms['off2'] + 0.5, 'CAUGHT ON THE SCREENS', '→ STRAIGHT OUT, CATCH AND SHOOT'),
             (23, 'fade', mf['go'] + 0.3, mf['fade'] + 0.7, 'CHEATS UNDER', '→ FADE'),
             (24, 'toplock', mt['go'] - 0.6, mt['bd'] + 0.4, 'LOCKS THE TOP', '→ BACKDOOR')]
    for n, (k, play, p0, p1, txt, sub) in enumerate(reads):
        t0, t1 = seg(k)
        mv(play, p0, p1, t0, t1, same(CAM_L, t0, t1), markers(t0, t1) + screens(play, t0, t1) + [ring('X2', S(k), t1, RED, 1.0, True)], sid=f'07-r{n + 1}')
        item('name', S(k), t1, text=txt, sub=sub, kicker=f'READ {n + 1}', tone='gold')
    t0, t1 = seg(25)
    mv('straight', ms['go'], ms['go'], t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1), sid='07-sum')
    item('diagram', t0, t1 + 0.3, heading='READ IT ON SCREEN 1 · CONFIRM IT ON SCREEN 2', cols=4, panels=[
        {'play': 'curl2', 't0': mc2['go'], 't1': mc2['layup'], 'label': 'ON THE HIP', 'sub': 'curl', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2},
        {'play': 'straight', 't0': ms['go'], 't1': ms['shot'], 'label': 'CAUGHT', 'sub': 'straight out', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2},
        {'play': 'fade', 't0': mf['go'], 't1': mf['shot'], 'label': 'UNDER', 'sub': 'fade', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2},
        {'play': 'toplock', 't0': mt['go'] - 0.5, 't1': mt['layup'], 'label': 'TOP LOCK', 'sub': 'backdoor', 'tone': 'gold', 'ring': ['O2', 'X2'], 'trail': 1.2}])

    # =========================================================================================== 08 STRAIGHT
    chapter(8, 26, 'THE STRAIGHT CUT', 'He trails a step behind.')
    t0, t1 = seg(26)
    clip('08-hit', t0, t1, 'straight', [(t0, ms['go'] - 0.3), (W(26, 'trails'), hit1 + 0.05), (t1, ms['off2'] - 0.3)], same(CAM_LT, t0, t1),
         markers(t0, t1) + screens('straight', t0, t1) + [ring('X2', W(26, 'hits') - 0.3, t1, RED, 1.0, True), sep('O2', 'X2', W(26, 'trails'), t1)])
    item('caption', S(26), t1, text='SCREEN 1 HITS HIM · HE TRAILS A STEP BEHIND')
    t0, t1 = seg(27)
    clip('08-out', t0, t1, 'straight', [(t0, ms['off2'] - 0.3), (t1, ms['p_wing_c'] - 0.1)], same(CAM_L, t0, t1),
         markers(t0, t1) + screens('straight', t0, t1) + passes('straight', 0, 99, t0, t1) + [proute('O2', ms['go'], ms['p_wing_c'], ms['off2'] - 0.3, ms['p_wing_c'])])
    item('caption', S(27), t1, text='OFF SCREEN 2 · STRAIGHT TO THE WING')
    t0, t1 = seg(28)
    clip('08-shot', t0, t1, 'straight', [(t0, ms['p_wing_c'] - 0.3), (t1 - 0.2, DUR['straight'])], [key(t0, CAM_L), key(t1, push(CAM_L, 0.88), 'linear')],
         markers(t0, t1) + passes('straight', 0, 99, t0, t1) + [ring('O2', S(28), t1, GOLD, 1.0, True)],
         [pin('O2', 'CHEST TO THE RIM', W(28, 'chest') - 0.2, t1, 'gold')])
    item('caption', S(28), t1, text='FEET SET BEFORE THE BALL · CATCH AND SHOOT')

    # =========================================================================================== 09 CURL
    chapter(9, 29, 'THE CURL CUT', 'He chases on your hip.')
    t0, t1 = seg(29)
    clip('09-hip', t0, t1, 'curl2', [(t0, mc2['go'] - 0.2), (t1, mc2['curl'] - 0.5)], same(CAM_L, t0, t1),
         markers(t0, t1) + screens('curl2', t0, t1) + [ring('X2', S(29), t1, RED, 1.0, True), sep('O2', 'X2', W(29, 'hip') - 0.4, t1)])
    item('caption', S(29), t1, text='HE CHASES ON YOUR HIP')
    t0, t1 = seg(30)
    clip('09-wrap', t0, t1, 'curl2', [(t0, mc2['curl'] - 0.6), (W(30, 'Now'), mc2['curl'] + 0.15), (t1, mc2['p_curl'] + 0.3)],
         [key(t0, push(CAM_LT, 0.95)), key(t1, push(CAM_LT, 0.9), 'linear')],
         markers(t0, t1) + screens('curl2', t0, t1) + [proute('O2', mc2['curl'] - 0.6, mc2['gather'], mc2['curl'] - 0.6, mc2['p_curl'] + 0.3)],
         [pin('O5', 'BETWEEN YOU AND HIM', W(30, 'Now'), t1, 'gold')])
    item('badge', S(30) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(30), W(30, 'Now') - 0.1, text='WRAP TIGHT AROUND THE SCREENER · TO THE RIM')
    item('caption', W(30, 'Now'), t1, text='THE SCREENER IS BETWEEN YOU AND YOUR MAN')
    t0, t1 = seg(31)
    clip('09-finish', t0, t1, 'curl2', [(t0, mc2['p_curl'] + 0.2), (t1 - 0.2, mc2['layup_in'] + 0.4)], same(CAM_L, t0, t1), std('curl2', t0, t1))
    item('caption', S(31), t1, text='THE PASS LEADS HIM INTO THE PAINT · TWO STEPS · FINISH')
    t0, t1 = seg(32)
    clip('09-curl1', t0, t1, 'curl1', [(t0, mc1['go'] - 0.6), (t1 - 0.2, mc1['layup_in'] + 0.4)], same(CAM_L, t0, t1),
         std('curl1', t0, t1) + [ring('X2', S(32), W(32, 'Curl') + 0.3, RED, 1.0, True), proute('O2', mc1['go'], mc1['gather'], mc1['go'], mc1['layup'])])
    item('name', S(32), t1, text='CHASED FROM SCREEN 1', sub="→ don't wait: curl the first screen", kicker='CURL', tone='gold')

    # =========================================================================================== 10 FADE
    chapter(10, 33, 'THE FADE CUT', 'He cuts under the screens.')
    t0, t1 = seg(33)
    clip('10-under', t0, t1, 'fade', [(t0, mf['go'] - 0.4), (t1, mf['read'])], same(CAM_L, t0, t1),
         markers(t0, t1) + screens('fade', t0, t1) + [ring('X2', S(33), t1, RED, 1.0, True), proute('X2', mf['go'], mf['read'] + 0.4, mf['go'], mf['read'], RED, True)])
    item('caption', S(33), t1, text='HE ANTICIPATES · CUTS UNDER TO BEAT YOU TO THE WING', tone='white')
    t0, t1 = seg(34)
    clip('10-fade', t0, t1, 'fade', [(t0, mf['read']), (t1, mf['seal_hit'] + 0.3)], same(CAM_L, t0, t1),
         markers(t0, t1) + screens('fade', t0, t1) + [proute('O2', mf['fade'], mf['p_fade_c'], mf['fade'], mf['seal_hit'] + 0.3)],
         [pin('O4', 'SEALS HIS WAY BACK', W(34, 'seals') - 0.3, t1, 'gold')])
    item('caption', S(34), t1, text='READ IT · FADE TO THE CORNER')
    t0, t1 = seg(35)
    clip('10-shot', t0, t1, 'fade', [(t0, mf['p_fade'] + 0.4), (t1 - 0.2, mf['shot_in'] + 0.3)], same(CAM_L, t0, t1),
         markers(t0, t1) + passes('fade', 0, 99, t0, t1) + [sep('O2', 'X2', W(35, 'Long'), t1), ring('O2', W(35, 'open'), t1, GOLD, 1.0, True)])
    item('caption', S(35), t1, text='OVER THE TOP · LONG CLOSEOUT · OPEN SHOT')

    # =========================================================================================== 11 REJECTING
    chapter(11, 36, 'REJECTING THE SCREENS', 'He takes the path away.')
    t0, t1 = seg(36)
    mv('toplock', 0.0, mt['go'] - 0.3, t0, t1, same(CAM_L, t0, t1), markers(t0, t1) + screens('toplock', t0, t1) + [ring('X2', W(36, 'defender'), t1, RED, 1.0, True)], sid='11-path')
    t0, t1 = seg(37)
    clip('11-lock', t0, t1, 'toplock', [(t0, mt['go'] - 0.3), (t1, mt['plant'])], same(CAM_LT, t0, t1),
         markers(t0, t1) + screens('toplock', t0, t1) + [ring('X2', S(37), t1, RED, 1.0, True), blocked(-3.6, 3.3, W(37, 'run') - 0.3, t1)])
    item('caption', S(37), t1, text="TOP LOCK: BETWEEN YOU AND THE SCREENS · DON'T RUN INTO HIM", tone='white')
    t0, t1 = seg(38)
    clip('11-bd', t0, t1, 'toplock', [(t0, mt['plant'] - 0.1), (t1 - 0.2, mt['layup_in'] + 0.4)], same(CAM_L, t0, t1),
         std('toplock', t0, t1) + [proute('O2', mt['bd'], mt['gather'], mt['plant'], mt['layup']), glow(-1.0, 2.2, W(38, 'empty') - 0.3, t1, 1.6)])
    item('caption', S(38), W(38, 'Bounce') - 0.1, text='PLANT · BACKDOOR · THE PAINT IS EMPTY')
    item('caption', W(38, 'Bounce'), t1, text='BOUNCE PASS · LAYUP')

    # =========================================================================================== 12 SWITCHING
    chapter(12, 39, 'COUNTERS AGAINST SWITCHING', 'Slip the screen. Punish the mismatch.')
    t0, t1 = seg(40)
    clip('12-slip', t0, t1, 'slip', [(t0, msl['go'] - 0.8), (W(40, 'slips'), msl['slip']), (t1, msl['p_slip'] + 0.4)], same(CAM_LT, t0, t1),
         markers(t0, t1) + screens('slip', t0, t1) + passes('slip', 0, 99, t0, t1) + [ring('X4', S(40), W(40, 'slips'), RED, 1.0, True),
                                                                                    proute('O4', msl['slip'], msl['gather'], msl['slip'] - 0.1, msl['p_slip'] + 0.4)])
    item('caption', S(40), W(40, 'slips') - 0.1, text="THE SCREENER'S DEFENDER JUMPS OUT TO SWITCH", tone='white')
    item('caption', W(40, 'slips'), t1, text='THE SCREENER SLIPS TO THE RIM · BEFORE CONTACT')
    t0, t1 = seg(41)
    clip('12-slip-fin', t0, t1, 'slip', [(t0, msl['p_slip'] + 0.4), (t1 - 0.2, msl['layup_in'] + 0.4)], same(CAM_L, t0, t1),
         std('slip', t0, t1) + [ring('O4', S(41), t1, GOLD, 1.0, True)])
    item('caption', S(41), t1, text='THE SWITCH IS LATE · THE SLIP IS OPEN')
    t0, t1 = seg(42)
    clip('12-mismatch', t0, t1, 'mismatch', [(t0, mmm['switch'] - 0.6), (W(42, 'Seal'), mmm['seal'] + 0.3), (t1 - 0.2, mmm['layup_in'] + 0.3)], same(CAM_L, t0, t1),
         std('mismatch', t0, t1) + [ring('X2', W(42, 'smaller') - 0.2, t1, RED, 0.95), ring('O4', W(42, 'smaller') - 0.2, t1, GOLD, 1.0, True)],
         [pin('O4', 'MISMATCH', W(42, 'smaller'), W(42, 'Seal') + 0.6, 'gold')])
    item('caption', S(42), W(42, 'Seal') - 0.1, text='A CLEAN SWITCH: A SMALLER DEFENDER ON THE SCREENER', tone='white')
    item('caption', W(42, 'Seal'), t1, text='SEAL HIM ON THE BLOCK · ATTACK THE MISMATCH')
    t0 = seg(39)[0]
    mv('slip', 0.0, msl['go'] - 0.8, t0, seg(39)[1], same(CAM_L, t0, seg(39)[1]), markers(t0, seg(39)[1]) + screens('slip', t0, seg(39)[1]), sid='12-in')

    # =========================================================================================== 13 SECONDARY
    chapter(13, 43, 'SECONDARY ACTIONS', 'The stagger keeps working.')
    t0, t1 = seg(43)
    mv('pnr', 0.6, mp['go'], t0, t1, same(CAM_L, t0, t1), markers(t0, t1) + screens('pnr', t0, t1), sid='13-in')
    t0, t1 = seg(44)
    clip('13-recover', t0, t1, 'pnr', [(t0, mp['go']), (t1, mp['recover'] + 0.5)], same(CAM_L, t0, t1),
         std('pnr', t0, t1) + [ring('X2', W(44, 'recovers') - 0.2, t1, RED, 1.0, True)])
    item('caption', S(44), t1, text='THE CATCH · THE DEFENSE RECOVERS · NO SHOT', tone='white')
    t0, t1 = seg(45)
    clip('13-bs', t0, t1, 'pnr', [(t0, mp['recover'] + 0.4), (t1, mp['drive'] + 0.7)], same(CAM_L, t0, t1),
         markers(t0, t1) + [scr('O5', pfrom=mp['bs'], pto=mp['roll']), ring('O5', S(45), t1, GOLD, 1.0, True),
                            proute('O5', mp['recover'] + 0.1, mp['bs'], mp['recover'] + 0.4, mp['bs'] + 0.2)])
    item('caption', S(45), W(45, 'Pick') - 0.1, text='THE SECOND SCREENER FOLLOWS THE BALL · BALL SCREEN')
    item('caption', W(45, 'Pick'), t1, text='PICK AND ROLL AGAINST A MOVING DEFENSE')
    t0, t1 = seg(46)
    clip('13-roll', t0, t1, 'pnr', [(t0, mp['drive'] + 0.6), (t1 - 0.2, mp['layup_in'] + 0.4)], same(CAM_L, t0, t1),
         std('pnr', t0, t1) + [ring('X5', S(46), W(46, 'roller'), RED, 1.0, True), ring('O5', W(46, 'roller'), t1, GOLD, 1.0, True),
                               proute('O5', mp['roll'], mp['gather'], mp['drive'] + 0.6, mp['layup'])])
    item('caption', S(46), W(46, 'stagger') - 0.1, text='HELP STEPS UP · ROLLER OPEN')
    item('caption', W(46, 'stagger'), t1, text='THE STAGGER KEEPS WORKING AFTER THE FIRST CATCH')

    # =========================================================================================== 14 COMMON MISTAKES
    chapter(14, 47, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(47, 'm-close', 'straight', 'SCREENS TOO CLOSE: ONE DEFENDER GUARDS BOTH', 'ABOUT 4 METRES APART', ['X5'], ['O4', 'O5']),
            (49, 'm-angle', 'straight', 'WRONG ANGLE: HE SLIDES PAST, NO CONTACT', 'SCREEN HIS PATH', ['O4'], ['O4']),
            (51, 'm-moving', 'straight', 'MOVING SCREEN: OFFENSIVE FOUL', 'COMPLETELY STILL BEFORE THE CONTACT', ['O5'], ['O5']),
            (53, 'm-early', 'straight', 'POOR TIMING: HE LEAVES BEFORE THE SCREEN', 'WAIT · SET UP YOUR MAN · GO', ['O2'], ['O2']),
            (55, 'm-blind', 'fade', 'RUNNING WITHOUT READING', 'HE CUTS UNDER → FADE', ['X2'], ['O2']),
            (57, 'm-force', 'slip', 'PREDETERMINED: A CONTESTED THREE', 'TAKE WHAT THE DEFENSE GIVES YOU', ['O4'], ['O4'])]
    extra = {
        'm-close': lambda t0, t1, k: [seg_line((-2.6, 2.45), (-3.3, 3.95), S(k), t1, RED), ftext('1.5 M', -2.2, 3.4, S(k), t1, 0.55, RED)],
        'm-angle': lambda t0, t1, k: [ring('X2', W(49, 'slides') - 0.2, t1, RED, 1.0, True)],
        'm-moving': lambda t0, t1, k: [],
        'm-early': lambda t0, t1, k: [ring('O4', S(k), t1, RED, 0.9)],
        'm-blind': lambda t0, t1, k: [{**blocked(-4.0, 4.6, None, None), 'pfrom': M['m-blind']['stuck'] - 1.0, 'pto': DUR['m-blind']}],
        'm-force': lambda t0, t1, k: [ring('O2', S(k), t1, RED, 1.0), glow(-1.35, 2.2, S(k), t1, 1.2)],
        ('straight', 47): lambda t0, t1, k: [seg_line((-2.6, 2.45), (-3.55, 6.15), S(k), t1), ftext('≈ 4 M', -2.25, 4.3, S(k), t1, 0.6, GOLD)],
    }
    starts = {'m-close': M['m-close']['go'] - 0.8, 'm-angle': M['m-angle']['go'] - 0.5, 'm-moving': M['m-moving']['go'] + 0.4,
              'm-early': 0.0, 'm-blind': M['m-blind']['go'] - 0.6, 'm-force': M['m-force']['go'] - 0.4}
    goods = {47: ms['go'] - 0.3, 49: ms['go'] + 0.2, 51: ms['off1'] + 0.3, 53: ms['set1'] - 0.3, 55: mf['go'] - 0.2, 57: msl['go'] - 0.3}
    for n, (k, bad, good, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            DG = DUR[play]
            p0 = starts[play] if kind == 'mistake' else goods[k]
            ov = std(play, t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            ex = extra.get(play if kind == 'mistake' else (play, k))
            if ex:
                ov += ex(t0, t1, kk)
            sc = []
            if bad == 'm-moving' and kind == 'mistake':
                sc = [pin('O5', 'OFFENSIVE FOUL', None, None, 'red')]
                sc[0]['pfrom'], sc[0]['pto'] = M['m-moving']['foul'] - 0.1, DG
            p_end = DG if kind == 'mistake' else min(DG, p0 + (t1 - t0) + 0.6)
            clip(f'14-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1 - 0.15, p_end)], same(CAM_L, t0, t1), ov, sc)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 15 TAKEAWAYS + OUTRO
    chapter(15, 59, 'KEY TAKEAWAYS', 'Screen, wait, read.')
    t0 = cut['ch15']
    cut['outro'] = r3(S(60) - 0.35)
    t1 = cut['outro']
    clip('15-sum', t0, t1, 'straight', [(t0, DUR['straight']), (t1, DUR['straight'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='THE STAGGER SCREEN', items=[
        {'text': 'SPACE THE FLOOR', 'at': r3(W(59, 'Space') - 0.1)}, {'text': '4 M BETWEEN LEGAL SCREENS', 'at': r3(W(59, 'Four') - 0.1)},
        {'text': 'WAIT · SET UP YOUR MAN · RUN TIGHT', 'at': r3(W(59, 'Wait') - 0.1)}, {'text': 'READ HIM ON THE FIRST SCREEN', 'at': r3(W(59, 'Read') - 0.1)},
        {'text': 'TAKE WHAT THE DEFENSE GIVES YOU', 'at': r3(W(59, 'take') - 0.1)}])
    clip('15-end', t1, END, 'straight', [(t1, DUR['straight']), (END, DUR['straight'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch15'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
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

    ep = {'id': 'e2al-030-stagger-screen', 'title': 'E2A LEARN 030 - The Stagger Screen', 'fps': 30, 'voice': voice,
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al030.fit.words.json'))
    ap.add_argument('--voice', default='e2al030/voice.wav')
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
