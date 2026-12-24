"""tools/lab/pipeline (pipeline10): idea -> candidate. Stubbed stages test the runner (versions, resume, failure records, --until,
compare); two real end-to-end runs without render test the chain on real Lab tools (need node; ~25 s)."""
import argparse
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'pipeline'))
import common  # noqa: E402
import run as R  # noqa: E402
import stages as S  # noqa: E402

OWNER = ('The player 3 has the ball up top, passes to player 2, cuts to the weak side, player 4 sets a screen '
         'and then two possible offensive options appear')
NODE = shutil.which('node') is not None and os.path.isdir(os.path.join(REPO, 'template', 'node_modules'))


def args(out, **kw):
    a = dict(idea='drop', format='three', out=str(out), render=False, resume=False, until=None, style=None, fix_screens=False, waive=[])
    a.update(kw)
    return argparse.Namespace(**a)


# ------------------------------------------------------------------------------------------------ idea resolution
def test_resolve_situation_three_uses_pnr_family():
    r = S.resolve_idea('drop', 'three')
    assert r['kind'] == 'situation' and r['plays'] == ['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz']


def test_resolve_play_ids_and_unknown():
    assert S.resolve_idea('play:lab-s2-pnr-drop', 'iq')['plays'] == ['lab-s2-pnr-drop']
    with pytest.raises(common.StageFail):
        S.resolve_idea('play:does-not-exist', 'iq')


def test_resolve_text_and_refusals():
    assert S.resolve_idea(OWNER, 'reel')['kind'] == 'text'
    with pytest.raises(common.StageFail):
        S.resolve_idea('zzz', 'iq')                       # neither id nor sentence
    with pytest.raises(common.StageFail):
        S.resolve_idea(OWNER, 'wrongright')               # a single sentence cannot give wrong + right


def test_wrongright_pair_picker():
    assert S.pick_wrongright(['lab-lm-right', 'lab-lm-right-v3', 'lab-lm-wrong']) == ['lab-lm-wrong', 'lab-lm-right']
    # formatskin: the twin with the same tail wins (v4 with v4, even when an older right-v3 is listed first)
    assert S.pick_wrongright(['lab-lm-right-v3', 'lab-lm-right', 'lab-lm-wrong-v4', 'lab-lm-right-v4']) == ['lab-lm-wrong-v4', 'lab-lm-right-v4']
    low = S.find_situation('low man')
    assert S.pick_wrongright(S.situation_pool(low)) == ['lab-lm-wrong-v4', 'lab-lm-right-v4']
    assert S.pick_wrongright(['e2al4-ice-good', 'e2al4-ice-bad']) == ['e2al4-ice-bad', 'e2al4-ice-good']
    assert S.pick_wrongright(['a', 'b']) is None


def test_draft_lines_three_no_invented_numbers():
    pj = [json.load(open(os.path.join(S.PLAYS, p + '.json'))) for p in ('lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz')]
    lines, text = S.draft_lines('three', S.resolve_idea('drop', 'three'), pj)
    assert lines['hook'] and lines['question'].endswith('?')
    assert 'pull-up' in text and 'kick it out' in text and '%' not in text


# ------------------------------------------------------------------------------------------------ runner with stubs
@pytest.fixture
def stubs(monkeypatch):
    calls = []
    behaviour = {}

    def make(st):
        def fn(ctx):
            calls.append(st)
            b = behaviour.get(st)
            if b == 'fail':
                raise common.StageFail(f'{st} planted failure', {'x': 1})
            if b == 'crash':
                raise ZeroDivisionError('boom')
            p = os.path.join(ctx.d(st), f'{st}.txt')
            open(p, 'w').write(f'{st} {behaviour.get(st + ":content", "v")}')
            return {'status': 'PASS', 'reason': 'stub', 'summary': {}, 'outputs': {st: p}}
        return fn
    for st in R.STAGES[:-1]:
        monkeypatch.setitem(S.STAGE_SPECS, st, {**S.STAGE_SPECS[st], 'fn': make(st)})
    return calls, behaviour


def test_versions_and_resume(tmp_path, stubs):
    calls, beh = stubs
    assert R.run_pipeline(args(tmp_path)) == 0
    assert R.run_pipeline(args(tmp_path)) == 0
    assert R.list_versions(str(tmp_path)) == ['v001', 'v002']
    calls.clear()
    assert R.run_pipeline(args(tmp_path, resume=True)) == 0
    assert calls == []                                    # every stage resumed (fingerprints unchanged)
    calls.clear()
    assert R.run_pipeline(args(tmp_path, resume=True, render=True)) == 0
    assert calls == ['render', 'qc']                       # a changed param re-runs that stage and everything downstream
    m = json.load(open(tmp_path / 'v002' / 'manifest.json'))
    assert m['stages']['idea']['resumed'] is True and m['verdict'].startswith('CANDIDATE')
    assert R.list_versions(str(tmp_path)) == ['v001', 'v002']


