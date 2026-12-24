"""Basketball behaviour on top of the captured bodies. Everything is decided from the play (distances, times, events), never per play:

contests       the closest defenders react to a shot: vertical jump with one or two arms up, or a close-out with a high hand; helpers show a hand
landing space  a defender gives the shooter room to come down; two defenders do not end in the same place
dribble        a probing handler sits low and wide, the ball stays by his hip, the free arm guards it
screens        the screened defender feels the screener: he slows down, turns his shoulder into the gap, reaches round, then chases
follow-through shooting arm up, wrist down, for half a second after the release (jump shot); after a layup it comes down with the body (V3)
"""
import os

import numpy as np

import impact

from anim import BONES, Rig
from engine import IX, Foot, athletic, fk, foot_quat, leg_ik
from layers import arm_ik, between, mixc, splice
from layers import palm as palm_of
from mx import align, axang, gauss, qmul, qrot, qz, segdist, smooth01, unit, wrap, yaw_of
from plan import FPS, HOLD, LA, TO, bump, dilate
from retarget import REST

G = 9.81
SETTLE = os.environ.get('GEV2_SETTLE', '1') != '0'      # V3 default; GEV2_SETTLE=0 = the arms of V2.1 after a release (held up, then dropped)
UP_SIDE = (0.25, 0.9)        # a contesting hand rises beside the own body, not through the shooter


def hermite(p0, v0, p1, v1, T, t):
    u = np.clip(t / T, 0, 1)
    return (2 * u**3 - 3 * u**2 + 1) * p0 + (u**3 - 2 * u**2 + u) * T * v0 + (-2 * u**3 + 3 * u**2) * p1 + (u**3 - u**2) * T * v1


# ------------------------------------------------------------------------------------------------ the jump

def jump_body(rig, sc, qa, ha, ca, root, face, f0):
    """whole body of a vertical contest: gather, both feet push, stretched in the air, both feet land under him, knees give. Spliced into body A"""
    n = len(qa)
    a, b = f0 - 32, min(n, f0 + 46)
    to, la, cr = f0 + TO, f0 + LA, f0 + TO - 10
    if a < 3 or la + 6 >= n:
        return qa, ha, ca, None
    f = np.arange(n)
    ya = np.unwrap(yaw_of(qa[:, 0]))
    y = ya + wrap(gauss(np.unwrap(face)[:, None], 6)[:, 0] - ya) * smooth01((f - a) / 18)
    y = gauss(np.unwrap(y)[:, None], 3)[:, 0]
    fw, lf = np.stack([np.cos(y), np.sin(y)], -1), np.stack([-np.sin(y), np.cos(y)], -1)
    # pelvis height: standing height, crouch, ballistic flight, absorption
    H = rig.head[IX['hips']][2] * sc
    V, t = G * (LA - TO) / FPS / 2, f / FPS
    zc, zt, zl = 0.845 * H, 0.985 * H + 0.075 * sc, 0.865 * H
    z = np.where(f < cr, hermite(ha[a, 2], 0, zc, 0, (cr - a) / FPS, t - a / FPS), 0.0)
    z = np.where((f >= cr) & (f < to), hermite(zc, 0, zt, V, (to - cr) / FPS, t - cr / FPS), z)
    z = np.where((f >= to) & (f < la), zt + V * (t - to / FPS) - 0.5 * G * (t - to / FPS) ** 2, z)
    z = np.where((f >= la) & (f < la + 11), hermite(zt, -V, zl, 0, 11 / FPS, t - la / FPS), z)
    z = np.where(f >= la + 11, hermite(zl, 0, ha[min(b, n - 1), 2], 0, max(b - la - 11, 1) / FPS, t - (la + 11) / FPS), z)
    hb = np.concatenate([root, z[:, None]], 1)
    # trunk: forward in the crouch and in the landing, upright in the air
    lean = np.radians(19 * bump(n, cr - 2, cr + 2, 18, 8) + 15 * bump(n, la + 8, la + 14, 9, 22) + 2)
    left = np.concatenate([lf, np.zeros((n, 1))], 1)
    yawq = qz(y + np.pi / 2)
    qb = qa.copy()
    base = qmul(axang(left, lean * 0.45), yawq)
    up = qmul(axang(left, lean), yawq)
    qb[:, IX['hips']] = base
    qb[:, IX['spine']] = qmul(axang(left, lean * 0.8), yawq)
    for bone in ('chest', 'neck', 'head'):
        qb[:, IX[bone]] = up
    d = qmul(up, _inv(qa[:, IX['chest']]))
    for s in 'LR':
        for bone in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb'):
            qb[:, IX[f'{bone}.{s}']] = qmul(d, qa[:, IX[f'{bone}.{s}']])
    # feet: hip width under the body, off the toes, hanging in the air, toes first at the landing
    Pa = fk(rig, qa, ha, sc)
    cb = ca.copy()
    pitch = np.radians(np.where(f < to, 50 * smooth01((f - to + 7) / 7), np.where(f < la, 50 - 32 * smooth01((f - to) / (la - to)), 18 * smooth01((la + 5 - f) / 5))))
    for i, (s, sg) in enumerate((('L', 1), ('R', -1))):
        F = Foot(rig, s, sc)
        fi = IX[f'foot.{s}']
        an = root[cr] + sg * 0.205 * sc * lf[cr] + 0.05 * fw[cr]
        old = (Pa[a, fi] + qrot(qa[a:a + 1, fi], F.ball[None])[0])[:2]
        if ca[a, i].any() and np.linalg.norm(old - an) < 0.13:
            an = old
            swing = None
        else:                                  # gather step, one foot after the other
            swing = (a + 1, a + 11) if i == 0 else (a + 10, a + 20)
        Q, _ = foot_quat(F, y + sg * np.radians(9), pitch, np.zeros(n))
        move = root[np.clip(f, to, la)] - root[to]
        ball = np.concatenate([an + move, np.zeros((n, 1))], 1)
        ank = ball - qrot(Q, np.broadcast_to(F.ball, (n, 3)))
        air = (f > to) & (f < la)
        u = np.clip((f - to) / (la - to), 0, 1)
        hang0, hang1 = z[to] - ank[to, 2], z[la] - ank[la, 2]
        hang = hang0 * (1 - u) + hang1 * u - 0.055 * sc * np.sin(np.pi * u) ** 0.8           # knees a little bent at the top
        ank[:, 2] = np.where(air, z - hang, ank[:, 2])
        ank[:, :2] -= np.where(air, 0.07 * sc * np.sin(np.pi * u), 0)[:, None] * fw
        lq = qz(y + np.pi / 2 + sg * np.radians(8))
        side = np.concatenate([lf, np.zeros((n, 1))], 1)
        th, sh = IX[f'thigh.{s}'], IX[f'shin.{s}']
        qb[:, th] = qmul(axang(side, np.full(n, -np.radians(30))), lq)
        qb[:, sh] = qmul(axang(side, np.full(n, np.radians(30))), lq)
        P = fk(rig, qb, hb, sc)
        l1 = np.linalg.norm(rig.head[rig.index[f'shin.{s}']] - rig.head[rig.index[f'thigh.{s}']]) * sc
        l2 = np.linalg.norm(rig.head[rig.index[f'foot.{s}']] - rig.head[rig.index[f'shin.{s}']]) * sc
        (qb[:, th], qb[:, sh]), _, _ = leg_ik(qb[:, th], qb[:, sh], P[:, th], P[:, sh], P[:, fi], ank, l1, l2, 0.995)
        qb[:, fi] = Q
        qb[:, IX[f'toe.{s}']] = Q
        cb[a:b, i] = True
        cb[to - 6:la + 3, i, 0] = False
        cb[to + 1:la, i, 1] = False
        if swing:
            cb[swing[0]:swing[1], i] = False
    q, h, c = splice(qa, ha, ca, qb, hb, cb, a, b, half=0.075)
    c[to + 1:la] = False
    return q, h, c, (a, b)


