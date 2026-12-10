#!/usr/bin/env python3
"""COACHING CHALLENGE V3 narration (E2A Audio System V2 + Script Integrity).
ONE continuous Nathaniel take (eleven_v4, one paragraph, one 8-word tag), verified with a REAL Scribe transcript of the
uploaded file (tiv3b-take.scribe-words.json) by tools/e2a_script_integrity.py (words, repeats, ending, rate, self-sim).
Used AS IS: no trim inside, no pauses, no stretch. Reel = LEAD + take; the reel ends END s after the last word.
Words for the edit = the Scribe words (what is really said), shifted by LEAD.
  python3 tactical/episodes/ti/v3/_voice-tiv3.py   (run from template/)"""
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
SR = 48000; LEAD = 0.15; END = 0.9
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(T, 'public/ti/v3/nathaniel-tiv3-b-take-raw.mp3'), '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32).copy()
J = json.load(open(os.path.join(D, 'tiv3b-take.scribe-words.json')))
W = [w for w in J['words'] if w.get('type', 'word') == 'word']
R = [{'text': w['text'], 'start': round(w['start'] + LEAD, 3), 'end': round(w['end'] + LEAD, 3)} for w in W]
dur = round(R[-1]['end'] + END, 3)
n = int(dur * SR); y = np.zeros(n, np.float32); m = min(len(x), n - int(LEAD * SR)); y[int(LEAD * SR):int(LEAD * SR) + m] = x[:m]
tail = int(0.25 * SR); y[n - tail:] *= np.linspace(1, 0, tail)   # gentle fade over the room tone after the last word
os.makedirs(os.path.join(T, 'public/ti/v3/b'), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                os.path.join(T, 'public/ti/v3/voice-tiv3b.wav')], input=y.tobytes(), check=True)
json.dump(R, open(os.path.join(D, 'tiv3b.words.json'), 'w'), indent=0)
print(json.dumps({'duration': dur, 'frames': round(dur * 30), 'words': len(R), 'first': R[0]['start'], 'last_end': R[-1]['end']}))
