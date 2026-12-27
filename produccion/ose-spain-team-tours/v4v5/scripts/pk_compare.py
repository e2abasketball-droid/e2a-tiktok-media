import sherpa_onnx, numpy as np, json, subprocess, sys
d = '/tmp/ose4/asrdl/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8'
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{d}/encoder.int8.onnx', decoder=f'{d}/decoder.int8.onnx', joiner=f'{d}/joiner.int8.onnx',
                                                    tokens=f'{d}/tokens.txt', model_type='nemo_transducer', num_threads=4)
TAKES = ['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
for t in TAKES:
    for v, p in [('iso', f'/tmp/ose/voice_src/{t}.mp4'), ('V002', f'/tmp/ose2/voice/rest/{t}.wav'), ('L', f'/tmp/ose4/voice/var_L/{t}.wav'), ('M', f'/tmp/ose4/voice/var_M/{t}.wav')]:
        y = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32).copy()
        y = np.concatenate([np.zeros(4800, np.float32), y/(np.abs(y).max()+1e-9)*0.6, np.zeros(4800, np.float32)])
        s = rec.create_stream(); s.accept_waveform(16000, y); rec.decode_stream(s)
        print('%-28s %-4s %s' % (t, v, s.result.text))
