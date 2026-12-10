#!/usr/bin/env python3
"""E2A LEARN - DEFENSIVE REBOUNDING / BOX-OUT KIT (reusable, additive, 2026-12-10, pilot E2AL-052 Defensive Rebounding and
Box-Out Principles). Built on learn/lib/helpkit.py (HelpPlay = playkit.Play + man-to-man metadata) and the engine's
opt-in rebound pieces (ball event 'reb', actions boxout / crash / chin / rebjump, E2A Rebound IQ 2026-12-04).

One coherent set of rules, written once and used by every play of a rebounding lesson:
  the shot      on the release every defender FINDS the nearest threat (his man, or after a rotation the nearest attacker
                to the rim) and steps toward him; nobody turns to watch the ball first
  box-out       locate -> step into the attacker's path -> LEGAL contact (back / forearm, inside the cylinder: 0.62-0.8 m
                body-to-body) -> wide base, feet moving, hold -> release and pursue the ball. Never holding, pushing or
                displacing (the kit has a `push` mistake that moves the attacker under the rim: flagged illegal)
  the miss      the ring contact point is chosen from the side the ball comes off (miss_toward): a long miss comes off
                away from the shooter, a short one back toward him, a side miss to that side. Every rebound has its own
                spot and timing (no identical trajectories); rebound_ok() keeps the flight physical
                (0.5-1.5 s off the ring, 0.8-6.5 m/s horizontal, long rebounds of threes farther than short ones)
  securing      two hands at the apex, chin it (elbows out, legal), land on two feet, pivot to the outside, outlet to the
                guard on the sideline ahead of the ball, then run

Alignments (coach frame: sx metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575)):
  FOUR_IN   O1 top, O2 right wing, O3 left wing, O4 left corner, O5 right low post  (Xn guards On)
  FIVE_OUT  helpkit.OFF5 (O4 left corner, O5 right corner)
Defensive spots: man_spots(off, ball) = on the ball between man and rim, one pass away in the gap, two passes away in the
help line (the low helper on the rim line), a post defender three-quarter on the high/ball side.
"""
import math
from playkit import r3, RIM
from helpkit import HelpPlay, OFF5

FOUR_IN = {'O1': (0.0, 8.9), 'O2': (5.25, 6.55), 'O3': (-5.25, 6.55), 'O4': (-6.85, 1.3), 'O5': (2.15, 2.55)}
FIVE_OUT = dict(OFF5)
dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
_d = dist


def unit(a, b):
    d = dist(a, b) or 1.0
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def toward(a, b, d):
    u = unit(a, b)
    return (r3(a[0] + u[0] * d), r3(a[1] + u[1] * d))


