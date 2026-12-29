"""E2A Padel Studio · play 002: serve to the side glass -> return under pressure -> backhand volley between both rivals -> forced error.
Same tactical sequence and clock as play 001, new bodies: every stroke has its own mechanics and all four players react to every ball.

    python3 tools/padel/play002.py [out.anim.json] [S1 S2 R1 R2]

S1 server (orange), S2 his partner at the net, R1 receiver (petrol), R2 his partner. All four are right-handed for the whole take."""
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):        # four players in four processes: one core each
    os.environ.setdefault(_k, '1')
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'motion'))
import ball as B  # noqa: E402
from court import BALL_R, SL_NEAR  # noqa: E402
from player import READY, Player  # noqa: E402
from rally import Rally  # noqa: E402
from skeleton import BONES, FPS, HALF_T, UP, bump, gauss, mono_cubic, qmul, qrot, smooth01, unit  # noqa: E402
from anim import Anim, BallAnim, PlayerAnim, rle  # noqa: E402

DUR = 11.0
N = int(round(DUR * FPS)) + 1
T = np.arange(N) / FPS
PI = np.pi
D = np.radians
YN, YF = PI / 2, -PI / 2                      # the near team looks to +y, the far team to -y

# ================================================================= 1. one ball
SERVE_XY, SERVE_T = (-4.02, 15.55), 1.04
P_VOL, RET_T = np.array([1.62, 7.42, 1.02]), 1.02
VOL_XY, VOL_T = (0.18, 15.95), 0.64


def build_rally():
    r = Rally()
    tD, pD = 2.60, np.array([2.40, 2.42, 1.12])
    ts, ps, e = r.leg(tD, pD, [0.02, -0.08, -1.7], 1.5)
    b = e[0]['t']
    i = np.where((ts > b + 0.2) & (np.gradient(ps[:, 2]) < 0))[0][0] + 24
    tS, pS = r.on_grid(ts, ps, ts[i])
    r.hits['drop'] = (tD, pD)
    r.add('drop', ts, ps, e, tD, tS)
    r.hits['serve'] = (tS, pS)
    ts, ps, e = r.leg(tS, pS, B.solve(pS, SERVE_XY, SERVE_T), 1.6)
    tw = [k for k in e if k['k'] == 'wall'][0]['t']
    i = np.where((ts > tw + 0.08) & (ps[:, 2] < 0.80) & (np.gradient(ps[:, 2]) < 0))[0][0]
    tR, pR = r.on_grid(ts, ps, ts[i])
    r.add('serve', ts, ps, e, tS, tR)
    r.hits['return'] = (tR, pR)
    tV = tR + round(RET_T * 60) / 60
    ts, ps, e = r.leg(tR, pR, B.solve_to_point(pR, P_VOL, tV - tR), tV - tR + 0.01)
    r.add('return', ts, ps, e, tR, tV)
    r.hits['volley'] = (tV, P_VOL)
    ts, ps, e = r.leg(tV, P_VOL, B.solve(P_VOL, VOL_XY, VOL_T), 1.4)
    b2 = [k for k in e if k['k'] == 'bounce'][0]['t']
    tE, pE = r.on_grid(ts, ps, b2 + 0.185 + 0.004)
    r.add('volley', ts, ps, e, tV, tE)
    r.hits['error'] = (tE, pE)
    ts, ps, e = r.leg(tE, pE, B.solve_to_point(pE, np.array([0.62, 10.04, 0.50]), 0.70), DUR - tE + 0.1)
    r.add('error', ts, ps, e, tE, DUR + 0.05)
    return r


RALLY = build_rally()
EVENTS, HITS = RALLY.events, RALLY.hits
tD, pD = HITS['drop']
tS, pS = HITS['serve']
tR, pR = HITS['return']
tV, pV = HITS['volley']
tE, pE = HITS['error']
POS = RALLY.pos(T)
# before the drop the ball lies in the fingers of the server's left hand
HOLD = mono_cubic([(0.0, (2.27, 2.52, 1.03)), (0.8, (2.28, 2.51, 1.02)), (1.5, (2.30, 2.50, 1.05)), (tD - 0.32, (2.38, 2.44, 1.20)), (tD - 0.08, (2.40, 2.42, 1.155)), (tD, pD)], T)
POS[T < tD - 1e-9] = HOLD[T < tD - 1e-9]
tT = tE + 2.40                                   # the winners touch rackets
TAP = np.array([0.02, 7.30, 1.22])


def polar(a):
    return np.array([np.cos(a), np.sin(a)])


def around(ball, yaw, r, f):
    """where the hips are when the ball is r to the right and f in front of them, looking to yaw"""
    F = polar(yaw)
    return np.array(ball[:2]) - np.array([F[1], -F[0]]) * r - F * f


def hit(p, name, face, tangent=(0, 0, 0), open_=0.0):
    """the centre of the struck face meets the ball: position, normal and speed follow from the change of velocity of the ball"""
    t, c = HITS[name]
    n, v = RALLY.impact(name, tangent=tangent)
    if open_:
        n = unit(n + UP * open_)
    p.hit(t, np.asarray(c) - n * (BALL_R + HALF_T), n * face, v)
    p.hitinfo = getattr(p, 'hitinfo', []) + [(name, t, n, v)]


