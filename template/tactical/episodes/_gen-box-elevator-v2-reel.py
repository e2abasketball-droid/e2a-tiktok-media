#!/usr/bin/env python3
"""E2A BASKETBALL - BOX ELEVATOR: TWO OPTIONS **V2** (owner brief 2026-12-06 19:33Z; V1 = _gen-box-elevator-reel.py, untouched).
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
PL = {'A': json.load(open(os.path.join(T, 'tactical', 'plays', 'bxe2-a-trail.json'))),
      'B': json.load(open(os.path.join(T, 'tactical', 'plays', 'bxe2-b-switch.json')))}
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
HOOKS = {'B': [('hook', 'Two screens. One defender. No easy way through.')],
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


def mid(play, a, b, t, w=0.5):
    p, q = pos(play, a, t), pos(play, b, t)
    return [p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w]


def follow(play, ids, rm, times, dist, pitch, yaw, fov=56, lean=(0.0, 0.0), z=0.6, ease='inOut'):
    """action-driven camera: orbit keys whose target is the centroid of `ids` at each play time (shot times via inv)"""
    out = []
    for pt in times:
        ps = [pos(play, i, pt) for i in ids]
        c = [sum(p[0] for p in ps) / len(ps) + lean[0], sum(p[1] for p in ps) / len(ps) + lean[1]]
        out.append(key(inv(rm, pt) if pt > rm[0][1] else 0.0, orb([r3(c[0]), r3(c[1]), z], dist, pitch, yaw, fov), ease))
    out[0]['at'] = 0.0
    out[0].pop('ease', None)
    return out


def doors2(play, fr, to, chaser='X2', sep_until=None):
    m = PL[play]['marks']
    o = {'type': 'elevatorDoors', 'v': 2, 'doors': EL['doors'], 'cutter': 'O2', 'axis': EL['axis'], 'shutAt': r3(m['shut']), 'len': 1.7,
         'from': r3(fr), 'to': r3(to)}
    if chaser:
        o['chaser'] = chaser
    if sep_until is not None:
        o['sepUntil'] = r3(sep_until)
    return o


def dred(p, play, t0, t1, fr, to):                       # discreet red dashed defensive movement, progressive (trail)
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': RED, 'dashed': True, 'trail': True, 'width': 0.12,
            'from': r3(fr), 'to': r3(to)}


def yel(p, play, t0, t1, fr, to, width=0.17):            # continuous progressive yellow arrow (drawn behind the player)
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': GOLD, 'dashed': False, 'trail': True, 'width': width,
            'from': r3(fr), 'to': r3(to)}


def build(words, voice, music, hook='B'):
    global LINES
    LINES = HOOKS[hook] + LINES_TAIL
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('close') + 0.55)
    hk = [k for k, _ in HOOKS[hook]]
    cuts = {hk[0]: 0.0}
    if hook == 'A':
        cuts['free'] = s0('free') - 0.1
    cuts.update({'switch': s0('switch') - 0.1, 'box': s0('box') - 0.4, 'elev': s0('elev') - 0.2, 'cut': s0('cut') - 0.1,
                 'opt1': s0('opt1') - 0.15, 'opt2': s0('opt2') - 0.5, 'take': s0('take') - 0.2, 'close': s0('close') - 0.1})
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    Le = lambda k, i, sh: r3(we(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.2, hi=1.3, rewind=False, **extra):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    # ---------------------------------------------------------------- HOOK (no frame-0 flash; starts inside the elevator)
    # stable framing on the elevator itself (O4, O5, the gap, X2 arriving): no whip pans in the first seconds
    CAMH = lambda pt: orb([r3(CC[0] - 0.2 + 0.25 * max(0.0, pt - MA['through'])), r3(CC[1] + 0.1 + 0.5 * max(0.0, pt - MA['through'])), 0.7], 8.6 - 0.6 * max(0.0, min(1.0, pt - MA['through'])), 44, 18, 56)
    if hook == 'B':
        d = dur['hook']
        p0 = MA['through'] - 0.6
        rm = fit([[0, p0], [L('hook', 2, 'hook'), MA['through'] - 0.15], [L('hook', 4, 'hook') + 0.2, MA['shut'] + 0.05], [d, MA['x2stop'] + 0.3]], 0.3, 1.1)
        add('hook', '01 HOOK B: two screens, one defender, no easy way through', 'A', rm,
            [key(0, CAMH(p0)), key(d * 0.55, CAMH(MA['shut'])), key(d, CAMH(MA['x2stop'] + 0.3), 'inOut')],
            [doors2('A', 0.0, d), mk('O4', 0.0, d), mk('O5', 0.0, d), mk('O2', 0.0, d), ring('X2', 0.0, d, RED, 0.9),
             dred('X2', 'A', MA['through'] - 0.6, MA['x2late'], 0.2, d)],
            [title(['TWO SCREENS.', 'ONE DEFENDER.'], [1], 0.0, L('hook', 4, 'hook') - 0.05, y=TITLE_Y, size=104, noOut=True),
             title(['NO EASY', 'WAY THROUGH.'], [1], L('hook', 4, 'hook') - 0.05, d, y=TITLE_Y, size=110, noOut=True),
             pin('X2', 'X2', 0.0, d, 'red')], lo=0.0)
        hook_end_pt = rm[-1][1]
    else:
        d = dur['trap']
        p0 = MA['through'] - 0.4
        rm = fit([[0, p0], [d, MA['x2stop'] + 0.1]], 0.3, 1.1)
        add('trap', '01 HOOK A: TRAP (inside the elevator)', 'A', rm, [key(0, CAMH(p0)), key(d, CAMH(MA['x2stop']), 'inOut')],
            [doors2('A', 0.0, d), mk('O4', 0.0, d), mk('O5', 0.0, d), mk('O2', 0.0, d), ring('X2', 0.0, d, RED, 0.9)],
            [title(['TRAP', 'THE DEFENDER.'], [0], 0.0, d, y=TITLE_Y, size=118, noOut=True), pin('X2', 'X2', 0.0, d, 'red')], lo=0.0)
        a0 = rm[-1][1]
        d = dur['free']
        rm = [[0, a0], [d, min(MA['catch'] - 0.05, a0 + d * 1.0)]]
        add('free', '02 HOOK A: FREE (separation, window)', 'A', rm, follow('A', ['O2', 'X2'], rm, [a0, rm[-1][1]], 9.6, 44, 24),
            [doors2('A', 0.0, d), ring('O2', 0.0, d, GOLD, 0.95, True), ring('X2', 0.0, d, RED, 0.85)],
            [title(['FREE', 'THE SHOOTER.'], [0], 0.0, d, y=TITLE_Y, size=118, noOut=True)], hi=1.2)
        hook_end_pt = rm[-1][1]
    # ---------------------------------------------------------------- "But what if they switch?" X4 jumps out (teaser)
    d = dur['switch']
    b0 = MB['decide'] - 0.05
    rm = [[0, b0], [d, min(MB['pass'] - 0.15, b0 + d * 0.95)]]
    add('switch', '02 HOOK: BUT WHAT IF THEY SWITCH? (X4 jumps out)', 'B', rm, follow('B', ['X4', 'O4'], rm, [b0, rm[-1][1]], 9.4, 44, -12),
        [ring('X4', 0.0, d, RED, 0.95, True), dred('X4', 'B', MB['decide'], MB['x4out'], 0.0, d), mk('O4', 0.0, d), mk('O2', 0.0, d),
         link('X4', 'O2', 0.3, d, RED)],
        [title(['BUT WHAT IF', 'THEY SWITCH?'], [1], 0.0, d, y=TITLE_Y, size=104), pin('X4', 'X4', 0.0, d, 'red')], hi=1.2)
    # ---------------------------------------------------------------- BOX + STAGGER: camera follows O3 + X3 to the right wing
    d = dur['box']
    t_st, t_fi = L('box', 4, 'box'), L('box', 12, 'box')
    rw = 0.45
    e_pt0 = r3(min(MA['o3end'], MA['bump2'] + min(1.2, max(0.45, (d - L('box', 13, 'box') - 0.2) * 0.8))))   # box -> elevator hand-off
    rm = [[0, MB['pass'] - 0.2], [rw, 0.0]] + fit([[max(rw + 0.05, t_st - 0.9), 0.0], [L('box', 8, 'box') + 0.1, MA['bump1']],
                                                    [L('box', 13, 'box') + 0.2, MA['bump2']], [d, e_pt0]])
    t_b1, t_b2 = inv(rm, MA['bump1']), inv(rm, MA['bump2'])
    f1, f2 = facing('A', 'O4', 'X3', MA['bump1']), facing('A', 'O5', 'X3', MA['bump2'])
    CAM_SET = orb([0.0, 5.6, 0.0], 14.2, 30, 0, 60)
    cam = [key(0, CAM_E), key(rw, CAM_SET, 'inOut'), key(max(rw + 0.1, t_st - 0.3), CAM_SET)]
    for pt in (0.9, MA['bump1'], MA['bump2'], e_pt0):
        c = mid('A', 'O3', 'X3', pt, 0.4)
        lk = 0.55 if pt < MA['bump2'] else 0.85                     # early: lean to the court centre (box readable); late: stay on O3 + X3
        c = [lk * c[0], 0.6 * c[1] + 0.4 * 5.0]
        cam.append(key(max(t_st, inv(rm, pt)), orb([r3(c[0]), r3(c[1]), 0.5], 12.2, 36, 0, 58), 'inOut'))
    cam = sorted({k['at']: k for k in cam}.values(), key=lambda k: k['at'])
    add('box', '04 BOX + STAGGER: O3 off O4 then O5 to the right wing (X3 lag chase)', 'A', rm, cam,
        [{'type': 'covHull', 'ids': ['O3', 'O4', 'O5', 'O2'], 'base': 0.0, 'color': GOLD, 'from': r3(rw + 0.05), 'to': r3(t_st + 0.4)},
         *[mk(p, rw + 0.05, d) for p in ('O1', 'O2', 'O3', 'O4', 'O5')],
         yel('O3', 'A', 1.1, MA['o3end'], t_st - 0.3, d), dred('X3', 'A', 1.2, e_pt0, t_b1 - 0.6, d),
         {'type': 'screen', 'player': 'O4', 'facing': f1, 'flat': True, 'from': r3(t_b1 - 0.45), 'to': r3(t_b1 + 0.55)},
         ring('X3', t_b1 - 0.5, d, RED, 0.85),
         {'type': 'screen', 'player': 'O5', 'facing': f2, 'flat': True, 'from': r3(t_b2 - 0.45), 'to': r3(t_b2 + 0.55)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         chip('BOX', rw + 0.1, t_st, 'gold', CHIP_Y, 62),
         chip('SCREEN 1', t_b1 - 0.45, t_b1 + 0.5, 'gold', CHIP_Y, 56), chip('SCREEN 2', t_b2 - 0.45, t_b2 + 0.5, 'gold', CHIP_Y, 56),
         focus('O3', t_st, d, 480, 0.26)], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- ELEVATOR OPEN: screeners reposition, the gap opens
    d = dur['elev']
    t_wt, t_op = L('elev', 2, 'elev'), L('elev', 7, 'elev')
    rm = fit([[0, e_pt0], [t_wt + 0.3, MA['o3end'] + 0.2], [t_op + 0.2, MA['built'] + 0.1], [d, MA['cut'] + 0.3]])
    CAMC = lambda pt, dd=9.2: orb([*[r3(v) for v in mid('A', 'O4', 'O5', pt)], 0.6], dd, 44, 16, 56)
    c3 = mid('A', 'O3', 'O5', e_pt0, 0.35)
    add('elev', '05 ELEVATOR: O3 reaches the wing, screeners reposition, the gap opens', 'A', rm,
        [key(0, orb([r3(c3[0]), r3(0.6 * c3[1] + 0.4 * 5.0), 0.5], 12.4, 36, 0, 58)), key(t_wt + 0.3, CAMC(MA['o3end'] + 0.2, 10.2), 'inOut'),
         key(t_op, CAMC(MA['setup'], 9.4), 'inOut'), key(d, CAMC(MA['cut'] + 0.3, 9.0), 'linear')],
        [yel('O3', 'A', 1.1, MA['o3end'], 0.0, t_wt + 0.6), ring('X3', 0.0, t_wt + 0.3, RED, 0.85), dred('X3', 'A', 1.2, MA['o3end'] + 0.3, 0.0, t_wt + 0.6),
         yel('O4', 'A', MA['o3end'] - 1.2, MA['doorA'], 0.0, t_op + 0.5, 0.13), yel('O5', 'A', MA['o3end'] - 1.0, MA['doorB'], 0.0, t_op + 0.5, 0.13),
         mk('O4', 0.0, d), mk('O5', 0.0, d), mk('O2', 0.0, d), doors2('A', t_op - 0.3, d, chaser=None), ring('X2', t_op, d, RED, 0.85),
         link('X2', 'O2', 0.2, d, WHITE)],
        [chip('WATCH THE SCREENERS', 0.1, t_op - 0.1, 'white', CHIP_Y, 48), chip('OPEN THE GAP', t_op - 0.1, d, 'gold', CHIP_Y, 60),
         pin('X2', 'X2', t_op, d, 'red')], lo=0.0)
    # ---------------------------------------------------------------- CUT + CLOSE: O2 through, doors close, X2 forced around
    d = dur['cut']
    t_th, t_cl, t_ar = L('cut', 2, 'cut'), L('cut', 6, 'cut'), L('cut', 15, 'cut')
    t_fo = L('cut', 12, 'cut')                                   # "forcing": rewind + replay of X2's detour from above
    rm1 = fit([[0, MA['cut'] + 0.3], [t_th + 0.2, MA['through']], [t_fo - 0.35, MA['shut'] + 0.12]], 0.25, 1.2)
    rp0 = MA['through'] - 0.35
    rm = rm1 + fit([[t_fo - 0.05, rp0], [d, MA['pass'] - 0.3]], 0.25, 1.2)[0:]
    t_rw0, t_rw1 = t_fo - 0.35, t_fo - 0.05
    cam = follow('A', ['O2', 'X2', 'O5'], rm1, [MA['cut'] + 0.3, MA['through'], MA['shut'] + 0.12], 9.2, 44, 18)
    cx = mid('A', 'X2', 'O5', MA['shut'], 0.5)
    CAMX = orb([r3(cx[0]), r3(cx[1]), 0.4], 8.6, 22, 30, 56)
    cam += [key(t_rw1, CAMX, 'inOut'), key(d, orb([r3(cx[0] - 0.4), r3(cx[1] + 0.3), 0.4], 8.4, 24, 32, 56), 'linear')]
    add('cut', '06 CUT + CLOSE: doors close behind O2, X2 forced around (separation)', 'A', rm, cam,
        [doors2('A', 0.0, d, 'X2'), mk('O4', 0.0, d), mk('O5', 0.0, d), ring('O2', 0.0, d, GOLD, 0.95, True), ring('X2', 0.0, d, RED, 0.9),
         yel('O2', 'A', MA['cut'], MA['o2wing'], 0.0, d), dred('X2', 'A', MA['cut'], MA['x2late'], 0.2, d)],
        [chip('CUT', 0.0, t_cl - 0.1, 'gold', CHIP_Y, 64), chip('CLOSE THE GAP', t_cl - 0.1, t_ar - 0.3, 'white', CHIP_Y, 56),
         chip('GO AROUND', t_ar - 0.3, d, 'white', CHIP_Y, 56), pin('X2', 'X2', 0.0, d, 'red'),
         {'type': 'micro', 'text': 'SLOW MOTION', 'y': 1520, 'from': 0.0, 'to': r3(t_cl)},
         {'type': 'rewind', 'label': 'REPLAY', 'from': r3(t_rw0), 'to': r3(t_rw1 + 0.05)}], lo=0.0, rewind=True)
    # ---------------------------------------------------------------- OPTION 1: trail -> find the shooter, late contest, +3 after the make
    d = dur['opt1']
    t_tr, t_fi, t_sh, t_dr = L('opt1', 2, 'opt1'), L('opt1', 4, 'opt1'), L('opt1', 6, 'opt1'), L('opt1', 9, 'opt1')
    rm = fit([[0, MA['pass'] - 0.3], [t_fi + 0.05, MA['pass']], [t_sh + 0.1, MA['catch'] + 0.05], [t_dr + 0.1, MA['release']],
              [d, min(PL['A']['duration'] - 0.05, MA['make'] + 0.45)]], 0.3, 1.3)
    t_pa, t_ca, t_rl, t_mk = inv(rm, MA['pass']), inv(rm, MA['catch']), inv(rm, MA['release']), inv(rm, MA['make'])
    cam = follow('A', ['O2', 'X2'], rm, [MA['pass'] - 0.3, MA['catch'], MA['release']], 10.6, 40, 26)
    cam.append(key(d, orb([*[r3(v) for v in mid('A', 'O2', 'X2', MA['release'], 0.3)], 1.0], 9.6, 40, 26, 56), 'inOut'))
    add('opt1', '07 OPTION 1: trail, find the shooter, late contest, three', 'A', rm, cam,
        [ring('O2', 0.0, d, GOLD, 0.95), ring('X2', 0.0, t_rl + 0.3, RED, 0.85), dred('X2', 'A', MA['x2stop'], MA['x2late'], 0.0, t_rl + 0.4),
         doors2('A', 0.0, t_pa, 'X2', sep_until=MA['pass']),
         lane('O1', 'O2', t_pa - 0.35, t_ca + 0.1, WHITE, 1.0),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.8, 'color': GOLD, 'from': r3(t_mk - 0.05), 'to': r3(d)}],
        [chip('DEFENDER TRAILS', 0.0, t_ca, 'white', CHIP_Y, 54), chip('SHOOTER', t_ca, d, 'gold', CHIP_Y, 64),
         pin('X2', 'X2', 0.0, t_ca, 'red'), {'type': 'score', 'text': '+3', 'y': 560, 'from': r3(t_mk + 0.05), 'to': r3(d)}], lo=0.0, hi=1.31)
    # ---------------------------------------------------------------- OPTION 2: responsibility transfer, interior advantage, layup, +2 after
    d = dur['opt2']
    rw = 0.45
    t_sw, t_sl, t_at = L('opt2', 4, 'opt2'), L('opt2', 10, 'opt2'), L('opt2', 13, 'opt2')
    rm = [[0, MA['make'] + 0.3]] + fit([[rw, MB['decide'] - 0.45], [t_sw + 0.5, MB['decide'] + 0.45], [t_sl + 0.15, MB['slip'] + 0.05],
                                       [t_at + 0.2, MB['catch']], [d, min(PL['B']['duration'] - 0.05, MB['make'] + 0.45)]])
    t_dc, t_pa, t_ca, t_mk = inv(rm, MB['decide']), inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['make'])
    o4n = pos('B', 'O4', MB['catch'])
    x5 = pos('B', 'X5', MB['catch'])
    # interior advantage = the space between O4 and the rim, pulled AWAY from X5 (it never covers the helper)
    adv = [o4n[0] * 0.6 + 0.0 * 0.4, o4n[1] * 0.6 + 1.575 * 0.4]
    dx, dy = adv[0] - x5[0], adv[1] - x5[1]
    dd = math.hypot(dx, dy) or 1
    r_adv = max(0.55, min(0.95, dd - 0.7))
    cam = [key(0, CAM_D2), key(rw, orb([*[r3(v) for v in mid('B', 'X4', 'O4', MB['decide'])], 0.6], 9.6, 44, -12, 56), 'inOut')]
    for pt in (MB['slip'], MB['catch'], MB['make']):
        c = mid('B', 'O4', 'X5', pt, 0.35)
        cam.append(key(inv(rm, pt), orb([r3(c[0]), r3(c[1]), 0.8], 8.8, 42, -14, 56), 'inOut'))
    add('opt2', '08 OPTION 2: X4 switches out, O4 slips (X5 helps), O1 -> O4, layup', 'B', rm, cam,
        [link('X4', 'O4', rw + 0.05, t_dc + 0.15, WHITE), link('X4', 'O2', t_dc + 0.15, t_ca, RED),
         ring('X4', rw, t_ca, RED, 0.9), dred('X4', 'B', MB['decide'], MB['x4out'], rw, t_ca),
         {'type': 'openSpace', 'at': [r3(adv[0]), r3(adv[1])], 'r': r3(r_adv), 'color': GOLD, 'from': r3(t_sl - 0.2), 'to': r3(t_ca + 0.15)},
         ring('O4', t_sw, d, GOLD, 0.95, True), yel('O4', 'B', MB['slip'] - 0.2, MB['catch'], t_sl - 0.3, t_ca + 0.3),
         dred('X5', 'B', MB['slip'], MB['release'], t_sl, t_mk), ring('X5', t_sl, t_mk, RED, 0.8),
         lane('O1', 'O4', t_pa - 0.35, t_ca + 0.1, WHITE, 1.0),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.9, 'color': GOLD, 'from': r3(t_mk - 0.05), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         chip('DEFENDER SWITCHES OUT', rw, t_sl, 'white', CHIP_Y, 50), pin('X4', 'X4', rw, t_ca, 'red'),
         chip('INSIDE CUT', t_sl, d, 'gold', CHIP_Y, 62), {'type': 'score', 'text': '+2', 'y': 560, 'from': r3(t_mk + 0.05), 'to': r3(d)}],
        lo=0.0, rewind=True)
    # ---------------------------------------------------------------- TAKEAWAY: closer stacked comparison + labels + short pause
    d = dur['take']
    hold = 0.5
    ca, cb = MA['through'] - 0.1, MB['decide'] + 0.2
    ea_, eb_ = min(MA['release'] + 0.1, ca + (d - hold) * 0.9), min(MB['catch'] + 0.25, cb + (d - hold) * 0.9)
    rmA = [[0, ca], [d - hold, ea_], [d, ea_]]
    rmB = [[0, cb], [d - hold, eb_], [d, eb_]]
    TOPA = orb([1.9, 4.7, 0.0], 8.8, 12, 0, 56)            # +x reads on the LEFT at yaw 0: O2's wing and the gap both in frame
    TOPB = orb([1.6, 4.3, 0.0], 8.8, 12, 0, 56)
    add('take', '09 TAKEAWAY: stacked TRAIL -> SHOOTER / SWITCH OUT -> INSIDE CUT', 'A', rmA, [key(0, TOPA), key(d, TOPA)],
        [ring('O2', 0.0, d, GOLD, 0.9), ring('X2', 0.0, d, RED, 0.8), doors2('A', 0.0, d, 'X2'),
         lane('O1', 'O2', max(0.0, inv(rmA, MA['pass']) - 0.3) if ea_ > MA['pass'] else d - 0.6, d, WHITE, 1.0)],
        [chip('DEFENDER TRAILS  →  SHOOTER', 0.1, d, 'gold', 120, 46), chip('DEFENDER SWITCHES OUT  →  INSIDE CUT', 0.1, d, 'gold', 1080, 46)],
        lo=0.0, split={'play': 'B', 'remap': [[r3(a), r3(b)] for a, b in rmB], 'camera': [key(0, TOPB), key(d, TOPB)], 'ratio': 0.5, 'seam': 'brand',
                       'ov3': [ring('O4', 0.0, d, GOLD, 0.9), ring('X4', 0.0, d, RED, 0.8), dred('X4', 'B', MB['decide'], MB['x4out'], 0.0, d),
                               lane('O1', 'O4', max(0.0, inv(rmB, MB['pass']) - 0.3) if eb_ > MB['pass'] else d - 0.6, d, WHITE, 1.0)]})
    SP['take'] = speeds(rmA, 0.0, 1.3, 'take')
    # ---------------------------------------------------------------- CLOSE (short end card over the last action)
    d = dur['close']
    pe = min(PL['A']['duration'] - 0.05, MA['make'] + 0.6)
    add('close', '10 CLOSE: E2A end card', 'A', [[0, pe - 0.3], [d, pe]], [key(0, CAM_A), key(d, CAM_A)], [],
        [{'type': 'scrim', 'opacity': 0.8, 'from': 0.0, 'to': r3(d)},
         title(['BOX ELEVATOR', 'MAKE THEM CHOOSE'], [0], 0.05, d, y=560, size=100, sub='Follow for more European basketball.'),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': 0.1, 'to': r3(d)}], lo=0.0)

    kw = ['screens.', 'defender.', 'switch?', 'stagger', 'box.', 'screeners.', 'gap', 'through,', 'around.', 'trails,', 'shooter',
          'switches', 'slips', 'space.', 'choose.']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    hide = [[0.0, r3(cuts['box'])], [r3(cuts['take']), t_end]]
    ep = {'id': 'e2a-box-elevator-reel-v2', 'title': 'BOX ELEVATOR: TWO OPTIONS V2', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 48, 'subtitleHide': hide,
          'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words'); ap.add_argument('--synthetic', action='store_true'); ap.add_argument('--voice', default='box-elevator/silence.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    ap.add_argument('--hook', default='B', choices=['A', 'B'])
    ap.add_argument('--nographics', action='store_true', help='diagnostic: strip every ov3/screen item (preview C)')
    a = ap.parse_args()
    LINES = HOOKS[a.hook] + LINES_TAIL
    words = synthetic() if a.synthetic else json.load(open(a.words))
    props, meta = build(words, a.voice, a.music, a.hook)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    if a.nographics:
        for s in props['episode']['shots']:
            s['ov3'], s['screen'] = [], []
            if 'split' in s:
                s['split']['ov3'] = []
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
