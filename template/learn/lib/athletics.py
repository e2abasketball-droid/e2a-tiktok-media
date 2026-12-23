"""E2A ATHLETIC ACCELERATION SYSTEM + DEFENSIVE HELP / RECOVERY CONTROLLERS (2026-12-16, Twirl Action V2 brief §5-8, §15-16).

Reusable by any play built on playkit / HammerPlay movers (deterministic choreography, no game simulation).

aflow(p, pid, t0, pts, profile, ...)
    velocity profile along a Catmull path that respects the PHYSICS OF THE MOVE, not a constant speed:
      * forward pass   v <= sqrt(v_prev^2 + 2 acc ds)          (explosive or progressive acceleration, per profile)
      * curvature cap  v <= sqrt(a_lat * R)                     (a curl or a turn forces a slower, shorter-stride entry)
      * backward pass  v <= sqrt(v_next^2 + 2 dec ds)          (braking BEFORE the turn / the stop, not inside it)
    so a curl decelerates into the screen, plants, and explodes out of it; a recovery sprint cannot reverse instantly.
PROFILES
    one physical profile per basketball movement (curl, cut, sprint, recovery, help, closeout, release, drift...).
help_target(...)
    E2A Defensive Help Controller: where a helper goes - between the cutter's PROJECTED position and the rim, displacement
    clamped to [dmin, dmax] from where he stands, kept clear of the cutter's line and of team-mates.
recover(...)
    E2A Defensive Recovery Controller: brake (momentum), short planted reversal, recovery sprint (curvature-capped), a
    navigation waypoint around a screener (never through him), closeout with chop-step deceleration.
"""
import math

from playkit import catmull, arclen, at_s, R4, r3

# vmax m/s, acc m/s^2 (start), dec m/s^2 (braking), alat m/s^2 (lateral grip in a turn), vmin (never slower while moving)
PROFILES = {
    'curl':      {'vmax': 5.8, 'acc': 6.5, 'dec': 6.5, 'alat': 9.0, 'vmin': 1.5},   # O2: approach, short strides at the screen, explode
    'cut':       {'vmax': 5.8, 'acc': 7.0, 'dec': 6.5, 'alat': 8.5, 'vmin': 1.0},
    'sprint':    {'vmax': 6.5, 'acc': 6.0, 'dec': 6.0, 'alat': 9.0, 'vmin': 1.0},
    'release':   {'vmax': 5.4, 'acc': 7.5, 'dec': 6.0, 'alat': 7.0, 'vmin': 0.8},   # screener: legal release, plant, rotate, go
    'help':      {'vmax': 4.2, 'acc': 8.0, 'dec': 7.0, 'alat': 6.0, 'vmin': 0.5},   # explosive push off the outside foot, short
    'recovery':  {'vmax': 6.2, 'acc': 6.0, 'dec': 6.5, 'alat': 7.0, 'vmin': 0.6},   # must overcome momentum: slower start
    'closeout':  {'vmax': 5.0, 'acc': 5.5, 'dec': 7.5, 'alat': 6.0, 'vmin': 0.4},   # sprint then chop steps (strong braking)
    'trail':     {'vmax': 5.4, 'acc': 6.0, 'dec': 6.0, 'alat': 7.0, 'vmin': 0.8},   # chaser on the hip of a cutter
    'drift':     {'vmax': 1.6, 'acc': 2.5, 'dec': 2.5, 'alat': 3.0, 'vmin': 0.25},  # purposeful small adjustments off the ball
    'finish':    {'vmax': 5.0, 'acc': 5.0, 'dec': 4.0, 'alat': 7.0, 'vmin': 1.5},   # attacking the rim with the ball coming
}


def _curv_radius(path, S, s, h=0.25):
    a, b, c = at_s(path, S, max(0.0, s - h)), at_s(path, S, s), at_s(path, S, min(S[-1], s + h))
    ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
    area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    if area2 < 1e-6 or ab * bc * ca < 1e-9:
        return 1e9
    return ab * bc * ca / (2 * area2)


