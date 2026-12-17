#!/usr/bin/env python3
"""E2A Hybrid Film Breakdown - the REAL-FOOTAGE LAYER (one renderer for the components of the brief):
  RealFootageLayer        source clip frames, real speed / slow / FREEZE (FreezeFrameAnalysis), by a time map
  SmartVerticalReframe    9:16 without black bars and WITHOUT deforming the broadcast: a horizontal crop window that follows the
                          key players (smoothed, clamped), shown full width in the middle band; above / below = the same frame
                          blurred and darkened (titles live above, subtitles below). The scorebug and every broadcaster mark stay
                          visible inside the band (never covered or removed). Optional punch-in = a narrower crop (no warp).
  CourtPerspectiveMapper  per-frame court homography (fbk_homography.py) -> every graphic is drawn ON the floor plane
  PlayerTrackingOverlay   floor rings under the players (keyframed court tracks, PCHIP-interpolated)
  TacticalArrow           a player's real path (from his track) or explicit court points, progressive draw, arrowhead
  PassTrajectory          the REAL pass line (passer at the release -> receiver at the catch, both read on the frames)
  ScreenIndicator         flat screen bar at the screener's feet, perpendicular to the screened defender
  DefensiveInfluenceZone  translucent floor disc (space / help zone)
  PlayerSpotlight         everything dimmed except the selected player (FreezeFrameAnalysis)
  court reveal            the court geometry drawn line by line on a frame (RealityTo3DTransition, first half)
  dissolve                cross-dissolve into another video (the 3D plate) at the end of a segment (RealityTo3DTransition)
  tag                     small label above a player (white / gold / red plate), output space
Spec (JSON): see E2A_HybridPipeline_Documentation.md. Times of graphics are segment-local seconds; tracks/pass times are CLIP seconds.
  python3 tools/film_breakdown/fbk_real.py SPEC.json
"""
import argparse, json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fbk_court as C  # noqa: E402

OW, OH = 1080, 1920
COL = {'gold': (77, 162, 201), 'white': (255, 255, 255), 'red': (58, 72, 229), 'navy': (61, 28, 11), 'deepgold': (47, 132, 169)}  # BGR
FONT_DIRS = ['/usr/share/fonts/opentype/inter', '/usr/share/fonts/truetype/inter']


def font(size, weight='Bold'):
    for d in FONT_DIRS:
        for n in (f'Inter-{weight}.otf', f'Inter-{weight}.ttf', 'Inter-Bold.otf'):
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def env(t, fr, to, fade=0.25):
    """0..1 opacity of a graphic alive in [fr, to] (fade in/out)"""
    if t < fr or t > to:
        return 0.0
    return min(1.0, (t - fr) / fade if fade else 1.0, (to - t) / fade if fade else 1.0)


class Tracks:
    """court tracks: {"PID": {"frames": [...], "xy": [[X, Y], ...]}} or {frame: {PID: [X, Y]}} (annot_court.json style)"""

    def __init__(self, data, fps=30.0):
        self.fps = fps
        per = {}
        if all(k.isdigit() for k in data if not k.startswith('_')):
            for f, d in data.items():
                if f.startswith('_'):
                    continue
                for pid, xy in d.items():
                    per.setdefault(pid, []).append((int(f), xy))
        else:
            for pid, d in data.items():
                per[pid] = list(zip(d['frames'], d['xy']))
        self.f = {}
        for pid, kv in per.items():
            kv.sort()
            fr = np.array([k for k, _ in kv], float)
            xy = np.array([v for _, v in kv], float)
            if len(fr) >= 3:
                self.f[pid] = (fr, PchipInterpolator(fr, xy, axis=0, extrapolate=False), xy)
            else:
                self.f[pid] = (fr, None, xy)

    def at(self, pid, t):
        fr, f, xy = self.f[pid]
        x = t * self.fps
        if x <= fr[0]:
            return xy[0]
        if x >= fr[-1]:
            return xy[-1]
        if f is None:
            return np.array([np.interp(x, fr, xy[:, 0]), np.interp(x, fr, xy[:, 1])])
        return f(x)

    def path(self, pid, t0, t1, n=40):
        return np.array([self.at(pid, t0 + (t1 - t0) * i / (n - 1)) for i in range(n)])


