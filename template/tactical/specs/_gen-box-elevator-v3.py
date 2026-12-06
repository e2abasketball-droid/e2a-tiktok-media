#!/usr/bin/env python3
"""V3 (2026-12-06 22:12Z owner brief, final polish) = V2 + (a) screeners HOLD the screen stance after the shut until
O2 is clear (approach -> decel -> feet -> turn -> stance -> hold -> release); (b) option 2 paint spacing: X2 recovers on
the rim side of X5 (V2 had X2-X5 0.49 m at 8.87 s), X5 reads the ball, then helps on O4. V2 file untouched.
E2A BASKETBALL - BOX ELEVATOR: TWO OPTIONS **V2** (owner V2 brief 2026-12-06 19:33Z). Copy of _gen-box-elevator.py (V1 kept
intact) with the V2 corrections: X3 chases the stagger at a realistic lag (ERROR 02), screeners decelerate into their
spots and re-face with pivot steps (play.turnSteps, ERROR 01/04), live defenders (small help adjustments, ERROR 03), O2
fades to the wing so he squares up in 2 steps, X2 recovers over the top and closes out LATE with a hand up (option 1),
X5 / X2 protect the rim in option 2. Offensive routes, spots and the order of events are the V1 ones.

V1 header follows.
E2A BASKETBALL - BOX ELEVATOR: TWO OPTIONS (owner brief 2026-12-06 15:42Z). Canonical play generator.

Reconstruction of a third-party 2D whiteboard reel (WhatsApp 2026-12-06 16.20.07, 576x1024, 15.4 s; analysed only, never
committed or reused). The reference shows the FIVE ATTACKERS only (no defenders). Positions were read on key frames with a
pixel grid (basket px (288, 350), 32 px/m from the 3-pt arc radius, lane length and FT-circle radius; +/- 0.3 m):

  ref s      what the reference draws (x = lateral, - = LEFT of the picture, y = m from the baseline)
  0.0        BOX: O3 left block (-2.8, 2.0), O2 right block (2.8, 2.0), O4 left elbow out (-2.8, 5.95), O5 right elbow
             out (3.0, 5.95), O1 top with the ball (0, 12.3).
  0.0-3.6    STAGGER: O4 steps to (-3.45, 4.75) (screen 1); O5 to the top of the FT circle (-0.2, 7.1) (screen 2). O3
             runs block -> OUTSIDE O4 (x -4.5) -> curls under, outside O5 (y ~8) -> right wing (6.7, 6.3).
  3.6-5.8    ELEVATOR: O4 -> (-1.8, 3.36), O5 -> (-0.4, 5.1) (two screen marks, a DIAGONAL corridor). O2 arrow
             right block -> left wing, through the gap.
  5.8-7.0    O2 arrives on the left wing (-4.8, 6.9); 4 and 5 stacked in the lane.
  7.0-9.0    pass O1 -> O2 (dashed line).  9.0-11.0  O2 shoots (dashed line to the rim).  11-15.4 creator outro.

E2A corrections (documented in episodes/box-elevator/docs/RECONSTRUCTION.md):
  C1 O1 starts at y 10.6 (diagram 12.3 = 4 m beyond the arc) and takes two dribbles to the left slot (-0.4, 9.7) during the
     stagger; no pass, no cut is added. Keeps both passes (left wing, rim) at realistic lengths (5.3 m / 7.2 m).
  C2 the corridor is centred on the reference door midpoint and O2's line; doors OPEN 2.2 m apart (centre to centre),
     CLOSE to 1.10 m after O2's back has passed (legal: both screeners are stationary >= 0.12 s before X2 arrives).
  C3 O2 makes one set-up step (0.5 m, towards the baseline) before the cut so X2 is chasing from behind, as in any
     real elevator cut. The line through the corridor and the end spot are the reference ones.
  C4 diagram arrow tweens -> athletic speeds (cutters 4.5-6.2 m/s, screeners 2-3 m/s).
DEFENCE (NOT in the reference, E2A model): man-to-man. X3 trails O3 over both screens; X4 and X5 show briefly and recover;
X2 trails O2 into the elevator and is shut out by the closed doors.
  bxe-a-trail   OPTION 1 (= the reference finish): X2 goes over the top, late -> O1 -> O2 catch-and-shoot three.
  bxe-b-switch  OPTION 2 (E2A extension): X4 anticipates and jumps out to O2's catch; X2 is stuck behind the doors and
                recovers late -> O4 slips to the rim -> O1 -> O4 lob/overhead entry -> layup.
Both are IDENTICAL up to marks.decide (X4's choice); the doors close identically in both.

  python3 tactical/specs/_gen-box-elevator-v2.py -> tactical/plays/bxe3-a-trail.json + bxe3-b-switch.json
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.12, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile (start v0, cruise v, end v1); keyframes every ~step s"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    # distance needed to accelerate / decelerate
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:   # triangle profile
        vp = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        v = vp; da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
    ta, td = (v - v0) / acc, (v - v1) / dec
    tc = (L - da - dd) / v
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


def smooth(pts, k=2):
    """Chaikin corner cutting (keeps the end points) -> curved, continuous routes"""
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


def cut_after(w, t):
    return [x for x in w if x[0] <= t + 1e-6]


# ------------------------------------------------------------------ reference geometry (diagram coords, see header)
BOX = {'O1': (0.0, 10.6), 'O2': (2.8, 2.0), 'O3': (-2.8, 2.0), 'O4': (-2.8, 5.95), 'O5': (3.0, 5.95)}
SCR1 = (-3.45, 4.75)                 # O4 screen 1 spot (reference T mark)
SCR2 = (-0.2, 7.1)                   # O5 screen 2 spot (top of the FT circle)
WING_R = (6.6, 6.35)                 # O3 end spot (right wing)
WING_L = (-4.85, 6.95)               # O2 catch spot (left wing, 7.24 m from the rim: behind the arc)
O2_SET = (3.2, 1.6)                 # C3 set-up step
DOOR_MID_REF = (-1.1, 4.23)          # midpoint of the reference elevator marks
# corridor axis: O2's cut line O2_SET -> WING_L, passing through the door midpoint (bent by <10 deg at the doors)
C = DOOR_MID_REF
din = (C[0] - O2_SET[0], C[1] - O2_SET[1]); dout = (WING_L[0] - C[0], WING_L[1] - C[1])
n_in, n_out = math.hypot(*din), math.hypot(*dout)
AX = ((din[0] / n_in + dout[0] / n_out) / 2, (din[1] / n_in + dout[1] / n_out) / 2)
_n = math.hypot(*AX); AX = (AX[0] / _n, AX[1] / _n)          # unit direction of travel through the corridor
NP = (-AX[1], AX[0])                                          # unit normal (points to the high / O5 side)
if NP[1] < 0:
    NP = (-NP[0], -NP[1])
OPEN_HALF, CLOSED_HALF = 1.10, 0.55
DOOR_A_OPEN = (C[0] - OPEN_HALF * NP[0], C[1] - OPEN_HALF * NP[1])      # O4 (low / baseline door)
DOOR_B_OPEN = (C[0] + OPEN_HALF * NP[0], C[1] + OPEN_HALF * NP[1])      # O5 (high door)
DOOR_A_SHUT = (C[0] - CLOSED_HALF * NP[0], C[1] - CLOSED_HALF * NP[1])
DOOR_B_SHUT = (C[0] + CLOSED_HALF * NP[0], C[1] + CLOSED_HALF * NP[1])
X2_STOP = (C[0] - 0.52 * AX[0], C[1] - 0.52 * AX[1])                   # X2 meets the closed doors

# ------------------------------------------------------------------ COMMON action (0 -> decide)
T = {}
tr = {}
# O1: holds, two dribbles to the left slot (C1)
o1a, _ = run([BOX['O1'], (-0.15, 10.2), (-0.4, 9.7)], 2.6, v=1.6, acc=2.5, dec=3.0, step=0.2)
tr['O1'] = [[0.0, *BOX['O1']]] + o1a
# O4: screen 1
o4a, T['scr1Set'] = run([BOX['O4'], SCR1], 0.45, v=2.4, acc=3.5, dec=3.2)
tr['O4'] = [[0.0, *BOX['O4']]] + o4a
# O3: curl around O4 (outside), under, outside O5, to the right wing — continuous curved route
O3_PATH = smooth([BOX['O3'], (-3.5, 2.75), (-4.35, 4.0), (-4.5, 5.25), (-4.05, 6.75), (-3.1, 7.75), (-1.9, 8.2), (-0.2, 8.1),
                  (1.4, 7.75), (3.4, 7.2), (5.3, 6.65), WING_R], 2)
o3, T['o3end'] = run(O3_PATH, 1.15, v=5.2, acc=6.5, dec=6.0, step=0.1)
tr['O3'] = [[0.0, *BOX['O3']]] + o3
# when does O3 pass each screener (closest approach)
def closest(w, p):
    best = min(w, key=lambda k: dist(k[1:3], p))
    return best[0], dist(best[1:3], p)
T['scr1'], d1 = closest(o3, SCR1)
T['scr2'], d2 = closest(o3, SCR2)
# O5: screen 2, set >= 0.5 s before O3 arrives
o5a, T['scr2Set'] = run([BOX['O5'], (1.6, 6.7), SCR2], round(T['scr2'] - 2.45, 3), v=2.6, acc=3.5, dec=3.2)
tr['O5'] = [[0.0, *BOX['O5']]] + o5a
X0 = {'X1': (0.0, 9.55), 'X2': (2.55, 2.6), 'X3': (-2.3, 2.5), 'X4': (-2.2, 5.15), 'X5': (2.45, 5.15)}
# V2 X3 CHASE (ERROR 02): X3 runs O3's own line at a time lag that grows only where a screen holds him up (reaction
# 0.22 s at the start, +0.16 s at screen 1, +0.14 s at screen 2: the body contact + going around), then recovers to a
# useful spot between O3 and the rim on the wing (1.25 m). No independent slow motion: same clock as O3.
def o3_at(t):
    return at(o3, max(o3[0][0], min(t, o3[-1][0])))
def lag_at(t):
    def ramp(t, a, b, v0, v1):
        u = max(0.0, min(1.0, (t - a) / (b - a))); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    l = 0.22
    l = ramp(t, T_SCR1 - 0.10, T_SCR1 + 0.40, l, 0.38) if t > T_SCR1 - 0.10 else l
    l = ramp(t, T_SCR2 - 0.10, T_SCR2 + 0.35, 0.38, 0.52) if t > T_SCR2 - 0.10 else l
    return l
T_SCR1, T_SCR2 = T['scr1'], T['scr2']
X3_END = (r3(WING_R[0] - 1.25 * (WING_R[0] - RIM[0]) / dist(WING_R, RIM)), r3(WING_R[1] - 1.25 * (WING_R[1] - RIM[1]) / dist(WING_R, RIM)))
o3len = []
acc_ = 0.0
for a_, b_ in zip(o3, o3[1:]):
    o3len.append(acc_); acc_ += dist(a_[1:3], b_[1:3])
o3len.append(acc_)
def remain(t):
    p = o3_at(t)
    k = max(i for i, w in enumerate(o3) if w[0] <= max(o3[0][0], min(t, o3[-1][0])))
    return o3len[-1] - o3len[k] - dist(o3[k][1:3], p)
X3_OFF = (X0['X3'][0] - BOX['O3'][0], X0['X3'][1] - BOX['O3'][1])
raw = [[1.0 + 0.04 * i, *X0['X3']] for i in range(9)]
t = 1.15 + 0.22
while t <= T['o3end'] + 1.6:
    q = o3_at(t - lag_at(t))
    r = remain(t - lag_at(t))
    w = max(0.0, min(1.0, 1 - r / 3.0)); w = w * w * (3 - 2 * w)
    k0 = max(0.0, min(1.0, (t - 1.37) / 1.1)); k0 = 1 - k0 * k0 * (3 - 2 * k0)      # start offset (his stance) fades out
    q = (q[0] + X3_OFF[0] * k0, q[1] + X3_OFF[1] * k0)
    q = (q[0] + (X3_END[0] - q[0]) * w, q[1] + (X3_END[1] - q[1]) * w)
    raw.append([t, q[0], q[1]])
    t += 0.04
# bumps: around the closest approach to each screener he is pressed 0.15 m into the screen (body contact, legal)
for spot in (SCR1, SCR2):
    tb = min(raw, key=lambda w: dist(w[1:3], spot))[0]
    for w in raw:
        g = math.exp(-((w[0] - tb) / 0.18) ** 2) * 0.15
        d_ = dist(w[1:3], spot)
        if d_ > 1e-6:
            w[1] += (spot[0] - w[1]) / d_ * g; w[2] += (spot[1] - w[2]) / d_ * g
# Gaussian smoothing (sigma 0.12 s): no acceleration spikes where the lag ramps or the wing blend starts
sm = []
for i, w in enumerate(raw):
    ax = ay = ws = 0.0
    for j in range(max(0, i - 9), min(len(raw), i + 10)):
        g = math.exp(-((raw[j][0] - w[0]) / 0.12) ** 2); ax += g * raw[j][1]; ay += g * raw[j][2]; ws += g
    sm.append([r3(w[0]), r3(ax / ws), r3(ay / ws)])
sm[0][1:3] = [r3(raw[0][1]), r3(raw[0][2])]
x3 = [[0.0, *X0['X3']]] + sm[1:] + [[r3(sm[-1][0] + 0.4), *X3_END]]
T['bump1'], _ = closest(x3, SCR1)
T['bump2'], _ = closest(x3, SCR2)
T['x3wing'] = x3[-1][0]
tr['X3'] = x3
# ELEVATOR BUILD: O4 and O5 walk to the open doors once O3 is past them (screener timing), legal and stationary before O2
o4b, T['doorA'] = run([SCR1, (-2.6, 4.0), DOOR_A_OPEN], round(max(T['bump1'] + 0.5, T['o3end'] - 1.25), 3), v=2.6, acc=3.5, dec=3.0)
tr['O4'] = hold(tr['O4'], o4b[0][0], SCR1) + o4b[1:]
o5b, T['doorB'] = run([SCR2, (-0.3, 6.1), DOOR_B_OPEN], round(max(T['bump2'] + 0.45, T['o3end'] - 1.1), 3), v=2.4, acc=3.5, dec=3.0)
tr['O5'] = hold(tr['O5'], o5b[0][0], SCR2) + o5b[1:]
T['built'] = max(T['doorA'], T['doorB'])
# O2: waits on the block, one set-up step, then the diagonal cut through the corridor to the left wing
T['setup'] = r3(T['built'] - 0.5)
o2s, t_set = run([BOX['O2'], O2_SET], T['setup'], v=1.6, acc=4.0, dec=5.0)
T['cut'] = r3(max(t_set + 0.08, T['built'] + 0.15))
o2c, T['o2wing'] = run(smooth([O2_SET, C, (-3.45, 6.35), (-4.3, 7.25), WING_L], 2), T['cut'], v=5.8, acc=8.0, dec=5.0, step=0.08)
tr['O2'] = [[0.0, *BOX['O2']]] + hold([], o2s[0][0], BOX['O2']) + o2s + hold([], T['cut'], O2_SET) + o2c[1:]
# when O2's centre crosses the door line, and when his back (0.35 m) has cleared it
def cross_time(w, off=0.0):
    for a, b in zip(w, w[1:]):
        sa = (a[1] - C[0]) * AX[0] + (a[2] - C[1]) * AX[1]; sb = (b[1] - C[0]) * AX[0] + (b[2] - C[1]) * AX[1]
        if sa <= off < sb:
            return r3(a[0] + (b[0] - a[0]) * (off - sa) / (sb - sa))
    raise ValueError('no crossing')
T['through'] = cross_time(o2c, 0.0)
T['close0'] = cross_time(o2c, 0.4)
T['shut'] = r3(T['close0'] + 0.37)
for k, (o, s) in (('O4', (DOOR_A_OPEN, DOOR_A_SHUT)), ('O5', (DOOR_B_OPEN, DOOR_B_SHUT))):
    tr[k] = hold(tr[k], T['close0'], o) + [[r3(T['close0'] + 0.13), r3(o[0] + 0.25 * (s[0] - o[0])), r3(o[1] + 0.25 * (s[1] - o[1]))], [r3(T['close0'] + 0.25), r3(o[0] + 0.75 * (s[0] - o[0])), r3(o[1] + 0.75 * (s[1] - o[1]))], [T['shut'], r3(s[0]), r3(s[1])]]
# ------------------------------------------------------------------ defence (E2A model, man-to-man)
X0 = {'X1': (0.0, 9.55), 'X2': (2.55, 2.6), 'X3': (-2.3, 2.5), 'X4': (-2.2, 5.15), 'X5': (2.45, 5.15)}
tr['X1'] = [[0.0, *X0['X1']], [2.6, *X0['X1']], [3.4, -0.15, 9.2], [4.2, -0.35, 8.75], [4.8, -0.35, 8.7]]
# X4: follows O4 to screen 1 (stays between O4 and the rim), shows on the curl, recovers, follows O4 to the low door
def between(p, k=0.95):
    d = (RIM[0] - p[0], RIM[1] - p[1]); n = math.hypot(*d)
    return (r3(p[0] + d[0] / n * k), r3(p[1] + d[1] / n * k))
x4s = between(SCR1)
tr['X4'] = [[0.0, *X0['X4']], [0.55, *X0['X4']], [r3(T['scr1Set'] + 0.05), *x4s], [r3(T['scr1'] - 0.3), *x4s],
            [r3(T['scr1'] + 0.2), -2.62, 4.62], [r3(T['scr1'] + 0.5), -2.62, 4.62], [r3(T['scr1'] + 1.0), *x4s]]
X4_DOOR = between(DOOR_A_OPEN, 1.0)
tr['X4'] += [[o4b[0][0], *x4s], [r3(T['doorA'] + 0.15), *X4_DOOR]]
# X5: follows O5 to screen 2, shows on the curl, recovers, follows O5 down to the high door (rim side)
x5s = between(SCR2, 0.95)
# V2: every X5 movement uses a trapezoid speed profile (V1 linear keys stopped dead: 41 m/s^2)
x5a, t5 = run([X0['X5'], x5s], r3(o5a[0][0] + 0.12), v=2.2, acc=3.0, dec=3.0)
t_show = r3(max(t5 + 0.1, T['scr2'] - 0.45))
x5b, t5b = run([x5s, (0.8, 6.95)], t_show, v=2.6, acc=6.0, dec=6.0)
X5_DOOR = (r3(DOOR_B_OPEN[0] + 0.62), r3(DOOR_B_OPEN[1] - 0.5))
# recovery from the show goes straight down the rim side of O5's path to the door spot (never through O5's lane)
x5c, t5c = run(smooth([(0.8, 6.95), (1.05, 5.95), X5_DOOR], 1), r3(t5b + 0.15), v=2.6, acc=5.0, dec=3.0)
tr['X5'] = [[0.0, *X0['X5']]] + x5a + x5b[1:] + x5c[1:]
# X2: on O2 (rim / lane side of the block), matches the set-up step, chases the cut from behind, shut out by the doors
X2_SET = (3.15, 2.3)
tr['X2'] = [[0.0, *X0['X2']], [r3(T['setup'] + 0.02), *X0['X2']], [r3(T['setup'] + 0.65), *X2_SET], [r3(T['cut'] + 0.36), *X2_SET]]
x2c, T['x2stop'] = run(smooth([X2_SET, (2.2, 2.75), (0.6, 3.5), X2_STOP], 1), r3(T['cut'] + 0.36), v=5.0, acc=7.0, dec=11.0, step=0.08)
tr['X2'] += x2c[1:]
assert T['x2stop'] >= T['shut'] + 0.1, ('X2 arrives before the doors are shut (illegal moving screen)', T['x2stop'], T['shut'])
T['decide'] = r3(T['through'] - 0.25)      # X4's choice (option 2 diverges from here)

COMMON = copy.deepcopy(tr)


def common_actions():
    return {
        'O1': [{'type': 'face', 'from': 0.0, 'to': 30.0, 'face': 'ball'}],
        'O2': [{'type': 'face', 'from': 0.0, 'to': r3(T['cut'] - 0.05), 'face': 'ball'}],
        'O3': [{'type': 'face', 'from': 0.0, 'to': 1.1, 'face': 'ball'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': 0.4, 'face': 'ball'}, {'type': 'screen', 'from': T['scr1Set'], 'to': r3(T['scr1'] + 0.35), 'face': 'X3'},
               {'type': 'screen', 'from': T['doorA'], 'to': r3(T['close0'] - 0.02), 'face': 'X2'}, {'type': 'screen', 'from': r3(T['shut'] + 0.02), 'to': r3(T['shut'] + 0.95), 'face': 'X2'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': r3(o5a[0][0] - 0.05), 'face': 'ball'}, {'type': 'screen', 'from': T['scr2Set'], 'to': r3(T['scr2'] + 0.35), 'face': 'X3'},
               {'type': 'screen', 'from': T['doorB'], 'to': r3(T['close0'] - 0.02), 'face': 'X2'}, {'type': 'screen', 'from': r3(T['shut'] + 0.02), 'to': r3(T['shut'] + 0.95), 'face': 'X2'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': 30.0, 'face': 'O1'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': r3(T['cut'] + 0.15), 'face': 'O2'}, {'type': 'bump', 'from': r3(T['x2stop'] - 0.02), 'to': r3(T['x2stop'] + 0.3), 'face': 'O4'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': 1.3, 'face': 'O3'}, {'type': 'bump', 'from': T['bump1'], 'to': r3(T['bump1'] + 0.22), 'face': 'O4'},
               {'type': 'bump', 'from': T['bump2'], 'to': r3(T['bump2'] + 0.22), 'face': 'O5'}, {'type': 'stance', 'from': r3(T['x3wing'] - 0.1), 'to': 30.0, 'face': 'O3'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': r3(T['decide']), 'face': 'ball'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': 30.0, 'face': 'ball'}],
    }


THR = float(os.environ.get('BXE3_THR', '0.42'))
V33X = {'O2': [{'k': 'look', 't': r3(T['setup'] - 0.6), 'at': 'X2', 'b': 0.2}, {'k': 'burst', 't': T['cut'], 'side': 1, 'wide': 0.3}],
        'O3': [{'k': 'burst', 't': 1.15, 'side': 0, 'wide': 0.3}, {'k': 'look', 't': r3(T['o3end'] - 0.4), 'at': 'O1', 'b': 0.2}],
        'X3': [{'k': 'look', 't': 1.2, 'at': 'O3', 'b': 0.15}],
        'X2': [{'k': 'look', 't': r3(T['cut'] + 0.1), 'at': 'O2', 'b': 0.15}],
        'O1': [{'k': 'look', 't': 1.0, 'at': 'O3', 'b': 0.2}, {'k': 'look', 't': r3(T['cut'] + 0.1), 'at': 'O2', 'b': 0.2}]}

PLAYERS = [
    ('O1', 'O', 'Point guard: keeps the ball through the stagger and the elevator, makes the final pass', None),
    ('O2', 'O', 'Shooter: right block, cuts diagonally through the elevator to the left wing (first option)', None),
    ('O3', 'O', 'Decoy cutter: left block, uses the stagger (O4 then O5), clears to the right wing', None),
    ('O4', 'O', 'First screener (left elbow): screen 1, then the LOW door of the elevator; slips in option 2', None),
    ('O5', 'O', 'Second screener (right elbow): screen 2, then the HIGH door of the elevator', None),
    ('X1', 'X', 'On O1', 'O1'), ('X2', 'X', 'On O2: trails the cut, shut out by the doors', 'O2'),
    ('X3', 'X', 'On O3: trails the stagger', 'O3'), ('X4', 'X', 'On O4: option 2 switches out to the shooter', 'O4'), ('X5', 'X', 'On O5', 'O5')]

BASE = {'turnSteps': True, 'turnStepsThr': THR, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93},
        'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'screens': [],
        'concept': 'box-stagger-elevator',
        'source': "Third-party 2D whiteboard reel 'Box Elevator' (offence only, analysed only, never reused); defence = E2A model; FIBA court."}


DLY_PASS = float(os.environ.get('BXE3_DLY_PASS', '0.45'))   # V3: separation develops on screen before the pass
DLY_X2 = float(os.environ.get('BXE3_DLY_X2', '0.35'))       # V3: X2 stays stuck on the doors a beat longer


def build(branch):
    tr = copy.deepcopy(COMMON); act = common_actions(); v33 = copy.deepcopy(V33X); marks = {k: r3(v) for k, v in T.items()}
    marks['start'] = 0.0
    if branch == 'A':
        # OPTION 1: X4 stays home, X2 goes over the top (around X5 / O5), late; O1 -> O2, catch-and-shoot three
        PASS = r3(T['o2wing'] - 0.42 + DLY_PASS); CATCH = r3(PASS + 0.62); REL = r3(CATCH + 0.78); MAKE = r3(REL + 1.07); DUR = r3(MAKE + 1.35)
        RT = smooth([X2_STOP, (0.25, 3.85), (0.85, 4.5), (1.05, 5.3), (0.8, 6.0), (0.0, 6.5), (-1.2, 6.85), (-2.4, 7.0), (-3.55, 7.05)], 3)
        kc = min(range(len(RT)), key=lambda q: dist(RT[q], (0.6, 6.15)))
        x2o, t_c = run(RT[:kc + 1], r3(T['x2stop'] + 0.1 + DLY_X2), v=4.6, acc=7.0, dec=4.5, v1=4.6)
        x2p, T_x2 = run(RT[kc:], t_c, v=6.6, acc=6.5, dec=6.0, v0=4.6)
        x2o = x2o + x2p[1:]
        tr['X2'] += x2o[1:]
        tr['X2'] = hold(tr['X2'], DUR)
        tr['O2'] = hold(tr['O2'], DUR)
        tr['X4'] = hold(tr['X4'], DUR, X4_DOOR)
        for k in ('O1', 'O3', 'O4', 'O5', 'X1', 'X3', 'X5'):
            tr[k] = hold(tr[k], DUR)
        ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': r3(PASS - 0.45), 'dribble': True},
                {'type': 'hold', 'player': 'O1', 'from': r3(PASS - 0.45), 'to': PASS},
                {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': PASS, 't1': CATCH, 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
                {'type': 'hold', 'player': 'O2', 'from': CATCH, 'to': REL},
                {'type': 'shot', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'three': True}]
        act['O2'] += [{'type': 'catchReady', 'from': r3(CATCH - 0.5), 'to': CATCH, 'face': 'O1'}, {'type': 'face', 'from': r3(CATCH + 0.06), 'to': MAKE, 'face': 'rim'},
                      {'type': 'celebrate', 'from': r3(MAKE + 0.25), 'to': r3(MAKE + 0.95)}]
        act['X2'] += [{'type': 'closeout', 'from': r3(T_x2 - 0.6), 'to': r3(REL - 0.12), 'face': 'O2'}, {'type': 'contest', 'from': r3(REL - 0.1), 'to': r3(MAKE), 'face': 'O2'}]
        act['X4'] += [{'type': 'stance', 'from': T['decide'], 'to': DUR, 'face': 'O4'}]
        act['O4'] += [{'type': 'face', 'from': r3(T['shut'] + 0.65), 'to': DUR, 'face': 'ball'}]
        act['O5'] += [{'type': 'face', 'from': r3(T['shut'] + 0.65), 'to': DUR, 'face': 'ball'}]
        v33['O1'].append({'k': 'look', 't': r3(PASS - 0.5), 'at': 'O2', 'b': 0.2})
        marks.update({'pass': PASS, 'catch': CATCH, 'release': REL, 'make': MAKE, 'end': DUR, 'x2late': T_x2})
        claims = [
            {'type': 'far', 'a': 'X2', 'b': 'O2', 'at': 'catch', 'min': 2.2, 'says': 'If the defender trails'},
            {'type': 'open', 'player': 'O2', 'at': 'catch', 'min': 2.2, 'says': 'find the shooter before the defence recovers'},
            {'type': 'behind_arc', 'player': 'O2', 'at': 'release', 'says': 'the open three'},
            {'type': 'order', 'marks': ['scr1', 'scr2', 'o3end', 'built', 'cut', 'through', 'shut', 'pass', 'catch', 'release', 'make'], 'says': 'order'}]
        pid, title = 'bxe3-a-trail', 'Box Elevator - OPTION 1: X2 trails, the doors close -> O1 to O2, open three'
    else:
        # OPTION 2: X4 anticipates and leaves O4 to take away O2's catch; X2 shut out by the doors, recovers late; O4 slips
        X4_OUT = (-4.05, 6.15)
        x4o, T_x4 = run(smooth([X4_DOOR, (-2.0, 2.55), (-3.0, 3.6), (-3.75, 5.0), X4_OUT], 1), T['decide'], v=6.2, acc=8.5, dec=7.5)
        tr['X4'] = cut_after(tr['X4'], T['decide'] - 0.01) + [[T['decide'], *X4_DOOR]] + x4o[1:]
        # O4 slips (reads X4 leaving; leaves the screen only after the door is shut and X2 has been held)
        SLIP_PATH = smooth([DOOR_A_SHUT, (-1.55, 3.15), (-1.15, 2.6), (-0.95, 2.45)], 1)
        _, dur_s = run(SLIP_PATH, 0.0, v=3.8, acc=6.0, dec=7.0)
        PASS = r3(max(T['x2stop'] + 0.55, T_x4 - 0.35)); CATCH = r3(PASS + 0.78)
        SLIP0 = r3(max(T['x2stop'] + 0.25, CATCH - dur_s - 0.02))
        o4s, t_o4 = run(SLIP_PATH, SLIP0, v=3.8, acc=6.0, dec=7.0)
        GA = r3(CATCH + 0.36); TK = r3(GA + 0.34); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.40); LAND = r3(TK + 2 * AIR_UP); DUR = r3(MAKE + 1.3)
        tr['O4'] = cut_after(tr['O4'], SLIP0 - 0.01) + o4s + [[GA, -0.72, 2.12], [TK, -0.55, 1.85], [r3(TK + AIR_UP), -0.45, 1.66], [LAND, -0.4, 1.5], [r3(LAND + 0.5), -0.5, 1.45], [DUR, -0.5, 1.45]]
        # O5 lifts (keeps his man high, out of the cutting lane)
        tr['O5'] = tr['O5'] + [[r3(T['shut'] + 0.55), *[r3(c) for c in DOOR_B_SHUT]], [r3(T['shut'] + 1.0), -0.47, 5.45], [r3(T['shut'] + 1.5), -0.45, 5.85], [DUR, -0.45, 5.85]]
        # X2: stuck at the doors, starts over the top like option 1, sees the switch, turns back to the rim (late)
        # V3: X2 sees the switch and drops straight to the rim (no loop over the top), X5 stays on the high side
        x2b, t_u = run(smooth([X2_STOP, (0.3, 3.8)], 1), r3(T['x2stop'] + 0.32), v=3.6, acc=6.5, dec=9.0)
        x2c, T_x2 = run(smooth([(0.3, 3.8), (0.5, 3.2), (0.6, 2.65), (0.55, 2.35)], 1), r3(t_u + 0.15), v=4.2, acc=7.0, dec=8.0)
        tr['X2'] += x2b[1:] + x2c
        # X5 helps late from the high door side
        tr['X5'] = tr['X5'] + [[r3(PASS + 0.05), *X5_DOOR], [r3(CATCH), 0.0, 4.15], [r3(REL - 0.05), -0.3, 3.05], [r3(REL + 0.5), -0.35, 2.95], [DUR, -0.35, 2.95]]   # V3: help line, clear of X2
        tr['O2'] = hold(tr['O2'], DUR)
        tr['X4'] = hold(tr['X4'], DUR)
        tr['X2'] = hold(tr['X2'], DUR)
        for k in ('O1', 'O3', 'X1', 'X3'):
            tr[k] = hold(tr[k], DUR)
        ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': r3(PASS - 0.45), 'dribble': True},
                {'type': 'hold', 'player': 'O1', 'from': r3(PASS - 0.45), 'to': PASS},
                {'type': 'pass', 'from': 'O1', 'to': 'O4', 't0': PASS, 't1': CATCH, 'style': 'overhead', 'eyes': 0.4, 'arc': 3.55, 'lead': True},
                {'type': 'hold', 'player': 'O4', 'from': CATCH, 'to': REL},
                {'type': 'layup', 'player': 'O4', 't0': REL, 't1': MAKE, 'make': True, 'hand': 1, 'H': H}]
        act['O2'] += [{'type': 'face', 'from': r3(T['cut'] + 0.1), 'to': DUR, 'face': 'ball'}]
        for a_ in act['O4']:
            if a_['type'] == 'screen' and a_['from'] > T['close0']:
                a_['to'] = r3(SLIP0 - 0.02)
        act['O4'] += [{'type': 'catchReady', 'from': r3(CATCH - 0.45), 'to': r3(CATCH + 0.02), 'face': 'O1'}, {'type': 'face', 'from': r3(CATCH + 0.03), 'to': r3(MAKE + 0.4), 'face': 'rim'},
                      {'type': 'celebrate', 'from': r3(MAKE + 0.55), 'to': r3(MAKE + 1.2)}]
        for a_ in act['O5']:
            if a_['type'] == 'screen' and a_['from'] > T['close0']:
                a_['to'] = r3(T['shut'] + 0.5)          # V3: O5 lifts in option 2, the hold ends before he moves
        act['O5'] += [{'type': 'face', 'from': r3(T['shut'] + 0.65), 'to': DUR, 'face': 'ball'}]
        act['X4'] += [{'type': 'closeout', 'from': T['decide'], 'to': T_x4, 'face': 'O2'}, {'type': 'stance', 'from': r3(T_x4 + 0.05), 'to': DUR, 'face': 'O2'}]
        act['X2'] += [{'type': 'stance', 'from': r3(T_x2 + 0.05), 'to': r3(REL - 0.05), 'face': 'O4'}, {'type': 'contest', 'from': REL, 'to': MAKE, 'face': 'O4'}]
        act['X5'] = [x for x in act['X5'] if x['to'] < PASS] + [{'type': 'stance', 'from': 0.0, 'to': r3(PASS), 'face': 'ball'}, {'type': 'help', 'from': r3(PASS), 'to': r3(REL - 0.15), 'face': 'O4'}, {'type': 'contest', 'from': r3(REL - 0.12), 'to': r3(MAKE + 0.2), 'face': 'O4'}]
        v33['O1'].append({'k': 'look', 't': r3(PASS - 0.5), 'at': 'O4', 'b': 0.2})
        v33['O4'] = [{'k': 'look', 't': r3(T['decide'] + 0.2), 'at': 'X4', 'b': 0.2}, {'k': 'look', 't': SLIP0, 'at': 'O1', 'b': 0.2}]
        v33['X4'] = [{'k': 'look', 't': r3(T['decide'] - 0.1), 'at': 'O2', 'b': 0.15}]
        v33['X5'] = v33.get('X5', []) + [{'k': 'look', 't': r3(PASS), 'at': 'ball', 'b': 0.15}, {'k': 'look', 't': r3(CATCH - 0.1), 'at': 'O4', 'b': 0.15}]
        marks.update({'switch': T['decide'], 'x4out': T_x4, 'slip': SLIP0, 'pass': PASS, 'catch': CATCH, 'gather': GA, 'takeoff': TK, 'release': REL,
                      'make': MAKE, 'end': DUR, 'x2late': T_x2})
        claims = [
            {'type': 'near', 'a': 'X4', 'b': 'O2', 'at': 'pass', 'max': 2.0, 'says': 'if the defence switches out to the shooter'},
            {'type': 'far', 'a': 'X4', 'b': 'O4', 'at': 'pass', 'min': 3.0, 'says': 'four slips inside'},
            {'type': 'open', 'player': 'O4', 'at': 'catch', 'min': 1.1, 'says': 'Read the rotation and attack the rim.'},
            {'type': 'near_rim', 'player': 'O4', 'at': 'release', 'max': 1.3, 'says': 'attack the rim'},
            {'type': 'order', 'marks': ['scr1', 'scr2', 'o3end', 'built', 'cut', 'switch', 'through', 'shut', 'slip', 'pass', 'catch', 'release', 'make'], 'says': 'order'}]
        pid, title = 'bxe3-b-switch', 'Box Elevator - OPTION 2: X4 switches out to the shooter -> O4 slips, O1 to O4, layup'
    common_claims = [
        {'type': 'near', 'a': 'O4', 'b': 'X3', 'at': 'bump1', 'max': 0.95, 'says': 'Three uses a stagger screen from four'},
        {'type': 'near', 'a': 'O5', 'b': 'X3', 'at': 'bump2', 'max': 0.95, 'says': 'and five'},
        {'type': 'near', 'a': 'X2', 'b': 'O4', 'at': 'x2stop', 'max': 0.95, 'says': 'the doors close behind him'}]
    for k in ('O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'):
        tr[k] = [w for w in tr[k] if w[0] <= DUR + 1e-6]
        tr[k].sort(key=lambda w: w[0])
        ded = [tr[k][0]]
        for w in tr[k][1:]:
            if w[0] - ded[-1][0] > 1e-3:
                ded.append(w)
            else:
                ded[-1] = w
        tr[k] = [list(w) for w in ded]
        if tr[k][-1][0] < DUR:
            tr[k].append([DUR, tr[k][-1][1], tr[k][-1][2]])
    tr = {k: [[w[0], w[1], w[2]] for w in v] for k, v in tr.items()}
    p = {'id': pid, 'title': title, 'duration': DUR, **BASE,
         'players': [{'id': x[0], 'team': x[1], 'role': x[2], **({'guards': x[3]} if x[3] else {})} for x in PLAYERS],
         'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': common_claims + claims,
         'elevator': {'centre': [r3(C[0]), r3(C[1])], 'axis': [r3(AX[0]), r3(AX[1])], 'normal': [r3(NP[0]), r3(NP[1])], 'openHalf': OPEN_HALF,
                      'closedHalf': CLOSED_HALF, 'doors': ['O4', 'O5'], 'cutter': 'O2', 'chaser': 'X2'},
         'notes': [f'Generated by tactical/specs/_gen-box-elevator-v2.py (option {branch}); identical to the other option up to marks.decide.']}
    # ENGINE MIRROR (as in _gen-ramspain-skip.py): with orbit yaw 0 (basket at the top) +x is drawn on the LEFT; the
    # tracks are written in diagram coordinates (negative = picture LEFT), so flip x once here.
    for w in p['tracks'].values():
        for k in w:
            k[1] = round(-k[1], 3)
    p['elevator']['centre'][0] = -p['elevator']['centre'][0]
    p['elevator']['axis'][0] = -p['elevator']['axis'][0]
    p['elevator']['normal'][0] = -p['elevator']['normal'][0]
    return p


def main():
    out = {}
    for b in 'AB':
        p = build(b)
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
        out[p['id']] = p['marks']
        print(p['id'], p['duration'], {k: v for k, v in p['marks'].items()})
    print('screen rub distances O3-O4 %.2f O3-O5 %.2f' % (d1, d2), 'doors', [r3(c) for c in DOOR_A_OPEN], [r3(c) for c in DOOR_B_OPEN])


main()
