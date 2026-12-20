#!/usr/bin/env python3
"""THE LAST MAN V002 - 3D plates (owner Master Revision Prompt V002, 20 Dec 2026). Same engine, characters, arena and palette
as V001 (Tactical3D, v33 athletes, look2); plays lm2-wrong / lm2-right (V001 plays with the X1 nail sag as one smooth run:
foot skate 13 -> 8 events, max 5.5 cm/frame).
V002 changes (owner §1, §6): native 3D re-framing (steeper orbit pitch so the half court fills the phone, less stand and
empty floor; no digital zoom), hook from frame 0 on the critical state with a slow controlled orbit, the two potential passes
as high-contrast dashed lines (navy under-stroke + white), the untaken line disappears when the ball leaves, SHORT routes that
draw ahead of the defender and are eaten as he runs them (arrow3d consume), the first wrong step in coral with a micro freeze,
LOW MAN label offset away from the rim, reset = match cut to the same frozen state, player-height split stance closer to X3
with ball + both shooters kept, simultaneous recoveries, real-speed replay with one recap word per event, final frame = both
shooters contested.
  python3 tactical/episodes/lastman/v2/_gen-lm2-plates.py --out /tmp/lm2/plates.json --meta-out /tmp/lm2/plates-meta.json --look2
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pointguard', 'v3'))
from lm2_lib import M, PL, ALL, r3, key, fixed, inv, episode, pass_arrow, ring, WHITE, GOLD, RED  # noqa: E402
import pg3_fx as FX  # noqa: E402
import lm2_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.97, 'fog': [44, 120]}
RIM = (0.0, 1.575, 3.05)
SAFE_A = (0.03, 0.03, 0.12, 0.26)
SAFE_B = (0.07, 0.07, 0.18, 0.22)
SAFE_W = (0.03, 0.03, 0.17, 0.16)
CYAN, NAVY, CORAL = '#5FD3E6', '#0B1C3D', '#FF6B57'
R, Wp = M['R'], M['W']
W = ED.wt
DILEMMA = 2.55
PITCH_W, PITCH_T = 36, 38
YAW_T = -12


def camA(pk, ids, pts, yaw=0, fov=38, dmin=7.0, pitch=PITCH_T, safe=None):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=safe or SAFE_A, dmin=dmin, dmax=60.0, extra=[RIM])


def camB(pk, ids, pts, yaw=-40, fov=38, dmin=4.2, pitch=62, rim=True):
    return fixed(pk, ids, pts, yaw=yaw, pitch=pitch, fov=fov, safe=SAFE_B, dmin=dmin, extra=[RIM] if rim else [])


def remap(anchors):
    return [[r3(a), r3(b)] for a, b in anchors]


def white(p, a, b):
    return FX.def_mark(p, a, b, white=True, size=0.85)


def cyan(p, a, b):
    return dict(ring(p, a, b, color=CYAN, size=0.85), edge=True, lite=False)


def dline(pk, dst, t, a, b, dim=False):
    """one POTENTIAL pass from the ball (one ball, still in O2's hands): navy under-stroke + white dashes = readable on light wood"""
    u = dict(pass_arrow(pk, 'O2', dst, t, t, a, b, color=NAVY), width=0.15)
    v = dict(pass_arrow(pk, 'O2', dst, t, t, a, b, color='#C9CED4' if dim else WHITE), width=0.09)
    return [u, v]


def run(p, t0, t1, fr, to, color, w=0.2):
    """SHORT route: born under the defender, drawn ahead of him and eaten as he runs it (never left across the floor)"""
    return {'type': 'arrow3d', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'width': w, 'draw': 0.3, 'consume': True,
            'from': r3(max(0.0, fr)), 'to': r3(to)}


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

    def pinS(p, text, a, b, tone='gold', size=34, dy=-46, z=2.0):
        return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(max(0.0, a)), 'to': r3(b), 'size': size, 'z': z,
                'dy': dy}

    L = lambda rm, pt: r3(inv(rm, pt))
    WEAK = ['O2', 'O3', 'O4', 'X2', 'X3', 'X4']
    cW = camA('R', ALL, [0.0, 1.2, 2.4, 4.5, 6.0], fov=40, pitch=PITCH_W, safe=SAFE_W)
    TIGHT = ['O3', 'O4', 'X3', 'X4']          # weak side; the ball holder O2 is added at the dilemma only (no X2 / strong side)
    cTr = fixed('R', TIGHT, [2.2, DILEMMA, 3.0, 3.88, 4.6], yaw=YAW_T, pitch=PITCH_T, fov=38, safe=SAFE_A, dmin=7.0, dmax=60.0,
                extra=[RIM] + [tuple(q) for q in __import__('lm2_lib').pts_at('R', ['O2'], DILEMMA)])
    cTw = fixed('W', TIGHT, [2.4, 3.0, 3.88, 4.4], yaw=YAW_T, pitch=PITCH_T, fov=38, safe=SAFE_A, dmin=7.0, dmax=60.0,
                extra=[RIM] + [tuple(q) for q in __import__('lm2_lib').pts_at('W', ['O2'], DILEMMA)])
    cT = dict(cTr, dist=r3(max(cTr['dist'], cTw['dist']) * 1.06))
    cTin = dict(cT, dist=r3(cT['dist'] * 0.96))
    # ================================================ HOOK: the critical state from frame 0, slow controlled orbit
    e0, e1 = 0.0, 8.25
    d = r3(e1 - e0)
    t_one, t_two, t_move = W('one') - e0, W('two') - e0, W("what's") - e0
    add('h1', 'HOOK (tactical tight, state B frozen): the low man (cyan) on the driver, X3 (gold) alone between the corner and the '
        'wing (white rings, one after the other), the two potential passes dashed from the ball; slow orbit + push-in', e0, e1, 'R',
        remap([(0, DILEMMA), (d, DILEMMA)]),
        [key(0, dict(cT, dist=r3(cT['dist'] * 1.04))), key(d, cTin, 'inOut')],
        [FX.focus_ring('X3', 0.0, d), cyan('X4', 0.0, d), white('O4', 2.6, d), white('O3', 3.3, d)]
        + dline('R', 'O4', DILEMMA, 2.75, d) + dline('R', 'O3', DILEMMA, 3.45, d))
    # ================================================ SETUP (wide): the drive, the low man helps (short cyan route)
    e0, e1 = 8.25, 13.1
    d = r3(e1 - e0)
    t_drv, t_rim = W('drives') - e0, W('rim', end=True) - e0
    rm = remap([(0, 0.0), (t_drv, R['DRIVE']), (t_rim, R['LOWMAN_SET']), (d, 2.4)])
    add('s1', 'SETUP (tactical wide): five-out, O2 attacks the baseline with a live dribble, X2 beaten by half a step, the LOW MAN '
        'leaves the corner and meets the drive outside the restricted area (short cyan route, pulse on arrival)', e0, e1, 'R', rm,
        [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.96)), 'inOut')],
        [FX.focus_ring('O2', 0.0, r3(L(rm, R['DRIVE']) + 0.8), gold=False),
         cyan('X4', r3(L(rm, R['LOWMAN_HELP']) - 0.1), d),
         run('X4', R['LOWMAN_HELP'], R['LOWMAN_SET'], r3(L(rm, R['LOWMAN_HELP']) - 0.05), d, CYAN),
         dict(FX.glow('X4', r3(L(rm, R['LOWMAN_SET']) - 0.1), r3(L(rm, R['LOWMAN_SET']) + 0.9), r=0.9, strength=0.45, color=CYAN))],
        scr=[pinS('X4', 'LOW MAN', r3(W('low') - e0), d, tone='white', dy=78, z=0.0)])
    # ================================================ THE NEXT DEFENDER (tight): replay of X3's drop, short freeze on the dilemma
    e0, e1 = 13.1, 18.0
    d = r3(e1 - e0)
    rm = remap([(0, 0.95), (3.0, DILEMMA), (d, DILEMMA)])
    t_two2 = r3(W('two', 2) - e0)
    add('s2', 'THE NEXT DEFENDER (tactical tight, replay of the same moment): X3 drops between the wing and the corner (short gold '
        'route) while the low man helps; brief freeze on the dilemma: one defender, two shooters, two potential passes', e0, e1, 'R', rm,
        [key(0, cT), key(d, cTin, 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', r3(W('next') - e0 - 0.1), d),
         run('X3', R['SPLIT_START'], R['SPLIT_SET'], 0.0, 3.2, GOLD),
         white('O4', t_two2 - 0.05, d), white('O3', t_two2 + 0.2, d)]
        + dline('R', 'O4', DILEMMA, t_two2 + 0.1, d) + dline('R', 'O3', DILEMMA, t_two2 + 0.35, d),
        scr=[pinS('X3', 'SPLIT TWO', r3(W('next') - e0 + 0.2), d)])
    # ================================================ TOO EARLY (tight, same framing): first step coral + micro freeze, the pass, the shot
    e0, e1 = 18.0, 23.05
    d = r3(e1 - e0)
    t_g = r3(W('guess') - e0)
    STEP = Wp['GUESS'] + 0.28
    t_wing = r3(W('wing') - e0)
    rm = remap([(0, 2.25), (t_g, Wp['GUESS']), (t_g + 0.55, STEP), (t_g + 0.95, STEP), (t_wing - 0.2, Wp['kick']),
                (t_wing + 0.65, Wp['kick_c']), (t_wing + 1.15, Wp['shot']), (t_wing + 1.15 + (Wp['shot_in'] - Wp['shot']) / 0.95, Wp['shot_in'])])
    rm.append([d, r3(min(PL['W']['duration'], Wp['shot_in'] + 0.9 * (d - rm[-1][0])))])
    add('w1', 'MISTAKE (tactical tight, same framing): X3 commits to the corner before the pass - the FIRST STEP in coral with a '
        'micro freeze - O2 reads it and finds O3 on the wing: catch with space, three, make', e0, e1, 'W', rm, [key(0, cT), key(d, cT)],
        [cyan('X4', 0.0, d)] + dline('W', 'O4', Wp['GUESS'], 0.0, L(rm, Wp['kick']) - 0.1, dim=True)
        + dline('W', 'O3', Wp['GUESS'], 0.0, L(rm, Wp['kick']) - 0.1)
        + [dict(ring('X3', t_g - 0.05, L(rm, Wp['kick_c']) + 0.4, color=CORAL, size=0.85), edge=True, lite=False),
           run('X3', Wp['GUESS'], Wp['GUESS'] + 0.7, t_g, L(rm, Wp['kick_c']), CORAL, w=0.18),
           pass_arrow('W', 'O2', 'O3', Wp['kick'], Wp['kick_c'], L(rm, Wp['kick']) - 0.1, L(rm, Wp['kick_c']) + 0.15),
           FX.trail(L(rm, Wp['kick']), L(rm, Wp['kick_c'])),
           FX.space('O3', ['X3', 'X4'], L(rm, Wp['kick_c']), L(rm, Wp['shot']) + 0.25, maxR=1.6),
           FX.trail(L(rm, Wp['shot']), L(rm, Wp['shot_in'])), FX.hoop(L(rm, Wp['shot_in']), d)],
        scr=[pinS('X3', 'TOO EARLY', t_g + 0.15, L(rm, Wp['kick_c']) + 0.3, tone='tagRed'),
             pinS('O3', 'OPEN WING', L(rm, Wp['kick_c']) + 0.05, L(rm, Wp['shot']) + 0.7, tone='red')])
    # ================================================ RESET: match cut to the same frozen state B
    e0, e1 = 23.05, 24.25
    d = r3(e1 - e0)
    add('r1', 'RESET (tactical tight, match cut to the same frozen state B): same situation, read the pass', e0, e1, 'R',
        remap([(0, DILEMMA), (d, DILEMMA)]), [key(0, cTin), key(d, cTin)],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d), white('O4', 0.0, d), white('O3', 0.0, d)]
        + dline('R', 'O4', DILEMMA, 0.0, d) + dline('R', 'O3', DILEMMA, 0.0, d))
    # ================================================ PLAYER HEIGHT: the split stance (hips, eyes, hands), ball + both shooters kept
    e0, e1 = 24.25, 27.45
    d = r3(e1 - e0)
    rm = remap([(0, 2.22), (d, 2.86)])
    c = camB('R', ['X3', 'O4', 'O3'], [2.3, 2.9], yaw=-24, fov=44, pitch=55, dmin=3.4, rim=False)
    add('r2', 'SPLIT STANCE (player height, slow 0.2): X3 between the two, chest to the ball, the direct corner line (dim) passes '
        'by his hand - difficult - the wing line stays reachable', e0, e1, 'R', rm,
        [key(0, c), key(d, dict(c, dist=r3(c['dist'] * 0.93)), 'inOut')],
        [FX.focus_ring('X3', 0.0, d), cyan('X4', 0.0, d)] + dline('R', 'O4', 2.6, 0.0, d, dim=True) + dline('R', 'O3', 2.6, 0.0, d))
    # ================================================ THE PASS AND THE CLOSEOUT (tight): the untaken line goes, short routes
    e0, e1 = 27.45, 31.0
    d = r3(e1 - e0)
    t_ball = r3(W('ball') - e0)
    t_ctrl = r3(W('control', end=True) - e0)
    rm = remap([(0, 2.87), (t_ball, R['kick']), (t_ball + 0.95, R['kick_c']), (t_ctrl - 0.1, R['CLOSEOUT_SET']), (d, 4.85)])
    add('r3', 'CLOSEOUT (tactical tight): the pass goes to the wing (the corner line disappears), X3 leaves on the release, sprint '
        'then chop steps, high hand on "control"; the low man recovers at the same time (short cyan route)', e0, e1, 'R', rm,
        [key(0, cTin), key(d, cT, 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d)] + dline('R', 'O4', 2.87, 0.0, L(rm, R['kick']), dim=True)
        + [pass_arrow('R', 'O2', 'O3', R['kick'], R['kick_c'], L(rm, R['kick']) - 0.1, L(rm, R['kick_c']) + 0.15),
           FX.trail(L(rm, R['kick']), L(rm, R['kick_c'])),
           run('X3', R['CLOSEOUT'], R['CLOSEOUT_SET'], L(rm, R['CLOSEOUT']) - 0.05, d, GOLD),
           run('X4', R['LOWMAN_RECOVER'], R['LOWMAN_HOME'], L(rm, R['LOWMAN_RECOVER']) - 0.05, d, CYAN)])
    # ================================================ AT THE SAME TIME (wide): both recoveries together, both shooters covered
    e0, e1 = 31.0, 36.0
    d = r3(e1 - e0)
    t_cov = r3(W('both') - e0)
    rm = remap([(0, R['kick']), (3.1, R['LOWMAN_HOME']), (d, 6.3)])
    add('r4', 'AT THE SAME TIME (tactical wide): the low man recovers to the corner while X3 closes out on the wing (short routes '
        'that are eaten as they run); both shooters covered', e0, e1, 'R', rm, [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.94)), 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d),
         run('X4', R['LOWMAN_RECOVER'], R['LOWMAN_HOME'], L(rm, R['LOWMAN_RECOVER']) - 0.05, d, CYAN),
         run('X3', R['CLOSEOUT'], R['CLOSEOUT_SET'], L(rm, R['CLOSEOUT']) - 0.05, d, GOLD),
         white('O4', t_cov - 0.1, d), white('O3', t_cov - 0.1, d)],
        scr=[pinS('O3', 'WING', t_cov, d, tone='white', size=30), pinS('O4', 'CORNER', t_cov + 0.15, d, tone='white', size=30)])
    # ================================================ REAL SPEED (0.9): the whole chain once, rings only (recap words in the cinematic layer)
    e0 = 36.0
    e1 = r3(e0 + 6.0 / 0.9)
    d = r3(e1 - e0)
    add('rp', 'REAL SPEED (tactical wide, 0.9): drive, help, split, pass, closeout + recovery at game speed (rings only)', e0, e1, 'R',
        remap([(0, 0.35), (d, 6.35)]), [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.97)))],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d)])
    e0, e1 = e1, ED.DUR
    d = r3(e1 - e0)
    add('end', 'END (tactical tight on the weak side, final state): both shooters contested + CTA', e0, e1, 'R',
        remap([(0, 6.35), (d, 6.35)]), [key(0, dict(cW, dist=r3(cW['dist'] * 0.97))), key(d, dict(cT, dist=r3(cT['dist'] * 1.0)), 'inOut')],
        [cyan('X4', 0.0, d), FX.focus_ring('X3', 0.0, d), white('O4', 0.0, d), white('O3', 0.0, d)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-lm2-plates', 'THE LAST MAN V002 (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--look2', action='store_true')
    ap.add_argument('--stable-keys', action='store_true',
                    help='V003 fix: overlays keyed by their index in the shot (episode.stableOvKeys) = no blinking ring when a new ring starts')
    a = ap.parse_args()
    props, meta = build(LOOK2 if a.look2 else None)
    if a.stable_keys:
        props['episode']['stableOvKeys'] = True
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'])
    for m in meta['map']:
        print(f"{m['id']:4s} {m['edit'][0]:6.2f}-{m['edit'][1]:6.2f} speeds {m['speeds']}")
