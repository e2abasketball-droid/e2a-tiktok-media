#!/usr/bin/env python3
"""E2A INNOVATION LAB S2 / bbfix - SCREEN_NOT_SET fixer: re-time the screener's approach so he is SET before contact.

    python3 -I tools/lab/motion/screen_set_fix.py spain-d-drop [more ids] --out-dir DIR [--install] [--lead 0.15]
    python3 -I tools/lab/motion/screen_set_fix.py --defects --out-dir DIR      # every play states.py flags SCREEN_NOT_SET

For every states.py SCREEN_NOT_SET finding (screener still moving < 0.15 s before the screen action) the approach run of
that screener (rest-to-rest run, as play.ts splits tracks) is re-timed with tools/lab/motion/feasible.py so it ARRIVES at
feasible.screen_arrival(contact, lead) = contact - lead - 0.05 s. Same path (engine-sampled), only the timing changes:
  1 shift      the run starts earlier by the same amount, eating standing time before it (no speed change)
  2 compress   the run keeps (part of) its start and is faster, feasible under LIMITS (design) or QC_SAFE (qc2-safe)
  3 fly        a run that starts at t = 0 (no standing time) starts already moving ('fly' first waypoint, play.ts
               supported since 2026-11-20): the screener flows into the screen, feasible under QC_SAFE with v0 <= 5 m/s
Never changes ball events, claims, screens/actions, other players, or the path. A run during which the screener is in a
ball event is skipped. Output: NEW play files <id>-ss.json (never overwrites; --install writes them to
template/tactical/plays/ only if the id does not exist). Writes DIR/screen_set_report.json.
"""
import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, HERE)
import feasible as F  # noqa: E402
import states as ST  # noqa: E402

DEFECT_PLAYS = ['spain-a-roll', 'spain-b-pop', 'spain-d-drop', 'spain-e-switch', 'hammer-a-skip', 'hammer-b-rim', 'horns-rp-a-help',
                'horns-rp-b-stay', 'chicago-v3-trail-drive', 'chicago-v3-under-three', 'pistol-a-under', 'pistol-b-over',
                'slip-b-pullup', 'horns-rp-a-help-v2', 'horns-rp-a-help-v3', 'horns-rp-a-help-gf', 'horns-rp-b-stay-v2',
                'horns-rp-b-stay-v3', 'horns-rp-b-stay-gf']   # docs/innovation-lab/animation/MOTION_STATES_DEFENSE.md (19)


def screen_findings(play):
    return [x for x in ST.analyse(play)['findings'] if x['code'] == 'SCREEN_NOT_SET']


def _in_ball_event(play, pid, a, b):
    for e in play.get('ball', []):
        num = lambda v: v if isinstance(v, (int, float)) else None
        t0 = num(e.get('t0')) if 't0' in e else num(e.get('from'))
        t1 = num(e.get('t1')) if 't1' in e else num(e.get('to'))
        who = {e.get('player'), e.get('from') if isinstance(e.get('from'), str) else None, e.get('to') if isinstance(e.get('to'), str) else None}
        if pid in who and t0 is not None and t1 is not None and t0 < b and t1 > a:
            return True
    return False


def _run_path(wp, r):
    E = F.EngineTrack(wp)
    a, b = r['t'][0], r['t'][-1]
    n = max(2, int((b - a) * 200) + 1)
    return F.Path([E.pos(a + (b - a) * i / (n - 1)) for i in range(n)])


def shift_run(wp, r, d):
    """translate the run d s earlier (identical path and speed profile) if the screener only STANDS in [a - d, a]."""
    a, b = r['t'][0], r['t'][-1]
    p0, p1 = (r['x'][0], r['y'][0]), (r['x'][-1], r['y'][-1])
    before = [list(w) for w in wp[:r['i0']]]
    if a - d < wp[0][0] - 1e-9 or not before:
        return None
    at = lambda w, p: abs(w[1] - p[0]) < 1e-6 and abs(w[2] - p[1]) < 1e-6
    late = [w for w in before if w[0] >= a - d - 1e-9]
    if not all(at(w, p0) for w in late):
        return None
    keep = [w for w in before if w[0] < a - d - 1e-9]
    if not keep or not at(keep[-1], p0):
        return None
    run = [[round(w[0] - d, 4)] + list(w[1:]) for w in wp[r['i0']:r['i1'] + 1]]
    after = [list(w) for w in wp[r['i1'] + 1:]]
    if not after or not at(after[0], p1):
        after = [[round(b, 4), round(p1[0], 4), round(p1[1], 4)]] + after
    return keep + run + after


