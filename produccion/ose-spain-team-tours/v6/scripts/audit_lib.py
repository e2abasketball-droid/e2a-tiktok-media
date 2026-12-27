"""V006 voice audit: every take x every available version (owner isolated 'src', V002 restoration 'rest', gentler 'var_L',
'var_M'). Metrics: STT (Parakeet + Whisper small) vs script words, noise floor, late-reverb ratio after word offsets, HF consonant
band, spectral tilt, true peak. Writes audit.json + a table."""
import sys, json, glob, numpy as np, soundfile as sf, sherpa_onnx, re
from scipy.signal import resample_poly
SCRIPT = {'01': "What if your team's next basketball experience was thousands of kilometers away from home",
          '02': 'The best way for a team to grow is to leave home face new opponents and experience a new basketball culture',
          '03': "That's the reason why we created the E2A Spain Team Tours",
          '04': 'Training camps games against the Spanish teams and an international competition',
          '05': 'Every team is different so we design each program around your players',
          '06': "Because the best basketball experiences aren't just about becoming better players",
          '07': 'They are about becoming a better team', '08': 'Bring your team to Spain'}
VERS = {'src': '/tmp/ose2/voice/src', 'rest': '/tmp/ose2/voice/rest', 'var_L': '/tmp/ose4/voice/var_L', 'var_M': '/tmp/ose4/voice/var_M'}
VERS={}
P = '/tmp/ose4/asrdl/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
pk = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=P + 'encoder.int8.onnx', decoder=P + 'decoder.int8.onnx', joiner=P + 'joiner.int8.onnx',
                                                    tokens=P + 'tokens.txt', model_type='nemo_transducer', num_threads=4)
W = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
wh = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(W + '*encoder*.onnx'))[0], decoder=sorted(glob.glob(W + '*decoder*.onnx'))[0],
                                                tokens=glob.glob(W + '*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
norm = lambda s: re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('e2a', 'e two a')).split()
def wer(ref, hyp):
    r, h = norm(ref), norm(hyp); d = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        prev, d[0] = d.copy(), i
        for j in range(1, len(h) + 1): d[j] = min(prev[j] + 1, d[j - 1] + 1, prev[j - 1] + (r[i - 1] != h[j - 1]))
    return d[len(h)] / len(r)
def stt(rec, y16):
    s = rec.create_stream(); s.accept_waveform(16000, (y16 / (np.abs(y16).max() + 1e-9) * 0.5).astype(np.float32)); rec.decode_stream(s); return s.result.text.strip()
def metrics(x, sr):
    hop = int(0.01 * sr); e = np.array([np.mean(x[i:i + hop] ** 2) for i in range(0, len(x) - hop, hop)]) + 1e-12; db = 10 * np.log10(e)
    pk95 = np.percentile(db, 95); floor = np.percentile(db, 8) - pk95
    # word offsets: frames where level drops >12 dB within 60 ms after being within 6 dB of a local peak
    tails = []
    for i in range(10, len(db) - 25):
        if db[i] > pk95 - 8 and db[i + 6] < db[i] - 12:
            tails.append(np.mean(db[i + 8:i + 20]) - db[i])
    rev = float(np.median(tails)) if tails else float('nan')
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / sr)
    band = lambda a, b: 10 * np.log10(X[(f >= a) & (f < b)].sum() + 1e-12)
    tot = band(80, 12000)
    return dict(floor_db=round(float(floor), 1), late_tail_db=round(rev, 1), hf_4_10k=round(band(4000, 10000) - tot, 1),
                low_80_250=round(band(80, 250) - tot, 1), presence_2_5k=round(band(2000, 5000) - tot, 1))
out = {}