def eyes(p, *spots):
    """the ball, except in windows [(t0, t1, point)] in which something else is looked at"""
    p.look[:] = POS
    for t0, t1, q in spots:
        k = (smooth01((T - t0) / 0.30) * (1 - smooth01((T - t1) / 0.30)))[:, None]
        p.look[:] = p.look * (1 - k) + np.asarray(q, float) * k


def stop(p, *spots):
    pass


RD = (READY['C'], READY['A'], READY['N'])


# ================================================================= 2. strokes (shoulder frame: right, forward, up)
def serve_stroke(p, t):
    """underarm serve: racket back and up on the forehand side, drops under the ball, open face, long finish towards the target"""
    p.racket(t, [(-1.60, (0.24, 0.50, -0.42), (-0.25, 0.92, 0.30), (-0.85, -0.10, 0.45), 1.3), (-1.05, (0.26, 0.48, -0.40), (-0.10, 0.92, 0.35), (-0.80, 0.0, 0.55), 1.3),
                 (-0.74, (0.54, 0.16, -0.32), (0.62, 0.30, 0.55), (-0.35, 0.72, 0.55), 1.3), (-0.42, (0.76, -0.14, -0.30), (0.70, -0.52, 0.36), (0.25, 0.68, 0.55), 1.0),
                 (-0.18, (0.76, 0.06, -0.58), (0.78, -0.38, -0.42), (0.34, 0.80, 0.12), 1.3), (0.0, (0.48, 0.32, -0.70), (0.66, 0.22, -0.66), (0.0, 0.95, 0.3), 2.0),
                 (0.14, (0.12, 0.72, -0.34), (0.20, 0.92, 0.10), (-0.50, 0.40, 0.70), 1.6), (0.30, (-0.16, 0.56, 0.02), (-0.45, 0.55, 0.70), (-0.75, 0.0, 0.62), 1.2),
                 (0.62, *RD, 1.2)], fade=(0.35, 0.25))


def forehand(p, t, reach=0.0, w=1.0):
    """compact forehand after the glass: unit turn with the head of the racket up, drop, meet the ball in front, short finish over the left side"""
    p.racket(t, [(-0.92, *RD, 1.0), (-0.66, (0.46, 0.34, -0.06), (0.34, 0.14, 0.92), (-0.20, 0.96, 0.10), 1.0), (-0.40, (0.66, 0.06, 0.02), (0.36, -0.20, 0.90), (0.16, 0.96, 0.15), 1.0),
                 (-0.16, (0.70, -0.02, -0.40), (0.84, -0.34, -0.06), (0.16, 0.96, 0.10), 1.3), (0.0, (0.62 + reach, 0.40, -0.54), (0.88, 0.30, -0.20), (-0.15, 1.0, 0.2), 2.0),
                 (0.13, (0.34, 0.72, -0.30), (0.55, 0.78, 0.15), (-0.55, 0.80, 0.25), 1.5), (0.30, (-0.10, 0.58, 0.02), (-0.30, 0.55, 0.78), (-0.88, 0.40, 0.10), 1.1),
                 (0.62, *RD, 1.0)], fade=(0.16, 0.24), w=w)


def backhand_volley(p, t):
    """turn, racket up beside the left shoulder with the left hand on its throat, one step, short punch from high to low, firm wrist"""
    p.racket(t, [(-0.62, *RD, 1.0), (-0.34, (-0.20, 0.34, -0.02), (-0.42, 0.12, 0.90), (-0.70, -0.66, -0.12), 1.0), (-0.16, (-0.30, 0.33, 0.00), (-0.48, 0.02, 0.88), (-0.62, -0.76, -0.12), 1.0),
                 (0.0, (-0.28, 0.58, -0.28), (-0.62, 0.42, 0.66), (-0.50, -0.85, -0.15), 1.6), (0.13, (-0.12, 0.72, -0.40), (-0.50, 0.68, 0.52), (-0.48, -0.84, -0.22), 1.3),
                 (0.32, (0.00, 0.60, -0.28), (-0.32, 0.55, 0.78), (-0.72, -0.10, 0.0), 1.2), (0.62, *RD, 1.0)], fade=(0.16, 0.24))


def low_reach(p, t):
    """a ball that is almost gone: the arm goes out long and low, the face only blocks"""
    p.racket(t, [(-0.52, *RD, 1.0), (-0.24, (0.60, 0.16, -0.42), (0.80, 0.12, 0.25), (-0.05, 0.95, 0.25), 1.2), (0.0, (0.90, 0.28, -0.70), (0.90, 0.20, -0.36), (-0.1, 0.98, 0.15), 2.0),
                 (0.14, (0.76, 0.48, -0.62), (0.82, 0.48, -0.28), (-0.35, 0.90, 0.25), 1.4), (0.45, (0.48, 0.50, -0.50), (0.55, 0.78, 0.0), (-0.75, 0.55, 0.25), 1.2), (1.05, (0.26, 0.50, -0.42), (0.0, 0.96, 0.10), (-0.95, 0.0, 0.2), 1.2)],
             fade=(0.16, 0.50))


