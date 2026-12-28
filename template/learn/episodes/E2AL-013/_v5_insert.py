#!/usr/bin/env python3
"""E2AL-013 V5 (owner 20 Dec 2026, "skip pass directo a la esquina"): insert the NEW stunt explanation into the fitted V4
voice track, after script line 32 ("Skip to the far corner ... arrives with high hands.").

The new lines are ONE continuous Nathaniel patch take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice settings,
157 cr, ElevenLabs flow RgKtaEhwVC8YrvEcK5lB): it is inserted WHOLE (no cut inside it), gain-matched to the active-speech
RMS of line 32, with a 12 ms fade at both ends, inside the measured silence between line 32 and line 33 (quietest 20 ms).
Every V4 word keeps its audio sample for sample; the words after the insert move by the inserted length. Never regenerate
the patch: public/e2al013/patch-v5.mp3 + learn/episodes/E2AL-013/patch-v5.words.json are the take and its words.

  python3 learn/episodes/E2AL-013/_v5_insert.py     (from template/, after _voice.py + splice_edge_fix in _audio.sh)
  in : public/e2al013/voice.wav (V4 fit), e2al013.fit.words.json (V4, 46 lines), script.json (V5, 49 lines), curve.V4.json
  out: public/e2al013/voice.wav (V5), e2al013.fit.words.json (V5 line indexes), curve.json (V5), v5-insert.json
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VOICE = os.path.join(T, 'public/e2al013/voice.wav')
PATCH = os.path.join(T, 'public/e2al013/patch-v5.mp3')
AFTER = 32                # V4 line index the block follows
NEW = 3                   # inserted lines (script.json v3_map 'new' entries after line 32)
PRE, POST = 0.45, 0.75    # extra silence before / after the patch inside the existing 1.46 s gap


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def rms_active(x):
    n = int(0.02 * SR)
    fr = x[:len(x) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(fr ** 2, axis=1))
    act = r[r > 10 ** (-40 / 20)]
    return float(np.sqrt(np.mean(act ** 2))) if len(act) else 1e-9


def main():
    words = json.load(open(os.path.join(D, 'e2al013.fit.words.json')))
    assert max(w['line'] for w in words) == 45, 'expects the V4 fit (46 lines): run _voice.py first'
    pw = json.load(open(os.path.join(D, 'patch-v5.words.json')))
    script = json.load(open(os.path.join(D, 'script.V5.json')))
    assert len(script['lines']) == 46 + NEW and [k for k, _ in script['v3_map'][AFTER + 1:AFTER + 1 + NEW]] == ['new'] * NEW
    x = load(VOICE)
    p = load(PATCH)
    a_end = max(w['end'] for w in words if w['line'] == AFTER)
    b_start = min(w['start'] for w in words if w['line'] == AFTER + 1)
    # quietest 20 ms in the middle of the gap
    i0, i1, n = int((a_end + 0.15) * SR), int((b_start - 0.15) * SR), int(0.02 * SR)
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    cut = (i0 + int(np.argmin(e)) + n // 2)
    t_cut = cut / SR
    # patch: from 10 ms before its first word to 120 ms after its last (tail of the voice), faded 12 ms
    p0 = max(0, int((pw[0]['start'] - 0.06) * SR))
    p1 = min(len(p), int((pw[-1]['end'] + 0.12) * SR))
    seg = p[p0:p1].copy()
    f = int(0.012 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    ref = x[int((min(w['start'] for w in words if w['line'] == AFTER)) * SR):int(a_end * SR)]
    g = rms_active(ref) / rms_active(seg)
    seg *= g
    block = np.concatenate([np.zeros(int(PRE * SR), np.float32), seg, np.zeros(int(POST * SR), np.float32)])
    y = np.concatenate([x[:cut], block, x[cut:]])
    dt = len(block) / SR
    off = t_cut + PRE - p0 / SR
    out = []
    for w in words:
        if w['line'] <= AFTER:
            out.append(w)
    for w in pw:
        out.append({'text': w['text'], 'start': round(w['start'] + off, 3), 'end': round(w['end'] + off, 3), 'line': AFTER + 1 + w['pline']})
    for w in words:
        if w['line'] > AFTER:
            out.append({**w, 'start': round(w['start'] + dt, 3), 'end': round(w['end'] + dt, 3), 'line': w['line'] + NEW})
    # check: the patch words match the V5 script text
    norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
    for k in range(NEW):
        got = norm(' '.join(w['text'] for w in out if w['line'] == AFTER + 1 + k))
        exp = norm(script['lines'][AFTER + 1 + k][1])
        assert got == exp, (k, got, exp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', VOICE],
                   input=y.astype(np.float32).tobytes(), check=True)
    json.dump(out, open(os.path.join(D, 'e2al013.fit.words.json'), 'w'), indent=0)
    cv = json.load(open(os.path.join(D, 'curve.V4.json')))['lines']
    cv = cv[:AFTER + 1] + [[script['lines'][AFTER + 1 + k][1], cv[AFTER][1], cv[AFTER][2]] for k in range(NEW)] + cv[AFTER + 1:]
    json.dump({'lines': cv}, open(os.path.join(D, 'curve.json'), 'w'), indent=1)
    rep = {'insert_at': round(t_cut, 3), 'inserted_s': round(dt, 3), 'gain': round(g, 3), 'patch_cut': [round(p0 / SR, 3), round(p1 / SR, 3)],
           'voice_s': round(len(y) / SR, 3), 'words': len(out)}
    json.dump(rep, open(os.path.join(D, 'v5-insert.json'), 'w'), indent=1)
    print('V5 insert', rep)


if __name__ == '__main__':
    main()
