#!/usr/bin/env python3
"""E2A Innovation Lab, Project 09 (Playbook to Video): board export (e2a.playbook/v1) -> canonical engine play(s) + gates.

    python3 -I tools/lab/playbook/board_to_play.py <board.playbook.json> --out-dir /tmp/out [--install] [--report r.json]

Steps per branch (every branch of the board = one engine play, format of template/tactical/plays/*.json):
  1. schema + semantic validation (tools/playbook/schema.py, Learn playbook engine, vendored unchanged)
  2. compile (tools/playbook/compiler.py compile_branch) and re-id to `lab-board-<slug>-<branch>`; by default mirror x
     (VIEW MATCH): the board draws +x to the right with the basket at the top, but the 3D camera (yaw 0, basket at the
     top, camera3d.ts) shows engine +x on the LEFT, so an unmirrored export renders as the mirror image of the drawing.
     --engine-frame keeps the raw engine x (e.g. for Learn plays authored in the engine frame).
  3. structural checks (pure Python): track times strictly increasing and covering [0, duration], every player has a
     track, ball events in time order with no gaps/overlaps, ball-owner continuity (a pass/hand-off starts from the
     current holder and the receiver holds next), marks inside the play
  4. engine frame dump (template/scripts/dump-play-frames.mts, 60 Hz) -> HUMAN LIMITS on the sampled motion:
     speed and acceleration per player (board trajectories are not human motion; the v33 locomotion handles gait,
     but an impossible path must be flagged BEFORE any render)
  5. engine validators: template/scripts/test-play.mts (generic physics + claims) and tools/lab/run_ball_suite.py
     --plays <file> (base tools/e2a_ball_control.py + Lab extension rules; exits 1 on failure)
Exit code 0 only if every branch passes 1-5 (human-limit WARN does not fail; FAIL does).
--install copies each passing play to template/tactical/plays/<id>.json and refuses to overwrite an existing file.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS_DIR = os.path.join(TEMPLATE, 'tactical', 'plays')
sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))

from schema import validate_playbook  # noqa: E402
from compiler import compile_branch, PlaybookError  # noqa: E402

ID_PREFIX = 'lab-board-'
# Limits on the ENGINE-sampled motion (60 Hz dump; m/s, m/s^2, 0.2 s window).
# Speed: physiological (elite sprint ~9-10 m/s over 30 m+; half-court moves rarely > ~7 m/s).
# Acceleration: physiologically a player sustains ~4-8 m/s^2, but the engine's rest-to-rest smoothstep legs (compiler cap
# 6L/T^2 <= 14) already exceed that in EVERY approved play: baseline of 40 random library plays (2026-12-20) =
# tangential median 11.5 / p90 14.3 / max 16.9, total (incl. direction change) median 12.2 / p90 16.9 / max 20.1.
# So acceleration is gated RELATIVE to the approved library (WARN > p90, FAIL > max), and the physiological reference is
# reported separately (`acc_human_ref`) as a known engine-wide limitation, not a board failure.
LIMITS = {'speed_warn': 7.0, 'speed_fail': 9.0, 'tang_warn': 14.3, 'tang_fail': 17.0, 'acc_warn': 17.0, 'acc_fail': 20.5,
          'acc_window_s': 0.2, 'acc_human_ref': 8.0}
BALL_HOLD = ('hold', 'dribble')
BALL_TRANSFER = ('pass', 'handoff')
BALL_END = ('shot', 'layup', 'dunk', 'floater')


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', (s or 'play').lower()).strip('-')[:40] or 'play'


def mirror_x(play):
    """Negate x of every track point (court is symmetric: validators are unaffected; ids/faces stay)."""
    for pid, tr in play['tracks'].items():
        play['tracks'][pid] = [[p[0], round(-p[1], 6) if p[1] else 0.0] + list(p[2:]) for p in tr]
    for s in play.get('screens') or []:
        for k in ('x', 'pos', 'spot'):
            if isinstance(s.get(k), (int, float)):
                s[k] = -s[k]
            elif isinstance(s.get(k), list) and s[k]:
                s[k] = [-s[k][0]] + list(s[k][1:])
    play['mirrored_x'] = True
    return play


def lab_id(pb, branch):
    base = pb['id'][len('court-'):] if pb['id'].startswith('court-') else pb['id']
    base = base[len(ID_PREFIX):] if base.startswith(ID_PREFIX) else base
    return f"{ID_PREFIX}{slug(base)}-{slug(branch['id'])}"


# ---------------------------------------------------------------- 3. structural checks (pure, unit-tested)
def check_tracks(play):
    errs = []
    dur = play['duration']
    ids = [p['id'] for p in play['players']]
    for pid in ids:
        tr = play['tracks'].get(pid)
        if not tr:
            errs.append(f'{pid}: no track')
            continue
        ts = [p[0] for p in tr]
        if abs(ts[0]) > 1e-9:
            errs.append(f'{pid}: track starts at {ts[0]} (must be 0)')
        for a, b in zip(ts, ts[1:]):
            if not b > a:
                errs.append(f'{pid}: track time not strictly increasing ({a} -> {b})')
                break
        if ts[-1] < dur - 1e-6:
            errs.append(f'{pid}: track ends at {ts[-1]} < duration {dur}')
    for k, v in (play.get('marks') or {}).items():
        if not (-1e-9 <= v <= dur + 1e-6):
            errs.append(f'mark {k}={v} outside [0, {dur}]')
    return errs


def _span(e):
    if e['type'] in BALL_HOLD:
        return e['from'], e['to']
    return e['t0'], e['t1']


def check_ball(play):
    """Ball events in time order, contiguous, and owner continuity."""
    errs = []
    ev = play.get('ball') or []
    if not ev:
        return ['no ball events']
    team = {p['id']: p['team'] for p in play['players']}
    holder, t_end = None, 0.0
    for i, e in enumerate(ev):
        a, b = _span(e)
        if b < a - 1e-9:
            errs.append(f'ball[{i}] {e["type"]}: ends before it starts ({a} > {b})')
        if abs(a - t_end) > 1e-3:
            errs.append(f'ball[{i}] {e["type"]}: starts at {a}, previous event ends at {t_end} ({"gap" if a > t_end else "overlap"})')
        src = e.get('player') if e['type'] in BALL_HOLD + BALL_END else e.get('from')
        if src not in team:
            errs.append(f'ball[{i}] {e["type"]}: unknown player {src}')
        elif team[src] != 'O':
            errs.append(f'ball[{i}] {e["type"]}: {src} is not on offence')
        if holder is not None and src != holder:
            errs.append(f'ball[{i}] {e["type"]}: starts with {src} but the ball is with {holder}')
        if e['type'] in BALL_TRANSFER:
            if e.get('to') not in team or team.get(e.get('to')) != 'O':
                errs.append(f'ball[{i}] {e["type"]}: receiver {e.get("to")} is not an offensive player')
            holder = e.get('to')
        elif e['type'] in BALL_END:
            holder = None   # ball leaves the players (shot); nothing may follow except a rebound/hold by anyone
        else:
            holder = src
        t_end = b
        if e['type'] in BALL_END and i != len(ev) - 1:
            nxt = ev[i + 1]
            if nxt['type'] not in ('rebound', 'hold'):
                errs.append(f'ball[{i + 1}]: {nxt["type"]} after a shot')
    if t_end > play['duration'] + 1e-6:
        errs.append(f'ball ends at {t_end} after the play ({play["duration"]})')
    return errs


# ---------------------------------------------------------------- 4. human limits on the engine dump
def human_limits(dump, limits=LIMITS):
    """Per player: peak speed (engine vx, vy), peak tangential acceleration (change of speed) and peak total acceleration
    (change of the velocity vector, includes direction changes), finite differences over a short window."""
    frames = dump['frames']
    fps = dump.get('fps') or round(1 / (frames[1]['t'] - frames[0]['t']))
    w = max(1, int(round(limits['acc_window_s'] * fps)))
    out = {}
    for pid in frames[0]['P']:
        vs = [(f['P'][pid][2], f['P'][pid][3]) for f in frames]
        sp = [math.hypot(*v) for v in vs]
        n = len(vs) - w
        tang = [abs(sp[i + w] - sp[i]) * fps / w for i in range(n)] or [0.0]
        tot = [math.hypot(vs[i + w][0] - vs[i][0], vs[i + w][1] - vs[i][1]) * fps / w for i in range(n)] or [0.0]
        i_s = max(range(len(sp)), key=sp.__getitem__)
        i_t = max(range(len(tang)), key=tang.__getitem__)
        i_a = max(range(len(tot)), key=tot.__getitem__)
        ps, pt, pa = sp[i_s], tang[i_t], tot[i_a]
        level = 'FAIL' if ps > limits['speed_fail'] or pt > limits['tang_fail'] or pa > limits['acc_fail'] else (
            'WARN' if ps > limits['speed_warn'] or pt > limits['tang_warn'] or pa > limits['acc_warn'] else 'OK')
        out[pid] = {'peak_speed': round(ps, 2), 't_speed': frames[i_s]['t'], 'peak_tang_acc': round(pt, 2),
                    't_tang': frames[i_t]['t'], 'peak_acc': round(pa, 2), 't_acc': frames[i_a]['t'],
                    'above_human_acc_ref': pt > limits['acc_human_ref'], 'level': level}
    return out


# ---------------------------------------------------------------- 5. engine
def _node(args):
    return subprocess.run(['node', '--experimental-strip-types'] + args, cwd=TEMPLATE, capture_output=True, text=True)


def dump_frames(play_path, out_path, hz=60):
    r = _node(['scripts/dump-play-frames.mts', play_path, out_path, str(hz)])
    if r.returncode or not os.path.exists(out_path):
        raise RuntimeError('dump failed: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
    return json.load(open(out_path))


def test_play(play_path):
    r = _node(['scripts/test-play.mts', play_path])
    lines = (r.stdout or '').splitlines()
    fails = [l for l in lines if l.startswith('FAIL')]
    summary = next((l for l in reversed(lines) if 'checks passed' in l or 'FAILED' in l.upper()), '')
    return {'rc': r.returncode, 'fails': fails, 'summary': summary.strip()}


def ball_suite(play_path, out_md):
    r = subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'lab', 'run_ball_suite.py'), '--plays', play_path,
                        '--out', out_md], capture_output=True, text=True)
    row = next((l for l in r.stdout.splitlines() if l.startswith('| ') and os.path.basename(play_path)[:-5] in l), '')
    return {'rc': r.returncode, 'row': row}


# ---------------------------------------------------------------- driver
def convert(pb, out_dir, run_engine=True, install=False, view_match=True):
    report = {'playbook': pb.get('id'), 'schema_errors': [], 'branches': [], 'ok': True}
    errs = validate_playbook(pb)
    if errs:
        report['schema_errors'] = errs
        report['ok'] = False
        return report
    os.makedirs(out_dir, exist_ok=True)
    for b in pb['branches']:
        r = {'branch': b['id']}
        try:
            play = compile_branch(pb, b['id'])
        except PlaybookError as e:
            r.update(ok=False, compile_error=str(e))
            report['branches'].append(r); report['ok'] = False
            continue
        play['id'] = lab_id(pb, b)
        if view_match:
            mirror_x(play)
        play['source'] = 'E2A Innovation Lab Playbook Board export (interactive/playbook), converted by tools/lab/playbook/board_to_play.py'
        play['notes'] = list(play.get('notes') or []) + ['Board trajectories: v33 locomotion supplies the gait; REVIEW_REQUIRED (coach).']
        path = os.path.join(out_dir, play['id'] + '.json')
        json.dump(play, open(path, 'w'), indent=1)
        r.update(id=play['id'], path=path, duration=play['duration'],
                 structure_errors=check_tracks(play) + check_ball(play))
        ok = not r['structure_errors']
        if run_engine:
            with tempfile.TemporaryDirectory() as td:
                try:
                    dump = dump_frames(path, os.path.join(td, 'd.json'))
                    hl = human_limits(dump)
                    r['human_limits'] = hl
                    r['human_fail'] = sorted(k for k, v in hl.items() if v['level'] == 'FAIL')
                    r['human_warn'] = sorted(k for k, v in hl.items() if v['level'] == 'WARN')
                    ok &= not r['human_fail']
                except RuntimeError as e:
                    r['dump_error'] = str(e); ok = False
                r['test_play'] = test_play(path)
                r['ball_suite'] = ball_suite(path, os.path.join(out_dir, play['id'] + '.suite.md'))
                ok &= r['test_play']['rc'] == 0 and r['ball_suite']['rc'] == 0
        r['ok'] = bool(ok)
        if install and ok:
            dst = os.path.join(PLAYS_DIR, play['id'] + '.json')
            if os.path.exists(dst):
                r['install'] = f'REFUSED: {dst} exists (never overwrite a play)'
            else:
                shutil.copyfile(path, dst); r['install'] = dst
        report['branches'].append(r)
        report['ok'] &= r['ok']
    return report


def print_report(rep):
    print(f"board {rep['playbook']}: {'PASS' if rep['ok'] else 'FAIL'}")
    for e in rep['schema_errors']:
        print('  schema:', e)
    for r in rep['branches']:
        print(f"  [{r['branch']}] {r.get('id', '?')}: {'PASS' if r['ok'] else 'FAIL'}")
        for k in ('compile_error', 'dump_error', 'install'):
            if r.get(k):
                print(f'    {k}: {r[k]}')
        for e in r.get('structure_errors', []):
            print('    structure:', e)
        if 'human_limits' in r:
            top = max(r['human_limits'].items(), key=lambda kv: kv[1]['peak_speed'])
            topa = max(r['human_limits'].items(), key=lambda kv: kv[1]['peak_acc'])
            topt = max(r['human_limits'].items(), key=lambda kv: kv[1]['peak_tang_acc'])
            print(f"    human limits: peak speed {top[1]['peak_speed']} m/s ({top[0]}), peak tangential acc "
                  f"{topt[1]['peak_tang_acc']} m/s^2 ({topt[0]}), peak total acc {topa[1]['peak_acc']} m/s^2 ({topa[0]}); "
                  f"FAIL {r['human_fail'] or '-'} WARN {r['human_warn'] or '-'}")
        if 'test_play' in r:
            print(f"    test-play.mts rc={r['test_play']['rc']} {r['test_play']['summary']}")
            for f in r['test_play']['fails'][:8]:
                print('      ' + f)
        if 'ball_suite' in r:
            print(f"    run_ball_suite rc={r['ball_suite']['rc']} {r['ball_suite']['row']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('board'); ap.add_argument('--out-dir', required=True)
    ap.add_argument('--report'); ap.add_argument('--install', action='store_true')
    ap.add_argument('--engine-frame', action='store_true', help='do not mirror x (raw engine frame, see step 2)')
    ap.add_argument('--no-engine', action='store_true', help='schema + compile + structural checks only')
    a = ap.parse_args(argv)
    rep = convert(json.load(open(a.board)), a.out_dir, run_engine=not a.no_engine, install=a.install, view_match=not a.engine_frame)
    print_report(rep)
    if a.report:
        txt = json.dumps(rep, indent=1).replace(REPO + os.sep, '')   # repo-relative paths in the saved report
        open(a.report, 'w').write(txt + '\n')
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
