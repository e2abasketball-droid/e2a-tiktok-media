import numpy as np, soundfile as sf
from scipy.signal import stft
x,sr=sf.read('/tmp/ose2/music/ref.wav'); m=x.mean(1)
# low band onset envelope 40-120 Hz around 44.8-45.8
f,t,Z=stft(m,sr,nperseg=4096,noverlap=4096-240); P=np.abs(Z)**2
def band(lo,hi): k=(f>=lo)&(f<hi); return 10*np.log10(P[k].sum(0)+1e-12)
low=band(40,120); full=band(40,16000)
for a,b in [(44.9,45.7),(37.7,38.8),(47.2,47.7)]:
    k=(t>=a)&(t<=b); d=np.diff(low[k]); i=np.argmax(d); print(f'low-band biggest rise in {a}-{b}: t={t[k][i+1]:.3f} (+{d[i]:.1f} dB) ; full-band rise t={t[k][np.argmax(np.diff(full[k]))+1]:.3f}')
# spectral similarity of candidate splice points: compare 0.5 s spectra (log, 1/3 oct) before splice-out vs after splice-in
def spec_at(t0,dur=0.4):
    a=int(t0*sr); seg=m[a:a+int(dur*sr)]*np.hanning(int(dur*sr)); S=np.abs(np.fft.rfft(seg,16384))**2; ff=np.fft.rfftfreq(16384,1/sr)
    edges=40*2**(np.arange(0,28)/3); return np.array([10*np.log10(S[(ff>=edges[i])&(ff<edges[i+1])].mean()+1e-12) for i in range(len(edges)-1)])
for out_t in [37.947,38.33,38.55,38.6]:
    for in_t in [45.151,45.25,45.3]:
        pre=spec_at(out_t-0.4); post=spec_at(in_t)
        print(f'splice out {out_t:.3f} -> in {in_t:.3f}: spectral jump {np.sqrt(np.mean((pre-post)**2)):.1f} dB, level pre {10*np.log10(np.mean(m[int((out_t-0.4)*sr):int(out_t*sr)]**2)):.1f} post {10*np.log10(np.mean(m[int(in_t*sr):int((in_t+0.4)*sr)]**2)):.1f}')
