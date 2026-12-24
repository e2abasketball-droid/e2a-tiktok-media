"""V3 detail of the bodies in close shots (styles.ts `body`): off by default, on through the look v3; the judge takes the events that belong to the movements."""
import json
import pathlib
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tools' / 'gev2' / 'qc')]


def ts(code):
    p = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--input-type=module', '-e', code], cwd=R / 'template', capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr[-800:]
    return json.loads(p.stdout)


def test_no_style_asks_for_it_but_the_look_v3_does():
    s = (R / 'template/src/gev2/styles.ts').read_text()
    assert 'body: {wrinkle' not in s                                         # V2.1 styles stay as they were
    looks = json.loads((R / 'tools/gev2/pieces/looks.json').read_text())['v3']['styles']
    assert all(v['body'] == {'wrinkle': 1, 'muscle': 1, 'hair': 1} for v in looks.values())


def test_only_the_look_v3_gives_the_benches_a_body():
    s = (R / 'template/src/gev2/Arena.tsx').read_text()
    block = s[s.index('export const ARENAS'):]
    assert 'people:' not in block[:block.index('\n};')]                       # the halls of V2.1 stay as they were
    looks = json.loads((R / 'tools/gev2/pieces/looks.json').read_text())['v3']['styles']
    assert all(v['arena'].get('people') == 1 for v in looks.values())


def test_the_shader_text_joins_what_follows():
    d = ts("import {WRINKLE_DECL, WRINKLE_TRUNK, WRINKLE_LEGS} from './src/gev2/wrinkles.ts'; console.log(JSON.stringify([WRINKLE_DECL, WRINKLE_TRUNK(1), WRINKLE_LEGS(1)]))")
    assert d[0].endswith('\n')                                               # `#define STANDARD` is the next thing in the file: without the new line no shirt is drawn
    for x in d[1:]:
        assert x.count('{') == x.count('}') and 'undefined' not in x and 'NaN' not in x


def test_an_arm_that_goes_up_pulls_more():
    a = ts("import * as THREE from 'three'; import {armUp} from './src/gev2/wrinkles.ts'; const d = new THREE.Vector3(0, -1, 0);"
           "console.log(JSON.stringify([[0, -1, 0], [1, 0, 0], [0.6, 0.8, 0], [0, 1, 0]].map((v) => armUp(new THREE.Vector3(...v), d))))")
    assert a[0] == 0 and a[3] == 1 and a == sorted(a) and 0.1 < a[1] < 0.5


def test_the_judge_takes_the_events_of_these_movements():
    from piece import intel_of
    home = R / 'template/tactical/plays'
    for f in (home / 'gev2-z212-cut.json', home / 'v3/gev2-z212-cut.json'):
        want = json.loads(f.with_suffix('.intel.json').read_text())
        assert intel_of('gev2-z212-cut', json.loads(f.read_text())) == want
