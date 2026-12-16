#!/usr/bin/env python3
"""Splice-edge audit (E2AL-004 V5, 2026-12-15): find narration pieces that START or END on voiced audio next to digital
silence in a fitted voice track (public/e2alNNN/voice.wav, built by _voice.py from a v3_splice.py take).

Why: v3_splice.py cut the ORIGINAL take between lines at the quietest point of the gap given by the ElevenLabs word
alignment, which is often 0.2-0.35 s LATE. Where two original pieces stay contiguous nothing is lost, but where a piece is
followed by a patch line (or by a later original line) its last 50-260 ms hold the ONSET of the next original word
('A..', 'Ch..', 'Chap..', 'Dro..': owner heard them at 1:28 and 2:27), and a piece that starts after a patch line lost
the onset of its own first word. _voice.py then puts digital silence next to both edges, so they are hard cuts.

  python3 learn/tools/splice_edge_audit.py public/e2al004/voice.wav [--words learn/episodes/E2AL-004/e2al004.fit.words.json]

Reports every edge between a run of exact zeros (>= 50 ms) and audio whose 10 ms next to the edge is above -45 dBFS:
  END   = audio stops on voice (remnant candidate: shows how long the voiced burst is and whether silence precedes it)
  START = audio starts on voice (clipped-onset candidate)
Exit code 1 when any END burst is isolated (silence of >= 40 ms below -60 dB before it), i.e. a remnant.
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 48000
F = int(0.005 * SR)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32)


def db(y):
    return 20 * np.log10(np.sqrt(np.mean(y.astype(np.float64) ** 2)) + 1e-12)


def zero_runs(x, min_s=0.05):
    z = (x == 0).astype(np.int8)
    d = np.diff(np.concatenate([[0], z, [0]]))
    st, en = np.where(d == 1)[0], np.where(d == -1)[0]
    return [(a, b) for a, b in zip(st, en) if b - a >= min_s * SR]


def burst_before(x, i, thr=-60.0, quiet=0.04, look=0.6):
    """walk back from edge i in 5 ms frames while voiced; return (burst start sample, isolated?)"""
    j = i
    lim = max(0, i - int(look * SR))
    while j - F > lim and db(x[j - F:j]) > thr:
        j -= F
    q = x[max(0, j - int(quiet * SR)):j]
    return j, (len(q) > 0 and db(q) < thr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('voice')
    ap.add_argument('--words')
    ap.add_argument('--thr', type=float, default=-45.0)
    ap.add_argument('--min-burst', type=float, default=0.02, help='shortest isolated burst (s) counted as a remnant; E2AL-013 V4 needs 0.01 (15 ms "O.." at 4:26)')
    a = ap.parse_args()
    x = load(a.voice)
    W = json.load(open(a.words)) if a.words else []
    near = lambda t: [w.get('text', w.get('w')) for w in W if abs(w.get('start', w.get('s', 0)) - t) < 0.5 or abs(w.get('end', w.get('e', 0)) - t) < 0.5][:3]
    bad = 0
    out = []
    for zs, ze in zero_runs(x):
        if zs > 0 and db(x[max(0, zs - int(0.01 * SR)):zs]) > a.thr:
            j, iso = burst_before(x, zs)
            dur = (zs - j) / SR
            kind = 'REMNANT' if iso and a.min_burst <= dur < 0.35 else ('take-end' if dur < a.min_burst else 'end-on-voice')
            bad += kind == 'REMNANT'
            out.append(dict(edge='END', t=round(zs / SR, 3), burst_from=round(j / SR, 3), burst_ms=round(dur * 1000), kind=kind, words=near(zs / SR)))
        if ze < len(x) and db(x[ze:ze + int(0.01 * SR)]) > a.thr:
            out.append(dict(edge='START', t=round(ze / SR, 3), first10ms_db=round(db(x[ze:ze + int(0.01 * SR)]), 1), kind='clipped-onset?', words=near(ze / SR)))
    for o in out:
        t = o['t']
        print('%-5s %8.3f  (%d:%06.3f)  %s' % (o['edge'], t, t // 60, t % 60, {k: v for k, v in o.items() if k not in ('edge', 't')}))
    print('remnants:', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
