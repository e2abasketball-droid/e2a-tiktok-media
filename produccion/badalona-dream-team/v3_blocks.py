# ---------------- V003 archive card system ----------------
# One card language for every archive photo: clean photo, 2 px warm hairline, soft directional shadow
# (light comes from the upper left in the Badalona footage), no captions, no credits under the images.
_shadow = {}
def card_layer(img, x0, y0, w, h, a, line=(244, 241, 234), line_a=0.55):
    """full-frame RGBA layer with one archive card"""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if a <= 0: return lay
    x0, y0 = int(round(x0)), int(round(y0))
    k = (w, h)
    if k not in _shadow:
        sh = Image.new('L', (w + 160, h + 160), 0)
        ImageDraw.Draw(sh).rectangle((80, 80, 80 + w, 80 + h), fill=255)
        _shadow[k] = sh.filter(ImageFilter.GaussianBlur(26))
    sh = _shadow[k].point(lambda v: int(v * 0.42 * a))
    lay.paste((0, 0, 0, 255), (x0 - 80 + 10, y0 - 80 + 16), sh)
    im = rs(img, w, h).convert('RGBA'); im.putalpha(int(255 * a))
    lay.alpha_composite(im, (x0, y0))
    ImageDraw.Draw(lay).rectangle((x0 - 1, y0 - 1, x0 + w, y0 + h), outline=line + (int(255 * line_a * a),), width=2)
    return lay

def clip_alpha(lay, mask):
    """multiply the layer alpha by a float mask (H, W) in 0..1"""
    al = np.asarray(lay.split()[3]).astype(np.float32) * mask
    lay.putalpha(Image.fromarray(al.astype(np.uint8)))
    return lay

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def edge_mask(kind, p, soft=2.0):
    """reveal masks driven by one moving edge (p 0..1)
    'diag' : edge parallel to the roof line of IMG_1129 (slope 0.29), moving down
    'left' : vertical edge entering from the right, moving left (new image on the right side)
    'up'   : horizontal edge rising from the bottom (Bird: upward shot trajectory)"""
    if kind == 'diag':
        e = -260 + (H + 520) * p; d = e + 0.29 * (XX - W / 2) - YY
    elif kind == 'left':
        e = W * (1 - p); d = XX - e
    elif kind == 'up':
        e = H * (1 - p); d = YY - e
    else:
        return np.ones((H, W), np.float32)
    return np.clip(d / soft + 0.5, 0, 1)