class Clip:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.cache, self.pos = {}, -1

    def frame(self, i):
        i = max(0, min(self.n - 1, int(i)))
        if i in self.cache:
            return self.cache[i]
        if i != self.pos + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = self.cap.read()
        self.pos = i
        if len(self.cache) > 12:
            self.cache.pop(next(iter(self.cache)))
        self.cache[i] = f
        return f


class Mapper:
    """CourtPerspectiveMapper: per-frame H (court -> source px)"""

    def __init__(self, Hs):
        self.H = {int(k): np.array(v, float) for k, v in Hs.items()}
        self.keys = sorted(self.H)

    def h(self, i):
        i = int(round(i))
        i = min(self.keys, key=lambda k: abs(k - i)) if i not in self.H else i
        return self.H[i]

    def img(self, i, XY):
        P = np.float32(XY).reshape(-1, 1, 2)
        return cv2.perspectiveTransform(P, self.h(i)).reshape(-1, 2)

    def px_per_m(self, i, XY):
        a = self.img(i, [XY, (XY[0] + 0.5, XY[1]), (XY[0], XY[1] + 0.5)])
        return (np.hypot(*(a[1] - a[0])) + np.hypot(*(a[2] - a[0])))   # mean of the two 0.5 m steps * 2


class Overlay:
    """draws floor graphics on a source-resolution BGR frame (alpha blended layers, anti-aliased)"""

    def __init__(self, M, T, body_k=1.55):
        self.M, self.T, self.body_k = M, T, body_k

    def body_h(self, fi, xy):
        return self.body_k * self.M.px_per_m(fi, xy)

    @staticmethod
    def blend(img, layer, mask, a):
        if a <= 0:
            return
        m = (mask.astype(np.float32) / 255.0 * a)[..., None]
        img[:] = (img.astype(np.float32) * (1 - m) + layer.astype(np.float32) * m).astype(np.uint8)

    def _poly(self, fi, pts, close=False):
        return np.int32(np.round(self.M.img(fi, pts) * 4))     # 2-bit sub-pixel (shift=2)

    def ring(self, img, fi, xy, color, a, r=0.55, grow=1.0, fill=0.22, width=3):
        th = np.linspace(0, 2 * np.pi, 72)
        rr = r * (0.6 + 0.4 * grow)
        pts = np.c_[xy[0] + rr * np.cos(th), xy[1] + rr * np.sin(th)]
        P = self._poly(fi, pts)
        lay = img.copy()
        mask = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(mask, [P], 255, cv2.LINE_AA, 2)
        lay[:] = COL[color]
        self.blend(img, lay, mask, a * fill)
        mask[:] = 0
        cv2.polylines(mask, [P], True, 255, width, cv2.LINE_AA, 2)
        self.blend(img, lay, mask, a)

    def disc(self, img, fi, xy, color, a, r=1.2, fill=0.28):
        th = np.linspace(0, 2 * np.pi, 72)
        P = self._poly(fi, np.c_[xy[0] + r * np.cos(th), xy[1] + r * np.sin(th)])
        lay = np.empty_like(img)
        lay[:] = COL[color]
        mask = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(mask, [P], 255, cv2.LINE_AA, 2)
        mask = cv2.GaussianBlur(mask, (0, 0), 6)
        self.blend(img, lay, mask, a * fill)
        m2 = np.zeros(img.shape[:2], np.uint8)
        cv2.polylines(m2, [P], True, 255, 2, cv2.LINE_AA, 2)
        self.blend(img, lay, m2, a * 0.8)

    def polyline(self, img, fi, pts, color, a, u=1.0, width_m=0.11, dashed=False, arrow=True, outline=True):
        """court polyline drawn as a floor ribbon (width in metres), progressive (u = 0..1 of its length)"""
        pts = np.asarray(pts, float)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        L = seg.sum()
        if L < 1e-3 or u <= 0:
            return
        s = np.r_[0, np.cumsum(seg)]
        keep = s <= u * L
        cut = np.interp(u * L, s, np.arange(len(pts)))
        i = int(cut)
        P = list(pts[keep])
        if i < len(pts) - 1:
            P.append(pts[i] + (pts[i + 1] - pts[i]) * (cut - i))
        P = np.array(P)
        if len(P) < 2:
            return
        head = 0.5 if arrow else 0.0
        if arrow and u > 0.15:     # stop the ribbon under the arrowhead
            d = P[-1] - P[-2]
            d = d / (np.hypot(*d) or 1)
            tip = P[-1]
            P[-1] = tip - d * head * 0.8
        lay = np.empty_like(img)
        lay[:] = COL[color]
        mask = np.zeros(img.shape[:2], np.uint8)
        # ribbon: offset polygon in court space
        def ribbon(Q, w):
            n = np.gradient(Q, axis=0)
            n = np.c_[-n[:, 1], n[:, 0]]
            n /= np.maximum(1e-6, np.hypot(n[:, 0], n[:, 1]))[:, None]
            return np.r_[Q + n * w / 2, (Q - n * w / 2)[::-1]]
        if dashed:
            acc, on, cur = 0.0, True, [P[0]]
            dl, gl = 0.45, 0.3
            pieces = []
            for a0, b0 in zip(P, P[1:]):
                d = np.hypot(*(b0 - a0))
                pos = 0.0
                while pos < d:
                    lim = (dl if on else gl) - acc
                    step = min(lim, d - pos)
                    pos += step
                    acc += step
                    pt = a0 + (b0 - a0) * (pos / d)
                    if on:
                        cur.append(pt)
                    if acc >= (dl if on else gl) - 1e-9:
                        if on and len(cur) > 1:
                            pieces.append(np.array(cur))
                        on, acc, cur = not on, 0.0, [pt]
            if on and len(cur) > 1:
                pieces.append(np.array(cur))
        else:
            pieces = [P]
        for Q in pieces:
            if len(Q) >= 2:
                cv2.fillPoly(mask, [self._poly(fi, ribbon(Q, width_m))], 255, cv2.LINE_AA, 2)
        if arrow and u > 0.15:
            d = tip - P[-2] if len(P) > 1 else np.array([0, 1.0])
            d = d / (np.hypot(*d) or 1)
            n = np.array([-d[1], d[0]])
            tri = [tip, tip - d * head + n * head * 0.55, tip - d * head - n * head * 0.55]
            cv2.fillPoly(mask, [self._poly(fi, tri)], 255, cv2.LINE_AA, 2)
        if outline:
            sh = cv2.dilate(mask, np.ones((3, 3), np.uint8))
            dark = np.zeros_like(img)
            self.blend(img, dark, sh, a * 0.45)
        self.blend(img, lay, mask, a * 0.95)

    def screen(self, img, fi, xy, target_xy, a, color='white'):
        d = np.asarray(target_xy, float) - np.asarray(xy, float)
        d = d / (np.hypot(*d) or 1)
        n = np.array([-d[1], d[0]])
        c = np.asarray(xy, float) + d * 0.32
        w, t = 0.62, 0.09
        bar = [c + n * w - d * t, c + n * w + d * t, c - n * w + d * t, c - n * w - d * t]
        lay = np.empty_like(img)
        lay[:] = COL[color]
        mask = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(mask, [self._poly(fi, bar)], 255, cv2.LINE_AA, 2)
        sh = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        self.blend(img, np.zeros_like(img), sh, a * 0.5)
        self.blend(img, lay, mask, a)

    def court(self, img, fi, u, a, rules='nba', color='gold', width=3):
        """progressive court geometry (lines drawn one after the other)"""
        Ls = C.lines(rules)
        lens = [np.hypot(*np.diff(np.float32(L), axis=0).T).sum() for L in Ls]
        tot = sum(lens)
        left = u * tot
        lay = np.empty_like(img)
        lay[:] = COL[color]
        mask = np.zeros(img.shape[:2], np.uint8)
        for L, ln in zip(Ls, lens):
            if left <= 0:
                break
            P = np.float32(L)
            k = min(1.0, left / ln)
            left -= ln
            seg = np.hypot(*np.diff(P, axis=0).T)
            s = np.r_[0, np.cumsum(seg)]
            m = s <= k * ln
            Q = list(P[m])
            j = int(np.searchsorted(s, k * ln))
            if 0 < j < len(P):
                Q.append(P[j - 1] + (P[j] - P[j - 1]) * ((k * ln - s[j - 1]) / max(1e-6, seg[j - 1])))
            if len(Q) >= 2:
                cv2.polylines(mask, [self._poly(fi, Q)], False, 255, width, cv2.LINE_AA, 2)
        glow = cv2.GaussianBlur(mask, (0, 0), 5)
        self.blend(img, lay, glow, a * 0.6)
        self.blend(img, lay, mask, a)

    def spotlight(self, img, fi, xy, a, dim=0.62):
        bh = self.body_h(fi, xy)
        c = self.M.img(fi, [xy])[0]
        mask = np.full(img.shape[:2], 255, np.uint8)
        cv2.ellipse(mask, (int(c[0]), int(c[1] - bh * 0.42)), (int(bh * 0.5), int(bh * 0.72)), 0, 0, 360, 0, -1, cv2.LINE_AA)
        mask = cv2.GaussianBlur(mask, (0, 0), max(3, bh * 0.08))
        self.blend(img, np.zeros_like(img), mask, a * dim)


