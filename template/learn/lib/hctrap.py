#!/usr/bin/env python3
"""E2A LEARN - HALF-COURT TRAP KIT (reusable, 2026-12-10, pilot E2AL-036 "Breaking Half-Court Traps").

Additive on manpress.py (E2AL-019): the DEFENCE IS COMPUTED from rules by MPPlay.defend() (pursuit controller, reaction
lag, speed / acceleration caps, body spacing), the offence is scripted. This kit adds the half-court trap rules:

Frame = fullcourt.py coach frame (offence attacks y = 0, rim (0, 1.575), centre line y = 14 = part of the BACKCOURT,
sx > 0 = right). Everything happens in the frontcourt; the centre line and the sidelines are visible "extra defenders".

Man-to-man numbering: Xn guards On at the start (D1-D5 labels). Offence (half-court set):
    O1 point guard (ball)   O2 right wing   O3 left wing   O4 right big (elbow / short corner)   O5 left big (block)

Trap rules (E2AL-036, one philosophy for every play of the lesson):
  trapat       a trapper stands `dist` m (1.0) from the ball handler on a FIXED side (unit vector, coach frame), in a stance
               with the hands high (engine V4 'trap' arms). Two trappers = a V that, with a line, closes the ball handler.
               Legal: >= 0.7 m from the body (no contact), the two trappers <= 2.2 m apart (no split gap) once set.
  trap sites   SIDE_HALF  sideline near the centre line  (on-ball D on the top / centre-line side, trapper from below)
               WING       wing above the free-throw line extended (on-ball D top side, trapper from the baseline side)
               CORNER     deep corner (on-ball D middle-top, trapper from the baseline / short corner)
               PNR        blitz after a ball screen (screener's D + ball D, both on the ball, side by side)
  creep        the future trapper leaves his man early: walks / shuffles towards the ball along a line, stance turned to
               the sideline (the "tell" the offence must read, chapter 2).
  rotate       the three off-ball defenders zone up behind the trap: INTERCEPTOR between the two nearest outlets (shaded to
               the ball), GOALIE at the rim between the two farthest attackers, the third takes the middle / safety lane.
               mode 'between' (a, b, f, sag) computes that point from the attackers' real positions every frame.
  recover      after the pass out of the trap every defender sprints back to a man (scramble): mode 'man' with a lag; the
               trappers are the last to recover (the numerical advantage the offence must attack, chapter 7).

  P = setup_hc('e2al36-c2-read', 'Read the creep')
  P.dribble('O1', 0.3, 2.4, [(5.6, 11.8)])
  P.creep('X2', 0.8, 2.2, toward='O1')
  P.trap('X1', 'X2', 'O1', 2.4, until=5.0, site='SIDE_HALF')
  P.rotate(2.4, interceptor=('X4', 'O2', 'O4'), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1'))
  ... P.pass_('O1', 'O4', 3.6) ...; P.recover(3.6)
  P.finish(); P.write()                     # defend() runs inside write()
Validator: learn/lib/validate_hct.py (backcourt Art. 30, lines Art. 23, pivot / travel Art. 25, double dribble Art. 24,
closely guarded Art. 27 via validate_pb, trap legality, advantage claims).
"""
import math

from playkit import r3
from manpress import MPPlay, LABEL, _u, _d, _cl

OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
RIM = (0.0, 1.575)
HALF = 14.0

# half-court set (coach frame, FIBA frontcourt) and the classic start of a sideline-near-half trap
# 13 Dec 2026 (QA SYS-1 / C-036-1): the bigs start OUTSIDE the restricted area (|x| = 2.75 = playkit L/R_BLOCK; the lane lines
# belong to the area, FIBA art. 2.5.3 / 26). V1 had them 0.05-0.25 m inside, standing still: 3-second violations.
HC_SET = {'O1': (0.0, 9.7), 'O2': (5.3, 7.3), 'O3': (-5.3, 7.3), 'O4': (2.75, 4.6), 'O5': (-2.75, 2.5)}
HC_ENTRY = {'O1': (2.4, 16.2), 'O2': (5.6, 7.9), 'O3': (-5.4, 7.6), 'O4': (2.75, 4.4), 'O5': (-2.75, 2.6)}
# trap sides (unit vectors from the ball handler, RIGHT side of the floor; mirrored with side = -1)
SITES = {
    'SIDE_HALF': {'on': (-0.45, 0.89), 'tr': (-0.5, -0.87)},     # on-ball D between him and the centre line, trapper from below
    'WING':      {'on': (-0.75, 0.66), 'tr': (0.05, -1.0)},      # on-ball D top / middle, trapper from the baseline
    'CORNER':    {'on': (-0.6, 0.8), 'tr': (-0.97, -0.25)},       # on-ball D top, trapper from the short corner
    'PNR':       {'on': (0.1, -1.0), 'tr': (-0.85, -0.52)},       # blitz: both in front of the ball handler
}
SPOTS_HC = {
    'R_SIDE_HALF': (5.9, 11.6), 'R_WING_HI': (5.4, 8.6), 'R_CORNER': (6.6, 1.3), 'MIDDLE': (0.4, 9.9),
    'R_SAFETY': (2.2, 12.6), 'L_SLOT': (-2.6, 9.0), 'R_SHORT': (4.2, 1.1), 'FT': (0.0, 6.05), 'R_ELBOW': (2.75, 6.0),
}


