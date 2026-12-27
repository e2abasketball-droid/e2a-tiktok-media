import numpy as np, soundfile as sf, sys
from scipy.signal import stft
from PIL import Image, ImageDraw
takes=sys.argv[1].split(','); out=sys.argv[2]
def spec(x,sr,W,H):
    f,t,Z=stft(x,sr,nperseg=1024,noverlap=768); S=20*np.log10(np.abs(Z)+1e-9)
    S=S[f<=14000]; S=np.clip((S-S.max()+90)/80,0,1)
    return Image.fromarray((255*S[::-1]).astype(np.uint8)).resize((W,H))
rows=[]
for t in takes:
    a,sr=sf.read(f'/tmp/ose2/voice/src/{t}.wav'); a=a.mean(1) if a.ndim>1 else a
    b,_=sf.read(f'/tmp/ose2/voice/rest/{t}.wav')
    W=int(len(a)/sr*200); H=200
    im=Image.new('L',(W,2*H+30),255); im.paste(spec(a,sr,W,H),(0,15)); im.paste(spec(b,sr,W,H),(0,H+30))
    ImageDraw.Draw(im).text((3,1),f'{t}: V001 source (top) vs restored (bottom), 0-14 kHz',fill=0); rows.append(im)
Wm=max(i.width for i in rows); o=Image.new('L',(Wm,sum(i.height for i in rows)),255); y=0
for i in rows: o.paste(i,(0,y)); y+=i.height
o.save(out)
