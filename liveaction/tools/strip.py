# strip.py CLIP t0 t1 N [crop x,y,w,h as fractions of the upright frame] [tileW] -> tiled frames from the ORIGINAL file with timestamps
import sys,subprocess,os
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
clip,t0,t1,N=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])
crop=[float(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 and sys.argv[5]!='-' else None
TW=int(sys.argv[6]) if len(sys.argv)>6 else 180
out=sys.argv[7] if len(sys.argv)>7 else f'/home/user/ibprod/05_CONFIRMED_MAKES/proofs/{os.path.basename(clip)[:-4]}_{t0:.2f}-{t1:.2f}.jpg'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
ims=[]
for k in range(N):
    t=t0+(t1-t0)*k/max(N-1,1)
    vf='scale=iw/2:ih/2' if True else ''
    if crop:
        vf=f"crop=iw*{crop[2]}:ih*{crop[3]}:iw*{crop[0]}:ih*{crop[1]}"
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',clip,'-frames:v','1','-vf',vf,'-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    try: im=Image.open(BytesIO(p))
    except Exception: continue
    r=TW/im.width; im=im.resize((TW,int(im.height*r)))
    d=ImageDraw.Draw(im); d.rectangle([0,0,62,18],fill='black'); d.text((2,1),f'{t:.2f}',fill='yellow',font=font); ims.append(im)
cols=min(N,8); rows=(N+cols-1)//cols; H=ims[0].height
sheet=Image.new('RGB',(TW*cols,H*rows))
for i,im in enumerate(ims): sheet.paste(im,((i%cols)*TW,(i//cols)*H))
sheet.save(out,quality=88); print(out)
