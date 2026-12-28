"""Defence, close-outs, size-ups and waiting: what a coach asks for on top of the captured legs (V2.1). Everything is read from the play (who has the ball, who
is where, how fast), never per play.

paths(...)     small changes of the authored tracks: a handler who stands sizes his man up (weight shifts, a jab), his defender answers 0.2 s later, somebody who
               waits takes a small step now and then, a close-out runs while the pass flies and brakes at the end
read(...)      situation of every player per frame: on the ball, helping, closing out, recovering, off the ball, waiting; where his chest and his eyes go
posture(...)   hips and trunk for that situation, before the foot lock (the leg IK bends the knees)
arms(...)      the hands: one mirrors the ball, one in the passing lane; pointing at ball and man; a high hand at the end of a close-out; ready hands
"""
import os

import numpy as np

from mx import gauss, qmul, smooth01, unit, wrap, yaw_of
from plan import FPS, RIM, bump, dilate

REACT = 11              # frames (0.18 s) between a move of the ball and the answer of a defender


class Guard:
    """one player: weights (n,) 0..1"""


# ------------------------------------------------------------------------------------------------ who does what

def owner(play, n):
    """per frame: who has the ball, or (from the reaction to a pass on) who is going to have it; None while a shot flies"""
    out = [None] * n
    F = lambda t: int(round(t * FPS))                    # noqa: E731
    for e in play['ball']:
        if e['type'] == 'hold':
            for f in range(max(0, F(e['from'])), min(n, F(e['to']) + 1)):
                out[f] = e['player']
        elif e['type'] == 'pass':
            for f in range(max(0, F(e['t0'])), min(n, F(e['t1']) + 1)):
                out[f] = e['from'] if f < F(e['t0']) + REACT else e['to']
    return out


def track_speed(x, s=4):
    return np.linalg.norm(np.gradient(gauss(x, s), axis=0), axis=1) * FPS


def closeouts(play, tr, n):
    """[(defender, receiver, frame of the release, frame of the catch, frame of the arrival)]: the defender who ends nearest to the receiver of a pass and was far away"""
    team = {p['id']: p['team'] for p in play['players']}
    out = []
    for e in play['ball']:
        if e['type'] != 'pass' or e.get('lob') or e.get('style') == 'handoff' or e['to'] not in tr:
            continue
        r, f0, f1 = e['to'], int(round(e['t0'] * FPS)), int(round(e['t1'] * FPS))
        if f1 >= n - 6:
            continue
        w = slice(f1, min(n, f1 + 48))
        best = None
        for k in tr:
            if team[k] == team[r]:
                continue
            d = np.linalg.norm(tr[k] - tr[r], axis=1)
            if d[f0] < 1.7 or d[w].min() > 2.6 or d[f0] - d[w].min() < 0.8:
                continue
            if best is None or d[w].min() < best[0]:
                v = track_speed(tr[k])
                a = f1 + int(np.argmin(d[w]))
                e_ = slice(max(f0 + 8, f1 - 12), a + 1)
                slow = np.where((v[e_] < 1.0) & (d[e_] < d[w].min() + 0.9))[0]                  # a pause on the way is not the arrival
                near = np.where(d[e_] < d[w].min() + 0.25)[0]
                arr = max(f0 + 8, f1 - 12) + int(min(slow[0] if len(slow) else 999, near[0] if len(near) else 999, a - max(f0 + 8, f1 - 12)))
                best = (float(d[w].min()), k, arr)
        if best:
            out.append((best[1], r, f0, f1, best[2]))
    return out


def chasing(H, x, n):
    """(n,) 1 while the man with the ball (H) runs and this defender is level with him or behind: he is beaten and has to sprint"""
    v = np.gradient(gauss(H, 5), axis=0) * FPS
    s = np.linalg.norm(v, axis=1)
    ahead = ((x - H) * v).sum(1) / np.maximum(s, 1e-6)
    return smooth01((s - 2.2) / 1.0) * smooth01((0.30 - ahead) / 0.30)


def read(play, tr, ball, n):
    """{player: Guard}"""
    team = {p['id']: p['team'] for p in play['players']}
    man = {p['id']: p.get('guards') for p in play['players']}
    own = owner(play, n)
    shots = [int(round(e['t0'] * FPS)) for e in play['ball'] if e['type'] in ('shot', 'layup')]
    over = np.zeros(n)
    if shots:
        over = smooth01((np.arange(n) - shots[-1] - 4) / 24)
    sm = lambda x, s=8: np.clip(gauss(np.asarray(x, float)[:, None], s)[:, 0], 0, 1)           # noqa: E731
    pos = {k: gauss(v, 3) for k, v in tr.items()}
    H = np.array([pos[o][f] if o is not None else ball[f, :2] for f, o in enumerate(own)])       # where the danger is
    H = gauss(H, 3)
    drive = track_speed(H, 6)
    out = {}
    cl = closeouts(play, tr, n)
    foes = [k for k in tr if team[k] == 'X']
    dist = {k: np.linalg.norm(pos[k] - H, axis=1) for k in foes}
    for i, k in enumerate(sorted(tr)):
        g = Guard()
        g.i, g.team, g.speed = i, team[k], track_speed(tr[k])
        g.habit = Habit(k, team[k])
        g.run = smooth01((g.speed - 3.0) / 1.2)
        g.over = over
        g.close, g.high, g.arrive = np.zeros(n), np.zeros(n), []
        if team[k] == 'X':
            d = dist[k]
            mine = np.array([o == man[k] for o in own], float)
            first = np.array([min(foes, key=lambda x: dist[x][f]) == k for f in range(n)], float)
            g.on = sm(np.where(own_ok(own), np.maximum(mine * (d < 3.2), first * (d < 1.9)), 0), 7)
            to = (H - pos[k]) / np.maximum(d, 1e-6)[:, None]
            v = np.gradient(gauss(tr[k], 4), axis=0) * FPS
            closing = (v * to).sum(1)
            rim = np.linalg.norm(H - RIM, axis=1)
            g.help = sm((1 - mine) * (d < 5.0) * (rim < 7.2) * ((closing > 0.5) | (d < 2.4)), 8) * (1 - g.on)
            g.off = np.clip(1 - g.on - g.help, 0, 1)
            g.chase = sm(np.maximum(mine, first) * (d < 3.5) * chasing(H, pos[k], n) * smooth01((g.speed - 1.0) / 0.8), 7)
            g.run = np.maximum(g.run, 0.85 * g.chase)
            g.near = 1 - smooth01((d - 4.0) / 3.5)                    # how alert he is off the ball
            for c, r, f0, f1, arr in cl:
                if c == k:
                    g.close = np.maximum(g.close, bump(n, f0 + 8, arr + 8, 10, 16))
                    g.high = np.maximum(g.high, bump(n, arr - 10, arr + 14, 16, 22))
                    g.arrive.append((f0, f1, arr, r))
            g.dir, g.dist, g.drive = to, d, drive
            m = pos.get(man[k])
            g.man = unit(m - pos[k]) if m is not None else to
        out[k] = g
    return out


