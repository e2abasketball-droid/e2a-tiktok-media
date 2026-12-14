#!/usr/bin/env python3
"""E2A ORIGINALS EP04 - THE TRIANGLE OFFENSE (owner brief 2026-12-14). The 3D PLATES of the cinematic edit.

Same method as EP02/EP03 (one Tactical3D episode, shots back to back = plate time, each mapped to its EDIT window of the
voice + music timeline E2A_Triangle_Audio_Spec.json). Three plays from ONE shared possession state (E2A Basketball Decision
Engine, learn/lib/decisionkit.py): S = 01 stay home (Jordan 1v1), H = 02 help (skip to the open man), B = 03 overplay (backdoor).
Every scenario starts on the SAME fork frame (post catch), so the edit can match-cut back to the decision point (no rewind,
no teleport). Graphic language (E2A Cinematic Engine 2.0): WHITE = offensive movement / the formation, RED = the defensive
decision, E2A GOLD = the opportunity created; solid = movement, dashed = pass / possible pass.
New world graphics: triGeom (Dynamic Triangle Geometry, anchored to the three players, dissolves when the formation breaks)
and passNet (Live Passing Network, lanes visible only while really open). --clean = no graphics (3D reconstruction deliverable).
--compare A|B = the controlled 10 s comparison scene (A = EP03 graphics toolkit, B = Engine 2.0), same play, same camera.

  python3 tactical/episodes/triangle/_gen-triangle-plates.py --out /tmp/tri/plates.json --meta-out /tmp/tri/plates-meta.json [--clean]
  python3 tactical/episodes/triangle/_gen-triangle-plates.py --compare A --out /tmp/tri/cmpA.json
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))   # template/
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'tri-{n}.json'))) for k, n in (('S', 'stay'), ('H', 'help'), ('B', 'back'))}
M = {k: v['marks'] for k, v in PL.items()}
FORK = PL['S']['branch']['fork']
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

GOLD, WHITE, RED, SILVER = '#C9A24D', '#FFFFFF', '#E5483A', '#C9CED4'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
OVS = (0.06, 0.06, 0.2, 0.24)       # overhead safe box: titles above (<= 380 px), subtitles below (>= 1460 px)
YAW = int(os.environ.get("TRI_YAW", "90"))
TRI = ['O1', 'O2', 'O5']            # corner, wing, low post (Jordan)
DEFS = ['X1', 'X2', 'X3', 'X4', 'X5']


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


ANCH = [[r3(c) for c in pos('S', p, FORK)] for p in TRI]      # the formation spots at the post catch (same on all branches)


def pts_at(pk, ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(pk, i, pt))
    return out + list(extra)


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


def fixed(pk, ids, pts, yaw=YAW, pitch=24, fov=40, safe=OVS, dmin=6.0, extra=()):
    P = []
    for pt in pts:
        P += pts_at(pk, ids, pt, extra)
    return {'type': 'orbit', **fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


def tmc(pk, rm, t0, t1, ids, yaw, pitch, fov=44, safe=OVS, step=0.2, look=(0.0, 0.3), dmin=4.5, max_speed=1.2, max_zoom=0.1):
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            P += pts_at(pk, ids, pt + la)
        samples.append((r3(lt), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=True)


# ------------------------------------------------------------------------------------------------ world graphics (Engine 2.0)
def tri(fr, to, color=WHITE, draw=0.9, fill=0.1, tol=1.4):
    return {'type': 'triGeom', 'ids': TRI, 'anchors': ANCH, 'tol': tol, 'draw': draw, 'fill': fill, 'color': color, 'from': r3(fr), 'to': r3(to)}


def net(fr, to, holder=None, recv=('O1', 'O2', 'O3', 'O4'), minc=0.7):
    d = {'type': 'passNet', 'receivers': list(recv), 'defenders': DEFS, 'minClear': minc, 'color': WHITE, 'from': r3(fr), 'to': r3(to)}
    if holder:
        d['holder'] = holder
    return d


def ring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=WHITE, dashed=False, width=0.12, decay=1.4):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def bpath(src, dst, fr, to, color=GOLD, draw=0.5):
    return {'type': 'ballPath', 'src': src, 'dst': dst, 'color': color, 'draw': draw, 'from': r3(fr), 'to': r3(to)}


pin = lambda p, text, fr, to, dy=-40, size=28, tone='mark': {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}
focus = lambda p, fr, to, r=430, s=0.3: {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}


# ------------------------------------------------------------------------------------------------ build
def episode(shots, dur, eid, title):
    return {'id': eid, 'title': title, 'fps': 30, 'voice': 'triangle/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'game',
            'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True, 'words': [{'text': '', 'start': 0.0, 'end': dur}],
            'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.1, 'shots': shots, 'plays': PL}


def build(clean=False):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, lo=0.1, hi=1.31, scr=()):
        d = e1 - e0
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    ov = lambda cam: [key(0, cam), key(99, cam)]
    # ---- h0 0.00-3.95 HOOK (opening B uses all of it, opening A from 1.5): the formation assembles, the triangle appears by itself
    e0, e1 = 0.0, 3.95
    rm = [[0, 1.6], [2.6, 4.25], [e1 - e0, 4.45]]
    cam = fixed('S', ALL, [1.6, 3.3, 4.45], pitch=30)
    add('h0', 'HOOK: the formation assembles, the triangle draws itself when the three players arrive', e0, e1, 'S', rm, [key(0, cam), key(e1 - e0, cam)],
        [tri(1.6, e1 - e0, WHITE, 1.0, 0.12)], lo=0.1)
    # ---- a1 8.45-13.30 THE ARCHITECTS (typographic in the edit, mono plate): the editorial diagram on the formation
    e0, e1 = 8.45, 13.3
    rm = [[0, 4.2], [e1 - e0, 4.55]]
    cam = fixed('S', ALL, [4.2, 4.55], pitch=8, fov=38)
    add('a1', 'ARCHITECTS: near-top-down diagram, triangle + weak-side pair', e0, e1, 'S', rm, [key(0, cam), key(e1 - e0, cam)],
        [tri(0.3, e1 - e0, WHITE, 1.2, 0.08), {'type': 'groupBand', 'ids': ['O3', 'O4'], 'color': SILVER, 'w': 0.1, 'opacity': 0.45, 'from': 1.6, 'to': r3(e1 - e0)}], lo=0.05)
    # ---- f1 19.20-28.95 "Watch closely. Three players form a triangle. One in the corner. One on the wing. One in the low post.
    #      The other two keep the defense occupied on the opposite side."
    e0, e1 = 19.2, 28.95
    rm = [[0, 1.6], [2.6, 4.2], [e1 - e0 - 0.6, 4.2], [e1 - e0, 4.55]]     # the outside cut at 1x, the formation HELD while it is explained
    cam = fixed('S', ALL, [1.6, 3.0, 4.2, 4.55], pitch=26)
    L = lambda e: r3(e - e0)
    add('f1', 'FORMATION: entry, outside cut, the triangle forms (corner, wing, low post), weak-side two-man game', e0, e1, 'S', rm, [key(0, cam), key(e1 - e0, cam)],
        [route('O1', 1.6, 4.2, 0.1, L(23.0), WHITE, False, 0.11, 1.6), tri(L(21.0), e1 - e0, WHITE, 1.0, 0.1),
         ring('O1', L(22.75), e1 - e0, WHITE, 0.95), ring('O2', L(23.7), e1 - e0, WHITE, 0.95), ring('O5', L(24.55), e1 - e0, GOLD, 1.05),
         {'type': 'groupBand', 'ids': ['O3', 'O4'], 'color': SILVER, 'w': 0.12, 'opacity': 0.5, 'from': L(25.5), 'to': r3(e1 - e0)},
         {'type': 'sideTint', 'side': -1, 'tint': 0.06, 'dim': 0.0, 'axis': False, 'color': SILVER, 'from': L(25.5), 'to': r3(e1 - e0)}], lo=0.15,
        scr=[pin('O1', 'CORNER', L(22.75), L(24.9)), pin('O2', 'WING', L(23.7), L(24.9)), pin('O5', 'LOW POST · 23', L(24.55), e1 - e0)])
    # ---- p1 28.95-31.90 "Once the ball enters the post, the movement begins.": the entry, then the split + baseline cut (the triangle dissolves)
    e0, e1 = 28.95, 31.9
    rm = [[0, 4.55], [0.95, FORK], [e1 - e0, FORK + 1.1]]
    cam = fixed('S', ALL, [4.55, FORK, FORK + 1.1], pitch=26)
    add('p1', 'POST ENTRY: bounce pass into Jordan, the cutters start, the triangle dissolves', e0, e1, 'S', rm, [key(0, cam), key(e1 - e0, cam)],
        [tri(0.0, e1 - e0, WHITE, 0.01, 0.1), bpath('O2', 'O5', inv(rm, M['S']['post']) - 0.05, e1 - e0, GOLD, 0.45),
         route('O2', FORK + 0.1, FORK + 1.3, inv(rm, FORK), e1 - e0), route('O1', FORK + 0.1, FORK + 1.3, inv(rm, FORK), e1 - e0),
         ring('O5', 0.3, e1 - e0, GOLD, 1.05)])
    # ---- fk 31.90-34.75 "But here's what made it so difficult to defend.": back to the decision point (fork frame, held), every option live
    e0, e1 = 31.9, 34.75
    rm = [[0, FORK], [e1 - e0, FORK]]
    camF = fixed('S', ALL, [FORK], pitch=26)
    add('fk', 'DECISION POINT: the fork frame held; live passing network; the three defensive choices in red', e0, e1, 'S', rm, [key(0, camF), key(e1 - e0, camF)],
        [tri(0.0, e1 - e0, WHITE, 0.01, 0.1), net(0.25, e1 - e0, 'O5', ('O1', 'O2', 'O3', 'O4'), 0.7), ring('O5', 0.0, e1 - e0, GOLD, 1.05),
         ring('X5', 0.9, e1 - e0, RED, 0.95), ring('X3', 1.3, e1 - e0, RED, 0.95), ring('X2', 1.7, e1 - e0, RED, 0.95)])
    # ---- s1 34.75-38.60 01 STAY HOME: nobody leaves, Jordan alone with X5 -> 1v1, contested pull-up (make not claimed)
    e0, e1 = 34.75, 38.6
    rm = [[0, FORK], [e1 - e0, 8.55]]
    add('s1', '01 STAY HOME: the cutters clear the side, Jordan 1v1 vs X5', e0, e1, 'S', rm, [key(0, camF), key(e1 - e0, camF)],
        [ring('X5', 0.0, e1 - e0, RED, 0.95), route('O2', FORK + 0.1, FORK + 2.0, 0.1, e1 - e0), route('O1', FORK + 0.1, FORK + 2.0, 0.1, e1 - e0),
         ring('O5', 0.0, e1 - e0, GOLD, 1.1), {'type': 'separation', 'a': 'O5', 'b': 'X5', 'color': GOLD, 'from': r3(inv(rm, M['S']['attack'])), 'to': r3(inv(rm, M['S']['shot']))}],
        scr=[pin('X5', 'STAYS HOME', 0.2, 1.6), pin('O5', '1-ON-1', r3(inv(rm, M['S']['attack'])), r3(inv(rm, M['S']['shot'])))])
    # ---- s2 38.60-41.70 02 SEND HELP: X3 digs at the post -> skip pass to O3, catch-and-shoot three
    e0, e1 = 38.6, 41.7
    rm = [[0, FORK + 0.3], [e1 - e0, 9.5]]
    tsk = inv(rm, M['H']['skip'])
    add('s2', '02 SEND HELP: X3 doubles the post, the skip pass finds the open man', e0, e1, 'H', rm, [key(0, camF), key(e1 - e0, camF)],
        [route('X3', FORK + 0.3, M['H']['skip'], 0.0, e1 - e0, RED, False, 0.12), ring('X3', 0.0, e1 - e0, RED, 0.95),
         net(0.2, r3(tsk), 'O5', ('O1', 'O3'), 0.7), bpath('O5', 'O3', tsk - 0.05, e1 - e0, GOLD, 0.45), ring('O3', r3(tsk - 0.2), e1 - e0, GOLD, 1.1),
         ring('O5', 0.0, r3(tsk + 0.3), GOLD, 1.05)],
        scr=[pin('X3', 'HELP', 0.15, 1.5), pin('O3', 'OPEN', r3(tsk + 0.25), e1 - e0)])
    # ---- s3 41.70-46.00 03 OVERPLAY THE CUTTER: X2 jumps the high route -> backdoor + bounce pass -> layup
    e0, e1 = 41.7, 46.0
    rm = [[0, FORK], [e1 - e0, 9.6]]
    tbd = inv(rm, M['B']['backdoor'])
    add('s3', '03 OVERPLAY: X2 jumps the high route, O2 cuts backdoor, bounce pass, layup', e0, e1, 'B', rm, [key(0, camF), key(e1 - e0, camF)],
        [route('X2', FORK + 0.2, M['B']['plant'] + 0.3, 0.0, e1 - e0, RED, False, 0.12), ring('X2', 0.0, e1 - e0, RED, 0.95),
         route('O2', M['B']['plant'], M['B']['backdoor_c'], r3(inv(rm, M['B']['plant'])), e1 - e0, WHITE, False, 0.13),
         bpath('O5', 'O2', tbd - 0.05, e1 - e0, GOLD, 0.3), ring('O2', r3(tbd - 0.1), e1 - e0, GOLD, 1.1), ring('O5', 0.0, r3(tbd + 0.3), GOLD, 1.05)],
        scr=[pin('X2', 'OVERPLAYS', 0.25, 1.7), pin('O2', 'BACKDOOR', r3(inv(rm, M['B']['plant']) + 0.2), r3(tbd + 0.4))])
    # ---- r1 46.00-47.25 "Same formation.": the fork frame again, the triangle alone
    e0, e1 = 46.0, 47.25
    rm = [[0, FORK], [e1 - e0, FORK]]
    add('r1', 'SAME FORMATION: the fork frame, triangle only', e0, e1, 'S', rm, [key(0, camF), key(e1 - e0, camF)], [tri(0.0, e1 - e0, GOLD, 0.6, 0.14)])
    # ---- rd 48.55-52.60 "It wasn't about memorizing a play. It was about reading the game.": behind Jordan, the lanes open and close live
    e0, e1 = 48.55, 52.6
    rm = [[0, 4.95], [e1 - e0, 7.35]]
    behind = fixed('H', ['O5', 'X5', 'X3', 'O3', 'O2'], [5.2, 7.2], yaw=0, pitch=58, fov=46, safe=(0.08, 0.08, 0.22, 0.26), dmin=5.0)
    add('rd', 'READING THE GAME: elevated behind the post, the live passing network reacts to the help', e0, e1, 'H', rm, [key(0, behind), key(e1 - e0, behind)],
        [net(0.5, e1 - e0, None, ('O1', 'O2', 'O3', 'O4'), 0.7), ring('O5', 0.4, e1 - e0, GOLD, 1.05),
         {'type': 'vision', 'player': 'X3', 'man': 'O3', 'len': 2.4, 'from': 1.0, 'to': r3(e1 - e0)}], lo=0.3)
    dur = r3(cur[0])
    return {'episode': episode(shots, dur, 'e2a-originals-ep04-triangle-plates', 'E2A ORIGINALS EP04 THE TRIANGLE OFFENSE (3D plates)')}, {'duration': dur, 'map': MAP, 'fork': FORK, 'anchors': ANCH}


def compare(which):
    """controlled comparison scene: same play (02 HELP), same camera, same 10 s; A = EP03 toolkit, B = Engine 2.0"""
    rm = [[0, 2.6], [10.0, 9.6]]
    cam = fixed('H', ALL, [2.6, 5.3, 8.4], pitch=26)
    tsk = inv(rm, M['H']['skip'])
    tf = inv(rm, FORK)
    if which == 'A':     # EP03 toolkit: rings, floor trails, pins, the drawn pass path (no formation logic, no lane logic)
        ov = [ring('O1', 0.3, 10), ring('O2', 0.3, 10), ring('O5', 0.3, 10, GOLD), route('O1', 2.6, 3.4, 0.0, 3.0, GOLD),
              route('X3', FORK + 0.3, M['H']['skip'], tf, 10, RED), bpath('O5', 'O3', tsk - 0.05, 10, GOLD, 0.45), ring('O3', tsk - 0.2, 10, GOLD)]
        scr = [pin('O5', 'JORDAN', 0.3, 2.5), pin('X3', 'HELP', tf + 0.4, tf + 2.0), pin('O3', 'OPEN', tsk + 0.25, 10)]
    else:                # Engine 2.0: the triangle exists only while the formation exists, the decision in red, live lanes, opportunity in gold
        ov = [tri(0.4, 10, WHITE, 0.9, 0.1), ring('O5', 0.3, 10, GOLD, 1.05), net(tf - 0.3, tsk, 'O5', ('O1', 'O2', 'O3', 'O4'), 0.7),
              route('X3', FORK + 0.3, M['H']['skip'], tf, 10, RED, False, 0.12), ring('X3', tf + 0.3, 10, RED, 0.95),
              bpath('O5', 'O3', tsk - 0.05, 10, GOLD, 0.45), ring('O3', tsk - 0.2, 10, GOLD, 1.1)]
        scr = [pin('X3', 'HELP', tf + 0.4, tf + 2.0), pin('O3', 'OPEN', tsk + 0.25, 10)]
    shots = [{'id': f'cmp{which}', 'name': f'comparison {which}', 'at': 0.0, 'play': 'H', 'remap': rm, 'camera': [key(0, cam), key(10, cam)], 'ov3': ov, 'screen': scr, 'sfx': []}]
    return {'episode': episode(shots, 10.0, f'e2a-ep04-compare-{which}', f'EP04 comparison {which}')}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--compare', choices=['A', 'B'])
    a = ap.parse_args()
    if a.compare:
        json.dump(compare(a.compare), open(a.out, 'w'))
        print(a.out)
        sys.exit(0)
    props, meta = build(a.clean)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
