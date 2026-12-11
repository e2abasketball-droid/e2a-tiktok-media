#!/usr/bin/env python3
"""E2A BOX SCREEN-THE-SCREENER ("THE SCREENER BECOMES THE SCORER") - owner brief 2026-12-11 15:42Z.

Reconstruction of the reference (WhatsApp 2026-12-11 16.21.53: pro game footage on top + coach diagram below; source/club never
named on screen). Analysis in tactical/episodes/bsts/docs/01_REFERENCE_ANALYSIS.md. Our descriptive name only (no official name).

Diagram coordinates: x lateral, NEGATIVE = picture LEFT (basket at the TOP), y = metres from the baseline; rim (0, 1.575).
The engine (orbit yaw 0) draws +x on the LEFT, so x is flipped ONCE at the end (same convention as _gen-zb212.py).

Identities (reference diagram, fixed): BOX = O4 low left, O2 low right, O5 left elbow, O3 right elbow; O1 ball, right slot.
Man-to-man (reference footage): X1-O1, X2-O2, X3-O3, X4-O4, X5-O5. No switch (none in the reference); every chase is the
reusable E2A Compact Screen Recovery agent (specs/screen_recovery.py): perception delay, real contact delay, compact path.
  1 CROSS SCREENS (two lines): low  O2 screens X4 -> O4 crosses the lane and curls to the RIGHT wing
                               high O5 screens X3 -> O3 crosses the FT line to the LEFT wing
  2 WING ENTRY + HANDOFF: O1 -> O4 (wing), O4 one dribble back toward O1, HANDOFF to O1 (diagram handoff symbol), O1 to the wing
  3 CLEAR: O4 cuts to the opposite (left) slot off O5's second screen (O5 has slid to the right slot); O3 lifts to the left corner
  4 SCREEN THE SCREENER: O2 runs up the right lane line and sets a BACK screen on X5 (blind side, >= 1 step); X5's eyes are on
    O4 (he helped on the clear-out) -> O5 cuts straight to the rim off O2's shoulder; O2 pops to the top (X2 stays with him)
  5 LOB from O1 (right wing) over the top, catch at the right block, finish at the rim (layup: the engine has no dunk and the
    reference resolution does not prove a dunk); weak-side help X3 rotates late and contests.
  python3 tactical/specs/_gen-bsts.py -> tactical/plays/bsts.json + episodes/bsts/STS_DECISION_STATE.json
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import screen_recovery as SR  # noqa: E402
import def_recovery as DR  # noqa: E402

PLAYS = os.path.join(HERE, '..', 'plays')
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)
IDS = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.1, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile; keyframes every ~step s"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:
        vp = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        v = vp; da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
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
    out = [[r3(t0 + T * i / n), *[r3(c) for c in p_at(min(L, s_at(T * i / n)))]] for i in range(n + 1)]
    return out, r3(t0 + T)


def dur_of(pts, **kw):
    return run(pts, 0.0, **kw)[1]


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


def hold(w, t, p=None):
    p = p or w[-1][1:3]
    return w + [[r3(t), r3(p[0]), r3(p[1])]]


def upto(w, t):
    """track truncated at t (with the interpolated point at t)"""
    out = [k for k in w if k[0] < t - 1e-6]
    p = at(w, t)
    return out + [[r3(t), r3(p[0]), r3(p[1])]]


def chain(w, seg):
    """append a run() segment that starts at seg[0][0] (track is cut there first)"""
    return upto(w, seg[0][0]) + seg[1:]


def soften(w, t0, t1, passes=3):
    """[1/4, 1/2, 1/4] filter on the keyframes inside [t0, t1] (contact absorbed over ~0.1-0.2 s instead of one step)"""
    w = [list(k) for k in w]
    idx = [i for i, k in enumerate(w) if t0 <= k[0] <= t1 and 0 < i < len(w) - 1]
    for _ in range(passes):
        nw = [list(k) for k in w]
        for i in idx:
            nw[i][1] = r3(0.25 * w[i - 1][1] + 0.5 * w[i][1] + 0.25 * w[i + 1][1]); nw[i][2] = r3(0.25 * w[i - 1][2] + 0.5 * w[i][2] + 0.25 * w[i + 1][2])
        w = nw
    return w


def tclose(w, p, t0=0.0, t1=99.0):
    """time at which track w passes closest to point p (0.01 s scan)"""
    return min((t0 + i * 0.01 for i in range(int((t1 - t0) / 0.01) + 1)), key=lambda t: dist(at(w, t), p))


def fight(w, t_bump, start, bump, around, chase, v_app=4.0, v_fight=2.4, v_chase=5.8, react_t=0.0):
    """E2A FIGHT-THROUGH (scripted, compact): approach the screener (arrive with ~1 m/s at the BUMP point = centre distance
    ~0.62 m), go round the body on the chosen side at v_fight (feet keep moving, ~0.25-0.35 s), re-accelerate (<= 7 m/s^2)
    on the pursuit path. Returns (track, t_bump_real, t_free). The path never enters the screener's body circle."""
    _w, da = run([start, bump], 0.0, v=v_app, acc=6.0, dec=6.0, v1=1.0)
    t0 = r3(max(react_t, t_bump - da))
    a_, tb = run([start, bump], t0, v=v_app, acc=6.0, dec=6.0, v1=1.0)
    f_, tf = run([bump] + around, tb, v=v_fight, acc=7.0, dec=4.0, v0=1.0, v1=v_fight * 0.9)
    c_, te = run(smooth([around[-1]] + chase, 1), tf, v=v_chase, acc=7.0, dec=6.0, v0=v_fight * 0.9)
    out = upto(w, t0) + a_[1:] + f_[1:] + c_[1:]
    return soften(out, r3(tb - 0.3), r3(tf + 0.3)), tb, tf, te


def sim(chased, screener, x_from, t0, t1, t_go, t_set, **kw):
    kw.setdefault('nav_on', 0.3)
    soft = kw.pop('soft', 4)
    out, rep = SR.simulate(chased, screener, x_from, t0, t1, t_go, t_set, **kw)
    # contact softening: two passes of a [1/4, 1/2, 1/4] filter on the 0.05 s keyframes (the hard body constraint of the
    # agent stops the velocity in one 1/120 s step; real bodies absorb a collision over ~0.1 s). Ends are kept.
    for _ in range(soft):
        out = [out[0]] + [[m[0], 0.25 * a[1] + 0.5 * m[1] + 0.25 * c[1], 0.25 * a[2] + 0.5 * m[2] + 0.25 * c[2]] for a, m, c in zip(out, out[1:], out[2:])] + [out[-1]]
    return [[r3(a), r3(b), r3(c)] for a, b, c in out], rep


