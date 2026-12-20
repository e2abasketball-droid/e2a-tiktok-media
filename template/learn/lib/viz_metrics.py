#!/usr/bin/env python3
"""E2A Learn VIZ-LAB metrics v1 (V004, 20 Dec 2026): 18 data-driven tactical measurements.

Every function is a PURE function of one play (tracks {pid: [[t, x, y], ...]}, ball events, marks) and play time(s):
no hand-placed coordinates, no decorative shapes. Each returns plain dicts (JSON-serialisable) that three consumers share:
  - the ov3 mappers (`OV_PRESETS`, same contract as teach_overlays presets: list of engine ov3 in SHOT time),
  - the fast 2D SVG previews (viz_preview.py),
  - tests / audits (template/learn/tools/tests/test_viz_metrics.py).

Court metres (repo axes): rim (0, 1.575), baseline y = 0, half-court y = 14, sidelines x = +-7.5, lane |x| <= 2.45, y <= 5.8.

    from viz_metrics import M, OV_PRESETS
    r = M['passing_lanes'](play, t=3.2)                    # metric
    ov = OV_PRESETS['passing_lanes'](play, shot, t=3.2)    # engine overlays (validated by teach_overlays.validate)

Thresholds are named constants below; they are coaching heuristics (REVIEW_REQUIRED (coach)), not league rules.
"""
import math

from teach_overlays import (BLUE, CORAL, GOLD, WHITE, _label, _t, camera_yaw, dist, first, pos, shot_len, shot_time)

RIM = (0.0, 1.575)
LANE_X, LANE_Y = 2.45, 5.8
OPEN_LANE_M = 1.0        # a defender closer than this to a pass/drive segment closes it
CONTEST_M = 1.2          # nearest defender closer than this at the release = contested shot
GAP_M = 2.8              # two neighbouring defenders farther apart than this leave a drivable gap
HELP_LINE_M = 1.5        # helper within this distance of the driver->rim line is "on the line"
DT = 1 / 30


# ---------------------------------------------------------------- shared play helpers
def team_of(play, pid):
    for p in play.get('players', []):
        if p.get('id') == pid and p.get('team'):
            return p['team']
    return pid[0]


def ids(play, team):
    return sorted(q for q in play['tracks'] if team_of(play, q) == team)


def clampt(play, t):
    return max(0.0, min(play['duration'], t))


def vel(play, pid, t, h=0.1):
    a, b = pos(play, pid, clampt(play, t - h)), pos(play, pid, clampt(play, t + h))
    return ((b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h))


def seg_dist(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return dist(p, (a[0] + u * vx, a[1] + u * vy)), u


def angle_deg(u, v):
    nu, nv = math.hypot(*u), math.hypot(*v)
    if nu < 1e-9 or nv < 1e-9:
        return 0.0
    c = max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (nu * nv)))
    return math.degrees(math.acos(c))


def ball_state(play, t):
    """(holder or None, ball xy, event type) at play time t, from the ball events (never guessed from bodies)."""
    for b in play['ball']:
        if b['type'] == 'hold' and b['from'] - 1e-9 <= t <= b['to'] + 1e-9:
            return b['player'], pos(play, b['player'], t), 'hold'
        if b['type'] == 'pass' and b['t0'] <= t <= b['t1']:
            u = (t - b['t0']) / max(1e-9, b['t1'] - b['t0'])
            p, q = pos(play, b['from'], b['t0']), pos(play, b['to'], b['t1'])
            return None, (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u), 'pass'
        if b['type'] in ('shot', 'layup') and b['t0'] <= t <= b['t1']:
            u = (t - b['t0']) / max(1e-9, b['t1'] - b['t0'])
            p = pos(play, b['player'], b['t0'])
            return None, (p[0] + (RIM[0] - p[0]) * u, p[1] + (RIM[1] - p[1]) * u), b['type']
    # before the first / after the last event: nearest event's holder
    last = None
    for b in play['ball']:
        if b['type'] == 'hold' and b['from'] <= t:
            last = b
    if last:
        return last['player'], pos(play, last['player'], t), 'hold'
    return None, RIM, 'none'


def holder(play, t):
    return ball_state(play, t)[0]


def nearest_of(play, p, team, t, exclude=()):
    c = [(dist(p, pos(play, q, t)), q) for q in ids(play, team) if q not in exclude]
    return min(c) if c else (float('inf'), None)


def matchups(play, t, assign_t=None):
    """defender -> attacker he is responsible for: greedy nearest pairs at `assign_t` (default t). A coaching
    approximation of man assignments from positions (the play files hold no explicit matchup table)."""
    at = t if assign_t is None else assign_t
    D, O = ids(play, 'X'), ids(play, 'O')
    pairs = sorted((dist(pos(play, d, at), pos(play, o, at)), d, o) for d in D for o in O)
    out, used_d, used_o = {}, set(), set()
    for _, d, o in pairs:
        if d not in used_d and o not in used_o:
            out[d] = o; used_d.add(d); used_o.add(o)
    return out


def release_after(play, pid, t):
    for b in play['ball']:
        if b['type'] in ('pass', 'shot', 'layup') and b['t0'] >= t - 1e-9 and (b.get('from') == pid or b.get('player') == pid):
            return b['t0']
    return play['duration']


