#!/usr/bin/env python3
"""E2A INNOVATION LAB S2 / motionfix - TURN-IN-PLACE BUDGET: no more snapped turns of standing players.

    python3 -I tools/lab/motion/turn_budget.py PLAY [PLAY ...] --out-dir DIR [--validate] [--install] [--palm]
    python3 -I tools/lab/motion/turn_budget.py PLAY --measure            # only list the yaw events (no fix)

Root cause (measured, see docs/innovation-lab/animation/TURN_BUDGET.md): the rig (template/src/t3d/rig.ts simulate) drives the
body heading with a critically damped spring (k = 26) toward a DESIRED facing that can jump in one frame: a face action that
starts / ends (screener: man -> ball after the screen, ball -> man on arrival) or play.ts's facing switching target (a
standing attacker looks at the ball holder, and at the basket while the ball is in the air: 205 deg at a shot release).
A spring answering a step of D rad peaks at D * k / e rad/s: 180 deg -> ~1720 deg/s, qc2 BODY_YAW_RATE ERROR (> 1080 deg/s).
Plays with realism >= 2 clamp the spring at 12 rad/s (688 deg/s) and motionV5 at 10 rad/s; Lab text2play plays and legacy
plays (hammer-b-rim) have neither.

Fix (generator side, no engine edit, default engine behaviour untouched): for every standing-player yaw event above the
detection threshold, a PIVOT RAMP of explicit `face` actions (numeric angle; rig.ts lookAngle / compile33 both support it)
turns the body with a minimum-jerk profile whose PEAK rate is <= the budget (default 540 deg/s, under qc2's 600 deg/s
heuristic and half its 1080 deg/s error). The ramp is placed in the lock-free window around the event (never inside another
face/roll action): it STARTS BEFORE the jump when the window allows it (pre-rotation: the body is already turning when the
target changes, e.g. a rebounder opening to the rim as the shooter rises), ends exactly where a following face action takes
over (arrival into a screen), or starts when the previous face action ends (screener opening up after the screen).
Ramp actions are inserted at the FRONT of the player's actions, chronological, shifted 0.1 s to cancel lookAngle's
+-0.1 s padding (first match wins). Only the turning player's `actions` change: tracks, ball events, claims, screens and
every other player stay byte-identical. New ids `<id>-tb` (never overwrites).

--palm (DROP-branch BALL_PALM_GAP): a play WITHOUT catchV2 that shoots from a held ball loses both hands off the ball for
2-3 frames when the shot's arms blend in (rig.ts legacy branch: the grip is dropped once shootArm >= 0.01, the shot arms
are still at weight ~0). The existing engine opt-in `catchV2: true` keeps the grip until the shot arms are fully in;
--palm sets it only on such plays (reported; gates re-run).
"""
import argparse
import copy
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
QC = os.path.join(REPO, 'tools', 'lab', 'qc')
sys.path[:0] = [HERE, QC]
from limits import LIMITS as QL  # noqa: E402

VERSION = 'turn_budget-1'
DETECT = QL['yaw_warn']          # 600 deg/s: events above the qc2 heuristic are candidates
FIX_MIN = QL['yaw_error']        # default: only events that are qc2 ERRORs (> 1080 deg/s) are re-authored
BUDGET = 540.0                   # deg/s peak of the planned pivot (min-jerk peak = 1.875 x mean rate)
STEP = 1.0 / 60                  # ramp staircase step (s); the rig spring (k = 26) smooths it
PAD = 0.1                        # rig.ts lookAngle padding (face windows are active from - 0.1 .. to + 0.1)
STAND = 2.0                      # m/s: a ramp only covers a body moving slower than this (a face action beats travel facing)
LEAD_MAX = 0.35                  # s: at most this much of a pivot happens before the jump (pre-rotation)
MJ_PEAK = 1.875                  # peak / mean rate of the minimum-jerk profile


def resolve(p):
    if os.path.exists(p):
        return os.path.abspath(p)
    q = os.path.join(PLAYS, p + '.json')
    if os.path.exists(q):
        return q
    raise FileNotFoundError(p)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


# ------------------------------------------------------------------ engine dump (play.ts sample + rig.ts heading)
def dump(play, hz=60):
    """the engine's own frames for a play dict (scripts/dump-play-frames.mts)"""
    with tempfile.TemporaryDirectory() as td:
        pin, pout = os.path.join(td, 'p.json'), os.path.join(td, 'd.json')
        json.dump(play, open(pin, 'w'))
        r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', 'scripts/dump-play-frames.mts', pin, pout, str(hz)],
                           cwd=TEMPLATE, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError('dump-play-frames failed: ' + (r.stderr or r.stdout)[-400:])
        return json.load(open(pout))


