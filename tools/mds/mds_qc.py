#!/usr/bin/env python3
"""E2A MDS v1 — automatic video QC (fast, ffmpeg/ffprobe + numpy, frames decoded small as uint8).

Checks (each PASS / WARN / FAIL with a value and a reason):
  format      resolution, fps, pix_fmt, codec, duration (vs profile), audio present, A/V duration match
  black       black frames (single black frames mid-video = FAIL; fades at the very start/end tolerated)
  frozen      unintended frozen spans (declare intentional freezes in layout "freezes": [[t0,t1],...]); stutter repeats
  flicker     global mean-luma spikes + local block flicker (8x8 grid oscillation)
  artefact    single-frame transition artefacts (frame unlike both neighbours that match each other: white/tiled frames)
  loudness    integrated -14 LUFS +-1 LU, true peak <= -1 dBTP (ffmpeg ebur128)
  clipping    runs of >= 3 full-scale samples
  silence     silent spans > max silence (profile, default 2.9 s)
  ending      cut-off ending (loud audio in the last 50 ms / video still mid-motion on the last frame)
  layout      (with --layout) text off-screen / outside safe zone, text over subjects, minimum reading time, too-fast animations
  colour      Lab colour-cast drift between shots (a*b* delta E)
  compare     (with --compare) per-frame PSNR / SSIM vs another render, identical frames (determinism or trial check)

Usage:
  python3 tools/mds/mds_qc.py video.mp4 [--profile tactical] [--layout layout.json] [--compare other.mp4 --expect-same|--expect-different]
                              [--expect 1080x1920] [--fps 30] [--json out.json] [--md out.md]
Exit code: 0 PASS/WARN, 2 FAIL.

Layout JSON (pixel coords at the video resolution, times in seconds):
  {"boxes": [{"id": "t1", "kind": "title|text|subtitle|label|logo|subject|ball|face|player|rim", "x":..,"y":..,"w":..,"h":..,
              "t_start": 1.0, "t_end": 2.5, "text": "SECOND READ", "anim_in_frames": 11, "anim_out_frames": 8, "travel_px": 120}],
   "freezes": [[12.0, 13.2]]}
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

SAFE_9x16 = {"top": 230, "bottom": 470, "left": 64, "right": 150}
SAFE_16x9 = {"top": 54, "bottom": 90, "left": 96, "right": 96}
TEXT_KINDS = {"text", "title", "subtitle", "label", "logo", "cta", "chip"}
SUBJECT_KINDS = {"subject", "ball", "face", "player", "rim", "advantage"}
READ_WPS = 3.0  # comfortable on-screen reading speed (words/s) for short phone text
MIN_TEXT_S = 0.7
MIN_ANIM_FRAMES = 4  # DUR.micro in template/src/mds/core/tokens.ts
MAX_PX_PER_FRAME = 1080 / 3 / 7  # 1/3 rule: a third of the screen in no less than DUR.quick (7 frames)


# ----------------------------------------------------------------------------- io
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, check=True, **kw)


def probe(path: str) -> dict:
    d = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,duration,sample_rate,channels,nb_frames"
                        ":format=duration", "-of", "json", path], text=True).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if v is None:
        raise SystemExit(f"{path}: no video stream")
    num, den = v["r_frame_rate"].split("/")
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": float(num) / float(den), "pix_fmt": v.get("pix_fmt"),
            "vcodec": v.get("codec_name"), "vdur": float(v.get("duration") or d["format"]["duration"]),
            "dur": float(d["format"]["duration"]), "audio": a is not None,
            "adur": float(a.get("duration") or 0) if a else 0.0, "sr": int(a["sample_rate"]) if a else 0,
            "channels": int(a.get("channels", 0)) if a else 0, "acodec": a.get("codec_name") if a else None}


def decode_small(path: str, info: dict, width: int = 120) -> np.ndarray:
    w = width if info["w"] <= info["h"] else int(width * 16 / 9) // 2 * 2
    h = int(round(info["h"] * w / info["w"])) // 2 * 2
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def decode_audio(path: str, sr: int) -> np.ndarray:
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "s16le", "-acodec", "pcm_s16le", "-ac", "2", "-ar", str(sr), "-"]).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2)


def ebur128(path: str) -> dict:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = p.stderr[p.stderr.rfind("Summary:"):]
    I = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", txt)
    tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", txt, re.S)
    lra = re.search(r"LRA:\s+([\d.]+) LU", txt)
    f = lambda m: (float(m.group(1)) if m and m.group(1) != "-inf" else -math.inf)
    return {"I": f(I), "TP": f(tp), "LRA": f(lra)}


# ----------------------------------------------------------------------------- helpers
def check(cid, status, value, detail, **extra):
    return {"id": cid, "status": status, "value": value, "detail": detail, **extra}


def runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """[start, end) index runs where mask is True."""
    if not mask.size:
        return []
    m = np.concatenate([[False], mask.astype(bool), [False]])
    d = np.diff(m.astype(np.int8))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def in_spans(t: float, spans) -> bool:
    return any(a - 0.05 <= t <= b + 0.05 for a, b in spans)


def to_lab(rgb: np.ndarray) -> np.ndarray:
    c = rgb.astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


# ----------------------------------------------------------------------------- video checks
def c_format(info, profile, expect, fps_expect):
    out = []
    W, H = info["w"], info["h"]
    if expect:
        ew, eh = map(int, expect.lower().split("x"))
        ok = (W, H) == (ew, eh)
    else:
        aspects = (profile or {}).get("aspects", ["9:16"])
        targets = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
        ok = (W, H) in [targets[a] for a in aspects if a in targets]
        ew, eh = targets[aspects[0]]
    out.append(check("format.resolution", "PASS" if ok else "FAIL", f"{W}x{H}", "matches the target" if ok else f"expected {ew}x{eh}"))
    fe = fps_expect or 30
    out.append(check("format.fps", "PASS" if abs(info["fps"] - fe) < 0.01 else "FAIL", round(info["fps"], 3), f"expected {fe}"))
    pf = info["pix_fmt"]
    out.append(check("format.pix_fmt", "PASS" if pf == "yuv420p" else ("WARN" if pf == "yuvj420p" else "FAIL"), pf,
                     "yuv420p required by IG/TikTok" + (" (yuvj420p = full range: accepted, but re-encode to yuv420p for consistency)" if pf == "yuvj420p" else "")))
    out.append(check("format.codec", "PASS" if info["vcodec"] == "h264" else "WARN", info["vcodec"], "h264 expected for delivery"))
    if profile:
        lo, hi = profile["duration_s"]
        st = "PASS" if lo <= info["dur"] <= hi else "WARN"
        out.append(check("format.duration", st, round(info["dur"], 2), f"profile range {lo}-{hi} s"))
    else:
        out.append(check("format.duration", "PASS", round(info["dur"], 2), "no profile range"))
    if not info["audio"]:
        out.append(check("format.audio", "FAIL", None, "no audio stream"))
    else:
        diff = abs(info["adur"] - info["vdur"]) if info["adur"] else 0
        out.append(check("format.av_sync_length", "PASS" if diff <= 0.1 else "WARN", round(diff, 3),
                         "audio and video lengths match" if diff <= 0.1 else "audio and video lengths differ > 0.1 s"))
    return out


def c_black(frames, fps):
    luma = frames.mean(-1)
    mean, mx = luma.mean((1, 2)), np.percentile(luma.reshape(len(luma), -1), 99, axis=1)
    black = (mean < 16) & (mx < 40)
    R = runs(black)
    n = len(frames)
    edge_ok = [(a, b) for a, b in R if (a == 0 or b == n) and (b - a) / fps <= 0.5]
    bad = [(a, b) for a, b in R if (a, b) not in edge_ok]
    spans = [[round(a / fps, 2), round(b / fps, 2)] for a, b in bad]
    if bad:
        return check("black", "FAIL", len(bad), f"black frame run(s) mid-video at {spans} s", spans=spans)
    if edge_ok:
        return check("black", "PASS", 0, f"only a short black fade at the edge {[(round(a / fps, 2), round(b / fps, 2)) for a, b in edge_ok]}")
    return check("black", "PASS", 0, "no black frames")


def frame_mad(frames):
    f = frames.astype(np.int16)
    return np.abs(np.diff(f, axis=0)).mean((1, 2, 3))  # d[i] = |f[i+1]-f[i]|


def frame_changed(frames) -> np.ndarray:
    """c[i] = fraction of pixels that changed visibly (> 6 levels) between frame i and i+1 (robust to small moving objects)."""
    out = np.empty(max(0, len(frames) - 1), np.float32)
    for i in range(len(out)):
        out[i] = (np.abs(frames[i + 1].astype(np.int16) - frames[i].astype(np.int16)).max(-1) > 6).mean()
    return out


def c_frozen(frames, fps, freezes, max_s):
    d = frame_mad(frames)
    ch = frame_changed(frames)
    still = ch < 0.0005
    R = [(a, b + 1) for a, b in runs(still)]  # frame span [a, b] identical
    out = []
    bad = []
    end_hold = None
    for a, b in R:
        dur = (b - a) / fps
        t0 = a / fps
        if dur < 1.0 or in_spans(t0, freezes) or in_spans((b - 1) / fps, freezes):
            continue
        if b >= len(frames) - max(2, int(0.5 * fps)) and dur <= 5.0:
            end_hold = (round(float(t0), 2), round(float(dur), 2))  # end card / logo hold
            continue
        bad.append((round(float(t0), 2), round(float(dur), 2)))
    worst = max([x[1] for x in bad], default=0)
    st = "FAIL" if worst > max_s else ("WARN" if (worst >= 2.0 or (end_hold and end_hold[1] > max_s)) else "PASS")
    det = (f"undeclared frozen spans (start s, length s): {bad}; declare intentional freezes in layout 'freezes'" if bad
           else "no undeclared frozen span >= 1 s")
    if end_hold:
        det += f"; still end hold {end_hold} (end card? keep it <= {max_s} s and with sound)"
    out.append(check("frozen", st, worst, det, spans=bad, end_hold=end_hold))
    # stutter: an isolated repeated frame in the middle of motion
    stut = [i + 1 for i in range(1, len(ch) - 1) if still[i] and ch[i - 1] > 0.01 and ch[i + 1] > 0.01]
    out.append(check("frozen.stutter", "WARN" if len(stut) > 2 else "PASS", len(stut),
                     f"isolated duplicate frames in motion at frames {stut[:10]}" if stut else "no stutter repeats"))
    return out


def c_flicker_artefact(frames, fps):
    out = []
    n = len(frames)
    luma = frames.mean(-1)
    L = luma.mean((1, 2))
    f = frames.astype(np.int16)
    # single-frame artefact: frame i unlike i-1 and i+1, which resemble each other
    art = []
    glob_spikes = []
    for i in range(1, n - 1):
        a = np.abs(f[i] - f[i - 1]).mean()
        b = np.abs(f[i + 1] - f[i]).mean()
        c = np.abs(f[i + 1] - f[i - 1]).mean()
        if a > 12 and b > 12 and c < 0.35 * min(a, b):
            art.append(i)
        la, lb = L[i] - L[i - 1], L[i + 1] - L[i]
        if abs(la) > 4 and abs(lb) > 4 and np.sign(la) != np.sign(lb) and abs(L[i + 1] - L[i - 1]) < 0.4 * min(abs(la), abs(lb)):
            glob_spikes.append(i)
    out.append(check("artefact.single_frame", "FAIL" if art else "PASS", len(art),
                     f"single-frame artefacts at {[round(float(i) / fps, 3) for i in art[:12]]} s (frame unlike both neighbours)" if art
                     else "no single-frame transition artefacts", frames=[int(i) for i in art[:50]]))
    # local block flicker: 8x8 grid means oscillating (sign alternation) with amplitude > 10
    H, W = luma.shape[1:]
    gy, gx = H // 8, W // 8
    blk = luma[:, :gy * 8, :gx * 8].reshape(n, 8, gy, 8, gx).mean((2, 4))  # n x 8 x 8
    dl = np.diff(blk, axis=0)  # n-1
    osc = (np.abs(dl[:-1]) > 10) & (np.abs(dl[1:]) > 10) & (np.sign(dl[:-1]) != np.sign(dl[1:])) & \
          (np.abs(dl[:-1] + dl[1:]) < 0.4 * np.minimum(np.abs(dl[:-1]), np.abs(dl[1:])))
    # an oscillating block counts as flicker only if the SAME block oscillates again within 15 frames (a blink pattern);
    # isolated single oscillations are usually fast motion crossing a block edge and are only reported.
    REP = 15
    rep_frames, iso_frames = set(), set()
    for (fi, by, bx) in zip(*np.nonzero(osc)):
        f0 = fi + 1
        if f0 in art:
            continue
        col = osc[max(0, fi - REP):fi + REP + 1, by, bx]
        (rep_frames if col.sum() >= 2 else iso_frames).add(int(f0))
    iso_frames -= rep_frames
    gl_all = [i for i in glob_spikes if i not in art]
    gl = [i for i in gl_all if any(0 < abs(i - j) <= REP for j in gl_all)]
    ev = sorted(rep_frames)
    total = len(ev) + len(gl)
    st = "FAIL" if total >= 6 else ("WARN" if total >= 2 else "PASS")
    det = (f"{len(gl)} repeated global luma spikes {[round(float(i) / fps, 2) for i in gl[:8]]} s, "
           f"{len(ev)} repeated local block flicker frames {[round(float(i) / fps, 2) for i in ev[:8]]} s") if total else \
        "no repeated flicker (global or local block)"
    if iso_frames or (len(gl_all) - len(gl)):
        det += f"; isolated single oscillations (motion?) at {[round(float(i) / fps, 2) for i in sorted(iso_frames)[:6]]} s — glance at them"
    out.append(check("flicker", st, total, det, global_frames=[int(i) for i in gl[:50]], local_frames=ev[:50],
                     isolated_frames=sorted(iso_frames)[:50]))
    return out, art


def shots(frames, art):
    d = frame_mad(frames)
    cuts = [i + 1 for i in range(len(d)) if d[i] > 25 and (i + 1) not in art and i not in art]
    bounds = [0] + cuts + [len(frames)]
    return [(a, b) for a, b in zip(bounds[:-1], bounds[1:]) if b - a >= 3]


def c_colour(frames, fps, art):
    S = shots(frames, art)
    if len(S) < 2:
        return check("colour.shot_drift", "PASS", 0, f"{len(S)} shot(s): nothing to compare")
    labs = []
    for a, b in S:
        mid = frames[a:b:max(1, (b - a) // 5)]
        lab = to_lab(mid.reshape(-1, 3)[:: 7])
        labs.append(lab.mean(0))
    drifts = []
    for k in range(1, len(labs)):
        dab = float(np.hypot(*(labs[k][1:] - labs[k - 1][1:])))
        drifts.append((round(S[k][0] / fps, 2), round(dab, 1), round(float(labs[k][0] - labs[k - 1][0]), 1)))
    worst = max(x[1] for x in drifts)
    big = [x for x in drifts if x[1] > 12]
    st = "WARN" if big else "PASS"
    return check("colour.shot_drift", st, worst, (f"colour cast jumps between shots (cut s, dE_ab, dL): {big}" if big else
                                                  f"{len(S)} shots, max a*b* drift {worst} (<= 12)"), shots=len(S), drifts=drifts[:40])


# ----------------------------------------------------------------------------- audio checks
def c_audio(path, info, max_sil):
    out = []
    if not info["audio"]:
        return out, None
    lu = ebur128(path)
    I, TP = lu["I"], lu["TP"]
    st = "PASS" if abs(I + 14) <= 1 else "FAIL"
    out.append(check("loudness.integrated", st, I, "target -14 LUFS +-1 LU (owner rule 10)"))
    out.append(check("loudness.true_peak", "PASS" if TP <= -1 else "FAIL", TP, "true peak <= -1 dBTP"))
    sr = info["sr"] or 48000
    pcm = decode_audio(path, sr)
    if not len(pcm):
        out.append(check("audio.decode", "FAIL", 0, "no audio samples decoded"))
        return out, None
    full = np.abs(pcm.astype(np.int32)) >= 32766
    clip_runs = 0
    for ch in range(pcm.shape[1]):
        clip_runs += sum(1 for a, b in runs(full[:, ch]) if b - a >= 3)
    out.append(check("audio.clipping", "FAIL" if clip_runs else "PASS", clip_runs, "runs of >= 3 full-scale samples" if clip_runs else "no clipping"))
    mono = pcm.astype(np.float32).mean(1) / 32768.0
    win = int(sr * 0.05)
    nwin = len(mono) // win
    rms = np.sqrt((mono[:nwin * win].reshape(nwin, win) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    sil = db < -45
    spans = [(round(a * 0.05, 2), round((b - a) * 0.05, 2)) for a, b in runs(sil)]
    inner = [s for s in spans if s[0] > 0.0 and s[0] + s[1] < nwin * 0.05 - 0.01]
    worst = max([s[1] for s in inner], default=0.0)
    out.append(check("audio.silence", "FAIL" if worst > max_sil else "PASS", worst,
                     (f"silent spans (start s, length s) > {max_sil}: {[s for s in inner if s[1] > max_sil]}" if worst > max_sil
                      else f"no silence longer than {max_sil} s (-45 dBFS, 50 ms windows)"), spans=inner[:30]))
    # cut-off: loud final 50 ms vs the 300 ms before
    tail = db[-1] if len(db) else -99
    before = db[-7:-1].mean() if len(db) > 7 else -99
    cut = tail > -30 and tail > before - 6
    out.append(check("ending.audio", "WARN" if cut else "PASS", round(float(tail), 1),
                     "audio still loud in the last 50 ms (cut-off ending? add a 0.2-0.5 s tail/fade)" if cut else "audio ends with a tail/fade"))
    return out, db


def c_ending_video(frames, fps):
    d = frame_mad(frames)
    if len(d) < 4:
        return check("ending.video", "PASS", 0, "too short")
    last = float(d[-3:].mean())
    st = "WARN" if last > 6 else "PASS"
    return check("ending.video", st, round(last, 2), "last frames still in strong motion (cut-off? fine for a loop ending)" if st == "WARN"
                 else "video settles at the end")


# ----------------------------------------------------------------------------- layout checks
def c_layout(layout, info):
    out = []
    W, H = info["w"], info["h"]
    s = SAFE_9x16 if H > W else SAFE_16x9
    sx0, sy0, sx1, sy1 = s["left"], s["top"], W - s["right"], H - s["bottom"]
    boxes = layout.get("boxes", [])
    off, unsafe, overl, short, fast = [], [], [], [], []
    txt = [b for b in boxes if b.get("kind") in TEXT_KINDS]
    subj = [b for b in boxes if b.get("kind") in SUBJECT_KINDS]
    for b in txt:
        bid = b.get("id", b.get("text", b["kind"]))
        x0, y0, x1, y1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
            off.append(bid)
        elif x0 < sx0 or y0 < sy0 or x1 > sx1 or y1 > sy1:
            unsafe.append(bid)
        for sb in subj:
            if b.get("t_start", 0) < sb.get("t_end", 1e9) and sb.get("t_start", 0) < b.get("t_end", 1e9):
                ix = max(0, min(x1, sb["x"] + sb["w"]) - max(x0, sb["x"]))
                iy = max(0, min(y1, sb["y"] + sb["h"]) - max(y0, sb["y"]))
                if ix * iy > 0.02 * sb["w"] * sb["h"]:
                    overl.append(f"{bid} over {sb.get('id', sb['kind'])}")
        if "t_start" in b and "t_end" in b and b["kind"] != "logo":
            words = len(str(b.get("text", "")).split()) or 1
            need = max(MIN_TEXT_S, 0.3 + words / READ_WPS)
            dur = b["t_end"] - b["t_start"]
            if dur < need:
                short.append(f"{bid} {dur:.2f}s < {need:.2f}s ({words} words)")
    for b in boxes:
        bid = b.get("id", b.get("kind"))
        for k in ("anim_in_frames", "anim_out_frames"):
            fr = b.get(k)
            if fr is not None and 0 < fr < MIN_ANIM_FRAMES:
                fast.append(f"{bid} {k}={fr} < {MIN_ANIM_FRAMES}")
        if b.get("travel_px") and b.get("anim_in_frames"):
            v = b["travel_px"] / b["anim_in_frames"]
            if v > MAX_PX_PER_FRAME * (W / 1080):
                fast.append(f"{bid} travels {b['travel_px']}px in {b['anim_in_frames']} frames ({v:.0f}px/frame > {MAX_PX_PER_FRAME:.0f})")
    out.append(check("layout.offscreen", "FAIL" if off else "PASS", len(off), f"text outside the frame: {off}" if off else "all text inside the frame"))
    out.append(check("layout.safe_zone", "FAIL" if unsafe else "PASS", len(unsafe),
                     f"text in platform UI zones (9:16 top 230 / bottom 470 / left 64 / right 150): {unsafe}" if unsafe else "all text in the safe zone"))
    out.append(check("layout.text_over_subject", "FAIL" if overl else "PASS", len(overl),
                     f"text covers protected subjects: {overl}" if overl else "no text over ball/players/rim/faces"))
    out.append(check("layout.reading_time", "WARN" if short else "PASS", len(short),
                     f"too short to read ({READ_WPS} words/s + 0.3 s): {short}" if short else "every text stays long enough to read"))
    out.append(check("layout.animation_speed", "WARN" if fast else "PASS", len(fast),
                     f"too-fast animations: {fast}" if fast else "animation durations >= DUR.micro and within the 1/3 distance rule"))
    return out


# ----------------------------------------------------------------------------- compare
def ssim_global(a: np.ndarray, b: np.ndarray) -> float:
    """Mean SSIM over 8x8 blocks (gray, uint8 range)."""
    a = a.astype(np.float32)
    b = b.astype(np.float32)
    H, W = a.shape
    h, w = H // 8 * 8, W // 8 * 8
    A = a[:h, :w].reshape(h // 8, 8, w // 8, 8)
    B = b[:h, :w].reshape(h // 8, 8, w // 8, 8)
    ma, mb = A.mean((1, 3)), B.mean((1, 3))
    va, vb = A.var((1, 3)), B.var((1, 3))
    cov = ((A - ma[:, None, :, None]) * (B - mb[:, None, :, None])).mean((1, 3))
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    s = ((2 * ma * mb + C1) * (2 * cov + C2)) / ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2))
    return float(s.mean())


def c_compare(frames, other_path, info, expect_same=True, width=120):
    oi = probe(other_path)
    of = decode_small(other_path, oi, width)
    if of.shape[1:] != frames.shape[1:]:
        from PIL import Image
        of = np.stack([np.asarray(Image.fromarray(x).resize((frames.shape[2], frames.shape[1]))) for x in of])
    n = min(len(frames), len(of))
    psnr, ssim, ident = [], [], 0
    for i in range(n):
        mse = float(((frames[i].astype(np.float32) - of[i].astype(np.float32)) ** 2).mean())
        if mse == 0:
            ident += 1
            psnr.append(99.0)
        else:
            psnr.append(10 * math.log10(255 ** 2 / mse))
        ga, gb = frames[i].mean(-1), of[i].mean(-1)
        ssim.append(ssim_global(ga, gb))
    ssim_a = np.array(ssim)
    out = [check("compare.frame_count", "PASS" if len(frames) == len(of) else "FAIL", [len(frames), len(of)], "frame counts")]
    worst_i = int(ssim_a.argmin()) if n else 0
    stats = {"psnr_min": round(min(psnr), 2) if psnr else None, "psnr_mean": round(float(np.mean(psnr)), 2) if psnr else None,
             "ssim_min": round(float(ssim_a.min()), 4) if n else None, "ssim_mean": round(float(ssim_a.mean()), 4) if n else None,
             "identical_frames": ident, "frames": n, "worst_frame": worst_i}
    if expect_same:
        bad = int((ssim_a < 0.98).sum())
        st = "PASS" if bad == 0 else ("WARN" if bad <= 2 else "FAIL")
        det = (f"renders consistent: {ident}/{n} identical, SSIM min {stats['ssim_min']}" if st == "PASS" else
               f"{bad} frames with SSIM < 0.98 (worst frame {worst_i} = {worst_i / info['fps']:.2f}s): non-deterministic render?")
    else:
        mean = float(ssim_a.mean()) if n else 1
        st = "PASS" if mean < 0.95 else "FAIL"
        det = f"trial variant SSIM mean {mean:.3f} ({'<' if st == 'PASS' else '>='} 0.95, owner rule 3)"
    out.append(check("compare.similarity", st, stats, det))
    return out


# ----------------------------------------------------------------------------- report
def qc(path, profile=None, layout=None, compare=None, expect_same=True, expect=None, fps=None, width=120) -> dict:
    info = probe(path)
    max_sil = (profile or {}).get("pacing", {}).get("max_silence_s", 2.9)
    freezes = (layout or {}).get("freezes", [])
    C = []
    C += c_format(info, profile, expect, fps)
    frames = decode_small(path, info, width)
    vf = info["fps"]
    C.append(c_black(frames, vf))
    C += c_frozen(frames, vf, freezes, max_sil)
    fl, art = c_flicker_artefact(frames, vf)
    C += fl
    au, _ = c_audio(path, info, max_sil)
    C += au
    C.append(c_ending_video(frames, vf))
    C.append(c_colour(frames, vf, art))
    if layout:
        C += c_layout(layout, info)
    if compare:
        C += c_compare(frames, compare, info, expect_same, width)
    status = "FAIL" if any(c["status"] == "FAIL" for c in C) else ("WARN" if any(c["status"] == "WARN" for c in C) else "PASS")
    return {"schema": "mds-qc/1", "video": str(path), "profile": (profile or {}).get("id"), "status": status, "info": info,
            "frames_decoded": int(len(frames)), "checks": C}


def to_markdown(r) -> str:
    L = [f"# MDS QC — {r['status']}", "", f"`{r['video']}` · {r['info']['w']}x{r['info']['h']} @ {r['info']['fps']:.3f} fps · "
         f"{r['info']['dur']:.2f} s · profile {r['profile'] or '-'}", "", "| check | status | value | detail |", "|---|---|---|---|"]
    for c in r["checks"]:
        v = c["value"] if not isinstance(c["value"], dict) else ", ".join(f"{k} {x}" for k, x in c["value"].items())
        L.append(f"| {c['id']} | {c['status']} | {v} | {c['detail']} |")
    L += ["", "Automatic QC does not replace listening to the master and watching it at phone size."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--profile")
    ap.add_argument("--layout")
    ap.add_argument("--compare")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--expect-same", action="store_true", default=True, help="compare: renders must match (determinism) [default]")
    g.add_argument("--expect-different", action="store_true", help="compare: trial variant must differ (SSIM < 0.95)")
    ap.add_argument("--expect", help="expected WxH (default: from profile aspects, else 1080x1920)")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--width", type=int, default=120, help="analysis width for 9:16 frames")
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    prof = None
    if a.profile:
        from mds_profiles import load_profile
        prof = load_profile(a.profile)
    layout = json.loads(pathlib.Path(a.layout).read_text()) if a.layout else None
    r = qc(a.video, prof, layout, a.compare, not a.expect_different, a.expect, a.fps, a.width)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(r, indent=1, default=float))
    md = to_markdown(r)
    if a.md:
        pathlib.Path(a.md).write_text(md)
    print(md)
    return 2 if r["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