# ---------------------------------------------------------------- 1. passing lanes
def passing_lanes(play, t, passer=None, thr=OPEN_LANE_M):
    """Every pass the ball holder could make at t: lane clearance = closest defender to the passer->receiver segment
    (ignoring both 15 % ends: the on-ball defender at the release and the receiver's own defender at the catch are
    pressure, not a lane blocker)."""
    passer = passer or holder(play, t)
    if passer is None:
        return {'t': t, 'passer': None, 'lanes': []}
    p = pos(play, passer, t)
    lanes = []
    for r in ids(play, team_of(play, passer)):
        if r == passer:
            continue
        q = pos(play, r, t)
        best = (float('inf'), None)
        for d in ids(play, 'X' if team_of(play, passer) == 'O' else 'O'):
            dd, u = seg_dist(pos(play, d, t), p, q)
            if 0.15 < u < 0.85 and dd < best[0]:
                best = (dd, d)
        lanes.append({'dst': r, 'length': round(dist(p, q), 2), 'clearance': round(best[0], 2), 'by': best[1], 'open': best[0] >= thr})
    lanes.sort(key=lambda l: -l['clearance'])
    return {'t': t, 'passer': passer, 'lanes': lanes}


# ---------------------------------------------------------------- 2. spacing heatmap
def spacing_heatmap(play, t, cell=0.75, area=(-7.5, 0.0, 7.5, 10.5), team='O', cap=4.0):
    """Open-space field: for each cell, the distance (m, capped) to the nearest defender of `team`'s opponent, plus the
    attack's spacing numbers (mean / min pairwise distance, hull area)."""
    opp = 'X' if team == 'O' else 'O'
    D = [pos(play, d, t) for d in ids(play, opp)]
    x0, y0, x1, y1 = area
    nx, ny = int(round((x1 - x0) / cell)), int(round((y1 - y0) / cell))
    grid = []
    for j in range(ny):
        row = []
        for i in range(nx):
            c = (x0 + (i + 0.5) * cell, y0 + (j + 0.5) * cell)
            row.append(round(min(cap, min(dist(c, d) for d in D)) if D else cap, 2))
        grid.append(row)
    A = [pos(play, o, t) for o in ids(play, team)]
    pd = [dist(a, b) for i, a in enumerate(A) for b in A[i + 1:]]
    return {'t': t, 'cell': cell, 'area': list(area), 'cap': cap, 'grid': grid,
            'mean_pair': round(sum(pd) / len(pd), 2) if pd else 0.0, 'min_pair': round(min(pd), 2) if pd else 0.0,
            'hull_area': round(hull_area(A), 2)}


def hull_area(pts):
    p = sorted(set(pts))
    if len(p) < 3:
        return 0.0
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    h = lo[:-1] + up[:-1]
    return abs(sum(h[i][0] * h[(i + 1) % len(h)][1] - h[(i + 1) % len(h)][0] * h[i][1] for i in range(len(h)))) / 2


# ---------------------------------------------------------------- 3. defensive gaps
def defensive_gaps(play, t, thr=GAP_M, team='X'):
    """Gaps between NEIGHBOURING defenders (Gabriel graph: no other defender inside the circle on the pair), width in m,
    midpoint, and whether it is drivable (> thr). Sorted widest first; only gaps in front of the rim (y < 11)."""
    D = {d: pos(play, d, t) for d in ids(play, team)}
    out = []
    keys = sorted(D)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            pa, pb = D[a], D[b]
            m = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            r = dist(pa, pb) / 2
            if any(dist(D[c], m) < r - 1e-6 for c in keys if c not in (a, b)):
                continue
            if m[1] > 11:
                continue
            w = dist(pa, pb)
            out.append({'a': a, 'b': b, 'width': round(w, 2), 'mid': [round(m[0], 2), round(m[1], 2)], 'drivable': w > thr})
    out.sort(key=lambda g: -g['width'])
    return {'t': t, 'gaps': out}


# ---------------------------------------------------------------- 4. screen angle
def screen_angle(play, screener, user, t0, t1):
    """The cutter's path through a screen between play times t0..t1: closest approach to the screener (how tight the
    cut is), approach and exit headings, the turn, and the exit direction relative to the rim (toward / away)."""
    ts = [t0 + k * DT for k in range(int((t1 - t0) / DT) + 1)]
    dmin, tm = min((dist(pos(play, user, t), pos(play, screener, t)), t) for t in ts)
    a0, am, a1 = pos(play, user, t0), pos(play, user, tm), pos(play, user, t1)
    app, ext = (am[0] - a0[0], am[1] - a0[1]), (a1[0] - am[0], a1[1] - am[1])
    to_rim = (RIM[0] - am[0], RIM[1] - am[1])
    exit_rim = angle_deg(ext, to_rim)
    return {'screener': screener, 'user': user, 't_hit': round(tm, 3), 'at': [round(c, 2) for c in pos(play, screener, tm)],
            'shave': round(dmin, 2), 'tight': dmin <= 1.0, 'turn_deg': round(angle_deg(app, ext), 1),
            'approach': [round(app[0], 2), round(app[1], 2)], 'exit': [round(ext[0], 2), round(ext[1], 2)],
            'exit_vs_rim_deg': round(exit_rim, 1), 'exit_kind': 'curl/rim' if exit_rim < 60 else ('flare/away' if exit_rim > 120 else 'straight/across')}


