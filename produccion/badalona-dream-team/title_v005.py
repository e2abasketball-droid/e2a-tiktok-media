"""V005 title: 'THE / DREAM TEAM' over the Olimpic Arena windows (edit 7.9-10.2 s).

Overlay-only: it composites on top of the finished V004 picture (pic_fixed.mp4), so every
other pixel and frame of V004 stays as it was. Styles: A AMERICAN FLAG, B OLYMPIC HERITAGE,
C CINEMATIC 1992 (env/arg). Word times from the real voice take (Scribe):
This 7.94, story 8.34, The 9.02, Dream 9.18, Team 9.48-9.72; cut to 1992 at 10.00;
music downbeats 8.94 / 9.54 (99.4 BPM).
Usage:
  title_v005.py STYLE OUT.mp4 --from S --to E [--audio wav]      (test clip)
  title_v005.py STYLE OUT.mp4 --full --audio mix.wav             (full master, one encode)
  title_v005.py STYLE OUTPREFIX --stills 9.1,9.3,...
"""
import sys, os, subprocess, argparse, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, W, H = 30, 1080, 1920
SRC = os.environ.get('V4PIC', '/tmp/bdl/v4/render/pic_fixed.mp4')
FONT = os.environ.get('TFONT', '/tmp/bdl/v5/in/Anton.ttf')
T_THIS, T_STORY, T_THE, T_DREAM, T_TEAM, T_TEAM_END = 7.94, 8.34, 9.02, 9.18, 9.48, 9.72
BEAT = 9.54
T_OUT0, T_CUT, T_OUT1 = 9.86, 10.00, 10.22
CX = 540
DT_SIZE, DT_TOP = 184, 470          # DREAM TEAM cap top y (below the sign glass edge ~330)
THE_SIZE, THE_TOP = 62, 392

