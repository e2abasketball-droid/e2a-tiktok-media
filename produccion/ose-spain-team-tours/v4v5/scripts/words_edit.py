"""Word timings of the edited narration (reel time): Parakeet TDT on each take window of voice_edit.wav, onsets snapped to the
energy rise (5 ms hop) and ends from the energy fall before the next word. Output analysis/words_edit.json."""
import sys, json, numpy as np, soundfile as sf, sherpa_onnx
sys.path.insert(0, '/tmp/ose4/scripts'); import voice_edl as V
d = '/tmp/ose4/asrdl/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8'
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{d}/encoder.int8.onnx', decoder=f'{d}/decoder.int8.onnx', joiner=f'{d}/joiner.int8.onnx',
                                                    tokens=f'{d}/tokens.txt', model_type='nemo_transducer', num_threads=4)
y, sr = sf.read('/tmp/ose4/voice/voice_edit.wav'); hop = int(0.005 * sr)
env = 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(hop * 4) / (hop * 4), 'same'))[::hop] + 1e-9)
from scipy.signal import resample_poly
st = V.layout(); segs = V.reel_segments(); out = []
for tk in V.EDL:
    ss = [s for s in segs if s['take'] == tk]; a, b = ss[0]['ra'], ss[-1]['rb']
    x = y[int(a * sr):int(b * sr)]; x16 = resample_poly(x, 1, 3).astype(np.float32); pad = 0.3
    x16 = np.concatenate([np.zeros(int(pad * 16000), np.float32), x16 / (np.abs(x16).max() + 1e-9) * 0.6, np.zeros(int(pad * 16000), np.float32)])
    s = rec.create_stream(); s.accept_waveform(16000, x16); rec.decode_stream(s); r = s.result
    words = []
    for t, tt in zip(r.tokens, r.timestamps):
        if t.startswith(' ') or not words: words.append(dict(text=t.strip(), s=a + tt - pad))
        else: words[-1]['text'] += t
    thr = max(np.percentile(env[int(a / 0.005):int(b / 0.005)], 20) + 10, -55)
    for i, w in enumerate(words):
        k0 = int(w['s'] / 0.005); lo, hi = max(k0 - 16, 0), k0 + 16        # snap onset within +-80 ms to first frame above thr
        on = next((k for k in range(lo, hi) if env[k] > thr), k0); w['s'] = round(max(on * 0.005, a), 3)
    for i, w in enumerate(words):
        nxt = words[i + 1]['s'] if i + 1 < len(words) else b
        k = int(nxt / 0.005) - 1
        while k > int(w['s'] / 0.005) + 8 and env[k] < thr: k -= 1
        w['e'] = round(min((k + 1) * 0.005, nxt), 3); w['take'] = tk
    print(tk, r.text)
    out += words
json.dump(out, open('/tmp/ose4/analysis/words_edit.json', 'w'), indent=0)
print(' '.join(f"{w['text']}@{w['s']:.2f}-{w['e']:.2f}" for w in out))
