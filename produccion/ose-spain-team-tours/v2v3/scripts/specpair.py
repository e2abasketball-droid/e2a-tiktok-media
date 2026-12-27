import numpy as np, soundfile as sf, json, sys
from scipy.signal import stft
from PIL import Image, ImageDraw
pairs=[('02_Adria_Basketball_Culture','Adria1_3',4.746),('03_Marcos_Team_Tours','Marcos1_3',2.664),('05_Adria_Custom_Program','Adria2_1',17.384),('07_Adria_Better_Team','Adria3',2.486),('08_Marcos_Bring_Your_Team','Marcos2_2',16.910)]
def spec(x,sr,W,H):
    f,t,Z=stft(x,sr,nperseg=1024,noverlap=768); S=20*np.log10(np.abs(Z)+1e-9)
    S=S[f<=12000]; S=np.clip((S+100)/80,0,1)
    im=Image.fromarray((255*S[::-1]).astype(np.uint8)).resize((W,H)); return im
rows=[]
for c,r,o in pairs:
    xc,sr=sf.read(f'/tmp/ose2/voice/src/{c}.wav'); xc=xc.mean(1) if xc.ndim>1 else xc
    xr,_=sf.read(f'/tmp/ose2/rawwav/{r}.wav'); L=xr[int(o*sr):int(o*sr)+len(xc),0]
    W=int(len(xc)/sr*160); H=170
    a=spec(xc*1.0,sr,W,H); b=spec(L,sr,W,H)
    im=Image.new('L',(W,2*H+30),255); im.paste(b,(0,15)); im.paste(a,(0,H+30))
    d=ImageDraw.Draw(im); d.text((3,1),f'{c}: RAW {r} L (top) vs CLEAN (bottom), 0-12 kHz',fill=0)
    rows.append(im)
Wm=max(i.width for i in rows); out=Image.new('L',(Wm,sum(i.height for i in rows)),255); y=0
for i in rows: out.paste(i,(0,y)); y+=i.height
out.save('/tmp/ose2/voice/spec_raw_clean.png'); print(out.size)
