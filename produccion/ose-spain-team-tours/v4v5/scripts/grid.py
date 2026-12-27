"""Grid contact sheet: grid.py video out.jpg [step_s] [cols] [thumb_w] — frame time stamped on each tile."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
v, out = sys.argv[1], sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 7; tw = int(sys.argv[5]) if len(sys.argv) > 5 else 216; th = tw * 16 // 9
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
ts = np.arange(step / 2, dur, step); rows = (len(ts) + cols - 1) // cols
S = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0)); d = ImageDraw.Draw(S)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'fps=1/{step},scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)
for i, fr in enumerate(F[:len(ts)]):
    x, y = (i % cols) * tw, (i // cols) * th; S.paste(Image.fromarray(fr), (x, y)); d.text((x + 4, y + th - 14), f'{i * step:.1f}-{(i + 1) * step:.1f}s', fill=(255, 255, 0))
S.save(out, quality=85)
