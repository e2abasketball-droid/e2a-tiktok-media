"""E2A QC V2 - new motion checks on the engine's own dumps (pure functions: dicts in, findings out).

Inputs
  dump   scripts/dump-play-frames.mts  {fps, heights, frames:[{t, P:{id:[x,y,vx,vy,heading,facing]}, B, h, fl}]}
  mdump  scripts/motion-dump-v4.mts    solved V3.3 skeleton {hz, players:{id:{frames:[{t, root, J, feet, st}]}}, ball:[...]}
Every finding: {cls, check, player, t0, t1, value, limit, note}; cls is ERROR (provable against a physical bound or
a measured geometric fact), HEURISTIC (engineering tolerance: an alert) or HUMAN.
"""
import math

import numpy as np

from limits import LIMITS as L


def F(cls, check, player, t0, t1, value, limit, note=''):
    return {'cls': cls, 'check': check, 'player': player, 't0': round(float(t0), 3), 't1': round(float(t1), 3),
            'value': round(float(value), 3) if isinstance(value, (int, float, np.floating)) else value,
            'limit': limit, 'note': note, 'source': 'qc2'}


def runs(mask, min_len=1):
    """[(i0, i1)] inclusive index runs where mask is True and the run has >= min_len samples."""
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]:
                j += 1
            if j - i + 1 >= min_len:
                out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


# ------------------------------------------------------------------ per-player series (also used by the inspector)
def series(dump):
    """{id: dict of numpy arrays}: t, pos (N,2), vel from positions, speed, acc vector/mag, tangential, normal, jerk,
    heading, yaw rate (deg/s), angle heading vs travel (deg)."""
    fr, fps = dump['frames'], float(dump['fps'])
    t = np.array([f['t'] for f in fr])
    dt = 1.0 / fps
    w = max(1, int(round(L['acc_window'] * fps / 2)))
    out = {}
    for pid in fr[0]['P']:
        A = np.array([f['P'][pid] for f in fr], dtype=float)
        pos = A[:, :2]
        step = np.r_[0.0, np.hypot(*np.diff(pos, axis=0).T)] / dt          # per-frame displacement speed (teleports)
        vel = np.gradient(pos, dt, axis=0)
        speed = np.hypot(vel[:, 0], vel[:, 1])
        acc = np.zeros_like(vel)
        acc[w:-w] = (vel[2 * w:] - vel[:-2 * w]) / (2 * w * dt)
        amag = np.hypot(acc[:, 0], acc[:, 1])
        u = vel / np.maximum(speed, 1e-6)[:, None]
        at = (acc * u).sum(1)
        an = np.abs(acc[:, 0] * u[:, 1] - acc[:, 1] * u[:, 0])
        jerk = np.zeros(len(t))
        jerk[w:-w] = np.hypot(*((acc[2 * w:] - acc[:-2 * w]) / (2 * w * dt)).T)
        head = A[:, 4]
        yaw = np.r_[0.0, np.abs(wrap(np.diff(head)))] / dt * 180 / np.pi
        trav = np.arctan2(vel[:, 1], vel[:, 0])
        mis = np.abs(wrap(head - trav)) * 180 / np.pi
        mis[speed < 0.5] = 0.0
        out[pid] = dict(t=t, pos=pos, vel=vel, step=step, speed=speed, acc=acc, amag=amag, at=at, an=an, jerk=jerk,
                        head=head, yaw=yaw, mis=mis, team=pid[0])
    return out


