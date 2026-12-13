#!/usr/bin/env python3
"""E2A LEARN - ELEVATOR SCREEN KIT (reusable, 2026-12-10, pilot E2AL-037 The Elevator Screen).

Two screeners stand side by side with a gap between them (the "doors"). The shooter runs up through the gap; as soon as
his hips are through, the screeners take ONE short step together and are STILL before the trailing defender arrives:
the doors are closed and the defender has to go round the whole wall. Built on learn/lib/stagger.py (chase(): screeners
are solid bodies for the defender, contact recorded, bump) -> offball -> spacing -> mankit -> playkit, so the shared ball
rules, validate_man.py and every audit apply unchanged.

FIBA Art. 33.7 (screening) is the law of the kit:
  * legal screen = the screener is stationary (inside his cylinder) with both feet on the floor when contact occurs;
  * against a MOVING opponent, time and distance apply: he must be able to stop or change direction, the distance is
    never less than 1 and never more than 2 normal steps.
  -> close_doors() records, for every closing, the time both screeners are still again and the distance of the chasing
     defender to the wall at that moment ('td'): >= TD_MIN (2 normal steps, 1.6 m) is legal, less is the moving / late
     screen that the lesson shows as a mistake. learn/lib/validate_elevator.py checks it.

Coach frame: sx metres to the right of the basket line seen from half court, y from the baseline, rim (0, 1.575).
Left-side elevator, ball at the right slot:
  O1 passer (right slot) . O2 shooter (waits on the left block, outside the lane;
  steps under the rim only for the sell: offensive three seconds, FIBA art. 26) . O4 inside door . O5 outside door . O3 weak-side corner.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import R4, r3, mj, MJ_PEAK  # noqa: E402
from stagger import STPlay, dist  # noqa: E402

GAP_Y = 6.55                                  # the doors: just above the free-throw line extended, inside the arc
DOOR_IN, DOOR_OUT = (-2.15, GAP_Y), (-3.85, GAP_Y)     # OPEN: 1.70 m centre to centre (about 1.2 m of free gap)
GAP = (-3.0, GAP_Y)
CLOSE_SPACING = 0.92                          # CLOSED: shoulder to shoulder
SLOT = (-3.2, 8.4)                            # the shooter's catch: left slot, outside the arc (7.5 m from the rim)
TOP_R = (1.35, 8.85)
UNDER = (-1.0, 1.25)                          # under the rim: the shooter only steps in here for the sell (FIBA art. 26)
START = (-2.85, 1.25)                         # V2 (QA S-3SEC): the shooter WAITS outside the lane, left baseline block
WEAK_C = (6.65, 1.35)
TD_MIN = 1.6                                  # 2 normal steps: the time-and-distance minimum against a running defender
ELEVATOR = {'name': 'elevator (left side)', 'ball': 'O1',
            'off': {'O1': TOP_R, 'O2': START, 'O3': WEAK_C, 'O4': DOOR_IN, 'O5': DOOR_OUT}}
ROLES = {'O1': 'Passer', 'O2': 'Shooter', 'O3': 'Spacing player (weak-side corner)', 'O4': 'Screener (inside door)',
         'O5': 'Screener (outside door)'}
DEF0 = {'X1': (0.9, 8.0), 'X2': (-2.2, 1.7), 'X3': (4.4, 2.8), 'X4': (-1.55, 5.75), 'X5': (-4.75, 5.35)}


class ELPlay(STPlay):
    def __init__(self, pid, title, align=ELEVATOR, roles=None, d0=None):
        r = dict(ROLES)
        r.update(roles or {})
        d = dict(DEF0)
        d.update(d0 or {})
        super().__init__(pid, title, align, roles=r, d0=d)
        self.concept = 'e2a-learn-elevator'
        self.elevator = {'closings': [], 'td_min': TD_MIN}
        self.taught = []

    def teach(self, x, t0, t1, why):
        """declare a defender the lesson shows beaten / helping off his man (validate_man: 'defence active' exemption)"""
        self.taught.append({'x': x, 't0': r3(t0), 't1': r3(t1), 'why': why})

    def door_spots(self, gap=GAP, spacing=None):
        sp = spacing or (DOOR_IN[0] - DOOR_OUT[0])
        return (gap[0] + sp / 2, gap[1]), (gap[0] - sp / 2, gap[1])

    def close_doors(self, t0, chaser, gap=GAP, spacing=CLOSE_SPACING, dur=0.34, label='doors', legal=None):
        """both screeners take one short step toward the gap from t0 (dur s, a smooth adjust step) and are STILL from
        t0 + dur. Records the time-and-distance check against the chasing defender. Returns the time the doors are set."""
        ti, to_ = (gap[0] + spacing / 2, gap[1]), (gap[0] - spacing / 2, gap[1])
        for s, spot in (('O4', ti), ('O5', to_)):
            mv = self.m[s]
            mv.hold(t0)
            self.lmove(s, t0, [spot], 'adjust', dur=dur, tag='closes the door')
        t_set = r3(t0 + dur)
        rec = {'t0': r3(t0), 't_set': t_set, 'chaser': chaser, 'label': label}
        self.elevator['closings'].append(rec)
        self.mark(label, t0)
        self.mark(label + '_set', t_set)
        return t_set

    def td_check(self):
        """fill the distance of each chaser to the wall when the doors are set (call after the chaser's track exists)"""
        for rec in self.elevator['closings']:
            t = rec['t_set']
            px = self.pos(rec['chaser'], t)
            d = min(dist(px, self.pos('O4', t)), dist(px, self.pos('O5', t)))
            rec['dist'] = round(d, 2)
            rec['legal'] = d >= TD_MIN

    def wall_contacts(self):
        """the closed doors are ONE wall: a door screen of a closing that its chaser touches (<= 1.3 m) shares the contact
        time of the door he runs into (one bump, both screens shown as hits)"""
        for rec in self.elevator['closings']:
            evs = [ev for ev in self.stagger['screens'] if ev['screener'] in ('O4', 'O5') and abs(ev['t_set'] - rec['t_set']) < 0.2]
            hit = [ev for ev in evs if ev['contact'] is not None]
            if not hit:
                continue
            for ev in evs:
                if ev['contact'] is None and ev.get('wall', True):
                    tt = hit[0]['contact']
                    if dist(self.pos(rec['chaser'], tt), self.pos(ev['screener'], tt)) <= 1.22:
                        ev['contact'], ev['hit'], ev['target'], ev['nobump'] = tt, True, rec['chaser'], True

    def commit_screens(self):
        self.wall_contacts()
        n0 = len(self.screens)
        super().commit_screens()
        # a wall partner shares the bump of the door the chaser ran into: drop its duplicate bump action
        for ev in self.stagger['screens']:
            if ev.get('nobump'):
                acts = self.extra_act.get(ev['target'], [])
                dup = [a for a in acts if a.get('type') == 'bump' and abs(a['from'] - (ev['contact'] - 0.04)) < 1e-3]
                for a in dup[1:]:
                    acts.remove(a)

    def to_dict(self):
        self.td_check()
        d = super().to_dict()
        d['learnMeta']['elevator'] = self.elevator
        d['learnMeta']['taught'] = self.taught
        d['source'] = 'E2A Learn original teaching play (learn/lib/elevator.py on stagger/offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/elevator.py (elevator doors: legal closing, time and distance, FIBA 33.7).'] + d.get('notes', [])[1:]
        return d
