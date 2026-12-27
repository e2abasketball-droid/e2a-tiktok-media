import numpy as np, soundfile as sf, json, sys, os
sys.path.insert(0,'/tmp/ose2/scripts')
from vchain import *
import noisereduce as nr
TAKES=['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
B=(0.8,-8,0.9); A=(0.6,-6,0.8)
DERV={'01_Alfred_Hook':B,'02_Adria_Basketball_Culture':B,'03_Marcos_Team_Tours':B,'04_Alfred_Experience':B,'05_Adria_Custom_Program':B,'06_Alfred_Better_Players':B,'07_Adria_Better_Team':B,'08_Marcos_Bring_Your_Team':A}
EQMAXT={'07_Adria_Better_Team':7.0}
NOEXP={'08_Marcos_Bring_Your_Team'}
EQAMT=float(os.environ.get('EQAMT','0.6')); EQMAX=float(os.environ.get('EQMAX','5'))
OUT=os.environ.get('OUT','/tmp/ose2/voice/rest'); os.makedirs(OUT,exist_ok=True)
def load_clean(t):
    x,_=sf.read(f'/tmp/ose2/voice/src/{t}.wav'); return x.mean(1) if x.ndim>1 else x
st1={}
ORDER=os.environ.get('ORDER','post')
for t in TAKES:
    x=hpf(load_clean(t),80); p=DERV[t]
    y=lrs2(x,SR,t60=p[0],floor_db=p[1],over=p[2]) if (p and ORDER=='pre') else x
    st1[t]=y
L={t:ltas(y) for t,y in st1.items()}
M=np.array(list(L.values())); target=np.median(M,0)
target=np.convolve(np.r_[target[0],target,target[-1]],[0.25,0.5,0.25],'valid')
rep={}
for t in TAKES:
    y=st1[t]; cur=L[t]
    y2,g=eq_to(y,cur,cur+EQAMT*(target-cur),maxdb=EQMAXT.get(t,EQMAX))
    y2=norm_lufs(y2,-20)
    y3,red=deess(y2,thr_db=float(os.environ.get('DSTHR','-6')),maxred=5)
    y4,gr=compress(y3,thr_db=float(os.environ.get('CTHR','-21')),ratio=float(os.environ.get('CRAT','1.6')))
    p=DERV[t]
    if ORDER=='post' and p: y4=lrs2(y4,SR,t60=p[0],floor_db=p[1],over=p[2])
    y5=y4 if t in NOEXP else expander(y4,ratio=float(os.environ.get('XRAT','2.0')),maxred=float(os.environ.get('XMAX','9')),rel_db=float(os.environ.get('XREL','24')))
    y6=fades(norm_lufs(y5,-20),0.006,0.060)
    pk=np.abs(y6).max()
    sf.write(f'{OUT}/{t}.wav',y6.astype(np.float32),SR,subtype='FLOAT')
    after=ltas(y6)
    rep[t]=dict(derev=DERV[t],eq_gain_db=[round(v,1) for v in g],deess_max=[round(v,1) for v in red],comp_max=[round(v,1) for v in gr],peak_db=round(20*np.log10(pk),1),
               before=metrics(hpf(load_clean(t))),after=metrics(y6),ltas_dev_before=round(float(np.sqrt(np.mean((cur-target)**2))),2),ltas_dev_after=round(float(np.sqrt(np.mean((after-target)**2))),2))
    print(t,rep[t]['before'],'->',rep[t]['after'],'LTASdev',rep[t]['ltas_dev_before'],'->',rep[t]['ltas_dev_after'],'deess',rep[t]['deess_max'],'comp',rep[t]['comp_max'],'pk',rep[t]['peak_db'])
json.dump(dict(target=[round(v,2) for v in target],bands=list(THIRD),takes=rep),open(f'{OUT}/restoration_report.json','w'),indent=1,default=float)
# spread across takes before/after
B=np.array([ltas(hpf(load_clean(t))) for t in TAKES]); A=np.array([ltas(sf.read(f'{OUT}/{t}.wav')[0]) for t in TAKES])
band=(THIRD>=100)&(THIRD<=10000)
AF=[rep[t]['after'] for t in TAKES]; print('floor spread',np.std([a['floor'] for a in AF]).round(2),'mod spread',np.std([a['mod'] for a in AF]).round(2))
print('LTAS spread (std across takes, mean over 100 Hz-10 kHz): before',round(float(B[:,band].std(0).mean()),2),'dB  after',round(float(A[:,band].std(0).mean()),2),'dB')