def fly_retime(wp, r, t_arrive, L=F.QC_SAFE, who=''):
    """the run starting at the FIRST waypoint re-timed to [t0, t_arrive] with a flying start (v0 > 0)."""
    path = _run_path(wp, r)
    a = r['t'][0]
    for v0 in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0):
        pl = F.plan_path(path, t_arrive, a, v0=v0, L=L, who=who)
        if pl.feasible:
            break
    if not pl.feasible:
        return None, pl
    p0, p1 = (r['x'][0], r['y'][0]), (r['x'][-1], r['y'][-1])
    keys = [list(k) for k in pl.keys]
    keys[0] = [round(a, 4), round(p0[0], 4), round(p0[1], 4), 'fly']
    keys[-1][1:] = [round(p1[0], 4), round(p1[1], 4)]
    after = [list(w) for w in wp[r['i1'] + 1:]]
    if not after or abs(after[0][1] - p1[0]) > 1e-6 or abs(after[0][2] - p1[1]) > 1e-6:
        after = [[round(r['t'][-1], 4), *keys[-1][1:3]]] + after   # hold the spot until the old arrival time
    return keys + after, pl


def fix_one(wp, t_moving, t_contact, lead, who):
    """-> (new_track, method, plan) or (None, reason, plan)."""
    r = F.run_at(wp, t_moving)
    if r is None:
        return None, 'no run at the last moving sample', None
    a, b = r['t'][0], r['t'][-1]
    ta = F.screen_arrival(t_contact, lead)
    if b <= ta + 1e-6:
        # the run already ends in time (the spline tail is the issue): arrive a bit earlier still
        ta = b - (F.SCREEN_SET_MARGIN + 0.03)
    d = b - ta
    last = None
    sh = shift_run(wp, r, d)
    if sh:
        return sh, f'shift (same path and speed, start/arrive {-d:+.2f} s)', None
    for L, lname in ((F.LIMITS, 'LIMITS'), (F.QC_SAFE, 'QC_SAFE')):
        for frac, mname in ((1.0, 'shift'), (0.75, 'compress'), (0.5, 'compress'), (0.25, 'compress'), (0.0, 'compress')):
            t0 = a - d * frac
            if t0 < -1e-9:
                continue
            try:
                new, pl = F.retime_run(wp, t_moving, t_start=t0, t_arrive=ta, L=L, who=who)
            except ValueError as e:
                last = str(e)
                continue
            if pl.feasible:
                return new, f'{mname} ({lname}, start {t0 - a:+.2f} s, arrive {ta - b:+.2f} s)', pl
            last = pl.explain()
    if abs(a - wp[0][0]) < 1e-9:
        new, pl = fly_retime(wp, r, ta, who=who)
        if new:
            return new, f'fly (QC_SAFE, flying start, arrive {ta - b:+.2f} s)', pl
        last = pl.explain()
    return None, last or 'infeasible', None


def fix_play(play, lead=F.SCREEN_SET_LEAD, max_pass=3):
    P = copy.deepcopy(play)
    log = []
    for _ in range(max_pass):
        fs = screen_findings(P)
        if not fs:
            break
        progressed = False
        for x in fs:
            pid = x['player']
            wp = P['tracks'][pid]
            r = F.run_at(wp, x['t0'])
            if r and _in_ball_event(P, pid, r['t'][0], r['t'][-1]):
                log.append({'player': pid, 'contact': x['t1'], 'ok': False, 'method': 'skipped: screener in a ball event during the approach'})
                continue
            new, method, pl = fix_one(wp, x['t0'], x['t1'], lead, pid)
            if new is None:
                log.append({'player': pid, 'contact': x['t1'], 'ok': False, 'method': method})
                continue
            P['tracks'][pid] = new
            progressed = True
            row = {'player': pid, 'contact': x['t1'], 'ok': True, 'method': method}
            if pl is not None:
                row.update(peak_acc=round(pl.stats.get('peak_acc', 0), 2), v_peak=round(pl.stats.get('v_peak', 0), 2))
            log.append(row)
        if not progressed:
            break
    return P, log