def _inv(q):
    return q * np.array([-1, -1, -1, 1.0])


# ------------------------------------------------------------------------------------------------ arms

def open_hand(rig, s, qh, curl=0.10):
    """long fingers, a little spread: rotations of the finger bones for the hand rotation qh"""
    fg = rig.fingers[s]
    ax, ta = np.array(fg['axis']), np.array(fg['thumbAxis'])
    return {'fingers1': qmul(qh, np.broadcast_to(axang(ax, np.array(curl)), qh.shape)), 'fingers2': qmul(qh, np.broadcast_to(axang(ax, np.array(curl * 1.6)), qh.shape)),
            'thumb': qmul(qh, np.broadcast_to(axang(ta, np.array(0.05)), qh.shape))}


def elbow_side(S, E, H, d, pole, w):
    """(n, 3) where the elbow points: from its own side (S, E, H = shoulder, elbow, hand now; d = where the hand goes) to `pole` with weight w. A blend of directions: a
    blend of angles takes an elbow that starts on the far side over the shoulder, and it stays there as long as the weight is not 1"""
    d0 = unit(H - S)
    e = E - S
    e = e - (e * d0).sum(-1, keepdims=True) * d0
    e = qrot(between(d0, d), e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 0.08))          # a straight arm has no side of its own
    p = unit(pole - (pole * d).sum(-1, keepdims=True) * d)
    return unit(gauss(e * (1 - w[:, None]) + p * w[:, None], 3) + 1e-9)


def reach(rig, qc, hips, sc, s, way, share, palm, w, curl=0.10, fingers=None, via=(1.0, 0.35), elbow=(0.9, 0.25, 0.25)):
    """arm of side s along `way` (n, 3) from its shoulder, `share` of its length, fingers along the arm (or `fingers`), palm towards `palm`.
    via = (forward, outward): side on which a hand passes the shoulder on its way; elbow = (outward, down, back): where the elbow points"""
    n = len(qc)
    P = fk(rig, qc, hips, sc)
    ua, fo, ha = (rig.index[f'{b}.{s}'] for b in ('upperarm', 'forearm', 'hand'))
    fr = rig.fingers[s]
    L = (np.linalg.norm(rig.head[fo] - rig.head[ua]) + np.linalg.norm(rig.head[ha] - rig.head[fo])) * sc
    way = unit(way)
    fing = way if fingers is None else unit(fingers)
    pn = unit(palm - (palm * fing).sum(-1, keepdims=True) * fing)
    qh = align(np.broadcast_to(REST[f'hand.{s}'][0], (n, 3)), np.broadcast_to(REST[f'hand.{s}'][1], (n, 3)), fing, pn)
    share = np.broadcast_to(np.asarray(share, float), (n,))
    cy = yaw_of(qc[:, IX['chest']])
    fwd = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    out = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1) * (1 if s == 'L' else -1)
    # the hand travels on an arc round the shoulder (through the front, never through the chest): direction and length are blended, not the position
    c = P[:, IX[f'hand.{s}']] - P[:, IX[f'upperarm.{s}']]
    cl = np.linalg.norm(c, axis=1, keepdims=True)
    w = np.asarray(w, float)
    u = w[:, None]
    d = unit(c / np.maximum(cl, 1e-6) * (1 - u) + way * u + (via[0] * fwd + via[1] * out) * 1.6 * u * (1 - u) * (1 - (c / np.maximum(cl, 1e-6) * way).sum(-1, keepdims=True)) / 2)
    qhb = mixc(qc[:, IX[f'hand.{s}']], qh, w)
    fr_ = np.broadcast_to((np.array(fr['palm']) - np.array(fr['W'])) * sc, (n, 3))
    tgt = P[:, IX[f'upperarm.{s}']] + d * (cl * (1 - u) + (L * share)[:, None] * u) + qrot(qhb, fr_)
    pole = elbow[0] * out - np.array([0, 0, elbow[1]]) - elbow[2] * fwd
    on = smooth01(w / 0.12)
    fg = open_hand(rig, s, qhb, curl)
    keep = {b: qmul(qhb, qmul(_inv(qc[:, IX[f'hand.{s}']]), qc[:, IX[f'{b}.{s}']])) for b in fg}
    fg = {b: mixc(keep[b], fg[b], w) for b in fg}
    return arm_ik(rig, qc, hips, sc, s, tgt, qhb, on, fg, elbow_side(P[:, ua], P[:, fo], P[:, ha], d, pole, 0.8 * w), (on > 0).astype(float))[0]


