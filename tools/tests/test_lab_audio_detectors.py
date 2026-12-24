"""Regression tests (synthetic signals, positive + negative) for the Lab audio engine 2:
tools/lab/audio/audio_detectors.py, adaptive_mix.py, narration_styles.py, take_metrics.py. No files, no API calls."""
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lab', 'audio'))
import audio_detectors as D  # noqa: E402
import adaptive_mix as AM  # noqa: E402

SR = 48000
RNG = np.random.default_rng(7)


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def speechlike(dur, amp=0.3, f0=150.0):
    """Harmonic 'voice' with syllable envelope (4 Hz), band 150 Hz - 3 kHz."""
    t = t_(dur)
    x = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 20))
    env = 0.6 + 0.4 * np.cos(2 * np.pi * 4 * t)           # syllable modulation, phrase starts at a syllable peak
    return amp * x / np.max(np.abs(x)) * env


def phrase_track(words_spec, total, amp=0.3):
    """Voice made of phrases at given (start, end) times + the matching words JSON (one word per 0.25 s)."""
    v = np.zeros(int(total * SR))
    words = []
    for a, b in words_spec:
        seg = speechlike(b - a, amp)
        r = int(0.04 * SR)                                  # 40 ms fades: a phrase starts and ends cleanly
        seg[:r] *= np.linspace(0, 1, r)
        seg[-r:] *= np.linspace(1, 0, r)
        v[int(a * SR):int(a * SR) + len(seg)] += seg
        t = a
        while t + 0.2 <= b:
            words.append({'text': 'word', 'start': round(t, 3), 'end': round(t + 0.2, 3)})
            t += 0.25
        words[-1]['text'] = 'end.'
    return v, words


def noise(dur, amp):
    return amp * RNG.standard_normal(int(dur * SR))


def verdicts(R):
    return {(f['cls'], f['verdict']) for f in R}


PHRASES = [(0.3, 1.8), (2.3, 3.9), (4.5, 6.0), (6.6, 8.1), (8.8, 10.4)]


# ------------------------------------------------------------------ cut narration
def test_cut_narration_positive_voice_ends_mid_phrase():
    v, w = phrase_track(PHRASES, 11.0)
    v = v[:int(9.6 * SR)]                                  # stem truncated inside the last phrase
    R = D.cut_narration(v, SR, None)
    assert any(f['verdict'] == 'FAIL' and f['cls'] == D.AUTO for f in R)


def test_cut_narration_negative_clean_stem():
    v, w = phrase_track(PHRASES, 11.0)
    assert D.cut_narration(v, SR, w)[0]['verdict'] == 'PASS'


def test_cut_narration_word_past_audio_end():
    v, w = phrase_track(PHRASES, 11.0)
    w = w + [{'text': 'extra.', 'start': 11.1, 'end': 11.5}]
    assert any('cut' in f['msg'] and f['verdict'] == 'FAIL' for f in D.cut_narration(v, SR, w))


# ------------------------------------------------------------------ abrupt ending
def test_abrupt_end_positive_hot_cut():
    x = noise(4.0, 0.1)
    assert D.abrupt_end(x, SR)[0]['verdict'] == 'FAIL'


def test_abrupt_end_negative_fade():
    x = noise(4.0, 0.1) * np.r_[np.ones(int(2 * SR)), np.linspace(1, 0, int(2 * SR)) ** 3]
    assert D.abrupt_end(x, SR)[0]['verdict'] == 'PASS'


# ------------------------------------------------------------------ long silences
def test_long_silence_positive_3_5_s_gap_fails_and_2_s_is_human():
    x = np.r_[noise(2, 0.1), np.zeros(int(3.5 * SR)), noise(2, 0.1), np.zeros(int(2.0 * SR)), noise(1, 0.1)]
    v = verdicts(D.long_silence(x, SR))
    assert (D.AUTO, 'FAIL') in v and (D.HUMAN, 'WARN') in v


def test_long_silence_negative():
    x = np.r_[noise(2, 0.1), np.zeros(int(0.8 * SR)), noise(2, 0.1)]
    assert D.long_silence(x, SR)[0]['verdict'] == 'PASS'


# ------------------------------------------------------------------ clipping
def test_clipping_positive():
    x = np.clip(1.4 * np.sin(2 * np.pi * 220 * t_(1.0)), -1, 1)
    assert D.clipping(x, SR)[0]['verdict'] == 'FAIL'


