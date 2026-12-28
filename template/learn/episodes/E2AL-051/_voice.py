#!/usr/bin/env python3
"""E2AL-051 narration fit, AUDIO SYSTEM V2 (2026-12-10): NO inserted pauses. ONE continuous Nathaniel take
(9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice settings, one tag; 2,498 cr, 10 Dec 2026 ~20:39Z; flow
nhvez9konmWYRlOVzQB7, node R7LGipSUjek0RzuuzBKo, generation W9dQnlXKznYKVJ2T6Bjc, 332.32 s). Never regenerate.
Word timings: REAL Scribe transcription of the take file (asset h9v08fIKqWkEnkJVVoFj, Scribe node V7zh00vONkz44ZlzBSOh,
generation XaStV9ZwSDsHN2HtxYoo): 901 words, every script word spoken once and in order (only hyphen splits differ).
voice.wav = LEAD of silence (intro card) + the untouched take + TAIL (end card). Nothing else is edited.

  python3 learn/episodes/E2AL-051/_voice.py      (from template/)
"""
import json, os, re, subprocess, difflib

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
RAW = os.path.join(T, 'public/e2al051/take-raw.mp3')
OUT = os.path.join(T, 'public/e2al051/voice.wav')
LEAD, TAIL = 2.2, 3.0
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


def main():
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    sc = json.load(open(os.path.join(D, 'scribe-words.json')))
    sw = [w for w in (sc['words'] if isinstance(sc, dict) else sc) if w.get('type', 'word') == 'word']
    toks = [(k, t) for k, (_, text) in enumerate(lines) for t in text.split()]
    a, b = [norm(t) for _, t in toks], [norm(w['text']) for w in sw]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    times, report = [None] * len(a), []
    for op, i0, i1, j0, j1 in sm.get_opcodes():
        if op == 'equal':
            for i, j in zip(range(i0, i1), range(j0, j1)):
                times[i] = (sw[j]['start'], sw[j]['end'])
        else:
            joined_a, joined_b = ''.join(a[i0:i1]), ''.join(b[j0:j1])
            report.append({'op': op, 'script': a[i0:i1], 'heard': b[j0:j1], 'same_text': joined_a == joined_b})
            assert joined_a == joined_b, ('take differs from the script', report[-1])
            s, e = sw[j0]['start'], sw[j1 - 1]['end']
            n = i1 - i0
            for q, i in enumerate(range(i0, i1)):
                times[i] = (s + (e - s) * q / n, s + (e - s) * (q + 1) / n)
    fit = [{'text': t, 'start': round(LEAD + s, 3), 'end': round(LEAD + e, 3), 'line': k} for (k, t), (s, e) in zip(toks, times)]
    take = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', RAW],
                                capture_output=True, text=True).stdout)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', RAW, '-af', f'adelay={int(LEAD * 1000)}:all=1,apad=pad_dur={TAIL}',
                    '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s24le', OUT], check=True)
    json.dump(fit, open(os.path.join(D, 'e2al051.fit.words.json'), 'w'))
    json.dump([{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in sw], open(os.path.join(D, 'e2al051.words.json'), 'w'))
    rep = {'take_s': round(take, 3), 'voice_s': round(LEAD + take + TAIL, 3), 'lead': LEAD, 'tail': TAIL, 'inserted_pauses': 0,
           'script_words': len(a), 'heard_words': len(b), 'differences': report,
           'words_per_s': round(len(a) / take, 3)}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'differences'}), len(report), 'hyphen diffs')


if __name__ == '__main__':
    main()
