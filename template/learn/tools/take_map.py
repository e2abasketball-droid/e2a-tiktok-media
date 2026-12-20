#!/usr/bin/env python3
"""Which parts of the ORIGINAL voice take are in a stretch of the master, and what words they hold (E2A Learn V004).

Used as speech evidence when the master clip itself cannot be sent to Scribe: the take's words come from a REAL Scribe
transcription of the take (public/e2alNNN/take-raw.mp3 -> learn/episodes/E2AL-NNN/e2alNNN.words.json, {w,s,e} or
{words:[{text,start,end}]}), and the mapping master -> take is proven on the signal: every 0.4 s hop of the master clip is
located in the take by normalised cross-correlation (music bed included; corr >= --min-corr kept). Consecutive hops with
the same offset form one SEGMENT; a change of offset is a cut / an inserted pause.

  python3 learn/tools/take_map.py master.wav take-raw.mp3 words.json --t0 10 --t1 18 [--json out.json]
Prints the segments (master span -> take span, offset, mean corr) and the Scribe words inside each segment, in order:
the "transcript" of the master clip as far as the take can prove it.
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 16000


def load(path, ss=None, t=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error']
    if ss is not None:
        cmd += ['-ss', f'{ss:.3f}']
    if t is not None:
        cmd += ['-t', f'{t:.3f}']
    cmd += ['-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)


def xlocate(a, b):
    """Best normalised correlation position of a inside b."""
    if len(b) < len(a) or (a ** 2).sum() < 1e-9:
        return None, 0.0
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)[:len(b) - len(a) + 1]
    cs = np.concatenate([[0], np.cumsum(b ** 2)])
    e = np.sqrt(np.maximum(cs[len(a):len(a) + len(c)] - cs[:len(c)], 0)) * np.sqrt((a ** 2).sum()) + 1e-9
    r = c / e
    k = int(np.argmax(r))
    return k, float(r[k])


def read_words(path):
    j = json.load(open(path))
    if isinstance(j, dict):
        j = j.get('words', [])
    out = []
    for w in j:
        if 'w' in w:
            out.append({'text': w['w'], 'start': w['s'], 'end': w['e']})
        elif w.get('type', 'word') == 'word':
            out.append({'text': w['text'], 'start': w['start'], 'end': w['end']})
    return out


def take_map(master, take, t0, t1, hop=0.4, min_corr=0.6, min_rms_db=-38.0):
    m = load(master, t0, t1 - t0)
    tk = load(take)
    n = int(hop * SR)
    hops = []
    for i in range(0, len(m) - n + 1, n):
        a = m[i:i + n]
        if 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9) < min_rms_db:
            hops.append(None)
            continue
        k, r = xlocate(a, tk)
        hops.append((t0 + i / SR, k / SR, r) if (k is not None and r >= min_corr) else None)
    segs = []
    for h in hops:
        if h is None:
            continue
        ms, ts, r = h
        off = ts - ms
        if segs and abs(off - segs[-1]['offset']) < 0.02 and ms - segs[-1]['master'][1] < hop * 3:
            s = segs[-1]
            s['master'][1] = round(ms + hop, 3)
            s['take'][1] = round(ts + hop, 3)
            s['corr'].append(r)
        else:
            segs.append({'master': [round(ms, 3), round(ms + hop, 3)], 'take': [round(ts, 3), round(ts + hop, 3)],
                         'offset': round(off, 4), 'corr': [r]})
    for s in segs:
        s['mean_corr'] = round(float(np.mean(s.pop('corr'))), 3)
    return segs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('master')
    ap.add_argument('take')
    ap.add_argument('words')
    ap.add_argument('--t0', type=float, required=True)
    ap.add_argument('--t1', type=float, required=True)
    ap.add_argument('--hop', type=float, default=0.4)
    ap.add_argument('--min-corr', type=float, default=0.6)
    ap.add_argument('--json')
    a = ap.parse_args()
    words = read_words(a.words)
    segs = take_map(a.master, a.take, a.t0, a.t1, a.hop, a.min_corr)
    # per-word presence test: the take audio of each nearby word is compared with the master at the segment's offset
    tk = load(a.take)
    mm = load(a.master, a.t0, a.t1 - a.t0)
    for s in segs:
        s['words'], s['partial_words'] = [], []
        for w in words:
            if w['end'] < s['take'][0] - 1.0 or w['start'] > s['take'][1] + 1.0:
                continue
            ms = w['start'] - s['offset']
            if ms < a.t0 or ms + (w['end'] - w['start']) > a.t1:
                continue
            if w['start'] >= s['take'][0] + 0.2 and w['end'] <= s['take'][1] - 0.2:
                s['words'].append(w['text'])      # inside a continuous same-offset span: proven by the span itself
                continue
            seg_t = tk[int(w['start'] * SR):int(w['end'] * SR)]
            seg_m = mm[int((ms - a.t0) * SR):int((ms - a.t0) * SR) + len(seg_t)]
            if len(seg_t) < 160 or len(seg_m) < len(seg_t):
                continue
            # halves: a word is present when both halves match, partial when only one does
            h = len(seg_t) // 2
            def corr(x, y):
                return float((x * y).sum() / (np.sqrt((x ** 2).sum() * (y ** 2).sum()) + 1e-12))
            def half(x, y):
                # a half that is (near) silent in the take proves nothing either way: it passes
                if 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) < -40:
                    return None
                return corr(x, y)
            c1, c2 = half(seg_t[:h], seg_m[:h]), half(seg_t[h:], seg_m[h:])
            voiced = [c for c in (c1, c2) if c is not None]
            if voiced and all(c >= 0.4 for c in voiced):
                s['words'].append(w['text'])
            elif voiced and max(voiced) >= 0.4:
                s['partial_words'].append({'text': w['text'], 'first_half_corr': None if c1 is None else round(c1, 2), 'second_half_corr': None if c2 is None else round(c2, 2)})
    for s in segs:
        print(f"master {s['master'][0]:7.2f}-{s['master'][1]:7.2f} <- take {s['take'][0]:7.2f}-{s['take'][1]:7.2f} "
              f"(offset {s['offset']:+.3f}, corr {s['mean_corr']:.2f}): {' '.join(s['words'])}"
              + (f"   PARTIAL: {s['partial_words']}" if s['partial_words'] else ''))
    if a.json:
        json.dump({'master': a.master, 'take': a.take, 'words': a.words, 't0': a.t0, 't1': a.t1, 'segments': segs},
                  open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    sys.exit(main())
