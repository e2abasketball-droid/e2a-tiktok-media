#!/usr/bin/env python3
"""E2A LEARN 024 - THE MATCHUP ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

ONE variant, shared with E2AL-023 (How to Attack a Matchup Zone) through learn/lib/matchup.py: the E2A 2-3 MATCH-UP
that copies the offensive set. Coach frame (playkit): sx metres right of the basket line seen from half court, y from
the baseline, rim (0, 1.575).

THE RULES (identical in 023 and 024):
  base           2-3: X1 / X2 up top, X3 - X4 - X5 across the back line.
  match the set  vs two guards nothing changes; vs one guard (1-2-2: O1 point, O2 right wing, O3 left wing, O4 left
                 corner, O5 right block) X1 takes the point, X2 the right wing, X3 (left forward) steps up to the left
                 wing, X4 the left corner, X5 the post. Five on five, nobody left over: count and talk.
  on the ball    pressure, 1 m in front, between the ball and the rim. One pass away: on the line (gap). Two passes
                 away: sink into the paint (the zone part; the weak side protects the rim). Drive: the nearest area steps
                 in, stops the ball and recovers to his own man.
  cutters        follow the cutter to the lane line, call "YOURS!", the back line answers "GOT HIM!", only then let go;
                 go back to your area and pick up the player who fills it (the exchange). The back line owns the
                 baseline: the defender who took the cutter stays with him along the baseline.
  screens        (024) off-ball screen: no chase through the screen; the defender of the area the cutter runs into
                 takes him, the screened defender stays home on the screener (switch by area, called early). Ball
                 screen: the guard fights over the top, the screener's defender shows and recovers, no switch.
  high post      it belongs to the post defender X5: he goes with the flash (ball side, hand in the lane); X4 steps into
                 the paint for the rim. The high post is never empty, neither is the rim.
  reversal       move on the pass; the new on-ball defender closes out under control, the old ball side sinks.
  rebound        box out the man you have; the back line seals the paint, the guards take the long rebounds.

  python3 learn/episodes/E2AL-024/plays.py   -> template/tactical/plays/e2al24-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, RIM  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402
from matchup import MUPlay, SET122, AREA, ZONE23  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
SET = dict(SET122)


def _shot_ready(d):
    ev = d['ball']
    for i, e in enumerate(ev):
        if e['type'] != 'pass':
            continue
        j = i + 1
        while j < len(ev) and ev[j]['type'] == 'hold' and ev[j]['player'] == e['to'] and not ev[j].get('dribble'):
            j += 1
        if j > i + 1 and j < len(ev) and ev[j]['type'] == 'shot' and ev[j]['player'] == e['to']:
            d['actions'].setdefault(e['to'], []).append({'type': 'shotready', 'face': 'rim', 'from': r3(e['t1'] - 0.3), 'to': r3(ev[j]['t0'])})
            d['shotReady'] = True


def _at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return tr[-1][1], tr[-1][2]


def ease_out_end(d, T=0.6):
    """defenders come to rest at the end of the play: over the last T s the velocity decays linearly to zero (no stop
    from running speed on the last frame)"""
    END = d['duration']
    for k, tr in d['tracks'].items():
        if not k.startswith('X'):
            continue
        t0 = END - T
        i0 = max(i for i, w in enumerate(tr) if w[0] <= t0)
        a, b = tr[max(0, i0 - 1)], tr[i0]
        dtt = max(1e-6, b[0] - a[0])
        v = ((b[1] - a[1]) / dtt, (b[2] - a[2]) / dtt)
        x0 = (b[1], b[2])
        out = tr[:i0 + 1]
        n = int(round((END - b[0]) / 0.04))
        for j in range(1, n + 1):
            t = b[0] + (END - b[0]) * j / n
            sx = t - b[0]
            Tt = END - b[0]
            f = sx - sx * sx / (2 * Tt)
            out.append([round(t, 3), round(x0[0] + v[0] * f, 4), round(x0[1] + v[1] * f, 4)])
        d['tracks'][k] = out


def reg(p, end=None, mistake=False, amax=7.5, **meta):
    p.finish(end=end)
    p.simulate(amax=amax, settle=0.9)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': p.calls, 'mistake': mistake,
                  'exchanges': p.exchanges, **meta}
    d = p.to_dict()
    d['learnMeta']['mistake'] = mistake
    raw = {k: [list(w) for w in v] for k, v in d['tracks'].items()}
    smooth_tracks(d, win=0.24, keep=[k for k in d['tracks'] if k.startswith('O')])   # defenders only (avoidance pushes)
    for k in d['tracks']:
        if k.startswith('X'):   # the opening 0.4 s stays raw (smoothing an edge made a start kick)
            sm_ = d['tracks'][k]
            out = []
            for w in sm_:
                t = w[0]
                u = min(1.0, max(0.0, (t - 0.3) / 0.6))
                r = _at(raw[k], t)
                out.append([t, round(r[0] + (w[1] - r[0]) * u, 4), round(r[1] + (w[2] - r[1]) * u, 4)])
            d['tracks'][k] = out
    ease_out_end(d)
    ball_rules(d)
    _shot_ready(d)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def new(pid, title, ball='O1', off=None, defence='matchup', start=None):
    p = MUPlay('e2al24-' + pid, 'E2AL-024 ' + title, defence=defence)
    p.secure_catch = 0.3
    p.avoid = 0.85
    p.paint_sink = True
    p.min_off_default = True       # off the ball, never closer than 1 m to his man (kit opt-in)
    p.onball_gap = 1.1
    p.avoid_team = 1.1
    off = off or SET
    st = start or {x: _matched_start(x, off, ball) for x in AREA}
    p.start(off, st, ball=ball)
    return p


def _matched_start(x, off, ball):
    o = off['O' + x[1]]
    b = off[ball]
    vx, vy = RIM[0] - o[0], RIM[1] - o[1]
    L = math.hypot(vx, vy)
    if 'O' + x[1] == ball:
        return (o[0] + vx / L * 0.95, o[1] + vy / L * 0.95)
    return (o[0] + vx / L * 1.4 + (b[0] - o[0]) * 0.15, o[1] + vy / L * 1.4 + (b[1] - o[1]) * 0.15)


# ============================================================================== CH6/7 cutters: follow, hand off, go back
CUT_PATH = [(-3.6, 5.6), (-1.6, 3.3), (0.6, 2.35), (3.4, 1.35), (6.75, 1.35)]
# mistakes that end in a layup: the cutter goes straight to the rim (the finish continues his run, no sharp turn)
BASKET_PATH = [(-3.6, 5.6), (-2.5, 4.3), (-1.5, 3.2), (-0.7, 2.3)]


def cut(mode='good'):
    """O3 (left wing) passes to O1 and cuts through the lane to the right corner; O4 lifts from the left corner to fill the
    left wing. good: X3 follows to the lane line, YOURS / GOT HIM, X4 takes the cutter along the baseline, X3 back to his
    area picks up O4. nocall: nobody calls, both let him go -> layup. double: X3 keeps following and X4 takes him too ->
    O4 open at the wing. late: X3 lets go in the middle of the paint, X4 late -> layup. zone / man: comparison (ch2)."""
    defence = {'zone': 'zone', 'man': 'man'}.get(mode, 'matchup')
    p = new('cut-' + mode, f'cutter exchange ({mode})', ball='O3', defence=defence)
    if mode == 'zone':
        p.zone_all(0.0)
    else:
        p.match(0.0)
    t = 0.9
    c = p.pass_('O3', 'O1', t, mark='p_entry')
    straight = mode in ('nocall', 'late')
    tc = p.move('O3', t + 0.02, BASKET_PATH if straight else CUT_PATH, 'cut', vmax=3.3 if straight else 4.0, tag='basket cut')
    p.mark('cut', t)
    # the cutter crosses the lane line (x = -2.45)
    tl = next(w[0] for w in p.m['O3'].wp if w[1] > -2.45)
    p.mark('lane', tl)
    p.move('O4', r3(tl - 0.3), [(-6.0, 3.6), (-5.0, 6.9)], 'jog', tag='lift / fill')
    tf = p.m['O4'].t
    p.mark('fill', tf)
    # the post clears the cutter's lane: he steps up to the right elbow (X5 goes with him, his man)
    p.move('O5', r3(t + 0.5), [(2.85, 3.6), (2.0, 5.35)], 'jog', tag='post steps up')
    if mode in ('good', 'nocall', 'double', 'late', 'man', 'zone'):
        # the post goes back down to the block once the cutter has gone by (no empty low side)
        tpb = next(w[0] for w in p.m['O3'].wp if w[1] > 3.4) if not straight else r3(tl + 2.6)
        p.move('O5', r3(tpb + 0.1), [(2.75, 2.6)], 'jog', tag='back to the block')
    if mode == 'good':
        p.handoff(tl, 'O3', 'X3', 'X4', back_to='O4', t_pick=r3(tl + 0.7))
        p.call(tl + 0.15, 'X4', 'GOT HIM!')
        tb = r3(max(c + 1.4, tc + 0.3))
        c2 = p.pass_('O1', 'O2', tb, mark='p_rev')
        tb2 = r3(c2 + 1.3)
        c3 = p.pass_('O2', 'O3', tb2, mark='p_corner')
        return reg(p, end=c3 + 1.6)
    if mode == 'man':
        tb = r3(max(c + 1.4, tc + 0.3))
        c2 = p.pass_('O1', 'O2', tb, mark='p_rev')
        return reg(p, end=c2 + 1.4)
    if mode == 'zone':
        tb = r3(max(c + 1.4, tc + 0.3))
        c2 = p.pass_('O1', 'O2', tb, mark='p_rev')
        return reg(p, end=c2 + 1.4)
    if mode == 'nocall':
        p.assign(tl, 'X3', AREA['X3'], 'spot')
        p.assign(r3(tl + 0.7), 'X3', 'O4')
        # X4 stays with O4 (lifting) instead of taking the cutter: both let him go
        tk = next(w[0] for w in p.m['O3'].wp if w[2] < 3.6)
        tp = r3(max(c + 1.0, tk - 0.6))
        c2 = p.pass_('O1', 'O3', tp, lead=True, mark='p_layup')
        p.claim(type='open', player='O3', at='p_layup_c', min=1.3, says='nobody called it: the cutter is open')
        p.layup('O3', c2, finish=(-0.35, 1.45))
        return reg(p, mistake=True)
    if mode == 'double':
        p.assign(tl, 'X4', 'O3')          # X4 takes him...
        p.tune['X3'] = p.tune['X4'] = {'no_sink': True, 'a2': 0.1, 'b2': 0.6}
        # ...and X3 keeps following him too: O4 fills the wing alone
        tp = r3(tf + 0.5)   # he has arrived and turned to the rim (the rig turns the hips at a human rate)
        c2 = p.pass_('O1', 'O4', tp, mark='p_open')
        p.claim(type='open', player='O4', at='p_open_c', min=3.0, says='two defenders on the cutter: the filler is open')
        p.shot('O4', r3(c2 + 0.6), three=True)
        return reg(p, mistake=True)
    if mode == 'late':
        # X3 follows into the middle of the paint, lets go there; X4 stays with O4 too long and reacts late
        tm = next(w[0] for w in p.m['O3'].wp if w[2] < 3.6)
        p.mark('letgo', tm)
        p.assign(tm, 'X3', AREA['X3'], 'spot')
        p.assign(r3(tm + 0.7), 'X3', 'O4')
        p.assign(r3(tm + 0.55), 'X4', 'O3')        # X4 stayed with the filler too long: late
        p.avoid_team = 0.92
        p.exchanges.append({'t': r3(tm), 'cutter': 'O3', 'from': 'X3', 'to': 'X4', 'returns': 'O4', 'late': True})
        tk = next(w[0] for w in p.m['O3'].wp if w[2] < 3.0)
        tp = r3(max(c + 1.0, tk - 0.6))
        c2 = p.pass_('O1', 'O3', tp, style='bounce', lead=True, mark='p_layup')
        p.claim(type='open', player='O3', at='p_layup_c', min=1.3, says='the exchange in the middle of the paint: layup')
        p.layup('O3', c2, finish=(-0.35, 1.45))
        g_ = p.marks['gather']
        p.force('X4', g_, 99, lerp_path([(g_, p.rule_pos('X4', g_)), (g_ + 0.7, (0.15, 2.55))]))   # arrives late: contests from behind, no collision
        return reg(p, mistake=True)




def tw(a, b, d):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(vx, vy) or 1.0
    return (a[0] + vx / L * d, a[1] + vy / L * d)


def lerp_path(keys):
    """[(t, (x, y))] -> f(t) piecewise smoothstep (for forces)"""
    def f(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (ta, a), (tb, b) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                u = (t - ta) / (tb - ta)
                u = u * u * (3 - 2 * u)
                return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        return keys[-1][1]
    return f


# ============================================================================== CH3/4 formation and matching the set
def form():
    """the defence waits in its 2-3 while the point guard brings the ball up; the 1-2-2 is set: the 2-3 copies it
    (X1 point, X2 right wing, X3 steps up to the left wing, X4 left corner, X5 post)."""
    off = dict(SET)
    off['O1'] = (0.0, 11.2)
    p = new('form', 'the 2-3 copies a 1-2-2 (match the set)', off=off, start=dict(ZONE23))
    p.zone_all(0.0)
    p.dribble('O1', 0.3, 2.0, [(0.0, 8.9)], kind='jog', mark='arrive')
    tm = 1.5
    p.match(tm)
    p.mark('match', tm)
    p.call(tm, 'X1', 'BALL!')
    p.call(tm + 0.3, 'X3', 'GOT THREE!')
    p.call(tm + 0.5, 'X4', 'CORNER!')
    p.hold_to(4.6)
    c = p.pass_('O1', 'O2', 4.6, mark='p_wing')
    return reg(p, end=c + 1.8)


def twog():
    """two guards: X1 / X2 take the guards, the back line stays a two-three (X3 left, X4 middle post, X5 right)."""
    off = {'O1': (-2.45, 8.4), 'O2': (2.45, 8.4), 'O3': (-5.9, 3.0), 'O4': (5.9, 3.0), 'O5': (0.0, 6.05)}   # V2 (SYS-1): high post on the FT line, outside the lane (was (-0.9, 4.3): 7.9 s inside)
    st = {'X1': (-1.9, 7.1), 'X2': (1.9, 7.1), 'X3': (-3.6, 2.7), 'X4': (-0.3, 3.2), 'X5': (3.6, 2.7)}
    p = new('twog', 'two guards: the 2-3 stays a 2-3', off=off, start=st)
    p.paint_sink = False
    # V2: O5 now stands on the FT line, so X4 (middle of the back line) sags 1.6 m under him toward the rim: he still
    # takes the high post, and the rim stays protected (<= 3.4 m)
    p.tune['X4'] = {'min_off': 1.0, 'b1': 1.6}
    p.match(0.0, {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O5', 'X5': 'O4'})
    c = p.pass_('O1', 'O2', 1.4, mark='p_guard')
    c2 = p.pass_('O2', 'O4', r3(c + 1.3), mark='p_wing')
    c3 = p.pass_('O4', 'O2', r3(c2 + 1.4), mark='p_back')
    return reg(p, end=c3 + 1.4)


# ============================================================================== CH5 individual + zonal, the drive
def rules():
    """O1 -> O2: X2 pressures, X1 and X5 one pass away (on the line), X3 and X4 two passes away sink into the paint.
    O2 drives middle: X5 (nearest area) steps in and stops the ball, O2 kicks it back to O1, X5 recovers to O5."""
    p = new('rules', 'on the ball, one pass away, two passes away; the drive', ball='O1')
    p.tune['X5'] = {'cap': 2.3}
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    p.mark('settled', r3(c + 1.2))
    td = r3(c + 2.6)
    p.mark('drive', td)
    end = p.dribble('O2', td, r3(td + 1.25), [(3.75, 5.9), (3.05, 5.0)], kind='run', mark='drive')
    # X5 (the paint is his area) steps in front of the driver, then recovers to the post
    stop = (2.35, 4.35)
    p.no_avoid = {'X5': (td + 0.25, end + 2.2)}       # his help spot is scripted clear of the driver (0.95 m)
    # X2 is beaten by the first step: he trails on the driver's high hip (that is why X5 has to step in)
    p.force('X2', r3(td + 0.15), r3(end + 0.9), lambda t: (lambda o: (o[0] + 0.5, o[1] + 0.72))(p.m['O2'].at(max(td, t - 0.12))))
    p.force('X5', r3(td + 0.25), r3(end + 2.2), lerp_path([(td + 0.25, p.m['X5'].at(td)), (end - 0.1, stop), (end + 0.75, stop), (end + 2.2, (2.55, 3.05))]))
    p.mark('help', r3(end - 0.1))
    p.call(td + 0.3, 'X5', 'HELP!')
    # O1 backfills behind the drive (the kick-out lane stays clear of X1, who follows him)
    p.move('O1', r3(td + 0.2), [(1.7, 8.3)], 'jog', tag='backfill')
    tk = r3(end + 0.55)
    c2 = p.pass_('O2', 'O1', tk, mark='p_kick')
    # X1 stunts at the drive from the middle (one pass away, in the gap, off the kick-out lane), then closes out
    p.force('X1', r3(td + 0.2), r3(c2 - 0.15), lerp_path([(td + 0.2, p.rule_pos('X1', td + 0.2)), (end, (0.4, 7.4)), (c2 - 0.15, (0.55, 7.45))]))
    p.move('O2', r3(tk + 0.15), [(4.7, 6.6)], 'jog', tag='back out to the wing')
    p.mark('recover', tk)
    return reg(p, end=c2 + 2.2, amax=6.0)


# ============================================================================== CH8 screens
def screen(mode='good'):
    """ball on the left (O1 -> O3). Away from the ball O5 steps up and screens X2; O2 runs off it to the right corner.
    good: switch by area, called early: X5 takes O2 in the corner, X2 stays on the screener. late (no communication):
    X2 chases into the screen and is stuck, X5 stays with O5: O2 open in the corner (O3 -> O1 -> O2, three)."""
    p = new('screen-' + mode, f'screen away, switch by area ({mode})', ball='O1')
    p.match(0.0)
    p.tune['X1'] = dict(p.tune.get('X1', {}), onball=1.45)   # the swing pass to the corner goes over X1's outside shoulder
    c = p.pass_('O1', 'O3', 0.7, mark='p_left')
    ts = r3(c + 0.2)
    p.move('O5', ts, [(3.9, 3.9), (4.35, 5.25)], 'jog', tag='screen away')
    tset = p.m['O5'].t
    p.hold_until('O5', r3(tset + 1.6))
    p.move('O2', r3(tset + 0.15), [(5.55, 5.2), (6.4, 3.0), (6.78, 1.4)], 'cut', vmax=4.6, tag='off the screen')
    tc = p.m['O2'].t
    p.mark('screen', tset)
    hit = r3(tset + 0.55)
    if mode == 'good':
        p.call(r3(tset - 0.5), 'X5', 'SWITCH!')
        p.call(r3(tset - 0.3), 'X2', 'SWITCH!')
        p.assign(r3(tset - 0.2), 'X5', 'O2')
        p.assign(r3(tset - 0.2), 'X2', 'O5')
        p.screen('O5', 'X2', tset, r3(tset + 1.6), contact=None, kind='away', hit=False, label='screen')
        p.mark('switch', r3(tset - 0.2))
    else:
        p.screen('O5', 'X2', tset, r3(tset + 1.6), contact=hit, kind='away', label='screen')
        x2 = p.m['O5'].at(tset)
        stuck = (x2[0] + 0.55, x2[1] + 0.75)
        p.force('X2', r3(tset - 0.8), r3(hit + 3.4), lerp_path([(tset - 0.8, p.rule_pos('X2', tset - 0.8)), (hit, stuck), (hit + 1.6, stuck), (hit + 3.4, (5.2, 4.2))]))
        p.assign(r3(hit + 3.4), 'X2', 'O2')
        p.mark('stuck', hit)
    tb = r3(max(c + 1.2, tc - 1.6))
    c2 = p.pass_('O3', 'O1', tb, mark='p_back')
    c3 = p.pass_('O1', 'O2', r3(max(c2 + 1.0, tc + 0.1)), style='overhead', mark='p_corner')
    if mode == 'good':
        return reg(p, end=c3 + 1.8, amax=5.5)
    p.claim(type='open', player='O2', at='p_corner_c', min=1.4, says='late call: the closeout arrives late, open corner three')
    p.shot('O2', r3(c3 + 0.5), three=True)
    return reg(p, mistake=True, amax=6.0)


def bscreen():
    """ball screen at the top: O5 sets it on X1, O1 dribbles right; X1 fights over the top, X5 shows and recovers to
    O5 (rolling to the right block); O1 passes to the wing."""
    p = new('bscreen', 'ball screen: over the top, show and recover', ball='O1')
    p.match(0.0)
    scr = (1.05, 7.9)
    p.move('O5', 0.4, [(2.6, 4.6), scr], 'run', tag='to screen')
    tset = p.m['O5'].t
    p.hold_until('O5', r3(tset + 0.95))
    p.hold_to(r3(tset - 0.4))
    hit = r3(tset + 0.35)
    end = p.dribble('O1', r3(tset - 0.35), r3(tset + 1.55), [(0.5, 9.3), (1.7, 9.15), (3.1, 7.7)], kind='jog', mark='use')
    p.screen('O5', 'X1', tset, r3(tset + 0.95), contact=hit, kind='ball', label='bscreen')
    p.move('O5', r3(tset + 1.0), [(1.9, 5.6), (2.35, 3.4)], 'run', tag='roll')
    # X1 over the top: above the screener, behind the ball
    x1a = p.rule_pos('X1', tset - 0.1)
    p.force('X1', r3(tset - 0.05), r3(end + 0.2), lerp_path([(tset - 0.05, x1a), (hit + 0.2, (0.7, 9.0)), (end - 0.2, (2.55, 8.65)), (end + 0.2, (2.8, 8.4))]))
    show = (1.95, 7.35)
    p.force('X5', r3(tset - 0.9), r3(tset + 1.6), lerp_path([(tset - 0.9, p.rule_pos('X5', tset - 0.9)), (tset + 0.2, show), (tset + 0.7, show), (tset + 1.6, (2.3, 5.4))]))
    p.call(r3(tset - 0.3), 'X5', 'SCREEN LEFT!')
    p.mark('show', r3(tset + 0.2))
    p.mark('recover', r3(tset + 0.8))
    p.move('O2', r3(tset + 0.3), [(5.9, 4.3)], 'jog', tag='drifts to the dunker spot / short corner lift')
    c = p.pass_('O1', 'O2', r3(end + 0.15), mark='p_wing')
    return reg(p, end=c + 1.6)


# ============================================================================== CH9 high post
def hp(mode='good'):
    """ball to the right wing; O5 flashes from the block to the high post. good: X5 goes with him (ball side, hand in
    the lane), X4 steps into the paint (rim); O2 has nothing and swings it back. empty: X5 stays low, O2 -> O5 at the
    free-throw line, X1 and X3 collapse on him, kick-out to O3: open three."""
    p = new('hp-' + mode, f'high post flash ({mode})', ball='O1')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    tf = r3(c + 0.6)
    # V2 (SYS-1): the flash ends ON the free-throw line, outside the lane (was (0.55, 5.45): 4.6 s / 3.6 s inside)
    p.move('O5', tf, [(2.3, 3.7), (0.55, 6.05)], 'cut', vmax=4.4, tag='flash')
    tar = p.m['O5'].t
    p.mark('flash', tf)
    p.mark('arrive', tar)
    rim = (-0.55, 2.5)
    if mode == 'good':
        p.tune['X5'] = {'a1': 0.32, 'b1': 0.45}          # ball side, hand in the passing lane
        # X5 runs WITH the flash (he hears it coming, his eyes on his man): ball side of O5, 0.75 m off him
        p.force('X5', r3(tf - 0.1), r3(tar + 0.4), lambda t: tw(p.m['O5'].at(min(t + 0.2, tar)), p.m['O2'].at(t), 0.75))
        p.force('X4', r3(tf + 0.15), 99, lerp_path([(tf + 0.15, p.rule_pos('X4', tf + 0.15)), (tar + 0.3, rim)]))
        p.call(r3(tf + 0.2), 'X5', 'FLASH!')
        p.call(r3(tf + 0.4), 'X4', 'I GOT THE RIM!')
        p.hold_to(r3(tar + 1.4)) if p.holder == 'O2' else None
        c2 = p.pass_('O2', 'O1', r3(tar + 1.4), mark='p_back')
        return reg(p, end=c2 + 1.8)
    low = (1.65, 2.75)
    # V2: with the flash ending on the FT line (y 6.05), X1's normal sag (0.85 m to the rim) left him 1.5 m above it;
    # in this mistake X1 stays a little closer to his man (0.4 m), so the free-throw line is really empty
    p.tune['X1'] = {'b1': 0.4, 't0': r3(tf - 0.3)}
    p.force('X5', r3(tf + 0.15), 99, lerp_path([(tf + 0.15, p.rule_pos('X5', tf + 0.15)), (tf + 1.0, low)]))
    tp = r3(tar - 0.05)
    c2 = p.pass_('O2', 'O5', tp, mark='p_hp')
    p.claim(type='open', player='O5', at='p_hp_c', min=1.8, says='nobody at the high post')
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c2 + 0.3), 'to': r3(c2 + 1.0)})
    # the zone collapses on him: X1 and X3 drop in
    p.force('X1', r3(c2 + 0.05), 99, lerp_path([(c2 + 0.05, p.rule_pos('X1', c2)), (c2 + 0.9, (0.3, 6.6))]))
    p.force('X3', r3(c2 + 0.05), 99, lerp_path([(c2 + 0.05, p.rule_pos('X3', c2)), (c2 + 0.95, (-1.2, 4.35))]))
    p.mark('collapse', r3(c2 + 0.5))
    tk = r3(c2 + 1.15)
    c3 = p.pass_('O5', 'O3', tk, mark='p_kick')
    p.claim(type='open', player='O3', at='p_kick_c', min=2.8, says='the zone collapsed: open three')
    p.shot('O3', r3(c3 + 0.5), three=True)
    return reg(p, mistake=True)


# ============================================================================== CH10 reversal
def rev():
    """ball on the right wing -> top -> left wing: move on the pass, the new on-ball defender closes out under control,
    the old ball side drops into the paint; the matchups stay the same."""
    p = new('rev', 'ball reversal', ball='O2')
    p.match(0.0)
    c = p.pass_('O2', 'O1', 1.4, mark='p_top')
    c2 = p.pass_('O1', 'O3', r3(c + 1.05), mark='p_left')
    p.mark('settled', r3(c2 + 1.1))
    return reg(p, end=c2 + 2.4)


def weak(mode='bad'):
    """ball on the right wing, reversed to the top. bad: X3 (two passes away) watches the ball, O3 cuts back door behind
    him: bounce pass, layup. good: X3 sees man and ball, beats him to the spot: O1 holds it."""
    p = new('weak-' + mode, f'weak side, back door ({mode})', ball='O2')
    p.match(0.0)
    c = p.pass_('O2', 'O1', 1.3, mark='p_top')
    tbd = r3(c - 0.35)
    bd = [(-4.6, 6.3), (-2.4, 3.3), (-1.0, 2.1)] if mode == 'bad' else [(-4.6, 6.3), (-3.1, 4.5), (-2.5, 3.7)]
    p.move('O3', tbd, bd, 'cut', vmax=4.6, tag='back door')
    p.mark('backdoor', tbd)
    if mode == 'bad':
        watch = p.rule_pos('X3', tbd)
        p.force('X3', r3(tbd), 99, lerp_path([(tbd, watch), (tbd + 1.0, (watch[0] + 0.5, watch[1] + 1.0)), (tbd + 1.3, (watch[0] + 0.5, watch[1] + 1.0))]))
        tp = r3(max(c + 1.0, tbd + 0.55))
        c2 = p.pass_('O1', 'O3', tp, style='bounce', lead=True, mark='p_layup')
        p.claim(type='open', player='O3', at='p_layup_c', min=1.5, says='ball-watching: back-door layup')
        p.layup('O3', c2, finish=(-0.7, 1.35))
        return reg(p, mistake=True)
    p.call(r3(tbd + 0.2), 'X3', 'BACK DOOR!')
    p.move('O3', r3(p.m['O3'].t + 0.4), [(-3.3, 3.6), (-4.9, 6.4)], 'jog', tag='replaces out')
    return reg(p, end=p.m['O3'].t + 0.8)


# ============================================================================== CH11 rebounding
def reb(mode='good'):
    """O2 shoots from the right wing and misses. good: every defender boxes out his own man (the back line seals the paint,
    the guards take the long rebounds); X5 rebounds. nobox: they watch the ball, O5 gets the offensive rebound and scores."""
    p = new('reb-' + mode, f'defensive rebound ({mode})', ball='O1')
    p.match(0.0)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    rel = r3(c + 1.0)
    hit = p.miss('O2', rel, hit=0.2, hitLat=0.12, three=True)
    crash = {'O5': [(1.6, 2.65)], 'O4': [(-4.2, 2.2)], 'O3': [(-2.9, 4.9)], 'O1': [(0.2, 6.9)]}
    for o, pts in crash.items():
        p.move(o, r3(rel + 0.25), pts, 'run', tag='crash')
    if mode == 'good':
        # box-out contact is legal and wanted: the steering margin drops to body contact (else X5 is pushed off his seal)
        p.avoid, p.avoid_team = 0.72, 0.8
        for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
            o = 'O' + x[1]
            q0 = p.rule_pos(x, rel + 0.2)
            def f(t, o_=o, q0=q0, t0=rel + 0.2):
                u = min(1.0, max(0.0, (t - t0) / 0.85)); u = u * u * (3 - 2 * u)
                b = tw(p.m[o_].at(t), RIM, 0.92)
                return (q0[0] + (b[0] - q0[0]) * u, q0[1] + (b[1] - q0[1]) * u)
            p.force(x, r3(rel + 0.2), r3(hit + 0.7), f)
            p.act(x, {'type': 'boxout', 'from': r3(rel + 0.55), 'to': r3(hit + 0.55), 'face': 'rim'})
        p.mark('boxout', r3(rel + 0.55))
        cat = r3(hit + 0.62)
        spot = tw(p.m['O5'].at(hit), RIM, 0.92)
        p.no_avoid = {'X5': (hit + 0.1, 99)}      # the rebounder holds his seal and his catch spot
        p.force('X5', r3(hit + 0.1), 99, lerp_path([(hit + 0.1, spot), (cat, (spot[0] - 0.35, spot[1] - 0.3))]))
        p.rebound('X5', cat)
        return reg(p, end=cat + 1.6, amax=8.0)
    # nobox: everybody turns to watch the ball; O5 walks in and rebounds
    for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
        q = p.rule_pos(x, rel + 0.2)
        p.force(x, r3(rel + 0.2), 99, lerp_path([(rel + 0.2, q), (hit, tw(q, RIM, 0.6))]))
    p.move('O5', r3(p.m['O5'].t + 0.05), [(0.85, 2.05)], 'run', tag='offensive rebound')
    cat = r3(max(hit + 0.62, p.m['O5'].t - 0.1))
    p.mark('noboxout', r3(rel + 0.4))
    p.rebound('O5', cat)
    p.claim(type='open', player='O5', at='reb', min=0.75, says='no box out: offensive rebound')
    s2 = r3(cat + 0.95)
    p.shot('O5', s2, three=False, mark='putback')
    return reg(p, mistake=True)


if __name__ == '__main__':
    for m in ('good', 'nocall', 'double', 'late', 'zone', 'man'):
        cut(m)
    form(); twog(); rules(); bscreen(); rev()
    for m in ('good', 'late'):
        screen(m)
    for m in ('good', 'empty'):
        hp(m)
    for m in ('good', 'bad'):
        weak(m)
    for m in ('good', 'nobox'):
        reb(m)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
