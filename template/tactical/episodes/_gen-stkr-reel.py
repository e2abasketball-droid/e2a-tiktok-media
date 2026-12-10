#!/usr/bin/env python3
"""E2A BASKETBALL - STACK PICK-AND-ROLL REMASTERED ("Protect the rim or guard the three?") 9:16 reel, 1080x1920, 30 fps.
Owner brief 2026-12-09 15:17Z. The 16 Nov original (branch akohki: _gen-stack.py, episodes/_gen-stack*.py, master
media/manual/stack-pick-and-roll-2026-11-16.mp4) stays untouched; this is a new, independent production.

AUDIO FIRST (owner rule): ONE continuous Nathaniel take (episodes/stkr/_voice-stkr.py), never cut, never moved, no inserted
silence, no time stretch. Every cut, remap, label and effect is placed from the word timings of that take
(episodes/stkr/_align-stkr.py); only the PLAY speed adapts (0.1-1.0x slow motion, holds, one tactical rewind).

Plays (tactical/specs/_gen-stack-r.py; tools/stkr_validate.py 55/55): stkr-three / stkr-roll, 3 v 3, identical up to
marks.decide = STACK_PNR_DECISION_STATE (both reads start from the same frame).
Court: basket at the TOP, O1 turns the corner to the picture LEFT, O2 lifts to the picture RIGHT (original direction).

Graphic grammar (one protagonist effect per moment):
  offence move = yellow continuous decaying trail       defence move = red dashed decaying trail
  pass = white dashed floor line under the real flight   screen = short flat floor bar aimed at the screened defender
  threat = thin green ring; free space = translucent green (opacity from the REAL nearest-defender distance)
  previous position = semi-transparent ring + dashed red trail     dilemma = two DOTTED responsibility lines (dualThreat)
  stack alignment = dashed gold stackLine (temporary)

  python3 tactical/episodes/_gen-stkr-reel.py --out props.json [--voice stkr/mix.final.wav] [--cam A|B|C] [--hook A|B|C]
          [--nosubs] [--req-out req.json]
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'stkr-{k}.json'))) for k in ('three', 'roll')}
MA, MB = PL['three']['marks'], PL['roll']['marks']
DEC = MA['decide']
GOLD, WHITE, RED, GREEN = '#C9A24D', '#FFFFFF', '#E5483A', '#3DDC84'
TITLE_Y, CHIP_Y, SUB_Y = 190, 330, 1610
ALL = ['O1', 'O2', 'O5', 'X1', 'X2', 'X5']
WORDS = os.path.join(D, 'stkr', 'stkr.words.json')
CAMS = {'A': (-10, 58, 50), 'B': (-6, 46, 48), 'C': (0, 34, 48)}       # yaw, pitch (from straight down), fov

LINES = [('hook', 'Protect the rim, or guard the three? This pick-and-roll makes you choose.'),
         ('stack', "That's the stack pick-and-roll: a shooter stacked right behind the screener."),
         ('screen', 'The screen slows the ball defender.'),
         ('roll', 'The big rolls to the rim, while the shooter opens up.'),
         ('watch', "Now watch the shooter's defender."),
         ('r1', 'If he helps on the roll, find the open shooter.'),
         ('r2', 'If he stays home, hit the big before the defence recovers.'),
         ('sum', 'One screen. Two threats.'),
         ('ask', 'How would you guard it?'),
         ('close', 'Follow for more European basketball.')]
# natural sense units (never split a grammatical group to sync a graphic)
GROUPS = {'hook': [3, 4, 5], 'stack': [4, 3, 4], 'screen': [6], 'roll': [6, 5], 'watch': [5], 'r1': [6, 4], 'r2': [4, 3, 4],
          'sum': [2, 2], 'ask': [5], 'close': [3, 2]}
HOOKS = {'B': ('hookb', 'Want to punish help defence? Run this pick-and-roll.'),
         'C': ('hookc', "The most dangerous player in this pick-and-roll isn't the one with the ball.")}
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}

sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6), (0.0, 1.2, 3.95)]
ASPECT = 1080 / 1920
SAFE = (0.05, 0.12, 0.2, 0.22)          # left, right (IG/TikTok action rail), top (titles / labels), bottom (subtitles)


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


def speeds(remap, lo=0.1, hi=1.0, tag='', allow_rewind=False):
    out = []
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        sp = (pb - pa) / (b - a)
        if sp < 0 and allow_rewind:
            out.append(round(sp, 2)); continue
        assert sp == 0 or lo - 1e-6 <= sp <= hi + 1e-6, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words), (i, len(words))
    return res


def pts_at(play, ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(play, i, pt))
    return out + list(extra)


def tmc(play, rm, t0, t1, ids_fn, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), widen_only=True, dmin=6.0,
        max_speed=1.6, max_zoom=0.12):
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


def still(play, pt_list, ids, yaw, pitch, fov=50, safe=SAFE, extra=()):
    P = []
    for t_ in pt_list:
        P += pts_at(play, ids, t_)
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=6.0, z=0.6)}


# ------------------------------------------------------------------------------------------------------------ graphics
def dred(p, t0, t1, fr, to, decay=0.9):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': RED, 'dashed': True, 'trail': True, 'width': 0.09,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def yel(p, t0, t1, fr, to, decay=1.0, width=0.11):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': GOLD, 'dashed': False, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def lring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def lab(text, fr, to, size=56, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def title(lines, gold, fr, to, y=TITLE_Y, size=104, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


def pin(p, text, fr, to, tone='gold', size=34):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': -34}


def pdash(src, dst, t0, t1, fr, to):
    return {'type': 'passDash', 'src': src, 'dst': dst, 't0': r3(t0), 't1': r3(t1), 'hold': 0.25, 'color': WHITE, 'from': r3(fr), 'to': r3(to)}


def prev(ids, at, t1, fr, to):
    return {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'from': r3(fr), 'to': r3(to)}


def dual(fr, to, at=None, resolve=None, resolve_at=None, prev_t=None, measure=False, zones=True, fin=None, fout=None):
    """E2A DYNAMIC DUAL THREAT SYSTEM (src/t3d/dualthreat3d.tsx): X2 between the roller (O5) and the shooter (O2)"""
    o = {'type': 'dualThreat', 'defender': 'X2', 'roller': 'O5', 'shooter': 'O2', 'others': ['X1', 'X5'], 'from': r3(fr), 'to': r3(to),
         'at': at or {'roller': 0.0, 'shooter': 0.25, 'def': 0.5, 'links': 0.65}, 'zones': zones}
    if resolve:
        o['resolve'] = resolve; o['resolveAt'] = r3(resolve_at)
    if prev_t is not None:
        o['prevT'] = r3(prev_t)
    if measure:
        o['measure'] = True
    if fin is not None:
        o['fin'] = fin
    if fout is not None:
        o['fout'] = fout             # 0 = continuous across a cut (no blink)
    return o


def stack_line(fr, to):
    return {'type': 'stackLine', 'a': 'O5', 'b': 'O2', 'c': 'O1', 'from': r3(fr), 'to': r3(to)}


def glow(fr, to):
    return {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(fr), 'to': r3(to)}


def score(text, fr, to):
    return {'type': 'score', 'text': text, 'size': 120, 'y': 1180, 'from': r3(fr), 'to': r3(to)}


def build(words, voice, cam='B', hook='A', hook_words=None):
    W = line_words(words, LINES)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    ws = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    YAW, PITCH, FOV = CAMS[cam]
    t_end = r3(e0('close') + 1.55)
    cuts = {'hook': 0.0, 'rw0': r3(we('hook', 11) - 0.3), 'stack': r3(s0('stack') - 0.12), 'screen': r3(s0('screen') - 0.14),
            'roll': r3(s0('roll') - 0.12), 'watch': r3(s0('watch') - 0.12), 'r1': r3(s0('r1') - 0.3)}
    # read A runs at 1.0x from the decision state until 0.45 s after the make (scoring visible), then the rewind
    cuts['r2'] = r3(cuts['r1'] + (MA['make'] + 0.32 - DEC))
    cuts['cmp'] = r3(s0('sum') - 0.12)
    cuts['cmpB'] = r3(ws('sum', 2) - 0.08)
    cuts['close'] = r3(s0('close') - 0.12)
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(ws(k, i) - cuts[sh])
    shots, SP, REQ = [], {}, {}

    def add(sid, name, play, rm, cam_, ov3, scr, lo=0.1, hi=1.0, rewind=False, req=None):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam_,
                      'ov3': ov3, 'screen': scr, 'sfx': []})
        if req:
            REQ[sid] = req

    # cameras: one master frame for the decision area (same frame for hook, roll, watch, reads, comparison: positions stay
    # recognisable), a wider one for the formation and the screen
    cam_dec = still('three', [DEC - 0.9, DEC, MA['catch'], MB['catch']], ALL, YAW, PITCH, FOV, extra=RIM3[:1])
    cam_set = still('three', [0.0, 1.8, 3.3], ALL, YAW, PITCH, FOV, extra=RIM3[:1])

    # ------------------------------------------------ HOOK: two threats inside ONE frame -> the dilemma -> match cut
    d = dur['hook']
    t_or, t_this, t_choose = L('hook', 3, 'hook'), L('hook', 7, 'hook'), L('hook', 11, 'hook')
    p0 = MA['roll'] - 0.1
    rm = [[0, p0], [t_choose + 0.05, DEC - 0.02], [d, DEC]]          # slow motion, micro-freeze on "choose."
    add('hook', '01 HOOK: roll (PROTECT THE RIM?) -> shooter (GUARD THE THREE?) -> X2 between both, one frame', 'three', rm,
        [key(0, cam_dec), key(d, cam_dec)],
        [dual(0.0, t_or, at={'roller': 0.0, 'shooter': 99, 'def': 99, 'links': 99}),
         dual(t_or, t_this - 0.05, at={'roller': 99, 'shooter': 0.0, 'def': 0.3, 'links': 99}),
         dual(t_this - 0.05, d, at={'roller': 0.0, 'shooter': 0.0, 'def': 0.0, 'links': 0.15}, zones=False)],
        [title(['PROTECT', 'THE RIM?'], [1], -0.6, t_or, size=118, noOut=True),
         title(['GUARD', 'THE THREE?'], [1], t_or, t_this - 0.05, size=118),
         title(['ONE DEFENDER.', 'YOU CHOOSE.'], [1], t_this - 0.05, d, size=104)], lo=0.0,
        req={'ids': ['O1', 'O2', 'O5', 'X2', 'X1', 'X5'], 'from': 0.0, 'to': d, 'rim': True})
    # ------------------------------------------------ MATCH CUT: fast tactical rewind to the formation
    d = dur['rw0']
    rm = [[0, DEC], [max(0.25, d - 0.12), 0.0], [d, 0.0]]
    add('rw0', '02 match cut: tactical rewind to the start', 'three', rm, [key(0, cam_dec), key(max(0.25, d - 0.12), cam_set, 'inOut'), key(d, cam_set)],
        [], [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(d)}], lo=0.0, rewind=True)
    # ------------------------------------------------ E2A DYNAMIC STACK FORMATION (4 states, players alive)
    d = dur['stack']
    p_s = 3.25
    rm = [[0, 0.0], [d, p_s]]
    t_stk, t_sh, t_sd = L('stack', 2, 'stack'), L('stack', 6, 'stack'), L('stack', 7, 'stack')
    camS = [key(0, cam_set), key(d, cam_set)]
    add('stack', '03 DYNAMIC STACK FORMATION: BALL HANDLER -> SCREENER -> SHOOTER -> stack line', 'three', rm, camS,
        [lring('O1', 0.0, 0.95), lring('O5', 0.95, t_sh - 0.05), lring('O2', t_sh - 0.05, d), stack_line(t_sd - 0.05, d)],
        [pin('O1', 'BALL HANDLER', 0.0, 0.95), pin('O5', 'SCREENER', 0.95, t_sh - 0.05), pin('O2', 'SHOOTER', t_sh - 0.05, d),
         title(['STACK', 'PICK-AND-ROLL'], [1], t_stk - 0.05, d, size=96)], lo=0.0,
        req={'ids': ALL, 'from': 0.0, 'to': d})
    # ------------------------------------------------ SCREEN IMPACT V2: set -> X1 hits it -> detour (previous spot) -> clear
    d = dur['screen']
    p_u = MA['use'] + 0.08
    rm = [[0, p_s], [d, p_u]]
    t_set, t_b = inv(rm, MA['scrSet']), inv(rm, MA['bump'])
    camX = tmc('three', rm, 0.0, d, lambda pt: (ALL, []), YAW, PITCH, FOV)
    camX = [key(0, cam_set)] + camX[1:]
    add('screen', '04 SCREEN IMPACT: O5 sets on X1, X1 hits the screen, previous spot, detour; O1 turns the corner', 'three', rm, camX,
        [{'type': 'screen', 'player': 'O5', 'n': 1, 'facing': facing('three', 'O5', 'X1', MA['bump']), 'flat': True, 'from': r3(max(0, t_set - 0.1)), 'to': r3(d)},
         lring('X1', t_b - 0.3, d, RED), prev(['X1'], MA['bump'] - 0.35, MA['use'] + 0.3, t_b - 0.05, d),
         yel('O1', MA['o1go'], MA['use'] + 0.25, inv(rm, MA['o1go']) - 0.05, d, 1.0)],
        [pin('O5', 'SCREEN', max(0.0, t_set - 0.05), d)], lo=0.3,
        req={'ids': ALL, 'from': 0.0, 'to': d})
    # ------------------------------------------------ ROLL + LIFT at the same time (one frame, both threats appear together)
    d = dur['roll']
    p_r = DEC - 0.2
    rm = [[0, p_u], [d, p_r]]
    t_rim, t_sho = L('roll', 5, 'roll'), L('roll', 8, 'roll')
    camR = tmc('three', rm, 0.0, d, lambda pt: (ALL, RIM3[:1]), YAW, PITCH, FOV)
    camR = [k for k in camR[:-1] if k['at'] < d - 0.85] + [key(d - 0.6, cam_dec, 'inOut'), key(d, cam_dec)]   # settle on the master frame before the cut
    add('roll', '05 ROLL + LIFT simultaneous: two threats appear together', 'three', rm, camR,
        [yel('O5', MA['roll'], DEC + 0.3, 0.0, d, 1.2), yel('O2', MA['lift'], DEC + 0.3, 0.0, d, 1.2),
         dual(t_rim - 0.2, d, at={'roller': 0.0, 'shooter': t_sho - t_rim + 0.1, 'def': 99, 'links': 99}, fout=0)],
        [lab('TWO THREATS', t_sho - 0.1, d, 60)], lo=0.15,
        req={'ids': ALL, 'from': 0.0, 'to': d, 'rim': True})
    # ------------------------------------------------ THE DILEMMA: X2 between both (ultra slow, same frame, no cut on the decision)
    d = dur['watch']
    rm = [[0, p_r], [d, DEC]]
    add('watch', '06 DILEMMA: X2 red ring + two dotted responsibility lines (roller / shooter)', 'three', rm, [key(0, cam_dec), key(d, cam_dec)],
        [dual(0.0, d, at={'roller': -1.0, 'shooter': -1.0, 'def': 0.15, 'links': 0.4}, fin=0, fout=0)],
        [lab('ONE DEFENSIVE DECISION', 0.35, d, 56)], lo=0.05,
        req={'ids': ALL, 'from': 0.0, 'to': d, 'rim': True})
    # ------------------------------------------------ READ A: he helps -> responsibility transfer -> space -> pass -> three
    d = dur['r1']
    rm = [[0, DEC], [d, DEC + d]]
    t_find = L('r1', 6, 'r1')
    t_pa, t_ca, t_rl, t_mk = inv(rm, MA['pass']), inv(rm, MA['catch']), inv(rm, MA['release']), inv(rm, MA['make'])
    camA = tmc('three', rm, 0.0, d, lambda pt: (['O2', 'X2', 'O1', 'O5', 'X5'], RIM3), YAW, PITCH, FOV, widen_only=True)
    camA = [key(0, cam_dec)] + camA[1:]
    add('r1', '07 READ A: X2 HELPS (previous spot) -> shooter space -> pass window -> catch & shoot, rim in frame -> +3 after the make',
        'three', rm, camA,
        [dual(0.0, t_ca, at={'roller': -1.0, 'shooter': -1.0, 'def': -1.0, 'links': -1.0}, resolve='roll', resolve_at=0.12, prev_t=DEC, fin=0),
         dual(t_ca - 0.05, t_rl + 0.35, at={'roller': 99, 'shooter': 0.0, 'def': 99, 'links': 99}, measure=True),
         pdash('O1', 'O2', MA['pass'], MA['catch'], t_pa - 0.3, t_ca + 0.35),
         dred('X2', MA['x2close'], MA['release'], t_pa, t_rl + 0.3, 0.9)],
        [lab('HE HELPS', 0.05, t_find - 0.1, 60, 'red'), lab('FIND THE SHOOTER', t_find - 0.1, t_mk, 60), score('+3', t_mk + 0.1, d)], lo=1.0,
        req=[{'ids': ['O2', 'X2', 'O1', 'O5'], 'from': 0.0, 'to': t_ca, 'rim': True},
             {'ids': ['O2', 'X2'], 'from': t_ca, 'to': d, 'rim': True, 'ball': True}])
    # ------------------------------------------------ READ B: rewind to the SAME state -> he stays home -> roll -> bounce pass -> +2
    d = dur['r2']
    rw = 0.35
    p_b1 = min(PL['roll']['duration'] - 0.05, DEC + d - rw)
    rm = [[0, rm[-1][1]], [rw, DEC], [d, p_b1]]
    t_hit = L('r2', 4, 'r2')
    t_pa, t_ca, t_mk = inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['make'])
    camB = tmc('roll', rm, rw, d, lambda pt: (['O5', 'X5', 'O1', 'X2', 'O2'], RIM3), YAW, PITCH, FOV)
    camB = [key(0, camA[-1]['rig']), key(rw, cam_dec, 'inOut')] + [k for k in camB[1:] if k['at'] > rw + 0.05]
    add('r2', '08 READ B: rewind to the decision state -> X2 STAYS HOME -> roller lane -> bounce pass (touches the floor) -> layup -> +2',
        'roll', rm, camB,
        [dual(rw, t_ca + 0.2, at={'roller': 0.0, 'shooter': 0.0, 'def': 0.0, 'links': 0.0}, resolve='shooter', resolve_at=0.15, prev_t=DEC),
         yel('O5', DEC, MB['catch'] + 0.3, rw, d, 1.2), pdash('O1', 'O5', MB['pass'], MB['catch'], t_pa - 0.25, t_ca + 0.35),
         dred('X5', MB['x5back'], MB['release'], rw, d, 0.9)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('STAYS HOME', rw, t_hit - 0.1, 60, 'red'), lab('HIT THE ROLL', t_hit - 0.1, t_mk, 60), score('+2', t_mk + 0.1, d)],
        lo=0.0, rewind=True,
        req=[{'ids': ['O5', 'X5', 'O1', 'X2', 'O2'], 'from': rw, 'to': t_ca, 'rim': True}, {'ids': ['O5', 'X5'], 'from': t_ca, 'to': d, 'rim': True, 'ball': True}])
    # ------------------------------------------------ TWO READS: same frame, same scale, sequential (A then B), slow
    d = dur['cmp']
    rm = [[0, MA['pass'] - 0.25], [d, MA['pass'] + 0.15]]
    add('cmp', '09 COMPARISON A: HELP ON THE ROLL -> FIND THE SHOOTER (same frame)', 'three', rm, [key(0, cam_dec), key(d, cam_dec)],
        [dual(0.0, d, at={'roller': 99, 'shooter': 0.0, 'def': 0.0, 'links': 0.0}, resolve='roll', resolve_at=0.0, prev_t=DEC),
         pdash('O1', 'O2', MA['pass'], MA['catch'], 0.0, d)],
        [title(['HELP ON THE ROLL.', 'FIND THE SHOOTER.'], [1], 0.0, d, size=80)], lo=0.0)
    d = dur['cmpB']
    t_ask = r3(s0('ask') - 0.1 - cuts['cmpB'])
    rm = [[0, MB['pass'] - 0.2], [d, MB['pass'] + 0.3]]
    add('cmpB', '10 COMPARISON B: STAY WITH THE SHOOTER -> HIT THE ROLL (same frame) + HOW WOULD YOU GUARD IT?', 'roll', rm,
        [key(0, cam_dec), key(d, cam_dec)],
        [dual(0.0, d, at={'roller': 0.0, 'shooter': 99, 'def': 0.0, 'links': 0.0}, resolve='shooter', resolve_at=0.0, prev_t=DEC),
         pdash('O1', 'O5', MB['pass'], MB['catch'], 0.0, d)],
        [title(['STAY WITH THE SHOOTER.', 'HIT THE ROLL.'], [1], 0.0, t_ask, size=80),
         title(['HOW WOULD YOU', 'GUARD IT?'], [1], t_ask, d, size=104)], lo=0.0)
    # ------------------------------------------------ CLOSE: CTA over the animation (slow finish), short logo
    d = dur['close']
    t_lg = max(0.6, d - 1.2)
    rm = [[0, MB['pass'] + 0.3], [d, min(PL['roll']['duration'] - 0.05, MB['pass'] + 0.3 + d * 0.5)]]
    add('close', '11 CLOSE: HOW WOULD YOU GUARD IT? stays, FOLLOW CTA, 1.2 s logo', 'roll', rm, [key(0, cam_dec), key(d, cam_dec)], [],
        [title(['HOW WOULD YOU', 'GUARD IT?'], [1], -0.6, t_lg, size=104, noIn=True),
         lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', 0.1, t_lg, 44, 'white', 1560),
         {'type': 'scrim', 'opacity': 0.86, 'from': r3(t_lg), 'to': r3(d)},
         {'type': 'logo', 'big': True, 'y': 900, 'from': r3(t_lg), 'to': r3(d)}], lo=0.0)

    if hook in HOOKS:
        shots, cuts_h, d_h = hook_alt(hook, hook_words, cam_dec, cam_set, shots)
    groups = [n for k, _ in LINES for n in GROUPS[k]]
    assert sum(groups) == len(words)
    hide = [[0.0, r3(cuts['stack'])], [r3(s0('ask') - 0.1), t_end]]
    ep = {'id': 'e2a-stack-pick-and-roll-remastered', 'title': 'STACK PICK-AND-ROLL REMASTERED', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('close')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': ['rim,', 'three?', 'stack', 'shooter', 'screen', 'rolls', 'rim,', 'shooter', "shooter's", 'defender.', 'helps', 'roll,',
                       'stays', 'home,', 'big', 'two', 'threats.'],
          'gradeBottom': 0.14, 'shots': shots, 'plays': {k: json.loads(json.dumps(PL[k])) for k in PL}}
    return {'episode': ep}, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SP, 'req': REQ}


def hook_alt(which, hw, cam_dec, cam_set, shots):
    """Hook preview B / C (same take, last lines): the SAME hook pictures timed on that line, then the match cut + the start
    of the formation (a separate short preview episode, never a full version)."""
    n = len(hw)
    if which == 'B':          # "Want to punish help defence? | Run this pick-and-roll."
        t_split = hw[5]['start']
        t1 = [title(['PUNISH', 'HELP DEFENCE?'], [1], -0.6, t_split - 0.05, size=112, noOut=True),
              title(['RUN THIS.'], [0], t_split - 0.05, 99, size=118)]
        ov = [dual(0.0, t_split - 0.05, at={'roller': 0.0, 'shooter': 0.3, 'def': 0.0, 'links': 0.2}, zones=False),
              dual(t_split - 0.05, 99, at={'roller': 0.0, 'shooter': 0.0, 'def': 0.0, 'links': 0.0}, resolve='roll', resolve_at=0.1, prev_t=DEC)]
        rmA = 'three'
    else:                     # "The most dangerous player in this pick-and-roll | isn't the one with the ball."
        t_split = hw[7]['start']
        t1 = [title(['THE MOST', 'DANGEROUS PLAYER...'], [1], -0.6, t_split - 0.05, size=104, noOut=True),
              title(["ISN'T THE ONE", 'WITH THE BALL.'], [1], t_split - 0.05, 99, size=104)]
        ov = [dual(0.0, 99, at={'roller': 99, 'shooter': 0.2, 'def': 99, 'links': 99})]
        rmA = 'three'
    d = r3(hw[-1]['end'] + 0.15)
    rm = [[0, MA['roll'] - 0.1], [d, DEC]]
    for o in ov + t1:
        o['to'] = min(o['to'], d)
    first = {'id': 'hk' + which, 'name': f'HOOK {which} preview', 'at': 0.0, 'play': rmA, 'remap': rm, 'camera': [key(0, cam_dec), key(d, cam_dec)],
             'ov3': ov, 'screen': t1, 'sfx': []}
    rw = dict(shots[1], at=d)
    st = dict(shots[2], at=r3(d + 0.42))
    return [first, rw, st], None, d


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='stkr/mix.final.wav')
    ap.add_argument('--cam', default='B', choices=list(CAMS)); ap.add_argument('--hook', default='A', choices=['A', 'B', 'C'])
    ap.add_argument('--nosubs', action='store_true'); ap.add_argument('--req-out')
    a = ap.parse_args()
    words = json.load(open(WORDS))
    hw = json.load(open(os.path.join(D, 'stkr', f'stkr-hook{a.hook.lower()}.words.json'))) if a.hook != 'A' else None
    props, meta = build(words, a.voice, a.cam, a.hook, hw)
    if a.hook != 'A':
        ep = props['episode']
        ep['words'] = hw
        ep['subtitleGroups'] = [len(hw)]
        ep['subtitleHide'] = [[0.0, 99.0]]
        meta['duration'] = r3(ep['shots'][2]['at'] + 1.5)
        ep['tail'] = r3(meta['duration'] - hw[-1]['end'])
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k != 'req'}))
