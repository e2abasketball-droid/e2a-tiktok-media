#!/usr/bin/env python3
"""E2A LEARN - FULL-COURT KIT (reusable, 2026-12-08, pilot E2AL-005 "The 1-2-1-1 Diamond Press"; also the base of
E2AL-006 "Breaking a 1-2-1-1 Diamond Press"). Additive: the half-court kit (playkit.py) is unchanged.

Frame = the playkit COACH frame extended to the whole FIBA court (28 m x 15 m):
    sx = metres to the RIGHT of the long axis, seen from behind the endline the offense INBOUNDS from, looking at the
         basket it attacks;  y = metres from the endline of the basket the OFFENSE ATTACKS (rim at (0, 1.575)).
    y = 14 is the centre line, y = 28 the far endline (the offense inbounds from behind it, y ~ 28.6-28.9 = out of bounds).
    Backcourt of the offense: y in (14, 28]; frontcourt: y in [0, 14). Engine frame: x = -sx, same y (court "full").
FIBA marks (both halves): free-throw line 5.8 m from each endline, restricted-area r 1.25, three-point r 6.75 (0.9 m from
the sidelines in the corners), centre circle r 1.8, throw-in lines 8.325 m from the endline the team attacks.

Plays: FCPlay (a playkit.Play) adds the full court, the throw-in from out of bounds (the inbounder may stand behind the
endline until the throw-in is released), steals/deflections, D1-D5 role names and full-court validator metadata.
Cameras: fc_cam(region, ...) on scripts/tactical_framing.fit_orbit; CAM_SIDE_* = the whole court seen from the sideline
(offense attacks towards the RIGHT of the screen), zoom helpers zone_cam(...) for one part of the floor.
"""
import math, os, sys
from playkit import Play, SPOTS, r3, R4, OFF, DEF

L_COURT, HALF_W, MID = 28.0, 7.5, 14.0
RIM_ATT = (0.0, 1.575)          # the basket the offense attacks (and the defense protects)
RIM_FAR = (0.0, 26.425)         # the basket the defense attacks (the offense just conceded there)
FT_FAR = 22.2                   # free-throw line of the far (backcourt) half
THROW_IN_LINE = 8.325           # FIBA throw-in line, frontcourt (from the attacked endline)
LOB_ZCAP, LOB_ZMEAN = 4.0, 1.75 # SYS-2 (owner 13 Dec: 4.0 m full court): highest allowed pass apex (m) / assumed mean release-catch height for the cap

# full-court reference spots (coach frame). *_BC = offense backcourt, *_FC = frontcourt
SPOTS_FC = {
    'INBOUND_R': (1.35, 28.75), 'INBOUND_L': (-1.35, 28.75),          # out of bounds behind the far endline
    'R_CORNER_BC': (5.7, 25.3), 'L_CORNER_BC': (-5.7, 25.3),          # first-catch spots (deep backcourt corners)
    'R_ELBOW_BC': (2.6, 22.4), 'L_ELBOW_BC': (-2.6, 22.4),
    'MIDDLE_BC': (0.0, 19.5), 'MIDDLE_HALF': (0.0, 15.6),
    'R_SIDELINE_BC': (6.3, 19.0), 'L_SIDELINE_BC': (-6.3, 19.0),
    'R_SIDELINE_HALF': (6.4, 15.2), 'L_SIDELINE_HALF': (-6.4, 15.2),
    'R_SIDELINE_FC': (6.3, 12.4), 'L_SIDELINE_FC': (-6.3, 12.4),      # just after crossing the centre line
    'R_WING_FC': (5.2, 8.6), 'L_WING_FC': (-5.2, 8.6), 'TOP_FC': (0.0, 9.6),
    **SPOTS,
}
SPOTS.update({k: v for k, v in SPOTS_FC.items() if k not in SPOTS})   # so playkit.move('...') understands the names

