#!/usr/bin/env python3
"""E2AL-014 V8 (owner 2026-12-28, chapter-intro audit): every chapter card gets its spoken title.

Audit (V7 timeline): only chapter 1 says its title ("How to attack a one-three-one zone"). Chapters 2-11 and the KEY
TAKEAWAYS summary show a card but the voice goes straight into the explanation 1.0 s later. Cause: script.json never
had spoken chapter titles (no missing file, no muted or trimmed track). Fix = ONLY the missing lines:

  ONE Nathaniel generation (9rR45HW0vcBmpCbkc4m9, eleven_v4, one take, no voice settings, '[calm, clear coaching tone]'),
  147.5 cr, owner standing permission for ElevenLabs (2026-12-16 11:05Z). ElevenLabs flow ZmmZH17zWl62qJr76r2t, TTS node
  QSShMX9zAiuUrWxyDId6, generation oow89A3beR5mbaO0JZOd, Scribe node z97JfikHZRwDEQhEVUxN (0 cr).
  Files: public/e2al014/titles-v8.mp3 + learn/episodes/E2AL-014/titles-v8.words.json. Never regenerate.

Each title is cut from the take in the middle of its measured pauses (12 ms fades), gain-matched to the active-speech
RMS of the first line of its chapter (same level as the explanation that follows), and inserted on the voice track at
the old card time (inside the existing silence, nothing of the lesson take is cut or moved inside):

  [card appears] 0.45 s -> title -> 1.0 s natural pause -> explanation (unchanged samples, only shifted later)

All later words shift by the inserted length; titles are NOT in e2al014.fit.words.json (curve, captions and plays keep
their text anchors) but in titles-fit.json, which _gen-e2al014.py uses for the chapter cuts. Runs after
splice_edge_audit and before _outro.py.

  python3 learn/episodes/E2AL-014/_titles.py public/e2al014/voice.wav     (from template/, in place)
"""
import json, os, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
LEAD = 0.45          # card -> title
PAUSE = 1.0          # title -> explanation
# chapter card number, first script line of the chapter, offset of the old cut before that line, title text
CH = [(2, 2, 1.0, 'Weaknesses of the one-three-one.'), (3, 6, 1.0, 'Offensive positioning.'), (4, 9, 1.0, 'The two-guard front.'),
      (5, 12, 1.0, 'Attacking the corners.'), (6, 15, 1.0, 'Baseline movement and short corner.'), (7, 18, 1.0, 'Using the high post.'),
      (8, 21, 1.0, 'Skip passes and ball reversal.'), (9, 24, 1.0, 'Escaping traps.'), (10, 27, 1.0, 'Attacking numerical advantages.'),
      (11, 30, 1.0, 'Common mistakes.'), (12, 35, 0.35, 'Key takeaways.')]


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def active_rms(y):
    n = int(0.05 * SR)
    fr = y[:len(y) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(fr ** 2, axis=1))
    return float(np.sqrt(np.mean(r[r > r.max() * 10 ** (-30 / 20)] ** 2)))


def segments(x):
    """speech pieces of the title take, split at pauses >= 0.30 s below -50 dBFS (10 ms frames)"""
    h = SR // 100
    db = 20 * np.log10(np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h) ** 2, axis=1)) + 1e-9)
    loud = db > -50
    runs, s = [], None
    for i, v in enumerate(loud):
        if v and s is None:
            s = i
        if not v and s is not None:
            if np.all(~loud[i:i + 30]) or i + 30 >= len(loud):
                runs.append([s, i])
                s = None
    if s is not None:
        runs.append([s, len(loud)])
    return [(a / 100, b / 100) for a, b in runs if b - a > 20]


