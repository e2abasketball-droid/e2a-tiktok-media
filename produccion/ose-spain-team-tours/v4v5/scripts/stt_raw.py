import sys, glob, numpy as np, sherpa_onnx, soundfile as sf
d = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(d+'*encoder*.onnx'))[0], decoder=sorted(glob.glob(d+'*decoder*.onnx'))[0],
      tokens=glob.glob(d+'*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
for f in sys.argv[1:]:
    x, sr = sf.read(f)
    chans = [x] if x.ndim == 1 else [x[:, 0], x[:, 1]]
    for ci, c in enumerate(chans):
        y = c[::3] if sr == 48000 else c  # 16k
        # VAD segments
        h = 160; e = np.array([np.sqrt((y[i:i+320]**2).mean()+1e-12) for i in range(0, len(y)-320, h)])
        db = 20*np.log10(e+1e-9); thr = max(np.percentile(db, 20)+10, db.max()-35)
        act = db > thr
        # merge: segments separated by < 0.7 s
        segs = []; i = 0
        while i < len(act):
            if act[i]:
                j = i
                while j < len(act) and (act[j] or (j+70 < len(act) and act[j:j+70].any())): j += 1
                if (j-i)*0.01 > 0.4: segs.append((i*0.01, j*0.01))
                i = j
            else: i += 1
        print(f, 'ch', ci, 'dur %.1f' % (len(y)/16000), 'segs', len(segs))
        for a, b in segs:
            z = y[int(a*16000):int(b*16000)+1600].astype(np.float32); z = z/(np.abs(z).max()+1e-9)*0.5
            s = rec.create_stream(); s.accept_waveform(16000, z); rec.decode_stream(s)
            print('   %6.2f-%6.2f  %s' % (a, b, s.result.text.strip()))
