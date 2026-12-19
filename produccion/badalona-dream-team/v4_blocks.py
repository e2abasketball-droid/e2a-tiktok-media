# ================= V004 overrides (defined after the V003 blocks, so these win) =================
DALY = Image.open('/tmp/bdl/v4/in/daly_head.png').convert('RGBA')      # head cut from the owner's photo (daly_cutout.py)
MEDAL = load('/tmp/bdl/v4/in/medal.jpg')                                  # owner photo: Barcelona 1992 Olympic medal, held in a hand
MEDAL_C = (535, 640); MEDAL_R = 330                                       # medal centre in the photo; circular window incl. fingertips
DALY_LAYOUT = os.environ.get('DALY_LAYOUT', 'B')

# ---- 1992: the whole year rises at once (never a partial number), then a short light sweep turns it gold ----
def year_1992(base, ov, t):
    a = win(t, 10.55, 12.55, 0.2, 0.25)
    if not a: return
    darken(base, (300, 920), 0.34 * a)
    d = ImageDraw.Draw(ov)
    y0 = 760
    line_p = ease((t - 10.55) / 0.30)
    d.line((W / 2 - 330 * line_p, y0, W / 2 + 330 * line_p, y0), fill=GOLD + (int(255 * a),), width=4)
    f = TITLE(310); s = '1992'
    bb = f.getbbox(s); gtop, gbot = bb[1], bb[3]; CH = gbot - gtop + 16
    total = text_w(d, s, f)
    r = ease((t - 10.95) / 0.27)                                 # 8 frames, all digits together
    if r <= 0: return
    g = ease_io((t - 11.55) / 0.30)                              # white -> gold
    col = tuple(int(255 * (1 - g) + c * g) for c in GOLD)
    off = int((1 - r) * CH)
    lay = Image.new('RGBA', (int(total) + 30, CH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((8, off - gtop + 8), s, font=f, fill=DGOLD + (int(255 * a),))
    ld.text((0, off - gtop + 2), s, font=f, fill=col + (int(255 * a),))
    sp = (t - 11.50) / 0.40                                      # one diagonal light sweep across the digits
    if 0 <= sp <= 1:
        al = np.asarray(lay.split()[3]).astype(np.float32)
        xx = np.arange(lay.width)[None, :] + 0.35 * np.arange(lay.height)[:, None]
        band = np.exp(-((xx - (-80 + (lay.width + 160) * sp)) / 26) ** 2) * math.sin(math.pi * sp)
        hl = Image.new('RGBA', lay.size, (255, 246, 220, 0)); hl.putalpha(Image.fromarray((al * band * 0.75).astype(np.uint8)))
        lay.alpha_composite(hl)
    ov.alpha_composite(lay, (int(W / 2 - total / 2), y0 - CH - 6))

# ---- 8-0 and +43.8: final values from the first frame; only marks / bar animate ----
def stats(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, T8 + 0.04, T_AVG - 0.08, 0.13, 0.15)
    if a:
        local_shade(base, (60, 330, 1020, 1040), 0.46 * a)
        draw_text(d, (W / 2, 520), '8 – 0', TITLE(290), WHITE + (int(255 * a),), anchor='c')
        x_start = W / 2 - (8 * 74 - 22) / 2
        for i in range(8):                                       # short sweep on "Eight wins", last mark on "wins"
            x = x_start + i * 74
            on = clamp((t - (25.88 + i * 0.042)) / 0.05)
            d.rounded_rectangle((x, MARKS_Y - 11, x + 52, MARKS_Y + 11), 4,
                                fill=GOLD + (int(255 * a * on),), outline=(255, 255, 255, int(90 * a * (1 - on))), width=2)
        kicker(d, W / 2, 955, 'UNBEATEN  ·  8 GAMES', a * clamp((t - 26.18) / 0.2), OFFW, 36, 'c', 5)
    a = win(t, T_AVG - 0.08, T_DALY - 0.10, 0.18, 0.10)
    if a:
        local_shade(base, (40, 400, 1040, 1060), 0.46 * a)
        x0, x1, y = 120, 960, 905
        kicker(d, x0, 500, 'AVG. WIN MARGIN', a, GOLD, 44, track=5)
        draw_text(d, (x0 - 8, 560), '+43.8', TITLE(260), WHITE + (int(255 * a),))     # true value, no counter
        p = ease_io((t - (T_AVG + 0.25)) / 1.25)                 # bar lands on "forty-three point eight"
        shrink = ease_io((t - (T_DALY - 0.42)) / 0.30)           # exit: bar folds into the centre (-> clock ring)
        cx = W / 2
        L = x0 + (cx - x0) * shrink; Rr = x1 - (x1 - cx) * shrink
        d.rectangle((L, y - 7, Rr, y + 7), fill=(255, 255, 255, int(46 * a)))
        fe = x0 + (x1 - x0) * (43.8 / 50.0) * p
        if p > 0: d.rectangle((max(L, x0), y - 7, min(Rr, fe), y + 7), fill=GOLD + (int(255 * a),))
        ta = a * (1 - shrink)
        for val in (0, 25, 50):
            xx = x0 + (x1 - x0) * val / 50
            d.line((xx, y + 16, xx, y + 28), fill=(255, 255, 255, int(150 * ta)), width=2)
            draw_text(d, (xx, y + 34), str(val), SUB(26), (235, 235, 235, int(170 * ta)), anchor='c')
        kicker(d, x1, 975, 'POINTS PER GAME', ta * clamp((t - 28.4) / 0.25), OFFW, 30, 'r', 4)

# ---- Chuck Daly + 0 TIMEOUTS ----
T_COACH = 30.38; T_NEVER = 31.64; T_TOUT = 32.98; T_DALY_END = 34.00
def daly(base, ov, t):
    a = win(t, T_DALY - 0.10, T_DALY_END, 0.14, 0.16)
    if not a: return
    d = ImageDraw.Draw(ov)
    if DALY_LAYOUT == 'A':
        hw = 330; hx, hy = 70, 440; cx, cy, r = 760, 650, 190; ty = 880; tcx = 760
        shade_box = (0, 360, 1080, 1060)
    else:
        hw = 330; hx, hy = 86, 165; cx, cy, r = 600, 705, 178; ty = 905; tcx = 600
        shade_box = (0, 120, 1080, 1040)
    hh = int(DALY.height * hw / DALY.width)
    local_shade(base, shade_box, 0.40 * a, 220)
    ph = ease((t - T_COACH) / 0.32) * a                          # tonal separation behind the head (soft, no halo)
    if ph > 0:
        hcx, hcy = hx + hw / 2, hy + hh / 2
        rr = np.hypot((XX - hcx) / (hw * 0.95), (YY - hcy) / (hh * 0.85))
        base *= (1 - 0.38 * ph * np.clip(1.2 - rr, 0, 1) ** 1.5)[..., None]
    # clock ring: track draws in from the folded bar, gold sweep on "never", one soft pulse on "timeout"
    tr = ease_io((t - (T_DALY - 0.12)) / 0.30)
    if tr > 0: d.arc((cx - r, cy - r, cx + r, cy + r), 90, 90 + 360 * tr, fill=(255, 255, 255, int(70 * a)), width=4)
    sw = ease_io((t - T_NEVER) / 0.42)
    if sw > 0:
        k = math.exp(-((t - T_TOUT - 0.10) / 0.12) ** 2)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * sw, fill=GOLD + (int(255 * a * (0.85 + 0.15 * k)),), width=6 + int(3 * k))
    za = a * ease((t - (T_DALY - 0.02)) / 0.16)
    draw_text(d, (cx, cy - 158), '0', TITLE(256), WHITE + (int(255 * za),), anchor='c')
    draw_text(d, (tcx, ty), 'TIMEOUTS', TITLE(104), WHITE + (int(255 * za),), anchor='c')
    # head: soft rise-in on "coach Chuck Daly", no motion afterwards apart from 1 px/s drift
    p = ease((t - T_COACH) / 0.32)
    if p > 0:
        head = rs(DALY, hw, hh).copy()
        al = np.asarray(head.split()[3]).astype(np.float32)
        yy = np.arange(hh, dtype=np.float32)[:, None]
        reveal = np.clip((hh * (1.15 * p) - (hh - yy)) / 40 + 0.0, 0, 1)        # mask opens from the chin upwards
        head.putalpha(Image.fromarray((al * reveal * a).astype(np.uint8)))
        ox, oy = hx - (t - T_COACH) * 1.0, hy + (1 - p) * 14
        sh = Image.new('RGBA', head.size, (0, 0, 0, 0)); sh.putalpha(head.split()[3].point(lambda v: int(v * 0.45)))
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        ov.alpha_composite(sh, (int(ox + 10), int(oy + 16))); ov.alpha_composite(head, (int(ox), int(oy)))
        # editorial line connecting coach and number, drawn on "never", dissolves first at the exit
        lp = ease_io((t - T_NEVER) / 0.30) * (1 - ease((t - (T_DALY_END - 0.30)) / 0.15))
        if lp > 0:
            if DALY_LAYOUT == 'A':
                x0l, y0l = ox + hw + 14, oy + hh * 0.62; x1l, y1l = cx - r - 14, cy
            else:
                x0l, y0l = ox + hw * 0.62, oy + hh + 16; x1l, y1l = cx - r * 0.72, cy - r * 0.72
            d.line((x0l, y0l, x0l + (x1l - x0l) * lp, y0l + (y1l - y0l) * lp), fill=GOLD + (int(220 * a),), width=3)

# ---- final: full score first, then the score compacts upwards and the medal takes the stage ----
T_MEDAL = 38.70; T_FIN_END = 40.42; T_MEDAL_IN = 39.00
def final(base, ov, t):
    d = ImageDraw.Draw(ov)
    a = win(t, M(33.15), M(34.55), 0.2, 0.2)
    if a: kicker(d, 80, 260, 'BADALONA  ·  TODAY', a, OFFW, 34, track=4)
    a = win(t, 35.62, T_FIN_END, 0.22, 0.10)
    if not a: return
    c = ease_io((t - T_MEDAL) / 0.34)                            # 0 = full scoreboard, 1 = compact strip on top
    local_shade(base, (40, int(470 - 300 * c), 1040, int(1110 + 30 * c)), 0.42 * a)
    yT, yB = 610 - 400 * c, 960 - 700 * c
    sweep = ease((t - 35.62) / 0.35)
    wl = 440 - 60 * c
    d.line((W / 2 - wl * sweep, yT, W / 2 + wl * sweep, yT), fill=(255, 255, 255, int(200 * a * (1 - c))), width=3)
    d.line((W / 2 - wl * sweep, yB, W / 2 + wl * sweep, yB), fill=(255, 255, 255, int(200 * a)), width=3)
    kicker(d, W / 2, 545 - 400 * c, 'GOLD MEDAL GAME  ·  1992', a * (1 - c), OFFW, 34, 'c', 5)
    ls = int(60 - 18 * c); ss = int(200 - 110 * c)
    kicker(d, 110 + 20 * c, 650 - 440 * c + 12 * c, 'USA', a * ease((t - 35.70) / 0.15), WHITE, ls, track=6)
    kicker(d, W - 110 - 20 * c, 650 - 440 * c + 12 * c, 'CROATIA', a * ease((t - T_CRO) / 0.15), WHITE, ls, 'r', 6)
    s1 = a * ease((t - (T_117 - 0.03)) / 0.12); s2 = a * ease((t - (T_85 - 0.03)) / 0.12)
    gap = 52 - 22 * c; ys = 715 - 540 * c
    if s1 > 0: draw_text(d, (W / 2 - gap, ys + (1 - s1) * 14), '117', TITLE(ss), WHITE + (int(255 * s1),), anchor='r')
    if s2 > 0:
        draw_text(d, (W / 2, ys + 20 - 8 * c + (1 - s2) * 14), '–', TITLE(int(150 - 80 * c)), (255, 255, 255, int(220 * s2)), anchor='c')
        draw_text(d, (W / 2 + gap, ys + (1 - s2) * 14), '85', TITLE(ss), WHITE + (int(255 * s2),), anchor='l')
    if c <= 0: return
    # medal: circular window on the real photo (fingers included, nothing cut out of the medal), directional light pass
    D = 600; cxm, cym = W / 2, 640
    src = MEDAL.crop((MEDAL_C[0] - MEDAL_R, MEDAL_C[1] - MEDAL_R, MEDAL_C[0] + MEDAL_R, MEDAL_C[1] + MEDAL_R))
    m = ease_io((t - T_MEDAL_IN) / 0.32)
    if m <= 0: return
    img = rs(src, D, D).copy().convert('RGBA')
    yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
    rr = np.hypot(xx - D / 2, yy - D / 2)
    circ = np.clip((D / 2 * m - rr) / 1.5, 0, 1)                 # iris opens from the centre
    sp = (t - (T_MEDAL_IN + 0.26)) / 0.55                            # light follows the relief once, diagonally
    if 0 <= sp <= 1:
        band = np.exp(-(((xx + yy * 0.6) - (-200 + (D * 1.6 + 400) * sp)) / 60) ** 2) * math.sin(math.pi * sp)
        arr = np.asarray(img).astype(np.float32)
        lum = arr[..., :3].mean(-1, keepdims=True) / 255
        arr[..., :3] = np.clip(arr[..., :3] + band[..., None] * lum * np.array([70, 58, 30]), 0, 255)
        img = Image.fromarray(arr.astype(np.uint8))
    out_a = 1 - ease((t - (T_FIN_END - 0.12)) / 0.12)
    img.putalpha(Image.fromarray((circ * 255 * out_a).astype(np.uint8)))
    shl = Image.new('L', (D + 120, D + 120), 0); ImageDraw.Draw(shl).ellipse((60, 60, 60 + D * m, 60 + D * m), fill=int(150 * out_a))
    shl = shl.filter(ImageFilter.GaussianBlur(28))
    ov.paste((0, 0, 0, 255), (int(cxm - D * m / 2 - 60 + 10), int(cym - D * m / 2 - 60 + 18)), shl)
    ov.alpha_composite(img, (int(cxm - D / 2), int(cym - D / 2)))
    if m > 0.98:
        d = ImageDraw.Draw(ov)
        d.ellipse((cxm - D / 2 - 6, cym - D / 2 - 6, cxm + D / 2 + 6, cym + D / 2 + 6), outline=GOLD + (int(200 * out_a),), width=3)
    g = ease((t - T_GOLD) / 0.25)
    if g > 0:
        kicker(ImageDraw.Draw(ov), W / 2, cym + D / 2 + 34, 'OLYMPIC GOLD', a * g * out_a, GOLD, 46, 'c', 8)

# ---- 1992 -> 2004: no counting years; the head travels, 2004 locks on "Athens" ----
def timeline(base, ov, t):
    a = win(t, M(45.7), M(50.3), 0.22, 0.22)
    if not a: return
    local_shade(base, (0, 380, 1080, 1100), 0.24 * a, 280)
    d = ImageDraw.Draw(ov)
    p = ease_io((t - 46.70) / 1.15)                               # "Twelve years later" -> lands on "Athens" (47.96)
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
        d.ellipse((hx - 8, y - 8, hx + 8, y + 8), fill=(255, 255, 255, int(255 * a * (p > 0.02))))
    else:
        k = ease((t - (46.70 + 1.15)) / 0.2)
        d.ellipse((xb - 13, y - 13, xb + 13, y + 13), fill=GOLD + (int(255 * a),))
        draw_text(d, (xb - 10, y - 150 - 10 * k), '2004', TITLE(int(92 + 30 * k)), GOLD + (int(255 * a * k),), anchor='c')
    kicker(d, W / 2, y + 74, '12 YEARS LATER', win(t, 46.70, M(50.3), 0.3, 0.2), OFFW, 34, 'c', 5)
    b = win(t, M(47.0), M(50.3), 0.25, 0.2)
    if b:
        kicker(d, W / 2, 810, 'ATHENS 2004  ·  SEMIFINAL', b, OFFW, 36, 'c', 5)
        c2 = win(t, 48.95, M(50.3), 0.18, 0.2)
        draw_text(d, (W / 2, 866 + (1 - c2) * 14), 'ARGENTINA 89 – 81 USA', TITLE(108), WHITE + (int(255 * c2),), anchor='c')

# ---- close: CTA on the real shot, light ground gradient only (no navy card) ----
T_CTA = T_LASTWORD + 0.70
def outro(base, ov, t):
    d = ImageDraw.Draw(ov)
    g = ease_io((t - (T_CTA - 0.15)) / 0.40)
    if g > 0:
        m = np.clip((YY[:, 0] - 1060) / 520, 0, 1) ** 1.2 * 0.82 * g
        base[:] = base * (1 - m)[:, None, None] + np.array(NAVY, np.float32) * m[:, None, None]
    a = win(t, T_CTA, END + 1, 0.24, 0)
    if not a: return
    lw = int(200 * ease((t - T_CTA) / 0.35))
    d.line((W / 2 - lw, 1545, W / 2 + lw, 1545), fill=GOLD + (int(255 * a),), width=3)
    lg = LOGO.resize((150, int(LOGO.height * 150 / LOGO.width)), Image.LANCZOS)
    la = lg.copy(); la.putalpha(Image.fromarray((np.asarray(lg.split()[3]) * a).astype(np.uint8)))
    ov.alpha_composite(la, (int(W / 2 - 75), 1360))
    kicker(d, W / 2, 1575, 'FOLLOW FOR MORE', a, OFFW, 40, 'c', 5)
    draw_text(d, (W / 2, 1625), 'EUROPEAN BASKETBALL', TITLE(92), WHITE + (int(255 * a),), anchor='c')

