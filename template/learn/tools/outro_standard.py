#!/usr/bin/env python3
"""E2A LEARN standard outro voice (owner rule 2026-12-20, thread "Corregir high post y outro del Learn 012").

The reference closing line "E2A Learn. More than a game." is the exact Nathaniel audio heard in E2AL-001 (V7 master):
public/learn/outro/e2a-learn-outro-ref.wav = E2AL-001 voice.wav 301.80-304.70 s (rebuilt from the E2AL-001 pipeline on
media branch claude/project-thread-i3bskk; its mix matches the V7 master audio at lag 0). It is REUSED, never
regenerated, for every E2A Learn video whose closing line has a problem (long pauses, clipped words, duplicates).

Use (from template/): replaces the episode's last line in the fitted voice with the reference so that the first
phoneme starts AT the end-card cut, and rewrites that line's words in the fit-words file.

  python3 learn/tools/outro_standard.py --voice public/e2alNNN/voice.wav --words .../e2alNNN.fit.words.json \
      --card 459.122 [--line 61] [--clear-from 458.9] [--out-voice V] [--out-words W]

Then build the episode with the end card cut at --card (the line now starts card + ONSET_LAG).
"""
import argparse, json, os, subprocess
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', '..', 'public', 'learn', 'outro', 'e2a-learn-outro-ref.wav')
ONSET = 0.07        # first voiced 10 ms frame inside the reference file (measured, -50 dB)
ONSET_LAG = 0.03    # the voice starts 30 ms after the end-card cut (the card fades in from frame 1)
# word timings inside the reference file (E2AL-001 fit words, corrected to the measured onset)
REF_WORDS = [('E2A', 0.06, 0.70), ('Learn.', 0.86, 1.66), ('More', 1.78, 1.90), ('than', 1.98, 2.06),
             ('a', 2.14, 2.18), ('game.', 2.22, 2.84)]


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def save(p, x):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', p],
                   input=x.astype(np.float32).tobytes(), check=True)


def apply(voice, words, card, line=None, clear_from=None):
    """voice: float32 mono 48 kHz array; words: fit-word list (dicts with text/start/end/line). Returns (voice, words)."""
    ref = load(REF)
    line = words[-1]['line'] if line is None else line
    old = [w for w in words if w['line'] == line]
    a = clear_from if clear_from is not None else min(old[0]['start'] - 0.45, card)
    at = card + ONSET_LAG - ONSET                    # where the reference file starts
    v = voice.copy()
    i0, i1 = int(round(a * SR)), int(round(max(old[-1]['end'] + 0.5, at + len(ref) / SR) * SR))
    fade = int(0.02 * SR)
    v[i0:i0 + fade] *= np.linspace(1, 0, fade, dtype=np.float32)
    v[i0 + fade:i1] = 0.0
    j = int(round(at * SR))
    need = j + len(ref)
    if need > len(v):
        v = np.concatenate([v, np.zeros(need - len(v), np.float32)])
    v[j:j + len(ref)] += ref
    keep = [w for w in words if w['line'] != line]
    new = [{'text': t, 'start': round(at + s, 3), 'end': round(at + e, 3), 'line': line} for t, s, e in REF_WORDS]
    return v, keep + new


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', required=True); ap.add_argument('--words', required=True)
    ap.add_argument('--card', type=float, required=True); ap.add_argument('--line', type=int)
    ap.add_argument('--clear-from', type=float); ap.add_argument('--out-voice'); ap.add_argument('--out-words')
    a = ap.parse_args()
    v, w = apply(load(a.voice), json.load(open(a.words)), a.card, a.line, a.clear_from)
    save(a.out_voice or a.voice, v)
    json.dump(w, open(a.out_words or a.words, 'w'), indent=0)
    print('outro', w[-6]['start'], '->', w[-1]['end'])