def contest_arms(rig, qc, hips, sc, r, ball, shooter):
    """arms of one reaction. ball (n, 3), shooter root (n, 2)"""
    n = len(qc)
    f0 = r['f0']
    P = fk(rig, qc, hips, sc)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    lf = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1)
    zz = np.array([0, 0, 1.0])
    b0 = ball[f0] - hips[f0]
    lead = 1 if (b0 @ lf[f0]) > 0 else -1                              # the hand on the side of the ball goes up
    away = np.concatenate([shooter - hips[:, :2], np.zeros((n, 1))], 1)
    palm = unit(0.8 * unit(away) + 0.2 * fw)
    if r['kind'] == 'active':
        w = bump(n, f0 - 14, f0 + 26, 22, 30) * 0.9
        s, o = ('L', 'R') if lead > 0 else ('R', 'L')
        sg = lead
        qc = reach(rig, qc, hips, sc, s, 0.80 * zz + 0.42 * fw + 0.30 * sg * lf, 0.86, palm, w)
        return reach(rig, qc, hips, sc, o, -0.30 * zz + 0.80 * fw - 0.36 * sg * lf, 0.76, unit(palm + 0.5 * zz), 0.7 * w, curl=0.2, elbow=(0.35, 0.95, 0.15))      # open beside him, elbow bent: no wing
    if r['kind'] == 'jump':
        w = bump(n, f0 - 5, f0 + LA - 2, 17, 24)
    else:
        w = bump(n, f0 - 8, f0 + 20, 22, 30)
    for s, sg in (('L', 1), ('R', -1)):
        P = fk(rig, qc, hips, sc)
        if r['both']:
            way = 1.0 * zz + 0.13 * fw + 0.10 * sg * lf
            qc = reach(rig, qc, hips, sc, s, np.broadcast_to(way, (n, 3)), 0.985, palm, w, via=UP_SIDE)
        elif sg == lead:
            d = unit((ball[f0] + 0.10 * zz) - P[:, IX[f'upperarm.{s}']])
            way = 0.80 * zz + 0.36 * d + 0.06 * fw                    # up first, then towards the ball: no swipe at the shooter
            qc = reach(rig, qc, hips, sc, s, way, 0.985, palm, w, via=UP_SIDE)
        else:                                  # the other arm stays beside the own body, away from the shooter: balance, no foul
            way = -0.72 * zz + 0.10 * fw + 0.55 * sg * lf
            qc = reach(rig, qc, hips, sc, s, way, 0.80, 0.4 * fw - 0.7 * sg * lf - 0.3 * zz, 0.9 * w, fingers=-0.55 * zz + 0.55 * fw + 0.35 * sg * lf)
    return qc


# ------------------------------------------------------------------------------------------------ the handler

def dribble_stance(rig, qc, hips, sc, w, ballz, hip=0.815, lean=np.radians(25)):
    """a probing handler: hips low (share of standing), chest forward over them, a small bob in the rhythm of the ball. Before the foot lock"""
    H = rig.head[IX['hips']][2] * sc
    z = hips[:, 2]
    slow = gauss(z[:, None], 12)[:, 0]
    bob = gauss((0.017 * sc * np.clip((ballz - 0.55) / 0.35, -1, 1))[:, None], 3)[:, 0]
    drop = np.maximum(0, z - (hip * H + 0.4 * (z - slow) + bob)) * w
    P = fk(rig, qc, hips, sc)
    y = yaw_of(qc[:, 0])
    fw = np.stack([np.cos(y), np.sin(y)], -1)
    up = P[:, IX['neck']] - P[:, 0]
    now = np.arctan2((up[:, :2] * fw).sum(-1), up[:, 2])
    add = gauss(np.clip(lean - now, 0, np.radians(17))[:, None], 6)[:, 0] * w
    qc, hips = athletic(rig, qc, hips, 1.0, drop, add)
    hips[:, :2] -= fw * (0.045 * sc * w)[:, None]             # the hips go back, the weight stays over the feet
    return qc, hips


def guard_arm(rig, qc, hips, sc, w):
    """free arm of the handler between the ball and his defender: elbow bent, forearm in front of the ribs. w (n, 2) weight per side"""
    n = len(qc)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    lf = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1)
    zz = np.array([0, 0, 1.0])
    for k, (s, sg) in enumerate((('L', 1), ('R', -1))):
        if w[:, k].max() > 0.01:
            qc = reach(rig, qc, hips, sc, s, 0.80 * fw - 0.62 * zz + 0.30 * sg * lf, 0.70, 0.75 * fw - 0.55 * zz, w[:, k], curl=0.25, fingers=0.62 * fw - 0.42 * sg * lf + 0.28 * zz)
    return qc


def in_front(qc, d, lim):
    """horizontal direction d (n, 3) turned into the arc of +-lim radians in front of the chest: an arm does not reach through the own body"""
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    a = cy + np.clip(wrap(np.arctan2(d[:, 1], d[:, 0]) - cy), -lim, lim)
    return np.stack([np.cos(a), np.sin(a), np.zeros(len(a))], -1)


def ready_hands(rig, qc, hips, sc, f0, src, end=-14):
    """the receiver shows his hands before the pass leaves: both palms to the passer (src, n x 3), chest high, elbows bent. Until `end` frames after the catch"""
    n = len(qc)
    w = bump(n, f0 - 38, f0 + end, 14, 8)
    zz = np.array([0, 0, 1.0])
    P = fk(rig, qc, hips, sc)
    d = in_front(qc, gauss(unit((src - P[:, IX['chest']]) * [1, 1, 0]), 5), np.radians(55))
    lf = np.stack([-d[:, 1], d[:, 0], np.zeros(n)], -1)
    for s, sg in (('L', 1), ('R', -1)):
        qc = reach(rig, qc, hips, sc, s, 0.86 * d - 0.24 * zz + 0.02 * sg * lf, 0.66, d + 0.2 * zz, 0.9 * w, curl=0.18, fingers=0.75 * zz + 0.35 * d + 0.25 * sg * lf)
    return qc


