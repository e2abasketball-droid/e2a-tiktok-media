#!/usr/bin/env python3
"""E2A ORIGINALS EP04 - THE TRIANGLE OFFENSE V2 (owner brief 15 Dec 2026): the 3D PLATES of the V2 edit.

V1 (_gen-triangle-plates.py) stays untouched. V2 changes (owner brief §20-34):
  * plays tri2-* (same Decision Engine stem + 3 branches, distinct heights / builds per player, `bodies`)
  * env 'cinema' (warmer key, satin parquet) instead of 'game'
  * SINGLE-FOCUS CAMERA DIRECTOR: tactical master (yaw 90, pitch 45), post close (player level, pitch 72), decision cam,
    one advantage camera per scenario (stay: yaw 60, help: sideline yaw 90, backdoor: baseline side yaw 150). One camera
    visible at a time; the camera only moves when it adds information (push to the post, pull back to the weak side).
  * ADVANTAGE REVEAL V2 (four phases per scenario, cause before effect): DEFENSIVE DECISION (red: ghost of the defender's
    spot + link, or the overplay) -> OFFENSIVE REACTION (white route) -> ADVANTAGE CREATED (gold openSpace / openLane,
    held on a short CINEMATIC TACTICAL FREEZE) -> RESULTING OPPORTUNITY (passLane only once the lane exists; the
    graphics leave before the finish). Executed pass = ballPath only while the ball travels (no lingering trail).
  * triangle reveal in order: corner -> wing -> post (spot), then the geometry (triGeom), then the weak side (groupBand)
  * openings A / B / C plates (A: post close -> crane reveal; B: 3D action after the photo; C: short action + flash)
Every scenario starts on the SAME fork frame (post catch) of the shared stem.

  python3 tactical/episodes/triangle/_gen-triangle-plates-v2.py --out /tmp/tri2/plates.json --meta-out /tmp/tri2/plates-meta.json [--clean]
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))   # template/
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'tri2-{n}.json'))) for k, n in (('S', 'stay'), ('H', 'help'), ('B', 'back'))}
M = {k: v['marks'] for k, v in PL.items()}
FORK = PL['S']['branch']['fork']
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts  # noqa: E402

GOLD, WHITE, RED, SILVER = '#C9A24D', '#FFFFFF', '#E5483A', '#BFC0C2'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
TRI = ['O1', 'O2', 'O5']            # corner, wing, low post (Jordan)
DEFS = ['X1', 'X2', 'X3', 'X4', 'X5']
SAFE = (0.04, 0.04, 0.17, 0.23)     # titles above (<= 330 px), subtitles below (>= 1480 px)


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


ANCH = [[r3(c) for c in pos('S', p, FORK)] for p in TRI]


def cam(pk, ids, pts, yaw, pitch, fov=40, safe=SAFE, dmin=4.0, extra=()):
    P = []
    for pt in pts:
        for i in ids:
            P += body_pts(pos(pk, i, pt))
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    return None


# ------------------------------------------------------------------------------------------------ graphics vocabulary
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
    """E2A DEFENSIVE COMMITMENT: where the defender WAS (ring + low column) linked to where he is now"""
    return {'type': 'ghost', 'player': p, 't': r3(t), 'color': color, 'link': True, 'from': r3(fr), 'to': r3(to)}


def space(at, r, fr, to, rx=None, angle=0.0):
    """E2A SPACE UNLOCK: hatched gold floor area = the room the decision created"""
    d = {'type': 'openSpace', 'at': [r3(at[0]), r3(at[1])], 'r': r, 'color': GOLD, 'from': r3(fr), 'to': r3(to)}
    if rx:
        d['rx'], d['angle'] = rx, angle
    return d


def window(src, dst, fr, to):
    """E2A PASSING WINDOW: the lane, shown only once it is really open"""
    return {'type': 'passLane', 'src': src, 'dst': dst, 'color': GOLD, 'w': 1.3, 'from': r3(fr), 'to': r3(to)}


def lane_behind(anchor, fr, to, target=None):
    """E2A BACKDOOR REVEAL: the corridor that opens behind the overplaying defender"""
    d = {'type': 'openLane', 'anchor': anchor, 'width': 1.6, 'tip': 0.7, 'gap': 0.5, 'color': GOLD, 'draw': 0.6, 'chevrons': True, 'from': r3(fr), 'to': r3(to)}
    if target:
        d['target'] = target
    return d


def tether(a, b, fr, to):
    return {'type': 'tether', 'a': a, 'b': b, 'rest': 1.6, 'snap': 9.0, 'from': r3(fr), 'to': r3(to)}


def bflight(src, dst, t_rel, t_catch, rm, color=GOLD):
    """E2A 3D BALL TRAJECTORY: the executed pass, visible only while the ball travels (+0.25 s)"""
    a, b = inv(rm, t_rel), inv(rm, t_catch)
    return {'type': 'ballPath', 'src': src, 'dst': dst, 'color': color, 'draw': max(0.15, r3(b - a)), 'from': r3(a - 0.02), 'to': r3(b + 0.25)}


pin = lambda p, text, fr, to, dy=-64, size=34, tone='mark': {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


# ------------------------------------------------------------------------------------------------ build
def episode(shots, dur, eid, title):
    return {'id': eid, 'title': title, 'fps': 30, 'voice': 'triangle/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'cinema',
            'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': dur}],
            'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.06, 'shots': shots, 'plays': PL}


def build(clean=False):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, d, pk, rm, keys, ov3, lo=0.0, hi=1.31, scr=(), edit=None):
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': keys,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'plate': r3(cur[0]), 'dur': r3(d), 'name': name, 'play': pk, 'remap': rm, **({'edit': edit} if edit else {})})
        cur[0] += d

    still = lambda c, d: [key(0, c), key(d, c)]
    camMaster = cam('S', ALL, [FORK], 90, 45)
    camPost = cam('S', ['O5', 'X5', 'O2'], [FORK], 60, 72, dmin=3.0)
    camPostWide = cam('S', ['O5', 'X5', 'O2', 'X2', 'O1', 'X1'], [4.5, FORK], 70, 64)

    # ================================================================ OPENING PLATES
    # oA1 (opening A 0-3.6 / C 0-2.3): close on Jordan sealing X5, the wing looks in, the bounce entry, the catch (chin)
    d = 3.6
    rm = [[0, 3.35], [d, 5.62]]
    c0 = cam('S', ['O5', 'X5'], [3.4], 60, 74, dmin=2.6, safe=(0.12, 0.12, 0.2, 0.26))
    add('oA1', 'OPENING A: player-level close on the post (Jordan sealing, entry, catch)', d, 'S', rm, [key(0, c0), key(d, camPost, 'inOut')],
        [], lo=0.3)
    # oA2 (opening A 3.6-8.4): crane up from the post to the tactical master while the triangle draws itself
    d = 4.8
    rm = [[0, FORK + 0.29], [d, FORK + 0.9]]
    add('oA2', 'OPENING A: crane from the post to the tactical master, the triangle geometry appears', d, 'S', rm,
        [key(0, camPost), key(2.6, camMaster, 'inOut'), key(d, camMaster)],
        [tri(1.6, d, WHITE, 1.0, 0.1), ring('O5', 0.4, d, GOLD, 1.05)], lo=0.1,
        scr=[pin('O5', '23', 2.2, d, size=40)])
    # oB2 (opening B 3.6-8.4): after the Jordan photo, the action at full speed from the sideline (entry, catch, the cutters go)
    d = 4.8
    rm = [[0, 2.2], [d, FORK + 1.4]]
    add('oB2', 'OPENING B: tactical master at speed: outside cut, triangle, entry, the cutters split', d, 'S', rm,
        [key(0, cam('S', ALL, [2.2, 3.3], 90, 45)), key(d, camMaster, 'inOut')], [tri(1.0, d - 0.6, WHITE, 0.9, 0.08), ring('O5', 2.6, d, GOLD, 1.05)], lo=0.5)
    # oC1 (opening C 0-2.3): close on the post entry and catch (faster than A)
    d = 2.3
    rm = [[0, 4.05], [d, 5.62]]
    add('oC1', 'OPENING C: close action, entry and catch', d, 'S', rm, [key(0, cam('S', ['O5', 'X5'], [4.1], 60, 74, dmin=2.6, safe=(0.12, 0.12, 0.2, 0.26))), key(d, camPost, 'inOut')], [], lo=0.3)
    # oC2 (opening C 2.3-3.6): quick crane, the triangle flashes
    d = 1.3
    rm = [[0, FORK + 0.3], [d, FORK + 0.6]]
    add('oC2', 'OPENING C: quick crane, triangle flash', d, 'S', rm, [key(0, camPost), key(d, camMaster, 'inOut')], [tri(0.35, d, WHITE, 0.5, 0.12)], lo=0.1)
    # oC3 (opening C 6.9-8.4): back to the court, master, the formation already set (entry 0.45 restarts the story)
    d = 1.5
    rm = [[0, 2.6], [d, 3.25]]
    add('oC3', 'OPENING C: back to the court (master)', d, 'S', rm, still(cam('S', ALL, [2.6, 3.3], 90, 45), d), [tri(0.4, d, WHITE, 0.6, 0.08)], lo=0.3)

    # ================================================================ MAIN STORY
    # f1 edit 14.60-24.00 BUILDING THE TRIANGLE: entry + outside cut at 1x, then the formation held while the focus moves
    e0, d = 14.6, 9.4
    L = lambda e: r3(e - e0)
    rm = [[0, 0.3], [3.0, 3.25], [d, 4.4]]
    camTri = cam('S', ['O1', 'O2', 'O5', 'X1', 'X2', 'X5'], [3.3, 4.4], 90, 40)
    camWeak = cam('S', ALL, [4.0, 4.4], 75, 44)
    add('f1', 'FORMATION: entry, outside cut; corner -> wing -> post; the triangle; the weak side', d, 'S', rm,
        [key(0, cam('S', ALL, [0.3, 1.6, 3.25], 90, 45)), key(3.0, camMaster, 'inOut'), key(L(20.9), camTri, 'inOut'), key(L(21.3), camTri),
         key(L(22.6), camWeak, 'inOut'), key(d, camWeak)],
        [route('O1', 0.6, 3.25, 0.2, L(18.2), WHITE, 0.11, 1.6),
         spot('O1', L(17.85), L(18.9), WHITE, 0.95, 0.7), spot('O2', L(18.85), L(19.85), WHITE, 0.95, 0.7), spot('O5', L(19.85), L(21.2), GOLD, 1.0, 0.8),
         ring('O1', L(17.9), d, WHITE, 0.95), ring('O2', L(18.9), d, WHITE, 0.95), ring('O5', L(19.9), d, GOLD, 1.05),
         tri(L(20.6), d, WHITE, 0.8, 0.1),
         {'type': 'groupBand', 'ids': ['O3', 'O4'], 'color': SILVER, 'w': 0.12, 'opacity': 0.55, 'from': L(21.4), 'to': r3(d)},
         spot('O3', L(21.4), L(23.3), SILVER, 0.9, 0.55), spot('O4', L(21.6), L(23.3), SILVER, 0.9, 0.55)],
        lo=0.15,
        scr=[pin('O1', 'CORNER', L(17.9), L(21.0)), pin('O2', 'WING', L(18.9), L(21.0)), pin('O5', 'LOW POST · 23', L(19.9), L(21.3)),
             pin('O3', 'WEAK SIDE', L(21.5), L(23.6))], edit=[e0, e0 + d])

    # p1 edit 24.00-28.00 THE DEFENSIVE DILEMMA: the entry in slow motion, the catch, a short cinematic freeze, the push-in
    e0, d = 24.0, 4.0
    rm = [[0, 4.4], [1.5, FORK], [d, FORK]]
    camDec = cam('S', ['O5', 'X5', 'X3', 'X2', 'O2', 'O1'], [FORK], 80, 52)
    tc = inv(rm, M['S']['post']) or 0.3
    add('p1', 'DILEMMA: bounce entry (slow), the catch, freeze; the three defenders who must decide light up one by one', d, 'S', rm,
        [key(0, camMaster), key(1.5, camDec, 'inOut'), key(d, cam('S', ['O5', 'X5', 'X3', 'X2'], [FORK], 80, 56), 'inOut')],
        [tri(0.0, 1.2, WHITE, 0.01, 0.06), bflight('O2', 'O5', M['S']['post'], FORK, rm), ring('O5', 1.3, d, GOLD, 1.1),
         ring('X5', 2.0, d, RED, 0.95), ring('X3', 2.5, d, RED, 0.95), ring('X2', 3.0, d, RED, 0.95)], lo=0.0,
        scr=[pin('O5', 'JORDAN', 1.4, 2.6)], edit=[e0, e0 + d])

    # s1 edit 28.00-33.60 01 SINGLE COVERAGE (stay home)
    e0, d = 28.0, 5.6
    rm = [[0, FORK], [1.8, 6.25], [2.7, 6.25], [d, 9.0]]
    camS = cam('S', ['O5', 'X5', 'O1', 'X1', 'O2', 'X2'], [FORK, 6.25, 7.5], 85, 50)
    ta = inv(rm, M['S']['attack'])
    o5 = pos('S', 'O5', 6.25)
    add('s1', '01 STAY HOME: assignments held (tethers), space around the post (freeze), Jordan 1v1, the graphic leaves before the shot', d, 'S', rm,
        still(camS, d),
        [tether('X1', 'O1', 0.2, 2.9), tether('X2', 'O2', 0.2, 2.9), tether('X3', 'O3', 0.4, 2.9), tether('X4', 'O4', 0.4, 2.9),
         route('O2', FORK + 0.1, 6.25, 0.1, 2.9, WHITE, 0.1), route('O1', FORK + 0.5, 6.25, 0.3, 2.9, WHITE, 0.1),
         space([o5[0] - 0.9 if o5[0] > 0 else o5[0] + 0.9, o5[1] + 0.5], 1.35, 1.8, r3(ta + 0.05)),
         ring('X5', 0.0, d, RED, 0.95), ring('O5', 0.0, r3(ta + 0.1), GOLD, 1.1)], lo=0.0,
        scr=[pin('O5', '1 ON 1', 1.9, r3(ta + 0.1))], edit=[e0, e0 + d])

    # s2 edit 33.60-39.30 02 HELP DEFENSE
    e0, d = 33.6, 5.7
    rm = [[0, FORK], [2.3, 7.05], [3.2, 7.05], [d, 9.55]]
    camH = cam('H', ['O5', 'X5', 'X3', 'O3', 'O2'], [FORK, 7.05, 8.4], 90, 52)
    o3 = pos('H', 'O3', 7.05)
    t_dig = PL['H']['decision']['events']['defence_t']
    add('s2', '02 HELP: X3 leaves the top (ghost of his spot, red link), O3 fills the empty wing, freeze: open space + passing window, skip, shot', d, 'H', rm,
        still(camH, d),
        [ring('X3', 0.0, r3(inv(rm, 7.05))), ghost('X3', t_dig, r3(inv(rm, t_dig + 0.25)), r3(inv(rm, 7.05) + 0.9), RED),
         route('X3', t_dig, M['H']['skip'], r3(inv(rm, t_dig)), r3(inv(rm, 7.05) + 0.9), RED, 0.12),
         route('O3', t_dig + 0.25, 7.05, r3(inv(rm, t_dig + 0.3)), r3(inv(rm, 7.05) + 0.9), WHITE, 0.11),
         space(o3, 1.25, 2.35, r3(inv(rm, M['H']['skip']) + 0.1)), window('O5', 'O3', 2.55, r3(inv(rm, M['H']['skip']))),
         bflight('O5', 'O3', M['H']['skip'], M['H']['skip_c'], rm), ring('O5', 0.0, r3(inv(rm, M['H']['skip']) + 0.2), GOLD, 1.05)], lo=0.0,
        scr=[pin('X3', 'HELPS', r3(inv(rm, t_dig) + 0.2), 2.3), pin('O3', 'OPEN', 2.4, r3(inv(rm, M['H']['skip'])))], edit=[e0, e0 + d])

    # s3 edit 39.30-45.00 03 BACKDOOR
    e0, d = 39.3, 5.7
    rm = [[0, FORK], [1.8, 6.65], [2.7, 6.65], [d, 9.6]]
    camB = cam('B', ['O5', 'X5', 'O2', 'X2', 'O1', 'X1'], [FORK, 6.65, 8.4], 150, 55)
    add('s3', '03 BACKDOOR: X2 denies the high route (red), freeze: the corridor behind him (gold), plant + cut, bounce pass, layup', d, 'B', rm,
        still(camB, d),
        [ring('X2', 0.0, r3(inv(rm, M['B']['backdoor']))), route('X2', FORK + 0.2, 6.65, 0.15, 2.9, RED, 0.12),
         lane_behind('X2', 1.85, r3(inv(rm, M['B']['backdoor']) + 0.1)),
         route('O2', M['B']['plant'], M['B']['backdoor_c'], 2.7, r3(inv(rm, M['B']['backdoor_c']) + 0.6), WHITE, 0.12),
         window('O5', 'O2', r3(inv(rm, M['B']['backdoor']) - 0.45), r3(inv(rm, M['B']['backdoor']))),
         bflight('O5', 'O2', M['B']['backdoor'], M['B']['backdoor_c'], rm), ring('O5', 0.0, r3(inv(rm, M['B']['backdoor']) + 0.2), GOLD, 1.05)], lo=0.0,
        scr=[pin('X2', 'DENIES', 0.4, 2.0), pin('O2', 'BACKDOOR', 2.75, r3(inv(rm, M['B']['backdoor'])))], edit=[e0, e0 + d])

    # r1 edit 45.00-47.80 SAME FORMATION (fork frame, gold triangle) -> DIFFERENT ANSWERS (three full-screen beats)
    add('r1a', 'SAME FORMATION: the fork frame, the triangle in gold', 1.0, 'S', [[0, FORK], [1.0, FORK]], still(camMaster, 1.0),
        [tri(0.0, 1.0, GOLD, 0.5, 0.14)], edit=[45.0, 46.0])
    for sid, pk, t0, c in (('r1b', 'S', 7.1, camS), ('r1c', 'H', 7.75, camH), ('r1d', 'B', 8.35, camB)):
        add(sid, f'DIFFERENT ANSWERS beat ({pk})', 0.6, pk, [[0, t0], [0.6, t0 + 0.6]], still(c, 0.6), [], lo=0.9)
    dur = r3(cur[0])
    meta = {'duration': dur, 'map': MAP, 'fork': FORK, 'anchors': ANCH}
    return {'episode': episode(shots, dur, 'e2a-originals-ep04-triangle-v2-plates', 'E2A ORIGINALS EP04 THE TRIANGLE OFFENSE V2 (3D plates)')}, meta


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
