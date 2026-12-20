#!/usr/bin/env python3
"""E2A LEARN - MAN-TO-MAN FULL-COURT PRESSURE KIT (reusable, 2026-12-09, pilot E2AL-019 "Breaking Man-to-Man
Full-Court Pressure"; defensive rules shared with E2AL-018 "Run and Jump", thread jy7wni, learn/lib/runjump.py).

Additive: fullcourt.py / pressbreak.py / playkit.py are unchanged. Same coach frame as fullcourt.py (offence attacks the
y = 0 basket, centre line y = 14, throw-in from behind y = 28, sx > 0 = right; engine x = -sx).

The offence is scripted (moves, dribbles, passes, layups, as in every Learn play). The DEFENCE IS COMPUTED from rules
by MPPlay.defend(): every defender follows an assignment timeline and a physical pursuit controller (reaction lag, speed
and acceleration limits), so every defender reacts coherently to what the offence really does.

Defensive rules (E2AL-018 numbers where they exist):
  man          Xn guards On from the start (D1-D5 labels). Modes per defender, changeable over time:
    onball     the ball handler: 1.0-1.2 m in front (towards the basket he attacks), on the MIDDLE shoulder (shaded 0.45 m
               to the middle: pushes the dribble to the sideline). Inbounder (out of bounds): in front of him, 1 m inside
               the court, between the ball and the middle (D4 in E2AL-018).
    deny         one pass away: on the passing line man -> ball, `deny` m from his man (0.9 m = full denial), a step up-court.
    help         two passes away / run and jump helper: on the line man -> ball at 35 % (max 3.2 m from his man), a step
                 towards his basket.
    safety       (D5) mirrors the ball sideways, always >= 1 m deeper than the deepest attacker while the ball is in the
                 backcourt (E2AL-005 / 018 rule), then guards his man.
  jump         run and jump (E2AL-018): the jumper leaves his man when the dribbler is ~4.5 m away, sprints ~0.9 s and
               arrives STOPPED and square 0.8 m in front of the dribbler's path (never from behind). Then SWITCH (the beaten
               defender runs to the jumper's man), TRAP (the beaten defender closes the middle / back side at ~1 m) or
               ROTATE (a third defender picks up the jumper's man).
  spot         go to a point (steal lane, recover to the paint) and stay there.
  lag          a beaten / late defender reacts later (V-cut, change of pace): longer reaction time over a window.

Pursuit controller: desired velocity = feed-forward of the target's own velocity + (target - pos) / tau, capped at
vmax (6.0 m/s sprint, 3.2 m/s while shuffling in a stance); acceleration capped at amax (7.5 m/s2). No teleport, no
instant turn, no defender running through a player (targets keep 0.75 m from every other player).

  P = setup_mp('e2al19-c3-vcut', 'V-cut vs denial', align='deny')
  ... offence script ...
  P.mode('X1', 'deny', 0.0, deny=0.9)
  P.lag('X1', 0.9, 1.6, 0.45)                  # beaten by the plant
  P.jump('X2', 'O1', 3.1)                      # run and jump
  P.switch('X1', 'O2', 3.6)
  P.finish(); P.defend(); P.write()             # reg() in the episode does this
"""
import math

from playkit import r3, R4
from fullcourt import FCPlay, L_COURT
from pressbreak import S, SPOTS_PB

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)
LABEL = {'X1': 'D1', 'X2': 'D2', 'X3': 'D3', 'X4': 'D4', 'X5': 'D5', 'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5'}

# ------------------------------------------------------------------------------------------------ alignments
# 'deny'  : press-break alignment (E2AL-006 balanced) vs full denial of the first catch
# 'rj'    : E2AL-018 run-and-jump alignment (first catch conceded to O1, O2 up the right sideline, O3 weak side, O5 deep)
ALIGN_MP = {
    'deny': {'O4': (1.35, 28.75), 'O1': (3.6, 22.6), 'O2': (-3.6, 22.6), 'O3': (0.0, 18.0), 'O5': (-1.6, 11.6)},
    'rj':   {'O4': (1.35, 28.75), 'O1': (4.0, 24.5), 'O2': (5.6, 14.8), 'O3': (-3.6, 20.0), 'O5': (-1.5, 10.0)},
}


