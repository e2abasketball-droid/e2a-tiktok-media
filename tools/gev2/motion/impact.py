"""What a hit does to the two men of a screen, and to the defenders under a dunk. Used by screening.py, behave.screen_trunk and dunk.py; every
function takes times, places and skins from the play, nothing is written per play.

give        how far a body goes with a push and how it comes back: 0.10 s in, most of it back in 0.25 s, a small push against it at the end
stay_low    the screened defender keeps his stance while he fights over the screen: hips low, trunk forward, he only gets up when he runs
fight       ... his shoulder on the side of the screener goes down and first through the gap, chest and head follow a little later
plant_hit   he meets the screener with a foot on the floor: a flight that falls on the contact becomes a stance
knees_apart his knee goes round the knee of the screener, the foot stays
duck        a defender beside a dunk turns his face away, bends and lifts a forearm, then comes up again
"""
import numpy as np

from anim import BONES
from engine import IX, athletic, fk, leg_ik
from mx import axang, expmap, gauss, qconj, qmul, qz, rotvec, segdist, smooth01, unit, yaw_of
from plan import dilate

FPS = 60
STAND = 1.187                                  # pelvis of the rig on straight legs (m, sc = 1)
# posture of the screened defender: a man who meets the screener with his front or side, and one who is hit from behind
FRONT = dict(low=0.83, high=0.88, lean=20.0, late=0, dip=7.0, lead=15.0, max=24.0)
BEHIND = dict(low=0.88, high=0.88, lean=26.0, late=20, dip=12.0, lead=30.0, max=20.0)
TRUNK = {'spine': 0.45, 'chest': 1.0, 'neck': 0.8, 'head': 0.5}
ARMS = ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')


def bump(n, a, b, up, down):
    f = np.arange(n)
    return smooth01((f - (a - up)) / max(up, 1)) * smooth01(((b + down) - f) / max(down, 1))


def give(n, c, load, rest=0.35, push=0.16):
    """share of the give per frame: c = frame of the contact, load = frames for which the other man leans on him"""
    x = (np.arange(n) - c + 1) / FPS
    w = smooth01(x / 0.10) * (1 - (1 - rest) * smooth01((x - 0.12) / 0.26)) * (1 - smooth01((x - (load + 6) / FPS) / 0.34))
    return w - push * np.exp(-((x - 0.46) / 0.10) ** 2)


def turn_trunk(qc, q):
    """rotation q (n, 4) on the trunk and everything it carries, less at the bottom and at the head"""
    qc = qc.copy()
    v = rotvec(q)
    for i, b in enumerate(BONES):
        r = b.split('.')[0]
        k = TRUNK.get(r, 1.0 if r in ARMS else 0.0)
        if k:
            qc[:, i] = qmul(expmap(v * k), qc[:, i])
    return qc


def twist_room(qc, a, most=46.0):
    """turn a (n,) of the trunk, cut to what is left: a trunk twists about 45 degrees on its hips, no more"""
    has = (yaw_of(qc[:, IX['chest']]) - yaw_of(qc[:, IX['hips']]) + np.pi) % (2 * np.pi) - np.pi
    lim = np.maximum(np.radians(most), np.abs(has))
    return gauss((np.clip(has + a, -lim, lim) - has)[:, None], 3)[:, 0]


def stay_low(rig, qc, hips, sc, c, load, low, high, lean, late=0, up=20, out=34, **_):
    """hips not above `low` of standing at the contact, rising to `high` when he is past the screener; trunk forward by `lean` degrees or more"""
    n = len(qc)
    f = np.arange(n)
    w = bump(n, c - 2, c + load + 16, up, out)
    if late:                                                                  # hit from behind: his chest is stopped first, he gets low and goes after it
        w = w * smooth01((f - c - 0.4 * late) / late)
    top = (low + (high - low) * smooth01((f - c - load) / 26)) * STAND * sc
    drop = gauss((np.clip(hips[:, 2] - top, 0, 0.24 * sc) * w)[:, None], 4)[:, 0]
    P = fk(rig, qc, hips, sc)
    y = yaw_of(qc[:, 0])
    v = P[:, IX['neck']] - P[:, IX['hips']]
    now = np.arctan2(v[:, 0] * np.cos(y) + v[:, 1] * np.sin(y), v[:, 2])
    more = gauss((np.clip(np.radians(lean) - now, 0, np.radians(26)) * w)[:, None], 5)[:, 0]
    return athletic(rig, qc, hips, sc, drop / sc, more)


