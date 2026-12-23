"""E2A Graphics Engine V2 / Cycles: is it the same frame? And which picture is better?

  python3 compare.py match  <export dir> <three.js picture> <cycles picture> [overlay.jpg] [frame index]
        measures the shift between the two pictures around every visible foot, the ring, the ball and the court corners (phase
        correlation of the edges, 0.1 px), prints median / maximum and draws both edge pictures over each other (gold = three.js, blue = Cycles)
  python3 compare.py sheet  <out.jpg> <height> <picture>=<label> ... [crop=x0,y0,x1,y1]      side by side, the same crop of every picture
  python3 compare.py knee   <reference picture> <picture> ...                                 error against a picture with many samples: where do more samples stop paying?
  python3 compare.py light  <picture> ...                                                     mean colour of floor, light and dark parts (display values)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

F = np.float32
NAVY, GOLD = (11, 28, 61), (201, 162, 77)


def edges(im, soft=1.0):
    """gradient magnitude, compressed: the light differs between the two engines, the silhouettes do not"""
    a = np.asarray(im.convert('L'), F) / 255
    for _ in range(int(round(soft * 2))):
        a = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4
        a = (np.roll(a, 1, 1) + 2 * a + np.roll(a, -1, 1)) / 4
    gy, gx = np.gradient(a)
    g = np.hypot(gx, gy)
    return g / (g + 0.02)


def shift(a, b):
    """(dx, dy, sharpness) of b against a: peak of the normalised cross correlation, parabola for the fraction"""
    w = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])
    A, B = np.fft.rfft2((a - a.mean()) * w), np.fft.rfft2((b - b.mean()) * w)
    X = B * np.conj(A)
    c = np.fft.fftshift(np.fft.irfft2(X / np.maximum(np.abs(X), 1e-9) ** 0.6, a.shape))
    j, i = np.unravel_index(np.argmax(c), c.shape)
    if not (0 < j < c.shape[0] - 1 and 0 < i < c.shape[1] - 1):
        return 0, 0, 0
    fr = lambda l, m, r: 0.5 * (l - r) / (l - 2 * m + r - 1e-12)
    return i + fr(c[j, i - 1], c[j, i], c[j, i + 1]) - c.shape[1] // 2, j + fr(c[j - 1, i], c[j, i], c[j + 1, i]) - c.shape[0] // 2, c[j, i] / (np.sort(c.ravel())[-60] + 1e-9)


def joints(folder, S, index):
    """pixel of the toes, ankles, hands and heads of every player: where to look (what is measured are the pictures)"""
    from a4pose import AN, Body
    from cspace import project
    an, f, out = AN.Anim.load(os.path.join(folder, 'anim.json')), S['frames'][index], []
    for k, pl in S['players'].items():
        b = Body(k, pl, an)
        q, hips, _, _ = b.state(f['t'])
        J = b.rig.fk(q[None], hips[None], pl['sc'])[0]
        for n in ('toe.L', 'toe.R', 'foot.L', 'foot.R', 'hand.L', 'hand.R', 'head'):
            x, y, d = project(f['cam'], J[b.rig.index[n]][None], S['width'], S['height'])[0]
            out.append({'n': f'{k} {n}', 'px': (x, y, 0 if 1 < d < 9 else 9)})
    return out


def match(folder, gl, cy, out=None, index=0, win=128):
    S = json.load(open(os.path.join(folder, 'scene.json')))
    a, b = Image.open(gl).convert('RGB'), Image.open(cy).convert('RGB')
    if b.size != a.size:
        b = b.resize(a.size, Image.LANCZOS)
    k = a.size[0] / S['width']
    A, B, rows = edges(a), edges(b), []
    for p in [p for p in S['frames'][index]['probes'] if '.' not in p['n']] + joints(folder, S, index):
        x, y, z = p['px']
        x, y = x * k, y * k
        h = win // 2
        if not (-1 < z < 1 and h < x < a.size[0] - h and h < y < a.size[1] - h):
            continue
        s = (slice(int(y) - h, int(y) + h), slice(int(x) - h, int(x) + h))
        if A[s].std() < 0.05 or B[s].std() < 0.05:
            continue
        dx, dy, q = shift(A[s], B[s])
        rows.append((p['n'], x, y, dx, dy, q))
    d = np.array([np.hypot(r[3], r[4]) for r in rows])
    for r, e in zip(rows, d):
        print('  %-10s at %4.0f %4.0f   shift %+5.2f %+5.2f px' % (r[0], r[1], r[2], r[3], r[4]))
    print('%d windows, shift median %.2f px, maximum %.2f px at %dx%d' % (len(d), np.median(d), d.max(), *a.size))
    if out:
        O = np.zeros((*A.shape, 3), F) + np.array([0.03, 0.05, 0.1], F)
        O += A[..., None] * np.array([1.0, 0.72, 0.2], F) + B[..., None] * np.array([0.15, 0.45, 1.0], F)
        im = Image.fromarray((np.clip(O, 0, 1) * 255).astype('uint8'))
        g = ImageDraw.Draw(im)
        for r in rows:
            g.ellipse([r[1] - 7, r[2] - 7, r[1] + 7, r[2] + 7], outline=(255, 255, 255), width=2)
        im.save(out, quality=90)
    return rows


def font(px):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def sheet(out, height, items, crop=None):
    ims = []
    for it in items:
        p, _, label = it.partition('=')
        im = Image.open(p).convert('RGB')
        if crop:
            w, h = im.size
            im = im.crop([round(q * z) for q, z in zip(crop, (w, h, w, h))])
        ims.append((im.resize((round(im.size[0] * height / im.size[1]), height), Image.LANCZOS), label))
    gap, bar = 8, 44
    S = Image.new('RGB', (sum(i.size[0] for i, _ in ims) + gap * (len(ims) - 1), height + bar), NAVY)
    g, x = ImageDraw.Draw(S), 0
    for im, label in ims:
        S.paste(im, (x, bar))
        g.text((x + 12, 9), label, font=font(24), fill=GOLD)
        x += im.size[0] + gap
    S.save(out, quality=91)
    print(out, S.size)


def knee(ref, paths):
    size = Image.open(ref).size                                                          # pictures of another scale are compared at the size of the reference
    g = lambda p: np.asarray(Image.open(p).convert('RGB').resize(size, Image.LANCZOS), F)
    fine = lambda a: a - np.asarray(Image.fromarray(a.clip(0, 255).astype('uint8')).resize((a.shape[1] // 3, a.shape[0] // 3), Image.BOX).resize((a.shape[1], a.shape[0]), Image.BILINEAR), F)
    R = g(ref)
    for p in paths:
        a = g(p)
        e = np.abs(a - R).mean(-1)
        h, w = (n // 16 * 16 for n in e.shape)
        b = e[:h, :w].reshape(h // 16, 16, w // 16, 16).mean((1, 3))                     # what the eye finds first is the worst patch, not the mean
        print('%-28s PSNR %.1f dB   mean error %.2f / 255   worst 5 %% of the 16 px patches %.1f   fine detail %.0f %%' % (
            os.path.basename(p), 10 * np.log10(255 ** 2 / max(((a - R) ** 2).mean(), 1e-9)), e.mean(), np.percentile(b, 95), 100 * fine(a).std() / fine(R).std()))


def light(paths):
    for p in paths:
        a = np.asarray(Image.open(p).convert('RGB').resize((270, 480), Image.LANCZOS), F)
        l = a @ np.array([0.2126, 0.7152, 0.0722], F)
        q = np.percentile(l, [5, 50, 95])
        fl = a[360:, :].reshape(-1, 3)
        top = a[:110, :].reshape(-1, 3)
        print('%-44s mean %s  p5/p50/p95 %s  lower quarter %s  upper quarter %s' % (os.path.basename(p), np.round(a.reshape(-1, 3).mean(0)).astype(int), np.round(q).astype(int), np.round(np.median(fl, 0)).astype(int), np.round(top.mean(0)).astype(int)))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'match':
        match(a[1], a[2], a[3], a[4] if len(a) > 4 else None, int(a[5]) if len(a) > 5 else 0)
    elif a[0] == 'sheet':
        c = next(([float(v) for v in x[5:].split(',')] for x in a if x.startswith('crop=')), None)
        sheet(a[1], int(a[2]), [x for x in a[3:] if not x.startswith('crop=')], c)
    elif a[0] == 'knee':
        knee(a[1], a[2:])
    else:
        light(a[1:])
