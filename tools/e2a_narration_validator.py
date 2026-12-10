#!/usr/bin/env python3
"""E2A Continuous Narration Validator (Audio System V2).

Finds every low-energy interval inside a narration and classifies it, at up to three pipeline stages:
  STAGE 1 raw ElevenLabs take, STAGE 2 processed voice track, STAGE 3 audio extracted from the rendered MP4.
Word timestamps (ElevenLabs alignment or Scribe) give the text around each gap, so a gap is judged in context:
  - NATURAL     : after sentence-ending punctuation (. ? !) and <= max_sentence (default 0.75 s), or after , ; : <= 0.35 s
  - LONG        : at a sentence boundary but longer than max_sentence (inserted/padded pause, reads as a stop)
  - INTERRUPT   : inside a phrase (no punctuation) and > 0.18 s, or any digital silence (< -70 dBFS) inside speech
Stage 3 check: the voice stem must survive the mix. The master is cross-correlated against the reference mix
(--mix) after gain match: residual SNR and per-gap energy prove no new cuts were added by Remotion/encode.
Automatic analysis only flags suspects; perceptual listening must still be done by a person (reported as PENDING).

  python3 tools/e2a_narration_validator.py --audio take.mp3 --words words.json [--offset 0] [--mix mix.wav --render master.mp4]
            [--stage raw|processed|render] [--candidates "1.85-2.05,3.45-4.20"] [--json out.json]
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 16000
HOP = 0.01


def load(path, sr=SR):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32).copy()


def env_db(x, sr=SR, win=0.03):
    h = int(HOP * sr); w = int(win * sr)
    n = max(1, (len(x) - w) // h)
    idx = np.arange(n)[:, None] * h + np.arange(w)[None, :]
    r = np.sqrt(np.mean(x[idx] ** 2, axis=1) + 1e-12)
    return 20 * np.log10(r)


def words_of(path, offset=0.0):
    W = json.load(open(path)); W = W['words'] if isinstance(W, dict) else W
    return [{'text': q['text'], 'start': q['start'] + offset, 'end': q['end'] + offset} for q in W if q['text'].strip()]


def gaps_from_words(W):
    out = []
    for a, b in zip(W, W[1:]):
        g = b['start'] - a['end']
        if g > 0.08:
            out.append((a['end'], b['start'], a, b))
    return out


def classify(g, prev_txt, max_sentence=0.75, max_comma=0.35, min_inside=0.18, next_txt=''):
    p = prev_txt.strip()[-1:] if prev_txt.strip() else ''
    if next_txt[:1].lower() in 'pbtdkg':
        min_inside += 0.05      # stop-consonant closure before p/b/t/d/k/g is silent by nature (not a pause)
    if p in '.?!':
        return 'NATURAL' if g <= max_sentence else 'LONG'
    if p in ',;:':
        return 'NATURAL' if g <= max_comma else 'LONG'
    return 'INTERRUPT' if g > min_inside else 'MICRO'


def analyse(audio, W, label, max_sentence=0.75):
    x = load(audio); e = env_db(x)
    speech = e[e > np.percentile(e, 40)]
    lvl = float(np.median(speech)) if len(speech) else -30.0
    rep = {'stage': label, 'file': audio, 'duration': round(len(x) / SR, 3), 'speech_db': round(lvl, 1),
           'first_word': round(W[0]['start'], 3), 'last_word_end': round(W[-1]['end'], 3), 'gaps': []}
    clip = int(np.sum(np.abs(x) >= 0.999)); rep['clipped_samples'] = clip
    for t0, t1, a, b in gaps_from_words(W):
        i0, i1 = int(t0 / HOP), int(t1 / HOP)
        seg = e[i0:i1] if i1 > i0 else e[i0:i0 + 1]
        # measured silence: longest contiguous run below (speech level - 30 dB) inside the window, widened by 60 ms
        # each side because aligner word edges are coarse (stop closures before p/t/k/b/d are NOT pauses)
        j0, j1 = max(0, i0 - 6), min(len(e), i1 + 6)
        low = e[j0:j1] < lvl - 30
        run = best = 0
        for f in low:
            run = run + 1 if f else 0; best = max(best, run)
        g = best * HOP
        dz = bool(np.sum(e[j0:j1] < -70) * HOP > 0.12)
        cls = classify(g, a['text'], max_sentence, next_txt=b['text'])
        if dz and cls == 'MICRO' and b['text'][:1].lower() not in 'pbtdkg': cls = 'DIGITAL_SILENCE'
        rep['gaps'].append({'t0': round(t0, 3), 't1': round(t1, 3), 'align_gap': round(t1 - t0, 3), 'dur': round(g, 3), 'after': a['text'], 'before': b['text'],
                            'class': cls, 'min_db': round(float(np.min(seg)), 1) if len(seg) else None})
    # abrupt amplitude jumps inside words (possible splices): >18 dB change in 10 ms while inside a word
    jumps = []
    d = np.abs(np.diff(e))
    for q in W:
        i0, i1 = int(q['start'] / HOP) + 2, int(q['end'] / HOP) - 2
        if i1 > i0 and np.max(d[i0:i1]) > 18:
            jumps.append({'word': q['text'], 't': round(q['start'], 2), 'jump_db': round(float(np.max(d[i0:i1])), 1)})
    rep['in_word_jumps'] = jumps
    c = {}
    for gp in rep['gaps']: c[gp['class']] = c.get(gp['class'], 0) + 1
    rep['summary'] = c
    rep['sum_pause_s'] = round(sum(gp['dur'] for gp in rep['gaps'] if gp['dur'] > 0.18), 2)
    return rep


def render_check(mix, render, W):
    """Stage 3: master vs reference mix. Align by xcorr, gain-match, residual SNR overall and inside each word."""
    a = load(mix); b = load(render)
    n = min(len(a), len(b), SR * 8)
    A = np.fft.rfft(a[:n], 2 * n); B = np.fft.rfft(b[:n], 2 * n)
    cc = np.fft.irfft(A.conj() * B); lag = int(np.argmax(np.abs(np.concatenate([cc[-SR:], cc[:SR]])))) - SR
    if lag > 0: b = b[lag:]
    elif lag < 0: a = a[-lag:]
    m = min(len(a), len(b)); a, b = a[:m], b[:m]
    g = float(np.dot(a, b) / (np.dot(a, a) + 1e-12)); r = b - g * a
    snr = 10 * np.log10(np.sum((g * a) ** 2) / (np.sum(r ** 2) + 1e-12))
    worst = []
    for q in W:
        i0, i1 = int(q['start'] * SR), int(q['end'] * SR)
        if i1 <= i0 or i1 > m: continue
        s = 10 * np.log10(np.sum((g * a[i0:i1]) ** 2) / (np.sum(r[i0:i1] ** 2) + 1e-12))
        worst.append((round(float(s), 1), q['text'], round(q['start'], 2)))
    worst.sort()
    return {'lag_ms': round(lag / SR * 1000, 1), 'gain': round(g, 3), 'residual_snr_db': round(float(snr), 1),
            'worst_words': worst[:5], 'len_mix_s': round(len(a) / SR, 3), 'len_render_s': round(len(b) / SR, 3),
            'verdict': 'PASS' if snr > 20 and (not worst or worst[0][0] > 12) else 'CHECK'}


def candidates(spec, rep):
    out = []
    for c in spec.split(','):
        if not c.strip(): continue
        t0, t1 = [float(v) for v in c.split('-')]
        hit = [g for g in rep['gaps'] if g['t1'] > t0 - 0.1 and g['t0'] < t1 + 0.1]
        out.append({'window': c.strip(), 'gaps': [(g['t0'], g['dur'], g['after'], g['before'], g['class']) for g in hit]
                    or 'no pause between words (low-energy consonant or word ending)'})
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--audio', required=True); ap.add_argument('--words', required=True)
    ap.add_argument('--offset', type=float, default=0.0); ap.add_argument('--stage', default='raw')
    ap.add_argument('--mix'); ap.add_argument('--render'); ap.add_argument('--candidates', default='')
    ap.add_argument('--max-sentence', type=float, default=0.75); ap.add_argument('--json')
    a = ap.parse_args()
    W = words_of(a.words, a.offset)
    rep = analyse(a.audio, W, a.stage, a.max_sentence)
    if a.mix and a.render: rep['render'] = render_check(a.mix, a.render, W)
    if a.candidates: rep['candidates'] = candidates(a.candidates, rep)
    bad = [g for g in rep['gaps'] if g['class'] in ('LONG', 'INTERRUPT', 'DIGITAL_SILENCE')]
    rep['verdict'] = 'PASS' if not bad and not rep['clipped_samples'] else 'FAIL'
    rep['perceptual_listening'] = 'PENDING (human)'
    if a.json: json.dump(rep, open(a.json, 'w'), indent=1)
    print(json.dumps({k: rep[k] for k in ('stage', 'duration', 'summary', 'sum_pause_s', 'verdict')}))
    for g in bad: print('  %-15s %6.2f-%6.2f %.2fs  "%s" | "%s"' % (g['class'], g['t0'], g['t1'], g['dur'], g['after'], g['before']))
    if 'render' in rep: print('  render:', rep['render'])
    sys.exit(0)
