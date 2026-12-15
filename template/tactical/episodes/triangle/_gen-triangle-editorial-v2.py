#!/usr/bin/env python3
"""E2A ORIGINALS EP04 V2 - THE TRIANGLE OFFENSE: EDITORIAL PLATES (owner brief 15 Dec 2026, art direction "E2A - CHICAGO BULLS HERITAGE").

Renders the designed (non-3D) shots as ONE 1080x1920 30 fps plate file that E2ACinematic plays with `plate` segments:
  hero  Jordan hero composition (opening B / C, also the cover): #23 behind, Bulls red/black, triangle geometry, title
  arch  The architects: Phil Jackson (Lipofsky 1997) panel + Tex Winter (2009) card, mask reveals, no zoom
  team  Every player a threat: Jordan / Pippen / Rodman cut-out, oversized numbers, court lines draw -> 3D court
  dyn1  Jordan brought the greatness; dyn2 the system (trophy photo framed by triangle geometry); dyn3 six championships
        (two three-peats); end  ONE LEGENDARY OFFENSE + E2A logo + visual CTA (not spoken)
Rules applied: no automatic photo zoom (static photos, mask reveals, a small vertical parallax on cut-outs only), white /
red / silver typography (Barlow Condensed 800 + Barlow Semi Condensed 600, OFL), subtitle band 1420-1580 kept free of
key content, every photo credited, no face or body modification of the cut-outs.
Assets are read from ASSET_DIR (gitignored, never committed: agency photos, Commons photos, cut-outs, fonts as TTF).

  python3 tactical/episodes/triangle/_gen-triangle-editorial-v2.py --assets /tmp/tri2/ed_assets --out public/triangle/v2/editorial.mp4 \
      --meta-out /tmp/tri2/editorial-meta.json [--cover /tmp/tri2/cover.jpg] [--only hero]
"""
import argparse, json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
RED, BLACK, WHITE, SILVER, GOLD = (206, 17, 65), (9, 9, 9), (255, 255, 255), (191, 192, 194), (201, 162, 77)
A = {}


def font(name, size):
    k = (name, size)
    if k not in A:
        A[k] = ImageFont.truetype(os.path.join(A['dir'], 'fonts', name + '.ttf'), size)
    return A[k]


def img(name):
    if name not in A:
        A[name] = Image.open(os.path.join(A['dir'], name)).convert('RGBA')
    return A[name]