def speed_profile(path, S, v0, v_end, prof, ds=0.02):
    L = S[-1]
    n = max(2, int(L / ds) + 1)
    ss = [L * i / (n - 1) for i in range(n)]
    raw = [min(prof['vmax'], math.sqrt(prof['alat'] * _curv_radius(path, S, s, h=0.4))) for s in ss]
    w = max(1, int(0.35 / ds))                 # spline curvature is noisy: a turn is judged over ~0.7 m of path (one stride pair)
    cap = [min(raw[max(0, i - w):i + w + 1]) * 0.5 + sum(raw[max(0, i - w):i + w + 1]) / len(raw[max(0, i - w):i + w + 1]) * 0.5 for i in range(n)]
    v = [0.0] * n
    v[0] = v0 if v0 > 0 else 0.0               # the run continues at the speed he already has (no step in speed)
    for i in range(n):
        if ss[i] < max(0.6, v0 * v0 / (2 * prof['dec'])) and cap[i] < v0:
            cap[i] = max(cap[i], v0 - (v0 - cap[i]) * ss[i] / max(0.6, v0 * v0 / (2 * prof['dec'])))   # brake progressively into an early turn
    for i in range(1, n):
        d = ss[i] - ss[i - 1]
        v[i] = min(cap[i], math.sqrt(v[i - 1] ** 2 + 2 * prof['acc'] * d))
    v[-1] = min(v[-1], v_end)
    for i in range(n - 2, -1, -1):
        d = ss[i + 1] - ss[i]
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * prof['dec'] * d))
    vmin = prof['vmin']
    return ss, [max(x, vmin if 0 < i < n - 1 else max(x, 0.25)) for i, x in enumerate(v)]


def aflow(p, pid, t0, pts, profile, v0=0.0, v_end=0.0, hold_ball=False, dribble=True, lead=0.0, over=0.0, tag=None):
    """curvature- and momentum-aware run (see module doc). Returns (t_end, v_end, peak)."""
    prof = PROFILES[profile] if isinstance(profile, str) else profile
    mv = p.m[pid]
    if abs(t0 - mv.t) < 0.01:
        t0 = mv.t
    mv.hold(t0)
    pts = [tuple(q) for q in pts]
    if lead > 0 and len(mv.wp) > 2:
        b = mv.wp[-1]
        a = next((w for w in reversed(mv.wp) if math.hypot(w[1] - b[1], w[2] - b[2]) > 0.08), mv.wp[0])
        dx, dy = b[1] - a[1], b[2] - a[2]
        L0 = math.hypot(dx, dy)
        if L0 > 1e-4:
            pts = [(mv.pos[0] + dx / L0 * lead, mv.pos[1] + dy / L0 * lead)] + pts
    path = catmull([mv.pos] + pts)
    S = arclen(path)
    ss, vs = speed_profile(path, S, v0, v_end, prof)
    keys, t = [], t0
    last = t0
    for i in range(1, len(ss)):
        dsg = ss[i] - ss[i - 1]
        vm = max(0.25, 0.5 * (vs[i] + vs[i - 1]))
        t += dsg / vm
        if t - last >= 0.02 - 1e-9 or i == len(ss) - 1:
            q = at_s(path, S, ss[i])
            keys.append([R4(t), R4(q[0]), R4(q[1])])
            last = t
    if over > 0 and len(keys) > 1:
        a, b = keys[-2], keys[-1]
        h = max(1e-3, b[0] - a[0])
        keys.append([R4(t + over), R4(b[1] + (b[1] - a[1]) / h * over), R4(b[2] + (b[2] - a[2]) / h * over)])
    mv.raw(keys)
    peak = max(vs)
    mv.moves.append({'kind': 'run', 't0': r3(t0), 't1': r3(t), 'L': r3(S[-1]), 'peak': r3(peak),
                     'tag': tag or f'aflow:{profile if isinstance(profile, str) else "custom"}', 'profile': profile if isinstance(profile, str) else 'custom'})
    if hold_ball and pid == p.holder:
        p._hold_to(t0)
        p.ball.append({'type': 'hold', 'player': pid, 'from': r3(t0), 'to': r3(t), 'dribble': dribble})
        p.tb = r3(t)
        if dribble:
            p.dribbles.append((pid, r3(t0), r3(t)))
    return r3(t), vs[-1], peak