def kinematics(dump, S=None):
    """POS_JUMP, SPEED, ACCEL, JERK, BODY_YAW_RATE, FACING_TRAVEL."""
    S = S or series(dump)
    fps = float(dump['fps'])
    res = []
    for pid, s in S.items():
        t = s['t']
        for i0, i1 in runs(s['step'] > L['teleport']):
            res.append(F('ERROR', 'POS_JUMP', pid, t[i0], t[i1], s['step'][i0:i1 + 1].max(), L['teleport'],
                         'centre moves faster than any human between two frames (teleport)'))
        for cls, lim in (('ERROR', L['speed_error']), ('HEURISTIC', L['speed_warn'])):
            m = s['speed'] > lim
            if cls == 'HEURISTIC':
                m &= s['speed'] <= L['speed_error']
            for i0, i1 in runs(m, 2):
                res.append(F(cls, 'SPEED', pid, t[i0], t[i1], s['speed'][i0:i1 + 1].max(), lim, 'm/s'))
        n_win = max(2, int(round(L['acc_window'] * fps)))
        for cls, lim in (('ERROR', L['acc_error']), ('HEURISTIC', L['acc_warn'])):
            m = s['amag'] > lim
            if cls == 'HEURISTIC':
                m &= s['amag'] <= L['acc_error']
            for i0, i1 in runs(m, n_win if cls == 'ERROR' else 2):
                k = i0 + int(np.argmax(s['amag'][i0:i1 + 1]))
                kind = 'brake' if s['at'][k] < -0.5 * s['amag'][k] else 'speed-up' if s['at'][k] > 0.5 * s['amag'][k] else 'turn'
                res.append(F(cls, 'ACCEL', pid, t[i0], t[i1], s['amag'][k], lim, f'm/s^2 ({kind}, 0.1 s window)'))
        for i0, i1 in runs(s['jerk'] > L['jerk_warn'], 2):
            res.append(F('HEURISTIC', 'JERK', pid, t[i0], t[i1], s['jerk'][i0:i1 + 1].max(), L['jerk_warn'], 'm/s^3 (engineering)'))
        for cls, lim in (('ERROR', L['yaw_error']), ('HEURISTIC', L['yaw_warn'])):
            m = s['yaw'] > lim
            if cls == 'HEURISTIC':
                m &= s['yaw'] <= L['yaw_error']
            for i0, i1 in runs(m, L['yaw_frames']):
                res.append(F(cls, 'BODY_YAW_RATE', pid, t[i0], t[i1], s['yaw'][i0:i1 + 1].max(), lim, 'deg/s body heading'))
        sp, mis = s['speed'], s['mis']
        for i0, i1 in runs((mis > 135) & (sp > L['back_speed_error']), max(2, int(0.2 * fps))):
            res.append(F('ERROR', 'FACING_TRAVEL', pid, t[i0], t[i1], sp[i0:i1 + 1].max(), L['back_speed_error'],
                         'running backwards faster than any backpedal'))
        for i0, i1 in runs((mis > 120) & (sp > L['back_speed_warn']) & (sp <= L['back_speed_error']), max(2, int(0.3 * fps))):
            res.append(F('HEURISTIC', 'FACING_TRAVEL', pid, t[i0], t[i1], sp[i0:i1 + 1].max(), L['back_speed_warn'],
                         f'backpedal, body {mis[i0:i1 + 1].mean():.0f} deg off travel'))
        for i0, i1 in runs((mis > 60) & (mis <= 120) & (sp > L['side_speed']), max(2, int(0.2 * fps))):
            res.append(F('HEURISTIC', 'FACING_TRAVEL', pid, t[i0], t[i1], sp[i0:i1 + 1].max(), L['side_speed'],
                         f'sideways sprint, body {mis[i0:i1 + 1].mean():.0f} deg off travel'))
        # root-only foot-slide proxy (no skeleton needed): slow creep for a long time
        m = (sp > L['creep_lo']) & (sp < L['creep_hi'])
        for i0, i1 in runs(m, int(L['creep_min'] * fps)):
            disp = float(np.hypot(*(s['pos'][i1] - s['pos'][i0])))
            if disp >= L['creep_disp']:
                res.append(F('HEURISTIC', 'FOOT_SKATE_PROXY', pid, t[i0], t[i1], disp, L['creep_disp'],
                             'body creeps 0.12-0.5 m/s for >= 0.8 s: feet likely slide (low confidence, root only)'))
    return res