def edge_line(ov, kind, p, a, box):
    """thin gold leading edge, only inside the card box (x0, y0, x1, y1)"""
    if a <= 0 or p <= 0.01 or p >= 0.99: return
    x0, y0, x1, y1 = [int(round(v)) for v in box]; d = ImageDraw.Draw(ov)
    col = GOLD + (int(230 * a * math.sin(math.pi * p) ** 0.5),)
    if kind == 'left':
        x = W * (1 - p)
        if x0 <= x <= x1: d.line((x, y0 - 18, x, y1 + 18), fill=col, width=3)
    elif kind == 'up':
        y = H * (1 - p)
        if y0 <= y <= y1: d.line((x0 - 18, y, x1 + 18, y), fill=col, width=3)
    elif kind == 'diag':
        e = -260 + (H + 520) * p
        ya = e + 0.29 * (x0 - W / 2); yb = e + 0.29 * (x1 - W / 2)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line((x0, ya, x1, yb), fill=col, width=3)
        m = np.zeros((H, W), np.float32); m[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = 1
        ov.alpha_composite(clip_alpha(lay, m))

# ---------------- 3) first archive photo: the Dream Team holding the Olympic rings ----------------
T_RINGS = 12.70                 # "For the first time ever" (12.67)
T_JORDAN = 17.88                # "Michael" (17.95): mask swap rings -> Jordan
RW = 940; RX = (W - RW) // 2; RY = 430
def rings(base, ov, t):
    if not (T_RINGS - 0.3 <= t <= T_JORDAN + 0.32): return
    a = 1.0
    bg = win(t, T_RINGS - 0.1, T_JORDAN + 0.3, 0.3, 0.25)
    darken(base, (360, 1440), 0.34 * bg)
    d = ImageDraw.Draw(ov)
    # separate editorial title, kept from V002 (not a caption: it sits above, apart from the photo)
    kicker(d, W / 2, 330, 'FIRST OLYMPICS WITH NBA PLAYERS', win(t, 13.25, T_JORDAN - 0.05, 0.25, 0.15), OFFW, 34, 'c', 4)
    p_in = ease_io((t - T_RINGS) / 0.36)                       # 11-frame architectural reveal (roof-line angle)
    if p_in <= 0: return
    drift = -(t - T_RINGS) * 4.0                               # slow parallax of the card only
    lay = card_layer(RINGS, RX + drift, RY, RW, RW, a)
    m = edge_mask('diag', p_in, 3.0)
    p_out = ease_io((t - T_JORDAN) / 0.30)
    if p_out > 0: m = m * (1 - edge_mask('left', p_out, 2.0))
    ov.alpha_composite(clip_alpha(lay, m))
    edge_line(ov, 'diag', p_in, 1.0, (RX + drift, RY, RX + drift + RW, RY + RW))

# ---------------- 4) legends: one motion sequence ----------------
LEG = [  # (t_in, t_out, key, number, entry)
    (T_JORDAN, M(18.93) + 0.02, 'JORDAN', '9', 'left'),        # lateral mask swap from the rings photo
    (M(18.93) + 0.02, M(20.11) + 0.02, 'MAGIC', '15', 'cut'),    # precise cut on the name
    (M(20.11) + 0.02, M(21.12) + 0.02, 'BIRD', '7', 'up'),       # rising edge, follows the shot's upward path
    (M(21.12) + 0.02, M(22.44) + 0.02, 'BARKLEY', '14', 'beat'), # solid entry on the beat
]
T_TEAM = M(22.44) + 0.04          # "The Dream Team" ('The' 23.64 in the edit)
T_TEAM_END = M(23.98) - 0.06
def legend_geom(key):
    img = PLAYERS[key]
    if img.height > img.width:  # vertical (Bird): full image, Badalona margins breathe left/right
        h = 860; w = int(img.width * h / img.height); y0 = 330
    else:
        w = 940; h = int(img.height * w / img.width); y0 = 820 - h // 2
    return img, w, h, (W - w) // 2, y0

def legends(base, ov, t):
    first, last = LEG[0][0], T_TEAM + 0.2
    if not (first - 0.05 <= t <= last): return
    bg = win(t, first - 0.3, T_TEAM_END, 0.3, 0.25)
    blur_base(base, 0.22 * bg)
    darken(base, (200, 1420), 0.36 * bg)
    for i, (t0, t1, key, num, entry) in enumerate(LEG):
        nxt = LEG[i + 1] if i + 1 < len(LEG) else None
        end = (nxt[0] + 0.30) if nxt else T_TEAM + 0.16
        if not (t0 - 0.01 <= t <= end): continue
        img, w, h, x0, y0 = legend_geom(key)
        drift = (t - t0) * 7.0                              # 2-3 % lateral parallax over the hold
        sc = 1.0
        if entry == 'beat': sc = 1.0 + 0.03 * (1 - ease((t - t0) / 0.2))   # 6-frame settle, card only
        ww, hh = int(w * sc), int(h * sc)
        xx, yy = x0 - (ww - w) / 2 - drift, y0 - (hh - h) / 2
        # faint dorsal number in the free space above the card (one per player, never competing)
        da = win(t, t0 + 0.05, t1 + 0.05, 0.2, 0.12)
        if da > 0:
            tx = Image.new('RGBA', (W, 560), (0, 0, 0, 0))
            draw_text(ImageDraw.Draw(tx), (W - 70 + drift * 0.6, -40), num, TITLE(470), GOLD + (int(30 * da),), anchor='r')
            ov.alpha_composite(tx, (0, 120))
        lay = card_layer(img, xx, yy, ww, hh, 1.0)
        m = np.ones((H, W), np.float32)
        if entry in ('left', 'up'):
            p = ease_io((t - t0) / 0.30); m = edge_mask(entry, p, 2.0)
        elif entry == 'cut':
            m = m * (t >= t0)
        else:
            m = m * clamp((t - t0) / 0.07)
        if nxt:                                               # the next card's mask removes this one
            nt0, nent = nxt[0], nxt[4]
            if t >= nt0:
                if nent in ('left', 'up'): m = m * (1 - edge_mask(nent, ease_io((t - nt0) / 0.30), 2.0))
                else: m = m * 0
        else:                                                 # Barkley -> team: quick fade under the growing team frame
            m = m * (1 - clamp((t - T_TEAM) / 0.14))
        ov.alpha_composite(clip_alpha(lay, m))
        if entry in ('left', 'up'):
            edge_line(ov, entry, ease_io((t - t0) / 0.30), 1.0, (xx, yy, xx + ww, yy + hh))

# ---------------- the Dream Team: whole photo from the first frame, frame grows; then collapses to a line ----------------
TW = 760; TH = int(TEAM.height * TW / TEAM.width); TCX, TCY = W / 2, 300 + TH / 2
T_COLLAPSE = T_TEAM_END - 0.10
T8 = M(23.98)        # "Eight games" (word 25.14)
MARKS_Y = 905
def team(base, ov, t):
    if not (T_TEAM - 0.02 <= t <= T8 + 0.12): return
    d = ImageDraw.Draw(ov)
    g = ease_io((t - T_TEAM) / 0.30)
    s = 0.80 + 0.20 * g                                       # whole photo always visible: no head is ever cut
    if t < T_COLLAPSE:
        w, h = int(TW * s), int(TH * s)
        lay = card_layer(TEAM, TCX - w / 2, TCY - h / 2, w, h, clamp((t - T_TEAM) / 0.06))
        ov.alpha_composite(lay)
    else:                                                     # photo leaves first, its frame becomes the 8-0 line
        c = ease_io((t - T_COLLAPSE) / (T8 + 0.10 - T_COLLAPSE))
        pa = 1 - clamp((t - T_COLLAPSE) / 0.08)
        if pa > 0: ov.alpha_composite(card_layer(TEAM, TCX - TW / 2, TCY - TH / 2, TW, TH, pa))
        x0 = TCX - TW / 2 + (240 - (TCX - TW / 2)) * c; x1 = TCX + TW / 2 + (840 - (TCX + TW / 2)) * c
        y0 = TCY - TH / 2 + (MARKS_Y - 2 - (TCY - TH / 2)) * c; y1 = TCY + TH / 2 + (MARKS_Y + 2 - (TCY + TH / 2)) * c
        d.rectangle((x0, y0, x1, y1), outline=GOLD + (int(255 * min(1, c * 3)),), width=3)
    ta = ease((t - T_TEAM - 0.14) / 0.22) * (1 - ease((t - T_COLLAPSE) / 0.12))
    if ta > 0:
        draw_text(d, (W / 2, 150 + (1 - ta) * 18), 'THE DREAM TEAM', TITLE(124), WHITE + (int(255 * ta),), anchor='c')

# ---------------- 5) stats ----------------
T_AVG = M(25.68)     # "An average winning margin" (26.73)
T_438 = M(27.10)     # "forty-three" (28.24)
T_DALY = M(29.14)    # "And coach Chuck Daly" (30.20)
T_WINS = 26.12       # "wins"
T_TOUT = 33.36       # "timeout" (33.40)
def local_shade(base, box, amount, feather=160):
    """soft local shade behind data only (not a uniform dark band)"""
    if amount <= 0: return
    x0, y0, x1, y1 = box
    mx = np.clip(np.minimum((XX[0] - x0) / feather, (x1 - XX[0]) / feather), 0, 1)
    my = np.clip(np.minimum((YY[:, 0] - y0) / feather, (y1 - YY[:, 0]) / feather), 0, 1)
    m = np.outer(my * my * (3 - 2 * my), mx * mx * (3 - 2 * mx))
    base *= (1 - amount * m)[..., None]

def stats(base, ov, t):
    d = ImageDraw.Draw(ov)
    # 8-0: the score reads first, then the 8 marks fire on 16ths along the team frame's line; last one on "wins"
    a = win(t, T8 + 0.04, T_AVG - 0.08, 0.13, 0.15)
    if a:
        local_shade(base, (60, 330, 1020, 1040), 0.46 * a)
        draw_text(d, (W / 2, 520), '8 – 0', TITLE(290), WHITE + (int(255 * a),), anchor='c')
        step = (T_WINS - 25.14) / 7
        x_start = W / 2 - (8 * 74 - 22) / 2
        for i in range(8):
            x = x_start + i * 74
            on = clamp((t - (25.14 + i * step)) / 0.06)
            pulse = math.exp(-((t - (25.14 + i * step) - 0.05) / 0.06) ** 2)
            d.rounded_rectangle((x, MARKS_Y - 11 - 3 * pulse, x + 52, MARKS_Y + 11 + 3 * pulse), 4,
                                fill=GOLD + (int(255 * a * on),), outline=(255, 255, 255, int(90 * a * (1 - on))), width=2)
        kicker(d, W / 2, 955, '8 GAMES  ·  8 WINS', a * clamp((t - T_WINS + 0.1) / 0.2), OFFW, 36, 'c', 5)
    # +43.8: precise gold fill, counter done in ~0.4 s, then held well before the end of the sentence
    a = win(t, T_AVG - 0.08, T_DALY - 0.12, 0.18, 0.18)
    if a:
        local_shade(base, (40, 400, 1040, 1060), 0.46 * a)
        x0, x1, y = 120, 960, 905
        kicker(d, x0, 500, 'AVG. WIN MARGIN', a, GOLD, 44, track=5)
        p = ease((t - (T_438 - 0.02)) / 0.40)
        d.rectangle((x0, y - 7, x1, y + 7), fill=(255, 255, 255, int(46 * a)))
        if p > 0: d.rectangle((x0, y - 7, x0 + (x1 - x0) * (43.8 / 50.0) * p, y + 7), fill=GOLD + (int(255 * a),))
        for val in (0, 25, 50):
            xx = x0 + (x1 - x0) * val / 50
            d.line((xx, y + 16, xx, y + 28), fill=(255, 255, 255, int(150 * a)), width=2)
            draw_text(d, (xx, y + 34), str(val), SUB(26), (235, 235, 235, int(170 * a)), anchor='c')
        if p > 0: draw_text(d, (x0 - 8, 560), f'+{43.8 * p:.1f}', TITLE(260), WHITE + (int(255 * a * clamp(p * 4)),))
        kicker(d, x1, 975, 'POINTS  ·  8 GAMES', a * clamp((t - T_438 - 0.5) / 0.25), OFFW, 30, 'r', 4)
    # 0 TIMEOUTS: a solid 0 from the first frame, a thin clock ring runs down; the ring closes on "timeout"
    a = win(t, T_DALY - 0.12, M(33.0) - 0.05, 0.16, 0.2)
    if a:
        local_shade(base, (100, 330, 980, 1140), 0.46 * a)
        cx, cy, r = W / 2, 640, 235
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, int(60 * a)), width=4)
        run = clamp((t - (T_DALY + 0.1)) / (T_TOUT - T_DALY - 0.1))
        if run < 1:
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - run), fill=GOLD + (int(230 * a),), width=6)
        else:
            k = math.exp(-((t - T_TOUT - 0.08) / 0.12) ** 2)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (int(255 * a * (0.35 + 0.65 * k)),), width=6)
        draw_text(d, (cx, cy - 205), '0', TITLE(330), WHITE + (int(255 * a),), anchor='c')
        draw_text(d, (W / 2, 905), 'TIMEOUTS', TITLE(118), WHITE + (int(255 * a),), anchor='c')
        kicker(d, W / 2, 1045, 'HEAD COACH  ·  CHUCK DALY', win(t, 30.85, M(33.0), 0.25, 0.2), GOLD, 36, 'c', 4)

