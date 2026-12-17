#!/usr/bin/env python3
"""E2A BASKETBALL - PROJECT TRIPLE IMPACT (owner brief 2026-12-10 00:11Z): 2-3 vs 3-2 zone defence, three independent reels.
E2A_ZONE_COMPARISON_MASTER = ONE shared tactical simulation (this file) used by the three creative versions A / B / C.

Tactical sources (read 2026-12-10, see episodes/ti/docs/TACTICAL_VALIDATION.md):
  * basketballforcoaches.com/2-3-zone-defense: two guards "near each high post", forwards "a step outside each block", center
    "in the middle of the key"; ball on the wing: on-ball guard, ball-side forward short corner, center behind, weak guard to
    the elbow, weak forward up the lane; "Protects the Paint"; weakness "Great Outside Shooting".
  * basketballforcoaches.com/3-2-zone-defense: "three players set up across the free-throw line", the two wings "hard
    denying their opponents on the wing", the middle 'rover' "denying the high post" (NO pressure on the top: that is the
    difference with a 1-2-2); posts "on their respective low block"; the strong-side post is "responsible for guarding the
    corner"; drive-and-kick to the corner is its known problem.
  * coachesclipboard.net/32ZoneOffense: "the middle defender sags into the high post area"; "Attack this zone from the
    corners".
Nothing here is data or tracking: every example is an ILLUSTRATIVE E2A simulation (no outcome is forced on a defence: the
defenders contain, help, recover and close out at human speeds in both formations).

Diagram coordinates: basket at the TOP of the picture, x lateral, NEGATIVE = picture LEFT, y = m from the baseline, rim
(0, 1.575), FIBA court (arc 6.75 m, corner line |x| 6.60). Flipped ONCE at the end (engine yaw 0 draws +x on the LEFT).
Identities (constant in every play and every version):
  O1 top   O2 right wing   O3 left wing   O4 right corner   O5 left corner        (picture sides)
  X1 top-left / left wing   X2 top-right / right wing   X3 low left   X4 low right   X5 middle (2-3) = rover (3-2)
  The formation change 2-3 -> 3-2 = X5 moves UP from the middle of the key to the free-throw line, X1/X2 slide out to the
  wings, X3/X4 slide in to the blocks (owner sec. 18: one defender changes line, the other four re-adjust).

Shared tactical states (owner sec. 13) -> episodes/ti/states/TI_STATES.json:
  A neutral offence   B 2-3   C 3-2   D rim attack vs 2-3   E rim attack vs 3-2   F wing shot threat vs 2-3
  G wing shot threat vs 3-2   H corner threat vs 3-2   I 2-3 -> 3-2 transformation   (+ M man-to-man problem, version B hook)
Plays (tactical/plays/): ti-form23, ti-form32, ti-morph, ti-reorg23, ti-m2m, ti-m2m2, ti-drive23, ti-drive32, ti-wing23,
ti-wing32. drive23/drive32 share the offence exactly up to marks.decide; wing23/wing32 up to marks.catch1 + 0.3.

  python3 tactical/specs/_gen-ti.py
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
OUTD = os.path.join(HERE, '..', 'episodes', 'ti', 'states')
G, HJ = 9.81, 0.42
AIR_UP = math.sqrt(2 * HJ / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
IDS = OFF + DEF


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.1, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile (accelerate, cruise, brake)"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:
        v = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
    ta, td = (v - v0) / acc, (v - v1) / dec
    tc = max(0.0, (L - da - dd) / v)
    T = ta + tc + td

    def s_at(t):
        if t <= ta:
            return v0 * t + 0.5 * acc * t * t
        if t <= ta + tc:
            return da + v * (t - ta)
        x = t - ta - tc
        return da + v * tc + v * x - 0.5 * dec * x * x

    def p_at(s):
        for (a, b), l in zip(zip(pts, pts[1:]), seg):
            if s <= l + 1e-9:
                f = s / max(l, 1e-9)
                return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
            s -= l
        return pts[-1]
    n = max(2, int(math.ceil(T / step)))
    return [[r3(t0 + T * i / n), *[r3(c) for c in p_at(min(L, s_at(T * i / n)))]] for i in range(n + 1)], r3(t0 + T)


def smooth(pts, k=2):
    for _ in range(k):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        out.append(pts[-1]); pts = out
    return pts


def at(w, t):
    if t <= w[0][0]:
        return tuple(w[0][1:3])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return tuple(w[-1][1:3])


def last(w):
    return tuple(w[-1][1:3])


def go(tr, k, pts, t0, **kw):
    """append a move that starts at play time t0 from the player's last position (holds until t0)"""
    p0 = last(tr[k])
    t0 = max(t0, tr[k][-1][0])
    if t0 > tr[k][-1][0] + 1e-6:
        tr[k].append([r3(t0), *p0])
    seg, t1 = run([p0] + list(pts), t0, **kw)
    tr[k] += seg[1:]
    return t1


