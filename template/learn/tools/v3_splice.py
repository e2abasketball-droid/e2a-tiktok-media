#!/usr/bin/env python3
"""E2A Learn V3 corrections (batch 01, 2026-12-11): splice re-voiced lines into the ORIGINAL Nathaniel take.

Only the corrected / new script lines are re-voiced (one "patch" take per video: same voice 9rR45HW0vcBmpCbkc4m9,
eleven_v4, one generation, no voice settings, same per-line direction tags, legacy "lines" prompt = the format the
original Learn takes were generated with). Every unchanged line keeps the original audio, sample for sample.

  python3 learn/tools/v3_splice.py NNN --patch-mp3 p.mp3 --patch-words w.json --v3 script_V3.json      (from template/)

  inputs : public/e2alNNN/take-raw.mp3 (V2 take), learn/episodes/E2AL-NNN/e2alNNN.words.json (its words [{w,s,e}]),
           learn/episodes/E2AL-NNN/script.json (V2 script, used to segment the original words per line),
           --v3: V3 script with "v3_map" [[kind, old_index]] per V3 line (kind old | chg | new)
  outputs: public/e2alNNN/take-raw.v3.wav (48 kHz mono, 24 bit), learn/episodes/E2AL-NNN/e2alNNN.words.v3.json,
           learn/episodes/E2AL-NNN/v3-splice.json (cut points, gains, checks)

Rules: original lines are cut in the MIDDLE of the measured gap between two lines (quietest 20 ms); patch lines are cut
at the quietest 20 ms between their own first/last word and the neighbouring patch line, faded 12 ms, and padded with
digital silence (0.30 s) so _voice.py finds a measured silence at every boundary. Each patch line is gain-matched to the
active-speech RMS of the original line it replaces (new lines: the mean of the two neighbouring original lines).
"""
import argparse, json, os, re, subprocess
import numpy as np