# ---------------- 6) the final: original E2A scoreboard placed in the gate shot ----------------
T_BEAT = 35.30; T_CRO = 35.64; T_117 = 36.36; T_85 = 37.80; T_GOLD = 39.70; T_FIN_END = M(39.35)
def final(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, M(33.15), M(34.55), 0.2, 0.2)
    if a: kicker(d, 80, 260, 'BADALONA  ·  TODAY', a, OFFW, 34, track=4)
    a = win(t, 35.62, T_FIN_END, 0.22, 0.22)
    if not a: return
    local_shade(base, (40, 470, 1040, 1110), 0.42 * a)
    yT, yB = 610, 960
    sweep = ease((t - 35.62) / 0.35)
    d.line((W / 2 - 440 * sweep, yT, W / 2 + 440 * sweep, yT), fill=(255, 255, 255, int(200 * a)), width=3)
    d.line((W / 2 - 440 * sweep, yB, W / 2 + 440 * sweep, yB), fill=(255, 255, 255, int(200 * a)), width=3)
    kicker(d, W / 2, 545, 'GOLD MEDAL GAME  ·  1992', a, OFFW, 34, 'c', 5)
    kicker(d, 110, 650, 'USA', a * ease((t - 35.70) / 0.15), WHITE, 60, track=6)
    kicker(d, W - 110, 650, 'CROATIA', a * ease((t - T_CRO) / 0.15), WHITE, 60, 'r', 6)
    s1 = a * ease((t - (T_117 - 0.03)) / 0.12); s2 = a * ease((t - (T_85 - 0.03)) / 0.12)
    g = ease((t - T_GOLD) / 0.30)
    col1 = tuple(int(255 * (1 - g) + c * g) for c in GOLD)
    if s1 > 0: draw_text(d, (W / 2 - 52, 715 + (1 - s1) * 14), '117', TITLE(200), col1 + (int(255 * s1),), anchor='r')
    if s2 > 0:
        draw_text(d, (W / 2, 735 + (1 - s2) * 14), '–', TITLE(150), (255, 255, 255, int(220 * s2)), anchor='c')
        draw_text(d, (W / 2 + 52, 715 + (1 - s2) * 14), '85', TITLE(200), WHITE + (int(255 * s2),), anchor='l')
    if g > 0:                                             # gold baseline grows from the centre on "Olympic gold"
        d.line((W / 2 - 440 * g, yB, W / 2 + 440 * g, yB), fill=GOLD + (int(255 * a),), width=5)
        kicker(d, W / 2, yB + 26, 'OLYMPIC GOLD', a * g, GOLD, 40, 'c', 6)

