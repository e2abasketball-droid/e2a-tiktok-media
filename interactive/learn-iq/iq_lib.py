"""E2A Learn Basketball IQ V03: geometry, narration lookup and the data-predicate engine.

Every answer in the trainer is checked against a play that is inside a delivered E2A Learn master (props files).
This module has no third-party dependencies (stdlib only) so the build runs with `python3 -I`.

Court: Learn engine metres, rim (0, 1.575), baseline y = 0, half-court line y = 14, sidelines x = +-7.5.
"""
import bisect, json, math, os

RIM = (0.0, 1.575)

# ---- thresholds (documented in README; the UI shows the same numbers) ----
PASS_LANE_CLEAR = 1.0      # m: a pass is viable if no defender is within this distance of the passing segment
PASS_LANE_SKIP_END = 1.6   # m: the first/last 1.6 m of the segment are ignored (the passer's own defender / the catch)
PASS_RECEIVER_OPEN = 1.2   # m: ...and the receiver's nearest defender is at least this far away
FIND_TOLERANCE = 1.6       # m: a tap counts if it lands within this radius of the open player (shown after)
FIND_MARGIN = 0.9          # m: the most open player must be clearly more open than the next one (else ambiguous)
SPACING_GOOD = 1.5         # m: a dragged player within this distance of the reference spot scores full marks


def load_episode(props_dir, ep):
    with open(os.path.join(props_dir, f'{ep}.json')) as fh:
        e = json.load(fh)
    return e.get('episode', e)


def pos(tr, t):
    ts = [p[0] for p in tr]
    i = bisect.bisect_right(ts, t) - 1
    if i < 0:
        return tuple(tr[0][1:3])
    if i >= len(tr) - 1:
        return tuple(tr[-1][1:3])
    a, b = tr[i], tr[i + 1]
    u = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
    return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)


def seg_bounds(s):
    if s['type'] == 'hold':
        a, b = s.get('from'), s.get('to')
        if isinstance(a, str) or a is None:
            a, b = s['t0'], s['t1']
        return a, b
    return s['t0'], s['t1']


def holder(play, t):
    """Player holding the ball at t (None while the ball is in the air)."""
    cur = None
    for s in play['ball']:
        a, b = seg_bounds(s)
        if a - 1e-6 <= t <= b + 1e-6:
            cur = s
            break
        if t > b:
            cur = s
    if cur is None:
        return None
    return cur.get('player') if cur['type'] == 'hold' else None


def team_of(play):
    return {p['id']: p['team'] for p in play['players']}


def P(play, pid, t):
    if pid == 'rim':
        return RIM
    if pid == 'ball':
        h = holder(play, t)
        return pos(play['tracks'][h], t) if h else ball_xy(play, t)
    if isinstance(pid, (list, tuple)):
        return tuple(pid)
    return pos(play['tracks'][pid], t)


def ball_xy(play, t):
    for s in play['ball']:
        a, b = seg_bounds(s)
        if a - 1e-6 <= t <= b + 1e-6:
            u = 0 if b <= a else (t - a) / (b - a)
            if s['type'] == 'pass':
                x0, y0 = pos(play['tracks'][s['from']], s['t0'])
                x1, y1 = pos(play['tracks'][s['to']], s['t1'])
                return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
            if s['type'] in ('shot', 'layup'):
                x0, y0 = pos(play['tracks'][s['player']], s['t0'])
                return (x0 + (RIM[0] - x0) * u, y0 + (RIM[1] - y0) * u)
            return pos(play['tracks'][s['player']], t)
    s = play['ball'][-1]
    return pos(play['tracks'][s.get('player') or s.get('to')], t)


def dist(play, a, b, t):
    return math.dist(P(play, a, t), P(play, b, t))


def seg_dist(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L = vx * vx + vy * vy or 1.0
    u = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L))
    return math.hypot(p[0] - a[0] - u * vx, p[1] - a[1] - u * vy)


def defenders(play):
    return [p['id'] for p in play['players'] if p['team'] != 'O']


