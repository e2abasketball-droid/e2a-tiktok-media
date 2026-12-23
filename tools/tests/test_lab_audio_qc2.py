"""Synthetic-signal tests for tools/lab/audio/audio_qc2.py (tone 'voice' + noise 'music'). No real audio needed."""
import os
import subprocess
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lab', 'audio'))
import audio_qc2 as A  # noqa: E402

SR = A.SR
RNG = np.random.default_rng(7)


def voice_signal(dur=12.0, phrases=((0.5, 3.0), (3.4, 6.0), (7.5, 11.0)), level=0.2, f0=220.0):
    """Harmonic 'voice' in phrases with 4 Hz syllable modulation; silence elsewhere (short pause 3.0-3.4, gap 6.0-7.5)."""
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 12))
    env = np.zeros_like(t)
    for a, b in phrases:
        m = (t >= a) & (t < b)
        env[m] = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 2.0 * (t[m] - a)))
        r = int(0.01 * SR)                                   # 10 ms fades: no hard cuts
        i0, i1 = int(a * SR), int(b * SR)
        env[i0:i0 + r] *= np.linspace(0, 1, r)
        env[i1 - r:i1] *= np.linspace(1, 0, r)
    return level * x * env / np.max(np.abs(x))


def music_signal(dur=12.0, level=0.05):
    n = int(dur * SR)
    w = RNG.standard_normal(n)
    X = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[1:] /= np.sqrt(f[1:])                                  # pink-ish
    y = np.fft.irfft(X, n)
    return level * y / np.sqrt(np.mean(y ** 2))


def words_for(phrases):
    W = []
    for a, b in phrases:
        k = 0
        t = a
        while t + 0.3 <= b:
            W.append({'text': f'w{len(W)}', 'start': t, 'end': t + 0.28})
            t += 0.3
            k += 1
    return W


def vmr(rep):
    return next(c for c in rep['checks'] if c['id'] == 'VMR')


def chk(rep, cid):
    return next(c for c in rep['checks'] if c['id'] == cid)


def test_margin_tracks_music_level_exactly():
    v, m = voice_signal(), music_signal()
    a = vmr(A.analyze(v, m))['data']['median_db']
    b = vmr(A.analyze(v, m * 10 ** (-6 / 20)))['data']['median_db']
    assert b - a == pytest.approx(6.0, abs=0.3)


def test_severity_ladder_loud_ok_inaudible():
    v = voice_signal()
    m = music_signal()
    base = vmr(A.analyze(v, m))['data']['median_db']
    def at(margin):
        return vmr(A.analyze(v, m * 10 ** ((base - margin) / 20)))['severity']
    assert at(5.0) == 'ERROR'          # music competes
    assert at(18.0) == 'PASS'          # voice first
    assert at(30.0) == 'HUMAN'         # music may vanish on a phone


def test_smart_ducking_reaches_target_and_holds_short_pauses():
    ph = ((0.5, 3.0), (3.4, 6.0), (7.5, 11.0))
    v, m = voice_signal(phrases=ph), music_signal(level=0.12)
    g, sm = A.ducking_curve(v, m, target_margin=18.0, max_duck=20.0, gap_lift_max=30.0)
    md = m * A.curve_to_samples(g, len(m))
    after = vmr(A.analyze(v, md))['data']['median_db']
    assert after >= 16.0
    # short pause 3.0-3.4 s: the curve holds (no pumping) -> almost flat
    seg = g[int(3.05 / A.HOP):int(3.35 / A.HOP)]
    assert np.ptp(seg) < 1.0
    # long gap 6.0-7.5: music comes back up (release) by at least 3 dB vs the phrase before
    assert np.max(g[int(6.6 / A.HOP):int(7.3 / A.HOP)]) > np.median(g[int(4 / A.HOP):int(5.5 / A.HOP)]) + 3
    # slope cap 50 dB/s = 0.5 dB per 10 ms frame
    assert np.max(np.abs(np.diff(g))) <= 0.5 + 1e-9
    # never boosts above unity (trim 0)
    assert g.max() <= 1e-9


def test_gap_lift_cap():
    v, m = voice_signal(), music_signal(level=0.12)
    g, sm = A.ducking_curve(v, m, target_margin=18.0, max_duck=20.0, gap_lift_max=4.0)
    md = m * A.curve_to_samples(g, len(m))
    lift = chk(A.analyze(v, md), 'DUCK')['data']['gap_lift_db']
    assert lift <= 6.0


