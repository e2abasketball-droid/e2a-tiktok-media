"""Layers on top of the mocap body: V3.3 windows (shot, layup), V3.3 arms (catch, pass, screen, contest), hands on the ball (arm IK),
head look-at, corrective morphs and cloth sway."""
import numpy as np

from engine import IX, _mix, decay, fk, leg_ik, rot2
from mx import align, axang, between, expmap, gauss, qconj, qmul, qnorm, qrot, qz, rotvec, smooth01, unit, wrap, yaw_of
from retarget import REST

ARM = ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')


def palm(rig, qc, P, sc, s):
    k = IX[f'hand.{s}']
    fr = rig.fingers[s]
    return P[:, k] + qrot(qc[:, k], np.broadcast_to((np.array(fr['palm']) - np.array(fr['W'])) * sc, (len(qc), 3)))


def splice(qa, ha, ca, qb, hb, cb, a, b, fps=60, half=0.10):
    """body A outside [a, b), body B inside, inertialised at both ends (offset + velocity decay)"""
    n = len(qa)
    q, h, c = qa.copy(), ha.copy(), ca.copy()
    a, b = max(0, a), min(n, b)
    if b - a < 3:
        return q, h, c
    q[a:b], h[a:b], c[a:b] = qb[a:b], hb[a:b], cb[a:b]
    for t in (a, b):
        if t < 2 or t > n - 2:
            continue
        src_q, src_h = (qb, hb) if t == a else (qa, ha)
        q1, q2 = q[t - 1], q[t - 2]
        w_out = rotvec(qmul(q1, qconj(q2)))
        pred = qmul(expmap(w_out), q1)
        w_in = rotvec(qmul(src_q[t + 1], qconj(src_q[t])))
        o0 = rotvec(qmul(pred, qconj(src_q[t])))
        v0 = np.clip((w_out - w_in) * fps, -8, 8)
        m = np.arange(t, n)
        tt = (m - t) / fps
        m, tt = m[tt < 0.8], tt[tt < 0.8]
        q[m] = qmul(expmap(decay(o0, v0, tt, half)), q[m])
        p1, p2 = h[t - 1], h[t - 2]
        ho = p1 + (p1 - p2) - src_h[t]
        hv = np.clip(((p1 - p2) - (src_h[t + 1] - src_h[t])) * fps, -3, 3)
        h[m] = h[m] + decay(ho, hv, tt, half * 1.3)
    return q, h, c


def v33_contacts(rig, qc, hips, sc, feet):
    n = len(qc)
    P = fk(rig, qc, hips, sc)
    out = np.zeros((n, 2, 2), bool)
    for i, s in enumerate('LR'):
        f = IX[f'foot.{s}']
        a0 = rig.head[f]
        for k, r in enumerate((rig.restJoints[f'heel{s}'], rig.restJoints[f'ball{s}'])):
            p = P[:, f] + qrot(qc[:, f], np.broadcast_to((r - a0) * sc, (n, 3)))
            v = np.linalg.norm(np.gradient(p, axis=0), axis=1) * 60
            out[:, i, k] = (p[:, 2] < 0.035) & (v < 0.6) & (feet[:, i, 3] > 0.5)
    return out


def mixc(q0, q1, w):
    """blend of two rotation tracks without flips: the rotation vector between them stays continuous in time even near 180 degrees"""
    r = rotvec(qmul(q1, qconj(q0)))
    on = w > 1e-4
    for a, b in _runs(on):
        k = a + int(np.argmax(w[a:b]))
        for rng, st in ((range(k + 1, b), -1), (range(k - 1, a - 1, -1), 1)):
            for f in rng:
                m = np.linalg.norm(r[f])
                if m > 2.2:
                    alt = r[f] * (1 - 2 * np.pi / m)
                    if np.linalg.norm(alt - r[f + st]) < np.linalg.norm(r[f] - r[f + st]):
                        r[f] = alt
    return qmul(expmap(r * w[:, None]), q0)


