#!/usr/bin/env python3
"""Rendered contact sheet of a spec or of a whole edit (one play) with ONE short render.
  python3 tools/gev2/qc/sheet.py <spec.json | edit.json> <out.jpg> [--frames 12] [--cols 6] [--serve /tmp/gev2/bundle/v2] [--scale 0.5]
Uses scripts/gev2-cam.mts sample + scripts/gev2-clip.mjs behind tools/gev2/lock.sh, tier DEVELOPMENT."""
import argparse
import glob
import json
import os
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
NODE = ['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts']


def frames(spec, n, serve, scale):
    """[(PIL image, label)] of n frames spread over the spec"""
    d = tempfile.mkdtemp(prefix='gev2-sheet-')
    try:
        s = os.path.join(d, 's.json')
        subprocess.run(NODE + ['sample', os.path.abspath(spec), s, str(n)], cwd=ROOT + '/template', check=True, capture_output=True)
        r = subprocess.run([ROOT + '/tools/gev2/lock.sh', 'node', 'scripts/gev2-clip.mjs', s, d + '/fr', '--serve', serve, '--scale', str(scale)], cwd=ROOT + '/template', capture_output=True, text=True)
        fs = sorted(glob.glob(d + '/fr/*.jp*g'))
        if not fs:
            raise SystemExit('render failed: ' + (r.stdout + r.stderr)[-1500:])
        return [(Image.open(f).copy(), lb) for f, lb in zip(fs, json.load(open(s))['frameNames'])]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def sheet(L, cols, width=2000, size=15):
    w, h = L[0][0].size
    W = width // cols
    H = h * W // w
    S = Image.new('RGB', (W * cols, H * ((len(L) + cols - 1) // cols)))
    D = ImageDraw.Draw(S)
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
    for i, (im, lb) in enumerate(L):
        S.paste(im.resize((W, H), Image.LANCZOS), ((i % cols) * W, (i // cols) * H))
        D.text(((i % cols) * W + 6, (i // cols) * H + 4), lb, font=ft, fill=(255, 220, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    return S


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('spec'); p.add_argument('out'); p.add_argument('--frames', type=int, default=12); p.add_argument('--cols', type=int, default=6)
    p.add_argument('--serve', default=os.environ.get('SERVE', '/tmp/gev2/bundle/v2')); p.add_argument('--scale', type=float, default=0.5)
    a = p.parse_args()
    S = sheet(frames(a.spec, a.frames, a.serve, a.scale), a.cols)
    S.save(a.out, quality=88)
    print(a.out, S.size)