def lob_flight(f1, n, land=None, T=26):
    """(take-off, landing) of the jump to a lob that is caught in frame f1"""
    land = min(f1 + T // 2, land or n)
    return land - T, land


def tall(qc, hips, con, sc, f1, land=None, T=26):
    """a lob is caught in the air: he pushes off, flies T frames as a body in free fall does and comes down on the next foot in frame `land` (default:
    top at the catch); 9 frames of push before it, the knee takes the landing. The legs hurry so that this foot is there. Before the foot lock"""
    n = len(hips)
    f = np.arange(n)
    qc, hips, con = qc.copy(), hips.copy(), con.copy()
    to, land = lob_flight(f1, n, land, T)
    t, D = (f - to) / FPS, T / FPS
    V = 0.5 * G * D                                                                       # take-off speed; the pelvis has gained some height before
    up = 0.35 * V * 9 / FPS
    z = np.where((f >= to) & (f <= land), up + V * t - 0.5 * G * t * t, 0.0)
    dip = max(0.0, 0.5 * V * 9 / FPS - up)                                                 # so much lower before it that one even push gives this speed
    z = np.where((f < to) & (f >= to - 9), hermite(-dip, 0, up, V, 9 / FPS, t + 9 / FPS), z)
    z = np.where(f < to - 9, -dip * smooth01((f - to + 21) / 12), z)
    z = np.where((f > land) & (f <= land + 12), hermite(up, -V, 0, 0, 12 / FPS, t - D), z)
    if 8 < to and land < n:                                                               # in the air the captured body does not lift the pelvis on its own
        fly = (f >= to) & (f <= land)
        hips[fly, 2] = np.interp(f[fly], (to, land), (min(hips[to, 2], hips[to - 8:to, 2].mean()), hips[land, 2]))
    hips[:, 2] += gauss(z[:, None], 1.0)[:, 0]
    late = {i: next((g for g in range(land, min(n, land + 15)) if con[g, i].any()), None) for i in (0, 1)}
    con[max(0, to):land] = False
    late = {i: g for i, g in late.items() if g is not None}
    if late and min(late.values()) > land:
        i = min(late, key=late.get)
        d = late[i] - land
        x = np.clip(f + d * smooth01((f - to) / (T - 3)) * smooth01((land + 2 * d + 10 - f) / (2 * d + 6)), 0, n - 1)
        lo = np.minimum(x.astype(int), n - 2)
        for b in ('thigh', 'shin', 'foot', 'toe'):
            for s in 'LR':
                k = IX[f'{b}.{s}']
                qc[:, k] = mixc(qc[lo, k], qc[lo + 1, k], x - lo)
        con[land:late[i], i] = con[late[i], i]
    return qc, hips, con


def lob_catch(rig, qc, hips, sc, ball, f1):
    """both hands go up early, meet the ball above the head with long arms and bring it down to the chin; then the arms of the finish take over.
    Returns (qc, ball, weight per frame)"""
    n = len(qc)
    f = np.arange(n)
    P = fk(rig, qc, hips, sc)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 5)[:, 0]
    fw, lf = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1), np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1)
    zz = np.array([0, 0, 1.0])
    sh = gauss(0.5 * (P[:, IX['upperarm.L']] + P[:, IX['upperarm.R']]), 1.5)
    fr = rig.fingers['L']
    arm = (np.linalg.norm(rig.head[IX['forearm.L']] - rig.head[IX['upperarm.L']]) + np.linalg.norm(rig.head[IX['hand.L']] - rig.head[IX['forearm.L']]) + 0.8 * np.linalg.norm(np.array(fr['palm']) - np.array(fr['W']))) * sc
    ahead = 0.20 * sc
    high = sh + ahead * fw + (np.sqrt((0.985 * arm) ** 2 - ahead ** 2) + 0.03) * zz
    chin = sh + 0.31 * sc * fw - 0.02 * sc * zz
    u, v = smooth01((f - f1) / 15)[:, None], smooth01((f - f1 - 12) / 16)[:, None]
    own = high * (1 - u) + chin * u
    new = np.where((f >= f1)[:, None], own * (1 - v) + ball * v, own)
    w = smooth01((f - f1 + 32) / 22) * (1 - v[:, 0])
    ball = np.where((f >= f1 - 1)[:, None], new, ball)
    for s, sg in (('L', 1), ('R', -1)):
        to = unit(-0.45 * fw + 0.82 * sg * lf - 0.30 * zz)                       # hands behind and beside the ball
        pn = -to
        fing = unit(0.95 * zz + 0.25 * fw - 0.10 * sg * lf)
        fing = unit(fing - (fing * pn).sum(-1, keepdims=True) * pn)
        r0 = REST[f'hand.{s}']
        qh = align(np.broadcast_to(r0[0], (n, 3)), np.broadcast_to(r0[1], (n, 3)), fing, pn)
        gap = 0.133 + 0.05 * smooth01((f1 - f) / 8)                              # a little open until the ball is there
        qc = arm_ik(rig, qc, hips, sc, s, new + to * gap[:, None], qh, w, open_hand(rig, s, qh, 0.14), 0.55 * sg * lf + 0.35 * fw - 0.5 * zz, 0.7 * w)[0]
    return qc, ball, w


def lob_release(rig, qc, hips, sc, ball, f0, up=0.22, back=0.07):
    """a lob leaves the hands above the head: arms and ball go up during the last quarter of a second before the release. Returns (qc, ball)"""
    n = len(qc)
    f = np.arange(n)
    w = smooth01((f - f0 + 17) / 15) * smooth01((f0 + 16 - f) / 14)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    off = sc * w[:, None] * (np.array([0, 0, up]) - back * fw)
    P = fk(rig, qc, hips, sc)
    old = {s: palm_of(rig, qc, P, sc, s) for s in 'LR'}
    for s in 'LR':
        qc = arm_ik(rig, qc, hips, sc, s, old[s] + off, qc[:, IX[f'hand.{s}']], smooth01(w * 6), None, None, None)[0]
    P = fk(rig, qc, hips, sc)
    got = np.mean([palm_of(rig, qc, P, sc, s) - old[s] for s in 'LR'], 0)                       # as far as the arms can: the ball stays in the hands
    return qc, np.where((f <= f0)[:, None], ball + got, ball)


def wave(rig, qc, hips, sc, ball, a, b):
    """a defender under a lob: one hand goes up at the ball while it passes him (frames a to b), too late or too short"""
    n = len(qc)
    P = fk(rig, qc, hips, sc)
    m = (a + b) // 2
    cy = yaw_of(qc[m:m + 1, IX['chest']])[0]
    side = np.array([-np.sin(cy), np.cos(cy), 0])
    s = 'L' if (ball[m] - P[m, IX['chest']]) @ side > 0 else 'R'
    d = unit(ball - P[:, IX[f'upperarm.{s}']])
    zz = np.array([0, 0, 1.0])
    return reach(rig, qc, hips, sc, s, 0.85 * zz + 0.45 * d, 0.97, unit(d * [1, 1, 0.2]), bump(n, a, b, 14, 18), via=UP_SIDE)


def clear_legs(rig, qc, hips, sc, feet, gap=0.115):
    """a swinging leg passes beside the standing leg, not through it: the foot in the air makes a small arc to its own side. After the foot lock"""
    qc = qc.copy()
    n = len(qc)
    y = yaw_of(qc[:, 0])
    left = np.stack([-np.sin(y), np.cos(y), np.zeros(n)], -1)
    down = feet[:, :, 3] >= 0.5
    f = np.arange(n)
    for _ in range(3):
        P = fk(rig, qc, hips, sc)
        d = segdist(P[:, IX['shin.L']], P[:, IX['foot.L']], P[:, IX['shin.R']], P[:, IX['foot.R']])
        need = np.clip(gap * sc - d, 0, None)
        if need.max() < 0.02:
            break
        for i, (s, sg) in enumerate((('L', 1), ('R', -1))):
            c = np.where(down[:, i])[0]
            far = np.min(np.abs(f[:, None] - c[None]), 1) if len(c) else np.full(n, 99)             # frames to the nearest contact of this foot
            w = gauss(dilate(need * ~down[:, i] * np.where(down[:, 1 - i], 1.0, 0.5), 5)[:, None], 3)[:, 0] * smooth01(far / 4)
            if w.max() < 0.005:
                continue
            T, S, F = IX[f'thigh.{s}'], IX[f'shin.{s}'], IX[f'foot.{s}']
            l1, l2 = [float(np.linalg.norm(rig.head[a] - rig.head[b])) * sc for a, b in ((T, S), (S, F))]
            (qt, qs), _, _ = leg_ik(qc[:, T], qc[:, S], P[:, T], P[:, S], P[:, F], P[:, F] + left * (1.6 * sg * w)[:, None], l1, l2)
            on = w > 1e-4
            qc[on, T], qc[on, S] = qt[on], qs[on]
    return qc


