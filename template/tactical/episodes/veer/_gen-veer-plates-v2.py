#!/usr/bin/env python3
"""THE VEER ACTION V2 (owner brief 15 Dec 12:45Z + real-game addendum 12:59Z) - the 3D PLATES of the cinematic edit.

Plays (VEER_SET=v2): A = veer2-switch (X5 switches onto O1 at the data-detected screen exit, X1 takes O5, O5 veers to the
pin-down, O2 three), B = veer2-stay (X5 stays attached to O5, X1 recovers over the top, O1 turns the corner, late help, layup).
Both branches share the frame FORK (= BALL_SCREEN_EXIT_FRAME = DEFENSIVE_DECISION, 1.66 s): the edit match-cuts back to it.

Graphic language (same in 3D and on the real footage): WHITE = offensive movement, RED = defensive reaction,
E2A GOLD = the advantage created; solid = executed, dashed = hypothetical option. Max 2 tactical graphics at a time.
Defensive Assignment Connections = thin straight tethers (assign) X1-O1 / X5-O5 that re-pair at the exit (X5-O1 / X1-O5).

  VEER_SET=v2 python3 tactical/episodes/veer/_gen-veer-plates-v2.py --out /tmp/veer2/plates.json --meta-out /tmp/veer2/plates-meta.json [--clean] [--look2]
  VEER_SET=v2 python3 tactical/episodes/veer/_gen-veer-plates-v2.py --test clean-switch|clean-stay|x5-v1v2 --out /tmp/veer2/test.json
"""
import argparse, json, os, sys

os.environ.setdefault('VEER_SET', 'v2')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from veer_lib import (PL, M, FORK, GOLD, WHITE, RED, ALL, SAFE, r3, key, pos, fixed, inv, ring, route, bpath, pin, episode, T)  # noqa: E402
from veer_edit_v2 import wt  # noqa: E402

assert os.environ['VEER_SET'] == 'v2'
LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
A_M, B_M = M['A'], M['B']
T_HIT, T_REL, T_VEER = A_M['ball_screen_contact'], A_M['first_screen_release'], A_M['veer_direction_change']
T_PIN, T_CUT, T_PASS, T_CATCH, T_SHOT, T_IN = (A_M['second_screen_feet_planted'], A_M['shooter_cut'], A_M['pass_release'], A_M['pass_catch'],
                                               A_M['shot_release'], A_M['shot_finish'])
T_DRIVE, T_GATHER, T_LAY, T_LAYIN = B_M['drive_acceleration'], B_M['drive_gather'], B_M['layup_release'], B_M['layup_in']
PIN_C = (-4.85, 4.45)
MYAW, MPITCH, MFOV = 34, 58, 36          # V2 tactical master: more oblique and lower than V1 (40/56), tighter (less seats)
CORE = ['O1', 'O5', 'X1', 'X5', 'O2', 'X2']
MSAFE = (0.07, 0.07, 0.22, 0.25)
BS4 = ['O1', 'O5', 'X1', 'X5']
CSS = (0.12, 0.12, 0.28, 0.3)


def tether(a, b, fr, to, color=WHITE, w=0.045):
    return {'type': 'tether', 'a': a, 'b': b, 'assign': True, 'color': color, 'w': w, 'from': r3(fr), 'to': r3(to)}


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def stag(p, vs, n, label, plant, fr, to, yaw=MYAW):
    return {'type': 'screenTag', 'player': p, 'vs': vs, 'n': n, 'label': label, 'plantAt': r3(plant), 'yaw': yaw, 'size': 0.7, 'from': r3(fr), 'to': r3(to)}


def ftxt(text, at, fr, to, size=0.5, color=WHITE, yaw=MYAW):
    return {'type': 'floorText', 'text': text, 'at': E(at), 'yaw': yaw, 'size': size, 'color': color, 'plate': True, 'from': r3(fr), 'to': r3(to)}


