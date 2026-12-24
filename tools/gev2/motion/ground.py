"""Feet under a body that moves: nobody hangs in the air unless he jumps. The captured contacts lose a step where two clips meet, where the body is faster than its legs or
where a low stance is made out of a high one; the foot lock then leaves both feet in the air for as long as the gap lasts (a run without the step in the middle, a dribbler
who hops on the spot, a walk with a flight between the steps). Rules: below WALK one foot is always down and in a walk both are for a moment; above it the flight between two
steps is not longer than that of a runner. Works on the contact flags before the foot lock (engine.footlock), planned jumps and V3.3 windows stay as they are."""
import numpy as np

from engine import IX, Foot, fk, leg_ik, runs
from mx import gauss, qconj, qmul, qrot, rotvec, smooth01, yaw_of

WALK = 1.8                   # m/s: slower than this he walks
BOTH, SWING = 4, 11          # frames in which both feet are down in a walk; the shortest step
ROUNDS = 6
SINK = 0.09                  # m: the pelvis comes down at most this much to reach a foot


def flight(v):
    """longest gap between two steps (frames) at the speed v (m/s)"""
    return 0 if v < WALK else float(np.interp(v, (WALK, 2.4, 3.2), (2, 8, 11)))


def raw_feet(rig, qc, hips, sc):
    """per foot: ball and hip joint (n, 3), ankle against the ball, speed of the ball of the foot (m/s), horizontal distance hip - ball, leg length"""
    n, out = len(qc), []
    P = fk(rig, qc, hips, sc)
    for s in 'LR':
        F, k = Foot(rig, s, sc), IX[f'foot.{s}']
        ball = P[:, k] + qrot(qc[:, k], np.broadcast_to(F.ball, (n, 3)))
        heel = P[:, k] + qrot(qc[:, k], np.broadcast_to(F.heel, (n, 3)))
        hip = P[:, IX[f'thigh.{s}']]
        v = gauss(np.linalg.norm(np.gradient(ball[:, :2], axis=0), axis=1)[:, None] * 60, 1.0)[:, 0]
        a = rig.head
        leg = (np.linalg.norm(a[IX[f'shin.{s}']] - a[IX[f'thigh.{s}']]) + np.linalg.norm(a[k] - a[IX[f'shin.{s}']])) * sc
        out.append(dict(ball=ball, hip=hip, ank=P[:, k] - ball, v=v, d=np.linalg.norm((ball - hip)[:, :2], axis=1), flat=heel[:, 2] - ball[:, 2] < 0.03, leg=leg))
    return out


def missed(R, a, b, v, last, sc, slow=0.62, near=0.50):
    """a stance inside [a, b) that the captured contacts lost: a foot that hardly moves while the body passes over it. The foot that does not carry him at a comes first.
    Returns (foot, from, to) or None"""
    best = None
    for i in (0, 1):
        r = R[i]
        ok = (r['v'] < max(1.3, slow * v)) & (r['d'] < near * sc)
        ok[:max(0, a - 2)] = False
        ok[b:] = False
        for x, y in runs(ok):
            if y - x < 5 or i == last and x < a + 8:                       # the foot that has just pushed off needs time for a step
                continue
            if y - x > 15:                                                 # as long as the body needs to pass over the foot
                m = int(np.clip(x + int(np.argmin(r['d'][x:y])), x + 7, y - 7))
                x, y = m - 7, m + 7
            c = (x + 0.0) + (6 if i == last else 0)
            if best is None or c < best[0]:
                best = (c, i, x, y)
    return None if best is None else best[1:]


def swing_of(sup, i, a, b):
    """[lift-off, landing) of the swing of foot i around the gap [a, b)"""
    n = len(sup)
    e, s = a, b
    while e > 0 and not sup[e - 1, i]:
        e -= 1
    while s < n and not sup[s, i]:
        s += 1
    return e, s