def own_ok(own):
    return np.array([o is not None for o in own])


# ------------------------------------------------------------------------------------------------ small changes of the authored paths

SPRINT = 4.6            # m/s, top speed of a close-out over a few metres
BRAKE = 26              # frames in which he comes from that speed to his stance


def still_spans(x, least, lim=0.12):
    """[(from, to)] frames in which a track stands for at least `least` frames"""
    c = np.concatenate([[0], (track_speed(x, 3) < lim).astype(int), [0]])
    d = np.diff(c)
    return [(a, b) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if b - a >= least]


def closeout_path(x, f0, f1, arr):
    """the same way run like a close-out: he goes as the ball leaves, sprints while it flies, brakes over the last half second and is there up to 0.25 s earlier.
    Same place before the release and from the authored arrival on"""
    n = len(x)
    e = min(n - 1, arr + 14)
    a = max(0, f0 + 3)
    if e - a < 30:
        return x
    p = gauss(x, 2)
    ds = np.linalg.norm(np.diff(p[a:e + 1], axis=0), axis=1)
    S = np.concatenate([[0], np.cumsum(ds)])
    if S[-1] < 1.0:
        return x
    v0, ve = ds[:3].mean() * FPS, ds[-3:].mean() * FPS
    f = np.arange(e - a + 1)

    def way(E, vp):
        u, d = smooth01(f / 20.0), smooth01((f - (E - BRAKE)) / BRAKE)
        v = (v0 * (1 - u) + vp * u) * (1 - d) + ve * d
        return np.concatenate([[0], np.cumsum(0.5 * (v[1:] + v[:-1]) / FPS)])
    best = None
    for E in range(e - a, max(34, e - a - 16, f1 + 6 - a) - 1, -2):                       # as early as he can without running faster than SPRINT
        lo, hi = 0.0, 12.0
        for _ in range(30):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if way(E, m)[-1] < S[-1] else (lo, m)
        if best is None or hi <= SPRINT:
            best = (E, hi)
    if best is None:                                                                        # flight ends after the authored arrival: nothing to retime
        return x
    s = np.minimum(way(*best), S[-1])
    s = s * S[-1] / max(s[-1], 1e-6)
    out = x.copy()
    out[a:e + 1] = np.stack([np.interp(s, S, p[a:e + 1, i]) for i in (0, 1)], 1)
    w = smooth01((np.arange(n) - a + 6) / 12) * smooth01((e + 8 - np.arange(n)) / 12)
    return gauss(x * (1 - w[:, None]) + out * w[:, None], 2.5)


def plant_pass(x, f0, dip=0.36):
    """somebody who passes on the run brakes for it: slower round the release, faster before and after, the same way, the same place at the release. Without it a
    third step falls between gather and release (a travel), or he hangs in the air until the ball is gone"""
    n = len(x)
    f = np.arange(n)
    a, b = f0 - 80, f0 + 54
    v = track_speed(x)[max(0, f0 - 6):f0 + 4].mean()
    d = dip * float(smooth01((v - 1.5) / 1.5))
    if a < 2 or b > n - 3 or d < 0.05:
        return x
    rate = 1 - d * bump(n, f0 - 11, f0 + 3, 16, 18)
    for u, w, g0, g1 in ((a, f0, a + 2, f0 - 26), (f0, b, f0 + 22, b - 2)):               # the lost frames come back over the rest of the way
        more = bump(n, g0 + 12, g1 - 12, 12, 12)
        more[:u] = more[w:] = 0
        rate = rate + more * ((1 - rate)[u:w].sum() / max(more[u:w].sum(), 1e-6))
    t = np.where(f < a, f, 0).astype(float)
    t[a:] = a + np.concatenate([[0], np.cumsum(rate[a:-1])])
    t = np.where(f > b, f, t)
    return gauss(np.stack([np.interp(t, f, x[:, i]) for i in (0, 1)], 1), 1.5)


def beats(r, a, b, first, step, kinds, other=1.0):
    """[(frame, lateral, forward)] poses of a man who works on the spot between frames a and b, never the same one twice in a row; the last one is zero.
    other = how often he goes to the other side"""
    f, out, side, last = a + first, [], 1 if r.random() < 0.5 else -1, -1
    while f < b - 26:
        i = int(r.integers(len(kinds) - (last >= 0)))
        i += last >= 0 and i >= last
        out.append((f, side * kinds[i][0], kinds[i][1]))
        side, last = -side if r.random() < other else side, i
        f += int(step * r.uniform(0.85, 1.2))
    return out


def spline(n, a, b, keys, lag=0, move=16):
    """offsets (n, 2) that go to every key within `move` frames and hold there; zero outside [a, b]"""
    x = np.zeros((n, 2))
    f = np.arange(n)
    last = np.zeros(2)
    for t, u, v in keys:
        w = smooth01((f - t - lag) / move)[:, None]
        x = x + w * (np.array([u, v]) - last)
        last = np.array([u, v])
    end = smooth01((b - 6 - f) / 26)[:, None]
    return gauss(x * end, 3)


SIZE_UP = ((0.22, 0.00), (0.27, 0.05), (0.16, 0.20), (0.24, -0.07), (0.10, 0.24))         # lateral, forward (m): weight shifts, a hesitation, a jab
WAIT = ((0.10, 0.02), (0.16, -0.05), (0.06, 0.12), (0.13, 0.08))


