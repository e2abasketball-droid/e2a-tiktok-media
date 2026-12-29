#!/usr/bin/env python3
"""E2AL-006 V7 post-pass (owner review 29 Dec 2026), run on a play JSON after _v6_alive.py:
  1. READY PASSER: "en el ball reversal el inbounder hace un movimiento raro en el pase" -> the body only started to turn
     to the receiver 0.32 s before the release (a ~150 degree turn: the engine threw the ball behind its back). A player
     who passes within 2 s of his catch now faces the receiver from the catch on, at most 0.9 s before the release.
  2. NO STEPS WITH THE BALL (owner, 005 review 29 Dec, applied here too): a holder who keeps travelling after the catch
     (more than a two-step stop) decelerates smoothly to a stop and holds his spot until the release; after the release
     his own route is blended back in (min-jerk). A hold that ends in a shot (layup gather) keeps up to 2.0 m.
  3. NOBODY PARKED (owner 29 Dec: "los jugadores no se pueden quedar en medio campo sin moverse"): every still run the
     V6 audit still finds (> 1 s under 0.25 m/s, holders and trap players exempt) gets small purposeful bumps that
     start and end on the player's own track: an attacker drifts away from his nearest defender (creates space), a
     defender shifts toward the ball (stays active); ~0.5 m out and back every ~1.5 s.
  5. SEPARATION: two bodies closer than the validator allows (0.62 m, same team 0.8 m) -> the defender
     steps around in a smooth sideways bump.
  4. DESPIKE: a velocity step above 12 m/s2 (0.2 s window) on an off-ball player is smoothed (Gaussian 0.1 s).
  process(play_id) -> list of fixes."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'tactical', 'plays'))
r4 = lambda v: round(v, 4)
mj = lambda u: 0.0 if u <= 0 else 1.0 if u >= 1 else u ** 3 * (10 - 15 * u + 6 * u * u)


def _at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return tr[-1][1], tr[-1][2]


def _overlay(acts, s, e, a):
    """put action a over [s, e] in a contiguous action list"""
    out = []
    for x in acts:
        if x['to'] <= s + 1e-9 or x['from'] >= e - 1e-9:
            out.append(x)
            continue
        if x['from'] < s - 1e-9:
            out.append({**x, 'to': round(s, 3)})
        if x['to'] > e + 1e-9:
            out.append({**x, 'from': round(e, 3)})
    out.append({**a, 'from': round(s, 3), 'to': round(e, 3)})
    out.sort(key=lambda x: x['from'])
    return out


def _path(tr, t0, t1, n=24):
    pts = [_at(tr, t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def process(pid, write=True):
    f = os.path.join(PLAYS, pid + '.json')
    d = json.load(open(f))
    log = []
    ball = d['ball']
    passes = [b for b in ball if b['type'] in ('pass',)]
    inbound_t = (d.get('inbound') or {}).get('release', -1)
    # ---- 1. ready passer
    for p in passes:
        a = p['from']
        if not a.startswith('O') or not p['to'].startswith('O'):
            continue
        prev = [q for q in passes if q['to'] == a and q['t1'] <= p['t0'] + 1e-6]
        if not prev:
            continue
        c = max(q['t1'] for q in prev)
        if 0.05 < p['t0'] - c <= 2.0:
            d['actions'][a] = _overlay(d['actions'][a], max(c + 0.02, p['t0'] - 0.9), p['t0'] + 0.22, {'type': 'face', 'face': p['to']})
            log.append(f"{a} faces {p['to']} from the catch {c:.2f} (pass {p['t0']:.2f})")
    # ---- 2. no steps with the ball
    for h in [b for b in ball if b['type'] == 'hold' and not b.get('dribble') and b.get('player')]:
        o, t0, t1 = h['player'], h['from'], h['to']
        if t1 - t0 < 0.12 or abs(t0 - 0.0) < 1e-6 or t1 <= inbound_t + 1e-6:
            continue        # the thrower-in before the release (dead ball after a made basket: may run the end line)
        nxt = next((b for b in ball if b['type'] in ('pass', 'shot', 'layup') and abs(b['t0'] - t1) < 0.06), None)
        cap = 2.0 if (nxt and nxt['type'] in ('shot', 'layup')) else (0.6 if t1 - t0 > 0.9 else 1.1)
        tr = d['tracks'][o]
        L = _path(tr, t0, t1)
        if L <= cap:
            continue
        p0 = _at(tr, t0)
        p1 = _at(tr, t0 + 0.04)
        vx, vy = (p1[0] - p0[0]) / 0.04, (p1[1] - p0[1]) / 0.04
        tau = 0.65
        stop = (p0[0] + vx * tau / 3, p0[1] + vy * tau / 3)
        blend = 0.8
        new = []
        T = d['duration']
        ts = sorted(set([w[0] for w in tr] + [round(t0 + i * 0.04, 4) for i in range(int((t1 + blend + 0.5 - t0) / 0.04) + 1)]))
        for t in ts:
            if t > T + 1e-6:
                continue
            if t <= t0:
                x, y = _at(tr, t)
            elif t <= t0 + tau:
                u = (t - t0) / tau          # v(u) = v0 (1-u)^2 -> s(u) = v0 tau (1 - (1-u)^3) / 3
                s = (1 - (1 - u) ** 3) / 3 * tau
                x, y = p0[0] + vx * s, p0[1] + vy * s
            elif t <= t1:
                x, y = stop
            else:
                w = mj((t - t1) / blend)
                q = _at(tr, t)
                x, y = stop[0] + (q[0] - stop[0]) * w, stop[1] + (q[1] - stop[1]) * w
            new.append([r4(t), r4(x), r4(y)])
        d['tracks'][o] = new
        log.append(f"{o} hold {t0:.2f}-{t1:.2f} travelled {L:.2f} m -> stops ({_path(new, t0, t1):.2f} m)")
    # ---- 3. nobody parked
    import sys
    sys.path.insert(0, HERE)
    import _v6_alive as A
    t0w, t1w = A.live_window(d)
    def runs(o):
        # defenders are held to the press-break 'defence active' rule (moves in every 1.5 s window): stricter
        keep = A.V_STILL, A.MAX_STILL
        if o.startswith('X'):
            A.V_STILL, A.MAX_STILL = 0.3, 0.6
        try:
            return A.still_runs(d, o, t0w, t1w)
        finally:
            A.V_STILL, A.MAX_STILL = keep
    def bumped(tr, o, a, b, sign):
        n = max(1, int(round((b - a) / 1.5)))
        seg = (b - a) / n
        ts = sorted(set([w[0] for w in tr] + [round(a + i * 0.04, 4) for i in range(int((b - a) / 0.04) + 1)]))
        new = []
        for t in ts:
            x, y = _at(tr, t)
            if a < t < b:
                k = int((t - a) / seg)
                tm = a + (k + 0.5) * seg
                me = _at(tr, tm)
                if o.startswith('O'):
                    opp = min((_at(d['tracks'][q], tm) for q in d['tracks'] if q.startswith('X')),
                              key=lambda q: math.hypot(q[0] - me[0], q[1] - me[1]))
                    vx, vy = me[0] - opp[0], me[1] - opp[1]
                else:
                    bp = _ball_at(d, tm)
                    vx, vy = bp[0] - me[0], bp[1] - me[1]
                L = math.hypot(vx, vy) or 1.0
                if k % 2:
                    vx, vy = -vy, vx        # alternate: second bump sideways
                u = (t - a - k * seg) / seg
                A_ = 0.5 * sign * math.sin(math.pi * u) ** 2
                x, y = x + vx / L * A_, y + vy / L * A_
            new.append([r4(t), r4(x), r4(y)])
        return new, n

    def clearance(o, new, a, b):
        m = 99.0
        for t in [a + i * 0.04 for i in range(int((b - a) / 0.04) + 1)]:
            p = _at(new, t)
            if p != _at(d['tracks'][o], t) and (abs(p[0]) > 7.0 or p[1] < 0.5 or p[1] > 27.5):
                return 0.0          # a bump never leaves the court
            for q, tq in d['tracks'].items():
                if q != o:
                    r = _at(tq, t)
                    m = min(m, math.hypot(p[0] - r[0], p[1] - r[1]))
        return m

    for o in sorted(d['tracks']):
        for a, b in runs(o):
            a, b = a - 0.2, b + 0.2
            tr = d['tracks'][o]
            base = clearance(o, tr, a, b)
            done = False
            for sign in (1, -1):
                new, n = bumped(tr, o, a, b, sign)
                if clearance(o, new, a, b) >= min(0.95, base):
                    d['tracks'][o] = new
                    log.append(f"{o} still {a + 0.2:.2f}-{b - 0.2:.2f} -> {n} bump(s){'' if sign > 0 else ' (other way)'}")
                    done = True
                    break
            if not done:
                log.append(f"{o} still {a + 0.2:.2f}-{b - 0.2:.2f} -> no clear bump (left)")
    # ---- 4. despike: no velocity step above the validator's 12 m/s2 (0.2 s window), off-ball players only
    holds = [(b['player'], b['from'], b['to']) for b in ball if b['type'] == 'hold' and b.get('player')]
    for o in sorted(d['tracks']):
        for _ in range(4):
            tr = d['tracks'][o]
            ts = [round(i * 0.02, 4) for i in range(int(d['duration'] / 0.02) + 1)]
            P = [_at(tr, t) for t in ts]
            v = [math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) / 0.02 for i in range(len(ts) - 1)]
            bad = [i for i in range(len(v) - 10) if abs(v[i + 10] - v[i]) / 0.2 > 12.0
                   and not any(h == o and a - 0.3 <= ts[i] <= b + 0.3 for h, a, b in holds)]
            if not bad:
                break
            lo, hi = ts[bad[0]] - 0.4, ts[min(len(ts) - 1, bad[-1] + 10)] + 0.4
            sig = 0.1
            new = []
            for t, q in zip(ts, P):
                if lo <= t <= hi:
                    w = max(0.0, min(1.0, (t - lo) / 0.2, (hi - t) / 0.2))      # fade the smoothing in and out
                    ks = [k * 0.02 for k in range(-12, 13)]
                    g = [math.exp(-0.5 * (k / sig) ** 2) for k in ks]
                    qs = [_at(tr, t + k) for k in ks]
                    sx_ = sum(gi * qi[0] for gi, qi in zip(g, qs)) / sum(g)
                    sy_ = sum(gi * qi[1] for gi, qi in zip(g, qs)) / sum(g)
                    q = (q[0] + (sx_ - q[0]) * w, q[1] + (sy_ - q[1]) * w)
                new.append([r4(t), r4(q[0]), r4(q[1])])
            d['tracks'][o] = new
            log.append(f"{o} despiked {lo:.2f}-{hi:.2f}")
    # ---- 5. separation: two bodies too close (under the validator limits) -> the defender (the faster one of two defenders) steps
    # around in a smooth sideways bump (sin^2 window); the validator's body-overlap rule
    for _ in range(8):
        ts = [round(i * 0.02, 4) for i in range(int(d['duration'] / 0.02) + 1)]
        P = {k: [_at(v, t) for t in ts] for k, v in d['tracks'].items()}
        held = lambda k, t: any(h == k and a - 0.05 <= t <= b + 0.05 for h, a, b in holds)
        hit = None
        ks = sorted(P)
        for i, t in enumerate(ts):
            for ia, ka in enumerate(ks):
                for kb in ks[ia + 1:]:
                    dd = math.hypot(P[ka][i][0] - P[kb][i][0], P[ka][i][1] - P[kb][i][1])
                    if dd < (0.8 if ka[0] == kb[0] else 0.62) and not ('trap' in str(d['actions'].get(ka, '')) and 'trap' in str(d['actions'].get(kb, ''))):
                        hit = (i, ka, kb)
                        break
                if hit:
                    break
            if hit:
                break
        if not hit:
            break
        i, ka, kb = hit
        j = i
        lim = 0.8 if ka[0] == kb[0] else 0.62
        while j + 1 < len(ts) and math.hypot(P[ka][j + 1][0] - P[kb][j + 1][0], P[ka][j + 1][1] - P[kb][j + 1][1]) < lim:
            j += 1
        dmin = min(math.hypot(P[ka][k][0] - P[kb][k][0], P[ka][k][1] - P[kb][k][1]) for k in range(i, j + 1))
        sp = lambda k_, n: math.hypot(P[k_][min(n + 1, len(ts) - 1)][0] - P[k_][n][0], P[k_][min(n + 1, len(ts) - 1)][1] - P[k_][n][1])
        if ka.startswith('X') and kb.startswith('X'):
            mover, other = (ka, kb) if sp(ka, (i + j) // 2) >= sp(kb, (i + j) // 2) else (kb, ka)
        else:
            mover, other = (ka, kb) if ka.startswith('X') else (kb, ka)
        if held(mover, ts[(i + j) // 2]):
            mover, other = other, mover
        lo, hi = ts[i] - 0.45, ts[j] + 0.45
        amp = lim - dmin + 0.15
        tr = d['tracks'][mover]
        tt = sorted(set([w[0] for w in tr] + [round(lo + n * 0.04, 4) for n in range(int((hi - lo) / 0.04) + 1)]))
        new = []
        for t in tt:
            if t < 0 or t > d['duration'] + 1e-6:
                continue
            x, y = _at(tr, t)
            if lo < t < hi:
                o = _at(d['tracks'][other], t)
                vx, vy = x - o[0], y - o[1]
                L = math.hypot(vx, vy) or 1.0
                w = math.sin(math.pi * (t - lo) / (hi - lo)) ** 2
                x, y = x + vx / L * amp * w, y + vy / L * amp * w
            new.append([r4(t), r4(x), r4(y)])
        d['tracks'][mover] = new
        log.append(f"{mover} steps around {other} {ts[i]:.2f}-{ts[j]:.2f} (was {dmin:.2f} m)")
    if write and log:
        json.dump(d, open(f, 'w'), indent=1)
    return log


def _ball_at(d, t):
    """engine-frame ball position: the holder's spot, or the pass line"""
    for b in d['ball']:
        if b['type'] == 'hold' and b.get('player') and b['from'] <= t <= b['to']:
            return _at(d['tracks'][b['player']], t)
        if b['type'] in ('pass',) and b['t0'] <= t <= b['t1']:
            p0, p1 = _at(d['tracks'][b['from']], b['t0']), _at(d['tracks'][b['to']], b['t1'])
            f = (t - b['t0']) / max(1e-6, b['t1'] - b['t0'])
            return p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f
    return 0.0, 14.0


if __name__ == '__main__':
    import sys
    for k in sys.argv[1:]:
        print(k, process(k))
