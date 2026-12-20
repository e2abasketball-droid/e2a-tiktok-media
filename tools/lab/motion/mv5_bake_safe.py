#!/usr/bin/env python3
"""E2A Innovation Lab - Motion Constraints V5, body-checked bake (2026-12-20). OPT-IN, writes a NEW play only.

bake.mts enforces the limits on the body CENTRES and keeps centres apart; but a re-timed run can still change how a
SOLVED V3.3 body is turned / leans (e.g. a defender whose stance faces the ball handler) and make two trunks intersect
at a screen. This loop bakes, solves the bodies (qc2.dump_skeleton = the render's code path), and for every NEW
body-level ERROR (trunk interpenetration, centre overlap, ball validators) sends every re-timed run active within
+-0.6 s of it back to its authored timing (bake.mts --revert), up to 4 rounds. Before the first revert it tries the
rig yaw cap off (--no-yaw) and keeps that when it removes errors.

  python3 -I tools/lab/motion/mv5_bake_safe.py --play horns-rp-a-help --out /tmp/x/horns-rp-a-help--mv5.json [--report r.json]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
sys.path[:0] = [os.path.join(LAB, 'qc'), LAB]
import motion_checks as MC  # noqa: E402
import qc2  # noqa: E402

WIN = 0.6


def bake(src, dst, rep, revert, yaw=True):
    arg = ','.join(f'{p}:{t}' for p, ts in revert.items() for t in ts)
    cmd = ['node', '--experimental-strip-types', '--no-warnings', 'src/lab/motion/bake.mts', src, dst, '--report', rep]
    if arg:
        cmd += ['--revert', arg]
    if not yaw:
        cmd += ['--no-yaw']
    p = subprocess.run(cmd, cwd=TEMPLATE, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-800:])
    return json.load(open(rep))


def body_errors(path, td, tag):
    d = qc2.dump_play(path, os.path.join(td, f'{tag}.d.json'))
    D = json.load(open(d))
    out = [x for x in MC.bodies(D) if x['cls'] == 'ERROR']
    ball, _ = qc2.existing_ball(path, d)
    out += [dict(x, player=x.get('player') or '', t0=x.get('t0', 0), t1=x.get('t1', 0)) for x in ball if x['cls'] == 'ERROR']
    md, _ = qc2.dump_skeleton(path, os.path.join(td, f'{tag}.m.json'))
    if md:
        out += [x for x in MC.feet(json.load(open(md))) if x['cls'] == 'ERROR' and x['check'] in ('TRUNK_INTERPENETRATION', 'PELVIS_JUMP', 'PELVIS_DRIFT')]
    return out


def is_new(x, before):
    return not any(b['check'] == x['check'] and b.get('player') == x.get('player') and b['t0'] <= x['t1'] + 0.2 and x['t0'] <= b['t1'] + 0.2 for b in before)


def safe_bake(src, dst, rep_path, rounds=4, log=print):
    revert = {}
    yaw = True
    with tempfile.TemporaryDirectory() as td:
        before = body_errors(src, td, 'b')
        for r in range(rounds + 1):
            rep = bake(src, dst, rep_path, revert, yaw)
            new = [x for x in body_errors(dst, td, f'a{r}') if is_new(x, before)]
            if new and yaw and r == 0:
                # first try the rig.ts yaw cap off (the legacy heading also steers some V3.3 trunk turns at screens)
                rep2 = bake(src, dst, rep_path, revert, False)
                new2 = [x for x in body_errors(dst, td, 'ny') if is_new(x, before)]
                if len(new2) < len(new):
                    yaw, rep, new = False, rep2, new2
                    log('yaw cap off')
                else:
                    rep = bake(src, dst, rep_path, revert, yaw)
            if not new or r == rounds:
                break
            added = 0
            for x in new:
                ids = set(str(x.get('player', '')).split('+'))
                cands = [u for u in rep['runs'] if u['len'] > 0 and 'fallback-authored' not in u['rules']
                         and u['nt0'] <= x['t1'] + WIN and u['nt1'] >= x['t0'] - WIN]
                # the players named in the error first; if none of theirs was re-timed, every run active around it
                mine = [u for u in cands if u['player'] in ids] or cands
                for u in mine:
                    if u['t0'] not in revert.setdefault(u['player'], []):
                        revert[u['player']].append(u['t0'])
                        added += 1
            log(f'round {r}: {len(new)} new body errors -> {added} runs back to authored timing')
            if not added:
                break
    rep['safe'] = {'reverted': revert, 'yaw': json.load(open(dst))['motionV5']['yaw'], 'new_body_errors_left': [f"{x['check']} {x.get('player')} {x['t0']:.2f}" for x in new]}
    json.dump(rep, open(rep_path, 'w'), indent=1)
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--out', required=True); ap.add_argument('--report')
    a = ap.parse_args()
    src = qc2.resolve_play(a.play)
    if os.path.abspath(a.out).startswith(os.path.join(TEMPLATE, 'tactical', 'plays')):
        raise SystemExit('refusing to write into template/tactical/plays/')
    rep = safe_bake(src, a.out, a.report or a.out.replace('.json', '.report.json'))
    print(json.dumps({'changed': rep['changed'], 'kept': rep['kept'], 'maxEventDev': rep['maxEventDev'], **rep['safe']}))


if __name__ == '__main__':
    main()
