"""E2A premium compositing components (V003, reusable for E2A and client reels).

Frame-level building blocks for real-footage campaigns, all numpy/PIL/OpenCV:
  - type:        text_img (tracked letters), shadowed, paste_c (centred paste with mask reveal), rise-from-line reveal
  - planes:      quad(), plane_warp() -> put any RGBA graphic on a tracked floor/wall plane (homography from track3.py)
  - blending:    paint() floor/wall paint that keeps the wood grain / wall texture, over() normal comp,
                 occlusion by person/ball mattes (YOLO11-seg + guided filter from mattes3.py)
  - ball reveal: sweep_mask() reveal that follows a real ball trajectory (ball stays in front)
  - motion:      ease/env envelopes; dashed polylines; floor ellipses (rings) projected through a homography
Colour policy (E2A family): white, black, E2A orange accent only when it carries meaning; no neon, no glow abuse.
"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
WHITE = (255, 255, 255); BLACK = (12, 12, 12)
ORANGE = (243, 130, 15)       # V006 family accent (same orange as the Spain Team Tours campaign)
GOLD = (201, 162, 77)         # E2A brand gold (thin lines, details)
FONTS = '/tmp/a03/template/public/fonts/e2a/'
_FC = {}
def F(name, size):
    k = (name, size)
    if k not in _FC: _FC[k] = ImageFont.truetype(FONTS + name + '.woff2', size)
    return _FC[k]
TITLE = 'BarlowCondensed-800'; TITLE7 = 'BarlowCondensed-700'; TITLE6 = 'BarlowCondensed-600'
SUB = 'BarlowSemiCondensed-600'; SUB7 = 'BarlowSemiCondensed-700'; SUB5 = 'BarlowSemiCondensed-500'

def ease(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def env(t, a, b, fi=0.25, fo=0.25):
    if t < a or t > b: return 0.0
    return min(1.0, ease((t - a) / fi) if fi > 0 else 1.0, ease((b - t) / fo) if fo > 0 else 1.0)

def text_img(s, font, fill=WHITE, track=0):
    asc, desc = font.getmetrics(); ws = [font.getlength(c) for c in s]
    w = int(sum(ws) + track * (len(s) - 1)) + 8; h = asc + desc + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 4
    for c, cw in zip(s, ws): d.text((x, 4), c, font=font, fill=fill); x += cw + track
    return im.crop(im.getbbox()) if im.getbbox() else im

def rich(parts, font, track=0, gap=None):
    """one line made of (text, colour) parts, e.g. [('THE EUROPEAN ', WHITE), ('CHALLENGE', ORANGE)]"""
    ims = [text_img(s, font, c, track) for s, c in parts]; gap = int(font.size * 0.22) if gap is None else gap
    asc, desc = font.getmetrics(); h = max(i.size[1] for i in ims)
    w = sum(i.size[0] for i in ims) + gap * (len(ims) - 1); out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); x = 0
    for i in ims: out.alpha_composite(i, (x, h - i.size[1])); x += i.size[0] + gap
    return out

def stack(ims, gap=10, align='c'):
    w = max(i.size[0] for i in ims); h = sum(i.size[1] for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for i in ims:
        x = (w - i.size[0]) // 2 if align == 'c' else 0
        out.alpha_composite(i, (x, y)); y += i.size[1] + gap
    return out

def shadowed(im, r=6, op=0.40, dy=2):
    a = np.array(im.getchannel('A')).astype(np.float32) * op
    sh = Image.new('RGBA', (im.size[0] + 4 * r, im.size[1] + 4 * r), (0, 0, 0, 0))
    m = Image.new('L', sh.size, 0); m.paste(Image.fromarray(a.astype(np.uint8)), (2 * r, 2 * r + dy))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(r))); sh.alpha_composite(im, (2 * r, 2 * r)); return sh

def with_alpha(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(Image.fromarray((np.array(im.getchannel('A')) * max(a, 0)).astype(np.uint8))); return im

def rise(im, k, soft=0.12):
    """rise-from-line reveal: the graphic slides up out of an invisible baseline (bottom edge), k 0..1"""
    if k >= 1: return im, 0
    w, h = im.size; dy = int((1 - k) * h * 0.55)
    a = np.array(im.getchannel('A')).astype(np.float32)
    rows = np.arange(h)[:, None] + dy
    m = np.clip((h - rows) / max(1, h * soft), 0, 1)
    out = im.copy(); out.putalpha(Image.fromarray((a * m).astype(np.uint8))); return out, dy

def paste_c(canvas, im, cx, cy, alpha=1.0, dy=0, reveal=1.0):
    if alpha <= 0: return
    if reveal < 1:
        im, d2 = rise(im, reveal); dy += d2
    canvas.alpha_composite(with_alpha(im, alpha), (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2 + dy)))

# ---------------- planes ----------------
def quad(cx, cy, w, h, rot=0.0, persp=1.0, skew=0.0):
    """frame-0 quad (TL, TR, BR, BL) for a graphic lying on a plane: rot in degrees (baseline direction),
    persp<1 narrows the far (top) edge, skew shifts the top edge sideways (vanishing direction)."""
    p = np.array([[-w / 2 * persp + skew, -h / 2], [w / 2 * persp + skew, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], np.float32)
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot)); R = np.array([[c, -s], [s, c]], np.float32)
    return (p @ R.T + [cx, cy]).astype(np.float32)

def plane_warp(im, q0, Hn=None, ss=1):
    """warp an RGBA PIL image onto frame-0 quad q0, then through the tracked homography Hn (frame0->frame n).
    returns float32 premultiplied rgb (H,W,3) and alpha (H,W,1)."""
    a = np.array(im).astype(np.float32); h, w = a.shape[:2]
    src = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    M = cv2.getPerspectiveTransform(src, q0.astype(np.float32))
    if Hn is not None: M = Hn @ M
    a[..., :3] *= a[..., 3:] / 255
    o = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return o[..., :3], o[..., 3:] / 255

def occlude(al, m):
    """remove alpha where a person/ball matte (uint8 540x960) covers the graphic"""
    if m is None: return al
    mm = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    return al * (1 - np.clip(mm * 1.15, 0, 1))

def over(img, rgb_pm, al):
    return img * (1 - al) + rgb_pm

def paint(img, al, colour, strength=0.85, texture=0.55):
    """floor/wall paint: colour modulated by the local luminance of the plate so grain and lighting survive."""
    lum = img.mean(-1, keepdims=True); ref = cv2.GaussianBlur(lum, (0, 0), 25)[..., None] + 1
    mod = (lum / ref) ** texture
    col = np.array(colour, np.float32)[None, None] * mod
    a = al * strength
    return img * (1 - a) + col * a

def layer(img, rgb_pm, al, mode='over', colour=None, strength=0.85, texture=0.55):
    if mode == 'paint': return paint(img, al, colour, strength, texture)
    return over(img, rgb_pm, al)

def sweep_mask(xfront, soft=60, direction=-1):
    """horizontal reveal mask (H,W,1): visible where the ball has already passed.
    direction -1: ball travels right->left, so x > xfront is revealed."""
    x = np.arange(W, dtype=np.float32)[None, :, None]
    v = (x - xfront) / soft if direction < 0 else (xfront - x) / soft
    return np.clip(v + 0.5, 0, 1) * np.ones((H, 1, 1), np.float32)

def dashed(d, pts, fill, width=4, dash=22, gap=14):
    pts = np.asarray(pts, np.float32); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); L = seg.sum()
    if L < 1: return
    cum = np.concatenate([[0], np.cumsum(seg)])
    def at(s):
        i = min(np.searchsorted(cum, s, side='right') - 1, len(seg) - 1); u = (s - cum[i]) / max(seg[i], 1e-6)
        return tuple(pts[i] + (pts[i + 1] - pts[i]) * u)
    s = 0.0
    while s < L:
        e = min(L, s + dash); n = max(2, int((e - s) / 4))
        d.line([at(s + (e - s) * k / (n - 1)) for k in range(n)], fill=fill, width=width, joint='curve'); s = e + gap

def floor_ellipse(cx, cy, rx, ry, n=64):
    a = np.linspace(0, 2 * np.pi, n); return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1).astype(np.float32)

def proj(pts, Hn):
    return cv2.perspectiveTransform(np.asarray(pts, np.float32)[None], Hn)[0] if Hn is not None else np.asarray(pts, np.float32)
