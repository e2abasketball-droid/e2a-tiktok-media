import glob, os, sys
from PIL import Image, ImageDraw
clips=sys.argv[1].split(','); out=sys.argv[2]; maxn=16
rows=[]
for c in clips:
    fs=sorted(glob.glob(f'/tmp/ose2/thumbs/{c}/*.jpg'))
    if not fs: continue
    dur=len(fs)/2; step=max(1,int(round(len(fs)/maxn)))
    sel=fs[::step][:maxn]
    W=110; H=196
    r=Image.new('RGB',(90+W*len(sel),H+14),(20,20,20)); d=ImageDraw.Draw(r)
    d.text((3,3),c.replace('G_DSCF','G').replace('P_DSCF','P'),fill=(255,255,0)); d.text((3,18),f'{dur:.0f}s',fill=(255,255,255)); d.text((3,33),f'step {step/2:.1f}s',fill=(180,180,180))
    for k,f in enumerate(sel):
        im=Image.open(f).resize((W,H)); r.paste(im,(90+k*W,14)); d.text((92+k*W,1),f'{(fs.index(f))/2:.1f}',fill=(0,255,255))
    rows.append(r)
Wm=max(x.width for x in rows); o=Image.new('RGB',(Wm,sum(x.height for x in rows)),(0,0,0)); y=0
for x in rows: o.paste(x,(0,y)); y+=x.height
o.save(out,quality=80); print(out,o.size)
