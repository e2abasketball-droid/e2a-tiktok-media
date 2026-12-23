#!/usr/bin/env python3
"""E2AL-012 V4 voice (owner review 2026-12-20, thread "Corregir high post y outro del Learn 012").

Starts from the V3 fitted voice (_voice.py, the ONE original take, never regenerated) and changes three places only:
  1. line 26 (high post catch) -> "If it gets in, X1 pressures and protects the rim. The wings are ready to help."
  2. line 27 "Drive? Wall up." -> "Drive? The wing helps. Ex-out."   (rest of line 27 untouched)
     1+2 = ONE Nathaniel patch generation (eleven_v4, 69 cr, flow yAcMeIY6G4IgM8BsHF1j node XtOW515EdmNJA5Mtito5
     gen b5NURZRFbvSh8oSGBoDH) = public/e2al012/patch-v4.mp3. NEVER regenerate.
  3. line 61 outro -> the E2A LEARN standard outro (E2AL-001 audio, learn/tools/outro_standard.py), voice onset on the
     end-card cut.
Region bounds are MEASURED silences in the V3 voice (the fit words run 0.1-0.4 s late against the audio here).
  python3 learn/episodes/E2AL-012/_voice.py && python3 learn/episodes/E2AL-012/_v4_voice.py     (from template/)
  -> public/e2al012/voice.wav (overwritten), learn/episodes/E2AL-012/e2al012.fit.words.json (V4)
"""
import json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'tools'))
from outro_standard import load, save, apply as outro, SR  # noqa: E402

VOICE = os.path.join(T, 'public/e2al012/voice.wav')
PATCH = os.path.join(T, 'public/e2al012/patch-v4.mp3')
WORDS = os.path.join(D, 'e2al012.fit.words.json')
V3W = os.path.join(D, 'e2al012.fit.words.v3.json')
CARD = 459.122          # V3 end-card cut (kept: the frame count stays 13,985)

# patch pieces (s inside patch-v4.mp3, measured) -> start in the episode voice; clear = V3 region silenced first
A = dict(src=(0.0, 5.55), at=185.85, clear=(185.55, 191.70))      # line 26, V3 speech 186.42-190.85, "Jump" 191.85
B = dict(src=(5.82, 8.56), at=197.55, clear=(197.05, 200.60))     # "Drive? Wall up." 198.16-199.5, "Reversal" 200.78
# words inside the patch (ElevenLabs alignment, shifted to the measured onsets: A -0.12 s, B -0.39 s)
WA = [('If', .02, .04), ('it', .08, .12), ('gets', .20, .44), ('in,', .52, .96), ('X1', 1.16, 1.56), ('pressures', 1.64, 2.12),
      ('and', 2.20, 2.28), ('protects', 2.36, 2.84), ('the', 2.92, 3.00), ('rim.', 3.08, 3.56), ('The', 3.80, 3.84),
      ('wings', 3.88, 4.28), ('are', 4.36, 4.44), ('ready', 4.52, 4.76), ('to', 4.84, 4.92), ('help.', 5.08, 5.48)]
WB = [('Drive?', 5.877, 6.09), ('The', 6.25, 6.33), ('wing', 6.41, 6.57), ('helps.', 6.65, 7.25), ('Ex-out.', 7.45, 8.25)]


def put(v, p, piece):
    (s0, s1), at, (c0, c1) = piece['src'], piece['at'], piece['clear']
    f = int(0.02 * SR)
    i0, i1 = int(c0 * SR), int(c1 * SR)
    v[i0:i0 + f] *= np.linspace(1, 0, f, dtype=np.float32)
    v[i1 - f:i1] *= np.linspace(0, 1, f, dtype=np.float32)
    v[i0 + f:i1 - f] = 0.0
    seg = p[int(s0 * SR):int(s1 * SR)].copy()
    g = int(0.01 * SR)
    seg[:g] *= np.linspace(0, 1, g, dtype=np.float32); seg[-4 * g:] *= np.linspace(1, 0, 4 * g, dtype=np.float32)
    j = int(at * SR)
    assert at >= c0 and at + len(seg) / SR <= c1, piece
    v[j:j + len(seg)] += seg


if __name__ == '__main__':
    words = json.load(open(WORDS))
    if any(w['text'] == 'Ex-out.' for w in words):
        sys.exit('fit words are already V4: run _voice.py first')
    json.dump(words, open(V3W, 'w'), indent=0)
    v, p = load(VOICE), load(PATCH)
    put(v, p, A); put(v, p, B)
    off_a, off_b = A['at'] - A['src'][0], B['at'] - B['src'][0]
    l27 = [w for w in words if w['line'] == 27]
    k = [w['text'] for w in l27].index('Drive?')
    new27 = l27[:k] + [{'text': t, 'start': round(off_b + s, 3), 'end': round(off_b + e, 3), 'line': 27} for t, s, e in WB] + l27[k + 3:]
    new26 = [{'text': t, 'start': round(off_a + s, 3), 'end': round(off_a + e, 3), 'line': 26} for t, s, e in WA]
    out = []
    for w in words:
        if w['line'] == 26:
            if new26: out += new26; new26 = []
        elif w['line'] == 27:
            if new27: out += new27; new27 = []
        else:
            out.append(w)
    v, out = outro(v, out, CARD)
    save(VOICE, v)
    json.dump(out, open(WORDS, 'w'), indent=0)
    print('V4 voice', len(v) / SR, 's; words', len(out))