def reframe_centres(spec, clip_times, M, T):
    """SmartVerticalReframe: crop centre (source px) for each output frame, following the key players, smoothed"""
    rf = spec.get('reframe', {})
    keys = rf.get('keys', [])
    W = rf.get('W', 1200)
    sw = spec.get('srcW', 1768)
    cx = []
    for t in clip_times:
        fi = t * T.fps
        if keys:
            xs = M.img(fi, [T.at(k, t) for k in keys])[:, 0]
            cx.append((xs.min() + xs.max()) / 2 + rf.get('bias', 0))
        else:
            cx.append(sw / 2)
    cx = np.array(cx, float)
    sig = rf.get('smooth', 8)
    if sig and len(cx) > 3:
        k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
        k /= k.sum()
        pad = np.r_[np.full(3 * sig, cx[0]), cx, np.full(3 * sig, cx[-1])]
        cx = np.convolve(pad, k, mode='valid')
    return np.clip(cx, W / 2, sw - W / 2)


_NAVY_BG = {}


def navy_bg():
    """V002 editorial background: clean navy vertical gradient (#12264D -> #0B1C3D -> #060E20), no blurred copy of the frame"""
    if 'bg' not in _NAVY_BG:
        y = np.linspace(0, 1, OH)[:, None]
        top, mid, bot = np.array([77, 38, 18.]), np.array([61, 28, 11.]), np.array([32, 14, 6.])     # BGR
        col = np.where(y[..., None] < 0.5, top + (mid - top) * (y[..., None] / 0.5), mid + (bot - mid) * ((y[..., None] - 0.5) / 0.5))
        _NAVY_BG['bg'] = np.repeat(col, OW, axis=1).astype(np.uint8)
    return _NAVY_BG['bg']