def _d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _u(vx, vy):
    L = math.hypot(vx, vy) or 1.0
    return vx / L, vy / L


def _cl(p):
    return (max(-7.05, min(7.05, p[0])), max(0.45, min(27.5, p[1])))


class MPPlay(FCPlay):
    """FCPlay + man-to-man pressure computed from rules (defend())."""

    def __init__(self, pid, title, concept='e2a-learn-manpress'):
        super().__init__(pid, title, concept=concept)
        self.plan = {x: [] for x in DEF}       # [(t, dict)] assignment / mode changes
        self.lags = {x: [] for x in DEF}       # [(t0, t1, lag)]
        self.pb = {'inbound': True, 'ballReady': 0.0}
        self.mp_events = []
        self.screens = []
        self._cur = {}
        for i, x in enumerate(DEF):
            self.plan[x].append((0.0, {'mode': 'man', 'man': OFF[i], 'deny': 0.95}))

    # ---------------------------------------------------------------- defensive script
    def mode(self, x, mode, t, **kw):
        """from t: x plays `mode` ('man' auto, 'onball', 'deny', 'help', 'safety', 'spot', 'hold') with options
        man=, deny= (m from his man), at= (spot), vmax=, tau="""
        prev = dict(self.plan[x][-1][1]) if self.plan[x] else {}
        prev.pop('at', None)
        prev.pop('force', None)
        prev.update({'mode': mode, **kw})
        self.plan[x].append((t, prev))
        self.plan[x].sort(key=lambda a: a[0])

    def guard(self, x, o, t, mode='man', **kw):
        self.mode(x, mode, t, man=o, **kw)

    def lag(self, x, t0, t1, lag=0.45):
        self.lags[x].append((t0, t1, lag))

    def spot(self, x, t, at, vmax=None):
        self.mode(x, 'spot', t, at=tuple(at), **({'vmax': vmax} if vmax else {}))

    def jump(self, x, ball, t, ahead=0.8, travel=0.9, label='JUMP'):
        """run and jump: x leaves his man at t and arrives (stopped, square) `ahead` m in front of `ball`'s path at
        t + travel. Returns the arrival time. The target point is computed from the scripted track of the dribbler."""
        ta = t + travel
        p, q = self.pos(ball, ta), self.pos(ball, ta + 0.25)
        ux, uy = _u(q[0] - p[0], q[1] - p[1])
        if math.hypot(q[0] - p[0], q[1] - p[1]) < 0.05:
            ux, uy = _u(RIM[0] - p[0], RIM[1] - p[1])
        tgt = _cl((p[0] + ux * ahead, p[1] + uy * ahead))
        self.mode(x, 'spot', t, at=tgt, vmax=6.0, tau=0.22, ff=0.0)
        self.mode(x, 'onball', ta + 0.05, man=ball, front=0.85)
        self.mp_events.append({'type': 'jump', 't': r3(t), 'arrive': r3(ta), 'by': x, 'on': ball, 'label': label})
        self.events.append({'type': 'jump', 't': r3(t), 'by': x, 'ball': ball})
        self.mark('jump', t)
        self.mark('jump_arrive', ta)
        return ta

    def switch(self, x, o, t, mode='man', **kw):
        self.guard(x, o, t, mode, **kw)
        self.mp_events.append({'type': 'switch', 't': r3(t), 'by': x, 'to': o})

    def trap2(self, x, ball, t, side=1.0, until=None, front=False):
        """second trapper: x closes the middle / back side of `ball` at ~1 m (no contact); front=True closes the middle /
        front side instead (a trapper arriving from down-court never circles the ball)"""
        self.mode(x, 'trapper', t, man=ball, side=side, front=front)
        self.mp_events.append({'type': 'trap', 't': r3(t), 'by': x, 'on': ball})

    # ---------------------------------------------------------------- offence helpers
    def screen(self, screener, target, t_set, t_off, contact=None, legal=True, hold=0.55):
        """legal (stationary) screen by `screener` on defender `target` from t_set to t_off; contact = when the defender
        meets it: he is held on the screen for `hold` s (bump), then resumes his rule (he is late = separation)."""
        ev = {'screener': screener, 'target': target, 't_set': r3(t_set), 't_off': r3(t_off), 'contact': r3(contact) if contact else None,
              'kind': 'off', 'legal': legal, 'hit': bool(contact)}
        self.screens.append(ev)
        self.act(screener, {'type': 'screen', 'face': target, 'from': r3(t_set - 0.06), 'to': r3(t_off)})
        if contact:
            self.act(target, {'type': 'bump', 'from': r3(contact - 0.04), 'to': r3(contact + 0.36)})
            self.mode(target, 'hold', contact)
            self.mode(target, self.plan[target][-2][1]['mode'] if len(self.plan[target]) > 1 else 'man', contact + hold)
            self.lag(target, contact + hold, contact + hold + 0.6, 0.45)
        self.mark('screen', t_set)
        if contact:
            self.mark('screen_hit', contact)
        return ev

    def inbound(self, inb, rec, t0, style='chest', step_in=None, lob=None, **kw):
        """throw-in (FCPlay.inbound) + the man-press rule after it: the inbounder's defender drops into the middle lane
        (the pass back is conceded, E2AL-018). lob = dict(arc=, speed=) for a long overhead throw-in."""
        if lob:
            c = self.lob(inb, rec, t0, **lob)
            self.oob = [o for o in self.oob if o['player'] != inb] + [{'player': inb, 'to': r3(t0 + 0.25)}]
            self.events.append({'type': 'throw-in', 't': r3(t0), 'from': inb, 'to': rec})
            self.mark('inbound', t0)
            self.mark('inbound_c', c)
            if step_in:
                self.oob[-1]['to'] = r3(self.move(inb, t0 + 0.35, [step_in], 'jog', tag='step in'))
        else:
            c = super().inbound(inb, rec, t0, style=style, step_in=step_in, **kw)
        for x, plan in self.plan.items():
            if self._state(x, t0).get('man') == inb:
                self.mode(x, 'help', t0 + 0.2, helpmax=4.5)
        return c

    def chin(self, pid, t0, t1):
        """ball held strong under the chin, elbows out (v33 'chin' pose while holding)"""
        self.act(pid, {'type': 'chin', 'from': r3(t0), 'to': r3(t1)})

    # ---------------------------------------------------------------- helpers
    def holder_at(self, t):
        for e in self.ball:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return e['player'], e
            if e['type'] in ('pass',) and e['t0'] <= t <= e['t1']:
                return e['to'], e            # in flight: defenders already react to the receiver
        return None, None

    def ball_xy(self, t):
        for e in self.ball:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return self.pos(e['player'], t)
            if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
                a, b = self.pos(e['from'], e['t0']), self.pos(e['to'], e['t1'])
                f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
        return None

    def _state(self, x, t):
        s = self.plan[x][0][1]
        for tt, d in self.plan[x]:
            if tt <= t + 1e-9:
                s = d
        return s

    def _lag(self, x, t):
        lg = 0.16
        for a, b, v in self.lags[x]:          # ramped in / out over 0.3 s (no jump of the target)
            if a - 0.3 <= t <= b + 0.3:
                k = min(1.0, (t - (a - 0.3)) / 0.3, ((b + 0.3) - t) / 0.3)
                lg = max(lg, 0.16 + (v - 0.16) * max(0.0, k))
        return lg

    def _target(self, x, t, deepest):
        st = self._state(x, t)
        mode = st['mode']
        if mode == 'spot':
            return st['at'], st
        if mode == 'hold':
            return None, st
        o = st.get('man')
        lg = self._lag(x, t)
        po = self.pos(o, max(0.0, t - lg))
        h, ev = self.holder_at(t)
        bxy = self.ball_xy(t)
        if h is None and bxy is None and t > 0.5:
            return None, st                 # after the shot: everybody stops where he is (eased by the controller)
        if mode == 'trapper':
            # behind / middle side of the ball handler at 1.0 m
            sgn = 1.0 if po[0] >= 0 else -1.0
            ux, uy = _u(-sgn * 0.8, -0.6 if st.get('front') else 0.6)
            return _cl((po[0] + ux * 1.0, po[1] + uy * 1.0)), st
        if mode == 'man':
            if h == o:
                mode = 'onball'
            elif x == 'X5' and deepest is not None and bxy is not None and bxy[1] > 14.0:
                mode = 'safety'
            elif st.get('deny', 0) and bxy is not None and _d(po, bxy) < 9.5:
                mode = 'deny'
            else:
                mode = 'help'
        if mode == 'onball':
            if po[1] > L_COURT:                       # thrower-in out of bounds: in front of him, inside the court
                return (po[0] - (0.35 if po[0] > 0 else -0.35), L_COURT - 0.95), st
            front = st.get('front', 1.1)
            ux, uy = _u(RIM[0] - po[0], RIM[1] - po[1])
            me = self._cur.get(x)
            if me is not None and st.get('trail', True):
                rx, ry = me[0] - po[0], me[1] - po[1]
                along = rx * ux + ry * uy               # > 0: in front of him (towards the rim)
                if along < 0.2 and math.hypot(rx, ry) < 3.0:
                    # beaten: chase on his hip (the side the defender is on), never through his body. The hip is taken
                    # from his CURRENT position (the lag only delays the reaction, the chaser never aims at his path)
                    pc = self.pos(o, t)
                    rx, ry = me[0] - pc[0], me[1] - pc[1]
                    side = 1.0 if (rx * -uy + ry * ux) >= 0 else -1.0
                    hl, hf = st.get('hip', (0.9, 0.1))    # (lateral, forward) m: forward < 0 = trails further back
                    return _cl((pc[0] - uy * side * hl + ux * hf, pc[1] + ux * side * hl + uy * hf)), st
            mid = -0.45 if po[0] > 0.6 else (0.45 if po[0] < -0.6 else 0.0)
            if st.get('shade') is not None:
                mid = st['shade']               # explicit shade (sx metres): + = on his right
            return _cl((po[0] + ux * front + mid, po[1] + uy * front)), st
        if bxy is None:
            bxy = (0.0, 20.0)
        wob = 0.28 * math.sin(2 * math.pi * t / 1.7 + int(x[1]) * 1.3)      # stance shuffle (never static)
        if mode == 'deny':
            dd = st.get('deny', 0.95)
            # on the passing line man -> ball, a step up-court (towards the basket he defends), always dd m from his man
            ux, uy = _u(bxy[0] - po[0], bxy[1] - po[1])
            vx, vy = _u(ux + 0.35 * (RIM[0] - po[0]) / max(1.0, _d(po, RIM)), uy - 0.45)
            return _cl((po[0] + vx * dd - vy * wob * 0.5, po[1] + vy * dd + vx * wob * 0.5)), st
        if mode == 'safety':
            k = min(3.2, 0.35 * _d(po, bxy))
            ux, uy = _u(bxy[0] - po[0], bxy[1] - po[1])
            p = (po[0] + ux * k, po[1] + uy * k - 0.6)
            p = (p[0] * 0.6 + bxy[0] * 0.15 + 1.4 * wob, min(p[1], deepest - 1.0))
            return _cl(p), st
        gh = getattr(self, 'gap_help', {}).get(x)
        if gh:
            # (E2AL-054 V3, opt-in) help in the GAP, goal-side: in a full-court press the ball is usually up-court from
            # the man, so the default help point (35 % towards the ball) puts the helper IN FRONT of his man and a pass
            # over the top beats him. Here: shaded sideways towards the ball (the middle), but always a step towards
            # the basket from his man (between man and basket, seeing man and ball).
            lat = max(-gh.get('latmax', 1.8), min(gh.get('latmax', 1.8), gh.get('lat', 0.4) * (bxy[0] - po[0])))
            near = _d(po, bxy) < gh.get('near', 9.5)
            g = gh.get('goal', 1.1) if near else gh.get('goal_far', 0.6)
            rx, ry = _u(RIM[0] - po[0], RIM[1] - po[1])
            return _cl((po[0] + lat + rx * g - ry * wob, po[1] + ry * g + rx * wob)), st
        # help
        k = min(st.get('helpmax', 3.2), 0.35 * _d(po, bxy))
        ux, uy = _u(bxy[0] - po[0], bxy[1] - po[1])
        return _cl((po[0] + ux * k - uy * wob, po[1] + uy * k - 0.6 + ux * wob)), st

    # ---------------------------------------------------------------- the defence
    def defend(self, dt=0.02, amax=7.0):
        """compute every defender track from the rules (call after finish(): offence and ball are final)"""
        END = self.END
        n = int(round((END + 0.5) / dt))      # simulated 0.5 s past the end: no spline clamp (forced stop) inside the clip
        P = {x: self.m[x].wp[0][1:] for x in DEF}
        P = {x: (v[0], v[1]) for x, v in P.items()}
        V = {x: (0.0, 0.0) for x in DEF}
        prevT = {x: None for x in DEF}
        out = {x: [[0.0, R4(P[x][0]), R4(P[x][1])]] for x in DEF}
        runs = {x: [] for x in DEF}
        for i in range(1, n + 1):
            t = i * dt
            hb, _ = self.holder_at(t)
            ys = [self.pos(o, t)[1] for o in OFF if self.pos(o, t)[1] < L_COURT]
            deepest = min(ys) if ys else None
            self._cur = P
            for x in DEF:
                tgt, st = self._target(x, t, deepest)
                if tgt is None:
                    tgt = P[x]
                tgt = (max(-6.8, min(6.8, tgt[0])), max(1.0, min(27.3, tgt[1])))     # targets well inside the lines
                # keep 0.75 m from every OTHER player (push the target out)
                for k in OFF + DEF:
                    if k == x:
                        continue
                    q = self.pos(k, t) if k in OFF else P[k]
                    dd = _d(tgt, q)
                    lim = 0.72 if k in OFF else 0.8
                    if dd < lim:
                        ux, uy = _u(tgt[0] - q[0], tgt[1] - q[1]) if dd > 1e-3 else (1.0, 0.0)
                        tgt = (q[0] + ux * lim, q[1] + uy * lim)
                tv = (0.0, 0.0)
                if prevT[x] is not None and st.get('ff', 1.0) > 0:
                    tv = ((tgt[0] - prevT[x][0]) / dt, (tgt[1] - prevT[x][1]) / dt)
                    sp = math.hypot(*tv)
                    if sp > 6.0:
                        tv = (tv[0] * 6.0 / sp, tv[1] * 6.0 / sp)
                prevT[x] = tgt
                tau = st.get('tau', 0.3)
                dv = ((tgt[0] - P[x][0]) / tau + tv[0] * st.get('ff', 1.0), (tgt[1] - P[x][1]) / tau + tv[1] * st.get('ff', 1.0))
                vmax = st.get('vmax', 6.0)
                sp = math.hypot(*dv)
                if sp > vmax:
                    dv = (dv[0] * vmax / sp, dv[1] * vmax / sp)
                # braking: arrive stopped (v^2 <= 2 a d)
                dist = _d(tgt, P[x])
                vb = math.sqrt(2 * amax * 0.8 * dist)
                sp = math.hypot(*dv)
                if sp > vb + math.hypot(*tv):
                    k = (vb + math.hypot(*tv)) / sp
                    dv = (dv[0] * k, dv[1] * k)
                # soft contact avoidance: the closing speed towards any body is limited by the remaining gap
                for k in OFF + DEF:
                    if k == x:
                        continue
                    q = self.pos(k, t) if k in OFF else P[k]
                    lim = 0.9 if k in OFF else 0.95
                    dd = _d(P[x], q)
                    if dd < 2.6:
                        ux, uy = _u(q[0] - P[x][0], q[1] - P[x][1])
                        qv = (0.0, 0.0)
                        if k in OFF:
                            q2 = self.pos(k, t + 0.04)
                            qv = ((q2[0] - q[0]) / 0.04, (q2[1] - q[1]) / 0.04)
                        rel = (dv[0] - qv[0]) * ux + (dv[1] - qv[1]) * uy      # closing speed
                        cap = math.sqrt(2 * amax * 0.5 * max(0.0, dd - lim))
                        if rel > cap:
                            dv = (dv[0] - ux * (rel - cap), dv[1] - uy * (rel - cap))
                # the lines: outward speed limited by the room left (no stop on the line)
                bx_, by_ = dv
                room = lambda r: math.sqrt(2 * amax * 0.7 * max(0.0, r))
                bx_ = min(bx_, room(7.0 - P[x][0])) if bx_ > 0 else max(bx_, -room(P[x][0] + 7.0))
                by_ = min(by_, room(27.45 - P[x][1])) if by_ > 0 else max(by_, -room(P[x][1] - 0.5))
                dv = (bx_, by_)
                ax, ay = (dv[0] - V[x][0]) / dt, (dv[1] - V[x][1]) / dt
                a = math.hypot(ax, ay)
                if a > amax:
                    ax, ay = ax * amax / a, ay * amax / a
                V[x] = (V[x][0] + ax * dt, V[x][1] + ay * dt)
                nP = _cl((P[x][0] + V[x][0] * dt, P[x][1] + V[x][1] * dt))
                # body contact constraint: never closer than 0.68 m to an attacker / 0.82 m to a team-mate
                for k in OFF + DEF:
                    if k == x:
                        continue
                    q = self.pos(k, t) if k in OFF else P[k]
                    lim = 0.63 if k in OFF else 0.79
                    dd = _d(nP, q)
                    if dd < lim:
                        ux, uy = _u(nP[0] - q[0], nP[1] - q[1]) if dd > 1e-3 else _u(P[x][0] - q[0], P[x][1] - q[1])
                        nP = (q[0] + ux * lim, q[1] + uy * lim)
                        # drop the velocity component into the body
                        vn = V[x][0] * -ux + V[x][1] * -uy
                        if vn > 0:
                            V[x] = (V[x][0] + ux * vn, V[x][1] + uy * vn)
                cap_ = getattr(self, 'step_cap', None)      # opt-in (E2AL-038): a contact push never makes a body faster
                if cap_:
                    sx_, sy_ = nP[0] - P[x][0], nP[1] - P[x][1]
                    sl_ = math.hypot(sx_, sy_)
                    if sl_ > cap_ * dt:
                        nP = (P[x][0] + sx_ * cap_ * dt / sl_, P[x][1] + sy_ * cap_ * dt / sl_)
                P[x] = _cl(nP)
                if i % 2 == 0 or i == n:   # keys every 0.04 s
                    out[x].append([R4(t), R4(P[x][0]), R4(P[x][1])])
                runs[x].append(math.hypot(*V[x]))
        # smoothing (moving average over 0.2 s, twice): the contact constraint can bend a path inside one step; the
        # render spline must not see that as a jerk. A last pass keeps the body distances after the smoothing.
        for x in DEF:
            k = out[x]
            for _ in range(getattr(self, 'smooth_passes', 2)):      # (E2AL-054, opt-in) more passes = softer hip-chase switches
                sm = [k[0]]
                N = len(k)
                for j in range(1, N):
                    win = [k[min(N - 1, max(0, j + d))] for d in range(-2, 3)]     # ends held
                    wgt = min(1.0, j / 12.0)                                    # blended in over 0.5 s (start from rest)
                    sm.append([k[j][0], k[j][1] * (1 - wgt) + wgt * sum(w[1] for w in win) / 5,
                               k[j][2] * (1 - wgt) + wgt * sum(w[2] for w in win) / 5])
                k = sm
            out[x] = k
        for j in range(len(out[DEF[0]])):
            t = out[DEF[0]][j][0]
            for x in DEF:
                q0 = (out[x][j][1], out[x][j][2])
                for kk in OFF + DEF:
                    if kk == x:
                        continue
                    q = self.pos(kk, t) if kk in OFF else (out[kk][j][1], out[kk][j][2])
                    lim = 0.63 if kk in OFF else 0.8
                    dd = _d(q0, q)
                    if 1e-3 < dd < lim:
                        ux, uy = _u(q0[0] - q[0], q0[1] - q[1])
                        q0 = (q[0] + ux * lim, q[1] + uy * lim)
                out[x][j] = [t, R4(q0[0]), R4(q0[1])]
        if getattr(self, 'step_cap', None):     # opt-in: the last body push never makes a defender faster than the cap
            for x in DEF:
                k = out[x]
                for j in range(1, len(k)):
                    st_ = k[j][0] - k[j - 1][0]
                    sx_, sy_ = k[j][1] - k[j - 1][1], k[j][2] - k[j - 1][2]
                    sl_ = math.hypot(sx_, sy_)
                    if st_ > 0 and sl_ > self.step_cap * st_:
                        f_ = self.step_cap * st_ / sl_
                        k[j] = [k[j][0], R4(k[j - 1][1] + sx_ * f_), R4(k[j - 1][2] + sy_ * f_)]
        for x in DEF:
            mv = self.m[x]
            mv.wp = out[x]
            mv.pos, mv.t = P[x], END
            # running segments (speed > 3.2 m/s for >= 0.3 s) = no stance while running (playkit._actions rule)
            mv.moves = []
            s, i = None, 0
            for i, v in enumerate(runs[x]):
                if v > 3.2 and s is None:
                    s = i
                elif v <= 3.2 and s is not None:
                    if (i - s) * dt >= 0.3:
                        mv.moves.append({'kind': 'run', 't0': r3(s * dt), 't1': r3(i * dt), 'L': 0, 'peak': 0, 'tag': 'mp'})
                    s = None
            if s is not None and (len(runs[x]) - s) * dt >= 0.3:
                mv.moves.append({'kind': 'run', 't0': r3(s * dt), 't1': r3(END), 'L': 0, 'peak': 0, 'tag': 'mp'})
        self.defended = True

    def write(self, *a, **kw):
        if not getattr(self, 'defended', False):
            if not hasattr(self, 'END'):
                self.finish()
            self.defend()
        return super().write(*a, **kw)

    def to_dict(self):
        d = super().to_dict()
        d.pop('zone', None)
        d['press'] = {'type': 'man-to-man full court', 'side': 'defence'}
        d['source'] = 'E2A Learn original teaching play (learn/lib/manpress.py on fullcourt.py); man-to-man full-court pressure, FIBA.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = 'D%s guards %s' % (p['id'][1], 'O' + p['id'][1])
                p['guards'] = 'O' + p['id'][1]
        d['learnMeta']['manpress'] = {'plan': {x: [[r3(t), s] for t, s in v] for x, v in self.plan.items()},
                                      'lags': self.lags, 'events': self.mp_events}
        d['learnMeta']['labels'] = LABEL
        adv = [c for c in d.get('claims', []) if c.get('type') == 'advantage']
        d['claims'] = [c for c in d.get('claims', []) if c.get('type') != 'advantage']
        if adv:
            self.pb['advantages'] = adv
        d['pbMeta'] = self.pb
        d['learnMeta']['screens'] = self.screens
        return d


def setup_mp(pid, title, align='deny', off=None, deff=None, ball='O4'):
    """man press start: attackers from ALIGN_MP[align] (+ overrides); defenders start on their computed spots (deny or
    on-ball at t = 0), so the play opens settled."""
    p = MPPlay(pid, title)
    o = dict(ALIGN_MP[align])
    o.update({k: S(v) if isinstance(v, str) else v for k, v in (off or {}).items()})
    dd = {}
    for i, x in enumerate(DEF):
        oo = o[OFF[i]]
        if OFF[i] == ball and oo[1] > L_COURT:
            dd[x] = (oo[0] - (0.35 if oo[0] > 0 else -0.35), L_COURT - 0.95)
        elif x == 'X5':
            dd[x] = (oo[0] * 0.6, min(oo[1] - 1.2, min(v[1] for v in o.values()) - 1.0))
        else:
            b = o[ball]
            ux, uy = _u(b[0] - oo[0], b[1] - oo[1])
            vx, vy = _u(ux + 0.35 * (RIM[0] - oo[0]) / max(1.0, _d(oo, RIM)), uy - 0.45)
            dd[x] = (oo[0] + vx * 0.95, oo[1] + vy * 0.95)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
