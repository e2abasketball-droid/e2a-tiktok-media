#!/usr/bin/env python3
"""E2A Innovation Lab S2 / pipeline10 (owner Project 10): ONE pipeline "idea -> publication CANDIDATE".

It never publishes, never schedules, never calls Metricool or ElevenLabs. It chains the Lab tools that already exist
(text2play / situations / branches, board_to_play gates, ball suite, ball_state V2, feasible-based lint, states, qc2,
narration_styles / direct_script, cost_estimator, build_format / build_format2 / pb2v, video_score) and records every stage.

  python3 -I tools/lab/pipeline/run.py --idea "<coach sentence | situation id | play:ID[,ID..]>" \
      --format iq|wrongright|three|mind|detail|euro|reel --out DIR [--render] [--resume] [--until STAGE] [--style S]
  python3 -I tools/lab/pipeline/run.py compare DIR/v001 DIR/v002        # diff two versions (stages, hashes, scores)
  python3 -I tools/lab/pipeline/run.py status DIR                        # one line per version

Stages: idea -> play -> gates -> script -> edit -> render -> qc -> package.
  - every run writes DIR/vNNN/ (a new version, or the latest one with --resume);
  - each stage writes DIR/vNNN/stages/<stage>.json: status (PASS / WARN / SKIPPED / FAILED / NOT_RUN), reason, inputs
    fingerprint, outputs (path + sha256), summary, timings, tool versions (sha256 of the source files used + git HEAD);
  - --resume skips a stage whose record is PASS/WARN/SKIPPED and whose fingerprint (params + upstream output hashes + tool
    versions) is unchanged; anything downstream of a re-run stage is re-run;
  - the first FAILED stage stops the run (later stages NOT_RUN) but the package stage ALWAYS runs: it writes manifest.json,
    README.md (ENTREGA, Spanish) and CHECKLIST_HUMANO.md with the honest verdict (CANDIDATE / FAILED at <stage>).
Exit code: 0 = candidate (no FAILED stage), 1 = a stage FAILED, 2 = usage error.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import (REPO, STAGES, FORMATS, DONE, SCHEMA, StageFail, sha256_file, sha_json, git_head,  # noqa: E402,F401
                    tool_versions)


def list_versions(root):
    if not os.path.isdir(root):
        return []
    return sorted(d for d in os.listdir(root) if re.fullmatch(r'v\d{3}', d) and os.path.isdir(os.path.join(root, d)))


def next_version(root):
    v = list_versions(root)
    return f'v{(int(v[-1][1:]) + 1) if v else 1:03d}'


# ------------------------------------------------------------------------------------------------ context
class Ctx:
    def __init__(self, root, vdir, args):
        self.root, self.vdir, self.args = root, vdir, args
        self.version = os.path.basename(vdir)
        self.records = {}

    def d(self, stage):
        p = os.path.join(self.vdir, f'{STAGES.index(stage) + 1:02d}_{stage}')
        os.makedirs(p, exist_ok=True)
        return p

    def rec_path(self, stage):
        return os.path.join(self.vdir, 'stages', f'{stage}.json')

    def load(self, stage):
        p = self.rec_path(stage)
        return json.load(open(p)) if os.path.exists(p) else None

    def out(self, stage, key):
        """path of an output of an earlier stage (absolute)"""
        r = self.records.get(stage) or {}
        o = (r.get('outputs') or {}).get(key)
        return os.path.join(self.vdir, o['path']) if o else None

    def summary(self, stage):
        return (self.records.get(stage) or {}).get('summary') or {}

    def rel(self, path):
        return os.path.relpath(path, self.vdir)


def outputs_of(ctx, paths):
    o = {}
    for k, p in (paths or {}).items():
        if p and os.path.isfile(p):
            o[k] = {'path': ctx.rel(p), 'sha256': sha256_file(p), 'bytes': os.path.getsize(p)}
    return o


# ------------------------------------------------------------------------------------------------ runner
def fingerprint(ctx, stage, params, tools):
    ups = {}
    for s in STAGES[:STAGES.index(stage)]:
        r = ctx.records.get(s)
        if r:
            ups[s] = {'status': r['status'], 'outputs': {k: v['sha256'] for k, v in (r.get('outputs') or {}).items()}}
    return sha_json({'params': params, 'upstream': ups, 'tools': tools})


def run_pipeline(args):
    import stages as S
    root = os.path.abspath(args.out)
    os.makedirs(root, exist_ok=True)
    if args.resume and list_versions(root):
        vdir = os.path.join(root, list_versions(root)[-1])
    else:
        vdir = os.path.join(root, next_version(root))
    os.makedirs(os.path.join(vdir, 'stages'), exist_ok=True)
    ctx = Ctx(root, vdir, args)
    run_info = {'schema': SCHEMA, 'idea': args.idea, 'format': args.format, 'render': bool(args.render), 'style': args.style,
                'until': args.until, 'resume': bool(args.resume), 'version': ctx.version, 'started': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                'git_head': git_head(), 'argv': sys.argv[1:]}
    prev = os.path.join(vdir, 'run.json')
    if args.resume and os.path.exists(prev):
        old = json.load(open(prev))
        if (old.get('idea'), old.get('format')) != (args.idea, args.format):
            print(f'--resume: {ctx.version} was made for idea/format {old.get("idea")!r}/{old.get("format")}; starting a NEW version')
            vdir = os.path.join(root, next_version(root))
            os.makedirs(os.path.join(vdir, 'stages'), exist_ok=True)
            ctx = Ctx(root, vdir, args)
            run_info['version'] = ctx.version
    json.dump(run_info, open(os.path.join(vdir, 'run.json'), 'w'), indent=1)
    print(f'pipeline10 {ctx.version} -> {vdir}')
    stop_reason = None
    dirty = False                       # a stage ran in this invocation: everything downstream must run too
    for st in STAGES:
        spec = S.STAGE_SPECS[st]
        params = spec['params'](args)
        tools = tool_versions(spec['tools'])
        fp = fingerprint(ctx, st, params, tools)
        old = ctx.load(st)
        if st != 'package' and stop_reason:
            rec = {'stage': st, 'status': 'NOT_RUN', 'reason': stop_reason, 'fingerprint': fp, 'outputs': {}, 'summary': {},
                   'tools': tools, 'git_head': git_head(), 'params': params, 'seconds': 0.0}
            json.dump(rec, open(ctx.rec_path(st), 'w'), indent=1)
            ctx.records[st] = rec
            print(f'  {st:8s} NOT_RUN  ({stop_reason})')
            continue
        if (args.resume and not dirty and old and old.get('status') in DONE and old.get('fingerprint') == fp
                and st != 'package' and all(os.path.exists(os.path.join(vdir, o['path'])) for o in old.get('outputs', {}).values())):
            old['resumed'] = True
            ctx.records[st] = old
            print(f'  {st:8s} {old["status"]:7s} (resumed, fingerprint unchanged)')
            if args.until == st:
                stop_reason = f'--until {st}'
            continue
        dirty = True
        t0 = time.time()
        rec = {'stage': st, 'fingerprint': fp, 'params': params, 'tools': tools, 'git_head': git_head(),
               'started': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        try:
            res = spec['fn'](ctx, stop_reason) if st == 'package' else spec['fn'](ctx)
            rec.update(status=res.get('status', 'PASS'), reason=res.get('reason', ''), summary=res.get('summary', {}),
                       outputs=outputs_of(ctx, res.get('outputs')), timings=res.get('timings', {}))
        except StageFail as e:
            rec.update(status='FAILED', reason=e.reason, summary=e.details, outputs={}, timings={})
        except SystemExit as e:          # the reused builders stop with SystemExit(message)
            rec.update(status='FAILED', reason=f'{st}: {e}', summary={}, outputs={}, timings={})
        except Exception as e:           # a crash is a failure with its traceback, never a pass
            rec.update(status='FAILED', reason=f'{st} crashed: {type(e).__name__}: {e}', summary={'traceback': traceback.format_exc()[-2500:]},
                       outputs={}, timings={})
        rec['seconds'] = round(time.time() - t0, 2)
        json.dump(rec, open(ctx.rec_path(st), 'w'), indent=1, default=str)
        ctx.records[st] = rec
        print(f'  {st:8s} {rec["status"]:7s} {rec["seconds"]:7.1f} s  {rec.get("reason", "")[:150]}')
        if rec['status'] == 'FAILED' and st != 'package':
            stop_reason = f'stage {st} FAILED'
        elif args.until == st and not stop_reason:
            stop_reason = f'--until {st}'
    if stop_reason and stop_reason.startswith('--until'):
        # a stopped-on-purpose run re-writes the package so it says which stages are still to do
        pass
    man = json.load(open(os.path.join(vdir, 'manifest.json'))) if os.path.exists(os.path.join(vdir, 'manifest.json')) else {}
    print(f'verdict: {man.get("verdict", "?")}  manifest: {os.path.join(vdir, "manifest.json")}')
    failed = [s for s in STAGES if (ctx.records.get(s) or {}).get('status') == 'FAILED']
    return 1 if failed else 0


# ------------------------------------------------------------------------------------------------ compare / status
def load_manifest(path):
    p = path if path.endswith('.json') else os.path.join(path, 'manifest.json')
    return json.load(open(p))


def compare(a_path, b_path, out_md=None):
    A, B = load_manifest(a_path), load_manifest(b_path)
    L = [f'# pipeline10 compare: {A["version"]} vs {B["version"]}', '',
         f'| | {A["version"]} | {B["version"]} |', '|---|---|---|',
         f'| idea | {A["idea"]} | {B["idea"]} |', f'| format | {A["format"]} | {B["format"]} |',
         f'| verdict | {A["verdict"]} | {B["verdict"]} |', f'| git HEAD | {A.get("git_head")} | {B.get("git_head")} |', '',
         '| stage | status A | status B | s A | s B | outputs changed | tools changed |', '|---|---|---|---|---|---|---|']
    changes = 0
    for st in STAGES[:-1]:
        a, b = A['stages'].get(st, {}), B['stages'].get(st, {})
        oa = {k: v['sha256'] for k, v in (a.get('outputs') or {}).items()}
        ob = {k: v['sha256'] for k, v in (b.get('outputs') or {}).items()}
        ch = sorted(k for k in set(oa) | set(ob) if oa.get(k) != ob.get(k))
        tch = sorted(k for k in set(a.get('tools', {})) | set(b.get('tools', {})) if a.get('tools', {}).get(k) != b.get('tools', {}).get(k))
        changes += len(ch) + (a.get('status') != b.get('status'))
        L.append(f'| {st} | {a.get("status")} | {b.get("status")} | {a.get("seconds", "-")} | {b.get("seconds", "-")} | '
                 f'{", ".join(ch) or "-"} | {", ".join(os.path.basename(t) for t in tch) or "-"} |')
    L += ['', '| score | ' + A['version'] + ' | ' + B['version'] + ' | delta |', '|---|---|---|---|']
    sa, sb = A.get('scores', {}), B.get('scores', {})
    for k in sorted(set(sa) | set(sb)):
        va, vb = sa.get(k), sb.get(k)
        d = round(vb - va, 2) if isinstance(va, (int, float)) and isinstance(vb, (int, float)) else ''
        L.append(f'| {k} | {va} | {vb} | {d} |')
    L += ['', f'{changes} change(s) in statuses/outputs.']
    txt = '\n'.join(L) + '\n'
    if out_md:
        open(out_md, 'w').write(txt)
    print(txt)
    return {'changes': changes, 'a': A['version'], 'b': B['version']}


def status(root):
    for v in list_versions(root):
        p = os.path.join(root, v, 'manifest.json')
        if os.path.exists(p):
            m = json.load(open(p))
            print(f'{v}  {m["verdict"]:28s} {m["format"]:10s} {m["idea"][:70]}')
        else:
            print(f'{v}  (no manifest)')


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == 'compare':
        ap = argparse.ArgumentParser(prog='run.py compare')
        ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('--md')
        a = ap.parse_args(argv[1:])
        compare(a.a, a.b, a.md)
        return 0
    if argv and argv[0] == 'status':
        status(os.path.abspath(argv[1]))
        return 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--idea', required=True, help='coach sentence, situation id (e.g. "drop", "low-man") or play:ID[,ID...]')
    ap.add_argument('--format', required=True, choices=FORMATS)
    ap.add_argument('--out', required=True)
    ap.add_argument('--render', action='store_true', help='render the candidate (under /tmp/lab/render.lock, concurrency 2)')
    ap.add_argument('--resume', action='store_true', help='continue the latest version, skipping finished stages')
    ap.add_argument('--until', choices=STAGES[:-1], help='stop after this stage (the package is still written)')
    ap.add_argument('--style', default=None, help='narration style (tools/lab/audio/direction_templates.json styles); default per format')
    ap.add_argument('--fix-screens', action='store_true',
                    help='gates: re-time SCREEN_NOT_SET screeners with tools/lab/motion/screen_set_fix.py (new pipeline-local play ids)')
    ap.add_argument('--turn-budget', action='store_true',
                    help='play: opt-in tools/lab/motion/turn_budget.py on the pipeline-local plays (as pb2v --turn-budget)')
    ap.add_argument('--waive', action='append', default=[], metavar='CHECK=reason',
                    help='gates: waive blocking findings containing CHECK, with a written reason (recorded, listed for human approval)')
    a = ap.parse_args(argv)
    return run_pipeline(a)


if __name__ == '__main__':
    sys.exit(main())
