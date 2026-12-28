#!/usr/bin/env python3
"""E2A LEARN - 2-2-1 FULL-COURT ZONE PRESS SYSTEM (reusable, 2026-12-08, E2AL-010 "The 2-2-1 Full-Court Press";
E2AL-011 "Breaking a 2-2-1 Full-Court Press" reuses it from the offence side). Additive: press.py (1-2-1-1) is unchanged.

ONE rule set for every play of both lessons. Frame = fullcourt.py coach frame: the offence inbounds from behind y = 28
and attacks the basket at y = 0 (rim y = 1.575), centre line y = 14, sx > 0 = the viewer's right looking down the court
the way the offence attacks. side = +1 when the ball is on the right (sx > 0); side -1 mirrors and swaps X1<->X2, X3<->X4.

  roles   X1 (D1) front line right · X2 (D2) front line left · X3 (D3) second line right · X4 (D4) second line left ·
          X5 (D5) safety
  SET     after a made basket. Front line near the backcourt free-throw line, INSIDE the receivers (the catch is
          allowed, the middle is not), 5.2 m apart. Second line ~2 m into the backcourt, inside the lanes. Safety deep,
          deeper than the deepest attacker.
  CATCH   first catch on one side: the ball-side front-liner contains on the inside shoulder (arm's length, hips to the
          sideline), the weak front-liner drops into the middle lane, the ball-side second-liner steps up the line, the weak
          second-liner slides to the middle, the safety shades ball side.
  TRAP    sideline trap near half court: the ball-side second-liner steps up and cuts off the sideline IN FRONT, the
          ball-side front-liner closes from BEHIND / the middle side (knees close, ~1 m, no contact). Behind the trap: weak
          front-liner = middle lane, weak second-liner = frontcourt middle (diagonal pass + weak side), safety = ball side,
          still the deepest (pass up the line + the basket). The pass back is conceded.
  BACK    (V9, owner 2026-12-28, PHASE A) pass back to the inbounder: D1 (the ball-side front-liner) STAYS WITH THE PASSER
          (inside shoulder, he must not run at the new receiver), D2 (the other front-liner) comes out to CONTAIN THE
          INBOUNDER, basket side and shaded to his own side (hips open to react to the reversal), the weak-diagonal
          second-liner (D4 when the ball was right) STEPS UP TO PROTECT THE MIDDLE (3/4 in front of the middle attacker),
          D3 drops back to the up-the-line lane, D5 stays inside, close to the 5. back_spots() follows the real points.
  REVERSE (V9, PHASE B) ball reversed to the other sideline: D2 slides to CONTAIN THE NEW RECEIVER (inside shoulder), the
          ex-weak-diagonal defender (D4, in the middle) slides out IN FRONT, up the line, to FORM THE NEW TRAP WITH D2,
          D3 takes THE MIDDLE during the transition, D1 drops into the middle lane, D5 inside, close to the 5.
          PHASE C = the new sideline trap (trap_spots(ball, -side)): D2 + D4 trap, D1 = middle lane, D3 = WEAK DIAGONAL
          (frontcourt middle), D5 ball side and inside. Never both second-liners off the middle at the same time.
  MIDDLE  pass into the gap between the lines: the nearest second-liner stops the ball (in front, no lunge), the other
          drops middle-deep, the front line sprints back BELOW the ball, the safety holds the basket.
          Variants: MIDDLE_STAY (second line holds deep, front line pinches from behind), MIDDLE_COLLAPSE (stopper + weak
          second-liner + weak front-liner squeeze the middle).
  FORWARD pass up the sideline past the trap (frontcourt): the safety stops the ball in front, the trapper sprints back,
          the weak second-liner takes the basket, contain. FORWARD_TRAP = second trap (chasing second-liner from behind +
          safety in front) ONLY when the weak second-liner already has the basket.
  LONG    long pass over the press: the safety stays between ball and basket and delays (no fly-by), everybody sprints back.
  D5      (V9, owner 2026-12-28) the safety plays CLOSE to the 5 (d5_spot: ~1.45 m from him on the basket side, shaded to
          the ball, 3/4, not fronting): ready for the catch, positional contact, protects the rim. press221() places D5
          there automatically (from the 5's latest target) unless the play overrides X5; Press221Play.move() keeps D5 with
          the 5 when the 5 moves (auto_d5).
  MAN     (V9) after the press is beaten some possessions recover to MAN-TO-MAN (man_spots): the defender on the ball stays
          with him, D5 protects the rim first, the others recover to the open attackers and call the matchups.
  BROKEN  ball past the second line and moving forward: press over -> 2-3 zone (front line = the top two; X3, X4 and X5 =
          the back three), basket first, ball second, most dangerous player third. zone23(key) gives the settled spots.

Spots are SETTLED positions; plays may override any spot (overrides are logged in learnMeta.press).
"""
import math
from playkit import r3, REACT, zone_spots
from press import PressPlay
from fullcourt import hold_all  # noqa: F401  (re-exported for the episode scripts)

