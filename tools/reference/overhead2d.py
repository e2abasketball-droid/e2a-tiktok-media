#!/usr/bin/env python3
"""E2A 2D overhead tactical reconstruction (2026-12-05, Off-Ball Screen to Seal; STAGE 2 of the premium workflow).

Renders what the ENGINE draws (dump from template/scripts/dump-play-frames.mts) as a clean top-down half court in the
reference orientation (basket on the RIGHT, +v side at the TOP): numbered markers for all ten players with persistent
identities, the single ball, short movement trails, the defensive assignment lines (they follow `assign` changes, the
identity never changes), the screen line while it is set, and a caption with the play clock and the reference clock.
E2A palette (navy / gold / white). No third-party material.

  python3 -I tools/reference/overhead2d.py --play P.json --dump D.json --out clip.mp4 --label "OPTION 1 - SWITCH" \
      [--assign '[[0,{"X1":"O1",...}],[7.6,{"X3":"O4","X4":"O3"}]]'] [--screen '[t0,t1,u,v,ang_deg_uv]' or a list] [--zone '[["X2","X1","X3"],["X4","X5"]]'] [--w 1280]
"""
import argparse, json, math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

NAVY, GOLD, DGOLD, WHITE = (11, 28, 61), (201, 162, 77), (169, 132, 47), (255, 255, 255)
FLOOR, LINE, PAINT = (22, 44, 86), (210, 220, 235), (30, 58, 108)
FD = '/usr/share/fonts/opentype/inter/'


