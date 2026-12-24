#!/usr/bin/env python3
"""E2A Graphics Engine V2: flicker test for a clip with a STILL camera (players may move).
A pixel blinks when it differs from the mean of its two neighbours in time while those two agree: moving players hardly do that,
z-fighting, swimming shadows, aliasing lines and unstable noise do it all the time.

  tools/gev2/blink.py clip.mp4 [--map blink.png] [--max-share 0.8] [--max-static 0.05]
Exit code 1 when the share of blinking pixels (mean, %) or of pixels that blink in more than a quarter of the frames is over the limit."""
import argparse, subprocess, sys
import numpy as np

W, H = 540, 960


def frames(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W).astype(np.float32)


def measure(a, level=7.0):
    """share of blinking pixels per frame (%), number of blinks per pixel, biggest step of the global brightness"""
    prev, cur, nxt = a[:-2], a[1:-1], a[2:]
    bl = np.where(np.abs(prev - nxt) < 4, np.abs(cur - (prev + nxt) / 2), 0) > level
    luma = np.abs(np.diff(a.reshape(len(a), -1).mean(1)))
    return bl.reshape(len(bl), -1).mean(1) * 100, bl.sum(0), float(luma.max())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('clip'); p.add_argument('--map'); p.add_argument('--max-share', type=float, default=0.8); p.add_argument('--max-static', type=float, default=0.05)
    o = p.parse_args()
    a = frames(o.clip)
    if len(a) < 5: sys.exit('needs at least 5 frames')
    share, n, luma = measure(a)
    static = float((n >= max(3, len(a) // 4)).mean() * 100)
    if o.map:
        from PIL import Image
        Image.fromarray(np.clip(n * 40, 0, 255).astype(np.uint8)).save(o.map)
    ok = share.mean() <= o.max_share and static <= o.max_static
    print(f"{'PASS' if ok else 'FAIL'} frames {len(a)} | blinking pixels mean {share.mean():.3f} % max {share.max():.3f} % (frame {int(share.argmax()) + 1}) | blinking all the time {static:.4f} % | brightness step {luma:.2f}")
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
