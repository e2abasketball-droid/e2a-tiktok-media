"""Unit tests for tools/lab/audio/direct_script.py (narration direction, no API calls)."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, '..', 'lab', 'audio'))
import direct_script as D  # noqa: E402

SCRIPT = ("Don't call yourself a good basketball player if you can't solve this. One defender. Two shooters. "
          "What's your move? The ball is on the wing, the corner is open, and the low man has to help. "
          "If he leaves too early, the pass goes to the corner... and it's a free three. Watch the low man now. "
          "He waits for the pass, then he rotates. The help comes from the weak side, and both shooters are covered. "
          "That's how five defenders move as one.")
T = D.load_templates()


def test_all_eight_templates_present_and_complete():
    want = {'coaching', 'tactical_breakdown', 'sports_documentary', 'basketball_iq', 'storytelling', 'motivational',
            'historical', 'educational_lesson'}
    assert want <= set(T['templates'])
    for k, tp in T['templates'].items():
        for f in ('hook', 'pace', 'pauses', 'emphasis', 'intensity_curve', 'phase_plan', 'emotional_turns', 'transitions', 'close', 'eleven_v4'):
            assert f in tp, (k, f)
        assert abs(sum(w for _, w in tp['phase_plan']) - 1.0) < 1e-6, k
        assert tp['pace']['wpm'][0] < tp['pace']['wpm'][1]
        for tag in (tp['eleven_v4']['open_tag'], tp['eleven_v4']['turn_tag']):
            assert len(tag.split()) <= T['eleven_v4_constraints']['max_tag_words']
        assert tp['eleven_v4']['turn_phase'] in [p for p, _ in tp['phase_plan']]


def test_narrator_is_nathaniel_without_settings():
    n = T['narrator']
    assert n['voice_id'] == '9rR45HW0vcBmpCbkc4m9' and n['model_id'] == 'eleven_v4' and n['generations_count'] == 1


@pytest.mark.parametrize('tid', sorted(T['templates']))
def test_every_template_obeys_audio_system_v2(tid):
    r = D.direct(SCRIPT, tid)
    p = r['prompt']
    assert '\n' not in p and '...' not in p and '[pause' not in p.lower()
    assert 1 <= p.count('[') <= 2
    assert r['checks']['tags_ok'] and r['checks']['tag_words_ok'] and r['checks']['caps_ok'] and r['checks']['no_forbidden']
    assert r['checks']['narrator_py_match'] in (True, None)
    assert p.startswith('[' + T['templates'][tid]['eleven_v4']['open_tag'] + ']')
    caps = [w for w in D.words_of(p) if w.isupper() and len(w) > 1]
    assert len(caps) <= T['templates'][tid]['emphasis']['max_caps_per_script']


def test_matches_tools_narrator_exactly():
    r = D.direct(SCRIPT, 'tactical_breakdown')
    assert r['checks']['narrator_py_match'] is True


def test_ellipsis_becomes_comma_mid_phrase():
    r = D.direct(SCRIPT, 'tactical_breakdown')
    assert 'corner, and' in r['prompt'].lower()


def test_multi_sentence_hook_and_close():
    r = D.direct(SCRIPT, 'tactical_breakdown')
    ph = [s['phase'] for s in r['sheet']]
    assert ph[:4] == ['hook'] * 4          # "...solve this. One defender. Two shooters. What's your move?"
    assert ph[-1] == 'close'
    assert 'reveal' in ph                   # the turn phase always exists
    assert r['turn_sentence'] == ph.index('reveal') + 1


def test_explicit_turn_and_emphasis():
    r = D.direct(SCRIPT, 'basketball_iq', turn_at=8, emphasis=['rotates'])
    s8 = r['sheet'][7]
    assert s8['tag'] == T['templates']['basketball_iq']['eleven_v4']['turn_tag']
    assert 'ROTATES' in r['prompt']


def test_short_script_warns_more_script_not_padding():
    r = D.direct('Watch the low man. He helps. Then he recovers.', 'tactical_breakdown', target_s=35)
    assert any('never pad' in w for w in r['warnings'])


def test_author_caps_respected_and_double_caps_warned():
    r = D.direct('This is the READ. Now WATCH THIS move. Done.', 'coaching')
    assert any('CAPS' in w for w in r['warnings'])


def test_cli_writes_outputs(tmp_path):
    sp = tmp_path / 's.txt'
    sp.write_text(SCRIPT)
    rc = D.main([str(sp), '--template', 'storytelling', '--json', str(tmp_path / 'o.json'), '--md', str(tmp_path / 'o.md'),
                 '--script-json', str(tmp_path / 'script.json')])
    assert rc == 0
    sj = json.load(open(tmp_path / 'script.json'))
    assert sj['flow'] == 'continuous' and sj['lines'][0][0].startswith('tag:')
    assert '## Sheet' in (tmp_path / 'o.md').read_text()


def test_unknown_template_raises():
    with pytest.raises(KeyError):
        D.direct(SCRIPT, 'nope')
