"""E2A Graphics Engine V2 / QC: the moments of the findings as pictures (<out>/qc.jpg of run.py): frames of the video, simple figures
where there is no video. The players a finding names are framed."""
import json
import os
import re
import subprocess
import tempfile
import textwrap

from PIL import Image, ImageDraw, ImageFont
from piece import node
from previs import FONT, draw

W, CAP = 333, 150
INK = {'FAIL': (255, 255, 255), 'WARN': (201, 162, 77)}


def moments(piece, F, most=12):
    """FAIL first; findings of the same moment share a picture"""
    M = []
    for f in F:
        if f['level'] == 'INFO' or 't' not in f:
            continue
        s, c = piece.shot_at(f['t'] + 1e-3)
        if s.still:
            continue
        m = next((m for m in M if m['shot'] is s and abs(m['t'] - f['t']) < 0.2), None)
        if m:
            m['F'].append(f)
        elif len(M) < most:
            M.append({'t': f['t'], 'shot': s, 'c': min(c, s.seconds - 1e-3), 'F': [f]})
    return sorted(M, key=lambda m: m['t'])


def still(video, t, H):
    f = tempfile.NamedTemporaryFile(suffix='.png', delete=False).name
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', f'scale={W - 4}:{H}', f], stdin=subprocess.DEVNULL)
        return Image.open(f).convert('RGB') if os.path.getsize(f) else None
    finally:
        os.unlink(f)


def sheet(piece, F, out, video=None, most=12):
    M = moments(piece, F, most)
    if not M:
        return None
    H = round((W - 4) / piece.geo[M[0]['shot'].i]['aspect'])
    f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    try:
        node('previs', piece.path, f, '--at', ','.join(f"{m['shot'].i}:{m['c']:.4f}" for m in M))
        figures = json.load(open(f))
    finally:
        os.unlink(f)
    cols = min(6, len(M))
    S = Image.new('RGB', (W * cols, (H + CAP) * ((len(M) + cols - 1) // cols)), (8, 16, 34))
    d, ft = ImageDraw.Draw(S), ImageFont.truetype(FONT, 12)
    for k, (m, fig) in enumerate(zip(M, figures)):
        x, y = (k % cols) * W, (k // cols) * (H + CAP)
        im = still(video, m['t'], H) if video else None
        S.paste(im or draw(fig, W - 4, H, label=False), (x, y))
        g = min(piece.geo[m['shot'].i]['frames'], key=lambda q: abs(q['c'] - m['c']))
        for i in sorted({i for q in m['F'] for i in re.findall(r'\b[OX][1-5]\b', q['text'])}):
            b = g['players'].get(i)
            if b and b[2] > 0 and b[0] < 1 and b[3] > 0 and b[1] < 1:
                x0, y0, x1, y1 = [min(max(v, 0.004), 0.996) for v in b]
                d.rectangle([x + x0 * (W - 4), y + y0 * H, x + x1 * (W - 4), y + y1 * H], outline=(201, 162, 77), width=2)
                if im:                          # figures carry their names already
                    d.text((x + x0 * (W - 4) + 3, y + y0 * H + 1), i, font=ft, fill=(255, 255, 255), stroke_width=2, stroke_fill=(8, 16, 34))
        yy = y + H + 4
        d.text((x + 4, yy), f"{m['t']:.2f} s, shot {m['shot'].i + 1}, play {fig['t']:.2f}", font=ft, fill=(170, 185, 215))
        L = [(q['level'], ln) for q in m['F'] for ln in textwrap.wrap(f"{q['level']} {q['cat']}: {q['text']}", 46)]
        for n, (lv, ln) in enumerate(L[:8]):
            d.text((x + 4, yy + 16 + 15 * n), ln if n < 7 or len(L) == 8 else f'... {len(L) - 7} more lines in qc.md', font=ft, fill=INK[lv])
    S.save(out, quality=88)
    return out