def drive_knee(rig, qc, hips, con, sc, side, f0):
    """layup: the knee on the side of the ball goes up with it (thigh near the horizontal at the release), the shin hangs. Only while that foot is in the air"""
    n = len(qc)
    qc = qc.copy()
    T, S, F, B = (IX[f'{b}.{side}'] for b in ('thigh', 'shin', 'foot', 'toe'))
    air = ~con[:, 'LR'.index(side)].any(1)
    a = b = min(f0 - 2, n - 1)
    while a > 0 and air[a - 1]:
        a -= 1
    while b < n - 1 and air[b + 1]:
        b += 1
    if not air[min(f0 - 2, n - 1)] or b - a < 12:
        return qc
    up = min(16, max(4, f0 - 4 - a))
    w = bump(n, f0 - 4, min(f0 + 3, b - 8), up, max(6, min(14, b - f0 - 3)))
    P = fk(rig, qc, hips, sc)
    d = unit(P[:, S] - P[:, T])
    zz = np.array([0, 0, 1.0])
    ax = unit(gauss(np.cross(d, zz), 3))
    turn = gauss(np.clip(np.radians(-10) - np.arcsin(np.clip(d[:, 2], -1, 1)), 0, np.radians(42))[:, None], 3)[:, 0] * w
    qc[:, T] = qmul(axang(ax, turn), qc[:, T])
    for i in (S, F, B):
        qc[:, i] = qmul(axang(ax, 0.30 * turn), qc[:, i])
    return qc


def takeoff_foot(rig, qc, hips, con, sc, side, f0):
    """layup and jump shot: the feet push off FROM the floor. V3.3 labels only the first frames of that stance as a contact; a foot without contact is kept 8 cm above the
    floor by the foot lock, so the jump started from the air. The whole stance (same place, last one before the release) becomes a contact"""
    n = len(qc)
    i, f = 'LR'.index(side), IX[f'foot.{side}']
    P = fk(rig, qc, hips, sc)
    H, B = (P[:, f] + qrot(qc[:, f], np.broadcast_to((rig.restJoints[f'{k}{side}'] - rig.head[f]) * sc, (n, 3))) for k in ('heel', 'ball'))
    z = np.minimum(H[:, 2], B[:, 2])
    v = np.linalg.norm(np.gradient(gauss(B[:, :2], 1), axis=0), axis=1) * FPS
    ok = (v < 1.0) & (z < 0.10)
    ok[:max(0, f0 - 40)] = ok[max(0, f0 - 4):] = False
    k = np.where(ok)[0]
    if not len(k):
        return con
    e = s0 = int(k[-1])
    while ok[s0 - 1]:
        s0 -= 1
    if e - s0 < 5:
        return con
    con, h = con.copy(), float(np.percentile(z[s0:e + 1], 20))
    for g in range(s0, e + 1):
        con[g, i] = con[g, i] | (H[g, 2] < h + 0.025, B[g, 2] < h + 0.03)
    return con


def shot_base(rig, qc, hips, con, sc, f0):
    """jump shot: weight (n,) for the `widen` of the foot lock, so that the feet of the shooter stand 0.30 m apart (times his size) and not on each other"""
    n = len(qc)
    P = fk(rig, qc, hips, sc)
    B = [(P[:, IX[f'foot.{s}']] + qrot(qc[:, IX[f'foot.{s}']], np.broadcast_to((rig.restJoints[f'ball{s}'] - rig.head[IX[f'foot.{s}']]) * sc, (n, 3))))[:, :2] for s in 'LR']
    k = np.arange(max(0, f0 - 40), max(1, f0 - 4))
    k = k[con[k].any(2).all(1)]
    w = np.zeros(n)
    if len(k) > 3:
        w[max(0, f0 - 44):f0 - 4] = np.clip(1 - np.linalg.norm(B[0][k] - B[1][k], axis=1).mean() / (0.30 * sc), 0, 1)
    return w