path = sys.argv[1]
v = load(path)
wp = os.path.join(D, 'e2al014.fit.words.json')
words = json.load(open(wp))
take = load(os.path.join(T, 'public/e2al014/titles-v8.mp3'))
tw = json.load(open(os.path.join(D, 'titles-v8.words.json')))
tw = tw[[w['text'].endswith(']') for w in tw].index(True) + 1:]          # drop the direction tag
seg = segments(take)
assert len(seg) == len(CH), f'title take: {len(seg)} pieces, expected {len(CH)}: {seg}'
# each piece must hold exactly the words of its title (alignment of the take)
for (a, b), c in zip(seg, CH):
    got = ' '.join(w['text'] for w in tw if a - 0.15 <= w['start'] < b)
    assert got == c[3], (got, c[3])

S = lambda k: [w for w in words if w['line'] == k][0]['start']
fade = int(0.012 * SR)
out, rep, ins, pos, shift = [], [], [], 0, 0.0
for (a, b), (n, k, off, text) in zip(seg, CH):
    P0 = S(k) - off                                    # old card time
    # real speech onset of the chapter's first line (first 10 ms frame above -50 dBFS from 0.3 s before the card)
    h = SR // 100
    j = int((P0 - 0.3) * SR)
    fr = v[j:j + int(3.0 * SR)][:int(3.0 * SR) // h * h].reshape(-1, h)
    onset = (j + int(np.argmax(np.max(np.abs(fr), axis=1) > 10 ** (-50 / 20))) * h) / SR
    P = min(P0, onset - 0.08)                          # insert inside the silence before the voice
    i = int(round(P * SR))
    win = v[max(0, i - int(0.1 * SR)):i + int(0.05 * SR)]
    assert np.max(np.abs(win)) < 1e-3, f'voice not silent at the chapter {n} card ({P:.3f} s)'
    clip = take[int((a - 0.06) * SR):int((b + 0.08) * SR)].copy()
    clip[:fade] *= np.linspace(0, 1, fade)
    clip[-fade:] *= np.linspace(1, 0, fade)
    first = [w for w in words if w['line'] == k]
    ref = active_rms(v[int(first[0]['start'] * SR):int(first[-1]['end'] * SR)])
    g = ref / active_rms(clip)
    extra = max(0.0, PAUSE - 0.08 - (onset - P))      # title end (clip has 0.08 s tail) -> voice onset = PAUSE
    block = np.concatenate([np.zeros(int(round(LEAD * SR)), np.float32), clip * g, np.zeros(int(round(extra * SR)), np.float32)])
    out += [v[pos:i], block]
    pos = i
    H = len(block) / SR
    at = P + shift
    t_start = at + LEAD + 0.06
    t_end = at + LEAD + (len(clip) / SR) - 0.08
    rep.append({'chapter': n, 'line': k, 'text': text, 'at': round(at, 3), 'start': round(t_start, 3), 'end': round(t_end, 3),
                'next_word': round(S(k) + shift + H, 3), 'voice_onset': round(onset + shift + H, 3),
                'pause_after': round(onset + shift + H - t_end, 3), 'old_card': round(P0, 3), 'inserted_s': round(H, 3),
                'gain_db': round(20 * np.log10(g), 2), 'take_s': [round(a, 3), round(b, 3)]})
    ins.append((P, H))
    shift += H
out.append(v[pos:])
y = np.concatenate(out).astype(np.float32)
for w in words:                                        # shift in ORIGINAL time: every insertion at or before the word
    d = sum(H for P, H in ins if P <= w['start'])
    w['start'], w['end'] = round(w['start'] + d, 3), round(w['end'] + d, 3)
json.dump(words, open(wp, 'w'))
json.dump({'source': 'titles-v8.mp3 (flow ZmmZH17zWl62qJr76r2t, generation oow89A3beR5mbaO0JZOd)', 'lead': LEAD, 'pause': PAUSE,
           'added_s': round(shift, 3), 'titles': rep}, open(os.path.join(D, 'titles-fit.json'), 'w'), indent=1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', path],
               input=y.tobytes(), check=True)
for r in rep:
    print(f"ch{r['chapter']:>2} {r['start']:8.3f}-{r['end']:8.3f} pause {r['pause_after']:.2f} gain {r['gain_db']:+.1f} dB  {r['text']}")
print('added', round(shift, 3), 's')