# offence alignment vs the 2-2-1 (shared with E2AL-011): O4 inbounds from the right of the basket, steps in to SAFE
OFF_SET221 = {'O4': (1.35, 28.75), 'O1': (3.6, 22.6), 'O2': (-3.6, 22.6), 'O3': (0.3, 17.8), 'O5': (-1.6, 9.5)}
SAFE = (2.2, 25.4)

PRESS221_R = {
    'SET':      {'X1': (2.6, 21.8), 'X2': (-2.6, 21.8), 'X3': (3.2, 16.5), 'X4': (-3.2, 16.5), 'X5': (-1.25, 8.4)},   # V9: X5 close to O5 (d5_spot)
    'CATCH':    {'X1': (2.85, 21.75), 'X2': (0.4, 21.0), 'X3': (4.6, 17.6), 'X4': (-1.2, 16.4), 'X5': (0.6, 8.0)},
    'TRAP':     {'X1': (5.1, 17.85), 'X2': (2.0, 17.5), 'X3': (5.6, 16.3), 'X4': (-0.6, 12.0), 'X5': (2.6, 9.0)},
    # V9 phase A, for the ball at E2AL-011's central catch (0.6, 24.6) and the passer near (4.6, 21.6): see back_spots()
    'BACK':     {'X1': (3.7, 20.9), 'X2': (0.05, 23.55), 'X3': (3.4, 15.6), 'X4': (0.5, 19.0), 'X5': (-1.0, 8.2)},
    # V9 phase B, receiver near (-4.3, 22.8): see reverse_spots()
    'REVERSE':  {'X1': (-0.4, 21.0), 'X2': (-3.45, 22.2), 'X3': (-0.9, 18.6), 'X4': (-4.7, 17.8), 'X5': (-3.0, 10.4)},
    'MIDDLE':   {'X1': (2.6, 15.4), 'X2': (-2.4, 15.8), 'X3': (0.9, 16.9), 'X4': (-1.0, 12.5), 'X5': (0.0, 7.0)},
    'MIDDLE_STAY':     {'X1': (1.6, 19.2), 'X2': (-1.2, 19.4), 'X3': (2.0, 15.2), 'X4': (-2.0, 15.2), 'X5': (0.0, 7.6)},
    'MIDDLE_COLLAPSE': {'X1': (2.4, 16.0), 'X2': (-0.6, 19.0), 'X3': (0.9, 16.9), 'X4': (-1.0, 17.3), 'X5': (0.0, 7.4)},
    'FORWARD':  {'X1': (1.6, 12.6), 'X2': (-3.0, 10.0), 'X3': (2.8, 7.4), 'X4': (-0.4, 4.6), 'X5': (5.0, 11.4)},
    'FORWARD_TRAP': {'X1': (2.0, 13.2), 'X2': (-2.6, 10.5), 'X3': (5.2, 13.25), 'X4': (-0.2, 4.5), 'X5': (5.1, 11.7)},
    'LONG':     {'X1': (1.0, 11.5), 'X2': (-2.0, 12.5), 'X3': (2.6, 8.5), 'X4': (-2.4, 7.5), 'X5': (-0.4, 4.4)},
}
SWAP221 = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}
# 2-2-1 role -> playkit 2-3 zone role (playkit: X1 top left, X2 top right, X3 low left, X4 low right, X5 middle)
TO_ZONE = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}

