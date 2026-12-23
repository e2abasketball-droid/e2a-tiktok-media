"""lmpair (Lab S2 wave 4): THE LAST MAN clean Wrong vs Right pair lab-lm-wrong-v4 / lab-lm-right-v4."""
import filecmp
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LM = os.path.join(REPO, 'tools', 'lab', 'lmpair')
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
sys.path.insert(0, LM)
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'formats'))
import build_pair as BP  # noqa: E402

IDS = ('lab-lm-wrong-v4', 'lab-lm-right-v4')


def load(i):
    return json.load(open(os.path.join(PLAYS, i + '.json')))


@pytest.fixture(scope='module')
def gen(tmp_path_factory):
    out = str(tmp_path_factory.mktemp('lmpair'))
    return BP.generate(out)


def test_generator_is_deterministic_and_matches_installed(gen):
    for p in gen:
        assert filecmp.cmp(p, os.path.join(PLAYS, os.path.basename(p)), shallow=False)


def test_published_files_untouched():
    # the generator writes only the new ids; the old demo pair is still the session-1 version
    assert load('lab-lm-wrong-v2')['id'] == 'lab-lm-wrong-v2' and load('lab-lm-right-v3')['id'] == 'lab-lm-right-v3'
    src = open(os.path.join(LM, 'gen_lm_pair.py')).read()
    assert "PLAYS, p.pid" not in src     # never writes into template/tactical/plays itself


def test_one_live_dribble_no_double_dribble():
    for i in IDS:
        P = load(i)
        drib = [e for e in P['ball'] if e['type'] == 'hold' and e.get('dribble')]
        assert len(drib) == 1 and drib[0]['from'] == 0.0 and drib[0]['to'] == P['marks']['FORK']
        assert P['marks']['DRIVE'] == 0.62


def test_no_micro_key_intervals():
    for i in IDS:
        for pid, tr in load(i)['tracks'].items():
            assert all(b[0] - a[0] >= 0.012 - 1e-9 for a, b in zip(tr, tr[1:])), pid


def test_identical_prefix_then_diverge(tmp_path):
    fa = BP.dump(os.path.join(PLAYS, IDS[0] + '.json'), str(tmp_path / 'a.json'))
    fb = BP.dump(os.path.join(PLAYS, IDS[1] + '.json'), str(tmp_path / 'b.json'))
    pp = BP.prefix_proof(fa, fb, load(IDS[0])['marks']['FORK'])
    assert pp['max_diff_to_fork_m'] < 0.05
    assert pp['first_divergence_player'] == 'X3' and pp['first_divergence_t'] > pp['fork_t']


def test_story_wrong_open_right_covered():
    w, r = load(IDS[0]), load(IDS[1])
    assert [e for e in w['ball'] if e['type'] == 'shot'][0]['player'] == 'O3'      # open wing three
    assert not [e for e in r['ball'] if e['type'] == 'shot']                         # contested: no shot
    assert 'LOWMAN_HOME' in r['marks'] and 'GUESS' in w['marks']


def test_all_gates_pass(tmp_path):
    import gates
    for i in IDS:
        g = gates.gate(os.path.join(PLAYS, i + '.json'), str(tmp_path))
        assert g['blocking'] == [], g['blocking']


def test_wrongright_format_builds_clean(tmp_path):
    out = tmp_path / 'wr.json'
    r = subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'lab', 'formats', 'build_format.py'), '--format', 'wrongright',
                        '--wrong', IDS[0], '--right', IDS[1], '--out', str(out)], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stderr[-500:]
    p = json.load(open(out))
    assert p['meta']['rule_errors'] == [] and p['meta']['fault'] == 'X3' and p['meta']['open_man'] == 'O3'
    import build_format as bf
    import reel_layout as RL
    assert RL.text_collisions(p, bf.dump) == []
