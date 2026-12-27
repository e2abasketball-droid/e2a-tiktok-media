#!/usr/bin/env python3
"""E2A MDS v1 — art-direction audit for stills or sampled video frames (Impeccable adapted to vertical video).

Automatic, explainable measurements (0-100 per criterion, with reasons) + a markdown checklist for the human / Claude
visual pass. The numbers catch mechanical problems (off-brand neon, banding, clutter, safe-zone and contrast
violations, distorted logo); taste (hierarchy, originality, "template look?") stays a human judgement.

Usage:
  python3 tools/mds/mds_art_audit.py still.png [more.png ...] [--layout layout.json] [--json out.json] [--md out.md]
  python3 tools/mds/mds_art_audit.py video.mp4 --frames 8          # samples 8 frames evenly
Layout JSON (optional, pixel coords at the source resolution):
  {"boxes": [{"kind": "text|title|subtitle|logo|subject|ball|face|player|rim", "x":..,"y":..,"w":..,"h":..,
              "fg": "#FFFFFF", "bg": "#0B1C3D", "t_start": 0.0, "t_end": 2.0, "id": "title1"}]}
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image

try:
    from scipy import ndimage as ndi
except Exception:  # pragma: no cover
    ndi = None

BRAND = {"navy": "#0B1C3D", "gold": "#C9A24D", "goldDeep": "#A9842F", "goldLight": "#E2C47F", "white": "#FFFFFF",
         "error": "#D64545", "open": "#3FBF8A"}
SAFE_9x16 = {"top": 230, "bottom": 470, "left": 64, "right": 150}
SAFE_16x9 = {"top": 54, "bottom": 90, "left": 96, "right": 96}
LOGO_ASPECT = 873 / 759
TEXT_KINDS = {"text", "title", "subtitle", "label", "logo", "cta", "chip"}
SUBJECT_KINDS = {"subject", "ball", "face", "player", "rim", "advantage"}
AW = 540  # analysis width (frames are resized to this; layout coords are scaled)

WEIGHTS = {"palette": 1.5, "neon": 1.0, "banding": 0.7, "clutter": 1.2, "negative_space": 1.0, "contrast": 1.3,
           "safe_zone": 1.5, "balance": 0.6, "saturation": 0.8, "elements": 1.0, "logo": 1.0, "overlap": 1.5}


def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def rgb_to_hsv(a: np.ndarray):
    a = a.astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    h = np.zeros_like(mx)
    m = d > 1e-6
    rc = np.where(m, (mx - r) / np.maximum(d, 1e-6), 0)
    gc = np.where(m, (mx - g) / np.maximum(d, 1e-6), 0)
    bc = np.where(m, (mx - b) / np.maximum(d, 1e-6), 0)
    h = np.where(r == mx, bc - gc, np.where(g == mx, 2.0 + rc - bc, 4.0 + gc - rc))
    h = (h / 6.0) % 1.0 * 360.0
    return np.where(m, h, 0), s, mx


def luminance(rgb) -> np.ndarray:
    c = np.asarray(rgb, dtype=np.float32) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contrast_ratio(fg, bg) -> float:
    l1, l2 = float(luminance(np.array(fg))), float(luminance(np.array(bg)))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def brand_hues():
    out = []
    for k, v in BRAND.items():
        h, s, val = rgb_to_hsv(hex_rgb(v)[None, None, :])
        if s[0, 0] > 0.2:
            out.append((k, float(h[0, 0])))
    return out


def hue_dist(h, ref):
    d = np.abs(h - ref) % 360
    return np.minimum(d, 360 - d)


# ----------------------------------------------------------------------------- frame loading
def load_frames(paths: list[str], n_frames: int):
    """Return list of (label, rgb uint8 at analysis width, scale = analysis/source, (srcW, srcH), t)."""
    frames = []
    for p in paths:
        if pathlib.Path(p).suffix.lower() in (".mp4", ".mov", ".webm", ".mkv", ".m4v"):
            frames += sample_video(p, n_frames)
        else:
            im = Image.open(p).convert("RGB")
            W, H = im.size
            s = AW / W
            frames.append((pathlib.Path(p).name, np.asarray(im.resize((AW, round(H * s)), Image.BILINEAR)), s, (W, H), None))
    return frames


def probe(path: str) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True)
    d = json.loads(out.stdout)
    st = d["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    return {"w": int(st["width"]), "h": int(st["height"]), "fps": float(num) / float(den), "dur": float(d["format"]["duration"])}


def sample_video(path: str, n: int):
    info = probe(path)
    W, H = info["w"], info["h"]
    s = AW / W
    h = round(H * s) // 2 * 2
    res = []
    for k in range(n):
        t = info["dur"] * (k + 0.5) / n
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={AW}:{h}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        if len(raw) == AW * h * 3:
            res.append((f"{pathlib.Path(path).name}@{t:.2f}s", np.frombuffer(raw, np.uint8).reshape(h, AW, 3), s, (W, H), t))
    return res


# ----------------------------------------------------------------------------- criteria
def crit(score, reasons, **metrics):
    return {"score": int(round(max(0, min(100, score)))), "reasons": reasons, "metrics": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in metrics.items()}}


def c_palette(hsv):
    h, s, v = hsv
    sat = (s > 0.45) & (v > 0.30)
    frac_sat = float(sat.mean())
    if frac_sat < 0.002:
        return crit(100, ["almost no saturated colour: brand neutral (navy/white/gold-safe)"], saturated=frac_sat, off_brand=0.0)
    near = np.zeros_like(sat)
    for name, ref in brand_hues():
        tol = 14 if name in ("error", "open") else 16
        near |= hue_dist(h, ref) < tol
    navyish = (hue_dist(h, 220) < 25) & (v < 0.45)
    off = sat & ~near & ~navyish
    frac_off = float(off.mean())
    red = float((sat & (hue_dist(h, 0) < 14)).mean())
    reasons = []
    score = 100 - 900 * frac_off
    if frac_off > 0.01:
        hues = h[off]
        dom = int(np.median(hues)) if hues.size else 0
        reasons.append(f"{frac_off * 100:.1f}% of the frame is saturated colour outside the brand hues (median hue {dom}°)")
    if red > 0.02:
        reasons.append(f"red covers {red * 100:.1f}% of the frame: red is reserved for defence errors (small marks only)")
        score -= 15
    if not reasons:
        reasons.append("saturated colour stays on brand hues (gold / navy / tactical accents)")
    return crit(score, reasons, saturated=frac_sat, off_brand=frac_off, red=red)


def c_neon(hsv):
    h, s, v = hsv
    neon = (s > 0.75) & (v > 0.88)
    gold = hue_dist(h, 41) < 12
    frac = float((neon & ~gold).mean())
    score = 100 - 2500 * max(0.0, frac - 0.002)
    return crit(score, [f"neon (very saturated + very bright) area {frac * 100:.2f}%" + (" — excess neon" if frac > 0.01 else " — fine")], neon=frac)


def c_banding(gray):
    """Scan rows; split at hard edges; a long edge-free segment whose level still changes is a gradient.
    Banding = gradient segment made of wide flat bands with visible (>= 1.5 level) steps."""
    g = gray.astype(np.float32)
    W = g.shape[1]
    grad_px = band_px = 0
    widths = []
    n_rows = 0
    for y in range(0, g.shape[0], 4):
        n_rows += 1
        row = g[y]
        edges = np.nonzero(np.abs(np.diff(row)) >= 6)[0]
        cuts = np.concatenate([[0], edges + 1, [W]])
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            seg = row[s0:s1]
            if seg.size < 60:
                continue
            rng = float(seg.max() - seg.min())
            if rng < 6:
                continue  # flat colour, not a gradient
            grad_px += seg.size
            steps = np.nonzero(np.diff(np.round(seg)) != 0)[0]
            w = seg.size / (steps.size + 1)
            step = rng / (steps.size + 1)
            widths.append(w)
            if w > 8 and 1.5 <= step <= 8:
                band_px += seg.size
    tot = max(1, n_rows * W)
    frac_grad, frac_band = grad_px / tot, band_px / tot
    reasons = []
    score = 100 - 250 * frac_band
    if frac_band > 0.05:
        reasons.append(f"visible banding over {frac_band * 100:.0f}% of the frame (bands ~{np.median(widths) / AW * 1080:.0f}px wide): "
                       "use a finer gradient / light dither, or a flat colour")
    if frac_grad > 0.5:
        reasons.append(f"{frac_grad * 100:.0f}% of the frame is a smooth gradient: check it is not a generic decorative gradient")
        score -= 15
    if not reasons:
        reasons.append("no visible banding / decorative gradient")
    return crit(score, reasons, gradient_area=frac_grad, banding_area=frac_band)


def sobel_mag(gray):
    g = gray.astype(np.float32)
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    return np.hypot(gx, gy)


def text_components(gray, mag):
    """Count text-like components: small, high-contrast blobs with glyph-like size/aspect."""
    if ndi is None:
        return None, []
    edges = mag > 60
    dil = ndi.binary_dilation(edges, iterations=1)
    lab, n = ndi.label(dil)
    if n == 0:
        return 0, []
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(dil, lab, index=np.arange(1, n + 1))
    H, W = gray.shape
    comps = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if 4 <= h <= H * 0.12 and 2 <= w <= W * 0.5 and sizes[i] >= 8:
            fill = sizes[i] / float(h * w)
            if 0.15 < fill < 0.9:
                comps.append((sl[1].start, sl[0].start, w, h))
    return len(comps), comps


def c_clutter(mag, n_text):
    dens = float((mag > 40).mean())
    score = 100 - max(0.0, dens - 0.06) * 600
    reasons = [f"edge density {dens * 100:.1f}%" + (" — busy frame" if dens > 0.14 else "")]
    if n_text is not None and n_text > 120:
        score -= min(30, (n_text - 120) / 6)
        reasons.append(f"{n_text} text-like marks: too much text on screen for a phone")
    return crit(score, reasons, edge_density=dens, text_marks=n_text if n_text is not None else -1)


def c_negative_space(gray, mag):
    H, W = gray.shape
    bs = 12
    hh, ww = H // bs, W // bs
    m = mag[:hh * bs, :ww * bs].reshape(hh, bs, ww, bs).mean((1, 3))
    quiet = float((m < 6).mean())
    if quiet < 0.25:
        sc, why = 40 + quiet * 200, f"only {quiet * 100:.0f}% quiet area: crowded, no breathing room"
    elif quiet > 0.97:
        sc, why = 70, f"{quiet * 100:.0f}% quiet area: almost empty frame (fine for a hold, not for a content beat)"
    else:
        sc, why = 100, f"{quiet * 100:.0f}% quiet area: healthy negative space"
    return crit(sc, [why], quiet=quiet)


def c_balance(gray, mag, sat):
    wgt = mag / (mag.mean() + 1e-6) + sat * 2
    H, W = gray.shape
    tot = wgt.sum() + 1e-6
    ys, xs = np.mgrid[0:H, 0:W]
    cx = float((wgt * xs).sum() / tot) / W - 0.5
    cy = float((wgt * ys).sum() / tot) / H - 0.5
    off = math.hypot(cx, cy * 0.6)
    score = 100 if off < 0.18 else 100 - (off - 0.18) * 300
    why = f"visual weight centroid offset ({cx:+.2f}, {cy:+.2f})" + (" — strongly lopsided" if off > 0.3 else
                                                                      " — asymmetric but balanced" if off > 0.08 else " — centred")
    return crit(score, [why], cx=cx, cy=cy)


def c_saturation(hsv):
    h, s, v = hsv
    vis = v > 0.45  # dark pixels (navy) have high HSV saturation but read as dark, not vivid
    mean_s = float(s[vis].mean()) if vis.any() else 0.0
    over = float(((s > 0.85) & (v > 0.5)).mean())
    score = 100 - max(0.0, mean_s - 0.45) * 200 - max(0.0, over - 0.05) * 300
    return crit(score, [f"mean saturation {mean_s:.2f}, oversaturated area {over * 100:.1f}%" +
                        (" — oversaturated" if score < 75 else "")], mean_sat=mean_s, over=over)


def c_elements(n_blobs):
    if n_blobs is None:
        return crit(80, ["element count not measured (scipy missing)"])
    score = 100 if n_blobs <= 6 else 100 - (n_blobs - 6) * 8
    return crit(score, [f"{n_blobs} distinct graphic blocks" + (" — too many elements competing" if n_blobs > 8 else "")], blocks=n_blobs)


def graphic_blocks(gray, mag):
    """Distinct large blocks (cards, titles, panels): coarse dilation of edges, count components > 0.4% of frame."""
    if ndi is None:
        return None
    m = ndi.binary_closing(mag > 50, iterations=6)
    lab, n = ndi.label(m)
    if n == 0:
        return 0
    sizes = ndi.sum(m, lab, index=np.arange(1, n + 1))
    return int((sizes > 0.004 * m.size).sum())


# ----------------------------------------------------------------------------- layout-based criteria
def frame_boxes(layout, t):
    out = []
    for b in (layout or {}).get("boxes", []):
        if t is not None and ("t_start" in b or "t_end" in b):
            if not (b.get("t_start", -1e9) <= t < b.get("t_end", 1e9)):
                continue
        out.append(b)
    return out


def safe_rect(W, H):
    s = SAFE_9x16 if H > W else SAFE_16x9
    return s["left"], s["top"], W - s["right"], H - s["bottom"]


def c_safe_zone(boxes, W, H, comps, scale):
    x0, y0, x1, y1 = safe_rect(W, H)
    bad = []
    for b in boxes:
        if b.get("kind") not in TEXT_KINDS:
            continue
        if b["x"] < x0 or b["y"] < y0 or b["x"] + b["w"] > x1 or b["y"] + b["h"] > y1:
            bad.append(b.get("id", b.get("kind")))
    if boxes:
        score = 100 - 35 * len(bad)
        why = [f"outside the IG/TikTok safe zone: {bad}"] if bad else ["all text/logo boxes inside the safe zone"]
        return crit(score, why, violations=len(bad), source="layout")
    # estimate from text-like marks found in the unsafe bands
    if not comps:
        return crit(90, ["no layout given; no text-like marks detected in UI zones (estimate)"], source="estimate")
    out = 0
    for (x, y, w, h) in comps:
        X, Y = (x + w / 2) / scale, (y + h / 2) / scale
        if X < x0 or X > x1 or Y < y0 or Y > y1:
            out += 1
    frac = out / max(1, len(comps))
    score = 100 - max(0, frac - 0.05) * 200
    return crit(score, [f"no layout: {out}/{len(comps)} text-like marks fall in platform UI zones (estimate)"], source="estimate", marks_outside=out)


def c_contrast(boxes, img, scale):
    res = []
    for b in boxes:
        if b.get("kind") not in TEXT_KINDS - {"logo"}:
            continue
        if b.get("fg") and b.get("bg"):
            cr = contrast_ratio(hex_rgb(b["fg"]), hex_rgb(b["bg"]))
            src = "declared"
        else:
            x, y, w, h = [int(round(b[k] * scale)) for k in ("x", "y", "w", "h")]
            crop = img[max(0, y):y + h, max(0, x):x + w].reshape(-1, 3).astype(np.float32)
            if crop.shape[0] < 16:
                continue
            L = luminance(crop)
            thr = np.median(L)
            hi, lo = crop[L > thr], crop[L <= thr]
            if not len(hi) or not len(lo):
                continue
            # text = minority cluster; compare 90th vs 10th percentile colour
            fg = np.percentile(crop, 92, axis=0) if len(hi) < len(lo) else np.percentile(crop, 8, axis=0)
            bg = np.median(lo if len(hi) < len(lo) else hi, axis=0)
            cr = contrast_ratio(fg, bg)
            src = "estimated"
        large = b.get("h", 0) >= 48 or b.get("kind") in ("title",)
        need = 3.0 if large else 4.5
        res.append((b.get("id", b.get("kind")), cr, need, src))
    if not res:
        return crit(85, ["no text boxes given: contrast not measured (pass --layout with text boxes)"], measured=0)
    fails = [r for r in res if r[1] < r[2]]
    score = 100 - 30 * len(fails)
    reasons = [f"{i}: {cr:.1f}:1 (needs {need}:1, {src})" for i, cr, need, src in res]
    return crit(score, reasons, measured=len(res), fails=len(fails))


def c_overlap(boxes):
    txt = [b for b in boxes if b.get("kind") in TEXT_KINDS]
    sub = [b for b in boxes if b.get("kind") in SUBJECT_KINDS]
    hits = []
    for a in txt:
        for s in sub:
            ix = max(0, min(a["x"] + a["w"], s["x"] + s["w"]) - max(a["x"], s["x"]))
            iy = max(0, min(a["y"] + a["h"], s["y"] + s["h"]) - max(a["y"], s["y"]))
            if ix * iy > 0.02 * s["w"] * s["h"]:
                hits.append(f"{a.get('id', a['kind'])} covers {s.get('id', s['kind'])} ({100 * ix * iy / (s['w'] * s['h']):.0f}%)")
    if not sub:
        return crit(100, ["no subject boxes given"], measured=0)
    return crit(100 - 40 * len(hits), hits or ["text never covers ball/players/rim/faces"], overlaps=len(hits))


def c_logo(boxes):
    logos = [b for b in boxes if b.get("kind") == "logo"]
    if not logos:
        return crit(100, ["no logo box given"], measured=0)
    bad = []
    for b in logos:
        ar = b["w"] / b["h"]
        if abs(ar / LOGO_ASPECT - 1) > 0.03:
            bad.append(f"{b.get('id', 'logo')} aspect {ar:.3f} vs 873/759={LOGO_ASPECT:.3f} ({(ar / LOGO_ASPECT - 1) * 100:+.1f}%) — distorted")
    return crit(100 - 60 * len(bad), bad or [f"logo aspect within 3% of {LOGO_ASPECT:.3f}"], distorted=len(bad))


# ----------------------------------------------------------------------------- audit
def audit_frame(label, img, scale, src_wh, t, layout):
    W, H = src_wh
    gray = (0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]).astype(np.float32)
    hsv = rgb_to_hsv(img)
    mag = sobel_mag(gray)
    n_text, comps = text_components(gray, mag)
    boxes = frame_boxes(layout, t)
    C = {
        "palette": c_palette(hsv), "neon": c_neon(hsv), "banding": c_banding(gray), "clutter": c_clutter(mag, n_text),
        "negative_space": c_negative_space(gray, mag), "contrast": c_contrast(boxes, img, scale),
        "safe_zone": c_safe_zone(boxes, W, H, comps, scale), "balance": c_balance(gray, mag, hsv[1]),
        "saturation": c_saturation(hsv), "elements": c_elements(graphic_blocks(gray, mag)), "logo": c_logo(boxes),
        "overlap": c_overlap(boxes),
    }
    tot = sum(WEIGHTS[k] * v["score"] for k, v in C.items()) / sum(WEIGHTS.values())
    worst = min(v["score"] for v in C.values())
    severe = sum(1 for v in C.values() if v["score"] < 30)
    status = "FAIL" if (tot < 55 or severe >= 2) else ("WARN" if (tot < 75 or worst < 50) else "PASS")
    return {"frame": label, "t": t, "size": [W, H], "score": int(round(tot)), "status": status, "criteria": C}


CHECKLIST = [
    ("Hierarchy", "Main info > secondary > subtitles > auxiliary readable in 1 s at 360 px width?"),
    ("Alignment", "Edges share a grid; nothing 'almost' aligned?"),
    ("Spacing", "Tight groups, generous separation; more space above a title than below?"),
    ("Typography", "Barlow system only, <= 2 weights per frame, no giant text without function, tracking >= -0.04em?"),
    ("Colour", "Navy/gold/white; red only on a defence error; no neon, no generic gradient?"),
    ("Originality", "Would this frame look E2A without the logo? Not a stock template?"),
    ("Natural animation", "Entrances decelerate, exits accelerate (~70 %), nothing linear in space, <= 3 things moving?"),
    ("Narrative clarity", "Does every graphic answer what the voice says right now? One idea at a time?"),
    ("Unnecessary complexity", "Can one element be removed without losing meaning? (then remove it)"),
    ("Template look?", "Eyebrow kickers, 01/02 numbers, glass cards, hard offset shadows, emoji icons, glow halos?"),
    ("Basketball first", "Ball, players, rim, faces and the advantage fully visible?"),
]


def to_markdown(rep) -> str:
    L = [f"# Art-direction audit — {rep['summary']['status']} ({rep['summary']['score']}/100)", "",
         f"Frames: {len(rep['frames'])} · worst frame: {rep['summary']['worst_frame']} ({rep['summary']['worst_score']})", "",
         "| frame | score | status | lowest criteria |", "|---|---|---|---|"]
    for f in rep["frames"]:
        low = sorted(f["criteria"].items(), key=lambda kv: kv[1]["score"])[:3]
        L.append(f"| {f['frame']} | {f['score']} | {f['status']} | " + ", ".join(f"{k} {v['score']}" for k, v in low) + " |")
    L += ["", "## Findings (score < 80)"]
    seen = False
    for f in rep["frames"]:
        for k, v in f["criteria"].items():
            if v["score"] < 80:
                seen = True
                L.append(f"- **{f['frame']} · {k} {v['score']}**: " + "; ".join(v["reasons"]))
    if not seen:
        L.append("- none")
    L += ["", "## Human / Claude visual pass (tick each after looking at the stills at phone size)"]
    L += [f"- [ ] **{a}** — {q}" for a, q in CHECKLIST]
    L += ["", "Automatic scores measure mechanics, not taste. The owner's viewing is the final gate."]
    return "\n".join(L) + "\n"


def audit(paths, layout=None, n_frames=8) -> dict:
    frames = load_frames(paths, n_frames)
    res = [audit_frame(*f, layout) for f in frames]
    if not res:
        raise SystemExit("no frames decoded")
    worst = min(res, key=lambda r: r["score"])
    agg = {k: int(round(np.mean([r["criteria"][k]["score"] for r in res]))) for k in WEIGHTS}
    st = "FAIL" if any(r["status"] == "FAIL" for r in res) else ("WARN" if any(r["status"] == "WARN" for r in res) else "PASS")
    return {"schema": "mds-art-audit/1", "inputs": paths,
            "summary": {"status": st, "score": int(round(np.mean([r["score"] for r in res]))), "worst_frame": worst["frame"],
                        "worst_score": worst["score"], "criteria_mean": agg},
            "frames": res, "checklist": [{"item": a, "question": q} for a, q in CHECKLIST]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--layout")
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    layout = json.loads(pathlib.Path(a.layout).read_text()) if a.layout else None
    rep = audit(a.inputs, layout, a.frames)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(rep, indent=1))
    md = to_markdown(rep)
    if a.md:
        pathlib.Path(a.md).write_text(md)
    print(md)
    return 0 if rep["summary"]["status"] != "FAIL" else 2


if __name__ == "__main__":
    sys.exit(main())