# ---------------------------------------------------------------- 5. player separation
def player_separation(play, a, b, t0=0.0, t1=None):
    t1 = play['duration'] if t1 is None else t1
    s = [(round(t, 3), round(dist(pos(play, a, t), pos(play, b, t)), 2)) for t in frange(t0, t1, 0.1)]
    mx = max(s, key=lambda q: q[1]); mn = min(s, key=lambda q: q[1])
    return {'a': a, 'b': b, 'series': s, 'max': {'t': mx[0], 'd': mx[1]}, 'min': {'t': mn[0], 'd': mn[1]}}


def frange(a, b, h):
    n = max(0, int(math.floor((b - a) / h + 1e-9)))
    return [a + k * h for k in range(n + 1)]


# ---------------------------------------------------------------- 6. driving lanes
def driving_lanes(play, t, driver=None, spread=25.0, thr=OPEN_LANE_M):
    """Straight line to the rim plus a left and a right lane (+-spread degrees, same length): clearance of each =
    closest defender to the segment (excluding the driver's own man within 1 m behind him)."""
    driver = driver or holder(play, t)
    if driver is None:
        return {'t': t, 'driver': None, 'lanes': []}
    p = pos(play, driver, t)
    v = (RIM[0] - p[0], RIM[1] - p[1])
    L = math.hypot(*v) or 1
    lanes = []
    for name, ang in (('left', spread), ('rim', 0.0), ('right', -spread)):
        a = math.radians(ang)
        d = (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))
        end = (p[0] + d[0] * (L - 0.4) / L, p[1] + d[1] * (L - 0.4) / L)
        end = (max(-7.3, min(7.3, end[0])), max(0.3, end[1]))
        best = (float('inf'), None)
        for x in ids(play, 'X'):
            dd, u = seg_dist(pos(play, x, t), p, end)
            if u > 0.05 and dd < best[0]:
                best = (dd, x)
        lanes.append({'name': name, 'end': [round(end[0], 2), round(end[1], 2)], 'clearance': round(best[0], 2), 'by': best[1], 'open': best[0] >= thr})
    return {'t': t, 'driver': driver, 'from': [round(p[0], 2), round(p[1], 2)], 'lanes': lanes,
            'best': max(lanes, key=lambda l: l['clearance'])['name']}


# ---------------------------------------------------------------- 7. help defense
def help_defense(play, t, driver=None, assign_t=None, line=HELP_LINE_M):
    """For every defender except the driver's: distance to the driver->rim line and the man he left (matchup at
    assign_t, default 1 s earlier). The first helper = the closest one on the line."""
    driver = driver or holder(play, t)
    p = pos(play, driver, t)
    mu = matchups(play, t, assign_t if assign_t is not None else max(0.0, t - 1.0))
    own = next((d for d, o in mu.items() if o == driver), None)
    hs = []
    for d in ids(play, 'X'):
        if d == own:
            continue
        dd, u = seg_dist(pos(play, d, t), p, RIM)
        man = mu.get(d)
        hs.append({'id': d, 'to_line': round(dd, 2), 'on_line': dd <= line and u > 0.15, 'left': man,
                   'left_gap': round(dist(pos(play, d, t), pos(play, man, t)), 2) if man else None})
    hs.sort(key=lambda h: h['to_line'])
    first_h = next((h['id'] for h in hs if h['on_line']), None)
    return {'t': t, 'driver': driver, 'own': own, 'helpers': hs, 'first_helper': first_h}


# ---------------------------------------------------------------- 8. closeout distance
def closeout_distance(play, defender, shooter, near=1.3):
    """Real route of the closing defender from the pass to his arrival (first time within `near` m of the shooter) and
    whether he arrives after the shooter's next action (LATE)."""
    c = first(play, 'pass', to=shooter)
    nxt = release_after(play, shooter, c['t1'] + 1e-3)
    arrive = None
    for t in frange(c['t0'], min(play['duration'], nxt + 1.0), DT):
        if dist(pos(play, defender, t), pos(play, shooter, t)) < near:
            arrive = t; break
    t_end = arrive if arrive is not None else min(play['duration'], nxt)
    L = sum(dist(pos(play, defender, a), pos(play, defender, a + DT)) for a in frange(c['t0'], t_end - DT, DT))
    return {'defender': defender, 'shooter': shooter, 't0': round(c['t0'], 3), 't_catch': round(c['t1'], 3), 't_arrive': round(t_end, 3),
            'arrived': arrive is not None, 'route_m': round(L, 2), 'start_gap': round(dist(pos(play, defender, c['t0']), pos(play, shooter, c['t1'])), 2),
            'next_action': round(nxt, 3), 'late': arrive is None or arrive > nxt}