def pass_body(rig, qc, hips, con, sc, f0, dst):
    """a standing passer steps into his pass: weight back, the front foot lands towards the receiver (dst, xy) as the ball leaves, the trunk turns to him.
    The pelvis is where it was at the release itself, so ball and event keep their place. Before the foot lock"""
    n = len(qc)
    f = np.arange(n)
    if f0 < 40 or f0 > n - 30:
        return qc, hips, con
    qc, hips, con = qc.copy(), hips.copy(), con.copy()
    d = unit(np.asarray(dst, float)[:2] - hips[f0, :2])
    v = np.linalg.norm(np.gradient(gauss(hips[:, :2], 4), axis=0), axis=1)[f0 - 16:f0 + 12].mean() * FPS
    still = float(1 - smooth01((v - 0.35) / 0.7))
    # chest to the receiver, up to 42 degrees against the pelvis
    cy = np.unwrap(yaw_of(qc[:, IX['chest']]))
    now = wrap(cy - yaw_of(qc[:, 0]))
    turn = wrap(np.arctan2(d[1], d[0]) - cy)
    turn = np.sign(turn) * np.clip(np.abs(turn) - np.radians(10), 0, np.radians(38)) * (0.3 + 0.7 * still)
    turn = np.clip(turn, np.minimum(0, np.radians(-42) - now), np.maximum(0, np.radians(42) - now))
    turn = gauss(turn[:, None], 6)[:, 0] * bump(n, f0 - 7, f0 + 10, 20, 26)
    for i, b in enumerate(BONES):
        r = b.split('.')[0]
        k = {'spine': 0.45, 'chest': 1.0, 'neck': 0.8, 'head': 0.6}.get(r, 1.0 if r in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb') else 0)
        if k:
            qc[:, i] = qmul(qz(turn * k), qc[:, i])
    if still < 0.1:
        return qc, hips, con
    P = fk(rig, qc, hips, sc)
    toe = [P[f0 - 16, IX[f'foot.{s}'], :2] @ d for s in 'LR']
    i = int(np.argmax(toe))
    s = 'LR'[i]
    if con[f0 - 18:f0 + 14].any(2).all() and toe[i] - toe[1 - i] < 0.42 * sc:                    # both feet down: the front one steps
        nxt = np.where(~con[f0 + 14:, i].any(1))[0]                                                  # it comes back with its own next step, or after half a second
        g = f0 + 14 + int(nxt[0]) if len(nxt) else n
        g = min(g, f0 + 34)
        up, back = np.clip((f - (f0 - 10)) / 13, 0, 1), np.clip((f - g) / 12, 0, 1)       # lands after the release: legal for the pivot foot too
        x = 0.20 * sc * still * smooth01(up) * (1 - smooth01(back))
        z = 0.055 * sc * (np.sin(np.pi * up) + (np.sin(np.pi * back) if g < f0 + 34 or len(nxt) == 0 or nxt[0] > 20 else 0))
        dv = np.concatenate([d[None] * x[:, None], z[:, None]], 1)
        T, S, F = IX[f'thigh.{s}'], IX[f'shin.{s}'], IX[f'foot.{s}']
        l1, l2 = [float(np.linalg.norm(rig.head[a] - rig.head[b])) * sc for a, b in ((T, S), (S, F))]
        (qc[:, T], qc[:, S]), _, _ = leg_ik(qc[:, T], qc[:, S], P[:, T], P[:, S], P[:, F], P[:, F] + dv, l1, l2)
        con[f0 - 10:f0 + 3, i] = False
        con[g:g + 12, i] = False
    hips[:, :2] += d * (still * sc * (0.12 * bump(n, f0 + 12, f0 + 15, 12, 26) - 0.05 * bump(n, f0 - 13, f0 - 13, 14, 13)))[:, None]
    return qc, hips, con


def pass_follow(rig, qc, hips, sc, f0, dst, high):
    """the passer's arms stay on the line of the pass for a third of a second, thumbs down, palms out"""
    n = len(qc)
    w = bump(n, f0 + 5, f0 + 18, 4, 18) * (np.arange(n) >= f0 + 1)
    zz = np.array([0, 0, 1.0])
    P = fk(rig, qc, hips, sc)
    d = in_front(qc, gauss(unit((dst - P[:, IX['chest']]) * [1, 1, 0]), 5), np.radians(65))
    lf = np.stack([-d[:, 1], d[:, 0], np.zeros(n)], -1)
    for s, sg in (('L', 1), ('R', -1)):
        qc = reach(rig, qc, hips, sc, s, d + (0.62 if high else 0.02) * zz + 0.05 * sg * lf, 0.96, 0.75 * sg * lf - 0.5 * zz + 0.2 * d, 0.92 * w, fingers=d + (0.25 if high else -0.1) * zz + 0.08 * sg * lf)
    return qc


def lay_hand(rig, qc, hips, sc, ball, side, f0, rim):
    """layup: over the last 0.3 s the finishing hand goes under the ball (palm up and a little forward, wrist bent back, fingers behind the ball), so
    that the ball leaves from above the hand; the ball is carried a little higher until the arm is long. Fingers towards the ring under the ball
    would need a forearm turned by 175 degrees with this elbow (measured), so the hand is the one of an overhand layup. Returns (qc, ball)"""
    n = len(qc)
    f = np.arange(n)
    w = smooth01((f - (f0 - 22)) / 16) * smooth01((f0 + 6 - f) / 4)
    fr = rig.fingers[side]
    d = np.concatenate([rim[:2] - ball[:, :2], np.zeros((n, 1))], 1)
    d = unit(gauss(unit(d), 4))
    d[f0:] = d[f0]
    zz = np.array([0, 0, 1.0])
    out = np.cross(d, zz) * (-1 if side == 'L' else 1)                 # to his right for the right hand
    P = fk(rig, qc, hips, sc)
    pa = palm_of(rig, qc, P, sc, side)
    c0 = unit(pa - ball)
    c1 = unit(-0.87 * zz - 0.48 * d + 0.10 * out)
    c = unit(c0 * (1 - w[:, None]) + c1 * w[:, None])
    fing = unit(-0.74 * d + 0.60 * zz + 0.28 * out)
    r0 = REST[f'hand.{side}']
    nn = -c1
    qh = align(np.broadcast_to(r0[1], (n, 3)), np.broadcast_to(r0[0], (n, 3)), nn, unit(fing - (fing * nn).sum(-1, keepdims=True) * nn))
    qh = mixc(qc[:, IX[f'hand.{side}']], qh, w)
    dist = np.linalg.norm(pa - ball, axis=1, keepdims=True)
    tgt = ball + c * dist
    # room left in the arm at the release -> the ball goes up with it
    wrist = tgt - qrot(qh, np.broadcast_to((np.array(fr['palm']) - np.array(fr['W'])) * sc, (n, 3)))
    ua, fo, ha = (IX[f'{b}.{side}'] for b in ('upperarm', 'forearm', 'hand'))
    L = (np.linalg.norm(rig.head[fo] - rig.head[ua]) + np.linalg.norm(rig.head[ha] - rig.head[fo])) * sc
    v = wrist[f0] - P[f0, ua]
    up = float(np.clip(np.sqrt(max(1e-6, (0.965 * L) ** 2 - v[0] ** 2 - v[1] ** 2)) - v[2], 0, 0.16))
    lift = up * smooth01((f - (f0 - 24)) / 24) * smooth01((f0 + 14 - f) / 14)
    lift = lift[:, None] * zz
    cy = yaw_of(qc[:, IX['chest']])
    fwd = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    on = smooth01(w / 0.15)
    qc = arm_ik(rig, qc, hips, sc, side, tgt + lift, qh, on, None, 0.7 * out - 0.6 * zz + 0.2 * fwd, 0.5 * w)[0]
    return qc, ball + lift


def layup_settle(rig, qc, hips, sc, f0, d, turn, side, land=21):
    """after a layup, V3 (V2.1 kept the arm up for 0.55 s, through the landing, and dropped it by 80 cm in 0.2 s): the fingers follow the ball for a tenth of a second, then the arm comes down
    in front of him while he falls, is at chest height when he lands (`land` frames after the release) and goes over into the captured motion during the next half second. The other arm
    opens for balance and comes down with him"""
    n = len(qc)
    f = np.arange(n)
    zz = np.array([0, 0, 1.0])
    out = np.cross(d, zz) * (-1 if side == 'L' else 1)   # to his right for the right hand
    fall = smooth01((f - f0 - 5) / (land + 7))
    el, az = np.radians(72 - 76 * fall)[:, None], np.radians(24 * fall)[:, None]
    way = np.cos(el) * (np.cos(az) * d + np.sin(az) * out) + np.sin(el) * zz
    flex = -68 + 78 * smooth01((f - f0) / 9) + 16 * smooth01((f - f0 - 10) / 16)      # wrist against the arm: bent back under the ball, straight behind it, then loose
    w = smooth01((f - f0) / 5) * smooth01((f0 + land + 34 - f) / 32)
    qc = reach(rig, qc, hips, sc, side, way, 0.975 - 0.30 * fall, qrot(axang(turn, np.radians(90 + flex)), way), np.where(f >= f0, w, 0), curl=0.22, fingers=qrot(axang(turn, np.radians(flex)), way))
    off = 'L' if side == 'R' else 'R'
    b = smooth01((f - f0 + 2) / 18) * smooth01((f0 + land + 30 - f) / 28)
    dip = smooth01((f - f0 - 4) / (land + 6))[:, None]
    way = unit((0.62 * d - 0.62 * out + 0.10 * zz) * (1 - dip) + (0.50 * d - 0.62 * out - 0.62 * zz) * dip)
    return reach(rig, qc, hips, sc, off, way, 0.80, unit(-zz - 0.35 * out), 0.75 * b, curl=0.25)


def follow_through(rig, qc, hips, sc, kind, f0, target, side='R', hold=33):
    """after the release: arm up towards the rim. Jump shot: the wrist breaks down. Layup: the ball has rolled off the fingers, they follow it up.
    The guide hand stays beside the head and comes down first"""
    n = len(qc)
    f = np.arange(n)
    P = fk(rig, qc, hips, sc)
    sh = P[:, IX[f'upperarm.{side}']]
    d = np.concatenate([target[:2] - sh[:, :2], np.zeros((n, 1))], 1)
    d = unit(gauss(unit(d), 4))
    zz = np.array([0, 0, 1.0])
    w = smooth01((f - f0) / 5) * smooth01((f0 + hold + 16 - f) / 16)
    turn = np.cross(zz, d)                               # about this axis an arm goes from straight up towards the rim
    if kind == 'layup' and SETTLE:
        return layup_settle(rig, qc, hips, sc, f0, d, turn, side)
    way = np.broadcast_to(unit(0.93 * zz + 0.30 * d if kind == 'layup' else 0.86 * zz + 0.50 * d), (n, 3))
    if kind == 'layup':                                  # wrist bent back under the ball, then the fingers come up behind it (0.15 s) and the hand hangs loose
        roll = axang(turn, np.radians(-50 + 76 * smooth01((f - f0) / 9) + 34 * smooth01((f - f0 - 16) / 20)))
        fing, face = qrot(roll, np.broadcast_to(zz, (n, 3))), qrot(roll, d)
    else:                                                # the wrist breaks within 0.12 s of the release
        snap = axang(turn, np.radians(75) * smooth01((f - f0) / 7))
        fing, face = qrot(snap, way), qrot(snap, d)
    return reach(rig, qc, hips, sc, side, way, 0.975, face, np.where(f >= f0, w, 0), curl=0.22, fingers=fing)


# ------------------------------------------------------------------------------------------------ screens

def hold_screen(rig, sc, q, h, con, root, a, b, touched=(), width=0.56, aim=None, base=None):
    """the screener from frame a (his track stands) to b: one captured moment with both feet down is held, so nobody steps while the screen is set.
    He turns into it during his last steps and leaves it when the captured man turns away (never before the contact), so the pelvis does not snap.
    The last step lands within 0.15 s; breathing and weight shift come from alive(). aim = yaw of his chest (the way the screened man comes from),
    base = function that puts the held moment on a wide, level base (screening.wide_base)"""
    n = len(q)
    P = fk(rig, q, h, sc)
    lo, hi = min(a + 6, n - 1), max(a + 7, min(b - 4, n - 1))
    both = con[lo:hi].any(2).all(1)
    foot = [P[:, IX[f'foot.{s}'], :2] for s in 'LR']
    wide = np.linalg.norm(foot[0] - foot[1], axis=1)[lo:hi]
    score = np.abs(wide - width * sc) + 0.5 * ~both + 0.3 * np.linalg.norm(h[lo:hi, :2] - root[lo:hi], axis=1) + 0.002 * np.arange(hi - lo)
    r = lo + int(np.argmin(score))
    dev = np.unwrap(yaw_of(q[:, 0]))
    dev = dev - dev[r]                                # how far the captured man has turned against the held moment
    turn = 0.0 if aim is None else float(np.clip(wrap(aim - yaw_of(q[r:r + 1, 0])[0]), -np.radians(60), np.radians(60)))
    f = np.arange(n)
    if b <= n - 25:
        c = max([r + 6] + [t + 10 for t in touched if a <= t <= b])
        off = np.where(np.abs(dev[c:b]) > np.radians(20))[0]
        if len(off) and c + off[0] - a > 24:
            b = c + int(off[0])
        N = max(14, int(abs(wrap(dev[min(b, n - 1)] - turn)) / np.radians(200 if aim is None else 135) * FPS))
        w = np.where(f >= b, 1 - smooth01((f - b) / N), 0.0)
    else:
        w = np.zeros(n)
    N = int(np.clip(abs(wrap(dev[a] - turn)) / np.radians(200) * FPS, 14, 34))
    w = np.where(f < a, smooth01((f - a + N) / N), w)
    w = np.where((f >= a) & (f < b), 1.0, w) if aim is not None else w
    q = qmul(qz((turn - dev) * w)[:, None], q)
    P = fk(rig, q, h, sc)
    qr, hr = (q[r], h[r]) if base is None else base(q[r], h[r])
    Pr = fk(rig, qr[None], hr[None], sc)[0]
    foot = [P[:, IX[f'foot.{s}'], :2] for s in 'LR']
    qb, hb, cb = q.copy(), h.copy(), con.copy()
    m = np.arange(a, b)
    low = [i for i, x in enumerate(BONES) if x.split('.')[0] in ('hips', 'thigh', 'shin', 'foot', 'toe')]
    up = [i for i in range(len(BONES)) if i not in low]
    qb[a:b][:, low] = qr[low]
    d = qmul(qr[0], _inv(q[m, 0]))
    qb[np.ix_(m, up)] = qmul(d[:, None], q[np.ix_(m, up)])
    hb[a:b] = hr + np.concatenate([root[m] - root[r], np.zeros((b - a, 1))], 1)
    cb[a:b] = True
    if b > n - 25:
        b = n                                     # he still stands when the clip ends
        k = np.arange(a, b)
        qb[k], cb[k] = np.concatenate([qb[m], np.repeat(qb[m[-1]:m[-1] + 1], b - a - len(m), 0)]), True
        hb[k] = np.concatenate([hb[m], np.repeat(hb[m[-1]:m[-1] + 1], b - a - len(m), 0)])
    far = [float(np.linalg.norm(foot[i][max(0, a - 1)] - (Pr[IX[f'foot.{"LR"[i]}'], :2] + root[a] - root[r]))) for i in range(2)]
    down = con[max(0, a - 1)].any(1)
    last = int(np.argmax([far[i] + (0 if down[i] else 1) for i in range(2)]))
    if far[last] > 0.06 or not down[last]:
        cb[a:a + 9, last] = False
        if far[1 - last] > 0.10:                      # the other foot comes first
            cb[max(0, a - 10):a, 1 - last] = False
    qo, ho, co = splice(q, h, con, qb, hb, cb, a, b, half=0.07)
    co[max(0, a - 10):a] = cb[max(0, a - 10):a]
    return qo, ho, co


def soft_stop(hips, lim=40.0):
    """a screener who arrives or leaves at speed: his pelvis takes a few frames to stop (horizontal acceleration below lim, m/s2). Before the foot lock"""
    hips = hips.copy()
    for _ in range(6):
        x = hips[:, :2]
        acc = np.zeros(len(x))
        acc[1:-1] = np.linalg.norm(x[2:] - 2 * x[1:-1] + x[:-2], axis=1) * FPS ** 2
        if acc.max() < lim:
            break
        w = np.clip(gauss(dilate((acc > lim).astype(float), 12)[:, None], 4), 0, 1)
        hips[:, :2] = x + (gauss(x, 4) - x) * w
    return hips


SIDE_ON = (0.0, 0.5)          # cosine of the angle between his chest and the screener: below the first one he does not turn, above the second one fully


def screen_trunk(qc, hips, sc, root, scr, c):
    """the screened defender at the contact (frame c): the hit stops his chest, he stays low, turns side-on and goes over the screen with the near shoulder first.
    Before the foot lock"""
    n = len(qc)
    w = bump(n, c + 1, c + 20, 14, 22)
    away = unit(gauss(root - scr, 4))
    cy = np.unwrap(yaw_of(qc[:, IX['chest']]))
    now = wrap(cy - yaw_of(qc[:, 0]))                       # chest against pelvis: never past 46 degrees
    turn = np.clip(wrap(np.arctan2(away[:, 1], away[:, 0]) - cy), np.minimum(0, np.radians(-46) - now), np.maximum(0, np.radians(46) - now))
    front = float((-away[c:c + HOLD] * np.stack([np.cos(cy[c:c + HOLD]), np.sin(cy[c:c + HOLD])], -1)).sum(-1).mean())
    turn = gauss(np.clip(turn, -np.radians(30), np.radians(30))[:, None], 6)[:, 0] * w * float(smooth01((front - SIDE_ON[0]) / (SIDE_ON[1] - SIDE_ON[0])))      # who has him beside or behind him is side-on already: no back to the screener
    f = np.arange(n)
    jolt = np.where(f >= c, (f - c) / 4.0 * np.exp(1 - np.maximum(f - c, 0) / 4.0), 0)               # hit within 0.07 s, gone after 0.4 s
    jolt = gauss(jolt[:, None], 1.5)[:, 0]
    qc = impact.turn_trunk(qc, qmul(axang(np.stack([-away[:, 1], away[:, 0], np.zeros(n)], -1), np.radians(10) * jolt), qz(turn)))
    hips = hips.copy()
    hips[:, :2] += away * (0.035 * sc * jolt)[:, None]
    rig = Rig.get('e2a-def-v32')
    cy0 = cy[c:c + HOLD]
    behind = float((-away[c:c + HOLD] * np.stack([np.cos(cy0), np.sin(cy0)], -1)).sum(-1).mean()) < -0.55
    how = impact.BEHIND if behind else impact.FRONT
    qc, hips = impact.stay_low(rig, qc, hips, sc, c, HOLD, **how)
    return impact.fight(qc, sc, root, scr, c, HOLD, **how), hips


def screen_arms(rig, qc, hips, sc, root, c):
    """arms of the screened defender: the one in front reaches round the screener along his way, the other one is tucked in"""
    n = len(qc)
    w = bump(n, c - 1, c + 22, 14, 20)
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    lf = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1)
    v = root[min(n - 1, c + 30)] - root[c]
    v = np.append(unit(v), 0.0) if np.linalg.norm(v) > 0.15 else fw[c]
    front = 'L' if v @ lf[c] > 0 else 'R'
    zz = np.array([0, 0, 1.0])
    for s, sg in (('L', 1), ('R', -1)):
        if s == front:
            qc = reach(rig, qc, hips, sc, s, np.broadcast_to(0.80 * v - 0.50 * zz, (n, 3)) + 0.30 * fw, 0.82, 0.6 * fw - 0.6 * sg * lf, 0.9 * w, elbow=(0.35, 0.9, 0.2))
        else:                                          # tucked in front of the ribs: he makes himself thin
            qc = reach(rig, qc, hips, sc, s, 0.62 * fw - 0.62 * zz + 0.22 * sg * lf, 0.66, -0.7 * sg * lf - 0.4 * zz, 0.85 * w, curl=0.3, fingers=0.7 * fw + 0.25 * zz - 0.35 * sg * lf, elbow=(0.3, 0.9, 0.35))
    return qc


