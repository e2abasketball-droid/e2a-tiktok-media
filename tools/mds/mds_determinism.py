#!/usr/bin/env python3
"""MDS determinism / similarity check: decode two videos and compare them frame by frame.

  python3 tools/mds/mds_determinism.py a.mp4 b.mp4 [--json out.json]

Reports: frame counts, identical-frame count (bit-exact after decode), max abs pixel diff, mean abs diff and mean / min
SSIM (luma, 8x8 block SSIM on a 2x-downsampled frame: cheap, numpy only). Used for (1) determinism: the same composition
rendered twice must give identical frames; (2) cross-technology similarity: the same spec in Remotion / GSAP / HyperFrames.
"""
import argparse, json, subprocess, sys
import numpy as np


def frames(path, w, h):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    p.wait()


def size(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                   '-of', 'csv=p=0', path]).decode().strip().split(',')
    return int(out[0]), int(out[1])


def ssim(a, b):
    """Mean 8x8-block SSIM on luma (no gaussian window)."""
    def luma(x):
        y = x[::2, ::2].astype(np.float64) @ np.array([0.299, 0.587, 0.114])
        H, W = (y.shape[0] // 8) * 8, (y.shape[1] // 8) * 8
        return y[:H, :W].reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    x, y = luma(a), luma(b)
    mx, my = x.mean(1), y.mean(1)
    vx, vy = x.var(1), y.var(1)
    cov = ((x - mx[:, None]) * (y - my[:, None])).mean(1)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    s = ((2 * mx * my + c1) * (2 * cov + c2)) / ((mx ** 2 + my ** 2 + c1) * (vx + vy + c2))
    return float(s.mean())


def compare(a, b):
    wa, ha = size(a)
    wb, hb = size(b)
    if (wa, ha) != (wb, hb):
        return {'error': f'size mismatch {wa}x{ha} vs {wb}x{hb}'}
    n = ident = 0
    maxd = 0
    mads, ssims, worst = [], [], (1.0, -1)
    for i, (fa, fb) in enumerate(zip(frames(a, wa, ha), frames(b, wb, hb))):
        n += 1
        d = np.abs(fa.astype(np.int16) - fb.astype(np.int16))
        m = int(d.max())
        if m == 0:
            ident += 1
            s = 1.0
        else:
            s = ssim(fa, fb)
        maxd = max(maxd, m)
        mads.append(float(d.mean()))
        ssims.append(s)
        if s < worst[0]:
            worst = (s, i)
    return {'a': a, 'b': b, 'frames': n, 'identical_frames': ident, 'max_abs_diff': maxd,
            'mean_abs_diff': round(float(np.mean(mads)), 4) if mads else None,
            'ssim_mean': round(float(np.mean(ssims)), 5) if ssims else None,
            'ssim_min': round(worst[0], 5), 'ssim_min_frame': worst[1]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('--json')
    r = compare(ap.parse_args().a, ap.parse_args().b)
    print(json.dumps(r, indent=1))
    if ap.parse_args().json:
        json.dump(r, open(ap.parse_args().json, 'w'), indent=1)
    sys.exit(0 if 'error' not in r else 1)