def bodies(dump):
    """BODY_INTERPENETRATION from centres: duration of every episode closer than overlap_error / overlap_warn."""
    fr, fps = dump['frames'], float(dump['fps'])
    t = np.array([f['t'] for f in fr])
    ids = list(fr[0]['P'])
    pos = {i: np.array([f['P'][i][:2] for f in fr]) for i in ids}
    res = []
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            d = np.hypot(*(pos[ids[a]] - pos[ids[b]]).T)
            for i0, i1 in runs(d < L['overlap_error']):
                dur = (i1 - i0 + 1) / fps
                if dur >= L['overlap_dur']:
                    res.append(F('ERROR', 'BODY_INTERPENETRATION', f'{ids[a]}+{ids[b]}', t[i0], t[i1], dur, L['overlap_dur'],
                                 f'centres {d[i0:i1 + 1].min():.2f} m apart for {dur:.2f} s'))
            for i0, i1 in runs((d >= L['overlap_error']) & (d < L['overlap_warn']), int(0.3 * fps)):
                res.append(F('HEURISTIC', 'BODY_INTERPENETRATION', f'{ids[a]}+{ids[b]}', t[i0], t[i1], (i1 - i0 + 1) / fps, 0.3,
                             f'centres {d[i0:i1 + 1].min():.2f} m apart (shoulder contact or clipping: check the frame)'))
    return res