def paths(play, tr, n, hits=(), sets=None, own=None):
    """tracks of plan.plan_paths with the small life a coach expects. Never more than 0.3 m from the authored place, zero at passes, catches, shots and screens"""
    team = {p['id']: p['team'] for p in play['players']}
    man = {p['id']: p.get('guards') for p in play['players']}
    out = {k: v.copy() for k, v in tr.items()}
    for k, r, f0, f1, arr in closeouts(play, tr, n):
        if not any(h == k and f0 - 60 < c < arr + 20 for _, h, _, _, c in hits):       # a man who is being screened keeps the way that screening.py knows
            out[k] = closeout_path(out[k], f0, f1, arr)
    for e in play['ball']:
        if e['type'] == 'pass' and e.get('style') != 'handoff' and e['from'] in out:
            k = e['from']
            x = plant_pass(out[k], int(round(e['t0'] * FPS)))
            for o in out:                               # earlier on his way he must not come nearer to anybody than the play says
                if o != k:
                    v = x - out[o]
                    need = np.clip(np.minimum(np.linalg.norm(out[k] - out[o], axis=1), 0.95) - np.linalg.norm(v, axis=1), 0, 0.14)
                    if need.max() > 0.01:
                        x = x + unit(gauss(unit(v), 7)) * gauss(dilate(need, 5)[:, None], 6)
            out[k] = x
    keep = {k: [] for k in tr}                          # frames at which somebody has to be exactly where the play says
    for e in play['ball']:
        for who, t in ((e.get('from'), 't0'), (e.get('to'), 't1'), (e.get('player'), 't0'), (e.get('player'), 't1')):
            if isinstance(who, str) and who in keep and t in e:
                keep[who].append(int(round(e[t] * FPS)))
    for s_, k, _, _, c in hits:
        keep[s_].append(c); keep[k].append(c)
    for i, k in enumerate(sorted(tr)):
        for a, b in (sets or {}).get(k, ()):
            keep[k] += list(range(a, b, 20)) + [b]
    drib = {k: np.zeros(n, bool) for k in tr}
    for e in play['ball']:
        if e['type'] == 'hold':
            drib[e['player']][int(e['from'] * FPS):int(e['to'] * FPS) + 1] = True
    dribs = {k: np.zeros(n, bool) for k in tr}                     # holds with a dribble (a live ball): the size-up stays there
    for e in play['ball']:
        if e['type'] == 'hold' and e.get('dribble'):
            dribs[e['player']][int(e['from'] * FPS):int(e['to'] * FPS) + 1] = True
    pivot = bool(play.get('pivotLock')) or os.environ.get('GEV2_PIVOT_LOCK') == '1'
    for i, k in enumerate(sorted(tr)):
        r = np.random.default_rng(5200 + i)
        for a, b in still_spans(tr[k], 54):
            cut = [a] + sorted(f for f in keep[k] if a - 30 < f < b + 30) + [b]
            for u, v in zip(cut, cut[1:]):
                u, v = max(a, u + (0 if u == a else 34)), min(b, v - (0 if v == b else 40))
                if v - u < 54:
                    continue
                if drib[k][u:v].mean() > 0.9 and pivot and not dribs[k][u:v].any():
                    continue                            # PIVOT LOCK: a standing holder who only looks for the pass keeps his feet (no jab, no answer)
                if pivot and (drib[k][u:v] & ~dribs[k][u:v]).mean() > 0.5:
                    continue                            # PIVOT LOCK (E2AL-011 V7): he picked up his dribble and stands: dead ball, no size-up steps (travel)
                if drib[k][u:v].mean() > 0.9:           # he sizes his man up, his man answers
                    foe = [x for x in tr if man.get(x) == k]
                    look = tr[foe[0]][u] - tr[k][u] if foe else RIM - tr[k][u]
                    fw = unit(look)
                    key = beats(r, u, v, -12 if u == 0 else 8, 31, SIZE_UP)
                    room = float(smooth01((min(np.linalg.norm(tr[x][u:v] - tr[k][u:v], axis=1).min() for x in foe) - 0.95) / 0.3)) if foe else 1.0
                    key = [(t, lat, min(fwd, 0.26 * room)) for t, lat, fwd in key]              # no jab into a man who stands near
                    for who, lag, share in [(k, 0, 1.0)] + [(x, REACT + 2, 0.85) for x in foe]:
                        o = spline(n, u, v + (lag if who != k else 0), key, lag, 15 if who == k else 17)
                        if who != k and np.linalg.norm(tr[who][min(v, n - 1)] - tr[who][u]) > 0.05:
                            o *= smooth01((v - np.arange(n)) / 20)[:, None]
                        lf = np.array([-fw[1], fw[0]])
                        out[who] = out[who] + share * (o[:, :1] * lf + o[:, 1:] * fw * (1.0 if who == k else 1.1))
                elif team[k] == 'O' and not drib[k][u:v].any():           # he waits: small steps, everybody in his own time
                    first = int(74 * (0.618 * i % 1)) + int(r.integers(0, 8))
                    fw = unit(np.array([0, 4.5]) - tr[k][u])
                    lf = np.array([-fw[1], fw[0]])
                    o = spline(n, u, v, beats(r, u, v, first + (-16 if u == 0 else 4), 74, WAIT, 0.8), 0, 22)
                    out[k] = out[k] + o[:, :1] * lf + o[:, 1:] * fw
    keep_room(play, out, team, hits, n)
    return out


def keep_room(play, out, team, hits, n, dmin=1.04, most=0.12, side=0.94):
    """a low wide stance needs more floor than a standing man: a defender keeps about a metre to the man with the ball (moved `most` m at the utmost; changes `out`).
    Not at screens and not in the last 0.8 s before a shot (plan.py has its own distances there)"""
    f = np.arange(n)
    shots = [int(round(e['t0'] * FPS)) for e in play['ball'] if e['type'] in ('shot', 'layup')]
    late = np.zeros(n)
    for t in shots:
        late = np.maximum(late, smooth01((f - t + 66) / 20))
    for o in [k for k in out if team[k] != 'X']:
        has = np.zeros(n)
        for e in play['ball']:
            if e['type'] == 'hold' and e['player'] == o:
                has[int(e['from'] * FPS):int(e['to'] * FPS) + 1] = 1
        if not has.any():
            continue
        has = np.clip(gauss(dilate(has, 6)[:, None], 6)[:, 0], 0, 1) * (1 - late)
        for k in [x for x in out if team[x] == 'X']:
            w = has.copy()
            for _, h, _, _, c in hits:
                if h == k:
                    w = w * (1 - bump(n, c - 34, c + 44, 20, 24))
            v = out[k] - out[o]
            need = np.clip(dmin - np.linalg.norm(v, axis=1), 0, most) * w
            if need.max() > 0.004:
                out[k] = out[k] + unit(gauss(unit(v), 7)) * gauss(dilate(need, 6)[:, None], 7)
    # defenders side by side do not stand on each other's feet: who stands makes room for who runs, who is far from the ball for who is near it
    own = owner(play, n)
    foes = sorted(k for k in out if team[k] == 'X')
    at = gauss(np.array([out[o][f] if o in out else (0.0, 0.0) for f, o in enumerate(own)]), 6)
    slow = {k: 1 - smooth01((track_speed(out[k]) - 1.2) / 1.0) for k in foes}
    easy = {k: 0.02 + slow[k] * (0.15 + smooth01((np.linalg.norm(out[k] - at, axis=1) - 1.0) / 2.5)) for k in foes}
    fight = {k: np.max([bump(n, c - 34, c + 44, 20, 24) for _, h, _, _, c in hits if h == k] + [np.zeros(n)], axis=0) for k in foes}
    D = {k: np.zeros((n, 2)) for k in foes}
    end = smooth01((f - shots[-1] + 24) / 20) if shots else np.zeros(n)          # from the last shot on nobody has to hold his place: more room
    for _ in range(10):
        add = {k: np.zeros((n, 2)) for k in foes}
        for i, a in enumerate(foes):
            for b in foes[i + 1:]:
                v = out[a] + D[a] - out[b] - D[b]
                need = np.clip(side + 0.16 * end - np.linalg.norm(v, axis=1), 0, 0.2) * np.maximum(slow[a], slow[b]) * (1 - np.maximum(fight[a], fight[b]))
                if need.max() > 0.005:
                    push = unit(v) * need[:, None]
                    x = (easy[a] / (easy[a] + easy[b]))[:, None]
                    add[a] += x * push
                    add[b] -= (1 - x) * push
        for k in foes:
            D[k] = D[k] + 0.7 * add[k]
            D[k] = D[k] * np.minimum(1, (0.18 + 0.12 * end) / np.maximum(np.linalg.norm(D[k], axis=1), 1e-6))[:, None]
    for k in foes:
        if np.abs(D[k]).max() > 0.004:
            out[k] = out[k] + gauss(D[k], 8)


