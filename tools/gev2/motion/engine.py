"""Pose synthesis from a matched database path: playback with time-warp, inertialised blends at jumps, tactical root correction,
then foot locking (stance anchors, heel / toe roll, pelvis adjustment, two-bone leg IK)."""
import numpy as np

from anim import BONES, Rig
from library import close_runs
from match import STEP
from mx import align, axang, between, expmap, gauss, qconj, qmul, qnorm, qrot, qz, rotvec, segdist, slerp, smooth01, unit, wrap, yaw_of

IX = {b: i for i, b in enumerate(BONES)}
GROUPS = [[IX[b + '.' + s] for b in g] for s in 'LR' for g in (('thigh', 'shin', 'foot', 'toe'), ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb'))]


def fk(rig, qc, hips, sc):
    """bone heads from rotation CHANGES (rest offsets are world offsets of the rest pose)"""
    n = len(qc)
    P = np.zeros((n, len(rig.names), 3))
    for i in rig.order:
        p = rig.parent[i]
        P[:, i] = hips if p < 0 else P[:, p] + qrot(qc[:, p], np.broadcast_to((rig.head[i] - rig.head[p]) * sc, (n, 3)))
    return P


def nlerp(q0, q1, w):
    s = np.sign((q0 * q1).sum(-1, keepdims=True))
    s = np.where(s == 0, 1, s)
    return qnorm(q0 * (1 - w) + q1 * s * w)


def rot2(a, v):
    c, s = np.cos(a), np.sin(a)
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], -1)


def playback(L, S, path, jumps, n):
    """per frame: segment number, fractional database index"""
    idx = np.zeros(n)
    seg = np.zeros(n, int)
    starts = [0] + list(np.where(jumps)[0]) + [len(S)]
    for k in range(len(starts) - 1):
        a, b = starts[k], starts[k + 1]            # steps a .. b-1 belong to the segment
        f0 = S[a]
        f1 = S[b] if b < len(S) else n
        steps = np.arange(a, b)
        x, y = S[steps].astype(float), path[steps].astype(float)
        t = np.arange(f0, f1)
        rate = (y[-1] - y[-2]) / max(1.0, x[-1] - x[-2]) if len(steps) > 1 and x[-1] > x[-2] else 1.0
        x, y = np.append(x, x[-1] + STEP), np.append(y, y[-1] + rate * STEP)
        v = np.interp(t, x, y)
        if len(v) > 12:
            sl = np.abs(np.gradient(v)) < 0.62          # slow holds: soft turnarounds
            v4 = gauss(v[:, None], 4)[:, 0]
            if sl.any() and len(v) > 40:
                w = gauss(sl.astype(float)[:, None], 6)[:, 0]
                v = v4 * (1 - w) + gauss(v[:, None], 11)[:, 0] * w
            else:
                v = v4
        lo, hi = L.first[path[a]], L.last[path[a]]
        idx[f0:f1] = np.clip(v, lo, hi)
        seg[f0:f1] = k
    return idx, seg


def sample(L, idx):
    i0 = np.floor(idx).astype(int)
    i1 = np.minimum(i0 + 1, L.last[i0])
    w = (idx - i0)
    q = nlerp(L.q[i0], L.q[i1], w[:, None, None])
    lerp = lambda a: a[i0] * (1 - w.reshape((-1,) + (1,) * (a.ndim - 1))) + a[i1] * w.reshape((-1,) + (1,) * (a.ndim - 1))
    con = L.contact[np.where(w < .5, i0, i1)]
    return q, lerp(L.hips), lerp(L.root), lerp(L.yaw), con


def decay(o0, v0, t, half):
    lam = 2 * np.log(2) / half * 1.35
    t = t.reshape((-1,) + (1,) * o0.ndim)
    return (o0 + (v0 + lam * o0) * t) * np.exp(-lam * t)