def hang(p, t0, t1=DUR + 2, side=0.30):
    """the point is over: racket low beside the thigh, left arm loose"""
    p.racket(t0, [(0.0, (side + 0.06, 0.34, -0.62), (0.05, 0.80, -0.58), (-1.0, 0.05, 0.08), 1.2), (t1 - t0, (side + 0.06, 0.34, -0.62), (0.05, 0.80, -0.58), (-1.0, 0.05, 0.08), 1.2)], fade=(0.75, 0.2))
    p.left(t0, [(0.0, (-0.32, 0.12, -0.52), (0.9, 0.1, -0.2), 1.6), (t1 - t0, (-0.32, 0.12, -0.52), (0.9, 0.1, -0.2), 1.6)], fade=(0.7, 0.2))


# ================================================================= 3. the four players
def server():
    p = Player('S1', 'O', N, 'server', 1)
    aim = np.arctan2(SERVE_XY[1] - pS[1], SERVE_XY[0] - pS[0])                    # 116 deg
    a = polar(aim)
    y0 = aim - D(62)
    hc = around(pS, aim - D(30), 0.56, 0.30)                                       # hips at the strike
    c = hc - a * 0.10
    va = np.arctan2(VOL_XY[1] - pV[1], VOL_XY[0] - pV[0])                          # direction of the volley
    vy = va + D(24)
    hv = around(pV, vy, -0.36, 0.52)
    sp = tR + 0.02                                                                 # lands when the receiver has struck
    w = lambda q, h: (float(q[0]), float(q[1]), h)
    pel = [(0.0, w(c + a * 0.02, 0.945)), (tD - 0.9, w(c + a * 0.02, 0.94)), (tD - 0.15, w(c - a * 0.05, 0.915)), (tS - 0.36, w(c - a * 0.08, 0.86)), (tS - 0.08, w(hc - a * 0.02, 0.805)),
           (tS + 0.04, w(hc + a * 0.08, 0.815)), (tS + 0.30, (hc[0] - 0.02, hc[1] + 0.52, 0.88)), (tS + 0.62, (1.84, 3.62, 0.90)), (sp - 0.30, (1.95, 4.98, 0.895)), (sp, (2.00, 5.66, 0.86)),
           (sp + 0.24, (2.02, 5.98, 0.835)), (sp + 0.52, (2.08, 6.42, 0.845)), (tV - 0.18, w(hv + [-0.02, -0.20], 0.835)), (tV, w(hv, 0.82)), (tV + 0.22, w(hv + [-0.03, 0.14], 0.84)),
           (tV + 0.60, (2.02, 7.42, 0.875)), (tE + 0.20, (1.90, 7.38, 0.885)), (tE + 0.85, (1.72, 7.34, 0.955)), (tT - 0.55, (0.98, 7.18, 0.975)), (tT, (0.66, 7.10, 0.97)), (tT + 0.45, (0.68, 7.02, 0.975)),
           (tT + 1.05, (0.86, 6.50, 0.965)), (DUR, (1.05, 5.55, 0.965))]
    p.path(pel, [(0.0, y0), (tD, y0 - D(4)), (tS - 0.40, y0 - D(12)), (tS - 0.05, aim - D(34)), (tS + 0.12, aim - D(12)), (tS + 0.45, YN + 0.05), (sp - 0.1, YN), (tV - 0.40, YN + 0.12), (tV - 0.12, vy - 0.02), (tV + 0.05, vy),
                  (tV + 0.50, YN + 0.06), (tE + 0.60, YN), (tE + 1.25, YN + 1.0), (tT, YN + 1.32), (tT + 0.30, YN + 1.36), (tT + 1.00, YN + 2.70), (DUR, YN + 3.05)],
           [(0, 0.13), (tD - 0.3, 0.17), (tS - 0.35, 0.30), (tS, 0.42), (tS + 0.35, 0.26), (sp - 0.2, 0.20), (sp + 0.2, 0.30), (tV - 0.1, 0.30), (tV, 0.32), (tV + 0.5, 0.24), (tE + 0.7, 0.10), (tT, 0.05), (DUR, 0.04)],
           [(0, -0.02), (tD - 0.2, -0.06), (tS - 0.42, -0.62), (tS - 0.16, -0.34), (tS, 0.02), (tS + 0.18, 0.42), (tS + 0.52, 0.04), (sp, 0.0), (tV - 0.42, 0.14), (tV - 0.18, 0.62), (tV, 0.42), (tV + 0.16, 0.20), (tV + 0.55, 0.0), (DUR, 0.0)],
           [(0, 0.0), (tS - 0.3, -0.05), (tS, -0.14), (tS + 0.35, 0.0), (tV - 0.1, 0.06), (tV, 0.08), (tV + 0.4, 0.0)])
    p.idle([(tS, 1.0), (tV, 0.8), (tT, 0.6)])
    # feet: sideways behind the service line; the right foot comes through after the strike
    fL, fR = c + a * 0.31, c - a * 0.31
    p.start = {'L': (tuple(fL), aim - D(30)), 'R': (tuple(fR), aim - D(88))}
    assert max(fL[1], fR[1]) + 0.16 < SL_NEAR, 'the server stands behind the service line'
    p.pivot('R', tS - 0.24, tS + 0.02, aim - D(48), heel=0.62)
    p.pivot('L', tS - 0.06, tS + 0.14, aim - D(8), heel=0.10)
    p.step('R', tS + 0.05, tS + 0.35, (hc[0] + 0.12, hc[1] + 0.92), YN - 0.05, 0.10, 'heel')
    p.run('L', tS + 0.27, sp - 0.17, 0.238, 0.20, lift=0.12, swing=1.12, land='fore')
    p.alert[:] = np.clip(0.3 + 0.7 * smooth01((T - tS) / 0.3) * (1 - smooth01((T - tE - 0.6) / 0.5)), 0, 1)
    c1 = np.array([2.02, 5.88])
    p.split(sp, c1 + [-0.31, 0.03], c1 + [0.31, -0.02], YN + 0.16, YN - 0.16, air=0.16)
    # to the volley: right foot, left foot behind it, long step with the right one across towards the ball
    p.follow(sp + 0.20, tV - 0.24, width=0.46, front=(0.05, 0.05))
    p.step('R', tV - 0.22, tV - 0.02, hv + polar(va + D(4)) * 0.44 + [0.02, 0], vy - D(8), 0.07, 'heel')
    p.follow(tV + 0.20, tE + 0.70, width=0.58)
    p.gait[:] = 1 - np.maximum(bump(T, tS, 0.8, 0.4), bump(T, tV, 0.5, 0.5)) - 0.4 * smooth01((T - tE) / 0.8) * 1
    p.gait[:] = np.clip(p.gait, 0, 1)
    p.run('R', tE + 0.72, tT - 0.10, 0.44, 0.19, lift=0.055, swing=0.84)
    p.follow(tT + 0.22, DUR + 0.3, width=0.24, toe=0.05, thr=0.16, gap=0.05, lift=0.06, land='heel')
    serve_stroke(p, tS)
    hit(p, 'serve', 1, tangent=(0, 0, -1.2))
    backhand_volley(p, tV)
    hit(p, 'volley', -1, tangent=(0, 0, -1.6), open_=0.05)
    # left arm: the ball until it is let go, balance in the serve, in the run, behind the volley, then the fist
    p.ballhand[:] = 1 - smooth01((T - tD) / 0.05)
    p.left(0.0, [(-1.0, (-0.10, 0.45, -0.35), (0.4, 0, 0.9), 1.0), (tD, (-0.02, 0.46, -0.30), (0.4, 0, 0.9), 1.0), (tD + 0.16, (-0.16, 0.50, -0.28), (0.3, 0.2, 0.9), 1.4), (tS - 0.12, (-0.36, 0.44, -0.20), (0.5, 0.2, -0.7), 1.5),
                 (tS + 0.08, (-0.42, 0.18, -0.26), (0.7, 0.0, -0.6), 1.5), (tS + 0.34, (-0.36, 0.10, -0.40), (0.8, 0.0, -0.5), 1.5), (tS + 0.60, (-0.28, 0.36, -0.30), (0.8, 0.0, -0.4), 1.5), (tS + 0.86, (-0.30, 0.16, -0.42), (0.8, 0.0, -0.4), 1.5),
                 (sp + 0.02, (-0.26, 0.40, -0.24), (0.7, 0.1, -0.5), 1.2)], fade=(0.05, 0.30))
    p.left(tV, [(-0.13, (-0.38, 0.22, -0.10), (0.4, 0.4, -0.7), 1.3), (0.0, (-0.52, 0.02, -0.14), (0.4, 0.6, -0.6), 1.3), (0.16, (-0.56, -0.10, -0.22), (0.4, 0.6, -0.6), 1.4), (0.52, (-0.26, 0.36, -0.24), (0.7, 0.1, -0.5), 1.2)], fade=(0.10, 0.26))
    hang(p, tE + 0.62, tT - 0.30)
    p.racket(tT, [(-0.75, (0.12, 0.44, -0.30), (-0.10, 0.62, 0.75), (-0.85, 0.5, 0.0), 1.2), (0.0, (0.18, 0.55, -0.14), (-0.10, 0.55, 0.82), (-0.94, 0.34, 0.0), 1.5), (0.42, (0.22, 0.46, -0.34), (0.0, 0.80, 0.50), (-0.7, 0.6, 0.0), 1.4)], fade=(0.40, 0.40))
    hang(p, tT + 0.30)
    p.left(tE, [(0.95, (-0.18, 0.40, -0.18), (0.9, -0.3, 0.1), 1.0), (1.20, (-0.20, 0.34, -0.10), (0.9, -0.4, 0.1), 0.8), (1.36, (-0.22, 0.36, -0.30), (0.9, -0.3, 0.1), 0.8), (1.80, (-0.30, 0.22, -0.48), (0.9, 0, 0), 1.4)], fade=(0.30, 0.40))
    p.fist = bump(T, tE + 1.22, 0.30, 0.45)
    eyes(p, (0.55, 1.35, (-3.4, 17.2, 1.0)), (tE + 0.95, tT + 0.20, (-0.62, 7.40, 1.58)), (tT + 0.50, DUR + 1, (1.1, 2.0, 1.35)))
    p.tap = (tT, TAP, np.array([-0.30, -0.95, 0.0]))
    return p