def compose(src, cx, W, ycen=900, bg_dim=0.34, bg='blur', hairline=True, feather=0):
    """9:16 frame: the crop window full width in the middle band (no warp). bg 'blur' (V001: blurred darkened full frame behind)
    or 'navy' (V002 editorial layout: clean navy gradient, titles above / subtitles below); feather = px of soft band edge"""
    h, w = src.shape[:2]
    if bg == 'navy':
        return _compose_navy(src, cx, W, ycen, hairline, feather)
    small = cv2.resize(src, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    s = OH / small.shape[0]
    bg = cv2.resize(small, (int(small.shape[1] * s), OH), interpolation=cv2.INTER_LINEAR)
    x0 = int(max(0, min(bg.shape[1] - OW, cx * bg.shape[1] / w - OW / 2)))
    bg = bg[:, x0:x0 + OW]
    bg = cv2.GaussianBlur(bg, (0, 0), 18)
    navy = np.empty_like(bg)
    navy[:] = COL['navy']
    bg = cv2.addWeighted(bg, bg_dim, navy, 0.35, 0)
    a = int(round(cx - W / 2))
    W = int(round(W))
    a = int(max(0, min(w - W, a)))
    crop = src[:, a:a + int(W)]
    sc = OW / W
    ch = int(round(h * sc))
    crop = cv2.resize(crop, (OW, ch), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
    top = int(round(ycen - ch / 2))
    out = bg.copy()
    y0, y1 = max(0, top), min(OH, top + ch)
    out[y0:y1] = crop[y0 - top:y1 - top]
    # soft gold hairlines on the band edges
    for y in (y0, y1 - 1):
        cv2.line(out, (0, y), (OW, y), COL['gold'], 2, cv2.LINE_AA)
    return out, (a, top, sc)


def _compose_navy(src, cx, W, ycen, hairline, feather):
    h, w = src.shape[:2]
    a = int(max(0, min(w - int(round(W)), int(round(cx - W / 2)))))
    W = int(round(W))
    crop = src[:, a:a + W]
    sc = OW / W
    ch = int(round(h * sc))
    crop = cv2.resize(crop, (OW, ch), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
    top = int(round(ycen - ch / 2))
    out = navy_bg().copy()
    y0, y1 = max(0, top), min(OH, top + ch)
    band = crop[y0 - top:y1 - top]
    if feather > 0:
        m = np.ones((y1 - y0, 1, 1), np.float32)
        f = min(feather, (y1 - y0) // 4)
        ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None, None]
        if y0 > 0:
            m[:f] = ramp
        if y1 < OH:
            m[-f:] = ramp[::-1]
        out[y0:y1] = (band * m + out[y0:y1] * (1 - m)).astype(np.uint8)
    else:
        out[y0:y1] = band
    if hairline:
        for y in (y0, y1 - 1):
            if 0 < y < OH - 1:
                cv2.line(out, (0, y), (OW, y), COL['gold'], 2, cv2.LINE_AA)
    return out, (a, top, sc)


_DISPLAY = {}


def display_font(size, path=None):
    """Anton (E2A display face) if available, else Inter Black/Bold"""
    k = (size, path)
    if k not in _DISPLAY:
        for p in [path, os.environ.get('E2A_ANTON'), '/tmp/sp/fonts/Anton.ttf', '/usr/share/fonts/truetype/anton/Anton-Regular.ttf']:
            if p and os.path.exists(p):
                _DISPLAY[k] = ImageFont.truetype(p, size)
                break
        else:
            _DISPLAY[k] = font(size, 'Black')
    return _DISPLAY[k]


def draw_type(out, blocks, lt):
    """E2A kinetic typography in output space (V002 hook / CTA): blocks = [{'from','to','lines':[{'text','size','color','y','pop'}],
    'fade'}]; a line is fully visible from its block's start (first frame works muted); at 'pop' (local s) it punches in
    (scale 1.14 -> 1.0 over 0.18 s) - the emphasis on the word the voice says."""
    live = [b for b in blocks if b.get('from', 0) <= lt <= b.get('to', 1e9)]
    if not live:
        return out
    im = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).convert('RGBA')
    for b in live:
        a = env(lt, b.get('from', 0), b.get('to', 1e9), b.get('fade', 0.0) or 0.0) if b.get('fade') else 1.0
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
        for ln in b['lines']:
            if lt < ln.get('show', -1e9):
                continue
            k = 1.0
            if 'pop' in ln and ln['pop'] <= lt < ln['pop'] + 0.18:
                k = 1.14 - 0.14 * ease((lt - ln['pop']) / 0.18)
            size = int(ln['size'] * k)
            f = display_font(size, ln.get('font'))
            tw = d.textlength(ln['text'], font=f)
            x = OW / 2 - tw / 2
            y = ln['y'] - size * (k - 1) * 0.5
            col = {'gold': (201, 162, 77), 'white': (255, 255, 255), 'red': (229, 72, 58)}.get(ln.get('color', 'white'), (255, 255, 255))
            al = int(255 * a)
            ds.text((x, y + 5), ln['text'], font=f, fill=(0, 0, 0, int(al * 0.6)))
            d.text((x, y), ln['text'], font=f, fill=col + (al,))
        from PIL import ImageFilter
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
        im = Image.alpha_composite(im, lay)
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)


def draw_tags(out, tags, xf, fontcache={}):
    if not tags:
        return out
    im = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im, 'RGBA')
    for (x, y, text, tone, a, size) in tags:
        f = fontcache.setdefault(size, font(size))
        tw = d.textlength(text, font=f)
        pad = 12
        bx0, by0 = x - tw / 2 - pad, y - size - 2 * pad
        bg = {'gold': (201, 162, 77), 'red': (229, 72, 58), 'white': (255, 255, 255), 'navy': (11, 28, 61)}[tone]
        fg = (11, 28, 61) if tone in ('gold', 'white') else (255, 255, 255)
        al = int(255 * a)
        d.rounded_rectangle([bx0, by0, x + tw / 2 + pad, y - pad * 0.5], radius=8, fill=bg + (int(al * 0.95),))
        d.polygon([(x - 9, y - pad * 0.5), (x + 9, y - pad * 0.5), (x, y + 6)], fill=bg + (int(al * 0.95),))
        d.text((x - tw / 2, by0 + pad * 0.55), text, font=f, fill=fg + (al,))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def clip_time(seg, lt):
    """segment time map: 'map' [[local, clip], ...] (0 slope = freeze) or src0/src1 at real speed"""
    if 'map' in seg:
        m = seg['map']
        if lt <= m[0][0]:
            return m[0][1]
        for (a, pa), (b, pb) in zip(m, m[1:]):
            if a <= lt <= b:
                return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
        return m[-1][1]
    if 'freeze' in seg:
        return seg['freeze']
    return seg['src0'] + lt * seg.get('speed', 1.0)


