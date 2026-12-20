#!/usr/bin/env python3
"""E2A Learn VIZ-LAB real-engine before/after jobs (V004). Builds props COPIES (never touches a master's props) through
the teach_overlays CLI (`--replace`: the shot's own overlays except markers/screens are dropped, so the "after" shows the
experiment alone) and a jobs.json for learn/tools/stills_multi.mts. "before" = the master's current props at the same
master second.

    python3 template/learn/lib/viz_stills.py <props_dir> <work_dir>        # writes <work_dir>/props/*.json + jobs.json
    cd template && flock /tmp/e2a_render.lock env PUBLIC_DIR=... npx tsx learn/tools/stills_multi.mts <work_dir>/jobs_N.json
"""
import copy, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from teach_overlays import camera_yaw, shot_time  # noqa: E402

# (name, episode, shot id, preset, roles, play time of the still)
JOBS = [
    ('spacing_heatmap', '020', '02-start', 'spacing_heatmap', {'t': 2.3}, 2.3),
    ('passing_lanes', '020', '10-ex4', 'passing_lanes', {'t': 5.6, 'passer': 'O3'}, 5.6),
    ('driving_lanes', '020', '05-ex2', 'driving_lanes', {'t': 3.3, 'driver': 'O3'}, 3.3),
    ('pnr_coverage', '004', '03-hedge', 'pnr_coverage', {'handler': 'O1', 'screener': 'O5', 't_screen': 2.05}, 3.0),
    ('defensive_attention', '020', '02-start', 'defensive_attention', {'t': 2.0}, 2.0),
    ('screen_angle', '004', '02-drop', 'screen_angle', {'screener': 'O5', 'user': 'O1', 't0': 1.4, 't1': 3.2}, 3.15),
    ('court_occupancy', '020', '11-ex5', 'court_occupancy', {'t0': 3.52, 't1': 9.6}, 9.5),
    ('help_defense', '020', '09-help', 'help_defense', {'t': 4.6, 'driver': 'O3'}, 4.6),
    ('numerical_advantage', '004', '05-short', 'numerical_advantage', {'t': 3.1, 'r': 'none', 'exclude': 'O1,X1,X5'}, 3.1),
    ('transition_advantage', '038', '11-p2-live', 'transition_advantage', {'t': 1.2}, 1.2),
]


def shot_of(props, sid):
    return next(s for s in props['episode']['shots'] if s['id'] == sid)


def master_t(shot, pt):
    return round(shot['at'] + shot_time(shot, pt), 3)


def build(props_dir, work):
    os.makedirs(os.path.join(work, 'props'), exist_ok=True)
    jobs = []
    for name, ep, sid, preset, roles, pt in JOBS:
        src = os.path.join(props_dir, f'{ep}.json')
        out = os.path.join(work, 'props', f'{ep}_{name}.json')
        args = [sys.executable, os.path.join(HERE, 'teach_overlays.py'), src, sid, preset]
        args += [f'{k}={v}' for k, v in roles.items()] + ['--out', out, '--replace']
        r = subprocess.run(args, capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[0] if r.stdout else r.stderr)
        if r.returncode:
            raise SystemExit(r.stdout + r.stderr)
        T = master_t(shot_of(json.load(open(src)), sid), pt)
        jobs += [{'props': src, 't': T, 'out': os.path.join(work, 'stills', f'{name}_before.jpg')},
                 {'props': out, 't': T, 'out': os.path.join(work, 'stills', f'{name}_after.jpg')}]
    # closeout label (E2AL-020 05-ex2): master (label off) / label on with the historical yaw 90 / label on + labelYaw
    src = os.path.join(props_dir, '020.json')
    P = json.load(open(src))
    sh = shot_of(P, '05-ex2')
    T = master_t(sh, 3.4)
    for tag, extra in (('yaw90', {'label': True}), ('labelyaw', {'label': True, 'labelYaw': round(camera_yaw(sh, shot_time(sh, 3.4)), 1)})):
        Q = copy.deepcopy(P)
        for o in shot_of(Q, '05-ex2')['ov3']:
            if o['type'] == 'closeout':
                o.update(extra)
        p = os.path.join(work, 'props', f'020_closeout_{tag}.json')
        json.dump(Q, open(p, 'w'))
        jobs.append({'props': p, 't': T, 'out': os.path.join(work, 'stills', f'closeout_{tag}.jpg')})
    jobs.insert(len(jobs) - 2, {'props': src, 't': T, 'out': os.path.join(work, 'stills', 'closeout_master.jpg')})
    # render lock: a master that already shows the label (020 04-ex1, label true, no labelYaw) must be pixel-identical
    T2 = master_t(shot_of(P, '04-ex1'), 3.3)
    lock = [{'props': src, 't': T2, 'out': os.path.join(work, 'stills', 'lock_020_04-ex1_branch.jpg')}]
    for i in range(0, len(jobs), 8):
        json.dump(jobs[i:i + 8], open(os.path.join(work, f'jobs_{i // 8}.json'), 'w'), indent=1)
    json.dump(lock, open(os.path.join(work, 'jobs_lock.json'), 'w'), indent=1)
    json.dump(jobs, open(os.path.join(work, 'jobs.json'), 'w'), indent=1)
    print(len(jobs), 'jobs ->', work)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