def smooth_arms(v33, sigma=1.5):
    """the V3.3 arms have one-frame snaps: light smoothing in the frame of the chest"""
    out = v33.copy()
    c = qconj(v33[:, IX['chest']])
    for s in 'LR':
        for b in ARM:
            k = IX[f'{b}.{s}']
            r = qmul(c, v33[:, k])
            sg = np.cumprod(np.concatenate([[1.0], np.where((r[1:] * r[:-1]).sum(-1) < 0, -1.0, 1.0)]))
            out[:, k] = qmul(v33[:, IX['chest']], qnorm(gauss(r * sg[:, None], sigma)))
    for b in ('neck', 'head'):
        r = qmul(c, v33[:, IX[b]])
        sg = np.cumprod(np.concatenate([[1.0], np.where((r[1:] * r[:-1]).sum(-1) < 0, -1.0, 1.0)]))
        out[:, IX[b]] = qmul(v33[:, IX['chest']], qnorm(gauss(r * sg[:, None], 3.0)))
    return out


def despike(qc, thr=1500.0, fps=60, sigma=3.0):
    """a hand that flips within a few frames (blend between far apart orientations) is smoothed there, in the frame of the forearm"""
    qc = qc.copy()
    for s in 'LR':
        f, h = IX[f'forearm.{s}'], IX[f'hand.{s}']
        for _ in range(2):
            r = qmul(qconj(qc[:, f]), qc[:, h])
            sg = np.cumprod(np.concatenate([[1.0], np.where((r[1:] * r[:-1]).sum(-1) < 0, -1.0, 1.0)]))
            r = r * sg[:, None]
            w = np.degrees(np.linalg.norm(rotvec(qmul(r[1:], qconj(r[:-1]))), axis=-1)) * fps
            bad = np.zeros(len(r)); bad[1:] = w > thr
            if not bad.any():
                break
            m = np.clip(gauss(np.convolve(bad, np.ones(7), 'same')[:, None].clip(0, 1), 2.0)[:, 0], 0, 1)
            new = qmul(qc[:, f], _mix(qnorm(r), qnorm(gauss(r, sigma)), m))
            d = qmul(new, qconj(qc[:, h]))
            for b in ('hand', 'fingers1', 'fingers2', 'thumb'):
                k = IX[f'{b}.{s}']
                qc[:, k] = qmul(d, qc[:, k])
    return qc


def soften_arms(qc, busy, thr=1150.0, sigma=4.5, fps=60):
    """a free arm that snaps (blends between far apart poses) takes about 0.2 s for the same way. busy (n, 2) = 1 while the hand is on the ball: untouched"""
    qc = qc.copy()
    n = len(qc)
    cont = lambda r: r * np.cumprod(np.concatenate([[1.0], np.where((r[1:] * r[:-1]).sum(-1) < 0, -1.0, 1.0)]))[:, None]
    for k, s in enumerate('LR'):
        chain = [IX['chest'], IX[f'upperarm.{s}'], IX[f'forearm.{s}'], IX[f'hand.{s}']]
        free = 1 - np.clip(gauss(np.convolve(np.pad(busy[:, k] > 0.02, 8, 'edge'), np.ones(17), 'same')[8:-8, None].clip(0, 1), 2.0)[:, 0] * 1.02, 0, 1)
        fing = {b: qmul(qconj(qc[:, chain[3]]), qc[:, IX[f'{b}.{s}']]) for b in ('fingers1', 'fingers2', 'thumb')}
        for _ in range(3):
            loc = [cont(qmul(qconj(qc[:, a]), qc[:, b])) for a, b in zip(chain, chain[1:])]
            v = np.max([np.degrees(np.linalg.norm(rotvec(qmul(r[1:], qconj(r[:-1]))), axis=-1)) * fps for r in loc], 0)
            bad = np.zeros(n); bad[1:] = v > thr
            if not (bad * free > 0.5).any():
                break
            m = np.clip(gauss(np.convolve(np.pad(bad, 7), np.ones(15), 'same')[7:-7, None].clip(0, 1), 3.0)[:, 0] * 1.1, 0, 1) * free
            q = qc[:, chain[0]]
            for r, b in zip(loc, chain[1:]):
                q = qmul(q, _mix(qnorm(r), qnorm(gauss(r, sigma)), m))
                qc[:, b] = q
            for b, r in fing.items():
                qc[:, IX[f'{b}.{s}']] = qmul(q, r)
    return qc