def partner_net():
    p = Player('S2', 'O', N, 'server partner', 2)
    x, y = -2.30, 7.50
    pel = [(0, (x, y, 0.885)), (tS - 0.1, (x, y - 0.02, 0.88)), (tS + 0.45, (x + 0.02, y - 0.12, 0.865)), (tR - 0.12, (x + 0.06, y - 0.12, 0.88)), (tR + 0.12, (x + 0.08, y - 0.12, 0.85)), (tR + 0.50, (-1.98, 7.46, 0.86)),
           (tV - 0.05, (-1.62, 7.62, 0.862)), (tV + 0.35, (-1.40, 7.80, 0.845)), (tE, (-1.28, 7.92, 0.85)), (tE + 0.30, (-1.26, 7.92, 0.87)), (tE + 0.95, (-1.22, 7.80, 0.955)), (tT - 0.55, (-0.86, 7.52, 0.975)), (tT, (-0.62, 7.46, 0.97)),
           (tT + 0.50, (-0.66, 7.36, 0.975)), (tT + 1.10, (-0.82, 6.70, 0.965)), (DUR, (-0.95, 5.80, 0.965))]
    p.path(pel, [(0, YN - 0.12), (tR - 0.3, YN - 0.02), (tR + 0.5, YN - 0.16), (tV, YN - 0.12), (tV + 0.35, YN - 0.02), (tE + 0.6, YN - 0.05), (tE + 1.30, YN - 1.05), (tT, YN - 1.40), (tT + 0.34, YN - 1.44), (tT + 1.05, YN - 2.70), (DUR, YN - 3.0)],
           [(0, 0.27), (tR, 0.29), (tR + 0.2, 0.32), (tE, 0.29), (tE + 0.9, 0.10), (tT, 0.05), (DUR, 0.04)], [(0, 0.0), (tR - 0.1, 0.10), (tR + 0.5, -0.06), (tV + 0.1, -0.12), (tV + 0.5, 0.0), (DUR, 0.0)])
    p.idle([(tT, 0.6)])
    p.ready((0.0, tS - 0.05, 1.45, 0.017, 0.4), (5.35, 6.7, 1.5, 0.010, 2.0))
    p.start = {'L': ((x - 0.30, y + 0.04), YN + 0.18), 'R': ((x + 0.30, y - 0.02), YN - 0.18)}
    st = p.step
    st('R', 1.18, 1.38, (x + 0.34, y + 0.02), YN - 0.20, 0.035, 'fore'), st('L', 1.62, 1.82, (x - 0.27, y - 0.01), YN + 0.14, 0.035, 'fore')
    # reads the serve: gives half a step, splits with the return, closes the middle with his partner's volley
    st('L', tS + 0.12, tS + 0.34, (x - 0.30, y - 0.10), YN + 0.16, 0.045), st('R', tS + 0.40, tS + 0.62, (x + 0.36, y - 0.12), YN - 0.16, 0.045)
    p.split(tR + 0.05, (x - 0.24, y - 0.10), (x + 0.40, y - 0.12), YN + 0.16, YN - 0.20, air=0.15, sink=0.045)
    p.follow(tR + 0.26, tE + 0.66, width=0.60)
    p.run('L', tE + 0.74, tT - 0.12, 0.44, 0.19, lift=0.055, swing=0.84)
    p.follow(tT + 0.22, DUR + 0.3, width=0.24, toe=0.05, thr=0.16, gap=0.05, lift=0.06, land='heel')
    p.alert[:] = 1 - smooth01((T - tE - 0.6) / 0.5)
    p.gait[:] = 0.6
    # the racket is never parked: up a little with the return, down with the ball of his partner
    p.racket(0, [(-1, (0.06, 0.48, -0.14), (-0.22, 0.36, 0.92), RD[2]), (tR - 0.1, (0.05, 0.47, -0.16), (-0.20, 0.40, 0.90), RD[2]), (tR + 0.25, (0.02, 0.50, -0.06), (-0.26, 0.34, 0.92), RD[2]), (tV - 0.2, (0.08, 0.49, -0.12), (-0.12, 0.42, 0.90), (-0.72, 0.68, 0)),
                 (tV + 0.35, (0.10, 0.50, -0.08), (-0.10, 0.38, 0.92), (-0.66, 0.74, 0)), (tE + 0.3, (0.06, 0.48, -0.14), (-0.2, 0.4, 0.9), RD[2]), (tE + 0.8, (0.08, 0.46, -0.24), (-0.1, 0.5, 0.8), RD[2])], fade=(0.1, 0.3))
    hang(p, tE + 0.70, tT - 0.32)
    p.racket(tT, [(-0.75, (0.12, 0.44, -0.30), (-0.10, 0.62, 0.75), (-0.85, 0.5, 0.0), 1.2), (0.0, (0.18, 0.55, -0.14), (-0.10, 0.55, 0.82), (-0.94, 0.34, 0.0), 1.5), (0.42, (0.22, 0.46, -0.34), (0.0, 0.80, 0.50), (-0.7, 0.6, 0.0), 1.4)], fade=(0.40, 0.40))
    hang(p, tT + 0.34)
    p.fist = np.zeros(N)
    # he does not turn round for the serve: he watches the receiver, the ball when it comes past him
    eyes(p, (-1, tS + 0.30, (-2.7, 18.0, 1.15)), (tV - 0.42, tV + 0.02, (0.2, 17.0, 1.0)), (tE + 1.05, tT + 0.24, (0.66, 7.12, 1.62)), (tT + 0.95, DUR + 1, (-0.6, 2.0, 1.35)))
    p.tap = (tT, TAP, np.array([0.30, 0.95, 0.0]))
    return p


