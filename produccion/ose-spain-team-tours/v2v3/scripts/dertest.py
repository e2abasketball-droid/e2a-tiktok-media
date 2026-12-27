import numpy as np, soundfile as sf, sys, glob, json
sys.path.insert(0,'/tmp/ose2/scripts')
from vchain import *
import sherpa_onnx
from scipy.signal import resample_poly
d='/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=sorted(glob.glob(d+'*encoder*.onnx'))[0],decoder=sorted(glob.glob(d+'*decoder*.onnx'))[0],tokens=glob.glob(d+'*tokens.txt')[0],language='en',task='transcribe',num_threads=4)
def stt(x):
    y=resample_poly(x,1,3).astype(np.float32); y=y/(np.abs(y).max()+1e-9)*0.5
    s=rec.create_stream(); s.accept_waveform(16000,y); rec.decode_stream(s); return s.result.text.strip()
TAKES=['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
cfgs={'A_t.6_f-6_o.8':dict(t60=0.6,floor_db=-6,over=0.8),'B_t.8_f-8_o.9':dict(t60=0.8,floor_db=-8,over=0.9),'C_t1.0_f-10_o1':dict(t60=1.0,floor_db=-10,over=1.0)}
for t in TAKES:
    x,_=sf.read(f'/tmp/ose2/voice/src/{t}.wav'); x=hpf(x.mean(1) if x.ndim>1 else x,80)
    print(f'## {t} base mod {modulation(x,SR):.1f}: {stt(x)}')
    for k,c in cfgs.items():
        y=lrs2(x,**c); print(f'   {k:14s} mod {modulation(y,SR):.1f} peaky {metrics(y)["peaky"]}: {stt(y)}')
