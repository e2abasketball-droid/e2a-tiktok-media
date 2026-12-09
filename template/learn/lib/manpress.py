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
    'rj':   {'O4': (1.35, 28.75), 'O1': (4.0, 24.5), 'O2': (5.6, 16.5), 'O3': (-3.6, 20.0), 'O5': (-1.5, 10.0)},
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

    def trap2(self, x, ball, t, side=1.0, until=None):
        """second trapper: x closes the middle / back side of `ball` at ~1 m (no contact)"""
        self.mode(x, 'trapper', t, man=ball, side=side)
        self.mp_events.append({'type': 'trap', 't': r3(t), 'by': x, 'on': ball})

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
        for a, b, v in self.lags[x]:
            if a <= t <= b:
                lg = max(lg, v)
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
        if mode == 'trapper':
            # behind / middle side of the ball handler at 1.0 m
            sgn = 1.0 if po[0] >= 0 else -1.0
            ux, uy = _u(-sgn * 0.8, 0.6)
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
            mid = -0.45 if po[0] > 0.6 else (0.45 if po[0] < -0.6 else 0.0)
            return _cl((po[0] + ux * front + mid, po[1] + uy * front)), st
        if bxy is None:
            bxy = (0.0, 20.0)
        if mode == 'deny':
            dd = st.get('deny', 0.95)
            # on the passing line man -> ball, a step up-court (towards the basket he defends), always dd m from his man
            ux, uy = _u(bxy[0] - po[0], bxy[1] - po[1])
            vx, vy = _u(ux + 0.35 * (RIM[0] - po[0]) / max(1.0, _d(po, RIM)), uy - 0.45)
            return _cl((po[0] + vx * dd, po[1] + vy * dd)), st
        if mode == 'safety':
            k = min(3.2, 0.35 * _d(po, bxy))
            ux, uy = _u(bxy[0] - po[0], bxy[1] - po[1])
            p = (po[0] + ux * k, po[1] + uy * k - 0.6)
            p = (p[0] * 0.6 + bxy[0] * 0.15, min(p[1], deepest - 1.0))
            return _cl(p), st
        # help
        k = min(st.get('helpmax', 3.2), 0.35 * _d(po, bxy))
        ux, uy = _u(bxy[0] - po[0], bxy[1] - po[1])
        return _cl((po[0] + ux * k, po[1] + uy * k - 0.6)), st

    # ---------------------------------------------------------------- the defence
    def defend(self, dt=0.02, amax=7.5):
        """compute every defender track from the rules (call after finish(): offence and ball are final)"""
        END = self.END
        n = int(round(END / dt))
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
            for x in DEF:
                tgt, st = self._target(x, t, deepest)
                if tgt is None:
                    tgt = P[x]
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
                ax, ay = (dv[0] - V[x][0]) / dt, (dv[1] - V[x][1]) / dt
                a = math.hypot(ax, ay)
                if a > amax:
                    ax, ay = ax * amax / a, ay * amax / a
                V[x] = (V[x][0] + ax * dt, V[x][1] + ay * dt)
                P[x] = _cl((P[x][0] + V[x][0] * dt, P[x][1] + V[x][1] * dt))
                if i % 2 == 0 or i == n:
                    out[x].append([R4(t), R4(P[x][0]), R4(P[x][1])])
                runs[x].append(math.hypot(*V[x]))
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
        d['pbMeta'] = self.pb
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
