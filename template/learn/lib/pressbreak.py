#!/usr/bin/env python3
"""E2A LEARN - FULL-COURT OFFENCE KIT: breaking pressure (reusable, 2026-12-08, pilot E2AL-006).

Offensive counterpart of the E2AL-005 press system. It uses the SAME full-court frame, play class and defensive rules:
learn/lib/fullcourt.py (FIBA full court, FCPlay, throw-in from out of bounds, cameras) and learn/lib/press.py (1-2-1-1
diamond alignment + reaction rules). Nothing here moves a defender by hand except where a lesson needs a deliberate
defensive choice (e.g. "the middle defender jumps the flash"): those choices are still made with the press.py rule
helpers, so the press behaves the same way in 005 and 006.

Frame (fullcourt.py coach frame): sx = metres to the RIGHT seen from behind the endline the offence inbounds from,
looking at the basket it attacks; the offence attacks the basket at y = 0 (rim y = 1.575), the centre line is y = 14,
the throw-in comes from behind the far endline (y = 28). Engine x = -sx.

Offensive roles (numbering kept in every alignment of every lesson):
    O4  inbounder (passer; after the throw-in he steps in as the safety / reversal outlet)
    O1  right receiver (point guard)          O2  left receiver (second guard)
    O3  middle (flash man, near half court)   O5  deep (stretches the safety; long-pass target)

Reusable pieces for future lessons (2-2-1 press, man-to-man full-court pressure, 1-3-1 press, inbounds against pressure,
numerical advantages, transition offence, decision-making under pressure):
    ALIGN['balanced'] / ALIGN['bunched'] / ALIGN['stack']   start spots (bunched = teaching mistake)
    vcut(P, pid, t, catch)        sell + change of direction and speed, returns arrival time
    backdoor(P, pid, t, to)       backdoor cut against an overplay
    flash(P, pid, t, spot)        flash to the middle / a gap
    step_in(P, t, spot)           the thrower-in enters the court as the safety outlet
    fill_lane(P, pid, t, sx)      sprint a wide transition lane (keeps attacking width)
    triangle(play_dict, t)        forward / middle / back options of the ball handler at t (for overlays and checks)
    advantage(play_dict, t)       attackers vs defenders between the ball and the basket at t
"""
import math

from playkit import r3, R4
from press import PressPlay, press_spots, OFF_SET

# ------------------------------------------------------------------------------------------------ offensive spots
HALF, ENDLINE = 14.0, 28.0
FT_EXT = ENDLINE - 5.8          # backcourt free-throw line extended (y = 22.2)
SPOTS_PB = {
    'INB': OFF_SET['O4'], 'INB_L': (-OFF_SET['O4'][0], OFF_SET['O4'][1]),          # thrower-in: behind the endline, beside the backboard (never behind it)
    'REC_R': (3.6, 22.6), 'REC_L': (-3.6, 22.6),          # first receivers, free-throw line extended (E2AL-005 OFF_SET x)
    'MID': OFF_SET['O3'],                                 # middle man
    'DEEP': OFF_SET['O5'],                                # deep man in the frontcourt
    'SAFE_R': (2.2, 25.4), 'SAFE_L': (-2.2, 25.4),        # thrower-in after stepping in (behind the ball)
    'CATCH_R': (4.8, 21.0), 'CATCH_L': (-4.8, 21.0),      # good first catch: high, off the sideline
    'CORNER_R': (6.3, 26.6), 'CORNER_L': (-6.3, 26.6),    # bad first catch: backcourt corner (trap)
    'UPLINE_R': (6.4, 15.2), 'UPLINE_L': (-6.4, 15.2),    # up the sideline near half court
    'GAP_R': (1.9, 19.3), 'GAP_L': (-1.9, 19.3),          # middle gap behind the first line
    'LANE_R': (5.6, 6.5), 'LANE_L': (-5.6, 6.5),          # wide transition lanes (frontcourt)
}
ALIGN = {
    'balanced': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': 'MID', 'O5': 'DEEP'},
    # teaching mistake: everybody near the ball, empty middle, nobody deep
    'bunched': {'O4': 'INB', 'O1': (3.4, 24.6), 'O2': (1.0, 23.4), 'O3': (4.9, 22.6), 'O5': (-0.6, 21.6)},
}


def S(p):
    return SPOTS_PB[p] if isinstance(p, str) else p


def start_spots(name):
    return {k: S(v) for k, v in ALIGN[name].items()}


