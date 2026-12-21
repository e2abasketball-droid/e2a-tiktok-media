#!/usr/bin/env python3
"""Build + validate the E2A Learn knowledge base (docs/e2a-learn/knowledge/) from errors_src.py and knowledge_src.py.

  python3 tools/learn_knowledge/build.py            # write JSON + ERRORS.md, exit 1 on any validation error
  python3 tools/learn_knowledge/build.py --check    # validate only (no writes)

Validation: unique ids, required fields, allowed categories/severities, every evidence list non-empty, every `test` file
exists and DEFINES the named test (function or Class::method), every detector tool path exists in the repo unless it names a
branch, every knowledge entry has a source.
"""
import argparse, ast, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'e2a-learn', 'knowledge')
sys.path.insert(0, HERE)
import errors_src  # noqa: E402
import knowledge_src as K  # noqa: E402

CATS = ['ball_rules', 'animation', 'tactics', 'narration', 'editing', 'captions', 'audio', 'process']
SEV = {'P0', 'P1', 'P2', 'P3'}
REQ = ['id', 'title', 'category', 'severity', 'description', 'root_cause', 'affected', 'fix', 'prevention_rule', 'test',
       'detector', 'detector_limits', 'validation', 'evidence']
VERSION = '1.0.0'


def defined_tests(path):
    """{'test_x', 'Class::test_y'} defined in a python test file (AST, no import)."""
    tree = ast.parse(open(path).read())
    out = set()
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            out.add(n.name)
        elif isinstance(n, ast.ClassDef):
            out |= {f'{n.name}::{m.name}' for m in n.body if isinstance(m, ast.FunctionDef)}
    return out


def validate_error(e, errs, cache):
    for k in REQ:
        if k not in e:
            errs.append(f'{e.get("id")}: missing {k}')
    if e.get('category') not in CATS:
        errs.append(f'{e["id"]}: bad category {e.get("category")}')
    if e.get('severity') not in SEV:
        errs.append(f'{e["id"]}: bad severity')
    if not e.get('evidence') or not e.get('affected'):
        errs.append(f'{e["id"]}: evidence/affected empty')
    t = e.get('test')
    if t:
        p = os.path.join(ROOT, t['path'])
        if not os.path.isfile(p):
            errs.append(f'{e["id"]}: test file missing {t["path"]}')
        else:
            cache.setdefault(p, defined_tests(p))
            if t['name'] not in cache[p]:
                errs.append(f'{e["id"]}: test {t["name"]} not defined in {t["path"]}')
    d = e.get('detector')
    if d and not d.get('branch'):
        if not os.path.exists(os.path.join(ROOT, d['tool'])):
            errs.append(f'{e["id"]}: detector tool missing {d["tool"]}')