def font(sz, bold=True):
    for n in (('Inter-Bold.otf' if bold else 'Inter-Regular.otf'), 'Inter-SemiBold.otf'):
        if os.path.exists(FD + n):
            return ImageFont.truetype(FD + n, sz)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--label', default=''); ap.add_argument('--sub', default=''); ap.add_argument('--assign', default='')
    ap.add_argument('--screen', default=''); ap.add_argument('--zone', default='', help='json list of defender chains, e.g. [["X2","X1","X3"],["X4","X5"]]: zone lines instead of man assignments'); ap.add_argument('--w', type=int, default=1280); ap.add_argument('--hold_end', type=float, default=1.0)
    a = ap.parse_args()
    P = json.load(open(a.play)); D = json.load(open(a.dump)); tm = P.get('timeMap', {'K': 1, 'tRef0': 0, 'hold0': 0, 'xs': 1})
    fps = D['fps']; F = D['frames']; W = a.w; H = W * 9 // 16
    # court window: u 0 .. 11.5 m (left edge = half court side), v -7.5 .. 7.5 (top = +v)
    U0, U1, V0, V1 = -0.4, 11.6, -7.9, 7.9
    sc = min((W * 0.86) / (U1 - U0), (H * 0.80) / (V1 - V0))
    cx, cy = W * 0.5, H * 0.53
    px = lambda u, v: (cx + ((U1 + U0) / 2 - u) * sc, cy - v * sc)     # basket on the right: u grows to the LEFT
    f_num, f_lab, f_small = font(int(sc * 0.42)), font(int(H * 0.042)), font(int(H * 0.026), False)
    asg = json.loads(a.assign) if a.assign else [[0, {f'X{i}': f'O{i}' for i in range(1, 6)}]]
    scr = json.loads(a.screen) if a.screen else []
    scr = [scr] if scr and not isinstance(scr[0], list) else scr      # one screen or a list of screens
    zone = json.loads(a.zone) if a.zone else None
    if zone:
        asg = []
    trail = {}
    tmp = tempfile.mkdtemp()
    n = len(F) + int(a.hold_end * fps)

    def court(d):
        d.rectangle((0, 0, W, H), fill=NAVY)
        x0, y0 = px(U1, V1); x1, y1 = px(U0 + 0.4, V0 + 0.4)
        d.rectangle((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), fill=FLOOR)
        lw = max(2, int(sc * 0.05))
        bx = px(0, 0)[0]
        d.line([px(0, 7.5), px(0, -7.5)], fill=LINE, width=lw)                      # baseline
        d.line([px(0, 7.5), px(11.6, 7.5)], fill=LINE, width=lw); d.line([px(0, -7.5), px(11.6, -7.5)], fill=LINE, width=lw)
        a_, b_ = px(5.8, 2.45), px(0, -2.45)
        d.rectangle((a_[0], a_[1], b_[0], b_[1]), fill=PAINT, outline=LINE, width=lw)  # lane
        c = px(5.8, 0); r = 1.8 * sc
        d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), 90, 270, fill=LINE, width=lw)
        bc = px(1.575, 0); R3 = 6.75 * sc
        ang = math.degrees(math.asin(6.6 / 6.75))
        d.arc((bc[0] - R3, bc[1] - R3, bc[0] + R3, bc[1] + R3), 180 - ang, 180 + ang, fill=LINE, width=lw)
        yb = 1.575 + 6.75 * math.cos(math.radians(ang))
        d.line([px(0, 6.6), px(yb, 6.6)], fill=LINE, width=lw); d.line([px(0, -6.6), px(yb, -6.6)], fill=LINE, width=lw)
        d.line([px(1.2, 0.9), px(1.2, -0.9)], fill=WHITE, width=lw + 1)                # backboard
        rr = 0.23 * sc; d.ellipse((bc[0] - rr, bc[1] - rr, bc[0] + rr, bc[1] + rr), outline=(255, 140, 60), width=lw)

    for i in range(n):
        fr = F[min(i, len(F) - 1)]; t = fr['t']
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); court(d)
        pos = {k: (v[1], v[0] * tm['xs']) for k, v in fr['P'].items()}
        for k, p in pos.items():
            trail.setdefault(k, []).append(p); trail[k] = trail[k][-int(1.6 * fps):]
        # trails
        for k, tr in trail.items():
            col = GOLD if k[0] == 'O' else (170, 180, 200)
            for j in range(1, len(tr)):
                al = j / len(tr)
                d.line([px(*tr[j - 1]), px(*tr[j])], fill=tuple(int(c * al + FLOOR[ci] * (1 - al)) for ci, c in enumerate(col)), width=max(2, int(sc * 0.06)))
        # assignments
        cur = {}
        for t0, m in asg:
            if t >= t0:
                cur.update(m)
        for xk, ok in cur.items():
            p, q = px(*pos[xk]), px(*pos[ok]); L = math.hypot(q[0] - p[0], q[1] - p[1]); seg = 10
            for s0 in range(0, int(L), seg * 2):
                f0, f1 = s0 / L, min(1, (s0 + seg) / L)
                d.line([(p[0] + (q[0] - p[0]) * f0, p[1] + (q[1] - p[1]) * f0), (p[0] + (q[0] - p[0]) * f1, p[1] + (q[1] - p[1]) * f1)], fill=(150, 165, 190), width=2)
        # zone lines (first / second line of the zone, through the defenders' live positions)
        for ch in (zone or []):
            d.line([px(*pos[k]) for k in ch], fill=(120, 150, 200), width=max(2, int(sc * 0.05)))
        # screen lines (one or several, each [t0, t1, u, v, angle_deg_uv])
        for sc_ in scr:
            if sc_[0] <= t <= sc_[1]:
                u, v, ang = sc_[2], sc_[3], math.radians(sc_[4]); du, dv = math.cos(ang) * 0.6, math.sin(ang) * 0.6
                d.line([px(u - du, v - dv), px(u + du, v + dv)], fill=GOLD, width=max(4, int(sc * 0.12)))
        rad = 0.36 * sc
        for k, (u, v) in pos.items():
            x, y = px(u, v)
            if k[0] == 'O':
                d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=GOLD, outline=WHITE, width=2); col = NAVY
            else:
                d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=WHITE, outline=NAVY, width=2); col = NAVY
            txt = k[1] if k[0] == 'O' else 'X' + k[1]
            bb = d.textbbox((0, 0), txt, font=f_num); d.text((x - (bb[2] - bb[0]) / 2 - bb[0], y - (bb[3] - bb[1]) / 2 - bb[1]), txt, fill=col, font=f_num)
        b = fr.get('B') or fr.get('ball')
        if b:
            x, y = px(b[1], b[0] * tm['xs']); rb = 0.17 * sc * (1 + 0.35 * max(0, (b[2] if len(b) > 2 else 1) - 1.2))
            d.ellipse((x - rb, y - rb, x + rb, y + rb), fill=(232, 112, 40), outline=(60, 25, 10), width=2)
        d.text((W * 0.035, H * 0.03), a.label, fill=GOLD, font=f_lab)
        if a.sub:
            d.text((W * 0.035, H * 0.03 + H * 0.055), a.sub, fill=WHITE, font=f_small)
        tref = (t - tm['hold0']) / tm['K'] + tm['tRef0']
        d.text((W * 0.70, H * 0.035), f'play {t:5.2f} s   ref {max(tref, tm["tRef0"]):5.2f} s', fill=(200, 210, 225), font=f_small)
        im.save(f'{tmp}/f{i:05d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{tmp}/f%05d.png', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', a.out], check=True)
    subprocess.run(['rm', '-rf', tmp])
    print('wrote', a.out, n, 'frames')


main()
