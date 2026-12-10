#!/usr/bin/env python3
"""E2A LEARN - RUN AND JUMP (man-to-man full-court pressure) kit. Reusable, 2026-12-09, pilot E2AL-018 "The Run and Jump
Press"; E2AL-019 (Breaking man-to-man full-court pressure, learn/lib/manpress.py) uses the same defensive rules.
Additive: fullcourt.py / press.py / press221.py are unchanged.

Frame = fullcourt.py coach frame: the offence inbounds from behind y = 28 and attacks the basket at y = 0 (rim y = 1.575),
centre line y = 14, sx > 0 = the viewer's right looking down the court the way the offence attacks.

ONE rule set for every play:
  roles   man-to-man: Xn guards On at the start (D1-D5 labels). Default alignment after a made basket: O4 inbounds right of
          the basket, O1 first receiver (right backcourt), O2 ahead up the right sideline near half court, O3 weak side,
          O5 deep middle.
  SET     all five pick up full court. NOT a total denial: the inbound to O1 is allowed, only WIDE (D1 at an arm's length,
          shaded to the middle). D4 faces the inbounder, then drops into the middle lane (the pass back is conceded).
          D2 = the JUMPER: 2.4 m off O2 towards the ball, in the dribbler's path. D3 helps in the middle lane.
          D5 = safety: deeper than the deepest attacker, between his man and the basket, shaded to the ball side.
  PUSH    D1 on the dribbler's middle-side hip (~1.0 m): turns him and pushes him up the sideline, no reaching.
  SIGNALS uncontrolled (fast) dribble, change of direction (back to the jumper), head down / no vision, the sideline,
          a teammate in position (ahead of the ball, blind side, 2-5 m).
  JUMP    D2 leaves when the dribbler is ~4-4.5 m away and moving fast; travels ~0.7-1.0 s; arrives SET (feet planted, square)
          0.9-1.3 m in front of the dribbler's path (legal guarding position, never from behind, no contact).
  SWITCH  (jump switch) D1 runs to D2's man (around the inside of the jumper), D2 keeps the ball.
  TRAP    (double-team) D1 stays: closes from behind / the middle side, ~1 m, no contact; the trappers <= 1.7 m apart.
          Behind it: D5 shades to the pass up the line (still the deepest), D3 takes the middle lane, D4 sinks to the weak
          side between the ball and the basket. Open man = behind the ball, far from the basket (the pass back): conceded.
  ROTATE  the chain without a trap: when D1 cannot reach D2's man, the nearest defender (D3) picks him up and D1 runs to
          D3's man; every defender moves up one man.
  RECOVER the action fails (quick pass out of the jump): sprint back below the ball, basket first, stop the ball, the
          nearest defender takes the most dangerous player, talk, switch back to your own only when the ball is stopped,
          then half-court man-to-man.

Motion: defenders are SIMULATED (not keyframed): each defender pursues a goal (a fixed spot, or a rule that follows an
attacker and the ball) with a speed / acceleration-limited arrive controller (no teleports, no instant direction changes,
reaction delays), and keeps a minimum distance from every other body. Attackers move with the usual playkit moves.
"""
import math
from playkit import r3, R4, OFF, DEF
from fullcourt import FCPlay, RIM_ATT, LABEL  # noqa: F401

# ------------------------------------------------------------------------------------------------ default alignment
OFF_RJ = {'O4': (1.35, 28.75), 'O1': (2.7, 25.9), 'O2': (5.6, 14.8), 'O3': (-3.4, 21.6), 'O5': (-1.6, 12.8)}
CATCH_RJ = (4.0, 24.5)
DEF_RJ = {'X1': (2.0, 25.1), 'X4': (1.2, 27.35), 'X2': (4.0, 17.2), 'X3': (-1.6, 20.4), 'X5': (0.2, 10.9)}

# ------------------------------------------------------------------------------------------------ controller constants
DT = 0.02
LAG = 0.15                 # reaction lag of a defender following a rule (s)
KIND = {                   # vmax m/s, amax m/s^2, brake m/s^2
    'stance': (3.2, 6.0, 4.0), 'run': (5.6, 7.0, 4.6), 'sprint': (6.2, 7.4, 4.8), 'set': (5.2, 7.2, 5.4)}
MIN_D = {'O': 0.8, 'X': 0.95}     # keep-away from attackers / teammates (centre to centre)


