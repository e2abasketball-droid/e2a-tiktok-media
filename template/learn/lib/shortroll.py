#!/usr/bin/env python3
"""E2A LEARN - SHORT ROLL KIT (reusable, additive, 2026-12-10, pilot E2AL-034 The Short Roll).

Middle pick and roll against two-on-the-ball coverages (blitz, aggressive hedge, high / at-the-level) and what happens
BEHIND the pressure: the screener stops in the open space around the free-throw line (short roll), catches open to the
rim, and plays 4 v 3 against the low man and the two weak-side helpers while the two trappers recover.

Built on mankit.MPlay (screens with a recorded contact for validate_man, guard log, roles) and playkit motion rules.
Coach frame: sx metres RIGHT of the basket line seen from half court, y metres from the baseline, rim (0, 1.575).

Alignment SR (the screen is on X1's right hip, O1 attacks to his right):
    O1 top . O5 screener (right elbow -> screen) . O2 right (ball-side) corner . O3 left corner . O4 left dunker spot
    X1 on O1 . X5 the big . X2 ball-side corner . X3 weak-side corner helper . X4 the LOW MAN (between O4 and the rim)
Variant WING (game situation 3, extra pass): O4 starts on the left wing, the low man is then X3.

    p, c = shortroll_base('e2al34-r1', 'Read 1', cov='blitz')    # returns the play and the short-roll catch time
    p.face_rim('O5', c)                                            # catch open to the rim
    ...
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json  # noqa: E402
from playkit import r3, R4, PLAYS_DIR, ball_rules, auto_cross  # noqa: E402
from mankit import MPlay  # noqa: E402

RIM = (0.0, 1.575)
OFF0 = {'O1': (-0.35, 9.55), 'O2': (6.85, 1.3), 'O3': (-6.85, 1.3), 'O4': (-3.45, 1.0), 'O5': (2.35, 5.6)}
DEF0 = {'X1': (-0.3, 8.6), 'X2': (5.5, 2.25), 'X3': (-5.25, 2.55), 'X4': (-2.05, 2.15), 'X5': (1.75, 4.85)}
WING_O4, WING_X4 = (-5.05, 7.05), (-3.9, 6.2)
SCREEN = (0.45, 8.78)          # where O5 sets the ball screen
SPOT = (0.5, 6.35)             # the default short-roll catch spot (just above the free-throw line, right of centre)
T_SET, T_GO = 2.05, 2.2

ROLES = {'O1': 'Ball handler', 'O2': 'Ball-side corner', 'O3': 'Weak-side corner', 'O4': 'Dunker spot', 'O5': 'Screener / short roller',
         'X1': "Ball handler's defender", 'X2': 'Ball-side corner defender', 'X3': 'Weak-side helper', 'X4': 'Low man', 'X5': 'The big'}


class SRPlay(MPlay):
    def __init__(self, pid, title, cov):
        super().__init__(pid, title, concept='e2a-learn-shortroll')
        self.cov = cov
        self.shot_ready = True
        self.secure_catch = 0.3

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """lenient start: a reaction that overlaps the previous move starts when that move ends (+0.02 s)"""
        t0 = max(t0, self.m[pid].t + 0.02) if t0 < self.m[pid].t else t0
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def face_rim(self, pid, c, dur=1.0):
        """catch open to the rim (scan before the catch, chest to the basket on the catch)"""
        self.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})

    def write(self, out_dir=PLAYS_DIR):
        d = self.to_dict()
        ball_rules(d, self.secure_catch)
        if getattr(self, 'late_cross', False):
            auto_cross(d, min_run=0.3)   # the helper shows in the last bounces: cross to the hand away from him (E2AL-020)
        json.dump(d, open(os.path.join(out_dir, self.pid + '.json'), 'w'), indent=1)
        return d

    def to_dict(self):
        d = super().to_dict()
        for p in d['players']:
            p['role'] = self.roles.get(p['id'], ROLES[p['id']])
        d['source'] = 'E2A Learn original teaching play (learn/lib/shortroll.py on mankit/playkit); man-to-man pick and roll, FIBA half court.'
        d['learnMeta']['shortroll'] = {'coverage': self.cov}
        return d


def shortroll_base(pid, title, cov='blitz', lead=0.0, spot=SPOT, wing=False, pass_style='bounce', pass_at=None, x4_early=None):
    """setup + screen + two-on-the-ball coverage + short roll + the pass to the short roller.
    cov: 'blitz' (trap above the screen), 'hedge' (the big jumps out and stays too long), 'level' (the big at the level).
    lead > 0: a game-speed lead-in (O1 brings the ball up, the screener comes from the block).
    Returns (play, catch time). The trappers and the help react AFTER the return (each lesson decides)."""
    p = SRPlay(pid, title, cov)
    off, de = dict(OFF0), dict(DEF0)
    if wing:
        off['O4'], de['X4'] = WING_O4, WING_X4
        de['X3'] = (-3.3, 2.6)             # X3 is now the low man (sinks from the corner)
        p.role('X3', 'Low man')
        p.role('X4', 'Weak-side helper')
        p.role('O4', 'Weak-side wing')
    T = lead
    if lead:
        off['O1'], de['X1'] = (-1.7, 12.6), (-1.45, 11.55)
        off['O5'], de['X5'] = (2.75, 2.35), (2.0, 1.95)
    p.start(off, de)
    if lead:
        p.dribble('O1', 0.0, T, [(-1.0, 11.0), OFF0['O1']], 'jog', mark='bring')
        p.move('X1', 0.15, [(-0.75, 10.1), DEF0['X1']], 'shuffle', dur=T - 0.15, tag='pressure')
        p.move('O5', 0.4, [OFF0['O5']], 'jog', dur=T - 0.5, tag='comes up')
        p.move('X5', 0.55, [DEF0['X5']], 'jog', dur=T - 0.55, tag='with his man')
    G, S = T + T_GO, SCREEN
    p.move('O5', T + 0.25, [S], 'jog', dur=T_SET - 0.25, tag='to the screen')
    p.dribble('O1', T + 0.0, G - 0.05, [(-0.47, 9.6)], 'walk')
    p.mark('set', T + T_SET)
    p.mark('go', G)
    p.screen('O5', 'X1', T + T_SET, G + 0.5, contact=G + 0.02, kind='ball', label='screen')
    if cov == 'blitz':
        p.move('X5', T + 0.35, [(1.2, 8.05)], 'run', dur=T_SET + 0.1 - 0.35, tag='up to the screen')
        p.move('X5', G - 0.1, [(1.95, 9.55)], 'closeout', tag='trap')
        p.mark('trap0', G - 0.1)
        p.guard('X5', 'O1', G - 0.1)
        p.dribble('O1', G, G + 0.6, [(0.55, 9.85), (1.05, 10.15)], 'jog', mark='attack')
        p.move('X1', G + 0.2, [(-0.1, 9.8), (0.0, 10.95)], 'run', tag='trap')
        p.mark('trap', G + 0.6)
        for x in ('X1', 'X5'):
            p.act(x, {'type': 'blitz', 'from': r3(G + 0.6), 'to': r3(G + 1.9), 'face': 'O1'})
        # retreat dribble: stretch the trap, open the passing angle
        p.dribble('O1', p.m['O1'].t, G + 1.15, [(1.2, 10.9)], 'walk', mark='retreat')
        tp = max(pass_at or G + 1.15, p.m['O1'].t)
    elif cov == 'hedge':
        p.move('X5', T + 0.35, [(1.1, 7.95)], 'run', dur=T_SET + 0.1 - 0.35, tag='up to the screen')
        p.move('X5', G - 0.25, [(1.6, 9.8)], 'closeout', tag='hedge (too long)')
        p.mark('hedge', G - 0.25)
        p.guard('X5', 'O1', G - 0.25)
        p.dribble('O1', G, G + 1.15, [(0.55, 10.1), (0.75, 10.7)], 'jog', mark='attack')
        p.move('X1', G + 0.6, [(-0.55, 9.3), (-0.35, 9.95)], 'jog', tag='slow over the screen')
        p.act('X5', {'type': 'blitz', 'from': r3(G + 0.3), 'to': r3(G + 1.6), 'face': 'O1'})
        tp = max(pass_at or G + 1.2, p.m['O1'].t)
    else:  # level: the big at the level of the screen, X1 over the top -> two on the ball for a moment
        p.move('X5', T + 0.35, [(1.25, 8.25)], 'run', dur=T_SET + 0.1 - 0.35, tag='at the level')
        p.mark('level', T + 0.35)
        p.guard('X5', 'O1', G + 0.1)
        p.dribble('O1', G, G + 1.05, [(0.6, 9.8), (1.35, 9.7)], 'jog', mark='attack')
        p.move('X5', G + 0.1, [(1.95, 9.0)], 'shuffle', tag='at the level, contains')
        p.move('X1', G + 0.35, [(-0.45, 9.6), (0.2, 10.5), (1.55, 10.7)], 'jog', dur=1.6, tag='over the top')
        tp = max(pass_at or G + 1.1, p.m['O1'].t)
    # short roll: out of the screen, down to the open space, stop, show the hands
    p.move('O5', G + 0.45, [(spot[0] + 0.1, (S[1] + spot[1]) / 2 + 0.15), spot], 'jog', tag='short roll')
    p.mark('roll', G + 0.45)
    p.act('O5', {'type': 'catchReady', 'face': 'O1', 'from': r3(p.m['O5'].t - 0.1), 'to': r3(tp + 0.2)})
    if x4_early:
        p.move('X4', G + 0.2, [x4_early], 'run', tag='low man')
        p.guard('X4', 'O5', G + 1.4)
    if pass_style == 'overhead':
        c = p.pass_('O1', 'O5', tp, style='overhead', arc=3.0, fl=0.72, mark='p_short')
    else:
        c = p.pass_('O1', 'O5', tp, style='bounce', mark='p_short')
    if cov == 'blitz':
        p.ball[-1]['overTrap'] = ['X1', 'X5']   # pocket pass out of the trap, past the trappers' hips (test-play opt-in)
    p.mark('catch', c)
    return p, c


def recover(p, c, x5_to=None, x1_to=None, x5_kind='run', delay=0.05):
    """the two trappers sprint back after the pass beats the trap (the 4 v 3 lasts ~2 s)"""
    p.move('X5', c - 0.35 + delay, [x5_to or (1.55, 7.2)], x5_kind, tag='recovers')
    p.guard('X5', 'O5', c + 0.9)
    p.move('X1', c - 0.2 + delay, [x1_to or (-0.3, 9.6)], 'run', tag='recovers')
    p.mark('recover', c - 0.35 + delay)


def step_up(p, t, to, kind='run', x='X4', tag='low man steps up'):
    """a helper leaves his man to stop the short roller (guard log: he now guards O5)"""
    p.move(x, t, [to], kind, tag=tag)
    p.guard(x, 'O5', t)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])