# ------------------------------------------------------------------------------------------------ movement helpers
def vcut(P, pid, t, catch, sell=1.6, kind='cut'):
    """V-cut: walk the defender 1.6 m towards the endline / away from the ball, plant, explode to the catch spot."""
    c = S(catch)
    p = P.pos(pid)
    vx, vy = c[0] - p[0], c[1] - p[1]
    L = math.hypot(vx, vy) or 1.0
    sell_pt = (r3(p[0] - vx / L * 0.4 + (0.6 if c[0] > 0 else -0.6) * 0.3), r3(p[1] + sell))
    t1 = P.move(pid, t, [sell_pt], 'jog', tag='vcut-sell')
    return P.move(pid, t1 + 0.08, [c], kind, tag='vcut')


def backdoor(P, pid, t, to, kind='cut'):
    return P.move(pid, t, [S(to)], kind, tag='backdoor')


def flash(P, pid, t, spot, kind='cut'):
    return P.move(pid, t, [S(spot)], kind, tag='flash')


def step_in(P, t, spot='SAFE_R', pid='O4'):
    """the thrower-in enters the court after the throw-in and becomes the safety / reversal outlet"""
    p = P.pos(pid)
    s = S(spot)
    mid = (r3((p[0] + s[0]) / 2), r3(min(ENDLINE - 0.6, (p[1] + s[1]) / 2 + 0.4)))
    return P.move(pid, t, [mid, s], 'run', tag='step-in')


def fill_lane(P, pid, t, sx, y, kind='sprint'):
    return P.move(pid, t, [(sx, y)], kind, tag='lane')


# ------------------------------------------------------------------------------------------------ analysis (engine JSON)
def _pos(pl, pid, t):
    w = pl['tracks'][pid]
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + f * (b[1] - a[1])), a[2] + f * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