def _u(dx, dy):
    n = math.hypot(dx, dy)
    return (0.0, 0.0) if n < 1e-9 else (dx / n, dy / n)


class RJPlay(FCPlay):
    """FCPlay + simulated man-to-man defenders (run and jump rules)."""

    def __init__(self, pid, title, concept='e2a-learn-runjump'):
        super().__init__(pid, title, concept=concept)
        self.man = {f'X{i}': f'O{i}' for i in range(1, 6)}
        self.guard_log = []
        self.tasks = {x: [] for x in DEF}
        self.rj = []                     # run-and-jump events: jump / switch / trap / rotate / recover / steal / beat
        self._simmed = -1.0

    # ------------------------------------------------------------------------------------------- setup
    def start(self, off=None, deff=None, ball='O4'):
        o = dict(OFF_RJ)
        o.update(off or {})
        d = dict(DEF_RJ)
        d.update(deff or {})
        super().start(o, d, ball)
        for x in DEF:
            self.tasks[x].append((0.0, ('pt', d[x]), 'stance'))
        return self

    # ------------------------------------------------------------------------------------------- ball / geometry
    def ball_at(self, t):
        for e in self.ball:
            if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
                a, b = self.pos(e['from'], e['t0']), self.pos(e['to'], e['t1'])
                f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
            if e['type'] == 'hold' and e['from'] <= t <= e['to']:
                return self.pos(e['player'], t)
        last = [e for e in self.ball if (e.get('to', e.get('t1', 0)) if e['type'] == 'hold' else e.get('t1', 0)) <= t]
        if self.holder and (not self.ball or t >= self.tb):
            return self.pos(self.holder, t)
        if last and last[-1]['type'] == 'pass':
            return self.pos(last[-1]['to'], t)
        if last and last[-1]['type'] == 'hold':
            return self.pos(last[-1]['player'], t)
        return self.pos(self.holder or 'O4', t)

    def rule(self, mode, o, **k):
        """goal function t -> spot for a defender guarding attacker `o` with a man-to-man rule:
        ball (on-ball, middle-side hip: pushes to the sideline), deny (one pass away, in the lane), loose (the jumper:
        `off` m off towards the ball), help (`f` of the way to the ball + towards the basket), safety (between the man
        and the basket, deeper than the deepest attacker), front (faces the inbounder from the court side)"""
        lag = k.get('lag', LAG)

        def g(t):
            ta = max(0.0, t - lag)
            A, B = self.pos(o, ta), self.ball_at(ta)
            ur = _u(RIM_ATT[0] - A[0], RIM_ATT[1] - A[1])
            ub = _u(B[0] - A[0], B[1] - A[1])
            if mode == 'ball':
                mid = -1.0 if A[0] > 0 else 1.0
                side, front = k.get('side', 0.85), k.get('front', 0.5)
                return (A[0] + mid * side + ur[0] * front, A[1] + ur[1] * front)
            if mode == 'deny':
                d = k.get('off', 1.15)
                return (A[0] + ub[0] * d + ur[0] * 0.4, A[1] + ub[1] * d + ur[1] * 0.4)
            if mode == 'loose':
                d, ins = k.get('off', 2.4), k.get('inside', 1.0)
                mid = -1.0 if A[0] > 0 else 1.0
                return (A[0] + ub[0] * d + ur[0] * 0.5 + mid * ins, A[1] + ub[1] * d + ur[1] * 0.5)
            if mode == 'help':
                f = k.get('f', 0.38)
                return (A[0] + f * (B[0] - A[0]) + ur[0] * 0.9, A[1] + f * (B[1] - A[1]) + ur[1] * 0.9)
            if mode == 'safety':
                d = k.get('off', 1.9)
                deep = min(self.pos(q, ta)[1] for q in OFF) - k.get('margin', 1.0)
                x = A[0] + ur[0] * d + k.get('shade', 0.22) * (B[0] - A[0])
                return (x, min(A[1] + ur[1] * d, deep))
            if mode == 'front':
                return (A[0] - k.get('shade', 0.45), min(A[1] - 1.25, 27.5))   # shaded to the middle: off the inbound lane
            raise ValueError(mode)
        return g

    # ------------------------------------------------------------------------------------------- defender tasks
    def task(self, x, t, goal, kind='stance', tag=None):
        """from time t defender x pursues `goal`: a coach-frame spot (tuple) or a goal function g(t) (see rule())"""
        self.tasks[x].append((r3(t), ('pt', tuple(goal)) if isinstance(goal, tuple) else ('fn', goal), kind))
        self._simmed = -1.0
        if tag:
            self.notes.append(f'{x} @ {r3(t)}: {tag}')

    def guard(self, x, o, t, mode='ball', kind='stance', **k):
        """x now guards attacker o (switch / rotation) with rule `mode` from t"""
        self.man[x] = o
        self.guard_log.append({'t': r3(t), 'x': x, 'o': o, 'mode': mode})
        self.task(x, t, self.rule(mode, o, **k), kind)

    def event(self, type_, t, **kw):
        super().event(type_, t, **kw)
        if type_ in ('jump', 'switch', 'rotate', 'recover', 'beat', 'settle', 'trapset'):
            self.rj.append({'type': type_, 't': r3(t), **kw})

    def jump(self, x, t, spot, on='O1', kind='set'):
        """the jumper leaves his man at t and arrives SET on `spot` (in front of the dribbler's path)"""
        self.task(x, t, tuple(spot), kind, tag='jump')
        self.event('jump', t, by=x, on=on, spot=[r3(spot[0]), r3(spot[1])])
        self.mark('jump', t)
        self.man[x] = on

    # ------------------------------------------------------------------------------------------- simulation
    def sim(self, upto=None):
        """simulate the five defenders together from 0 to `upto` (default: the end of every attacker / ball event + 3 s)"""
        end = upto or max([self.tb + 1.0] + [self.m[o].t + 1.0 for o in OFF] + [ts[-1][0] + 3.0 for ts in self.tasks.values()])
        n = int(math.ceil(end / DT))
        P = {x: [self.m[x].wp[0][1], self.m[x].wp[0][2]] for x in DEF}
        V = {x: [0.0, 0.0] for x in DEF}
        out = {x: [[0.0, R4(P[x][0]), R4(P[x][1])]] for x in DEF}
        segs = {x: [] for x in DEF}
        cur = {x: None for x in DEF}
        ix = {x: 0 for x in DEF}
        for i in range(1, n + 1):
            t = i * DT
            for x in DEF:
                tk = self.tasks[x]
                while ix[x] + 1 < len(tk) and tk[ix[x] + 1][0] <= t:
                    ix[x] += 1
                (_, goal, kind) = tk[ix[x]]
                vmax, amax, brake = KIND[kind]
                if goal[0] == 'pt':
                    g, gn = goal[1], goal[1]
                else:
                    g, gn = goal[1](t), goal[1](t + DT)
                vg = ((gn[0] - g[0]) / DT, (gn[1] - g[1]) / DT)
                vg = vg if math.hypot(*vg) < 7.0 else (0.0, 0.0)
                ex, ey = g[0] - P[x][0], g[1] - P[x][1]
                d = math.hypot(ex, ey)
                sp = min(vmax, math.sqrt(2 * brake * max(0.0, d - 0.01)), d / 0.22)
                ue = _u(ex, ey)
                vd = [vg[0] + ue[0] * sp, vg[1] + ue[1] * sp]
                # keep-away from other bodies (no contact, no overlap)
                for q in OFF + DEF:
                    if q == x:
                        continue
                    Q = P[q] if q in DEF else self.pos(q, t)
                    rx, ry = P[x][0] - Q[0], P[x][1] - Q[1]
                    rd = math.hypot(rx, ry)
                    lim = MIN_D['X' if q in DEF else 'O']
                    if rd < lim + 0.45 and rd > 1e-6:
                        push = (lim + 0.45 - rd) * 9.0
                        vd[0] += rx / rd * push
                        vd[1] += ry / rd * push
                vn = math.hypot(*vd)
                if vn > vmax:
                    vd = [vd[0] * vmax / vn, vd[1] * vmax / vn]
                ax, ay = (vd[0] - V[x][0]) / 0.16, (vd[1] - V[x][1]) / 0.16
                an = math.hypot(ax, ay)
                if an > amax:
                    ax, ay = ax * amax / an, ay * amax / an
                V[x][0] += ax * DT
                V[x][1] += ay * DT
                P[x][0] += V[x][0] * DT
                P[x][1] += V[x][1] * DT
                if i % 2 == 0:
                    out[x].append([R4(t), R4(P[x][0]), R4(P[x][1])])
                s = math.hypot(*V[x])
                k = 'run' if s > 3.4 else 'shuffle' if s > 0.25 else None
                if k != cur[x]:
                    if cur[x]:
                        segs[x][-1]['t1'] = r3(t)
                    if k:
                        segs[x].append({'kind': k, 't0': r3(t), 't1': r3(t), 'L': 0, 'peak': 0, 'tag': 'rj'})
                    cur[x] = k
                if k:
                    segs[x][-1]['peak'] = round(max(segs[x][-1]['peak'], s), 2)
        for x in DEF:
            if cur[x]:
                segs[x][-1]['t1'] = r3(end)
            mv = self.m[x]
            mv.wp, mv.pos, mv.t = out[x], (out[x][-1][1], out[x][-1][2]), out[x][-1][0]
            mv.moves = [s for s in segs[x] if s['t1'] - s['t0'] >= 0.1]
        self._simmed = end
        return end

    def pos(self, pid, t=None):
        if pid in DEF and self._simmed < 0 and pid in self.tasks and len(self.tasks[pid]) > 1:
            self.sim()
        return super().pos(pid, t)

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        assert pid in OFF, 'defenders are simulated: use task() / guard() / jump()'
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def finish(self, end=None, tail=1.2):
        settle = max([self.tb + tail] + [self.m[o].t + 0.4 for o in OFF] + [ts[-1][0] + 2.0 for ts in self.tasks.values()])
        self.sim(max(end or 0, settle))      # simulate until every defender has settled (no frozen mid-stride stop)
        return super().finish(end=max(end or 0, settle) if end else settle, tail=tail)

    # ------------------------------------------------------------------------------------------- output
    def arrival(self, x, t0, spot, tol=0.2):
        """first time after t0 that x is within tol of spot and nearly still (for the 'set' checks)"""
        w = self.m[x].wp
        for a, b in zip(w, w[1:]):
            if a[0] < t0:
                continue
            v = math.hypot(b[1] - a[1], b[2] - a[2]) / max(1e-6, b[0] - a[0])
            if math.hypot(b[1] - spot[0], b[2] - spot[1]) <= tol and v < 0.6:
                return r3(b[0])
        return None

    def to_dict(self):
        d = super().to_dict()
        for e in self.rj:
            if e['type'] == 'jump':
                e['set'] = self.arrival(e['by'], e['t'], e['spot'])
        d['press'] = {'type': 'run and jump (man-to-man full court)', 'side': 'defence'}
        for p in d['players']:
            if p['team'] == 'X':
                p['guards'] = p['id'].replace('X', 'O')
                p['role'] = {'X1': 'D1 on the ball', 'X2': 'D2 the jumper', 'X3': 'D3 help, middle', 'X4': 'D4 inbounder, then middle',
                             'X5': 'D5 safety'}[p['id']]
        d['learnMeta'].update({'runjump': self.rj, 'guardLog': self.guard_log, 'man': {f'X{i}': f'O{i}' for i in range(1, 6)}})
        d['source'] = 'E2A Learn original teaching play (learn/lib/runjump.py on fullcourt.py); man-to-man full court, FIBA.'
        return d


