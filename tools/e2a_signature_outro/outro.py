#!/usr/bin/env python3
"""E2A_SIGNATURE_OUTRO — reusable E2A Sports branded end screen.

Navy #0B1C3D plate, official 2026 "E2A Sports Academy" logo (colour variant, transparent PNG,
never redrawn), soft reveal, diagonal light sweep masked by the logo's own alpha, a tiny pulse
when the light crosses the centre, and a clean hold. Derived from the approved gym-training end
screen of 29 Nov 2026 (same blue, same logo, same 42 % width, same sweep/glow approach) and
tightened to ~1.8 s for Reels. No text, no sound.

Any resolution / fps. Outputs:
  * --out clip.mp4               standalone H.264 clip (High, CRF 12) for any editor/pipeline
  * --out clip.h264 --splice ... raw Annex B stream whose SPS/PPS use their own ids, so it can be
                                 appended to an existing H.264 file without re-encoding it
                                 (see append_outro.py)
  * --png-dir DIR                also keep the RGBA-free RGB PNG frames (for Premiere/Resolve)

Usage:
  python3 outro.py --w 2160 --h 3840 --fps 30 --out outro.mp4 [--preset preset.json] [--start black|navy]
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def gaussian_filter(a, sigma, mode='constant'):
    """Separable gaussian blur (numpy only, zero padding)."""
    r = int(math.ceil(sigma * 3))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-x * x / (2 * sigma * sigma)); k /= k.sum()
    p = np.pad(a, r)
    tmp = np.zeros_like(p)
    for i, w in enumerate(k):
        tmp[:, r:-r] += w * p[:, i:i + p.shape[1] - 2 * r]
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        out += w * tmp[i:i + a.shape[0], r:-r]
    return out


def hex_rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def load_preset(path):
    with open(path) as f:
        p = json.load(f)
    if not os.path.isabs(p['logo']):
        p['logo'] = os.path.join(os.path.dirname(os.path.abspath(path)), p['logo'])
    return p


class Outro:
    def __init__(self, preset, W, H, fps, start='black'):
        self.p, self.W, self.H, self.fps, self.start = preset, W, H, fps, start
        self.n = int(round(preset['duration'] * fps))
        self.navy = hex_rgb(preset['background'])
        im = Image.open(preset['logo']).convert('RGBA')
        im = im.crop(im.getchannel('A').getbbox())
        lw = int(round(W * preset['logo_width_frac']))
        lh = int(round(im.height * lw / im.width))
        self.logo = np.asarray(im.resize((lw, lh), Image.LANCZOS)).astype(np.float32) / 255.0
        self.lw, self.lh = lw, lh
        self.pad = int(round(lw * 0.12))
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        self.yy, self.xx = yy, xx
        # radial bloom map (computed once, low-res then upsampled)
        ys, xs = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        r = np.hypot((xs - W / 2) / (W * 0.7), (ys - H * preset['logo_center_y_frac']) / (H * 0.45))
        bl = Image.fromarray(np.exp(-r * r * 2.2).astype(np.float32), 'F')
        self.bloom = np.asarray(bl.resize((W, H), Image.BILINEAR), np.float32)

    # --- light band across the logo, pos in [0,1]; centre of the logo is crossed at pos = 0.5
    def band(self, pos):
        s = self.p['sweep']
        t = math.tan(math.radians(s['angle_deg']))
        span = self.lw + self.lh * t
        centre = (-0.3 + 1.6 * pos) * span
        d = (self.xx + self.yy * t - centre) / (s['band'] * self.lw)
        return np.exp(-d * d) * s['strength']

    def frame(self, k):
        p, W, H = self.p, self.W, self.H
        t = k / self.fps
        # 1) plate: black -> navy (dip-to-brand from the source's fade) or plain navy
        if self.start == 'black':
            a0, a1 = p['entry']['plate_fade']
            kp = smooth((t - a0) / max(a1 - a0, 1e-6))
        else:
            kp = 1.0
        img = np.empty((H, W, 3), np.float32)
        img[:] = self.navy * kp
        b0, b1 = p['entry']['bloom']
        if b0 <= t <= b1:
            amt = p['entry']['bloom_amount'] * math.sin(math.pi * (t - b0) / (b1 - b0))
            img += (1 - img) * (self.bloom * amt)[..., None]
        # 2) logo state
        r0, r1 = p['reveal']['t']
        ri = ease_out((t - r0) / (r1 - r0))
        op = ri
        scale = p['reveal']['scale_from'] + (1 - p['reveal']['scale_from']) * ri
        scale *= 1 + p['settle_push'] * smooth((t - r1) / max(p['duration'] - r1, 1e-6))
        s0, s1 = p['sweep']['t']
        sp = (t - s0) / (s1 - s0)
        rgb = self.logo[..., :3].copy()
        a = self.logo[..., 3]
        glow_src = a * (p['glow']['base'] * op)
        if 0 <= sp <= 1:
            g = self.band(sp)
            rgb = rgb + (1 - rgb) * g[..., None]                     # light only on visible logo pixels
            glow_src = glow_src + a * g * p['glow']['sweep']          # bloom follows the band
            scale *= 1 + p['pulse']['amount'] * math.exp(-((sp - 0.5) / p['pulse']['width']) ** 2)
        if op <= 0:
            return img
        # 3) layer = glow (soft, logo-shaped) + logo, on a padded canvas
        pad = self.pad
        Lh, Lw = self.lh + 2 * pad, self.lw + 2 * pad
        gl = np.zeros((Lh, Lw), np.float32)
        gl[pad:pad + self.lh, pad:pad + self.lw] = glow_src
        rad = max(2, self.lw * p['glow']['radius_frac'])
        gl = gaussian_filter(gl, rad / 2.0, mode='constant') * 2.2   # soft, logo-shaped bloom
        lay_rgb = np.zeros((Lh, Lw, 3), np.float32)
        lay_a = np.zeros((Lh, Lw), np.float32)
        lay_rgb[pad:pad + self.lh, pad:pad + self.lw] = rgb.clip(0, 1)
        lay_a[pad:pad + self.lh, pad:pad + self.lw] = a
        # premultiplied: glow (warm white) under the logo
        warm = np.array([1.0, 0.985, 0.95], np.float32)
        gl = gl.clip(0, 1)
        prem = lay_rgb * lay_a[..., None] + warm * (gl * (1 - lay_a))[..., None]
        alpha = lay_a + gl * (1 - lay_a)
        # 4) scale about the centre with float precision, then composite
        tw, th = Lw * scale, Lh * scale
        iw, ih = int(math.ceil(tw)) + 2, int(math.ceil(th)) + 2
        cx, cy = W / 2, H * p['logo_center_y_frac']
        x0, y0 = int(math.floor(cx - iw / 2)), int(math.floor(cy - ih / 2))
        # affine maps output px -> layer px (keeps sub-pixel centre, no jitter)
        ox, oy = cx - x0, cy - y0
        inv = 1 / scale
        coeffs = (inv, 0, Lw / 2 - ox * inv, 0, inv, Lh / 2 - oy * inv)
        chans = [prem[..., c] for c in range(3)] + [alpha]
        out = [np.asarray(Image.fromarray(ch.astype(np.float32), 'F').transform(
            (iw, ih), Image.AFFINE, coeffs, resample=Image.BICUBIC), np.float32) for ch in chans]
        P = np.dstack(out[:3]).clip(0, None) * op
        A = out[3].clip(0, 1) * op
        ys, xs = slice(max(y0, 0), min(y0 + ih, H)), slice(max(x0, 0), min(x0 + iw, W))
        sy, sx = slice(ys.start - y0, ys.stop - y0), slice(xs.start - x0, xs.stop - x0)
        img[ys, xs] = P[sy, sx] + img[ys, xs] * (1 - A[sy, sx])[..., None]
        return img.clip(0, 1)


def x264_args(splice_sps_id=None, profile='high', level=None, crf=12, keyint=None):
    a = ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-profile:v', profile]
    if level:
        a += ['-level', str(level)]
    if splice_sps_id is not None:
        # Own SPS/PPS ids, no B-frames, headers repeated, AUDs like most broadcast encoders.
        a += ['-x264-params', f'sps-id={splice_sps_id}:bframes=0:ref=3:aud=1:repeat-headers=1:keyint={keyint or 600}:min-keyint=1:scenecut=0']
    return a


def render(args):
    preset = load_preset(args.preset)
    if args.duration:
        preset['duration'] = args.duration
    o = Outro(preset, args.w, args.h, args.fps, args.start)
    if args.png_dir:
        os.makedirs(args.png_dir, exist_ok=True)
    vf = 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{args.w}x{args.h}',
           '-framerate', str(args.fps), '-i', '-', '-vf', vf]
    if args.out.endswith('.h264'):
        cmd += x264_args(args.splice_sps_id, args.profile, args.level, args.crf) + ['-bsf:v', 'h264_mp4toannexb', '-f', 'h264', args.out]
    else:
        cmd += x264_args(None, 'high', None, args.crf) + ['-color_primaries', 'bt709', '-color_trc', 'bt709',
                                                         '-colorspace', 'bt709', '-movflags', '+faststart', args.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(o.n):
        fr = o.frame(k)
        proc.stdin.write((fr * 65535 + 0.5).astype('<u2').tobytes())
        if args.png_dir:
            Image.fromarray((fr * 255 + 0.5).astype(np.uint8)).save(os.path.join(args.png_dir, f'outro_{k:04d}.png'))
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit('ffmpeg failed')
    return o.n


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920)
    ap.add_argument('--fps', type=float, default=30); ap.add_argument('--out', required=True)
    ap.add_argument('--preset', default=os.path.join(HERE, 'preset.json'))
    ap.add_argument('--start', choices=['black', 'navy'], default='black')
    ap.add_argument('--duration', type=float)
    ap.add_argument('--png-dir'); ap.add_argument('--crf', type=float, default=12)
    ap.add_argument('--splice-sps-id', type=int); ap.add_argument('--profile', default='high'); ap.add_argument('--level')
    a = ap.parse_args()
    print(render(a), 'frames')
