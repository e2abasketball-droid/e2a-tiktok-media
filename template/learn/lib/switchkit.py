#!/usr/bin/env python3
"""E2A LEARN - SWITCH KIT (reusable, 2026-12-10, pilot E2AL-031 Attacking a Switching Defense).

Man-to-man lessons where the defence SWITCHES: the ball screen and the switch itself (guard log for validate_man), the
post-switch picture (X5 = the big on the ball handler, X1 = the small guard on the screener), steals, and mirrored copies
of a play (game possessions on the other side of the floor). Built on learn/lib/stagger.py (chase / set_at / smoothing)
-> offball -> spacing -> mankit -> playkit, so the ball rules, validate_man.py and the audits are the same as every Learn
lesson.

Coach frame: sx metres to the right of the basket line seen from half court, y from the baseline, rim (0, 1.575).

    p = SWPlay('e2al31-switch', 'the switch')        # HIGH alignment (learn/lib/pnr.py)
    p.pnr_switch()                                   # ball screen, X5 calls and takes the ball, X1 stays on the roller
    p = SWPlay('e2al31-iso', 'iso', post_switch=dict(o5=(0.35, 3.3)))   # start in the post-switch picture
    p = SWPlay(..., mirror=True)                     # the same play on the other side (x -> -x when written)
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import R4, r3  # noqa: E402
from stagger import STPlay  # noqa: E402
from pnr import HIGH  # noqa: E402

HIGH_OFF = dict(HIGH['off'])
HIGH_OFF.update({'O2': (6.7, 1.35), 'O3': (-6.7, 1.35)})    # corner shooters behind the FIBA corner line (6.6 m)
HIGH_DEF = dict(HIGH['def'])
SCREEN = HIGH['screen']          # where the screener sets the ball screen (X1's right hip)
T_SET = 2.05                     # screen set
G = 2.2                          # the ball handler comes off it
ROLES = {'O1': 'Ball handler', 'O2': 'Spacer (strong corner)', 'O3': 'Spacer (weak corner)', 'O4': 'Spacer (wing)',
         'O5': 'Screener / roller'}
# the post-switch picture: X5 (big) on O1 at the right slot, X1 (guard) on O5 sealed on the right block.
# V2 (13 Dec 2026, owner QA C-031-1 / SYS-1): O5 seals on the OUTSIDE block (|x| >= 2.75, the FIBA restricted area ends at
# |x| = 2.45 and its lines belong to it) instead of the middle of the lane (0.3, 3.4) = offensive three seconds.
POST = {'o1': (2.4, 9.9), 'x5': (2.3, 8.9), 'o5': (2.75, 2.3), 'x1': (2.3, 3.15), 'o2': (6.7, 1.35), 'x2': (5.15, 2.35),
        'o3': (-6.7, 1.35), 'x3': (-4.75, 2.45), 'o4': (-5.05, 7.05), 'x4': (-3.75, 6.55)}


# a lob over a defender travels a little faster than playkit's default overhead law (0.45 + d / 10 s gave 5.5-5.9 m/s
# over 6 m: below the engine test's 6 m/s floor); chest and bounce passes are unchanged
import playkit as _pk  # noqa: E402
_flight0 = _pk.flight


def _flight(style, d):
    if style == 'overhead':
        return r3(0.3 + d / 10.0)
    return _flight0(style, d)


_pk.flight = _flight


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class SWPlay(STPlay):
    def __init__(self, pid, title, off=None, de=None, roles=None, mirror=False, post_switch=None):
        r = dict(ROLES)
        r.update(roles or {})
        align = {'name': 'high', 'ball': 'O1', 'off': dict(off or HIGH_OFF)}
        super().__init__(pid, title, align, roles=r, d0=dict(de or HIGH_DEF))
        self.concept = 'e2a-learn-switch'
        self.mirror = mirror
        self.switches = []
        if post_switch is not None:
            self.post_switch(**post_switch)

    # ------------------------------------------------------------------------------------------------ set-ups
    def place(self, pid, pt):
        mv = self.m[pid]
        mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
        mv.pos, mv.t = tuple(pt), 0.0

    def post_switch(self, ball='O1', **kw):
        """start in the picture after a switch (X5 on O1, X1 on O5); keyword o1..o5 / x1..x5 move a player"""
        P = dict(POST)
        P.update(kw)
        for k, pt in P.items():
            self.place(k.upper(), pt)
        self.holder = ball
        self.guard('X5', 'O1', 0.0)
        self.guard('X1', 'O5', 0.0)
        self.switches.append({'t': 0.0, 'pair': ['X1', 'X5'], 'kind': 'post-switch start'})
        return self

    def pnr_switch(self, roll=None, x1=None, sink=True, x1_t=None):
        """HIGH ball screen and a clean switch (learn/lib/pnr.py coverage 'switch', good option): X5 calls it, steps up
        flat and takes the ball; X1 is hit by the screen and stays attached to the roller; the weak side sinks.
        Returns the time O1 is contained (end of his dribble)."""
        self.lmove('O5', 0.25, [SCREEN], 'jog', dur=T_SET - 0.25, tag='to screen')
        self.dribble('O1', 0.0, G - 0.05, [(-0.47, 9.6)], 'walk')
        self.lmove('X5', 0.35, [(1.25, 8.05)], 'run', dur=r3(T_SET + 0.1 - 0.35), tag='switch position')
        self.screen('O5', 'X1', T_SET, G + 0.35, contact=G, kind='ball', label='screen')
        self.act('X5', {'type': 'call', 'from': 1.2, 'to': 1.9, 'face': 'X1'})
        self.mark('call', 1.2)
        self.mark('set', T_SET)
        self.mark('go', G)
        self.lmove('X5', G - 0.05, [(1.65, 9.05)], 'shuffle', tag='switch: takes the ball')
        self.guard('X5', 'O1', G)
        self.guard('X1', 'O5', G)
        self.mark('switch', G)
        self.switches.append({'t': r3(G), 'pair': ['X1', 'X5'], 'kind': 'ball-screen switch'})
        end = self.dribble('O1', G, G + 1.5, [(0.55, 9.85), (1.45, 10.15), (2.4, 10.0)], 'jog', mark='contained')
        self.lmove('X5', self.m['X5'].t + 0.05, [(2.35, 9.1)], 'shuffle', tag='stays in front')
        self.lmove('O5', G + 0.4, roll or [(0.3, 7.2), (0.2, 5.0), (0.05, 3.3)], 'run', tag='roll')
        self.roll('O5', G + 0.4, G + 1.8)
        self.mark('roll', G + 0.4)
        self.lmove('X1', x1_t or G + 0.4, x1 or [(-0.45, 7.35), (-0.55, 5.2), (-0.6, 3.45)], 'run', tag='attached to the roller')
        if sink:
            self.lmove('X3', G + 0.4, [(-2.2, 2.85)], 'run', tag='low man sinks')
            self.lmove('X4', G + 0.45, [(-2.75, 6.0)], 'shuffle', tag='help')
            self.lmove('X2', G + 0.5, [(4.75, 2.6)], 'adjust', tag='help')
        self.mark('mismatch', G + 1.2)
        return end

    # ------------------------------------------------------------------------------------------------ ball
    def steal(self, a, x, t0, style='chest', fl=None, mark='steal', **kw):
        """a pass from attacker a intercepted by defender x (the defender catches it)"""
        c = self.pass_(a, x, t0, style=style, fl=fl, mark=mark, **kw)
        self.ball[-1]['intercept'] = True
        return c

    # ------------------------------------------------------------------------------------------------ output
    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['switch'] = {'switches': self.switches, 'mirror': self.mirror}
        d['source'] = 'E2A Learn original teaching play (learn/lib/switchkit.py on stagger/offball/spacing/mankit/playkit); man-to-man switching defence, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/switchkit.py (switching defence).'] + d.get('notes', [])[1:]
        return d

    def write(self, out_dir=None):
        """as stagger.write (smoothing, exact layup track, ball rules); a mirrored play has every engine x negated BEFORE
        the ball rules (hands and crossovers are decided on the mirrored geometry)"""
        from playkit import ball_rules, SECURE_CATCH, PLAYS_DIR
        from helpkit import smooth_tracks
        import json
        d = self.to_dict()
        raw = {k: [list(w) for w in v] for k, v in d['tracks'].items()}
        smooth_tracks(d)
        for e in d['ball']:
            if e['type'] == 'layup':
                pid, tb = e['player'], e['t0'] - 0.55
                d['tracks'][pid] = [w for w in d['tracks'][pid] if w[0] < tb - 0.06] + [w for w in raw[pid] if w[0] >= tb]
        if self.mirror:
            for k, tr in d['tracks'].items():
                d['tracks'][k] = [[w[0], R4(-w[1]) + 0.0, w[2]] for w in tr]
            for e in d['ball']:
                if 'hitLat' in e:
                    e['hitLat'] = -e['hitLat']
                if 'hand' in e:
                    e['hand'] = -e['hand']
            d['coords']['mirrored'] = True
        ball_rules(d, getattr(self, 'secure_catch', SECURE_CATCH))
        json.dump(d, open(os.path.join(out_dir or PLAYS_DIR, self.pid + '.json'), 'w'), indent=1)
        return d
