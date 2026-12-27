import numpy as np, soundfile as sf, sys, os, json
from scipy.signal import butter, sosfiltfilt, stft, istft
from nara_wpe.wpe import wpe

def load(p):
    x,sr=sf.read(p); x=x.mean(1) if x.ndim>1 else x
    return x.astype(np.float64),sr

def hpf(x,sr,fc=75,order=4):
    return sosfiltfilt(butter(order,fc,btype='high',fs=sr,output='sos'),x)

def wpe_derev(x,sr,taps=10,delay=3,iters=3,nfft=1024,hop=256,mix=1.0):
    f,t,X=stft(x,fs=sr,nperseg=nfft,noverlap=nfft-hop,window='hann')
    Y=X[:,None,:]  # F,D,T
    Z=wpe(Y,taps=taps,delay=delay,iterations=iters,statistics_mode='full')
    _,y=istft(Z[:,0,:],fs=sr,nperseg=nfft,noverlap=nfft-hop,window='hann')
    y=y[:len(x)]
    if len(y)<len(x): y=np.pad(y,(0,len(x)-len(y)))
    return mix*y+(1-mix)*x

def late_reverb_suppress(x,sr,t60=0.5,delay_ms=50,floor_db=-10,over=1.0,nfft=1024,hop=256):
    # Lebart/Habets style: late reverb PSD = exp(-2*delta*Td) * |X(t-Td)|^2 smoothed
    f,t,X=stft(x,fs=sr,nperseg=nfft,noverlap=nfft-hop,window='hann')
    P=np.abs(X)**2
    # smooth power over time
    a=0.6; Ps=P.copy()
    for k in range(1,P.shape[1]): Ps[:,k]=a*Ps[:,k-1]+(1-a)*P[:,k]
    delta=3*np.log(10)/t60
    D=max(1,int(round(delay_ms/1000*sr/hop)))
    L=np.zeros_like(P); L[:,D:]=np.exp(-2*delta*D*hop/sr)*Ps[:,:-D]
    G=np.maximum(1-over*L/(P+1e-12),10**(floor_db/10))
    G=np.sqrt(G)
    # smooth gain over freq/time a bit to avoid musical noise
    from scipy.ndimage import uniform_filter
    G=uniform_filter(G,size=(3,3))
    _,y=istft(X*G,fs=sr,nperseg=nfft,noverlap=nfft-hop,window='hann')
    y=y[:len(x)]
    if len(y)<len(x): y=np.pad(y,(0,len(x)-len(y)))
    return y

def modulation(x,sr):
    y=sosfiltfilt(butter(4,[300,4000],btype='band',fs=sr,output='sos'),x)
    hop=int(0.01*sr); e=np.array([np.mean(y[i:i+hop*2]**2) for i in range(0,len(y)-2*hop,hop)])+1e-14
    d=10*np.log10(e); return np.percentile(d,95)-np.percentile(d,10)

if __name__=='__main__':
    src=sys.argv[1]; x,sr=load(src); x=hpf(x,sr)
    res={'orig':modulation(x,sr)}
    for taps in (6,10,16):
        y=wpe_derev(x,sr,taps=taps); res[f'wpe{taps}']=modulation(y,sr)
    for t60 in (0.4,0.7,1.0):
        y=late_reverb_suppress(x,sr,t60=t60); res[f'lrs{t60}']=modulation(y,sr)
    print(os.path.basename(src)[:24], ' '.join(f'{k}:{v:.1f}' for k,v in res.items()))
