import numpy as np, soundfile as sf, sys, glob, os
from scipy.signal import butter, sosfiltfilt
def third_oct_centers(lo=63,hi=12500):
    c=[];f=1000.0
    k=np.arange(-12,12); cs=1000*2**(k/3); return cs[(cs>=lo)&(cs<=hi)]
def ltas(x,sr):
    N=2048;hop=512
    fr=np.lib.stride_tricks.sliding_window_view(x,N)[::hop]*np.hanning(N)
    P=np.abs(np.fft.rfft(fr,axis=1))**2; fq=np.fft.rfftfreq(N,1/sr)
    e=P.sum(1); sel=e>np.percentile(e,40)   # speech frames
    Pm=P[sel].mean(0)
    cs=third_oct_centers()
    out=[]
    for c in cs:
        m=(fq>=c/2**(1/6))&(fq<c*2**(1/6)); out.append(10*np.log10(Pm[m].sum()+1e-20))
    out=np.array(out); return cs,out
if __name__=='__main__':
    rows=[]
    for p in sys.argv[1:]:
        x,sr=sf.read(p); x=x.mean(1) if x.ndim>1 else x
        x=sosfiltfilt(butter(4,70,btype='high',fs=sr,output='sos'),x)
        cs,L=ltas(x,sr); L=L-L.max(); rows.append(L)
    rows=np.array(rows); mean=rows.mean(0)
    print('Hz    '+' '.join(f'{c:6.0f}' for c in cs))
    for p,r in zip(sys.argv[1:],rows): print(f'{os.path.basename(p)[:5]} '+' '.join(f'{v-m:+6.1f}' for v,m in zip(r,mean)))
    print('mean  '+' '.join(f'{v:6.1f}' for v in mean))
    np.save('/tmp/ose2/voice/ltas_mean.npy',np.vstack([cs,mean]))