# ---------------------------------------------------------------- 9. weak-side rotation
def weak_side_rotation(play, t0, t1, min_move=1.0):
    """Defenders on the side away from the ball at t0 (x sign opposite to the ball): displacement t0 -> t1, how much
    of it goes toward the ball line, and whether they really rotated (> min_move toward the ball/paint)."""
    hb, b, _ = ball_state(play, t0)
    ref = b if abs(b[0]) >= 1.5 else ball_state(play, t1)[1]     # ball at the top: the side it goes to decides
    side = 1 if ref[0] >= 0 else -1
    on_ball = nearest_of(play, b, 'X', t0)[1]
    out = []
    for d in ids(play, 'X'):
        p0, p1 = pos(play, d, t0), pos(play, d, t1)
        if p0[0] * side > 0.6 or d == on_ball:      # ball side / the ball's own defender
            continue
        mv = (p1[0] - p0[0], p1[1] - p0[1])
        tow = (b[0] - p0[0], b[1] - p0[1])
        n = math.hypot(*tow) or 1
        toward = (mv[0] * tow[0] + mv[1] * tow[1]) / n
        out.append({'id': d, 'from': [round(p0[0], 2), round(p0[1], 2)], 'to': [round(p1[0], 2), round(p1[1], 2)],
                    'moved': round(math.hypot(*mv), 2), 'toward_ball': round(toward, 2), 'rotated': toward > min_move})
    return {'t0': t0, 't1': t1, 'ball_side': side, 'weak': out, 'rotated': [w['id'] for w in out if w['rotated']]}


# ---------------------------------------------------------------- 10. defensive recovery
def defensive_recovery(play, defender, attacker, t0, t1=None, ok=1.2):
    """Separation defender-attacker from t0: the worst moment, and the first time after it he is back within `ok` m."""
    t1 = play['duration'] if t1 is None else t1
    s = [(t, dist(pos(play, defender, t), pos(play, attacker, t))) for t in frange(t0, t1, DT)]
    tw, dw = max(s, key=lambda q: q[1])
    back = next((t for t, d in s if t > tw and d <= ok), None)
    return {'defender': defender, 'attacker': attacker, 'worst': {'t': round(tw, 3), 'd': round(dw, 2)},
            'recovered_at': round(back, 3) if back is not None else None, 'recovery_s': round(back - tw, 2) if back is not None else None,
            'recovered': back is not None}


# ---------------------------------------------------------------- 11. transition advantage
def attack_rim(play):
    """the basket the offence attacks: (0, 1.575) for half-court plays; on full-court plays the rim the attackers are
    closer to at the end of the play (y = 26.425 is the far rim)."""
    if play.get('court') != 'full':
        return RIM
    sh = [b for b in play['ball'] if b['type'] in ('shot', 'layup')]
    if sh:
        y = pos(play, sh[0]['player'], sh[0]['t0'])[1]
        return RIM if y < 14 else (0.0, 28 - 1.575)
    ys = [pos(play, o, play['duration'])[1] for o in ids(play, 'O')]
    return RIM if sum(ys) / max(1, len(ys)) < 14 else (0.0, 28 - 1.575)


def transition_advantage(play, t, attack_rim=None):
    """Players of each team between the ball and the basket being attacked (closer to that rim than the ball):
    the classic 'numbers ahead of the ball' count (3v2, 2v1...)."""
    attack_rim = attack_rim or globals()['attack_rim'](play)
    _, b, _ = ball_state(play, t)
    db = dist(b, attack_rim)
    att = [o for o in ids(play, 'O') if dist(pos(play, o, t), attack_rim) < db + 0.3]
    dfd = [x for x in ids(play, 'X') if dist(pos(play, x, t), attack_rim) < db + 0.3]
    return {'t': t, 'ball': [round(b[0], 2), round(b[1], 2)], 'attackers': att, 'defenders': dfd,
            'advantage': len(att) - len(dfd), 'label': f'{len(att)}v{len(dfd)}'}


# ---------------------------------------------------------------- 12. numerical advantage
def numerical_advantage(play, t, r=4.5, center=None, exclude=()):
    """Local count around the ball (or `center`): attackers vs defenders within r metres. r=None counts the whole
    floor; `exclude` removes players already tied up (e.g. the handler and the two trappers of a blitz -> the 4 v 3
    behind the trap)."""
    exclude = exclude.split(',') if isinstance(exclude, str) else list(exclude)
    c = center or ball_state(play, t)[1]
    inside = lambda q: q not in exclude and (r is None or dist(pos(play, q, t), c) <= r)
    att = [o for o in ids(play, 'O') if inside(o)]
    dfd = [x for x in ids(play, 'X') if inside(x)]
    return {'t': t, 'center': [round(c[0], 2), round(c[1], 2)], 'r': r, 'attackers': att, 'defenders': dfd,
            'advantage': len(att) - len(dfd), 'label': f'{len(att)}v{len(dfd)}'}


# ---------------------------------------------------------------- 13. pick-and-roll coverage
COVERAGES = ('drop', 'hedge', 'blitz', 'switch', 'ice', 'level')