def bridges(sup, feet, a, b, room, left=None):
    """[[(foot, from, to, on)]]: the small changes of the two swings around the gap [a, b) that leave at most `room` frames without a foot (0 = BOTH frames with both;
    not in a step across the other foot: the shins would meet). left (n, 2): to the left of the pelvis"""
    n = len(sup)
    E, S = zip(*(swing_of(sup, i, a, b) for i in (0, 1)))
    way = [np.linalg.norm(feet[S[i], i, :2] - feet[E[i] - 1, i, :2]) if E[i] > 0 and S[i] < n else 9.0 for i in (0, 1)]
    out = [[(i, E[i], S[i], True)] for i in (0, 1) if S[i] - E[i] <= 30 and way[i] < (0.075 if room == 0 else 0.04)]                 # it comes down where it left: it stays there
    j = int(np.argmax(E))                                                  # the foot he stood on last
    k = 1 - j
    lap = BOTH if room == 0 else -room
    if room == 0 and left is not None and E[j] > 0 and S[k] < n and (feet[E[j] - 1, j, :2] - feet[S[k], k, :2]) @ left[a] * (1 if j == 0 else -1) < -0.03:
        lap = 0
    if S[k] <= S[j]:                                                       # a step: the front foot comes down earlier, the back foot leaves later, or one of the two
        t1 = int(np.clip(round(0.5 * (a + b) - 0.5 * lap), min(E[k] + SWING, b), b))
        t2 = int(np.clip(t1 + lap, a, max(a, S[j] - SWING)))
        out.append([(k, t1, S[k], True), (j, E[j], t2, True)])
        if S[j] - SWING >= b + lap:
            out.append([(j, E[j], b + lap, True)])
        if E[k] + SWING <= a - lap:
            out.append([(k, a - lap, S[k], True)])
        return out
    t = a - BOTH                                                           # a quick step inside a slow one: the slow foot is down before
    if t - E[k] >= SWING and S[k] - t <= 24:
        out.append([(k, t, S[k], True)])
    t = b + BOTH                                                           # or it leaves afterwards
    out.append([(k, E[k], t, True)] + ([(k, S[k], min(n, t + SWING), False)] if S[k] < t + SWING else []))
    return out


def reach(R, i, x, y, spot):
    """(m, per frame) how much the pelvis has to come down so that this foot stands on `spot` in [x, y)"""
    r = R[i]
    m = np.arange(x, min(y, len(r['ank'])))      # a bridge planned past the last frame (b + BOTH > n) stops at the end of the clip
    if not len(m):
        return np.zeros(1)
    ank = np.append(spot, 0.0) + r['ank'][m] + [0, 0, 0.0]
    dxy = np.linalg.norm((r['hip'][m] - ank)[:, :2], axis=1)
    top = ank[:, 2] + np.sqrt(np.maximum((0.975 * r['leg'])**2 - np.minimum(dxy, 0.9 * r['leg'])**2, 1e-6))
    return np.maximum(r['hip'][m, 2] - top, 0)


