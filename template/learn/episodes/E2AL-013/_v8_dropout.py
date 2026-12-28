#!/usr/bin/env python3
"""E2AL-013 V8: A-DROPOUT fill (same method as the V6 audio candidate, 21 Dec 2026): where the whole mix falls below -55
dBFS for >= 40 ms inside the narration, only the music BED is filled, with the same bed taken SHIFT s earlier (no new
sound), at the level of the quiet bed around the hole, 25 ms fades. The voice is never touched.

  python3 learn/episodes/E2AL-013/_v8_dropout.py public/e2al013/mix.final.wav     (in place, from template/)
"""
import json, subprocess, sys
import numpy as np

SR = 48000


def load(p, ch):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()


def main(path):
    words = json.load(open('learn/episodes/E2AL-013/e2al013.fit.words.json'))
    t_a, t_b = words[0]['start'] - 0.3, words[-1]['end']
    probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'json', path],
                                      capture_output=True, text=True).stdout)['streams'][0]['channels']
    x = load(path, probe)
    bed = load('public/e2al013/music.mp3', probe)
    mono = x.mean(1)
    n = int(0.01 * SR)
    db = 20 * np.log10(np.sqrt((mono[:len(mono) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-9)
    holes, s = [], None
    for i, q in enumerate(db < -55):
        if q and s is None:
            s = i
        if not q and s is not None:
            if i - s >= 4 and t_a < s / 100 < t_b:
                holes.append((s / 100, i / 100))
            s = None
    fixed = []
    for h0, h1 in holes:
        a, b = int((h0 - 0.03) * SR), int((h1 + 0.03) * SR)
        around = np.concatenate([mono[a - int(0.5 * SR):a], mono[b:b + int(0.5 * SR)]])
        quiet = np.sort(np.abs(around))[:len(around) // 3]
        for shift in (0.8, 0.6, 1.0, 1.2, 0.4):
            src = bed[a - int(shift * SR):b - int(shift * SR)]
            if np.sqrt((src ** 2).mean()) > 1e-4:
                break
        ref = np.sqrt((around ** 2).mean())
        g = min(1.0, ref / (np.sqrt((src.mean(1) ** 2).mean()) + 1e-9)) * 0.5
        f = int(0.025 * SR)
        env = np.ones(b - a, np.float32); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
        x[a:b] += src * g * env[:, None]
        fixed.append({'at': h0, 'ms': round((h1 - h0) * 1000), 'shift': shift, 'gain': round(float(g), 3)})
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(probe), '-i', '-', '-c:a', 'pcm_s24le', path],
                   input=x.astype(np.float32).tobytes(), check=True)
    print('dropout fill', fixed)


if __name__ == '__main__':
    main(sys.argv[1])
