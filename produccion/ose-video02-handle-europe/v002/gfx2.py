#!/usr/bin/env python3
"""V002 graphics/composite: titles, depth typography (text behind players via YOLO mattes), pass tracking line,
E2A x OSE logo reveal, Spain map, benefit pillars, subtitles with adaptive position, end card.
usage: gfx2.py A|B [nosubs] [preview t1 t2 ...]"""
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__)); import tl2
V = sys.argv[1]; NOSUBS = 'nosubs' in sys.argv
PREV = [float(x) for x in sys.argv[sys.argv.index('preview') + 1:]] if 'preview' in sys.argv else None
W, H, FPS = 1080, 1920, 30; NF = round(tl2.DUR[V] * FPS)
GOLD = (201, 162, 77); NAVY = (11, 28, 61); WHITE = (255, 255, 255)
FD = '/usr/share/fonts/opentype/inter/'; ANTON = '/tmp/ose7/gfx/Anton.ttf'
def F(p, s): return ImageFont.truetype(p, s)
LOG = '/mnt/project-files/E2A_X_OSE_SPAIN_TEAM_TOURS/V001/logos/'
E2A = Image.open(LOG + 'E2A_logo_2026_color.png').convert('RGBA'); E2A = E2A.crop(E2A.getbbox())
OSE = Image.open(LOG + 'OSE_Barcelona_white_transparent.png').convert('RGBA'); OSE = OSE.crop(OSE.getbbox())

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def env(t, a, b, fi=0.25, fo=0.25):
    if t < a or t > b: return 0.0
    return min(1, ease((t - a) / fi) if fi > 0 else 1, ease((b - t) / fo) if fo > 0 else 1)

def text_img(s, font, fill=WHITE, track=0):
    """RGBA image of a string with letter tracking."""
    asc, desc = font.getmetrics(); widths = [font.getlength(c) for c in s]
    w = int(sum(widths) + track * (len(s) - 1)) + 4; h = asc + desc + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 2
    for c, cw in zip(s, widths): d.text((x, 2), c, font=font, fill=fill); x += cw + track
    return im

def paste_c(canvas, im, cx, cy, alpha=1.0, dy=0, reveal=1.0):
    """paste centred, optional alpha and bottom-up mask reveal (0..1)."""
    if alpha <= 0: return
    im = im.copy()
    if reveal < 1:
        m = Image.new('L', im.size, 0); hh = int(im.size[1] * reveal)
        ImageDraw.Draw(m).rectangle([0, im.size[1] - hh, im.size[0], im.size[1]], fill=255)
        a = im.getchannel('A'); im.putalpha(Image.fromarray((np.array(a) * (np.array(m) / 255)).astype(np.uint8)))
    if alpha < 1: im.putalpha(Image.fromarray((np.array(im.getchannel('A')) * alpha).astype(np.uint8)))
    canvas.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2 + dy)))

def shadowed(im, r=6, op=0.45):
    a = np.array(im.getchannel('A')).astype(np.float32) * op
    sh = Image.new('RGBA', (im.size[0] + 4 * r, im.size[1] + 4 * r), (0, 0, 0, 0))
    m = Image.new('L', sh.size, 0); m.paste(Image.fromarray(a.astype(np.uint8)), (2 * r, 2 * r + 2))
    m = m.filter(ImageFilter.GaussianBlur(r)); sh.putalpha(m)
    sh.alpha_composite(im, (2 * r, 2 * r)); return sh

# ---------------- timeline helpers ----------------
SH = tl2.frames(V)
def shot_at(n):
    for s in SH:
        if s[1] <= n < s[2]: return s
MATTE = {}
def matte(n):
    s = shot_at(n); p = f'/tmp/ose7/pic/{V}/{s[0]}_matte.npz'
    if s[0] not in MATTE: MATTE[s[0]] = np.load(p)['m'] if os.path.exists(p) else None
    m = MATTE[s[0]]
    if m is None: return None
    return m[min(n - s[1], len(m) - 1)]