def receiver():
    p = Player('R1', 'X', N, 'receiver', 3)
    x, y = -2.62, 18.05
    aim = np.arctan2(P_VOL[1] - pR[1], P_VOL[0] - pR[0])                           # -61 deg
    yc = aim - D(34)
    hc = around(pR, yc, 0.60, 0.40)
    F, Rr = polar(yc), np.array([polar(yc)[1], -polar(yc)[0]])
    w = lambda q, h: (float(q[0]), float(q[1]), h)
    sp = tS + 0.04
    pel = [(0, (x, y, 0.885)), (sp - 0.18, (x, y - 0.01, 0.885)), (sp + 0.14, (x - 0.06, y + 0.02, 0.845)), (sp + 0.42, (x - 0.46, y + 0.26, 0.86)), (tR - 0.55, w(hc + [0.30, -0.12], 0.86)), (tR - 0.26, w(hc + [0.06, 0.05], 0.815)),
           (tR - 0.08, w(hc + F * -0.05, 0.79)), (tR + 0.06, w(hc + F * 0.08, 0.80)), (tR + 0.32, w(hc + F * 0.24 + [0.10, 0], 0.855)), (tR + 0.66, (-3.22, 18.30, 0.875)), (tV - 0.12, (-2.72, 17.82, 0.875)),
           (tV + 0.12, (-2.52, 17.66, 0.85)), (tV + 0.40, (-2.10, 17.58, 0.835)), (tE - 0.02, (-1.84, 17.58, 0.845)), (tE + 0.35, (-1.78, 17.60, 0.865)), (tE + 1.0, (-1.80, 17.60, 0.95)), (tE + 2.0, (-1.76, 17.55, 0.97)), (DUR, (-1.70, 17.45, 0.965))]
    p.path(pel, [(0, YF + 0.04), (sp + 0.10, YF), (sp + 0.42, YF - 0.42), (tR - 0.60, YF - 0.62), (tR - 0.30, aim - D(60)), (tR - 0.06, yc - D(6)), (tR + 0.10, aim - D(12)), (tR + 0.40, YF + 0.16), (tV - 0.1, YF + 0.05), (tV + 0.30, YF + 0.34),
                  (tE, YF + 0.42), (tE + 0.9, YF + 0.46), (tE + 1.8, YF + 0.75), (DUR, YF + 0.85)],
           [(0, 0.28), (sp + 0.1, 0.33), (sp + 0.5, 0.27), (tR - 0.3, 0.30), (tR, 0.38), (tR + 0.35, 0.25), (tV + 0.1, 0.32), (tE, 0.31), (tE + 1.0, 0.13), (tE + 2.0, 0.08), (DUR, 0.08)],
           [(0, 0), (sp + 0.3, -0.10), (tR - 0.62, -0.24), (tR - 0.34, -0.46), (tR - 0.12, -0.36), (tR, -0.10), (tR + 0.16, 0.36), (tR + 0.45, 0.12), (tV, 0.0), (tV + 0.34, 0.20), (tE, 0.14), (tE + 0.7, 0.0), (DUR, 0.0)],
           [(0, 0), (tR - 0.2, -0.05), (tR, -0.10), (tR + 0.4, 0)])
    p.idle([(tR, 0.9)])
    p.ready((0.0, tS - 0.12, 1.62, 0.019, 2.3))
    p.start = {'L': ((x + 0.31, y - 0.02), YF + 0.18), 'R': ((x - 0.31, y + 0.02), YF - 0.18)}
    st = p.step
    st('L', 1.05, 1.24, (x + 0.33, y + 0.02), YF + 0.14, 0.035), st('R', 1.40, 1.60, (x - 0.29, y - 0.01), YF - 0.20, 0.035), st('L', 2.30, 2.48, (x + 0.30, y - 0.03), YF + 0.16, 0.03)
    p.split(sp, (x + 0.33, y + 0.0), (x - 0.35, y + 0.02), YF + 0.16, YF - 0.30, air=0.16)
    # side steps that follow the ball into the corner, last two short, right foot behind the ball, left foot in front
    p.follow(sp + 0.13, tR - 0.44, width=0.56, front=(0.06, -0.02))
    st('R', tR - 0.42, tR - 0.27, hc + Rr * 0.10 - F * 0.24, aim - D(82), 0.045), st('L', tR - 0.25, tR - 0.08, hc - Rr * 0.22 + F * 0.36, aim - D(20), 0.055, 'heel')
    p.pivot('R', tR - 0.10, tR + 0.10, aim - D(42), heel=0.60)
    st('R', tR + 0.16, tR + 0.40, hc + F * 0.42 + Rr * 0.12 + [0.06, 0.0], YF + 0.10, 0.07)
    p.follow(tR + 0.40, tV - 0.10, width=0.44, quick=1.05)
    p.split(tV + 0.05, (-2.22, 17.60), (-2.86, 17.74), YF + 0.24, YF - 0.06, air=0.14, sink=0.04)
    # the ball goes through the middle: he starts, sees his partner, stops on the outside foot
    p.follow(tV + 0.20, DUR, width=0.58)
    p.gait[:] = 0.6 * (1 - bump(T, tR, 0.7, 0.4))
    p.alert[:] = 1 - smooth01((T - tE - 0.7) / 0.5)
    forehand(p, tR)
    hit(p, 'return', 1, tangent=(0, 0, 1.4))
    # the doubt: the racket starts towards his backhand and stays half way
    p.racket(tV, [(0.12, *RD), (0.42, (-0.12, 0.46, -0.24), (-0.55, 0.35, 0.70), (-0.86, 0.15, 0.0)), (tE - tV + 0.05, (-0.14, 0.46, -0.28), (-0.60, 0.40, 0.62), (-0.86, 0.10, 0.0)), (tE - tV + 0.60, (0.02, 0.47, -0.26), (-0.25, 0.60, 0.72), RD[2])], fade=(0.15, 0.30))
    hang(p, tE + 0.95)
    # left arm: leaves the racket early, points at the ball, balances away from it, comes back late
    p.left(tR, [(-0.72, (-0.06, 0.50, -0.16), (0.75, 0.2, -0.5), 1.2), (-0.36, (-0.24, 0.52, -0.12), (0.70, 0.3, -0.5), 1.2), (-0.12, (-0.38, 0.42, -0.12), (0.6, 0.3, -0.6), 1.2), (0.03, (-0.44, 0.26, -0.18), (0.5, 0.2, -0.8), 1.2),
                (0.20, (-0.42, 0.14, -0.26), (0.6, 0.2, -0.7), 1.3), (0.52, (-0.28, 0.34, -0.26), (0.7, 0.1, -0.6), 1.2)], fade=(0.20, 0.30))
    p.fist = np.zeros(N)
    eyes(p, (tE + 0.10, tE + 0.90, (0.95, 17.72, 1.05)), (tE + 1.9, DUR + 1, (0.9, 17.6, 1.45)))
    p.tap = None
    return p