# ------------------------------------------------------------------ starting spots (diagram coords) = BOX + O1 right slot
S0 = {'O1': (3.55, 9.45), 'O2': (2.55, 2.15), 'O4': (-2.55, 2.15), 'O5': (-2.55, 5.85), 'O3': (2.55, 5.85),
      'X1': (2.75, 8.4), 'X2': (1.75, 1.95), 'X4': (-1.6, 2.35), 'X5': (-1.65, 5.15), 'X3': (2.05, 5.15)}
SCR1 = (0.55, 2.25)        # O2 cross screen (low line), screen faces the LEFT (X4 comes from there)
SCR2 = (-0.35, 6.0)        # O5 cross screen (FT line), faces the RIGHT (X3 comes from there)
WING = (5.45, 6.95)        # O4 catch (right wing, outside the arc)
SLOT_R = (2.15, 7.75)      # O5 after screen 1 (right slot): screener for O4's clear-out and the STS target
HO = (4.85, 8.05)          # handoff spot
O1_WING = (5.35, 6.2)      # O1 after the handoff: right wing, lob spot
BS = (1.35, 5.95)          # O2 back screen (blind, on X5's rim side)
CATCH5 = (1.05, 2.75)      # O5 catch point (right block, close to the rim)
T, tr, rep = {}, {}, {}

# ---- PHASE 0: box set, O1 live dribble (0.0-0.5)
O1_P0 = (3.1, 9.55)   # V3: O1 sizes X1 up and settles at the top-right slot (pass to the wing ~2.7 m, not 1.9 m)
tr['O1'] = [[0.0, *S0['O1']], [0.5, 3.6, 9.3], [1.3, 3.85, 9.1], [2.1, 3.6, 9.3], [2.9, *O1_P0]]   # live dribble, sizes up X1
for k in ('O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'):
    tr[k] = [[0.0, *S0[k]]]
tr['X1'] = [[0.0, *S0['X1']], [0.5, 2.85, 8.3], [1.45, 3.1, 8.12], [2.25, 2.95, 8.3], [3.05, 2.5, 8.6]]   # stance slides with the ball

# ---- PHASE 1a LOW CROSS SCREEN: O2 -> SCR1 (set >= 0.3 s before contact), O4 crosses and curls to the right wing
o2a, T['scr1Set'] = run([S0['O2'], (1.6, 2.3), SCR1], 0.3, v=3.4, acc=6.0, dec=6.0)
tr['O2'] = hold([[0.0, *S0['O2']]], 0.3) + o2a[1:]
JAB4 = (-2.8, 1.8)   # V2: set-up jab toward the baseline while O2 arrives, the cut starts only once the screen is SET
_j4, _ = run([S0['O4'], JAB4], 0.75, v=1.6, acc=4.0, dec=4.0)
tr['O4'] = [[0.0, *S0['O4']]] + _j4
HO3 = (5.3, 7.6)     # V3 STATIONARY HAND-OFF spot = O4's catch spot (high right wing, outside the arc)
O4_PATH = smooth([JAB4, (-1.75, 2.4), (-0.6, 2.95), (0.55, 3.15), (1.9, 3.4), (3.3, 4.3), (4.45, 5.5), (5.15, 6.35), (5.35, 7.0), HO3], 2)
T['o4go'] = r3(max(T['scr1Set'] + 0.08, _j4[-1][0] + 0.05))
o4a, T['o4wing'] = run(O4_PATH, T['o4go'], v=5.2, acc=6.0, dec=5.5)
tr['O4'] = hold(tr['O4'], T['o4go']) + o4a[1:]
# X4 chases O4 through O2's screen (compact recovery agent: contact delay, never through the body)
_tp = tclose(tr['O4'], SCR1, T['o4go'], T['o4wing'])
# X4 first gives ground on the baseline side as O4 starts (stays between him and the rim), then chases into O2's screen
X4_PRE = (-1.3, 1.95)
_da = dur_of([X4_PRE, (-0.07, 2.4)], v=4.2, acc=6.0, dec=6.0, v1=1.0)
_t4 = r3(max(T['o4go'] + 0.05, _tp + 0.3 - _da - dur_of([S0['X4'], X4_PRE], v=2.2, acc=5.0, dec=5.0, v1=0.8)))   # V2: no stop between the two
x4p, T['x4pre'] = run([S0['X4'], X4_PRE], _t4, v=2.2, acc=5.0, dec=5.0, v1=0.8)
tr['X4'] = hold([[0.0, *S0['X4']]], _t4) + x4p[1:]
tr['X4'], T['scr1Hit'], T['x4free1'], T['x4end1'] = fight(tr['X4'], r3(_tp + 0.3), X4_PRE, (-0.07, 2.4),
                                              [(0.28, 2.84), (0.82, 2.86)], [(2.2, 3.45), (3.4, 4.45), (4.3, 5.6), (4.75, 6.35)], v_app=4.2, v_fight=2.6, v_chase=6.3,
                                              react_t=T['x4pre'])
rep['X4_scr1'] = {'contact': T['scr1Hit'], 'free': T['x4free1']}
# X2: inside O2 while he steps across, opens/bumps O4 as he comes off (help), then back to O2 (no switch)
x2a, _ = run([S0['X2'], (1.35, 1.68), (0.8, 1.55)], 0.4, v=3.0, acc=4.5, dec=4.5)
tr['X2'] = hold([[0.0, *S0['X2']]], 0.4) + x2a[1:]
x2b, T['x2show'] = run([tr['X2'][-1][1:3], (1.55, 2.55)], r3(T['scr1Hit'] + 0.05), v=2.6, acc=6.0, dec=6.5)
x2c, _ = run([(1.55, 2.55), (0.85, 1.75)], r3(T['x2show'] + 0.25), v=2.6, acc=6.0, dec=6.0)
tr['X2'] = chain(tr['X2'], x2b) + hold([], r3(T['x2show'] + 0.25), (1.55, 2.55)) + x2c[1:]

