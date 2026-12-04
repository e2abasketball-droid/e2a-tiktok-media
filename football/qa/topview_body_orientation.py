#!/usr/bin/env python3
"""Top-view tactical validation sheets for the body-orientation scenarios (Phase 2).

Reads the QC dump written by `node football/qa/qc_body_orientation.mjs <out.json>` (the same motion
data the renderer uses) and draws one PNG per scenario: trajectories, footsteps, ball path, contacts,
pelvis orientation at the reception, the winger's cover shadow (from his REAL position) and the lanes.

    python3 football/qa/topview_body_orientation.py qc.json out_dir/
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

NAVY = (11, 28, 61)
WHITE = (245, 245, 245)
GREEN = (46, 204, 113)
RED = (224, 72, 79)
GRASS = (40, 110, 60)
LINE = (220, 235, 220)
TEAM = {'CB': 'navy', 'RB': 'navy', 'RW': 'navy', 'DM': 'navy', 'LW': 'white', 'ST': 'white', 'CM': 'white'}
NUM = {'CB': 4, 'RB': 2, 'RW': 7, 'DM': 6, 'LW': 11, 'ST': 9, 'CM': 8}

X0, X1, Y0, Y1 = -46.0, -8.0, -35.5, -6.0  # pitch window (metres): x attack, y left
S = 30  # px per metre
W, H = int((X1 - X0) * S), int((Y1 - Y0) * S) + 120


def P(x, y):
    return ((x - X0) * S, (Y1 - y) * S + 120)


def font(size):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def at_time(traj, t):
    best = min(traj, key=lambda r: abs(r[0] - t))
    return best


def cover_shadow(frm, de, body_r=0.55, length=16):
    dx, dy = de[0] - frm[0], de[1] - frm[1]
    D = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    half = math.asin(min(1, body_r / max(D, body_r + 1e-3)))
    left = (-math.sin(ang), math.cos(ang))
    n1 = (de[0] - left[0] * body_r, de[1] - left[1] * body_r)
    n2 = (de[0] + left[0] * body_r, de[1] + left[1] * body_r)
    f1 = (frm[0] + math.cos(ang - half) * (D + length), frm[1] + math.sin(ang - half) * (D + length))
    f2 = (frm[0] + math.cos(ang + half) * (D + length), frm[1] + math.sin(ang + half) * (D + length))
    return [n1, f1, f2, n2]


def draw_scenario(key, sc, results, out):
    img = Image.new('RGB', (W, H), GRASS)
    d = ImageDraw.Draw(img, 'RGBA')
    # stripes + lines
    for i in range(int(X0), int(X1), 5):
        if (i // 5) % 2 == 0:
            d.rectangle([P(i, Y1), P(i + 5, Y0)], fill=(44, 118, 66))
    d.line([P(X0, -34), P(X1, -34)], fill=LINE, width=3)  # right touchline
    d.line([P(-52.5 + 16.5, -34 + 13.84), P(-36, -34 + 13.84 + 40.32)], fill=LINE, width=3)  # box edge x=-36
    d.line([P(-36, -20.16), P(-52.5, -20.16)], fill=LINE, width=3)
    d.rectangle([0, 0, W, 118], fill=(11, 28, 61))
    d.text((20, 14), f'{key}: {sc["title"]}', font=font(30), fill=WHITE)
    fails = [r for r in results if r[1].startswith(key + ':') and r[0] != 'PASS']
    ok = len([r for r in results if r[1].startswith(key + ':') and r[0] == 'PASS'])
    d.text((20, 62), f'QC {ok} PASS / {len(fails)} FAIL   ·   green = available, red = blocked, white = neutral   ·   positions at the reception (t = 2.50 s)', font=font(15), fill=(201, 162, 77))
    tr = sc['traj']
    t_recv = 2.5
    ball_at_recv = next(c['ball'] for c in sc['contacts'] if c['by'] == 'RB' and c['kind'] == 'receive')
    lw = at_time(tr['LW'], t_recv)
    rw = at_time(tr['RW'], t_recv)
    # cover shadow of the winger from the ball (real positions)
    sh = cover_shadow(ball_at_recv[:2], (lw[1], lw[2]))
    d.polygon([P(*p) for p in sh], fill=(224, 72, 79, 70), outline=(224, 72, 79, 200))
    # lanes from the reception point: outside pass to the RW, inside lane (45 deg)
    blocked_out = key == 'OUTSIDE'
    blocked_in = key.startswith('INSIDE')
    d.line([P(*ball_at_recv[:2]), P(rw[1], rw[2])], fill=(RED if blocked_out else GREEN) + (230,), width=4)
    ang = math.radians(45)
    inner = (ball_at_recv[0] + 9 * math.cos(ang), ball_at_recv[1] + 9 * math.sin(ang))
    d.line([P(*ball_at_recv[:2]), P(*inner)], fill=(RED if blocked_in else (GREEN if key == 'OUTSIDE' else WHITE)) + (230,), width=4)
    # ball path
    bp = [P(r[1], r[2]) for r in sc['ball']]
    for i in range(0, len(bp) - 1, 2):
        d.line([bp[i], bp[i + 1]], fill=(255, 255, 255, 220), width=2)
    # trajectories + footsteps
    for aid, rows in tr.items():
        col = (90, 140, 255) if TEAM[aid] == 'navy' else (255, 255, 255)
        d.line([P(r[1], r[2]) for r in rows], fill=col + (170,), width=2)
    for aid, steps in sc['steps'].items():
        for s in steps:
            x, y = P(*s['to'])
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 230, 120, 160))
    # contacts
    for c in sc['contacts']:
        x, y = P(*c['ball'][:2])
        d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(201, 162, 77), width=3)
        d.text((x + 8, y - 22), f'{c["by"]} {c["kind"]} {c["t"]:.2f}s', font=font(14), fill=(255, 240, 180))
    # players at the reception, with pelvis orientation
    for aid, rows in tr.items():
        r = at_time(rows, t_recv)
        x, y = P(r[1], r[2])
        fill = NAVY if TEAM[aid] == 'navy' else WHITE
        txt = WHITE if TEAM[aid] == 'navy' else NAVY
        yaw = math.radians(r[3])
        hx, hy = P(r[1] + math.cos(yaw) * 1.3, r[2] + math.sin(yaw) * 1.3)
        d.line([(x, y), (hx, hy)], fill=(201, 162, 77), width=4)
        head = math.radians(r[4])
        gx, gy = P(r[1] + math.cos(head) * 2.2, r[2] + math.sin(head) * 2.2)
        d.line([(x, y), (gx, gy)], fill=(255, 255, 255, 140), width=2)
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=fill, outline=(201, 162, 77), width=2)
        n = str(NUM[aid])
        d.text((x - 6 * len(n), y - 9), n, font=font(16), fill=txt)
    d.text((20, H - 34), 'gold = hips (pelvis yaw), thin white = head direction, dots = planted footsteps, dashed = ball', font=font(16), fill=WHITE)
    img.save(out)


def main():
    data = json.load(open(sys.argv[1]))
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    for key, sc in data['scenarios'].items():
        draw_scenario(key, sc, data['results'], os.path.join(out_dir, f'topview_{key}.png'))
        print('wrote', os.path.join(out_dir, f'topview_{key}.png'))


if __name__ == '__main__':
    main()
