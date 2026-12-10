#!/usr/bin/env python3
"""E2A LEARN - STAGGER SCREEN KIT (reusable, 2026-12-09, pilot E2AL-030 The Stagger Screen).

Two off-ball screens in a row for one cutter, with a defender whose path is PHYSICALLY blocked by the screeners. Built
on learn/lib/offball.py (cuts, reactive follow()) -> spacing -> mankit -> playkit, so the ball rules, validate_man.py
and the audits are the same as every Learn lesson.

New piece: `chase()` = offball.follow() + screen bodies. A set screener is a solid body for the defender:
  * the defender steers toward his stance target (trail = his man's hip, help spot = a shortcut, lock = high side);
  * when the straight line to that target passes through a screener, he aims at a point AROUND the screener on the
    chosen side ('over' = the side his man ran past = trailing; 'under' = the other side = the shortcut), so the
    route bends round the body instead of through it;
  * the first time he reaches 0.82 m of a set screener while closing on him = the CONTACT: it is recorded as a mankit
    screen event (validate_man: legal screen, contact 0.6-1.3 m) and he is slowed for 0.3 s (bump, <= 9.5 m/s2: the
    validator's acceleration bound) - the step he loses on the screen comes out of the physics, not out of a hand-placed
    point;
  * a hard floor keeps him >= 0.52 m from the screener's centre (validate allows 0.5 m during a screen).

Coach frame: sx metres to the right of the basket line seen from half court, y from the baseline, rim (0, 1.575).

    p = STPlay('e2al30-straight', 'straight cut', STAGGER)
    p.wait_set(...); t = p.run('O2', t0, PATH_STRAIGHT)
    p.chase('X2', 'O2', 0.0, t + 1.0, screens=['O4', 'O5'], stances=[(0, 'hip')], side='over')
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, R4, r3  # noqa: E402
from spacing import unit  # noqa: E402
from offball import OBPlay, stance_spot, _ball_pos, DT  # noqa: E402

# ------------------------------------------------------------------------------------------------ the alignment
# left-side stagger, ball at the top: shooter O2 low (short corner), first screener O4 on the lane line, second screener
# O5 outside the left elbow (3.8 m apart), passer O1 at the top, fifth player O3 in the weak-side (right) corner.
S1, S2 = (-2.6, 2.45), (-3.55, 6.15)
SHOOTER0 = (-4.55, 1.45)
WING = (-4.55, 7.85)
CORNER = (-6.65, 1.45)
TOP = (0.0, 9.05)
WEAK_C = (6.65, 1.35)
STAGGER = {'name': 'stagger (left side)', 'ball': 'O1',
           'off': {'O1': TOP, 'O2': SHOOTER0, 'O3': WEAK_C, 'O4': S1, 'O5': S2}}
ROLES = {'O1': 'Passer', 'O2': 'Shooter', 'O3': 'Fifth player (weak-side corner)', 'O4': 'First screener',
         'O5': 'Second screener'}
# starting defence: X2 on the shooter's ball side (top hip), X4 / X5 on the HIGH side of their screeners (they guard
# the screener and stay out of the shooter's lane), X3 sagged in help from the weak corner, X1 on the ball.
DEF0 = {'X1': (-0.2, 8.05), 'X2': (-3.85, 2.05), 'X3': (4.6, 2.6), 'X4': (-1.75, 3.15), 'X5': (-2.45, 5.6)}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class STPlay(OBPlay):
    def __init__(self, pid, title, align=STAGGER, roles=None, d0=None):
        r = dict(ROLES)
        r.update(roles or {})
        super().__init__(pid, title, align, roles=r)
        self.concept = 'e2a-learn-stagger'
        for x, pt in {**DEF0, **(d0 or {})}.items():
            mv = self.m[x]
            mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
            mv.pos = tuple(pt)
        self.stagger = {'screens': [], 'contacts': []}
        self.shot_ready = True

    # ------------------------------------------------------------------------------------------------ screeners
    def set_at(self, s, t_set, t_off, spot=None, kind='jog', target='X2', label=None, legal=True, hit=True):
        """screener s is SET (stationary) at `spot` (default: where he stands) from t_set to t_off. If he has to walk
        there, he arrives 0.15 s before t_set. The screen event (contact) is filled in by chase()."""
        if spot is not None and dist(self.m[s].pos, spot) > 0.05:
            # arrive at t_set - 0.15 (start early enough)
            from playkit import mj, MJ_PEAK
            L = dist(self.m[s].pos, spot)
            T = mj(L, MJ_PEAK.get(kind, 3.0))[0]
            self.lmove(s, max(self.m[s].t, t_set - 0.15 - T), [spot], kind, tag='sets the screen')
        self.m[s].hold(min(t_off, t_set + 0.05))
        ev = {'screener': s, 'target': target, 't_set': r3(t_set), 't_off': r3(t_off), 'label': label or f'{s.lower()}screen',
              'legal': legal, 'hit': hit, 'contact': None}
        self.stagger['screens'].append(ev)
        return ev

    def _screen_body(self, s, t=None):
        """the screen of screener s active at t (a screener can set more than one screen in a play)"""
        evs = [ev for ev in self.stagger['screens'] if ev['screener'] == s]
        if t is not None:
            for ev in evs:
                if ev['t_set'] - 0.3 <= t <= ev['t_off'] + 0.15:
                    return ev
            return None
        return evs[0] if evs else None

    # ------------------------------------------------------------------------------------------------ defender
    def chase(self, x, o, t0, t1, stances, screens=(), side='over', lag=0.28, vmax=5.9, amax=9.0, k=42.0,
              bump=0.35, avoid=(), see=None):
        """follow() with screen bodies. stances: [(t, stance)] where stance is a offball stance ('trail', 'deny', 'straight',
        'sag', ('help', pt)) or ('lock', pt) = high side: 0.95 m from his man toward pt. screens: screener ids whose SET
        window makes them solid. side: 'over' | 'under' | {screener: 'over'|'under'}. avoid: other bodies (ids) he must
        keep >= 0.7 m from (teammates, the screener's defender)."""
        mv = self.m[x]
        t0 = max(t0, mv.t)
        if t0 > mv.t + 1e-6:
            mv.wp.append([R4(t0), R4(mv.pos[0]), R4(mv.pos[1])])
        px, py = mv.pos
        a0 = mv.at(t0 - 0.08)
        vx, vy = (px - a0[0]) / 0.08, (py - a0[1]) / 0.08
        c = 2 * math.sqrt(k)
        om = self.m[o]
        sides, slow_until, slow_v, v_hit, t_hit = {}, -1.0, 99.0, 0.0, 0.0
        t = t0
        while t < t1 - 1e-9:
            t += DT
            tr = max(0.0, t - lag)
            m = om.at(tr)
            mp = om.at(max(0.0, tr - 0.08))
            mvx, mvy = (m[0] - mp[0]) / 0.08, (m[1] - mp[1]) / 0.08
            st = [s for ts, s in stances if ts <= t + 1e-9]
            st = st[-1] if st else stances[0][1]
            if isinstance(st, tuple) and st[0] == 'lock':
                u = unit(m, st[1])
                tg = (m[0] + u[0] * 0.95, m[1] + u[1] * 0.95)
            elif st == 'ihip':
                # chasing on the INSIDE hip (ball side): 0.45 m behind and 0.55 m to the ball side of his man's run -
                # the line a screener set beside the cutter's path cuts
                sp = math.hypot(mvx, mvy)
                b = _ball_pos(self, tr)
                if sp < 0.4:
                    u = unit(m, b)
                    tg = (m[0] + u[0] * 0.9, m[1] + u[1] * 0.9)
                else:
                    ex, ey = mvx / sp, mvy / sp
                    nx, ny = -ey, ex
                    if nx * (b[0] - m[0]) + ny * (b[1] - m[1]) < 0:
                        nx, ny = -nx, -ny
                    tg = (m[0] - ex * 0.45 + nx * 0.55 + mvx * 0.1, m[1] - ey * 0.45 + ny * 0.55 + mvy * 0.1)
            elif st == 'rimhip':
                # (2026-12-10, E2AL-041, opt-in) chasing on the RIM-SIDE hip: 0.45 m behind and 0.55 m toward the basket
                # side of his man's run - the line a screener set just below a cutter's path (Iverson cut) cuts
                sp = math.hypot(mvx, mvy)
                if sp < 0.4:
                    u = unit(m, RIM)
                    tg = (m[0] + u[0] * 0.9, m[1] + u[1] * 0.9)
                else:
                    ex, ey = mvx / sp, mvy / sp
                    nx, ny = -ey, ex
                    if nx * (RIM[0] - m[0]) + ny * (RIM[1] - m[1]) < 0:
                        nx, ny = -nx, -ny
                    ro = getattr(self, 'rimhip_off', 0.55)
                    tg = (m[0] - ex * 0.45 + nx * ro + mvx * 0.1, m[1] - ey * 0.45 + ny * ro + mvy * 0.1)
            elif st == 'hip':
                # tight chase: 0.75 m behind his man along the man's motion (on his hip)
                sp = math.hypot(mvx, mvy)
                if sp < 0.4:
                    u = unit(m, RIM)
                    tg = (m[0] + u[0] * 0.9, m[1] + u[1] * 0.9)
                else:
                    tg = (m[0] - mvx / sp * 0.55 + mvx * 0.12, m[1] - mvy / sp * 0.55 + mvy * 0.12)
            else:
                b = _ball_pos(self, tr)
                tg = stance_spot(st, m, b, (mvx, mvy))
                if st in ('deny', 'straight', 'sag', 'onball'):
                    tg = (tg[0] + mvx * 0.15, tg[1] + mvy * 0.15)
            tg0 = tg
            # screens: bend the route round a set screener that stands on the line to the target
            for s in screens:
                ev = self._screen_body(s, t)
                if not ev or not (ev['t_set'] - 0.25 <= t <= ev['t_off'] + 0.1):
                    continue
                sp_ = self.m[s].at(t)
                dx, dy = tg[0] - px, tg[1] - py
                L = math.hypot(dx, dy)
                if L < 1e-6:
                    continue
                ux, uy = dx / L, dy / L
                # closest approach of the segment p->tg to the screener
                w = (sp_[0] - px) * ux + (sp_[1] - py) * uy
                mode_ = side.get(s, 'over') if isinstance(side, dict) else side
                # a trailing defender reacts to the screen late (he is looking at his man): he only bends his route when
                # the body is within `see` m - so the screen HITS him; a defender who goes under has planned the route
                se_ = see.get(s) if isinstance(see, dict) else see
                rs = (se_ if se_ is not None else 0.72) if mode_ == 'over' else 2.6
                if w < -0.2 or w > L + 0.6 or dist((px, py), sp_) > rs:
                    continue
                cx, cy = px + ux * w, py + uy * w
                off = math.hypot(sp_[0] - cx, sp_[1] - cy)
                if off > 0.85:
                    continue
                if s not in sides:
                    mode = side.get(s, 'over') if isinstance(side, dict) else side
                    # 'over' = round the screener on the side his man ran past it (the man's closest approach to the
                    # screener over the whole chase); 'under' = the other side (the shortcut)
                    cp = min((om.at(tt * DT) for tt in range(int(t0 / DT), int(t1 / DT) + 1)), key=lambda q: dist(q, sp_))
                    uo = unit(sp_, cp)
                    sides[s] = uo if mode == 'over' else (-uo[0], -uo[1])
                nx, ny = sides[s]
                R = 0.86
                d_ = dist((px, py), sp_)
                ar = unit(sp_, (px, py))
                if d_ <= R + 0.03:
                    # on the body: slide round it (tangent), toward the chosen side, then toward the target
                    t1_, t2_ = (-ar[1], ar[0]), (ar[1], -ar[0])
                    ref = (nx, ny) if ar[0] * nx + ar[1] * ny < 0.85 else (ux, uy)
                    tv = t1_ if t1_[0] * ref[0] + t1_[1] * ref[1] >= t2_[0] * ref[0] + t2_[1] * ref[1] else t2_
                    tg = (px + tv[0] * 1.2 + ar[0] * 0.1, py + tv[1] * 1.2 + ar[1] * 0.1)
                else:
                    # tangent line from him to a circle of radius R round the screener, on the chosen side
                    al = math.asin(min(1.0, R / d_))
                    bx, by = (sp_[0] - px) / d_, (sp_[1] - py) / d_
                    best = None
                    for sg in (1, -1):
                        ca, sa = math.cos(sg * al), math.sin(sg * al)
                        dx_, dy_ = bx * ca - by * sa, bx * sa + by * ca
                        Lt = math.sqrt(max(0.0, d_ * d_ - R * R))
                        tp_ = (px + dx_ * Lt, py + dy_ * Lt)
                        sc = (tp_[0] - sp_[0]) * nx + (tp_[1] - sp_[1]) * ny
                        if best is None or sc > best[0]:
                            best = (sc, dx_, dy_, Lt)
                    _, dx_, dy_, Lt = best
                    tg = (px + dx_ * (Lt + 0.4), py + dy_ * (Lt + 0.4))
            # seek: desired velocity toward the (possibly bent) target; its speed comes from the distance to the REAL
            # stance target plus his man's speed (he runs while going round a screen, he settles on arrival)
            dx, dy = tg[0] - px, tg[1] - py
            L = math.hypot(dx, dy)
            Lr = math.hypot(tg0[0] - px, tg0[1] - py)
            vdes = min(vmax, math.hypot(mvx, mvy) + 2.6 * Lr)
            if L > 1e-6:
                dvx_, dvy_ = dx / L * vdes, dy / L * vdes
            else:
                dvx_, dvy_ = 0.0, 0.0
            ax = (dvx_ - vx) / 0.22
            ay = (dvy_ - vy) / 0.22
            mo = om.at(t)
            dn = math.hypot(px - mo[0], py - mo[1])
            if 1e-6 < dn < 1.0:
                ax += (px - mo[0]) / dn * 30 * (1.0 - dn)
                ay += (py - mo[1]) / dn * 30 * (1.0 - dn)
            for q in avoid:
                qo = self.m[q].at(t)
                dq = math.hypot(px - qo[0], py - qo[1])
                if 1e-6 < dq < 1.1:
                    ax += (px - qo[0]) / dq * 40 * (1.1 - dq)
                    ay += (py - qo[1]) / dq * 40 * (1.1 - dq)
            A = math.hypot(ax, ay)
            if A > amax:
                ax, ay = ax / A * amax, ay / A * amax
            v0x, v0y = vx, vy
            vx, vy = vx + ax * DT, vy + ay * DT
            V = math.hypot(vx, vy)
            cap = vmax if t > slow_until else min(vmax, max(slow_v, v_hit - 10.0 * (t - t_hit)))
            if V > cap:
                vx, vy = vx / V * cap, vy / V * cap
            # contact with a set screener: first time within 0.82 m while closing on him
            for s in screens:
                ev = self._screen_body(s, t)
                if not ev or ev['contact'] is not None or not ev.get('hit', True) or not (ev['t_set'] - 0.05 <= t <= ev['t_off']):
                    continue
                sp_ = self.m[s].at(t)
                ds = dist((px, py), sp_)
                if ds <= 0.9:
                    ux, uy = (sp_[0] - px) / max(ds, 1e-6), (sp_[1] - py) / max(ds, 1e-6)
                    vc = vx * ux + vy * uy
                    if vc > 0.6 or ev.get('force'):
                        ev['contact'] = r3(t)
                        ev['target'] = x
                        self.stagger['contacts'].append({'screener': s, 'defender': x, 't': r3(t), 'v': round(math.hypot(vx, vy), 2)})
                        v_hit, t_hit = math.hypot(vx, vy), t
                        slow_until, slow_v = t + bump, max(1.2, v_hit * 0.45)
            # braking curve toward a set screener: he runs into the body and is stopped by it (<= 10.5 m/s2, the hard
            # contact), never through it
            braking = False
            for s in screens:
                ev = self._screen_body(s, t)
                if not ev or not (ev['t_set'] - 0.05 <= t <= ev['t_off'] + 0.1):
                    continue
                sp_ = self.m[s].at(t)
                ds = dist((px, py), sp_)
                if ds < 1e-6 or ds > 2.0:
                    continue
                ux, uy = (sp_[0] - px) / ds, (sp_[1] - py) / ds
                vr = vx * ux + vy * uy
                lim = math.sqrt(2 * 10.5 * max(0.0, ds - 0.6))
                if vr > lim:
                    vx, vy = vx - (vr - lim) * ux, vy - (vr - lim) * uy
                    braking = True
            # braking curve toward his own man (never runs into his back)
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
            am = 11.0 if braking else 9.5
            if dv > am * DT:
                vx, vy = v0x + dvx / dv * am * DT, v0y + dvy / dv * am * DT
            px, py = px + vx * DT, py + vy * DT
            # hard floors: his man 0.66 m, a screener 0.55 m, other bodies 0.66 m (a teammate 0.84 m)
            for q, fl in [(o, 0.66)] + [(s, 0.55) for s in screens] + [(q, 0.84 if q[0] == x[0] else 0.66) for q in avoid]:
                qo = self.m[q].at(t)
                dq = math.hypot(px - qo[0], py - qo[1])
                if dq < fl:
                    u = unit(qo, (px, py)) if dq > 1e-6 else unit(qo, RIM)
                    px, py = qo[0] + u[0] * fl, qo[1] + u[1] * fl
                    vn = vx * u[0] + vy * u[1]
                    if vn < 0:          # slide along the body: drop the velocity into it
                        vx, vy = vx - vn * u[0], vy - vn * u[1]
            mv.wp.append([R4(t), R4(px), R4(py)])
        mv.pos, mv.t = (px, py), t
        mv.followed = True
        return t

    # ------------------------------------------------------------------------------------------------ output
    def commit_screens(self):
        """turn the stagger screens into mankit screen events (actions 'screen' + 'bump', validate_man checks)"""
        for ev in self.stagger['screens']:
            if ev.get('done'):
                continue
            ev['done'] = True
            # an open-ended screen lasts until the screener moves again (or the end of the ball action)
            mv = self.m[ev['screener']]
            moving = [w[0] for a, w in zip(mv.wp, mv.wp[1:]) if w[0] > ev['t_set'] + 0.05 and dist(a[1:], w[1:]) > 0.004]
            lim = (moving[0] - 0.04) if moving else max(mv.t, self.tb) + 0.6
            ev['t_off'] = r3(min(ev['t_off'], lim))
            self.screen(ev['screener'], ev['target'], ev['t_set'], ev['t_off'], contact=ev['contact'], kind='off-ball',
                        legal=ev['legal'], hit=ev['hit'] and ev['contact'] is not None, label=ev['label'])

    def finish(self, end=None, tail=1.2):
        self.commit_screens()
        return super().finish(end, tail)

    def write(self, out_dir=None):
        """smooth every track (helpkit.smooth_tracks: 0.16 s zero-phase moving average, removes the corner / contact
        acceleration spikes of the 1/120 s test-play check); a layup shooter keeps his exact sparse track from 0.55 s before
        the take-off (the engine interpolates it with a cubic spline; take-off and finish stay where the layup law put them). Then the
        shared ball rules, as playkit.write."""
        from playkit import ball_rules, SECURE_CATCH, PLAYS_DIR
        from helpkit import smooth_tracks
        import json
        d = self.to_dict()
        raw = {k: [list(w) for w in v] for k, v in d['tracks'].items()}
        smooth_tracks(d)
        for e in d['ball']:
            if e['type'] == 'layup':     # the layup approach and take-off: back to the exact sparse track
                pid, tb = e['player'], e['t0'] - 0.55
                d['tracks'][pid] = [w for w in d['tracks'][pid] if w[0] < tb - 0.06] + [w for w in raw[pid] if w[0] >= tb]
        ball_rules(d, getattr(self, 'secure_catch', SECURE_CATCH))
        json.dump(d, open(os.path.join(out_dir or PLAYS_DIR, self.pid + '.json'), 'w'), indent=1)
        return d

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['stagger'] = {k: v for k, v in self.stagger.items()}
        d['source'] = 'E2A Learn original teaching play (learn/lib/stagger.py on offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/stagger.py (stagger screens, defenders blocked by the screeners).'] + d.get('notes', [])[1:]
        return d