# ---- PHASE 1b HIGH CROSS SCREEN (starts ~0.35 s later: the low action is read first): O5 -> SCR2, O3 to the left wing
o5a, T['scr2Set'] = run([S0['O5'], (-1.4, 5.95), SCR2], 0.85, v=3.2, acc=6.0, dec=6.0)
tr['O5'] = hold(tr['O5'], 0.85) + o5a[1:]
JAB3 = (2.85, 5.5)
_j3, _ = run([S0['O3'], JAB3], r3(T['scr2Set'] - 0.55), v=1.6, acc=4.0, dec=4.0)
tr['O3'] = [[0.0, *S0['O3']]] + _j3
O3_PATH = smooth([JAB3, (1.7, 6.35), (0.3, 6.75), (-1.2, 6.85), (-2.9, 6.85), (-4.4, 6.55), (-5.55, 6.05)], 2)
T['o3go'] = r3(max(T['scr2Set'] + 0.08, _j3[-1][0] + 0.05))
o3a, T['o3wing'] = run(O3_PATH, T['o3go'], v=5.0, acc=6.0, dec=6.0)
tr['O3'] = hold(tr['O3'], T['o3go']) + o3a[1:]
# X3 chases O3 into O5's screen (scripted: the agent got pinned behind the body when the cutter crossed ABOVE the screen):
# reacts late, meets O5's chest (contact ~0.6 m centre to centre), fights over the TOP side for ~0.3 s with moving feet,
# then sprints to his man on the left wing (gap ~1 m on the rim side)
BUMP3 = (0.2, 5.75)
x3a, T['scr2Hit'] = run([S0['X3'], (1.05, 5.55), BUMP3], r3(T['o3go'] + 0.2), v=4.2, acc=6.5, dec=6.0, v1=1.0)
x3f, T['x3free'] = run([BUMP3, (0.33, 6.1), (0.0, 6.48), (-0.35, 6.6)], T['scr2Hit'], v=2.8, acc=7.0, dec=4.0, v0=1.0, v1=2.6)
x3g, _ = run(smooth([(-0.35, 6.6), (-1.8, 6.5), (-3.4, 6.0), (-4.55, 5.55)], 1), T['x3free'], v=5.8, acc=7.0, dec=6.0, v0=2.6)
tr['X3'] = hold([[0.0, *S0['X3']]], r3(T['o3go'] + 0.2)) + x3a[1:] + x3f[1:] + x3g[1:]
tr['X3'] = soften(tr['X3'], r3(T['scr2Hit'] - 0.3), r3(T['x3free'] + 0.3))
rep['X3_scr2'] = {'contact': T['scr2Hit'], 'free': T['x3free'], 'min_scr': round(min(dist(at(tr['X3'], t / 100), SCR2) for t in range(int(T['o3go'] * 100), int(T['x3free'] * 100))), 3)}
# X5: opens to O3's cut (help step) then back toward O5
x5a, T['x5show'] = run([S0['X5'], (-0.95, 5.45)], r3(T['o3go'] + 0.1), v=2.2, acc=5.0, dec=6.0)
tr['X5'] = hold(tr['X5'], r3(T['o3go'] + 0.1)) + x5a[1:]

# ---- O5 slides from the screen to the right slot (re-screen for the clear-out), X5 follows (between O5 and the rim)
T['o5slide'] = r3(T['scr2Hit'] + 0.6)
o5b, T['o5slot'] = run(smooth([SCR2, (0.6, 6.55), (1.55, 7.25), SLOT_R], 1), T['o5slide'], v=3.0, acc=5.0, dec=4.5)
tr['O5'] = chain(hold(tr['O5'], T['o5slide'], SCR2), o5b)
X5_SLOT = (1.55, 6.95)
x5b, _ = run(smooth([tr['X5'][-1][1:3], (-0.25, 5.25), (0.85, 5.85), X5_SLOT], 1), r3(T['o5slide'] + 0.15), v=3.0, acc=5.0, dec=5.0)
tr['X5'] = chain(hold(tr['X5'], r3(T['o5slide'] + 0.15)), x5b)

STS_DELAY = 1.6   # V2 edit timing: the back screen comes once the clear-out is done and O1 has re-set (was 0.1)
# ---- PHASE 2 WING ENTRY + E2A HANDOFF SYSTEM V2 (owner brief V2 sec. 2-11)
# V1 root cause (engine dump): hand-off spot 1.9 m from the lob spot + dec 4.0 -> O1 decelerated from the first step
# (3.1 -> 0 m/s in 0.85 s), then stood still dribbling 1.4 s; the edit slowed that exit to 0.33x. V2: O4 brings the ball
# 2 dribbles UP to a higher hand-off spot, O1 drifts away after the pass and comes back with intent (APPROACH), takes it
# on the move (~2.9 m/s, ONE ball, hand to hand), first dribble at once, EXPLOSIVE EXIT downhill (accelerates to ~4.7 m/s),
# 2-3 dribbles, sporty two-step stop at the wing (DECELERATION), picks the ball up = pass-ready (no re-dribble).
HO = HO3                   # V3: the hand-off happens WHERE O4 CAUGHT the ball (STATIONARY_HANDOFF_HOLDER)
O1_WING = (6.15, 5.45)     # V3 O1 stop spot (right wing, outside the arc) = lob spot, ~2.9 m of exit after the hand-off
# V3 FIRST PASS (Target-Aware Passing): O4 catches as he plants (his last cut step = the stop), O1 gathers the dribble
# 0.45 s before (chest), squares up to O4 and steps INTO the pass (0.3 m toward the receiver, release on the step).
T['catch1'] = r3(T['o4wing'] + 0.02); T['pass1'] = r3(T['catch1'] - 0.42)
T['gather1'] = r3(T['pass1'] - 0.45)
_u = (HO[0] - O1_P0[0], HO[1] - O1_P0[1]); _n = math.hypot(*_u); _u = (_u[0] / _n, _u[1] / _n)
STEP1 = (r3(O1_P0[0] + 0.3 * _u[0]), r3(O1_P0[1] + 0.3 * _u[1]))
_st, T['step1'] = run([O1_P0, STEP1], r3(T['pass1'] - 0.2), v=1.4, acc=6.0, dec=6.0)
tr['O1'] = hold([k for k in tr['O1'] if k[0] < T['gather1'] - 0.1], r3(T['pass1'] - 0.2), O1_P0) + _st[1:]
# O4: STATIONARY from the catch until the transfer is complete (no waypoint after the catch: he cannot travel)
tr['O4'] = hold(tr['O4'], r3(T['catch1'] + 0.01), HO)
# X4 guards the hand-off man: between O4 and the rim, then sags one step inside (help on O1's drive, room for X1)
X4_HO = (4.25, 6.5)  
_tx4 = r3(max(T['catch1'] + 0.1, T['x4end1'] + 0.02))
x4g, _ = run(smooth([at(tr['X4'], _tx4), (4.7, 6.5), X4_HO], 1), _tx4, v=2.6, acc=5.0, dec=5.0)
tr['X4'] = chain(tr['X4'], x4g)
T['o4ho'] = T['catch1']
# O1 path (V3): follow-through, then he FOLLOWS HIS PASS straight into the hand-off (no drift away): APPROACH with
# intent -> receive on O4's top side -> EXIT downhill -> stop. O4 does not move: the hand-off time comes from O1's run.
O1_PATH = smooth([STEP1, (4.3, 9.15), (5.25, 8.75), (5.95, 8.15), (6.35, 7.2), (6.4, 6.2), O1_WING], 2)
_ir = min(range(len(O1_PATH)), key=lambda i: dist(O1_PATH[i], HO))      # closest point to the hand-off man = receive point
APPROACH, EXIT = O1_PATH[:_ir + 1], O1_PATH[_ir:]
T['ho_dist'] = r3(dist(O1_PATH[_ir], HO))
V_RCV = 2.3
_ts = r3(T['pass1'] + 0.45)                                           # follow-through 0.45 s, then he goes
o1ap, T['o1rcv'] = run(APPROACH, _ts, v=3.2, acc=4.0, dec=3.0, v0=0.0, v1=V_RCV)
T['hoT0'] = r3(T['o1rcv'] - 0.1)       # O4 has received, established and WAITED; transfer as O1 arrives
T['hoT1'] = r3(T['hoT0'] + 0.2)
o1ex, T['o1stop'] = run(EXIT, T['o1rcv'], v=5.0, acc=5.8, dec=6.5, v0=V_RCV, v1=0.0, step=0.05)
tr['O1'] = hold(tr['O1'], _ts) + o1ap[1:] + o1ex[1:]
# speed profile of the exit (for the report / validator)
T['o1peak'] = r3(max((dist(a_[1:3], b_[1:3]) / max(1e-6, b_[0] - a_[0]), a_[0]) for a_, b_ in zip(o1ex, o1ex[1:]))[0])
# X1 (pre-hand-off part): jumps to the ball side on the pass (V1 code kept until the recovery agent takes over)
x1a, T['x1jump'] = run(smooth([tr['X1'][-1][1:3], (3.5, 8.5), (3.6, 8.45)], 2), r3(T['pass1'] + 0.1), v=2.6, acc=5.0, dec=5.0)
tr['X1'] = hold(tr['X1'], r3(T['pass1'] + 0.1)) + x1a[1:]