def _seg_d(a, b, p):
    """distance from p to the segment a-b"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy or 1e-9
    f = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return dist((a[0] + vx * f, a[1] + vy * f), p)


def man_spots(off, ball):
    """man-to-man spots for a ball location (rule above)"""
    B = off[ball]
    out = {}
    for i in range(1, 6):
        o, x = off[f'O{i}'], f'X{i}'
        if f'O{i}' == ball:
            out[x] = toward(o, RIM, 0.95)
            continue
        if dist(o, RIM) < 3.3:                                   # post: three-quarter, high / ball side
            ub, ur = unit(o, B), unit(o, RIM)
            v = (ub[0] * 0.8 + ur[0] * 0.35, ub[1] * 0.8 + ur[1] * 0.35)
            n = math.hypot(*v) or 1.0
            out[x] = (r3(o[0] + v[0] / n * 0.9), r3(o[1] + v[1] / n * 0.9))
            continue
        far = dist(o, B) > 7.0                                   # two passes away -> help line
        aim = (B[0] * 0.45 + RIM[0] * 0.55, B[1] * 0.45 + RIM[1] * 0.55)
        f = 0.5 if far else 0.25
        q = (o[0] + (aim[0] - o[0]) * f, o[1] + (aim[1] - o[1]) * f)
        if far:
            q = (q[0], max(q[1], 1.6))
        out[x] = (r3(q[0]), r3(q[1]))
    return out


class RPlay(HelpPlay):
    """HelpPlay with rebounding metadata: box-outs (legal / illegal), rebounds (who, kind), outlets, threat links"""

    def __init__(self, pid, title, ball_key='R_WING'):
        super().__init__(pid, title, ball_key)
        self.concept = 'e2a-learn-rebound'
        self.boxes, self.rebs, self.threats = [], [], []

    # ------------------------------------------------------------------------------------------- the shot
    def miss_toward(self, shooter, rel, to, mag=0.17, three=None, mark='shot'):
        """missed shot whose ring contact sits on the side the ball comes off toward `to` (coach spot)"""
        p = self.pos(shooter, rel)
        dc = unit(p, RIM)                                          # shot direction (coach)
        pc = (dc[1], -dc[0])                                       # engine perp (missHit) expressed in coach frame
        u = unit(RIM, to)
        self._miss_dir = u
        hit = r3(mag * (u[0] * dc[0] + u[1] * dc[1]))
        lat = r3(mag * (u[0] * pc[0] + u[1] * pc[1]))
        t1 = self.miss(shooter, rel, hit=hit, hitLat=lat, three=three, mark=mark)
        self.ball[-1]['contested'] = True        # every lesson miss is a contested shot (test-play: no 'open' claim)
        return t1

    def crash(self, o, t, pts, kind='run', until=None, tag='crash'):
        e = self.move(o, t, pts, kind, tag=tag)
        self.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(t + 0.1), 'to': r3(until or e + 0.4)})
        return e

    def find(self, x, o, t, note='finds'):
        """x locates his threat at t (edit: threat link)"""
        self.threats.append({'t': r3(t), 'x': x, 'o': o, 'note': note})

    def box(self, x, o, t0, t1, dist=0.74, kind='shuffle', legal=True, how='legal'):
        """playkit.boxout with a path that goes AROUND the attacker (rim side) when the straight step would cross him"""
        po, px = self.m[o].pos, self.m[x].pos
        pnow = self.pos(o, t0)
        u = unit(po, RIM)
        tgt = (r3(po[0] + u[0] * dist), r3(po[1] + u[1] * dist))
        pts = [tgt]
        lim = min(0.8, dist - 0.08)              # the step itself ends `dist` from the attacker: only a CROSSING path counts
        if min(_seg_d(px, tgt, po), _seg_d(px, tgt, pnow)) < lim:
            po = pnow if _seg_d(px, tgt, pnow) < _seg_d(px, tgt, po) else po
            n = (-u[1], u[0])
            sd = 1 if (px[0] - po[0]) * n[0] + (px[1] - po[1]) * n[1] >= 0 else -1
            w = (r3(po[0] + n[0] * sd * 0.85 + u[0] * 0.35), r3(po[1] + n[1] * sd * 0.85 + u[1] * 0.35))
            pts = [w, tgt]
        t0 = r3(max(t0, self.m[x].t + 0.01))
        L = sum(_d(a, b) for a, b in zip([px] + pts, pts))
        if kind == 'run' and L < 2.6:              # short steps: min-jerk (no burst spikes)
            kind = 'shuffle' if L < 1.5 else 'jog'
        e = self.move(x, t0, pts, kind, tag='boxout')
        if o != self.man.get(x) and not any(g['x'] == x and g['o'] == o for g in self.guard_log):
            self.guard(x, o, r3(max(t0, e - 0.6)))   # new assignment after a rotation: the nearest threat
        self.act(x, {'type': 'face', 'from': r3(t0), 'to': r3(t0 + 0.3), 'face': o})
        self.act(x, {'type': 'boxout', 'from': r3(max(t0 + 0.3, e - 0.1)), 'to': r3(t1), 'face': 'rim'})
        self.boxes.append({'x': x, 'o': o, 't0': r3(t0), 'seal': r3(e), 't1': r3(t1), 'legal': legal, 'how': how})
        self.find(x, o, t0)
        return e

    def fight(self, o, x, t0, dt, lat):
        """the attacker tries to go around the seal (lat metres sideways); the defender slides with him, staying between
        him and the rim (feet moving)"""
        po, px = self.m[o].pos, self.m[x].pos
        u = unit(po, RIM)
        n = (-u[1], u[0])
        qo = (r3(po[0] + n[0] * lat), r3(po[1] + n[1] * lat))
        qx = (r3(px[0] + n[0] * lat * 0.95), r3(px[1] + n[1] * lat * 0.95))
        self.move(o, t0, [qo], 'adjust', dur=dt, tag='go around')
        self.move(x, t0 + 0.06, [qx], 'shuffle', dur=dt, tag='slide, stay sealed')
        return r3(t0 + dt + 0.06)

    def pursue(self, x, t, to, kind='adjust', tag='pursue the ball', arrive=None, vavg=3.4):
        """release the seal and go to the ball. arrive = wanted catch time: the step is timed to land there (min-jerk, average
        speed capped at vavg m/s); returns the catch time (later than `arrive` when the spot is too far)"""
        if arrive is None:
            return self.move(x, t, [to], kind, tag=tag)
        st = r3(max(t, self.m[x].t + 0.02))
        L = dist(self.m[x].pos, to)
        dur = max(arrive - 0.04 - st, L / vavg, math.sqrt(5.77 * L / 9.5), 0.3)   # min-jerk peak accel <= 9.5 m/s2
        e = self.move(x, st, [to], 'adjust' if L < 1.2 else 'jog', dur=dur, tag=tag)
        return r3(max(arrive, e + 0.04))

    def grab(self, pid, catch, H=0.42, kind='def', note=''):
        """rebound by pid at `catch` (ball off the ring at the shot's t1); physical check of the flight"""
        t0 = self.tb
        rim_pt = RIM
        q = self.pos(pid, catch)
        T = catch - t0
        d = dist(rim_pt, q)
        u = getattr(self, '_miss_dir', None)
        w = unit(RIM, q)
        cosang = (u[0] * w[0] + u[1] * w[1]) if u else 1.0
        arrive = self.m[pid].t                     # end of the rebounder's last queued move
        self.rebs.append({'player': pid, 't0': r3(t0), 't1': r3(catch), 'at': [r3(q[0]), r3(q[1])], 'd': r3(d), 'T': r3(T),
                          'kind': kind, 'note': note, 'dir_cos': round(cosang, 2), 'arrive': r3(arrive),
                          'late': bool(arrive > catch + 0.05)})
        # the rebounder looks at the RIM (not 'ball') while the ball is in flight off the ring: in the V3.3 renderer the
        # flight ends in his own hands, so a 'ball' look key there recurses (ballV33 -> motionV33 -> lookAt -> ballOf)
        self.act(pid, {'type': 'face', 'face': 'rim', 'from': r3(t0 - 0.2), 'to': r3(catch - 0.01)})
        return self.rebound(pid, catch, H=H)

    # ------------------------------------------------------------------------------------------- after the rebound
    def outlet(self, reb, to, t, spot, style='overhead', arc=2.9, mark='p_outlet', run_to=None):
        """rebounder chins, pivots to the outside and throws the outlet to `to`, who has sprinted to `spot` (sideline)"""
        self.move(to, r3(t - 1.0), [spot], 'run', tag='outlet: get wide')
        tt = r3(max(t, self.m[to].t - 0.15))
        dd = dist(self.pos(reb, tt), spot)
        c = self.pass_(reb, to, tt, style=style, arc=arc, mark=mark, min_hold=0.9, fl=round(max(0.5, dd / 9.0), 3))
        if run_to:
            self.dribble(to, r3(c + 0.2), r3(c + 2.0), run_to, kind='jog', mark='push')
        return c

    def to_dict(self):
        d = super().to_dict()
        d['source'] = 'E2A Learn original teaching play (learn/lib/rebound.py on helpkit / playkit); man-to-man defensive rebounding, FIBA half court.'
        d['learnMeta']['rebound'] = {'boxouts': self.boxes, 'rebounds': self.rebs, 'threats': self.threats}
        d['notes'] = ['Generated by learn/lib/rebound.py.'] + self.notes
        return d


def setup(pid, title, ball='O2', off=None, key='R_WING', deff=None):
    off = dict(off or FOUR_IN)
    p = RPlay(pid, title, key)
    p.start(off, deff or man_spots(off, ball), ball=ball)
    return p


def rebound_ok(rb, kind='short'):
    """physical plausibility of one rebound flight (see header)"""
    v = rb['d'] / max(1e-3, rb['T'])
    ok = 0.45 <= rb['T'] <= 1.6 and 0.6 <= v <= 6.5 and rb.get('dir_cos', 1) >= 0.8 and not rb.get('late')
    if kind == 'long':
        ok = ok and rb['d'] >= 3.2
    return ok, round(v, 2)
