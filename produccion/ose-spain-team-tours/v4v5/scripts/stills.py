"""stills.py video out.jpg f1 f2 ... -> grid of frames (270x480 each, 6 per row) with frame labels and safe-zone outlines."""
import sys, subprocess
from PIL import Image, ImageDraw
v, out, fr = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
tw, th = 270, 480; cols = 6; rows = (len(fr) + cols - 1) // cols
S = Image.new('RGB', (cols * tw, rows * th))
sel = '+'.join(f'eq(n\\,{f})' for f in fr)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f"select='{sel}',scale={tw}:{th}", '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
n = len(raw) // (tw * th * 3)
for i in range(n):
    im = Image.frombytes('RGB', (tw, th), raw[i * tw * th * 3:(i + 1) * tw * th * 3]); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, tw - 1, 250 * th // 1920], outline=(255, 0, 0)); d.rectangle([0, (1920 - 420) * th // 1920, tw - 1, th - 1], outline=(255, 0, 0))
    d.rectangle([tw - 140 * tw // 1080, 960 * th // 1920, tw - 1, 1500 * th // 1920], outline=(255, 80, 0))
    d.text((4, th - 14), f'f{fr[i]} {fr[i]/30:.2f}s', fill=(255, 255, 0))
    S.paste(im, ((i % cols) * tw, (i // cols) * th))
S.save(out, quality=88)
