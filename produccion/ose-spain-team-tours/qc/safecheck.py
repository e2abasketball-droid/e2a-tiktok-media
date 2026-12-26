"""QC3: caption/title boxes vs Instagram/TikTok safe zones, measured on the final master (difference vs the clean graded picture)."""
import json, subprocess, numpy as np
from PIL import Image, ImageDraw
M = '/tmp/ose/final/E2A_X_OSE_Spain_Team_Tours_V001_Master.mp4'; P = '/tmp/ose/pic/pic_hookA.mp4'
cues = json.load(open('/tmp/ose/rm/public/cues.json'))['cues']
def fr(path, t):
    raw = subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.4f}','-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(1920,1080,3)
TOP, BOT, RIGHT, RIGHT_FROM = 250, 1920 - 420, 1080 - 140, 960
rows = []; cells = []
for c in cues:
    if c['kind'] == 'caption':
        last = max(w['end'] for l in c['lines'] for w in (l['words'] + (l['tail']['words'] if l.get('tail') else [])))
        t = min(c['end'] - (0.27 if c['exit'] == 'fade' else 0.08), last + 0.40)
    elif c['kind'] == 'title': t = c['exit_t'] - 0.1
    else: t = c['end'] - 0.15
    a = fr(M, t).astype(np.int16); b = fr(P, t).astype(np.int16)
    lum_a = a.mean(2); diff = np.abs(a - b).max(2)
    mask = (diff > 60) & ((lum_a > 170) | ((a[..., 0] > 180) & (a[..., 2] < 120)))   # white or orange text added on top
    if c['kind'] == 'end': mask[:, :] = mask  # end card: whole composition
    ys, xs = np.where(mask)
    if len(ys) < 50: rows.append((c['id'], t, 'NO TEXT FOUND')); continue
    y0, y1 = np.percentile(ys, [0.2, 99.8]).astype(int); x0, x1 = np.percentile(xs, [0.2, 99.8]).astype(int)
    viol = []
    if y0 < TOP: viol.append(f'top {y0}<{TOP}')
    if y1 > BOT: viol.append(f'bottom {y1}>{BOT}')
    if x1 > RIGHT and y1 > RIGHT_FROM: viol.append(f'right {x1}>{RIGHT} below {RIGHT_FROM}')
    if x0 < 40: viol.append(f'left {x0}<40')
    rows.append((c['id'], round(t, 2), f'box x{x0}-{x1} y{y0}-{y1}', 'OK' if not viol else 'VIOLATION ' + '; '.join(viol)))
    im = Image.fromarray(fr(M, t)).resize((270, 480)); d = ImageDraw.Draw(im)
    s = 0.25; d.rectangle([0, 0, 270, TOP * s], outline=(255, 0, 0)); d.rectangle([0, BOT * s, 270, 480], outline=(255, 0, 0)); d.rectangle([RIGHT * s, RIGHT_FROM * s, 270, BOT * s], outline=(255, 0, 0))
    d.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], outline=(0, 255, 0)); d.text((3, 466), f"{c['id']} {t:.2f}", fill=(255, 255, 0))
    cells.append(im)
for r in rows: print(*r)
cols = 9; sheet = Image.new('RGB', (270 * cols, 480 * ((len(cells) + cols - 1) // cols)))
for i, im in enumerate(cells): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
sheet.save('/tmp/ose/work/QC3_safezones.jpg', quality=85)
