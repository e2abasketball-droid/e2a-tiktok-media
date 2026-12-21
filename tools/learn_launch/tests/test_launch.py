"""python3 -m pytest tools/learn_launch/tests -q  (needs the current props in /tmp/learnreg/props_latest or /tmp/v005launch/props)"""
import json
import os

import pytest

from tools.learn_launch import fragments as FR
from tools.learn_launch import props_io as P
from tools.learn_launch import reframe as R

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FRAG = os.path.join(ROOT, 'docs', 'e2a-learn', 'launch', 'fragments.json')
QUIZ = os.path.join(ROOT, 'docs', 'e2a-learn', 'launch', 'demo_quiz.json')
HAVE_PROPS = os.path.isdir(P.LATEST) or os.path.isdir(P.CACHE)


@pytest.mark.skipif(not HAVE_PROPS, reason='no props cache')
def test_fragments_never_cut_mid_word_and_fit_length():
    for f in json.load(open(FRAG))['fragments']:
        ep, _ = P.load_props(int(f['episode'].split('-')[1]))
        assert R.boundary_check(ep, f['in'], f['out']) == [], f['id']
        assert 20.0 <= f['out'] - f['in'] <= 45.0, f['id']
        assert f['ends_on_sentence'], f['id']
        assert len(f['chapters']) <= 2, f['id']


@pytest.mark.skipif(not HAVE_PROPS, reason='no props cache')
def test_resolve_is_reproducible():
    src = json.load(open(os.path.join(ROOT, 'docs', 'e2a-learn', 'launch', 'fragments_src.json')))['fragments']
    got = {r['id']: (r['in'], r['out']) for r in map(FR.resolve, src)}
    want = {f['id']: (f['in'], f['out']) for f in json.load(open(FRAG))['fragments']}
    assert got == want


def test_find_phrase_ignores_punctuation_and_case():
    w = [{'text': t, 'start': i, 'end': i + 0.5} for i, t in enumerate(['The', 'backdoor', 'cut.', 'The', 'answer'])]
    assert FR.find_phrase(w, 'the backdoor cut') == (0, 2)
    with pytest.raises(ValueError):
        FR.find_phrase(w, 'v-cut')


def test_text_extent_rules():
    assert R.text_extent({'type': 'chapter'}) == 'full'
    lo, hi = R.text_extent({'type': 'caption', 'text': 'X' * 20})
    assert lo < R.MW / 2 < hi
    assert R.text_extent({'type': 'point', 'side': 'right'})[0] > R.MW / 2
    assert R.text_extent({'type': 'legend2'}) is None


@pytest.mark.skipif(not HAVE_PROPS, reason='no props cache')
def test_crop_track_keeps_action_inside_or_shows_full_frame():
    ep, _ = P.load_props(52)
    learn = P.load_learn(52)
    w, xs, info = R.crop_track(ep, 62.42, 300, learn)
    assert R.W_MIN <= w <= R.MW
    assert info['action_fully_inside_pct'] == 100.0
    for x in xs:
        assert x is None or 0 <= x <= R.MW - w


def test_demo_quiz_has_one_correct_answer_and_no_coach_review_items():
    qs = json.load(open(QUIZ))['questions']
    assert 10 <= len(qs) <= 15
    for q in qs:
        assert q['review'] == 'AUTO_VALIDATED'
        assert sum(o['correct'] for o in q['options']) == 1 or q['type'] == 'multi'
