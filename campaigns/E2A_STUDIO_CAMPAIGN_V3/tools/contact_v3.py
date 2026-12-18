#!/usr/bin/env python3
"""Contact sheet per V3 master: one frame per edit segment (mid-point) + end card, labelled with timeline timecode, source file and source in-point."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.environ.get('D', '/tmp/v3/deliv'); os.makedirs(f'{D}/05_CONTACT_SHEETS', exist_ok=True)
N = {'A': 'A_Make_Them_Stop', 'B': 'B_70000_Reasons', 'C': 'C_Built_Different'}
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
for x, n in N.items():
    p = json.load(open(f'{V}/12_REMOTION_COMPOSITIONS/{x}_V3_COMMERCIAL_props.json'))
    m = f'{D}/01_MASTERS/E2A_Studio_{n}_V3_MASTER.mp4'
    items = [(s['from'] + (s['to'] - s['from']) / 2, s) for s in p['segs']]
    c = p['cta']; items.append((c['to'] - 0.5, {'kind': 'endcard', 'src': 'E2A end card (DM CONTENT)'}))
    W, H = 270, 480; cols = 6; rows = -(-len(items) // cols)
    S = Image.new('RGB', (cols * W, rows * (H + 64)), (12, 14, 20)); dr = ImageDraw.Draw(S)
    f1 = ImageFont.truetype(F, 15); f2 = ImageFont.truetype(F, 12)
    for i, (t, s) in enumerate(items):
        tmp = f'/tmp/v3/cs_{x}_{i}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', m, '-frames:v', '1', '-vf', f'scale={W}:{H}', tmp], check=True)
        X, Y = (i % cols) * W, (i // cols) * (H + 64); S.paste(Image.open(tmp), (X, Y)); os.remove(tmp)
        tc = f"{int(t // 60):02d}:{t % 60:05.2f}"
        lab = s['kind'] + (' · ' + s['label'] if s.get('label') else '') + (' · ' + s['brand']['name'] if s.get('brand') else '')
        src = os.path.basename(s.get('src', '-')) + (f" @ {s['at']}s" if 'at' in s else '')
        dr.text((X + 6, Y + H + 4), f"{tc}  {lab}", fill=(240, 220, 160), font=f1)
        dr.text((X + 6, Y + H + 26), src[:40], fill=(200, 200, 200), font=f2)
        dr.text((X + 6, Y + H + 42), f"seg {s.get('from', t):.2f}-{s.get('to', t):.2f}s", fill=(150, 150, 150), font=f2)
    S.save(f'{D}/05_CONTACT_SHEETS/E2A_Studio_{n}_V3_contact_sheet.jpg', quality=88); print('sheet', x, len(items))
