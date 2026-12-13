#!/usr/bin/env python3
"""E2A LEARN - SCRAM KIT: defensive ASSIGNMENT EXCHANGES (reusable, 2026-12-10, pilot E2AL-060 The Scram Switch and
Mismatch Defense).

Man-to-man lessons where two defenders EXCHANGE assignments off the ball:
  scram()       after a switch left a small defender on a big post player, a bigger teammate calls it, takes the post
                first and the small defender then sprints out to the initiator's man (the scram switch);
  pre_switch()  two defenders exchange BEFORE a screen, so the screen's switch is like-for-like (no mismatch is created);
  call()        the verbal call (engine action 'call' + a log entry the validator and the edit read).
Every exchange is logged (times of the call, the initiator's departure / arrival, the small defender's departure /
arrival, the two attackers) in learnMeta.exchange, so:
  * learn/lib/validate_exchange.py checks communication, post protection, the out man's recovery, entries during the
    exchange, legal post spacing and the ball's position (taught mistakes declare which check must FAIL: `expect`);
  * learn/lib/validate_man.py exempts the two exchanging defenders from "defence active" while they are in transit;
  * learn/lib/exchange_fx.py turns the log into the edit's overlays (assignment links before/after, exchange arrows,
    call bubble, mismatch pins) and the Learn 'exchange' card.

Built on learn/lib/switchkit.py (SWPlay: ball-screen switch, post-switch picture, steals, mirrored copies) -> stagger ->
offball -> spacing -> mankit -> playkit, so the ball rules and every audit are the same as the other Learn lessons.

Coach frame: sx metres to the right of the basket line seen from half court, y from the baseline, rim (0, 1.575).

    p = SCPlay('e2al60-scram', 'scram')                      # SC layout: post mismatch on the right block
    p.hold_to(0.9); p.pass_('O4', 'O1', 0.9)                # the ball moves away from the mismatch
    p.scram('X4', 'X1', post='O5', out='O4', t_call=0.95)   # X4 calls, fronts O5; X1 sprints out to O4
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import R4, r3  # noqa: E402
from switchkit import SWPlay, dist  # noqa: E402

RIM = (0.0, 1.575)
# SC layout (4-out 1-in after a switch): O5 posts on the RIGHT block against the small X1 (three-quarter, high side);
# the ball starts at the right wing with O4 (a stretch forward) guarded by X4 (the bigger teammate who will scram);
# O1 at the top with X5 (the big left on the guard by the earlier switch); O2 left wing, O3 left corner.
SC_OFF = {'O1': (-0.6, 9.35), 'O2': (-5.1, 7.0), 'O3': (-6.6, 1.35), 'O4': (5.3, 6.5), 'O5': (2.75, 2.5)}  # V2 (C-060-1): block OUTSIDE the lane (was 2.3 = 3-sec)
SC_DEF = {'X1': (2.75, 3.3), 'X2': (-3.95, 6.35), 'X3': (-4.3, 2.65), 'X4': (4.55, 5.95), 'X5': (-1.35, 8.55)}
SC_ROLES = {'O1': 'Guard (top)', 'O2': 'Shooter (left wing)', 'O3': 'Shooter (left corner)', 'O4': 'Stretch forward (wing)',
            'O5': 'Post player (the mismatch)'}


def unit(a, b):
    d = dist(a, b) or 1e-9
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def toward(a, b, d):
    u = unit(a, b)
    return (a[0] + u[0] * d, a[1] + u[1] * d)


def front_spot(post, ball, d=0.75):
    """a legal FRONT: d metres from the post player toward the ball (between the ball and the post)"""
    return toward(post, ball, d)


def three_quarter(post, ball, high=True, d=0.8):
    """three-quarter: d metres from the post, 45 degrees off the post-ball line, on the HIGH (top) or LOW (baseline) side"""
    u = unit(post, ball)
    s = 1 if high else -1
    # rotate the post->ball direction by 45 degrees toward the top (larger y) or the baseline
    c, sn = math.cos(math.radians(45)), math.sin(math.radians(45))
    r1 = (u[0] * c - u[1] * sn, u[0] * sn + u[1] * c)
    r2 = (u[0] * c + u[1] * sn, -u[0] * sn + u[1] * c)
    r = r1 if (r1[1] - r2[1]) * s > 0 else r2
    return (post[0] + r[0] * d, post[1] + r[1] * d)


def closeout_spot(o, d=1.2):
    """d metres from attacker o toward the rim"""
    return toward(o, RIM, d)


class SCPlay(SWPlay):
    def __init__(self, pid, title, off=None, de=None, roles=None, mirror=False, post_switch=None, sc=True, ball=None):
        r = dict(SC_ROLES if sc else {})
        r.update(roles or {})
        super().__init__(pid, title, off=dict(off or (SC_OFF if sc else None) or {}) or None,
                         de=dict(de or (SC_DEF if sc else None) or {}) or None, roles=r, mirror=mirror, post_switch=post_switch)
        self.concept = 'e2a-learn-scram'
        self.exchanges, self.calls = [], []
        if ball:
            self.holder = ball
        elif sc and post_switch is None:
            self.holder = 'O4'
        # after the earlier switch (the reason the lesson exists): X5 guards O1, X1 guards O5
        if sc and post_switch is None:
            self.guard('X5', 'O1', 0.0)
            self.guard('X1', 'O5', 0.0)
            self.switches.append({'t': 0.0, 'pair': ['X1', 'X5'], 'kind': 'earlier switch (start picture)'})

    # ------------------------------------------------------------------------------------------------ communication
    def call(self, x, t, text='SCRAM!', face=None, dur=0.7):
        """defender x calls the exchange (both hands up, eyes on his partner) from t for dur seconds"""
        a = {'type': 'call', 'from': r3(t), 'to': r3(t + dur)}
        if face:
            a['face'] = face
        self.act(x, a)
        self.calls.append({'t': r3(t), 'x': x, 'text': text})
        self.mark('call', t) if 'call' not in self.marks else self.mark(f'call_{x.lower()}', t)
        return t

    # ------------------------------------------------------------------------------------------------ exchanges
    def scram(self, init, small, post, out, t_call, post_spot=None, out_spot=None, small_go=None, call=True,
              init_kind='run', small_kind='run', via_init=(), via_small=(), handoff=1.4, label='scram', expect=None,
              ball_at=None, delay=0.1):
        """THE SCRAM SWITCH. init (the bigger teammate, now guarding `out`) calls at t_call and runs to post_spot (default:
        a legal front of `post` toward the ball at t_call); `small` (stuck on `post`) holds his position until the
        initiator is within `handoff` metres (or until small_go), then sprints out to out_spot (default: a closeout spot on
        `out`). The guard log switches when each defender arrives. Returns the exchange record.
        expect: {check name: False} for a taught mistake (the validator requires that check to FAIL)."""
        bp = ball_at or self._ball_xy(t_call)
        pp = self.m[post].at(t_call)
        post_spot = post_spot or front_spot(pp, bp)
        if call:
            self.call(init, t_call, face=small)
        t_go = r3(t_call + delay)
        t_arr = self.lmove(init, t_go, list(via_init) + [post_spot], init_kind, tag=f'{label}: takes the post')
        if small_go is None:
            mv = self.m[init]
            small_go = t_arr
            for w in mv.wp:
                if w[0] >= t_go and math.hypot(w[1] - post_spot[0], w[2] - post_spot[1]) <= handoff:
                    small_go = w[0]
                    break
        small_go = r3(small_go)
        oo = self.m[out].at(small_go + 1.0)
        out_spot = out_spot or closeout_spot(oo)
        t_out = self.lmove(small, small_go, list(via_small) + [out_spot], small_kind, tag=f'{label}: sprints out')
        self.guard(init, post, t_arr)
        self.guard(small, out, t_out)
        ev = {'kind': label, 'init': init, 'small': small, 'post': post, 'out': out, 't_call': r3(t_call) if call else None,
              'called': bool(call), 't_go': t_go, 't_arrive': r3(t_arr), 't_small_go': small_go, 't_small_arrive': r3(t_out),
              'expect': dict(expect or {})}
        self.exchanges.append(ev)
        self.mark(label, t_go)
        self.mark(label + '_post', t_arr)
        self.mark(label + '_out', t_out)
        return ev

    def pre_switch(self, a, b, oa, ob, t, spot_a, spot_b, via_a=(), via_b=(), kind_a='run', kind_b='run', call=True,
                   b_delay=0.25, label='preswitch', expect=None):
        """PRE-SWITCH (before a screen): defender a (guarding oa) and defender b (guarding ob) exchange: a goes to spot_a
        on ob, b to spot_b on oa. a calls at t."""
        if call:
            self.call(a, t, text='SWITCH!', face=b)
        t_go = r3(t + 0.1)
        ta = self.lmove(a, t_go, list(via_a) + [spot_a], kind_a, tag=f'{label}: takes {ob}')
        tb = self.lmove(b, r3(max(0.0, t_go + b_delay)), list(via_b) + [spot_b], kind_b, tag=f'{label}: takes {oa}')
        self.guard(a, ob, ta)
        self.guard(b, oa, tb)
        ev = {'kind': label, 'init': a, 'small': b, 'post': ob, 'out': oa, 't_call': r3(t) if call else None, 'called': bool(call),
              't_go': t_go, 't_arrive': r3(ta), 't_small_go': r3(t_go + b_delay), 't_small_arrive': r3(tb), 'expect': dict(expect or {}),
              'pre': True}
        self.exchanges.append(ev)
        self.mark(label, t_go)
        self.mark(label + '_done', max(ta, tb))
        return ev

    # ------------------------------------------------------------------------------------------------ helpers
    def _ball_xy(self, t):
        """where the ball is at t (holder or the pass in flight, straight line)"""
        for e in self.ball:
            if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
                a, b = self.m[e['from']].at(e['t0']), self.m[e['to']].at(e['t1'])
                f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        holder = self.holder
        for e in self.ball:
            if e['type'] == 'pass' and e['t1'] <= t:
                holder = e['to']
        return self.m[holder].at(t)

    def deny_post(self, x, post, t0, t1, mode='front', high=True, d=None, step=0.4, kind='adjust', tag=None):
        """keep defender x in a legal post position on `post` from t0 to t1, re-reading the ball every `step` s:
        mode 'front' (between ball and post), 'three' (three-quarter high/low side), 'behind' (rim side)."""
        t = t0
        last = None
        while t < t1 - 1e-6:
            tn = min(t1, t + step)
            bp, pp = self._ball_xy(tn), self.m[post].at(tn)
            if mode == 'front':
                sp = front_spot(pp, bp, d or 0.75)
            elif mode == 'three':
                sp = three_quarter(pp, bp, high, d or 0.8)
            else:
                sp = toward(pp, RIM, d or 0.8)
            if last is None or dist(sp, last) > 0.12:
                self.lmove(x, max(t, self.m[x].t), [sp], kind, tag=tag or f'post defence: {mode}')
                last = sp
            t = tn
        return self.m[x].t

    # ------------------------------------------------------------------------------------------------ output
    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['exchange'] = {'exchanges': self.exchanges, 'calls': self.calls}
        d['concept'] = self.concept
        d['source'] = ('E2A Learn original teaching play (learn/lib/scramkit.py on switchkit/stagger/offball/spacing/mankit/playkit);'
                       ' man-to-man defensive assignment exchanges (scram switch, pre-switch), FIBA half court.')
        d['notes'] = ['Generated by learn/lib/scramkit.py (defensive assignment exchanges).'] + d.get('notes', [])[1:]
        return d

    def write(self, out_dir=None):
        d = super().write(out_dir)
        if self.mirror:   # the exchange log has no coordinates: nothing to mirror
            pass
        return d
