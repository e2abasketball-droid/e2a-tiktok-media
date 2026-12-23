#!/usr/bin/env python3
"""THE TWIRL ACTION V2 (owner brief 16 Dec 2026, 52 sections) - the 3D PLATES of the V2 cinematic edit (TWIRL_SET=v2 plays).

V2 changes vs _gen-twirl-plates.py (V1 kept untouched): every plate is rebuilt from twirl2-help / twirl2-stay (athletic
curl, committed X4 help 1.2 m, planted recovery around O5); the decision is no longer a 2.2 s near-freeze (V1 fk advanced
0.05 s of play): fk shows X4's HELP_PREPARATION in slow motion, and the decision, the whole help and the STAY match cut share
ONE camera (camH: O2, O4, X4, O5 and the rim in frame) with no cut and no camera move while X4 helps. Help graphics: faint
ghost at X4's spot at the commitment frame, red floor arrow of his real help path, red ring, then the live X4-O4
separation in metres (scene coordinates). a2 is framed tighter (shooter, X4, O5, rim).

V1 doc:

Plays: A = twirl-help (X4 helps inside on the curl -> O4 releases, twirls off O5's second screen -> catch-and-shoot three, late
contest), B = twirl-stay (X4 stays home with O4 -> O1 hits the curling O2 -> contested finish at the rim). Both branches share
the frame FORK = TWIRL_CURL_DECISION_FRAME (data-detected, 1.79 s): the edit match-cuts back to it.

Graphic language (3D and real footage): WHITE = offensive movement, RED = defensive reaction, E2A GOLD = the advantage;
solid = executed, DASHED = the hypothetical route the defence expects (Expectation vs Reality, never animated). Max 2 tactical
graphics at a time. Plates are rendered in plate order; the edit (_gen-twirl-cinematic.py) lays them by the shot map.

  python3 tactical/episodes/twirl/_gen-twirl-plates.py --out /tmp/tw/plates.json --meta-out /tmp/tw/plates-meta.json [--clean] [--look2]
  python3 tactical/episodes/twirl/_gen-twirl-plates.py --test preview --out /tmp/tw/preview.json      (tactical preview: no fx)
  python3 tactical/episodes/twirl/_gen-twirl-plates.py --test still --out /tmp/tw/still.json          (camera stills, 1 frame per shot)
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from twirl_lib import (PL, M, FORK, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, focus, episode)  # noqa: E402
import twirl_edit as TE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
A_M, B_M = M['A'], M['B']
EXP = PL['A']['expectedRoute']['pts']                        # coach frame, O2 start + the route through BOTH screens
EXP_E = [E(q) for q in EXP]
S1, S2 = (2.55, 3.45), (4.05, 6.0)
MYAW, MPITCH, MFOV = 326, 58, 36        # tactical master: from the front court, offence's right side (the mirror of Veer's 34)
CORE = ['O1', 'O2', 'O4', 'O5', 'X2', 'X4']
MSAFE = (0.07, 0.07, 0.22, 0.25)
CSS = (0.12, 0.12, 0.28, 0.3)
L = lambda w, n=1, end=False: TE.wt(w, n, end, 'master')


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def stag(p, vs, n, label, plant, fr, to, yaw=MYAW):
    return {'type': 'screenTag', 'player': p, 'vs': vs, 'n': n, 'label': label, 'plantAt': r3(plant), 'yaw': yaw, 'size': 0.7, 'from': r3(fr), 'to': r3(to)}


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
    # ------------------------------------------------ h0 HOOK 0-3.65 "Everyone watches the shooter. That's the mistake."
    # low broadcast camera on the shooter: the dashed route the defence EXPECTS (both screens) - then he curls (the mistake)
    e0, e1 = 0.0, 3.65
    d = e1 - e0
    rm = [[0, 0.1], [2.3, 1.2], [d, 1.95]]
    h0c = fixed('A', ['O2', 'X2', 'O4', 'X4'], [0.1, 0.6], yaw=MYAW - 30, pitch=72, fov=32, safe=CSS, dmin=4.2, extra=[(-S2[0], S2[1], 0.0)])
    h1c = fixed('A', ['O2', 'X2', 'O4', 'X4'], [1.4, 1.95], yaw=MYAW - 12, pitch=64, fov=36, safe=CSS, dmin=4.6)
    t_curl = inv(rm, 1.45)
    add('h0', 'HOOK: low camera on the shooter, the expected route through both screens (dashed); he curls instead', e0, e1, 'A', rm,
        [key(0, h0c), key(d, h1c, 'inOut')],
        [ring('O2', 0.15, r3(t_curl), GOLD, 1.05), path('O2', EXP_E, 0.35, r3(t_curl + 0.25), WHITE, True, 0.11, 0.8),
         route('O2', 0.5, 1.95, r3(t_curl - 0.1), d, WHITE, False, 0.12, 1.6)],
        scr=[pin('O2', 'THE SHOOTER', 0.3, r3(t_curl - 0.2), tone='tag')])
    # ------------------------------------------------ t0 TITLE 3.65-5.95: crane up over the curl (title composed in the edit)
    e0, e1 = 3.65, 5.95
    d = e1 - e0
    rm = [[0, 1.95], [d, 2.35]]
    mcam_hi = fixed('A', CORE, [1.95, 2.35], yaw=MYAW + 8, pitch=38, fov=40, safe=(0.3, 0.08, 0.1, 0.25), dmin=6.0)
    add('t0', 'TITLE: crane up over the curl and the first screener (title in the edit)', e0, e1, 'A', rm, [key(0, h1c), key(d, mcam_hi, 'inOut')], [])
    # ------------------------------------------------ m1 STAGGER 5.95-8.15 "It starts like a regular stagger screen."
    e0, e1 = 5.95, 8.15
    d = e1 - e0
    rm = [[0, 0.0], [d, 0.95]]
    mcam = fixed('A', CORE + ['X1', 'X5'], [0.0, 0.95, FORK], yaw=MYAW, pitch=MPITCH, fov=MFOV, safe=MSAFE, dmin=6.0)
    add('m1', 'STAGGER: tactical master, O4 low (first screen) and O5 high (second screen) on the diagonal', e0, e1, 'A', rm, still(mcam, d),
        [stag('O4', 'X2', 1, 'FIRST SCREEN', A_M['first_screen_feet_planted'], 0.3, d), stag('O5', 'X2', 2, 'SECOND SCREEN', A_M['second_screen_feet_planted'], 0.55, d)])
    # ------------------------------------------------ m2 THE CURL 8.15-12.40 "But instead of using both screens, the shooter curls toward the basket."
    e0, e1 = 8.15, 12.4
    d = e1 - e0
    PRE = r3(FORK - 0.35)
    rm = [[0, 0.95], [r3(d * 0.55), 1.4], [d, PRE]]
    # camH = THE decision camera (fk end, the whole HELP shot, the STAY match cut): O2, O4, X4, O5 and the rim stay in frame
    # yaw 275 / pitch 62 from a yaw sweep (fit ~16-17 m vs the 24 m cap at yaw 320; broadcast-like, basket left, no backboard over the lane): the read spreads along the
    # screen's long axis, so the players are ~1.4x bigger on a phone. m2 ends on its own camera; fk CUTS to camH (the cut is
    # before the read, never during the help).
    camH = fixed('A', ['O2', 'O4', 'X4', 'O5', 'X2'], [FORK - 0.3, FORK, 2.5, 2.95, 3.3], yaw=275, pitch=62, fov=36,
                 safe=(0.08, 0.08, 0.24, 0.26), dmin=5.5, extra=[RIM])
    camD = fixed('A', CORE, [FORK - 0.4, FORK], yaw=MYAW - 6, pitch=55, fov=34, safe=(0.09, 0.09, 0.26, 0.27), dmin=5.5, extra=[RIM])
    tboth = r3(L('both') - e0)
    tcurl = r3(L('curls') - e0)
    add('m2', 'CURL: the expected route through both screens (dashed) dissolves; O2 curls round O4 toward the rim (solid)', e0, e1, 'A', rm,
        [key(0, mcam), key(r3(tboth), mcam), key(d, camD, 'inOut')],
        [path('O2', EXP_E, r3(tboth - 0.3), r3(tcurl + 0.35), WHITE, True, 0.11, 0.6, label='EXPECTED', labelYaw=MYAW, labelOffset=[0.0, 0.4], labelSize=0.38),
         route('O2', 0.6, FORK, r3(tcurl - 0.25), d, WHITE, False, 0.13, 2.2)],
        scr=[pin('O2', 'CURLS', r3(tcurl), r3(d), tone='tag')])
    # ------------------------------------------------ fk DEFENSIVE DECISION 12.40-14.60 "Watch the first screener's defender." (near-held, slow orbit)
    e0, e1 = 12.4, 14.6
    d = e1 - e0
    rm = [[0, PRE], [d, r3(FORK + 0.01)]]           # V2: slow motion of X4's preparation (T-0.3), not a freeze
    camD2 = camH
    camD = dict(camH, dist=r3(camH['dist'] * 1.06))
    x4 = pos('A', 'X4', FORK)
    opt_h = [x4, pos('A', 'X4', FORK + 0.5)]
    opt_s = [x4, pos('B', 'X4', FORK + 0.55)]
    tw = r3(L('watch') - e0)
    add('fk', 'DEFENSIVE DECISION: the first screener\'s defender X4 (attention effect), HELP or STAY (two red dashed options)', e0, e1, 'A', rm,
        [key(0, camD), key(d, camD2, 'inOut')],
        [ring('X4', r3(tw), d, RED, 1.15), focus('X4', r3(tw), d, 420, 0.38),
         path('X4', opt_h, r3(tw + 0.75), d, RED, True, 0.1, 0.35, label='HELP', labelYaw=camD['yaw'], labelOffset=[0.0, -0.9], labelSize=0.4),
         path('X4', opt_s, r3(tw + 0.95), d, RED, True, 0.1, 0.35, label='STAY', labelYaw=camD['yaw'], labelOffset=[0.0, 0.45], labelSize=0.4)],
        scr=[pin('X4', "SCREENER'S DEFENDER", r3(tw + 0.2), d, tone='tagRed')])
    # ------------------------------------------------ a1 HELP 14.60-17.60 "If he helps inside, the screener turns, uses the second screen"
    # V2: ONE fixed camera (camH, same as the decision) for the whole help, no cut; play 0.45x until X4 is established, then 0.4x
    e0, e1 = 14.6, 17.6
    d = e1 - e0
    T_EST = A_M['x4_help_established']
    t_e = r3((T_EST - (FORK + 0.01)) / 0.45)
    rm = [[0, r3(FORK + 0.01)], [t_e, T_EST], [d, r3(T_EST + (d - t_e) * 0.4)]]
    A1_END = rm[-1][1]
    th0 = r3(inv(rm, A_M['x4_help_start']))
    tes = r3(inv(rm, T_EST))
    trel = r3(inv(rm, A_M['first_screen_release']))
    add('a1', 'HELP: X4 commits 1.2 m into the curl (ghost at his spot, red real path), O4 reads it, plants and TWIRLS off O5 (live separation)', e0, e1, 'A', rm,
        still(camH, d),
        [{'type': 'ghost', 'player': 'X4', 't': r3(FORK), 'color': RED, 'link': True, 'from': r3(th0), 'to': r3(tes + 0.9)},
         ring('X4', 0.0, r3(tes + 0.35), RED, 1.1),
         {'type': 'arrow3d', 'player': 'X4', 't0': r3(A_M['x4_help_start']), 't1': r3(T_EST), 'color': RED, 'width': 0.11, 'draw': 0.6, 'from': r3(th0), 'to': r3(tes + 0.9)},
         {'type': 'separation', 'a': 'O4', 'b': 'X4', 'meters': True, 'from': r3(tes + 0.35), 'to': d},
         route('O4', A_M['first_screen_release'], A1_END, r3(trel), d, WHITE, False, 0.13, 2.2)],
        scr=[pin('X4', 'HELPS', r3(th0), r3(tes + 0.5), tone='tagRed'), pin('O4', 'TWIRL', r3(tes + 0.6), d, tone='tag')])
    # ------------------------------------------------ a2 HELP FINISH 17.60-20.95 "...and creates a shooting opportunity." pass, catch, three
    e0, e1 = 17.6, 20.95
    d = e1 - e0
    rm = [[0, A1_END], [d, A_M['shot_finish'] + 0.1]]
    camT = camH
    camF = fixed('A', ['O4', 'X4', 'O5'], [A_M['pass_release'], A_M['pass_catch'], A_M['shot_release']], yaw=265, pitch=62, fov=34,
                 safe=(0.08, 0.08, 0.22, 0.24), dmin=4.5, extra=[RIM])
    tp = inv(rm, A_M['pass_release'])
    tc = inv(rm, A_M['pass_catch'])
    ts = inv(rm, A_M['shot_release'])
    add('a2', 'HELP FINISH: X4 runs into the second screen, pass, catch-and-shoot three (late contest)', e0, e1, 'A', rm,
        [key(0, camT), key(r3(tp - 0.2), camT), key(r3(tp + 0.5), camF, 'inOut'), key(d, camF)],
        [stag('O5', 'X4', 2, 'SECOND SCREEN', A_M['second_screen_feet_planted'], 0.0, r3(tc)),
         bpath('O1', 'O4', r3(tp - 0.05), r3(tc + 0.3), GOLD, 0.4),
         {'type': 'separation', 'a': 'O4', 'b': 'X4', 'meters': True, 'from': r3(tc - 0.1), 'to': r3(ts + 0.25)},
         {'type': 'rebArc', 't0': r3(A_M['shot_release']), 't1': r3(A_M['shot_finish']), 'ahead': 0.3, 'color': GOLD, 'from': r3(ts), 'to': r3(d)}],
        scr=[pin('O4', 'SHOOTING OPPORTUNITY', r3(tc), r3(ts + 0.45), tone='tag')])
    # ------------------------------------------------ b1 STAY 20.95-24.60 (match cut: SAME decision frame + camera) "If he stays home, the cutter can attack the rim."
    e0, e1 = 20.95, 24.6
    d = e1 - e0
    t_go = 0.4
    rm = [[0, FORK], [t_go, FORK + 0.02], [d, B_M['layup_in'] + 0.15]]
    camB = fixed('B', ['O2', 'X2', 'X4', 'X3', 'O1'], [B_M['pass_release'], B_M['layup_release']], yaw=270, pitch=55, fov=38, safe=MSAFE, dmin=5.0, extra=[RIM])
    tpb = inv(rm, B_M['pass_release'])
    tcb = inv(rm, B_M['pass_catch'])
    add('b1', 'STAY: X4 stays home with O4, the curl is free: bounce pass, contested finish at the rim', e0, e1, 'B', rm,
        [key(0, camH), key(t_go, camH), key(d, camB, 'inOut')],
        [ring('X4', 0.0, 1.3, RED, 1.1),
         {'type': 'openLane', 'anchor': 'X4', 'target': [0.0, 1.575], 'width': 1.3, 'tip': 0.6, 'gap': 0.6, 'color': GOLD, 'draw': 0.5, 'chevrons': True,
          'from': 0.6, 'to': r3(tcb + 0.2)},
         bpath('O1', 'O2', r3(tpb - 0.05), r3(tcb + 0.3), GOLD, 0.4),
         route('O2', FORK, B_M['layup_release'], 0.5, d, WHITE, False, 0.12, 1.4)],
        scr=[pin('X4', 'STAYS', 0.1, 1.4, tone='tagRed'), pin('O2', 'ATTACKS THE RIM', r3(tcb - 0.1), r3(d), tone='tag')])
    # ------------------------------------------------ pr PLAYBOOK TO REALITY 24.60-25.90: sideline broadcast-like view (match of the real camera)
    e0, e1 = 24.6, 25.9
    d = e1 - e0
    rm = [[0, 1.0], [d, 1.9]]
    camR = fixed('A', ['O1', 'O2', 'O4', 'O5', 'X2', 'X4'], [1.0, 1.9], yaw=270, pitch=62, fov=40, safe=(0.05, 0.05, 0.3, 0.26), dmin=8.0, extra=[RIM])
    add('pr', 'PLAYBOOK TO REALITY: broadcast-like sideline angle (basket on the left, as in the real camera), O2 curls, O4 is the first screener (gold)', e0, e1, 'A', rm, still(camR, d),
        [ring('O4', 0.0, d, GOLD, 1.05), route('O2', 0.9, 1.9, 0.1, d, WHITE, False, 0.12, 1.4)])
    # ------------------------------------------------ r1 RECAP 32.00-34.20 "Two screens. Two threats." (both threats on the same frame)
    e0, e1 = 32.0, 34.2
    d = e1 - e0
    rm = [[0, 2.55], [d, 2.75]]
    rcam = fixed('A', CORE, [2.55, 2.75], yaw=MYAW, pitch=40, fov=40, safe=MSAFE, dmin=6.0)
    t2 = r3(L('threats') - TE.wt('two', 1, False, 'master') + 0.0)
    add('r1', 'RECAP: two screens (01 / 02) then two threats (the curl to the rim, the twirl to the wing)', e0, e1, 'A', rm, still(rcam, d),
        [{'type': 'screen', 'at': E(S1), 'n': 1, 'flat': True, 'facing': 0.0, 'from': 0.0, 'to': r3(d)},
         {'type': 'screen', 'at': E(S2), 'n': 2, 'flat': True, 'facing': 0.0, 'from': 0.15, 'to': r3(d)},
         route('O2', 0.5, 2.75, 0.9, d, WHITE, False, 0.13, 3.0), route('O4', A_M['first_screen_release'], 2.75, 1.05, d, GOLD, False, 0.13, 3.0)])
    # ------------------------------------------------ c1 DECEPTION 34.20-36.40 "The real weapon is deception." expected (dashed) vs real (solid)
    e0, e1 = 34.2, 36.4
    d = e1 - e0
    rm = [[0, 2.2], [d, 2.75]]
    ccam = fixed('A', CORE, [2.2, 2.75], yaw=MYAW - 24, pitch=54, fov=38, safe=(0.12, 0.12, 0.22, 0.25), dmin=6.0, extra=[(q[0], q[1], 0.0) for q in EXP_E])
    ccam2 = dict(ccam, dist=r3(ccam['dist'] * 1.12), yaw=r3(ccam['yaw'] + 8))
    add('c1', 'DECEPTION: what the defence expects (dashed, both screens) vs what happens (the curl + the twirl, solid)', e0, e1, 'A', rm,
        [key(0, ccam), key(d, ccam2, 'inOut')],
        [path('O2', EXP_E, 0.0, d, WHITE, True, 0.11, 0.0, label='EXPECTED', labelYaw=ccam['yaw'], labelOffset=[0.0, 0.4], labelSize=0.38),
         route('O4', A_M['first_screen_release'], 2.75, 0.0, d, GOLD, False, 0.13, 3.0)])
    # ------------------------------------------------ ov ONE MORE TIME FROM ABOVE 36.40-42.60 full possession, top view, real speed
    e0, e1 = 36.4, 42.6
    d = e1 - e0
    rm = [[0, 0.0], [d, min(PL['A']['duration'], 6.25)]]
    ocam = fixed('A', ALL, [0.0, 2.0, 4.0, 5.5], yaw=MYAW, pitch=12, fov=40, safe=(0.06, 0.06, 0.2, 0.24), dmin=8.0, extra=[RIM])
    add('ov', 'FROM ABOVE: the full help possession at real speed, top view (end composition in the edit)', e0, e1, 'A', rm, still(ocam, d),
        [route('O2', 0.5, FORK + 0.5, 1.0, 4.0, WHITE, False, 0.1, 1.6), route('O4', A_M['first_screen_release'], A_M['pass_catch'], 2.0, 5.5, GOLD, False, 0.11, 1.8),
         bpath('O1', 'O4', r3(A_M['pass_release'] - 0.05), r3(A_M['pass_catch'] + 0.3), GOLD, 0.4)])
    # ------------------------------------------------ rp 3D-ONLY REPLAY (public version only) "One player cuts inside. The other uses the second screen..."
    d = 5.4
    rm = [[0, 0.6], [d, 4.0]]
    rpc = fixed('A', CORE, [0.6, 2.0, 3.2, 4.0], yaw=MYAW - 40, pitch=56, fov=40, safe=MSAFE, dmin=7.0)
    rpc2 = dict(rpc, yaw=r3(rpc['yaw'] - 10))
    add('rp', '3D-ONLY REPLAY: the curl to the rim (white) and the first screener using the second screen (gold)', 0.0, d, 'A', rm,
        [key(0, rpc), key(d, rpc2, 'inOut')],
        [ring('O2', 0.2, 2.3, WHITE, 1.05), route('O2', 0.9, FORK + 0.4, 0.4, 3.0, WHITE, False, 0.12, 1.8),
         ring('O4', 2.6, d, GOLD, 1.05), route('O4', A_M['first_screen_release'], A_M['pass_catch'], 2.6, d, GOLD, False, 0.13, 2.4)])
    # ------------------------------------------------ hC TRIAL HOOK (hook C, trial version only): top view, expected (dashed) vs the curl (solid)
    d = 3.65
    rm = [[0, 0.1], [2.3, 1.2], [d, 1.95]]
    hcc = fixed('A', CORE, [0.1, 1.0, 1.95], yaw=MYAW, pitch=18, fov=38, safe=(0.08, 0.08, 0.24, 0.26), dmin=6.0, extra=[(q[0], q[1], 0.0) for q in EXP_E])
    hcc2 = dict(hcc, dist=r3(hcc['dist'] * 0.9))
    t_c = inv(rm, 1.45)
    add('hC', 'TRIAL HOOK C: from above, the route everyone expects (dashed) - and the curl that beats it (solid)', 0.0, d, 'A', rm,
        [key(0, hcc), key(d, hcc2, 'inOut')],
        [ring('O2', 0.15, r3(t_c), GOLD, 1.05), path('O2', EXP_E, 0.3, r3(t_c + 0.25), WHITE, True, 0.11, 0.8, label='EXPECTED', labelYaw=MYAW, labelOffset=[0.0, 0.4], labelSize=0.38),
         route('O2', 0.5, 1.95, r3(t_c - 0.1), d, WHITE, False, 0.13, 1.8)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-twirl-action-v2-plates', 'THE TWIRL ACTION V2 (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP, 'fork': FORK}


def test(which, look=None):
    if which == 'preview':
        # TACTICAL PREVIEW (brief): no fx, no graphics, no music: stem + HELP, then stem + STAY, on ONE elevated master camera
        sh, at = [], 0.0
        for pk in ('A', 'B'):
            dur = PL[pk]['duration']
            cam = fixed(pk, ALL, [r3(k * 0.25) for k in range(int(dur / 0.25) + 1)], yaw=260, pitch=58, fov=40, safe=(0.06, 0.06, 0.12, 0.12), extra=[RIM])
            sh.append({'id': pk, 'name': pk, 'at': r3(at), 'play': pk, 'remap': [[0, 0], [r3(dur), r3(dur)]], 'camera': [key(0, cam), key(dur, cam)],
                       'ov3': [], 'screen': [], 'sfx': []})
            at += dur
        return {'episode': episode(sh, r3(at), 'twirl-v2-tactical-preview', 'Twirl V2 tactical preview', look=look)}
    props, meta = build(False, look)
    return props


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--look2', action='store_true')
    ap.add_argument('--test', choices=['preview'])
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
