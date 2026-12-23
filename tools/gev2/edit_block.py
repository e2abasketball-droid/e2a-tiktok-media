#!/usr/bin/env python3
"""E2A Graphics Engine V2: blocking sheet of an edit. Cameras, bodies, ball, World Type and safe area in two seconds, without a render and without the lock.

  python3 tools/gev2/edit_block.py edit.json sheet.png [--every 15 | --frames 0,45,90] [--cols 8]
Players are boxes with their id (navy = O, white = X), the word of World Type is its real outline box, the dashed frame is the free area for text. Every layer of the
edit is also built once in every frame: names, events and numbers that do not exist are listed and the exit code is 1.
"""
import json, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]


def block(edit, frames=''):
    r = subprocess.run(['node', 'scripts/gev2-block.mjs', str(Path(edit).resolve()), frames], cwd=R / 'template', capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-3000:] or 'gev2-block failed')
    return json.loads(r.stdout)


def draw(D, out, cols=8, k=0.5):
    from PIL import Image, ImageDraw, ImageFont
    W, H, F = D['W'], D['H'], D['frames']
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22) if Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf').exists() else ImageFont.load_default()
    cw, ch, cols = int(W * k), int(H * k), min(cols, len(F))
    S = Image.new('RGB', (cols * (cw + 6), -(-len(F) // cols) * (ch + 6)), '#081126')
    ok = lambda *p: all(q[2] and abs(q[0]) < 6000 and abs(q[1]) < 6000 for q in p)
    xy = lambda p: (p[0], p[1])
    for n, o in enumerate(F):
        im = Image.new('RGB', (int(W), int(H)), '#0B1C3D' if o.get('still') == 'navy' else '#B98A4A')
        d = ImageDraw.Draw(im)
        if o.get('still') != 'navy':
            for a, b in o['lines']:
                if ok(a, b):
                    d.line([*xy(a), *xy(b)], fill='#F4E6D0', width=2)
            for w in o['words']:
                if ok(*w['q']):
                    d.polygon([xy(p) for p in w['q']], fill='#F3EBDB', outline='#C9A24D')
                    d.text((w['q'][3][0] + 8, w['q'][3][1] + 4), f"{w['text'].upper()}  {w['h']:.2f} m", font=font, fill='#0B1C3D')
            if ok(*o['board']):
                d.line([xy(p) for p in o['board'] + o['board'][:1]], fill='#FFFFFF', width=3)
            x, y, _ = o['rim']
            d.ellipse([x - 13, y - 5, x + 13, y + 5], outline='#E5383B', width=3)
            for p in sorted(o['players'], key=lambda p: p['foot'][1]):
                if not ok(p['foot'], p['head']):
                    continue
                w, home = max(4, abs(p['foot'][1] - p['head'][1]) * 0.15), p['id'][0] == 'O'
                d.rounded_rectangle([p['head'][0] - w, p['head'][1], p['head'][0] + w, max(p['head'][1] + 2, p['foot'][1])], radius=w * 0.6, fill='#0B1C3D' if home else '#EDEDED', outline='#C9A24D' if home else '#8899AA', width=2)
                d.text((p['head'][0] - 13, (p['head'][1] + p['foot'][1]) / 2 - 10), p['id'], font=font, fill='#FFFFFF' if home else '#0B1C3D')
            x, y, _ = o['ball']
            r = max(4, o['ballSize'])
            d.ellipse([x - r, y - r, x + r, y + r], fill='#E0601E', outline='#331100', width=2)
        s = D['safe']
        d.rectangle([s['x0'], s['y0'], s['x1'], s['y1']], outline='#FFFFFF')
        d.text((8, 6), f"f{o['f']}  {o['f'] / D['fps']:.2f} s  shot {o['shot']}  play {o['play']:.2f}" + (f"  {o['trans']}" if o.get('trans') else ''), font=font, fill='#0B1C3D' if o.get('still') != 'navy' else '#FFFFFF')
        d.text((8, H - 34), ' + '.join(o['layers']), font=font, fill='#0B1C3D' if o.get('still') != 'navy' else '#EBCB83')
        S.paste(im.resize((cw, ch), Image.LANCZOS), ((n % cols) * (cw + 6), (n // cols) * (ch + 6)))
    S.save(out)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    opt = lambda n, d: a[a.index(n) + 1] if n in a else d
    frames = opt('--frames', '')
    if not frames:
        frames = ','.join(map(str, range(0, block(a[0], '0')['total'], int(opt('--every', 15)))))
    D = block(a[0], frames)
    draw(D, a[1], int(opt('--cols', 8)))
    for p in D['problems']:
        print(f"PROBLEM {p['layer']}, {p['frames']} frames from {p['frame']}: {p['error']}")
    print(f"{a[1]}: {D['total']} frames, {D['seconds']:.2f} s, {len(D['frames'])} shown, {len(D['problems'])} problems")
    sys.exit(1 if D['problems'] else 0)
