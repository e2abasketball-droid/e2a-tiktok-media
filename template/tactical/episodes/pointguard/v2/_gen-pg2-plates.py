#!/usr/bin/env python3
"""THE POINT GUARD V002 - the 3D plates (owner Master Prompt V002, 19 Dec 2026). 11 scenes R01-R11, ~37.5 s, ONE cycle.
Two camera families only: PH = player height, 3/4 back/side (pitch 76) and OV = overhead (pitch 12, basket up, tight on
the active area, both corners kept when a corner shooter matters). Engine cameras only (no digital zoom of the MP4).
One highlight at a time; GOLD = the advantage / the read we teach, dimmed RED = the help moment, white = context. Rings are
attached to the player (engine 'ring' on a player id): they are always under the right body. Micro-freezes 0.2-0.3 s
freeze the whole play (remap flat segment), never one player.
  python3 tactical/episodes/pointguard/v2/_gen-pg2-plates.py --out /tmp/pg2/plates.json --meta-out /tmp/pg2/plates-meta.json [--look2] [--only qa]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pg2_lib import (M, PL, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, episode)  # noqa: E402
import pg2_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92, 'fog': [44, 120]}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
SAFE = (0.06, 0.06, 0.2, 0.26)           # titles above (<= ~380 px), white subtitles below (subY ~1480)
PA, PB = 76, 12
REDD = '#B5473F'                          # dimmed red (owner V002: red only for the help moment, dimmed)
W = ED.wt
DEFS = ['X1', 'X2', 'X3', 'X4', 'X5']


def open_space(xy, fr, to, r=1.2, color=GOLD):
    return {'type': 'openSpace', 'at': E(xy), 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}


def screen_mark(p, fr, to):
    return {'type': 'screen', 'player': p, 'n': 2, 'flat': True, 'from': r3(fr), 'to': r3(to)}


def remap(anchors, freezes=()):
    """anchors [(local_t, plate_t)] at constant speed between them; freezes [(local_t, dur)] insert a flat segment (the
    whole play frozen) at local_t. Local times of anchors/freezes are given on the timeline WITH the earlier freezes, the
    last anchor's local time is the shot end: the segment containing a freeze runs faster by the freeze duration."""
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