def ground(rig, qc, hips, con, sc, speed, lock, soft, planned=()):
    """con (n, 2, 2), hips: changed copies. lock(qc, hips, con) = the foot lock; soft (n, 2): written in place (engine.footlock);
    planned: [(from, to)] of jumps and of frames that belong to somebody else"""
    n = len(qc)
    con, hips = con.copy(), hips.copy()
    free = np.zeros(n, bool)
    for a, b in planned:
        free[max(0, a):max(0, b)] = True
    log, tried, low = [], set(), hips[:, 2] - SINK
    y = yaw_of(qc[:, 0])
    left = np.stack([-np.sin(y), np.cos(y)], 1)
    for it in range(ROUNDS):
        feet = lock(qc, hips, con)[2]
        sup = feet[:, :, 3] > 0.5
        R = raw_feet(rig, qc, hips, sc)
        down, done = np.zeros(n), True
        for a, b in runs(~(sup.any(1) | free)):
            v = float(np.median(speed[max(0, a - 6):b + 6]))
            room = int(flight(v))
            if b - a <= max(room, 1) or a == 0 or b >= n:
                continue
            last = int(np.argmax([swing_of(sup, i, a, b)[0] for i in (0, 1)]))
            new = missed(R, a, b, v, last, sc) if b - a >= 12 and (a, b, 0) not in tried else None
            if not new and b - a >= 20 and (a, b, 0) not in tried:         # so long that any slow phase of a foot is better than none
                new = missed(R, a, b, v, last, sc, 0.95, 0.60)
            if new:
                tried.add((a, b, 0))
                i, x, y = new
                con[x:y, i, 1], con[x:y, i, 0] = True, R[i]['flat'][x:y]
                soft[x:y, i] = 2
                spot = R[i]['ball'][x:y, :2].mean(0)
                down[x:y] = np.maximum(down[x:y], reach(R, i, x, y, spot))
                log.append((round(a / 60, 2), round(b / 60, 2), round(v, 1), 'step', 'LR'[i], x, y))
            else:
                plans = []
                for plan in bridges(sup, feet, a, b, room, left):
                    need = 0.0
                    for i, x, y, on in plan:
                        if on and y > x:
                            spot = feet[x - 1, i, :2] if x > 0 and sup[x - 1, i] else feet[min(y, n - 1), i, :2]
                            need = max(need, float(reach(R, i, x, y, spot).max()))
                    plans.append((need + 0.001 * sum(max(0, y - x) for _, x, y, _ in plan), need, plan))
                cost, need, plan = min(plans, key=lambda z: z[0])
                if need > SINK or (a, b) in tried:                         # no foot is near enough: he keeps his small hop
                    continue
                tried.add((a, b))
                for i, x, y, on in plan:
                    if y <= x:
                        continue
                    spot = feet[x - 1, i, :2] if x > 0 and sup[x - 1, i] else feet[min(y, n - 1), i, :2]
                    con[x:y, i] = on
                    soft[x:y, i] = np.where(soft[x:y, i] == 2, 2, 1) if on else 0
                    if on:
                        down[x:y] = np.maximum(down[x:y], reach(R, i, x, y, spot))
                    log.append((round(a / 60, 2), round(b / 60, 2), round(v, 1), 'hold' if on else 'late', 'LR'[i], x, y))
            done = False
        if done:
            break
        if down.max() > 0.002:
            p = np.pad(np.minimum(down, SINK), 4, mode='edge')
            hips[:, 2] -= gauss(np.max(np.stack([p[j:j + n] for j in range(9)]), 0)[:, None], 4.0)[:, 0]
            hips[:, 2] = np.maximum(hips[:, 2], low)
    if log:                                                                # between two steps the pelvis flies as a body in free fall does, it is not lifted
        q_, h_, feet, _ = lock(qc, hips, con)
        air, less = ~(feet[:, :, 3] > 0.5).any(1), np.zeros(n)
        near = np.zeros(n, bool)
        for x in log:
            near[max(0, min(x[5], int(x[0] * 60)) - 12):max(x[6], int(x[1] * 60)) + 12] = True
        for a, b in runs(air & ~free):
            if a < 1 or b >= n or b - a > 14 or not near[a:b].all() or free[b] or free[a - 1]:
                continue
            m = np.arange(a, b)
            u = (m - a + 1) / (b - a + 1)
            top = h_[a - 1, 2] * (1 - u) + h_[b, 2] * u + 0.5 * 9.81 * (m - a + 1) * (b - m) / 3600
            less[m] = np.maximum(0, h_[m, 2] - top - 0.004)
        hips[:, 2] -= gauss(less[:, None], 1.5)[:, 0]
    return con, hips, log


FAST, TURN = 11.0, 1350.0    # m/s of an ankle, degrees/s of a thigh or a shin: nobody swings his leg faster than this


