"""E2A Graphics Engine V2 / tactics: SCREENS.

Where a legal screen goes (from the DEFENDER's position and where he wants to run, never a preset spot), the path of the player who
uses it (shoulder to hip), and a legality check that works on any play file from its tracks alone.

Kinds: ball, down (pin-down), back, flare, hammer (weak-side back / flare screen on a baseline drive), stagger (two "down" screens),
elevator (two screeners close the gate), handoff.

FIBA rules used by check() (Art. 33.6-33.7, wording from the rule book, not live-verified in this container):
  the screener is stationary, both feet on the floor, inside his cylinder when contact occurs;
  a stationary opponent who cannot see the screen gets one normal step (about 0.9 m) before contact;
  against a moving opponent time and distance apply: 1 to 2 normal steps, he must be able to stop or change direction.
"""
import math

from geo import DT, HOOP, F, c, clamp, dot, cross, seg, unit, xy

CONTACT_D = 0.66          # centre to centre at contact (bodies touch, 0.55-0.75 allowed)
D_MIN, D_MAX = 0.55, 0.80
SET_MIN = 0.20            # s, feet set before contact
STILL = 0.15              # m/s
STEP_M = 0.90             # one normal step for a defender who cannot see the screen
USER_CLEAR = 0.66         # the user's centre passes this far from the screener's centre: shoulder to hip

KINDS = {'ball': dict(leave=0.45), 'down': dict(leave=0.55), 'back': dict(leave=0.60, blind=True), 'flare': dict(leave=0.60),
         'hammer': dict(leave=0.90, blind=True), 'stagger': dict(leave=0.55), 'elevator': dict(leave=0.60), 'handoff': dict(leave=0.40)}


def spot(kind, D, user, exit_, want=None, dist=None, VD=0j, angle=None):
    """centre of a legal screen on defender D (complex) who guards `user`; exit_ = where the user will go; want = where the
    defender will want to run (default: goal side of the exit). VD = the defender's velocity when the screen is hit.
    angle (ball screens) = degrees the screener stands BEHIND the defender's shoulder: 0 = flat beside him, 30-45 = the angled screen that
    sends the ball downhill, his back to the corner of the board."""
    if want is None:
        want = exit_ + unit(HOOP - exit_) * 1.0
    if dist is None:
        dist = STEP_M + 0.06 if KINDS.get(kind, {}).get('blind') else 0.92      # never in his lap: he runs into it, the screener does not
    if kind == 'ball':
        # on the side the ball will use, a little below the defender: he has to go over the top or duck under
        down = unit(D - user)
        lat = (exit_ - user) - down * dot(exit_ - user, down)
        n = unit(unit(lat) + down * (0.10 if angle is None else math.tan(math.radians(angle))))
        return D + n * dist
    n = unit(want - D)
    return D + n * dist + VD * 0.0


def shoulder(C, D, user, exit_, clear=USER_CLEAR, kind='ball', angle=None):
    """the point beside the screener where the user passes (shoulder to hip): on the side away from the defender. Off the ball he
    runs past the screener: closest point of his run, on his own side of the screener"""
    if kind in ('down', 'flare', 'stagger', 'elevator'):
        n = unit(exit_ - user) * 1j
        side_ = dot(user - C, n)
        return C + n * math.copysign(clear, side_ if abs(side_) > 0.25 else dot(C - D, n))
    away = unit(C - D)
    if angle:                                                          # angled screen: past the end of his shoulders on the user's side, then downhill
        perp = away * 1j
        perp *= math.copysign(1.0, dot(user - C, perp))
        return C + unit(perp + away * 0.45 + unit(exit_ - C) * 0.25) * clear
    n = unit(away * 0.9 + unit(user - C) * 0.55 + unit(exit_ - C) * 0.25)
    return C + n * clear


