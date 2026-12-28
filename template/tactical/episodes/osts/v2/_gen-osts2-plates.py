#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V002 - 3D plates (owner Master Prompt V002, 20 Dec 2026). Same characters, arena, palette
and engine as V001; new plays osts2-a / osts2-b (natural tempo, real shooting window, both defenders commit before the pass).
Camera families (owner V002 §9, 3D re-framing only, no digital zoom): TACTICAL MASTER (basket up, steeper pitch so the floor fills
the 9:16 frame and the empty stand shrinks; WIDE = all ten, TIGHT = the action side 1-3-4 + X1-X3-X4 + rim), PLAYER HEIGHT
(3/4 inserts: the screen, the shot, the finish). Every shot is a remap of the REAL audited play (speeds 0.2-1.2 as editing;
one 0.45 s freeze = the brief's read-B suspension). Graphics (owner V002 §10): dashed white pass arrows, O4 gold pulse at the
screen, soft-blue rings on X3/X4, gold lane for 4 ONLY once both defenders have committed, SHOOT / PASS in the recap.
  python3 tactical/episodes/osts/v2/_gen-osts2-plates.py --out /tmp/os2/plates.json --meta-out /tmp/os2/plates-meta.json --look2
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pointguard', 'v3'))
from osts2_lib import M, PL, ALL, r3, key, fixed, inv, episode, pass_arrow, pulse, blue, WHITE  # noqa: E402
import pg3_fx as FX  # noqa: E402
import osts2_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92, 'fog': [44, 120]}
RIM = (0.0, 1.575, 3.05)
SAFE_A = (0.04, 0.04, 0.17, 0.21)
SAFE_B = (0.07, 0.07, 0.20, 0.24)
PA, PE, PW = 64, 42, 36
A, B = M['A'], M['B']
W = ED.wt


def camA(pk, ids, pts, yaw=0, fov=38, dmin=7.0, pitch=None, safe=None):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch or PE, fov=fov, safe=safe or SAFE_A, dmin=dmin, dmax=60.0, extra=[RIM])


def camB(pk, ids, pts, yaw=-40, fov=38, dmin=4.6, pitch=PA, rim=True):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=SAFE_B, dmin=dmin, extra=[RIM] if rim else [])


def remap(anchors):
    """anchors [(edit_local, play)] -> remap list (speed checked in add())"""
    return [[r3(a), r3(b)] for a, b in anchors]