def fight(qc, sc, root, scr, c, load, dip, lead, **_):
    """the shoulder beside the screener goes down and through first: roll towards him, then the trunk turns so that this shoulder leads along the way"""
    n = len(qc)
    y = gauss(np.unwrap(yaw_of(qc[:, 0]))[:, None], 6)[:, 0]
    fw, lf = np.stack([np.cos(y), np.sin(y)], -1), np.stack([-np.sin(y), np.cos(y)], -1)
    to = unit(gauss(scr - root, 4))
    side = np.sign((to * lf)[c:c + load].sum(-1).mean()) or 1.0              # +1: the screener is on his left
    w = bump(n, c + 6, c + load + 8, 16, 26)
    roll = axang(np.stack([fw[:, 0], fw[:, 1], np.zeros(n)], -1), -side * np.radians(dip) * w)      # about the way he looks: left shoulder down = turn to the left
    turn = qz(twist_room(qc, -side * np.radians(lead) * bump(n, c + 10, c + load + 2, 16, 24)))
    return turn_trunk(qc, qmul(roll, turn))


def plant_hit(rig, qc, hips, sc, feet, c, load, longest=4):
    """between the contact and the end of the load there is no gap of more than `longest` frames without a foot on the floor: the foot that is about to come down
    comes down earlier, the one that leaves stays a little longer. Changes `feet` in place; after the foot lock"""
    n = len(qc)
    f = np.arange(n)
    qc = qc.copy()
    done = set()
    for _ in range(4):
        air = ~(feet[:, :, 3] > 0.5).any(1)
        k = [x for x in range(max(2, c - 2), min(n - 20, c + load)) if air[x] and x not in done]
        if not k:
            break
        a = b = k[0]
        while b < n - 1 and air[b]:
            b += 1
        while a > 1 and air[a - 1]:
            a -= 1
        done |= set(range(a, b))
        need = b - a - longest
        if need <= 0 or b >= n - 2:
            continue
        P = fk(rig, qc, hips, sc)
        for at, sg in ((b, -1), (a - 1, 1)):                                                  # the next stance, then the last one
            i = int(np.argmax(feet[at, :, 3]))
            s = 'LR'[i]
            th, sh, j, to = (IX[f'{x}.{s}'] for x in ('thigh', 'shin', 'foot', 'toe'))
            l1, l2 = [float(np.linalg.norm(rig.head[u] - rig.head[v])) * sc for u, v in ((th, sh), (sh, j))]
            m = 0
            while m < min(need, 20 if sg < 0 else 12) and np.linalg.norm(P[at + sg * (m + 1), th] - P[at, j]) < 0.985 * (l1 + l2):
                m += 1
            if m < 1:
                continue
            u = sg * (f - at)                                                                  # frames away from the stance
            w = np.where(u > 0, 1 - smooth01((u - m) / 9.0), 0.0)
            own = feet[:, i, 3] > 0.5                                                           # never into another stance of the same foot
            far = np.where(own & (u > 0))[0]
            if len(far):
                w = w * smooth01((np.abs(far - at).min() - u) / 5.0)
            t2 = P[:, j] * (1 - w[:, None]) + P[at, j] * w[:, None]
            t2[:, 2] += 0.03 * sc * 4 * w * (1 - w)
            qf = qmul(expmap(rotvec(qmul(qc[at:at + 1, j], qconj(qc[:, j]))) * w[:, None]), qc[:, j])
            (u1, u2), _, _ = leg_ik(qc[:, th], qc[:, sh], P[:, th], P[:, sh], P[:, j], t2, l1, l2)
            on = w > 1e-4
            qc[on, th], qc[on, sh], qc[on, j], qc[on, to] = u1[on], u2[on], qf[on], qf[on]
            r = (u > 0) & (u <= m)
            feet[r, i] = [*feet[at, i, :3], 1]
            need -= m
            if need <= 0:
                break
    return qc


