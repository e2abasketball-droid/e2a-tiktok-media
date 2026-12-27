import numpy as np, soundfile as sf, sys
from scipy.signal import stft
from PIL import Image, ImageDraw
rows=[]
for t in ['02','03']:
    x,sr=sf.read(f'/tmp/ose2/voice/tmp_{t}.wav'); n=int((len(x)-0.9*sr)/3); g=int(0.45*sr)
    segs=[x[:n],x[n+g:2*n+g],x[2*n+2*g:3*n+2*g]]
    for lab,s in zip(['raw lav untouched','raw lav restored','isolated restored (chosen)'],segs):
        f,tt,Z=stft(s,sr,nperseg=1024,noverlap=768); S=20*np.log10(np.abs(Z)+1e-9); S=S[f<=12000]; S=np.clip((S-S.max()+85)/75,0,1)
        im=Image.fromarray((255*S[::-1]).astype(np.uint8)).resize((900,150)); c=Image.new('L',(900,165),255); c.paste(im,(0,15)); ImageDraw.Draw(c).text((3,1),f'{t}: {lab}',fill=0); rows.append(c)
o=Image.new('L',(900,165*len(rows)),255)
for i,r in enumerate(rows): o.paste(r,(0,165*i))
o.save('/tmp/ose2/voice/spec_orig_iso.png')
