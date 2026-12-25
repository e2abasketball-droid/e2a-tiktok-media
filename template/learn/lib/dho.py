#!/usr/bin/env python3
"""E2A LEARN - DRIBBLE HANDOFF (DHO) KIT (reusable, additive, 2026-12-10, pilot E2AL-047 The Dribble Handoff).

A player with the ball (the GIVER, usually the big) dribbles to a spot, plants and hands the ball to a teammate who
runs past him (the RECEIVER); the giver's body then stays SET (stationary = legal screen) on the receiver's defender.
Built on learn/lib/stagger.py (STPlay.chase: a defender physically blocked by a set body) -> offball -> spacing ->
mankit -> playkit, so the ball rules, validate_man.py and every Learn audit apply unchanged. Nothing in the engine or
in other kits changes.

The ball transfer (engine pass style 'handoff', supported by the 2D engine and v33 since Nov 2026):
  * the giver arrives `plant` s before the exchange and holds the ball in the chest POCKET (picked up: no dribble),
    `present` = the ball is offered toward the receiver (amt m) and stays there until the receiver has it;
  * pass {style: 'handoff'} of `take` s (0.15-0.35, test-play): hand to hand, never in the air, bodies <= 1.0 m apart;
  * the receiver holds it in his pocket (secure catch, playkit.ball_rules) and then dribbles.
  A FAKE handoff is the same offer (present) with no pass: the ball comes back to the giver's pocket.

Coach frame: sx metres RIGHT of the basket line seen from half court, y metres from the baseline, rim (0, 1.575).

Default alignment DHO_L (four-out one-in, handoff on the LEFT slot; mirror=True flips everything to the right):
    O5 giver with the ball at the top . O2 receiver on the left wing . O1 right wing . O3 right corner . O4 left corner
    X5 on the ball . X2 on the receiver (ball side) . X1 / X3 / X4 in help

    p = DHOPlay('e2al47-base', 'Base handoff')
    t = p.handoff_basic()                # standard: giver to the left slot, receiver over the top, take at p.T_HO
    p.chase_receiver(side='over')        # X2 trails: he runs into the giver (contact recorded = legal screen)
    ...
    p.write()

Validator: learn/lib/validate_dho.py (validate_man checks + handoff legality, ball transfer, receiver angle).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, R4, r3  # noqa: E402
from stagger import STPlay, dist  # noqa: E402

# ------------------------------------------------------------------------------------------------ alignment DHO_L
TOP = (-0.35, 8.95)           # O5 (giver) with the ball
SPOT = (-2.85, 8.15)          # where the giver plants for the handoff (left slot, just outside the arc)
WING = (-5.45, 6.25)          # O2 (receiver)
SELL = (-5.8, 5.3)            # the receiver's set-up step (down toward the corner) before he comes up
OFF0 = {'O5': TOP, 'O2': WING, 'O1': (5.25, 6.55), 'O3': (6.95, 1.35), 'O4': (-6.95, 1.35)}   # remake 25 Dec: 6.75 = toes on the corner line (sx 6.6); 6.95 = clearly behind it (as 017/042)
DEF0 = {'X5': (-0.4, 7.95), 'X2': (-4.6, 6.0), 'X1': (3.75, 5.55), 'X3': (4.6, 2.35), 'X4': (-5.15, 2.45)}
ROLES = {'O5': 'Giver (handoff)', 'O2': 'Receiver', 'O1': 'Weak-side wing', 'O3': 'Weak-side corner', 'O4': 'Ball-side corner',
         'X5': "Giver's defender", 'X2': "Receiver's defender", 'X1': 'Weak-side wing defender', 'X3': 'Weak-side corner defender',
         'X4': 'Ball-side corner defender'}
ALIGN = {'name': 'four-out one-in, handoff left slot', 'ball': 'O5', 'off': OFF0}
T_ARR, T_HO, TAKE = 1.55, 1.9, 0.22   # giver planted / exchange starts / exchange length (s)

# the receiver's standard route (over the top of the giver): set-up step, plant, up the wing, shoulder to shoulder with the
# giver on the HIGH side at the exchange, then the turn downhill (each lesson writes what comes after the take)
ROUTE_UP = [(0.25, SELL), (0.95, SELL)]
# after the take (seconds after the exchange starts): turn the corner and go downhill into the middle of the lane
DOWNHILL = [(0.55, (-2.05, 9.05)), (1.05, (-1.2, 8.25)), (1.75, (-0.55, 6.4)), (2.45, (-0.3, 4.45))]


def mirror_pt(p, on=True):
    return (-p[0], p[1]) if on else p


def lerp(a, b, f):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def unit(a, b):
    d = dist(a, b) or 1.0
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


class DHOPlay(STPlay):
    """STPlay with the DHO alignment, the handoff ball transfer and the giver-as-screen registration.
    mirror=True: the handoff on the right slot (every coach-frame point given to the helpers is mirrored)."""

    def __init__(self, pid, title, mirror=False, off=None, d0=None, roles=None, align=None):
        self.mir = mirror
        o = {k: mirror_pt(v, mirror) for k, v in {**OFF0, **(off or {})}.items()}
        dd = {k: mirror_pt(v, mirror) for k, v in {**DEF0, **(d0 or {})}.items()}
        al = dict(align or ALIGN)
        al['off'] = o
        r = dict(ROLES)
        r.update(roles or {})
        super().__init__(pid, title, align=al, roles=r, d0=dd)
        self.concept = 'e2a-learn-dho'
        self.dho = {'handoffs': [], 'fakes': [], 'mirror': mirror}
        self.secure_catch = 0.3

    def M(self, p):
        """coach point -> this play's side"""
        return mirror_pt(p, self.mir)

    def MP(self, pts):
        return [self.M(p) for p in pts]

    # ------------------------------------------------------------------------------------------------ giver
    def bring(self, giver, t0, t_arr, spot, kind='jog', mark='bring'):
        """the giver dribbles to the handoff spot and is planted (stopped) at t_arr"""
        spot = self.M(spot)
        end = self.dribble(giver, t0, t_arr, [spot], kind, mark=mark)
        assert end <= t_arr + 0.05, ('bring: the dribble needs more time', giver, end, t_arr)
        self.m[giver].hold(t_arr)
        self.dribble_to(t_arr, giver) if self.tb < t_arr - 1e-6 else None
        return end

    def _pocket_offer(self, giver, recv, t, take, amt, hold_to=None, back=0.18):
        """pocket hold of the giver from the end of his dribble to t with the ball presented toward recv"""
        t0 = self.tb
        pres = {'toward': recv, 'from': r3(max(t0 + 0.02, t - 0.3)), 'peak': r3(t), 'hold': r3(hold_to if hold_to is not None else t + take),
                'to': r3((hold_to if hold_to is not None else t + take) + back), 'amt': amt, 'dz': -0.05}
        self.ball.append({'type': 'hold', 'player': giver, 'from': r3(t0), 'to': r3(t), 'pocket': True, 'present': pres})
        self.tb = t
        return pres

    def handoff(self, giver, recv, t, take=TAKE, amt=0.12, screen_on=None, screen_off=None, legal=True, label='dho',
                face_from=None, mark='ho'):
        """the exchange at t (giver planted, ball in his pocket): offer -> hand to hand in `take` s -> receiver's pocket.
        screen_on: the receiver's defender (default the X with the receiver's number): the giver is a SET screen on him from
        t to screen_off (default t + 1.1); the contact is recorded by chase()."""
        assert self.holder == giver, ('handoff: the giver does not have the ball', giver, self.holder)
        pres = self._pocket_offer(giver, recv, t, take, amt)
        ev = {'type': 'pass', 'from': giver, 'to': recv, 't0': r3(t), 't1': r3(t + take), 'style': 'handoff', 'eyes': 0.5, 'lead': True}
        self.ball.append(ev)
        self.holder, self.tb = recv, r3(t + take)
        self.act(giver, {'type': 'face', 'face': recv, 'from': r3(face_from if face_from is not None else t - 0.8), 'to': r3(t + take)})
        self.act(recv, {'type': 'catchReady', 'face': giver, 'from': r3(t - 0.45), 'to': r3(t + take)})
        tgt = screen_on or ('X' + recv[1])
        so = screen_off if screen_off is not None else t + 1.1
        self.set_at(giver, r3(t + 0.02), r3(so), target=tgt, label=label + 'screen', legal=legal)
        self.dho['handoffs'].append({'giver': giver, 'receiver': recv, 't0': r3(t), 't1': r3(t + take), 'screen_on': tgt, 'legal': legal,
                                     'spot': [R4(v) for v in self.m[giver].at(t)], 'present': pres})
        self.marks[mark] = r3(t)
        self.marks[mark + '_c'] = r3(t + take)
        return r3(t + take)

    def fake(self, giver, recv, t, back=0.3, mark='fake'):
        """fake handoff: the ball is offered toward the receiver at t and pulled back to the pocket (no pass). The giver
        keeps the ball (he must start his dribble BEFORE he moves his pivot foot: the caller's next dribble)."""
        assert self.holder == giver
        pres = self._pocket_offer(giver, recv, t, 0.0, 0.14, hold_to=t + 0.1, back=back)
        self.act(giver, {'type': 'face', 'face': recv, 'from': r3(t - 0.8), 'to': r3(t + 0.15)})
        self.act(recv, {'type': 'catchReady', 'face': giver, 'from': r3(t - 0.45), 'to': r3(t + 0.15)})
        self.dho['fakes'].append({'giver': giver, 'receiver': recv, 't': r3(t), 'present': pres})
        self.marks[mark] = r3(t)
        return t

    # ------------------------------------------------------------------------------------------------ receiver
    def route(self, pid, keys):
        """timed route of a runner (receiver / cutter): [(t, (sx, y))], points on THIS play's side (use M() / MP() for
        coach points). One smooth curve (mankit.timed): a repeated point = a stop."""
        return self.timed(pid, [(t, self.M(p)) for t, p in keys])

    def take_point(self, giver_spot, through, gap=0.8):
        """where the receiver passes the giver: `gap` m from the giver's spot toward `through` (coach points)"""
        u = unit(giver_spot, through)
        return (giver_spot[0] + u[0] * gap, giver_spot[1] + u[1] * gap)

    # ------------------------------------------------------------------------------------------------ helpers
    def ball_side_hip(self, x, o, t0, t1, screens=(), side='over', stances=None, **kw):
        """the receiver's defender chases him (STPlay.chase): inside hip by default (he meets the giver's body = the
        handoff screen); side 'under' = goes between the giver and the rim"""
        st = stances or [(0.0, 'straight'), (t0 + 0.2, 'ihip')]
        return self.chase(x, o, t0, t1, st, screens=screens, side=side, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['dho'] = self.dho
        d['concept'] = 'e2a-learn-dho'
        d['source'] = 'E2A Learn original teaching play (learn/lib/dho.py on stagger/offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/dho.py (dribble handoff: pocket offer, hand-to-hand exchange, giver = set screen).'] + d.get('notes', [])[1:]
        return d