def pnr_coverage(play, handler, screener, t_screen, handler_def=None, screener_def=None):
    """Classify the ball-screen coverage from GEOMETRY ONLY (never from play names / metadata):
      depth   = screener's defender distance to rim minus the screener's (at the screen), and its max over 1.5 s
      double  = seconds both defenders are within 1.8 m of the handler before he releases the ball
      swap    = the screener's defender stays the handler's nearest defender for >= 1 s (switch)
      reject  = handler's movement relative to the screen (negative = he goes away from it: ice)
    Rules (in order): switch -> ice -> drop (deep, no double) -> blitz (double lasts to the release or >= 1.5 s, big
    still on the ball) -> level (double, big at the screen's depth) -> hedge (double, big above the screen, then back)."""
    hd = handler_def or nearest_of(play, pos(play, handler, t_screen - 0.8), 'X', t_screen - 0.8)[1]
    sd = screener_def or nearest_of(play, pos(play, screener, t_screen - 0.8), 'X', t_screen - 0.8, exclude=(hd,))[1]
    sp = pos(play, screener, t_screen)
    dS = dist(sp, RIM)
    rel = release_after(play, handler, t_screen)
    end = min(rel, t_screen + 2.0, play['duration'])
    ks = frange(t_screen, end, 0.05)
    depth = dist(pos(play, sd, t_screen + 0.15), RIM) - dS
    max_out = max(dist(pos(play, sd, t), RIM) - dS for t in frange(t_screen, min(play['duration'], t_screen + 1.5), 0.05))
    on = [t for t in ks if dist(pos(play, sd, t), pos(play, handler, t)) < 1.8 and dist(pos(play, hd, t), pos(play, handler, t)) < 1.8]
    double = len(on) * 0.05
    big_min = min(dist(pos(play, sd, t), pos(play, handler, t)) for t in ks)
    swap_ts = [t for t in frange(t_screen, min(play['duration'], t_screen + 2.5), 0.05)
               if nearest_of(play, pos(play, handler, t), 'X', t)[1] == sd and dist(pos(play, hd, t), pos(play, handler, t)) > 1.6]
    swap = len(swap_ts) * 0.05
    h0, h1 = pos(play, handler, t_screen - 0.5), pos(play, handler, min(play['duration'], t_screen + 0.8))
    s = (sp[0] - h0[0], sp[1] - h0[1])
    use = ((h1[0] - h0[0]) * s[0] + (h1[1] - h0[1]) * s[1]) / (math.hypot(*s) or 1)
    big_on_ball_end = dist(pos(play, sd, end), pos(play, handler, end)) < dist(pos(play, sd, end), pos(play, screener, end))
    # retreat: after his highest point the big comes back >= 0.7 m toward the rim while the handler still has the ball
    dep = [(t, dist(pos(play, sd, t), RIM) - dS) for t in ks]
    t_top = max(dep, key=lambda q: q[1])[0] if dep else t_screen
    retreat = any(d < max_out - 0.7 for t, d in dep if t > t_top)
    f = {'handler_def': hd, 'screener_def': sd, 'depth': round(depth, 2), 'max_out': round(max_out, 2), 'double_s': round(double, 2),
         'big_min': round(big_min, 2), 'swap_s': round(swap, 2), 'use_screen': round(use, 2), 'release_after_s': round(rel - t_screen, 2),
         'big_on_ball_at_end': big_on_ball_end, 'retreat_before_release': retreat}
    if swap >= 1.0:
        cov, why = 'switch', f'{sd} becomes the handler\'s nearest defender for {swap:.1f} s'
    elif use < 0:
        cov, why = 'ice', f'handler pushed away from the screen ({use:+.1f} m toward it), {sd} {depth:+.1f} m vs screen depth'
    elif double < 0.3 and depth < -1.0:
        cov, why = 'drop', f'{sd} {-depth:.1f} m below the screen, no double'
    elif double >= 0.3 and not retreat and max_out > 0.4:
        cov, why = 'blitz', f'two on the ball {double:.1f} s, {sd} stays {max_out:.1f} m above the screen until the release'
    elif double >= 0.3 and abs(max_out) <= 0.4:
        cov, why = 'level', f'two on the ball {double:.1f} s with {sd} at the screen\'s depth ({max_out:+.1f} m)'
    elif double >= 0.3 and max_out > 0.4:
        cov, why = 'hedge', f'{sd} steps {max_out:.1f} m above the screen for {double:.1f} s, then goes back'
    elif depth < -1.0:
        cov, why = 'drop', f'{sd} {-depth:.1f} m below the screen'
    else:
        cov, why = 'unclear', 'no rule matched'
    fam = FAMILY.get(cov, 'unclear')
    conf = 'low' if cov in ('hedge', 'blitz') else 'medium' if cov in ('level', 'ice') else 'high'
    return {'t_screen': t_screen, 'handler': handler, 'screener': screener, 'coverage': cov, 'family': fam, 'confidence': conf,
            'why': why, 'features': f}


# hedge / blitz / level all put two defenders on the ball above or at the screen ("show" family); on the real plays the
# hedge-vs-blitz split is the least reliable decision (see docs/e2a-learn/viz-lab/README.md, accuracy table)
FAMILY = {'drop': 'contain', 'ice': 'contain', 'hedge': 'show', 'blitz': 'show', 'level': 'show', 'switch': 'switch'}


