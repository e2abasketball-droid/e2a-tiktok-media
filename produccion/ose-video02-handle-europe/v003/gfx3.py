#!/usr/bin/env python3
"""V003 'THE EUROPEAN CHALLENGE' compositor. A = Signature Cinematic, B = Advanced Motion Campaign.
usage: gfx3.py A|B [nosubs] [preview t1 t2 ...] [range t0 t1]
Inputs: /tmp/ose8/pic/pic_A.mp4 (graded base picture), per-shot mattes (mattes3.py), homographies (track3.py)."""
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl3, e2afx as fx
from e2afx import F, ease, env, text_img, rich, stack, shadowed, paste_c, with_alpha, WHITE, BLACK, ORANGE, GOLD, TITLE, TITLE7, TITLE6, SUB, SUB7
V = sys.argv[1]; NOSUBS = 'nosubs' in sys.argv; B = V == 'B'
PREV = [float(x) for x in sys.argv[sys.argv.index('preview') + 1:]] if 'preview' in sys.argv else None
W, H, FPS = 1080, 1920, 30; NF = round(tl3.DUR[V] * FPS); P = '/tmp/ose8/pic/A/'
LOG = '/mnt/project-files/E2A_X_OSE_SPAIN_TEAM_TOURS/V001/logos/'
E2AW = Image.open(LOG + 'E2A_logo_2026_white.png').convert('RGBA'); E2AW = E2AW.crop(E2AW.getbbox())
E2AC = Image.open(LOG + 'E2A_logo_2026_color.png').convert('RGBA'); E2AC = E2AC.crop(E2AC.getbbox())
OSE = Image.open(LOG + 'OSE_Barcelona_white_transparent.png').convert('RGBA'); OSE = OSE.crop(OSE.getbbox())

SH = tl3.frames(V); SHD = {s[0]: s for s in SH}
def shot_at(n):
    for s in SH:
        if s[1] <= n < s[2]: return s
    return SH[-1]
_M, _HH, _BX = {}, {}, {}
TRANS = {'s7': ('s8', 8), 's11': ('s11b', 10), 't2': ('t3', 8)}; _PRE = {}
def matte(n, which='m'):
    s = shot_at(n); k = (s[0], which)
    if k not in _M:
        p = P + f'{s[0]}_matte.npz'; _M[k] = np.load(p)[which] if os.path.exists(p) else None
    m = _M[k]; return None if m is None else m[min(n - s[1], len(m) - 1)]
def Hn(sid, tag, i):
    k = (sid, tag)
    if k not in _HH:
        p = P + f'{sid}_H_{tag}.npy'; _HH[k] = np.load(p) if os.path.exists(p) else None
    h = _HH[k]; return None if h is None else h[min(i, len(h) - 1)]
def boxes(sid, i):
    if sid not in _BX:
        p = P + f'{sid}_boxes.json'; _BX[sid] = json.load(open(p)) if os.path.exists(p) else []
    b = _BX[sid]; return b[min(i, len(b) - 1)] if b else []
def q_at(sid, tag, k, q):
    """quad given in the coordinates of local frame k -> frame-0 coordinates of the tracked plane"""
    h = Hn(sid, tag, k); return q if h is None else fx.proj(q, np.linalg.inv(h))

# ---------------- subtitles (level 1 narrative + level 2 key words) ----------------
# (start, end, text, {word: colour})  real word times measured on the V003 voice bus (V002A + 0.50 s)
O, Wk = ORANGE, WHITE
SUBS = [(3.90, 6.14, 'Your team knows how to win at home.', {}),
        (6.25, 7.17, 'But how would you perform', {}), (7.17, 8.80, 'against European competition?', {'European': O}),
        (9.55, 10.62, 'New opponents.', {}), (10.67, 11.86, 'Different systems.', {}), (11.90, 13.70, 'Decisions under pressure.', {'pressure.': O}),
        (13.74, 15.62, "That's what makes you better.", {}), (15.68, 17.72, 'Together with OSE Barcelona,', {}),
        (17.75, 20.98, 'E2A is bringing international teams to Spain.', {'Spain.': O}),
        (21.02, 21.98, 'Train together.', {'Train': Wk}), (22.01, 23.74, 'Compete against local clubs.', {'Compete': Wk}),
        (23.80, 26.45, 'Experience a different basketball culture.', {'Experience': Wk}),
        (27.02, 28.75, 'Are you ready for European basketball?', {}),
        (29.09, 30.75, 'Bring your team to Spain.', {'Spain.': O}), (30.67, 32.62, 'Take on the European challenge.', {})]
