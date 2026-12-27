"""Tests for tools/mds/mds_subs.py (synthetic word timings)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import mds_subs as S


def W(spec, t0=0.0, wd=0.28, gap=0.06, pauses=None):
    """'a b c' -> words with regular timing; pauses={index: extra_gap_after}"""
    out, t = [], t0
    for i, tok in enumerate(spec.split()):
        out.append({'text': tok, 'start': round(t, 3), 'end': round(t + wd, 3)})
        t += wd + gap + (pauses or {}).get(i, 0)
    return out


def test_line_and_group_limits():
    ws = W('If he helps inside, the screener turns, uses the second screen, and creates a shooting opportunity for the shooter in the corner.')
    r = S.build(ws)
    for g in r['groups']:
        assert len(g['lines']) <= 2
        assert all(len(l) <= 32 for l in g['lines'])
    # every word appears exactly once, in order
    assert [w['text'] for g in r['groups'] for w in g['words']] == [w['text'] for w in ws]


def test_sentence_punctuation_breaks():
    r = S.build(W("Everyone watches the shooter. That's the mistake."))
    assert [g['text'] for g in r['groups']] == ['Everyone watches the shooter.', "That's the mistake."]


def test_pause_breaks_and_min_duration():
    ws = W('one player cuts inside the other uses the screen', pauses={3: 0.5})
    r = S.build(ws)
    assert r['groups'][0]['words'][-1]['text'] == 'inside'
    for g in r['groups']:
        assert g['end'] - g['start'] >= 0.8 - 1e-6 or 'short' in g['flags']


def test_numbers_with_units_stay_together():
    ws = W('The NBA fined the Bucks $15 million and took two first-round picks for breaking salary cap rules today.')
    r = S.build(ws, {'max_line': 24})
    for g in r['groups']:
        for l in g['lines']:
            assert not l.endswith('$15') and not l.endswith(' two'), l
    texts = [l for g in r['groups'] for l in g['lines']]
    assert any('$15 million' in l for l in texts)


def test_no_orphan_single_word():
    ws = W('Two screens, two threats. Watch', pauses={1: 0.2, 3: 0.3})
    r = S.build(ws)
    assert all(len(g['words']) > 1 for g in r['groups'])


def test_reading_speed_extends_into_silence():
    ws = W('Basketball intelligence wins.', wd=0.18, gap=0.02) + W('Next one', t0=3.0)
    r = S.build(ws)
    g = r['groups'][0]
    assert g['cps'] <= 17.0 + 1e-6
    assert g['end'] <= r['groups'][1]['start']


def test_script_mismatch_reported_not_corrected():
    ws = W('the cutter can attack the basket')
    r = S.build(ws, script_text='The cutter can attack the rim.')
    assert r['groups'][0]['text'].endswith('basket')  # what was SAID stays
    m = r['script_check']['mismatches']
    assert m and m[0]['script'] == 'rim' and m[0]['said'] == 'basket'


def test_number_words_normalised_in_compare():
    r = S.build(W('A $15 million fine.'), script_text='A fifteen million fine.')
    assert r['script_check']['mismatches'] == []


def test_emphasis_one_per_group_prefers_numbers():
    r = S.build(W('Boston has won nine straight games.'))
    g = r['groups'][0]
    assert sum(1 for w in g['words'] if w['emph']) == 1
    assert g['emphasis']['word'] == 'nine' and g['emphasis']['kind'] == 'number'


def test_srt_format():
    r = S.build(W('Everyone watches the shooter.'))
    srt = S.to_srt(r['groups'])
    assert srt.startswith('1\n00:00:00,000 --> 00:00:0')
