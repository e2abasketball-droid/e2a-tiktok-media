#!/usr/bin/env python3
"""V5 contact sheet (brief §13.3). Usage: contact_v5.py MASTER.mp4 OUT.jpg"""
import subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
B = [(0.0, 'Opening 0.0 s'), (2.75, '10,000 likes (hold)'), (4.0, 'Barcelona / Sagrada'), (5.7, 'Replacement shot'), (7.3, 'Real material'), (11.8, 'Training (strength)'),
     (13.3, 'Analysis'), (14.8, '3D'), (18.6, 'Social proof'), (21.0, 'Before (E2A)'), (23.4, 'After (Northgate concept)'), (24.5, 'Player cam'), (25.9, 'Identity'), (26.8, 'Alt identity'), (31.8, 'CTA')]
W, H = 270, 480; cols = 5; rows = (len(B) + cols - 1) // cols
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
sh = Image.new('RGB', (W * cols, (H + 26) * rows), (8, 12, 22)); d = ImageDraw.Draw(sh); tmp = tempfile.mkdtemp()
for i, (t, n) in enumerate(B):
    p = f'{tmp}/{i}.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', sys.argv[1], '-frames:v', '1', '-vf', f'scale={W}:{H}', p], check=True)
    x, y = (i % cols) * W, (i // cols) * (H + 26); sh.paste(Image.open(p), (x, y + 26)); d.text((x + 6, y + 5), f'{t:.2f}s  {n}', fill=(201, 162, 77), font=f)
sh.save(sys.argv[2], quality=88); print('saved')
