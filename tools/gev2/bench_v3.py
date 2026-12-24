#!/usr/bin/env python3
"""E2A Graphics Engine V3.0: one table of motion / hand / ball figures for a folder of baked plays, so that V2.1 and every V3 candidate are
measured with the same judges (motion/slide.py, motion/behaviour.py, ball/validate.py). No render, no lock.

    python3 tools/gev2/bench_v3.py /tmp/gev2/base [--plays gev2-iso,gev2-spain-dunk,gev2-rotation] [--json out.json]
    python3 tools/gev2/bench_v3.py /tmp/gev2/base /tmp/gev2/cand          # two folders: before | after | change

The figures are the ones the V2.1 status names as open (STATUS_V21.md §2, §3): planted-foot drift, palm slide after a catch, hops without a
foot on the floor, ball errors, overlapping bodies, frozen men. Lower is better for every row except `contest_hand` and `stances`."""
import argparse, json, os, pathlib, subprocess, sys, tempfile

R = pathlib.Path(__file__).resolve().parents[2]
PLAYS = R / 'template' / 'tactical' / 'plays'
PY = [sys.executable, '-W', 'ignore']
DEFAULT = ['gev2-iso', 'gev2-spain-dunk', 'gev2-rotation']
ROWS = ['drift_max_cm', 'plant_speed', 'palm_ball_p90', 'slides2', 'slides4', 'pops', 'bone_pops', 'frozen_s', 'feet_cross', 'shins_cross',
        'limit_frames', 'pen_frames', 'float_frames', 'hops', 'air_max_s', 'alerts', 'overlap_frames', 'ball_errors', 'ball_warnings', 'wrist_jerk',
        'clone_share', 'in_step', 'contest_hand_min', 'skims', 'whips']


def judge(tool, f, *more):
    out = tempfile.mktemp(suffix='.json')
    p = subprocess.run(PY + [str(R / 'tools/gev2' / tool), str(f), '--json', out, *more], capture_output=True, text=True,
                       env={**os.environ, 'OMP_NUM_THREADS': '1'})
    if not os.path.exists(out):
        raise SystemExit(f'{tool} failed on {f}:\n{p.stderr[-2000:]}')
    d = json.loads(pathlib.Path(out).read_text())
    os.remove(out)
    return d


def one(f, pid):
    s = judge('motion/slide.py', f)[0]['total']
    h = judge('motion/behaviour.py', f)
    h = h[0] if isinstance(h, list) else h
    play = next((p for p in (pathlib.Path(f).parent / 'plays' / f'{pid}.json', PLAYS / f'{pid}.json') if p.exists()), PLAYS / f'{pid}.json')      # bodies of a play that was generated again bring it along in <folder>/plays
    b = judge('ball/validate.py', f, *(['--play', str(play)] if play.exists() else []))
    swing = [e['kind'] for e in next(iter(judge('motion/swing.py', f).values()))]
    air = h.get('air', [])
    return {'drift_max_cm': round(100 * s['drift_max'], 2), 'plant_speed': round(s['plant_speed'], 4), 'palm_ball_p90': round(s['palm_ball_p90'], 3),
            **{k: s[k] for k in ('slides2', 'slides4', 'pops', 'bone_pops', 'frozen_s', 'feet_cross', 'shins_cross', 'limit_frames', 'pen_frames', 'float_frames')},
            'hops': sum(1 for a in air if a.get('bad') == 'hops'), 'air_max_s': max([a['seconds'] for a in air] or [0]),
            'alerts': len(h.get('alerts', [])), 'overlap_frames': h.get('overlap_frames', 0), 'ball_errors': b['errors'], 'ball_warnings': b['warnings'],
            'wrist_jerk': round(s['wrist_jerk'], 1), 'clone_share': round(s['clone_share'], 3), 'in_step': round(s['in_step'], 3),
            'contest_hand_min': min([c['hand'] for c in h.get('contests', [])] or [None], key=lambda x: 9 if x is None else x),
            'skims': swing.count('skim'), 'whips': swing.count('whip'), 'alert_text': h.get('alerts', [])}


def folder(d, plays):
    out = {}
    for pid in plays:
        f = pathlib.Path(d) / f'{pid}.anim.json'
        if f.exists():
            out[pid] = one(f, pid)
    return out


def total(t):
    T = {}
    for r in t.values():
        for k in ROWS:
            v = r.get(k)
            if v is None:
                continue
            if k in ('drift_max_cm', 'plant_speed', 'palm_ball_p90', 'air_max_s', 'wrist_jerk', 'clone_share', 'in_step'):
                T[k] = max(T.get(k, v), v)
            elif k == 'contest_hand_min':
                T[k] = min(T.get(k, v), v)
            else:
                T[k] = round(T.get(k, 0) + v, 2)
    return T


def main():
    a = argparse.ArgumentParser()
    a.add_argument('dirs', nargs='+')
    a.add_argument('--plays', default=','.join(DEFAULT))
    a.add_argument('--json')
    o = a.parse_args()
    plays = o.plays.split(',')
    res = {d: folder(d, plays) for d in o.dirs}
    tots = {d: total(v) for d, v in res.items()}
    head = ['figure'] + [pathlib.Path(d).name for d in o.dirs] + (['change'] if len(o.dirs) == 2 else [])
    print(' | '.join(head))
    for k in ROWS:
        vals = [tots[d].get(k) for d in o.dirs]
        row = [k] + ['-' if v is None else str(v) for v in vals]
        if len(vals) == 2 and None not in vals:
            row.append('%+.3g' % (vals[1] - vals[0]))
        print(' | '.join(row))
    for d in o.dirs:
        for pid, r in res[d].items():
            for t in r['alert_text']:
                print(f'  {pathlib.Path(d).name} {pid}: {t}')
    if o.json:
        pathlib.Path(o.json).write_text(json.dumps({'plays': res, 'total': tots}, indent=1))


if __name__ == '__main__':
    main()
