#!/usr/bin/env python3
"""E2AL-024 V2 (owner QA 13 Dec 2026, SYS-11): other lessons are cited by their TITLE, never by number.

The voice says "In lesson twenty-three, we attacked it." The take is NOT regenerated (one take per video): the opening
"In lesson twenty-three," is cut out of the fitted voice with a clean cut in silence, and the rest of the line moves up
to where the line started. The same amount of silence is put back in the pause after the line (after "one rule at a
time."), so every later word keeps its V1 time (all anchors of the edit and the music stay valid). On screen, the title
"How to Attack a Matchup Zone" is shown while the line plays (_gen-e2al024.py).

Cut points measured on the waveform (10 ms RMS, public/e2al024/voice.wav): the line starts at ~14.22 s (silence before);
"twenty-three," ends at ~15.45 s and a real pause (< -60 dB) runs to ~15.56 s, where "we" starts. The cut ends at the
quietest 20 ms of that pause. 10 ms fades on both edges (they sit in silence).

  python3 learn/episodes/E2AL-024/_v2_cut.py   (from template/, after _voice.py)
  in : public/e2al024/voice.wav, learn/episodes/E2AL-024/e2al024.fit.words.json (V1, as written by _voice.py)
  out: public/e2al024/voice.v2.wav, learn/episodes/E2AL-024/e2al024.v2.words.json, .../v2-cut.json (report)
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VIN, VOUT = os.path.join(T, 'public/e2al024/voice.wav'), os.path.join(T, 'public/e2al024/voice.v2.wav')
LINE = 1
DROP = ['In', 'lesson', 'twenty-three,']


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def rms_db(x, a, b):
    s = x[int(a * SR):int(b * SR)]
    return float(20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9))


def quietest(x, a, b, win=0.02):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def onset(x, a, b, db=-50, win=0.005):
    """first 5 ms window above db between a and b"""
    t = a
    while t < b:
        if rms_db(x, t, t + win) > db:
            return t
        t += win
    raise SystemExit(f'no onset between {a} and {b}')


def main():
    words = json.load(open(os.path.join(D, 'e2al024.fit.words.json')))
    L = [i for i, w in enumerate(words) if w['line'] == LINE]
    assert [words[i]['text'] for i in L[:3]] == DROP, [words[i]['text'] for i in L[:3]]
    x = load(VIN)
    w0, w3 = words[L[0]], words[L[3]]                       # "In", "we"
    # line start: last silent point before the speech of "In" (the pause before the line is digital/near silence)
    s_in = onset(x, w0['start'] - 0.4, w0['start'] + 0.2)
    a = s_in - 0.02
    # end of the cut: the quietest 20 ms in the pause before "we" (Scribe times are ~0.05 s off: search +-0.12 s)
    s_we = onset(x, w3['start'] - 0.12, w3['start'] + 0.12, db=-45)
    b = quietest(x, s_we - 0.12, s_we - 0.01)
    assert rms_db(x, a - 0.01, a + 0.01) < -60 and rms_db(x, b - 0.01, b + 0.01) < -55, (rms_db(x, a - 0.01, a + 0.01), rms_db(x, b - 0.01, b + 0.01))
    cut = b - a
    # where the silence goes back: the quietest point in the pause after the line
    e_line, s_next = words[L[-1]]['end'], next(w['start'] for w in words if w['line'] == LINE + 1)
    p = quietest(x, e_line + 0.05, s_next - 0.05)
    assert rms_db(x, p - 0.02, p + 0.02) < -60
    ia, ib, ip = int(round(a * SR)), int(round(b * SR)), int(round(p * SR))
    f = int(0.01 * SR)
    seg = x[ib:ip].copy()
    seg[:f] *= np.linspace(0, 1, f, dtype=np.float32)       # fade-in of "we attacked it..." (starts in silence)
    head = x[:ia].copy()
    head[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    y = np.concatenate([head, seg, np.zeros(ib - ia, np.float32), x[ip:]])
    assert len(y) == len(x)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', VOUT],
                   input=y.tobytes(), check=True)
    out = []
    for i, w in enumerate(words):
        if i in L[:3]:
            continue
        w = dict(w)
        if i in L[3:]:
            w['start'], w['end'] = round(w['start'] - cut, 3), round(w['end'] - cut, 3)
            if i == L[3]:
                w['text'] = w['text'][0].upper() + w['text'][1:]           # "we" -> "We"
                w['start'] = round(max(w['start'], a + 0.02), 3)
        out.append(w)
    json.dump(out, open(os.path.join(D, 'e2al024.v2.words.json'), 'w'))
    rep = {'cut_from': round(a, 4), 'cut_to': round(b, 4), 'cut_s': round(cut, 4), 'silence_back_at': round(p, 4),
           'rms_db_at_cut_from': round(rms_db(x, a - 0.01, a + 0.01), 1), 'rms_db_at_cut_to': round(rms_db(x, b - 0.01, b + 0.01), 1),
           'rms_db_at_insert': round(rms_db(x, p - 0.02, p + 0.02), 1), 'removed_words': DROP,
           'line_v2': ' '.join(w['text'] for w in out if w['line'] == LINE), 'duration_s': round(len(y) / SR, 3)}
    json.dump(rep, open(os.path.join(D, 'v2-cut.json'), 'w'), indent=1)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
