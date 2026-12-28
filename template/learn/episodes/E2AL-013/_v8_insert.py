#!/usr/bin/env python3
"""E2AL-013 V8 (owner 28 Dec 2026): spoken chapter intros (chapters 2-11), trapping presented as an OPTION (base defense
first, then the optional trap), lines V2 3 / 16 / 21 / 44 reworded.

All new speech is ONE continuous Nathaniel patch take (9rR45HW0vcBmpCbkc4m9, eleven_v4, one generation, no voice
settings, 818 cr, ElevenLabs flow 8h1g76XUglXT4LCIbMOZ): public/e2al013/patch-v8.mp3 + patch-v8.words.json. Never
regenerate it. The take is cut ONLY inside its measured silences between lines (all ~0.3 s at -90 dB), each line is
gain-matched to the active-speech RMS of the V5 line it replaces or precedes, with 12 ms fades.

Every V5 word that stays keeps its audio sample for sample; only the silences around an insert grow.
  - inserted lines go right before the V5 line they precede, after the original pause (the chapter break stays where
    it was): [pause of V5] + line + INTER + line ... + POST + [V5 line]
  - a reworded line replaces the V5 line's speech span (first word - 60 ms ... acoustic end + 80 ms)

  python3 learn/episodes/E2AL-013/_v8_insert.py     (from template/, right after _v5_insert.py in _audio.sh)
  in : public/e2al013/voice.wav (V5), e2al013.fit.words.json (V5, 49 lines), script.json (V8, v8_src), curve.json (V5)
  out: public/e2al013/voice.wav (V8), e2al013.fit.words.json (V8 lines), curve.json (V8), v8-insert.json
"""
import json, os, re, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VOICE = os.path.join(T, 'public/e2al013/voice.wav')
PATCH = os.path.join(T, 'public/e2al013/patch-v8.mp3')
INTER = 0.45      # between two inserted lines
POST_CH = 0.60    # after a spoken chapter intro, before the chapter's first line
POST = 0.50       # after any other inserted block
QUIET_DB = -50.0


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def rms_active(x):
    n = int(0.02 * SR)
    fr = x[:len(x) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(fr ** 2, axis=1))
    act = r[r > 10 ** (-40 / 20)]
    return float(np.sqrt(np.mean(act ** 2))) if len(act) else 1e-9


def db10(x):
    n = int(0.01 * SR)
    fr = x[:len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt(np.mean(fr ** 2, axis=1)) + 1e-9)


def acoustic_end(x, t_last_start, t_limit, hold=0.15):
    """first time after the last word's start where `hold` s stay below QUIET_DB (10 ms frames)"""
    d = db10(x)
    i, lim, h = int(t_last_start * 100), min(len(d), int(t_limit * 100)), int(hold * 100)
    while i < lim - h:
        if (d[i:i + h] < QUIET_DB).all():
            return i / 100
        i += 1
    return t_limit


def acoustic_start(d, t_first, t_floor, hold=0.08):
    """V8 fix (STT 28 Dec): the fitted first-word start can sit up to ~0.4 s after the real onset, so an insert placed
    there left the line's first syllable in front of it ("Mis- Chapter ten"). Walk back from the fitted start to the
    last `hold` s that stay below QUIET_DB (10 ms frames, `d` = db10 of the voice) and return the onset."""
    i, lo, h = int(t_first * 100), int(max(0.0, t_floor) * 100), int(hold * 100)
    while i - h >= lo:
        if (d[i - h:i] < QUIET_DB).all():
            return i / 100
        i -= 1
    return t_first


def patch_segments(p, pw, n):
    """[start, end] (s) of each patch line, cut inside the silence between lines"""
    d = db10(p)
    bounds = []
    for k in range(n - 1):
        a = max(w['end'] for w in pw if w['pline'] == k)
        b = min(w['start'] for w in pw if w['pline'] == k + 1)
        i0, i1 = int((a - 0.4) * 100), int((b + 0.3) * 100)
        q = d[i0:i1] < QUIET_DB
        runs, s = [], None
        for j, v in enumerate(q):
            if v and s is None:
                s = j
            if not v and s is not None:
                runs.append((s, j)); s = None
        if s is not None:
            runs.append((s, len(q)))
        r = max(runs, key=lambda r: r[1] - r[0])
        assert r[1] - r[0] >= 15, ('no silence between patch lines', k, r)
        bounds.append(((i0 + r[0]) / 100, (i0 + r[1]) / 100))
    segs = []
    for k in range(n):
        s0 = (bounds[k - 1][1] - 0.03) if k else max(0.0, pw[0]['start'] - 0.06)
        s1 = (bounds[k][0] + 0.08) if k < n - 1 else min(len(p) / SR, acoustic_end(p, pw[-1]['start'], len(p) / SR) + 0.08)
        segs.append((s0, s1))
    return segs


def fade(seg):
    f = int(0.012 * SR)
    seg = seg.copy()
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    return seg