# trapping areas (coach frame ellipses: centre, rx (across), ry (along), label) - Chapter 5 of E2AL-005
TRAP_AREAS = {
    'corner_r': ((5.6, 25.8), 1.9, 2.0, 'DEEP CORNER'), 'corner_l': ((-5.6, 25.8), 1.9, 2.0, 'DEEP CORNER'),
    'sideline_r': ((6.0, 20.0), 1.5, 2.6, 'SIDELINE'), 'sideline_l': ((-6.0, 20.0), 1.5, 2.6, 'SIDELINE'),
    'half_r': ((6.0, 15.4), 1.5, 1.6, 'SIDELINE · HALF COURT'), 'half_l': ((-6.0, 15.4), 1.5, 1.6, 'SIDELINE · HALF COURT'),
    'fc_r': ((6.0, 12.2), 1.5, 1.6, 'AFTER CROSSING'), 'fc_l': ((-6.0, 12.2), 1.5, 1.6, 'AFTER CROSSING'),
}
ROLE_D = {'X1': 'D1 inbound defender', 'X2': 'D2 right wing', 'X3': 'D3 left wing', 'X4': 'D4 middle interceptor', 'X5': 'D5 safety'}
LABEL = {'X1': 'D1', 'X2': 'D2', 'X3': 'D3', 'X4': 'D4', 'X5': 'D5', 'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5'}


def mirror(p):
    return (-p[0], p[1])


