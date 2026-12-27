"""Founder voice restoration: declip -> HPF/denoise -> onset-protected late-reverb suppression -> EQ/de-ess/comp -> -20 LUFS.
usage: vclean.py in.wav out_prefix t0 t1 [declip]  -> out_prefix_{soft,medium,advanced}.wav (48k mono 24-bit)"""
import sys, subprocess, numpy as np
from scipy.signal import stft, istft
from scipy.ndimage import uniform_filter1d
SR = 48000
def ff_read(p, af=None):
    cmd = ['ffmpeg','-v','error','-i',p] + (['-af',af] if af else []) + ['-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).copy()
def ff_write(x,p,af=None):
    cmd=['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-']+(['-af',af] if af else [])+['-ar',str(SR),'-c:a','pcm_s24le',p]
    subprocess.run(cmd,input=x.astype(np.float32).tobytes(),check=True)
def dereverb(x, t60, floor_db, protect=True):
    f,t,Z=stft(x,SR,nperseg=1024,noverlap=768); P=np.abs(Z)**2; hop=256/SR
    d=int(0.05/hop)  # late reverb starts 50 ms after direct sound
    decay=np.exp(-6.9*hop/t60*np.arange(1,40))  # power decay per frame
    late=np.zeros_like(P)
    for k,a in enumerate(decay):
        sh=d+k
        if sh<P.shape[1]: late[:,sh:]+=a*P[:,:-sh]*(1-np.exp(-6.9*hop/t60))
    G=np.maximum(1-late/(P+1e-12),10**(floor_db/10)); G=np.sqrt(G)
    if protect:  # onsets (energy rise) keep full gain so consonants survive
        e=10*np.log10(P.sum(0)+1e-12); rise=np.r_[0,np.diff(uniform_filter1d(e,2))]
        on=uniform_filter1d((rise>2.5).astype(float),5)>0; G[:,on]=np.maximum(G[:,on],0.9)
    G=uniform_filter1d(G,3,axis=1)
    _,y=istft(Z*G,SR,nperseg=1024,noverlap=768); return y[:len(x)]
if __name__=='__main__':
    src,outp,t0,t1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); dc=len(sys.argv)>5
    pre=f'atrim=start={t0}:end={t1},asetpts=N/SR/TB'+(',adeclip=w=55:o=75:a=8:t=10:n=1000' if dc else '')+',highpass=f=80:p=2,lowpass=f=15000'
    x=ff_read(src,pre)
    levels={'soft':(0.45,-6,6),'medium':(0.7,-9,9),'advanced':(1.0,-13,12)}
    for name,(t60,fl,nr) in levels.items():
        y=dereverb(x,t60,fl)
        post=(f'afftdn=nr={nr}:nf=-50:tn=1,equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2,'
              'equalizer=f=7000:t=q:w=2:g=-1.5,deesser=i=0.35:m=0.5:f=0.5,'
              'acompressor=threshold=-22dB:ratio=1.8:attack=8:release=120:makeup=2,'
              'loudnorm=I=-20:TP=-3:LRA=9:linear=true,afade=t=in:d=0.02')
        ff_write(y,f'{outp}_{name}.wav',post)
    ff_write(x,f'{outp}_prep.wav')