# realistic movement presets (m/s, m/s^2): defensive slide, zone adjust, sprint/closeout, dribble drive
SLIDE = dict(v=2.6, acc=5.0, dec=5.5)
ADJ = dict(v=2.0, acc=4.0, dec=4.5)
RUNK = dict(v=4.6, acc=6.5, dec=6.5)
CLOSE = dict(v=5.4, acc=7.5, dec=6.0)
DRIVE = dict(v=4.8, acc=6.0, dec=8.0)


def finish(tr, DUR):
    for k in IDS:
        w = sorted([x for x in tr[k] if x[0] <= DUR + 1e-6], key=lambda x: x[0])
        ded = [w[0]]
        for x in w[1:]:
            if x[0] - ded[-1][0] > 1e-3:
                ded.append(x)
            else:
                ded[-1] = x
        if ded[-1][0] < DUR:
            ded.append([r3(DUR), ded[-1][1], ded[-1][2]])
        tr[k] = [list(x) for x in ded]


# ------------------------------------------------------------------ STATE A: neutral offence (1-2-2 alignment, 5 out)
OS = {'O1': (0.0, 8.9), 'O2': (4.9, 7.0), 'O3': (-4.9, 7.0), 'O4': (6.95, 1.3), 'O5': (-6.95, 1.3)}
# STATE B: 2-3, ball at the top
Z23 = {'X1': (-1.7, 6.4), 'X2': (1.7, 6.4), 'X3': (-3.1, 2.3), 'X4': (3.1, 2.3), 'X5': (0.0, 2.9)}
# STATE C: 3-2, ball at the top (wings deny the wings, rover on the FT line, posts on the blocks; top NOT pressured)
Z32 = {'X1': (-3.7, 6.55), 'X2': (3.7, 6.55), 'X3': (-2.2, 2.1), 'X4': (2.2, 2.1), 'X5': (0.0, 5.8)}
# man-to-man base (version B problem only): between man and basket, help side sagged
M2M = {'X1': (0.0, 7.85), 'X2': (4.15, 6.3), 'X3': (-3.6, 5.7), 'X4': (5.9, 1.95), 'X5': (-4.6, 2.5)}
LINES = {'2-3': {'top': ['X1', 'X2'], 'bottom': ['X3', 'X5', 'X4']}, '3-2': {'top': ['X1', 'X5', 'X2'], 'bottom': ['X3', 'X4']}}
ROLES = {'2-3': {'X1': 'top guard (left)', 'X2': 'top guard (right)', 'X3': 'low forward (left)', 'X4': 'low forward (right)', 'X5': 'middle of the key'},
         '3-2': {'X1': 'left wing (denies the wing)', 'X2': 'right wing (denies the wing)', 'X3': 'left post (block, left corner)',
                 'X4': 'right post (block, right corner)', 'X5': 'rover (free-throw line, high post)'}}
AREAS = {'2-3': {'X1': 'top left + left wing', 'X2': 'top right + right wing', 'X3': 'left block / short corner / left corner',
                 'X4': 'right block / short corner / right corner', 'X5': 'middle of the key, rim, low post'},
         '3-2': {'X1': 'left wing (deny) + weak-side lane', 'X2': 'right wing (deny) + weak-side lane', 'X3': 'left block + left corner',
                 'X4': 'right block + right corner', 'X5': 'high post / free-throw line'}}
PASS1 = 0.9          # first pass (top -> wing) in every action play: one beat of the set formation first


def base(defn):
    return {k: [[0.0, *OS[k]]] for k in OFF} | {k: [[0.0, *defn[k]]] for k in DEF}


def life(tr, DUR, D, t=0.9):
    """formation with life: O1 probes with small dribbles, the defence mirrors the ball by a few cm (no new action)"""
    side = 1
    while t + 1.7 < DUR - 0.8:
        go(tr, 'O1', [(0.5 * side, 8.85)], t, v=1.3, acc=2.5, dec=2.5)
        for k, (dx, dl) in {'X1': (0.22, 0.15), 'X2': (0.22, 0.15), 'X3': (0.12, 0.3), 'X4': (0.12, 0.3), 'X5': (0.16, 0.25)}.items():
            go(tr, k, [(D[k][0] + dx * side, D[k][1])], r3(t + dl), v=0.7, acc=2.0, dec=2.0)
        t += 3.0; side = -side
    go(tr, 'O1', [OS['O1']], max(tr['O1'][-1][0] + 0.05, DUR - 1.5), v=1.2, acc=2.5, dec=2.5)
    for k in DEF:
        go(tr, k, [D[k]], max(tr[k][-1][0] + 0.05, DUR - 1.3), v=0.7, acc=2.0, dec=2.0)


def act_static(DUR):
    a = {k: [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}] for k in OFF}
    a.update({k: [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}] for k in DEF})
    return a


