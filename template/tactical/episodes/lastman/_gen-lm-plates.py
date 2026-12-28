#!/usr/bin/env python3
"""THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001 - 3D plates (owner Master Prompt V001, 20 Dec 2026).
Same characters, arena, palette and engine as ONE SCREEN TWO WAYS V002 / THE X-OUT V2 (Tactical3D, v33 athletes, look2).
Plays lm-right (split two, correct) and lm-wrong (too early), identical up to the pick-up (FORK 2.40 s).
Camera families (owner §9, 3D framing only, no digital zoom): TACTICAL (basket up; WIDE = all ten, TIGHT = the weak side + ball +
rim, used for the hook, the dilemma, the mistake, the reset and the closeout so every comparison has the same framing) and PLAYER
HEIGHT (two brief inserts: the split stance between the two lines, the closeout with the high hand).
Every shot is a remap of the REAL audited play (speeds 0.2-1.2, freezes = whole scene stopped). Graphics (owner §8): cyan ring =
LOW MAN, gold ring = SPLIT TWO, white rings = the two shooters, dashed potential lines (corner line brighter = the dangerous
one), coral = the guess (TOO EARLY), real pass arrow = the one ball in flight, real routes for the recoveries.
  python3 tactical/episodes/lastman/_gen-lm-plates.py --out /tmp/lm/plates.json --meta-out /tmp/lm/plates-meta.json --look2
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pointguard', 'v3'))
from lm_lib import M, PL, ALL, r3, key, fixed, inv, episode, pass_arrow, ring, WHITE, GOLD, RED  # noqa: E402
import pg3_fx as FX  # noqa: E402
import lm_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92, 'fog': [44, 120]}
RIM = (0.0, 1.575, 3.05)
SAFE_A = (0.04, 0.04, 0.17, 0.21)
SAFE_B = (0.07, 0.07, 0.20, 0.24)
CYAN, DIM = '#5FD3E6', '#9AA4B2'
R, Wp = M['R'], M['W']
W = ED.wt
DILEMMA = 2.55            # ball in O2's hands after the jump stop, X4 in help, X3 split (state B)


def camA(pk, ids, pts, yaw=0, fov=38, dmin=7.0, pitch=42, safe=None):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=safe or SAFE_A, dmin=dmin, dmax=60.0, extra=[RIM])


def camB(pk, ids, pts, yaw=-40, fov=38, dmin=4.6, pitch=62, rim=True):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=SAFE_B, dmin=dmin, extra=[RIM] if rim else [])


def remap(anchors):
    return [[r3(a), r3(b)] for a, b in anchors]


def white(p, a, b):
    return FX.def_mark(p, a, b, white=True, size=0.8)


def cyan(p, a, b):
    return dict(ring(p, a, b, color=CYAN, size=0.85), edge=True, lite=False)


def lines(pk, t, a, b, strong=True):
    """the two POTENTIAL passes from the ball (not passes: one ball, still in O2's hands): corner line brighter"""
    return [pass_arrow(pk, 'O2', 'O4', t, t, a, b, color=WHITE if strong else DIM),
            pass_arrow(pk, 'O2', 'O3', t, t, a, b, color=DIM)]


def build(look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        assert abs(cur[0] - e0) < 0.02, ('timeline gap', sid, cur[0], e0)
        spd = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 - 1e-6 <= s <= 1.2 + 1e-6, ('speed', sid, round(s, 3), a, b)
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

    def pinS(p, text, a, b, tone='gold', size=34, dy=-46):
        return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(max(0.0, a)), 'to': r3(b), 'size': size, 'z': 2.0, 'dy': dy}

    L = lambda rm, pt: r3(inv(rm, pt))
    WEAK = ['O2', 'O3', 'O4', 'X2', 'X3', 'X4']
    cW = camA('R', ALL, [0.0, 1.2, 2.4, 4.5, 6.0], fov=40, pitch=44)
    cTr = camA('R', WEAK, [2.2, DILEMMA, 3.0, 3.88, 4.6], fov=38)
    cTw = camA('W', WEAK, [2.4, 3.0, 3.88, 4.4], fov=38)
    cT = dict(cTr, dist=r3(max(cTr['dist'], cTw['dist']) * 1.02))
    cTin = dict(cT, dist=r3(cT['dist'] * 0.93))
    # ================================================ HOOK: the dilemma from frame 0 (state B, whole scene frozen)
    e0, e1 = 0.0, 4.85
    d = r3(e1 - e0)
    add('h1', 'HOOK (tactical tight): state B frozen - the low man (cyan) is on the driver, X3 (gold) alone between two shooters '
        '(white), the two POTENTIAL passes dashed (corner brighter); slow push-in', e0, e1, 'R', remap([(0, DILEMMA), (d, DILEMMA)]),
        [key(0, cT), key(d, cTin, 'inOut')],
        [FX.focus_ring('X3', 0.0, d), white('O4', 0.35, d), white('O3', 0.35, d), cyan('X4', 0.0, d)] + lines('R', DILEMMA, 0.6, d))
    # ================================================ SETUP (wide): state A -> the drive -> the low man helps
    e0, e1 = 4.85, 9.7
    d = r3(e1 - e0)
    t_drv = W('drives') - e0
    rm = remap([(0, 0.0), (t_drv, R['DRIVE']), (d, 2.45)])
    add('s1', 'SETUP (tactical wide): five-out, O2 attacks the baseline with a live dribble, X2 beaten by half a step, the LOW MAN '
        'leaves the corner and meets the drive outside the restricted area (cyan)', e0, e1, 'R', rm,
        [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.97)), 'inOut')],
        [FX.focus_ring('O2', 0.0, r3(L(rm, R['DRIVE']) + 0.8), gold=False),
         cyan('X4', r3(L(rm, R['LOWMAN_HELP']) - 0.1), d),
         FX.help_arrow('X4', R['LOWMAN_HELP'], R['LOWMAN_SET'], r3(L(rm, R['LOWMAN_HELP'])), d, color=CYAN)],
        scr=[pinS('X4', 'LOW MAN', r3(W('low') - e0), d, tone='white')])
    # ================================================ THE NEXT DEFENDER (tight): replay of X3's drop, then state B frozen
    e0, e1 = 9.7, 15.0
    d = r3(e1 - e0)
    rm = remap([(0, 0.95), (3.0, DILEMMA), (d, DILEMMA)])
    t_two = r3(W('two', 2) - e0)
    add('s2', 'THE NEXT DEFENDER (tactical tight, replay of the same moment): X3 drops between the wing and the corner while the low '
        'man helps; frozen on state B: one defender, two shooters, two potential passes', e0, e1, 'R', rm,
        [key(0, cT), key(d, cTin, 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', r3(W('next') - e0 - 0.1), d),
         FX.route('X3', R['SPLIT_START'], R['SPLIT_SET'], 0.0, 3.4, color=GOLD),
         white('O4', t_two - 0.05, d), white('O3', t_two + 0.2, d)] + lines('R', DILEMMA, t_two + 0.1, d),
        scr=[pinS('X3', 'SPLIT TWO', r3(W('next') - e0 + 0.2), d)])
    # ================================================ TOO EARLY (tight, same framing): the guess, the pass, the open wing
    e0, e1 = 15.0, 20.2
    d = r3(e1 - e0)
    t_too = r3(W('too') - e0)
    rm = remap([(0, 2.1), (t_too, Wp['GUESS']), (1.45, Wp['kick']), (2.29, Wp['kick_c']), (2.94, Wp['shot']),
                (r3(2.94 + (Wp['shot_in'] - Wp['shot']) / 0.9), Wp['shot_in'])])
    rm.append([d, r3(Wp['shot_in'] + 0.9 * (d - rm[-1][0]))])
    add('w1', 'MISTAKE (tactical tight, same framing): X3 guesses the corner before the pass (coral), O2 reads it and finds O3 on '
        'the wing: catch with space, three, make', e0, e1, 'W', rm, [key(0, cT), key(d, cT)],
        [cyan('X4', 0.0, d), dict(ring('X3', t_too - 0.05, L(rm, Wp['kick_c']) + 0.4, color=RED, size=0.85), edge=True, lite=False),
         FX.route('X3', Wp['GUESS'], Wp['GUESS'] + 0.6, t_too, L(rm, Wp['kick_c']), color=RED),
         pass_arrow('W', 'O2', 'O3', Wp['kick'], Wp['kick_c'], L(rm, Wp['kick']) - 0.2, L(rm, Wp['kick_c']) + 0.15),
         FX.trail(L(rm, Wp['kick']), L(rm, Wp['kick_c'])),
         FX.space('O3', ['X3', 'X4'], L(rm, Wp['kick_c']), L(rm, Wp['shot']) + 0.2, maxR=1.6),
         FX.trail(L(rm, Wp['shot']), L(rm, Wp['shot_in'])), FX.hoop(L(rm, Wp['shot_in']), d)],
        scr=[pinS('X3', 'TOO EARLY', t_too + 0.1, L(rm, Wp['kick_c']) + 0.3, tone='tagRed'),
             pinS('O3', 'OPEN WING', L(rm, Wp['kick_c']) + 0.1, L(rm, Wp['shot']) + 0.6, tone='red')])
    # ================================================ RESET (match cut to the same frozen state B)
    e0, e1 = 20.2, 22.45
    d = r3(e1 - e0)
    add('r1', 'RESET (tactical tight, match cut to the same frozen state B): stay between them', e0, e1, 'R',
        remap([(0, DILEMMA), (d, DILEMMA)]), [key(0, cTin), key(d, cTin)],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d), white('O4', 0.0, d), white('O3', 0.0, d)] + lines('R', DILEMMA, 0.3, d),
        scr=[pinS('X3', 'SPLIT TWO', 0.15, d)])
    # ================================================ PLAYER HEIGHT: the split stance, the corner line he takes away
    e0, e1 = 22.45, 24.65
    d = r3(e1 - e0)
    rm = remap([(0, 2.42), (d, 2.86)])
    c = camB('R', ['X3', 'O4', 'O3', 'O2'], [2.42, 2.86], yaw=-25, fov=44, pitch=64, rim=False)
    add('r2', 'SPLIT STANCE (player height, slow 0.2): X3 between the two, chest to the ball, the dangerous corner line (white) '
        'passes by his hand; the wing line (dim) stays reachable', e0, e1, 'R', rm,
        [key(0, c), key(d, dict(c, dist=r3(c['dist'] * 0.95)), 'inOut')],
        [FX.focus_ring('X3', 0.0, d), cyan('X4', 0.0, d)] + lines('R', 2.6, 0.0, d))
    # ================================================ THE PASS AND THE CLOSEOUT (tight)
    e0, e1 = 24.65, 28.3
    d = r3(e1 - e0)
    rm = remap([(0, 2.86), (0.3, R['kick']), (1.23, R['kick_c']), (3.2, R['CLOSEOUT_SET']), (d, 4.7)])
    add('r3', 'CLOSEOUT (tactical tight): the pass goes to the wing, X3 leaves on the release (ball in the air), sprint then chop '
        'steps, high hand; the low man already released (cyan)', e0, e1, 'R', rm, [key(0, cTin), key(d, cT, 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d),
         pass_arrow('R', 'O2', 'O3', R['kick'], R['kick_c'], 0.0, L(rm, R['kick_c']) + 0.15),
         FX.trail(L(rm, R['kick']), L(rm, R['kick_c'])),
         FX.help_arrow('X3', R['CLOSEOUT'], R['CLOSEOUT_SET'], L(rm, R['CLOSEOUT']), d, color=GOLD),
         FX.help_arrow('X4', R['LOWMAN_RECOVER'], R['LOWMAN_HOME'], L(rm, R['LOWMAN_RECOVER']), d, color=CYAN)])
    # ================================================ PLAYER HEIGHT: the closeout detail
    e0, e1 = 28.3, 29.75
    d = r3(e1 - e0)
    rm = remap([(0, 3.4), (d, 4.6)])
    c = camB('R', ['O3', 'X3'], [3.6, 4.2, 4.6], yaw=-28, fov=42, pitch=60, rim=False)
    add('r3b', 'CLOSEOUT DETAIL (player height): short choppy steps, balanced base, high hand, space to avoid the foul', e0, e1, 'R', rm,
        [key(0, c), key(d, dict(c, dist=r3(c['dist'] * 0.95)), 'inOut')], [FX.focus_ring('X3', 0.0, d)])
    # ================================================ AT THE SAME TIME (wide): both recoveries, both shooters covered
    e0, e1 = 29.75, 35.0
    d = r3(e1 - e0)
    rm = remap([(0, R['kick']), (3.0, R['LOWMAN_HOME']), (d, 6.3)])
    t_cov = r3(W('both') - e0)
    add('r4', 'AT THE SAME TIME (tactical wide): the low man recovers to the corner while X3 closes out on the wing (real routes); '
        'both shooters covered, nobody on the same man', e0, e1, 'R', rm, [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.95)), 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d),
         FX.help_arrow('X4', R['LOWMAN_RECOVER'], R['LOWMAN_HOME'], L(rm, R['LOWMAN_RECOVER']) - 0.05, d, color=CYAN),
         FX.help_arrow('X3', R['CLOSEOUT'], R['CLOSEOUT_SET'], L(rm, R['CLOSEOUT']) - 0.05, d, color=GOLD),
         white('O4', t_cov - 0.1, d), white('O3', t_cov - 0.1, d)],
        scr=[pinS('O3', 'WING', t_cov, d, tone='white', size=30), pinS('O4', 'CORNER', t_cov + 0.15, d, tone='white', size=30)])
    # ================================================ REAL SPEED: the whole chain once, minimal graphics
    e0, e1 = 35.0, 41.0
    d = r3(e1 - e0)
    add('rp', 'REAL SPEED (tactical wide): drive, help, split, pass, closeout + recovery at game speed (rings only)', e0, e1, 'R',
        remap([(0, 0.35), (d, 6.35)]), [key(0, cW), key(d, cW)],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d)])
    e0, e1 = 41.0, ED.DUR
    d = r3(e1 - e0)
    add('end', 'END (tactical wide, final state held): recap + CTA', e0, e1, 'R', remap([(0, 6.35), (d, 6.35)]),
        [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.96)), 'inOut')], [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-lm-plates', 'THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001 (3D plates)', look=look)}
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
        print(f"{m['id']:4s} {m['edit'][0]:6.2f}-{m['edit'][1]:6.2f} speeds {m['speeds']}")