def validate(play_path, work):
    """states, lint_play, qc2 (--no-skeleton, engine dump), test-play.mts, run_ball_suite on one play file."""
    import subprocess
    sys.path[:0] = [os.path.join(REPO, 'tools', 'lab', 'playbook'), os.path.join(REPO, 'tools', 'playbook')]
    import board_to_play as b2p  # noqa: E402
    play = json.load(open(play_path))
    pid = play['id']
    st = ST.analyse(play)
    r_l = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'lint_play.py'), play_path, '-q'], capture_output=True, text=True)
    lint_err = sum(1 for ln in r_l.stdout.splitlines() if ln.strip().startswith('ERROR'))
    dump = os.path.join(work, pid + '.dump60.json')
    b2p.dump_frames(play_path, dump)
    qdir = os.path.join(work, 'qc2_' + pid)
    r_q = subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'lab', 'qc', 'qc2.py'), '--play', play_path, '--dump', dump,
                          '--no-skeleton', '--out', qdir], capture_output=True, text=True)
    try:
        qerr = json.load(open(os.path.join(qdir, 'qc2.json')))['counts'].get('ERROR')
    except Exception:
        qerr = None
    tp = b2p.test_play(play_path)
    bs = b2p.ball_suite(play_path, os.path.join(work, pid + '.suite.md'))
    os.remove(dump)
    return {'states_err': st['errors'], 'states_warn': st['warns'], 'screen_not_set': st['counts']['SCREEN_NOT_SET'],
            'lint_rc': r_l.returncode, 'lint_err': lint_err, 'qc2_rc': r_q.returncode, 'qc2_err': qerr,
            'test_play': tp['summary'], 'test_play_rc': tp['rc'], 'test_play_fails': tp['fails'][:3], 'ball_suite': bs['row'], 'ball_suite_rc': bs['rc']}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('plays', nargs='*')
    ap.add_argument('--defects', action='store_true', help='the 19 plays of MOTION_STATES_DEFENSE.md')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--install', action='store_true')
    ap.add_argument('--lead', type=float, default=F.SCREEN_SET_LEAD)
    ap.add_argument('--validate', action='store_true', help='states, lint_play, qc2, test-play, ball suite before/after (node)')
    a = ap.parse_args(argv)
    ids = (DEFECT_PLAYS if a.defects else []) + a.plays
    os.makedirs(a.out_dir, exist_ok=True)
    rep = {}
    for pid in ids:
        play = json.load(open(ST.resolve(pid)))
        before = screen_findings(play)
        P, log = fix_play(play, a.lead)
        after = screen_findings(P)
        new_id = play['id'] + '-ss'
        P['id'] = new_id
        note = (f'bbfix S2 screen_set_fix: screener approach re-timed (set >= {a.lead} s before contact; '
                f'ball events, claims, paths unchanged) from {play["id"]}')
        if isinstance(P.get('notes'), list):
            P['notes'] = P['notes'] + [note]
        else:
            P['notes'] = ((P.get('notes') or '') + ' | ' + note).strip(' |')
        out = os.path.join(a.out_dir, new_id + '.json')
        json.dump(P, open(out, 'w'), indent=1)
        row = {'src': play['id'], 'new_id': new_id, 'path': out, 'screen_not_set_before': len(before), 'screen_not_set_after': len(after),
               'fixes': log}
        if a.install and not after:
            dst = os.path.join(PLAYS, new_id + '.json')
            if os.path.exists(dst):
                row['installed'] = 'exists (not overwritten)'
            else:
                json.dump(P, open(dst, 'w'), indent=1)
                row['installed'] = os.path.relpath(dst, REPO)
        if a.validate:
            row['before'] = validate(ST.resolve(pid), a.out_dir)
            row['after'] = validate(out, a.out_dir)
        rep[pid] = row
        json.dump(rep, open(os.path.join(a.out_dir, 'screen_set_report.json'), 'w'), indent=1)
        print(f"{pid:26s} SCREEN_NOT_SET {len(before)} -> {len(after)}  " + '; '.join(f"{f['player']} {f['method']}" for f in log))
    json.dump(rep, open(os.path.join(a.out_dir, 'screen_set_report.json'), 'w'), indent=1)
    return 0 if all(r['screen_not_set_after'] == 0 for r in rep.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