# ------------------------------------------------------------------------------------------------ the standard action
def standard(pid, title, mirror=False, t_ho=T_HO, recv_after=None, x2_side='over', x2_until=None, x5=None, see=None,
             off=None, d0=None, roles=None, lead=0.0, recv_before=None, x2_stances=None, handoff=True, ho_legal=True,
             pre_chase=None, x2_screens=('O5',), x2_kw=None):
    """the standard DHO up to (and including) the exchange + the receiver's defender chase until x2_until.
    recv_after: [(dt, coach pt)] the receiver's route AFTER the take (dt = s after the exchange starts) (default: turn the corner downhill to the right of the
    giver). x5: callable(p) authoring the giver's defender (default: he stays in a drop between the giver and the rim).
    lead > 0 shifts everything later (a game-speed lead-in authored by the caller BEFORE calling standard is not
    supported: use off/d0 for different starts). Returns (play, t_take_end)."""
    p = DHOPlay(pid, title, mirror=mirror, off=off, d0=d0, roles=roles)
    T = lead
    th = T + t_ho
    ta = th - (T_HO - T_ARR)
    # the giver: two dribbles to the slot, planted 0.35 s before the exchange
    p.dribble_to(T + 0.3, 'O5', hand='engine')
    p.bring('O5', T + 0.3, ta, SPOT)
    # the receiver: sell down, plant, come up hard, shoulder to shoulder at the exchange (high side of the giver)
    tp = p.take_point(SPOT, (-3.4, 9.1), 0.88)
    keys = recv_before or [(T + 0.15, WING), (T + 0.6, SELL), (T + 0.72, SELL), (T + 1.3, (-5.0, 6.95)), (th - 0.15, lerp((-5.0, 6.95), tp, 0.72)),
                           (th + TAKE / 2, tp)]
    keys += [(th + dt, q) for dt, q in (recv_after if recv_after is not None else DOWNHILL)]
    p.route('O2', keys)
    c = p.handoff('O5', 'O2', th, legal=ho_legal) if handoff else th
    p.mark('sell', T + 0.15)
    p.mark('up', T + 0.72)
    # the giver's defender
    if x5:
        x5(p)
    else:
        p.move('X5', ta - 1.2, [p.M((-2.35, 7.25))], 'shuffle', dur=1.1, tag='with the ball')
    if pre_chase:
        pre_chase(p, th)
    # the receiver's defender: guards him on the wing, chases on the inside hip into the giver's body
    st = [(t, (s[0], p.M(s[1])) if isinstance(s, tuple) else s) for t, s in (x2_stances or [(0.0, 'straight'), (T + 0.8, 'ihip')])]
    p.ball_side_hip('X2', 'O2', 0.0, x2_until or (th + 1.0), screens=list(x2_screens), side=x2_side, see=see, stances=st, **(x2_kw or {}))
    return p, c
