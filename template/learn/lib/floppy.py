#!/usr/bin/env python3
"""E2A LEARN - FLOPPY / OFF-BALL SCREEN KIT (reusable, 2026-12-09, pilot E2AL-027 The Floppy Action).

Off-ball screens for a shooter (single screen, double screen side by side) and the defender who has to get through them.
Built on learn/lib/offball.py (cuts, reactive defenders) -> spacing -> mankit -> playkit, so the ball rules, the validator
(validate_man.py: legal screen, contact distance, defence active) and every Learn audit are the same.

The new piece is `chase()`: offball.follow() + BODIES. A chasing defender
  * never goes through a body: a hard floor (0.66 m from an opponent, 0.82 m from a team-mate) and a soft push before it;
  * goes AROUND a body on the side his target is on (a tangential steer), so he fights over / around the screen instead of
    sliding into it;
  * is SLOWED by a screen: the first time he comes within `hit` m of a screener named in `screens`, his speed is capped at
    `v_hit` m/s for `stall` s (the bump), and the contact time is returned so the play can record the screen with
    MPlay.screen(..., contact=t) (validator: target 0.6-1.3 m from a stationary screener at contact).
The shooter's paths are authored (cuts with plant and change of pace); every separation a screen creates comes out of the
defender's body physics.

Floppy alignment (coach frame, sx right of the basket line seen from half court, y from the baseline):
  O1 point guard top (0, 9.05) with the ball, O2 shooter under the basket, O3 single screener on the left block,
  O4 (block) + O5 (just above) double screen on the right, wings and corners empty.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, OFF, DEF, R4, r3  # noqa: E402
from spacing import unit  # noqa: E402
from offball import OBPlay, _ball_pos, stance_spot, DT  # noqa: E402

# screeners and shooter
S3, S4, S5 = (-2.8, 2.4), (2.8, 2.35), (3.1, 3.3)
SHOOT0 = (0.3, 1.05)
FLOPPY = {'name': 'floppy', 'ball': 'O1',
          'off': {'O1': (0.0, 9.05), 'O2': SHOOT0, 'O3': S3, 'O4': S4, 'O5': S5}}
# defence: X2 on the high side of the shooter, screeners guarded from the inside (lane side), X1 shades the passer's left
FLOPPY_D = {'X1': (-0.35, 8.12), 'X2': (0.2, 2.1), 'X3': (-1.95, 2.95), 'X4': (1.85, 2.45), 'X5': (2.15, 3.5)}
WING_L, WING_R = (-5.2, 6.3), (5.2, 6.3)
CORNER_L, CORNER_R = (-6.85, 1.3), (6.85, 1.3)
# shooter routes (shoulder to shoulder: 0.9-1.0 m from the screener's centre, never closer than 0.85)
BELOW_L, OUT_L, UP_L = (-2.95, 1.45), (-3.75, 2.3), (-4.3, 3.6)
BELOW_R, OUT4_R, OUT5_R, UP_R = (2.95, 1.42), (3.75, 2.22), (4.05, 3.35), (4.55, 4.6)


class FLPlay(OBPlay):
    def __init__(self, pid, title, align=FLOPPY, roles=None, deff=None):
        super().__init__(pid, title, align, roles)
        self.concept = 'e2a-learn-floppy'
        for x, p in dict(FLOPPY_D, **(deff or {})).items():
            mv = self.m[x]
            mv.wp = [[0.0, R4(p[0]), R4(p[1])]]
            mv.pos = tuple(p)
        self.contacts = []

    def chase(self, x, o, t0, t1, stances=None, stance='trail', lag=0.24, vmax=6.2, amax=9.0, k=42.0,
              avoid=None, screens=None, hit=0.8, v_hit=1.2, stall=0.4, r_opp=0.68, r_mate=0.84, crumb=0.24, pull=0.4):
        """defender x tracks attacker o (offball.follow) around bodies. avoid: pids that are obstacles (default: every
        other player except o); screens: {screener: stall s} that bump him. Returns {screener: contact time}."""
        mv = self.m[x]
        t0 = max(t0, mv.t)
        if t0 > mv.t + 1e-6:
            mv.wp.append([R4(t0), R4(mv.pos[0]), R4(mv.pos[1])])
        sched = stances or [(t0, stance)]
        avoid = [p for p in (avoid if avoid is not None else (OFF + DEF)) if p not in (x, o)]
        screens = dict(screens or {})
        px, py = mv.pos
        a0 = mv.at(t0 - 0.08)
        vx, vy = (px - a0[0]) / 0.08, (py - a0[1]) / 0.08
        c = 2 * math.sqrt(k)
        t = t0
        om = self.m[o]
        contact, stall_end = {}, -1.0
        while t < t1 - 1e-9:
            t += DT
            tr = max(0.0, t - lag)
            m = om.at(tr)
            mp = om.at(max(0.0, tr - 0.08))
            mvx, mvy = (m[0] - mp[0]) / 0.08, (m[1] - mp[1]) / 0.08
            st = [s for ts, s in sched if ts <= t + 1e-9]
            st = st[-1] if st else sched[0][1]
            b = _ball_pos(self, tr)
            if st == 'chase':
                # on his back: he runs the shooter's own path (a breadcrumb `crumb` s behind), pulled toward the
                # screener the shooter is rubbing (he cannot fit where the shooter's shoulder went): he runs into it
                cb = om.at(max(0.0, t - crumb))
                tg = cb
                near = [self.m[q].at(t) for q in screens if q not in contact]
                near = [q for q in near if math.dist(q, cb) < 1.9]
                if near:
                    q = min(near, key=lambda q: math.dist(q, cb))
                    u = unit(cb, q)
                    tg = (cb[0] + u[0] * pull, cb[1] + u[1] * pull)
            else:
                tg = stance_spot(st, m, b, (mvx, mvy))
            if st in ('deny', 'straight', 'sag', 'onball'):
                tg = (tg[0] + mvx * 0.15, tg[1] + mvy * 0.15)
            ax = k * (tg[0] - px) - c * vx
            ay = k * (tg[1] - py) - c * vy
            # bodies: soft push + tangential steer toward the side the target is on
            for q in avoid + [o]:
                qp = self.m[q].at(t)
                r = (r_opp if (q[0] != x[0]) else r_mate)
                dn = math.hypot(px - qp[0], py - qp[1])
                if q == o:
                    if 1e-6 < dn < 1.15:
                        ax += (px - qp[0]) / dn * 30 * (1.15 - dn)
                        ay += (py - qp[1]) / dn * 30 * (1.15 - dn)
                    continue
                if 1e-6 < dn < r + 0.45:
                    nx, ny = (px - qp[0]) / dn, (py - qp[1]) / dn
                    ax += nx * 40 * (r + 0.45 - dn)
                    ay += ny * 40 * (r + 0.45 - dn)
                    # target behind the body? steer round it on the target's side
                    gx, gy = tg[0] - px, tg[1] - py
                    if gx * -nx + gy * -ny > 0:
                        side = 1.0 if (nx * gy - ny * gx) > 0 else -1.0
                        txx, tyy = -ny * side, nx * side
                        ax += txx * 14
                        ay += tyy * 14
            # soft court bounds (the hard clamp below is only a safety net: hitting it is a jerk)
            if py < 1.25:
                ay += 70 * (1.25 - py) - (9 * vy if vy < 0 else 0.0)
            if abs(px) > 6.5:
                ax -= math.copysign(30 * (abs(px) - 6.5), px)
            A = math.hypot(ax, ay)
            if A > amax:
                ax, ay = ax / A * amax, ay / A * amax
            v0x, v0y = vx, vy
            vx, vy = vx + ax * DT, vy + ay * DT
            V = math.hypot(vx, vy)
            cap = v_hit if t < stall_end else vmax
            if V > cap:
                # the bump: he is held, never stopped dead (deceleration still limited below)
                f = cap / V
                vx, vy = vx * f, vy * f
            # braking toward his man (offball.follow)
            mo = om.at(t)
            mo2 = om.at(t + DT)
            dn = math.hypot(mo[0] - px, mo[1] - py)
            if dn > 1e-6:
                ux, uy = (mo[0] - px) / dn, (mo[1] - py) / dn
                omx, omy = (mo2[0] - mo[0]) / DT, (mo2[1] - mo[1]) / DT
                vr = (vx - omx) * ux + (vy - omy) * uy
                lim = math.sqrt(2 * 3.5 * max(0.0, dn - 0.85))
                if vr > lim:
                    vx, vy = vx - (vr - lim) * ux, vy - (vr - lim) * uy
            # braking toward bodies: the closing speed toward any body never exceeds what he can stop in before its
            # floor (he arrives at the screen and is held there, no bounce)
            for q in avoid:
                qp = self.m[q].at(t)
                qp2 = self.m[q].at(t + DT)
                qvx, qvy = (qp2[0] - qp[0]) / DT, (qp2[1] - qp[1]) / DT
                r = (r_opp if q[0] != x[0] else r_mate)
                dq = math.hypot(qp[0] - px, qp[1] - py)
                if dq > 1e-6:
                    ux, uy = (qp[0] - px) / dq, (qp[1] - py) / dq
                    # closing speed relative to the body (a screener walking into him makes him give ground early)
                    vr = (vx - qvx) * ux + (vy - qvy) * uy
                    lim = math.sqrt(2 * 7.0 * max(0.0, dq - r))
                    if vr > lim:
                        vx, vy = vx - (vr - lim) * ux, vy - (vr - lim) * uy
            dvx, dvy = vx - v0x, vy - v0y
            dv = math.hypot(dvx, dvy)
            lima = 9.8
            if dv > lima * DT:
                vx, vy = v0x + dvx / dv * lima * DT, v0y + dvy / dv * lima * DT
            nxp, nyp = px + vx * DT, py + vy * DT
            # hard floors
            for q in avoid + [o]:
                qp = self.m[q].at(t)
                r = 0.66 if q == o else (r_opp if q[0] != x[0] else r_mate)
                dn = math.hypot(nxp - qp[0], nyp - qp[1])
                if dn < r:
                    u = ((nxp - qp[0]) / dn, (nyp - qp[1]) / dn) if dn > 1e-6 else unit(qp, (px, py))
                    nxp, nyp = qp[0] + u[0] * r, qp[1] + u[1] * r
                    # remove the inward velocity component
                    vin = vx * -u[0] + vy * -u[1]
                    if vin > 0:
                        vx, vy = vx + vin * u[0], vy + vin * u[1]
                if q in screens and q not in contact and dn < hit:
                    contact[q] = r3(t)
                    stall_end = t + screens[q]
            # inside the half court (validator bounds |x| <= 7.2, y >= 0.35)
            nxp, nyp = max(-7.1, min(7.1, nxp)), max(0.45, nyp)
            px, py = nxp, nyp
            mv.wp.append([R4(t), R4(px), R4(py)])
        mv.pos, mv.t = (px, py), t
        mv.followed = True
        self.contacts.append({'x': x, 'o': o, 'contacts': contact})
        return contact

    def paced(self, pid, t0, pts, v_in=3.4, v_out=5.8, at=None, a_up=6.5, a_dn=6.0, tag='paced cut', name=None, a_lat=8.0):
        """change of pace: one continuous run along pts (Catmull-Rom), v_in until the point of the path nearest `at`
        (the screener), then explodes to v_out; starts from rest, stops with feet set (braking a_dn). Returns end time."""
        from playkit import catmull, arclen, at_s
        mv = self.m[pid]
        t0 = max(t0, mv.t)
        if t0 > mv.t + 1e-6:
            mv.wp.append([R4(t0), R4(mv.pos[0]), R4(mv.pos[1])])
        path = catmull([mv.pos] + [tuple(p) for p in pts], n=60)
        S = arclen(path)
        L = S[-1]
        s_sw = 0.0
        if at is not None:
            i = min(range(len(path)), key=lambda i: math.dist(path[i], at))
            s_sw = S[i]
        # (E2AL-027 QC) curvature cap: a runner cannot take a tight curl at full speed. Lateral acceleration
        # v^2 / R <= a_lat, with the braking into the bend planned ahead (backward pass at a_dn).
        ss = [k * 0.05 for k in range(int(L / 0.05) + 1)] + [L]
        pts_s = [at_s(path, S, x) for x in ss]
        vcap = [9.9] * len(ss)
        for k in range(len(ss)):
            a_, b_ = max(0, k - 6), min(len(ss) - 1, k + 6)
            if b_ - a_ < 4:
                continue
            P1, P2, P3 = pts_s[a_], pts_s[k], pts_s[b_]
            ar = abs((P2[0] - P1[0]) * (P3[1] - P1[1]) - (P2[1] - P1[1]) * (P3[0] - P1[0]))
            den = math.dist(P1, P2) * math.dist(P2, P3) * math.dist(P1, P3)
            if ar > 1e-9 and den > 1e-9:
                vcap[k] = math.sqrt(a_lat * den / (2 * ar))
        for k in range(len(ss) - 2, -1, -1):
            vcap[k] = min(vcap[k], math.sqrt(vcap[k + 1] ** 2 + 2 * a_dn * (ss[k + 1] - ss[k])))
        cap = lambda x: vcap[min(len(ss) - 1, int(x / 0.05))]
        s, v, t = 0.0, 0.0, t0
        keys = []
        while s < L - 1e-4:
            vt = v_in if s < s_sw else v_out
            vstop = math.sqrt(2 * a_dn * max(0.0, L - s))
            vt = min(vt, vstop, cap(s))
            if v < vt:
                v = min(vt, v + a_up * DT)
            else:
                v = max(vt, v - a_dn * 1.15 * DT)
            v = max(v, min(0.25, max(0.04, vstop)))
            s = min(L, s + v * DT)
            t += DT
            p = at_s(path, S, s)
            keys.append([R4(t), R4(p[0]), R4(p[1])])
        # smooth stop: the engine's spline is clamped (v = 0) at the end of a run, so the last ~0.3 m are re-timed as a
        # constant deceleration to rest (no 30+ m/s^2 spike on the final key)
        sk = [0.0]
        for a_, b_ in zip(keys, keys[1:]):
            sk.append(sk[-1] + math.dist(a_[1:], b_[1:]))
        if len(keys) > 4 and sk[-1] > 0.6:
            j = max(i for i in range(len(keys)) if sk[-1] - sk[i] >= 0.3)
            v0 = max(0.4, sk[j] - sk[j - 1]) / DT if j > 0 else 1.0
            v0 = min(v0, math.sqrt(2 * 3.5 * (sk[-1] - sk[j])) + 0.6)
            D = sk[-1] - sk[j]
            Tb = 2 * D / v0
            t_j = keys[j][0]
            s_j = S[-1] - D
            tail, k = [], 1
            while k * DT < Tb - 1e-6:
                tau = k * DT
                tail.append([R4(t_j + tau), *[R4(c) for c in at_s(path, S, s_j + v0 * tau - v0 * tau * tau / (2 * Tb))]])
                k += 1
            tail.append([R4(t_j + Tb), R4(pts[-1][0]), R4(pts[-1][1])])
            keys = keys[:j + 1] + tail
            t = t_j + Tb
        mv.wp += keys
        mv.pos, mv.t = tuple(pts[-1]), t
        mv.moves.append({'kind': 'paced', 't0': r3(t0), 't1': r3(t), 'L': r3(L), 'peak': v_out, 'tag': tag})
        self.cuts.append({'player': pid, 'kind': name or tag, 't0': r3(t0), 't1': r3(t)})
        return t

    def offscreen(self, screener, target, contact, t_set=0.0, t_off=None, legal=True, label=None):
        """record an off-ball screen with the contact chase() measured (None: the screen missed)"""
        if contact is None:
            return self.screen(screener, target, t_set, t_off if t_off is not None else t_set + 1.5, None, kind='offball', legal=legal, hit=False, label=label)
        return self.screen(screener, target, t_set, t_off or contact + 0.5, contact, kind='offball', legal=legal, label=label)

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['floppy'] = {'contacts': self.contacts}
        d['source'] = 'E2A Learn original teaching play (learn/lib/floppy.py on offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/floppy.py (off-ball screens, defenders that fight around bodies).'] + d.get('notes', [])[1:]
        return d