def synth(L, q, S, path, jumps, n, fps=60, half=0.10, syaw=12, sroot=16):
    """returns qc (n,27,4) world changes, hips (n,3) metres, contact flags"""
    sc = q.sc
    idx, seg = playback(L, S, path, jumps, n)
    Q, H, R, Y, con = sample(L, idx)
    # heading-free pose, root increments
    Ql = qmul(np.broadcast_to(qz(-Y)[:, None], Q.shape), Q)
    off = np.concatenate([rot2(-Y, H[:, :2] - R), H[:, 2:3]], 1)
    dy = np.zeros(n); dr = np.zeros((n, 2))
    dy[1:] = Y[1:] - Y[:-1]
    dr[1:] = rot2(-Y[:-1], R[1:] - R[:-1])
    j = np.where(seg[1:] != seg[:-1])[0] + 1
    for t in j:      # across a jump use the increment of the incoming segment
        t2 = min(t + 1, n - 1)
        dy[t] = Y[t2] - Y[t] if t2 > t and seg[t2] == seg[t] else 0
        dr[t] = rot2(-Y[t], R[t2] - R[t]) if t2 > t and seg[t2] == seg[t] else 0
    # a segment that runs into the end of its clip keeps its speed until the next one takes over
    stop = np.zeros(n, bool)
    stop[1:] = (np.abs(idx[1:] - idx[:-1]) < 0.45) & (seg[1:] == seg[:-1]) & ((idx[1:] >= L.last[idx[1:].astype(int)] - 0.55) | (idx[1:] <= L.first[idx[1:].astype(int)] + 0.55))
    for t in np.where(stop)[0]:
        if t > 1 and np.linalg.norm(dr[t - 1]) > np.linalg.norm(dr[t]):
            dr[t], dy[t] = 0.97 * dr[t - 1], 0.97 * dy[t - 1]
    # the root and heading velocities do not jump either: the old velocity fades into the new one
    dtm = 1 / fps
    for t in j:
        if t < 2:
            continue
        m = np.arange(t, min(n, t + 40))
        x = (m - t + 1) * dtm * (2 * np.log(2) / 0.075) * 1.2
        w = (1 + x) * np.exp(-x)
        e1, e2 = dr[t - 1] - dr[t], dy[t - 1] - dy[t]
        dr[m] += e1 * w[:, None]
        dy[m] += e2 * w
    # inertialised blends, sequentially (offsets of earlier jumps are part of the outgoing pose)
    out, offo = Ql.copy(), off.copy()
    for t in j:
        if t < 2:
            continue
        q1, q2 = out[t - 1], out[t - 2]
        w_out = rotvec(qmul(q1, qconj(q2)))
        pred = qmul(expmap(w_out), q1)
        tn = min(t + 1, n - 1)
        w_in = rotvec(qmul(Ql[tn], qconj(Ql[t])))
        o0 = rotvec(qmul(pred, qconj(Ql[t])))
        v0 = (w_out - w_in) / dtm
        v0 = np.clip(v0, -8, 8)
        # a large change of pose takes longer (one half-life per limb, so that a limb keeps its shape)
        hl = np.full((len(o0), 1), half)
        mag = np.linalg.norm(o0, axis=1)
        for g in GROUPS:
            hl[g] = np.clip(half * mag[g].max() / 0.75, half, 0.17)
        m = np.arange(t, n)
        tt = (m - t) * dtm
        keep = tt < 0.8
        m, tt = m[keep], tt[keep]
        out[m] = qmul(expmap(decay(o0, v0, tt, hl)), out[m])
        p1, p2 = offo[t - 1], offo[t - 2]
        o0 = p1 + (p1 - p2) - off[t]
        v0 = ((p1 - p2) - (off[tn] - off[t])) / dtm
        offo[m] = offo[m] + decay(o0, np.clip(v0, -2, 2), tt, half)
    # heading and root with low-frequency tactical correction
    ym = np.cumsum(dy)
    yaw = ym + gauss((q.yaw - ym)[:, None], syaw)[:, 0]
    rm = np.cumsum(rot2(yaw, dr) * sc, 0)
    e = q.root - rm
    slow = gauss((1 - smooth01((q.speed - 0.15) / 0.5))[:, None], 20)
    root = rm + gauss(e, sroot) * (1 - slow) + gauss(e, 34) * slow      # a standing body may sway more than a running one
    qc = qmul(np.broadcast_to(qz(yaw)[:, None], out.shape), out)
    hips = np.concatenate([root + rot2(yaw, offo[:, :2]) * sc, offo[:, 2:3] * sc], 1)
    return qc, hips, con, dict(yaw=yaw, root=root, idx=idx, seg=seg)


# ------------------------------------------------------------------------------------------------ feet

class Foot:
    def __init__(self, rig, s, sc):
        J = rig.restJoints
        self.s = s
        self.ank0 = rig.head[rig.index[f'foot.{s}']]
        self.ball = (J[f'ball{s}'] - self.ank0) * sc
        self.heel = (J[f'heel{s}'] - self.ank0) * sc
        self.dir = unit((J[f'ball{s}'] - J[f'heel{s}']) * [1, 1, 0])
        self.lat = unit(np.cross(self.dir, [0, 0, 1.0]))   # points to the right of the foot
        self.L = np.linalg.norm(self.ball - self.heel)
        self.tip = (rig.tail[rig.index[f'toe.{s}']] - self.ank0) * sc


def foot_angles(F, q):
    """yaw (world), pitch (+ = heel up), roll of a foot rotation change"""
    n = len(q)
    d = qrot(q, np.broadcast_to(F.dir, (n, 3)))
    u = qrot(q, np.broadcast_to([0, 0, 1.0], (n, 3)))
    yaw = np.arctan2(d[:, 1], d[:, 0])
    pitch = -np.arcsin(np.clip(d[:, 2], -1, 1))
    lat = np.stack([np.sin(yaw), -np.cos(yaw), np.zeros(n)], -1)
    roll = np.arcsin(np.clip((u * lat).sum(-1), -1, 1))
    return yaw, pitch, roll


