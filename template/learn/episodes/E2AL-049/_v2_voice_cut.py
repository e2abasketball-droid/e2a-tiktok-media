"""E2AL-049 V2 (13 Dec 2026, audit C-049-3 + C-049-4): run right after _voice.py, before the mix (_audio.sh).
- C-049-3: no spoken cross-reference to another episode by number. The phrase "In E2A Learn forty-five," (words 31-34,
  17.18-19.18 s) is SILENCED in the fitted voice (the take itself is unchanged, no new generation); the line now reads
  "We built this press. Now we break it." Timing is unchanged (the gap 17.10-19.30 s is 2.2 s, under the 2.9 s limit),
  so every cut and the music bed stay where V1 had them.
- C-049-4: US spelling in the caption words (SRT): 'centre' -> 'center'.
Idempotent: works from the V1 word list written by _voice.py."""
import json, os, subprocess
import numpy as np

SR = 48000

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '../../..'))
WAV = os.path.join(T, 'public/e2al049/voice.wav')
FW = os.path.join(D, 'e2al049.fit.words.json')
CUT = ['In', 'E2A', 'Learn', 'forty-five,']

w = json.load(open(FW))
i = next((k for k in range(len(w) - 3) if [x['text'] for x in w[k:k + 4]] == CUT), None)
if i is not None:
    a, b = w[i - 1]['end'] + 0.02, w[i + 4]['start'] - 0.04      # inside the measured silences around the phrase
    sr = SR
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', WAV, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    ia, ib, f = int(a * sr), int(b * sr), int(0.015 * sr)
    g = np.ones(len(x))
    g[ia:ib] = 0.0
    g[ia - f:ia] = np.linspace(1, 0, f)
    g[ib:ib + f] = np.linspace(0, 1, f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', WAV],
                   input=(x * g).astype(np.float32).tobytes(), check=True)
    nxt = w[i + 4]
    nxt['text'] = nxt['text'][0].upper() + nxt['text'][1:]
    del w[i:i + 4]
    print(f'C-049-3: silenced {a:.3f}-{b:.3f} s ("In E2A Learn forty-five,")')
for x in w:
    if x['text'].lower().startswith('centre'):
        x['text'] = 'center' + x['text'][6:]
json.dump(w, open(FW, 'w'))