def calm_elbows(rig, qc, hips, sc, thr=1500.0, fps=60):
    """an elbow that swings round the shoulder-wrist line within a few frames gets a smooth swivel; shoulder, wrist and hand stay where they are"""
    n = len(qc)
    for s in 'LR':
        ua, fo, ha = (IX[f'{b}.{s}'] for b in ('upperarm', 'forearm', 'hand'))
        for _ in range(3):
            w = np.degrees(np.linalg.norm(rotvec(qmul(qc[1:, ua], qconj(qc[:-1, ua]))), axis=-1)) * fps
            bad = np.zeros(n); bad[1:] = w > thr
            if not bad.any():
                break
            P = fk(rig, qc, hips, sc)
            ax = unit(P[:, ha] - P[:, ua])
            e = P[:, fo] - P[:, ua]
            e = unit(e - (e * ax).sum(-1, keepdims=True) * ax)
            c = qc[:, IX['chest']]
            loc = gauss(qrot(qconj(c), e), 5.0)
            m = np.clip(gauss(np.convolve(bad, np.ones(9), 'same')[:, None].clip(0, 1), 3.0)[:, 0] * 1.15, 0, 1)
            l1 = np.linalg.norm(rig.head[fo] - rig.head[ua]) * sc
            l2 = np.linalg.norm(rig.head[ha] - rig.head[fo]) * sc
            qc = qc.copy()
            (q1, q2), _, _ = limb_ik(qc[:, ua], qc[:, fo], P[:, ua], P[:, fo], P[:, ha], P[:, ha], l1, l2, REST[f'upperarm.{s}'][1], 0.9999, qrot(c, unit(loc)), m)
            on = m > 1e-3
            qc[on, ua], qc[on, fo] = q1[on], q2[on]
    return qc


def copy_arm(qc, v33, s, w):
    """V3.3 arm (relative to the chest) blended in with weight w (n,)"""
    if w.max() <= 0:
        return qc
    qc = qc.copy()
    d = qmul(qc[:, IX['chest']], qconj(v33[:, IX['chest']]))
    for b in ARM:
        k = IX[f'{b}.{s}']
        qc[:, k] = mixc(qc[:, k], qmul(d, v33[:, k]), w)
    return qc


def arm_ik(rig, qc, hips, sc, s, target, qhand, w, fing=None, pole=None, wpole=None):
    """put the palm on `target` with hand rotation `qhand` (world change), blended with weight w; clavicle helps when out of reach"""
    n = len(qc)
    if w.max() <= 0:
        return qc, np.zeros(n)
    qc = qc.copy()
    cl, ua, fo, ha = (IX[f'{b}.{s}'] for b in ('clavicle', 'upperarm', 'forearm', 'hand'))
    fr = rig.fingers[s]
    P = fk(rig, qc, hips, sc)
    q_h = mixc(qc[:, ha], qhand, w)
    cur = palm(rig, qc, P, sc, s)
    tgt = cur * (1 - w[:, None]) + target * w[:, None]
    wrist = tgt - qrot(q_h, np.broadcast_to((np.array(fr['palm']) - np.array(fr['W'])) * sc, (n, 3)))
    l1 = np.linalg.norm(rig.head[fo] - rig.head[ua]) * sc
    l2 = np.linalg.norm(rig.head[ha] - rig.head[fo]) * sc
    # clavicle: rotate up to 14 degrees towards targets near the end of the reach
    d = wrist - P[:, ua]
    D = np.linalg.norm(d, axis=1)
    ov = np.clip((D - 0.93 * (l1 + l2)) / 0.12, 0, 1) * w
    c0 = unit(P[:, ua] - P[:, cl])
    r = between(c0, unit(wrist - P[:, cl]))
    v = rotvec(r)
    a = np.linalg.norm(v, axis=1, keepdims=True)
    dq = expmap(v / np.maximum(a, 1e-6) * np.minimum(a, np.radians(16)) * ov[:, None])
    for b in ARM:
        k = IX[f'{b}.{s}']
        qc[:, k] = qmul(dq, qc[:, k])
    P = fk(rig, qc, hips, sc)
    # a wrist target closer to the shoulder than a folded elbow allows is pushed forward (a stable direction), not away from the shoulder
    lo = fold(l1, l2) + 0.012
    cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fwd = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    out = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1) * (1 if s == 'L' else -1)
    for _ in range(3):
        d = wrist - P[:, ua]
        D = np.linalg.norm(d, axis=1)
        wrist = wrist + unit(fwd + 0.25 * out + 0.5 * d / np.maximum(D, 0.08)[:, None]) * (np.maximum(0, lo - D) * 1.05)[:, None]
    hinge = REST[f'upperarm.{s}'][1]
    (q1, q2), A, over = limb_ik(qc[:, ua], qc[:, fo], P[:, ua], P[:, fo], P[:, ha], wrist, l1, l2, hinge, 0.995, pole, wpole)
    old_f = qc[:, fo].copy()
    qc[:, ua], qc[:, fo] = q1, q2
    # share the hand twist with the forearm
    fd = qrot(qc[:, fo], np.broadcast_to(unit(REST[f'forearm.{s}'][0]), (n, 3)))
    rel = qmul(q_h, qconj(qc[:, fo]))
    p = (rel[:, :3] * fd).sum(-1, keepdims=True)
    tw = np.concatenate([fd * p, rel[:, 3:4]], -1)
    tw = np.where(tw[:, 3:4] < 0, -tw, tw)
    ang = 2 * np.arctan2(np.linalg.norm(tw[:, :3], axis=1), tw[:, 3]) * np.sign(p[:, 0])
    ang = gauss(np.clip(ang, -np.radians(110), np.radians(110))[:, None], 2.5)[:, 0]
    qc[:, fo] = qmul(axang(fd, 0.5 * ang * w), qc[:, fo])
    dh = qmul(q_h, qconj(qc[:, ha]))
    for b in ('hand', 'fingers1', 'fingers2', 'thumb'):
        k = IX[f'{b}.{s}']
        qc[:, k] = qmul(dh, qc[:, k])
    if fing is not None:
        for b in ('fingers1', 'fingers2', 'thumb'):
            k = IX[f'{b}.{s}']
            qc[:, k] = _mix(qc[:, k], fing[b], w)
    return qc, over * w