def build(look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        assert abs(cur[0] - e0) < 0.02, ('timeline gap', sid, cur[0], e0)
        spd = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2 + 1e-6, ('speed', sid, round(s, 3), a, b)
            spd.append(r3(s))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        assert rm[-1][1] <= PL[pk]['duration'] + 1e-6, ('past the play end', sid, rm[-1][1], PL[pk]['duration'])
        rm[-1][0] = d
        ov = [o for o in ov3 if o is not None and o['to'] > o['from'] + 0.05]
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov, 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm, 'speeds': spd,
                    'fx': [o['type'] for o in ov]})
        cur[0] = r3(cur[0] + d)

    L = lambda rm, pt: r3(inv(rm, pt))
    ACT = ['O1', 'O3', 'O4', 'X1', 'X3', 'X4']
    cW = camA('A', ALL, [0.0, 1.0, 2.5, 4.0, 5.5], fov=40, pitch=PW)
    cT = camA('A', ACT, [6.4, 7.5, 8.2, 9.0, 9.9, 10.7, 11.3], fov=38)
    cTb = camA('B', ['O1', 'O3', 'O4', 'X3', 'X4'], [9.9, 10.7, 11.4, 12.0], fov=38)
    cM = dict(cT, dist=r3(max(cT['dist'], cTb['dist']) * 1.02))
    pulse_ = lambda a, b: pulse('O4', a, b)
    # ================================================ HOOK (player height flashes): the screen / read A shot / read B pass
    e0, e1 = 0.0, 1.05
    rm = remap([(0, 8.35), (1.05, 9.40)])
    c = camB('A', ['O3', 'O4', 'X3', 'X4'], [8.35, 8.9, 9.4], yaw=-50, fov=40, rim=False)
    add('h1', 'HOOK 1 "One screen" (player height): 4 sets the off-ball screen, 3 comes off it, X3 runs into it', e0, e1, 'A', rm,
        [key(0, c), key(1.05, dict(c, dist=r3(c['dist'] * 0.95)), 'inOut')], [pulse_(0.0, 1.05), blue('X3', 0.1, 1.05)])
    e0, e1 = 1.05, 2.15
    rm = remap([(0, 10.95), (1.1, 12.05)])
    c = camB('A', ['O3', 'X3'], [10.95, 11.29, 11.8], yaw=-28, fov=42, pitch=60, rim=False)
    add('h2', 'HOOK 2 "two ways": read A, catch and shoot over the late closeout, the ball in flight', e0, e1, 'A', rm,
        [key(0, c), key(1.1, dict(c, dist=r3(c['dist'] * 0.96)), 'inOut')], [FX.focus_ring('O3', 0.0, 0.5), blue('X3', 0.0, 1.1)])
    e0, e1 = 2.15, 3.25
    rm = remap([(0, 11.0), (1.1, 12.1)])
    c = camB('B', ['O3', 'X3', 'X4', 'O4'], [11.0, 11.5, 12.1], yaw=-25, fov=42, pitch=58, rim=False)
    add('h3', 'HOOK 3 "to score": read B, two on 3, the extra pass to 4 diving', e0, e1, 'B', rm,
        [key(0, c), key(1.1, dict(c, dist=r3(c['dist'] * 0.96)), 'inOut')],
        [blue('X3', 0.0, 1.1), blue('X4', 0.0, 1.1), FX.trail(0.35, 1.1)])
    # ================================================ "BUT THE KEY... ISN'T THE BALL" + SETUP (tactical master, one shot)
    e0, e1 = 3.25, r3(W('One', 3) + 0.0)          # placeholder end, recomputed below
    t_p32 = W('passes') + 0.05                    # 3 -> 2 release on "passes"
    X = t_p32 - A['p32']                          # play 0 at edit X (real tempo from here)
    e_p21c = X + A['p21_c']
    e_o4 = e_p21c + (7.0 - A['p21_c']) / 0.6      # "now watch four": 0.6 slow focus while 1 catches, until 4 starts to move
    e_c13 = e_o4 + (A['p13_c'] - 7.0)
    e1 = r3(e_c13 + 0.1)
    rm = remap([(0, 0.0), (t_p32 - e0, A['p32']), (e_p21c - e0, A['p21_c']), (e_o4 - e0, 7.0), (e1 - e0, A['p13_c'] + 0.1)])
    d = r3(e1 - e0)
    lt = lambda k: L(rm, A[k])
    key_end = r3(W('ball') + 0.35 - e0)
    add('s1', 'KEY + SETUP (tactical master): the formation, 4 pulses (the key is not the ball); 3 -> 2 and cuts to the weak side, '
        '1 lifts, 2 -> 1, "now watch four" (0.6 focus), 4 sets the off-ball screen, 3 comes off it, 1 finds 3', e0, e1, 'A', rm,
        [key(0, cW), key(r3(L(rm, 5.2)), cW), key(r3(L(rm, 6.9)), cM, 'inOut'), key(d, cM)],
        [pulse_(r3(W('key') - e0 - 0.1), key_end),
         FX.focus_ring('O3', r3(key_end), r3(lt('p32') + 0.15)),
         pass_arrow('A', 'O3', 'O2', A['p32'], A['p32_c'], r3(lt('p32') - 0.3), r3(lt('p32_c') + 0.15)),
         FX.route('O3', A['CUT'], A['CUT_END'], r3(lt('CUT')), r3(lt('CUT_END') + 0.3)),
         FX.route('O1', A['LIFT'], A['LIFT_CATCH'] - 0.2, r3(lt('LIFT') - 0.05), r3(lt('p21') + 0.2)),
         pass_arrow('A', 'O2', 'O1', A['p21'], A['p21_c'], r3(lt('p21') - 0.3), r3(lt('p21_c') + 0.15)),
         pulse_(r3(L(rm, 6.75)), r3(lt('offscreen_hit') + 0.5)),
         blue('X4', r3(lt('SCREEN_SET') - 0.2), r3(lt('p13') + 0.3)),
         blue('X3', r3(lt('USE_SCREEN') - 0.2), d),
         FX.route('O3', A['USE_SCREEN'], A['WING'], r3(lt('USE_SCREEN')), d),
         pass_arrow('A', 'O1', 'O3', A['p13'], A['p13_c'], r3(lt('p13') - 0.3), d),
         FX.trail(r3(lt('p13')), d)])
    # ================================================ READ 01 (player height, re-angle from just before the pass)
    e0 = e1
    e1 = 21.5
    tc = W('defender') + 0.4                          # catch while "defender..." is spoken; the window is seen on "late"
    rmA = remap([(0, A['p13_c'] - (tc - e0)), (tc - e0, A['p13_c']), (tc - e0 + 0.5, A['p13_c'] + 0.225),
                 (tc - e0 + 0.5 + (A['shot'] - A['p13_c'] - 0.225), A['shot'])])
    t_sh = rmA[-1][0]
    rmA.append([r3(t_sh + (A['shot_in'] - A['shot'])), A['shot_in']])
    rmA.append([r3(e1 - e0), r3(A['shot_in'] + 0.6 * (e1 - e0 - rmA[-1][0]))])
    c = camB('A', ['O3', 'X3', 'X4'], [A['p13_c'], A['shot'], A['shot'] + 0.6], yaw=-110, fov=40)  # side-on to the O3-X3 line: the gap reads
    tin = L(rmA, A['shot_in'])
    add('ra', 'READ 01 (player height, re-angle from just before the pass): 3 catches balanced, X3 still behind the screen, X4 home '
        'with 4: the shooting window (slow 0.45 on the catch), catch and shoot, late closeout, the ball through the net',
        e0, e1, 'A', rmA, [key(0, c), key(r3(e1 - e0), dict(c, dist=r3(c['dist'] * 0.94)), 'inOut')],
        [pass_arrow('A', 'O1', 'O3', A['p13'], A['p13_c'], 0.0, r3(L(rmA, A['p13_c']) + 0.1)),
         FX.focus_ring('O3', r3(L(rmA, A['p13_c']) - 0.1), r3(L(rmA, A['shot']) + 0.25)),
         blue('X3', 0.0, r3(tin + 0.4)),
         FX.space('O3', ['X3', 'X4'], r3(L(rmA, A['p13_c']) + 0.05), r3(L(rmA, A['shot']) + 0.1), maxR=1.6),
         FX.trail(r3(L(rmA, A['shot'])), r3(tin)), FX.hoop(tin, r3(e1 - e0))])
    # ================================================ READ 02 (tactical master, same framing as the setup)
    e0, e1 = 21.5, None
    t_jump = W('jump')
    P0 = B['BOTH_COMMIT'] - (t_jump - e0)
    l_c = r3(B['p13_c'] - P0)
    fz = 11.36
    l_fz = r3(l_c + (fz - B['p13_c']) / 0.75)
    l_go = r3(l_fz + 0.45)
    l_rel = r3(l_go + (B['p34'] - fz) / 0.8)
    l_cat = r3(l_rel + (B['p34_c'] - B['p34']) / 0.8)
    e1 = r3(e0 + l_cat)
    rmB = remap([(0, P0), (l_c, B['p13_c']), (l_fz, fz), (l_go, fz), (l_rel, B['p34']), (l_cat, B['p34_c'])])
    tco, tdv = L(rmB, B['BOTH_COMMIT']), L(rmB, B['DIVE'])
    add('rb', 'READ 02 (tactical master): X3 chases AND X4 leaves the screener (both commit, blue), 3 catches with two on him, '
        '4 dives: 0.45 s suspension with the gold lane (4 free only now), the extra pass (dashed), 4 catches', e0, e1, 'B', rmB,
        [key(0, cM), key(r3(e1 - e0), dict(cM, dist=r3(cM['dist'] * 0.97)), 'inOut')],
        [pass_arrow('B', 'O1', 'O3', B['p13'], B['p13_c'], r3(L(rmB, B['p13']) - 0.3), r3(l_c + 0.15)),
         blue('X3', 0.0, r3(l_rel + 0.3)), blue('X4', r3(tco - 0.25), r3(l_rel + 0.3)),
         FX.help_arrow('X4', B['BOTH_COMMIT'] - 0.1, r3(B['BOTH_COMMIT'] + 0.8), r3(tco - 0.1), r3(l_c + 0.3)),
         FX.focus_ring('O3', r3(l_c - 0.1), r3(l_rel + 0.1)),
         FX.roll_lane('O4', B['DIVE'], B['p34_c'], r3(tdv - 0.05), r3(e1 - e0)),
         pass_arrow('B', 'O3', 'O4', B['p34'], B['p34_c'], r3(l_fz + 0.1), r3(e1 - e0)),
         FX.trail(r3(l_rel), r3(e1 - e0))])
    e0, e1 = e1, 28.85
    rmB2 = remap([(0, B['p34_c']), (B['layup_in'] - B['p34_c'], B['layup_in'])])
    rmB2.append([r3(e1 - e0), r3(B['layup_in'] + 0.6 * (e1 - e0 - rmB2[-1][0]))])
    c = camB('B', ['O4'], [B['p34_c'], B['gather'], B['layup'], B['layup_in']], yaw=-35, fov=40, pitch=62)
    add('rb2', 'READ 02 finish (player height): 4 catches on the move, two legal steps, layup, X5 late from the weak side',
        e0, e1, 'B', rmB2, [key(0, c), key(r3(e1 - e0), dict(c, dist=r3(c['dist'] * 0.95)), 'inOut')],
        [FX.lock('O4', 0.0, r3(L(rmB2, B['layup']))), FX.hoop(L(rmB2, B['layup_in']), r3(e1 - e0))])
    # ================================================ RECAP: same action (screen) / SHOOT / PASS (same framing, same instant)
    e0, e1 = 28.85, 30.15
    add('r1', 'RECAP "same action": the screen (tactical master)', e0, e1, 'A', remap([(0, 8.1), (1.3, 9.4)]), [key(0, cM), key(1.3, cM)],
        [pulse_(0.0, 1.3), FX.route('O3', A['USE_SCREEN'], A['WING'], 0.0, 1.3)])
    e0, e1 = 30.15, 31.6
    add('r2', 'RECAP read 01 SHOOT (same framing): X3 behind, the catch and shot', e0, e1, 'A', remap([(0, 10.55), (1.45, 12.0)]),
        [key(0, cM), key(1.45, cM)], [FX.focus_ring('O3', 0.0, 1.45), blue('X3', 0.0, 1.45), FX.trail(0.74, 1.45)],
        scr=[{'type': 'pin', 'player': 'O3', 'text': 'SHOOT', 'tone': 'gold', 'from': 0.05, 'to': 1.45, 'size': 42, 'z': 2.0, 'dy': -46}])
    e0, e1 = 31.6, 33.15
    add('r3', 'RECAP read 02 PASS (same framing, same instant): two on 3, 4 free, the extra pass', e0, e1, 'B',
        remap([(0, 10.6), (1.55, 12.15)]), [key(0, cM), key(1.55, cM)],
        [blue('X3', 0.0, 1.55), blue('X4', 0.0, 1.55), FX.roll_lane('O4', B['DIVE'], B['p34_c'], 0.69, 1.55), FX.trail(0.81, 1.55)],
        scr=[{'type': 'pin', 'player': 'O4', 'text': 'PASS', 'tone': 'gold', 'from': 0.05, 'to': 1.55, 'size': 42, 'z': 2.0, 'dy': -46}])
    e0, e1 = 33.15, ED.DUR
    d = r3(e1 - e0)
    add('r4', 'QUESTION + CTA: the screen moment, slow 0.3 (how would you guard it?)', e0, e1, 'A', remap([(0, 8.0), (d, 8.0 + 0.3 * d)]),
        [key(0, cM), key(d, dict(cM, dist=r3(cM['dist'] * 0.93)), 'inOut')],
        [pulse_(0.0, d), blue('X3', 0.0, d), blue('X4', 0.0, d)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-osts2-plates', 'ONE SCREEN. TWO WAYS TO SCORE. V002 (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--look2', action='store_true')
    a = ap.parse_args()
    props, meta = build(LOOK2 if a.look2 else None)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'])
    for m in meta['map']:
        print(f"{m['id']:4s} {m['edit'][0]:6.2f}-{m['edit'][1]:6.2f} speeds {m['speeds']} remap {[[round(a,2),round(b,2)] for a,b in m['remap']]}")
