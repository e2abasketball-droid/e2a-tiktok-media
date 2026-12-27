#!/usr/bin/env python3
"""Frames that do not belong to the film: a picture that is far from the one before AND from the one after, while those two are alike (a lost graphics context leaves the titles on a white page, Coaching Lab 001
V004). Reads the frames of an export before they are encoded, or a video.

  python3 tools/gev2/qc/odd_frames.py <dir with f00000.jpg ... | film.mp4> [--delete]        --delete removes the bad pictures of the folder: the next export draws only them again
Exit code 1 = something was found or a number is missing."""
import argparse
import glob
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

W, H = 54, 96


def pictures(src):
    if os.path.isdir(src):
        fs = sorted(glob.glob(os.path.join(src, 'f[0-9]*.jpg')))
        for f in fs:
            im = Image.open(f)
            im.draft('RGB', (W * 4, H * 4))
            yield int(re.search(r'f(\d+)\.jpg$', f)[1]), np.asarray(im.convert('RGB').resize((W, H), Image.BILINEAR), dtype=np.int16)
    else:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        for i, a in enumerate(np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)):
            yield i, a.astype(np.int16)


def odd(P):
    """numbers of the bad pictures; runs of up to 3 are seen, a cut is not one (the pictures after it stay as they are)"""
    N = sorted(P)
    d = lambda a, b: float(np.abs(P[a] - P[b]).mean())  # noqa: E731
    bad = {n for n in N if float((P[n].min(-1) > 246).mean()) > 0.5 or float((P[n].max(-1) < 4).mean()) > 0.97}      # white page, black page
    for k in (1, 2, 3):
        for i in range(1, len(N) - k):
            a, b = N[i - 1], N[i + k]
            if b - a == k + 1 and d(a, b) < 9 and all(min(d(a, m), d(b, m)) > 3 * d(a, b) + 10 for m in N[i:i + k]):
                bad |= set(N[i:i + k])
    return sorted(bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'), ap.add_argument('--delete', action='store_true')
    a = ap.parse_args()
    P = dict(pictures(a.src))
    bad, gone = odd(P), sorted(set(range(max(P) + 1)) - set(P))
    print(f'{len(P)} pictures; odd: {bad or "none"}; missing: {len(gone)}')
    if a.delete and os.path.isdir(a.src):
        for n in bad:
            os.remove(os.path.join(a.src, f'f{n:05d}.jpg'))
    sys.exit(1 if bad or gone else 0)


if __name__ == '__main__':
    main()
