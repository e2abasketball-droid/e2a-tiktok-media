import numpy as np, soundfile as sf, sys
sys.path.insert(0,'/tmp/ose2/scripts')
from vrestore import modulation, hpf
from scipy.signal import welch
pairs={'02_Adria_Basketball_Culture':('Adria1_3',4.7462),'03_Marcos_Team_Tours':('Marcos1_3',2.6634),'05_Adria_Custom_Program':('Adria2_2',None),'07_Adria_Better_Team':('Adria3_1',None),'08_Marcos_Bring_Your_Team':('Marcos2_2',16.9073)}
def frames(x,sr,w=0.02):
    h=int(w*sr); n=len(x)//h; return 10*np.log10((x[:n*h].reshape(n,h)**2).mean(1)+1e-14)
def bands(x,sr):
    f,P=welch(x,sr,nperseg=4096); out=[]
    for lo,hi in [(60,150),(150,400),(400,1000),(1000,2500),(2500,5000),(5000,8000),(8000,12000),(12000,16000)]:
        m=(f>=lo)&(f<hi); out.append(10*np.log10(P[m].mean()+1e-20))
    return np.array(out)
for c,(r,off) in pairs.items():
    xc,sr=sf.read(f'/tmp/ose2/voice/src/{c}.wav'); xc=xc.mean(1) if xc.ndim>1 else xc
    xr,_=sf.read(f'/tmp/ose2/rawwav/{r}.wav')
    L=xr[:,0]; R=xr[:,1]
    print(f'== {c} <- {r}  rawL rms {10*np.log10((L**2).mean()):.1f} rawR rms {10*np.log10((R**2).mean()+1e-20):.1f} dBFS, rawL peak {20*np.log10(np.abs(L).max()):.1f}')
    for name,x in [('clean',xc),('rawL',L)]:
        x=hpf(x,sr); fr=frames(x,sr)
        b=bands(x,sr); b=b-b[2]
        print(f'  {name:6s} floor p8 {np.percentile(fr,8):6.1f}  p95 {np.percentile(fr,95):6.1f}  SNR~{np.percentile(fr,95)-np.percentile(fr,8):5.1f}  mod {modulation(x,sr):5.1f}  bands(rel 400-1k) '+' '.join(f'{v:+5.1f}' for v in b))