NAVY, GOLD, WHITE = (11, 28, 61), (201, 162, 77), (255, 255, 255)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_expo(x):
    x = clamp(x)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def ease_io(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- static assets
def text_mask(txt, size, tracking=0):
    f = ImageFont.truetype(FONT, size)
    widths = [f.getlength(c) for c in txt]
    tw = int(sum(widths) + tracking * (len(txt) - 1)) + 8
    asc, desc = f.getmetrics()
    im = Image.new('L', (tw, asc + desc + 8), 0)
    d = ImageDraw.Draw(im)
    x = 4
    for c, w in zip(txt, widths):
        d.text((x, 4), c, font=f, fill=255)
        x += w + tracking
    a = np.array(im)
    ys, xs = np.nonzero(a > 8)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255.0


def flag_texture(w, h, grade='1992', seed=7):
    """One continuous US flag across the whole title box (canton + 13 stripes), fabric/print feel."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # gentle cloth undulation (very small) so stripes are not CAD-straight
    wave = 2.2 * np.sin(xx / w * 2 * np.pi * 1.3 + 0.6) + 1.2 * np.sin(xx / w * 2 * np.pi * 3.1)
    yw = yy + wave
    stripe = np.floor(yw / (h / 13.0)).astype(int)
    red = (stripe % 2 == 0)
    if grade == '1992':
        R, Wt, B = np.array([178, 40, 52]), np.array([240, 235, 224]), np.array([22, 36, 78])
    else:  # cinematic: deeper, a touch cooler
        R, Wt, B = np.array([165, 30, 45]), np.array([236, 232, 224]), np.array([16, 28, 66])
    img = np.where(red[..., None], R, Wt).astype(np.float32)
    cw, ch = int(w * 0.40), int(h * 7 / 13.0)
    canton = (xx < cw) & (yw < ch)
    img[canton] = B
    # stars: 50-star grid (rows of 6/5), scaled to the canton
    st = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(st)
    rs = min(cw / 12.0 * 0.38, ch / 10.0 * 0.40)
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for k in range(n):
            sx = cw * ((2 * k + 1 + (0 if r % 2 == 0 else 1)) / 12.0)
            sy = ch * ((r + 1) / 10.0)
            pts = []
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5
                rr = rs if i % 2 == 0 else rs * 0.40
                pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
            d.polygon(pts, fill=255)
    st = np.array(st.filter(ImageFilter.GaussianBlur(0.5)), np.float32)[..., None] / 255.0
    img = img * (1 - st) + Wt * st
    # fabric: fine weave + soft print grain + broad light falloff
    weave = 0.5 + 0.5 * np.sin(xx * 1.9) * np.sin(yy * 1.9)
    grain = rng.normal(0, 1, (h, w)).astype(np.float32)
    grain = cv2.GaussianBlur(grain, (0, 0), 0.8)
    shade = 1.0 + 0.05 * np.sin(xx / w * 2 * np.pi * 1.3 + 0.6 + np.pi / 2)  # folds catch light
    tex = (1 + 0.035 * (weave - 0.5) + 0.03 * grain) * shade
    img = img * tex[..., None]
    # 1992 grade: slight warm lift + desaturation (not neon)
    g = img.mean(-1, keepdims=True)
    img = g + (img - g) * 0.86
    img = img * np.array([1.02, 1.0, 0.96]) + 4
    return np.clip(img, 0, 255).astype(np.float32)


class Title:
    def __init__(self, style):
        self.s = style
        self.dt = text_mask('DREAM TEAM', DT_SIZE, tracking=6)
        self.the = text_mask('THE', THE_SIZE, tracking=22)
        h, w = self.dt.shape
        self.flag = flag_texture(w, h, grade='cin' if style == 'C' else '1992')
        self.dt_xy = (CX - w // 2, DT_TOP)
        th, tw = self.the.shape
        self.the_xy = (CX - tw // 2, THE_TOP)
        # B: white letters with a hand-printed paper feel
        rng = np.random.default_rng(3)
        n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0)
        self.paper = np.clip(np.stack([246 + 6 * n, 243 + 6 * n, 236 + 6 * n], -1), 0, 255)

    # ------------------------------------------------------------ one layer (RGBA float, full frame)
    def layer(self, t):
        s = self.s
        L = np.zeros((H, W, 4), np.float32)
        if t < T_THIS - 0.05 or t > T_OUT1:
            return L, 0.0
        # ---- preparation (This is the story of): two hairlines open where THE will land
        prep = ease_io((t - T_STORY) / 0.55)
        if prep > 0:
            th, tw = self.the.shape
            yline = THE_TOP + th // 2
            gap = tw // 2 + 26
            full = 150 if s != 'B' else 175
            ln = int(full * prep)
            col = np.array(GOLD if s == 'B' else WHITE, np.float32)
            a = 0.75 * prep
            for side in (-1, 1):
                x0 = CX + side * gap
                x1 = x0 + side * ln
                xa, xb = sorted((x0, x1))
                if xb - xa > 1:
                    L[yline - 1:yline + 2, xa:xb, :3] = col
                    L[yline - 1:yline + 2, xa:xb, 3] = a
        # ---- THE: clean mask wipe (bottom-up) + 10 px rise
        p_the = ease_out_expo((t - T_THE) / 0.16)
        if p_the > 0:
            m = self.the.copy()
            th, tw = m.shape
            cut = int(th * (1 - p_the))
            m[:cut] = 0
            x, y = self.the_xy
            y += int(10 * (1 - p_the))
            col = np.array(WHITE, np.float32)
            reg = L[y:y + th, x:x + tw]
            reg[..., :3] = reg[..., :3] * (1 - m[..., None]) + col * m[..., None]
            reg[..., 3] = np.maximum(reg[..., 3], m)
        # ---- DREAM TEAM
        p = (t - T_DREAM)
        if p >= 0:
            dt = self.dt
            h, w = dt.shape
            if s == 'B':
                fill = self.paper.copy()
                # selective flag details: thin red/navy/red rule under the word, stars tucked in THE line
            else:
                # white flash fill -> flag sweeps in left->right, finishing on the 9.54 downbeat
                sw = clamp((t - (T_DREAM + 0.04)) / (BEAT - T_DREAM - 0.04))
                sw = ease_io(sw)
                xx = np.arange(w, dtype=np.float32)[None, :]
                edge = -0.15 * w + sw * 1.35 * w
                k = np.clip((edge - xx) / (0.12 * w), 0, 1)[..., None]
                white = np.full_like(self.flag, 244.0)
                fill = white * (1 - k) + self.flag * k
            # light pass after the downbeat (diagonal band)
            lp = (t - (BEAT + 0.02)) / 0.30
            if 0 <= lp <= 1:
                yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
                band = (xx + 0.45 * yy) - (-0.3 * w + lp * 1.6 * w)
                amp = (0.30 if s != 'C' else 0.42) * math.sin(math.pi * lp)
                fill = fill + 255 * amp * np.exp(-(band / (0.06 * w)) ** 2)[..., None]
            fill = np.clip(fill, 0, 255)
            Ld = np.zeros((h + 80, w + 80, 4), np.float32)   # letter layer with margin for outline/extrude
            o = 40
            m = dt
            if s in ('A', 'C'):
                # thin dark keyline for legibility on the light stone wall
                kl = cv2.dilate((m > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
                kl = cv2.GaussianBlur(kl.astype(np.float32), (0, 0), 0.7)
                Ld[o:o + h, o:o + w, :3] = np.array(NAVY, np.float32)
                Ld[o:o + h, o:o + w, 3] = kl * 0.9
            if s == 'C':
                # discreet extrusion (depth): stacked darker copies down-right
                for i in range(7, 0, -1):
                    sh = 0.35 + 0.05 * (7 - i)
                    reg = Ld[o + i:o + i + h, o + int(i * 0.5):o + int(i * 0.5) + w]
                    reg[..., :3] = reg[..., :3] * (1 - m[..., None]) + np.array([8, 14, 32], np.float32) * sh * m[..., None] / 0.65
                    reg[..., 3] = np.maximum(reg[..., 3], m)
            if s == 'B':
                kl = cv2.dilate((m > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
                kl = cv2.GaussianBlur(kl.astype(np.float32), (0, 0), 0.6)
                Ld[o:o + h, o:o + w, :3] = np.array(NAVY, np.float32)
                Ld[o:o + h, o:o + w, 3] = kl * 0.8
            # inner bevel: light from top, slight darkening toward the bottom of each letter
            gy = cv2.Sobel(cv2.GaussianBlur(m, (0, 0), 2.0), cv2.CV_32F, 0, 1, ksize=3)
            fill = np.clip(fill * (1 + 0.10 * np.clip(-gy * 3, -1, 1)[..., None]), 0, 255)
            reg = Ld[o:o + h, o:o + w]
            reg[..., :3] = reg[..., :3] * (1 - m[..., None]) + fill * m[..., None]
            reg[..., 3] = np.maximum(reg[..., 3], m)
            if s == 'B':
                # selective flag detail: a short red-white-navy rule centred under the word
                rw = int(w * 0.32); rx = o + (w - rw) // 2; ry = o + h + 18
                for j, c in enumerate([(178, 40, 52), (240, 235, 224), (22, 36, 78)]):
                    Ld[ry + 4 * j:ry + 4 * j + 4, rx:rx + rw, :3] = c
                    Ld[ry + 4 * j:ry + 4 * j + 4, rx:rx + rw, 3] = 1
                # rule draws on with the downbeat
                draw = ease_io((t - (BEAT - 0.10)) / 0.30)
                cut = rx + int(rw * draw)
                Ld[ry:ry + 12, cut:rx + rw, 3] = 0
            # entrance motion: scale + rise; motion blur by sub-frame sampling (done by caller)
            e = ease_out_expo(p / (0.30 if s == 'C' else 0.24))
            sc0 = 1.28 if s == 'C' else (1.10 if s == 'A' else 1.06)
            scale = sc0 + (1 - sc0) * e
            dy = (40 if s == 'C' else 26) * (1 - e)
            alpha = clamp(p / (0.045 if s != 'B' else 0.10))
            # exit: push forward and dissolve into the next shot's sky
            ex = ease_io((t - T_OUT0) / (T_OUT1 - T_OUT0))
            scale *= 1 + 0.10 * ex
            alpha *= (1 - ex)
            dy -= 30 * ex
            x, y = self.dt_xy
            cx, cy = CX, y + h / 2
            M = np.array([[scale, 0, cx - scale * (x - o + (w + 80) / 2) + (x - o + (w + 80) / 2 - cx) * 0],
                          [0, scale, 0]], np.float32)
            # place the letter layer around its own centre
            lc = ((w + 80) / 2, (h + 80) / 2)
            M = np.array([[scale, 0, cx - scale * lc[0]], [0, scale, cy + dy - scale * lc[1]]], np.float32)
            warped = cv2.warpAffine(Ld, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            warped[..., 3] *= alpha
            a = warped[..., 3:4]
            L[..., :3] = L[..., :3] * (1 - a) + warped[..., :3] * a
            L[..., 3] = L[..., 3] + warped[..., 3] * (1 - L[..., 3])
        # THE and hairlines also leave with the exit
        ex = ease_io((t - T_OUT0) / (T_OUT1 - T_OUT0))
        if ex > 0:
            dtop = self.dt_xy[1]
            keep = L.copy()
            # fade everything outside DREAM TEAM band (THE + lines)
            band = np.zeros(H, np.float32); band[:dtop - 20] = 1
            L[..., 3] = L[..., 3] * (1 - band[:, None] * ex)
        return L, prep

    def shadow_and_sep(self, base, L, prep, t):
        """Tonal separation behind the title (grows during the preparation) + soft cast shadow."""
        out = base.astype(np.float32)
        ex = ease_io((t - T_OUT0) / (T_OUT1 - T_OUT0))
        sep = prep * (1 - ex) * (0.20 if self.s != 'C' else 0.26)
        if sep > 0:
            yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32) * 4
            cy = DT_TOP + 40
            g = np.exp(-(((xx - CX) / 560) ** 2 + ((yy - cy) / 190) ** 2))
            g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
            out *= (1 - sep * g)[..., None]
        a = L[..., 3]
        if a.max() > 0:
            sh = cv2.GaussianBlur(a ** 2, (0, 0), 9 if self.s != 'C' else 12)
            M = np.float32([[1, 0, 4], [0, 1, 10 if self.s != 'C' else 14]])
            sh = cv2.warpAffine(sh, M, (W, H))
            out *= (1 - (0.45 if self.s != 'C' else 0.55) * sh)[..., None]
            # faint light wrap: pick up the plate's tone on letter edges (integration)
            out = out * (1 - a[..., None]) + L[..., :3] * a[..., None]
        return np.clip(out, 0, 255)

    def render(self, base, t):
        # motion blur only while DREAM TEAM is moving fast (entrance) and on the exit push
        fast = (T_DREAM <= t < T_DREAM + 0.14) or (T_OUT0 + 0.05 <= t <= T_OUT1)
        if fast:
            n = 9
            acc = np.zeros((H, W, 4), np.float32); prep = 0
            for i in range(n):
                Li, prep = self.layer(t - (1 / FPS) * 0.9 * i / (n - 1))
                acc += Li
            L = acc / n
            # un-premultiply colour for the averaged alpha
            a = L[..., 3:4]
            col = np.zeros_like(L[..., :3])
            accc = np.zeros((H, W, 3), np.float32)
            # recompute premultiplied average for colour
            accc[:] = 0
            for i in range(n):
                Li, _ = self.layer(t - (1 / FPS) * 0.9 * i / (n - 1))
                accc += Li[..., :3] * Li[..., 3:4]
            col = np.where(a > 1e-4, accc / n / np.maximum(a, 1e-4), 0)
            L = np.concatenate([col, a], -1)
        else:
            L, prep = self.layer(t)
        return self.shadow_and_sep(base, L, prep, t)


def frames(start_f, end_f):
    # frame-exact selection by index (input -ss landed one frame late on this file)
    cmd = ['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'select=between(n\\,{start_f}\\,{end_f - 1})', '-vsync', '0',
           '-frames:v', str(end_f - start_f), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('style'); ap.add_argument('out')
    ap.add_argument('--from', dest='f0', type=float, default=6.5)
    ap.add_argument('--to', dest='f1', type=float, default=10.6)
    ap.add_argument('--audio'); ap.add_argument('--full', action='store_true')
    ap.add_argument('--stills')
    a = ap.parse_args()
    T = Title(a.style)
    if a.stills:
        for ts in a.stills.split(','):
            t = float(ts); fi = int(round(t * FPS))
            base = next(frames(fi, fi + 1))
            Image.fromarray(T.render(base, fi / FPS).astype(np.uint8)).save(f'{a.out}_{t:05.2f}.png')
        return
    if a.full:
        f0, f1 = 0, 1822
        enc = ['-c:v', 'libx264', '-preset', 'slow', '-b:v', '18M', '-maxrate', '24M', '-bufsize', '36M']
    else:
        f0, f1 = int(round(a.f0 * FPS)), int(round(a.f1 * FPS))
        enc = ['-c:v', 'libx264', '-preset', 'slow'] + (['-qp', '0'] if os.environ.get('LOSSLESS') else ['-crf', '14'])
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if a.audio:
        cmd += ['-ss', f'{f0 / FPS:.4f}', '-t', f'{(f1 - f0) / FPS:.4f}', '-i', a.audio, '-map', '0:v', '-map', '1:a',
                '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest']
    cmd += enc + ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                  '-movflags', '+faststart', a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    lo, hi = int(T_THIS * FPS) - 2, int(T_OUT1 * FPS) + 2
    for i, fr in enumerate(frames(f0, f1)):
        fi = f0 + i
        if lo <= fi <= hi:
            fr = T.render(fr, fi / FPS).astype(np.uint8)
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    main()
