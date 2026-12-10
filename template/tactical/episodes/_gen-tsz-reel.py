#!/usr/bin/env python3
"""E2A BASKETBALL - TRIPLE SCREEN ZONE OVERLOAD ("Three Screens. One Defender.") 9:16 reel, 1080x1920, 30 fps.
Owner brief 2026-12-08 11:46Z. Reference = third-party diagram video, ANALYSED ONLY (nothing reused).

AUDIO FIRST (owner rule): ONE continuous Nathaniel take (tactical/episodes/tsz/_voice-tsz.py), never cut, never moved,
no inserted silence, no time stretch. Every cut, remap, label and effect is placed from the Scribe word timings of that take;
only the PLAY speed adapts (0.3-1.3x, holds and short tactical rewinds allowed).

Plays (tactical/specs/_gen-tsz.py; tools/tsz_validate.py 73/73; scripts/test-play.mts 80/80): tsz-shoot / tsz-kick / tsz-cut,
identical up to marks.decide = ZONE_OVERLOAD_DECISION_STATE (all three reads start from the same frame).
Court: basket at the TOP, ball starts LEFT, overload RIGHT (orbit yaw 0; the play generator mirrors x once).

Graphic grammar (one protagonist effect per moment):
  offence move = yellow continuous decaying trail (yel)      defence move = red dashed decaying trail (dred)
  pass = white dashed floor line under the flight (passDash) previous position = prevMarks rings + arrows
  defensive structure = zoneLinks (connected 2-1-2)         SEQUENTIAL SCREEN IMPACT = sim(): flat floor T aimed at the
  screened defender + red lite ring on him at contact + SCREEN n pin  2v1 = covHull of [O3, O2, X3] (real positions, every
  frame) + "2 vs 1" counter only at the reveal              X3 dilemma = two red dashed covLinks X3-O3 / X3-O2
  rewinds between reads (REWIND tag + negative remap)        comparison = one decision frame, three drawn options

  python3 tactical/episodes/_gen-tsz-reel.py --out props.json [--voice tsz/mix.final.wav] [--nosubs] [--nographics]
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'tsz-{k}.json'))) for k in ('shoot', 'kick', 'cut')}
MS, MK, MC = PL['shoot']['marks'], PL['kick']['marks'], PL['cut']['marks']
DEC = MS['decide']
GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'
TITLE_Y, CHIP_Y, SUB_Y = 190, 330, 1610
WORDS = os.path.join(D, 'tsz', 'tsz.words.json')

LINES = [('hook', 'Three screens. One defender. Who do you stop?'),
         ('setup', 'One passes to three, while two and four exchange positions.'),
         ('scr12', 'Now, one and four screen both top defenders.'),
         ('use', 'Three uses both screens to attack the opposite side.'),
         ('scr3', 'At the same time, five screens the middle defender.'),
         ('low', 'Now the low defender has two threats.'),
         ('r1', 'If he stays with the corner, take the shot.'),
         ('r2', 'If he steps up, draw him in and find the corner.'),
         ('r3', 'If the baseline opens up, hit the cutter.'),
         ('sum', 'Three screens. Three options.'),
         ('ask', 'How would you guard it?'),
         ('close', 'Follow for more European basketball.')]
# natural sense units (never split a grammatical group to sync a graphic)
GROUPS = {'hook': [2, 2, 4], 'setup': [4, 6], 'scr12': [4, 4], 'use': [4, 5], 'scr3': [4, 5], 'low': [4, 3], 'r1': [5, 4],
          'r2': [3, 4, 4], 'r3': [5, 3], 'sum': [2, 2], 'ask': [5], 'close': [3, 2]}
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']


def pos(play, pid, t):
    w = PL[play]['tracks'][pid]
    t = max(0.0, min(PL[play]['duration'], t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def facing(play, a, b, t):
    p, q = pos(play, a, t), pos(play, b, t)
    return r3(math.atan2(q[1] - p[1], q[0] - p[0]))


def inv(remap, pt):
    """first shot time at which the remap reaches play time pt (forward segments only)"""
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    assert pt > remap[-1][1], ('play time before the shot', pt, remap)
    return remap[-1][0] + 0.05


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def speeds(remap, lo=0.3, hi=1.3, tag='', allow_rewind=False):
    out = []
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        sp = (pb - pa) / (b - a)
        if sp < 0 and allow_rewind:
            out.append(round(sp, 2)); continue
        assert sp == 0 or lo - 1e-6 <= sp <= hi + 1e-6, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def line_words(words):
    res, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words), (i, len(words))
    return res


sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6)]
ASPECT = 1080 / 1920
SAFE = (0.05, 0.05, 0.17, 0.21)          # left, right, top (titles / labels), bottom (subtitle band)


def pts_at(play, ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(play, i, pt))
    return out + list(extra)


def tmc(play, rm, t0, t1, ids_fn, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), widen_only=True, dmin=6.0,
        max_speed=1.8, max_zoom=0.14):
    """E2A TACTICAL MASTER CAMERA V3 (Box Elevator V3, scripts/tactical_framing.py): keys solved from the projected bodies
    of the required players now and `look` seconds ahead, damped (no breathing)."""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            ids, extra = ids_fn(pt + la)
            P += pts_at(play, ids, min(PL[play]['duration'], pt + la), extra)
        samples.append((round(lt, 3), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, z=0.6)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=widen_only)


def still(play, pt_list, ids, yaw, pitch, fov=50, safe=SAFE, extra=(), d=1.0):
    P = []
    for t_ in pt_list:
        P += pts_at(play, ids, t_)
    rig = {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=6.0, z=0.6)}
    return rig


# ------------------------------------------------------------------------------------------------------------ graphics
def dred(p, t0, t1, fr, to, decay=0.9):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': RED, 'dashed': True, 'trail': True, 'width': 0.1,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def yel(p, t0, t1, fr, to, decay=1.0, width=0.13):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': GOLD, 'dashed': False, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def lring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def pring(p, fr, to, color=RED, size=1.0):
    return {'type': 'ring', 'player': p, 'pulse': True, 'size': size, 'color': color, 'from': r3(fr), 'to': r3(to)}


def lab(text, fr, to, size=56, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def title(lines, gold, fr, to, y=TITLE_Y, size=104, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


def pin(p, text, fr, to, tone='gold', size=34):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': -34}


def links(fr, to, op=0.75):
    return {'type': 'zoneLinks', 'chains': [['X1', 'X2'], ['X4', 'X5', 'X3']], 'links2': [['X1', 'X5'], ['X2', 'X5']], 'color': RED,
            'width': 0.07, 'opacity': op, 'nodes': False, 'from': r3(fr), 'to': r3(to)}


def pdash(src, dst, t0, t1, fr, to):
    return {'type': 'passDash', 'src': src, 'dst': dst, 't0': r3(t0), 't1': r3(t1), 'hold': 0.25, 'color': WHITE, 'from': r3(fr), 'to': r3(to)}


def prev(ids, at, t1, fr, to):
    return {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'from': r3(fr), 'to': r3(to)}


def dil(fr, to):              # X3 dilemma: two red dashed lines that follow the real players
    return [{'type': 'covLink', 'a': 'X3', 'b': 'O3', 'color': RED, 'from': r3(fr), 'to': r3(to)},
            {'type': 'covLink', 'a': 'X3', 'b': 'O2', 'color': RED, 'from': r3(fr + 0.12), 'to': r3(to)}]


def two_v_one(fr, to, base):  # dynamic 2v1 area = hull of the two threats + the low defender, recomputed every frame
    return {'type': 'covHull', 'ids': ['O3', 'O2', 'X3'], 'base': r3(base), 'color': GOLD, 'from': r3(fr), 'to': r3(to)}


def sim(play, n, screener, defender, set_t, bump_t, rm, fr, to, label=None):
    """SEQUENTIAL SCREEN IMPACT SYSTEM (reusable composition): floor-anchored flat screen T aimed at the screened defender
    (appears when the screener is SET), a red lite ring on the defender from 0.25 s before contact, a SCREEN n pin."""
    t_set, t_b = inv(rm, set_t) if set_t >= rm[0][1] else fr, inv(rm, bump_t)
    f = facing(play, screener, defender, bump_t)
    ov = [{'type': 'screen', 'player': screener, 'n': n, 'facing': f, 'flat': True, 'from': r3(max(fr, t_set - 0.1)), 'to': r3(to)},
          lring(defender, max(fr, t_b - 0.25), min(to, t_b + 0.9), RED)]
    scr = [pin(screener, label or f'SCREEN {n}', max(fr, t_set - 0.05), to)]
    return ov, scr, t_b


def build(words, voice, nosubs=False):
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    ws = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('close') + 1.45)
    cuts = {'hook1': 0.0, 'hook2': r3(we('hook', 1) + 0.12), 'setup': r3(s0('setup') - 0.16), 'scr12': r3(s0('scr12') - 0.1),
            'use': r3(s0('use') - 0.1), 'scr3': r3(s0('scr3') - 0.12), 'low': r3(s0('low') - 0.1), 'r1': r3(e0('low') + 0.05),
            'r2': r3(e0('r1') + 0.05), 'r3': r3(s0('r3') + 0.5), 'cmp': r3(ws('sum', 3) - 0.1), 'ask': r3(s0('ask') - 0.1),
            'close': r3(s0('close') - 0.08)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(ws(k, i) - cuts[sh])
    shots, SP, REQ = [], {}, {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.3, hi=1.3, rewind=False, **extra):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': []})

    # ---------------------------------------------------------------- 01 HOOK "Three screens." - the play IN MOTION, three screens lit at once
    d = dur['hook1']
    p0 = MS['bump3'] + 0.05 - d * 1.25
    rm = [[0, p0], [d, MS['bump3'] + 0.05]]
    cam = tmc('shoot', rm, 0.0, d, lambda pt: (['O1', 'O3', 'O4', 'O5', 'X1', 'X2', 'X5', 'X3'], []), 0, 40, fov=50,
              safe=(0.05, 0.05, 0.25, 0.12), dmin=6.5)
    ov, sc = [], []
    for n, (s_, d_, st, bt) in enumerate([('O1', 'X1', MS['scr1Set'], MS['bump1']), ('O4', 'X2', MS['scr2Set'], MS['bump2']),
                                          ('O5', 'X5', MS['scr3Set'], MS['bump3'])], 1):
        f = facing('shoot', s_, d_, bt)
        ov.append({'type': 'screen', 'player': s_, 'n': n, 'facing': f, 'flat': True, 'from': r3(0.0 + 0.12 * (n - 1)), 'to': r3(d)})
        sc.append(pin(s_, str(n), 0.12 * (n - 1), d, 'gold', 40))
    add('hook1', '01 HOOK: THREE SCREENS (play in motion, the three screens lit in sequence)', 'shoot', rm, cam,
        ov + [yel('O3', MS['o3go'], MS['decide'], 0.0, d, 1.0)],
        sc + [title(['THREE SCREENS.'], [0], -0.3, d, size=112, noOut=True)], lo=0.0)
    # ---------------------------------------------------------------- 02 HOOK "One defender. Who do you stop?" match cut to the decision state, freeze
    d = dur['hook2']
    t_who = L('hook', 4, 'hook2')
    rm = [[0, DEC - 0.3], [min(t_who - 0.05, 0.55), DEC], [d, DEC]]
    o2c = pos('shoot', 'O2', DEC)
    camH = tmc('shoot', rm, 0.0, d, lambda pt: (['O3', 'O2', 'X3', 'X2', 'O5'], RIM3[:1]), 0, 40, fov=48, safe=(0.06, 0.06, 0.25, 0.14))
    add('hook2', '02 HOOK: ONE DEFENDER (X3) -> WHO DO YOU STOP? (freeze on the decision state)', 'shoot', rm, camH,
        [pring('X3', 0.0, d, RED, 1.1)] + dil(t_who - 0.05, d) + [two_v_one(t_who + 0.1, d, DEC)],
        [title(['ONE DEFENDER.'], [0], 0.0, t_who - 0.02, size=112),
         title(['WHO DO YOU', 'STOP?'], [1], t_who - 0.02, d + 0.1, size=112, noOut=True),
         {'type': 'freeze', 'label': 'PAUSE', 'from': r3(t_who - 0.05), 'to': r3(d)}], lo=0.0)
    # ---------------------------------------------------------------- 03 SETUP: rewind to the start, 1 -> 3, 2 and 4 exchange, the zone shifts
    d = dur['setup']
    rw = 0.42
    t_ex = L('setup', 4, 'setup')                 # "while"
    p_end = 2.55
    rm = [[0, DEC], [rw, 0.0], [rw + 0.25, 0.0], [d, p_end]]
    cam_all = still('shoot', [0.0, 1.2, 2.5], ALL, 0, 36, fov=52)
    cam = [key(0, camH[-1]['rig']), key(rw, cam_all, 'inOut'), key(d, cam_all)]
    t_c1 = inv(rm, MS['catch1'])
    add('setup', '03 SETUP: REWIND, O1 -> O3, O2/O4 exchange, the 2-1-2 shifts (previous positions)', 'shoot', rm, cam,
        [links(rw, d, 0.6), pdash('O1', 'O3', MS['pass1'], MS['catch1'], rw, d),
         prev(DEF, MS['pass1'], p_end + 0.5, t_c1 - 0.1, d),
         yel('O2', MS['catch1'] - 0.2, MS['o2corner'], t_ex - 0.2, d, 1.2), yel('O4', MS['catch1'] - 0.2, MS['o2corner'], t_ex - 0.2, d, 1.2)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('1 → 3', rw + 0.1, t_ex - 0.1, 64), lab('2 & 4 EXCHANGE', t_ex - 0.1, d, 56)], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 04 SCREENS 1 + 2 (O1 on X1, O4 on X2)
    d = dur['scr12']
    p_e = MS['o3go'] + 0.05
    rm = [[0, p_end], [d, p_e]]
    t_one, t_four = L('scr12', 2, 'scr12'), L('scr12', 4, 'scr12')
    ov1, sc1, _ = sim('shoot', 1, 'O1', 'X1', MS['scr1Set'], MS['bump1'], rm, max(0.0, t_one - 0.1), d)
    ov2, sc2, _ = sim('shoot', 2, 'O4', 'X2', MS['scr2Set'], MS['bump2'], rm, max(0.0, t_four - 0.1), d)
    ov1 = ov1[:1] + [lring('X1', t_one, d, RED)]
    ov2 = ov2[:1] + [lring('X2', t_four, d, RED)]
    cam = [key(0, cam_all), key(d, cam_all)]
    add('scr12', '04 SCREENS 1 + 2: O1 on X1, O4 on X2 (both top defenders)', 'shoot', rm, cam,
        [links(0.0, d, 0.45), yel('O1', MS['catch1'], MS['scr1Set'], 0.0, d, 1.0, 0.11), yel('O4', MS['o2corner'] - 0.6, MS['scr2Set'], 0.0, d, 1.0, 0.11)]
        + ov1 + ov2,
        sc1 + sc2 + [lab('BOTH TOP DEFENDERS', L('scr12', 5, 'scr12') - 0.1, d, 54)], lo=0.0)
    # ---------------------------------------------------------------- 05 O3 uses both screens (slow motion), impact on X1 then X2
    d = dur['use']
    p_u = MS['use2'] + 0.15
    rm = [[0, p_e], [d, p_u]]
    ovA, scA, t_b1 = sim('shoot', 1, 'O1', 'X1', MS['scr1Set'], MS['bump1'], rm, 0.0, d)
    ovB, scB, t_b2 = sim('shoot', 2, 'O4', 'X2', MS['scr2Set'], MS['bump2'], rm, 0.0, d)
    camU = tmc('shoot', rm, 0.0, d, lambda pt: (['O3', 'O1', 'O4', 'X1', 'X2'], []), 0, 42, fov=50)
    add('use', '05 O3 USES BOTH SCREENS: left wing -> top -> right wing (slow motion, contact 1 then 2)', 'shoot', rm, camU,
        [yel('O3', MS['o3go'], MS['decide'], 0.0, d, 1.6)] + ovA + ovB + [dred('X1', MS['bump1'] - 0.3, MS['x1rec'], t_b1 - 0.2, d, 0.8),
                                                                            dred('X2', MS['bump2'] - 0.3, MS['x2rec'], t_b2 - 0.2, d, 0.8)],
        [lab('SCREEN 1', max(0.05, t_b1 - 0.5), t_b2 - 0.45, 60), lab('SCREEN 2', t_b2 - 0.45, d, 60)], lo=0.0)
    # ---------------------------------------------------------------- 06 "At the same time": replay from another angle, SCREEN 3 -> BLIND SCREEN on X5
    d = dur['scr3']
    rw = 0.3
    p_s0 = MS['scr3Set'] - 1.0
    p_s1 = MS['bump3'] + 0.55
    rm = [[0, p_u], [rw, p_s0], [d, p_s1]]
    t_five = L('scr3', 4, 'scr3')
    t_scr = L('scr3', 5, 'scr3')
    ov3, sc3, t_b3 = sim('shoot', 3, 'O5', 'X5', MS['scr3Set'], MS['bump3'], rm, rw, d, 'SCREEN 3')
    camR = [key(0, camU[-1]['rig'])] + tmc('shoot', rm, rw, d, lambda pt: (['O5', 'X5', 'O3', 'X3', 'X4', 'O2'], RIM3[:1]), -24, 42, fov=50)
    camR[1]['ease'] = 'inOut'
    add('scr3', '06 SAME TIME (replay, other angle): O5 blind screen on X5', 'shoot', rm, camR,
        [yel('O5', MS['scr3Set'] - 1.2, MS['scr3Set'], rw, d, 1.0, 0.11), dred('X5', MS['x5go'] - 0.2, MS['x5rec'], t_b3 - 0.3, d, 0.8)] + ov3,
        [{'type': 'rewind', 'label': 'SAME TIME', 'from': 0.0, 'to': r3(rw + 0.15)},
         pin('O5', 'SCREEN 3', max(rw, t_five - 0.1), t_b3 + 0.1), pin('O5', 'BLIND SCREEN', t_b3 + 0.1, d, 'gold'),
         lab('BLIND SCREEN', max(t_scr - 0.1, t_b3 - 0.2), d, 60)], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 07 REVEAL: back to the master angle, play to the decision, 2v1 on X3
    d = dur['low']
    t_low = L('low', 2, 'low')
    t_two = L('low', 5, 'low')
    rm = [[0, p_s1], [min(d - 0.3, t_two - 0.15), DEC], [d, DEC]]
    camL = tmc('shoot', rm, 0.0, d, lambda pt: (['O3', 'O2', 'X3', 'X2', 'X5', 'O5'], RIM3[:1]), 0, 40, fov=48,
               safe=(0.06, 0.06, 0.2, 0.18))
    camL[0]['ease'] = 'inOut'
    t_fz = inv(rm, DEC)
    add('low', '07 REVEAL: the low defender X3 has two threats (2v1 area, dilemma lines, 2 VS 1)', 'shoot', rm, camL,
        [pring('X3', t_low - 0.1, d, RED, 1.1), two_v_one(t_two - 0.1, d, DEC)] + dil(t_two, d),
        [lab('THE LOW DEFENDER', max(0.05, t_low - 0.15), t_two - 0.1, 56), lab('2 VS 1', t_two - 0.1, d, 76),
         {'type': 'freeze', 'label': 'PAUSE', 'from': r3(t_fz), 'to': r3(d)}], lo=0.0)
    # ---------------------------------------------------------------- 08 READ 1: X3 stays with the corner -> O3 takes the shot (long two)
    d = dur['r1']
    rm = [[0, DEC], [d, min(PL['shoot']['duration'] - 0.05, DEC + d * 1.0)]]
    t_rl, t_mk = inv(rm, MS['release']), inv(rm, MS['make'])
    t_stay = L('r1', 2, 'r1')
    camS = tmc('shoot', rm, 0.0, d, lambda pt: (['O3', 'X3', 'O2', 'X2'], RIM3), 0, 42, fov=48, safe=(0.13, 0.06, 0.2, 0.2))
    add('r1', '08 READ 1: X3 STAYS with the corner -> O3 SHOOTS (pull-up inside the arc = 2, shown only after the make)', 'shoot', rm, camS,
        [lring('X3', 0.0, t_rl + 0.3, RED), {'type': 'covLink', 'a': 'X3', 'b': 'O2', 'color': RED, 'from': 0.0, 'to': r3(t_rl)},
         lring('O3', 0.0, d), dred('X2', MS['decide'], MS['release'] + 0.3, 0.2, d, 0.8),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [lab('READ 1 · HE STAYS', 0.0, L('r1', 6, 'r1') - 0.1, 56), lab('SHOOT', L('r1', 6, 'r1') - 0.1, d, 72),
         {'type': 'score', 'text': '+2', 'size': 120, 'y': 1300, 'from': r3(t_mk + 0.12), 'to': r3(d)}], lo=0.0)
    # ---------------------------------------------------------------- 09 READ 2: rewind, X3 steps up -> draw him in -> kick to O2 in the corner
    d = dur['r2']
    rw = 0.25
    p_r2e = min(PL['kick']['duration'] - 0.05, MK['make'] + 0.65)
    rm = [[0, PL['shoot']['marks']['make'] + 0.2], [rw, DEC], [d, p_r2e]]
    t_pa, t_ca, t_mk = inv(rm, MK['pass']), inv(rm, MK['catch']), inv(rm, MK['make'])
    camK = [key(0, camS[-1]['rig'])] + tmc('kick', rm, rw, d, lambda pt: (['O3', 'X3', 'O2'] + (['X2'] if pt < MK['pass'] else []), RIM3[:2]),
                                           0, 42, fov=48, look=(0.0, 0.4, 0.8), safe=(0.13, 0.06, 0.2, 0.2))
    camK[1]['ease'] = 'inOut'
    REQ['r2'] = [{'ids': ['O3', 'X3', 'O2'], 'rim': True, 'from': rw}]
    add('r2', '09 READ 2: X3 STEPS UP -> O3 draws him in -> KICK to the corner, O2 three', 'kick', rm, camK,
        [lring('X3', rw, t_ca, RED), dred('X3', DEC, MK['x3late'], rw, d, 0.9), yel('O3', DEC, MK['pass'], rw, t_ca, 0.8),
         pdash('O3', 'O2', MK['pass'], MK['catch'], rw, d), lring('O2', t_pa - 0.2, d),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('READ 2 · HE STEPS UP', rw, L('r2', 8, 'r2') - 0.15, 56), lab('KICK', L('r2', 8, 'r2') - 0.15, d, 72),
         {'type': 'score', 'text': '+3', 'size': 120, 'y': 1300, 'from': r3(t_mk + 0.12), 'to': r3(d)}], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 10 READ 3: rewind, X3 jumps out -> O2 baseline cut -> bounce pass -> layup
    d = dur['r3']
    rw = 0.25
    p_r3e = min(PL['cut']['duration'] - 0.05, MC['make'] + 0.7)
    rm = [[0, p_r2e], [rw, DEC], [d, p_r3e]]
    t_pa, t_ca, t_mk = inv(rm, MC['pass']), inv(rm, MC['catch']), inv(rm, MC['make'])
    camC = [key(0, camK[-1]['rig'])] + tmc('cut', rm, rw, d, lambda pt: (['O2', 'O3', 'X3', 'X4', 'X5'], RIM3), 0, 42, fov=48,
                                           look=(0.0, 0.4, 0.8))
    camC[1]['ease'] = 'inOut'
    REQ['r3'] = [{'ids': ['O2', 'O3', 'X3', 'X4'], 'rim': True, 'from': rw}]
    add('r3', '10 READ 3: X3 jumps out, the baseline opens -> O2 CUTS, bounce pass, layup (E2A adaptation)', 'cut', rm, camC,
        [dred('X3', DEC, MC['x3late'], rw, d, 0.9), yel('O2', MC['cut'], MC['catch'] + 0.3, rw, t_mk, 1.0),
         pdash('O3', 'O2', MC['pass'], MC['catch'], rw, d), dred('X4', MC['pass'] - 0.2, MC['make'], t_pa - 0.2, d, 0.8),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.8, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('READ 3 · BASELINE OPENS', rw, max(rw + 0.6, L('r3', 5, 'r3') - 0.15), 54), lab('CUT', max(rw + 0.6, L('r3', 5, 'r3') - 0.15), d, 72),
         {'type': 'score', 'text': '+2', 'size': 120, 'y': 1300, 'from': r3(t_mk + 0.12), 'to': r3(d)}], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 11 COMPARISON: one decision frame, three options drawn (SHOOT / KICK / CUT)
    d = dur['cmp'] + dur['ask']
    pS = pos('shoot', 'O3', DEC)
    o2k = pos('kick', 'O2', MK['catch'])
    cut_pts = [r3v for r3v in (pos('cut', 'O2', t) for t in [DEC + 0.05 + i * (MC['catch'] - DEC - 0.05) / 14 for i in range(15)])]
    shoot_pts = [[pS[0] + (0 - pS[0]) * u, pS[1] + (1.575 - pS[1]) * u] for u in [i / 14 * 0.82 for i in range(15)]]
    kick_pts = [[pS[0] + (o2k[0] - pS[0]) * u, pS[1] + (o2k[1] - pS[1]) * u] for u in [0.12 + i / 14 * 0.78 for i in range(15)]]
    camT = still('shoot', [DEC], ['O3', 'O2', 'X3', 'X2', 'O5', 'X5'], 0, 40, fov=48, extra=RIM3[:1], safe=(0.06, 0.06, 0.24, 0.2))
    rm = [[0, DEC], [d, DEC]]
    t_o = L('sum', 2, 'cmp')
    opts = []
    for k, (txt, pts, col) in enumerate([('SHOOT', shoot_pts, GOLD), ('KICK', kick_pts, WHITE), ('CUT', cut_pts, GOLD)]):
        fr = max(0.0, 0.05 + 0.32 * k)
        opts.append({'type': 'route', 'player': 'O3' if k < 2 else 'O2', 't0': 0, 't1': 0, 'pts': [[r3(a), r3(b)] for a, b in pts],
                     'color': col, 'dashed': k == 1, 'width': 0.12, 'draw': 0.35, 'label': txt, 'labelYaw': 0, 'labelSize': 1.1,
                     'from': r3(fr), 'to': r3(d)})
    t_ask = r3(cuts['ask'] - cuts['cmp'])
    shots_cmp_scr = [lab('SHOOT · KICK · CUT', 0.05, t_ask, 60),
                     title(['HOW WOULD YOU', 'GUARD IT?'], [1], t_ask, d, size=104)]
    cuts_cmp = cuts['cmp']
    SP['cmp'] = speeds(rm, 0.0, 1.3, 'cmp')
    shots.append({'id': 'cmp', 'name': '11 COMPARISON on the shared decision state: SHOOT / KICK / CUT -> HOW WOULD YOU GUARD IT?',
                  'at': r3(cuts_cmp), 'play': 'shoot', 'remap': rm, 'camera': [key(0, camT), key(d, camT)],
                  'ov3': opts + [pring('X3', 0.0, d, RED, 1.1)], 'screen': shots_cmp_scr, 'sfx': []})
    # ---------------------------------------------------------------- 12 CLOSE: CTA over the decision frame, then the 2026 logo
    d = dur['close']
    add('close', '12 CLOSE: FOLLOW FOR MORE EUROPEAN BASKETBALL + E2A logo', 'shoot', [[0, DEC], [d, DEC]], [key(0, camT), key(d, camT)],
        [], [{'type': 'scrim', 'opacity': 0.82, 'from': 0.0, 'to': r3(d)},
             title(['THREE SCREENS.', 'ONE DEFENDER.'], [1], 0.0, d, y=520, size=96),
             lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', 0.05, d, 44, 'white', 940),
             {'type': 'logo', 'big': True, 'y': 1120, 'from': r3(max(0.0, e0('close') - cuts['close'] - 0.3)), 'to': r3(d)}], lo=0.0)

    groups = [n for k, _ in LINES for n in GROUPS[k]]
    assert sum(groups) == len(words), (sum(groups), len(words))
    hide = [[0.0, r3(cuts['setup'])], [r3(cuts['cmp']), t_end]]
    plays = {f'{k}': json.loads(json.dumps(PL[k])) for k in PL}
    for s in shots:
        s['play'] = s['play']
    ep = {'id': 'e2a-triple-screen-zone-overload', 'title': 'TRIPLE SCREEN ZONE OVERLOAD', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('close')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': ['screens.', 'defender.', 'three,', 'exchange', 'screen', 'both', 'opposite', 'five', 'blind', 'middle', 'two', 'threats.',
                       'stays', 'shot.', 'steps', 'corner.', 'baseline', 'cutter.', 'options.'],
          'gradeBottom': 0.14, 'shots': shots, 'plays': plays}
    if nosubs:
        ep['noSubtitles'] = True
    return {'episode': ep}, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SP, 'req': REQ}


def build_hookb(words, voice, dur=3.6):
    """HOOK B (knowledge gap) "Want to break a zone? Make one defender guard two players." from the same take (its last line,
    one natural segment, tsz/_voice-tsz.py --part hookb). Used for the hook preview B and the trial reel opening."""
    ws = lambda i: words[i]['start']
    t_make = ws(5)
    shots = []
    # B1: the 2-1-2 zone, connected (red structure), ball at the top
    d1 = r3(t_make - 0.1)
    rm = [[0, 0.0], [d1, min(0.55, d1 * 0.5)]]
    cam_all = still('shoot', [0.0, 0.6], ALL, 0, 36, fov=52)
    shots.append({'id': 'hb1', 'name': 'HOOK B1: WANT TO BREAK A ZONE? (the 2-1-2, connected)', 'at': 0.0, 'play': 'shoot',
                  'remap': rm, 'camera': [key(0, cam_all), key(d1, cam_all)], 'ov3': [links(0.0, d1, 0.9)],
                  'screen': [title(['WANT TO BREAK', 'A ZONE?'], [1], -0.3, d1, size=108, noOut=True)], 'sfx': []})
    # B2: match cut to the decision state: one defender (X3), two players (O3 + O2)
    d2 = r3(dur - d1)
    t_two = r3(ws(9) - d1)
    rm = [[0, DEC - 0.35], [min(d2 - 0.2, t_two), DEC], [d2, DEC]]
    camH = tmc('shoot', rm, 0.0, d2, lambda pt: (['O3', 'O2', 'X3', 'X2', 'O5'], RIM3[:1]), 0, 40, fov=48, safe=(0.06, 0.06, 0.25, 0.14))
    shots.append({'id': 'hb2', 'name': 'HOOK B2: ONE DEFENDER GUARDS TWO (2v1 on X3)', 'at': d1, 'play': 'shoot',
                  'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': camH,
                  'ov3': [pring('X3', 0.0, d2, RED, 1.1)] + dil(max(0.1, t_two - 0.35), d2) + [two_v_one(t_two - 0.1, d2, DEC)],
                  'screen': [title(['ONE DEFENDER.', 'TWO PLAYERS.'], [1], 0.05, d2, size=104, noOut=True)], 'sfx': []})
    ep = {'id': 'e2a-tsz-hook-b', 'title': 'TRIPLE SCREEN ZONE OVERLOAD hook B', 'fps': 30, 'voice': voice, 'tail': r3(dur - words[-1]['end']),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33', 'words': words, 'subtitleGroups': [5, 6],
          'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True, 'subtitleY': SUB_Y, 'subtitleSize': 46,
          'subtitleHide': [[0.0, dur]], 'keywords': ['zone?', 'defender', 'two'], 'gradeBottom': 0.14, 'shots': shots,
          'plays': {k: json.loads(json.dumps(PL[k])) for k in PL}}
    return {'episode': ep}, {'duration': dur, 'cuts': {'hb1': 0.0, 'hb2': d1}}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='tsz/mix.final.wav')
    ap.add_argument('--words', default=WORDS)
    ap.add_argument('--nosubs', action='store_true'); ap.add_argument('--nographics', action='store_true')
    ap.add_argument('--hook', choices=['A', 'B'], default='A', help='B = hook B opening only (preview / trial head)')
    a = ap.parse_args()
    if a.hook == 'B':
        props, meta = build_hookb(json.load(open(os.path.join(D, 'tsz', 'tsz-hookb.words.json'))), a.voice)
    else:
        props, meta = build(json.load(open(a.words)), a.voice, a.nosubs)
    if a.nographics:
        for s in props['episode']['shots']:
            s['ov3'], s['screen'] = [], []
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
