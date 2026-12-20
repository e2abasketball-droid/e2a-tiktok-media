"""E2A Learn: natural RETREAT of beaten press defenders (2026-12-16, E2AL-006 V4, owner review error 02).

Owner rule (16 Dec, video 6 possession 2): the top defenders the ball has passed must NOT keep shuffling on the spot
(the press kit's alive() stance shuffles, 0.25 m back and forth every 0.26 s, read by the V3.3 body as 180-degree
turns: they spun and fell). While the offense moves they jog back toward their own basket at a moderate speed and stop
about level with the half-court line, out of the action; when the edit freezes the action they freeze with it (the
edit freezes the whole play clock, so a frozen frame of this track is a frozen body).

retreat(play, ids, t0, ...) rewrites the tracks of `ids` from their first key >= t0 on (the keys before are untouched):
  accelerate (a <= 2.0 m/s^2) -> cruise at v (default 2.6 m/s, a jog) -> brake (<= 1.6 m/s^2) -> stand at the target,
  sampled every 0.1 s. The target keeps the defender's lane (x) unless that path comes closer than `clear` m to any
  other player at any time; then the x is shifted (0.5 m steps, toward the middle first) until the path is clear.
The defender faces the ball after the stop (a 'stance' action face 'ball' from the arrival to the end).
Pure and deterministic; plays that do not call it are unchanged.
"""
import math

R4 = lambda v: round(v, 4)


def _pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return tr[-1][1], tr[-1][2]


def _profile(L, v, a_up=2.0, a_dn=1.6):
    """distance s(t) of a smooth trapezoid (cosine-eased ramps) covering L metres; returns (s(t), T)"""
    tu, td = v / a_up * 1.5, v / a_dn * 1.5          # cosine ramps: mean acceleration v / t, peak 1.57 x
    su, sd = v * tu / 2, v * td / 2
    if su + sd > L:                                   # short move: scale the cruise speed down
        k = math.sqrt(L / (su + sd))
        v, tu, td, su, sd = v * k, tu * k, td * k, su * k * k, sd * k * k
    tc = (L - su - sd) / v
    T = tu + tc + td

    def s(t):
        if t <= 0:
            return 0.0
        if t < tu:   # integral of v * (1 - cos(pi t / tu)) / 2
            return v / 2 * (t - tu / math.pi * math.sin(math.pi * t / tu))
        if t < tu + tc:
            return su + v * (t - tu)
        if t < T:
            x = t - tu - tc
            return su + v * tc + v / 2 * (x + td / math.pi * math.sin(math.pi * x / td))
        return L
    return s, T


def retreat(play, ids, t0, target_y=15.2,  # float, or {id: y}
            v=2.6, clear=1.6, xlim=6.0, face_from=None):
    """rewrite the tracks of `ids` (beaten defenders) into a retreat to target_y from their first key >= t0"""
    dur = play['duration']
    log = []
    for pid in ids:
        tr = play['tracks'][pid]
        k0 = next(i for i, k in enumerate(tr) if k[0] >= t0 - 1e-9)
        ts = tr[k0][0]
        x0, y0 = tr[k0][1], tr[k0][2]
        others = [o for o in play['tracks'] if o != pid]
        best = None
        for dx in [0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0, 2.5, -2.5, 3.0, -3.0]:
            # toward the middle first
            sx = dx if x0 <= 0 else -dx
            xt = max(-xlim, min(xlim, x0 + sx))
            ty = target_y[pid] if isinstance(target_y, dict) else target_y
            L = math.hypot(xt - x0, ty - y0)
            s, T = _profile(L, v)
            keys = []
            t = ts
            while t < dur - 1e-9:
                u = s(t - ts) / L if L > 1e-6 else 1.0
                keys.append([R4(t), R4(x0 + (xt - x0) * u), R4(y0 + (ty - y0) * u)])
                if t - ts > T:
                    break
                t += 0.1
            keys.append([R4(dur), R4(xt), R4(ty)])
            gap = min(math.hypot(kx - _pos(play['tracks'][o], kt)[0], ky - _pos(play['tracks'][o], kt)[1])
                      for kt, kx, ky in keys for o in others if o not in ids or ids.index(o) < ids.index(pid))
            if best is None or gap > best[0] + 1e-6:
                best = (gap, keys, xt, T, ty)
            if gap >= clear:
                break
        gap, keys, xt, T, ty = best
        play['tracks'][pid] = tr[:k0] + keys
        acts = play.setdefault('actions', {}).setdefault(pid, [])
        arr = ts + T if face_from is None else face_from
        # facing: the ball while he runs back is in front of him (path); after the stop he squares up to the ball
        kept = [dict(a, to=min(a['to'], R4(ts))) for a in acts if a['from'] < ts - 1e-6]
        acts[:] = kept + [{'type': 'stance', 'face': 'ball', 'from': R4(min(arr, dur)), 'to': R4(dur)}]
        log.append({'id': pid, 'from': [R4(x0), R4(y0)], 'to': [R4(xt), R4(ty)], 't0': R4(ts), 'arrive': R4(ts + T), 'min_gap': R4(gap), 'v': v})
    play.setdefault('learnMeta', {}).setdefault('retreat', []).extend(log)
    return log