def arms_screen(rig, qc, hips, sc, w, tight=False):
    """a legal screen: forearms crossed low in front of the body, elbows close to the ribs, inside the player's own cylinder"""
    if w.max() <= 0:
        return qc
    n = len(qc)
    qc = qc.copy()
    y = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
    fw = np.stack([np.cos(y), np.sin(y), np.zeros(n)], -1)
    lf = np.stack([-np.sin(y), np.cos(y), np.zeros(n)], -1)
    for s, sg in (('L', 1), ('R', -1)):
        ua, fo, ha = (IX[f'{b}.{s}'] for b in ('upperarm', 'forearm', 'hand'))
        P = fk(rig, qc, hips, sc)
        mid = 0.5 * (P[:, IX['upperarm.L']] + P[:, IX['upperarm.R']])
        far = (0.13 if s == 'R' else 0.09) if tight else 0.27 if s == 'R' else 0.22         # tight = somebody runs into him: fists on the own body
        tgt = mid + sc * (far * fw - sg * 0.035 * lf + np.array([0, 0, -0.44 if s == 'R' else -0.47]))
        tgt = P[:, ha] * (1 - w[:, None]) + tgt * w[:, None]
        l1 = np.linalg.norm(rig.head[fo] - rig.head[ua]) * sc
        l2 = np.linalg.norm(rig.head[ha] - rig.head[fo]) * sc
        pole = -0.55 * fw + 0.45 * sg * lf + np.array([0, 0, -0.75])
        old = qc[:, fo].copy()
        (q1, q2), _, _ = limb_ik(qc[:, ua], qc[:, fo], P[:, ua], P[:, fo], P[:, ha], tgt, l1, l2, REST[f'upperarm.{s}'][1], 0.995, pole, w)
        qc[:, ua], qc[:, fo] = q1, q2
        # straight wrist; the fingers keep their curl
        loc = {b: qmul(qconj(qc[:, ha]), qc[:, IX[f'{b}.{s}']]) for b in ('fingers1', 'fingers2', 'thumb')}
        qc[:, ha] = mixc(qmul(qmul(q2, qconj(old)), qc[:, ha]), q2, w)
        for b, r in loc.items():
            qc[:, IX[f'{b}.{s}']] = qmul(qc[:, ha], r)
    return qc


def _runs(c):
    d = np.diff(np.concatenate([[0], np.asarray(c, int), [0]]))
    return zip(np.where(d == 1)[0], np.where(d == -1)[0])


def fold(l1, l2):
    """shortest shoulder-wrist distance: an elbow folds up to about 153 degrees"""
    return np.sqrt(l1 * l1 + l2 * l2 - 2 * l1 * l2 * np.cos(np.radians(27)))