def go_round(p0, pts, C, D, clear=0.64, trigger=0.50, cap=3.6):
    """The user's path (engine curve through pts) must go round the screener C, on the side away from the defender D: adds or
    pushes out waypoints until the curve stays at least `trigger` from him. pts = [[x, y, (speed), (name)], ...]"""
    pts = [list(p) for p in pts]
    for _ in range(6):
        W = [xy(p0)] + [p[:2] for p in pts]
        path = F.catmull(W)
        i = min(range(len(path)), key=lambda i: abs(complex(*path[i][:2]) - C))
        q = complex(*path[i][:2])
        if abs(q - C) >= trigger or i in (0, len(path) - 1):
            break
        t = unit(complex(*path[min(i + 2, len(path) - 1)][:2]) - complex(*path[max(0, i - 2)][:2])) * 1j
        n = t * math.copysign(1.0, dot(C - D, t) if abs(q - C) < 0.15 else dot(q - C, t))
        w = C + n * clear
        j = min(range(1, len(W)), key=lambda j: abs(c(W[j]) - q))
        if abs(c(W[j]) - q) < 0.40 and j < len(W) - 1:                       # a waypoint is already there: push it out
            pts[j - 1][:2] = xy(w)
        else:                                                              # new waypoint between its two neighbours on the curve
            at = [min(range(len(path)), key=lambda m: abs(complex(*path[m][:2]) - c(x))) for x in W]
            j = next((m for m in range(1, len(W)) if at[m] >= i), len(W) - 1)
            pts.insert(j - 1, [*xy(w), cap])
    return pts


def user_side(C, way_point):
    """for detour(): which side of the body the user passed -> the defender who fights OVER follows on the same side"""
    def f(P):
        w = C - P
        return 1 if cross(w, way_point - P) > 0 else -1
    return f


def exit_path(kind, C, D, exit_kind, to=None):
    """default end of the screener's exit: roll / slip / short roll go to the rim front, pop goes back to the arc"""
    if to is not None:
        return c(to)
    if exit_kind in ('roll', 'slip'):
        return HOOP + unit(C - HOOP) * 1.0
    if exit_kind == 'short':
        return HOOP + unit(C - HOOP) * 3.6
    return HOOP + unit(C - HOOP) * 7.1


# ---------------------------------------------------------------- legality on a finished play
def _speed(E, t, h=0.02):
    a, b = E.pos(t - h), E.pos(t + h)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / (2 * h)