def mir(p, side):
    return (r3(p[0] * side), p[1])


class HCTPlay(MPPlay):
    """MPPlay (rules-computed man defence) + half-court traps, creeping trappers, zone-up rotations, recoveries."""

    def __init__(self, pid, title, concept='e2a-learn-hctrap'):
        super().__init__(pid, title, concept=concept)
        self.pb = {'inbound': False, 'live': False, 'halfcourt': True}
        self.traps = []
        self.hc_events = []

    # ---------------------------------------------------------------- trap rules
    def trap(self, x_on, x_tr, ball, t, until, site='SIDE_HALF', side=1, dist=1.0, dist_tr=None, arrive=0.0, arms=True):
        """x_on (already on the ball) and x_tr set a trap on `ball` from t (x_tr arrives `arrive` s after t). The pair
        stays on the trap sides until `until` (the pass out ends it: call recover())."""
        s = SITES[site]
        on, tr = mir(s['on'], side), mir(s['tr'], side)
        self.mode(x_on, 'trapat', t, man=ball, off=on, dist=dist, vmax=4.2, tau=0.28)
        self.mode(x_tr, 'trapat', t, man=ball, off=tr, dist=dist_tr or dist, vmax=6.0, tau=0.24)
        if arms:
            self.act(x_on, {'type': 'trap', 'face': ball, 'from': r3(t + 0.1), 'to': r3(until)})
            self.act(x_tr, {'type': 'trap', 'face': ball, 'from': r3(t + arrive + 0.25), 'to': r3(until)})
        ev = {'type': 'trap', 't': r3(t), 'set': r3(t + arrive), 'until': r3(until), 'ball': ball, 'by': [x_on, x_tr], 'site': site, 'side': side}
        self.traps.append(ev)
        self.events.append({'type': 'trap', 't': r3(t + arrive), 'until': r3(until), 'ball': ball, 'by': [x_on, x_tr], 'settle': 0.6})
        self.mark('trap' if 'trap' not in self.marks else 'trap2', t + arrive)
        return ev

    def creep(self, x, t0, t1, toward, f0=0.0, f1=0.55, vmax=2.4):
        """x leaves his man and creeps towards the ball handler (fraction f0 -> f1 of the way, line man -> ball)"""
        st = self._state(x, t0)
        self.mode(x, 'creep', t0, a=st.get('man'), b=toward, t0=t0, t1=t1, f0=f0, f1=f1, vmax=vmax, tau=0.35)
        self.hc_events.append({'type': 'creep', 't0': r3(t0), 't1': r3(t1), 'by': x, 'to': toward})
        self.mark('creep', t0)

    def between(self, x, t, a, b, f=0.5, sag=0.8, vmax=6.0):
        """x zones up between attackers a and b (fraction f towards b), `sag` m towards the ball and the rim"""
        self.mode(x, 'between', t, a=a, b=b, f=f, sag=sag, vmax=vmax, tau=0.3)

    def rotate(self, t, interceptor=None, goalie=None, middle=None, react=0.25):
        """zone-up behind the trap: each arg = (defender, attacker a, attacker b[, f])"""
        for role, v in (('interceptor', interceptor), ('goalie', goalie), ('middle', middle)):
            if not v:
                continue
            x, a, b = v[:3]
            f = v[3] if len(v) > 3 else (0.5 if role != 'goalie' else 0.5)
            sag = {'interceptor': 0.7, 'goalie': 0.0, 'middle': 1.0}[role]
            self.between(x, t + react, a, b, f, sag)
            if role == 'goalie':      # the goalie protects the rim: 38 % of the way from the rim to the two attackers
                self.plan[x][-1][1]['goalie'] = 0.38
            self.hc_events.append({'type': 'rotate', 'role': role, 't': r3(t + react), 'by': x, 'between': [a, b]})

    def recover(self, t, assign=None, lags=None):
        """after the pass out of the trap: every defender in `assign` ({x: man}) goes back to a man ('man' mode, deny
        off); `lags` ({x: s}) delays the late ones (the trappers)"""
        for tr in self.traps:
            if tr['until'] > t:
                tr['until'] = r3(t)
        for e in self.events:
            if e['type'] == 'trap' and e['until'] > t:
                e['until'] = r3(t)
        for x in DEF:
            for a in self.extra_act[x]:
                if a.get('type') == 'trap' and a['to'] > t + 0.15:
                    a['to'] = r3(t + 0.15)
        for x, o in (assign or {}).items():
            lg = (lags or {}).get(x, 0.0)
            self.mode(x, 'man', t + lg, man=o, deny=0, tau=0.3, vmax=6.0)
            if lg > 0.3:
                self.lag(x, t + lg, t + lg + 0.6, 0.4)
        self.hc_events.append({'type': 'recover', 't': r3(t)})
        self.mark('recover', t)

    def claim_left(self, t, passer):
        """'4 on 3' after the pass out of a trap: the two trappers are still within 3.2 m of the passer at t (left
        behind the ball), so the four other attackers play against three defenders (validate_hct recounts it)"""
        self.pb.setdefault('trapAdvantages', []).append({'t': r3(t), 'passer': passer})

    def claim_adv(self, t, off=4, deff=3):
        """numerical advantage claim (validate_pb recounts it: attackers / defenders between the ball and the basket)"""
        self.claim(type='advantage', t=r3(t), off=off, **{'def': deff}, ahead_of='ball')

    # ---------------------------------------------------------------- rule targets
    def _target(self, x, t, deepest):
        st = self._state(x, t)
        mode = st['mode']
        if mode == 'trapat':
            o = st['man']
            po = self.pos(o, max(0.0, t - 0.12))
            ux, uy = st['off']
            d = st.get('dist', 1.0)
            return _cl((po[0] + ux * d, po[1] + uy * d)), st
        if mode == 'creep':
            pa = self.pos(st['a'], t)
            pb = self.pos(st['b'], t)
            u = max(0.0, min(1.0, (t - st['t0']) / max(1e-6, st['t1'] - st['t0'])))
            u = u * u * (3 - 2 * u)
            f = st['f0'] + (st['f1'] - st['f0']) * u
            q = (pa[0] + (pb[0] - pa[0]) * f, pa[1] + (pb[1] - pa[1]) * f)
            # a step towards the rim (he still guards the basket side)
            vx, vy = _u(RIM[0] - q[0], RIM[1] - q[1])
            return _cl((q[0] + vx * 0.5, q[1] + vy * 0.5)), st
        if mode == 'between':
            pa, pb = self.pos(st['a'], t), self.pos(st['b'], t)
            f = st.get('f', 0.5)
            q = (pa[0] + (pb[0] - pa[0]) * f, pa[1] + (pb[1] - pa[1]) * f)
            if st.get('goalie'):
                g = st['goalie']
                bxy = self.ball_xy(t) or q
                q = (RIM[0] + (q[0] - RIM[0]) * g + 0.12 * (bxy[0] - RIM[0]), RIM[1] + 0.6 + (q[1] - RIM[1] - 0.6) * g)
                return _cl(q), st
            bxy = self.ball_xy(t) or q
            vx, vy = _u(bxy[0] - q[0] + 0.6 * (RIM[0] - q[0]), bxy[1] - q[1] + 0.6 * (RIM[1] - q[1]))
            sag = st.get('sag', 0.8)
            wob = 0.18 * math.sin(2 * math.pi * t / 1.6 + int(x[1]) * 1.1)
            return _cl((q[0] + vx * sag - vy * wob, q[1] + vy * sag + vx * wob)), st
        if mode in ('man', 'help', 'deny') and st.get('man') in OFF:
            # half court: no 'safety' rule (it belongs to the backcourt press); otherwise the E2AL-019 rules
            return MPPlay._target(self, x, t, None)
        return MPPlay._target(self, x, t, None)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': 'man-to-man half court with traps', 'side': 'defence'}
        d['source'] = 'E2A Learn original teaching play (learn/lib/hctrap.py on manpress.py / fullcourt.py); man-to-man half-court traps, FIBA.'
        d['learnMeta']['hctrap'] = {'traps': self.traps, 'events': self.hc_events}
        d['learnMeta']['labels'] = LABEL
        return d


