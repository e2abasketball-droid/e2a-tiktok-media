"""E2A Padel Studio: ball physics. Gravity + quadratic drag, floor (artificial turf with sand), glass walls, mesh, net.
Shots are solved by shooting (Newton on the launch velocity) so that a stroke lands where the tactics need it; every contact
is an event (time, point, surface) that the bodies, the graphics, the sound and the QC read."""
import numpy as np
from court import BALL_R, L, W, NET_Y, net_h, side_wall, back_wall

G = 9.81
K_DRAG = 0.5 * 1.2 * 0.55 * np.pi * BALL_R ** 2 / 0.057      # ~0.0192 1/m
E_FLOOR, F_FLOOR = 0.72, 0.80      # vertical restitution, horizontal keep (turf + sand)
E_GLASS, F_GLASS = 0.70, 0.92
V_REST, ROLL = 0.45, 1.6             # m/s vertical below which it stays down; rolling deceleration on turf, m/s2
DT = 1 / 600


def step(p, v, dt=DT):
    a = np.array([0, 0, -G]) - K_DRAG * np.linalg.norm(v) * v
    v2 = v + a * dt
    return p + (v + v2) * 0.5 * dt, v2


def fly(p0, v0, t_max, stop_at_floor=False, stop_at_net=True):
    """integrate from p0, v0; returns samples (t, p) at DT and events [{k, t, p, surf}]"""
    p, v = np.array(p0, float), np.array(v0, float)
    out, ev, t = [(0.0, p.copy())], [], 0.0
    rolling = False
    while t < t_max:
        if rolling:
            s = np.linalg.norm(v[:2])
            v = v * max(0.0, 1 - ROLL * DT / s) if s > 1e-6 else v * 0
            v[2] = 0
            q, w = p + v * DT, v
        else:
            q, w = step(p, v)
        t += DT
        # net plane
        if (p[1] - NET_Y) * (q[1] - NET_Y) < 0:
            u = (NET_Y - p[1]) / (q[1] - p[1])
            c = p + (q - p) * u
            if c[2] - BALL_R < net_h(c[0]):
                ev.append({'k': 'net', 't': t - DT * (1 - u), 'p': c.tolist(), 'surf': 'net'})
                if stop_at_net:
                    w = np.array([w[0] * 0.2, -w[1] * 0.08, min(w[2], 0) * 0.3])
                    q = np.array([q[0], NET_Y - np.sign(v[1]) * BALL_R, q[2]])
        # floor
        if q[2] < BALL_R and not rolling:
            u = (p[2] - BALL_R) / max(1e-9, p[2] - q[2])
            c = p + (q - p) * u
            c[2] = BALL_R
            if -w[2] * E_FLOOR < V_REST:            # too slow to leave the turf again: it rolls out
                rolling = True
                p, v = c, np.array([w[0] * F_FLOOR, w[1] * F_FLOOR, 0.0])
                ev.append({'k': 'roll', 't': t - DT * (1 - u), 'p': c.tolist(), 'surf': 'floor', 'v': -w[2]})
                out.append((t, p.copy()))
                continue
            ev.append({'k': 'bounce', 't': t - DT * (1 - u), 'p': c.tolist(), 'surf': 'floor', 'v': (-w[2])})
            w = np.array([w[0] * F_FLOOR, w[1] * F_FLOOR, -w[2] * E_FLOOR])
            q = c + w * DT * (1 - u)
            if stop_at_floor:
                out.append((t, q.copy()))
                return out, ev
        # side walls
        for sgn in (-1, 1):
            lim = sgn * (W / 2 - BALL_R)
            if sgn * q[0] > sgn * lim:
                surf = side_wall(q[1], q[2])
                if surf:
                    ev.append({'k': 'wall', 't': t, 'p': [lim, q[1], q[2]], 'surf': surf, 'wall': 'side'})
                    q[0] = 2 * lim - q[0]
                    w = np.array([-w[0] * E_GLASS, w[1] * F_GLASS, w[2] * F_GLASS])
        for lim in (BALL_R, L - BALL_R):
            if (q[1] < lim and lim < 1) or (q[1] > lim and lim > 1):
                surf = back_wall(q[2])
                if surf:
                    ev.append({'k': 'wall', 't': t, 'p': [q[0], lim, q[2]], 'surf': surf, 'wall': 'back'})
                    q[1] = 2 * lim - q[1]
                    w = np.array([w[0] * F_GLASS, -w[1] * E_GLASS, w[2] * F_GLASS])
        p, v = q, w
        out.append((t, p.copy()))
    return out, ev


def solve(p0, target_xy, t_flight, guess=None):
    """launch velocity so that the ball's first floor contact is at target_xy after t_flight seconds"""
    v = np.array(guess if guess is not None else [(target_xy[0] - p0[0]) / t_flight, (target_xy[1] - p0[1]) / t_flight, 0.5 * G * t_flight - p0[2] / t_flight], float)
    tgt = np.array([target_xy[0], target_xy[1], t_flight])

    def f(v):
        s, ev = fly(p0, v, t_flight * 2.5 + 0.5, stop_at_floor=True, stop_at_net=False)
        b = [e for e in ev if e['k'] == 'bounce']
        if not b:
            return np.array([99, 99, 99.0])
        return np.array([b[0]['p'][0], b[0]['p'][1], b[0]['t']])
    for _ in range(30):
        r = f(v) - tgt
        if np.abs(r).max() < 1e-4:
            break
        J = np.zeros((3, 3))
        for j in range(3):
            d = np.zeros(3); d[j] = 1e-3
            J[:, j] = (f(v + d) - f(v)) / 1e-3
        v = v - np.linalg.solve(J, r)
    return v


def solve_to_point(p0, p1, t_flight, guess=None):
    """launch velocity so that the ball is at p1 (in the air, before any bounce) after t_flight seconds"""
    v = np.array(guess if guess is not None else [(p1[0] - p0[0]) / t_flight, (p1[1] - p0[1]) / t_flight, (p1[2] - p0[2]) / t_flight + 0.5 * G * t_flight], float)

    def f(v):
        p, w = np.array(p0, float), np.array(v, float)
        n = int(round(t_flight / DT))
        for _ in range(n):
            p, w = step(p, w)
        return p
    for _ in range(30):
        r = f(v) - np.array(p1)
        if np.abs(r).max() < 1e-5:
            break
        J = np.zeros((3, 3))
        for j in range(3):
            d = np.zeros(3); d[j] = 1e-4
            J[:, j] = (f(v + d) - f(v)) / 1e-4
        v = v - np.linalg.solve(J, r)
    return v
