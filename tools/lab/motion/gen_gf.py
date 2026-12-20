#!/usr/bin/env python3
"""E2A INNOVATION LAB - run play generators with the opt-in go_feasible flag (Wave E, genrules, 2026-12-20).

Runs an existing generator script in a sandbox: every file the script opens for WRITING inside the repo is redirected to
a scratch dir (nothing committed is touched). Then either
  --check   flag OFF: diff every play the script wrote against the committed template/tactical/plays/<id>.json
            (proves the flag-off output is byte-identical), or
  --gf      flag ON (E2A_GO_FEASIBLE=1): the generators write <id>-gf; the plays named with --keep are copied to
            template/tactical/plays/<id>-gf.json (new ids only; an existing approved id is never written).

  python3 -I tools/lab/motion/gen_gf.py --check template/learn/episodes/E2AL-005/plays.py
  python3 -I tools/lab/motion/gen_gf.py --gf template/learn/episodes/E2AL-005/plays.py --keep e2al5-broken-good
  python3 -I tools/lab/motion/gen_gf.py --gf template/tactical/specs/_gen-horns-roll-pop.py --keep horns-rp-a-help horns-rp-b-stay
"""
import argparse
import builtins
import filecmp
import json
import os
import runpy
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
FLAG = 'E2A_GO_FEASIBLE'


def sandbox_run(script, out_dir, flag):
    """run `script` as __main__ with repo writes redirected into out_dir. -> {original path: sandbox path}"""
    script = os.path.abspath(script)
    real_open = builtins.open
    written = {}

    def guarded(file, mode='r', *a, **kw):
        if isinstance(file, (str, bytes, os.PathLike)) and any(c in mode for c in 'wax+'):
            p = os.path.abspath(os.fsdecode(file))
            if p.startswith(REPO + os.sep):
                q = os.path.join(out_dir, os.path.relpath(p, REPO))
                os.makedirs(os.path.dirname(q), exist_ok=True)
                written[p] = q
                file = q
        return real_open(file, mode, *a, **kw)
    old_env, old_argv, old_path = os.environ.get(FLAG), sys.argv[:], sys.path[:]
    os.environ[FLAG] = '1' if flag else '0'
    sys.argv = [script]
    # fresh imports of the generator libs so the flag is read from this run (and no state leaks between runs)
    for m in [m for m, mod in list(sys.modules.items()) if getattr(mod, '__file__', None) and
              os.path.abspath(mod.__file__).startswith(os.path.join(REPO, 'template'))]:
        del sys.modules[m]
    builtins.open = guarded
    try:
        runpy.run_path(script, run_name='__main__')
    finally:
        builtins.open = real_open
        sys.argv, sys.path[:] = old_argv, old_path
        if old_env is None:
            os.environ.pop(FLAG, None)
        else:
            os.environ[FLAG] = old_env
    return written


def plays_written(written):
    return {os.path.splitext(os.path.basename(p))[0]: q for p, q in written.items()
            if os.path.dirname(p) == PLAYS and p.endswith('.json')}


def check(script):
    with tempfile.TemporaryDirectory(dir='/tmp') as d:
        w = plays_written(sandbox_run(script, d, False))
        same = [pid for pid, q in w.items() if os.path.exists(os.path.join(PLAYS, pid + '.json'))
                and filecmp.cmp(q, os.path.join(PLAYS, pid + '.json'), shallow=False)]
        diff = sorted(set(w) - set(same))
    return sorted(same), diff


def gf(script, keep, force=False):
    with tempfile.TemporaryDirectory(dir='/tmp') as d:
        w = plays_written(sandbox_run(script, d, True))
        out = []
        for pid in keep:
            g = pid if pid.endswith('-gf') else pid + '-gf'
            if g not in w:
                raise SystemExit(f'{g} not produced by {script} (got {sorted(w)[:8]}...)')
            dst = os.path.join(PLAYS, g + '.json')
            assert json.load(open(w[g]))['id'] == g, g
            if os.path.exists(dst) and not force:
                raise SystemExit(f'{dst} exists (use --force to replace a -gf file)')
            shutil.copyfile(w[g], dst)
            out.append(os.path.relpath(dst, REPO))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', action='store_true')
    g.add_argument('--gf', action='store_true')
    ap.add_argument('--keep', nargs='*', default=[])
    ap.add_argument('--force', action='store_true', help='replace an existing *-gf.json (never a non -gf id)')
    a = ap.parse_args()
    if a.check:
        same, diff = check(a.script)
        print(f'flag OFF: {len(same)} plays byte-identical to the committed JSON, {len(diff)} differ')
        for p in same:
            print('  same', p)
        for p in diff:
            print('  DIFF', p)
        sys.exit(1 if diff or not same else 0)
    for p in gf(a.script, a.keep, a.force):
        print('wrote', p)


if __name__ == '__main__':
    main()
