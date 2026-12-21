#!/usr/bin/env python3
"""E2A Lab S2 / real3d - QC overlay on the freeze frame: operator clicks (cyan crosses), landmarks reprojected through the SOLVED
camera (gold rings), the FIBA court drawn through the solved camera (gold lines) and the feet clicks (white dots) with ids.
If the court lines sit on the painted lines of the frame, the calibration is right; the ring-to-cross gap is the error.

    python3 -I tools/lab/real3d/qc_overlay.py --frame freeze.png --work /tmp/lab/real3d/demo --out qc.jpg
Output is PRIVATE when the frame is E2A footage (image authorisation pending): write it only to the private showroom.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calibrate as cal  # noqa: E402


def court_lines():
    L = [[(-7.5, 0), (7.5, 0)], [(-2.45, 0), (-2.45, 5.8), (2.45, 5.8), (2.45, 0)]]
    L.append([(1.8 * math.cos(a), 5.8 + 1.8 * math.sin(a)) for a in np.linspace(0, math.pi, 40)])
    ay = math.asin((cal.THREE_CORNER_Y - cal.HOOP_Y) / cal.THREE_R)
    arc = [(6.75 * math.cos(a), 1.575 + 6.75 * math.sin(a)) for a in np.linspace(ay, math.pi - ay, 80)]
    L.append([(6.6, 0), (6.6, cal.THREE_CORNER_Y)] + arc + [(-6.6, cal.THREE_CORNER_Y), (-6.6, 0)])
    return L


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--frame', required=True); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--label', default='PRIVATE - image authorisation pending')
    a = ap.parse_args(argv)
    im = Image.open(a.frame).convert('RGB')
    W, H = im.size
    calib = json.load(open(os.path.join(a.work, 'calib.json')))
    lm = json.load(open(os.path.join(a.work, 'landmarks.json')))
    pl = json.load(open(os.path.join(a.work, 'players.json')))
    snap = json.load(open(os.path.join(a.work, 'snapshot.json')))
    sx, sy = W / calib['image']['w'], H / calib['image']['h']
    cam = calib['cam']
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    except OSError:
        font = ImageFont.load_default()
    for line in court_lines():
        uv, z = cal.project_cam3(cam, np.c_[np.array(line), np.zeros(len(line))], calib['image']['w'], calib['image']['h'])
        d.line([(u * sx, v * sy) for (u, v), zz in zip(uv, z) if zz > 0], fill=(201, 162, 77), width=3)
    world, img, names = cal.parse_landmarks(lm)
    rp, _ = cal.project_cam3(cam, np.c_[world, np.zeros(len(world))], calib['image']['w'], calib['image']['h'])
    for (u, v), (ru, rv) in zip(img, rp):
        u, v, ru, rv = u * sx, v * sy, ru * sx, rv * sy
        d.line([(u - 12, v), (u + 12, v)], fill=(0, 255, 255), width=3); d.line([(u, v - 12), (u, v + 12)], fill=(0, 255, 255), width=3)
        d.ellipse([ru - 9, rv - 9, ru + 9, rv + 9], outline=(255, 215, 0), width=3)
    for p, s in zip(pl['players'], snap['players']):
        u, v = p['foot'][0] * sx * W / W, p['foot'][1] * sy
        d.ellipse([u - 6, v - 6, u + 6, v + 6], fill=(255, 255, 255))
        d.text((u + 8, v + 4), p['id'], fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    r = calib['reprojection']
    txt = [a.label, f"calib {calib['quality']}: {len(names)} landmarks, reproj rms {r['camera_rms_px']} px, max {r['camera_max_px']} px",
           f"fov {cam['fov']:.1f} deg  yaw {cam['orbit']['yaw']:.1f}  pitch {cam['orbit']['pitch']:.1f}  roll {cam['orbit']['roll']:.2f}  cam h {cam['pos'][2]:.2f} m"]
    for i, t in enumerate(txt):
        d.text((30, 30 + i * 36), t, fill=(255, 255, 255), font=font, stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(a.out, quality=88)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