def build(clean=False, look=None, only=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2 + 1e-6, ('speed', sid, round(s, 3), a, b)
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        assert rm[-1][1] <= PL[pk]['duration'] + 1e-6, ('past the play end', sid, rm[-1][1], PL[pk]['duration'])
        rm[-1][0] = d
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    L = lambda rm, pt: r3(inv(rm, pt))
    if only == 'qa':
        return build_qa(add, cur, shots, MAP, look)
    K, B, D, S_, H, I_, O_, Y = (M[k] for k in 'KBDSHIOY')
    # ================================================================ R01 HOOK (PH) 0-2.05: 1 already dribbling, X1 contains
    e0, e1 = 0.0, 2.05
    d = r3(e1 - e0)
    p0 = K['FIRST_DRIBBLE'] + 0.02
    rm = [[0, p0], [d, r3(p0 + d)]]
    cA = fixed('K', ['O1', 'X1'], [p0, p0 + 1.0, p0 + d], yaw=28, pitch=PA, fov=38, safe=SAFE, dmin=4.6, extra=[RIM])
    add('r01', 'R01 HOOK (player height, 3/4): #1 already dribbling (right hand), X1 in his stance containing', e0, e1, 'K', rm,
        [key(0, cA), key(d, dict(cA, dist=r3(cA['dist'] * 0.95)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05)])
    HOOK_CAM = cA
    # ================================================================ R01b + R02 OVERHEAD 2.05-8.2 match cut, then SCAN
    e0, e1 = 2.05, 8.2
    d = r3(e1 - e0)
    p1 = rm[-1][1]
    th = r3(W('help') - e0)
    ts = r3(W('spacing') - e0)
    tc = r3(W('clock') - e0)
    rm = remap([(0, p1), (d, r3(p1 + d - 0.25))], freezes=[(r3(th + 0.05), 0.25)])
    cO = fixed('K', ALL, [p1, p1 + 3.0, p1 + d], yaw=0, pitch=PB, fov=42, safe=SAFE, dmin=9.0, extra=[RIM, (6.6, 1.3, 0), (-6.6, 1.3, 0)])
    add('r02', 'R01b/R02 OVERHEAD (match cut) + SCAN: the help (X3, X4 sink), the spacing (corners, 45), the clock', e0, e1, 'K', rm,
        [key(0, dict(cO, dist=r3(cO['dist'] * 0.92))), key(1.2, cO, 'inOut'), key(d, dict(cO, dist=r3(cO['dist'] * 0.98)))],
        [ring('O1', 0.0, r3(th - 0.1), GOLD, 1.05),
         ring('X3', r3(th - 0.05), r3(ts - 0.1), REDD, 1.0), ring('X4', r3(th), r3(ts - 0.1), REDD, 1.0),
         open_space((-6.6, 1.4), r3(ts - 0.05), r3(tc - 0.1), 1.1), open_space((6.6, 1.4), r3(ts), r3(tc - 0.1), 1.1),
         open_space((-5.3, 7.0), r3(ts + 0.05), r3(tc - 0.1), 1.0),
         ring('O1', r3(tc - 0.1), d, GOLD, 1.05)])
    # ================================================================ R03 PUSH 8.2-10.25 (OV high): 3 v 2, draw, kick
    e0, e1 = 8.2, 10.25
    d = r3(e1 - e0)
    pk0 = B['kick'] - 1.55
    rm = [[0, r3(pk0)], [d, r3(pk0 + d * 1.15)]]
    cB = fixed('B', ['O1', 'O2', 'O3', 'X1', 'X2'], [pk0, B['kick'], pk0 + d * 1.15], yaw=0, pitch=PB + 8, fov=44, safe=SAFE, dmin=9.0, dmax=70.0, extra=[RIM])
    tk = L(rm, B['kick'])
    add('r03', 'R03 PUSH (overhead): 3 v 2, 1 pushes the middle (live dribble), draws X1, kick to 3', e0, e1, 'B', rm,
        [key(0, dict(cB, dist=r3(cB['dist'] * 1.03))), key(d, cB, 'inOut')],
        [ring('O1', 0.0, r3(tk + 0.2), GOLD, 1.05), route('O2', 1.4, 4.4, 0.0, r3(tk), WHITE, False, 0.1, 30.0),
         route('O3', 1.6, 5.0, 0.0, r3(tk), WHITE, False, 0.1, 30.0),
         bpath('O1', 'O3', r3(tk - 0.05), d, GOLD, 0.35), ring('O3', r3(tk + 0.3), d, GOLD, 1.05)])
    # ================================================================ R04 ORGANIZE 10.25-12.45 (OV): no advantage, slows down at the top
    e0, e1 = 10.25, 12.45
    d = r3(e1 - e0)
    cR = fixed('H', ALL, [2.8, 4.6, 6.6], yaw=0, pitch=PB, fov=42, safe=SAFE, dmin=9.0, extra=[RIM, (7.2, 1.3, 0.0), (-7.2, 1.3, 0.0)])
    p0 = 0.55
    rm = [[0, p0], [d, r3(D['SCREEN_SET'] - 0.05)]]
    add('r04', 'R04 ORGANIZE (overhead, the PnR framing): five defenders back, 1 slows down at the top, 5 comes up to screen', e0, e1, 'D', rm,
        [key(0, dict(cR, dist=r3(cR['dist'] * 1.05))), key(d, cR, 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), route('O5', 1.0, D['SCREEN_SET'], 0.9, d, WHITE, False, 0.1, 30.0)])
    # ================================================================ R05 READ 1 DROP 12.45-16.45 (OV, cR)
    e0, e1 = 12.45, 16.45
    d = r3(e1 - e0)
    p0 = rm[-1][1]
    tdr = r3(W('drops') - e0)
    rm = remap([(0, p0), (d, r3(D['shot'] + 0.95))], freezes=[(r3(tdr + 0.2), 0.25)])
    tsh = L(rm, D['shot'])
    add('r05', 'R05 READ 1 (overhead): X5 DROPS with the roller -> 1 attacks the space, two-foot stop, pull-up', e0, e1, 'D', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.97)), 'inOut')],
        [ring('O1', 0.0, r3(tdr - 0.1), GOLD, 1.05), screen_mark('O5', 0.0, r3(L(rm, D['ballscreen_hit']) + 0.4)),
         ring('X5', r3(tdr - 0.05), r3(tsh - 0.2), REDD, 1.0), open_space((1.9, 7.6), r3(tdr + 0.25), r3(tsh), 1.25),
         ring('O1', r3(tsh - 0.15), d, GOLD, 1.05)])
    # ================================================================ R06 READ 2 STEPS UP 16.45-20.25 (OV, cR, same instant)
    e0, e1 = 16.45, 20.25
    d = r3(e1 - e0)
    p0 = D['SCREEN_SET'] - 0.05
    tup = r3(W('steps') - e0)
    rm = remap([(0, p0), (d, r3(S_['layup_in'] + 0.05))], freezes=[(r3(tup + 0.25), 0.2)])
    tpk, tpc = L(rm, S_['pocket']), L(rm, S_['pocket_c'])
    add('r06', 'R06 READ 2 (overhead, same framing): X5 STEPS UP to contain -> pocket pass to the roller, catch, layup', e0, e1, 'S', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.97)), 'inOut')],
        [ring('O1', 0.0, r3(tup - 0.05), GOLD, 1.05), screen_mark('O5', 0.0, r3(L(rm, S_['ballscreen_hit']) + 0.4)),
         ring('X5', r3(tup), r3(tpk), REDD, 1.0),
         bpath('O1', 'O5', r3(tpk - 0.05), r3(tpc + 0.4), GOLD, 0.35), ring('O5', r3(tpk - 0.2), d, GOLD, 1.05)])
    # ================================================================ R07 READ 3 HELP 20.25-24.2 (OV, cR)
    e0, e1 = 20.25, 24.2
    d = r3(e1 - e0)
    p0 = H['WEAK_SIDE_HELP'] - 0.22
    thc = r3(W('commits') - e0)
    rm = remap([(0, p0), (d, r3(H['shot_in'] - 0.12))], freezes=[(r3(thc + 0.1), 0.25)])
    tsk, tcc = L(rm, H['skip']), L(rm, H['CORNER_CATCH'])
    add('r07', 'R07 READ 3 (overhead, same framing): X3 leaves the corner to tag the roller -> skip pass to 3, corner three', e0, e1, 'H', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.98)), 'inOut')],
        [ring('O1', 0.0, r3(thc - 0.1), GOLD, 1.0),
         ring('X3', r3(thc - 0.05), r3(tsk + 0.2), REDD, 1.0),
         bpath('O1', 'O3', r3(tsk - 0.05), r3(tcc + 0.5), GOLD, 0.35), ring('O3', r3(tsk - 0.1), d, GOLD, 1.05)])
    # ================================================================ R08 SKILLS 24.2-28.3 (PH 3/4): both hands, change pace, pull up
    e0, e1 = 24.2, 28.3
    d = r3(e1 - e0)
    tb, tcp, tpu = r3(W('both') - e0), r3(W('change') - e0), r3(W('pull') - e0)
    tx_, th_, tr_ = r3(tb - 0.1), r3(tcp - 0.25), r3(tpu + 0.42)   # crossover on 'Both hands', hesitation on 'Change pace', release after 'Pull up'
    rm = [[0, 0.0], [tx_, r3(I_['CROSSOVER'])], [th_, r3(I_['HESITATION'])], [tr_, r3(I_['PULL_UP'])], [d, r3(I_['PULL_UP'] + (d - tr_))]]
    cK = fixed('I', ['O1', 'X1'], [0.0, 1.5, 3.0, 3.9], yaw=-30, pitch=PA, fov=38, safe=SAFE, dmin=4.6, extra=[RIM])
    add('r08', 'R08 BE A THREAT (player height): left hand, crossover (real bounce) to the right, hesitation + burst, pull-up', e0, e1, 'I', rm,
        [key(0, cK), key(d, dict(cK, dist=r3(cK['dist'] * 0.95)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05)])
    # ================================================================ R09 DEFENSE 28.3-31.9 (PH): our #1 (white) contains, communicates
    e0, e1 = 28.3, 31.9
    d = r3(e1 - e0)
    tct, tcm = r3(W('contain') - e0), r3(W('communicate') - e0)
    rm = [[0, 0.25], [r3(tct + 0.2), r3(O_['CONTAIN'])], [r3(tcm + 0.1), r3(O_['COMMUNICATE'] + 0.15)], [d, r3(O_['ballscreen_hit'])]]
    cD = fixed('O', ['O1', 'X1', 'O5', 'X5'], [0.25, 1.4, 2.4, 3.6], yaw=24, pitch=PA - 2, fov=40, safe=SAFE, dmin=5.2, extra=[RIM])
    add('r09', 'R09 DEFENSE (player height): our #1 (white) slides and contains a navy ball handler who really dribbles; calls the screen', e0, e1, 'O', rm,
        [key(0, dict(cD, dist=r3(cD['dist'] * 0.94))), key(d, cD, 'inOut')],
        [ring('X1', 0.0, d, GOLD, 1.05), ring('X5', r3(tcm + 0.2), d, WHITE, 0.95),
         screen_mark('O5', r3(max(0.0, L(rm, O_['ballscreen']) - 0.1)), d)],
        scr=[pin('X1', 'SCREEN LEFT!', r3(tcm), r3(tcm + 1.1), tone='mark')])
    # ================================================================ R10 PAYOFF 31.9-36.2 (OV): draw two, kick to 4, extra pass, corner three
    e0, e1 = 31.9, 36.2
    d = r3(e1 - e0)
    p0 = 0.15
    rm = [[0, p0], [d, r3(Y['shot_in'] - 0.1)]]
    sp = (rm[-1][1] - p0) / d
    t2, tk, tkc, tx, txc = L(rm, Y['DRAWS_TWO']), L(rm, Y['kick']), L(rm, Y['kick_c']), L(rm, Y['extra']), L(rm, Y['extra_c'])
    cY = fixed('Y', ALL, [p0, Y['kick'], Y['shot']], yaw=0, pitch=PB, fov=42, safe=SAFE, dmin=9.0, extra=[RIM, (-7.2, 1.3, 0.0)])
    add('r10', f'R10 MAKE EVERYONE BETTER (overhead): 1 draws two, kick to 4 at the 45, extra pass to 3, corner three (speed {sp:.2f})', e0, e1, 'Y', rm,
        [key(0, cY), key(d, dict(cY, dist=r3(cY['dist'] * 0.97)), 'inOut')],
        [ring('O1', 0.0, r3(tk + 0.2), GOLD, 1.05), ring('X1', r3(t2 - 0.5), r3(tkc), REDD, 1.0), ring('X4', r3(t2 - 0.4), r3(tkc), REDD, 1.0),
         bpath('O1', 'O4', r3(tk - 0.05), d, GOLD, 0.35), ring('O4', r3(tk), r3(tx + 0.2), GOLD, 1.0),
         bpath('O4', 'O3', r3(tx - 0.05), d, GOLD, 0.35), ring('O3', r3(tx), d, GOLD, 1.05)])
    # ================================================================ R11 LOOP + CTA 36.2-37.4 (PH, the hook camera): catch, face-up, first dribble
    e0, e1 = 36.2, ED.DUR
    d = r3(e1 - e0)
    p0 = r3(K['FIRST_DRIBBLE'] + 0.02 - d)
    rm = [[0, p0], [d, r3(K['FIRST_DRIBBLE'] + 0.02)]]
    add('r11', 'R11 LOOP (player height, the hook camera): catch at the top, face-up, first dribble -> frame 0', e0, e1, 'K', rm,
        [key(0, dict(HOOK_CAM, dist=r3(HOOK_CAM['dist'] * 1.04))), key(d, HOOK_CAM, 'inOut')],
        [])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-pg2-plates', 'THE POINT GUARD V002 (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP}


def build_qa(add, cur, shots, MAP, look):
    """ANIMATION QA (owner V002): the same 7.0 s action twice at 1x (player height 3/4, then overhead), then the key
    moments at 0.25x (crossover bounce, pass and catch) from player height. Rings off: the bodies and the ball are judged."""
    Q = M['Q']
    T = r3(Q['shot_in'] + 0.4)
    cP = fixed('Q', ['O1', 'X1', 'O4'], [r3(0.2 * i) for i in range(int(T / 0.2) + 1)], yaw=28, pitch=PA, fov=40, safe=SAFE, dmin=5.0, extra=[RIM])  # dense: V002 QA v1 cropped 1 at the frame edge (t 1.0)
    cO = fixed('Q', ALL, [0.0, 3.0, 6.0], yaw=0, pitch=PB, fov=42, safe=SAFE, dmin=9.0, extra=[RIM])
    t = 0.0
    add('qa1', 'QA 1x PLAYER HEIGHT: right-hand dribble, crossover left, change of pace, pass, catch, shot', t, T, 'Q', [[0, 0.0], [T, T]], [key(0, cP)], [])
    t += T
    add('qa2', 'QA 1x OVERHEAD: same action', t, t + T, 'Q', [[0, 0.0], [T, T]], [key(0, cO)], [])
    t += T
    cC = fixed('Q', ['O1', 'X1'], [0.6, 1.0, 1.5], yaw=40, pitch=PA, fov=34, safe=SAFE, dmin=3.6)
    a, b = 0.55, 1.75
    d = r3((b - a) / 0.25)
    add('qa3', 'QA 0.25x: the crossover (floor contact, hand change)', t, t + d, 'Q', [[0, a], [d, b]], [key(0, cC)], [])
    t += d
    cK = fixed('Q', ['O1', 'O4'], [Q['kick'] - 0.3, Q['CATCH'] + 0.3], yaw=-35, pitch=PA, fov=40, safe=SAFE, dmin=4.5)
    a, b = r3(Q['kick'] - 0.35), r3(Q['CATCH'] + 0.45)
    d = r3((b - a) / 0.25)
    add('qa4', 'QA 0.25x: pass release and two-hand catch', t, t + d, 'Q', [[0, a], [d, b]], [key(0, cK)], [])
    t += d
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-pg2-qa', 'THE POINT GUARD V002 animation QA', look=look)}
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--look2', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args()
    props, meta = build(a.clean, LOOK2 if a.look2 else None, a.only)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit']) for m in meta['map']])
