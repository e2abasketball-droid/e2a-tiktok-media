import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/tmp/ose2/scripts')
from vchain import *
import noisereduce as nr
TAKES=['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
RAW={'02_Adria_Basketball_Culture':('Adria1_3',4.746),'03_Marcos_Team_Tours':('Marcos1_3',2.664),'05_Adria_Custom_Program':('Adria2_1',17.384),'07_Adria_Better_Team':('Adria3',2.486),'08_Marcos_Bring_Your_Team':('Marcos2_2',16.910)}
DER={'none':None,'L':(0.4,-6),'M':(0.6,-9),'S':(0.9,-12)}
def load_clean(t):
    x,_=sf.read(f'/tmp/ose2/voice/src/{t}.wav'); return x.mean(1) if x.ndim>1 else x
def load_raw(t):
    r,o=RAW[t]; x,_=sf.read(f'/tmp/ose2/rawwav/{r}.wav'); L=x[:,0]
    n=len(load_clean(t)); a=int(o*SR); seg=L[a:a+n]
    # noise profile: quietest 0.6 s window outside the segment
    w=int(0.6*SR); best=None
    for s in range(0,len(L)-w,int(0.05*SR)):
        if s+w>a-int(0.1*SR) and s<a+n+int(0.1*SR): continue
        v=np.mean(L[s:s+w]**2)
        if best is None or v<best[0]: best=(v,s)
    noise=L[best[1]:best[1]+w] if best else None
    return seg,noise
out={}
os.makedirs('/tmp/ose2/voice/test',exist_ok=True)
# pass 1: dereverb variants, collect LTAS
store={}
for t in TAKES:
    xc=hpf(load_clean(t)); srcs={'clean':xc}
    if t in RAW:
        seg,noise=load_raw(t); seg=hpf(seg)
        dn=nr.reduce_noise(y=seg,sr=SR,y_noise=hpf(noise),stationary=True,prop_decrease=0.8,n_fft=1024,freq_mask_smooth_hz=300,time_mask_smooth_ms=60)
        srcs['raw']=dn; srcs['rawnoNR']=seg
    for sname,x in srcs.items():
        for dname,p in DER.items():
            y=x if p is None else late_reverb_suppress(x,SR,t60=p[0],floor_db=p[1])
            store[(t,sname,dname)]=y
            out[f'{t}|{sname}|{dname}']=metrics(y)
for k,v in out.items(): print(k,v)
import pickle; pickle.dump(store,open('/tmp/ose2/voice/test/store.pkl','wb'))
