#!/usr/bin/env python3
"""E2AL-019 V3 voice splice (owner 20 Dec 2026 14:32Z: 3 v 2 spacing from 4:22). The ONE V1 take (never regenerated)
keeps every line except 39 and 41, which come from ONE patch take (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, one
generation, no voice settings; 347 cr; flow GJntxh3kUsu3OwoYzijH node 7Rev6sMv3GJLoU45hkCx gen yft9ZSjUBz6fKmBmTG7z,
v3/patch-v3.mp3 sha256 72f66134...). Never regenerate.

Every seam is cut at the quietest 20 ms inside a silence measured by ffmpeg (take side and patch side), so no word is
clipped. Output: public/e2al019/take-raw.v3.flac + e2al019.words.v3.json (same format as e2al019.words.json), then
_voice.py runs unchanged with E2AL19_RAW / E2AL19_WORDS.

  python3 learn/episodes/E2AL-019/v3/_voice_v3.py      (from template/)
"""
import json, os, re, subprocess, sys
import numpy as np

V3 = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(V3)
sys.path.insert(0, D)
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
from importlib import util
spec = util.spec_from_file_location('v', os.path.join(D, '_voice.py'))
V = util.module_from_spec(spec)
spec.loader.exec_module(V)
norm = V.norm
REPLACE = (39, 41)                 # script lines replaced by patch lines 0 and 1
TAKE = os.path.join(T, 'public/e2al019/take-raw.mp3')
PATCH = os.path.join(V3, 'patch-v3.mp3')
OUT = os.path.join(T, 'public/e2al019/take-raw.v3.flac')
OUTW = os.path.join(D, 'e2al019.words.v3.json')


def seam(x, sil, e, s):
    """cut point between a word ending at e and the next starting at s: middle of the measured silence nearest to them"""
    cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.12]
    assert cand, ('no silence', e, s)
    a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
    q = (b - a) / 4
    return V.quietest(x, a + q, b - q), (a, b)


def main():
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    patch = json.load(open(os.path.join(V3, 'patch_v3.json')))['lines']
    for k, (_, txt) in zip(REPLACE, patch):
        assert norm(lines[k][1]) == norm(txt), ('script.json line %d must already hold the V3 text' % k)
    words = json.load(open(os.path.join(D, 'e2al019.words.json')))
    pw = [w for w in json.load(open(os.path.join(V3, 'patch-v3.words.raw.json')))['words'] if w['type'] == 'word']
    k = next(i for i, w in enumerate(pw) if w['text'].endswith(']'))     # the direction tag is not spoken
    pw = pw[k + 1:]
    x, y = V.load(TAKE), V.load(PATCH)
    sx, sy = V.silences(TAKE, d=0.12), V.silences(PATCH, d=0.12)
    # take words per line, from the V2 script (old texts)
    old = json.load(open(os.path.join(V3, 'script.v2.json')))['lines']
    L, i = [], 0
    for _, text in old:
        n = len(text.split()); L.append(words[i:i + n]); i += n
    assert i == len(words)
    P, i = [], 0
    for _, text in patch:
        n = len(text.split()); seg = pw[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(t) for t in text.split()], [w['text'] for w in seg]
        P.append(seg); i += n
    assert i == len(pw)
    # take seams: before / after each replaced line; patch seams: before line 0, between, after line 1
    tcut = {}
    for k in REPLACE:
        tcut[(k, 'a')] = seam(x, sx, L[k - 1][-1]['e'], L[k][0]['s'])
        tcut[(k, 'b')] = seam(x, sx, L[k][-1]['e'], L[k + 1][0]['s'])
    p_start = max(0.0, P[0][0]['start'] - 0.12)
    pmid = seam(y, sy, P[0][-1]['end'] - 0.4, P[1][0]['start'])     # alignment ends run late: lean on the silence
    p_end = len(y) / SR
    segs = [('take', 0.0, tcut[(39, 'a')][0]), ('patch', p_start, pmid[0]), ('take', tcut[(39, 'b')][0], tcut[(41, 'a')][0]),
            ('patch', pmid[0], p_end), ('take', tcut[(41, 'b')][0], len(x) / SR)]
    out, newwords, t = [], [], 0.0
    li = 0
    for kind, a, b in segs:
        src = x if kind == 'take' else y
        out.append(src[int(round(a * SR)):int(round(b * SR))])
        if kind == 'take':
            for k, seg in enumerate(L):
                if k in REPLACE:
                    continue
                for w in seg:
                    if a <= w['s'] < b:
                        newwords.append({'w': w['w'], 's': round(t + w['s'] - a, 3), 'e': round(t + w['e'] - a, 3)})
        else:
            for w in P[li]:
                newwords.append({'w': w['text'], 's': round(t + max(w['start'], a) - a, 3), 'e': round(t + min(w['end'], b) - a, 3)})
            li += 1
        t += (b - a)
    z = np.concatenate(out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'flac', OUT],
                   input=z.tobytes(), check=True)
    newwords.sort(key=lambda w: w['s'])
    # check: new word list == the V3 script, in order
    flat = [norm(t).replace('meter', 'metre') for _, text in lines for t in text.split()]   # SYS-10 respelled the caption, the take says metre
    got = [norm(w['w']).replace('meter', 'metre') for w in newwords]
    if got != flat:
        j = next((i for i, (u, v) in enumerate(zip(got, flat)) if u != v), min(len(got), len(flat)))
        raise SystemExit(f'word order mismatch at {j}: {got[j-3:j+4]} vs {flat[j-3:j+4]} ({len(got)} vs {len(flat)})')
    json.dump(newwords, open(OUTW, 'w'))

    def lvl(sig, c, w=0.04):
        s = sig[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)), 1)
    rep = {'take_cuts': {f'{k}{s}': [round(v[0], 4), [round(u, 3) for u in v[1]], lvl(x, v[0])] for (k, s), v in tcut.items()},
           'patch_cuts': {'start': p_start, 'mid': [round(pmid[0], 4), [round(u, 3) for u in pmid[1]], lvl(y, pmid[0])], 'end': p_end},
           'out_s': round(len(z) / SR, 3), 'words': len(newwords)}
    json.dump(rep, open(os.path.join(V3, 'splice-v3.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
