#!/usr/bin/env python3
"""E2AL-010 V9 outro (same rule as V6, v6_patch.py step 2; 0 credits). Runs in _audio.sh after _voice.py.

The V9 narration is longer than V5, so the V6 pinned times no longer apply. Here they are measured on the V9 voice:
  outro card = start of 'More' (last line) - 0.4 s (the V5 rule), the 010 'E2A Learn. More than a game.' is removed and the
  E2AL-001 take of the same line is placed so that 'E2A' starts at card + 0.6 s (the card's fade-in); edit end = card + 4.88 s
  (the V5/V6 end-card length). Writes e2al010.v9.json (read by _gen-e2al010.py instead of e2al010.v6.json).
  python3 learn/episodes/E2AL-010/v9_outro.py        (from template/)
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VOICE = os.path.join(T, 'public/e2al010/voice.wav')
TAKE001 = os.path.join(T, 'public/e2al001/take-raw.v3.flac')
SRC001 = (264.555, 267.280)      # E2AL-001 take: silence before 'E2A' -> after 'game.' (line 44), see v6_patch.py
ONSET001 = 264.575
LEAD, CARD_LEN = 0.6, 4.88
XF = int(0.004 * SR)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def main():
    x = load(VOICE)
    fp = os.path.join(D, 'e2al010.fit.words.json')
    w = json.load(open(fp))
    last = max(k['line'] for k in w)
    l60 = [k for k in w if k['line'] == last]
    assert [k['text'] for k in l60] == ['E2A', 'Learn.', 'More', 'than', 'a', 'game.'], l60
    prev_end = max(k['end'] for k in w if k['line'] == last - 1)
    card = round(l60[2]['start'] - 0.4, 3)
    i = lambda t: int(round(t * SR))
    # the word alignment runs ~0.4 s late: cut from the first MEASURED pause (>= 0.1 s under -60 dB) after the previous line
    fr = int(0.01 * SR)
    j0 = i(prev_end - 0.7)
    seg_db = [20 * np.log10(np.sqrt(np.mean(x[j:j + fr] ** 2)) + 1e-9) for j in range(j0, i(l60[0]['start']), fr)]
    k0 = next(k for k in range(len(seg_db) - 10) if max(seg_db[k:k + 10]) < -60)
    a0, b0 = j0 + (k0 + 3) * fr, i(min(len(x) / SR, l60[-1]['end'] + 0.35))
    x[a0:b0] = 0.0
    t1 = load(TAKE001)
    seg = t1[i(SRC001[0]):i(SRC001[1])].copy()
    r = np.linspace(0, 1, XF, dtype=np.float32)
    seg[:XF] *= r
    seg[-XF:] *= r[::-1]
    at = card + LEAD - (ONSET001 - SRC001[0])
    end = round(card + CARD_LEN, 3)
    n = i(end)
    if len(x) < n:
        x = np.concatenate([x, np.zeros(n - len(x), np.float32)])
    x = x[:n]
    s = i(at)
    assert s > a0 - i(0.3) and s + len(seg) < n, (at, end)
    x[s:s + len(seg)] += seg
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', VOICE],
                   input=x.astype(np.float32).tobytes(), check=True)
    w001 = json.load(open(os.path.join(os.path.dirname(D), 'E2AL-001', 'e2al001.words.v3.json')))[-6:]
    assert [z['w'] for z in w001] == ['E2A', 'Learn.', 'More', 'than', 'a', 'game.'], w001
    off = at - SRC001[0]
    for k, z in zip(l60, w001):
        k['start'], k['end'] = round(z['s'] + off, 3), round(min(z['e'] + off, end - 0.6), 3)
    json.dump(w, open(fp, 'w'))
    json.dump({'note': 'V9 (owner 2026-12-28): outro card = start of "More" - 0.4 s; E2AL-001 outro voice at card + 0.6 s; '
               'end = card + 4.88 s (v9_outro.py)', 'outro_card': card, 'outro_voice_lead': LEAD, 'end': end},
              open(os.path.join(D, 'e2al010.v9.json'), 'w'), indent=1)
    print(f'V9 outro: card {card} s, E2A onset {card + LEAD:.3f} s, end {end} s')


if __name__ == '__main__':
    main()