def build(write=True):
    errs = []
    E = errors_src.ERRORS
    ids = [e['id'] for e in E]
    if len(ids) != len(set(ids)):
        errs.append('duplicate error ids')
    cache = {}
    for e in E:
        validate_error(e, errs, cache)
    kb = {'rules': K.RULES, 'tactics': K.TACTICS, 'creative': K.CREATIVE, 'av_norms': K.AV_NORMS, 'systems': K.SYSTEMS,
          'approved_examples': K.APPROVED_EXAMPLES, 'methods': K.METHODS}
    allk = []
    for name, items in kb.items():
        for it in items:
            if not it.get('source'):
                errs.append(f'{name}/{it.get("id")}: no source')
            allk.append(it['id'])
    if len(allk) != len(set(allk)):
        errs.append('duplicate knowledge ids')
    if errs:
        return errs, None
    now = datetime.date.today().isoformat()
    errors_doc = {'schema': 'e2a.knowledge.errors/v1', 'version': VERSION, 'generated': now,
                  'source': 'tools/learn_knowledge/errors_src.py (edit there, then build.py)',
                  'errors': sorted(E, key=lambda e: e['id'])}
    files = {'errors.json': errors_doc}
    for name, items in kb.items():
        files[f'{name}.json'] = {'schema': f'e2a.knowledge.{name}/v1', 'version': VERSION, 'generated': now,
                                 'source': 'tools/learn_knowledge/knowledge_src.py', 'items': sorted(items, key=lambda x: x['id'])}
    files['feedback.json'] = {'schema': 'e2a.knowledge.feedback/v1', 'version': VERSION, 'generated': now,
                              'structure': K.FEEDBACK_SCHEMA, 'items': []}
    with_test = [e for e in E if e['test']]
    index = {'schema': 'e2a.knowledge.index/v1', 'version': VERSION, 'generated': now,
             'files': {k: {'entries': len(v.get('errors', v.get('items', []))), 'schema': v['schema']} for k, v in files.items()},
             'counts': {'errors': len(E), 'errors_with_test': len(with_test), 'errors_without_test': len(E) - len(with_test),
                        'knowledge_entries': len(allk), 'by_category': {c: sum(1 for e in E if e['category'] == c) for c in CATS}},
             'entries': [{'id': e['id'], 'file': 'errors.json', 'title': e['title'], 'category': e['category'],
                          'has_test': bool(e['test'])} for e in sorted(E, key=lambda e: e['id'])] +
                        [{'id': it['id'], 'file': f'{name}.json', 'title': it.get('rule') or it.get('pref') or it.get('norm') or it.get('topic') or it.get('what') or it.get('method'),
                          'category': name} for name, items in kb.items() for it in items],
             'commands': {'build': 'python3 tools/learn_knowledge/build.py',
                          'suite': 'python3 tools/learn_knowledge/learn_knowledge.py suite',
                          'check': 'python3 tools/learn_knowledge/learn_knowledge.py check <props.json|episode folder>',
                          'checklist': 'python3 tools/learn_knowledge/learn_knowledge.py checklist --title "..." --topics zone,press',
                          'add_error': 'python3 tools/learn_knowledge/learn_knowledge.py add-error --from correction.json'}}
    files['index.json'] = index
    if write:
        os.makedirs(OUT, exist_ok=True)
        for fn, doc in files.items():
            with open(os.path.join(OUT, fn), 'w') as f:
                json.dump(doc, f, indent=2, ensure_ascii=False)
                f.write('\n')
        with open(os.path.join(OUT, 'ERRORS.md'), 'w') as f:
            f.write(errors_md(E))
    return [], index


def errors_md(E):
    L = ['# E2A Learn: historic error library', '',
         f'Generated from `tools/learn_knowledge/errors_src.py` (v{VERSION}). {len(E)} real errors with evidence; '
         f'{sum(1 for e in E if e["test"])} have a pytest regression test. Run the prevention suite: '
         '`python3 tools/learn_knowledge/learn_knowledge.py suite`.', '',
         'Evidence paths starting with `E2AL-` are in the private project folder `/mnt/project-files/E2A_LEARN/`. '
         'Automated detection is not owner approval.', '',
         '| Id | Category | Sev | Title | Test |', '|---|---|---|---|---|']
    for e in sorted(E, key=lambda e: (CATS.index(e['category']), e['id'])):
        t = f'`{os.path.basename(e["test"]["path"])}::{e["test"]["name"]}`' if e['test'] else '—'
        L.append(f'| {e["id"]} | {e["category"]} | {e["severity"]} | {e["title"]} | {t} |')
    for c in CATS:
        L += ['', f'## {c}']
        for e in [x for x in E if x['category'] == c]:
            d = e['detector']
            L += ['', f'### {e["id"]} · {e["title"]}', '',
                  f'- **What:** {e["description"]}', f'- **Root cause:** {e["root_cause"]}',
                  f'- **Affected:** {"; ".join(e["affected"])}', f'- **Fix:** {e["fix"]}', f'- **Prevention rule:** {e["prevention_rule"]}',
                  f'- **Detector:** {("`" + d["tool"] + "` " + str(d.get("code") or "") + (" (branch " + d["branch"] + ")" if d.get("branch") else "")) if d else "none"}',
                  f'- **Test:** {("`" + e["test"]["path"] + "::" + e["test"]["name"] + "`") if e["test"] else "none (" + e["validation"] + ")"}',
                  f'- **Detector limits:** {e["detector_limits"]}', f'- **Validation:** {e["validation"]}',
                  f'- **Evidence:** {"; ".join(e["evidence"])}']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    errs, idx = build(write=not a.check)
    if errs:
        print('INVALID:\n  ' + '\n  '.join(errs))
        sys.exit(1)
    print(json.dumps(idx['counts'], indent=2))
