#!/usr/bin/env python3
"""E2A Originals EP02 cover (1080x1920): THE IVERSON CUT over the hero cut-out and an outlined #3 (Philly red on black/red).
  python3 tactical/episodes/ivcut/_make-ivcut-cover.py OUT.jpg   (run from template/; Anton font path via ANTON env)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W, H = 1080, 1920
A = os.environ.get('ANTON', '/mnt/attach/project-files/first-training-australia/build/fonts/anton.ttf'); I = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
RED = (227, 24, 55)
bg = Image.new('RGB', (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    k = y / H; d.line([(0, y), (W, y)], fill=(int(58 * (1 - k) + 5 * k), int(10 * (1 - k) + 5 * k), int(18 * (1 - k) + 7 * k)))
glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse([90, 600, 990, 1500], fill=120); glow = glow.filter(ImageFilter.GaussianBlur(160))
bg = Image.composite(Image.new('RGB', (W, H), RED), bg, glow.point(lambda v: int(v * 0.45)))
f3 = ImageFont.truetype(A, 1250)
m1 = Image.new('L', (W, H), 0); ImageDraw.Draw(m1).text((W / 2, 1250), '3', font=f3, anchor='ms', fill=255, stroke_width=5, stroke_fill=255)
m2 = Image.new('L', (W, H), 0); ImageDraw.Draw(m2).text((W / 2, 1250), '3', font=f3, anchor='ms', fill=255); m2 = m2.filter(ImageFilter.MinFilter(9))
bg = Image.composite(Image.new('RGB', (W, H), RED), bg, ImageChops.subtract(m1, m2).point(lambda v: int(v * 0.75)))
cut = Image.open('public/ivcut/E2A_Iverson_Hero_Cutout.png').convert('RGBA'); h = 1450; w = int(cut.width * h / cut.height); cut = cut.resize((w, h), Image.LANCZOS)
sh = Image.new('RGBA', cut.size, (0, 0, 0, 0)); sh.putalpha(cut.split()[3].point(lambda v: int(v * 0.6))); sh = sh.filter(ImageFilter.GaussianBlur(25))
bg.paste((0, 0, 0), (int(W / 2 - w / 2) + 10, 560), sh); bg.paste(cut, (int(W / 2 - w / 2), 520), cut)
fade = Image.new('L', (W, H), 0); fd = ImageDraw.Draw(fade)
for y in range(1450, H): fd.line([(0, y), (W, y)], fill=int(235 * (y - 1450) / (H - 1450)))
bg = Image.composite(Image.new('RGB', (W, H), (5, 5, 7)), bg, fade); d = ImageDraw.Draw(bg)
ft = ImageFont.truetype(A, 196)
d.text((W / 2, 140), 'E2A ORIGINALS · EP02', font=ImageFont.truetype(I, 38), anchor='mt', fill=(255, 255, 255))
d.text((W / 2, 200), 'THE IVERSON', font=ft, anchor='mt', fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
d.text((W / 2, 410), 'CUT', font=ft, anchor='mt', fill=RED, stroke_width=3, stroke_fill=(0, 0, 0))
d.text((W / 2, 1700), 'THE ANSWER', font=ImageFont.truetype(I, 54), anchor='mm', fill=(255, 255, 255))
logo = Image.open('public/brand/e2a-logo-2026.png').convert('RGBA'); lh = 120; logo = logo.resize((int(logo.width * lh / logo.height), lh))
bg.paste(logo, (int(W / 2 - logo.width / 2), 1765), logo)
bg.save(sys.argv[1], quality=92)