def form_play(D, DUR=16.0):
    tr = base(D)
    life(tr, DUR, D)
    finish(tr, DUR)
    return tr, [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': DUR, 'dribble': True}], act_static(DUR), {'start': 0.0, 'end': DUR}


# ------------------------------------------------------------------ STATE I: 2-3 -> 3-2 (formation change, ball held at the top)
def morph_play(t0=0.8, tail=4.0, src=Z23, dst=Z32):
    tr = base(src)
    M = {'go': t0}
    ends = {}
    # X5 sprints up the middle of the key (protagonist); wings slide out on the ball's flight-free beat; posts slide in
    ends['X5'] = go(tr, 'X5', [dst['X5']], t0, v=4.2, acc=6.0, dec=6.0)
    for k in ('X1', 'X2'):
        ends[k] = go(tr, k, smooth([src[k], ((src[k][0] + dst[k][0]) / 2, (src[k][1] + dst[k][1]) / 2 + 0.12), dst[k]], 1)[1:],
                     r3(t0 + 0.12), **SLIDE)
    for k in ('X3', 'X4'):
        ends[k] = go(tr, k, [dst[k]], r3(t0 + 0.2), **ADJ)
    M['set'] = r3(max(ends.values()))
    M.update({f'{k}_set': v for k, v in ends.items()})
    DUR = r3(M['set'] + tail)
    finish(tr, DUR)
    M.update({'start': 0.0, 'end': DUR})
    return tr, [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': DUR}], act_static(DUR), M


# ------------------------------------------------------------------ STATE M: man-to-man problem (version B hook)
def m2m_play():
    """O2 has already beaten X2 off the dribble: baseline drive, layup. X4 hesitates (his man is the corner shooter), X5
    rotates from the help line and arrives LATE (contest from the side). Illustrative possession, no score/statistic."""
    tr = {k: [[0.0, *p]] for k, p in {'O1': (0.3, 8.6), 'O2': (4.85, 5.75), 'O3': (-4.9, 7.0), 'O4': (6.95, 1.3), 'O5': (-6.95, 1.3),
                                         'X1': (0.4, 7.4), 'X2': (4.3, 6.1), 'X3': (-3.4, 5.6), 'X4': (5.6, 2.05),
                                         'X5': (-3.2, 2.5)}.items()}
    M = {}
    path = smooth([(4.85, 5.75), (4.7, 4.5), (4.2, 3.35), (3.2, 2.35), (1.9, 1.75)], 2)
    M['gather'] = go(tr, 'O2', path[1:], 0.05, v=5.2, acc=6.0, dec=3.0, v1=2.6)
    GA = M['gather']; TK = r3(GA + 0.32); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.42); LAND = r3(TK + 2 * AIR_UP)
    tr['O2'] += [[TK, 1.2, 1.55], [r3(TK + AIR_UP), 0.85, 1.45], [LAND, 0.7, 1.42], [r3(LAND + 0.6), 0.75, 1.5]]
    go(tr, 'X2', smooth([(4.3, 6.1), (4.05, 4.9), (3.75, 3.6), (3.0, 2.6), (2.25, 2.15)], 1)[1:], 0.2, v=5.0, acc=6.0, dec=5.0)
    go(tr, 'X4', [(4.9, 2.25)], 0.55, v=1.6, acc=4.0, dec=4.0)          # hesitates: one step in, stays with the corner shooter
    M['x5go'] = 0.7
    M['x5set'] = go(tr, 'X5', smooth([(-3.2, 2.5), (-1.6, 2.05), (-0.2, 1.75)], 1)[1:], M['x5go'], v=5.2, acc=7.0, dec=6.5)
    go(tr, 'X3', [(-2.8, 5.2)], 0.7, **ADJ)
    go(tr, 'X1', [(0.6, 6.9)], 0.6, **ADJ)
    DUR = r3(MAKE + 1.2)
    M.update({'takeoff': TK, 'release': REL, 'make': MAKE, 'start': 0.0, 'end': DUR})
    finish(tr, DUR)
    ball = [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': REL, 'dribble': True},
            {'type': 'layup', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'hand': 0, 'H': HJ}]
    act = act_static(DUR)
    act['O2'] = [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'rim'}]
    act['X2'] = [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'O2'}]
    act['X5'] = [{'type': 'stance', 'from': 0.0, 'to': r3(REL - 0.12), 'face': 'ball'},
                 {'type': 'contest', 'from': r3(REL - 0.1), 'to': r3(MAKE + 0.2), 'face': 'O2'}]
    return tr, ball, act, M


def mirror(tr, ball, act, M):
    """the same situation on the other side of the floor (a SECOND possession, not a replay): x -> -x and ids swapped"""
    sw = {'O2': 'O3', 'O3': 'O2', 'O4': 'O5', 'O5': 'O4', 'X2': 'X1', 'X1': 'X2', 'X4': 'X3', 'X3': 'X4'}
    s = lambda k: sw.get(k, k)
    tr2 = {s(k): [[w[0], r3(-w[1]), w[2]] for w in v] for k, v in tr.items()}
    ball2 = [{**e, **({'player': s(e['player'])} if 'player' in e else {}), **({'from': s(e['from'])} if e.get('type') == 'pass' else {}),
              **({'to': s(e['to'])} if e.get('type') == 'pass' else {})} for e in ball]
    for e in ball2:
        if e['type'] == 'layup':
            e['hand'] = 1
    act2 = {s(k): [{**a, **({'face': s(a['face'])} if a.get('face') in sw else {})} for a in v] for k, v in act.items()}
    return tr2, ball2, act2, dict(M)