# ------------------------------------------------------------------------------------------------ eyes

def eyes(q, Q, ball, n, seed=0):
    """(points to look at (n, 3), weight (n,)). The handler looks at the rim and at his receiver, an attacker at the ball, a defender off the ball goes
    back and forth between ball and man, everybody at a shot"""
    f = np.arange(n)
    tgt = ball.copy()
    man = Q.get(getattr(q, 'guards', None))
    if q.team == 'X' and man is not None:
        m = np.concatenate([man.root, np.full((n, 1), 1.35)], 1)
        s = 0.42 - 0.42 * np.sin(2 * np.pi * f / FPS / 2.7 + 1.9 * seed)              # share of the man, 0 .. 0.84, every defender in his own time
        s = s * (1 - gauss(man.has_ball.astype(float)[:, None], 10)[:, 0])
        g = getattr(q, 'guard', None)
        if g is not None:                                                             # who helps, closes out or defends the ball looks at it
            s = s * (1 - np.clip(np.maximum(np.maximum(1.4 * g.help, g.close), g.on), 0, 1))
        for r in q.react:
            s = s * (1 - bump(n, r['f0'] - 26, r['f0'] + 60, 14, 30))
        s = smooth01((s - 0.40) / 0.22)                                               # he looks at one or at the other, not at the empty floor between them
        # the glance goes past the front of his chest: angles, not the straight line between a ball that is near and a man who is far
        yb, ym = (np.arctan2(*(p[:, :2] - q.root).T[::-1]) for p in (tgt, m))
        rb, rm = (gauss(np.clip(wrap(a - q.yaw), -np.radians(110), np.radians(110))[:, None], 5)[:, 0] for a in (yb, ym))
        a = q.yaw + rb * (1 - s) + rm * s
        d = np.linalg.norm(tgt[:, :2] - q.root, axis=1)
        z = tgt[:, 2] * (1 - s) + m[:, 2] * s
        far = 3.0 * s + np.maximum(d, 0.4) * (1 - s)
        w = smooth01(s / 0.05)[:, None]
        tgt = tgt * (1 - w) + np.concatenate([q.root + np.stack([np.cos(a), np.sin(a)], 1) * far[:, None], z[:, None]], 1) * w
    if q.has_ball.any():
        rim = np.broadcast_to([0, 1.575, 2.5], (n, 3))
        h = gauss(q.has_ball.astype(float)[:, None], 7)
        tgt = tgt * (1 - h) + rim * h
        for kind, t0, _, _ in q.events:
            if kind == 'pass':
                to = Q.get(q.passes.get(round(t0, 3)))
                if to is not None:
                    w = bump(n, t0 * FPS - 20, t0 * FPS + 4, 12, 16)[:, None]
                    tgt = tgt * (1 - w) + np.concatenate([to.root, np.full((n, 1), 1.5)], 1) * w
    return gauss(tgt, 4), np.ones(n)
