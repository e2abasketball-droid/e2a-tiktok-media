import sys, wave, numpy as np, sherpa_onnx, subprocess
d = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
import glob
enc = sorted(glob.glob(d + '*encoder*.onnx'))[0]; dec = sorted(glob.glob(d + '*decoder*.onnx'))[0]
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=enc, decoder=dec, tokens=glob.glob(d + '*tokens.txt')[0], language='en', task='transcribe', num_threads=2)
src = sys.argv[1]
segs = [(float(a), float(b)) for a, b in (s.split('-') for s in sys.argv[2].split(','))]
for a, b in segs:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    st = rec.create_stream(); st.accept_waveform(16000, x); rec.decode_stream(st)
    print(f'[{a:5.2f}-{b:5.2f}] {st.result.text.strip()}')