# ------------------------------------------------------------------------------------------------ hips and trunk, before the foot lock

HIP = dict(on=0.765, help=0.795, off=0.815, high=0.80, run=0.90, move=0.045)             # pelvis height as a share of standing
LEAN = dict(on=27.0, help=24.0, off=22.0, high=14.0, run=15.0, move=-2.0)               # trunk against the vertical, degrees


def _mix(g, tab):
    """target of a table for the situation of a defender, per frame"""
    x = tab['on'] * g.on + tab['help'] * g.help + tab['off'] * g.off
    x = x + tab['move'] * smooth01((g.speed - 0.9) / 1.6)
    x = x * (1 - g.run) + tab['run'] * g.run
    return x * (1 - g.high) + tab['high'] * g.high


def posture(rig, qc, hips, q, busy):
    """knees bent, chest over the knees: lowers a pelvis that is too high and leans (or raises) the trunk. Never lifts him. busy (n,) 1 = another layer works here"""
    from engine import IX, athletic, fk
    g, sc = q.guard, q.sc
    if g.team != 'X':
        return qc, hips
    H = rig.head[IX['hips']][2] * sc
    w = np.clip((1 - busy) * (1 - 0.85 * g.over), 0, 1)
    far = (1 - g.near) * g.off
    tz = (_mix(g, HIP) + 0.05 * far + g.habit.hip) * H
    z = hips[:, 2]
    slow = gauss(z[:, None], 12)[:, 0]
    drop = gauss(np.maximum(0, z - (tz + 0.45 * (z - slow)))[:, None], 4)[:, 0] * w
    P = fk(rig, qc, hips, sc)
    y = yaw_of(qc[:, 0])
    fw = np.stack([np.cos(y), np.sin(y)], -1)
    up = P[:, IX['neck']] - P[:, 0]
    now = np.arctan2((up[:, :2] * fw).sum(-1), up[:, 2])
    tl = np.radians(_mix(g, LEAN) - 7 * far + g.habit.lean)
    add = gauss(np.clip(tl - now, np.radians(-9), np.radians(20))[:, None], 7)[:, 0] * w
    qc, hips = athletic(rig, qc, hips, 1.0, drop, add)
    hips[:, :2] -= fw * (0.10 * sc * np.sin(np.clip(add, 0, 1)))[:, None]                 # the hips go back: the weight stays over the feet
    return qc, hips


# ------------------------------------------------------------------------------------------------ hands

#         hand of the ball: height, share;   other hand: height, outward, share;   fingers curl    -> how somebody holds his arms, off the ball and on it
HABITS = ((0.10, 0.02, -0.12, 0.00, 0.00, 0.20),                                # one hand up at the ball, the other one low in the lane
          (-0.06, -0.04, 0.08, 0.06, -0.02, 0.26),                              # both at the height of the belly, loose
          (0.04, 0.05, -0.02, -0.05, -0.05, 0.18),                              # hands together in front of the chest
          (-0.14, 0.03, 0.12, 0.03, 0.03, 0.30),                                # low hand at the ball, the other one up
          (0.14, 0.00, 0.10, 0.09, 0.03, 0.16))                                 # a big man: both hands high and a little wider


class Habit:
    """how a player does what everybody does, from his number and his team: 1 = the small quick guard .. 5 = the big man"""

    def __init__(self, k, team):
        num = max(1, min(5, int(''.join(c for c in k if c.isdigit()) or 3)))
        r = np.random.default_rng(700 + 10 * num + (team == 'X'))
        self.big = (num - 1) / 4.0                                              # 0 guard .. 1 centre
        self.hip = 0.040 * (self.big - 0.45) + float(r.uniform(-0.008, 0.008))   # share of standing: guards sit lower
        self.lean = 4.0 * (0.5 - self.big) + float(r.uniform(-2, 2))             # degrees: a guard is over his knees, a big man more upright
        self.wide = 0.035 * (self.big - 0.35) + float(r.uniform(-0.01, 0.01))    # m, half of the base
        self.step = int(round(8.6 + 2.6 * self.big + r.uniform(-0.3, 0.3)))      # frames between two short steps
        self.hands = np.array(HABITS[num - 1])


def drift(r, n, f):
    """slow signal without a period, about -1..1"""
    t = np.arange(n) / FPS
    s = 0
    for _ in range(3):
        s = s + r.uniform(0.6, 1.0) * np.sin(2 * np.pi * f * r.uniform(0.6, 1.5) * t + r.uniform(0, 6.28) + np.sin(2 * np.pi * 0.13 * t + r.uniform(0, 6.28)))
    return s / 1.9


def off_ball(S, way, share, L, ball, gap=0.32):
    """(way, share) of an arm whose palm stays `gap` (m) away from the centre of the ball: a hand near it, never in it"""
    T = S + unit(way) * (share * L + 0.09)[:, None]
    v = T - ball
    d = np.linalg.norm(v, axis=1)
    push = gauss(dilate(np.maximum(0, gap - d), 4)[:, None], 3)
    if push.max() < 1e-3:
        return way, share
    b = unit(ball - S)
    side = v - (v * b).sum(1)[:, None] * b                                       # to the side on which the palm is, and back towards the shoulder: never through the ball
    T = T + unit(0.5 * side / np.maximum(np.linalg.norm(side, axis=1), 0.05)[:, None] - 0.8 * b) * push * 1.25
    u = T - S
    m = np.linalg.norm(u, axis=1)
    return u / np.maximum(m, 1e-6)[:, None], np.clip((m - 0.09) / L, 0.40, 0.96)


