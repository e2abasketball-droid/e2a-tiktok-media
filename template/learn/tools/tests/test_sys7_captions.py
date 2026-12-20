"""python3 -m pytest learn/tools/tests/test_sys7_captions.py (from template/)"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import sys7_captions as S  # noqa: E402


def cap(f, t, text, **kw):
    return {'type': 'caption', 'from': f, 'to': t, 'text': text, **kw}


def run(items, **kw):
    p = {'learn': items}
    rows = S.apply_sys7(p, **kw)
    return p, rows


def test_need_formula_and_word_split():
    c = cap(0, 1, 'A · B → C/D E')
    assert S.words(c) == 5
    assert abs(S.need_of(c) - (5 / 3.3 + 0.6)) < 1e-9


def test_applied_keeps_from_and_extends():
    p, rows = run([cap(10.0, 11.0, 'ONE TWO THREE FOUR FIVE SIX'), cap(20.0, 22.0, 'NEXT')])
    c = p['learn'][0]
    assert c['from'] == 10.0 and abs(c['to'] - (10 + 6 / 3.3 + 0.6)) < 1e-3
    assert rows[0]['decision'] == 'applied' and rows[0]['frames'][0] <= int((11.0 - 0.3) * 30)


def test_never_over_next_caption():
    p, rows = run([cap(10.0, 11.0, 'ONE TWO THREE FOUR FIVE SIX'), cap(11.5, 13.0, 'NEXT')])
    assert p['learn'][0]['to'] == 11.5 and rows[0]['decision'] == 'partial'


def test_blocked_by_next_caption_and_by_card():
    p, rows = run([cap(10.0, 11.0, 'ONE TWO THREE FOUR FIVE SIX'), cap(11.05, 13.0, 'NEXT')])
    assert p['learn'][0]['to'] == 11.0 and rows[0]['decision'] == 'blocked'
    p, rows = run([cap(10.0, 11.0, 'ONE TWO THREE FOUR FIVE SIX'), {'type': 'chapter', 'from': 10.9, 'to': 14}])
    assert p['learn'][0]['to'] == 11.0 and rows[0]['decision'] == 'blocked'


def test_marginal_left_alone():
    need = 3 / 3.3 + 0.6
    p, rows = run([cap(0.0, need - 0.07, 'ONE TWO THREE')])
    assert rows[0]['decision'] == 'marginal' and abs(p['learn'][0]['to'] - (need - 0.07)) < 1e-9


def test_long_enough_not_reported():
    _, rows = run([cap(0.0, 5.0, 'ONE TWO')])
    assert rows == []