def receiver_partner():
    p = Player('R2', 'X', N, 'receiver partner', 4)
    x, y = 2.35, 16.30
    aim = np.arctan2(10.04 - pE[1], 0.62 - pE[0])
    yc = aim - D(30)
    hc = around(pE, yc, 0.71, 0.32)
    F, Rr = polar(yc), np.array([polar(yc)[1], -polar(yc)[0]])
    w = lambda q, h: (float(q[0]), float(q[1]), h)
    pel = [(0, (x, y, 0.885)), (tS + 0.3, (x - 0.02, y + 0.02, 0.88)), (tR - 0.1, (2.28, 16.42, 0.885)), (tR + 0.14, (2.26, 16.50, 0.87)), (tR + 0.62, (2.18, 17.00, 0.88)), (tV - 0.10, (2.12, 17.20, 0.885)), (tV + 0.12, (2.08, 17.24, 0.85)),
           (tV + 0.36, (1.80, 17.34, 0.835)), (tE - 0.22, w(hc + [0.38, -0.06], 0.79)), (tE - 0.04, w(hc, 0.705)), (tE + 0.12, w(hc - [0.05, 0], 0.695)), (tE + 0.55, w(hc + [0.05, -0.02], 0.80)), (tE + 1.25, w(hc + [0.24, -0.10], 0.94)),
           (tE + 2.2, w(hc + [0.30, -0.14], 0.965)), (DUR, w(hc + [0.34, -0.16], 0.965))]
    p.path(pel, [(0, YF - 0.05), (tR + 0.2, YF - 0.02), (tV + 0.10, YF), (tE - 0.22, YF - 0.62), (tE, yc), (tE + 0.5, YF - 0.30), (tE + 1.4, YF - 0.35), (DUR, YF - 0.62)],
           [(0, 0.28), (tV, 0.30), (tE - 0.2, 0.40), (tE, 0.56), (tE + 0.2, 0.56), (tE + 0.7, 0.36), (tE + 1.4, 0.20), (tE + 2.4, 0.10), (DUR, 0.09)],
           [(0, 0), (tR + 0.3, 0.08), (tV, 0.0), (tE - 0.26, -0.40), (tE, -0.12), (tE + 0.25, 0.10), (tE + 1.0, 0.0), (DUR, 0.0)],
           [(0, 0), (tE - 0.2, -0.08), (tE, -0.24), (tE + 0.25, -0.20), (tE + 0.8, 0)])
    p.idle([(tE, 0.8)])
    p.ready((0.0, tS + 0.02, 1.36, 0.016, 4.4), (3.65, 4.75, 1.4, 0.010, 1.0))
    p.start = {'L': ((x + 0.30, y), YF + 0.18), 'R': ((x - 0.30, y), YF - 0.18)}
    st = p.step
    st('R', 0.80, 1.0, (x - 0.33, y + 0.03), YF - 0.14, 0.035), st('L', 1.95, 2.14, (x + 0.27, y + 0.03), YF + 0.20, 0.035)
    p.split(tS + 0.10, (x + 0.28, y + 0.05), (x - 0.34, y + 0.04), YF + 0.16, YF - 0.16, air=0.14, sink=0.04)
    st('L', tR - 0.62, tR - 0.42, (x + 0.22, y + 0.12), YF + 0.14, 0.04), st('R', tR - 0.36, tR - 0.16, (x - 0.38, y + 0.12), YF - 0.18, 0.04)
    # his partner is late: he gives ground, splits with the volley, reads the middle, pushes off the left foot, long last step
    p.follow(tR + 0.08, tV - 0.11, width=0.58)
    p.split(tV + 0.05, (2.42, 17.24), (1.78, 17.24), YF + 0.12, YF - 0.22, air=0.15, sink=0.045)
    st('R', tV + 0.20, tV + 0.38, (1.36, 17.44), YF - 0.80, 0.05), st('L', tV + 0.36, tV + 0.54, hc + [0.62, -0.10], YF - 0.45, 0.05)
    st('R', tE - 0.27, tE - 0.05, hc + Rr * 0.44 + F * 0.12, yc - D(32), 0.07, 'heel')
    p.pivot('L', tE - 0.12, tE + 0.10, YF - 0.75, heel=0.75)
    p.follow(tE + 0.42, DUR, width=0.52, thr=0.13)
    p.gait[:] = 0.4 * (1 - bump(T, tE, 0.6, 0.5))
    p.alert[:] = 1 - smooth01((T - tE - 0.8) / 0.5)
    low_reach(p, tE)
    hit(p, 'error', 1)
    hang(p, tE + 1.05)
    p.left(tE, [(-0.40, (-0.26, 0.42, -0.12), (0.3, 0.2, -0.9), 1.2), (-0.10, (-0.50, 0.24, -0.02), (0.3, 0.2, -0.9), 1.3), (0.10, (-0.54, 0.10, 0.0), (0.3, 0.2, -0.9), 1.3), (0.50, (-0.42, 0.20, -0.30), (0.6, 0.2, -0.7), 1.4), (1.05, (-0.32, 0.14, -0.50), (0.9, 0.1, -0.2), 1.5)], fade=(0.18, 0.4))
    p.fist = np.zeros(N)
    eyes(p, (tE + 1.35, DUR + 1, (-1.75, 17.5, 1.55)))
    p.tap = None
    return p


