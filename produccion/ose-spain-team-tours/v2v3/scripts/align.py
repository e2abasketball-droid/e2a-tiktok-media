import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, fftconvolve
pairs={'02_Adria_Basketball_Culture':'Adria1_3','03_Marcos_Team_Tours':'Marcos1_3','05_Adria_Custom_Program':'Adria2_2','07_Adria_Better_Team':'Adria3_1','08_Marcos_Bring_Your_Team':'Marcos2_2'}
sos=butter(4,[200,4000],'bandpass',fs=48000,output='sos')
def mono(p):
    x,sr=sf.read(p,dtype='float64'); return (x.mean(1) if x.ndim>1 else x),sr
def db(v): return 20*np.log10(v+1e-12)
for c,r in pairs.items():
    xc,sr=mono(f'/tmp/ose2/voice/src/{c}.wav'); xr,_=mono(f'/tmp/ose2/rawwav/{r}.wav')
    a=sosfiltfilt(sos,xc); b=sosfiltfilt(sos,xr)
    cc=fftconvolve(b,a[::-1],'valid')
    cs=np.cumsum(np.r_[0,b**2]); L=len(a); den=np.sqrt(cs[L:]-cs[:-L])*np.linalg.norm(a)+1e-12
    n=cc/den; i=int(np.argmax(np.abs(n)))
    seg=xr[i:i+L]
    # gain fit
    g=np.dot(seg,xc)/np.dot(seg,seg)
    res=xc-g*seg
    # stereo of raw
    xs,_=sf.read(f'/tmp/ose2/rawwav/{r}.wav'); lr=np.corrcoef(xs[:,0],xs[:,1])[0,1]; ld=db(np.sqrt((xs[:,0]**2).mean()))-db(np.sqrt((xs[:,1]**2).mean()))
    print(f'{c} <- {r}: offset {i/sr:.4f}s  ncc {n[i]:+.3f}  gain {db(abs(g)):+.1f} dB  residual {db(np.linalg.norm(res))-db(np.linalg.norm(xc)):+.1f} dB  rawLRcorr {lr:.3f} L-R {ld:+.1f}dB')
    np.save(f'/tmp/ose2/voice/off_{c}.npy',np.array([i,sr]))