def render(spec):
    fps = spec.get('fps', 30)
    clip = Clip(spec['clip'])
    T = Tracks(json.load(open(spec['tracks'])), clip.fps)
    Hd = json.load(open(spec['homography']))
    M = Mapper(Hd.get('H', Hd))
    ov = Overlay(M, T, spec.get('body_k', 1.55))
    W0 = spec.get('reframe', {}).get('W', 1200)
    ycen = spec.get('reframe', {}).get('ycen', 900)
    for seg in spec['segments']:
        n = int(round(seg['dur'] * fps))
        times = [clip_time(seg, i / fps) for i in range(n)]
        sseg = dict(spec, reframe=dict(spec.get('reframe', {}), **seg.get('reframe', {})))
        cxs = reframe_centres(sseg, times, M, T)
        diss = None
        if seg.get('dissolve'):
            dz = seg['dissolve']
            diss = cv2.VideoCapture(dz['video'])
            diss.set(cv2.CAP_PROP_POS_FRAMES, int(round(dz['from'] * fps)))
        out_path = seg['out']
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(fps), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', out_path], stdin=subprocess.PIPE)
        for i in range(n):
            lt = i / fps
            ct = times[i]
            fi = ct * clip.fps
            if seg.get('blend'):            # V002: fractional clip times (slow motion) blend the two neighbour frames (no stutter)
                f0 = int(np.floor(fi + 1e-6)); fr = fi - f0
                src = clip.frame(f0).copy() if fr < 0.08 or fr > 0.92 else cv2.addWeighted(clip.frame(f0), 1 - fr, clip.frame(f0 + 1), fr, 0)
                if fr > 0.92:
                    src = clip.frame(f0 + 1).copy()
            else:
                src = clip.frame(round(fi)).copy()
            img = src
            tags = []
            for g in seg.get('ov', []):
                a = env(lt, g.get('from', 0), g.get('to', seg['dur']), g.get('fade', 0.25))
                if a <= 0:
                    continue
                k = g['type']
                u = ease((lt - g.get('from', 0)) / max(1e-6, g.get('draw', 0.5)))
                if k == 'ring':
                    ov.ring(img, fi, T.at(g['p'], ct), g.get('color', 'gold'), a, g.get('r', 0.55), grow=ease((lt - g.get('from', 0)) / 0.3))
                elif k == 'zone':
                    xy = T.at(g['p'], ct) if 'p' in g else g['at']
                    ov.disc(img, fi, xy, g.get('color', 'gold'), a, g.get('r', 1.2))
                elif k == 'path':
                    pts = g['pts'] if 'pts' in g else T.path(g['p'], g['t0'], g['t1'])
                    ov.polyline(img, fi, pts, g.get('color', 'gold'), a, u, g.get('w', 0.12), g.get('dashed', False), g.get('arrow', True))
                elif k == 'pass':
                    pa, pb = T.at(g['a'], g['ta']), T.at(g['b'], g['tb'])
                    ov.polyline(img, fi, [pa, pb], g.get('color', 'gold'), a, u, 0.09, g.get('dashed', False), True)
                elif k == 'screen':
                    ov.screen(img, fi, T.at(g['p'], ct), T.at(g['target'], ct), a, g.get('color', 'white'))
                elif k == 'spot':
                    ov.spotlight(img, fi, T.at(g['p'], ct), a, g.get('dim', 0.62))
                elif k == 'court':
                    ov.court(img, fi, u, a, g.get('rules', 'nba'), g.get('color', 'gold'))
                elif k == 'tag':
                    xy = T.at(g['p'], ct)
                    c = M.img(fi, [xy])[0]
                    tags.append((c, ov.body_h(fi, xy), g['text'], g.get('tone', 'white'), a, g.get('size', 30)))
            # punch-in (narrower crop) keyed in local time: reframe 'W' keys [[t, W], ...]
            W = seg.get('reframe', {}).get('W', W0)
            if seg.get('wkeys'):
                ks = seg['wkeys']
                W = float(np.interp(lt, [k[0] for k in ks], [k[1] for k in ks]))
            cx = cxs[i]
            if seg.get('cxk'):                  # V002: explicit crop-centre keys [[local s, source px], ...] (precomputed, smoothed)
                ks = seg['cxk']
                cx = float(np.interp(lt, [k[0] for k in ks], [k[1] for k in ks]))

            def _cx(t):          # a player's image x (source px) or a fixed px
                return float(M.img(fi, [T.at(t['p'], ct)])[0][0]) if 'p' in t else float(t['px'])
            if seg.get('cx_from'):
                cx = _cx(seg['cx_from'])
            if seg.get('cx_to'):
                ks = seg['cx_to'].get('k', [[0, 0], [1, 1]])
                u = ease(float(np.interp(lt, [k[0] for k in ks], [k[1] for k in ks])))
                cx = cx + (_cx(seg['cx_to']) - cx) * u
            cx = min(max(cx, W / 2), src.shape[1] - W / 2)
            yc = seg.get('ycen', ycen)
            if seg.get('ykeys'):                # V002: band centre keys [[local s, y], ...] (eased), e.g. to the 3D match position
                ks = seg['ykeys']
                yc = float(np.interp(lt, [k[0] for k in ks], [k[1] for k in ks]))
            out, (ax, top, sc) = compose(img, cx, W, yc, bg=seg.get('bg', spec.get('bg', 'blur')),
                                         hairline=seg.get('hairline', spec.get('hairline', True)), feather=seg.get('feather', spec.get('feather', 0)))
            if tags:
                out = draw_tags(out, [((c[0] - ax) * sc, top + (c[1] - bh * 1.12) * sc, text, tone, a, size) for c, bh, text, tone, a, size in tags], None)
            if diss is not None:
                dz = seg['dissolve']
                t0 = dz['at']
                if lt >= t0:
                    ok, f3 = diss.read()
                    if ok:
                        al = ease((lt - t0) / dz.get('dur', 0.3))
                        out = cv2.addWeighted(out, 1 - al, cv2.resize(f3, (OW, OH)), al, 0)
            if seg.get('type'):
                out = draw_type(out, seg['type'], lt)
            if seg.get('scale', 1) != 1:          # low-res preview
                pass
            ff.stdin.write(out.tobytes())
        ff.stdin.close()
        ff.wait()
        print('wrote', out_path, n, 'frames', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    sp = json.load(open(a.spec))
    if a.only:
        sp['segments'] = [s for s in sp['segments'] if s['id'] in a.only]
    render(sp)