SUB_OFF = [(26.45, 28.80), (32.70, 99)]     # Adria: the integrated type carries his words; CTA: end card carries the message
FS, FSB = F(SUB, 52), F(SUB7, 52)
def sub_img(s, cols):
    words = s.split(); maxw = 860; lines = [[]]
    for w_ in words:
        trial = ' '.join(lines[-1] + [w_])
        if FS.getlength(trial) <= maxw or not lines[-1]: lines[-1].append(w_)
        else: lines.append([w_])
    if len(lines) == 2 and FS.getlength(' '.join(lines[0])) > 1.7 * FS.getlength(' '.join(lines[1])):
        best = None
        for i in range(1, len(words)):
            a, b = ' '.join(words[:i]), ' '.join(words[i:]); d = abs(FS.getlength(a) - FS.getlength(b))
            if max(FS.getlength(a), FS.getlength(b)) <= maxw and (best is None or d < best[0]): best = (d, [words[:i], words[i:]])
        lines = best[1]
    ims = []; asc, desc = FS.getmetrics(); sp = FS.getlength(' ')
    for ln in lines:
        wl = sum((FSB if w_ in cols else FS).getlength(w_) for w_ in ln) + sp * (len(ln) - 1)
        im = Image.new('RGBA', (int(wl) + 8, asc + desc + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = 4
        for w_ in ln:
            f = FSB if w_ in cols else FS; dd.text((x, 4 + asc), w_, font=f, fill=cols.get(w_, WHITE), anchor='ls'); x += f.getlength(w_) + sp
        ims.append(im)
    return shadowed(stack(ims, 4), 5, 0.58)
SUBIMG, SUBY = {}, {}
FIXY = {11.90: 1560, 15.68: 1560, 21.02: 1380}
def sub_y(a, b):
    if a in SUBY: return SUBY[a]
    if a in FIXY: SUBY[a] = FIXY[a]; return SUBY[a]
    cands = [1490, 1380, 1600]; cost = [0, 0, 0]
    for n in range(int(a * FPS), min(int(b * FPS), NF - 1), 3):
        m = matte(n)
        if m is None: continue
        for i, y in enumerate(cands): cost[i] += m[int((y - 60) / 2):int((y + 60) / 2), 70:470].mean() + i * 3.0
    SUBY[a] = cands[int(np.argmin(cost))]; return SUBY[a]
def subs_now(t):
    if NOSUBS or any(a <= t < b for a, b in SUB_OFF): return None
    for a, b, s, c in SUBS:
        if a - 0.02 <= t < b: return a, b, s, c
    return None

# ---------------- scene helpers ----------------
def ball_front_o4(i):   # x of the real ball (measured with YOLO, frames 5-14 of o4; linear fit 51 px/frame), right -> left
    return 1135 - 51.2 * (i - 3)
def ball_front_s11b(i):  # second real make (0.5x), measured from frames 18-42
    return 983 - 24.3 * (i - 18)
TITLE_CH = text_img('CHALLENGE', F(TITLE, 214), ORANGE, track=6)
TITLE_TE = text_img('THE EUROPEAN', F(TITLE, 118), WHITE, track=5)
TITLE_BR = text_img('E2A  ×  OSE BARCELONA', F(SUB7, 34), WHITE, track=9)

def title_layer(img, i, front, ych, sid, t_te, t, with_te=True, fade_out=None, trail=False):
    """THE BALL REVEAL: CHALLENGE appears only where the real ball has already travelled; the ball stays in front."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a_out = 1.0 if fade_out is None else env(t, -1, fade_out, 0.01, 0.22)
    paste_c(lay, shadowed(TITLE_CH, 10, 0.30), W / 2, ych, a_out)
    a = np.array(lay).astype(np.float32); al = a[..., 3:] / 255 * fx.sweep_mask(front, 70)
    bm = matte(SHD[sid][1] + i, 'b')
    if bm is not None: al = fx.occlude(al, bm)
    img = img * (1 - al) + a[..., :3] * al
    if trail and front > 40:    # B: a soft warm light trail just behind the ball (motion, not a flash)
        x = np.arange(W, dtype=np.float32)[None, :]; y = np.arange(H, dtype=np.float32)[:, None]
        g = np.exp(-((y - ych) / 60) ** 2) * np.clip((x - front) / 30, 0, 1) * np.exp(-np.clip(x - front, 0, None) / 160)
        g = (g * 0.22 * a_out)[..., None]
        if bm is not None: g = fx.occlude(g, bm)
        img = img + (np.array([255, 170, 80], np.float32) - img) * g
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if with_te:
        k = ease((t - t_te) / 0.32)
        if k > 0: paste_c(cv, shadowed(TITLE_TE, 8, 0.32), W / 2, ych - 158, a_out, reveal=k)
        k2 = ease((t - t_te - 0.22) / 0.35)
        if k2 > 0:
            paste_c(cv, shadowed(TITLE_BR, 7, 0.75), W / 2, ych - 262, a_out * k2)
    return img, cv

def fit(word, fname, size, maxw, col, track=6):
    while size > 40:
        im = text_img(word, F(fname, size), col, track=track)
        if im.size[0] <= maxw: return im
        size -= 4
    return im

def lower_third(cv, t, t0, t1, name):
    a = env(t, t0, t1, 0.35, 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(cv); x0, y0 = 72, 1250; k = ease((t - t0) / 0.4)
    d.rectangle([x0, y0, x0 + 4, y0 + int(92 * k)], fill=(*ORANGE, int(255 * a)))
    nm = shadowed(text_img(name, F(TITLE7, 58), WHITE, track=5), 5, 0.4)
    nm = with_alpha(nm, a); cv.alpha_composite(nm, (int(x0 + 6 - (1 - k) * 24), y0 - 14))
    sb = with_alpha(shadowed(text_img('E2A', F(SUB7, 30), WHITE, track=10), 4, 0.4), a * ease((t - t0 - 0.15) / 0.4))
    cv.alpha_composite(sb, (x0 + 14, y0 + 58))

def depth_text(img, n, im, cx, cy, alpha, reveal=1.0, dy=0, use_matte=True):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); paste_c(lay, im, cx, cy, alpha, dy=dy, reveal=reveal)
    a = np.array(lay).astype(np.float32); al = a[..., 3:] / 255
    if use_matte: al = fx.occlude(al, matte(n))
    return img * (1 - al) + a[..., :3] * al

def plane_text(img, n, im, sid, tag, q0, i, mode='paint', colour=BLACK, alpha=1.0, strength=0.85, wipe=1.0, occl=True):
    """graphic on a tracked plane. wipe: left->right reveal in texture space (paint roller)."""
    if alpha <= 0: return img
    if wipe < 1:
        im = im.copy(); w_ = im.size[0]; m = np.clip((np.arange(w_) - wipe * (w_ + 80) + 80) / -80.0 + 1, 0, 1)
        im.putalpha(Image.fromarray((np.array(im.getchannel('A')).astype(np.float32) * m[None, :]).astype(np.uint8)))
    rgb, al = fx.plane_warp(im, q0, Hn(sid, tag, i)); al = al * alpha
    if occl: al = fx.occlude(al, matte(n))
    if mode == 'paint': return fx.paint(img, al, colour, strength)
    return _over_pm(img, rgb, al, alpha, n, occl)

def _over_pm(img, rgb, al, alpha, n, occl):
    # rgb is premultiplied by the unoccluded alpha; rescale to the occluded one
    base = rgb * alpha
    if occl:
        m = matte(n)
        if m is not None:
            mm = cv2.resize(m, (W, H)).astype(np.float32)[..., None] / 255; base = base * (1 - np.clip(mm * 1.15, 0, 1))
    return img * (1 - al) + base

def person_pick(sid, i, n_ball=True):
    """ball-handler + nearest opponent from YOLO boxes (full-res xyxy)."""
    bx = boxes(sid, i); ppl = [b for b in bx if b[0] == 0 and (b[4] - b[2]) * (b[5] - b[3]) > 9000]; ball = [b for b in bx if b[0] == 32]
    if len(ppl) < 2: return None
    if ball:
        bc = ((ball[0][2] + ball[0][4]) / 2, (ball[0][3] + ball[0][5]) / 2)
        hnd = min(ppl, key=lambda b: np.hypot((b[2] + b[4]) / 2 - bc[0], (b[3] + b[5]) / 2 - bc[1]))
    else: hnd = max(ppl, key=lambda b: (b[4] - b[2]) * (b[5] - b[3]))
    oth = [b for b in ppl if b is not hnd]
    dfd = min(oth, key=lambda b: np.hypot((b[2] + b[4]) / 2 - (hnd[2] + hnd[4]) / 2, (b[3] + b[5]) / 2 - (hnd[3] + hnd[5]) / 2))
    return hnd, dfd

_SM = {}
def smooth_pt(key, p, a=0.45):
    if key in _SM and p is not None: _SM[key] = tuple(np.array(_SM[key]) * (1 - a) + np.array(p) * a)
    elif p is not None: _SM[key] = p
    return _SM.get(key)

def lockup(width):
    eh = int(width * 0.34); e = E2AC.resize((int(E2AC.size[0] * eh / E2AC.size[1]), eh), Image.LANCZOS)
    ow = int(width * 0.50); o = OSE.resize((ow, int(OSE.size[1] * ow / OSE.size[0])), Image.LANCZOS)
    x = text_img('×', F(TITLE6, int(eh * 0.42)), WHITE); gap = int(width * 0.05)
    w = e.size[0] + x.size[0] + o.size[0] + 2 * gap; h = max(eh, o.size[1]); im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    im.alpha_composite(e, (0, (h - eh) // 2)); im.alpha_composite(x, (e.size[0] + gap, (h - x.size[1]) // 2))
    im.alpha_composite(o, (e.size[0] + 2 * gap + x.size[0], (h - o.size[1]) // 2)); return im
LOCK = lockup(640)

# wall boundary (grey/black) of s7 in frame 0, measured once
def _boundary_s7():
    f = subprocess.run(['ffmpeg', '-v', 'error', '-i', P + 's7.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    g = np.frombuffer(f, np.uint8).reshape(H, W).astype(np.float32)
    prof = g[:, 250:830].mean(1); d = np.convolve(np.diff(prof), np.ones(9) / 9, 'same'); y = 800 + int(np.argmin(d[800:1300])); return y
YB7 = _boundary_s7()

# ---------------- per-frame composition ----------------
def compose(n, frame):
    t = n / FPS; s = shot_at(n); sid = s[0]; i = n - s[1]
    if sid == 's3':     # Alfred: very slow digital push-in (2.5 % over the shot, native 1080 source)
        z = 1 + 0.025 * i / (s[2] - s[1]); M = cv2.getRotationMatrix2D((540, 900), 0, z)
        frame = cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if sid == 't3' and i < 14:   # softer cinematic entry into EXPERIENCE: focus pull from soft to sharp
        sg = 7 * (1 - ease(i / 14))
        if sg > 0.3: frame = cv2.GaussianBlur(frame, (0, 0), sg)
    img = frame.astype(np.float32); cv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)

    # 1 ------ opening title: THE BALL REVEAL
    if sid == 'o4':
        img, c2 = title_layer(img, i, ball_front_o4(i), 1040, 'o4', 2.375 + 13 / FPS, t, fade_out=3.90, trail=B); cv.alpha_composite(c2)

    # 2 ------ HOME COURT painted on the parquet (tracked floor, players occlude)
    if sid == 's2':
        q0 = q_at('s2', 'floor', 30, fx.quad(560, 480, 840, 205, rot=-2.0, persp=0.93))
        wipe = ease((t - 4.55) / 0.55)
        if wipe > 0:
            im = text_img('HOME COURT', F(TITLE, 250), (255, 255, 255), track=10)
            img = plane_text(img, n, im, 's2', 'floor', q0, i, 'paint', (18, 18, 20), 1.0, 0.80, wipe)
            if B:   # thin court-line box around the paint, drawn like a lane line
                k = ease((t - 4.35) / 0.6); box = Image.new('RGBA', (1000, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
                per = 2 * (1000 + 300) * k; pts = [(6, 294), (6, 6), (994, 6), (994, 294), (6, 294)]; L = 0
                for p0, p1 in zip(pts[:-1], pts[1:]):
                    sl = np.hypot(p1[0] - p0[0], p1[1] - p0[1]); u = np.clip((per - L) / sl, 0, 1)
                    if u > 0: bd.line([p0, (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)], fill=(*GOLD, 255), width=9)
                    L += sl
                qb = q_at('s2', 'floor', 30, fx.quad(540, 480, 1000, 300, rot=-2.0, persp=0.93))
                img = plane_text(img, n, box, 's2', 'floor', qb, i, 'paint', GOLD, 1.0, 0.85)

    # 3 ------ Alfred: EUROPEAN / COMPETITION on the black wall behind him, synced to his words
    if sid == 's3':
        lower_third(cv, t, 6.35, 7.85, 'ALFRED')
        # a column on the wall to his left side of frame-right, first letters tucked behind his arm
        for word, t0, x0, cy, col, maxw, anchor in [('EUROPEAN', 7.93, 648, 975, WHITE, 400, 'l'), ('COMPETITION', 8.33, 648, 1095, ORANGE, 400, 'l')]:
            k = ease((t - t0) / 0.28)
            if k > 0:
                im = shadowed(fit(word, TITLE, 150, maxw, col), 8, 0.25); cx = x0 - im.size[0] / 2 if anchor == 'r' else x0 + im.size[0] / 2
                img = depth_text(img, n, im, cx, cy, 0.96 * env(t, t0, 8.95, 0.01, 0.08), reveal=k)
        if B:   # thin court-inspired line along the wall band, it draws in with EUROPEAN
            k = ease((t - 7.75) / 0.5)
            if k > 0:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); x1 = 60 + 960 * k
                ld.rectangle([60, 1185, x1, 1188], fill=(*GOLD, 230)); ld.ellipse([x1 - 6, 1180, x1 + 6, 1192], fill=(*GOLD, 255))
                img = depth_text(img, n, lay, W / 2, H / 2, 1.0)

    # 4 ------ NEW OPPONENTS (behind the players); B adds the tension line + floor rings from the real positions
    if sid == 's4':
        for word, t0, cy, size, col in [('NEW', 9.50, 330, 150, WHITE), ('OPPONENTS', 9.66, 480, 190, ORANGE)]:
            k = ease((t - t0) / 0.28)
            if k > 0: img = depth_text(img, n, shadowed(text_img(word, F(TITLE, size), col, track=6), 8, 0.3), W / 2, cy, env(t, t0, 10.60, 0.01, 0.12), reveal=k)
        if B:
            pk = person_pick('s4', i); a = env(t, 9.20, 10.55, 0.3, 0.15)
            if pk and a > 0:
                hnd, dfd = pk
                ph = smooth_pt('h', ((hnd[2] + hnd[4]) / 2, hnd[3] + (hnd[5] - hnd[3]) * 0.42))
                pd = smooth_pt('d', ((dfd[2] + dfd[4]) / 2, dfd[3] + (dfd[5] - dfd[3]) * 0.42))
                fh = smooth_pt('fh', ((hnd[2] + hnd[4]) / 2, hnd[5] - 8, (hnd[4] - hnd[2]) * 0.48))
                fd_ = smooth_pt('fd', ((dfd[2] + dfd[4]) / 2, dfd[5] - 8, (dfd[4] - dfd[2]) * 0.48))
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                for (x, y, r), col in [(fh, ORANGE), (fd_, WHITE)]:
                    ld.ellipse([x - r, y - r * 0.32, x + r, y + r * 0.32], outline=(*col, int(230 * a)), width=5)
                img = depth_text(img, n, lay, W / 2, H / 2, 1.0)          # rings sit on the floor, behind the legs
                fx.dashed(d, [ph, pd], (255, 255, 255, int(210 * a)), width=4, dash=16, gap=12)
                mx, my = (ph[0] + pd[0]) / 2, (ph[1] + pd[1]) / 2
                d.polygon([(mx, my - 11), (mx + 11, my), (mx, my + 11), (mx - 11, my)], fill=(*ORANGE, int(255 * a)))

    # 5 ------ UNDER PRESSURE: real slow motion; pressure ring under the defender (floor), type behind bodies
    if sid == 's5':
        pk = person_pick('s5', i); a = env(t, 12.10, 13.72, 0.3, 0.15)
        if pk and a > 0:
            hnd, dfd = pk
            fd_ = smooth_pt('p_d', ((dfd[2] + dfd[4]) / 2, dfd[5] - 10, (dfd[4] - dfd[2]) * 0.62))
            fh = smooth_pt('p_h', ((hnd[2] + hnd[4]) / 2, min(hnd[5] - 10, 1900), (hnd[4] - hnd[2]) * 0.55))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            x, y, r = fd_; ld.ellipse([x - r, y - r * 0.30, x + r, y + r * 0.30], outline=(255, 255, 255, int(220 * a)), width=5)
            if B:   # space being closed: orange arc between defender and ball-handler, shrinking with the real distance
                xh, yh, rh = fh; ld.ellipse([xh - rh, yh - rh * 0.30, xh + rh, yh + rh * 0.30], outline=(*ORANGE, int(230 * a)), width=5)
                fx.dashed(ld, [(x, y), (xh, yh)], (*ORANGE, int(200 * a)), width=4, dash=14, gap=10)
            img = depth_text(img, n, lay, W / 2, H / 2, 1.0)
        for word, t0, cy, size, col in [('UNDER', 12.62, 690, 140, WHITE), ('PRESSURE', 12.96, 835, 205, ORANGE)]:
            k = ease((t - t0) / 0.30)
            if k > 0:   # overlay (not occluded): the bodies fill the frame here, legibility first
                im = shadowed(text_img(word, F(TITLE, size), col, track=6), 12, 0.5)
                if word == 'PRESSURE':   # impact: settles from 108 % (no flash, no shake)
                    sc = 1 + 0.08 * (1 - ease((t - t0) / 0.32)); im = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
                paste_c(cv, im, W / 2, cy, env(t, t0, 13.72, 0.12, 0.08), reveal=1.0 if word == 'PRESSURE' else k)

    # 6 ------ BETTER. letters set one by one; the full stop lands in orange (ends with its shot: never over the OSE banner)
    if sid == 's6' and 15.08 <= t <= 15.65:
        a = env(t, 15.08, 15.65, 0.01, 0.14); x = W / 2 - 330; f = F(TITLE, 236)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        word = [(c, WHITE) for c in 'BETTER'] + [('.', ORANGE)]
        tot = sum(f.getlength(c) + 6 for c, _ in word); x = W / 2 - tot / 2
        for j, (c, col) in enumerate(word):
            k = ease((t - 15.08 - j * 0.035) / 0.24)
            if k > 0: paste_c(lay, shadowed(text_img(c, f, col), 8, 0.3), x + f.getlength(c) / 2, 520, a, reveal=k)
            x += f.getlength(c) + 6
        al = np.array(lay).astype(np.float32); A = al[..., 3:] / 255
        if sid == 's6': A = fx.occlude(A, matte(n))
        img = img * (1 - A) + al[..., :3] * A

    # 7 ------ E2A x OSE: the real OSE banner stays; a gold line runs along the grey/black wall join and E2A rises from it
    if sid == 's7':
        hh = Hn('s7', 'wall', i); a = env(t, 15.70, 17.75, 0.01, 0.25)
        k = ease((t - 15.78) / 0.45); half = 470 * k
        if k > 0:
            ln = Image.new('RGBA', (W, 40), (0, 0, 0, 0)); ImageDraw.Draw(ln).rectangle([540 - half, 18, 540 + half, 22], fill=(*GOLD, 255))
            rgb, al = fx.plane_warp(ln, np.array([[0, YB7 - 20], [W, YB7 - 20], [W, YB7 + 20], [0, YB7 + 20]], np.float32), hh)
            img = img * (1 - al * a) + rgb * a
        for im, t0, yc in [(text_img('×', F(TITLE6, 110), WHITE), 16.02, YB7 + 95), (E2AW, 16.20, YB7 + 300)]:
            kk = ease((t - t0) / 0.45)
            if kk > 0:
                hgt = 84 if im is not E2AW else 300; im2 = im.resize((int(im.size[0] * hgt / im.size[1]), hgt), Image.LANCZOS)
                # rises out of the line: mask = everything below the line is hidden until it has risen
                off = (1 - kk) * (yc - YB7 + hgt / 2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                lay.alpha_composite(im2, (int(540 - im2.size[0] / 2), int(yc - hgt / 2 - off)))
                arr = np.array(lay); arr[:YB7 + 8, :, 3] = 0; lay = Image.fromarray(arr)
                if B and im is E2AW:   # one slow light sweep across the logo
                    u = (t - 16.75) / 0.8
                    if 0 < u < 1:
                        A = arr[..., 3].astype(np.float32); xs = np.arange(W)[None, :] + np.arange(H)[:, None] * 0.35
                        band = np.exp(-((xs - (u * 1700 - 200)) / 50) ** 2) * (A > 0)
                        rgbv = arr[..., :3].astype(np.float32); rgbv += (np.array(GOLD, np.float32) - rgbv) * band[..., None] * 0.6
                        arr[..., :3] = rgbv.clip(0, 255).astype(np.uint8); lay = Image.fromarray(arr)
                rgb, al = fx.plane_warp(lay, np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32), hh)
                img = img * (1 - al * a * 0.96) + rgb * a * 0.96

    # 8 ------ SPAIN painted on the court of the elevated wide shot, with a subtle orange path arriving from off-frame
    if sid == 's8b':
        q0 = np.array([[215, 922], [865, 922], [912, 1046], [168, 1046]], np.float32)
        kpath = ease((t - 19.35) / 0.85); a = env(t, 19.30, 21.05, 0.01, 0.15)
        if kpath > 0:
            pth = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd_ = ImageDraw.Draw(pth)
            ts = np.linspace(0, kpath, 60); p0, p1, p2 = np.array([1180, 1700]), np.array([1040, 1060]), np.array([560, 1010])
            pts = [tuple((1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2) for u in ts]
            fx.dashed(pd_, pts, (*ORANGE, 255), width=7 if B else 5, dash=26, gap=16)
            A = np.array(pth).astype(np.float32); al = fx.occlude(A[..., 3:] / 255, matte(n)) * a * (0.9 if B else 0.7)
            img = fx.paint(img, al, ORANGE, 1.0, 0.35)
        wipe = ease((t - 20.28) / 0.40)
        if wipe > 0:
            img = plane_text(img, n, text_img('SPAIN', F(TITLE, 300), WHITE, track=26), 's8b', 'floor', q0, i, 'paint', (250, 248, 242), a, 0.88, wipe)

    # 9 ------ TRAIN / COMPETE / EXPERIENCE: one continuous sequence, each with its own treatment
    if sid == 't1':     # TRAIN painted on the floor along the wall line, drill-inspired lines
        q0 = fx.quad(745, 1610, 560, 150, rot=19.0, persp=0.92)
        wipe = ease((t - 21.05) / 0.30); a = env(t, 21.0, 22.0, 0.01, 0.06)
        img = plane_text(img, n, text_img('TRAIN', F(TITLE, 250), WHITE, track=14), 't1', 'floor', q0, i, 'paint', (250, 248, 242), a, 0.88, wipe)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); kk = ease((t - 21.12) / 0.6)
        if kk > 0:
            c, s_ = np.cos(np.radians(19)), np.sin(np.radians(19))
            P_ = lambda u, v: (745 + u * c - v * s_, 1610 + u * s_ + v * c)
            if B:   # zig-zag drill path with cones
                pts = [P_(-300, 160), P_(-150, 120), P_(0, 170), P_(150, 120), P_(300, 165)]; m = max(2, int(len(pts) * kk + 0.999))
                fx.dashed(ld, pts[:m], (*ORANGE, 240), width=5, dash=18, gap=12)
                for p in pts[:m]: ld.ellipse([p[0] - 10, p[1] - 6, p[0] + 10, p[1] + 6], fill=(*ORANGE, 255))
            else:
                ld.line([P_(-280, 115), P_(-280 + 560 * kk, 115)], fill=(*ORANGE, 230), width=5)
            A = np.array(lay).astype(np.float32); al = fx.occlude(A[..., 3:] / 255, matte(n)) * a
            img = fx.paint(img, al, ORANGE, 1.0, 0.3)
    if sid == 't2':     # COMPETE: big, on the black wall behind the players
        a = env(t, 22.0, 23.767, 0.01, 0.10)
        if B:           # letters drop in one after another, on the action
            f = F(TITLE, 270); word = 'COMPETE'; tot = sum(f.getlength(c) + 8 for c in word); x = W / 2 - tot / 2
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            for j, c in enumerate(word):
                k = ease((t - 22.02 - j * 0.045) / 0.20)
                if k > 0: paste_c(lay, shadowed(text_img(c, f, ORANGE), 8, 0.3), x + f.getlength(c) / 2, 930, a * min(1, k * 1.5), dy=int(-(1 - k) * 70))
                x += f.getlength(c) + 8
            img = depth_text(img, n, lay, W / 2, H / 2, 1.0)
        else:
            k = ease((t - 22.02) / 0.30)
            img = depth_text(img, n, shadowed(text_img('COMPETE', F(TITLE, 270), ORANGE, track=8), 8, 0.3), W / 2, 930, a, reveal=k)
    if sid == 't3':     # EXPERIENCE: lighter weight, wide tracking, resolves from soft focus (the human side)
        a = env(t, 23.84, 26.45, 0.6, 0.25)
        if a > 0:
            im = text_img('EXPERIENCE', F(TITLE6, 150), WHITE, track=16); sg = 10 * (1 - ease((t - 23.84) / 0.6))
            if sg > 0.4: im = im.filter(ImageFilter.GaussianBlur(sg))
            img = depth_text(img, n, shadowed(im, 6, 0.3), W / 2, 840, a)
            k = ease((t - 24.25) / 0.6)
            if k > 0: d.rectangle([540 - 120 * k, 925, 540 + 120 * k, 928], fill=(*ORANGE, int(220 * a)))

    # 10 ----- Adria: ARE YOU READY? on the wall partly behind him, then EUROPEAN BASKETBALL on his words
    if sid == 's10':
        lower_third(cv, t, 26.55, 27.85, 'ADRIÀ')
        # left column on the wall, tucked behind his arm; the question hands over to EUROPEAN BASKETBALL on his words
        for (l1, l2, c1, c2, t0, t1) in [('ARE YOU', 'READY?', WHITE, WHITE, 27.02, 27.90), ('EUROPEAN', 'BASKETBALL', WHITE, ORANGE, 27.94, 28.80)]:
            for j, (wd, col) in enumerate([(l1, c1), (l2, c2)]):
                k = ease((t - t0 - j * 0.10) / 0.28)
                if k > 0:
                    im = shadowed(fit(wd, TITLE, 150, 340, col), 8, 0.25)
                    img = depth_text(img, n, im, 392 - im.size[0] / 2, 915 + j * 118, 0.96 * env(t, t0, t1, 0.01, 0.10), reveal=k)

    # 11 ----- closing echo: the second real make reveals CHALLENGE again (the end answers the opening)
    if sid == 's11b':
        img, c2 = title_layer(img, i, ball_front_s11b(i), 1010, 's11b', 31.50, t, with_te=True, fade_out=32.92, trail=B); cv.alpha_composite(c2)

    # 12 ----- end card on the real background, soft blur only behind the message
    if sid == 'end':
        k = ease((t - 32.70) / 0.45)
        if k > 0:
            small = cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA); bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 13), (W, H), interpolation=cv2.INTER_LINEAR)
            y = np.arange(H, dtype=np.float32)[:, None, None]; mask = np.clip(1 - np.abs(y - 1000) / 1100, 0, 1) ** 0.3
            img = img * (1 - mask * k) + bl * mask * k
            img = img * (1 - 0.56 * k * (0.55 + 0.45 * mask))
        img, c2 = title_layer(img, 60 + i, -999, 1010, 'end', 31.50, t, with_te=True, fade_out=32.92) if t < 32.92 else (img, None)
        if c2 is not None: cv.alpha_composite(c2)
        kk = ease((t - 32.85) / 0.45)
        if kk > 0:
            Lk = LOCK
            if B and 0 < (t - 34.0) / 0.9 < 1:
                u = (t - 34.0) / 0.9; arr = np.array(LOCK).astype(np.float32); A = arr[..., 3]
                xs = np.arange(arr.shape[1])[None, :] + np.arange(arr.shape[0])[:, None] * 0.35
                band = np.exp(-((xs - (u * (arr.shape[1] + 300) - 150)) / 40) ** 2) * (A > 0)
                arr[..., :3] += (255 - arr[..., :3]) * band[..., None] * 0.5; Lk = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
            paste_c(cv, Lk, W / 2, 560, kk, dy=int((1 - kk) * 18))
            ln = int(300 * ease((t - 32.85) / 0.5)); d.rectangle([540 - ln, 700, 540 + ln, 702], fill=(*GOLD, int(230 * kk)))
        for j, (s_, col, t0, cy) in enumerate([('BRING YOUR TEAM', WHITE, 33.05, 860), ('TO SPAIN.', ORANGE, 33.20, 1010)]):
            k2 = ease((t - t0) / 0.38)
            if k2 > 0: paste_c(cv, shadowed(text_img(s_, F(TITLE, 140), col, track=4), 8, 0.35), W / 2, cy, 1.0, reveal=k2)
        k3 = ease((t - 33.45) / 0.35)
        if k3 > 0:
            tx = text_img('DM “TEAM TOUR”', F(SUB7, 56), (14, 14, 14), track=2); bw, bh = tx.size[0] + 84, tx.size[1] + 40
            box = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); ImageDraw.Draw(box).rounded_rectangle([0, 0, bw - 1, bh - 1], bh // 2, fill=(*ORANGE, 255))
            box.alpha_composite(tx, (42, 20)); paste_c(cv, box, W / 2, 1200, k3, dy=int((1 - k3) * 16))
        k4 = ease((t - 33.70) / 0.4)
        if k4 > 0: paste_c(cv, text_img('SPAIN TEAM TOURS 2027', F(SUB, 34), (255, 255, 255, 225), track=10), W / 2, 1322, k4)

    # B: true overlapping transitions (incoming pre-roll frames built with the same grade, preroll3.py)
    if B and sid in TRANS:
        nxt, k = TRANS[sid]; L = s[2] - s[1]; j = i - (L - k)
        if j >= 0:
            if nxt not in _PRE: _PRE[nxt] = np.load(P + f'{nxt}_pre.npy')
            inc = _PRE[nxt][min(j, len(_PRE[nxt]) - 1)].astype(np.float32); u = (j + 1) / (k + 1)
            if sid == 's7':     # architectural: the gold wall line opens and the next shot appears from it
                yl = float(fx.proj([[540, YB7]], Hn('s7', 'wall', i))[0][1]); w_ = fx.ease_io(u) * 2000
                y = np.arange(H, dtype=np.float32)[:, None, None]; m = np.clip((w_ - np.abs(y - yl)) / 30, 0, 1)
                img = img * (1 - m) + inc * m
                for e in (yl - w_, yl + w_):
                    if 0 < e < H: d.rectangle([0, e - 2, W, e + 2], fill=(*GOLD, int(230 * (1 - u))))
            elif sid == 's11':  # object wipe: the next shot opens from inside the players' silhouettes as they walk away
                mm = matte(n)
                if mm is not None:
                    r = int(4 + 90 * fx.ease_io(u)); mk = cv2.dilate(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
                    mk = cv2.GaussianBlur(cv2.resize(mk, (W, H)).astype(np.float32) / 255, (0, 0), 12)[..., None]
                    m = np.clip(mk + max(0, (u - 0.6) / 0.4), 0, 1); img = img * (1 - m) + inc * m
            elif sid == 't2':   # soft dissolve into the focus pull of EXPERIENCE
                inc = cv2.GaussianBlur(inc, (0, 0), 7); a = fx.ease_io(u); img = img * (1 - a) + inc * a
    # subtitles + adaptive legibility veil (only when the band behind them is bright)
    sb = subs_now(t)
    if sb:
        a0, b0, s_, cols = sb
        if a0 == 30.67: cols = {}
        key = (s_, tuple(sorted(cols.items())))
        if key not in SUBIMG: SUBIMG[key] = sub_img(s_, cols)
        y = sub_y(a0, b0); al = max(0, min(1, (t - a0 + 0.02) / 0.08, (b0 - t) / 0.08))
        band = img[max(0, y - 70):y + 70, 150:930].mean(); kv = float(np.clip((band - 115) / 110, 0, 1)) * 0.36 * al
        if kv > 0: img = img * (1 - np.exp(-((np.arange(H) - y) / 90.0) ** 2)[:, None, None] * kv)
        paste_c(cv, SUBIMG[key], W / 2, y, al)
    o = np.array(cv).astype(np.float32); al = o[..., 3:] / 255
    return np.clip(img * (1 - al) + o[..., :3] * al, 0, 255).astype(np.uint8)

def frames_in(start=0):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start / FPS:.4f}', '-i', '/tmp/ose8/pic/pic_A.mp4', '-vf', 'scale=in_range=tv:out_range=full',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = start
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield n, np.frombuffer(b, np.uint8).reshape(H, W, 3); n += 1

if __name__ == '__main__':
    if PREV:
        os.makedirs('/tmp/ose8/prev', exist_ok=True)
        for x in PREV:
            n0 = round(x * FPS)
            for n, f in frames_in(n0):
                Image.fromarray(compose(n, f)).save(f'/tmp/ose8/prev/{V}_{x:.2f}.jpg', quality=88); break
        print('previews done'); sys.exit()
    tag = '_nosubs' if NOSUBS else ''
    os.makedirs('/tmp/ose8/out', exist_ok=True); out = f'/tmp/ose8/out/{V}_pic{tag}.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', 'scale=out_range=tv:in_range=full', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                            '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    for n, f in frames_in(): enc.stdin.write(compose(n, f).tobytes())
    enc.stdin.close(); enc.wait(); print('wrote', out)
