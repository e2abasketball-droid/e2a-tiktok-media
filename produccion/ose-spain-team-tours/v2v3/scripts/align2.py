import numpy as np, soundfile as sf, json, sys
sys.path.insert(0,'/tmp/ose2/scripts')
from vrestore import modulation, hpf
pairs={'05a':('05_Adria_Custom_Program','Adria2_1'),'05b':('05_Adria_Custom_Program','Adria2_2'),'07a':('07_Adria_Better_Team','Adria3'),'07b':('07_Adria_Better_Team','Adria3_1'),'07c':('07_Adria_Better_Team','Adria3_2')}
def env(x,sr,hop=48):
    n=len(x)//hop; e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12); return np.maximum(20*np.log10(e),-70)
def frames(x,sr,w=0.02):
    h=int(w*sr); n=len(x)//h; return 10*np.log10((x[:n*h].reshape(n,h)**2).mean(1)+1e-14)
out={}
for key,(c,r) in pairs.items():
    if r is None: continue
    xc,sr=sf.read(f'/tmp/ose2/voice/src/{c}.wav'); xc=xc.mean(1) if xc.ndim>1 else xc
    xr,_=sf.read(f'/tmp/ose2/rawwav/{r}.wav'); L=xr[:,0]
    ec=env(hpf(xc,sr),sr); er=env(hpf(L,sr),sr)
    ec=(ec-ec.mean())/ec.std(); 
    best=(-9,0)
    for i in range(0,len(er)-len(ec)):
        s=er[i:i+len(ec)]; s=(s-s.mean())/(s.std()+1e-9); v=float(np.dot(s,ec)/len(ec))
        if v>best[0]: best=(v,i)
    i0=best[1]*48
    seg=L[i0:i0+len(xc)]
    clip=int((np.abs(seg)>=0.999).sum())
    a=hpf(xc,sr); b=hpf(seg,sr); fa=frames(a,sr); fb=frames(b,sr)
    print(f'{c} <- {r}: start {i0/sr:.3f}s envcorr {best[0]:.2f} | clipped samples in seg {clip} | clean floor {np.percentile(fa,8):.1f} mod {modulation(a,sr):.1f} | rawL floor {np.percentile(fb,8):.1f} mod {modulation(b,sr):.1f}')
    out[key]={'raw':r,'start':i0/sr,'dur':len(xc)/sr}
json.dump(out,open('/tmp/ose2/voice/raw_align_adria.json','w'),indent=1)
