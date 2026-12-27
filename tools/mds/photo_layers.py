#!/usr/bin/env python3
"""MDS photo_layers — split a still photo into animation layers for the MDS `photo` module.

Outputs (in --out DIR, file stem = --name):
  <name>_full.jpg      the (resized) original, for prints/collages
  <name>_plate.jpg     clean background plate (subject removed: OpenCV TELEA inpaint of the dilated mask, or blurred fill)
  <name>_subject.webp  subject cutout, RGBA, SAME SIZE as the plate (layers align 1:1, no offsets to track)
  <name>_mask.png      8-bit subject alpha (for masks / debugging)
  <name>_depth.png     optional depth heuristic (white = near): vertical ground gradient + subject boost, blurred
  <name>.json          sizes, subject bbox (px and 0..1), face boxes (OpenCV Haar, if any), method used, source note

Segmentation: local `rembg` (u2net / isnet-general-use, ONNX on CPU, model in ~/.u2net). If rembg or the model is not
available, falls back to OpenCV GrabCut seeded with a centred rectangle (lower quality; flagged in the JSON).
One image per process (rembg sessions are heavy). Run isolated: `python3 -I tools/mds/photo_layers.py ...`.

Usage:
  python3 -I tools/mds/photo_layers.py layers IMG --out DIR --name NAME [--max-side 1600] [--model isnet-general-use]
                                       [--fallback] [--plate inpaint|blur] [--depth] [--crop-9x16]
  python3 -I tools/mds/photo_layers.py demo-assets        # rebuild the gallery demo media from the project mount

Never deforms the subject: the cutout is the original pixels with an alpha channel; nothing is warped or generated.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]

# ------------------------------------------------------------------ pure helpers (unit-tested, no model needed)

def fit_max_side(img: Image.Image, max_side: int) -> Image.Image:
    w, h = img.size
    s = max_side / max(w, h)
    if s >= 1:
        return img
    return img.resize((round(w * s), round(h * s)), Image.LANCZOS)


def crop_9x16(img: Image.Image, cx: float = 0.5) -> Image.Image:
    """Centre-crop (around horizontal fraction cx) to 9:16. Used only for landscape sources in 9:16 demos."""
    w, h = img.size
    tw = min(w, round(h * 9 / 16))
    th = min(h, round(tw * 16 / 9))
    x0 = int(max(0, min(w - tw, cx * w - tw / 2)))
    y0 = (h - th) // 2
    return img.crop((x0, y0, x0 + tw, y0 + th))


def mask_bbox(mask: np.ndarray, thr: int = 128):
    """(x, y, w, h) of mask >= thr, or None if empty."""
    ys, xs = np.where(mask >= thr)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)


def clean_mask(mask: np.ndarray, keep_largest: int = 6, min_frac: float = 0.002) -> np.ndarray:
    """Drop speckles: keep up to `keep_largest` connected components bigger than min_frac of the frame."""
    import cv2

    hard = (mask >= 128).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(hard, connectivity=8)
    if n <= 1:
        return mask
    areas = stats[1:, cv2.CC_STAT_AREA]
    order = np.argsort(-areas)
    keep = np.zeros(n, bool)
    for idx in order[:keep_largest]:
        if areas[idx] >= min_frac * mask.size:
            keep[idx + 1] = True
    if not keep.any():
        keep[order[0] + 1] = True
    sel = keep[lab]
    out = mask.copy()
    out[~sel & (mask >= 128)] = 0
    # soft edge pixels far from kept components also go
    near = cv2.dilate(sel.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    out[~near] = 0
    return out


def dilate(mask: np.ndarray, px: int) -> np.ndarray:
    import cv2

    hard = (mask >= 32).astype(np.uint8) * 255
    if px <= 0:
        return hard
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return cv2.dilate(hard, k)


def make_plate(rgb: np.ndarray, mask: np.ndarray, method: str = "inpaint", grow: int | None = None) -> np.ndarray:
    """Background plate with the subject removed. The plate sits BEHIND the cutout, so it only has to look
    plausible in the few pixels revealed by parallax; inpaint is done at reduced size for speed, then upscaled
    and composited only inside the dilated hole."""
    import cv2

    h, w = mask.shape
    grow = grow if grow is not None else max(6, round(0.012 * max(h, w)))
    hole = dilate(mask, grow)
    if method == "blur":
        small = cv2.resize(rgb, (max(8, w // 8), max(8, h // 8)), interpolation=cv2.INTER_AREA)
        hs = cv2.resize(hole, small.shape[1::-1], interpolation=cv2.INTER_NEAREST)
        filled = cv2.inpaint(small, hs, 5, cv2.INPAINT_TELEA)
        filled = cv2.GaussianBlur(filled, (0, 0), 3)
        fill = cv2.resize(filled, (w, h), interpolation=cv2.INTER_CUBIC)
    else:
        s = min(1.0, 640 / max(h, w))
        small = cv2.resize(rgb, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
        hs = (cv2.resize(hole, small.shape[1::-1], interpolation=cv2.INTER_NEAREST) > 0).astype(np.uint8) * 255
        filled = cv2.inpaint(small, hs, max(3, round(9 * s)), cv2.INPAINT_TELEA)
        fill = cv2.resize(filled, (w, h), interpolation=cv2.INTER_CUBIC)
        fill = cv2.GaussianBlur(fill, (0, 0), 1.2)
    a = cv2.GaussianBlur(hole.astype(np.float32) / 255.0, (0, 0), max(1.0, grow / 3))[..., None]
    out = rgb.astype(np.float32) * (1 - a) + fill.astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def depth_heuristic(h: int, w: int, mask: np.ndarray | None = None, horizon: float = 0.45) -> np.ndarray:
    """Cheap monocular depth guess (white = near): everything above the horizon is far, the floor gets nearer towards
    the bottom, the subject is lifted to the depth of its feet. Good enough to drive 2-3 parallax planes; not metric."""
    import cv2

    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    g = np.clip((y - horizon) / (1 - horizon), 0, 1) * 0.75 + 0.1
    d = np.repeat(g, w, axis=1)
    if mask is not None and mask.max() > 0:
        bb = mask_bbox(mask)
        if bb:
            feet = (bb[1] + bb[3]) / h
            near = min(1.0, max(0.1, (feet - horizon) / (1 - horizon) * 0.75 + 0.25))
            m = mask.astype(np.float32) / 255.0
            d = d * (1 - m) + near * m
    d = cv2.GaussianBlur(d, (0, 0), max(2.0, 0.01 * max(h, w)))
    return np.clip(d * 255, 0, 255).astype(np.uint8)


def detect_faces(rgb: np.ndarray) -> list[list[int]]:
    """Frontal faces via OpenCV Haar (bundled with opencv). Returns [x, y, w, h] list; empty if none / unavailable."""
    try:
        import cv2

        path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
        cc = cv2.CascadeClassifier(path)
        if cc.empty():
            return []
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        m = max(24, round(min(gray.shape) * 0.03))
        faces = cc.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(m, m))
        return [[int(v) for v in f] for f in faces]
    except Exception:
        return []


def build_meta(name: str, size: tuple[int, int], bbox, faces, method: str, source: str, credit: str | None) -> dict:
    w, h = size
    meta = {
        "name": name,
        "width": w,
        "height": h,
        "aspect": round(w / h, 5),
        "method": method,
        "files": {k: f"{name}_{k}{ext}" for k, ext in (("full", ".jpg"), ("plate", ".jpg"), ("subject", ".webp"), ("mask", ".png"), ("depth", ".png"))},
        "subject_bbox": None,
        "subject_bbox_norm": None,
        "faces": faces,
        "faces_norm": [[round(f[0] / w, 4), round(f[1] / h, 4), round(f[2] / w, 4), round(f[3] / h, 4)] for f in faces],
        "source": source,
    }
    if credit:
        meta["credit"] = credit
    if bbox:
        x, y, bw, bh = bbox
        meta["subject_bbox"] = [x, y, bw, bh]
        meta["subject_bbox_norm"] = [round(x / w, 4), round(y / h, 4), round(bw / w, 4), round(bh / h, 4)]
        # protected head zone estimate (standing figure: top ~14 % of the bbox), used when Haar finds no face
        hh = round(bh * 0.14)
        meta["head_box_est_norm"] = [round(x / w, 4), round(y / h, 4), round(bw / w, 4), round(hh / h, 4)]
    return meta


# ------------------------------------------------------------------ segmentation

def segment_rembg(img: Image.Image, model: str) -> np.ndarray:
    from rembg import new_session, remove  # noqa: WPS433 (heavy import only here)

    sess = new_session(model)
    m = remove(img, session=sess, only_mask=True, post_process_mask=True)
    return np.array(m.convert("L"))


def segment_grabcut(rgb: np.ndarray) -> np.ndarray:
    import cv2

    h, w = rgb.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    rect = (int(w * 0.18), int(h * 0.08), int(w * 0.64), int(h * 0.86))
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mask, rect, bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    return cv2.GaussianBlur(m, (0, 0), 1.0)


# ------------------------------------------------------------------ commands

def cmd_layers(a) -> dict:
    img = Image.open(a.image).convert("RGB")
    if a.crop_9x16:
        img = crop_9x16(img, a.crop_cx)
    img = fit_max_side(img, a.max_side)
    rgb = np.array(img)
    method = "grabcut-fallback"
    mask = None
    if not a.fallback:
        try:
            mask = segment_rembg(img, a.model)
            method = f"rembg:{a.model}"
        except Exception as e:  # rembg missing, model missing, onnx error
            print(f"[photo_layers] rembg unavailable ({e.__class__.__name__}: {e}); using GrabCut fallback", file=sys.stderr)
    if mask is None:
        mask = segment_grabcut(rgb)
    mask = clean_mask(mask, keep_largest=a.keep)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    n = a.name
    plate = make_plate(rgb, mask, a.plate)
    img.save(out / f"{n}_full.jpg", quality=a.quality, optimize=True, progressive=True)
    Image.fromarray(plate).save(out / f"{n}_plate.jpg", quality=a.quality, optimize=True, progressive=True)
    rgba = np.dstack([rgb, mask])
    bb = mask_bbox(mask)
    Image.fromarray(rgba, "RGBA").save(out / f"{n}_subject.webp", quality=a.quality, method=6)
    Image.fromarray(mask).save(out / f"{n}_mask.png", optimize=True)
    if a.depth:
        Image.fromarray(depth_heuristic(*mask.shape, mask=mask)).save(out / f"{n}_depth.png", optimize=True)
    faces = detect_faces(rgb)
    meta = build_meta(n, img.size, bb, faces, method, a.source or os.path.basename(a.image), a.credit)
    if not a.depth:
        meta["files"].pop("depth")
    (out / f"{n}.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k: meta[k] for k in ("name", "width", "height", "method", "subject_bbox", "faces")}))
    return meta


DEMO_OUT = ROOT / "template/public/mds/photo/local"
MOUNT = Path("/mnt/project-files")
DEMO = [
    # name, source, ffmpeg seek (None = still), extra args
    ("founder-a", MOUNT / "Video2_Alfred.MP4", 5.0, ["--keep", "1"]),
    ("founder-b", MOUNT / "Video2_Adria1_4 (1).MP4", 2.0, ["--keep", "1"]),
    ("archive-1922", MOUNT / "E2A_1922_HISTORICAL_PHOTO_ANIMATION/02_RESTORED/E2A_1922_restored_working.png", None,
     ["--credit", "Archive photo, 1922 · owner upload · rights unverified"]),
]


def cmd_demo_assets(a) -> None:
    """Rebuild the gallery media (gitignored: people/archive images are not committed to the public repo)."""
    DEMO_OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path("/tmp/mds_photo_src")
    tmp.mkdir(exist_ok=True)
    for name, src, seek, extra in DEMO:
        if seek is not None:
            still = tmp / f"{name}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(seek), "-i", str(src), "-frames:v", "1", str(still)], check=True)
        else:
            still = src
        # one image per process (rembg memory), isolated interpreter
        subprocess.run([sys.executable, "-I", __file__, "layers", str(still), "--out", str(DEMO_OUT), "--name", name,
                        "--max-side", str(a.max_side), "--depth", "--source", f"{src.name}" + (f" @ {seek}s" if seek is not None else "")] + extra,
                       check=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    l = sp.add_parser("layers")
    l.add_argument("image")
    l.add_argument("--out", required=True)
    l.add_argument("--name", required=True)
    l.add_argument("--max-side", type=int, default=1600)
    l.add_argument("--model", default="isnet-general-use")
    l.add_argument("--fallback", action="store_true", help="skip rembg, use GrabCut")
    l.add_argument("--plate", choices=["inpaint", "blur"], default="inpaint")
    l.add_argument("--depth", action="store_true")
    l.add_argument("--crop-9x16", action="store_true")
    l.add_argument("--crop-cx", type=float, default=0.5)
    l.add_argument("--keep", type=int, default=6, help="max connected subject blobs kept (1 = main subject only)")
    l.add_argument("--quality", type=int, default=80)
    l.add_argument("--source", default=None)
    l.add_argument("--credit", default=None)
    d = sp.add_parser("demo-assets")
    d.add_argument("--max-side", type=int, default=1920)
    a = p.parse_args(argv)
    if a.cmd == "layers":
        cmd_layers(a)
    else:
        cmd_demo_assets(a)


if __name__ == "__main__":
    main()
