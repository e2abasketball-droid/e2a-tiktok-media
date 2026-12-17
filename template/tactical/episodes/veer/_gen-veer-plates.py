#!/usr/bin/env python3
"""THE VEER ACTION (owner brief 2026-12-15) - the 3D PLATES of the cinematic edit.

One Tactical3D episode, shots back to back (= plate time); every shot is mapped to its EDIT window of the voice timeline
(veer_edit.py: one Nathaniel take in 5 chunks). Two plays from ONE shared state (Basketball Decision Engine, decisionkit):
A = 01 HELP (X2 helps on the drive -> pin-down -> diagonal pass -> three), B = 02 STAY HOME (X2 stays -> O1 attacks the rim).
Both branches start from the SAME decision frame (play time FORK), so the edit match-cuts back to it (no rewind, no split).

Graphic language: WHITE = offensive movement, RED = defensive commitment, E2A GOLD = the advantage created;
solid = executed, dashed = hypothetical (the EXPECTED ROLL that never happens, the defender's two options).
Priority: max 2 tactical graphics on screen at a time (+ the screen ID of the moment).

  python3 tactical/episodes/veer/_gen-veer-plates.py --out /tmp/veer/plates.json --meta-out /tmp/veer/plates-meta.json [--clean] [--look2]
  python3 tactical/episodes/veer/_gen-veer-plates.py --hook A|B|C --out /tmp/veer/hookA.json      (2.65 s hook test plate)
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from veer_lib import (PL, M, FORK, GOLD, WHITE, RED, ALL, SAFE, r3, key, pos, fixed, tmc, inv, ring, route, bpath, pin, focus,  # noqa: E402
                      episode)
from veer_edit import wt  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}   # benchmark verdict 15 Dec: maple2 floor + neutral tone rejected (orange floor)
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame (x right, y from baseline) -> engine/track frame
RIM = (0.0, 1.575, 3.05)
PIN_C = (-4.85, 4.45)                                         # coach frame: the pin-down spot
EXP_ROLL = [E(p) for p in ([-0.95, 7.85], [-0.75, 6.4], [-0.55, 4.6], [-0.35, 2.75])]   # the roll that never happens
A_M, B_M = M['A'], M['B']
T_BS, T_HIT, T_REL, T_VEER = A_M['ball_screen_feet_planted'], A_M['ballscreen_hit'], A_M['ball_screen_release'], A_M['veer_direction_change']
T_PIN, T_PASS, T_CATCH, T_SHOT, T_IN = A_M['pin_down_feet_planted'], A_M['pass_release'], A_M['pass_catch'], A_M['shot_release'], A_M['shot_finish']
T_PINUSED = A_M['pin_down_used']
T_GATHER, T_LAY, T_LAYIN = B_M['drive_gather'], B_M['layup_release'], B_M['layup_in']
# master camera: basket up, elevated, slightly from the left wing (the side of the action)
MYAW = int(os.environ.get('VEER_YAW', '40')); MPITCH = int(os.environ.get('VEER_PITCH', '56')); MFOV = 38
CORE = ['O1', 'O5', 'X1', 'X5', 'O2', 'X2']
MSAFE = (0.05, 0.05, 0.34, 0.22)     # width-limited 9:16 master: the slack goes to the top (basket + arena), the group sits low
HOOK = os.environ.get('VEER_HOOK', 'C')
FLOOR_TXT = lambda text, at, fr, to, size=0.55, color=WHITE: {'type': 'floorText', 'text': text, 'at': E(at), 'yaw': MYAW, 'size': size, 'color': color,
                                                               'plate': True, 'from': r3(fr), 'to': r3(to)}


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    """a drawn floor path from explicit points (hypothetical: dashed) - no trail / decay, so the points are used as given"""
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def stag(p, vs, n, label, plant, fr, to):
    return {'type': 'screenTag', 'player': p, 'vs': vs, 'n': n, 'label': label, 'plantAt': r3(plant), 'yaw': MYAW, 'size': 0.7, 'from': r3(fr), 'to': r3(to)}


def build(clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, lo=0.0, hi=1.31, scr=()):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    still = lambda cam, d: [key(0, cam), key(d, cam)]
    # ------------------------------------------------------------------ h0 HOOK 0-2.65 (hook C chosen, see --hook)
    e0, e1 = 0.0, 2.65
    hrm, hcam, hov, hscr = hook_shot(HOOK, e1 - e0)
    add('h0', f'HOOK {HOOK}: the screener turns away from the rim', e0, e1, 'A', hrm, hcam, hov, scr=hscr)
    # ------------------------------------------------------------------ t0 TITLE 2.65-4.50 "The Veer Action." establishing crane (setup)
    e0, e1 = 2.65, 4.5
    d = e1 - e0
    rm = [[0, 0.0], [d, 0.72]]
    hi_cam = fixed('A', ALL, [0.0, 0.7], yaw=MYAW, pitch=20, fov=MFOV, extra=[RIM])
    mcam = fixed('A', CORE, [0.0, 0.9, 1.6], yaw=MYAW, pitch=MPITCH, fov=MFOV, safe=MSAFE)
    add('t0', 'TITLE: establishing crane down to the tactical master (setup, O5 walks up)', e0, e1, 'A', rm, [key(0, hi_cam), key(d, mcam, 'inOut')],
        [ring('O1', 0.3, d, WHITE, 0.95), ring('O5', 0.6, d, WHITE, 0.95)])
    # ------------------------------------------------------------------ m1 BALL SCREEN 4.50-8.30
    e0, e1 = 4.5, 8.3
    d = e1 - e0
    tf = r3(wt('pick') - e0 + 0.2)              # contact frozen on "pick and roll"
    rm = [[0, 0.72], [tf, T_HIT], [tf + 1.1, T_HIT], [d, T_REL + 0.04]]
    close = fixed('A', ['O1', 'O5', 'X1', 'X5'], [T_HIT, T_REL], yaw=MYAW, pitch=44, fov=36, safe=(0.12, 0.12, 0.3, 0.3), dmin=5.5, extra=[RIM])
    add('m1', 'BALL SCREEN: O5 screens X1, freeze on the contact, then slow motion as O5 releases', e0, e1, 'A', rm,
        [key(0, mcam), key(tf, mcam), key(d, close, 'inOut')],
        [stag('O5', 'X1', 1, 'BALL SCREEN', T_BS, 0.2, d), route('O1', 0.72, T_REL + 0.1, 0.0, d, WHITE, False, 0.11, 1.2),
         ring('O5', tf + 1.1, d, GOLD, 1.05)], lo=0.0)
    # ------------------------------------------------------------------ m2 THE VEER 8.30-13.50
    e0, e1 = 8.3, 13.5
    d = e1 - e0
    a_dir = r3(wt('he') - e0)                   # "he changes direction"
    a_set = r3(wt('sets') - e0)
    rm = [[0, T_REL + 0.04], [a_dir, T_VEER + 0.06], [a_set, 2.25], [d, FORK]]
    vcam0 = close
    vcam1 = fixed('A', ['O5', 'O2', 'X2', 'X5', 'O1'], [2.0, FORK], yaw=MYAW, pitch=MPITCH, fov=MFOV, safe=MSAFE, extra=[(-PIN_C[0], PIN_C[1], 0.0)])
    pin_spot = E(PIN_C)
    ov = [path('O5', EXP_ROLL, 0.15, a_dir + 0.15, WHITE, True, 0.12, 0.8, label='EXPECTED ROLL', labelYaw=MYAW, labelOffset=[0.0, -0.45], labelSize=0.42),
          route('O5', T_VEER, FORK, a_dir - 0.05, d, WHITE, False, 0.13, 2.2),
          {'type': 'spot', 'at': pin_spot, 'color': GOLD, 'r': 0.7, 'strength': 0.55, 'from': r3(a_set), 'to': r3(d)},
          path('O5', [E(pos_c('A', 'O5', FORK)), pin_spot], a_set, d, WHITE, True, 0.1, 0.5),
          ring('O2', a_set + 0.4, d, WHITE, 0.95)]
    add('m2', 'THE VEER: the expected roll (dashed) is erased, O5 changes direction toward the pin-down spot (solid)', e0, e1, 'A', rm,
        [key(0, vcam0), key(a_dir, vcam0), key(d, vcam1, 'inOut')], ov, lo=0.0,
        scr=[pin('O5', 'NO ROLL', r3(a_dir + 0.1), r3(a_set - 0.1), tone='tag'), pin('O2', 'SHOOTER', r3(a_set + 0.4), r3(d), tone='tag')])
    # ------------------------------------------------------------------ fk DECISION POINT 13.50-15.60 (the shared frame, held)
    e0, e1 = 13.5, 15.6
    d = e1 - e0
    rm = [[0, FORK], [d, FORK]]
    camF = fixed('A', CORE, [FORK], yaw=MYAW, pitch=MPITCH, fov=MFOV, safe=MSAFE)
    x2 = pos('A', 'X2', FORK)
    help_opt = [x2, E((-3.4, 3.6))]
    stay_opt = [x2, E((-6.2, 2.0))]
    add('fk', 'DECISION POINT: X2 between the drive and the shooter (two red dashed options)', e0, e1, 'A', rm, still(camF, d),
        [ring('X2', 0.15, d, RED, 1.0), path('X2', help_opt, 0.5, d, RED, True, 0.1, 0.4), path('X2', stay_opt, 0.75, d, RED, True, 0.1, 0.4),
         ring('O1', 0.9, d, WHITE, 0.9), ring('O2', 0.9, d, WHITE, 0.9)],
        scr=[pin('X2', 'HELP OR STAY?', 0.35, r3(d), tone='tagRed')])
    # ------------------------------------------------------------------ a1 01 HELP 15.60-20.95
    e0, e1 = 15.6, 20.95
    d = e1 - e0
    rm = [[0, FORK], [d, T_IN + 0.1]]
    tp = inv(rm, T_PASS)
    acam0 = camF
    acam1 = fixed('A', ['O2', 'X2', 'O5', 'O1'], [T_PASS, T_SHOT], yaw=MYAW - 18, pitch=34, fov=40, safe=(0.08, 0.08, 0.22, 0.26), extra=[RIM])
    add('a1', '01 HELP: X2 helps on the drive, the pin-down catches his recovery, diagonal pass, catch-and-shoot three', e0, e1, 'A', rm,
        [key(0, acam0), key(r3(tp - 0.6), acam0), key(r3(tp + 0.6), acam1, 'inOut'), key(d, acam1)],
        [route('X2', FORK, T_PINUSED, 0.0, r3(tp + 0.4), RED, False, 0.12, 1.6), stag('O5', 'X2', 2, 'PIN-DOWN', T_PIN, 0.6, r3(tp + 0.2)),
         route('O2', A_M['shooter_cut_start'], T_CATCH, r3(inv(rm, A_M['shooter_cut_start'])), r3(tp + 0.5), WHITE, False, 0.12, 1.4),
         bpath('O1', 'O2', r3(tp - 0.05), r3(inv(rm, T_CATCH) + 0.4), GOLD, 0.45),
         {'type': 'openSpace', 'at': pos('A', 'O2', T_CATCH), 'r': 1.35, 'color': GOLD, 'from': r3(inv(rm, T_CATCH) - 0.1), 'to': r3(d)},
         {'type': 'rebArc', 't0': r3(T_SHOT), 't1': r3(T_IN), 'ahead': 0.3, 'color': GOLD, 'from': r3(inv(rm, T_SHOT)), 'to': r3(d)}],
        scr=[pin('X2', 'HELPS', 0.2, 1.6, tone='tagRed'), pin('O2', 'OPEN THREE', r3(inv(rm, T_CATCH) + 0.1), r3(inv(rm, T_SHOT) + 0.6), tone='tag')])
    # ------------------------------------------------------------------ b1 02 STAY HOME 20.95-25.30 (match cut: same decision frame, same camera)
    e0, e1 = 20.95, 25.3
    d = e1 - e0
    t_go = 0.45                                  # the reset beat on the shared frame
    split = r3(inv([[t_go, FORK], [3.1, T_GATHER + 0.1]], T_GATHER) or 2.8)
    rm = [[0, FORK], [t_go, FORK], [3.1, T_GATHER + 0.1], [d, T_LAYIN + 0.15]]
    bcam1 = fixed('B', ['O1', 'X5', 'X1'], [T_GATHER, T_LAYIN], yaw=232, pitch=54, fov=38, safe=(0.12, 0.12, 0.26, 0.28), dmin=5.0, extra=[RIM])   # camera E: from under the basket, the finish comes at us
    add('b1', '02 STAY HOME: X2 stays with the shooter, O1 attacks the basket, X5 contests late', e0, e1, 'B', rm,
        [key(0, camF), key(t_go, camF), key(2.6, camF), key(3.3, bcam1, 'inOut'), key(d, bcam1)],
        [ring('X2', 0.0, 2.2, RED, 1.0), {'type': 'tether', 'a': 'X2', 'b': 'O2', 'from': 0.2, 'to': 2.2},
         {'type': 'openLane', 'anchor': 'X1', 'target': [0.0, 1.575], 'width': 1.4, 'tip': 0.6, 'gap': 0.6, 'color': GOLD, 'draw': 0.5, 'chevrons': True,
          'from': 0.7, 'to': 3.2},
         route('O1', FORK, T_LAY, 0.5, d, WHITE, False, 0.12, 1.4)],
        scr=[pin('X2', 'STAYS', 0.15, 1.7, tone='tagRed'), pin('O1', 'ATTACK', 0.9, 2.6, tone='tag')], lo=0.0)
    # ------------------------------------------------------------------ r1 RECAP 25.30-28.90 "Two screens. Two threats. One intelligent action."
    e0, e1 = 25.3, 28.9
    d = e1 - e0
    rm = [[0, T_PIN - 0.15], [d, T_PIN + 0.55]]
    rcam = fixed('A', CORE, [T_PIN - 0.15, T_PIN + 0.55], yaw=MYAW, pitch=48, fov=40, safe=MSAFE)
    s1, s2 = r3(wt('screens') - e0 - 0.1), r3(wt('threats') - e0 - 0.1)
    add('r1', 'RECAP: the two screens (1 ball screen spot, 2 pin-down) then the two threats in gold', e0, e1, 'A', rm, still(rcam, d),
        [{'type': 'screen', 'at': E((-0.95, 7.85)), 'n': 1, 'flat': True, 'facing': 0.0, 'from': 0.05, 'to': r3(d)},
         {'type': 'screen', 'player': 'O5', 'n': 2, 'flat': True, 'facing': 1.2, 'from': r3(s1 - 0.4), 'to': r3(d)},
         ring('O1', s2, d, GOLD, 1.1), ring('O2', r3(s2 + 0.3), d, GOLD, 1.1)],
        scr=[pin('O1', 'DRIVE', s2, r3(d), tone='tag'), pin('O2', 'THREE', r3(s2 + 0.3), r3(d), tone='tag')])
    # ------------------------------------------------------------------ c1 CLOSE 28.90-33.60 the arena (crane up after the three), type + CTA in the edit
    e0, e1 = 28.9, 33.6
    d = e1 - e0
    rm = [[0, T_IN - 0.5], [d, PL['A']['duration']]]
    ccam0 = fixed('A', ALL, [T_IN - 0.5], yaw=MYAW - 30, pitch=48, fov=42, extra=[RIM])
    ccam1 = dict(ccam0, dist=r3(ccam0['dist'] * 1.35), pitch=30)
    add('c1', 'CLOSE: slow crane out over the arena after the three', e0, e1, 'A', rm, [key(0, ccam0), key(d, ccam1, 'inOut')], [], lo=0.0)
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-veer-action-fable-plates', 'THE VEER ACTION (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP, 'fork': FORK}


def pos_c(pk, pid, t):
    p = pos(pk, pid, t)
    return (-p[0], p[1])


def hook_shot(which, d):
    """three hook tests, same 2.65 s, same play: A = close cinematic action (low, behind the ball), B = the ball screen with a
    geometric reveal (high, lines draw), C = dynamic composition that hints the change of direction (low, on the screener)"""
    if which == 'A':
        rm = [[0, 0.45], [d, 1.45]]
        c0 = fixed('A', ['O1', 'X1', 'O5'], [0.5], yaw=MYAW + 160, pitch=74, fov=34, safe=(0.1, 0.1, 0.25, 0.28), dmin=4.0)
        c1 = fixed('A', ['O1', 'X1', 'O5', 'X5'], [1.4], yaw=MYAW + 175, pitch=72, fov=36, safe=(0.1, 0.1, 0.25, 0.28), dmin=4.0)
        return rm, [key(0, c0), key(d, c1, 'inOut')], [], ()
    if which == 'B':
        rm = [[0, 0.6], [d, 2.4]]
        c = fixed('A', ALL, [0.6, 2.4], yaw=MYAW, pitch=18, fov=40, extra=[RIM])
        return rm, [key(0, c), key(d, c)], [route('O1', 0.6, 2.4, 0.0, d, WHITE, False, 0.12, 1.4), route('O5', 0.6, 2.4, 0.0, d, GOLD, False, 0.13, 1.6),
                                            stag('O5', 'X1', 1, 'SCREEN', T_BS, 0.0, d)], ()
    rm = [[0, 1.05], [1.1, T_VEER - 0.05], [d, 2.35]]          # slow motion into the turn, then the burst away from the rim
    c0 = fixed('A', ['O5', 'X1', 'O1'], [1.1], yaw=MYAW + 35, pitch=70, fov=32, safe=(0.14, 0.14, 0.28, 0.3), dmin=3.6)
    c1 = fixed('A', ['O5', 'X5'], [2.0, 2.35], yaw=MYAW + 10, pitch=62, fov=36, safe=(0.12, 0.12, 0.28, 0.3), dmin=4.2)
    return rm, [key(0, c0), key(1.1, c0), key(d, c1, 'inOut')], [{'type': 'motionTrail', 'player': 'O5', 'len': 0.45, 'color': GOLD, 'width': 0.1,
                                                                 'from': 1.0, 'to': r3(d)}], ()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--look2', action='store_true')
    ap.add_argument('--hook', choices=['A', 'B', 'C'])
    a = ap.parse_args()
    look = LOOK2 if a.look2 else None
    if a.hook:
        rm, cam, ov, scr = hook_shot(a.hook, 2.65)
        sh = [{'id': f'hook{a.hook}', 'name': f'hook test {a.hook}', 'at': 0.0, 'play': 'A', 'remap': rm, 'camera': cam, 'ov3': ov, 'screen': list(scr), 'sfx': []}]
        json.dump({'episode': episode(sh, 2.65, f'veer-hook-{a.hook}', f'Veer hook {a.hook}', look=look)}, open(a.out, 'w'))
        print(a.out)
        sys.exit(0)
    props, meta = build(a.clean, look)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
