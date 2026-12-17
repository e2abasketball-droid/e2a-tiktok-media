#!/usr/bin/env python3
"""TRIPLE SCREEN ZONE OVERLOAD **V2** narration = ONE continuous ElevenLabs generation (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1; flow CRP1itixOFopldb6FM4R, generation h3HNDP9yIqmB2PwxSgVK, 960 cr, 38.6 s). Never regenerate.
The take holds the owner's script (main, ends "...European basketball.") followed by the hook B line.
 --part main : take from 0 to MAIN_END (natural pause after "basketball."), no internal cut, no inserted silence, no stretch.
 --part hookb: take from HOOKB_START to the end (used only by the hook B preview / trial reel; one natural segment).
Padding to the video length uses a low copy of the take's own floor, never digital zero.
Word timings = Scribe on this exact take (tsz-take-raw.scribe.json) mapped onto the script text (tsz.words-raw.json).
  python3 tactical/episodes/tsz/_voice-tsz.py --part main --duration 36.0 -> public/tsz/voice.wav + tsz/tsz.words.json
  python3 tactical/episodes/tsz/_voice-tsz.py --part hookb --duration 4.0 -> public/tsz/voice-hookb.wav + tsz/tsz-hookb.words.json"""
import argparse, json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
SR = 48000; LEAD_TRIM = 0.04
MAIN_END = 34.25      # "basketball." ends 33.94; hook B "Stop" starts 34.62
HOOKB_START = 34.30
ap = argparse.ArgumentParser(); ap.add_argument('--part', choices=['main', 'hookb'], default='main')
ap.add_argument('--duration', type=float, required=True); a = ap.parse_args()
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public/tsz2/nathaniel-tsz2-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
w = int(0.25 * SR); e = np.convolve(x ** 2, np.ones(w), 'valid'); i = int(np.argmin(e[: len(x) - w])); floor = x[i:i + w].copy()
if a.part == 'main':
    off = LEAD_TRIM; seg = x[int(LEAD_TRIM * SR):int(MAIN_END * SR)]
else:
    off = HOOKB_START; seg = x[int(HOOKB_START * SR):]
fade = int(0.03 * SR); seg = seg.copy(); seg[-fade:] *= np.linspace(1, 0, fade)   # end inside the natural pause: 30 ms tail fade only
n = int(a.duration * SR)
if len(seg) < n:
    pad = np.resize(floor, n - len(seg)) * np.linspace(1, 0.3, n - len(seg)).astype(np.float32)
    seg = np.concatenate([seg, pad.astype(np.float32)])
seg = seg[:n]
out = 'voice.wav' if a.part == 'main' else 'voice-hookb.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, 'public/tsz2', out)], input=seg.astype(np.float32).tobytes(), check=True)
W = json.load(open(os.path.join(D, 'tsz2.words-raw.json')))['words']
lo, hi = (0, MAIN_END) if a.part == 'main' else (HOOKB_START, 1e9)
W = [{'text': q['text'], 'start': round(q['start'] - off, 3), 'end': round(q['end'] - off, 3)} for q in W if lo <= q['start'] < hi]
json.dump(W, open(os.path.join(D, 'tsz2.words.json' if a.part == 'main' else 'tsz2-hookb.words.json'), 'w'), indent=0)
print(json.dumps({'part': a.part, 'duration': round(len(seg) / SR, 3), 'words': len(W), 'first_word': W[0]['start'], 'last_word_end': W[-1]['end']}))
