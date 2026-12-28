"""E2A 1922 historical photo animation — offline renderer (numpy + OpenCV + ffmpeg).

    python3 render.py config.json --variant B --labels 0 --out out/x.mp4 [--audio sfx.wav] [--frames 0,60,120]

Timeline (30 fps, default 7.0 s):
  0.0-4.0  camera push-in over an archival sheet (slow start, faster 2-3.5 s, soft landing at 4.0)
           a slight overhead tilt flattens out; paper surround dissolves into a dark extension of
           the same photo (photo pixels never change, so there is no jump)
  4.0-4.7  complete stillness (camera locked, grain frozen)
  4.7-end  Version B: depth-layer parallax (rigid layers, no bending) + tiny push-in
           Version A: same, plus an image-to-video clip registered onto the photo (if supplied)

The photograph is always drawn from the same restored image through one homography chain, so
scale/position stay continuous from the first to the last frame.
"""
import argparse, json, math, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("config")
ap.add_argument("--variant", default="B", choices=["A", "B"])
ap.add_argument("--labels", type=int, default=0)
ap.add_argument("--out", required=True)
ap.add_argument("--audio", default=None)
ap.add_argument("--frames", default=None, help="comma list: write PNG stills instead of video")
args = ap.parse_args()
C = json.load(open(args.config))
HERE = os.path.dirname(os.path.abspath(args.config))
P = lambda p: p if os.path.isabs(p) else os.path.join(HERE, p)

W, H, FPS = 1080, 1920, int(C.get("fps", 30))
DUR = float(C.get("duration", 7.0))
N = int(round(DUR * FPS))
T_LAND, T_LIVE = float(C.get("t_land", 4.0)), float(C.get("t_live", 4.7))
FONT_DIR = "/usr/share/fonts/opentype/inter/"

# ---------------------------------------------------------------- photo
photo = cv2.imread(P(C["photo"]), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
ph, pw = photo.shape
# printed tonal range (deep but not crushed blacks, paper-white highlights)
BLACK, WHITE = 0.085, 0.93
photo_t = BLACK + (WHITE - BLACK) * photo

# ---------------------------------------------------------------- world (desk + archival sheet)
# world units = photo pixels
m_side, m_top, m_bot = (C.get("margins", [0.09, 0.10, 0.20]))
SW, SH = pw * (1 + 2 * m_side), ph + pw * (m_top + m_bot)
sheet_x0 = 0.0  # placed later relative to desk
view0_w = SW * float(C.get("start_view_scale", 1.32))
DW = view0_w * 1.25
DH = view0_w * H / W * 1.25
ox, oy = (DW - SW) / 2, (DH - SH) / 2 - SH * 0.03       # sheet origin on desk
PX, PY = ox + pw * m_side, oy + pw * m_top                 # photo origin on desk
WS = float(C.get("world_scale", 0.5))                      # world raster resolution (px per unit)
wW, wH = int(DW * WS), int(DH * WS)
rng = np.random.default_rng(1922)


def smooth_noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    sh, sw = max(2, int(h / scale)), max(2, int(w / scale))
    n = r.normal(0, 1, (sh, sw)).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def build_world():
    yy, xx = np.mgrid[0:wH, 0:wW].astype(np.float32)
    # dark neutral desk with very soft texture
    desk = 0.085 + 0.006 * smooth_noise(wH, wW, 60, 3) + 0.004 * smooth_noise(wH, wW, 6, 4)
    img = np.dstack([desk * 1.0, desk * 0.99, desk * 1.02])
    # sheet shadow (soft, offset down-right = light from upper-left)
    sx0, sy0, sx1, sy1 = [int(v * WS) for v in (ox, oy, ox + SW, oy + SH)]
    sh = np.zeros((wH, wW), np.float32)
    off = int(0.012 * SW * WS)
    sh[sy0 + off:sy1 + off, sx0 + off // 2:sx1 + off // 2] = 1
    sh = cv2.GaussianBlur(sh, (0, 0), 0.018 * SW * WS)
    img *= (1 - 0.55 * sh)[..., None]
    # aged paper: warm off-white, low-frequency mottling + fine fibre
    hh, ww = sy1 - sy0, sx1 - sx0
    tone = 0.80 + 0.025 * smooth_noise(hh, ww, 90, 5) + 0.012 * smooth_noise(hh, ww, 12, 6) \
        + 0.010 * smooth_noise(hh, ww, 2.5, 7)
    yv, xv = np.mgrid[0:hh, 0:ww].astype(np.float32)
    edge = np.minimum.reduce([xv, yv, ww - xv, hh - yv]) / (0.04 * ww)
    tone *= 0.93 + 0.07 * np.clip(edge, 0, 1)                  # slightly darker aged edges
    warm = np.array(C.get("paper_rgb", [1.0, 0.955, 0.875]), np.float32)
    img[sy0:sy1, sx0:sx1] = tone[..., None] * warm
    # directional light (upper-left) + gentle vignette over everything
    cx, cy = wW * 0.38, wH * 0.40
    d = np.sqrt(((xx - cx) / wW) ** 2 + ((yy - cy) / wH) ** 2)
    img *= np.clip(1.08 - 0.75 * d ** 1.6, 0.45, 1.1)[..., None]
    # metadata label (modern catalogue style, NOT period typography, no invented article text)
    lab = C.get("sheet_label", [])
    if lab:
        pil = Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8))
        dr = ImageDraw.Draw(pil)
        y = (PY + ph + pw * 0.045) * WS
        x = PX * WS
        for i, line in enumerate(lab):
            size = int(pw * WS * (0.026 if i == 0 else 0.019))
            f = ImageFont.truetype(FONT_DIR + ("Inter-SemiBold.otf" if i == 0 else "Inter-Regular.otf"), size)
            dr.text((x, y), line, font=f, fill=(62, 58, 52))
            y += size * 1.55
        img = np.asarray(pil).astype(np.float32) / 255.0
    return np.clip(img, 0, 1).astype(np.float32)