# ---- PHASE 3 CLEAR THE STRONG SIDE: O4 cuts to the left slot over O5's screen; O3 lifts to the left corner
T['o4clear'] = r3(T['hoT1'] + 0.12)
O4_CLR = smooth([HO, (4.5, 8.35), (3.2, 8.85), (2.1, 8.95), (1.0, 8.9), (-0.6, 8.8), (-2.6, 8.45), (-4.45, 7.75)], 2)
o4c, T['o4slot'] = run(O4_CLR, T['o4clear'], v=4.9, acc=6.0, dec=6.0)
tr['O4'] = chain(hold(tr['O4'], T['o4clear'], HO), o4c)

T['scr3Set'] = r3(T['o5slot'] + 0.05)
# X4: guards O4 at the wing (inside), shows on O1 at the handoff for a beat, then chases O4 over O5's screen
_tp = tclose(tr['O4'], SLOT_R, T['o4clear'], T['o4slot'])
tr['X4'], T['scr3Hit'], T['x4free3'], _ = fight(tr['X4'], r3(_tp + 0.12), at(tr['X4'], r3(T['o4clear'] + 0.1)), (2.62, 8.15),
                                              [(2.2, 8.42), (1.6, 8.25)], [(-0.5, 8.3), (-2.5, 7.75), (-3.6, 7.1)], react_t=r3(T['o4clear'] + 0.1))
rep['X4_scr3'] = {'contact': T['scr3Hit'], 'free': T['x4free3']}
# (V2) X1 is computed after X4 / O4 / O5 are final (Defensive Recovery V3 needs their real tracks as obstacles)
# O3: left wing -> left corner (keeps X3 busy, empties the left block for the help question)
O3_CORNER = (-6.75, 1.25)
o3b, T['o3corner'] = run(smooth([tr['O3'][-1][1:3], (-6.35, 4.9), (-6.75, 3.0), O3_CORNER], 1), r3(T['hoT0'] + 0.1), v=4.2, acc=5.0, dec=5.0)
tr['O3'] = chain(hold(tr['O3'], r3(T['hoT0'] + 0.1)), o3b)
# X3 follows O3 down but stays in the gap (weak-side help, one pass away from the corner, sees ball and man)
X3_HELP = (-4.35, 2.55)
x3b, _ = run(smooth([at(tr['X3'], r3(T['hoT0'] + 0.25)), (-4.95, 4.6), X3_HELP], 3), r3(T['hoT0'] + 0.25), v=3.6, acc=5.0, dec=5.0)
tr['X3'] = chain(tr['X3'], x3b)

# ---- PHASE 4 SCREEN THE SCREENER: O2 sprints up the right lane line and sets a BLIND back screen on X5
# X5 helps on O4's clear-out (eyes on O4 / the ball) -> he does not see O2 arriving behind him
X5_HELP = (1.05, 7.15)   # V2: one step further toward the ball-side help (eyes on O4 / ball, back to the screen)
x5c, T['x5help'] = run([tr['X5'][-1][1:3], X5_HELP], r3(T['o4clear'] + 0.15), v=2.2, acc=5.0, dec=5.0)
tr['X5'] = chain(hold(tr['X5'], r3(T['o4clear'] + 0.15)), x5c)
O2_UP = smooth([SCR1, (1.15, 3.1), (1.45, 4.4), (1.45, 5.4), BS], 1)
T['bsSet'] = r3(T['scr3Hit'] + STS_DELAY)   # V2: O2 waits for the clear-out to finish (reads), then sprints up
_d = dur_of(O2_UP, v=4.4, acc=6.0, dec=5.0)
o2b, _ = run(O2_UP, r3(T['bsSet'] - _d), v=4.4, acc=6.0, dec=5.0)
tr['O2'] = chain(hold(tr['O2'], o2b[0][0], SCR1), o2b)
# X2 follows O2 up on his INSIDE (lane side), one step behind: he has to choose between the screener and the cutter
x2d, _ = run(smooth([tr['X2'][-1][1:3], (0.85, 3.1), (0.85, 4.4), (0.8, 5.2), (0.72, 5.5)], 1), r3(o2b[0][0] + 0.18), v=4.2, acc=6.0, dec=5.0)
tr['X2'] = chain(hold(tr['X2'], r3(o2b[0][0] + 0.18)), x2d)
# O5: screen for O4 done -> turns and cuts off O2's shoulder straight to the rim
T['o5cut'] = r3(max(T['bsSet'] + 0.55, T['scr3Hit'] + 0.4))   # V2: cut only once the back screen is SET (>= 1 step)
O5_CUT = smooth([SLOT_R, (2.3, 6.9), (2.1, 5.6), (1.7, 4.3), (1.2, 3.2), CATCH5], 1)
o5c, T['o5rim'] = run(O5_CUT, T['o5cut'], v=5.6, acc=7.0, dec=5.5, v1=1.6)
tr['O5'] = chain(hold(tr['O5'], T['o5cut'], SLOT_R), o5c)
# X5 caught by the back screen: compact recovery agent chasing O5 (screener O2)
_tp = tclose(tr['O5'], BS, T['o5cut'], T['o5rim'])
tr['X5'], T['bsHit'], T['x5free'], _ = fight(tr['X5'], r3(T['o5cut'] + 0.55), X5_HELP, (1.45, 6.57),
                                             [(1.95, 6.38), (2.05, 5.85)], [(1.85, 4.6), (1.5, 3.55), (1.2, 3.05)], v_chase=6.0, react_t=r3(T['o5cut'] + 0.12), v_app=4.5)
