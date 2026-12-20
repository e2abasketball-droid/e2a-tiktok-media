#!/usr/bin/env python3
"""E2A Interactive Court: inline src/court.css + src/court.js + library examples into ONE offline HTML.

    python3 interactive/court/build.py            # -> interactive/court/dist/e2a-court.html

Examples = playbooks from playbook/ (REVIEW_REQUIRED (coach)), FLATTENED for the court: every branch compiled by
tools/playbook/compiler.py and re-imported as explicit timed points (no inheritance, no high-level legs).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))
EXAMPLES = ['zoom', 'hammer', 'ram', 'chicago', 'floppy']


def flat_examples():
    from compiler import compile_branch
    from importer import play_to_branch
    out = []
    for pid in EXAMPLES:
        fn = os.path.join(REPO, 'playbook', pid + '.playbook.json')
        if not os.path.exists(fn):
            continue
        pb = json.load(open(fn))
        flat = {k: v for k, v in pb.items() if k in ('schema', 'id', 'name', 'status', 'court', 'format', 'defense', 'players', 'default_branch')}
        flat['branches'] = []
        for b in pb['branches']:
            nb = play_to_branch(compile_branch(pb, b['id']), pb['players'], b['id'])
            nb = {k: nb[k] for k in ('id', 'duration', 'start', 'movements', 'ball', 'screens')}
            nb['read'] = b.get('read', {})
            flat['branches'].append(nb)
        flat['name'] = f"{pb['name']} (library, REVIEW_REQUIRED (coach))"
        out.append(flat)
    return out


def build(out=None):
    out = out or os.path.join(HERE, 'dist', 'e2a-court.html')
    src = os.path.join(HERE, 'src')
    html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    css = open(os.path.join(src, 'court.css'), encoding='utf-8').read()
    js = open(os.path.join(src, 'court.js'), encoding='utf-8').read()
    ex = json.dumps(flat_examples(), separators=(',', ':')).replace('</', '<\\/')
    html = html.replace('/*__CSS__*/', css, 1).replace('/*__EXAMPLES__*/[]', ex, 1).replace('/*__JS__*/', js.replace('</script', '<\\/script'), 1)
    assert '__CSS__' not in html and '__JS__' not in html and '__EXAMPLES__' not in html
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    print(out, len(html) // 1024, 'KB')
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
