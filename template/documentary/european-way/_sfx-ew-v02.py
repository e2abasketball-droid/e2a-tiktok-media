#!/usr/bin/env python3
"""V02 sparse documentary SFX stem for THE EUROPEAN WAY, anchored to narration phrases. Sources = E2A-generated one-shots in
public/sfx (impact, whoosh, tick, whip). Never bounce, squeak, swish, rim or crowd (owner rule: no ball sounds)."""
import argparse, json, os, re, subprocess
import numpy as np
SR = 48000
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ALLOWED = {'impact', 'impact_big', 'whoosh', 'tick', 'whip', 'bass_hit'}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def load(name):
    assert name in ALLOWED, name
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public', 'sfx', name + '.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def main():
    a = argparse.ArgumentParser(); a.add_argument('--words'); a.add_argument('--out'); a.add_argument('--duration', type=float)
    o = a.parse_args()
    W = json.load(open(o.words))

    def cue(ph, n=0):
        p = [norm(x) for x in ph.split()]
        k = 0
        for i in range(len(W) - len(p) + 1):
            if all(norm(W[i + j]['text']) == p[j] for j in range(len(p))):
                if k == n:
                    return W[i]['start']
                k += 1
        raise SystemExit('cue ' + ph)
    ev = [  # (time, sound, dB) V02: fewer, tied to the new visual events; no whoosh carpets
        (cue('STOP') - 0.02, 'impact_big', -6),
        (cue('five of six'), 'bass_hit', -14),
        (cue('Giannis twice') - 0.05, 'whip', -20), (cue('Jokić three times') - 0.08, 'whip', -20),
        (cue('seventy') - 0.05, 'impact', -15),
        (cue('NBA opening-night') - 0.05, 'tick', -18),
        (cue('Luka joined') - 0.05, 'impact', -19),
        (cue('EuroLeague MVP'), 'tick', -15),
        (cue('Jokić developed') - 0.3, 'whip', -20), (cue('Giannis played') - 0.3, 'whip', -20), (cue('Wembanyama') - 0.3, 'whip', -20),
        (cue('But look at the skills') + 0.3, 'whoosh', -18),
        (cue('twenty twenty-three World Cup'), 'impact', -13),
        (cue('NBA is the biggest') - 0.05, 'impact', -14),
        (cue('Learn the European Way') + 0.4, 'bass_hit', -15),
    ]
    out = np.zeros((int(o.duration * SR), 2), np.float32)
    cache = {}
    for t, n, db in ev:
        x = cache.setdefault(n, load(n))
        i = max(0, int(t * SR)); j = min(len(out), i + len(x))
        out[i:j] += x[:j - i] * 10 ** (db / 20)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', o.out],
                   input=out.tobytes(), check=True)
    json.dump([{'t': round(t, 3), 'sound': n, 'db': db} for t, n, db in ev], open(os.path.splitext(o.out)[0] + '.cues.json', 'w'), indent=0)
    print(len(ev), 'sfx events')


if __name__ == '__main__':
    main()