class FCPlay(Play):
    """playkit.Play on the whole FIBA court. Extra: throw-in from out of bounds, steal/deflection, D1-D5 roles."""

    def __init__(self, pid, title, concept='e2a-learn-fullcourt'):
        super().__init__(pid, title, concept=concept)
        self.oob = []            # [{'player', 'to'}]: allowed behind the endline until 'to' (the throw-in)
        self.events = []         # [{'type': 'trap'|'steal'|'deflection'|'violation'|'foul'|'cross', 't', ...}]
        self.flags = {}          # teaching flags read by the validator ('mistake': 'trap-early', ...)

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """lenient start (like pnr.PnRPlay): a reaction that overlaps the previous move starts when it ends (+0.02 s)"""
        t0 = max(t0, self.m[pid].t + 0.02) if t0 < self.m[pid].t else t0
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def inbound(self, inb, rec, t0, style='chest', step_in=None, **kw):
        """throw-in from behind the endline: inbounder `inb` (out of bounds) passes to `rec`; afterwards the inbounder
        may step in (step_in = court spot, walks in after the release)"""
        c = self.pass_(inb, rec, t0, style=style, **kw)
        self.oob = [o for o in self.oob if o['player'] != inb]
        self.oob.append({'player': inb, 'to': r3(t0 + 0.25)})
        self.events.append({'type': 'throw-in', 't': r3(t0), 'from': inb, 'to': rec})
        self.mark('inbound', t0)
        self.mark('inbound_c', c)
        if step_in:
            self.oob[-1]['to'] = r3(self.move(inb, t0 + 0.35, [step_in], 'jog', tag='step in'))
        return c

    def start(self, off, deff, ball='O1'):
        super().start(off, deff, ball)
        # an attacker starting behind the far endline is the inbounder: out of bounds allowed until the throw-in
        for k in off:
            if self.m[k].pos[1] > L_COURT:
                self.oob.append({'player': k, 'to': 999.0})
        return self

    def steal(self, a, x, t0, style='chest', fl=None, mark='steal', over_trap=None, **kw):
        """a pass from attacker `a` intercepted by defender `x` (the ball is caught by the defender)"""
        c = self.pass_(a, x, t0, style=style, fl=fl, mark=mark, **kw)
        self.ball[-1]['intercept'] = True
        if over_trap:  # the trappers the pass leaves from (lane check skips them for 0.45 s, as lob())
            self.ball[-1]['overTrap'] = list(over_trap)
        self.events.append({'type': 'steal', 't': r3(t0), 'catch': c, 'by': x, 'from': a})
        return c

    def lob(self, a, b, t0, arc=3.8, over_trap=None, lead=False, mark=None, speed=9.0):
        """overhead pass with a realistic flight (~speed m/s horizontally); over_trap = the trappers it is lobbed over"""
        import math as _m
        pa, pb = self.pos(a, t0), self.pos(b, t0 + 0.9)
        d = _m.hypot(pa[0] - pb[0], pa[1] - pb[1])
        fl = max(0.6, 0.2 + d / speed)
        # SYS-2 (2026-12-13, E2AL-005 V4 audit: 7.4 m long pass): the v33 ball flies a GRAVITY arc, apex ~ mean(z0, z1)
        # + g fl^2 / 8, so a long slow lob went far too high. Cap the flight so the apex stays <= z_cap = min(arc, LOB_ZCAP = 4.0)
        # (z_mean 1.75 m, measured release/catch mean ~1.6 m; checked by learn/tools/pass_apex_audit.mts) -> long passes become fast baseball passes
        z_cap = min(arc, LOB_ZCAP)
        if not getattr(self, 'keep_catch', False):   # keep_catch (E2AL-038 V2 opt-in): Play.pass_ caps and keeps the catch time
            fl = min(fl, _m.sqrt(8 * max(0.2, z_cap - LOB_ZMEAN) / 9.81))
        c = self.pass_(a, b, t0, style='overhead', arc=z_cap, fl=r3(max(0.6, fl)), lead=lead, mark=mark)
        if over_trap:
            self.ball[-1]['overTrap'] = list(over_trap)
        return c

    def pass_(self, a, b, t0, *args, **kw):
        """a pass out of a trap ends that trap at the release (the trappers rotate from there)"""
        for e in self.events:
            if e['type'] == 'trap' and e['ball'] == a and e['t'] <= t0 < e['until']:
                e['until'] = r3(t0)
        return super().pass_(a, b, t0, *args, **kw)

    def event(self, type_, t, **kw):
        self.events.append({'type': type_, 't': r3(t), **kw})

    def trap(self, t, ball, d1, d2, until=None, settle=0.6):
        """mark a trap on the ball handler (validator: legal distance, no gap, support behind it)"""
        self.events.append({'type': 'trap', 't': r3(t), 'until': r3(until if until else t + 1.2), 'ball': ball, 'by': [d1, d2], 'settle': settle})
        self.mark('trap' if 'trap' not in self.marks else 'trap2', t)

    def to_dict(self):
        d = super().to_dict()
        d.pop('zone', None)
        d['court'] = 'full'
        d['farBasket'] = True
        d['source'] = 'E2A Learn original teaching play (learn/lib/fullcourt.py on playkit.py); FIBA full court.'
        for p in d['players']:
            if p['id'] in ROLE_D:
                p['role'] = ROLE_D[p['id']]
        d['coords'] = {'coach_to_engine': 'x = -sx, y = y', 'basket': [0, 1.575], 'far_basket': [0, 26.425], 'court': 'full'}
        ti = [e for e in self.events if e['type'] == 'throw-in']
        if ti:
            # engine/test-play.mts throw-in contract (far endline): thrower out until the release, 5 s (FIBA art. 17)
            d['inbound'] = {'player': ti[0]['from'], 'release': ti[0]['t'], 'limit': 5, 'margin': 0.5, 'far': True}
        elif any(o['to'] > 900 for o in self.oob):
            # formation-only play (the throw-in is never released inside it): thrower out of bounds the whole play
            d['inbound'] = {'player': [o for o in self.oob if o['to'] > 900][0]['player'], 'release': d['duration'], 'limit': 999, 'margin': 0, 'far': True, 'formation': True}
        d['learnMeta'].update({'oob': self.oob, 'events': self.events, 'flags': self.flags, 'labels': LABEL})
        return d


def hold_all(p, t):
    for k in p.m:
        p.m[k].hold(t)


# ------------------------------------------------------------------------------------------------------------ cameras
_T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(_T, 'scripts'))


def _fit():
    from tactical_framing import fit_orbit
    return fit_orbit


def box(sx0, sx1, y0, y1, h=2.0):
    """coach-frame rectangle -> engine points (x = -sx)"""
    return [(-x, y, z) for x in (sx0, sx1) for y in (y0, y1) for z in (0.0, h)]


SIDE_YAW = 90      # camera on the sideline (coach frame: the viewer's LEFT sideline); verified with stills in E2AL-005


def fc_cam(region, yaw=SIDE_YAW, pitch=52, fov=34, aspect=16 / 9, safe=(0.03, 0.03, 0.12, 0.09), dmax=70):
    return {'type': 'orbit', **_fit()(box(*region), yaw, pitch, fov, aspect, safe=safe, dmax=dmax, dmin=4.0)}


FULL = (-7.6, 7.6, -0.3, 29.0)