def offense(play):
    return [p['id'] for p in play['players'] if p['team'] == 'O']


def nearest_def(play, pid, t):
    pp = P(play, pid, t)
    return min((math.dist(pp, P(play, d, t)), d) for d in defenders(play))


def lane(play, passer, recv, t):
    """Passing-lane measurement: (clearance m, closest defender, receiver openness m, viable)."""
    a, b = P(play, passer, t), P(play, recv, t)
    L = math.dist(a, b)
    if L < 2 * PASS_LANE_SKIP_END + 0.2:
        ia, ib = a, b
    else:
        u0, u1 = PASS_LANE_SKIP_END / L, 1 - PASS_LANE_SKIP_END / L
        ia = (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0)
        ib = (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
    clr, who = min((seg_dist(P(play, d, t), ia, ib), d) for d in defenders(play))
    op = nearest_def(play, recv, t)[0]
    return round(clr, 2), who, round(op, 2), bool(clr >= PASS_LANE_CLEAR and op >= PASS_RECEIVER_OPEN)


def openness(play, t, exclude=()):
    """Offensive players sorted by nearest-defender distance (most open first)."""
    out = []
    for o in offense(play):
        if o in exclude:
            continue
        d, who = nearest_def(play, o, t)
        out.append((round(d, 2), o, who))
    return sorted(out, reverse=True)


def spacing_metric(points):
    """Mean nearest-teammate distance (m) of a set of offensive spots: the spacing score shown in the UI."""
    if len(points) < 2:
        return 0.0
    tot = 0.0
    for i, a in enumerate(points):
        tot += min(math.dist(a, b) for j, b in enumerate(points) if j != i)
    return round(tot / len(points), 2)


def outcome_after(play, t):
    for s in play['ball']:
        if s['type'] == 'pass' and s['t0'] > t:
            return ('pass', s['from'], s['to'], s['t0'], s['t1'])
        if s['type'] in ('shot', 'layup') and s['t0'] > t:
            return (s['type'], s['player'], s['t0'])
    return None


def event_time(play, ev):
    kind, who = ev[0], ev[1]
    n = ev[2] if len(ev) > 2 else 0
    if kind == 'mark':
        return play['marks'][who]
    if kind == 't':
        return float(who)
    k = 0
    for s in play['ball']:
        hit = ((kind == 'pass' and s['type'] == 'pass' and s['from'] == who) or
               (kind == 'shot' and s['type'] in ('shot', 'layup') and s['player'] == who) or
               (kind == 'catch' and s['type'] == 'pass' and s['to'] == who))
        if hit:
            if k == n:
                return s['t1'] if kind == 'catch' else s['t0']
            k += 1
    raise ValueError(f'event {ev} not found')


# ---- predicates: every option's claim about the play is a list of these, evaluated on the real tracks ----
def pred(play, p, tq):
    """Return (ok, measured-text). p = [kind, ...]. Times are absolute play seconds or 'q' (+offset) = question time."""
    def T(x):
        if isinstance(x, str) and x in play['marks']:
            return float(play['marks'][x])
        if x == 'q':
            return tq
        if isinstance(x, str) and x.startswith('q+'):
            return tq + float(x[2:])
        if isinstance(x, str) and x.startswith('q-'):
            return tq - float(x[2:])
        return float(x)
    k = p[0]
    if k == 'dist_lt':
        d = dist(play, p[1], p[2], T(p[3])); return d < p[4], f'{p[1]}-{p[2]} {d:.1f} m'
    if k == 'dist_gt':
        d = dist(play, p[1], p[2], T(p[3])); return d > p[4], f'{p[1]}-{p[2]} {d:.1f} m'
    if k == 'deeper':      # a is closer to the rim than b by at least m metres
        da, db = dist(play, p[1], 'rim', T(p[3])), dist(play, p[2], 'rim', T(p[3]))
        return da < db - p[4], f'{p[1]} {da:.1f} m vs {p[2]} {db:.1f} m from the rim'
    if k == 'approach':    # a gets at least m metres closer to b between t0 and t1
        d0, d1 = dist(play, p[1], p[2], T(p[3])), dist(play, p[1], p[2], T(p[4]))
        return d0 - d1 >= p[5], f'{p[1]}->{p[2]} {d0:.1f}->{d1:.1f} m'
    if k == 'moves':       # displacement over the window
        m = math.dist(P(play, p[1], T(p[2])), P(play, p[1], T(p[3]))); return m >= p[4], f'{p[1]} moves {m:.1f} m'
    if k == 'static':
        m = math.dist(P(play, p[1], T(p[2])), P(play, p[1], T(p[3]))); return m < p[4], f'{p[1]} moves {m:.1f} m'
    if k == 'open':        # nearest defender farther than m
        d, w = nearest_def(play, p[1], T(p[2])); return d > p[3], f'{p[1]} open {d:.1f} m ({w})'
    if k == 'covered':
        d, w = nearest_def(play, p[1], T(p[2])); return d < p[3], f'{p[1]} guarded by {w} at {d:.1f} m'
    if k == 'next_pass':   # the next pass after t goes a -> b
        o = outcome_after(play, T(p[3]) if len(p) > 3 else tq)
        ok = bool(o and o[0] == 'pass' and o[1] == p[1] and o[2] == p[2])
        return ok, f'next ball event: {describe(o)}'
    if k == 'next_shot':   # the next ball event is a jump shot by a (a layup is 'next_layup')
        o = outcome_after(play, T(p[2]) if len(p) > 2 else tq)
        ok = bool(o and o[0] == 'shot' and o[1] == p[1])
        return ok, f'next ball event: {describe(o)}'
    if k == 'next_layup':
        o = outcome_after(play, T(p[2]) if len(p) > 2 else tq)
        ok = bool(o and o[0] == 'layup' and o[1] == p[1])
        return ok, f'next ball event: {describe(o)}'
    if k == 'holder':
        h = holder(play, T(p[2])); return h == p[1], f'holder {h}'
    if k == 'lane_open':
        c, w, op, v = lane(play, p[1], p[2], T(p[3])); return v, f'lane {p[1]}->{p[2]} clear {c} m ({w}), receiver {op} m'
    if k == 'lane_closed':
        c, w, op, v = lane(play, p[1], p[2], T(p[3])); return not v, f'lane {p[1]}->{p[2]} clear {c} m ({w}), receiver {op} m'
    if k == 'nearest_to':  # among defenders, who is closest to a at t
        d, w = nearest_def(play, p[1], T(p[2])); return w == p[3], f'nearest defender to {p[1]} is {w} ({d:.1f} m)'
    if k == 'above':       # a farther from the baseline (higher y) than b by m (half court)
        ya, yb = P(play, p[1], T(p[3]))[1], P(play, p[2], T(p[3]))[1]
        return ya > yb + p[4], f'{p[1]} y {ya:.1f} vs {p[2]} y {yb:.1f}'
    if k == 'in_paint':
        x, y = P(play, p[1], T(p[2])); ok = abs(x) <= 2.45 and y <= 5.8; return ok, f'{p[1]} at ({x:.1f},{y:.1f})'
    if k == 'not_in_paint':
        x, y = P(play, p[1], T(p[2])); ok = not (abs(x) <= 2.45 and y <= 5.8); return ok, f'{p[1]} at ({x:.1f},{y:.1f})'
    if k == 'mark':        # a named moment exists in the play
        return p[1] in play['marks'], f'marks {sorted(play["marks"])[:6]}'
    if k == 'no_mark':
        return p[1] not in play['marks'], f'mark {p[1]} {"present" if p[1] in play["marks"] else "absent"}'
    if k == 'not':
        ok, m = pred(play, p[1], tq); return (not ok), 'NOT ' + m
    raise ValueError(f'unknown predicate {k}')


def describe(o):
    if not o:
        return 'none'
    if o[0] == 'pass':
        return f'{o[1]} passes to {o[2]}'
    return f'{o[1]} {"layup" if o[0] == "layup" else "shoots"}'


def check_all(play, preds, tq):
    res = [(pr, *pred(play, pr, tq)) for pr in preds]
    return all(r[1] for r in res), res


# ---- pick-and-roll coverage from geometry ----
def classify_coverage(play, handler, screener, x1, big, t_screen):
    """Read the coverage from the tracks in the 3 s after the screen. Returns (label or None, measures).
    Rules (first match): switch -> ice -> drop -> blitz -> hedge -> level (thresholds in metres, see README)."""
    def at(dt):
        t = t_screen + dt
        return {'x1b': dist(play, x1, handler, t), 'bigb': dist(play, big, handler, t),
                'x1s': dist(play, x1, screener, t), 'depth': dist(play, big, 'rim', t) - dist(play, handler, 'rim', t),
                'h': P(play, handler, t), 'a': P(play, x1, t)}
    S = {round(k / 10, 1): at(k / 10) for k in range(0, 31)}
    h0 = S[0.0]['h']
    retreat = max(S[k]['h'][1] for k in S if k <= 2.4) - h0[1]
    descent = h0[1] - min(S[k]['h'][1] for k in S if k <= 2.0)
    side = 1 if h0[0] > 0 else -1
    mid = (S[0.6]['a'][0] - S[0.6]['h'][0]) * -side
    m = {'retreat_m': round(retreat, 2), 'baseline_descent_m': round(descent, 2), 'x1_middle_side_m': round(mid, 2),
         'big_depth_0_1s_max': round(max(S[k]['depth'] for k in S if k <= 1.0), 2),
         'big_ball_min_0.6_1.5': round(min(S[k]['bigb'] for k in S if 0.6 <= k <= 1.5), 2),
         'at_1.2s': {k: round(v, 2) for k, v in S[1.2].items() if k in ('x1b', 'bigb', 'x1s', 'depth')}}
    lab = None
    if any(S[k]['x1s'] < 1.2 and S[k]['bigb'] < 1.3 and S[k]['x1b'] > 2.5 for k in S if 0.9 <= k <= 2.0):
        lab = 'switch'
    elif abs(h0[0]) > 3.5 and descent >= 2.0 and mid > 0.2:
        lab = 'ice'
    elif m['big_depth_0_1s_max'] < -2.5:
        lab = 'drop'
    elif (all(S[k]['x1b'] <= 1.5 and S[k]['bigb'] <= 1.5 for k in (1.2, 1.5)) and
          (retreat >= 1.2 or S[2.4]['bigb'] <= 1.5)):
        lab = 'blitz'
    elif m['big_ball_min_0.6_1.5'] <= 1.2 and retreat >= 0.8 and any(S[k]['bigb'] >= 3.0 for k in S if k >= 1.8):
        lab = 'hedge'
    elif m['big_ball_min_0.6_1.5'] <= 1.3 and retreat < 0.5:
        kmin = min((k for k in S if 0.6 <= k <= 1.5), key=lambda k: S[k]['bigb'])
        if -1.4 <= S[kmin]['depth'] <= -0.2:
            lab = 'level'
    return lab, m


# ---- narration: the words of the master around the moment the play is on screen ----
def narration_at(ep_doc, play_id, t_play, before=4.0, after=3.0):
    """(master_time, text) of the narration around play time t_play (first shot of the master that shows it)."""
    best = None
    for s in ep_doc['shots']:
        if s.get('play') != play_id:
            continue
        rm = s['remap']
        for (s0, p0), (s1, p1) in zip(rm, rm[1:]):
            if p0 - 1e-3 <= t_play <= p1 + 1e-3 and p1 > p0:
                st = s0 + (t_play - p0) / (p1 - p0) * (s1 - s0)
                cand = s['at'] + st
                if best is None:
                    best = cand
                break
        if best is not None:
            break
    if best is None:
        # the moment is not on screen: use the first shot of the play
        for s in ep_doc['shots']:
            if s.get('play') == play_id:
                best = s['at']
                break
    if best is None:
        return None, ''
    w = [x['text'] for x in ep_doc['words'] if best - before <= x['start'] <= best + after]
    return round(best, 2), ' '.join(w)