# ---------------------------------------------------------------- 14. open shot window
def open_shot_window(play, shooter, event=None):
    """From the catch (or the gather of a dribble shot) to the release: seconds and the closest defender at each end."""
    sh = event or first(play, 'shot', player=shooter)
    catch = None
    for b in play['ball']:
        if b['type'] == 'pass' and b['to'] == shooter and b['t1'] <= sh['t0'] + 1e-6:
            catch = b['t1']
    if catch is None:
        catch = max([b['from'] for b in play['ball'] if b['type'] == 'hold' and b.get('player') == shooter and b['from'] <= sh['t0']] or [sh['t0'] - 0.5])
    dc, xc = nearest_of(play, pos(play, shooter, catch), 'X', catch)
    dr, xr = nearest_of(play, pos(play, shooter, sh['t0']), 'X', sh['t0'])
    return {'shooter': shooter, 't_catch': round(catch, 3), 't_release': round(sh['t0'], 3), 'window_s': round(sh['t0'] - catch, 2),
            'closest_at_catch': {'id': xc, 'd': round(dc, 2)}, 'closest_at_release': {'id': xr, 'd': round(dr, 2)},
            'contested': dr < CONTEST_M}


# ---------------------------------------------------------------- 15. defensive attention vectors
def defensive_attention(play, t, assign_t=0.0, cone=150.0):
    """Ball-you-man: for every defender the unit vectors to the ball and to his man (matchup) and the angle between
    them. angle > cone = he cannot keep both in view (ball watching or man lost). Matchups = nearest pairs at assign_t
    (default the start of the play, before any help). This is assignment geometry, NOT eye tracking."""
    _, b, _ = ball_state(play, t)
    mu = matchups(play, t, assign_t)
    out = []
    for d in ids(play, 'X'):
        p = pos(play, d, t)
        man = mu.get(d)
        m = pos(play, man, t) if man else p
        ang = angle_deg((b[0] - p[0], b[1] - p[1]), (m[0] - p[0], m[1] - p[1]))
        on_ball = man is not None and holder(play, t) == man
        out.append({'id': d, 'man': man, 'angle': round(ang, 1), 'sees_both': on_ball or ang <= cone,
                    'd_ball': round(dist(p, b), 2), 'd_man': round(dist(p, m), 2)})
    return {'t': t, 'ball': [round(b[0], 2), round(b[1], 2)], 'defenders': out, 'lost': [o['id'] for o in out if not o['sees_both']]}


# ---------------------------------------------------------------- 16. off-ball movement trails
def off_ball_trails(play, t0, t1, team='O', min_len=1.5):
    """Paths of players WITHOUT the ball between t0 and t1 (distance, mean speed); stationary players dropped."""
    out = []
    for q in ids(play, team):
        pts = [pos(play, q, t) for t in frange(t0, t1, 0.1)]
        had = any(holder(play, t) == q for t in frange(t0, t1, 0.1))
        L = sum(dist(a, b) for a, b in zip(pts, pts[1:]))
        if L >= min_len and not had:
            out.append({'id': q, 'length': round(L, 2), 'speed': round(L / max(1e-9, t1 - t0), 2), 'pts': [[round(a, 2), round(b, 2)] for a, b in pts]})
    out.sort(key=lambda r: -r['length'])
    return {'t0': t0, 't1': t1, 'trails': out}


# ---------------------------------------------------------------- 17. potential passing options
def potential_passing_options(play, t, passer=None, top=3):
    """Rank receivers by an openness score = lane clearance (capped 3 m) x receiver space (his nearest defender, capped
    3 m) / (1 + length / 10). A ranking aid for 'who is open', not a prediction of the actual pass."""
    pl = passing_lanes(play, t, passer)
    opts = []
    for l in pl['lanes']:
        sp, _ = nearest_of(play, pos(play, l['dst'], t), 'X', t)
        score = min(3.0, l['clearance']) * min(3.0, sp) / (1 + l['length'] / 10)
        opts.append({**l, 'space': round(sp, 2), 'score': round(score, 2)})
    opts.sort(key=lambda o: -o['score'])
    return {'t': t, 'passer': pl['passer'], 'options': opts[:top], 'all': opts}


# ---------------------------------------------------------------- 18. court occupancy
ZONES = (('paint', lambda x, y: abs(x) <= LANE_X and y <= LANE_Y),
         ('corner', lambda x, y: abs(x) > 5.5 and y <= 3.0),
         ('wing', lambda x, y: abs(x) > 3.5 and 3.0 < y <= 9.0),
         ('top', lambda x, y: abs(x) <= 3.5 and y > 7.5),
         ('mid', lambda x, y: True))


def court_occupancy(play, t0, t1, team='O', cell=1.0, area=(-7.5, 0.0, 7.5, 11.0)):
    """Seconds spent per cell by `team` between t0 and t1 (10 Hz), and the share per court zone."""
    x0, y0, x1, y1 = area
    nx, ny = int(round((x1 - x0) / cell)), int(round((y1 - y0) / cell))
    g = [[0.0] * nx for _ in range(ny)]
    zs = {z: 0.0 for z, _ in ZONES}
    for t in frange(t0, t1, 0.1):
        for q in ids(play, team):
            x, y = pos(play, q, t)
            i, j = int((x - x0) / cell), int((y - y0) / cell)
            if 0 <= i < nx and 0 <= j < ny:
                g[j][i] += 0.1
            zs[next(z for z, f in ZONES if f(x, y))] += 0.1
    tot = sum(zs.values()) or 1
    return {'t0': t0, 't1': t1, 'team': team, 'cell': cell, 'area': list(area), 'grid': [[round(v, 2) for v in r] for r in g],
            'zones': {z: round(v / tot, 3) for z, v in zs.items()}}


