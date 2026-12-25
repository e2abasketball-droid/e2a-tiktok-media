#!/usr/bin/env python3
"""E2A LEARN 035 - The 1-3-1 Half-Court Trap (E2AL-035). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D on the FIBA court + the E2A Learn graphic layer (src/learn/E2ALearn.tsx).

Defence view. Different from E2AL-013 (the conservative 1-3-1 zone): here the same five spots pick the ball up near half
court and TRAP selectively (learn/lib/trap131.py, rules checked by validate_trap131.py; numbering = zone131: X1 chaser,
X2 left wing, X3 middle, X4 right wing, X5 baseline). Plays: plays.py (13 plays e2al35-*, all validators green; the
mistake plays fail their rule by design).

Audio-first: every cut and graphic is anchored to the fitted narration words (e2al035.fit.words.json, produced by
_voice.py from the ONE Nathaniel take). Chapter 9: MISTAKE #N then CORRECT EXECUTION, split on the pause between the
error and its fix. Chapter 10: three possessions at game speed (through the pause after "Situation N"), each followed by
a tactical replay under its description line.

  python3 learn/episodes/E2AL-035/_gen-e2al035.py --voice e2al035/mix.final.wav --out /tmp/e2al35/props.json [--meta M.json]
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
PL = {k.replace('e2al35-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]          # coach frame (sx right-positive, y from the attacked baseline) -> engine
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the half-court trap', 'Individual responsibilities', 'Influencing the ball', 'Trapping near half court',
            'Corner trapping', 'Rotations behind the trap', 'Defensive anticipation', 'When to abandon the trap', 'Common mistakes',
            'Complete game situations']
CH_LINE = [1, 5, 9, 13, 19, 23, 27, 32, 36, 44]
NCH = len(CHAPTERS)


# ------------------------------------------------------------------------------------------------------------ cameras
# yaw 0 = from behind half court, looking at the attacked basket (E2AL-013 convention); regions extended past the
# centre line (y = 14) because this trap picks the ball up there.
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=34, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.08)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=44)}


R_MAIN = (-7.4, 7.4, -0.1, 16.4)
R_HALF = (-7.4, 7.4, -0.1, 14.8)
CLOSE = (0.04, 0.04, 0.13, 0.22)
LOW = (0.03, 0.03, 0.12, 0.2)
C_MAIN = cam(R_MAIN)
C_MAIN_P = cam(R_MAIN, safe=(0.03, 0.34, 0.12, 0.08))          # point panel on the right
C_SUM = cam(R_MAIN, safe=(0.52, 0.03, 0.14, 0.10))             # summary list on the left
C_HALF = cam(R_HALF, pitch=38, safe=LOW)
C_HALF_P = cam(R_HALF, pitch=38, safe=(0.03, 0.34, 0.12, 0.2))
C_TRAP = cam((0.5, 7.8, 6.0, 15.6), pitch=44, safe=CLOSE)      # the sideline trap near the centre line
C_UP = cam((-3.0, 7.8, 8.0, 17.6), pitch=44, safe=CLOSE)
C_LINES = cam((0.6, 8.8, 9.0, 16.4), pitch=50, safe=CLOSE)     # the trap + centre line + sideline       # bring-up and steer
C_CORNER = cam((-1.0, 7.6, -0.4, 11.4), pitch=44, safe=CLOSE)  # corner trap; V2 (SYS-9): up to y 11.4 so the outlets (wing, pass back) stay in frame
C_INTRO = {**C_MAIN, 'yaw': -26, 'pitch': 46, 'dist': r3(C_MAIN['dist'] * 0.9)}
C_OUT = {**C_MAIN, 'yaw': 18, 'pitch': 48}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.95):
    return {**c, 'dist': r3(c['dist'] * k)}


def orbit(c, d=8):
    return {**c, 'yaw': r3(c.get('yaw', 0) + d)}


def hold(c, t0, t1, k=0.96):
    return [key(t0, c), key(t1, push(c, k), 'linear')]


def drift(c, t0, t1, d=7, k=0.95):
    """slow orbit + push-in for held / slow-motion shots (no static frames for freezedetect)"""
    return [key(t0, c), key(t1, push(orbit(c, d), k), 'linear')]


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.5, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
links = lambda fr, to: {'type': 'zoneLinks', 'chains': [['X2', 'X3', 'X4']], 'links2': [['X1', 'X3'], ['X3', 'X5']], 'color': WHITE,
                        'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': False, 'hullOpacity': 0.07, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to, ids=('X2',): {'type': 'protect', 'ids': list(ids), 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
trapz = lambda ball, ds, on, fr, to, fade=None: {'type': 'trapZone', 'ball': ball, 'defenders': list(ds), 'on': r3(on), **({'fadeAt': r3(fade)} if fade else {}), 'from': fr, 'to': to}
lanes = lambda src, ls, fr, to: {'type': 'laneDeny', 'src': src, 'lanes': [{'to': a, 'by': b, 'reach': 1.3} for a, b in ls], 'stagger': 0.25, 'from': fr, 'to': to}


def resp(fr, to, ats):
    """responsibility map of the trap (respMap, follows the players); ats = global pop-in time per zone"""
    z = [{'id': 'X1', 'player': 'X1', 'follow': True, 'w': 3.2, 'h': 1.9, 'label': 'CHASER', 'labelOffset': [0, 1.3]},
         {'id': 'X2', 'player': 'X2', 'follow': True, 'w': 2.8, 'h': 2.4, 'label': 'WING', 'labelOffset': [0, 1.45]},
         {'id': 'X4', 'player': 'X4', 'follow': True, 'w': 2.8, 'h': 2.4, 'label': 'WING', 'labelOffset': [0, 1.45]},
         {'id': 'X3', 'player': 'X3', 'follow': True, 'w': 2.8, 'h': 2.0, 'label': 'MIDDLE', 'labelOffset': [0, 1.3]},
         {'id': 'X5', 'rect': [0.0, 1.35, 13.6, 1.7], 'band': True, 'label': 'BASELINE · RIM + BOTH CORNERS', 'labelAt': [0.0, 0.55]}]
    for zz, a in zip(z, ats):
        zz['at'] = r3(max(0.0, a - fr))
    return {'type': 'respMap', 'zones': z, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
    """pass dashes (play times t_lo..t_hi). A steal by the defence is gold (the goal), unless the clip is a mistake (red)."""
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            c = color
            if str(e['to']).startswith('X') and color != RED:
                c = GOLD
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, c))
    return out


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    S = lambda k: L[k][0]['start']

    def Ee(k):   # real end of a line (clamp the last word across an inserted pause)
        w = L[k][-1]
        return min(w['end'], w['start'] + 0.9)

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        assert len(hits) > n, (k, word, [w['text'] for w in L[k]])
        return hits[n]

    END = r3(Ee(52) + 3.6)
    shots, learn, SPEEDS = [], [], {}

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0, mk=True):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Speed capped at maxv (<= 1.12): the play lags
        rather than speeds up; play time clamped to the play (freeze on the last frame)."""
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
            assert -1e-6 <= v <= 1.12 + 1e-6, (sid, v)
            sp.append(round(v, 2))
        SPEEDS[sid] = sp

        def conv(objs):
            out = []
            for o in objs:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                o['from'] = loc(max(t0, o['from']) if o.get('from') is not None else t0)
                o['to'] = loc(min(t1, o['to']) if o.get('to') is not None else t1)
                if o['to'] > o['from']:
                    out.append(o)
            return out
        cams = cams or [key(t0, C_HALF), key(t1, C_HALF)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams],
                      'ov3': conv((markers(t0, t1) if mk else []) + list(ov)), 'screen': conv(scr), 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    cut = {}
    chcut = lambda n: r3(max(Ee(CH_LINE[n - 1] - 1) + 0.12, S(CH_LINE[n - 1]) - 0.6))
    nxt = lambda k: r3(S(k) - 0.2)

    def chapter(n, t0, sub=None):
        k = CH_LINE[n - 1]
        item('chapter', t0, Ee(k) + 0.6, n=n, total=NCH, title=CHAPTERS[n - 1].upper(), **({'sub': sub} if sub else {}))

    ms, mc, mb, mg, me = M['strap'], M['ctrap'], M['behind'], M['gamble'], M['escape']
    TR = ['X1', 'X4']                     # sideline trap (right side): chaser + ball-side wing
    CT = ['X4', 'X5']                     # corner trap: ball-side wing + baseline

    # =========================================================================================== 00 INTRO
    cut['ch1'] = chcut(1)
    t1 = cut['ch1']
    g0 = S(0)
    clip('00-intro', 0.0, g0 - 0.1, 'align', [(0.0, 0.0), (g0 - 0.1, 0.9)], drift(C_INTRO, 0.0, g0 - 0.1, 6, 0.97), [links(0.3, g0 - 0.1)], maxv=0.5)
    gh = W(0, 'hunts')
    clip('00-hunt', g0 - 0.1, t1, 'strap', [(g0 - 0.1, 0.6), (W(0, 'Not'), 2.4), (gh, ms['trap'] + 0.1), (t1, ms['run'] + 0.4)],
         [key(g0 - 0.1, C_MAIN), key(W(0, 'Not'), C_TRAP), key(t1, push(C_TRAP, 0.95), 'linear')],
         [trapz('O1', TR, ms['trap'], g0, t1, fade=ms['lob'] + 0.2)] + passes('strap', 0, 99, g0, t1),
         [pin('X3', 'PICKED OFF', W(0, 'hunts') + 0.6, t1, 'gold')], maxv=1.0)
    item('intro', 0, g0 + 1.6, kicker='E2A LEARN  ·  DEFENSE  ·  PRESS DEFENSE', title=['THE 1-3-1', 'HALF-COURT TRAP'],
         sub='Not a zone that waits. A zone that hunts.', code='E2AL-035')
    item('caption', W(0, 'Not'), t1 + 0.2, text='NOT A ZONE THAT WAITS · A ZONE THAT HUNTS')

    # =========================================================================================== CH1 UNDERSTANDING
    t0 = cut['ch1']
    chapter(1, t0, 'Same spots · a different mission')
    t1 = nxt(3)
    gc, gt = W(2, 'conservative'), W(2, 'trap')
    clip('01-zone-vs-trap', t0, t1, 'align', [(t0, 0.0), (gt - 0.3, 0.15), (t1, DUR['align'])],
         [key(t0, push(orbit(C_MAIN, -7), 1.03)), key(gt - 0.3, C_MAIN), key(t1, push(C_MAIN, 0.96), 'linear')],
         [links(t0 + 0.3, gt - 0.1), protect(gc, gt - 0.1, ('X5',))] +
         [route(p, 1.2, DUR['align'], gt, t1, GOLD) for p in DEF], maxv=1.0)
    item('caption', S(2), gc - 0.1, text='SAME FIVE SPOTS · A DIFFERENT MISSION')
    item('caption', gc, gt - 0.1, text='CONSERVATIVE ZONE · CONTAIN', sub='The 1-3-1 Zone Defense', tone='white')   # V2 C-035-3 (SYS-11): cite by title
    item('caption', gt, t1 + 0.1, text='1-3-1 HALF-COURT TRAP · PICK UP NEAR HALF COURT · ATTACK')
    t0, t1 = t1, nxt(4)
    clip('01-goals', t0, t1, 'strap', [(t0, 0.4), (W(3, 'trap'), ms['trap'] - 0.1), (t1, ms['lob'] - 0.15)], hold(C_MAIN_P, t0, t1),
         [route('O1', ms['steer'], ms['trap'], W(3, 'push'), t1, WHITE, True), trapz('O1', TR, ms['trap'], W(3, 'trap'), t1),
          lanes('O1', [('O5', 'X3'), ('O2', 'X5'), ('O3', None)], W(3, 'close'), t1)], maxv=0.8)
    item('point', S(3) + 0.3, t1 + 0.2, heading='Goals', items=[
        {'text': 'Stop comfortable organization', 'at': r3(W(3, 'stop') - 0.05)}, {'text': 'Push the ball to the sideline', 'at': r3(W(3, 'push') - 0.05)},
        {'text': 'Trap at the right moment', 'at': r3(W(3, 'trap') - 0.05)}, {'text': 'Close passing angles', 'at': r3(W(3, 'close') - 0.05)},
        {'text': 'Force rushed decisions', 'at': r3(W(3, 'force') - 0.05)}])
    t0, t1 = t1, chcut(2)
    gsit = W(4, 'situation')
    clip('01-select', t0, t1, 'ctrap', [(t0, mc['p_wing'] - 0.2), (gsit - 0.2, mc['p_wing_c'] + 0.9), (t1, mc['trap'] + 0.5)],
         [key(t0, C_HALF), key(gsit, C_CORNER), key(t1, C_CORNER)],
         passes('ctrap', 0, mc['p_corner'] + 0.1, t0, t1) + [trapz('O4', CT, mc['trap'], gsit, t1)],
         [pin('O2', 'HEAD UP · OUTLET OPEN', t0 + 0.6, gsit - 0.15, 'white'), pin('X4', 'NO TRAP', t0 + 0.9, gsit - 0.15, 'white'),
          pin('X4', 'SLOW PASS: TRAP', W(4, 'not') - 0.2, t1, 'red')], maxv=0.9)
    item('caption', S(4), gsit - 0.1, text='WE TRAP SELECTIVELY')
    item('caption', gsit, t1 + 0.1, text='THE SITUATION DECIDES · NOT A PAINTED AREA')

    # =========================================================================================== CH2 RESPONSIBILITIES
    cut['ch2'] = t0 = chcut(2)
    chapter(2, t0, 'One philosophy · five jobs')
    gw = W(6, 'wings')
    clip('02-chaser', t0, gw - 0.15, 'strap', [(t0, 0.3), (gw - 0.15, ms['sideline'] + 0.2)], [key(t0, C_UP), key(gw - 0.15, push(C_UP, 0.95), 'linear')],
         [ring('X1', S(6), gw, GOLD, 1.0, True), route('O1', ms['steer'], ms['sideline'] + 0.2, W(6, 'steers') - 0.3, gw, WHITE, True)],
         [pin('X1', 'CHASER · PICKS UP', W(6, 'chaser'), W(6, 'steers') - 0.1, 'gold'), pin('X1', 'STEERS IT', W(6, 'steers'), gw - 0.15, 'gold')], maxv=0.8)
    t1 = nxt(8)
    ats = [gw - 2.0, gw, gw + 0.2, W(7, 'middle'), W(7, 'baseline')]
    clip('02-roles', gw - 0.15, t1, 'align', [(gw - 0.15, DUR['align'] - 1.2), (t1, DUR['align'])], drift(C_MAIN, gw - 0.15, t1, 9, 0.95),
         [resp(gw - 0.15, t1, ats)], maxv=0.2)
    item('caption', gw, S(7) - 0.1, text='WINGS: TRAP THE SIDELINE · GUARD DOWN THE LINE')   # V2 SYS-7: shorter
    item('caption', W(7, 'middle'), W(7, 'baseline') - 0.1, text='MIDDLE: HIGH POST + CENTRAL LANE')
    item('caption', W(7, 'baseline'), t1 + 0.1, text='BASELINE: THE BASKET + BOTH CORNERS')
    t0, t1 = t1, chcut(3)
    clip('02-philosophy', t0, t1, 'strap', [(t0, ms['trap'] - 0.6), (W(8, 'two'), ms['trap'] + 0.1), (t1, ms['lob'] - 0.15)], drift(C_HALF, t0, t1, -6, 0.95),
         [trapz('O1', TR, ms['trap'], W(8, 'two'), t1), lanes('O1', [('O5', 'X3'), ('O2', 'X5')], W(8, 'three'), t1), protect(W(8, 'farthest'), t1)],
         [pin('X4', 'TWO TRAP', W(8, 'two'), t1, 'red'),           pin('X2', 'THE RIM', W(8, 'farthest'), t1, 'gold')], maxv=0.6)
    item('caption', S(8), t1 + 0.1, text='TWO TRAP · THREE TAKE THE CLOSEST PASSES · THE FARTHEST PROTECTS THE RIM')

    # =========================================================================================== CH3 INFLUENCING THE BALL
    cut['ch3'] = t0 = chcut(3)
    chapter(3, t0, 'Turn him to the sideline')
    t1 = nxt(11)
    gn = W(10, 'Not')
    clip('03-meet', t0, t1, 'strap', [(t0, 0.3), (W(10, 'inside'), ms['cross'] + 0.1), (gn, ms['steer'] + 0.2), (t1, ms['sideline'] + 0.4)],
         [key(t0, C_UP), key(t1, push(C_UP, 0.95), 'linear')],
         [ring('X1', S(10), t1, GOLD, 1.0, True), route('O1', ms['steer'], ms['sideline'] + 0.6, gn, t1, WHITE, True),
          ftext('CENTER LINE', -4.6, 14.6, S(10), W(10, 'inside'), 0.62)],
         [pin('X1', 'INSIDE SHOULDER', W(10, 'inside'), gn - 0.1, 'gold'), pin('X1', 'MIDDLE CLOSED', gn, t1, 'gold'),
          pin('O1', 'TO THE SIDELINE', W(10, 'turn'), t1, 'white')], maxv=0.6)
    item('caption', gn, t1 + 0.1, text='NOT TO STEAL · TAKE AWAY THE MIDDLE')
    t0, t1 = t1, nxt(12)
    clip('03-distance', t0, t1, 'strap', [(t0, ms['sideline'] + 0.1), (t1, ms['sideline'] + 0.7)], drift(C_TRAP, t0, t1, 6, 0.95),
         [cov('X1', 'O1', t0 + 0.2, t1, GOLD), ring('X1', t0, t1, GOLD, 1.0)], [], maxv=0.3)
    item('caption', t0 + 0.2, t1 + 0.1, text='CLOSE ENOUGH TO PRESSURE · FAR ENOUGH NOT TO BE BEATEN')
    t0, t1 = t1, chcut(4)
    clip('03-below', t0, t1, 'strap', [(t0, ms['steer'] + 0.2), (t1, ms['trigger'] - 0.1)], hold(C_HALF, t0, t1),
         [ring('X4', S(12), t1, GOLD, 1.0, True), ring('X3', W(12, 'middle'), t1, WHITE, 1.0)],
         [pin('X4', 'WAITS BELOW · OUT OF SIGHT', W(12, 'waits') - 0.1, W(12, 'shades') - 0.3, 'gold'), pin('X3', 'SHADES TO THE BALL', W(12, 'shades') - 0.2, t1, 'white')], maxv=0.6)

    # =========================================================================================== CH4 TRAPPING NEAR HALF COURT
    cut['ch4'] = t0 = chcut(4)
    chapter(4, t0, 'Triggers · angles · the lines')
    t1 = nxt(15)
    gnow = W(14, 'Now')
    clip('04-trigger', t0, t1, 'strap', [(t0, ms['sideline'] - 0.3), (gnow, ms['trigger'] - 0.05), (t1, ms['trigger'] + 0.25)], drift(C_TRAP, t0, t1, 5, 0.96),
         [ring('O1', W(14, 'dribbler') - 0.2, gnow, RED, 1.0), ring('X4', gnow, t1, GOLD, 1.0, True)],
         [pin('O1', 'TRIGGER', W(14, 'turns') - 0.1, gnow - 0.1, 'red'), pin('X4', 'NOW THE WING COMES', gnow, t1, 'gold')], maxv=0.4)
    item('caption', W(14, 'dribbler') - 0.1, gnow - 0.1, text='BACK TURNED · HEAD DOWN · PICKS UP THE BALL NEAR THE SIDELINE', sub='Triggers, not painted areas')
    t0, t1 = t1, nxt(16)
    gk = W(15, 'Knee')
    clip('04-approach', t0, t1, 'strap', [(t0, ms['trigger']), (W(15, 'chaser'), ms['trap'] - 0.05), (t1, ms['trap'] + 0.6)], drift(C_TRAP, t0, t1, -5, 0.95),
         [route('X4', ms['trigger'], ms['trap'], t0, gk, GOLD), trapz('O1', TR, ms['trap'], t0, t1)],
         [pin('X4', 'FROM THE BASELINE SIDE', W(15, 'baseline') - 0.2, gk - 0.1, 'gold'), pin('X1', 'SEALS THE MIDDLE', W(15, 'chaser'), gk - 0.1, 'gold')], maxv=0.5)
    item('caption', S(15), W(15, 'chaser') - 0.1, text='LOW AND UNDER CONTROL')
    item('caption', gk, t1 + 0.1, text='KNEE TO KNEE · HANDS UP · NO REACHING · NO CONTACT')
    t0, t1 = t1, nxt(17)
    gce = W(16, 'centre')
    clip('04-lines', t0, t1, 'strap', [(t0, ms['trap'] + 0.6), (t1, ms['trap'] + 1.2)], drift(C_LINES, t0, t1, 6, 0.96),
         [trapz('O1', TR, ms['trap'], t0, t1), ftext('CENTER LINE', 4.6, 14.5, S(16), t1, 0.62, RED), ftext('BACKCOURT', 4.6, 15.7, W(16, 'cannot') - 0.2, t1, 0.55, RED),
          dict(ftext('SIDELINE', 7.0, 16.4, W(16, 'sideline') - 0.2, t1, 0.55, RED), yaw=1.5708)], [], maxv=0.3)
    item('caption', W(16, 'Once'), gce - 0.1, text='BALL + BOTH FEET OVER: NO WAY BACK', sub='FIBA Art. 28 · 30')   # V2 SYS-7: shorter
    item('caption', gce, t1 + 0.1, text='CENTER LINE = THIRD DEFENDER · SIDELINE = FOURTH')
    t0, t1 = t1, nxt(18)
    clip('04-five', t0, t1, 'strap', [(t0, ms['trap'] + 1.2), (t1, ms['lob'] - 0.15)], drift(C_TRAP, t0, t1, -6, 0.95),
         [trapz('O1', TR, ms['trap'], t0, t1), ring('O1', t0 + 0.2, t1, RED, 1.0)], [], maxv=0.3)
    item('caption', t0 + 0.2, t1 + 0.1, text='CLOSELY GUARDED + HOLDING THE BALL: 5 SECONDS', sub='FIBA Art. 27')
    t0, t1 = t1, chcut(5)
    clip('04-behind', t0, t1, 'strap', [(t0, ms['trap'] + 0.1), (t1, ms['lob'] - 0.12)], drift(C_HALF, t0, t1, 6, 0.95),
         [trapz('O1', TR, ms['trap'], t0, t1), lanes('O1', [('O5', 'X3'), ('O2', 'X5')], W(18, 'middle'), t1), protect(W(18, 'weak-side'), t1)],
         [pin('X3', 'MIDDLE LANE', W(18, 'middle'), t1, 'gold'), pin('X5', 'DOWN THE LINE', W(18, 'baseline'), t1, 'gold'),
          pin('X2', 'THE RIM', W(18, 'weak-side'), t1, 'gold')], maxv=0.4)
    item('caption', S(18), t1 + 0.1, text='BEHIND THE TRAP')

    # =========================================================================================== CH5 CORNER TRAPPING
    cut['ch5'] = t0 = chcut(5)
    chapter(5, t0, 'Trap on the catch')
    t1 = nxt(21)
    gtc = W(20, 'trap')
    clip('05-catch', t0, t1, 'ctrap', [(t0, mc['p_wing_c'] + 0.2), (W(20, 'slow'), mc['p_corner'] - 0.1), (gtc, mc['trap'] - 0.1), (t1, mc['trap'] + 0.6)],
         drift(C_CORNER, t0, t1, 5, 0.96), passes('ctrap', mc['p_corner'] - 0.1, mc['p_corner'] + 0.1, t0, t1) + [trapz('O4', CT, mc['trap'], t0, t1)],
         [pin('O2', 'SLOW PASS', W(20, 'slow') - 0.1, gtc - 0.1, 'white'), pin('X5', 'TRAP ON THE CATCH', gtc, t1, 'red')], maxv=0.9)
    t0, t1 = t1, nxt(22)
    clip('05-support', t0, t1, 'ctrap', [(t0, mc['trap'] + 0.6), (t1, mc['lob'] - 0.1)], drift(C_CORNER, t0, t1, -6, 0.95),
         [trapz('O4', CT, mc['trap'], t0, t1), lanes('O4', [('O5', 'X3'), ('O2', 'X1')], S(21), t1), protect(W(21, 'weak-side'), t1)],
         [pin('X3', 'FRONTS THE POST', W(21, 'fronts') - 0.2, t1, 'gold'), pin('X1', 'DENIES THE PASS BACK', W(21, 'denies') - 0.2, t1, 'gold'),
          pin('X2', 'THE RIM', W(21, 'weak-side'), t1, 'gold')], maxv=0.4)
    t0, t1 = t1, chcut(6)
    mcb = M['ctrapbad']
    clip('05-gift', t0, t1, 'ctrapbad', [(t0, mcb['p_corner_c'] - 0.2 if 'p_corner_c' in mcb else 5.9), (W(22, 'If'), mcb['p_post'] - 0.2), (t1, mcb['layup_in'] + 0.4)],
         [key(t0, C_CORNER), key(t1, push(C_CORNER, 0.95), 'linear')],
         passes('ctrapbad', mcb['p_post'] - 0.1, 99, t0, t1, RED) + [ring('O5', S(22) + 0.3, t1, RED, 1.05)],
         [pin('X3', 'NOT FRONTING', S(22) + 0.3, W(22, 'If') - 0.1, 'red'), pin('O5', 'ONE BOUNCE PASS', W(22, 'one'), t1, 'red')], maxv=1.0)
    item('caption', S(22), t1 + 0.1, text='AN UNSUPPORTED CORNER TRAP IS A GIFT', tone='red')

    # =========================================================================================== CH6 ROTATIONS BEHIND THE TRAP
    cut['ch6'] = t0 = chcut(6)
    chapter(6, t0, 'Three guard four')
    t1 = nxt(25)
    clip('06-numbers', t0, t1, 'behind', [(t0, mb['trap'] - 0.8), (W(24, 'Three'), mb['trap'] + 0.1), (t1, mb['flash'] - 0.1)], drift(C_HALF, t0, t1, 6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), band(['X2', 'X3', 'X5'], W(24, 'Three'), t1, GOLD, 0.2), band(['O2', 'O3', 'O4', 'O5'], W(24, 'four'), t1, WHITE, 0.12)],
         [pin('X4', 'TWO TRAP', W(24, 'Two'), t1, 'red'), pin('X3', '3 v 4', W(24, 'Three'), W(24, 'dangerous') - 0.1, 'gold'),
          pin('X3', 'DANGEROUS PASSES FIRST', W(24, 'dangerous'), t1, 'gold')], maxv=0.5)
    t0, t1 = t1, nxt(26)
    gbc = W(25, 'baseline')
    clip('06-flash-cut', t0, t1, 'behind', [(t0, mb['flash'] - 0.1), (W(25, 'middle'), mb['flash'] + 0.4), (gbc, mb['cut']), (t1, mb['skip'] - 0.05)],
         drift(C_HALF, t0, t1, -6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), route('O5', mb['flash'] - 0.3, mb['cut'], t0, gbc, WHITE, True), route('O4', mb['cut'], mb['skip'], gbc - 0.2, t1, WHITE, True),
          route('X3', mb['flash'], mb['cut'], W(25, 'middle'), gbc, GOLD), route('X5', mb['cut'], mb['skip'], gbc, t1, GOLD)],
         [pin('O5', 'FLASH', S(25), W(25, 'middle') - 0.1, 'white'), pin('X3', 'STEPS IN FRONT', W(25, 'steps') - 0.2, gbc - 0.1, 'gold'),
          pin('O4', 'BASELINE CUT', gbc - 0.1, W(25, 'takes') - 0.1, 'white'), pin('X5', 'TAKES IT', W(25, 'takes') - 0.1, t1, 'gold')], maxv=0.6)
    t0, t1 = t1, chcut(7)
    gmv = W(26, 'Move')
    clip('06-skip', t0, t1, 'behind', [(t0, mb['skip'] - 0.3), (gmv, mb['skip'] + 0.9), (t1, DUR['behind'] - 0.6)], [key(t0, C_HALF), key(t1, push(C_HALF, 0.95), 'linear')],
         passes('behind', 0, 99, t0, t1) + [prev(DEF, mb['skip'], mb['skip_c'], gmv, t1)],
         [pin('X2', 'SHORT CLOSEOUT', W(26, 'closes') - 0.2, gmv - 0.1, 'gold'), pin('X3', 'EVERYONE SLIDES', W(26, 'everyone'), gmv - 0.1, 'white')], maxv=0.7)
    item('caption', gmv, t1 + 0.1, text='MOVE WHILE THE BALL IS IN THE AIR')

    # =========================================================================================== CH7 ANTICIPATION
    cut['ch7'] = t0 = chcut(7)
    chapter(7, t0, 'Controlled interceptions')
    t1 = nxt(29)
    gal = W(28, 'already')
    clip('07-lob', t0, t1, 'strap', [(t0, ms['trap'] + 0.2), (gal, ms['lob'] - 0.05), (t1, ms['p_lob_c'] + 0.3)], drift(C_TRAP, t0, t1, 7, 0.94),
         passes('strap', 0, 99, t0, t1) + [trapz('O1', TR, ms['trap'], t0, t1, fade=ms['lob'] + 0.2), ring('X3', gal - 0.2, t1, GOLD, 1.0, True)],
         [pin('X3', 'ALREADY IN THE LANE', gal, t1, 'gold')], maxv=0.6)
    item('badge', gal, t1, text='SLOW MOTION', tone='white')
    t0, t1 = t1, nxt(30)
    clip('07-deflect', t0, t1, 'ctrap', [(t0, mc['lob'] - 0.5), (W(29, 'catch'), mc['lob'] + 0.2), (t1, mc['run'] + 0.6)], drift(C_CORNER, t0, t1, -6, 0.95),
         passes('ctrap', mc['lob'] - 0.1, 99, t0, t1) + [trapz('O4', CT, mc['trap'], t0, t1, fade=mc['lob'] + 0.2)],
         [pin('X1', 'CATCH IT', W(29, 'catch'), t1, 'gold')], maxv=0.7)
    item('caption', S(29), W(29, 'If') - 0.1, text='DEFLECT OR CATCH')   # V2 SYS-7: shorter
    item('caption', W(29, 'If'), t1 + 0.1, text='BEATEN? RECOVER TO YOUR AREA', tone='white')   # V2 SYS-7: shorter
    t0, t1 = t1, nxt(31)
    gj = W(30, 'jumps')
    clip('07-gamble', t0, t1, 'gamble', [(t0, mg['gamble'] - 1.0), (gj, mg['gamble'] - 0.1), (W(30, 'passer'), mg['p_hp'] - 0.2), (W(30, 'layup'), mg['layup'] - 0.1),
                                         (t1, mg['layup_in'] + 0.4)], [key(t0, C_HALF), key(t1, push(C_HALF, 0.95), 'linear')],
         passes('gamble', 0, 99, t0, t1, RED) + [ring('X3', gj - 0.1, t1, RED, 1.05)],
         [pin('X3', 'TOO EARLY', gj, W(30, 'passer') - 0.1, 'red'), pin('O5', 'HIGH POST EMPTY', W(30, 'high') - 0.1, W(30, 'layup') - 0.1, 'red'),
          pin('O4', 'LAYUP', W(30, 'layup'), t1, 'red')], maxv=1.0)
    item('caption', S(30), t1 + 0.1, text='THE GAMBLE', tone='red')
    t0, t1 = t1, chcut(8)
    clip('07-rule', t0, t1, 'behind', [(t0, mb['flash'] - 0.2), (t1, mb['cut'] + 0.4)], drift(C_HALF, t0, t1, 6, 0.95),
         [trapz('O1', TR, mb['trap'], t0, t1), ring('X3', t0, t1, GOLD, 1.0)], [pin('X3', 'STAYS IN HIS AREA', W(31, 'Do') - 0.2, t1, 'gold')], maxv=0.5)
    item('caption', S(31), t1 + 0.1, text='CAN’T GET THERE WITHOUT LEAVING YOUR AREA? DO NOT GO')

    # =========================================================================================== CH8 ABANDON THE TRAP
    cut['ch8'] = t0 = chcut(8)
    chapter(8, t0, 'Basket first')
    t1 = nxt(34)
    gbf = W(33, 'Basket')
    clip('08-escape', t0, t1, 'escape', [(t0, me['reverse'] - 0.8), (W(33, 'Stop'), me['reverse_c'] - 0.1), (gbf, me['reverse_c'] + 0.4), (t1, me['reverse2_c'] + 0.6)],
         [key(t0, C_TRAP), key(gbf, C_HALF), key(t1, C_HALF)],
         passes('escape', 0, me['reverse'] + 0.1, t0, t1) + [trapz('O1', TR, me['reverse'] - 0.5, t0, t1, fade=me['reverse'] + 0.1),
                                                              route('X5', me['reverse_c'], me['kick'], gbf, t1, GOLD), protect(W(33, 'nearest'), t1, ('X5', 'X2'))],
         [pin('O4', 'ESCAPED', S(33) + 0.4, W(33, 'Stop') - 0.1, 'white'), pin('X4', 'STOP TRAPPING', W(33, 'Stop'), gbf - 0.1, 'white'),
          pin('X5', 'RIM FIRST', gbf, t1, 'gold')], maxv=1.0)
    t0, t1 = t1, nxt(35)
    gfi = W(34, 'Find')
    clip('08-back', t0, t1, 'escape', [(t0, me['reverse2_c'] + 0.4), (gfi, me['kick'] - 0.1), (t1, me['shot'] + 0.3)], [key(t0, C_HALF), key(t1, push(C_HALF, 0.95), 'linear')],
         passes('escape', me['reverse2'], 99, t0, t1) + [route('X1', me['reverse_c'], me['kick'], t0, gfi, GOLD), route('X4', me['reverse_c'], me['kick'], t0, gfi, GOLD)],
         [pin('X1', 'SPRINT BACK', S(34), W(34, 'ball') - 0.1, 'gold'), pin('X4', 'SPRINT BACK', S(34) + 0.1, W(34, 'ball') - 0.1, 'gold'),
          pin('X1', 'BALL!', W(34, 'ball'), gfi - 0.1, 'white'), pin('X3', 'HELP!', W(34, 'help'), gfi - 0.1, 'white'), pin('X5', 'CORNER!', W(34, 'corner'), gfi - 0.1, 'white'),
          pin('X1', 'CONTEST', gfi + 0.5, t1, 'gold')], maxv=1.0)
    item('caption', gfi, t1 + 0.1, text='FIND SHOOTERS · REBUILD THE ZONE')
    t0, t1 = t1, chcut(9)
    mm = M['m_basket']
    clip('08-chase', t0, t1, 'm_basket', [(t0, mm['p_cut'] - 0.6), (t1, mm['layup_in'] + 0.4)], [key(t0, C_HALF), key(t1, push(C_HALF, 0.95), 'linear')],
         passes('m_basket', mm['p_cut'] - 0.1, 99, t0, t1, RED) + [space(0.0, 1.6, t0 + 0.3, t1, 1.3, RED)], [pin('O2', 'EASY BASKET', W(35, 'easy') - 0.2, t1, 'red')], maxv=1.0)
    item('caption', S(35), t1 + 0.1, text='KEEP CHASING = THE EASY BASKET', tone='red')

    # =========================================================================================== CH9 COMMON MISTAKES
    cut['ch9'] = chcut(9)
    chapter(9, cut['ch9'], 'Mistake → correct execution')
    mx = lambda k: M[k]
    #  line, fix word, bad play, bad event end, bad caption, red rings, good play, good start, fix caption, gold rings, camera
    MI = [(37, 'Trap', 'm_support', mx('m_support')['shot_in'] + 0.3, 'TRAP WITHOUT SUPPORT · THE PASS DOWN THE LINE IS FREE', ['O2'],
           'strap', ms['trap'] - 0.5, 'TRAP ONLY WHEN THE THREE BEHIND ARE READY', ['X3', 'X5', 'X2'], C_HALF),
          (38, 'Own', 'm_highpost', mx('m_highpost')['shot_in'] + 0.3, 'HIGH POST OPEN · THE TRAP IS BEATEN', ['O5'],
           'behind', mb['flash'] - 0.3, 'OWN THE MIDDLE', ['X3'], C_HALF),
          (39, 'Come', 'm_angle', mx('m_angle')['p_kick_c'] + 0.5, 'POOR ANGLE · BACK TO THE MIDDLE', ['X4'],
           'strap', ms['trigger'] - 0.3, 'COME FROM THE BASELINE SIDE', ['X4'], C_TRAP),
          (40, 'Close', 'm_split', mx('m_split')['layup_in'] + 0.3, 'A GAP BETWEEN THE TRAPPERS · SPLIT', ['X1', 'X4'],
           'strap', ms['trap'] - 0.5, 'CLOSE THE GAP', ['X1', 'X4'], C_TRAP),
          (41, 'See', 'm_shooter', mx('m_shooter')['shot_in'] + 0.3, 'WEAK-SIDE SHOOTER LOST · OPEN THREE', ['O3'],
           'behind', mb['skip'] - 0.4, 'SEE BALL · SEE SHOOTER', ['X2'], C_HALF),
          (42, 'Intercept', 'gamble', mg['layup_in'] + 0.3, 'OVERCOMMITTING · FOUR ON THREE', ['X3'],
           'strap', ms['lob'] - 0.9, 'INTERCEPT ONLY WHAT YOU CAN REACH', ['X3'], C_TRAP),
          (43, 'When', 'm_basket', mm['layup_in'] + 0.3, 'NOBODY HOME', ['O2'],
           'escape', me['reverse'] - 0.2, 'TRAP BREAKS: FIRST STEP BACK TO THE RIM', ['X5', 'X2'], C_HALF)]
    BADCAM = {'m_angle': C_TRAP, 'm_split': C_HALF, 'gamble': C_HALF}

    def tzone(k, fr, to):
        """the sideline trap zone of a mistake / fix clip (fades when the ball leaves the trap or the dribbler splits it)"""
        if 'trap' not in M[k]:
            return []
        ps = [e['t0'] for e in PL[k]['ball'] if e['type'] == 'pass' and e['t0'] > M[k]['trap']]
        fade = M[k].get('split', ps[0] if ps else None)
        return [trapz('O1', TR, M[k]['trap'], fr, to, fade=(fade + 0.2) if fade else None)]
    for i, (k, cw, bad, ev, txt, rb, good, pg, fix, rg, cm) in enumerate(MI):
        a = r3(cut['ch9'] + 2.6) if i == 0 else nxt(k)
        if i == 0:
            clip('09-card', cut['ch9'], a, bad, [(cut['ch9'], 0.0), (a, 0.4)], drift(C_MAIN, cut['ch9'], a, 5, 0.97), maxv=0.3)
        b = nxt(k + 1) if k < 43 else chcut(10)
        gc = r3(W(k, cw) - 0.15)
        p_end = min(DUR[bad], ev)
        p_start = max(0.0, p_end - 1.0 * (gc - a))
        bc = BADCAM.get(bad, cm)
        clip(f'09-m{i + 1}-bad', a, gc, bad, [(a, p_start), (gc, p_end)], [key(a, bc), key(gc, push(bc, 0.96), 'linear')],
             passes(bad, 0, 99, a, gc, RED) + tzone(bad, a, gc) + [ring(p, a + 0.3, gc, RED, 1.05) for p in rb], maxv=1.12)
        clip(f'09-m{i + 1}-good', gc, b, good, [(gc, pg), (b, min(DUR[good], pg + 1.0 * (b - gc)))], [key(gc, cm), key(b, push(cm, 0.96), 'linear')],
             passes(good, pg - 0.5, 99, gc, b, GOLD) + tzone(good, gc, b) + [ring(p, gc + 0.1, b, GOLD, 1.05, True) for p in rg], maxv=1.12)
        va = max(a, S(k) - 0.2)
        item('verdict', va + 0.02, gc, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', va + 0.35, gc, text=txt, tone='red')
        item('verdict', gc + 0.02, b, kind='correct', label='CORRECT EXECUTION', hold=1.4)
        item('caption', gc + 0.35, b, text=fix)

    # =========================================================================================== CH10 GAME SITUATIONS
    cut['ch10'] = t0 = chcut(10)
    chapter(10, t0, 'Game speed · then the replay')
    t1 = nxt(45)
    clip('10-card', t0, t1, 'align', [(t0, 0.0), (t1, 0.8)], drift(C_MAIN, t0, t1, -5, 0.97), [links(t0 + 0.3, t1)], maxv=0.4)
    FOLLOW = {'strap': [(0.0, C_MAIN), (ms['steer'], C_TRAP)],
              'ctrap': [(0.0, C_HALF), (mc['p_corner'] - 0.3, C_CORNER)],
              'escape': [(0.0, C_MAIN), (me['reverse'] + 0.4, C_HALF)]}
    SIT = [(45, 'strap', 0.3, ms['run'] + 0.6), (47, 'ctrap', 1.6, mc['run'] + 0.4), (49, 'escape', 2.6, me['rim'])]
    for j, (k, pk, p0, p1) in enumerate(SIT):
        st, ge = nxt(k), nxt(k + 1)
        spd = (p1 - p0) / (ge - st)
        if spd > 1.12:
            p0 = p1 - 1.12 * (ge - st)
            spd = 1.12
        g_of = lambda pt: st + (pt - p0) / spd
        cams = [key(max(st, g_of(pt)), c) for pt, c in FOLLOW[pk]] + [key(ge, push(FOLLOW[pk][-1][1], 0.97), 'linear')]
        clip(f'10-live{j + 1}', st, ge, pk, [(st, p0), (ge, p1)], cams, [], [], maxv=1.12)
        item('caption', S(k), Ee(k) + 0.6, text=f'SITUATION {j + 1}', tone='white')
        item('badge', Ee(k) + 0.3, ge, text='GAME SPEED')
        cut[f'live{j + 1}'] = st
    # replay 1: the sideline trap, picked off
    a, b = nxt(46), nxt(47)
    clip('10-replay1', a, b, 'strap', [(a, ms['steer'] - 0.2), (W(46, 'wing'), ms['trap'] - 0.1), (W(46, 'middle'), ms['lob'] - 0.3), (W(46, 'Picked'), ms['p_lob_c']),
                                       (b, ms['run'] + 0.5)], [key(a, C_TRAP), key(b, push(C_TRAP, 0.95), 'linear')],
         passes('strap', 0, 99, a, b) + [trapz('O1', TR, ms['trap'], a, b, fade=ms['lob'] + 0.2)],
         [pin('X1', 'TURNS THE BALL', S(46), W(46, 'wing') - 0.1, 'gold'), pin('X4', 'TRAPS', W(46, 'wing'), W(46, 'middle') - 0.1, 'gold'),
          pin('X3', 'READS THE LOB', W(46, 'middle'), W(46, 'Picked') - 0.1, 'gold'), pin('X3', 'PICKED OFF', W(46, 'Picked'), b, 'gold')], maxv=1.0)
    item('badge', a, b, text='TACTICAL REPLAY')
    # replay 2: the corner trap, turnover
    a, b = nxt(48), nxt(49)
    clip('10-replay2', a, b, 'ctrap', [(a, mc['p_corner'] - 0.4), (W(48, 'trap'), mc['trap'] - 0.1), (W(48, 'Turnover'), mc['p_lob_c']), (b, mc['run'] + 0.6)],
         [key(a, C_CORNER), key(b, push(C_CORNER, 0.95), 'linear')],
         passes('ctrap', mc['p_corner'] - 0.1, 99, a, b) + [trapz('O4', CT, mc['trap'], a, b, fade=mc['lob'] + 0.2), protect(W(48, 'rim'), b)],
         [pin('O2', 'SLOW PASS', S(48), W(48, 'trap') - 0.1, 'white'), pin('X5', 'TRAP ON THE CATCH', W(48, 'trap'), W(48, 'Post') - 0.1, 'red'),
          pin('X3', 'POST FRONTED', W(48, 'Post'), W(48, 'Turnover') - 0.1, 'gold'), pin('X1', 'WING DENIED', W(48, 'wing'), W(48, 'Turnover') - 0.1, 'gold'),
          pin('X2', 'RIM', W(48, 'rim'), W(48, 'Turnover') - 0.1, 'gold'), pin('X1', 'TURNOVER', W(48, 'Turnover'), b, 'gold')], maxv=1.0)
    item('badge', a, b, text='TACTICAL REPLAY')
    # replay 3: the escape, no chasing, contested shot
    a, b = nxt(50), nxt(51)
    clip('10-replay3', a, b, 'escape', [(a, me['reverse'] - 0.6), (W(50, 'No'), me['reverse_c'] + 0.1), (W(50, 'trappers'), me['reverse2'] + 0.1),
                                        (W(50, 'Contested'), me['contested']), (b, me['rim'] + 0.4)], [key(a, C_TRAP), key(W(50, 'No'), C_HALF), key(b, push(C_HALF, 0.95), 'linear')],
         passes('escape', 0, 99, a, b) + [trapz('O1', TR, me['reverse'] - 0.5, a, b, fade=me['reverse'] + 0.1)],
         [pin('O4', 'ESCAPES', S(50) + 0.3, W(50, 'No') - 0.1, 'white'), pin('X5', 'RIM FIRST', W(50, 'rim'), W(50, 'Contested') - 0.1, 'gold'),
          pin('X1', 'SPRINTS BACK', W(50, 'trappers'), W(50, 'zone') - 0.1, 'gold'), pin('X3', 'ZONE REBUILT', W(50, 'zone'), W(50, 'Contested') - 0.1, 'gold'),
          pin('X1', 'CONTESTED', W(50, 'Contested'), b, 'gold')], maxv=1.0)
    item('badge', a, b, text='TACTICAL REPLAY')
    # strengths / limits
    t0, t1 = nxt(51), nxt(52)
    clip('10-limits', t0, t1, 'behind', [(t0, 0.3), (t1, DUR['behind'] - 0.2)], hold(C_HALF_P, t0, t1),
         [trapz('O1', TR, mb['trap'], t0, t1, fade=mb['skip'] + 0.2)] + passes('behind', 0, 99, t0, t1), maxv=1.0)
    item('point', S(51) + 0.2, t1 + 0.2, heading='Strengths · Limits', items=[
        {'text': 'Speeds up the offense', 'at': r3(W(51, 'speeds') - 0.05)}, {'text': 'Creates turnovers', 'at': r3(W(51, 'creates') - 0.05)},
        {'text': 'Sets the tempo', 'at': r3(W(51, 'sets') - 0.05)},
        {'text': 'Gives up the weak side', 'at': r3(W(51, 'gives') - 0.05), 'tone': 'white'},
        {'text': 'Demands fitness and talk', 'at': r3(W(51, 'demands') - 0.05), 'tone': 'white'},
        {'text': 'Patient passing punishes it', 'at': r3(W(51, 'patient') - 0.05), 'tone': 'white'},
        {'text': 'Use it in moments', 'at': r3(W(51, 'Use') - 0.05)}])
    # summary + outro
    t0 = t1
    cut['summary'] = t0
    cut['outro'] = t1 = r3(W(52, 'E2A') - 0.4)
    clip('10-summary', t0, t1, 'strap', [(t0, 0.6), (t1, ms['p_lob_c'] + 0.2)], hold(C_SUM, t0, t1, 0.97),
         [trapz('O1', TR, ms['trap'], t0, t1, fade=ms['lob'] + 0.2)], maxv=1.0)
    item('summary', t0 + 0.2, t1 + 0.3, heading='THE 1-3-1 HALF-COURT TRAP · FOUR KEYS', items=[
        {'text': 'STEER THE BALL', 'at': r3(W(52, 'Steer') - 0.1)}, {'text': 'TRAP WITH SUPPORT', 'at': r3(W(52, 'Trap') - 0.1)},
        {'text': 'PROTECT THE BASKET', 'at': r3(W(52, 'Protect') - 0.1)}, {'text': 'KNOW WHEN TO LET IT GO', 'at': r3(W(52, 'know') - 0.1)}])
    clip('10-end', t1, END, 'align', [(t1, DUR['align'] - 0.01), (END, DUR['align'])], [key(t1, C_OUT), key(END, push(C_OUT, 0.96), 'linear')], mk=False)
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    shots.sort(key=lambda s: s['at'])           # the renderer walks the shots in time order (chapter 10 adds live clips first)
    # persistent layer
    chs = [cut[f'ch{n}'] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        a = Ee(CH_LINE[n - 1]) + 0.4
        b = (chs[n] if n < NCH else cut['outro']) - 0.1
        item('tag', a, b, n=n, title=CHAPTERS[n - 1])
    item('legend2', cut['ch1'] + 0.3, cut['ch9'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · 1-3-1 HALF-COURT TRAP'})
    item('bug', S(0) + 1.8, cut['outro'])
    item('progress', S(0) + 1.4, cut['outro'], marks=[r3(c) for c in chs[1:]], end=r3(cut['outro']))

    # SYS-7 (13 Dec 2026, owner QA; same pass as E2AL-017 V2): reading time. A caption needs words / 3.3 + 0.6 s; a short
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

    ep = {'id': 'e2al-035-131-half-court-trap', 'title': 'E2A LEARN 035 - The 1-3-1 Half-Court Trap', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': C_MAIN, 'HALF': C_HALF, 'TRAP': C_TRAP, 'UP': C_UP, 'CORNER': C_CORNER}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al035.fit.words.json'))
    ap.add_argument('--voice', default='e2al035/voice.wav')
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