rep['X5_bs'] = {'contact': T['bsHit'], 'free': T['x5free']}
# O2 pops to the top after the contact (second threat), X2 stays with him (opens to O5 for one step = late switch call)
T['o2pop'] = r3(T['bsHit'] + 0.35)
o2c, T['o2top'] = run(smooth([BS, (1.1, 6.9), (0.55, 8.15)], 1), T['o2pop'], v=3.6, acc=5.5, dec=5.0)
tr['O2'] = chain(hold(tr['O2'], T['o2pop'], BS), o2c)
x2e, T['x2late'] = run([tr['X2'][-1][1:3], (1.0, 5.0)], r3(T['o5cut'] + 0.2), v=2.0, acc=6.0, dec=6.0)
tr['X2'] = chain(hold(tr['X2'], r3(T['o5cut'] + 0.2)), x2e)
x2f, _ = run([(1.0, 5.0), (0.45, 6.2), (0.3, 7.35)], r3(T['o2pop'] + 0.1), v=3.4, acc=5.5, dec=5.0)
tr['X2'] = chain(hold(tr['X2'], r3(T['o2pop'] + 0.1), (1.0, 5.0)), x2f)

# ---- PHASE 5 THE LOB: O1 reads the cut at the window and throws over the top, catch at the block, layup
_t_past = next(t / 100 for t in range(int(T['o5cut'] * 100), int(T['o5rim'] * 100)) if at(tr['O5'], t / 100)[1] < BS[1] - 0.2)
T['window'] = r3(max(T['bsHit'] + 0.1, _t_past))   # the window exists from here: O5 past the screen, X5 behind, rim side empty
T['lob'] = r3(T['window'] + 0.08)
T['catch5'] = r3(max(T['o5rim'] + 0.02, T['lob'] + 0.82))
LOB_ARC = 3.9
GA = r3(T['catch5'] + 0.06); TK = r3(GA + 0.24); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.42); LAND = r3(TK + 2 * AIR_UP)
DUR = r3(MAKE + 1.6)
# (V2) after landing O5 steps AWAY from the rim to the right (the made ball drops through the net and bounces under it:
# V1 had O5 standing under the net, the ball touched his head and thigh after the score)
tr['O5'] = hold(tr['O5'], GA, (0.95, 2.6)) + [[TK, 0.72, 2.28], [r3(TK + AIR_UP), 0.6, 2.05], [LAND, 0.58, 2.0],
                                             [r3(LAND + 0.8), 0.63, 2.05]]
_o5w, _ = run([(0.63, 2.05), (1.12, 2.36)], r3(LAND + 0.8), v=1.3, acc=3.0, dec=3.0)
tr['O5'] = tr['O5'] + _o5w[1:]
assert T['o1stop'] <= T['lob'] - 0.35, ('O1 not pass-ready before the lob', T['o1stop'], T['lob'])
# O1 pass-ready at the wing (ball picked up = triple threat), then the REAL WINDOW (brief V2 sec. 18): X1 is now on the
# inside shoulder at ~1 m, a lob straight over him would go through his hands. O1 rips a JAB (drive fake) at the rim,
# X1 respects the drive with a drop step (Defensive Recovery V3 gap_fn), O1 recovers his feet and throws over the top.
_u = (RIM[0] - O1_WING[0], RIM[1] - O1_WING[1]); _n = math.hypot(*_u); _u = (_u[0] / _n, _u[1] / _n)
# (V2) after the stop O1 keeps his LIVE dribble (never picked up yet), reads X1 (contained), then one RETREAT dribble
# (0.7 m out = space for the pass over the top), picks the ball up = TRIPLE THREAT, jab, lob. No re-dribble.
O1_SET = (r3(O1_WING[0] - _u[0] * 0.7), r3(O1_WING[1] - _u[1] * 0.7))
T['jab0'] = r3(T['lob'] - 0.66); T['jabP'] = r3(T['lob'] - 0.32)
T['pickup'] = r3(T['jab0'] - 0.12)
PROBE = (r3(O1_WING[0] + _u[0] * 0.45 + 0.12), r3(O1_WING[1] + _u[1] * 0.45 - 0.1))   # hesitation attack at X1
_rt = dur_of([O1_WING, PROBE], v=2.4, acc=5.0, dec=5.5) + 0.08 + dur_of([PROBE, O1_SET], v=2.4, acc=5.0, dec=5.0)
T['retreat'] = r3(T['pickup'] - 0.06 - _rt)
assert T['retreat'] >= T['o1stop'] + 0.5, ('no time for the read', T['retreat'], T['o1stop'])
_ra, _tp1 = run([O1_WING, PROBE], T['retreat'], v=2.4, acc=5.0, dec=5.5)
_rb, _ = run([PROBE, O1_SET], r3(_tp1 + 0.08), v=2.4, acc=5.0, dec=5.0)
_ret = _ra + [[r3(_tp1 + 0.08), *PROBE]] + _rb[1:]
T['probe'] = _tp1
_live = [[r3(T['o1stop'] + 0.3), O1_WING[0] - 0.04, O1_WING[1] + 0.04], [r3((T['o1stop'] + T['retreat']) / 2 + 0.15), O1_WING[0] + 0.03, O1_WING[1] - 0.02]]
_pr = [k for k in _live if k[0] < T['retreat'] - 0.15] + [[T['retreat'], *O1_WING]] + _ret[1:] + \
      [[T['jab0'], O1_SET[0] + 0.02, O1_SET[1] - 0.01], [T['jabP'], r3(O1_SET[0] + _u[0] * 0.26), r3(O1_SET[1] + _u[1] * 0.26)],
       [r3(T['lob'] - 0.04), r3(O1_SET[0] + _u[0] * 0.12), r3(O1_SET[1] + _u[1] * 0.12)]]
