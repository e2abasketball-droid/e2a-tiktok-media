#!/usr/bin/env python3
"""Audio prevention detectors of the E2A Continuous Learning System (V005). DETECTS, NEVER EDITS. numpy arrays in, findings out
(load() decodes any file with ffmpeg). They never claim a human listened: a PASS here is an objective measurement only.

  K-BEEP        narrow-band tone burst (30-200 ms) inside narration     ERR-AV-BEEP-IN-TAKE (E2AL-056 V4: 667 Hz, 70 ms
                inside the Nathaniel take at 3:08)
  K-MUSIC-LOUD  music bed less than 12 dB under the voice while it      ERR-AV-MUSIC-TOO-LOUD (memory 12-lessons: music only
                speaks (separate stems)                                  4-9 dB under voice masked the narration; mix v7 ~21 dB)
  K-LOUDNESS    integrated loudness / true peak out of the norm         ERR-AV-LOUDNESS (owner 29 Nov: -14 LUFS +-1, TP <= -1)
"""
import json, re, subprocess
import numpy as np

SR = 48000


def load(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def F(code, sev, conf, judge, t0, t1, msg):
    return dict(cat='AUDIO', code=code, severity=sev, confidence=conf, judge=judge, t0=round(t0, 3), t1=round(t1, 3), who='-', msg=msg)


def tone_bursts(x, sr=SR, fmin=300.0, fmax=5000.0, prom_db=22.0, dmin=0.03, dmax=0.2, frame=0.01):
    """Frames whose spectrum has ONE dominant peak >= prom_db above the median of the band (a beep, not speech: speech is
    harmonic but spread over many bins and changes pitch every few frames); runs of dmin..dmax s with a stable frequency
    (+-3 %) are reported. 0.01 s hop, 0.04 s Hann window."""
    n = int(0.04 * sr)
    hop = int(frame * sr)
    win = np.hanning(n)
    freqs = np.fft.rfftfreq(n, 1 / sr)
    band = (freqs >= fmin) & (freqs <= fmax)
    peaks = []
    for i in range(0, max(0, len(x) - n), hop):
        seg = x[i:i + n]
        if np.sqrt(np.mean(seg ** 2)) < 1e-4:
            peaks.append(None)
            continue
        sp = 20 * np.log10(np.abs(np.fft.rfft(seg * win))[band] + 1e-12)
        k = int(np.argmax(sp))
        # prominence vs the band median, and vs the 2nd strongest region (> 5 bins away)
        mask = np.ones_like(sp, dtype=bool)
        mask[max(0, k - 5):k + 6] = False
        second = sp[mask].max() if mask.any() else -200
        if sp[k] - np.median(sp) >= prom_db and sp[k] - second >= 10:
            peaks.append(freqs[band][k])
        else:
            peaks.append(None)
    out, s = [], None
    for j, f in enumerate(peaks + [None]):
        if f is not None and s is not None and abs(f - peaks[s]) <= 0.03 * peaks[s]:
            continue
        if s is not None:
            d = (j - s) * frame
            if dmin - 1e-9 <= d <= dmax + frame:
                out.append(F('K-BEEP', 'warn', 'medium', 'auto', s * frame, j * frame,
                             f'{peaks[s]:.0f} Hz tone burst of {d * 1000:.0f} ms (a beep inside the take: replace with bed/room tone, never regenerate the voice)'))
        s = j if f is not None else None
    return out


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def music_under_voice(voice, music, sr=SR, need_db=12.0, win=0.4, speech_db=-40.0):
    """Median (voice - music) level over windows where the voice speaks. Brief: 12-16 dB, mix v7 ~21 dB."""
    n = int(win * sr)
    L = min(len(voice), len(music))
    diffs = []
    for i in range(0, L - n, n):
        v = rms_db(voice[i:i + n])
        if v > speech_db:
            diffs.append(v - rms_db(music[i:i + n]))
    if not diffs:
        return [], None
    med = float(np.median(diffs))
    out = []
    if med < need_db:
        out.append(F('K-MUSIC-LOUD', 'warn', 'high', 'auto', 0, L / sr,
                     f'music only {med:.1f} dB under the voice while it speaks (need >= {need_db:.0f} dB; voice-first mix)'))
    return out, med


def loudness(path, target=-14.0, tol=1.0, tp_max=-1.0):
    e = subprocess.run(['ffmpeg', '-nostats', '-nostdin', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)
    p = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e)
    info = dict(lufs=float(i[-1]) if i else None, true_peak=float(p[-1]) if p and p[-1] != '-inf' else None)
    out = []
    if info['lufs'] is not None and abs(info['lufs'] - target) > tol:
        out.append(F('K-LOUDNESS', 'warn', 'high', 'auto', 0, 0, f"{info['lufs']:.1f} LUFS integrated (norm {target:.0f} +-{tol:.0f})"))
    if info['true_peak'] is not None and info['true_peak'] > tp_max:
        out.append(F('K-LOUDNESS', 'warn', 'high', 'auto', 0, 0, f"true peak {info['true_peak']:.1f} dBTP (max {tp_max:.0f})"))
    return out, info


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio')
    ap.add_argument('--music', help='music stem on the same timeline (enables K-MUSIC-LOUD)')
    a = ap.parse_args()
    fs, info = loudness(a.audio)
    x = load(a.audio)
    fs += tone_bursts(x)
    if a.music:
        f2, med = music_under_voice(x, load(a.music))
        fs += f2
        info['voice_minus_music_db'] = med
    print(json.dumps(dict(info=info, findings=fs), indent=2))
