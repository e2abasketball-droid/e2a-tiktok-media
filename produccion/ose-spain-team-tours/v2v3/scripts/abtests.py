import numpy as np, soundfile as sf, sys, os, json
sys.path.insert(0,'/tmp/ose2/scripts')
from vchain import *
import noisereduce as nr
OUT='/tmp/ose2/out/tests/audio'; os.makedirs(OUT,exist_ok=True)
TAKES=['01_Alfred_Hook','02_Adria_Basketball_Culture','03_Marcos_Team_Tours','04_Alfred_Experience','05_Adria_Custom_Program','06_Alfred_Better_Players','07_Adria_Better_Team','08_Marcos_Bring_Your_Team']
def lc(t):
    x,_=sf.read(f'/tmp/ose2/voice/src/{t}.wav'); return x.mean(1) if x.ndim>1 else x
gap=np.zeros(int(0.45*SR))
# 1) sequence V001-style (HPF75 + fades, each normalised to -20 LUFS like a careful V001) vs restored
A=[];B=[]
for t in TAKES:
    a=fades(norm_lufs(hpf(lc(t),75),-20),0.008,0.035); b,_=sf.read(f'/tmp/ose2/voice/rest/{t}.wav')
    A+= [a,gap]; B+=[b,gap]
A=np.concatenate(A); B=np.concatenate(B)
sf.write(f'{OUT}/AB1_V001_style_8_takes.flac',(A*10**(-3/20)).astype(np.float32),SR,subtype='PCM_24')
sf.write(f'{OUT}/AB1_restored_8_takes.flac',(B*10**(-3/20)).astype(np.float32),SR,subtype='PCM_24')
# 1b) the actual V001 voice stem (as delivered)
v,_=sf.read('/tmp/ose/audio/A/voice_all.wav'); sf.write(f'{OUT}/AB0_V001_delivered_voice_stem.flac',v.astype(np.float32),SR,subtype='PCM_24')
# 2) dereverb intensity tests on Alfred 01 (the most reverberant take)
x=hpf(lc('01_Alfred_Hook'),80); seq=[]
for name,c in [('none',None),('light',dict(t60=0.6,floor_db=-6,over=0.8)),('medium_CHOSEN',dict(t60=0.8,floor_db=-8,over=0.9)),('strong',dict(t60=1.0,floor_db=-10,over=1.0)),('old_unprotected_strong',None)]:
    if name=='old_unprotected_strong':
        from vrestore import late_reverb_suppress; y=late_reverb_suppress(x,SR,t60=0.9,floor_db=-12)
    else: y=x if c is None else lrs2(x,**c)
    sf.write(f'{OUT}/DEREV_01_Alfred_{name}.flac',norm_lufs(y,-20).astype(np.float32),SR,subtype='PCM_24')
# 3) originals (camera lav) restored vs isolated restored for Adria/Marcos takes
RAW={'02_Adria_Basketball_Culture':('Adria1_3',4.746),'03_Marcos_Team_Tours':('Marcos1_3',2.664),'05_Adria_Custom_Program':('Adria2_1',17.384),'07_Adria_Better_Team':('Adria3',2.486),'08_Marcos_Bring_Your_Team':('Marcos2_2',16.910)}
for t,(r,o) in RAW.items():
    xr,_=sf.read(f'/tmp/ose2/rawwav/{r}.wav'); L=xr[:,0]; n=len(lc(t)); a=int(o*SR)
    seg=hpf(L[a:a+n],80)
    # noise from quietest 0.6 s outside the phrase
    w=int(0.6*SR); cands=[s for s in range(0,len(L)-w,int(0.05*SR)) if s+w<a-int(0.1*SR) or s>a+n+int(0.1*SR)]
    s0=min(cands,key=lambda s: np.mean(L[s:s+w]**2)); noise=hpf(L[s0:s0+w],80)
    raw_untouched=fades(norm_lufs(seg,-20),0.008,0.04)
    dn=nr.reduce_noise(y=seg,sr=SR,y_noise=noise,stationary=True,prop_decrease=0.75,n_fft=1024,freq_mask_smooth_hz=300,time_mask_smooth_ms=60)
    dn=norm_lufs(dn,-20); dn,_=compress(dn,-21,1.6); dn,_=deess(dn,-6,5); dn=lrs2(dn,SR,t60=0.8,floor_db=-8,over=0.9); dn=fades(norm_lufs(dn,-20),0.008,0.04)
    iso,_=sf.read(f'/tmp/ose2/voice/rest/{t}.wav')
    seq=np.concatenate([raw_untouched,gap,dn,gap,iso])
    sf.write(f'{OUT}/ORIG_vs_ISO_{t[:2]}_rawlav_then_rawrestored_then_isolatedrestored.flac',(seq*10**(-3/20)).astype(np.float32),SR,subtype='PCM_24')
    print(t,'raw restored',metrics(dn),'iso restored',metrics(iso))
