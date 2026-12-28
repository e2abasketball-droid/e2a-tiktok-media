#!/usr/bin/env python3
"""V002 Gate A/E documents from the rendered master: Visual References R01-R11 (JPG + PDF: one frame per shot, at the
shot's key moment, with id, time and description) and the cue sheet (Markdown: shot, time, camera, voice, on-screen text).
  python3 _make-pg2-docs.py MASTER.mp4 PLATES-META.json PROPS.json OUTDIR --anton anton.ttf"""
import argparse, json, subprocess, os
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('master'); ap.add_argument('meta'); ap.add_argument('props'); ap.add_argument('out')
ap.add_argument('--anton', default='/tmp/pg/anton.ttf')
a = ap.parse_args()
meta, props = json.load(open(a.meta)), json.load(open(a.props))
os.makedirs(a.out, exist_ok=True)
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
NAVY, GOLD = (11, 28, 61), (201, 162, 77)
shots = meta['map']
tiles = []
for s in shots:
    e0, e1 = s['edit']
    t = round(e0 + 0.6 * (e1 - e0), 2)
    fn = f'/tmp/pg2/ref_{s["id"]}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', a.master, '-frames:v', '1', '-vf', 'scale=360:640', fn], check=True)
    tiles.append((s, t, Image.open(fn).convert('RGB')))
W, H, CAP = 360, 640, 150
cols = 6
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (W + 20) + 20, 120 + rows * (H + CAP + 20)), NAVY)
d = ImageDraw.Draw(sheet)
d.text((20, 25), 'E2A THE ART OF PLAYING POINT GUARD V002  VISUAL REFERENCES R01-R11', font=ImageFont.truetype(a.anton, 56), fill=GOLD)
fs = ImageFont.truetype(MONO, 17)
for i, (s, t, im) in enumerate(tiles):
    x, y = 20 + (i % cols) * (W + 20), 120 + (i // cols) * (H + CAP + 20)
    sheet.paste(im, (x, y))
    d.text((x, y + H + 6), f'{s["id"].upper()}  {s["edit"][0]:.2f}-{s["edit"][1]:.2f} s  (frame @ {t:.2f})', font=fs, fill=GOLD)
    words, line, ly = s['name'].split(' ', 1)[1].split(), '', y + H + 30
    for w in words:
        if d.textlength(line + ' ' + w, font=fs) > W:
            d.text((x, ly), line.strip(), font=fs, fill=(255, 255, 255)); ly += 21; line = ''
        line += ' ' + w
    d.text((x, ly), line.strip(), font=fs, fill=(255, 255, 255))
base = f'{a.out}/E2A_Point_Guard_V002_Visual_References'
sheet.save(base + '.jpg', quality=90)
sheet.save(base + '.pdf', resolution=150)
# cue sheet
subs, titles = props['subsV4'], props['titles']
L = ['# E2A The Art of Playing Point Guard V002: cue sheet (Gate A)', '',
     f'Duration {meta["duration"]:.2f} s, 1080x1920, 30 fps. Cameras: PH = player height 3/4, OV = overhead (engine cameras).', '',
     '| Shot | Edit (s) | Camera / action | Voice | On-screen text |', '|---|---|---|---|---|']
for s in shots:
    e0, e1 = s['edit']
    v = ' '.join(x['text'] for x in subs if e0 - 0.01 <= x['from'] < e1)
    tt = ' / '.join(' '.join(x['lines']) for x in titles if e0 - 0.01 <= x['from'] < e1)
    L.append(f"| {s['id'].upper()} | {e0:.2f}-{e1:.2f} | {s['name'].split(' ', 1)[1]} | {v} | {tt} |")
for c in props.get('chips', []):
    L.append(f"| CTA | {c['from']:.2f}-{c['to']:.2f} | chip | | {c['text']} |")
open(f'{a.out}/E2A_Point_Guard_V002_Cue_Sheet.md', 'w').write('\n'.join(L) + '\n')
print(base + '.jpg', len(tiles))