# ---------------- 7) 1992 -> 2004 on the skyline shot ----------------
def timeline(base, ov, t):
    a = win(t, M(45.7), M(50.3), 0.22, 0.22)
    if not a: return
    local_shade(base, (40, 400, 1040, 1080), 0.36 * a)
    d = ImageDraw.Draw(ov)
    p = ease_io((t - M(45.8)) / 1.1)
    xa, xb, y = 160, 920, 640
    d.line((xa, y, xb, y), fill=(255, 255, 255, int(60 * a)), width=2)
    d.line((xa, y, xa + (xb - xa) * p, y), fill=(255, 255, 255, int(235 * a)), width=4)
    for k, yr in enumerate([1996, 2000]):
        xx = xa + (xb - xa) * (k + 1) / 3
        if p * 3 >= k + 1:
            d.ellipse((xx - 5, y - 5, xx + 5, y + 5), fill=(255, 255, 255, int(200 * a)))
            draw_text(d, (xx, y + 18), str(yr), SUB(28), (235, 235, 235, int(170 * a)), anchor='c')
    d.ellipse((xa - 11, y - 11, xa + 11, y + 11), fill=OFFW + (int(255 * a),))
    draw_text(d, (xa, y - 124), '1992', TITLE(92), WHITE + (int(255 * a),), anchor='c')
    hx = xa + (xb - xa) * p
    if p < 0.999:
        if p > 0.08: draw_text(d, (hx, y - 124), str(int(1992 + 12 * p)), TITLE(92), (255, 255, 255, int(110 * a)), anchor='c')
    else:
        k = ease((t - (M(45.8) + 1.1)) / 0.2)
        d.ellipse((xb - 13, y - 13, xb + 13, y + 13), fill=GOLD + (int(255 * a),))
        draw_text(d, (xb - 10, y - 150 - 10 * k), '2004', TITLE(int(92 + 30 * k)), GOLD + (int(255 * a),), anchor='c')
    kicker(d, W / 2, y + 74, '12 YEARS LATER', win(t, M(45.95), M(50.3), 0.3, 0.2), OFFW, 34, 'c', 5)
    b = win(t, M(47.0), M(50.3), 0.25, 0.2)
    if b:
        kicker(d, W / 2, 810, 'ATHENS 2004  ·  SEMIFINAL', b, OFFW, 36, 'c', 5)
        c = win(t, M(47.9), M(50.3), 0.18, 0.2)
        draw_text(d, (W / 2, 866 + (1 - c) * 14), 'ARGENTINA 89 – 81 USA', TITLE(108), WHITE + (int(255 * c),), anchor='c')