clamp = lambda x: max(0.0, min(1.0, x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3                     # ease-out cubic
eio = lambda x: (lambda c: 3 * c * c - 2 * c * c * c)(clamp(x))
prog = lambda t, a, d: eo((t - a) / d) if d > 0 else float(t >= a)


def text_layer(text, fname, size, fill, track=0, stroke=0, stroke_fill=None):
    """RGBA image of one line of text with letter tracking; cached."""
    k = ('T', text, fname, size, fill, track, stroke, stroke_fill)
    if k in A:
        return A[k]
    f = font(fname, size)
    ws = [f.getbbox(c)[2] if c != ' ' else size * 0.22 for c in text]
    asc, desc = f.getmetrics()
    w = int(sum(ws) + track * (len(text) - 1) + 2 * stroke + 4)
    h = asc + desc + 2 * stroke
    im = Image.new('RGBA', (max(1, w), h))
    d = ImageDraw.Draw(im)
    x = stroke
    for c, cw in zip(text, ws):
        if fill is None:
            d.text((x, stroke), c, font=f, fill=(0, 0, 0, 0), stroke_width=stroke, stroke_fill=stroke_fill)
        else:
            d.text((x, stroke), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += cw + track
    bb = im.getbbox() or (0, 0, 1, 1)
    im = im.crop((0, bb[1], w, bb[3]))
    A[k] = im
    return im


def paste(canvas, layer, x, y, alpha=1.0, wipe=None):
    """alpha-composite `layer` at (x, y). wipe = (progress, dir) with dir in up/down/left/right: mask reveal."""
    if alpha <= 0.002:
        return
    L = layer
    if wipe is not None:
        p, dr = wipe
        if p <= 0.001:
            return
        w, h = L.size
        if dr == 'up':
            box = (0, int(h * (1 - p)), w, h)
        elif dr == 'down':
            box = (0, 0, w, max(1, int(h * p)))
        elif dr == 'left':
            box = (0, 0, max(1, int(w * p)), h)
        else:
            box = (int(w * (1 - p)), 0, w, h)
        L = L.crop(box)
        x, y = x + box[0], y + box[1]
    if alpha < 0.999:
        L = L.copy()
        a = L.getchannel('A').point(lambda v: int(v * alpha))
        L.putalpha(a)
    canvas.alpha_composite(L, (int(round(x)), int(round(y))))


def ctext(canvas, text, fname, size, fill, y, track=0, alpha=1.0, wipe=None, x=None, anchor='c', stroke=0, stroke_fill=None):
    L = text_layer(text, fname, size, fill, track, stroke, stroke_fill)
    if x is None:
        x = (W - L.size[0]) / 2
    elif anchor == 'r':
        x = x - L.size[0]
    paste(canvas, L, x, y, alpha, wipe)
    return L.size


def court_lines(alpha=40, scale=1.0, rot=-14, width=5):
    """top-down half-court line art (rim at the top) for backgrounds and the transition into the 3D court."""
    k = ('C', alpha, scale, rot, width)
    if k in A:
        return A[k]
    S = 2600
    im = Image.new('RGBA', (S, S))
    d = ImageDraw.Draw(im)
    u = 120 * scale                      # px per metre
    cx, top = S / 2, S / 2 - 7 * u
    col = (255, 255, 255, alpha)
    d.rectangle([cx - 7.5 * u, top, cx + 7.5 * u, top + 14 * u], outline=col, width=width)
    d.rectangle([cx - 2.45 * u, top, cx + 2.45 * u, top + 5.8 * u], outline=col, width=width)
    d.arc([cx - 1.8 * u, top + 5.8 * u - 1.8 * u, cx + 1.8 * u, top + 5.8 * u + 1.8 * u], 0, 180, fill=col, width=width)
    rim = top + 1.575 * u
    d.arc([cx - 6.75 * u, rim - 6.75 * u, cx + 6.75 * u, rim + 6.75 * u], 12, 168, fill=col, width=width)
    d.line([cx - 6.6 * u, top, cx - 6.6 * u, rim + 1.2 * u], fill=col, width=width)
    d.line([cx + 6.6 * u, top, cx + 6.6 * u, rim + 1.2 * u], fill=col, width=width)
    d.ellipse([cx - 0.23 * u, rim - 0.23 * u, cx + 0.23 * u, rim + 0.23 * u], outline=col, width=width)
    d.arc([cx - 1.8 * u, top + 14 * u - 1.8 * u, cx + 1.8 * u, top + 14 * u + 1.8 * u], 180, 360, fill=col, width=width)
    im = im.rotate(rot, resample=Image.BICUBIC)
    im = im.crop(((S - W) // 2, (S - H) // 2, (S - W) // 2 + W, (S - H) // 2 + H))
    A[k] = im
    return im


def base_bg(glow=(540, 760), glow_r=900, glow_a=0.42, lines=34, rot=-14, slab=None):
    """Deep black, a red light, court-line texture, optional red diagonal slab. Cached per arguments."""
    k = ('BG', glow, glow_r, glow_a, lines, rot, slab)
    if k in A:
        return A[k].copy()
    bg = Image.new('RGBA', (W, H), BLACK + (255,))
    g = Image.new('L', (W, H), 0)
    dg = ImageDraw.Draw(g)
    for i in range(30, 0, -1):
        r = glow_r * i / 30
        dg.ellipse([glow[0] - r, glow[1] - r * 1.1, glow[0] + r, glow[1] + r * 1.1], fill=int(255 * glow_a * (1 - i / 30) ** 1.6))
    g = g.filter(ImageFilter.GaussianBlur(60))
    red = Image.new('RGBA', (W, H), RED + (255,))
    red.putalpha(g)
    bg.alpha_composite(red)
    if lines:
        bg.alpha_composite(court_lines(lines, 1.0, rot, 4))
    vig = Image.new('L', (W, H), 0)
    dv = ImageDraw.Draw(vig)
    for i in range(40):
        a = int(150 * (i / 40) ** 2)
        dv.rectangle([i * 6, i * 9, W - i * 6, H - i * 9], outline=None)
    v2 = Image.radial_gradient('L').resize((W, H)).point(lambda v: int(min(255, v * 0.9)))
    blk = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    blk.putalpha(v2.point(lambda v: int(v * 0.55)))
    bg.alpha_composite(blk)
    A[k] = bg
    return bg.copy()


def slab(canvas, p, y0, y1, color=RED, alpha=1.0, skew=260):
    """red diagonal band wiping in from the left (p 0-1)."""
    if p <= 0:
        return
    L = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(L)
    xr = -skew + (W + 2 * skew) * p
    d.polygon([(-skew, y0 + skew * 0.0), (xr, y0), (xr - skew, y1), (-skew * 2, y1)], fill=color + (int(255 * alpha),))
    canvas.alpha_composite(L)


def tri_geom(canvas, pts, p_draw, fill_a=0.0, color=WHITE, width=5, nodes=True, alpha=1.0, node_r=16):
    """Dynamic Triangle Geometry (editorial version): edges draw one after another, nodes pop, low-opacity fill."""
    if p_draw <= 0:
        return
    L = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(L)
    if fill_a > 0 and p_draw >= 1:
        d.polygon(pts, fill=RED + (int(255 * fill_a),))
    seg = p_draw * 3
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        q = clamp(seg - i)
        if q <= 0:
            break
        e = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        d.line([a, e], fill=color + (int(255 * alpha),), width=width)
    if nodes:
        for i, (x, y) in enumerate(pts):
            q = clamp(seg - i + 0.3)
            if q > 0:
                r = node_r * eo(q)
                d.ellipse([x - r, y - r, x + r, y + r], outline=color + (int(255 * alpha),), width=4, fill=BLACK + (int(200 * alpha),))
                d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=RED + (int(255 * alpha),))
    canvas.alpha_composite(L)


def fit(im, w=None, h=None):
    if w is not None:
        return im.resize((int(w), int(im.size[1] * w / im.size[0])), Image.LANCZOS)
    return im.resize((int(im.size[0] * h / im.size[1]), int(h)), Image.LANCZOS)


def bottom_fade(im, frac=0.18):
    """fade the hard bottom crop edge of a cut-out into transparency."""
    im = im.copy()
    a = im.getchannel('A')
    w, h = im.size
    m = Image.new('L', (w, h), 255)
    dm = ImageDraw.Draw(m)
    n = int(h * frac)
    for i in range(n):
        dm.line([(0, h - 1 - i), (w, h - 1 - i)], fill=int(255 * (i / n) ** 1.2))
    from PIL import ImageChops
    im.putalpha(ImageChops.multiply(a, m))
    return im


def shade_bottom(canvas, y0=1340, a=0.6):
    L = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(L)
    for y in range(y0, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(255 * a * min(1, (y - y0) / 220))))
    canvas.alpha_composite(L)


def credit(canvas, text, y=1872):
    if os.environ.get('E2A_PUBLIC'):   # owner order to publish: keep the credit, drop the internal status note
        text = text.replace(' · rights pending', '')
    ctext(canvas, text, 'BarlowSemiCondensed-600', 19, (255, 255, 255, 120), y, track=1)


def framed(photo, box, cx=0.5, cy=0.5, border=0, shade=0.0):
    """cover-crop a photo into box (w, h) around relative centre; static (no zoom)."""
    w, h = box
    s = max(w / photo.size[0], h / photo.size[1])
    P = photo.resize((int(photo.size[0] * s + 0.5), int(photo.size[1] * s + 0.5)), Image.LANCZOS)
    x0 = int(max(0, min(P.size[0] - w, P.size[0] * cx - w / 2)))
    y0 = int(max(0, min(P.size[1] - h, P.size[1] * cy - h / 2)))
    P = P.crop((x0, y0, x0 + w, y0 + h))
    if shade:
        blk = Image.new('RGBA', P.size, (0, 0, 0, int(255 * shade)))
        P.alpha_composite(blk)
    if border:
        Q = Image.new('RGBA', (w + 2 * border, h + 2 * border), WHITE + (255,))
        Q.alpha_composite(P, (border, border))
        P = Q
    return P


# ================================================================== shots (t = seconds inside the shot)
def hero(t, D, title=True):
    c = base_bg(glow=(560, 900), glow_r=950, glow_a=0.5, lines=30)
    slab(c, prog(t, 0.0, 0.42), 980, 1330, RED, 0.92)
    num = text_layer('23', 'BarlowCondensed-800', 980, (255, 255, 255, 34), 0, 6, (255, 255, 255, 120))
    paste(c, num, (W - num.size[0]) / 2 + 10, 660, 1.0, (prog(t, 0.05, 0.5), 'up'))
    tri_geom(c, [(120, 780), (980, 900), (300, 1330)], clamp((t - 0.55) / 0.8), fill_a=0.10, alpha=0.9)
    cut = A.setdefault('hero_cut', bottom_fade(fit(img('jordan_portrait.png'), h=1180), 0.16))
    dy = 50 * (1 - eo(t / D))
    paste(c, cut, (W - cut.size[0]) / 2 + 20, H - cut.size[1] - 40 + dy, clamp(t / 0.25), (prog(t, 0.0, 0.45), 'up'))
    shade_bottom(c, 1380, 0.55)
    if title:
        ctext(c, 'MICHAEL JORDAN · CHICAGO BULLS', 'BarlowSemiCondensed-700', 34, SILVER + (255,), 238, track=6, alpha=prog(t, 0.55, 0.3))
        ctext(c, 'THE TRIANGLE', 'BarlowCondensed-800', 168, WHITE + (255,), 290, track=2, wipe=(prog(t, 0.3, 0.38), 'up'))
        ctext(c, 'OFFENSE', 'BarlowCondensed-800', 168, RED + (255,), 462, track=4, wipe=(prog(t, 0.45, 0.38), 'up'))
    credit(c, 'Photo: NBA / agency · rights pending')
    return c


def arch(t, D):
    c = base_bg(glow=(300, 600), glow_r=800, glow_a=0.32, lines=26, rot=8)
    pj = A.setdefault('pj', framed(img('pj_lipofsky_1997.jpg'), (1000, 1000), cx=0.62, cy=0.42))
    paste(c, Image.new('RGBA', (1000, 6), RED + (255,)), 40, 384, 1.0, (prog(t, 0.0, 0.3), 'left'))
    paste(c, pj, 40, 394, 1.0, (prog(t, 0.05, 0.42), 'left'))
    tw = A.setdefault('tw', framed(img('Tex_Winter.jpg'), (330, 420), cx=0.5, cy=0.42, border=6))
    k = prog(t, 0.95, 0.4)
    paste(c, tw, 690, 880 + 40 * (1 - k), k)
    shade = Image.new('RGBA', (1000, 200))
    ds = ImageDraw.Draw(shade)
    for y in range(200):
        ds.line([(0, y), (1000, y)], fill=(0, 0, 0, int(200 * y / 200)))
    paste(c, shade, 40, 1194)
    ctext(c, 'PHIL JACKSON', 'BarlowCondensed-800', 70, WHITE + (255,), 1300, x=80, wipe=(prog(t, 0.45, 0.3), 'up'))
    ctext(c, 'HEAD COACH · 1997', 'BarlowSemiCondensed-600', 26, SILVER + (255,), 1250, x=82, track=4, alpha=prog(t, 0.55, 0.3))
    ctext(c, 'TEX WINTER', 'BarlowCondensed-800', 52, WHITE + (255,), 1318, x=1014, anchor='r', alpha=k)
    ctext(c, '2009', 'BarlowSemiCondensed-600', 24, SILVER + (255,), 1290, x=1014, anchor='r', track=4, alpha=k)
    ctext(c, 'THE ARCHITECTS', 'BarlowCondensed-800', 130, WHITE + (255,), 226, track=3, wipe=(prog(t, 0.12, 0.35), 'up'))
    # the clipboard court becomes the court: line art draws over the last 0.45 s
    q = clamp((t - (D - 0.5)) / 0.45)
    if q > 0:
        paste(c, court_lines(int(120 * q), 1.25, 0, 5), 0, 0)
    credit(c, 'Photos: Steve Lipofsky, Basketballphoto.com (CC BY-SA) · Donielle / Flickr (CC BY-SA 2.0), via Wikimedia Commons', 1866)
    return c


def team(t, D):
    c = base_bg(glow=(540, 1000), glow_r=900, glow_a=0.45, lines=28, rot=-8)
    for i, (n, x) in enumerate([('23', 30), ('33', 385), ('91', 740)]):
        L = text_layer(n, 'BarlowCondensed-800', 330, (255, 255, 255, 26), 0, 4, SILVER + (150,))
        paste(c, L, x, 600, 1.0, (prog(t, 0.05 + 0.08 * i, 0.4), 'up'))
    tr = A.setdefault('trio', bottom_fade(fit(img('trio.png'), w=1150), 0.14))
    paste(c, tr, (W - tr.size[0]) / 2, 1380 - tr.size[1] + 30 * (1 - eo(t / D)), 1.0, (prog(t, 0.08, 0.42), 'up'))
    shade_bottom(c, 1250, 0.5)
    ctext(c, 'EVERY PLAYER', 'BarlowCondensed-800', 140, WHITE + (255,), 236, track=2, wipe=(prog(t, 0.15, 0.32), 'up'))
    ctext(c, 'A THREAT.', 'BarlowCondensed-800', 140, RED + (255,), 396, track=3, wipe=(prog(t, 0.3, 0.32), 'up'))
    ctext(c, 'JORDAN 23  ·  PIPPEN 33  ·  RODMAN 91', 'BarlowSemiCondensed-700', 30, SILVER + (255,), 1372, track=5, alpha=prog(t, 0.5, 0.3))
    q = clamp((t - (D - 0.55)) / 0.5)
    if q > 0:
        blk = Image.new('RGBA', (W, H), (9, 9, 9, int(200 * q)))
        c.alpha_composite(blk)
        paste(c, court_lines(int(200 * q), 1.1, 0, 6), 0, 0, 1.0, (q, 'down'))
    credit(c, 'Photo: NBA / agency · rights pending')
    return c


def dyn1(t, D):
    c = base_bg(glow=(560, 1000), glow_r=900, glow_a=0.55, lines=24, rot=10)
    num = text_layer('23', 'BarlowCondensed-800', 900, RED + (235,), 0)
    paste(c, num, (W - num.size[0]) / 2, 560, 1.0, (prog(t, 0.0, 0.35), 'up'))
    cut = A.setdefault('hips', bottom_fade(fit(img('jordan_hips.png'), w=1120), 0.12))
    paste(c, cut, (W - cut.size[0]) / 2, H - cut.size[1] - 60 + 30 * (1 - eo(t / D)), 1.0, (prog(t, 0.05, 0.35), 'up'))
    shade_bottom(c, 1380, 0.55)
    ctext(c, 'MICHAEL JORDAN', 'BarlowSemiCondensed-700', 34, SILVER + (255,), 250, track=8, alpha=prog(t, 0.2, 0.3))
    ctext(c, 'THE GREATNESS.', 'BarlowCondensed-800', 150, WHITE + (255,), 300, track=2, wipe=(prog(t, 0.1, 0.32), 'up'))
    credit(c, 'Photo: NBA / agency · rights pending')
    return c


def dyn2(t, D):
    c = base_bg(glow=(540, 940), glow_r=850, glow_a=0.35, lines=26, rot=-10)
    ph = A.setdefault('trophy', framed(img('photo_p7_trophy.jpg'), (1080, 700), cx=0.5, cy=0.45))
    paste(c, ph, 0, 620, 1.0, (prog(t, 0.0, 0.4), 'up'))
    tri_geom(c, [(70, 560), (1010, 560), (540, 1400)], clamp((t - 0.3) / 0.9), fill_a=0.0, alpha=0.85, width=5)
    ctext(c, 'JORDAN · PIPPEN · THE TRIANGLE', 'BarlowSemiCondensed-700', 32, SILVER + (255,), 250, track=6, alpha=prog(t, 0.25, 0.3))
    ctext(c, 'THE SYSTEM.', 'BarlowCondensed-800', 160, WHITE + (255,), 298, track=3, wipe=(prog(t, 0.1, 0.32), 'up'))
    credit(c, 'Photo: NBA / agency · rights pending')
    return c


def dyn3(t, D):
    c = base_bg(glow=(300, 900), glow_r=900, glow_a=0.4, lines=22, rot=6)
    six = text_layer('6', 'BarlowCondensed-800', 1150, RED + (255,), 0)
    paste(c, six, 40, 430, 1.0, (prog(t, 0.0, 0.3), 'up'))
    ys = ['1991', '1992', '1993', None, '1996', '1997', '1998']
    y = 520
    for i, yr in enumerate(ys):
        if yr is None:
            paste(c, Image.new('RGBA', (360, 5), WHITE + (255,)), 620, y + 12, 1.0, (prog(t, 0.3, 0.25), 'left'))
            y += 44
            continue
        ctext(c, yr, 'BarlowCondensed-800', 118, WHITE + (255,), y, x=620, wipe=(prog(t, 0.08 + 0.06 * i, 0.22), 'up'))
        y += 126
    ctext(c, 'TWO THREE-PEATS', 'BarlowSemiCondensed-700', 34, SILVER + (255,), 1400 - 40, x=622, track=6, alpha=prog(t, 0.5, 0.3))
    ctext(c, 'CHAMPIONSHIPS', 'BarlowCondensed-800', 150, WHITE + (255,), 250, track=3, wipe=(prog(t, 0.05, 0.3), 'up'))
    return c


def end(t, D):
    c = base_bg(glow=(540, 820), glow_r=950, glow_a=0.5, lines=30)
    num = text_layer('23', 'BarlowCondensed-800', 760, (255, 255, 255, 26), 0, 5, (255, 255, 255, 90))
    paste(c, num, (W - num.size[0]) / 2, 520, 1.0, (prog(t, 0.0, 0.4), 'up'))
    tri_geom(c, [(110, 640), (970, 640), (540, 1290)], clamp((t - 0.05) / 0.7), fill_a=0.12, alpha=0.9)
    tr = A.setdefault('trio_end', bottom_fade(fit(img('trio.png'), w=1000), 0.2))
    paste(c, tr, (W - tr.size[0]) / 2, 1290 - tr.size[1], 1.0, (prog(t, 0.0, 0.4), 'up'))
    ctext(c, '1991 · 1992 · 1993 · 1996 · 1997 · 1998', 'BarlowSemiCondensed-700', 30, SILVER + (255,), 228, track=4, alpha=prog(t, 0.1, 0.3))
    ctext(c, 'ONE LEGENDARY', 'BarlowCondensed-800', 150, WHITE + (255,), 280, track=2, wipe=(prog(t, 0.05, 0.32), 'up'))
    ctext(c, 'OFFENSE.', 'BarlowCondensed-800', 150, RED + (255,), 436, track=4, wipe=(prog(t, 0.2, 0.32), 'up'))
    logo = A.setdefault('logo', fit(img('e2a-logo-2026.png'), h=150))
    k = prog(t, 0.7, 0.35)
    paste(c, logo, (W - logo.size[0]) / 2, 1318 + 20 * (1 - k), k)
    ctext(c, 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'BarlowSemiCondensed-700', 36, WHITE + (255,), 1492, track=4, alpha=prog(t, 0.95, 0.3))
    paste(c, Image.new('RGBA', (300, 4), RED + (255,)), 390, 1550, 1.0, (prog(t, 1.05, 0.3), 'left'))
    credit(c, 'Photos: NBA / agency · rights pending · 3D = E2A didactic reconstruction')
    return c


SHOTS = [('hero', hero, 3.6), ('arch', arch, 3.6), ('team', team, 2.75), ('dyn1', dyn1, 1.6), ('dyn2', dyn2, 2.4), ('dyn3', dyn3, 1.55), ('end', end, 2.4)]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--assets', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out', required=True)
    ap.add_argument('--cover')
    ap.add_argument('--only')
    ap.add_argument('--stills', help='write a PNG per shot at these relative times (comma list of fractions) instead of a video')
    a = ap.parse_args()
    A['dir'] = a.assets
    shots = [s for s in SHOTS if not a.only or s[0] in a.only.split(',')]
    if a.stills:
        for sid, fn, D in shots:
            for fr in [float(x) for x in a.stills.split(',')]:
                fn(fr * D, D).convert('RGB').save(f'{a.out}_{sid}_{fr:.2f}.jpg', quality=88)
        raise SystemExit
    if a.cover:
        hero(3.5, 3.6).convert('RGB').save(a.cover, quality=92)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    meta, at = [], 0.0
    for sid, fn, D in shots:
        n = int(round(D * FPS))
        for i in range(n):
            ff.stdin.write(fn(i / FPS, D).convert('RGB').tobytes())
        meta.append({'id': sid, 'plate': round(at, 3), 'dur': D})
        at += n / FPS
    ff.stdin.close()
    ff.wait()
    json.dump({'fps': FPS, 'total': round(at, 3), 'map': meta}, open(a.meta_out, 'w'), indent=1)
    print(a.out, round(at, 2), 's', meta)