tr['O1'] = tr['O1'] + [k for k in _pr if k[0] > T['o1stop'] + 0.1 and k[0] < T['lob']]
tr['O1'] = hold(tr['O1'], DUR)
# ---- (V2) X1 = E2A DEFENSIVE RECOVERY SYSTEM V3 (specs/def_recovery.py): dynamic inside-shoulder target from O1's REAL
# track, O4's body is the hand-off screen (contact, short real delay, compact navigation), recovery, containment, stance
T['x1go'] = T['x1jump']
_others = [(tr['X4'], 0.6), (tr['O5'], 0.6), (tr['O2'], 0.6)]
x1r, rep['X1_rec'] = DR.recover(tr['O1'], tr['O4'], at(tr['X1'], T['x1go']), T['x1go'], r3(T['lob'] + 0.7), t_set=r3(T['hoT0'] - 0.15),
                                t_recog=r3(T['hoT0'] - 0.6), others=_others, vmax=5.6, delay=0.25, dec=10.5, lead=0.12, o_min=0.78,
                                gap_fn=lambda t: 1.1 + 0.45 * max(0.0, min(1.0, (t - T['jab0'] - 0.12) / 0.3)))
tr['X1'] = upto(tr['X1'], T['x1go']) + x1r[1:]
# contact absorbed over ~0.15 s (the hard body constraint stops the velocity in one 1/120 s step; real bodies do not)
tr['X1'] = soften(tr['X1'], r3(T['x1go'] + 0.1), r3(T['lob'] + 0.6), passes=4)
# after the lob X1 turns and sinks one step to the lane (follows the ball: no idle)
_p = tr['X1'][-1][1:3]
x1z, _ = run([_p, (_p[0] - 0.9, _p[1] - 0.75)], r3(T['lob'] + 0.75), v=2.4, acc=5.0, dec=5.0)
tr['X1'] = hold(tr['X1'], r3(T['lob'] + 0.75)) + x1z[1:]
# X3 weak-side help: rotates from the gap to the rim on the cut (late), contests the finish
x3c, T['x3rot'] = run([X3_HELP, (-2.3, 2.25), (-0.65, 1.95)], r3(T['lob'] + 0.12), v=5.0, acc=7.0, dec=6.5)
tr['X3'] = chain(hold(tr['X3'], r3(T['lob'] + 0.12), X3_HELP), x3c)
x3d, _ = run([(-0.65, 1.95), (-1.3, 2.6)], r3(MAKE + 0.35), v=1.8, acc=4.0, dec=4.0)
tr['X3'] = chain(hold(tr['X3'], r3(MAKE + 0.35)), x3d)
for k in IDS:
    tr[k] = hold(tr[k], DUR) if tr[k][-1][0] < DUR else tr[k]

PLAYERS = [
    ('O1', 'O', 'PG: right slot, pass to the wing, gets it back on the HANDOFF, drives to the wing and throws the LOB'),
    ('O2', 'O', 'BOX low right: cross screen for O4, then sprints up the lane and BACK-SCREENS for O5 (screen the screener), pops'),
    ('O3', 'O', 'BOX right elbow: uses O5\'s cross screen to the left wing, then lifts to the left corner'),
    ('O4', 'O', 'BOX low left: uses O2\'s cross screen to the right wing, catch, HANDOFF back to O1, clears to the left slot'),
    ('O5', 'O', 'BOX left elbow, the HIDDEN FINISHER: screens for O3, slides to the right slot, screens for O4, gets screened by O2, cuts, lob, finish'),
    ('X1', 'X', 'man on O1: jumps to the ball, meets O4 on the handoff, recovers to the INSIDE shoulder (Defensive Recovery V3), contains, contests the lob'),
    ('X2', 'X', 'man on O2: helps on the cross screen, follows O2 up (top side), late switch call, stays with the pop'),
    ('X3', 'X', 'man on O3: fights over O5\'s screen, follows to the corner side, weak-side help, rotates late to the rim'),
    ('X4', 'X', 'man on O4: chases over O2\'s screen, guards the wing, soft show at the handoff, chases over O5\'s screen'),
    ('X5', 'X', 'man on O5: helps on O3\'s cut and on O4\'s clear-out (eyes on the ball side), caught by the BLIND back screen')]

ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': T['gather1'], 'dribble': True, 'hand': 1},
        {'type': 'hold', 'player': 'O1', 'from': T['gather1'], 'to': T['pass1'], 'pocket': True},
        {'type': 'pass', 'from': 'O1', 'to': 'O4', 't0': T['pass1'], 't1': T['catch1'], 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
        {'type': 'hold', 'player': 'O4', 'from': T['catch1'], 'to': r3(T['hoT0'] - 0.3), 'pocket': True},
        {'type': 'hold', 'player': 'O4', 'from': r3(T['hoT0'] - 0.3), 'to': T['hoT0'], 'pocket': True,
         'present': {'toward': 'O1', 'from': r3(T['hoT0'] - 0.17), 'peak': r3(T['hoT0'] - 0.06), 'hold': r3(T['hoT0'] + 0.2), 'to': r3(T['hoT0'] + 0.33), 'amt': 0.05, 'dz': -0.06}},
        {'type': 'pass', 'from': 'O4', 'to': 'O1', 't0': T['hoT0'], 't1': T['hoT1'], 'style': 'handoff'},
        {'type': 'hold', 'player': 'O1', 'from': T['hoT1'], 'to': r3(T['hoT1'] + 0.16), 'pocket': True},
        {'type': 'hold', 'player': 'O1', 'from': r3(T['hoT1'] + 0.16), 'to': T['pickup'], 'dribble': True, 'hand': 1},
        {'type': 'hold', 'player': 'O1', 'from': T['pickup'], 'to': T['lob']},
        {'type': 'pass', 'from': 'O1', 'to': 'O5', 't0': T['lob'], 't1': T['catch5'], 'style': 'overhead', 'eyes': 0.35, 'arc': LOB_ARC, 'lead': True},
        {'type': 'hold', 'player': 'O5', 'from': T['catch5'], 'to': REL},
        {'type': 'layup', 'player': 'O5', 't0': REL, 't1': MAKE, 'make': True, 'hand': 1, 'H': H, 'contested': True}]

