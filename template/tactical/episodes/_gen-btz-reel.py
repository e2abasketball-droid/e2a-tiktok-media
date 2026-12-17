#!/usr/bin/env python3
"""E2A BASKETBALL - BREAK THE ZONE FROM WITHIN (owner brief 2026-12-06 10:54Z). Vertical 9:16 reel, 1080x1920, 30 fps, ~36-40 s.
One validated play: tactical/plays/btz-main.json (tactical/specs/_gen-btz.py, tools/btz_validate.py 23/23, reference fidelity PASS).
Composition Tactical3D (portrait). Court keeps the reference orientation in the tactical master: basket on the RIGHT, O2/O4
side at the TOP (orbit yaw 90).

Content framework (new for this reel, not the One Screen Two Reads one):
  PATTERN INTERRUPT (STOP, frozen zone with its two lines) -> BOLD CLAIM (flash-forward: the ball beats the first line, O4
  behind X4; no finish shown) -> VISUAL PROBLEM (tactical rewind to the set) -> TWO SCREENS (screen 1 graphics, replaced by
  screen 2 graphics, slow motion) -> DEFENSIVE BREAKDOWN (first line wall opens where the pass crosses it, X2/X4 attention,
  X4 steps up, the space behind him is revealed only after he has left it) -> FINAL PAYOFF (window freeze, bounce pass,
  layup; replay of the cause only, before/after hull) -> close.
Reusable components used: wall (zone line chain + pass crossing hole), gapReveal (space opens after the trigger defender
moves), covHull (before/after structure), covLink (attention lines), screen panel, passLane, route, ring, focus vignette.

  python3 tactical/episodes/_gen-btz-reel.py --synthetic --out /tmp/btz/props-preview.json      (silent animatic timing)
  python3 tactical/episodes/_gen-btz-reel.py --words W.json --voice V --music M --out props.json   (final)
"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {'A': json.load(open(os.path.join(T, 'tactical', 'plays', 'btz-main.json')))}
M = PL['A']['marks']
GOLD, WHITE, RED, ICE = '#C9A24D', '#FFFFFF', '#E5483A', '#C8ECFF'
SCR1_FACING, SCR2_FACING = 3.115, 0.47     # engine frame, O2 -> X1 / O2 -> X2 at the middle of each screen (from the dump)
FIRST, SECOND = ['X2', 'X1', 'X3'], ['X4', 'X5']

LINES = [('stop', 'STOP attacking the zone from the outside.'),
         ('within', 'Break it from within.'),
         ('a1', 'One passes to the wing, while two screens the first defender.'),
         ('a2', 'Then he changes the screening angle, targets the next defender, and opens a path into the middle.'),
         ('a3', 'The ball goes inside, forcing the defence to react.'),
         ('a4', 'As the low defender steps up, four cuts behind him. One more pass, and the offence has an advantage at the rim.'),
         ('a5', 'Two screens. Three passes. Break the structure, attack the space.'),
         ('close', 'Follow for more European basketball.')]
TITLE_Y, CHIP_Y, CHIP2_Y, SUB_Y = 170, 300, 372, 1640
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())

r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=90, fov=60: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}

# ------------------------------------------------------------------------------------------------------------ cameras
# engine frame: rim (0, 1.575); +x = top of the picture (O2/O4 side); yaw 90 = basket on the RIGHT; pitch = tilt from vertical
CAM_HOOK = orb([0.6, 4.6, 0.3], 13.5, 32, 92, 60)    # hook: elevated, close on the zone (five defenders big)
CAM_HOOK2 = orb([0.6, 4.6, 0.3], 12.6, 32, 92, 60)
CAM_A = orb([-0.4, 5.6, 0.0], 18.0, 26, 90, 64)       # A tactical master: all ten
CAM_A2 = orb([-0.2, 5.8, 0.0], 17.2, 28, 92, 64)
CAM_B = orb([-0.4, 6.8, 0.6], 13.2, 42, 110, 58)       # B screen detail (diagonal, from the O3/O5 side, half-court end)
CAM_B2 = orb([-0.6, 6.2, 0.6], 13.0, 42, 104, 58)
CAM_C = orb([-1.8, 5.9, 0.6], 13.0, 44, 120, 58)      # C interior entry: behind O3, both lines in depth
CAM_D = orb([1.4, 3.0, 0.9], 10.6, 48, 70, 58)        # D advantage finish: baseline-side diagonal, X4 / O4 / O2
CAM_D2 = orb([1.3, 2.4, 1.0], 9.2, 50, 64, 58)
CAM_TOP = orb([0.0, 4.6, 0.0], 14.5, 6, 90, 60)       # overhead replay (structure before / after)


def mk(p, fr, to):
    return {'type': 'marker', 'player': p, 'from': r3(fr), 'to': r3(to)}


def ring(p, fr, to, color=GOLD, size=0.9, pulse=False):
    return {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=GOLD, dashed=False):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'consume': True, 'from': r3(fr), 'to': r3(to)}


def wall(chain, fr, to, h=0.42, opacity=0.75, draw=0.3, color=ICE, **kw):
    return {'type': 'wall', 'chain': chain, 'h': h, 'opacity': opacity, 'draw': draw, 'rise': 0.25, 'color': color, 'grid': False, 'from': r3(fr), 'to': r3(to), **kw}


lane = lambda a, b, fr, to, color=WHITE, w=1.0: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': w, 'from': r3(fr), 'to': r3(to)}
link = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': r3(fr), 'to': r3(to)}


def chip(text, fr, to, tone='gold', y=CHIP_Y, size=50, align='center'):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': align, 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}


def pin(p, text, fr, to, tone='white', size=32):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': -34}


def title(lines, gold, fr, to, y=TITLE_Y, size=104, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


freeze = lambda fr, to, label='PAUSE': {'type': 'freeze', 'label': label, 'from': r3(fr), 'to': r3(to)}
focus = lambda p, fr, to, r=360, s=0.45: {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}


def inv(remap, pt):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(pt)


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


def line_words(words):
    res, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words)
    return res


def synthetic(wps=2.7, gap=0.35):
    """animatic timing before the take exists (Nathaniel ~2.6-2.8 words/s with tags)"""
    out, t = [], 0.08
    for k, text in LINES:
        for w in text.split():
            d = 0.14 + 0.032 * len(w)
            out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)})
            t += max(d, 1 / wps) + (0.26 if w.endswith(('.', '?')) else 0.1 if w.endswith(',') else 0)
            if w == 'STOP':
                t += 0.12
        t += gap
    return out


def build(words, voice, music):
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 1.7)
    cuts = {'stop': 0.0, 'inside': wd('stop', 1) - 0.08, 'within': s0('within') - 0.12, 'a1': s0('a1') - 0.75, 'a2': s0('a2') - 0.2,
            'a3': s0('a3') - 0.25, 'a4': s0('a4') - 0.2, 'a5': s0('a5') - 0.25, 'close': s0('close') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    LE = lambda k, sh: r3(e0(k) - cuts[sh])
    shots, SP = [], {}

    def add(sid, name, rm, cam, ov3, scr, lo=0.2, hi=1.3, rewind=False):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': 'A', 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': []})

    # 01 PATTERN INTERRUPT "STOP": frozen zone, both lines drawn instantly, huge STOP -------------------------------------
    d = dur['stop']
    t0 = 0.55
    add('stop', '01 HOOK: STOP (frozen zone, two lines)', [[0, t0], [d, t0]], [key(0, CAM_HOOK), key(d, CAM_HOOK2, 'linear')],
        [wall(FIRST, 0.0, d, draw=0.18, opacity=0.95), wall(SECOND, 0.06, d, draw=0.18, opacity=0.7)],
        [{'type': 'flash', 'from': 0.0, 'to': 0.1}, title(['STOP'], [0], 0.0, d, y=230, size=260, noOut=True)])
    # 02 BOLD CLAIM: flash-forward, the ball beats the first line (O3 -> O2 inside); the wall opens at the crossing ---------
    d = dur['inside']
    rm = [[0, M['pass2'] - 0.25], [d, min(M['catch2'] + 0.35, M['pass2'] - 0.25 + d)]]
    add('inside', '02 HOOK: flash-forward, ball inside the zone', rm, [key(0, CAM_C), key(d, orb([-1.2, 5.4, 0.6], 12.2, 44, 116, 58), 'linear')],
        [wall(FIRST, 0.0, d, draw=0.0, opacity=0.9, **{'pass': {'from': 'O3', 'to': 'O2'}, 'open': {'pt0': M['pass2'] + 0.15, 'pt1': M['catch2'], 'w': 1.6}, 'crack': {'dur': 0.4}}),
         wall(SECOND, 0.0, d, draw=0.0, opacity=0.55), ring('O2', 0.0, d, GOLD, 0.95, True), lane('O3', 'O2', 0.0, d, WHITE, 1.2)],
        [title(['STOP'], [0], 0.0, d, y=200, size=150, noOut=True), focus('O2', 0.0, d)])
    # 03 BOLD CLAIM: "Break it from within." O4 attacking the space behind X4 (no finish shown) ----------------------------
    d = dur['within']
    rm = [[0, M['catch3'] - 1.35], [d, M['catch3'] - 1.35 + d * 0.8]]
    add('within', '03 HOOK: O4 behind X4 (teaser)', rm, [key(0, CAM_D), key(d, CAM_D2, 'linear')],
        [{'type': 'gapReveal', 'at': [3.0, 1.9], 'r': 1.15, 'trigger': {'id': 'X4', 'dist': 1.0, 'base': 0.0}, 'color': GOLD, 'from': 0.0, 'to': r3(d)},
         ring('O4', 0.0, d, GOLD, 0.95, True), ring('X4', 0.0, d, WHITE, 0.85), route('O4', M['o4go'], M['catch3'], 0.0, d, GOLD, False)],
        [{'type': 'flash', 'from': 0.0, 'to': 0.08}, title(['BREAK IT', 'FROM WITHIN'], [1], 0.0, d, y=190, size=112)])
    # 04 rewind + FIRST ACTION: pass O1 -> O3, O1 to the upper wing, O2 screens X1 ---------------------------------------
    d = dur['a1']
    t_pa, t_sc, t_fd = L('a1', 1, 'a1'), L('a1', 6, 'a1'), L('a1', 8, 'a1')     # "passes", "screens", "first"
    rw = 0.55
    rm = [[0, M['catch3'] - 1.35 + dur['within'] * 0.8], [rw, 0.45], [rw + 0.05, 0.45], [t_pa, M['pass1'] - 0.05], [t_sc + 0.15, M['scr1'] + 0.05], [d, M['scr1'] + 0.55]]
    add('a1', '04 FIRST ACTION: pass to the wing + screen 1 on X1', rm, [key(0, CAM_D2), key(rw, CAM_A, 'inOut'), key(t_sc - 0.2, CAM_A2), key(d, CAM_B, 'inOut')],
        [wall(FIRST, rw, d, opacity=0.5), wall(SECOND, rw + 0.1, d, opacity=0.35),
         lane('O1', 'O3', t_pa - 0.3, inv(rm, M['catch1']) + 0.3, WHITE, 1.1),
         route('O1', M['pass1'], M['scr1'], t_pa - 0.1, d, WHITE, True), route('O2', 0.5, M['scr1'], rw + 0.3, d, GOLD, False),
         {'type': 'screen', 'player': 'O2', 'facing': SCR1_FACING, 'from': r3(inv(rm, M['scr1']) - 0.1), 'to': r3(d)},
         ring('X1', t_sc - 0.3, d, RED, 0.85), ring('O2', rw + 0.2, d, GOLD, 0.9)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         pin('O2', 'O2', rw + 0.2, d, 'gold', 30), pin('X1', 'X1', t_sc - 0.3, d, 'red', 30),
         chip('SCREEN 1', t_sc - 0.1, d, 'gold', CHIP_Y, 58), focus('O2', t_fd - 0.2, d, 420, 0.35)], rewind=True)
    # 05 SECOND SCREEN: new angle on X2 (slow motion), O1 back to the top, path into the middle --------------------------
    d = dur['a2']
    t_ch, t_tg, t_df, t_op, t_md = L('a2', 2, 'a2'), L('a2', 5, 'a2'), L('a2', 8, 'a2'), L('a2', 11, 'a2'), L('a2', 15, 'a2')
    rm = [[0, M['scr1'] + 0.55], [t_ch - 0.4, M['scr1End'] - 0.05], [t_tg, M['scr2'] - 0.2], [t_df + 0.5, M['scr2'] + 0.25], [t_op, M['scr2End']],
          [d, M['pass2'] - 0.12]]
    t_s2 = inv(rm, M['scr2'])
    add('a2', '05 SECOND SCREEN: new angle on X2, path into the middle', rm, [key(0, CAM_B), key(t_tg, CAM_B2, 'inOut'), key(d, CAM_B2)],
        [wall(FIRST, 0.0, d, opacity=0.45), route('O2', M['scr1End'], M['scr2'], t_ch - 0.2, t_op + 0.4, GOLD, False),
         route('O1', M['scr1End'], M['scr2End'], t_ch, d, WHITE, True),
         {'type': 'screen', 'player': 'O2', 'facing': SCR2_FACING, 'from': r3(t_s2 - 0.1), 'to': r3(t_op + 0.3)},
         ring('X2', t_tg - 0.1, t_op + 0.3, RED, 0.85), ring('O2', 0.0, d, GOLD, 0.9),
         {'type': 'openSpace', 'at': [0.4, 4.7], 'r': 0.9, 'rx': 1.3, 'angle': 0.2, 'color': GOLD, 'from': r3(t_op - 0.1), 'to': r3(d)},
         route('O2', M['scr2End'], M['pass2'] + 0.2, t_op, d, GOLD, False)],
        [chip('SCREEN 2', t_tg - 0.1, t_op + 0.2, 'gold', CHIP_Y, 58), pin('X2', 'X2', t_tg - 0.1, t_op + 0.2, 'red', 30),
         {'type': 'micro', 'text': 'SLOW MOTION', 'y': 1540, 'from': r3(t_tg), 'to': r3(t_df + 0.5)},
         chip('NEW ANGLE', t_tg + 0.1, t_op + 0.2, 'white', CHIP2_Y, 44), chip('PATH INTO THE MIDDLE', t_op + 0.1, d, 'white', CHIP_Y, 48),
         focus('O2', t_ch, d, 420, 0.35)], lo=0.0)
    # 06 BREAK THE FIRST LINE: two lines + gap, pass over the first line, wall opens at the crossing ---------------------
    d = dur['a3']
    t_bl, t_in, t_fo = L('a3', 1, 'a3'), L('a3', 3, 'a3'), L('a3', 4, 'a3')
    rm = [[0, M['pass2'] - 0.12], [t_bl + 0.25, M['pass2'] - 0.05], [t_in + 0.35, M['catch2']], [t_fo + 0.3, M['catch2'] + 0.12], [d, M['catch2'] + 0.55]]
    t_c2 = inv(rm, M['catch2'])
    add('a3', '06 BREAK THE FIRST LINE: O3 -> O2 inside', rm, [key(0, CAM_C), key(d, orb([-1.2, 5.4, 0.6], 12.2, 44, 116, 58), 'linear')],
        [wall(FIRST, 0.0, d, opacity=0.95, draw=0.25, **{'pass': {'from': 'O3', 'to': 'O2'}, 'open': {'pt0': M['pass2'] + 0.12, 'pt1': M['catch2'] + 0.1, 'w': 1.6}, 'crack': {'dur': 0.45}}),
         wall(SECOND, 0.1, d, opacity=0.75, draw=0.25),
         {'type': 'separation', 'a': 'X1', 'b': 'X4', 'color': WHITE, 'from': 0.15, 'to': r3(t_in)},
         lane('O3', 'O2', t_bl, t_c2 + 0.3, WHITE, 1.25), ring('O2', t_in - 0.2, d, GOLD, 0.95, True), ring('O3', 0.0, t_c2, WHITE, 0.85)],
        [freeze(0.05, t_bl + 0.25, 'TWO LINES'), chip('FIRST LINE · SECOND LINE', 0.05, t_bl + 0.25, 'white', CHIP_Y, 44),
         title(['BREAK THE', 'FIRST LINE'], [1], t_in - 0.15, d, y=TITLE_Y, size=100), {'type': 'micro', 'text': 'HIGH POST ENTRY', 'y': 1540, 'from': r3(t_c2 - 0.1), 'to': r3(d)},
         focus('O2', t_in, d, 380, 0.4)], lo=0.0)
    # 07 COLLAPSE + EXPLOIT: X2/X4 on the catch, X4 steps up, space behind him, O4 cuts, window, bounce pass, layup --------
    d = dur['a4']
    t_lo, t_su, t_ct, t_bh, t_om, t_ps, t_av, t_rm = (L('a4', 1, 'a4'), L('a4', 4, 'a4'), L('a4', 7, 'a4'), L('a4', 8, 'a4'), L('a4', 10, 'a4'),
                                                      L('a4', 12, 'a4'), L('a4', 17, 'a4'), L('a4', 20, 'a4'))
    rm = [[0, M['catch2'] + 0.55], [t_su + 0.3, M['x4up'] + 0.2], [t_bh + 0.35, M['pass3'] - 0.04], [t_om, M['pass3'] - 0.02], [t_ps + 0.25, M['pass3'] - 0.02],
          [t_ps + 1.05, M['catch3'] + 0.12], [t_av + 0.45, M['takeoff'] - 0.05], [d, min(PL['A']['duration'] - 0.05, M['make'] + 0.5)]]
    t_p3, t_c3 = inv(rm, M['pass3']), inv(rm, M['catch3'])
    add('a4', '07 COLLAPSE + EXPLOIT: X4 steps up, O4 behind him, pass, finish', rm,
        [key(0, CAM_D), key(t_ps, CAM_D), key(t_c3 + 0.3, CAM_D2, 'inOut'), key(d, CAM_D2)],
        [ring('O2', 0.0, t_p3 + 0.2, GOLD, 0.95), link('X2', 'O2', 0.1, t_bh, WHITE), link('X4', 'O2', 0.2, t_bh, WHITE),
         route('X4', M['x4go'], M['pass3'], 0.0, t_om, WHITE, True), ring('X4', 0.0, d, RED, 0.85),
         {'type': 'gapReveal', 'at': [3.0, 1.9], 'r': 1.15, 'trigger': {'id': 'X4', 'dist': 1.0, 'base': 0.0}, 'color': GOLD, 'from': r3(t_lo), 'to': r3(t_c3 + 0.6)},
         ring('O4', t_ct - 0.3, d, GOLD, 0.95, True), route('O4', M['o4go'], M['catch3'], t_ct - 0.2, t_c3 + 0.3, GOLD, False),
         lane('O2', 'O4', t_om - 0.05, t_c3 + 0.3, WHITE, 1.25),
         {'type': 'glow', 'at': [0.0, 1.575], 'r': 1.0, 'hoop': True, 'color': GOLD, 'from': r3(t_av - 0.2), 'to': r3(d)}],
        [chip('FORCE THE DEFENCE TO COLLAPSE', 0.1, t_ct - 0.1, 'gold', CHIP_Y, 46), chip('ATTACK BEHIND IT', t_ct - 0.05, t_om, 'gold', CHIP_Y, 54),
         pin('X4', 'X4', 0.2, t_bh, 'red', 30), freeze(t_om, t_ps + 0.25, 'WINDOW'), chip('ATTACK THE GAP', t_c3 - 0.1, d, 'gold', CHIP_Y, 60),
         {'type': 'micro', 'text': 'SLOW MOTION', 'y': 1540, 'from': r3(t_ps + 0.25), 'to': r3(t_ps + 1.05)}], lo=0.0)
    # 08 PAYOFF: tactical replay of the cause only (X4 step-up + O4 cut), before / after structure, SCREEN. COLLAPSE. EXPLOIT.
    d = dur['a5']
    t_2s, t_bs, t_as = L('a5', 1, 'a5'), L('a5', 4, 'a5'), L('a5', 8, 'a5')
    rm = [[0, M['catch2'] - 0.6], [d, min(M['catch3'] + 0.3, M['catch2'] - 0.6 + d * 0.95)]]
    add('a5', '08 PAYOFF: replay of X4 step-up + O4 cut, before/after hull', rm, [key(0, CAM_TOP), key(d, orb([0.0, 4.4, 0.0], 13.6, 8, 90, 60), 'linear')],
        [{'type': 'covHull', 'ids': ['X1', 'X2', 'X3', 'X4', 'X5'], 'base': r3(M['catch2'] - 0.6), 'color': ICE, 'from': 0.0, 'to': r3(d)},
         route('X4', M['catch2'] - 0.6, M['catch3'], 0.1, d, WHITE, True), route('O4', M['catch2'] - 0.6, M['catch3'] + 0.3, 0.2, d, GOLD, False),
         {'type': 'gapReveal', 'at': [3.0, 1.9], 'r': 1.15, 'trigger': {'id': 'X4', 'dist': 1.0, 'base': 0.0}, 'color': GOLD, 'from': 0.2, 'to': r3(d)}],
        [{'type': 'rewind', 'label': 'REPLAY', 'from': 0.0, 'to': 0.5},
         chip('SCREEN.', t_2s - 0.1, d, 'gold', 250, 70), chip('COLLAPSE.', t_bs - 0.1, d, 'white', 345, 70), chip('EXPLOIT.', t_as - 0.1, d, 'gold', 440, 70),
         chip('BEFORE  ·  AFTER', 0.3, d, 'white', 1500, 36)], lo=0.0)
    # 09 CLOSE ----------------------------------------------------------------------------------------------------------
    d = dur['close']
    pe = min(PL['A']['duration'] - 0.05, M['make'] + 0.6)
    add('close', '09 CLOSE: E2A end card', [[0, pe - 0.3], [d, pe]], [key(0, CAM_A2), key(d, CAM_A2)], [],
        [{'type': 'scrim', 'opacity': 0.78, 'from': 0.0, 'to': r3(d)},
         title(['BREAK THE ZONE', 'FROM WITHIN'], [1], 0.05, d, y=560, size=104, sub='Follow for more European basketball.'),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': 0.15, 'to': r3(d)}], lo=0.0)

    kw = ['STOP', 'screens', 'screen', 'first', 'inside,', 'react.', 'behind', 'rim.', 'space.', 'within.', 'middle.']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    hide = [[0.0, r3(cuts['inside'])], [r3(cuts['within']), r3(cuts['a1'])], [r3(cuts['close']), t_end]]
    ep = {'id': 'e2a-btz-reel-v1', 'title': 'BREAK THE ZONE FROM WITHIN', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 50, 'subtitleHide': hide,
          'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words'); ap.add_argument('--synthetic', action='store_true'); ap.add_argument('--voice', default='btz/silence.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    words = synthetic() if a.synthetic else json.load(open(a.words))
    props, meta = build(words, a.voice, a.music)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
