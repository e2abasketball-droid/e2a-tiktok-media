#!/usr/bin/env python3
"""E2A Learn new lessons (V005): narration fit from ONE continuous Nathaniel take + the standard E2A Learn outro.

Adapted from E2AL-015 _voice.py (branch claude/project-thread-co3t5b) and learn/tools/outro_standard.py (branch
claude/project-thread-vzmecj). No time-stretch, no pitch change, no re-join of separate takes: the take stays one file;
the ONLY edit is a teaching pause at some line boundaries (the picture keeps playing a demonstration while the narrator
waits), each cut at the quietest 20 ms INSIDE a silence that ffmpeg silencedetect measured in the take itself. A boundary
without a measured silence gets no pause. After the last line the standard outro reference (E2AL-001 "E2A Learn. More
than a game.", never regenerated) is appended after `outro_gap` seconds; its words become line len(lines).

Inputs (episode voice-cfg.json): {"raw": public-relative take, "scribe": public-relative Scribe words.json, "out":
public-relative voice.wav, "lead": s, "outro_gap": s, "tail": s, "pauses": {"<line>": s}}
  python3 learn/tools/nlesson_voice.py learn/episodes/E2AL-N01      (from template/)
  -> <public>/<out>, <ep>/fit.words.json, <ep>/words.json (raw take words per line), <ep>/voice-fit.json (report)
Gate (exit 1): every script word found in order in the Scribe transcript (no extra / missing / restarted words), every
cut quieter than -50 dB (+-40 ms), words in order.
"""
import json, os, re, subprocess, sys
import numpy as np

T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PUB = os.environ.get('PUBLIC_DIR', '/home/user/e2a-tiktok-media/template/public')
SR = 48000
REF = os.path.join(PUB, 'v005-lessons', 'e2a-learn-outro-ref.wav')
REF_ONSET = 0.07
REF_WORDS = [('E2A', 0.06, 0.70), ('Learn.', 0.86, 1.66), ('More', 1.78, 1.90), ('than', 1.98, 2.06),
             ('a', 2.14, 2.18), ('game.', 2.22, 2.84)]
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def silences(p, db=-38, d=0.22):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    return list(zip(st, en))


