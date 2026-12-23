#!/usr/bin/env python3
"""Foot-sliding and naturalness detector for ANY e2a.anim/v1 file (V3.3, M2, ...). Kinematics only: labels in the file are not trusted.

    python3 tools/gev2/motion/slide.py a.anim.json [b.anim.json ...] [--json out.json] [--per-player] [--windows]

Feet. The support point of a foot is the lowest of heel / ball of the foot; when both are on the floor (within 8 mm) it is the
slower one, so a pivot on the ball or on the heel, and the heel-to-toe roll of a step, have no drift. A stance is a run of
frames with the support point below 35 mm and slower than 2.4 m/s horizontally (a swing foot that skims the floor is faster).
drift = largest distance between the integrated motion of the support point and its start, touch-down and lift-off trimmed.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))]
from anim import Anim, Rig  # noqa: E402
from mx import gauss, qconj, qmul, qrot, rotvec, segdist, unit, wrap, yaw_of  # noqa: E402
from retarget import joints  # noqa: E402

Z_ON, V_ON, BOTH = 0.035, 2.4, 0.008


def _runs(c):
    c = np.asarray(c, bool)
    d = np.diff(np.concatenate([[0], c.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def body(p):
    r = Rig.get(p.rig)
    qc = qmul(p.q, qconj(np.broadcast_to(r.R, p.q.shape)))
    return qc, joints(qc, p.hips, p.sc, r)


def foot_stances(heel, ball, fps):
    """stance runs of one foot with the drift of the support point"""
    n = len(heel)
    vh = np.gradient(heel[:, :2], axis=0) * fps
    vb = np.gradient(ball[:, :2], axis=0) * fps
    sh, sb = np.linalg.norm(vh, axis=1), np.linalg.norm(vb, axis=1)
    zh, zb = heel[:, 2], ball[:, 2]
    use_b = np.where(np.abs(zh - zb) < BOTH, sb <= sh, zb < zh)
    v = np.where(use_b[:, None], vb, vh)
    sp = np.linalg.norm(v, axis=1)
    z = np.minimum(zh, zb)
    on = (z < Z_ON) & (sp < V_ON)
    out = []
    for a, b in _runs(on):
        if b - a < max(3, int(0.05 * fps)):
            continue
        # touch-down and lift-off frames still carry swing speed: trim up to 2 frames per side while faster than 0.35 m/s
        a2, b2 = a, b
        k = 0
        while k < 2 and b2 - a2 > 4 and sp[a2] > 0.35:
            a2 += 1; k += 1
        k = 0
        while k < 2 and b2 - a2 > 4 and sp[b2 - 1] > 0.35:
            b2 -= 1; k += 1
        c = np.cumsum(v[a2:b2], 0) / fps
        c = np.concatenate([[[0, 0]], c])
        # largest excursion between any two moments (bounding diagonal is enough and cheap)
        dr = float(np.linalg.norm(c.max(0) - c.min(0)))
        out.append((a, b, dr, float(sp[a2:b2].mean()), float(np.percentile(sp[a2:b2], 90)), float(z[a:b].min())))
    return out, sp, on


def flex(qp, qc_, axis=(1.0, 0, 0)):
    """signed relative rotation about the hinge axis (deg) and the off-axis part (deg)"""
    r = rotvec(qmul(qconj(qp), qc_))
    a = r @ np.asarray(axis, float)
    off = np.linalg.norm(r - a[:, None] * np.asarray(axis, float), axis=1)
    return np.degrees(a), np.degrees(off)


def player_metrics(A, pid):
    p = A.players[pid]
    fps, n, sc = A.fps, A.n, p.sc
    qc, J = body(p)
    I = Rig.get(p.rig).index
    m = {'n': n}
    # ------------------------------------------------ feet
    st, allon = [], []
    for s in 'LR':
        runs_, sp, on = foot_stances(J['heel' + s], J['toe' + s], fps)
        st += [(s,) + r for r in runs_]
        allon.append((sp, on))
    dr = np.array([x[3] for x in st]) if st else np.zeros(0)
    m['stances'] = len(st)
    m['drift_med'] = float(np.median(dr)) if len(dr) else 0.0
    m['drift_max'] = float(dr.max()) if len(dr) else 0.0
    m['slides2'] = int((dr > 0.02).sum())
    m['slides4'] = int((dr > 0.04).sum())
    pl = np.concatenate([sp[on] for sp, on in allon]) if st else np.zeros(1)
    m['plant_speed'] = float(pl.mean()) if len(pl) else 0.0
    m['plant_p90'] = float(np.percentile(pl, 90)) if len(pl) else 0.0
    m['worst'] = [[x[0], round(x[1] / fps, 2), round(x[2] / fps, 2), round(x[3], 3)] for x in sorted(st, key=lambda x: -x[3])[:4] if x[3] > 0.02]
    zmin = np.min([J['heelL'][:, 2], J['heelR'][:, 2], J['toeL'][:, 2], J['toeR'][:, 2]], 0)
    m['pen_max'] = float(max(0, -zmin.min()))
    m['pen_frames'] = int((zmin < -0.012).sum())
    air = zmin > 0.05
    m['float_frames'] = int(sum(b - a for a, b in _runs(air) if (b - a) > 0.8 * fps))
    # ------------------------------------------------ knees, elbows, limits
    lim = {}
    locked = 0
    onf = np.stack([allon[0][1], allon[1][1]], 1)
    for k, s in enumerate('LR'):
        kn, kof = flex(qc[:, I[f'thigh.{s}']], qc[:, I[f'shin.{s}']])
        th, sh = J['kn' + s] - J['hip' + s], J['an' + s] - J['kn' + s]
        ang = np.degrees(np.arccos(np.clip((unit(th) * unit(sh)).sum(-1), -1, 1)))
        locked += int(((ang < 3.0) & onf[:, k]).sum())
        # knee bends backwards: the knee sits behind the hip-ankle line seen from the thigh's own lateral axis
        x = qrot(qc[:, I[f'thigh.{s}']], np.broadcast_to([1.0, 0, 0], (n, 3)))
        ln = unit(J['an' + s] - J['hip' + s])
        fwd = np.cross(ln, x)
        inv = ((J['kn' + s] - J['hip' + s]) * fwd).sum(-1) < -0.02
        lim['knee_inv' + s] = int(inv.sum())
        lim['knee_over' + s] = int((kn > 158).sum())
        ua, fo = J['el' + s] - J['sh' + s], J['wr' + s] - J['el' + s]
        ea = np.degrees(np.arccos(np.clip((unit(ua) * unit(fo)).sum(-1), -1, 1)))
        lim['elbow_over' + s] = int((ea > 158).sum())
    cy, py, hy = (np.unwrap(yaw_of(qc[:, I[b]])) for b in ('chest', 'hips', 'head'))
    lim['neck'] = int((np.abs(wrap(hy - cy)) > np.radians(88)).sum())
    lim['twist'] = int((np.abs(wrap(cy - py)) > np.radians(62)).sum())
    m['limit_frames'] = int(sum(lim.values()))
    m['limits'] = {k: v for k, v in lim.items() if v}
    m['knee_locked'] = locked
    # ------------------------------------------------ intersections
    r = 0.045 * sc
    fd = segdist(J['heelL'], J['tipL'], J['heelR'], J['tipR'])
    m['feet_cross'] = int((fd < 1.55 * r).sum())
    sd = segdist(J['knL'], J['anL'], J['knR'], J['anR'])
    m['shins_cross'] = int((sd < 0.075 * sc).sum())
    tr = 0
    up = J['pelvis'] + 0.25 * (J['chest'] - J['pelvis'])
    for s in 'LR':
        d = np.minimum(segdist(J['wr' + s], J['knk' + s], up, J['chest']), segdist(J['el' + s] * .5 + J['wr' + s] * .5, J['wr' + s], up, J['chest']))
        tr += int((d < 0.105 * sc).sum())
    m['arm_trunk'] = tr
    # ------------------------------------------------ pops
    h = p.hips
    acc = np.linalg.norm(np.diff(gauss(h, 0.7), 2, axis=0), axis=1) * fps * fps
    m['pelvis_acc_p99'] = float(np.percentile(acc, 99))
    m['pelvis_acc_max'] = float(acc.max())
    m['pops'] = int(len(_runs(acc > 60)))
    w = np.linalg.norm(rotvec(qmul(p.q[1:, :21], qconj(p.q[:-1, :21]))), axis=-1) * fps
    wa = np.abs(np.diff(w, axis=0)) * fps
    m['ang_vel_max'] = float(np.degrees(w.max()))
    m['bone_pops'] = int((np.degrees(w).max(1) > 1700).sum())
    k = np.argwhere(np.degrees(w) > 1700)
    m['pop_list'] = sorted({(round(float(a) / fps, 1), Rig.get(p.rig).names[b]) for a, b in k})[:12]
    # ------------------------------------------------ naturalness
    root = gauss(h[:, :2], fps * 0.12)
    v = np.gradient(root, axis=0) * fps
    sp = np.linalg.norm(v, axis=1)
    mv = sp > 1.6
    m['moving_s'] = float(mv.sum() / fps)
    hd = gauss(py[:, None], fps * .1)[:, 0]
    f2 = np.stack([np.cos(hd), np.sin(hd)], -1)
    fore = lambda a, b: ((J[a] - J[b])[:, :2] * f2).sum(-1)
    aL, aR = fore('wrL', 'shL'), fore('wrR', 'shR')
    lL, lR = fore('anL', 'hipL'), fore('anR', 'hipR')
    hp = lambda x: x - gauss(x[:, None], fps * 0.28)[:, 0]
    m['arm_amp'] = m['arm_phase'] = m['counter_rot'] = m['counter_amp'] = m['bob'] = None
    if mv.sum() > 0.5 * fps:
        A_, B_ = hp(aL - aR)[mv], hp(lL - lR)[mv]
        m['arm_amp'] = float(0.5 * (np.percentile(aL[mv], 95) - np.percentile(aL[mv], 5) + np.percentile(aR[mv], 95) - np.percentile(aR[mv], 5)))
        m['arm_phase'] = float(-np.corrcoef(A_, B_)[0, 1]) if A_.std() > 1e-4 and B_.std() > 1e-4 else 0.0
        c = hp(cy - py)[mv]   # chest against pelvis: turned to the left while the left leg is in front
        m['counter_rot'] = float(np.corrcoef(c, B_)[0, 1]) if c.std() > 1e-5 and B_.std() > 1e-5 else 0.0
        m['counter_amp'] = float(np.degrees(np.std(hp(cy - py)[mv]) * 2))
        m['bob'] = float(np.std(hp(h[:, 2])[mv]) * 2)
        on_t = sorted(x[1] for x in st if mv[min(x[1], n - 1)])
        m['cadence'] = float(len(on_t) / (mv.sum() / fps))
        m['speed_mv'] = float(sp[mv].mean())
    jerk = np.linalg.norm(np.diff(gauss(J['wrL'] - J['pelvis'], 1), 3, axis=0), axis=1) * fps ** 3 * .5 + np.linalg.norm(np.diff(gauss(J['wrR'] - J['pelvis'], 1), 3, axis=0), axis=1) * fps ** 3 * .5
    m['wrist_jerk'] = float(np.median(jerk))
    q = np.linalg.norm(np.stack([np.gradient(J[k], axis=0) for k in ('head', 'wrL', 'wrR', 'knL', 'knR', 'pelvis')], 1), axis=-1).max(1) * fps
    still = sp < 0.3
    m['still_s'] = float(still.sum() / fps)
    m['frozen_s'] = float((still & (gauss(q[:, None], 4)[:, 0] < 0.035)).sum() / fps)
    kn = np.degrees(np.arccos(np.clip((unit(J['knL'] - J['hipL']) * unit(J['anL'] - J['knL'])).sum(-1), -1, 1)))
    m['stance_kneeflex'] = float(np.median(kn[still])) if still.any() else None
    m['stance_width'] = float(np.median(np.linalg.norm((J['anL'] - J['anR'])[still, :2], axis=1))) if still.any() else None
    m['_leg'] = hp(lL - lR) * mv
    c, s = np.cos(-py), np.sin(-py)
    d = np.stack([J[k] - J['pelvis'] for k in ('wrL', 'wrR', 'elL', 'elR', 'knL', 'knR', 'anL', 'anR', 'head', 'chest')], 1)
    m['_pose'] = np.stack([c[:, None] * d[..., 0] - s[:, None] * d[..., 1], s[:, None] * d[..., 0] + c[:, None] * d[..., 1], d[..., 2]], -1) / sc, still
    return m


def play_metrics(A):
    P = {k: player_metrics(A, k) for k in A.players}
    tot = {}
    S = lambda k: float(sum(m[k] for m in P.values() if m.get(k) is not None))
    for k in ('stances', 'slides2', 'slides4', 'pen_frames', 'float_frames', 'knee_locked', 'limit_frames', 'feet_cross', 'shins_cross', 'arm_trunk', 'pops', 'bone_pops', 'still_s', 'frozen_s', 'moving_s'):
        tot[k] = S(k)
    st = max(tot['stances'], 1)
    tot['drift_mean'] = sum(m['drift_med'] * m['stances'] for m in P.values()) / st
    tot['drift_max'] = max(m['drift_max'] for m in P.values())
    tot['plant_speed'] = float(np.mean([m['plant_speed'] for m in P.values()]))
    tot['plant_p90'] = float(np.mean([m['plant_p90'] for m in P.values()]))
    tot['pen_max'] = max(m['pen_max'] for m in P.values())
    tot['pelvis_acc_p99'] = float(np.mean([m['pelvis_acc_p99'] for m in P.values()]))
    tot['pelvis_acc_max'] = max(m['pelvis_acc_max'] for m in P.values())
    tot['ang_vel_max'] = max(m['ang_vel_max'] for m in P.values())
    tot['wrist_jerk'] = float(np.median([m['wrist_jerk'] for m in P.values()]))
    for k in ('arm_amp', 'arm_phase', 'counter_rot', 'counter_amp', 'bob', 'cadence', 'speed_mv'):
        x = [(m[k], m['moving_s']) for m in P.values() if m.get(k) is not None]
        tot[k] = float(sum(a * w for a, w in x) / max(sum(w for a, w in x), 1e-9)) if x else None
    # team mates in step: highest correlation of leg phases between two moving players of one team
    best, who = 0.0, None
    ids = list(P)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            if A.players[ids[i]].team != A.players[ids[j]].team:
                continue
            a, b = P[ids[i]]['_leg'], P[ids[j]]['_leg']
            ok = (np.abs(a) > 1e-9) & (np.abs(b) > 1e-9)
            if ok.sum() < 0.7 * A.fps:
                continue
            c = float(np.corrcoef(a[ok], b[ok])[0, 1])
            if c > best:
                best, who = c, (ids[i], ids[j])
    tot['in_step'] = best
    tot['in_step_pair'] = who
    # copies: share of the time in which two team mates that both wait hold the same pose (mean joint distance below 5 cm)
    same = both = 0
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            if A.players[ids[i]].team != A.players[ids[j]].team:
                continue
            (p0, w0), (p1, w1) = P[ids[i]]['_pose'], P[ids[j]]['_pose']
            k = w0 & w1
            both += int(k.sum())
            if k.any():
                same += int((np.linalg.norm(p0[k] - p1[k], axis=-1).mean(1) < 0.05).sum())
    tot['clone_share'] = same / both if both else 0.0
    for m in P.values():
        m.pop('_leg', None)
        m.pop('_pose', None)
    # ball in the hands
    tot['palm_ball_p90'], tot['palm_in_ball'] = ball_hand(A)
    return {'play': A.play, 'engine': A.engine, 'total': tot, 'players': P}


def ball_hand(A):
    """distance palm - ball centre of the nearest hand over the frames in which somebody holds the ball (p90, metres), and the
    number of frames in which a palm is inside the ball (closer to its centre than the radius)"""
    out, inside = [], 0
    n = A.n
    r = A.ball.holder_rle
    for k, (f0, h) in enumerate(r):
        f1 = r[k + 1][0] if k + 1 < len(r) else n
        if h is None or h not in A.players:
            continue
        qc, J = body(A.players[h])
        d = np.minimum(np.linalg.norm(J['palmL'] - A.ball.pos, axis=1), np.linalg.norm(J['palmR'] - A.ball.pos, axis=1))
        up = A.ball.pos[:, 2] > 0.75
        out.append(d[f0:f1][up[f0:f1]])
        inside += int((d[f0:f1] < 0.120).sum())
    return (float(np.percentile(np.concatenate(out), 90)) if out and sum(map(len, out)) else None), inside


ROWS = [('stances', '%d'), ('drift_mean', '%.4f'), ('drift_max', '%.3f'), ('slides2', '%d'), ('slides4', '%d'), ('plant_speed', '%.3f'), ('plant_p90', '%.3f'), ('pen_max', '%.3f'), ('pen_frames', '%d'), ('knee_locked', '%d'),
        ('limit_frames', '%d'), ('feet_cross', '%d'), ('shins_cross', '%d'), ('arm_trunk', '%d'), ('pelvis_acc_p99', '%.1f'), ('pelvis_acc_max', '%.0f'), ('pops', '%d'), ('bone_pops', '%d'), ('ang_vel_max', '%.0f'),
        ('arm_amp', '%.3f'), ('arm_phase', '%.2f'), ('counter_rot', '%.2f'), ('counter_amp', '%.1f'), ('bob', '%.3f'), ('cadence', '%.2f'), ('speed_mv', '%.2f'), ('frozen_s', '%.1f'), ('still_s', '%.1f'), ('wrist_jerk', '%.0f'), ('in_step', '%.2f'), ('clone_share', '%.2f'), ('palm_ball_p90', '%.3f'), ('palm_in_ball', '%d')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--json')
    ap.add_argument('--per-player', action='store_true')
    ap.add_argument('--pops', action='store_true')
    a = ap.parse_args()
    R = [play_metrics(Anim.load(f)) for f in a.files]
    print('%-16s' % 'metric' + ''.join('%18s' % (r['play'][:11] + ':' + r['engine'][:5]) for r in R))
    for k, f in ROWS:
        print('%-16s' % k + ''.join('%18s' % (f % r['total'][k] if r['total'][k] is not None else '-') for r in R))
    if a.per_player:
        for r in R:
            print('\n', r['play'], r['engine'])
            for pid, m in r['players'].items():
                print('  %s st %d drift %.3f/%.3f s2 %d s4 %d pen %.3f lock %d lim %s feet %d shin %d arm %d acc %.0f pop %d/%d froz %.1f knee %s width %s %s' % (
                    pid, m['stances'], m['drift_med'], m['drift_max'], m['slides2'], m['slides4'], m['pen_max'], m['knee_locked'], m['limits'], m['feet_cross'], m['shins_cross'], m['arm_trunk'], m['pelvis_acc_max'],
                    m['pops'], m['bone_pops'], m['frozen_s'], m['stance_kneeflex'] and round(m['stance_kneeflex']), m['stance_width'] and round(m['stance_width'], 2), [tuple(map(str, x)) for x in m['worst']]), m['pop_list'] if a.pops else '')
    if a.json:
        json.dump(R, open(a.json, 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))


if __name__ == '__main__':
    main()
