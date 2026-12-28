#!/usr/bin/env python3
"""E2AL-010 V9: A-DROPOUT gate + fill (same rule as the V7 fix by V005 libfix, 21 Dec: whole mix < -55 dBFS for >= 40 ms
with the 1.5 s around it playing, inside the narration). A hole is filled ONLY with the episode's own music bed, taken
0.38 s earlier (no new sound), at the bed gain measured in this mix (median mix/music ratio in the music-only frames),
never louder than the quiet bed around it; 20 ms fades. The voice is never touched. Exit 1 if a hole is left.
  python3 learn/episodes/E2AL-010/mix_holes.py public/e2al010/mix.final.wav --music public/e2al010/music.mp3 --report r.json
"""
import argparse, json, subprocess
import numpy as np

SR = 48000
F = int(0.01 * SR)


def load(p, ch=1):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy().reshape(-1, ch)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def holes(m, span):
    mono = m.mean(axis=1)
    n = len(mono) // F
    fr = 20 * np.log10(np.sqrt((mono[:n * F].reshape(n, F) ** 2).mean(axis=1)) + 1e-9)
    out, k = [], int(span[0] * 100)
    while k < min(n, int(span[1] * 100)):
        if fr[k] < -55:
            j = k
            while j < n and fr[j] < -55:
                j += 1
            if (j - k) >= 4:
                pre, post = fr[max(0, k - 150):k], fr[j:j + 150]
                if len(pre) and len(post) and pre.max() > -35 and post.max() > -35:
                    out.append((round(float(k) / 100, 2), round(float(j) / 100, 2)))
            k = j
        k += 1
    return out, fr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mix'); ap.add_argument('--music', required=True); ap.add_argument('--report', required=True)
    ap.add_argument('--span', nargs=2, type=float, default=None)
    a = ap.parse_args()
    m = load(a.mix, 2)
    mu = load(a.music, 2)
    mu = np.concatenate([mu, np.zeros((max(0, len(m) - len(mu)), 2), np.float32)])[:len(m)]
    span = a.span or (2.4, len(m) / SR - 3.0)
    found, fr = holes(m, span)
    rep = {'holes_before': found, 'fills': []}
    if found:
        # bed gain: frames where the music plays and the mix is quiet (no voice) -> median ratio
        mm, uu = m.mean(axis=1), mu.mean(axis=1)
        n = len(mm) // F
        rm = np.sqrt((mm[:n * F].reshape(n, F) ** 2).mean(axis=1)) + 1e-9
        ru = np.sqrt((uu[:n * F].reshape(n, F) ** 2).mean(axis=1)) + 1e-9
        sel = (20 * np.log10(rm) < -30) & (20 * np.log10(rm) > -50) & (20 * np.log10(ru) > -40)
        g = float(np.median(rm[sel] / ru[sel])) if sel.sum() > 20 else 0.3
        for t0, t1 in found:
            a0, b0 = int((t0 - 0.06) * SR), int((t1 + 0.06) * SR)
            src = mu[a0 - int(0.38 * SR):b0 - int(0.38 * SR)] * g
            around = max(db(m[a0 - int(0.5 * SR):a0]), db(m[b0:b0 + int(0.5 * SR)]))
            lvl = db(src)
            if lvl > around - 6:
                src *= 10 ** ((around - 6 - lvl) / 20)
            fd = int(0.02 * SR)
            env = np.ones(len(src), np.float32)
            env[:fd] = np.linspace(0, 1, fd)
            env[-fd:] = np.linspace(1, 0, fd)
            m[a0:b0] += src * env[:, None]
            rep['fills'].append({'t': [t0, t1], 'gain': round(float(g), 4), 'fill_db': round(float(db(src)), 1)})
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', a.mix],
                       input=m.astype(np.float32).tobytes(), check=True)
    left, _ = holes(m, span)
    rep['holes_after'] = left
    json.dump(rep, open(a.report, 'w'), indent=1)
    print('mix holes before', found, 'after', left)
    if left:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