def test_clipping_negative_and_peak_warn():
    assert D.clipping(0.5 * np.sin(2 * np.pi * 220 * t_(1.0)), SR)[0]['verdict'] == 'PASS'
    assert D.clipping(0.95 * np.sin(2 * np.pi * 220 * t_(1.0)), SR)[0]['verdict'] == 'WARN'   # -0.45 dBFS > -1


# ------------------------------------------------------------------ distortion
def test_distortion_positive_flat_tops_below_full_scale():
    x = 0.6 * np.clip(2.0 * np.sin(2 * np.pi * 220 * t_(1.0)), -1, 1)     # clipped then gained down: never hits 0.999
    assert D.clipping(x, SR)[0]['verdict'] == 'PASS'
    assert D.distortion(x, SR)[0]['verdict'] == 'WARN'


def test_distortion_negative_clean_tones_and_speech():
    assert D.distortion(0.6 * np.sin(2 * np.pi * 220 * t_(1.0)), SR)[0]['verdict'] == 'PASS'
    assert D.distortion(speechlike(2.0), SR)[0]['verdict'] == 'PASS'


# ------------------------------------------------------------------ music too loud
def test_music_loud_positive():
    v, w = phrase_track(PHRASES, 11.0, amp=0.2)
    m = noise(11.0, 0.08)
    assert D.music_loud(v, m, SR, w)[0]['verdict'] == 'FAIL'


def test_music_loud_negative():
    v, w = phrase_track(PHRASES, 11.0, amp=0.3)
    m = noise(11.0, 0.002)
    assert D.music_loud(v, m, SR, w)[0]['verdict'] in ('PASS',) or D.music_loud(v, m, SR, w)[0]['cls'] == D.HUMAN


# ------------------------------------------------------------------ level jumps
def test_level_jump_positive():
    x = np.r_[noise(2, 0.01), noise(2, 0.3)]                # +29.5 dB step between two loud-enough windows
    assert D.level_jumps(x, SR)[0]['verdict'] == 'WARN' and D.level_jumps(x, SR)[0]['cls'] == D.AUTO


def test_level_jump_human_band_and_negative():
    x = np.r_[noise(2, 0.03), noise(2, 0.15)]                # +14 dB -> HUMAN
    assert D.level_jumps(x, SR)[0]['cls'] == D.HUMAN
    assert D.level_jumps(noise(4, 0.1), SR)[0]['verdict'] == 'PASS'


# ------------------------------------------------------------------ A/V desync
def test_av_desync_positive_200ms_shift():
    v, w = phrase_track(PHRASES, 11.0)
    shifted = [{**x, 'start': x['start'] + 0.2, 'end': x['end'] + 0.2} for x in w]   # words timeline 200 ms late
    f = D.av_desync(v, shifted, SR)[0]
    assert f['verdict'] == 'FAIL' and abs(f['data']['lag_s'] + 0.2) < 0.05


def test_av_desync_negative_in_sync():
    v, w = phrase_track(PHRASES, 11.0)
    f = D.av_desync(v, w, SR)[0]
    assert f['verdict'] == 'PASS', f


# ------------------------------------------------------------------ too fast
def _words(n, span):
    return [{'text': 'w', 'start': i * span / n, 'end': i * span / n + 0.1} for i in range(n)]


def test_too_fast_positive_and_slow():
    assert D.too_fast(_words(80, 20.0))[0]['verdict'] == 'FAIL'      # 240 WPM
    assert D.too_fast(_words(40, 20.0))[0]['verdict'] == 'WARN'      # 120 WPM: drags


def test_too_fast_negative():
    assert D.too_fast(_words(57, 20.0))[0]['verdict'] == 'PASS'      # ~171 WPM


# ------------------------------------------------------------------ duration
def test_duration_positive_and_negative():
    assert D.duration(35.0, 35.4)[0]['verdict'] == 'FAIL'
    assert D.duration(35.0, None, (40, 50))[0]['verdict'] == 'FAIL'
    assert D.duration(35.0, 35.0, (30, 40), last_word_end=34.95)[0]['verdict'] == 'FAIL'
    assert D.duration(35.0, 35.05, (30, 40), last_word_end=33.9)[0]['verdict'] == 'PASS'


def test_run_all_classes_only_auto_or_human():
    v, w = phrase_track(PHRASES, 11.0)
    m = noise(11.0, 0.003)
    R = D.run_all(v, m, (v + m), w)
    assert R and all(f['cls'] in (D.AUTO, D.HUMAN) for f in R)
    assert set(D.summary(R)) == {'AUTO_FAIL', 'AUTO_WARN', 'HUMAN', 'PASS'}


