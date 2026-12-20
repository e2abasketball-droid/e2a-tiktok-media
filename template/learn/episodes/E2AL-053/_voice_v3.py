#!/usr/bin/env python3
"""E2AL-053 V3 narration fit (owner review 20 Dec 2026). Two takes, both NEVER regenerated:
  orig  public/e2al053/take-raw.mp3  (10 Dec, 2,500 cr)  words e2al053.words.json (Scribe)
  v3    public/e2al053/patch-v3.mp3  (20 Dec, 561 cr, flow 6IJzLOR2iohhOHNQaBCR, gen mYTOGHLnyuHaJDPOxAkX)
        words e2al053.patch-v3.words.json (TTS alignment, tags removed)
script.json: 'lines' by line id (0-53 original ids, 54-60 the spoken fixes), 'order' = timeline, 'src' = take per id.

Same method as E2AL-007 V4: every line is a piece of its take cut at the quietest 20 ms inside a silence that ffmpeg
silencedetect MEASURED in that take, on both sides of the line (never at alignment times). Between two original lines
that stay consecutive the V2 cut point is reused (same join as the delivered V2). The V2 drop ("Lesson twenty-four built
the idea.") is kept: line 1 starts at the V2 drop end. Gate: every cut <= -50 dBFS (+-40 ms), else the build fails.
No time-stretch, no pitch change.

  python3 learn/episodes/E2AL-053/_voice_v3.py   (from template/)
  -> public/e2al053/voice.wav, e2al053.fit.words.json (word 'line' = line id), voice-fit.json, curve.json (timeline order)
"""
import json, os, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, D)
from _voice import load, silences, quietest, SR, LEAD, TAIL, PAUSES, norm  # noqa: E402

OUT = os.path.join(T, 'public/e2al053/voice.wav')
TAKES = {'orig': os.path.join(T, 'public/e2al053/take-raw.mp3'), 'v3': os.path.join(T, 'public/e2al053/patch-v3.mp3')}
V2FIT = json.loads(subprocess.check_output(['git', 'show', '6483a0b8:template/learn/episodes/E2AL-053/voice-fit.json'], cwd=T))
# pause AFTER a line id (timeline). Common Mistakes: the mistake line, a short beat while the mistake ends, then the fix
# line under THE RIGHT WAY, then the next mistake. After the last fix: the chapter 10 card (>= 2.4 s).
PAUSE = dict(PAUSES)
for k in range(40, 47):
    PAUSE[k] = 1.2
for k in range(54, 60):
    PAUSE[k] = 1.0
PAUSE[60] = 3.0
FADE = int(0.006 * SR)


def lvl(x, c, w=0.04):
    seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
    return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)


def cut_between(x, sil, sil_s, e, s):
    cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22]
    if not cand:
        cand = [(a, b) for a, b in sil_s if b > e - 0.3 and a < s + 0.3 and b - a >= 0.1]
    if not cand:
        return None
    a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
    q = (b - a) / 4
    return quietest(x, a + q, b - q)


def split(words, lines):
    L, i = [], 0
    for _, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['w']) for w in seg] == [norm(t) for t in text.split()], (len(L), [w['w'] for w in seg])
        L.append(seg)
        i += n
    assert i == len(words)
    return L


