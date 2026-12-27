import numpy as np, soundfile as sf, sys
from PIL import Image, ImageDraw
paths=sys.argv[2:]; out=sys.argv[1]
rows=[]
for p in paths:
    x,sr=sf.read(p); x=x.mean(1) if x.ndim>1 else x
    N=1024; hop=int(sr*0.004)
    fr=np.lib.stride_tricks.sliding_window_view(x,N)[::hop]*np.hanning(N)
    F=20*np.log10(np.abs(np.fft.rfft(fr,axis=1))+1e-7); fq=np.fft.rfftfreq(N,1/sr)
    ys=np.geomspace(60,16000,220); idx=np.searchsorted(fq,ys)
    img=F[:,idx].T[::-1]; top=np.percentile(img,99.5); img=np.clip((img-(top-70))/70,0,1)
    im=Image.fromarray((img*255).astype(np.uint8)).convert('L')
    im=im.resize((int(len(x)/sr*300),220))
    rows.append((im,p.split('/')[-1][:30]))
W=max(r[0].width for r in rows)+10; H=sum(r[0].height+16 for r in rows)
c=Image.new('L',(W,H),0); d=ImageDraw.Draw(c); y=0
for im,name in rows:
    d.text((2,y),name,fill=255); c.paste(im,(0,y+14)); 
    for t in range(0,im.width,300): d.line([(t,y+14),(t,y+18)],fill=255)
    y+=im.height+16
c.save(out)