def test_ffmpeg_expression_equals_numpy_curve(tmp_path):
    v, m = voice_signal(), music_signal(level=0.12)
    g, _ = A.ducking_curve(v, m)
    filt, nseg = A.ffmpeg_volume_filter(g)
    src, dst = str(tmp_path / 'm.wav'), str(tmp_path / 'o.wav')
    A.write_wav(src, m.astype(np.float32), SR, 'pcm_f32le')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', filt, '-c:a', 'pcm_f32le', dst], check=True)
    x = A.load(dst)
    ref = m * A.curve_to_samples(g, len(m))
    n = min(len(x), len(ref))
    err = 10 * np.log10(np.sum((x[:n] - ref[:n]) ** 2) / np.sum(ref[:n] ** 2))
    assert err < -30
    assert nseg < len(g) / 3            # RDP actually simplifies


def test_long_narration_gap_from_words():
    ph = ((0.5, 3.0), (6.4, 11.0))                         # 3.4 s hole
    v, m = voice_signal(phrases=ph), music_signal(level=0.01)
    rep = A.analyze(v, m, words=words_for(ph))
    assert chk(rep, 'GAPS')['severity'] == 'WARN'


def test_word_cut_inside_word_is_error():
    v, m = voice_signal(), music_signal(level=0.01)
    W = words_for(((0.5, 3.0), (3.4, 6.0), (7.5, 11.0)))
    v = v.copy()
    i = int(4.4 * SR)
    v[i:i + int(0.25 * SR)] = 0.0                          # hard edit: digital silence in the middle of a word
    c = chk(A.analyze(v, m, words=W), 'CUTS')
    assert c['severity'] == 'ERROR'
    assert any(e['inside_word'] for e in c['data']['events'])


def test_clean_voice_has_no_cuts():
    v, m = voice_signal(), music_signal(level=0.01)
    assert chk(A.analyze(v, m), 'CUTS')['severity'] == 'PASS'


def test_repeated_phrases_and_script_exemption():
    toks = 'one defender two shooters what is your move one defender two shooters again'.split()
    W = [{'text': t, 'start': i * 0.3, 'end': i * 0.3 + 0.25} for i, t in enumerate(toks)]
    rep = A.repeated_phrases(W)
    assert any(r['phrase'] == 'one defender two shooters' for r in rep)
    script = 'One defender. Two shooters. What is your move? One defender, two shooters, again.'
    assert A.repeated_phrases(W, script) == []


def test_abrupt_ending_and_music_without_fade():
    ph = ((0.5, 3.0), (3.4, 11.9))                         # voice until 11.9 of 12.0 s
    v, m = voice_signal(phrases=ph), music_signal(level=0.03)
    c = chk(A.analyze(v, m), 'ENDING')
    assert c['severity'] == 'ERROR'
    ph2 = ((0.5, 3.0), (3.4, 10.0))
    c2 = chk(A.analyze(voice_signal(phrases=ph2), m), 'ENDING')
    assert c2['severity'] == 'WARN'                        # music runs to the last sample at full level
    mf = m.copy()
    r = int(1.0 * SR)
    mf[-r:] *= np.linspace(1, 0, r) ** 2
    assert chk(A.analyze(voice_signal(phrases=ph2), mf), 'ENDING')['severity'] == 'PASS'


def test_master_hits_minus14_and_true_peak():
    v, m = voice_signal(), music_signal(level=0.03)
    x = np.stack([v + m, v + m], 1) * 0.3
    y, rep = A.master(x)
    assert rep['post']['lufs'] == pytest.approx(-14.0, abs=0.5)
    assert rep['post']['tp_dbtp'] <= -1.0


def test_clipped_mix_is_error():
    v, m = voice_signal(), music_signal(level=0.03)
    mix = np.stack([v + m, v + m], 1) * 8.0
    mix = np.clip(mix, -1.0, 1.0)
    assert chk(A.analyze(v, m, mix=mix), 'LOUD')['severity'] == 'ERROR'


def test_estimate_music_from_mix_recovers_gain_and_lag():
    v, m = voice_signal(), music_signal(level=0.02)
    lag = 480
    vd = np.r_[np.zeros(lag), v[:-lag]]
    mix = 1.7 * vd + m
    r, g, k, share = A.estimate_music_from_mix(mix, v)
    assert k == lag
    assert g == pytest.approx(1.7, rel=0.02)
    assert 10 * np.log10(np.sum((r - m) ** 2) / np.sum(m ** 2)) < -20
