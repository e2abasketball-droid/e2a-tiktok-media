#!/usr/bin/env python3
"""Splice-edge fix (E2AL-004 V5, 2026-12-15), companion of splice_edge_audit.py. Works on the FITTED voice track only
(no regeneration, no time change, every word keeps its frame):

  REMNANT       the voiced burst at the end of a piece (onset of a dropped original word) is replaced by digital silence
                (it already sits next to digital silence, so the pause is unchanged; the word before it is untouched).
  CLIPPED ONSET the part of the first word that v3_splice.py left in the original take before its cut point is put
                back IN FRONT of the piece, inside the digital silence that precedes it (the word starts 50-220 ms earlier,
                the rest of the piece does not move). Source = public/e2alNNN/take-raw.mp3 (orig pieces are unity gain).

  python3 learn/tools/splice_edge_fix.py --voice public/e2al004/voice.wav --take public/e2al004/take-raw.mp3 \
      --splice learn/episodes/E2AL-004/v3-splice.json --out /tmp/voice.fixed.wav [--report r.json]
"""
import argparse, json, subprocess, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_edge_audit import load, db, zero_runs, burst_before, SR, F  # noqa: E402


def onset_start(x, i, thr=-60.0, look=0.5, margin=0.015):
    j, lim = i, max(0, i - int(look * SR))
    while j - F > lim and db(x[j - F:j]) > thr:
        j -= F
    return max(0, j - int(margin * SR))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', required=True)
    ap.add_argument('--take', required=True)
    ap.add_argument('--splice', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--report')
    ap.add_argument('--thr', type=float, default=-45.0)
    ap.add_argument('--faded-remnants', action='store_true',
                    help='E2AL-010 (16 Dec): also catch remnants whose tail was faded by _voice.py (edge below --thr), '
                         'each one CONFIRMED against the original take (take still voiced right after the burst)')
    ap.add_argument('--min-burst', type=float, default=0.02, help='shortest isolated end burst (s) treated as a remnant (E2AL-013 V4: 0.01, verified vs the take)')
    ap.add_argument('--tail-floor', type=float, default=None, help='dB: extend a removed remnant back while frames are above this (E2AL-013 V4: -75)')
    a = ap.parse_args()
    v = load(a.voice).copy()
    o = load(a.take)
    lines = json.load(open(a.splice))['lines']
    # original pieces whose start is NOT contiguous with the previous original piece (candidates for a clipped onset)
    starts = [l['cut'][0] for k, l in enumerate(lines) if l['src'] == 'orig' and k and
              not (lines[k - 1]['src'] == 'orig' and abs(lines[k - 1]['cut'][1] - l['cut'][0]) < 1e-6)]
    rep = []
    if a.faded_remnants:
        ends = [l['cut'][1] for l in lines if l['src'] == 'orig']
        for zs, ze in zero_runs(v):
            if zs == 0 or db(v[max(0, zs - int(0.01 * SR)):zs]) > a.thr:
                continue                      # leading silence, or a hard edge (handled by the normal pass below)
            j, iso = burst_before(v, zs, thr=-75.0)
            if not (iso and 0.02 <= (zs - j) / SR < 0.35):
                continue
            seg = v[j:zs]
            best = None
            for c in ends:                    # the burst is the tail of an original piece: match it near that cut
                i0 = max(0, int((c - 0.6) * SR))
                win = o[i0:i0 + int(0.9 * SR) + len(seg)]
                if len(win) <= len(seg):
                    continue
                cc = np.correlate(win, seg, 'valid')
                k = int(np.argmax(cc))
                err = db(win[k:k + len(seg)] - seg) - db(seg)
                if best is None or err < best[0]:
                    best = (err, i0 + k + len(seg), c)
            if best is None or best[0] > -30:
                continue
            err, oe, c = best
            after = db(o[oe:oe + int(0.03 * SR)])
            if after > -45:                   # the take keeps talking: the burst is the onset of a dropped word
                v[j:zs] = 0.0
                rep.append(dict(kind='faded_remnant_removed', t0=round(j / SR, 3), t1=round(zs / SR, 3), ms=round((zs - j) / SR * 1000),
                                take_cut=c, take_after_db=round(after, 1), match_err_db=round(err, 1)))
    for zs, ze in zero_runs(v):
        if zs > 0 and db(v[max(0, zs - int(0.01 * SR)):zs]) > a.thr:
            j, iso = burst_before(v, zs)
            if iso and a.min_burst <= (zs - j) / SR < 0.35:
                if a.tail_floor is not None:   # E2AL-013 V4: also clear the soft attack (-58..-67 dB) left before the burst
                    lim = max(0, j - int(0.06 * SR))
                    while j - F > lim and db(v[j - F:j]) > a.tail_floor:
                        j -= F
                    fo = int(0.005 * SR)
                    v[j - fo:j] *= np.linspace(1, 0, fo, dtype=np.float32)
                v[j:zs] = 0.0
                rep.append(dict(kind='remnant_removed', t0=round(j / SR, 3), t1=round(zs / SR, 3), ms=round((zs - j) / SR * 1000)))
        if ze < len(v) and db(v[ze:ze + int(0.01 * SR)]) > a.thr:
            seg = v[ze:ze + int(0.3 * SR)]
            best = None
            for c in starts:          # locate this piece in the original take (exact sample match)
                i0 = int(c * SR) - 2400
                win = o[i0:i0 + 4800 + len(seg)]
                cc = np.correlate(win, seg, 'valid')
                k = int(np.argmax(cc))
                r = win[k:k + len(seg)] - seg
                err = db(r) - db(seg)
                if best is None or err < best[0]:
                    best = (err, i0 + k, c)
            err, oi, c = best
            if err > -30:
                rep.append(dict(kind='onset_not_matched', t=round(ze / SR, 3), err_db=round(err, 1)))
                continue
            os_ = onset_start(o, oi)
            L = oi - os_
            zr = [z for z in zero_runs(v) if z[1] == ze][0]
            L = min(L, ze - zr[0] - int(0.05 * SR))
            piece = o[oi - L:oi].astype(np.float32).copy()
            fi = min(int(0.008 * SR), L)
            piece[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
            v[ze - L:ze] = piece
            rep.append(dict(kind='onset_restored', t=round(ze / SR, 3), take_cut=c, take_match=round(oi / SR, 4), match_err_db=round(err, 1),
                            restored_ms=round(L / SR * 1000), new_start=round((ze - L) / SR, 3)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', a.out],
                   input=v.astype(np.float32).tobytes(), check=True)
    for r in rep:
        print(r)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)


if __name__ == '__main__':
    main()
