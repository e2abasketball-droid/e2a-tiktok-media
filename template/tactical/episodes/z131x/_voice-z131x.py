#!/usr/bin/env python3
"""THE 1-3-1 ZONE EXPLAINED - narration from ONE continuous ElevenLabs generation (Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4,
generations_count 1; flow Y3IBdoJvqtl6IUW8vtIg, generation SBND023k7AzgbtjwYL5k, 1,124 cr, 44.1 s). NEVER regenerate.
The take = owner script (ends "...European basketball." at 40.02 s) + the hook B line (40.48-43.92 s, preview only).

Audio-first rules (owner brief sec. 36): every sentence is used exactly as generated - no cut inside a sentence, no stretch,
no gate, no re-ordering. The ONLY edit is a few longer breaths BETWEEN sentences, so the picture has time to show what the
voice just said (5 roles, 2 traps, the lanes, the rewind, two finishes). Each breath is opened at the MIDDLE of a natural
pause that both the real Scribe transcription (z131x.words-raw.json) and ffmpeg silencedetect (-45 dB) confirm (>= 0.30 s),
crossfaded 25 ms both sides and filled with a low copy of the take's own floor (never digital zero); music runs continuously
under it. Word timings are shifted by the same amounts (subtitles and graphics follow the final file exactly).

  python3 tactical/episodes/z131x/_voice-z131x.py --part main  [--tail 1.3] -> public/z131x/voice.wav + z131x/z131x.words.json
  python3 tactical/episodes/z131x/_voice-z131x.py --part hookb --duration 4.0 -> public/z131x/voice-hookb.wav + z131x-hookb.words.json
"""
import argparse, json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..'))
SR = 48000
RAW = os.path.join(T, 'public/z131x/nathaniel-z131x-take-raw.mp3')
MAIN_END = 40.24          # "basketball." ends 40.02, hook B "This" starts 40.48
HOOKB_START = 40.30
# (word index whose END opens the breath, extra seconds). Indices into z131x.words-raw.json (main part).
BREATHS = [('work?', 0.9), ('corners.#2', 1.6), ('sideline.', 1.0), ('passes.', 1.8), ('weakness.#1', 0.9),
           ('early.', 1.0), ('finish.', 1.6), ('moment.', 0.3)]


def load():
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', RAW, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True, check=True).stdout, dtype=np.float32).copy()
    w = int(0.25 * SR); e = np.convolve(x ** 2, np.ones(w), 'valid'); i = int(np.argmin(e[: len(x) - w]))
    return x, x[i:i + w].copy()


def find(words, key):
    name, _, n = key.partition('#')
    hits = [i for i, q in enumerate(words) if q['text'] == name]
    return hits[int(n) - 1 if n else 0]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--part', choices=['main', 'hookb'], default='main')
    ap.add_argument('--tail', type=float, default=1.3); ap.add_argument('--duration', type=float)
    a = ap.parse_args()
    x, floor = load()
    W = json.load(open(os.path.join(D, 'z131x.words-raw.json')))['words']
    if a.part == 'hookb':
        seg = x[int(HOOKB_START * SR):].copy()
        HW = [{'text': q['text'], 'start': round(q['start'] - HOOKB_START, 3), 'end': round(q['end'] - HOOKB_START, 3)} for q in W if q['start'] >= HOOKB_START]
        n = int((a.duration or 4.0) * SR)
        if len(seg) < n:
            seg = np.concatenate([seg, (np.resize(floor, n - len(seg)) * 0.5).astype(np.float32)])
        seg = seg[:n]; f = int(0.03 * SR); seg[-f:] *= np.linspace(1, 0, f)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                        os.path.join(T, 'public/z131x/voice-hookb.wav')], input=seg.astype(np.float32).tobytes(), check=True)
        json.dump(HW, open(os.path.join(D, 'z131x-hookb.words.json'), 'w'), indent=0)
        print(json.dumps({'part': 'hookb', 'words': len(HW), 'duration': round(len(seg) / SR, 3)}))
        return
    MW = [q for q in W if q['start'] < MAIN_END]
    # silence check (ffmpeg) for every breath point
    sil = subprocess.run(['ffmpeg', '-v', 'info', '-i', RAW, '-af', 'silencedetect=n=-45dB:d=0.15', '-f', 'null', '-'], capture_output=True, text=True).stderr
    S = []
    for ln in sil.splitlines():
        if 'silence_start' in ln:
            s0 = float(ln.split('silence_start:')[1])
        if 'silence_end' in ln:
            S.append((s0, float(ln.split('silence_end:')[1].split('|')[0])))
    cuts = []
    for key, extra in BREATHS:
        i = find(MW, key)
        gap = (MW[i]['end'], MW[i + 1]['start'])
        assert gap[1] - gap[0] >= 0.28, ('pause too short for a breath', key, gap)
        mid = 0.5 * (gap[0] + gap[1])
        assert any(s0 - 0.05 <= mid <= s1 + 0.05 for s0, s1 in S), ('no detected silence at the breath', key, mid)
        cuts.append((mid, extra, key))
    cuts.sort()
    xf = int(0.025 * SR)
    parts, t_prev, shift, out_words = [], 0.0, 0.0, []
    shifts = []
    for mid, extra, key in cuts:
        seg = x[int(t_prev * SR):int(mid * SR)].copy()
        parts.append(seg)
        fill = (np.resize(floor, int(extra * SR)) * 0.7).astype(np.float32)
        fill[:xf] *= np.linspace(0, 1, xf); fill[-xf:] *= np.linspace(1, 0, xf)
        parts.append(fill)
        shifts.append((mid, extra)); t_prev = mid
    last = x[int(t_prev * SR):int(MAIN_END * SR)].copy(); f = int(0.03 * SR); last[-f:] *= np.linspace(1, 0, f)
    parts.append(last)
    y = np.concatenate(parts)
    pad = int(a.tail * SR)
    y = np.concatenate([y, (np.resize(floor, pad) * np.linspace(0.7, 0.2, pad)).astype(np.float32)])
    for q in MW:
        sh = sum(e for m, e in shifts if m < q['start'])
        out_words.append({'text': q['text'], 'start': round(q['start'] + sh, 3), 'end': round(q['end'] + sh, 3)})
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                    os.path.join(T, 'public/z131x/voice.wav')], input=y.astype(np.float32).tobytes(), check=True)
    json.dump(out_words, open(os.path.join(D, 'z131x.words.json'), 'w'), indent=0)
    json.dump({'breaths': [{'after': k, 'take_s': round(m, 3), 'extra_s': e} for m, e, k in cuts], 'duration': round(len(y) / SR, 3),
               'last_word_end': out_words[-1]['end']}, open(os.path.join(D, 'z131x.breaths.json'), 'w'), indent=1)
    print(json.dumps({'part': 'main', 'duration': round(len(y) / SR, 3), 'words': len(out_words), 'last_word_end': out_words[-1]['end'],
                      'added': round(sum(e for _, e, _ in cuts), 2)}))


if __name__ == '__main__':
    main()