def test_failure_stops_honestly(tmp_path, stubs):
    calls, beh = stubs
    beh['gates'] = 'fail'
    assert R.run_pipeline(args(tmp_path)) == 1
    assert calls == ['idea', 'play', 'gates']
    m = json.load(open(tmp_path / 'v001' / 'manifest.json'))
    assert m['verdict'] == 'FAILED at gates'
    assert m['stages']['gates']['status'] == 'FAILED' and 'planted failure' in m['stages']['gates']['reason']
    assert all(m['stages'][s]['status'] == 'NOT_RUN' for s in ('script', 'edit', 'render', 'qc'))
    assert os.path.exists(tmp_path / 'v001' / '08_package' / 'README.md')
    assert os.path.exists(tmp_path / 'v001' / '08_package' / 'CHECKLIST_HUMANO.md')
    # fix the cause, resume: the failed stage re-runs, earlier ones are skipped
    beh.pop('gates')
    calls.clear()
    assert R.run_pipeline(args(tmp_path, resume=True)) == 0
    assert calls == ['gates', 'script', 'edit', 'render', 'qc']


def test_crash_is_a_failure(tmp_path, stubs):
    calls, beh = stubs
    beh['edit'] = 'crash'
    assert R.run_pipeline(args(tmp_path)) == 1
    rec = json.load(open(tmp_path / 'v001' / 'stages' / 'edit.json'))
    assert rec['status'] == 'FAILED' and 'ZeroDivisionError' in rec['reason'] and 'traceback' in rec['summary']


def test_until_and_compare(tmp_path, stubs, capsys):
    calls, beh = stubs
    assert R.run_pipeline(args(tmp_path, until='script')) == 0
    m1 = json.load(open(tmp_path / 'v001' / 'manifest.json'))
    assert m1['verdict'].startswith('INCOMPLETE') and m1['stages']['edit']['status'] == 'NOT_RUN'
    beh['edit:content'] = 'changed'
    assert R.run_pipeline(args(tmp_path)) == 0
    res = R.compare(str(tmp_path / 'v001'), str(tmp_path / 'v002'), str(tmp_path / 'cmp.md'))
    assert res['changes'] >= 4
    txt = open(tmp_path / 'cmp.md').read()
    assert '| edit | NOT_RUN | PASS |' in txt


# ------------------------------------------------------------------------------------------------ real end to end (no render)
@pytest.mark.skipif(not NODE, reason='node / template node_modules needed')
def test_e2e_situation_three_candidate(tmp_path):
    assert R.run_pipeline(args(tmp_path, idea='drop', format='three')) == 0
    m = json.load(open(tmp_path / 'v001' / 'manifest.json'))
    assert m['verdict'] == 'CANDIDATE (plan only, not rendered)'
    assert m['stages']['gates']['status'] in ('PASS', 'WARN')
    assert m['stages']['render']['status'] == 'SKIPPED'
    assert m['scores']['gates_blocking'] == 0 and 12 <= m['scores']['planned_duration_s'] <= 25
    assert m['scores']['voice_chars'] > 100            # estimate only
    props = json.load(open(tmp_path / 'v001' / '05_edit' / 'props.json'))
    assert props['meta']['prefix_max_diff_m'] == 0.0 and props['meta']['rule_errors'] == []
    for s, r in m['stages'].items():
        for o in (r.get('outputs') or {}).values():
            assert common.sha256_file(str(tmp_path / 'v001' / o['path'])) == o['sha256']


@pytest.mark.skipif(not NODE, reason='node / template node_modules needed')
def test_e2e_owner_sentence_fails_a_gate(tmp_path):
    assert R.run_pipeline(args(tmp_path, idea=OWNER, format='reel')) == 1
    m = json.load(open(tmp_path / 'v001' / 'manifest.json'))
    assert m['verdict'] == 'FAILED at gates'
    assert 'BODY_YAW_RATE' in m['stages']['gates']['reason']        # documented bbfix limit: DROP branch, O4 at the pull-up
    assert m['stages']['edit']['status'] == 'NOT_RUN'


def test_waivers_need_a_reason():
    assert S.parse_waivers(['QC2 BODY_YAW_RATE=coach accepted the pivot snap']) == [
        {'match': 'QC2 BODY_YAW_RATE', 'reason': 'coach accepted the pivot snap'}]
    with pytest.raises(common.StageFail):
        S.parse_waivers(['TEST_PLAY'])
    with pytest.raises(common.StageFail):
        S.parse_waivers(['TEST_PLAY=ok'])
