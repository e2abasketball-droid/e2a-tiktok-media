import sys, glob, subprocess, numpy as np, sherpa_onnx
d = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(d + '*encoder*.onnx'))[0], decoder=sorted(glob.glob(d + '*decoder*.onnx'))[0],
                                                 tokens=glob.glob(d + '*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32).copy(); y = y / (np.abs(y).max() + 1e-9) * 0.5
    s = rec.create_stream(); s.accept_waveform(16000, y); rec.decode_stream(s); print(f.split('/')[-1], '|', s.result.text.strip())
