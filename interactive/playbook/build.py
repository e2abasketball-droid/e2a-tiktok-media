#!/usr/bin/env python3
"""E2A Innovation Lab, Project 09 (Playbook to Video): build the Playbook Board as ONE offline HTML file.

    python3 interactive/playbook/build.py          # -> interactive/playbook/dist/e2a-playbook-board.html

Attribution: the editor (src/court.js, court.css, index.html) is the E2A Interactive Court MVP by the Learn thread
(branch claude/project-thread-yavgx0, interactive/court/, commit 781471ce). Lab changes: export id prefix `lab-board-`,
own localStorage key, Lab title/footer, and examples = the Lab board plays in docs/innovation-lab/playbook/examples/
(court exports, re-imported exactly through meta.court.doc).
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
EXAMPLES_DIR = os.path.join(REPO, 'docs', 'innovation-lab', 'playbook', 'examples')


def examples():
    out = []
    for fn in sorted(glob.glob(os.path.join(EXAMPLES_DIR, '*.playbook.json'))):
        pb = json.load(open(fn))
        if pb.get('schema') != 'e2a.playbook/v1' or not (pb.get('meta') or {}).get('court'):
            continue   # only board exports (exact re-import); engine-imported playbooks need the Learn flattener
        pb = dict(pb, name=f"{pb['name']} (Lab example, REVIEW_REQUIRED (coach))")
        out.append(pb)
    return out


def build(out=None):
    out = out or os.path.join(HERE, 'dist', 'e2a-playbook-board.html')
    src = os.path.join(HERE, 'src')
    html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    css = open(os.path.join(src, 'court.css'), encoding='utf-8').read()
    js = open(os.path.join(src, 'court.js'), encoding='utf-8').read()
    ex = json.dumps(examples(), separators=(',', ':')).replace('</', '<\\/')
    html = html.replace('/*__CSS__*/', css, 1).replace('/*__EXAMPLES__*/[]', ex, 1).replace('/*__JS__*/', js.replace('</script', '<\\/script'), 1)
    assert '__CSS__' not in html and '__JS__' not in html and '__EXAMPLES__' not in html
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    print(out, len(html) // 1024, 'KB')
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
