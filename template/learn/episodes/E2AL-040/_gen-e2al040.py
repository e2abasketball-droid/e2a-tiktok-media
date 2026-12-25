#!/usr/bin/env python3
"""E2A LEARN 040 - The Triangle-and-Two Defense (E2AL-040). Premium 16:9 masterclass, composition E2ALearn (1920x1080,
30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Edit system of E2AL-030 (audio-first).

Every cut, slow motion and graphic is anchored to the fitted narration words (e2al040.fit.words.json, produced by _voice.py
from the ONE Nathaniel take). Plays: plays.py (learn/lib/tri2.py on the shared hybrid kit boxone.py of E2AL-032).
Hybrid visual language (shared with E2AL-032): the TRIANGLE (X3 X4 X5) = white zone links + faint hull, the CHASERS (X1 X2)
= gold lock ring + tether to their target, temporary help = dashed white route out and back.

  python3 learn/episodes/E2AL-040/_gen-e2al040.py --voice e2al040/mix.final.wav --out /tmp/e2al40/props.json [--meta M.json]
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
PL = {k.replace('e2al40-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
PL['box'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'e2al32-rot.json')))     # E2AL-032 box-and-one (comparison)
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the triangle-and-two', 'Formation variations', 'The chasers', 'The zone defenders', 'Rotations',
            'When a target catches', 'Actions between the targets', 'Vulnerabilities', 'Rebounding and recovery',
            'When to use it', 'Common mistakes', 'Game possessions']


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
    FIRST = [0, 4, 8, 14, 18, 23, 28, 33, 40, 44, 47, 63]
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
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        return clip(sid or f'{play}-{t0:.0f}', t0, t1, play, a, cams or same(CAM_MAIN, t0, t1), list(ov), list(scr_), **kw)

    def run(play, p0, t0, t1, cams=None, extra=(), scr_=(), sid=None, std_kw=None, **kw):
        """real-time playback from play time p0 (speed 1, freezes on the last frame)"""
        p1 = min(DUR[play], p0 + (t1 - t0))
        return mv(play, p0, p1, t0, t1, cams, std(play, t0, t1, **(std_kw or {})) + list(extra), scr_, sid, **kw)

    mr, mi, md, mo, mt, mb = M['rot'], M['inv'], M['deny'], M['offscreen'], M['tcatch'], M['bscreen']

    # =========================================================================================== 01 UNDERSTANDING
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE TRIANGLE', 'AND TWO'],
         sub='Three in a zone. Two chasers. Take away both creators.', code='E2AL-040')
    chapter(1, 0, 'THE TRIANGLE-AND-TWO', 'Three in a zone, two chasers.')
    t0, t1 = 0.0, B(1)
    tr0, ch0 = W(0, 'three'), W(0, 'two', 1)
    clip('01-open', t0, t1, 'rot', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (t1, mr['p_wing'] + 1.6)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_MAIN)],
         markers(S(0) - 0.4, t1) + passes('rot', 0, 99, S(0), t1) + [tri(tr0 - 0.1, t1)] + chase_ov(ch0 - 0.1, t1),
         [pin('O1', 'TARGET', W(0, 'beating') - 0.2, W(0, 'So'), 'gold'), pin('O2', 'TARGET', W(0, 'beating') - 0.2, W(0, 'So'), 'gold')])
    t0, t1 = seg(1)
    mv('rot', mr['p_wing'] + 1.6, mr['p_back'] + 1.2, t0, t1, same(CAM_PANEL, t0, t1), std('rot', t0, t1), sid='01-what')
    item('point', W(1, 'Three') - 0.3, t1 + 0.1, heading='The triangle-and-two', items=[
        {'text': 'Three defenders in a triangle', 'at': r3(W(1, 'Three') - 0.05)},
        {'text': 'Two chasers, one scorer each', 'at': r3(W(1, 'Two') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(2)
    run('deny', 1.2, t0, t1, same(CAM_PANEL, t0, t1), [protect(W(2, 'protect') - 0.2, t1, ('X3', 'X4'))], sid='01-goals')
    item('point', W(2, 'Take') - 0.3, t1 + 0.1, heading='The goal', items=[
        {'text': 'The ball out of both creators\' hands', 'at': r3(W(2, 'Take') - 0.05)},
        {'text': 'Protect the rim', 'at': r3(W(2, 'protect') - 0.05)},
        {'text': 'The other three must beat you', 'at': r3(W(2, 'make') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(3)
    mv('rot', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='01-cmp')
    item('diagram', t0, t1 + 0.3, heading='ONE CREATOR OR TWO', panels=[
        {'play': 'box', 't0': 0.0, 't1': 6.0, 'label': 'BOX-AND-ONE', 'sub': '1 chaser · 4 in the zone', 'tone': 'white', 'ring': ['X1']},
        {'play': 'rot', 't0': 0.0, 't1': 6.0, 'label': 'TRIANGLE-AND-TWO', 'sub': '2 chasers · 3 in the zone', 'tone': 'gold', 'ring': ['X1', 'X2']}],
        note='Two creators taken away, only three left in the zone.', noteAge=3.6)

    # =========================================================================================== 02 VARIATIONS
    chapter(2, 4, 'FORMATION VARIATIONS', 'Point up, or point down.')
    t0, t1 = seg(4)
    mv('rot', 0.0, 0.3, t0, t1, same(CAM_MAIN, t0, t1), markers(t0, t1) + [tri(t0, t1)], sid='02-shape')
    item('caption', S(4), t1, text='THE TRIANGLE CAN POINT UP · OR DOWN')
    t0, t1 = seg(5)
    mv('rot', 0.3, mr['p_corner'] + 1.3, t0, t1, same(CAM_LEFT, t0, t1),
       std('rot', t0, t1) + [protect(S(5), W(5, 'but')), space(-6.2, 1.5, W(5, 'corners') - 0.3, t1, 0.9), space(-5.0, 6.9, W(5, 'wings') - 0.3, t1, 0.9)],
       sid='02-up')
    item('name', S(5) - 0.2, t1, text='ONE HIGH, TWO LOW', sub='Strong at the rim · wings and corners far away', kicker='POINT UP')
    t0, t1 = seg(6)
    run('inv', 0.4, t0, t1, same(CAM_LEFT, t0, t1), [space(-0.9, 1.0, W(6, 'baseline') - 0.3, t1, 1.0)], sid='02-down')
    item('name', S(6) - 0.2, t1, text='TWO HIGH, ONE LOW', sub='Better on the perimeter · the baseline is open', kicker='POINT DOWN', tone='white')
    t0, t1 = seg(7)
    mv('rot', 0.0, 1.2, t0, t1, same(CAM_LEFT, t0, t1), std('rot', t0, t1), sid='02-ours')
    item('name', S(7) - 0.2, t1, text='ONE HIGH, TWO LOW', sub='One set of rules, every time', kicker='OUR CHOICE')

    # =========================================================================================== 03 THE CHASERS
    chapter(3, 8, 'THE CHASERS', 'Two defenders, two scorers.')
    t0, t1 = seg(8)
    run('deny', 0.0, t0, t1, same(CAM_MAIN, t0, t1), sid='03-chasers')
    item('caption', S(8), t1, text="KEEP THE BALL OUT OF THEIR MAN'S HANDS")
    t0, t1 = seg(9)
    clip('03-deny', t0, t1, 'deny', [(t0, md['vcut'] - 1.6), (t1, md['p_swing'] - 0.05)], same(CAM_R, t0, t1),
         std('deny', t0, t1) + [ring('X2', S(9), t1, WHITE, 1.0, True)], [pin('X2', 'DENY', W(9, 'deny') - 0.1, t1, 'white')])
    item('caption', S(9), t1, text='ONE PASS AWAY: DENY · HAND IN THE LANE')
    t0, t1 = seg(10)
    clip('03-sag', t0, t1, 'deny', [(t0, md['p_swing'] - 0.05), (t1, DUR['deny'])], same(CAM_MAIN, t0, t1),
         std('deny', t0, t1) + [ring('X2', S(10), t1, WHITE, 1.0, True)], [pin('X2', 'SAG', W(10, 'sag') - 0.1, t1, 'white')])
    item('caption', S(10), t1, text='TWO PASSES AWAY: SAG · CLOSE ENOUGH TO DENY THE NEXT PASS')
    t0, t1 = seg(11)
    clip('03-over', t0, t1, 'offscreen', [(t0, mo['go'] - 1.0), (t1, mo['p_wing'] + 0.2)], same(CAM_R, t0, t1),
         std('offscreen', t0, t1) + [ring('X4', W(11, 'zone') - 0.2, t1, GOLD, 1.0, True)],
         [pin('X2', 'OVER', W(11, 'over') - 0.2, W(11, 'zone'), 'white'), pin('X4', 'BUMP · BACK', W(11, 'bumps') - 0.2, t1, 'gold')], maxv=0.85)
    item('caption', S(11), W(11, 'zone') - 0.1, text='OFF-BALL SCREEN: THE CHASER GOES OVER')
    item('caption', W(11, 'zone'), t1, text='THE ZONE DEFENDER BUMPS THE CUTTER · THEN GETS BACK')
    t0, t1 = seg(12)
    clip('03-contest', t0, t1, 'offscreen', [(t0, mo['p_wing'] + 0.2), (t1, DUR['offscreen'])], same(CAM_R, t0, t1),
         std('offscreen', t0, t1) + [ring('X2', S(12), t1, WHITE, 1.0, True)])
    item('caption', S(12), t1, text='IF HE CATCHES: CONTEST EVERY SHOT')
    t0, t1 = seg(13)
    clip('03-talk', t0, t1, 'bscreen', [(t0, mb['switch'] - 0.9), (t1, mb['switch'] + 1.1)], same(CAM_MAIN, t0, t1), std('bscreen', t0, t1),
         [pin('X2', 'SWITCH!', W(13, 'talk') - 0.1, t1, 'gold'), pin('X5', 'BALL!', W(13, 'zone') - 0.2, t1, 'white')], maxv=0.7)
    item('caption', S(13), t1, text='TALK · TO EACH OTHER AND TO THE ZONE')

    # =========================================================================================== 04 THE ZONE DEFENDERS
    chapter(4, 14, 'THE ZONE DEFENDERS', 'Three for the rest of the floor.')
    t0, t1 = seg(14)
    clip('04-top', t0, t1, 'rot', [(t0, mr['p_hp'] - 1.6), (t1, mr['p_hp_c'] + 0.6)], same(CAM_MAIN, t0, t1),
         std('rot', t0, t1) + [ring('X5', S(14), t1, GOLD, 1.0, True)])
    item('caption', S(14), t1, text='TOP DEFENDER: THE BALL · THE HIGH POST')
    t0, t1 = seg(15)
    mv('rot', mr['p_wing'], mr['p_corner'] + 0.6, t0, t1, same(CAM_MAIN, t0, t1),
       std('rot', t0, t1) + [protect(S(15), t1), ring('X3', S(15), t1, GOLD, 0.95), ring('X4', S(15), t1, GOLD, 0.95)], sid='04-low')
    item('caption', S(15), W(15, 'One') - 0.1, text='LOW DEFENDERS: THE RIM AND THE BASELINE')
    item('caption', W(15, 'One'), t1, text='ONE IS ALWAYS AT THE RIM')
    t0, t1 = seg(16)
    clip('04-gap', t0, t1, 'tcatch', [(t0, mt['drive'] - 0.5), (t1, mt['p_kick_c'] + 0.4)], same(CAM_R, t0, t1),
         std('tcatch', t0, t1) + [ring('X5', S(16), t1, GOLD, 1.0, True)], [pin('X5', 'STUNT', S(16), W(16, 'talk'), 'gold')])
    item('caption', S(16), t1, text='HELP FROM THE GAP · TALK ON EVERY PASS')
    t0, t1 = seg(17)
    ms = M['skip']
    clip('04-limits', t0, t1, 'skip', [(t0, ms['p_wing'] + 0.2), (t1, DUR['skip'])], same(CAM_MAIN, t0, t1),
         std('skip', t0, t1) + [ring('X4', W(17, 'Make') - 0.2, t1, WHITE, 1.0, True)])
    item('caption', S(17), W(17, 'Make') - 0.1, text='THREE DEFENDERS CANNOT COVER EVERYTHING', tone='white')
    item('caption', W(17, 'Make'), t1, text='MAKE THE OPEN SHOT THE WORST ONE')

    # =========================================================================================== 05 ROTATIONS
    chapter(5, 18, 'ROTATIONS', 'All five move on every pass.')
    t0, t1 = seg(18)
    mv('rot', 0.0, mr['p_wing'] - 0.05, t0, t1, same(CAM_PANEL, t0, t1), std('rot', t0, t1) + [ring('X5', S(18), t1, GOLD, 1.0)], sid='05-top')
    item('point', S(18) - 0.2, t1 + 0.1, heading='Ball at the top', items=[
        {'text': 'Top defender plays it', 'at': r3(W(18, 'top', 1) - 0.05)}, {'text': 'Low defenders hold the lane', 'at': r3(W(18, 'low') - 0.05)}])
    t0, t1 = seg(19)
    mv('rot', mr['p_wing'] - 0.05, mr['p_corner'] - 0.05, t0, t1, same(CAM_PANEL, t0, t1), std('rot', t0, t1), sid='05-wing')
    item('point', S(19) - 0.2, t1 + 0.1, heading='Wing', items=[
        {'text': 'Top defender closes out', 'at': r3(W(19, 'top') - 0.05)}, {'text': 'Near low on the block', 'at': r3(W(19, 'Near') - 0.05)},
        {'text': 'Far low at the rim', 'at': r3(W(19, 'far') - 0.05)}])
    t0, t1 = seg(20)
    mv('rot', mr['p_corner'] - 0.05, mr['p_back'] - 0.05, t0, t1, same(CAM_PANEL, t0, t1), std('rot', t0, t1), sid='05-corner')
    item('point', S(20) - 0.2, t1 + 0.1, heading='Corner', items=[
        {'text': 'Near low closes out', 'at': r3(W(20, 'near') - 0.05)}, {'text': 'Far low slides to the block', 'at': r3(W(20, 'far') - 0.05)},
        {'text': 'Top drops to the elbow', 'at': r3(W(20, 'top') - 0.05)}])
    t0, t1 = seg(21)
    mv('rot', mr['p_hp'] - 1.0, mr['p_hp_c'] + 0.7, t0, t1, same(CAM_PANEL, t0, t1), std('rot', t0, t1) + [ring('X5', W(21, 'top') - 0.2, t1, GOLD, 1.0, True)], sid='05-hp')
    item('point', S(21) - 0.2, t1 + 0.1, heading='High post', items=[
        {'text': 'Top defender plays him', 'at': r3(W(21, 'top') - 0.05)}, {'text': 'The lows hold the rim', 'at': r3(W(21, 'lows') - 0.05)}])
    t0, t1 = seg(22)
    clip('05-weak', t0, t1, 'rot', [(t0, mr['p_weak'] - 0.6), (t1, DUR['rot'])], same(CAM_MAIN, t0, t1), std('rot', t0, t1))
    item('caption', S(22), W(22, 'The', 1) - 0.1, text='EVERYONE MOVES ON THE PASS')  # V2 SYS-7: shorter
    item('caption', W(22, 'The', 1), t1, text='THE CHASERS NEVER LEAVE THEIR MEN', tone='white')

    # =========================================================================================== 06 TARGET CATCHES
    chapter(6, 23, 'WHEN A TARGET CATCHES', 'Controlled pressure, then recover.')
    t0, t1 = seg(23)
    clip('06-catch', t0, t1, 'tcatch', [(t0, mt['p_target'] - 1.4), (t1, mt['p_target_c'] + 0.1)], same(CAM_R, t0, t1), std('tcatch', t0, t1))
    t0, t1 = seg(24)
    clip('06-close', t0, t1, 'tcatch', [(t0, mt['p_target_c'] + 0.1), (t1, mt['drive'] - 0.05)], same(CAM_R, t0, t1, 0.92),
         std('tcatch', t0, t1) + [ring('X2', S(24), t1, WHITE, 1.0, True)], maxv=0.5)
    item('badge', S(24) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(24), t1, text='CLOSE OUT UNDER CONTROL · HIGH HANDS, NO REACH')
    t0, t1 = seg(25)
    clip('06-shade', t0, t1, 'tcatch', [(t0, mt['drive'] - 0.05), (t1, mt['drive'] + 0.15)], same(CAM_R, t0, t1),
         std('tcatch', t0, t1) + [ring('X5', S(25), t1, GOLD, 1.0, True), glow(2.6, 5.6, S(25), t1, 1.0)])
    item('caption', S(25), t1, text='THE NEAREST ZONE DEFENDER SHADES THE GAP · ONE STEP')
    t0, t1 = seg(26)
    clip('06-drive', t0, t1, 'tcatch', [(t0, mt['drive'] + 0.15), (t1, mt['recovered'] + 0.3)], same(CAM_R, t0, t1),
         std('tcatch', t0, t1) + [ring('X4', W(26, 'low') - 0.2, t1, GOLD, 0.95)],
         [pin('X5', 'STUNT', W(26, 'stunt') - 0.2, W(26, 'low'), 'gold'), pin('X4', 'RIM', W(26, 'low') - 0.1, W(26, 'then'), 'gold')])
    item('caption', S(26), t1, text='ONE STUNT · THE LOW MAN AT THE RIM · EVERYONE RECOVERS')
    t0, t1 = seg(27)
    mh = M['overhelp']
    clip('06-over', t0, t1, 'overhelp', [(t0, mh['drive'] - 0.3), (t1, DUR['overhelp'])], same(CAM_R, t0, t1),
         std('overhelp', t0, t1) + [ring('O5', W(27, 'Help') - 0.2, t1, RED, 1.0, True)])
    item('verdict', S(27) - 0.2, t1, kind='mistake', label='NO DOUBLE TEAM', hold=1.4)
    item('caption', W(27, 'Help'), t1, text='HELP TOO MUCH: THE PASS GOES WHERE YOU LEFT', tone='red')

    # =========================================================================================== 07 BETWEEN THE TARGETS
    chapter(7, 28, 'ACTIONS BETWEEN THE TARGETS', 'The chasers switch. The zone stays home.')
    t0, t1 = seg(28)
    mv('bscreen', 0.2, mb['set'] - 0.5, t0, t1, same(CAM_MAIN, t0, t1), std('bscreen', t0, t1) + [ring('O1', S(28), t1, GOLD, 0.9), ring('O2', S(28), t1, GOLD, 0.9)], sid='07-in')
    t0, t1 = seg(29)
    clip('07-ball', t0, t1, 'bscreen', [(t0, mb['set'] - 0.5), (t1, mb['contained'] + 0.9)], same(CAM_MAIN, t0, t1), std('bscreen', t0, t1),
         [{**pin('X2', 'SWITCH!', None, None, 'gold'), 'pfrom': mb['switch'] - 0.1, 'pto': mb['switch'] + 1.6}])
    item('caption', S(29), W(29, 'The', 1) - 0.1, text='BALL SCREEN BETWEEN THEM: CHASERS SWITCH')  # V2 SYS-7
    item('caption', W(29, 'The', 1), t1, text='THE ZONE STAYS HOME', tone='white')
    t0, t1 = seg(30)
    mw = M['offswitch']
    clip('07-off', t0, t1, 'offswitch', [(t0, mw['switch'] - 1.0), (t1, mw['p_wing'] + 0.5)], same(CAM_R, t0, t1), std('offswitch', t0, t1),
         [{**pin('X1', 'SWITCH!', None, None, 'gold'), 'pfrom': mw['switch'] - 0.3, 'pto': mw['switch'] + 1.4}])
    item('caption', S(30), t1, text='OFF-BALL SCREEN BETWEEN THEM: SWITCH · CALL IT EARLY')
    t0, t1 = seg(31)
    mdh = M['dho']
    clip('07-dho', t0, t1, 'dho', [(t0, 0.3), (t1, DUR['dho'])], same(CAM_MAIN, t0, t1), std('dho', t0, t1),
         [{**pin('X1', 'SWITCH!', None, None, 'gold'), 'pfrom': mdh['switch'] - 0.2, 'pto': mdh['switch'] + 1.5}])
    item('caption', S(31), W(31, 'Each') - 0.1, text='HANDOFF OR SCREENING EXCHANGE: SAME RULE')
    item('caption', W(31, 'Each'), t1, text='EACH TARGET ALWAYS HAS A CHASER')
    t0, t1 = seg(32)
    mv('dho', DUR['dho'], DUR['dho'], t0, t1, same(CAM_LEFT, t0, t1), std('dho', t0, t1, p0=DUR['dho'] - 0.01), sid='07-rule')
    item('name', S(32) - 0.2, t1, text='CHASER FOR CHASER', sub='Never with a zone defender', kicker='THE SWITCH RULE')

    # =========================================================================================== 08 VULNERABILITIES
    chapter(8, 33, 'VULNERABILITIES', 'Where three defenders run out.')
    t0, t1 = seg(33)
    mv('hp', 0.0, 1.2, t0, t1, same(CAM_MAIN, t0, t1), std('hp', t0, t1), sid='08-in')
    t0, t1 = seg(34)
    mhp = M['hp']
    clip('08-hp', t0, t1, 'hp', [(t0, mhp['p_hp'] - 0.9), (t1, DUR['hp'])], same(CAM_L, t0, t1),
         std('hp', t0, t1) + [ring('X3', W(34, 'choose') - 0.4, t1, RED, 1.0, True), ring('O3', W(34, 'choose'), t1, RED, 0.95)])
    item('caption', S(34), t1, text='HIGH POST: A CATCH IN THE MIDDLE · THE LOW DEFENDERS MUST CHOOSE', tone='white')
    t0, t1 = seg(35)
    clip('08-rev', t0, t1, 'skip', [(t0, ms['p_wing'] - 0.4), (t1, ms['contest'] + 0.2)], same(CAM_MAIN, t0, t1),
         std('skip', t0, t1) + [ring('X5', W(35, 'One') - 0.2, t1, RED, 1.0, True)])
    item('caption', S(35), t1, text='CORNER SPACING · QUICK REVERSAL · ONE TOP DEFENDER, TWO WINGS', tone='white')
    t0, t1 = seg(36)
    mov = M['overload']
    clip('08-ovl', t0, t1, 'overload', [(t0, mov['p_corner'] - 1.2), (t1, DUR['overload'])], same(CAM_L, t0, t1),
         std('overload', t0, t1) + [ring('X3', W(36, 'Two') - 0.2, t1, RED, 1.0, True), ring('O4', W(36, 'Two'), t1, RED, 0.9), ring('O5', W(36, 'Two'), t1, RED, 0.9)])
    item('caption', S(36), t1, text='INTERIOR OVERLOAD: TWO ATTACKERS AGAINST ONE LOW DEFENDER', tone='white')
    t0, t1 = seg(37)
    mcr = M['creator']
    clip('08-cre', t0, t1, 'creator', [(t0, mcr['p_wing'] - 0.3), (t1, DUR['creator'])], same(CAM_L, t0, t1),
         std('creator', t0, t1) + [ring('O3', S(37), t1, RED, 1.0, True)])
    item('caption', S(37), t1, text="A SECONDARY CREATOR · IT'S THREE ON THREE", tone='white')
    t0, t1 = seg(38)
    mor = M['oreb']
    clip('08-oreb', t0, t1, 'oreb', [(t0, mor['shot'] - 0.4), (t1, DUR['oreb'])], same(CAM_MAIN, t0, t1), std('oreb', t0, t1) + [ring('O5', S(38), t1, RED, 1.0, True)])
    item('caption', S(38), t1, text='OFFENSIVE REBOUNDING', tone='white')
    t0, t1 = seg(39)
    mwk = M['m-weak']
    clip('08-bal', t0, t1, 'm-weak', [(t0, mwk['p_skip'] - 0.6), (t1, DUR['m-weak'])], same(CAM_LEFT, t0, t1), std('m-weak', t0, t1))
    item('name', S(39) - 0.2, t1, text='A BALANCED TEAM', sub='Five who can score: this defense breaks', kicker='NOT FOR EVERY OPPONENT', tone='red')

    # =========================================================================================== 09 REBOUNDING
    chapter(9, 40, 'REBOUNDING AND RECOVERY', 'Find a body.')
    t0, t1 = seg(40)
    mrb = M['reb']
    clip('09-shot', t0, t1, 'reb', [(t0, mrb['p_wing'] - 0.3), (t1, mrb['shot'] + 0.35)], same(CAM_MAIN, t0, t1), std('reb', t0, t1))
    item('caption', S(40), t1, text='THE SHOT GOES UP: FIND A BODY')
    t0, t1 = seg(41)
    clip('09-zone', t0, t1, 'reb', [(t0, mrb['shot'] + 0.35), (t1, mrb['rim'] + 0.1)], same(CAM_MAIN, t0, t1, 0.92),
         markers(t0, t1) + [cov('X5', 'O3', S(41), t1, GOLD), cov('X3', 'O4', S(41), t1, GOLD), cov('X4', 'O5', S(41), t1, GOLD),
                            ring('X3', S(41), t1, GOLD, 0.95), ring('X4', S(41), t1, GOLD, 0.95), ring('X5', S(41), t1, GOLD, 0.95)], maxv=0.5)
    item('badge', S(41) - 0.1, t1, text='SLOW MOTION', tone='white')
    item('caption', S(41), W(41, 'Legal') - 0.1, text='ZONE: THE NEAREST ATTACKER IN YOUR AREA')
    item('caption', W(41, 'Legal'), t1, text='LEGAL CONTACT · FOREARM AND HIPS', tone='white')
    t0, t1 = seg(42)
    clip('09-chasers', t0, t1, 'reb', [(t0, mrb['rim'] + 0.1), (t1, DUR['reb'])], same(CAM_MAIN, t0, t1, 0.94),
         markers(t0, t1) + chase_ov(S(42), t1) + [ring('X4', W(42, 'Two') - 0.2, t1, GOLD, 1.0, True)])
    item('caption', S(42), W(42, 'Two') - 0.1, text='CHASERS BOX OUT THEIR OWN MEN')  # V2 SYS-7
    item('caption', W(42, 'Two'), t1, text='TWO HANDS ON THE BALL')
    t0, t1 = seg(43)
    mv('rot', 0.0, 0.0001, t0, t1, same(CAM_PANEL, t0, t1), markers(t0, t1) + [protect(W(43, 'rim') - 0.2, t1), tri(W(43, 'triangle') - 0.2, t1)]
       + chase_ov(W(43, 'targets') - 0.2, t1), sid='09-order')
    item('point', S(43) - 0.2, t1 + 0.1, heading='If the structure breaks', items=[
        {'text': '1 · Rim first', 'at': r3(W(43, 'rim') - 0.05)}, {'text': '2 · Then the triangle', 'at': r3(W(43, 'triangle') - 0.05)},
        {'text': '3 · Targets', 'at': r3(W(43, 'then', 1) - 0.05), 'tone': 'white'}])  # V2 SYS-7: on 'then the targets'

    # =========================================================================================== 10 WHEN TO USE IT
    chapter(10, 44, 'WHEN TO USE IT', 'Two creators, three who are not.')
    t0, t1 = seg(44)
    mv('deny', 0.0, 3.5, t0, t1, same(CAM_PANEL, t0, t1), std('deny', t0, t1) + [ring('O1', S(44), t1, GOLD, 1.0), ring('O2', S(44), t1, GOLD, 1.0)], sid='10-when')
    item('point', S(44) - 0.2, t1 + 0.1, heading='Use it when', items=[
        {'text': 'Two players create most of the offense', 'at': r3(W(44, 'two') - 0.05)},
        {'text': "The other three don't", 'at': r3(W(44, 'and') - 0.05), 'tone': 'white'}])  # V2 SYS-7: on 'and the other'
    t0, t1 = seg(45)
    mg1 = M['g1']
    mv('g1', 2.0, mg1['p_corner'] + 0.6, t0, t1, same(CAM_PANEL, t0, t1), std('g1', t0, t1), sid='10-rhythm')
    item('point', S(45) - 0.2, t1 + 0.1, heading='Or', items=[
        {'text': 'To change the rhythm', 'at': r3(W(45, 'change') - 0.05)},
        {'text': 'When your defense cannot stop those two', 'at': r3(W(45, 'when') - 0.05), 'tone': 'white'}])
    t0, t1 = seg(46)
    mv('rot', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='10-cmp')
    cA = W(46, 'box-and-one')
    item('table', t0 + 0.05, t1 + 0.3, heading='BOX-AND-ONE  VS  TRIANGLE-AND-TWO', hi=[1],
         cols=[{'text': 'BOX-AND-ONE', 'at': r3(cA - 0.1)}, {'text': 'TRIANGLE-AND-TWO', 'at': r3(cA + 0.2)}], rows=[
             {'label': 'Creators taken away', 'at': r3(W(46, 'one') - 0.1), 'cells': ['One', 'Two']},
             {'label': 'Defenders in the zone', 'at': r3(W(46, 'creator') - 0.1), 'cells': ['Four (a box)', 'Three (a triangle)']},
             {'label': 'Open space', 'at': r3(W(46, 'more', 1) - 0.1), 'cells': ['Less', 'More']}])

    # =========================================================================================== 11 COMMON MISTAKES
    chapter(11, 47, 'COMMON MISTAKES', 'The mistake → the right way.')
    # (line, bad play, bad end mark, good play, good start, caption bad, caption good, red rings, gold rings)
    MIST = [(47, 'm-balance', 'layup_in', 'rot', mr['p_corner'] - 0.5, 'TWO GO TO THE BALL · THE RIM IS EMPTY', 'ONE ON THE BALL · ONE AT THE RIM', ['X3', 'X4'], ['X3', 'X4']),
            (49, 'm-gamble', 'layup_in', 'deny', md['vcut'] - 1.2, 'THE CHASER GAMBLES · BACK CUT, LAYUP', 'DENY · STAY BETWEEN HIM AND THE RIM', ['X2'], ['X2']),
            (51, 'm-help', 'shot_in', 'tcatch', mt['drive'] - 0.3, 'THE DOUBLE TEAM LEAVES A SHOOTER', 'ONE STEP · THEN BACK', ['X5'], ['X5']),
            (53, 'm-post', 'layup_in', 'tcatch', mt['drive'] + 0.1, 'THE POST SEALS BEHIND HIM', 'RIM FIRST', ['X4'], ['X4']),
            (55, 'm-weak', 'shot_in', 'skip', ms['p_skip'] - 0.2, 'WEAK-SIDE SHOOTER LEFT OPEN', 'CLOSE OUT ON THE FLIGHT', ['O4'], ['X4']),
            (57, 'm-screen', 'layup_in', 'offscreen', mo['go'] - 0.4, 'A ZONE DEFENDER SWITCHES ONTO A TARGET', 'CHASER OVER · ZONE BUMP AND RECOVER', ['X4'], ['X2', 'X4']),
            (59, 'm-comm', 'shot_in', 'bscreen', mb['switch'] - 0.6, 'NO SWITCH CALL', 'CALL THE SWITCH EARLY', ['O2'], ['X1', 'X2']),
            (61, 'oreb', 'putback_in', 'reb', mrb['shot'] + 0.2, 'NO BOX OUT · THE CRASHER SCORES', 'FIND A BODY · SECURE THE BALL', ['O5'], ['X4'])]
    camf = {'m-gamble': CAM_R, 'deny': CAM_R, 'm-help': CAM_MAIN, 'tcatch': CAM_R, 'm-post': CAM_R, 'm-screen': CAM_R, 'offscreen': CAM_R,
            'm-balance': CAM_L, 'rot': CAM_L, 'm-weak': CAM_MAIN, 'skip': CAM_MAIN}
    for n, (k, bad, endm, good, g0, tbad, tgood, rb, rg) in enumerate(MIST):
        for kk, play, kind in [(k, bad, 'mistake'), (k + 1, good, 'correct')]:
            t0, t1 = seg(kk)
            if kind == 'mistake':
                pe = M[bad][endm] + 0.35
                p0 = max(0.0, pe - (t1 - t0))
            else:
                p0 = g0
                pe = min(DUR[good], p0 + (t1 - t0))
            ov = std(play, t0, t1) + [ring(p, S(kk), t1, RED if kind == 'mistake' else GOLD, 1.0, True) for p in (rb if kind == 'mistake' else rg)]
            clip(f'11-{n + 1}{"a" if kind == "mistake" else "b"}', t0, t1, play, [(t0, p0), (t1, pe)], same(camf.get(play, CAM_MAIN), t0, t1), ov)
            va = max(t0 + 0.1, S(kk) - 0.3)
            if kind == 'mistake':
                item('verdict', va, t1, kind='mistake', label=f'MISTAKE #{n + 1}', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tbad, tone='red')
            else:
                item('verdict', va, t1, kind='correct', label='THE RIGHT WAY', hold=1.4)
                item('caption', max(S(kk), va + 0.35), t1, text=tgood)

    # =========================================================================================== 12 GAME POSSESSIONS
    chapter(12, 63, 'GAME POSSESSIONS', 'Game speed, then the read.')
    t0 = cut['ch12']
    gA, gB, gC = r3(S(65) - 0.25), r3(S(66) - 0.25), r3(S(67) - 0.25)
    p0 = max(0.0, DUR['g1'] - (gA - t0) + 0.1)
    run('g1', p0, t0, gA, [key(t0, CAM_GAME), key(gA, push(CAM_GAME, 0.97), 'linear')], sid='12-g1')
    item('badge', t0 + 0.6, gA, text='GAME SPEED', tone='white')
    item('caption', S(64), gA, text='1 · BOTH TARGETS DENIED · A CONTESTED SHOT')
    mg2 = M['g2']
    p0 = max(0.0, mg2['reb'] + 0.6 - (gB - gA))
    run('g2', p0, gA, gB, [key(gA, CAM_GAME), key(gB, push(CAM_GAME, 0.97), 'linear')], sid='12-g2',
        scr_=[{**pin('X1', 'SWITCH!', None, None, 'gold'), 'pfrom': mg2['switch'] - 0.2, 'pto': mg2['switch'] + 1.3},
              {**pin('X4', 'BUMP', None, None, 'gold'), 'pfrom': mg2['go'] + 0.4, 'pto': mg2['go'] + 1.5}])
    item('badge', gA + 0.1, gB, text='GAME SPEED', tone='white')
    item('caption', S(65), gB, text='2 · SCREENS · THE CHASERS SWITCH · THE ZONE BUMPS AND RECOVERS')
    mg3 = M['g3']
    p0 = max(0.0, mg3['layup_in'] + 0.4 - (gC - gB))
    run('g3', p0, gB, gC, [key(gB, CAM_GAME), key(gC, push(CAM_GAME, 0.97), 'linear')], sid='12-g3',
        extra=[{**space(-0.9, 1.2, None, None, 1.0), 'pfrom': mg3['p_hp'] + 0.3, 'pto': DUR['g3']}])
    item('badge', gB + 0.1, gC, text='GAME SPEED', tone='white')
    item('caption', S(66), gC, text='3 · HIGH POST · BASELINE · NOT ENOUGH DEFENDERS FOR THE SPACE', tone='white')
    t0, t1 = gC, r3(S(68) - 0.25)
    mv('rot', 0.0, 0.0001, t0, t1, [key(t0, CAM_MAIN), key(t1, CAM_MAIN)], markers(t0, t1), sid='12-cmp')
    item('diagram', t0, t1 + 0.3, heading='CHOOSE BY THE OPPONENT', panels=[
        {'play': 'box', 't0': 0.0, 't1': 6.0, 'label': 'ONE CREATOR', 'sub': 'box-and-one', 'tone': 'white', 'ring': ['X1']},
        {'play': 'rot', 't0': 0.0, 't1': 6.0, 'label': 'TWO CREATORS', 'sub': 'triangle-and-two', 'tone': 'gold', 'ring': ['X1', 'X2']}],
        note='A balanced team: neither.', noteAge=r3(W(67, 'balanced') - t0 - 0.1))
    cut['summary'] = t1
    cut['outro'] = r3(S(69) - 0.35)
    t0, t1 = cut['summary'], cut['outro']
    clip('12-sum', t0, t1, 'rot', [(t0, DUR['rot']), (t1, DUR['rot'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1) + [tri(t0, t1)])
    item('summary', t0 + 0.1, t1 + 0.4, heading='THE TRIANGLE-AND-TWO', items=[
        {'text': 'DENY BOTH TARGETS', 'at': r3(W(68, 'Deny') - 0.1)}, {'text': 'KEEP THE TRIANGLE BALANCED', 'at': r3(W(68, 'Keep') - 0.1)},
        {'text': 'SWITCH ONLY BETWEEN CHASERS', 'at': r3(W(68, 'Switch') - 0.1)}, {'text': 'BOX OUT EVERY SHOT', 'at': r3(W(68, 'Box') - 0.1)}])
    clip('12-end', t1, END, 'rot', [(t1, DUR['rot']), (END, DUR['rot'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['summary']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['summary'], off='OFFENSE 1–5 · TARGETS 1 & 2', **{'def': 'TRIANGLE X3 X4 X5 · CHASERS X1 X2'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (V2, 13 Dec 2026, owner QA; same rule as E2AL-017/032 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short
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

    ep = {'id': 'e2al-040-triangle-and-two', 'title': 'E2A LEARN 040 - The Triangle-and-Two Defense', 'fps': 30, 'voice': voice,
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
    ap.add_argument('--words', default=os.path.join(D, 'e2al040.fit.words.json'))
    ap.add_argument('--voice', default='e2al040/voice.wav')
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
    # V2: a caption moved to the top (top 150) must not sit under the big verdict stamp (top 118, hold + 0.35 s lift)
    for c in [o for o in props['learn'] if o['type'] == 'caption' and o.get('pos') == 'top']:
        for v in [o for o in props['learn'] if o['type'] == 'verdict']:
            free = v['from'] + min(v.get('hold', 1.5), max(0.6, v['to'] - v['from'] - 0.8)) + 0.4
            if v['from'] - 0.3 <= c['from'] < free:
                c['from'] = round(free, 3)
                need = len(c['text'].split()) / 3.3 + 0.6
                if c['to'] - c['from'] < need - 0.05:
                    print(f"SYS-7 short top caption after verdict {c['from']:.2f}: {c['text']}", file=sys.stderr)
    tops = [round(c['from'], 2) for c in props['learn'] if c.get('pos') == 'top']
    if tops:
        print('SYS-3 captions moved to the top at', tops, file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({'duration': meta['duration'], 'chapters': meta['chapters']}, indent=0))
