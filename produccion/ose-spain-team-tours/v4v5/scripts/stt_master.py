"""STT QC of a delivered master: decode its AAC track, transcribe each narrator segment, the whole program and the last 10 s
(Parakeet TDT 0.6B v2 + Whisper small). Prints text per window and the comparison with the script."""
import sys, glob, subprocess, numpy as np, sherpa_onnx
sys.path.insert(0, '/tmp/ose4/scripts'); import voice_edl as VE
P = '/tmp/ose4/asrdl/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
pk = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=P + 'encoder.int8.onnx', decoder=P + 'decoder.int8.onnx', joiner=P + 'joiner.int8.onnx',
                                                    tokens=P + 'tokens.txt', model_type='nemo_transducer', num_threads=4)
W = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
wh = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(W + '*encoder*.onnx'))[0], decoder=sorted(glob.glob(W + '*decoder*.onnx'))[0],
                                                tokens=glob.glob(W + '*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
def run(rec, y):
    s = rec.create_stream(); s.accept_waveform(16000, y.astype(np.float32)); rec.decode_stream(s); return s.result.text.strip()
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); print('==', f.split('/')[-1], f'{len(y) / 16000:.2f} s')
    lay = VE.layout(); ks = sorted(lay, key=lay.get)
    for i, k in enumerate(ks):
        a = lay[k] - 0.1; b = (lay[ks[i + 1]] - 0.02) if i + 1 < len(ks) else 34.9
        print(f'  {k} {a:6.2f}-{b:6.2f}  PK: {run(pk, y[int(a * 16000):int(b * 16000)])}')
    print('  LAST 10 s PK:', run(pk, y[25 * 16000:]))
    print('  LAST 10 s WH:', run(wh, y[25 * 16000:]))
    print('  FULL PK:', run(pk, y))