world = build_world()
# photo-area paper texture (print shows paper through highlights during the sheet phase)
paper_mod = 1 + 0.012 * smooth_noise(ph, pw, 60, 8) + 0.012 * smooth_noise(ph, pw, 2.5, 9)


def pyramid(img, levels):
    out = [img]
    for _ in range(levels):
        im = out[-1]
        out.append(cv2.resize(im, (max(1, im.shape[1] // 2), max(1, im.shape[0] // 2)), interpolation=cv2.INTER_AREA))
    return out


def warp_mip(pyr, Hm, base_scale, out_size, border):
    """Warp with trilinear mip selection. Hm maps level-0 image px -> screen px.
    base_scale = screen px per level-0 px (approx)."""
    lvl = max(0.0, math.log2(max(1e-6, 1.0 / base_scale)))
    l0 = min(int(math.floor(lvl)), len(pyr) - 1)
    l1 = min(l0 + 1, len(pyr) - 1)
    fr = lvl - math.floor(lvl) if l1 != l0 else 0.0
    res = None
    for l, wgt in ((l0, 1 - fr), (l1, fr)):
        if wgt <= 1e-4:
            continue
        s = 2.0 ** l
        S = np.array([[s, 0, 0], [0, s, 0], [0, 0, 1]], np.float64)
        r = cv2.warpPerspective(pyr[l], Hm @ S, out_size, flags=cv2.INTER_CUBIC, borderMode=border)
        res = r * wgt if res is None else res + r * wgt
    return res


world_pyr = pyramid(world, 5)

# ---------------------------------------------------------------- depth layers (parallax)
def depth_map():
    """Depth 0 = far, 1 = near. Ground plane gradient + rigid hand-traced objects whose depth is the
    ground depth at their feet, so every person / the pole moves as ONE rigid piece (no bending)."""
    d = np.full((ph, pw), float(C.get("depth_default", 0.5)), np.float32)
    g = C.get("ground")
    gd = lambda yn: g["d0"] + (g["d1"] - g["d0"]) * np.clip((yn - g["y0"]) / (1 - g["y0"]), 0, 1)
    if g:
        yn = np.linspace(0, 1, ph, dtype=np.float32)[:, None]
        d[:] = np.where(yn < g["y0"], g["far"], gd(yn))
        feather_g = float(g.get("feather", 0.004)) * ph
        d = cv2.GaussianBlur(d, (0, 0), max(0.5, feather_g))
    objs = json.load(open(P(C["objects"])))["objects"] if C.get("objects") else []
    for o in objs:
        m = np.zeros((ph, pw), np.float32)
        if "circle" in o:
            cx, cy, r = o["circle"]; cv2.circle(m, (int(cx), int(cy)), int(r), 1, -1, cv2.LINE_AA)
        else:
            cv2.fillPoly(m, [np.array(o["polygon"], np.int32)], 1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), float(C.get("object_feather_px", 1.6)))
        dep = o.get("depth", float(gd(o["feet_y"] / ph)) if g else 0.5)
        d = d * (1 - m) + dep * m
    for L in C.get("layers", []):
        m = np.zeros((ph, pw), np.uint8)
        pts = (np.array(L["polygon"], np.float32) * [pw, ph]).astype(np.int32)
        cv2.fillPoly(m, [pts], 1)
        d[m > 0] = L["depth"]
    return d


DEPTH = depth_map()


def ease_inout(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (x * 6 - 15) + 10)


def bezier_ease(x, p1x, p1y, p2x, p2y):
    x = min(max(x, 0.0), 1.0)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        u = (lo + hi) / 2
        bx = 3 * (1 - u) ** 2 * u * p1x + 3 * (1 - u) * u * u * p2x + u ** 3
        lo, hi = (u, hi) if bx < x else (lo, u)
    u = (lo + hi) / 2
    return 3 * (1 - u) ** 2 * u * p1y + 3 * (1 - u) * u * u * p2y + u ** 3


# camera: view width in world units + centre
fv = C.get("final_view", {})
v1_w = pw * float(fv.get("width_frac", 0.96))
c1 = np.array([PX + pw * float(fv.get("cx", 0.5)), PY + ph * float(fv.get("cy", 0.5))])
c0 = np.array([ox + SW / 2, oy + SH * 0.5])
bz = C.get("push_bezier", [0.42, 0.0, 0.22, 1.0])
live = C.get("live", {})


def camera(t):
    if t <= T_LAND:
        e = bezier_ease(t / T_LAND, *bz)
        vw = math.exp(math.log(view0_w) + (math.log(v1_w) - math.log(view0_w)) * e)
        k = (1 / vw - 1 / view0_w) / (1 / v1_w - 1 / view0_w)
        c = c0 + (c1 - c0) * k
    else:
        p = ease_inout((t - T_LIVE) / (DUR - T_LIVE)) if t > T_LIVE else 0.0
        vw = v1_w / (1 + float(live.get("push", 0.03)) * p)
        c = c1 + np.array(live.get("drift", [0.004, -0.002])) * pw * p
    tilt = 1 - ease_inout(t / float(C.get("tilt_end", 3.3)))
    return vw, c, tilt


def world_to_screen(vw, c, tilt):
    vh = vw * H / W
    k = float(C.get("tilt_keystone", 0.07)) * tilt
    rot = math.radians(float(C.get("tilt_rot_deg", -1.6)) * tilt)
    # world quad seen by the screen corners (top edge wider -> sheet recedes = overhead angle)
    quad = np.array([[-vw / 2 * (1 + k), -vh / 2], [vw / 2 * (1 + k), -vh / 2],
                     [vw / 2 * (1 - k * 0.3), vh / 2], [-vw / 2 * (1 - k * 0.3), vh / 2]])
    R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
    quad = quad @ R.T + c
    scr = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
    return cv2.getPerspectiveTransform(quad.astype(np.float32), scr)   # world units -> screen


# ---------------------------------------------------------------- AI clip (Version A)
ai = None
if args.variant == "A" and C.get("ai_clip"):
    ai = json.load(open(P(C["ai_clip"])))  # {"frames_dir":..., "count":..., "fps":..., "mask":..., "start":4.7}
    ai["frames_dir"] = P(ai["frames_dir"])
    ai_mask = cv2.imread(P(ai["mask"]), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0 if ai.get("mask") else np.ones((ph, pw), np.float32)
    ai_mask = cv2.GaussianBlur(ai_mask, (0, 0), 0.01 * pw)


def photo_frame(t):
    """photo (photo px) at time t: static, parallax-remapped and/or AI-blended."""
    img = photo_t
    if t > T_LIVE:
        p = ease_inout((t - T_LIVE) / (DUR - T_LIVE))
        if ai is not None:
            idx = int(round((t - ai.get("start", T_LIVE)) * ai["fps"]))
            idx = min(max(idx, 0), ai["count"] - 1)
            fr = cv2.imread(os.path.join(ai["frames_dir"], f"{idx:04d}.png"), cv2.IMREAD_GRAYSCALE)
            fr = BLACK + (WHITE - BLACK) * fr.astype(np.float32) / 255.0
            ramp = min(1.0, (t - T_LIVE) / float(ai.get("blend_in", 0.35)))
            img = img * (1 - ai_mask * ramp) + fr * ai_mask * ramp
        amp = float(live.get("parallax_px", 5.0)) * p
        if amp > 0.01:
            dirx, diry = live.get("parallax_dir", [1.0, 0.25])
            D = (DEPTH - 0.5) * amp
            yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
            img = cv2.remap(img, xx - D * dirx, yy - D * diry, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return img


# ---------------------------------------------------------------- grain + labels
def grain(i, t):
    seed = int(T_LAND * FPS) if T_LAND <= t <= T_LIVE else i       # frozen grain during the still hold
    r = np.random.default_rng(1000 + seed)
    g = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    return g * float(C.get("grain", 0.018))


def label_layer(t, variant):
    if not args.labels:
        return None
    a_main = ease_inout((t - 4.15) / 0.5)
    a_ai = ease_inout((t - 4.95) / 0.5) if variant == "A" and ai is not None else 0.0
    if a_main <= 0:
        return None
    pil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(pil)
    f1 = ImageFont.truetype(FONT_DIR + "Inter-SemiBold.otf", 34)
    f2 = ImageFont.truetype(FONT_DIR + "Inter-Medium.otf", 22)
    f3 = ImageFont.truetype(FONT_DIR + "Inter-Regular.otf", 20)
    x, y = 72, H - 330
    al = int(255 * a_main)
    dr.rectangle([x, y - 22, x + 64, y - 19], fill=(201, 162, 77, al))           # gold hairline
    dr.text((x, y), "EUROPA vs LAIETÀ — DECEMBER 8, 1922", font=f1, fill=(255, 255, 255, int(235 * a_main)))
    dr.text((x, y + 50), "Photo: La Jornada Deportiva, 15 December 1922", font=f3, fill=(235, 235, 235, int(190 * a_main)))
    if a_ai > 0:
        dr.text((x, 120), "AI-ANIMATED ARCHIVAL PHOTO", font=f2, fill=(255, 255, 255, int(200 * a_ai)))
    arr = np.asarray(pil).astype(np.float32) / 255.0
    # soft shadow for legibility
    sh = cv2.GaussianBlur(arr[..., 3], (0, 0), 6) * 0.55
    return arr, sh


# ---------------------------------------------------------------- frame
pmask_src = np.ones((ph, pw), np.float32)
T_DISSOLVE = C.get("dissolve", [2.5, 3.8])


def render(i):
    t = i / FPS
    vw, c, tilt = camera(t)
    Hw = world_to_screen(vw, c, tilt)                       # world units -> screen
    scale = W / vw                                          # screen px per world unit
    Sw = np.diag([1 / WS, 1 / WS, 1.0])                     # world raster px -> world units
    bg = warp_mip(world_pyr, Hw @ Sw, scale / WS, (W, H), cv2.BORDER_REPLICATE)
    Tp = np.array([[1, 0, PX], [0, 1, PY], [0, 0, 1]], np.float64)   # photo px -> world units
    Hp = Hw @ Tp
    pf = photo_frame(t)
    dis = ease_inout((t - T_DISSOLVE[0]) / (T_DISSOLVE[1] - T_DISSOLVE[0]))
    pf_print = pf * (1 + (paper_mod - 1) * (1 - dis))
    ph_pyr = pyramid(pf_print, 4)
    fg = warp_mip(ph_pyr, Hp, scale, (W, H), cv2.BORDER_CONSTANT)
    msk = warp_mip(pyramid(pmask_src, 4), Hp, scale, (W, H), cv2.BORDER_CONSTANT)
    msk = np.clip(msk, 0, 1)
    if dis > 0:
        # dark extension of the same photo, anchored to it (moves with the camera)
        small = cv2.resize(pf, (pw // 8, ph // 8), interpolation=cv2.INTER_AREA)
        Hs = Hp @ np.diag([8.0, 8.0, 1.0])
        # edge-replicate only (never mirrors/duplicates people), then very soft + dark
        ext = cv2.warpPerspective(small, Hs, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ext = cv2.GaussianBlur(ext, (0, 0), sigmaX=140, sigmaY=50) * float(C.get("extension_gain", 0.24))
        yy = np.abs(np.linspace(-1, 1, H, dtype=np.float32))[:, None]
        ext = ext * np.clip(1.15 - 0.55 * yy ** 1.5, 0, 1)
        ext3 = np.dstack([ext, ext, ext])
        bg = bg * (1 - dis) + ext3 * dis
    fg3 = np.dstack([fg, fg, fg])
    img = bg * (1 - msk[..., None]) + fg3 * msk[..., None]
    # final neutralisation: any warm cast in frame fades to pure monochrome as we enter the photo
    lum = img.mean(axis=2, keepdims=True)
    img = img * (1 - dis) + lum * dis
    img = img + grain(i, t)[..., None] * (0.6 + 0.4 * np.sqrt(np.clip(img, 0, 1)))
    lab = label_layer(t, args.variant)
    if lab is not None:
        arr, sh = lab
        img = img * (1 - sh[..., None])
        img = img * (1 - arr[..., 3:4]) + arr[..., :3] * arr[..., 3:4]
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


if args.frames:
    os.makedirs(args.out, exist_ok=True)
    for i in [int(v) for v in args.frames.split(",")]:
        cv2.imwrite(os.path.join(args.out, f"f{i:04d}.png"), cv2.cvtColor(render(i), cv2.COLOR_RGB2BGR))
    sys.exit(0)

cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
       "-r", str(FPS), "-i", "-"]
if args.audio:
    cmd += ["-i", args.audio]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(C.get("crf", 17)), "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart"]
if args.audio:
    cmd += ["-c:a", "aac", "-b:a", "256k", "-shortest"]
cmd += [args.out]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(N):
    pr.stdin.write(render(i).tobytes())
    if i % 30 == 0:
        print(f"frame {i}/{N}", flush=True)
pr.stdin.close()
pr.wait()
print("done", args.out)