# the five questions per state (ball side +1; side -1 swaps): who has the ball, the middle, the next pass, the basket,
# who recovers. 'deep' = the long pass.
JOBS221 = {
    'SET':      {'ball': '-', 'middle': 'X1+X2', 'next': 'X3/X4', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'CATCH':    {'ball': 'X1', 'middle': 'X2', 'next': 'X3', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'TRAP':     {'ball': 'X1+X3 (trap)', 'middle': 'X2', 'next': 'X4 (diagonal) / X5 (up the line)', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'BACK':     {'ball': 'X2 (contain the inbounder)', 'passer': 'X1', 'middle': 'X4', 'next': 'X2 (reversal side) / X3 (up the line)', 'deep': 'X5', 'basket': 'X5', 'recover': ['X3']},
    'REVERSE':  {'ball': 'X2 (contain) + X4 (new trap)', 'middle': 'X3 (transition) -> X1 (middle lane)', 'weak_diagonal': 'X3 (once the trap is set)', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'MIDDLE':   {'ball': 'X3', 'middle': 'X3', 'next': 'X4', 'deep': 'X5', 'basket': 'X5', 'recover': ['X1', 'X2']},
    'FORWARD':  {'ball': 'X5 (contain)', 'middle': 'X1', 'next': 'X2', 'deep': 'X4', 'basket': 'X4', 'recover': ['X3']},
    'FORWARD_TRAP': {'ball': 'X5+X3 (trap)', 'middle': 'X1', 'next': 'X2', 'deep': 'X4', 'basket': 'X4', 'recover': []},
    'LONG':     {'ball': 'X5', 'middle': 'X1', 'next': 'X3', 'deep': 'X5', 'basket': 'X5', 'recover': ['X1', 'X2', 'X3', 'X4']},
}
JOBS221['MIDDLE_STAY'] = dict(JOBS221['MIDDLE'], ball='X1+X2 (from behind)', middle='X3+X4 (hold deep)')
JOBS221['MIDDLE_COLLAPSE'] = dict(JOBS221['MIDDLE'], ball='X3+X4+X2 (squeeze)', recover=['X1'])
LINES = {'front': ['X1', 'X2'], 'second': ['X3', 'X4'], 'safety': ['X5']}


def press221_spots(state, side=1):
    """settled spots of the five defenders (coach frame) for a 2-2-1 state; side -1 mirrors and swaps X1/X2, X3/X4"""
    src = PRESS221_R[state]
    if side > 0:
        return dict(src)
    return {SWAP221[x]: (-p[0], p[1]) for x, p in src.items()}


def jobs221(state, side=1):
    j = dict(JOBS221[state])
    if side < 0:
        def sw(s):
            if isinstance(s, list):
                return [sw(v) for v in s]
            for a, b in (('X1', '#1'), ('X2', 'X1'), ('#1', 'X2'), ('X3', '#3'), ('X4', 'X3'), ('#3', 'X4')):
                s = s.replace(a, b)
            return s
        j = {k: sw(v) for k, v in j.items()}
    return j


def zone23(key):
    """2-3 zone settled spots in 2-2-1 numbering (front line = top two, X3/X4 low, X5 middle); key = playkit zone key"""
    z = zone_spots(key)
    inv = {v: k for k, v in TO_ZONE.items()}
    return {inv[k]: p for k, p in z.items()}


def off_set221(side=1):
    return dict(OFF_SET221) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET221.items()}


def trap_spots(ball, side=1, extra=None):
    """TRAP spots that follow the real ball point (sideline trap): second-liner in front (towards y = 0, sideline side),
    front-liner behind / middle side, both ~1.15 m from the ball and <= 1.7 m apart; weak front = middle lane level with
    the ball, weak second = frontcourt middle, safety ball side and deepest."""
    bx, by = ball
    s = 1 if side > 0 else -1
    cl = lambda x: max(-7.05, min(7.05, x))
    fr, sc, wf, ws = ('X1', 'X3', 'X2', 'X4') if s > 0 else ('X2', 'X4', 'X1', 'X3')
    sp = {
        sc: (r3(cl(bx - 0.5 * s)), r3(by - 1.1)),
        fr: (r3(cl(bx - 1.0 * s)), r3(by + 0.45)),
        wf: (r3(2.0 * s), r3(by + 0.1)),
        ws: (r3(-0.6 * s), r3(min(12.6, by - 5.4))),
        'X5': (r3(2.6 * s), r3(min(9.4, by - 8.4))),
    }
    sp.update(extra or {})
    return sp


RIM = (0.0, 1.575)


def _unit(dx, dy):
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


def d5_spot(o5, ball=None, d=1.45, shade=0.35):
    """V9 (owner 2026-12-28): D5 close to the 5: on the line 5 -> rim at d m, moved `shade` m towards the ball (3/4 on the
    ball side, never fully in front). Keeps >= 1.0 m from the 5 (room to react)."""
    ux, uy = _unit(RIM[0] - o5[0], RIM[1] - o5[1])
    x, y = o5[0] + d * ux, o5[1] + d * uy
    if ball is not None:
        vx, vy = _unit(ball[0] - o5[0], ball[1] - o5[1])
        x, y = x + shade * vx, y + shade * vy
    gap = math.hypot(x - o5[0], y - o5[1])
    if gap < 1.0:
        fx, fy = _unit(x - o5[0], y - o5[1])
        x, y = o5[0] + fx, o5[1] + fy
    return (r3(max(-7.0, min(7.0, x))), r3(y))


def mid_spot(o3, ball, d=1.3):
    """V9: the defender who protects the middle: 1.3 m from the middle attacker, on the ball side and level with him
    (half way between 'towards the ball' and 'towards the basket'), so he takes the catch away without fronting."""
    vx, vy = _unit(ball[0] - o3[0], ball[1] - o3[1])
    ux, uy = _unit(vx, vy - 1.0)
    return (r3(o3[0] + d * ux), r3(o3[1] + d * uy))


def back_spots(ball, passer, o3=None, o5=None, side=1):
    """V9 PHASE A (pass back to the inbounder), side = the side the ball came FROM (+1 = right): X1 stays with the passer
    (inside shoulder), X2 contains the inbounder (basket side, shaded to his own side), X4 steps up to the middle (3/4 in
    front of the middle attacker), X3 back to the up-the-line lane, X5 close to the 5."""
    s = 1 if side > 0 else -1
    fr, wf, sc, ws = ('X1', 'X2', 'X3', 'X4') if s > 0 else ('X2', 'X1', 'X4', 'X3')
    bx, by = ball
    sp = {fr: (r3(passer[0] - 0.95 * s), r3(passer[1] - 0.7)),
          wf: (r3(bx - 0.55 * s), r3(by - 1.05)),
          sc: (r3(3.4 * s), 15.6)}
    if o3 is not None:
        sp[ws] = mid_spot(o3, ball)
    else:
        sp[ws] = (r3(0.5 * s), 19.0)
    if o5 is not None:
        sp['X5'] = d5_spot(o5, ball)
    return sp


def reverse_spots(rec, o3=None, o5=None, side=1):
    """V9 PHASE B (ball reversed to the other sideline), side = the side the ball came FROM (+1 = first trap right, the
    receiver is on the left): X2 contains the receiver (inside shoulder), X4 leaves the middle and goes IN FRONT, up the
    line, to form the new trap with X2, X3 takes the middle during the transition, X1 drops into the middle lane, X5 close
    to the 5. PHASE C (the trap itself) = trap_spots(ball, -side) with X3 on the weak diagonal."""
    s = 1 if side > 0 else -1
    nf, of, ns, os_ = ('X2', 'X1', 'X4', 'X3') if s > 0 else ('X1', 'X2', 'X3', 'X4')
    rx, ry = rec
    sp = {nf: (r3(rx + 0.85 * s), r3(ry - 0.6)),
          ns: (r3(-4.7 * s), r3(min(18.2, ry - 5.0))),
          of: (r3(-0.4 * s), 21.0)}
    if o3 is not None:
        sp[os_] = mid_spot(o3, rec)
    else:
        sp[os_] = (r3(-0.9 * s), 18.6)
    if o5 is not None:
        sp['X5'] = d5_spot(o5, rec)
    return sp


def man_spots(off, match, ball_pid, rim_first=False):
    """V9 man-to-man recovery: each defender goal-side of his man (1.0 m on the ball, 1.3 m one pass away, sagging to the
    ball line further away); rim_first puts X5 under the rim (D5 protects the rim first)."""
    bx, by = off[ball_pid]
    sp = {}
    for x, o in match.items():
        ox, oy = off[o]
        if o == ball_pid:
            ux, uy = _unit(RIM[0] - ox, RIM[1] - oy)
            sp[x] = (r3(ox + 1.0 * ux), r3(oy + 1.0 * uy))
            continue
        ux, uy = _unit(RIM[0] - ox, RIM[1] - oy)
        vx, vy = _unit(bx - ox, by - oy)
        far = math.hypot(bx - ox, by - oy)
        sag = 0.6 if far > 8 else 0.35
        sp[x] = (r3(ox + 1.3 * ux + sag * vx * 1.6), r3(oy + 1.3 * uy + sag * vy * 1.6))
    if rim_first:
        sp['X5'] = (0.0, 2.6)
    return sp


class Press221Play(PressPlay):
    """FCPlay + the 2-2-1 reactions (press221). The inherited press() is the 1-2-1-1 rule set: do not use it here."""

    def __init__(self, pid, title, concept='e2a-learn-press221'):
        super().__init__(pid, title, concept=concept)
        self.auto_d5 = True      # V9: D5 follows the 5 (close, basket side) whenever the 5 moves

    def _ball_pt(self):
        h = self.holder
        return self.m[h].pos if h in self.m and h.startswith('O') else None

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """sprints capped at 5.75 m/s peak (keeps acceleration <= 12 m/s2 over 0.2 s, as press.py)"""
        if kind == 'sprint' and vmax is None:
            vmax = 5.75
        t1 = super().move(pid, t0, pts, kind, dur, vmax, tag)
        if pid == 'O5' and self.auto_d5 and self.m['O5'].pos != self.m['O5'].wp[0][1:3]:
            self.d5_follow(t0 + 0.3, kind)
        return t1

    def _around(self, cur, tgt, st, clear=1.1):
        """V9: a rotation never runs through an attacker: when the straight line passes closer than 0.95 m to an
        attacker who is not the defender's target (> 1.3 m from tgt), one detour point 1.1 m to the side of him"""
        best = None
        for o in ('O1', 'O2', 'O3', 'O4', 'O5'):
            P = self.pos(o, st + 0.45)
            if math.hypot(P[0] - tgt[0], P[1] - tgt[1]) < 1.3 or math.hypot(P[0] - cur[0], P[1] - cur[1]) < 1.0:
                continue
            dx, dy = tgt[0] - cur[0], tgt[1] - cur[1]
            L2 = dx * dx + dy * dy
            if L2 < 1e-6:
                continue
            f = max(0.0, min(1.0, ((P[0] - cur[0]) * dx + (P[1] - cur[1]) * dy) / L2))
            q = (cur[0] + f * dx, cur[1] + f * dy)
            dd = math.hypot(q[0] - P[0], q[1] - P[1])
            if dd < 0.95 and 0.05 < f < 0.95 and (best is None or dd < best[0]):
                if dd < 1e-3:
                    nx, ny = _unit(-dy, dx)
                    if ny > 0:            # pass on the basket side of the attacker
                        nx, ny = -nx, -ny
                else:
                    nx, ny = _unit(q[0] - P[0], q[1] - P[1])
                best = (dd, (r3(P[0] + clear * nx), r3(P[1] + clear * ny)))
        return [best[1]] if best else []

    def d5_follow(self, t, kind=None):
        """V9: D5 to d5_spot(the 5's latest target) starting at t (or when his current move ends)"""
        tgt = d5_spot(self.m['O5'].pos, self._ball_pt())
        cur = self.m['X5'].pos
        L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
        if L < 0.15:
            return self.m['X5'].t
        k = 'adjust' if L < 0.8 else 'shuffle' if L < 2.2 else 'sprint' if L > 6 or kind in ('sprint', 'cut') else 'run'
        # moves WITH the 5: starts as soon as the 5 starts (t = his start + 0.3) and, on a long slow cut, takes the 5's
        # own time (+0.3 s) so the gap never opens (V9 fix: it used to start 1 s before the 5 ARRIVED)
        st = max(t, self.m['X5'].t + 0.02)
        dur = None
        avail = self.m['O5'].t + 0.3 - st
        if L >= 2.2 and avail > L / 4.0:
            dur = round(avail, 3)
            k = 'jog' if L / avail < 3.2 else 'run'
        return super().move('X5', st, self._around(cur, tgt, st) + [tgt], k, dur, 5.75 if k == 'sprint' else None, 'D5 with the 5')

    def press221(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None, spots=None, keep5=False):
        """the defenders react at t_rel (a pass release or a dribble) and settle on press221_spots(state, side)
        (+ overrides; or explicit `spots`). Long moves are sprints, short ones shuffle / adjust."""
        sp = dict(spots) if spots else press221_spots(state, side)
        if (self.auto_d5 and not keep5 and 'X5' in sp and not (over and 'X5' in over)
                and state in ('SET', 'CATCH', 'TRAP', 'BACK', 'REVERSE', 'MIDDLE')):
            sp['X5'] = d5_spot(self.m['O5'].pos, self._ball_pt())     # V9: D5 close to the 5
        sp.update(over or {})
        ends = {}
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            if (only is not None and x not in only) or x not in sp:
                continue
            tgt, cur = sp[x], self.m[x].pos
            L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
            if L < 0.12:
                continue
            k = (kinds or {}).get(x) or ('adjust' if L < 0.8 else 'shuffle' if L < 2.2 else 'sprint' if L > 6 else 'run')
            st = max(t_rel + (react or {}).get(x, REACT[x]), self.m[x].t + 0.02)
            vm = (vmax or {}).get(x) or (5.75 if k == 'sprint' else None)
            ends[x] = self.m[x].go(st, self._around(cur, tgt, st) + [tgt], k, tag='221:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    def back221(self, t_rel, ball, passer, o3=None, side=1, over=None, **kw):
        """V9 PHASE A (see back_spots); the real points of the inbounder (ball), the passer and the middle attacker"""
        sp = back_spots(ball, passer, o3 if o3 is not None else self.m['O3'].pos, None, side)
        sp['X5'] = d5_spot(self.m['O5'].pos, ball)
        sp.update(over or {})
        self.mark('phaseA', t_rel) if 'phaseA' not in self.marks else None
        kw.setdefault('keep5', True)
        return self.press221(t_rel, 'BACK', side, spots=sp, **kw)

    def reverse221(self, t_rel, rec, o3=None, side=1, over=None, **kw):
        """V9 PHASE B (see reverse_spots)"""
        sp = reverse_spots(rec, o3 if o3 is not None else self.m['O3'].pos, None, side)
        sp['X5'] = d5_spot(self.m['O5'].pos, rec)
        sp.update(over or {})
        self.mark('phaseB', t_rel) if 'phaseB' not in self.marks else None
        kw.setdefault('keep5', True)
        return self.press221(t_rel, 'REVERSE', side, spots=sp, **kw)

    def trap221(self, t_rel, ball, side=1, extra=None, **kw):
        """TRAP that follows the real ball point (see trap_spots)"""
        kw.setdefault('keep5', bool(extra and 'X5' in extra))
        return self.press221(t_rel, 'TRAP', side, spots=trap_spots(ball, side, extra), **kw)

    def zone23(self, t_rel, key, over=None, **kw):
        """press broken / over: the five settle into the 2-3 half-court zone (zone23(key) + overrides)"""
        sp = zone23(key)
        sp.update(over or {})
        self.mark('zone23', t_rel) if 'zone23' not in self.marks else None
        return self.press221(t_rel, 'ZONE23:' + key, 1, spots=sp, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '2-2-1', 'side': 'defence'}
        d['zone'] = {'type': '2-2-1 full-court zone press', 'side': 'defence', 'areas': {
            'X1': 'front line right: first pass, contain, middle', 'X2': 'front line left: first pass, contain, middle',
            'X3': 'second line right: lanes, sideline trap', 'X4': 'second line left: lanes, sideline trap',
            'X5': 'safety: long pass and the basket'}}
        return d


def setup221(pid, title, side=1, off=None, deff=None, ball='O4'):
    p = Press221Play(pid, title)
    o = off_set221(side)
    o.update(off or {})
    dd = press221_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