def limb_ik(q1, q2, A, B, C, target, l1, l2, hinge_rest, reach, pole=None, wpole=None):
    n = len(q1)
    d0 = unit(C - A)
    x = qrot(q1, np.broadcast_to(hinge_rest, (n, 3)))
    hinge = unit(x - (x * d0).sum(-1, keepdims=True) * d0)
    e_h = np.cross(d0, hinge)
    kv = B - A
    ea = kv - (kv * d0).sum(-1, keepdims=True) * d0
    m = np.linalg.norm(ea, axis=1)
    w = smooth01((m / l1 - 0.05) / 0.12)[:, None]
    e0 = unit(w * unit(ea) + (1 - w) * e_h)
    d1 = target - A
    D = np.linalg.norm(d1, axis=1)
    over = np.maximum(0, D - (l1 + l2) * reach)
    D = np.clip(D, fold(l1, l2), (l1 + l2) * reach)
    d1 = unit(d1)
    e1 = qrot(between(d0, d1), e0)
    e1 = unit(e1 - (e1 * d1).sum(-1, keepdims=True) * d1)
    if pole is not None:      # swivel: the elbow is turned towards a wanted side (rotation about the shoulder-wrist line)
        p = unit(pole - (pole * d1).sum(-1, keepdims=True) * d1)
        ang = np.arctan2((np.cross(e1, p) * d1).sum(-1), (e1 * p).sum(-1))
        # continuous angle (no flip at +-180 degrees), smoothed: the elbow glides to its side
        for a0, a1 in _runs(wpole > 1e-3):
            u = np.unwrap(ang[a0:a1])
            c = u[np.argmax(wpole[a0:a1])]
            ang[a0:a1] = gauss((u - 2 * np.pi * np.round(c / (2 * np.pi)))[:, None], 2.5)[:, 0]
        e1 = qrot(axang(d1, ang * wpole), e1)
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = np.sqrt(np.maximum(l1 * l1 - a * a, 0))
    K = A + d1 * a[:, None] + e1 * h[:, None]
    E = A + d1 * D[:, None]
    h0, h1 = np.cross(e0, d0), np.cross(e1, d1)
    return (qnorm(qmul(align(B - A, h0, K - A, h1), q1)), qnorm(qmul(align(C - B, h0, E - K, h1), q2))), E, over


def look_at(qc, hips, P, target, w=0.8, lim=np.radians(62), pitch=True):
    """turn neck + head so that the face points to the target (yaw limited relative to the chest)"""
    qc = qc.copy()
    n = len(qc)
    hd, nk, ch = IX['head'], IX['neck'], IX['chest']
    d = target - P[:, hd]
    want = np.arctan2(d[:, 1], d[:, 0])
    cy = np.unwrap(yaw_of(qc[:, ch]))
    rel = np.clip(wrap(want - cy), -lim, lim)
    far = np.abs(wrap(want - cy)) > np.radians(140)
    # nearly behind: do not flip from one shoulder to the other
    for f in range(1, n):
        if far[f] and rel[f] * rel[f - 1] < 0:
            rel[f] = rel[f - 1]
    rel = gauss(rel[:, None], 8)[:, 0]
    hy = np.unwrap(yaw_of(qc[:, hd]))
    cur = wrap(hy - cy)
    dl = gauss(((rel - cur) * w)[:, None], 5)[:, 0]
    # a glance takes its time: where the face would turn faster than about 400 degrees a second (trunk and neck in the same direction) it is spread out
    y2 = hy + dl
    v = np.degrees(np.abs(np.gradient(gauss(y2[:, None], 1.5)[:, 0]))) * 60
    k = gauss(np.max(np.stack([np.roll(np.pad(np.clip((v - 330) / 200, 0, 1), 9), i)[9:-9] for i in range(-9, 10)]), 0)[:, None], 6)[:, 0]
    dl = dl + (gauss(y2[:, None], 11)[:, 0] - y2) * k
    qc[:, nk] = qmul(qz(dl * 0.45), qc[:, nk])
    qc[:, hd] = qmul(qz(dl), qc[:, hd])
    if pitch:
        f = qrot(qc[:, hd], np.broadcast_to([0, -1.0, 0], (n, 3)))
        el = np.arcsin(np.clip(f[:, 2], -1, 1))
        dist = np.maximum(np.linalg.norm(d[:, :2], axis=1), 1.0)
        we = np.clip(np.arctan2(d[:, 2], dist), np.radians(-22), np.radians(24))
        de = gauss(((we - el) * 0.7)[:, None], 7)[:, 0]
        side = np.stack([-f[:, 1], f[:, 0], np.zeros(n)], -1)   # left of the face
        qp = axang(unit(side), -de)
        qc[:, hd] = qmul(qp, qc[:, hd])
        qc[:, nk] = qmul(axang(unit(side), -de * 0.4), qc[:, nk])
    return qc