def arms(rig, qc, hips, q, ball, busy):
    """hands of a defender. busy (n,) 1 = another layer has them (screens, contests, V3.3 arms)"""
    from behave import UP_SIDE, reach
    from engine import IX, fk
    g, sc, n = q.guard, q.sc, len(qc)
    if g.team != 'X':
        return qc
    r = np.random.default_rng(4100 + g.i)
    free = np.clip((1 - busy) * (1 - 0.9 * g.over), 0, 1)
    P = fk(rig, qc, hips, sc)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 5)[:, 0]
    fw, lf = np.stack([np.cos(cy), np.sin(cy), 0 * cy], -1), np.stack([-np.sin(cy), np.cos(cy), 0 * cy], -1)
    zz = np.array([0, 0, 1.0])
    c = lambda x: np.asarray(x, float)[:, None]                                            # noqa: E731
    flat = lambda d: np.concatenate([d, np.zeros((n, 1))], 1)                              # noqa: E731
    sh = P[:, IX['chest']]
    b = gauss(ball, 2) - sh
    # which hand belongs to the ball: the side on which it is, with some patience
    side = np.zeros(n)
    s_ = 1.0 if (b[0] * lf[0]).sum() >= 0 else -1.0
    lat = gauss((unit(b * [1, 1, 0]) * lf).sum(1)[:, None], 6)[:, 0]
    for f in range(n):
        if lat[f] * s_ < -0.22:
            s_ = -s_
        side[f] = s_
    side = gauss(side[:, None], 9)[:, 0]                                                   # -1 right hand .. +1 left hand
    calm = 1 - smooth01((g.speed - 2.4) / 1.2)
    act = np.clip(g.on + g.help + g.off * (0.45 + 0.55 * g.near), 0, 1)
    man = flat(g.man)
    hb, far = g.habit.hands, c((1 - g.near) * g.off)

    def in_front(x, lim=0.68):
        """a direction (n, 3) that stays in front of the chest: elbows close to the ribs, no wings"""
        x = unit(x)
        s_ = (x * lf).sum(1)
        a_ = np.arctan2(s_, np.maximum((x * fw).sum(1), 0.05))
        turn = np.clip(a_, -lim, lim)
        m = np.hypot(s_, (x * fw).sum(1))
        return c(m * np.cos(turn)) * fw + c(m * np.sin(turn)) * lf + x[:, 2:3] * zz
    for s, sg in (('L', 1), ('R', -1)):
        a = smooth01(0.5 + 0.5 * side * sg)                                                # 1 = this is the hand of the ball
        S = P[:, IX[f'upperarm.{s}']]
        arm = (np.linalg.norm(rig.head[IX[f'forearm.{s}']] - rig.head[IX[f'upperarm.{s}']]) + np.linalg.norm(rig.head[IX[f'hand.{s}']] - rig.head[IX[f'forearm.{s}']])) * sc
        d = gauss(ball, 1.5) - S
        L = np.linalg.norm(d, axis=1)
        d = d / c(np.maximum(L, 1e-6))
        out = sg * lf
        # a hand stays on its own side of the chest: what lies across the body is reached in front of it
        own = lambda x: x + out * np.maximum(0, 0.10 - (x * out).sum(1))[:, None]           # noqa: E731
        o1, o2, o3 = drift(r, n, 0.55), drift(r, n, 0.45), drift(r, n, 0.7)
        # on the ball: one hand low at the ball, the other one in the passing lane
        mirror = own(unit(0.85 * d + 0.30 * fw - 0.20 * zz))
        lane = own(unit(0.80 * fw + 0.40 * out + (0.5 * hb[2] - 0.06 + 0.10 * c(o2)) * zz))
        # off the ball: pointing at ball and man, elbows bent and under the hands; the farther the ball, the lower and the looser they are
        point = in_front(own(unit(0.62 * flat(g.dir) + 0.50 * fw + (hb[0] - 0.16 - 0.34 * far) * zz)))
        see = in_front(own(unit(0.55 * man + 0.55 * fw + hb[3] * out + (hb[2] - 0.40 - 0.24 * far) * zz)))
        # a helper shows himself: one hand up at the ball, the other one open beside it
        wall = in_front(own(unit(0.62 * d * [1, 1, 0.4] + 0.45 * fw + (0.42 + hb[0]) * zz)))
        wide = in_front(own(unit(0.74 * fw + (0.42 + hb[3]) * out + (hb[2] - 0.14) * zz)))
        W_on, W_help = c(g.on), c(g.help)
        W_off = 1 - W_on - W_help
        way = c(a) * (W_on * mirror + W_help * wall + W_off * point) + c(1 - a) * (W_on * lane + W_help * wide + W_off * see)
        way = way + 0.10 * c(o1) * zz + 0.09 * c(o3) * out
        near = np.clip((L - 0.30) / 0.60, 0.45, 0.86)                                      # not into the ball or its owner
        share = a * (g.on * near + g.help * 0.72 + g.off * 0.70 + hb[1]) + (1 - a) * (g.on * 0.70 + g.help * 0.68 + g.off * 0.68 + hb[4])
        way = gauss(way, 5)
        flat_way = unit(way * [1, 1, 0.35])
        # fingers up and open with the palm at the ball (a stop sign), palm up under a low ball, pointing hands half turned inwards
        low = c(smooth01((0.05 - d[:, 2]) / 0.45)) * W_on
        fing = c(a) * ((W_on * (1 - low) + W_help) * (1.0 * zz + 0.22 * flat_way + 0.10 * out) + low * (flat_way + 0.05 * zz) + W_off * (flat_way + 0.65 * zz)) + c(1 - a) * (0.95 * zz + 0.45 * flat_way + 0.25 * out)
        up = c(a) * ((W_on * (1 - low) + W_help) * flat_way + low * (0.9 * zz + 0.35 * d) + W_off * (0.75 * flat_way - 0.55 * out)) + c(1 - a) * (0.90 * fw - 0.20 * out)
        fing = unit(gauss(fing, 4))
        w = 0.86 * free * calm * act * (1 - g.high)
        way, share = off_ball(S, way, gauss(c(share), 5)[:, 0], arm, ball)
        qc = reach(rig, qc, hips, sc, s, way, share, gauss(up, 4), gauss(c(w), 5)[:, 0], curl=float(hb[5]), fingers=fing, via=(0.8, 0.8), elbow=(0.30, 1.0, 0.12))
        # the end of a close-out: the hand on the side of the ball goes high, the other one stays low and wide
        if g.high.max() > 0:
            hw = g.high * free
            wh = c(a) * unit(0.78 * zz + 0.50 * unit(d * [1, 1, 0.3]) + 0.08 * out) + c(1 - a) * unit(0.72 * fw + 0.44 * out - 0.30 * zz)
            wh, hs = off_ball(S, gauss(wh, 4), 0.93 * a + 0.72 * (1 - a), arm, ball)
            up_ = float((a * hw).sum() / max(hw.sum(), 1e-6))                              # share of the time in which this is the high hand: the low one keeps its elbow at the ribs
            qc = reach(rig, qc, hips, sc, s, wh, hs, c(a) * unit(d * [1, 1, 0.2]) + c(1 - a) * (0.7 * fw + 0.3 * zz), 0.92 * hw, curl=0.12,
                       fingers=unit(c(a) * (zz + 0.25 * d) + c(1 - a) * (0.3 * out + 0.7 * fw + 0.45 * zz)), via=UP_SIDE,
                       elbow=tuple(x * up_ + y * (1 - up_) for x, y in zip((0.9, 0.25, 0.25), (0.35, 0.95, 0.15))))
    return qc


