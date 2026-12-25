#!/usr/bin/env python3
"""E2A LEARN 002 - The 2-3 Zone Defense (E2AL-002). Premium 16:9 masterclass, composition E2ALearn (1920x1080, 30 fps),
same architecture as E2AL-001: Tactical3D (court, players, ball, 3D telestration) + the E2A Learn graphic layer.
Defensive perspective: pins name each defender's job, rings / routes / prevMarks show the rotation, red = mistakes.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words
(learn/episodes/E2AL-002/e2al002.fit.words.json, produced by _voice.py from the ONE Nathaniel take).
Plays: learn/episodes/E2AL-002/plays.py -> tactical/plays/e2al2-*.json (+ 4 E2AL-001 plays reused) (validated, learn/lib/validate.py).

  python3 learn/episodes/E2AL-002/_gen-e2al002.py --voice e2al002/mix.final.wav --out /tmp/e2al2/props.json [--meta M.json]
"""
import argparse, json, math, os, re, sys


D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), '..', 'tools'))
import v3map as _v3  # noqa: E402
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
NEW = ('rot', 'hp', 'sc', 'overload', 'c5-bad', 'c5-good', 'reb', 'm-nobox', 'm-static', 'm-double', 'm-hp-good', 'full')
OLD = ('c6-c-highpost', 'c6-b-drive', 'c6-f-skip')          # E2AL-001 plays reused as they are (mistake examples)
PIDS = {**{k: f'e2al2-{k}' for k in NEW}, **{k: f'e2al-{k}' for k in OLD}}
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in PIDS.items()}
M = {k: p['marks'] for k, p in PL.items()}
E = lambda x, y: [r3(-x), r3(y)]           # coach frame (x right-positive, y from the baseline) -> engine floor point
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding the 2-3 zone', 'Individual responsibilities', 'Defensive rotations', 'High post & short corner',
            'Communication & discipline', 'Defensive rebounding', 'Common mistakes', 'A complete possession']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=34, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.08)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 10.4)
