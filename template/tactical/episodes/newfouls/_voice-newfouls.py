#!/usr/bin/env python3
"""EuroLeague new fouls: the ONE Nathaniel take (public/newfouls/take-raw.mp3, never regenerated) -> voice.wav with
breaths inserted ONLY inside the take's own silences (no word cut, stretched or re-pitched), word timings shifted the
same way (words.json). Sentence-final word ends are clamped to the measured start of the following silence (the
returned alignment runs ~0.1-0.4 s long on the last word of a sentence).  python3 tactical/episodes/newfouls/_voice-newfouls.py"""
import json, os, re, subprocess
import numpy as np
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SR = 48000
GAPS = [(4.15, 0.30, 'after the hook: the crossed-out label lands'),
        (10.05, 0.25, 'the two category cards breathe'),
        (15.50, 1.00, 'slow-motion replay of the grab'),
        (20.80, 0.90, 'slow-motion replay of the high arm'),
        (25.05, 0.45, 'the penalty banner is read'),
        (28.45, 0.35, 'NO / YES lands'),
        (30.90, 0.40, 'DISQUALIFIED lands')]


def silences(path):
    out = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af', 'silencedetect=n=-40dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]


def main():
    src = os.path.join(T, 'public/newfouls/take-raw.mp3')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    parts, last = [], 0
    for c, g, _ in GAPS:
        i = int(round(c * SR))
        assert np.abs(x[i - 2400:i + 2400]).max() < 0.02, ('gap not in a silence', c)
        parts += [x[last:i], np.zeros(int(round(g * SR)), np.float32)]
        last = i
    parts.append(x[last:])
    y = np.concatenate(parts)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', os.path.join(T, 'public/newfouls/voice.wav')], input=y.tobytes(), check=True)
    S = silences(src)
    W = json.load(open(os.path.join(T, 'public/newfouls/words-raw.json')))['words']
    out = []
    for k, w in enumerate(W):
        s, e = w['start'], w['end']
        if re.search(r'[.?!]$|\.\.\.$', w['text']):
            nxt = [q for q in S if s + 0.1 < q < e + 0.05]
            if nxt:
                e = min(e, nxt[0] + 0.03)
        sh = sum(g for c, g, _ in GAPS if s >= c)
        out.append({'text': w['text'], 'start': round(s + sh, 3), 'end': round(e + sh, 3)})
    json.dump(out, open(os.path.join(T, 'tactical/episodes/newfouls/words.json'), 'w'), indent=1)
    print('voice', round(len(y) / SR, 3), 's; last word ends', out[-1]['end'])


if __name__ == '__main__':
    main()
