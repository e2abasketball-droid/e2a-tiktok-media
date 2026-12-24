#!/usr/bin/env python3
"""E2A QC V2 - ANIMATION INSPECTOR: finds the motion transitions in real plays and ranks them by how far their measured
values go past human limits. Data for "which transition do we fix first".

For every player of every play it detects 15 transition types from the engine dump (+ the play's ball events), cuts a
window around each one and measures, inside the window: peak horizontal acceleration of the body centre (0.1 s window),
peak jerk, peak body-yaw rate, worst facing-vs-travel angle at speed, and (with --skeleton) the solved V3.3 body's
pelvis acceleration and drawn-foot slides.

  python3 -I tools/lab/qc/inspector.py --catalog --sample 20 --skeleton --out /tmp/lab/qc/inspect
Outputs inspect.json (every window) + summary.json (per transition type).
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path[:0] = [HERE, LAB]
import motion_checks as MC  # noqa: E402
import qc2  # noqa: E402
from limits import LIMITS as L  # noqa: E402

TRANSITIONS = {
    'T01_stand_to_run': 'standing still -> running (first steps)',
    'T02_run_to_stop': 'running -> full stop',
    'T03_run_to_catch': 'catch on the move (receiver running into the catch)',
    'T04_catch_to_shot': 'catch -> shot / layup',
    'T05_catch_to_pass': 'catch -> pass (swing)',
    'T06_dribble_to_pass': 'live dribble -> pass',
    'T07_dribble_to_shot': 'live dribble -> gather -> shot / layup',
    'T08_closeout': 'defender sprints at a shooter / receiver and breaks down',
    'T09_slide_to_sprint': 'defensive slide -> turn and sprint',
    'T10_run_to_screen': 'run -> set a screen (stop next to a defender)',
    'T11_screen_to_roll_pop': 'screen -> roll / pop / slip',
    'T12_cut_change_dir': 'cut: change of direction >= 60 deg at speed',
    'T13_help_to_recover': 'help -> recover (defender reverses direction)',
    'T14_pass_to_move': 'pass -> move (pass and cut / relocate)',
    'T15_stance_to_slide': 'defensive stance -> lateral slide',
}


def windows(play, S, fps):
    """[(transition, player, t0, t1, t_event)]"""
    out = []
    team = {p['id']: p.get('team', p['id'][0]) for p in play['players']}
    guards = {p['id']: p.get('guards') for p in play['players']}
    ev = play.get('ball') or []
    dur = play['duration']
    ids = list(S)

    def add(k, pid, a, b, te):
        out.append((k, pid, max(0.0, a), min(dur, b), te))

    for pid, s in S.items():
        t, sp, mis = s['t'], s['speed'], s['mis']
        still = sp < 0.3
        st_runs = MC.runs(still, int(0.25 * fps))
        for i0, i1 in st_runs:
            ts, te = t[i0], t[i1]
            near_def = False
            if team.get(pid) == 'O':
                mid = (i0 + i1) // 2
                tm = t[mid]
                holding = any(e['type'] == 'hold' and e.get('player') == pid and e['from'] <= tm <= e['to'] for e in ev)
                # a screener stops next to a defender who is NOT guarding him (play.players[].guards when given)
                near_def = not holding and any(team.get(q) != 'O' and guards.get(q) != pid and
                                               np.hypot(*(S[q]['pos'][mid] - s['pos'][mid])) < 1.3 for q in ids)
            # into the still segment
            j0 = max(0, i0 - int(1.0 * fps))
            if i0 > 0 and sp[j0:i0].max() > 2.5:
                add('T10_run_to_screen' if near_def else 'T02_run_to_stop', pid, ts - 0.8, ts + 0.2, ts)
            # out of it
            j1 = min(len(t), i1 + int(1.0 * fps))
            if i1 < len(t) - 1 and sp[i1:j1].max() > 2.5:
                add('T11_screen_to_roll_pop' if near_def else 'T01_stand_to_run', pid, te - 0.2, te + 0.8, te)
            elif i1 < len(t) - 1 and team.get(pid) == 'X' and sp[i1:j1].max() > 1.2 and np.median(mis[i1:j1][sp[i1:j1] > 0.8] if (sp[i1:j1] > 0.8).any() else [0]) > 60:
                add('T15_stance_to_slide', pid, te - 0.2, te + 0.8, te)
        # cuts: travel direction change >= 60 deg within 0.5 s at speed > 2.5 before and after
        trav = np.arctan2(s['vel'][:, 1], s['vel'][:, 0])
        h = int(0.25 * fps)
        last = -9.0
        for i in range(h, len(t) - h):
            if sp[i - h] > 2.5 and sp[i + h] > 2.5 and t[i] - last > 0.6:
                d = abs(math.degrees(MC.wrap(trav[i + h] - trav[i - h])))
                if d >= 60:
                    k = 'T13_help_to_recover' if team.get(pid) == 'X' and d >= 120 else 'T12_cut_change_dir'
                    add(k, pid, t[i] - 0.4, t[i] + 0.4, t[i])
                    last = t[i]
        # slide -> sprint (defenders)
        if team.get(pid) == 'X':
            slide = (mis > 60) & (mis < 120) & (sp > 0.8) & (sp < 3.5)
            for i0, i1 in MC.runs(slide, int(0.2 * fps)):
                j = min(len(t) - 1, i1 + int(0.6 * fps))
                fw = (sp[i1:j + 1] > 3.5) & (mis[i1:j + 1] < 45)
                if fw.any():
                    add('T09_slide_to_sprint', pid, t[i1] - 0.3, t[i1] + 0.7, t[i1])
            # closeout: run > 3 m/s that decelerates below 1.5 within 1.2 s ending within 2.2 m of an attacker who has or
            # is about to have the ball
            fast = MC.runs(sp > 3.0, int(0.1 * fps))
            for i0, i1 in fast:
                j = min(len(t) - 1, i1 + int(1.2 * fps))
                slow = np.nonzero(sp[i1:j + 1] < 1.5)[0]
                if not len(slow):
                    continue
                k = i1 + slow[0]
                tk = t[k]
                holders = {e['player'] for e in ev if e['type'] == 'hold' and e['from'] - 0.8 <= tk <= e['to'] + 0.3}
                holders |= {e['to'] for e in ev if e['type'] == 'pass' and abs(e['t1'] - tk) < 0.8}
                if any(q in S and np.hypot(*(S[q]['pos'][k] - s['pos'][k])) < 2.2 for q in holders):
                    add('T08_closeout', pid, tk - 0.8, tk + 0.3, tk)
    # ball-event transitions
    for i, e in enumerate(ev):
        if e['type'] == 'pass':
            r = e['to']
            if r in S:
                k = int(round(e['t1'] * fps))
                k0 = max(0, k - int(0.3 * fps))
                if S[r]['speed'][k0:k + 1].max() > 1.5:
                    add('T03_run_to_catch', r, e['t1'] - 0.4, e['t1'] + 0.4, e['t1'])
            p = e['from']
            if p in S:
                k = int(round(e['t0'] * fps))
                j = min(len(S[p]['t']) - 1, k + int(0.8 * fps))
                if S[p]['speed'][k:j + 1].max() > 2.0:
                    add('T14_pass_to_move', p, e['t0'] - 0.1, e['t0'] + 0.8, e['t0'])
        if e['type'] == 'hold':
            nxt = ev[i + 1] if i + 1 < len(ev) else None
            prv = ev[i - 1] if i > 0 else None
            if not nxt:
                continue
            caught = prv is not None and prv['type'] == 'pass' and prv.get('to') == e['player']
            if e.get('dribble'):
                if nxt['type'] == 'pass':
                    add('T06_dribble_to_pass', e['player'], e['to'] - 0.5, e['to'] + 0.2, e['to'])
                elif nxt['type'] in ('shot', 'layup'):
                    add('T07_dribble_to_shot', e['player'], e['to'] - 0.5, nxt['t0'] + 0.2, e['to'])
            elif caught:
                if nxt['type'] in ('shot', 'layup'):
                    add('T04_catch_to_shot', e['player'], e['from'] - 0.1, nxt['t0'] + 0.3, e['from'])
                elif nxt['type'] == 'pass':
                    add('T05_catch_to_pass', e['player'], e['from'] - 0.1, nxt['t0'] + 0.2, e['from'])
    return out


def measure(S, M, win, fps):
    k, pid, a, b, te = win
    s = S[pid]
    i0, i1 = int(a * fps), int(b * fps) + 1
    seg = slice(i0, max(i0 + 1, i1))
    sp = s['speed'][seg]
    mis = s['mis'][seg]
    m = {'transition': k, 'player': pid, 't0': round(a, 2), 't1': round(b, 2), 't_event': round(te, 2),
         'speed_max': round(float(sp.max()), 2), 'acc_peak': round(float(s['amag'][seg].max()), 2),
         'jerk_peak': round(float(s['jerk'][seg].max()), 1), 'yaw_peak': round(float(s['yaw'][seg].max()), 0),
         'mismatch_at_speed': round(float(mis[sp > 2.0].max()) if (sp > 2.0).any() else 0.0, 0)}
    if M and pid in M['players']:
        fr = M['players'][pid]['frames']
        hz = M['hz']
        j0, j1 = int(a * hz), min(len(fr), int(b * hz) + 1)
        pel = np.array([f['J']['pelvis'][:2] for f in fr])
        v = np.gradient(pel, 1 / hz, axis=0)
        acc = np.zeros_like(v)
        acc[1:-1] = (v[2:] - v[:-2]) * hz / 2
        m['pelvis_acc_peak'] = round(float(np.hypot(*acc[j0:j1].T).max()) if j1 > j0 else 0.0, 2)
        sl = 0.0
        for side in 'LR':
            for f0, f1 in zip(fr[max(0, j0 - 1):j1], fr[max(1, j0):j1]):
                A, B = f0['J'], f1['J']
                if A['an' + side][2] < 0.16 and A['toe' + side][2] < 0.06 and B['an' + side][2] < 0.16 and B['toe' + side][2] < 0.06:
                    sl = max(sl, math.hypot(B['toe' + side][0] - A['toe' + side][0], B['toe' + side][1] - A['toe' + side][1]) * hz)
        m['foot_slide_peak'] = round(sl, 2)
    m['score'] = round(max(m['acc_peak'] / L['acc_warn'], m['jerk_peak'] / L['jerk_warn'], m['yaw_peak'] / L['yaw_warn'],
                           m.get('foot_slide_peak', 0) / L['slide_geom']), 2)
    return m


def inspect_play(pid, skeleton, td):
    path = os.path.join(PLAYS, f'{pid}.json')
    play = json.load(open(path))
    d = qc2.dump_play(path, os.path.join(td, f'{pid}.d.json'))
    D = json.load(open(d))
    S = MC.series(D)
    M = None
    if skeleton:
        md, err = qc2.dump_skeleton(path, os.path.join(td, f'{pid}.m.json'))
        M = json.load(open(md)) if md else None
    return [dict(measure(S, M, w, D['fps']), play=pid) for w in windows(play, S, D['fps'])], play


def summarize(rows):
    out = {}
    for k, desc in TRANSITIONS.items():
        R = [r for r in rows if r['transition'] == k]
        if not R:
            out[k] = {'desc': desc, 'n': 0}
            continue
        acc = np.array([r['acc_peak'] for r in R])
        jerk = np.array([r['jerk_peak'] for r in R])
        yaw = np.array([r['yaw_peak'] for r in R])
        o = {'desc': desc, 'n': len(R), 'plays': len({r['play'] for r in R}),
             'acc_median': round(float(np.median(acc)), 1), 'acc_p90': round(float(np.percentile(acc, 90)), 1),
             'acc_max': round(float(acc.max()), 1),
             'share_acc_error': round(float((acc > L['acc_error']).mean()), 2), 'share_acc_warn': round(float((acc > L['acc_warn']).mean()), 2),
             'jerk_median': round(float(np.median(jerk)), 0), 'jerk_p90': round(float(np.percentile(jerk, 90)), 0),
             'yaw_p90': round(float(np.percentile(yaw, 90)), 0),
             'score_median': round(float(np.median([r['score'] for r in R])), 2)}
        sk = [r for r in R if 'foot_slide_peak' in r]
        if sk:
            o['n_skeleton'] = len(sk)
            o['pelvis_acc_p90'] = round(float(np.percentile([r['pelvis_acc_peak'] for r in sk], 90)), 1)
            o['foot_slide_share'] = round(float(np.mean([r['foot_slide_peak'] > L['slide_geom'] for r in sk])), 2)
            o['foot_slide_p90'] = round(float(np.percentile([r['foot_slide_peak'] for r in sk], 90)), 2)
        worst = sorted(R, key=lambda r: -r['acc_peak'])[:3]
        o['worst'] = [f"{r['play']} {r['player']} {r['t_event']}s acc {r['acc_peak']} jerk {r['jerk_peak']}" for r in worst]
        out[k] = o
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--catalog', action='store_true', help='the 23 Lab catalogue plays (tools/lab/play_catalog.py)')
    ap.add_argument('--sample', type=int, default=0, help='plus N other plays (deterministic sample, seed 11)')
    ap.add_argument('--plays', nargs='*', default=[])
    ap.add_argument('--skeleton', action='store_true', help='solve V3.3 bodies for the catalogue plays (12 s each)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    import play_catalog as PC
    cat = [p for v in PC.CONCEPTS.values() for p in v] if a.catalog else []
    ids = list(dict.fromkeys(cat + a.plays))
    if a.sample:
        rest = sorted(f[:-5] for f in os.listdir(PLAYS) if f.endswith('.json') and f[:-5] not in ids)
        random.Random(11).shuffle(rest)
        ids += rest[:a.sample * 2]
    os.makedirs(a.out, exist_ok=True)
    rows, done, failed, extra = [], [], [], 0
    with tempfile.TemporaryDirectory() as td:
        for pid in ids:
            is_cat = pid in cat or pid in a.plays
            if not is_cat and extra >= a.sample:
                continue
            try:
                r, play = inspect_play(pid, a.skeleton and is_cat, td)
            except Exception as e:  # noqa: BLE001 - a play the dump cannot sample is reported, not hidden
                failed.append(f'{pid}: {str(e)[:120]}')
                continue
            rows += r
            done.append(pid)
            extra += 0 if is_cat else 1
            print(f'{pid}: {len(r)} windows', flush=True)
    summ = summarize(rows)
    json.dump({'plays': done, 'failed': failed, 'rows': rows}, open(os.path.join(a.out, 'inspect.json'), 'w'), indent=0)
    json.dump({'plays': done, 'failed': failed, 'limits': {k: L[k] for k in ('acc_warn', 'acc_error', 'jerk_warn', 'yaw_warn', 'slide_geom')},
               'summary': summ}, open(os.path.join(a.out, 'summary.json'), 'w'), indent=1)
    print(json.dumps({k: (v['n'], v.get('acc_p90'), v.get('share_acc_error')) for k, v in summ.items()}))


if __name__ == '__main__':
    main()