def man_spot(o, ball, on_ball=False):
    """settled man-to-man spot of the defender of an attacker at `o` with the ball at `ball` (start of a play)"""
    ux, uy = _u(RIM[0] - o[0], RIM[1] - o[1])
    if on_ball:
        mid = -0.4 if o[0] > 0.6 else (0.4 if o[0] < -0.6 else 0.0)
        return (r3(o[0] + ux * 1.1 + mid), r3(o[1] + uy * 1.1))
    d = _d(o, ball)
    if d < 8.0:     # one pass away: deny line, a step to the basket
        bx, by = _u(ball[0] - o[0], ball[1] - o[1])
        return (r3(o[0] + bx * 0.9 + ux * 0.5), r3(o[1] + by * 0.9 + uy * 0.5))
    k = min(3.2, 0.35 * d)
    bx, by = _u(ball[0] - o[0], ball[1] - o[1])
    return (r3(o[0] + bx * k + ux * 0.6), r3(o[1] + by * k + uy * 0.6))


def setup_hc(pid, title, off=None, deff=None, ball='O1', base='SET'):
    p = HCTPlay(pid, title)
    o = dict(HC_SET if base == 'SET' else HC_ENTRY)
    o.update(off or {})
    dd = {x: man_spot(o[OFF[i]], o[ball], OFF[i] == ball) for i, x in enumerate(DEF)}
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    for i, x in enumerate(DEF):
        p.plan[x][0] = (0.0, {'mode': 'man', 'man': OFF[i], 'deny': 0.95 if base == 'SET' else 0})
    return p
