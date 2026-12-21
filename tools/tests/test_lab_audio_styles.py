"""Tests for the Lab narration-styles tools (audio5): script_align.py, style_compare.py, styles_pack.py, take_metrics
aggregate flag. Synthetic signals (no files) + optional checks on the real styles takes when the showroom is mounted."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'lab', 'audio'))
import script_align as SA  # noqa: E402
import style_compare as SC  # noqa: E402
import styles_pack as SP  # noqa: E402
import take_metrics as TM  # noqa: E402

SR = 16000
SHOW = '/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/D_audio_styles/'


def burst(dur, f0=140.0, amp=0.3):
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 12))
    r = int(0.015 * SR)
    env = np.ones_like(t)
    env[:r] = np.linspace(0, 1, r)
    env[-r:] = np.linspace(1, 0, r)
    return amp * x / np.max(np.abs(x)) * env


def synth(spec, lead=0.2, tail=0.3):
    """spec: [(word, dur, gap_after)] -> signal + true timings."""
    parts, t, truth = [np.zeros(int(lead * SR))], lead, []
    for w, d, g in spec:
        parts.append(burst(d, 120 + 20 * (len(truth) % 3)))
        truth.append({'text': w, 'start': t, 'end': t + d})
        t += d
        parts.append(np.zeros(int(g * SR)))
        t += g
    parts.append(np.zeros(int(tail * SR)))
    return np.concatenate(parts), truth


def test_tokenize_strips_tags_and_syllables():
    toks = SA.tokenize('[confident coach, clear] The defense traps the ball. [firm] Watch the LOW man.')
    assert toks == ['The', 'defense', 'traps', 'the', 'ball.', 'Watch', 'the', 'LOW', 'man.']
    assert SA.syllables('defense') == 2 and SA.syllables('everything') in (3, 4) and SA.syllables('players') == 2 and SA.syllables('the') == 1


def test_align_recovers_word_onsets_when_words_are_separated():
    spec = [('The', 0.18, 0.06), ('defense', 0.45, 0.06), ('traps', 0.3, 0.06), ('the', 0.16, 0.06), ('ball.', 0.35, 0.4),
            ('Watch', 0.3, 0.06), ('the', 0.15, 0.06), ('low', 0.32, 0.06), ('man.', 0.33, 0.1)]
    x, truth = synth(spec)
    r = SA.align(x, ' '.join(w for w, _, _ in spec))
    assert r['align_source'] == 'energy_dp_estimate'
    err = [abs(a['start'] - b['start']) for a, b in zip(r['words'], truth)]
    assert len(r['words']) == len(truth)
    assert max(err) < 0.04, err


def test_align_puts_sentence_break_on_the_long_pause():
    # continuous phrase (no gaps) then a 0.45 s pause: the full stop must land on the pause, not inside the phrase
    spec = [('Most', 0.25, 0.0), ('players', 0.35, 0.0), ('miss', 0.25, 0.0), ('it.', 0.2, 0.45), ('Watch', 0.3, 0.0),
            ('closely.', 0.45, 0.0)]
    x, truth = synth(spec)
    r = SA.align(x, ' '.join(w for w, _, _ in spec))
    w = {q['text']: q for q in r['words']}
    assert abs(w['it.']['end'] - truth[3]['end']) < 0.04
    assert abs(w['Watch']['start'] - truth[4]['start']) < 0.04


def test_align_rejects_silence():
    with pytest.raises(ValueError):
        SA.align(np.zeros(SR), 'hello world')


def feats(**kw):
    base = {'artic_wpm': 180, 'wpm': 165, 'f0_median_hz': 150, 'f0_range_st': 11, 'f0_std_st': 4.0, 'pause_share': 0.12,
            'full_stop_s': 0.3, 'word_contrast_db': 6, 'emph_level_db': 4, 'lufs_raw': -23}
    base.update(kw)
    return base


def test_pair_diffs_identical_is_hard_to_tell_apart():
    d, above = SC.pair_diffs(feats(), feats(wpm=168, f0_median_hz=153))
    assert len(above) < SC.MIN_DIFFS


def test_pair_diffs_clearly_different_styles():
    d, above = SC.pair_diffs(feats(), feats(wpm=200, artic_wpm=230, f0_median_hz=200, pause_share=0.03, full_stop_s=0.15))
    assert {'wpm_rel', 'artic_wpm_rel', 'f0_median_st', 'pause_share', 'full_stop_s'} <= set(above)


def test_emphasis_finds_the_loud_word():
    spec = [('Watch', 0.3, 0.06), ('the', 0.15, 0.06), ('LOW', 0.4, 0.06), ('man.', 0.3, 0.3), ('He', 0.2, 0.06),
            ('decides', 0.4, 0.06), ('everything.', 0.5, 0.1)]
    parts, t, truth = [np.zeros(3200)], 0.2, []
    for w, d, g in spec:
        parts.append(burst(d, amp=0.6 if w == 'LOW' else 0.15))
        truth.append({'text': w, 'start': t, 'end': t + d})
        t += d + g
        parts.append(np.zeros(int(g * SR)))
    x = np.concatenate(parts + [np.zeros(3200)])
    ws, _ = SC.word_stats(x, truth)
    e = SC.emphasis(ws, 'LOW')
    assert e['level_rank'] == 1 and e['level_vs_take_db'] > 8


def test_phrase_groups_split_on_punctuation_and_length():
    W = [{'text': t, 'start': i * 0.3, 'end': i * 0.3 + 0.25} for i, t in
         enumerate('The defense traps the ball, and the big rolls free. one two three four five six seven'.split())]
    G = SP.phrase_groups(W, max_words=6)
    assert [g['text'] for g in G][:2] == ['The defense traps the ball,', 'and the big rolls free.']
    assert all(len(g['text'].split()) <= 6 for g in G)


def test_curve_for_matches_sheet_and_rejects_wrong_words():
    W = json.load(open(os.path.join(ROOT, 'docs/innovation-lab/audio/styles_demo/takes/tactical_authority.words.json')))['words']
    c = SP.curve_for('tactical_authority', W)
    assert len(c['lines']) == 4 and c['lines'][2][0] == 'Watch the LOW man.' and c['lines'][0][1] == 1.0
    bad = [dict(w) for w in W]
    bad[3]['text'] = 'a'
    with pytest.raises(ValueError):
        SP.curve_for('tactical_authority', bad)


def test_take_metrics_aggregate_skips_directed_demo_takes():
    m = {'wpm': 160, 'artic_wpm': 180, 'words_per_sentence': 5, 'pauses': {}, 'pitch': {'std_st': 4, 'range_p10_p90_st': 11},
         'endings': {'statement_median_st': 0, 'question_median_st': None}, 'word_level': {'contrast_p90_p10_db': 6}, 'pause_share': 0.1}
    rows = [{'id': 'a', 'styles': ['x'], 'metrics': m}, {'id': 'b', 'styles': ['x'], 'metrics': {**m, 'wpm': 300}, 'use_for_targets': False}]
    agg = TM.aggregate(rows)
    assert agg['x']['takes'] == ['a'] and agg['x']['wpm_min_med_max'] == [160, 160, 160]


def test_corpus_marks_styles_takes_real():
    C = json.load(open(os.path.join(ROOT, 'tools/lab/audio/take_corpus.json')))
    s = [t for t in C['takes'] if t['id'].startswith('styles21_')]
    assert len(s) == 5 and all(t['real'] and not t['synthetic'] and t['use_for_targets'] is False for t in s)
    assert all(t['align_source'] == 'energy_dp_estimate' for t in s)


@pytest.mark.skipif(not os.path.exists(SHOW + '1_tactical_authority.mp3'), reason='showroom not mounted')
def test_real_take_alignment_is_monotonic_and_inside_the_audio():
    x = SA.load16(SHOW + '1_tactical_authority.mp3')
    p = json.load(open(os.path.join(ROOT, 'docs/innovation-lab/audio/styles_demo/tactical_authority.json')))['prompt']
    W = SA.align(x, p)['words']
    assert len(W) == 21
    assert all(a['end'] <= b['start'] + 1e-6 for a, b in zip(W, W[1:]))
    assert W[-1]['end'] <= len(x) / SR and W[0]['start'] < 0.3