def arrays(d, pid):
    fr = d['frames']
    t = np.array([f['t'] for f in fr])
    A = np.array([f['P'][pid] for f in fr], dtype=float)
    head = A[:, 4]
    dt = 1.0 / float(d['fps'])
    dh = np.r_[0.0, np.array([wrap(x) for x in np.diff(head)])]
    return t, head, dh, np.abs(dh) / dt * 180 / math.pi, np.hypot(A[:, 2], A[:, 3])


# ------------------------------------------------------------------ events
def yaw_events(d, detect=DETECT, min_frames=2, quiet=15.0):
    """standing-player body-yaw events: runs of yaw > detect (deg/s) for >= min_frames frames; each with the turn's start
    (yaw rises above `quiet`), settle (falls below it), peak, speed at the peak, and the turn angle (signed, deg)."""
    out = []
    for pid in d['frames'][0]['P']:
        t, head, dh, yaw, sp = arrays(d, pid)
        n = len(t)
        i = 0
        while i < n:
            if yaw[i] <= detect:
                i += 1
                continue
            j = i
            while j + 1 < n and yaw[j + 1] > detect:
                j += 1
            if j - i + 1 >= min_frames:
                s = i
                while s > 0 and yaw[s - 1] > quiet:
                    s -= 1
                e = j
                while e + 1 < n and yaw[e + 1] > quiet:
                    e += 1
                k = i + int(np.argmax(yaw[i:j + 1]))
                out.append({'player': pid, 't_start': float(t[max(0, s - 1)]), 't_peak': float(t[k]), 't_settle': float(t[e]),
                            'peak': round(float(yaw[k]), 1), 'speed': round(float(sp[k]), 2),
                            'turn_deg': round(float(dh[s:e + 1].sum()) * 180 / math.pi, 1)})
            i = j + 1
    return sorted(out, key=lambda x: (x['player'], x['t_peak']))


# ------------------------------------------------------------------ locks (windows the ramp may not enter)
def locks(play, pid):
    """unpadded windows where something else owns the facing of `pid`: own face actions and rolls (rig.ts lookAngle /
    simulate). Ramp actions written by an earlier pass (tb flag) are locks too."""
    out = []
    for a in (play.get('actions') or {}).get(pid, []):
        if a.get('type') == 'roll' or a.get('face') is not None:
            out.append((float(a['from']), float(a['to']), 'tb' if a.get('tb') else a.get('type')))
    return sorted(out)


def ball_windows(play, pid):
    """windows where pid is in a ball event (hold, pass from/to, shot, layup)"""
    out = []
    for e in play.get('ball', []):
        ty = e.get('type')
        if ty == 'hold' and e.get('player') == pid:
            out.append((e['from'], e['to']))
        elif ty == 'pass' and pid in (e.get('from'), e.get('to')):
            out.append((e['t0'] - 0.3, e['t1'] + 0.1))
        elif ty in ('shot', 'layup') and e.get('player') == pid:
            out.append((e['t0'] - 0.5, e['t1']))
    return out


def free_window(play, pid, t_ref, t, sp):
    """the maximal interval around t_ref free of locks and of fast travel (speed > STAND)"""
    lo, hi = 0.0, float(play['duration'])
    for a, b, _ in locks(play, pid):
        if b <= t_ref + 1e-6:
            lo = max(lo, b)
        elif a >= t_ref - 1e-6:
            hi = min(hi, a)
        else:  # t_ref inside a lock's unpadded window: the jump is the lock's own padding edge
            if t_ref - a < b - t_ref:
                hi = min(hi, a)
            else:
                lo = max(lo, b)
    k = int(np.searchsorted(t, t_ref))
    i = k
    while i > 0 and t[i - 1] >= lo and sp[i - 1] <= STAND:
        i -= 1
    lo = max(lo, float(t[i]))
    j = min(k, len(t) - 1)
    while j + 1 < len(t) and t[j + 1] <= hi and sp[j + 1] <= STAND:
        j += 1
    hi = min(hi, float(t[j]))
    return lo, hi


def min_jerk(u):
    u = min(1.0, max(0.0, u))
    return u ** 3 * (10 - 15 * u + 6 * u * u)


