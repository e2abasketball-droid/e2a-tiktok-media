#!/usr/bin/env python3
"""V3 / V4 / V5 visual comparison sheet (rows = versions, columns = the same story beat). Usage: V3 V4 V5 OUT.jpg"""
import subprocess, sys, tempfile, os
from PIL import Image, ImageDraw, ImageFont
BEATS = [('Opening 0.1 s', 0.1, 0.1, 0.1), ('Counter end', 2.7, 2.6, 2.75), ('Barcelona 1922', 4.0, 4.0, 4.0), ('B&W photo -> founders', 5.7, 5.7, 5.7),
         ('Training (strength)', 11.8, 9.5, 11.8), ('Analysis', 13.3, 13.3, 13.3), ('Social proof', 18.6, 18.6, 18.6), ('Before (E2A)', 20.3, 21.0, 21.0),
         ('Club result', 22.5, 24.5, 23.5), ('Players / identity', 25.5, 25.5, 25.8), ('CTA', 31.5, 32.5, 31.8)]
W, H = 216, 384
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
sheet = Image.new('RGB', (90 + W * len(BEATS), 30 + H * 3), (8, 12, 22)); d = ImageDraw.Draw(sheet)
tmp = tempfile.mkdtemp()
for r, (name, f) in enumerate(zip(('V3', 'V4', 'V5'), sys.argv[1:4])):
    d.text((10, 30 + r * H + H // 2), name, fill=(201, 162, 77), font=fnt)
    for c, b in enumerate(BEATS):
        p = f'{tmp}/{r}_{c}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(b[1 + r]), '-i', f, '-frames:v', '1', '-vf', f'scale={W}:{H}', p], check=True)
        sheet.paste(Image.open(p), (90 + c * W, 30 + r * H))
        if r == 0: d.text((95 + c * W, 8), b[0], fill=(255, 255, 255), font=fnt)
        d.text((95 + c * W, 34 + r * H), f'{b[1 + r]:.2f}s', fill=(255, 222, 89), font=fnt)
sheet.save(sys.argv[4], quality=88); print('saved', sys.argv[4])
