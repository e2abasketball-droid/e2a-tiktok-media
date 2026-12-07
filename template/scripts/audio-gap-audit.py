#!/usr/bin/env python3
"""E2A audio continuity audit (reusable; detects, never edits).
10 ms RMS windows over a narration / mix; flags silences and abrupt energy dips, then classifies each one with the word
timings and the punctuation around it:
  A breath (>=0.25 s between sentences, voice energy dip with noise floor above digital silence)
  B grammatical pause (after , . ? ! : between words)
  C soft consonant / stop closure / low-energy phoneme (dip inside a word, or < 150 ms between words with no punctuation)
  D ARTIFICIAL INTERRUPTION candidate (>= 150 ms gap inside a phrase with no punctuation, or any gap entered/left by a
    > 30 dB step into digital silence, i.e. an edit)
  E DIGITAL SILENCE (>= 50 ms of samples below -90 dBFS)
  F sync problem (word timing falls inside a flagged silence)
Also: clipping (|x| >= 0.999), abrupt gain changes between adjacent 100 ms speech blocks (> 9 dB), integrated LUFS / true peak (ffmpeg).
  python3 scripts/audio-gap-audit.py AUDIO [--words words.json] [--from 0] [--to 999] [--check a-b,a-b] [--json out.json]
--check lists owner/QC intervals (s) to report individually.
"""
import argparse, json, re, subprocess
import numpy as np
SR = 48000; HOP = 0.01

def load(p):
    # decode as stereo and average (ffmpeg's -ac 1 can sum the channels and fake clipping)
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                      capture_output=True, check=True).stdout, dtype=np.float32)
    return y.reshape(-1, 2).mean(1)

def db(v): return 20 * np.log10(np.maximum(v, 1e-9))

def loud(p):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', o); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)
    return (float(I[-1]) if I else None, float(P[-1]) if P else None)

def runs(mask):
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]: j += 1
            out.append((i, j)); i = j
        else: i += 1
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('audio'); ap.add_argument('--words'); ap.add_argument('--from', dest='t0', type=float, default=0)
    ap.add_argument('--to', type=float, default=1e9); ap.add_argument('--check', default=''); ap.add_argument('--json')
    ap.add_argument('--thr', type=float, default=-24, help='dB below the speech median that counts as a dip')
    a = ap.parse_args()
    x = load(a.audio); h = int(HOP * SR); n = len(x) // h
    fr = x[:n * h].reshape(n, h)
    rms = db(np.sqrt((fr ** 2).mean(1))); pk = np.abs(fr).max(1)
    W = json.load(open(a.words)) if a.words else []
    if isinstance(W, dict): W = W['words']
    sp = np.zeros(n, bool)
    for w in W: sp[int(w['start'] / HOP):int(w['end'] / HOP) + 1] = True
    ref = np.median(rms[sp]) if sp.any() else np.percentile(rms, 75)
    t = np.arange(n) * HOP
    dig = pk < 10 ** (-90 / 20)
    dip = rms < ref + a.thr
    res = []
    for i, j in runs(dip):
        t0, t1 = t[i], t[j - 1] + HOP
        if t1 < a.t0 or t0 > a.t1 if False else (t1 < a.t0 or t0 > a.to): continue
        dur = t1 - t0
        if dur < 0.05: continue
        dz = runs(dig[i:j]); dmax = max([(q - p) * HOP for p, q in dz], default=0)
        prev = [w for w in W if w['end'] <= t0 + 0.06]; nxt = [w for w in W if w['start'] >= t1 - 0.06]
        inside = [w for w in W if w['start'] < t0 - 0.02 and w['end'] > t1 + 0.02]
        pw = prev[-1]['text'] if prev else ''; nw = nxt[0]['text'] if nxt else ''
        step_in = rms[max(0, i - 2)] - rms[i] if i >= 2 else 0
        step_out = rms[min(n - 1, j + 1)] - rms[j - 1] if j + 1 < n else 0
        # an EDIT leaves a hard step into/out of (near) digital silence; natural speech decays into the take's floor
        abrupt = max(step_in, step_out) > 30 and float(rms[i:j].min()) < -90
        if dmax >= 0.05: cls = 'E'
        elif inside: cls = 'F' if dur > 0.12 else 'C'
        elif pw and pw[-1] in ',.?!:': cls = 'A' if dur >= 0.25 and pw[-1] in '.?!' else 'B'
        elif not W: cls = 'D' if abrupt else '?'
        else: cls = 'D' if dur >= 0.15 or abrupt else 'C'
        if abrupt and cls in 'BC': cls += '+edit?'
        res.append({'from': round(t0, 2), 'to': round(t1, 2), 'dur': round(dur, 2), 'class': cls, 'after': pw, 'before': nw,
                    'digital_s': round(dmax, 2), 'min_db_rel': round(float(rms[i:j].min() - ref), 1), 'abrupt': bool(abrupt)})
    # abrupt gain changes between adjacent 100 ms speech blocks
    jumps = []
    b = int(0.1 / HOP)
    for k in range(0, n - 2 * b, b):
        if sp[k:k + 2 * b].all():
            d = rms[k + b:k + 2 * b].mean() - rms[k:k + b].mean()
            if abs(d) > 9: jumps.append([round(t[k + b], 2), round(float(d), 1)])
    clip = int((np.abs(x) >= 0.999).sum())
    I, P = loud(a.audio)
    checks = []
    for c in [s for s in a.check.split(',') if s]:
        c0, c1 = map(float, c.split('-'))
        m = slice(int(c0 / HOP), int(c1 / HOP) + 1)
        ws = [w['text'] for w in W if w['end'] > c0 - 0.1 and w['start'] < c1 + 0.1]
        hit = [r for r in res if r['to'] > c0 and r['from'] < c1]
        checks.append({'interval': c, 'min_db_rel': round(float(rms[m].min() - ref), 1), 'digital_s': round(float(dig[m].sum() * HOP), 2),
                       'words': ws, 'flags': [r['class'] for r in hit]})
    out = {'audio': a.audio, 'lufs': I, 'true_peak': P, 'clipped_samples': clip, 'speech_ref_db': round(float(ref), 1),
           'events': res, 'gain_jumps': jumps, 'checks': checks,
           'summary': {c: sum(1 for r in res if r['class'].startswith(c)) for c in 'ABCDEF'}}
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    print(f"{a.audio}: LUFS {I} TP {P} clip {clip} | " + ' '.join(f"{k}:{v}" for k, v in out['summary'].items()))
    for r in res:
        if r['class'][0] in 'DEF' or r['abrupt']:
            print(f"  {r['class']:7s} {r['from']:6.2f}-{r['to']:6.2f} ({r['dur']:.2f}s) '{r['after']}' -> '{r['before']}' digital {r['digital_s']} min {r['min_db_rel']} dB")
    for c in checks: print('  CHECK', c)
main()