def foot_quat(F, yaw, pitch, roll):
    """inverse of foot_angles"""
    y0 = np.arctan2(F.dir[1], F.dir[0])
    q = qz(yaw - y0)
    d = np.stack([np.cos(yaw), np.sin(yaw), np.zeros_like(yaw)], -1)
    lat = np.stack([np.sin(yaw), -np.cos(yaw), np.zeros_like(yaw)], -1)
    # heel up = toes down: rotate d towards -z about the axis d x (-z) = ... (right-hand)
    ax = np.cross(d, [0, 0, -1.0])
    qp = axang(ax, pitch)
    dr = qrot(qp, d)
    qr = axang(dr, -roll)
    return qmul(qr, qmul(qp, q)), lat


def runs(c):
    out, j, n = [], 0, len(c)
    while j < n:
        e = j
        while e < n and c[e] == c[j]:
            e += 1
        if c[j]:
            out.append((j, e))
        j = e
    return out


def shrink(x, a):
    return np.sign(x) * np.maximum(np.abs(x) - a, 0)


def stance_plan(con, balls, lows, n, fps=60, split=0.13, still=(), hold=()):
    """stance runs per foot (list of [from, to)): tiny low hops are merged, long stances in which the body carried the raw foot
    away are split by a real step (never both feet at the same time, never inside the frames `still` = [(from, to)] of a set screener).
    hold = [(from, to)] (opt-in, play.holdStill, ZB-09): a foot that stands inside the window stays down until its end (a ball holder who fakes: no shuffle, no relanded pivot)"""
    C = []
    for i in range(2):
        c = close_runs(con[:, i].any(1), 3, 4)
        b, low = balls[i], lows[i]
        rs = runs(c)
        for (a0, a1), (b0, b1) in zip(rs[:-1], rs[1:]):
            g = b0 - a1
            d = np.linalg.norm(b[b0 + min(2, b1 - b0 - 1), :2] - b[max(a1 - 3, a0), :2])
            if (d < 0.035 and low[a1:b0].max() < 0.07) or (g < 5 and d < 0.06):
                c[a1:b0] = True
        for h0, h1 in hold:
            h0, h1 = max(0, h0), min(n, h1)
            on = np.where(c[h0:h1])[0]
            if len(on):
                c[h0 + on[0]:h1] = True
        C.append(c)
    # split
    for it in range(4):
        done = True
        for i in range(2):
            b = balls[i]
            for a0, a1 in runs(C[i]):
                L = a1 - a0
                if L < 30:
                    continue
                e = min(6, L // 4)
                p0, p1 = b[a0:a0 + e, :2].mean(0), b[a1 - e:a1, :2].mean(0)
                k = np.arange(a0 + 6, a1 - 18)
                if not len(k):
                    continue
                # largest travel inside a window of 0.35 s, and the overall travel
                w = 21
                q = np.minimum(k + w, n - 1)
                trav = np.linalg.norm(b[q, :2] - b[k, :2], axis=1)
                tot = max(np.linalg.norm(p1 - p0), np.linalg.norm(b[a0:a1, :2] - b[a0:a1, :2].mean(0), axis=1).max())
                if tot < split:
                    continue
                other = C[1 - i]
                # the other foot must stand through the whole step
                free = lambda x: not any(x + 12 > u and x < v for u, v in list(still) + list(hold))            # noqa: E731
                ok = np.array([other[max(0, x - 2):x + 14].all() and free(x) for x in k])
                if not ok.any():
                    continue
                score = trav - 0.04 * np.abs(k - 0.5 * (a0 + a1)) / max(L, 1)
                score = np.where(ok, score, -1)
                x = int(k[np.argmax(score)])
                # the step happens when the captured foot travels, not at the start of the window that contains the travel
                sp = np.linalg.norm(np.diff(b[x:min(x + w, n - 1) + 1, :2], axis=0), axis=1)
                y = int(np.clip(round(x + (np.arange(len(sp)) * sp).sum() / max(sp.sum(), 1e-9) - 5.5), k[0], k[-1]))
                if other[max(0, y - 2):y + 14].all() and free(y):
                    x = y
                C[i][x:x + 12] = False
                done = False
        if done:
            break
    return [runs(close_runs(c, 1, 2)) for c in C]


def athletic(rig, qc, hips, sc, drop, lean):
    """athletic posture layer before the foot lock: lower the pelvis (the leg IK bends the knees) and lean the trunk forward"""
    hips = hips.copy(); qc = qc.copy()
    hips[:, 2] -= drop * sc
    n = len(qc)
    y = yaw_of(qc[:, 0])
    left = np.stack([-np.sin(y), np.cos(y), np.zeros(n)], -1)
    q = axang(left, lean)                      # about the left axis: the chest goes forward
    up = [i for i, b in enumerate(BONES) if b.split('.')[0] in ('spine', 'chest', 'neck', 'head', 'clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')]
    qc[:, up] = qmul(q[:, None], qc[:, up])
    return qc, hips


def alive(qc, hips, speed, sc, seed, gate, fps=60):
    """small weight shift and breathing for a waiting player (feet stay planted: this runs before the foot lock). Every player has his own rhythm"""
    n = len(qc)
    r = np.random.default_rng(7000 + seed)
    t = np.arange(n) / fps
    w = gauss(((1 - smooth01((speed - 0.1) / 0.7)) * gate)[:, None], 12)[:, 0]
    f = np.array([0.33, 0.24, 0.29, 0.19]) * r.uniform(0.85, 1.2, 4)
    p = r.uniform(0, 2 * np.pi, 4)
    # the rhythm itself drifts: no metronome
    s = [np.sin(2 * np.pi * f[k] * t + p[k] + 0.7 * np.sin(2 * np.pi * 0.11 * t + p[(k + 1) % 4])) for k in range(4)]
    y = yaw_of(qc[:, 0])
    fw, lf = np.stack([np.cos(y), np.sin(y)], -1), np.stack([-np.sin(y), np.cos(y)], -1)
    hips, qc = hips.copy(), qc.copy()
    hips[:, :2] += sc * w[:, None] * (0.032 * s[0][:, None] * lf + 0.017 * s[1][:, None] * fw)
    hips[:, 2] -= sc * w * 0.008 * (1 + s[1]) * 0.5
    left = np.concatenate([lf, np.zeros((n, 1))], 1)
    q = qmul(qz(np.radians(2.2) * s[3] * w), axang(left, np.radians(1.3) * s[2] * w))
    for i, b in enumerate(BONES):
        if b.split('.')[0] in ('chest', 'neck', 'head', 'clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb'):
            qc[:, i] = qmul(q, qc[:, i])
    for k, x in enumerate('LR'):                                       # the forearms are never still either, each in its own time
        e = axang(left, np.radians(4.0) * np.sin(2 * np.pi * f[2 + k] * 1.4 * t + p[k] + 1.3) * w)
        for b in ('forearm', 'hand', 'fingers1', 'fingers2', 'thumb'):
            qc[:, IX[f'{b}.{x}']] = qmul(e, qc[:, IX[f'{b}.{x}']])
    return qc, hips


def straighten(qc, lim, k=0.65):
    """a trunk that leans further forward than `lim` (radians, per frame) is raised by a part of the excess; the arms go with it"""
    qc = qc.copy()
    n = len(qc)
    up = qrot(qc[:, IX['chest']], np.broadcast_to([0, 0, 1.0], (n, 3)))
    y = yaw_of(qc[:, IX['chest']])
    fwd = np.stack([np.cos(y), np.sin(y)], -1)
    a = np.arctan2((up[:, :2] * fwd).sum(-1), up[:, 2])
    ex = gauss((np.maximum(0, a - lim) * k)[:, None], 6)[:, 0]
    left = np.stack([-np.sin(y), np.cos(y), np.zeros(n)], -1)
    grp = {'spine': 0.45, 'chest': 1.0, 'neck': 1.0, 'head': 0.8}
    for i, b in enumerate(BONES):
        r = b.split('.')[0]
        w = grp.get(r, 1.0 if r in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb') else 0.0)
        if w:
            qc[:, i] = qmul(axang(left, -ex * w), qc[:, i])
    return qc


def footlock(rig, qc, hips, con, sc, widen=None, held=(), fps=60, reach=0.996, iters=2, return_dbg=False, still=(), stride=None, soft=None, hold=()):
    """returns corrected qc, hips and the feet track (n, 2, 4). held: [(gather, release)] of a player who ends a dribble or catches on the run;
    still: [(from, to)] frames of a screen he sets: no step; stride (n,): a foot farther than this from its hip joint (m, horizontal) is released: a low
    body would else make lunges out of the captured steps; soft (n, 2): 1 = added frames of a stance (ground.py), they do not
    move the spot on which the foot stands, 2 = an added step; both may be farther from the hip"""
    n = len(qc)
    qc, hips = qc.copy(), hips.copy()
    P = fk(rig, qc, hips, sc)
    feet = np.zeros((n, 2, 4))
    TA, TQ, TT, sup = [], [], [], []
    LK = []
    FS = [Foot(rig, s, sc) for s in 'LR']
    balls = [P[:, IX[f'foot.{F.s}']] + qrot(qc[:, IX[f'foot.{F.s}']], np.broadcast_to(F.ball, (n, 3))) for F in FS]
    heels = [P[:, IX[f'foot.{F.s}']] + qrot(qc[:, IX[f'foot.{F.s}']], np.broadcast_to(F.heel, (n, 3))) for F in FS]
    plan = stance_plan(con, balls, [np.minimum(b[:, 2], h[:, 2]) for b, h in zip(balls, heels)], n, still=still, hold=hold)
    for g, r in held:                         # two steps after the gather: a third foot that would land just before the ball is gone lands after it
        late = sorted((b, i, j) for i in range(2) for j, (b, e) in enumerate(plan[i]) if g < b <= r)[2:]
        for b, i, j in late[::-1]:
            e = plan[i][j][1]
            if r + 2 - b <= 14 and e > r + 6:
                plan[i][j] = (r + 2, e)
                last = max(((e2, i2, j2) for i2 in range(2) for j2, (b2, e2) in enumerate(plan[i2]) if (i2, j2) != (i, j) and g - 20 < b2 < b), default=None)
                if last and last[0] < r + 5:              # and the foot he stands on stays down until then: nobody hangs in the air with the ball
                    e2, i2, j2 = last
                    nxt = plan[i2][j2 + 1][0] - 6 if j2 + 1 < len(plan[i2]) else n
                    plan[i2][j2] = (plan[i2][j2][0], max(e2, min(r + 5, nxt)))
    for i, s in enumerate('LR'):
        F = FS[i]
        fi, ti = IX[f'foot.{s}'], IX[f'toe.{s}']
        fi_ = rig.index[f'foot.{s}']
        a = P[:, fi]
        qf = qc[:, fi]
        yaw, pit, rol = foot_angles(F, qf)
        yaw = np.unwrap(yaw)
        ball = balls[i]
        rs = plan[i]
        # long stances in which the raw foot travels: split at the fastest moment (a small step will appear)
        Bq = qf.copy(); Bp = ball.copy()
        lockP = np.full((n, 3), np.nan); lockQ = np.zeros((n, 4)); S_ = np.zeros(n)
        pitL = np.zeros(n)
        leg = (np.linalg.norm(rig.head[rig.index[f'shin.{s}']] - rig.head[rig.index[f'thigh.{s}']]) + np.linalg.norm(rig.head[fi_] - rig.head[rig.index[f'shin.{s}']])) * sc

        def apart(b, e, bpt, Q):
            """shift of this stance that keeps its sole clear of the other planted foot (further where a step was added: both feet are down for longer, the shins too)"""
            room = (0.105 if soft is None or not soft[b:e].any() else 0.17) * sc
            if not LK:
                return np.zeros(3)
            k = np.arange(b, e)
            m = LK[0][2][k] > 0
            if not m.any():
                return np.zeros(3)
            h = bpt + qrot(Q, np.broadcast_to(F.heel - F.ball, (len(k), 3)))
            tp = bpt + qrot(Q, np.broadcast_to(F.tip - F.ball, (len(k), 3)))
            o0, o1 = LK[0][0][k], LK[0][1][k]
            d = np.where(m, segdist(h * [1, 1, 0], tp * [1, 1, 0], o1 * [1, 1, 0], o0 * [1, 1, 0]), 9.0)
            x = int(np.argmin(d))
            if d[x] > room:
                return np.zeros(3)
            v = (0.5 * (h[x] + tp[x]) - 0.5 * (o0[x] + o1[x])) * [1, 1, 0]
            y = yaw_of(qc[k[x]:k[x] + 1, 0])[0]
            side = np.array([-np.sin(y), np.cos(y), 0.0]) * (1 if s == 'L' else -1)
            u = unit(unit(v) + 0.6 * side) if np.linalg.norm(v) > 0.03 else side
            return u * (room - d[x])

        def lock(b, e, shift=0.0):
            k = np.arange(b, e)
            tc = con[b:e, i, 1]
            w = np.hanning(len(k) + 2)[1:-1] + 0.05
            w = w * np.where(tc, 1.0, 0.25)
            if soft is not None and not (soft[b:e, i] == 1).all():
                w = w * np.where(soft[b:e, i] == 1, 1e-4, 1.0)
            A = (ball[k, :2] * w[:, None]).sum(0) / w.sum()
            if widen is not None and widen[k].max() > 0:       # a screener stands wide: anchor moved sideways, away from the other foot
                o = (balls[1 - i][k, :2]).mean(0)
                dv = A - o
                A = A + dv / max(np.linalg.norm(dv), 1e-3) * float(np.clip(0.62 * sc - np.linalg.norm(dv), 0, 0.15)) * float(np.percentile(widen[k], 80))
            A = A + np.broadcast_to(shift, 3)[:2]
            y0 = (yaw[k] * w).sum() / w.sum()
            yy = y0 + shrink(yaw[k] - y0, np.radians(14))
            pp = shrink(pit[k], np.radians(4))
            both = con[b:e, i].all(1).astype(float)
            both = gauss(both[:, None], 1.2)[:, 0] if len(k) > 3 else both
            pp = pp * (1 - np.clip(both, 0, 1))
            pp = np.where(pp < 0, np.maximum(pp, np.radians(-28)), np.minimum(pp, np.radians(62)))
            # toes up only at the heel strike: a standing foot is flat or on its ball
            pp = np.where(pp < 0, pp * (1 - smooth01((np.arange(len(k)) - 5) / 8)), pp)
            pp = np.where(np.maximum.accumulate(pp >= -0.01), np.maximum(pp, 0), pp)      # once flat, the toes do not come up again
            up = pp < -0.01                   # on the heel: no turn of the foot
            if up.any() and not up.all():
                x = np.where(~up)[0]
                yy = np.where(up, yy[x[np.argmin(np.abs(np.arange(len(k))[:, None] - x[None]), 1)]], yy)
            fl = np.where(both > 0.5)[0]
            if len(fl):                       # heel strike: the foot lands with the yaw it will stand on
                yy = np.where(np.arange(len(k)) < fl[0], yy[fl[0]], yy)
            if len(yy) > 5:
                yy = gauss(yy[:, None], 1.5)[:, 0]
            rr = np.clip(0.35 * rol[k], np.radians(-7), np.radians(7))
            Q, _ = foot_quat(F, yy, pp, rr)
            d = np.stack([np.cos(yy), np.sin(yy), np.zeros_like(yy)], -1)
            # flat foot: heel = anchor - L d. toe-up: the heel stays, the ball rises; heel-up: the ball stays
            heel = np.array([A[0], A[1], 0.0]) - F.L * d
            bpt = np.where((pp >= 0)[:, None], np.array([A[0], A[1], 0.0]), heel + qrot(Q, np.broadcast_to(F.ball - F.heel, (len(k), 3))))
            # how far the pelvis would have to come down for this ankle
            v = P[k, IX[f'thigh.{s}']] - (bpt - qrot(Q, np.broadcast_to(F.ball, (len(k), 3))))
            r = leg * reach
            nd = v[:, 2] - np.sqrt(np.maximum(r * r - np.minimum(np.linalg.norm(v[:, :2], axis=1), r * 0.995) ** 2, 1e-6))
            if stride is not None:
                nd = np.maximum(nd, np.where((np.linalg.norm(v[:, :2], axis=1) > stride[k]) & (soft is None or soft[b:e, i] == 0), 1.0, 0.0))
            return A, yy, pp, Q, bpt, nd

        for (b, e) in rs:
            for _ in range(5):                # a foot the body has left behind (or that lands too far ahead) is released, the pelvis is not pulled down to it
                A, yy, pp, Q, bpt, nd = lock(b, e)
                bad = nd > (0.055 if soft is None else 0.055 + 0.05 * (soft[b:e, i] > 0)) * sc
                if not bad.any() or e - b <= 5:
                    break
                g = np.where(~bad)[0]
                if not len(g):
                    b = e
                    break
                b2, e2 = b + g[0], b + g[-1] + 1
                if (b2, e2) == (b, e) or e2 - b2 < 4:
                    if e2 - b2 < 4:
                        b = e
                    break
                b, e = b2, e2
            if e - b < 3:
                continue
            if len(bpt) != e - b:             # shortened in the last pass
                A, yy, pp, Q, bpt, nd = lock(b, e)
            sh = np.zeros(3)
            for _ in range(2):
                dv = apart(b, e, bpt, Q)
                if np.linalg.norm(dv) < 1e-3:
                    break
                sh = sh + dv
                A, yy, pp, Q, bpt, nd = lock(b, e, sh)
            k = np.arange(b, e)
            lockP[k], lockQ[k], S_[k], pitL[k] = bpt, Q, 1.0, pp
            feet[k, i, :2] = A; feet[k, i, 3] = 1.0
        LK.append((lockP + qrot(lockQ, np.broadcast_to(F.tip - F.ball, (n, 3))), lockP + qrot(lockQ, np.broadcast_to(F.heel - F.ball, (n, 3))), S_.copy()))
        # offsets: exact in stance, interpolated in swing
        oP = np.zeros((n, 3)); oR = np.zeros((n, 3))
        on = S_ > 0
        if on.any():
            oP[on] = lockP[on] - ball[on]
            oR[on] = rotvec(qmul(lockQ[on], qconj(qf[on])))
            ks = np.where(on)[0]
            oP[:ks[0]], oR[:ks[0]] = oP[ks[0]], oR[ks[0]]
            oP[ks[-1] + 1:], oR[ks[-1] + 1:] = oP[ks[-1]], oR[ks[-1]]
            gaps = np.where(np.diff(ks) > 1)[0]
            for g in gaps:
                a0, a1 = ks[g], ks[g + 1]
                m = np.arange(a0 + 1, a1)
                w = smooth01((m - a0) / (a1 - a0))[:, None]
                oP[m] = oP[a0] * (1 - w) + oP[a1] * w
                oR[m] = oR[a0] * (1 - w) + oR[a1] * w
        nb = ball + oP
        nq = qmul(expmap(oR), qf)
        # swing clearance (a foot that travels is lifted, it never skims the floor) / no penetration
        heelp = nb + qrot(nq, np.broadcast_to(F.heel - F.ball, (n, 3)))
        low = np.minimum(nb[:, 2], heelp[:, 2])
        want = np.full(n, 0.004)
        for a0, a1 in runs(~on):
            u = (np.arange(a0, a1) - a0 + 1) / (a1 - a0 + 1)
            if a0 == 0 and a1 == n:
                continue
            if a0 == 0 or a1 == n:         # the clip starts or ends in mid-swing
                e = nb[a1] if a0 == 0 else nb[a0 - 1]
                o = nb[a0] if a0 == 0 else nb[a1 - 1]
                d = np.linalg.norm(e[:2] - o[:2])
                w = np.cos(0.5 * np.pi * u) if a0 == 0 else np.sin(0.5 * np.pi * u)
                if d > 0.03:
                    want[a0:a1] = np.clip(0.045 + 0.09 * d, 0.05, 0.10) * np.maximum(w, 0) ** 0.6
                continue
            d = np.linalg.norm(nb[a1, :2] - nb[a0 - 1, :2])
            hmin = np.clip(0.045 + 0.09 * d, 0.05, 0.10)
            want[a0:a1] = hmin * np.sin(np.pi * u) ** 0.6
        # the foot comes down only when it has arrived (and rises as it leaves): clearance grows with the distance to its anchors
        for a0, a1 in runs(~on):
            d = np.full(a1 - a0, 9.0)
            if a0 > 0:
                d = np.minimum(d, np.linalg.norm(nb[a0:a1, :2] - nb[a0 - 1, :2], axis=1))
            if a1 < n:
                d = np.minimum(d, np.linalg.norm(nb[a0:a1, :2] - nb[a1, :2], axis=1))
            want[a0:a1] = np.maximum(want[a0:a1], np.minimum(0.080, 0.55 * d))
        lift = np.maximum(0, want - low) * (~on)
        nb[:, 2] += lift
        # a foot close to the floor belongs to its anchor: horizontal travel happens while it is up (no skimming at lift-off / landing)
        low = np.minimum(nb[:, 2], nb[:, 2] + (heelp - ball - oP)[:, 2])
        for a0, a1 in runs(~on):
            z = low[a0:a1]
            top = z.max()
            thr = min(0.075, 0.9 * top)
            if thr < 0.036:
                continue
            w = smooth01((thr - z) / (thr - 0.030))
            pk = int(np.argmax(z))
            if a0 > 0:
                ws = np.minimum.accumulate(w[:pk + 1])
                nb[a0:a0 + pk + 1, :2] += (nb[a0 - 1, :2] - nb[a0:a0 + pk + 1, :2]) * ws[:, None]
            if a1 < n:
                we = np.minimum.accumulate(w[pk:][::-1])[::-1]
                nb[a0 + pk:a1, :2] += (nb[a1, :2] - nb[a0 + pk:a1, :2]) * we[:, None]
        # an even swing: the corrections above must not make the foot stutter in the air
        for a0, a1 in runs(~on):
            if a1 - a0 < 12 or a0 == 0 or a1 == n:
                continue
            x = nb[a0 - 1:a1 + 1, :2]
            u = np.linspace(0, 1, len(x))[:, None]
            line = x[0] * (1 - u) + x[-1] * u
            r = x - line
            j = np.arange(len(x))
            w = smooth01((np.minimum(j, j[::-1]) - 3) / 5.0)[:, None]
            nb[a0 - 1:a1 + 1, :2] = line + r * (1 - w) + gauss(np.concatenate([-r[5:0:-1], r, -r[-2:-7:-1]]), 1.6)[5:-5] * w
        ank = nb - qrot(nq, np.broadcast_to(F.ball, (n, 3)))
        # toes: flat on the floor in toe-off, raw relation otherwise
        rel = qmul(qconj(qf), qc[:, ti])
        nt = qmul(nq, rel)
        yl, pl, rl = foot_angles(F, nq)
        flat, _ = foot_quat(F, yl, np.zeros(n), 0 * rl)
        wt = gauss((on * smooth01((pl + np.radians(5)) / np.radians(4)))[:, None], 2.0)[:, 0]
        nt = _mix(nt, flat, wt)
        TA.append(ank); TQ.append(nq); TT.append(nt); sup.append(on)
    # a swinging foot passes beside the standing leg, not through it
    py = yaw_of(qc[:, 0])
    lf = np.stack([-np.sin(py), np.cos(py)], -1)
    for i, sg in ((0, 1.0), (1, -1.0)):
        d = TA[i][:, :2] - TA[1 - i][:, :2]
        lat = (d * lf).sum(-1) * sg
        clear = 0.13 * sc
        need = np.where(np.linalg.norm(d, axis=1) < clear, np.sqrt(np.maximum(clear ** 2 - (np.linalg.norm(d, axis=1) ** 2 - lat ** 2), 0)) - np.abs(lat), 0) * (~sup[i])
        if need.max() < 1e-3:
            continue
        side = np.where(lat > -0.04, 1.0, -1.0) * sg
        mx_ = np.max(np.stack([np.roll(np.pad(need * side, (4, 4)), j)[4:-4] for j in range(-2, 3)]), 0) + np.min(np.stack([np.roll(np.pad(need * side, (4, 4)), j)[4:-4] for j in range(-2, 3)]), 0)
        push = gauss(mx_[:, None], 2.2)[:, 0]
        for a0, a1 in runs(~sup[i]):
            u = (np.arange(a0, a1) - a0 + 1) / (a1 - a0 + 1)
            push[a0:a1] *= smooth01(np.minimum(u if a0 > 0 else 1.0, 1 - u if a1 < n else 1.0) * 5)
        push[sup[i]] = 0
        TA[i][:, :2] += lf * push[:, None]
    # pelvis: every stance ankle must be reachable
    L1 = [np.linalg.norm(rig.head[rig.index[f'shin.{s}']] - rig.head[rig.index[f'thigh.{s}']]) * sc for s in 'LR']
    L2 = [np.linalg.norm(rig.head[rig.index[f'foot.{s}']] - rig.head[rig.index[f'shin.{s}']]) * sc for s in 'LR']
    for it in range(iters):
        P = fk(rig, qc, hips, sc)
        need = np.zeros(n)
        push = np.zeros((n, 2))
        for i, s in enumerate('LR'):
            hp = P[:, IX[f'thigh.{s}']]
            d = hp - TA[i]
            r = (L1[i] + L2[i]) * reach
            dxy = np.linalg.norm(d[:, :2], axis=1)
            maxz = np.sqrt(np.maximum(r * r - np.minimum(dxy, r * 0.93) ** 2, 1e-6))
            nd = np.maximum(0, d[:, 2] - maxz)
            need = np.maximum(need, nd * np.where(sup[i], 1.0, 0.35))
            ov = np.maximum(0, dxy - r * 0.93) * sup[i]
            push -= unit(d[:, :2]) * ov[:, None]
        if need.max() > 1e-4:
            k = 5
            mx = np.max(np.stack([np.roll(np.pad(need, (k, k), 'edge'), j)[k:-k] for j in range(-k, k + 1)]), 0)
            hips[:, 2] -= gauss(mx[:, None], 3.0)[:, 0]
        if np.abs(push).max() > 1e-4:
            hips[:, :2] += gauss(push, 4.0) * 0.8
    P = fk(rig, qc, hips, sc)
    over = np.zeros((n, 2))
    for i, s in enumerate('LR'):
        th, sh, ft, to = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe'))
        hp = P[:, th]
        # heel rises when the foot is still out of reach (late push-off), about the ball of the foot
        q2, a2, ov = leg_ik(qc[:, th], qc[:, sh], hp, P[:, sh], P[:, ft], TA[i], L1[i], L2[i], reach)
        qc[:, th], qc[:, sh] = q2
        over[:, i] = ov
        qc[:, ft] = TQ[i]
        qc[:, to] = TT[i]
    if return_dbg:
        return qc, hips, feet, over
    return qc, hips, feet


def _mix(a, b, w):
    s = np.sign((a * b).sum(-1, keepdims=True)); s = np.where(s == 0, 1, s)
    return qnorm(a * (1 - w[:, None]) + b * s * w[:, None])


def leg_ik(qt, qs, hip, knee, ankle, target, l1, l2, reach=0.998):
    """rotate thigh and shin (world changes) so that the ankle reaches the target, keeping the knee plane"""
    n = len(qt)
    d0 = unit(ankle - hip)
    x = qrot(qt, np.broadcast_to([1.0, 0, 0], (n, 3)))
    hinge = unit(x - (x * d0).sum(-1, keepdims=True) * d0)
    e_h = np.cross(d0, hinge)
    kv = knee - hip
    e_a = kv - (kv * d0).sum(-1, keepdims=True) * d0
    ea = np.linalg.norm(e_a, axis=1)
    # a knee that a blend left behind the hip-ankle line comes back in front of it (the hinge of the thigh decides)
    w = (smooth01((ea / l1 - 0.06) / 0.14) * smooth01(((unit(e_a) * e_h).sum(-1) + 0.1) / 0.5))[:, None]
    e0 = unit(w * unit(e_a) + (1 - w) * e_h)
    d1 = target - hip
    D = np.linalg.norm(d1, axis=1)
    over = np.maximum(0, D - (l1 + l2) * reach)
    D = np.clip(D, abs(l1 - l2) + 0.02, (l1 + l2) * reach)
    d1 = unit(d1)
    e1 = qrot(between(d0, d1), e0)
    e1 = unit(e1 - (e1 * d1).sum(-1, keepdims=True) * d1)
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = np.sqrt(np.maximum(l1 * l1 - a * a, 0))
    K = hip + d1 * a[:, None] + e1 * h[:, None]
    A = hip + d1 * D[:, None]
    h0, h1 = np.cross(e0, d0), np.cross(e1, d1)
    R1 = align(knee - hip, h0, K - hip, h1)
    R2 = align(ankle - knee, h0, A - K, h1)
    return (qnorm(qmul(R1, qt)), qnorm(qmul(R2, qs))), A, over