SR = 48000
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def quietest(x, a, b, win=0.02):
    i0, i1, n = max(0, int(a * SR)), min(len(x), int(b * SR)), int(win * SR)
    if i1 - i0 <= n:
        return (a + b) / 2
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def silent_edge(x, a, b, before=True, thr_db=-55.0, run=0.04, win=0.01):
    """Patch-take alignment after a [tag] can be late or early by a few hundred ms (11 Dec: 004 'Chapter seven' lost
    'Chap'). Find the real silence next to the line: the LAST silent run (>= run s below thr_db) in [a, b] when
    before=True (gap before the first word), the FIRST one when before=False. Returns its quietest point or None."""
    i0, i1, n = max(0, int(a * SR)), min(len(x), int(b * SR)), int(win * SR)
    if i1 - i0 < 2 * n:
        return None
    fr = x[i0:i1][:(i1 - i0) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt(np.mean(fr ** 2, axis=1)) + 1e-9)
    sil = db < thr_db
    k, runs, st = 0, [], None
    for k, v in enumerate(sil):
        if v and st is None:
            st = k
        if not v and st is not None:
            runs.append((st, k)); st = None
    if st is not None:
        runs.append((st, len(sil)))
    runs = [r for r in runs if (r[1] - r[0]) * win >= run]
    if not runs:
        return None
    r0, r1 = runs[-1] if before else runs[0]
    lo = max(r0, r1 - 8) if before else r0
    hi = r1 if before else min(r1, r0 + 8)
    j = (lo + hi - 1) // 2
    return (i0 + j * n + n // 2) / SR


def measured_gap_cut(x, e, s, early=0.45, late=0.15, thr_db=-50.0, win=0.01):
    """E2AL-004 V6 ROOT FIX (owner 16 Dec, residual audio at 1:28 / 2:27 / 5:02 / 7:14). The ElevenLabs word alignment
    of the ORIGINAL take is ~0.3 s LATE, so the old cut quietest(x, e, s) searched a window that already contained the
    first phonemes of the next line: the previous piece ended with 'Ch..', 'Dro..' (remnant) and the next piece lost its
    onset. Here the window is widened backwards (alignment late) and the cut is the middle of the LONGEST run of frames
    measured below thr_db in it, i.e. the real pause between the two lines. Falls back to quietest() without such run."""
    a0, b0 = max(0.0, e - early), max(s + late, e + 0.05)
    i0, i1, n = int(a0 * SR), min(len(x), int(b0 * SR)), int(win * SR)
    fr = x[i0:i1][:(i1 - i0) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt(np.mean(fr ** 2, axis=1)) + 1e-9)
    best, st = None, None
    for k, v in enumerate(list(db < thr_db) + [False]):
        if v and st is None:
            st = k
        if not v and st is not None:
            if best is None or k - st > best[1] - best[0]:
                best = (st, k)
            st = None
    if best is None or (best[1] - best[0]) * win < 0.06:
        return quietest(x, e, max(s, e + 0.03))
    # E2AL-005 V5 (16 Dec): the quietest frame of a long pause can sit 10 ms before the next onset (005 orig 300.37 s,
    # the 12 ms fade then eats the attack): take the quiet frame nearest the MIDDLE of the pause instead
    return quiet_mid(x, a0 + best[0] * win, a0 + best[1] * win)


def quiet_mid(x, a, b, win=0.02, tol_db=3.0):
    """Like quietest(), but among the windows within tol_db of the quietest one, take the one nearest the middle of
    [a, b], so a cut in a long silence does not sit on the attack of the next word (11 Dec: 014 'When')."""
    i0, i1, n = max(0, int(a * SR)), min(len(x), int(b * SR)), int(win * SR)
    if i1 - i0 <= n:
        return (a + b) / 2
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid') + 1e-12
    db = 10 * np.log10(e)
    ok = np.where(db <= db.min() + tol_db)[0]
    mid = (len(e) - 1) / 2
    k = ok[np.argmin(np.abs(ok - mid))]
    return (i0 + int(k) + n // 2) / SR


def active_rms(y):
    n = int(0.05 * SR)
    if len(y) < n:
        return float(np.sqrt(np.mean(y ** 2)) + 1e-9)
    fr = y[:len(y) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(fr ** 2, axis=1))
    thr = r.max() * 10 ** (-30 / 20)
    return float(np.sqrt(np.mean(r[r > thr] ** 2)))


def segment(words, texts, who):
    out, i = [], 0
    for k, t in enumerate(texts):
        n = len(t.split())
        seg = words[i:i + n]
        got, want = [norm(w['w']) for w in seg], [norm(x) for x in t.split()]
        assert got == want, (who, k, got, want)
        out.append(seg)
        i += n
    assert i == len(words), (who, i, len(words))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('v')
    ap.add_argument('--patch-mp3', required=True)
    ap.add_argument('--patch-words', required=True)
    ap.add_argument('--v3', required=True)
    ap.add_argument('--measured-gaps', action='store_true', help='V6 root fix: cut original lines in the measured pause (recommended for every new splice)')
    a = ap.parse_args()
    D = os.path.join(T, 'learn', 'episodes', f'E2AL-{a.v}')
    raw = os.path.join(T, f'public/e2al{a.v}/take-raw.mp3')
    v2 = json.load(open(os.path.join(D, 'script.json')))['lines']
    if os.path.exists(os.path.join(D, 'script.V2.json')):
        v2 = json.load(open(os.path.join(D, 'script.V2.json')))['lines']
    v3s = json.load(open(a.v3))
    v3, vmap = v3s['lines'], v3s['v3_map']
    ow = json.load(open(os.path.join(D, f'e2al{a.v}.words.V2.json' if os.path.exists(os.path.join(D, f'e2al{a.v}.words.V2.json')) else f'e2al{a.v}.words.json')))
    OL = segment(ow, [t for _, t in v2], 'orig')
    pw = json.load(open(a.patch_words))
    pw = pw['words'] if isinstance(pw, dict) else pw
    toks, intag = [], False
    for w in pw:
        if w.get('type', 'word') != 'word':
            continue
        t = w['text']
        if t.startswith('['):
            intag = True
        if not intag:
            toks.append({'w': t, 's': float(w['start']), 'e': float(w['end'])})
        if intag and t.endswith(']'):
            intag = False
    ptexts = [v3[i][1] for i, (k, _) in enumerate(vmap) if k in ('chg', 'new')]
    PL = segment(toks, ptexts, 'patch')
    x, px = load(raw), load(a.patch_mp3)
    # original cut points between line k-1 and k (index k), at the quietest point of the gap
    ocut = [0.0]
    for k in range(1, len(OL)):
        e, s = OL[k - 1][-1]['e'], OL[k][0]['s']
        if a.measured_gaps:
            ocut.append(measured_gap_cut(x, e, s))
        else:
            ocut.append(quietest(x, e, max(s, e + 0.03)))
    ocut.append(len(x) / SR)
    pcut_a, pcut_b = [], []
    for j, seg in enumerate(PL):
        lo = PL[j - 1][-1]['e'] if j else 0.0
        hi = PL[j + 1][0]['s'] if j + 1 < len(PL) else len(px) / SR
        s0, e0 = seg[0]['s'], seg[-1]['e']
        ca = quiet_mid(px, max(lo, s0 - 0.25), max(s0 - 0.01, lo + 0.005)) if s0 - lo > 0.02 else s0 - 0.005
        cb = quiet_mid(px, min(e0 + 0.02, hi - 0.01), min(hi, e0 + 0.35)) if hi - e0 > 0.04 else e0 + 0.01
        # never cut inside speech: move the cut to the real silence when the word alignment is off
        sa = silent_edge(px, max(lo - 0.6, 0.0), s0 + 0.05, before=True)
        if sa is not None and sa < ca + 0.01:
            ca = sa
        sb = silent_edge(px, e0 - 0.05, min(hi + 0.6, len(px) / SR), before=False)
        if sb is not None and sb > cb - 0.01:
            cb = sb
        pcut_a.append(ca)
        pcut_b.append(cb)
    for j in range(len(PL) - 1):          # neighbouring patch lines share one gap: never take audio of the next line
        if pcut_b[j] > pcut_a[j + 1]:
            pcut_b[j] = pcut_a[j + 1]
    pad = np.zeros(int(0.30 * SR), np.float32)
    fade = int(0.012 * SR)
    parts, words, rep, t, j = [], [], [], 0.0, 0
    for i, (kind, old) in enumerate(vmap):
        if kind == 'old':
            a0, b0 = ocut[old], ocut[old + 1]
            y = x[int(round(a0 * SR)):int(round(b0 * SR))]
            for w in OL[old]:
                words.append({'w': w['w'], 's': round(w['s'] - a0 + t, 3), 'e': round(w['e'] - a0 + t, 3)})
            rep.append({'line': i, 'src': 'orig', 'old': old, 'cut': [round(a0, 3), round(b0, 3)]})
        else:
            a0, b0 = pcut_a[j], pcut_b[j]
            y = px[int(round(a0 * SR)):int(round(b0 * SR))].copy()
            if kind == 'chg':
                ref = active_rms(x[int(OL[old][0]['s'] * SR):int(OL[old][-1]['e'] * SR)])
            else:
                prev_old = next(o for kk, o in reversed(vmap[:i]) if kk != 'new')
                nxt = next((o for kk, o in vmap[i + 1:] if kk != 'new'), prev_old)
                ref = np.mean([active_rms(x[int(OL[o][0]['s'] * SR):int(OL[o][-1]['e'] * SR)]) for o in (prev_old, nxt)])
            g = ref / active_rms(px[int(PL[j][0]['s'] * SR):int(PL[j][-1]['e'] * SR)])
            y *= g
            y[:fade] *= np.linspace(0, 1, fade)
            y[-fade:] *= np.linspace(1, 0, fade)
            y = np.concatenate([pad, y, pad])
            for w in PL[j]:
                words.append({'w': w['w'], 's': round(w['s'] - a0 + 0.30 + t, 3), 'e': round(w['e'] - a0 + 0.30 + t, 3)})
            rep.append({'line': i, 'src': 'patch', 'kind': kind, 'old': old, 'cut': [round(a0, 3), round(b0, 3)], 'gain_db': round(20 * np.log10(g), 2)})
            j += 1
        parts.append(y)
        t += len(y) / SR
    out = np.concatenate(parts)
    peak = float(np.abs(out).max())
    assert peak < 1.0, peak
    o = os.path.join(T, f'public/e2al{a.v}/take-raw.v3.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', o],
                   input=out.astype(np.float32).tobytes(), check=True)
    segment(words, [tx for _, tx in v3], 'v3')          # the V3 words match the V3 script, line by line
    json.dump(words, open(os.path.join(D, f'e2al{a.v}.words.v3.json'), 'w'))
    json.dump({'video': a.v, 'duration_v2': round(len(x) / SR, 3), 'duration_v3': round(len(out) / SR, 3), 'peak': round(peak, 4),
               'lines': rep}, open(os.path.join(D, 'v3-splice.json'), 'w'), indent=1)
    print(a.v, 'V2', round(len(x) / SR, 2), 's -> V3', round(len(out) / SR, 2), 's; patched',
          [(r['line'], r['gain_db']) for r in rep if r['src'] == 'patch'])


if __name__ == '__main__':
    main()