# ------------------------------------------------------------------------------------------------ standard possession
def setup_rj(pid, title, off=None, deff=None):
    p = RJPlay(pid, title)
    p.start(off, deff)
    return p


def pickup(p, t_in=1.0, catch=CATCH_RJ, step_in=(2.1, 25.7)):
    """made basket -> O1 releases wide, the allowed inbound (D1 an arm's length, shaded to the middle), D4 faces the
    inbounder then drops to the middle lane, D2 loose (the jumper), D3 help, D5 safety. Returns the catch time."""
    p.move('O1', t_in - 0.55, [catch], 'cut', tag='release wide')
    p.task('X1', 0.15, p.rule('ball', 'O1', side=0.95, front=0.35), 'stance')
    p.task('X4', 0.0, p.rule('front', 'O4'), 'stance')
    c = p.inbound('O4', 'O1', t_in, style='chest', step_in=step_in)
    p.task('X4', t_in + 0.3, (0.7, 22.6), 'run', tag='drops to the middle lane')
    p.task('X2', 0.2, p.rule('loose', 'O2', off=2.4), 'stance')
    p.task('X3', 0.2, p.rule('help', 'O3', f=0.36), 'stance')
    p.task('X5', 0.2, p.rule('safety', 'O5', off=1.9, shade=0.25), 'stance')
    p.mark('catch', c)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c), 'to': r3(c + 0.5)})
    return c