# ------------------------------------------------------------------ solved skeleton (motion-dump-v4)
def _seg_dist(p1, q1, p2, q2):
    """closest distance between 3D segments p1q1 and p2q2"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    c, b = d1 @ r, d1 @ d2
    den = a * e - b * b
    s = np.clip((b * f - c * e) / den, 0, 1) if den > 1e-9 else 0.0
    tt = (b * s + f) / e if e > 1e-9 else 0.0
    if tt < 0:
        tt, s = 0.0, np.clip(-c / a, 0, 1) if a > 1e-9 else 0.0
    elif tt > 1:
        tt, s = 1.0, np.clip((b - c) / a, 0, 1) if a > 1e-9 else 0.0
    return float(np.linalg.norm((p1 + d1 * s) - (p2 + d2 * tt)))


def dribble_holder(ball_events, t):
    """player whose LIVE dribble covers t according to the play's ball events, else None. Mirrors play.ts sample():
    a hold with dribble:true bounces from `from` to the pick-up at to - gw, where gw = min(0.3, to - from) when a shot /
    layup by the same player starts at `to` (the gather; the ball is in the hands then), else 0."""
    for e in ball_events:
        if e.get('type') != 'hold' or not e.get('dribble') or not (e['from'] <= t < e['to']):
            continue
        nxt = any(q.get('type') in ('shot', 'layup') and q.get('player') == e['player'] and abs(q['t0'] - e['to']) < 1e-6 for q in ball_events)
        gw = max(0.0, min(0.3, e['to'] - e['from'])) if nxt else 0.0
        if e['to'] - gw > e['from'] and t <= e['to'] - gw:
            return e['player']
    return None


def feet(mdump, play=None):
    """FOOT_SKATE (planted foot slides), PELVIS_DRIFT, PELVIS_JUMP, TRUNK_INTERPENETRATION, BALL_PALM_GAP.
    Port of ball_state_audit33 SKATE / PALM and motion_audit33 DRIFT / JUMP (origin/claude/project-thread-e0967w)."""
    hz = float(mdump['hz'])
    P = mdump['players']
    res = []
    for pid, pl in P.items():
        fr = pl['frames']
        if not fr or fr[0].get('feet') is None:
            continue
        for k, side in enumerate('LR'):
            stance, acc, t_start, worst = False, 0.0, None, 0.0
            prev = None
            for f in fr:
                ft = f['feet'][k] if f['feet'] else None
                pl_ = bool(ft and ft['planted'] and ft['support'] > 0.9)
                J = f['J']
                if ft and ft.get('g') is not None:      # ground anchor (scripts/lab-qc-motion-dump.mts) = audit33 SKATE
                    mid = np.array(ft['g'][:2])
                else:                                   # plain motion-dump-v4: drawn heel/toe midpoint
                    mid = np.array([(J['heel' + side][0] + J['toe' + side][0]) / 2, (J['heel' + side][1] + J['toe' + side][1]) / 2])
                if pl_ and stance and prev is not None:
                    st = float(np.hypot(*(mid - prev)))
                    acc += st
                    worst = max(worst, st)
                    if st > L['skate_frame_error']:
                        res.append(F('ERROR', 'FOOT_SKATE', pid, f['t'], f['t'], st, L['skate_frame_error'],
                                     f'{side} planted foot slides {st * 100:.1f} cm in one {1 / hz:.3f} s frame'))
                    elif st > L['skate_roll']:
                        res.append(F('HEURISTIC', 'FOOT_SKATE', pid, f['t'], f['t'], st, L['skate_roll'],
                                     f'{side} planted foot moves {st * 100:.1f} cm (roll onto the ball of the foot?)'))
                if pl_ and not stance:
                    stance, acc, t_start, worst = True, 0.0, f['t'], 0.0
                elif not pl_ and stance:
                    if acc > L['skate_stance_error']:
                        res.append(F('ERROR', 'FOOT_SKATE', pid, t_start, f['t'], acc, L['skate_stance_error'],
                                     f'{side} foot slides {acc * 100:.1f} cm over one stance'))
                    stance = False
                prev = mid
            if stance and acc > L['skate_stance_error']:
                res.append(F('ERROR', 'FOOT_SKATE', pid, t_start, fr[-1]['t'], acc, L['skate_stance_error'],
                             f'{side} foot slides {acc * 100:.1f} cm over one stance'))
        # geometric slide (port of leg_audit33 SLIDE, e0967w): toe AND ankle on the floor in two frames, toe moving fast;
        # independent of the engine's planted flag (catches a drawn foot that skates while the solver calls it free)
        for side in 'LR':
            hits = []
            for a, b in zip(fr, fr[1:]):
                ja, jb = a['J'], b['J']
                down = ja['an' + side][2] < 0.16 and ja['toe' + side][2] < 0.06 and jb['an' + side][2] < 0.16 and jb['toe' + side][2] < 0.06
                vf = math.hypot(jb['toe' + side][0] - ja['toe' + side][0], jb['toe' + side][1] - ja['toe' + side][1]) * hz
                if down and vf > L['slide_geom']:
                    hits.append(F('HEURISTIC', 'FOOT_SLIDE_GEOM', pid, b['t'], b['t'], vf, L['slide_geom'],
                                  f'{side} toe+ankle on the floor, toe moving {vf:.2f} m/s'))
            res += hits
        pel = np.array([f['J']['pelvis'] for f in fr])
        root = np.array([f['root'] for f in fr])
        t = np.array([f['t'] for f in fr])
        dr = np.hypot(*(pel[:, :2] - root).T)
        for i0, i1 in runs(dr > L['drift'], 2):
            res.append(F('ERROR', 'PELVIS_DRIFT', pid, t[i0], t[i1], dr[i0:i1 + 1].max(), L['drift'], 'body pelvis off the play track'))
        jump = np.r_[0.0, np.linalg.norm(np.diff(pel, axis=0), axis=1)]  # m per dump frame
        lim = L['pelvis_jump'] * 30.0 / hz
        for i0, i1 in runs(jump > lim):
            res.append(F('ERROR', 'PELVIS_JUMP', pid, t[i0], t[i1], jump[i0:i1 + 1].max(), round(lim, 3), 'pelvis teleports'))
    # trunks: pelvis->neck capsules
    ids = list(P)
    n = min(len(P[i]['frames']) for i in ids)
    trunk = {i: (np.array([f['J']['pelvis'] for f in P[i]['frames'][:n]]), np.array([f['J']['neck'] for f in P[i]['frames'][:n]])) for i in ids}
    root = {i: np.array([f['root'] for f in P[i]['frames'][:n]]) for i in ids}
    tt = np.array([f['t'] for f in P[ids[0]]['frames'][:n]])
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            near = np.hypot(*(root[ids[a]] - root[ids[b]]).T) < 1.0
            if not near.any():
                continue
            d = np.full(n, 9.0)
            for i in np.nonzero(near)[0]:
                d[i] = _seg_dist(trunk[ids[a]][0][i], trunk[ids[a]][1][i], trunk[ids[b]][0][i], trunk[ids[b]][1][i])
            for i0, i1 in runs(d < 2 * L['capsule_r']):
                dur = (i1 - i0 + 1) / hz
                cls = 'ERROR' if dur >= L['overlap_dur'] else 'HEURISTIC'
                res.append(F(cls, 'TRUNK_INTERPENETRATION', f'{ids[a]}+{ids[b]}', tt[i0], tt[i1], dur, L['overlap_dur'],
                             f'trunk axes {d[i0:i1 + 1].min():.2f} m apart (< {2 * L["capsule_r"]:.2f} m) for {dur:.2f} s'))
    # held ball vs palms. The DRIBBLE gate (playfix, 2026-12-20): the V3.3 ball state `st` exists only for players with a
    # V3.3 clip; for 'legacy-fallback' players the dump writes st = null and the engine dribble (play.ts) bounces the ball
    # to the floor, so the old gate (st contains DRIBBLE) never fired and every bounce was a BALL_PALM_GAP ERROR. Order:
    # solved V3.3 state when present (it is what the renderer used), else the dump's per-frame `drib` (play.ball events),
    # else the play's own events when `play` is passed (old dumps). A dribbled ball is still checked: it must stay under
    # the hand (DRIBBLE_DETACHED), so a ball floating beside the handler under a dribble flag is not waved through.
    B = mdump.get('ball') or []
    pev = (play or {}).get('ball') or []
    t_end = float(mdump.get('duration') or 1e9)
    for i, b in enumerate(B[:n]):
        h = b.get('holder')
        if not h or b.get('inFlight') or h not in P:
            continue
        # the dump's last sample sits AT t = duration: no hold event covers it (from <= t < to), so ballV33 falls back to
        # the engine ball while sample() still names a holder. A render of `duration` s never shows that frame
        # (frames 0 .. duration*fps - 1). Measured: 41 of 42 remaining BALL_PALM_GAP spans on 140 plays were this frame.
        if b['t'] >= t_end - 1e-6:
            continue
        f = P[h]['frames'][i]
        st = f.get('st')
        if st:
            drib = 'DRIBBLE' in str(st).upper()
        elif 'drib' in b:
            drib = b['drib'] == h
        else:
            drib = dribble_holder(pev, b['t']) == h
        pL, pR = f['J']['palmL'], f['J']['palmR']
        if drib:
            xy = min(math.dist(b['p'][:2], pL[:2]), math.dist(b['p'][:2], pR[:2]))
            up = b['p'][2] - max(pL[2], pR[2])
            if xy > L['dribble_xy_error']:
                res.append(F('ERROR', 'DRIBBLE_DETACHED', h, b['t'], b['t'], xy, L['dribble_xy_error'], 'dribbled ball out of reach of both hands (xy)'))
            elif xy > L['dribble_xy_gap']:
                res.append(F('HEURISTIC', 'DRIBBLE_DETACHED', h, b['t'], b['t'], xy, L['dribble_xy_gap'], 'dribbled ball not under a hand (xy): hand-path lag?'))
            elif up > L['dribble_above_palm']:
                res.append(F('ERROR', 'DRIBBLE_DETACHED', h, b['t'], b['t'], up, L['dribble_above_palm'], 'dribbled ball floats above the hand'))
            continue
        g = min(math.dist(b['p'], pL), math.dist(b['p'], pR)) - 0.121
        if g > L['palm_gap']:
            res.append(F('ERROR', 'BALL_PALM_GAP', h, b['t'], b['t'], g, L['palm_gap'], 'held ball not in a hand (floating)'))
    return merge(res)


def merge(res, gap=0.12):
    """merge consecutive single-frame findings of the same check/player/class into one span (count in note)"""
    res = sorted(res, key=lambda r: (r['check'], str(r['player']), r['cls'], r['t0']))
    out = []
    for r in res:
        o = out[-1] if out else None
        if o and o['check'] == r['check'] and o['player'] == r['player'] and o['cls'] == r['cls'] and r['t0'] - o['t1'] <= gap \
                and o['check'] in ('FOOT_SKATE', 'FOOT_SLIDE_GEOM', 'BALL_PALM_GAP', 'DRIBBLE_DETACHED', 'PELVIS_JUMP'):
            o['t1'] = r['t1']
            o['value'] = max(o['value'], r['value'])
            o['n'] = o.get('n', 1) + 1
            continue
        out.append(dict(r))
    for o in out:
        if o.get('n'):
            o['note'] += f' ({o["n"]} frames, worst shown)'
    return out
