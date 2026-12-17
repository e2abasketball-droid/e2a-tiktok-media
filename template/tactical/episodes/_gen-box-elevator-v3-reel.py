#!/usr/bin/env python3
"""E2A BASKETBALL - BOX ELEVATOR: TWO OPTIONS **V3** (owner brief 2026-12-06 22:12Z, final polish; V2 = _gen-box-elevator-v2-reel.py untouched).
V3: E2A Tactical Master Camera V3 (scripts/tactical_framing.py: every camera key is SOLVED from the projected positions of the
scene's primary/secondary players + ball/rim, with look-ahead, damping and no breathing), Selective Tactical Graphics (one
primary effect per moment), Progressive Trail Decay, lite rings, Elevator Doors V3, Dynamic Defensive Separation (live metres),
editorial labels, small +3/+2 only after the visible make, closer stacked comparison, CTA over the comparison + 1.4 s logo,
short hook re-cut from the V2 take (zero credits). V2 notes:
V2 (owner brief 2026-12-06 19:33Z; V1 = _gen-box-elevator-reel.py, untouched).
V2: plays bxe2-* (turnSteps pivot system, X3 lag chase, late closeout, rim help), Dynamic Elevator Doors V2 (flat, 4 states),
flat screen indicators, progressive O3 trail, red dashed defensive moves, action-driven closer cameras, no frame-0 flash,
hook A/B (--hook), +3/+2 only after the make, closer stacked comparison with a pause, short close.

V1 notes: (owner brief 2026-12-06 15:42Z). Vertical 9:16 reel, 1080x1920, 30 fps, ~40 s.
Two validated plays (tactical/specs/_gen-box-elevator.py; scripts/test-play.mts 56/56; tools/box_elevator_validate.py 29/29):
  A = bxe-a-trail  (option 1, the reference finish: X2 trails, doors close, O1 -> O2 open three)
  B = bxe-b-switch (option 2, E2A extension: X4 switches out to the shooter, O4 slips, O1 -> O4, layup)
identical up to marks.decide. Composition Tactical3D (portrait). Court orientation = the reference: basket at the TOP,
O3/O4 on the LEFT (orbit yaw 0; the play generator mirrors x once).

Content framework (owner sec. 11): VISUAL PATTERN INTERRUPT -> BOLD HOOK -> FIRST SCREENING ACTION -> ELEVATOR REVEAL ->
FIRST PAYOFF -> DEFENSIVE QUESTION -> SECOND PAYOFF -> stacked comparison -> close.
New reusable component: elevatorDoors (src/t3d/elevator3d.tsx). Also used: route (progressive trails), screen (impact
panels), covHull (box shape), covLink (defensive assignment / attention), gapReveal (interior space only after X4 leaves),
separation, passLane (only when the window is real), ring/marker spotlight, focus vignette, freeze, rewind, split.

  python3 tactical/episodes/_gen-box-elevator-reel.py --synthetic --out /tmp/bxe/props-preview.json      (silent animatic)
  python3 tactical/episodes/_gen-box-elevator-reel.py --words W.json --voice V --music M --out props.json   (final)
"""
import argparse, json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {'A': json.load(open(os.path.join(T, 'tactical', 'plays', 'bxe3-a-trail.json'))),
      'B': json.load(open(os.path.join(T, 'tactical', 'plays', 'bxe3-b-switch.json')))}
MA, MB = PL['A']['marks'], PL['B']['marks']
EL = PL['A']['elevator']
GOLD, WHITE, RED, ICE = '#C9A24D', '#FFFFFF', '#E5483A', '#C8ECFF'
TITLE_Y, CHIP_Y, CHIP2_Y, SUB_Y = 190, 330, 405, 1610

