import numpy as np, soundfile as sf, sys, os, subprocess, glob
sys.path.insert(0,'/tmp/ose2/scripts')
from vchain import *
import sherpa_onnx
d='/tmp/ose/asr/sherpa-onnx-whisper-small.en/'
enc=sorted(glob.glob(d+'*encoder*.onnx'))[0]; dec=sorted(glob.glob(d+'*decoder*.onnx'))[0]
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=enc,decoder=dec,tokens=glob.glob(d+'*tokens.txt')[0],language='en',task='transcribe',num_threads=4)
from scipy.signal import resample_poly
def stt(x):
    y=resample_poly(x,1,3).astype(np.float32); y=y/ (np.abs(y).max()+1e-9)*0.5
    s=rec.create_stream(); s.accept_waveform(16000,y); rec.decode_stream(s); return s.result.text.strip()
t=sys.argv[1]; t60=float(sys.argv[2]); fl=float(sys.argv[3]); eqmax=float(sys.argv[4])
x,_=sf.read(f'/tmp/ose2/voice/src/{t}.wav'); x=x.mean(1) if x.ndim>1 else x
tgt=np.array(__import__('json').load(open('/tmp/ose2/voice/rest/restoration_report.json'))['target'])
a=hpf(x,80); print('hpf      ',stt(a))
b=late_reverb_suppress(a,SR,t60=t60,floor_db=fl); print('derev    ',stt(b))
cur=ltas(b); c,g=eq_to(b,cur,cur+0.75*(tgt-cur),maxdb=eqmax); print('eq       ',stt(c), np.round(g,0).astype(int).tolist())
c=norm_lufs(c,-20); e,_=deess(c,-6,5); print('deess    ',stt(e))
f,_=compress(e,-21,1.6); print('comp     ',stt(f))
h=expander(f,ratio=2.0,maxred=9,rel_db=24); print('expander ',stt(h))
c2,_=eq_to(a,ltas(a),ltas(a)+0.75*(tgt-ltas(a)),maxdb=eqmax); print('eq only  ',stt(c2))
