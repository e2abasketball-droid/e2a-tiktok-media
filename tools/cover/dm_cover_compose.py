#!/usr/bin/env python3
"""E2A Defensive Masterclass cover template, stage 2: compose the 1080x1800 Reel cover (2026-12-02).

Input: the clean still + its green matte from dm_cover_still.py (rendered at --scale=2, 2160x3840).
Look (fixed for the series, only the headline / pose / focus change per episode):
  - shallow depth of field: arena blurred and pushed into navy, players sharp (matte)
  - dramatic light: navy top for the type, vignette, warm key on the players, soft gold floor glow behind them
  - red kit trim on the players remapped to E2A gold (brand: red only for defence errors)
  - type: series identifier (Inter, gold, tracked) / 2-line Anton headline (line 1 white, line 2 gold) / gold-framed
    navy tag / small 2026 E2A logo at the top
  - critical text inside the Instagram 3:4 grid crop (y 180-1620) and the Reel UI safe zone
Usage: python3 tools/cover/dm_cover_compose.py tools/cover/configs/dm-part01.json --still S.png --matte M.png --out cover.jpg
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAVY, GOLD, DGOLD, WHITE = (11, 28, 61), (201, 162, 77), (169, 132, 47), (255, 255, 255)
ANTON = os.path.join(ROOT, 'template/public/anton.woff2')
INTER = next((p for p in ['/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/opentype/inter/Inter-Bold.otf']
              if os.path.exists(p)), os.path.join(ROOT, 'template/public/inter.woff2'))
LOGO = os.path.join(ROOT, 'template/public/brand/e2a-logo-2026.png')
W, H = 1080, 1800


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(d, s, f, track=0):
    return sum(d.textlength(ch, font=f) for ch in s) + track * (len(s) - 1)


def draw_tracked(d, xy, s, f, fill, track=0):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + track


def fit_size(d, s, path, max_w, start):
    size = start
    while size > 20 and text_w(d, s, font(path, size)) > max_w:
        size -= 2
    return size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config'); ap.add_argument('--still', required=True); ap.add_argument('--matte', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    C = cfg['cover']
    S = 2  # work at 2x, downsample at the end
    src = Image.open(a.still).convert('RGB')
    mat = Image.open(a.matte).convert('RGB')
    top = C.get('crop_top', 120)
    box = (0, top, src.width, top + H * S)
    src, mat = src.crop(box), mat.crop(box)
    m = np.asarray(mat).astype(np.float32)
    green = (m[..., 1] > m[..., 0] * 1.25) & (m[..., 1] > m[..., 2] * 1.25)
    mask = Image.fromarray(((~green) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.6))
    mk = np.asarray(mask).astype(np.float32)[..., None] / 255

    img = np.asarray(src).astype(np.float32)
    # players: red trim -> gold (keeps shading), gentle contrast + warm key
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    red = (r > 95) & (r > 1.8 * g) & (r > 1.8 * b) & (g < 1.45 * b + 8)
    lum = (0.3 * r + 0.59 * g + 0.11 * b)[..., None]
    goldmap = np.array(GOLD, np.float32) * np.clip(lum / 110.0, 0.35, 1.25)
    img[red] = goldmap[red]
    ply = np.clip((img - 118) * 1.14 + 118 + np.array([3, 1, -3], np.float32), 0, 255)

    # background: depth of field + navy push
    bg = np.asarray(src.filter(ImageFilter.GaussianBlur(C.get('blur', 22)))).astype(np.float32)
    bg = bg * 0.52 + np.array(NAVY, np.float32) * 0.30
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    # soft gold floor glow behind the players
    gx, gy = C.get('glow', [0.55, 0.74])
    glow = np.exp(-(((xx - gx * W * S) / (W * S * 0.42)) ** 2 + ((yy - gy * H * S) / (H * S * 0.16)) ** 2))[..., None]
    bg = bg + glow * np.array(GOLD, np.float32) * 0.14
    out = bg * (1 - mk) + ply * mk
    # navy top falloff for the type + bottom falloff for the logo, vignette
    tf = np.clip(1 - yy / (H * S * C.get('top_fade', 0.50)), 0, 1)[..., None] ** 1.4
    out = out * (1 - 0.86 * tf) + np.array(NAVY, np.float32) * 0.86 * tf * 0.9
    bf = np.clip((yy - H * S * 0.88) / (H * S * 0.12), 0, 1)[..., None]
    out = out * (1 - 0.45 * bf) + np.array(NAVY, np.float32) * 0.45 * bf * 0.6
    vig = 1 - 0.38 * np.clip((((xx / (W * S) - 0.5) / 0.62) ** 2 + ((yy / (H * S) - 0.55) / 0.75) ** 2), 0, 1)[..., None]
    out = np.clip(out * vig, 0, 255).astype(np.uint8)
    im = Image.fromarray(out).resize((W, H), Image.LANCZOS)

    d = ImageDraw.Draw(im)
    # 1. series identifier with gold rules
    y = C.get('id_y', 214)
    fi = font(INTER, 27)
    sid = C['identifier']
    tw = text_w(d, sid, fi, 3.2)
    x0 = (W - tw) / 2
    draw_tracked(d, (x0, y), sid, fi, GOLD, 3.2)
    ry = y + 18
    d.line([(x0 - 70, ry), (x0 - 18, ry)], fill=GOLD, width=2)
    d.line([(x0 + tw + 18, ry), (x0 + tw + 70, ry)], fill=GOLD, width=2)
    # 2. headline
    l1, l2 = C['headline']
    s1 = fit_size(d, l1, ANTON, W - 150, C.get('h1_size', 150))
    s2 = fit_size(d, l2, ANTON, W - 150, C.get('h2_size', 236))
    f1, f2 = font(ANTON, s1), font(ANTON, s2)
    y1 = C.get('h1_y', 262)
    for (txt, f, col, yy0) in [(l1, f1, WHITE, y1), (l2, f2, GOLD, y1 + int(s1 * 1.02))]:
        bb = d.textbbox((0, 0), txt, font=f)
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        sh = Image.new('L', im.size, 0)
        ImageDraw.Draw(sh).text((x, yy0 + 8), txt, font=f, fill=150)
        im.paste(Image.new('RGB', im.size, (2, 6, 16)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
        d.text((x, yy0), txt, font=f, fill=col)
        if col == GOLD:
            h2_bottom = yy0 + bb[3]
    # 3. tag
    ft = font(ANTON, C.get('tag_size', 54))
    tag = C['tag']
    tw = text_w(d, tag, ft, 4)
    tb = d.textbbox((0, 0), tag, font=ft)
    pad_x, pad_y = 30, 16
    ty = h2_bottom + C.get('tag_gap', 30)
    bx0, bx1 = (W - tw) / 2 - pad_x, (W + tw) / 2 + pad_x
    by0, by1 = ty, ty + (tb[3] - tb[1]) + 2 * pad_y
    d.rectangle([bx0, by0, bx1, by1], fill=NAVY, outline=GOLD, width=3)
    draw_tracked(d, ((W - tw) / 2, by0 + pad_y - tb[1]), tag, ft, WHITE, 4)
    # 4. small logo at the top (above the identifier; the bottom stays clean for the Reel UI)
    lg = Image.open(LOGO).convert('RGBA')
    lh = C.get('logo_h', 112)
    lg = lg.resize((int(lg.width * lh / lg.height), lh), Image.LANCZOS)
    im.paste(lg, ((W - lg.width) // 2, C.get('logo_top', 74)), lg)
    im.save(a.out, quality=94, subsampling=0)
    print('cover', a.out, im.size, 'tag box y', int(by0), int(by1), 'headline sizes', s1, s2)


if __name__ == '__main__':
    main()