# ------------------------------------------------------------------ STATES D / E: rim attack (same offence, two defences)
WING_SHIFT = {   # ball on the RIGHT wing (O2)
    '2-3': {'X2': (4.1, 6.2), 'X4': (4.45, 2.05), 'X5': (1.35, 2.65), 'X1': (0.55, 5.6), 'X3': (-1.3, 3.05)},
    '3-2': {'X2': (4.1, 6.2), 'X5': (1.55, 5.55), 'X1': (-1.0, 4.85), 'X4': (3.05, 2.0), 'X3': (0.35, 2.4)},
}
DRIVE_PATH = smooth([(4.75, 6.95), (3.85, 6.9), (3.0, 6.1), (2.4, 5.1), (2.05, 4.45)], 2)
STOP = (2.05, 4.45)


def drive_play(z):
    D = Z23 if z == '2-3' else Z32
    tr = base(D)
    M = {'pass1': PASS1, 'catch1': r3(PASS1 + 0.66)}
    go(tr, 'O2', [(4.75, 6.95)], r3(PASS1 - 0.25), v=1.8, acc=5.0, dec=5.0)
    rx = {'X2': 0.06, 'X5': 0.16, 'X1': 0.14, 'X4': 0.12, 'X3': 0.2}
    for k, p in WING_SHIFT[z].items():
        L = dist(last(tr[k]), p)
        go(tr, k, [p], r3(PASS1 + rx[k]), **(RUNK if L > 2.3 else SLIDE if L > 0.8 else ADJ))
    # O2: catch, jab (0.5 s), middle drive, jump stop at the free-throw line extended
    M['drive'] = r3(M['catch1'] + 0.55)
    M['decide'] = go(tr, 'O2', DRIVE_PATH[1:], M['drive'], **DRIVE)
    D_ = M['decide']; u_last = (-0.7, -0.7)
    # X2 contains on the hip (same in both defences: the on-ball defender is never made worse on purpose): he trails the
    # driver half a step behind, slightly on the basket side (0.6 m behind, 0.25 m to the side), 0.1 s reaction lag
    t, pts = r3(M['drive'] + 0.1), []
    while t <= D_ + 0.6:
        a_, b_ = at(tr['O2'], t - 0.12), at(tr['O2'], t - 0.02)
        ux, uy = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(ux, uy)
        if L < 1e-4:
            ux, uy = u_last
        else:
            ux, uy = ux / L, uy / L; u_last = (ux, uy)
        px, py = uy, -ux
        if px * (RIM[0] - b_[0]) + py * (RIM[1] - b_[1]) < 0:
            px, py = -px, -py
        g = min(1.0, max(0.0, (t - M['drive'] - 0.3) / 0.7)); g = g * g * (3 - 2 * g)
        wb, ws = 0.62 * g, 0.74 - 0.46 * g          # beside him on the basket side first, then half a step behind
        pts.append([t, b_[0] + ws * px - wb * ux, b_[1] + ws * py - wb * uy])
        t = r3(t + 0.1)
    u_last = None
    p0 = last(tr['X2'])
    tr['X2'].append([r3(M['drive'] + 0.1), *p0])
    # 3-tap smoothing (no jerk), then blend from his wing spot into the hip line over 0.5 s
    for _ in range(3):
        pts = [[q[0], sum(w[1] for w in pts[max(0, i - 1):i + 2]) / len(pts[max(0, i - 1):i + 2]),
                sum(w[2] for w in pts[max(0, i - 1):i + 2]) / len(pts[max(0, i - 1):i + 2])] for i, q in enumerate(pts)]
    pts = [[q[0], r3(q[1]), r3(q[2])] for q in pts]
    for q in pts:
        f = min(1.0, (q[0] - M['drive'] - 0.1) / 0.5)
        f = f * f * (3 - 2 * f)
        tr['X2'].append([q[0], r3(p0[0] + (q[1] - p0[0]) * f), r3(p0[1] + (q[2] - p0[1]) * f)])
    if z == '2-3':
        # help: X5 steps up in front of the drive, X1 stunts from the elbow, X4 sits between the corner and the rim, X3 rim
        HELP = {'X5': ((1.55, 3.45), 0.18), 'X1': ((0.6, 5.35), 0.22), 'X4': ((4.6, 1.7), 0.3), 'X3': ((-0.35, 2.35), 0.3)}
    else:
        # help: the rover stunts at the top of the drive, the ball-side POST steps up (he is the corner defender), X3 to the
        # rim, X1 (weak wing) sinks into the lane
        HELP = {'X5': ((1.15, 5.2), 0.16), 'X4': ((2.0, 3.2), 0.2), 'X3': ((0.75, 2.2), 0.28), 'X1': ((-0.45, 4.1), 0.3)}
    for k, (p, d) in HELP.items():
        L = dist(at(tr[k], M['drive'] + d), p)
        go(tr, k, [p], r3(M['drive'] + d), **(RUNK if L > 2.0 else SLIDE))
    M['pass2'] = r3(D_ + 0.45)
    if z == '2-3':
        # the middle is closed by X5 (+ X1, X3) while X4 never left the short corner: the kick-out to the right corner meets a
        # SHORT closeout (the outside is not free: the 2-3 simply has more bodies near the rim)
        M['catch2'] = r3(M['pass2'] + 0.68)
        go(tr, 'X4', smooth([(4.6, 1.7), (5.35, 1.55), (6.0, 1.5)], 1)[1:], r3(M['pass2'] + 0.06), **CLOSE)
        go(tr, 'X5', [(1.3, 2.75)], r3(M['pass2'] + 0.3), **ADJ)
        go(tr, 'X1', [(0.9, 5.9)], r3(M['pass2'] + 0.3), **ADJ)
        go(tr, 'X3', [(0.4, 2.45)], r3(M['pass2'] + 0.35), **ADJ)
        recv, style = 'O4', 'chest'
    else:
        # the ball-side post left the corner to help: kick-out to the right corner (O4), X4 recovers late
        M['catch2'] = r3(M['pass2'] + 0.68)
        go(tr, 'X4', smooth([(2.0, 3.2), (2.45, 2.45), (3.6, 1.75), (4.9, 1.5), (5.75, 1.5)], 2)[1:], r3(M['pass2'] + 0.1), **dict(CLOSE, v=4.9, dec=5.0))
        go(tr, 'X5', [(0.65, 5.55)], r3(M['pass2'] + 0.3), **ADJ)
        go(tr, 'X3', [(1.2, 2.0)], r3(M['pass2'] + 0.3), **ADJ)
        recv, style = 'O4', 'chest'
    DUR = r3(M['catch2'] + 1.5)
    M.update({'start': 0.0, 'end': DUR})
    finish(tr, DUR)
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': PASS1, 'dribble': True},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': PASS1, 't1': M['catch1'], 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
            {'type': 'hold', 'player': 'O2', 'from': M['catch1'], 'to': M['drive']},
            {'type': 'hold', 'player': 'O2', 'from': M['drive'], 'to': D_, 'dribble': True},
            {'type': 'hold', 'player': 'O2', 'from': D_, 'to': M['pass2']},
            {'type': 'pass', 'from': 'O2', 'to': recv, 't0': M['pass2'], 't1': M['catch2'], 'style': style, 'eyes': 0.35, 'ballistic': True},
            {'type': 'hold', 'player': recv, 'from': M['catch2'], 'to': DUR}]
    act = act_static(DUR)
    act['O2'] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch1'] - 0.45), 'face': 'ball'},
                 {'type': 'catchReady', 'from': r3(M['catch1'] - 0.45), 'to': r3(M['catch1'] + 0.02), 'face': 'O1'},
                 {'type': 'face', 'from': r3(M['catch1'] + 0.05), 'to': r3(M['pass2'] - 0.3), 'face': 'rim'},
                 {'type': 'face', 'from': r3(M['pass2'] - 0.28), 'to': DUR, 'face': recv}]
    act[recv] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch2'] - 0.45), 'face': 'ball'},
                 {'type': 'catchReady', 'from': r3(M['catch2'] - 0.45), 'to': r3(M['catch2'] + 0.02), 'face': 'O2'},
                 {'type': 'face', 'from': r3(M['catch2'] + 0.05), 'to': DUR, 'face': 'rim'}]
    act['X2'] = [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}]
    rec = 'X4'
    act[rec] = [{'type': 'stance', 'from': 0.0, 'to': r3(M['pass2'] + 0.1), 'face': 'ball'},
                {'type': 'closeout', 'from': r3(M['pass2'] + 0.15), 'to': r3(M['catch2'] + 0.5), 'face': recv},
                {'type': 'stance', 'from': r3(M['catch2'] + 0.55), 'to': DUR, 'face': recv}]
    return tr, ball, act, M


