"""contact sheet: rows = clips, frames every STEP s. usage: sheet.py out.jpg step thumbw path1[:a-b] path2 ..."""
import sys, subprocess, numpy as np, json
from PIL import Image, ImageDraw, ImageFont
out, step, tw = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
th = int(tw*16/9); font = ImageFont.load_default()
rows = []
for spec in sys.argv[4:]:
    p, rng = (spec.split(':') + [None])[:2]
    dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
    a, b = (map(float, rng.split('-')) if rng else (0, dur))
    ts = np.arange(a, min(b, dur-0.05), step)
    ims = []
    for t in ts:
        r = subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',p,'-frames:v','1','-vf',f'scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        if len(r) == tw*th*3: ims.append((t, Image.frombytes('RGB', (tw, th), r)))
    rows.append((p.split('/')[-1], ims))
W = 110 + tw*max(len(r[1]) for r in rows); H = (th+14)*len(rows)
S = Image.new('RGB', (W, H), (16, 16, 16)); d = ImageDraw.Draw(S)
for i, (nm, ims) in enumerate(rows):
    y = i*(th+14); d.text((4, y+4), nm[:16], fill=(255, 230, 80), font=font)
    for j, (t, im) in enumerate(ims):
        S.paste(im, (110+j*tw, y+14)); d.text((110+j*tw+2, y+2), '%.1f' % t, fill=(120, 220, 255), font=font)
S.save(out, quality=85)
