#!/usr/bin/env python3
"""E2A ORIGINALS EP04 V3 - THE TRIANGLE OFFENSE, the 3D PLATES of the V3 edit (owner V3 brief 15 Dec 2026, parts 39-60).

V1 / V2 generators stay untouched. V3 = the basketball rebuilt first (plays tri3-*, plays_triangle_v3.py), then the plates:
  * the possession is ORGANISED on screen (ball comes up, corner / wing / post / weak side fill) -> no static formation
  * cameras (ONE SCREEN ONE FOCUS, never two views): A premium hook on the post (not an extreme close-up), B tactical
    master, C post entry, D ONE common decision camera with the same court orientation for the three answers, E finish
    (reached by a camera move only AFTER the advantage is explained; no cut while the attacker beats his man)
  * event-based graphics: everything is triggered by the Ball Event Map / decision events of the play (PASS_RELEASE,
    PASS_CATCH, the defensive commitment, the plant), the executed pass is drawn only while the ball travels
  * time: 1x or gentle documentary slow motion (0.7-0.9x); never sped up
  python3 tactical/episodes/triangle/_gen-triangle-plates-v3.py --out PROPS.json --meta-out META.json [--clean]
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'tri3-{n}.json'))) for k, n in (('S', 'stay'), ('H', 'help'), ('B', 'back'))}
M = {k: v['marks'] for k, v in PL.items()}
E = {k: v['decision']['events'] for k, v in PL.items()}
FORK = PL['S']['branch']['fork']
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts  # noqa: E402

GOLD, WHITE, RED, SILVER = '#C9A24D', '#FFFFFF', '#E5483A', '#BFC0C2'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
TRI = ['O1', 'O2', 'O5']
CORE = ['O5', 'X5', 'O2', 'X2', 'O1', 'X1']
SAFE = (0.05, 0.05, 0.17, 0.22)     # titles above, subtitles below


def pos(pk, pid, t):
    w = PL[pk]['tracks'][pid]
    t = min(PL[pk]['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def span(a, b, n=6):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def cam(sets, yaw, pitch, fov=40, safe=SAFE, dmin=4.0):
    P = []
    for pk, ids, ts in sets:
        for t in ts:
            for i in ids:
                P += body_pts(pos(pk, i, t))
    return {'type': 'orbit', **fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


ANCH = [[r3(c) for c in pos('S', p, FORK)] for p in TRI]


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    return None


# ------------------------------------------------------------------------------------------------ graphics vocabulary (V2, re-timed)
def tri(fr, to, color=WHITE, draw=0.9, fill=0.08, tol=1.4):
    return {'type': 'triGeom', 'ids': TRI, 'anchors': ANCH, 'tol': tol, 'draw': draw, 'fill': fill, 'color': color, 'from': r3(fr), 'to': r3(to)}


def ring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def spot(p, fr, to, color=WHITE, r=1.0, k=0.8):
    return {'type': 'spot', 'player': p, 'color': color, 'r': r, 'strength': k, 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=WHITE, width=0.12, decay=1.4):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': False, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def ghost(p, t, fr, to, color=RED):
    return {'type': 'ghost', 'player': p, 't': r3(t), 'color': color, 'link': True, 'from': r3(fr), 'to': r3(to)}


def space(at, r, fr, to):
    return {'type': 'openSpace', 'at': [r3(at[0]), r3(at[1])], 'r': r, 'color': GOLD, 'from': r3(fr), 'to': r3(to)}


def window(src, dst, fr, to):
    return {'type': 'passLane', 'src': src, 'dst': dst, 'color': GOLD, 'w': 1.3, 'from': r3(fr), 'to': r3(to)}


def lane_behind(anchor, fr, to, target=None):
    d = {'type': 'openLane', 'anchor': anchor, 'width': 1.6, 'tip': 0.7, 'gap': 0.5, 'color': GOLD, 'draw': 0.6, 'chevrons': True, 'from': r3(fr), 'to': r3(to)}
    if target:
        d['target'] = target
    return d


def tether(a, b, fr, to):
    return {'type': 'tether', 'a': a, 'b': b, 'rest': 1.6, 'snap': 9.0, 'from': r3(fr), 'to': r3(to)}


def bflight(src, dst, t_rel, t_catch, rm, color=GOLD):
    """PASS_RELEASE -> PASS_CATCH: the executed pass, drawn only while the ball travels (+0.2 s, then gone)"""
    a, b = inv(rm, t_rel), inv(rm, t_catch)
    return {'type': 'ballPath', 'src': src, 'dst': dst, 'color': color, 'draw': max(0.15, r3(b - a)), 'from': r3(a - 0.02), 'to': r3(b + 0.2)}


pin = lambda p, text, fr, to, dy=-64, size=34, tone='mark': {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def episode(shots, dur, eid, title):
    return {'id': eid, 'title': title, 'fps': 30, 'voice': 'triangle/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'cinema',
            'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': dur}],
            'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.06, 'shots': shots, 'plays': PL}


def build(clean=False):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, d, pk, rm, keys, ov3, lo=0.0, hi=1.0, scr=(), edit=None):
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi + 1e-6, ('speed', sid, round(s, 3))     # never faster than 1x
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': keys,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'plate': r3(cur[0]), 'dur': r3(d), 'name': name, 'play': pk, 'remap': rm, **({'edit': edit} if edit else {})})
        cur[0] += d

    still = lambda c, d: [key(0, c), key(d, c)]
    camA = cam([('S', ['O5', 'X5', 'O2'], span(FORK - 2.9, FORK + 0.7))], 58, 58, dmin=3.4, safe=(0.1, 0.1, 0.2, 0.25))
    camB = cam([('S', ALL, span(0.0, 7.6, 8))], 90, 44)
    camB2 = cam([('S', ALL, [5.4, 7.8])], 90, 46)
    camTri = cam([('S', ['O1', 'O2', 'O5', 'X1', 'X2', 'X5'], span(3.6, 6.5, 4))], 90, 50)
    camWeak = cam([('S', ALL, span(5.4, 7.4, 3))], 76, 50)
    camC = cam([('S', ['O2', 'O5', 'X5', 'X2'], span(7.6, FORK + 0.3, 4))], 74, 56, dmin=3.6)
    camD = cam([(k, CORE, span(FORK, M[k]['end'] - 0.8)) for k in ('S', 'H', 'B')], 84, 62, safe=(0.05, 0.05, 0.17, 0.2))
    camE = {'S': cam([('S', ['O5', 'X5'], span(M['S']['pivot'], M['S']['shot_in']))], 60, 40, dmin=3.6, safe=(0.12, 0.12, 0.22, 0.24)),
            'H': cam([('H', ['O2', 'X2'], span(M['H']['kick_c'], M['H']['shot_in']))], 120, 30, dmin=3.6, safe=(0.12, 0.12, 0.22, 0.24)),
            'B': cam([('B', ['O2', 'X2', 'X5'], span(M['B']['backdoor_c'], M['B']['layup_in']))], 70, 38, dmin=3.6, safe=(0.12, 0.12, 0.22, 0.24))}

    # ================================================================ HOOK (0-3.6): Jordan establishes the post, the wing looks in, the entry, the catch (1x)
    d = 3.6
    rm = [[0, FORK - 2.85], [d, FORK + 0.75]]
    add('oV1', 'HOOK: post seal watching the ball, X5 high side, bounce entry, catch on arrival, chin (camera A, 1x)', d, 'S', rm,
        [key(0, camA), key(d, camC, 'inOut')], [], lo=0.99)
    # 6.9-8.4 back to the court: the possession being organised (tactical master, 1x)
    d = 1.5
    rm = [[0, 0.4], [d, 1.9]]
    add('oC3', 'HOOK: back to the court, the half court is being organised (master, 1x)', d, 'S', rm, still(camB, d), [], lo=0.99)

    # ================================================================ FORMATION 14.6-24.0: the possession organises itself (0.85x)
    e0, d = 14.6, 9.4
    L = lambda e: r3(e - e0)
    rm = [[0, 0.0], [d, 7.99]]
    tp = lambda e: rm[0][1] + (rm[1][1] - rm[0][1]) * (e - e0) / d     # play time at edit time e
    add('f1', 'FORMATION: ball up to the wing, corner, post works down watching the ball, weak side; triangle, weak side', d, 'S', rm,
        [key(0, camB), key(L(17.0), camB), key(L(19.6), camTri, 'inOut'), key(L(21.0), camTri), key(L(22.4), camWeak, 'inOut'), key(d, camWeak)],
        [spot('O1', L(17.1), L(18.2), WHITE, 0.95, 0.7), spot('O2', L(18.15), L(19.2), WHITE, 0.95, 0.7), spot('O5', L(19.1), L(20.6), GOLD, 1.0, 0.8),
         ring('O1', L(17.15), L(23.9), WHITE, 0.95), ring('O2', L(18.2), L(23.9), WHITE, 0.95), ring('O5', L(19.15), d, GOLD, 1.05),
         route('O5', tp(19.1), tp(20.8), L(19.2), L(21.3), GOLD, 0.1, 1.6),
         tri(L(20.7), d, WHITE, 0.8, 0.1),
         {'type': 'groupBand', 'ids': ['O3', 'O4'], 'color': SILVER, 'w': 0.12, 'opacity': 0.55, 'from': L(21.5), 'to': r3(d)},
         spot('O3', L(21.5), L(23.4), SILVER, 0.9, 0.55), spot('O4', L(21.7), L(23.4), SILVER, 0.9, 0.55)],
        lo=0.84,
        scr=[pin('O1', 'CORNER', L(17.15), L(20.6)), pin('O2', 'WING', L(18.2), L(20.6)), pin('O5', 'LOW POST · 23', L(19.15), L(21.2)),
             pin('O3', 'WEAK SIDE', L(21.6), L(23.6))], edit=[e0, e0 + d])

    # ================================================================ DILEMMA 24.0-28.0: entry in slow motion, catch, the defence must decide
    e0, d = 24.0, 4.0
    rm = [[0, 7.99], [1.6, FORK + 0.05], [d, FORK + 0.4]]
    camDec = cam([('S', ['O5', 'X5', 'X2', 'O2', 'O1', 'X1'], [FORK])], 80, 56)
    add('p1', 'DILEMMA: PASS_RELEASE -> ball path while in flight -> PASS_CATCH (trail gone), X5 slides behind; the defenders who must decide', d, 'S', rm,
        [key(0, camC), key(1.7, camC), key(d, camDec, 'inOut')],
        [bflight('O2', 'O5', M['S']['post'], FORK, rm), ring('O5', 1.62, d, GOLD, 1.1),
         ring('X5', 2.2, d, RED, 0.95), ring('X2', 2.6, d, RED, 0.95), ring('X1', 3.0, d, RED, 0.9)], lo=0.0,
        scr=[pin('O5', 'JORDAN', 1.7, 2.9)], edit=[e0, e0 + d])

    # ================================================================ THE THREE ANSWERS: camera D (same court orientation), then E for the finish
    # s1 28.0-33.6 STAY HOME
    e0, d = 28.0, 5.6
    rm = [[0, FORK], [d, 13.18]]
    tS = lambda t: inv(rm, t)
    o5 = pos('S', 'O5', M['S']['pivot'])
    add('s1', '01 STAY HOME: everyone stays with his man (tethers), the space around the post, fake, legal pivot, jumper over X5', d, 'S', rm,
        [key(0, camD), key(tS(M['S']['shot']) + 0.05, camD), key(tS(M['S']['shot_in']) + 0.1, camE['S'], 'inOut'), key(d, camE['S'])],
        [tether('X1', 'O1', 0.2, tS(M['S']['fake'])), tether('X2', 'O2', 0.2, tS(M['S']['fake'])), tether('X3', 'O3', 0.3, tS(M['S']['fake'])),
         tether('X4', 'O4', 0.3, tS(M['S']['fake'])),
         space([o5[0] + (0.9 if o5[0] < 0 else -0.9), o5[1] + 0.6], 1.3, tS(M['S']['fake']) - 0.3, tS(M['S']['pivot']) + 0.4),
         ring('X5', 0.0, tS(M['S']['shot']), RED, 0.95), ring('O5', 0.0, tS(M['S']['shot']), GOLD, 1.1)], lo=0.8,
        scr=[pin('O5', '1 ON 1', tS(M['S']['fake']) - 0.2, tS(M['S']['shot']) - 0.1)], edit=[e0, e0 + d])

    # s2 33.6-39.3 SEND HELP: X2 leaves O2 -> O2's space -> the window -> the pass (in flight only) -> catch -> shot
    e0, d = 33.6, 5.7
    rm = [[0, FORK], [d, 13.4]]
    tH = lambda t: inv(rm, t)
    t_dig, kick, kick_c = E['H']['defence_t'], M['H']['kick'], M['H']['kick_c']
    o2 = pos('H', 'O2', kick_c)
    add('s2', '02 SEND HELP: X2 leaves O2 (ghost + red link), O2 slides into the space, window, pass, catch-and-shoot', d, 'H', rm,
        [key(0, camD), key(tH(kick_c) + 0.2, camD), key(tH(M['H']['shot_in']), camE['H'], 'inOut'), key(d, camE['H'])],
        [ring('X2', 0.0, tH(kick)), ghost('X2', t_dig, tH(t_dig + 0.3), tH(kick) + 0.4, RED),
         route('X2', t_dig, t_dig + 1.0, tH(t_dig), tH(kick), RED, 0.12),
         route('O2', t_dig + 0.35, kick, tH(t_dig + 0.5), tH(kick) + 0.3, WHITE, 0.11),
         space(o2, 1.2, tH(t_dig + 1.0), tH(kick) + 0.1), window('O5', 'O2', tH(kick) - 0.55, tH(kick)),
         bflight('O5', 'O2', kick, kick_c, rm), ring('O5', 0.0, tH(kick) + 0.2, GOLD, 1.05)], lo=0.8,
        scr=[pin('X2', 'HELPS', tH(t_dig) + 0.2, tH(t_dig + 1.0)), pin('O2', 'OPEN', tH(t_dig + 1.1), tH(kick))], edit=[e0, e0 + d])

    # s3 39.3-45.0 BACKDOOR: X2 denies high -> the corridor behind him -> plant + cut -> lead bounce pass -> layup
    e0, d = 39.3, 5.7
    rm = [[0, FORK], [d, 13.2]]
    tB = lambda t: inv(rm, t)
    plant, bd, bd_c = M['B']['plant'], M['B']['backdoor'], M['B']['backdoor_c']
    add('s3', '03 BACKDOOR: X2 denies the return pass (red), the corridor behind him (gold), plant + cut, lead bounce pass, layup', d, 'B', rm,
        [key(0, camD), key(tB(bd_c) + 0.2, camD), key(tB(M['B']['layup_in']), camE['B'], 'inOut'), key(d, camE['B'])],
        [ring('X2', 0.0, tB(bd)), route('X2', E['B']['defence_t'], plant, tB(E['B']['defence_t']), tB(plant) + 0.5, RED, 0.12),
         lane_behind('X2', tB(plant) - 0.35, tB(bd) + 0.1),
         route('O2', plant, bd_c, tB(plant), tB(bd_c) + 0.5, WHITE, 0.12),
         window('O5', 'O2', tB(bd) - 0.45, tB(bd)),
         bflight('O5', 'O2', bd, bd_c, rm), ring('O5', 0.0, tB(bd) + 0.2, GOLD, 1.05)], lo=0.8,
        scr=[pin('X2', 'DENIES', tB(E['B']['defence_t']) + 0.3, tB(plant)), pin('O2', 'BACKDOOR', tB(plant) + 0.1, tB(bd))], edit=[e0, e0 + d])

    # r1 45.0-47.8 SAME FORMATION (the fork frame, gold triangle) -> DIFFERENT ANSWERS (consecutive full-screen beats, one view each)
    add('r1a', 'SAME FORMATION: the fork frame, the triangle in gold', 1.0, 'S', [[0, FORK], [1.0, FORK + 0.05]], still(camD, 1.0),
        [tri(0.0, 1.0, GOLD, 0.5, 0.14)], edit=[45.0, 46.0])
    for sid, pk, t0 in (('r1b', 'S', M['S']['shot'] - 0.3), ('r1c', 'H', M['H']['shot'] - 0.3), ('r1d', 'B', M['B']['layup'] - 0.5)):
        add(sid, f'DIFFERENT ANSWERS beat ({pk})', 0.6, pk, [[0, t0], [0.6, t0 + 0.6]], still(camE[pk], 0.6), [], lo=0.99)
    dur = r3(cur[0])
    meta = {'duration': dur, 'map': MAP, 'fork': FORK, 'anchors': ANCH}
    return {'episode': episode(shots, dur, 'e2a-originals-ep04-triangle-v3-plates', 'E2A ORIGINALS EP04 THE TRIANGLE OFFENSE V3 (3D plates)')}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    a = ap.parse_args()
    props, meta = build(a.clean)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['plate'], m['dur']) for m in meta['map']])