def plan_ramp(play, d, ev, budget=BUDGET, lead_max=LEAD_MAX):
    """face actions for one event, or (None, reason)"""
    pid = ev['player']
    t, head, dh, yaw, sp = arrays(d, pid)
    lo, hi = free_window(play, pid, ev['t_start'], t, sp)
    turn = abs(ev['turn_deg'])
    T = MJ_PEAK * turn / budget
    if hi - lo < 0.12:
        return None, f'no free window ({lo:.2f}-{hi:.2f} s)'
    if T > hi - lo:
        T = hi - lo     # squeezed: the peak rate rises above the budget (reported)
    lead = min(lead_max, T / 2)
    a = min(max(ev['t_start'] - lead, lo), hi - T)
    b = a + T
    ia, ib = int(np.searchsorted(t, a)), int(np.searchsorted(t, max(b, ev['t_settle'])))
    ib = min(ib, len(t) - 1)
    h0 = float(head[ia])
    delta = float(dh[ia + 1:ib + 1].sum())   # the turn the original spring made from a to the end (its direction kept)
    acts = []
    n = max(1, int(math.ceil(T / STEP)))
    st = T / n
    for i in range(n):
        tm = a + (i + 0.5) * st
        ang = wrap(h0 + delta * min_jerk((tm - a) / T))
        s0 = a + i * st - PAD
        acts.append({'type': 'face', 'from': round(s0, 4), 'to': round(s0 + st, 4), 'face': round(ang, 4), 'tb': VERSION})
    info = {'player': pid, 'event_t': ev['t_peak'], 'peak_before': ev['peak'], 'turn_deg': round(delta * 180 / math.pi, 1),
            'ramp': [round(a, 3), round(b, 3)], 'window': [round(lo, 3), round(hi, 3)],
            'pre_rotation_s': round(max(0.0, ev['t_start'] - a), 3), 'planned_peak': round(MJ_PEAK * abs(delta) * 180 / math.pi / T, 1),
            'actions': n}
    return acts, info


def apply(play, acts):
    P = play
    P.setdefault('actions', {})
    for pid, new in acts.items():
        own = P['actions'].get(pid, [])
        P['actions'][pid] = sorted(new, key=lambda x: x['from']) + own
    return P


def qc2_yaw(d, lim=FIX_MIN):
    """qc2's own BODY_YAW_RATE rule (motion_checks.kinematics: yaw > lim for >= yaw_frames frames) -> [(player, t0, t1, value)]"""
    import motion_checks as MC
    out = []
    for x in MC.kinematics(d):
        if x['check'] == 'BODY_YAW_RATE' and x['limit'] >= lim - 1e-6 and x['value'] > lim:
            out.append((x['player'], x['t0'], x['t1'], x['value']))
    return out


def flagged(d, fix_min=FIX_MIN):
    """yaw events that qc2 reports (same player, overlapping in time) at the fix_min class"""
    q = qc2_yaw(d, fix_min) if fix_min >= QL['yaw_error'] else [
        (x['player'], x['t0'], x['t1'], x['value']) for x in __import__('motion_checks').kinematics(d)
        if x['check'] == 'BODY_YAW_RATE' and x['value'] > fix_min]
    return [e for e in yaw_events(d) if any(p == e['player'] and t0 <= e['t_settle'] + 1e-6 and t1 >= e['t_start'] - 1e-6
                                             and e['peak'] >= v - 0.1 for p, t0, t1, v in q)]


def fix_play(play, fix_min=FIX_MIN, budget=BUDGET, max_pass=3, d0=None):
    """returns (new play, log, qc2 yaw ERRORs before, after, final dump)"""
    P = copy.deepcopy(play)
    d = d0 or dump(P)
    before = qc2_yaw(d)
    log = []
    bud = budget
    for _ in range(max_pass):
        evs = flagged(d, fix_min)
        if not evs:
            break
        add = {}
        for e in evs:
            acts, info = plan_ramp(P, d, e, bud)
            if acts is None:
                log.append({'player': e['player'], 'event_t': e['t_peak'], 'peak_before': e['peak'], 'ok': False, 'reason': info})
                continue
            # a ramp of this pass may not overlap another one of the same player
            if any(not (x['to'] + PAD <= acts[0]['from'] + PAD or x['from'] >= acts[-1]['to']) for x in add.get(e['player'], [])):
                continue
            add.setdefault(e['player'], []).extend(acts)
            info['ok'] = True
            log.append(info)
        if not add:
            break
        apply(P, add)
        d = dump(P)
        bud *= 0.85
    after = qc2_yaw(d)
    return P, log, before, after, d