CAM_MAIN = cam(COURT)
CAM_PANEL = cam(COURT, safe=(0.03, 0.34, 0.12, 0.08))           # key-point panel on the right
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))              # summary list on the left
CAM_TOP = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.03, 0.11, 0.07))
CAM_TOP_PANEL = cam(COURT, pitch=16, fov=40, safe=(0.03, 0.34, 0.11, 0.07))
CAM_CLOSE = cam((-4.6, 6.4, 0.2, 8.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
CAM_CLOSE_L = cam((-6.4, 4.6, 0.2, 8.6), pitch=36, safe=(0.04, 0.04, 0.13, 0.15))
CAM_OUTLET = cam((-7.3, 7.3, -0.1, 14.2), safe=(0.03, 0.03, 0.12, 0.2))                       # V4 (C-002-3): court widened to y 14 for the outlet + run
CAM_INTRO_A = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False, decay=None: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                                           'consume': decay is None, **({'decay': decay} if decay else {}), 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
links = lambda fr, to, hull=False: {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X3', 'X5', 'X4']], 'links2': [['X1', 'X3'], ['X2', 'X4']], 'color': WHITE,
                                    'opacity': 0.55, 'width': 0.07, 'gap': 0.55, 'hull': hull, 'hullOpacity': 0.07, 'from': fr, 'to': to}
band = lambda ids, fr, to, color=WHITE, op=0.18: {'type': 'groupBand', 'ids': ids, 'color': color, 'w': 1.25, 'opacity': op, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}), 'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.62, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
prev = lambda ids, at, t1, fr, to: {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'arrows': True, 'color': WHITE, 'from': fr, 'to': to}
protect = lambda fr, to: {'type': 'protect', 'ids': ['X3', 'X4', 'X5'], 'rim': True, 'rimR': 1.6, 'color': WHITE, 'opacity': 0.16, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}


def passes(k, t_lo=0, t_hi=99, fr=None, to=None):
    """pass dashes for every pass of play k released in [t_lo, t_hi] (play time); fr/to = global visibility window"""
    out = []
    for e in PL[k]['ball']:
        if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6:
            out.append(dash(e['from'], e['to'], e['t0'], e['t1'], fr, to))
    return out


# ---------------------------------------------------------------------------------------------------------- V4 no-flicker
def read_time(learn, wps=3.3, base=0.6):
    """SYS-7 (owner 13 Dec): a caption / point stays on screen at least words/3.3 + 0.6 s. The 'from' (voice anchor)
    never moves: the 'to' is extended, up to the start of the next item of the same type."""
    for i, it in enumerate(learn):
        if it['type'] not in ('caption', 'point') or it['to'] <= 0:
            continue
        txt = ' '.join([it.get('text', ''), it.get('sub', ''), it.get('heading', '')] + [x.get('text', '') for x in it.get('items', [])])
        need = len(txt.split()) / wps + base
        if it['to'] - it['from'] >= need:
            continue
        nxt = min([o['from'] for o in learn if o is not it and o['type'] == it['type'] and o['from'] >= it['from']] + [1e9])
        it['to'] = r3(min(it['from'] + need, nxt))
        if it['to'] - it['from'] < need - 1e-3:
            print('SYS-7 WARNING: still short', it['type'], it['from'], txt)


def bridge_cuts(shots, learn, eps=0.06):
    """V4 (13 Dec audit E2AL-002-V-FLICKER): an overlay that is the same on both sides of a cut (player markers, zone
    links, the same floor label...) used to fade out at the end of one shot and fade in at the start of the next: 2-3
    frames without it. Same overlay (all keys but from/to) ending at the cut and starting at it -> emitted as one span:
    the outgoing one runs past the cut, the incoming one starts before it (no fades at the cut). Same for consecutive
    identical screen items (pins) and Learn items (badges, tags) that touch."""
    sig = lambda o: json.dumps({k: v for k, v in o.items() if k not in ('from', 'to')}, sort_keys=True)
    for A, B in zip(shots, shots[1:]):
        if A['play'] != B['play']:
            continue                                      # another play: the markers really are other players
        cut = r3(B['at'] - A['at'])
        for key_ in ('ov3', 'screen'):
            nxt = {}
            for o in B[key_]:
                if o.get('from') is not None and abs(o['from']) <= eps:
                    nxt.setdefault(sig(o), []).append(o)
            for o in A[key_]:
                if o.get('to') is None or abs(o['to'] - cut) > eps:
                    continue
                m = nxt.get(sig(o))
                if m:
                    o['to'] = r3(cut + 1.0)
                    m.pop(0)['from'] = -1.0
                    if not m:
                        nxt.pop(sig(o))
    learn.sort(key=lambda x: x['from'])
    for i, a in enumerate(learn):
        for b in learn[i + 1:]:
            if b['from'] > a['to'] + eps:
                break
            if b is not a and a['type'] in ('badge',) and sig(a) == sig(b) and abs(b['from'] - a['to']) <= eps + 0.1:
                a['to'] = b['to']
                b['_drop'] = True
    learn[:] = [x for x in learn if not x.pop('_drop', False)]


# ---------------------------------------------------------------------------------------------------------- the edit
def pend(k):
    return M[k]['end']


# ---------------------------------------------------------------------------------------------------------- the edit
def build(words, voice, music=None):
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    L = [[w for w in words if w['line'] == k] for k in range(len(lines))]
    L = _v3.old_index(L, json.load(open(os.path.join(D, 'script.json'))))   # V3: keyed by V2 line index ('k+n' = inserted)
    S = lambda k: L[k][0]['start']
    Ee = lambda k: L[k][-1]['end']

    def W(k, word, n=0):
        hits = [w['start'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    def WE(k, word, n=0):
        hits = [w['end'] for w in L[k] if norm(w['text']) == norm(word)]
        return hits[n]

    END = r3(words[-1]['end'] + 3.6)
    shots, learn, SPEEDS = [], [], {}

    def add(sid, at, play, rm, cams, ov=(), scr=()):
        loc = lambda g: r3(g - at)
        rml = [[loc(a), r3(b)] for a, b in rm]
        sp = []
        for (a, pa), (b, pb) in zip(rml, rml[1:]):
            assert b > a, (sid, 'remap not increasing', a, b)
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, 'playback speed', round(v, 3), a, b)
            sp.append(round(v, 2))
        assert rml[-1][1] <= PL[play]['duration'] + 1e-3, (sid, 'remap past the play end', rml[-1][1], PL[play]['duration'])
        # V4 (audit V-CATCHSNAP): at exactly t = duration no hold is active (holds end at `to`, exclusive), so the v33
        # ball fell back to the engine ball, 0.7 m away from the hands, for the frozen tail of a clip. Play time is kept
        # 4 ms short of the end (strictly increasing, as the engine needs).
        cap = PL[play]['duration'] - 0.004
        for i in range(len(rml) - 1, -1, -1):
            lim = cap if i == len(rml) - 1 else rml[i + 1][1] - 0.0001
            rml[i][1] = r3(min(rml[i][1], lim)) if rml[i][1] > lim else rml[i][1]
        SPEEDS[sid] = sp
        conv = []
        for o in ov:
            o = dict(o)
            if o.get('from') is not None:
                o['from'] = loc(o['from'])
            if o.get('to') is not None:
                o['to'] = loc(o['to'])
            conv.append(o)
        sc = []
        for o in scr:
            o = dict(o)
            o['from'], o['to'] = loc(o['from']), loc(o['to'])
            sc.append(o)
        shots.append({'id': sid, 'name': sid, 'at': r3(at), 'play': play, 'remap': rml,
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv, 'screen': sc, 'sfx': []})

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def RM(t0, t1, pts):
        """remap from anchor points [(global, play)], holding the first play time before and the last after"""
        out = [[t0, pts[0][1]]] if pts[0][0] > t0 + 0.02 else []
        for g, p in pts:
            if out and g <= out[-1][0] + 1e-3:
                continue
            out.append([g, p])
        if out[0][0] > t0 + 1e-6:
            out.insert(0, [t0, out[0][1]])
        out[0][0] = t0
        if t1 > out[-1][0] + 0.02:
            out.append([t1, out[-1][1] + 0.0001])
        # tiny holds: a key equal to the previous play time keeps 0 speed (freeze); bump to keep the engine strictly monotonic
        for i in range(1, len(out)):
            if out[i][1] <= out[i - 1][1]:
                out[i][1] = out[i - 1][1] + 0.0001
        return out

    def bad_finish(pid):
        """V8: end of a mistake clip = last ball action (pass/shot/rebound end, or the start of the final hold) + 1.2 s"""
        ev = PL[pid]['ball'][-1]
        last = ev['from'] if ev['type'] == 'hold' else ev['t1']
        return min(PL[pid]['duration'], last + 1.2)

    def play_at(g, p0, p1, rate=1.0):
        """anchors: play time p0 at global g, then p1 reached at the given rate"""
        return [(g, p0), (g + (p1 - p0) / rate, p1)]

    cut = {}
    pins = lambda specs: [pin(p, txt, a, b, tone) for p, txt, a, b, tone in specs]

    # ================================================================================================ 00 INTRO
    cut['ch1'] = r3(S(1) - 0.7)
    t0, t1 = 0.0, cut['ch1']
    add('00-intro', t0, 'rot', RM(t0, t1, [(t0, 0.0)]), [key(0, CAM_INTRO_A), key(t1, CAM_PANEL)],
        markers(W(0, 'You') - 0.4, t1) + [links(W(0, 'what') - 0.2, t1, hull=True)])
    item('intro', 0, W(0, 'You') - 0.1, kicker='E2A LEARN  ·  DEFENSE  ·  ZONE DEFENSE', title=['THE 2-3', 'ZONE DEFENSE'],
         sub='A coaching masterclass: responsibilities, rotations, communication and rebounding.', code='E2AL-002')
    item('point', W(0, 'You') + 0.2, t1, heading='In this lesson', items=[
        {'text': 'What every defender does', 'at': r3(W(0, 'what') - 0.1)},
        {'text': 'How the five move together', 'at': r3(W(0, 'how') - 0.1)},
        {'text': 'How a good zone finishes', 'at': r3(W(0, 'how', 1) - 0.1)}])

    # ================================================================================== CH1 UNDERSTANDING THE ZONE
    t0 = cut['ch1']
    item('chapter', t0, Ee(1) + 0.75, n=1, total=8, title='UNDERSTANDING THE 2-3 ZONE')
    cut['c1o'] = r3(S(3) - 0.25)
    t1 = cut['c1o']
    ta, tb, tc = W(2, 'Two'), W(2, 'Two', 1), W(2, 'And')
    add('01-structure', t0, 'rot', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [band(['X1', 'X2'], ta, t1, WHITE, 0.2), band(['X3', 'X4'], tb, t1, WHITE, 0.14),
                           ring('X5', tc, t1, WHITE, 0.95, True), protect(W(2, 'rim') - 0.2, t1)],
        pins([('X1', 'TOP', ta + 0.2, t1, 'gold'), ('X2', 'TOP', ta + 0.35, t1, 'gold'), ('X3', 'LOW', tb + 0.3, t1, 'gold'),
              ('X4', 'LOW', tb + 0.45, t1, 'gold'), ('X5', 'MIDDLE', tc + 0.2, t1, 'gold')]))
    item('caption', ta, tb - 0.15, text='2 AT THE TOP')   # V4 S-READ: 4 words in 1.8 s
    item('caption', tb, tc - 0.15, text='2 LOW DEFENDERS', sub='each side of the lane')   # SYS-7 read time
    item('caption', tc, Ee(2) + 0.1, text='1 IN THE MIDDLE', sub='in front of the rim')
    # objectives (line 3): frozen picture, panel; the paint / rim protection and the coverage shape
    t0 = cut['c1o']
    cut['c1a'] = r3(S(4) - 0.25)
    t1 = cut['c1a']
    add('01-goals', t0, 'rot', RM(t0, t1, [(t0, 0.0)]), [key(t0, CAM_PANEL), key(t1, push(CAM_PANEL, 0.96), 'linear')],
        markers(t0, t1) + [protect(W(3, 'Protect'), t1), links(W(3, 'Limit'), t1),
                           space(0, 9.4, W(3, 'Limit'), W(3, 'Take') - 0.1, 0.8, None, 0, RED),
                           space(5.05, 7.0, W(3, 'Force'), W(3, 'And') - 0.1, 0.75), space(-5.05, 7.0, W(3, 'Force') + 0.1, W(3, 'And') - 0.1, 0.75),
                           links(W(3, 'stay'), t1, hull=True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='The objectives', items=[
        {'text': 'Protect the paint', 'at': r3(W(3, 'Protect') - 0.1)},
        {'text': 'Limit penetration', 'at': r3(W(3, 'Limit') - 0.1)},
        {'text': 'No easy shots inside', 'at': r3(W(3, 'Take') - 0.1)},
        {'text': 'Contested shots outside', 'at': r3(W(3, 'Force') - 0.1)},
        {'text': 'Balanced as a unit', 'at': r3(W(3, 'stay') - 0.1)}])
    # active system (line 4): every pass moves all five, real speed: top -> wing -> corner
    t0 = cut['c1a']
    cut['ch2'] = r3(S(5) - 0.7)
    t1 = cut['ch2']
    m = M['rot']
    g = W(4, 'Every') - 0.9
    add('01-active', t0, 'rot', RM(t0, t1, [(g, m['p_wing'] - 0.5)] + play_at(g + 0.001, m['p_wing'] - 0.5, m['p_corner_c'] + 1.2)[1:]),
        [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), prev(DEF, m['p_wing'] - 0.1, m['p_wing_c'] + 1.2, W(4, 'Every') + 0.6, W(4, 'Every') + 2.6)]
        + passes('rot', m['p_wing'] - 0.1, m['p_corner'] + 0.1, t0, t1))
    item('caption', S(4), W(4, 'Every') - 0.1, text='NOT FIVE PLAYERS IN AREAS', sub='an active system', tone='white')
    item('caption', W(4, 'Every'), t1 + 0.1, text='EVERY PASS MOVES ALL FIVE')

    # ============================================================================ CH2 INDIVIDUAL RESPONSIBILITIES
    t0 = cut['ch2']
    item('chapter', t0, Ee(5) + 0.75, n=2, total=8, title='INDIVIDUAL RESPONSIBILITIES')
    cut['c2t'] = r3(S(6) - 0.3)
    add('02-card', t0, 'rot', RM(t0, cut['c2t'], [(t0, 0.0)]), [key(t0, CAM_MAIN), key(cut['c2t'], CAM_MAIN)], markers(t0, cut['c2t']))
    # top defenders (line 6): ball at the top (frozen), then the wing pass on "When one goes to the ball"
    t0 = cut['c2t']
    cut['c2l'] = r3(S(7) - 0.25)
    t1 = cut['c2l']
    gw = W(6, 'When') - 0.2
    add('02-top', t0, 'rot', RM(t0, t1, [(t0, 0.9)] + play_at(gw, m['p_wing'] - 0.6, m['p_wing_c'] + 1.3, 0.75)),
        [key(t0, push(CAM_MAIN, 0.93)), key(t1, push(CAM_MAIN, 0.93))],
        markers(t0, t1) + [ring('X1', t0, t1, WHITE, 0.95), ring('X2', t0, t1, WHITE, 0.95),
                           cov('X1', 'O3', W(6, 'hands'), gw - 0.1, WHITE), cov('X2', 'O2', W(6, 'hands') + 0.15, gw - 0.1, WHITE),
                           space(0, 6.6, W(6, 'never'), gw - 0.1, 0.9, None, 0, RED), ftext('NO MIDDLE', 0, 6.6, W(6, 'never') + 0.15, gw - 0.1, 0.5),
                           route('X1', m['p_wing'], m['p_wing_c'] + 1.2, W(6, 'drops') - 0.4, t1, WHITE, True)]
        + passes('rot', m['p_wing'] - 0.1, m['p_wing'] + 0.1, gw, t1),
        pins([('X1', 'PRESSURE THE BALL', W(6, 'pressure') - 0.1, W(6, 'hands') - 0.1, 'gold'),
              ('X2', 'HANDS IN THE LANES', W(6, 'hands') - 0.05, W(6, 'never') - 0.1, 'gold'),
              ('X2', 'GOES TO THE BALL', W(6, 'goes') - 0.1, t1, 'gold'), ('X1', 'DROPS', W(6, 'drops') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.1, t1, text='TOP DEFENDERS')
    # low defenders (line 7): wing -> corner (the low defender takes it), then the reversal: they travel the furthest
    t0 = cut['c2l']
    cut['c2m'] = r3(S(8) - 0.25)
    t1 = cut['c2m']
    gc = W(7, 'corner') - 0.6
    gr = W(7, 'On', 1) - 0.1      # V8 (owner 25 Dec): the SECOND 'on' ('On every reversal'); the first one ('on their side')
                                   # cut the shot right after 'corner' and hid the corner pass
    pts = [(t0, m['p_wing_c'] + 1.3)] + play_at(gc, m['p_corner'] - 0.3, m['p_corner_c'] + 0.9, 0.9)
    add('02-low', t0, 'rot', RM(t0, gr, pts), [key(t0, CAM_MAIN), key(gr, CAM_MAIN)],
        markers(t0, gr) + [ring('X3', t0, gr, WHITE, 0.95), ring('X4', t0, gr, WHITE, 0.95),
                           ftext('BASELINE', 3.6, 0.6, W(7, 'stop'), gr - 0.1, 0.45)]
        + passes('rot', m['p_corner'] - 0.1, m['p_corner'] + 0.1, gc, gr),
        pins([('X4', 'WING & CORNER', W(7, 'cover'), W(7, 'stop') - 0.1, 'gold'), ('X4', 'STOP BASELINE DRIVES', W(7, 'stop'), W(7, 'support') - 0.1, 'gold'),
              ('X3', 'SUPPORT THE MIDDLE', W(7, 'support'), gr - 0.1, 'gold')]))
    pr0 = m['p_rev1'] - 0.2
    # V8 (owner 25 Dec): the reversal passes a bit quicker: the whole reversal plays in the window, rate >= 1.0
    rate_rv = min(1.1, max(1.0, (m['p_rev2_c'] + 0.9 - pr0) / max(0.5, t1 - gr - 0.45)))   # engine cap 1.12
    rv1 = min(m['p_rev2_c'] + 0.9, pr0 + rate_rv * max(0.5, t1 - gr - 0.45))
    assert rv1 >= m['p_rev2_c'] + 0.3, ('02-low-rev: the last reversal catch must be seen', rv1)
    pts = [(gr, pr0)] + play_at(gr + 0.1, pr0, rv1, rate_rv)
    SPEEDS['02-low-rev'] = round(rate_rv, 3)
    add('02-low-rev', gr, 'rot', RM(gr, t1, pts), [key(gr, push(CAM_MAIN, 0.92)), key(t1, push(CAM_MAIN, 0.92))],
        markers(gr, t1) + [ring('X3', gr, t1, WHITE, 0.95), ring('X4', gr, t1, WHITE, 0.95),
                           route('X3', m['p_rev2'], m['p_rev2_c'] + 0.9, gr + 0.2, t1, WHITE, True),
                           route('X4', m['p_rev2'], m['p_rev2_c'] + 0.9, gr + 0.2, t1, WHITE, True)]
        + passes('rot', m['p_rev1'] - 0.1, m['p_rev2'] + 0.1, gr, t1),
        pins([('X3', 'TRAVELS FURTHEST', W(7, 'travel') - 0.2, t1, 'gold'),
              ('X4', 'TRAVELS FURTHEST', W(7, 'travel') - 0.05, t1, 'gold')]))
    item('badge', t0 + 0.1, t1, text='LOW DEFENDERS')
    # middle defender (line 8): frozen on the left-wing picture: rim, high post, talks
    t0 = cut['c2m']
    cut['ch3'] = r3(S(9) - 0.7)
    t1 = cut['ch3']
    p_l = m['p_rev2_c'] + 1.2
    add('02-middle', t0, 'rot', RM(t0, t1, [(t0, p_l)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X5', t0, t1, GOLD, 1.0, True), protect(W(8, 'rim') - 0.2, t1),
                           space(0, 5.25, W(8, 'controls'), t1, 0.9), ftext('HIGH POST', 0, 5.25, W(8, 'controls') + 0.15, t1, 0.5),
                           links(W(8, 'calls'), t1, hull=True)],
        pins([('X5', 'THE ANCHOR', W(8, 'anchor') - 0.3, W(8, 'calls') - 0.1, 'gold'), ('X5', 'CALLS EVERY ROTATION', W(8, 'calls'), t1, 'gold')]))
    item('badge', t0 + 0.1, t1, text='MIDDLE DEFENDER')
    item('caption', W(8, 'because'), t1 + 0.1, text='THE MIDDLE SEES IT ALL', sub='and talks')   # V4 S-READ

    # ===================================================================================== CH3 DEFENSIVE ROTATIONS
    t0 = cut['ch3']
    item('chapter', t0, Ee(9) + 0.75, n=3, total=8, title='DEFENSIVE ROTATIONS', sub='one system, the same rules for all five')
    cut['c3top'] = r3(S(11) - 0.25)
    add('03-rules', t0, 'rot', RM(t0, cut['c3top'], [(t0, m['p_rev1'] - 0.3)]), [key(t0, CAM_PANEL), key(cut['c3top'], CAM_PANEL)],
        markers(t0, cut['c3top']) + [links(t0, cut['c3top'])])
    item('caption', S(10), cut['c3top'] + 0.1, text='RULES VARY BETWEEN COACHES', sub='all five must follow the same ones', tone='white')
    SIT = [(11, 'Ball at the top'), (12, 'Ball on the wing'), (13, 'Ball in the corner'), (14, 'Ball reversed'), (15, 'Skip pass')]
    item('point', S(10) + 0.4, S(16) - 0.3, heading='Five situations', items=[{'text': s, 'at': r3(S(k) - 0.1)} for k, s in SIT])

    def situation(sid, k, p_pass, p_catch, settle, rate, t1, ov, pn, g_pass=None, p_from=None):
        t0_ = cut[sid]
        g = (g_pass if g_pass is not None else S(k) + 0.35)
        p0 = p_pass - 0.35 if p_from is None else p_from
        pts = [(t0_, p0)] + play_at(g, p0, p_catch + settle, rate)
        add('03-' + sid, t0_, 'rot', RM(t0_, t1, pts), [key(t0_, CAM_PANEL), key(t1, CAM_PANEL)],
            markers(t0_, t1) + [links(t0_, t1)] + ov + passes('rot', p0 - 0.05, p_catch, g - 0.2, t1), pn)
        item('badge', t0_ + 0.05, t1, text='SLOW MOTION · ROTATION')

    cut['c3wing'] = r3(S(12) - 0.25)
    # ball at the top: the reversal pass back to the top, the two top defenders show
    situation('c3top', 11, m['p_rev1'], m['p_rev1_c'], 1.0, 0.6, cut['c3wing'],
              [prev(DEF, m['p_rev1'] - 0.05, m['p_rev1_c'] + 1.0, S(11) + 1.0, W(11, 'back') - 0.2), protect(W(11, 'back'), cut['c3wing'])],
              pins([('X1', 'SHOWS', W(11, 'show') - 0.1, cut['c3wing'], 'gold'), ('X2', 'SHOWS', W(11, 'show'), cut['c3wing'], 'gold')]))
    cut['c3corner'] = r3(S(13) - 0.25)
    t1 = cut['c3corner']
    situation('c3wing', 12, m['p_wing'], m['p_wing_c'], 1.3, 0.55, t1,
              [prev(DEF, m['p_wing'] - 0.05, m['p_wing_c'] + 1.3, S(12) + 1.4, t1)],
              pins([('X2', 'CLOSES OUT', W(12, 'nearest') - 0.1, W(12, 'other') - 0.1, 'gold'), ('X1', 'DROPS TO THE FT LINE', W(12, 'other'), W(12, 'middle') - 0.1, 'gold'),
                    ('X5', 'BALL-SIDE BLOCK', W(12, 'middle'), W(12, 'weakside') - 0.1, 'gold'), ('X3', 'PROTECTS THE RIM', W(12, 'weakside'), t1, 'gold')]),
              p_from=0.9)
    cut['c3rev'] = r3(S(14) - 0.25)
    t1 = cut['c3rev']
    situation('c3corner', 13, m['p_corner'], m['p_corner_c'], 1.2, 0.55, t1,
              [prev(DEF, m['p_corner'] - 0.05, m['p_corner_c'] + 1.2, S(13) + 1.4, t1)],
              pins([('X4', 'TAKES THE CORNER', W(13, 'low') - 0.1, W(13, 'middle') - 0.1, 'gold'), ('X5', 'FRONTS THE POST', W(13, 'middle'), W(13, 'top') - 0.1, 'gold'),
                    ('X2', 'SINKS TO THE ELBOW', W(13, 'top'), W(13, 'weak') - 0.1, 'gold'), ('X3', 'COVERS THE RIM', W(13, 'weak'), t1, 'gold')]))
    cut['c3skip'] = r3(S(15) - 0.25)
    t1 = cut['c3skip']
    # reversal: wing -> top -> other wing, everybody moves while the ball is in the air
    situation('c3rev', 14, m['p_rev1'], m['p_rev2_c'], 1.0, 0.6, t1,
              [prev(DEF, m['p_rev1'] - 0.05, m['p_rev2_c'] + 1.0, W(14, 'swap') - 0.3, t1),
               route('X3', m['p_rev2'], m['p_rev2_c'] + 1.0, W(14, 'swap') - 0.5, t1, WHITE, True),
               route('X4', m['p_rev2'], m['p_rev2_c'] + 1.0, W(14, 'swap') - 0.5, t1, WHITE, True)],
              pins([('X1', 'CLOSES OUT', W(14, 'other') - 0.1, W(14, 'low') - 0.1, 'gold'), ('X3', 'NOW LOW WING', W(14, 'swap') - 0.2, t1, 'gold'),
                    ('X4', 'NOW AT THE RIM', W(14, 'swap'), t1, 'gold')]),
              g_pass=W(14, 'Everybody') - 0.5, p_from=m['p_back_c'] + 1.0)
    cut['c3sum'] = r3(S(16) - 0.25)
    t1 = cut['c3sum']
    situation('c3skip', 15, m['p_skip'], m['p_skip_c'], 1.2, 0.6, t1,
              [prev(DEF, m['p_skip'] - 0.05, m['p_skip_c'] + 1.2, W(15, 'everybody') - 0.2, t1)],
              pins([('X4', 'CLOSES OUT SHORT', W(15, 'weakside') - 0.1, W(15, 'everybody') - 0.1, 'gold'),
                    ('X5', 'SLIDES', W(15, 'everybody'), t1, 'gold'), ('X3', 'TO THE RIM', W(15, 'slides'), t1, 'gold'),
                    ('X1', 'HIGH POST', W(15, 'spot'), t1, 'gold')]), p_from=m['p_rev2_c'] + 1.0)
    t0 = cut['c3sum']
    cut['ch4'] = r3(S(17) - 0.7)
    t1 = cut['ch4']
    pe = m['p_skip_c'] + 1.2
    add('03-sum', t0, 'rot', RM(t0, t1, [(t0, pe)]), [key(t0, CAM_MAIN), key(t1, push(CAM_MAIN, 0.95), 'linear')],
        markers(t0, t1) + [ring('X4', W(16, 'Pressure'), t1, GOLD, 1.0, True), cov('X5', 'X4', W(16, 'Help'), t1, WHITE),
                           ring('X5', W(16, 'Help'), t1, WHITE, 0.95), protect(W(16, 'rim') - 0.3, t1), ring('X3', W(16, 'rim') - 0.3, t1, WHITE, 0.95)])
    item('summary', W(16, 'Pressure') - 0.2, t1 + 0.2, heading='EVERY ROTATION', items=[
        {'text': 'PRESSURE ON THE BALL', 'at': r3(W(16, 'Pressure') - 0.1)}, {'text': 'HELP BEHIND IT', 'at': r3(W(16, 'Help') - 0.1)},
        {'text': 'SOMEONE AT THE RIM · ALWAYS', 'at': r3(W(16, 'Someone') - 0.1)}]) if False else None
    item('caption', W(16, 'Pressure') - 0.1, W(16, 'Help') - 0.1, text='BALL PRESSURE')   # V4 S-READ
    item('caption', W(16, 'Help'), W(16, 'Someone') - 0.1, text='HELP BEHIND')   # SYS-7 read time (next caption anchored to 'Someone')
    item('caption', W(16, 'Someone'), t1 + 0.2, text='SOMEONE AT THE RIM · ALWAYS')

    # ================================================================================ CH4 HIGH POST & SHORT CORNER
    t0 = cut['ch4']
    item('chapter', t0, Ee(17) + 0.75, n=4, total=8, title='THE HIGH POST & THE SHORT CORNER')
    mh = M['hp']
    cut['c4sc'] = r3(S(19) - 0.25)
    t1 = cut['c4sc']
    gf = W(18, 'When') - (mh['p_hp_c'] - mh['flash']) - 0.2           # the flash + catch land on "When it catches"
    pts = [(t0, 0.0)] + play_at(gf, mh['flash'] - 0.2, mh['p_hp_c'] + 0.05, 1.0)
    pts += play_at(pts[-1][0] + 0.001, mh['p_hp_c'] + 0.05, mh['p_hp_c'] + 1.0, 0.45)
    add('04-hp', t0, 'hp', RM(t0, t1, pts), [key(t0, CAM_CLOSE), key(t1, push(CAM_CLOSE, 0.95))],
        markers(t0, t1) + [band(['X1', 'X2'], W(18, 'between'), W(18, 'When') - 0.1, WHITE, 0.18), band(['X3', 'X5', 'X4'], W(18, 'between') + 0.2, W(18, 'When') - 0.1, WHITE, 0.18),
                           space(0.6, 5.7, W(18, 'high') - 0.2, W(18, 'When'), 0.9), ftext('HIGH POST', 0.6, 5.7, W(18, 'high'), W(18, 'When') - 0.1, 0.5),   # V4: the catch is at the FT line
                           route('X5', mh['stepup'], mh['p_hp_c'] + 0.9, W(18, 'middle') - 0.2, t1, WHITE, True),
                           route('X3', mh['stepup'], mh['p_hp_c'] + 0.9, W(18, 'pinch') - 0.4, t1, WHITE, True), route('X4', mh['stepup'], mh['p_hp_c'] + 0.9, W(18, 'pinch') - 0.4, t1, WHITE, True)]
        + passes('hp', mh['p_hp'] - 0.05, mh['p_hp'] + 0.05, t0, t1),
        pins([('X5', 'STEPS UP', W(18, 'middle'), t1, 'gold'), ('X3', 'PINCH', W(18, 'pinch') - 0.1, t1, 'gold'), ('X4', 'PINCH', W(18, 'pinch'), t1, 'gold')]))
    # short corner (line 19)
    t0 = cut['c4sc']
    ms = M['sc']
    cut['c4hs'] = r3(S(20) - 0.25)
    t1 = cut['c4hs']
    pts = [(t0, 0.3)] + play_at(W(19, 'ballside') - 0.6, ms['p_sc'] - 0.3, ms['p_sc_c'] + 1.2, 0.55)
    add('04-sc', t0, 'sc', RM(t0, t1, pts), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [links(t0, t1), space(4.25, 0.95, t0 + 0.2, W(19, 'ballside') - 0.3, 0.85), ftext('SHORT CORNER', 4.3, 2.0, t0 + 0.3, W(19, 'ballside') - 0.3, 0.45),
                           prev(DEF, ms['p_sc'] - 0.05, ms['p_sc_c'] + 1.2, W(19, 'middle'), t1)] + passes('sc', 0, 99, t0, t1),
        pins([('X4', 'PLAYS THE BALL', W(19, 'ballside'), W(19, 'middle') - 0.1, 'gold'), ('X5', 'TAKES THE POST', W(19, 'middle'), W(19, 'weak') - 0.1, 'gold'), ('X3', 'TO THE RIM', W(19, 'weak'), t1, 'gold')]))
    # high post -> short corner (line 20)
    t0 = cut['c4hs']
    cut['c4ov'] = r3(S(21) - 0.25)
    t1 = cut['c4ov']
    pts = [(t0, mh['p_hp_c'] + 0.9)] + play_at(W(20, 'The') - 0.4, mh['p_sc'] - 0.3, mh['p_sc_c'] + 1.2, 0.55)
    add('04-hpsc', t0, 'hp', RM(t0, t1, pts), [key(t0, CAM_CLOSE), key(t1, CAM_CLOSE)],
        markers(t0, t1) + [links(t0, t1), space(4.4, 1.05, t0 + 0.2, W(20, 'The') - 0.2, 0.85, None, 0, RED),
                           route('X4', mh['p_sc'], mh['p_sc_c'] + 1.0, W(20, 'meets') - 0.3, t1, WHITE, True),
                           route('X5', mh['p_sc'], mh['p_sc_c'] + 1.2, W(20, 'recovers') - 0.3, t1, WHITE, True)]
        + passes('hp', mh['p_sc'] - 0.05, mh['p_sc'] + 0.05, t0, t1),
        pins([('O5', 'DANGER', t0 + 0.4, W(20, 'The') - 0.2, 'red'), ('X4', 'MEETS THE CATCH', W(20, 'meets') - 0.2, W(20, 'recovers') - 0.2, 'gold'),
              ('X5', 'RECOVERS TO THE RIM', W(20, 'recovers') - 0.1, t1, 'gold')]))
    # V4 S-READ: held to the end of the shot (was 1.6 s for 9 words); S-CONTRAST: the red sub line in a lighter red (>= 4.5:1 on navy)
    item('caption', S(20), t1 + 0.1, text='HIGH POST → SHORT CORNER', sub='the most dangerous pass', tone='red')
    # overload (line 21)
    t0 = cut['c4ov']
    mo = M['overload']
    cut['c4pr'] = r3(S(22) - 0.25)
    t1 = cut['c4pr']
    gS = W(21, 'stretches') - 0.4
    pts = [(t0, 0.2)] + play_at(t0 + 0.1, 0.2, mo['stretch'] + 0.2, 1.0)
    pts = [(t0, max(0.2, mo['stretch'] + 0.2 - (gS - t0)))] + play_at(t0 + 0.05, max(0.2, mo['stretch'] + 0.2 - (gS - t0)), mo['stretch'] + 0.2, 1.0)
    pts += play_at(pts[-1][0] + 0.001, mo['stretch'] + 0.2, mo['p_corner_c'] + 1.2, 0.75)
    add('04-overload', t0, 'overload', RM(t0, t1, pts), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, t1), band(['O2', 'O3', 'O5'], W(21, 'three'), W(21, 'stretches'), GOLD, 0.16),
                           route('O3', mo['cut'], mo['p_wing'], t0, W(21, 'three') + 1.5),
                           protect(W(21, 'rim') - 0.2, t1), space(-4.6, 6.0, W(21, 'weak') - 0.1, t1, 1.4, 2.0, 0.6, WHITE)]
        + passes('overload', 0, 99, t0, t1),
        pins([('X3', 'SLIDES OVER', W(21, 'weak'), t1, 'gold'), ('X1', 'MIDDLE', W(21, 'slides') + 0.2, t1, 'gold')]))
    item('caption', S(21), W(21, 'The', 1) - 0.1, text='OVERLOAD · 3 ON ONE SIDE')
    item('caption', W(21, 'The', 1), t1 + 0.1, text='THE ZONE STRETCHES', sub='the rim is never empty')
    # the price (line 22): frozen on the high post step-up
    t0 = cut['c4pr']
    cut['ch5'] = r3(S(23) - 0.7)
    t1 = cut['ch5']
    add('04-price', t0, 'hp', RM(t0, t1, [(t0, mh['p_hp_c'] + 0.9)]), [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
        markers(t0, t1) + [links(t0, t1), ring('X5', W(22, 'Stepping') - 0.1, t1, WHITE, 0.95),
                           space(1.5, 3.2, W(22, 'Stepping'), W(22, 'Pinching') - 0.1, 0.9, None, 0, RED),
                           space(4.45, 1.05, W(22, 'Pinching'), t1, 0.85, None, 0, RED), space(-6.6, 1.3, W(22, 'Pinching') + 0.15, t1, 0.85, None, 0, RED)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Every answer has a price', items=[
        {'text': 'Step up → space behind', 'at': r3(W(22, 'Stepping') - 0.1)},
        {'text': 'Pinch → corners open', 'at': r3(W(22, 'Pinching') - 0.1)},
        {'text': 'Decide early · talk', 'at': r3(W(22, 'Decide') - 0.1), 'tone': 'white'}])

    # ============================================================================ CH5 COMMUNICATION & DISCIPLINE
    t0 = cut['ch5']
    item('chapter', t0, Ee(23) + 0.75, n=5, total=8, title='COMMUNICATION & DISCIPLINE')
    mb, mg = M['c5-bad'], M['c5-good']
    cut['c5b'] = r3(S(24) - 0.3)
    add('05-card', t0, 'c5-bad', RM(t0, cut['c5b'], [(t0, 0.0)]), [key(t0, CAM_MAIN), key(cut['c5b'], CAM_MAIN)], markers(t0, cut['c5b']))
    t0 = cut['c5b']
    cut['c5g'] = r3(S(25) - 0.25)
    t1 = cut['c5g']
    pts = [(t0, 0.0)] + play_at(W(24, 'Everybody') - 2.2, 0.0, mb['end'], 0.95)
    add('05-bad', t0, 'c5-bad', RM(t0, t1, pts), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [route('O5', mb['cut'], mb['p_cut_c'], W(24, 'Nobody') - 0.3, t1, GOLD),
                           route('X1', mb['p_rev2'], mb['p_rev2_c'] + 1.2, W(24, 'closeout') - 0.3, t1, RED, True),
                           ring('X5', W(24, 'watches') - 0.2, t1, RED, 0.9), ring('X3', W(24, 'watches'), t1, RED, 0.9)]
        + passes('c5-bad', 0, 99, t0, t1),
        pins([('X5', 'WATCHING THE BALL', W(24, 'watches') - 0.1, W(24, 'Nobody') - 0.1, 'red'), ('O5', 'NOBODY CALLS THE CUTTER', W(24, 'Nobody'), W(24, 'closeout') - 0.1, 'red'),
              ('X1', 'FLIES PAST', W(24, 'closeout'), t1, 'red')]))
    item('badge', S(24), t1, text='UNDISCIPLINED ZONE', tone='red')
    t0 = cut['c5g']
    cut['c5l'] = r3(S(26) - 0.25)
    t1 = cut['c5l']
    pts = [(t0, 0.0)] + play_at(t0 + 0.3, 0.0, min(mg['end'], (t1 - t0 - 0.3) * 0.78), 0.78)
    add('05-good', t0, 'c5-good', RM(t0, t1, pts), [key(t0, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [route('O5', mg['cut'], mg['bump'] + 0.4, W(25, 'cutter') - 0.3, t1, GOLD),
                           route('X5', mg['p_rev2'] - 0.1, mg['bump'] + 0.3, W(25, 'cutter'), t1, WHITE, True),
                           route('X1', mg['p_rev2'], mg['p_rev2_c'] + 1.0, W(25, 'screen') - 0.2, t1, WHITE, True), links(W(25, 'gaps') - 0.2, t1, hull=True)]
        + passes('c5-good', 0, 99, t0, t1),
        pins([('X5', '"CUTTER!" · BUMP', W(25, 'cutter') - 0.1, W(25, 'screen') - 0.1, 'gold'), ('X1', '"SCREEN!" · OVER THE TOP', W(25, 'screen') - 0.1, W(25, 'closeout') - 0.1, 'gold'),
              ('X1', 'UNDER CONTROL', W(25, 'closeout'), t1, 'gold')]))
    item('badge', S(25), t1, text='SAME ACTION · DISCIPLINED')
    t0 = cut['c5l']
    cut['ch6'] = r3(S(27) - 0.7)
    t1 = cut['ch6']
    add('05-list', t0, 'c5-good', RM(t0, t1, [(t0, mg['p_rev2_c'] + 0.9)]), [key(t0, CAM_PANEL), key(t1, CAM_PANEL)],
        markers(t0, t1) + [links(t0, t1, hull=True)])
    item('point', t0 + 0.1, t1 + 0.3, heading='Defensive discipline', items=[
        {'text': 'See the ball and your area', 'at': r3(W(26, 'See') - 0.1)}, {'text': 'Close out under control', 'at': r3(W(26, 'Close') - 0.1)},
        {'text': 'Shooter → tight, high hand', 'at': r3(W(26, 'tight') - 0.1), 'tone': 'white'}, {'text': 'Driver → a step back', 'at': r3(W(26, 'step') - 0.1), 'tone': 'white'},
        {'text': 'Both → balanced', 'at': r3(W(26, 'balanced') - 0.1), 'tone': 'white'},
        {'text': 'Protect the gaps', 'at': r3(W(26, 'Protect') - 0.1)}, {'text': 'No collapse without a reason', 'at': r3(W(26, 'Never') - 0.1)},
        {'text': 'Recover fast', 'at': r3(W(26, 'Recover') - 0.1)}])

    # ================================================================================= CH6 DEFENSIVE REBOUNDING
    t0 = cut['ch6']
    item('chapter', t0, Ee(27) + 0.75, n=6, total=8, title='DEFENSIVE REBOUNDING')
    mr = M['reb']
    cut['c6a'] = r3(S(28) - 0.25)
    add('06-card', t0, 'reb', RM(t0, cut['c6a'], [(t0, 0.0)]), [key(t0, CAM_CLOSE), key(cut['c6a'], CAM_CLOSE)], markers(t0, cut['c6a']))
    t0 = cut['c6a']
    cut['c6c'] = r3(S(30) - 0.25)
    t1 = cut['c6c']
    gs = W(28, 'shot')
    pts = [(t0, 0.0)] + play_at(gs - 0.5, mr['shot'] - 0.5, mr['shot'] + 0.05, 1.0)
    pts += play_at(pts[-1][0] + 0.001, mr['shot'] + 0.05, mr['rim'] + 0.15, 0.28)       # slow: find a body, box out
    gb = pts[-1][0]
    pts += [(max(gb + 0.3, W(29, 'Read') - 0.2), mr['rim'] + 0.1501)]                  # freeze on the seal
    pts += play_at(pts[-1][0] + 0.001, mr['rim'] + 0.1502, mr['reb'] + 0.5, 0.4)         # the rebound, slow
    # V4 (audit E2AL-002-V-BALLFRAME): no push-in, 10 % wider, target 1.0 m higher, so the whole shot arc stays in frame to the rim
    CAM_CLOSE_HI = {**CAM_CLOSE, 'dist': r3(CAM_CLOSE['dist'] * 1.1), 'target': [CAM_CLOSE['target'][0], CAM_CLOSE['target'][1], r3(CAM_CLOSE['target'][2] + 1.0)]}
    add('06-box', t0, 'reb', RM(t0, t1, pts), [key(t0, CAM_CLOSE_HI), key(t1, CAM_CLOSE_HI)],
        markers(t0, t1) + [cov('X3', 'O3', W(28, 'find'), W(29, 'Read') - 0.2, GOLD), cov('X5', 'O4', W(28, 'find') + 0.15, W(29, 'Read') - 0.2, GOLD),
                           cov('X4', 'O5', W(28, 'find') + 0.3, W(29, 'Read') - 0.2, GOLD),
                           space(-1.6, 2.3, W(29, 'Read'), W(29, 'top') - 0.1, 1.3, 1.9, 0.3, WHITE), ftext('WEAK SIDE', -2.6, 3.9, W(29, 'Read') + 0.1, W(29, 'top') - 0.1, 0.45),
                           ring('X1', W(29, 'top'), t1, WHITE, 0.95), ring('X2', W(29, 'top') + 0.1, t1, WHITE, 0.95), ring('X3', W(29, 'top') + 0.8, t1, GOLD, 1.0, True)],
        pins([('X3', 'FIND A BODY', W(28, 'find'), W(29, 'box') - 0.1, 'gold'), ('X3', 'BOX OUT', W(29, 'box') - 0.1, W(29, 'top') - 0.1, 'gold'),
              ('X5', 'BOX OUT', W(29, 'box'), W(29, 'top') - 0.1, 'gold'), ('X4', 'BOX OUT', W(29, 'box') + 0.15, W(29, 'top') - 0.1, 'gold'),
              ('X1', 'LONG REBOUND', W(29, 'top'), t1, 'gold')]))
    item('badge', gs, t1, text='SLOW MOTION')
    item('caption', S(28), W(28, 'So') - 0.1, text='NOBODY STARTS ON ONE PLAYER', tone='white')
    item('caption', W(28, 'So'), W(29, 'Read') - 0.1, text='SHOT GOES UP → FIND A BODY → BOX OUT')
    item('caption', W(29, 'Read'), W(29, 'top') - 0.1, text='READ THE SHOT', sub='long misses come off the weak side')   # V4 S-PANEL: shorter sub line
    item('caption', W(29, 'top'), t1 + 0.1, text='TOP DEFENDERS: LONG REBOUNDS')
    t0 = cut['c6c']
    cut['ch7'] = r3(S(31) - 0.7)
    t1 = cut['ch7']
    pts = [(t0, mr['reb'] + 0.5)] + play_at(t0 + 0.4, mr['reb'] + 0.5, min(mr['end'], mr['reb'] + 0.5 + (t1 - t0 - 0.4)), 1.0)
    # V4 (audit E2AL-002-V-OUTLET-OFFSCREEN): the outlet receiver, the ball and X1 ran out of the bottom of the fixed
    # camera. The crashers already sprint back at the cut (rebound + 0.3 s), so the camera widens toward half court from
    # the cut (inOut 1.0 s, done before the outlet leaves the rebounder's hands) and holds
    g_out = r3(min(W(30, 'outlet') - 0.3, t0 + 0.05))
    add('06-outlet', t0, 'reb', RM(t0, t1, pts), [key(t0, CAM_MAIN), key(g_out, CAM_MAIN), key(g_out + 0.8, CAM_OUTLET), key(t1, CAM_OUTLET)],
        markers(t0, t1) + passes('reb', mr['reb'], 99, t0, t1) + [route('X1', mr['reb'], mr['p_outlet_c'] + 2.0, W(30, 'outlet') - 0.3, t1, WHITE, True)],
        pins([('X3', 'SECURE IT', W(30, 'Secure') - 0.2, W(30, 'outlet') - 0.1, 'gold'), ('X1', 'OUTLET · RUN', W(30, 'outlet') - 0.1, t1, 'gold')]))
    item('caption', S(30), W(30, 'Secure') - 0.1, text='NOT OVER UNTIL WE HAVE THE BALL')
    item('caption', W(30, 'Secure'), t1 + 0.1, text='SECURE · OUTLET · RUN')

    # ========================================================================================= CH7 COMMON MISTAKES
    t0 = cut['ch7']
    item('chapter', t0, Ee(31) + 0.75, n=7, total=8, title='COMMON MISTAKES', sub='wrong, then right')
    cut['m1'] = r3(S(32) - 0.25)
    add('07-card', t0, 'm-static', RM(t0, cut['m1'], [(t0, 0.0)]), [key(t0, CAM_MAIN), key(cut['m1'], CAM_MAIN)], markers(t0, cut['m1']))
    # (line, word index that ends the WRONG sentence, bad play, bad start, good play, good start, cam, labels)
    MIS = [
        (32, 'moves', 'm-static', 0.2, 'rot', m['p_wing'] - 0.5, CAM_MAIN, 'STANDING STILL', 'MOVE ON THE PASS',
         lambda a, b: [ring('X1', a + 0.6, b, RED, 0.9), ring('X4', a + 0.6, b, RED, 0.9)],
         lambda a, b: [prev(DEF, m['p_wing'] - 0.05, m['p_wing_c'] + 1.2, a + 1.6, b)]),
        (33, 'accident', 'm-double', 0.3, 'rot', m['p_wing'] - 0.3, CAM_MAIN, 'TWO ON THE SAME PLAYER · BY ACCIDENT', 'NO TRAP CALLED → ONE BALL · ONE AREA',
         lambda a, b: [ring('X2', a + 1.2, b, RED, 0.9), ring('X4', a + 1.2, b, RED, 0.9), space(6.85, 1.25, a + 1.4, b, 0.9, None, 0, RED)],
         lambda a, b: [ring('X2', a + 0.9, b, WHITE, 0.95), ring('X4', a + 0.9, b, WHITE, 0.95)]),
        (34, 'post', 'c6-c-highpost', 0.3, 'm-hp-good', 0.3, CAM_MAIN, 'AN EMPTY HIGH POST', 'BALL ON THE WING: WEAK-SIDE TOP DROPS IN',
         lambda a, b: [space(0.3, 5.2, a + 0.4, b, 0.9, None, 0, RED)],
         lambda a, b: [ring('X1', a + 0.6, b, WHITE, 0.95)]),
        (35, 'cutter', 'c5-bad', M['c5-bad']['p_rev2_c'] - 0.4, 'c5-good', M['c5-good']['p_rev2'] - 0.6, CAM_MAIN, 'LOSING THE BASELINE CUTTER', 'CALL IT · BUMP IT',
         lambda a, b: [route('O5', M['c5-bad']['cut'], M['c5-bad']['p_cut_c'], a, b, RED)],
         lambda a, b: [ring('X5', a + 0.3, b, WHITE, 0.95)]),
        (36, 'shooter', 'c6-b-drive', 0.2, 'c5-good', M['c5-good']['p_rev2'] - 0.2, CAM_MAIN, 'FLYING AT A SHOOTER', 'UNDER CONTROL · A HIGH HAND',
         lambda a, b: [ring('X2', a + 0.7, b, RED, 0.9)],
         lambda a, b: [ring('X1', a + 0.5, b, WHITE, 0.95)]),
        (37, 'side', 'c6-f-skip', 0.9, 'rot', m['p_skip'] - 0.4, CAM_MAIN, 'A SLOW WEAK SIDE', 'ROTATE WHILE THE BALL IS IN THE AIR',
         lambda a, b: [ring('X3', a + 1.2, b, RED, 0.9)],
         lambda a, b: [route('X4', m['p_skip'], m['p_skip_c'] + 0.6, a + 0.3, b, WHITE, True)]),
        (38, 'boxout', 'm-nobox', 0.5, 'reb', M['reb']['shot'] - 0.3, CAM_CLOSE, 'NO BOX-OUT', 'FIND A BODY FIRST',
         lambda a, b: [ring('O3', a + 0.9, b, RED, 0.9)],
         lambda a, b: [cov('X3', 'O3', a + 0.7, b, GOLD), cov('X5', 'O4', a + 0.8, b, GOLD)]),
    ]
    for i, (k, wbad, pb, sb, pg, sg, cm, lb, lg, ovb, ovg) in enumerate(MIS):
        a = cut[f'm{i + 1}']
        # V8 (owner 25 Dec): the WRONG clip plays to its end (last ball action + 1.2 s) before the right version starts;
        # _voice.py WORD_PAUSES give the silence for it (owner: a second of silence is fine)
        fin_b = bad_finish(pb)
        split = r3(max(WE(k, wbad) + 0.9, a + 0.15 + (fin_b - sb) / 0.85 + 0.4))
        b = r3(S(k + 1) - 0.25) if k < 38 else r3(S(39) - 0.7)
        cut[f'm{i + 2}' if k < 38 else 'ch8'] = b
        rate_b = 0.85
        ptsb = [(a, sb)] + play_at(a + 0.15, sb, min(fin_b, sb + (split - a - 0.15) * rate_b), rate_b)
        add(f'07-m{i + 1}-bad', a, pb, RM(a, split, ptsb), [key(a, cm), key(split, cm)], markers(a, split) + passes(pb, 0, 99, a, split) + ovb(a, split))
        rg = 0.82 if k == 38 else 0.9     # 9 Dec: the box-out clip ends on the secured rebound, before the outlet is in the air
        ptsg = [(split, sg)] + play_at(split + 0.1, sg, min(PL[pg]['duration'], sg + (b - split - 0.1) * rg), rg)
        cg = cm if k != 38 else cam((-4.6, 6.4, 0.2, 12.0), pitch=36, safe=(0.04, 0.04, 0.13, 0.2))   # V4 (V-BALLFRAME): O1 (back to half court) stays in frame
        add(f'07-m{i + 1}-good', split, pg, RM(split, b, ptsg), [key(split, cg), key(b, cg)], markers(split, b) + passes(pg, sg - 0.05, 99, split, b) + ovg(split, b))
        # 9 Dec owner review: a 2-3 word verdict stamp opens every wrong and every right clip (reusable 'verdict' item);
        # the description caption (bottom) comes in as the stamp lands
        item('verdict', a + 0.02, split, kind='mistake', label=f'MISTAKE #{i + 1}', hold=1.4)
        item('caption', a + 0.4, split, text=lb, tone='red')
        item('verdict', split + 0.02, b, kind='correct', label='THE RIGHT WAY', hold=1.4)
        item('caption', split + 0.4, b, text=lg)

    # ================================================================================== CH8 COMPLETE POSSESSION
    t0 = cut['ch8']
    mf = M['full']
    item('chapter', t0, Ee(39) + 0.6, n=8, total=8, title='A COMPLETE POSSESSION', sub='at game speed')
    cut['replay'] = r3(S(40) - 0.15)
    g_go = Ee(39) - 2.35   # 9 Dec: the live possession now ends on the secured rebound
    p_go = max(0.0, mf['end'] - (cut['replay'] - g_go) - 0.6)
    p_go = 0.0
    add('08-live', t0, 'full', RM(t0, cut['replay'], [(t0, 0.0)] + play_at(g_go, 0.0, min(mf['end'], cut['replay'] - g_go), 1.0)),
        [key(t0, CAM_MAIN), key(cut['replay'], CAM_MAIN)], markers(t0, cut['replay']))
    item('badge', Ee(39) + 0.7, cut['replay'], text='GAME SPEED')
    t0 = cut['replay']
    cut['summary'] = r3(S(46) - 0.45)
    t1 = cut['summary']
    g41, g42, g43, g44, g45 = S(41), S(42), S(43), S(44), S(45)
    pts = [(t0, mf['p_rev1'] - 0.4)]
    pts += play_at(g41 - 0.1, mf['p_rev1'] - 0.4, mf['p_rev2_c'] + 0.9, 0.62)
    pts += play_at(g42 - 0.2, mf['p_hp'] - 0.45, mf['p_hp_c'] + 0.85, 0.5)
    pts += play_at(g43 - 0.2, mf['p_sc'] - 0.3, mf['p_sc_c'] + 0.95, 0.52)
    pts += play_at(g44 - 0.1, mf['p_kick'] - 0.1, mf['shot'] + 0.5, 0.78)
    pts += play_at(g45 - 0.25, mf['shot'] + 0.5, mf['reb'] + 0.6, 0.48)
    # sanity: each sentence's slow segment must not run into the next one
    add('08-replay', t0, 'full', RM(t0, t1, pts),
        [key(t0, CAM_MAIN), key(g42 - 0.3, CAM_MAIN), key(g42 + 0.4, CAM_CLOSE_L), key(g44 - 0.3, CAM_CLOSE_L), key(g44 + 0.5, CAM_MAIN), key(t1, CAM_MAIN)],
        markers(t0, t1) + [links(t0, g45 - 0.3)] + passes('full', mf['p_rev1'] - 0.5, mf['shot'], t0, t1)
        + [route('O5', mf['baseline'], mf['p_rev2'] + 0.6, g41 + 0.2, g42 - 0.3),
           route('X3', mf['p_rev2'], mf['p_rev2_c'] + 0.9, W(41, 'swap') - 0.4, g42 - 0.3, WHITE, True),
           route('X4', mf['p_rev2'], mf['p_rev2_c'] + 0.9, W(41, 'swap') - 0.4, g42 - 0.3, WHITE, True),
           route('X5', mf['stepup'], mf['p_hp_c'] + 0.8, W(42, 'middle') - 0.2, g43 - 0.3, WHITE, True),
           route('X3', mf['p_sc'], mf['p_sc_c'] + 0.9, W(43, 'low') - 0.2, g44 - 0.3, WHITE, True),
           route('X4', mf['p_skip'], mf['p_skip_c'] + 0.5, W(44, 'weak') - 0.2, W(44, 'drive') - 0.1, WHITE, True),
           ring('X4', W(44, 'drive') - 0.1, g45 - 0.3, WHITE, 0.95), ring('X5', W(44, 'drive'), g45 - 0.3, WHITE, 0.95),
           cov('X3', 'O5', g45, t1, GOLD), cov('X5', 'O4', g45 + 0.1, t1, GOLD), ring('X3', W(45, 'Rebound') - 0.1, t1, GOLD, 1.0, True)],
        # V4 (audit V-LABEL-COVER, SYS-3.3): STEPS UP / RECOVERS covered the rim support and the high-post ball handler:
        # STEPS UP lifted 0.75 m (z 3.0 instead of 2.25), RECOVERS under his feet (off the rim support); never two X5 labels together
        [{**pin('X5', 'STEPS UP', W(42, 'middle') - 0.1, g43 - 0.35, 'gold'), 'z': 3.0},
         {**pin('X5', 'RECOVERS', W(43, 'recovers') - 0.1, g44 - 0.35, 'gold'), 'z': 0.0, 'dy': 70}] +
        pins([('X3', 'LOW WING', W(41, 'swap') - 0.2, g42 - 0.3, 'gold'), ('X4', 'TO THE RIM', W(41, 'swap'), g42 - 0.3, 'gold'),
              ('X3', 'PINCH', W(42, 'pinch') - 0.2, g43 - 0.3, 'gold'),
              ('X3', 'MEETS IT', W(43, 'meets') - 0.2, g44 - 0.3, 'gold'),
              ('X4', 'CLOSES OUT SHORT', W(44, 'weak') - 0.1, W(44, 'drive') - 0.1, 'gold'), ('X5', 'THE WALL', W(44, 'wall') - 0.3, W(44, 'contested') - 0.1, 'gold'),
              ('X4', 'CONTEST', W(44, 'contested') - 0.2, g45 - 0.3, 'gold'), ('X3', 'BOX OUT', g45, W(45, 'Rebound') - 0.1, 'gold'),
              ('X3', 'REBOUND', W(45, 'Rebound') - 0.1, t1, 'gold')]))
    item('badge', t0 + 0.05, t1, text='REPLAY · SLOW MOTION')
    item('caption', g41, g42 - 0.15, text='REVERSAL', sub='the low defenders swap jobs on the pass')
    item('caption', g42, g43 - 0.15, text='HIGH POST', sub='the middle steps up, the lows pinch')
    item('caption', g43, g44 - 0.15, text='SHORT CORNER', sub='the low defender meets it, the middle recovers')
    item('caption', g44, g45 - 0.15, text='SKIP · DRIVE · CONTESTED SHOT')
    item('caption', g45, t1 + 0.1, text='BOX OUT · REBOUND', sub='now the possession is over')

    # =========================================================================================== SUMMARY + END
    t0 = cut['summary']
    cut['outro'] = r3(S(47) - 0.35)
    t1 = cut['outro']
    add('09-summary', t0, 'rot', RM(t0, t1, [(t0, m['p_wing'] - 0.4)] + play_at(t0 + 0.3, m['p_wing'] - 0.4, min(pend('rot'), m['p_wing'] - 0.4 + (t1 - t0 - 0.3) * 0.55), 0.55)),
        [key(t0, CAM_SUM), key(t1, push(CAM_SUM, 0.97), 'linear')], markers(t0, t1) + [links(t0, t1, hull=True)])
    item('summary', t0 + 0.05, t1 + 0.4, heading='THE 2-3 ZONE DEFENSE', items=[
        {'text': 'PROTECT THE PAINT', 'at': r3(W(46, 'Protect') - 0.1)},
        {'text': 'MOVE COLLECTIVELY', 'at': r3(W(46, 'Move') - 0.1)},
        {'text': 'COMMUNICATE CONSTANTLY', 'at': r3(W(46, 'Communicate') - 0.1)},
        {'text': 'ROTATE WITH DISCIPLINE', 'at': r3(W(46, 'Rotate') - 0.1)},
        {'text': 'FINISH WITH A REBOUND', 'at': r3(W(46, 'finish') - 0.1)}])
    add('10-end', t1, 'rot', RM(t1, END, [(t1, 0.0)]), [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    # persistent layer
    chs = [cut['ch1'], cut['ch2'], cut['ch3'], cut['ch4'], cut['ch5'], cut['ch6'], cut['ch7'], cut['ch8'], cut['summary']]
    card_end = {1: Ee(1) + 0.75, 2: Ee(5) + 0.75, 3: Ee(9) + 0.75, 4: Ee(17) + 0.75, 5: Ee(23) + 0.75, 6: Ee(27) + 0.75, 7: Ee(31) + 0.75, 8: Ee(39) + 0.6}
    for n in range(1, 9):
        item('tag', card_end[n] - 0.3, chs[n] - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend', cut['ch1'] + 0.3, cut['summary'])
    item('bug', W(0, 'You') + 0.4, cut['outro'])
    item('progress', W(0, 'You'), cut['outro'], marks=[r3(c) for c in chs[1:8]], end=r3(cut['outro']))
    learn = [x for x in learn if x]
    bridge_cuts(shots, learn)
    read_time(learn)

    ep = {'id': 'e2al-002-2-3-zone-defense', 'title': 'E2A LEARN 002 - The 2-3 Zone Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Intro', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, 9)] \
        + [{'n': 9, 'title': 'Summary', 'start': r3(cut['summary'])}]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'PANEL': CAM_PANEL, 'TOP': CAM_TOP, 'CLOSE': CAM_CLOSE, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al002.fit.words.json'))
    ap.add_argument('--voice', default='e2al002/voice.wav')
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
