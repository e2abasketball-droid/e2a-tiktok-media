"""E2A Padel Studio · PADEL 001 "CONSTRUYE EL PUNTO": serve to the side glass -> uncomfortable return -> backhand volley to the
middle -> forced error. Ball first (physics, every contact an event), then four bodies posed to meet the ball on the contact frames.

    python3 tools/padel/play001.py [out.anim.json]

Representative sequence built from the principles of the reference clip; not a reproduction of a real point.
S1 server (orange, right-handed), S2 his partner at the net, R1 receiver (petrol), R2 receiver's partner.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ball as B  # noqa: E402
from court import BALL_R, SL_NEAR, net_h  # noqa: E402
from body import Body, FPS, PADDLE_HALF_T, bump, mono_cubic, smooth01, unit  # noqa: E402
from anim import Anim, BallAnim, BONES, PlayerAnim, rle  # noqa: E402

DUR = 11.0
N = int(round(DUR * FPS)) + 1
T = np.arange(N) / FPS
PI = np.pi
YN, YF = PI / 2, -PI / 2          # near team faces +y, far team faces -y
HIP = 1.187                       # hip height / body scale, standing straight


# =============================================================== 1. the ball
T_DROP, P_DROP, V_DROP = 2.60, np.array([2.40, 2.42, 1.12]), [0.02, -0.08, -1.7]
SERVE_XY, SERVE_T = (-4.02, 15.55), 1.04       # first bounce: service box, close to the side glass
P_VOL, RET_T = np.array([1.62, 7.42, 1.02]), 1.02
VOL_XY, VOL_T = (0.18, 15.95), 0.64           # first bounce of the volley: between both rivals


DENSE = []


def build_ball():
    ev, pos = [], np.full((N, 3), np.nan)

    def seg(t0, p0, v0, t_max, **kw):
        s, e = B.fly(p0, v0, t_max, **kw)
        return np.array([x for x, _ in s]) + t0, np.array([p for _, p in s]), [dict(k, t=k['t'] + t0) for k in e]

    def stamp(ts, ps, e, t0, t1):
        m = (T >= t0 - 1e-9) & (T < t1 - 1e-9)
        for j in range(3):
            pos[m, j] = np.interp(T[m], ts, ps[:, j])
        ev.extend(k for k in e if k['t'] < t1 - 1e-6)
        DENSE.append((ts, ps, t0, t1))

    def on_frame(ts, ps, i):
        """contacts happen exactly on an animation frame"""
        t = round(ts[i] * FPS) / FPS
        return t, np.array([np.interp(t, ts, ps[:, j]) for j in range(3)])

    # serve: let go, one bounce behind the service line, struck below the waist just after the top of the bounce
    ts, ps, e = seg(T_DROP, P_DROP, V_DROP, 1.5)
    b = e[0]['t']
    i = np.where((ts > b + 0.2) & (np.gradient(ps[:, 2]) < 0))[0][0] + 24
    t_serve, p_serve = on_frame(ts, ps, i)
    stamp(ts, ps, e, T_DROP, t_serve)
    # diagonal to the side glass
    ts, ps, e = seg(t_serve, p_serve, B.solve(p_serve, SERVE_XY, SERVE_T), 1.6)
    tw = [k for k in e if k['k'] == 'wall'][0]['t']
    i = np.where((ts > tw + 0.08) & (ps[:, 2] < 0.80) & (np.gradient(ps[:, 2]) < 0))[0][0]
    t_ret, p_ret = on_frame(ts, ps, i)
    stamp(ts, ps, e, t_serve, t_ret)
    # return, taken after the glass, to the backhand side of the server who has come to the net
    t_vol = t_ret + round(RET_T * FPS) / FPS
    ts, ps, e = seg(t_ret, p_ret, B.solve_to_point(p_ret, P_VOL, t_vol - t_ret), t_vol - t_ret + 0.01)
    stamp(ts, ps, e, t_ret, t_vol)
    # backhand volley to the middle
    ts, ps, e = seg(t_vol, P_VOL, B.solve(P_VOL, VOL_XY, VOL_T), 1.4)
    b2 = [k for k in e if k['k'] == 'bounce'][0]['t']
    i = np.where(ts > b2 + 0.185)[0][0]
    t_err, p_err = on_frame(ts, ps, i)
    stamp(ts, ps, e, t_vol, t_err)
    # forced error: the stretched forehand meets the ball late and low, it dies in the net
    ts, ps, e = seg(t_err, p_err, B.solve_to_point(p_err, np.array([0.62, 10.04, 0.50]), 0.70), DUR - t_err + 0.1)
    stamp(ts, ps, e, t_err, DUR + 1)
    for k in ev:
        k['p'] = [float(x) for x in k['p']]
        k['t'] = float(k['t'])
        if 'v' in k:
            k['v'] = float(k['v'])
    ev.sort(key=lambda k: k['t'])
    return pos, ev, {'drop': (T_DROP, P_DROP), 'serve': (t_serve, p_serve), 'return': (t_ret, p_ret), 'volley': (t_vol, P_VOL), 'error': (t_err, p_err)}


POS, EVENTS, HITS = build_ball()
tD, pD = HITS['drop']
tS, pS = HITS['serve']
tR, pR = HITS['return']
tV, pV = HITS['volley']
tE, pE = HITS['error']
# before the drop the ball lies in the left hand of the server: a slow, small movement that ends in the release point
HOLD = mono_cubic([(0.0, (2.33, 2.44, 1.05)), (0.9, (2.34, 2.43, 1.03)), (1.7, (2.36, 2.44, 1.06)), (tD - 0.30, (2.39, 2.45, 1.17)), (tD, P_DROP)], T)
POS[T < tD - 1e-9] = HOLD[T < tD - 1e-9]


def frame(t):
    return int(round(t * FPS))


def vel_after(t):
    """velocity of the ball leaving a contact at t"""
    i = frame(t)
    return (POS[i + 1] - POS[i]) * FPS


def vel_before(t):
    i = frame(t)
    return (POS[i] - POS[i - 1]) * FPS


# =============================================================== 2. helpers for bodies
def keyed(keys):
    return mono_cubic(keys, T)


def set_path(b, pel, yaw, lean, twist, side=((0, 0.0),)):
    b.pel[:] = keyed(pel)
    b.yaw[:] = keyed(yaw)[:, 0]
    b.lean[:] = keyed(lean)[:, 0]
    b.twist[:] = keyed(twist)[:, 0]
    b.side[:] = keyed(side)[:, 0]


def alive(b, seed, quiet=()):
    """what a standing athlete never stops doing: breathing, a slow change of weight. quiet = [(t, half width)] windows of a stroke"""
    k = np.ones(N)
    for t, w in quiet:
        k *= 1 - bump(T, t, w, w)
    ph = seed * 1.7
    b.pel[:, 0] += k * (0.018 * np.sin(2 * PI * 0.43 * T + ph) + 0.007 * np.sin(2 * PI * 0.97 * T + 2 * ph))
    b.pel[:, 2] += k * (0.009 * np.sin(2 * PI * 0.86 * T + 1.3 * ph) + 0.004 * np.sin(2 * PI * 1.9 * T + ph))
    b.lean[:] += k * 0.014 * np.sin(2 * PI * 0.27 * T + ph)
    b.twist[:] += k * 0.022 * np.sin(2 * PI * 0.38 * T + 0.6 * ph)


READY_N = (-0.88, 0.48, 0.0)


def ready_paddle(b, low=0.0, r=0.06, f=0.40):
    """padel ready position: paddle in front of the chest, head up, face to the net, left hand on the throat"""
    h = b.pel[:, 2] + (0.235 - low) * b.sc / 0.86
    C = b.local(np.full(N, r), np.full(N, f), h)
    A = b.ldir(-0.18, 0.34, 1.0)
    # continental grip: the edge looks at the net, the palm a little towards it; half way between forehand and backhand
    F = b.ldir(*READY_N)
    b.C[:], b.A[:] = C, A
    b.N[:] = unit(F - (F * A).sum(-1, keepdims=True) * A)


def stroke(b, t_c, keys, contact, n_hit, w_rise=0.30, w_fall=0.16, fade=(0.14, 0.24), face=1, snap=0.0):
    """blend a stroke into the paddle channels. keys = [(dt, C (r, f, h), A (r, f, h), N (r, f, h))] in the body frame, dt relative to the
    contact; N = normal on the palm side; n_hit = direction in which the struck face looks at the contact (world); face = 1 forehand (palm
    side), -1 backhand (back of the hand leads). The centre of the struck face is on the ball at the contact frame."""
    Ck, Ak, Nk = (mono_cubic([(t_c + k[0], k[j]) for k in keys], T) for j in (1, 2, 3))
    C, A, Nn = b.local(*Ck.T), b.ldir(*Ak.T), b.ldir(*Nk.T)
    i, n_hit = frame(t_c), unit(np.asarray(n_hit, float))
    w = bump(T, t_c, w_rise, w_fall)[:, None]
    C = C + (contact - n_hit * (BALL_R + PADDLE_HALF_T) - C[i]) * w
    dt = T - t_c                                       # snap (m/s): the head of the paddle accelerates through the ball
    C = C + n_hit * (snap * dt * np.exp(-(dt / 0.085) ** 2))[:, None]
    n_hit = n_hit * face
    Nn = unit(Nn * (1 - w) + n_hit * w)
    A = unit(A - (A * Nn).sum(-1, keepdims=True) * Nn)
    b.exact[:] = np.maximum(b.exact, bump(T, t_c, 0.12, 0.08))
    t0, t1 = t_c + keys[0][0], t_c + keys[-1][0]
    k = (smooth01((T - t0) / fade[0]) * (1 - smooth01((T - (t1 - fade[1])) / fade[1])))[:, None]
    b.C[:] = b.C * (1 - k) + C * k
    b.A[:] = unit(b.A * (1 - k) + A * k)
    Nn = b.N * (1 - k) + Nn * k
    b.N[:] = unit(Nn - (Nn * b.A).sum(-1, keepdims=True) * b.A)


def steps_along(b, first, t0, t1, cad, width, lift=0.07, swing=0.86, bob=0.016, turn=0.0):
    """alternating steps while the pelvis travels: each foot lands ahead so that the pelvis passes over it in the middle of the contact.
    swing > 1 (in steps) = running, with a flight phase; < 1 = walking. The trunk counter-rotates a little"""
    out, s, t = [], first, t0
    while t + cad * swing <= t1 + 1e-6:
        tl = t + cad * swing
        i = min(N - 1, frame(min(tl + cad * (2 - swing) / 2, t1 + 0.05)))
        sd = 1 if s == 'R' else -1
        p = b.pel[i, :2] + b.right()[i, :2] * sd * width / 2
        out.append((s, t, tl, (p[0], p[1]), b.yaw[i] - sd * 0.10 + turn, lift))
        k = bump(T, (t + tl) / 2, cad, cad)
        b.twist[:] += sd * -0.05 * k
        b.pel[:, 2] += bob * np.where((T > t) & (T < tl), np.sin(PI * (T - t) / (tl - t)), 0)
        s = 'L' if s == 'R' else 'R'
        t += cad
    return out


def common(b):
    """left hand on the throat, elbows down and out, eyes on the ball"""
    b.lh[:] = b.C - b.A * 0.125 - b.N * 0.030
    b.lh_palm[:] = unit(b.N * 0.6 + b.right() * 0.8)
    b.elbow_pole_R[:] = b.ldir(0.55, -0.55, -1.0)
    b.elbow_pole_L[:] = b.ldir(-0.55, -0.55, -1.0)
    b.look[:] = POS


def free_hand(b, t0, t1, r, f, h, rise=0.16, fall=0.28):
    """the left hand leaves the paddle between t0 and t1 and balances at (r, f, height over the pelvis)"""
    k = (smooth01((T - t0) / rise) * (1 - smooth01((T - t1) / fall)))[:, None]
    b.lh[:] = b.lh * (1 - k) + b.local(np.full(N, r), np.full(N, f), b.pel[:, 2] + h) * k
    b.lh_palm[:] = unit(b.lh_palm * (1 - k) + (b.right() * 0.4 - np.array([0, 0, 0.9])) * k)


# =============================================================== 3. the four players
TAP = np.array([-0.02, 7.47, 1.30])


def walk_off(meet, H, side):
    """after the tap both turn over the outside and walk back together"""
    return [(meet + 0.36, (0.48 * side, 7.44, H * 0.975)), (meet + 0.85, (0.60 * side, 7.08, H * 0.965)), (meet + 1.35, (0.74 * side, 6.50, H * 0.955)), (DUR, (0.86 * side, 5.75, H * 0.955))]


def tap(b, meet):
    """the paddles touch once at chest height, then hang relaxed next to the right hip"""
    down = smooth01((T - (meet + 0.12)) / 0.55)[:, None]
    k = smooth01((T - (meet - 0.46)) / 0.46)[:, None] * (1 - down)
    r = down
    F = b.fwd()
    b.C[:] = b.C * (1 - k - r) + (TAP - F * 0.022) * k + b.local(np.full(N, 0.30), np.full(N, 0.20), b.pel[:, 2] - 0.10) * r
    b.A[:] = unit(b.A * (1 - k - r) + (F * 0.55 + np.array([0, 0, 1.0])) * k + b.ldir(0.05, 0.75, -0.62) * r)
    b.N[:] = unit(b.N * (1 - k - r) + F * k + b.ldir(-1.0, 0.05, 0.10) * r)
    b.N[:] = unit(b.N - (b.N * b.A).sum(-1, keepdims=True) * b.A)


def server():
    b = Body('S1', 'O', N, 1.82 / 2.10, label='server')
    H = HIP * b.sc
    diag = np.arctan2(SERVE_XY[1] - 2.0, SERVE_XY[0] - 1.86)
    bx, by = 1.80, 2.06
    sp = tR - 0.02                                     # split step as the receiver strikes
    meet = tE + 2.35                                   # paddles touch with the partner
    pel = [(0.0, (bx, by, H * 0.955)), (tD - 0.7, (bx, by, H * 0.945)), (tD, (bx + 0.01, by - 0.03, H * 0.90)),
           (tS - 0.12, (bx, by, H * 0.815)), (tS, (bx + 0.01, by + 0.07, H * 0.80)), (tS + 0.30, (bx + 0.04, by + 0.52, H * 0.88)),
           (tS + 0.70, (1.90, 3.72, H * 0.90)), (sp - 0.16, (1.98, 5.30, H * 0.90)), (sp, (2.00, 5.62, H * 0.93)), (sp + 0.17, (2.01, 5.87, H * 0.835)),
           (sp + 0.42, (2.03, 6.22, H * 0.86)), (tV - 0.20, (2.10, 6.72, H * 0.845)), (tV, (2.09, 6.90, H * 0.825)), (tV + 0.30, (2.05, 7.05, H * 0.85)), (tV + 0.62, (1.92, 7.12, H * 0.87)),
           (tE + 0.45, (1.80, 7.20, H * 0.89)), (tE + 0.95, (1.72, 7.22, H * 0.95)), (meet - 0.45, (0.78, 7.36, H * 0.975)), (meet, (0.47, 7.42, H * 0.97)), *walk_off(meet, H, 1)]
    # side-on to the net (left shoulder leads), the hips open into the strike
    yaw = [(0.0, 0.86), (tD, 0.80), (tS - 0.24, 0.72), (tS, 1.12), (tS + 0.32, YN + 0.06), (sp, YN), (tV - 0.32, YN + 0.16), (tV, YN + 0.22),
           (tV + 0.5, YN + 0.02), (tE + 0.7, YN), (tE + 1.35, YN + 0.95), (meet, YN + 1.35), (meet + 0.28, YN + 1.38), (meet + 0.95, YN + 2.70), (DUR, YN + 3.0)]
    lean = [(0.0, 0.10), (tD, 0.17), (tS - 0.08, 0.40), (tS, 0.38), (tS + 0.3, 0.24), (sp, 0.17), (sp + 0.2, 0.26), (tV - 0.1, 0.27), (tV, 0.27), (tV + 0.45, 0.20), (tE + 0.6, 0.12), (meet, 0.06), (DUR, 0.04)]
    twist = [(0.0, 0.05), (tD, -0.05), (tS - 0.30, -0.50), (tS, 0.02), (tS + 0.24, 0.40), (tS + 0.6, 0.0), (sp + 0.25, 0.0), (tV - 0.26, 0.66), (tV, 0.50), (tV + 0.18, 0.34), (tV + 0.6, 0.0), (DUR, 0.0)]
    side = [(0.0, 0.0), (tS - 0.1, -0.13), (tS, -0.15), (tS + 0.3, 0.0), (tV - 0.1, 0.05), (tV, 0.07), (tV + 0.4, 0.0)]
    set_path(b, pel, yaw, lean, twist, side)
    alive(b, 1, [(tS, 1.0), (tV, 0.8), (meet, 0.6)])
    # feet: both behind the service line until the ball is struck, step through, run to the net, split, step into the volley
    y0 = diag - 0.42
    F, R = b.fwd(np.array(y0)), b.right(np.array(y0))
    c0 = np.array([bx, by])
    fL, fR = c0 + F[:2] * 0.27 - R[:2] * 0.13, c0 - F[:2] * 0.24 + R[:2] * 0.13
    assert max(fL[1], fR[1]) < SL_NEAR - 0.20, 'the server stands behind the service line'
    st = [('R', tS + 0.05, tS + 0.33, (bx + 0.24, by + 0.98), YN - 0.12, 0.10)]
    st += steps_along(b, 'L', tS + 0.24, sp - 0.02, 0.25, 0.20, lift=0.13, swing=1.22, bob=0.016)
    i = frame(sp + 0.14)
    c, Rr = b.pel[i, :2], b.right()[i, :2]
    st += [('L', sp - 0.06, sp + 0.10, tuple(c - Rr * 0.27), YN + 0.16, 0.05), ('R', sp - 0.06, sp + 0.11, tuple(c + Rr * 0.27), YN - 0.16, 0.05)]
    st += [('L', sp + 0.26, sp + 0.50, (1.80, 6.52), YN + 0.30, 0.06), ('R', tV - 0.30, tV - 0.03, (1.93, 7.30), YN + 0.62, 0.08),
           ('L', tV + 0.24, tV + 0.50, (1.62, 7.10), YN + 0.14, 0.05), ('R', tV + 0.52, tV + 0.76, (2.12, 7.18), YN - 0.12, 0.05)]
    st += steps_along(b, 'R', tE + 0.92, meet - 0.05, 0.40, 0.20, lift=0.06, bob=0.012)
    st += steps_along(b, 'L', meet + 0.36, DUR, 0.40, 0.20, lift=0.06, bob=0.012)
    b.plan_feet(st, {'L': (tuple(fL), 1.18), 'R': (tuple(fR), 0.42)})
    ready_paddle(b)
    # waiting to serve: paddle low in front of the right hip
    k = (1 - smooth01((T - (tD - 0.55)) / 0.4))[:, None]
    b.C[:] = b.C * (1 - k) + b.local(np.full(N, 0.36), np.full(N, 0.34), b.pel[:, 2] + 0.02) * k
    b.A[:] = unit(b.A * (1 - k) + b.ldir(-0.35, 0.95, 0.10) * k)
    b.N[:] = unit(b.N * (1 - k) + b.ldir(-0.85, -0.25, 0.45) * k)
    b.N[:] = unit(b.N - (b.N * b.A).sum(-1, keepdims=True) * b.A)
    vo = vel_after(tS)
    stroke(b, tS, [(-1.00, (0.34, 0.36, H * 0.98), (-0.20, 0.95, 0.35), (-0.8, 0.0, 0.5)), (-0.45, (0.66, 0.00, 0.98), (0.86, -0.34, 0.30), (0.25, 0.80, 0.40)),
                   (-0.16, (0.58, 0.20, 0.70), (0.80, 0.05, -0.60), (-0.10, 1.0, 0.2)), (0.0, (0.44, 0.44, 0.62), (0.72, 0.30, -0.60), (-0.35, 1.0, 0.25)),
                   (0.13, (0.24, 0.62, 0.80), (0.50, 0.70, 0.05), (-0.60, 0.8, 0.35)), (0.30, (0.02, 0.56, 1.14), (0.0, 0.66, 0.76), (-0.75, 0.55, 0.2)), (0.62, (0.06, 0.42, H * 1.05), (-0.18, 0.34, 1.0), READY_N)],
           pS, vo / np.linalg.norm(vo) + [0, 0, 0.12], w_rise=0.20, w_fall=0.10, snap=4.0)
    vo, vi = vel_after(tV), vel_before(tV)
    stroke(b, tV, [(-0.58, (0.05, 0.42, H * 1.03), (-0.18, 0.34, 1.0), READY_N), (-0.25, (-0.36, 0.27, 1.20), (-0.30, -0.10, 1.0), (-0.25, -0.90, 0.10)),
                   (0.0, (-0.46, 0.52, 1.02), (-0.78, 0.30, 0.55), (0.25, -1.0, -0.12)), (0.11, (-0.36, 0.60, 0.98), (-0.72, 0.42, 0.52), (0.20, -1.0, -0.10)),
                   (0.26, (-0.20, 0.58, 1.02), (-0.52, 0.40, 0.76), (-0.40, -0.80, 0.0)), (0.60, (0.06, 0.42, H * 1.03), (-0.18, 0.34, 1.0), READY_N)],
           pV, unit(vo) * 1.0 - unit(vi) * 0.75, w_rise=0.22, w_fall=0.12, face=-1, snap=2.4)
    tap(b, meet)
    common(b)
    # left hand: the ball until the release, balance in the serve, away from the throat in the volley, relaxed at the end
    hold = POS - np.array([0, 0, 0.045])
    kh = (1 - smooth01((T - tD) / 0.20))[:, None]
    held = np.where((T < tD)[:, None], hold, pD - [0, 0, 0.045] + (T - tD)[:, None] * np.array([-0.5, 0.2, 0.3]))
    free_hand(b, tD - 0.2, tS + 0.34, -0.38, 0.36, 0.16, rise=0.12)
    b.lh[:] = b.lh * (1 - kh) + held * kh
    b.lh_palm[:] = unit(b.lh_palm * (1 - kh) + np.array([0, 0, 1.0]) * kh)
    free_hand(b, tV - 0.16, tV + 0.26, -0.44, -0.02, 0.24, rise=0.20, fall=0.34)
    free_hand(b, tE + 0.8, DUR + 2, -0.30, 0.06, -0.14, rise=0.5)
    m = T < tD
    b.hands['grip.L'][:] = np.where(m, 0.75, 0.40)
    b.hands['open.L'][:] = np.where(m, 0.05, 0.20)
    # eyes: ball, the target once before the serve, the ball again; the partner at the end
    tgt = np.array([-2.6, 17.0, 1.0])
    k = bump(T, 1.15, 0.55, 0.55)[:, None]
    b.look[:] = b.look * (1 - k) + tgt * k
    k = smooth01((T - (tE + 1.0)) / 0.5)[:, None]
    b.look[:] = b.look * (1 - k) + np.array([-0.45, 7.55, 1.62]) * k
    k = smooth01((T - (meet + 0.42)) / 0.5)[:, None]
    b.look[:] = b.look * (1 - k) + np.array([0.9, 2.0, 1.35]) * k
    return b




def partner_net():
    b = Body('S2', 'O', N, 1.78 / 2.10, label='server partner')
    H = HIP * b.sc
    meet = tE + 2.35
    x, y = -2.35, 7.45
    pel = [(0, (x, y, H * 0.885)), (tS, (x, y, H * 0.875)), (tS + 0.5, (-2.30, 7.42, H * 0.86)), (tR - 0.02, (-2.18, 7.36, H * 0.89)), (tR + 0.16, (-2.16, 7.36, H * 0.82)), (tR + 0.5, (-2.02, 7.42, H * 0.85)),
           (tV, (-1.78, 7.58, H * 0.845)), (tV + 0.3, (-1.68, 7.66, H * 0.83)), (tE, (-1.55, 7.74, H * 0.84)), (tE + 0.95, (-1.48, 7.76, H * 0.95)), (meet - 0.45, (-0.78, 7.58, H * 0.975)), (meet, (-0.50, 7.52, H * 0.97)), *walk_off(meet, H, -1)]
    yaw = [(0, YN + 0.02), (tR - 0.2, YN + 0.10), (tR + 0.4, YN - 0.10), (tV, YN - 0.10), (tV + 0.3, YN + 0.02), (tE + 0.7, YN), (tE + 1.35, YN - 1.0), (meet, YN - 1.45), (meet + 0.34, YN - 1.46), (meet + 1.02, YN - 2.72), (DUR, YN - 3.0)]
    set_path(b, pel, yaw, [(0, 0.25), (tR, 0.27), (tE, 0.27), (tE + 0.9, 0.10), (meet, 0.05), (DUR, 0.04)], [(0, 0.0), (tR - 0.1, 0.12), (tV - 0.1, -0.22), (tV + 0.35, 0.0), (DUR, 0.0)])
    alive(b, 2, [(meet, 0.6)])
    st = [('R', tS + 0.18, tS + 0.42, (-1.96, 7.40), YN - 0.15, 0.05), ('L', tS + 0.52, tS + 0.76, (-2.56, 7.40), YN + 0.18, 0.05),
          ('R', tR - 0.06, tR + 0.10, (-1.83, 7.36), YN - 0.16, 0.045), ('L', tR - 0.06, tR + 0.11, (-2.48, 7.35), YN + 0.18, 0.045),
          ('R', tR + 0.42, tR + 0.66, (-1.52, 7.50), YN - 0.14, 0.05), ('L', tR + 0.70, tR + 0.94, (-2.10, 7.52), YN + 0.16, 0.05),
          ('R', tV + 0.10, tV + 0.32, (-1.28, 7.70), YN - 0.12, 0.05), ('L', tV + 0.36, tV + 0.60, (-1.86, 7.74), YN + 0.16, 0.05)]
    st += steps_along(b, 'L', tE + 0.92, meet - 0.05, 0.40, 0.20, lift=0.06, bob=0.012)
    st += steps_along(b, 'R', meet + 0.42, DUR, 0.40, 0.20, lift=0.06, bob=0.012)
    b.plan_feet(st, {'L': ((x - 0.31, y + 0.02), YN + 0.18), 'R': ((x + 0.31, y - 0.02), YN - 0.18)})
    ready_paddle(b, low=-0.02)
    tap(b, meet)
    common(b)
    free_hand(b, tE + 0.8, DUR + 2, -0.30, 0.06, -0.14, rise=0.5)
    k = smooth01((T - (tE + 1.0)) / 0.5)[:, None]
    b.look[:] = b.look * (1 - k) + np.array([0.45, 7.42, 1.66]) * k
    k = smooth01((T - (meet + 0.50)) / 0.5)[:, None]
    b.look[:] = b.look * (1 - k) + np.array([-0.9, 2.0, 1.35]) * k
    return b


def receiver():
    b = Body('R1', 'X', N, 1.85 / 2.10, label='receiver')
    H = HIP * b.sc
    x, y = -2.62, 18.10
    cx, cy = pR[0] + 0.70, pR[1] + 0.30                # hips at the contact: ball to his right and in front
    doubt = tV + 0.42
    pel = [(0, (x, y, H * 0.89)), (tS - 0.05, (x, y, H * 0.905)), (tS + 0.14, (x - 0.02, y, H * 0.825)), (tS + 0.45, (x - 0.35, y + 0.18, H * 0.85)), (tR - 0.42, (cx + 0.18, cy - 0.10, H * 0.84)),
           (tR - 0.10, (cx + 0.02, cy, H * 0.80)), (tR, (cx - 0.02, cy - 0.04, H * 0.795)), (tR + 0.28, (cx + 0.06, cy - 0.20, H * 0.84)), (tR + 0.62, (-3.25, 18.25, H * 0.86)), (tV, (-2.72, 17.72, H * 0.86)),
           (tV + 0.16, (-2.55, 17.60, H * 0.825)), (doubt, (-2.14, 17.52, H * 0.82)), (tE + 0.05, (-1.98, 17.52, H * 0.84)), (tE + 0.7, (-1.98, 17.50, H * 0.90)), (tE + 1.6, (-1.95, 17.46, H * 0.955)), (DUR, (-1.90, 17.42, H * 0.96))]
    yaw = [(0, YF + 0.05), (tS + 0.18, YF), (tS + 0.60, YF - 0.45), (tR - 0.34, YF - 0.95), (tR, YF - 0.30), (tR + 0.25, YF + 0.05), (tV, YF + 0.02), (tV + 0.3, YF + 0.30), (tE, YF + 0.42), (tE + 1.0, YF + 0.35), (DUR, YF + 0.45)]
    lean = [(0, 0.25), (tS + 0.2, 0.29), (tR - 0.2, 0.33), (tR, 0.36), (tR + 0.35, 0.26), (tV + 0.2, 0.30), (tE, 0.28), (tE + 1.2, 0.12), (DUR, 0.10)]
    twist = [(0, 0), (tS + 0.4, -0.10), (tR - 0.34, -0.60), (tR, -0.04), (tR + 0.18, 0.40), (tR + 0.55, 0.05), (tV + 0.3, 0.16), (tE + 0.4, 0.05), (DUR, 0.0)]
    set_path(b, pel, yaw, lean, twist, [(0, 0), (tR - 0.1, -0.06), (tR, -0.08), (tR + 0.4, 0)])
    alive(b, 3, [(tR, 0.9)])
    # split as the server strikes, side steps to the glass, set, strike, recover towards the middle, doubt
    st = [('L', tS - 0.12, tS + 0.04, (x + 0.33, y - 0.02), YF + 0.18, 0.045), ('R', tS - 0.12, tS + 0.05, (x - 0.34, y + 0.0), YF - 0.25, 0.045),
          ('R', tS + 0.17, tS + 0.40, (x - 0.82, y + 0.20), YF - 0.55, 0.06), ('L', tS + 0.40, tS + 0.62, (x - 0.42, y + 0.22), YF - 0.35, 0.05),
          ('R', tS + 0.62, tS + 0.86, (cx - 0.12, cy + 0.20), YF - 1.05, 0.06), ('L', tS + 0.86, tR - 0.14, (cx + 0.10, cy - 0.40), YF - 0.55, 0.06),
          ('R', tR + 0.16, tR + 0.42, (cx - 0.08, cy - 0.34), YF - 0.15, 0.07)]
    st += steps_along(b, 'L', tR + 0.42, tV - 0.04, 0.27, 0.32, lift=0.07)
    st += [('L', tV + 0.02, tV + 0.16, (-2.28, 17.50), YF + 0.25, 0.04), ('R', tV + 0.02, tV + 0.17, (-2.88, 17.66), YF - 0.05, 0.04),
           ('L', tV + 0.20, tV + 0.40, (-1.80, 17.38), YF + 0.45, 0.05), ('R', tV + 0.42, tV + 0.62, (-2.32, 17.62), YF + 0.10, 0.045)]
    b.plan_feet(st, {'L': ((x + 0.30, y - 0.02), YF + 0.18), 'R': ((x - 0.30, y + 0.02), YF - 0.18)})
    ready_paddle(b)
    vo, vi = vel_after(tR), vel_before(tR)
    stroke(b, tR, [(-0.86, (0.06, 0.40, H * 1.03), (-0.18, 0.34, 1.0), READY_N), (-0.62, (0.50, 0.30, 1.08), (0.32, 0.10, 0.90), (0.0, 1.0, 0.10)), (-0.36, (0.66, -0.10, 1.04), (0.70, -0.30, 0.65), (0.45, 0.85, 0.05)),
                   (-0.12, (0.72, 0.00, 0.80), (0.88, 0.05, 0.05), (0.05, 1.0, 0.18)), (0.0, (0.68, 0.32, 0.76), (0.86, 0.32, -0.02), (-0.2, 1.0, 0.25)),
                   (0.12, (0.46, 0.62, 0.92), (0.62, 0.66, 0.25), (-0.5, 0.85, 0.30)), (0.30, (0.06, 0.62, 1.22), (-0.05, 0.62, 0.80), (-0.8, 0.5, 0.2)), (0.66, (0.06, 0.42, H * 1.03), (-0.18, 0.34, 1.0), READY_N)],
           pR, unit(vo) + [0, 0, 0.06], w_rise=0.22, w_fall=0.10, snap=3.5)
    # the doubt: the paddle starts towards his backhand side and stops
    k = bump(T, tE - 0.10, 0.34, 0.75)[:, None]
    b.C[:] = b.C + (b.right() * -0.24 + b.fwd() * 0.05 - np.array([0, 0, 0.12])) * k
    b.A[:] = unit(b.A + b.right() * -0.45 * k)
    # after the point: paddle down
    relax(b, tE + 1.1)
    common(b)
    free_hand(b, tR - 0.80, tR + 0.24, -0.36, 0.34, 0.20, rise=0.24)
    free_hand(b, tE + 1.0, DUR + 2, -0.30, 0.04, -0.16, rise=0.5)
    k = smooth01((T - (tE + 1.3)) / 0.5)[:, None]
    b.look[:] = b.look * (1 - k) + np.array([0.6, 17.6, 1.55]) * k
    return b


def relax(b, t0, d=0.7):
    """paddle hangs beside the right thigh"""
    k = smooth01((T - t0) / d)[:, None]
    b.C[:] = b.C * (1 - k) + b.local(np.full(N, 0.36), np.full(N, 0.34), b.pel[:, 2] - 0.22) * k
    b.A[:] = unit(b.A * (1 - k) + b.ldir(0.05, 0.85, -0.45) * k)
    n = b.N * (1 - k) + b.ldir(-1.0, 0.1, 0.1) * k
    b.N[:] = unit(n - (n * b.A).sum(-1, keepdims=True) * b.A)


def receiver_partner():
    b = Body('R2', 'X', N, 1.76 / 2.10, label='receiver partner')
    H = HIP * b.sc
    x, y = 2.35, 16.25
    cx, cy = pE[0] + 0.80, pE[1] + 0.12                # stretched: the ball is a whole arm and paddle away
    pel = [(0, (x, y, H * 0.89)), (tR - 0.25, (2.32, 16.35, H * 0.88)), (tR + 0.10, (2.30, 16.50, H * 0.86)), (tR + 0.62, (2.22, 17.05, H * 0.87)), (tV - 0.06, (2.16, 17.22, H * 0.885)), (tV + 0.14, (2.12, 17.24, H * 0.82)),
           (tV + 0.36, (1.78, 17.36, H * 0.815)), (tE - 0.20, (1.16, 17.66, H * 0.755)), (tE, (cx, cy, H * 0.68)), (tE + 0.16, (cx - 0.06, cy, H * 0.675)), (tE + 0.60, (cx + 0.06, cy - 0.04, H * 0.79)),
           (tE + 1.5, (cx + 0.34, cy - 0.14, H * 0.94)), (DUR, (cx + 0.36, cy - 0.16, H * 0.96))]
    yaw = [(0, YF - 0.03), (tV + 0.12, YF), (tE - 0.20, YF - 0.62), (tE, YF - 0.50), (tE + 0.6, YF - 0.15), (DUR, YF - 0.30)]
    lean = [(0, 0.26), (tV, 0.28), (tE - 0.15, 0.40), (tE, 0.50), (tE + 0.2, 0.52), (tE + 1.0, 0.24), (tE + 1.8, 0.14), (DUR, 0.12)]
    twist = [(0, 0), (tE - 0.24, -0.42), (tE, -0.10), (tE + 0.25, 0.16), (tE + 1.0, 0.0), (DUR, 0.0)]
    side = [(0, 0), (tE - 0.15, -0.10), (tE, -0.22), (tE + 0.2, -0.20), (tE + 0.7, 0)]
    set_path(b, pel, yaw, lean, twist, side)
    alive(b, 4, [(tE, 0.8)])
    st = [('L', tR + 0.02, tR + 0.24, (2.62, 16.66), YF + 0.12, 0.05), ('R', tR + 0.24, tR + 0.48, (2.00, 16.98), YF - 0.15, 0.05), ('L', tR + 0.50, tR + 0.74, (2.56, 17.22), YF + 0.15, 0.05),
          ('R', tV - 0.10, tV + 0.06, (1.86, 17.26), YF - 0.18, 0.045), ('L', tV - 0.10, tV + 0.07, (2.50, 17.24), YF + 0.15, 0.045),
          # reads the ball, pushes off the left foot, long step with the right one
          ('R', tV + 0.20, tV + 0.38, (1.36, 17.50), YF - 0.85, 0.05), ('L', tV + 0.40, tV + 0.57, (1.30, 17.66), YF - 0.40, 0.05),
          ('R', tE - 0.24, tE - 0.03, (cx - 0.46, cy + 0.02), YF - 1.10, 0.07), ('L', tE + 0.40, tE + 0.66, (cx + 0.42, cy - 0.14), YF - 0.20, 0.05), ('R', tE + 0.72, tE + 1.02, (cx + 0.12, cy - 0.10), YF - 0.35, 0.06), ('L', tE + 1.10, tE + 1.36, (cx + 0.62, cy - 0.20), YF + 0.05, 0.05)]
    b.plan_feet(st, {'L': ((x + 0.30, y), YF + 0.18), 'R': ((x - 0.30, y), YF - 0.18)})
    ready_paddle(b)
    vo = vel_after(tE)
    stroke(b, tE, [(-0.46, (0.06, 0.40, H * 1.0), (-0.18, 0.34, 1.0), READY_N), (-0.20, (0.66, 0.02, 0.74), (0.85, -0.05, 0.10), (0.15, 1.0, 0.2)), (0.0, (0.92, 0.20, 0.46), (0.95, 0.15, -0.28), (-0.15, 1.0, 0.2)),
                   (0.12, (0.84, 0.36, 0.50), (0.90, 0.32, -0.20), (-0.3, 1.0, 0.3)), (0.40, (0.56, 0.48, 0.74), (0.70, 0.55, 0.20), (-0.4, 0.9, 0.3)), (1.0, (0.10, 0.42, H * 0.95), (-0.18, 0.34, 1.0), READY_N)],
           pE, unit(vo), w_rise=0.18, w_fall=0.12, fade=(0.12, 0.45), snap=2.2)
    relax(b, tE + 1.2)
    common(b)
    free_hand(b, tE - 0.52, tE + 0.55, -0.44, 0.30, 0.16, rise=0.42)
    free_hand(b, tE + 1.0, DUR + 2, -0.30, 0.04, -0.16, rise=0.5)
    k = smooth01((T - (tE + 1.5)) / 0.5)[:, None]
    b.look[:] = b.look * (1 - k) + np.array([-1.9, 17.4, 1.60]) * k
    return b


def build():
    bodies = [server(), partner_net(), receiver(), receiver_partner()]
    for b in bodies:
        b.solve()
    return bodies


def save(bodies, out):
    players, pad = {}, {}
    for b in bodies:
        feet = np.zeros((N, 2, 4))
        for j, s in enumerate('LR'):
            feet[:, j, :2] = b.feet[s][:, :2]
            feet[:, j, 3] = b.support[s]
        players[b.pid] = PlayerAnim(b.team, 'e2a-off-v32', b.sc, b.q, b.H[:, 0], feet=feet, hands=dict(b.hands), source='padel-body-v1')
        C, A, Nn, _ = b.paddle_world()
        pad[b.pid] = {'C': np.round(C, 4).ravel().tolist(), 'A': np.round(A, 4).ravel().tolist(), 'N': np.round(Nn, 4).ravel().tolist()}
    ball = POS.copy()
    m = T < tD - 1e-9
    ball[m] = bodies[0].joints()['palmL'][m] + [0, 0, 0.045]
    # the last frames before the release run into the release point
    k = smooth01((T - (tD - 0.15)) / 0.15)[:, None]
    ball[m] = (ball * (1 - k) + POS * k)[m]
    holder = rle([('S1' if t < tD else None) for t in T])
    flight = rle([None if t < tD else 'free' for t in T])
    # the ball four times as fine as the bodies: slow motion needs the true curve and the true turning points
    f240 = 240
    t240 = np.arange(int(DUR * f240) + 1) / f240
    b240 = np.stack([np.interp(t240, T, ball[:, j]) for j in range(3)], -1)
    for ts, ps, t0, t1 in DENSE:
        m = (t240 >= t0 - 1e-9) & (t240 <= t1 + 1e-9)
        for j in range(3):
            b240[m, j] = np.interp(t240[m], ts, ps[:, j])
    extra = {'padel': {'ball': {'fps': f240, 'pos': np.round(b240, 4).ravel().tolist()}, 'look': {b.pid: np.round(b.look, 3).ravel().tolist() for b in bodies}, 'events': EVENTS, 'hits': {k: [float(v[0]), [float(x) for x in v[1]]] for k, v in HITS.items()}, 'meet': tE + 2.35, 'tap': TAP.tolist(),
                       'paddles': pad, 'labels': {b.pid: b.label for b in bodies}, 'sc': {b.pid: b.sc for b in bodies}}}
    A_ = Anim('padel001', FPS, DUR, players, BallAnim(ball.astype(float), holder, flight), engine='e2a-padel-body-v1', bones=BONES, extra=extra)
    A_.save(out)
    return A_


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'template', 'public', 'padel', 'padel001.anim.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    save(build(), out)
    for k, (t, p) in HITS.items():
        print(f'{k:7s} t={t:.3f} p={np.round(p, 2)}')
    for e in EVENTS:
        print(f"  {e['t']:.3f} {e['k']:6s} {e['surf']:5s} {np.round(e['p'], 2)}")
    print('saved', out)