def busy(q, n):
    """(n,) 1 while a screen or a jump at a shot has the body and the hands of this player"""
    b = np.zeros(n)
    for _, c in q.hits:
        b = np.maximum(b, bump(n, c - 32, c + 40, 22, 26))              # screening.Meet solves the contact from 28 frames before it
    for r in q.react:
        if r['kind'] == 'jump':
            b = np.maximum(b, bump(n, r['f0'] - 26, r['f0'] + 34, 16, 26))
        elif r['kind'] == 'closeout':
            b = np.maximum(b, bump(n, r['f0'] - 16, r['f0'] + 22, 18, 26))
    return b


def stride(q, off):
    """(n,) longest horizontal distance from the hip joint to a planted foot (m): short steps for somebody who defends, free while he runs"""
    g = q.guard
    if g.team != 'X':
        return None
    x = 0.50 + 0.55 * g.run + 9.0 * np.maximum(off, g.over)
    return x * q.sc


# ------------------------------------------------------------------------------------------------ short steps at the end of a close-out

def step_spans(q, n):
    """[(from, to, the end stands)] frames in which a defender takes short quick steps: the brake of a close-out, the way of a helper to the ball"""
    g, out = q.guard, []
    v = track_speed(q.root)
    for f0, f1, arr, r in g.arrive:
        lo, hi = max(6, f0 + 14), min(n - 20, arr + 16)
        if hi - lo < 30:
            continue
        pk = lo + int(np.argmax(v[lo:hi]))
        slow = np.where(v[pk:hi] < 0.9)[0]
        b = pk + int(slow[0]) + 4 if len(slow) else hi
        a = max(pk - 4, b - 38)
        if v[pk] >= 1.8 and b - a >= 22:
            out.append((a, b, True))
    # a helper comes with short steps, forward or sideways; backwards he uses the captured ones
    d = np.gradient(gauss(q.root, 4), axis=0)
    ahead = np.cos(np.arctan2(d[:, 1], d[:, 0]) - q.yaw)
    ok = (g.help > 0.55) & (v > 0.9) & (v < 3.1) & (ahead > -0.4)
    c = np.diff(np.concatenate([[0], ok.astype(int), [0]]))
    for a, b in zip(np.where(c == 1)[0], np.where(c == -1)[0]):
        a, b = max(6, int(a)), min(n - 24, int(b))
        if b - a >= 26 and not any(a < y + 14 and b > x - 14 for x, y, _ in out) and not any(abs(h - 0.5 * (a + b)) < 0.5 * (b - a) + 40 for _, h in q.hits):
            out.append((a, b, v[b] < 1.0))
    return out


def chop_steps(rig, qc, hips, con, q):
    """short quick steps on the balls of the feet, wide base, the pelvis low behind them. Only the legs change. The captured library has no close-out and no help step:
    it would arrive with the long strides of a run and stand up. Before the foot lock"""
    from engine import IX, Foot, fk, foot_quat, leg_ik
    from layers import splice
    from mx import axang, qz
    sc, n = q.sc, len(qc)
    step = q.guard.habit.step                                                              # frames per step: a guard is quicker than a big man
    stance = step + 2
    q.chop = step_spans(q, n)
    for a, b, stands in q.chop:
        tail = 14 if stands else 2
        y = np.unwrap(yaw_of(qc[:, 0]))
        y = gauss(y[:, None], 5)[:, 0]
        fw, lf = np.stack([np.cos(y), np.sin(y)], -1), np.stack([-np.sin(y), np.cos(y)], -1)
        P = fk(rig, qc, hips, sc)
        nxt = [next((t - a for t in range(a, min(n, a + 30)) if con[t, i].any() and not con[t - 1, i].any()), 30) for i in (0, 1)]
        first = int(np.argmin(nxt))
        qb, cb = qc.copy(), con.copy()
        for i, (s, sg) in enumerate((('L', 1), ('R', -1))):
            F = Foot(rig, s, sc)
            th, sh, fo, to = (IX[f'{x}.{s}'] for x in ('thigh', 'shin', 'foot', 'toe'))
            lands = [a + (4 if i == first else 4 + step) + 2 * step * j for j in range(16)]
            lands = [t for t in lands if t <= b + (step if stands else 0)]
            pos, pitch, down = np.zeros((n, 3)), np.zeros(n), np.zeros(n, bool)
            start = P[a, fo] + _rot(qc[a, fo], F.ball)
            prev, since = np.array([start[0], start[1], max(0.0, start[2])]), a - 1
            for j, t in enumerate(lands):
                m = min(n - 1, t + 5)
                wide = 0.205 + q.guard.habit.wide + 0.025 * min(j, 2) + (0.015 if stands else 0)
                spot = np.append(hips[m, :2] + sg * wide * sc * lf[m] + 0.05 * sc * fw[m], 0.0)
                off = max(since + 1, t - (2 * step - stance))                       # the foot leaves the floor
                for k in range(since + 1, min(t, b + tail - 2, n)):
                    u = np.clip((k - off) / max(1, t - off), 0, 1)
                    pos[k] = prev * (1 - smooth01(u)) + spot * smooth01(u) + [0, 0, 0.055 * sc * np.sin(np.pi * u)]
                    pitch[k] = np.radians(14 + 14 * np.sin(np.pi * u))
                    down[k] = k < off and j > 0
                prev, since = spot, t - 1
            for k in range(since + 1, min(n, b + tail)):
                pos[k], down[k], pitch[k] = prev, True, np.radians(14) * (1 - smooth01((k - since) / 6))
            k = np.arange(a, min(n, b + tail))
            Q, _ = foot_quat(F, y + sg * np.radians(11), pitch, np.zeros(n))
            ank = pos - _rotv(Q, F.ball)
            lq = qz(y + np.pi / 2 + sg * np.radians(11))
            side = np.concatenate([lf, np.zeros((n, 1))], 1)
            qt, qs = qmul(axang(side, np.full(n, -np.radians(35))), lq), qmul(axang(side, np.full(n, np.radians(30))), lq)
            qb[k, th], qb[k, sh] = qt[k], qs[k]
            R = fk(rig, qb, hips, sc)
            l1 = np.linalg.norm(rig.head[sh] - rig.head[th]) * sc
            l2 = np.linalg.norm(rig.head[fo] - rig.head[sh]) * sc
            (qt, qs), _, _ = leg_ik(qb[:, th], qb[:, sh], R[:, th], R[:, sh], R[:, fo], ank, l1, l2, 0.995)
            qb[k, th], qb[k, sh], qb[k, fo], qb[k, to] = qt[k], qs[k], Q[k], Q[k]
            cb[k, i, 1] = down[k]
            cb[k, i, 0] = down[k] & (pitch[k] < np.radians(6))
        qc, _, con = splice(qc, hips, con, qb, hips, cb, a, min(n - 2, b + (10 if stands else 0)), half=0.06)
    return qc, hips, con


def _rot(q, v):
    from mx import qrot
    return qrot(q[None], np.asarray(v, float)[None])[0]


def _rotv(q, v):
    from mx import qrot
    return qrot(q, np.broadcast_to(np.asarray(v, float), (len(q), 3)))