M = {'passing_lanes': passing_lanes, 'spacing_heatmap': spacing_heatmap, 'defensive_gaps': defensive_gaps,
     'screen_angle': screen_angle, 'player_separation': player_separation, 'driving_lanes': driving_lanes,
     'help_defense': help_defense, 'closeout_distance': closeout_distance, 'weak_side_rotation': weak_side_rotation,
     'defensive_recovery': defensive_recovery, 'transition_advantage': transition_advantage,
     'numerical_advantage': numerical_advantage, 'pnr_coverage': pnr_coverage, 'open_shot_window': open_shot_window,
     'defensive_attention': defensive_attention, 'off_ball_trails': off_ball_trails,
     'potential_passing_options': potential_passing_options, 'court_occupancy': court_occupancy}


# ================================================================ ov3 mappers (engine overlays, SHOT time)
def _win(shot, pt, before=0.6, after=1.4):
    return _t(shot, pt - before, pt + after)


def _yaw(shot, pt):
    return round(camera_yaw(shot, shot_time(shot, pt)), 1)


def ov_passing_lanes(play, shot, t, passer=None, n=3, **_):
    r = passing_lanes(play, float(t), passer)
    D = ids(play, 'X')
    return [{'type': 'vzLane', 'src': r['passer'], 'dst': l['dst'], 'defenders': D, 'thr': OPEN_LANE_M, 'label': i == 0,
             'labelYaw': _yaw(shot, float(t)), **_win(shot, float(t))} for i, l in enumerate(r['lanes'][:int(n)])]


def ov_spacing_heatmap(play, shot, t, **_):
    t = float(t)
    return [{'type': 'vzField', 'mode': 'open', 'cell': 0.75, 'cap': 4.0, **_win(shot, t, 0.8, 1.6)}]


def ov_defensive_gaps(play, shot, t, **_):
    t = float(t)
    g = [x for x in defensive_gaps(play, t)['gaps'] if x['drivable']][:1] or defensive_gaps(play, t)['gaps'][:1]
    out = []
    for x in g:
        out.append({'type': 'defSep', 'a': x['a'], 'b': x['b'], 'labelYaw': _yaw(shot, t), 'color': GOLD if x['drivable'] else WHITE, **_win(shot, t)})
        if x['drivable']:
            out.append({'type': 'openSpace', 'at': x['mid'], 'r': round(max(0.7, min(1.3, x['width'] * 0.28)), 2), 'color': GOLD, **_win(shot, t)})
    return out


def ov_screen_angle(play, shot, screener, user, t0, t1, **_):
    t0, t1 = float(t0), float(t1)
    r = screen_angle(play, screener, user, t0, t1)
    return [{'type': 'vzAngle', 'at': screener, 'user': user, 't0': t0, 't1': t1, 'labelYaw': _yaw(shot, r['t_hit']), **_t(shot, t0, t1 + 0.6)},
            {'type': 'route', 'player': user, 't0': t0, 't1': t1, 'color': GOLD, 'trail': True, **_t(shot, t0, t1 + 0.6)}]


def ov_player_separation(play, shot, a, b, t0, t1, **_):
    t0, t1 = float(t0), float(t1)
    return [{'type': 'defSep', 'a': a, 'b': b, 'labelYaw': _yaw(shot, t0), 'color': GOLD, **_t(shot, t0, t1)}]


def ov_driving_lanes(play, shot, t, driver=None, **_):
    t = float(t)
    r = driving_lanes(play, t, driver)
    D = ids(play, 'X')
    best = next(l for l in r['lanes'] if l['name'] == r['best'])
    out = [{'type': 'vzLane', 'src': r['driver'], 'dst': l['end'], 'defenders': D, 'thr': OPEN_LANE_M, 'w': 0.45,
            'label': l is best, 'labelYaw': _yaw(shot, t), **_win(shot, t)} for l in r['lanes']]
    return out


def ov_help_defense(play, shot, t, driver=None, **_):
    t = float(t)
    r = help_defense(play, t, driver)
    h = r['first_helper'] or r['helpers'][0]['id']
    hh = next(x for x in r['helpers'] if x['id'] == h)
    out = [{'type': 'covLink', 'a': h, 'b': r['driver'], 'color': CORAL, **_win(shot, t)},
           {'type': 'ring', 'player': h, 'color': CORAL, 'size': 0.9, 'pulse': False, **_win(shot, t)}]
    if hh['left']:
        out.append({'type': 'defSep', 'a': hh['left'], 'b': h, 'labelYaw': _yaw(shot, t), 'color': GOLD, **_win(shot, t)})
    return out


def ov_closeout_distance(play, shot, defender, shooter, **_):
    r = closeout_distance(play, defender, shooter)
    o = {'type': 'closeout', 'id': defender, 't0': r['t0'], 't1': r['t_arrive'], **_label(True, shot, r['t_catch']),
         **_t(shot, r['t0'] - 0.2, min(play['duration'], r['next_action'] + 0.4))}
    if r['late']:
        o['late'] = r['next_action']
    return [o]