def palm_fix(play):
    """--palm: catchV2 (existing engine opt-in) on a play that shoots from a held ball without it"""
    if play.get('catchV2'):
        return False, 'catchV2 already set'
    ev = play.get('ball', [])
    for i, e in enumerate(ev):
        if e.get('type') == 'shot' and i > 0 and ev[i - 1].get('type') == 'hold' and not ev[i - 1].get('dribble') \
                and ev[i - 1].get('player') == e.get('player'):
            play['catchV2'] = True
            return True, f"catchV2 set: {e['player']} shoots from a held ball at {e['t0']} s (legacy hold->shoot grip drop)"
    return False, 'no shot from a held ball'


# ------------------------------------------------------------------ gates
def validate(play_path, work, skeleton=False):
    """states, lint_play, qc2 (engine dump; skeleton optional), test-play.mts, run_ball_suite (screen_set_fix.validate)
    + ball_state V2"""
    import screen_set_fix as SSF
    row = SSF.validate(play_path, work)
    sys.path[:0] = [os.path.join(REPO, 'tools', 'lab', 'ball'), os.path.join(REPO, 'tools', 'lab', 'playbook'), os.path.join(REPO, 'tools', 'playbook')]
    import ball_state as bs
    import board_to_play as b2p
    play = json.load(open(play_path))
    dp = os.path.join(work, play['id'] + '.bs.dump60.json')
    dd = b2p.dump_frames(play_path, dp)
    r = bs.run(play, dd, None)
    row['ball_state_v2_fail'] = len(r['fail'])
    if skeleton:
        qdir = os.path.join(work, 'qc2sk_' + play['id'])
        q = subprocess.run([sys.executable, '-I', os.path.join(QC, 'qc2.py'), '--play', play_path, '--dump', dp, '--out', qdir],
                           capture_output=True, text=True)
        try:
            qj = json.load(open(os.path.join(qdir, 'qc2.json')))
            row['qc2_skeleton_err'] = qj['counts'].get('ERROR', 0)
            row['qc2_skeleton_errors'] = [f"{x['check']} {x['player']} {x['t0']}" for x in qj['findings'] if x['cls'] == 'ERROR']
        except Exception:
            row['qc2_skeleton_err'] = None
        row['qc2_skeleton_rc'] = q.returncode
    os.remove(dp)
    row['pass'] = (row['qc2_rc'] == 0 and row['lint_rc'] == 0 and row['test_play_rc'] == 0 and row['ball_suite_rc'] == 0
                   and row['ball_state_v2_fail'] == 0 and (not skeleton or row.get('qc2_skeleton_rc') == 0))
    return row


