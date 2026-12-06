#!/usr/bin/env python3
"""E2A BASKETBALL - BOX ELEVATOR: TWO OPTIONS (owner brief 2026-12-06 15:42Z). Vertical 9:16 reel, 1080x1920, 30 fps, ~40 s.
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
PL = {'A': json.load(open(os.path.join(T, 'tactical', 'plays', 'bxe-a-trail.json'))),
      'B': json.load(open(os.path.join(T, 'tactical', 'plays', 'bxe-b-switch.json')))}
MA, MB = PL['A']['marks'], PL['B']['marks']
EL = PL['A']['elevator']
GOLD, WHITE, RED, ICE = '#C9A24D', '#FFFFFF', '#E5483A', '#C8ECFF'
TITLE_Y, CHIP_Y, CHIP2_Y, SUB_Y = 190, 330, 405, 1610

LINES = [('trap', 'TRAP the defender.'),
         ('free', 'FREE the shooter.'),
         ('switch', 'But what if they switch?'),
         ('box', 'Start in a box. Three uses a stagger screen from four and five, clearing out to the opposite wing.'),
         ('elev', 'Now watch the screeners. They reposition, opening a gap for two to cut straight through.'),
         ('opt1', 'If the defender trails, the doors close behind him. One finds two for the open three.'),
         ('opt2', 'But if the defence switches out to the shooter, four slips inside. Read the rotation and attack the rim.'),
         ('take', 'Same setup. Two threats. Make the defence choose.'),
         ('close', 'Follow for more European basketball.')]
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


def build(words, voice, music):
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 1.6)
    cuts = {'trap': 0.0, 'free': s0('free') - 0.1, 'switch': s0('switch') - 0.1, 'box': s0('box') - 0.45, 'elev': s0('elev') - 0.2,
            'opt1': s0('opt1') - 0.15, 'opt2': s0('opt2') - 0.55, 'take': s0('take') - 0.25, 'close': s0('close') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.2, hi=1.3, rewind=False, **extra):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    # 01 HOOK "TRAP the defender." — starts INSIDE the elevator: O2 between O4 and O5, X2 chasing; 0.15 s micro freeze,
    #    then the doors shut behind O2 (live corridor graphic), controlled punch-in on the decisive moment
    d = dur['trap']
    p0 = MA['through'] - 0.32
    rm = [[0, p0], [0.15, p0], [d, min(MA['x2stop'] + 0.12, p0 + (d - 0.15) * 0.95)]]
    add('trap', '01 HOOK: TRAP (inside the elevator, doors shut)', 'A', rm, [key(0, CAM_HOOK), key(0.15, CAM_HOOK), key(d, CAM_HOOK2, 'inOut')],
        [doors(0.0, d, MA['shut']), ring('O2', 0.0, d, GOLD, 0.95, True), ring('X2', 0.0, d, RED, 0.9), mk('O4', 0.0, d), mk('O5', 0.0, d),
         route('O2', 'A', MA['cut'], MA['o2wing'], 0.0, d, GOLD, False)],
        [{'type': 'flash', 'from': 0.0, 'to': 0.08}, title(['TRAP', 'THE DEFENDER.'], [0], 0.0, d, y=TITLE_Y, size=118, noOut=True),
         pin('X2', 'X2', 0.0, d, 'red'), focus('X2', 0.15, d, 420, 0.38)], lo=0.0)
    # 02 HOOK "FREE the shooter." — O2 arrives on the wing with separation, the passing window opens (no shot yet)
    d = dur['free']
    a0 = rm[-1][1]
    rm = [[0, a0], [d, min(MA['catch'] - 0.05, a0 + d * 1.1)]]
    add('free', '02 HOOK: FREE (separation + window, no finish)', 'A', rm, [key(0, CAM_D), key(d, CAM_D2, 'linear')],
        [doors(0.0, d, MA['shut']), ring('O2', 0.0, d, GOLD, 0.95, True), ring('X2', 0.0, d, RED, 0.85),
         {'type': 'separation', 'a': 'O2', 'b': 'X2', 'color': GOLD, 'from': 0.1, 'to': r3(d)}, lane('O1', 'O2', 0.25, d, WHITE, 1.3)],
        [title(['FREE', 'THE SHOOTER.'], [0], 0.0, d, y=TITLE_Y, size=118, noOut=True)], hi=1.2)
    # 03 HOOK "But what if they switch?" — option 2 teaser: X4 leaves O4 and sprints to the shooter (no inside pass shown)
    d = dur['switch']
    b0 = MB['decide'] - 0.05
    rm = [[0, b0], [d, min(MB['pass'] - 0.15, b0 + d * 0.95)]]
    add('switch', '03 HOOK: BUT WHAT IF THEY SWITCH? (X4 jumps out)', 'B', rm, [key(0, CAM_E), key(d, orb([1.6, 4.8, 0.6], 10.4, 44, -10, 58), 'linear')],
        [ring('X4', 0.0, d, RED, 0.95, True), route('X4', 'B', MB['decide'], MB['x4out'], 0.0, d, WHITE, True), ring('O2', 0.0, d, GOLD, 0.85),
         link('X4', 'O2', 0.3, d, RED)],
        [title(['BUT WHAT IF', 'THEY SWITCH?'], [1], 0.0, d, y=TITLE_Y, size=104), pin('X4', 'X4', 0.0, d, 'red')], hi=1.2)
    # 04 BOX + STAGGER — tactical rewind to the set; BOX shape; O3's progressive route; SCREEN 1 then SCREEN 2 (never both)
    d = dur['box']
    t_box, t_st, t_fo, t_fi, t_cl = L('box', 0, 'box'), L('box', 4, 'box'), L('box', 7, 'box'), L('box', 12, 'box'), L('box', 13, 'box')
    rw = 0.5
    rm = [[0, MB['pass'] - 0.2], [rw, 0.0]] + fit([[max(rw + 0.05, t_st - 0.9), 0.0], [L('box', 8, 'box') + 0.1, MA['bump1']], [L('box', 13, 'box') + 0.2, MA['bump2']], [d, MA['o3end'] + 0.25]])
    t_b1, t_b2 = inv(rm, MA['bump1']), inv(rm, MA['bump2'])
    f1, f2 = facing('A', 'O4', 'X3', MA['bump1']), facing('A', 'O5', 'X3', MA['bump2'])
    add('box', '04 BOX + STAGGER: O3 off O4 then O5 to the right wing', 'A', rm, [key(0, CAM_E), key(rw, CAM_A, 'inOut'), key(t_st, CAM_A), key(t_fi, CAM_B, 'inOut'), key(d, CAM_B2)],
        [{'type': 'covHull', 'ids': ['O3', 'O4', 'O5', 'O2'], 'base': 0.0, 'color': GOLD, 'from': r3(rw + 0.05), 'to': r3(t_st + 0.4)},
         *[mk(p, rw + 0.05, d) for p in ('O1', 'O2', 'O3', 'O4', 'O5')],
         route('O3', 'A', 1.15, MA['o3end'], t_st - 0.3, d, GOLD, False),
         {'type': 'screen', 'player': 'O4', 'facing': f1, 'from': r3(t_b1 - 0.45), 'to': r3(t_b1 + 0.55)},
         ring('X3', t_b1 - 0.5, t_b2 + 0.6, RED, 0.85),
         {'type': 'screen', 'player': 'O5', 'facing': f2, 'from': r3(t_b2 - 0.45), 'to': r3(t_b2 + 0.55)},
         link('X4', 'O3', t_b1 - 0.2, t_b1 + 0.6, WHITE), link('X5', 'O3', t_b2 - 0.2, t_b2 + 0.6, WHITE)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         chip('BOX FORMATION', rw + 0.1, t_st, 'gold', CHIP_Y, 58),
         chip('SCREEN 1', t_b1 - 0.45, t_b1 + 0.5, 'gold', CHIP_Y, 58), chip('SCREEN 2', t_b2 - 0.45, t_b2 + 0.5, 'gold', CHIP_Y, 58),
         chip('FIRST, CREATE THE DISTRACTION.', t_b2 + 0.55, d, 'white', CHIP_Y, 46), focus('O3', t_st, d, 460, 0.3)], lo=0.0, rewind=True)
    # 05 ELEVATOR REVEAL — screeners reposition (routes), the corridor opens, O2's diagonal through the gap
    d = dur['elev']
    t_wt, t_rp, t_op, t_cu = L('elev', 1, 'elev'), L('elev', 5, 'elev'), L('elev', 6, 'elev'), L('elev', 12, 'elev')
    rm = fit([[0, MA['o3end'] + 0.25], [t_op + 0.3, MA['built'] + 0.05], [t_cu - 0.1, MA['cut'] + 0.35], [d, MA['through'] - 0.3]])
    add('elev', '05 ELEVATOR: reposition, open the gap, O2 cuts', 'A', rm, [key(0, CAM_B2), key(t_wt + 0.2, CAM_C, 'inOut'), key(d, CAM_C2, 'linear')],
        [route('O4', 'A', MA['o3end'] - 1.3, MA['doorA'], 0.0, t_op + 0.6, WHITE, False), route('O5', 'A', MA['o3end'] - 1.1, MA['doorB'], 0.0, t_op + 0.6, WHITE, False),
         mk('O4', 0.0, d), mk('O5', 0.0, d), doors(t_rp, d, MA['shut']), ring('X2', t_op, d, RED, 0.85), ring('O2', t_op - 0.2, d, GOLD, 0.95, True),
         route('O2', 'A', MA['cut'], MA['o2wing'], t_op, d, GOLD, True, consume=True), link('X2', 'O2', t_cu - 0.4, d, RED)],
        [chip('WATCH THE SCREENERS', 0.1, t_op - 0.05, 'white', CHIP_Y, 48), chip('OPEN.', t_op - 0.05, t_cu - 0.1, 'gold', CHIP_Y, 74),
         chip('CUT.', t_cu - 0.1, d, 'gold', CHIP_Y, 74), pin('X2', 'X2', t_op, d, 'red'),
         {'type': 'micro', 'text': 'SLOW MOTION', 'y': 1520, 'from': r3(t_cu - 0.1), 'to': r3(d)}, focus('O2', t_op, d, 440, 0.32)], lo=0.0)
    # 06 OPTION 1 — the doors close behind O2, X2 shut out, separation before/after, window, catch and three
    d = dur['opt1']
    t_tr, t_cl, t_on, t_fd, t_op3, t_th = L('opt1', 3, 'opt1'), L('opt1', 6, 'opt1'), L('opt1', 9, 'opt1'), L('opt1', 10, 'opt1'), L('opt1', 14, 'opt1'), L('opt1', 15, 'opt1')
    t_tw = L('opt1', 11, 'opt1')
    rm = fit([[0, MA['through'] - 0.3], [t_cl + 0.3, MA['x2stop'] + 0.1], [t_fd + 0.2, MA['pass'] + 0.05], [t_tw + 0.3, MA['catch'] + 0.05],
              [t_op3 + 0.1, MA['release'] + 0.05], [t_th + 0.5, MA['make']], [d, min(PL['A']['duration'] - 0.05, MA['make'] + 0.4)]], 0.25, 1.35)
    t_sh, t_pa, t_ca, t_mk = inv(rm, MA['shut']), inv(rm, MA['pass']), inv(rm, MA['catch']), inv(rm, MA['make'])
    add('opt1', '06 OPTION 1: doors close, X2 trails, O1 -> O2, three', 'A', rm, [key(0, CAM_C2), key(t_sh + 0.3, CAM_C2), key(t_on, CAM_D, 'inOut'), key(d, CAM_D2, 'linear')],
        [doors(0.0, t_on + 0.4, MA['shut']), ring('X2', 0.0, d, RED, 0.9), ring('O2', 0.0, d, GOLD, 0.95), mk('O4', 0.0, t_on), mk('O5', 0.0, t_on),
         route('X2', 'A', MA['x2stop'], MA['x2late'], t_sh + 0.35, t_ca + 0.2, WHITE, True),
         {'type': 'separation', 'a': 'O2', 'b': 'X2', 'color': GOLD, 'from': r3(t_on - 0.3), 'to': r3(t_ca + 0.4)},
         lane('O1', 'O2', t_pa - 0.45, t_ca + 0.2, WHITE, 1.3), {'type': 'glow', 'player': 'O2', 'r': 1.1, 'color': GOLD, 'from': r3(t_ca - 0.4), 'to': r3(d)},
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.8, 'color': GOLD, 'from': r3(t_mk - 0.3), 'to': r3(d)}],
        [chip('OPTION 1', 0.0, t_cl - 0.05, 'gold', CHIP_Y, 58), chip('CLOSE THE DOORS', t_cl - 0.05, t_on - 0.1, 'white', CHIP_Y, 56),
         chip('DEFENDER TRAILS', t_on - 0.1, t_ca, 'white', CHIP_Y, 54), chip('FREE THE SHOOTER', t_ca, d, 'gold', CHIP_Y, 60),
         pin('X2', 'X2', 0.0, t_ca, 'red'), {'type': 'score', 'text': '+3', 'y': 560, 'from': r3(t_mk), 'to': r3(d)}, focus('O2', t_on, d, 460, 0.3)], lo=0.0, hi=1.36)
    # 07 OPTION 2 — tactical rewind to the same state, X4 anticipates and jumps out, the space behind him appears, O4 slips
    d = dur['opt2']
    rw = 0.5
    t_sw, t_sl, t_rd, t_at = L('opt2', 4, 'opt2'), L('opt2', 10, 'opt2'), L('opt2', 12, 'opt2'), L('opt2', 16, 'opt2')
    rm = [[0, MA['make'] + 0.3]] + fit([[rw, MB['decide'] - 0.5], [t_sw + 0.6, MB['decide'] + 0.45], [t_sl + 0.2, MB['slip'] + 0.05], [t_rd + 0.3, MB['catch']],
                                       [d, min(PL['B']['duration'] - 0.05, MB['make'] + 0.45)]])
    t_dc, t_pa, t_ca, t_mk = inv(rm, MB['decide']), inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['make'])
    o4n = pos('B', 'O4', MB['catch'])
    add('opt2', '07 OPTION 2: rewind, X4 switches out, O4 slips, O1 -> O4, layup', 'B', rm,
        [key(0, CAM_D2), key(rw, CAM_E, 'inOut'), key(t_sl, CAM_E), key(d, CAM_E2, 'inOut')],
        [doors(rw, t_sl, MB['shut']), link('X4', 'O4', rw + 0.05, t_dc + 0.05, WHITE), link('X4', 'O2', t_dc + 0.05, t_ca, RED),
         ring('X4', rw, d, RED, 0.9), route('X4', 'B', MB['decide'], MB['x4out'], t_dc - 0.1, t_pa + 0.3, WHITE, True),
         {'type': 'gapReveal', 'at': [r3(o4n[0] + 0.1), r3(o4n[1] + 0.2)], 'r': 1.05, 'trigger': {'id': 'X4', 'dist': 1.0, 'base': r3(MB['decide'])}, 'color': GOLD,
          'from': r3(t_dc), 'to': r3(t_ca + 0.5)},
         ring('O4', t_sw, d, GOLD, 0.95, True), route('O4', 'B', MB['slip'], MB['catch'], t_sl - 0.3, t_ca + 0.2, GOLD, False),
         lane('O1', 'O4', t_pa - 0.4, t_ca + 0.2, WHITE, 1.3), link('X2', 'O4', t_pa, t_ca + 0.6, RED),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.9, 'color': GOLD, 'from': r3(t_mk - 0.5), 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)}, chip('OPTION 2', rw, t_sw, 'gold', CHIP_Y, 58),
         chip('DEFENDER SWITCHES OUT', t_sw, t_sl, 'white', CHIP_Y, 52), pin('X4', 'X4', rw, t_ca, 'red'),
         chip('ATTACK THE RIM', t_sl, d, 'gold', CHIP_Y, 60), {'type': 'score', 'text': '+2', 'y': 560, 'from': r3(t_mk), 'to': r3(d)},
         focus('O4', t_sl, d, 460, 0.3)], lo=0.0, rewind=True)
    # 08 TAKEAWAY — stacked comparison, same orientation and scale: top option 1, bottom option 2
    d = dur['take']
    ca, cb = MA['through'] - 0.2, MB['through'] - 0.2
    rmA = [[0, ca], [d, min(MA['make'], ca + d * 0.75)]]
    rmB = [[0, cb], [d, min(MB['make'], cb + d * 0.75)]]
    TOP = orb([-0.15, 5.4, 0.0], 10.6, 10, 0, 58)
    add('take', '08 TAKEAWAY: stacked comparison TRAIL / SWITCH OUT', 'A', rmA, [key(0, TOP), key(d, TOP)],
        [doors(0.0, d, MA['shut']), ring('O2', 0.0, d, GOLD, 0.9), ring('X2', 0.0, d, RED, 0.8), lane('O1', 'O2', inv(rmA, MA['pass']) - 0.3, d, WHITE, 1.2)],
        [chip('TRAIL  →  OPEN THREE', 0.1, d, 'gold', 120, 50), chip('SWITCH OUT  →  ATTACK THE RIM', 0.1, d, 'gold', 1080, 50)],
        split={'play': 'B', 'remap': [[r3(a), r3(b)] for a, b in rmB], 'camera': [key(0, TOP), key(d, TOP)], 'ratio': 0.5, 'seam': 'brand',
               'ov3': [doors(0.0, d, MB['shut']), ring('O4', 0.0, d, GOLD, 0.9), ring('X4', 0.0, d, RED, 0.8),
                       lane('O1', 'O4', min(d - 0.4, max(0.0, inv(rmB, MB['pass']) - 0.3)) if rmB[-1][1] > MB['pass'] else d - 0.2, d, WHITE, 1.2)]})
    # 09 CLOSE
    d = dur['close']
    pe = min(PL['A']['duration'] - 0.05, MA['make'] + 0.6)
    add('close', '09 CLOSE: E2A end card', 'A', [[0, pe - 0.3], [d, pe]], [key(0, CAM_A), key(d, CAM_A)], [],
        [{'type': 'scrim', 'opacity': 0.8, 'from': 0.0, 'to': r3(d)},
         title(['BOX ELEVATOR', 'MAKE THEM CHOOSE'], [0], 0.05, d, y=560, size=100, sub='Follow for more European basketball.'),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': 0.15, 'to': r3(d)}], lo=0.0)

    kw = ['TRAP', 'FREE', 'stagger', 'screeners.', 'gap', 'close', 'switches', 'shooter,', 'shooter.', 'rim.', 'three.', 'choose.', 'box.']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    hide = [[0.0, r3(cuts['box'])], [r3(cuts['take']), t_end]]
    ep = {'id': 'e2a-box-elevator-reel-v1', 'title': 'BOX ELEVATOR: TWO OPTIONS', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 50, 'subtitleHide': hide,
          'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words'); ap.add_argument('--synthetic', action='store_true'); ap.add_argument('--voice', default='box-elevator/silence.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    words = synthetic() if a.synthetic else json.load(open(a.words))
    props, meta = build(words, a.voice, a.music)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
