import sherpa_onnx, numpy as np, soundfile as sf, json, subprocess
d = '/tmp/ose4/asrdl/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8'
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{d}/encoder.int8.onnx', decoder=f'{d}/decoder.int8.onnx', joiner=f'{d}/joiner.int8.onnx',
                                                    tokens=f'{d}/tokens.txt', model_type='nemo_transducer', num_threads=4)
NAMES = {'A01':'01_Alfred_Hook','A02':'02_Adria_Basketball_Culture','A03':'03_Marcos_Team_Tours','A04':'04_Alfred_Experience',
         'A05':'05_Adria_Custom_Program','A06':'06_Alfred_Better_Players','A07':'07_Adria_Better_Team','A08':'08_Marcos_Bring_Your_Team'}
out = {}
for tk, nm in NAMES.items():
    for src, path in [('restored', f'/tmp/ose2/voice/rest/{nm}.wav'), ('isolated', f'/tmp/ose/voice_src/{nm}.mp4')]:
        pad = 0.3
        y = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32).copy()
        y = np.concatenate([np.zeros(int(pad*16000), np.float32), y/(np.abs(y).max()+1e-9)*0.6, np.zeros(int(pad*16000), np.float32)])
        s = rec.create_stream(); s.accept_waveform(16000, y); rec.decode_stream(s)
        r = s.result
        toks = list(r.tokens); ts = [t - pad for t in r.timestamps]
        durs = list(getattr(r, 'durations', []) or [])
        words = []
        for i, (t, tt) in enumerate(zip(toks, ts)):
            if t.startswith(' ') or t.startswith('▁') or not words: words.append(dict(w=t.strip().replace('▁', ''), s=round(tt, 3), tok=[i]))
            else: words[-1]['w'] += t; words[-1]['tok'].append(i)
        for w in words: del w['tok']
        out.setdefault(tk, {})[src] = dict(text=r.text, words=words, durations=[round(x, 3) for x in durs])
        print(tk, src, '|', r.text, '|', ' '.join('%s@%.2f' % (w['w'], w['s']) for w in words))
json.dump(out, open('/tmp/ose4/analysis/parakeet_words.json', 'w'), indent=1)