def check(play, facing=None):
    """every action of type 'screen' in the play -> [{who, on, for, set, contact, end, distance, set_for, ..., verdict, problems}]"""
    tr = {i: F.EngineTrack(w) for i, w in play['tracks'].items()}
    P = lambda i, t: complex(*tr[i].pos(t))
    meta = {(s.get('who'), round(float(s.get('set', -1)), 2)): s for s in play.get('gev2', {}).get('screens', [])}
    guards = {p['id']: p.get('guards') for p in play['players']}
    out = []
    for who, acts in (play.get('actions') or {}).items():
        for a in acts:
            if a.get('type') != 'screen':
                continue
            on = a.get('face') if a.get('face') in tr else None
            if on is None:
                continue
            t0, t1 = float(a['from']), min(float(a['to']), float(play['duration']))
            m = next((s for (w, ts), s in meta.items() if w == who and abs(ts - t0) < 0.35), {})
            prob, warn = [], []
            # arrival: last moment before t1 at which he was still moving
            n0 = int(t0 / DT)
            j = n0
            if _speed(tr[who], t0) > STILL:
                while j * DT < t1 and _speed(tr[who], j * DT) > STILL:
                    j += 1
            else:
                while j > 0 and _speed(tr[who], j * DT) <= STILL:
                    j -= 1
                j += 1
            t_set = j * DT
            # first contact after he starts to screen
            tc, dmin, tm = None, 9.0, None
            t = max(0.0, min(t0, t_set) - 0.3)
            while t <= t1 + 1e-9:
                d = abs(P(who, t) - P(on, t))
                if d < dmin:
                    dmin, tm = d, t
                if tc is None and d <= D_MAX + 0.02:
                    tc = t
                t += DT
            moving = 0.0
            t = max(t_set, (tc or t0) - 0.05)
            while t <= t1 - 0.04:
                moving = max(moving, _speed(tr[who], t))
                t += DT
            set_for = (tc - t_set) if tc is not None else None
            if tc is None:
                warn.append(f'no contact: closest {dmin:.2f} m, the screen does not touch {on}')
            else:
                if set_for < SET_MIN - 1e-6:
                    prob.append(f'not set: feet still for only {max(0, set_for):.2f} s before the contact (needs {SET_MIN})')
                if dmin < D_MIN - 0.03:
                    prob.append(f'bodies interpenetrate: {dmin:.2f} m between centres')
            if moving > STILL + 0.03:
                prob.append(f'moving screen: {moving:.2f} m/s while screening')
            # what can the defender see when the screen is set?
            man = guards.get(on)
            ball = holder_at(play, t_set)
            f = None
            look = P(ball, t_set) if ball in tr else (P(man, t_set) if man in tr else HOOP)
            f = unit(look - P(on, t_set))
            ang = math.degrees(math.acos(clamp(dot(f, unit(P(who, t_set) - P(on, t_set))), -1, 1)))
            gap = abs(P(who, t_set) - P(on, t_set))
            blind = ang > 110
            if blind and gap < STEP_M - 0.12 and tc is not None:
                prob.append(f'blind screen set {gap:.2f} m from {on}: he needs one step (0.9 m)')
            # the user goes shoulder to hip
            user = m.get('for') or man
            ud = None
            if user in tr:
                ts = [t0 - 0.2 + i * DT for i in range(int((t1 + 0.4 - t0 + 0.2) / DT))]
                ud = min(abs(P(user, t) - P(who, t)) for t in ts if 0 <= t <= play['duration'])
                if ud > 1.35 and m.get('kind') not in ('back', 'hammer', 'flare'):
                    warn.append(f'{user} passes {ud:.2f} m from the screener: not shoulder to hip')
                if ud < 0.5:
                    prob.append(f'{user} runs through his own screener ({ud:.2f} m)')
            # how did the defender get past: which side of the screener, how long he lost
            react = classify_defender(P, who, on, user, tc or t0, t1, play['duration'])
            out.append({'who': who, 'on': on, 'for': user, 'kind': m.get('kind', 'screen'), 'set': round(t_set, 2),
                        'contact': None if tc is None else round(tc, 2), 'end': round(t1, 2), 'set_for': None if set_for is None else round(set_for, 2),
                        'distance': round(dmin, 2), 'gap_at_set': round(gap, 2), 'blind': blind, 'view_angle': round(ang), 'moving': round(moving, 2),
                        'user_clearance': None if ud is None else round(ud, 2), 'defender': react,
                        'verdict': 'LEGAL' if not prob else 'ILLEGAL', 'problems': prob, 'warnings': warn})
    return out


def holder_at(play, t):
    for e in play['ball']:
        if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
            return e['player']
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            return e['to']
    return None


def classify_defender(P, who, on, user, t0, t1, dur):
    """over / under / through / stays: from the side of the screener on which the defender passed, and the distance he lost"""
    if user is None:
        return None
    a = max(0.0, t0 - 0.05)
    b = min(dur, max(t1, t0 + 0.9))
    d0, d1 = abs(P(on, a) - P(user, a)), abs(P(on, b) - P(user, b))
    C = P(who, a)
    pd, pu, t = None, None, a
    while t <= b:
        for key in (on, user):
            pass
        if pd is None and abs(P(on, t) - C) < 1.0 and abs(P(on, t) - P(on, a)) > 0.5:
            pd = P(on, t)
        t += DT
    near = min((abs(P(user, a + i * DT) - C), a + i * DT) for i in range(int((b - a) / DT) + 1))
    pu = P(user, near[1])
    how = 'stays'
    if pd is not None:
        how = 'over' if dot(pd - C, pu - C) > 0 else 'under'
    return {'how': how, 'distance_before': round(d0, 2), 'distance_after': round(d1, 2), 'lost_m': round(d1 - d0, 2)}
