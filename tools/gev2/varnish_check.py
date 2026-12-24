#!/usr/bin/env python3
"""E2A Graphics Engine V2: light dots and readable board text in the floor, one frame before and one after a change (same poses, same camera).
  dots:  the places where the old frame has round spots of light that the new one has not; their contrast against the floor around them, in L
  text:  lightness range (5 to 95 %) inside a box, for the mirrored text of the boards: a high range can be read, a low one is a glow

  tools/gev2/varnish_check.py before.jpg after.jpg [--floor 0,1560,1080,1920] [--text 40,545,280,640]"""
import argparse
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legibility as L  # noqa: E402


def lightness(path, box):
    return L.lab(L.linear(np.asarray(Image.open(path).convert('RGB').crop(box))))[..., 0]


def local(l):
    """contrast against the surroundings: detail between 5 and 34 px"""
    return ndi.gaussian_filter(l, 5) - ndi.gaussian_filter(l, 34)


def dots(a, b, n=12, least=2.0):
    """(places, mean contrast before, mean contrast after) of the n strongest round spots that only a has"""
    A, B = local(a), local(b)
    lab, _ = ndi.label(local(a - b) > least)
    P = []
    for i, s in enumerate(ndi.find_objects(lab)):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if 14 <= h <= 140 and 14 <= w <= 140 and max(h, w) / min(h, w) < 2.4:
            d = np.where(lab[s] == i + 1, (A - B)[s], -9)
            y, x = np.unravel_index(d.argmax(), d.shape)
            P.append((float(d.max()), float(A[s][y, x]), float(B[s][y, x])))
    P = sorted(P, reverse=True)[:n]
    return (len(P), *(float(np.mean([p[k] for p in P])) if P else 0.0 for k in (1, 2)))


def text_range(l):
    a, b = np.percentile(l, (5, 95))
    return float(b - a)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('before'); p.add_argument('after'); p.add_argument('--floor'); p.add_argument('--text')
    a = p.parse_args()
    box = lambda s: tuple(int(v) for v in s.split(','))
    if a.floor:
        k, x, y = dots(lightness(a.before, box(a.floor)), lightness(a.after, box(a.floor)))
        print(f'{k} strongest dots of the old frame: contrast {x:+.1f} L before, {y:+.1f} L after')
    if a.text:
        print(f'lightness range in the text box: {text_range(lightness(a.before, box(a.text))):.1f} L before, {text_range(lightness(a.after, box(a.text))):.1f} L after')