def pc(pk, pid, t):
    p = pos(pk, pid, t)
    return (-p[0], p[1])


def build(clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, lo=0.0, hi=1.36, scr=()):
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
    L = lambda w, n=1, end=False: wt(w, n, end)
    # ------------------------------------------------ h0 HOOK 0-2.55: O1 attacks the screen, O5 screens, X1 + X5 in frame from frame 1
    e0, e1 = 0.0, 2.55
    d = e1 - e0
    rm = [[0, 0.25], [d, 1.5]]
    h0c = fixed('A', BS4, [0.25, 0.6], yaw=MYAW + 168, pitch=74, fov=30, safe=CSS, dmin=3.6)
    h1c = fixed('A', BS4, [1.2, 1.5], yaw=MYAW + 184, pitch=72, fov=32, safe=CSS, dmin=3.8)
    add('h0', 'HOOK: low cinematic camera behind the ball, O1 brings X1 into the screen, X5 waits', e0, e1, 'A', rm,
        [key(0, h0c), key(d, h1c, 'inOut')], [{'type': 'motionTrail', 'player': 'O1', 'len': 0.4, 'color': WHITE, 'width': 0.08, 'from': 0.2, 'to': r3(d)}])
    # ------------------------------------------------ t0 TITLE 2.55-4.60: slow motion of the exit under the title, crane to the master
    e0, e1 = 2.55, 4.6
    d = e1 - e0
    rm = [[0, 1.5], [d, 1.85]]
    mcam0 = fixed('A', BS4, [0.2, 0.9, 1.4], yaw=MYAW, pitch=MPITCH, fov=MFOV, safe=MSAFE, dmin=5.0)
    hi_cam = fixed('A', BS4, [1.5, 1.85], yaw=MYAW + 20, pitch=48, fov=36, safe=(0.3, 0.08, 0.1, 0.25), dmin=5.0)
    # V2 fix: the 164-degree orbit from the hook camera swept through the backboard (plate 3.3 s): cut to a slow high push instead
    hi_cam0 = fixed('A', BS4, [1.5, 1.85], yaw=MYAW + 12, pitch=52, fov=42, safe=(0.3, 0.08, 0.1, 0.25), dmin=5.0)
    add('t0', 'TITLE: slow motion of the screen exit, crane up (title composed in the edit over the live scene)', e0, e1, 'A', rm,
        [key(0, hi_cam0), key(d, hi_cam, 'inOut')], [])
    # ------------------------------------------------ m1 THE BALL SCREEN 4.60-8.10 "It starts like a pick and roll, but watch the screener's defender."
    e0, e1 = 4.6, 8.1
    d = e1 - e0
    rm = [[0, 0.2], [d, 1.42]]
    tsd = r3(L("screener's") - e0)
    add('m1', 'BALL SCREEN: master view, O5 screens X1; on "screener\'s defender" X5 is marked', e0, e1, 'A', rm, still(mcam0, d),
        [stag('O5', 'X1', 1, 'BALL SCREEN', A_M['ball_screen_feet_planted'], 0.4, r3(tsd - 0.1)),
         tether('X1', 'O1', 0.5, d, WHITE), tether('X5', 'O5', 0.8, d, WHITE),
         ring('X5', r3(tsd - 0.05), d, RED, 1.05)],
        scr=[pin('X5', "SCREENER'S DEFENDER", r3(tsd), r3(d), tone='tagRed')])
    # ------------------------------------------------ m2 SCREEN EXIT 8.10-9.95 "The moment the guard comes off the screen,"
    e0, e1 = 8.1, 9.95
    d = e1 - e0
    rm = [[0, 1.42], [d, FORK]]
    camD = fixed('A', BS4, [FORK, FORK + 0.35], yaw=MYAW + 6, pitch=55, fov=34, safe=(0.09, 0.09, 0.26, 0.27), dmin=5.0)
    add('m2', 'SCREEN EXIT: push in to the decision camera, O1 clears the screen (exit frame = data)', e0, e1, 'A', rm,
        [key(0, mcam0), key(d, camD, 'inOut')],
        [tether('X1', 'O1', 0.0, d, WHITE), tether('X5', 'O5', 0.0, d, WHITE), ring('X5', 0.0, d, RED, 1.05),
         route('O1', 0.9, FORK, 0.0, d, WHITE, False, 0.11, 1.0)],
        scr=[pin('O1', 'SCREEN EXIT', r3(d - 0.55), r3(d), tone='tag')])
    # ------------------------------------------------ fk DEFENSIVE DECISION 9.95-12.30 (the shared frame, held; slow orbit)
    e0, e1 = 9.95, 12.3
    d = e1 - e0
    rm = [[0, FORK], [d, FORK]]
    camD2 = dict(camD, yaw=r3(camD['yaw'] + 4), dist=r3(camD['dist'] * 0.95))
    x5 = pos('A', 'X5', FORK)
    opt_sw = [x5, pos('A', 'O1', FORK + 0.25)]
    opt_st = [x5, pos('B', 'O5', FORK + 0.3)]
    tq = r3(L('decision') - e0)
    add('fk', 'DEFENSIVE DECISION: X5 between the ball and the screener, SWITCH or STAY (two red dashed options)', e0, e1, 'A', rm,
        [key(0, camD), key(d, camD2, 'inOut')],
        [ring('X5', 0.0, d, RED, 1.15), tether('X1', 'O1', 0.0, 0.5, WHITE), tether('X5', 'O5', 0.0, 0.5, WHITE),
         path('X5', opt_sw, r3(tq), d, RED, True, 0.1, 0.35, label='SWITCH', labelYaw=camD['yaw'], labelOffset=[0.0, 0.35], labelSize=0.4),
         path('X5', opt_st, r3(tq + 0.25), d, RED, True, 0.1, 0.35, label='STAY', labelYaw=camD['yaw'], labelOffset=[0.0, -1.0], labelSize=0.4)],
        scr=[pin('X5', 'SWITCH OR STAY?', r3(tq - 0.2), r3(d), tone='tagRed')])
    # ------------------------------------------------ a1 OPTION A SWITCH 12.30-16.40: commit + assignment change + the veer + pin-down
    e0, e1 = 12.3, 16.4
    d = e1 - e0
    rm = [[0, FORK], [0.9, 1.95], [2.3, 2.65], [d, 3.85]]
    camP = fixed('A', ['O5', 'O2', 'X2', 'X1', 'O1', 'X5'], [2.6, 3.85], yaw=MYAW, pitch=MPITCH - 2, fov=MFOV, safe=MSAFE,
                 extra=[(-PIN_C[0], PIN_C[1], 0.0)])
    tdir = r3(L('direction') - e0)
    tsets = r3(L('sets') - e0)
    add('a1', 'OPTION A SWITCH: X5 commits onto O1 at the exit, X1 takes O5, O5 veers to the pin-down', e0, e1, 'A', rm,
        [key(0, camD2), key(1.6, camD2), key(d, camP, 'inOut')],
        [tether('X5', 'O1', 0.15, 2.0, RED), tether('X1', 'O5', 0.35, 2.4, RED), ring('X5', 0.0, 1.0, RED, 1.1),
         route('O5', T_REL, 3.85, r3(tdir - 0.5), d, WHITE, False, 0.13, 2.0),
         {'type': 'spot', 'at': E(PIN_C), 'color': GOLD, 'r': 0.7, 'strength': 0.5, 'from': tsets, 'to': r3(d)},
         route('X1', FORK, 3.85, 0.6, d, RED, False, 0.1, 1.2)],
        scr=[pin('X5', 'SWITCH', 0.05, 1.3, tone='tagRed'), pin('X1', 'TAKES O5', 0.55, 1.9, tone='tagRed'),
             pin('O5', 'CHANGES DIRECTION', r3(tdir - 0.3), r3(tsets - 0.1), tone='tag')])
    # ------------------------------------------------ a2 SWITCH FINISH 16.40-19.25: pin-down, curl, pass, three
    e0, e1 = 16.4, 19.25
    d = e1 - e0
    rm = [[0, 3.85], [d, T_IN + 0.05]]
    tp = inv(rm, T_PASS)
    camF = fixed('A', ['O2', 'X2', 'O5', 'O1'], [T_PASS, T_SHOT], yaw=MYAW - 22, pitch=34, fov=40, safe=(0.08, 0.08, 0.24, 0.26), extra=[RIM])
    add('a2', 'SWITCH FINISH: O5 pins X2, O2 lifts, pass, catch-and-shoot three (finish camera)', e0, e1, 'A', rm,
        [key(0, camP), key(r3(tp - 0.35), camP), key(r3(tp + 0.35), camF, 'inOut'), key(d, camF)],
        [stag('O5', 'X2', 2, 'PIN-DOWN', T_PIN, 0.0, r3(tp)), route('O2', T_CUT, T_CATCH, 0.0, r3(tp + 0.4), WHITE, False, 0.12, 1.2),
         route('X2', T_CUT, T_CATCH, 0.2, r3(tp + 0.4), RED, False, 0.1, 1.0),
         bpath('O1', 'O2', r3(tp - 0.05), r3(inv(rm, T_CATCH) + 0.3), GOLD, 0.4),
         {'type': 'openSpace', 'at': pos('A', 'O2', T_CATCH), 'r': 1.25, 'color': GOLD, 'from': r3(inv(rm, T_CATCH) - 0.05), 'to': r3(d)},
         {'type': 'rebArc', 't0': r3(T_SHOT), 't1': r3(T_IN), 'ahead': 0.3, 'color': GOLD, 'from': r3(inv(rm, T_SHOT)), 'to': r3(d)}],
        scr=[pin('O2', 'OPEN THREE', r3(inv(rm, T_CATCH)), r3(inv(rm, T_SHOT) + 0.5), tone='tag')])
    # ------------------------------------------------ b1 OPTION B STAY 19.25-22.00 (match cut: SAME decision frame + camera)
    e0, e1 = 19.25, 22.0
    d = e1 - e0
    t_go = 0.5
    rm = [[0, FORK], [t_go, FORK], [d, T_GATHER - 0.1]]
    camB = fixed('B', ['O1', 'X1', 'X5', 'O5'], [2.3, T_GATHER], yaw=MYAW + 10, pitch=50, fov=38, safe=MSAFE, dmin=5.0, extra=[RIM])
    add('b1', 'OPTION B STAY: X5 stays attached to O5, X1 recovers over the top, O1 turns the corner', e0, e1, 'B', rm,
        [key(0, camD), key(t_go, camD), key(d, camB, 'inOut')],
        [tether('X5', 'O5', 0.0, r3(d - 0.3), RED), ring('X5', 0.0, 1.2, RED, 1.1),
         route('X1', FORK, T_GATHER, 0.55, d, RED, False, 0.1, 1.3),
         {'type': 'openLane', 'anchor': 'X1', 'target': [0.0, 1.575], 'width': 1.3, 'tip': 0.6, 'gap': 0.6, 'color': GOLD, 'draw': 0.5, 'chevrons': True,
          'from': 0.9, 'to': r3(d)},
         route('O1', FORK, T_GATHER, 0.5, d, WHITE, False, 0.12, 1.2)],
        scr=[pin('X5', 'STAYS', 0.1, 1.4, tone='tagRed'), pin('X1', 'RECOVERING', 0.8, 2.0, tone='tagRed'), pin('O1', 'TURNS THE CORNER', 1.6, r3(d), tone='tag')],
        lo=0.0)
    # ------------------------------------------------ b2 STAY FINISH 22.00-23.65: the corner is turned, late help, layup (finish camera)
    e0, e1 = 22.0, 23.65
    d = e1 - e0
    rm = [[0, T_GATHER - 0.1], [d, T_LAYIN + 0.1]]
    camL = fixed('B', ['O1', 'X5', 'X1'], [T_GATHER, T_LAYIN], yaw=228, pitch=54, fov=38, safe=CSS, dmin=5.0, extra=[RIM])
    add('b2', 'STAY FINISH: X5 helps late from the screener, O1 finishes (camera from under the rim)', e0, e1, 'B', rm, still(camL, d),
        [{'type': 'glow', 'hoop': True, 'r': 1.0, 'color': GOLD, 'strength': 0.6, 'from': r3(inv(rm, T_LAY) or 1.0), 'to': r3(d)}])
    # ------------------------------------------------ pr PLAYBOOK TO REALITY 23.65-25.30: broadcast-like sideline view of O5 leaving the first screen
    e0, e1 = 23.65, 25.3
    d = e1 - e0
    rm = [[0, 1.75], [d, 2.75]]
    camR = fixed('A', ['O1', 'O5', 'X1', 'X5', 'O2', 'X2'], [1.75, 2.75], yaw=96, pitch=34, fov=40, safe=(0.05, 0.05, 0.3, 0.26), dmin=8.0, extra=[RIM])
    add('pr', 'PLAYBOOK TO REALITY: sideline broadcast-like angle (basket right), O5 releases the first screen and veers', e0, e1, 'A', rm, still(camR, d),
        [ring('O5', 0.0, d, GOLD, 1.05), route('O5', T_REL, 2.75, 0.2, d, GOLD, False, 0.12, 1.6)])
    # ------------------------------------------------ r1 RECAP "Two screens." (after the real game) 33.40-34.05
    e0, e1 = 33.4, 34.05
    d = e1 - e0
    rm = [[0, T_PIN + 0.3], [d, T_PIN + 0.5]]
    rcam = fixed('A', CORE, [T_PIN + 0.3], yaw=MYAW, pitch=56, fov=40, safe=MSAFE)
    add('r1', 'RECAP: the same screener, two screens (01 ball screen spot, 02 pin-down)', e0, e1, 'A', rm, still(rcam, d),
        [{'type': 'screen', 'at': E((-0.95, 7.85)), 'n': 1, 'flat': True, 'facing': 0.0, 'from': 0.0, 'to': r3(d)},
         {'type': 'screen', 'player': 'O5', 'n': 2, 'flat': True, 'facing': 1.2, 'from': 0.1, 'to': r3(d)}, ring('O5', 0.0, d, GOLD, 1.05)])
    # ------------------------------------------------ r2 / r3 "Two threats." SWITCH reveal, STAY reveal (consecutive full-screen cuts)
    e0, e1 = 34.05, 34.45
    d = e1 - e0
    rm = [[0, T_CATCH + 0.1], [d, T_CATCH + 0.3]]
    add('r2', 'REVEAL SWITCH: the open three', e0, e1, 'A', rm, still(camF, d),
        [{'type': 'openSpace', 'at': pos('A', 'O2', T_CATCH), 'r': 1.25, 'color': GOLD, 'from': 0.0, 'to': r3(d)}],
        scr=[pin('O2', 'SWITCH = THREE', 0.0, r3(d), tone='tag')])
    e0, e1 = 34.45, 34.9
    d = e1 - e0
    rm = [[0, 2.75], [d, 2.95]]
    add('r3', 'REVEAL STAY: the driving lane', e0, e1, 'B', rm, still(camB, d),
        [{'type': 'openLane', 'anchor': 'X1', 'target': [0.0, 1.575], 'width': 1.3, 'tip': 0.6, 'gap': 0.6, 'color': GOLD, 'draw': 0.0, 'chevrons': True,
          'from': 0.0, 'to': r3(d)}],
        scr=[pin('O1', 'STAY = DRIVE', 0.0, r3(d), tone='tag')], lo=0.0)
    # ------------------------------------------------ c1 CLOSE 34.90-39.40: the switch three from a high cinematic crane, title + CTA composed in the edit
    e0, e1 = 34.9, 39.4
    d = e1 - e0
    rm = [[0, T_SHOT - 0.2], [d, PL['A']['duration']]]
    cc0 = fixed('A', ALL, [T_SHOT], yaw=MYAW - 40, pitch=40, fov=40, extra=[RIM])
    cc1 = dict(cc0, dist=r3(cc0['dist'] * 1.3), pitch=26)
    add('c1', 'CLOSE: crane out over the arena after the three (type + CTA in the edit, not a black card)', e0, e1, 'A', rm,
        [key(0, cc0), key(d, cc1, 'inOut')], [], lo=0.0)
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-veer-action-fable-v2-plates', 'THE VEER ACTION V2 (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP, 'fork': FORK}


