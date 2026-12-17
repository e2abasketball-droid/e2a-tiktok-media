#!/usr/bin/env python3
"""E2A 2D overhead tactical reconstruction, VERTICAL (basket at the TOP), 2026-12-08 Triple Screen Zone Overload.

Same idea as overhead2d.py (renders what the ENGINE draws, from scripts/dump-play-frames.mts) but in the portrait
reference orientation: basket at the top, engine +x drawn on the LEFT (orbit yaw 0 convention). Numbered markers with
persistent identities (offence gold 1-5, defence white X1-X5), the single ball, short trails, zone lines through the live
defenders, screen bars while each screen is set, a play clock and an optional phase caption track. E2A palette only.

  python3 -I tools/reference/overhead2d_v.py --play P.json --dump D.json --out clip.mp4 --label "READ 1 - SHOOT" \
      [--screens '[[t0,t1,"O1","X1"],...]'] [--zone '[["X1","X2"],["X4","X5","X3"]]'] [--captions '[[t0,"text"],...]'] [--w 720]
"""
import argparse, json, math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

NAVY, GOLD, WHITE = (11, 28, 61), (201, 162, 77), (255, 255, 255)
FLOOR, LINE, PAINT, RED = (22, 44, 86), (210, 220, 235), (30, 58, 108), (229, 72, 58)
FD = '/usr/share/fonts/opentype/inter/'


def font(sz, bold=True):
    for n in (('Inter-Bold.otf' if bold else 'Inter-Regular.otf'), 'Inter-SemiBold.otf'):
        if os.path.exists(FD + n):
            return ImageFont.truetype(FD + n, sz)
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--label', default=''); ap.add_argument('--screens', default=''); ap.add_argument('--zone', default='')
    ap.add_argument('--captions', default=''); ap.add_argument('--w', type=int, default=720); ap.add_argument('--hold_end', type=float, default=0.8)
    ap.add_argument('--fps', type=int, default=30)
    a = ap.parse_args()
    P = json.load(open(a.play)); D = json.load(open(a.dump))
    step = max(1, round(D['fps'] / a.fps)); F = D['frames'][::step]; fps = D['fps'] / step
    W = a.w; H = W * 5 // 4
    X0, X1, Y0, Y1 = -7.9, 7.9, -0.6, 11.2           # metres shown (x lateral, y from the baseline)
    sc = min(W * 0.94 / (X1 - X0), H * 0.84 / (Y1 - Y0))
    ox, oy = W / 2, H * 0.1
    px = lambda x, y: (ox - x * sc, oy + (y - Y0) * sc)          # engine +x drawn on the LEFT
    f_num, f_lab, f_small = font(int(sc * 0.40)), font(int(H * 0.034)), font(int(H * 0.022), False)
    scr = json.loads(a.screens) if a.screens else []
    zone = json.loads(a.zone) if a.zone else []
    caps = json.loads(a.captions) if a.captions else []
    trail, tmp = {}, tempfile.mkdtemp()
    n = len(F) + int(a.hold_end * fps)
    lw = max(2, int(sc * 0.05))

    def court(d):
        d.rectangle((0, 0, W, H), fill=NAVY)
        a_, b_ = px(7.5, 0), px(-7.5, 11.0)
        d.rectangle((a_[0], a_[1], b_[0], b_[1]), fill=FLOOR, outline=LINE, width=lw)
        a_, b_ = px(2.45, 0), px(-2.45, 5.8)
        d.rectangle((a_[0], a_[1], b_[0], b_[1]), fill=PAINT, outline=LINE, width=lw)
        c = px(0, 5.8); r = 1.8 * sc
        d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), 0, 180, fill=LINE, width=lw)
        bc = px(0, 1.575); R3 = 6.75 * sc
        ang = math.degrees(math.asin(6.6 / 6.75))
        d.arc((bc[0] - R3, bc[1] - R3, bc[0] + R3, bc[1] + R3), 90 - ang, 90 + ang, fill=LINE, width=lw)
        yb = 1.575 + 6.75 * math.cos(math.radians(ang))
        d.line([px(6.6, 0), px(6.6, yb)], fill=LINE, width=lw); d.line([px(-6.6, 0), px(-6.6, yb)], fill=LINE, width=lw)
        d.line([px(0.9, 1.2), px(-0.9, 1.2)], fill=WHITE, width=lw + 1)
        rr = 0.23 * sc; d.ellipse((bc[0] - rr, bc[1] - rr, bc[0] + rr, bc[1] + rr), outline=(255, 140, 60), width=lw)

    for i in range(n):
        fr = F[min(i, len(F) - 1)]; t = fr['t']
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); court(d)
        pos = {k: (v[0], v[1]) for k, v in fr['P'].items()}
        for k, p in pos.items():
            trail.setdefault(k, []).append(p); trail[k] = trail[k][-int(1.4 * fps):]
        for k, tr in trail.items():
            col = GOLD if k[0] == 'O' else (170, 180, 200)
            for j in range(1, len(tr)):
                al = j / len(tr)
                d.line([px(*tr[j - 1]), px(*tr[j])], fill=tuple(int(c * al + FLOOR[ci] * (1 - al)) for ci, c in enumerate(col)), width=max(2, int(sc * 0.06)))
        for ch in zone:
            d.line([px(*pos[k]) for k in ch], fill=(120, 150, 200), width=max(2, int(sc * 0.05)))
        for t0, t1, s, x in scr:                   # screen bar on the screener, perpendicular to screener -> defender
            if t0 <= t <= t1:
                p, q = pos[s], pos[x]; L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
                nx, ny = -(q[1] - p[1]) / L * 0.55, (q[0] - p[0]) / L * 0.55
                cx_, cy_ = p[0] + (q[0] - p[0]) / L * 0.3, p[1] + (q[1] - p[1]) / L * 0.3
                d.line([px(cx_ - nx, cy_ - ny), px(cx_ + nx, cy_ + ny)], fill=GOLD, width=max(4, int(sc * 0.13)))
        rad = 0.36 * sc
        for k, (x, y) in pos.items():
            X, Y = px(x, y)
            d.ellipse((X - rad, Y - rad, X + rad, Y + rad), fill=GOLD if k[0] == 'O' else WHITE, outline=WHITE if k[0] == 'O' else NAVY, width=2)
            txt = k[1] if k[0] == 'O' else 'X' + k[1]
            bb = d.textbbox((0, 0), txt, font=f_num); d.text((X - (bb[2] - bb[0]) / 2 - bb[0], Y - (bb[3] - bb[1]) / 2 - bb[1]), txt, fill=NAVY, font=f_num)
        b = fr.get('B')
        if b:
            X, Y = px(b[0], b[1]); rb = 0.17 * sc * (1 + 0.3 * max(0, (b[2] if len(b) > 2 else 1) - 1.2))
            d.ellipse((X - rb, Y - rb, X + rb, Y + rb), fill=(232, 112, 40), outline=(60, 25, 10), width=2)
        d.text((W * 0.04, H * 0.025), a.label, fill=GOLD, font=f_lab)
        cap = ''
        for t0, c in caps:
            if t >= t0:
                cap = c
        if cap:
            d.text((W * 0.04, H * 0.025 + H * 0.05), cap, fill=WHITE, font=f_small)
        d.text((W * 0.04, H * 0.95), f'play {t:5.2f} s   (E2A reconstruction, engine dump)', fill=(200, 210, 225), font=f_small)
        im.save(f'{tmp}/f{i:05d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{tmp}/f%05d.png', '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', a.out], check=True)
    subprocess.run(['rm', '-rf', tmp])
    print('wrote', a.out, n, 'frames')


main()
