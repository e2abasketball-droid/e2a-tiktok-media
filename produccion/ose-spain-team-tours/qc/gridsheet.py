import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
src = sys.argv[1]; out = sys.argv[2]; times = [float(t) for t in sys.argv[3].split(',')]
W, H = 360, 640
cells = []
for t in times:
    raw = subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',src,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    im = Image.fromarray(np.frombuffer(raw,np.uint8).reshape(H,W,3).copy())
    d = ImageDraw.Draw(im)
    for y in range(0,1920,100):
        yy = y*H/1920; d.line([(0,yy),(W,yy)], fill=(0,255,255) if y%500==0 else (0,120,120), width=1)
        if y%200==0: d.text((2,yy+1), str(y), fill=(255,255,0))
    for x in range(0,1080,100):
        xx = x*W/1080; d.line([(xx,0),(xx,H)], fill=(0,120,120), width=1)
        if x%200==0: d.text((xx+1,2), str(x), fill=(255,255,0))
    d.text((4,H-14), f'{t:.2f}', fill=(255,255,0))
    cells.append(im)
sheet = Image.new('RGB',(W*len(cells),H))
for i,c in enumerate(cells): sheet.paste(c,(i*W,0))
sheet.save(out, quality=88)