def holder(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return e['player']
    return None


def triangle(pl, t, who=None):
    """forward / middle / back options of the ball handler at t (coach frame, attack towards y = 0).
    forward = the nearest teammate >= 2.5 m closer to the basket on the ball side half of the court,
    middle  = the nearest teammate with |sx| <= 2.6 that is not behind the ball,
    back    = the nearest teammate >= 1.5 m behind the ball (further from the basket)."""
    h = who or holder(pl, t)
    if h is None:
        return None
    b = _pos(pl, h, t)
    mates = [(k, _pos(pl, k, t)) for k in ['O1', 'O2', 'O3', 'O4', 'O5'] if k != h]
    d = lambda p: math.hypot(p[0] - b[0], p[1] - b[1])
    side = 1 if b[0] >= 0 else -1
    fwd = [m for m in mates if m[1][1] <= b[1] - 2.5 and m[1][0] * side >= -1.0]
    mid = [m for m in mates if abs(m[1][0]) <= 2.6 and m[1][1] <= b[1] + 0.5]
    back = [m for m in mates if m[1][1] >= b[1] + 1.5]
    pick = lambda L, ex=(): min([m for m in L if m[0] not in ex], key=lambda m: d(m[1]), default=None)
    f = pick(fwd)
    mm = pick(mid, (f[0],) if f else ())
    bk = pick(back, tuple(x[0] for x in (f, mm) if x))
    return {'ball': h, 'forward': f and f[0], 'middle': mm and mm[0], 'back': bk and bk[0]}


def advantage(pl, t, margin=0.5):
    """(attackers, defenders) between the ball and the attacked basket at t"""
    h = holder(pl, t)
    if h is None:
        return None
    by = _pos(pl, h, t)[1]
    o = sum(1 for k in ['O1', 'O2', 'O3', 'O4', 'O5'] if _pos(pl, k, t)[1] < by + margin)
    x = sum(1 for k in ['X1', 'X2', 'X3', 'X4', 'X5'] if _pos(pl, k, t)[1] < by + margin)
    return o, x


# ------------------------------------------------------------------------------------------------ play class
class PBPlay(PressPlay):
    """PressPlay (E2AL-005 rules) seen from the offence: press-break metadata for validate_pb.py + 'alive' defenders
    (a settled defender keeps a small stance shuffle towards the ball instead of standing still)."""

    def __init__(self, pid, title, concept='e2a-learn-pressbreak'):
        super().__init__(pid, title, concept=concept)
        self.pb = {'inbound': True, 'ballReady': 0.0}

    def trap_at(self, t, ball_pt, side=1, state='CORNER', react=None, kinds=None, extra=None, only=None, tight=False):
        """first trap on a sideline catch at ball_pt, built from the E2AL-005 CORNER rule (ball-side wing cuts off the
        sideline / up-court side, D1 closes the middle side ~1 m from the ball, weak wing rotates into the middle lane,
        D4 slides into the up-the-line lane, D5 deep ball side). Spots follow the real catch point."""
        bx, by = ball_pt
        s = side
        wing, weak = ('X2', 'X3') if s > 0 else ('X3', 'X2')
        cl = lambda x: max(-7.05, min(7.05, x))
        over = {
            wing: (r3(cl(bx - (0.4 if tight else 0.1) * s)), r3(by - (0.95 if tight else 1.05))),
            # D1 on the middle / back side: tight = trap set (trappers <= 1.7 m apart, E2AL-005 rule); loose = still arriving
            'X1': (r3(cl(bx - 0.8 * s)), r3(by + 0.35)) if tight else (r3(cl(bx - 0.95 * s)), r3(by + 0.75)),
            weak: (r3(bx * 0.28), r3(by - 2.6)),
            'X4': (r3(cl(bx - 1.25 * s)), r3(by - 4.6)),
            'X5': (r3(bx * 0.35), r3(min(10.5, by - 12.5))),
        }
        over.update(extra or {})
        return self.press(t, state, side, over=over, react=react, kinds=kinds, only=only)

    def alive(self, amp=0.4, gap=0.8):
        """stance shuffle: every defender pause longer than `gap` s gets small shuffles (amp m) towards / away from the
        ball, so no defender stands still while the ball is live (validator 'defence active')
        Opt-in (E2AL-055 V3, owner 20 Dec "a defender who has arrived keeps a STABLE defensive position"):
        self.alive_amp / self.alive_period override amp and the 0.5 s shuffle period (a small slow weight shift instead
        of a 0.4 m step every 0.5 s). Unset = unchanged (other episodes regenerate byte-identical)."""
        amp = getattr(self, 'alive_amp', amp)
        per = getattr(self, 'alive_period', 0.5)
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            mv = self.m[x]
            # opt-in (self.alive_merge, E2AL-026 pb122): a run of standing keys (e.g. the dense keys keep_safety adds) is ONE
            # pause: collapse it first, otherwise every 0.2 s segment is shorter than `gap` and the pause is never shuffled.
            # Off by default so E2AL-006 / 011 plays regenerate byte-identical.
            wp = [mv.wp[0]]
            for q, k_ in enumerate(mv.wp[1:], 1):
                nxt = mv.wp[q + 1] if q + 1 < len(mv.wp) else None
                same = lambda u, v: abs(u[1] - v[1]) < 0.005 and abs(u[2] - v[2]) < 0.005
                if getattr(self, 'alive_merge', False) and nxt is not None and same(wp[-1], k_) and same(k_, nxt):
                    continue
                wp.append(k_)
            out = [wp[0]]
            for a, b in zip(wp, wp[1:]):
                dt = b[0] - a[0]
                still = abs(a[1] - b[1]) < 0.03 and abs(a[2] - b[2]) < 0.03
                if dt > gap and still:
                    n = max(2, int(dt / per))
                    for i in range(1, n):
                        t = a[0] + dt * i / n
                        h = self.holder_at(t)
                        bp = self.pos(h, t) if h else (0.0, 20.0)
                        vx, vy = bp[0] - a[1], bp[1] - a[2]
                        L = math.hypot(vx, vy) or 1.0
                        if h and L < 1.5:          # on-ball / trapping defender: keeps the legal distance, no shuffle in
                            out.append([R4(t), a[1], a[2]])         # (an explicit hold key: no drift towards a later key)
                            continue
                        k = amp * (1 if i % 2 else -0.6)
                        ok = None
                        dirs = ((vx / L, vy / L), (-vy / L, vx / L), (vy / L, -vx / L))   # towards the ball, else sideways
                        if x == (getattr(self, 'safety', None) or 'X5'):  # the safety mirrors the ball sideways, stays deep
                            dirs = ((1.0 if vx >= 0 else -1.0, 0.0), (-1.0 if vx >= 0 else 1.0, 0.0))
                        for ux, uy in dirs:
                            nx = max(-7.1, min(7.1, a[1] + ux * k))
                            ny = max(0.4, min(27.5, a[2] + uy * k))
                            if all(math.hypot(nx - self.pos(o, t)[0], ny - self.pos(o, t)[1]) > 1.0 for o in ['O1', 'O2', 'O3', 'O4', 'O5']):
                                ok = (nx, ny)
                                break
                        if ok:
                            out.append([R4(t), R4(ok[0]), R4(ok[1])])
                out.append(b)
            mv.wp = out

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        # sprint top speed capped at 5.7 m/s so the braking phase stays under the validator's 12 m/s2
        if kind == 'sprint' and vmax is None:
            vmax = 5.7
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def press(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, onball=None, vmax=None):
        spots = press_spots(state, side)
        spots.update(over or {})
        vm = {}
        for x, tgt in spots.items():          # same kind decision as press.PressPlay.press: cap only the sprints
            cur = self.m[x].pos
            if (kinds or {}).get(x) == 'sprint' or (not (kinds or {}).get(x) and math.hypot(tgt[0] - cur[0], tgt[1] - cur[1]) > 6):
                vm[x] = 5.7
        vm.update(vmax or {})
        return super().press(t_rel, state, side, over=over, only=only, kinds=kinds, react=react, onball=onball, vmax=vm)

    def holder_at(self, t):
        for e in self.ball:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return e['player']
        return self.holder

    def finish(self, end=None, tail=1.2):
        E = super().finish(end, tail)
        self.alive()
        self.keep_safety()
        return E

    def keep_safety(self, margin=1.0, vmax=5.0, step=0.04, soft=0.5, pid='X5', t0=0.0):
        """E2AL-005 rule 'safety deep' seen from the offence: D5 keeps every attacker (and every other defender) in front of
        him, `margin` m deeper, until the press is beaten (marks 'long' / 'broken' / 'beat') or the ball reaches the
        frontcourt. A slope-limited, smoothed ceiling is built from that rule and D5's down-court coordinate becomes the
        soft minimum of his own track and the ceiling (no kinks); x is unchanged. Untouched when the rule already holds."""
        stop = min([self.marks[k] for k in ('long', 'broken', 'beat') if k in self.marks] + [self.END])
        mv = self.m[pid]
        ts = [i * step for i in range(int(self.END / step) + 1)]
        if ts[-1] < self.END - 1e-6:
            ts.append(self.END)
        n = len(ts)
        orig = [mv.at(t) for t in ts]
        req, live = [], True
        for t in ts:
            h = self.holder_at(t)
            if h and h.startswith('O') and self.pos(h, t)[1] < 14.0:
                live = False
            if t > stop or not live or t < t0:      # t0: the rule applies from t0 (a safety that takes over later)
                req.append(60.0)
                continue
            ys = [self.pos(o, t)[1] for o in ['O1', 'O2', 'O3', 'O4', 'O5']] + [self.pos(x, t)[1] for x in ['X1', 'X2', 'X3', 'X4', 'X5'] if x != pid]
            req.append(min(ys) - margin)
        if all(o[1] <= r - soft for o, r in zip(orig, req)):
            return
        env = req[:]
        for i in range(1, n):
            env[i] = min(env[i], env[i - 1] + vmax * step)
        for i in range(n - 2, -1, -1):
            env[i] = min(env[i], env[i + 1] + vmax * step)
        k = int(0.3 / step)
        for _ in range(2):
            env = [sum(env[max(0, i - k):i + k + 1]) / len(env[max(0, i - k):i + k + 1]) for i in range(n)]
        smin = lambda a, b: min(a, b) - soft * math.log1p(math.exp(-abs(a - b) / soft))
        def env_at(t):
            q = min(n - 2, int(t / step))
            f = (t - ts[q]) / max(1e-9, ts[q + 1] - ts[q])
            return env[q] + (env[q + 1] - env[q]) * max(0.0, min(1.0, f))
        if all(o[1] <= env_at(t) - 6 * soft for t, o in zip(ts, orig)):
            return
        # D5's own keys keep their times and x (the engine splines them); only y is lowered. Sparse keys are added
        # (every 0.2 s) where the ceiling bends inside a long gap, so the spline follows it.
        keys = []
        for a, b in zip(mv.wp, mv.wp[1:] + [None]):
            keys.append([a[0], a[1], R4(smin(a[2], env_at(a[0])))])
            if b is None:
                continue
            m = int((b[0] - a[0]) / 0.2)
            for q in range(1, m):
                t = a[0] + (b[0] - a[0]) * q / m
                u = q / m
                oy = a[2] + (b[2] - a[2]) * u
                if env_at(t) - oy < 6 * soft:
                    keys.append([R4(t), R4(a[1] + (b[1] - a[1]) * u), R4(smin(oy, env_at(t)))])
        mv.wp = keys
        self.pb.setdefault('notes', []).append('keep_safety: %s kept %.1f m deeper than the deepest attacker until %.2f s' % (pid, margin, stop))

    def to_dict(self):
        d = super().to_dict()
        # numerical-advantage claims live in pbMeta (validate_pb.py recounts them); engine claims keep only its own types
        adv = [c for c in d.get('claims', []) if c.get('type') == 'advantage']
        d['claims'] = [c for c in d.get('claims', []) if c.get('type') != 'advantage']
        if adv:
            self.pb['advantages'] = adv
        d['pbMeta'] = self.pb
        return d


def setup_pb(pid, title, side=1, off=None, deff=None, ball='O4'):
    """balanced alignment vs the diamond SET (E2AL-005 OFF_SET, receivers on the free-throw line extended)"""
    p = PBPlay(pid, title)
    o = {k: S(v) for k, v in ALIGN['balanced'].items()}
    if side < 0:                       # numbering is kept (O1 right, O2 left); only the thrower-in changes side
        o['O4'] = S('INB_L')
    o.update(off or {})
    dd = press_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