def main():
    words = json.load(open(os.path.join(D, 'e2al013.fit.words.json')))
    assert max(w['line'] for w in words) == 48, 'expects the V5 fit (49 lines): run _v5_insert.py first'
    script = json.load(open(os.path.join(D, 'script.json')))
    src = script['v8_src']
    patch_keys = [k for k, _t, _x in json.load(open(os.path.join(D, 'patch-v8.lines.json')))['lines']]
    pw = json.load(open(os.path.join(D, 'patch-v8.words.json')))
    x, p = load(VOICE), load(PATCH)
    segs = patch_segments(p, pw, len(patch_keys))
    V5 = [[w for w in words if w['line'] == j] for j in range(49)]
    span = {}
    dx = db10(x)
    a_fit = {}
    for j in range(49):
        prev_end = V5[j - 1][-1]['end'] if j else 0.0
        a = min(V5[j][0]['start'], acoustic_start(dx, V5[j][0]['start'], prev_end)) - 0.06
        a_fit[j] = max(V5[j][0]['start'] - 0.06, prev_end)      # where V8 (first build) cut: keeps the picture's timing
        lim = V5[j + 1][0]['start'] - 0.05 if j < 48 else len(x) / SR
        b = min(lim, acoustic_end(x, V5[j][-1]['start'], lim) + 0.08)
        span[j] = (max(a, V5[j - 1][-1]['end'] if j else 0.0), b)
    norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
    out_audio, out_words, curve_out, rep, gaps = [], [], [], [], []
    cv5 = json.load(open(os.path.join(D, 'curve.json')))['lines']
    assert len(cv5) == 49
    pos = 0           # samples written
    cursor = 0.0      # V5 time already copied
    i = 0
    while i < len(src):
        # gather the inserted block in front of the next V5-anchored line
        block = []
        while src[i][0] == 'patch' and script['v3_map'][i][0] == 'new':
            block.append(i); i += 1
        kind, ref = src[i]
        j = ref if kind == 'v5' else None
        if j is None:     # reworded line: which V5 line does it replace? the next V5 index in order
            j = next(s[1] for s in src[i + 1:] if s[0] == 'v5') - 1
        a, b = span[j]
        # copy V5 audio up to the start of line j's speech (pause included)
        def put(sig):
            nonlocal pos
            out_audio.append(sig.astype(np.float32)); pos += len(sig)
        put(x[int(cursor * SR):int(a * SR)])
        # timing lock: the onset fix moves the cut earlier by `lead`; that much silence goes back in here (or, before a
        # V5 line, comes out of the gap after the inserted block), so every later word keeps the first V8 build's time
        # and the rendered picture stays in sync
        lead = max(0.0, a_fit[j] - a)
        if block or kind != 'v5':
            put(np.zeros(int(round(lead * SR)), np.float32))
        g_ref = rms_active(x[int(a * SR):int(b * SR)])

        def put_patch(line_i):
            key = src[line_i][1]
            k = patch_keys.index(key)
            s0, s1 = segs[k]
            seg = p[int(s0 * SR):int(s1 * SR)]
            g = g_ref / rms_active(seg)
            t_out = pos / SR
            for w in pw:
                if w['pline'] == k:
                    out_words.append({'text': w['text'], 'start': round(w['start'] - s0 + t_out, 3),
                                      'end': round(min(w['end'], s1) - s0 + t_out, 3), 'line': line_i})
            put(fade(seg) * g)
            got = norm(' '.join(w['text'] for w in out_words if w['line'] == line_i))
            assert got == norm(script['lines'][line_i][1]), (line_i, got)
            rep.append({'line': line_i, 'key': key, 'at': round(t_out, 3), 'dur': round(s1 - s0, 3), 'gain': round(g, 3)})

        for n_, li in enumerate(block):
            put_patch(li)
            curve_out.append((li, [script['lines'][li][1], cv5[j][1], cv5[j][2]]))
            last = n_ == len(block) - 1
            chap = norm(script['lines'][li][1]).startswith('chapter')
            gap = INTER if not last else (POST_CH if chap else POST)
            if last and kind == 'v5':
                gap -= lead
                gaps.append({'line': li, 'gap_after_block': round(gap, 3), 'onset_lead': round(lead, 3)})
            put(np.zeros(int(round(gap * SR)), np.float32))
        if kind == 'v5':
            t_out0 = pos / SR
            put(x[int(a * SR):int(b * SR)])
            for w in V5[j]:
                out_words.append({**w, 'start': round(w['start'] - a + t_out0, 3), 'end': round(w['end'] - a + t_out0, 3), 'line': i})
            curve_out.append((i, cv5[j]))
        else:
            put_patch(i)
            curve_out.append((i, [script['lines'][i][1], cv5[j][1], cv5[j][2]]))
        cursor = b
        i += 1
    put(x[int(cursor * SR):])
    y = np.concatenate(out_audio)
    assert sorted(set(w['line'] for w in out_words)) == list(range(len(script['lines'])))
    out_words.sort(key=lambda w: w['start'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', VOICE],
                   input=y.tobytes(), check=True)
    json.dump(out_words, open(os.path.join(D, 'e2al013.fit.words.json'), 'w'), indent=0)
    json.dump({'lines': [c for _, c in sorted(curve_out, key=lambda z: z[0])]}, open(os.path.join(D, 'curve.json'), 'w'), indent=1)
    res = {'voice_s': round(len(y) / SR, 3), 'v5_s': round(len(x) / SR, 3), 'lines': len(script['lines']), 'patch': rep, 'onset_fix': gaps}
    json.dump(res, open(os.path.join(D, 'v8-insert.json'), 'w'), indent=1)
    print('V8 insert', res['v5_s'], '->', res['voice_s'], 's,', len(rep), 'patch lines')


if __name__ == '__main__':
    main()