def quietest(x, a, b, win=0.02):
    i0, i1, n = int(a * SR), int(b * SR), int(win * SR)
    if i1 - i0 <= n:
        return (a + b) / 2
    e = np.convolve(x[i0:i1] ** 2, np.ones(n), 'valid')
    return (i0 + int(np.argmin(e)) + n // 2) / SR


def main(ep):
    D = os.path.join(T, ep) if not os.path.isabs(ep) else ep
    cfg = json.load(open(os.path.join(D, 'voice-cfg.json')))
    lines = json.load(open(os.path.join(D, 'script.json')))['lines']
    raw = os.path.join(PUB, cfg['raw'])
    sw = [w for w in json.load(open(os.path.join(PUB, cfg['scribe'])))['words'] if w.get('type', 'word') == 'word']
    # drop direction-tag words Scribe echoes at t~0 ("[calm," ... "tone]")
    while sw and sw[0]['text'].startswith('['):
        while sw and not sw[0]['text'].endswith(']'):
            sw.pop(0)
        sw.pop(0)
    words = [{'w': w['text'], 's': w['start'], 'e': w['end']} for w in sw]
    x = load(raw)
    sil, sil_short = silences(raw), silences(raw, d=0.1)
    L, i, problems = [], 0, []
    for k, (tag, text) in enumerate(lines):
        n = len(text.split())
        seg = words[i:i + n]
        got, want = [norm(w['w']) for w in seg], [norm(t) for t in text.split()]
        if got != want:
            problems.append({'line': k, 'want': text, 'got': ' '.join(w['w'] for w in seg)})
        L.append(seg)
        i += n
    if i != len(words):
        problems.append({'extra_words_after_script': ' '.join(w['w'] for w in words[i:])})
    if problems:
        print(json.dumps(problems, indent=1))
        sys.exit('SCRIPT INTEGRITY FAIL (Scribe transcript != script)')
    cuts, skipped = [], []
    for ks, pause in sorted(cfg['pauses'].items(), key=lambda kv: int(kv[0])):
        k = int(ks)
        e, s = L[k][-1]['e'], L[k + 1][0]['s']
        cand = [(a, b) for a, b in sil if b > e - 0.45 and a < s + 0.45 and b - a >= 0.22] or \
               [(a, b) for a, b in sil_short if b > e - 0.3 and a < s + 0.3 and b - a >= 0.1]
        if not cand:
            skipped.append(k)
            continue
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1]) / 2 - (e + s) / 2))
        q = (b - a) / 4
        c = quietest(x, a + q, b - q)
        cuts.append({'after_line': k, 'silence': [round(a, 3), round(b, 3)], 'cut': round(c, 4), 'pause': pause})
    LEAD, GAP, TAIL = cfg['lead'], cfg['outro_gap'], cfg['tail']
    parts, last = [np.zeros(int(LEAD * SR), np.float32)], 0
    for c in cuts:
        ci = int(round(c['cut'] * SR))
        parts += [x[last:ci], np.zeros(int(round(c['pause'] * SR)), np.float32)]
        last = ci
    # the take ends where the last measured silence after the last word starts (or at the file end)
    lastw = L[-1][-1]['e']
    endsil = [a for a, b in sil_short if a >= lastw - 0.15]
    x_end = int(round((min(endsil) + 0.12 if endsil else len(x) / SR) * SR))
    parts.append(x[last:min(x_end, len(x))])
    body = np.concatenate(parts)
    fade = int(0.03 * SR)
    body[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    ref = load(REF)
    t_card = len(body) / SR + GAP           # end card cut: the outro voice starts 30 ms after it
    at = t_card + 0.03 - REF_ONSET
    y = np.concatenate([body, np.zeros(int(round((at * SR))) - len(body), np.float32), ref, np.zeros(int(TAIL * SR), np.float32)])
    out = os.path.join(PUB, cfg['out'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', out],
                   input=y.tobytes(), check=True)

    def shift(t):
        return LEAD + t + sum(c['pause'] for c in cuts if c['cut'] <= t)

    fit = []
    for k, seg in enumerate(L):
        for w in seg:
            e = min([w['e']] + [c['cut'] - 0.001 for c in cuts if w['s'] < c['cut'] < w['e']])
            fit.append({'text': w['w'], 'start': round(shift(w['s']), 3), 'end': round(shift(e), 3), 'line': k})
    fit += [{'text': t, 'start': round(at + s, 3), 'end': round(at + e, 3), 'line': len(lines)} for t, s, e in REF_WORDS]

    def lvl(c, w=0.04):
        seg = x[max(0, int((c - w) * SR)):int((c + w) * SR)]
        return round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)
    for c in cuts:
        c['rms_db_pm40ms'] = lvl(c['cut'])
    bad = [c['cut'] for c in cuts if c['rms_db_pm40ms'] > -50]
    order = all(fit[j]['start'] <= fit[j + 1]['start'] + 1e-6 for j in range(len(fit) - 1))
    json.dump(fit, open(os.path.join(D, 'fit.words.json'), 'w'))
    json.dump([dict(w, line=k) for k, seg in enumerate(L) for w in seg], open(os.path.join(D, 'words.json'), 'w'))
    dur = len(y) / SR
    rep = {'take_s': round(len(x) / SR, 3), 'voice_s': round(dur, 3), 'lead': LEAD, 'card': round(t_card, 3), 'tail': TAIL,
           'cuts': cuts, 'skipped_boundaries': skipped, 'cuts_not_silent(>-50dB)': bad, 'words_in_order': order,
           'script_integrity': 'PASS (Scribe words == script words, in order, nothing extra)',
           'take_tail_kept_s': round(x_end / SR, 3)}
    json.dump(rep, open(os.path.join(D, 'voice-fit.json'), 'w'), indent=1)
    print(f"voice {dur:.2f} s, card {t_card:.2f}, {len(cuts)} pauses, skipped {skipped}, loud cuts {bad}, order {order}")
    if bad or not order:
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1])
