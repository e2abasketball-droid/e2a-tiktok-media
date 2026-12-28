#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V001 - 3D plates (owner Master Prompt V001, 20 Dec 2026).
Two camera families (owner §10): A = TACTICAL MASTER (elevated from half court, basket up, all ten players + rim, the main
camera for the setup and both decisions) and B = PLAYER HEIGHT (3/4, short inserts: the screen, the catch-and-shoot, the
finish). Each shot is a remap of the REAL play (osts-a / osts-b, audited): speed 0.2-1.2 (micro ramps only as editing),
freezes = everything stopped together (decision micro-freeze 0.3 s). Every graphic is an engine overlay computed per frame
from the play (pointguard/v3/pg3_fx.py kit): gold = the advantage / the read, soft blue = the defenders whose decision
creates it, white = context. Max 1-2 graphics per beat.
  python3 tactical/episodes/osts/_gen-osts-plates.py --out /tmp/os/plates.json --meta-out /tmp/os/plates-meta.json --look2
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pointguard', 'v3'))
from osts_lib import M, PL, ALL, r3, key, fixed, inv, episode, tmc  # noqa: E402
import pg3_fx as FX  # noqa: E402
import osts_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92, 'fog': [44, 120]}
RIM = (0.0, 1.575, 3.05)
SAFE_A = (0.05, 0.05, 0.16, 0.20)
SAFE_B = (0.07, 0.07, 0.20, 0.24)
PA, PE = 74, 46
A, B = M['A'], M['B']
W = ED.wt
OFFS = ['O1', 'O2', 'O3', 'O4', 'O5']


def camA(pk, ids, pts, yaw=0, fov=38, dmin=7.0, pitch=None, safe=None):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch or PE, fov=fov, safe=safe or SAFE_A, dmin=dmin, dmax=60.0, extra=[RIM])


def camB(pk, ids, pts, yaw=-40, fov=38, dmin=4.6, pitch=PA, rim=True):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=SAFE_B, dmin=dmin, extra=[RIM] if rim else [])