def open_up(rig, qc, hips, q, ball, off):
    """shoulders and arms turn towards the ball when the legs run another way: up to 40 degrees between pelvis and chest, so that head and hands can find it"""
    from anim import BONES
    from engine import IX
    from mx import qz
    g, n = q.guard, len(qc)
    if g.team != 'X':
        return qc
    d = gauss(ball[:, :2], 3) - hips[:, :2]
    cy, py = np.unwrap(yaw_of(qc[:, IX['chest']])), yaw_of(qc[:, 0])
    now = wrap(cy - py)
    want = wrap(np.arctan2(d[:, 1], d[:, 0]) - cy)
    far = np.abs(want) > np.radians(150)                                       # straight behind: no flip from one shoulder to the other
    for f in range(1, n):
        if far[f] and want[f] * want[f - 1] < 0:
            want[f] = want[f - 1]
    turn = np.sign(want) * np.clip(np.abs(want) - np.radians(16), 0, np.radians(42))
    turn = np.clip(turn, np.minimum(0, np.radians(-40) - now), np.maximum(0, np.radians(40) - now))
    turn = gauss(turn[:, None], 8)[:, 0] * (1 - off) * (1 - g.over) * smooth01((np.linalg.norm(d, axis=1) - 0.5) / 0.5)
    qc = qc.copy()
    for i, b in enumerate(BONES):
        r = b.split('.')[0]
        k = {'spine': 0.45, 'chest': 1.0, 'neck': 1.0, 'head': 1.0}.get(r, 1.0 if r in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb') else 0)
        if k:
            qc[:, i] = qmul(qz(turn * k), qc[:, i])
    return qc


# ------------------------------------------------------------------------------------------------ runs, starts and waiting: attackers and defenders

CUT = 0.055             # m, how much lower the hips are in a hard cut
STAND = 1.187           # m, pelvis of the rig on straight legs (sc = 1)


def lean_into(rig, qc, hips, q, off, k=0.42, lim=13.0):
    """the trunk goes into a start, a stop and a change of direction: a part of the angle that balances the acceleration of the body. The hips sink just before it
    (up to CUT m): the leg that pushes needs a bent knee"""
    from anim import BONES
    from mx import axang
    n = len(qc)
    acc = np.gradient(np.gradient(gauss(q.root, 7), axis=0), axis=0) * FPS ** 2
    acc = np.concatenate([acc[3:], np.repeat(acc[-1:], 3, 0)])                    # the body goes first
    a = np.linalg.norm(acc, axis=1)
    low = gauss(dilate(CUT * q.sc * smooth01((a - 2.5) / 4.0) * (1 - off), 5)[:, None], 6)[:, 0]
    hips = hips.copy()
    hips[:, 2] -= np.concatenate([low[4:], np.repeat(low[-1:], 4)]) * (1 - 0.6 * smooth01((0.80 * STAND * q.sc + 0.06 - hips[:, 2]) / 0.06))        # who is low already stays where he is
    ang = np.radians(lim) * np.tanh(k * np.degrees(np.arctan(a / 9.81)) / lim) * (1 - off)
    ax = unit(np.stack([-acc[:, 1], acc[:, 0], np.zeros(n)], -1) + 1e-9)            # to the side of the acceleration
    tilt = ax * ang[:, None]
    tilt = gauss(tilt, 5)
    m = np.linalg.norm(tilt, axis=1)
    t = axang(tilt / np.maximum(m, 1e-9)[:, None], m)
    qc = qc.copy()
    for i, b in enumerate(BONES):
        w = {'spine': 0.5, 'chest': 1.0, 'neck': 0.7, 'head': 0.35}.get(b.split('.')[0], 1.0 if b.split('.')[0] in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb') else 0)
        if w:
            qc[:, i] = qmul(t if w == 1 else axang(tilt / np.maximum(m, 1e-9)[:, None], m * w), qc[:, i])
    return qc, hips


def chase_start(rig, qc, hips, q, off, lean=16.0, load=0.035, most=24.0):
    """V3 (E04): a beaten defender who turns to sprint loads and goes: in the first 0.4 s of a chase the hips sink a little (the knee of the push-off leg bends)
    and the trunk leans INTO the new way (never back), as far as `lean` degrees; the head keeps its turn (the eyes stay on the ball). Trunk and pelvis height only"""
    from anim import BONES
    from engine import IX, fk
    from mx import axang
    g = q.guard
    if g.team != 'X' or not hasattr(g, 'chase'):
        return qc, hips
    n = len(qc)
    c = g.chase
    on = np.where((c[1:] > 0.5) & (c[:-1] <= 0.5))[0] + 1
    if not len(on):
        return qc, hips
    P = fk(rig, qc, hips, q.sc)
    up = P[:, IX['neck']] - P[:, 0]
    r = gauss(q.root, 3)
    qc, hips = qc.copy(), hips.copy()
    for f in on:
        if f < 6 or f > n - 30:
            continue
        way = r[min(n - 1, f + 18)] - r[max(0, f - 2)]
        if np.linalg.norm(way) < 0.15:
            continue
        way = way / np.linalg.norm(way)
        w = bump(n, f - 6, f + 20, 8, 14) * (1 - off)
        now = np.degrees(np.arctan2((up[:, :2] * way).sum(-1), up[:, 2]))
        add = gauss((np.radians(np.clip(lean - now, 0, most)) * w)[:, None], 3)[:, 0]
        ax = np.broadcast_to(np.array([-way[1], way[0], 0.0]), (n, 3))          # turns the chest towards `way`
        for i, b in enumerate(BONES):
            k = {'spine': 0.5, 'chest': 1.0, 'neck': 0.5}.get(b.split('.')[0], 1.0 if b.split('.')[0] in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb') else 0)
            if k:
                qc[:, i] = qmul(axang(ax, add * k), qc[:, i])
        hips[:, 2] -= load * q.sc * bump(n, f - 8, f + 10, 8, 14) * (1 - off)
    return qc, hips


def run_arms(rig, qc, hips, q, off):
    """a runner whose captured arms hang wide (frames of a slide or of somebody who dribbled) swings them against his legs, elbows bent"""
    from behave import reach
    from engine import IX, fk
    sc = q.sc
    v = track_speed(q.root)
    w = smooth01((v - 2.5) / 1.0) * (1 - off)
    if w.max() < 0.05:
        return qc
    P = fk(rig, qc, hips, sc)
    wide = np.linalg.norm((P[:, IX['hand.L']] - P[:, IX['hand.R']])[:, :2], axis=1)
    w = gauss((w * smooth01((gauss(wide[:, None], 10)[:, 0] / sc - 0.62) / 0.22))[:, None], 8)[:, 0] * 0.8
    if w.max() < 0.05:
        return qc
    d = np.gradient(gauss(q.root, 5), axis=0)
    d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    lead = ((P[:, IX['foot.L']] - P[:, IX['foot.R']])[:, :2] * d).sum(1)
    u0 = np.tanh(gauss(lead[:, None], 3)[:, 0] / (0.38 * sc))
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 5)[:, 0]
    fw, lf = np.stack([np.cos(cy), np.sin(cy), 0 * cy], -1), np.stack([-np.sin(cy), np.cos(cy), 0 * cy], -1)
    zz = np.array([0, 0, 1.0])
    for s, sg in (('L', 1), ('R', -1)):
        u = (-sg * u0)[:, None]
        to = (0.13 + 0.25 * u) * fw + (0.10 - 0.05 * u) * sg * lf + (-0.27 + 0.16 * u) * zz                 # hand against the shoulder: hip behind, chin in front
        L = np.linalg.norm(to, axis=1)
        qc = reach(rig, qc, hips, sc, s, to, np.clip(L / 0.56, 0.4, 0.9), -sg * lf + 0.15 * fw, w, curl=0.55, fingers=0.75 * fw + (0.35 + 0.5 * u) * zz - 0.15 * sg * lf, via=(0.5, 0.6), elbow=(0.30, 0.45, 0.85))
    return qc


def wait_body(rig, qc, hips, q, off):
    """somebody who waits stands like a player: knees loose, weight on one leg for a while and then on the other, chest over the feet. Before the foot lock"""
    from engine import IX, athletic, fk
    g, sc, n = q.guard, q.sc, len(qc)
    if g.team != 'O':
        return qc, hips, np.zeros(n)
    w = gauss(((1 - smooth01((g.speed - 0.7) / 1.2)) * (1 - q.has_ball) * (1 - off))[:, None], 8)[:, 0]
    if w.max() < 0.05:
        return qc, hips, w
    r = np.random.default_rng(6300 + g.i)
    ready = 1 - 0.8 * g.over
    H = rig.head[IX['hips']][2] * sc
    y = yaw_of(qc[:, 0])
    fw, lf = np.stack([np.cos(y), np.sin(y)], -1), np.stack([-np.sin(y), np.cos(y)], -1)
    side = np.tanh(2.2 * drift(r, n, 0.24))                                       # which leg carries him: holds, then changes
    tz = (0.878 + 1.1 * g.habit.hip + 0.03 * (1 - ready)) * H
    drop = gauss(np.maximum(0, hips[:, 2] - tz)[:, None], 6)[:, 0] * w * ready
    P = fk(rig, qc, hips, sc)
    up = P[:, IX['neck']] - P[:, 0]
    now = np.arctan2((up[:, :2] * fw).sum(-1), up[:, 2])
    add = gauss(np.clip(np.radians(12.5 + 3 * np.sin(1.3 * g.i)) - now, np.radians(-5), np.radians(12))[:, None], 8)[:, 0] * w * ready
    qc, hips = athletic(rig, qc, hips, 1.0, drop, add)
    hips[:, :2] += lf * (0.050 * sc * side * w)[:, None] - fw * (0.02 * sc * w * ready)[:, None]
    # the free hip sinks a little, the shoulders stay level: the weight can be seen
    from mx import axang
    fw3 = np.concatenate([fw, np.zeros((n, 1))], 1)
    roll = np.radians(4.0) * side * w
    qc[:, IX['hips']] = qmul(axang(fw3, roll), qc[:, IX['hips']])
    return qc, hips, w


STYLES = (((0.62, 0.05, -0.60, 0.68), (0.62, 0.05, -0.60, 0.68)),               # both hands ready in front of the belt
          ((0.72, 0.10, -0.22, 0.66), (0.42, 0.18, -0.80, 0.80)),               # one hand shows a target, the other one hangs loose
          ((0.42, 0.24, -0.78, 0.76), (0.55, 0.12, -0.66, 0.70)),               # loose, elbows bent
          ((0.66, 0.02, -0.42, 0.62), (0.58, 0.16, -0.68, 0.74)))               # hands at different heights


READY = (((0.74, 0.03, -0.26, 0.64), (0.72, 0.05, -0.34, 0.66)),                # the ball is on its way: both hands in front of the chest
         ((0.62, 0.14, 0.12, 0.72), (0.66, 0.08, -0.50, 0.66)),                 # one hand up as a target
         ((0.66, 0.18, -0.40, 0.72), (0.64, 0.16, -0.52, 0.70)),                # low and open
         ((0.78, 0.00, -0.12, 0.60), (0.56, 0.20, -0.46, 0.72)))                # one in the pocket of the shot, one open


def wait_arms(rig, qc, hips, q, ball, w):
    """hands of somebody who waits: elbows bent, ready to catch, every player in his own way and never quite still. w from wait_body, 0 where another layer works"""
    from behave import reach
    from engine import IX, fk
    g, sc, n = q.guard, q.sc, len(qc)
    if g.team != 'O' or w.max() < 0.05:
        return qc
    r = np.random.default_rng(8200 + g.i)
    P = fk(rig, qc, hips, sc)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 6)[:, 0]
    fw, lf = np.stack([np.cos(cy), np.sin(cy), 0 * cy], -1), np.stack([-np.sin(cy), np.cos(cy), 0 * cy], -1)
    zz = np.array([0, 0, 1.0])
    d = unit((ball - P[:, IX['chest']]) * [1, 1, 0.3])
    A, B = STYLES[g.i % 4], STYLES[(g.i + 1 + g.i // 4) % 4]
    x = smooth01(0.5 + 0.9 * drift(r, n, 0.16))[:, None]                          # he changes between two ways of standing
    flip = (g.i // 2) % 2
    v = gauss(np.gradient(gauss(ball[:, :2], 5), axis=0), 6) * FPS                # the ball is driven or passed: now a pass can come, the hands go up
    go = gauss(dilate(smooth01((np.linalg.norm(v, axis=1) - 1.4) / 1.4), 14)[:, None], 9)
    for k, (s, sg) in enumerate((('L', 1), ('R', -1))):
        a, b = np.array(A[(k + flip) % 2]), np.array(B[(k + flip) % 2])
        m = a * (1 - x) + b * x
        m = m + go * (np.array(READY[g.i % 4][(k + flip) % 2]) - m) * 0.8
        way = m[:, :1] * unit(fw + 0.35 * d) + m[:, 1:2] * sg * lf + m[:, 2:3] * zz + 0.09 * drift(r, n, 0.4)[:, None] * zz + 0.07 * drift(r, n, 0.33)[:, None] * sg * lf
        high = smooth01((m[:, 2:3] + 0.6) / 0.35)
        fing = unit(0.8 * way + (0.25 + 0.75 * high) * zz)
        palm = high * d + (1 - high) * (-0.8 * sg * lf + 0.3 * fw + 0.25 * zz)
        qc = reach(rig, qc, hips, sc, s, gauss(way, 4), gauss(m[:, 3:4], 4)[:, 0], palm, 0.82 * w * (1 - 0.75 * g.over), curl=0.24, fingers=fing, via=(0.7, 0.7), elbow=(0.42, 0.75, 0.45))
    return qc