LINES_TAIL = [('switch', 'But what if they switch?'),
              ('box', 'Start in a box. Three uses a stagger screen from four and five, clearing out to the opposite wing.'),
              ('elev', 'Now watch the screeners. They open a gap for two.'),
              ('cut', 'Two cuts through, and the screeners close the gap behind him, forcing the defender to go around.'),
              ('opt1', 'If the defender trails, find the shooter before the defence recovers.'),
              ('opt2', 'But if a defender switches out to the shooter, four slips inside and attacks the space.'),
              ('take', 'Same setup. Two threats. Make the defence choose.'),
              ('close', 'Follow for more European basketball.')]
HOOKS = {'B': [('hook', 'Two screens. One defender.')],
         'A': [('trap', 'TRAP the defender.'), ('free', 'FREE the shooter.')]}
LINES = HOOKS['B'] + LINES_TAIL
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=0, fov=60: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}


def pos(play, pid, t):
    w = PL[play]['tracks'][pid]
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


# ------------------------------------------------------------------------------------------------------------ cameras
# engine frame: rim (0, 1.575); yaw 0 = from half court, basket at the TOP, O3/O4 side on the LEFT (+x); pitch = tilt from vertical
CC = EL['centre']
CAM_HOOK = orb([CC[0] - 0.4, CC[1] - 0.1, 0.6], 9.2, 44, 18, 56)      # C elevator detail (hook): O2, O4, O5, X2 big
CAM_HOOK2 = orb([CC[0] - 0.2, CC[1] + 0.2, 0.6], 8.6, 44, 22, 56)     # controlled punch-in
CAM_D = orb([2.6, 5.4, 0.7], 11.6, 44, 22, 56)                         # D shooter separation (left wing side)
CAM_D2 = orb([3.0, 5.8, 0.8], 10.8, 46, 26, 56)
CAM_E = orb([1.4, 4.6, 0.6], 11.2, 44, -14, 58)                        # E interior advantage (X4 out, O4 slip)
CAM_E2 = orb([0.4, 4.0, 0.7], 11.0, 44, -16, 58)
CAM_A = orb([0.0, 6.0, 0.0], 17.5, 30, 0, 62)                          # A tactical overview (ten players, box)
CAM_B = orb([-0.9, 6.2, 0.0], 16.4, 32, -4, 62)                        # B stagger tracking (O3's full route)
CAM_B2 = orb([-1.2, 6.2, 0.2], 15.6, 34, -6, 62)
CAM_C = orb([CC[0] + 0.2, CC[1] + 0.9, 0.5], 11.0, 42, 14, 58)        # C elevator reveal (screeners + O2 + X2)
CAM_C2 = orb([CC[0] + 0.5, CC[1] + 0.9, 0.5], 10.0, 44, 18, 58)
CAM_TOP = orb([0.4, 5.0, 0.0], 13.0, 8, 0, 58)                         # F overhead comparison (split, same scale)


def mk(p, fr, to, **kw):
    return {'type': 'marker', 'player': p, 'from': r3(fr), 'to': r3(to), **kw}


def ring(p, fr, to, color=GOLD, size=0.9, pulse=False):
    return {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': r3(fr), 'to': r3(to)}


def route(p, play, t0, t1, fr, to, color=GOLD, dashed=False, consume=True):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'consume': consume, 'from': r3(fr), 'to': r3(to)}


def doors(fr, to, shut_at):
    return {'type': 'elevatorDoors', 'doors': EL['doors'], 'cutter': 'O2', 'axis': EL['axis'], 'shutAt': r3(shut_at), 'from': r3(fr), 'to': r3(to)}


lane = lambda a, b, fr, to, color=WHITE, w=1.2: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': w, 'from': r3(fr), 'to': r3(to)}
link = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': r3(fr), 'to': r3(to)}


def chip(text, fr, to, tone='gold', y=CHIP_Y, size=50, align='center'):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': align, 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}


def pin(p, text, fr, to, tone='white', size=30):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': -34}