# -------------------------------------------------------------------------------------------- morphs and cloth

def morphs(rig, qc, names):
    """port of the corrective weights of realism-v3/athleteV3.ts"""
    n = len(qc)
    out = np.zeros((len(names), n))
    by = {b['name']: i for i, b in enumerate(rig.bones)}
    dirw = lambda i: qrot(qc[:, i], np.broadcast_to(unit(rig.tail[i] - rig.head[i]), (n, 3)))
    for c in rig.raw.get('correctives') or []:
        if c['name'] not in names:
            continue
        p, b = by[c['parent']], by[c['bone']]
        key = np.radians(c['key'])
        r0 = unit(rig.tail[b] - rig.head[b])
        mode = c.get('mode')
        if mode in ('flex', 'flexUp'):
            d = qrot(qconj(qc[:, p]), dirw(b))
            sg = -1 if mode == 'flex' else 1
            v = (np.arctan2(-d[:, 1], sg * d[:, 2]) - np.arctan2(-r0[1], sg * r0[2])) / key
        else:
            rest = np.arccos(np.clip(unit(rig.tail[p] - rig.head[p]) @ r0, -1, 1))
            now = np.arccos(np.clip((dirw(p) * dirw(b)).sum(-1), -1, 1))
            v = (rest - now if mode == 'raise' else now - rest) / key
        out[names.index(c['name'])] = np.clip(v, 0, 1)
    return out


def cloth(hips, yaw, phase, fps=60):
    """port of the V3.3 jersey oscillator (motion33.ts CLOTH33), driven by the new pelvis"""
    n = len(hips)
    dt = 1 / 120
    t = np.arange(0, (n - 1) / fps + 1e-9, dt)
    f = np.arange(n) / fps
    p = np.stack([np.interp(t, f, gauss(hips, 1.5)[:, k]) for k in range(3)], -1)
    y = np.interp(t, f, gauss(np.unwrap(yaw)[:, None], 2)[:, 0])
    acc = np.gradient(np.gradient(p, dt, axis=0), dt, axis=0)
    acc = gauss(acc, 3)
    al = gauss(np.gradient(np.gradient(y, dt), dt)[:, None], 3)[:, 0]
    w, z = 2 * np.pi * 1.9, 0.42
    F = np.concatenate([-0.6 * np.clip(acc[:, :2], -40, 40), -0.016 * w * np.clip(acc[:, 2:3], -60, 60), -0.45 * np.clip(al, -80, 80)[:, None]], 1)
    x, v = np.zeros(4), np.zeros(4)
    X = np.zeros((len(t), 4))
    for k in range(1, len(t)):
        v = v + (-w * w * x - 2 * z * w * v + F[k]) * dt
        x = x + v * dt
        X[k] = x
    S = np.stack([np.interp(f, t, X[:, k]) for k in range(4)], -1)
    vel = np.gradient(gauss(hips[:, :2], 2), axis=0) * fps
    sp = np.linalg.norm(vel, axis=1)
    s = S[:, :2] - 0.0011 * vel * sp[:, None]
    hl = np.linalg.norm(s, axis=1)
    s = s * np.minimum(1, 0.055 / np.maximum(hl, 1e-9))[:, None]
    up = np.clip(S[:, 2] + 0.0025 * sp, -0.03, 0.05)
    out = np.zeros((n, 2, 6))
    out[:, 0, :2], out[:, 0, 2] = s, up
    out[:, 0, 3] = np.clip(S[:, 3], -0.12, 0.12)
    out[:, 0, 4] = 0.004 * np.minimum(1, sp / 5)
    out[:, 0, 5] = out[:, 1, 5] = phase
    q = s * 0.33
    ql = np.linalg.norm(q, axis=1)
    out[:, 1, :2] = q * np.minimum(1, 0.02 / np.maximum(ql, 1e-9))[:, None]
    out[:, 1, 2] = np.clip(up * 0.33, -0.012, 0.015)
    return out