act = {
    'O1': [{'type': 'face', 'from': 0.0, 'to': r3(T['hoT0'] - 0.45), 'face': 'O4'},
           {'type': 'catchReady', 'from': r3(T['hoT0'] - 0.1), 'to': r3(T['hoT1'] + 0.02), 'face': 'O4'},
           {'type': 'face', 'from': r3(T['hoT1'] + 0.05), 'to': r3(T['window'] - 0.2), 'face': 'rim'},
           {'type': 'face', 'from': r3(T['window'] - 0.15), 'to': DUR, 'face': 'O5'}],
    'O2': [{'type': 'face', 'from': 0.0, 'to': r3(T['scr1Set'] - 0.3), 'face': 'ball'},
           {'type': 'screen', 'from': T['scr1Set'], 'to': r3(T['scr1Hit'] + 0.45), 'face': 'X4'},
           {'type': 'face', 'from': r3(T['scr1Hit'] + 0.5), 'to': r3(T['bsSet'] - 0.25), 'face': 'ball'},
           {'type': 'screen', 'from': T['bsSet'], 'to': r3(T['bsHit'] + 0.3), 'face': 'X5'},
           {'type': 'face', 'from': r3(T['o2pop'] + 0.05), 'to': DUR, 'face': 'ball'}],
    'O3': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
    'O4': [{'type': 'face', 'from': 0.0, 'to': r3(T['o4wing'] - 0.8), 'face': 'ball'},
           {'type': 'catchReady', 'from': r3(T['catch1'] - 0.45), 'to': r3(T['catch1'] + 0.02), 'face': 'O1'},
           {'type': 'face', 'from': r3(T['catch1'] + 0.05), 'to': T['hoT1'], 'face': 'O1'},
           {'type': 'face', 'from': r3(T['o4clear'] + 0.3), 'to': DUR, 'face': 'ball'}],
    'O5': [{'type': 'face', 'from': 0.0, 'to': r3(T['scr2Set'] - 0.3), 'face': 'ball'},
           {'type': 'screen', 'from': T['scr2Set'], 'to': r3(T['scr2Hit'] + 0.4), 'face': 'X3'},
           {'type': 'face', 'from': r3(T['o5slide'] + 0.05), 'to': r3(T['scr3Set'] - 0.25), 'face': 'ball'},
           {'type': 'screen', 'from': T['scr3Set'], 'to': r3(T['scr3Hit'] + 0.3), 'face': 'X4'},
           {'type': 'face', 'from': r3(T['o5cut'] + 0.05), 'to': r3(T['lob'] - 0.05), 'face': 'rim'},
           {'type': 'catchReady', 'from': r3(T['catch5'] - 0.5), 'to': r3(T['catch5'] + 0.02), 'face': 'O1'},
           {'type': 'face', 'from': r3(T['catch5'] + 0.04), 'to': r3(MAKE + 0.3), 'face': 'rim'},
           {'type': 'celebrate', 'from': r3(_o5w[-1][0] + 0.05), 'to': DUR}],
    'X1': [{'type': 'stance', 'from': 0.0, 'to': r3(T['lob'] - 0.2), 'face': 'O1'},
           {'type': 'contest', 'from': r3(T['lob'] - 0.15), 'to': r3(T['lob'] + 0.4), 'face': 'O1'},
           {'type': 'stance', 'from': r3(T['lob'] + 0.45), 'to': DUR, 'face': 'ball'}],
    'X2': [{'type': 'stance', 'from': 0.0, 'to': r3(T['scr1Hit'] - 0.05), 'face': 'ball'},
           {'type': 'help', 'from': T['scr1Hit'], 'to': r3(T['x2show'] + 0.25), 'face': 'O4'},
           {'type': 'stance', 'from': r3(T['x2show'] + 0.3), 'to': r3(T['o5cut'] + 0.15), 'face': 'O2'},
           {'type': 'help', 'from': r3(T['o5cut'] + 0.2), 'to': r3(T['o2pop'] + 0.1), 'face': 'O5'},
           {'type': 'closeout', 'from': r3(T['o2pop'] + 0.15), 'to': r3(T['o2top'] + 0.1), 'face': 'O2'},
           {'type': 'stance', 'from': r3(T['o2top'] + 0.15), 'to': DUR, 'face': 'O2'}],
    'X3': [{'type': 'stance', 'from': 0.0, 'to': r3(T['scr2Hit'] - 0.05), 'face': 'O3'},
           {'type': 'bump', 'from': T['scr2Hit'], 'to': r3(T['scr2Hit'] + 0.25), 'face': 'O5'},
           {'type': 'stance', 'from': r3(T['scr2Hit'] + 0.3), 'to': r3(T['lob'] + 0.1), 'face': 'ball'},
           {'type': 'help', 'from': r3(T['lob'] + 0.12), 'to': r3(REL - 0.1), 'face': 'O5'},
           {'type': 'contest', 'from': r3(REL - 0.08), 'to': r3(MAKE + 0.2), 'face': 'O5'}],
    'X4': [{'type': 'stance', 'from': 0.0, 'to': r3(T['scr1Hit'] - 0.05), 'face': 'O4'},
           {'type': 'bump', 'from': T['scr1Hit'], 'to': r3(T['scr1Hit'] + 0.25), 'face': 'O2'},
           {'type': 'stance', 'from': r3(T['scr1Hit'] + 0.3), 'to': r3(T['scr3Hit'] - 0.05), 'face': 'O4'},
           {'type': 'bump', 'from': T['scr3Hit'], 'to': r3(T['scr3Hit'] + 0.25), 'face': 'O5'},
           {'type': 'stance', 'from': r3(T['scr3Hit'] + 0.3), 'to': DUR, 'face': 'O4'}],
    'X5': [{'type': 'stance', 'from': 0.0, 'to': r3(T['bsHit'] - 0.05), 'face': 'ball'},
           {'type': 'bump', 'from': T['bsHit'], 'to': r3(T['bsHit'] + 0.3), 'face': 'O2'},
           {'type': 'help', 'from': r3(T['bsHit'] + 0.35), 'to': r3(MAKE + 0.2), 'face': 'O5'}],
}
V33X = {'O1': [{'k': 'look', 't': r3(T['window'] - 0.25), 'at': 'O5', 'b': 0.2}],
        'O5': [{'k': 'look', 't': r3(T['o5cut'] + 0.2), 'at': 'O1', 'b': 0.2}],
        'X5': [{'k': 'look', 't': r3(T['o4clear']), 'at': 'O4', 'b': 0.2}],
        'X2': [{'k': 'look', 't': r3(T['o5cut'] + 0.1), 'at': 'O5', 'b': 0.15}],
        'X3': [{'k': 'look', 't': r3(T['o5cut'] + 0.3), 'at': 'O5', 'b': 0.15}]}

BASE = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2,
        'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull',
        'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'calmArms': True, 'screens': [],
        'concept': 'box-cross-screens-handoff-screen-the-screener', 'noCeiling': True,
        'defence': 'man-to-man (X1-O1 ... X5-O5), no switches; every chase uses the E2A Compact Screen Recovery agent',
        'source': 'Reconstruction of a pro-game reference (footage + coach diagram, owner upload 11 Dec); FIBA court; E2A descriptive name.'}
