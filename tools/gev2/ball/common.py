"""E2A Graphics Engine V2 / BALL: shared constants, hand frames, body capsules and the small arm IK (numpy, vectorised).

Play space (metres): x across, y from the baseline to half court, z up, hoop (0, 1.575, 3.05), glass plane y = 1.2.
NOTE: `Anim.joints()['palmL']` is the finger TIP joint of the rig; the real palm centre and its normal come from
`rig.fingers[side].palm / palmN` (same point the V3.3 engine puts on the ball). `hands()` below returns those.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))
from anim import Anim, Rig, qconj, qmul, qnorm, qrot, rle  # noqa: E402,F401

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
G = 9.81
R = 0.121                 # ball radius
SKIN = 0.012              # palm point to ball surface when the hand is on the ball (rig palm sits 12 mm off the bone axis)
HOLD = R + SKIN           # palm centre -> ball centre
RIM = np.array([0.0, 1.575, 3.05])
RING_IN = 0.225           # inner radius of the ring (0.45 m)
TUBE = 0.009
RING_C = RING_IN + TUBE   # centre line of the ring tube
BOARD_Y, BOARD_T, BOARD_HW, BOARD_Z = 1.2, 0.03, 0.9, (2.9, 3.95)
NET_L = 0.45
E_FLOOR, E_RIM, E_BOARD = 0.79, 0.60, 0.70
UP = np.array([0.0, 0.0, 1.0])


def norm(v, eps=1e-9):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), eps)


def smooth(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def dot(a, b):
    return (np.asarray(a) * np.asarray(b)).sum(-1)


def from_to(a, b):
    """shortest rotation taking direction a to direction b (xyzw), vectorised"""
    a, b = norm(a), norm(b)
    c = np.cross(a, b)
    w = 1 + dot(a, b)
    bad = w < 1e-6
    q = np.concatenate([c, w[..., None]], -1)
    if np.any(bad):
        alt = np.cross(a, np.where(np.abs(a[..., :1]) < 0.9, np.array([1.0, 0, 0]), np.array([0, 1.0, 0])))
        q = np.where(bad[..., None], np.concatenate([alt, np.zeros_like(w)[..., None]], -1), q)
    return qnorm(q)


def rotvec(q):
    """quaternion (xyzw) -> rotation vector"""
    q = np.where(q[..., 3:4] < 0, -q, q)
    s = np.linalg.norm(q[..., :3], axis=-1, keepdims=True)
    ang = 2 * np.arctan2(s, q[..., 3:4])
    return np.where(s > 1e-9, q[..., :3] / np.maximum(s, 1e-9) * ang, 2 * q[..., :3])


def from_rotvec(v):
    v = np.asarray(v, float)
    a = np.linalg.norm(v, axis=-1, keepdims=True)
    k = np.where(a > 1e-9, np.sin(a / 2) / np.maximum(a, 1e-9), 0.5)
    return np.concatenate([v * k, np.cos(a / 2)], -1)


def limit_angle(q, mx):
    v = rotvec(q)
    a = np.linalg.norm(v, axis=-1, keepdims=True)
    return from_rotvec(v * np.minimum(1.0, mx / np.maximum(a, 1e-9)))


def lerp_at(P, x):
    """linear interpolation of a frame array P (n, ...) at fractional frame x (scalar or array)"""
    x = np.clip(np.asarray(x, float), 0, len(P) - 1)
    i = np.minimum(np.floor(x).astype(int), len(P) - 2) if len(P) > 1 else np.zeros_like(x, int)
    u = (x - i)
    u = u.reshape(u.shape + (1,) * (P.ndim - 1))
    return P[i] * (1 - u) + P[np.minimum(i + 1, len(P) - 1)] * u


def hermite(p0, v0, p1, v1, T, tau):
    """cubic Hermite between (p0, v0) at 0 and (p1, v1) at T; tau array (m,) -> (m, 3)"""
    T = max(T, 1e-6)
    u = np.clip(np.asarray(tau, float) / T, 0, 1)[..., None]
    h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    return h00 * p0 + h10 * T * np.asarray(v0) + h01 * p1 + h11 * T * np.asarray(v1)


# ------------------------------------------------------------------------------------------------------------- hands
class Hand:
    """per-frame frame of one hand: palm centre, unit normal out of the palm, finger direction, wrist, elbow, shoulder"""
    __slots__ = ('palm', 'n', 'ax', 'wr', 'el', 'sh', 'tip')

    def hold(self):
        return self.palm + self.n * HOLD


def hands(A, pid):
    p = A.players[pid]
    r = Rig.get(p.rig)
    H = r.fk(p.q, p.hips, p.sc)
    out = {}
    for s in 'LR':
        f, i = r.fingers[s], r.index[f'hand.{s}']
        h = Hand()

        def W(x):
            return H[:, i] + qrot(p.q[:, i], np.broadcast_to(qrot(qconj(r.R[i]), np.asarray(x) - r.head[i]) * p.sc, (len(p.q), 3)))

        def D(v):
            return qrot(p.q[:, i], np.broadcast_to(qrot(qconj(r.R[i]), np.asarray(v, float)), (len(p.q), 3)))
        h.palm, h.tip, h.n = W(f['palm']), W(f['T']), D(f['palmN'])
        h.ax = D(norm(np.array(f['K']) - np.array(f['W'])))
        h.wr, h.el, h.sh = H[:, i], H[:, r.index[f'forearm.{s}']], H[:, r.index[f'upperarm.{s}']]
        out[s] = h
    return out


def chest_frame(A, pid):
    """(forward, right) horizontal unit vectors of the chest, per frame"""
    p = A.players[pid]
    r = Rig.get(p.rig)
    i = r.index['chest']
    f = qrot(qmul(p.q[:, i], qconj(r.R[i])), np.broadcast_to([0.0, -1.0, 0.0], (len(p.q), 3)))
    f = norm(f * [1, 1, 0])
    return f, np.stack([f[:, 1], -f[:, 0], np.zeros(len(f))], -1)


# (name, bone a -> bone b (head joints) or rest point, radius at scale 1)
CAPS = [('trunk', 'hips', 'neck', 0.150), ('head', 'head', None, 0.115)] + \
    [(f'{n}{s}', f'{a}.{s}', f'{b}.{s}', rad) for s in 'LR' for n, a, b, rad in
     (('upperarm', 'upperarm', 'forearm', 0.05), ('forearm', 'forearm', 'hand', 0.04), ('thigh', 'thigh', 'shin', 0.085), ('shin', 'shin', 'foot', 0.058))]


def capsules(A, pid):
    """body volumes of a player: list of (name, a (n,3), b (n,3), radius)"""
    p = A.players[pid]
    r = Rig.get(p.rig)
    H = r.fk(p.q, p.hips, p.sc)
    out = []
    for name, a, b, rad in CAPS:
        P0 = H[:, r.index[a]]
        P1 = P0 + (H[:, r.index['head']] - H[:, r.index['neck']]) * 0.9 if b is None else H[:, r.index[b]]
        if name == 'head':
            P0 = P0 + (P1 - P0) * 0.5
        if name == 'trunk':
            P1 = P0 + (P1 - P0) * 0.88
        out.append((name, P0, P1, rad * p.sc))
    for s in 'LR':
        he = r.point(p.q, H, p.sc, f'foot.{s}', r.restJoints[f'heel{s}'] + [0, -0.03, 0.04])
        to = r.point(p.q, H, p.sc, f'foot.{s}', r.restJoints[f'toe{s}'])
        out.append((f'foot{s}', he, to, 0.045 * p.sc))
        f = r.fingers[s]
        i = r.index[f'hand.{s}']
        tip = H[:, i] + qrot(p.q[:, i], np.broadcast_to(qrot(qconj(r.R[i]), np.asarray(f['T']) - r.head[i]) * p.sc, (len(p.q), 3)))
        out.append((f'hand{s}', H[:, i], tip, 0.03 * p.sc))
    return out


def seg_dist(P, a, b):
    """distance from points P (n,3) to segments a-b (n,3), and the closest points"""
    d = b - a
    u = np.clip(dot(P - a, d) / np.maximum(dot(d, d), 1e-12), 0, 1)
    q = a + d * u[..., None]
    return np.linalg.norm(P - q, axis=-1), q


def clearance(P, caps, idx=None):
    """signed gap ball surface to body surface per capsule: dict name -> (n,) (negative = penetration)"""
    out = {}
    for name, a, b, rad in caps:
        aa, bb = (a, b) if idx is None else (lerp_at(a, idx), lerp_at(b, idx))
        out[name] = seg_dist(P, aa, bb)[0] - rad - R
    return out


def ring_gap(P):
    """ball surface to ring tube surface"""
    d = P - RIM
    rho = np.hypot(d[..., 0], d[..., 1])
    return np.hypot(rho - RING_C, d[..., 2]) - TUBE - R


def board_gap(P):
    lo = np.array([-BOARD_HW, BOARD_Y - BOARD_T, BOARD_Z[0]])
    hi = np.array([BOARD_HW, BOARD_Y, BOARD_Z[1]])
    q = np.clip(P, lo, hi)
    d = np.linalg.norm(P - q, axis=-1)
    inside = np.all((P > lo) & (P < hi), -1)
    return np.where(inside, -R, d - R)


# ------------------------------------------------------------------------------------------------------------- arm IK
def _runs(k):
    """splits a sorted frame list into contiguous runs (index arrays into k)"""
    return np.split(np.arange(len(k)), np.where(np.diff(k) > 1)[0] + 1)


def smooth_run(v, s):
    """gaussian smoothing of one run (m, ...) with repeated ends"""
    r = max(1, int(3 * s))
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    g /= g.sum()
    v = np.asarray(v, float)
    x = np.pad(v, [(r, r)] + [(0, 0)] * (v.ndim - 1), mode='edge')
    return np.stack([np.tensordot(g, x[a:a + 2 * r + 1], axes=(0, 0)) for a in range(len(v))])


PRONATION = (np.radians(-20), np.radians(200))      # palm normal about the forearm: 0 = biceps side (supine), 90 = midline, 180 = pronated


def arm_ik(A, pid, side, palm_to, n_to, w=None, limit=None, twist_share=0.65, bend_max=np.radians(68), swing_max=np.radians(40), cw=None, pole_to=None, pole_w=None, ease=0.0):
    """Moves one arm so that the palm centre goes to `palm_to` (n,3) with its normal turned toward `n_to` (n,3).
    Two-bone IK with the baked elbow plane kept (its jumps smoothed); the palm turns by forearm pronation inside the human range
    (PRONATION, measured from the elbow plane, never through the outside), continuous in time, plus a wrist swing.
    w (n,) scales the displacement, cw (n,) 0..1 the turn of the palm (default w). NaN targets = untouched frame.
    ease 0..1: the hand turns about its own palm normal until the fingers lie along the forearm (the palm stays where it is on the ball), which takes
    half of the bend out of the wrist.
    pole_to (n,3) with weight pole_w (n,) 0..1: where the elbow points to (a led arm) instead of the elbow plane of the file.
    Writes A.players[pid].q. Returns {'disp': wrist displacement (n,), 'asked', 'gap': palm distance left to the target}."""
    p = A.players[pid]
    r = Rig.get(p.rig)
    I = r.index
    n = len(p.q)
    ok = np.isfinite(palm_to).all(1)
    w = np.ones(n) if w is None else np.asarray(w, float)
    cw = w if cw is None else np.asarray(cw, float)
    ok &= (w > 1e-4) | (cw > 1e-4)
    res = {'disp': np.zeros(n), 'asked': np.zeros(n), 'gap': np.zeros(n)}
    k = np.where(ok)[0]
    if not len(k):
        return res
    H = r.fk(p.q[k], p.hips[k], p.sc)
    iu, ifo, ih = I[f'upperarm.{side}'], I[f'forearm.{side}'], I[f'hand.{side}']
    f = r.fingers[side]
    S, E, W = H[:, iu], H[:, ifo], H[:, ih]
    qu, qf, qh = p.q[k, iu], p.q[k, ifo], p.q[k, ih]
    ploc = qrot(qconj(r.R[ih]), np.asarray(f['palm']) - r.head[ih]) * p.sc
    nloc = qrot(qconj(r.R[ih]), np.asarray(f['palmN'], float))
    ww, cc = w[k][:, None], np.clip(cw[k], 0, 1)
    n0 = qrot(qh, np.broadcast_to(nloc, (len(k), 3)))
    P0 = W + qrot(qh, np.broadcast_to(ploc, (len(k), 3)))
    want = P0 + (palm_to[k] - P0) * ww
    nt = norm(np.where(np.isfinite(n_to[k]), n_to[k], n0))
    l1, l2 = np.linalg.norm(E - S, axis=1), np.linalg.norm(W - E, axis=1)
    runs = _runs(k)
    # elbow plane of the file; a plane that turns more than 14 deg in a frame is a jump: smoothed around it
    pole = norm((E - S) - norm(W - S) * dot(E - S, norm(W - S))[:, None])
    for q in runs:
        if len(q) < 5:
            continue
        turn = np.degrees(np.arccos(np.clip(dot(pole[q[1:]], pole[q[:-1]]), -1, 1)))
        bad = np.concatenate([[0], turn]) > 14
        if bad.any():
            m = np.convolve(bad.astype(float), np.ones(9), 'full')[4:4 + len(q)] > 0
            m = np.clip(smooth_run(m.astype(float), 1.5), 0, 1)
            m = np.minimum(m, np.minimum(np.arange(len(q)), np.arange(len(q))[::-1]) / 3.0)[:, None]
            pole[q] = norm(pole[q] * (1 - m) + smooth_run(pole[q], 3.0) * m)
    if pole_to is not None:
        pw = np.clip(pole_w[k], 0, 1)[:, None]
        pole = norm(pole * (1 - pw) + norm(pole_to[k]) * pw)
    W1, E1 = W.copy(), E.copy()
    qh1 = qh
    aloc = qrot(qconj(r.R[ih]), norm(np.asarray(f['K'], float) - np.asarray(f['W'], float)))
    bend0 = np.arccos(np.clip(dot(qrot(qh, np.broadcast_to(aloc, (len(k), 3))), norm(W - E)), -1, 1))
    bmax = np.maximum(bend_max, bend0 * (1 - cc))      # never bend a wrist further than an athlete can (or than the file already did)
    sg = -1.0 if side == 'R' else 1.0
    tw = tf = np.zeros(len(k))
    for it in range(4):  # wrist target depends on the hand rotation, the pronation axis on the wrist: a few passes converge
        ax = norm(W1 - E1)
        e1 = norm(-pole + ax * dot(pole, ax)[:, None])
        e2 = np.cross(ax, e1) * sg

        def ang(v):
            a, b = dot(v, e1), dot(v, e2)
            return np.arctan2(b, a), np.hypot(a, b) > 0.25
        ph0, ok0 = ang(n0)
        pht, okt = ang(nt)
        pht = np.clip((pht + np.pi / 2) % (2 * np.pi) - np.pi / 2, *PRONATION)
        tw, tf = np.zeros(len(k)), np.zeros(len(k))
        for q in runs:
            c = cc[q]
            if c.max() <= 1e-4:
                continue
            x = np.arange(len(q))
            a0, at = ph0[q], pht[q]
            if ok0[q].any() and not ok0[q].all():
                a0 = np.interp(x, x[ok0[q]], np.unwrap(a0[ok0[q]]))
            if okt[q].any() and not okt[q].all():
                at = np.interp(x, x[okt[q]], at[okt[q]])
            at = smooth_run(at, 2.5) if len(q) > 4 else at
            d = np.unwrap(at - np.unwrap(a0))
            # each contact spell turns the short way in and out (whole turns do not show while the weight is 1)
            on = np.where(c > 0.5)[0]
            o, prev = np.zeros(len(q)), None
            for z in (np.split(on, np.where(np.diff(on) > 1)[0] + 1) if len(on) else []):
                lo = 0 if prev is None else prev + int(np.argmin(c[prev:z[0] + 1]))
                mid = z[len(z) // 2] if c[z].max() < 0.999 else z[c[z] > 0.999][np.sum(c[z] > 0.999) // 2]
                if prev is None or c[lo] < 0.02:            # really let go in between: a new turn, otherwise go on with the last one
                    o[lo:mid + 1] = np.round(d[z[0]] / (2 * np.pi)) * 2 * np.pi
                o[mid + 1:] = np.round(d[z[-1]] / (2 * np.pi)) * 2 * np.pi
                prev = z[-1]
            t = (d - o) * c
            tw[q] = t
            u = np.clip((t + np.pi) % (2 * np.pi) - np.pi, -np.radians(110), np.radians(110))
            tf[q] = smooth_run(u, 2.5) if len(q) > 4 else u
        qtw = from_rotvec(ax * (tw * sg)[:, None])
        n1 = qrot(qtw, n0)
        sw = limit_angle(from_to(n1, nt), swing_max)
        sw = from_rotvec(rotvec(sw) * cc[:, None])
        qh1 = qnorm(qmul(sw, qmul(qtw, qh)))
        ha = qrot(qh1, np.broadcast_to(aloc, (len(k), 3)))
        if ease > 0:
            nn = qrot(qh1, np.broadcast_to(nloc, (len(k), 3)))
            pa, pf = ha - nn * dot(ha, nn)[:, None], ax - nn * dot(ax, nn)[:, None]
            psi = np.arctan2(dot(np.cross(pa, pf), nn), dot(pa, pf)) * smooth((np.linalg.norm(pf, axis=1) - 0.15) / 0.35)
            psi = np.clip(psi, -np.radians(50), np.radians(50)) * ease * cc
            for q in runs:
                psi[q] = smooth_run(psi[q], 2.0) if len(q) > 4 else psi[q]
            qh1 = qnorm(qmul(from_rotvec(nn * psi[:, None]), qh1))
            ha = qrot(qh1, np.broadcast_to(aloc, (len(k), 3)))
        be = np.arccos(np.clip(dot(ha, ax), -1, 1))
        qh1 = qnorm(qmul(from_rotvec(norm(np.cross(ha, ax)) * np.maximum(0, be - bmax)[:, None]), qh1))
        if it == 3 and cc.max() > 1e-4:           # last pass: the turn of the hand is smooth in time, the wrist is solved for it
            for q in runs:
                if len(q) > 6 and cc[q].max() > 1e-4:
                    v = qh1[q].copy()
                    flip = np.cumprod(np.concatenate([[1.0], np.where(dot(v[1:], v[:-1]) < 0, -1.0, 1.0)]))
                    v *= flip[:, None]
                    e = np.clip(5 * cc[q], 0, 1)[:, None]
                    qh1[q] = qnorm(v * (1 - e) + smooth_run(v, 2.0) * e)
        Wt = want - qrot(qh1, np.broadcast_to(ploc, (len(k), 3)))
        dv = Wt - W
        dl = np.linalg.norm(dv, axis=1)
        if limit is not None:
            Wt = W + dv * np.minimum(1.0, limit / np.maximum(dl, 1e-9))[:, None]
        d = Wt - S
        L = np.linalg.norm(d, axis=1)
        Lc = np.clip(L, np.abs(l1 - l2) + 0.02, (l1 + l2) * 0.995)
        u = d / np.maximum(L, 1e-9)[:, None]
        W1 = S + u * Lc[:, None]
        a = (l1**2 - l2**2 + Lc**2) / (2 * Lc)
        hgt = np.sqrt(np.maximum(0, l1**2 - a**2))
        po = norm(pole - u * dot(pole, u)[:, None])
        E1 = S + u * a[:, None] + po * hgt[:, None]
    res['asked'][k] = dl
    qu1 = qnorm(qmul(from_to(E - S, E1 - S), qu))
    qtf = from_rotvec(norm(W1 - E1) * (tf * sg * twist_share)[:, None])
    qf1 = qnorm(qmul(qtf, qmul(from_to(W - E, W1 - E1), qf)))
    dh = qmul(qh1, qconj(qh))
    for nm in ('fingers1', 'fingers2', 'thumb'):
        j = I[f'{nm}.{side}']
        p.q[k, j] = qnorm(qmul(dh, p.q[k, j]))
    p.q[k, iu], p.q[k, ifo], p.q[k, ih] = qu1, qf1, qh1
    res['disp'][k] = np.linalg.norm(W1 - W, axis=1)
    res['gap'][k] = np.linalg.norm(W1 + qrot(qh1, np.broadcast_to(ploc, (len(k), 3))) - want, axis=1)
    return res


def roll_hand(A, pid, side, ang):
    """turns a hand about its palm normal by ang (n,) radians: palm point and normal stay, fingers and wrist go round them, the arm follows"""
    p = A.players[pid]
    I = Rig.get(p.rig).index
    h = hands(A, pid)[side]
    k = np.abs(ang) > 1e-4
    t = from_rotvec(h.n * np.asarray(ang)[:, None])
    for nm in ('hand', 'fingers1', 'fingers2', 'thumb'):
        j = I[f'{nm}.{side}']
        p.q[k, j] = qnorm(qmul(t[k], p.q[k, j]))
    return arm_ik(A, pid, side, h.palm, h.n, k.astype(float), cw=np.zeros(len(p.q)))


def depop(A, pid, side, free=None, lim=5.0):
    """one-frame jumps of an arm in the baked motion (elbow, wrist or finger tip changing speed by more than lim m/s in a frame,
    seen from the chest, or the hand turning more than 25 degrees) are spread: on `free` frames (no ball in this hand) over about 10 frames by the shortest turn between the pose before and
    the pose after, elsewhere by local smoothing (the palm is put back on the ball afterwards). Returns the number of jumps found"""
    p = A.players[pid]
    r = Rig.get(p.rig)
    I = r.index
    J = A.joints(pid)
    n = len(p.q)
    acc = np.zeros(n)
    for j in ('el', 'wr', 'palm'):
        q = J[j + side] - J['chest']
        acc[1:-1] = np.maximum(acc[1:-1], np.linalg.norm(q[2:] - 2 * q[1:-1] + q[:-2], axis=1) * A.fps)
    hq = qmul(qconj(p.q[:, I['chest']]), p.q[:, I[f'hand.{side}']])
    roll = np.degrees(np.linalg.norm(rotvec(qmul(hq[1:], qconj(hq[:-1]))), axis=1))      # a hand turning over in one frame
    bad = np.where((acc > lim) | (np.concatenate([[0], roll]) > 25))[0]
    if not len(bad):
        return 0
    # windows around the jumps: [first - 5, last + 5], joined when they touch
    win, held = [], []
    free = np.ones(n, bool) if free is None else free
    for i in bad:
        if not free[i]:
            held.append(i)
            continue
        lo = hi = i
        while lo > max(0, i - 5) and free[lo - 1]:
            lo -= 1
        while hi < min(n - 1, i + 5) and free[hi + 1]:
            hi += 1
        if hi - lo < 5:
            held.append(i)
            continue
        if win and lo <= win[-1][1]:
            win[-1][1] = hi
        else:
            win.append([lo, hi])
    par = p.q[:, I['chest']]
    names = [f'upperarm.{side}', f'forearm.{side}', f'hand.{side}']
    hand0 = p.q[:, I[names[2]]].copy()
    m = np.zeros(n)
    for i in held:
        m = np.maximum(m, np.clip(1.6 - np.abs(np.arange(n) - i) / 6.0, 0, 1))
    m = smooth(m)[:, None]
    for nm in names:
        q = qmul(qconj(par), p.q[:, I[nm]])
        if held:
            for i in range(1, n):
                if dot(q[i], q[i - 1]) < 0:
                    q[i] = -q[i]
            q = qnorm(q * (1 - m) + smooth_run(q, 2.5) * m)
        for lo, hi in win:
            x = smooth((np.arange(lo, hi + 1) - lo) / max(1, hi - lo))[:, None]
            if hi - lo <= 28:                    # the short way from the pose before to the pose after
                q[lo:hi + 1] = qmul(from_rotvec(rotvec(qmul(q[hi:hi + 1], qconj(q[lo:lo + 1]))) * x), np.repeat(q[lo:lo + 1], hi - lo + 1, 0))
            else:
                v = q[lo:hi + 1].copy()
                for i in range(1, len(v)):
                    if dot(v[i], v[i - 1]) < 0:
                        v[i] = -v[i]
                e = np.minimum(1, 4 * np.minimum(x, 1 - x))
                q[lo:hi + 1] = qnorm(v * (1 - e) + smooth_run(v, 2.5) * e)
        p.q[:, I[nm]] = qnorm(qmul(par, q))
    dh = qmul(p.q[:, I[names[2]]], qconj(hand0))
    for nm in ('fingers1', 'fingers2', 'thumb'):
        j = I[f'{nm}.{side}']
        p.q[:, j] = qnorm(qmul(dh, p.q[:, j]))
    return len(win) + len(np.split(np.array(held), np.where(np.diff(held) > 4)[0] + 1)) * bool(held)


THUMB_OPEN = os.environ.get('GEV2_THUMB_OPEN', '1') != '0'     # the thumb may also open away from the ball and is kept out of it (V2.1 / round 1: it only closed, 0..1.1 rad,
THUMB_GRID = np.linspace(-0.6, 1.1, 35)                         # and a thumb already inside the ball at 0 stayed there: 40 to 140 frames per play with the thumb tip > 1 cm inside)


def curl_fingers(A, pid, side, ball, w):
    """fingers of one hand wrapped on the ball where w > 0 (same search as the V3 engine: finger tip, middle joint and thumb
    tip on the surface + 6 mm), blended by w (n,) with the baked fingers"""
    p = A.players[pid]
    r = Rig.get(p.rig)
    k = np.where(w > 1e-3)[0]
    if not len(k):
        return
    f = r.fingers[side]
    ih = r.index[f'hand.{side}']
    H = r.fk(p.q[k], p.hips[k], p.sc)
    Wr = H[:, ih]
    D = qmul(p.q[k, ih], np.broadcast_to(qconj(r.R[ih]), (len(k), 4)))
    m = len(k)

    def W(x):
        return Wr + qrot(D, np.broadcast_to((np.asarray(x) - np.asarray(f['W'])) * p.sc, (m, 3)))
    ax, tax = qrot(D, np.broadcast_to(np.asarray(f['axis'], float), (m, 3))), qrot(D, np.broadcast_to(np.asarray(f['thumbAxis'], float), (m, 3)))
    K, M, T, TB, TT = (W(f[c]) for c in ('K', 'M', 'T', 'TB', 'TT'))
    c = ball[k]
    pad = R + 0.006
    ths, th2s = np.linspace(-0.3, 1.45, 24), np.linspace(0, 1.5, 16)
    best = np.full(m, np.inf)
    bt, bt2 = np.full(m, 0.32), np.full(m, 0.05)
    for th in ths:
        q1 = from_rotvec(ax * th)
        M1 = K + qrot(q1, M - K)
        T0 = K + qrot(q1, T - K)
        gM = np.linalg.norm(M1 - c, axis=1) - pad
        for th2 in th2s:
            T1 = M1 + qrot(from_rotvec(ax * th2), T0 - M1)
            g = np.linalg.norm(T1 - c, axis=1) - pad
            err = np.abs(g) + 0.6 * np.abs(gM) + 4 * np.abs(np.minimum(0, gM)) + 4 * np.abs(np.minimum(0, g)) + 0.002 * (abs(th) + th2)
            u = err < best
            best, bt, bt2 = np.where(u, err, best), np.where(u, th, bt), np.where(u, th2, bt2)
    be, tb = np.full(m, np.inf), np.full(m, 0.16)
    for th in (THUMB_GRID if THUMB_OPEN else np.linspace(0, 1.1, 24)):
        g = np.linalg.norm(TB + qrot(from_rotvec(tax * th), TT - TB) - c, axis=1) - pad
        g = (np.abs(g) + 4 * np.abs(np.minimum(0, g)) if THUMB_OPEN else np.abs(g)) + 0.002 * abs(th)
        u = g < be
        be, tb = np.where(u, g, be), np.where(u, th, tb)
    # temporal smoothing of the angles (grid steps)
    def sm(v):
        g = np.exp(-0.5 * (np.arange(-3, 4) / 1.2) ** 2)
        g /= g.sum()
        cut = np.where(np.diff(k) > 1)[0] + 1
        return np.concatenate([np.convolve(np.pad(s, 3, mode='edge'), g, 'valid') for s in np.split(v, cut)])
    bt, bt2, tb = sm(bt), sm(bt2), sm(tb)
    ww = w[k][:, None]
    for nm, axs, ang in (('fingers1', ax, bt), ('fingers2', ax, bt + bt2), ('thumb', tax, tb)):
        j = r.index[f'{nm}.{side}']
        q = qnorm(qmul(qmul(from_rotvec(axs * ang[:, None]), D), np.broadcast_to(r.R[j], (m, 4))))
        q0 = p.q[k, j]
        q = np.where(dot(q, q0)[:, None] < 0, -q, q)
        p.q[k, j] = qnorm(q0 * (1 - ww) + q * ww)


def refresh_arm_morphs(A, pid):
    """elbow / shoulder corrective morph weights from the joint angles (same formula as the engine)"""
    p = A.players[pid]
    r = Rig.get(p.rig)
    if not p.morph_names:
        return
    if not p.morph.flags.writeable:
        p.morph = p.morph.copy()

    def d(name):
        i = r.index[name]
        return norm(qrot(qmul(p.q[:, i], np.broadcast_to(qconj(r.R[i]), (len(p.q), 4))), np.broadcast_to(r.tail[i] - r.head[i], (len(p.q), 3))))
    for c in r.raw.get('correctives') or []:
        if not (c['name'].startswith('elbow') or c['name'].startswith('shoulder')) or c['name'] not in p.morph_names:
            continue
        a, b = r.index[c['parent']], r.index[c['bone']]
        rest = np.arccos(np.clip(dot(norm(r.tail[a] - r.head[a]), norm(r.tail[b] - r.head[b])), -1, 1))
        now = np.arccos(np.clip(dot(d(c['parent']), d(c['bone'])), -1, 1))
        v = (rest - now) if c.get('mode') == 'raise' else (now - rest)
        p.morph[p.morph_names.index(c['name'])] = np.clip(v / np.radians(c['key']), 0, 1)


def fill(c, known, fps, gap_max=0.75, give=0.0, reach=0.09):
    """extend a correction c (n,k) known on `known` frames to every frame: smooth interpolation over short gaps, decay to 0 in 0.2 s
    elsewhere. give > 0: the hand already moves with that share of the ball's speed when it meets it (it reaches out up to `reach` m and
    gives) and follows through after letting it go"""
    n = len(c)
    out = np.where(known[:, None], c, 0.0)
    idx = np.where(known)[0]
    if not len(idx):
        return out
    dec = max(2, int(round(0.2 * fps)))
    t = np.arange(n)
    Lp = max(3, int(round(0.12 * fps)))

    def pulse(tau, v):
        k = min(give, reach * 27 / 4 / max(1e-9, Lp * float(np.linalg.norm(v))))
        x = np.clip(tau, 0, Lp)[:, None]
        return v * k * x * (1 - x / Lp) ** 2

    def vel(i, side):
        j = i + side
        return (c[j] - c[i]) * side if 0 <= j < n and known[j] else np.zeros(c.shape[1])
    for a, b in zip(idx[:-1], idx[1:]):
        if b - a > 1:
            m = t[a + 1:b]
            if (b - a) / fps <= gap_max:
                va = (c[a] - c[a - 1]) if a > 0 and known[a - 1] else np.zeros(c.shape[1])
                vb = (c[b + 1] - c[b]) if b + 1 < n and known[b + 1] else np.zeros(c.shape[1])
                L = b - a
                k = min(1.0, 4.0 / L)      # tangents fade on long gaps (no overshoot)
                out[a + 1:b] = hermite(c[a], va * k, c[b], vb * k, L, m - a)
            else:
                out[a + 1:b] = c[a] * (1 - smooth((m - a) / dec))[:, None] + c[b] * (1 - smooth((b - m) / dec))[:, None] + pulse(m - a, vel(a, -1)) - pulse(b - m, vel(b, 1))
    a, b = idx[0], idx[-1]
    out[:a] = c[a] * (1 - smooth((a - t[:a]) / dec))[:, None] - pulse(a - t[:a], vel(a, 1))
    out[b + 1:] = c[b] * (1 - smooth((t[b + 1:] - b) / dec))[:, None] + pulse(t[b + 1:] - b, vel(b, -1))
    return out