# ------------------------------------------------------------------ adaptive mix
def test_adaptive_ending_bar_cut_and_fade():
    p = AM.ending_plan(10.2, 30.0, bpm=120, beat0=0.0)               # bar = 2 s -> first bar line >= 10.45 is 12.0
    assert p['mode'] == 'bar_cut' and p['end_s'] == 12.0
    q = AM.ending_plan(10.2, 30.0, bpm=None, tail=1.0, fade=2.0)
    assert q['mode'] == 'fade' and q['end_s'] == pytest.approx(11.2) and q['fade_start_s'] >= 9.7


def test_adaptive_mix_ducks_under_voice_lifts_in_pause_and_ends_on_last_phrase():
    v, w = phrase_track([(0.3, 3.0), (4.6, 7.5)], 9.0, amp=0.3)     # 1.6 s significant pause
    m = noise(12.0, 0.05)
    R = AM.build(v, m, None, w, events=[{'t': 4.0, 'db': 3, 'dur': 0.3}], target_margin=18.0)
    g = R['gain_db']
    speech_g = np.median(g[int(1.0 / 0.01):int(2.5 / 0.01)])
    pause_g = np.max(g[int(3.3 / 0.01):int(4.4 / 0.01)])
    assert pause_g > speech_g + 2.0                                   # lift + accent in the pause
    assert np.max(np.abs(np.diff(g))) < 1.0                           # smooth ramps (< 1 dB per 10 ms)
    assert R['ending']['end_s'] <= w[-1]['end'] + 1.01                # music ends on the final phrase
    tail = R['music'][int(R['ending']['end_s'] * SR):]
    assert tail.size == 0 or np.max(np.abs(tail)) < 1e-9


def test_adaptive_voice_guard_never_lets_music_cover_voice():
    v, w = phrase_track(PHRASES, 11.0, amp=0.2)
    m = noise(12.0, 0.2)                                              # very loud bed
    R = AM.build(v, m, None, w, target_margin=18.0)
    f = D.music_loud(R['voice'], R['music'], SR, w)[0]
    assert f['verdict'] != 'FAIL', f['msg']


# ------------------------------------------------------------------ narration styles
def test_styles_all_five_pass_narrator_rules():
    import narration_styles as NS
    text = 'The defense traps the ball, and the big rolls free. Most players miss it. Watch the low man, he decides everything.'
    out = {s: NS.direct_style(text, s) for s in NS.STYLES}
    assert set(out) == {'tactical_authority', 'curiosity_suspense', 'documentary_storytelling', 'high_energy_social', 'educational_clarity'}
    for s, r in out.items():
        assert r['ok'], (s, r['checks'])
        assert r['prompt'].count('[') <= 2 and '...' not in r['prompt']
        assert r['checks']['narrator_check'] in (True, None)
    assert '!' in out['high_energy_social']['prompt'] and '!' not in out['documentary_storytelling']['prompt']
    assert out['documentary_storytelling']['prompt'].count('.') < out['curiosity_suspense']['prompt'].count('.')
    assert out['curiosity_suspense']['experiment_tags'] > 2           # the per-phrase EXPERIMENT really is per phrase


def test_style_split_long_sentence():
    import narration_styles as NS
    parts = NS.split_long('The guard comes off the screen, and the big rolls hard to the rim for the lob.', 9)
    assert len(parts) == 2 and parts[1].startswith('The big')


def test_take_metrics_wpm_and_pauses_synthetic():
    import take_metrics as TM
    v, w = phrase_track(PHRASES, 11.0)
    x16 = v[::3]
    m = TM.measure(x16, w)
    n = len(w)
    assert m['words'] == n and m['wpm'] == pytest.approx(60 * n / (w[-1]['end'] - w[0]['start']), rel=1e-3)
    assert m['pauses']['full_stop']['median_s'] > 0.4 and m['pitch']['median_hz'] == pytest.approx(150, rel=0.08)


def test_adaptive_music_carries_end_card_without_silence():
    v, w = phrase_track([(0.3, 3.0), (3.5, 6.0)], 7.0, amp=0.3)
    R = AM.build(v, noise(15.0, 0.05), None, w, program_s=11.0)
    assert R['n'] == int(11.0 * SR) and R['ending']['end_s'] == pytest.approx(10.95)
    assert D.long_silence(R['mix'], SR)[0]['verdict'] == 'PASS'
