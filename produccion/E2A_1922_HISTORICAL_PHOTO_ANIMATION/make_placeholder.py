"""Neutral TEST placeholder (NOT historical) used only to exercise the pipeline before the real photo arrives."""
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
w, h = 1200, 820
rng = np.random.default_rng(1)
a = np.tile(np.linspace(150, 110, h)[:, None], (1, w)) + rng.normal(0, 6, (h, w))
im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "L")
d = ImageDraw.Draw(im)
d.rectangle([0, 0, w, 300], fill=185)                      # "sky"
for x in range(0, w, 30):
    d.ellipse([x, 300, x + 22, 340], fill=70)              # "crowd" row
d.line([(950, 180), (950, 640)], fill=30, width=10)        # pole
d.rectangle([880, 150, 1020, 230], outline=20, width=6)    # board
for i, x in enumerate([200, 380, 560, 700]):
    d.ellipse([x, 420, x + 40, 465], fill=40); d.rectangle([x - 5, 465, x + 45, 600], fill=55)
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 40)
d.text((40, 740), "TEST PLACEHOLDER - NOT A HISTORICAL IMAGE", fill=245, font=f)
im.save(sys.argv[1])
