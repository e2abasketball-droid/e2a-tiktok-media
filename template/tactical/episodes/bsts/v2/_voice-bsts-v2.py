#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER V2 narration (E2A Audio System V2 + Script Integrity): ONE continuous Nathaniel take per version, verified with
a REAL Scribe transcript of the uploaded file (bsts-{v}-take.scribe-words.json, integrity-{v}-raw.json). Used AS IS: no trim
inside, no pauses, no stretch. Reel = take from 0 (no lead: the hook word is on the first frames) + END s after the last word.
  python3 tactical/episodes/bsts/v2/_voice-bsts-v2.py [main|hooks]   (run from template/)"""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.path.abspath(os.path.join(D, '..', '..', '..'))
v = sys.argv[1] if len(sys.argv) > 1 else 'main'
SR = 48000; LEAD = 0.0; END = float(os.environ.get('BSTS2_END', '3.4'))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, f'public/bsts/v2/nathaniel-bsts-v2-{v}-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
J = json.load(open(os.path.join(D, f'v2/bsts-v2-{v}.scribe-words.json')))
W = [w for w in J['words'] if w.get('type', 'word') == 'word']
R = [{'text': w['text'], 'start': round(w['start'] + LEAD, 3), 'end': round(w['end'] + LEAD, 3)} for w in W]
dur = round(R[-1]['end'] + END, 3)
n = int(dur * SR); y = np.zeros(n, np.float32); m = min(len(x), n - int(LEAD * SR)); y[int(LEAD * SR):int(LEAD * SR) + m] = x[:m]
tail = int(0.25 * SR); y[n - tail:] *= np.linspace(1, 0, tail)
os.makedirs(os.path.join(T, f'public/bsts/v2/{v}'), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, f'public/bsts/v2/{v}/voice.wav')], input=y.tobytes(), check=True)
json.dump(R, open(os.path.join(D, f'v2/bsts-v2-{v}.words.json'), 'w'), indent=0)
print(json.dumps({'version': v, 'duration': dur, 'frames': round(dur * 30), 'words': len(R), 'first': R[0]['start'], 'last_end': R[-1]['end']}))
