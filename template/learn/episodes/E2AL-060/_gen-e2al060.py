#!/usr/bin/env python3
"""E2A LEARN 060 - The Scram Switch and Mismatch Defense (E2AL-060). Premium 16:9 masterclass, composition E2ALearn
(1920x1080, 30 fps) = Tactical3D + the reusable E2A Learn graphic layer (src/learn/E2ALearn.tsx). Built on the E2AL-031 /
E2AL-050 edit system.

Audio-first: every cut, freeze, slow motion and graphic is anchored to the fitted narration words (e2al060.fit.words.json,
produced by _voice.py from the ONE Nathaniel take). Plays: plays.py (learn/lib/scramkit.py on switchkit / stagger / offball /
spacing / mankit / playkit). Exchange graphics: learn/lib/exchange_fx.py (assignment links, exchange arrows, call bubble,
mismatch indicator, entry lane, help areas, timing chip).

  python3 learn/episodes/E2AL-060/_gen-e2al060.py --voice e2al060/mix.final.wav --out /tmp/e2al60/props.json [--meta M.json]
"""
import argparse, json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from tactical_framing import fit_orbit  # noqa: E402
import exchange_fx as fx  # noqa: E402

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
A = 16 / 9
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
IDX = {k: v for k, v in json.load(open(os.path.join(D, 'plays-index.json'))).items() if k.startswith('e2al60-')}
PL = {k.replace('e2al60-', ''): json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
M = {k: p['marks'] for k, p in PL.items()}
DUR = {k: p['duration'] for k, p in PL.items()}
EX = {k: fx.exchanges(p) for k, p in PL.items()}
LAG = []        # shots whose line is shorter than the action (the play lags): printed for the editor
E = lambda x, y: [r3(-x), r3(y)]
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
CHAPTERS = ['Understanding defensive mismatches', 'Recognizing the threat', 'The scram switch', 'Timing the exchange',
            'Assignment responsibilities', 'Protecting the post before the switch', 'Pre-switching vs scram switching',
            'Defending without switching back', 'Help and double teams', 'Offensive counters', 'Common mistakes',
            'Complete game situations']


# ------------------------------------------------------------------------------------------------------------ cameras
def box(x0, x1, y0, y1, h=2.0):
    return [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]


def cam(region, pitch=36, yaw=0, fov=38, safe=(0.03, 0.03, 0.12, 0.09)):
    return {'type': 'orbit', **fit_orbit(box(*region), yaw, pitch, fov, A, safe=safe, dmax=40)}


COURT = (-7.3, 7.3, -0.1, 11.4)
CAM_MAIN = cam(COURT)
CAM_SUM = cam(COURT, safe=(0.52, 0.03, 0.14, 0.10))
CAM_MAINP = cam(COURT, pitch=38, safe=(0.33, 0.03, 0.13, 0.12))   # V2 (C-060-3): whole court right of the left key-point panel
CAM_INTRO = {**CAM_MAIN, 'yaw': -24, 'pitch': 46, 'dist': round(CAM_MAIN['dist'] * 0.92, 3)}
CAM_R = cam((-2.4, 7.3, -0.1, 11.2), pitch=38, safe=(0.05, 0.05, 0.13, 0.15))        # strong (right) side: the post
CAM_RP = cam((-2.4, 7.3, -0.1, 11.2), pitch=38, safe=(0.36, 0.05, 0.13, 0.15))       # right side + a panel on the left
CAM_L = cam((-7.3, 2.4, -0.1, 11.2), pitch=38, safe=(0.05, 0.05, 0.13, 0.15))        # mirrored plays: the left block
CAM_LP = cam((-7.3, 2.4, -0.1, 11.2), pitch=38, safe=(0.05, 0.36, 0.13, 0.15))       # left block + a panel on the right
CAM_TOP = cam((-3.6, 4.6, 4.2, 11.4), pitch=42, safe=(0.06, 0.06, 0.14, 0.16))       # the ball screen at the top
CAM_BLK = cam((-0.4, 5.6, -0.1, 7.2), pitch=44, safe=(0.06, 0.06, 0.14, 0.16))       # right block close (post work)
CAM_BLKP = cam((-0.4, 5.6, -0.1, 7.2), pitch=44, safe=(0.36, 0.06, 0.14, 0.16))      # right block close, panel left
CAM_GAME = {**CAM_MAIN, 'yaw': -14, 'pitch': 32, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
CAM_GAMEM = {**CAM_MAIN, 'yaw': 14, 'pitch': 32, 'dist': round(CAM_MAIN['dist'] * 1.02, 3)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
pring = lambda p, pf, pt, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'pfrom': pf, 'pto': pt}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=28: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
ppin = lambda p, text, pf, pt, tone='white', size=28, low=False: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'pfrom': pf, 'pto': pt,
                                                                   **({'z': 0.0, 'dy': 78} if low else {})}
proute = lambda p, t0, t1, pf, pt, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color,
                                                             'dashed': dashed, 'consume': True, 'pfrom': pf, 'pto': pt}
plane = lambda a, b, fr, to, color=GOLD: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': 1.4, 'from': fr, 'to': to}
glow = lambda x, y, fr, to, r=1.6, color=GOLD: {'type': 'glow', 'at': E(x, y), 'r': r, 'color': color, 'strength': 0.8, 'from': fr, 'to': to}
blocked = lambda x, y, fr, to: {'type': 'blocked', 'at': E(x, y), 'color': RED, 'from': fr, 'to': to}
scr = lambda p, **kw: {'type': 'screen', 'player': p, 'n': 1, 'flat': True, **kw}


def passes(k, fr=None, to=None, color=WHITE):
    return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in PL[k]['ball'] if e['type'] == 'pass']


def screens(k):
    return [scr(s['screener'], pfrom=s['t_set'], pto=s['t_off']) for s in PL[k].get('learnMeta', {}).get('screens', [])]


