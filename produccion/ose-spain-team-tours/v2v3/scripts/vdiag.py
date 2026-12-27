import numpy as np, wave, glob, sys, os, subprocess
def rd(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2)
sr=48000
for p in sorted(glob.glob('/tmp/ose2/voice/src/*.wav')):
    x=rd(p); L,R=x[:,0],x[:,1]; m=x.mean(1)
    name=os.path.basename(p)[:2]
    # stereo
    diff=L-R; sd=20*np.log10(np.sqrt(np.mean(diff**2))+1e-12)-20*np.log10(np.sqrt(np.mean(m**2)))
    n=1<<15; c=np.fft.irfft(np.fft.rfft(L[:n*4] if len(L)>n*4 else L,n*8)*np.conj(np.fft.rfft(R[:n*4] if len(R)>n*4 else R,n*8)))
    lag=int(np.argmax(c)); lag=lag-n*8 if lag>n*4 else lag
    lev=20*np.log10(np.sqrt(np.mean(L**2))/np.sqrt(np.mean(R**2)))
    # echo: autocorrelation of mono (whitened) at lags 3-300 ms
    X=np.fft.rfft(m,1<<int(np.ceil(np.log2(len(m)*2))))
    W=X/ (np.abs(X)**0.8+1e-9)  # partial whitening
    ac=np.fft.irfft(np.abs(W)**2); ac/=ac[0]
    lags=np.arange(int(0.003*sr),int(0.3*sr))
    seg=ac[lags]; top=np.argsort(seg)[::-1][:3]
    ech=[(round(lags[i]/sr*1000,1),round(float(seg[i]),3)) for i in top]
    # cepstral echo
    # noise floor: 10th percentile of 20 ms RMS
    fr=int(0.02*sr); k=len(m)//fr; r=np.array([np.sqrt(np.mean(m[i*fr:(i+1)*fr]**2)) for i in range(k)])+1e-9
    db=20*np.log10(r); nf=np.percentile(db,8); pk=np.percentile(db,95)
    # bandwidth: freq where long-term spectrum falls 60 dB below its max
    F=np.abs(np.fft.rfft(m*np.hanning(len(m))))**2; fq=np.fft.rfftfreq(len(m),1/sr)
    Fs=10*np.log10(np.convolve(F,np.ones(200)/200,'same')+1e-20)
    hi=fq[np.where(Fs>Fs.max()-70)[0].max()]
    # band balance relative (dB) in octave-ish bands
    bands=[(80,160),(160,315),(315,630),(630,1250),(1250,2500),(2500,5000),(5000,10000),(10000,16000)]
    tot=F[(fq>80)&(fq<16000)].sum()
    bb=[round(10*np.log10(F[(fq>=a)&(fq<b)].sum()/tot),1) for a,b in bands]
    print(f'{name}: L-R diff {sd:6.1f} dB, L/R lag {lag} smp, L/R level {lev:+.2f} dB | echo peaks (ms,coef) {ech} | floor p8 {nf:6.1f} p95 {pk:6.1f} dB | -70dB bw {hi:5.0f} Hz')
    print('     bands 80-160..10k-16k:',bb)
