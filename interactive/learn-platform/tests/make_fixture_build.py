#!/usr/bin/env python3
"""Build a FIXTURE version of the platform for UI tests: real registry/lessons/IQ + fictional content from
tests/fixtures/content and fixture tags (age/positions/concepts/mode) added in memory. Never committed as a dist.

Usage: python3 -I interactive/learn-platform/tests/make_fixture_build.py [OUT_DIR]   (default /tmp/e2a_platform_fixture)
"""
import copy, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build as B  # noqa: E402

TAGS = {  # fictional tags, only for tests
    'E2AL-004': {'age': 'U16+', 'positions': ['guards', 'bigs'], 'concepts': ['fx-pnr-drop', 'fx-pnr-blitz']},
    'E2AL-047': {'age': 'U14+', 'positions': ['guards'], 'concepts': ['fx-pnr-drop']},
    'E2AL-001': {'age': 'U14+', 'positions': ['guards', 'wings', 'bigs'], 'concepts': ['fx-zone-23']},
    'E2AL-016': {'age': 'U12+', 'positions': ['guards', 'wings'], 'concepts': ['fx-closeouts']},
    'E2AL-009': {'concepts': ['fx-help-defense']},
}
IQ_TAGS = {'IQ-01-pnr-drop': ('Decision', ['fx-pnr-drop']), 'IQ-02-pnr-blitz': ('Decision', ['fx-pnr-blitz']),
           'IQ-11-zone-highpost': ('Spot the open man', ['fx-zone-23']), 'IQ-04-closeout': ('Decision', ['fx-closeouts'])}


def main(out_dir):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    les = json.loads((B.OUT / 'lessons.json').read_text())
    for l in les['lessons']:
        l.update(copy.deepcopy(TAGS.get(l['id'], {})))
    (out_dir / 'lessons.json').write_text(json.dumps(les))
    iq = json.loads(B.IQ_FILE.read_text())
    for q in iq['questions']:
        if q['scenario_id'] in IQ_TAGS:
            q['mode'], q['concepts'] = IQ_TAGS[q['scenario_id']]
    (out_dir / 'scenarios.json').write_text(json.dumps(iq))
    return B.main(['--content', str(HERE / 'fixtures' / 'content'), '--lessons', str(out_dir / 'lessons.json'),
                   '--svg-dir', str(B.OUT), '--iq', str(out_dir / 'scenarios.json'),
                   '--out', str(out_dir / 'fixture.html'), '--catalog', '-'])


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/e2a_platform_fixture'))
