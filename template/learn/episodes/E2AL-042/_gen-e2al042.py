#!/usr/bin/env python3
"""E2A LEARN 042 - How to Attack a Triangle-and-Two Defense (E2AL-042). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Edit system of E2AL-030 (audio-first).

Every cut, slow motion and graphic is anchored to the fitted narration words (e2al042.fit.words.json, produced by _voice.py
from the ONE Nathaniel take). Plays: plays.py (the OFFENSE view of E2AL-040: learn/lib/tri2.py on boxone.py of E2AL-032).
Hybrid visual language (shared with E2AL-032): the TRIANGLE (X3 X4 X5) = white zone links + faint hull, the CHASERS (X1 X2)
= gold lock ring + tether to their target, temporary help = dashed white route out and back.

  python3 learn/episodes/E2AL-042/_gen-e2al042.py --voice e2al042/mix.final.wav --out /tmp/e2al42/props.json [--meta M.json]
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
PL = {k.replace('e2al42-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Recognizing the defense', 'Attacking the three-player zone', 'Using the targets as decoys', 'Screening the individual defenders',
            'Attacking through the high post', 'Creating dynamic overloads', 'Secondary playmaking', 'Reintroducing the targets',
            'Common mistakes', 'Complete game situations']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 10.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.09))           # point list on the right
CAM_LEFT = cam(COURT, safe=(0.36, 0.03, 0.12, 0.09))            # panel / name card on the left
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
CAM_R = cam((-2.2, 7.3, -0.1, 9.6), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))   # the right side (target 2)
CAM_L = cam((-7.3, 2.2, -0.1, 9.6), pitch=40, safe=(0.05, 0.05, 0.13, 0.15))   # the left side
CAM_INTRO = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
CAM_GAME = {**CAM_MAIN, 'yaw': -14, 'pitch': 31, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.55, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=RED: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
protect = lambda fr, to, ids=('X3', 'X4'): {'type': 'protect', 'ids': list(ids), 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}


def tri(fr, to, op=0.5):
    """the triangle (E2AL-032 family look): white links X3-X5-X4 + X3-X4, a faint hull"""
    return {'type': 'zoneLinks', 'chains': [['X3', 'X5', 'X4'], ['X3', 'X4']], 'color': WHITE, 'opacity': op, 'width': 0.07, 'gap': 0.55,
            'hull': True, 'hullOpacity': 0.06, 'from': fr, 'to': to}


tether = lambda fr, to, a, b: {'type': 'tether', 'a': a, 'b': b, 'rest': 2.2, 'snap': 4.6, 'from': fr, 'to': to}
lock = lambda fr, to, p: {'type': 'lockRing', 'player': p, 'color': GOLD, 'size': 0.95, 'from': fr, 'to': to}


def chase_ov(fr, to, pairs=(('X1', 'O1'), ('X2', 'O2'))):
    """the chasers (E2AL-032 family look): gold lock ring + a tether to the man each one guards"""
    out = []
    for x, o in pairs:
        out += [tether(fr, to, x, o), lock(fr, to, x)]
    return out


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]


def pairs_at(k, t):
    """chaser -> man at play time t (start + switches; the m-screen mistake logs X4 -> O2)"""
    pr = dict(PL[k]['learnMeta']['box']['chasers'])
    for g in PL[k]['learnMeta'].get('guardLog', []):
        if g['t'] <= t and g['x'] in ('X1', 'X2'):
            pr[g['x']] = g['o']
    return tuple(sorted(pr.items()))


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

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    B = lambda k: r3(S(k) - 0.25)
    CH = lambda k: r3(Ee(k - 1) + 0.3)
    FIRST = [0, 8, 15, 20, 26, 32, 36, 40, 46, 58]
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0] if k else r3(S(0) - 0.1)
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def scr_ov(play):
        """screen indicator while each screen is set"""
        out = []
        for s in PL[play]['learnMeta'].get('stagger', {}).get('screens', []):
            out.append({'type': 'screen', 'player': s['screener'], 'n': 1, 'flat': True, 'pfrom': s['t_set'] - 0.2, 'pto': min(s['t_off'], DUR[play])})
        return out

    def std(play, t0, t1, p0=0.0, p1=99.0, links=True, triangle=True):
        """markers + passes + screens + the hybrid layer (triangle + chaser links, following the switches)"""
        out = markers(t0, t1) + passes(play, 0, 99, t0, t1) + scr_ov(play)
        if triangle:
            out.append(tri(t0, t1))
        if links:
            sw = sorted({g['t'] for g in PL[play]['learnMeta'].get('guardLog', []) if g['x'] in ('X1', 'X2')})
            cuts = [p0] + [t for t in sw if p0 < t < p1] + [p1]
            for a, b in zip(cuts, cuts[1:]):
                for x, o in pairs_at(play, a + 1e-3):
                    out.append({**tether(None, None, x, o), 'pfrom': a, 'pto': b})
                    out.append({**lock(None, None, x), 'pfrom': a, 'pto': b})
        for h in PL[play]['learnMeta'].get('box', {}).get('help', []):      # temporary help: out and back, dashed
            out.append({'type': 'route', 'player': h['x'], 't0': r3(h['t0'] - 0.05), 't1': r3(h['t_back']), 'color': WHITE, 'dashed': True,
                        'consume': True, 'pfrom': h['t0'] - 0.1, 'pto': h['t_back'] + 0.4})
        return out

    def mv(play, p0, p1, t0, t1, cams=None, ov=(), scr_=(), sid=None, hold0=0.0, **kw):
        v = (p1 - p0) / max(1e-3, t1 - t0)
        if not hold0 and 0.15 < v < 0.55:          # no long creeping slow motion: hold the first frame, then play at 0.62x
            hold0 = (t1 - t0) - (p1 - p0) / 0.62
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams or same(CAM_MAIN, t0, t1), list(ov), list(scr_), **kw)

    def run(play, p0, t0, t1, cams=None, extra=(), scr_=(), sid=None, std_kw=None, **kw):
        """real-time playback from play time p0 (speed 1, freezes on the last frame)"""
        p1 = min(DUR[play], p0 + (t1 - t0))
        return mv(play, p0, p1, t0, t1, cams, std(play, t0, t1, **(std_kw or {})) + list(extra), scr_, sid, **kw)

    G = lambda play: M[play]
    mg, mdc, msc, mbs, mts = M['gaps'], M['decoy'], M['scr-chaser'], M['bscreen'], M['tslip']

    # =========================================================================================== INTRO + 01 RECOGNIZING
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  OFFENSE  ·  AGAINST ZONE DEFENSE', title=['HOW TO ATTACK THE', 'TRIANGLE-AND-TWO'],
         sub="Two chasers, three in a zone. Beat it with five.", code='E2AL-042')
    cut['ch1'] = r3(S(0) - 0.1)
    t0, t1 = 0.0, B(1)
    clip('00-open', t0, t1, 'recog', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, 0.9)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_MAIN)],
         markers(S(0) - 0.4, t1) + chase_ov(W(0, 'Two') - 0.1, t1) + [tri(W(0, 'three') - 0.1, t1)],
         [pin('O1', 'TARGET', W(0, 'best') - 0.2, t1, 'gold'), pin('O2', 'TARGET', W(0, 'best') - 0.2, t1, 'gold')], maxv=0.4)
    t0, t1 = seg(1)
    mv('gaps', 0.0, 2.6, t0, t1, same(CAM_PANEL, t0, t1), std('gaps', t0, t1), sid='00-what')
    item('point', S(1) - 0.2, t1 + 0.1, heading='The triangle-and-two', items=[
        {'text': 'Two chasers take away two creators', 'at': r3(W(1, 'take') - 0.05)},
        {'text': 'It dares the other three to beat it', 'at': r3(W(1, 'dare') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(2)
    mg1 = M['g1']
    clip('00-five', t0, t1, 'g1', [(t0, mg1['p_hp'] - 0.6), (t1, mg1['layup_in'] + 0.2)], same(CAM_MAIN, t0, t1),
         std('g1', t0, t1) + [ring(p, W(2, 'five') - 0.2, t1, GOLD, 0.9) for p in OFF])
    item('caption', S(2), t1, text='NOT WITH TWO · BEAT IT WITH FIVE')   # V2 SYS-7: one caption (the first one was 0.56 s)

    item('chapter', B(3), S(3) + 1.3, n=1, total=NCH, title='RECOGNIZING THE DEFENSE', sub='Who follows, who stays.')
    mrc = M['recog']
    t0, t1 = seg(3)
    mv('recog', 0.6, mrc['cut2'] + 0.5, t0, t1, same(CAM_MAIN, t0, t1), std('recog', t0, t1, links=False, triangle=False)
       + [ring('O1', W(3, 'Send') - 0.2, t1, GOLD, 0.95, True), ring('O2', W(3, 'Send') - 0.2, t1, GOLD, 0.95, True)], sid='01-send')
    item('caption', S(3), t1, text='SEND BOTH CREATORS THROUGH THE LANE')
    t0, t1 = seg(4)
    mv('recog', mrc['cut2'] + 0.5, 7.4, t0, t1, same(CAM_MAIN, t0, t1), std('recog', t0, t1, triangle=False),
       sid='01-who', scr_=[pin('X1', 'CHASER', W(4, 'chasers') - 0.3, t1, 'gold'), pin('X2', 'CHASER', W(4, 'chasers') - 0.3, t1, 'gold')])
    item('caption', S(4), t1, text='ONLY THEIR TWO DEFENDERS FOLLOW: THE CHASERS')
    t0, t1 = seg(5)
    mv('recog', 7.4, mrc['through'] + 1.0, t0, t1, same(CAM_MAIN, t0, t1), std('recog', t0, t1)
       + [ring(p, W(5, 'triangle') - 0.2, t1, WHITE, 0.95) for p in ('X3', 'X4', 'X5')], sid='01-tri')
    item('caption', S(5), t1, text='THE OTHER THREE HOLD A TRIANGLE · ONE TOP, TWO LOW', tone='white')
    t0, t1 = seg(6)
    mf = M['force']
    mv('force', 0.0, mf['p_force'] - 0.05, t0, t1, same(CAM_R, t0, t1), std('force', t0, t1) + [protect(W(6, 'triangle') - 0.2, t1, ('X4', 'X5'))],
       sid='01-want', scr_=[pin('X2', 'DENY', W(6, 'denies') - 0.2, t1, 'white')])
    item('caption', S(6), t1, text='THE CHASER DENIES · THE TRIANGLE HELPS BEHIND HIM', tone='white')
    t0, t1 = seg(7)
    clip('01-force', t0, t1, 'force', [(t0, mf['p_force'] - 0.05), (t1, DUR['force'])], same(CAM_R, t0, t1, 0.93),
         std('force', t0, t1) + [ring('X2', S(7), t1, RED, 1.0, True)], maxv=0.8)
    item('verdict', S(7) - 0.2, t1, kind='mistake', label='THE PASS THEY WANT', hold=1.4)
    item('caption', S(7) + 0.4, t1, text='A FORCED PASS TO A TARGET IS A TURNOVER WAITING', tone='red')

    # =========================================================================================== 02 THE THREE-PLAYER ZONE
    chapter(2, 8, 'ATTACKING THE THREE-PLAYER ZONE', 'Three defenders, five spots.')
    t0, t1 = seg(8)
    mv('gaps', 0.0, mg['p_wing'] + 0.6, t0, t1, same(CAM_MAIN, t0, t1), std('gaps', t0, t1)
       + [glow(x, y, S(8) + 0.3 * i, t1, 1.1) for i, (x, y) in enumerate([(0.0, 5.6), (-6.6, 1.3), (-3.3, 1.0), (6.6, 1.3), (-5.3, 6.8)])], sid='02-five')
    item('caption', S(8), t1, text='THREE DEFENDERS CANNOT GUARD FIVE SPOTS')
    t0, t1 = seg(9)
    clip('02-hp', t0, t1, 'gaps', [(t0, mg['flash'] - 0.8), (t1, mg['p_hp_c'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('gaps', t0, t1) + [glow(0.0, 5.6, S(9), t1, 1.3)], [pin('O5', 'HIGH POST', W(9, 'high') - 0.2, t1, 'gold')])
    item('caption', S(9), t1, text='A PASSER AT THE HIGH POST · MIDDLE OF THE TRIANGLE')
    t0, t1 = seg(10)
    clip('02-corner', t0, t1, 'gaps', [(t0, mg['p_wing'] - 0.2), (t1, mg['p_corner'] + 0.9)], same(CAM_L, t0, t1),
         std('gaps', t0, t1) + [ring('O4', S(10), t1, GOLD, 0.95), ring('X3', W(10, 'low') - 0.2, t1, WHITE, 1.0, True), protect(W(10, 'rim') - 0.2, t1)])
    item('caption', S(10), t1, text='FILL THE CORNERS · THE LOWS GUARD RIM AND BASELINE')   # V2 SYS-7: one caption (0.24 s)
    mo = M['overload']
    t0, t1 = seg(11)
    clip('02-short', t0, t1, 'overload', [(t0, mo['p_corner'] + 0.2), (t1, mo['p_post'] + 0.5)], same(CAM_R, t0, t1),
         std('overload', t0, t1) + [space(2.9, 0.9, S(11), t1, 0.9), ring('X4', S(11), t1, WHITE, 1.0)], [pin('O5', 'SHORT CORNER', W(11, 'short') - 0.2, t1, 'gold')])
    item('caption', S(11), t1, text='THE SHORT CORNER: BEHIND THE LOW DEFENDER')
    t0, t1 = seg(12)
    clip('02-gaps', t0, t1, 'gaps', [(t0, mg['p_corner'] - 0.2), (t1, mg['p_back'] + 1.0)], same(CAM_MAIN, t0, t1), std('gaps', t0, t1))
    item('caption', S(12), W(12, 'Every') - 0.1, text='CUT AND REVERSE')
    item('caption', W(12, 'Every'), t1, text='EVERY PASS STRETCHES THE TRIANGLE')
    t0, t1 = seg(13)
    clip('02-up', t0, t1, 'gaps', [(t0, mg['p_hp'] - 0.4), (t1, DUR['gaps'])], same(CAM_LEFT, t0, t1),
         std('gaps', t0, t1) + [space(x, y, W(13, w) - 0.2, t1, 0.9) for (x, y, w) in [(-5.3, 6.8, 'wings'), (5.3, 6.8, 'wings'), (-2.4, 5.8, 'elbows'),
                                                                                       (2.4, 5.8, 'elbows'), (0.0, 5.6, 'high')]])
    item('name', S(13) - 0.2, t1, text='ONE HIGH, TWO LOW', sub='Attack the wings, the elbows, the high post', kicker='POINT UP')
    mi = M['inv']
    t0, t1 = seg(14)
    clip('02-down', t0, t1, 'inv', [(t0, mi['p_corner'] - 0.4), (t1, mi['layup_in'] + 0.3)], same(CAM_LEFT, t0, t1),
         std('inv', t0, t1) + [space(-3.3, 1.0, W(14, 'baseline') - 0.2, t1, 1.0), space(3.3, 1.0, W(14, 'baseline') - 0.2, t1, 1.0)])
    item('name', S(14) - 0.2, t1, text='TWO HIGH, ONE LOW', sub='Attack the baseline and the short corners', kicker='POINT DOWN', tone='white')

    # =========================================================================================== 03 DECOYS
    chapter(3, 15, 'TARGETS AS DECOYS', "They don't need the ball to hurt you.")
    t0, t1 = seg(15)
    mv('decoy', 0.0, mdc['clear'], t0, t1, same(CAM_MAIN, t0, t1), std('decoy', t0, t1)
       + [ring('O1', S(15), t1, GOLD, 0.95), ring('O2', S(15), t1, GOLD, 0.95)], sid='03-in')
    item('caption', S(15), t1, text='THE TARGETS HURT YOU WITHOUT THE BALL')
    t0, t1 = seg(16)
    mv('decoy', mdc['clear'], 4.4, t0, t1, same(CAM_MAIN, t0, t1), std('decoy', t0, t1) + [ring('O1', S(16), t1, GOLD, 1.0, True)], sid='03-weak')
    item('caption', S(16), t1, text='ONE TARGET TO THE WEAK SIDE · HIS CHASER GOES WITH HIM')
    t0, t1 = seg(17)
    mv('decoy', 4.4, mdc['flash'] - 0.3, t0, t1, same(CAM_MAIN, t0, t1), std('decoy', t0, t1)
       + [ring('O2', S(17), t1, GOLD, 1.0, True), ring('X1', W(17, 'Two') - 0.2, t1, WHITE, 1.0), ring('X2', W(17, 'Two') - 0.2, t1, WHITE, 1.0)], sid='03-clear')
    item('caption', S(17), W(17, 'Two') - 0.1, text='THE OTHER STAYS FAR AWAY')
    item('caption', W(17, 'Two'), t1, text='TWO DEFENDERS OUT OF THE ACTION', tone='white')
    t0, t1 = seg(18)
    mv('decoy', mdc['flash'] - 0.3, mdc['shot'] + 0.3, t0, t1, same(CAM_L, t0, t1), std('decoy', t0, t1)
       + [ring(p, S(18), t1, GOLD, 0.9) for p in ('O3', 'O4', 'O5')], sid='03-3v3')
    item('caption', S(18), t1, text='NOW IT IS THREE ON THREE · ALL THE SPACE ON THE BALL SIDE')
    t0, t1 = seg(19)
    mv('decoy', mdc['shot'] + 0.3, DUR['decoy'], t0, t1, same(CAM_LEFT, t0, t1), std('decoy', t0, t1), sid='03-rule')
    item('name', S(19) - 0.2, t1, text='MOVE WITH A PURPOSE', sub='Purposeful movement beats demanding the ball', kicker='THE DECOY RULE')

    # =========================================================================================== 04 SCREENING
    chapter(4, 20, 'SCREENING THE INDIVIDUAL DEFENDERS', 'Make the defense talk.')
    t0, t1 = seg(20)
    mv('scr-chaser', 0.0, msc['set'] - 0.05, t0, t1, same(CAM_R, t0, t1), std('scr-chaser', t0, t1), sid='04-in')
    item('caption', S(20), t1, text='USE THE TARGETS IN SCREENS · MAKE THE DEFENSE TALK')
    t0, t1 = seg(21)
    mv('scr-chaser', msc['set'] - 0.05, msc['set'] + 0.2, t0, t1, same(push(CAM_R, 0.92), t0, t1, 0.95), std('scr-chaser', t0, t1)
       + [ring('O5', S(21), t1, GOLD, 1.0, True)], sid='04-legal')
    item('badge', S(21) - 0.1, t1, text='FREEZE', tone='white')
    item('point', S(21) - 0.2, t1 + 0.1, heading='A legal screen', items=[
        {'text': 'Feet set', 'at': r3(W(21, 'feet') - 0.05)}, {'text': 'Arms in', 'at': r3(W(21, 'arms') - 0.05)},
        {'text': 'Still before contact', 'at': r3(W(21, 'still') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(22)
    clip('04-chaser', t0, t1, 'scr-chaser', [(t0, msc['set'] + 0.2), (t1, msc['shot'] + 0.6)], same(CAM_R, t0, t1),
         std('scr-chaser', t0, t1) + [ring('O5', W(22, 'screener') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X5', 'HELP', W(22, 'help') - 0.2, W(22, 'screener'), 'white')])
    item('caption', S(22), W(22, 'and') - 0.1, text='SCREEN A CHASER · THE ZONE HELPS')
    item('caption', W(22, 'and'), t1, text='THE SCREENER IS OPEN')
    t0, t1 = seg(23)
    clip('04-ball', t0, t1, 'bscreen', [(t0, mbs['set'] - 0.7), (t1, mbs['layup_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('bscreen', t0, t1) + [ring('O2', S(23), t1, GOLD, 0.95)])
    item('caption', S(23), W(23, 'so') - 0.1, text='TARGET BALL SCREEN · HIS CHASER STAYS')
    item('caption', W(23, 'so'), t1, text='THE BALL HANDLER TURNS THE CORNER')
    t0, t1 = seg(24)
    clip('04-slip', t0, t1, 'tslip', [(t0, mts['set'] - 1.0), (t1, mts['layup_in'] + 0.4)], same(CAM_MAIN, t0, t1), std('tslip', t0, t1),
         [{**pin('O1', 'SLIP', None, None, 'gold'), 'pfrom': mts['slip'], 'pto': mts['layup_in']}])
    item('caption', S(24), W(24, 'Slip') - 0.1, text='TARGET SCREENS TARGET: THE CHASERS MUST SWITCH')
    item('caption', W(24, 'Slip'), t1, text='SLIP IT BEFORE THE SWITCH IS CALLED')
    mb2 = M['backdoor2']
    t0, t1 = seg(25)
    clip('04-bd', t0, t1, 'backdoor2', [(t0, mb2['plant'] - 1.0), (t1, mb2['layup_in'] + 0.2)], same(CAM_R, t0, t1),
         std('backdoor2', t0, t1) + [ring('X2', S(25), t1, RED, 1.0, True)], [pin('O2', 'BACKDOOR', W(25, 'backdoor') - 0.3, t1, 'gold')])
    item('caption', S(25), t1, text='THE CHASER OVERPLAYS THE DENIAL: GO BACKDOOR')

    # =========================================================================================== 05 HIGH POST
    chapter(5, 26, 'ATTACKING THROUGH THE HIGH POST', 'Catch, face, read.')
    mh = M['hp-shot']
    t0, t1 = seg(26)
    mv('hp-shot', 0.0, mh['p_hp'] - 0.1, t0, t1, same(CAM_MAIN, t0, t1), std('hp-shot', t0, t1) + [glow(0.0, 5.6, S(26), t1, 1.4)], sid='05-heart')
    item('caption', S(26), t1, text='THE HIGH POST: HEART OF THE TRIANGLE')
    t0, t1 = seg(27)
    mv('hp-shot', mh['p_hp'] - 0.1, mh['p_hp'] + 0.9, t0, t1, same(push(CAM_MAIN, 0.92), t0, t1), std('hp-shot', t0, t1), sid='05-catch',
       scr_=[pin('O5', 'FACE THE RIM', W(27, 'face') - 0.2, t1, 'gold')])
    item('caption', S(27), t1, text='CATCH ON THE FREE-THROW LINE · FACE UP')
    t0, t1 = seg(28)
    clip('05-shoot', t0, t1, 'hp-shot', [(t0, mh['p_hp'] + 0.9), (t1, DUR['hp-shot'])], same(CAM_MAIN, t0, t1), std('hp-shot', t0, t1))
    item('caption', S(28), t1, text='NOBODY STEPS UP: SHOOT IT')
    m2 = M['hp-base']
    t0, t1 = seg(29)
    clip('05-base', t0, t1, 'hp-base', [(t0, m2['step'] - 0.6), (t1, m2['layup_in'] + 0.2)], same(CAM_MAIN, t0, t1),
         std('hp-base', t0, t1) + [ring('X3', W(29, 'steps') - 0.3, t1, RED, 1.0, True), ring('O4', W(29, 'baseline') - 0.2, t1, GOLD, 0.95)])
    item('caption', S(29), t1, text='A LOW DEFENDER STEPS UP: THE BASELINE CUTTER BEHIND HIM')
    m3 = M['hp-kick']
    t0, t1 = seg(30)
    clip('05-kick', t0, t1, 'hp-kick', [(t0, m3['p_kick'] - 0.9), (t1, m3['shot'] + 0.5)], same(CAM_MAIN, t0, t1),
         std('hp-kick', t0, t1) + [ring('O3', W(30, 'kick') - 0.2, t1, GOLD, 0.95)])
    item('caption', S(30), t1, text='THE WEAK SIDE HELPS: KICK IT OUT')
    m4 = M['hp-drive']
    t0, t1 = seg(31)
    clip('05-drive', t0, t1, 'hp-drive', [(t0, m4['drive'] - 0.6), (t1, m4['layup_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('hp-drive', t0, t1) + [ring('O5', S(31), t1, GOLD, 0.95)])
    item('caption', S(31), t1, text='OR ATTACK THE GAP OFF THE DRIBBLE')

    # =========================================================================================== 06 OVERLOADS
    chapter(6, 32, 'CREATING DYNAMIC OVERLOADS', 'Make one defender choose.')
    t0, t1 = seg(32)
    clip('06-set', t0, t1, 'overload', [(t0, 0.2), (t1, mo['p_corner'] + 0.5)], same(CAM_R, t0, t1),
         std('overload', t0, t1) + [ring('O3', W(32, 'wing') - 0.2, t1, GOLD, 0.9), ring('O4', W(32, 'corner') - 0.2, t1, GOLD, 0.9),
                                    ring('O5', W(32, 'short') - 0.2, t1, GOLD, 0.9)])
    item('caption', S(32), t1, text='OVERLOAD ONE SIDE: WING · CORNER · SHORT CORNER')
    t0, t1 = seg(33)
    clip('06-choose', t0, t1, 'overload', [(t0, mo['p_corner'] + 0.5), (t1, mo['layup_in'] + 0.3)], same(CAM_R, t0, t1),
         std('overload', t0, t1) + [ring('X4', S(33), t1, RED, 1.0, True)], [pin('X4', '?', W(33, 'choose') - 0.3, t1, 'white')], maxv=0.8)
    item('caption', S(33), W(33, 'Someone') - 0.1, text='ONE LOW DEFENDER · CORNER AND SHORT CORNER', tone='white')
    item('caption', W(33, 'Someone'), t1, text='SOMEONE HAS TO CHOOSE')
    mr = M['overload-rev']
    t0, t1 = seg(34)
    mv('overload-rev', 0.0, mr['taken'] - 0.3, t0, t1, same(CAM_MAIN, t0, t1), std('overload-rev', t0, t1), sid='06-weak',
       scr_=[pin('X1', 'BUSY', W(34, 'chasers') - 0.3, t1, 'white'), pin('X2', 'BUSY', W(34, 'chasers') - 0.3, t1, 'white')])
    item('caption', S(34), t1, text='TARGETS MOVING ON THE OTHER SIDE · THE CHASERS CANNOT HELP')
    t0, t1 = seg(35)
    clip('06-rev', t0, t1, 'overload-rev', [(t0, mr['taken'] - 0.3), (t1, DUR['overload-rev'])], same(CAM_MAIN, t0, t1),
         std('overload-rev', t0, t1) + [ring('X3', S(35), W(35, 'Reverse'), WHITE, 1.0)])
    item('caption', S(35), W(35, 'Reverse') - 0.1, text="THE TRIANGLE SHIFTS IN TIME: DON'T FORCE IT", tone='white')
    item('caption', W(35, 'Reverse'), t1, text='REVERSE THE BALL')

    # =========================================================================================== 07 SECONDARY PLAYMAKING
    chapter(7, 36, 'SECONDARY PLAYMAKING', 'The other three must create.')
    t0, t1 = seg(36)
    mv('g1', 0.0, 4.4, t0, t1, same(CAM_PANEL, t0, t1), std('g1', t0, t1), sid='07-in')
    item('point', S(36) - 0.2, t1 + 0.1, heading='Secondary creators', items=[
        {'text': 'The defense stops two players', 'at': r3(W(36, 'stop') - 0.05)},
        {'text': 'The other three must create', 'at': r3(W(36, 'other') - 0.05), 'tone': 'white'}])
    mp = M['pnr']
    t0, t1 = seg(37)
    clip('07-pnr', t0, t1, 'pnr', [(t0, 0.3), (t1, mp['layup_in'] + 0.3)], same(CAM_MAIN, t0, t1),
         std('pnr', t0, t1) + [ring('X5', W(37, 'alone') - 0.3, t1, RED, 1.0, True)])
    item('caption', S(37), W(37, 'The') - 0.1, text='PICK AND ROLL BETWEEN TWO NON-TARGETS')
    item('caption', W(37, 'The'), t1, text='THE TOP DEFENDER IS ALONE AGAINST TWO', tone='white')
    mc = M['creator']
    t0, t1 = seg(38)
    clip('07-kick', t0, t1, 'creator', [(t0, mc['drive'] - 0.6), (t1, mc['shot'] + 0.6)], same(CAM_L, t0, t1),
         std('creator', t0, t1) + [ring('O4', W(38, 'kicks') - 0.2, t1, GOLD, 0.95)])
    item('caption', S(38), t1, text='DRIVE THE GAP · DRAW THE LOW DEFENDER · KICK TO THE CORNER')
    t0, t1 = seg(39)
    mv('hp-base', 0.6, m2['layup_in'] + 0.3, t0, t1, same(CAM_LEFT, t0, t1), std('hp-base', t0, t1), sid='07-five')
    item('name', S(39) - 0.2, t1, text='FIVE THREATS', sub='Three more attackers · the defense runs out of answers', kicker='NOT ONLY THE TARGETS')

    # =========================================================================================== 08 TARGETS BACK
    chapter(8, 40, 'REINTRODUCING THE TARGETS', 'Bring them back at the right moment.')
    ml = M['reloc']
    t0, t1 = seg(40)
    mv('reloc', 0.0, ml['drive'] - 0.05, t0, t1, same(CAM_MAIN, t0, t1), std('reloc', t0, t1)
       + [ring('O1', S(40), t1, GOLD, 0.95, True), ring('O2', S(40), t1, GOLD, 0.95, True)], sid='08-in')
    item('caption', S(40), t1, text='NOW BRING THE TARGETS BACK')
    t0, t1 = seg(41)
    clip('08-reloc', t0, t1, 'reloc', [(t0, ml['drive'] - 0.05), (t1, ml['shot'] + 0.6)], same(CAM_MAIN, t0, t1),
         std('reloc', t0, t1) + [ring('O2', W(41, 'relocates') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(41), t1, text='THE TRIANGLE COLLAPSES · A TARGET RELOCATES TO THE OPEN SPACE')
    ms = M['scr-target']
    t0, t1 = seg(42)
    clip('08-scr', t0, t1, 'scr-target', [(t0, ms['set'] - 0.6), (t1, ms['shot'] + 0.6)], same(CAM_R, t0, t1),
         std('scr-target', t0, t1) + [ring('O2', S(42), t1, GOLD, 0.95)])
    item('caption', S(42), t1, text='SCREEN FOR A TARGET · WHILE THE DEFENSE IS STILL HELPING')
    mx = M['cross']
    t0, t1 = seg(43)
    clip('08-cross', t0, t1, 'cross', [(t0, mx['set'] - 1.0), (t1, mx['shot'] + 0.6)], same(CAM_MAIN, t0, t1), std('cross', t0, t1),
         [{**pin('X2', 'LATE!', None, None, 'white'), 'pfrom': mx['lost'] - 0.2, 'pto': mx['p_wing']}])
    item('caption', S(43), t1, text='THE TARGETS CROSS · THE CALL IS LATE · ONE IS OPEN')
    mbd = M['backdoor']
    t0, t1 = seg(44)
    clip('08-bd', t0, t1, 'backdoor', [(t0, mbd['plant'] - 0.5), (t1, mbd['p_dump'] + 0.8)], same(CAM_R, t0, t1),
         std('backdoor', t0, t1) + [ring('X2', S(44), W(44, 'turns') + 0.8, RED, 1.0, True)])
    item('caption', S(44), t1, text='THE CHASER TURNS HIS HEAD: BACKDOOR')
    me = M['extra']
    t0, t1 = seg(45)
    clip('08-extra', t0, t1, 'extra', [(t0, me['drive'] - 0.2), (t1, me['shot'] + 0.6)], same(CAM_MAIN, t0, t1),
         std('extra', t0, t1) + [ring('O2', W(45, 'target') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(45), t1, text='ONE MORE PASS · THE TARGET CATCHES IN RHYTHM')

    # =========================================================================================== 09 COMMON MISTAKES
    chapter(9, 46, 'COMMON MISTAKES', 'The mistake → the right way.')
    MIST = [(46, 'force', 'steal', 'reloc', 0.4, 'FORCING THE PASS TO A TARGET · TURNOVER', 'MOVE THE BALL · THE TARGET MOVES WITHOUT IT', ['X2'], ['O2']),
            (48, 'passive', 'shot', 'creator', mc['drive'] - 1.2, 'CATCH · LOOK FOR A TARGET · NOTHING', 'CATCH · ATTACK THE GAP · MAKE A PLAY', ['O3'], ['O3']),
            (50, 'crowd', 'shot', 'gaps', mg['p_wing'] - 0.3, 'TWO PLAYERS IN THE SAME GAP', 'ONE HIGH · ONE LOW · THE CORNERS FILLED', ['O4', 'O5'], ['O4', 'O5']),
            (52, 'static', 'p_back', 'gaps', mg['flash'] - 1.2, 'A STATIC HIGH POST · HE NEVER GETS THE BALL', 'FLASH TO THE OPEN SPOT AS THE BALL MOVES', ['O5'], ['O5']),
            (54, 'swclean', 'p_back', 'tslip', mts['set'] - 0.9, 'THE SAME SCREEN · AN EASY SWITCH', 'SLIP IT · CHANGE THE SCREENER', ['X1', 'X2'], ['O1']),
            (56, 'rush', 'shot', 'extra', me['p_rev'] - 0.4, 'A CONTESTED SHOT AFTER ONE PASS', 'REVERSE THE BALL · TAKE THE OPEN SHOT', ['O3'], ['O2'])]
    camf = {'force': CAM_R, 'passive': CAM_L, 'creator': CAM_L, 'crowd': CAM_L, 'gaps': CAM_MAIN}
    for n, (k, bad, endm, good, g0, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            if kind == 'mistake':
                pe = min(DUR[bad], M[bad][endm] + 0.6)
                p0 = max(0.0, pe - (t1 - t0))
            else:
                p0 = g0
                pe = min(DUR[good], p0 + (t1 - t0))
            ov = std(play, t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            clip(f'09-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1, pe)], same(camf.get(play, CAM_MAIN), t0, t1), ov)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 10 GAME SITUATIONS
    chapter(10, 58, 'COMPLETE GAME SITUATIONS', 'Game speed, then the read.')
    t0, t1 = seg(58)
    mv('g1', 0.0, 0.6, t0, t1, same(CAM_GAME, t0, t1), markers(t0, t1) + [tri(t0, t1)] + chase_ov(t0, t1), sid='10-in')
    item('caption', S(58), t1, text='THREE POSSESSIONS · GAME SPEED FIRST, THEN THE READ')
    GAMES = [(59, 'g1', 'layup_in', '1 · THE SECONDARY CREATORS ATTACK THE TRIANGLE'),
             (61, 'g2', 'layup_in', '2 · THE TARGETS SCREEN FOR EACH OTHER'),
             (63, 'g3', 'shot', '3 · BALL MOVEMENT FREES A TARGET')]
    for n, (k, g, endm, cap) in enumerate(GAMES):
        mgk = M[g]
        t0, t1 = seg(k)
        pe = min(DUR[g], mgk[endm] + 0.9)
        p0 = max(0.0, pe - (t1 - t0))
        run(g, p0, t0, t1, [key(t0, CAM_GAME), key(t1, push(CAM_GAME, 0.97), 'linear')], sid=f'10-g{n + 1}')
        item('badge', t0 + 0.3, t1, text='GAME SPEED', tone='white')
        item('caption', S(k) + 0.2, t1, text=cap)
    # analysis replays (slow), anchored to the words
    t0, t1 = seg(60)
    clip('10-r1', t0, t1, 'g1', [(t0, mg1['p_hp'] - 1.0), (W(60, 'low') - 0.2, mg1['step'] - 0.2), (W(60, 'baseline'), mg1['p_base'] + 0.2),
                                  (t1, mg1['layup_in'] + 0.5)], same(CAM_MAIN, t0, t1, 0.94),
         std('g1', t0, t1) + [ring('O5', S(60), W(60, 'low'), GOLD, 0.95), ring('X3', W(60, 'low') - 0.2, t1, RED, 1.0, True),
                              ring('O4', W(60, 'baseline') - 0.2, t1, GOLD, 1.0, True)], maxv=0.8)
    item('badge', t0 + 0.1, t1, text='THE READ', tone='white')
    item('caption', S(60), W(60, 'highpost') - 0.1, text='SECONDARY CREATORS ATTACK THE TRIANGLE')
    item('caption', W(60, 'highpost'), t1, text='HIGH-POST CATCH · THE LOW DEFENDER STEPS UP · BASELINE CUT')
    mg2 = M['g2']
    t0, t1 = seg(62)
    clip('10-r2', t0, t1, 'g2', [(t0, mg2['set'] - 1.2), (t1, mg2['layup_in'] + 0.4)], same(CAM_MAIN, t0, t1, 0.94), std('g2', t0, t1),
         [{**pin('O1', 'SLIP', None, None, 'gold'), 'pfrom': mg2['slip'], 'pto': mg2['layup_in']},
          {**pin('X1', 'LATE', None, None, 'white'), 'pfrom': mg2['switch'] - 0.2, 'pto': mg2['switch'] + 1.3}], maxv=0.9)
    item('badge', t0 + 0.1, t1, text='THE READ', tone='white')
    item('caption', S(62), W(62, 'The', 1) - 0.1, text='TARGET SCREENS TARGET')
    item('caption', W(62, 'The', 1), t1, text='LATE SWITCH · THE SCREENER SLIPS TO THE RIM')
    mg3 = M['g3']
    t0, t1 = seg(64)
    clip('10-r3', t0, t1, 'g3', [(t0, mg3['p_rev'] - 0.5), (t1, mg3['shot'] + 0.7)], same(CAM_MAIN, t0, t1, 0.94),
         std('g3', t0, t1) + [{**ring('O2', None, None, GOLD, 1.0, True), 'pfrom': mg3['p_extra'] - 0.3, 'pto': DUR['g3']}])
    item('badge', t0 + 0.1, t1, text='THE READ', tone='white')
    item('caption', S(64), W(64, 'The') - 0.1, text='DRIVE · KICK · EXTRA PASS')
    item('caption', W(64, 'The'), t1, text='THE TRIANGLE SHIFTS EVERY TIME · UNTIL A TARGET IS OPEN')

    cut['summary'] = seg(65)[0]
    cut['outro'] = r3(S(67) - 0.35)
    t0, t1 = cut['summary'], cut['outro']
    clip('10-sum', t0, t1, 'gaps', [(t0, DUR['gaps']), (t1, DUR['gaps'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1) + [tri(t0, t1)])
    item('summary', t0 + 0.1, t1 + 0.4, heading='ATTACK THE TRIANGLE-AND-TWO', items=[
        {'text': 'RECOGNIZE IT', 'at': r3(W(65, 'Recognize') - 0.1)}, {'text': 'ATTACK THE THREE-PLAYER ZONE', 'at': r3(W(65, 'Attack') - 0.1)},
        {'text': 'MOVE AND SCREEN WITH THE TARGETS', 'at': r3(W(65, 'Use') - 0.1)}, {'text': 'EVERYONE CREATES', 'at': r3(W(65, 'Let') - 0.1)},
        {'text': 'BRING THE TARGETS BACK', 'at': r3(W(65, 'Then') - 0.1)}])
    clip('10-end', t1, END, 'gaps', [(t1, DUR['gaps']), (END, DUR['gaps'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1] if n > 1 else 3) + 1.0, (chs[n] if n < NCH else cut['summary']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['summary'], off='OFFENSE 1–5 · TARGETS 1 & 2', **{'def': 'TRIANGLE X3 X4 X5 · CHASERS X1 X2'})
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

    ep = {'id': 'e2al-042-attack-triangle-and-two', 'title': 'E2A LEARN 042 - How to Attack a Triangle-and-Two Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 1, 'title': CHAPTERS[0], 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(2, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'L': CAM_L, 'R': CAM_R, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al042.fit.words.json'))
    ap.add_argument('--voice', default='e2al042/voice.wav')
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