def test(which, look=None):
    """clean animation tests (no graphics, no subtitles, no music): the full branches on ONE fixed master camera;
    x5-v1v2 = the same perspective and the same seconds of the first screen, V1 (X5 drop) then V2 (X5 switch), consecutive"""
    if which in ('clean-switch', 'clean-stay'):
        pk = 'A' if which == 'clean-switch' else 'B'
        dur = PL[pk]['duration']
        cam = fixed(pk, ALL, [0.0, FORK, dur * 0.6, dur], yaw=MYAW, pitch=56, fov=40, safe=(0.05, 0.05, 0.12, 0.12), extra=[RIM])
        sh = [{'id': which, 'name': which, 'at': 0.0, 'play': pk, 'remap': [[0, 0], [r3(dur), r3(dur)]], 'camera': [key(0, cam), key(dur, cam)],
               'ov3': [], 'screen': [], 'sfx': []}]
        return {'episode': episode(sh, r3(dur), f'veer2-{which}', which, look=look)}
    v1 = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{n}.json'))) for k, n in (('V1', 'veer-help'),)}
    t0, t1 = 0.5, 2.6
    cam = fixed('A', ['O1', 'O5', 'X1', 'X5'], [t0, FORK, t1], yaw=MYAW + 6, pitch=50, fov=38, safe=(0.08, 0.08, 0.2, 0.2), dmin=5.5, extra=[RIM])
    d = t1 - t0
    sh = [{'id': 'v1', 'name': 'V1: X5 hangs in drop', 'at': 0.0, 'play': 'V1', 'remap': [[0, t0], [d, t1]], 'camera': [key(0, cam), key(d, cam)],
           'ov3': [ring('X5', 0.0, d, RED, 1.1)], 'screen': [pin('X5', 'V1', 0.0, d, tone='tagRed')], 'sfx': []},
          {'id': 'v2', 'name': 'V2: X5 switches at the exit', 'at': r3(d), 'play': 'A', 'remap': [[0, t0], [d, t1]], 'camera': [key(0, cam), key(d, cam)],
           'ov3': [ring('X5', 0.0, d, RED, 1.1)], 'screen': [pin('X5', 'V2', 0.0, d, tone='tag')], 'sfx': []}]
    ep = episode(sh, r3(2 * d), 'veer2-x5-test', 'X5 V1 vs V2', look=look)
    ep['plays'] = dict(ep['plays'], V1=dict(v1['V1'], **({'look2': look} if look else {})))
    return {'episode': ep}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--look2', action='store_true')
    ap.add_argument('--test', choices=['clean-switch', 'clean-stay', 'x5-v1v2'])
    a = ap.parse_args()
    look = LOOK2 if a.look2 else None
    if a.test:
        json.dump(test(a.test, look), open(a.out, 'w'))
        print(a.out)
        sys.exit(0)
    props, meta = build(a.clean, look)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
