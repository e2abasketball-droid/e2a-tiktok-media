#!/usr/bin/env python3
"""E2A BASKETBALL - THE 1-3-1 ZONE EXPLAINED (owner brief 2026-12-08 23:17Z). 9:16 reel, 1080x1920, 30 fps, ~50 s.

COMPLEX BASKETBALL. SIMPLE EXPLANATION. One fixed court orientation (basket at the TOP, as the reference), one Tactical
Master Camera for every collective phase, a near camera only in the hook (Tail close-up -> widen to both corners).
Retention framework: NUMERICAL CONTRADICTION (hook A) -> ROLE-BY-ROLE REVEAL (E2A Defensive Responsibility Map) ->
VISUAL DEMONSTRATION (sideline trap -> trap transfer -> corner trap + passing-lane denial) -> SECOND HOOK (the trap is the
weakness) -> REWIND to ZONE_131_SIDELINE_TRAP_STATE -> WEAKNESS REVEAL (2 on the ball, 4 vs 3 away, open middle) ->
FLASH MIDDLE -> two reads from FLASH_MIDDLE_CATCH_STATE (opposite corner three / behind the tail) -> takeaway + CTA.

Graphic grammar (one protagonist per moment): defensive responsibility = cyan translucent areas (TAIL = gold band),
structure = thin linked diamond (zoneLinks), defensive pressure = red (trapZone, lane markers), offensive opportunity =
green (openSpace, rings), offensive movement = solid yellow arrow (route), ball = white dashed line (passDash/ballTrack),
defensive movement = short discreet red trail (route decay). Shapes/labels differ, colour is never the only cue.

AUDIO FIRST: the voice = ONE Nathaniel take (z131x/_voice-z131x.py, sentences untouched); every cut, remap, label and
effect is placed from the real Scribe word timings of the final voice file. Play speed adapts 0.3-1.3x, holds allowed,
short editorial rewinds marked with the REWIND tag.

  python3 tactical/episodes/_gen-z131x-reel.py --out props.json [--voice z131x/mix.final.wav] [--hook A|B] [--nosubs]
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts  # noqa: E402

PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'z131x-{k}.json'))) for k in ('form', 'traps', 'corner', 'tail')}
MT, MC, MI = PL['traps']['marks'], PL['corner']['marks'], PL['tail']['marks']
DEC = MC['decide']
WORDS = os.path.join(D, 'z131x', 'z131x.words.json')
HWORDS = os.path.join(D, 'z131x', 'z131x-hookb.words.json')
GOLD, WHITE, RED, GREEN, CYAN, YEL = '#C9A24D', '#FFFFFF', '#E5483A', '#3DDC84', '#6EC6F2', '#F2C94C'
TITLE_Y, CHIP_Y, SUB_Y = 175, 330, 1610
ASPECT = 1080 / 1920
SAFE = (0.04, 0.04, 0.2, 0.22)
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
RIM3 = [(0.0, 1.575, 3.05), (0.0, 1.2, 3.6), (0.9, 1.2, 3.6), (-0.9, 1.2, 3.6)]
CORNERS3 = [(6.9, 0.2, 0.0), (-6.9, 0.2, 0.0), (6.9, 2.6, 0.0), (-6.9, 2.6, 0.0)]
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
PAINT = 'rgba(11,28,61,0.45)'
PITCH = float(os.environ.get('Z131X_PITCH', '32'))
FOV = float(os.environ.get('Z131X_FOV', '46'))

LINES = [('hook1', 'One defender. Two corners.'), ('hook2', 'Why does this zone work?'),
         ('chaser', 'The one-three-one starts with a chaser, pressuring the ball.'),
         ('wings', 'Two wings cover the sides, while the middle protects the paint.'),
         ('tail', 'And the tail? He has to cover both corners.'),
         ('trap1', 'Pass to the wing, and two defenders trap you against the sideline.'),
         ('trap2', 'Move it to the corner, and the tail joins the wing, while the other three deny the escape passes.'),
         ('weak', 'But the trap is also its biggest weakness.'),
         ('flash', 'Flash a cutter into the middle and hit him early.'),
         ('reads', 'Now you can find the opposite corner, or attack behind the tail for an easy finish.'),
         ('take', 'Aggressive, disruptive, and dangerous when used at the right moment.'),
         ('close', 'Follow for more European basketball.')]
GROUPS = {'hook1': [2, 2], 'hook2': [5], 'chaser': [4, 2, 3], 'wings': [5, 6], 'tail': [3, 6], 'trap1': [4, 5, 3],
          'trap2': [5, 6, 4, 4], 'weak': [3, 5], 'flash': [6, 4], 'reads': [4, 3, 5, 4], 'take': [2, 2, 6], 'close': [3, 2]}
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())


def pos(play, pid, t):
    w = PL[play]['tracks'][pid]
    t = max(0.0, min(PL[play]['duration'], t))
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3] if t > w[0][0] else w[0][1:3]


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words), (i, len(words))
    return res


def speeds(rm, tag, lo=0.3, hi=1.3, rewind=False):
    out = []
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        sp = (pb - pa) / (b - a)
        if sp < 0 and rewind:
            out.append(round(sp, 2)); continue
        assert abs(sp) < 1e-9 or lo - 1e-6 <= sp <= hi + 1e-6, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(('play time not in remap', pt, rm))


def cam_fit(plays_times, ids, pitch=PITCH, fov=FOV, safe=SAFE, extra=(), yaw=0):
    P = []
    for play, ts in plays_times:
        for t in ts:
            for i in ids:
                P += body_pts(pos(play, i, t))
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=6.0, dmax=40, z=0.6)}


# ------------------------------------------------------------------------------------------------ graphics vocabulary
def lab(text, fr, to, size=56, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def title(lines, gold, fr, to, y=TITLE_Y, size=100, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


def links(fr, to, op=0.9, mid=True):
    o = {'type': 'zoneLinks', 'chains': [['X2', 'X1', 'X4'], ['X2', 'X5', 'X4']], 'color': CYAN, 'width': 0.08, 'gap': 0.5,
         'opacity': op, 'nodes': False, 'from': r3(fr), 'to': r3(to)}
    if mid:
        o['links2'] = [['X1', 'X3'], ['X3', 'X5']]
    return o


def pin(p, text, fr, to, tone='gold', size=32):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': -34}


def ring(p, fr, to, color, lite=True, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': lite, 'size': size, 'color': color, 'from': r3(fr), 'to': r3(to)}


def ftext(text, at, fr, to, size=0.6, color=WHITE, player=None, offset=None):
    o = {'type': 'floorText', 'text': text, 'yaw': 0, 'size': size, 'color': color, 'plate': True, 'from': r3(fr), 'to': r3(to)}
    if player:
        o['player'] = player; o['offset'] = offset or [0, 0]
    else:
        o['at'] = [r3(at[0]), r3(at[1])]
    return o


def trap(ball, defs, on, fr, to, fade=None):
    o = {'type': 'trapZone', 'ball': ball, 'defenders': defs, 'on': r3(on), 'pad': 0.72, 'from': r3(fr), 'to': r3(to)}
    if fade is not None:
        o['fadeAt'] = r3(fade)
    return o


def pdash(src, dst, t0, t1, fr, to, hold=0.35):
    return {'type': 'passDash', 'src': src, 'dst': dst, 't0': r3(t0), 't1': r3(t1), 'hold': hold, 'from': r3(fr), 'to': r3(to)}


def yroute(p, t0, t1, fr, to, width=0.15):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': YEL, 'dashed': False, 'trail': True, 'width': width,
            'from': r3(fr), 'to': r3(to)}


def droute(p, t0, t1, fr, to, decay=0.9, color=RED):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': True, 'trail': True, 'width': 0.1,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def space(at, r, fr, to, rx=None, color=GREEN):
    o = {'type': 'openSpace', 'at': [r3(at[0]), r3(at[1])], 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}
    if rx:
        o['rx'] = rx
    return o


def btrack(passes, fr, to):
    return {'type': 'ballTrack', 'passes': [[r3(a), r3(b)] for a, b in passes], 'from': r3(fr), 'to': r3(to)}


# E2A DEFENSIVE RESPONSIBILITY MAP (engine coords: +x = picture LEFT). Illustrative general areas, from the reference reading.
ZONES = {
    'X1': {'id': 'chaser', 'player': 'X1', 'rect': [0.0, 8.05, 4.4, 2.1], 'color': CYAN, 'label': 'CHASER', 'labelOffset': [1.45, -0.5]},
    'X2': {'id': 'lwing', 'player': 'X2', 'rect': [3.95, 5.6, 2.9, 2.7], 'color': CYAN, 'label': 'WING', 'labelOffset': [0, 1.02]},
    'X4': {'id': 'rwing', 'player': 'X4', 'rect': [-3.95, 5.6, 2.9, 2.7], 'color': CYAN, 'label': 'WING', 'labelOffset': [0, 1.02]},
    'X3': {'id': 'middle', 'player': 'X3', 'rect': [0.0, 4.6, 3.3, 2.7], 'color': '#4FA3E0', 'label': 'MIDDLE', 'labelOffset': [0, -1.0]},
    'X5': {'id': 'tail', 'player': 'X5', 'rect': [0.0, 1.05, 14.2, 1.6], 'band': True, 'color': GOLD, 'label': 'TAIL',
           'labelAt': [-3.2, 1.05], 'marks': [[6.45, 0.75], [-6.45, 0.75]], 'arrows': [[5.4, 1.2], [-5.4, 1.2]], 'opacity': 0.24},
}


def rmap(zs, fr, to, dim_at=None, dim_to=0.35):
    o = {'type': 'respMap', 'zones': zs, 'yaw': 0, 'from': r3(fr), 'to': r3(to)}
    if dim_at is not None:
        o['dimAt'] = r3(dim_at); o['dimTo'] = dim_to
    return o


def build(words, voice, hook='A', nosubs=False, hookb_words=None):
    W = line_words(words, LINES)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    ws = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('close') + 1.5)
    cuts = {'hookA': 0.0, 'hookB': r3(ws('hook1', 2) - 0.08), 'hookC': r3(s0('hook2') - 0.1), 'hookT': r3(ws('hook2', 3) - 0.12),
            'chaser': r3(s0('chaser') - 0.14), 'wings': r3(s0('wings') - 0.12), 'tail': r3(s0('tail') - 0.12),
            'trap1': r3(s0('trap1') - 0.25), 'trap2': r3(s0('trap2') - 0.2), 'weak': r3(s0('weak') - 0.12),
            'flash': r3(s0('flash') - 0.12), 'reads': r3(s0('reads') - 0.5), 'tailRead': r3(ws('reads', 7)),
            'take': r3(s0('take') - 0.2), 'close': r3(s0('close') - 0.12)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(ws(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.3, hi=1.3, rewind=False):
        SP[sid] = speeds(rm, sid, lo, hi, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm],
                      'camera': cam, 'ov3': ov3, 'screen': scr, 'sfx': []})

    # ------------------------------------------------------------------ cameras
    MCAM = cam_fit([('traps', [0, MT['trap1'], MT['trap2'], MT['end']]), ('corner', [0, DEC, MC['release'], MC['end']]),
                    ('tail', [DEC, MI['catch2'], MI['make']]), ('form', [0, 5, 10])], ALL, extra=RIM3 + CORNERS3)
    TAILCAM = cam_fit([('form', [0.0, 1.0])], ['X5'], pitch=PITCH + 10, fov=FOV, safe=(0.25, 0.25, 0.3, 0.3), extra=RIM3)
    WIDE1 = cam_fit([('form', [0.0, 2.0])], ['X5', 'X3', 'X2', 'X4'], pitch=PITCH + 6, extra=RIM3 + CORNERS3, safe=(0.05, 0.05, 0.25, 0.3))

    # ------------------------------------------------------------------ 01 HOOK A: ONE DEFENDER (tail close, gold ring)
    d = dur['hookA']
    add('hookA', '01 HOOK: ONE DEFENDER (the tail, gold ring)', 'form', [[0, 0.0], [d, d]], [key(0, TAILCAM), key(d, TAILCAM)],
        [ring('X5', 0.0, d + dur['hookB'], GOLD, lite=False, size=1.1)],
        [title(['ONE', 'DEFENDER.'], [0], -0.3, d, size=120, noOut=False)], lo=0.0)
    # 02 TWO CORNERS: widen to both corners, gold baseline band + corner markers (no distance number)
    d = dur['hookB']; t0 = cuts['hookB']
    tail_only = dict(ZONES['X5'], label=None, arrows=[])
    add('hookB', '02 HOOK: TWO CORNERS (widen, baseline band, corner markers)', 'form', [[0, t0], [d, t0 + d]],
        [key(0, TAILCAM), key(min(d, 1.1), WIDE1, 'inOut'), key(d, WIDE1)],
        [rmap([dict(tail_only, at=0.15)], 0.0, d)],
        [title(['TWO', 'CORNERS.'], [0], 0.0, d, size=120)], lo=0.0)
    # 03 the whole 1-3-1 appears: diamond drawn between the real defenders
    d = dur['hookC']; t0 = cuts['hookC']
    add('hookC', '03 HOOK: the 1-3-1 diamond appears', 'form', [[0, t0], [d, t0 + d]], [key(0, WIDE1), key(d, MCAM, 'inOut')],
        [rmap([dict(tail_only, at=-1.0)], 0.0, d), links(0.05, d)],
        [title(['1-3-1', 'ZONE'], [1], 0.0, d + dur['hookT'], size=120, noOut=True)], lo=0.0)
    # 04 WHY DOES IT WORK? flash-forward to the sideline trap (anticipation only, no explanation)
    d = dur['hookT']
    p0 = MT['x1go'] + 0.2
    rm = [[0, p0], [d, min(MT['trap1'] + 0.6, p0 + 1.3 * d)]]
    add('hookT', '04 HOOK: WHY DOES IT WORK? (trap preview)', 'traps', rm, [key(0, MCAM), key(d, MCAM)],
        [links(0.0, d), trap('O2', ['X1', 'X4'], MT['trap1'] - 0.15, 0.0, d)],
        [title(['1-3-1', 'ZONE'], [1], -0.3, d, size=120, noOut=True), lab('WHY DOES IT WORK?', 0.15, d, 54, 'white')], lo=0.0)
    # ------------------------------------------------------------------ 05 CHASER
    d = dur['chaser']
    t_ch = L('chaser', 5, 'chaser')
    t_pr = L('chaser', 6, 'chaser')
    add('chaser', '05 ROLE 1: CHASER - pressure the ball', 'form', [[0, 0.5], [d, 0.5 + d]], [key(0, MCAM), key(d, MCAM)],
        [links(0.0, d, 0.45), rmap([dict(ZONES['X1'], at=t_ch - 0.1)], 0.0, d + dur['wings'] + dur['tail']), ring('X1', t_ch - 0.1, d, CYAN)],
        [lab('PRESSURE THE BALL', t_pr - 0.1, d, 54)], lo=0.0)
    # 06 WINGS + MIDDLE (three across)
    d = dur['wings']; t0 = 0.5 + dur['chaser']
    t_w = L('wings', 0, 'wings') + 0.15
    t_m = L('wings', 7, 'wings')
    t_pp = L('wings', 8, 'wings')
    zs = [dict(ZONES['X1'], at=-5.0), dict(ZONES['X2'], at=t_w), dict(ZONES['X4'], at=t_w + 0.12), dict(ZONES['X3'], at=t_m - 0.05)]
    add('wings', '06 ROLES 2-4: TWO WINGS + MIDDLE (three across)', 'form', [[0, t0], [d, t0 + d]], [key(0, MCAM), key(d, MCAM)],
        [links(0.0, d, 0.45), rmap(zs, 0.0, d)],
        [lab('COVER THE SIDES', t_w, t_m - 0.1, 54), lab('PROTECT THE PAINT', t_pp - 0.05, d, 54)], lo=0.0)
    # 07 TAIL: gold band, both corners, potential rotations (dashed), then the complete map 1 / 3 / 1
    d = dur['tail']; t0 = t0 + dur['wings']
    t_t = L('tail', 2, 'tail')
    t_bc = L('tail', 7, 'tail')
    t_full = r3(we('tail', 8) - cuts['tail'] + 0.25)
    t_out = r3(d - 0.35)
    zs = [dict(ZONES['X1'], at=-5.0, out=t_out), dict(ZONES['X2'], at=-5.0, out=t_out + 0.08), dict(ZONES['X4'], at=-5.0, out=t_out + 0.08),
          dict(ZONES['X3'], at=-5.0, out=t_out + 0.16), dict(ZONES['X5'], at=t_t - 0.05, out=t_out + 0.24)]
    add('tail', '07 ROLE 5: TAIL - both corners; complete responsibility map 1-3-1', 'form', [[0, t0], [d, t0 + d]],
        [key(0, MCAM), key(d, MCAM)],
        [links(0.0, d, 0.45), rmap(zs, 0.0, d)],
        [lab('BOTH CORNERS', t_bc - 0.05, t_full, 54, 'gold'),
         title(['1 CHASER · 3 ACROSS', '1 TAIL'], [1], t_full, d + 0.2, size=84)], lo=0.0)
    # ------------------------------------------------------------------ 08 SIDELINE TRAP (chaser + right wing)
    d = dur['trap1']
    t_pass = L('trap1', 0, 'trap1') + 0.1
    t_set = L('trap1', 7, 'trap1')            # "trap"
    p_a = r3(MT['pass1'] - 1.0 * (L('trap1', 0, 'trap1') + 0.1))
    # pass released on "Pass", trap set on "trap" (speed solved per segment)
    rm = [[0, p_a], [t_pass, MT['pass1']], [t_set + 0.05, MT['trap1']], [d, MT['pass2'] - 0.3]]
    add('trap1', '08 SIDELINE TRAP: chaser + right wing, 2 on 1 against the sideline', 'traps', rm, [key(0, MCAM), key(d, MCAM)],
        [links(0.0, d), btrack([[MT['pass1'], MT['catch1']]], 0.0, d), pdash('O1', 'O2', MT['pass1'], MT['catch1'], 0.0, d),
         droute('X1', MT['x1go'], MT['x1set'], 0.0, d), trap('O2', ['X1', 'X4'], MT['trap1'] - 0.1, 0.0, d + 1.2, fade=MT['pass2'] + 0.35)],
        [pin('X1', 'CHASER', t_pass + 0.3, d, 'white', 30), pin('X4', 'WING', t_pass + 0.3, d, 'white', 30),
         title(['SIDELINE', 'TRAP'], [1], t_set, d + 0.1, size=96, accent=RED), lab('2 ON 1 TRAP', t_set + 0.3, d, 50, 'red', CHIP_Y + 40)], lo=0.0)
    # ------------------------------------------------------------------ 09 CORNER TRAP: trap transfer, tail sprint, lanes denied
    d = dur['trap2']; p_b = rm[-1][1]
    t_mv = L('trap2', 0, 'trap2') + 0.12        # "Move" -> release
    t_join = L('trap2', 8, 'trap2')             # "joins"
    t_lane = L('trap2', 14, 'trap2')            # "deny"
    rm = [[0, p_b], [t_mv, MT['pass2']], [t_join + 0.1, MT['trap2']], [d, min(MT['end'], MT['trap2'] + 0.5 * (d - t_join - 0.1))]]
    lanes = {'type': 'laneDeny', 'src': 'O3', 'lanes': [{'to': 'O2', 'by': 'X1'}, {'to': 'O1', 'by': 'X3'}, {'to': 'O4', 'by': 'X2', 'reach': 1.5}],
             'stagger': 0.3, 'from': r3(t_lane - 0.1), 'to': r3(d)}
    add('trap2', '09 CORNER TRAP: trap transfer (chaser off, tail on), tail sprint, the other three deny the escape passes', 'traps', rm,
        [key(0, MCAM), key(d, MCAM)],
        [links(0.0, t_lane - 0.1, 0.7), btrack([[MT['pass2'], MT['catch2']]], 0.0, d), pdash('O2', 'O3', MT['pass2'], MT['catch2'], 0.0, d),
         trap('O2', ['X1', 'X4'], MT['trap1'], -1.2, d, fade=MT['pass2'] + 0.3),
         {'type': 'prevMarks', 'ids': ['X5'], 'at': r3(MT['pass2']), 't1': r3(MT['trap2'] + 1.2), 'color': GOLD, 'from': 0.0, 'to': r3(t_lane)},
         droute('X5', MT['x5go'], MT['x5set'], 0.0, d, decay=1.4, color=GOLD),
         trap('O3', ['X5', 'X4'], MT['trap2'] - 0.1, 0.0, d),
         lanes],
        [pin('X5', 'TAIL', t_mv + 0.2, d, 'gold', 30), pin('X4', 'WING', t_mv + 0.2, d, 'white', 30),
         title(['CORNER', 'TRAP'], [1], t_join, t_lane - 0.1, size=96, accent=RED),
         title(['DENY THE', 'ESCAPE PASSES'], [1], t_lane - 0.05, d, size=84, accent=RED)], lo=0.0)
    # ------------------------------------------------------------------ 10 SECOND HOOK + REWIND + WEAKNESS REVEAL
    d = dur['weak']
    p_c = rm[-1][1]
    t_rw = 0.75
    t_two = L('weak', 2, 'weak') + 0.25         # "trap" -> 2 ON THE BALL
    t_43 = L('weak', 6, 'weak')                 # "weakness." -> 4 vs 3 away
    t_open = r3(we('weak', 7) - cuts['weak'] + 0.35)
    P_FL0 = r3(max(0.0, MC['flashGo'] - 1.0 * (L('flash', 0, 'flash') + 0.1)))   # the hold ends moving into the flash shot
    # traps play back to the sideline-trap state (REWIND), then the branch play holds that state (identical positions)
    add('weak', '10 SECOND HOOK: rewind to the sideline trap; 2 on the ball, 4 vs 3 away, OPEN MIDDLE appears', 'traps',
        [[0, p_c], [t_rw, MT['trapState']], [t_rw + 0.05, MT['trapState']]], [key(0, MCAM), key(d, MCAM)],
        [links(0.0, t_rw, 0.6)], [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(t_rw)}], lo=0.0, rewind=True)
    wk = shots.pop()
    SP['weak'] = speeds(wk['remap'], 'weak', rewind=True)
    # split: rewind part + hold part on the branch play (same state)
    wk['remap'] = [[0, r3(p_c)], [r3(t_rw), r3(MT['trapState'])]]
    shots.append(wk)
    hold = {'id': 'weakHold', 'name': '10b WEAKNESS: the trap state, graphics only', 'at': r3(cuts['weak'] + t_rw), 'play': 'corner',
            'remap': [[0, 0.0], [r3(d - t_rw - P_FL0), 0.0], [r3(d - t_rw), P_FL0]], 'camera': [key(0, MCAM), key(d - t_rw, MCAM)], 'sfx': [],
            'ov3': [trap('O2', ['X1', 'X4'], -1.0, 0.0, d - t_rw + 3.0),
                    ring('X1', t_two - t_rw, t_43 - t_rw, RED, lite=False), ring('X4', t_two - t_rw, t_43 - t_rw, RED, lite=False)] +
                   [ring(o, t_43 - t_rw + 0.08 * j, d - t_rw, GREEN) for j, o in enumerate(['O1', 'O3', 'O4', 'O5'])] +
                   [ring(x, t_43 - t_rw + 0.25, t_open - t_rw, WHITE) for x in ['X2', 'X3', 'X5']] +
                   [space([-PL['corner']['tracks']['O5'][0][1] * 0 + 0.45, 6.0], 1.25, t_open - t_rw, d - t_rw + 3.0, rx=1.7),
                    ftext('OPEN MIDDLE', [0.45, 7.55], t_open - t_rw + 0.15, d - t_rw + 3.0, 0.55, GREEN)],
            'screen': [title(['BUT THE TRAP IS', 'ALSO ITS WEAKNESS.'], [1], 0.0, d - t_rw, size=88),
                       lab('2 ON THE BALL', t_two - t_rw, t_43 - t_rw, 54, 'red', CHIP_Y + 150),
                       lab('4 VS 3 AWAY FROM THE BALL', t_43 - t_rw, d - t_rw, 50, 'white', CHIP_Y + 150)]}
    SP['weakHold'] = speeds(hold['remap'], 'weakHold', lo=0.0)
    shots.append(hold)
    # ------------------------------------------------------------------ 11 FLASH MIDDLE: cut, early pass, catch
    d = dur['flash']
    t_fl = L('flash', 0, 'flash')
    t_early = L('flash', 9, 'flash')
    rm = [[0, P_FL0], [t_fl + 0.1, MC['flashGo']], [t_early + 0.15, MC['catch']], [d, MC['pass2'] - 0.05]]   # read + pivot in the breath
    add('flash', '11 FLASH MIDDLE: weak-side cutter into the open middle, early pass out of the trap, catch', 'corner', rm,
        [key(0, MCAM), key(d, MCAM)],
        [trap('O2', ['X1', 'X4'], -1.0, -3.0, d, fade=MC['pass'] + 0.25),
         space([0.45, 6.0], 1.25, -3.0, t_early + 0.3, rx=1.7), ftext('OPEN MIDDLE', [0.45, 7.55], -3.0, t_fl + 0.2, 0.55, GREEN),
         yroute('O5', MC['flashGo'], MC['o5in'], t_fl, d), ring('O5', t_fl, d, GREEN, lite=False),
         btrack([[MC['pass'], MC['catch']]], 0.0, d), pdash('O2', 'O5', MC['pass'], MC['catch'], 0.0, d, 0.5),
         droute('X3', MC['flashGo'] + 0.45, MC['catch'] + 0.3, 0.0, d)],
        [title(['FLASH', 'MIDDLE'], [1], t_fl, d, size=96, accent=GREEN), lab('HIT HIM EARLY', t_early - 0.6, d, 52, 'white')], lo=0.0)
    # ------------------------------------------------------------------ 12 READ 1: opposite corner three (tail stays home)
    d = dur['reads'] + dur['tailRead']
    d1 = dur['reads']
    p0 = rm[-1][1]
    t_opp = L('reads', 5, 'reads')              # "opposite"
    rm = [[0, p0], [d1, min(MC['make'] + 0.2, p0 + 1.3 * d1)]]
    assert rm[-1][1] >= MC['make'], ('read 1 make not shown', rm)
    t_rel = inv(rm, MC['release'])
    add('reads', '12 READ 1: tail stays home -> kick to the opposite corner, three', 'corner', rm, [key(0, MCAM), key(d1, MCAM)],
        [ring('X5', 0.0, max(0.5, t_opp - 0.55), GOLD, lite=False), ring('O4', 0.1, d1, GREEN, lite=False),
         btrack([[MC['pass2'], MC['catch2']]], 0.0, d1), pdash('O5', 'O4', MC['pass2'], MC['catch2'], 0.0, d1, 0.6),
         droute('X5', MC['pass2'] + 0.1, MC['release'], 0.0, d1, decay=1.2),
         space([5.9, 1.35], 1.05, max(0.4, t_opp - 0.55), t_rel + 0.3, rx=1.15)],
        [lab('TAIL STAYS HOME', 0.0, max(0.5, t_opp - 0.55), 50, 'gold'), title(['OPEN CORNER', 'THREE'], [1], max(0.5, t_opp - 0.5), d1, size=92, accent=GREEN)],
        lo=0.0, hi=1.3)
    shots[-1]['_split'] = d1
    # ------------------------------------------------------------------ 13 READ 2: behind the tail (rewind to the catch)
    d = dur['tailRead'] + dur['take'] * 0
    d = dur['tailRead']
    p_r = shots[-1]['remap'][-1][1]
    t_rw2 = 0.5
    rmA = [[0, p_r], [t_rw2, DEC]]
    shots.append({'id': 'rw2', 'name': '13a REWIND to the catch in the middle', 'at': r3(cuts['tailRead']), 'play': 'corner', 'remap': rmA,
                  'camera': [key(0, MCAM), key(t_rw2, MCAM)], 'ov3': [], 'screen': [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': t_rw2}], 'sfx': []})
    SP['rw2'] = speeds(rmA, 'rw2', rewind=True)
    t_beh = r3(ws('reads', 9) - cuts['tailRead'] - t_rw2)     # "behind"
    dd = d - t_rw2
    rmB = [[0, DEC], [dd, min(MI['end'], DEC + 1.12 * dd)]]
    if inv(rmB, MI['make']) > dd:
        raise SystemExit(('layup does not fit', inv(rmB, MI['make']), dd))
    shots.append({'id': 'tailRead', 'name': '13b READ 2: the tail flies to the corner -> baseline cut behind him, bounce pass, layup',
                  'at': r3(cuts['tailRead'] + t_rw2), 'play': 'tail', 'remap': rmB, 'camera': [key(0, MCAM), key(dd, MCAM)], 'sfx': [],
                  'ov3': [ring('X5', 0.0, dd, RED, lite=False), droute('X5', MI['x5go'], MI['pass2'] + 0.6, 0.0, dd, decay=1.4),
                          yroute('O3', MI['cut'], MI['catch2'], 0.2, dd), ring('O3', 0.2, dd, GREEN, lite=False),
                          space([-1.6, 1.05], 0.95, 0.35, inv(rmB, MI['catch2']) + 0.2, rx=1.35),
                          btrack([[MI['pass2'], MI['catch2']]], 0.0, dd), pdash('O5', 'O3', MI['pass2'], MI['catch2'], 0.0, dd, 0.5)],
                  'screen': [title(['BEHIND', 'THE TAIL'], [1], max(0.0, t_beh - 0.3), dd, size=96, accent=GREEN)]})
    SP['tailRead'] = speeds(rmB, 'tailRead')
    # ------------------------------------------------------------------ 14 TAKEAWAY: the zone resets and traps again (aggressive)
    d = dur['take'] + dur['close']
    d1 = dur['take']
    rm = [[0, 0.3], [d, min(MT['end'], 0.3 + 0.85 * d)]]
    t_hr = L('take', 3, 'take')                 # "dangerous"
    add('take', '14 TAKEAWAY + CTA over the zone trapping again (loop), small logo', 'traps', rm, [key(0, MCAM), key(d, MCAM)],
        [links(0.0, d), trap('O2', ['X1', 'X4'], MT['trap1'] - 0.1, 0.0, d, fade=MT['pass2'] + 0.3),
         trap('O3', ['X5', 'X4'], MT['trap2'] - 0.1, 0.0, d)],
        [title(['AGGRESSIVE.', 'DISRUPTIVE.'], [1], 0.0, t_hr - 0.1, size=96),
         title(['HIGH RISK.', 'HIGH REWARD.'], [1], t_hr - 0.05, d1 + 0.4, size=96),
         lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', d1 + 0.1, d, 44, 'white', SUB_Y - 10),
         {'type': 'logo', 'y': SUB_Y + 85, 'width': 120, 'from': r3(max(0.0, d - 2.2)), 'to': r3(d)}], lo=0.0)
    SP['take'] = speeds(rm, 'take')
    # remove helper keys
    for s in shots:
        s.pop('_split', None)
    # ------------------------------------------------------------------ subtitles + episode
    groups = [n for k, _ in LINES for n in GROUPS[k]]
    assert sum(groups) == len(words)
    words_all = [dict(w, text=w['text'].replace('one-three-one', '1-3-1')) for w in words]
    plays = {k: json.loads(json.dumps(PL[k])) for k in PL}
    for p in plays.values():
        p['courtLook'] = {**p.get('courtLook', {}), 'paint': PAINT}
    hide = [[0.0, r3(s0('chaser') - 0.05)], [r3(s0('close') - 0.05), t_end]]
    ep = {'id': 'e2a-131-zone-explained', 'title': 'THE 1-3-1 ZONE EXPLAINED', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words_all, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': ['chaser,', 'wings', 'middle', 'tail?', 'tail', 'both', 'corners.', 'trap', 'sideline.', 'corner,', 'deny',
                       'weakness.', 'Flash', 'middle', 'early.', 'opposite', 'behind', 'finish.'],
          'gradeBottom': 0.14, 'shots': shots, 'plays': plays}
    if nosubs:
        ep['noSubtitles'] = True
    meta = {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SP, 'mcam': MCAM}
    if hook == 'B':
        ep, meta = hook_b(ep, meta, hookb_words, WIDE1, MCAM, TAILCAM)
    return {'episode': ep}, meta


def hook_b(ep, meta, hw, WIDE1, MCAM, TAILCAM):
    """HOOK B preview: 'This zone's biggest strength is also its biggest weakness.' over a trap -> open middle teaser, then the
    first second of the main reel (chaser). Light preview only (owner sec. 10)."""
    t_str = hw[2]['start']; t_wk = hw[7]['start']
    d = r3(hw[-1]['end'] + 0.35)
    p0 = MT['x1go'] + 0.2
    s1 = {'id': 'hb1', 'name': 'HOOK B: strength = the trap', 'at': 0.0, 'play': 'traps', 'remap': [[0, p0], [r3(t_wk - 0.1), r3(min(MT['trap1'] + 0.6, p0 + 1.25 * (t_wk - 0.1)))]],
          'camera': [key(0, MCAM), key(r3(t_wk - 0.1), MCAM)], 'sfx': [],
          'ov3': [links(0.0, t_wk), trap('O2', ['X1', 'X4'], MT['trap1'] - 0.15, 0.0, t_wk)],
          'screen': [title(['BIGGEST', 'STRENGTH'], [1], max(0.0, t_str - 0.2), t_wk, size=110)]}
    s2 = {'id': 'hb2', 'name': 'HOOK B: weakness = the open middle', 'at': r3(t_wk - 0.1), 'play': 'corner', 'remap': [[0, 0.0], [r3(d - t_wk + 0.1), 0.0]],
          'camera': [key(0, MCAM), key(r3(d - t_wk + 0.1), MCAM)], 'sfx': [],
          'ov3': [trap('O2', ['X1', 'X4'], -1.0, 0.0, 5.0), space([0.45, 6.0], 1.25, 0.1, 5.0, rx=1.7)],
          'screen': [title(['BIGGEST', 'WEAKNESS'], [1], 0.0, d, size=110, accent=RED)]}
    ep = dict(ep, id='e2a-131-zone-explained-hookB', shots=[s1, s2], words=[dict(w) for w in hw], subtitleGroups=[2, 4, 3],
              subtitleHide=[], tail=0.35)
    return ep, dict(meta, duration=d)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='z131x/mix.final.wav')
    ap.add_argument('--hook', default='A', choices=['A', 'B']); ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    hw = json.load(open(HWORDS)) if a.hook == 'B' else None
    props, meta = build(json.load(open(WORDS)), a.voice, a.hook, a.nosubs, hw)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
