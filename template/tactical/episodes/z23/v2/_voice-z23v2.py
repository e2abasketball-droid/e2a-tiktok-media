#!/usr/bin/env python3
"""2-3 ZONE V2 narration = ONE continuous ElevenLabs generation used AS ONE FILE (Continuous Narration Generation).
Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, generations_count 1, short tags only ([authoritative] [explaining] [building]
[confident] [warm]); flow 574ERdSubJYvrwAv5YCQ, generation iOGKXceSkHqx2VqOZ4Sq, 568 cr, 32.29 s. Never regenerate.
No cuts, no inserted silence, no stretch: only the first LEAD_TRIM s of pre-roll are removed so "If" starts at ~0.06 s,
and the file is padded with the take's own floor (not digital zero) to the video length.
Word timings = Scribe on this exact take (z23v2-take-raw.scribe.json) mapped onto the script text (z23v2.words-raw.json).
  python3 tactical/episodes/z23/v2/_voice-z23v2.py --duration 33.3
  -> public/z23v2/voice.wav + tactical/episodes/z23/v2/z23v2.words.json"""
import argparse, json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
SR = 48000; LEAD_TRIM = 0.04
ap = argparse.ArgumentParser(); ap.add_argument('--duration', type=float, required=True); a = ap.parse_args()
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public/z23v2/nathaniel-z23v2-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
x = x[int(LEAD_TRIM * SR):]
n = int(a.duration * SR)
if len(x) < n:
    # pad with a low copy of the take's own floor (its quietest 0.25 s), never digital silence
    w = int(0.25 * SR); e = np.convolve(x ** 2, np.ones(w), 'valid'); i = int(np.argmin(e[: len(x) - w]))
    floor = x[i:i + w]
    pad = np.resize(floor, n - len(x)) * np.linspace(1, 0.3, n - len(x)).astype(np.float32)
    x = np.concatenate([x, pad.astype(np.float32)])
x = x[:n]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, 'public/z23v2/voice.wav')], input=x.tobytes(), check=True)
W = json.load(open(os.path.join(D, 'z23v2.words-raw.json')))['words']
json.dump([{'text': w['text'], 'start': round(w['start'] - LEAD_TRIM, 3), 'end': round(w['end'] - LEAD_TRIM, 3)} for w in W],
          open(os.path.join(D, 'z23v2.words.json'), 'w'), indent=0)
print(json.dumps({'duration': round(len(x) / SR, 3), 'first_word': round(W[0]['start'] - LEAD_TRIM, 3), 'last_word_end': round(W[-1]['end'] - LEAD_TRIM, 3)}))
