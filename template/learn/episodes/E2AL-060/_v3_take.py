#!/usr/bin/env python3
"""E2AL-060 V3 (owner 20 Dec 2026): build the V3 narration source = the ORIGINAL 10 Dec take (public/e2al060/take-raw.mp3,
2,422 cr, never regenerated) with the ONE V3 patch take (public/e2al060/patch-v3.mp3, Nathaniel eleven_v4, 210 cr, flow
MW5lIKiRxkfddXaV1LDr node A7KCE7iYSOOgtKM1KY98 gen UNxBS2Eti39nrMEn1siB, never regenerate) inserted between original
script lines 44 and 45 (pre-switch: the reverse mismatch). The original take is cut ONCE, at the quietest 20 ms inside the
silence that ffmpeg measured between those two lines; nothing else of it changes (no stretch, no re-join). The patch is
gain-matched to the take (integrated loudness) and framed by 0.35 s of silence so _voice.py finds measured silences on
both new joins.

  python3 learn/episodes/E2AL-060/_v3_take.py      (from template/)
  -> public/e2al060/take-raw.v3.wav (gitignored, rebuilt from the two committed mp3s), e2al060.v3.words.json
"""
import json, os, re, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, D)
from _voice import load, silences, quietest, SR, norm  # noqa: E402

ORIG = os.path.join(T, 'public/e2al060/take-raw.mp3')
PATCH = os.path.join(T, 'public/e2al060/patch-v3.mp3')
OUT = os.path.join(T, 'public/e2al060/take-raw.v3.wav')
FRAME = 0.35


def lufs(p):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1])


def main():
    sc = json.load(open(os.path.join(D, 'script.json')))
    pj = json.load(open(os.path.join(D, 'patch_v3.json')))
    ins = pj['insert_after']
    lines_v2 = sc['lines_v2']
    wo = json.load(open(os.path.join(D, 'e2al060.words.json')))
    wp = json.load(open(os.path.join(D, 'e2al060.patch-v3.words.json')))
    n_before = sum(len(t.split()) for _, t in lines_v2[:ins + 1])
    e44, s45 = wo[n_before - 1]['e'], wo[n_before]['s']
    x = load(ORIG)
    sil = [(a, b) for a, b in silences(ORIG) if b > e44 - 0.45 and a < s45 + 0.45]
    a, b = min(sil, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e44 + s45) / 2))
    q = (b - a) / 4
    c = quietest(x, a + q, b - q)
    y = load(PATCH) * 10 ** ((lufs(ORIG) - lufs(PATCH)) / 20)
    z = np.zeros(int(FRAME * SR), np.float32)
    ci = int(round(c * SR))
    out = np.concatenate([x[:ci], z, y, z, x[ci:]])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=out.astype(np.float32).tobytes(), check=True)
    off_p = ci / SR + FRAME
    off_o = len(y) / SR + 2 * FRAME
    words = [dict(w) for w in wo[:n_before]] + [{'w': w['w'], 's': round(w['s'] + off_p, 3), 'e': round(w['e'] + off_p, 3)} for w in wp] \
        + [{'w': w['w'], 's': round(w['s'] + off_o, 3), 'e': round(w['e'] + off_o, 3)} for w in wo[n_before:]]
    # check against the V3 script
    flat = [t for _, line in sc['lines'] for t in line.split()]
    assert [norm(w['w']) for w in words] == [norm(t) for t in flat], 'V3 words != V3 script'
    json.dump(words, open(os.path.join(D, 'e2al060.v3.words.json'), 'w'))
    lvl = float(20 * np.log10(np.sqrt(np.mean(x[ci - 1920:ci + 1920] ** 2)) + 1e-9))
    print(f'cut {c:.4f} s in silence [{a:.3f}, {b:.3f}] ({lvl:.1f} dBFS +-40 ms); patch {len(y) / SR:.2f} s; V3 take {len(out) / SR:.2f} s')


if __name__ == '__main__':
    main()