def build(look=None, fx='A'):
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
        rm[-1][0] = d
        ov = [o for o in ov3 if o is not None and o['to'] > o['from'] + 0.05]
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov, 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm,
                    'fx': [o['type'] for o in ov]})
        cur[0] = r3(cur[0] + d)

    L = lambda rm, pt: r3(inv(rm, pt))
    # master tactical framing: all ten + rim over the whole setup (one stable camera for setup AND both reads)
    # Mobile-First master (basket up, active players only, VISUAL SYSTEM V2): WIDE (all ten) while the ball is on the right
    # wing, then a push-in onto the action side (1, 3, 4, X1, X3, X4 + rim) from the 2 -> 1 pass on; the same TIGHT framing
    # is used for the setup end, read B and the recap (same map, same orientation)
    cW = camA('A', ALL, [0.0, 0.8, 1.6, 2.6, 3.5], fov=38)
    cT = camA('A', ['O1', 'O3', 'O4', 'X1', 'X3', 'X4'], [4.1, 5.0, 5.9, 6.3, 6.9], fov=38)
    cTb = camA('B', ['O1', 'O3', 'O4', 'X3', 'X4'], [5.1, 6.3, 7.15], fov=38)
    cT = dict(cT, dist=r3(max(cT['dist'], cTb['dist']) * 1.03))
    cM = cT
    # ================================================ HOOK h1 (B): the screen. 3 comes off 4, X3 runs into it
    e0, e1 = 0.0, 0.85
    rm = [[0, 4.30], [0.85, 5.15]]
    cH1 = camB('A', ['O3', 'O4', 'X3'], [4.3, 4.7, 5.15], yaw=-55, fov=40)
    add('h1', 'HOOK 1 (player height): the off-ball screen, 3 comes off 4, X3 runs into it', e0, e1, 'A', rm,
        [key(0, cH1), key(0.85, dict(cH1, dist=r3(cH1['dist'] * 0.95)), 'inOut')],
        [FX.screen('O4', 0.0, 0.85), FX.focus_ring('O3', 0.0, 0.85)])
    # ================================================ HOOK h2 (A close): read A window (catch -> shot)
    e0, e1 = 0.85, 1.6
    rm = [[0, 6.40], [0.75, 7.15]]
    cH2 = camB('A', ['O3', 'X3', 'X4', 'O4'], [6.4, 6.84, 7.1], yaw=-25, fov=42, pitch=62)
    add('h2', 'HOOK 2: read A flash, X3 trails, the shooting window (real space to X3), the release', e0, e1, 'A', rm,
        [key(0, cH2), key(0.75, dict(cH2, dist=r3(cH2['dist'] * 0.96)), 'inOut')],
        [FX.space('O3', ['X3', 'X4'], 0.0, 0.5, maxR=1.4), FX.focus_ring('O3', 0.0, 0.75)])
    # ================================================ HOOK h3: read B flash, two on 3, the pass to 4 diving
    e0, e1 = 1.6, 2.35
    rm = [[0, 6.40], [0.75, 7.15]]
    cH3 = camB('B', ['O3', 'X3', 'X4', 'O4'], [6.4, 6.8, 7.15], yaw=-25, fov=42, pitch=62)
    add('h3', 'HOOK 3: read B flash, X3 + X4 on 3, the bounce pass to 4 cutting', e0, e1, 'B', rm,
        [key(0, cH3), key(0.75, dict(cH3, dist=r3(cH3['dist'] * 0.96)), 'inOut')],
        [FX.def_mark('X3', 0.0, 0.75), FX.def_mark('X4', 0.0, 0.75), FX.trail(0.12, 0.75)])
    # ================================================ SETUP (A master), anchored to the voice
    e0, e1 = 2.35, 9.40
    tp, tr, ts, tf = W('passes'), W('receive'), W('screens'), W('finds')
    rm = [[0, 0.0], [r3(tp - e0), A['p32']], [r3(tr + 0.24 - e0), A['p21']], [r3(ts - e0), A['USE_SCREEN']],
          [r3(tf - e0), A['FORK']]]
    rm.append([r3(e1 - e0), r3(A['FORK'] + 0.8 * (e1 - tf))])
    d = r3(e1 - e0)
    t32, t21, tset, tgo, thit, t13 = (L(rm, A[k]) for k in ('p32', 'p21', 'SCREEN_SET', 'USE_SCREEN', 'offscreen_hit', 'p13'))
    add('s1', 'SETUP (tactical master): 3 -> 2 and cuts to the weak side, 1 lifts, 2 -> 1, 4 sets the off-ball screen, 3 comes off '
        'it, 1 finds 3 (voice anchors: passes / receive / screens / finds)', e0, e1, 'A', rm,
        [key(0, cW), key(r3(L(rm, 3.35)), cW), key(r3(L(rm, 4.05)), cT, 'inOut'), key(d, cT)],
        [FX.focus_ring('O3', 0.0, r3(t32 + 0.1)),
         FX.pass_lane('O3', 'O2', A['p32_c'], A['p32'], ['X3', 'X2'], r3(t32 - 0.35), r3(t32 + 0.02)),
         FX.route('O3', A['CUT'], A['CUT_END'], r3(t32 + 0.1), r3(L(rm, A['CUT_END']) + 0.3)),
         FX.route('O1', A['LIFT'], A['LIFT_CATCH'] - 0.2, r3(L(rm, A['LIFT']) - 0.05), r3(t21 + 0.25)),
         FX.pass_lane('O2', 'O1', A['p21_c'], A['p21'], ['X2', 'X1'], r3(t21 - 0.4), r3(t21 + 0.02)),
         FX.screen('O4', r3(tset), r3(t13 + 0.3)),
         FX.def_mark('X3', r3(tgo - 0.1), r3(thit + 0.6)),
         FX.route('O3', A['USE_SCREEN'], A['WING'], r3(tgo), r3(t13 + 0.2)),
         FX.pass_lane('O1', 'O3', A['p13_c'], A['p13'], ['X1', 'X3', 'X4'], r3(t13 - 0.45), r3(t13 + 0.02)),
         FX.trail(r3(t13), d)])
    # ================================================ READ A (B player height): catch, decision freeze, shot, swish
    e0, e1 = 9.40, 12.70
    q0 = rm[-1][1]
    tsh = W('shoot')
    tc = r3(e0 + (A['p13_c'] - q0) / 0.95)
    rmA = [[0, q0], [r3(tc - e0), A['p13_c']], [r3(tc - e0 + 0.02), r3(A['p13_c'] + 0.02)], [r3(tc - e0 + 0.32), r3(A['p13_c'] + 0.02)],
           [r3(tsh - e0), A['shot']], [r3(tsh - e0 + 1.07 / 0.9), A['shot_in']]]
    rmA.append([r3(e1 - e0), r3(A['shot_in'] + 0.9 * (e1 - e0 - rmA[-1][0]))])
    cRA = camB('A', ['O3', 'X3', 'X4'], [A['p13_c'], A['shot'], A['shot'] + 0.5], yaw=-30, fov=40)
    tin = L(rmA, A['shot_in'])
    add('ra', 'READ A (player height): 3 catches balanced, X3 still trailing behind the screen, X4 stays with 4: decision micro '
        'freeze, catch and shoot, the ball through the net', e0, e1, 'A', rmA,
        [key(0, cRA), key(r3(e1 - e0), dict(cRA, dist=r3(cRA['dist'] * 0.95)), 'inOut')],
        [FX.focus_ring('O3', 0.0, r3(L(rmA, A['shot']) + 0.2)),
         FX.def_mark('X3', r3(tc - e0 - 0.1), r3(L(rmA, A['shot']) + 0.3)),
         FX.space('O3', ['X3', 'X4'], r3(tc - e0 + 0.02), r3(L(rmA, A['shot']) + 0.1), maxR=1.5),
         FX.trail(r3(L(rmA, A['shot'])), r3(e1 - e0)), FX.hoop(tin, r3(e1 - e0))])
    # ================================================ READ B (A master, same framing, same instant): both commit, 4 cuts, pass
    e0, e1 = 12.70, 16.00
    tcB = r3(W('three', 5) + 0.1)          # catch on "...commit to THREE"
    tct = W('cuts', 2)
    rmB = [[0, 5.10], [r3(tcB - e0), B['p13_c']], [r3(tcB - e0 + 0.02), r3(B['p13_c'] + 0.02)], [r3(tcB - e0 + 0.32), r3(B['p13_c'] + 0.02)],
           [r3(tct - e0), B['p34']], [r3(e1 - e0), B['p34_c']]]
    tco, tdv, tp4 = L(rmB, B['BOTH_COMMIT']), L(rmB, B['DIVE']), L(rmB, B['p34'])
    add('rb', 'READ B (tactical master, same framing as the setup): X3 chases AND X4 leaves the screener (both marked, the moment '
        'they commit), 4 cuts to the rim, the lane opens, bounce pass, catch', e0, e1, 'B', rmB, [key(0, cM), key(r3(e1 - e0), cM)],
        [FX.def_mark('X3', r3(tco), r3(tp4 + 0.4)), FX.def_mark('X4', r3(tco + 0.05), r3(tp4 + 0.4)),
         FX.help_arrow('X4', B['BOTH_COMMIT'], r3(B['BOTH_COMMIT'] + 0.8), r3(tco), r3(tp4 + 0.3)),
         FX.focus_ring('O3', 0.0, r3(tp4 + 0.1)),
         FX.roll_lane('O4', B['DIVE'], B['p34_c'], r3(tdv - 0.05), r3(e1 - e0)),
         FX.pass_lane('O3', 'O4', B['p34_c'], B['p34'], ['X3', 'X4', 'X5'], r3(tp4 - 0.4), r3(tp4 + 0.02)),
         FX.trail(r3(tp4), r3(e1 - e0))])
    e0, e1 = 16.00, 17.75
    rmB2 = [[0, B['p34_c']], [r3(e1 - e0), r3(B['p34_c'] + 0.92 * (e1 - e0))]]
    cRB = camB('B', ['O4', 'X5', 'X4'], [B['p34_c'], B['layup'], B['layup_in']], yaw=-25, fov=40)
    add('rb2', 'READ B finish (player height): 4 catches on the move, two legal steps, layup, X5 late from the weak side',
        e0, e1, 'B', rmB2, [key(0, cRB), key(r3(e1 - e0), dict(cRB, dist=r3(cRB['dist'] * 0.95)), 'inOut')],
        [FX.lock('O4', 0.0, r3(L(rmB2, B['layup']))), FX.hoop(L(rmB2, B['layup_in']), r3(e1 - e0))])
    # ================================================ RECAP: one action (the screen), two reads (SHOOT / PASS), the question
    e0, e1 = 17.75, 19.25
    rm = [[0, 4.20], [1.5, 5.10]]
    add('r1', 'RECAP "one action": the screen again (tactical master, slow 0.6)', e0, e1, 'A', rm, [key(0, cM), key(1.5, cM)],
        [FX.screen('O4', 0.0, 1.5), FX.route('O3', A['USE_SCREEN'], A['WING'], 0.0, 1.5)])
    e0, e1 = 19.25, 19.95
    rm = [[0, 6.55], [0.7, 6.97]]
    add('r2', 'RECAP read 1: SHOOT (the release, slow 0.6)', e0, e1, 'A', rm, [key(0, cM), key(0.7, cM)],
        [FX.focus_ring('O3', 0.0, 0.7), FX.space('O3', ['X3', 'X4'], 0.0, 0.7, maxR=1.5)],
        scr=[{'type': 'pin', 'player': 'O3', 'text': 'SHOOT', 'tone': 'gold', 'from': 0.05, 'to': 0.7, 'size': 40, 'z': 2.0, 'dy': -46}])
    e0, e1 = 19.95, 20.65
    rm = [[0, 6.52], [0.7, 6.94]]
    add('r3', 'RECAP read 2: PASS (two on 3, the lane to 4, slow 0.6)', e0, e1, 'B', rm, [key(0, cM), key(0.7, cM)],
        [FX.def_mark('X3', 0.0, 0.7), FX.def_mark('X4', 0.0, 0.7), FX.trail(0.0, 0.7)],
        scr=[{'type': 'pin', 'player': 'O4', 'text': 'PASS', 'tone': 'gold', 'from': 0.05, 'to': 0.7, 'size': 40, 'z': 2.0, 'dy': -46}])
    e0, e1 = 20.65, ED.DUR
    d = r3(e1 - e0)
    rm = [[0, 4.6], [d, r3(4.6 + 0.3 * d)]]
    add('r4', 'QUESTION + CTA: the screen moment, slow 0.3 (how would you guard it?)', e0, e1, 'A', rm,
        [key(0, cM), key(d, dict(cM, dist=r3(cM['dist'] * 0.93)), 'inOut')],
        [FX.screen('O4', 0.0, d), FX.def_mark('X3', 0.0, d), FX.def_mark('X4', 0.0, d)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-osts-plates', 'ONE SCREEN. TWO WAYS TO SCORE. V001 (3D plates)', look=look)}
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
    print(meta['duration'], [(m['id'], m['edit']) for m in meta['map']])
    for s in props['episode']['shots']:
        print(s['id'], s['remap'], s['camera'] if isinstance(s['camera'], dict) else s['camera'][0])
