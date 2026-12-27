"""Tests for tools/mds/mds_audio_sync.py and the ducking envelope of tools/mds/mds_mix.py (synthetic signals)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np

import mds_audio_sync as A
import mds_mix as M

SR = A.SR


def clicks(times, dur, sr=SR, seed=1):
    x = np.zeros(int(dur * sr))
    rng = np.random.default_rng(seed)
    x += rng.normal(0, 0.001, len(x))  # noise floor
    for t in times:
        i = int(t * sr); n = int(0.03 * sr)
        x[i:i + n] += 0.8 * np.exp(-np.arange(n) / (0.004 * sr)) * np.sign(np.sin(np.arange(n) * 0.9))
    return x


def test_click_onsets_within_20ms():
    times = [0.5, 1.13, 1.71, 2.4, 3.05, 3.6, 4.33]
    x = clicks(times, 5.0)
    flux, _ = A.onset_envelope(x)
    on = [o['t'] for o in A.pick_onsets(x, flux)]
    for t in times:
        assert min(abs(o - t) for o in on) <= 0.020, (t, on)
    assert len(on) <= len(times) + 1


def test_tempo_of_click_track_120bpm():
    times = list(np.arange(0.25, 12, 0.5))
    x = clicks(times, 12.5)
    flux, low = A.onset_envelope(x)
    tb = A.tempo_beats(flux, low, 12.5)
    assert abs(tb['tempo_bpm'] - 120) < 2.0
    assert min(abs(tb['beats'][0] - t) for t in times) < 0.03


def tone_bursts(segs, dur, sr=SR):
    x = np.zeros(int(dur * sr)); t = np.arange(len(x)) / sr
    for s, e in segs:
        m = (t >= s) & (t < e)
        x[m] = 0.3 * np.sin(2 * np.pi * 220 * t[m]) * (1 + 0.3 * np.sin(2 * np.pi * 4 * t[m]))
    return x


def test_vad_and_pause_flags():
    segs = [(0.2, 1.0), (1.3, 2.0), (2.9, 3.5), (6.8, 7.5)]
    x = tone_bursts(segs, 8.0)
    sp, _ = A.vad(x)
    assert len(sp) == 4 and abs(sp[0][0] - 0.2) < 0.03 and abs(sp[-1][1] - 7.5) < 0.03
    words = [{'text': 'one', 'start': 0.2, 'end': 1.0}, {'text': 'two', 'start': 1.3, 'end': 2.0},
             {'text': 'three', 'start': 2.9, 'end': 3.5}, {'text': 'four.', 'start': 6.8, 'end': 7.5}]
    p = A.pauses_from_words(words, dur=8.0)
    flags = {(q['after'], q['flag']) for q in p}
    assert ('two', 'pause_inside_phrase') in flags  # 0.9 s inside a phrase
    assert ('three', 'silence_over_2.9s') in flags  # 3.3 s anywhere


def test_word_alignment_recovers_offset_and_stretch():
    words = [{'text': f'w{i}', 'start': 0.3 + i * 0.6, 'end': 0.3 + i * 0.6 + 0.4} for i in range(20)]
    segs = [[w['start'] * 1.1 + 0.2, w['end'] * 1.1 + 0.2] for w in words]
    sc, off, j = A.word_alignment(words, segs, 15.0)
    assert abs(sc - 1.1) < 0.011 and abs(off - 0.2) < 0.03 and j > 0.9


def test_cue_snaps_only_when_it_stays_on_its_word():
    words = [{'text': 'the', 'start': 1.0, 'end': 1.1}, {'text': 'basket.', 'start': 1.2, 'end': 1.6}]
    grid = [{'t': 1.25, 'kind': 'beat'}, {'t': 1.12, 'kind': 'downbeat'}]
    c = A.resolve_plan([{'type': 'basket', 'at_word': 'basket.'}], words, grid, 0.08, 30)[0]
    assert c['t'] == 1.25 and c['snapped_to'] == 'beat'  # the downbeat at 1.12 is off the word
    c2 = A.resolve_plan([{'type': 'basket', 'at_word': 'basket.'}], words, [{'t': 1.10, 'kind': 'downbeat'}], 0.08, 30)[0]
    assert c2['t'] == 1.2 and c2['snapped_to'] is None


def test_ducking_envelope_timing():
    n = int(6 * M.SR)
    t, env = M.duck_envelope(n, [[2.0, 3.0]], 9.0, 150, 700)
    at = lambda s: env[int(round(s * 1000))]
    assert abs(at(1.84)) < 1e-6  # before the pre-roll: base level
    assert abs(at(2.0) + 9.0) < 1e-6  # fully ducked when the voice starts
    assert -9.0 < at(1.925) < 0  # inside the 150 ms pre-roll
    assert abs(at(2.5) + 9.0) < 1e-6  # held during speech
    assert -9.0 < at(3.35) < 0  # recovering
    assert abs(at(3.71)) < 1e-6  # recovered after 700 ms
    # smooth: no step bigger than the raised-cosine maximum slope
    assert np.abs(np.diff(env)).max() <= 9.0 * np.pi / (2 * 150) + 1e-6


def test_short_gaps_stay_ducked_no_pumping():
    regs = M.merge_regions([[1.0, 2.0], [2.4, 3.0], [5.0, 6.0]], 0.9)
    assert regs == [[1.0, 3.0], [5.0, 6.0]]


def test_swell_only_in_voice_gaps():
    n = int(6 * M.SR)
    t, env = M.duck_envelope(n, [[1.0, 2.0]], 6.0, 150, 700)
    env2 = M.add_swells(t, env, [1.5, 4.0], 3.0, 6.0)
    assert abs(env2[1500] - env[1500]) < 1e-6  # during speech: no swell
    assert abs(env2[4000] - 3.0) < 1e-6  # in the gap: +3 dB at the cue


def test_phrase_alignment_handles_edited_pauses():
    # three phrases; in the final audio the pauses were edited (not a single offset / stretch)
    words, t = [], 0.2
    for p in range(3):
        for i in range(4):
            words.append({'text': f'p{p}w{i}', 'start': round(t, 3), 'end': round(t + 0.3, 3)}); t += 0.36
        t += 0.4
    shifts = [0.3, 1.1, 0.5]
    segs = []
    for p in range(3):
        ws = words[p * 4:(p + 1) * 4]
        segs.append([ws[0]['start'] + shifts[p], ws[-1]['end'] + shifts[p]])
    al, rep = A.align_phrases_to_segments(words, segs)
    assert rep['method'] == 'phrase_dp'
    for p in range(3):
        assert abs(al[p * 4]['start'] - (words[p * 4]['start'] + shifts[p])) < 0.01