# ------------------------------------------------------------------ STATES F / G / H: wing shooting threat (+ corner vs 3-2)
O3_CATCH = (-4.95, 7.05)


def wing_play(z):
    D = Z23 if z == '2-3' else Z32
    tr = base(D)
    M = {'pass1': PASS1, 'catch1': r3(PASS1 + 0.7)}
    go(tr, 'O3', [O3_CATCH], r3(PASS1 - 0.25), v=1.4, acc=5.0, dec=5.0)
    if z == '2-3':
        # the top guard must cover the wing: real closeout (burst, chop steps), the zone shifts behind him
        M['x1go'] = r3(PASS1 + 0.1)
        M['x1set'] = go(tr, 'X1', smooth([(-1.7, 6.4), (-2.9, 6.6), (-4.0, 6.75)], 1)[1:], M['x1go'], **CLOSE)
        go(tr, 'X2', [(-0.45, 5.75)], r3(PASS1 + 0.16), **RUNK)
        go(tr, 'X3', [(-3.75, 2.55)], r3(PASS1 + 0.14), **ADJ)
        go(tr, 'X5', [(-1.25, 2.7)], r3(PASS1 + 0.2), **ADJ)
        go(tr, 'X4', [(1.35, 2.55)], r3(PASS1 + 0.24), **SLIDE)
        # catch and shoot: credible window (X1 arrives as a late contest)
        M['release'] = r3(M['catch1'] + 0.55)
        M['make'] = r3(M['release'] + 1.08)
        DUR = r3(M['make'] + 1.3)
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': M['catch1'], 'to': M['release']},
                     {'type': 'shot', 'player': 'O3', 't0': M['release'], 't1': M['make'], 'make': True, 'three': True, 'contested': True}]
        act = act_static(DUR)
        act['X1'] = [{'type': 'stance', 'from': 0.0, 'to': r3(M['x1go']), 'face': 'ball'},
                     {'type': 'closeout', 'from': r3(M['x1go'] + 0.05), 'to': r3(M['release'] - 0.05), 'face': 'O3'},
                     {'type': 'contest', 'from': r3(M['release'] - 0.03), 'to': M['make'], 'face': 'O3'},
                     {'type': 'stance', 'from': r3(M['make'] + 0.05), 'to': DUR, 'face': 'ball'}]
        act['O3'] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch1'] - 0.45), 'face': 'ball'},
                     {'type': 'catchReady', 'from': r3(M['catch1'] - 0.45), 'to': r3(M['catch1'] + 0.02), 'face': 'O1'},
                     {'type': 'face', 'from': r3(M['catch1'] + 0.05), 'to': DUR, 'face': 'rim'}]
    else:
        # the wing defender is already there: he meets the catch (short closeout, hands up); X3 owns the corner
        M['x1go'] = r3(PASS1 + 0.06)
        M['x1set'] = go(tr, 'X1', [(-4.15, 6.4)], M['x1go'], v=2.4, acc=6.0, dec=6.0)
        go(tr, 'X5', [(-1.5, 5.55)], r3(PASS1 + 0.16), **SLIDE)
        go(tr, 'X2', [(1.1, 4.95)], r3(PASS1 + 0.2), **RUNK)
        go(tr, 'X3', [(-3.05, 2.05)], r3(PASS1 + 0.14), **ADJ)
        go(tr, 'X4', [(-0.35, 2.4)], r3(PASS1 + 0.18), **RUNK)
        # no clean shot: O3 swings the ball to the corner; the POST runs out to the corner (long closeout)
        M['pass2'] = r3(M['catch1'] + 0.75)
        M['catch2'] = r3(M['pass2'] + 0.62)
        go(tr, 'O5', [(-6.95, 1.35)], r3(M['pass2'] - 0.2), v=0.5, acc=2.0, dec=2.0)
        M['x3go'] = r3(M['pass2'] + 0.1)
        M['x3set'] = go(tr, 'X3', smooth([(-3.05, 2.05), (-4.6, 1.75), (-5.95, 1.5)], 1)[1:], M['x3go'], **CLOSE)
        go(tr, 'X1', [(-4.0, 5.6)], r3(M['pass2'] + 0.15), **SLIDE)
        go(tr, 'X4', [(-1.55, 2.2)], r3(M['pass2'] + 0.22), **SLIDE)
        go(tr, 'X5', [(-2.2, 4.6)], r3(M['pass2'] + 0.25), **ADJ)
        DUR = r3(M['catch2'] + 1.7)
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': M['catch1'], 'to': M['pass2']},
                     {'type': 'pass', 'from': 'O3', 'to': 'O5', 't0': M['pass2'], 't1': M['catch2'], 'style': 'chest', 'eyes': 0.35, 'ballistic': True},
                     {'type': 'hold', 'player': 'O5', 'from': M['catch2'], 'to': DUR}]
        act = act_static(DUR)
        act['X1'] = [{'type': 'stance', 'from': 0.0, 'to': r3(M['pass2'] + 0.1), 'face': 'O3'},
                     {'type': 'stance', 'from': r3(M['pass2'] + 0.15), 'to': DUR, 'face': 'ball'}]
        act['X3'] = [{'type': 'stance', 'from': 0.0, 'to': r3(M['x3go']), 'face': 'ball'},
                     {'type': 'closeout', 'from': r3(M['x3go'] + 0.05), 'to': r3(M['x3set'] + 0.2), 'face': 'O5'},
                     {'type': 'stance', 'from': r3(M['x3set'] + 0.25), 'to': DUR, 'face': 'O5'}]
        act['O3'] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch1'] - 0.45), 'face': 'ball'},
                     {'type': 'catchReady', 'from': r3(M['catch1'] - 0.45), 'to': r3(M['catch1'] + 0.02), 'face': 'O1'},
                     {'type': 'face', 'from': r3(M['catch1'] + 0.05), 'to': r3(M['pass2'] - 0.3), 'face': 'X1'},
                     {'type': 'face', 'from': r3(M['pass2'] - 0.28), 'to': DUR, 'face': 'O5'}]
        act['O5'] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch2'] - 0.45), 'face': 'ball'},
                     {'type': 'catchReady', 'from': r3(M['catch2'] - 0.45), 'to': r3(M['catch2'] + 0.02), 'face': 'O3'},
                     {'type': 'face', 'from': r3(M['catch2'] + 0.05), 'to': DUR, 'face': 'rim'}]
    M.update({'start': 0.0, 'end': DUR})
    finish(tr, DUR)
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': PASS1, 'dribble': True},
            {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': PASS1, 't1': M['catch1'], 'style': 'chest', 'eyes': 0.4, 'ballistic': True}] + ball_tail
    return tr, ball, act, M


def reorg_play(src, dst, t0=0.7, tail=3.0):
    """a NEW possession: the five defenders take their zone spots (editorial set-up, ball held at the top)"""
    tr = base(src)
    ends = []
    order = sorted(DEF, key=lambda k: dist(src[k], dst[k]))
    for i, k in enumerate(order):
        L = dist(src[k], dst[k])
        ends.append(go(tr, k, [dst[k]], r3(t0 + 0.06 * i), **(RUNK if L > 2.3 else SLIDE if L > 0.8 else ADJ)))
    M = {'go': t0, 'set': r3(max(ends))}
    DUR = r3(M['set'] + tail)
    finish(tr, DUR)
    M.update({'start': 0.0, 'end': DUR})
    return tr, [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': DUR}], act_static(DUR), M


BASE = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2,
        'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull',
        'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'calmArms': True, 'noCeiling': True,
        'screens': [], 'concept': 'zone-comparison-23-32',
        'source': 'E2A illustrative simulation (E2A_ZONE_COMPARISON_MASTER, tactical/specs/_gen-ti.py); spots from basketballforcoaches.com '
                  '2-3 / 3-2 guides and coachesclipboard.net (read 2026-12-10). Not tracking data.'}
PLAYERS = [('O1', 'O', 'Top'), ('O2', 'O', 'Right wing'), ('O3', 'O', 'Left wing'), ('O4', 'O', 'Right corner'), ('O5', 'O', 'Left corner')] + \
          [(x, 'X', 'Defender') for x in DEF]


def emit(pid, title, tr, ball, act, M, zone=None, extra=None):
    p = {'id': pid, 'title': title, 'duration': M['end'], **BASE,
         'players': [{'id': i, 'team': t, 'role': (ROLES[zone][i] if zone and i in ROLES[zone] else r)} for i, t, r in PLAYERS],
         'tracks': copy.deepcopy(tr), 'ball': ball, 'actions': act, 'marks': {k: r3(v) for k, v in M.items()}, 'claims': [],
         'notes': ['Generated by tactical/specs/_gen-ti.py; diagram coords flipped once (yaw 0 draws +x on the LEFT).'], **(extra or {})}
    if zone:
        p['zone'] = {'type': zone, 'side': 'defence', 'lines': LINES[zone], 'areas': AREAS[zone]}
    else:
        for q in p['players']:
            if q['team'] == 'X':
                q['guards'] = 'O' + q['id'][1]
    for w in p['tracks'].values():
        for k in w:
            k[1] = r3(-k[1])
    for a in p['actions'].values():
        for x in a:
            x['to'] = min(x['to'], M['end'])
    json.dump(p, open(os.path.join(PLAYS, pid + '.json'), 'w'), indent=1, ensure_ascii=False)
    return p


def snap(tr, t):
    return {k: [r3(-at(tr[k], t)[0]), r3(at(tr[k], t)[1])] for k in IDS}


def main():
    os.makedirs(OUTD, exist_ok=True)
    P, S = {}, {}
    tr, b, a, M = form_play(Z23); P['form23'] = (tr, M); emit('ti-form23', 'TI state B: the 2-3 (life, ball at the top)', tr, b, a, M, '2-3')
    tr, b, a, M = form_play(Z32); P['form32'] = (tr, M); emit('ti-form32', 'TI state C: the 3-2 (life, ball at the top)', tr, b, a, M, '3-2')
    tr, b, a, M = morph_play(); P['morph'] = (tr, M)
    emit('ti-morph', 'TI state I: 2-3 -> 3-2 formation change (X5 up, the other four adjust; ball held at the top)', tr, b, a, M, '3-2',
         {'morph': {'from': '2-3', 'to': '3-2', 'protagonist': 'X5', 'go': M['go'], 'set': M['set']}})
    tr, b, a, M = reorg_play(M2M, Z23); P['reorg23'] = (tr, M)
    emit('ti-reorg23', 'TI: new possession, the five defenders set up a 2-3 (from man-to-man spots)', tr, b, a, M, '2-3')
    tr, b, a, M = m2m_play(); P['m2m'] = (tr, M)
    emit('ti-m2m', 'TI state M: man-to-man, O2 beats his man baseline, help late, layup (version B problem)', tr, b, a, M)
    tr2, b2, a2, M2 = mirror(tr, b, a, M)
    emit('ti-m2m2', 'TI state M (second possession, other side): O3 baseline drive, layup', tr2, b2, a2, M2)
    for z, k in (('2-3', 'drive23'), ('3-2', 'drive32')):
        tr, b, a, M = drive_play(z); P[k] = (tr, M)
        emit('ti-' + k, f'TI state {"D" if z == "2-3" else "E"}: rim attack (middle drive from the right wing) vs the {z}', tr, b, a, M, z)
    for z, k in (('2-3', 'wing23'), ('3-2', 'wing32')):
        tr, b, a, M = wing_play(z); P[k] = (tr, M)
        emit('ti-' + k, f'TI state {"F" if z == "2-3" else "G+H"}: wing shooting threat vs the {z}' + (' (+ corner threat)' if z == '3-2' else ''),
             tr, b, a, M, z)
    # shared offence checks
    for x, y, tkey in (('drive23', 'drive32', 'decide'), ('wing23', 'wing32', 'catch1')):
        (ta, Ma), (tb, Mb) = P[x], P[y]
        tmax = min(Ma[tkey], Mb[tkey]) + (0.3 if tkey == 'catch1' else 0)
        assert abs(Ma[tkey] - Mb[tkey]) < 1e-6, (x, y, tkey)
        for k in OFF:
            for i in range(int(tmax / 0.05) + 1):
                pa, pb = at(ta[k], i * 0.05), at(tb[k], i * 0.05)
                assert dist(pa, pb) < 1e-3, ('offence differs', x, y, k, i * 0.05)
    trm, Mm = P['morph']
    trd23, Md23 = P['drive23']; trd32, Md32 = P['drive32']; trw23, Mw23 = P['wing23']; trw32, Mw32 = P['wing32']; trp, Mp = P['m2m']
    resp23 = {'X1': 'top left + left wing until the forward bumps', 'X2': 'top right + right wing', 'X3': 'left block, left short corner / corner',
              'X4': 'right block, right short corner / corner', 'X5': 'middle of the key, rim, low post'}
    resp32 = {'X1': 'left wing (deny), help inside on the weak side', 'X2': 'right wing (deny)', 'X3': 'left block AND left corner',
              'X4': 'right block AND right corner', 'X5': 'high post / free-throw line (top of the key NOT pressured)'}
    states = {
        'A': {'name': 'Neutral offensive formation (1-2-2, five out)', 'positions': {k: [r3(-OS[k][0]), OS[k][1]] for k in OFF}, 'ball': 'O1 (top)'},
        'B': {'name': '2-3 defensive formation', 'play': 'ti-form23', 't': 0.0, 'positions': snap(P['form23'][0], 0.0), 'lines': LINES['2-3'],
              'responsibilities': resp23, 'ball': 'O1 (top)', 'camera': 'see episodes/ti/docs/CAMERAS.md'},
        'C': {'name': '3-2 defensive formation', 'play': 'ti-form32', 't': 0.0, 'positions': snap(P['form32'][0], 0.0), 'lines': LINES['3-2'],
              'responsibilities': resp32, 'ball': 'O1 (top, not pressured: 3-2, not 1-2-2)'},
        'D': {'name': 'Rim attack vs 2-3', 'play': 'ti-drive23', 't': Md23['decide'], 'positions': snap(trd23, Md23['decide']),
              'ball': 'O2 (jump stop after the middle drive)', 'outcome': 'X5 steps up in front of the drive, X4 stays home -> kick-out to the corner meets a short closeout'},
        'E': {'name': 'Rim attack vs 3-2', 'play': 'ti-drive32', 't': Md32['decide'], 'positions': snap(trd32, Md32['decide']),
              'ball': 'O2 (jump stop)', 'outcome': 'the ball-side post helps -> kick-out to the right corner, late closeout'},
        'F': {'name': 'Wing shooting threat vs 2-3', 'play': 'ti-wing23', 't': Mw23['catch1'], 'positions': snap(trw23, Mw23['catch1']),
              'ball': 'O3 (catch on the left wing)', 'outcome': 'top guard closes out from the elbow: late contest, shot'},
        'G': {'name': 'Wing shooting threat vs 3-2', 'play': 'ti-wing32', 't': Mw32['catch1'], 'positions': snap(trw32, Mw32['catch1']),
              'ball': 'O3 (catch on the left wing)', 'outcome': 'wing defender meets the catch: no clean shot'},
        'H': {'name': 'Corner threat vs 3-2', 'play': 'ti-wing32', 't': Mw32['catch2'], 'positions': snap(trw32, Mw32['catch2']),
              'ball': 'O5 (catch in the left corner)', 'outcome': 'the left post runs out from the block (long closeout)'},
        'I': {'name': '2-3 -> 3-2 transformation', 'play': 'ti-morph', 't0': Mm['go'], 't1': Mm['set'], 'from': snap(trm, 0.0), 'to': snap(trm, Mm['set']),
              'protagonist': 'X5 (middle of the key -> free-throw line)'},
        'M': {'name': 'Man-to-man problem (version B)', 'play': 'ti-m2m', 't': 0.0, 'positions': snap(trp, 0.0), 'ball': 'O2 (already past X2)'},
    }
    json.dump({'id': 'TI_STATES', 'engine_frame': 'x flipped (yaw 0: +x drawn on the LEFT), y = m from the baseline, rim (0, 1.575)',
               'velocities': 'derivable from the play tracks (tactical/plays/ti-*.json) at the given t; every formation state is set (zero velocity)',
               'orientation': 'defenders face the ball (stance) unless the play action says closeout/contest; attackers face the ball or the rim',
               'states': states}, open(os.path.join(OUTD, 'TI_STATES.json'), 'w'), indent=1)
    for k, (t, M) in P.items():
        print(k, {a: v for a, v in M.items() if a not in ('start',)})


if __name__ == '__main__':
    main()
