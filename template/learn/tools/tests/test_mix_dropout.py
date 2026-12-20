"""Tests for mix_dropout_audit / mix_dropout_fix / take_map / audio_review on synthetic signals (no masters needed).

  python3 -m pytest template/learn/tools/tests/test_mix_dropout.py -q
"""
import json, os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import mix_dropout_audit as A  # noqa: E402
import mix_dropout_fix as F  # noqa: E402
import take_map as TM  # noqa: E402
import audio_review as R  # noqa: E402

SR = 48000
BEAT = 0.5


def pad_bed(dur, bar=4 * BEAT, seed=1):
    """Intro-like bed: one noisy chord pad per bar, 0.35 s attack / 0.4 s release -> a hole at every bar line."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = np.zeros(n)
    t = np.arange(int((bar + 0.05) * SR)) / SR
    for k in range(int(dur / bar) + 1):
        f = 110 * (1 + (k % 4) / 4)
        s = sum(np.sin(2 * np.pi * f * m * t + rng.random() * 6) / m for m in (1, 2, 3))
        env = np.minimum(1, t / 0.35) * np.clip((bar + 0.05 - t) / 0.4, 0, 1)
        i = int(k * bar * SR)
        seg = (s * env * 0.02)[:max(0, n - i)]
        y[i:i + len(seg)] += seg
    return y


def voice(dur, phrases, seed=2):
    """Phrases of band-limited noise (speech stand-in) with digital-silence pauses, like an ElevenLabs take."""
    rng = np.random.default_rng(seed)
    y = np.zeros(int(dur * SR))
    for a, b in phrases:
        i0, i1 = int(a * SR), int(b * SR)
        s = np.convolve(rng.standard_normal(i1 - i0), np.ones(8) / 8, 'same') * 0.3
        ramp = np.minimum(1, np.minimum(np.arange(i1 - i0), np.arange(i1 - i0)[::-1]) / (0.01 * SR))
        y[i0:i1] = s * ramp
    return y


def scene():
    dur = 12.0
    bed = pad_bed(dur)
    # a pause from 7.95 to 8.10 s sits on the bar line at 8.0 s (bed hole) -> dropout; the pause at 5.0-5.3 does not
    v = voice(dur, [(2.0, 5.0), (5.3, 7.95), (8.10, 11.0)])
    return bed, v, bed * 0.8 + v


def test_audit_finds_the_hole_only():
    bed, v, mix = scene()
    res = A.find_dropouts(A.env_db(mix.astype(np.float32)), start_s=1.8, end_s=11.2)
    assert len(res) == 1, res
    assert 7.9 <= res[0]['t'] <= 8.05 and res[0]['mean_db'] < -55 and res[0]['depth_db'] > 25


def test_fix_fills_hole_and_keeps_everything_else():
    bed, v, mix = scene()
    m = mix.astype(np.float32)
    drops = [dict(t=d['t'], end=d['end']) for d in A.find_dropouts(A.env_db(m), start_s=1.8, end_s=11.2)]
    y, recs = F.fix(m, bed.astype(np.float32), drops, beat=BEAT)
    assert recs[0]['status'] == 'filled', recs
    assert abs(recs[0]['gain'] - 0.8) < 0.05            # bed gain recovered from music-only frames
    assert recs[0]['shift_s'] in (BEAT, 2 * BEAT)
    assert A.find_dropouts(A.env_db(y), start_s=1.8, end_s=11.2) == []
    a, b = int(recs[0]['window'][0] * SR), int(recs[0]['window'][1] * SR)
    out = np.ones(len(m), bool)
    out[a:b] = False
    assert np.array_equal(y[out], m[out]) and len(y) == len(m)
    # the voice inside the window is untouched: the fill only ADDS bed
    assert np.allclose((y - m)[a:b], (y - m)[a:b])


def test_lag_estimate():
    # a noisy bed (a pure-tone pad is periodic: its correlation has many equal peaks)
    bed = np.convolve(np.random.default_rng(5).standard_normal(3 * SR), np.ones(6) / 6, 'same') * 0.05
    lag = 143
    m = np.concatenate([np.zeros(lag), bed * 0.7])[:len(bed)].astype(np.float32)
    got, corr = F.estimate_lag(m, bed.astype(np.float32), t0=0.3, t1=1.9)
    assert got == lag and corr > 0.99


def test_beat_estimate():
    rng = np.random.default_rng(3)
    n = int(10 * SR)
    y = rng.standard_normal(n) * 0.001
    for k in range(int(10 / BEAT)):
        i = int(k * BEAT * SR)
        y[i:i + 2400] += rng.standard_normal(2400) * 0.3 * np.exp(-np.arange(2400) / 400)
    assert abs(F.estimate_beat(y.astype(np.float32), 0.0, 10.0) - BEAT) < 0.02


def _wav(path, x, sr=SR):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', path],
                   input=np.asarray(x, np.float32).tobytes(), check=True)


def test_take_map_finds_the_cut():
    # take = 6 "words"; master = take with words 3-4 removed and 0.5 s of bed-free silence put back
    rng = np.random.default_rng(4)
    take = np.zeros(int(9 * SR))
    words = []
    for k in range(6):
        a = 0.5 + k * 1.4
        take[int(a * SR):int((a + 1.0) * SR)] = np.convolve(rng.standard_normal(SR), np.ones(4) / 4, 'same') * 0.3
        words.append({'w': f'w{k}', 's': round(a, 3), 'e': round(a + 1.0, 3)})
    c0, c1 = int(3.2 * SR), int(6.0 * SR)          # removes w2 (3.3-4.3) and w3 (4.7-5.7)
    master = np.concatenate([take[:c0], np.zeros(int(0.5 * SR)), take[c1:]])
    with tempfile.TemporaryDirectory() as d:
        _wav(os.path.join(d, 't.wav'), take)
        _wav(os.path.join(d, 'm.wav'), master)
        json.dump(words, open(os.path.join(d, 'w.json'), 'w'))
        segs = TM.take_map(os.path.join(d, 'm.wav'), os.path.join(d, 't.wav'), 0.0, len(master) / SR - 0.05)
        out = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'take_map.py'), os.path.join(d, 'm.wav'),
                              os.path.join(d, 't.wav'), os.path.join(d, 'w.json'), '--t0', '0', '--t1', str(len(master) / SR - 0.05),
                              '--json', os.path.join(d, 'o.json')], capture_output=True, text=True, check=True)
        rep = json.load(open(os.path.join(d, 'o.json')))
    offs = sorted({round(s['offset'], 1) for s in segs})
    assert offs == [0.0, 2.3], offs                  # offset = take - master: 6.0 - 3.2 - 0.5 = 2.3 s after the cut
    said = [w for s in rep['segments'] for w in s['words']]
    assert 'w2' not in said and 'w3' not in said and {'w0', 'w1', 'w4', 'w5'} <= set(said), out.stdout


def test_review_point_pause_and_jumps():
    bed, v, mix = scene()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'mix.wav')
        _wav(p, mix)
        rep = R.review_point(p, 8.0, 6.0, 4.0)
    assert rep['pause_at_point'] and rep['pause_at_point']['ms'] >= 60 and rep['pause_at_point']['min_db'] < -55
    assert rep['short_term'], 'ebur128 series parsed'