SCREEN_REF = [
    {'n': 1, 'screener': 'O2', 'for': 'O4', 'on': 'X4', 'spot': SCR1, 'kind': 'cross screen (low line)', 'set': T['scr1Set'], 'contact': T['scr1Hit']},
    {'n': 2, 'screener': 'O5', 'for': 'O3', 'on': 'X3', 'spot': SCR2, 'kind': 'cross screen (FT line)', 'set': T['scr2Set'], 'contact': T['scr2Hit']},
    {'n': 3, 'screener': 'O5', 'for': 'O4', 'on': 'X4', 'spot': SLOT_R, 'kind': 'screen for the clear-out (slot)', 'set': T['scr3Set'], 'contact': T['scr3Hit']},
    {'n': 4, 'screener': 'O2', 'for': 'O5', 'on': 'X5', 'spot': BS, 'kind': 'BACK screen = screen the screener (blind side, >= 1 step)', 'set': T['bsSet'], 'contact': T['bsHit']}]

# ---- (V2) NO IDLE DEFENDER (owner brief V2 sec. 13, 15): every frozen span > 0.6 s of a defender during live action becomes
# a balanced stance with small foot adjustments (def_recovery.alive). Screeners are NOT touched (a legal screen is still).
rep['alive'] = {}
for k in ['X2', 'X3', 'X4', 'X5', 'X1']:
    man = tr['O' + k[1]]
    t_b = T['x1go'] if k == 'X1' else MAKE
    for k_ in tr:
        tr[k_].sort(key=lambda w: w[0])
    tr[k], spans = DR.alive(tr[k], 0.0, t_b, face_to=lambda t, m=man: at(m, t), amp=0.05, period=1.1)
    rep['alive'][k] = spans
# off-ball attackers waiting (not screening, no ball): small live steps too
for k, t_a, t_b in [('O2', r3(T['scr1Hit'] + 0.6), o2b[0][0]), ('O3', r3(T['o3wing'] + 0.2), r3(T['hoT0'] + 0.1)),
                    ('O3', r3(T['o3corner'] + 0.2), MAKE), ('O1', 0.0, r3(T['pass1'] - 0.35)),
                    ('O5', r3(T['scr3Hit'] + 0.45), r3(T['o5cut'] - 0.1))]:     # O5 sets up his cut (never parked)
    tr[k].sort(key=lambda w: w[0])
    tr[k], spans = DR.alive(tr[k], t_a, t_b, face_to=lambda t: at(tr['O1'], t) if k != 'O1' else RIM, amp=0.045, period=1.2)
    rep['alive'][k + '@' + str(t_a)] = spans

for k in IDS:
    tr[k].sort(key=lambda w: w[0])
    ded = [tr[k][0]]
    for w in tr[k][1:]:
        if w[0] - ded[-1][0] > 1e-3:
            ded.append(list(w))
        else:
            ded[-1] = list(w)
    tr[k] = [w for w in ded if w[0] <= DUR + 1e-6]
marks = {**{k: r3(v) for k, v in T.items()}, 'gather': GA, 'takeoff': TK, 'release': REL, 'make': MAKE, 'start': 0.0, 'end': DUR}
claims = [
    {'type': 'near', 'a': 'O2', 'b': 'X4', 'at': 'scr1Hit', 'max': 1.0, 'says': 'use two cross screens'},
    {'type': 'near', 'a': 'O5', 'b': 'X3', 'at': 'scr2Hit', 'max': 1.0, 'says': 'use two cross screens'},
    {'type': 'near', 'a': 'O1', 'b': 'O4', 'at': 'hoT0', 'max': 1.2, 'says': 'get it back (handoff)'},
    {'type': 'near', 'a': 'O2', 'b': 'X5', 'at': 'bsHit', 'max': 1.0, 'says': 'his teammate sets a screen for him'},
    {'type': 'far', 'a': 'X5', 'b': 'O5', 'at': 'catch5', 'min': 1.3, 'says': 'he cuts straight to the basket'},
    {'type': 'near_rim', 'player': 'O5', 'at': 'release', 'max': 1.6, 'says': 'ends up finishing the play'}]
for k in IDS:
    if tr[k][-1][0] < DUR - 1e-6:
        tr[k].append([DUR, *[r3(c) for c in at(tr[k], DUR)]])
p = {'id': 'bsts-v3', 'title': 'Box Screen-the-Screener: two cross screens, handoff, clear, back screen on the screener, lob, layup',
     'duration': DUR, **BASE, 'players': [{'id': x[0], 'team': x[1], 'role': x[2], **({'guards': 'O' + x[0][1]} if x[1] == 'X' else {})} for x in PLAYERS],
     'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': V33X, 'claims': claims,
     'screenRef': [{**s, 'spot': [r3(-s['spot'][0]), r3(s['spot'][1])]} for s in SCREEN_REF],
     'recovery': rep,
     'contracts': {'stationaryHolder': [{'player': 'O4', 'from': 'catch1', 'transfer': 'hoT0', 'note': 'STATIONARY_HANDOFF_HOLDER: O4 catches, sets his feet, waits and hands off; he never travels with the ball'}]},
     'notes': ['Generated by tactical/specs/_gen-bsts-v3.py (V1 bsts.json and V2 bsts-v2.json untouched). X1 = specs/def_recovery.py (Defensive Recovery V3). Defenders chasing through screens = specs/screen_recovery.py (simulate).']}
for w in p['tracks'].values():          # ENGINE MIRROR: orbit yaw 0 draws +x on the LEFT
    for k in w:
        k[1] = round(-k[1], 3)
json.dump(p, open(os.path.join(PLAYS, 'bsts-v3.json'), 'w'), indent=1, ensure_ascii=False)
out = os.path.join(HERE, '..', 'episodes', 'bsts', 'v3')
os.makedirs(out, exist_ok=True)
t = T['window']
st = {'id': 'STS_DECISION_STATE', 't': t, 'engine_frame': 'x flipped (yaw 0: +x drawn on the LEFT), y = m from the baseline',
      'positions': {k: [r3(c) for c in at(p['tracks'][k], t)] for k in IDS}, 'screens': p['screenRef'],
      'ball': 'O1 (right wing, live dribble) - the lob window opens', 'lob': {'t0': T['lob'], 't1': T['catch5'], 'apex_m': LOB_ARC}}
json.dump(st, open(os.path.join(out, 'STS_DECISION_STATE_V3.json'), 'w'), indent=1)
print(json.dumps({k: marks[k] for k in ('scr1Set', 'scr1Hit', 'scr2Set', 'scr2Hit', 'o4wing', 'pass1', 'hoT0', 'o4clear', 'scr3Set', 'scr3Hit',
                                        'bsSet', 'bsHit', 'o5cut', 'window', 'lob', 'catch5', 'release', 'make', 'end')}))
print(json.dumps({k: {kk: v.get(kk) for kk in ('contact', 'free', 'min_scr')} for k, v in rep.items()}))
