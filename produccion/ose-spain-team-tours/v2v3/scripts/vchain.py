import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/tmp/ose2/scripts')
from vrestore import late_reverb_suppress, modulation
from scipy.signal import butter, sosfiltfilt, sosfilt, firwin2, fftconvolve, welch, stft
import pyloudnorm as pyln
SR=48000
THIRD=np.array([50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000],float)

def hpf(x,fc=80): return sosfiltfilt(butter(4,fc,'high',fs=SR,output='sos'),x)

def active_mask(x,hop=480):
    n=len(x)//hop; e=10*np.log10((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-14)
    thr=np.percentile(e,95)-20; return np.repeat(e>thr,hop), e

def ltas(x):
    m,_=active_mask(x); y=x[:len(m)][m] if m.sum()>SR*0.3 else x
    f,P=welch(y,SR,nperseg=4096)
    out=[]
    for fc in THIRD:
        lo,hi=fc/2**(1/6),fc*2**(1/6); k=(f>=lo)&(f<hi); out.append(10*np.log10(P[k].mean()+1e-20))
    out=np.array(out); return out-out[THIRD==1000][0]

def eq_to(x,cur,target,maxdb=6.0,smooth=True):
    g=np.clip(target-cur,-maxdb,maxdb)
    if smooth: g=np.convolve(np.r_[g[0],g,g[-1]],[0.25,0.5,0.25],'valid')
    # design linear-phase FIR
    fr=np.r_[0,THIRD,SR/2]; gg=np.r_[g[0],g,g[-1]]
    if fr[-2]>=fr[-1]: fr=fr[:-1]; gg=gg[:-1]
    h=firwin2(4095,fr/(SR/2),10**(gg/20))
    y=fftconvolve(x,h,'same'); return y,g

def deess(x,thr_db=-6.0,maxred=6.0):
    # split band dynamic reduction 5-10 kHz when sibilant band exceeds full band by thr
    sos=butter(4,[5000,11000],'bandpass',fs=SR,output='sos')
    s=sosfiltfilt(sos,x); rest=x-s
    w=int(0.005*SR)
    def env(v): 
        e=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same')+1e-12); return e
    es=env(s); ex=env(x)
    over=20*np.log10(es/ex)-thr_db
    red=np.clip(over,0,maxred)
    # smooth gain
    k=int(0.003*SR); red=np.convolve(red,np.ones(k)/k,'same')
    return rest+s*10**(-red/20), (float(red.max()), float((red>2).mean()*100))

def compress(x,thr_db=-22,ratio=2.0,att=0.010,rel=0.120,knee=6):
    # feed-forward RMS-ish compressor on level relative to signal
    a1=np.exp(-1/(att*SR)); r1=np.exp(-1/(rel*SR))
    lev=np.abs(x); env=np.zeros_like(x); e=0.0
    # vectorized-ish via loop in chunks of 1 sample (numba-free) -> use block approach 1 ms
    hop=48; n=int(np.ceil(len(x)/hop)); pk=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)+1e-12) for i in range(n)])
    ab=np.exp(-hop/(att*SR)); rb=np.exp(-hop/(rel*SR)); E=np.zeros(n); e=pk[0]
    for i in range(n):
        c=ab if pk[i]>e else rb; e=c*e+(1-c)*pk[i]; E[i]=e
    L=20*np.log10(E+1e-12); over=L-thr_db
    gr=np.where(over<=-knee/2,0,np.where(over>=knee/2,over*(1-1/ratio),(1-1/ratio)*(over+knee/2)**2/(2*knee)))
    g=np.interp(np.arange(len(x)),np.arange(n)*hop+hop/2,-gr)
    return x*10**(g/20), (float(gr.max()), float(np.mean(gr[L>np.percentile(L,50)])))

def expander(x,floor_target_db=-58,ratio=1.6,maxred=8.0,rel_db=26):
    # gentle downward expansion below threshold = p95-26 dB
    hop=240; n=int(np.ceil(len(x)/hop))
    pk=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)+1e-12) for i in range(n)])
    L=20*np.log10(pk); thr=np.percentile(L,95)-rel_db
    # smooth level with fast attack slow release
    S=L.copy()
    for i in range(1,n): S[i]=S[i] if S[i]>S[i-1] else 0.85*S[i-1]+0.15*S[i]
    under=np.clip(thr-S,0,None); red=np.clip(under*(ratio-1),0,maxred)
    red=np.convolve(red,np.ones(5)/5,'same')
    g=np.interp(np.arange(len(x)),np.arange(n)*hop+hop/2,-red)
    return x*10**(g/20)

def loud(x):
    m=pyln.Meter(SR); return m.integrated_loudness(x)

def norm_lufs(x,target=-20.0):
    return x*10**((target-loud(x))/20)

def fades(x,fin=0.010,fout=0.040):
    y=x.copy(); a=int(fin*SR); b=int(fout*SR)
    y[:a]*=np.sin(np.linspace(0,np.pi/2,a))**2; y[-b:]*=np.cos(np.linspace(0,np.pi/2,b))**2; return y

def metrics(x):
    m,e=active_mask(x)
    floor=np.percentile(e,8); p95=np.percentile(e,95)
    mod=modulation(x,SR)
    # musical-noise proxy in quiet frames: mean spectral peakiness 1-8 kHz
    f,t,Z=stft(x,SR,nperseg=1024,noverlap=768); S=20*np.log10(np.abs(Z)+1e-10)
    fe=10*np.log10((np.abs(Z)**2).mean(0)+1e-20); q=fe<np.percentile(fe,30)
    band=(f>1000)&(f<8000)
    if q.sum()>3:
        B=S[band][:,q]; pk=float(np.mean(np.percentile(B,98,axis=0)-np.median(B,axis=0)))
    else: pk=float('nan')
    return dict(floor=round(floor-p95,1),mod=round(mod,1),peaky=round(pk,1))

def lrs2(x,sr=SR,t60=0.6,delay_ms=80,floor_db=-6,over=0.8,onset_db=2.0,nfft=1024,hop=256):
    """Late-reverb suppression with onset protection: frames whose band energy rises
    (onsets / consonant bursts) are never attenuated; only decaying tails are reduced."""
    from scipy.ndimage import uniform_filter, maximum_filter
    f,t,X=stft(x,fs=sr,nperseg=nfft,noverlap=nfft-hop,window='hann')
    P=np.abs(X)**2+1e-14
    a=0.6; Ps=P.copy()
    for k in range(1,P.shape[1]): Ps[:,k]=a*Ps[:,k-1]+(1-a)*P[:,k]
    delta=3*np.log(10)/t60
    D=max(1,int(round(delay_ms/1000*sr/hop)))
    Lr=np.zeros_like(P); Lr[:,D:]=np.exp(-2*delta*D*hop/sr)*Ps[:,:-D]
    G=np.maximum(1-over*Lr/P,10**(floor_db/10))
    # onset protection (smoothed over 3 bands): rising energy vs previous frame
    dP=10*np.log10(uniform_filter(P,size=(5,1)))
    rise=np.zeros_like(dP); rise[:,1:]=dP[:,1:]-dP[:,:-1]
    prot=maximum_filter((rise>onset_db).astype(float),size=(1,3))
    G=np.where(prot>0,1.0,G)
    G=np.sqrt(G); G=uniform_filter(G,size=(5,3))
    from scipy.signal import istft
    _,y=istft(X*G,fs=sr,nperseg=nfft,noverlap=nfft-hop,window='hann')
    y=y[:len(x)]
    if len(y)<len(x): y=np.pad(y,(0,len(x)-len(y)))
    return y
