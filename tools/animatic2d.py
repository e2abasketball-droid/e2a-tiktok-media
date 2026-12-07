#!/usr/bin/env python3
"""Low-cost 2D top-down animatic of a built play (tracks + ball events) for tactical review before any 3D render.
  python3 tools/animatic2d.py template/tactical/plays/<id>.json out.mp4 [--fps 30] [--slow 1.0]
Offence white/gold, defence navy; ball gold; trails show the last 1.5 s. The camera of the house is yaw 0 (from half
court, basket at the top), so screen x = -court x (repo convention: x < 0 is on the right of the screen)."""
import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

a = sys.argv[1:]
src, out = a[0], a[1]
fps = int(a[a.index('--fps') + 1]) if '--fps' in a else 30
slow = float(a[a.index('--slow') + 1]) if '--slow' in a else 1.0
p = json.load(open(src)); tr = p['tracks']; dur = p['duration']
W, H, S = 720, 760, 44.0                       # px per metre; half court 15 x 14 m + margins
ox, oy = W / 2, 60
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
fbig = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
X = lambda x, y: (ox - x * S, oy + y * S)


def pos(t, tt):
    for u, v in zip(t, t[1:]):
        if u[0] <= tt <= v[0]:
            k = (tt - u[0]) / max(1e-9, v[0] - u[0])
            return u[1] + (v[1] - u[1]) * k, u[2] + (v[2] - u[2]) * k
    return (t[-1][1], t[-1][2]) if tt > t[-1][0] else (t[0][1], t[0][2])


def ball(tt):
    for e in p['ball']:
        if e['type'] == 'hold' and e['from'] <= tt <= e['to']:
            return pos(tr[e['player']], tt), e['player']
        if e['type'] == 'pass' and e['t0'] <= tt <= e['t1']:
            k = (tt - e['t0']) / (e['t1'] - e['t0'])
            a_, b_ = pos(tr[e['from']], e['t0']), pos(tr[e['to']], e['t1'])
            return (a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k), None
        if e['type'] in ('layup', 'shot') and e['t0'] <= tt <= e['t1'] + 0.6:
            k = min(1, (tt - e['t0']) / (e['t1'] - e['t0'])); a_ = pos(tr[e['player']], e['t0'])
            return (a_[0] * (1 - k), a_[1] + (1.575 - a_[1]) * k), None
    return None, None


def court(d):
    d.rectangle([*X(7.5, 0), *X(-7.5, 14)], outline=(200, 200, 200), width=2)
    d.rectangle([*X(2.45, 0), *X(-2.45, 5.8)], outline=(200, 200, 200), width=2)
    c = X(0, 5.8); d.ellipse([c[0] - 1.8 * S, c[1] - 1.8 * S, c[0] + 1.8 * S, c[1] + 1.8 * S], outline=(200, 200, 200), width=2)
    b = X(0, 1.575); r = 6.75 * S
    d.arc([b[0] - r, b[1] - r, b[0] + r, b[1] + r], 12, 168, fill=(200, 200, 200), width=2)
    for sx in (6.6, -6.6):
        d.line([X(sx, 0), X(sx, 2.99)], fill=(200, 200, 200), width=2)
    d.ellipse([b[0] - 10, b[1] - 10, b[0] + 10, b[1] + 10], outline=(255, 120, 60), width=3)


n = int(dur * slow * fps)
cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
marks = sorted(p.get('marks', {}).items(), key=lambda kv: kv[1])
for i in range(n):
    t = i / fps / slow
    im = Image.new('RGB', (W, H), (11, 28, 61)); d = ImageDraw.Draw(im); court(d)
    for pid, t_ in tr.items():
        pts = [X(*pos(t_, max(0, t - k * 0.05))) for k in range(30)]
        d.line(pts, fill=(201, 162, 77) if pid[0] == 'O' else (120, 140, 190), width=2)
    for pid, t_ in tr.items():
        x, y = X(*pos(t_, t)); off = pid[0] == 'O'
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255) if off else (40, 70, 140), outline=(201, 162, 77), width=2)
        d.text((x - 10, y - 9), pid, fill=(11, 28, 61) if off else (255, 255, 255), font=font)
    bp, _ = ball(t)
    if bp:
        x, y = X(*bp); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 150, 40), outline=(0, 0, 0))
    last = [k for k, v in marks if v <= t]
    d.text((12, H - 34), f"t {t:4.2f}s  {last[-1] if last else ''}", fill=(201, 162, 77), font=fbig)
    d.text((12, 10), p['id'], fill=(255, 255, 255), font=font)
    pr.stdin.write(im.tobytes())
pr.stdin.close(); pr.wait()
print('animatic', out, n, 'frames')