def title(lines, gold, fr, to, y=TITLE_Y, size=104, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


freeze = lambda fr, to, label='PAUSE': {'type': 'freeze', 'label': label, 'from': r3(fr), 'to': r3(to)}
focus = lambda p, fr, to, r=380, s=0.42: {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}


def inv(remap, pt):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    assert pt > remap[-1][1], ('play time before the shot', pt, remap)
    return remap[-1][0] + 0.05           # event after the shot ends: graphics keyed to it stay off


def speeds(remap, lo=0.2, hi=1.3, tag='', allow_rewind=False):
    out = []
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        sp = (pb - pa) / (b - a)
        if sp < 0 and allow_rewind:
            out.append(round(sp, 2)); continue
        assert sp == 0 or lo <= sp <= hi, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def fit(anchors, lo=0.25, hi=1.25):
    """greedy remap from wished [shot_t, play_t] anchors: keeps an anchor only if the playback speed from the last kept one
    stays inside [lo, hi]; the last anchor is always kept (its play time clamped to the limits). First anchor = start."""
    out = [list(anchors[0])]
    for a, b in anchors[1:-1]:
        pa, pb = out[-1]
        if a - pa > 0.12 and a < anchors[-1][0] - 0.12 and lo <= (b - pb) / (a - pa) <= hi:
            out.append([a, b])
    a, b = anchors[-1]
    pa, pb = out[-1]
    sp = min(hi, max(lo, (b - pb) / (a - pa)))
    out.append([a, pb + sp * (a - pa)])
    return out


def line_words(words):
    res, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words)
    return res


def synthetic(wps=2.75, gap=0.32):
    out, t = [], 0.06
    for k, text in LINES:
        for w in text.split():
            d = 0.14 + 0.032 * len(w)
            out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)})
            t += max(d, 1 / wps) + (0.26 if w.endswith(('.', '?')) else 0.1 if w.endswith(',') else 0)
        t += gap
    return out


import sys
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6)]     # ring + board edge
ASPECT = 1080 / 1920
SAFE = (0.05, 0.05, 0.17, 0.21)          # left, right, top (titles / labels), bottom (subtitle band)


def mid(play, a, b, t, w=0.5):
    p, q = pos(play, a, t), pos(play, b, t)
    return [p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w]


def pts_at(play, ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(play, i, min(PL[play]['duration'], max(0.0, pt))))
    return out + list(extra)


def tmc(play, rm, t0, t1, ids_fn, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), widen_only=True, aspect=ASPECT,
        dmin=6.0, max_speed=1.8, max_zoom=0.14, z=0.6):
    """E2A TACTICAL MASTER CAMERA V3: keys from t0 to t1 (shot seconds). ids_fn(pt) -> (ids, extra 3D points). Each sample is
    solved over the union of the required points NOW and `look` seconds ahead (anticipation), then damped (speed/zoom caps)."""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            ids, extra = ids_fn(pt + la)
            P += pts_at(play, ids, pt + la, extra)
        samples.append((round(lt, 3), fit_orbit(P, yaw, pitch, fov, aspect, safe=safe, dmin=dmin, z=z)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=widen_only)


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def doors3(play, fr, to, clear=0.45):
    m = PL[play]['marks']
    return {'type': 'elevatorDoors', 'v': 3, 'doors': EL['doors'], 'cutter': 'O2', 'axis': EL['axis'], 'shutAt': r3(m['shut']), 'len': 1.5,
            'clearAfter': clear, 'from': r3(fr), 'to': r3(to)}


def dred(p, t0, t1, fr, to, decay=0.9):            # discreet red dashed defensive move, decaying
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': RED, 'dashed': True, 'trail': True, 'width': 0.1, 'decay': decay,
            'from': r3(fr), 'to': r3(to)}


def yel(p, t0, t1, fr, to, decay=1.0, width=0.13):  # continuous yellow offensive move, decaying
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': GOLD, 'dashed': False, 'trail': True, 'width': width, 'decay': decay,
            'from': r3(fr), 'to': r3(to)}


