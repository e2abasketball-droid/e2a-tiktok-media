#!/usr/bin/env python3
"""E2A Continuous Learning System CLI (V005, 21 Dec 2026). Error detected -> root cause -> fix -> knowledge -> detector -> regression
test -> prevention. Never edits a video; never spends credits.

  learn_knowledge.py suite [--json out.json]
        run every regression test referenced by errors.json (pytest) and print the coverage table (errors with/without test)
  learn_knowledge.py check <props.json | episode folder> [--srt f.srt] [--audio mix.wav --music music.wav] [--md out.md] [--json out.json]
        check a new episode against ALL automatic prevention rules before render (learn_qa + K-detectors + text/SRT lint
        [+ audio]); exit 1 when a gate rule fails (see GATE)
  learn_knowledge.py checklist [--title T] [--topics zone,press,...] [--out file.md]
        export the compact pre-production checklist (Markdown) for a new video
  learn_knowledge.py add-error --from correction.json | --template
        add a new error from an owner correction (template + validation), then rebuild the knowledge base
  learn_knowledge.py scope <props.json> <play_id>
        list every shot that shows a play (the scope a fix must cover)
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'template', 'learn', 'tools'))
KB = os.path.join(ROOT, 'docs', 'e2a-learn', 'knowledge')

# A failing gate blocks the render: severity error (any) or these codes at warn + high confidence + auto judge.
GATE = {'K-BOUNCE-SFX', 'K-LEGS-FLAG', 'T-3SEC', 'B-DOUBLE-DRIBBLE', 'B-CARRY', 'K-OUTRO', 'K-MISTAKE-SILENT', 'K-XREF',
        'E-REMAP-BAD', 'E-OV-PLAYER', 'F-LOUDNESS', 'F-TRUEPEAK', 'F-AV-LEN', 'K-LOUDNESS', 'K-MUSIC-LOUD', 'K-BEEP'}
TEMPLATE = {
    'id': 'ERR-<AREA>-<SHORT-NAME>', 'title': 'one line', 'category': 'ball_rules|animation|tactics|narration|editing|captions|audio|process',
    'severity': 'P0|P1|P2|P3', 'description': 'what the owner saw', 'root_cause': 'why it happened (code/kit/process)',
    'affected': ['E2AL-NNN Vn mm:ss'], 'fix': 'what fixed it (version, branch)', 'prevention_rule': 'rule that prevents it in future productions',
    'test': {'path': 'template/learn/tools/tests/test_regression_<area>.py', 'name': 'test_err_<...>'}, 'detector': {'tool': 'path', 'code': 'CODE'},
    'detector_limits': 'what the detector cannot see', 'validation': 'VALIDATED_AUTO | PENDING_HUMAN_REVIEW | NO_AUTOMATIC_TEST (...)',
    'evidence': ['owner message date + thread name, or file path'],
}


def load_errors():
    import importlib
    import errors_src
    importlib.reload(errors_src)
    return errors_src.ERRORS


CODE_RE = re.compile(r'\b([A-Z]{1,2}-[A-Z0-9]+(?:-[A-Z0-9]+)*)\b')


def code_map(errors):
    m = {}
    for e in errors:
        d = e.get('detector') or {}
        for c in CODE_RE.findall(str(d.get('code') or '')):
            m.setdefault(c, []).append(e['id'])
    return m


# ------------------------------------------------------------------------------------------------ suite
def cmd_suite(a):
    errors = load_errors()
    files = sorted({e['test']['path'] for e in errors if e.get('test')} |
                   {os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, 'template/learn/tools/tests/test_regression_*.py'))})
    xml = tempfile.NamedTemporaryFile(suffix='.xml', delete=False).name
    r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', f'--junitxml={xml}'] + [os.path.join(ROOT, f) for f in files],
                       cwd=ROOT, capture_output=True, text=True)
    res = {}
    for tc in ET.parse(xml).getroot().iter('testcase'):
        cls = tc.get('classname', '').split('.')[-1]
        name = tc.get('name')
        st = 'FAIL' if tc.find('failure') is not None or tc.find('error') is not None else ('SKIP' if tc.find('skipped') is not None else 'PASS')
        res[name] = res.get(name, st) if st == 'PASS' else st
        res[f'{cls}::{name}'] = st
    os.unlink(xml)
    rows = []
    for e in sorted(errors, key=lambda e: (e['category'], e['id'])):
        t = e.get('test')
        st = res.get(t['name'], 'NOT_RUN') if t else 'NO_TEST'
        rows.append(dict(id=e['id'], category=e['category'], severity=e['severity'], test=(t['path'].split('/')[-1] + '::' + t['name']) if t else '-',
                         result=st, validation=e['validation']))
    w = max(len(r['id']) for r in rows)
    print(f'{"ERROR ID".ljust(w)}  {"CATEGORY":11} SEV  {"RESULT":8} TEST')
    for r_ in rows:
        print(f'{r_["id"].ljust(w)}  {r_["category"]:11} {r_["severity"]:4} {r_["result"]:8} {r_["test"]}')
    n = len(rows)
    with_t = sum(1 for r_ in rows if r_['test'] != '-')
    passed = sum(1 for r_ in rows if r_['result'] == 'PASS')
    failed = [r_['id'] for r_ in rows if r_['result'] in ('FAIL', 'NOT_RUN')]
    tail = [l for l in r.stdout.strip().splitlines() if l.strip()][-1:] or ['']
    print(f'\nCOVERAGE: {n} errors · {with_t} with a regression test ({100 * with_t / n:.0f} %) · {n - with_t} without '
          f'(3D-only, episode-branch tool, coach judgement or process) · {passed} PASS · {len(failed)} FAIL/NOT_RUN')
    print(f'pytest ({len(files)} files): {tail[0]}')
    by = {}
    for r_ in rows:
        b = by.setdefault(r_['category'], [0, 0])
        b[0] += 1
        b[1] += r_['test'] != '-'
    print('by category: ' + ' · '.join(f'{c} {v[1]}/{v[0]}' for c, v in sorted(by.items())))
    if a.json:
        json.dump(dict(rows=rows, errors=n, with_test=with_t, passed=passed, failed=failed, pytest=tail[0]), open(a.json, 'w'), indent=2)
    if failed:
        print('FAILED: ' + ', '.join(failed))
        if r.returncode:
            print(r.stdout[-3000:])
    return 1 if failed or r.returncode else 0


# ------------------------------------------------------------------------------------------------ check
RUN_TOOLS = ('learn_qa.py', 'learn_qa_v3.py', 'detectors.py', 'text_lint.py', 'audio_detectors.py')
AUDIO_CODES = {'K-BEEP', 'K-MUSIC-LOUD', 'K-LOUDNESS'}


def needs_input(e, have_audio, have_srt):
    """Return 'NOT_CHECKED (...)' when this check run could not evaluate the rule, else None.
    A rule must never read PASS just because its input (master audio, SRT, external tool) was not given."""
    d = e.get('detector') or {}
    tool = str(d.get('tool') or '')
    codes = CODE_RE.findall(str(d.get('code') or ''))
    if not tool.endswith(RUN_TOOLS) or d.get('branch'):
        return f'NOT_CHECKED (run {os.path.basename(tool) or "manual"})'
    if not have_audio and codes and all(c in AUDIO_CODES or c.startswith('F-') for c in codes):
        return 'NOT_CHECKED (needs --audio / master)'
    if not have_srt and codes and all(c.startswith('K-SRT') for c in codes):
        return 'NOT_CHECKED (needs SRT)'
    return None


def find_inputs(path):
    if os.path.isfile(path):
        return path, []
    props = sorted(glob.glob(os.path.join(path, '**', '*.props*.json'), recursive=True)) or sorted(glob.glob(os.path.join(path, '*.json')))
    srts = sorted(glob.glob(os.path.join(path, '**', '*.srt'), recursive=True))
    return (props[0] if props else None), srts


def cmd_check(a):
    import learn_qa as Q
    import detectors as D
    import text_lint as T
    props_path, srts = find_inputs(a.target)
    if not props_path:
        print(f'no props JSON found in {a.target}')
        return 2
    props = json.load(open(props_path))
    srts = ([a.srt] if a.srt else []) + srts
    _, fq = Q.scan(props, a.episode or props.get('episode', {}).get('id'))
    fk = D.scan_props(props)
    fk = [f for f in fk if f.get('shot', 1) is not None]          # play findings never shown on screen are ignored
    ft = T.lint_props(props)
    for s in srts:
        ft += T.lint_srt(open(s, encoding='utf-8', errors='replace').read())
    fa = []
    if a.audio:
        import audio_detectors as A
        f1, info = A.loudness(a.audio)
        fa += f1 + A.tone_bursts(A.load(a.audio))
        if a.music:
            fa += A.music_under_voice(A.load(a.audio), A.load(a.music))[0]
    allf = fq + fk + ft + fa
    errors = load_errors()
    cmap = code_map(errors)
    gate = [f for f in allf if f['severity'] == 'error' or (f['code'] in GATE and f['severity'] == 'warn' and f['confidence'] == 'high' and f['judge'] == 'auto')]
    # per prevention rule (error id) status
    status = {}
    for f in allf:
        for eid in cmap.get(f['code'], []):
            s = status.setdefault(eid, {'warn+': 0, 'info': 0, 'gate': 0, 'codes': set()})
            s['warn+' if f['severity'] in ('warn', 'error') else 'info'] += 1
            s['codes'].add(f['code'])
    for f in gate:
        for eid in cmap.get(f['code'], []):
            status[eid]['gate'] += 1
    auto_ids = {e['id'] for e in errors if e.get('test')}
    lines = [f'# Pre-render prevention check · {props.get("episode", {}).get("id", os.path.basename(props_path))}', '',
             f'Props: `{props_path}` · SRT: {len(srts)} · audio: {"yes" if a.audio else "no"} · findings: {len(allf)} '
             f'({sum(1 for f in allf if f["severity"] in ("warn", "error"))} warn+) · **GATE: {"FAIL" if gate else "PASS"}** ({len(gate)} blocking)', '',
             'Automatic check only: PASS is not coach/owner approval. Rules without an automatic detector are in the checklist.', '',
             '| Error / prevention rule | Status | warn+ | info | codes |', '|---|---|---|---|---|']
    for e in sorted(errors, key=lambda e: e['id']):
        if e['id'] not in auto_ids and e['id'] not in status:
            continue
        s = status.get(e['id'])
        need = needs_input(e, bool(a.audio), bool(srts))
        st = need if (need and not s) else 'PASS' if not s else ('FAIL (gate)' if s['gate'] else ('REVIEW' if s['warn+'] else 'INFO'))
        lines.append(f'| {e["id"]} | {st} | {s["warn+"] if s else 0} | {s["info"] if s else 0} | {", ".join(sorted(s["codes"])) if s else ""} |')
    lines += ['', '## Blocking findings', ''] + [f'- {Q.mmss(f.get("t0", 0))} `{f["code"]}` {f.get("who", "")}: {f["msg"]}' for f in gate[:80]]
    md = '\n'.join(lines) + '\n'
    if a.md:
        open(a.md, 'w').write(md)
    if a.json:
        json.dump(dict(props=props_path, gate='FAIL' if gate else 'PASS', blocking=gate, findings=allf,
                       rules={k: dict(v, codes=sorted(v['codes'])) for k, v in status.items()}), open(a.json, 'w'), indent=2, default=str)
    print(md if not a.quiet else f'GATE {"FAIL" if gate else "PASS"} · {len(gate)} blocking · {len(allf)} findings')
    return 1 if gate else 0


# ------------------------------------------------------------------------------------------------ checklist
TOPICS = {
    'zone': ['zone', 'short corner', 'matchup', '1-3-1', '3-2', '2-3', '1-2-2', 'corner'],
    'press': ['press', 'trap', 'inbound', 'throw-in', 'trailer', '3 v 2', 'gap'],
    'pnr': ['pick and roll', 'drop', 'screen', 'roll', 'switch', 'mismatch'],
    'help': ['help', 'low man', 'stunt', 'x-out', 'rotation', 'closeout', 'restricted'],
    'spacing': ['spacing', 'corner', 'drive', 'cut', 'elbow', 'off-ball', 'off ball'],
    'dho': ['hand-off', 'handoff', 'dho'],
    'transition': ['3 v 2', 'transition', 'trailer'],
}
STAGES = [('Script & narration', ['narration']), ('Play validation (basketball first)', ['ball_rules', 'tactics']),
          ('Animation', ['animation']), ('Edit, captions & subtitles', ['editing', 'captions']), ('Audio & delivery', ['audio']),
          ('Process', ['process'])]


def cmd_checklist(a):
    errors = load_errors()
    kb = {n: json.load(open(os.path.join(KB, f'{n}.json')))['items'] for n in ('tactics', 'creative', 'av_norms')}
    topics = [t.strip().lower() for t in (a.topics or '').split(',') if t.strip()]
    keys = [k for t in topics for k in TOPICS.get(t, [t])]

    def match(text):
        return not keys or any(k in text.lower() for k in keys)
    L = [f'# Pre-production checklist · {a.title or "new E2A Learn video"}', '',
         f'From the E2A knowledge base v{json.load(open(os.path.join(KB, "index.json")))["version"]} ({len(errors)} historic errors). '
         f'Topics: {", ".join(topics) or "all"}. Tick each box with evidence (report path). Automatic: '
         '`python3 tools/learn_knowledge/learn_knowledge.py check <props>` (gate must PASS). Nothing here replaces owner/coach review.', '']
    L += ['## Owner rules (always)'] + [f'- [ ] {c["pref"]} _(src: {c["source"]})_' for c in kb['creative']] + ['']
    for title, cats in STAGES:
        items = [e for e in errors if e['category'] in cats and (e['category'] != 'tactics' or match(e['title'] + ' ' + e['prevention_rule'] + ' ' + e['description']))]
        if not items:
            continue
        L.append(f'## {title}')
        for e in sorted(items, key=lambda e: e['severity']):
            how = f'auto: `{(e.get("detector") or {}).get("code")}`' if e.get('test') else ('tool: `' + e['detector']['tool'] + '`' if e.get('detector') else 'manual / coach')
            L.append(f'- [ ] **{e["severity"]}** {e["prevention_rule"]} — {how} _({e["id"]})_')
        L.append('')
    tac = [t for t in kb['tactics'] if match(t['rule'] + ' ' + t['id'])]
    if tac:
        L += ['## Tactical knowledge to respect (owner-approved rules)'] + [f'- [ ] {t["rule"]} _(src: {t["source"]})_' for t in tac] + ['']
    L += ['## AV norms'] + [f'- [ ] {n["norm"]}' for n in kb['av_norms']] + ['']
    md = '\n'.join(L) + '\n'
    if a.out:
        open(a.out, 'w').write(md)
        print(f'wrote {a.out} ({len(L)} lines)')
    else:
        print(md)
    return 0


# ------------------------------------------------------------------------------------------------ add-error
def validate_new(e, errors):
    import build as B
    errs = []
    if any(x['id'] == e.get('id') for x in errors):
        errs.append(f'id {e.get("id")} already exists')
    if not re.fullmatch(r'ERR-[A-Z0-9]+(-[A-Z0-9]+)+', str(e.get('id', ''))):
        errs.append('id must look like ERR-AREA-NAME (uppercase)')
    for k, v in TEMPLATE.items():
        if k not in e:
            errs.append(f'missing {k}')
        elif isinstance(v, str) and k not in ('test', 'detector') and isinstance(e[k], str) and ('<' in e[k] or e[k] == v):
            errs.append(f'{k} still holds the template text')
    if not e.get('evidence'):
        errs.append('evidence is required (owner message date/thread or file): no evidence, no entry')
    B.validate_error(e, errs, {})
    return errs


def cmd_add_error(a):
    if a.template:
        print(json.dumps(TEMPLATE, indent=2))
        return 0
    e = json.load(open(a.source))
    e.setdefault('test', None)
    e.setdefault('detector', None)
    errors = load_errors()
    errs = validate_new(e, errors)
    if errs:
        print('REJECTED:\n  ' + '\n  '.join(errs))
        return 1
    path = a.store or os.path.join(HERE, 'errors_added.json')
    doc = json.load(open(path)) if os.path.isfile(path) else {'schema': 'e2a.knowledge.errors_added/v1', 'errors': []}
    doc['errors'].append(e)
    json.dump(doc, open(path, 'w'), indent=2, ensure_ascii=False)
    print(f'added {e["id"]} to {os.path.relpath(path, ROOT)}')
    if not a.no_build:
        import build as B
        errs, idx = B.build(write=True)
        if errs:
            print('BUILD FAILED:\n  ' + '\n  '.join(errs))
            return 1
        print(f'knowledge base rebuilt: {idx["counts"]["errors"]} errors, {idx["counts"]["errors_with_test"]} with test')
    if not e.get('test'):
        print('NOTE: no regression test yet: add one under template/learn/tools/tests/test_regression_*.py and set "test".')
    return 0


def cmd_scope(a):
    import detectors as D
    rows = D.fix_scope(json.load(open(a.props)), a.play)
    for r in rows:
        print(f'{r["mmss"]}  {r["shot"]}')
    print(f'{len(rows)} shots show play {a.play}')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('suite'); s.add_argument('--json')
    s = sp.add_parser('check'); s.add_argument('target'); s.add_argument('--srt'); s.add_argument('--audio'); s.add_argument('--music')
    s.add_argument('--episode'); s.add_argument('--md'); s.add_argument('--json'); s.add_argument('--quiet', action='store_true')
    s = sp.add_parser('checklist'); s.add_argument('--title'); s.add_argument('--topics'); s.add_argument('--out')
    s = sp.add_parser('add-error'); s.add_argument('--from', dest='source'); s.add_argument('--template', action='store_true')
    s.add_argument('--store', help='alternative errors_added.json (tests)'); s.add_argument('--no-build', action='store_true')
    s = sp.add_parser('scope'); s.add_argument('props'); s.add_argument('play')
    a = ap.parse_args(argv)
    return {'suite': cmd_suite, 'check': cmd_check, 'checklist': cmd_checklist, 'add-error': cmd_add_error, 'scope': cmd_scope}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
