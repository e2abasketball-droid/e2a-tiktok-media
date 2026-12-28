"""Conservative, non-generative restoration of the archival photograph.

Usage: python3 restore.py <source_image> <out_png> [--descreen SIGMA] [--clahe CLIP]

What it does (and nothing more):
  * converts to a single neutral monochrome channel (no colourisation),
  * removes colour casts from the reproduction,
  * optional very light de-screen (Gaussian, sigma <= 0.8) only if halftone moire is visible,
  * gentle global level stretch (0.3 / 99.7 percentile) + low-clip CLAHE for legibility,
  * mild non-local-means noise balance.
No AI upscaling, no face reconstruction, no sharpening of the halftone pattern.
The original file is never modified.
"""
import argparse, json, os
import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--descreen", type=float, default=0.0)
ap.add_argument("--clahe", type=float, default=1.3)
ap.add_argument("--denoise", type=float, default=4.0)
a = ap.parse_args()

im = cv2.imread(a.src, cv2.IMREAD_UNCHANGED)
if im is None:
    raise SystemExit("cannot read " + a.src)
if im.ndim == 3:
    if im.shape[2] == 4:
        im = im[:, :, :3]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
else:
    g = im
g = g.astype(np.float32)
if a.descreen > 0:
    g = cv2.GaussianBlur(g, (0, 0), a.descreen)
lo, hi = np.percentile(g, [0.3, 99.7])
g = np.clip((g - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)
if a.denoise > 0:
    g = cv2.fastNlMeansDenoising(g, None, h=a.denoise, templateWindowSize=7, searchWindowSize=21)
if a.clahe > 0:
    g = cv2.createCLAHE(clipLimit=a.clahe, tileGridSize=(8, 8)).apply(g)
cv2.imwrite(a.out, g)
meta = {"source": os.path.basename(a.src), "size": [int(im.shape[1]), int(im.shape[0])],
        "descreen_sigma": a.descreen, "clahe_clip": a.clahe, "nlm_h": a.denoise,
        "percentiles": [float(lo), float(hi)], "generative": False}
with open(os.path.splitext(a.out)[0] + "_restore.json", "w") as f:
    json.dump(meta, f, indent=2)
print(json.dumps(meta))
