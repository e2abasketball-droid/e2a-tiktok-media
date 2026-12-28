#!/usr/bin/env python3
"""E2A LEARN - BOX-AND-ONE kit (reusable, 2026-12-10, pilot E2AL-032 The Box-and-One Defense; shared with E2AL-033
How to Attack a Box-and-One and E2AL-040 Triangle-and-Two). Additive: built on learn/lib/stagger.py (STPlay: chase()
with screen bodies) -> offball -> spacing -> mankit -> playkit, so the ball rules (playkit.ball_rules), the man-to-man
validator (validate_man.py) and the audits are the same as every Learn lesson.

A HYBRID defence: CHASERS guard one attacker each, everywhere (man-to-man, chase()); the other defenders play a ZONE that
reacts to the ball with a table of settled spots (like zone32.py). `self.chasers` is generic ({'X1': 'O2'} here; a
triangle-and-two subclass passes two chasers and its own table).

ONE rotation system for the box (coach frame: sx metres right of the basket line seen from half court, y from the
baseline; right side, the left side is mirrored):
  numbering   X1 = CHASER on the target O2. Box: X2 top-left, X3 top-right, X4 low-left, X5 low-right.
  ball top    X2 / X3 split the ball at the free-throw line extended; X4 / X5 on the lane lines in front of the blocks.
  ball slot   ball-side top (X3) on the ball, far top (X2) sinks toward the middle, lows shade ball side.
  ball wing   near top (X3) closes out; far top (X2) sinks to the middle of the free-throw line (high post); near low
              (X5) takes the ball-side block; far low (X4) protects the rim.
  ball corner near low (X5) closes out; far low (X4) slides across to front the ball-side block; near top (X3) drops to
              the ball-side elbow (wing-to-post and short-corner gap); far top (X2) sinks to the middle (rim + weak board).
  short corner near low (X5) plays the ball, far low (X4) behind him inside, X3 ball-side elbow, X2 middle.
  high post   both tops pinch in on the receiver's shoulders, the lows hold the rim (the short corners are the weakness).
  other side  same table mirrored; a skip pass = far top closes out. Everybody moves while the ball is in the air.
Chaser rules: deny one pass away (deny stance), straight / sag two passes away, chase over the top on off-ball screens
(trail / hip), fight over a ball screen; he NEVER switches. The zone defender whose area the screen is in BUMPS (off-ball)
or SHOWS (ball screen) one step into the attacker's path and RECOVERS to his box spot (`bump()` / `show()`, logged in
learnMeta.box.help and checked by validate_box.py: temporary help, back on his spot within 2 s). Target catches: chaser
tight, nearest zone defender shades the gap without leaving his area; drive: gap stunt + low man steps up, then recover.
Post catch: ball-side low digs, chaser stays behind. Rebound: the zone defenders box out the nearest attacker in their
area (`boxout()`), the chaser contests and boxes out his man.

    p = BoxPlay('e2al32-wing', 'Ball to the wing', SET, key='TOP')
    c = p.pass_('O1', 'O3', 0.8)
    p.box(0.8, 'R_WING', onball='X3')
    p.chase('X1', 'O2', 0.0, c + 1.0, [(0.0, 'deny')])
    p.write()
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import Play, r3, R4, RIM, OFF, DEF  # noqa: E402
from spacing import unit  # noqa: E402
from stagger import STPlay, dist  # noqa: E402

# ------------------------------------------------------------------------------------------------ box spots
BOX_R = {
    'TOP':       {'X2': (-1.75, 7.0), 'X3': (1.75, 7.0), 'X4': (-2.15, 2.65), 'X5': (2.15, 2.65)},
    'R_SLOT':    {'X2': (-0.7, 6.6), 'X3': (1.95, 7.55), 'X4': (-1.5, 2.45), 'X5': (2.45, 2.6)},
    'R_WING':    {'X2': (0.35, 5.95), 'X3': (4.3, 6.2), 'X4': (-0.45, 2.2), 'X5': (3.0, 2.45)},
    'R_CORNER':  {'X2': (-0.4, 3.3), 'X3': (2.9, 5.1), 'X4': (2.4, 1.95), 'X5': (5.95, 1.5)},
    'R_SHORT':   {'X2': (-0.5, 3.4), 'X3': (2.75, 4.95), 'X4': (1.45, 2.05), 'X5': (3.45, 1.5)},
    'HIGH_POST': {'X2': (-1.05, 5.65), 'X3': (1.05, 5.65), 'X4': (-1.6, 2.7), 'X5': (1.6, 2.7)},
}
MIRROR_BOX = {'X2': 'X3', 'X3': 'X2', 'X4': 'X5', 'X5': 'X4', 'X1': 'X1'}
BOX = ['X2', 'X3', 'X4', 'X5']
ROLES_BOX = {'X1': 'Chaser (guards the target)', 'X2': 'Box: top left', 'X3': 'Box: top right', 'X4': 'Box: low left',
             'X5': 'Box: low right'}
# the area each box defender owns (coach frame x limits, used by validate_box: a zone defender never leaves his half)
AREA_X = {'X2': (-7.2, 1.9), 'X3': (-1.9, 7.2), 'X4': (-7.2, 3.3), 'X5': (-3.3, 7.2)}
REACT_BOX = {'X2': 0.12, 'X3': 0.12, 'X4': 0.16, 'X5': 0.16}


def box_spots(key, table=None, mirror=None):
    """settled box spots (coach frame) for a ball location key: TOP, R_/L_ SLOT, WING, CORNER, SHORT, HIGH_POST"""
    T, M = table or BOX_R, mirror or MIRROR_BOX
    if key in T:
        return dict(T[key])
    if key.startswith('L_') and ('R_' + key[2:]) in T:
        return {M[x]: (-p[0], p[1]) for x, p in T['R_' + key[2:]].items()}
    raise KeyError(key)


def mix(a, b, w):
    """spots between two box pictures (w = share of b)"""
    return {x: (a[x][0] + (b[x][0] - a[x][0]) * w, a[x][1] + (b[x][1] - a[x][1]) * w) for x in a}


def deny_spot(man, ball, d=0.95):
    """deny stance (offball.stance_spot 'deny'): on the passing line, 0.95 m from the man, 0.3 m toward the rim"""
    u = unit(man, ball)
    r = unit(man, RIM)
    return (r3(man[0] + u[0] * d + r[0] * 0.3), r3(man[1] + u[1] * d + r[1] * 0.3))


class BoxPlay(STPlay):
    """STPlay with a box (zone) + chaser(s). off: {Oi: point}; key: starting ball location for the zone; chasers:
    {Xi: Oj}; c0: chaser start points (default: deny spot on his man)."""
    TABLE, MIRROR, ZONE, REACT, ROLES, AREA = BOX_R, MIRROR_BOX, BOX, REACT_BOX, ROLES_BOX, AREA_X
    KIND = 'box-and-one'

    def __init__(self, pid, title, off, ball='O1', key='TOP', chasers=None, c0=None, roles=None, d0=None):
        self.chasers = dict(chasers or {'X1': 'O2'})
        align = {'name': self.KIND, 'ball': ball, 'off': dict(off)}
        spots = box_spots(key, self.TABLE, self.MIRROR)
        start = {}
        for x in DEF:
            if x in self.chasers:
                o = self.chasers[x]
                start[x] = (c0 or {}).get(x) or deny_spot(off[o], off[ball])
            else:
                start[x] = spots[x]
        start.update(d0 or {})
        rr = {o: 'Attacker' for o in OFF}
        for x, o in self.chasers.items():
            rr[o] = 'Target (guarded by the chaser)'
        rr.update(roles or {})
        super().__init__(pid, title, align=align, roles=rr, d0=start)
        self.concept = 'e2a-learn-boxone'
        self.man = dict(self.chasers)
        self.box_meta = {'kind': self.KIND, 'chasers': dict(self.chasers), 'zone': list(self.ZONE), 'keys': [],
                         'help': [], 'breaks': [], 'boxouts': []}
        self.box_meta['keys'].append({'t': 0.0, 'key': key})
        self.shot_ready = True

    # ------------------------------------------------------------------------------------------------ zone
    def box(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        """the zone defenders react to a pass released at t_rel (string keys resolve to the box table). Chasers never
        move with the zone."""
        spots = box_spots(key_or_spots, self.TABLE, self.MIRROR) if isinstance(key_or_spots, str) else dict(key_or_spots)
        spots = {x: p for x, p in spots.items() if x not in self.chasers}
        rc = dict(self.REACT)
        rc.update(react or {})
        zone_only = [x for x in (only or self.ZONE) if x not in self.chasers]
        for x in zone_only:   # a defender that was following (boxout / help) first comes to rest
            mv = self.m[x]
            if getattr(mv, 'followed', False):
                self.stop(x, mv.t)
        ends = Play.zone(self, t_rel, spots, catch=catch, onball=onball, only=zone_only, over=over, react=rc, kinds=kinds)
        self.zone_events[-1]['key'] = key_or_spots if isinstance(key_or_spots, str) else 'custom'
        self.box_meta['keys'].append({'t': r3(t_rel), 'key': self.zone_events[-1]['key']})
        return ends

    def spot_of(self, x, key):
        return box_spots(key, self.TABLE, self.MIRROR)[x]

    # ------------------------------------------------------------------------------------------------ temporary help
    def bump(self, x, t0, at, back, hold=0.35, kind='shuffle', what='bump', back_kind='shuffle', vmax=None, back_vmax=None):
        """zone defender x steps to `at` (into the cutter's / ball handler's path) at t0, holds `hold` s, then recovers to
        `back` (his box spot, a point or a key). Logged as temporary help (validate_box: back within 2.2 s)."""
        if isinstance(back, str):
            back = self.spot_of(x, back)
        t0 = max(t0, self.m[x].t + 0.02)
        # vmax (opt-in, E2AL-040): caps the slide's peak speed (min-jerk peak = 1.875 L / T) so the v33 rig keeps a
        # normal defensive slide instead of a diving lunge
        d1 = (lambda q: max(0.55, 1.875 * math.hypot(at[0] - q[0], at[1] - q[1]) / vmax))(self.m[x].pos) if vmax else None
        e1 = self.lmove(x, t0, [at], kind, dur=d1, tag=what)
        self.m[x].hold(e1 + hold)
        d2 = max(0.55, 1.875 * math.hypot(back[0] - at[0], back[1] - at[1]) / back_vmax) if back_vmax else None
        e2 = self.lmove(x, e1 + hold, [back], back_kind, dur=d2, tag='recovers to his spot')
        self.box_meta['help'].append({'x': x, 'what': what, 't0': r3(t0), 'at': [r3(at[0]), r3(at[1])], 't_back': r3(e2),
                                      'back': [r3(back[0]), r3(back[1])]})
        return e1, e2

    def show(self, x, t0, at, back, hold=0.3, kind='shuffle'):
        """ball screen: the screener's zone defender shows (hedges one step) and recovers"""
        return self.bump(x, t0, at, back, hold=hold, kind=kind, what='show')

    def stunt(self, x, t0, at, back, hold=0.25, kind='shuffle', vmax=None):
        """gap help on a drive: one step at the ball, then back"""
        return self.bump(x, t0, at, back, hold=hold, kind=kind, what='stunt', vmax=vmax)

    def breaks(self, t0, t1, why):
        """a taught MISTAKE window where the box rules are broken on purpose (validate_box skips the box shape there)"""
        self.box_meta['breaks'].append({'t0': r3(t0), 't1': r3(t1), 'why': why})

    def zone_boxout(self, x, o, t0, t1, dist_=0.72, kind='shuffle'):
        """a zone defender finds the nearest attacker in his area and boxes him out"""
        self.box_meta['boxouts'].append({'x': x, 'o': o, 't0': r3(t0)})
        return self.boxout(x, o, t0, t1, dist_, kind)

    # ------------------------------------------------------------------------------------------------ output
    def to_dict(self):
        d = super().to_dict()
        # test-play: a zone defence owns floor areas (zone.areas); a chaser's 'area' is his man
        areas = {x: ('man: ' + self.chasers[x]) if x in self.chasers else self.ROLES.get(x, x) for x in DEF}
        d['zone'] = {'type': self.KIND, 'side': 'defence', 'chasers': dict(self.chasers), 'areas': areas}
        d['learnMeta']['man'] = dict(self.chasers)
        d['learnMeta']['box'] = self.box_meta
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = self.ROLES.get(p['id'], p['role'])
                if p['id'] in self.chasers:
                    p['guards'] = self.chasers[p['id']]
                else:
                    p.pop('guards', None)
                    p['zone'] = True
        d['source'] = ('E2A Learn original teaching play (learn/lib/boxone.py on stagger/offball/spacing/mankit/playkit); '
                       f'{self.KIND}: chaser(s) man-to-man + zone, FIBA half court.')
        d['notes'] = [f'Generated by learn/lib/boxone.py ({self.KIND}). Coach frame: X1 chaser, X2 top-left, X3 top-right, '
                      'X4 low-left, X5 low-right.'] + d.get('notes', [])[1:]
        return d
