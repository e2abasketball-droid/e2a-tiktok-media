#!/usr/bin/env python3
"""E2A LEARN - OFF-BALL SCREEN DEFENSE KIT (reusable, 2026-12-09, pilot E2AL-022 Defending Off-Ball Screens).

Off-ball screens (pindown, flare / horizontal, back screen, stagger) and the TWO defenders who guard them: the shooter's
defender (route: chase over the top / under / switch / top-lock / through the gap on a fade) and the screener's defender
(call, show, bump, stunt, help at the rim, switch, recover). Built on offball.OBPlay (spacing -> mankit -> playkit), so the
ball rules, validate_man.py and the audits are the same as every Learn lesson.

The new piece is `route()`: a defender track computed by a second-order body (reaction lag, speed and acceleration
limits) that runs toward a SCHEDULE of targets, and that is pushed around OBSTACLES (screeners, other bodies): a defender
can never pass through a screener or through his own man. Around a screen he is SLOWED (he fights over it: speed cap
inside the screen radius) instead of crossing it, so the separation a screen creates comes out of the physics.

Targets (each item of the schedule is (t_from, target)):
  ('hip', o, lag, side)       chase: o's own path `lag` s late, `side` m toward the ball side (on his hip, over the top)
  ('man', o, stance)          an offball stance on o: 'deny', 'straight', 'sag', 'onball', 'trail', 'toplock'
  ('pt', (x, y))              a fixed point (help spot, show spot, catch spot)
  ('via', [(x, y), ...], end) a chain of points (under the screen: the rim side of the screener), then `end` target
  ('toward', o, d)            d metres from o toward the rim (meet him at the catch: a controlled closeout spot)

Screens: `set_screen()` moves the screener to his spot, then he stands still (legal) from t_set to t_off; the contact
time and whether the screen really hit (0.6-1.3 m from the target) are MEASURED from the tracks in `finish()`, so the
screen metadata always tells the truth (validate_man checks it). Calls (SCREEN LEFT!, SWITCH!) are recorded for the edit.

Validator: learn/lib/validate_screens.py (routes: over/under side of the screener, never through a body, fight-over
contact, top-lock side, switch exchange, help and recovery distances, contested / open catches).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, R4, r3  # noqa: E402
from spacing import unit  # noqa: E402
from offball import OBPlay, stance_spot, _ball_pos  # noqa: E402

DT = 0.04
BODY = 0.75          # closest centre-to-centre distance a defender keeps from an opponent he plays around
MIN_BODY = 0.69      # hard floor (validator: 0.62)


def side_of(a, b, p):
    """sign of p relative to the directed line a -> b (+ = left of the line)"""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def rim_side(screener, d=1.05, toward=None):
    """the point d metres from the screener toward the rim (the 'under' gate: between the screener and the basket)"""
    u = unit(screener, toward or RIM)
    return (r3(screener[0] + u[0] * d), r3(screener[1] + u[1] * d))


class OSPlay(OBPlay):
    """OBPlay + off-ball screens and the two defenders of every screen"""

    def __init__(self, pid, title, align, roles=None):
        super().__init__(pid, title, align, roles)
        self.concept = 'e2a-learn-offball-screens'
        self.calls = []
        self.oscreens = []          # screen records (measured contact in finish)
        self.routes = []            # defender routes for the validator / the edit
        self.secure_catch = 0.3

    # ------------------------------------------------------------------------------------------------ calls
    def call(self, t, x, text):
        self.calls.append({'t': r3(t), 'player': x, 'text': text})

    # ------------------------------------------------------------------------------------------------ screens
    def set_screen(self, screener, at, t0, target, t_off, kind='pindown', cutter=None, face=None, run='jog', label=None):
        """screener runs to `at` from t0, then stands still (a legal screen) until t_off, facing `face` (defaults to
        the target). Returns the time the screen is set."""
        t_set = self.lmove(screener, t0, [at], run, tag=f'{kind} screen')
        t_set = r3(t_set + 0.08)
        self.m[screener].hold(t_off)
        rec = {'screener': screener, 'target': target, 'cutter': cutter, 'kind': kind, 't_set': t_set, 't_off': r3(t_off),
               'at': [r3(at[0]), r3(at[1])], 'label': label or kind}
        self.oscreens.append(rec)
        self.act(screener, {'type': 'screen', 'face': face or target, 'from': r3(t_set - 0.06), 'to': r3(t_off)})
        self.marks.setdefault(rec['label'], t_set)
        return t_set

    # ------------------------------------------------------------------------------------------------ defenders
    def _target(self, spec, t, me, vel_cache):
        kind = spec[0]
        if kind == 'pt':
            return spec[1]
        if kind == 'hip':
            _, o, lag, side = spec
            om = self.m[o]
            m = om.at(max(0.0, t - lag))
            m2 = om.at(max(0.0, t - lag - 0.12))
            v = (m[0] - m2[0], m[1] - m2[1])
            L = math.hypot(*v)
            b = _ball_pos(self, t)
            if L < 0.03 or not side:
                return m
            n = (-v[1] / L, v[0] / L)
            if (b[0] - m[0]) * n[0] + (b[1] - m[1]) * n[1] < 0:
                n = (-n[0], -n[1])
            return (m[0] + n[0] * side, m[1] + n[1] * side)
        if kind == 'man':
            _, o, st = spec[:3]
            lag = spec[3] if len(spec) > 3 else 0.2
            om = self.m[o]
            m = om.at(max(0.0, t - lag))
            mp = om.at(max(0.0, t - lag - 0.08))
            vel = ((m[0] - mp[0]) / 0.08, (m[1] - mp[1]) / 0.08)
            b = _ball_pos(self, t)
            if st == 'toplock':
                # high side: between his man and the screen / the ball, a step toward the ball (he takes the screen away)
                sc = spec[4] if len(spec) > 4 else b
                u = unit(m, sc)
                return (m[0] + u[0] * 0.95, m[1] + u[1] * 0.95)
            if st == 'pistol':
                # one step off his man toward the ball, shaded to the rim: sees ball and man (pistol stance)
                ub, ur = unit(m, b), unit(m, RIM)
                d = spec[4] if len(spec) > 4 else 1.15
                return (m[0] + ub[0] * d + ur[0] * 0.35, m[1] + ub[1] * d + ur[1] * 0.35)
            if st == 'ballwatch':
                # losing sight: he turns to the ball and drifts toward it (2.2 m off his man)
                ub = unit(m, b)
                return (m[0] + ub[0] * 2.2, m[1] + ub[1] * 2.2)
            tg = stance_spot(st, m, b, vel)
            if st in ('deny', 'straight', 'sag', 'onball'):
                tg = (tg[0] + vel[0] * 0.15, tg[1] + vel[1] * 0.15)
            return tg
        if kind == 'toward':
            _, o, d = spec[:3]
            m = self.m[o].at(t)
            u = unit(m, RIM)
            return (m[0] + u[0] * d, m[1] + u[1] * d)
        if kind == 'via':
            _, pts, end = spec
            k = vel_cache.setdefault(('via', id(spec)), 0)
            while k < len(pts) and math.hypot(me[0] - pts[k][0], me[1] - pts[k][1]) < 0.55:
                k += 1
            vel_cache[('via', id(spec))] = k
            return pts[k] if k < len(pts) else self._target(end, t, me, vel_cache)
        raise ValueError(spec)

    def cut(self, pid, t0, pts, kind='cut', name=None, tag='cut', alat=8.0, along=7.0):
        """a cut whose speed respects the path's curvature: v <= sqrt(alat * radius) in every bend (a curl around the
        screen is run slower than a straight pop), start and end at rest, |dv/dt| <= along. Same path as OBPlay.cut,
        re-timed (the cut may end later). Returns the arrival time."""
        mv = self.m[pid]
        n0 = len(mv.wp)
        end = super().cut(pid, t0, pts, kind, name, tag)
        new = mv.wp[n0:]
        if len(new) < 3:
            return end
        # the moving part starts at the last point whose time is the move's t0
        t_start = mv.moves[-1]['t0']
        base = [w for w in mv.wp[:n0] + new if w[0] <= t_start + 1e-6][-1]
        poly = [(base[1], base[2])] + [(w[1], w[2]) for w in new if w[0] > t_start + 1e-6]
        ds = 0.04
        dense = [poly[0]]
        for a, b in zip(poly, poly[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(L / 0.01))
            for i in range(1, n + 1):
                dense.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
        # resample at equal arc length ds
        P = [dense[0]]
        acc = 0.0
        for a, b in zip(dense, dense[1:]):
            acc += math.hypot(b[0] - a[0], b[1] - a[1])
            if acc >= ds:
                P.append(b)
                acc = 0.0
        if math.hypot(P[-1][0] - dense[-1][0], P[-1][1] - dense[-1][1]) > 1e-3:
            P.append(dense[-1])
        # the keys of the original move are a polyline: round its corners (box average over +-0.2 m, ends fixed)
        for _ in range(2):
            Q = [P[0]]
            for i in range(1, len(P) - 1):
                lo, hi = max(0, i - 5), min(len(P), i + 6)
                r = min(i - lo, hi - 1 - i)
                lo, hi = i - r, i + r + 1
                Q.append((sum(q[0] for q in P[lo:hi]) / (hi - lo), sum(q[1] for q in P[lo:hi]) / (hi - lo)))
            Q.append(P[-1])
            P = Q
        n = len(P)
        vpk = mv.moves[-1].get('peak') or 5.6
        kk = 8                                   # curvature measured over +-0.32 m
        vlim = []
        for i in range(n):
            a, b, c = P[max(0, i - kk)], P[i], P[min(n - 1, i + kk)]
            ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
            area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
            R = (ab * bc * ca) / (2 * area2) if area2 > 1e-9 else 1e9
            vlim.append(min(vpk, math.sqrt(alat * R)))
        v = [0.0] * n
        for i in range(1, n):
            v[i] = min(vlim[i], math.sqrt(v[i - 1] ** 2 + 2 * along * ds))
        v[-1] = 0.0
        for i in range(n - 2, -1, -1):
            v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * along * ds))
        T = [0.0]
        for i in range(1, n):
            seg = math.dist(P[i - 1], P[i])
            T.append(T[-1] + 2 * seg / max(0.05, v[i - 1] + v[i]))
        # jerk-limited: the speed profile v(t) is box-smoothed (0.24 s, twice) so acceleration ramps in and out
        # (the renderer draws a cubic spline through the keys: a hard start/stop would overshoot)
        h = 0.01
        dur0 = T[-1]
        m0 = int(dur0 / h) + 1
        vt = []
        j = 0
        for i in range(m0 + 1):
            tt = min(dur0, i * h)
            while j < n - 2 and T[j + 1] < tt:
                j += 1
            f = min(1.0, max(0.0, (tt - T[j]) / max(1e-9, T[j + 1] - T[j])))
            vt.append(v[j] + (v[j + 1] - v[j]) * f)
        w = 12
        vt = [0.0] * (2 * w) + vt + [0.0] * (2 * w)
        for _ in range(2):
            vt = [sum(vt[max(0, i - w):i + w + 1]) / (2 * w + 1) for i in range(len(vt))]
        i0 = next(i for i, x in enumerate(vt) if x > 1e-4) - 1
        vt = vt[max(0, i0):]
        while len(vt) > 2 and vt[-1] < 1e-4 and vt[-2] < 1e-4:
            vt.pop()
        sc = [0.0]
        for x in vt[1:]:
            sc.append(sc[-1] + x * h)
        Ltot = (n - 1) * ds if n > 1 else 0.0
        Ltot = sum(math.dist(P[i - 1], P[i]) for i in range(1, n))
        k_s = Ltot / max(1e-9, sc[-1])
        sc = [x * k_s for x in sc]
        S = [0.0]
        for i in range(1, n):
            S.append(S[-1] + math.dist(P[i - 1], P[i]))
        dur = (len(sc) - 1) * h
        out = []
        m = max(2, int(round(dur / 0.04)))
        j = 0
        for i in range(1, m + 1):
            tt = dur * i / m
            q = min(len(sc) - 1.000001, tt / h)
            qi = int(q)
            si = sc[qi] + (sc[min(len(sc) - 1, qi + 1)] - sc[qi]) * (q - qi)
            while j < n - 2 and S[j + 1] < si:
                j += 1
            f = min(1.0, max(0.0, (si - S[j]) / max(1e-9, S[j + 1] - S[j])))
            out.append([R4(t_start + tt), R4(P[j][0] + (P[j + 1][0] - P[j][0]) * f), R4(P[j][1] + (P[j + 1][1] - P[j][1]) * f)])
        keep_pts = [w for w in new if w[0] <= t_start + 1e-6]
        mv.wp[n0:] = keep_pts + out
        mv.t = t_start + dur
        mv.moves[-1]['t1'] = r3(mv.t)
        mv.moves[-1]['retimed'] = True
        self.cuts[-1]['t1'] = r3(mv.t)
        return mv.t

    def route(self, x, t0, t1, sched, avoid=(), slow=(), name='route', lag=0.0, vmax=6.0, amax=8.5, k=34.0, keep=BODY, brake=None, stop_at=1.0, settle=True):
        """defender x runs the target schedule [(t, spec), ...] from t0 to t1 with a physical body.
        avoid = pids he plays AROUND (never closer than `keep` m; screeners, his man, other bodies)
        slow  = [(pid, radius, vcap, t_a, t_b)]: inside radius of pid between t_a and t_b his speed is capped (fighting
                over a screen: the screen costs him a step, it never lets him pass through)."""
        mv = self.m[x]
        if getattr(mv, 'followed', False):
            mv.followed = False
        t0 = max(t0, mv.t)
        if settle and t0 <= 1e-6 and len(mv.wp) == 1:
            # first route of the play: he starts ON his first target (no start-of-clip lurch toward it)
            tg0 = self._target(sched[0][1], 0.0, mv.pos, {})
            mv.wp[0] = [0.0, R4(tg0[0]), R4(tg0[1])]
            mv.pos = (tg0[0], tg0[1])
        if t0 > mv.t + 1e-6:
            mv.wp.append([R4(t0), R4(mv.pos[0]), R4(mv.pos[1])])
        px, py = mv.pos
        a0 = mv.at(t0 - 0.08)
        vx, vy = (px - a0[0]) / 0.08, (py - a0[1]) / 0.08
        c = 2 * math.sqrt(k)
        cache = {}
        t = t0
        start = len(mv.wp)
        while t < t1 - 1e-9:
            t += DT
            cur = [s for ts, s in sched if ts <= t + 1e-9]
            spec = cur[-1] if cur else sched[0][1]
            tg = self._target(spec, max(0.0, t - lag), (px, py), cache)
            ax = k * (tg[0] - px) - c * vx
            ay = k * (tg[1] - py) - c * vy
            # obstacles: a soft push inside keep + 0.45 m, steering AROUND them (tangential component toward the target)
            for o in avoid:
                q = self.m[o].at(t)
                dx, dy = px - q[0], py - q[1]
                dn = math.hypot(dx, dy)
                kp = max(keep, 0.95) if o[0] == x[0] else keep      # teammates keep more room (validator: 0.8 m)
                if 1e-6 < dn < kp + 0.45:
                    f = 40 * (kp + 0.45 - dn)
                    ax += dx / dn * f
                    ay += dy / dn * f
            A = math.hypot(ax, ay)
            if A > amax:
                ax, ay = ax / A * amax, ay / A * amax
            v0x, v0y = vx, vy
            vx, vy = vx + ax * DT, vy + ay * DT
            cap = vmax
            for pid, rad, vc, ta, tb in slow:
                q = self.m[pid].at(t)
                if ta <= t <= tb and math.hypot(px - q[0], py - q[1]) < rad:
                    cap = min(cap, vc)
            V = math.hypot(vx, vy)
            if V > cap:
                vx, vy = vx / V * cap, vy / V * cap
            if brake:
                # braking curve toward `brake` (his man): the closing speed never exceeds what he can stop in before
                # stop_at metres (sqrt(2 a d), a = 6 m/s2): he arrives under control instead of running into him
                q, q2 = self.m[brake].at(t), self.m[brake].at(t + DT)
                dn = math.hypot(q[0] - px, q[1] - py)
                if dn > 1e-6:
                    ux, uy = (q[0] - px) / dn, (q[1] - py) / dn
                    ovx, ovy = (q2[0] - q[0]) / DT, (q2[1] - q[1]) / DT
                    vr = (vx - ovx) * ux + (vy - ovy) * uy
                    lim = math.sqrt(2 * 6.0 * max(0.0, dn - stop_at))
                    if vr > lim:
                        vx, vy = vx - (vr - lim) * ux, vy - (vr - lim) * uy
            dvx, dvy = vx - v0x, vy - v0y
            dv = math.hypot(dvx, dvy)
            if dv > 9.5 * DT:
                vx, vy = v0x + dvx / dv * 9.5 * DT, v0y + dvy / dv * 9.5 * DT
            nx, ny = px + vx * DT, py + vy * DT
            # hard floor: never inside MIN_BODY of an obstacle (slide along it instead)
            for o in avoid:
                q = self.m[o].at(t + DT)
                dn = math.hypot(nx - q[0], ny - q[1])
                mb = 0.84 if o[0] == x[0] else MIN_BODY
                if dn < mb:
                    u = unit(q, (nx, ny)) if dn > 1e-6 else unit(q, (px, py))
                    nx, ny = q[0] + u[0] * mb, q[1] + u[1] * mb
            vx, vy = (nx - px) / DT, (ny - py) / DT
            px, py = nx, ny
            mv.wp.append([R4(t), R4(px), R4(py)])
        mv.pos, mv.t = (px, py), t
        mv.followed = True
        self.routes.append({'player': x, 'name': name, 't0': r3(t0), 't1': r3(t)})
        mv.moves.append({'kind': 'run', 't0': r3(t0), 't1': r3(t), 'L': 0, 'peak': 0, 'tag': name})
        return t

    # ------------------------------------------------------------------------------------------------ output
    def _measure(self):
        """screen contact = closest approach of the target to the screener while the screen is set (measured)"""
        out = []
        for s in self.oscreens:
            sm, tm = self.m[s['screener']], self.m[s['target']]
            best = (9e9, None)
            t = s['t_set']
            while t <= s['t_off'] + 1e-6:
                a, b = sm.at(t), tm.at(t)
                d = math.hypot(a[0] - b[0], a[1] - b[1])
                if d < best[0]:
                    best = (d, t)
                t += 0.02
            hit = best[0] <= 1.3
            out.append({**s, 'closest': round(best[0], 3), 'contact': r3(best[1]) if hit else None, 'hit': hit, 'legal': True})
        return out

    def finish(self, end=None, tail=1.2):
        e = super().finish(end, tail)
        self.screens = []
        for s in self._measure():
            self.screens.append({'screener': s['screener'], 'target': s['target'], 't_set': s['t_set'], 't_off': s['t_off'],
                                 'contact': s['contact'], 'kind': s['kind'], 'legal': True, 'hit': s['hit']})
            if s['hit']:
                self.act(s['target'], {'type': 'bump', 'from': r3(s['contact'] - 0.04), 'to': r3(s['contact'] + 0.3)})
                self.marks.setdefault(s['label'] + '_hit', s['contact'])
            s_ = dict(s)
            self.oscreens_measured = getattr(self, 'oscreens_measured', []) + [s_]
        return e

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['calls'] = self.calls
        d['learnMeta']['offScreens'] = getattr(self, 'oscreens_measured', [])
        d['learnMeta']['routes'] = self.routes
        d['source'] = 'E2A Learn original teaching play (learn/lib/screenkit.py on offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/screenkit.py (off-ball screen defense).'] + d.get('notes', [])[1:]
        return d