def ov_weak_side_rotation(play, shot, t0, t1, **_):
    t0, t1 = float(t0), float(t1)
    r = weak_side_rotation(play, t0, t1)
    ids_ = r['rotated'] or [w['id'] for w in r['weak']]
    out = [{'type': 'prevMarks', 'ids': ids_, 'at': t0, 't1': t1, 'color': BLUE, 'arrows': True, **_t(shot, t0, t1 + 0.8)}]
    return out


def ov_defensive_recovery(play, shot, defender, attacker, t0, t1=None, **_):
    t0 = float(t0)
    r = defensive_recovery(play, defender, attacker, t0, float(t1) if t1 else None)
    end = r['recovered_at'] if r['recovered'] else (float(t1) if t1 else play['duration'])
    return [{'type': 'defSep', 'a': attacker, 'b': defender, 'until': end, 'labelYaw': _yaw(shot, r['worst']['t']), 'color': CORAL if not r['recovered'] else GOLD, **_t(shot, t0, end + 0.3)},
            {'type': 'route', 'player': defender, 't0': t0, 't1': end, 'color': WHITE, 'trail': True, **_t(shot, t0, end + 0.3)}]


def ov_transition_advantage(play, shot, t, **_):
    t = float(t)
    r = transition_advantage(play, t)
    if not r['attackers']:
        return []
    return [{'type': 'numAdvantage', 'attackers': r['attackers'], 'defenders': r['defenders'], **_win(shot, t, 0.4, 1.6)}]


def ov_numerical_advantage(play, shot, t, r=4.5, exclude=(), **_):
    t = float(t)
    x = numerical_advantage(play, t, None if r in (None, 'none', 'all') else float(r), exclude=exclude)
    return [{'type': 'numAdvantage', 'attackers': x['attackers'], 'defenders': x['defenders'], **_win(shot, t, 0.4, 1.6)}]


def ov_pnr_coverage(play, shot, handler, screener, t_screen, **_):
    ts = float(t_screen)
    r = pnr_coverage(play, handler, screener, ts)
    f = r['features']
    return [{'type': 'defSep', 'a': handler, 'b': f['screener_def'], 'labelYaw': _yaw(shot, ts), 'color': GOLD, **_t(shot, ts - 0.4, ts + 1.6)},
            {'type': 'ring', 'player': f['screener_def'], 'color': CORAL, 'size': 0.9, 'pulse': False, **_t(shot, ts - 0.4, ts + 1.6)},
            {'type': 'floorText', 'text': r['coverage'].upper(), 'player': f['screener_def'], 'offset': [0.0, -1.3], 'yaw': _yaw(shot, ts), 'size': 0.6, 'plate': True, **_t(shot, ts, ts + 1.6)}]


def ov_open_shot_window(play, shot, shooter, **_):
    r = open_shot_window(play, shooter)
    return [{'type': 'shotWindow', 'shooter': shooter, 't0': r['t_catch'], 't1': r['t_release'], 'defender': r['closest_at_release']['id'],
             **_t(shot, r['t_catch'] - 0.2, r['t_release'] + 0.5)}]


def ov_defensive_attention(play, shot, t, ids_=None, **_):
    t = float(t)
    r = defensive_attention(play, t)
    sel = (ids_.split(',') if isinstance(ids_, str) else ids_) or [d['id'] for d in r['defenders']]
    return [{'type': 'vzVectors', 'ids': sel, 'pairs': {d['id']: d['man'] for d in r['defenders'] if d['id'] in sel and d['man']},
             'cone': 150, **_win(shot, t, 0.6, 1.6)}]


def ov_off_ball_trails(play, shot, t0, t1, n=3, **_):
    t0, t1 = float(t0), float(t1)
    r = off_ball_trails(play, t0, t1)
    return [{'type': 'route', 'player': x['id'], 't0': t0, 't1': t1, 'color': GOLD if i == 0 else WHITE, 'trail': True, 'decay': 1.6,
             **_t(shot, t0, t1 + 0.6)} for i, x in enumerate(r['trails'][:int(n)])]


def ov_potential_passing_options(play, shot, t, n=2, **_):
    t = float(t)
    r = potential_passing_options(play, t)
    out = []
    for i, o in enumerate(r['options'][:int(n)]):
        out.append({'type': 'passLane', 'src': r['passer'], 'dst': o['dst'], 'color': GOLD if i == 0 else WHITE, **_win(shot, t)})
        out.append({'type': 'ring', 'player': o['dst'], 'color': GOLD if i == 0 else WHITE, 'size': 0.9, 'pulse': i == 0, **_win(shot, t)})
    return out


def ov_court_occupancy(play, shot, t0, t1, team='O', **_):
    t0, t1 = float(t0), float(t1)
    return [{'type': 'vzField', 'mode': 'occupancy', 'team': team, 't0': t0, 'cell': 1.0, **_t(shot, t0, t1 + 0.8)}]


OV_PRESETS = {k: globals()['ov_' + k] for k in M}