def chart(rows, out, W=1080, H=330):
    """yaw-rate panels (PIL, no matplotlib): rows = [(title, player, t0, t1, dump_before, dump_after)]; before grey,
    after gold, qc2 lines 600 (heuristic) / 1080 (error) deg/s"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W, H * len(rows)), (11, 28, 61))
    dr = ImageDraw.Draw(im)
    ymax = 1900.0
    for k, (title, pid, t0, t1, d0, d1) in enumerate(rows):
        oy, L, R, T, B = k * H, 70, W - 20, k * H + 40, k * H + H - 30
        X = lambda t: L + (t - t0) / (t1 - t0) * (R - L)
        Y = lambda v: B - min(v, ymax) / ymax * (B - T)
        dr.text((L, oy + 10), title, fill=(255, 255, 255))
        for v, col in ((600, (169, 132, 47)), (1080, (200, 60, 60))):
            dr.line([(L, Y(v)), (R, Y(v))], fill=col, width=1)
            dr.text((8, Y(v) - 6), f'{v}', fill=col)
        dr.line([(L, B), (R, B)], fill=(200, 200, 200))
        for d, col, w in ((d0, (150, 150, 150), 2), (d1, (201, 162, 77), 3)):
            t, head, dh, yaw, sp = arrays(d, pid)
            pts = [(X(a), Y(b)) for a, b in zip(t, yaw) if t0 <= a <= t1]
            dr.line(pts, fill=col, width=w)
            pk = max([b for a, b in zip(t, yaw) if t0 <= a <= t1] or [0])
            dr.text((R - 330, oy + 10 + (0 if col[0] == 150 else 14)), f"{'before' if col[0] == 150 else 'after '} peak {pk:.0f} deg/s",
                    fill=col)
        for tt in np.arange(math.ceil(t0 * 10) / 10, t1 + 1e-9, 0.2):
            dr.text((X(tt) - 10, B + 6), f'{tt:.1f}', fill=(200, 200, 200))
    im.save(out, quality=88)
    return out


def no_regression(b, a, yaw_after):
    n = lambda v: v or 0
    return (not yaw_after and a['test_play_rc'] == 0 and a['ball_suite_rc'] == 0 and a['ball_state_v2_fail'] == 0
            and n(a['qc2_err']) <= n(b['qc2_err']) and n(a['lint_err']) <= n(b['lint_err']) and a['states_err'] <= b['states_err'])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--out-dir')
    ap.add_argument('--measure', action='store_true')
    ap.add_argument('--budget', type=float, default=BUDGET)
    ap.add_argument('--fix-min', type=float, default=FIX_MIN, help='only events above this peak (deg/s) are re-authored')
    ap.add_argument('--palm', action='store_true', help='also set catchV2 on a legacy play that shoots from a held ball')
    ap.add_argument('--suffix', default='-tb')
    ap.add_argument('--validate', action='store_true')
    ap.add_argument('--skeleton', action='store_true', help='with --validate: also qc2 with the V3.3 skeleton (BALL_PALM_GAP)')
    ap.add_argument('--install', action='store_true', help='copy to template/tactical/plays/ when the gates pass (needs --validate)')
    ap.add_argument('--install-mode', choices=['strict', 'no-regression'], default='strict',
                    help='strict: every gate passes; no-regression: 0 qc2 yaw ERROR, test-play / ball suite / ball_state V2 pass, '
                         'and qc2 / lint / states ERROR counts never above the source (bbfix -ss criterion)')
    a = ap.parse_args(argv)
    if a.measure:
        for p in a.plays:
            play = json.load(open(resolve(p)))
            for e in yaw_events(dump(play)):
                print(f"{play['id']:32s} {e['player']} t={e['t_peak']:.3f} peak {e['peak']:7.1f} deg/s turn {e['turn_deg']:7.1f} deg "
                      f"speed {e['speed']:.2f} ({e['t_start']:.2f}-{e['t_settle']:.2f})")
        return 0
    if not a.out_dir:
        ap.error('--out-dir required')
    os.makedirs(a.out_dir, exist_ok=True)
    rep, rc = {}, 0
    for p in a.plays:
        src = resolve(p)
        play = json.load(open(src))
        palm = None
        base = copy.deepcopy(play)
        if a.palm:
            ok, why = palm_fix(base)
            palm = why
        P, log, before, after, _ = fix_play(base, a.fix_min, a.budget)
        new_id = play['id'] + a.suffix
        P['id'] = new_id
        note = f'motionfix {VERSION}: pivot ramps (face actions, peak <= {a.budget:.0f} deg/s) for standing turns' + \
               (f'; {palm}' if palm and palm.startswith('catchV2 set') else '') + f' (from {play["id"]})'
        P['notes'] = (P['notes'] + [note]) if isinstance(P.get('notes'), list) else ((P.get('notes') or '') + ' | ' + note).strip(' |')
        out = os.path.join(a.out_dir, new_id + '.json')
        json.dump(P, open(out, 'w'), indent=1)
        err_b, err_a = before, after
        row = {'src': src, 'new_id': new_id, 'path': out, 'palm': palm, 'ramps': log,
               'yaw_err_before': len(err_b), 'yaw_err_after': len(err_a), 'qc2_yaw_before': err_b, 'qc2_yaw_after': err_a}
        print(f"{play['id']:32s} -> {new_id}: yaw ERROR events {len(err_b)} -> {len(err_a)}  " +
              '; '.join(f"{x['player']} {x.get('ramp')} pre {x.get('pre_rotation_s')} s plan {x.get('planned_peak')}" if x.get('ok')
                        else f"{x['player']} SKIP {x.get('reason')}" for x in log))
        if a.validate:
            row['before'] = validate(src, a.out_dir, a.skeleton)
            row['after'] = validate(out, a.out_dir, a.skeleton)
            print(f"   before {row['before']}\n   after  {row['after']}")
            ok = row['after']['pass'] if a.install_mode == 'strict' else no_regression(row['before'], row['after'], err_a)
            row['install_ok'] = ok
            if a.install and ok:
                dst = os.path.join(PLAYS, new_id + '.json')
                if os.path.exists(dst):
                    row['installed'] = 'exists (not overwritten)'
                else:
                    json.dump(P, open(dst, 'w'), indent=1)
                    row['installed'] = os.path.relpath(dst, REPO)
            elif not ok:
                rc = 1
        rep[play['id']] = row
        json.dump(rep, open(os.path.join(a.out_dir, 'turn_budget_report.json'), 'w'), indent=1)
    return rc


if __name__ == '__main__':
    sys.exit(main())