def _seg_dist(q, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L2 = ax * ax + ay * ay or 1e-9
    u = max(0.0, min(1.0, ((q[0] - a[0]) * ax + (q[1] - a[1]) * ay) / L2))
    return math.hypot(q[0] - a[0] - u * ax, q[1] - a[1] - u * ay)


def help_target(p, helper, cutter, t_commit, rim=(0.0, 1.575), look=0.6, frac=0.38, dmin=1.0, dmax=1.5, avoid=(), clear=0.85):
    """E2A Defensive Help Controller. The helper reacts to where the cutter is GOING (his position `look` s ahead on his
    own track), not where he was: candidate = point on the line projected cutter -> rim at `frac` of the way (between the
    cutter and the basket, on his route), then the displacement from the helper's current spot is clamped to
    [dmin, dmax] metres along the same direction; finally pushed away from team-mates closer than `clear` at arrival.
    Returns (target, info) - info carries the geometry for the event map / QC."""
    h0 = p.m[helper].at(t_commit)
    cf = p.m[cutter].at(t_commit + look)
    cand = (cf[0] + (rim[0] - cf[0]) * frac, cf[1] + (rim[1] - cf[1]) * frac)
    dx, dy = cand[0] - h0[0], cand[1] - h0[1]
    d = math.hypot(dx, dy) or 1e-6
    k = max(dmin, min(dmax, d)) / d
    tgt = [h0[0] + dx * k, h0[1] + dy * k]
    for o in avoid:
        q = p.m[o].at(t_commit + look + 0.3)
        e = math.dist(q, tgt)
        if e < clear:
            ux, uy = (tgt[0] - q[0]) / (e or 1e-6), (tgt[1] - q[1]) / (e or 1e-6)
            tgt = [q[0] + ux * clear, q[1] + uy * clear]
    info = {'helper_start': [r3(h0[0]), r3(h0[1])], 'cutter_projected': [r3(cf[0]), r3(cf[1])], 'look_s': look,
            'target': [r3(tgt[0]), r3(tgt[1])], 'displacement_m': r3(math.dist(h0, tgt))}
    return tuple(tgt), info


def recover(p, pid, t_recog, screener, around, closeout_to, brake=0.12, plant=0.1, v_close=0.5, side_clear=0.78):
    """E2A Defensive Recovery Controller: after a committed help the defender (1) recognises the new threat at t_recog,
    (2) the momentum of the help is already spent (the help aflow ends at ~0 m/s) - he plants for `plant` s (reversal),
    (3) recovery sprint toward the screener's body, (4) navigates `around` it (waypoints at >= side_clear from the
    screener - never through him), (5) closes out with chop steps (closeout profile, strong braking) to `closeout_to`.
    Returns dict of event times."""
    mv = p.m[pid]
    t0 = max(t_recog + brake, mv.t + 0.02)
    mv.hold(r3(t0 + plant))
    for w in around:
        q = p.m[screener].at(t0 + 0.8)
        assert math.dist(w, q) >= side_clear - 0.05, ('recover: waypoint inside the screener', w, q)
    t_go = r3(t0 + plant)
    t_nav, v_nav, _ = aflow(p, pid, t_go, list(around), 'recovery', v0=0.0, v_end=2.6, tag='RECOVERY: plants, reverses, sprints and navigates the screen')
    t_cl, _, _ = aflow(p, pid, t_nav, [tuple(closeout_to)], 'closeout', v0=v_nav, v_end=v_close, tag='CLOSEOUT: chop steps, high hand')
    return {'recognise': r3(t_recog), 'plant': r3(t0), 'go': t_go, 'around': t_nav, 'closeout_end': t_cl}
