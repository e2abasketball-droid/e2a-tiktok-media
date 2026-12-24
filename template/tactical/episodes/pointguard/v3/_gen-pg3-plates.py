#!/usr/bin/env python3
"""THE POINT GUARD V003 - 3D plates (owner Master Prompt V003, 19 Dec 2026): "THE POINT GUARD'S VISION".
Same legal plays as V002 (pg2-*.json, audited per frame), new direction:
  * two camera families: A = ELEVATED TACTICAL (pitch 50, basket up, framed on the ACTIVE players so the court fills the
    9:16 frame; both corners only when a corner player is part of the read) and B = PLAYER HEIGHT (pitch 74-76, 3/4).
    V002's far top-down (pitch 12, small players between dark bands) is gone.
  * the image demonstrates the narration: every graphic is an engine overlay computed per frame from the real play
    (rings under the real feet, routes from the real tracks, passing corridors trimmed by real defenders, ball trail from
    the real ball, numerical advantage from the declared players) -> see pg3_fx.py for the kit and its parameters.
  * 1-2 graphics per beat, each one removed once understood. Gold = the advantage / the read; soft blue = the defender
    who creates it; white = context.
  --fx A (clean, default) or B (more impact: + glows, ripples, motion trails) for the test fragment comparison.
  python3 tactical/episodes/pointguard/v3/_gen-pg3-plates.py --out /tmp/pg3/plates.json --meta-out /tmp/pg3/plates-meta.json --look2 [--fx B]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pg3_lib import M, PL, ALL, r3, key, fixed, inv, episode, tmc  # noqa: E402
import pg3_fx as FX  # noqa: E402
import pg3_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92, 'fog': [44, 120]}
RIM = (0.0, 1.575, 3.05)
CORNERS = [(6.9, 1.1, 0.0), (-6.9, 1.1, 0.0)]
SAFE_A = (0.05, 0.05, 0.15, 0.20)   # titles over the stands (top), subtitles low (bottom)
SAFE_B = (0.06, 0.06, 0.20, 0.24)
PA, PE = 75, 50                     # player height / elevated tactical
W = ED.wt


def remap(anchors, freezes=()):
    (l0, q0), (l1, q1) = anchors[0], anchors[-1]
    fz = sorted(freezes)
    tot = sum(fd for _, fd in fz)
    sp = (q1 - q0) / max(1e-6, (l1 - l0) - tot)
    pts, lt, pt = [[r3(l0), r3(q0)]], l0, q0
    for ft, fd in fz:
        pt = pt + sp * (ft - lt)
        pts.append([r3(ft), r3(pt)])
        pts.append([r3(ft + fd), r3(pt)])
        lt = ft + fd
    pts.append([r3(l1), r3(q1)])
    return pts


SAFE_W = (0.04, 0.04, 0.30, 0.10)   # wide elevated: push the court to the bottom edge (no dark band under the floor)


def camA(pk, ids, pts, yaw=0, corners=False, fov=36, dmin=6.0, pitch=None, safe=None):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch or PE, fov=fov, safe=safe or SAFE_A, dmin=dmin, dmax=60.0,
                 extra=[RIM] + (CORNERS if corners else []))


def camB(pk, ids, pts, yaw=28, fov=38, dmin=4.6, pitch=PA, rim=True):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=SAFE_B, dmin=dmin, extra=[RIM] if rim else [])


def build(look=None, fx='A'):
    B_ = fx == 'B'
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        assert abs(cur[0] - e0) < 0.02, ('timeline gap', sid, cur[0], e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2 + 1e-6, ('speed', sid, round(s, 3), a, b)
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        assert rm[-1][1] <= PL[pk]['duration'] + 1e-6, ('past the play end', sid, rm[-1][1], PL[pk]['duration'])
        assert rm[0][1] >= -1e-6, (sid, 'before the play start')
        rm[-1][0] = d
        ov = [o for o in ov3 if o is not None and o['to'] > o['from'] + 0.05]
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov, 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm,
                    'fx': [o['type'] for o in ov]})
        cur[0] = r3(cur[0] + d)

    L = lambda rm, pt: r3(inv(rm, pt))
    K, Bk, D, S_, H, I_, O_, Y = (M[k] for k in 'KBDSHIOY')

    # =========================================================== R01 HOOK (B, player height) 0 - 'next': ball handler, then his read
    e0, e1 = 0.0, r3(W('next') + 0.02)
    p0 = r3(K['FIRST_DRIBBLE'] + 0.02)
    d = r3(e1 - e0)
    rm = [[0, p0], [d, r3(p0 + d)]]
    tsee = r3(W('great') - e0)
    cH = camB('K', ['O1', 'X1'], [p0, p0 + 1.2, p0 + d], yaw=28, fov=38)
    add('r01', 'R01 HOOK (player height): #1 already dribbling vs X1. "Everyone sees the ball": lock on the ball handler. '
        '"Great point guards see the next play": his read opens to the weak side (vision arc to the real help and the open 45)',
        e0, e1, 'K', rm, [key(0, cH), key(d, dict(cH, dist=r3(cH['dist'] * 0.93)), 'inOut')],
        [FX.lock('O1', 0.12, r3(tsee - 0.05)),
         FX.focus_ring('O1', r3(tsee - 0.05), d),
         FX.vision('O1', [[r3(p0 + tsee + 0.1), 'X4'], [r3(p0 + tsee + 0.6), 'O4']], r3(tsee), d),
         FX.glow('O1', 0.12, 1.2, r=0.9) if B_ else None])
    # =========================================================== R02 SCAN (A, elevated) match cut on 'next play' -> help / spacing / clock
    e0 = e1
    e1 = r3(W('numbers') - 0.25)
    d = r3(e1 - e0)
    p1 = rm[-1][1]
    th, ts, tc = r3(W('help') - e0), r3(W('spacing') - e0), r3(W('clock') - e0)
    rm = [[0, p1], [d, r3(p1 + d)]]
    # moving elevated camera, players only (no corners: a 9:16 frame can't hold the full width without dark bands):
    # tight on 1 + the sinking help -> opens to the spacing -> back to 1 on the clock
    cS1 = camA('K', ['O1', 'X1', 'X3', 'X4', 'X5', 'O5'], [p1, r3(p1 + th + 0.4)], dmin=7.0)
    cS2 = camA('K', ALL, [r3(p1 + ts), r3(p1 + tc)], dmin=7.0)
    cS2 = dict(cS2, dist=r3(min(cS2['dist'], cS1['dist'] * 1.3)))   # cap: keep the floor to the bottom edge (corners may touch the sides)
    cS3 = camA('K', ['O1', 'X1', 'O5', 'X5'], [r3(p1 + tc), r3(p1 + d)], dmin=7.0)
    add('r02', 'R02 SCAN (elevated, match cut): HELP = X3 and X4 really sink into the lane (their routes), SPACE = the two corners '
        'and the 45 spaced (free space sized by the real distance to the nearest defender), CLOCK = 14 -> 11 (cinematic layer)',
        e0, e1, 'K', rm, [key(0, cS1), key(r3(th + 0.5), cS1), key(r3(ts + 0.15), cS2, 'inOut'), key(r3(tc - 0.05), cS2),
                          key(r3(min(d, tc + 0.9)), cS3, 'inOut')],
        [FX.focus_ring('O1', 0.0, r3(th - 0.1)),
         FX.def_mark('X3', r3(th - 0.05), r3(ts - 0.15)), FX.def_mark('X4', r3(th + 0.1), r3(ts - 0.15)),
         FX.help_arrow('X3', 1.6, 2.6, r3(th - 0.05), r3(ts - 0.15)), FX.help_arrow('X4', 0.9, 2.2, r3(th + 0.1), r3(ts - 0.15)),
         FX.space('O2', ['X2', 'X5'], r3(ts - 0.05), r3(tc - 0.1)), FX.space('O3', ['X3', 'X4'], r3(ts + 0.1), r3(tc - 0.1)),
         FX.space('O4', ['X4', 'X1'], r3(ts + 0.25), r3(tc - 0.1)),
         FX.focus_ring('O1', r3(tc - 0.1), d)])
    # =========================================================== R03 PUSH (A, transition) 'Numbers? Push.' 3 v 2, draw, kick
    e0 = e1
    e1 = r3(W('no') - 0.2)
    d = r3(e1 - e0)
    pk1 = r3(Bk['kick_c'] + 0.25)
    pk0 = r3(pk1 - 1.18 * d)
    rm = [[0, pk0], [d, pk1]]
    tk = L(rm, Bk['kick'])
    cP = camA('Bk' if False else 'B', ['O1', 'O2', 'O3', 'X1', 'X2'], [pk0, (pk0 + pk1) / 2, pk1], fov=40, dmin=8.0)
    add('r03', f'R03 PUSH (elevated, transition): 3 v 2 (O1 O2 O3 vs X1 X2), 1 pushes the middle with a live dribble, draws X1, kicks to 3 (speed {(pk1 - pk0) / d:.2f})',
        e0, e1, 'B', rm, tmc('B', rm, 0, d, ['O1', 'O2', 'O3', 'X1', 'X2'], 0, PE, fov=40, safe=SAFE_A, dmin=7.0, max_speed=3.0, max_zoom=0.2, widen_only=False),
        [FX.advantage(['O1', 'O2', 'O3'], ['X1', 'X2'], 0.05, r3(tk + 0.1), area=B_),
         FX.pass_lane('O1', 'O3', Bk['kick_c'], Bk['kick'], ['X1', 'X2'], r3(tk - 0.6), r3(tk + 0.02)),
         FX.trail(r3(tk), d), FX.focus_ring('O3', r3(tk + 0.25), d)],
        scr=[{'type': 'pin', 'player': 'O1', 'text': '3 v 2', 'tone': 'gold', 'from': 0.1, 'to': r3(tk), 'size': 40, 'z': 2.0, 'dy': -46}])
    # =========================================================== R04 ORGANIZE (A, half court, stable) 'No advantage? Organize.'
    e0 = e1
    e1 = r3(W('off') - 0.18)
    d = r3(e1 - e0)
    q1 = r3(D['SCREEN_SET'] - 0.05)
    q0 = r3(max(0.3, q1 - 1.12 * d))
    rm = [[0, q0], [d, q1]]
    cO = None
    add('r04', 'R04 ORGANIZE (elevated, half court): a different possession, five defenders back; 1 slows at the top on a live dribble, '
        '5 comes up to set the ball screen, everybody spaced',
        e0, e1, 'D', rm, tmc('D', rm, 0, d, ['O1', 'X1', 'O5', 'X5', 'O2', 'X2'], 0, PE, fov=38, safe=SAFE_A, dmin=7.0, max_speed=2.0, max_zoom=0.15, widen_only=False),
        [FX.focus_ring('O1', 0.0, d), FX.route('O5', 1.0, D['SCREEN_SET'], 0.25, d)])
    # PnR camera, identical for the three reads (same instant, same framing)
    cR = camA('D', ['O1', 'O5', 'X1', 'X5'], [D['SCREEN_SET'], D['SCREEN_SET'] + 1.2, D['shot']], fov=36, dmin=6.0)
    cR3 = camA('H', ['O1', 'O5', 'X1', 'X5', 'X3', 'O3'], [H['SCREEN_SET'], H['WEAK_SIDE_HELP'], H['CORNER_CATCH']], fov=36)
    # =========================================================== R05 READ 1 DROP (A + B micro cut on the pull-up)
    e0 = e1
    e1 = r3(W('big', 2) - 0.12)
    d = r3(e1 - e0)
    q0 = r3(D['SCREEN_SET'] - 0.05)
    tdr = r3(W('drops') - e0)
    tsp = r3(W('space') - e0)
    rm = remap([(0, q0), (d, r3(D['shot_in'] + 0.12))], freezes=[(r3(tdr + 0.25), 0.25)])
    tsh = L(rm, D['shot'])
    split = r3(tsh - 0.35)
    rmA = [x for x in rm if x[0] <= split + 1e-6] + [[split, r3(D['shot'] - 0.35 * ((rm[-1][1] - rm[-2][1]) / (rm[-1][0] - rm[-2][0])))]]
    rmA = [x for i, x in enumerate(rmA) if i == 0 or x[0] > rmA[i - 1][0] + 1e-6]
    rmB = [[0, rmA[-1][1]], [r3(d - split), rm[-1][1]]]
    add('r05a', 'R05 READ 1 "big drops?" (elevated): the screen is set (marker once 5 is planted), X5 sits back in the paint (drop depth '
        'line 1-X5, live), the free space in front of 1 appears, 1 attacks it', e0, r3(e0 + split), 'D', rmA,
        [key(0, cR), key(split, dict(cR, dist=r3(cR['dist'] * 0.95)), 'inOut')],
        [FX.screen('O5', 0.0, r3(L(rm, D['ballscreen_hit']) + 0.35)),
         FX.focus_ring('O1', 0.0, split),
         FX.def_mark('X5', r3(tdr - 0.1), split),
         FX.depth('O1', 'X5', r3(tdr), r3(tsp + 0.3)),
         FX.space('O1', ['X5', 'X1'], r3(tsp - 0.1), split, maxR=1.5)])
    cRB = camB('D', ['O1', 'X5'], [D['shot'] - 0.35, D['shot'] + 0.4, D['shot_in']], yaw=-22, fov=40, dmin=5.0)
    add('r05b', 'R05b pull-up (player height micro cut): two-foot stop, rise, release, the ball goes in', r3(e0 + split), e1, 'D', rmB,
        [key(0, cRB), key(r3(d - split), dict(cRB, dist=r3(cRB['dist'] * 0.96)), 'inOut')],
        [FX.trail(0.25, r3(d - split)), FX.hoop(r3(L(rmB, D['shot_in'])), r3(d - split)) if True else None])
    # =========================================================== R06 READ 2 UP (A, same framing)
    e0 = e1
    e1 = r3(W('help', 2) - 0.12)
    d = r3(e1 - e0)
    q0 = r3(S_['SCREEN_SET'] - 0.05)
    q1 = r3(S_['layup_in'] + 0.12)
    rm = [[0, q0], [d, q1]]
    tup = L(rm, S_['BIG_STEPS_UP'])
    tpk, tpc = L(rm, S_['pocket']), L(rm, S_['pocket_c'])
    add('r06', f'R06 READ 2 "big steps up?" (elevated, same framing): X5 really steps up to the ball, 5 rolls (roll lane from his real '
        f'route), pocket pass through the open corridor, two-hand catch, layup (speed {(q1 - q0) / d:.2f})',
        e0, e1, 'S', rm, [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.96)), 'inOut')],
        [FX.screen('O5', 0.0, r3(L(rm, S_['ballscreen_hit']) + 0.35)),
         FX.focus_ring('O1', 0.0, r3(tpk + 0.2)),
         FX.def_mark('X5', r3(tup), r3(tpk + 0.3)),
         FX.roll_lane('O5', S_['ROLL'], S_['pocket_c'], r3(L(rm, S_['ROLL']) - 0.05), r3(tpc + 0.1)),
         FX.pass_lane('O1', 'O5', S_['pocket_c'], S_['pocket'], ['X5', 'X1'], r3(tpk - 0.55), r3(tpk + 0.02)),
         FX.trail(r3(tpk), d), FX.lock('O5', r3(tpc - 0.05), d), FX.hoop(L(rm, S_['layup_in']), d) if True else None])
    # =========================================================== R07 READ 3 HELP (A, framing opened to the weak-side corner)
    e0 = e1
    e1 = r3(W('be') + 0.2)
    d = r3(e1 - e0)
    q1 = r3(H['shot_in'] + 0.1)
    q0 = r3(q1 - 1.1 * d)
    rm = [[0, q0], [d, q1]]
    tt, tsk, tcc = L(rm, H['WEAK_SIDE_HELP']), L(rm, H['skip']), L(rm, H['CORNER_CATCH'])
    add('r07', f'R07 READ 3 "help commits?" (elevated, opened to the weak side): X3 leaves the corner to tag the roller (blue help arrow '
        f'from his real route), the corner shooter lights up at that instant, the skip lane is clear, catch, corner three in (from {q0:.2f})',
        e0, e1, 'H', rm, [key(0, cR3), key(d, dict(cR3, dist=r3(cR3['dist'] * 0.97)), 'inOut')],
        [FX.screen('O5', 0.0, r3(inv(rm, H['ballscreen_hit']) + 0.35)) if inv(rm, H['ballscreen_hit']) is not None else None,
         FX.focus_ring('O1', 0.0, r3(tsk + 0.15)),
         FX.def_mark('X3', r3(tt - 0.05), r3(tsk + 0.4)),
         FX.help_arrow('X3', H['WEAK_SIDE_HELP'], r3(H['WEAK_SIDE_HELP'] + 0.9), r3(tt - 0.05), r3(tsk + 0.3)),
         FX.lock('O3', r3(tt + 0.25), d),
         FX.pass_lane('O1', 'O3', H['CORNER_CATCH'], H['skip'], ['X3', 'X4', 'X5'], r3(tt + 0.35), r3(tsk + 0.02)),
         FX.trail(r3(tsk), d), FX.hoop(L(rm, H['shot_in']), d)])
    # =========================================================== R08 SKILLS (B): both hands, change pace, pull up (result visible)
    e0 = e1
    e1 = r3(W('on') - 0.05)
    d = r3(e1 - e0)
    tb, tcp, tpu = r3(W('both') - e0), r3(W('change') - e0), r3(W('pull') - e0)
    rm = [[0, 0.3], [r3(tb - 0.05), r3(I_['CROSSOVER'])], [r3(tcp - 0.2), r3(I_['HESITATION'])], [r3(tpu + 0.35), r3(I_['PULL_UP'])],
          [d, r3(I_['shot_in'] + 0.12)]]
    cK = camB('I', ['O1', 'X1'], [0.3, 1.5, 3.0, 3.9], yaw=-30, fov=38)
    tbu = L(rm, I_['BURST'])
    add('r08', 'R08 BE A THREAT (player height): left hand -> crossover with a real bounce (right hand), hesitation, burst (short '
        'floor motion trail from his real feet path), two-foot pull-up, release, the ball in the rim', e0, e1, 'I', rm,
        [key(0, cK), key(d, dict(cK, dist=r3(cK['dist'] * 0.94)), 'inOut')],
        [FX.focus_ring('O1', 0.0, d), FX.motion('O1', r3(tbu - 0.05), r3(tbu + 0.9)),
         FX.trail(L(rm, I_['PULL_UP']), d), FX.hoop(L(rm, I_['shot_in']), d)])
    # =========================================================== R09 DEFENSE (B): our #1 (white, X1 here) contains, communicates
    e0 = e1
    e1 = r3(W('your') - 0.2)
    d = r3(e1 - e0)
    tct, tcm = r3(W('contain') - e0), r3(W('communicate') - e0)
    rm = [[0, 0.3], [r3(tct + 0.2), r3(O_['CONTAIN'])], [r3(tcm + 0.15), r3(O_['COMMUNICATE'] + 0.15)], [d, r3(O_['ballscreen_hit'] + 0.1)]]
    cD0 = camB('O', ['O1', 'X1'], [0.3, 1.4, r3(O_['CONTAIN'])], yaw=70, pitch=PA - 4, fov=36, dmin=4.6, rim=False)
    cD = camB('O', ['O1', 'X1', 'O5'], [r3(O_['COMMUNICATE']), r3(O_['ballscreen_hit'] + 0.1)], yaw=70, pitch=PA - 4, fov=36, dmin=4.6, rim=False)
    add('r09', 'R09 DEFENSE (player height): our #1 in white is the DEFENDER: low stance, slides and keeps the navy ball handler in '
        'front (containment arc from his real assignment); calls the ball screen that really comes (screen marker on 5)', e0, e1, 'O', rm,
        [key(0, cD0), key(r3(tct + 0.2), cD0), key(r3(tcm + 0.3), cD, 'inOut'), key(d, cD)],
        [FX.focus_ring('X1', 0.0, d, gold=True), FX.contain('X1', 'O1', r3(tct - 0.1), r3(tcm + 0.2)),
         FX.screen('O5', r3(tcm - 0.05), d), FX.def_mark('X5', r3(tcm + 0.1), d, white=True)])
    # =========================================================== R10 PAYOFF (A): draws two, kick, extra pass -> (B) corner three
    e0 = e1
    split_t = 34.55
    q0, q1 = 0.15, r3(Y['extra_c'] + 0.05)
    rm = [[0, q0], [r3(split_t - e0), q1]]
    d = r3(split_t - e0)
    t2, tk, tx = L(rm, Y['DRAWS_TWO']), L(rm, Y['kick']), L(rm, Y['extra'])
    cY = camA('Y', ['O1', 'O4', 'O3', 'X1', 'X4', 'X3'], [q0, Y['kick'], Y['extra_c']], fov=36)
    add('r10a', f'R10 MAKE EVERYONE BETTER (elevated): 1 drives and draws TWO defenders (X1 + X4 marked), kick to 4 at the 45 through '
        f'the open lane, X3 flies out, extra pass to 3 (speed {(q1 - q0) / d:.2f})', e0, split_t, 'Y', rm,
        [key(0, cY), key(d, dict(cY, dist=r3(cY['dist'] * 0.96)), 'inOut')],
        [FX.focus_ring('O1', 0.0, r3(tk + 0.2)),
         FX.def_mark('X1', r3(t2 - 0.45), r3(tk + 0.3)), FX.def_mark('X4', r3(t2 - 0.35), r3(tk + 0.3)),
         FX.pass_lane('O1', 'O4', Y['kick_c'], Y['kick'], ['X4', 'X1'], r3(tk - 0.45), r3(tk + 0.02)),
         FX.focus_ring('O4', r3(tk + 0.1), r3(tx + 0.25)),
         FX.pass_lane('O4', 'O3', Y['extra_c'], Y['extra'], ['X3', 'X4'], r3(tx - 0.4), r3(tx + 0.02)),
         FX.trail(r3(tk), d), FX.lock('O3', r3(tx - 0.1), d)])
    e0, e1 = split_t, ED.DUR
    d = r3(e1 - e0)
    q2 = r3(min(PL['Y']['duration'] - 0.05, q1 + 0.95 * d))
    rm = [[0, q1], [d, q2]]
    cY2 = camB('Y', ['O3', 'X3'], [Y['extra_c'], Y['shot'], Y['shot_in']], yaw=-34, fov=40, dmin=5.0)
    add('r10b', 'R10b the teammate finishes (player height): balanced catch, corner three, the ball in the rim; CTA over the result',
        e0, e1, 'Y', rm, [key(0, cY2), key(d, dict(cY2, dist=r3(cY2['dist'] * 0.95)), 'inOut')],
        [FX.focus_ring('O3', 0.0, r3(L(rm, Y['shot']) + 0.2)), FX.trail(L(rm, Y['shot']) - 0.05, d), FX.hoop(L(rm, Y['shot_in']), d)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-pg3-plates', 'THE POINT GUARD V003 (3D plates)', look=look)}
    if B_:
        for s in props['episode']['shots']:
            s['ov3'] += FX.extra_b(s)
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--look2', action='store_true')
    ap.add_argument('--fx', default='A')
    a = ap.parse_args()
    props, meta = build(LOOK2 if a.look2 else None, a.fx)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit']) for m in meta['map']])
