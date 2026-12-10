#!/usr/bin/env python3
"""STACK PICK-AND-ROLL REMASTERED narration = ONE continuous ElevenLabs generation (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1). Never regenerate. The take holds the main script, then hook B, then hook C (natural pauses between them).
 --part main : take 0 -> MAIN_END (inside the natural pause after "basketball."), no internal cut, no inserted silence, no stretch.
 --part hookb / hookc : one natural segment each, used only by the short hook previews.
Padding uses a low copy of the take's own floor, never digital zero. Word timings: stkr-take.words.json (_align-stkr.py).
  python3 tactical/episodes/stkr/_voice-stkr.py --part main --duration 31.0"""
import argparse, json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..'))
SR = 48000; LEAD_TRIM = 0.0
MAIN_END = 28.92      # "basketball." ends 28.658; hook B "Want" starts 29.156 (pause 28.63-29.18)
HOOKB_START, HOOKB_END = 28.98, 32.16   # "pick-and-roll." ends ~32.04; hook C "The" 32.312
HOOKC_START = 32.18
PARTS = {'main': (LEAD_TRIM, MAIN_END, 'voice.wav', 'stkr.words.json'),
         'hookb': (HOOKB_START, HOOKB_END, 'voice-hookb.wav', 'stkr-hookb.words.json'),
         'hookc': (HOOKC_START, None, 'voice-hookc.wav', 'stkr-hookc.words.json')}
ap = argparse.ArgumentParser(); ap.add_argument('--part', choices=list(PARTS), default='main')
ap.add_argument('--duration', type=float, required=True); a = ap.parse_args()
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public/stkr/nathaniel-stkr-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
w = int(0.25 * SR); e = np.convolve(x ** 2, np.ones(w), 'valid'); i = int(np.argmin(e[: len(x) - w])); floor = x[i:i + w].copy()
s0, s1, out, wout = PARTS[a.part]
seg = x[int(s0 * SR):(int(s1 * SR) if s1 else len(x))].copy()
fade = int(0.03 * SR); seg[-fade:] *= np.linspace(1, 0, fade)
n = int(a.duration * SR)
if len(seg) < n:
    pad = np.resize(floor, n - len(seg)) * np.linspace(1, 0.3, n - len(seg)).astype(np.float32)
    seg = np.concatenate([seg, pad.astype(np.float32)])
seg = seg[:n]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, 'public/stkr', out)], input=seg.astype(np.float32).tobytes(), check=True)
W = json.load(open(os.path.join(D, 'stkr-take.words.json'))); W = W['words'] if isinstance(W, dict) else W
hi = s1 if s1 else 1e9
W = [{'text': q['text'], 'start': round(max(0.0, q['start'] - s0), 3), 'end': round(q['end'] - s0, 3)} for q in W if s0 <= q['start'] < hi]
json.dump(W, open(os.path.join(D, wout), 'w'), indent=0)
print(json.dumps({'part': a.part, 'duration': round(len(seg) / SR, 3), 'words': len(W), 'first': W[0], 'last': W[-1]}))