def main():
    sc = json.load(open(os.path.join(D, 'script.json')))
    patch = json.load(open(os.path.join(D, 'patch_v3.json')))['lines']
    X = {k: load(p) for k, p in TAKES.items()}
    SIL = {k: (silences(p), silences(p, d=0.1)) for k, p in TAKES.items()}
    W = {'orig': split(json.load(open(os.path.join(D, 'e2al053.words.json'))), sc['lines_v1']),
         'v3': split(json.load(open(os.path.join(D, 'e2al053.patch-v3.words.json'))), patch)}
    v2cut = {c['after_line']: c['cut'] for c in V2FIT['cuts']}
    drop = V2FIT['drops'][0]          # line 1: [cut before "Lesson", cut before "This"]
    assert drop['line'] == 1

    def bounds(take, k):
        x, (sil, sil_s), L = X[take], SIL[take], W[take]
        end = len(x) / SR
        if take == 'orig':
            c0 = 0.0 if k == 0 else (drop['take'][1] if k == 1 else v2cut.get(k - 1))
            c1 = end if k == len(L) - 1 else v2cut.get(k)
            if c0 is None:
                c0 = cut_between(x, sil, sil_s, L[k - 1][-1]['e'], L[k][0]['s'])
            if c1 is None:
                c1 = cut_between(x, sil, sil_s, L[k][-1]['e'], L[k + 1][0]['s'])
            return c0, c1
        c0 = 0.0 if k == 0 else cut_between(x, sil, sil_s, L[k - 1][-1]['e'], L[k][0]['s'])
        c1 = end if k == len(L) - 1 else cut_between(x, sil, sil_s, L[k][-1]['e'], L[k + 1][0]['s'])
        return c0, c1

    out, fit, report, problems, curve = [np.zeros(int(LEAD * SR), np.float32)], [], [], [], []
    t = LEAD
    order = sc['order']
    for n, lid in enumerate(order):
        take, k = sc['src'][lid]
        c0, c1 = bounds(take, k)
        if c0 is None or c1 is None:
            problems.append(('no measured silence', lid, take, k, c0, c1))
            continue
        x = X[take]
        seg = x[int(round(c0 * SR)):int(round(c1 * SR))].copy()
        seg[:FADE] *= np.linspace(0, 1, FADE)
        seg[-FADE:] *= np.linspace(1, 0, FADE)
        words = W[take][k]
        if take == 'orig' and k == 1:
            words = [w for w in words if w['s'] >= drop['take'][1] - 0.05]
        assert [norm(w['w']) for w in words] == [norm(q) for q in sc['lines'][lid][1].split()], (lid, [w['w'] for w in words])
        for w in words:
            s_ = min(max(w['s'], c0), c1 - 0.05)
            e_ = max(min(w['e'], c1), c0 + 0.05)
            fit.append({'text': w['w'], 'start': round(t + s_ - c0, 3), 'end': round(t + e_ - c0 - 1e-4, 3), 'line': lid})
        out.append(seg)
        t += len(seg) / SR
        p = 0.0 if n == len(order) - 1 else PAUSE.get(lid, 0.35)
        out.append(np.zeros(int(round(p * SR)), np.float32))
        t += p
        report.append({'n': n, 'line': lid, 'take': take, 'take_line': k, 'cut_in': round(c0, 4), 'cut_out': round(c1, 4),
                       'lvl_in': None if c0 == 0.0 else lvl(x, c0), 'lvl_out': None if c1 >= len(x) / SR - 1e-3 else lvl(x, c1), 'pause_after': p})
        curve.append([sc['lines'][lid][1], 0.0, 'B'])
    out.append(np.zeros(int(TAIL * SR), np.float32))
    y = np.concatenate(out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT],
                   input=y.astype(np.float32).tobytes(), check=True)
    loud = [r for r in report if (r['lvl_in'] or -99) > -50 or (r['lvl_out'] or -99) > -50]
    nwords = sum(len(sc['lines'][k][1].split()) for k in order)
    ordered = all(fit[q]['start'] <= fit[q + 1]['start'] for q in range(len(fit) - 1))
    json.dump(fit, open(os.path.join(D, 'e2al053.fit.words.json'), 'w'))
    json.dump({'lines': curve}, open(os.path.join(D, 'curve.json'), 'w'), indent=1)
    rep = {'voice_s': round(len(y) / SR, 3), 'words': len(fit), 'script_words': nwords, 'order': ordered, 'loud_cuts': loud,
           'problems': problems, 'pieces': report}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {len(y)/SR:.2f} s, pieces {len(report)}, words {len(fit)}/{nwords}, order {ordered}, loud {len(loud)}, problems {problems}")
    if loud or problems or len(fit) != nwords or not ordered:
        sys.exit(1)


if __name__ == '__main__':
    main()