# ---------------- logo lockup with reveal + light sweep ----------------
def lockup(width):
    eh = int(width * 0.30); e = E2A.resize((int(E2A.size[0] * eh / E2A.size[1]), eh), Image.LANCZOS)
    ow = int(width * 0.52); o = OSE.resize((ow, int(OSE.size[1] * ow / OSE.size[0])), Image.LANCZOS)
    x = text_img('×', F(FD + 'Inter-Light.otf', int(eh * 0.42)), (255, 255, 255, 230))
    gap = int(width * 0.05); w = e.size[0] + x.size[0] + o.size[0] + 2 * gap; h = max(eh, o.size[1])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    im.alpha_composite(e, (0, (h - eh) // 2)); im.alpha_composite(x, (e.size[0] + gap, (h - x.size[1]) // 2))
    im.alpha_composite(o, (e.size[0] + 2 * gap + x.size[0], (h - o.size[1]) // 2)); return im
LOCK = {}
def draw_lockup(cv, t, t0, t1, cx, cy, width):
    if not (t0 <= t <= t1): return
    if width not in LOCK: LOCK[width] = lockup(width)
    L = LOCK[width]; d = ImageDraw.Draw(cv); a_out = env(t, t0, t1, 0.01, 0.35)
    # 1) gold line draws out from the centre
    k = ease((t - t0) / 0.30); half = int(L.size[0] / 2 * k + 10)
    lc = (*GOLD, int(255 * a_out * (1 - 0.6 * ease((t - t0 - 0.5) / 0.4))))
    d.rectangle([cx - half, cy + L.size[1] // 2 + 18, cx + half, cy + L.size[1] // 2 + 21], fill=lc)
    # 2) logos revealed by a vertical mask expanding from the line
    r = ease((t - t0 - 0.18) / 0.40)
    if r > 0:
        im = L.copy(); m = np.zeros((L.size[1], L.size[0]), np.float32); hh = int(L.size[1] * r)
        m[L.size[1] - hh:, :] = 1; a = np.array(im.getchannel('A')).astype(np.float32) * m
        # 3) light sweep across the logo alpha
        u = (t - t0 - 0.70) / 0.55
        if 0 < u < 1:
            xs = np.arange(L.size[0])[None, :] + np.arange(L.size[1])[:, None] * 0.35
            band = np.exp(-((xs - (u * (L.size[0] + 300) - 150)) / 40) ** 2)
            rgb = np.array(im)[..., :3].astype(np.float32); rgb = rgb + (255 - rgb) * band[..., None] * 0.55
            im = Image.fromarray(np.dstack([rgb.clip(0, 255), a]).astype(np.uint8), 'RGBA')
        else:
            im.putalpha(Image.fromarray(a.astype(np.uint8)))
        paste_c(cv, im, cx, cy, a_out, dy=int((1 - r) * 16))

# ---------------- Spain map ----------------
geo = json.load(open('/tmp/ose7/gfx/ESP.geo.json'))['features'][0]['geometry']['coordinates'][0]
LON0, LAT0 = -3.7, 40.0
def proj(lon, lat, cx=540, cy=840, s=78.0): return (cx + (lon - LON0) * s * np.cos(np.radians(LAT0)), cy - (lat - LAT0) * s)
SPAIN = [proj(*p) for p in geo]; BCN = proj(2.17, 41.39)
ARCS = [(-120, 260), (1200, 180), (1220, 1250), (-140, 1420), (300, -150)]
def bez(p0, p2, k):
    p1 = ((p0[0] + p2[0]) / 2 + (p2[1] - p0[1]) * 0.25, (p0[1] + p2[1]) / 2 - abs(p2[0] - p0[0]) * 0.25)
    ts = np.linspace(0, k, max(2, int(60 * k)))
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in ts]
def draw_map(cv, t, t0, t1):
    a = env(t, t0, t1, 0.3, 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(cv)
    k = ease((t - t0 - 0.1) / 0.7); n = max(2, int(len(SPAIN) * k)); pts = SPAIN[:n]
    if k >= 1: d.polygon(SPAIN, fill=(11, 28, 61, int(110 * a)))
    d.line(pts, fill=(255, 255, 255, int(235 * a)), width=4, joint='curve')
    tb = t - t0 - 0.75
    if tb > 0:
        for i, p0 in enumerate(ARCS):
            kk = ease((tb - i * 0.08) / 0.7)
            if kk > 0:
                pts = bez(p0, BCN, kk)
                for j in range(0, len(pts) - 1, 2): d.line([pts[j], pts[j + 1]], fill=(*GOLD, int(200 * a)), width=3)
                x, y = pts[-1]; d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(*GOLD, int(255 * a)))
        pr = (tb % 0.9) / 0.9; R = 10 + 40 * pr
        d.ellipse([BCN[0] - R, BCN[1] - R, BCN[0] + R, BCN[1] + R], outline=(*GOLD, int(220 * a * (1 - pr))), width=3)
        d.ellipse([BCN[0] - 11, BCN[1] - 11, BCN[0] + 11, BCN[1] + 11], fill=(*GOLD, int(255 * a)))
        lab = text_img('BARCELONA', F(FD + 'Inter-SemiBold.otf', 34), WHITE, track=7)
        paste_c(cv, lab, BCN[0] - 40, BCN[1] - 58, a * ease(tb / 0.4))

# ---------------- per-version design ----------------
FT_TITLE = F(ANTON, 190); FT_PIL = F(ANTON, 230); FT_PIL2 = F(ANTON, 172)
FT_SUB = F(FD + 'Inter-Bold.otf', 54); FT_SMALL = F(FD + 'Inter-SemiBold.otf', 32)
def subs_list():
    if V == 'B':
        o = tl2.N_OFF_B
        L = [(0.293, 2.56, 'Your team knows how to win at home.'), (5.20, 6.32, 'New opponents.'), (6.32, 7.68, 'Different systems.'),
             (7.68, 9.44, 'Decisions under pressure.'), (9.44, 11.36, "That's what makes you better."), (11.36, 13.44, 'Together with OSE Barcelona,'),
             (13.44, 16.72, 'E2A is bringing international teams to Spain.'), (16.72, 17.68, 'Train together.'), (17.68, 19.80, 'Compete against local clubs.'),
             (19.80, 22.30, 'Experience a different basketball culture.'), (22.32, 24.04, 'Bring your team to Spain.'), (24.04, 26.05, 'Take on the European challenge.')]
        return [(a + o, b + o, s) for a, b, s in L]
    return [(3.69, 5.64, 'Your team knows how to win at home.'), (5.78, 6.94, 'But how would you perform'), (6.94, 8.25, 'against European competition?'),
            (9.05, 10.17, 'New opponents.'), (10.17, 11.53, 'Different systems.'), (11.53, 13.29, 'Decisions under pressure.'),
            (13.29, 15.21, "That's what makes you better."), (15.21, 17.29, 'Together with OSE Barcelona,'), (17.29, 20.57, 'E2A is bringing international teams to Spain.'),
            (20.57, 21.53, 'Train together.'), (21.53, 23.65, 'Compete against local clubs.'), (23.65, 25.95, 'Experience a different basketball culture.'),
            (26.51, 28.15, 'Are you ready for European basketball?'), (28.59, 30.31, 'Bring your team to Spain.'), (30.31, 32.15, 'Take on the European challenge.')]
SUBS = subs_list()
def wrap(s, font, maxw=900):
    words = s.split(); lines = ['']
    for w_ in words:
        tr = (lines[-1] + ' ' + w_).strip()
        if font.getlength(tr) <= maxw: lines[-1] = tr
        else: lines.append(w_)
    if len(lines) == 2 and font.getlength(lines[0]) > 1.6 * font.getlength(lines[1]):   # balance two lines
        ws = s.split(); best = None
        for i in range(1, len(ws)):
            a, b = ' '.join(ws[:i]), ' '.join(ws[i:]); d_ = abs(font.getlength(a) - font.getlength(b))
            if font.getlength(a) <= maxw and font.getlength(b) <= maxw and (best is None or d_ < best[0]): best = (d_, [a, b])
        lines = best[1]
    return lines
SUBPOS = {}
def sub_y(a, b):
    """adaptive: pick the band with the least player coverage over the phrase."""
    key = (a, b)
    if key in SUBPOS: return SUBPOS[key]
    cands = [1440, 1580, 1300]; cost = [0, 0, 0]
    for n in range(int(a * FPS), min(int(b * FPS), NF - 1), 3):
        m = matte(n)
        if m is None: continue
        for i, y in enumerate(cands):
            cost[i] += m[int((y - 70) / 2):int((y + 70) / 2), 60:480].mean() + (i * 2.0)
    SUBPOS[key] = cands[int(np.argmin(cost))]
    for (a_, y_) in FIXY.get(V, []):
        if abs(a - a_) < 0.01: SUBPOS[key] = y_
    return SUBPOS[key]
FIXY = {'A': [(23.65, 860), (17.29, 1560), (15.21, 1560)]}
SUB_OFF = {'B': [(5.40, 8.10), (28.3, 99)], 'A': [(32.2, 99)]}[V]
SUBIMG = {}
def draw_subs(cv, t):
    if NOSUBS or any(a <= t <= b for a, b in SUB_OFF): return
    for a, b, s in SUBS:
        if a - 0.02 <= t < b:
            if s not in SUBIMG:
                ls = wrap(s, FT_SUB); ims = [text_img(l, FT_SUB) for l in ls]
                w = max(i.size[0] for i in ims); h = sum(i.size[1] for i in ims) + 6 * (len(ims) - 1)
                im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
                for i in ims: im.alpha_composite(i, ((w - i.size[0]) // 2, y)); y += i.size[1] + 6
                SUBIMG[s] = shadowed(im, 5, 0.5)
            al = min(1, (t - a + 0.02) / 0.08, (b - t) / 0.08)
            paste_c(cv, SUBIMG[s], W / 2, sub_y(a, b), max(0, al))

PASS = [(23, 394), (70, 431), (124, 471), (175, 518), (220, 573), (278, 604)]
def draw_pass(cv, t, t0):
    """trajectory line that follows the real ball (detected) of the pass, then fades."""
    u = (t - t0) * FPS
    if u < 0 or u > 26: return
    a = 1 if u < 12 else max(0, 1 - (u - 12) / 14)
    pts = [(x * 2, y * 2) for x, y in PASS]; k = min(len(pts), int(u) + 1)
    d = ImageDraw.Draw(cv)
    if k >= 2:
        d.line(pts[:k], fill=(*GOLD, int(120 * a)), width=14, joint='curve')
        d.line(pts[:k], fill=(255, 236, 190, int(255 * a)), width=5, joint='curve')
    if k == len(pts):
        x, y = pts[-1]; R = 28 + 6 * min(1, (u - 5) / 6)
        d.ellipse([x - R, y - R, x + R, y + R], outline=(*GOLD, int(255 * a)), width=4)

def depth_word(t, s, t0, t1, cy, font, idx=None, cx=W / 2):
    """returns (RGBA layer, alpha) for a word that sits BEHIND the players."""
    a = env(t, t0, t1, 0.18, 0.22)
    if a <= 0: return None
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im = shadowed(text_img(s, font, WHITE, track=4), 10, 0.30)
    paste_c(lay, im, cx, cy, a, dy=int((1 - ease((t - t0) / 0.25)) * 40), reveal=ease((t - t0) / 0.22))
    d = ImageDraw.Draw(lay); bw = int(im.size[0] * 0.32 * ease((t - t0 - 0.1) / 0.3))
    d.rectangle([cx - bw / 2, cy + im.size[1] / 2 - 6, cx + bw / 2, cy + im.size[1] / 2 - 1], fill=(*GOLD, int(255 * a)))
    if idx: paste_c(lay, text_img(idx, FT_SMALL, GOLD, track=6), cx, cy - im.size[1] / 2 - 10, a)
    return lay

def endcard(cv, t, t0, ctaT):
    draw_lockup(cv, t, t0 + 0.15, 99, W / 2, 540, 620)
    f1 = F(ANTON, 132)
    for i, (s, col) in enumerate([('BRING YOUR TEAM', WHITE), ('TO SPAIN.', GOLD)]):
        k = ease((t - t0 - 0.45 - i * 0.12) / 0.35)
        if k > 0: paste_c(cv, shadowed(text_img(s, f1, col, track=2), 8, 0.35), W / 2, 820 + i * 150, k, dy=int((1 - k) * 30), reveal=k)
    k = ease((t - ctaT) / 0.3)
    if k > 0:
        tx = text_img('DM “TEAM TOUR”', F(FD + 'Inter-ExtraBold.otf', 58), NAVY, track=1)
        bw, bh = tx.size[0] + 80, tx.size[1] + 34
        box = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); ImageDraw.Draw(box).rounded_rectangle([0, 0, bw - 1, bh - 1], 18, fill=GOLD)
        box.alpha_composite(tx, (40, 17)); paste_c(cv, box, W / 2, 1180, k, dy=int((1 - k) * 20))
    k = ease((t - ctaT - 0.35) / 0.4)
    if k > 0: paste_c(cv, text_img('SPAIN TEAM TOURS 2027', F(FD + 'Inter-SemiBold.otf', 36), (255, 255, 255, 220), track=9), W / 2, 1310, k)

def compose(n, frame):
    t = n / FPS; img = frame.astype(np.float32); s = shot_at(n); sid = s[0]
    # ---- plate treatments ----
    if V == 'B' and sid == 'b06f':                     # freeze: hold, slight darken + desaturate
        l = img.mean(-1, keepdims=True); img = (img * 0.75 + l * 0.25) * 0.82
    if V == 'B' and sid == 'b14':                      # map: deep navy veil over the wide shot
        a = env(t, 16.95, 19.25, 0.3, 0.3) * 0.74; img = img * (1 - a) + np.array(NAVY, np.float32) * a
    # top veil for logo readability
    if V == 'B':
        a = env(t, 13.95, 16.95, 0.3, 0.35)
        if a > 0:
            g = np.clip(1 - np.arange(H) / 1000, 0, 1)[:, None, None] ** 0.8 * 0.72 * a; img = img * (1 - g)
    else:
        for a0, a1, yc, hw, k in [(15.30, 17.25, 1160, 260, 0.55), (0.55, 3.25, 900, 300, 0.45), (20.62, 25.90, 250, 230, 0.50)]:
            a = env(t, a0, a1, 0.3, 0.35)
            if a > 0:
                g = np.exp(-((np.arange(H) - yc) / hw) ** 2)[:, None, None] * k * a; img = img * (1 - g)
    # ---- depth layers (behind players) ----
    depth = []
    if V == 'B':
        if sid in ('b06', 'b06f', 'b07'):
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); a = env(t, 5.55, 8.10, 0.01, 0.25)
            for i, (s_, t0_, col) in enumerate([('WHAT IF', 5.55, WHITE), ('THE GAME', 6.70, WHITE), ('CHANGES?', 6.95, GOLD)]):
                k = ease((t - t0_) / 0.22)
                if k > 0: paste_c(lay, shadowed(text_img(s_, FT_TITLE, col, track=3), 10, 0.35), W / 2, 360 + i * 205, a, dy=int((1 - k) * 36), reveal=k)
            depth.append((lay, sid == 'b06f'))
        for s_, t0_, t1_, idx, fnt, cy, cx in [('TRAIN', 19.35, 20.28, '01', FT_PIL, 430, 760), ('COMPETE', 20.45, 22.25, '02', FT_PIL, 700, W / 2),
                                         ('EXPERIENCE', 22.45, 24.62, '03', FT_PIL2, 620, W / 2)]:
            lay = depth_word(t, s_, t0_, t1_, cy, fnt, idx, cx)
            if lay: depth.append((lay, True))
    for lay, use_m in depth:
        la = np.array(lay).astype(np.float32); al = la[..., 3:] / 255
        if use_m:
            m = matte(n)
            if m is not None: al = al * (1 - cv2.resize(m, (W, H)).astype(np.float32)[..., None] / 255)
        img = img * (1 - al) + la[..., :3] * al
    # ---- overlay layers ----
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if V == 'B':
        a = env(t, 1.25, 2.70, 0.25, 0.3)
        if a > 0:
            paste_c(cv, shadowed(text_img('E2A PRESENTS', F(FD + 'Inter-SemiBold.otf', 34), WHITE, track=14), 6, 0.4), W / 2, 1590, a)
            bw = int(70 * ease((t - 1.25) / 0.4)); d.rectangle([W / 2 - bw, 1548, W / 2 + bw, 1551], fill=(*GOLD, int(255 * a)))
        draw_pass(cv, t, 9.95 + 23 / FPS)
        draw_lockup(cv, t, 13.95, 16.95, W / 2, 270, 720)
        k = ease((t - 15.25) / 0.45) * env(t, 15.25, 16.95, 0.01, 0.35)
        if k > 0: paste_c(cv, text_img('SPAIN TEAM TOURS 2027', F(FD + 'Inter-SemiBold.otf', 40), GOLD, track=12), W / 2, 450, k)
        draw_map(cv, t, 16.95, 19.25)
        if t >= 28.30: endcard(cv, t, 28.30, 28.85)
    else:
        a = env(t, 0.55, 3.25, 0.3, 0.3)
        if a > 0:
            k1 = ease((t - 0.55) / 0.4); paste_c(cv, text_img('E2A × OSE BARCELONA', F(FD + 'Inter-SemiBold.otf', 32), WHITE, track=12), W / 2, 700, a * k1)
            f = F(ANTON, 150)
            for i, s_ in enumerate(['THE EUROPEAN', 'CHALLENGE']):
                k = ease((t - 0.85 - i * 0.18) / 0.4)
                if k > 0: paste_c(cv, shadowed(text_img(s_, f, GOLD if i else WHITE, track=4), 10, 0.35), W / 2, 830 + i * 165, a, dy=int((1 - k) * 28), reveal=k)
        for nm, t0_, t1_ in [('ALFRED', 6.0, 8.1), ('ADRIÀ', 26.7, 28.1)]:
            a = env(t, t0_, t1_, 0.3, 0.3)
            if a > 0:
                x0 = 80; y0 = 1150; bw = int(6 + 0 * a)
                d.rectangle([x0, y0, x0 + 5, y0 + 86], fill=(*GOLD, int(255 * a)))
                nmim = text_img(nm, F(FD + 'Inter-Bold.otf', 44), WHITE, track=4); cv.alpha_composite(shadowed(nmim, 5, 0.45).copy() if a >= 1 else Image.fromarray((np.array(shadowed(nmim, 5, 0.45)) * np.array([1, 1, 1, a])).astype(np.uint8)), (x0 + 14, y0 - 12))
                sub = text_img('E2A', F(FD + 'Inter-SemiBold.otf', 30), GOLD, track=8)
                cv.alpha_composite(Image.fromarray((np.array(sub) * np.array([1, 1, 1, a])).astype(np.uint8)), (x0 + 26, y0 + 50))
        draw_lockup(cv, t, 15.30, 17.25, W / 2, 1090, 720)
        k = ease((t - 16.25) / 0.45) * env(t, 16.25, 17.25, 0.01, 0.35)
        if k > 0: paste_c(cv, text_img('SPAIN TEAM TOURS 2027', F(FD + 'Inter-SemiBold.otf', 40), GOLD, track=12), W / 2, 1280, k)
        for nr, s_, t0_, t1_ in [('01', 'TRAIN', 20.62, 21.50), ('02', 'COMPETE', 21.58, 23.60), ('03', 'EXPERIENCE', 23.70, 25.90)]:
            a = env(t, t0_, t1_, 0.25, 0.25)
            if a > 0:
                lab = Image.new('RGBA', (900, 110), (0, 0, 0, 0)); n1 = text_img(nr, F(FD + 'Inter-ExtraBold.otf', 54), GOLD, track=2)
                n2 = text_img(s_, F(FD + 'Inter-ExtraBold.otf', 54), WHITE, track=10); lab.alpha_composite(n1, (0, 10)); lab.alpha_composite(n2, (n1.size[0] + 22, 10))
                lab = shadowed(lab, 5, 0.45); k = ease((t - t0_) / 0.3)
                lab.putalpha(Image.fromarray((np.array(lab.getchannel('A')) * a).astype(np.uint8))); cv.alpha_composite(lab, (int(60 - (1 - k) * 30), 230))
        if t >= 32.20: endcard(cv, t, 32.20, 32.90)
    draw_subs(cv, t)
    if not NOSUBS and not any(a <= t <= b for a, b in SUB_OFF):
        for a, b, s_ in SUBS:
            if a - 0.02 <= t < b:
                y = sub_y(a, b); band = img[max(0, y - 80):y + 80, 140:940].mean()
                k = float(np.clip((band - 120) / 110, 0, 1)) * 0.38 * min(1, (t - a + 0.02) / 0.08, (b - t) / 0.08)
                if k > 0:
                    g = np.exp(-((np.arange(H) - y) / 95.0) ** 2)[:, None, None] * k; img = img * (1 - g)
    o = np.array(cv).astype(np.float32); al = o[..., 3:] / 255
    img = img * (1 - al) + o[..., :3] * al
    return np.clip(img, 0, 255).astype(np.uint8)

def frames_in():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'/tmp/ose7/pic/pic_{V}.mp4', '-vf', 'scale=in_range=tv:out_range=full', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield n, np.frombuffer(b, np.uint8).reshape(H, W, 3); n += 1

if PREV:
    want = {round(x * FPS): x for x in PREV}
    os.makedirs('/tmp/ose7/prev', exist_ok=True)
    for n, f in frames_in():
        if n in want:
            Image.fromarray(compose(n, f)).save(f'/tmp/ose7/prev/{V}_{want[n]:.2f}.jpg', quality=88)
        if n > max(want): break
    print('previews done'); sys.exit()

tag = '_nosubs' if NOSUBS else ''
os.makedirs('/tmp/ose7/out', exist_ok=True); out = f'/tmp/ose7/out/{V}_pic{tag}.mp4'
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-vf', 'scale=out_range=tv:in_range=full', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                        '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
for n, f in frames_in(): enc.stdin.write(compose(n, f).tobytes())
enc.stdin.close(); enc.wait(); print('wrote', out)
