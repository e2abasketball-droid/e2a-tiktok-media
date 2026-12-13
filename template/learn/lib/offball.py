#!/usr/bin/env python3
"""E2A LEARN - OFF-BALL MOVEMENT KIT (reusable, 2026-12-09, pilot E2AL-015 The Art of Off-Ball Movement).

Cuts (V-cut, backdoor, L-cut, 45-degree / front cut, baseline cut, pass-and-cut, fill, lift, drift) and the defender that
REACTS to them. Built on learn/lib/spacing.py (alignments, rule-based man-to-man spots) -> mankit -> playkit, so the
ball rules (playkit.ball_rules), the validator (validate_man.py) and the audits are the same as every Learn lesson.

The new piece is `follow()`: a defender track that is not authored point by point but computed from his man's track,
the ball and a STANCE, through a reaction delay and a second-order (critically damped) body with speed and acceleration
limits. A defender therefore reacts to a change of direction late by his reaction time, decelerates, turns and
re-accelerates like a person (no instantaneous mirror, no teleport), and the separation a cut creates comes out of the
physics, not out of a hand-placed point.

Stances (coach frame, man m, ball b, rim R):
  onball    1.0 m from m toward the rim
  deny      on the passing line m -> b, 0.95 m from m, 0.3 m toward the rim (hand in the lane)
  straight  between m and the rim, slightly toward the ball (plays him even, no denial, no help)
  sag       pack-line help spot (spacing.man_spot with a deep sag): one step toward the paint
  trail     chasing: 0.8 m behind m along m's motion (beaten on a cut)
  help:(x,y) a fixed help spot

    p = OBPlay('e2al15-vcut', 'V-cut', FIVE_OUT)
    p.walk('O2', 0.4, [(3.6, 4.6)])                 # sells it
    t = p.cut('O2', p.m['O2'].t, [(5.05, 6.55)])    # plant + explode
    p.follow('X2', 'O2', 0.0, t + 0.8, stance='straight', lag=0.28)
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, OFF, DEF, R4, r3  # noqa: E402
from spacing import SPlay, FIVE_OUT, FOUR_ONE, man_spot, front, unit  # noqa: E402

DT = 0.04
# five-out with the ball on the right wing (cutting lessons: the right wing O2 is the cutter, O1 the passer at the top)
FIVE_OUT_R = FIVE_OUT


def _ball_pos(p, t):
    """where the ball is at t from the ball events authored so far (holder position, or interpolated in flight)"""
    for e in p.ball:
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = p.pos(e['from'], e['t0']), p.pos(e['to'], e['t1'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    holder = None
    for e in p.ball:
        if e['type'] == 'pass':
            if e['t1'] <= t:
                holder = e['to']
            elif e['t0'] > t and holder is None:
                holder = e['from']
        elif e['type'] == 'hold' and e['from'] <= t <= e['to'] + 1e-6:
            holder = e['player']
    holder = holder or p.holder
    return p.pos(holder, t) if holder else RIM


def stance_spot(st, m, b, vel=(0.0, 0.0)):
    if isinstance(st, tuple) and st[0] == 'help':
        return st[1]
    if st == 'onball':
        u = unit(m, RIM)
        return (m[0] + u[0], m[1] + u[1])
    if st == 'deny':
        u = unit(m, b)
        r = unit(m, RIM)
        return (m[0] + u[0] * 0.95 + r[0] * 0.3, m[1] + u[1] * 0.95 + r[1] * 0.3)
    if st == 'straight':
        u = unit(m, RIM)
        w = unit(m, b)
        v = unit((0, 0), (u[0] * 0.8 + w[0] * 0.35, u[1] * 0.8 + w[1] * 0.35))
        return (m[0] + v[0] * 1.05, m[1] + v[1] * 1.05)
    if st == 'sag':
        return man_spot(m, b, sag=0.5)
    if st == 'trail':
        sp = math.hypot(*vel)
        if sp < 0.3:
            u = unit(m, RIM)
            return (m[0] + u[0] * 1.0, m[1] + u[1] * 1.0)
        # chasing: he runs at where his man is going (0.2 s ahead of what he saw); the reaction delay keeps him a step
        # behind, the body push keeps him off the cutter's back
        return (m[0] + vel[0] * 0.2, m[1] + vel[1] * 0.2)
    raise ValueError(st)


class OBPlay(SPlay):
    """SPlay + cuts and reactive defenders"""

    def __init__(self, pid, title, align, roles=None):
        super().__init__(pid, title, align, roles)
        self.concept = 'e2a-learn-offball'
        self.cuts = []
        self.secure_catch = 0.3

    # ------------------------------------------------------------------------------------------------ attackers
    def walk(self, pid, t0, pts, tag='sell'):
        """slow set-up steps (sell the cut): the defender has time to follow"""
        return self.lmove(pid, t0, pts, 'walk', tag=tag)

    def cut(self, pid, t0, pts, kind='cut', name=None, tag='cut'):
        """explosive cut from a plant (burst curve from rest)"""
        t0 = max(t0, self.m[pid].t + 0.02)
        end = self.move(pid, t0, pts, kind, tag=tag)
        self.cuts.append({'player': pid, 'kind': name or tag, 't0': r3(t0), 't1': r3(end)})
        return end

    def plant(self, pid, t, dur=0.12):
        """the plant: a short stop between the set-up and the cut (change of direction on a planted foot)"""
        self.m[pid].hold(max(self.m[pid].t, t) + dur)
        return self.m[pid].t

    # ------------------------------------------------------------------------------------------------ defenders
    def follow(self, x, o, t0, t1, stance='straight', lag=0.24, vmax=6.2, amax=9.0, k=42.0, stances=None):
        """defender x tracks attacker o from t0 to t1. stance: a stance name or [(t, stance), ...] (switch at t).
        lag = reaction time (s): he reacts to where o WAS lag seconds ago (plus o's velocity, a short anticipation).
        Second-order body: a = k (target - p) - 2 sqrt(k) v, |a| <= amax, |v| <= vmax."""
        mv = self.m[x]
        t0 = max(t0, mv.t)
        if t0 > mv.t + 1e-6:
            mv.wp.append([R4(t0), R4(mv.pos[0]), R4(mv.pos[1])])
        sched = stances or [(t0, stance)]
        px, py = mv.pos
        # initial velocity from the last 0.08 s of the existing track
        a0 = mv.at(t0 - 0.08)
        vx, vy = (px - a0[0]) / 0.08, (py - a0[1]) / 0.08
        c = 2 * math.sqrt(k)
        t = t0
        om = self.m[o]
        while t < t1 - 1e-9:
            t += DT
            tr = max(0.0, t - lag)
            m = om.at(tr)
            mp = om.at(max(0.0, tr - 0.08))
            mvx, mvy = (m[0] - mp[0]) / 0.08, (m[1] - mp[1]) / 0.08
            st = [s for ts, s in sched if ts <= t + 1e-9]
            st = st[-1] if st else sched[0][1]
            b = _ball_pos(self, tr)
            tg = stance_spot(st, m, b, (mvx, mvy))
            if st in ('deny', 'straight', 'sag', 'onball'):
                tg = (tg[0] + mvx * 0.15, tg[1] + mvy * 0.15)     # reads the run: a short anticipation
            ax = k * (tg[0] - px) - c * vx
            ay = k * (tg[1] - py) - c * vy
            # body-to-body: a soft push away from his man inside 0.9 m (he plays around him, never through him)
            mo = om.at(t)
            dn = math.hypot(px - mo[0], py - mo[1])
            if 1e-6 < dn < 1.15:
                ax += (px - mo[0]) / dn * 30 * (1.15 - dn)
                ay += (py - mo[1]) / dn * 30 * (1.15 - dn)
            A = math.hypot(ax, ay)
            if A > amax:
                ax, ay = ax / A * amax, ay / A * amax
            v0x, v0y = vx, vy
            vx, vy = vx + ax * DT, vy + ay * DT
            V = math.hypot(vx, vy)
            if V > vmax:
                vx, vy = vx / V * vmax, vy / V * vmax
            # braking curve: the closing speed toward his man never exceeds what he can stop in before 0.72 m
            # (sqrt(2 a d), a = 7 m/s2): he slows down early instead of bouncing off the attacker
            mo = om.at(t)
            mo2 = om.at(t + DT)
            dn = math.hypot(mo[0] - px, mo[1] - py)
            if dn > 1e-6:
                ux, uy = (mo[0] - px) / dn, (mo[1] - py) / dn
                omx, omy = (mo2[0] - mo[0]) / DT, (mo2[1] - mo[1]) / DT
                vr = (vx - omx) * ux + (vy - omy) * uy
                lim = math.sqrt(2 * 4.5 * max(0.0, dn - 0.8))
                if vr > lim:
                    vx, vy = vx - (vr - lim) * ux, vy - (vr - lim) * uy
            dvx, dvy = vx - v0x, vy - v0y
            dv = math.hypot(dvx, dvy)
            if dv > 9.5 * DT:          # a body: never more than 9.5 m/s2, whatever the rules above asked
                vx, vy = v0x + dvx / dv * 9.5 * DT, v0y + dvy / dv * 9.5 * DT
            px, py = px + vx * DT, py + vy * DT
            # hard floor (rare): never closer than 0.66 m body to body
            dn = math.hypot(px - mo[0], py - mo[1])
            if dn < 0.66:
                u = unit(mo, (px, py)) if dn > 1e-6 else unit(mo, RIM)
                px, py = mo[0] + u[0] * 0.66, mo[1] + u[1] * 0.66
            mv.wp.append([R4(t), R4(px), R4(py)])
        mv.pos, mv.t = (px, py), t
        mv.followed = True          # the next authored move first brings him to rest (stop)
        return t

    def lmove(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        mv = self.m[pid]
        if getattr(mv, 'followed', False):
            mv.followed = False
            self.stop(pid, max(mv.t, t0 - 0.02))
        return super().lmove(pid, t0, pts, kind, dur, vmax, tag)

    def finish(self, end=None, tail=1.2):
        for k, mv in self.m.items():
            if getattr(mv, 'followed', False):
                self.stop(k, mv.t)
        return super().finish(end, tail)

    def layup(self, pid, t_catch, finish=None, mark='layup', v_gather=2.3):
        """playkit layup + the E2AL-009 fix: a cutter who caught facing the passer turns to the rim right after the catch
        (otherwise the v33 hands swing the ball through the turn at 20+ m/s)"""
        made = super().layup(pid, t_catch, finish, mark, v_gather)
        self.act(pid, {'type': 'face', 'face': 'rim', 'from': r3(t_catch + 0.05), 'to': r3(self.marks[mark])})
        return made

    def lead_pass(self, a, b, tc, style='bounce', mark=None, gather=0.3, **kw):
        """a pass from a that MEETS b at tc (release time solved from the flight law of playkit.flight). A passer who is
        dribbling picks the ball up first (>= `gather` s in two hands before the release): if that pushes the release
        later, the catch moves later too (the flight keeps its natural speed)."""
        from playkit import flight, pass_tmax

        def flight(style, d, _f=flight):
            # SYS-2 (13 Dec 2026): solve the release with the SAME capped flight that Play.pass_ will use, so the ball still
            # meets the runner at tc (before: pass_ shortened the flight after the release was solved -> early catch)
            arc_v = (kw.get('arc') or (3.4 if d > 9 else 3.0)) if style == 'overhead' else kw.get('arc')
            full = any(c.__name__ == 'FCPlay' for c in type(self).__mro__)
            return min(_f(style, d), pass_tmax(style, arc_v, full))
        pb = self.pos(b, tc)
        rel = tc - 0.7
        for _ in range(3):
            pa = self.pos(a, rel)
            fl = flight(style, math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
            rel = tc - fl
        last = self.ball[-1] if self.ball else None
        floor = self.tb + (gather if last and last.get('dribble') else 0.0)
        if rel < floor:
            rel = floor
            for _ in range(3):
                pa, pb = self.pos(a, rel), self.pos(b, rel + fl)
                fl = flight(style, math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
        rel = r3(rel)
        self.hold_to(rel)
        return self.pass_(a, b, rel, style=style, fl=r3(fl), lead=True, mark=mark, **kw)

    def catch_on_run(self, pid, t_after, finish, dist=2.6):
        """time at which the runner pid (after t_after) is `dist` m from the layup finish point: the catch for a
        catch-gather-two-steps finish (catch -> takeoff <= 2.4 m, no dribble)"""
        for w in self.m[pid].wp:
            if w[0] > t_after and math.hypot(w[1] - finish[0], w[2] - finish[1]) <= dist:
                return w[0]
        return self.m[pid].wp[-1][0]

    def stop(self, x, t, dur=0.35):
        """bring a followed defender to rest smoothly (decelerate over dur seconds)"""
        mv = self.m[x]
        mv.followed = False
        if len(mv.wp) < 3:
            mv.hold(t)
            return mv.t
        a, b = mv.wp[-2], mv.wp[-1]
        dt = max(1e-6, b[0] - a[0])
        vx, vy = (b[1] - a[1]) / dt, (b[2] - a[2]) / dt
        px, py, tt = b[1], b[2], b[0]
        dur = max(dur, math.hypot(vx, vy) / 7.0)      # <= 7 m/s2 deceleration
        n = max(2, int(dur / DT))
        for i in range(1, n + 1):
            f = 1 - i / n
            px, py, tt = px + vx * f * DT, py + vy * f * DT, tt + DT
            mv.wp.append([R4(tt), R4(px), R4(py)])
        mv.pos, mv.t = (px, py), tt
        mv.hold(t)
        return mv.t

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['offball'] = {'cuts': self.cuts}
        d['source'] = 'E2A Learn original teaching play (learn/lib/offball.py on spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/offball.py (off-ball movement, reactive defenders).'] + d.get('notes', [])[1:]
        return d
