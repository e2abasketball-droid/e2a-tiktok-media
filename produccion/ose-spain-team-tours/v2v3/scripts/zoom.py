import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
# usage: zoom.py out.jpg clip:t0:t1:step ...
out=sys.argv[1]; rows=[]
for spec in sys.argv[2:]:
    c,t0,t1,st=spec.split(':'); t0,t1,st=float(t0),float(t1),float(st)
    ts=np.arange(t0,t1+1e-6,st); ims=[]
    for t in ts:
        raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f'/tmp/ose2/proxy/{c}.mp4','-frames:v','1','-vf','scale=108:192','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        if len(raw)==108*192*3: ims.append((t,Image.frombytes('RGB',(108,192),raw)))
    r=Image.new('RGB',(70+108*len(ims),206),(15,15,15)); d=ImageDraw.Draw(r); d.text((2,2),c.replace('G_DSCF','G').replace('FM_DSCF','FM'),fill=(255,255,0))
    for k,(t,im) in enumerate(ims): r.paste(im,(70+108*k,14)); d.text((72+108*k,1),f'{t:.2f}',fill=(0,255,255))
    rows.append(r)
W=max(x.width for x in rows); o=Image.new('RGB',(W,sum(x.height for x in rows))); y=0
for x in rows: o.paste(x,(0,y)); y+=x.height
o.save(out,quality=82)