def xfx(k, n=0, **kw):
    """the full exchange package (call bubble + before / after assignment links + exchange arrows) of exchange n"""
    return fx.full_exchange(PL[k], EX[k][n], **kw)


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

    def clip(sid, t0, t1, play, anchors, cams=None, ov=(), scr_=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Playback speed is capped at maxv (the play lags
        rather than speeds up), play time is clamped to the play (freeze on the last frame). Overlays may carry pfrom / pto
        (PLAY times) instead of from / to."""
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

        def conv(lst):
            out = []
            for o in lst:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                o['from'] = loc(o['from'] if o.get('from') is not None else t0)
                o['to'] = loc(o['to'] if o.get('to') is not None else t1)
                if o['to'] > o['from'] + 0.04:
                    out.append(o)
            return out
        cams = cams or [key(t0, CAM_MAIN), key(t1, CAM_MAIN)]
        shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                      'camera': [{**c, 'at': loc(c['at'])} for c in cams], 'ov3': conv(ov), 'screen': conv(scr_), 'sfx': []})
        return p2g

    def item(type_, fr, to, **kw):
        learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def B(k):
        return r3(S(k) - 0.25)

    def CH(k):
        return r3(Ee(k - 1) + 0.3)

    FIRST = [3, 10, 17, 22, 28, 34, 41, 51, 56, 63, 70, 86]       # V3: +5 lines after 44 (pre-switch reverse mismatch)
    NCH = len(FIRST)

    def seg(k):
        a = 0.0 if k == 0 else (CH(k) if k in FIRST else B(k))
        b = CH(k + 1) if (k + 1) in FIRST else B(k + 1)
        return r3(a), r3(b)

    same = lambda c, t0, t1, k=0.97: [key(t0, c), key(t1, push(c, k), 'linear')]
    cut = {}

    def chapter(n, k, title, sub):
        cut['ch%d' % n] = seg(k)[0]
        item('chapter', cut['ch%d' % n], S(k) + 1.3, n=n, total=NCH, title=title, sub=sub)

    def std(play, t0, t1):
        return markers(t0, t1) + passes(play, t0, t1)

    def shot(k, play, p0, p1, c, ov=(), sc=(), sid=None, hold0=0.0, k2=0.97, rng=None):
        """line k (or the global range rng) shows play p0 -> p1 (slower than real time if the line is longer)"""
        t0, t1 = rng or seg(k)
        a = [(t0, p0)] + ([(t0 + hold0, p0 + 0.0001)] if hold0 else []) + [(t1, p1)]
        cams = same(c, t0, t1, k2) if isinstance(c, dict) else c(t0, t1)
        r = clip(sid or f'{k:02d}-{play}', t0, t1, play, a, cams, std(play, t0, t1) + list(ov), screens(play) + list(sc))
        got = shots[-1]['remap'][-1][1]
        if min(p1, DUR[play]) - got > 0.3:
            LAG.append((shots[-1]['id'], round(t1 - t0, 2), round(min(p1, DUR[play]) - p0, 2), round(got, 2), round(p1, 2)))
        return r

    def freeze(k, play, segs, c, ov=(), sc=(), sid=None, rng=None):
        """line k: anchors given as fractions of the line [(frac, play t), ...]; equal play times = a freeze frame"""
        t0, t1 = rng or seg(k)
        a = [(t0 + f * (t1 - t0), p) for f, p in segs]
        cams = same(c, t0, t1) if isinstance(c, dict) else c(t0, t1)
        return clip(sid or f'{k:02d}-{play}-f', t0, t1, play, a, cams, std(play, t0, t1) + list(ov), screens(play) + list(sc))

    sc_, la, nc, ea = M['scram'], M['scram-late'], M['nocall'], M['early']
    XS = EX['scram'][0]
    mism = lambda play, pf, pt: fx.mismatch('X1', 'O5', pf, pt)

    # =========================================================================================== INTRO
    item('intro', 0, S(0) - 0.15, kicker='E2A LEARN  ·  DEFENSE  ·  INDIVIDUAL DEFENSE', title=['THE SCRAM SWITCH', '& MISMATCH DEFENSE'],
         sub='Recognize the threat. Exchange at the right moment.', code='E2AL-060')
    t0, t1 = seg(0)
    pn = M['pnr']
    clip('00-pnr', t0, t1, 'pnr', [(0.0, 0.0), (S(0) - 0.3, 0.0001), (W(0, 'Now'), pn['switch'] + 0.2), (t1 - 0.2, pn['mismatch_post'] + 0.6)],
         [key(0, CAM_INTRO), key(S(0) - 0.3, CAM_INTRO), key(t1, CAM_L)],
         markers(S(0) - 0.4, t1) + mism('pnr', pn['seal'] - 0.3, 99), screens('pnr'))
    item('caption', W(0, 'switch'), W(0, 'Now') - 0.1, text='A SWITCH')
    item('caption', W(0, 'Now'), t1, text='A SMALL GUARD ON A BIG MAN · IN THE POST', tone='red')
    shot(1, 'scram', 0.0, sc_['call'] - 0.1, CAM_R, mism('scram', 0, 99) + fx.entry_lane('O4', 'O5', 0.1, sc_['p_away']), sid='00-entry')
    item('caption', S(1), Ee(1) + 0.3, text='THE ENTRY IS COMING…')
    t0, t1 = seg(2)
    shot(2, 'scram', sc_['call'] - 0.3, sc_['gone'] + 0.3, CAM_R, xfx('scram'), sid='00-scram')
    item('caption', S(2), t1, text='UNLESS THE DEFENSE MOVES FIRST', tone='white')

    # =========================================================================================== 01 MISMATCHES
    chapter(1, 3, 'UNDERSTANDING MISMATCHES', 'Where they come from. Which ones matter.')
    shot(3, 'pnr', 0.0, pn['switch'], CAM_TOP, sid='01-many')
    item('caption', S(3), seg(3)[1], text='MISMATCHES COME FROM MANY PLACES')
    shot(4, 'pnr', pn['switch'] - 0.4, pn['mismatch_post'] + 0.4, CAM_L, mism('pnr', pn['switch'], 99) + [pring('X1', pn['switch'], 99, RED, 1.0, True)])
    item('name', S(4), seg(4)[1], text='PICK AND ROLL SWITCH', sub='→ a small defender on the roller', kicker='SOURCE 1', tone='gold')
    ob = M['offball']
    shot(5, 'offball', ob['set'] - 0.8, ob['mismatch_post'] + 0.3, CAM_R, mism('offball', ob['switch'], 99))
    item('name', S(5), seg(5)[1], text='OFF-BALL SCREEN SWITCH', sub='→ the same mismatch, away from the ball', kicker='SOURCE 2', tone='gold')
    tr = M['trans']
    shot(6, 'trans', 0.0, tr['mismatch_post'] + 0.6, CAM_MAIN, [cov('X1', 'O5', None, None, WHITE), {**cov('X5', 'O1', None, None, WHITE)}]
         + [{**cov('X1', 'O5', None, None, RED), 'pfrom': tr['cross'], 'pto': 99}])
    item('name', S(6), seg(6)[1], text='TRANSITION CROSS-MATCH', sub='→ the first defender back takes the nearest man', kicker='SOURCE 3', tone='gold')
    ro = M['rot']
    shot(7, 'rot', ro['drive'], ro['mismatch_post'] + 0.4, CAM_R, mism('rot', ro['p_kick_c'], 99) + [pring('X1', ro['rotate'], 99, RED)])
    item('name', S(7), seg(7)[1], text='ROTATIONS · BROKEN PLAYS', sub='→ the wrong defender on the wrong man', kicker='SOURCE 4', tone='gold')
    rd = M['read']
    t0, t1 = seg(8)
    shot(8, 'read', 0.0, rd['elbow'] + 1.0, CAM_R, mism('read', 0, 99) + [fx.help_area(3.1, 5.6, 0, 99, 1.1, WHITE)[0]], sid='08-far')
    item('name', S(8), t1, text='FAR FROM THE RIM', sub='→ manageable', kicker='READ', tone='white')
    shot(9, 'read', rd['deep'] - 1.6, rd['angle'] + 0.3, CAM_BLK, mism('read', 0, 99) + [pring('O5', rd['deep'] - 0.3, 99, RED, 1.05, True)])
    item('verdict', S(9) - 0.1, seg(9)[1], kind='mistake', label='DANGEROUS', hold=1.4)
    item('caption', S(9) + 0.3, seg(9)[1], text='SEALED ONE STEP FROM THE RIM', tone='red')

    # =========================================================================================== 02 THE THREAT
    chapter(2, 10, 'RECOGNIZING THE THREAT', 'Not every mismatch needs an answer.')
    shot(10, 'read', 0.0, rd['elbow'] + 1.2, CAM_MAINP, mism('read', 0, 99), sid='10-read')
    t0r = seg(10)[0]
    item('point', S(10) + 0.4, seg(16)[1] - 0.2, heading='Read the threat', side='left', items=[
        {'text': 'A real post scorer?', 'at': r3(S(11) - 0.05)}, {'text': 'Deep on the block, or at the elbow?', 'at': r3(S(12) - 0.05)},
        {'text': 'An entry angle?', 'at': r3(S(13) - 0.05)}, {'text': 'Where is the help? The spacing?', 'at': r3(S(14) - 0.05)},
        {'text': 'The shot clock', 'at': r3(S(15) - 0.05)}, {'text': 'Not every mismatch needs an answer now', 'at': r3(S(16) - 0.05), 'tone': 'white'}])
    shot(11, 'read', rd['elbow'] + 1.2, rd['elbow'] + 2.2, CAM_MAINP, mism('read', 0, 99) + [ppin('O5', 'POST SCORER?', 0, 99, 'gold')])
    shot(12, 'read', rd['elbow'] + 2.2, rd['deep'] + 0.2, CAM_MAINP, mism('read', 0, 99) + [fx.help_area(3.1, 5.6, 0, 99, 1.0, WHITE)[0],
                                                                                       fx.help_area(2.75, 2.5, rd['deep'] - 0.4, 99, 1.0, RED)[0]])
    shot(13, 'read', rd['deep'] + 0.1, rd['top'] + 0.4, CAM_MAINP, fx.entry_lane('O4', 'O5', rd['deep'], rd['p_top'])
         + fx.entry_lane('O1', 'O5', rd['top'], 99, open_=False))
    item('caption', W(13, 'From'), W(13, 'From', 1) - 0.1, text='FROM THE WING: AN ENTRY ANGLE', tone='red')
    item('caption', W(13, 'From', 1), seg(13)[1], text='FROM THE TOP: HARDER')
    st = M['stay']
    shot(14, 'scram', 0.0, 0.85, CAM_MAINP, mism('scram', 0, 99) + [pring('X3', 0, 99, WHITE, 0.95), pring('X5', 0, 99, WHITE, 0.95), pring('X4', 0, 99, WHITE, 0.95)],
         sid='14-help')
    shot(15, 'stay', 0.0, st['wall'], CAM_MAINP, sid='15-clock')
    item('adv', S(15), seg(15)[1], big=':04', label='SHOT CLOCK', gone=r3(seg(15)[1] - 0.4), goneLabel='NO TIME TO FEED THE POST')
    shot(16, 'read', rd['top'], DUR['read'], CAM_MAINP, mism('read', 0, 99), sid='16-notevery')

    # =========================================================================================== 03 THE SCRAM SWITCH
    chapter(3, 17, 'THE SCRAM SWITCH', 'An off-ball exchange of assignments.')
    shot(17, 'scram', 0.0, sc_['p_away_c'], CAM_R, [cov('X1', 'O5', None, None, RED), cov('X4', 'O4', None, None, WHITE)], sid='17-def')
    item('caption', S(17), seg(17)[1], text='AN OFF-BALL EXCHANGE OF ASSIGNMENTS')
    freeze(18, 'scram', [(0, sc_['p_away_c'] - 0.2), (0.25, sc_['call'] - 0.05), (1.0, sc_['call'] - 0.05)], CAM_BLKP,
           mism('scram', 0, 99) + [pring('X1', 0, 99, RED, 1.05, True)])
    item('badge', S(18) - 0.1, seg(18)[1], text='FREEZE', tone='white')
    item('caption', S(18), seg(18)[1], text='THE SMALL GUARD IS STUCK ON THE BIG MAN', tone='red')
    shot(19, 'scram', sc_['call'] - 0.1, XS['t_arrive'] + 0.1, CAM_R, fx.call_pin(PL['scram'], XS) + fx.exchange_arrows(PL['scram'], XS)[:1]
         + [pring('X4', sc_['call'] - 0.1, 99, GOLD, 1.0, True), {**fx.exchange_links(PL['scram'], XS)[2]}])
    item('badge', S(19) - 0.1, seg(19)[1], text='SLOW MOTION', tone='white')
    item('caption', S(19), seg(19)[1], text='A BIGGER TEAMMATE TAKES THE POST')
    shot(20, 'scram', XS['t_small_go'] - 0.1, XS['t_small_arrive'] + 0.2, CAM_R, fx.exchange_arrows(PL['scram'], XS)[1:]
         + [fx.exchange_links(PL['scram'], XS)[3], pring('X1', XS['t_small_go'] - 0.1, 99, WHITE, 1.0, True)])
    item('badge', S(20) - 0.1, seg(20)[1], text='SLOW MOTION', tone='white')
    item('caption', S(20), seg(20)[1], text='THE SMALL DEFENDER SPRINTS OUT')
    shot(21, 'scram', XS['t_small_arrive'], DUR['scram'], CAM_R, fx.links(PL['scram'], 99, 0, 99, ids=['X1', 'X4'], color=GOLD))
    item('verdict', S(21) - 0.1, seg(21)[1], kind='correct', label='MISMATCH GONE', hold=1.4)

    # =========================================================================================== 04 TIMING
    chapter(4, 22, 'TIMING THE EXCHANGE', 'Before the entry. Never during it.')
    shot(22, 'scram', 0.0, 0.8, CAM_R, mism('scram', 0, 99), sid='22-time')
    item('caption', S(22), seg(22)[1], text='TIMING IS EVERYTHING')
    shot(23, 'scram', 0.6, sc_['p_away_c'], CAM_R, fx.entry_lane('O4', 'O5', 0.6, sc_['p_away']) + mism('scram', 0, 99))
    item('point', S(23) - 0.2, seg(25)[1] - 0.2, heading='When to scram', side='left', items=[
        {'text': 'Before the entry pass', 'at': r3(S(23) - 0.05)}, {'text': 'While the ball moves away', 'at': r3(S(24) - 0.05)},
        {'text': 'During an offensive relocation', 'at': r3(S(25) - 0.05)}, {'text': 'When both defenders can talk', 'at': r3(W(25, 'both') - 0.05), 'tone': 'white'}])
    shot(24, 'scram', sc_['p_away'] - 0.2, XS['t_arrive'], CAM_RP, xfx('scram') + [dash('O4', 'O1', 0.85, 1.7, None, None, GOLD)])
    item('adv', **fx.timing_chip(S(24) + 0.2, seg(24)[1], label='BALL MOVING AWAY'))
    shot(25, 'scram', XS['t_arrive'] - 0.2, sc_['p_reverse'], CAM_RP, fx.links(PL['scram'], 99, 0, 99, ids=['X1', 'X4'], color=GOLD))
    t0, t1 = seg(26)
    shot(26, 'scram-late', la['late'] - 0.8, la['p_wing_c'], CAM_R, [*fx.call_pin(PL['scram-late'], EX['scram-late'][0], tone='red'),
         pring('X4', la['late'], 99, RED, 1.0, True), pring('X1', la['late'], 99, RED, 1.0, True)])
    item('adv', **fx.timing_chip(S(26) - 0.2, t1, W(26, 'exchange') - 0.1, label='WINDOW CLOSING'))
    shot(27, 'scram-late', la['p_wing_c'] - 0.2, la['layup_in'] + 0.3, CAM_R, fx.entry_lane('O4', 'O5', la['p_wing_c'] - 0.2, la['p_entry_c'])
         + [pring('O5', la['p_wing_c'], 99, RED, 1.05, True)])
    item('verdict', S(27) - 0.1, seg(27)[1], kind='mistake', label='TOO LATE', hold=1.4)
    item('caption', S(27) + 0.3, seg(27)[1], text='THE POST IS ALONE · EASY ENTRY', tone='red')

    # =========================================================================================== 05 RESPONSIBILITIES
    chapter(5, 28, 'ASSIGNMENT RESPONSIBILITIES', 'Five defenders. Five jobs.')
    shot(28, 'scram', 0.6, sc_['call'] - 0.1, CAM_MAIN, fx.links(PL['scram'], 0, 0, 99) + [pring(x, 0, 99, WHITE, 0.95) for x in DEF], sid='28-five')
    item('caption', S(28), seg(28)[1], text='FIVE DEFENDERS · FIVE JOBS')
    shot(29, 'scram', sc_['call'] - 0.3, XS['t_small_arrive'], CAM_BLKP, [pring('X1', 0, 99, GOLD, 1.0, True), ppin('X1', 'WAIT…', 0, XS['t_small_go'], 'white', 26, True),
         ppin('X1', 'GO', XS['t_small_go'], 99, 'gold', 26, True)] + fx.call_pin(PL['scram'], XS) + fx.exchange_arrows(PL['scram'], XS)[1:])
    item('name', S(29), seg(29)[1], text='THE SMALL DEFENDER', sub='→ waits for the call, then leaves', kicker='JOB 1', tone='gold')
    shot(30, 'scram', sc_['call'] - 0.4, XS['t_arrive'] + 0.2, CAM_RP, [pring('X4', 0, 99, GOLD, 1.0, True)] + fx.call_pin(PL['scram'], XS)
         + fx.exchange_arrows(PL['scram'], XS)[:1])
    item('name', S(30), seg(30)[1], text='THE INITIATOR', sub='→ calls it, takes the post first', kicker='JOB 2', tone='gold')
    shot(31, 'scram', XS['t_arrive'] - 0.3, XS['t_small_arrive'] + 0.3, CAM_R, fx.exchange_links(PL['scram'], XS)[2:]
         + [pring('O5', 0, 99, WHITE, 0.95), pring('O4', 0, 99, WHITE, 0.95)])
    item('name', S(31), seg(31)[1], text='BOTH ATTACKERS COVERED', sub='→ the post and the initiator\'s man', kicker='JOB 3', tone='gold')
    shot(32, 'scram', sc_['p_away'], sc_['p_reverse_c'], CAM_MAIN, [pring(x, 0, 99, WHITE, 0.95) for x in ('X2', 'X3', 'X5')]
         + fx.help_area(-1.55, 2.75, 1.0, 99, 1.1) + [ppin('X5', 'BALL', 1.0, 99, 'white', 24)])
    item('name', S(32), seg(32)[1], text='THE OTHER THREE', sub='→ ball pressure, lanes, low man', kicker='JOB 4', tone='gold')
    shot(33, 'scram', 0.2, sc_['scram_post'] + 0.2, CAM_R, fx.entry_lane('O4', 'O5', 0.2, sc_['p_away']) + fx.entry_lane('O1', 'O5', sc_['p_away_c'], 99, open_=False),
         sid='33-immediate')
    item('caption', S(33), seg(33)[1], text='ALWAYS PROTECT THE IMMEDIATE PASS')

    # =========================================================================================== 06 PROTECT THE POST
    chapter(6, 34, 'PROTECTING THE POST', 'Until help arrives, survive.')
    fr, fl, t4, du = M['front'], M['front-lob'], M['three4'], M['duckin']
    shot(34, 'front', 0.0, 0.5, CAM_BLKP, mism('front', 0, 99), sid='34-survive')
    item('point', S(34) + 0.2, seg(40)[1] - 0.2, heading='Buying time', side='left', items=[
        {'text': 'Legal front + weak-side help', 'at': r3(S(35) - 0.05)}, {'text': 'Risk: the lob', 'at': r3(S(36) - 0.05), 'tone': 'white'},
        {'text': 'Three-quarter, step over', 'at': r3(S(37) - 0.05)}, {'text': 'Controlled denial · risk: a seal', 'at': r3(S(38) - 0.05)},
        {'text': 'Ball pressure · risk: a drive', 'at': r3(S(39) - 0.05)}, {'text': 'Each one buys time · none is free', 'at': r3(S(40) - 0.05), 'tone': 'white'}])
    shot(35, 'front', fr['front'] - 0.3, fr['p_swing_c'] + 0.2, CAM_BLKP, [pring('X1', 0, 99, GOLD, 1.0, True), ppin('X1', 'FRONT', fr['front'], 99, 'gold', 24, True)]
         + fx.help_area(-0.25, 2.2, fr['help'], 99, 1.1))
    shot(36, 'front-lob', fl['front'], fl['layup_in'] + 0.2, CAM_BLKP, [pring('X3', 0, 99, RED, 0.95), ppin('X3', 'NO HELP', fl['nohelp'], fl['p_lob'], 'red', 24, True)]
         + [proute('O5', 0.9, fl['gather'], fl['nohelp'], 99)])
    shot(37, 'three4', 0.0, t4['denied'] + 0.3, CAM_BLKP, [pring('X1', 0, 99, GOLD, 1.0, True), ppin('X1', 'STEP OVER', t4['stepover'], t4['up'] + 0.6, 'gold', 24, True)])
    shot(38, 'duckin', 0.0, du['layup_in'], CAM_BLKP, [pring('X1', 0, du['duck'], GOLD, 1.0), pring('O5', du['duck'], 99, RED, 1.05, True),
         ppin('O5', 'SEAL', du['duck'], du['p_duck_c'], 'red', 24)])
    stt = M['stay']
    shot(39, 'stay', 0.0, stt['wall'] + 0.3, CAM_RP, [pring('X5', 0, 99, GOLD, 1.0, True), ppin('X5', 'PRESSURE', 0, 99, 'gold', 24, True)], sid='39-pressure')
    shot(40, 'front', fr['p_swing_c'], DUR['front'], CAM_BLKP, mism('front', 0, 99), sid='40-time')

    # =========================================================================================== 07 PRE-SWITCH
    chapter(7, 41, 'PRE-SWITCH VS SCRAM', 'Prevent it, or remove it.')
    pr = M['pre']
    XP = EX['pre'][0]
    shot(41, 'pre', 0.0, pr['call'] + 0.1, CAM_TOP, [cov('X1', 'O1', None, None, WHITE), cov('X4', 'O4', None, None, WHITE)], sid='41-pre')
    item('caption', S(41), seg(41)[1], text='PRE-SWITCHING HAPPENS BEFORE THE SCREEN')
    freeze(42, 'pre', [(0, pr['call']), (0.15, pr['call'] + 0.05), (1.0, pr['call'] + 0.05)], CAM_TOP,
           [ppin('O5', 'SCREENER (BIG)', 0, 99, 'gold', 24), ppin('X1', 'SMALL', 0, 99, 'red', 24, True),
            {'type': 'route', 'player': 'O5', 't0': 0, 't1': 0, 'pts': [E(-2.2, 5.6), E(-0.95, 8.45)], 'color': RED, 'dashed': True, 'width': 0.36,
             'noHead': False, 'from': None, 'to': None}])
    item('badge', S(42) - 0.1, seg(42)[1], text='FREEZE', tone='white')
    item('caption', S(42), seg(42)[1], text='THE OFFENSE WANTS THE SMALL GUARD ON THE BIG', tone='red')
    shot(43, 'pre', pr['call'] - 0.1, pr['preswitch_done'] + 0.2, CAM_TOP, fx.full_exchange(PL['pre'], XP))
    item('badge', S(43) - 0.1, seg(43)[1], text='SLOW MOTION', tone='white')
    item('caption', S(43), seg(43)[1], text='BEFORE THE SCREEN: THE FORWARD AND THE GUARD EXCHANGE')
    shot(44, 'pre', pr['screen'] - 0.4, pr['bigbig'] + 0.6, CAM_TOP, [cov('X4', 'O5', None, None, GOLD), cov('X5', 'O1', None, None, GOLD)]
         + [ppin('X4', 'BIG', pr['switch'], 99, 'gold', 24, True), ppin('O5', 'BIG', pr['switch'], 99, 'gold', 24)])
    item('verdict', S(44) - 0.1, seg(44)[1], kind='correct', label='NO MISMATCH INSIDE', hold=1.4)
    # V3 (owner 20 Dec): the REVERSE mismatch the pre-switch can leave (the big X5 on the quick guard O1), and how the
    # defense manages it: lane closed, cushion and control on the ball, help one step into the gaps, rotation anticipated
    rv = M['prerev']
    # V3 note: player pins must go in the SCREEN layer (sc=) to be drawn; the ov3 layer has no 'pin' type
    PINS = lambda lst: [o for o in lst if o['type'] == 'pin']
    NOPIN = lambda lst: [o for o in lst if o['type'] != 'pin']
    m45 = fx.mismatch('X5', 'O1', 0, 99, 'QUICK', 'BIG', link=True)
    shot(45, 'prerev', pr['switch'] - 0.2, rv['rev'], CAM_MAIN, NOPIN(m45) + [pring('X5', 0, 99, RED, 1.0, True)], PINS(m45), sid='45-reverse')
    item('verdict', W(45, 'reverse') - 0.1, seg(45)[1], kind='mistake', label='REVERSE MISMATCH', hold=1.4)
    item('caption', W(45, 'big'), seg(45)[1], text='A BIG DEFENDER ON A QUICK GUARD', tone='red')
    shot(46, 'prerev', rv['rev'], rv['drive'] + 0.15, CAM_MAIN, fx.help_area(1.6, 6.5, rv['close'] - 0.5, 99, 1.2)
         + fx.help_area(-2.6, 4.2, rv['close'] - 0.4, 99, 1.1), [ppin('X5', 'CUSHION', rv['cushion'], 99, 'gold', 24, True)], sid='46-closelane')
    item('caption', S(46), seg(46)[1], text='CLOSE THE LANE BEFORE THE DRIVE')
    shot(47, 'prerev', rv['drive'] + 0.15, rv['wall'] + 0.2, CAM_MAIN, [pring('X5', 0, 99, GOLD, 1.0, True),
         proute('O1', rv['drive'], rv['wall'], rv['drive'], 99, WHITE, True)], [ppin('X5', 'CONTROL THE DRIVE', rv['drive'], 99, 'gold', 24, True)], sid='47-control')
    item('badge', S(47) - 0.1, seg(47)[1], text='SLOW MOTION', tone='white')
    item('name', S(47), seg(47)[1], text='ON THE BALL', sub='→ cushion · keep the drive in front', kicker='JOB 1', tone='gold')
    freeze(48, 'prerev', [(0, rv['wall'] + 0.15), (0.12, rv['wall'] + 0.2), (1.0, rv['wall'] + 0.2)], CAM_MAIN,
           [pring(x, 0, 99, GOLD, 0.95, True) for x in ('X1', 'X3', 'X4')] + [pring('X2', 0, 99, WHITE, 0.95)],
           [ppin('X2', 'LOW MAN', 0, 99, 'white', 22, True), ppin('X1', 'GAP', 0, 99, 'gold', 22, True), ppin('X3', 'GAP', 0, 99, 'gold', 22, True),
            ppin('X4', 'RIM', 0, 99, 'gold', 22, True)], sid='48-help')
    item('badge', S(48) - 0.1, seg(48)[1], text='FREEZE', tone='white')
    item('name', S(48), seg(48)[1], text='OFF THE BALL', sub='→ ready to help · one step into the gap', kicker='JOB 2', tone='gold')
    shot(49, 'prerev', rv['wall'] + 0.2, rv['contested'] + 0.6, CAM_MAIN, [pring('X1', rv['p_kick'] - 0.2, 99, GOLD, 1.0, True)],
         [ppin('X1', 'ANTICIPATED', rv['p_kick'], 99, 'gold', 24, True), ppin('O4', 'CONTESTED', rv['contested'] - 0.2, 99, 'white', 24)], sid='49-rotate')
    item('badge', S(49) - 0.1, W(49, 'covered,') - 0.2, text='SLOW MOTION', tone='white')
    item('verdict', W(49, 'covered,') - 0.1, seg(49)[1], kind='correct', label='NO OPEN THREE', hold=1.4)
    t0, t1 = seg(50)
    shot(50, 'prerev', rv['contested'], DUR['prerev'], CAM_MAIN, sid='50-table')     # V3: continues the reverse-mismatch play
    item('table', S(50) - 0.2, t1, heading='Two answers', cols=[{'text': 'PRE-SWITCH', 'at': r3(S(50))}, {'text': 'SCRAM', 'at': r3(W(50, 'Scram:') - 0.05)}],
         rows=[{'label': 'When', 'at': r3(S(50)), 'cells': ['Before the screen', 'After the switch']},
               {'label': 'Goal', 'at': r3(W(50, 'prevent') - 0.05), 'cells': ['Prevent the mismatch', 'Remove the mismatch']},
               {'label': 'Who', 'at': r3(W(50, 'remove') - 0.05), 'cells': ['The two defenders involved', 'A bigger teammate, off the ball']}])

    # =========================================================================================== 08 STAY
    chapter(8, 51, 'DEFENDING WITHOUT SWITCHING BACK', 'Sometimes the best answer is to stay.')
    ov_ = M['overreact']
    shot(51, 'stay', 0.0, stt['cushion'] + 0.4, CAM_RP, [cov('X5', 'O1', None, None, RED)], sid='46-stay')
    item('caption', S(51), seg(51)[1], text='SOMETIMES THE BEST ANSWER IS TO STAY')
    shot(52, 'stay', 0.0, stt['cushion'] + 0.5, CAM_RP, fx.mismatch('X5', 'O1', 0, 99, 'QUICK', 'BIG', link=True), sid='47-far')
    shot(53, 'stay', stt['cushion'], stt['drive'] + 0.3, CAM_RP, [ppin('X5', 'CUSHION', 0, 99, 'gold', 24, True)] + fx.help_area(3.0, 7.0, 0, 99, 1.1))
    shot(54, 'stay', stt['drive'], stt['rim'] + 0.3, CAM_RP, [pring('X5', 0, 99, GOLD, 1.0), pring('X4', 0, 99, GOLD, 1.0, True), ppin('O1', 'CONTESTED', stt['contested'], 99, 'white', 24)])
    item('name', S(54), seg(54)[1], text='A WALL', sub='→ contested jump shot', kicker='CONTAIN', tone='gold')
    shot(55, 'stay', stt['contested'], DUR['stay'], CAM_RP, fx.mismatch('X5', 'O1', 0, 99, 'QUICK', 'BIG', link=True), sid='50-manage')
    item('caption', S(55), seg(55)[1], text='A MANAGEABLE MISMATCH: DO NOT CREATE A NEW PROBLEM')

    # =========================================================================================== 09 HELP AND DOUBLES
    chapter(9, 56, 'HELP AND DOUBLE TEAMS', 'No exchange available? The team helps.')
    dg, db = M['dig'], M['double']
    shot(56, 'dig', 0.0, dg['p_post'] + 0.2, CAM_R, mism('dig', 0, 99), sid='51-help')
    item('caption', S(56), seg(56)[1], text='NO SCRAM AVAILABLE? THE TEAM HELPS')
    shot(57, 'dig', dg['p_post'], dg['recover'] + 0.6, CAM_R, [pring('X3', 0, 99, GOLD, 1.0, True), ppin('X3', 'A STEP · THEN BACK', dg['help'], 99, 'gold', 24, True)]
         + fx.help_area(-1.3, 2.7, dg['help'], dg['recover'] + 0.3, 1.0))
    shot(58, 'dig', dg['p_post'] - 0.1, DUR['dig'], CAM_R, [pring('X4', 0, 99, GOLD, 1.0, True), ppin('X4', 'DIG', dg['dig'], dg['p_out'], 'gold', 24),
         ppin('X4', 'RECOVER', dg['recover'], 99, 'gold', 24), proute('X4', dg['dig'], DUR['dig'] - 0.5, dg['dig'], 99)])
    shot(59, 'double', db['p_post'], db['p_corner'], CAM_R, [pring('X2', 0, 99, GOLD, 1.0, True), ppin('O5', 'FIRST DRIBBLE', db['dribble'], db['p_corner'], 'white', 24),
         ppin('X2', 'DOUBLE', db['double'], 99, 'gold', 24, True)])
    shot(60, 'double', db['p_corner'] - 0.2, db['matched'], CAM_R, [pring('X4', 0, 99, GOLD, 1.0, True), proute('X4', db['rotate'], db['p_corner_c'] + 0.4, 0, 99),
         ppin('X4', 'NEAREST THREAT', db['rotate'], 99, 'gold', 24)])
    shot(61, 'double', db['p_corner_c'], DUR['double'], CAM_MAIN, fx.links(PL['double'], 99, 0, 99, color=GOLD))
    item('verdict', S(61) - 0.1, seg(61)[1], kind='correct', label='EVERYONE MATCHED', hold=1.4)
    ow = M['overreact']
    shot(62, 'overreact', ow['cushion'], ow['shot_in'], CAM_MAIN, [pring('X2', ow['double'], 99, RED, 1.0, True), pring('O2', ow['p_open'], 99, GOLD, 1.0, True)])
    item('verdict', S(62) - 0.1, seg(62)[1], kind='mistake', label='OVER-COMMITTED', hold=1.4)

    # =========================================================================================== 10 COUNTERS
    chapter(10, 63, 'OFFENSIVE COUNTERS', 'Good offenses attack the exchange.')
    ea_, se, bd, bk, ex, rs = M['early'], M['seal'], M['backdoor'], M['backdoor-ok'], M['extra'], M['rescreen']
    shot(63, 'scram', sc_['call'] - 0.2, sc_['scram_post'], CAM_R, xfx('scram', arrows=False), sid='58-attack')
    item('caption', S(63), seg(63)[1], text='GOOD OFFENSES ATTACK THE EXCHANGE')
    shot(64, 'early', ea_['p_away'], ea_['layup_in'], CAM_R, fx.entry_lane('O1', 'O5', ea_['p_away_c'], ea_['p_entry_c']) + [pring('O5', ea_['alone'], 99, RED, 1.05, True)],
         sid='59-quick')
    item('name', S(64), seg(64)[1], text='THE QUICK ENTRY', sub='→ before the exchange is finished', kicker='COUNTER 1', tone='red')
    shot(65, 'seal', se['scram_post'] - 0.6, se['layup_in'], CAM_R, [pring('O5', se['seal'], 99, RED, 1.05, True), ppin('O5', 'SEAL', se['seal'], se['p_entry'], 'red', 24),
         ppin('X4', 'PINNED', se['seal'] + 0.3, 99, 'white', 24, True)] + fx.call_pin(PL['seal'], EX['seal'][0]))
    item('name', S(65), seg(65)[1], text='THE SEAL', sub='→ pin the new defender as he arrives', kicker='COUNTER 2', tone='red')
    shot(66, 'backdoor', bd['scram_out'] - 0.5, bd['layup_in'], CAM_R, [pring('X1', bd['overplay'] - 0.3, 99, RED, 1.0, True),
         ppin('X1', 'OVERPLAY', bd['overplay'], bd['p_back'], 'red', 24, True), proute('O4', bd['cut'], bd['gather'], bd['cut'], 99)])
    item('name', S(66), seg(66)[1], text='THE BACKDOOR', sub='→ he runs out too hard', kicker='COUNTER 3', tone='red')
    shot(67, 'extra', ex['p_wing'] - 0.3, ex['shot_in'], CAM_MAIN, [pring('X1', ex['late'], ex['drive'] + 0.5, RED, 1.0), pring('O1', ex['p_extra'] - 0.5, 99, GOLD, 1.0, True),
         proute('O1', ex['p_wing'], ex['p_extra_c'], ex['p_wing'], 99)])
    item('name', S(67), seg(67)[1], text='RELOCATION · EXTRA PASS', sub='→ a late closeout, an open three', kicker='COUNTER 4', tone='red')
    shot(68, 'rescreen', rs['rescreen'] - 0.3, rs['layup_in'], CAM_R, [pring('X1', rs['switchback'], 99, RED, 1.0, True)]
         + [{**c, 'color': RED} for c in fx.mismatch('X1', 'O5', rs['switchback'], 99)])
    item('name', S(68), seg(68)[1], text='THE RE-SCREEN', sub='→ the small defender is back on the big', kicker='COUNTER 5', tone='red')
    shot(69, 'backdoor-ok', bk['call'], bk['p_reverse_c'], CAM_R, fx.call_pin(PL['backdoor-ok'], EX['backdoor-ok'][0])
         + [pring('X3', bk['control'] - 0.3, 99, GOLD, 1.0, True), ppin('X3', 'LOW MAN READY', bk['cut'], 99, 'gold', 24, True)]
         + fx.help_area(-0.4, 2.4, bk['cut'] - 0.2, bk['covered'] + 0.8, 1.0))
    item('caption', S(69), W(69, 'Sometimes') - 0.1, text='EARLY TALK · A READY LOW MAN')
    item('caption', W(69, 'Sometimes'), seg(69)[1], text='SOMETIMES THE OFFENSE STILL WINS', tone='white')

    # =========================================================================================== 11 MISTAKES
    chapter(11, 70, 'COMMON MISTAKES', 'Eight errors. Eight corrections.')
    gb, wr, ab, il = M['g4b'], M['wrongrot'], M['abandon'], M['illegal']
    MIS = [  # (mistake line, play, p0, p1, cam, overlays, label, caption) , (correct line, ...)
        (70, 'nocall', nc['p_away'], nc['shot_in'], CAM_R, [pring('X4', nc['scram'], 99, RED, 1.0, True), pring('X1', nc['scram'], 99, RED, 1.0, True),
                                                         pring('O4', nc['both'], 99, GOLD, 1.0, True)], 'NO COMMUNICATION', 'TWO ON THE POST · THE WING IS OPEN'),
        (71, 'scram', sc_['call'] - 0.3, XS['t_small_arrive'] + 0.3, CAM_R, xfx('scram'), 'THE RIGHT WAY', 'CALL IT EARLY, AND LOUD'),
        (72, 'scram-late', la['late'] - 0.4, la['layup_in'], CAM_R, fx.entry_lane('O4', 'O5', la['p_wing_c'] - 0.2, la['p_entry_c'])
         + [pring('O5', la['p_wing_c'], 99, RED, 1.05, True)], 'IMMEDIATE THREAT', 'EXCHANGING AS THE BALL COMES BACK'),
        (73, 'scram', sc_['p_away'] - 0.3, XS['t_arrive'] + 0.3, CAM_R, xfx('scram') + [dash('O4', 'O1', 0.85, 1.7, None, None, GOLD)], 'THE RIGHT WAY', 'PROTECT FIRST · EXCHANGE AS THE BALL MOVES AWAY'),
        (74, 'early', ea_['p_away'], ea_['layup_in'], CAM_R, xfx('early') + [pring('O5', ea_['alone'], 99, RED, 1.05, True)], 'TOO EARLY', 'BOTH ATTACKERS OPEN'),
        (75, 'g4b', gb['call'] - 0.3, gb['scram_out'] + 0.3, CAM_L, xfx('g4b') + [ppin('X1', 'WAIT…', gb['call'], EX['g4b'][0]['t_small_go'], 'white', 24, True)],
         'THE RIGHT WAY', 'STAY UNTIL THE INITIATOR ARRIVES'),
        (76, 'overreact', ow['cushion'], ow['shot_in'], CAM_MAIN, [pring('X2', ow['double'], 99, RED, 1.0, True), pring('O2', ow['p_open'], 99, GOLD, 1.0, True)],
         'OVERREACTING', 'A DOUBLE TEAM FAR FROM THE RIM'),
        (77, 'stay', stt['cushion'], stt['rim'], CAM_RP, [pring('X4', 0, 99, GOLD, 1.0, True)] + fx.help_area(3.0, 7.0, 0, 99, 1.1), 'THE RIGHT WAY', 'CONTAIN · HELP IN THE GAP'),
        (78, 'abandon', ab['p_post'], ab['shot_in'], CAM_R, [pring('X2', ab['abandon'], 99, RED, 1.0, True), pring('O2', ab['p_corner'], 99, GOLD, 1.0, True)],
         'ABANDONING A SHOOTER', 'THE CORNER SHOOTER IS LEFT'),
        (79, 'dig', dg['p_post'], dg['p_out_c'] + 0.5, CAM_R, [pring('X4', dg['dig'], 99, GOLD, 1.0, True), ppin('X4', 'DIG', dg['dig'], 99, 'gold', 24)],
         'THE RIGHT WAY', 'HELP FROM THE PASSER · NOT THE CORNER'),
        (80, 'illegal', 0.0, DUR['illegal'], CAM_BLK, [pring('X1', il['push'] - 0.2, 99, RED, 1.05, True), ppin('X1', 'TWO HANDS', il['push'], 99, 'red', 24, True)],
         'ILLEGAL CONTACT', 'TWO HANDS IN THE BACK = FOUL'),
        (81, 'three4', 0.0, t4['up'] + 0.6, CAM_BLK, [pring('X1', 0, 99, GOLD, 1.0, True), ppin('X1', 'MOVING FEET', t4['stepover'], 99, 'gold', 24, True)],
         'THE RIGHT WAY', 'A LEGAL POSITION · MOVING FEET'),
        (82, 'wrongrot', wr['p_corner'] - 0.3, wr['shot_in'], CAM_R, [pring('X4', wr['twoonone'] - 0.3, 99, RED, 1.0, True), pring('X1', wr['twoonone'] - 0.3, 99, RED, 1.0, True),
                                                                     pring('O4', wr['p_wing'], 99, GOLD, 1.0, True)], 'WRONG ROTATION', 'TWO DEFENDERS ON ONE SHOOTER'),
        (83, 'double', db['p_corner'] - 0.3, db['matched'], CAM_R, [pring('X4', db['rotate'], 99, GOLD, 1.0, True), pring('X3', db['rotate'], 99, GOLD, 1.0)]
         + fx.links(PL['double'], 99, db['matched'] - 0.3, 99, color=GOLD), 'THE RIGHT WAY', 'NEAREST ROTATES · NEXT ONE SINKS'),
        (84, 'backdoor', bd['scram_out'] - 0.4, bd['layup_in'], CAM_R, [pring('X1', bd['overplay'] - 0.3, 99, RED, 1.0, True), proute('O4', bd['cut'], bd['gather'], bd['cut'], 99)],
         'MISSING THE COUNTER', 'HE OVERPLAYS · THE BACKDOOR IS OPEN'),
        (85, 'backdoor-ok', bk['scram_out'] - 0.4, bk['p_reverse'], CAM_R, [pring('X1', bk['control'] - 0.3, 99, GOLD, 1.0), pring('X3', bk['cut'] - 0.3, 99, GOLD, 1.0, True)],
         'THE RIGHT WAY', 'UNDER CONTROL · LOW MAN READY'),
    ]
    for k, play, p0, p1, c, ov, label, cap in MIS:
        t0, t1 = seg(k)
        shot(k, play, p0, p1, c, ov, sid=f'{k}-{play}')
        bad = label != 'THE RIGHT WAY'
        item('verdict', S(k) - 0.15, t1, kind='mistake' if bad else 'correct', label=label, hold=1.4)
        item('caption', S(k) + 0.35, t1, text=cap, tone='red' if bad else 'gold')
        if bad:
            item('badge', t0 + 0.1, t1, text=f'MISTAKE {(k - 68) // 2}', tone='red')

    # =========================================================================================== 12 GAME SITUATIONS
    chapter(12, 86, 'COMPLETE GAME SITUATIONS', 'Four possessions. Game speed, then the analysis.')
    shot(86, 'g1', 0.0, 0.0001, CAM_GAMEM, sid='81-in')
    item('caption', S(86), seg(86)[1], text='FOUR POSSESSIONS · GAME SPEED')
    g1, g2, g3, g4a = M['g1'], M['g2'], M['g3'], M['g4a']
    E1, E2, E4a, E4b = EX['g1'][0], EX['g2'][0], EX['g4a'][0], EX['g4b'][0]
    GAMES = [(87, 'g1', 'PNR SWITCH → SCRAM', E1['t_call'] - 0.6, E1['t_small_arrive'] + 0.5, CAM_L,
              lambda: fx.full_exchange(PL['g1'], E1) + fx.mismatch('X1', 'O5', g1['seal'], E1['t_go'], link=True)[:2],
              'THE BALL IS AWAY · CALL · FRONT · SPRINT OUT'),
             (88, 'g2', 'PRE-SWITCH', E2['t_call'] - 0.3, g2['bigbig'] + 0.3, CAM_GAME,
              lambda: fx.full_exchange(PL['g2'], E2) + [ppin('X4', 'BIG ON BIG', g2['switch'], 99, 'gold', 24, True)],
              'EXCHANGE BEFORE THE SCREEN · NO MISMATCH'),
             (89, 'g3', 'HELP WITHOUT AN EXCHANGE', g3['p_post'] - 0.3, g3['p_out_c'] + 0.4, CAM_L,
              lambda: [pring('X4', g3['dig'], 99, GOLD, 1.0, True), ppin('X4', 'DIG', g3['dig'], g3['p_out'], 'gold', 24),
                       pring('X3', g3['help'], 99, GOLD, 1.0)] + fx.help_area(1.3, 2.7, g3['help'], g3['recover'] + 0.3, 1.0),
              'CONTROLLED HELP · DIG · RECOVER · CONTESTED')]
    for n, (k, play, label, r0, r1, camg, ovf, cap) in enumerate(GAMES):
        t0, t1 = seg(k)
        DG = DUR[play]
        tg = r3(min(t0 + DG + 0.3, t1 - 2.4))
        clip(f'12-g{n + 1}', t0, tg, play, [(t0, 0.0), (t0 + DG, DG)], same(camg, t0, tg, 0.97), std(play, t0, tg), screens(play))
        item('name', S(k), min(tg, Ee(k) + 0.6), text=label, sub='game speed', kicker=f'POSSESSION {n + 1}', tone='gold')
        item('badge', t0 + 0.1, tg, text='GAME SPEED', tone='white')
        clip(f'12-g{n + 1}r', tg, t1, play, [(tg, r0), (t1 - 0.3, r1)], [key(tg, push(camg, 0.9)), key(t1, push(camg, 0.84), 'linear')],
             std(play, tg, t1) + ovf(), screens(play))
        item('badge', tg + 0.1, t1, text='ANALYSIS · SLOW MOTION', tone='white')
        item('caption', tg + 0.4, t1, text=cap)
    # possession 4: late scram (game speed) -> freeze on the mistake -> the corrected version (game speed + overlays)
    k = 90
    t0, t1 = seg(k)
    ts = W(90, 'Then')
    DG = DUR['g4a']
    tga = r3(min(t0 + DG + 0.2, ts - 1.8))
    clip('12-g4a', t0, tga, 'g4a', [(t0, 0.0), (t0 + DG, DG)], same(CAM_L, t0, tga), std('g4a', t0, tga))
    item('name', S(k), min(tga, W(90, 'scores.') + 0.8), text='LATE SCRAM', sub='game speed', kicker='POSSESSION 4', tone='red')
    item('badge', t0 + 0.1, tga, text='GAME SPEED', tone='white')
    clip('12-g4af', tga, ts - 0.3, 'g4a', [(tga, g4a['between'] - 0.3), (tga + 0.6, g4a['between']), (ts - 0.3, g4a['between'] + 0.0001)],
         [key(tga, push(CAM_L, 0.9)), key(ts - 0.3, push(CAM_L, 0.86), 'linear')],
         markers(tga, ts - 0.3) + fx.call_pin(PL['g4a'], E4a, tone='red') + fx.entry_lane('O4', 'O5', g4a['between'] - 0.5, 99)
         + [pring('O5', g4a['between'] - 0.3, 99, RED, 1.05, True), pring('X4', g4a['between'] - 0.3, 99, RED, 1.0)])
    item('verdict', tga + 0.1, ts - 0.3, kind='mistake', label='TOO LATE', hold=1.4)
    item('badge', tga + 0.1, ts - 0.3, text='FREEZE', tone='white')
    tb = r3(ts - 0.3)
    DGb = DUR['g4b']
    clip('12-g4b', tb, t1, 'g4b', [(tb, 0.0), (min(t1, tb + DGb), DGb)], same(CAM_L, tb, t1, 0.95), std('g4b', tb, t1) + fx.full_exchange(PL['g4b'], E4b))
    item('verdict', tb + 0.1, t1, kind='correct', label='THE CORRECTION', hold=1.4)
    item('caption', tb + 0.5, t1, text='EARLY CALL · THE BALL IS AWAY · MISMATCH GONE')

    # summary + outro
    t0 = seg(91)[0]
    cut['outro'] = r3(S(92) - 0.35)
    t1 = cut['outro']
    clip('12-sum', t0, t1, 'g4b', [(t0, DUR['g4b']), (t1, DUR['g4b'])], same(CAM_SUM, t0, t1, 0.96), markers(t0, t1))
    item('summary', t0 + 0.1, t1 + 0.4, heading='MISMATCH DEFENSE', items=[
        {'text': 'RECOGNIZE THE REAL THREAT', 'at': r3(W(91, 'Recognize') - 0.1)}, {'text': 'COMMUNICATE EARLY', 'at': r3(W(91, 'Communicate') - 0.1)},
        {'text': 'EXCHANGE AT THE RIGHT MOMENT', 'at': r3(W(91, 'Exchange') - 0.1)}, {'text': 'PROTECT THE IMMEDIATE PASS', 'at': r3(W(91, 'Protect') - 0.1)},
        {'text': 'STAY BALANCED', 'at': r3(W(91, 'Stay') - 0.1)}, {'text': 'ADAPT TO THE OFFENSE', 'at': r3(W(91, 'adapt') - 0.1)}])
    clip('12-end', t1, END, 'g4b', [(t1, DUR['g4b']), (END, DUR['g4b'])], [key(t1, CAM_MAIN), key(END, CAM_MAIN)])
    item('outro', t1, END, line1='E2A LEARN', line2='MORE THAN A GAME')

    chs = [cut['ch%d' % n] for n in range(1, NCH + 1)]
    for n in range(1, NCH + 1):
        item('tag', S(FIRST[n - 1]) + 1.0, (chs[n] if n < NCH else cut['outro']) - 0.1, n=n, title=CHAPTERS[n - 1])
    item('legend2', S(0) + 0.3, cut['ch12'], off='OFFENSE 1–5', **{'def': 'DEFENSE X1–X5 · MAN-TO-MAN'})
    item('bug', S(0), cut['outro'])
    item('progress', S(0), cut['outro'], marks=[r3(c) for c in chs], end=r3(cut['outro']))

    ep = {'id': 'e2al-060-scram-switch-mismatch-defense', 'title': 'E2A LEARN 060 - The Scram Switch and Mismatch Defense', 'fps': 30, 'voice': voice,
          'tail': r3(END - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in words], 'noSubtitles': True,
          'shots': sorted(shots, key=lambda s: float(s['at'])), 'plays': {k: PL[k] for k in sorted({s['play'] for s in shots})}}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    chapters = [{'n': 0, 'title': 'Introduction', 'start': 0.0}] + [{'n': n, 'title': CHAPTERS[n - 1], 'start': r3(chs[n - 1])} for n in range(1, NCH + 1)]
    meta = {'duration': END, 'cuts': {k: r3(v) for k, v in cut.items()}, 'chapters': chapters, 'speeds': SPEEDS,
            'cams': {'MAIN': CAM_MAIN, 'R': CAM_R, 'L': CAM_L, 'TOP': CAM_TOP, 'BLK': CAM_BLK, 'SUM': CAM_SUM}}
    return {'episode': ep, 'learn': learn}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'e2al060.fit.words.json'))
    ap.add_argument('--voice', default='e2al060/voice.wav')
    ap.add_argument('--music')
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print('duration', meta['duration'], '| chapters', [c['start'] for c in meta['chapters']])
    for x in LAG:
        print('LAG', x)
