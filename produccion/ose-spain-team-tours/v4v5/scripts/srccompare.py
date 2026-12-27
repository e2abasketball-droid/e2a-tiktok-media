import json, numpy as np, soundfile as sf, subprocess, glob, sherpa_onnx
import pyloudnorm as pyln
NAMES = ['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience',
         '05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
RA = json.load(open('/tmp/ose2/voice/raw_align.json'))
rep = json.load(open('/tmp/ose2/voice/rest/restoration_report.json'))
bands = np.array(rep['bands']); target = np.array(rep['target'])
d = '/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(d+'*encoder*.onnx'))[0], decoder=sorted(glob.glob(d+'*decoder*.onnx'))[0],
      tokens=glob.glob(d+'*tokens.txt')[0], language='en', task='transcribe', num_threads=4)
def load(path, ch=None, ss=0, dur=None):
    cmd = ['ffmpeg','-v','error','-ss',str(ss),'-i',path] + (['-t',str(dur)] if dur else []) + (['-af','pan=mono|c0=c%d'%ch] if ch is not None else ['-ac','1']) + ['-ar','48000','-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)
def metrics(x, sr=48000):
    m = pyln.Meter(sr); L = m.integrated_loudness(x)
    h = int(0.005*sr); w = int(0.02*sr)
    fr = np.lib.stride_tricks.sliding_window_view(x, w)[::h]
    db = 10*np.log10((fr**2).mean(1)+1e-12)
    p95 = np.percentile(db, 95); floor = np.percentile(db, 5) - p95
    act = db > p95 - 25
    # reverb tail: energy 30-150 ms after each offset (active->inactive transition followed by >=150 ms inactivity)
    tails = []
    for k in range(1, len(act)-32):
        if act[k-1] and not act[k] and not act[k:k+30].any():
            tails.append(db[k+6:k+30].mean() - db[k-6:k].mean())
    tail = float(np.mean(tails)) if tails else float('nan')
    F = np.abs(np.fft.rfft(fr[act]*np.hanning(w), axis=1))**2; f = np.fft.rfftfreq(w, 1/sr)
    lt = F.mean(0); ltdb = 10*np.log10(lt+1e-15)
    bl = np.array([ltdb[(f >= b/2**(1/6)) & (f < b*2**(1/6))].mean() if ((f >= b/2**(1/6)) & (f < b*2**(1/6))).any() else np.nan for b in bands])
    ok = (bands >= 125) & (bands <= 10000)
    dev = bl[ok] - target[ok]; dev = dev - np.nanmean(dev)
    hf = 10*np.log10(F[:, f > 6000].sum()/F.sum())
    y = x[::3].astype(np.float32); y = y/(np.abs(y).max()+1e-9)*0.5
    s = rec.create_stream(); s.accept_waveform(16000, y); rec.decode_stream(s)
    return dict(lufs=round(L,1), floor=round(floor,1), tail=round(tail,1), ltas_dev=round(float(np.sqrt(np.nanmean(dev**2))),2), hf6k=round(hf,1), stt=s.result.text.strip())
out = {}
for nm in NAMES:
    o = {}
    o['isolated'] = metrics(load(f'/tmp/ose/voice_src/{nm}.mp4'))
    o['restored'] = metrics(sf.read(f'/tmp/ose2/voice/rest/{nm}.wav')[0])
    if nm in RA:
        r = RA[nm]
        o['raw_lav'] = metrics(load(f'/tmp/ose2/raw/{r["raw"]}.MP4', ch=0, ss=r['start'], dur=r['dur']))
    out[nm] = o
    for k, v in o.items(): print('%-28s %-9s LUFS %6.1f floor %6.1f tail %6.1f ltasdev %5.2f hf6k %6.1f | %s' % (nm, k, v['lufs'], v['floor'], v['tail'], v['ltas_dev'], v['hf6k'], v['stt']))
json.dump(out, open('/tmp/ose4/analysis/voice_sources.json','w'), indent=1)