def knees_apart(rig, qc, hips, sc, scr, c, load, inside=0.012, most=18.0):
    """his knee passes beside the knee of the screener: the leg turns about the line from hip to ankle by the degrees that are missing. The foot stays"""
    n, s2 = len(qc), scr['q'].sc
    f, qc = np.arange(n), qc.copy()
    legs = lambda P, s, k: [(P[:, IX[f'thigh.{s}']], P[:, IX[f'shin.{s}']], 0.090 * k), (P[:, IX[f'shin.{s}']], P[:, IX[f'foot.{s}']], 0.05 * k)]      # noqa: E731
    P2 = fk(scr['rig'], scr['qc'], scr['hips'], s2)
    other = [x for t in 'LR' for x in legs(P2, t, s2)]
    for _ in range(3):
        for s in 'LR':
            P = fk(rig, qc, hips, sc)
            H, K, F = (P[:, IX[f'{x}.{s}']] for x in ('thigh', 'shin', 'foot'))
            need = np.max([ra + rb - inside - segdist(a0, a1, b0, b1) for a0, a1, ra in legs(P, s, sc) for b0, b1, rb in other], 0)
            need = np.clip(need, 0, 0.09) * ((f > c - 16) & (f < c + load + 40))
            m = int(need.argmax())
            if need[m] < 0.004:
                continue
            ax = unit(F - H)
            r = K - H - ((K - H) * ax).sum(-1, keepdims=True) * ax
            R = np.linalg.norm(r, axis=-1)
            his = min((P2[m, IX[f'shin.{t}']] for t in 'LR'), key=lambda x: float(np.linalg.norm(x - K[m])))
            sg = np.sign(np.cross(ax[m], r[m]) @ (K[m] - his)) or 1.0
            a = np.clip(1.15 * need / np.maximum(R, 0.12), 0, np.radians(most))
            q = axang(ax, sg * gauss(dilate(a, 4)[:, None], 3)[:, 0])
            for b in ('thigh', 'shin'):
                qc[:, IX[f'{b}.{s}']] = qmul(q, qc[:, IX[f'{b}.{s}']])
    return qc


def duck(rig, qc, hips, sc, t0, away, near, deg=24.0, turn=32.0, sink=0.10, keep=26, arm=0.9):
    """a defender beside a dunk: from frame t0 he turns his face and chest away, bends and gives at the knees, the forearm on that side goes up in front of the head;
    then he comes up again. away (2,) = direction from the dunk to him, near = side of the dunk ('L' or 'R'). The feet stay where they are"""
    from behave import reach
    n = len(qc)
    f = np.arange(n)
    w = smooth01((f - t0) / 11.0) * (1 - smooth01((f - t0 - keep) / 30.0))
    P0 = fk(rig, qc, hips, sc)
    y = yaw_of(qc[:, 0])
    left = np.stack([-np.sin(y), np.cos(y), np.zeros(n)], -1)
    want = float((np.arctan2(away[1], away[0]) - yaw_of(qc[t0:t0 + 1, IX['chest']])[0] + np.pi) % (2 * np.pi) - np.pi)      # one way for the whole move
    a = twist_room(qc, np.full(n, np.clip(want, -np.radians(turn), np.radians(turn)))) * w
    qc = turn_trunk(qc, qmul(qz(gauss(a[:, None], 4)[:, 0]), axang(left, np.radians(deg) * w)))
    hips = hips.copy()
    hips[:, 2] -= sink * sc * w
    P = fk(rig, qc, hips, sc)
    for s in 'LR':
        th, sh, j = (IX[f'{x}.{s}'] for x in ('thigh', 'shin', 'foot'))
        l1, l2 = [float(np.linalg.norm(rig.head[u] - rig.head[v])) * sc for u, v in ((th, sh), (sh, j))]
        (u1, u2), _, _ = leg_ik(qc[:, th], qc[:, sh], P[:, th], P[:, sh], P[:, j], P0[:, j], l1, l2)
        on = w > 1e-4
        qc[on, th], qc[on, sh] = u1[on], u2[on]
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    lf = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1)
    sg, zz = (1 if near == 'L' else -1), np.array([0, 0, 1.0])
    if arm > 0:
        qc = reach(rig, qc, hips, sc, near, 0.62 * fw + 0.55 * zz + 0.30 * sg * lf, 0.60, unit(0.8 * sg * lf + 0.5 * zz), arm * w * smooth01((f - t0) / 18.0), curl=0.2, elbow=(0.6, 0.5, 0.3))
    return qc, hips
