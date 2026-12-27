import sys, glob, numpy as np, sherpa_onnx, subprocess
for model in ['base.en', 'small.en']:
    d = f'/tmp/ose/asr/sherpa-onnx-whisper-{model}/'
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(d+'*encoder*.onnx'))[0], decoder=sorted(glob.glob(d+'*decoder*.onnx'))[0],
          tokens=glob.glob(d+'*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
    for spec in sys.argv[1:]:
        f, a, b = spec.split(',')
        y = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',a,'-t',str(float(b)-float(a)),'-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32).copy()
        y = y/(np.abs(y).max()+1e-9)*0.5
        s = rec.create_stream(); s.accept_waveform(16000, y); rec.decode_stream(s)
        print(model, spec.split('/')[-1], '|', s.result.text.strip())