# ---------------- 8) close: gold accent + navy veil rising from the ground line, CTA ~1 s ----------------
T_LASTWORD = MARC0 + 5.68
T_CTA = T_OUTRO + 0.10
def outro(base, ov, t):
    d = ImageDraw.Draw(ov)
    if t >= T_OUTRO:
        v = ease_io((t - T_OUTRO) / 0.32)
        edge = H - (H + 200) * v                                  # veil rises from the bottom
        m = np.clip((YY[:, 0] - edge) / 200, 0, 1) * 0.80
        base[:] = base * (1 - m)[:, None, None] + np.array(NAVY, np.float32) * m[:, None, None]
    a = win(t, T_CTA, END + 1, 0.22, 0)
    if not a: return
    lw = int(220 * ease((t - T_CTA) / 0.35))
    d.line((W / 2 - lw, 1265, W / 2 + lw, 1265), fill=GOLD + (int(255 * a),), width=3)
    lg = LOGO.resize((170, int(LOGO.height * 170 / LOGO.width)), Image.LANCZOS)
    la = lg.copy(); la.putalpha(Image.fromarray((np.asarray(lg.split()[3]) * a).astype(np.uint8)))
    ov.alpha_composite(la, (int(W / 2 - 85), 1040))
    kicker(d, W / 2, 1295, 'FOLLOW FOR MORE', a, OFFW, 40, 'c', 5)
    draw_text(d, (W / 2, 1345), 'EUROPEAN BASKETBALL', TITLE(92), WHITE + (int(255 * a),), anchor='c')

