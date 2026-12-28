#!/usr/bin/env python3
"""EP02 (Luka) sparse documentary SFX stem for THE EUROPEAN WAY (from the V02 script), anchored to narration phrases. Sources = E2A-generated one-shots in
public/sfx (impact, whoosh, tick, whip). Never bounce, squeak, swish, rim or crowd (owner rule: no ball sounds)."""
import argparse, json, os, re, subprocess
import numpy as np
SR = 48000
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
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
    def cueA(*alts, n=0):
        for ph in alts:
            try:
                return cue(ph, n)
            except SystemExit:
                pass
        raise SystemExit('cue ' + ' | '.join(alts))
    ev = [  # EP02: one accent per story beat, nothing on ordinary text reveals (owner: no random impacts)
        (cueA('At thirteen', 'At 13') - 0.02, 'impact', -16),
        (cueA('At sixteen', 'At 16') - 0.12, 'whip', -21), (cueA('At nineteen', 'At 19') - 0.12, 'whip', -21),
        (cueA('At nineteen', 'At 19') + 0.05, 'bass_hit', -16),
        (cue('came the NBA') + 0.1, 'impact_big', -10),
        (cueA('left Ljubljana') + 0.05, 'whoosh', -21),
        (cueA('Three years later') - 0.1, 'whip', -22),
        (cue('EuroLeague MVP') - 0.05, 'impact', -17),
        (cue('Final Four MVP') - 0.05, 'impact', -17),
        (cue('EuroLeague champion') - 0.05, 'impact_big', -11),
        (cueA('All at nineteen', 'All at 19') + 0.22, 'bass_hit', -14),
        (cue('third overall pick') - 0.02, 'impact', -16),
        (cue('prove himself') + 0.05, 'whip', -21),
        (cue('This is the European Way') + 0.45, 'bass_hit', -16),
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