MAKE = {'S1': server, 'S2': partner_net, 'R1': receiver, 'R2': receiver_partner}


def make(pid, log=None):
    p = MAKE[pid]()
    p.body()
    if p.tap:
        t, c, n = p.tap
        p.hit(t, np.asarray(c) - unit(n) * (HALF_T + 0.001), n, np.zeros(3))
    p.arms(ball=POS if pid == 'S1' else None, log=log)
    return p


def _one(pid):
    t0, out = time.time(), []
    p = make(pid, out.append)
    return pid, p, out, time.time() - t0


def build(ids=('S1', 'S2', 'R1', 'R2')):
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(_one, ids))
    for pid, _, out, dt in res:
        print(pid, f'{dt:.1f}s', *out)
    return [r[1] for r in res]


def save(players, out):
    sys.path.insert(0, os.path.join(HERE, '..', 'gev2', 'motion'))
    from layers import morphs
    P, pad = {}, {}
    for p in players:
        feet = np.zeros((N, 2, 4))
        for j, s in enumerate('LR'):
            feet[:, j, :2] = p.ball[s][:, :2]
            feet[:, j, 3] = p.sup[s]
        names = [c['name'] for c in p.sk.rig.raw['correctives']]
        thr = p.throat * (1 - p.ballhand)
        hands = {'pala.R': np.ones(N), 'bola.L': p.ballhand, 'puno.L': p.fist * (1 - thr), 'libre.L': np.clip(1 - p.ballhand - p.fist * (1 - thr), 0, 1)}
        P[p.pid] = PlayerAnim(p.team, p.sk.path, p.sc, p.q, p.H[:, 0], feet=feet, morph=morphs(p.sk.rig, p.q, names), morph_names=names, hands=hands, source='padel-motion-v2')
        g, A, Nn, _ = p.racket_world()
        pad[p.pid] = {'P': np.round(g, 4).ravel().tolist(), 'A': np.round(A, 4).ravel().tolist(), 'N': np.round(Nn, 4).ravel().tolist()}
    ball = POS.copy()
    s1 = [p for p in players if p.pid == 'S1']
    if s1:                                                     # until it is let go the ball is where the fingers are
        p = s1[0]
        m = T < tD
        w = p.sk.rig.point(p.q, p.H, p.sc, 'hand.L', p.sk.tool['ball']['P'])
        k = smooth01((T - (tD - 0.12)) / 0.12)[:, None]
        ball[m] = (w * (1 - k) + POS * k)[m]
    t240 = np.arange(int(DUR * 960) + 1) / 960
    b240 = np.stack([np.interp(t240, T, ball[:, j]) for j in range(3)], -1)
    m = t240 >= tD
    b240[m] = RALLY.pos(t240[m])
    extra = {'padel': {'v': 2, 'ball': {'fps': 960, 'pos': np.round(b240, 4).ravel().tolist()}, 'look': {p.pid: np.round(p.look[::4], 3).ravel().tolist() for p in players}, 'lookStep': 4, 'drop': float(tD), 'events': EVENTS,
                       'hits': {k: [float(v[0]), [float(x) for x in v[1]]] for k, v in HITS.items()}, 'paddles': pad, 'labels': {p.pid: p.label for p in players}, 'sc': {p.pid: p.sc for p in players}}}
    A = Anim('padel002', FPS, DUR, P, BallAnim(ball, rle([('S1' if t < tD else None) for t in T]), rle([None if t < tD else 'free' for t in T])), engine='e2a-padel-motion-v2', bones=BONES, extra=extra)
    A.save(out)
    return A


if __name__ == '__main__':
    arg = sys.argv[1:]
    ids = [a for a in arg if a in MAKE] or list(MAKE)
    out = ([a for a in arg if a.endswith('.json')] or [os.path.join(HERE, '..', '..', 'template', 'public', 'padel', 'padel002.anim.json')])[0]
    players = build(ids)
    save(players, out)
    print('saved', out, f'{os.path.getsize(out) / 1e6:.1f} MB')