def lring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def lab(text, fr, to, size=56, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


TAKE_PITCH = float(os.environ.get('BXE3_TAKE_PITCH', '36'))
REQ = {}   # framing requirements per shot (phases), written by --req-out for scripts/tactical_framing.py check


def build(words, voice, music, hook='B'):
    global LINES
    LINES = HOOKS[hook] + LINES_TAIL
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 0.5)
    cuts = {'hook': 0.0, 'switch': s0('switch') - 0.12, 'box': s0('box') - 0.45, 'elev': s0('elev') - 0.2, 'cut': s0('cut') - 0.1,
            'opt1': s0('opt1') - 0.15, 'opt2': s0('opt2') - 0.02, 'take': s0('take') + 0.2, 'close': r3(t_end - 1.4)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.2, hi=1.3, rewind=False, **extra):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    # ---------------------------------------------------------------- 01 HOOK "Two screens. One defender." (closer TMC on the elevator)
    d = dur['hook']
    p0 = MA['through'] - 0.55
    rm = fit([[0, p0], [d, MA['shut'] + 0.25]], 0.3, 1.1)
    cam = tmc('A', rm, 0.0, d, lambda pt: (['O2', 'X2', 'O4', 'O5'], []), 20, 42, fov=48, safe=(0.05, 0.05, 0.24, 0.12), dmin=5.5)
    add('hook', '01 HOOK: two screens, one defender (inside the elevator, first frame = the cut)', 'A', rm, cam,
        [doors3('A', 0.0, d), lring('O2', 0.0, d), lring('X2', 0.0, d, RED)],
        [title(['TWO SCREENS.', 'ONE DEFENDER.'], [1], -0.25, d, y=TITLE_Y, size=108, noOut=True)], lo=0.0)
    # ---------------------------------------------------------------- 02 "But what if they switch?" X4 jumps out
    d = dur['switch']
    b0 = MB['decide'] - 0.1
    rm = [[0, b0], [d, min(MB['pass'] - 0.1, b0 + d * 0.9)]]
    cam = tmc('B', rm, 0.0, d, lambda pt: (['X4', 'O4', 'O2'], []), -12, 42, fov=50, safe=(0.09, 0.09, 0.24, 0.12), dmin=6.0)
    add('switch', '02 HOOK: BUT WHAT IF THEY SWITCH? (X4 jumps out)', 'B', rm, cam,
        [lring('X4', 0.0, d, RED), dred('X4', MB['decide'], MB['x4out'], 0.0, d, 0.8), lring('O2', 0.0, d), link('X4', 'O2', 0.35, d, RED)],
        [title(['BUT WHAT IF', 'THEY SWITCH?'], [1], 0.0, d, y=TITLE_Y, size=104)], hi=1.2)
    # ---------------------------------------------------------------- 03 BOX + STAGGER (one stable master camera; O2 and the screeners stay in)
    d = dur['box']
    t_st = L('box', 4, 'box')
    rw = 0.45
    e_pt0 = r3(min(MA['o3end'], MA['bump2'] + min(1.2, max(0.45, (d - L('box', 13, 'box') - 0.2) * 0.8))))
    rm = [[0, MB['pass'] - 0.2], [rw, 0.0]] + fit([[max(rw + 0.05, t_st - 0.9), 0.0], [L('box', 8, 'box') + 0.1, MA['bump1']],
                                                    [L('box', 13, 'box') + 0.2, MA['bump2']], [d, e_pt0]])
    t_b1, t_b2 = inv(rm, MA['bump1']), inv(rm, MA['bump2'])
    f1, f2 = facing('A', 'O4', 'X3', MA['bump1']), facing('A', 'O5', 'X3', MA['bump2'])
    ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
    cam_box = fit_orbit(pts_at('A', ALL, 0.0), 0, 34, 52, ASPECT, safe=SAFE)
    WR = pos('A', 'O3', MA['o3end'])
    stag = tmc('A', rm, max(rw + 0.1, t_st - 0.4), d, lambda pt: (['O3', 'X3', 'O4', 'O5', 'O2'], [(WR[0], WR[1], 0.0)]), 0, 36, fov=52)
    cam = [key(0, CAM_E), key(rw, {'type': 'orbit', **cam_box}, 'inOut'), key(max(rw + 0.1, t_st - 0.4) - 0.01, {'type': 'orbit', **cam_box})]
    stag[0]['ease'] = 'inOut'
    cam += stag
    add('box', '03 BOX + STAGGER: O3 off O4 then O5 to the right wing, X3 chases', 'A', rm, cam,
        [{'type': 'covHull', 'ids': ['O3', 'O4', 'O5', 'O2'], 'base': 0.0, 'color': GOLD, 'from': r3(rw + 0.05), 'to': r3(t_st + 0.3)},
         yel('O3', 1.1, MA['o3end'], t_st - 0.2, d, 1.0), dred('X3', 1.2, e_pt0, t_b1 - 0.7, d, 0.8),
         {'type': 'screen', 'player': 'O4', 'facing': f1, 'flat': True, 'from': r3(t_b1 - 0.4), 'to': r3(t_b1 + 0.5)},
         {'type': 'screen', 'player': 'O5', 'facing': f2, 'flat': True, 'from': r3(t_b2 - 0.4), 'to': r3(t_b2 + 0.5)},
         lring('X3', t_b1 - 0.5, d, RED)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('BOX', rw + 0.1, t_st - 0.1, 64), lab('STAGGER', t_b1 - 0.6, d - 0.1, 60)], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 04-05 ELEVATOR: one master camera OPEN -> CUT -> CLOSE -> SEPARATION
    YAW_E, PITCH_E = 14, 40
    d_e = dur['elev']
    t_op = L('elev', 7, 'elev')
    rm_e = fit([[0, e_pt0], [t_op + 0.2, MA['built'] + 0.1], [d_e, MA['cut'] + 0.3]])
    d_c = dur['cut']
    t_th, t_cl, t_fo = L('cut', 2, 'cut'), L('cut', 6, 'cut'), L('cut', 12, 'cut')
    # slow motion only where it shows something: O2 through the gap + the doors closing; then near real time for the separation
    rm_c = fit([[0, MA['cut'] + 0.3], [t_th + 0.25, MA['through']], [t_cl + 0.35, MA['shut'] + 0.05], [d_c, MA['pass'] - 0.25]], 0.3, 1.1)
    ids_el = lambda pt: (['O2', 'X2', 'O4', 'O5', 'O1'], [])
    # one solve over BOTH shots so the frame does not jump at the cut between them
    cam_e = tmc('A', rm_e, 0.0, d_e, ids_el, YAW_E, PITCH_E, fov=50)
    cam_c = tmc('A', rm_c, 0.0, d_c, ids_el, YAW_E, PITCH_E, fov=50)
    dmax = max(k['rig']['dist'] for k in cam_e + cam_c)
    for k in cam_e + cam_c:                 # same scale through the whole elevator (no zoom breathing between OPEN and SEPARATION)
        k['rig']['dist'] = r3(dmax)
    add('elev', '04 ELEVATOR OPEN: screeners set, the gap opens', 'A', rm_e, cam_e,
        [yel('O4', MA['o3end'] - 1.2, MA['doorA'], 0.0, t_op + 0.4, 0.7, 0.11), yel('O5', MA['o3end'] - 1.0, MA['doorB'], 0.0, t_op + 0.4, 0.7, 0.11),
         doors3('A', t_op - 0.4, d_e), lring('O2', t_op - 0.2, d_e), lring('X2', t_op - 0.2, d_e, RED)],
        [lab('OPEN', t_op - 0.3, d_e, 64)], lo=0.0)
    t_sh = inv(rm_c, MA['shut'])
    t_pa_c = inv(rm_c, MA['pass']) if rm_c[-1][1] > MA['pass'] else d_c
    add('cut', '05 CUT + CLOSE + SEPARATION (same camera)', 'A', rm_c, cam_c,
        [doors3('A', 0.0, d_c), lring('O2', 0.0, d_c), lring('X2', 0.0, d_c, RED),
         yel('O2', MA['cut'], MA['o2wing'], 0.0, t_sh + 0.5, 0.8), dred('X2', MA['shut'] - 0.2, MA['x2late'], t_sh - 0.1, d_c, 0.8),
         {'type': 'defSep', 'a': 'O2', 'b': 'X2', 'ref': r3(MA['through'] - 0.2), 'until': r3(MA['pass'] + 0.05), 'labelYaw': YAW_E,
          'from': r3(t_sh + 0.45), 'to': r3(d_c)}],
        [lab('CUT', 0.0, t_cl - 0.1, 64), lab('CLOSE', t_cl - 0.1, t_sh + 0.45, 64), lab('SEPARATION', t_sh + 0.45, d_c, 60)], lo=0.0)
    # ---------------------------------------------------------------- 06 OPTION 1: pass window -> catch -> shot with the rim and the arc in frame
    d = dur['opt1']
    t_fi, t_sh2, t_dr = L('opt1', 4, 'opt1'), L('opt1', 6, 'opt1'), L('opt1', 9, 'opt1')
    rm = fit([[0, MA['pass'] - 0.25], [t_fi + 0.05, MA['pass']], [t_sh2 + 0.1, MA['catch'] + 0.05], [t_dr + 0.1, MA['release']],
              [d, min(PL['A']['duration'] - 0.05, MA['make'] + 0.95)]], 0.3, 1.3)
    t_pa, t_ca, t_rl, t_mk = inv(rm, MA['pass']), inv(rm, MA['catch']), inv(rm, MA['release']), inv(rm, MA['make'])
    o2 = pos('A', 'O2', MA['release'])
    ARC = [(o2[0] * 0.5, (o2[1] + 1.575) * 0.5, 4.6)]

    def ids_o1(pt):
        if pt < MA['catch'] - 0.2:
            return (['O1', 'O2', 'X2'], [])
        return (['O2', 'X2'], RIM3 + ARC)                    # shot: shooter, closeout, rim and the arc
    cam = tmc('A', rm, 0.0, d, ids_o1, 24, 40, fov=50, look=(0.0, 0.4, 0.8))
    REQ['opt1'] = [{'ids': ['O1', 'O2', 'X2'], 'to': r3(t_ca - 0.2)}, {'ids': ['O2', 'X2'], 'rim': True, 'from': r3(t_ca)}]
    add('opt1', '06 OPTION 1: defender trails -> pass, catch, three (rim visible)', 'A', rm, cam,
        [lring('O2', 0.0, d), lring('X2', 0.0, t_rl + 0.3, RED), dred('X2', MA['x2stop'], MA['x2late'], 0.0, t_rl + 0.3, 0.8),
         lane('O1', 'O2', t_pa - 0.3, t_ca + 0.05, WHITE, 1.0),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [lab('OPTION 1 — SHOOTER', 0.0, d, 52),
         {'type': 'score', 'text': '+3', 'size': 120, 'y': 1300, 'from': r3(t_mk + 0.12), 'to': r3(min(d, t_mk + 1.1))}], lo=0.0, hi=1.31)
    # ---------------------------------------------------------------- 07 OPTION 2: cause (X4 leaves) -> consequence (space, O4, late X2) -> layup
    d = dur['opt2']
    rw = 0.45
    t_sw, t_sl, t_at = L('opt2', 4, 'opt2'), L('opt2', 10, 'opt2'), L('opt2', 13, 'opt2')
    rm = [[0, MA['make'] + 0.3]] + fit([[rw, MB['decide'] - 0.45], [t_sw + 0.5, MB['decide'] + 0.45], [t_sl + 0.15, MB['slip'] + 0.05],
                                       [t_at + 0.2, MB['catch']], [d, min(PL['B']['duration'] - 0.05, MB['make'] + 1.0)]])
    t_dc, t_pa, t_ca, t_mk, t_x4 = inv(rm, MB['decide']), inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['make']), inv(rm, MB['x4out'])
    o4n = pos('B', 'O4', MB['catch'])
    x5 = pos('B', 'X5', MB['catch'])
    adv = [o4n[0] * 0.6, o4n[1] * 0.6 + 1.575 * 0.4]
    r_adv = max(0.5, min(0.85, math.hypot(adv[0] - x5[0], adv[1] - x5[1]) - 0.75))

    def ids_o2(pt):
        if pt < MB['catch'] - 0.1:
            return (['O2', 'X4', 'O4', 'X2', 'O1'], RIM3[:1])
        return (['O4', 'X5', 'X2'], RIM3)
    cam = [key(0, CAM_D2)] + tmc('B', rm, rw, d, ids_o2, -14, 40, fov=50, look=(0.0, 0.4, 0.8))
    REQ['opt2'] = [{'ids': ['O2', 'X4', 'O4', 'X2'], 'rim': True, 'from': 0.6, 'to': r3(t_ca - 0.1)}, {'ids': ['O4', 'X5', 'X2'], 'rim': True, 'from': r3(t_ca)}]
    cam[1]['ease'] = 'inOut'
    add('opt2', '07 OPTION 2: X4 switches out, the inside space opens, O4 cuts, X2 late, layup', 'B', rm, cam,
        [link('X4', 'O4', rw + 0.05, t_dc + 0.2, WHITE), link('X4', 'O2', t_dc + 0.2, t_x4 + 0.2, RED),
         lring('X4', rw, t_x4 + 0.3, RED), dred('X4', MB['decide'], MB['x4out'], t_dc - 0.1, t_x4 + 0.3, 0.8),
         {'type': 'openSpace', 'at': [r3(adv[0]), r3(adv[1])], 'r': r3(r_adv), 'color': GOLD, 'from': r3(t_dc + 0.4), 'to': r3(t_ca + 0.1)},
         lring('O4', t_sl - 0.3, d), yel('O4', MB['slip'] - 0.2, MB['catch'], t_sl - 0.3, t_ca + 0.3, 0.9),
         dred('X2', MB['x2stop'] + 0.3, MB['x2late'], t_sl, t_mk, 0.8), lring('X5', t_pa, t_mk, RED, 0.9),
         lane('O1', 'O4', t_pa - 0.3, t_ca + 0.05, WHITE, 1.0),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.8, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         lab('SWITCH OUT', rw + 0.05, t_sl - 0.1, 56), lab('OPTION 2 — INSIDE CUT', t_sl - 0.1, d, 52),
         {'type': 'score', 'text': '+2', 'size': 120, 'y': 1300, 'from': r3(t_mk + 0.12), 'to': r3(min(d, t_mk + 1.1))}], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- 08 TAKEAWAY: concentrated stacked comparison (same camera both halves) + CTA
    d = dur['take']
    hold = 0.45
    ca, cb = MA['through'] - 0.1, MB['decide'] + 0.15
    ea_, eb_ = min(MA['release'] + 0.05, ca + (d - hold) * 0.75), min(MB['catch'] + 0.25, cb + (d - hold) * 0.75)
    rmA = [[0, ca], [d - hold, ea_], [d, ea_]]
    rmB = [[0, cb], [d - hold, eb_], [d, eb_]]
    P = []
    for t_ in (ca, (ca + ea_) / 2, ea_):
        P += pts_at('A', ['O2', 'X2', 'O4', 'O5'], t_)
    for t_ in (cb, (cb + eb_) / 2, eb_):
        P += pts_at('B', ['O2', 'X4', 'O4', 'X2'], t_)
    P += [(0.0, 1.575, 3.05), (0.0, 1.2, 3.05)]          # V3: the ring stays in both halves, below the label
    TOP = fit_orbit(P, 0, TAKE_PITCH, 50, 1080 / 960, safe=(0.04, 0.04, 0.17, 0.05))
    camT = [key(0, {'type': 'orbit', **TOP}), key(d, {'type': 'orbit', **TOP})]
    add('take', '08 TAKEAWAY: TRAILS -> SHOOTER / SWITCH OUT -> INSIDE CUT (same camera, scale, start)', 'A', rmA, camT,
        [lring('O2', 0.0, d, None, 1.1), lring('X2', 0.0, d, RED)],
        [lab('DEFENDER TRAILS → SHOOTER', 0.1, d, 44, 'gold', 70), lab('DEFENDER SWITCHES OUT → INSIDE CUT', 0.1, d, 44, 'gold', 1030)],
        lo=0.0, split={'play': 'B', 'remap': [[r3(a), r3(b)] for a, b in rmB], 'camera': camT, 'ratio': 0.5, 'seam': 'brand',
                       'ov3': [lring('O4', 0.0, d, None, 1.1), lring('X4', 0.0, d, RED)]})
    SP['take'] = speeds(rmA, 0.0, 1.3, 'take')
    # ---------------------------------------------------------------- 09 CLOSE: 1.4 s logo (the CTA line starts over the comparison)
    d = dur['close']
    add('close', '09 CLOSE: E2A logo (1.4 s)', 'A', [[0, ca], [d, ca]], [key(0, {'type': 'orbit', **TOP}), key(d, {'type': 'orbit', **TOP})], [],
        [{'type': 'scrim', 'opacity': 0.86, 'from': 0.0, 'to': r3(d)},
         title(['BOX ELEVATOR', 'MAKE THEM CHOOSE'], [0], 0.0, d, y=600, size=96),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': 0.0, 'to': r3(d)}], lo=0.0)

    kw = ['screens.', 'defender.', 'switch?', 'stagger', 'box.', 'screeners.', 'gap', 'through,', 'around.', 'trails,', 'shooter',
          'switches', 'slips', 'space.', 'choose.']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    hide = [[0.0, r3(cuts['box'])], [r3(cuts['take']), r3(s0('close') - 0.05)], [r3(cuts['close']), t_end]]
    ep = {'id': 'e2a-box-elevator-reel-v3', 'title': 'BOX ELEVATOR: TWO OPTIONS V3', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 48, 'subtitleHide': hide,
          'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='box-elevator-v3/voice.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    ap.add_argument('--nographics', action='store_true')
    ap.add_argument('--req-out', help='write the per-shot framing requirements for scripts/tactical_framing.py check')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    if a.nographics:
        for s in props['episode']['shots']:
            s['ov3'], s['screen'] = [], []
            if 'split' in s:
                s['split']['ov3'] = []
    json.dump(props, open(a.out, 'w'))
    if a.req_out:
        json.dump({'hook': {'ids': ['O2', 'X2', 'O4', 'O5']}, 'switch': {'ids': ['X4', 'O4', 'O2']},
                   'box': {'ids': ['O3', 'X3', 'O4', 'O5', 'O2'], 'from': 0.5}, 'elev': {'ids': ['O2', 'X2', 'O4', 'O5']},
                   'cut': {'ids': ['O2', 'X2', 'O4', 'O5']}, 'opt1': REQ['opt1'], 'opt2': REQ['opt2'],
                   'take': {'ids': ['O2', 'X2', 'O4', 'O5']}, 'take/split': {'ids': ['O4', 'X4', 'O2']}}, open(a.req_out, 'w'))
    print(json.dumps(meta))
