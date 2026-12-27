import numpy as np, soundfile as sf, json, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'/tmp/ose2/scripts')
from vrestore import hpf
A=json.load(open('/tmp/ose2/voice/raw_align.json'))
def env(x,sr,hop=480):
    n=len(x)//hop; e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12); return np.maximum(20*np.log10(e),-60)
rows=[]
W=1400; H=140
img=Image.new('RGB',(W,H*len(A)),'white'); d=ImageDraw.Draw(img)
for k,(c,v) in enumerate(A.items()):
    xc,sr=sf.read(f'/tmp/ose2/voice/src/{c}.wav'); xc=xc.mean(1) if xc.ndim>1 else xc
    xr,_=sf.read(f'/tmp/ose2/rawwav/{v["raw"]}.wav'); L=xr[:,0]
    er=env(hpf(L,sr),sr); ec=env(hpf(xc,sr),sr)
    T=len(er); sx=W/T; y0=k*H
    def pts(e,off):
        return [((i+off)*sx, y0+H-10-(v2+60)/60*(H-30)) for i,v2 in enumerate(e)]
    d.line(pts(er,0),fill=(200,0,0),width=1)
    d.line(pts(ec,int(v['start']*100)),fill=(0,0,200),width=1)
    d.text((5,y0+3),f'{c} red=raw {v["raw"]} blue=clean @ {v["start"]:.2f}s  (1 s = {100*sx:.0f}px)',fill='black')
    for s in range(0,int(T/100)+1): d.line([(s*100*sx,y0+H-8),(s*100*sx,y0+H)],fill='black')
img.save('/tmp/ose2/voice/env_raw_clean.png')
