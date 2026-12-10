#!/usr/bin/env python3
"""EuroLeague vs NBA rim rule: the ONE Nathaniel take (public/rimrule/take-raw.mp3, never regenerated) -> voice.wav
with timed breaths inserted ONLY inside the take's own silences (no word is cut, stretched or re-pitched), and the
word timings shifted the same way (words.json).  python3 tactical/episodes/rimrule/_voice-rimrule.py"""
import json, os, subprocess
import numpy as np
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SR = 48000
# (cut time inside a measured silence of the take, inserted seconds, why)
GAPS = [(4.60, 0.35, 'after the hook: the question lands'),
        (9.25, 0.70, 'the ball pops up off the ring (slow motion)'),
        (14.00, 0.60, 'LEGAL: the ball is redirected away, green confirmation'),
        (18.76, 0.90, 'the cylinder rises from the ring (3/4 reveal)'),
        (22.62, 0.60, 'INTERFERENCE: freeze on the contact, red'),
        (24.58, 1.40, 'same play, different rules: time to read the split screen')]


def main():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public/rimrule/take-raw.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    parts, last = [], 0
    for c, g, _ in GAPS:
        i = int(round(c * SR))
        parts += [x[last:i], np.zeros(int(round(g * SR)), np.float32)]
        last = i
    parts.append(x[last:])
    y = np.concatenate(parts)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', os.path.join(T, 'public/rimrule/voice.wav')], input=y.tobytes(), check=True)
    W = json.load(open(os.path.join(T, 'public/rimrule/words-raw.json')))['words']
    out = []
    for w in W:
        sh = sum(g for c, g, _ in GAPS if w['start'] >= c)
        out.append({'text': w['text'], 'start': round(w['start'] + sh, 3), 'end': round(w['end'] + sh, 3)})
    json.dump(out, open(os.path.join(T, 'tactical/episodes/rimrule/words.json'), 'w'), indent=1)
    print('voice', round(len(y) / SR, 3), 's; last word ends', out[-1]['end'])


if __name__ == '__main__':
    main()
