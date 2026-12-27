import numpy as np, soundfile as sf, glob, os, sys
from scipy.signal import fftconvolve, resample_poly
def mono(p):
    x,sr=sf.read(p,dtype='float32'); 
    if x.ndim>1: x=x.mean(1)
    return x,sr
def env(x,sr,hop=240):
    n=len(x)//hop; e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12)
    e=20*np.log10(e); e=np.maximum(e,-60); e=e-e.mean(); return e/ (e.std()+1e-9)
clean=sorted(glob.glob('/tmp/ose2/voice/src/*.wav'))
raws=sorted(glob.glob('/tmp/ose2/rawwav/*.wav'))
R={os.path.basename(r)[:-4]:mono(r) for r in raws}
for c in clean:
    xc,sr=mono(c); ec=env(xc,sr)
    best=[]
    for name,(xr,_) in R.items():
        er=env(xr,sr)
        if len(er)<len(ec): continue
        # normalized xcorr valid
        num=np.correlate(er,ec,'valid')
        # local norm
        cs=np.cumsum(np.r_[0,er**2]); L=len(ec)
        den=np.sqrt(cs[L:]-cs[:-L])*np.sqrt((ec**2).sum())+1e-9
        cc=num/den; i=int(np.argmax(cc)); best.append((cc[i],name,i*240/sr))
    best.sort(reverse=True)
    print(os.path.basename(c), ' | '.join(f'{n} {v:.2f} @{t:.2f}s' for v,n,t in best[:3]))
