#!/usr/bin/env python3
"""E2AL-057 V3 (owner review 20 Dec 2026, short corner): the ONE original take is fitted exactly as in V1/V2 (_voice.py),
then script line 24 ("Short corner: the low plays the ball, the middle stays behind him ...") is replaced by ONE patch
generation (patch_v3.json: Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, 1 take, 62.5 cr; never regenerate) in the same
slot: the old line is muted between the middles of the measured silences around it (135.80-136.44 / 142.23-142.95), the
patch (atempo 1.035, -1.9 dB to match the take's level) starts at 136.30 and ends ~142.57, so every other word, cut and the
total duration stay identical to V2 (359.669 s).

  python3 learn/episodes/E2AL-057/_voice_v3.py      (from template/)
"""
import json, os, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import _voice  # noqa: E402

SR = _voice.SR
T = _voice.T
PATCH = os.path.join(T, 'public/e2al057/patch-v3.mp3')
LINE = 24
MUTE = (136.12, 142.65)       # middles of the measured silences around line 24 in voice.wav
ON = 136.30                   # patch speech onset in the master timeline
TEMPO, GAIN_DB = 1.035, -1.9
P_ON, P_IN, P_OUT = 0.186, 0.14, 6.74   # patch: measured speech onset, trim in/out (inside its silences)
# the take's word timings (Scribe) sit ~0.15-0.25 s after the audible onset (V2 line 24: 'Short' 136.596 vs onset 136.44);
# the patch words use the same convention (first word 136.596, last 143.01) so every cut of the edit stays identical to V2
ALIGN_LAG = 0.296   # 136.596 - ON


def main():
    _voice.main()
    x = _voice.load(_voice.OUT)
    p = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(P_IN), '-to', str(P_OUT), '-i', PATCH,
                                      '-af', f'atempo={TEMPO},volume={GAIN_DB}dB', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True, check=True).stdout, dtype=np.float32).copy()
    f = int(0.01 * SR)
    p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
    a, b = int(MUTE[0] * SR), int(MUTE[1] * SR)
    x[a:b] = 0.0
    s = int(round((ON - (P_ON - P_IN) / TEMPO) * SR))
    assert s >= a and s + len(p) <= b, ('patch does not fit the slot', s / SR, (s + len(p)) / SR)
    x[s:s + len(p)] = p
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', _voice.OUT],
                   input=x.tobytes(), check=True)
    pw = json.load(open(os.path.join(D, 'patch_v3.json')))['words']
    K = (143.016 - 136.596) / (pw[-1]['end'] - pw[0]['start'])   # = V2 line 24 word span (cuts c(24)/chc(25) depend on it); ~1/TEMPO
    m = lambda t: round(ON + ALIGN_LAG + (t - pw[0]['start']) * K, 3)
    fp = os.path.join(D, 'e2al057.fit.words.json')
    fit = json.load(open(fp))
    new = [{'text': w['text'], 'start': m(w['start']), 'end': m(w['end']), 'line': LINE} for w in pw]
    i = next(j for j, w in enumerate(fit) if w['line'] == LINE)
    fit = [w for w in fit if w['line'] < LINE] + new + [w for w in fit if w['line'] > LINE]
    json.dump(fit, open(fp, 'w'))
    print(f"V3 patch line {LINE}: {s / SR:.3f}-{(s + len(p)) / SR:.3f} s (slot {MUTE}), words {new[0]['start']}-{new[-1]['end']}")


if __name__ == '__main__':
    main()