def level(q, sigma, w):
    """(n, 4) quaternions smoothed over time, share w (n,) of the result"""
    s = np.sign((q[1:] * q[:-1]).sum(-1))
    h = q * np.concatenate([[1.0], np.cumprod(np.where(s == 0, 1, s))])[:, None]
    p = np.pad(h, ((12, 12), (0, 0)), mode='edge')
    x = h * (1 - w[:, None]) + gauss(p, sigma)[12:-12] * w[:, None]
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def ease_swings(rig, qc, hips, sc, feet, skip=()):
    """a foot that has to be somewhere else than the captured one gets there within three frames of its swing: the way is spread over the whole swing. Only swings with a
    leg that is too fast change, never a planted foot. skip: [(from, to)] frames of somebody else. Returns (qc, [(foot, from, to)])"""
    qc, out, n = qc.copy(), [], len(qc)
    P = fk(rig, qc, hips, sc)
    turn = np.degrees(np.linalg.norm(rotvec(qmul(qc[1:], qconj(qc[:-1]))), axis=-1)) * 60
    for i, s in enumerate('LR'):
        th, sh, fo, to = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe'))
        l1, l2 = (np.linalg.norm(rig.head[IX[a]] - rig.head[IX[b]]) * sc for a, b in ((f'shin.{s}', f'thigh.{s}'), (f'foot.{s}', f'shin.{s}')))
        F = Foot(rig, s, sc)
        for a, b in runs(feet[:, i, 3] < 0.5):
            if a < 1 or b >= n or b - a < 7 or b - a > 60 or any(a < v and b > u for u, v in skip):
                continue
            k = np.arange(a - 1, b + 1)                                    # planted, swing, planted
            x = P[k, fo]
            fast = lambda x_, w_: np.linalg.norm(np.diff(x_, axis=0), axis=1).max() * 60 > FAST or w_ > TURN      # noqa: E731
            if not fast(x, max(turn[a - 1:b][:, [th, sh]].max(), turn[a - 1:b, fo].max() - 350)):
                continue
            u = np.clip((k - k[0] - 1.5) / max(1.0, k[-1] - k[0] - 3.0), 0, 1)        # up first, then on its way
            j = np.minimum(k - k[0], k[-1] - k)
            base = x[0] + (x[-1] - x[0]) * smooth01(u)[:, None]
            r = x - base
            best = None
            for sigma in (1.6, 2.4, 3.4, 4.6):
                r2 = gauss(np.concatenate([-r[14:0:-1] if len(r) > 14 else -r[:0:-1], r, -r[-2:-16:-1] if len(r) > 14 else -r[-2::-1]]), sigma)
                c = 14 if len(r) > 14 else len(r) - 1
                new = base + r2[c:c + len(r)] * smooth01(j / 3.0)[:, None]
                w = smooth01(j / 3.0)
                q = {b_: level(qc[k, b_], sigma, w) for b_ in (th, sh, fo, to)}
                low = np.minimum((new + qrot(q[fo], np.broadcast_to(F.ball, new.shape)))[:, 2], (new + qrot(q[fo], np.broadcast_to(F.heel, new.shape)))[:, 2])
                new[:, 2] += np.maximum(0, 0.034 * w - low) * (j > 0)
                Q = qc[k].copy()
                for b_ in q:
                    Q[:, b_] = q[b_]
                R = fk(rig, Q, hips[k], sc)
                (qt, qs), _, _ = leg_ik(Q[:, th], Q[:, sh], R[:, th], R[:, sh], R[:, fo], new, l1, l2, 0.996)
                t2 = np.degrees(max(np.linalg.norm(rotvec(qmul(z[1:], qconj(z[:-1]))), axis=-1).max() for z in (qt, qs))) * 60
                if best is None or t2 < best[0]:
                    best = (t2, qt, qs, q[fo], q[to])
                if not fast(new, t2):
                    break
            m = slice(1, len(k) - 1)
            if best[0] < max(TURN, turn[a - 1:b][:, [th, sh]].max()):
                qc[k[m], th], qc[k[m], sh], qc[k[m], fo], qc[k[m], to] = best[1][m], best[2][m], best[3][m], best[4][m]
                out.append((s, int(a), int(b)))
    return qc, out
