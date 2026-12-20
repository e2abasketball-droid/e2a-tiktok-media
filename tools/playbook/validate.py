#!/usr/bin/env python3
"""E2A Playbook: full check of the library  (schema -> compile -> engine validator -> round trip -> diagrams).

    python3 tools/playbook/validate.py [playbook/*.playbook.json] [--no-engine] [--report playbook/VALIDATION.json]

For every branch: semantic schema validation, compile to playbook/compiled/<play_id>.json, the EXISTING generic engine
validator `template/scripts/test-play.mts` (physics, ball, passes, shots, legal screens and the narration claims), the
lossless round trip against the source play for imported branches, and the SVG diagram (playbook/diagrams/).
Exit 1 if anything fails.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from schema import validate_playbook  # noqa: E402
from compiler import compile_branch  # noqa: E402
from importer import roundtrip_diff, load_play  # noqa: E402
from diagram import write_diagrams  # noqa: E402

TEMPLATE = os.path.join(REPO, 'template')


def engine_check(play_files):
    """run test-play.mts once over the files; -> {play_id: (passed, total, [failed lines])}"""
    rep = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    cmd = ['node', '--experimental-strip-types', 'scripts/test-play.mts', *[os.path.abspath(f) for f in play_files], '--report', rep]
    r = subprocess.run(cmd, cwd=TEMPLATE, capture_output=True, text=True, timeout=1800)
    if not os.path.exists(rep) or os.path.getsize(rep) == 0:
        raise RuntimeError('test-play.mts produced no report: ' + (r.stderr or r.stdout)[-800:])
    data = json.load(open(rep))
    out = {}
    for row in data['results']:
        p = out.setdefault(row['play'], [0, 0, []])
        p[1] += 1
        if row['ok']:
            p[0] += 1
        else:
            p[2].append(f"{row['check']} — {row['value']}")
    return out


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('playbooks', nargs='*')
    ap.add_argument('--no-engine', action='store_true')
    ap.add_argument('--compiled-dir', default=os.path.join(REPO, 'playbook', 'compiled'))
    ap.add_argument('--diagram-dir', default=os.path.join(REPO, 'playbook', 'diagrams'))
    ap.add_argument('--report', default=None)
    a = ap.parse_args(argv)
    files = a.playbooks or sorted(glob.glob(os.path.join(REPO, 'playbook', '*.playbook.json')))
    os.makedirs(a.compiled_dir, exist_ok=True)
    rows, compiled, fail = [], [], 0
    for fn in files:
        pb = json.load(open(fn))
        errs = validate_playbook(pb)
        if errs:
            fail += 1
            rows.append({'playbook': pb.get('id'), 'schema': 'FAIL', 'errors': errs[:20]})
            print(f'FAIL schema {fn}: {errs[:3]}')
            continue
        srcs = pb.get('source', {}).get('plays', [])
        for i, b in enumerate(pb['branches']):
            play = compile_branch(pb, b['id'])
            out = os.path.join(a.compiled_dir, play['id'] + '.json')
            json.dump(play, open(out, 'w'), indent=1)
            compiled.append(out)
            row = {'playbook': pb['id'], 'branch': b['id'], 'play': play['id'], 'schema': 'PASS', 'file': os.path.relpath(out, REPO),
                   'status': pb['status']}
            if pb['source'].get('kind') == 'imported' and i < len(srcs):
                src = srcs[i].get('file')
                orig, _ = load_play(os.path.join(REPO, src) if src and not os.path.isabs(src) else src)
                d = roundtrip_diff(orig, play)
                allowed = srcs[i].get('corrected', {}).get('keys', [])
                if d and set(d) <= set(allowed):
                    row['roundtrip'] = 'EXACT except documented correction: ' + ','.join(d)
                else:
                    row['roundtrip'] = 'EXACT' if not d else 'DIFF ' + ','.join(d)
                    fail += bool(d)
            rows.append(row)
        write_diagrams(pb, a.diagram_dir)
    if not a.no_engine and compiled:
        res = engine_check(compiled)
        for row in rows:
            if 'play' in row:
                ok, tot, bad = res.get(row['play'], (0, 0, ['not checked']))
                row['engine'] = f'{ok}/{tot}'
                if bad or tot == 0:
                    row['engine_fail'] = bad
                    fail += 1
    for row in rows:
        if 'play' in row:
            print(f"{row['playbook']:<10} {row['branch']:<3} {row['play']:<22} schema {row['schema']}  "
                  f"engine {row.get('engine', '-'):<6} roundtrip {row.get('roundtrip', 'n/a (authored)')}")
            for f in row.get('engine_fail', []):
                print('      FAIL', f)
    summary = {'schema': 'e2a.playbook.validation/v1', 'playbooks': len(files), 'branches': sum(1 for r in rows if 'play' in r),
               'failures': fail, 'note': 'Automatic validator PASS is not a coach/owner approval (REVIEW_REQUIRED (coach)).', 'rows': rows}
    if a.report:
        json.dump(summary, open(a.report, 'w'), indent=1)
    print(f"\n{summary['playbooks']} playbooks, {summary['branches']} branches, {fail} failures")
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
